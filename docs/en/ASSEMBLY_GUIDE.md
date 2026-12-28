🌐 **Language / Idioma:** [Español](../GUIA_DE_MONTAJE.md) | **English**

# Assembly Guide — Blue Bullet v3

Step-by-step build manual for the **Blue Bullet v3** FPV flying wing, from freshly printed parts to pre-maiden verification.

![Blue Bullet v3 complete](../imagenes/00_avion_completo_iso.png)

---

## 1. Overview & Bill of Materials (BOM)

**Blue Bullet v3** is a **1,205 mm** wingspan *pusher* FPV flying wing with **detachable wings and nose**, printed in **continuous spiral vase mode LW-PLA (0% infill, no modifiers)** and reinforced with **PLA, PETG, and TPU** auxiliary parts.

![Complete top plan view](../imagenes/01_planta_completa.png)

### 1.1 Carbon Fiber & Pushrods
| Qty | Item | Exact Size / Detail | Purpose |
|---:|---|---|---|
| 1 | Main carbon spar tube (`C01`) | Ø8 mm OD (Ø6 mm ID) × **~815 mm** (or two 406 mm halves joined with an epoxy-glued Ø6 × 125 mm rod) | Continuous main wing spar running through `F01`, `FP02`, `AP01`, `A01`, and `A02` (`Z = 425 mm`) |
| 6 | Carbon hinge pins (`C02`) | Ø2.3 mm × **15 mm** (3 per wing) | Elevon hinge shafts (`A04` and `A05`) |
| 2 | Metal pushrods + clevis / Z-bend | Ø1.2–1.5 mm, **~46.4 mm** center-to-center | Linkage from `MG90S` servo arm to control horn `AP04` |

### 1.2 Fasteners, Brass Inserts & Spring
| Qty | Item | Exact Size | Purpose |
|---:|---|---|---|
| 6 | Brass heat-set threaded inserts | **`M3 × Ø5 × L4 mm`** (5.0 mm OD, 4.0 mm length; pockets calibrated to Ø4.30 mm) | 2 in motor mount (`FP01`) + 4 in nose ring (`FP21`) |
| 4 | M3 nuts (nyloc or standard + threadlocker) | M3 | 2 in each wing root plate (`AP01`) for detachable wing bolts |
| 4 | M3 × 8–10 mm screws *(recommended `M3 × 8 mm`)* | Socket head cap (Allen) | Axial bolts securing the detachable nose from inside the bay (`FP20` → M3 inserts in `FP21`) |
| 4 | M3 × 12–16 mm screws | Socket head cap | Detachable wing retention bolts from underneath (`FP02` → `AP01`) |
| 2 | M3 × 8–10 mm screws | Countersunk | Top/bottom motor mount retention (`F01` → `FP01`) |
| 4 | M3 × 6 mm screws *(no longer)* | Socket head cap | 2207.5 motor to motor mount `FP01` |
| 4 | M2 × 8–10 mm screws | Socket / button head | Matek F405-Wing V2 mounted from underneath tray `FP16` |
| 4 | M2 × 8–10 mm screws | Socket head cap | TPU GPS mount `FP18` screwed directly into the 4 diamond wells in `F01` |
| 8 | M2 × 6–8 mm screws | Countersunk | 4 per servo cover (`AP05` → `A02`) |
| 4 | M2 × 6 mm screws | Socket head cap | `MG90S` servos onto `AP05` posts (2 per servo) |
| 5 | M2 × 6 mm screws | Socket head cap | 4 for DJI air unit on `FP10` + 1 securing upper vent `FP11` to the integrated M2 lug in `FP21` |
| 4 | DJI camera M2 screws | Included with camera | Securing DJI camera to sled `FP10` (tilt slot) |
| 1 | Compression spring | **Ø4.5 mm OD × 20 mm length**, `0.4 mm` wire *(ballpoint pen spring works)* | Canopy latch mechanism (`FP06` + `FP07`) |
| 2 | Battery Velcro straps | **20 mm** width | Securing 4S LiPo on battery tray `FP17` |

### 1.3 Recommended Electronics
- **Flight controller**: Matek F405-Wing V2
- **FPV system**: DJI O4 Air Unit Pro + camera + 2 antennas
- **RC receiver**: GEPRC ELRS GemX C3 (915 MHz + 2.4 GHz)
- **GPS**: GEPRC GEP-M10-DQ
- **Motor & prop**: Axisflying Bando 2207.5 1860 KV + `6×4` prop (*pusher*)
- **ESC**: BLHeli 50 A (max 12 mm thick, mounted upright beside the battery)
- **Servos**: 2× MG90S (metal gear)
- **Battery**: 4S 1500 mAh LiPo (`77 × 40.5 × 34.5 mm`, ~183 g)

### 1.4 Adhesives & Tools
- Medium CA (cyanoacrylate) + kicker/activator (for all LW-PLA and PLA joints).
- 5-minute epoxy (optional for reinforcing the motor mount or carbon spar splice).
- Soldering iron (for installing the 6× `M3 × Ø5 × L4 mm` brass heat-set inserts).
- Sharp hobby knife (to open the thin `0.65–0.85 mm` spiral-vase membranes in `F01`, `A01`, `A02`, and `F05`), fine sandpaper (240–400 grit), M2/M3 hex drivers.

---

## 2. Pre-Assembly Part Preparation

Before gluing anything, complete these 3 quick prep steps:

1. **M3 heat-set brass inserts (6 pcs)**: with a soldering iron at ~200–220 °C, press flush:
   - **2× `M3 × Ø5 × L4 mm` inserts** into the top and bottom bosses of the **`FP01`** motor mount (PETG).
   - **4× `M3 × Ø5 × L4 mm` inserts** into the 4 flush pockets of **`FP21`** (entering **from the FRONT face of the ring**, which will face inside `F04`, so the bolts pull the inserts against the solid flange in anti-pullout compression). **Do this strictly BEFORE gluing `FP21` to `F04`**: once glued, that face is sealed inside the nose and unreachable with a soldering iron.
2. **Open thin membranes with a hobby knife** *(designed to preserve continuous spiral vase printing without bridges)*:
   - On **`F01`** (both wing roots): cut along the `0.35 mm` recessed guide marks to open the **Ø8 spar tunnel** and **servo cable pass-through**.
   - On **`F01`** (top spine, behind the 4 GPS screw wells): cut the `9.5 × 4.0 mm` recessed rectangle to open the **GPS cable pass-through**.
   - On **`F05`** (front canopy roof, `10.6 mm` from the front edge): cut the `0.35 mm` recessed rectangle (**`10.8 × 17.0 mm`**) to open the sliding latch button window for **`FP07`**.
   - On **`A01`** and **`A02`**: clean any stray filament inside the Ø8 spar tunnel (the `A02–A06` and `A06–A07` joints come off the bed ready to fit with zero trimming).
3. **Dry-fit everything**: always check every male/female lap joint dry before applying CA.

---

## 3. Step 1 — Main Fuselage (`F01` + `F02` + `F03`), Root Plates (`FP02`) & Motor Mount (`FP01`)

![Assembly of the 3 fuselage rings, root plates and motor mount](../imagenes/02_fuselaje_anillos_y_bancada.png)

1. **Join the 3 fuselage rings**:
   - Dry-fit **`F01`** (Ring 1 – Tail) and **`F02`** (Ring 2 – Center) using the **interlocking sleeve `FP19`** (`5.5 mm` inside `F01` + `5.5 mm` inside `F02`). Confirm both wing root faces sit perfectly flush and glue with medium CA.

![Detail of the FP19 interlocking sleeve protruding 5.5 mm from the front face of F01 alongside root plates FP02](../imagenes/02b_camisa_fp19_y_uniones_fuselaje.png)

   - Repeat to join **`F02`** and **`F03`** (Ring 3 – Front) using their 360° male/female lap joint. Verify the electronics bay floor (`Y = 200`) and upper canopy ledges align completely flat.
2. **Glue the fuselage root plates (`FP02` L & R)**:
   - Dry-fit each **`FP02`** plate flat against the side of `F01+F02+F03`, aligning the Ø8 spar hole, the 2 wing pocket windows, and the servo cable oval.
   - Glue both **`FP02`** plates with an even coat of medium CA across the entire mating surface.
   - Check through the two bottom guide holes that the M3 wing retention screws pass smoothly up into the windows.
3. **Install the motor mount (`FP01`, PETG)**:
   - Bolt the **2207.5 motor** first onto the flat rear face of **`FP01`** using 4× **M3 × 6 mm** screws (aligning the 3 motor wires with the bottom wire-exit arch).
   - Route the 3 motor wires forward through the Ø32 central tunnel of `F01`.
   - Slide **`FP01`** into the tail opening of `F01` until its aerodynamic flange seats flush against the tail, and secure it with the **2× countersunk M3 screws** (top and bottom of `F01` into the `FP01` brass inserts).
   - *Note: leave the propeller off until all bench tests are finished.*

---

## 4. Step 2 — GPS Mount (`FP18`) & Main Tunnel Check in `F01`

![TPU GPS mount on F01 and main carbon spar tube](../imagenes/03_gps_y_anillo1.png)

1. **Check the cable pass-through**: confirm the rectangular spine cutout in `F01` (`9.5 × 4.0 mm`, just behind the 4 M2 wells) is cleanly opened into the Ø32 central tunnel.
2. **Route the GPS cable (`GEP-M10-DQ`)**: feed the GPS connector down into the Ø32 tunnel and forward into the Matek bay (`F03`).
3. **Mount the TPU holder (`FP18`)**:
   - Press the GPS module into the **`FP18`** TPU cradle.
   - Align the four `Ø2.2 mm` ear holes of **`FP18`** over the **4 diamond M2 wells** on top of `F01`.
   - Thread **4× M2 × 8–10 mm screws** gently directly into the LW-PLA wells *(do not overtighten to avoid stripping the foam; the closed sleeves and 2 internal ribs directly underneath provide firm grip)*.
4. **Verify the carbon spar (`C01`)**: slide the Ø8 tube through `F01` from side to side to verify it clears the motor and GPS cables freely (the cables pass easily above/below inside the Ø32 tunnel).

---

## 5. Step 3 — Electronics Bay: Battery Tray (`FP17`) & Matek Tray (`FP16`)

![Electronics bay interior with FP16 and FP17 trays](../imagenes/04_bahia_electronica_bandejas.png)

1. **Install the battery tray (`FP17`) GLUE-FREE using the `4×` press-fit clips (`FP22`)**:
   - Insert **`FP17`** angled through the top bay opening (or slide it in from the front before gluing `FP20`), with the **front crash-stop wall facing forward** (`Z = 601.0 mm`), until it rests flat across the **two lateral bay rails of `F02+F03` (`Y = 205.0 mm`)** spanning the full `70.2 mm` bay width.
   - **Removable mechanical retention (`4× FP22`):** snap the **4× `FP22` PETG clips** flush against the `F02/F03` side walls (2 front, 2 rear): their lower foot seats **`1.2 mm` deep into the 4 solid recessed pockets of `FP17`** while the upper lip locks **press-fit against the `F03/F02` upper rail** — zero glue required and 100% removable for maintenance.
   - **`5.1 mm` lower cable tunnel**: underneath **`FP17`**, a full-width `5.1 mm` clearance channel lets you route the **2× 20 mm Velcro battery straps** through the vertical slots plus all motor/ESC/GPS wiring.
   - Add a strip of adhesive Velcro or non-slip pad on top so the 4S LiPo cannot slide. The **ESC mounted upright** (`12 × 28 mm`) fits directly into the integrated left-side rail of `FP17` (`12.4 mm` clearance, with cooling windows).
2. **Mount the flight controller on the Matek tray (`FP16`) & route external ELRS antennas (`4× FP23`)**:
   - Outside the aircraft, bolt the **Matek F405-Wing V2** onto the 4 standoffs of **`FP16`** using **4× M2 × 8–10 mm screws from underneath** (screw heads sit completely flush in the conical countersinks).
   - Plug in servos, ESC, GPS, and receiver (the **ELRS GemX C3** mounts with double-sided tape on top of the Matek).
   - **External ELRS antenna mounting (`4× FP23`):** route both ELRS T-antennas outside the fuselage (e.g. onto the wings, well clear of the LiPo, carbon spar, and DJI O4 Pro) and snap each of the **4 dipole ends** into the **4× `FP23` C-clips** (`Ø 2.2 mm` bore, flat `10 × 6 mm` base glued with a drop of CA — antennas click in and out effortlessly).
   - **Tool-free 3-point retention of `FP16`:** tilt **`FP16`** slightly to slide its **2 rear locking tongues (`5.5 mm`) underneath the front edge of `FP17`** (with a low `2.3 mm` positive stop clearing the Matek PCB), pinch the two front pull tabs inward, lower it flat onto the floor of `F03`, and release — **both teeth click into the lateral `F03` pockets (`Y = 211.8..220.4`)**, locking it front and rear with zero vertical play. To remove, pinch the two tabs, lift the front ~15°, and pull up and out.

![3-point interlocking detail: FP16 front positive stops against FP20 and dual rear tongues tucked under FP17](../imagenes/04b_detalle_lenguetas_fp16_fp17.png)

![Glue-free battery tray retention with 4x FP22 clips and external ELRS antenna mounting with 4x FP23 clips](../imagenes/05b_clips_bateria_y_antena.png)

---

## 6. Step 4 — Upper Canopy (`F05`) & Spring Latch (`FP05`–`FP07` + `FP20`)

![Overview of canopy F05 with FP06+FP07 latch and rear tab FP05 engaging FP20](../imagenes/05_tapa_y_pestillo.png)

1. **Glue the front mating ring (`FP20`) onto the male neck of `F03`**:
   - Dry-fit **`FP20`** by sliding its **`5 mm` outer collar** over the front neck of **`F03`** until it seats flush against the fuselage skin (`0` trimming, automatic 360° centering). Confirm the rectangular top slot for **`FP07`** is centered on top, and glue **`FP20`** to **`F03`** with medium CA around the entire collar.
2. **Glue the rear canopy tab (`FP05`) into the rear pocket of `F05`**:
   - **`F05`** features a **self-centering rear pocket** (with a 45° backstop ramp). Seat **`FP05`** with the tongue pointing rearward (to hook under the rear spine of `F01`), verify `F05` sits flush on `F02+F03`, and glue **`FP05`** with CA.
3. **Open the top button slot in `F05`**:
   - On the front exterior roof of **`F05`** (`10.6 mm` back from the front edge), cut along the **`0.35 mm` recessed rectangular guide (`10.8 × 17.0 mm`)** with a sharp knife and lightly sand the edges so the ribbed thumb button of **`FP07`** (`9.6 × 9.5 mm`) slides freely across its `6–7 mm` travel.
4. **Assemble `FP07` and the spring INSIDE `FP06` BEFORE gluing anything to `F05`** ⚠️:

![3/4 exterior view of latch housing FP06 and slider FP07](../imagenes/05c_detalle_pestillo_exterior.png)

![Cutaway interior view of FP06 showing the Ø5.3 mm spring tunnel, guide pins, and bolt entering the front slot](../imagenes/05b_detalle_pestillo_interior.png)

   > **VERY IMPORTANT!** The guide housing **`FP06`** is open on top and closed on the bottom: once glued to the ceiling of `F05`, you **cannot** insert `FP07` or the spring afterward. Always assemble and test the complete mechanism outside the canopy first.

   - **Dry smooth-check (no spring):** drop **`FP07`** from above into the `12.0 mm` channel of **`FP06`** (ribbed thumb pad up, smooth bolt poking through the front window of `FP06`, rear cylindrical pin `Ø3.2 × 5.0 mm` facing the spring tunnel). Check for effortless sliding; lightly sand any elephant-foot edge on `FP07` if needed.
   - **Spring installation (`Ø4.5 × 20 mm`, `0.4 mm` wire — pen spring works):**
     1. Drop the spring into the **rear cylindrical tunnel (`Ø5.3 mm`) of `FP06`** until it seats over the **rear centering pin (`Ø3.0 × 2.5 mm`)**.
     2. Angle **`FP07`** in from above: slip its **rear pin (`Ø3.2 × 5.0 mm`)** into the front end of the spring, push back compressing the spring `~5 mm` (`20 mm → 15 mm` at rest), and drop the nose of `FP07` down so the bolt exits through the front window (`5.4 mm` protrusion at rest).
     3. Thumb test: pulling back `~6 mm` should fully retract the bolt inside `FP06`, and releasing should snap it crisply forward.
5. **Dry-fit and glue `FP06` into the front pocket of `F05`**:
   - **`F05`** has a **self-centering `21.6 mm` front pocket** with a 45° rear ramp where **`FP06`** (`21.0 mm` wide) drops into a single exact position, flush with the front edge of `F05`.
   - Dry-fit **`FP06` (with `FP07` + spring already inside)** poking the thumb button through the `F05` slot, and place the canopy on the fuselage to confirm:
     - Releasing the button locks the bolt cleanly into the integrated slot in **`FP20`** with no play.
     - Pulling the button back releases the canopy cleanly upward.
   - **Glue without seizing the latch:** apply **a small amount of gel or medium CA ONLY on the outer side walls and angled rear face of `FP06`** (never near the inner channel or `FP07`). Seat `FP06` into `F05` and **cycle the button back and forth 2–3 times while curing** *(do not spray kicker into the channel)* to ensure `FP07` remains 100% free.

---

## 7. Step 5 — Detachable Nose Joint (`FP20` ↔ `FP21`) & Nose Interior (`FP10`–`FP15`)

The nose **`F04`** attaches to **`F03`** via two rigid structural outer-collar rings (just like the detachable wing root plates) bolted together with **4 axial `M3 × 8–10 mm` screws** tightened from inside the electronics bay:
- **`FP20`** (glued on **`F03`**): `2.5 mm` front flange + `5 mm` outer collar embracing the male neck of `F03`, with 4 M3 through-holes and the integrated top latch slot for `FP07`.
- **`FP21`** (glued on **`F04`**): `6.0 mm` flush rear flange (`0 mm` protrusion into `F04`) + `5 mm` outer collar embracing the male neck of `F04`, with **4 flush anti-pullout pockets** for **`M3 × Ø5 × L4 mm`** brass inserts and an **integrated M2 threaded lug** for the upper vent `FP11` (replaces legacy `FP12`).

![Detachable nose assembly: mated rings FP20 and FP21, latch FP07, sled FP10 with DJI O4 Pro and upper vent FP11](../imagenes/06b_union_morro_fp20_fp21.png)

### 7.1 Preparing & Gluing `FP21` onto the Nose `F04`

1. **Install the 4 M3 heat-set inserts in `FP21` BEFORE gluing it to `F04`** ⚠️:

![Front face of FP21 showing the 4 flush M3 heat-set insert pockets to install before gluing to F04, FP10 slot and top M2 lug](../imagenes/06c_insertos_fp21_cara_delantera.png)

   > **VERY IMPORTANT!** The 4 brass inserts enter **from the FRONT face of `FP21`** (the side sealed inside `F04`). If you glue `FP21` to the nose first, that face becomes inaccessible to the soldering iron and you would melt the LW-PLA nose. Always install and test all 4 inserts **with `FP21` loose on the workbench**.

   - Using a soldering iron at ~200–220 °C, press the **4× `M3 × Ø5 × L4 mm` brass inserts** flush into the 4 pockets of the `6.0 mm` flange (entering from the front face toward `F04`), so tightening the bolts from behind (from inside `F03`) pulls the inserts in compression against the solid `FP21` flange.
   - Thread an M3 screw by hand from the flat rear face to confirm all 4 threads run straight and clean.
2. **Glue `FP21` onto the rear male neck of `F04`**:
   - Dry-fit the rear male neck of **`F04`** into the `5 mm` outer collar of **`FP21`** until it seats flush against the outer skin (`0` trimming, 360° self-centering): the integrated M2 lug of `FP21` slides cleanly under the rear seat of vent `FP11` with `0.10 mm` clearance below the roof of `F04`.
   - Glue **`FP21`** to **`F04`** with medium CA around the inside of the outer collar *(keep CA off the flat rear mating face and the M3/M2 threads)*.

### 7.2 Nose Interior Parts (`FP10`, `FP13`, `FP15`) & DJI Assembly (`FP11`, `FP14`)

![Rear 3/4 view of F04 interior with FP21, FP10 sled, DJI O4 Pro, FP13, FP15, FP11 and antenna tubes FP14](../imagenes/06d_morro_interior_piezas_pla.png)

1. **Front vent tab (`FP15`) inside the roof of `F04`**:
   - Glue **`FP15`** along the **front inner edge** of the upper cutout in `F04` (its lower lip retains the front tip of vent `FP11`). *(The rear M2 thread is already integrated and aligned in **`FP21`**; legacy `FP12` is no longer needed.)*
   - *Tip*: dry-fit **`FP11`** on top of `F04` with the rear M2 screw started into **`FP21`** while gluing `FP15` underneath so the vent sits dead flush.
2. **Unified DJI FPV sled (`FP10`)**:
   - Outside the nose, bolt the **DJI O4 Air Unit Pro** to the 4 mounting holes in the base of **`FP10`** using **4× M2 × 6 mm screws** *(never longer than 6 mm to avoid damaging the DJI PCB)*, cooling fins facing the central cutout of `FP10` and camera connector facing forward.
   - Bolt the **DJI camera** between the two upright front ears of **`FP10`** (lower pivot + upper curved tilt slot).
   - Slide **`FP10`** (`52.20 mm` wide) through the rear slot of **`FP21`** (`52.36 mm`): it seats with a **snug press-fit (`0.08 mm/side`)** without requiring glue, resting flat on the inner floor of `F04` until the camera bezel sits flush with the front opening *(remains removable for service; add a tiny dot of CA or thin Velcro only if you prefer it permanently fixed)*.
3. **Aerodynamic front camera bezel (`FP13`)**:
   - Dry-fit **`FP13`** onto the front face of **`F04`**, verifying the camera lens is centered and both upper/lower cooling slots are unobstructed, then glue with CA.

![Front 3/4 view of the completed DJI FPV nose with FP13, FP11 and 45-deg antenna tubes FP14](../imagenes/06_morro_fpv_dji.png)

4. **Upper antenna vent (`FP11`) & 45° antenna tubes (`FP14A`, `FP14B`)**:
   - Slip the 2 DJI antennas into **`FP14A`** (left) and **`FP14B`** (right) using the side cable slot, and seat both tubes into the pockets on **`FP11`** (angled 45° rearward/upward in a V).
   - Hook the front tip of **`FP11`** under **`FP15`** and secure the rear with **1× M2 × 6 mm screw** directly into the integrated M2 lug on **`FP21`**.
5. **Final detachable nose installation**:
   - Plug the DJI cable into the Matek, mate the flat faces of **`FP21`** (nose `F04`) and **`FP20`** (`F03`), and tighten the **4× `M3 × 8 mm` screws** from inside the bay (`FP20` → `FP21` M3 inserts; `M3 × 10 mm` also fits).

---

## 8. Step 6 — Detachable Wings (`A01` + `A02` + `AP01`) & Fuselage Attachment

![Detachable wing assembly A01 + A02, fuselage and main carbon spar C01](../imagenes/07_alas_y_uniones.png)

Repeat these steps for both the left (`IZQ`) and right (`DER`) wings:

1. **Glue hinge reinforcement wedge (`AP06`) into `A01` & join `A01` + `A02`**:

![Flush fit detail of hinge reinforcement wedge AP06 inside the rear pocket of A01 wrapping around pin C02](../imagenes/07b_detalle_ap06_a01.png)

   - **Before joining `A01` and `A02`**, dry-fit PLA wedge **`AP06`** into the open rear pocket of **`A01`** (sliding parallel to the `C02` pin axis until it hugs the hinge sleeve and sits **100% flush** with the end face of `A01`, preserving the `0.80 mm` gap to elevon `A04`). Glue with medium CA on all mating faces to reinforce the inner elevon hinge.
   - Dry-fit **`A01`** and **`A02`** using the Ø8 carbon spar **`C01`** as an alignment mandrel.
   - Confirm the male/female lap joint closes completely with smooth upper/lower skins and aligned servo cable tunnel. Glue with medium CA.
2. **Prepare and glue the wing root plate (`AP01`)**:

![Detail of detachable wing root plates FP02 and AP01 aligned on the main carbon spar C01](../imagenes/07c_placas_raiz_fp02_ap01.png)

   - Press **2× M3 nuts** into the hex pockets inside **`AP01`** (a tiny dot of CA on the outer flat of each nut keeps them from falling out when removing the wings; keep CA off the threads).
   - Dry-fit **`AP01`** onto the root face of **`A01`** aligned with the Ø8 spar and servo cable oval, then glue with CA.
3. **Attach wings to the fuselage**:
   - Pass the **`C01`** carbon spar through `F01`, feed the wing servo lead through `AP01` → `FP02` → `F01` tunnel to the Matek, and slide the wing flush against **`FP02`**.
   - Secure each wing with **2× M3 screws** from underneath `F01`/`F03` into the 2 nuts in **`AP01`**.

---

## 9. Step 7 — Servos (`AP05`), Elevons (`A04` + `A05` + `AP02` + `C02`) & Horns (`AP04`)

![Underside view of servo cover AP05, control horn AP04, elevons A04/A05 and hinge](../imagenes/08_servo_elevon_y_patilla.png)

Repeat for both sides (`IZQ` and `DER`):

1. **Assemble the 2-piece elevon (`A04` + `A05`) & center clip (`AP02`)**:
   - **Dry-fit (`5.8 mm` hollow male-female joint)**: insert the **hollow aerodynamic male tenon of `A05`** into the **open female base of `A04`** *(printed with `Bottom = 0`)* and temporarily slide the **center hinge pin `C02` (`Ø2.3 × 15 mm`)** through the `Ø2.55 mm` bores and center clip **`AP02`** to guarantee exact hinge coaxiality.
   - Lay flat on a workbench to verify a dead-straight trailing edge with zero twist, then glue the `A05 → A04` joint and center pin into `A04`/`A05` with medium CA *(never glue inside the pivot hole of **`AP02`**, which must rotate freely on the pin)*.
2. **Glue the control horn (`AP04`) onto `A04`**:
   - Seat the 45°-beveled base of **`AP04`** into the matching **45° underside pocket** of **`A04`** (single keyed position at `X = ±360.3 mm`, directly in line with the servo arm). Glue with CA.
3. **Hinge the elevon to the wing with carbon pins (`C02`)**:
   - Fit the **3× `Ø2.3 × 15 mm` carbon hinge pins** (inner, center on `AP02`, and outer) to hinge the elevon to `A02`.
   - Confirm smooth, bind-free **±35° up/down deflection**.
4. **Mount the `MG90S` servo in cover `AP05`**:
   - First **electrically center the servo** using a servo tester or the Matek, and attach the horn at 90° to the case.
   - Bolt the `MG90S` to the two posts of **`AP05`** with 2× M2 × 6 mm screws (arm exits through the longitudinal slot).
   - Route the servo wire through the internal `A02 → A01` conduit to the wing root, and fasten **`AP05`** into the underside pocket of `A02` with **4× countersunk M2 × 6–8 mm screws** (threading directly into the 4 diamond wells in the wing).
5. **Connect the pushrod**:
   - Cut/adjust the pushrod (**`~46.4 mm`** center-to-center) linking the `MG90S` arm to the `Ø1.60 mm` hole in **`AP04`** (horizontal linkage, 1:1 ratio).

---

## 10. Step 8 — Winglets (`A06` + `A07` + `AP07`)

![Winglet v3 assembly: A02 male tenon entering open female base of A06, wedge AP07 behind pin C02, and flat 45-deg A06-A07 joint](../imagenes/09_winglets_a06_a07.png)

Repeat for both sides (`IZQ` and `DER`), **with the elevon (`A04+A05`) already positioned on the wing** so the outer `C02` pin is captured in its hinge bore:

1. **Glue hinge reinforcement wedge (`AP07`) into `A06`**:
   - Through the open female base of **`A06`** *(must be printed with `Bottom shell layers = 0`)*, dry-fit PLA wedge **`AP07`** into the rear pocket between the `C02` pin sleeve and the rear rib until **100% flush** with the base of `A06` (maintaining `0.60 mm` clearance to `A05`). Glue with a drop of CA on its mating faces.
2. **Butt-glue `A06` and `A07` on the flat 45° plane (no carbon pins)**:
   - Dry-fit the flat 45° base of **`A07`** onto the top 45° cut of **`A06`**, aligning leading edge, trailing edge, and both skins (`0.00 mm` gap, direct visual alignment).
   - Glue across the entire flat joint and contacting internal ribs with medium CA.
3. **Fit and glue the winglet (`A06+A07`) onto the `A02` male tenon capturing pin `C02`**:
   - Check that the **outer `C02` pin (`Ø2.3 × 15 mm`)** protrudes straight outward from elevon `A05`.
   - Dry-fit the assembled winglet (`A06+A07`), sliding the **open female base of `A06`** over the **`3.60 mm` hollow male tenon of `A02`** (no auxiliary tabs) while guiding pin `C02` into its bore in `A06`.
   - Verify the elevon moves freely **±35°** without rubbing `A06` or `AP07`, and that the `A02–A06` exterior seam closes cleanly all around.
   - Apply medium CA **only on the `A02` male tenon** *(keep glue away from the `C02` hinge bore so the elevon stays free)* and slide the winglet home firmly.

---

## 11. Pre-Maiden Final Check

1. **Center of Gravity (CG)**:
   - Fully loaded (battery, nose, DJI, canopy, and prop), target CG is **`Z = 494 to 500 mm`** (**4% – 7%** static margin ahead of Neutral Point `Z = 485.6 mm`; measure forward from the outer `F01–F02` seam at `Z = 461.5 mm`: the CG must lie **`32.5 to 38.5 mm` ahead of the `F01–F02` seam**).
   - Slide the LiPo forward/back on **`FP17`** and strap it securely with both Velcro straps until balanced.
2. **Elevon directions & throws** *(in INAV / radio)*:
   - Pull pitch stick back (up): **both elevons move UP**.
   - Push roll stick right: **right elevon UP, left elevon DOWN**.
   - Recommended starting throws: `±12–15 mm` at the trailing edge with `25–30%` expo.
3. **Motor & *pusher* propeller**:
   - Check motor rotation direction **with propeller removed**.
   - Mount the `6×4` prop in *pusher* orientation (propeller lettering facing **forward** toward the nose) and tighten the locknut firmly.
4. **Mechanical locks**:
   - Double-check canopy latch **`FP07`** engaged in **`FP20`**, the **4× M3 nose bolts** (`FP20 ↔ FP21`), the 4× M3 wing bolts, and the **`FP16`** tray clips.
5. **INAV setup & auto-launch**: see [INAV_SETUP.md](INAV_SETUP.md) and [FLIGHT_GUIDE.md](FLIGHT_GUIDE.md).
