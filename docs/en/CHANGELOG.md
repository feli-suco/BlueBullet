🌐 **Language / Idioma:** [Español](../../CAMBIOS.md) | **English**

# Blue Bullet — Design Changelog

Tracks all CAD/CAM engineering updates affecting the final print-ready files in `STL_DEFINITIVO_v3/`. For the complete legacy November 2026 development log, see [CAMBIOS.md](../../CAMBIOS.md).

---

## 2026-12-18: Tightened Internal LW-PLA Welds (`F01`–`F04`, `A06`–`A07`), Interlocking `FP16`↔`FP17`, Flush `FP21` (`0` Hole `F04`), Snug `FP10` & Clean Renders

- **Detachable nose & `F04` (`FP21` + `F04` + `FP10`):**
  - Replaced protruding M3 turrets on `FP21` with a **`6.0 mm` flush rear flange** (`0.00 mm` protrusion into `F04`), integrated the **M2 threaded lug for `FP11`** directly into `FP21` (eliminating legacy `FP12`), and removed all turret cutouts/ramps from `F04` (full Layer-1 monocoque with zero holes; real measured weights: **`F04 = 21.3 g`** LW-PLA, **`FP21 = 17.1 g`** PETG at 10% / 3 walls).
  - Widened **`FP10`** sled to **`52.20 mm`** (`0.08 mm/side` snug press-fit inside `FP21`'s `52.36 mm` slot, `0.000000 cm³` collision).
- **Interlocking electronics trays (`FP16` + `FP17`):**
  - Shifted `FP16` Matek standoffs **`+4.0 mm` forward** (`Z = 614.25 / 644.75`), added **2 front positive stop tabs** against `FP20` (clear of M3 bolt heads), and added **2 full-width (`10 mm`) rear locking tongues + unified vertical stops** sliding `5.5 mm` underneath `FP17` (`0.000000 cm³` static and `5°/10°/15°` tilt clearance).
  - Extended **`FP17`** **`+3.0 mm` forward** (`Z = 480.0 → 601.0 mm`) to butt directly against `FP16`'s rear stops and clamp its rear tongues.
- **Tightened real-world LW-PLA internal welds (`F01`, `F02`, `F03`, `F04`, `A06`, `A07`):**
  - Tightened internal rib-to-rib, zigzag node, and midplane ligaments to **`0.58–0.60 mm` solid** (`0.70 mm` horizontal / `0.566 mm` normal on `F02` angled cheeks) across `F01`, `F02`, `F03`, `F04`, `A06`, and `A07`, ensuring rock-solid bead overlap from `0.42` to `0.50 mm`.
  - Tightened **`F02`** front male-neck flare ramp from `1.20 → 0.40 mm` (3× finer exterior `F02–F03` seam).
  - Closed the `0.36 mm` top 45°-face air gap in **`A06`** (`stop_t_lim: 0.85 → 0.54 mm`) and tightened **`A07`** smooth outer-skin ligament (`LIG_OUT_7: 0.82 → 0.75 mm`). Audited across 16 OrcaSlicer configs (`0` travels, `0` drops).
- **Fusion 360 document cleanup & documentation:**
  - Cleaned master CAD into `Blue Bullet v3 limpio` (1-op timeline, 29k faces, ~27 s cloud save), renewed all assembly renders with 5 new explanatory views, corrected real CG distance from the `F01–F02` outer seam (`32.5–38.5 mm` ahead of `Z = 461.5 mm`), and added complete English documentation (`README.en.md` + `docs/en/`).

---

## 2026-12-17: Reinforced Pinless Winglets `A06` & `A07` (`IZQ` & `DER`)

- **Script:** [receta/reforzar_winglets_a06_a07_v3.py](../../receta/reforzar_winglets_a06_a07_v3.py).
- Removed both `Ø2.50 mm` alignment pin wells (`Z = 252, 290 mm`) from `A06` and `A07` while keeping the `C02` elevon hinge intact.
- Replaced straight ribs with counter-phase triangulated zigzag lattices (**15 ribs** in `A06` with `3.85 mm` open female base, 40° V-convergence, and continuous upper handover; **11 full-height zigzag ribs** from Layer 1 to tip in `A07`), `0.005 mm` high-res B-Rep mesh, `0.000000 cm³` collisions.

---

## 2026-12-16: `±45°` Geodesic Wing Reinforcement (`A01` & `A02`, `40 → 20 mm` Pitch) & `F01` Cross-Zigzag Tail Truss

- **Wings (`A01` & `A02`):** doubled geodesic rib density (`40 → 20 mm` pitch, `~4×` bending/torsional stiffness, `+41.2 g` total across all 4 panels). Wrapped both `+45°` and `-45°` families concentrically around both the `Ø8` spar and `10 × 5 mm` servo conduit on `A01` (`0` floating cuts), reinforced `A02` Layer-1 funnel wall to `0.95 mm`, and extended `A02` ribs all the way to the top of the `3.60 mm` male tenon (`L1277`). Verified `0` travels / `0` drops across `0.42–0.50 mm`.
- **Tail ring (`F01`):** replaced straight ribs with **`8+8` front & `8+8` rear triangulated zigzag ribs** completely closing the servo cable zone + 2 extra lower tunnel shoulder ribs (`X = XC ± 13 mm`). Verified `0.000000 cm³` collisions (8 checks) and `0` travels across 635 layers.

---

## 2026-12-15: New Outer-Collar Detachable Nose System (`FP20` + `FP21`, 4× Axial M3, Zero Trimming) & Layer-1 `F03`/`F04`

- **Script:** [receta/reconstruir_union_morro_pla_v3.py](../../receta/reconstruir_union_morro_pla_v3.py).
- Replaced legacy `FP04`, `FP08`, and `FP09` with two rigid outer-collar mating rings (`FP20` on `F03` with integrated `FP07` latch slot; `FP21` on `F04` with 4× anti-pullout M3 brass inserts) embracing `5 mm` male necks on `F03` and `F04` — allowing full-density ribs straight from Layer 1 with zero knife trimming.

---

## 2026-12-06: Elevon `A04`/`A05` True `Ø2.55 mm` Bores & Winglet `A06`/`A07` Leading-Edge / Seam Fixes

- Plugged legacy oversized `Ø3.15 mm` bores in the master elevon solids before drilling true `Ø2.55 mm` `C02` bores (`+62%` nose wall thickness on `A05` tip), smoothed upper slit ramps to `≤ 36°`, and verified 25/25 OrcaSlicer configs clean.
- Added 3D `0.92 mm` leading-edge shielding on `A06` and eliminated exposed spiral seams on `A07`.

---

## 2026-12-03 – 2026-12-05: Auxiliaries Polish (`FP10` DJI O4 Pro, `FP16`, `AP04`, `AP05`, `FP19`, `FP02`/`AP01`, `FP01`, `F05`)

- **`FP10` (`actualizar_fp10_trineo.py`):** extended base to butt against `FP13` and shifted camera ears `+1.5 mm` forward for **DJI O4 Air Unit Pro** (`0%` vignetting even in raw `155° Ultra-Wide`).
- **`FP16` (`actualizar_fp16_matek.py`):** lightened `-44%`, widened flexing bridge `+81%`, added ergonomic 45° finger pull tabs.
- **`AP04` & `AP05`:** redesigned 45° beveled control horn (`2.00 mm` fin, `Ø7.0 mm` tip) and oversized solid `MG90S` servo cover posts (`Ø1.86 mm` teardrop M2 holes).
- **`FP19` (`crear_fp19_camisa.py`):** introduced 360° PLA U-sleeve (`1.0 mm` wall, `4.7 g`) for the `F01 ↔ F02` joint preserving continuous closed `Ø8` spar and servo cable tunnels inside `F01`; thickened `FP05` rear canopy tab to `3.25 mm` (`0.25 mm` snug fit).
- **`FP01` (`bancada_motor.py`):** lightened PETG motor mount `-39%` (`11.4 g`, 6× 45° windows, 45° wire cutout, `0` supports).
- **`F05` (`costillar_f05_tapa.py`):** redesigned canopy ribs (`13` vertical roof + `6` horizontal skirt, `0.04 mm` narrow slits, `0.74 mm` ligament, `0` drops up to `0.50 mm`).

---

## 2026-11-11 – 2026-12-01: Blue Bullet v3 Full Spiral-Vase Architecture

- Complete ground-up v3 redesign of the fuselage (`F01`–`F05`, `FP01`–`FP18`), wings (`A01`–`A02`, `AP01`, `AP05`, `AP06`), elevons (`A04`–`A05`, `AP02`, `AP04`), and winglets (`A06`–`A07`, `AP07`) for pure single-wall spiral vase printing (0% infill, zero modifiers, zero magnets, zero Ø6 anti-rotation rod, `1.15 mm` thickened trailing edges, and verified 3D clearances).
- Full day-by-day development log from October–November 2026 is preserved in [CAMBIOS.md](../../CAMBIOS.md).
