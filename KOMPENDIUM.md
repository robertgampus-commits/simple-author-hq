# 📖 KOMPENDIUM – Schreibhandwerk, Industriestandards & Workflow

> **Für wen ist dieses Dokument?**  
> Ein kompakter, bodenständiger Praxis-Ratgeber für Menschen. Er erklärt, **warum** Profis im Writers' Room, im Verlagslektorat und am Theater genau diese Arbeitsschritte nutzen – und wie du sie hier zusammen mit deinem KI-Partner einsetzt.  
> *(Hinweis zur Token-Diät: Im lokalen HTML-Studio `STUDIO/index.html` jederzeit bequem lesbar; im täglichen KI-Start kostet dieses Dokument **0 Tokens**.)*

---

## Kapitel 1: Autor am Steuer – Warum „Ping-Pong“ jeden Textautomaten schlägt

Wer einer KI zuruft *„Schreib mir Kapitel 4, spannend, 3.000 Wörter!“*, bekommt fast immer denselben glatten Einheitsbrei: hübsche Oberfläche, null Subtext, Figuren mit derselben Stimme und nach fünf Kapiteln erste Logikbrüche.

Professionelles Schreiben mit einem KI-Agenten funktioniert anders – wie die Zusammenarbeit zwischen **Showrunner / Autor** und einem **disziplinierten Writers' Room**:
- **Du (der Mensch)** gibst die Prämisse, die moralische Reibung, die eigenwilligen Details, Handskizzen und das letzte Wort.
- **Die KI (dein Partner)** hält das Gedächtnis zusammen, stellt unangenehme Dramaturgie-Fragen (*Devil's Advocate*), baut Entwürfe streng entlang deiner Beats und prüft Fakten sowie Kontinuität.

**Die goldene Regel dieses Systems:** Wir trennen **Denken (Struktur & Beats)** strikt vom **Formulieren (Prosa & Dialog)**. Ein Logikloch in einer 5-Zeilen-Beat-Liste ist in 20 Sekunden repariert. Dasselbe Logikloch in 25 fertig ausformulierten Seiten tut weh und wird aus Bequemlichkeit oft schöngeredet.

---

## Kapitel 2: Die 5 Formate im Vergleich (Entscheidungshilfe fürs Onboarding)

Nicht jedes Buch braucht denselben Werkzeugkasten. Darum stellt [AUTHOR_ONBOARDING.md](AUTHOR_ONBOARDING.md) gleich zu Beginn die Weiche:

| Format | Wann wählen? | Was ist hier das Herzstück? |
| :--- | :--- | :--- |
| **1. Roman / Erzählung** | Durchgehende Handlung in einem Band (Krimi, Thriller, Fantasy, Literatur, Biografischer Roman). | **Figuren-Entwicklung über Kapitel**, Perspektiv-Disziplin (`POV`), In-Story-Zeitstrahl & Spannungsbogen (gerne *vom Ende her* konstruiert). |
| **2. Serie & Anthologie** | Mehrteilige Buch-, Kinderbuch- oder Hörbuchreihen. | **Folgen-Kontinuität** + Tiefenarchiv (*Cold Storage* für pausierte Figuren) – oder bei **Anthologien** (z. B. Märchen-/Kurzgeschichten-Reihe) strikte **Episoden-Isolation**, damit Folge 7 nichts aus Folge 3 vermischt. |
| **3. Sachbuch / Fachbuch** | Ratgeber, Wirtschaftsbuch, Wissenschaft für Einsteiger, Essay-Sammlung. | **Kernthese pro Kapitel**, belastbare Quellen (`[^quelle_id]`), klare Fachbegriffe, echte Fallbeispiele und Schutz vor Wiederholungen über Kapitel hinweg. |
| **4. Bühne / Drehbuch / Hörspiel** | Theaterstück, Filmskript, Audio-Drama, Dialog-Serie. | **Szenische Präsenz** (*Wer ist im Raum?*), Subtext im Dialog, Klang/Bühnenbild, offener **`.fountain`-Industriestandard** ( *1 Seite ≈ 1 Spielminute*). |
| **5. Hybrid** | Erzählendes Sachbuch, Reportage-Roman, Graphic-Novel-Skript, Lehr-Geschichte. | Verbindet Fakten-/Quellen-Wächter aus dem Sachbuch mit Szenen-Beats und Figuren-Casting aus der Fiktion. |

---

## Kapitel 3: Warum diese Bausteine echte Industriestandards sind

### 1. Skizzen (`01_Skizzen/`) vs. Bibel / Wissensbasis (`03_...`) – Spielwiese trennen vom Gesetz
- **Das Problem:** Wenn halbfertige Einfälle und fest beschlossene Fakten im selben Ordner liegen, hält die KI (und nach drei Wochen auch der Autor) ein verworfenes Gedankenspiel plötzlich für Kanon.
- **Der Standard:** `01_Skizzen/` ist das schmutzige Notizbuch (inkl. eingescannten Papierskizzen via `scan`). Erst was wirklich gilt, zieht um nach `03_Bibel/` bzw. `03_Wissensbasis/` oder als 1-Zeiler nach [Projekt/Entscheidungen.md](Projekt/Entscheidungen.md).

### 2. Stil-Charta + Gold-Standard-Szene (`02_Stil/`) statt Wunschzettel-Prompts
- **Das Problem:** Abstrakte Befehle wie *„Schreib atmosphärisch, lebendig und tiefgründig“* versteht jedes Sprachmodell als Einladung zu Kitsch und Adjektiv-Ketten.
- **Der Standard:** Eine kurze, scharfe **Stil-Charta** (inkl. klarer *No-Gos*) kombiniert mit **einer einzigen echten Referenz-Passage (300–600 Wörter)** in [02_Stil/Gold_Standard_Referenz.md](02_Stil/Gold_Standard_Referenz.md). Eine konkrete Textprobe kalibriert Satzrhythmus, Temperatur und Dialog-Takt präziser als hundert Regeln.

### 3. Das Casting-Prinzip (`00_konzept.md`) – Wie am Theater & Filmset
- **Das Problem:** Hat ein Roman 25 Figuren und 15 Schauplätze (oder ein Sachbuch 80 Quellen) und man kippt bei Kapitel 12 alles gleichzeitig in den KI-Kontext, verwässert der Fokus, Nebenfiguren tauchen unpassend auf und die Token-Kosten explodieren.
- **Der Standard:** Vor jedem Kapitel wird **gecastet** – nur die 2–4 Figuren, 1–2 Orte oder 3–5 Quellen, die *jetzt* wirklich auf der Bühne stehen, werden geladen. Unser Studio-Wächter prüft über Spitznamen (`aliases:`) automatisch mit 0 Tokens, ob im Text jemand auftaucht, der oben vergessen wurde.

### 4. POV, Tempus & In-Story-Zeitstrahl
- **Das Problem:** Zwei der häufigsten Gründe, warum Lektoren Manuskripte ablehnen:
  1. **Head-Hopping (Perspektivbruch):** Das Kapitel wird aus der Sicht von Figur A erzählt, doch mitten im Absatz steht plötzlich, was Figur B innerlich denkt.
  2. **Chronologie-Unfälle:** Zwischen Kapitel 4 und 6 vergehen gefühlt drei Tage, laut Dialog war gestern aber erst Montag.
- **Der Standard:** Jedes Kapitel trägt oben drei klare Anker (`pov`, `tempus`, `story_time`). Das HTML-Studio baut daraus automatisch eine **In-Story-Timeline** neben deiner Kapitelreihenfolge – ideal auch bei Rückblenden oder Krimi-Plots.

### 5. Beats & *Devil's Advocate* vor dem Fließtext
- **Das Problem:** Wer ohne Szenen-Wendepunkt drauflosschreibt, produziert Szenen, in denen Figuren nett reden, am Ende aber exakt derselbe Zustand herrscht wie am Anfang (*tote Szene*).
- **Der Standard:** Im Film- und Serien-Handwerk besteht jede tragende Szene aus **4–7 Beats** mit einer klaren Veränderung (*Anfangszustand ≠ Endzustand*). Mit dem Befehl **`advocate`** schlüpft die KI vor dem Schreiben in die Rolle des unbequemen Dramaturgen: *„Warum verrät er das Geheimnis hier schon? Warum geht sie nicht einfach zur Tür hinaus? Wo ist der Beleg für diese These?“*

### 6. Zweigeteilte Figurenblätter & der Pflicht-`kanon-sync`
- **Das Problem:** Figuren verändern sich. Was in Kapitel 1 stimmte (*„Kennt die Stadt nicht“, „Vertraut ihrem Mentor blind“*), ist in Kapitel 9 falsch. Überschreibt man das Figurenblatt einfach, verliert man die Historie für spätere Überarbeitungen früher Kapitel.
- **Der Standard:** Jedes Bibel-Blatt hat oben den **unveränderlichen Kern** und unten eine **zeitgestempelte Chronik** (`[Start] ...`, `[ab K04] ...`). Und am Ende jedes Kapitels sorgt **`kanon-sync`** (bzw. **`fakten-sync`**) dafür, dass neue Ereignisse, Verletzungen, Erkenntnisse oder Begriffe sofort zurück ins Register wandern.

### 7. Deterministische Stil-Lupe, `.fountain` & Verlags-Normseite (`.docx`)
- **Stil-Lupe (0 Tokens):** Sprachmodelle sind blind für eigene Lieblingsfloskeln und schleichende Füllwort-Häufungen. Deshalb prüft `STUDIO/_build_studio.py` den Text mathematisch-deterministisch auf Füllwörter, Wortwiederholungen im Nahbereich, Bandwurmsätze (> 35 Wörter) und typische KI-Klischees.
- **Fountain (`.fountain`):** Im Film- und Bühnenbereich der weltweite Klartext-Standard – liest sich wie sauberes Markdown, lässt sich aber verlustfrei in *Final Draft*, *Fade In* oder Produktions-PDFs überführen.
- **Verlags-Normmanuskript (`.docx`):** Agenturen und Verlagslektorate arbeiten mit Word (*Änderungen nachverfolgen*) und rechnen in **Normseiten** (30 Zeilen × 60 Anschläge ≈ 1.500–1.800 Zeichen inkl. Leerzeichen). `STUDIO/_export_manuskript.py` erzeugt dieses Format per Knopfdruck direkt aus deinen Markdown-Kapiteln.

### 8. Die fünf visuellen Studio-Werkzeuge für Langform, Dialog & Überarbeitung
Sobald ein Buch über ein paar Kapitel hinauswächst, reichen reine Textordner nicht mehr aus. Das Offline-Studio (`STUDIO/index.html`) bietet dafür fünf spezialisierte Werkzeuge – alle 100 % lokal, mit 0 Tokens im Alltag:
- **📊 Figuren-Zeitstrahl (`Zeitleiste_Figuren.md`):** Ein interaktiver **4-Stufen-Zeitstrahl** (*Übersicht / Jahr / Monat / Tag*), der alle Lebensläufe, Epochen, Alibis und Ereignisse parallel darstellt. Das Fadenkreuz berechnet beim Überfahren automatisch das **Live-Alter jeder Figur** – ideal, um Generationen- oder Alibi-Fehler in Sekunden aufzudecken.
- **🕸️ Beziehungsmatrix (`Beziehungsmatrix.md`):** Eine gerichtete Entfernungs-Tabelle (**`Zeile → Spalte`**) über den gesamten Cast. Jede Zelle zeigt, wie Figur A zu Figur B steht (oder was sie über sie weiß) – so springen **Asymmetrien, blinde Flecken und doppelte Böden** sofort ins Auge. Über Figuren-Chips oben lassen sich beliebige Gruppen gezielt filtern.
- **⏱️ Kapitel-Faden (`01_Kapitelliste*.md`) vs. 🗂️ Corkboard:** Der **Kapitel-Faden** zeigt den kompletten Bauplan des Buches (alle Teile und geplanten Kapitel vertikal im Verlauf – mit Suche, Teil-Filtern und Status-Abgleich), ohne vorab Dutzende leere Kapitel-Ordner anlegen zu müssen. Das **Corkboard** ist die Werkbank der aktiv angelegten Kapitel mit Wortzahl, Normseiten, Casting-Tags und automatischen Wächter-Warnungen.
- **🎙️ Stimmen & Dialoge (`02_dialoge.json` + Heuristik-Fallback):** Ein geteilter **Voice- & Dialog-Auditor**. Oben filterst du auf eine Figur (Voice-Drift-Check über den gesamten Roman) oder zwei Figuren (Dialog-Chemie), siehst live **Beiträge & Ø Wörter pro Aussage**, kannst Gedanken/Monologe oder graue Zwischenrufe anderer Figuren zuschalten – und jeder Klick links springt rechts direkt an die markierte Stelle im Romantext. Der **Zeitstempel- & Hash-Wächter** warnt sofort, wenn `text.md` nach dem letzten Dialog-Sync geändert wurde; per 1-Klick-Export entsteht zudem ein fertiges **TTS-Hörbuch-Skript (JSON)** inkl. Sprecher und Regieanweisung.
- **🕰️ Zeitreise (`Archiv/Zeitreise/<Kapitel>/`):** Die einfache Autoren-„Time Machine“ direkt im **Lesemodus**. Bei jedem Studio-Build sichert Python per Content-Hash automatisch einen **Tages-Snapshot** geänderter Kapitel (ohne `04_Manuskript/` zu vermüllen). Im aufklappbaren Zeitreise-Panel vergleichst du jede frühere Fassung per **Rot/Grün-Diff** gegen heute, liest sie pur oder kopierst einzelne Absätze mit einem Klick zurück (und ein komplettes Zurücksetzen erledigt der Chat-Befehl `rollback K01 auf YYYY-MM-DD`).

---

## Kapitel 4: Dein Tages-Spickzettel („How to Work with It“)

Ein typischer, entspannter Schreibzyklus in 6 kurzen Schritten:

1. **Ankommen:** Frischen Chat öffnen → **`weiter`** tippen. Die KI liest nur 3 kleine Dateien und sagt dir in 2 Sätzen, wo ihr steht.
2. **Skizzieren & Casten (`beats` / `scan`):** Kurz besprechen (oder einsprechen / Papierskizze per `scan` reinholen), was im Kapitel passieren soll. Gemeinsam `00_konzept.md` (Casting, POV, Zeit) und `01_beats.md` füllen.
3. **Belastungstest (`advocate`):** Die Beats einmal hart auf Logiklöcher, Spannungsabfall oder fehlende Quellen abklopfen lassen.
4. **Ausformulieren (`schreiben`):** Die KI schreibt (oder überarbeitet deinen Entwurf) streng anhand von Stil-Charta, Gold-Standard-Szene und gecasteten Dateien. *(Tipp: Du kannst die Textdatei jederzeit auch selbst in Obsidian, Typora oder iA Writer öffnen und weiterschreiben!)*
5. **Feinschliff & Ohren-Test (`lektorat` / `vorlesen`):** Stil-Lupe im HTML-Studio prüfen, Cheflektorat drüberlaufen lassen und Dialoge einmal laut gegenhören.
6. **Sichern (`kanon-sync` & `feierabend`):** Neue Fakten/Figurenentwicklungen bestätigen (`status: gesichert`), danach `feierabend` tippen → Log, Status und `STUDIO/index.html` aktualisieren sich automatisch. Beim nächsten Mal startest du wieder mit einem komplett frischen, schlanken Kontextfenster.
