#!/usr/bin/env python3
"""
Abhängigkeitsfreier Manuskript-Exporter & Snapshot-Generator (simple-author-hq).
Nutzt ausschließlich die Python-3-Standardbibliothek (0 pip install).

Funktionen:
  - Exportiert alle Kapitel/Episoden/Szenen als:
      1. Gesamt-Markdown (.md)
      2. Druck- & lesefertiges Einzel-HTML (.html)
      3. Echtes Verlags-Normmanuskript (.docx via OpenXML + zipfile, Courier New 12pt, 1.5-zeilig, Kopfzeile + Seitenzahl)
      4. Gesamt-Drehbuch (.fountain, falls Bühne/Drehbuch-Profil oder .fountain-Dateien vorhanden)
  - Erstellt auf Wunsch zeitgestempelte Projekt-Snapshots in Archiv/ (--snapshot).
"""

from __future__ import annotations
import argparse
import html
import json
import re
import zipfile
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

STUDIO_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = STUDIO_DIR.parent
CONFIG_PATH = STUDIO_DIR / "_studio_config.json"
EXPORTS_DIR = STUDIO_DIR / "exports"
ARCHIV_DIR = PROJECT_ROOT / "Archiv"

MANUSCRIPT_DIRS = ("04_Manuskript", "04_Episoden", "04_Skript")
SNAPSHOT_EXCLUDE_DIRS = {".git", "__pycache__", "node_modules", "exports"}
SNAPSHOT_EXCLUDE_FILES = {"secrets_vault.md", ".env", ".env.local", "index.html"}


def load_config() -> dict:
    cfg = {
        "title": PROJECT_ROOT.name,
        "author": "Autor/in",
        "profile": "unconfigured",
        "normseite_chars": 1500,
        "reading_wpm": 220,
        "audio_wpm": 135,
        "stage_wpm": 130,
    }
    if CONFIG_PATH.exists():
        try:
            cfg.update(json.loads(CONFIG_PATH.read_text(encoding="utf-8")))
        except Exception:
            pass
    return cfg


def parse_frontmatter(text: str) -> tuple[dict, str]:
    m = re.match(r"^---\s*\r?\n(.*?)\r?\n---\s*\r?\n(.*)$", text, re.DOTALL)
    if not m:
        return {}, text
    meta: dict = {}
    current_list_key: str | None = None
    for line in m.group(1).splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- ") and current_list_key:
            item = stripped[2:].strip().strip("'\"")
            if item:
                meta.setdefault(current_list_key, []).append(item)
            continue
        if ":" in line:
            k, v = line.split(":", 1)
            k, v = k.strip().lower(), v.strip()
            if not v:
                meta[k] = []
                current_list_key = k
            else:
                meta[k] = v.strip("'\"")
                current_list_key = None
    return meta, m.group(2)


def collect_units() -> list[dict]:
    units: list[dict] = []
    for dname in MANUSCRIPT_DIRS:
        mdir = PROJECT_ROOT / dname
        if not mdir.exists():
            continue
        unit_dirs = sorted(
            {
                p.parent
                for p in mdir.rglob("*")
                if p.is_file() and p.name in ("00_konzept.md", "text.md", "skript.fountain") and p.parent != mdir
            },
            key=lambda p: p.relative_to(mdir).as_posix(),
        )
        for sub in unit_dirs:
            konzept_file = sub / "00_konzept.md"
            meta = {}
            if konzept_file.exists():
                meta, _ = parse_frontmatter(konzept_file.read_text(encoding="utf-8", errors="replace"))
            text_file = sub / "text.md"
            fountain_file = sub / "skript.fountain"
            if fountain_file.exists():
                raw = fountain_file.read_text(encoding="utf-8", errors="replace").strip()
                kind = "fountain"
            elif text_file.exists():
                _, raw = parse_frontmatter(text_file.read_text(encoding="utf-8", errors="replace"))
                raw = raw.strip()
                kind = "markdown"
            else:
                continue
            code = meta.get("chapter") or sub.name.split("_")[0]
            title = meta.get("title") or sub.name
            units.append({
                "folder": sub.name,
                "code": code,
                "title": title,
                "status": meta.get("status", "entwurf"),
                "kind": kind,
                "content": raw,
            })
    return units


def collect_sources_block() -> str:
    qfile = PROJECT_ROOT / "03_Wissensbasis" / "Quellen_und_Belege.md"
    if not qfile.exists():
        return ""
    lines = []
    for line in qfile.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.strip().startswith("[^"):
            lines.append(line.strip())
    return "\n".join(lines)


def slugify(name: str) -> str:
    s = name.lower().strip()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        s = s.replace(a, b)
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return s or "manuskript"


def build_docx(cfg: dict, units: list[dict], out_path: Path, sources_block: str = "") -> None:
    """Erzeugt ein echtes Verlags-Normmanuskript (.docx) ausschließlich mit Python-Stdlib."""
    title = str(cfg.get("title", "Manuskript"))
    author = str(cfg.get("author", "Autor/in"))
    norm_div = max(1000, int(cfg.get("normseite_chars", 1500)))

    full_plain = "\n\n".join(u["content"] for u in units)
    words = len(re.findall(r"\S+", full_plain))
    chars = len(full_plain)
    norm_pages = max(1, round(chars / norm_div))

    def w_runs(line: str) -> str:
        # Unterstützt *kursiv* und **fett** im Fließtext
        tokens = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", line)
        out = []
        for tok in tokens:
            if not tok:
                continue
            if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
                txt = xml_escape(tok[2:-2])
                out.append(f'<w:r><w:rPr><w:b/></w:rPr><w:t xml:space="preserve">{txt}</w:t></w:r>')
            elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
                txt = xml_escape(tok[1:-1])
                out.append(f'<w:r><w:rPr><w:i/></w:rPr><w:t xml:space="preserve">{txt}</w:t></w:r>')
            else:
                txt = xml_escape(tok)
                out.append(f'<w:r><w:t xml:space="preserve">{txt}</w:t></w:r>')
        return "".join(out) or '<w:r><w:t></w:t></w:r>'

    def w_para(line: str = "", style: str = "Normal", page_break: bool = False, align: str = "") -> str:
        ppr = [f'<w:pStyle w:val="{style}"/>']
        if page_break:
            ppr.append("<w:pageBreakBefore/>")
        if align:
            ppr.append(f'<w:jc w:val="{align}"/>')
        return f"<w:p><w:pPr>{''.join(ppr)}</w:pPr>{w_runs(line)}</w:p>"

    paras: list[str] = []
    # Titelseite (Verlags-Normmanuskript)
    paras.append(w_para(f"Autor/in: {author}"))
    paras.append(w_para(f"Umfang: ca. {words} Wörter / ca. {norm_pages} Normseiten (à {norm_div} Zeichen)"))
    paras.append(w_para(f"Stand: {datetime.now().strftime('%Y-%m-%d')}"))
    for _ in range(7):
        paras.append(w_para(""))
    paras.append(w_para(title, style="Title", align="center"))
    paras.append(w_para(f"von {author}", align="center"))

    # Kapitel / Szenen
    for idx, u in enumerate(units):
        heading_line = f"{u['code']} – {u['title']}"
        paras.append(w_para(heading_line, style="Heading1", page_break=True))
        raw_lines = u["content"].splitlines()
        # Falls erste Zeile bereits # Überschrift ist, nicht doppelt ausgeben
        if raw_lines and raw_lines[0].lstrip().startswith("# "):
            raw_lines = raw_lines[1:]
        blocks = "\n".join(raw_lines).strip().split("\n\n")
        for b in blocks:
            b_clean = b.strip()
            if not b_clean:
                continue
            if b_clean in ("* * *", "***", "---", "#"):
                paras.append(w_para("* * *", align="center"))
            elif b_clean.startswith("## "):
                paras.append(w_para(b_clean[3:].strip(), style="Heading2"))
            else:
                merged = " ".join(x.strip() for x in b_clean.splitlines())
                paras.append(w_para(merged, style="Normal"))

    if sources_block:
        paras.append(w_para("Quellen & Belege", style="Heading1", page_break=True))
        for sline in sources_block.splitlines():
            if sline.strip():
                paras.append(w_para(sline.strip(), style="Normal"))

    header_text = xml_escape(f"{author} / {title}   —   Seite ")

    content_types_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>
</Types>"""

    rels_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

    doc_rels_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>
</Relationships>"""

    styles_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rPr>
        <w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/>
        <w:sz w:val="24"/>
        <w:szCs w:val="24"/>
      </w:rPr>
    </w:rPrDefault>
    <w:pPrDefault>
      <w:pPr>
        <w:spacing w:after="160" w:line="360" w:lineRule="auto"/>
      </w:pPr>
    </w:pPrDefault>
  </w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Title">
    <w:name w:val="Title"/>
    <w:pPr><w:spacing w:before="240" w:after="240"/></w:pPr>
    <w:rPr><w:b/><w:sz w:val="36"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading1">
    <w:name w:val="heading 1"/>
    <w:pPr><w:spacing w:before="480" w:after="360"/></w:pPr>
    <w:rPr><w:b/><w:sz w:val="28"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading2">
    <w:name w:val="heading 2"/>
    <w:pPr><w:spacing w:before="240" w:after="160"/></w:pPr>
    <w:rPr><w:b/><w:sz w:val="24"/></w:rPr>
  </w:style>
</w:styles>"""

    header_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:p>
    <w:pPr><w:jc w:val="right"/></w:pPr>
    <w:r><w:rPr><w:sz w:val="20"/></w:rPr><w:t xml:space="preserve">{header_text}</w:t></w:r>
    <w:fldSimple w:instr="PAGE"/>
  </w:p>
</w:hdr>"""

    document_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
            xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <w:body>
    {''.join(paras)}
    <w:sectPr>
      <w:headerReference w:type="default" r:id="rId2"/>
      <w:pgSz w:w="11906" w:h="16838"/>
      <w:pgMar w:top="1701" w:right="1984" w:bottom="1701" w:left="1701" w:header="850" w:footer="850" w:gutter="0"/>
    </w:sectPr>
  </w:body>
</w:document>"""

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml)
        zf.writestr("_rels/.rels", rels_xml)
        zf.writestr("word/_rels/document.xml.rels", doc_rels_xml)
        zf.writestr("word/styles.xml", styles_xml)
        zf.writestr("word/header1.xml", header_xml)
        zf.writestr("word/document.xml", document_xml)


def build_markdown_and_html(cfg: dict, units: list[dict], base_slug: str, sources_block: str, fmt: str) -> list[Path]:
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    created: list[Path] = []
    title = str(cfg.get("title", "Manuskript"))
    author = str(cfg.get("author", "Autor/in"))
    norm_div = max(1000, int(cfg.get("normseite_chars", 1500)))

    full_plain = "\n\n".join(u["content"] for u in units)
    words = len(re.findall(r"\S+", full_plain))
    norm_pages = max(1, round(len(full_plain) / norm_div))

    if fmt in ("md", "all"):
        md_parts = [
            f"# {title}\n\n_Autor/in: {author} · Stand: {datetime.now().strftime('%Y-%m-%d')} · "
            f"ca. {words} Wörter / {norm_pages} Normseiten_\n\n---"
        ]
        for u in units:
            md_parts.append(f"\n## {u['code']} – {u['title']}\n\n{u['content']}\n")
        if sources_block:
            md_parts.append(f"\n---\n\n## Quellen & Belege\n\n{sources_block}\n")
        md_path = EXPORTS_DIR / f"{base_slug}.md"
        md_path.write_text("\n".join(md_parts), encoding="utf-8")
        created.append(md_path)

    if fmt in ("html", "all"):
        ch_html = []
        for u in units:
            paras = []
            for b in u["content"].split("\n\n"):
                b_str = b.strip()
                if not b_str:
                    continue
                if b_str.startswith("# "):
                    continue
                paras.append(f"<p>{html.escape(b_str).replace(chr(10), '<br>')}</p>")
            ch_html.append(
                f"<section class='ch'><h2>{html.escape(u['code'])} – {html.escape(u['title'])}</h2>"
                f"{''.join(paras)}</section>"
            )
        src_html = ""
        if sources_block:
            items = "".join(f"<li>{html.escape(x)}</li>" for x in sources_block.splitlines() if x.strip())
            src_html = f"<section class='ch'><h2>Quellen &amp; Belege</h2><ul>{items}</ul></section>"
        doc = f"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>
  body {{ max-width: 720px; margin: 3rem auto; padding: 0 1.5rem; font-family: Georgia, serif; line-height: 1.75; color: #1e1e1e; }}
  header {{ text-align: center; margin-bottom: 4rem; padding-bottom: 2rem; border-bottom: 1px solid #ddd; }}
  .ch {{ page-break-before: always; margin-bottom: 3.5rem; }}
  h1 {{ font-size: 2.2rem; margin-bottom: 0.4rem; }}
  h2 {{ font-size: 1.35rem; margin-bottom: 1.5rem; color: #333; }}
  p {{ margin: 0 0 1.1rem 0; text-align: justify; }}
  @media print {{ body {{ margin: 0; max-width: none; }} }}
</style></head><body>
<header><h1>{html.escape(title)}</h1><p>{html.escape(author)} · ca. {words} Wörter · ca. {norm_pages} Normseiten</p></header>
{''.join(ch_html)}{src_html}
</body></html>"""
        html_path = EXPORTS_DIR / f"{base_slug}.html"
        html_path.write_text(doc, encoding="utf-8")
        created.append(html_path)

    has_fountain = any(u["kind"] == "fountain" for u in units) or cfg.get("profile") == "buehne"
    if fmt == "fountain" or (fmt == "all" and has_fountain):
        f_parts = [f"Title: {title}\nAuthor: {author}\nDraft date: {datetime.now().strftime('%Y-%m-%d')}\n\n===\n"]
        for u in units:
            f_parts.append(f"\n# {u['code']} - {u['title']}\n\n{u['content']}\n")
        f_path = EXPORTS_DIR / f"{base_slug}.fountain"
        f_path.write_text("\n".join(f_parts), encoding="utf-8")
        created.append(f_path)

    return created


def create_snapshot(base_slug: str) -> Path:
    ARCHIV_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    snap_path = ARCHIV_DIR / f"snapshot_{base_slug}_{ts}.zip"
    with zipfile.ZipFile(snap_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(PROJECT_ROOT.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(PROJECT_ROOT)
            if any(part in SNAPSHOT_EXCLUDE_DIRS for part in rel.parts):
                continue
            if "Archiv" in rel.parts and p.suffix.lower() == ".zip":
                continue
            if p.name.lower() in SNAPSHOT_EXCLUDE_FILES:
                continue
            zf.write(p, rel.as_posix())
    return snap_path


def main() -> None:
    ap = argparse.ArgumentParser(description="simple-author-hq Manuskript-Exporter & Snapshot-Tool")
    ap.add_argument("--format", choices=("all", "docx", "md", "html", "fountain"), default="all")
    ap.add_argument("--snapshot", action="store_true", help="Zeitgestempeltes Projekt-Backup in Archiv/ anlegen")
    args = ap.parse_args()

    cfg = load_config()
    base_slug = slugify(str(cfg.get("title", "manuskript")))

    if args.snapshot:
        snap = create_snapshot(base_slug)
        print(f"[SNAPSHOT] Gesichert: {snap.relative_to(PROJECT_ROOT)}")

    units = collect_units()
    if not units:
        print("[EXPORT] Noch keine Kapitel/Szenen unter 04_... vorhanden (Onboarding zuerst ausführen).")
        return

    sources_block = collect_sources_block()
    created: list[Path] = []
    if args.format in ("docx", "all"):
        docx_path = EXPORTS_DIR / f"{base_slug}_normmanuskript.docx"
        build_docx(cfg, units, docx_path, sources_block)
        created.append(docx_path)
    if args.format in ("md", "html", "fountain", "all"):
        created.extend(build_markdown_and_html(cfg, units, base_slug, sources_block, args.format))

    for c in created:
        print(f"[EXPORT] Erstellt: {c.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
