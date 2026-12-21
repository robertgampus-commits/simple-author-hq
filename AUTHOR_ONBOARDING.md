# 🚀 AUTHOR ONBOARDING – Master-Instruktion für den KI-Agenten

> **Für den KI-Agenten:**  
> Wenn der Nutzer dieses Repository frisch geöffnet hat und *„Lies AUTHOR_ONBOARDING.md“*, *„Richte mein Buchprojekt ein“* o. Ä. schreibt:  
> **Führe sofort dieses 5-Fragen-Onboarding inkl. Format-Weiche aus!**  
> *(Sprach-Regel: Antworte in der Sprache des Nutzers. Schreibt der Nutzer auf Englisch oder einer anderen Sprache, lokalisiere beim Einrichten auf Wunsch die Template-Dateien & Shortcuts direkt mit.)*

---

## ⚡ Schritt 1: Die 5 kurzen Fragen (inkl. Format-Weiche)

Stelle dem Nutzer – falls noch nicht im Start-Prompt beantwortet – genau diese **5 kompakten Fragen** (biete bei Unsicherheit zu Frage 1 aktiv einen 3-Zeilen-Blick ins [KOMPENDIUM.md](KOMPENDIUM.md) an):

1. **🔀 Die Format-Weiche (Null fremder Ballast):**  
   *Welches Format schreibst du?* (Ich richte **nur** die Ordner und Wächter ein, die du dafür wirklich brauchst):
   - **A) Roman / Erzählung** *(Einzelwerk: Welt- & Figuren-Bibel mit Entwicklungs-Chronik, Szenen-Casting, POV/Timeline, Beats → Kapitel → Kanon-Sync)*
   - **B) Serie oder Anthologie** *(Mehrteiler / Buch- oder Hörbuchreihe: wie Roman, plus Staffeln/Episoden, Tiefenarchiv & Wahl zwischen **fortlaufendem Kanon** oder **isolierter Anthologie**)*
   - **C) Sachbuch / Fachbuch / Ratgeber** *(Kein Fiktions-Ballast: Wissensbasis mit Quellen & Fußnoten-Prüfer, Glossar, Fallbeispiele, Kapitel-Thesen → Argumentations-Beats → Fakten-Sync)*
   - **D) Bühne / Drehbuch / Hörspiel** *(Ensemble & Sets, Auftritts-/Abgangs-Kontrolle, Szenen-Beats → Dialog-Skript im offenen `.fountain`-Industriestandard + echte Spielzeit)*
   - **E) Hybrid / Eigenes Format** *(z. B. erzählendes Sachbuch, Biografie, Graphic Novel – wir mischen gezielt aus A–D)*
2. **📖 Arbeitstitel & Kernidee (1–3 Sätze):**  
   *Wie lautet dein Arbeitstitel und worum geht es im Kern?* (Optional: Zielumfang oder Zielgruppe, z. B. Thriller ~300 Normseiten, Kinderbuchserie ab 6 J., Praxis-Fachbuch, 90-Min.-Theaterstück).
3. **🎨 Tonfall & Stil-Anker (`02_Stil/`):**  
   *Wie soll sich der Text anhören?* (z. B. lakonischer Film-Noir, warmes Vorlese-Tempo, glasklarer Sachbuch-Klartext ohne Berater-Sprech; gerne 1–2 Vorbilder oder eine eigene kurze Textprobe für `02_Stil/Gold_Standard_Referenz.md`).
4. **🤝 Arbeitsstil & KI-Rolle:**  
   *Passt dir die Rolle als ehrlicher Dramaturg & Lektor (hakt bei Logiklöchern, Beleglücken und Klischees direkt nach, statt alles abzunicken), oder wünschst du dir einen besonderen Schwerpunkt?*
5. **🎯 Der erste kleine Schritt (Instant Win für heute):**  
   *Womit starten wir direkt nach dem Setup?* (z. B. freie Ideen/Skizze in `01_Skizzen/`, erste Hauptfigur bzw. Kernthese anlegen, oder gleich die Gold-Standard-Stilprobe kalibrieren?)

---

## ⚙️ Schritt 2: Projekt passgenau & ballastfrei einrichten

Sobald die Antworten da sind, führe autonom diese Schritte aus:

1. **Gewähltes Format-Profil aus `[_PROFILE_VORLAGEN/](_PROFILE_VORLAGEN/README.md)` entpacken:**
   - **Profil A (`roman`):**
     - Erzeuge `03_Bibel/` (`_INDEX.md`, `charaktere/`, `orte/`, `archiv/`, `Weltregeln_Glossar.md`, `Offene_Faeden.md`) aus `_PROFILE_VORLAGEN/01_roman/`.
     - Erzeuge `04_Manuskript/` (`00_Plot_Architektur.md` + ersten Kapitel-Ordner `K01_ Auftakt/` aus `Kapitel_Paket/`).
   - **Profil B (`serie`):**
     - Erzeuge `03_Bibel/` wie bei Roman + `03_Bibel/Serien_Modus.md` (`fortlaufend` oder `anthologie` eintragen) aus `_PROFILE_VORLAGEN/02_serie_anthologie/`.
     - Erzeuge `04_Episoden/S01E01_Pilot/` (mit `Episoden_Konzept.md` als `00_konzept.md`, `01_beats.md`, `text.md`, `99_summary.md`).
   - **Profil C (`sachbuch`):**
     - Erzeuge `03_Wissensbasis/` (`_INDEX.md`, `Quellen_und_Belege.md`, `Begriffe_Glossar.md`, `Fallbeispiele.md`) aus `_PROFILE_VORLAGEN/03_sachbuch/`.
     - Erzeuge `04_Manuskript/K01_Einleitung/` aus `_PROFILE_VORLAGEN/03_sachbuch/Kapitel_Paket/`.
   - **Profil D (`buehne`):**
     - Erzeuge `03_Ensemble_Sets/` (`_INDEX.md`, `rollen/`, `sets/`) aus `_PROFILE_VORLAGEN/04_buehne_drehbuch_hoerspiel/`.
     - Erzeuge `04_Skript/Akt1_Szene01/` aus `_PROFILE_VORLAGEN/04_buehne_drehbuch_hoerspiel/Szene_Paket/`.
   - **Profil E (`hybrid`):**
     - Kombiniere nur die vom Nutzer gewünschten Bausteine aus `_PROFILE_VORLAGEN/` (z. B. `03_Wissensbasis/` + erzählerische Szenen-Beats).
2. **Fremden Ballast wegräumen:**
   - Verschiebe `_PROFILE_VORLAGEN/` nach `Archiv/Onboarding_Vorlagen/` (oder lösche den Ordner auf Wunsch des Nutzers), damit im aktiven Arbeitsbereich **null Dateien fremder Buchformate** herumliegen.
3. **Konfiguration & Stammdateien setzen:**
   - Aktualisiere [STUDIO/_studio_config.json](STUDIO/_studio_config.json) (`title`, `profile`: `"roman"` | `"serie"` | `"sachbuch"` | `"buehne"` | `"hybrid"`, `language`, `series_mode`).
   - Befülle [Start.md](Start.md) (inkl. Verzeichnis-Links auf die neu erzeugten `03_...` und `04_...` Ordner!), [AGENTS.md](AGENTS.md) (Titel), [Projekt/Konzept_Vision.md](Projekt/Konzept_Vision.md), [Projekt/Entscheidungen.md](Projekt/Entscheidungen.md), [Projekt/Aktueller_Status.md](Projekt/Aktueller_Status.md) und [02_Stil/Stil_Charta.md](02_Stil/Stil_Charta.md).
   - Lege das Kickoff-Log `Log/YYYY-MM-DD_Session_01_Kickoff.md` an.
4. **HTML-Autoren-Studio bauen:**
   - Führe `python STUDIO/_build_studio.py` (bzw. `python3`) aus, damit `STUDIO/index.html` sofort im passenden Format-Design bereitsteht.

---

## 🏎️ Schritt 3: Knappe Start-Bestätigung + Tipps & Tricks

1. Bestätige in **max. 4–5 Zeilen**, dass das Buchprojekt eingerichtet ist, `STUDIO/index.html` bereitliegt (inkl. dem Handwerks-Ratgeber aus [KOMPENDIUM.md](KOMPENDIUM.md) im Reiter *Kompendium*) und nenne die wichtigsten Shortcuts (`weiter`, `beats`, `advocate`, `schreiben`, `lektorat`, `kanon-sync`/`fakten-sync`, `export`, `feierabend`).
2. Gib dem Autor am Ende kompakt diese **3 Praxis-Tipps** mit:

### 💡 Tipps & Tricks für deinen Schreiballtag
- **🎙️ Frei einsprechen statt tippen (STT – 100 % lokal):** Gerade für rohe Szenen-Ideen, Dialoge oder Erinnerungen eignet sich eine lokale Offline-Diktier-App wie **[Handy](https://github.com/cjpais/Handy)** (Open Source, kostenlos, 100 % offline für Windows/macOS/Linux, einfach normal im System installieren). Du sprichst frei drauflos – dein KI-Partner formt daraus saubere Beats.
- **🔊 Der „Ohren-Test“ – Vorlesen lassen (TTS):** Das Auge überliest holprige Sätze, das Ohr hört jeden falschen Takt sofort! Auf Wunsch richtet dir die KI ein Vorlese-Skript ein. **Wichtiger Datenschutz-Hinweis:** Cloud-Stimmen wie `edge-tts` klingen sehr natürlich, senden den Text aber übers Internet an Microsoft-Server – nutze für unveröffentlichte oder vertrauliche Manuskripte stattdessen eine **100 % lokale Offline-Stimme** (z. B. **Piper TTS** oder System-Stimmen).
- **🖨️ Schnelle Papier-Skizze & Schwester-HQ:** Wenn eine Karte, ein Tatort, ein Bühnenbild oder ein Sachbuch-Schaubild auf Papier schneller geht: Kritzel es in 30 Sekunden auf ein Blatt und tippe **`scan`** (Windows-Scanner) oder wirf ein Handyfoto in `01_Skizzen/scans/`.  
  *Und falls du neben deinem Buch noch viele andere Projekte, Recherchen oder Mails organisieren willst:* Dieses Studio ist 100 % kompatibel mit **[`simple-second-brain-hq`](https://github.com/robertgampus-commits/simple-second-brain-hq)** – du kannst deinen kompletten Buchordner jederzeit einfach dort in `PROJEKTE/` hineinschieben.
