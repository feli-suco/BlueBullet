🌐 **Language / Idioma:** [Español](../lista_de_impresion.md) | **English**

# Blue Bullet v3 — Printing List & Slicer Settings

Last updated: **2026-12-18** (Reinforced final v3 release).

All final STL files are located in **`STL_DEFINITIVO_v3/`**, already **oriented flat in print position (`Z = 0` on the bed)** and audited in **OrcaSlicer / Anycubic Slicer Next** (*Arachne* and *Classic* wall generators). **Do not rotate any part, and no modifiers (`R100`/`S3`/`S4`) are required.**

---

## 1. Print Profiles (Anycubic Kobra 3 · 0.4 mm Nozzle)

| Profile | Material | Layer | Walls | Infill | Top / Bottom | Flow / Temp | Supports |
|---|---|---:|---:|---:|---:|---:|---|
| **LW-PLA Spiral** | eSUN ePLA-LW | **0.20 mm** *(fixed, no variable layer height)* | **1** *(Spiral Vase, `0.45 mm`)* | **0%** | **0 top** / **0 bottom** *(or 2–3 on closed-base parts)* | **55%** · 235 °C | **None** *(5–8 mm Brim)* |
| **Precision PLA** *(servo covers `AP05`, `AP02`, `AP04`, `AP06`, `AP07`, `FP07`, `FP14`)* | Standard PLA | **0.16 – 0.20 mm** | 2–4 | 25–100% | 3–5 / 3–5 | 100% · 205–215 °C | **None** |
| **Auxiliary PLA** *(root plates, nose rings `FP20`/`FP21`, sled, trays, vent, etc.)* | Standard PLA | **0.20 mm** | 3–4 | 25–30% *(or 10–30% PETG on `FP20`/`FP21`)* | 4 / 4 | 100% · 205–215 °C | **None** |
| **PETG Motor Mount** (`FP01`) | PETG | **0.20 mm** | 4–5 | 45–100% | 5 / 5 | 100% · 235–245 °C | **None** |
| **TPU GPS** (`FP18`) | TPU 95A | **0.20 mm** | 3 | 20% | 4 / 4 | 100% · 220–230 °C | **None** |

> **Critical LW-PLA Spiral Vase Settings (Anycubic Slicer Next / OrcaSlicer):**
> - **Line width `Outer wall = 0.45 mm`** (guarantees clean rib-to-skin and internal node fusion across wings/winglets `LIG = 0.70–0.78 mm` and fuselage `LIG = 0.74–0.79 mm`, plus exact clearances on all lap joints), **`Slice gap closing radius = 0`**, **`Resolution = 0.005 mm`**, *Arachne* (or *Classic*) wall generator.
> - **Fixed `0.20 mm` layer height (DO NOT enable variable layer height):** changing layer height alters volumetric flow and causes over-foamed bands in foaming LW-PLA.
> - **Cooling & temperature:** identical temperature on layer 1 and all subsequent layers (`235 °C`), part fan `Min 30% (60 s)` → `Max 60% (5 s)` with **`Slow printing down for better layer cooling = OFF`** (slowing down on short layers causes LW-PLA over-foaming).
> - **Bottom shell layers:** use **`0`** on **`A01`**, **`A02`**, **`A04`**, **`A06`**, and **`F01`–`F04`** (essential on **`A04`** and **`A06`** so their open female sockets stay open). Where you want **`2–3` bottom layers** (e.g., `A05`, `A07`), use **`Concentric`** pattern on `Bottom surface` and `Internal solid infill`, `0.85` flow on both, `Apply gap fill = Nowhere`, and `Number of slow layers = 1`.
> - **Precision PLA (`0.16 mm`)**: strongly recommended for **`AP05`** (`5 × 0.16 = 0.80 mm` exact plate thickness, crisp M2 countersinks and teardrop holes for `MG90S`).
> - **Outer brim**: `5–8 mm` on tall, slender LW-PLA parts (`A01`, `A02`, `A04`, `A05`, `F05`, `A06`, `A07`) for rock-solid bed adhesion.

---

## 2. Fuselage — LW-PLA Airframe (`STL_DEFINITIVO_v3/01. FUSELAJE/01A. Estructura Fuselaje (LW-PLA)/`)

| ID | STL Filename | Qty | Bed Dimensions (mm) | Est. Weight (g) | Printing Notes |
|---|---|---:|---|---:|---|
| **F01** | `F01. Fuselaje Anillo 1 - Cola (LW-PLA costillado).stl` | 1 | `210.3 × 56.6 × 126.9` | ~43 | Flat front face at `Z = 461.5` (`5.5 mm` female socket for sleeve `FP19`), **continuous closed `Ø8` spar & servo cable tunnels**, **reinforced `8+8` front & `8+8` rear zigzag truss** closing the servo cable zone + 5 ribs above `FP05` pocket, 4 M2 GPS wells + cable duct. **Print with `Bottom = 0` + 5 mm Brim** |
| **F02** | `F02. Fuselaje Anillo 2 - Centro (LW-PLA costillado).stl` | 1 | `210.3 × 65.7 × 99.0` | ~35 | Clean `6 mm` rear female socket for `FP19` + 360° front male neck into `F03` (`0.40 mm` micro-seam ramp), node-welded `±35°` zigzag lattice (`0.60–0.70 mm` internal welds). Print with `Bottom = 0` + 5 mm Brim |
| **F03** | `F03. Fuselaje Anillo 3 - Delantero (LW-PLA costillado).stl` | 1 | `210.3 × 70.1 × 105.0` | ~58 | **Outer male neck (`5 mm`, `Z = 655..660`) for collar `FP20` (zero trimming)**, full-density belly/cheek/ladder lattice from **Layer 1** + clip pockets for `FP16` (`Y = 211.8..220.4`). Print with `Bottom = 0` + 5 mm Brim |
| **F04** | `F04. Morro desmontable (LW-PLA costillado).stl` | 1 | `126.2 × 70.4 × 71.0` | **21.3** *(measured)* | **Outer male neck (`5 mm`, `Z = 668.5..673.5`) for collar `FP21`**, **full 360° monocoque lattice from Layer 1 with zero holes** (belly, roof↔belly flanks welded at `0.58 mm`, L-bulkheads around `FP10`/DJI O4 Pro, front spine). Print with `Bottom = 0` + 5 mm Brim |
| **F05** | `F05. Tapa bahia superior (LW-PLA costillado).stl` | 1 | `75.2 × 23.5 × 197.8` | ~18 | Printed upright (`197.8 mm` tall). 13 vertical roof ribs (`72–90°`) + 6 horizontal skirt ribs (`90°`), narrow `0.04 mm` slits and `0.74 mm` ligament (`maxOv = 0.38 mm`). **Use `Slice gap closing radius = 0` + 8 mm Brim** |

---

## 3. Fuselage — Auxiliary Parts (`STL_DEFINITIVO_v3/01. FUSELAJE/01B. Piezas Auxiliares Fuselaje (PETG y PLA)/`)

| ID | STL Filename | Mat. | Qty | Bed Dimensions (mm) | Infill | Notes |
|---|---|---|---:|---|---:|---|
| **FP01** | `FP01. Bancada motor (PETG).stl` | **PETG** | 1 | `64.3 × 34.3 × 30.0` | 45% *(Gyroid, 4 walls)* | **Lightened (`11.4 g` PETG, `−39%` weight)**, flat rear face on bed (`0` supports: 6× 45° windows + 45° wire cutout + 2 cooling slots). 8 mm Brim, 80 °C bed, 20–30% fan. Takes 2× `M3 × Ø5 × L4 mm` brass inserts |
| **FP02** | `FP02. Placas raiz fuselaje izq y der (2x PLA) - IZQ / DER.stl` | PLA | 2 | `259.3 × 31.2 × 9.6` | 30% | Rotate diagonally on 250 mm beds (`259.3 mm` long) |
| **FP05** | `FP05. Lengueta trasera tapa (PLA).stl` | PLA | 1 | `21.5 × 11.0 × 18.8` | 50% | Rear tab of `F05`, thickened to `3.25 mm` (`0.25 mm` snug fit under `F01` + 45° lead-in chamfer) |
| **FP06** | `FP06. Caja guia pestillo tapa (PLA).stl` | PLA | 1 | `21.0 × 43.4 × 9.6` | 30% | Houses `Ø4.5 × 20 mm` compression spring |
| **FP07** | `FP07. Pestillo deslizante muelle O4.5 (PLA).stl` | PLA | 1 | `36.3 × 10.8 × 12.0` | 50% | Oriented for maximum shear strength |
| **FP10** | `FP10. Trineo FPV DJI O4 Pro unificado (PLA).stl` | PLA | 1 | `52.2 × 70.7 × 33.4` | 25% | **DJI O4 Air Unit Pro optimized (`~12.5 g`, `0` supports):** `52.2 mm` width for snug press-fit inside `FP21` (`0.08 mm/side`) with `0.5 mm` lead-in chamfer, front stop to `FP13`, camera ears `+1.5 mm` (`0%` vignetting at `155°`) |
| **FP11** | `FP11. Rejilla antenas DJI (PLA).stl` | PLA | 1 | `39.2 × 56.5 × 14.4` | 30% | Upper DJI cooling vent (bolts directly into integrated M2 lug on `FP21`) |
| **FP13** | `FP13. Tapa frontal aerodinamica camara (PLA).stl` | PLA | 1 | `62.0 × 36.6 × 7.3` | 30% | Flat rear face on bed |
| **FP14A/B** | `FP14A / FP14B. Vaina antena DJI izq / der a 45 deg (PLA).stl` | PLA | 2 | `6.5 × 6.6 × 16.1` | 100% | Use a small brim (tiny parts) |
| **FP15** | `FP15. Pestana delantera rejilla antenas (PLA).stl` | PLA | 1 | `13.3 × 7.1 × 7.0` | 100% | Front retaining clip for `FP11` |
| **FP16** | `FP16. Bandeja Matek F405-Wing V2 (PLA).stl` | PLA | 1 | `76.4 × 64.2 × 31.7` | 25% *(3 walls)* | **Shifted `+4 mm` forward with front stops against `FP20` + 2 rear locking tongues & vertical stops against `FP17` (`~9.2–10.4 g`, `0` supports):** locked in all 3 axes, `26.8 mm` center cable channel & reinforced front clips |
| **FP17** | `FP17. Bandeja bateria (PLA).stl` | PLA | 1 | `70.2 × 121.0 × 9.0` | 25% | 100% flat on bed (`0` bridges, `0` supports). Spans bay rails (`Y = 205.1`, `5.1 mm` clear underneath for Velcro/wires) and **butts directly against `FP16` (`Z = 601.0`)** |
| **FP18** | `FP18. Soporte GPS GEP-M10-DQ (TPU).stl` | **TPU** | 1 | `31.6 × 30.1 × 10.7` | 20% | Mounting ears flat on `Z = 0`, 4× M2 holes |
| **FP19** | `FP19. Camisa machihembrada F01-F02 (PLA).stl` | PLA | 1 | `209.1 × 49.5 × 11.0` | 100% *(3 walls)* | **360° U-sleeve (`4.7 g` PLA, `0` supports):** `5.5 mm` overlap in `F01` + `5.5 mm` in `F02` (`1.0 mm` solid wall, `0.15 mm` glue clearance) |
| **FP20** | `FP20. Anillo union morro F03 (PLA).stl` | **PETG** *(or PLA)* | 1 | `143.8 × 72.9 × 7.5` | 10–30% *(3 walls)* | **Outer mating collar on `F03` (`9.9 g` measured in PETG, `0` supports):** `2.5 mm` flange + `5 mm` outer collar embracing `F03`, **4× M3 through-holes** & **integrated `FP07` latch slot** |
| **FP21** | `FP21. Anillo union morro F04 (PLA).stl` | **PETG** *(or PLA)* | 1 | `136.5 × 72.4 × 16.0` | 10–30% *(3 walls)* | **Outer mating collar on `F04` (`17.1 g` measured in PETG at 10%, `0` supports):** `6.0 mm` flush flange + `5 mm` outer collar, **4× anti-pullout M3 insert pockets**, blind `FP07` pocket & **integrated M2 lug for `FP11`** (replaces `FP12`) |

*(Note: `FP03` was removed in v3 by integrating the canopy step into `F01`; legacy `FP04`, `FP08`, `FP09`, and `FP12` were replaced and integrated into rings `FP20` and `FP21`.)*

---

## 4. Wings, Elevons & Winglets — LW-PLA Airframe (`STL_DEFINITIVO_v3/02. ALAS, ELEVONES Y WINGLETS/02A. Estructura Alas y Superficies (LW-PLA costillado)/`)

| ID | STL Filename | Qty | Bed Dimensions (mm) | Est. Pair Weight (g) | Printing Notes |
|---|---|---:|---|---:|---|
| **A01** | `A01. Ala tramo raiz izq y der (2x LW-PLA costillado) - IZQ / DER.stl` | 2 | `339.5 × 31.1 × 243.7` | ~140 | **Rotate diagonally (~45°)** on 250×250 mm beds (`243.7 mm` tall). `Bottom = 0`. **`±45°` geodesic ribs at `20 mm` pitch** wrapping continuously around both the `Ø8` spar and oval servo conduit (`0` floating cuts); `C02` pin cone tied to diagonal rib; `1.15 mm` TE |
| **A02** | `A02. Ala tramo punta izq y der (2x LW-PLA costillado) - IZQ / DER.stl` | 2 | `251.8 × 24.4 × 255.3` | ~72 | Rotate slightly diagonally (`255.3 mm` tall; fits 256–260 mm beds). `Bottom = 0`, 8 mm Brim. **`±45°` ribs at `20 mm` pitch from Layer 1 to the top edge of the `3.60 mm` hollow male tenon** for `A06` |
| **A04** | `A04. Elevon mitad A interior izq y der (2x LW-PLA costillado) - IZQ / DER.stl` | 2 | `83.0 × 7.0 × 119.2` | ~6.1 | **Print with `Bottom shell layers = 0`** + 8 mm Brim (`6.6 mm` open female base for `A05` tenon). `±45°` ribs at `20 mm` pitch, `Ø2.55 mm` `C02` bores, 45° pocket for `AP04`, `1.15 mm` TE |
| **A05** | `A05. Elevon mitad B exterior izq y der (2x LW-PLA costillado) - IZQ / DER.stl` | 2 | `77.5 × 6.0 × 131.4` | ~5.6 | Flat on outer tip (`Bottom = 2` `Concentric` + 8 mm Brim). **`5.8 mm` closed hollow male tenon** on top with internal rib, `20 mm` pitch ribs, `Ø2.55 mm` `C02` bores, `1.15 mm` TE |
| **A06** | `A06. Winglet mitad raiz izq y der (2x LW-PLA costillado) - IZQ / DER.stl` | 2 | `151.1 × 27.6 × 37.0` | ~10 | **Print with `Bottom shell layers = 0`** + 6 mm Brim (`3.85 mm` open female base for `A02`). **15 ribs** (`13` counter-phase zigzag welded at `0.60 mm`, `0.58 mm` midplane weld, 40° V-convergence & direct weld to the 45° top face + 2 rear Layer-1 ribs), flat 45° top cut **with no carbon pins** |
| **A07** | `A07. Winglet mitad punta izq y der (2x LW-PLA costillado) - IZQ / DER.stl` | 2 | `135.5 × 42.4 × 68.1` | ~15 | 100% flat base on the 45° cut (`Bottom = 0` or `2–3` `Concentric`), **11 full-height zigzag ribs from Layer 1 to tip** (`0.60 mm` welded nodes, `LIG = 0.75 mm` on smooth outer skin), **no carbon pins**. Use 6 mm Brim |

---

## 5. Wings — PLA Auxiliary Parts (`STL_DEFINITIVO_v3/02. ALAS, ELEVONES Y WINGLETS/02B. Piezas Auxiliares Alas (PLA)/`)

| ID | STL Filename | Qty | Bed Dimensions (mm) | Infill | Notes |
|---|---|---:|---|---:|---|
| **AP01** | `AP01. Placas raiz ala izq y der (2x PLA) - IZQ / DER.stl` | 2 | `258.7 × 31.1 × 12.0` | 30% | Place diagonally on 250 mm beds. Holds 2× M3 nuts each |
| **AP02** | `AP02. Clips centrales elevon izq y der (2x PLA) - IZQ / DER.stl` | 2 | `10.1 × 7.8 × 4.8` | 100% | Center hinge reinforcement clip |
| **AP04** | `AP04. Patillas elevon izq y der (2x PLA) - IZQ / DER.stl` | 2 | `9.4 × 22.3 × 16.1` | **100% *(5 walls)*** | **Reinforced (`~0.95 g` PLA, `0.16 mm`, `0` supports):** 45° trapezoidal base matching `A04` pocket (`2.40 mm` thick + 45° root gussets with curved fillets), **`2.00 mm` fin**, `Ø7.0 mm` tip (`2.70 mm` wall around `Ø1.60 mm` hole). Flat on `Z = 0` |
| **AP05** | `AP05. Tapa servo ala izq y der (2x PLA) - IZQ / DER.stl` | 2 | `65.5 × 61.0 × 12.2` | **100% *(5–6 walls)*** | **`0.16 mm` layer height & 100% solid (`5–6` walls, `~5.7 g`)** for maximum screw strength. Oversized `8.15 × 8.0 mm` posts (`23.7 mm` spacing), buttresses up to `Y = 220.5`, `Ø1.86 mm` M2 teardrop holes, `0` supports |
| **AP06** | `AP06. Cuña refuerzo bisagra A01 izq y der (2x PLA) - IZQ / DER.stl` | 2 | `27.2 × 5.7 × 10.0` | 25–100% | Flat on outer face (`Z = 0`), `0` supports. Reinforces inner `C02` hinge inside `A01` rear pocket |
| **AP07** | `AP07. Cuña refuerzo bisagra A06 izq y der (2x PLA) - IZQ / DER.stl` | 2 | `15.3 × 4.5 × 8.0` | 25–100% | Flat on outer face (`Z = 0`), `0` supports. Reinforces outer `C02` hinge inside `A06` open rear pocket |

*(Note: legacy `AP03` tabs were removed in final v3 when switching `A02` ↔ `A06` to a direct interlocking lap joint.)*

---

## 6. Recommended Printing Order

1. **Batch 1 — Fuselage LW-PLA**: `F01`, `F02`, `F03`, `F04`, `F05`.
2. **Batch 2 — Fuselage Auxiliaries (PETG / PLA / TPU)**: `FP01` (PETG), `FP20`/`FP21` (PETG or PLA), `FP18` (TPU), and remaining `FP02, FP05..FP07, FP10..FP17, FP19` (PLA — small parts can be grouped on a single bed).
3. **Batch 3 — Wings LW-PLA**: `A01` (IZQ/DER), `A02` (IZQ/DER), `A04` (IZQ/DER, **`Bottom = 0`**), `A05` (IZQ/DER), `A06` (IZQ/DER, **`Bottom = 0`**), `A07` (IZQ/DER).
4. **Batch 4 — Wing Auxiliaries (PLA)**: `AP01`, `AP02`, `AP04`, `AP05`, `AP06`, `AP07` (IZQ/DER).

> **Pre-configured slicer project**: you can also open [Blue Bullet slicer project.3mf](../../Blue%20Bullet%20slicer%20project.3mf) directly in Anycubic Slicer Next.
