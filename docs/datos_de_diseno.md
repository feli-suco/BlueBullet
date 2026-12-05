# Blue Bullet v3 — Datos de Diseño y Centro de Gravedad

Última actualización: **03/12/2026** (Versión definitiva v3). Todas las cotas están en **milímetros** salvo indicación contraria.

---

## 1. Sistema de coordenadas (Fusion 360)

- **Eje `Z`**: longitudinal, positivo hacia el morro (`Z = 332` cola → `Z = 744,8` morro).
- **Eje `Y`**: vertical, positivo hacia arriba (suelo de bahía en `Y = 200,0`).
- **Eje `X`**: envergadura; plano central de simetría en **`X = 38,38 mm`**.
- **Convención `IZQ` / `DER` en nombres de STL (estándar aeronáutico)**: mirando el avión **desde atrás en sentido de vuelo** (hacia `+Z`, con `+Y` arriba), **`IZQ`** (babor) corresponde a **`X > 38,38 mm`** y **`DER`** (estribor) corresponde a **`X < 38,38 mm`**. Todas las piezas simétricas vienen ya orientadas en espejo listas para imprimir.

---

## 2. Dimensiones generales y aerodinámica

| Parámetro | Valor |
|---|---|
| **Longitud del fuselaje** | `412,8 mm` (`Z = 332,0 → 744,8 mm`, sin hélice) |
| **Ancho del fuselaje entre raíces** | `215,2 mm` (`X = −69,25 → +146,00 mm`) |
| **Envergadura** | `1.078 mm` entre puntas de ala · **`1.205 mm`** con winglets |
| **Perfil alar** | `MH60` (12 %, reflex autotrimado; borde de fuga engrosado a **`1,15 mm`** en `A01`, `A04`, `A05` y `A06`) |
| **Cuerda de raíz** | `257,9 mm` (borde de fuga `Z = 363,7` → borde de ataque `Z = 621,6`) |
| **Superficie alar proyectada** | `~22 dm²` (alas `17,1 dm²` + centro fuselaje `~5 dm²`; winglets aparte `78 cm²` c/u) |
| **Alargamiento** | `~5,3` |
| **Cuerda Media Aerodinámica (MAC)** | `209,6 mm` (borde de ataque en `Z = 538,0`) |
| **Punto Neutro (NP)** | **`Z = 485,6 mm`** |
| **Margen estático objetivo** | **4 % – 7 % MAC** → **CG objetivo: `Z = 494,0 – 500,3 mm`** (`38 – 44 mm` por delante de la junta `F01–F02` en `Z = 456`) |

---

## 3. Reparto longitudinal por zonas (de cola a morro)

| Zona / Componente | `Z` (mm) | `Y` (mm) | Detalles constructivos v3 |
|---|---|---|---|
| **Motor y hélice (*pusher*)** | `309 – 341` | Centro `216,4` | Motor 2207.5 atornillado a `FP01` (`Z = 332,0`), hélice 6×4 a ~12 mm detrás de la cola |
| **Bancada motor (`FP01`, PETG)** | `332,0 – 362,0` | `200,3 – 234,6` | Aligerada (`9,39 cm³`, `11,4 g` PETG, `0` soportes): cara motor `3,5 mm` con 2 ranuras refrigeración, paredes `1,8 mm` con 6 ventanas 45°, ventana cables 45° (`Z_bed = 12,5 mm`), brida aerodinámica a ras de `F01` con orejas vaciadas y 2 insertos térmicos de latón `M3 × Ø5 × L4 mm` en `Z = 356` arriba/abajo |
| **Anillo 1 – Cola (`F01`, LW-PLA)** | `334,6 – 461,5` | `190,9 – 247,1` | Exterior liso a ras en `Z = 461,5` con **hembra `5,5 mm` para camisa `FP19`**, **túneles guía cerrados continuos `Ø8` carbono (`Z = 425`) y pasacables servo (`Z = 406,6`)**, 7+7 costillas + 5 costillas sobre nicho `FP05`, túnel `Ø32` (`Y = 217,6`), `~41,9 g` |
| **Camisa unión `F01–F02` (`FP19`, PLA)** | `456,0 – 467,0` | `190,8 – 240,3` | Camisa continua en U (`1,00 mm` pared maciza, `4,7 g` PLA, `0` soportes): solapa `5,5 mm` en `F01` + `5,5 mm` en `F02` con `0,15 mm` de holgura perimetral (`0,000000 cm³` colisión) |
| **GPS (`FP18` TPU + `GEP-M10-DQ`)** | `415 – 445` | `240,0 – 254,8` | 4 pozos romboidales M2 en `F01` (`X = 25,38 / 51,38`, `Z = 418,02 / 442,29`) + 2 costillas de refuerzo + conducto pasacables (`Z = 406,0`) |
| **Larguero carbono (`C01`)** | **`Z = 425,0`** | **`Y = 217,89`** | Tubo `Ø8 mm` continuo de ala a ala (`X = −369,6 → +446,4 mm`) |
| **Anillo 2 – Centro (`F02`, LW-PLA)** | `461,5 – 560,5` | `185,3 – 251,0` | Bahía plana `Y = 200`, celosía continua zigzag `±35°` soldada nodo a nodo y a las paredes de bahía (`5` panza + `5+5` mejillas, `0,76–0,79 mm`, `maxOv = 0,43 mm`), **hembra trasera limpia `6 mm` para `FP19`** + **cuello macho delantero 360°** (`0,60 mm` hacia `F03`), ancho suelo `63 mm` (`X = 6,9..69,9`), paredes interiores `71 mm` (`X = 2,9..73,9`), abertura tapa `64 mm` |
| **Lengüeta trasera tapa (`FP05`)** | `452,5 – 474,0` | `234,5 – 245,5` | Encaja con **`0,25 mm` de ajuste firme** bajo el techo del nicho `F01` (`Y = 238,0`, lengüeta `3,25 mm` + chaflán `45°`) |
| **Bandeja batería (`FP17`, PLA)** | `480,0 – 598,0` | `205,1 – 214,1` | Apoyada de raíl a raíl (`70,2 mm` ancho), `5,1 mm` libres debajo para velcros/cables, 5 aberturas, carril ESC integrado, tope delantero |
| **Batería LiPo 4S 1500 mAh** | `~518 – 595` *(corredera 40 mm)* | `207,6 – 242,1` | `77 × 40,5 × 34,5 mm` (~183 g, `5–9 mm` libres bajo tapa `F05`). Permite ajustar CG a lo largo de `FP17` |
| **ESC 50 A (de pie, lado izq.)** | `~500 – 573` | `207,6 – 235,6` | Carril integrado en `FP17` (`X = 58,1..70,1`, libre bajo el labio superior `X = 70,4` y tapa `F05`) |
| **Anillo 3 – Delantero (`F03`, LW-PLA)** | `555,0 – 666,5` | `182,6 – 252,7` | Cuello delantero liso (sin marca exterior), celosía continua zigzag `±34°` soldada nodo a nodo y a las paredes de bahía (`5` panza + `5+5` mejillas, `0,76–0,79 mm`, `maxOv = 0,46 mm`), bolsillos laterales `FP08` (`Y = 211,8..220,2`, `Z = 630,7..666,5`), rampa suelo delantera `Z = 660,3..666,5` |
| **Bandeja Matek (`FP16`, PLA)** | `602,0 – 659,7` | `200,2 – 228,5` | 4 taladros M2 desde abajo (`30,5 × 30,5 mm`, `Z = 610,25 / 640,75`), clips elásticos anclados en los rebajes `FP08` |
| **Tapa superior (`F05`) + pestillo (`FP06`/`FP07`)** | `461,8 – 659,6` | `234,4 – 259,6` | 13 costillas verticales de techo (`72–90°`) + 6 horizontales de falda (`90°` con retirada a 45°), ranura estrecha `0,04 mm` y ligamento `0,74 mm` (`maxOv = 0,38 mm`, 0 fallos de `0,42` a `0,50 mm`); pestillo deslizante con muelle `Ø4,5 × 20 mm` (hilo `0,4 mm`), entra `4,8 mm` en `FP04` |
| **Pletina frontal tapa (`FP04`)** | `660,0 – 667,9` | `231,2 – 254,5` | Ventana superior de cierre para `FP07` |
| **Soportes morro (`FP08` + `FP09`)** | `651,0 – 667,4` | `211,8 – 220,2` | 2× insertos térmicos de latón `M3 × Ø5 × L4 mm` autocentrados en `F03` + conos de apoyo en `F04` |
| **Morro desmontable (`F04`) + FPV (`FP10`–`FP15`)** | `660,0 – 744,8` | `182,8 – 261,0` | Trineo unificado DJI O4 Pro (`FP10`), tapa frontal cámara (`FP13`), rejilla superior ventilación y vainas 45° (`FP11`/`FP12`/`FP14`/`FP15`) |

---

## 4. Alas, Servos y Mandos

- **División alar**: tramo raíz **`A01`** (`X = −69,25 → −315,4 mm`) + tramo punta **`A02`** (`X = −315,4 → −561,6 mm`), con placa raíz **`AP01`** (2 tuercas M3 en `Z = 440` y `Z = 600`) atornillada a **`FP02`**.
- **Servo `MG90S` y tapa `AP05` (PLA)**: montado en `A02` con eje de salida en `X = −360,3 mm, Z = 350,3 mm`, atornillada con 4× M2 directos a los 4 pozos romboidales de `A02`.
- **Elevones (`A04` + `A05`), patilla `AP04` y cuñas de bisagra `AP06`/`AP07` (PLA)**:
  - Bisagra articulada con 3 pernos de carbono **`C02` (`Ø2,3 × 15 mm`)** por lado en taladros ampliados a **`Ø2,55 mm`** (encaje suave con CA en LW-PLA a `0,45 mm`) + clip central **`AP02`**.
  - Unión `A04` ↔ `A05` mediante **macho hueco aerodinámico cerrado de `5,80 mm`** en `A05` (`inset = 0,68 mm`, sección cajón `~4,3 × 20 mm` con costilla interna) entrando en la **hembra abierta de `6,60 mm`** en la base de `A04` (`Bottom = 0`), más **costillado denso `±45°` paso `20 mm`** (`LIG = 0,70 mm`) en ambas mitades.
  - En **`A01`**, el cono del perno interior nace embutido en la costilla diagonal piel a piel (`X = −307,09 mm`) y queda reforzado por detrás con la cuña de PLA **`AP06`** (`10 mm` de hondo, a ras de `X = −315,40 mm`). En **`A06`**, la bisagra exterior queda reforzada por detrás con la cuña de PLA **`AP07`** (`8 mm` de hondo, a ras de `X = −561,60 mm`).
  - Patilla **`AP04`** pegada en el rebaje a 45° de `A04` (`X = −360,30 mm`), agujero único `Ø1,60 mm` en `Y = 205,0, Z = 303,6 mm` (brazo de palanca `14,8 mm`, relación 1:1, varilla horizontal **`L = 46,4 mm`**).
- **Winglets (`A06` + `A07`)**: unión `A02` ↔ `A06` **100 % machihembrada en plano horizontal** (macho hueco de `3,60 mm` con `inset = 0,65 mm` en `A02`, hembra abierta en la base de `A06` impresa con `Bottom = 0`, sin `AP03`); las 7 costillas delanteras de `A06` arrancan en **doble rampa simétrica a 45° desde ambas pieles** a partir de `Z = 4,20 mm` soldándose en el plano medio (`LIG = 0,70 mm`); unión `A06` ↔ `A07` en corte plano a tope a 45° (`t = 0,00 mm`) alineada con **2 pines de carbono `Ø2,3 × 12 mm`** (`Z = 252` y `290 mm`, conos elípticos en `A06`, pozos verticales en `A07`), ambos winglets con costillas piel a piel a **`LIG = 0,70 mm`**.

---

## 5. Sensibilidad del Centro de Gravedad (CG)

Con **NP en `Z = 485,6 mm`** y **MAC = `209,6 mm`**:
- **Margen estático recomendado**: **4 % (`Z = 494,0 mm`) a 7 % (`Z = 500,3 mm`)**.
- **Ajuste con la batería 4S (183 g)** sobre la bandeja `FP17` (`40 mm` de recorrido libre):
  - Cada **`10 mm`** que desplazas la batería adelante/atrás mueve el CG **`~1,8 mm` (~`0,9 %` de margen estático)**.
- **Vuelos de prueba sin sistema FPV DJI** (~`36 g` menos en el morro `Z ≈ 705`): requerirán ~`25–30 g` de lastre provisional en la punta del morro para mantener el CG en el `5–6 %`.
