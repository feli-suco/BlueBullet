# Blue Bullet v3: programación y configuración

**Estado: borrador de partida.** Recoge los parámetros iniciales de autolanzamiento (`NAV LAUNCH`) en INAV y avisos de la emisora RadioMaster (EdgeTX). Aún falta el volcado `diff all` definitivo del avión montado, así que **verifica cada ajuste en banco antes del primer vuelo.**

Última actualización: **22/11/2026**.

## Hardware al que se refiere

| Elemento | Modelo |
|---|---|
| Controlador de vuelo | Matek F405-Wing V2 (montada en bandeja desmontable `FP16`, INAV `MatekF405SE`) |
| Firmware | **INAV** (versión por confirmar tras el volcado `diff all`) |
| Receptor | GEPRC ELRS GemX C3, 915 MHz y 2.4 GHz (dos antenas en T, una por banda) |
| Variador (ESC) | BLHeli 50 A con UBEC de 5 A |
| Motor y hélice | Axisflying Bando 2207.5 1860 KV, hélice 6×4 montada detrás (*pusher*) |
| Vídeo | DJI O3 / O4 Air Unit (en trineo `FP10`) |
| GPS | GEPRC GEP-M10-DQ (en soporte TPU `FP18`, brújula sin usar) |
| Servos | 2× MG90S (en tapas desmontables `AP05` + patillas `AP04`, relación 1:1) |
| Emisora | RadioMaster, con EdgeTX |

## 1. Autolanzamiento (NAV LAUNCH de INAV)

### Parámetros

Están en la pestaña «Advanced Tuning» del Configurador de INAV.

| Parámetro (CLI) | Valor indicado | Notas |
|---|---|---|
| `nav_fw_launch_motor_delay` | 100 ms originalmente; se recomendó **300 a 500 ms** | No consta cuál se aplicó. Con 100 ms la hélice arranca casi al instante en tu mano. |
| `nav_fw_launch_thr` | 1700 µs | Unos 70 % del recorrido del acelerador |
| `nav_fw_launch_idle_thr` | 1200 µs | Ver aviso de abajo |
| `nav_fw_launch_climb_angle` | 15° | Se puede subir a 18° o 20° si hace falta más ángulo |

Los nombres de parámetro son los habituales de INAV; compruébalos con `diff all` antes de darlos por buenos.

### Aviso: el motor en espera

El texto de Gemini dice que con 1200 µs de acelerador de reposo «el motor permanecerá detenido por MOTOR_STOP hasta el lanzamiento». Eso no cuadra del todo: en INAV el acelerador de reposo (`nav_fw_launch_idle_thr`) es el que se aplica mientras el avión espera el lanzamiento, y con un valor por encima del mínimo del motor la hélice puede girar despacio en espera.

Antes de lanzar a mano, **comprueba en banco y sin hélice** si el motor gira o no con el avión armado y NAV LAUNCH activo. Si gira, pon el valor de reposo en el mínimo (normalmente 1000 µs) para que se quede parado.

La hélice está en la cola, a unos 12 mm del borde de fuga. Agarra el avión siempre por delante, lejos del disco de la hélice.

### Procedimiento en el campo

1. **Esperar el GPS:** más de 6 satélites. La emisora avisa con la pista de voz `gps_fixed`, o se miran en el OSD.
2. **Activar NAV LAUNCH:** interruptor **SW1** en ON.
3. **Modo de estabilización:** Angle o Nav Loiter.
4. **Armar** con el interruptor normal. Los servos suben un poco como confirmación y el OSD parpadea `LAUNCH`.
5. **Acelerador:** subir el stick al 70 a 80 %. El motor no gira todavía.
6. **Lanzar** con un lanzamiento firme y recto. Tras el retardo programado, el motor acelera solo y el avión trepa estabilizado.
7. **Retomar el control:** a altura de seguridad, mover un poco cabeceo o alabeo, y desactivar SW1.

### Armar en interiores o en banco, sin satélites

- **Síntoma:** al intentar armar, la luz azul parpadea rápido. Es el chequeo «Navigation is safe» de las comprobaciones previas al armado, que falla si no hay satélites.
- **Ajuste:** `nav_extra_arming_safety` está en `ALLOW_BYPASS`.
- **Procedimiento:** mantener el stick de **Yaw a la derecha** mientras se activa el interruptor de armado.

## 2. Emisora (RadioMaster, EdgeTX)

| Elemento | Configuración |
|---|---|
| Activación del modo | **SW1**, más fiable y directo que un potenciómetro |
| Aviso de GPS Fix | Interruptor lógico `L01` con la condición `Sats > 6` y retardo de 2,0 s |
| Funciones especiales | `L01` lanza la pista de voz `gps_fixed` una sola vez (`1x`) |
| LED | Función especial `RGB Led`, ligada a `L01` o a la posición `6P1`, para indicar el estado en verde |

## 3. Discrepancias y dudas

- **Dos textos con enfoques distintos:** el segundo texto de Gemini es genérico (arma, sube gas, lanza) y **no menciona el interruptor NAV LAUNCH**. El primero sí lo incluye y parece el que describe tu configuración real, así que el procedimiento de arriba sigue el primero.
- **Motor en espera:** ver el aviso de la sección 1.
- **Valor aplicado del retardo del motor:** ¿100 ms o 300 a 500 ms?
- **Modo exacto de estabilización:** el texto dice «Angle o Nav Loiter». ¿Cuál usas normalmente?

## 4. Lo que falta por documentar

Cuando tengas más, lo añado en estas secciones:

1. **Configuración completa del controlador:** en la pestaña «CLI» del Configurador de INAV, escribe `diff all` y copia el resultado a un `.txt`. Es lo más fiable y lo cubre casi todo de una vez. Anota también la versión de INAV.
2. **Mezcla de elevones:** recorridos, sentidos de giro y compensaciones.
3. **Puertos del controlador:** qué UART usa cada elemento (receptor, GPS y OSD del DJI).
4. **Receptor ELRS:** versión, modo de paquete, frecuencias y potencia. La frase de vinculación no se escribirá aquí.
5. **DJI O4:** conexión con el controlador y ajustes del OSD.
6. **Modos y interruptores del mando:** qué hace cada uno, además de SW1.
7. **Seguridades:** failsafe y retorno a casa (RTH).
8. **Sintonía:** valores de PID, ganancias y pruebas de vuelo, con fecha.
9. **Batería y alimentación:** número de celdas, límites de tensión y aviso de batería baja.
10. **Historial de pruebas y ajustes.**
