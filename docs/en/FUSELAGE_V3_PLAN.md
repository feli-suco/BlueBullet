🌐 **Language / Idioma:** [Español](../fuselaje_v3_plan.md) | **English**

# Final Architecture — Blue Bullet v3 Fuselage

Last updated: **2026-12-18** (Final reinforced v3 release validated in OrcaSlicer *Arachne* and *Classic*).

---

## 1. v3 Design Philosophy

Compared to the legacy v1 fuselage (left/right halves `A/A'`, `B/B'` with neodymium magnets and `R100/S3/S4` slicer modifiers), the **v3 fuselage** is engineered from scratch for **true continuous spiral vase mode printing (0% infill, 1 wall, 0 supports, 0 modifiers)**:

- **Transverse split into 3 closed rings + detachable nose + upper canopy:** each ring prints upright along the `Z` axis so every single layer forms one continuous closed loop (`wires == 1`).
- **Self-centering lap joints & outer collars:** `5.5 mm` interlocking sleeves (`FP19` for `F01–F02`), 360° male/female lap joint (`F02–F03` with `0.40 mm` micro-seam), and structural outer-collar rings (`FP20` + `FP21` for `F03–F04`).
- **Zero magnets:** replaced with positive mechanical latches (spring-loaded canopy bolt `FP07` engaging `FP20`, and 4× axial `M3 × 8–10 mm` bolts clamping the detachable nose `FP20 ↔ FP21`).
- **Zero Ø6 anti-rotation rod:** detachable wing alignment is handled by the `C01` main spar (`Ø8 mm` at `Z = 425`) combined with `FP02`/`AP01` root plates and 2× M3 bolts per wing (`Z = 440` and `600`).

---

## 2. Fuselage v3 Component Breakdown

### LW-PLA Airframe (`01A`)
1. **`F01. Fuselaje Anillo 1 - Cola` (`Z = 334.6 → 461.5`)**:
   - Printed nose-down (flat front face on bed) so tail taper and trailing edges are 100% self-supporting.
   - Integrated canopy flush step (eliminating legacy `FP03`), `5.5 mm` female socket for `FP19`, central `Ø32` motor tunnel, continuous closed `Ø8` spar (`Z = 425`) and servo cable (`Z = 406.6`) tunnels, **reinforced `8+8` front & `8+8` rear zigzag truss** (welded at `0.60 mm` solid / `0.58 mm` midplane) closing the servo cable zone, motor mount cradle walls (`X = XC ± 21`), **4× diamond M2 GPS wells + 2 internal ribs (`X = XC ± 13`) + `0.85 mm` cable membrane**.
2. **`F02. Fuselaje Anillo 2 - Centro` (`Z = 461.5 → 560.5`)**:
   - Open electronics bay (`Y = 200`, `63 mm` flat floor, `71 mm` wall-to-wall), `6 mm` rear female socket for `FP19`, 360° front male neck into `F03` (`0.40 mm` flare ramp), canopy ledge, and node-welded `±35°` zigzag lattice on belly and cheeks.
3. **`F03. Fuselaje Anillo 3 - Delantero` (`Z = 555.0 → 660.0`)**:
   - Bay continuation, **`5 mm` outer male neck (`Z = 655..660`) for collar `FP20`** allowing full-density lattice printing (belly, cheeks, and bay ladder beams) straight from **Layer 1 with zero knife trimming**, plus lateral pockets (`Y = 211.8..220.4`, `Z = 636.5..654.8`) for the elastic clips of Matek tray `FP16`.
4. **`F04. Morro desmontable` (`Z = 668.5 → 739.5`)**:
   - **`5 mm` outer male neck (`Z = 668.5..673.5`) for collar `FP21`** + **100% closed 360° monocoque lattice from Layer 1 with zero holes** tightly surrounding the DJI O4 Pro sled (`FP10`) and upper vent opening (`FP11`).
5. **`F05. Tapa bahía superior` (`Z = 461.8 → 659.6`)**:
   - 100% flat base on bed, 13 vertical roof ribs + 6 horizontal skirt ribs (`0.04 mm` narrow slits, `0.74 mm` ligament), and top cutout guide for latch button `FP07`.

### Auxiliary Parts (`01B` — PETG, PLA & TPU)
- **Propulsion:** **`FP01`** Lightened motor mount (PETG, flat rear face at `Z = 332`, 2× `M3 × Ø5 × L4 mm` brass heat-set inserts at `Z = 356`).
- **Wing root interface:** **`FP02`** Fuselage root plates (2× PLA, windowed for `AP01` nut pockets).
- **`F01–F02` joint:** **`FP19`** 360° interlocking U-sleeve in PLA (`5.5 mm` in `F01` + `5.5 mm` in `F02`).
- **Detachable nose joint & canopy front lock:** **`FP20`** Outer-collar ring on `F03` (`2.5 mm` flange + `5 mm` collar, 4× M3 through-holes, integrated `FP07` latch slot) + **`FP21`** Outer-collar ring on `F04` (`6.0 mm` flush flange + `5 mm` collar, 4× anti-pullout M3 insert pockets, blind `FP07` pocket, and **integrated M2 lug for `FP11`**). Replaces legacy `FP04`, `FP08`, `FP09`, and `FP12`.
- **Canopy retention:** **`FP05`** Rear tab, **`FP06`** Latch guide housing, **`FP07`** Sliding bolt with `Ø4.5 × 20 mm` spring.
- **DJI FPV nose system:** **`FP10`** Unified FPV sled (`52.20 mm` press-fit in `FP21`), **`FP11`** Upper vent (bolts to `FP21` M2 lug), **`FP13`** Aerodynamic camera bezel, **`FP14A/B`** 45° antenna tubes, **`FP15`** Front vent clip.
- **Internal trays:** **`FP16`** Lightened Matek F405-Wing V2 tray (shifted `+4 mm` forward, 2 front stops against `FP20`, 2 rear tongues + vertical stops interlocking with `FP17`, tool-free front clips into `F03`) and **`FP17`** Lightened battery tray (`121 mm` long, direct front butt-stop to `FP16`, `5.1 mm` Velcro/wire tunnel underneath, integrated ESC rail).
- **GPS:** **`FP18`** TPU cradle for GEP-M10-DQ (4× direct M2 screws).

---

## 3. Verified CAD Rules Across All v3 Parts

- **Single closed contour per layer (`wires == 1`)** on every LW-PLA airframe part (`F01`–`F05`, `A01`, `A02`, `A04`–`A07`).
- **Calibrated ligaments:** `0.70–0.79 mm` perpendicular against exterior skins (zero tear/pinch-off up to `0.50 mm`); `0.58–0.60 mm` solid on internal rib-to-rib and midplane welds (rock-solid fusion from `0.42 mm` up).
- **Maximum overhang `≤ 45°`:** zero supports required on any LW-PLA, PLA, PETG, or TPU part.
- **Direct M2 screw wells where appropriate:** `1.45 × 1.45 mm` diamond wells with 45° wedges in `A02` (servo covers) and `F01` (TPU GPS mount).
- **Unified brass inserts:** only 6 heat-set inserts across the entire aircraft, all **`M3 × Ø5 × L4 mm`** (`Ø4.30 mm` pocket) in `FP01` (2×) and `FP21` (4×).
