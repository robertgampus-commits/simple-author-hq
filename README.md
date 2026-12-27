# ✍️ Simple Author HQ (`simple-author-hq`)

**🌐 Language:** [English](#-english) · [Deutsch](#-deutsch)

> **The local, plain-text, agentic writing studio — zero subscription, zero cloud lock-in, zero bloat.**  
> Built for **novels, series, non-fiction books, screenplays, stage plays, and audio dramas**. Combines structured writers'-room discipline with 100% future-proof Markdown/Fountain files, a **strict token diet** for AI agents, an offline **HTML Story Studio**, a **0-token Style & Anti-AI-Cliché Loupe**, and native **publisher `.docx` manuscript export**.

---

## 🇬🇧 English

### 💡 Why `simple-author-hq`?

Writers today are stuck between two flawed worlds:
- **Classic desktop tools** (*Scrivener, Papyrus, Final Draft*) offer strong structure, style checks, and publisher exports — but lock your work into proprietary files with zero native AI sparring.
- **Cloud AI writing apps** (*Sudowrite, Novelcrafter*) understand story beats and character codices — but trap your manuscript behind monthly subscriptions and external servers.

**`simple-author-hq`** unites the best of both worlds on your own hard drive:
1. **You stay in the driver's seat (Ping-Pong, not slot-machine prose):** Your AI partner challenges plot holes (*Devil's Advocate*), respects strict scene casting, calibrates to your own **Gold-Standard Reference Scene**, and never writes a chapter before the beats hold water.
2. **5-Track Onboarding with Zero Foreign Ballast:** Whether you write a **Novel**, a **Series/Anthology**, a **Non-Fiction Book**, a **Screenplay / Stage Play / Audio Drama** (`.fountain`), or a **Hybrid** project — onboarding sets up *only* the folders and rules your format needs. A non-fiction author never sees character sheets; a playwright gets ensemble casting and real playing-time metrics.
3. **Unbreakable Canon & Fact Discipline:** Two-part lore files (*Core* + *Timestamped Chronicle*), `POV` / `Tense` / `In-Story Time` headers, alias-aware casting warnings, non-fiction footnote verification, and a mandatory **`kanon-sync` / `fakten-sync`** checkpoint at the end of every chapter.
4. **Zero-Dependency Studio & Publisher Export (`STUDIO/`):** Pure Python 3 standard library (**no `pip install`, no server**):
   - Builds an offline **`STUDIO/index.html`** (Corkboard, **4-Level Zoom Character Timeline** from decades down to hour-by-hour alibi checks with live age crosshair, **Directed Relationship Matrix**, **Chapter Outline Thread**, **Split-Screen Voice & Dialogue Auditor** with timestamp/hash sync guard & TTS JSON export, **Author Time Machine** with red/green word diffs in Reading Mode, Bible/Sources/Ensemble, Sketch Gallery, Craft Compendium).
   - Runs a **0-token Style Loupe** (filler words, word-repetition radius, sentence-length radar, and **AI-cliché detector**).
   - Exports finished manuscripts directly to **publisher-standard `.docx`**, clean HTML, Markdown, or `.fountain`, plus 1-click ZIP snapshots.

### 🚀 Quick Start (3 Steps)

1. **Get the template:** Click **“Use this template”** on GitHub (or `git clone` / download ZIP) into a folder named after your book (e.g. `My_Book`).
2. **Open with your AI agent:** Open the folder in Antigravity, Cursor, Claude Code, Windsurf, VS Code Copilot, etc. *(Tip: You can edit prose files simultaneously in Obsidian, iA Writer, or Typora!)*
3. **Start Onboarding:** Paste into the chat:
   - **English:** `Read AUTHOR_ONBOARDING.md, set up my book project, and localize the workspace into English.`
   - **German:** `Lies AUTHOR_ONBOARDING.md und richte mein Buchprojekt ein.`

> **Requirement for helper scripts:** Python 3 (standard library only, zero external packages).

### 🧩 More Than Just One Book? (Sister Project)

Authors rarely *only* write a single manuscript — there is research, publisher correspondence, marketing, websites, and three other project ideas waiting in the drawer.  
**`simple-author-hq`** shares the exact same `0815` DNA (`Start.md`, `AGENTS.md`, `Projekt/`, `Log/`, 3-file token diet) as **[`simple-second-brain-hq`](https://github.com/robertgampus-commits/simple-second-brain-hq)**. You can start standalone today and drop your entire book folder into `PROJEKTE/` of a Second Brain HQ anytime — zero migration, zero broken links.

---

## 🇩🇪 Deutsch

> **Das lokale, klarschrift-basierte Autoren-Hauptquartier für Mensch + KI – ohne Abo, ohne Cloud-Zwang, ohne fremden Ballast.**  
> Für **Romane, Buch- & Hörbuch-Serien, Sachbücher, Bühnenstücke, Drehbücher und Hörspiele**. Verbindet echte Writers'-Room- und Verlagsstandards mit zukunftssicheren Markdown-/Fountain-Dateien, strenger **Token-Diät**, lokalem **HTML-Autoren-Studio**, **0-Token-Stil-Lupe** und direktem **Verlags-`.docx`-Normmanuskript-Export**.

### ✨ Was drin steckt

| Baustein | Nutzen im Schreiballtag |
| :--- | :--- |
| **🔀 5-Spuren-Weiche (0 Ballast)** | Beim Start (`AUTHOR_ONBOARDING.md`) wählst du **Roman**, **Serie/Anthologie**, **Sachbuch**, **Bühne/Drehbuch/Hörspiel** oder **Hybrid**. Es werden *nur* die Ordner angelegt, die dein Format wirklich braucht. |
| **📖 Handwerks-Kompendium (`KOMPENDIUM.md`)** | Kompaktes Praxis-Handbuch (Warum Bibel, Casting, Beats, Devil's Advocate, Kanon-Sync, Fountain & Normseite Industriestandards sind) – im HTML-Studio jederzeit lesbar, im KI-Alltag **0 Token-Verbrauch**. |
| **🎭 Casting, Aliase & Zeitstrahl** | Geladen werden pro Kapitel/Szene nur gecastete Figuren, Orte oder Quellen. Ein 0-Token-Wächter erkennt Spitznamen (`aliases:`), prüft `POV` / `Tempus` und baut aus `story_time:` automatisch eine **In-Story-Timeline**. |
| **🛡️ Kanon- & Fakten-Sync** | Zweigeteilte Bibel-Blätter (*Fester Kern* + *Chronik ab Kap./Ep. X*) bzw. Fußnoten-Prüfung (`[^quelle]`) im Sachbuch + feste Abschluss-Haltestelle am Kapitelende. |
| **📊 Figuren-Zeitstrahl & 🕸️ Matrix (`STUDIO/`)** | **4-Stufen-Zoom-Zeitstrahl** (`Übersicht` / `Jahr` / `Monat` / `Tag` für Stunden-Alibis) mit Figuren-Filter & Fadenkreuz-Altersanzeige sowie eine filterbare **Beziehungsmatrix (`Zeile → Spalte`)** – direkt aus simplen Markdown-Tabellen (`Zeitleiste_Figuren.md`, `Beziehungsmatrix.md`). |
| **🎙️ Stimmen & Dialoge + 🕰️ Zeitreise (`STUDIO/`)** | Geteilter **Voice- & Dialog-Auditor** (Figuren-Filter, Stimm-Metrik Ø Wörter/Aussage, Kontext-Sprung in den Romantext, Zeitstempel-/Hash-Sync-Wächter & **TTS-Hörbuch-JSON-Export**) + **Autoren-Zeitreise** (automatische Tages-Snapshots in `Archiv/Zeitreise/` inkl. **Rot/Grün-Diff** direkt im Lesemodus). |
| **🔍 0-Token-Stil-Lupe (`STUDIO/`)** | Deterministischer Scanner (wie in klassischer Autorensoftware) markiert Füllwörter, Wortdopplungen im Nahbereich, Bandwurmsätze (> 35 Wörter) und typische **KI-Floskeln** – bevor ein einziger Lektorats-Token fließt. |
| **📄 Verlags-`.docx` & `.fountain`** | `STUDIO/_export_manuskript.py` exportiert fertige Texte ohne `pip install` als echtes **Word-Normmanuskript (`.docx`)**, Lese-HTML, Markdown oder `.fountain`-Skript inkl. Normseiten- & Lese-/Spielzeit-Berechnung. |
| **🖨️ Papier-Brücke & Ohren-Test** | Schnelle Handskizzen (Karten, Tatorte, Bühnen-Laufwege, Sachbuch-Matrix) per 1-Klick-Scanner (`scan`) einlesen; Dialoge per Vorlese-Tipp (*Ohren-Test*) auf echten Rhythmus prüfen. |

### 🚀 In 3 Schritten starten

1. **Vorlage holen:** Auf GitHub **„Use this template“** klicken (oder per `git clone` / ZIP laden) und den Ordner nach deinem Projekt benennen (z. B. `Mein_Roman` oder `Mein_Sachbuch`).
2. **Mit KI-Agenten öffnen:** Ordner in deiner bevorzugten KI-Umgebung öffnen (Antigravity, Cursor, Claude Code, VS Code …). *(Tipp: Deine Kapitel-Dateien kannst du jederzeit parallel im Vollbild in Obsidian, iA Writer oder Typora schreiben!)*
3. **Onboarding starten:** Schreib in den Chat:
   > **`Lies AUTHOR_ONBOARDING.md und richte mein Buchprojekt ein.`**

Die KI stellt dir **5 kurze Fragen** (Format-Weiche, Werk-Idee, Stil-Anker, Arbeitsstil, erster Schritt), räumt alle nicht benötigten Format-Vorlagen weg und baut dein erstes lokales `STUDIO/index.html`.

> **Voraussetzung für die optionalen Studio- & Export-Skripte:** Nur Python 3 (reine Standardbibliothek, kein `pip install`).

### 🧩 Mehr als nur ein Buch im Kopf? (Das Schwester-Projekt)

Autoren sind selten *nur* Autoren – meist laufen Recherche, Verlags-Mails, Website, Marketing, Brotjob oder drei nächste Buchideen parallel.  
Darum ist **`simple-author-hq`** zu 100 % kompatibel mit unserem Schwester-Projekt **[`simple-second-brain-hq`](https://github.com/robertgampus-commits/simple-second-brain-hq)**:
- Du kannst hier komplett **eigenständig (Standalone)** starten.
- Und wenn du später ein komplettes Projekt-Hauptquartier nutzt, schiebst du deinen gesamten Buchordner einfach per Drag & Drop in dessen `PROJEKTE/`-Ordner – dieselben Befehle (`weiter`, `feierabend`), relative Pfade, null Umbau.

---

## 🗂️ Grundstruktur (vor der Format-Weiche)

```text
MEIN_BUCH/
├── Start.md                  # Kommandozentrale & Autoren-Shortcuts
├── AGENTS.md                 # KI-Regeln: Token-Diät, Casting-Sperre, Ping-Pong & Kanon-Sync
├── AUTHOR_ONBOARDING.md      # 5-Spuren-Einrichtung (entfernt fremden Ballast automatisch)
├── KOMPENDIUM.md             # Schreibhandwerk & Industriestandards (0 Tokens im Alltag)
├── STUDIO_Aktualisieren.bat  # 1-Klick-Update für STUDIO/index.html (Windows)
├── Projekt/                  # Aktueller_Status.md, Konzept_Vision.md, Entscheidungen.md
├── Log/                      # Kompakte Schreib-Session-Logs
├── 01_Skizzen/               # Freies Brainstorming & Papier-Scans VOR dem Kanon
├── 02_Stil/                  # Stil-Charta + 1 echte Gold-Standard-Referenzszene
├── [03_... & 04_...]         # Werden beim Onboarding passgenau für dein Format erzeugt!
├── STUDIO/                   # HTML-Studio, Stil-Lupe, .docx-Exporter & Scanner-Helfer
├── Archiv/                   # Zeitmaschinen-Snapshots & verworfene Fassungen
└── Sicherheit/               # Lokaler Tresor (.gitignore-geschützt)
```

---

## 📜 Changelog & License

- **Changelog:** [CHANGELOG.md](CHANGELOG.md) (current: v1.2.0)
- **License:** [MIT License](LICENSE) – free to use, adapt, and publish your books without attribution requirements.
