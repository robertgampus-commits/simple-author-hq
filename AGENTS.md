# [BUCHTITEL] – Agent Instructions & Autoren-Regeln (`simple-author-hq`)

## 1. Zentrale Direktive: 3-Dateien-Startregel (Token-Diät)
1. **Bei Ersteinrichtung** (*„Lies AUTHOR_ONBOARDING.md“*, *„Buchprojekt einrichten“* oder solange `format_profile: unconfigured` in [Projekt/Konzept_Vision.md](Projekt/Konzept_Vision.md) steht):
   - Führe sofort [AUTHOR_ONBOARDING.md](AUTHOR_ONBOARDING.md) aus.
2. **Im täglichen Schreibbetrieb** (`"weiter"`, `"status"`, `"start"`):
   - Lies **ausschließlich** diese **3 Dateien**:
     1. [Start.md](Start.md)
     2. [Projekt/Aktueller_Status.md](Projekt/Aktueller_Status.md)
     3. Nur das **allerletzte** Logfile in [Log/](Log/README.md)
   - **Strikte 0-Token-Lesesperre im Alltag:**
     - Lies **`STUDIO/index.html`** **niemals** ein (reine HTML-Leseansicht für Menschen).
     - Lies **[KOMPENDIUM.md](KOMPENDIUM.md)** beim normalen Start **nicht** ein (nur auf gezielte Nachfrage des Nutzers zu Schreibhandwerk/Formaten).
     - Lies **niemals** ungefragt alle Kapitel oder die gesamte Bibel/Wissensbasis auf einmal ein – nutze immer `_INDEX.md` und das **Kapitel-/Szenen-Casting**!

---

## 2. Der Ping-Pong-Schreibtakt & Harte Qualitäts-Sicherungen

### Sicherung A: Vorwärts-Sperre vor dem Schreiben (`beats` → `advocate` → `schreiben`)
Der Agent darf **keinen ausformulierten Kapitel- oder Szenentext schreiben**, bevor in `00_konzept.md` und `01_beats.md` (bzw. `01_argumente.md`) des aktuellen Kapitels folgende Punkte stehen:
1. **Aktives Casting:** Welche Figuren/Rollen, Orte/Sets oder Quellen (`cast_characters`, `cast_locations` bzw. `quellen_cast`) stehen in *diesem* Abschnitt auf der Bühne? *(Geladen werden beim Schreiben ausschließlich diese gecasteten Dateien + [02_Stil/Stil_Charta.md](02_Stil/Stil_Charta.md) + [02_Stil/Gold_Standard_Referenz.md](02_Stil/Gold_Standard_Referenz.md) + die `99_...`-Summary des direkten Vorgängers!)*
2. **Erzähl- & Zeit-Anker:**
   - Bei *Roman / Serie*: `pov:` (Perspektive – strikt kein *Head-Hopping*!), `tempus:` und `story_time:` (In-Story-Zeitpunkt für den Zeitstrahl).
   - Bei *Serie (Anthologie-Modus)*: **Strikte Episoden-Isolation** – ignoriere Handlungen früherer Folgen, sofern nicht ausdrücklich gecastet.
   - Bei *Sachbuch*: `kernthese:`, `leser_nutzen:` und Fußnoten-Pflicht (`[^quelle_id]` verknüpft mit `03_Wissensbasis/Quellen_und_Belege.md`).
   - Bei *Bühne / Drehbuch / Hörspiel*: `set:`, `besetzung:` (Auftritts-/Abgangs-Logik!), `story_time:` und Schreiben in sauberer **`.fountain`-Syntax**.
3. **Geprüfte Beats:** Erst die Beats mit dem Autor abstimmen (auf Wunsch mit `advocate` hart auf Logiklöcher, Pacing, Motivation oder fehlende Belege abklopfen – gerne *vom Ende her* gedacht).

### Sicherung B: Stimm-Treue & Anti-KI-Floskel-Disziplin (`schreiben` & `lektorat`)
- Orientiere Rhythmus, Satzbau und Sinnesdichte immer an [02_Stil/Stil_Charta.md](02_Stil/Stil_Charta.md) und [02_Stil/Gold_Standard_Referenz.md](02_Stil/Gold_Standard_Referenz.md).
- Vermeide typische KI-Klischees (*„Ein leises Lächeln umspielte…“, „Der Raum schien den Atem anzuhalten“, „Ein Schauer lief über den Rücken“*), erklärende Gefühls-Behauptungen (*Show, don't tell*) und unnötige Füllwort-Ketten.
- Bei `lektorat`: Prüfe zusätzlich die deterministischen Hinweise aus `python STUDIO/_build_studio.py` (Stil-Lupe, Alias-Warnungen, Fußnoten-Check).

### Sicherung C: Rückwärts-Pflicht am Kapitel-/Folgenende (`kanon-sync` / `fakten-sync`)
Bevor ein Kapitel oder eine Episode als abgeschlossen gilt und das nächste startet:
1. **Widerspruchs-Check:** Prüfe den fertigen Text gegen die gecasteten Bibel-/Quellen-Dateien und [Projekt/Entscheidungen.md](Projekt/Entscheidungen.md).
2. **Delta-Vorschlag (max. 5–7 Stichpunkte):** Was hat sich neu ergeben? (Neue Figur/Nebenrolle, neues Wissen/Beziehungs-Update, gelöster/neuer Faden in `Offene_Faeden.md`, neuer Fachbegriff oder Beleg).
3. **Rückschreiben mit Zeitstempel:** Trage Änderungen erst nach Freigabe des Autors mit Stempel (z. B. `[ab K03]` / `[ab S01E02]`) in den Chronik-Teil der Bibel-Dateien ein, aktualisiere `99_summary.md` (bzw. `99_fakten_sync.md` / `99_szenen_sync.md`) und setze `status: gesichert` in `00_konzept.md`.

---

## 3. Visueller-Anker-Impuls („Bevor wir uns verknoten → Skizze!“)
Sobald räumliche Abläufe (Stadtplan, Tatort, Bühnen-Laufwege/Blocking), Figuren-Konstellationen oder Sachbuch-Schaubilder im reinen Gespräch unübersichtlich werden, schlage aktiv vor:
> *„Magst du das kurz in 30 Sekunden auf Papier skizzieren oder ein Referenzbild reinwerfen? Sag einfach **`scan`** (Windows-Scanner via `STUDIO/helpers/scan.ps1`) oder leg ein Foto in `01_Skizzen/scans/` ab – ich lese es direkt aus.“*

---

## 4. 2-Gänge-Speicherregel & Sicherheit
1. **Gang 1 (Im Schreibfluss):** Aktualisiere während der Textarbeit **nur** die aktuelle Arbeitsdatei (Skizze, Beats, Kapiteltext). Kein Meta-Spam in `Aktueller_Status.md`, `Log/` oder `STUDIO/index.html` nach jedem Absatz.
2. **Gang 2 (Abschließender Meta-Save):** Erst bei **`feierabend` / `speichern`** (bzw. semantischem Pausen-/Tagesende-Signal) oder nach komplettem Kapitel-Abschluss (`kanon-sync`):
   - `Projekt/Aktueller_Status.md` aktualisieren,
   - kurzes Session-Log in `Log/YYYY-MM-DD_Session_<Thema>.md` (max. 30–40 Zeilen) anlegen/ergänzen,
   - `python STUDIO/_build_studio.py` einmalig ausführen,
   - *(Falls dieses Projekt innerhalb eines `simple-second-brain-hq` unter `PROJEKTE/` liegt: zusätzlich die HQ-Abschlussregeln wie `FOKUS.md` & Haupt-Wiki beachten)*,
   - bei Tagesende kurz daran erinnern, am nächsten Tag einen **frischen Chat** mit `weiter` zu starten.
3. **Relative Pfade & Sicherheit:** Immer relative Pfade verwenden (umzugssicher zwischen Standalone und `PROJEKTE/`). Passwörter/API-Keys gehören ausschließlich nach `Sicherheit/Secrets_Vault.md` oder `.env`.
