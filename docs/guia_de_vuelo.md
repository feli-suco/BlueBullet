🌐 **Idioma / Language:** **Español** | [English](en/FLIGHT_GUIDE.md)

# Blue Bullet v3 — Guía de Lanzamiento, Vuelo y Aterrizaje

Guía práctica de campo para el **Blue Bullet v3** (`1.205 mm`, LW-PLA modo espiral, *pusher* `6×4`, `4S 1500 mAh`, `INAV 8.0.1`). Pensada para consultarla en el móvil antes de volar.

---

## 1. Chuleta de interruptores (`INAV 8.0.1`)

| Mando / Canal | Posición | Acción |
|---|---|---|
| **AUX1 (`CH5`)** | Alto | **ARM** *(bajarlo corta el motor al 100 % en CUALQUIER modo)* |
| **AUX2 (`CH6`)** | Bajo / Medio / Alto | **`ANGLE`** · **`HORIZON`** · **`MANUAL`** |
| **AUX3 (`CH7`)** | Bajo / Medio / Alto | Off · **`POSHOLD` (Loiter)** · **`RTH`** (`50 m`) |
| **AUX6 (`CH10` / `SW1`)** | Alto | **`NAV LAUNCH`** (autolanzamiento asistido) |

- **Parada de motor al bajar el stick a `0 %` (`motorstop_on_low = ON`):**
  - En **`ANGLE` / `HORIZON` / `MANUAL`**: el motor **se para al 100 %**.
  - En **`POSHOLD` / `RTH`**: el motor **NO se para** (lo gestiona INAV). Para cortar motor, pasa `AUX3` a OFF primero o desarma con `AUX1`.
- **Bypass de GPS (armar sin satélites):** gas al `0 %` + mantener **Yaw a tope a la derecha** + activar **ARM (`AUX1`)**.
  - `NAV LAUNCH`, `ANGLE`, `HORIZON` y `MANUAL` funcionan sin GPS.
  - **No actives `RTH` ni `POSHOLD`** en un vuelo armado con bypass.

---

## 2. Checklist pre-vuelo (2 minutos en el campo)

1. **Centro de Gravedad (CG):** entre **`32,5 y 38,5 mm` por delante de la junta exterior `F01–F02`** (`Z = 461,5 mm`; para el primer vuelo, ideal **`36–38,5 mm`**, un punto adelantado).
   - **Si vuelas sin la DJI O4 Pro (`~36 g` menos en el morro):** compensa adelantando la batería a tope en `FP17` o añadiendo `~25–30 g` de lastre provisional en el morro.
2. **Neutro de elevones (*reflex*):** en `MANUAL` y sticks centrados, ambos elevones ligeramente levantados **`~2–3 mm`** respecto al perfil.
3. **Sentido de mandos y estabilización (sin motor):**
   - En **`MANUAL`:** palanca atrás → ambos elevones **arriba**; palanca derecha → derecho **arriba**, izquierdo **abajo**.
   - En **`ANGLE`:** bajar morro → ambos elevones **suben**; bajar ala derecha → derecho **baja**, izquierdo **sube**.
4. **Cierres y seguridad mecánica:**
   - Tornillos de alas (`AP01`) y morro (`F04`) firmes; pestillo de tapa `F05` (`FP07`) bien encajado.
   - Tuerca de hélice `6×4` bien apretada y batería sujeta con velcro para que no se desplace al lanzar.
   - *(Recomendado)* Tira fina de cinta transparente en la panza (`F01–F04`) para proteger el LW-PLA al aterrizar.

---

## 3. Cómo lanzar el avión (`ANGLE` + `NAV LAUNCH`)

Condiciones ideales de estreno: **viento flojo (`< 15 km/h`)** y siempre **lanzando de cara al viento**.

1. **Espera GPS Fix (`> 6` satélites)** hasta oír el aviso `gps_fixed` *(garantiza `RTH` y `POSHOLD` operativos desde el inicio)*.
2. **Coloca los interruptores:**
   - `AUX2` → **`ANGLE`** (abajo)
   - `AUX3` → **OFF**
   - `SW1` (`AUX6`) → **`NAV LAUNCH` ON**
   - Stick de gas → **`0 %`** (abajo del todo)
3. **Arma (`AUX1`)** y **sube el stick de gas al `60–70 %`**.
   - Con `nav_fw_launch_idle_thr = 1000`, el motor **seguirá 100 % parado** esperando el impulso.
   - Subir el gas ahora evita que el motor se apague en el aire cuando acabe `NAV LAUNCH`.
4. **Agarre seguro (*pusher*):** sujeta el avión **por debajo del fuselaje, bien adelantado (zona del morro / bahía)**, manteniendo mano y antebrazo muy lejos de la cola.
5. **Lanzamiento:** da un empujón **firme, recto y casi horizontal (`10°–15°` arriba, nunca hacia el cielo)** con decisión (`> 1,9 G` para que INAV detecte el lanzamiento al instante).
6. **Secuencia automática tras soltarlo:**
   - **`0,0 → 0,5 s`:** el avión planea ya 3–4 m delante de tu mano antes de arrancar la hélice (`nav_fw_launch_motor_delay = 500 ms`).
   - **`0,5 → 1,0 s`:** el motor entra al **`85 %`** (`1850`) y trepa solo nivelado a **`18°`**; los sticks se ignoran `1 s` para evitar abortos accidentales.
   - **`1,0 → 5,0 s`:** sigue trepando solo hasta los `5 s` (o `50 m`). En cuanto esté a altura segura (`25–40 m`), mueve suavemente alabeo/cabeceo para tomar el control en **`ANGLE`**.
   - **Si olvidas quitar `SW1` en vuelo:** no pasa nada; `NAV LAUNCH` solo actúa una vez por armado y **nunca se reactiva en el aire** mientras no desarmes.

---

## 4. Recomendaciones de vuelo

- **Crucero y velocidades:** con `~930–966 g` (`42–44 g/dm²`), la pérdida ronda **`33–36 km/h`** y el crucero cómodo **`60–75 km/h`** (aprox. `50–60 %` de gas). Mantén siempre buena velocidad en giros cerrados.
- **Si oscila en `ANGLE` (*wobble*):** baja un poco el gas; si persiste, cambia `AUX2` a **`MANUAL`**, nivela tranquilo y aterriza para bajar `P` un par de puntos.
- **Comprobación rápida de trim/CG (a `> 50 m` de altura):** pasa unos segundos a **`MANUAL`** a medio gas y suelta sticks:
  - Si vuela recto o planea suavemente sin cabecear → CG y *reflex* perfectos.
  - Si pica fuerte o encabrita sin parar → vuelve a `ANGLE`, aterriza y ajusta siguiendo la tabla del punto 6.
- **Gestión de batería (`4S 1500 mAh`):** intenta aterrizar antes de bajar de **`3,5–3,6 V/celda` bajo carga** (`~14,0–14,4 V` volando; `~3,7 V/celda` en reposo tras aterrizar) para alargar la vida de la LiPo y tener reserva para un segundo intento de aterrizaje.
- **Verticales y trepadas:** con `4S + 6×4` bipala puedes tirar a vertical aprovechando velocidad de crucero; si más adelante quieres vertical sostenida acelerando desde baja velocidad, basta con montar una hélice **`6×4×3` tripala** (`~32–38 A`, comodísima para el ESC de `50 A`).

---

## 5. Cómo aterrizar sin dañar el LW-PLA ni la hélice

### Elección del terreno
1. **Ideal — Prado o césped de hierba corta/media (`5–15 cm`):** amortigua el contacto y deja deslizar la panza sin enganches.
2. **Muy bueno para el estreno — Hierba alta blanda (`20–40 cm`):** frena el avión como un colchón; evita zonas con **tallos duros/cardos/piedras** que puedan perforar el borde de ataque de LW-PLA.
3. **Evitar — Asfalto, hormigón o tierra dura con grava:** raspan y agrietan la piel de `0,45–0,50 mm` al primer roce.

### Maniobra paso a paso
1. **Alinea el avión contra el viento** en modo **`ANGLE`** con bastante espacio por delante.
2. **A `5–10 m` de altura en aproximación final**, baja el gas al **`0 %`** (`motorstop_on_low = ON` detiene por completo la hélice trasera para no romperla).
3. **Mantén un planeo suave sin frenar demasiado arriba** (si tiras muy pronto de profundidad perderá sustentación y caerá plano).
4. **A ~`0,5 m` del suelo (*flare*):** tira progresivamente de profundidad para levantar ligeramente el morro, matar la velocidad y posarlo plano de panza.
5. **Desarma (`AUX1` OFF) nada más tocar el suelo.**

---

## 6. Ajustes rápidos tras el primer vuelo

| Síntoma en `MANUAL` / vuelo | Causa más probable | Solución |
|---|---|---|
| **Hunde el morro al lanzar** | Lanzamiento flojo/muy picado o poco *reflex* | Lanzar más firme a `10°–15°`, subir *reflex* `+1 mm` o subir `nav_fw_launch_climb_angle` a `20°` |
| **Pica al soltar sticks en `MANUAL`** | CG algo adelantado o falta *reflex* | Subir ambos elevones `~1 mm` (o retrasar batería `5 mm` si el CG estaba `> 38,5 mm`) |
| **Encabrita / muy nervioso en cabeceo** | CG retrasado (`< 32,5 mm`) | **Adelantar batería `5–10 mm` en `FP17`** antes del siguiente vuelo |
| **Vibra/oscila rápido en `ANGLE` al acelerar** | Ganancia `P` un poco alta | Bajar `fw_p_pitch` / `fw_p_roll` de `15` a `11–12` en `control_profile 1` |
| **Tiende siempre a un lado** | Trim mecánico de un elevón | Ajustar media vuelta de varilla en el elevón o activar trimado fino tras comprobar CG |
