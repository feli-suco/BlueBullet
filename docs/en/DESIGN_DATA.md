🌐 **Language / Idioma:** [Español](../datos_de_diseno.md) | **English**

# Blue Bullet v3 — Design Data & Center of Gravity

Last updated: **2026-12-18** (Reinforced final v3 release). All dimensions are in **millimeters** unless stated otherwise.

---

## 1. Coordinate System (Fusion 360)

- **`Z` axis**: longitudinal, positive forward toward the nose (`Z = 332` tail → `Z = 744.8` nose).
- **`Y` axis**: vertical, positive upward (electronics bay floor at `Y = 200.0`).
- **`X` axis**: spanwise; symmetry centerplane at **`X = 38.38 mm`**.
- **`IZQ` / `DER` STL naming convention (aeronautical standard)**: looking **from behind in the direction of flight** (toward `+Z`, with `+Y` up), **`IZQ`** (port / left) corresponds to **`X > 38.38 mm`** and **`DER`** (starboard / right) corresponds to **`X < 38.38 mm`**. All mirrored parts come pre-oriented ready to print.

---

## 2. Overall Dimensions & Aerodynamics

| Parameter | Value |
|---|---|
| **Fuselage length** | `412.8 mm` (`Z = 332.0 → 744.8 mm`, excluding prop) |
| **Fuselage width between wing roots** | `215.2 mm` (`X = −69.25 → +146.00 mm`) |
| **Wingspan** | `1,078 mm` tip-to-tip · **`1,205 mm`** with winglets |
| **Airfoil** | `MH60` (12%, self-trimming reflex; trailing edge thickened to **`1.15 mm`** on `A01`, `A04`, `A05`, and `A06`) |
| **Root chord** | `257.9 mm` (trailing edge `Z = 363.7` → leading edge `Z = 621.6`) |
| **Projected wing area** | `~22 dm²` (wings `17.1 dm²` + center fuselage `~5 dm²`; winglets extra `78 cm²` each) |
| **Aspect ratio** | `~5.3` |
| **Mean Aerodynamic Chord (MAC)** | `209.6 mm` (leading edge at `Z = 538.0`) |
| **Neutral Point (NP)** | **`Z = 485.6 mm`** |
| **Target Static Margin** | **4% – 7% MAC** → **Target CG: `Z = 494.0 – 500.3 mm`** (`32.5 – 38.8 mm` ahead of the outer `F01–F02` seam at `Z = 461.5`) |

---

## 3. Longitudinal Layout by Zone (Tail to Nose)

| Zone / Component | `Z` (mm) | `Y` (mm) | v3 Design Details |
|---|---|---|---|
| **Motor & prop (*pusher*)** | `309 – 341` | Center `216.4` | 2207.5 motor bolted to `FP01` (`Z = 332.0`), `6×4` prop ~12 mm behind tail |
| **Motor mount (`FP01`, PETG)** | `332.0 – 362.0` | `200.3 – 234.6` | Lightened (`9.39 cm³`, `11.4 g` PETG, `0` supports): `3.5 mm` motor face with 2 cooling slots, `1.8 mm` walls with 6× 45° windows, 45° cable cutout (`Z_bed = 12.5 mm`), flush aerodynamic flange and 2× `M3 × Ø5 × L4 mm` brass inserts at `Z = 356` top/bottom |
| **Ring 1 – Tail (`F01`, LW-PLA)** | `334.6 – 461.5` | `190.9 – 247.5` | Flat flush front face at `Z = 461.5` with **`5.5 mm` female socket for `FP19`**, **continuous closed `Ø8` spar (`Z = 425`) & servo cable (`Z = 406.6`) tunnels**, **reinforced `8+8` front & `8+8` rear zigzag truss** (closing the servo cable zone) + 5 ribs over `FP05` pocket, `Ø32` motor tunnel (`Y = 217.6`), `~43.1 g` |
| **Interlocking sleeve `F01–F02` (`FP19`, PLA)** | `456.0 – 467.0` | `190.8 – 240.3` | Continuous U-sleeve (`1.00 mm` solid wall, `4.7 g` PLA, `0` supports): `5.5 mm` overlap in `F01` + `5.5 mm` in `F02` with `0.15 mm` perimeter glue clearance (`0.000000 cm³` collision) |
| **GPS (`FP18` TPU + `GEP-M10-DQ`)** | `415 – 445` | `240.0 – 254.8` | 4 diamond M2 wells in `F01` (`X = 25.38 / 51.38`, `Z = 418.02 / 442.29`) + 2 internal ribs + cable pass-through (`Z = 406.0`) |
| **Carbon spar (`C01`)** | **`Z = 425.0`** | **`Y = 217.89`** | Continuous `Ø8 mm` tube wing-to-wing (`X = −369.6 → +446.4 mm`) |
| **Ring 2 – Center (`F02`, LW-PLA)** | `461.5 – 560.5` | `185.3 – 251.0` | Flat bay floor `Y = 200`, continuous `±35°` zigzag truss welded node-to-node & to bay walls (`5` belly + `5+5` cheeks), **`6 mm` rear female socket for `FP19`** + **360° front male neck** (`0.60 mm` step into `F03`, `0.40 mm` micro-seam ramp), `63 mm` floor width (`X = 6.9..69.9`), `71 mm` inner walls (`X = 2.9..73.9`), `64 mm` canopy opening |
| **Rear canopy tab (`FP05`)** | `452.5 – 474.0` | `234.5 – 245.5` | Snug **`0.25 mm` fit** under `F01` pocket roof (`Y = 238.0`, `3.25 mm` thick + 45° chamfer) |
| **Battery tray (`FP17`, PLA/PETG)** | `480.0 – 601.0` | `205.1 – 214.1` | Rail-to-rail span (`70.2 × 121.0 mm`), `5.1 mm` clear underneath for Velcro/wires, 5 weight-relief windows, integrated ESC channel, **direct front butt-stop against `FP16` (`Z = 601.0`)** |
| **4S 1500 mAh LiPo battery** | `~518 – 595` *(40 mm slide)* | `207.6 – 242.1` | `77 × 40.5 × 34.5 mm` (~183 g, `5–9 mm` clearance under canopy `F05`). Slides along `FP17` for CG tuning |
| **50 A ESC (upright, left side)** | `~500 – 573` | `207.6 – 235.6` | Integrated rail on `FP17` (`X = 58.1..70.1`, clear of upper lip `X = 70.4` & canopy `F05`) |
| **Ring 3 – Front (`F03`, LW-PLA)** | `555.0 – 660.0` | `182.6 – 252.7` | **Outer male neck (`Z = 655..660`, `inset = 1.65 mm`) for collar `FP20` (zero trimming)**, full-density belly/cheek/ladder lattice from **Layer 1**, lateral clip pockets for `FP16` (`Y = 211.8..220.4`, `Z = 636.5..654.8`) |
| **Matek tray (`FP16`, PLA/PETG)** | `595.5 – 659.7` | `200.2 – 231.8` | 4× M2 standoffs shifted `+4 mm` forward (`30.5 × 30.5 mm`, `Z = 614.25 / 644.75`), **2 front stops against `FP20` (`Z = 659.65`, clear of M3 bolts)** + **2 rear tongues (`5.5 mm` under `FP17`) & vertical stops against `FP17` (`Z = 601.25`)** + elastic clips into `F03` (`0.000000 cm³` collision) |
| **Canopy (`F05`) + latch (`FP06`/`FP07`)** | `461.8 – 659.6` | `234.4 – 259.6` | 13 vertical roof ribs (`72–90°`) + 6 horizontal skirt ribs (`90°` with 45° run-out), `0.04 mm` narrow slits & `0.74 mm` ligament (`maxOv = 0.38 mm`); sliding bolt with `Ø4.5 × 20 mm` spring (`0.4 mm` wire) engaging **`FP20`** |
| **Nose ring `F03` (`FP20`, PETG/PLA)** | `655.0 – 662.5` | `182.7 – 255.5` | `2.5 mm` flange + `5 mm` outer collar (`1.5 mm` wall) embracing `F03` flush, 4× axial M3 through-holes & integrated `FP07` latch slot (replaces `FP04` and `FP08`) |
| **Nose ring `F04` (`FP21`, PETG/PLA)** | `662.5 – 678.5` | `182.9 – 255.3` | `6.0 mm` flush flange (`0 mm` protrusion into `F04`) + `5 mm` outer collar + 4× anti-pullout M3 insert pockets + blind `FP07` pocket (`Z = 665.4`) + **integrated M2 lug (`X = 38.38, Z = 674.50`) for `FP11`** (replaces `FP09` and `FP12`) |
| **Detachable nose (`F04`) + FPV (`FP10`–`FP15`)** | `668.5 – 744.8` | `183.2 – 261.0` | 100% closed 360° monocoque lattice from Layer 1 (zero holes, flanks welded at `0.58 mm`, L-bulkheads around DJI O4 Pro & front spine), `5 mm` male neck for `FP21`, sled `FP10`, camera bezel `FP13`, and vent `FP11`/`FP14`/`FP15` |

---

## 4. Wings, Servos & Control Surfaces

- **Wing split**: root section **`A01`** (`X = −69.25 → −315.4 mm`) + tip section **`A02`** (`X = −315.4 → −561.6 mm`), both reinforced with **`±45°` geodesic ribs at `20 mm` pitch** (wrapping continuously around both the `Ø8` spar and oval servo conduit in `A01`, and running from Layer 1 right to the top of the `3.60 mm` male tenon in `A02`), with root plate **`AP01`** (2× M3 nuts at `Z = 440` and `Z = 600`) bolted to **`FP02`**.
- **`MG90S` servo & cover `AP05` (PLA)**: housed in `A02` with output shaft at `X = −360.3 mm, Z = 350.3 mm`, fastened with 4× M2 screws directly into the 4 diamond wells of `A02`.
- **Elevons (`A04` + `A05`), horn `AP04` & hinge wedges `AP06`/`AP07` (PLA)**:
  - Articulated with 3× **`C02` carbon hinge pins (`Ø2.3 × 15 mm`)** per side in enlarged **`Ø2.55 mm`** bores (smooth hand-fit with CA in `0.45 mm` LW-PLA) + center clip **`AP02`**.
  - `A04` ↔ `A05` joint via **`5.80 mm` closed hollow aerodynamic male tenon** on `A05` (`inset = 0.68 mm`, `~4.3 × 20 mm` box section with internal rib) entering the **`6.60 mm` open female socket** at the base of `A04` (`Bottom = 0`), plus dense **`±45°` ribs at `20 mm` pitch** (`LIG = 0.70 mm`) in both halves.
  - On **`A01`**, the inner hinge pin cone ties directly into the skin-to-skin diagonal rib (`X = −307.09 mm`) and is backed by PLA wedge **`AP06`** (`10 mm` deep, flush at `X = −315.40 mm`). On **`A06`**, the outer hinge is backed by PLA wedge **`AP07`** (`8 mm` deep, flush at `X = −561.60 mm`).
  - Control horn **`AP04`** glued into the 45° pocket on `A04` (`X = −360.30 mm`), single `Ø1.60 mm` hole at `Y = 205.0, Z = 303.6 mm` (`14.8 mm` moment arm, 1:1 ratio, horizontal pushrod **`L = 46.4 mm`**).
- **Winglets (`A06` + `A07`)**: **100% interlocking horizontal lap joint** `A02` ↔ `A06` (`3.60 mm` hollow male tenon with `inset = 0.65 mm` on `A02`, `3.85 mm` open female base on `A06` printed with `Bottom = 0`, no `AP03`); **`A06`** reinforced with **`15` ribs** (`13` counter-phase zigzag with `0.60 mm` solid node welds, `0.58 mm` midplane weld, ~40° V-convergence, continuous upper handover, and direct weld to the 45° gluing face at `stop_t = 0.54 mm` + 2 rear Layer-1 ribs); flat 45° butt joint `A06` ↔ `A07` (`t = 0.00 mm`, **no carbon pins**); **`A07`** reinforced with **`11` full-height zigzag ribs from Layer 1 to tip** (`0.60 mm` solid node welds, `LIG = 0.75 mm` on smooth outer aerodynamic face).

---

## 5. Center of Gravity (CG) Sensitivity

With **NP at `Z = 485.6 mm`** and **MAC = `209.6 mm`**:
- **Recommended static margin**: **4% (`Z = 494.0 mm`) to 7% (`Z = 500.3 mm`)**.
- **Tuning with the 4S battery (183 g)** on tray `FP17` (`40 mm` slide travel):
  - Every **`10 mm`** you move the battery forward/aft shifts the CG by **`~1.8 mm` (~`0.9%` static margin)**.
- **Test flights without the DJI FPV system** (~`36 g` lighter at nose `Z ≈ 705`): add ~`25–30 g` of temporary nose ballast to maintain `5–6%` static margin.
