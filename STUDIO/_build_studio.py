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
import difflib
import hashlib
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


def md_to_html(md: str, number_paras: bool = False) -> str:
    """Schlanker, sicherer Markdown-zu-HTML-Konverter (Stdlib only)."""
    lines = md.splitlines()
    out: list[str] = []
    in_code = False
    in_ul = False
    in_ol = False
    in_table = False
    para_idx = 0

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
            para_idx += 1
            if number_paras:
                out.append(f"<p data-para='{para_idx}'>{inline(stripped)}</p>")
            else:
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


def collect_unit_dialogs(sub: Path, raw_text: str, text_p: Path | None, code: str, known_names: list[str]) -> dict:
    """Liest 02_dialoge.json (B1) inkl. Zeitstempel-/Hash-Sync-Waechter oder nutzt Heuristik-Fallback."""
    if not text_p or not text_p.exists():
        return {"status": "empty", "text_mtime": "", "dialog_mtime": "", "speakers": {}, "entries": []}

    full_raw = text_p.read_text(encoding="utf-8", errors="replace")
    text_hash = hashlib.sha1(full_raw.encode("utf-8")).hexdigest()[:12]
    text_mtime_ts = text_p.stat().st_mtime
    text_mtime_str = datetime.fromtimestamp(text_mtime_ts).strftime("%Y-%m-%d %H:%M:%S")

    dlg_p = sub / "02_dialoge.json"
    if dlg_p.exists():
        try:
            d = json.loads(dlg_p.read_text(encoding="utf-8"))
        except Exception:
            d = {}
        dlg_mtime_ts = dlg_p.stat().st_mtime
        dlg_mtime_str = str(d.get("dialog_updated_at") or datetime.fromtimestamp(dlg_mtime_ts).strftime("%Y-%m-%d %H:%M:%S"))
        saved_hash = str(d.get("source_hash") or "")
        is_synced = (saved_hash == text_hash) if saved_hash else (dlg_mtime_ts >= text_mtime_ts)
        entries = []
        for i, e in enumerate(d.get("entries", []), 1):
            txt = str(e.get("text") or "").strip()
            if not txt:
                continue
            entries.append({
                "id": str(e.get("id") or f"{code}-{i:02d}"),
                "speaker": str(e.get("speaker") or "Unbekannt"),
                "kind": str(e.get("kind") or "dialog").lower(),
                "para": int(e.get("para") or 0),
                "text": txt,
                "direction": str(e.get("direction") or ""),
            })
        return {
            "status": "synced" if is_synced else "stale",
            "text_mtime": text_mtime_str,
            "dialog_mtime": dlg_mtime_str,
            "source_updated_at": str(d.get("source_updated_at") or ""),
            "speakers": d.get("speakers", {}) if isinstance(d.get("speakers"), dict) else {},
            "entries": entries,
        }

    # Heuristik-Fallback fuer Roh-Entwuerfe ohne 02_dialoge.json
    clean = re.sub(r"^#+\s+.*$", "", raw_text, flags=re.MULTILINE).strip()
    if not clean or (clean.startswith("*(") and clean.endswith(")*") and len(clean) < 300):
        return {"status": "empty", "text_mtime": text_mtime_str, "dialog_mtime": "", "speakers": {}, "entries": []}

    entries = []
    para_idx = 0
    for block in re.split(r"\r?\n\s*\r?\n", raw_text):
        st = block.strip()
        if not st or st.startswith("#"):
            continue
        para_idx += 1
        quotes = re.findall(r"[„»\"]([^“«\"]+)[“«\"]", st)
        if not quotes:
            continue
        guessed = "Unbekannt (Entwurf)"
        for nm in known_names:
            if len(nm) >= 3 and re.search(rf"\b{re.escape(nm)}\b", st):
                guessed = nm
                break
        joined = " ".join(q.strip() for q in quotes if q.strip())
        if joined:
            entries.append({
                "id": f"{code}-H{len(entries) + 1:02d}",
                "speaker": guessed,
                "kind": "dialog",
                "para": para_idx,
                "text": joined,
                "direction": "Heuristik (ungeprüft)",
            })
    return {
        "status": "heuristic" if entries else "empty",
        "text_mtime": text_mtime_str,
        "dialog_mtime": "",
        "speakers": {},
        "entries": entries,
    }


def build_word_diff_html(old_text: str, new_text: str) -> str:
    """Erzeugt einen lesbaren Rot/Gruen-Wort-Diff (alt -> neu) mit Python difflib."""
    def _clean_body(t: str) -> str:
        _, b = parse_frontmatter(t)
        return b.strip()

    old_b = _clean_body(old_text)
    new_b = _clean_body(new_text)
    old_toks = re.findall(r"\S+|\s+", old_b)
    new_toks = re.findall(r"\S+|\s+", new_b)
    sm = difflib.SequenceMatcher(None, old_toks, new_toks, autojunk=False)
    parts: list[str] = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            parts.append(html.escape("".join(old_toks[i1:i2])))
        elif tag == "delete":
            seg = "".join(old_toks[i1:i2])
            parts.append(f"<del class='diff-del'>{html.escape(seg)}</del>")
        elif tag == "insert":
            seg = "".join(new_toks[j1:j2])
            parts.append(f"<ins class='diff-ins'>{html.escape(seg)}</ins>")
        elif tag == "replace":
            seg_o = "".join(old_toks[i1:i2])
            seg_n = "".join(new_toks[j1:j2])
            parts.append(f"<del class='diff-del'>{html.escape(seg_o)}</del><ins class='diff-ins'>{html.escape(seg_n)}</ins>")
    joined = "".join(parts)
    # Absaetze als <p> gliedern
    paras = [p.strip() for p in re.split(r"\r?\n\s*\r?\n", joined) if p.strip()]
    return "\n".join(f"<p>{p.replace(chr(10), '<br>')}</p>" for p in paras)


def collect_unit_history(sub: Path, text_p: Path | None, words: int) -> dict:
    """Sichert automatisch 1 Tages-Snapshot pro Bearbeitungstag in Archiv/Zeitreise/<Kapitel>/ und liefert max. 10 fruehere Fassungen inkl. Diff."""
    zr_dir = PROJECT_ROOT / "Archiv" / "Zeitreise" / sub.name
    if not text_p or not text_p.exists() or words <= 0:
        return {"dir": zr_dir.relative_to(PROJECT_ROOT).as_posix(), "total": 0, "snapshots": []}

    cur_raw = text_p.read_text(encoding="utf-8", errors="replace")
    cur_hash = hashlib.sha1(cur_raw.strip().encode("utf-8")).hexdigest()[:12]
    cur_mtime = datetime.fromtimestamp(text_p.stat().st_mtime)
    cur_date_str = cur_mtime.strftime("%Y-%m-%d")

    zr_dir.mkdir(parents=True, exist_ok=True)
    existing_files = sorted(zr_dir.glob("*.md"))
    existing_hashes = {
        hashlib.sha1(p.read_text(encoding="utf-8", errors="replace").strip().encode("utf-8")).hexdigest()[:12]
        for p in existing_files
    }
    # Automatischer Tages-Snapshot nur bei echtem neuem Inhalt (1x pro Datum der Textdatei)
    if cur_hash not in existing_hashes:
        daily_snap = zr_dir / f"{cur_date_str}_text.md"
        daily_snap.write_text(cur_raw, encoding="utf-8")
        existing_files = sorted(zr_dir.glob("*.md"))

    # Nur echte fruehere Fassungen (Hash != aktuell) fuer die Zeitreise-Ansicht sammeln, neueste zuerst, max. 10
    older_snaps: list[dict] = []
    for p in reversed(existing_files):
        raw_s = p.read_text(encoding="utf-8", errors="replace")
        h_s = hashlib.sha1(raw_s.strip().encode("utf-8")).hexdigest()[:12]
        if h_s == cur_hash:
            continue
        _, body_s = parse_frontmatter(raw_s)
        w_s = len(re.findall(r"\b[\wäöüÄÖÜß-]+\b", re.sub(r"^#+\s+.*$", "", body_s, flags=re.MULTILINE)))
        m_dt = re.match(r"^(\d{4}-\d{2}-\d{2})(?:[_-](.+))?$", p.stem)
        date_lbl = m_dt.group(1) if m_dt else datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d")
        note_lbl = (m_dt.group(2) or "Tagesstand").replace("_", " ") if m_dt else p.stem
        older_snaps.append({
            "filename": p.name,
            "date": date_lbl,
            "label": note_lbl,
            "words": w_s,
            "delta_words": words - w_s,
            "html": md_to_html(body_s),
            "diff_html": build_word_diff_html(raw_s, cur_raw),
            "raw_text": raw_s,
        })

    return {
        "dir": zr_dir.relative_to(PROJECT_ROOT).as_posix(),
        "total": len(older_snaps),
        "snapshots": older_snaps[:10],
    }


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

            # 4. Stimmen- & Dialog-Sync (B1: 02_dialoge.json + Zeitstempel-/Hash-Waechter)
            known_char_names = [e["name"].split()[0] for e in castable_entities if e["name"]]
            unit_code = str(meta.get("chapter") or sub.name.split("_")[0])
            dialog_info = collect_unit_dialogs(sub, raw_text, text_p, unit_code, known_char_names)
            if dialog_info["status"] == "stale":
                warnings.append(
                    f"Dialog-Sync veraltet: text.md ({dialog_info['text_mtime']}) ist neuer als 02_dialoge.json ({dialog_info['dialog_mtime']})."
                )

            if is_fountain:
                prose_html = f"<pre class='fountain-view'>{html.escape(raw_text)}</pre>"
            else:
                prose_html = md_to_html(raw_text, number_paras=True) if words > 0 else "<p class='muted'><em>Noch kein ausformulierter Text vorhanden.</em></p>"

            history_info = collect_unit_history(sub, text_p, words)

            units.append({
                "folder": sub.name,
                "code": unit_code,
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
                "dialogs": dialog_info,
                "history": history_info,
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

    # Optionaler Begleit-Ordner Projektskizzen/ (Essays, Abhandlungen, Moodboards) ohne Duplikate einbinden
    psk_dir = PROJECT_ROOT / "Projektskizzen"
    if psk_dir.exists():
        for md_p in sorted(psk_dir.glob("*.md")):
            rel_p = md_p.relative_to(PROJECT_ROOT).as_posix()
            doc_targets.append((rel_p, f"Projektskizze: {md_p.stem.replace('_', ' ')}"))

    # Auch Plot-Architektur / Kapitelliste / Serien-Modus einbinden, falls vorhanden
    for extra in (
        "04_Manuskript/00_Plot_Architektur.md",
        "03_Bibel/Serien_Modus.md",
    ):
        if (PROJECT_ROOT / extra).exists():
            doc_targets.append((extra, Path(extra).stem.replace("_", " ")))
    mdir_ol = PROJECT_ROOT / "04_Manuskript"
    if mdir_ol.exists():
        for ol_p in sorted(mdir_ol.glob("01_Kapitelliste*.md")):
            doc_targets.append((ol_p.relative_to(PROJECT_ROOT).as_posix(), ol_p.stem.replace("_", " ")))

    for rel, label in doc_targets:
        p = PROJECT_ROOT / rel
        if p.exists() and p.stat().st_size <= MAX_MD_BYTES:
            _, body = parse_frontmatter(p.read_text(encoding="utf-8", errors="replace"))
            docs.append({"path": rel, "label": label, "html": md_to_html(body)})

    return docs, scans


def _strip_md_inline(s: str) -> str:
    s = re.sub(r"`([^`]+)`", r"\1", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
    s = re.sub(r"\*([^*]+)\*", r"\1", s)
    s = re.sub(r"\*+", "", s)
    return s.strip()


def collect_relationship_matrix() -> dict:
    """Parst die erste Markdown-Tabelle aus Beziehungsmatrix.md (Entfernungs-Matrix Zeile -> Spalte)."""
    for root_name in ("03_Bibel", "03_Wissensbasis", "03_Ensemble_Sets"):
        rdir = PROJECT_ROOT / root_name
        if not rdir.exists():
            continue
        candidates = sorted(rdir.rglob("Beziehungsmatrix.md"))
        if not candidates:
            continue
        p = candidates[0]
        raw = p.read_text(encoding="utf-8", errors="replace")
        headers: list[str] = []
        rows: list[dict] = []
        in_tbl = False
        for line in raw.splitlines():
            st = line.strip()
            if st.startswith("|") and st.endswith("|"):
                cells = [c.strip() for c in st.strip("|").split("|")]
                if all(re.match(r"^:?-{2,}:?$", c) for c in cells if c):
                    continue
                if not in_tbl:
                    headers = [_strip_md_inline(c) for c in cells[1:]]
                    in_tbl = True
                else:
                    rows.append({
                        "name": _strip_md_inline(cells[0]),
                        "cells": [_strip_md_inline(c) for c in cells[1:]],
                    })
            elif in_tbl:
                break
        if headers and rows:
            return {
                "path": p.relative_to(PROJECT_ROOT).as_posix(),
                "headers": headers,
                "rows": rows,
            }
    return {"path": "", "headers": [], "rows": []}


def collect_character_timeline() -> dict:
    """Parst Zeitleiste_Figuren.md (Figur | Start | Ende | Typ | Ereignis) fuer den 4-Stufen-Zeitstrahl."""
    for root_name in ("03_Bibel", "03_Wissensbasis", "03_Ensemble_Sets"):
        rdir = PROJECT_ROOT / root_name
        if not rdir.exists():
            continue
        candidates = sorted(rdir.rglob("Zeitleiste_Figuren.md"))
        if not candidates:
            continue
        p = candidates[0]
        raw = p.read_text(encoding="utf-8", errors="replace")
        events: list[dict] = []
        figures: list[str] = []
        births: dict[str, int] = {}
        in_tbl = False
        header_seen = False
        for line in raw.splitlines():
            st = line.strip()
            if st.startswith("|") and st.endswith("|"):
                cells = [c.strip() for c in st.strip("|").split("|")]
                if all(re.match(r"^:?-{2,}:?$", c) for c in cells if c):
                    continue
                if not header_seen:
                    header_seen = True
                    in_tbl = True
                    continue
                if len(cells) >= 5:
                    fig = _strip_md_inline(cells[0])
                    start = cells[1].strip()
                    end = cells[2].strip()
                    etype = cells[3].strip().lower() or "epoche"
                    text = _strip_md_inline(cells[4])
                    if fig and start:
                        if fig not in figures:
                            figures.append(fig)
                        if etype == "geburt":
                            m_y = re.match(r"^(\d{3,4})", start)
                            if m_y:
                                births[fig] = int(m_y.group(1))
                        events.append({
                            "figure": fig,
                            "start": start,
                            "end": end,
                            "type": etype,
                            "text": text,
                        })
            elif in_tbl:
                break
        if events:
            return {
                "path": p.relative_to(PROJECT_ROOT).as_posix(),
                "figures": figures,
                "births": births,
                "events": events,
            }
    return {"path": "", "figures": [], "births": {}, "events": []}


def collect_chapter_outline() -> dict:
    """Parst 04_Manuskript/01_Kapitelliste*.md (Teile + K01..K36) fuer den Kapitel-Faden."""
    mdir = PROJECT_ROOT / "04_Manuskript"
    if not mdir.exists():
        return {"path": "", "parts": [], "chapters": []}
    candidates = sorted(mdir.glob("01_Kapitelliste*.md"))
    if not candidates:
        return {"path": "", "parts": [], "chapters": []}
    p = candidates[0]
    raw = p.read_text(encoding="utf-8", errors="replace")

    parts: list[dict] = []
    chapters: list[dict] = []
    cur_part_id = ""
    cur_part_title = ""
    cur_ch: dict | None = None

    for line in raw.splitlines():
        st = line.strip()
        if st.startswith("## "):
            if cur_ch:
                chapters.append(cur_ch)
                cur_ch = None
            ptitle = _strip_md_inline(st[3:])
            pid = f"part-{len(parts) + 1}"
            cur_part_id = pid
            cur_part_title = ptitle
            parts.append({"id": pid, "title": ptitle, "tone": ""})
            continue
        if parts and not cur_ch and st.startswith("*") and st.endswith("*") and len(st) > 2:
            if not parts[-1]["tone"]:
                parts[-1]["tone"] = _strip_md_inline(st)
            continue
        if st.startswith("### "):
            if cur_ch:
                chapters.append(cur_ch)
            heading = _strip_md_inline(st[4:])
            m_code = re.match(r"^(K\d+[a-zA-Z]?)\s*[–—-]\s*(.+)$", heading)
            code = m_code.group(1) if m_code else f"K{len(chapters) + 1:02d}"
            title = m_code.group(2).strip() if m_code else heading
            cur_ch = {
                "code": code,
                "title": title,
                "part_id": cur_part_id,
                "part_title": cur_part_title,
                "location_date": "",
                "figures": "",
                "summary": "",
            }
            continue
        if cur_ch and st.startswith("- "):
            item = st[2:].strip()
            m_loc = re.match(r"^\*\*Ort\s*/\s*Datum:\*\*\s*(.+)$", item)
            m_fig = re.match(r"^\*\*Figuren:\*\*\s*(.+)$", item)
            m_act = re.match(r"^\*\*Handlung:\*\*\s*(.+)$", item)
            if m_loc:
                cur_ch["location_date"] = _strip_md_inline(m_loc.group(1))
            elif m_fig:
                cur_ch["figures"] = _strip_md_inline(m_fig.group(1))
            elif m_act:
                cur_ch["summary"] = _strip_md_inline(m_act.group(1))

    if cur_ch:
        chapters.append(cur_ch)

    return {
        "path": p.relative_to(PROJECT_ROOT).as_posix(),
        "parts": parts,
        "chapters": chapters,
    }


def render_html(cfg: dict, units: list[dict], lore_items: list[dict], docs: list[dict], scans: list[dict], compendium_html: str, matrix_data: dict, char_timeline: dict, chapter_outline: dict) -> str:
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
        "matrix": matrix_data,
        "char_timeline": char_timeline,
        "chapter_outline": chapter_outline,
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
  nav {{ display: flex; flex-wrap: wrap; gap: 0.4rem; padding: 0.65rem 1.5rem; background: var(--panel); border-bottom: 1px solid var(--border); }}
  nav button, .btn {{ background: var(--panel-2); color: var(--text); border: 1px solid var(--border); padding: 0.4rem 0.78rem; border-radius: 8px; cursor: pointer; font-size: 0.85rem; white-space: nowrap; }}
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
  input[type="search"], select {{ background: var(--panel-2); border: 1px solid var(--border); color: var(--text); padding: 0.45rem 0.8rem; border-radius: 8px; font-size: 0.86rem; }}
  input[type="search"] {{ min-width: 280px; }}
  .chip-bar {{ display: flex; flex-wrap: wrap; gap: 0.4rem; align-items: center; margin-bottom: 0.9rem; }}
  .chip {{ background: var(--panel-2); color: var(--muted); border: 1px solid var(--border); padding: 0.25rem 0.65rem; border-radius: 999px; cursor: pointer; font-size: 0.8rem; transition: all 0.12s; }}
  .chip.on {{ background: var(--accent); color: #fff; border-color: var(--accent); font-weight: 600; }}
  .chip-action {{ background: transparent; color: var(--accent); border: 1px dashed var(--border); padding: 0.22rem 0.55rem; border-radius: 999px; cursor: pointer; font-size: 0.78rem; }}
  .matrix-wrap {{ overflow: auto; max-height: 74vh; border: 1px solid var(--border); border-radius: 10px; background: var(--panel); }}
  .matrix-tbl {{ border-collapse: separate; border-spacing: 0; font-size: 0.82rem; width: max-content; min-width: 100%; }}
  .matrix-tbl th, .matrix-tbl td {{ border-right: 1px solid var(--border); border-bottom: 1px solid var(--border); padding: 0.5rem 0.65rem; vertical-align: top; min-width: 170px; max-width: 230px; }}
  .matrix-tbl thead th {{ position: sticky; top: 0; z-index: 5; background: var(--panel-2); color: var(--accent); font-weight: 700; }}
  .matrix-tbl th.row-head {{ position: sticky; left: 0; z-index: 4; background: var(--panel-2); color: var(--text); font-weight: 700; min-width: 155px; max-width: 180px; }}
  .matrix-tbl thead th.corner {{ left: 0; z-index: 6; }}
  .matrix-tbl td.diag {{ background: var(--panel-2); text-align: center; color: var(--muted); opacity: 0.55; }}
  .matrix-tbl td.hl-cross, .matrix-tbl th.hl-cross {{ background: rgba(110, 168, 254, 0.13); }}
  .matrix-tbl td.hl-cell {{ background: rgba(110, 168, 254, 0.28); outline: 1px solid var(--accent); }}
  .zoom-bar {{ display: flex; flex-wrap: wrap; gap: 0.5rem; align-items: center; margin-bottom: 0.9rem; background: var(--panel); border: 1px solid var(--border); padding: 0.65rem 0.9rem; border-radius: 10px; }}
  .zoom-btn {{ background: var(--panel-2); color: var(--text); border: 1px solid var(--border); padding: 0.35rem 0.75rem; border-radius: 7px; cursor: pointer; font-size: 0.84rem; }}
  .zoom-btn.active {{ background: var(--accent); color: #fff; border-color: var(--accent); font-weight: 600; }}
  .tl-legend {{ display: flex; flex-wrap: wrap; gap: 0.7rem; font-size: 0.78rem; color: var(--muted); margin-left: auto; }}
  .tl-dot {{ display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 4px; vertical-align: middle; }}
  .tl-shell {{ background: var(--panel); border: 1px solid var(--border); border-radius: 12px; overflow: hidden; }}
  .tl-scroll {{ overflow-x: auto; position: relative; }}
  .tl-grid {{ position: relative; min-width: 920px; }}
  .tl-axis {{ display: flex; border-bottom: 1px solid var(--border); background: var(--panel-2); position: sticky; top: 0; z-index: 4; }}
  .tl-label-col {{ width: 205px; min-width: 205px; padding: 0.55rem 0.8rem; font-size: 0.83rem; font-weight: 600; border-right: 1px solid var(--border); background: var(--panel-2); position: sticky; left: 0; z-index: 3; display: flex; flex-direction: column; justify-content: center; }}
  .tl-age-badge {{ font-size: 0.73rem; color: var(--accent); font-weight: 500; }}
  .tl-track-col {{ flex: 1; position: relative; min-height: 46px; }}
  .tl-axis .tl-track-col {{ min-height: 34px; }}
  .tl-row {{ display: flex; border-bottom: 1px solid var(--border); }}
  .tl-row:last-child {{ border-bottom: none; }}
  .tl-tick {{ position: absolute; top: 0; bottom: 0; border-left: 1px dashed var(--border); font-size: 0.74rem; color: var(--muted); padding: 6px 0 0 5px; pointer-events: none; }}
  .tl-bar {{ position: absolute; top: 11px; height: 24px; border-radius: 6px; padding: 0 7px; font-size: 0.74rem; line-height: 24px; color: #fff; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; cursor: pointer; opacity: 0.92; box-shadow: 0 1px 3px rgba(0,0,0,0.3); }}
  .tl-bar:hover {{ opacity: 1; outline: 2px solid #fff; z-index: 5; }}
  .tl-marker {{ position: absolute; top: 15px; width: 15px; height: 15px; transform: translateX(-50%) rotate(45deg); border-radius: 3px; cursor: pointer; border: 2px solid var(--panel); box-shadow: 0 1px 4px rgba(0,0,0,0.45); z-index: 2; }}
  .tl-marker:hover {{ transform: translateX(-50%) rotate(45deg) scale(1.28); z-index: 6; }}
  .tl-crosshair {{ position: absolute; top: 0; bottom: 0; width: 1px; background: var(--accent); pointer-events: none; z-index: 7; display: none; }}
  .tl-crosshair-tag {{ position: absolute; top: 4px; left: 6px; background: var(--accent); color: #fff; font-size: 0.72rem; font-weight: 700; padding: 2px 6px; border-radius: 5px; white-space: nowrap; }}
  .tl-detail {{ margin-top: 0.9rem; background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 0.9rem 1.1rem; font-size: 0.88rem; min-height: 68px; }}
  .voice-split {{ display: grid; grid-template-columns: minmax(320px, 1fr) minmax(360px, 1.15fr); gap: 1.15rem; align-items: stretch; }}
  @media (max-width: 960px) {{ .voice-split {{ grid-template-columns: 1fr; }} }}
  .voice-pane {{ background: var(--panel); border: 1px solid var(--border); border-radius: 12px; display: flex; flex-direction: column; height: 68vh; min-height: 420px; overflow: hidden; }}
  .voice-pane-head {{ padding: 0.75rem 1rem; background: var(--panel-2); border-bottom: 1px solid var(--border); display: flex; justify-content: space-between; align-items: center; gap: 0.6rem; flex-wrap: wrap; }}
  .voice-pane-body {{ padding: 0.9rem 1rem; overflow-y: auto; flex: 1; }}
  .voice-item {{ border: 1px solid var(--border); border-left: 4px solid var(--accent); border-radius: 8px; padding: 0.65rem 0.8rem; margin-bottom: 0.6rem; cursor: pointer; background: var(--panel-2); transition: background 0.12s, border-color 0.12s; }}
  .voice-item:hover {{ background: rgba(110, 168, 254, 0.10); }}
  .voice-item.active {{ background: rgba(110, 168, 254, 0.20); border-color: var(--accent); box-shadow: 0 0 0 1px var(--accent); }}
  .voice-item.interjection {{ opacity: 0.46; border-style: dashed; }}
  .voice-item.interjection:hover {{ opacity: 0.78; }}
  .voice-item-head {{ display: flex; justify-content: space-between; align-items: center; gap: 0.4rem; font-size: 0.78rem; margin-bottom: 0.25rem; flex-wrap: wrap; }}
  .voice-speaker {{ font-weight: 700; }}
  .voice-dir {{ font-size: 0.76rem; color: var(--muted); font-style: italic; margin-top: 0.25rem; }}
  .voice-metrics {{ display: flex; flex-wrap: wrap; gap: 0.6rem; margin-bottom: 0.85rem; }}
  .voice-metric-card {{ background: var(--panel); border: 1px solid var(--border); border-radius: 9px; padding: 0.45rem 0.75rem; font-size: 0.8rem; display: flex; align-items: center; gap: 0.55rem; }}
  .voice-sync-bar {{ display: flex; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 0.75rem; font-size: 0.8rem; }}
  .voice-sync-pill {{ padding: 0.22rem 0.6rem; border-radius: 999px; border: 1px solid var(--border); background: var(--panel); }}
  .voice-sync-pill.synced {{ border-color: var(--ok); color: var(--ok); }}
  .voice-sync-pill.stale {{ border-color: var(--orange); color: var(--orange); font-weight: 600; }}
  .voice-sync-pill.heuristic {{ border-color: var(--warn); color: var(--warn); }}
  .voice-para-hl {{ background: rgba(110, 168, 254, 0.22); border-left: 3px solid var(--accent); padding: 0.45rem 0.75rem; border-radius: 6px; transition: background 0.25s; }}
  .zr-box {{ background: var(--panel-2); border: 1px solid var(--border); border-radius: 10px; padding: 0.9rem 1rem; margin-top: 0.75rem; }}
  .zr-view {{ background: var(--panel); border: 1px solid var(--border); border-radius: 8px; padding: 1rem 1.25rem; max-height: 52vh; overflow-y: auto; margin-top: 0.7rem; }}
  del.diff-del {{ background: rgba(250, 82, 82, 0.22); color: #ff8787; text-decoration: line-through; padding: 0.05rem 0.2rem; border-radius: 3px; }}
  ins.diff-ins {{ background: rgba(64, 192, 87, 0.22); color: #69db7c; text-decoration: none; padding: 0.05rem 0.2rem; border-radius: 3px; }}
  body.light del.diff-del {{ background: rgba(250, 82, 82, 0.16); color: #c92a2a; }}
  body.light ins.diff-ins {{ background: rgba(64, 192, 87, 0.18); color: #2b8a3e; }}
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
  <button data-tab="chartimeline">📊 Figuren-Zeitstrahl</button>
  <button data-tab="matrix">🕸️ Beziehungsmatrix</button>
  <button data-tab="timeline">⏱️ Kapitel-Faden</button>
  <button data-tab="voices">🎙️ Stimmen &amp; Dialoge</button>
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

  <section id="tab-chartimeline" class="tab">
    <div id="ct-root"></div>
  </section>

  <section id="tab-matrix" class="tab">
    <div id="mx-root"></div>
  </section>

  <section id="tab-timeline" class="tab">
    <div class="reader" id="timeline-list"></div>
  </section>

  <section id="tab-voices" class="tab">
    <div id="voices-root"></div>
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

let tlSelectedPart = 'all';
function renderTimeline() {{
  const box = document.getElementById('timeline-list');
  const ol = DATA.chapter_outline || {{ path: '', parts: [], chapters: [] }};
  if (ol.chapters && ol.chapters.length) {{
    const qInput = document.getElementById('tl-search');
    const q = (qInput ? qInput.value : '').toLowerCase().trim();
    const unitByCode = {{}};
    DATA.units.forEach((u, idx) => {{ unitByCode[String(u.code || '').toUpperCase()] = {{ u, idx }}; }});

    const filtered = ol.chapters.filter(ch => {{
      if (tlSelectedPart !== 'all' && ch.part_id !== tlSelectedPart) return false;
      if (!q) return true;
      const hay = (ch.code + ' ' + ch.title + ' ' + ch.location_date + ' ' + ch.figures + ' ' + ch.summary + ' ' + ch.part_title).toLowerCase();
      return hay.includes(q);
    }});

    const partChips = `
      <div class="chip-bar" style="margin-top:0.5rem;">
        <button class="chip ${{tlSelectedPart === 'all' ? 'on' : ''}}" onclick="tlSelectedPart='all';renderTimeline();">Alle Teile (${{ol.chapters.length}})</button>
        ${{ol.parts.map(pt => {{
          const shortLbl = pt.title.split('–')[0].trim();
          const cnt = ol.chapters.filter(c => c.part_id === pt.id).length;
          return `<button class="chip ${{tlSelectedPart === pt.id ? 'on' : ''}}" onclick="tlSelectedPart='${{pt.id}}';renderTimeline();">${{esc(shortLbl)}} (${{cnt}})</button>`;
        }}).join('')}}
      </div>`;

    let groupsHtml = '';
    const seenParts = [];
    filtered.forEach(ch => {{
      if (!seenParts.includes(ch.part_id)) seenParts.push(ch.part_id);
    }});

    seenParts.forEach(pid => {{
      const pObj = ol.parts.find(x => x.id === pid) || {{ title: '', tone: '' }};
      const chs = filtered.filter(c => c.part_id === pid);
      groupsHtml += `
        <div style="margin:1.5rem 0 0.8rem 0;padding-bottom:0.35rem;border-bottom:1px solid var(--border);">
          <h3 style="margin:0;color:var(--accent);">${{esc(pObj.title)}}</h3>
          ${{pObj.tone ? `<div class="meta-line" style="font-style:italic;margin-top:0.15rem;">${{esc(pObj.tone)}}</div>` : ''}}
        </div>`;
      groupsHtml += chs.map(ch => {{
        const match = unitByCode[String(ch.code || '').toUpperCase()];
        const statusKey = match ? match.u.status : 'geplant';
        const statusLbl = match ? (STATUS_LABELS[statusKey] || esc(statusKey)) : '⚪ Vorläufig geplant';
        const openLink = match
          ? `<div class="meta-line" style="margin-top:0.3rem;"><a href="#" onclick="openUnitInReader(${{match.idx}});return false;" style="color:var(--accent);">📖 Im Lesemodus öffnen (${{match.u.words}} Wörter) →</a></div>`
          : '';
        return `
          <div class="timeline-item">
            <div>
              <span class="code">${{esc(ch.code)}}</span> <strong>${{esc(ch.title)}}</strong>
              <span class="pill st-${{esc(statusKey)}}" style="margin-left:0.4rem;">${{statusLbl}}</span>
            </div>
            ${{ch.location_date ? `<div class="meta-line">📍 ${{esc(ch.location_date)}}</div>` : ''}}
            ${{ch.figures ? `<div class="meta-line">🎭 ${{esc(ch.figures)}}</div>` : ''}}
            ${{ch.summary ? `<div style="margin-top:0.3rem;font-size:0.9rem;">${{esc(ch.summary)}}</div>` : ''}}
            ${{openLink}}
          </div>`;
      }}).join('');
    }});

    if (!groupsHtml) {{
      groupsHtml = '<p class="muted">Keine Kapitel für diesen Filter gefunden.</p>';
    }}

    const refUnit = unitByCode['K00'];
    const refBanner = refUnit
      ? `<div class="meta-line" style="margin-bottom:0.6rem;">Stil-Referenz vorhanden: <span class="code">K00</span> ${{esc(refUnit.u.title)}} (<a href="#" onclick="openUnitInReader(${{refUnit.idx}});return false;" style="color:var(--accent);">im Lesemodus öffnen →</a>)</div>`
      : '';

    const keepFocus = document.activeElement && document.activeElement.id === 'tl-search';
    const selStart = keepFocus ? qInput.selectionStart : null;
    box.innerHTML = `
      <h2 style="margin-top:0;">⏱️ Kapitel-Faden – Vorläufige 36-Kapitel-Liste</h2>
      <div class="meta-line" style="margin-bottom:0.6rem;">Quelle: <code>${{esc(ol.path)}}</code> · <strong>${{filtered.length}}</strong> von ${{ol.chapters.length}} Kapiteln sichtbar</div>
      ${{refBanner}}
      <div class="toolbar" style="margin-bottom:0.4rem;">
        <input type="search" id="tl-search" value="${{esc(qInput ? qInput.value : '')}}" placeholder="Kapitel, Figur, Ort oder Stichwort filtern …" oninput="renderTimeline()">
      </div>
      ${{partChips}}
      ${{groupsHtml}}`;
    if (keepFocus) {{
      const ni = document.getElementById('tl-search');
      if (ni) {{ ni.focus(); if (selStart !== null) ni.setSelectionRange(selStart, selStart); }}
    }}
    return;
  }}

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
let zrSnapIdx = 0;
let zrMode = 'diff'; // diff | raw

function renderZeitreiseView() {{
  const box = document.getElementById('zr-content');
  if (!box) return;
  const u = DATA.units[activeUnitIdx];
  const snaps = (u && u.history && u.history.snapshots) ? u.history.snapshots : [];
  if (!snaps.length) return;
  if (zrSnapIdx >= snaps.length) zrSnapIdx = 0;
  const s = snaps[zrSnapIdx];
  const deltaStr = s.delta_words >= 0 ? `+${{s.delta_words}}` : `${{s.delta_words}}`;
  const legend = zrMode === 'diff'
    ? `<div class="meta-line" style="margin-bottom:0.5rem;">Vergleich: <strong>${{esc(s.date)}} (${{esc(s.label)}})</strong> → <strong>Heute (${{u.words}} W., Delta ${{deltaStr}} W.)</strong> · <del class="diff-del">gestrichen</del> <ins class="diff-ins">neu hinzugekommen</ins></div>`
    : `<div class="meta-line" style="margin-bottom:0.5rem;">Historische Fassung vom <strong>${{esc(s.date)}}</strong> (<code>${{esc(s.filename)}}</code> · ${{s.words}} Wörter)</div>`;
  box.innerHTML = legend + `<div class="zr-view prose-view">${{zrMode === 'diff' ? s.diff_html : s.html}}</div>`;
}}

function copyZeitreiseSnap(btn) {{
  const u = DATA.units[activeUnitIdx];
  const snaps = (u && u.history && u.history.snapshots) ? u.history.snapshots : [];
  const s = snaps[zrSnapIdx];
  if (!s) return;
  navigator.clipboard.writeText(s.raw_text || '').then(() => {{
    const old = btn.textContent;
    btn.textContent = '✅ Kopiert!';
    setTimeout(() => {{ btn.textContent = old; }}, 1500);
  }}).catch(() => {{
    alert('Kopieren nicht möglich – Datei liegt direkt in ' + (u.history.dir || 'Archiv/Zeitreise'));
  }});
}}

function selectReaderUnit(idx) {{
  activeUnitIdx = idx;
  zrSnapIdx = 0;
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
  const hist = u.history || {{ dir: '', total: 0, snapshots: [] }};
  const snaps = hist.snapshots || [];
  const zrBlock = snaps.length ? `
    <details id="zr-details" style="margin-bottom:1.2rem;">
      <summary style="cursor:pointer;color:var(--accent);font-weight:600;">🕰️ Zeitreise (${{hist.total}} frühere Fassung${{hist.total === 1 ? '' : 'en'}} &amp; Rot/Grün-Diff aufklappen)</summary>
      <div class="zr-box">
        <div class="toolbar" style="margin-bottom:0.4rem;">
          <select id="zr-select" onchange="zrSnapIdx=parseInt(this.value,10);renderZeitreiseView();">
            ${{snaps.map((s, i) => {{
              const dStr = s.delta_words >= 0 ? `+${{s.delta_words}}` : `${{s.delta_words}}`;
              return `<option value="${{i}}">${{esc(s.date)}} · ${{esc(s.label)}} (${{s.words}} W. · ${{dStr}} W. bis heute)</option>`;
            }}).join('')}}
          </select>
          <button class="zoom-btn ${{zrMode==='diff'?'active':''}}" id="zr-btn-diff" onclick="zrMode='diff';document.getElementById('zr-btn-diff').classList.add('active');document.getElementById('zr-btn-raw').classList.remove('active');renderZeitreiseView();">🔀 Rot/Grün-Diff</button>
          <button class="zoom-btn ${{zrMode==='raw'?'active':''}}" id="zr-btn-raw" onclick="zrMode='raw';document.getElementById('zr-btn-raw').classList.add('active');document.getElementById('zr-btn-diff').classList.remove('active');renderZeitreiseView();">📄 Alte Fassung pur</button>
          <button class="btn" style="margin-left:auto;" onclick="copyZeitreiseSnap(this)">📋 Alte Fassung kopieren</button>
        </div>
        <div class="meta-line" style="margin-bottom:0.5rem;">Archiv: <code>${{esc(hist.dir)}}</code> · Komplett zurücksetzen im Chat: <code>rollback ${{esc(u.code)}} auf YYYY-MM-DD</code></div>
        <div id="zr-content"></div>
      </div>
    </details>` : `<div class="meta-line" style="margin-bottom:1rem;">🕰️ Zeitreise: Noch keine frühere Fassung in <code>${{esc(hist.dir || 'Archiv/Zeitreise')}}</code> (wird automatisch bei der nächsten Textänderung gesichert).</div>`;

  detailEl.innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.5rem;margin-bottom:1rem;">
      <div><span class="code">${{esc(u.code)}}</span> <strong style="font-size:1.2rem;">${{esc(u.title)}}</strong></div>
      <span class="pill st-${{esc(u.status)}}">${{STATUS_LABELS[u.status] || esc(u.status)}}</span>
    </div>
    <details style="margin-bottom:0.8rem;">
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
    ${{zrBlock}}
    <div class="prose-view">${{u.prose_html}}</div>`;
  if (snaps.length) renderZeitreiseView();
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
    scansBox.innerHTML = `<h3 style="margin-top:2rem;">🖨️ Landkarten, Papier-Skizzen &amp; Visuelle Anker (${{DATA.scans.length}})</h3>
      <div class="scan-grid">${{DATA.scans.map(s => `
        <div class="scan-card">
          <a href="${{esc(s.href || s.data_uri)}}" target="_blank" title="In voller Größe öffnen">
            <img src="${{s.data_uri}}" alt="${{esc(s.name)}}" loading="lazy">
          </a>
          <div style="margin-top:0.5rem;font-weight:600;font-size:0.86rem;">${{esc(s.name)}}</div>
          <div class="meta-line"><code>${{esc(s.path)}}</code></div>
        </div>`).join('')}}</div>`;
  }} else {{
    scansBox.innerHTML = '';
  }}
}}

/* ---------- BEZIEHUNGSMATRIX (Entfernungs-Tabelle Zeile -> Spalte) ---------- */
let mxSelected = new Set((DATA.matrix && DATA.matrix.rows ? DATA.matrix.rows : []).map(r => r.name));
function renderMatrix() {{
  const root = document.getElementById('mx-root');
  const mx = DATA.matrix || {{ headers: [], rows: [], path: '' }};
  if (!mx.rows.length) {{
    root.innerHTML = '<div class="reader"><p class="muted">Noch keine <code>Beziehungsmatrix.md</code> im Ordner <code>03_Bibel/</code> gefunden.</p></div>';
    return;
  }}
  const allNames = mx.rows.map(r => r.name);
  const chips = `
    <div class="chip-bar">
      <strong style="font-size:0.84rem;margin-right:0.3rem;">Figuren:</strong>
      <button class="chip-action" onclick="mxAll(true)">Alle</button>
      <button class="chip-action" onclick="mxAll(false)">Keine</button>
      ${{allNames.map((n, idx) => `<button class="chip ${{mxSelected.has(n) ? 'on' : ''}}" onclick="mxToggle(${{idx}})">${{esc(n)}}</button>`).join('')}}
    </div>`;

  const visibleIdx = [];
  mx.rows.forEach((r, i) => {{ if (mxSelected.has(r.name)) visibleIdx.push(i); }});
  if (!visibleIdx.length) {{
    root.innerHTML = chips + '<div class="reader"><p class="muted">Wähle oben mindestens eine Figur aus.</p></div>';
    return;
  }}

  const thead = `<tr><th class="row-head corner">Zeile → Spalte</th>${{visibleIdx.map(ci => `<th data-col="${{ci}}">${{esc(mx.headers[ci] || mx.rows[ci].name)}}</th>`).join('')}}</tr>`;
  const tbody = visibleIdx.map(ri => {{
    const row = mx.rows[ri];
    const tds = visibleIdx.map(ci => {{
      const val = (row.cells[ci] || '').trim();
      const isDiag = (ri === ci) || val === '—' || val === '·';
      return `<td class="${{isDiag ? 'diag' : ''}}" data-row="${{ri}}" data-col="${{ci}}">${{esc(val || '·')}}</td>`;
    }}).join('');
    return `<tr data-row="${{ri}}"><th class="row-head" data-row="${{ri}}">${{esc(row.name)}}</th>${{tds}}</tr>`;
  }}).join('');

  root.innerHTML = `
    <div class="meta-line" style="margin-bottom:0.6rem;">Quelle: <code>${{esc(mx.path)}}</code> · Lesart: <strong>Zeile → Spalte</strong> (Pflege direkt in der .md-Datei oder im Chat)</div>
    ${{chips}}
    <div class="matrix-wrap"><table class="matrix-tbl" id="mx-table"><thead>${{thead}}</thead><tbody>${{tbody}}</tbody></table></div>`;

  const tbl = document.getElementById('mx-table');
  if (tbl) {{
    tbl.addEventListener('mouseover', e => {{
      const td = e.target.closest('td[data-row]');
      tbl.querySelectorAll('.hl-cross,.hl-cell').forEach(el => el.classList.remove('hl-cross', 'hl-cell'));
      if (!td) return;
      const r = td.dataset.row, c = td.dataset.col;
      tbl.querySelectorAll(`[data-row="${{r}}"], [data-col="${{c}}"]`).forEach(el => el.classList.add('hl-cross'));
      td.classList.add('hl-cell');
    }});
    tbl.addEventListener('mouseleave', () => {{
      tbl.querySelectorAll('.hl-cross,.hl-cell').forEach(el => el.classList.remove('hl-cross', 'hl-cell'));
    }});
  }}
}}
function mxToggle(idx) {{
  const name = DATA.matrix.rows[idx].name;
  if (mxSelected.has(name)) mxSelected.delete(name); else mxSelected.add(name);
  renderMatrix();
}}
function mxAll(on) {{
  mxSelected = new Set(on ? DATA.matrix.rows.map(r => r.name) : []);
  renderMatrix();
}}

/* ---------- FIGUREN-ZEITSTRAHL (4-Stufen-Zoom: Uebersicht / Jahr / Monat / Tag) ---------- */
const CT_COLORS = {{
  geburt: '#40c057',
  epoche: '#339af0',
  verbannung: '#845ef7',
  verbrechen: '#fa5252',
  ermittlung: '#20c997',
  wendepunkt: '#fab005',
  tod: '#e64980'
}};
const CT_TYPE_LABELS = {{
  geburt: 'Geburt', epoche: 'Epoche', verbannung: 'Verbannung',
  verbrechen: 'Verbrechen', ermittlung: 'Ermittlung', wendepunkt: 'Wendepunkt', tod: 'Tod / Urteil'
}};

function parseIsoParts(s) {{
  const m = String(s || '').trim().match(/^(\d{{3,4}})(?:-(\d{{2}}))?(?:-(\d{{2}}))?(?:\s+(\d{{2}}):(\d{{2}}))?/);
  if (!m) return null;
  const y = parseInt(m[1], 10);
  const mo = m[2] ? parseInt(m[2], 10) : null;
  const d = m[3] ? parseInt(m[3], 10) : null;
  const h = m[4] ? parseInt(m[4], 10) : null;
  const mi = m[5] ? parseInt(m[5], 10) : null;
  return {{ y, mo, d, h, mi, raw: s }};
}}

function toDecimalYear(p, isEnd) {{
  if (!p) return 0;
  let mo = p.mo !== null ? p.mo - 1 : (isEnd ? 11 : 0);
  let d = p.d !== null ? p.d - 1 : (isEnd ? 29 : 0);
  let h = p.h !== null ? p.h : (isEnd ? 23 : 0);
  let mi = p.mi !== null ? p.mi : (isEnd ? 59 : 0);
  return p.y + (mo + (d + (h + mi / 60) / 24) / 30.44) / 12;
}}

const CT_DATA = DATA.char_timeline || {{ figures: [], births: {{}}, events: [], path: '' }};
let ctSelected = new Set(CT_DATA.figures || []);
let ctZoom = 'overview'; // overview | year | month | day
let ctYear = 2717;
let ctMonth = '2717-05';
let ctDay = '2717-05-14';
let ctActiveEvent = null;

// Automatisch sinnvolle Startwerte aus den vorhandenen Events ermitteln
(function initCtDefaults() {{
  const years = new Set(), months = new Set(), days = new Set(), timedDays = new Set();
  (CT_DATA.events || []).forEach(ev => {{
    const p = parseIsoParts(ev.start);
    if (!p) return;
    years.add(p.y);
    if (p.mo !== null) months.add(`${{p.y}}-${{String(p.mo).padStart(2,'0')}}`);
    if (p.d !== null) {{
      const ds = `${{p.y}}-${{String(p.mo).padStart(2,'0')}}-${{String(p.d).padStart(2,'0')}}`;
      days.add(ds);
      if (p.h !== null) timedDays.add(ds);
    }}
  }});
  const yArr = [...years].sort((a,b) => a - b);
  if (yArr.length) ctYear = yArr[yArr.length - 1];
  const mArr = [...months].sort();
  if (mArr.length) ctMonth = mArr[0];
  const dArr = [...(timedDays.size ? timedDays : days)].sort();
  if (dArr.length) ctDay = dArr[0];
}})();

function ctToggleFig(idx) {{
  const f = CT_DATA.figures[idx];
  if (ctSelected.has(f)) ctSelected.delete(f); else ctSelected.add(f);
  renderCharTimeline();
}}
function ctAllFigs(on) {{
  ctSelected = new Set(on ? CT_DATA.figures : []);
  renderCharTimeline();
}}
function ctSetZoom(z) {{
  ctZoom = z;
  renderCharTimeline();
}}

function renderCharTimeline() {{
  const root = document.getElementById('ct-root');
  if (!CT_DATA.events.length) {{
    root.innerHTML = '<div class="reader"><p class="muted">Noch keine <code>Zeitleiste_Figuren.md</code> im Ordner <code>03_Bibel/</code> gefunden.</p></div>';
    return;
  }}

  const allYears = [...new Set(CT_DATA.events.map(e => parseIsoParts(e.start)?.y).filter(Boolean))].sort((a,b) => a - b);
  const allMonths = [...new Set(CT_DATA.events.map(e => {{ const p = parseIsoParts(e.start); return p && p.mo ? `${{p.y}}-${{String(p.mo).padStart(2,'0')}}` : null; }}).filter(Boolean))].sort();
  const allDays = [...new Set(CT_DATA.events.map(e => {{ const p = parseIsoParts(e.start); return p && p.d ? `${{p.y}}-${{String(p.mo).padStart(2,'0')}}-${{String(p.d).padStart(2,'0')}}` : null; }}).filter(Boolean))].sort();

  const chips = `
    <div class="chip-bar">
      <strong style="font-size:0.84rem;margin-right:0.3rem;">Figuren:</strong>
      <button class="chip-action" onclick="ctAllFigs(true)">Alle</button>
      <button class="chip-action" onclick="ctAllFigs(false)">Keine</button>
      ${{CT_DATA.figures.map((f, i) => `<button class="chip ${{ctSelected.has(f) ? 'on' : ''}}" onclick="ctToggleFig(${{i}})">${{esc(f)}}</button>`).join('')}}
    </div>`;

  let scopePicker = '';
  if (ctZoom === 'year') {{
    scopePicker = `<select onchange="ctYear=parseInt(this.value,10);renderCharTimeline();">
      ${{allYears.map(y => `<option value="${{y}}" ${{y === ctYear ? 'selected' : ''}}>Jahr ${{y}}</option>`).join('')}}
    </select>`;
  }} else if (ctZoom === 'month') {{
    scopePicker = `<select onchange="ctMonth=this.value;renderCharTimeline();">
      ${{(allMonths.length ? allMonths : [`${{ctYear}}-05`]).map(m => `<option value="${{m}}" ${{m === ctMonth ? 'selected' : ''}}>Monat ${{m}}</option>`).join('')}}
    </select>`;
  }} else if (ctZoom === 'day') {{
    scopePicker = `<select onchange="ctDay=this.value;renderCharTimeline();">
      ${{(allDays.length ? allDays : [`${{ctYear}}-05-14`]).map(d => `<option value="${{d}}" ${{d === ctDay ? 'selected' : ''}}>Tag ${{d}}</option>`).join('')}}
    </select>`;
  }}

  const legend = Object.keys(CT_COLORS).map(k => `<span><span class="tl-dot" style="background:${{CT_COLORS[k]}};"></span>${{CT_TYPE_LABELS[k]}}</span>`).join('');
  const zoomBar = `
    <div class="zoom-bar">
      <strong style="font-size:0.84rem;">Zoom:</strong>
      <button class="zoom-btn ${{ctZoom==='overview'?'active':''}}" onclick="ctSetZoom('overview')">🌍 Übersicht</button>
      <button class="zoom-btn ${{ctZoom==='year'?'active':''}}" onclick="ctSetZoom('year')">📅 Jahr</button>
      <button class="zoom-btn ${{ctZoom==='month'?'active':''}}" onclick="ctSetZoom('month')">🗓️ Monat</button>
      <button class="zoom-btn ${{ctZoom==='day'?'active':''}}" onclick="ctSetZoom('day')">🕒 Tag (Stunden)</button>
      ${{scopePicker}}
      <div class="tl-legend">${{legend}}</div>
    </div>`;

  const visibleFigs = CT_DATA.figures.filter(f => ctSelected.has(f));
  if (!visibleFigs.length) {{
    root.innerHTML = chips + zoomBar + '<div class="reader"><p class="muted">Wähle oben mindestens eine Figur aus.</p></div>';
    return;
  }}

  // Zeitfenster [minVal, maxVal] & Ticks bestimmen
  let minVal = 0, maxVal = 1, ticks = [], toPos = () => null, formatCursor = () => '', cursorYear = () => ctYear;

  if (ctZoom === 'overview') {{
    const ys = CT_DATA.events.flatMap(e => [parseIsoParts(e.start)?.y, parseIsoParts(e.end)?.y]).filter(Boolean);
    minVal = Math.floor((Math.min(...ys) - 2) / 10) * 10;
    maxVal = Math.ceil((Math.max(...ys) + 3) / 10) * 10;
    const step = (maxVal - minVal) <= 40 ? 5 : 10;
    for (let y = minVal; y <= maxVal; y += step) ticks.push({{ pct: ((y - minVal) / (maxVal - minVal)) * 100, label: String(y) }});
    toPos = (ev) => {{
      const s = toDecimalYear(parseIsoParts(ev.start), false);
      const e = ev.end ? toDecimalYear(parseIsoParts(ev.end), true) : null;
      return {{ sPct: ((s - minVal) / (maxVal - minVal)) * 100, ePct: e !== null ? ((e - minVal) / (maxVal - minVal)) * 100 : null }};
    }};
    formatCursor = (pct) => `Jahr ${{Math.round(minVal + (pct / 100) * (maxVal - minVal))}}`;
    cursorYear = (pct) => minVal + (pct / 100) * (maxVal - minVal);
  }} else if (ctZoom === 'year') {{
    const mNames = ['Jan','Feb','Mär','Apr','Mai','Jun','Jul','Aug','Sep','Okt','Nov','Dez'];
    minVal = ctYear; maxVal = ctYear + 1;
    for (let m = 0; m < 12; m++) ticks.push({{ pct: (m / 12) * 100, label: mNames[m] + ' ' + ctYear }});
    toPos = (ev) => {{
      const ps = parseIsoParts(ev.start), pe = ev.end ? parseIsoParts(ev.end) : null;
      if (!ps) return null;
      const s = toDecimalYear(ps, false);
      const e = pe ? toDecimalYear(pe, true) : null;
      if (e !== null) {{
        if (e < minVal || s > maxVal) return null;
        return {{ sPct: Math.max(0, (s - minVal) * 100), ePct: Math.min(100, (e - minVal) * 100) }};
      }}
      if (ps.y !== ctYear) return null;
      return {{ sPct: Math.max(0, Math.min(100, (s - minVal) * 100)), ePct: null }};
    }};
    formatCursor = (pct) => {{
      const mi = Math.min(11, Math.floor((pct / 100) * 12));
      const day = Math.max(1, Math.min(31, Math.round((((pct / 100) * 12) - mi) * 30) + 1));
      return `${{day}}. ${{mNames[mi]}} ${{ctYear}}`;
    }};
    cursorYear = () => ctYear;
  }} else if (ctZoom === 'month') {{
    const [yy, mm] = ctMonth.split('-').map(x => parseInt(x, 10));
    const daysInMonth = 31;
    for (let d = 1; d <= daysInMonth; d += 2) ticks.push({{ pct: ((d - 1) / daysInMonth) * 100, label: `${{String(d).padStart(2,'0')}}.${{String(mm).padStart(2,'0')}}.` }});
    const dayVal = (p, isEnd) => {{
      if (p.y < yy || (p.y === yy && (p.mo || 1) < mm)) return 0;
      if (p.y > yy || (p.y === yy && (p.mo || 12) > mm)) return daysInMonth + 1;
      const dd = p.d !== null ? p.d - 1 : (isEnd ? daysInMonth : 0);
      const hh = p.h !== null ? (p.h + (p.mi || 0) / 60) / 24 : (isEnd ? 1 : 0);
      return dd + hh;
    }};
    toPos = (ev) => {{
      const ps = parseIsoParts(ev.start), pe = ev.end ? parseIsoParts(ev.end) : null;
      if (!ps || ps.mo === null) return null;
      if (!pe && (ps.y !== yy || ps.mo !== mm)) return null;
      const sv = dayVal(ps, false);
      const evv = pe ? dayVal(pe, true) : null;
      if (evv !== null) {{
        if (evv <= 0 || sv >= daysInMonth) return null;
        return {{ sPct: Math.max(0, (sv / daysInMonth) * 100), ePct: Math.min(100, (evv / daysInMonth) * 100) }};
      }}
      return {{ sPct: Math.max(0, Math.min(100, (sv / daysInMonth) * 100)), ePct: null }};
    }};
    formatCursor = (pct) => `Tag ${{Math.max(1, Math.min(31, Math.floor((pct / 100) * daysInMonth) + 1))}}.${{String(mm).padStart(2,'0')}}.${{yy}}`;
    cursorYear = () => yy;
  }} else {{
    // day: 00:00 - 24:00
    const [yy, mm, dd] = ctDay.split('-').map(x => parseInt(x, 10));
    for (let h = 0; h <= 24; h += 2) ticks.push({{ pct: (h / 24) * 100, label: `${{String(h).padStart(2,'0')}}:00` }});
    toPos = (ev) => {{
      const ps = parseIsoParts(ev.start), pe = ev.end ? parseIsoParts(ev.end) : null;
      if (!ps || ps.y !== yy || ps.mo !== mm || ps.d !== dd) return null;
      const sh = ps.h !== null ? ps.h + (ps.mi || 0) / 60 : 12;
      const eh = (pe && pe.y === yy && pe.mo === mm && pe.d === dd && pe.h !== null) ? (pe.h + (pe.mi || 0) / 60) : null;
      return {{ sPct: (sh / 24) * 100, ePct: eh !== null ? (eh / 24) * 100 : null }};
    }};
    formatCursor = (pct) => {{
      const totMin = Math.round((pct / 100) * 1440);
      const hh = String(Math.floor(totMin / 60)).padStart(2, '0');
      const mi = String(totMin % 60).padStart(2, '0');
      return `${{ctDay}} · ${{hh}}:${{mi}} Uhr`;
    }};
    cursorYear = () => yy;
  }}

  const ticksHtml = ticks.map(t => `<div class="tl-tick" style="left:${{t.pct.toFixed(2)}}%;">${{esc(t.label)}}</div>`).join('');
  const gridLinesHtml = ticks.map(t => `<div class="tl-tick" style="left:${{t.pct.toFixed(2)}}%;"></div>`).join('');

  const rowsHtml = visibleFigs.map((fig, rIdx) => {{
    const fEvents = CT_DATA.events.map((ev, idx) => ({{ ev, idx }})).filter(x => x.ev.figure === fig);
    const itemsHtml = fEvents.map(({{ ev, idx }}) => {{
      const pos = toPos(ev);
      if (!pos) return '';
      const col = CT_COLORS[ev.type] || '#6ea8fe';
      if (pos.ePct !== null && (pos.ePct - pos.sPct) > 0.6) {{
        const w = Math.max(1.2, pos.ePct - pos.sPct);
        return `<div class="tl-bar" style="left:${{pos.sPct.toFixed(2)}}%;width:${{w.toFixed(2)}}%;background:${{col}};" data-ev="${{idx}}" title="${{esc(ev.start)}}–${{esc(ev.end)}}: ${{esc(ev.text)}}">${{esc(ev.text)}}</div>`;
      }}
      return `<div class="tl-marker" style="left:${{pos.sPct.toFixed(2)}}%;background:${{col}};" data-ev="${{idx}}" title="${{esc(ev.start)}}: ${{esc(ev.text)}}"></div>`;
    }}).join('');
    return `<div class="tl-row">
      <div class="tl-label-col">
        <span>${{esc(fig)}}</span>
        <span class="tl-age-badge" data-age-fig="${{rIdx}}"></span>
      </div>
      <div class="tl-track-col">${{gridLinesHtml}}${{itemsHtml}}</div>
    </div>`;
  }}).join('');

  root.innerHTML = `
    <div class="meta-line" style="margin-bottom:0.6rem;">Quelle: <code>${{esc(CT_DATA.path)}}</code> · Bewege die Maus über den Zeitstrahl für Fadenkreuz &amp; Live-Alter aller Figuren.</div>
    ${{chips}}
    ${{zoomBar}}
    <div class="tl-shell">
      <div class="tl-scroll">
        <div class="tl-grid" id="ct-grid">
          <div class="tl-axis">
            <div class="tl-label-col">Figur / Alter</div>
            <div class="tl-track-col" id="ct-axis-track">${{ticksHtml}}</div>
          </div>
          ${{rowsHtml}}
          <div class="tl-crosshair" id="ct-crosshair"><span class="tl-crosshair-tag" id="ct-crosshair-tag"></span></div>
        </div>
      </div>
    </div>
    <div class="tl-detail" id="ct-detail"><span class="muted">Klicke oder fahre über einen Balken / eine Marke, um alle Details anzuzeigen.</span></div>`;

  const grid = document.getElementById('ct-grid');
  const axisTrack = document.getElementById('ct-axis-track');
  const cross = document.getElementById('ct-crosshair');
  const crossTag = document.getElementById('ct-crosshair-tag');
  const detail = document.getElementById('ct-detail');

  function showEv(idx) {{
    const ev = CT_DATA.events[idx];
    if (!ev) return;
    const p = parseIsoParts(ev.start);
    const by = CT_DATA.births[ev.figure];
    const ageStr = (by && p) ? ` · Alter: <strong>${{p.y - by}} J.</strong>` : '';
    const col = CT_COLORS[ev.type] || '#6ea8fe';
    detail.innerHTML = `
      <div><span class="tl-dot" style="background:${{col}};"></span><strong>${{esc(ev.figure)}}</strong>${{ageStr}}
      · <span class="code">${{esc(ev.start)}}${{ev.end ? ' → ' + esc(ev.end) : ''}}</span>
      <span class="pill" style="margin-left:0.4rem;background:${{col}}22;color:${{col}};">${{CT_TYPE_LABELS[ev.type] || esc(ev.type)}}</span></div>
      <div style="margin-top:0.35rem;">${{esc(ev.text)}}</div>`;
  }}

  if (grid && axisTrack) {{
    grid.addEventListener('mousemove', e => {{
      const rect = axisTrack.getBoundingClientRect();
      const x = e.clientX - rect.left;
      if (x < 0 || x > rect.width) {{
        cross.style.display = 'none';
        return;
      }}
      const pct = (x / rect.width) * 100;
      cross.style.display = 'block';
      cross.style.left = (205 + x) + 'px';
      crossTag.textContent = formatCursor(pct);
      const cy = Math.floor(cursorYear(pct));
      visibleFigs.forEach((fig, rIdx) => {{
        const el = grid.querySelector(`[data-age-fig="${{rIdx}}"]`);
        if (!el) return;
        const by = CT_DATA.births[fig];
        if (!by) {{ el.textContent = ''; return; }}
        const age = cy - by;
        el.textContent = age >= 0 ? `Alter: ${{age}} J.` : `noch nicht geb.`;
      }});
      const hit = e.target.closest('[data-ev]');
      if (hit) showEv(parseInt(hit.dataset.ev, 10));
    }});
    grid.addEventListener('click', e => {{
      const hit = e.target.closest('[data-ev]');
      if (hit) showEv(parseInt(hit.dataset.ev, 10));
    }});
    grid.addEventListener('mouseleave', () => {{
      cross.style.display = 'none';
      grid.querySelectorAll('[data-age-fig]').forEach(el => el.textContent = '');
    }});
  }}
}}

/* ---------- STIMMEN & DIALOGE (Split-Screen Voice-Auditor + TTS-Export) ---------- */
const VOICE_PALETTE = ['#6ea8fe', '#20c997', '#fab005', '#e64980', '#9775fa', '#fd7e14', '#3bc9db', '#94d82d'];
const VOICE_UNITS = (DATA.units || []).map((u, idx) => ({{ u, idx }})).filter(x => x.u.dialogs && x.u.dialogs.entries && x.u.dialogs.entries.length);
const VOICE_ALL_SPEAKERS = [...new Set(VOICE_UNITS.flatMap(x => x.u.dialogs.entries.map(e => e.speaker)))];
const VOICE_SPEAKER_COLORS = {{}};
VOICE_ALL_SPEAKERS.forEach((sp, i) => {{ VOICE_SPEAKER_COLORS[sp] = VOICE_PALETTE[i % VOICE_PALETTE.length]; }});

let voiceSelectedSpeakers = new Set(VOICE_ALL_SPEAKERS);
let voiceChapterFilter = 'all';
let voiceShowThoughts = false;
let voiceShowInterjections = false;
let voiceActiveEntryKey = null;
let voiceRightUnitIdx = VOICE_UNITS.length ? VOICE_UNITS[0].idx : (DATA.units.length ? 0 : -1);

function voiceCountWords(s) {{
  const m = String(s || '').match(/[\w\u00C0-\u024F-]+/g);
  return m ? m.length : 0;
}}

function voiceToggleSpeaker(idx) {{
  const sp = VOICE_ALL_SPEAKERS[idx];
  if (voiceSelectedSpeakers.has(sp)) voiceSelectedSpeakers.delete(sp);
  else voiceSelectedSpeakers.add(sp);
  renderVoices();
}}

function voiceAllSpeakers(on) {{
  voiceSelectedSpeakers = new Set(on ? VOICE_ALL_SPEAKERS : []);
  renderVoices();
}}

function getFilteredVoiceRows() {{
  const rows = [];
  VOICE_UNITS.forEach(({{ u, idx }}) => {{
    if (voiceChapterFilter !== 'all' && u.code !== voiceChapterFilter) return;
    const spMeta = (u.dialogs && u.dialogs.speakers) ? u.dialogs.speakers : {{}};
    (u.dialogs.entries || []).forEach((e, eIdx) => {{
      const isThought = (e.kind === 'gedanke' || e.kind === 'erzaehler');
      if (isThought && !voiceShowThoughts) return;
      const isSelected = voiceSelectedSpeakers.has(e.speaker);
      if (!isSelected && !voiceShowInterjections) return;
      rows.push({{
        key: `${{idx}}:${{eIdx}}`,
        unitIdx: idx,
        chapter: u.code,
        chapterTitle: u.title,
        entry: e,
        isSelected,
        isThought,
        voiceHint: (spMeta[e.speaker] && spMeta[e.speaker].voice_hint) ? spMeta[e.speaker].voice_hint : ''
      }});
    }});
  }});
  return rows;
}}

function voiceSelectRow(key, unitIdx, para, textSample) {{
  voiceActiveEntryKey = key;
  const needRightRender = (voiceRightUnitIdx !== unitIdx);
  voiceRightUnitIdx = unitIdx;
  if (needRightRender) {{
    renderVoiceRightPane();
  }}
  document.querySelectorAll('.voice-item').forEach(el => {{
    el.classList.toggle('active', el.dataset.vkey === key);
  }});
  const rightBody = document.getElementById('voice-right-body');
  if (!rightBody) return;
  rightBody.querySelectorAll('.voice-para-hl').forEach(el => el.classList.remove('voice-para-hl'));
  let target = para > 0 ? rightBody.querySelector(`p[data-para="${{para}}"]`) : null;
  if (!target && textSample) {{
    const needle = textSample.slice(0, 26).toLowerCase();
    target = [...rightBody.querySelectorAll('p')].find(p => (p.textContent || '').toLowerCase().includes(needle)) || null;
  }}
  if (target) {{
    target.classList.add('voice-para-hl');
    target.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
  }}
}}

function renderVoiceRightPane() {{
  const headEl = document.getElementById('voice-right-head');
  const bodyEl = document.getElementById('voice-right-body');
  if (!headEl || !bodyEl) return;
  if (voiceRightUnitIdx < 0 || !DATA.units[voiceRightUnitIdx]) {{
    headEl.innerHTML = '<strong>📖 Romantext</strong>';
    bodyEl.innerHTML = '<p class="muted">Noch kein Kapiteltext vorhanden.</p>';
    return;
  }}
  const u = DATA.units[voiceRightUnitIdx];
  const dlg = u.dialogs || {{}};
  let syncTag = '';
  if (dlg.status === 'synced') {{
    syncTag = `<span class="voice-sync-pill synced" title="text.md: ${{esc(dlg.text_mtime)}} | 02_dialoge.json: ${{esc(dlg.dialog_mtime)}}">🟢 Synchron</span>`;
  }} else if (dlg.status === 'stale') {{
    syncTag = `<span class="voice-sync-pill stale" title="text.md: ${{esc(dlg.text_mtime)}} ist neuer als 02_dialoge.json: ${{esc(dlg.dialog_mtime)}}">🟠 Dialoge veraltet</span>`;
  }} else if (dlg.status === 'heuristic') {{
    syncTag = `<span class="voice-sync-pill heuristic">🟡 Heuristik (ungeprüft)</span>`;
  }}
  headEl.innerHTML = `
    <div>
      <span class="muted" style="font-size:0.78rem;">${{esc(DATA.config.title || 'Roman')}}</span><br>
      <span class="code">${{esc(u.code)}}</span> <strong>${{esc(u.title)}}</strong>
    </div>
    <div style="display:flex;gap:0.4rem;align-items:center;">
      ${{syncTag}}
      <button class="btn" style="padding:0.25rem 0.6rem;font-size:0.78rem;" onclick="openUnitInReader(${{voiceRightUnitIdx}})">🔍 Stil-Lupe</button>
    </div>`;
  bodyEl.innerHTML = `<div class="prose-view">${{u.prose_html}}</div>`;
}}

function exportVoiceTTS() {{
  const rows = getFilteredVoiceRows().filter(r => r.isSelected);
  if (!rows.length) {{
    alert('Keine Dialogzeilen im aktuellen Filter zum Exportieren.');
    return;
  }}
  const payload = {{
    book_title: DATA.config.title || 'Book',
    exported_at: new Date().toISOString(),
    filter: {{
      chapters: voiceChapterFilter,
      speakers: [...voiceSelectedSpeakers],
      include_thoughts: voiceShowThoughts
    }},
    lines: rows.map(r => ({{
      chapter: r.chapter,
      id: r.entry.id,
      speaker: r.entry.speaker,
      voice_hint: r.voiceHint,
      kind: r.entry.kind,
      direction: r.entry.direction,
      text: r.entry.text
    }}))
  }};
  const blob = new Blob([JSON.stringify(payload, null, 2)], {{ type: 'application/json;charset=utf-8' }});
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'tts_skript.json';
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}}

let voiceRenderedRows = [];
function voiceSelectByIdx(i) {{
  const r = voiceRenderedRows[i];
  if (!r) return;
  voiceSelectRow(r.key, r.unitIdx, r.entry.para || 0, r.entry.text.slice(0, 32));
}}

function renderVoices() {{
  const root = document.getElementById('voices-root');
  if (!root) return;
  if (!VOICE_UNITS.length) {{
    root.innerHTML = `<div class="reader">
      <h2>🎙️ Stimmen &amp; Dialoge</h2>
      <p class="muted">Noch keine Dialogzeilen in den Manuskript-Kapiteln gefunden. Sobald ein Kapitel Text enthält (oder eine <code>02_dialoge.json</code> beim <code>kanon-sync</code> erstellt wurde), erscheinen hier alle Figuren-Stimmen im Split-Screen.</p>
    </div>`;
    return;
  }}

  const rows = getFilteredVoiceRows();
  const chipsHtml = `
    <div class="chip-bar">
      <strong style="font-size:0.84rem;margin-right:0.3rem;">Stimmen:</strong>
      <button class="chip-action" onclick="voiceAllSpeakers(true)">Alle</button>
      <button class="chip-action" onclick="voiceAllSpeakers(false)">Keine</button>
      ${{VOICE_ALL_SPEAKERS.map((sp, i) => {{
        const col = VOICE_SPEAKER_COLORS[sp];
        const on = voiceSelectedSpeakers.has(sp);
        const st = on ? `background:${{col}};border-color:${{col}};color:#0f1115;font-weight:700;` : '';
        return `<button class="chip ${{on ? 'on' : ''}}" style="${{st}}" onclick="voiceToggleSpeaker(${{i}})">${{esc(sp)}}</button>`;
      }}).join('')}}
    </div>`;

  const syncBarHtml = `<div class="voice-sync-bar">${{VOICE_UNITS.map(({{ u }}) => {{
    const d = u.dialogs;
    if (d.status === 'synced') {{
      return `<span class="voice-sync-pill synced">🟢 ${{esc(u.code)}} synchron · text.md: ${{esc(d.text_mtime)}} · dialoge: ${{esc(d.dialog_mtime)}}</span>`;
    }} else if (d.status === 'stale') {{
      return `<span class="voice-sync-pill stale">🟠 ${{esc(u.code)}} ASYNCHRON – Dialoge nachziehen! (text.md: ${{esc(d.text_mtime)}} &gt; dialoge: ${{esc(d.dialog_mtime)}})</span>`;
    }}
    return `<span class="voice-sync-pill heuristic">🟡 ${{esc(u.code)}} Heuristik-Vorschau (noch kein Dialog-Sync · text.md: ${{esc(d.text_mtime)}})</span>`;
  }}).join('')}}</div>`;

  // Live-Stimm-Metrik je ausgewaehlter Figur
  const statsBySp = {{}};
  rows.forEach(r => {{
    if (!r.isSelected) return;
    if (!statsBySp[r.entry.speaker]) statsBySp[r.entry.speaker] = {{ count: 0, words: 0, hint: r.voiceHint }};
    statsBySp[r.entry.speaker].count += 1;
    statsBySp[r.entry.speaker].words += voiceCountWords(r.entry.text);
  }});
  const metricsHtml = Object.keys(statsBySp).length ? `
    <div class="voice-metrics">
      ${{Object.entries(statsBySp).map(([sp, st]) => {{
        const avg = (st.words / Math.max(1, st.count)).toFixed(1);
        const col = VOICE_SPEAKER_COLORS[sp] || 'var(--accent)';
        return `<div class="voice-metric-card" title="${{esc(st.hint || 'Stimm-Profil')}}">
          <span class="tl-dot" style="background:${{col}};"></span>
          <strong>${{esc(sp)}}</strong>
          <span>${{st.count}} Beiträge</span>
          <span class="muted">·</span>
          <span>Ø <strong>${{avg}}</strong> Wörter/Aussage</span>
          <span class="muted">(${{st.words}} W.)</span>
        </div>`;
      }}).join('')}}
    </div>` : '';

  const controlsHtml = `
    <div class="toolbar">
      <select onchange="voiceChapterFilter=this.value;renderVoices();">
        <option value="all" ${{voiceChapterFilter === 'all' ? 'selected' : ''}}>Alle Kapitel (${{VOICE_UNITS.length}})</option>
        ${{VOICE_UNITS.map(({{ u }}) => `<option value="${{esc(u.code)}}" ${{voiceChapterFilter === u.code ? 'selected' : ''}}>${{esc(u.code)}} – ${{esc(u.title)}}</option>`).join('')}}
      </select>
      <label class="muted" style="font-size:0.84rem;cursor:pointer;">
        <input type="checkbox" ${{voiceShowThoughts ? 'checked' : ''}} onchange="voiceShowThoughts=this.checked;renderVoices();"> 💭 Gedanken / Monologe
      </label>
      <label class="muted" style="font-size:0.84rem;cursor:pointer;">
        <input type="checkbox" ${{voiceShowInterjections ? 'checked' : ''}} onchange="voiceShowInterjections=this.checked;renderVoices();"> 👥 Zwischenrufe anderer grau einblenden
      </label>
      <button class="btn" style="margin-left:auto;" onclick="exportVoiceTTS()">🎙️ TTS-Skript exportieren (JSON)</button>
    </div>`;

  voiceRenderedRows = rows;
  const listHtml = rows.length ? rows.map((r, rIdx) => {{
    const col = VOICE_SPEAKER_COLORS[r.entry.speaker] || 'var(--accent)';
    const cls = ['voice-item'];
    if (r.key === voiceActiveEntryKey) cls.push('active');
    if (!r.isSelected) cls.push('interjection');
    const kindBadge = r.isThought ? `<span class="tag">💭 ${{esc(r.entry.kind)}}</span>` : '';
    return `<div class="${{cls.join(' ')}}" style="border-left-color:${{col}};" data-vkey="${{esc(r.key)}}" onclick="voiceSelectByIdx(${{rIdx}})">
      <div class="voice-item-head">
        <span class="voice-speaker" style="color:${{col}};">${{esc(r.entry.speaker)}}</span>
        <span class="muted">${{esc(r.chapter)}} · Abs. ${{r.entry.para || '?'}} ${{kindBadge}}</span>
      </div>
      <div>${{r.isThought ? '<em>' + esc(r.entry.text) + '</em>' : '„' + esc(r.entry.text) + '“'}}</div>
      ${{r.entry.direction ? `<div class="voice-dir">Regie: ${{esc(r.entry.direction)}}</div>` : ''}}
    </div>`;
  }}).join('') : '<p class="muted">Keine Aussagen für diese Auswahl – wähle oben mindestens eine Figur aus.</p>';

  root.innerHTML = `
    ${{syncBarHtml}}
    ${{chipsHtml}}
    ${{controlsHtml}}
    ${{metricsHtml}}
    <div class="voice-split">
      <div class="voice-pane">
        <div class="voice-pane-head">
          <strong>🎙️ Dialoge &amp; Monologe (${{rows.length}})</strong>
          <span class="muted" style="font-size:0.78rem;">Klick springt rechts in den Kontext →</span>
        </div>
        <div class="voice-pane-body">${{listHtml}}</div>
      </div>
      <div class="voice-pane">
        <div class="voice-pane-head" id="voice-right-head"></div>
        <div class="voice-pane-body" id="voice-right-body"></div>
      </div>
    </div>`;

  renderVoiceRightPane();
}}

renderCorkboard();
renderCharTimeline();
renderMatrix();
renderTimeline();
renderVoices();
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
    matrix_data = collect_relationship_matrix()
    char_timeline = collect_character_timeline()
    chapter_outline = collect_chapter_outline()

    html_out = render_html(cfg, units, lore_items, docs, scans, comp_html, matrix_data, char_timeline, chapter_outline)
    OUTPUT_FILE.write_text(html_out, encoding="utf-8")
    print(f"[STUDIO] Aktualisiert: {OUTPUT_FILE.relative_to(PROJECT_ROOT)} ({len(units)} Einheiten, {len(lore_items)} Register-Eintraege, {len(matrix_data['rows'])}x{len(matrix_data['headers'])} Matrix, {len(chapter_outline['chapters'])} Faden-Kapitel)")


if __name__ == "__main__":
    main()
