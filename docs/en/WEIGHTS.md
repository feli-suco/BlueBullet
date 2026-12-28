🌐 **Language / Idioma:** [Español](../pesos.md) | **English**

# Blue Bullet v3 — Weight Table

Last updated: **2026-12-28** (Reinforced final v3 release, updated with real scale-measured weights of the completed aircraft: **`917 g` dry without battery / `1,100 g` AUW with 4S 1500 mAh LiPo**).

> **How to read the weight estimates:**
> - **LW-PLA (`0.45 mm` spiral vase, `55%` flow)**: real physical scale weight for eSUN ePLA-LW (`1.60 g/m` nominal toolpath length, matching `1.15 g/cm³` density × `0.55` flow in Anycubic Slicer Next / OrcaSlicer).
> - **PLA / PETG / TPU**: computed in OrcaSlicer from the final STLs (`1.24 g/cm³` PLA, `1.23 g/cm³` PETG).
> - Replace estimates with measured scale values as you print each part.

---

## 1. Fuselage — LW-PLA Airframe (`01A`)

| ID | Part | Qty | Filament Length (100%) | Weight (g) | Source |
|---|---|---:|---:|---:|---|
| **F01** | Fuselage Ring 1 – Tail (`8+8` cross zigzag truss, M2 GPS wells & cable duct) | 1 | 26.92 m | **45.2** | **Measured** |
| **F02** | Fuselage Ring 2 – Center | 1 | 22.04 m | **36.8** | **Measured** |
| **F03** | Fuselage Ring 3 – Front (Layer-1 male neck, full-density lattice) | 1 | 36.09 m | **61.6** | **Measured** |
| **F04** | Detachable Nose (Layer-1 360° monocoque, male neck, zero holes) | 1 | 12.52 m | **21.3** | **Measured** |
| **F05** | Upper Bay Canopy | 1 | 11.39 m | 18.2 | OrcaSlicer |
| | **Fuselage LW-PLA Subtotal** | **5** | | **~183 g** | |

---

## 2. Fuselage — Auxiliary Parts (`01B`: PETG, PLA & TPU)

| ID | Part | Mat. | Qty | Total Vol. (cm³) | Weight (g) | Source |
|---|---|---|---:|---:|---:|---|
| **FP01** | Lightened Motor Mount | PETG | 1 | 9.39 | 11.4 | Estimated |
| **FP02** | Fuselage Root Plates (L + R) | PLA | 2 | 24.67 | 22.0 | Estimated |
| **FP05** | Rear Canopy Tab | PLA | 1 | 2.79 | 2.8 | Estimated |
| **FP06** | Canopy Latch Guide Housing | PLA | 1 | 4.92 | 4.5 | Estimated |
| **FP07** | Sliding Latch Bolt (Ø4.5 spring) | PLA | 1 | 1.83 | 2.0 | Estimated |
| **FP10** | Unified DJI O4 Pro FPV Sled | PLA | 1 | 10.66 | 12.5 | Estimated |
| **FP11** | DJI Antenna Cooling Vent | PLA | 1 | 1.73 | 1.8 | Estimated |
| **FP13** | Aerodynamic Front Camera Bezel | PLA | 1 | 2.18 | 2.3 | Estimated |
| **FP14** | 45° DJI Antenna Tubes (L + R) | PLA | 2 | 0.48 | 0.6 | Estimated |
| **FP15** | Front Vent Retaining Clip | PLA | 1 | 0.18 | 0.2 | Estimated |
| **FP16** | Matek F405-Wing V2 Tray (`FP20` stops + clips + dual `FP17` tongues/stops) | PLA | 1 | 8.25 | 9.2 | Estimated |
| **FP17** | Battery Tray (`121 mm`, 4× recessed pockets for `FP22` clips, glue-free) | PLA | 1 | 18.37 | 14.8 | Estimated |
| **FP18** | GEP-M10-DQ GPS Cradle (M2) | TPU | 1 | 1.60 | 2.0 | Estimated |
| **FP19** | `F01–F02` Interlocking U-Sleeve | PLA | 1 | 4.11 | 4.7 | Estimated |
| **FP20** | `F03` Nose Mating Ring (outer collar + 4× M3 + `FP07` slot) | **PETG** | 1 | 9.30 | **9.9** | **Measured** |
| **FP21** | `F04` Nose Mating Ring (`6 mm` flange + collar + 4× M3 + integrated M2 `FP11` lug) | **PETG** | 1 | 20.52 | **17.1** | **Measured** *(10%, 3 walls)* |
| **FP22** | Battery Tray Retaining Clips (press-fit upper rail + `FP17` recessed pockets) | **PETG** | 4 | 3.50 | 4.4 | Estimated *(1.1 g ea.)* |
| **FP23** | External ELRS Antenna Clips (`Ø 2.2 mm`, snap-in C-clip) | **PETG** | 4 | 0.53 | 0.7 | Estimated *(0.17 g ea.)* |
| | **Fuselage Auxiliaries Subtotal** | | **26** | **123.32** | **~121 g** | |

*(Legacy `FP04`, `FP08`, `FP09`, and `FP12` were replaced and integrated into rings `FP20` and `FP21`.)*

---

## 3. Wings, Elevons & Winglets — LW-PLA Airframe (`02A`)

| ID | Part | Qty | Fil. each (100%) | Est. Pair Weight (g) | Source |
|---|---|---:|---:|---:|---|
| **A01** | Wing Root Section (L + R, `±45°` `20 mm` pitch geodesic ribs) | 2 | 43.60 m | **147.2** *(73.6 ea.)* | **Measured** |
| **A02** | Wing Tip Section (L + R, `±45°` `20 mm` pitch ribs to tip) | 2 | 22.49 m | **75.0** *(37.5 ea.)* | **Measured** |
| **A04** | Inner Elevon Half A (L + R) | 2 | 1.91 m | 6.1 | OrcaSlicer |
| **A05** | Outer Elevon Half B (L + R) | 2 | 1.75 m | 5.6 | OrcaSlicer |
| **A06** | Winglet Root Half (L + R, 15 zigzag ribs, no carbon pins) | 2 | 3.13 m | **11.0** *(5.5 ea.)* | **Measured** |
| **A07** | Winglet Tip Half (L + R, 11 zigzag ribs, no carbon pins) | 2 | 4.60 m | **16.0** *(8.0 ea.)* | **Measured** |
| | **Wings LW-PLA Subtotal** | **12** | | **~261 g** | |

---

## 4. Wings — PLA Auxiliary Parts (`02B`)

| ID | Part | Qty | Total Vol. (cm³) | Est. Pair Weight (g) |
|---|---|---:|---:|---:|
| **AP01** | Wing Root Plates (L + R) | 2 | 26.35 | 24.0 |
| **AP02** | Center Elevon Clips (L + R) | 2 | 0.18 | 0.3 |
| **AP04** | Reinforced Elevon Horns (L + R) | 2 | 1.52 | 1.9 |
| **AP05** | Solid Wing Servo Covers (L + R) | 2 | 9.20 | 11.4 |
| **AP06** | `A01` Hinge Reinforcement Wedges (L + R) | 2 | 1.47 | 1.5 |
| **AP07** | `A06` Hinge Reinforcement Wedges (L + R) | 2 | 0.47 | 0.6 |
| | **Wing Auxiliaries Subtotal** | **12** | **39.19** | **~40 g** |

---

## 5. Electronics, Carbon Fiber & Hardware

| Group / Item | Weight (g) | Source |
|---|---:|---|
| **4S 1500 mAh LiPo Battery** (`77 × 40.5 × 34.5 mm`) | 183.0 | Measured |
| **BLHeli 50 A ESC** | 40.0 | Measured |
| **Axisflying 2207.5 1860 KV Motor + 6×4 Prop + Locknut** | 46.0 | Spec / est. |
| **2× MG90S Servos** | 24.0 | Spec |
| **Matek F405-Wing V2** | 25.0 | Spec |
| **GEP-M10-DQ GPS** (excluding TPU cradle) | 8.0 | Spec |
| **ELRS GemX C3 Receiver + 2× Dual-Band T Antennas** | 11.7 | Spec |
| **DJI O4 Air Unit Pro + Camera + 2× Antennas** | 36.2 | Spec |
| **Internal Wiring** | 25.0 | Estimated |
| **Carbon Fiber (`C01` Ø8 + `C02` 6× Ø2.3×15)** | 34.0 | Estimated |
| **M2/M3 Hardware, 6× M3 Inserts, Spring, Pushrods, Velcro & CA** | 28.5 | Estimated |
| **Electronics + Hardware Subtotal** | **~461 g** | |

---

## 6. Total All-Up Weight (Real Measured AUW)

| Block | Weight (g) | Source |
|---|---:|---|
| Printed LW-PLA Airframe (`01A` + `02A`) | ~444 | Mostly measured |
| Printed PLA / PETG / TPU Auxiliaries (`01B` + `02B`, incl. `FP22` & `FP23`) | ~161 | Partially measured |
| Electronics, propulsion, carbon, hardware, CA & paint (no battery) | ~312 | Measured delta |
| **Complete Finished Aircraft (no battery)** | **917 g** | **Scale-measured** |
| 4S 1500 mAh LiPo Battery | **183 g** | **Scale-measured** |
| **All-Up Weight (AUW)** | **1,100 g** | **Real measured** |

- **Total weight delta from all structural reinforcements** (`F01`, `F03`, `F04`, `FP20/FP21`, `A01`, `A02`, `A06`, `A07`): **`~+105 g`** over initial v3.
- **Actual wing loading** (on `22 dm²`): **`50.0 g/dm²`** (`16.4 oz/ft²`), right in the sweet spot for a fast 4S 2207.5 FPV flying wing (`~1.1:1` thrust-to-weight ratio).
- **Approximate airspeeds**: stall `~38–42 km/h`, cruise `~70–85 km/h`.
