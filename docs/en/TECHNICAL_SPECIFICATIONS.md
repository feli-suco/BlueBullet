🌐 **Language / Idioma:** [Español](../especificaciones_tecnicas_blue_bullet.md) | **English**

# Technical Specification & CAD/CAM Architecture Manual: 3D-Printed "Blue Bullet v3" Aircraft

> **Status note:** This document covers the aerodynamic fundamentals and single-wall spiral-vase CAD methodology behind the project. For final print-ready STLs, exact bed dimensions, and the step-by-step build sequence of the **final reinforced v3**, see **[PRINTING_LIST.md](PRINTING_LIST.md)** and **[ASSEMBLY_GUIDE.md](ASSEMBLY_GUIDE.md)**.

## 1. Aerodynamic Context & Design Philosophy

The **Blue Bullet** project establishes an engineering framework for parametric modeling and additive manufacturing of high-efficiency RC aircraft. The baseline airframe is a **self-trimming swept flying wing (*tailless* configuration)**, eliminating a conventional horizontal stabilizer and high-drag tail boom to maximize lift-to-drag efficiency.

```text
   Schematic Overview of Wing Architecture & Structural Channels:

                   <-------- Modular Span (Z/X Sections) -------->
       ─────────────────────────────────────────────────────────────────
       \  Intact Lower Skin / Upper Skin with Continuous ±45° Slits    /
        \                                                             /
         \     ┌───┐             ┌───────────┐             ┌───┐     /
          \    │ S │             │  Carbon   │             │ S │    /
           \   └───┘             │   Spar    │             └───┘   /
            \ [Servo]            │  Tunnel   │            [Servo] /
             \                   │  Ø8.35mm  │                   /
              \                  └───────────┘                  /
               ─────────────────────────────────────────────────
```

Structural viability relies on **single-wall optimization** inspired by Eclipson and 3DLabPrint: the outer wing skin and fuselage rings print as a single uninterrupted perimeter (`0.45–0.50 mm` nominal line width) with **0% infill**.

Intrinsic longitudinal stability is achieved through a reflex airfoil (`MH60`, 12%) combined with aerodynamic washout (`-1.5°` to `-2.5°`) toward the tips. Primary flight bending loads (positive and negative G) are carried by a continuous Ø8 mm carbon fiber spar tube, relieving the thin polymer skin of primary bending stresses.

---

## 2. Materials & Additive Manufacturing Parameters

### 2.1 Polymer Allocation Matrix

| Aircraft Component | Polymer | Perimeters | Infill | Density / Flow | Structural Role |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Wing Sections, Elevons & Winglets** | LW-PLA (Active Foaming PLA) | 1 | 0% | 50% – 60% Flow | Ultralight aerodynamic skin |
| **Fuselage Rings & Canopy** | LW-PLA (Active Foaming PLA) | 1 | 0% | 50% – 60% Flow | Self-supporting hollow shell |
| **Servo Covers, Trays & Root Plates** | Standard PLA / PETG | 2 – 4 | 25% – 100% | 100% Flow | Rigid mounts & M2/M3 interfaces |
| **Motor Mount & Nose Rings (`FP01`/`FP20`/`FP21`)** | PETG / PLA | 3 – 5 | 10% – 100% | 100% Flow | Torque, heat & impact transfer |
| **Control Horns & Hinge Clips** | Standard PLA | 3 – 5 | 100% | 100% Flow | Control linkage tension/shear |
| **Main Spar & Hinge Pins** | Carbon Fiber Tube / Rod | N/A | N/A | Ø8 mm / Ø2.3 mm | Primary bending & hinge loads |

### 2.2 Baseline Slicer Settings

* **Nozzle Diameter:** `0.40 mm` (brass or hardened steel).
* **Line Width:** `0.45 mm` (to ensure clean bead overlap and rib-to-skin fusion).
* **Layer Height:** `0.20 mm` fixed (optimal balance of print speed and 45° ramp resolution; never use variable layer height with foaming LW-PLA).
* **Top Layers:** `0` (keeps modular lap joints open).
* **Bottom Layers:** `0` on female-socket and main airframe parts (`2–3` concentric only where closed bases are desired).
* **Wall Generator:** Arachne (or Classic — every v3 STL is validated in both).
* **Slice Gap Closing Radius:** `0` (critical so `0.04–0.08 mm` internal rib slits are never merged shut).
* **LW-PLA Extrusion Temperature:** `235 °C` (`55%` flow for eSUN ePLA-LW).

---

## 3. CAD Methodology for Single-Wall Internal Structure in Fusion 360

The core challenge of spiral vase CAD is adding stiff internal ribs without breaking the single continuous perimeter (`sec.wires.count == 1`) or causing travel moves/retractions.

```text
        Cross-Section Schematic: Sub-Millimeter Internal Rib Slit
───────┐                                                     ┌──────── Upper Skin
       │  ▲                                               │  │
       │  │ Outbound Pass                                 │  │ Return Pass
       │  │                                               ▼  │ (Width: 0.08 mm)
       │  │                                                  │
       └──┼──────────────────────────────────────────────────┘
          │ Skin Ligament Margin (0.70–0.79 mm perpendicular)
────────────────────────────────────────────────────────────────────── Intact Opposite Skin
```

### 3.1 Solid Loft Base Volume
1. Import airfoil coordinate stations (`.dat`) on offset construction planes along the span.
2. Create a 100% solid lofted body (never apply CAD *Shell* when delegating hollowing to the slicer's spiral vase mode).

### 3.2 Offset Surface Ligament & Micro-Slits
1. **Skin Ligament (`0.70–0.79 mm` perpendicular):** compute an inner 3D offset boundary from the opposite skin. Smaller values (`< 0.55 mm`) cause slicer pinch-off at `0.45–0.50 mm` line width; `0.70–0.79 mm` keeps the outer perimeter clean while producing `+0.11–0.20 mm` real bead fusion. For internal rib-to-rib / midplane welds (away from exterior skins), `0.58–0.60 mm` solid ligaments guarantee rock-solid fusion even at `0.42 mm` wall width.
2. **Golden Rule of Support (Zero Floating Ribs):** every rib must start on the print bed (`Z = 0`), on an existing rib, or grow at `≤ 45°` from a solid skin. Never cut rectangular vertical walls across angled ribs.
3. **Sub-Millimeter Slits (`0.04–0.08 mm`):** subtract narrow slits through one skin stopping at the offset ligament. The nozzle enters the slit, runs the rib, loops back along the opposite face, and thermally welds both passes into a stiff double-wall rib.

---

## 4. Self-Supporting Servo Bay & Flush Cover (`AP05`)

- **Recessed Flush Frame:** `0.80 mm` conformal recess (`4` layers of `0.20 mm`, or `5` layers of `0.16 mm` on `AP05`) with 45° perimeter bevel so the cover sits 100% flush with the lower airfoil.
- **Open Eclipson-Style Bay with 45° Ramps:** `38.25 × 43.5 mm` central opening terminating in a self-supporting 45° V-ramp along the print axis so an `MG90S` (including mounting ears, horn sweep, and wire exit) installs cleanly with zero overhangs.
- **45° Diamond Screw Wells:** four corner mounting points modeled as self-supporting 45° triangular wedges containing `Ø1.45 mm` diamond wells for direct M2 self-tapping screws into LW-PLA (zero brass inserts required on the wings).

---

## 5. Carbon Spar Tunnel (`Ø8.35 mm`) & 45° Self-Supporting Cone

Because foaming LW-PLA expands slightly inward on closed bores, an `8.00 mm` nominal carbon tube is modeled at **`Ø8.35 mm`** (`+0.175 mm/side` radial clearance).

To close the blind tip of the tunnel without printing a floating horizontal ceiling, it terminates in a **45° self-supporting cone** of height:

$$h = \frac{r}{\tan(45^\circ)} = 4.175\text{ mm}$$

which also acts as a built-in mechanical depth stop for the carbon spar.

---

## 6. Modular Interlocking Lap Joints

To print on standard desktop beds (`250 × 250 × 255 mm`), the airframe splits into modular sections joined with self-centering lap joints:
- **Overlap length:** `5.5–6.0 mm` axial engagement (`3.60 mm` on the `A02–A06` winglet joint).
- **Radial step (`inset`):** `0.60–0.65 mm` (`0.45 mm` wall + `0.15–0.20 mm` CA clearance).
- **Lead-in chamfer:** 45° entry bevel for self-alignment and capillary CA distribution.
- **Outer-collar PLA/PETG joints (`FP19`, `FP20`, `FP21`):** used where closed internal tunnels or structural bolts require maximum stiffness (`0` knife trimming, 360° mechanical centering).

---

## 7. Design Tolerances & Adhesives Summary

| Mechanical Interface | Nominal Size | Modeled CAD Value | Clearance / Role |
| :--- | :--- | :--- | :--- |
| **Carbon Spar / Tunnel** | Ø8.00 mm | **Ø8.35 mm** | `+0.35 mm` (absorbs LW-PLA foaming) |
| **Male / Female Lap Joint** | 0.45 mm wall | **Offset `-0.60 mm`** | `+0.15 mm` CA glue clearance |
| **Elevon Hinge Pins (`C02`)** | Ø2.30 mm rod | **Ø2.55 mm** | Smooth hand-fit with CA |
| **Servo Cover (`AP05`)** | 0.80 mm frame | **Offset `-0.15 mm`** | Flush sliding fit |
| **M3 Brass Heat-Set Inserts** | `M3 × Ø5 × L4 mm` | **Ø4.30 × 4.60 mm** + `0.45 mm` chamfer | Calibrated thermal press-fit |
| **Direct M2 Wells (Wings / GPS)** | M2 screw | **1.45 × 1.45 mm diamond** | Self-tapping grip in LW-PLA |

### Adhesive Rules
1. **Medium CA:** primary adhesive for all LW-PLA/PLA lap joints (gives 15–20 s alignment time).
2. **Avoid Thin CA & Close-Range Activator Spray on LW-PLA:** thin CA wicks into porous foam and makes `0.45 mm` walls brittle; direct heavy activator spray generates exothermic heat that can warp thin LW-PLA skins (mist lightly from `> 30 cm` only after the joint is seated).

---

## 8. Fusion 360 Python API & MCP Automation

All final v3 airframe and auxiliary parts are generated parametrically via Python scripts in [`receta/`](../../receta/) using the Fusion 360 API (`adsk.core`, `adsk.fusion`, `TemporaryBRepManager`) and audited automatically via OrcaSlicer CLI (`0` travels, `0` drops across `0.42–0.50 mm` Arachne/Classic, `0.000000 cm³` 3D interference checks, `det = +1`, `Z = 0`).
