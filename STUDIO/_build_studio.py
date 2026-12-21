#!/usr/bin/env python3
"""
Abhängigkeitsfreier Offline-HTML-Generator für das Autoren-Studio (simple-author-hq).
Erzeugt eine Single-File STUDIO/index.html ausschließlich mit der Python-3-Standardbibliothek.

Enthält:
  1. Adaptives Corkboard (Roman, Serie/Anthologie, Sachbuch, Bühne/Drehbuch/Hörspiel, Hybrid)
  2. In-Story-Timeline / Thesen-Kette
  3. Bibel / Wissensbasis / Ensemble-Browser (inkl. Tiefenarchiv-Filter)
  4. Buch- & Skript-Lesemodus + deterministische 0-Token-Stil-Lupe & Anti-KI-Floskel-Radar
  5. Skizzen-, Stil- & Papier-Scan-Galerie
  6. Eingebettetes Schreibhandwerks-Kompendium (KOMPENDIUM.md)

Sicherheit: Ignoriert strikt Sicherheit/, Secrets_Vault.md, .env, Archiv/, _PROFILE_VORLAGEN/, exports/.
"""

from __future__ import annotations
import base64
import html
import json
import re
from datetime import datetime
from pathlib import Path

STUDIO_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = STUDIO_DIR.parent
CONFIG_FILE = STUDIO_DIR / "_studio_config.json"
STYLE_RULES_FILE = STUDIO_DIR / "_style_rules.json"
OUTPUT_FILE = STUDIO_DIR / "index.html"

IGNORE_DIRS = {
    ".git", ".vscode", ".idea", "__pycache__", "node_modules",
    "Sicherheit", "Archiv", "_PROFILE_VORLAGEN", "exports",
}
IGNORE_FILES = {"secrets_vault.md", "secrets_vault_template.md", ".env", ".env.local"}
MAX_MD_BYTES = 400_000
MAX_IMG_BYTES = 2_500_000

PROFILE_LABELS = {
    "unconfigured": {"badge": "Einrichtung offen", "lore": "Bibel / Wissensbasis", "unit": "Kapitel", "time_mode": "reading"},
    "roman": {"badge": "Roman / Erzählung", "lore": "Welt- & Figuren-Bibel", "unit": "Kapitel", "time_mode": "reading"},
    "serie": {"badge": "Serie / Anthologie", "lore": "Serien-Bibel & Archiv", "unit": "Episoden", "time_mode": "audio"},
    "sachbuch": {"badge": "Sachbuch / Fachbuch", "lore": "Wissensbasis & Quellen", "unit": "Kapitel", "time_mode": "reading"},
    "buehne": {"badge": "Bühne / Drehbuch / Hörspiel", "lore": "Ensemble & Sets", "unit": "Szenen", "time_mode": "stage"},
    "hybrid": {"badge": "Hybrid-Format", "lore": "Bibel & Wissensbasis", "unit": "Kapitel / Szenen", "time_mode": "reading"},
}


def load_json(path: Path, fallback: dict) -> dict:
    data = dict(fallback)
    if path.exists():
        try:
            data.update(json.loads(path.read_text(encoding="utf-8")))
        except Exception:
            pass
    return data


def parse_frontmatter(text: str) -> tuple[dict, str]:
    meta: dict = {}
    body = text
    m = re.match(r"^---\s*\r?\n(.*?)\r?\n---\s*\r?\n(.*)$", text, re.DOTALL)
    if m:
        raw_meta, body = m.group(1), m.group(2)
        current_list_key: str | None = None
        for line in raw_meta.splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if stripped.startswith("- ") and current_list_key:
                val_item = stripped[2:].strip().strip("'\"")
                if val_item:
                    meta.setdefault(current_list_key, []).append(val_item)
                continue
            if ":" in line:
                k, v = line.split(":", 1)
                k, v = k.strip().lower(), v.strip()
                if not v:
                    meta[k] = []
                    current_list_key = k
                elif v.startswith("[") and v.endswith("]"):
                    inner = v[1:-1].strip()
                    meta[k] = [x.strip().strip("'\"") for x in inner.split(",") if x.strip()] if inner else []
                    current_list_key = None
                else:
                    meta[k] = v.strip("'\"")
                    current_list_key = None
    return meta, body


def md_to_html(md: str) -> str:
    """Schlanker, sicherer Markdown-zu-HTML-Konverter (Stdlib only)."""
    lines = md.splitlines()
    out: list[str] = []
    in_code = False
    in_ul = False
    in_ol = False
    in_table = False

    def close_lists() -> None:
        nonlocal in_ul, in_ol, in_table
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False
        if in_table:
            out.append("</tbody></table></div>")
            in_table = False

    def inline(s: str) -> str:
        s = html.escape(s)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
        s = re.sub(r"\[\^([^\]]+)\]", r"<sup class='fn'>[\1]</sup>", s)
        s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"<span class='md-link' title='\2'>\1</span>", s)
        return s

    for raw in lines:
        if raw.strip().startswith("```"):
            close_lists()
            if not in_code:
                out.append("<pre><code>")
                in_code = True
            else:
                out.append("</code></pre>")
                in_code = False
            continue
        if in_code:
            out.append(html.escape(raw))
            continue

        stripped = raw.strip()
        if not stripped:
            close_lists()
            continue

        if stripped.startswith("|") and stripped.endswith("|"):
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if all(re.match(r"^:?-{2,}:?$", c) for c in cells if c):
                continue
            if not in_table:
                close_lists()
                out.append("<div class='tbl-wrap'><table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in cells) + "</tr></thead><tbody>")
                in_table = True
            else:
                out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in cells) + "</tr>")
            continue
        elif in_table:
            close_lists()

        if stripped in ("---", "***", "* * *"):
            close_lists()
            out.append("<hr>")
        elif stripped.startswith("# "):
            close_lists()
            out.append(f"<h1>{inline(stripped[2:])}</h1>")
        elif stripped.startswith("## "):
            close_lists()
            out.append(f"<h2>{inline(stripped[3:])}</h2>")
        elif stripped.startswith("### "):
            close_lists()
            out.append(f"<h3>{inline(stripped[4:])}</h3>")
        elif stripped.startswith("#### "):
            close_lists()
            out.append(f"<h4>{inline(stripped[5:])}</h4>")
        elif stripped.startswith("> "):
            close_lists()
            out.append(f"<blockquote>{inline(stripped[2:])}</blockquote>")
        elif re.match(r"^[-*]\s+", stripped):
            if in_ol or in_table:
                close_lists()
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            item = re.sub(r"^[-*]\s+", "", stripped)
            item = item.replace("[x]", "✅").replace("[X]", "✅").replace("[ ]", "⬜")
            out.append(f"<li>{inline(item)}</li>")
        elif re.match(r"^\d+\.\s+", stripped):
            if in_ul or in_table:
                close_lists()
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            item = re.sub(r"^\d+\.\s+", "", stripped)
            out.append(f"<li>{inline(item)}</li>")
        else:
            close_lists()
            out.append(f"<p>{inline(stripped)}</p>")

    close_lists()
    if in_code:
        out.append("</code></pre>")
    return "\n".join(out)


def analyze_style(text: str, lang: str, rules: dict) -> dict:
    """Deterministische 0-Token-Stil-Lupe & Anti-KI-Floskel-Radar."""
    clean = re.sub(r"^#+\s+.*$", "", text, flags=re.MULTILINE).strip()
    # Platzhalter-Hinweise in leeren Vorlagen ignorieren
    if not clean or (clean.startswith("*(") and clean.endswith(")*") and len(clean) < 300):
        return {"words": 0, "chars": 0, "long_sentences": [], "fillers": [], "cliches": [], "repetitions": []}

    words_list = re.findall(r"\b[\wäöüÄÖÜß-]+\b", clean)
    word_count = len(words_list)
    char_count = len(clean)

    max_sent = int(rules.get("max_sentence_words", 35))
    sentences = [s.strip() for s in re.split(r"[.!?]+", clean) if s.strip()]
    long_sentences = []
    for s in sentences:
        sw = re.findall(r"\b[\wäöüÄÖÜß-]+\b", s)
        if len(sw) > max_sent:
            preview = " ".join(sw[:10]) + f" … ({len(sw)} Wörter)"
            long_sentences.append(preview)

    lang_key = "en" if str(lang).lower().startswith("en") else "de"
    filler_vocab = set(w.lower() for w in rules.get("filler_words", {}).get(lang_key, []))
    filler_counts: dict[str, int] = {}
    for w in words_list:
        wl = w.lower()
        if wl in filler_vocab:
            filler_counts[wl] = filler_counts.get(wl, 0) + 1
    fillers = [f"{k} ({v}×)" for k, v in sorted(filler_counts.items(), key=lambda x: -x[1])]

    low_text = clean.lower()
    cliche_vocab = rules.get("ai_cliches", {}).get(lang_key, [])
    cliches = [c for c in cliche_vocab if c.lower() in low_text]

    win = int(rules.get("repetition_window_words", 45))
    min_len = int(rules.get("min_word_len_for_repetition", 6))
    last_seen: dict[str, int] = {}
    rep_set: dict[str, int] = {}
    for idx, w in enumerate(words_list):
        wl = w.lower()
        if len(wl) < min_len or wl in filler_vocab:
            continue
        if wl in last_seen and (idx - last_seen[wl]) <= win:
            rep_set[wl] = rep_set.get(wl, 0) + 1
        last_seen[wl] = idx
    repetitions = [f"{k} ({v + 1}× nah)" for k, v in sorted(rep_set.items(), key=lambda x: -x[1])[:10]]

    return {
        "words": word_count,
        "chars": char_count,
        "long_sentences": long_sentences[:8],
        "fillers": fillers[:12],
        "cliches": cliches,
        "repetitions": repetitions,
    }


def collect_lore() -> tuple[list[dict], set[str]]:
    """Liest Bibel / Wissensbasis / Ensemble inkl. Aliase, Archiv-Status und Quellen-IDs."""
    items: list[dict] = []
    defined_sources: set[str] = set()

    for root_name in ("03_Bibel", "03_Wissensbasis", "03_Ensemble_Sets"):
        rdir = PROJECT_ROOT / root_name
        if not rdir.exists():
            continue
        for md_path in sorted(rdir.rglob("*.md")):
            if md_path.name.lower() in IGNORE_FILES or md_path.stat().st_size > MAX_MD_BYTES:
                continue
            raw = md_path.read_text(encoding="utf-8", errors="replace")
            if md_path.name == "Quellen_und_Belege.md":
                for m in re.finditer(r"^\[\^([^\]]+)\]:", raw, flags=re.MULTILINE):
                    defined_sources.add(m.group(1).strip())
            meta, body = parse_frontmatter(raw)
            rel_parts = md_path.relative_to(rdir).parts
            category = rel_parts[0] if len(rel_parts) > 1 else "Allgemein"
            is_archived = ("archiv" in [p.lower() for p in rel_parts]) or (str(meta.get("status", "")).lower() == "archiv")
            title = str(meta.get("name") or "").strip()
            if not title:
                m_h = re.search(r"^#\s+(.+)$", body, flags=re.MULTILINE)
                title = m_h.group(1).strip() if m_h else md_path.stem
            aliases = meta.get("aliases", [])
            if isinstance(aliases, str):
                aliases = [aliases] if aliases else []
            items.append({
                "id": md_path.stem.lower(),
                "title": title,
                "category": category,
                "role": str(meta.get("role", "")),
                "aliases": [str(a).strip() for a in aliases if str(a).strip()],
                "archived": is_archived,
                "path": md_path.relative_to(PROJECT_ROOT).as_posix(),
                "html": md_to_html(body),
            })
    return items, defined_sources


def collect_units(cfg: dict, rules: dict, lore_items: list[dict], defined_sources: set[str]) -> list[dict]:
    units: list[dict] = []
    lang = str(cfg.get("language", "de"))
    norm_div = max(1000, int(cfg.get("normseite_chars", 1500)))
    profile = str(cfg.get("profile", "unconfigured"))
    tmode = PROFILE_LABELS.get(profile, PROFILE_LABELS["unconfigured"])["time_mode"]
    wpm = int(cfg.get(f"{tmode}_wpm", 200))

    # Entitäten für Alias-Casting-Wächter vorbereiten
    castable_entities = []
    for it in lore_items:
        if it["category"].lower() in ("charaktere", "orte", "rollen", "sets", "archiv"):
            clean_name = re.sub(r"^[^\w]+", "", it["title"]).strip()
            if clean_name and not clean_name.startswith("["):
                terms = [clean_name] + [a for a in it["aliases"] if not a.startswith("[")]
                castable_entities.append({"id": it["id"], "name": clean_name, "terms": terms})

    for dname in ("04_Manuskript", "04_Episoden", "04_Skript"):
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
            konzept_p = sub / "00_konzept.md"
            meta: dict = {}
            konzept_body = ""
            if konzept_p.exists():
                meta, konzept_body = parse_frontmatter(konzept_p.read_text(encoding="utf-8", errors="replace"))

            beats_p = next((sub / n for n in ("01_beats.md", "01_argumente.md") if (sub / n).exists()), None)
            beats_body = beats_p.read_text(encoding="utf-8", errors="replace") if beats_p else ""

            text_p = next((sub / n for n in ("skript.fountain", "text.md") if (sub / n).exists()), None)
            raw_text = ""
            is_fountain = False
            if text_p:
                is_fountain = text_p.suffix.lower() == ".fountain"
                _, raw_text = parse_frontmatter(text_p.read_text(encoding="utf-8", errors="replace"))

            sync_p = next((sub / n for n in ("99_summary.md", "99_fakten_sync.md", "99_szenen_sync.md") if (sub / n).exists()), None)
            sync_body = sync_p.read_text(encoding="utf-8", errors="replace") if sync_p else ""

            style_info = analyze_style(raw_text, lang, rules)
            words = style_info["words"]
            norm_pages = round(style_info["chars"] / norm_div, 1) if words > 0 else 0.0
            minutes = max(1, round(words / max(80, wpm))) if words > 0 else 0

            raw_status = str(meta.get("status", "entwurf")).lower()
            if raw_status == "gesichert":
                status_key = "gesichert"
            elif raw_status == "geplant" and words == 0:
                status_key = "geplant"
            elif words >= 60 and raw_status != "gesichert":
                status_key = "sync_offen"
            else:
                status_key = raw_status if raw_status in ("geplant", "entwurf", "sync_offen", "gesichert") else "entwurf"

            cast_chars = meta.get("cast_characters", [])
            cast_locs = meta.get("cast_locations", [])
            cast_srcs = meta.get("quellen_cast", [])
            if isinstance(cast_chars, str):
                cast_chars = [cast_chars] if cast_chars else []
            if isinstance(cast_locs, str):
                cast_locs = [cast_locs] if cast_locs else []
            if isinstance(cast_srcs, str):
                cast_srcs = [cast_srcs] if cast_srcs else []
            all_cast_lower = {str(x).strip().lower() for x in (cast_chars + cast_locs + cast_srcs) if str(x).strip()}

            warnings: list[str] = []
            # 1. Alias-Casting-Wächter
            if words > 0 and castable_entities:
                for ent in castable_entities:
                    if ent["id"] in all_cast_lower or ent["name"].lower() in all_cast_lower:
                        continue
                    if any(t.lower() in all_cast_lower for t in ent["terms"]):
                        continue
                    for term in ent["terms"]:
                        if len(term) >= 3 and re.search(rf"\b{re.escape(term)}\b", raw_text, flags=re.IGNORECASE):
                            warnings.append(f"Casting-Hinweis: „{ent['name']}“ (Treffer: {term}) im Text erwähnt, aber nicht gecastet.")
                            break

            # 2. Sachbuch-Fußnoten- & Beleg-Wächter
            if "[beleg fehlt]" in raw_text.lower():
                warnings.append("Offener Recherche-Marker [BELEG FEHLT] im Kapiteltext.")
            used_fns = set(re.findall(r"\[\^([^\]]+)\]", raw_text))
            if used_fns and (profile in ("sachbuch", "hybrid") or defined_sources):
                missing_fns = sorted(fn for fn in used_fns if fn not in defined_sources)
                if missing_fns:
                    warnings.append("Unbekannte Fußnote(n) ohne Eintrag in Quellen_und_Belege.md: " + ", ".join(f"[^{x}]" for x in missing_fns))

            # 3. Kanon-/Fakten-Sync Erinnerung
            if status_key == "sync_offen":
                warnings.append("Text vorhanden, aber Kanon-/Fakten-Sync am Kapitelende steht noch aus.")

            if is_fountain:
                prose_html = f"<pre class='fountain-view'>{html.escape(raw_text)}</pre>"
            else:
                prose_html = md_to_html(raw_text) if words > 0 else "<p class='muted'><em>Noch kein ausformulierter Text vorhanden.</em></p>"

            units.append({
                "folder": sub.name,
                "code": str(meta.get("chapter") or sub.name.split("_")[0]),
                "title": str(meta.get("title") or sub.name),
                "status": status_key,
                "pov": str(meta.get("pov") or meta.get("kernthese") or meta.get("set") or ""),
                "tempus": str(meta.get("tempus") or meta.get("leser_nutzen") or ""),
                "story_time": str(meta.get("story_time") or ""),
                "cast": [str(x) for x in (cast_chars + cast_locs + cast_srcs) if str(x).strip()],
                "words": words,
                "norm_pages": norm_pages,
                "minutes": minutes,
                "warnings": warnings,
                "style": style_info,
                "konzept_html": md_to_html(konzept_body),
                "beats_html": md_to_html(beats_body),
                "prose_html": prose_html,
                "sync_html": md_to_html(sync_body),
            })
    return units


def collect_general_docs() -> tuple[list[dict], list[dict]]:
    docs: list[dict] = []
    scans: list[dict] = []

    doc_targets = [
        ("Start.md", "Kommandozentrale"),
        ("Projekt/Aktueller_Status.md", "Projektstatus"),
        ("Projekt/Konzept_Vision.md", "Konzept & Vision"),
        ("Projekt/Entscheidungen.md", "Feste Entscheidungen"),
        ("02_Stil/Stil_Charta.md", "Stil-Charta"),
        ("02_Stil/Gold_Standard_Referenz.md", "Gold-Standard-Referenz"),
    ]
    skizzen_dir = PROJECT_ROOT / "01_Skizzen"
    if skizzen_dir.exists():
        for md_p in sorted(skizzen_dir.glob("*.md")):
            doc_targets.append((md_p.relative_to(PROJECT_ROOT).as_posix(), f"Skizzen: {md_p.stem}"))
        for img_p in sorted(skizzen_dir.rglob("*")):
            if img_p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") and img_p.stat().st_size <= MAX_IMG_BYTES:
                mime = "image/png" if img_p.suffix.lower() == ".png" else "image/jpeg"
                b64 = base64.b64encode(img_p.read_bytes()).decode("ascii")
                scans.append({
                    "name": img_p.name,
                    "path": img_p.relative_to(PROJECT_ROOT).as_posix(),
                    "data_uri": f"data:{mime};base64,{b64}",
                })

    # Auch Plot-Architektur / Serien-Modus einbinden, falls vorhanden
    for extra in ("04_Manuskript/00_Plot_Architektur.md", "03_Bibel/Serien_Modus.md"):
        if (PROJECT_ROOT / extra).exists():
            doc_targets.append((extra, Path(extra).stem.replace("_", " ")))

    for rel, label in doc_targets:
        p = PROJECT_ROOT / rel
        if p.exists() and p.stat().st_size <= MAX_MD_BYTES:
            _, body = parse_frontmatter(p.read_text(encoding="utf-8", errors="replace"))
            docs.append({"path": rel, "label": label, "html": md_to_html(body)})

    return docs, scans


def render_html(cfg: dict, units: list[dict], lore_items: list[dict], docs: list[dict], scans: list[dict], compendium_html: str) -> str:
    profile = str(cfg.get("profile", "unconfigured"))
    plabel = PROFILE_LABELS.get(profile, PROFILE_LABELS["unconfigured"])
    title = str(cfg.get("title", PROJECT_ROOT.name))
    total_words = sum(u["words"] for u in units)
    total_norm = round(sum(u["norm_pages"] for u in units), 1)
    total_min = sum(u["minutes"] for u in units)
    total_warnings = sum(len(u["warnings"]) for u in units)
    time_unit_label = "Spielminuten" if plabel["time_mode"] == "stage" else ("Vorleseminuten" if plabel["time_mode"] == "audio" else "Leseminuten")
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    payload = {
        "config": cfg,
        "labels": plabel,
        "units": units,
        "lore": lore_items,
        "docs": docs,
        "scans": scans,
    }
    json_payload = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} – Autoren-Studio</title>
<style>
  :root {{
    --bg: #0f1115; --panel: #171a21; --panel-2: #1f2430; --text: #e6e9ef; --muted: #9aa3b2;
    --accent: #6ea8fe; --border: #2a3040; --ok: #40c057; --warn: #fab005; --orange: #fd7e14; --err: #fa5252;
  }}
  body.light {{
    --bg: #f6f7f9; --panel: #ffffff; --panel-2: #eef1f6; --text: #1c2026; --muted: #5c6675;
    --accent: #1c64f2; --border: #d8dee9;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: var(--bg); color: var(--text); font-family: system-ui, -apple-system, sans-serif; line-height: 1.6; }}
  header {{ background: var(--panel); border-bottom: 1px solid var(--border); padding: 1rem 1.5rem; display: flex; flex-wrap: wrap; gap: 1rem; align-items: center; justify-content: space-between; position: sticky; top: 0; z-index: 20; }}
  .brand {{ display: flex; align-items: center; gap: 0.75rem; flex-wrap: wrap; }}
  .brand h1 {{ font-size: 1.2rem; margin: 0; }}
  .badge {{ background: var(--panel-2); border: 1px solid var(--border); padding: 0.2rem 0.6rem; border-radius: 999px; font-size: 0.8rem; color: var(--accent); font-weight: 600; }}
  .stats {{ display: flex; gap: 1rem; font-size: 0.85rem; color: var(--muted); flex-wrap: wrap; align-items: center; }}
  .stats strong {{ color: var(--text); }}
  nav {{ display: flex; gap: 0.4rem; padding: 0.75rem 1.5rem; background: var(--panel); border-bottom: 1px solid var(--border); overflow-x: auto; }}
  nav button, .btn {{ background: var(--panel-2); color: var(--text); border: 1px solid var(--border); padding: 0.45rem 0.9rem; border-radius: 8px; cursor: pointer; font-size: 0.88rem; white-space: nowrap; }}
  nav button.active {{ background: var(--accent); color: #fff; border-color: var(--accent); font-weight: 600; }}
  main {{ max-width: 1280px; margin: 0 auto; padding: 1.5rem; }}
  .tab {{ display: none; }}
  .tab.active {{ display: block; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(310px, 1fr)); gap: 1rem; }}
  .card {{ background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 1.1rem; display: flex; flex-direction: column; gap: 0.6rem; }}
  .card-head {{ display: flex; justify-content: space-between; align-items: center; gap: 0.5rem; }}
  .code {{ font-family: monospace; font-weight: 700; color: var(--accent); font-size: 0.9rem; }}
  .pill {{ font-size: 0.75rem; padding: 0.15rem 0.55rem; border-radius: 999px; font-weight: 600; }}
  .st-geplant {{ background: #49505733; color: var(--muted); }}
  .st-entwurf {{ background: #fab00526; color: var(--warn); }}
  .st-sync_offen {{ background: #fd7e1426; color: var(--orange); }}
  .st-gesichert {{ background: #40c05726; color: var(--ok); }}
  .meta-line {{ font-size: 0.82rem; color: var(--muted); }}
  .tags {{ display: flex; flex-wrap: wrap; gap: 0.35rem; }}
  .tag {{ font-size: 0.75rem; background: var(--panel-2); border: 1px solid var(--border); padding: 0.1rem 0.45rem; border-radius: 6px; }}
  .warn-box {{ background: #fd7e141a; border-left: 3px solid var(--orange); padding: 0.45rem 0.65rem; font-size: 0.8rem; border-radius: 4px; }}
  .split {{ display: grid; grid-template-columns: 270px 1fr; gap: 1.25rem; align-items: start; }}
  @media (max-width: 820px) {{ .split {{ grid-template-columns: 1fr; }} }}
  .side-list {{ background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 0.6rem; display: flex; flex-direction: column; gap: 0.3rem; max-height: 75vh; overflow-y: auto; }}
  .side-item {{ text-align: left; background: transparent; border: none; color: var(--text); padding: 0.5rem 0.7rem; border-radius: 8px; cursor: pointer; font-size: 0.88rem; }}
  .side-item:hover, .side-item.active {{ background: var(--panel-2); color: var(--accent); font-weight: 600; }}
  .reader {{ background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 1.75rem 2rem; }}
  .prose-view {{ font-family: Georgia, 'Times New Roman', serif; font-size: 1.08rem; line-height: 1.8; max-width: 70ch; }}
  .fountain-view {{ font-family: 'Courier New', monospace; font-size: 0.96rem; line-height: 1.5; white-space: pre-wrap; background: var(--panel-2); padding: 1.25rem; border-radius: 8px; }}
  .loupe-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 0.8rem; margin-bottom: 1.25rem; }}
  .loupe-box {{ background: var(--panel-2); border: 1px solid var(--border); border-radius: 8px; padding: 0.75rem; font-size: 0.83rem; }}
  .loupe-box h4 {{ margin: 0 0 0.4rem 0; font-size: 0.85rem; color: var(--accent); }}
  .timeline-item {{ border-left: 2px solid var(--accent); padding: 0 0 1.2rem 1.1rem; margin-left: 0.5rem; position: relative; }}
  .timeline-item::before {{ content: ''; width: 10px; height: 10px; border-radius: 50%; background: var(--accent); position: absolute; left: -6px; top: 5px; }}
  .scan-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 1rem; margin-top: 1rem; }}
  .scan-card {{ background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 0.75rem; }}
  .scan-card img {{ width: 100%; height: auto; border-radius: 6px; display: block; }}
  .tbl-wrap {{ overflow-x: auto; margin: 1rem 0; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.9rem; }}
  th, td {{ border: 1px solid var(--border); padding: 0.5rem 0.7rem; text-align: left; }}
  th {{ background: var(--panel-2); }}
  blockquote {{ margin: 1rem 0; padding: 0.6rem 1rem; border-left: 3px solid var(--accent); background: var(--panel-2); border-radius: 0 8px 8px 0; }}
  code {{ background: var(--panel-2); padding: 0.1rem 0.35rem; border-radius: 4px; font-size: 0.88em; }}
  pre {{ background: var(--panel-2); padding: 1rem; border-radius: 8px; overflow-x: auto; }}
  .muted {{ color: var(--muted); }}
  .toolbar {{ display: flex; gap: 0.6rem; align-items: center; margin-bottom: 1rem; flex-wrap: wrap; }}
  input[type="search"] {{ background: var(--panel-2); border: 1px solid var(--border); color: var(--text); padding: 0.45rem 0.8rem; border-radius: 8px; min-width: 220px; }}
</style>
</head>
<body>
<header>
  <div class="brand">
    <h1>✍️ {html.escape(title)}</h1>
    <span class="badge">{html.escape(plabel['badge'])}</span>
  </div>
  <div class="stats">
    <span><strong>{len(units)}</strong> {html.escape(plabel['unit'])}</span>
    <span><strong>{total_words}</strong> Wörter</span>
    <span><strong>{total_norm}</strong> Normseiten</span>
    <span><strong>~{total_min}</strong> {time_unit_label}</span>
    <span>Wächter: <strong>{total_warnings}</strong> Hinweise</span>
    <span>Stand: {now_str}</span>
    <button class="btn" onclick="document.body.classList.toggle('light')">🌓 Theme</button>
  </div>
</header>

<nav id="tabs">
  <button class="active" data-tab="corkboard">🗂️ Corkboard ({html.escape(plabel['unit'])})</button>
  <button data-tab="timeline">⏱️ Timeline &amp; Faden</button>
  <button data-tab="lore">📚 {html.escape(plabel['lore'])}</button>
  <button data-tab="reader">📖 Lesemodus &amp; Stil-Lupe</button>
  <button data-tab="sketches">✏️ Skizzen, Stil &amp; Scans</button>
  <button data-tab="compendium">🧭 Handwerk &amp; Kompendium</button>
</nav>

<main>
  <section id="tab-corkboard" class="tab active">
    <div class="toolbar">
      <input type="search" id="unit-search" placeholder="Kapitel, Figur, Ort oder Beat filtern …" oninput="renderCorkboard()">
    </div>
    <div id="corkboard-grid" class="grid"></div>
  </section>

  <section id="tab-timeline" class="tab">
    <div class="reader" id="timeline-list"></div>
  </section>

  <section id="tab-lore" class="tab">
    <div class="toolbar">
      <input type="search" id="lore-search" placeholder="In Register &amp; Aliasen suchen …" oninput="renderLoreList()">
      <label class="muted" style="font-size:0.86rem;cursor:pointer;">
        <input type="checkbox" id="show-archived" onchange="renderLoreList()"> Tiefenarchiv (Cold Storage) einblenden
      </label>
    </div>
    <div class="split">
      <div class="side-list" id="lore-list"></div>
      <div class="reader" id="lore-detail"></div>
    </div>
  </section>

  <section id="tab-reader" class="tab">
    <div class="split">
      <div class="side-list" id="reader-list"></div>
      <div class="reader" id="reader-detail"></div>
    </div>
  </section>

  <section id="tab-sketches" class="tab">
    <div class="split">
      <div class="side-list" id="docs-list"></div>
      <div class="reader" id="docs-detail"></div>
    </div>
    <div id="scans-section"></div>
  </section>

  <section id="tab-compendium" class="tab">
    <div class="reader prose-view" style="max-width:86ch;margin:0 auto;">
      {compendium_html}
    </div>
  </section>
</main>

<script>
const DATA = {json_payload};
const STATUS_LABELS = {{
  geplant: "⚪ Geplant",
  entwurf: "🟡 Im Schreibfluss",
  sync_offen: "🟠 Kanon-/Fakten-Sync offen",
  gesichert: "🟢 Kanon-gesichert"
}};

document.querySelectorAll('#tabs button').forEach(btn => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('#tabs button').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('tab-' + btn.dataset.tab).classList.add('active');
  }});
}});

function esc(s) {{
  const d = document.createElement('div');
  d.textContent = s || '';
  return d.innerHTML;
}}

function openUnitInReader(idx) {{
  document.querySelector('#tabs button[data-tab="reader"]').click();
  selectReaderUnit(idx);
}}

function renderCorkboard() {{
  const q = (document.getElementById('unit-search').value || '').toLowerCase();
  const grid = document.getElementById('corkboard-grid');
  if (!DATA.units.length) {{
    grid.innerHTML = `<div class="card"><h3>🚀 Bereit für dein Buchprojekt</h3>
      <p class="muted">Noch kein Format-Profil aktiviert. Schreib im KI-Chat einfach:<br>
      <code>Lies AUTHOR_ONBOARDING.md und richte mein Buchprojekt ein.</code></p>
      <p class="muted">Tipp: Im Reiter <strong>🧭 Handwerk &amp; Kompendium</strong> oben kannst du schon jetzt nachlesen, wie alle 5 Formate und Werkzeuge funktionieren.</p></div>`;
    return;
  }}
  const cards = [];
  DATA.units.forEach((u, idx) => {{
    const hay = (u.code + ' ' + u.title + ' ' + u.pov + ' ' + u.story_time + ' ' + u.cast.join(' ')).toLowerCase();
    if (q && !hay.includes(q)) return;
    const castTags = u.cast.map(c => `<span class="tag">🎭 ${{esc(c)}}</span>`).join('');
    const warnHtml = u.warnings.map(w => `<div class="warn-box">⚠️ ${{esc(w)}}</div>`).join('');
    cards.push(`<div class="card">
      <div class="card-head">
        <span class="code">${{esc(u.code)}}</span>
        <span class="pill st-${{esc(u.status)}}">${{STATUS_LABELS[u.status] || esc(u.status)}}</span>
      </div>
      <h3 style="margin:0;font-size:1.05rem;">${{esc(u.title)}}</h3>
      ${{u.story_time ? `<div class="meta-line">🕒 ${{esc(u.story_time)}}</div>` : ''}}
      ${{u.pov ? `<div class="meta-line">🎯 ${{esc(u.pov)}}</div>` : ''}}
      ${{castTags ? `<div class="tags">${{castTags}}</div>` : ''}}
      <div class="meta-line">${{u.words}} Wörter · ${{u.norm_pages}} Normseiten · ~${{u.minutes}} Min.</div>
      ${{warnHtml}}
      <div style="margin-top:auto;padding-top:0.4rem;">
        <button class="btn" onclick="openUnitInReader(${{idx}})">📖 Öffnen &amp; Stil-Lupe</button>
      </div>
    </div>`);
  }});
  grid.innerHTML = cards.join('') || '<p class="muted">Keine Treffer für diesen Filter.</p>';
}}

function renderTimeline() {{
  const box = document.getElementById('timeline-list');
  if (!DATA.units.length) {{
    box.innerHTML = '<p class="muted">Sobald Kapitel oder Szenen angelegt sind, erscheint hier automatisch dein chronologischer Zeitstrahl bzw. Thesen-Faden.</p>';
    return;
  }}
  box.innerHTML = '<h2>⏱️ Chronologie &amp; Roter Faden</h2>' + DATA.units.map((u, idx) => `
    <div class="timeline-item">
      <div><strong>${{esc(u.story_time || 'Ohne Zeitstempel')}}</strong> — <span class="code">${{esc(u.code)}}</span> <strong>${{esc(u.title)}}</strong>
      <span class="pill st-${{esc(u.status)}}" style="margin-left:0.4rem;">${{STATUS_LABELS[u.status] || esc(u.status)}}</span></div>
      ${{u.pov ? `<div class="meta-line">Fokus / POV / Set: ${{esc(u.pov)}} ${{u.tempus ? ' · ' + esc(u.tempus) : ''}}</div>` : ''}}
      <div class="meta-line"><a href="#" onclick="openUnitInReader(${{idx}});return false;" style="color:var(--accent);">Im Lesemodus öffnen →</a></div>
    </div>`).join('');
}}

let activeLoreIdx = 0;
function renderLoreList() {{
  const q = (document.getElementById('lore-search').value || '').toLowerCase();
  const showArch = document.getElementById('show-archived').checked;
  const listEl = document.getElementById('lore-list');
  const detailEl = document.getElementById('lore-detail');
  const filtered = DATA.lore.map((it, i) => ({{it, i}})).filter(({{it}}) => {{
    if (it.archived && !showArch) return false;
    const hay = (it.title + ' ' + it.category + ' ' + it.aliases.join(' ') + ' ' + it.role).toLowerCase();
    return !q || hay.includes(q);
  }});
  if (!filtered.length) {{
    listEl.innerHTML = '<div class="muted" style="padding:0.6rem;">Noch keine Einträge im aktiven Filter.</div>';
    detailEl.innerHTML = '<p class="muted">Wähle links einen Eintrag aus (oder führe zuerst das Onboarding aus).</p>';
    return;
  }}
  if (!filtered.some(x => x.i === activeLoreIdx)) activeLoreIdx = filtered[0].i;
  listEl.innerHTML = filtered.map(({{it, i}}) => `
    <button class="side-item ${{i === activeLoreIdx ? 'active' : ''}}" onclick="activeLoreIdx=${{i}};renderLoreList();">
      ${{it.archived ? '📦 ' : ''}}${{esc(it.title)}} <span class="muted" style="font-size:0.75rem;">(${{esc(it.category)}})</span>
    </button>`).join('');
  const cur = DATA.lore[activeLoreIdx];
  const aliasHtml = cur.aliases.length ? `<p class="meta-line"><strong>Aliase / Kürzel:</strong> ${{cur.aliases.map(esc).join(', ')}}</p>` : '';
  detailEl.innerHTML = `<div class="meta-line">Pfad: <code>${{esc(cur.path)}}</code></div>${{aliasHtml}}${{cur.html}}`;
}}

let activeUnitIdx = 0;
function selectReaderUnit(idx) {{
  activeUnitIdx = idx;
  const listEl = document.getElementById('reader-list');
  const detailEl = document.getElementById('reader-detail');
  if (!DATA.units.length) {{
    listEl.innerHTML = '<div class="muted" style="padding:0.6rem;">Noch keine Kapitel.</div>';
    detailEl.innerHTML = '<p class="muted">Noch keine Kapitel oder Szenen vorhanden.</p>';
    return;
  }}
  listEl.innerHTML = DATA.units.map((u, i) => `
    <button class="side-item ${{i === activeUnitIdx ? 'active' : ''}}" onclick="selectReaderUnit(${{i}})">
      ${{esc(u.code)}} – ${{esc(u.title)}}
    </button>`).join('');
  const u = DATA.units[activeUnitIdx];
  const st = u.style;
  detailEl.innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.5rem;margin-bottom:1rem;">
      <div><span class="code">${{esc(u.code)}}</span> <strong style="font-size:1.2rem;">${{esc(u.title)}}</strong></div>
      <span class="pill st-${{esc(u.status)}}">${{STATUS_LABELS[u.status] || esc(u.status)}}</span>
    </div>
    <details style="margin-bottom:1.2rem;">
      <summary style="cursor:pointer;color:var(--accent);font-weight:600;">🔍 0-Token-Stil-Lupe, Beats &amp; Kanon-Status aufklappen</summary>
      <div style="margin-top:0.8rem;">
        <div class="loupe-grid">
          <div class="loupe-box"><h4>🗣️ Füllwörter</h4>${{st.fillers.length ? st.fillers.map(esc).join(', ') : '<span class="muted">Keine Auffälligkeiten</span>'}}</div>
          <div class="loupe-box"><h4>🤖 KI-Floskel-Radar</h4>${{st.cliches.length ? st.cliches.map(esc).join('<br>') : '<span class="muted">Sauber (0 Treffer)</span>'}}</div>
          <div class="loupe-box"><h4>🔁 Nah-Wiederholungen</h4>${{st.repetitions.length ? st.repetitions.map(esc).join(', ') : '<span class="muted">Keine Nah-Dopplungen</span>'}}</div>
          <div class="loupe-box"><h4>📏 Lange Sätze (&gt;35 W.)</h4>${{st.long_sentences.length ? st.long_sentences.map(esc).join('<br>') : '<span class="muted">Rhythmus im Rahmen</span>'}}</div>
        </div>
        ${{u.warnings.map(w => `<div class="warn-box" style="margin-bottom:0.4rem;">⚠️ ${{esc(w)}}</div>`).join('')}}
        <div class="loupe-box" style="margin-top:0.6rem;"><h4>🎼 Konzept &amp; Beats</h4>${{u.konzept_html}}<hr>${{u.beats_html}}</div>
        ${{u.sync_html ? `<div class="loupe-box" style="margin-top:0.6rem;"><h4>🛡️ Kanon- / Fakten-Sync</h4>${{u.sync_html}}</div>` : ''}}
      </div>
    </details>
    <div class="prose-view">${{u.prose_html}}</div>`;
}}

let activeDocIdx = 0;
function renderDocs() {{
  const listEl = document.getElementById('docs-list');
  const detailEl = document.getElementById('docs-detail');
  if (!DATA.docs.length) {{
    listEl.innerHTML = '';
    detailEl.innerHTML = '<p class="muted">Keine Projektdokumente gefunden.</p>';
  }} else {{
    listEl.innerHTML = DATA.docs.map((d, i) => `
      <button class="side-item ${{i === activeDocIdx ? 'active' : ''}}" onclick="activeDocIdx=${{i}};renderDocs();">
        ${{esc(d.label)}}
      </button>`).join('');
    const cur = DATA.docs[activeDocIdx];
    detailEl.innerHTML = `<div class="meta-line">Datei: <code>${{esc(cur.path)}}</code></div>${{cur.html}}`;
  }}
  const scansBox = document.getElementById('scans-section');
  if (DATA.scans.length) {{
    scansBox.innerHTML = `<h3 style="margin-top:2rem;">🖨️ Eingescannte Papier-Skizzen &amp; Visuelle Anker (${{DATA.scans.length}})</h3>
      <div class="scan-grid">${{DATA.scans.map(s => `
        <div class="scan-card">
          <img src="${{s.data_uri}}" alt="${{esc(s.name)}}">
          <div class="meta-line" style="margin-top:0.45rem;"><code>${{esc(s.path)}}</code></div>
        </div>`).join('')}}</div>`;
  }} else {{
    scansBox.innerHTML = '';
  }}
}}

renderCorkboard();
renderTimeline();
renderLoreList();
selectReaderUnit(0);
renderDocs();
</script>
</body>
</html>"""


def main() -> None:
    cfg = load_json(CONFIG_FILE, {
        "title": "[BUCHTITEL]",
        "author": "[Autor/in]",
        "profile": "unconfigured",
        "language": "de",
        "normseite_chars": 1500,
    })
    # Fallback auf Konzept_Vision.md Frontmatter, falls dort gepflegt
    kv_path = PROJECT_ROOT / "Projekt" / "Konzept_Vision.md"
    if kv_path.exists():
        kv_meta, _ = parse_frontmatter(kv_path.read_text(encoding="utf-8", errors="replace"))
        if kv_meta.get("format_profile") and cfg.get("profile") == "unconfigured":
            cfg["profile"] = kv_meta["format_profile"]
        if kv_meta.get("title") and cfg.get("title") == "[BUCHTITEL]":
            cfg["title"] = kv_meta["title"]

    rules = load_json(STYLE_RULES_FILE, {})
    lore_items, defined_sources = collect_lore()
    units = collect_units(cfg, rules, lore_items, defined_sources)
    docs, scans = collect_general_docs()

    comp_path = PROJECT_ROOT / "KOMPENDIUM.md"
    comp_html = md_to_html(comp_path.read_text(encoding="utf-8", errors="replace")) if comp_path.exists() else "<p>KOMPENDIUM.md nicht gefunden.</p>"

    html_out = render_html(cfg, units, lore_items, docs, scans, comp_html)
    OUTPUT_FILE.write_text(html_out, encoding="utf-8")
    print(f"[STUDIO] Aktualisiert: {OUTPUT_FILE.relative_to(PROJECT_ROOT)} ({len(units)} Einheiten, {len(lore_items)} Register-Eintraege)")


if __name__ == "__main__":
    main()
