🌐 **Language / Idioma:** [Español](../guia_de_vuelo.md) | **English**

# Blue Bullet v3 — Launch, Flight & Landing Guide

Practical field reference for the **Blue Bullet v3** (`1,205 mm`, spiral-vase LW-PLA, *pusher* `6×4`, `4S 1500 mAh`, `INAV 8.0.1`). Designed for quick mobile reference at the flying field.

---

## 1. Switch Cheat Sheet (`INAV 8.0.1`)

| Channel / Switch | Position | Action |
|---|---|---|
| **AUX1 (`CH5`)** | High | **ARM** *(switching low cuts the motor 100% in ANY mode)* |
| **AUX2 (`CH6`)** | Low / Mid / High | **`ANGLE`** · **`HORIZON`** · **`MANUAL`** |
| **AUX3 (`CH7`)** | Low / Mid / High | Off · **`POSHOLD` (Loiter)** · **`RTH`** (`50 m`) |
| **AUX6 (`CH10` / `SW1`)** | High | **`NAV LAUNCH`** (assisted auto-launch) |

- **Motor stop at `0%` throttle (`motorstop_on_low = ON`):**
  - In **`ANGLE` / `HORIZON` / `MANUAL`**: the motor **stops 100%**.
  - In **`POSHOLD` / `RTH`**: the motor **does NOT stop** (INAV controls throttle). To kill the motor, switch `AUX3` OFF first or disarm with `AUX1`.
- **GPS arming bypass (arming without satellites):** throttle at `0%` + hold **full right Yaw** + switch **ARM (`AUX1`)**.
  - `NAV LAUNCH`, `ANGLE`, `HORIZON`, and `MANUAL` all work without GPS.
  - **Do not activate `RTH` or `POSHOLD`** on a bypass-armed flight.

---

## 2. Pre-Flight Checklist (2 Minutes at the Field)

1. **Center of Gravity (CG):** **`32.5 to 38.5 mm` ahead of the outer `F01–F02` seam** (`Z = 461.5 mm`; for the maiden flight, aim for **`36–38.5 mm`**, slightly nose-heavy).
   - **If flying without DJI O4 Pro (`~36 g` lighter nose):** push the battery all the way forward on `FP17` or add `~25–30 g` of temporary nose ballast.
2. **Elevon neutral (*reflex*):** in `MANUAL` with centered sticks, both elevons angled slightly up **`~2–3 mm`** relative to the airfoil.
3. **Control & gyro direction check (motor off):**
   - In **`MANUAL`:** pull pitch back → both elevons **UP**; roll right → right elevon **UP**, left elevon **DOWN**.
   - In **`ANGLE`:** tilt nose down → both elevons move **UP**; dip right wing → right elevon **DOWN**, left elevon **UP**.
4. **Mechanical security:**
   - Wing bolts (`AP01`) and nose bolts (`FP20 ↔ FP21`) snug; canopy latch `FP07` fully engaged.
   - `6×4` prop locknut tight and LiPo strapped securely so it cannot shift during launch.
   - *(Recommended)* Apply a thin strip of clear packing tape along the belly (`F01–F04`) to protect the LW-PLA during belly landings.

---

## 3. Hand-Launching (`ANGLE` + `NAV LAUNCH`)

Ideal maiden conditions: **light wind (`< 15 km/h`)**, always **launching directly into the wind**.

1. **Wait for GPS Fix (`> 6` satellites)** until `gps_fixed` announces *(ensures `RTH` and `POSHOLD` are ready from takeoff)*.
2. **Set switches:**
   - `AUX2` → **`ANGLE`** (low)
   - `AUX3` → **OFF**
   - `SW1` (`AUX6`) → **`NAV LAUNCH` ON**
   - Throttle stick → **`0%`** (all the way down)
3. **Arm (`AUX1`)** and **raise throttle stick to `60–70%`**.
   - With `nav_fw_launch_idle_thr = 1000`, the motor **stays 100% stopped** waiting for the throw.
   - Raising throttle now ensures the motor doesn't cut out in mid-air when `NAV LAUNCH` exits.
4. **Safe *pusher* grip:** hold the aircraft **underneath the forward fuselage (nose / bay area)**, keeping hand and forearm well ahead of the rear prop.
5. **The throw:** give a **firm, straight, nearly level push (`10°–15°` nose up, never straight at the sky)** so INAV detects the launch immediately.
6. **Automatic launch sequence after release:**
   - **`0.0 → 0.5 s`:** the wing glides 3–4 m clear of your hand before the prop spins up (`nav_fw_launch_motor_delay = 500 ms`).
   - **`0.5 → 1.0 s`:** motor spools to **`85%`** (`1850`) and climbs wings-level at **`18°`**; sticks are ignored for `1 s` to prevent accidental abort.
   - **`1.0 → 5.0 s`:** continues climbing automatically up to `5 s` (or `50 m`). Once at safe altitude (`25–40 m`), gently move roll/pitch to assume control in **`ANGLE`**.
   - **If you forget `SW1` ON in flight:** no problem; `NAV LAUNCH` triggers only once per arming cycle and **never re-triggers in mid-air**.

---

## 4. In-Flight Tips

- **Cruise & speeds:** around `~1,040 g` (`~47–48 g/dm²`), stall is roughly **`36–40 km/h`** and comfortable cruise **`65–80 km/h`** (~`50–60%` throttle). Keep good airspeed in tight turns.
- **If it oscillates (*wobbles*) in `ANGLE`:** ease back throttle; if it persists, flip `AUX2` to **`MANUAL`**, level out smoothly, and land to lower `P` by a couple of points.
- **Quick trim/CG check (`> 50 m` altitude):** switch briefly to **`MANUAL`** at half throttle and release the sticks:
  - Flies straight or glides smoothly without pitching → CG and *reflex* are spot on.
  - Dives steadily or pitches up continuously → switch back to `ANGLE`, land, and adjust per Section 6.
- **Battery management (`4S 1500 mAh`):** plan to land before dropping below **`3.5–3.6 V/cell` under load** (`~14.0–14.4 V` in flight; `~3.7 V/cell` resting) to preserve pack life and leave margin for a go-around.
- **Vertical climbs:** on `4S + 6×4` 2-blade you can pull vertical from cruise speed; if you later want sustained vertical punch from low speed, swap to a **`6×4×3` tri-blade prop** (`~32–38 A`, well within the `50 A` ESC).

---

## 5. Landing Without Damaging LW-PLA or the Prop

### Picking a Landing Zone
1. **Ideal — Short/medium grass (`5–15 cm`):** cushions touchdown and lets the belly skid smoothly without snagging.
2. **Great for maiden — Soft tall grass (`20–40 cm`):** slows the airframe like a cushion; avoid **hard woody stalks, thistles, or rocks** that can puncture thin LW-PLA leading edges.
3. **Avoid — Asphalt, concrete, or rocky dirt:** scrapes and cracks `0.45 mm` LW-PLA skin on first contact.

### Landing Approach
1. **Line up into the wind** in **`ANGLE`** mode with plenty of runway ahead.
2. **At `5–10 m` altitude on final**, cut throttle to **`0%`** (`motorstop_on_low = ON` stops the rear prop completely so it won't snap on touchdown).
3. **Maintain a gentle glide without flaring too high** (pulling up too early stalls the wing and drops it flat).
4. **At ~`0.5 m` above ground (*flare*):** smoothly pull pitch back to raise the nose slightly, bleed off speed, and settle flat onto the belly.
5. **Disarm (`AUX1` OFF) immediately upon touchdown.**

---

## 6. Post-Maiden Quick Tuning

| Symptom in `MANUAL` / Flight | Most Likely Cause | Fix |
|---|---|---|
| **Nose drops on launch** | Weak/nose-down throw or insufficient *reflex* | Throw firmer at `10°–15°`, add `+1 mm` *reflex*, or raise `nav_fw_launch_climb_angle` to `20°` |
| **Dives when sticks released in `MANUAL`** | Slightly nose-heavy CG or low *reflex* | Raise both elevons `~1 mm` (or slide battery back `5 mm` if CG was `> 38.5 mm`) |
| **Pitches up / twitchy in pitch** | Tail-heavy CG (`< 32.5 mm`) | **Slide battery forward `5–10 mm` on `FP17`** before the next flight |
| **Fast wobble/oscillation in `ANGLE` under throttle** | `P` gain slightly too high | Lower `fw_p_pitch` / `fw_p_roll` from `15` to `11–12` in `control_profile 1` |
| **Always rolls to one side** | Mechanical trim offset on one elevon | Adjust one pushrod clevis half a turn or run autotrim after verifying CG |
