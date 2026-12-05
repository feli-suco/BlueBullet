# Arquitectura Definitiva — Fuselaje Blue Bullet v3

Última actualización: **22/11/2026** (Versión definitiva v3 cerrada y validada en OrcaSlicer *Arachne* y *Classic*).

---

## 1. Filosofía de diseño v3

Respecto al fuselaje v1 (en mitades izquierda/derecha `A/A'`, `B/B'`, con imanes de neodimio y modificadores `R100/S3/S4`), el **fuselaje v3** está diseñado desde cero para **impresión continua en modo espiral real (0 % relleno, 1 pared, 0 soportes, 0 modificadores)**:

- **División transversal en 3 anillos cerrados + morro desmontable + tapa superior**: cada anillo se imprime de pie a lo largo del eje `Z`, de modo que cada capa es un único bucle continuo cerrado (`wires == 1`).
- **Uniones macho/hembra a 45°**: solapes de `5,5 mm` con transición progresiva a 45° que centran automáticamente los anillos sin necesidad de pasadores.
- **Cero imanes**: sustituidos por cierre mecánico seguro (pestillo con muelle en la tapa y 2 tornillos M3 en el morro desmontable).
- **Cero varilla antigiro Ø6**: la alineación de las alas desmontables se realiza mediante el larguero principal `C01` (`Ø8 mm` en `Z = 425`) combinado con las placas de raíz `FP02`/`AP01` y 2 tornillos M3 por ala (`Z = 440` y `Z = 600`).

---

## 2. Desglose de componentes del fuselaje v3

### Estructura LW-PLA (`01A`)
1. **`F01. Fuselaje Anillo 1 - Cola` (`Z = 334,6 → 461,5`)**:
   - Impreso boca abajo (cara delantera en la cama) para que el ahusamiento de la cola y el borde de fuga de los tocones sean 100 % autoportantes.
   - Enrase integrado de la tapa (elimina la antigua pieza `FP03`), túnel central `Ø32`, túnel de carbono `Ø8` (`Z = 425`), pasacables de servo (`Z = 406,6`), costillado trasero cruzado `±45°`, paredes de abrazo de bancada (`X = XC ± 21`), **4 pozos romboidales M2 + 2 costillas de refuerzo (`X = XC ± 13`) + pasacables interno con membrana `0,85 mm`** para el GPS.
2. **`F02. Fuselaje Anillo 2 - Centro` (`Z = 456,0 → 560,5`)**:
   - Bahía electrónica despejada (`Y = 200`, `63 mm` suelo plano, `71 mm` entre paredes), escalón superior de asiento de tapa y costillado lateral de tocones.
3. **`F03. Fuselaje Anillo 3 - Delantero` (`Z = 555,0 → 666,5`)**:
   - Continuación de la bahía, bolsillos laterales `FP08` (`Y = 211,8..220,2`, `Z = 630,7..666,5`) aprovechados tanto para los soportes M3 del morro como para los clips elásticos de la bandeja Matek `FP16`.
4. **`F04. Morro desmontable` (`Z = 660,0 → 739,5`)**:
   - Aloja el trineo DJI O4 Pro (`FP10`), conos laterales avellanados a 45° para `FP09` y abertura superior para la rejilla `FP11`.
5. **`F05. Tapa bahía superior` (`Z = 461,8 → 659,6`)**:
   - Base 100 % plana en cama, 5 costillas longitudinales internas y ranura superior para el botón del pestillo `FP07`.

### Piezas Auxiliares (`01B` — PETG, PLA y TPU)
- **Propulsión**: **`FP01`** Bancada motor (PETG, cara plana en `Z = 332`, 2 insertos térmicos de latón `M3 × Ø5 × L4 mm` en `Z = 356`).
- **Unión de alas**: **`FP02`** Placas raíz fuselaje (2× PLA, con ventanas para los cajetines de `AP01`).
- **Cierre de tapa**: **`FP04`** Pletina frontal, **`FP05`** Lengüeta trasera, **`FP06`** Caja guía y **`FP07`** Pestillo deslizante con muelle `Ø4,5 × 20 mm`.
- **Fijación del morro**: **`FP08`** Soportes inserto M3 autocentrados en esquina a 45° (2× PLA, insertos térmicos de latón `M3 × Ø5 × L4 mm`) + **`FP09`** Refuerzos cónicos interiores (2× PLA).
- **Sistema FPV DJI**: **`FP10`** Trineo FPV unificado, **`FP11`** Rejilla superior, **`FP12`** Orejeta M2, **`FP13`** Tapa frontal aerodinámica cámara, **`FP14A/B`** Vainas antenas a 45° y **`FP15`** Pestaña delantera.
- **Bandejas internas**: **`FP16`** Bandeja Matek F405-Wing V2 (4× M2 desde abajo + 2 clips elásticos desmontables desde arriba en los rebajes `FP08`) y **`FP17`** Bandeja batería aligerada (5 aberturas, 2 túneles velcro `20 mm`, tope delantero anti-impacto).
- **GPS**: **`FP18`** Soporte GPS GEP-M10-DQ en **TPU** adaptado a 4× tornillos M2.

---

## 3. Reglas CAD verificadas en todas las piezas v3

- **Un solo contorno continuo por capa (`wires == 1`)** en todas las piezas LW-PLA (`F01`–`F05`, `A01`, `A02`, `A04`–`A07`).
- **Ligamento mínimo `0,70 – 0,85 mm`** entre costillas internas y piel exterior (evita cierre de celdas y pinch-off).
- **Voladizo máximo `≤ 45°`**: toda costilla o cavidad nace apoyada en la cama, sobre otra costilla o en rampa progresiva a 45°.
- **Tornillería directa sin insertos donde procede**: pozos romboidales de `1,45 × 1,45 mm` con cuña triangular a 45° en `A02` (tapas servo) y `F01` (soporte GPS TPU).
- **Insertos térmicos unificados**: solo 4 insertos en todo el avión, todos de latón **`M3 × Ø5 × L4 mm`** (`Ø4,30 mm`), en `FP01` (2×) y `FP08` (2×).
