🌐 **Language / Idioma:** [Español](../programacion_y_configuracion.md) | **English**

# Blue Bullet v3: Programming & Configuration (INAV 8.0.1)

Last updated: **2026-12-27** — Synced with the actual `diff all` dump from the flight controller installed in the aircraft ([inav_diff_all_v3.txt](../inav_diff_all_v3.txt)).

---

## 1. Verified Hardware & Firmware

| Component | Actual Model / Configuration |
|---|---|
| **Flight Controller** | Matek F405-Wing V2 (on tray `FP16`, rotated **`align_board_yaw = 1800`**) |
| **Firmware** | **`INAV 8.0.1`** (`MATEKF405SE`, Mar 28 2025) |
| **Sensors** | Gyro/Acc `ICM42605`, Baro `SPL06`, Pitot `VIRTUAL`, **Compass disabled (`mag_hardware = NONE`)** |
| **GPS** | GEPRC GEP-M10-DQ (`UBLOX10`, `115200 baud`, GPS + Galileo + BeiDou + GLONASS, SBAS `AUTO`) |
| **Receiver** | GEPRC ELRS GemX C3 (`CRSF`, 915 MHz + 2.4 GHz) |
| **ESC & Motor** | BLHeli 50 A (`STANDARD`, `motorstop_on_low = ON`, `throttle_idle = 5%`) · Axisflying Bando 2207.5 1860 KV · `6×4` prop (*pusher*) |
| **FPV Video** | DJI O4 Air Unit Pro + DJI Goggles Integra (`UART1` `MSP DisplayPort`, `osd_video_system = BFHDCOMPAT`, `53×20` HD canvas) |
| **Servos & Mixing** | 2× MG90S (`AP05` + `AP04`, 1:1 ratio) · Flying wing `smix`: `S1 = −50 Roll / +50 Pitch` (`Mid = 1550`), `S2 = +50 Roll / +50 Pitch` (`Mid = 1430`, reversed `-100`) |
| **Radio** | RadioMaster running EdgeTX |

---

## 2. UART Ports (`serial`)

| Port | CLI ID | Function | Baud Rate |
|---|---|---|---|
| **USB VCP** | `serial 20` | MSP (Configurator) | `115200` |
| **UART1** | `serial 0` | `MSP DisplayPort` (`33554432` — DJI O4 Pro) | `115200` |
| **UART2** | `serial 1` | Serial RX (`CRSF` ELRS) | `115200` |
| **UART5** | `serial 4` | GPS (`UBLOX10`) | `115200` |

---

## 3. Flight Modes & Switches (`aux`)

| AUX Channel | Range (µs) | INAV Mode | Purpose |
|---|---:|---|---|
| **AUX1 (CH5)** | `1700–2100` | **`ARM`** | Arm / instant emergency motor cutoff |
| **AUX2 (CH6)** | `900–1300` | **`ANGLE`** | Self-leveling (55° max bank) — recommended for launch & landing |
| **AUX2 (CH6)** | `1300–1700` | **`HORIZON`** | Hybrid self-level / acro |
| **AUX2 (CH6)** | `1700–2100` | **`MANUAL`** | Direct pass-through without gyro (safety bypass) |
| **AUX3 (CH7)** | `1300–1700` | **`NAV POSHOLD`** | Loiter (orbiting GPS position) |
| **AUX3 (CH7)** | `1700–2100` | **`NAV RTH`** | Return to Home (`50 m` minimum, `climb_first = ON`) |
| **AUX6 (CH10 / SW1)** | `1875–2100` | **`NAV LAUNCH`** | Assisted auto-launch |

---

## 4. Auto-Launch (`NAV LAUNCH`), Motor Stop & Failsafes

| Parameter (CLI) | Value | Function |
|---|---:|---|
| `motorstop_on_low` | **`ON`** | Motor 100% stopped at `0%` throttle in `ANGLE`/`HORIZON`/`MANUAL` (safe belly landing) |
| `nav_overrides_motor_stop` | **`ALL_NAV`** | Lets `RTH`, `POSHOLD`, and `NAV LAUNCH` control throttle even if the stick is low |
| `nav_fw_launch_idle_thr` | **`1000`** | Motor **100% stopped** in hand while waiting for the toss |
| `nav_fw_launch_motor_delay` | **`500 ms`** | `0.5 s` delay after release before spinning up the prop (protects hand) |
| `nav_fw_launch_spinup_time` | **`50 ms`** | Near-instant spool-up to full launch power after delay |
| `nav_fw_launch_accel` / `detect_time` | **`1350` / `25 ms`** | Sensitive trigger (`1.35 G`) tuned for smooth palm-launch |
| `nav_fw_launch_thr` | **`2000`** | **`100%`** automatic launch throttle (`battery_profile 1/2/3`) |
| `nav_fw_launch_climb_angle` | **`28°`** | Aggressive stabilized climb pitch angle |
| `nav_fw_launch_min_time` | **`1000 ms`** | `1 s` lockout preventing accidental abort while moving hand back to sticks |
| `nav_fw_launch_timeout` | **`5000 ms`** | Maximum auto-climb duration (`5 s` or `50 m` via `nav_fw_launch_max_altitude = 5000`) |
| `nav_fw_launch_max_angle` | **`75°`** | Allows angled throws without refusing launch |
| `nav_fw_launch_manual_throttle` | **`OFF`** | INAV manages launch throttle automatically |
| `nav_fw_cruise_thr` / `nav_fw_max_thr` | **`1400` / `1850`** | Cruise and max throttle (`85%`) in `NAV` modes (`battery_profile 1/2/3`) |
| `failsafe_procedure` | **`RTH`** | Automatic Return to Home at `50 m` (`nav_rth_allow_landing = FS_ONLY`) |
| `nav_extra_arming_safety` | **`ALLOW_BYPASS`** | Allows arming without GPS lock by holding **full right Yaw + ARM** |

### Field Launch Sequence
1. **Wait for GPS Fix (`> 6` satellites)** (radio announces `gps_fixed`). *If testing LOS without GPS, arm with bypass (**full right Yaw + ARM**) and do not engage `RTH`/`POSHOLD`.*
2. Set **`AUX2` to `ANGLE`** + **`SW1` (`NAV LAUNCH`) ON** + **throttle at `0%`**.
3. **Arm (`AUX1`)** and **raise throttle stick to `60–70%`** (the motor remains stopped; this prevents the motor from shutting off in mid-air when `NAV LAUNCH` exits).
4. **Launch into the wind**, firmly and nearly level (`10°–15°` nose up), gripping the forward fuselage well clear of the rear prop. After `0.5 s`, the motor spools up to **`100%`** and climbs straight at **`28°`**.
5. After `2–4 s` at safe altitude, gently move sticks to take over in `ANGLE`, and switch `SW1` off whenever convenient.

---

## 5. Initial Tuning (`control_profile 1`) & Mixing

- **Starting maiden PIDs:** `fw_p_pitch = 15`, `fw_i_pitch = 5`, `fw_d_pitch = 5`, `fw_ff_pitch = 70` · `fw_p_roll = 15`, `fw_i_roll = 3`, `fw_d_roll = 7`, `fw_ff_roll = 70` · `gyro_main_lpf_hz = 25`, `dterm_lpf_hz = 10`, `rc_expo = 30`, `roll_rate = 18`, `pitch_rate = 9`.
- **Continuous autotrim:** disabled (`feature -FW_AUTOTRIM`) until CG and manual mechanical trim are verified on initial flights.
- **Elevons (`smix` & `Outputs`):** `S1 = −50 Roll / +50 Pitch` (`Mid = 1550`), `S2 = +50 Roll / +50 Pitch` (`Mid = 1430`, `rate = -100`). In neutral manual trim, both elevons sit symmetrically with `~2–3 mm` upward *reflex*.

---

## 6. Radio Setup (RadioMaster, EdgeTX)

| Item | Configuration |
|---|---|
| `NAV LAUNCH` switch | **SW1** (`AUX6 / CH10`) |
| GPS Fix alert | Logical switch `L01` (`Sats > 6`, delay `2.0 s`) → play track `gps_fixed` (`1x`) + green RGB LED |

---

## 7. `53×20` HD OSD (DJI O4 Pro + Goggles Integra)

Configured on `UART1` (`serial 0 33554432 115200 115200 0 115200`), `osd_video_system = BFHDCOMPAT`, and `osd_units = METRIC` (on **Goggles Integra**: *Settings → Display → Canvas Mode = HD* and *Custom OSD = On*). All telemetry sits along the edges to keep the center view unobstructed while leaving the bottom-right corner clear for DJI's native status bar:

![53x20 HD OSD Preview](../imagenes/osd_hd_53x20_preview.png)

- **Top:** GPS satellites (`SAT`), home distance (`H`), home direction arrow (`OSD_HOME_DIR`) + heading (`°`), and ELRS link quality/power (`LQ %` + `dBm`).
- **Mid-sides:** GPS ground speed (`km/h`) & throttle (`%`) on the left; center crosshair (`OSD_CROSSHAIRS`); altitude (`m`) & vario (`m/s`) on the right.
- **Bottom:** Current draw (`A`), `mAh` used, cell voltage, pack voltage, and flight mode on the left; warnings/messages bottom-center; trip distance (`TRIP`) and flight timer on the right (above DJI's native bar).

---

## 8. Full Backup & Restore

- **Complete `diff all` backup:** [inav_diff_all_v3.txt](../inav_diff_all_v3.txt)
- **Restoring after reflashing:** in the **CLI** tab of INAV Configurator (`8.0.1`, target `MATEKF405SE`), load or paste the contents of `inav_diff_all_v3.txt` (includes `batch start` and `save` at the end).
- **Post-maiden next steps:** insert a microSD card for *Blackbox* and log final tuned PIDs/trims after the maiden flight.
