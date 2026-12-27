# 📜 CHANGELOG – Simple Author HQ (`simple-author-hq`)

## v1.2.0 – Voices & Dialogue Auditor, Author Time Machine & Chapter Outline Thread
- **🎙️ Split-Screen Voices & Dialogue Auditor (`STUDIO/`):** Filter all spoken lines by one or more characters (voice-drift & dialogue-chemistry check), see live **Ø words per utterance** metrics, toggle inner thoughts/monologues and dimmed interjections, click any line to scroll & highlight the exact paragraph in the novel, and export a ready-to-use **TTS Audiobook Script (`tts_skript.json`)**. Uses clean `02_dialoge.json` sidecars (keeping `text.md` 100% pure) with automatic **timestamp + SHA-1 hash sync guard** and a zero-config heuristic fallback for rough drafts.
- **🕰️ Author Time Machine (`Archiv/Zeitreise/` + Reading Mode):** Automatically creates one clean hash-checked daily snapshot per edited chapter on studio rebuild, and lets you inspect any older draft inside Reading Mode via **Red/Green word diff** (`difflib`) or pure historical view with 1-click copy.
- **⏱️ Chapter Outline Thread (`01_Kapitelliste*.md`):** Renders your full multi-part chapter outline with search, part chips, and automatic status linking to existing manuscript folders (zero empty stub folders needed).
- **📖 Updated Craft Compendium (`KOMPENDIUM.md`):** New Section 8 documenting all five visual studio tools (Character Timeline, Relationship Matrix, Chapter Thread vs. Corkboard, Voices & Dialogues, Time Machine).
- **UI Polish:** Wrapping top navigation bar (no horizontal scrollbar), wider search input, clean markdown-stripped matrix cells.

## v1.1.0 – 4-Level Character Timeline & Directed Relationship Matrix
- **📊 4-Level Zoom Character Timeline (`Zeitleiste_Figuren.md`):** Overview / Year / Month / Day (hour-by-hour alibis) with character chips and live age crosshair.
- **🕸️ Directed Relationship Matrix (`Beziehungsmatrix.md`):** Filterable `Row → Column` distance table exposing asymmetries and blind spots.
- Optional `Projektskizzen/` companion documents support.

## v1.0.0 – Initial Release
- **Dual-Mode Architecture:** Works standalone as a complete local writing studio for any AI coding/writing editor, and plugs seamlessly as a project folder into **`simple-second-brain-hq`**.
- **Zero-Ballast 5-Track Onboarding (`AUTHOR_ONBOARDING.md`):** Sets up only the folders and guardrails your book actually needs (*Novel*, *Series & Anthology*, *Non-Fiction*, *Stage / Screenplay / Audio Drama*, or *Hybrid*).
- **Craft & Industry Standards Compendium (`KOMPENDIUM.md`):** Built-in practical guide explaining why Series Bibles, Scene Casting, Beats, Devil's Advocate, Canon Sync, Fountain syntax, and standard manuscript pages are industry standards — readable in the HTML Studio with **0 daily token overhead**.
- **Pro Guardrails:**
  - Two-part character/location files (*Immutable Core* + *Timestamped Evolution Chronicle*).
  - Mandatory scene casting with **Alias/Nickname detection** + `POV`, `Tense`, and `In-Story Time` headers.
  - Mandatory **`kanon-sync`** / **`fakten-sync`** checkpoint after completing a chapter/episode/scene.
  - Markdown footnote integrity checker (`[^source_id]`) for non-fiction.
- **Zero-Dependency `STUDIO/` Toolkit (Python 3 stdlib only, no `pip install`):**
  - `STUDIO/_build_studio.py` → Adaptive offline single-file HTML Studio (`STUDIO/index.html`) featuring Corkboard, In-Story Timeline, Bible/Sources/Ensemble browser, Clean Reading Mode, Sketch Gallery, Compendium, and a **0-token Style Loupe & Anti-AI-Cliché Radar**.
  - `STUDIO/_export_manuskript.py` → Compiles finished chapters into Markdown, print-ready HTML, `.fountain` master scripts, **publisher-ready `.docx` standard manuscript format** (via stdlib `zipfile` + OpenXML), and timestamped `Archiv/` ZIP snapshots.
  - `STUDIO/helpers/scan.ps1` → Zero-dependency Windows WIA paper sketch scanner directly into `01_Skizzen/scans/`.
