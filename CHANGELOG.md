# 📜 CHANGELOG – Simple Author HQ (`simple-author-hq`)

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
