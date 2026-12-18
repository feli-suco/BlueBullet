🌐 **Language / Idioma:** [Español](README.md) | **English**

# Blue Bullet v3

[![License: CC BY-NC-ND 4.0](https://img.shields.io/badge/License-CC%20BY--NC--ND%204.0-lightgrey.svg)](LICENSE)

3D-printed FPV pusher flying wing with **detachable wings and nose**, engineered for continuous **spiral vase mode printing (LW-PLA, 0% infill, zero supports, zero modifiers)** and DJI digital FPV.

![Blue Bullet v3 complete](docs/imagenes/00_avion_completo_iso.png)

---

## Key Specifications

| Parameter | Value |
|---|---|
| **Wingspan** | `1,205 mm` with winglets (`1,078 mm` without winglets) |
| **Fuselage length** | `412 mm` (`Z = 332 → 744 mm`) |
| **Airfoil** | `MH60` (self-trimming reflex flying wing airfoil, reinforced `1.15 mm` trailing edge) |
| **Wing area** | `~22 dm²` · **MAC**: `209.6 mm` · **Target CG**: `Z = 494–500 mm` (`32.5–38.5 mm` ahead of the `F01–F02` outer seam) |
| **Printer / Slicer** | Anycubic Kobra 3 (`0.4 mm` nozzle) · Anycubic Slicer Next / OrcaSlicer |
| **Materials** | **LW-PLA** (0% infill spiral vase airframe), **PLA** (auxiliary parts/trays/covers), **PETG** (motor mount & nose rings), **TPU** (GPS mount) |
| **Motor & propeller** | Axisflying Bando 2207.5 1860 KV · `6×4` prop (*pusher*) |
| **ESC** | BLHeli 50 A |
| **Flight controller / Firmware** | Matek F405-Wing V2 · INAV |
| **FPV video** | DJI O4 Air Unit Pro + camera + 2 antennas |
| **Receiver / GPS** | GEPRC ELRS GemX C3 (915 MHz + 2.4 GHz) · GEPRC GEP-M10-DQ |
| **Servos** | 2× MG90S (in detachable covers `AP05`) |
| **Battery** | 4S 1500 mAh LiPo (`77 × 40.5 × 34.5 mm`, ~183 g) |
| **Main spar** | Continuous Ø8 mm carbon fiber tube (`Z = 425 mm`) |

---

## Project Documentation

- **[Step-by-Step Assembly Guide (illustrated)](docs/en/ASSEMBLY_GUIDE.md)** — Complete hardware/inserts/carbon BOM and nose-to-tail build sequence.
- **[Printing List & Slicer Settings](docs/en/PRINTING_LIST.md)** — Full inventory of final STL files, bed dimensions, and slicing profiles.
- **[Design Data & Center of Gravity](docs/en/DESIGN_DATA.md)** — Coordinate system, geometry, longitudinal `Z` layout, CG, and static margin.
- **[Weight Table](docs/en/WEIGHTS.md)** — Measured and estimated v3 weights and balance impact.
- **[Programming & Setup (INAV / EdgeTX)](docs/en/INAV_SETUP.md)** — Verified `INAV 8.0.1` configuration ([`diff all` backup](docs/inav_diff_all_v3.txt)), UARTs, modes, and failsafes.
- **[Launch, Flight & Landing Guide](docs/en/FLIGHT_GUIDE.md)** — Field pre-flight checklist, switch cheat sheet, `NAV LAUNCH` hand-launch procedure, LW-PLA belly landing, and post-maiden tuning.
- **[CAD Architecture & Recipes](docs/en/TECHNICAL_SPECIFICATIONS.md)** · [Wing Recipe](docs/en/WING_RECIPE.md) · [Fuselage v3 Architecture](docs/en/FUSELAGE_V3_PLAN.md) · [Changelog](docs/en/CHANGELOG.md)

---

## Repository Structure

```text
Blue Bullet/
├── README.md                             Project overview (Spanish)
├── README.en.md                          Project overview (English — this file)
├── CAMBIOS.md                            Full design changelog (Spanish)
├── Blue Bullet slicer project.3mf        Pre-configured slicer project (Anycubic Slicer Next)
├── STL_DEFINITIVO_v3/                    All final print-ready STLs (Z = 0 on build plate)
│   ├── 01. FUSELAJE/
│   │   ├── 01A. Estructura Fuselaje (LW-PLA)/               F01 – F05
│   │   └── 01B. Piezas Auxiliares Fuselaje (PETG y PLA)/    FP01 – FP21 (incl. nose rings FP20-FP21, TPU GPS & sleeve FP19)
│   └── 02. ALAS, ELEVONES Y WINGLETS/
│       ├── 02A. Estructura Alas y Superficies (LW-PLA costillado)/  A01, A02, A04 – A07
│       └── 02B. Piezas Auxiliares Alas (PLA)/               AP01, AP02, AP04 – AP07
├── docs/                                 Spanish guides, printing list, design data, weights & INAV
│   ├── en/                               Complete English documentation
│   └── imagenes/                         Step-by-step v3 assembly renders (shared by both languages)
└── receta/                               Parametric Python scripts (Autodesk Fusion 360)
```

> **Master CAD design in Autodesk Fusion 360**: document `Blue Bullet v3 limpio` → final assembly **`00. BLUE BULLET v3 - DEFINITIVO`**.

---

## License

**© 2026 [feli-suco](https://github.com/feli-suco)** — This project is licensed under **[Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0)](LICENSE)**.

- **Allowed:** downloading, printing, and building the aircraft for **personal, non-commercial use**, and sharing links to the original repository with attribution (`feli-suco`).
- **Not allowed without prior written permission:**
  - **Commercial sale or exploitation** of either the digital files (`STL`, `3MF`, `receta/` CAD scripts, documentation, or renders) or **physically printed parts, kits, or completed aircraft** on any platform (Etsy, Cults3D, eBay, stores, etc.).
  - **Redistribution of modified or derivative versions** of the design.

See the full license text in [LICENSE](LICENSE).
