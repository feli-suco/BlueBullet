🌐 **Idioma / Language:** **Español** | [English](en/INAV_SETUP.md)

# Blue Bullet v3: programación y configuración (INAV 8.0.1)

Última actualización: **27/12/2026** — Sincronizado con el volcado real `diff all` de la controladora montada en el avión ([inav_diff_all_v3.txt](inav_diff_all_v3.txt)).

---

## 1. Hardware y firmware verificados

| Elemento | Modelo / Configuración real |
|---|---|
| **Controlador de vuelo** | Matek F405-Wing V2 (en bandeja `FP16`, rotada **`align_board_yaw = 1800`**) |
| **Firmware** | **`INAV 8.0.1`** (`MATEKF405SE`, Mar 28 2025) |
| **Sensores** | Gyro/Acc `ICM42605`, Baro `SPL06`, Pitot `VIRTUAL`, **Brújula desactivada (`mag_hardware = NONE`)** |
| **GPS** | GEPRC GEP-M10-DQ (`UBLOX10`, `115200 baud`, GPS + Galileo + BeiDou + GLONASS, SBAS `AUTO`) |
| **Receptor** | GEPRC ELRS GemX C3 (`CRSF`, 915 MHz + 2,4 GHz) |
| **ESC y motor** | BLHeli 50 A (`STANDARD`, `motorstop_on_low = ON`, `throttle_idle = 5 %`) · Axisflying Bando 2207.5 1860 KV · Hélice `6×4` (*pusher*) |
| **Vídeo FPV** | DJI O4 Air Unit Pro + DJI Goggles Integra (`UART1` `MSP DisplayPort`, `osd_video_system = BFHDCOMPAT`, lienzo HD `53×20`) |
| **Servos y mezcla** | 2× MG90S (`AP05` + `AP04`, relación 1:1) · `smix` ala volante `S1 = −50 Roll / +50 Pitch` (`Mid = 1550`), `S2 = +50 Roll / +50 Pitch` (`Mid = 1430`, invertido `-100`) |
| **Emisora** | RadioMaster con EdgeTX |

---

## 2. Puertos UART (`serial`)

| Puerto | ID CLI | Función | Velocidad |
|---|---|---|---|
| **USB VCP** | `serial 20` | MSP (Configurador) | `115200` |
| **UART1** | `serial 0` | `MSP DisplayPort` (`33554432` — DJI O4 Pro) | `115200` |
| **UART2** | `serial 1` | Serial RX (`CRSF` ELRS) | `115200` |
| **UART5** | `serial 4` | GPS (`UBLOX10`) | `115200` |

---

## 3. Modos de vuelo e interruptores (`aux`)

| Canal AUX | Rango µs | Modo INAV | Uso |
|---|---:|---|---|
| **AUX1 (CH5)** | `1700–2100` | **`ARM`** | Armado / parada de emergencia instantánea del motor |
| **AUX2 (CH6)** | `900–1300` | **`ANGLE`** | Estabilizado (límite alabeo `55°`) — recomendado para despegue y aterrizaje |
| **AUX2 (CH6)** | `1300–1700` | **`HORIZON`** | Mixto estabilizado / acrobático |
| **AUX2 (CH6)** | `1700–2100` | **`MANUAL`** | Directo sin giróscopo (bypass de seguridad) |
| **AUX3 (CH7)** | `1300–1700` | **`NAV POSHOLD`** | Loiter (círculos sobre posición GPS) |
| **AUX3 (CH7)** | `1700–2100` | **`NAV RTH`** | Retorno a casa (`50 m` mínimo, `climb_first = ON`) |
| **AUX6 (CH10 / SW1)** | `1875–2100` | **`NAV LAUNCH`** | Autolanzamiento asistido |

---

## 4. Autolanzamiento (`NAV LAUNCH`), parada de motor y seguridades

| Parámetro (CLI) | Valor real | Función |
|---|---:|---|
| `motorstop_on_low` | **`ON`** | Motor 100 % parado con stick al `0 %` en `ANGLE`/`HORIZON`/`MANUAL` (aterrizaje seguro) |
| `nav_overrides_motor_stop` | **`ALL_NAV`** | Permite a `RTH`, `POSHOLD` y `NAV LAUNCH` acelerar solos aunque el stick esté abajo |
| `nav_fw_launch_idle_thr` | **`1000`** | Motor **100 % parado** en mano mientras espera el lanzamiento |
| `nav_fw_launch_motor_delay` | **`500 ms`** | Retardo de `0,5 s` tras soltar el avión antes de acelerar (protege la mano) |
| `nav_fw_launch_spinup_time` | **`50 ms`** | Subida casi instantánea a gas máximo tras el retardo |
| `nav_fw_launch_accel` / `detect_time` | **`1350` / `25 ms`** | Disparo sensible (`1,35 G`) adaptado a lanzamiento suave con la palma |
| `nav_fw_launch_thr` | **`2000`** | **`100 %`** de gas automático en lanzamiento (`battery_profile 1/2/3`) |
| `nav_fw_launch_climb_angle` | **`28°`** | Ángulo de trepada agresiva y estabilizada |
| `nav_fw_launch_min_time` | **`1000 ms`** | Bloqueo `1 s` contra aborto accidental al volver la mano al stick |
| `nav_fw_launch_timeout` | **`5000 ms`** | Duración máxima automática (`5 s` o `50 m` en `nav_fw_launch_max_altitude = 5000`) |
| `nav_fw_launch_max_angle` | **`75°`** | Permite lanzar con inclinación sin bloquearse |
| `nav_fw_launch_manual_throttle` | **`OFF`** | Gas automático gestionado por INAV durante el lanzamiento |
| `nav_fw_cruise_thr` / `nav_fw_max_thr` | **`1400` / `1850`** | Crucero y techo de gas (`85 %`) en modos `NAV` (`battery_profile 1/2/3`) |
| `failsafe_procedure` | **`RTH`** | Vuelta a casa automática a `50 m` (`nav_rth_allow_landing = FS_ONLY`) |
| `nav_extra_arming_safety` | **`ALLOW_BYPASS`** | Permite armar sin GPS manteniendo **Yaw a tope a la derecha + ARM** |

### Procedimiento de lanzamiento en campo
1. **Esperar GPS Fix (`> 6` satélites)** (la emisora avisa con `gps_fixed`). *Si no hubiera GPS y quieres probar en visual, arma con bypass (**Yaw a la derecha + ARM**) y no uses `RTH`/`POSHOLD`.*
2. **`AUX2` en `ANGLE`** + **`SW1` (`NAV LAUNCH`) en ON** + **gas abajo (`0 %`)**.
3. **Armar (`AUX1`)** y **subir el stick de gas al `60–70 %`** (el motor sigue parado; así al acabar `NAV LAUNCH` no se corta el motor en el aire).
4. **Lanzar contra el viento**, firme y casi horizontal (`10°–15°`), sujetando el fuselaje por delante lejos de la cola. A los `0,5 s` entra el motor al **`100 %`** y trepa recto a **`28°`**.
5. Pasados `2–4 s` a altura segura, mover suavemente sticks para tomar el control en `ANGLE` y desactivar `SW1` cuando estés cómodo.

---

## 5. Sintonía inicial (`control_profile 1`) y mezcla

- **PIDs de partida (maiden):** `fw_p_pitch = 15`, `fw_i_pitch = 5`, `fw_d_pitch = 5`, `fw_ff_pitch = 70` · `fw_p_roll = 15`, `fw_i_roll = 3`, `fw_d_roll = 7`, `fw_ff_roll = 70` · `gyro_main_lpf_hz = 25`, `dterm_lpf_hz = 10`, `rc_expo = 30`, `roll_rate = 18`, `pitch_rate = 9`.
- **Autotrim continuo:** desactivado (`feature -FW_AUTOTRIM`) hasta validar CG y trim manual en los primeros vuelos.
- **Elevones (`smix` y `Outputs`):** `S1 = −50 Roll / +50 Pitch` (`Mid = 1550`), `S2 = +50 Roll / +50 Pitch` (`Mid = 1430`, `rate = -100`). En neutro manual quedan simétricos con `~2–3 mm` de *reflex* hacia arriba.

---

## 6. Emisora (RadioMaster, EdgeTX)

| Elemento | Configuración |
|---|---|
| Activación `NAV LAUNCH` | **SW1** (`AUX6 / CH10`) |
| Aviso de GPS Fix | Interruptor lógico `L01` (`Sats > 6`, retardo `2,0 s`) → pista `gps_fixed` (`1x`) + LED RGB verde |

---

## 7. OSD HD `53×20` (DJI O4 Pro + Goggles Integra)

Configurado en `UART1` (`serial 0 33554432 115200 115200 0 115200`), `osd_video_system = BFHDCOMPAT` y `osd_units = METRIC` (en las **Goggles Integra**: *Ajustes → Pantalla → Modo Lienzo = HD* y *OSD personalizado = Activado*). Todos los datos van pegados a los bordes dejando el centro limpio y respetando la barra nativa de DJI en la esquina inferior derecha:

![Vista previa OSD HD 53x20](imagenes/osd_hd_53x20_preview.png)

- **Arriba:** Satélites GPS (`SAT`), distancia a casa (`H`), flecha de retorno a casa (`OSD_HOME_DIR`) + rumbo (`°`), y calidad/potencia ELRS (`LQ %` + `dBm`).
- **Laterales centro:** Velocidad GPS (`km/h`) y gas (`%`) a la izquierda; mira central (`OSD_CROSSHAIRS`); altitud (`m`) y variómetro (`m/s`) a la derecha.
- **Abajo:** Amperios, `mAh`, voltaje por celda, voltaje total y modo de vuelo a la izquierda; mensajes/avisos en el centro inferior; distancia recorrida (`TRIP`) y tiempo de vuelo a la derecha (por encima de la barra DJI).

---

## 8. Respaldo completo y restauración

- **Archivo de respaldo completo (`diff all`):** [inav_diff_all_v3.txt](inav_diff_all_v3.txt)
- **Cómo restaurar en caso de flasheo:** en la pestaña **CLI** de INAV Configurator (`8.0.1`, target `MATEKF405SE`), cargar o pegar el contenido de `inav_diff_all_v3.txt` (incluye `batch start` y `save` al final).
- **Pendiente tras primeros vuelos:** añadir microSD para *Blackbox* y registrar PIDs/trims definitivos tras el vuelo inaugural.
