🌐 **Idioma / Language:** **Español** | [English](en/FUSELAGE_V3_PLAN.md)

# Arquitectura Definitiva — Fuselaje Blue Bullet v3

Última actualización: **17/12/2026** (Versión definitiva v3 reforzada y validada en OrcaSlicer *Arachne* y *Classic*).

---

## 1. Filosofía de diseño v3

Respecto al fuselaje v1 (en mitades izquierda/derecha `A/A'`, `B/B'`, con imanes de neodimio y modificadores `R100/S3/S4`), el **fuselaje v3** está diseñado desde cero para **impresión continua en modo espiral real (0 % relleno, 1 pared, 0 soportes, 0 modificadores)**:

- **División transversal en 3 anillos cerrados + morro desmontable + tapa superior**: cada anillo se imprime de pie a lo largo del eje `Z`, de modo que cada capa es un único bucle continuo cerrado (`wires == 1`).
- **Uniones macho/hembra a 45°**: solapes de `5,5 mm` con transición progresiva a 45° que centran automáticamente los anillos sin necesidad de pasadores.
- **Cero imanes**: sustituidos por cierre mecánico seguro (pestillo con muelle en la tapa y unión desmontable del morro por anillos de PLA `FP20` + `FP21` con 4 tornillos axiales `M3 × 10 mm`).
- **Cero varilla antigiro Ø6**: la alineación de las alas desmontables se realiza mediante el larguero principal `C01` (`Ø8 mm` en `Z = 425`) combinado con las placas de raíz `FP02`/`AP01` y 2 tornillos M3 por ala (`Z = 440` y `Z = 600`).

---

## 2. Desglose de componentes del fuselaje v3

### Estructura LW-PLA (`01A`)
1. **`F01. Fuselaje Anillo 1 - Cola` (`Z = 334,6 → 461,5`)**:
   - Impreso boca abajo (cara delantera en la cama) para que el ahusamiento de la cola y el borde de fuga de los tocones sean 100 % autoportantes.
   - Enrase integrado de la tapa (elimina la antigua pieza `FP03`), hembra `5,5 mm` para camisa `FP19`, túnel central `Ø32`, túneles cerrados de carbono `Ø8` (`Z = 425`) y pasacables de servo (`Z = 406,6`), **costillado reforzado cruzado `8+8` delante y `8+8` detrás** cerrando la zona del cable servo, paredes de abrazo de bancada (`X = XC ± 21`), **4 pozos romboidales M2 + 2 costillas de refuerzo (`X = XC ± 13`) + pasacables interno con membrana `0,85 mm`** para el GPS.
2. **`F02. Fuselaje Anillo 2 - Centro` (`Z = 461,5 → 560,5`)**:
   - Bahía electrónica despejada (`Y = 200`, `63 mm` suelo plano, `71 mm` entre paredes), hembra trasera para `FP19`, cuello macho delantero hacia `F03`, escalón superior de asiento de tapa y celosía zigzag en panza y tocones.
3. **`F03. Fuselaje Anillo 3 - Delantero` (`Z = 555,0 → 660,0`)**:
   - Continuación de la bahía, **cuello macho exterior de `5 mm` (`Z = 655..660`) para el collar `FP20`** que permite imprimir toda la celosía densa (panza, tocones y muro escalera) desde **Capa 1 sin cortar nada con cúter**, y muescas laterales (`Y = 211,8..220,4`, `Z = 636,5..654,8`) para los clips elásticos de la bandeja Matek `FP16`.
4. **`F04. Morro desmontable` (`Z = 668,5 → 739,5`)**:
   - **Cuello macho exterior de `5 mm` (`Z = 668,5..673,5`) para el collar `FP21`** + **costillado monocasco 360° completo desde Capa 1 sin ningún hueco** rodeando estrictamente el trineo DJI O4 Pro (`FP10`) y la abertura superior de la rejilla `FP11`.
5. **`F05. Tapa bahía superior` (`Z = 461,8 → 659,6`)**:
   - Base 100 % plana en cama, 13 costillas verticales de techo + 6 horizontales de falda y ranura superior para el botón del pestillo `FP07`.

### Piezas Auxiliares (`01B` — PETG, PLA y TPU)
- **Propulsión**: **`FP01`** Bancada motor aligerada (PETG, cara plana en `Z = 332`, 2 insertos térmicos de latón `M3 × Ø5 × L4 mm` en `Z = 356`).
- **Unión de alas**: **`FP02`** Placas raíz fuselaje (2× PLA, con ventanas para los cajetines de `AP01`).
- **Unión `F01–F02`**: **`FP19`** Camisa machihembrada 360° en PLA (`5,5 mm` en `F01` + `5,5 mm` en `F02`).
- **Unión morro desmontable y cierre frontal tapa**: **`FP20`** Anillo collar exterior en `F03` (brida `2,5 mm` + collar `5 mm`, 4 taladros pasantes M3 y ranura integrada para `FP07`) + **`FP21`** Anillo collar exterior en `F04` (brida `6,0 mm` enrasada + collar `5 mm`, 4 alojamientos anti-arrancamiento M3, bolsa ciega `FP07` y **orejeta rosca M2 integrada para `FP11`**). Sustituyen íntegramente a las antiguas `FP04`, `FP08`, `FP09` y `FP12`.
- **Cierre de tapa**: **`FP05`** Lengüeta trasera, **`FP06`** Caja guía y **`FP07`** Pestillo deslizante con muelle `Ø4,5 × 20 mm`.
- **Sistema FPV DJI**: **`FP10`** Trineo FPV unificado, **`FP11`** Rejilla superior (atornillada atrás a la orejeta M2 de `FP21`), **`FP13`** Tapa frontal aerodinámica cámara, **`FP14A/B`** Vainas antenas a 45° y **`FP15`** Pestaña delantera.
- **Bandejas internas**: **`FP16`** Bandeja Matek F405-Wing V2 aligerada (4× M2 desde abajo + 2 clips elásticos desmontables desde arriba en las muescas de `F03`) y **`FP17`** Bandeja batería aligerada (5 aberturas, 2 túneles velcro `20 mm`, tope delantero anti-impacto).
- **GPS**: **`FP18`** Soporte GPS GEP-M10-DQ en **TPU** adaptado a 4× tornillos M2.

---

## 3. Reglas CAD verificadas en todas las piezas v3

- **Un solo contorno continuo por capa (`wires == 1`)** en todas las piezas LW-PLA (`F01`–`F05`, `A01`, `A02`, `A04`–`A07`).
- **Ligamento mínimo `0,70 – 0,85 mm`** entre costillas internas y piel exterior (evita cierre de celdas y pinch-off).
- **Voladizo máximo `≤ 45°`**: toda costilla o cavidad nace apoyada en la cama, sobre otra costilla o en rampa progresiva a 45°.
- **Tornillería directa sin insertos donde procede**: pozos romboidales de `1,45 × 1,45 mm` con cuña triangular a 45° en `A02` (tapas servo) y `F01` (soporte GPS TPU).
- **Insertos térmicos unificados**: 6 insertos en todo el avión, todos de latón **`M3 × Ø5 × L4 mm`** (`Ø4,30 mm`), en `FP01` (2×) y `FP21` (4×).
