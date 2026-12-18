🌐 **Language / Idioma:** [Español](../receta_ala.md) | **English**

# Wing Recipe v3 (Final Reinforced Release — 2026-12-18)

Parametric engineering documentation for the **Blue Bullet v3** wing (`receta/receta_ala.py` + v3 reinforcement scripts).

> **Final reinforced v3 updates (2026-12-18):**
> - **`±45°` geodesic ribs at `20 mm` pitch on `A01` & `A02`** (`reforzar_alas_20mm_v3.py`, `envolver_conducto_a01_v3.py`, `corregir_base_a02_v3.py`, `extender_costillas_punta_a02_v3.py`): doubled rib density (`40 → 20 mm`) across both wing panels; on **`A01`**, both `+45°` and `-45°` families wrap concentrically around both the `Ø8` spar and the `10 × 5 mm` oval servo conduit (`0` floating cuts, `0.005 mm` high-res B-Rep mesh); on **`A02`**, ribs start on **Layer 1** and extend all the way to the top edge of the `3.60 mm` hollow male tenon (`L1277`).
> - **Reinforced `1.15 mm` trailing edge**: smoothly lofted onto `A01`, `A04`, `A05`, and `A06` to eliminate any chord loss in spiral vase mode (`real_loss = 0.00 mm` in *Arachne* and *Classic*).
> - **Hinge reinforcements on `A01` & `A06`** (`reforzar_cono_a01.py`, `AP06`, `AP07`): on `A01`, diagonal rib `A` ties directly into the `C02` pin cone apex (`X = −307.09 mm`), reducing cone overhang from `0.44 → 0.22 mm/layer`. Two flush PLA backing wedges hug the `C02` sleeve from behind: **`AP06`** (`10 mm`, in `A01`) and **`AP07`** (`8 mm`, in `A06`).
> - **Reinforced elevons (`A04` + `A05`, `reconstruir_elevones_v3.py`) & control horns (`AP04`)**: replaced the legacy `0.80 mm` tab with a **`5.80 mm` hollow aerodynamic lap joint** (closed male tenon on `A05` with `inset = 0.68 mm` and internal rib + `6.60 mm` open female socket on `A04`, printed with **`Bottom = 0`**); **4× `C02` hinge bores enlarged to `Ø2.55 mm`** with `≤ 42°` cones and single `0.14 mm` front slit; **dense `±45°` ribs at `20 mm` pitch** (`LIG = 0.70 mm`); preserves the `1.15 mm` TE, 45° pocket for **`AP04`** (`X = ±360.30 mm`, single `Ø1.60 mm` hole, `46.4 mm` pushrod), and `AP02` clip pocket.
> - **Servo covers (`AP05`)**: solid PLA (`100%` infill, `0.16 mm`) inside `02B. Piezas Auxiliares Alas (PLA)`.
> - **Reinforced pinless winglets (`A06` + `A07`, `reforzar_winglets_a06_a07_v3.py`)**: eliminated legacy `AP03` tabs and all 4 alignment carbon pins (`A06–A07` butt-glues directly on the flat 45° cut); **100% interlocking `A02` ↔ `A06`** (`3.60 mm` male tenon on `A02`, `3.85 mm` open female base on `A06` with `Bottom = 0`); **`A06`** has **15 ribs** (`13` counter-phase zigzag welded at `0.60 mm` solid, `0.58 mm` midplane weld, ~40° V-convergence, continuous upper handover, and direct weld to the 45° top face with `stop_t = 0.54 mm` + 2 rear Layer-1 ribs); **`A07`** has **11 full-height zigzag ribs from Layer 1 to tip** (`0.60 mm` welded nodes, `LIG = 0.75 mm` on smooth outer skin).
> - **Removed Ø6 anti-rotation pin**: detachable wing alignment is handled cleanly by the `C01` Ø8 main spar + `FP02`/`AP01` root plates + 2× M3 bolts per wing (`Z = 440` and `600`).

---

## 1. Workflow & Validation Protocol

1. Every geometric rule is documented before scripting.
2. Every new feature is validated on a 40 mm test coupon before entering the full wing.
3. Every build passes two mandatory checks:
   - **Geometric slice validator** (`validador_espiral.py`): single closed wire per layer (`wires == 1`) and maximum overhang `≤ 0.44 mm/layer`.
   - **Real slicer CLI audit** (OrcaSlicer / Anycubic Slicer Next): `0` travels, `0` contour drops across `0.42–0.50 mm` (*Arachne* and *Classic*), and visual G-code layer inspection.
4. Every STL release is logged in [CHANGELOG.md](CHANGELOG.md).

---

## 2. Baseline Wing Parameters (`receta_ala.py`)

### Master Airfoil Body
| Parameter | Value |
|---|---|
| Master solid | `Ala v3 izq MH60 12% (superficie exterior)` inside `Ala v3 maestra` (untouched reference) |
| Root / Tip span | `X = −69.25` / `X = −561.6 mm` |
| Leading edge (straight) | `Z = 621.6 + 0.5759 · (X + 69.25)` |
| Coordinate axes | `X` span (negative toward right tip), `Y` up, `Z` forward |

### Spiral Vase Print Baseline
| Parameter | Value |
|---|---|
| Layer height / Line width | `0.20 mm` / `0.45 mm`, 1 wall, Arachne (verified `0.42–0.50 mm`) |
| Slice gap closing radius | `0` (keeps `0.08 mm` rib slits open) |
| Bottom shell layers | **`0`** on `A01`, `A02`, `A04`, `A06` |
| Elephant-foot compensation | **`0`** |
| Print orientation | Upright, root/male on build plate, rotated diagonally |
| Rib slit width | `0.08 mm` (`0.05 mm` on M2 screw wedges) |
| Upper skin ligament | `0.70–0.78 mm` perpendicular to 3D skin |
| Maximum overhang | `45°` relative to vertical print axis |

### Span Split & Lap Joint
| Parameter | Value |
|---|---|
| Split plane | `X = −315.4 mm` (two ~246 mm panels) |
| Male tenon | On tip panel `A02`, `5.5 mm` long, `0.60 mm` radial inset |
| Male lead-in | `0.8 × 45°` chamfer |
| Step transition | `45°` ramp to outer skin |
| Female socket | Top `5.5 mm` of root panel `A01` (skin only, ribs stop cleanly) |

### Spar Tube & Servo Conduit
| Element | Value |
|---|---|
| Main carbon spar | `Ø8.35 mm` at `Y = 217.89, Z = 425`, root to `X = −369.6`, 45° cone cap, lower-skin slit + upper web |
| Servo cable conduit | `10 × 5 mm` oval, straight from servo bay funnel to root behind spar (`Z ≈ 407` at root), concentric rib wrap on `A01` |

### Servo Bay (`MG90S`)
| Parameter | Value |
|---|---|
| Center | `X = −344.85, Z = 356.3 mm` |
| Opening | `38.25 × 43.5 mm`, closing tipward in a 45° V-ramp |
| Remaining upper skin | `0.85 mm` |
| Cover recess | `0.80 mm` conformal, `65.75 × 61 mm`, R6 corners, 45° edge |
| Fasteners | 4× diamond M2 wells (`Ø1.45 mm`, `5 mm` deep, `0.05 mm` 45° wedge) |
| Root funnel | `36 mm` smooth transition into the `10 × 5 mm` servo conduit |

### Elevon Hinge Line
| Parameter | Value |
|---|---|
| Hinge axis | `Z = 323.2 + 0.381 · (X + 316.2)` |
| Clearance | `0.30 mm` between elevon/clip and wing shroud |

---

## 3. Core Geometric Rules (R1 – R10)

- **R1. Ribs:** run skin-to-skin from lower skin to `0.70–0.78 mm` below upper skin across the entire wing. Where a rib starts next to a cutout (servo bay, elevon shroud, LE), it grows via a **45° starting wedge** from the lower skin and terminates flat at the far boundary. If a starting wedge intersects an already-complete crossing rib, it starts straight supported by that intersection.
- **R2. Lap Joint:** ribs pass through the `A02` male tenon stopping `0.70 mm` inside its stepped-down skin (starting directly on **Layer 1**); the `A01` female socket is pure skin.
- **R3. Tubes & Conduits:** every internal tube or conduit is connected to the lower skin by a single `0.08 mm` slit and to the upper skin by a `0.08 mm` web stopping at `LIG`. Crossing `±45°` ribs wrap around both the `Ø8` spar (`RODEO_T = 0.70 mm`) and the `10 × 5 mm` oval conduit (`RODEO_C = 0.60 mm`) via concentric arcs so no rib ever floats in air.
- **R4. Servo Bay:** ribs clear the servo opening by `2.5 mm`; the bay ends in a 45° V-tip for clean supportless printing.
- **R5. Elevon Shroud & Hinge:** derived directly from the actual elevon + `AP02` clip bodies plus `0.30 mm` clearance; inner `C02` pin socket sits in the top `5.5 mm` of `A01` (reinforced with diagonal rib + `AP06`), outer `C02` pin socket sits in `A06` (reinforced with `AP07`).
- **R6. Validation:** every panel is audited independently in Fusion 360 and OrcaSlicer before STL export.
- **R7. Elevons (`A04`/`A05`):** printed upright in spiral vase mode (`+X` upward), joined by a `5.80 mm` hollow aerodynamic lap joint (`A05` male into `A04` open female base), `Ø2.55 mm` `C02` bores with single front slit and `≤ 36°` entry ramps, `20 mm` geodesic ribs, and `1.15 mm` trailing edge.
- **R8–R10. Winglets (`A06`/`A07`):** `75°` bend (`R = 44.7 mm`) with `15°` outward cant, split at `45°`. In final reinforced v3, `A02 ↔ A06` uses a direct `3.60 mm` hollow male/female lap joint (`A06` printed with `Bottom = 0`), `A06 ↔ A07` uses a clean flat 45° butt joint with no carbon pins, and both halves feature full counter-phase zigzag trusses (`15` ribs in `A06`, `11` ribs in `A07`) welded at `0.60 mm` solid node spacing with `1.15 mm` lofted trailing edge.
