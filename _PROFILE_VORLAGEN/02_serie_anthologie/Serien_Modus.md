---
series_mode: fortlaufend
cold_storage_dir: "archiv"
---

# 📺 Serien-Modus & Kontinuitäts-Regeln

## 1. Aktiver Modus (`fortlaufend` vs. `anthologie`)
- **`fortlaufend` (Standard):** Figuren und Welt entwickeln sich von Folge zu Folge weiter. Vor dem Schreiben von Episode `N` muss Episode `N-1` auf `status: gesichert` stehen und ihre `99_summary.md` geladen werden.
- **`anthologie` (Isolations-Modus):** Jede Episode steht für sich allein (z. B. Märchen-, Mythen- oder Kurzgeschichten-Reihe). Die gemeinsame Stil-Charta gilt, aber Handlungen früherer Episoden werden beim Schreiben **strikt ignoriert**, sofern nicht explizit gecastet.

## 2. Tiefenarchiv (*Cold Storage* in `03_Bibel/archiv/`)
- Figuren und Schauplätze, die über viele Folgen pausieren, werden nach `03_Bibel/archiv/` verschoben (`status: archiv`), damit `_INDEX.md` schlank bleibt – sie gehen nie verloren und können jederzeit wieder für eine Folge gecastet werden.
