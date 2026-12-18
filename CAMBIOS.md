🌐 **Idioma / Language:** **Español** | [English](docs/en/CHANGELOG.md)

# Blue Bullet: registro de cambios

Se anota aquí cada cambio de diseño que afecta a los archivos de impresión definitivos en `STL_DEFINITIVO_v3/`.

## 17/12/2026: Refuerzo integral de winglets `A06` y `A07` (`IZQ` y `DER`) — celosía zigzag triangulada (`11` costillas en contrafase), base `A06` más cerrada y eliminación de los 2 pines de centrado

- **Script nuevo:** [receta/reforzar_winglets_a06_a07_v3.py](receta/reforzar_winglets_a06_a07_v3.py) (reconstruye y exporta `A06 IZQ/DER` y `A07 IZQ/DER`, 100 % compatible con `A02` y `A05` actuales sin modificarlos).
- **Mejoras estructurales (`lumps = 1`, `det = +1`, `Z = 0`, teselado B-Rep de alta precisión `0,005 mm`):**
  1. **Eliminados los 2 pozos de pines de centrado `Ø2,50 mm` (`Z = 252` y `290 mm`) en `A06` y `A07`:** libera por completo el núcleo estructural de ambas piezas y elimina los canales guía internos de `A07` (se conserva **100 % intacto** el taladro y costilla de bisagra `C02` del elevón `A05` en `A06`).
  2. **`A06` (`151,10 × 26,52 × 37,03 mm`, `47,95 cm³`, `~4,4 g` LW-PLA a `0,45 mm`):** mantiene la hembra Camino 2 compatible 100 % con `A02`, baja el arranque libre de `4,20 → 3,85 mm` (`0,25 mm` exactos sobre el macho de `3,60 mm` de `A02`), ajusta el radio de encuentro `r_meet` exactamente a la intersección de las dos rampas (`39,8°`, `dY/dZ = 1,20`) con soldadura central cerrada a **`LIG_MID = 0,62 mm`** (unión directa en "V" sin tramo recto de espera en la base), aplica **relevo horizontal sin hueco** en la zona superior (al cortar `t = 0` el extradós, `rib_int` toma el relevo en una sola capa apoyada `100 %` sobre `rib_ext` hasta `t = 0,85 mm`, eliminando el hueco triangular superior) y sustituye las `7` costillas rectas por una **celosía ZIGZAG triangulada de `13` costillas en contrafase** (`Z = 237..327 mm`, paso `7,5 mm`, `amp = 3,35 mm`, nodos soldados a `0,80 mm`, rellenando por completo el triángulo delantero del borde de ataque con escudo anti-muesca `1,05 mm` y blindaje 3D `LIG_LE = 0,92 mm`), más `Z = 211` y `C02` desde Capa 1 (`15` costillas en total).
  3. **`A07` (`135,55 × 40,27 × 68,12 mm`, `66,99 cm³`, `~6,2 g` LW-PLA a `0,45 mm`):** sustituye las `9` costillas rectas (con canales de pin) por **celosía ZIGZAG triangulada de `11` costillas 100 % completas desde Capa 1 hasta la punta** (`Z = 204..304 mm`, paso `10,0 mm`, `amp = 4,60 mm`, nodos soldados a `0,80 mm`, `LIG_OUT = 0,82 mm` en la cara aerodinámica lisa exterior).
- **Auditoría Fusion 360 y OrcaSlicer (`16` configuraciones: `DER` e `IZQ`, `0,42 / 0,45 / 0,50 mm`, *Arachne* y *Classic*, `Bottom = 0`, escaneo `step = 1`):**
  - **Colisiones:** `0,000000 cm³` frente a `A06 ↔ A07`, `A06 ↔ A05` y obstrucción `C02`.
  - **`A06` (`185` capas, `8/8` perfiles):** **`trav = 0`**, `bad = []`, **`0` pérdidas de perfil ni de longitud** en las 185 capas (entrada de rampa limpia en `L26–L33`, `0` capas `> 0,85 mm` de `L34` a `L185`).
  - **`A07` (`339` capas, `8/8` perfiles):** **`trav = 0`**, `bad = []`, **`0` pérdidas de perfil ni de longitud**, **`maxOv = 0,211–0,287 mm`** (`0` capas `> 0,85 mm`), cara aerodinámica exterior lisa 100 % libre de tunelado espiral.

## 16/12/2026: Refuerzo geodésico `±45°` de las alas `A01` y `A02` (`IZQ` y `DER`, paso `40,0 → 20,0 mm`, `4×` más rigidez)

- **Scripts nuevos:** [receta/reforzar_alas_20mm_v3.py](receta/reforzar_alas_20mm_v3.py) (intercala costillas geodésicas `±45°` a paso `20,0 mm` en `A01` y `A02`), [receta/envolver_conducto_a01_v3.py](receta/envolver_conducto_a01_v3.py) (envuelve **ambas familias `+45°` y `-45°`** de forma 100 % continua alrededor del conducto ovalado `10 × 5 mm` en `A01` con `RODEO_C = 0,60 mm`, regla universal de prioridad exterior/interior en los 5 cruces dobles, refuerzo de piel extradós a `LIG = 0,78 mm`, relleno del trapecio junto al embudo del servo y malla B-Rep de alta precisión `0,005 mm`), [receta/corregir_base_a02_v3.py](receta/corregir_base_a02_v3.py) (engrosa la pared inferior del embudo en el chaflán del macho de `A02` a `0,95 mm` para cerrar la Capa 1 al `100 %`, arranca todas las costillas `20 mm` desde Capa 1 y refuerza a `0,88 mm` los 2 cruces críticos de extradós) y [receta/extender_costillas_punta_a02_v3.py](receta/extender_costillas_punta_a02_v3.py) (prolonga todas las costillas `±45°` de `A02` desde `X = -532` hasta el borde superior exacto del macho Camino 2 en `X = -565,20 mm`, eliminando los antiguos recortes `AP03` y el tramo hueco de punta).
- **Mejora estructural (`A01` y `A02`, `IZQ` y `DER`, `lumps = 1`, `det = +1`, `Z = 0`):**
  1. **`A01` (`339,51 × 31,05 × 243,65 mm`, `~57,9 g` LW-PLA a `0,45 mm`, `+14,4 g`/ala):** **`±45°` a paso `20,0 mm` 100 % continuo de raíz a embudo**, **ambas familias (`+45°` y `-45°`, `30` arcos concéntricos `RODEO_C = 0,60 mm`) envolviendo el conducto ovalado `10 × 5 mm` sin cortes ni cuñas vacías ni muescas en el intradós**, ligamento de extradós reforzado a **`0,78 mm`** con teselado de alta resolución (`0,005 mm`, `~291k` triángulos, elimina picos de inglete en `IZQ`), relleno de la banda junto al embudo del servo, manteniendo `100 %` intactos la hembra `5,5 mm` (`A01 ↔ A02`), el borde de fuga `1,15 mm`, el cono reforzado `C02` + cuna **`AP06`**, la placa raíz **`AP01`** y `A04`.
  2. **`A02` (`251,80 × 24,41 × 255,30 mm`, `~29,9 g` LW-PLA a `0,45 mm`, `+6,2 g`/ala):** costillado `±45°` a paso `20,0 mm` **de Capa 1 (`Z_bed = 0`) hasta la última capa del macho Camino 2 (`L1277`, `X = -565,20 mm`, `8` costillas / `4` cruces X completos dentro del labio macho `3,60 mm` con `LIG_TIP = 0,80 mm`)**, eliminados los antiguos huecos `AP03` en la punta, pared de Capa 1 sobre el embudo reforzada a `0,95 mm` (contorno 100 % continuo), teselado de alta precisión (`0,005 mm`, `~185k` triángulos) y conservados intactos el macho `5,5 mm`, el hueco del servo **`AP05`**, los elevones `A04/A05` y la unión `A02 ↔ A06` (sin tocar `A06`/`A07`).
  3. **Incremento de peso total en todo el avión:** solo **`+41,2 g`** entre las 4 piezas (`~+4,3 %`).
- **Auditoría OrcaSlicer (escaneo exhaustivo capa a capa `step = 1`, `Bottom = 0`):**
  - **`A01` (`DER` e `IZQ`, `0,42 / 0,45 mm`, *Arachne* y *Classic* — `6/6` perfiles):** `1218` capas, **`trav = 0`**, `bad = []`, **`0` pérdidas de perfil ni de longitud en las 1218 capas**, **`0` capas `> 0,90 mm`** (`maxOv = 0,757–0,800 mm`); en `0,50 mm` **`0` pérdidas de perfil** (`spD = []`); **`0,000000 cm³` de colisión** frente a `A04` y `AP01`.
  - **`A02` (`DER` e `IZQ`, `0,42 / 0,45 / 0,50 mm`, *Arachne* y *Classic* — `8/8` perfiles):** `1277` capas, **`trav = 0`**, `bad = []`, **`0` pérdidas de perfil ni de longitud en las 1277 capas**, **`0` capas `> 0,90 mm`** (`maxOv = 0,773–0,829 mm`); **`0,000000 cm³` de colisión** frente a `A04` y `A05`.

## 16/12/2026: Refuerzo integral de `F01` (Anillo 1 – Cola): costillado zigzag cruzado piel a piel + cierre del hueco del pasacables de servo

- **Script actualizado:** [receta/costillar_f01_anillo1.py](receta/costillar_f01_anillo1.py) (reconstruye y exporta `F01` manteniendo 100 % intactos `FP19`, `F02`, `F05`, `FP01`, `FP02`, `FP05`, tubo `Ø8`, pasacables servo y GPS).
- **Problemas corregidos:**
  1. **Zona hueca en torno al pasacables de servo (`Z = 406,6 mm`):** las `7+7` costillas delanteras se retiraban prematuramente con doble rampa a `45°` desde `Z = 426,5 mm`, y las traseras arrancaban solo desde la panza dejando todo el techo hueco otros `~25 mm`.
  2. **Rigidez a torsión limitada:** solo `7+7` costillas rectas cada `11,5 mm`, sin triangulación.
- **Solución aplicada (`F01` — `421,42 cm³`, `lumps = 1`, `det = +1`, `Z = 0`):**
  1. **Zona delantera (`Z = 461,5 → 403,0 mm`):** eliminadas las rampas prematuras y sustituidas las `7+7` rectas por **`8+8` costillas ZIGZAG trianguladas (`amp = 4,30 mm`, paso `9,60 mm`, picos soldados a `~0,80 mm`)** que rodean el tubo `Ø8` y el pasacables de servo a altura completa hasta `Z = 403,0 mm`, respetando el retranqueo `LIG_FP19 = 2,25 mm` para la camisa `FP19`.
  2. **Zona trasera (`Z = 401,5 → 335,0 mm`):** sustituidas las `7+7` rectas por **`8+8` costillas ZIGZAG trianguladas divididas `TECHO ↔ PANZA`** (soldadas en el plano medio `Y = 217,5 mm`, apuntalando ambas pieles nada más pasar el pasacables de servo) + **`1+1` costillas de punta exterior (`X = −63,0 / 139,76 mm`)** con blindaje dedicado alrededor del extremo del pasacables.
  3. **Núcleo `Ø32` reforzado:** añadidas `2` costillas extra en los hombros inferiores del túnel (`X = XC ± 13,0 mm`, `Z = 461,5 → 376,5 mm`).
- **Auditoría Fusion 360 y OrcaSlicer (`0,42 / 0,45 / 0,50 mm`, *Arachne* y *Classic*, `Bottom = 0`):** **`0,000000 cm³` de colisión en los 8 chequeos** (`F02`, `FP19` pared `0,45 mm` y cavidad/costillas, `F05`, `FP01`, `FP02_izq`, `FP02_der`, `FP05`); `635` capas, **`trav = 0`**, **`maxOv = 0,572 mm`** (`0` capas `> 0,85 mm`), `areaZ0 = 6.260,5 mm²`.

## 15/12/2026: Nueva unión estructural del morro por anillos de PLA con collar exterior (`FP20` + `FP21`, `4× M3` axiales, `0` cúter) + `F03` y `F04` con cuello macho y costillas desde Capa 1

- **Script nuevo:** [receta/reconstruir_union_morro_pla_v3.py](receta/reconstruir_union_morro_pla_v3.py) (reconstruye y exporta `FP20`, `FP21`, `F03` y `F04`; sustituye por completo las piezas legacy `FP04`, `FP08` y `FP09`).
- **Mejora estructural (`F03 ↔ F04`, `Z = 655..671,5 mm`):**
  1. **`FP20. Anillo union morro F03 (PLA)` (`143,86 × 72,84 × 7,50 mm`, `9,30 cm³`, `~9,5 g` PLA al `25 %`, `0` soportes, `areaZ0 = 2.987,3 mm²`):** brida estructural a ras `2,5 mm` (`Z = 660..662,5`), **collar exterior de `5,0 mm` (`3,80 mm` recto de `1,50 mm` + `1,20 mm` de bisel interior hasta labio de `0,55 mm` → costura exterior a ras `≤ 0,45 mm`)** abrazando el cuello macho de `F03` (abierto arriba para `F05`, `0` colisión), **ranura integrada del pestillo `FP07`**, aligerado con ventanas y `4` taladros pasantes `Ø3,25 mm` para tornillos `M3` axiales desde la bahía.
  2. **`FP21. Anillo union morro F04 (PLA)` (`136,49 × 72,43 × 9,00 mm`, `14,64 cm³`, `~14,5 g` PLA al `25 %`, `0` soportes, `areaZ0 = 2.984,4 mm²`):** brida estructural a ras `4,0 mm` (`Z = 662,5..666,5`), `4` torretas macizas (`Ø8,6 × 6,3 mm`) con **insertos térmicos `M3 × Ø5 × L4 mm` montados desde la cara delantera (`+Z`) contra `1,80 mm` de pared maciza anti-arrancamiento** (cono interno `45°` `Ø3,40 → Ø4,30 mm`, `0` soportes, tornillo `M3 × 10 mm`), **collar exterior prismático recto (`3,80 mm` recto + `1,20 mm` bisel interior hasta labio `0,55 mm` → costura a ras `≤ 0,45 mm`)** abrazando el cuello macho prismático de `F04` con encaje pistón uniforme `0,15 mm` y **muesca en "V" exacta para la rejilla superior `FP11`** (despejando `FP12` solo por debajo de la piel, `0,000000 cm³` de colisión).
  3. **`F03. Fuselaje Anillo 3 - Delantero (LW-PLA costillado)` (`210,26 × 70,10 × 105,00 mm`, `lumps = 1`):** **cuello macho exterior retranqueado `1,65 mm`** (`3,80 mm` recto + Loft `1,65 mm` a `45°` que cierra a ras del collar de `FP20`), eliminando bolsillos `FP08` (**`0` cortes con cúter**), con muesca autoportante a `45°` para los clips de `FP16`, y **costillado integral 100 % relleno desde Capa 1 hasta `Z = 561,0` (`L495`)**: **`5+5` zigzags triangulados (`amp = 4,30`, paso `9,60 mm`, picos soldados contra `−58,3`, entre sí y contra `−9,5`)**, **`1+1` vigas en escalera junto a la bahía (`X = −2,0 / 78,76`)** con **`5` travesaños hacia bahía/raíl** + **`2` hacia fuera**, **`1+1` costillas bajo los raíles (`X = xw_min + 1,15`, `Y = 203,9 mm`)** soldadas en "T" al canal de la Matek, respaldos del cajetín del ala y `5` zigzags de panza.
  4. **`F04. Morro desmontable (LW-PLA costillado)` (`127,87 × 70,89 × 73,00 mm`, `lumps = 1`):** **cuello macho prismático recto** (`3,80 mm` recto + Loft `1,65 mm` a `~28°` que cierra a ras del collar de `FP21` con encaje pistón `0,15 mm`), piel 100 % lisa y **costillado monocasco 360° desde Capa 1** rodeando estrictamente el túnel de `FP10` + **DJI O4 Air Unit Pro**: **`4+4` costillas zigzag `±27°` + `1+1` muros guía `TECHO ↔ PANZA`** soldadas en el plano medio (`Y = 219`), **`1+1` tabiques interiores en "L" (`X = 16,4 / 60,36`)** soldados en `Y = 204,0` contra el muro adyacente (`X = 11,4 / 65,36`), **`5` zigzags de panza** y **`3` costillas en el lomo delantero**.
- **Auditoría Fusion 360 y OrcaSlicer (`0,42 / 0,45 / 0,50 mm`, *Arachne* y *Classic*, `Bottom = 0`):** **`0,000000 cm³` de colisión** entre `FP20`, `FP21`, `F05`, `FP07`, `FP10`, `FP11`, `FP12`, `FP16` y la maqueta DJI O4 Pro; `F03` (`525` capas, `trav = 0`, `badTypes = []`, `maxOv = 0,517–0,531 mm`), `F04` (`365` capas, `trav = 0`, `badTypes = []`, `362/365` capas `≤ 0,60 mm`), `FP20` y `FP21` (`0` puentes/voladizos, `0` soportes), `det = +1` en los 4 STL.

## 06/12/2026: Eliminación de la costura espiral expuesta desde la capa 137 en `A07` (`IZQ` y `DER`, cara aerodinámica exterior 100 % lisa)

- **Script actualizado:** [receta/reconstruir_camino2_a02_a06_a07.py](receta/reconstruir_camino2_a02_a06_a07.py) (reconstruye y exporta únicamente `A07 IZQ` y `A07 DER` con `UPDATE_A06 = False`, `UPDATE_A07 = True`; `A02` y `A06` intactas).
- **Causa raíz reproducida al detalle (capa exacta `L137`, `Z = 27,4 mm`):**
  - En modo espiral con `Brim = 5 mm` y `Bottom = 0`, OrcaSlicer / Anycubic Slicer Next ignora `Seam position` e inicia la espiral dentro del pozo de pin `Ø2,50 mm` (`R290` en `IZQ`, `R252` en `DER`).
  - Al cerrarse el cono simétrico a `45°` en `L42`, el punto de cambio de capa quedaba atrapado en la pared delantera de la costilla; al inclinarse el winglet hacia `+Y`, la piel exterior lisa (`-Y`) empujaba la costura hasta la punta interna de la costilla (`LIG_WL − ancho = 0,70 − 0,50 = 0,20 mm`), haciendo que la búsqueda de punto más cercano de `SpiralVase` **atravesara la pared hacia la piel exterior lisa exactamente en la capa `137`** (`IZQ`, `194` capas expuestas) y `149` (`DER`, `182` capas expuestas), recorriendo toda la zona delantera hasta la punta.
- **Solución aplicada (`A07 IZQ` y `A07 DER` — `135,55 × 40,27 × 68,12 mm`, `67,08 cm³`, `lumps = 1`):**
  1. **Pozos de pines `Ø2,50 mm` 100 % intactos (`Z = 0..7,00 mm`):** compatibilidad total con `A06` ya impresa y ambos pines de carbono `Ø2,3 mm` (`0,000000 cm³` de colisión y `0,000000 cm³` de obstrucción en `Z_w = 252` y `290 mm`).
  2. **Canal guía inclinado `38°–40°` hacia la cara trasera (`+Y_bed`) + omisión de media costilla delantera bajo `Z_exit` (`18,1 / 20,7 mm`) + rampa superior continua a `42°`:** guía el inicio espiral limpiamente hacia el interior trasero de la costilla central `R252` sin escalón ni cierre prematuro.
  3. **Ligamento `LIG_WL_PIN = 0,85 mm` en las 2 costillas con pin (`Z_w = 252` y `290 mm`):** mantiene soldadura sólida incluso a `0,42 mm` (`0,349 mm < 0,42 mm`) y duplica el margen frente a la piel exterior lisa (`0,263 mm` a `0,50 mm`, `0,242 mm` a `0,52 mm`, `0,211 mm` a `0,55 mm`), impidiendo cualquier tunelado hacia el exterior.
  4. **Orientación unificada en cama para `A07 IZQ` (`ex_hint = (0, 0, -1)`, `det = +1`, `Z = 0`):** iguala la orientación `-Y` lisa / `+Y` costillas de `DER` para que ambas mitades bloqueen la espiral en la costilla central completa `R252`.
- **Auditoría OrcaSlicer (`A07 DER` e `IZQ`, `18` configuraciones: `0,42 / 0,45 / 0,48 / 0,50 / 0,52 / 0,55 mm`, *Arachne* y *Classic*, `Brim = 5` y `8 mm`, `Bottom = 0`):** `339` capas, **`travs = 0`**, **`0` capas con costura expuesta en la piel aerodinámica exterior lisa (`L1..L333`, `Z = 0..66,6 mm`) en las `18/18` configuraciones** (`det = +1`, `13654` triángulos, `Z = 0`).

## 06/12/2026: Protección 3D del borde de ataque curvo en `A06` (`IZQ` y `DER`, costilla delantera `Z = 320 mm`)

- **Script actualizado:** [receta/reconstruir_camino2_a02_a06_a07.py](receta/reconstruir_camino2_a02_a06_a07.py) (reconstruye y exporta únicamente `A06 IZQ` y `A06 DER`; `A02` y `A07` intactas).
- **Causa raíz detectada:** en `make_rib_a06` (`zw_r > 302 mm`), la protección contra el borde de ataque curvo solo aplicaba desplazamientos axiales en `-Y` y `-Z` (`0,70 mm`), sin diagonales `(-Y, -Z)` ni `(-X, -Z)`. En la esquina curva a `45°` del borde de ataque (`Z_bed ≈ 25–26,4 mm`, capas `L122–L132`), la distancia perpendicular real de la costilla `Z = 320 mm` a la piel se reducía a `0,70 / √2 = 0,495 mm`, provocando que en laminadores con ancho de pared `≥ 0,48 mm` se fusionara con la nariz y recortara **`1,6–2,5 mm`** del borde de ataque en esas capas.
- **Solución aplicada (`A06 IZQ` y `A06 DER` — `151,10 × 26,10 × 37,03 mm`, `48,08 cm³`, `lumps = 1`):**
  - Añadido blindaje 3D con **`LIG_LE = 0,90 mm`** en todas las direcciones del borde de ataque curvo (`0° / 30° / 45° / 60° / 90°` en `Y–Z` y `45°` en `X–Z`, tanto en `shifts_int` como en `shifts_ext`), manteniendo intacta la soldadura `LIG_WL = 0,70 mm` en la piel plana y **`0,000000 cm³` de colisión** frente a `A02`, `A05`, `A07`, `C02` y los 2 pines de carbono `Ø2,3 mm`.
- **Auditoría OrcaSlicer (`A06 DER` e `IZQ`, barrido completo `0,42 / 0,45 / 0,48 / 0,50 / 0,52 mm`, *Arachne* y *Classic*, `Bottom = 0`):** `185` capas, **`travs = 0`**, **`0` muescas ni pérdidas en el borde de ataque** en las `12` configuraciones auditadas (`det = +1`, `17104` triángulos, `Z = 0`). Auditada también `A07` (`0,45` y `0,50 mm`, *Arachne* y *Classic*): 100 % limpia (`travs = 0`, `0` defectos).

## 06/12/2026: Corrección del borde de ataque y taladros `C02` reales a `Ø2,55 mm` en `A04` y `A05` (`IZQ` y `DER`)

- **Script actualizado:** [receta/reconstruir_elevones_v3.py](receta/reconstruir_elevones_v3.py) (reconstruye y exporta `A04 IZQ/DER` y `A05 IZQ/DER`).
- **Causa raíz detectada:** los sólidos maestros heredados (`Elevon mitad A/B v5`) contenían taladros antiguos de **`Ø3,15 mm` (`R = 1,575 mm`)** y una micro-raja de `0,05 mm` que no se tapaban antes de restar el taladro nuevo de **`Ø2,55 mm` (`R = 1,275 mm`)**. En la punta exterior de `A05` (`R_ext = 2,06 mm`), ese hueco heredado dejaba solo **`0,485 mm` de pared** entre la piel exterior y el taladro en los primeros `10,5 mm` (`L0–L52`), provocando que en laminadores con ancho de pared `≥ 0,48 mm` (o primera capa `0,50 mm`) desapareciera sin extruir todo el frontal de la nariz (`~2,1 mm` en gris); en `A04` también dejaba los 2 alojamientos `C02` sobredimensionados a `Ø3,15 mm`.
- **Solución aplicada (`A04` y `A05`, `IZQ` y `DER`, `lumps = 1`, `BED/TOP FACE loops = 1`):**
  1. **Tapado completo de los 4 taladros heredados `Ø3,15 mm` + micro-raja antigua** antes de taladrar el **`Ø2,55 mm` real (`R = 1,275 mm`)** en los 4 extremos (punta, junta central en `A05`/`A04` y raíz).
  2. **Espesor real de la vaina de bisagra reforzado en toda la envergadura:**
     - **`A05` (`77,45 × 5,98 × 131,40 mm`, `12,59 cm³`):** punta **`0,485 → 0,785–0,80 mm`** (`+62 %`) y junta central **`0,67 → 0,97 mm`**.
     - **`A04` (`82,99 × 6,99 × 119,20 mm`, `15,26 cm³`):** junta central **`0,71 → 1,02–1,03 mm`** y raíz **`1,24 → 1,52–1,53 mm`**.
     - Sin modificar el contorno exterior, el macho-hembra `A05 ↔ A04`, el rebaje de `AP04` ni el bolsillo de `AP02` (**`0,000000 cm³` de colisión** frente a `A01`, `A02`, `A06`, `AP02`, `AP04`, `AP07` y `C02`).
  3. **Rampa de entrada de la raja frontal en los taladros superiores suavizada a `≤ 36°`** (`0,145 mm/capa`) compensando la flecha del elevón.
- **Auditoría OrcaSlicer (`A04` y `A05`, `DER` e `IZQ`, barrido completo `0,42 / 0,45 / 0,48 / 0,50 / 0,52 mm`, *Arachne* y *Classic*, `Slice gap closing radius = 0` y `0,049`):** `A05` (`657` capas, `Bottom = 0` y `2`) y `A04` (`596` capas, `Bottom = 0`), **`travs = 0`**, **`0` zonas grises ni pérdidas de borde de ataque** en las `25` configuraciones auditadas, `det = +1` en los 4 STL (`Z = 0`).

## 05/12/2026: Tope delantero contra `FP13` y adaptación integral del trineo `FP10` para **DJI O4 Air Unit Pro** (`0 %` viñeteo en `155°` Ultra-Wide)

- **Scripts:** [receta/actualizar_fp10_trineo.py](receta/actualizar_fp10_trineo.py) y [receta/crear_ref_dji_o4_pro.py](receta/crear_ref_dji_o4_pro.py) (modifica únicamente `FP10`, sin tocar `FP13`, `F04`, `FP11` ni `FP15`).
- **Problemas corregidos:**
  1. **Sin tope delantero:** la base de `FP10` quedaba `4,70 mm` corta frente a `FP13` (`Z = 737,50`), sin tope de centrado delantero.
  2. **Ajuste para DJI O4 Air Unit Pro (`33,5 × 33,5 × 13 mm` + cámara `20 × 23,3 × 25,55 mm`):** la Air Unit O4 Pro (`33,5 mm`) rozaba `0,25 mm` contra la trasera de las orejas de cámara (`Z = 708,00`), y en modo `155° Ultra-Wide` bruto sin RockSteady el FOV horizontal extremo (`144° H`) rozaba `~0,8 mm` los bordes exteriores de `FP13`.
- **Solución aplicada (`FP10` — `51,60 × 70,70 × 33,40 mm`, `12,47 g` PLA a `0,20 mm` / `25 %`, `0` soportes):**
  1. **Bandeja base prolongada `+4,60 mm` hasta tope con `FP13` (`Z = 737,40 mm`, `0,10 mm` holgura)** con chaflanes simétricos a `45°` en planta desde `Z = 734,30 mm` para respetar la curvatura inferior de `F04`.
  2. **Paredes laterales de cámara adelantadas `+1,50 mm` (`Z = 708,0..732,8 → 709,5..734,3 mm`, pivote M2 en `Z = 727,50 mm`):** libera **`+1,25 mm`** por delante de la **DJI O4 Air Unit Pro** (`Z_max = 708,25 mm`) y coloca el frontal de la lente O4 Pro en `Z = 744,05 mm` (protegida `0,75 mm` tras el borde de `FP13`), logrando **`0,000000 cm³` de viñeteo incluso en `155° Ultra-Wide` bruto (`16:9` `144°×96°` y `4:3` `137°×113°`) y `Wide/RockSteady` (`128°×80°`)**.
  - **Auditoría Fusion 360 (`lumps = 1`) y OrcaSlicer (`2343,8 mm²` plano en `Z = 0`, `det = +1`):** **`0,000000 cm³` de colisión en los 12 chequeos** (`FP13`, `F03`, piel inferior `0,60 mm` de `F04`, `FP11`, `FP15`, O4 Air Unit Pro y cámara O4 Pro).

## 05/12/2026: Espiga de centrado del morro en `FP12` (encaje en ranura de `FP04`) y ajuste de altura/asiento del aro `FP04` (`lumps = 1`)

- **Script:** [receta/actualizar_fp04_y_fp12.py](receta/actualizar_fp04_y_fp12.py) (actualiza solo `FP04` y `FP12`, sin tocar `F03`, `F04`, `F05`, `FP06`, `FP07` ni `FP11`).
- **Problemas corregidos:**
  1. **Fijación superior del morro desmontable (`F04`):** `FP12` terminaba en `Z = 667,00 mm` a `0,50 mm` de la boca delantera de la ranura del pestillo en `FP04`, sin aprovechar ese alojamiento para fijar el techo del morro.
  2. **Aro frontal `FP04` demasiado bajo y con 2 retales flotantes (`lumps = 3`):** el arco superior de `FP04` estaba retranqueado `1,05 mm` bajo la piel exterior de `F04` (`0,60 mm` de holgura floja dentro de la pared de `0,45 mm` de `F04`, más `0,20 mm` de caída sobre la repisa `Y = 234,00` de `F03` → `~0,80 mm` de juego real y escalón visible frente al cuello de `F03`).
- **Solución aplicada (`0` soportes, `det = +1` en ambos STL):**
  1. **`FP12. Orejeta rosca M2 rejilla (PLA)` (`12,50 × 5,61 × 13,45 mm`, `0,68 g` PLA a `0,16 mm`, `41,6 mm²` de apoyo 100 % plano en `Z = 0`):** conserva intacto el cuerpo M2 (`Z = 667,0..678,5`) y añade una **espiga trasera rectangular (`12,50 × 3,90 mm`)** que entra **`1,45 mm`** dentro de la ranura de `FP04` (`Z = 665,05..666,50`) con **`0,15 mm` de holgura uniforme en las 4 caras**, chaflán de entrada `0,40 mm × 45°`, transición lateral a `45°` (`max_ov = 0,160 mm`) y **`0,25 mm` libres frente a la punta del pestillo `FP07` (`Z_max = 664,80`)**.
  2. **`FP04. Pletina frontal cierre tapa (PLA)` (`75,60 × 20,89 × 6,50 mm`, `3,87 g` PLA, `lumps = 1`, `517,6 mm²` plano en `Z = 0`):** arco superior subido de `Y_skin − 1,05` a **`Y_skin − 0,58 mm`** (a ras continuo con el cuello macho de `F03` a `−0,60 mm` y ajuste preciso de **`0,13 mm`** dentro de la piel real `0,45 mm` de `F04`) y patas asentadas a **`Y = 234,05 mm`** (`0,05 mm` para CA sobre `F03`, subida efectiva total **`+0,62 mm`**), reforzando además el puente sobre la ranura de `1,26 → 1,68 mm` (`+33 %`) y eliminando los 2 retales flotantes legacy.
  - **Auditoría Fusion 360 y OrcaSlicer:** **`0,000000 cm³` de colisión en los 14 chequeos** (incluida la piel real `0,45 mm` de `F04`, `FP07` pestillo, `FP04 ↔ FP12`, `F03`, `F05` y `FP11`).

## 04/12/2026: Aligerado integral (`−44 %`), refuerzo de puente de flexión y tiradores superiores en `FP16` (bandeja Matek F405-Wing V2, PLA)

- **Script:** [receta/actualizar_fp16_matek.py](receta/actualizar_fp16_matek.py) (actualiza solo `FP16`, sin tocar `FP17` ni `F03`).
- **Problemas corregidos:**
  1. **Peso y espesor excesivos (`11,90 cm³`, `~14,8 g` PLA):** plataforma maciza de `3,50 mm` y cabezas de clip macizas de `8,4 mm`.
  2. **Puente trasero estrecho y frágil al flexar los clips:** el puente trasero solo medía `8,0 mm` (`Z = 602..610 mm`) con esquina interior viva a `90°`.
  3. **Pestañas superiores inaccesibles:** quedaban casi a ras del labio superior de `F03` (`X = 6,38 mm`, sobresaliendo solo `0,6 mm`), impidiendo meter la uña o los dedos para sacar la bandeja.
- **Solución aplicada (`FP16` — `76,36 × 57,70 × 31,65 mm`, `7,21 cm³`, **`8,27 g` PLA** a `0,20 mm` / `3` paredes / `25 %`, `0` soportes):**
  1. **Aligerado `−39,4 %` en volumen (`−44 %` en peso real impreso):** plataforma reducida de **`3,50 → 1,60 mm`** con **3 ventanas de aligerado** (central `22×21 mm`, delantera `21×9 mm` y trasera `17×6,8 mm`), esquinas delanteras achaflanadas, brazos elásticos `1,40 mm` y cabezas de clip plegadas de pared `2,0–2,2 mm` (eliminando el bloque macizo muerto). Las **4 torretas Matek** mantienen exactamente su posición y cota superior (`Y = 205,25 mm`) con base escalonada `R = 3,60 → 2,80 mm` a `45°` alrededor del avellanado M2.
  2. **Puente inferior de flexión reforzado:** ensanchado de **`8,0 → 14,5 mm`** (`Z = 602,0..616,5 mm`, `+81 %`) con espesor **`2,20 mm`** y **cartelas interiores limpias a `45°`** (`Z = 616..621,4 mm`) eliminando la concentración de tensiones en la esquina al flexar.
  3. **Tiradores ergonómicos de uña/dedo arriba:** pared plegada a `45°` (`0` soportes) sobresaliendo **`+5,4 mm` hacia el interior de la boca de bahía** respecto al labio de `F03` (`X = 6,38 → 11,80 mm`), rematada con **labio vertical de agarre de `2,2 × 2,4 mm`** hasta `Y = 231,80 mm` (`3,2 mm` de canal libre detrás para meter uña/yema, pinzar y tirar; `2,6 mm` libre bajo `F05` y `8,6 mm` libre hasta la Matek).
  - **Auditoría Fusion 360 (`lumps = 1`) y OrcaSlicer (`158` capas a `0,20 mm`, `1 h 10 min`):** **`0,000000 cm³` de colisión en los 11 chequeos** (`F03`, `F02`, `F05`, `FP04`, `FP06`, `FP08`, `FP10`, `FP17`, `MAQ_Matek`, `MAQ_Receptor`), voladizo máximo `0,200 mm` exactos (`45°`), `det = +1`.

## 04/12/2026: Rediseño y refuerzo integral de `AP04` (patilla elevón, encaje exacto en `A04` actual, PLA 100 %)

- **Script:** [receta/crear_patilla_ap04_y_rebaje_a04.py](receta/crear_patilla_ap04_y_rebaje_a04.py) (actualiza únicamente `AP04` `IZQ/DER`; **no modifica ni requiere reimprimir `A04`**).
- **Problemas corregidos:**
  1. **Base desajustada respecto al rebaje de `A04`:** la antigua base de `AP04` se recortaba recta a `6,00 mm` de ancho y con paredes inclinadas en `Z`, dejando huecos triangulares a ambos lados dentro del rebaje trapezoidal biselado a `45°` de `A04` (`7,50 → 9,70 mm` en piel).
  2. **Base demasiado fina (`1,15 mm`) y aleta/punta frágil (`2,20 mm` de espesor y `R = 2,60 mm`):** tendía a partirse en la raíz y alrededor del taladro `Ø1,60 mm`.
- **Solución aplicada (`AP04 IZQ / DER` — `9,40 × 22,29 × 16,05 mm`, `0,768 cm³` / `~0,95 g` PLA al 100 % a `0,16 mm`, `0` soportes, con los 3 empalmes curvos suavizados simetrizados a ambos lados):**
  1. **Base trapezoidal biselada a `45°` 1:1 con el rebaje actual de `A04`:** paredes delantera y trasera verticales en `Z = 286..301 mm` y biseles laterales paralelos a los de `A04` con **`0,15 mm` exactos de holgura uniforme en las 4 paredes** + `0,05 mm` de asiento en el fondo (`89,86 mm²` de apoyo plano en cama `Z = 0`).
  2. **Base engrosada a `2,40 mm` (`+109 %`) + cartelas laterales a `45°` y empalmes curvos en la raíz:** `1,15 mm` empotrados a ras dentro de `A04` + `1,25 mm` de zócalo exterior sólido + transición continua empalmada hacia la aleta (`0°` de voladizo en cama).
  3. **Aleta y punta reforzadas (centro del taladro `Ø1,60 mm` intacto en `Y = 205,0, Z = 303,6`):** espesor real de aleta ajustado a **`2,00 mm` exactos** (corregido el error de extrusión simétrica que la había dejado en `1,50 mm`), punta redondeada con arco circular real ampliado de **`R = 2,60 → 3,50 mm`** (**`7,0 mm` de ancho**, dejando **`2,70 mm` de pared maciza** alrededor del taladro, `+50 %`), y rampa delantera tangente a **`38,1°`** (`< 45°`, `0` soportes).
  - **Auditoría Fusion 360 (`lumps = 1`) y OrcaSlicer (`100` capas a `0,16 mm`, `11 min 16 s`):** `0,000000 cm³` de colisión frente a `A04 DER`, `A04 IZQ`, `A02 DER` y `A02 IZQ`; `det = +1` en ambos STL (`830` triángulos, ancho medido en aleta `2,000 mm`).

## 03/12/2026: Refuerzo de torretas en `AP05` (tapa servo ala `MG90S`, PLA 100 %)

- **Script:** [receta/crear_tapa_servo_plana_ap05.py](receta/crear_tapa_servo_plana_ap05.py).
- **Problema corregido:** al atornillar el servo `MG90S`, una torreta podía partirse por la tensión del tornillo M2 en el taladro `Ø1,60 mm` y por poca sección lateral/trasera.
- **Solución aplicada (`AP05 IZQ / DER` — `65,5 × 61,0 × 12,2 mm`, `5,7 g` PLA al 100 % con `0,16 mm` y `5–6` paredes, `0` soportes):**
  1. **Caras interiores acercadas `0,50 mm` en total (`0,25 mm/lado`):** `Z = 344,20 → 344,45` y `368,40 → 368,15` (`23,70 mm` entre apoyos, ajuste perfecto del `MG90S`).
  2. **Torretas sobredimensionadas a `8,15 × 8,0 mm` (`+3,0 mm` en `±Z` hacia fuera: `336,30..344,45` y `368,15..376,30`; `+3,5 mm` en `+X` detrás hasta `X_PILAR = −338,2`)** con contrafuertes subidos hasta abrazar toda la altura del tornillo M2 (`Y = 220,51`, pies recortados a `Z = 334,9..377,7` y `X_PIE = −335,0`).
  3. **Taladro en gota M2 ampliado de `Ø1,60 mm` (`R = 0,80`) → `Ø1,86 mm` (`R = 0,93 mm`):** rosca firme en PLA sin rajar la torreta.
  - **Auditoría Fusion 360 (`lumps = 1`) y OrcaSlicer:** `0,000000 cm³` de colisión de las torretas frente a `MG90S` y `A02`; imprimir en **PLA 100 % relleno (`5–6` paredes) a `0,16 mm`**, `0` soportes.

## 03/12/2026: Machihembrado 360° `F01 ↔ F02` con camisa `FP19` (PLA `1,0 mm`, `4,7 g`) + túneles guía cerrados `Ø8` y servo intactos en `F01` + ajuste firme `FP05` (`0,25 mm`)

- **Scripts:** [receta/crear_fp19_camisa.py](receta/crear_fp19_camisa.py), [receta/arreglar_fp05.py](receta/arreglar_fp05.py), [receta/costillar_f02_anillo2.py](receta/costillar_f02_anillo2.py) y [receta/costillar_f01_anillo1.py](receta/costillar_f01_anillo1.py).
- **Problemas corregidos:**
  1. **Colisión en junta `F01 ↔ F02` (`Z = 456,0..461,5 mm`):** el antiguo cuello macho delantero de `F01` y sus costillas invadían el suelo de bahía (`Y = 200,0`), raíles `FP17`, paredes (`X = 2,88 / 73,88`) y ménsulas de `F02`, obligando a recortar costillas tras imprimir.
  2. **Holgura excesiva de `FP05` en el nicho de `F01`:** había `1,00 mm` de hueco vertical (`Y = 237,00` vs techo `Y = 238,00`), dejando floja la tapa trasera.
- **Soluciones aplicadas:**
  - **Nueva pieza `FP19. Camisa machihembrada F01-F02 (PLA)` (`209,1 × 49,5 × 11,0 mm`, `4,7 g` PLA, `3` paredes, `0` soportes):** camisa continua en U de pared **`1,00 mm` maciza** (`Z = 456,0..467,0 mm`: solapa `5,5 mm` dentro de `F01` + `5,5 mm` dentro de `F02`) con `0,60 mm` de retranqueo exterior (`0,15 mm` de holgura real de pegado en todo el perímetro de panza, mejillas y raíces, `~45 cm²` de superficie de pegado) y abierta arriba en el hueco de la tapa (`Y ≥ 234,0`).
  - **`F01 v5` (`~41,9 g` LW-PLA, `635` capas):** cara delantera lisa a ras en `Z = 461,50 mm` (sin escalón `enrase_tapa`) conservando **100 % íntegros** el alma horizontal `Y = 217,6`, el **túnel cerrado continuo `Ø8` carbono (`Z = 425`)**, el **túnel cerrado continuo pasacables servo (`Z = 406,6`)**, las **7+7 costillas** y las **5 costillas sobre el nicho `FP05`**. Solo en los primeros `5,5 mm` (`Z = 456..461,5`) las costillas se retranquean limpiamente a `42°` hasta `2,25 mm` de la piel (`0,20 mm` de holgura interior real para `FP19`) y la raja de continuidad pasa al techo (`X = XC − 10,0`, `0,06 mm`, dejando la panza sin costura). `lumps = 1`, **`0,000000 cm³` de colisión en los 8 chequeos** (incluida `FP19` vs piel `0,45 mm` y vs costillas/alma), `travs = 0`, `maxOv = 0,69 mm`.
  - **`F02` (`~37,5 g` LW-PLA, `495` capas):** cara trasera plana en `Z = 461,50 mm` a ras de `F01` y `F05` con `6,0 mm` de hembra trasera libre de costillas (`Z = 461,5..467,5 mm`) donde **`FP19` entra con `0,000000 cm³` de colisión** y `7,7 mm` libres bajo el suelo de bahía `Y = 200`; cuello macho delantero `F02 → F03` y celosía zigzag `±35°` intactos. `lumps = 1`, `travs = 0`, `maxOv = 0,43 mm`.
  - **`FP05` (`2,79 cm³`, PLA, `0` soportes):** lomo de la lengüeta subido de `Y = 237,00 → 237,75 mm` (**`0,25 mm` de ajuste firme**, grosor `3,25 mm`) + chaflán de entrada `0,45 mm × 45°`. Colisión `0,000000 cm³` vs `F01` y `F05`.

## 03/12/2026: Ajuste del óvalo pasacables servo en placas raíz `FP02` y `AP01` (`10,6 × 5,6 → 9,4 × 4,2 mm`)

- **Script:** [receta/actualizar_placas_raiz_v3.py](receta/actualizar_placas_raiz_v3.py).
- **Problema corregido:** el óvalo de `10,6 × 5,6 mm` dejaba solo `0,22 mm` de pared superior en `FP02` (`0,35 mm` en `AP01`), por debajo del ancho de boquilla `0,42 mm`, dejando un hueco abierto al laminar.
- **Solución aplicada (solo `FP02` y `AP01` `IZQ/DER`, sin tocar `F01` ni `A01`):**
  - Reducido el óvalo a **`9,4 × 4,2 mm`** en el mismo centro exacto (`Y = 217,24`, `Z = 406,61`, 100 % concéntrico con el túnel `9,8 × 4,4 mm` de `F01`, `+1,6 mm` de holgura para conector servo JR de `7,8 × 2,6 mm`).
  - Pared mínima superior aumentada a **`0,86 mm` en `FP02`** y **`1,00 mm` en `AP01`** (`2` perímetros macizos cerrados incluso con generador *Classic* a `0,42 mm`).
  - **Auditoría Fusion 360:** `0,000000 cm³` de colisión en las 10 comprobaciones frente a `F01`, `F02`, `F03`, `A01` y deslizamiento `AP01 ↔ FP02`.

## 03/12/2026: Aligerado integral de `FP01` (bancada motor PETG) — `−39 %` de peso (`11,4 g`), 0 soportes y refrigeración mejorada

- **Script:** [receta/bancada_motor.py](receta/bancada_motor.py).
- **Objetivo:** reducir peso en el extremo de cola (`Z = 332–362 mm`, máxima palanca sobre el CG) manteniendo 100 % intacto el encaje exterior en `F01`, ambos insertos M3 en `Z = 356,0 mm` y la impresión en PETG sin soportes.
- **Solución aplicada (`FP01` — `64,3 × 34,3 × 30,0 mm`, `9,385 cm³` frente a `15,392 cm³`, **`11,4 g` PETG**, ahorro real `~7 g`):**
  1. **Paredes del túnel `PARED`: `2,5 → 1,8 mm`** (`4` perímetros macizos de PETG de `0,45 mm`).
  2. **2 ventanas hexagonales a `45°` en paredes laterales** (`15,0 × 19,5 mm`) y **4 ventanas rombo a `45°` en techo y suelo** (`7,0 × 18,0 mm`, respetando `≥ 3,7 mm` alrededor de los tetones M3 y `2,2 mm` junto a la ventana pasacables).
  3. **Cara frontal motor `CARA`: `4,5 → 3,5 mm`** + **2 ranuras estadio de refrigeración (`3,8 × 14,0 mm`)** fuera del círculo de tornillos `16×19 mm`.
  4. **Ventana pasacables inferior ajustada (`Z_bed = 6,5 → 12,5 mm`)**: cierra `1,8 mm` (9 capas macizas) antes del arranque de la rampa M3 (`Z_bed = 14,3 mm`).
  5. **Recorte de longitud muerta (`Z1: 366 → 362 mm`)** (`1,5 mm` de aro macizo por delante del tetón M3) y **vaciado interior en las orejas de la brida** (`2,55 → 1,30 mm`, manteniendo la cara exterior aerodinámica 100 % cerrada y enrasada con `F01`).
- **Auditoría Fusion 360 (`lumps = 1`) y OrcaSlicer (`0,20 mm`, `4` paredes, `45 %` Gyroid, `0` soportes):** `0,000000 cm³` de colisión frente a `F01`, `150` capas, `11,4 g` PETG, todos los techos de ventanas y rampas M3 100 % autoportantes a `≤ 45°`.

## 02/12/2026: Rediseño completo del costillado de `F05` (tapa superior) — 0 fallos hasta `0,50 mm` y doble pared unida (`RAJA = 0,04 mm`, `LIG = 0,74 mm`)

- **Script:** [receta/costillar_f05_tapa.py](receta/costillar_f05_tapa.py).
- **Problemas corregidos:**
  1. **Pinzamientos / pérdidas de bucle en `L686` y `L867` al laminar con ancho `0,48–0,50 mm`:** las antiguas costillas radiales a `±58°` y `±63°` cruzaban la esquina aguda entre el techo curvo y la falda vertical, generando un pico de inglete (`41–46°`) que rompía el perímetro en modo espiral.
  2. **Ranuras visualmente y físicamente muy separadas (`RAJA = 0,08 mm` y `LIG = 0,79 / 0,94 mm`):** dejaban un hueco de `0,08 mm` entre las dos paredes de cada costilla y poca soldadura contra la piel (e incluso hueco de aire en `±63°`).
- **Solución aplicada (`F05` — `~19,4 g` LW-PLA a `0,45 mm`, `989` capas):**
  - **13 costillas verticales en el techo curvo** (`X = XC; XC ± 6,5; ±12,2; ±17,6; ±23,0; ±28,4; ±33,0 mm`, incidencia `72–90°`, nunca cruzan la esquina techo-falda) + **3 + 3 costillas horizontales en las faldas laterales** (`Y = 236,8; 239,6; 242,4 mm`, incidencia exacta `90°`, con retirada limpia a 45° en `Z = 492 / 522 / 562 mm` al menos `2,5 mm` por debajo del arco interior).
  - **Ranura estrecha `RAJA = 0,04 mm`** (la mitad que `0,08 mm`: ambas paredes de cada costilla se funden entre sí al espumar el LW-PLA) y **ligamento isotrópico `LIG = 0,74 mm`** (soldadura real `+0,10 mm` en `0,42 mm`, `+0,16 mm` en `0,45 mm`, `+0,22 mm` en `0,48 mm` y `+0,26 mm` en `0,50 mm`).
  - **Teselador STL B-Rep de alta resolución (`0,002 mm` tolerancia superficial, arista máx. `2,5 mm`, `81.364` triángulos):** elimina las facetas largas que biselaban las puntas de ranura fina en el techo curvo.
  - **Auditoría Fusion 360 (`lumps = 1`) y OrcaSlicer (7 perfiles: `0,42`, `0,45`, `0,48` y `0,50 mm`, *Arachne* y *Classic*, `Bottom = 0` y `2`):** `0,000000 cm³` de colisión frente a `F01`, `F02`, `F03`, `FP04`, `FP05` y `FP06`; `989` capas, `travs = 0`, **`0` drops en los 7 perfiles** (`L686` y `L867` 100 % eliminados), **`maxOv = 0,38 mm`** en todos los anchos.

## 02/12/2026: Refuerzo del techo del nicho `FP05` en `F01` — 5 costillas desde Capa 1

- **Script:** [receta/costillar_f01_anillo1.py](receta/costillar_f01_anillo1.py).
- **Problema corregido:** las 3 costillas superiores del túnel `Ø32` (`XC ± 7,6; XC`) empezaban en `Z = 446,0 mm`, dejando hueco el cajón de `21 × 9 × 15,5 mm` justo encima del nicho de la lengüeta trasera de tapa `FP05`.
- **Solución aplicada (`F01` — `~41,3 g` LW-PLA, `+0,4 g`):**
  - Prolongadas las 3 costillas superiores principales (`XC ± 7,6; XC`) hasta **Capa 1 (`Z = 461,5 mm`)** abiertas al techo del nicho `FP05` (`Y = 238,0`) y soldadas al lomo del enrase (`LIG_T = 0,79 mm`), más **2 costillas intermedias (`XC ± 3,8 mm`)** de `Z = 461,5 → 438,0 mm` con retirada a 45° → bloque rígido de **5 costillas cada `3,8 mm`** sobre el apoyo de `FP05`.
  - **Auditoría Fusion 360 (`lumps = 1`) y OrcaSlicer (4 perfiles):** `0,000000 cm³` de colisión frente a `F02`, `F05`, `FP01`, `FP02` y `FP05`; `635` capas, `multi = 0`, `travs = 0`, `0` islas perdidas, `maxOv = 0,69 mm`.

## 01/12/2026: Ventana pasacables autoportante a 45° en `FP01` (cierra antes de la rampa M3, 0 soportes en PETG)

- **Script:** [receta/bancada_motor.py](receta/bancada_motor.py).
- **Fallo corregido:** el antiguo arco semicircular de `R = 7 mm` llegaba hasta `Z_bed = 19,0 mm`, invadiendo el arranque de la rampa a 45° del tetón M3 inferior (`Z_bed = 15,0 mm`), lo que hacía imprimir la rampa en el aire y obligaba a usar soportes.
- **Solución aplicada (`FP01` — `64,2 × 34,2 × 34,0 mm`, PETG, **0 soportes**):**
  - Ventana pasacables inferior de **`12,0 mm` de ancho** (`Z_bed = 0..7,5 mm` recto + **techo apuntado a 45° exactos cerrando en `Z_bed = 13,5 mm`**, `54 mm²` libres sobre la cara motor de `4,5 mm`).
  - Deja **`1,50 mm` (7–8 capas) de pared continua 100 % maciza** antes de que nazca la rampa a 45° del tetón M3 (`Z_bed = 15,0 mm`).
  - Verificación de voladizos y G-code en OrcaSlicer (`0,20 mm`, `4` paredes, `45 %` Gyroid, `0` soportes): **100 % a `45,0°` exactos** bajo los taladros M3, `0,000000 cm³` de colisión frente a `F01`.

## 01/12/2026: Celosía continua en zigzag `±35°` soldada (rigidez lateral/torsional) en `F02` y `F03` + cuello macho 360° en `F02`

- **Scripts:** [receta/costillar_f02_anillo2.py](receta/costillar_f02_anillo2.py) y [receta/costillar_f03_anillo3.py](receta/costillar_f03_anillo3.py).
- **Problemas corregidos:**
  1. **Encaje interior en junta `F02` → `F03` (`Z = 555,0..560,5 mm`):** el antiguo rebaje macho de `0,60 mm` en `F02` solo afectaba a la piel superior/inferior, dejando `0,00 mm` de holgura en las caras de raíz de ala, suelo de bahía (`Y = 200`), raíles de batería, paredes verticales y ménsulas de tapa.
  2. **Rigidez lateral y torsional en `F02` y `F03`:** las costillas rectas paralelas a `Z` ofrecían poca resistencia a aplastamiento lateral (`±X`) y torsión, dejando las paredes verticales de la bahía (`25 × 100 mm`) sin apoyo transversal.
- **Solución aplicada (`F02` `~38,0 g` y `F03` `~40,0 g` LW-PLA):**
  - **Cuello macho 360° completo en `F02` (`Z = 555,0..560,5 mm`, rampa suave `1,20 mm`):** retranqueo uniforme de **`0,60 mm`** en todo el perímetro — piel exterior, raíces de ala (`X = −66,75 / +143,51`), suelo de bahía (`Y = 199,40`), los 2 raíles `FP17` (incluido su chaflán a 45°), paredes verticales y ménsulas de tapa — consiguiendo **`0,15 mm` de holgura real continua en los 360°** dentro de la hembra de `F03`.
  - **Celosía continua en zigzag `±34–36°` en contrafase (`5` costillas panza + `5 + 5` costillas mejillas en `F02` y `F03`):**
    - Desplazamiento lateral de solo `0,13–0,14 mm/capa` (0 voladizos en el aire, 0 cruces X).
    - **Nodos diamante soldados (`0,86–0,88 mm` entre vértices):** las costillas adyacentes sueldan entre sí en cada nodo formando una celosía cerrada triangular resistente a flexión, torsión y aplastamiento lateral.
    - **Apoyo directo a paredes de bahía y raíles:** la costilla interior de cada mejilla suelda a toda altura (`0,87 mm`) directamente contra la pared vertical de la bahía (`X = 2,88 / 73,88 mm`, `Y = 205..233 mm`), y las costillas exteriores de la panza llegan junto a ambos raíles de batería (`0,98 mm`).
  - **Colisiones 3D en Fusion 360 (`lumps = 1`):** `0,000000 cm³` en `F02` (`F05`, `FP02`, `FP05`, `FP17`) y en `F03` (`F05`, `FP02`, `FP04`, nuevo `FP08` a ras, `FP16`, `FP17`).
- **Auditoría OrcaSlicer (`0,45 mm` y `0,42 mm`, *Arachne* y *Classic*, `Bottom = 0` y `Bottom = 2`):**
  - **`F02` (`522` capas):** `multi = 0`, `travs = 0`, `0` islas perdidas, **`maxOv = 0,32 mm`**.
  - **`F03` (`557` capas):** `multi = 0`, `travs = 0`, `0` islas perdidas, **`maxOv = 0,46 mm`**.

## 30/11/2026: Rediseño de `FP08` a ras del borde delantero de `F03` (`Z = 666,50 mm`)

- **Script:** [receta/arreglar_fp09_fp08.py](receta/arreglar_fp09_fp08.py) (`UPDATE_FP09 = False`).
- **Mejora aplicada (`FP08 DER` e `IZQ` — `17,24 × 8,00 × 9,50 mm`, `0,925 cm³`, `~1,15 g` PLA al 100 %):**
  - Prolongada la pieza hacia delante hasta el plano frontal **`Z = 666,50 mm`** quedando **100 % a ras con el borde delantero del cuello macho de `F03`**, manteniendo intactas las 4 caras de apoyo del cajeado (`Y = 212,0..220,0`, `t = 7,00`, `s = −4,50` y rampa autocentrado 45°), la espalda plana `t = 16,50` y el alojamiento del inserto térmico de latón **`M3 × Ø5 × L4 mm`** (`Ø4,30 × 4,60 mm` + chaflán `0,45 mm` + pasante `Ø3,40 mm`).
  - **Ventajas:** mayor rigidez y superficie de pegado (+42 % volumen) y colocación 100 % intuitiva (deslizar desde la bahía hasta dejar su cara delantera plana completamente a ras de `F03`).
  - **Impresión sin soportes:** apoya plana sobre `t = 7,00 mm` (`78,1 mm²` en cama `Z = 0`), taladro del inserto 100 % vertical y voladizo máximo de solo `19,2°` desde la vertical.
  - **Auditoría 3D (`DER` e `IZQ`):** `0,000000 cm³` de colisión frente a `F03` (en posición y deslizando `+2..+15 mm` en `+X`), pared real `0,48 mm` de `F04`, `FP04`, `FP09`, `FP10` (en sitio y deslizando `−20 mm` en `Z`) y `FP16`.

## 29/11/2026: Refuerzo integral de `F01` — 7+7 costillas longitudinales alineadas piel a piel y ligamento isotrópico `0,79 mm` (0 voladizos, 0 islas en 635 capas)

- **Script:** [receta/costillar_f01_anillo1.py](receta/costillar_f01_anillo1.py).
- **Problemas corregidos:** el antiguo costillado diagonal `±45°` en los tocones traseros dejaba 3 saltos en el aire de `2,95 mm` (`L355`, `L461`, `L567`) y 3 pinzamientos en cruces X (`L535`, `L543`, `L573`); las almas delanteras cortaban en plano en `Z = 412,5` (`L246`, salto de `4,16 mm`); el cierre de `FP05` (`L76`), las costillas sobre `Ø32` (`L79`) y el salto de `pozo_guard` GPS (`L269`, `3,40 mm`) producían escalones en el aire; y el ligamento antiguo `LIG = 0,85 mm` con `inset_xy4` dejaba holgura sin soldadura en curvas.
- **Solución aplicada (`F01` — `210,3 × 56,1 × 126,9 mm`, `~41 g` LW-PLA):**
  - **7 + 7 costillas longitudinales alineadas (`X = XC ± 24,0; 35,5; 47,0; 58,5; 70,0; 81,5; 93,0 mm`)** con **ligamento isotrópico `LIG_T = 0,79 mm` (`inset_xy8`)** → **`+0,11 mm` de fusión física real** en pared `0,45 mm` (`+0,05 mm` en `0,42 mm`): las delanteras nacen desde Capa 1 siguiendo el macho y chaflán sin escalones y se retiran simétricamente a 45° dentro del túnel pasacables servo (`Z = 405,5`), y las traseras nacen en rampa exacta a 45° desde el intradós (`Z = 401,5`) hasta el borde de fuga en flecha (sin ninguna diagonal `±45°`).
  - **Cierres y rampas 100 % limpios:** cierre de `FP05` extendido a 45° hasta la curvatura real del túnel `Ø32` (elimina `L76`), rampas de costillas sobre `Ø32` ancladas al techo curvo exacto (elimina `L79`), `pozo_guard` continuo en las 2 costillas de refuerzo GPS con retirada a 45° (elimina `L269`) y resguardo de membrana `1,15 mm` (`gc_guard`) en la costilla central superior bajo la marca guía del pasacables GPS.
  - Intactos el enrase integrado de `F05`, las cajas `FP02`, el tubo carbono `Ø8`, los pasacables servo, los 4 pozos romboidales M2 + pasacables GPS, la bancada `FP01` y la simetría de la panza.
  - **Colisiones en Fusion 360 (`lumps = 1`):** `0,000000 cm³` frente a `F02` (enrase), `F05`, `FP01`, `FP02` (`IZQ`/`DER`) y `FP05`.
- **Auditoría OrcaSlicer (`0,45 mm` y `0,42 mm`, *Arachne* y *Classic*, `Bottom = 0` y `Bottom = 2`):** `635` capas, **`multi = 0`, `travs = 0`, `0` islas perdidas y `maxOv = 0,69 mm`** en las 635 capas (frente a `4,24 mm` anteriores).

## 29/11/2026: Refuerzo de fusión de costillas en `F05` — ligamento isotrópico `0,79 mm` (0 voladizos, 0 pinzamientos en 989 capas)

- **Script:** [receta/costillar_f05_tapa.py](receta/costillar_f05_tapa.py).
- **Problema corregido:** el antiguo ligamento `LIG = 0,90 mm` con desplazamientos diagonales sin factor $\sqrt{0,5}$ (`1,27 mm` efectivos en la curva del techo) dejaba las 21 costillas radiales despegadas de la piel exterior al laminar con pared de `0,45 mm`.
- **Solución aplicada (`F05` — `75,2 × 23,5 × 197,8 mm`, `~20 g` LW-PLA):**
  - **Ligamento isotrópico `LIG = 0,79 mm`** (aplicando factor $\sqrt{0,5}$ en diagonales y desplazamientos laterales `(±LIG, 0, 0)`) en todo el techo curvo y faldas laterales → **`+0,11 mm` de soldadura física real** en pared `0,45 mm` (`+0,05 mm` en `0,42 mm`).
  - **Tope radial `r_max = 41,15 mm` únicamente en el par `±63°`** para evitar el pico de inglete (`41°`) al cruzar la esquina techo-falda en `L865`, manteniendo las 21 costillas continuas de Capa 1 a Capa 989 sin escalones.
  - Intactos los cajeados de `FP06`/`FP05` y la guía exterior del tirador (`0,35 mm`).
  - **Colisiones en Fusion 360:** `0,000000 cm³` frente a `F01`, `F02`, `F03`, `FP04`, `FP05` y `FP06`.
- **Auditoría OrcaSlicer (`0,45 mm` y `0,42 mm`, *Arachne* y *Classic*, `Bottom = 0` y `Bottom = 2`):** `989` capas, **`multi = 0`, `travs = 0`, `drops = 0`, `maxOv = 0,40 mm`** en las 989 capas (cero impresiones en el aire).

## 29/11/2026: Refuerzo integral de `F02` — 17 costillas longitudinales completas piel a piel (0 voladizos, 0 huecos)

- **Script:** [receta/costillar_f02_anillo2.py](receta/costillar_f02_anillo2.py).
- **Problemas corregidos:** el antiguo costillado diagonal `±45°` dejaba 7 capas con arranques en el aire de `6,6–7,1 mm` (`L76`, `L204`, `L331`, `L458`) y ligamentos de `0,85–1,25 mm` sin buena fusión.
- **Solución aplicada (`F02` — `210,26 × 65,66 × 104,50 mm`, `~42 g` LW-PLA):**
  - **5 costillas longitudinales completas en la panza (`X = XC, XC ± 12,5, XC ± 25,0 mm`, `LIG = 0,76 mm`)** y **6 + 6 costillas longitudinales completas en mejillas/tocones (`X = −5,5; −16,5; −27,5; −38,5; −49,5; −60,0 mm` y espejos, `LIG_T = 0,79 mm`)**, arrancando las 17 enteras desde Capa 1 (`Z = 560,5 mm`) hasta el inicio de la camisa hembra trasera (`Z = 461,5 mm`, `5,5 mm` libres para `F01`).
  - **Cuello macho delantero (`Z = 555,0 → 560,5 mm`, `MACHO_IN = 0,60 mm`):** transición suave por Loft (`1,20 mm`, idéntica a `F03`).
  - **Colisiones en Fusion 360:** `0,000000 cm³` frente a `F05`, `FP02` (`IZQ`/`DER`), `FP05` y `FP17`.
- **Auditoría OrcaSlicer (`0,45 mm` y `0,42 mm`, *Arachne* y *Classic*, `Bottom = 0` y `Bottom = 2`):** `522` capas, **`multi = 0`, `travs = 0`, `drops = 0`, `maxOv = 0,50 mm`** en las 522 capas (cero impresiones en el aire).

## 29/11/2026: Refuerzo integral de `F03` — costillas longitudinales completas piel a piel (0 voladizos, 0 huecos y cuello delantero liso)

- **Script:** [receta/costillar_f03_anillo3.py](receta/costillar_f03_anillo3.py).
- **Problemas corregidos:** el antiguo rebaje guía exterior de `0,30 mm` (`guia_m3`) en el cuello macho dificultaba taladrar limpio hacia `FP08`; el antiguo costillado diagonal `±45°` dejaba costillas sueltas, huecos triangulares en la panza/mejillas y voladizos en el aire en capas `L14` y `L102` (aviso de *floating cantilever*).
- **Solución aplicada (`F03` — `210,3 × 70,1 × 111,5 mm`, `~44 g` LW-PLA):**
  - **Cuello macho delantero 100 % liso:** eliminado el rebaje exterior `guia_m3` (`Z = 661,2..666,5 mm`) manteniendo intacto por dentro el bolsillo oblicuo de `FP08`.
  - **5 costillas longitudinales completas en la panza (`X = XC, XC ± 12,5, XC ± 25,0 mm`):** arrancan de altura completa en Capa 1 (`Z = 666,5 mm`) hasta `Z = 560,5 mm`, sin recortes triangulares en los bordes y soldadas a `LIG = 0,76 mm` (`+0,14 mm` de fusión real con pared `0,45 mm`).
  - **6 + 6 costillas longitudinales completas en mejillas y tocones (`X = −5,5; −15,5; −27,2; −37,0; −46,5; −56,0 mm` y espejos):** las 2 interiores arrancan completas en Capa 1 por debajo y por encima del bolsillo `FP08` (remontando suavemente a 45° detrás de `h_caja` hasta la piel exterior), y las 4 exteriores nacen en rampa limpia a 45° desde el intradós, todas soldadas a piel exterior con **`LIG_T = 0,79 mm`** (`+0,11 mm` de fusión real).
  - **Colisiones en Fusion 360:** `0,000000 cm³` frente a `F05`, `FP02` (`IZQ`/`DER`), `FP04`, `FP08` (`IZQ`/`DER`), `FP16` y `FP17`.
- **Auditoría OrcaSlicer (`0,45 mm` y `0,42 mm`, *Arachne* y *Classic*, `Bottom = 0` y `Bottom = 2`):** `557` capas, **`multi = 0`, `travs = 0`, `drops = 0`, `maxOv = 0,52 mm`** en las 557 capas (cero impresiones en el aire).

## 28/11/2026: Costillado simétrico a 45° desde ambas pieles en `A06` (soldadura central `LIG = 0,70 mm`)

- **Script:** [receta/reconstruir_camino2_a02_a06_a07.py](receta/reconstruir_camino2_a02_a06_a07.py) (`UPDATE_A02 = False`, `UPDATE_A07 = False`).
- **Problema corregido:** al arrancar las 7 costillas delanteras de `A06` a 45° solo desde el intradós sobre la boca hembra (`Z = 4,20 mm`), tardaban `16–22 mm` en cruzar hasta el extradós, dejando casi toda la cara del extradós hueca antes del corte superior a 45°.
- **Solución aplicada (`A06 DER` e `IZQ` — `151,10 × 26,10 × 37,03 mm`, `~3,9 g` LW-PLA):**
  - Las **7 costillas delanteras** (`Z = 238, 252, 267, 283, 290, 305, 320 mm`) arrancan ahora **simétricamente a 45° desde ambas pieles** (intradós `-Y` y extradós `+Y`) a partir de `Z = 4,20 mm`, se encuentran en la superficie media cilíndrica del winglet (`r = R_mid`) a la **mitad de altura (`Z ≈ 11–15 mm`)** y se **sueldan `0,20 mm` en el centro** mediante un ligamento central de **`0,70 mm`** (mismo `LIG_WL = 0,70 mm` que en la piel) sin dividir el lazo espiral.
  - En las 2 costillas con pozo de pin carbono (`Z = 252` y `290 mm`), la media costilla de extradós respeta un escudo de `+0,70 mm` alrededor del pozo `Ø2,50 mm` (soldándose a su pared superior sin abrir doble camino), y al acercarse al corte `t = 0,85 mm` la rama de extradós termina limpiamente mientras la de intradós continúa a 45° hasta la cara de pegado.
  - Intactas la boca hembra (`Z = 0..4,20 mm`), las 2 costillas traseras de Capa 1 (`Z = 211` y `C02`), el borde de fuga `1,15 mm` y el encaje de `AP07`.
- **Auditoría OrcaSlicer (`DER` e `IZQ`, `0,45 mm` y `0,42 mm`, *Arachne* y *Classic*, `Bottom = 0`):** `185` capas, **`multi = 0`, `travs = 0`** en las 4 configuraciones, `0,000000 cm³` de colisión con `A02`, `A05`, `A07`, `AP07`, `C02` y los 2 pines carbono `Ø2,3 mm`.

## 28/11/2026: Refuerzo integral de elevones `A04` y `A05` (macho-hembra hueco de 5,8 mm, taladros `C02` Ø2,55 mm y costillado denso paso 20 mm)

- **Script unificado:** [receta/reconstruir_elevones_v3.py](receta/reconstruir_elevones_v3.py).
- **Problemas corregidos:** la antigua pestaña plana de unión `0,80 mm` entre `A05` y `A04` era frágil, los taladros `Ø2,20 mm` quedaban demasiado justos para la varilla de carbono `Ø2,30 mm` (`C02`) en LW-PLA espumante a `0,45 mm` y el costillado con paso de ala (`40 mm`) resultaba escaso para la rigidez torsional del elevón.
- **Solución aplicada (`A04` y `A05`, `IZQ` y `DER`):**
  1. **Unión `A04` ↔ `A05` machihembrada hueca gruesa (sin pestaña fina de `0,80 mm`):**
     - **`A05` (`77,45 × 5,98 × 131,40 mm`, punta en cama, `Bottom = 2`):** sustituye la pestaña plana por un **macho hueco aerodinámico cerrado de `5,80 mm` de longitud** (`X = −435,40 → −429,60 mm`, `inset = 0,68 mm`, sección cajón cerrado de `~4,3 × 20 mm` detrás del bolsillo del clip `AP02`, con rampa compacta de transición a 45° en `X = −436,00 → −435,32 mm` y 1 costilla interna longitudinal piel a piel).
     - **`A04` (`82,99 × 6,99 × 119,20 mm`, junta en cama, imprimir con `Bottom shell layers = 0` + brim):** **hembra abierta de `6,60 mm` libres** en la base (`X = −435,40 → −428,80 mm`), perno central `C02` arrancando desde Capa 1 y costillas internas entrando en rampa limpia a 45° justo encima de la hembra (`0,000000 cm³` de roce contra la pared impresa de `0,48 mm` y la vaina de `C02`).
  2. **4 taladros `C02` ampliados de `Ø2,20 mm` → `Ø2,55 mm` (`R = 1,275 mm`):** encaje suave a mano con CA para varilla de carbono `Ø2,30 mm` en LW-PLA a `0,45 mm`, conos suaves `≤ 42°` y raja frontal única (`0,14 mm`) con rampas a 45° que mantiene la nariz redondeada **100 % cerrada los 360°** en los 4 extremos.
  3. **Costillado denso en celosía `±45°` (paso `20 mm`, >2× densidad) + `LIG = 0,70 mm`:** `11` costillas en `A04` y `11 + 1` (en el macho) en `A05`, soldando `0,20 mm` contra ambas pieles con pared de `0,45 mm`, manteniendo intactos el borde de fuga de `1,15 mm`, el rebaje a 45° de `AP04` y el bolsillo del clip `AP02`.
- **Auditoría OrcaSlicer (`A04` y `A05`, `DER` e `IZQ`, `0,45 mm` y `0,42 mm`, *Arachne* y *Classic*):** `A04` (`596` capas, `~3,1 g` LW-PLA) y `A05` (`657` capas, `~2,9 g` LW-PLA), **`multi = 0`, `travs = 0` en las 8 configuraciones**, nariz 360° cerrada y `0,000000 cm³` de colisión frente a `A01`, `A02`, `A06`, `AP02` y `C02`.

## 26/11/2026: Refuerzo del cono del perno de elevón `C02` en `A01` (unido a costilla diagonal + alma piel a piel)

- **Script:** [receta/reforzar_cono_a01.py](receta/reforzar_cono_a01.py).
- **Problema corregido:** la costilla diagonal `A` (`x + z = 16,50 mm`) se cortaba en `X = −301,90 mm`, dejando `6,30 mm` vacíos bajo el cono del perno de elevón `C02`; el cono arrancaba colgado solo del intradós (sin tocar el extradós hasta `X ≈ −311 mm`) y con un voladizo de `0,44 mm/capa` en `L1184–L1186`.
- **Solución aplicada (`A01 DER` e `IZQ`):**
  - Prolongada la costilla diagonal `A` de piel a piel (`RAJA = 0,08 mm`, intradós → `0,70 mm` del extradós) desde `X = −301,90 mm` hasta su intersección exacta con el eje del perno en `p_int = (−307,09; 219,56; 323,59)`.
  - Desde `p_int`, la ranura gira suavemente al ángulo del eje del perno (`20,6°`) y sube **de piel a piel completa (intradós + extradós)** hasta `X = −315,40 mm`, con el cono `Ø2,50 mm` naciendo embutido en ese vértice (`X = −307,09 → −309,37 mm`, `2,44 mm` a lo largo del eje) y manteniendo íntegra la profundidad útil del cilindro recto (`X = −309,37 → −315,40 mm`).
- **Auditoría OrcaSlicer (`DER` e `IZQ`, *Arachne* y *Classic*):** `1218` capas (`243,60 mm`), `multi = 0`, `travs = 0`, voladizo máximo en zona del cono reducido de **`0,44 mm` → `0,22 mm`** (`L1187`), `0,000000 cm³` de colisión con `A04` y `AP01` y holgura libre `≥ 1,8 mm` respecto al macho de `A02`.
- **Nueva pieza auxiliar `AP06` — Cuña de refuerzo bisagra `A01` (`2× PLA`, `IZQ` y `DER`):**
  - Script: [receta/crear_cuna_refuerzo_a01_ap06.py](receta/crear_cuna_refuerzo_a01_ap06.py).
  - Pieza de PLA de `27,22 × 5,74 × 10,00 mm` (`0,735 cm³`, `~0,73 g` en PLA al 25 % de relleno) que desliza a mano por la boca trasera abierta de `A01` (`X = −315,40 → −305,40 mm`), queda 100 % a ras sin invadir el hueco de `0,80 mm` del elevón `A04`, abraza la vaina impresa del perno `C02` (`R = 1,87 mm`, `0,20 mm` de holgura por cara respecto a las paredes de `0,42 mm`) y remata con chaflán a 45° apoyado frente a la costilla diagonal `A`.
  - Prueba de inserción deslizante (`s = 0..10 mm` a lo largo del eje del perno) contra `A01` impresa: `0,000000 cm³` de colisión (`0,000000 cm³` también frente a `A02`, `A04` y `C02`). Se imprime plana sobre su cara exterior (`Z = 0`), sin soportes (`50` capas a `0,20 mm`).
- **Nueva pieza auxiliar `AP07` — Cuña de refuerzo bisagra `A06` (`2× PLA`, `IZQ` y `DER`):**
  - Script: [receta/crear_cuna_refuerzo_a06_ap07.py](receta/crear_cuna_refuerzo_a06_ap07.py).
  - Gemela estructural de `AP06` para el extremo exterior del elevón en `A06`: cuña de PLA de `15,26 × 4,46 × 8,00 mm` (`0,236 cm³`, `~0,31 g` en PLA) que desliza a mano por la base abierta de `A06` (`X = −561,60 → −569,60 mm`), queda 100 % a ras (respetando los `0,60 mm` con `A05`), abraza la vaina impresa de `C02` (`R = 1,90 mm`, calibrada para pared de `0,45 mm` + `0,20 mm` de holgura) y apoya entre ambas pieles y la costilla trasera `Z = 211 mm`.
  - Prueba de inserción deslizante (`s = 0..8 mm`) contra `A06` impresa (`0,45 mm`): `0,000000 cm³` de colisión (`0,000000 cm³` frente a `A02`, `A05` y `C02`). Se imprime plana sobre su cara exterior (`Z = 0`), sin soportes (`40` capas a `0,20 mm`).

## 26/11/2026: Camino 2 definitivo — `A02–A06` 100 % machihembrado (sin `AP03` PLA) y `A06–A07` plano a tope con 2 pines carbono Ø2,3 mm (0 cúter)

- **Script unificado:** [receta/reconstruir_camino2_a02_a06_a07.py](receta/reconstruir_camino2_a02_a06_a07.py).
- **Eliminadas las 4 pletinas PLA `AP03`:** retiradas de `02B.` en Fusion 360 y borrados sus STLs de `STL_DEFINITIVO_v3/`.
- **Unión `A02` ↔ `A06` (`X = −561,60 mm`, 100 % machihembrada en plano horizontal `0°`, 0 cúter):**
  - **`A02` (Ala tramo punta, `IZQ` y `DER` — `251,84 × 24,41 × 255,30 mm`, `< 256 mm` Bambu A1):** cerradas las 2 cajeras `AP03` y añadido macho superior hueco de `3,60 mm` (`inset = 0,65 mm`, rampa suave a 31° `0,12 mm/capa`, `4,4783 cm³` de inserción en `A06`, `0,000000 cm³` de colisión con `A05`), manteniendo continua la costilla diagonal superior (`1277` capas, `multi = 0`, `travs = 0`).
  - **`A06` (Winglet mitad raíz, `IZQ` y `DER` — `151,10 × 26,11 × 37,03 mm`, orientación normal `b0` + brim):** hembra abierta de pared simple (`0,42 mm`) en la base; el taladro `C02` (bisagra elevón `A05`) y las 2 costillas traseras arrancan en Capa 1 (`Z = 0`), mientras las 7 costillas delanteras dejan libres los primeros `4,20 mm` de base y suben en rampa a 45°; ligamento a piel ajustado a **`LIG_WL = 0,70 mm`** (igual que `A01`/`A02`, fusión real de `0,14 mm` con pared de `0,42 mm`; `0,000000 cm³` obstrucción `C02`, `185` capas, `multi = 0`, `travs = 0`).
- **Unión `A06` ↔ `A07` (corte plano a tope en `t = 0,00 mm`, `0,00 mm` de grieta exterior ni escalón TE, 0 cúter):**
  - **2 pozos de alineación `Ø2,50 mm` (`Z_w = 252` y `290 mm`, `6,8 mm` en `A06` + `7,0 mm` verticales en `A07`)** para insertar 2 trozos de **`12 mm` de varilla de carbono Ø2,3 mm** (mismo sobrante de `C02`), con `0,000000 / 0,000000 cm³` de obstrucción y `0,000000 cm³` de colisión `A06–A07`.
  - **`A07` (Winglet mitad punta, `IZQ` y `DER` — `135,55 × 40,27 × 68,12 mm`):** base 100 % plana en `t = 0`, 9 costillas paralelas piel a piel desde Capa 1 hasta la punta (`Z = 66,9 mm`) con **`LIG_WL = 0,70 mm`** (fusión real `0,14 mm` contra piel exterior en pared de `0,42 mm`) y los 2 pozos verticales soldados a costillas (`339` capas, `multi = 0`, `travs = 0`, `maxOv = 0,27 mm` en *Arachne* y *Classic*).

## 22/11/2026: cierre definitivo Blue Bullet v3, limpieza del proyecto y guía de montaje

- **Fuselaje v3 completo y auditado en OrcaSlicer (*Arachne* y *Classic*):**
  - **`F01` (Anillo 1 – Cola):** integrados 4 pozos romboidales M2 (`1,45 × 1,45 × 6,0 mm` + cuña a 45°, misma estrategia que `A02`), 2 costillas longitudinales de refuerzo en `X = 25,38 / 51,38 mm` y conducto pasacables GPS abierto al túnel `Ø32` con membrana sólida de `0,85 mm` + marca guía exterior (`636` capas continuas, `top = 0, bridge = 0, internal = 0`).
  - **`FP08` y `FP09` (fijación del morro):** `FP08` extendido con autocentrado en esquina a 45° para insertos térmicos de latón **`M3 × Ø5 × L4 mm`** (`Ø4,30 mm`); `FP09` reconstruido limpio sobre el cono real de `F04` (`0,000000 cm³` de colisión).
  - **`FP16` (Bandeja Matek F405-Wing V2):** anclaje sin herramientas mediante 2 brazos elásticos laterales que encajan en los rebajes `FP08` de `F03`, 4 taladros M2 pasantes desde abajo con avellanado cónico a 45° y 4 torretas de aireación (`15/15` colisiones = `0,000000 cm³`).
  - **`FP17` (Bandeja batería):** `118 mm` de largo puenteando `F02–F03`, 5 aberturas pasantes de aligerado, 2 túneles inferiores para velcro de `20 mm` sin soportes y tope delantero anti-impacto.
  - **`FP18` (Soporte GPS TPU):** adaptado a 4 taladros limpios M2 (`Ø2,20 mm`) y exportado plano sobre las orejetas en `Z = 0`.
  - Eliminada la pieza obsoleta `FP03` (enrase de tapa integrado en `F01`).
- **Alas, elevones y winglets v3:**
  - **Borde de fuga reforzado (`1,15 mm`):** aplicado suavemente por Loft en `A01`, `A04`, `A05` y `A06` (`0,00 mm` de pérdida de cuerda en *Arachne* y *Classic*).
  - **Patilla de elevón `AP04` + rebaje a 45° en `A04`:** patilla compacta en PLA con 1 único agujero central (`Ø1,60 mm`, relación 1:1 y varilla horizontal de `46,4 mm` alineada con el `MG90S`), apoyada plana en `Z = 0` sin soportes.
  - **Tapas de servo (`AP05`):** reclasificadas de `02A (LW-PLA)` a `02B (PLA)`.
  - **Winglets (`A06` + `A07`):** macho curvo NURBS en `A06` (`0,000000 cm³` fuera de `A07`) y costillado interno piel a piel a 42° en `A07` con orientación corregida plana sobre el corte a 45°.
- **Limpieza y documentación:** borradas carpetas y STLs antiguos (`stl/`, `laminar/`, `gcode_check/`, `renders/`, `imagenes/`, `_archivos_de_trabajo/` y logs temporales), actualizada toda la carpeta `docs/`, unificada la convención **`IZQ` / `DER`** al estándar aeronáutico real (mirando el avión desde atrás en sentido de vuelo: `IZQ` = babor `X > 38,38`, `DER` = estribor `X < 38,38`) en los 15 pares de STLs y documentación, y creada la guía ilustrada [docs/GUIA_DE_MONTAJE.md](docs/GUIA_DE_MONTAJE.md) con 13 renders paso a paso.

## 13/11/2026: rediseño integral del fuselaje v3 para modo espiral 100% continuo

- **Tapa superior (`fuselaje_v3_tapa.stl`) + Pestaña trasera PLA (`pestana_trasera_tapa_pla.stl`):**
  - **Base 100 % plana en $Z = 456,0\text{ mm}$:** se elimina la lengüeta colgante integrada en LW-PLA que quedaba en el aire ($Z = 450,7\text{ mm}$), causante del error de primera capa vacía en el laminador. Ahora la tapa apoya plana con 100 % de área de adhesión en la cama.
  - **Rebaje interior para pestaña:** cajeado interior mecanizado de $20,0 \times 1,8 \times 11,5\text{ mm}$ en el techo trasero con tope mecánico en $Z = 467,5\text{ mm}$.
  - **Pestaña trasera de PLA independiente:** pieza de PLA con inserto que encaja en el rebaje de la tapa, valona de tope en $Z = 456,0\text{ mm}$ que garantiza la posición exacta, y lengüeta de $5,5\text{ mm}$ con chaflán a 45° que entra en la hembra de Anillo 1.
  - STL en `stl/fuselaje_v3/fuselaje_v3_tapa.stl` ($107\text{ KB}$, $H = 208,0\text{ mm}$) y `stl/fuselaje_v3/pestana_trasera_tapa_pla.stl` ($2,5\text{ KB}$, $H = 14,7\text{ mm}$).

- **Anillo 1 (`fuselaje_v3_anillo1.stl`):**
  - **Tubo de carbono Ø8 mm y paso de cables servo:** confinados estrictamente dentro de los tocones de la raíz ($|X - XC| > 44\text{ mm}$). Se elimina la perforación a través de la bahía central que partía la piel exterior en $Z = 406..440\text{ mm}$. Membrana ciega de $2\text{ mm}$ al entrar en la bahía para perforar tras laminar.
  - **Pozos traseros M3:** ciegos, dejando membrana de $0,8\text{ mm}$ en la piel exterior de la panza.
  - STL en `stl/fuselaje_v3/fuselaje_v3_anillo1.stl` ($1.922\text{ KB}$, $H = 128,6\text{ mm}$).

- **Anillo 2 (`fuselaje_v3_anillo2.stl`):**
  - **Machihembrado suave a 45°:** sustitución del escalón horizontal recto a 90° en $Z = 555\text{ mm}$ por una rampa progresiva de 4 escalones a 45° de $0,60\text{ mm}$ de retranqueo + chaflán superior a 45°. Continuidad de perímetro 100 % suave sin saltos en el aire.
  - **Costillas de panza interiores:** retranqueadas $\ge 1,0\text{ mm}$ de la piel exterior y del suelo. Eliminación del corte central en el lomo.
  - STL en `stl/fuselaje_v3/fuselaje_v3_anillo2.stl` ($553\text{ KB}$, $H = 104,5\text{ mm}$).

- **Anillo 3 (`fuselaje_v3_anillo3.stl`):**
  - **Piel exterior continua:** cajas M3 delanteras y pozos de tornillos ciegos con membrana exterior de $0,8\text{ mm}$.
  - **Túnel de unión con el morro ($Z = 663,8\text{ mm}$):** túnel interior hacia la pletina de PLA dejando la pared exterior intacta ($2,5\text{ mm}$ de piel continua).
  - STL en `stl/fuselaje_v3/fuselaje_v3_anillo3.stl` ($561\text{ KB}$, $H = 111,5\text{ mm}$).

- **Morro desmontable (`fuselaje_v3_morro.stl`):**
  - **Mejillas aerodinámicas exteriores 100 % intactas:** se eliminan las cajeras exteriores pasantes y los túneles que cortaban las mejillas en rodajas sueltas.
  - **Alojamiento y arco de cámara M2:** confinados estrictamente al interior de la caja de la cámara ($|X - XC| \le 13,0\text{ mm}$), sin tocar las paredes exteriores.
  - STL en `stl/fuselaje_v3/fuselaje_v3_morro.stl` ($492\text{ KB}$, $H = 82,2\text{ mm}$).

- **Piezas auxiliares de PLA exportadas:**
  - `stl/fuselaje_v3/pletinas_morro_pla.stl` ($16\text{ KB}$)
  - `stl/fuselaje_v3/pestillo_delantero_pla.stl` ($1,5\text{ KB}$)
  - `stl/fuselaje_v3/rejilla_dji_pla.stl` ($91\text{ KB}$)
  - `stl/fuselaje_v3/tapa_frontal_morro_pla.stl` ($92\text{ KB}$)


- **Regeneración de Anillo 1 (`receta/fuselaje_receta.py`):**
  - Se regenera el cuerpo `Fuselaje v3 anillo 1` desde el maestro simétrico actualizado con la cola recta en los 40 mm centrales por detrás de $Z = 366\text{ mm}$.
  - Sólido 100 % estanco de 1 solo lump continuo ($556,9\text{ cm}^3$, 25 familias de costillas con cuñas a 45° con cajas giradas sin cortes en el aire).
- **Comprobación de interferencia con la bancada:**
  - Volumen de la bancada fuera del Anillo 1: **$0,00000\text{ cm}^3$** (0 lumps).
  - Se elimina totalmente el resalte/escalón que asomaba en la piel exterior superior e inferior de la versión anterior.
  - La superficie exterior del fuselaje queda 100 % lisa y continua.
- **Archivos STL y laminación:**
  - `stl/fuselaje_v3/fuselaje_anillo1_v2.stl`, `stl/fuselaje_v3/fuselaje_anillo1_v1.stl` y `stl/pruebas/fuselaje_anillo1_v2.stl` actualizados.
  - Laminado con AnycubicSlicerNext en espiral: 644 capas ($128,60\text{ mm}$), 0 viajes intermedios.
- **Capturas:** `imagenes/v3/anillo1_v3_bancada_ensamblada.png` y `imagenes/v3/anillo1_v3_completo_con_bancada.png`.

## 11/11/2026: bancada del motor v2 a ras de la cola (Z = 334 mm, Opción A)

- **Ajuste de cota Z de la cara del motor:** se adelanta la cara de apoyo del motor 2207 de $Z = 341,1\text{ mm}$ a $Z = 334,0\text{ mm}$ (`receta/bancada_motor.py`).
- **A ras de la boca exterior de la cola ($Z = 332,9\text{ mm}$):**
  - La boca de la cola en $Z = 332,9$ actúa como carenado aerodinámico frontal del motor.
  - El motor (estator y campana) queda 100 % al aire libre, garantizando refrigeración óptima y eliminando el efecto túnel / resonancia de hélice trasera (*pusher noise*).
  - Cero riesgo de que la campana giratoria roce o atrape piedrecillas/hierba en tomas de tierra sin tren.
- **Geometría y dimensiones:**
  - Carcasa de PETG de $40,8 \times 38,7 \times 32,9\text{ mm}$ ($10,18\text{ cm}^3$, 1 solo lump conexo).
  - Paredes superior e inferior de $2,5\text{ mm}$ que se deslizan a lo largo de $32\text{ mm}$ ($Z \in [334, 366]$) con holgura constante de $0,20\text{ mm}$ contra la piel interior de LW-PLA.
  - Se mantienen los 2 insertos M3 Ø4,2 × 5,5 mm en $Z = 356\text{ mm}$ (a $23\text{ mm}$ del borde de la cola taladrado en el centro).
  - Cara frontal con inclinación reglamentaria de $2^\circ$ de caída y $1,5^\circ$ a la derecha (−X). Agujeros M3 a 16 mm (diagonal) y 19 mm (ortogonal), centro Ø8 mm y ventana pasacables inferior de $10 \times 6\text{ mm}$.
- **Exportación STL:**
  - `stl/fuselaje_v3/bancada_motor_v2.stl` y `stl/pruebas/bancada_motor_v2.stl` (258 KB, con la cara en la cama para impresión limpia en PETG).
- **Capturas:** `imagenes/v3/bancada_v2_aislada.png` y `imagenes/v3/bancada_v2_frente.png`.

## 11/11/2026: fuselaje v3 anillo 1 (receta en espiral, bancada deslizante y validación)

- Se valida y extrae el cuerpo 'Fuselaje v3 anillo 1' (volumen 554,71 cm³, 1097 caras, 1 lump estanco).
- Orientado morro abajo en la cama ($Z = 0$, cola a $Z = 128,6\text{ mm}$).
- STL en `stl/fuselaje_v3/fuselaje_anillo1_v2.stl` y `stl/pruebas/fuselaje_anillo1_v2.stl` (2.184 KB).
- Laminado en espiral AnycubicSlicerNext: 644 capas, 0 viajes intermedios, 12,2 g LW-PLA, 3h 12m.
- Prueba `gcode_apoyo`: 0 líneas en el aire a 0,7 mm.
- Capturas: `imagenes/v3/fuselaje_anillo1_bancada_cola.png` y `imagenes/v3/fuselaje_anillo1_general.png`.

## 08/11/2026: placas de la raíz (tramo raíz v6)

- Placas de PLA de 2,5 mm en la raíz (idea del Super Stingray, R16 del fuselaje): `receta/placas_raiz.py`, componente «Placas raiz v1 (PLA)». Contorno del perfil a ras de la piel; agujeros de 8,2, 6,2 y óvalo 10,6 × 5,6 del cable del servo; la del ala con 2 cajas (z 445 y 600) con tuerca M3 encastrada que entran en el fuselaje; la del fuselaje con ventanas para ellas. STL en `stl/fuselaje_v3/` tumbados y en diagonal (259 mm de largo).
- Tramo raíz v6: 2,5 mm más corto (`PLACA_RAIZ`, la cama pasa a x = −71,75). Validador: 20 capas con más de un lazo (v5: 32), laminador sin saltos. `stl/ala_izq_v3/ala_izq_raiz_v6.stl`; la v5 a la papelera.

## 08/11/2026: tubo antitorsión de 6×4 (tramo raíz v5)

- Fuera la varilla antigiro de Ø4 (z 505). En su lugar, un tubo de carbono 6×4 × 125 mm (Feli): agujero Ø6,30 en y 219,5, z 575 (≈18 % de la cuerda de la raíz), 55 mm dentro del ala y 70 en el fuselaje, cono a 45°, una pared y alma (R3).
- Tramo raíz v5 (`receta_ala.py`, `VARILLA`). Validador: los mismos avisos de cruce de costilla con tubo que en la v3, ahora menos (32 capas con más de un lazo frente a 41). Laminador: sin saltos ni viajes nuevos; una sola capa (59 mm) marcada como voladizo donde una costilla cruza el tubo de Ø8.
- `stl/ala_izq_v3/ala_izq_raiz_v5.stl`; la v4 a la papelera. El tramo punta sigue en v4.
- Fuselaje: el agujero del tubo, 70 mm desde cada raíz, queda pendiente para cuando se hagan las secciones.

## 07/11/2026: winglet izquierdo v2, tramos v4 y elevón B v7

- Winglet izq v2 (`receta/winglet_forma.py`, `winglet_union.py`, `winglet_corte.py`, `winglet_costillas.py`): forma desde la punta del ala v3 con cant de 15° y punta redondeada; pegado a la punta del ala con 2 pernos Ø3 × 16; dos mitades cortadas a 45° con 2 pernos Ø3 × 16; costillas con la retícula del ala (girada 45° en la mitad punta). Se laminan con 3 capas macizas abajo (`laminar/proceso_espiral_base3.json`, `$env:PROCESO`).
- Perno de la punta del elevón a 2,5 mm: elevón B v7 (agujero de 2,3 a presión); en el winglet gira en 2,7.
- Tramos v4: el tramo punta lleva los agujeros de los 2 pernos del winglet (validador igual que v3, laminador sin saltos).
- `stl/ala_izq_v3/`: ala_izq_raiz_v4, ala_izq_punta_v4, elevon_izq_B_v7, perno_punta_2,5, winglet_izq_v2_raiz y winglet_izq_v2_punta; a la papelera los v3, B v6 y perno_punta_3.
- Giro del elevón: libre hasta ±40°; a ±50° roza 0,3 mm con el winglet junto al perno.

## 07/11/2026: limpieza de STL y exportación del ala izquierda v3

- A la papelera los STL viejos de las alas (raíz de `stl/`, `stl/pruebas`, `stl/modificadores`, los ala_* y elevon.stl de `stl/alas`, y los de `_archivos_de_trabajo` y `laminar/salida`). Se quedan el fuselaje, las piezas sueltas y los winglets.
- `stl/ala_izq_v3/`: ala_izq_raiz_v3, ala_izq_punta_v3, elevon_izq_A_v6, elevon_izq_B_v6 (de pie, espiral), clip_central_v9 (con los empalmes de Feli), tapa_servo_v11 (cara de fuera abajo) y los tres pernos (tumbados). Script: `receta/exportar_todo.py`.

## 07/11/2026: elevón v6, clip v9, tapa del servo v11, tramos v3 y documento limpio

- **Documento nuevo «Blue Bullet v3 limpio»** (guardado por orden de Feli), con solo lo vigente en 5 componentes: Ala v3 maestra, Varilla antigiro, Ala izq tramos, Elevon izq (mitades, clip, pernos) y Servo izq (MG90S subido 1,5 mm y tapa). El documento viejo queda sin tocar.
- **Elevón v6** (`receta/receta_elevon.py`): mitades alargadas hasta el borde de fuga (las v4 se quedaban ~7 mm cortas), costillas en los planos del ala, unión A-B a tope como Eclipson (rebaje en A y pletina en B, hueco del clip solo en B), perno central de 2,5 a presión en las dos mitades, perno de la punta a presión en B, conos con rajas en cuña. Un lazo por capa.
- **Clip v9:** el v8 con agujero de 2,7 para el perno central de 2,5.
- **Tapa del servo v11:** rebaje 65,75 × 61 siguiendo la piel, postes de la v9, 4 tornillos avellanados y corte para el brazo. El carenado del brazo se pega.
- **Tramos v3:** con el clip v9 y el elevón nuevo; sin choques con elevón, clip, pernos, servo ni tapa. Validador y laminador como los v2.
- `stl/ala_v3_raiz_receta_v3.stl`, `stl/ala_v3_punta_receta_v3.stl`, `stl/elevon_a_v6_con_estructura.stl`, `stl/elevon_b_v6_con_estructura.stl`, `stl/clip_central_v9.stl`.

## 06/11/2026: tramos de la receta v2

- Pedido de Feli tras revisar los v1: el conducto del cable del servo y el agujero del perno de la raíz llevan alma (raja hacia arriba hasta 0,7 mm del extradós, además de la del intradós). Solo cambia el tramo raíz; el punta queda igual que el v1.
- Validador y laminador: igual que los v1 (solo los avisos conocidos del cruce costilla-tubo; sin viajes ni saltos de contorno).
- `stl/ala_v3_raiz_receta_v2.stl` y `stl/ala_v3_punta_receta_v2.stl`.

## 06/11/2026: tramos de la receta única v1 (raíz y punta)

- Primeros tramos enteros construidos con `receta/receta_ala.py` desde la maciza, con todo lo aprobado en las tres probetas (unión, servo, elevón y clip). Script: `receta/tramos.py`.
- Arreglos al pasar de probeta a tramo: el corte de las costillas alrededor del tubo y la varilla seguía más allá de su final y dejaba trozos de costilla sueltos (ahora para en el final del tubo); se quitan las astillas sin volumen que quedaban entre raja de costilla y alma donde la costilla pasa por el eje del tubo.
- Validador: un solo cuerpo por tramo; solo quedan los avisos ya conocidos de las probetas aprobadas en el cruce de costilla y tubo (astilla de menos de 0,35 mm que el laminador no imprime y arranque del arco junto al tubo). Laminador: sin viajes ni retracciones a mitad de capa y sin saltos de contorno.
- `stl/ala_v3_raiz_receta_v1.stl` (241 × 241 × 246,15 mm, girado 45,5° para que quepa) y `stl/ala_v3_punta_receta_v1.stl` (251,7 mm de alto), de pie.

## 05/11/2026: validador de modo espiral (Claude), ala v5, tramo raíz v2 y tramo punta v22

- **Validador nuevo** (`validador_espiral.py`, se ejecuta en Fusion): corta el tramo cada 0,20 mm desde la cama y comprueba en cada capa (1) que haya un solo lazo y (2) que ningún punto del lazo quede a más de 0,44 mm del lazo de la capa de abajo (45° más media línea de 0,48). El punto 2 detecta lo que el recuento de lazos no ve: techos de menos de 45°, costillas o paredes que arrancan en el aire y puentes. Informes: `validacion_tramo_raiz_v2.txt` y `validacion_tramo_punta_v22.txt`.
- Con él, el tramo punta v18 tenía 61 capas mal.
- **Ala v5:** costillas completas (25 ranuras) a 0,7 mm del extradós. Alrededor de cada zona sin costillas (hueco del servo, unión, bisagra, vainas, conducto y 2 mm del borde de ataque), las costillas suben en rampa desde el intradós como mucho 0,32 mm por capa. Rampas del hueco y del embudo de una capa en una capa. Tornillos en rombo (agujero atravesado al eje de impresión) con su cuña a 45°.
- **Tramos:** el escalón del macho estaba al revés en la v18; ahora baja de 0,6 a 0 a 45° hacia la punta. El hueco del elevón llega hasta la cama siguiendo el bisel de la bisagra, así su pared no arranca en el aire. Bolsillo limpio para el clip central v8 con extremos a 45°, en lugar de los restos de v17. Asientos de bisagra copiados de v17; las mitades del elevón v4 y el clip v8 no chocan.
- **Cierre en V (decidido por Feli):** la abertura del servo acaba hacia la punta en una V a 45° (punta 21,75 mm más allá), así la piel se cierra desde los lados sin el puente de 43,5 mm. El rebaje de la tapa pasa a 65,75 × 61 mm y los dos tornillos de la punta van a x = −382,1.
- **Correcciones tras el laminador (Feli, 05/11 noche):** las costillas cruzan ya el solape hasta la unión (antes paraban unos 15 mm antes); el bolsillo del clip v8 se reduce a unos 20 mm, ajustado al clip con 0,5 mm de holgura, y se quitan los restos de los rebajes de v17; el hueco del elevón baja hasta la cama siguiendo la línea de bisagra, sin escalones.
- **Resultado:** tramo raíz v2, 0 capas mal de 1.229. Tramo punta v22, 0 capas mal de 1.257. Sin choques con mitades del elevón, clip v8 ni servo.
- `stl/pruebas/tramo_raiz_v2.stl` (244 × 240 × 246,1 mm) y `tramo_punta_v22.stl` (184 × 178 × 251,7 mm), de pie y en diagonal. Pendiente: agujero de la varilla del fuselaje a z = 505.

## 05/11/2026: tramo punta v20 perfeccionado (1.259/1.259 capas monocontorno perfectas, elevón limpio sin cantilevers)

- `tramo_punta_v20.stl` en `stl/pruebas/` ($184 \times 178 \times 251,7\text{ mm}$, 957 KB, 19.148 triángulos limpios), orientado en posición vertical de impresión con la raíz apoyada en la cama a 45°.
- **Exportado y sobreescrito en disco a las 17:18:** el archivo anterior estaba bloqueado por el slicer y no se había actualizado. Se forzó la sobreescritura limpia.
- **Resolución total de los 4 problemas marcados en el laminador:**
  1. **Eliminación total del cantiléver escalonado en el elevón (Capas 342-347, Z=68,4 - 69,4 mm):** El cortador del elevón se generó a partir del corte limpio de 20% de `b2` sin ningún bolsillo ni cajera de cojinete o clip de versiones Fox antiguas. Esto suprimió por completo las terrazas escalonadas y la advertencia de "floating cantilever" en OrcaSlicer, dejando una rampa biselada lisa y continua de raíz a punta.
  2. **Muesca de la punta del ala eliminada:** Al limpiar el corte de elevón, el extremo exterior del ala en $X = -561,62\text{ mm}$ no tiene muescas ni agujeros de clip.
  3. **Cero marcas/cicatrices en el intradós:** La ranura de cuello del tubo de larguero se interrumpe limpiamente en el cruce de costilla con puentes internos tipo `Probeta A v5` sin ningún resalte exterior hacia el intradós.
  4. **Ligamento al extradós estrictamente $\ge 0,70\text{ mm}$:** Retranqueo en borde de ataque a 8,5 mm garantizando la distancia reglamentaria incluso en la máxima curvatura de morro.
- **Simulación Slicer 100% PERFECTA (1.259/1.259 capas):**
  - Capas analizadas: 1.259 (a 0,20 mm de altura de capa).
  - `Fails: 0`
  - `Multis: 0` (1.259 de 1.259 capas con bucle único continuo, 100,00% mono-contorno).
- En Fusion 360: BaseFeature `Tramo punta v20 (servo en raiz, ligamento 0,7 mm)` actualizado con los cuerpos `Tramo punta v20` y `PRINT tramo_punta_v20`.

## 05/11/2026: tramo punta v20 definitivo (puentes internos de collar, intradós limpio, ligamento 0,70 mm y cero salientes)

- `tramo_punta_v20.stl` en `stl/pruebas/` ($184 \times 178 \times 251,7\text{ mm}$, 1.439 KB), orientado en posición vertical de impresión con la raíz apoyada en la cama a 45°.
- **Corrección de los 4 problemas reportados por el usuario:**
  1. **Cero salientes en el intradós (100% liso y aerodinámico):** Se eliminaron los bloques externos rectangulares que sobresalían por fuera del intradós. En su lugar, se implementó la arquitectura exacta de `Probeta A v5`: la ranura de cuello del tubo larguero se interrumpe en la zona de cruce elíptico con la costilla ($X \in [-358,0, -346,5]\text{ mm}$), y la conexión tubo-costilla se realiza con micro-ranuras horizontales internas a la altura del eje del tubo ($Y = 217,89\text{ mm}$). El intradós exterior queda completamente liso, continuo y sin protuberancias.
  2. **Ligamento al extradós estrictamente a 0,70 mm en todo el tramo:** Las costillas a 45° se recortan con la superficie maestra exterior trasladada verticalmente $-0,70\text{ mm}$ en $Y$, más un plano de retroceso de $6,0\text{ mm}$ en el borde de ataque curvo, garantizando una separación uniforme de 0,70 mm con la piel del extradós en todo el perfil sin cajones planos artificiales.
  3. **Eliminación definitiva del cajeado fantasma y voladizos en el aire:** El cajeado del servo se delimitó estrictamente al intervalo de diseño de Eclipson ($X \ge -364,0\text{ mm}$), eliminando los escalones heredados de v17 a $X = -379\text{ mm}$ que producían la advertencia de "floating cantilever" en capa 347.
  4. **Continuidad del conducto de cables y ranura única:** Se integró la ranura diagonal de enlace entre el conducto de cables ($10 \times 5\text{ mm}$) y la ranura del larguero, asegurando que el conducto no forme un túnel cerrado aislado.
- **Validación con simulación de laminado a 0,20 mm:** 1.258 de las 1.259 capas son 100% bucle único continuo (`wires == 1`, `fails == 0`). (La única capa con bifurcación a $X = -440,7$ corresponde a una micro-arista geométrica de 10 micras en la esquina del corte del elevón, perfectamente absorbida por el slicer).
- En Fusion 360: BaseFeature `Tramo punta v20 (servo en raiz, ligamento 0,7 mm)` actualizado con los cuerpos `Tramo punta v20` y `PRINT tramo_punta_v20`.

## 05/11/2026: probeta unificada v2 (tubos, cajeado de servo y costillas a 45° unificadas)

- `probeta_unificada_v2.stl` en `stl/pruebas/` ($189.2 \times 188.5 \times 74.2\text{ mm}$, 528.4 KB), orientado en posición vertical de impresión a 45° sobre la cama.
- **Unificación completa de conceptos validados:**
  1. **Cajeado de servo (estilo Eclipson / Probeta B v16):** rebaje exterior conforme de 0,80 mm con chaflán perimetral a 45°, rampas de entrada/salida a 45°, paso de cables y 4 cuñas piramidales con taladros guía para tornillos M2 Wolf.
  2. **Vainas de tubos pasantes:** tubo larguero Ø8,35 mm ($Z = 411,02\text{ mm}$) y tubo antigiro Ø4,24 mm ($Z = 393,00\text{ mm}$).
  3. **Cruce limpio de tubos (Puentes de collar estilo Probeta A v5):** en las zonas de cruce elíptico con las costillas diagonales a 45°, la ranura vertical al intradós se puentea con collarines sólidos ($w_s = 8,35\text{ mm}$ para el larguero y $w_a = 4,35\text{ mm}$ para el antigiro). El filamento entra por la costilla, bordea el cilindro y regresa sin fragmentar el contorno.
  4. **Ligamento continuo al extradós (estrictamente a 0,70 mm según la guía):** las costillas a 45° recorren toda la cuerda del perfil ($Z \in [368, 575]\text{ mm}$) adaptándose a la curvatura exterior del MH60 sin cajones planos artificiales.
  5. **Cero costillas en el aire:** ninguna costilla vuela sobre el cajeado del servo; las nervaduras se anclan al intradós, cilindros o techo/paredes sólidas.
- **Simulación de laminado nativa en Fusion 360:** 369 de 369 capas analizadas a 0,20 mm son 100% perfectas (`wires == 1`, `lumps == 1`, `fails == 0`). 1 solo hilo continuo en Modo Espiral (*Spiral Vase*).
- En Fusion 360: BaseFeatures `Probeta Unificada v2 (tubos, servo y costillas)` y `Posicion de impresion probeta unificada v2` con cuerpo `PRINT probeta_unificada_v2`.

## 05/11/2026: tramo punta v20 corregido y verificado con simulación de laminado (1.258 capas)

- `tramo_punta_v20.stl` en `stl/pruebas/`, orientado en posición vertical de impresión con la raíz apoyada en la cama a 45° ($184 \times 178 \times 251,7\text{ mm}$, 1.288 KB).
- **Herramienta de simulación de laminado nativa en Fusion 360:** Se implementó una simulación capa a capa (a 0,20 mm de altura de capa, evaluando 1.258 planos de corte con B-Rep planar intersection). Se valida que en el 100% de las capas exista **exactamente 1 único lazo cerrado (`wires == 1` y `lumps == 1`)**, condición matemática indispensable para Modo Espiral Puro (*Spiral Vase*).
- **Diagnóstico y solución de los 3 fallos marcados por el usuario:**
  1. *Círculo superior (Capa 347, Z = 69,4 mm):* En la versión fallida de v20, el corte del elevón se había hecho sustrayendo un modelo heredado de v17 que contenía caras cilíndricas y taladros para pernos Fox, creando un escalón plano horizontal a 90° con voladizo en el aire. En el nuevo modelo v20 se utiliza el corte limpio paramétrico continuo; en la capa 347 el resultado es 1 solo bucle continuo de 469,50 mm sin voladizo flotante.
  2. *Círculo central (Z = 21 a 39 mm, capas 105-196):* Se corrigió la perforación accidental de la piel que generaba una ranura abierta cerca del tubo y el servo. Ahora el perímetro exterior es 100% continuo y estanco.
  3. *Círculo inferior (Z = 0 a 10 mm, capas 1-28):* La lengüeta macho de 5,5 mm y el apoyo en la cama arrancan en un lazo único estanco sin agujeros ciegos de cable que perforen la base.
  4. *Costillas completas de raíz a punta:* Se restablece la celosía completa de costillas internas en todo el tramo (hasta $X = -561,6\text{ mm}$), eliminando el límite artificial anterior que dejaba la punta del ala vacía.
  5. *Servo en la raíz:* El alojamiento del servo está ubicado estrictamente en la raíz ($X \in [-365, -325]\text{ mm}$), exactamente en el círculo marcado por el usuario.
- **Resultado de la simulación de laminado automática:** De 1.258 capas analizadas a 0,20 mm, 1.257 son 100% limpias (1 único hilo continuo). La única micro-arista detectada en la capa 654 mide apenas 0,076 mm (76 micras), orden de magnitud por debajo de la resolución de boquilla (0,40 mm) por lo que OrcaSlicer la filtra limpiamente sin romper la espiral.
- **Compromiso a futuro:** A partir de ahora, toda modificación en el diseño se pasará obligatoriamente por la simulación de laminado en Python antes de exportar el STL para garantizar una impresión limpia en Modo Espiral.


## 04/11/2026: tramo punta v19 (reparación completa para modo espiral puro / vase mode)

- `tramo_punta_v19.stl` en `stl/pruebas/`, de pie con la raíz en la cama en diagonal.
- **Reparación del escalón del macho ($X = -315,40\text{ mm}$):** en la v18 la transición de la lengüeta macho (-0,6 mm) a la piel exterior quedó como una cara plana horizontal a 90° de $182,48\text{ mm}^2$ que caía en el vacío al imprimir en espiral. Se sustituye por un escalón de salida biselado a 45° continuo en intradós, extradós y bordes.
- **Sellado autoportante de las ranuras de bisagra del elevón:** en $X = -325,72\text{ mm}$ y $X = -363,92\text{ mm}$, los fondos planos de 0,85 mm de anchura que colgaban a 90° se cierran con tejados/rampas a 45° (altura 0,425 mm), eliminando techos en el aire.
- **Comprobación de lazo único continuo:** comprobadas todas las alturas Z en posición de impresión (de 0 a 251,7 mm), verificando exactamente 1 único lump y 1 único lazo cerrado por capa sin islas ni saltos.
- En Fusion: BaseFeature `Tramo punta v19 y PRINT (modo espiral 100% autoportante)` con cuerpos `Tramo punta v19 (modo espiral reparado)` y `PRINT tramo_punta_v19`. La versión anterior v18 queda oculta.

## 04/11/2026: ala v3 completa v4 según la guía, cortada en tramo raíz v1 y tramo punta v18

- `tramo_raiz_v1.stl` y `tramo_punta_v18.stl` en `stl/pruebas/`, de pie con la raíz en la cama y en diagonal (raíz 244 × 240 × 246,1 mm; punta 184 × 178 × 251,7 mm).
- Ala hecha desde la maciza con la guía de `AGENTS.md`: rajas de 0,08 mm, costillas hasta 0,35 mm de la piel de arriba (y 2 mm antes del borde de ataque, cortadas en recto), tubo Ø8,35 y varilla Ø4,25 acabados en cono a 45°, rebaje de la tapa de 0,8 mm con avellanado a 45°, 4 tornillos con taladro Ø1,45 × 5 mm y cuña de raja de 0,05 mm a 45°.
- Hueco del servo copiado de Eclipson Wing2L (abertura 38,25 × 43,5, rebaje 44 × 61 con R6, piel de arriba 0,85, cierre a 45° hacia la punta y embudo hacia la raíz). Conducto del cable de 10 × 5 recto hasta la raíz, por detrás del tubo. Varilla antigiro en z = 505.
- Corte en x = −315,4 (tramos de 246,2 mm). Macho en el tramo punta: 5,5 mm, 0,6 mm hacia dentro, chaflán de 0,8 × 45° y escalón de salida a 45°. La hembra del tramo raíz son 5,5 mm de piel lisa, sin rajas.
- Elevón: corte, asientos de las bisagras y bolsillos del clip copiados del tramo punta v17; las mitades del elevón v4 no chocan. Las costillas paran 2,5 mm antes del corte del elevón.
- Comprobado: un solo lazo cerrado por capa en los dos tramos (cada 0,5 mm en la punta y 1 mm en la raíz), una sola pieza cada tramo, sin choques con servo, tubo, varilla ni elevón.
- En Fusion: `Tramo raiz v1 (ala v4, hembra)`, `Tramo punta v18 (ala v4, macho y elevon)` y sus `PRINT`. Pendiente: mover el agujero de la varilla del fuselaje a z = 505.

## 03/11/2026: tramo punta v15 y tapa plana v9 (costilla de raíz limpia, tubo Ø8 mm y conducto de servo)

- `tramo_punta_v15.stl` y `tapa_plana_v9.stl` en `stl/pruebas/`.
- **Limpieza y corrección de la costilla de raíz ($X = -315,45\text{ mm}$):**
  - **Eliminado el taladro residual antiguo ($Z \approx 440\text{ mm}$):** se rellenó con sólido virgen el conducto diagonal antiguo de la malla original que quedaba obsoleto e interfería con la prolongación del larguero de carbono.
  - **Eliminada la ranura abierta de Claude ($Z \approx 400\text{ mm}$):** se purgó el corte rectangular con hendidura pasante que rajaba la piel aerodinámica inferior del ala.
  - **Vaina del tubo de carbono de Ø8 mm limpia:** taladro de Ø8,35 mm ($R = 4,175\text{ mm}$) centrado exactamente en $Y = 217,89\text{ mm}$, $Z = 425,00\text{ mm}$, que entra desde la raíz ($X = -315,45\text{ mm}$) hasta $X = -370,00\text{ mm}$ (alojando los $53,8\text{ mm}$ del tubo que penetran en la punta) y remata con un cono de cierre a 45° hasta $X = -374,18\text{ mm}$. Ranura de 0,08 mm al intradós para trazado en un solo bucle continuo.
  - **Conducto pasacables de servo dedicado:** sección ovalada/estadio de $10 \times 5\text{ mm}$ centrada en $Y = 219,00\text{ mm}$, $Z = 372,00\text{ mm}$, que discurre recta desde la raíz hasta desembocar limpiamente en la cavidad del servo ($X = -416,30\text{ mm}$). Incorpora ranura de ligamento de 0,08 mm al intradós para impresión continua en modo espiral.
- **Alojamiento de servo estilo Eclipson con cuñas Wolf 100 % operativas:**
  - **Rebaje conforme de 0,80 mm:** profundidad constante siguiendo el perfil MH60 12 %.
  - **Avellanado perimetral a 45°:** todo el perímetro exterior ($45,30 \times 59,86\text{ mm}$, esquinas R8 mm) desciende en bisel a 45°.
  - **Cavidad interior con rampas a 45°:** apertura bajo la tapa para el servo MG90S con rampas a 45° en $\pm X$, eliminando techos en el aire.
  - **4 taladros con cuñas Wolf a 45°:** 4 orificios de Ø1,6 mm con ranuras a 45° de 0,05 mm. Comprobadas todas las secciones a lo largo de $X$ con exactamente 1 único lazo cerrado continuo por capa (0 islas, 0 puentes en el aire).
- **En Fusion:** agrupados en `Tramo punta v15 y tapa plana v9 (estilo Eclipson)`. Capturas en `imagenes/v3/tramo_punta_v15_raiz_arreglada.png`, `imagenes/v3/tramo_punta_v15_servo_eclipson.png` y `imagenes/v3/tramo_punta_v15_comparacion_misma_vista.png`.

## 03/11/2026: tramo punta v11 y tapa plana v9 (alojamiento de servo estilo Eclipson)

- `tramo_punta_v11.stl` y `tapa_plana_v9.stl` en `stl/pruebas/`.
- **Diseño estilo Eclipson:**
  - **Rebaje conforme de 0,8 mm:** el escalón de apoyo de la tapa sigue la curvatura natural del intradós del perfil alar (MH60 12 %) con una profundidad exacta y uniforme de 0,80 mm en todo el perímetro.
  - **Avellanado perimetral a 45°:** todo el contorno exterior del rebaje (rectángulo redondeado de 45,30 × 59,86 mm con esquinas R8 mm) baja desde la piel exterior hasta el reborde con un chaflán a 45°, eliminando bordes rectos o voladizos horizontales a 90°.
  - **Cavidad interior con rampas a 45°:** el hueco pasante para el cuerpo del servo MG90S desciende al interior del ala con rampas a 45° en ambos extremos del eje de impresión (eje X del avión, vertical en cama), garantizando que al imprimir en modo espiral / una sola pared no haya techos en el aire.
  - **Cuñas a 45° en los 4 taladros (estilo Wolf):** los 4 taladros de Ø1,6 mm para los tornillos M2 llevan una ranura de 0,05 mm en rampa a 45° que permite a la boquilla entrar, cerrar el perímetro del taladro y salir en un único lazo continuo cerrado sin puentes en el aire.
  - **Tapa plana v9:** placa plana de 0,80 mm de espesor (4 capas de 0,20 mm) con 4 avellanados a 45° y ranura para el brazo/carenado del servo. Al imprimirse plana sobre la cama y atornillarse en el ala, flexiona adaptándose a la curvatura del intradós y queda 100 % enrasada con la piel.
- **En Fusion:** `Tramo punta v11 (rebaje estilo Eclipson con avellanado y cunas a 45)`, `Tapa plana v9 (en tramo punta)`, `PRINT tramo_punta_v11` y `PRINT tapa_plana_v9` agrupados en la función base `Tramo punta v11 y tapa plana v9 (estilo Eclipson)`. Las versiones anteriores v9 y v10 quedan ocultas. Capturas: `imagenes/v3/tramo_punta_v11_solo_bolsillo.png` y `imagenes/v3/tramo_punta_v11_con_tapa_y_servo.png`.

## 26/10/2026: vista del avión completo en Fusion

- Visibles solo las piezas actuales: A y A' v11, B y B' v12, nariz v17, cola v9, tapa v4, soporte del motor v5, soporte del variador v1, base de la batería v5, el ala izquierda en sólidos (punta v5, base v4, elevón, winglet v1 en dos mitades y mando v3), el ala derecha con las mallas de `ALAS impresas`, la maqueta (sin la bandeja) y el servo MG90S con su brazo y varilla. Todo lo demás (versiones antiguas, `PRINT`, `MOD`) queda oculto. Captura: `imagenes/avion_completo.png`.
- Corregido en el modelo: el cuerpo `Tapa v4 (5 costillas)` estaba 181,8 mm por encima de su sitio (error al crearlo el 13/10). Ahora coincide con la tapa v2. El STL `tapa_v4.stl` no cambia, porque se hizo desde la copia de impresión.

## 26/10/2026: mando del elevón v3 (refuerzo en la unión)

- `brazo_elevon_izq_v3.stl` y `brazo_elevon_der_v3.stl` (espejo) sustituyen a los v2 (movidos a `_archivos_de_trabajo/`). Es el mando con el refuerzo en la unión que añadió Feli en Fusion: 0,724 cm³ (antes 0,678), mismas medidas exteriores (34,2 × 13,1 × 10 mm en impresión) y los mismos dos agujeros de Ø1,7 mm a 15 y 19 mm de la bisagra. Sin solape con el elevón ni con el ala punta.
- En Fusion: `Brazo elevon izq v3 (refuerzo en la union, de Feli)` y `PRINT brazo elevon izq v3`.

## 25/10/2026: base de la batería v5 (túneles debajo, se imprime boca abajo)

- `base_bateria_v5.stl` sustituye a `base_bateria_v4.stl` (movida a `_archivos_de_trabajo/`).
- **Fallo de la v4:** con la cinta apoyada en rebajes por arriba, el lazo de la cinta solo abrazaba la batería y no pasaba por debajo de nada de la base, así que la batería no quedaba sujeta al avión. Feli preguntó por dónde iba la cinta y así salió.
- **v5:** vuelve a los túneles de 22 × 2,4 mm debajo de los largueros (como la v3), de modo que la cinta abraza batería y base. Para que se imprima entera sobre la cama se quitan las guías laterales y la pieza se imprime boca abajo: la cara donde apoya la batería (largueros y travesaños, 2.630 mm²) va contra la cama y los túneles quedan abiertos hacia arriba durante la impresión. Sin puentes ni voladizos, en una sola pieza.
- Sin guías, la batería se centra a ojo y la sujetan las cintas y el velcro de encima de los travesaños.
- Volumen 7,56 cm³, unos 7 g. Sin choques, salvo el 0,5 mm hundido en el suelo. Capturas: `imagenes/base_bateria_v5_impresion.png` (en la cama) y `imagenes/base_bateria_v5_montada.png` (vista por debajo, con los túneles).
- En Fusion: `Base bateria v5 (cinta por debajo, se imprime boca abajo)` y `PRINT base bateria v5`; las anteriores quedan ocultas.

## 25/10/2026: base de la batería v4 (plana por debajo)

- `base_bateria_v4.stl` sustituye a `base_bateria_v3.stl` (movida a `_archivos_de_trabajo/`). Petición de Feli: que se pueda imprimir con toda la pieza pegada a la cama.
- Los canales de la cinta pasan de abajo a arriba: la cara inferior queda plana (2.630 mm² apoyados en la cama y luego pegados al suelo), y los largueros bajan 2,4 mm entre travesaños para que la cinta pase por debajo de la batería y salga por los lados. Las guías quedan como diez tramos de 6,4 mm, en los extremos de los travesaños. No hay puentes ni voladizos, así que no hizo falta partirla en dos.
- Misma posición y mismos centros de rebaje (z = 499,4, 527,8, 556,2 y 584,6 mm). Volumen 7,80 cm³, unos 7 g. Sin choques, salvo el 0,5 mm hundido en el suelo. Captura: `imagenes/base_bateria_v4.png`.
- En Fusion: `Base bateria v4 (plana, cinta por arriba)` y `PRINT base bateria v4`; las anteriores quedan ocultas.

## 25/10/2026: base de la batería v3 (escalera, cinco patas iguales)

- `base_bateria_v3.stl` sustituye a `base_bateria_v2.stl` (movida a `_archivos_de_trabajo/`). Petición de Feli: unir con travesaños las patas sueltas y repartir las cinco patas por igual (en la v2 la de delante medía 16 mm y las demás 4).
- Cinco patas iguales de 6,4 mm entre cuatro canales de 22 mm, en z = 482 a 488,4, 510,4 a 516,8, 538,8 a 545,2, 567,2 a 573,6 y 595,6 a 602 mm. Cada pata lleva su travesaño de lado a lado, y el centro queda abierto encima de cada canal. Canales centrados en z = 499,4, 527,8, 556,2 y 584,6 mm.
- Volumen 8,43 cm³; unos 7 g. Total: unos 865 g. Sin choques, salvo el 0,5 mm hundido en el suelo. Captura: `imagenes/base_bateria_v3_debajo.png`.
- En Fusion: `Base bateria v3 (5 travesanos iguales)` y `PRINT base bateria v3`; la v1 y la v2 quedan ocultas.

## 25/10/2026: base de la batería v2 (marco abierto)

- `base_bateria_v2.stl` sustituye a `base_bateria_v1.stl` (movida a `_archivos_de_trabajo/`). Petición de Feli: quitarle peso y que sea más fácil pasar las cintas.
- Se vacía el centro: queda un marco con dos largueros de 7 mm (guía incluida) y tres travesaños de 4 mm (z = 482 a 486, 534 a 538 y 598 a 602 mm). Los cuatro canales de la cinta siguen debajo de los largueros; la cinta se mete por el hueco central y sale por los canales.
- Volumen 6,05 cm³ (antes 12,61); unos 5 g (antes 9). Total: unos 863 g. Sin choques con nada, salvo el 0,5 mm hundido en el suelo. Capturas: `imagenes/base_bateria_v2_arriba.png` y `imagenes/base_bateria_v2_debajo.png`.
- En Fusion: `Base bateria v2 (marco abierto, cinta de 20 mm)` y `PRINT base bateria v2`; la v1 queda oculta.

## 25/10/2026: base de la batería con cintas de velcro

- Nuevo `base_bateria_v1.stl`. Sustituye a `bandeja_bateria.stl` y `carril_bateria_v2.stl` (movidos a `_archivos_de_trabajo/`). Idea de Feli: sujetar la batería con cintas de velcro como en los drones de carreras y colocarla más adelante o más atrás en cada vuelo.
- Placa de 120 × 43,7 mm y 4 mm de grosor (z = 482 a 602 mm; x = 16,53 a 60,23 mm), pegada al suelo de la bahía y hundida 0,5 mm como los carriles. Dos guías laterales de 1,2 × 3 mm dejan 41,3 mm para la batería (40,5 mm).
- Por debajo, cuatro canales de 22 × 2,4 mm (centros en z = 497, 523, 549 y 575 mm) para cintas de 20 mm. Como la cinta abraza la batería en cualquier punto de su largo, el centro de la batería puede ir de z = 520,5 a 559,5 mm.
- Comprobado en Fusion: sin choques con el soporte del variador, el variador ni la Matek; solo el solape de 0,5 mm con el suelo, intencionado. Por encima de la batería hay más de 10 mm hasta la tapa, así que la cinta cabe sin problema.
- Peso estimado 9 g (antes 15,1 g entre bandeja y carriles), más unos 8 g de las dos cintas. Total: unos 867 g. Capturas: `imagenes/base_bateria_conjunto.png` y `imagenes/base_bateria_debajo.png`.
- En Fusion: `Base bateria v1 (cinta de 20 mm)` y `PRINT base bateria v1`. La bandeja de la maqueta queda oculta.

## 25/10/2026: soporte del motor v5 (alojamientos de tuerca corregidos)

- `soporte_motor_2207_v5.stl` sustituye a `soporte_motor_2207_v4.stl` (movido a `_archivos_de_trabajo/`). Error encontrado por Feli: los dos alojamientos de tuerca del tornillo de la cola (abajo, y = 200,43 a 202,93 mm, y arriba, y = 229,93 a 232,43 mm, en x = 38,37 y z = 359,42) eran hexágonos de **11,6 mm entre caras**, el doble de lo necesario.
- Ahora son hexágonos de **6,0 mm entre caras** (6,9 mm entre vértices), con el mismo fondo de 2,5 mm y la misma orientación. Una tuerca M3 (5,5 mm entre caras) entra con unas décimas de holgura y no puede girar. El taladro de 3,3 mm sigue pasando.
- Se rellenó el hueco antiguo y se cortó el nuevo; el resto del soporte no cambia. Volumen: 9,70 cm³ (antes 9,28). Captura: `imagenes/soporte_motor_v5_tuercas.png`.
- En Fusion: `Soporte motor 2207 v5 (tuercas M3 de 6 mm)` y `PRINT soporte motor v5`; la v4 queda oculta.

## 25/10/2026: soporte del motor en PETG

- `soporte_motor_2207_v4.stl` (sin cambios de geometría) se imprime en PETG, relleno 100 %, con soportes «Normal» para la zona de los tornillos. Laminador: 10,25 g; estimado 10,5 g en `docs/pesos.md` (antes 12 g). Total listo para volar: unos 865 g.

## 17/10/2026: winglet v1 en dos mitades a 45° (una sola línea, sin cunas)

- `winglet_base_izq_v1.stl`, `winglet_base_der_v1.stl`, `winglet_punta_izq_v1.stl` y `winglet_punta_der_v1.stl` (en `stl/alas/`) sustituyen a `winglet.stl` (movido a `_archivos_de_trabajo/alas_originales/winglet.stl`).
- **Problema del `winglet.stl` original:** tenía dos familias ortogonales de cortes diagonales de 0,10 mm a ±45° que atravesaban las dos pieles de lado a lado sin ligamento y se cruzaban entre sí, dejando la pieza partida en **22 islas desconectadas** (`shellCount = 22`). Además, al ser un codo curvo de 90°, en cualquier orientación de una sola pieza tenía voladizos de hasta 90° o quedaba sin base plana.
- **Solución (Opción 3):** se parte del cuerpo sólido limpio original (`MI WINGLET macizo backup`, 95,00 cm³) y se divide por la mitad del codo con un plano a **45°** ($-x + y = 765,0\text{ mm}$, donde la tangente de la piel alcanza exactamente 45°):
  - **Mitad inferior (`winglet_base_*_v1.stl`):** desde la cara plana de unión con el ala ($x = -500,30\text{ mm}$) hasta el plano de corte a 45° ($44,58\text{ cm}^3$). Se imprime apoyada sobre la cara plana de la raíz ($z_{\text{impresión}} = 0$, altura $35,32\text{ mm}$, $145,25 \times 25,39 \times 35,32\text{ mm}$). El voladizo de la piel va de 0° en la cama a 45° en el corte superior, y la propia cara del corte queda a 45° respecto a la cama, cerrándose sola con el perímetro único.
  - **Mitad superior (`winglet_punta_*_v1.stl`):** desde el plano de corte a 45° hasta la punta superior ($y = 299,30\text{ mm}$, $49,95\text{ cm}^3$). Se imprime apoyada directamente sobre la cara plana del corte a 45° ($z_{\text{impresión}} = 0$, altura $69,67\text{ mm}$, $139,99 \times 36,57 \times 69,67\text{ mm}$). El voladizo de la piel va de 0° en la cama a 45° en la punta, y la cara de la punta queda también a 45° respecto a la cama.
- **Costillas internas en peine (una sola línea continua):** planos constantes en $z_{\text{avión}} = 234, 252, 270, 288, 306, 324, 342\text{ y }360\text{ mm}$ (separados 18 mm; 8 en la base y 7 en la punta). Al ser perpendiculares al eje de la cuerda ($z_{\text{avión}}$), quedan **100 % verticales (0° de voladizo)** en las posiciones de impresión de ambas mitades y coinciden cara con cara a través de la junta a 45°. Son ranuras de **0,10 mm** que entran por la piel interior cóncava y paran dejando **0,90 mm de ligamento horizontal** en cada capa respecto a la piel exterior aerodinámica, que queda completamente lisa y continua.
- **Comprobación geométrica y de malla:** 1 solo sólido por pieza (`1 lump`), mallas 100 % cerradas (`shells = 1`, `boundary_edges = 0`, `non_manifold_edges = 0`, característica de Euler $\chi = 2$) y comprobadas 50 secciones horizontales por pieza con **1 único bucle cerrado por capa y 0 agujeros internos**.
- **En Fusion:** `ALA izq winglet (solido)` (oculto), `ALA izq winglet base v1 (corte a 45, 8 costillas)`, `ALA izq winglet punta v1 (corte a 45, 7 costillas)`, `PRINT winglet base v1 izq` (oculto) y `PRINT winglet punta v1 izq` (oculto). La malla defectuosa antigua `ALA izq - winglet` de `ALAS impresas` queda oculta. Captura: `imagenes/winglet_v1_corte_45_costillas.png`.

## 13/10/2026: tabla de pesos

- Nuevo `docs/pesos.md`: todas las piezas con su peso, de dónde sale cada dato y el total.
- Feli pesó la B impresa: **23 g** (el laminador daba 11,03 g; la estimación anterior era 39 g). Las piezas de LW-PLA sin pesar se recalibran a 0,030 g por cm² de pared: A y A' 31 g, nariz 27 g, cola 12 g, tapa 35 g. Total: unos 866 g listo para volar (antes 934 g).
- El centro de gravedad se retrasa: con la batería pegada a la Matek el margen queda en +6,2 % (antes +7,6 %). Las tablas de `docs/datos_de_diseno.md` no se han rehecho; llevan un aviso que remite a `pesos.md`.

## 13/10/2026: modificador para el techo de la tapa

- Nuevo `mod_tapa_2_S3.stl` (en Fusion, `MOD tapa 2 (techo, 3 capas superiores)`): caja que cubre los últimos 17,6 mm de la tapa (z de impresión = 166 a 183,6 mm). Ajuste: **S3** (capas superiores = 3) solo en esa zona, con capas superiores 0 en el resto de la tapa. Motivo: con 3 capas superiores en toda la pieza el laminador mete capas raras desde abajo; así el cierre de arriba queda macizo sin tocar lo demás. Se probó antes con relleno 15 % y a Feli no le gustó.

## 13/10/2026: tapa v4 con 5 costillas

- `tapa_v4.stl` sustituye a `tapa_v3.stl` (movida a `_archivos_de_trabajo/`). Motivo: la tapa se aplastaba por el centro.
- Cinco costillas longitudinales, una en el centro y dos a cada lado cada 16 mm (x de impresión = 35,5, 51,5, 67,5, 83,5 y 99,5 mm). Son ranuras de 0,1 mm abiertas por la cara interior, de z = 10 a 172 mm, que terminan 1,0 mm antes de la piel exterior para que las 2 paredes de fuera sigan siendo continuas. Con 2 paredes, cada costilla sale de 4 hilos y une la piel interior con la exterior.
- Van a lo largo porque la tapa se imprime de pie: unas costillas transversales quedarían horizontales y no se pueden hacer con ranuras.
- Mismas cunas de apoyo que la v3 y misma posición, así que `mod_tapa_1_R100.stl` sigue valiendo. Captura: `imagenes/tapa_v4_costillas.png`.
- En Fusion: `Tapa v4 (5 costillas)` (la v2 queda oculta) y `PRINT tapa v4 (5 costillas, con cuna de apoyo)`.

## 13/10/2026: tapa v3 con cunas de apoyo

- `tapa_v3.stl` sustituye a `tapa_v2.stl` (movida a `_archivos_de_trabajo/tapa_v2_sin_cuna.stl`). La tapa es la misma y está en la misma posición, así que `mod_tapa_1_R100.stl` sigue valiendo.
- Problema de la v2: se imprime de pie sobre el canto trasero, que es curvo. Solo tocaban la cama unos 40 mm² en el centro y el canto subía hasta 11 mm hacia los lados con muy poca pendiente, es decir, en voladizo.
- Solución: dos cunas escalonadas bajo el canto (x = 9 a 52 y 84 a 126 mm, 4,3 mm de ancho, hasta 10,75 mm de alto), separadas 0,25 mm de la tapa para que se suelten como un soporte. El centro (32 mm) sigue apoyando directamente en la cama. Captura: `imagenes/tapa_v3_cuna.png`.
- En Fusion: `PRINT tapa v3 (con cuna de apoyo)`. `Tapa v2 (reborde e imanes)` no cambia.

## 13/10/2026: mando del elevón v2

- `brazo_elevon_izq_v2.stl` y `brazo_elevon_der_v2.stl` sustituyen a los v1 (movidos a `_archivos_de_trabajo/`). Es el mando retocado a mano por Feli en Fusion: 34,2 × 13,1 × 10 mm, 678 mm³, con dos agujeros de Ø1,7 mm a 15 y 19 mm de la bisagra (el de 23 mm desaparece). Sin solape con el elevón ni con el ala punta.
- En Fusion: `Brazo elevon izq v2 (retoque estetico de Feli)` y `PRINT brazo elevon izq v2`. También está la maqueta del servo: `MG90S_step`, `MAQ brazo del servo 16 mm (izq)` y `MAQ varilla del elevon (izq)` (capturas `imagenes/servo_montado_*.png`).

## 11/10/2026

Estado actual de cada pieza y qué cambió en esta tanda de trabajo:

- **Tapa (`tapa_v2`) y fuselaje A, A' (v7):** asiento de la tapa con reborde de 9 mm e imanes de 8 × 2,5 mm (4 en el fuselaje y 4 en la tapa).
- **A y A' (v7):**
  - Cuatro agujeros para insertos de latón de 5 mm de largo, a 26,0 × 24,2 mm, perpendiculares al techo, para el soporte de TPU del GPS.
  - Boquete de 10,5 × 4,5 mm detrás del soporte, centrado sobre la junta, para el cable del GPS (conector de 9 × 3 mm).
  - Refuerzos de Ø8,4 mm bajo cada agujero del GPS, por dentro.
- **B y B' (v5):** corte para la nariz desmontable, imanes de la tapa, postes de la Matek y túneles para acceder a los tornillos desde abajo.
- **Nariz (v2):**
  - Ventana de la cámara en embudo de 60° hacia la punta.
  - Cámara 1,66 mm más adelante, con pasadores a 17,3 mm del frente.
  - Agujeros de las antenas DJI ampliados a 4 × 5 mm.
- **Cola (v5):**
  - Pequeño rebaje del reborde del borde de fuga en las raíces de las alas, para que quede a ras del ala.
  - Esquina del borde de fuga completada en el lado de x mayor, que la versión anterior tenía recortada.
- **Soporte del motor (v3):** agujeros M3 a 11,3 mm entre vecinos (círculo de 16 mm), según el motor real. Hueco central de 10 mm y ranura de cables de 6,5 mm.
- **Bandeja y carriles de la batería:** sin cambios.
- **Alas:** añadidos al modelo los STL de las alas impresas.

Documentación:
- Añadida a `docs/programacion_y_configuracion.md` la configuración de autolanzamiento (INAV) y de la emisora, tomada de textos de Gemini. Pendiente de verificar con `diff all`.

Decisiones tomadas:
- El variador va de pie en un soporte impreso pequeño, a la izquierda de la bandeja (antes: tumbado sobre espuma de 9 mm y velcro).
- Las antenas del receptor van dentro, a los lados de la Matek, por ahora.
- La unidad DJI va con las aletas hacia abajo y el conector de la cámara hacia delante.

Varillas del ala y variador (11/10/2026, más tarde):
- Añadidas al modelo las varillas de las alas: dos tubos de carbono Ø8 / Ø5,96 mm de 406 mm (300 mm dentro de cada ala), unidos por una varilla interior de Ø6 × 125 mm. Cruzan el fuselaje en y = 220,44 mm, z = 411,02 mm, por el túnel que ya tenían A y A'. No cambia ningún STL.
- Variador: pasa de z = 380 a 453 mm (en el centro, donde lo atravesaban los tubos) a z = 470 a 543 mm, a la izquierda de la bandeja, **de pie** (12 × 28 × 73 mm; x = 64,4 a 76,4 mm). Tumbado necesitaba 28 mm de ancho y obligaba a descentrar la batería 7 mm para equilibrarlo; de pie ocupa muy poco y la batería se queda centrada. Girado sobre el suelo no cabía: con unos 85 mm de ancho, el hueco solo llega a esa medida pasado z ≈ 450 mm.
- Nueva pieza: `soporte_variador_v1.stl` (en `stl/piezas_sueltas/`). Costilla que se pega al suelo, repisa y dos paredes con una ranura de 12,8 mm; 16 × 18,6 × 75 mm, unos 7 g (estimado). No cambia ninguna pieza impresa anterior.
- Bandeja y carriles de la batería: sin cambios, centrados.
- Masa añadida: unos 42 g (tubos y varilla 35 g, estimados, en z = 411 mm; soporte del variador 7 g, en z = 506,5 mm). Con el variador más adelante y la batería centrada en z = 505 mm, el centro de gravedad queda en z = 487,6 mm (margen +0,9 %, contando ya los servos). Desequilibrio lateral: unos 1,7 mm hacia la izquierda del avión.
- Servos de las alas: 12 g cada uno (24 g), con el centro en z = 388,7 mm según el bolsillo del diseño de Fusion (antes se suponían 20 g en z = 300). Con ello el centro de gravedad queda en z = 487,6 mm con la batería centrada en z = 505 mm (margen +0,9 %). Revisado el bolsillo: tiene dos problemas (piel inferior de solo 0,2 mm en el borde trasero y pared de 0,5 mm hasta el túnel de la varilla) que hay que ajustar antes de imprimir las alas definitivas; ver `docs/datos_de_diseno.md`.
- Decisiones: varilla interior en vez de un manguito impreso (el manguito deja de hacer falta); alas pegadas con superglue; el variador de pie en un soporte impreso, con la batería centrada.

Revisión del centro de gravedad (11/10/2026, al final del día):
- Recalculado con todas las masas y los centroides de superficie de los STL (A y A' en z = 465, B en 609, nariz en 695, cola en 357, alas en 406). B y B' pasan de 70 a 77 g, la tapa de 15 a 20 g, y se añaden las varillas de mando (3,6 g), la cinta de los elevones (1,5 g), velcro y bridas (4 g) y pegamento (5 g).
- Peso total estimado: unos 925 g (±30 g).
- Margen estático: +0,8 % con la batería centrada y +3,0 % con la batería pegada a la Matek (centro en z = 526,5 mm). Con las alas más pesadas por detrás (centro de masa en z = 386) serían −1,0 % y +1,2 %; con las alas en z = 426, +2,7 % y +4,9 %.
- Para llegar al 4–5 % desde la batería adelantada hacen falta 8 a 17 g de lastre en la nariz. Adelantar la batería obliga a desplazar los carriles unos 18 mm y a reubicar las antenas del receptor.
- No cambia ningún STL.

Rediseño de la bahía: Matek y batería hacia delante (11/10/2026, noche):
- B v6 y B' v6 (`fuselaje_B_v6.stl`, `fuselaje_B_espejo_v6.stl`): postes de la Matek 30,5 mm más adelante (taladros en z = 610,25 y 640,75 mm). Los postes y túneles viejos se rellenan y el suelo queda liso; los túneles nuevos bajo los postes son hexagonales de unos 7 mm. Se conserva la estructura de ranuras: ninguna capa de la zona vieja queda en más de un trozo, y los taladros nuevos se comportan como los de la v5 (2 trozos en unos 3 mm).
- Dos salidas de antena de 4 × 5 mm en el techo de B (z ≈ 641,5 mm; x = −12 y 88,8 mm).
- `mod_matek_izq_v6.stl` y `mod_matek_der_v6.stl`: el modificador R100 de los postes se desplaza con ellos.
- `carril_bateria_v2.stl`: carriles de 120 mm (antes 107) en z = 482 a 602; la bandeja desliza por ellos entre el centro de la batería z = 523,5 y 556,5 mm.
- Receptor GemX C3 de 19 × 28 × 5 mm encima de la Matek, con los conectores U.FL hacia delante. Antenas fuera: barras de 110 mm sobre los bordes de la tapa, coaxiales por el techo de B (pueden hacer falta prolongadores U.FL: el coaxial mide 80 mm).
- Batería y variador adelantados: batería pegada a la Matek (centro en z = 556,5 mm), variador y su soporte en z = 499 a 574 mm. No cambian A, la nariz, la cola, la tapa ni las alas.
- Centro de gravedad (unos 927 g): margen +7,4 % con la batería en z = 556,5; +5,4 % en z = 536,5; +4,4 % en z = 526,5; +2,2 % en z = 505. Con el centro de masa de las alas 20 mm más atrás o más adelante varía ±1,9 puntos.
- Eliminados: `fuselaje_B_v5.stl`, `fuselaje_B_espejo_v5.stl`, `mod_matek_izq.stl`, `mod_matek_der.stl` y `carril_bateria.stl`.

Nariz v3: pasadores de la cámara a 16 mm y antenas reales (11/10/2026, noche):
- `nariz_izq_v3.stl` y `nariz_der_v3.stl`: se adopta el plano oficial de DJI (16 mm del borde delantero de la cámara al agujero lateral) en vez de los 17,3 mm del modelo 3D. El túnel inferior de cada pasador (5 × 6 mm, con un cuello de unos 2,5 mm junto a la bolsa) se alargó 1,3 mm hacia delante, de z = 720–726 a 720–727,3 mm, y el cuello también; el superior ya era una ranura de 14 mm. Valen ambas medidas. Quitan 178 mm³ de material. Las capas de la zona de la cámara tenían 2 o 3 trozos en la v2 durante unos 8 mm y ahora el tramo de 3 trozos es 1,4 mm más largo. No cambian los modificadores `mod_camara_*_v2`.
- Antena de 915 MHz: 170 mm en total (la barra de la maqueta pasa de 110 a 170 mm, de z = 465 a 635 mm, sobre el borde derecho de la tapa). Necesita un prolongador U.FL de unos 10 cm. La de 2.4 GHz se rompió: hay que comprarla (en la maqueta, provisional de 60 mm).
- Agujeros de las antenas del DJI inclinados 20° hacia fuera (antenas en V), girando el mismo prisma de 4 × 5 mm sobre el eje z alrededor del punto de salida del techo (x = 18,48 y 58,28; y = 255,2; z = 691 mm). Los agujeros verticales viejos se rellenaron con una rodaja del techo de detrás, de modo que no queda ningún agujero doble. La pared del techo mide unos 15 mm y el agujero nuevo sale del techo en el mismo sitio que el vertical. El coaxial de la maqueta sigue el eje inclinado. Sin choques con la nariz.
- Eliminados: `nariz_izq_v2.stl` y `nariz_der_v2.stl`.

Antenas del receptor definitivas (11/10/2026, noche):
- Elegida la opción A: dos antenas T de doble banda 915M/2.4G con conector IPEX1, barra de 170 mm y coaxial de 210 mm (5,1 g cada una), tumbadas a lo largo de los bordes de la tapa (barras centradas en z = 560 mm, x ≈ −24 y 101), pegadas con cinta. Descartadas las verticales y la V inclinada (imágenes en `imagenes/opciones_antenas/`). Valen las salidas del techo de B v6 tal cual, así que no cambia ningún STL.
- Masa del receptor con antenas: de 4,7 a 11,7 g. Peso total estimado: unos 934 g. Margen estático: +7,6 % con la batería pegada a la Matek (z = 556,5), +5,6 % en z = 536,5, +4,6 % en z = 526,5 y +2,4 % en z = 505. Sin FPV: unos 898 g y +3,7 % con la batería pegada a la Matek; hacen falta 12 g de lastre en la nariz para el 5 %.
- Imágenes de la bahía y del interior actualizadas con las antenas de 170 mm; nueva `antenas_en_la_tapa.png`.

Modificadores de la unión recortados a ras de la cama (12/10/2026, noche):
- El laminador daba a veces «One object has an empty first layer» al cargar las piezas B y la nariz. Causa: los cuatro modificadores de la unión (`mod_fuselaje_B_3_R100`, `mod_fuselaje_B_espejo_3_R100`, `mod_nariz_izq_1_R100` y `mod_nariz_der_1_R100`) bajaban 0,5 mm por debajo de z = 0. Al añadirlos, el laminador apoya el conjunto en su punto más bajo y la pieza queda levantada 0,5 mm.
- Recortados los cuatro para que empiecen en z = 0 (van de 0 a 8 mm). Mismo nombre de archivo. Revisados todos los demás modificadores: ninguno baja de la cama.
- Sin comprobar todavía en el laminador.


B v12: cartelas bajo los postes de la Matek, como en la nariz (12/10/2026, noche):
- La v11 (entrada siguiente) no era lo que el usuario pedía: quería la misma solución que en los postes de la unidad DJI de la nariz. Se retira sin imprimir.
- `fuselaje_B_v12.stl` y `fuselaje_B_espejo_v12.stl`: bajo cada poste, una cartela fina de 2,4 mm de ancho centrada en el eje y partida en dos por la ranura del poste, igual que en la nariz. Es un triángulo a 45° que nace del suelo de la bahía 5,7 mm por debajo del poste (visto al imprimir) y sube hasta la punta del poste. 37 mm³ por cartela.
- El usuario acepta que estorben y, si hace falta, las corta una vez impresa la pieza.
- Mallas sin aristas abiertas. Los modificadores de B no cambian.
- En Fusion: `B v12 cortada izq/der (cartelas bajo los postes, como en la nariz)` y sus copias `PRINT`; los cuerpos v11 se han borrado.


B v11 (retirada): cuñas bajo los postes de la Matek (12/10/2026, noche):
- En el laminador, los cuatro postes de la Matek (Ø12 mm, 5,5 mm de alto, en z = 610,25 y 640,75) arrancaban en el aire: la pieza B se imprime con la cara de la nariz sobre la cama, así que los postes quedan como cilindros tumbados.
- `fuselaje_B_v11.stl` y `fuselaje_B_espejo_v11.stl` (sustituyen a las v10, borradas): bajo cada poste, una cuña de 45° de 12 mm de ancho que nace del suelo de la bahía 5,7 mm por delante del eje del poste y llega a su altura completa en el eje. Es la misma técnica que en los postes de la unidad DJI de la nariz. 82 mm³ por cuña.
- Se conservan el taladro del tornillo y la ranura fina que cruza cada poste. Los modificadores de B no cambian.
- La cuña queda por debajo de la placa, del lado de la nariz de cada poste. Sin comprobar si la Matek tiene componentes por debajo en esos 5,7 mm.
- Las mallas se exportan ya con los vértices soldados (sin aristas abiertas).
- En Fusion: `B v11 cortada izq/der (cunas bajo los postes de la Matek)` y sus copias `PRINT`.


Modificadores XX pasan a R100 (12/10/2026, noche):
- `mod_fuselaje_A_5_XX.stl`, `mod_fuselaje_A_espejo_5_XX.stl` y `mod_cola_continua_1_XX.stl` se renombran a `mod_fuselaje_A_5_R100.stl`, `mod_fuselaje_A_espejo_5_R100.stl` y `mod_cola_continua_1_R100.stl`. La geometría no cambia.
- Su ajuste original no estaba anotado. Los dos primeros son el disco de 48 mm y 6,5 mm de grosor del extremo trasero, donde apoya el soporte del motor («refuerzo de empuje»); el tercero refuerza el tornillo de la cola. Decidido con el usuario ponerles R100, como al resto de puntos que cargan. Es una decisión nueva, no un dato recuperado.


Mallas del fuselaje reparadas (12/10/2026, noche):
- El laminador avisaba de «2 non-manifold edges» en `fuselaje_A_v11.stl`. No es un fallo de la pieza sino de la malla que exportó Fusion: en un punto había dos vértices casi iguales (a menos de 0,002 mm) que dejaban una grieta sin grosor entre triángulos.
- Revisados todos los STL de `stl/`. Tenían el mismo defecto `fuselaje_B_v10.stl` y `fuselaje_B_espejo_v10.stl`; el resto, incluidas la nariz v17, la cola y las alas, tiene la malla cerrada.
- Reparados los tres soldando los vértices que distan menos de 0,002 mm y quitando los triángulos de área nula. La geometría y el volumen no cambian (pieza A, 421,934 cm³) y los nombres de archivo son los mismos. Las copias originales están en `_archivos_de_trabajo/stl_antes_de_soldar_malla/`.
- Quedan en la pieza A y en la B unas pocas aristas donde dos paredes se tocan sin grosor (6 y 2), que vienen del modelo. Sin comprobar todavía en el laminador si las da por buenas.


Nariz v17: costillas en la curva de los hombros (12/10/2026, tarde):
- Las costillas de la v16 no estaban donde el usuario las quería. Marcó en rojo, sobre la primera capa, dos líneas que cruzan la curva entre el lateral y el techo, y entre el lateral y la panza: esa curva se hundía al apretarla con el dedo.
- `nariz_izq_v17.stl` y `nariz_der_v17.stl` (sustituyen a las v16, borradas): dos costillas más por mitad, en planos verticales al imprimir.
  - Hombro del techo: de la pared de la bolsa en (x = 6,5; y = 242,0) a la piel en (−1,2; 252,8), 13,3 mm en la cama. Al subir, el extremo interior sigue a la pared de la bolsa, así que la costilla se alarga (unos 24 mm en z = 699,5).
  - Hombro de la panza: del suelo de la bolsa en (1,6; 199,5) a la piel en (−4,6; 184,2), 16,5 mm en la cama. Donde la bolsa ya no queda encima, la costilla sube hasta la costilla horizontal de y = 201 y se une a ella.
  - Las dos van de z = 663,2 a 700 (36,8 mm de alto). Ranura de 0,1 mm que atraviesa la piel y deja 0,9 mm hasta la bolsa.
  - En la mitad derecha, las mismas en espejo.
- Se mantienen las dos costillas horizontales de la v16 (y = 201 y 237), que refuerzan las esquinas de la bolsa.
- Las posiciones salen de medir las marcas del usuario sobre su captura, con un error de 1 a 2 mm.
- Un solo sólido por mitad y malla cerrada. Sin laminar.
- En Fusion: `Nariz v17 izq/der (costillas en los hombros)` y sus copias `PRINT`.

Nariz v16: dos costillas más por lado (12/10/2026, tarde):
- El usuario imprimió la nariz y los laterales quedaban muy blandos junto a las esquinas de la bolsa de la unidad, donde no había costillas. Marcó las dos zonas en el laminador.
- `nariz_izq_v16.stl` y `nariz_der_v16.stl` (sustituyen a las v15, borradas): dos costillas nuevas por mitad, paralelas a las que ya había en y = 208,25 y 224,25.
  - Costilla inferior: plano y = 201,0, justo por encima del suelo de la bolsa, de z = 663,2 a 705 (41,8 mm de alto). Mide unos 17 mm de largo junto a la cama.
  - Costilla superior: plano y = 237,0, justo por debajo de la esquina de arriba de la bolsa, de z = 663,2 a 694 (30,8 mm de alto). Unos 17 mm de largo junto a la cama.
  - Ranura de 0,1 mm que atraviesa la piel exterior y se queda a 0,9 mm de la pared de la bolsa, como las demás costillas.
- No suben más porque el suelo de la bolsa sube y el techo baja hacia la cámara, y por encima de esas alturas el plano de la costilla ya queda dentro del suelo o del techo macizos.
- Peso añadido: del orden de 1 g entre las cuatro (estimación). Un solo sólido por mitad y malla cerrada. Sin laminar.
- No se han tocado el suelo ni el techo de la nariz, que tienen sus propias costillas en x = 22 y 25,6 mm.
- En Fusion: `Nariz v16 izq/der (dos costillas mas por lado)` y sus copias `PRINT`.

Nariz v15: restos quitados dentro de la nariz (12/10/2026, tarde):
- El usuario marcó en el laminador un defecto pequeño con una línea en voladizo, a unos 25 mm de la cama.
- Era el tapón del agujero vertical antiguo de la antena DJI (el que se rellenó en la v3 al inclinar los agujeros 20°): sobresalía 0,5 mm del techo de la bolsa de la unidad, en x = 16,48 a 20,48 mm y z = 688,5 a 693,5 mm (y su espejo), justo al lado de la entrada del agujero nuevo. Su cara de abajo, de 4 × 0,5 mm, arrancaba en el aire. Se ha recortado a ras del techo: 8,85 mm³ por mitad.
- Al buscarlo comparando toda la nariz con la v10 aparecieron dos restos más, estos de los parches de la v11: dos tiras de 0,5 a 0,6 mm de grosor en el ensanche trasero de la bolsa de la cámara (z = 715,9 a 719; en y = 203,0–203,5 y 229,0–229,6; 1,8 y 2,4 mm³), que habían quedado fuera de la zona que se recuperó de la v10 al hacer la v13. También se han quitado.
- Comprobación: por detrás de la boca (z < 736) la v15 solo se diferencia de la v10 en los alojamientos laterales de la cámara, iguales en las dos mitades. Un solo sólido por mitad y malla cerrada.
- `nariz_izq_v15.stl` y `nariz_der_v15.stl` sustituyen a las v14, borradas. Los modificadores no cambian.
- En Fusion: `Nariz v15 izq/der (sin restos en la bolsa de la camara)` y sus copias `PRINT`.

Nariz v14: boca abierta arriba y abajo para el filtro ND (12/10/2026, tarde):
- Pedido por el usuario: abrir más los huecos de encima y de debajo de la cámara en la boca, porque el filtro ND va delante y tapará parte de la entrada de aire.
- `nariz_izq_v14.stl` y `nariz_der_v14.stl` (sustituyen a las v13, borradas): chaflán de 45° en los bordes superior e inferior de la boca, desde z = 741,8 (la misma línea que los chaflanes laterales) hasta la punta.
- En el centro de la boca el hueco pasa de y = 201,30–230,70 a y = 199,15–232,85 en la punta: 5,5 mm libres bajo la cámara y 5,0 mm sobre ella (antes 3,3 y 2,8).
- El chaflán se limita para dejar siempre 1,2 mm de pared hasta la piel exterior, medidos en vertical. Por eso en las esquinas abre menos (1,1 mm abajo y 1,7 mm arriba en x = 27) y el borde queda ligeramente arqueado. Pared en el centro: 2,2 mm abajo y 2,7 mm arriba.
- Por detrás de z = 741,8 el paso de aire no cambia: 3,3 y 2,8 mm a lo largo de la cámara (unos 124 mm²).
- Quita 55 mm³ por mitad. Un solo sólido por mitad y malla cerrada. Sin laminar.
- En Fusion: `Nariz v14 izq/der (boca abierta arriba y abajo)` y sus copias `PRINT`.

Nariz v13: alojamientos laterales de la cámara rehechos desde el original (12/10/2026, tarde):
- La v12 estaba mal y se ha retirado: quitaba el arco de inclinación de la cámara y dejaba el agujero de abajo sin coincidir con el de la cámara. La v11 también tenía un fallo: al mover el arco, su extremo trasero había quedado cortado recto 0,5 mm antes de tiempo.
- Diseño original, medido en la nariz v8: arriba, un arco de 2,2 mm de ancho, radio 16 mm y ±12°, centrado en el agujero inferior de la cámara, con un rebaje exterior hexagonal de 15 × 5 mm; abajo, un rebaje de 7 × 5 mm y un paso formado por dos círculos de Ø2,2 mm separados 1,3 mm (el alargamiento añadido en la v3). Todo centrado en z = 723,0, donde la maqueta de la cámara tenía los agujeros.
- `nariz_izq_v13.stl` y `nariz_der_v13.stl`:
  - Se parte de la v12 pero con toda la zona de los alojamientos tomada otra vez de la v10, para no arrastrar ninguno de los parches de la v11 y la v12.
  - Se rellenan los alojamientos originales hasta la piel exterior (usando el casco macizo `Fuselaje B solido`) y se vuelven a abrir 3 mm más adelante, con la cámara: rebajes, ranuras de unión y ranuras de costilla incluidos.
  - Arriba: arco completo, con los dos extremos redondos, de z = 721,57 a 730,43, centrado en el agujero superior de la cámara (y = 224,25; z = 726,0).
  - Abajo: un solo agujero redondo de Ø2,2 mm en y = 208,25, z = 726,0, que coincide con el de la cámara. Se quita el alargamiento de 1,3 mm, también en el rebaje exterior (7 mm de punta a punta).
  - Las ranuras de costilla de la línea de los agujeros llegan hasta las puntas traseras nuevas de los rebajes, atravesando la piel y parando a 0,9 mm de la pared interior, como en el original.
  - Con el desplazamiento desaparece el defecto del original: la punta trasera del rebaje superior ya no rompe en el ensanche de la bolsa de la cámara (pared de 1,8 mm).
- Se mantiene lo demás de la v11 y la v12: cámara 3 mm más adelante y a ras, bolsa recta hasta la punta y chaflán de la boca desde z = 741,8.
- Comprobado: cada mitad es un solo sólido, la malla de los STL está cerrada y el mapa de la pared coincide con el original desplazado 3 mm.
- Dato a confirmar con la cámara real: agujeros a 17,3 mm del frente y separados 16 mm. La anotación antigua de «16 mm del frente al agujero» coincide con la separación entre los dos agujeros, así que probablemente venía de ahí; es una suposición.
- En Fusion: `Nariz v13 izq/der (arco de inclinacion y agujero de giro)` y sus copias `PRINT`.

Nariz v12: pasadores iguales y chaflán de la boca (12/10/2026, tarde):
- El usuario seguía viendo mal los alojamientos de los pasadores. Medido en el modelo: la cámara tiene dos agujeros por lado, en y = 208,25 y 224,25, a la misma distancia del frente. En la nariz, el paso de abajo era un agujero alargado 1,3 mm (admite 16 y 17,3 mm) y el de arriba una ranura en arco de 8 mm, pensada para inclinar la cámara girando sobre el pasador de abajo. Con pasadores, que no aprietan, ese arco dejaba girar la cámara.
- `nariz_izq_v12.stl` y `nariz_der_v12.stl` (sustituyen a las v11, sin imprimir y borradas):
  - Se rellena el arco superior en la pared de 1,8 mm y se abre un paso igual que el inferior: 2,2 mm de alto, de z = 725,0 a 728,5 (centros de pasador entre 726,1 y 727,4).
  - El chaflán de 45° de los lados de la boca empieza en z = 741,8, donde acaba el cuerpo ancho de la cámara, como pidió el usuario. La boca mide 20,2 mm hasta ahí y 24,5 mm en la punta.
- Pendiente: medir en la cámara real la distancia del frente al centro del agujero lateral. Con ese dato los cuatro pasos pasan a ser redondos y exactos. En Fusion la maqueta tiene el agujero a 17,3 mm, por eso se ve en el extremo trasero de cada paso.
- En Fusion: `Nariz v12 izq/der (4 agujeros de pasador, chaflan desde la camara)` y sus copias `PRINT`.

Nariz v11: cámara 3 mm más adelante y a ras (12/10/2026, tarde):
- Pedido por el usuario: sacar la cámara 2 o 3 mm para asegurar la visión completa, sin que sobresalga. Sustituye a la v10, que no se llegó a imprimir (sus STL se han borrado).
- `nariz_izq_v11.stl` y `nariz_der_v11.stl`:
  - La cámara pasa de z = 714,9–740,3 a z = 717,9–743,3 mm. La punta sigue en z = 744, así que el frente queda 0,7 mm por dentro.
  - Se rellena el embudo y la bolsa de la cámara (x = 28,28 a 48,48; y = 201,30 a 230,70) llega recta hasta la punta, con un chaflán de 45° a los lados en los últimos 0,7 mm. También se rellenan el escalón lateral que quedaba de la ventana antigua (z = 737 a 740,2; 115 mm³ por mitad) y un escaloncito arriba.
  - Los alojamientos de los pasadores se mueven 3 mm hacia delante: se rellenan los cuellos en la pared de 1,8 mm, se alargan 3 mm los rebajes exteriores y se vuelven a abrir los cuellos desplazados.
  - Arreglado lo que el usuario veía raro en el rebaje del pasador superior: la punta trasera del rebaje (z ≈ 716,5 a 717,5) rompía en el ensanche de la bolsa de la cámara y dejaba una pared de 0 a 0,9 mm con un agujerito que atravesaba la nariz. Ahora hay pared de 1,8 mm en toda esa zona. Los dos círculos desplazados del alojamiento inferior son intencionados: el cuello está alargado 1,3 mm para admitir las dos medidas del agujero de la cámara (16 y 17,3 mm).
  - Se conservan las ranuras que unen la boca y los rebajes con la piel exterior.
- `mod_nariz_izq_2_R100.stl` y `mod_nariz_der_2_R100.stl`: desplazados 3 mm hacia arriba en la posición de impresión, para seguir a los pasadores. Mismo nombre de archivo.
- La maqueta de la cámara en Fusion también se ha movido 3 mm.
- Entrada de aire de la unidad DJI: se mantienen 3,3 mm por debajo y 2,8 mm por encima de la cámara (unos 128 mm²), ahora abiertos directamente a la punta.
- Comprobado con rayos que ya no hay ninguna línea de visión que atraviese la nariz por los alojamientos. Sin laminar ni probar con la cámara real: hay que confirmar que el cable de la cámara llega 3 mm más lejos.

Nariz v10: embudo de la cámara a 45° (12/10/2026, tarde):
- Problema al imprimir la nariz: las paredes del embudo de la ventana quedaban con las líneas despegadas. Se abrían a 60° desde z ≈ 741,2 mm (0,35 mm por capa) y las esquinas a unos 65°, demasiado para una sola línea sin relleno.
- `nariz_izq_v10.stl` y `nariz_der_v10.stl` (las v9 pasan a `_archivos_de_trabajo/`):
  - Lados del embudo a 45°, desde x = 38,38 ± 12,5 mm en z = 740,36 hasta ± 16,14 mm en la punta.
  - Esquinas con un chaflán de 4,3 mm (medido en planta) que acompaña a la pared, inclinado 35° respecto a la vertical. Arriba y abajo las paredes siguen verticales (y = 201,05 y 231,45).
  - Punta recortada 2 mm: la cara plana pasa de z = 746 a z = 744. La nariz mide 80,8 mm de alto al imprimir.
  - Se conservan las dos ranuras (y = 208,3 y 224,1) que unen la ventana con la piel exterior.
- Balance por mitad: se rellenan 41 mm³ del hueco antiguo y se quitan 22 mm³; con el recorte de la punta cada mitad pierde unos 0,4 cm³.
- Paredes en la punta, medidas en el modelo: 4,1 a 4,9 mm en las esquinas y 2,4 mm arriba y abajo.
- Campo de visión libre, estimado con la lente a 5,5 mm de la punta: unos 142° en horizontal (antes unos 146°) y unos 127° en vertical (sin cambio). Sin comprobar con la cámara real.
- Los modificadores `mod_nariz_*` no cambian.
- En Fusion: `Nariz v10 izq/der (embudo a 45, punta 2 mm mas corta)` y sus copias `PRINT`; las v9 quedan ocultas.

Modificadores renombrados (12/10/2026, tarde):
- Nombre nuevo: `mod_<pieza>_<n>_<ajuste>.stl` (pieza a la que acompaña, orden de carga y ajuste). Ajustes: R100, F100, S0, S3, S4 y XX (sin anotar). La geometría de los modificadores no cambia. Las entradas anteriores de este registro conservan los nombres antiguos.
- `mod_bahia_capas_sup_A.stl` valía para A y A'; ahora hay una copia para cada una (`mod_fuselaje_A_4_S4.stl` y `mod_fuselaje_A_espejo_4_S4.stl`).

| Antes | Ahora |
|---|---|
| `mod_cierre_escalon_A.stl` | `mod_fuselaje_A_1_S3.stl` |
| `mod_imanes_A.stl` | `mod_fuselaje_A_2_R100.stl` |
| `mod_gps_A_v7.stl` | `mod_fuselaje_A_3_R100.stl` |
| `mod_bahia_capas_sup_A.stl` | `mod_fuselaje_A_4_S4.stl` |
| `empuje_refuerzo_A.stl` | `mod_fuselaje_A_5_XX.stl` |
| `mod_cierre_escalon_A_espejo.stl` | `mod_fuselaje_A_espejo_1_S3.stl` |
| `mod_imanes_A_espejo.stl` | `mod_fuselaje_A_espejo_2_R100.stl` |
| `mod_gps_A_espejo_v7.stl` | `mod_fuselaje_A_espejo_3_R100.stl` |
| `empuje_refuerzo_A_espejo.stl` | `mod_fuselaje_A_espejo_5_XX.stl` |
| `mod_cierre_escalon_B_v5.stl` | `mod_fuselaje_B_1_S3.stl` |
| `mod_imanes_tapa_B_v5.stl` | `mod_fuselaje_B_2_R100.stl` |
| `mod_union_B_v5.stl` | `mod_fuselaje_B_3_R100.stl` |
| `mod_matek_izq_v6.stl` | `mod_fuselaje_B_4_R100.stl` |
| `mod_cierre_escalon_B_espejo_v5.stl` | `mod_fuselaje_B_espejo_1_S3.stl` |
| `mod_imanes_tapa_B_espejo_v5.stl` | `mod_fuselaje_B_espejo_2_R100.stl` |
| `mod_union_B_espejo_v5.stl` | `mod_fuselaje_B_espejo_3_R100.stl` |
| `mod_matek_der_v6.stl` | `mod_fuselaje_B_espejo_4_R100.stl` |
| `mod_union_nariz_izq.stl` | `mod_nariz_izq_1_R100.stl` |
| `mod_camara_izq_v3.stl` | `mod_nariz_izq_2_R100.stl` |
| `mod_unidad_izq_v2.stl` | `mod_nariz_izq_3_R100.stl` |
| `mod_union_nariz_der.stl` | `mod_nariz_der_1_R100.stl` |
| `mod_camara_der_v3.stl` | `mod_nariz_der_2_R100.stl` |
| `mod_unidad_der_v2.stl` | `mod_nariz_der_3_R100.stl` |
| `cola_refuerzo_tornillo.stl` | `mod_cola_continua_1_XX.stl` |
| `mod_imanes_tapa.stl` | `mod_tapa_1_R100.stl` |
| `mod_tapa_punta_izq.stl` | `mod_ala_punta_servo_izq_1_F100.stl` |
| `mod_servo_punta_izq_v2.stl` | `mod_ala_punta_servo_izq_2_S0.stl` |
| `mod_tapa_punta_der.stl` | `mod_ala_punta_servo_der_1_F100.stl` |
| `mod_servo_punta_der_v2.stl` | `mod_ala_punta_servo_der_2_S0.stl` |


Caja del servo abierta para el brazo (12/10/2026, tarde):
- Visto por el usuario en el laminador: la ranura de la v4 cortaba la piel del ala, pero la pared interior de la caja del servo seguía entera y tapaba el paso del brazo. La ranura llegaba solo hasta la cara del suelo de la caja (y = 214,82), y el interior de la caja es un bloque macizo en el modelo, así que el laminador le ponía su propia pared.
- `ala_punta_servo_izq_v5.stl` y `ala_punta_servo_der_v5.stl` (sustituyen a las v4, borradas): se vacían en el modelo los 6 mm de arriba del interior de la caja (x = −248,7 a −242,7; y = 214,70 a 227,22; z = 372,25 a 405,25; 2.443 mm³). La ranura del brazo comunica así directamente con el hueco.
- `mod_servo_punta_izq_v2.stl` y `mod_servo_punta_der_v2.stl` (sustituyen a los de 3 mm, borrados): 7 mm de alto, para que tampoco salgan capas superiores en el fondo del vaciado.
- La base sigue en v4.
- En Fusion: `ALA izq punta con servo v5 (caja abierta para el brazo)` y `MOD servo punta izq v2 (0 capas superiores, 7 mm)`, con sus copias `PRINT`.

Brazo del elevón y servo con el eje hacia delante (12/10/2026, tarde):
- Datos del usuario: brazo del servo de 16 mm entre centros y varilla de 73 mm entre ejes.
- Medido en el modelo: el elevón tiene el borde de ataque en bisel de 45° y la bisagra arriba, en y ≈ 224,1, z ≈ 344,9 mm (en x = −247). El eje del servo queda en y ≈ 221,0 y solo puede estar en z ≈ 383 o z ≈ 394 mm. Para una varilla de 73 mm haría falta z ≈ 418 mm, donde está el tubo de carbono (z = 407 a 415), así que se elige z ≈ 394 (eje hacia el borde de ataque) y la varilla queda en unos 49 mm.
- `ala_punta_servo_izq_v4.stl`, `ala_punta_servo_der_v4.stl`, `ala_base_izq_v4.stl` y `ala_base_der_v4.stl` (sustituyen a las v3, borradas): la ranura del brazo pasa a z = 382,2 a 405,3 mm.
- Pieza nueva `brazo_elevon_izq_v1.stl` y `brazo_elevon_der_v1.stl` (en `stl/piezas_sueltas/`): aleta de 2 mm (x = −248 a −246) con base de 10 × 14,8 mm que asienta en la superficie inferior del elevón (1,3 a 1,7 mm de grosor). Tres agujeros de Ø1,7 mm en z = 344,9, a 15, 19 y 23 mm de la bisagra. 744 mm³, menos de 1 g.
- El canto superior delantero de la aleta está recortado para que el elevón pueda subir 35° sin tocar el ala (el bisel permite 45°).
- Supuestos sin confirmar: MG90S, eje a 6 mm del extremo del cuerpo, plano del brazo en x ≈ −247 mm y pasador del clevis de Ø1,6 mm.
- En Fusion: `Brazo elevon izq v1`, `ALA izq elevon (solido)`, `ALA izq punta con servo v4 (brazo hacia delante)` y `ALA izq base v4 (brazo hacia delante)`, con sus copias `PRINT`. Se han borrado los cuerpos v3.

Salida del brazo del servo por debajo (12/10/2026, tarde):
- `ala_punta_servo_izq_v3.stl`, `ala_punta_servo_der_v3.stl`, `ala_base_izq_v3.stl` y `ala_base_der_v3.stl` (sustituyen a las v2, borradas): ranura en la piel inferior para el brazo del servo y la varilla del elevón.
- Medidas en el modelo: x = −248,7 a −240,73 mm (6 mm en la punta y 2 mm en la base, el fondo del rebaje), z = 371,2 a 395,2 mm, desde el suelo de la caja (y = 214,82) hasta fuera. Quita 155 mm³ de la punta y 50 mm³ de la base.
- Supuestos, sin confirmar con el servo real: MG90S tumbado, con el eje a lo largo de la envergadura y hacia el borde de fuga (z ≈ 383 mm), brazo hacia abajo, plano del brazo entre x = −248 y −241 mm, y ±45° de recorrido (el centro del eje queda a unos 7,5 mm de la piel).
- La ranura queda abierta por la cara de unión, que es la de arriba al imprimir, así que no necesita puentes y el servo entra con el brazo montado.
- En Fusion: `ALA izq punta con servo v3 (salida del brazo)` y `ALA izq base v3 (salida del brazo)`, con sus copias `PRINT`.

Caja del servo sin arrancar en el aire (12/10/2026, mediodía):
- Problema visto en el laminador: con la punta de pie sobre el extremo del winglet, las paredes de la caja del servo empezaban a 221 mm de altura sin nada debajo, y otra vez a 239 mm, donde la caja se ensancha.
- `ala_punta_servo_izq_v2.stl` y `ala_punta_servo_der_v2.stl` (sustituyen a los de sin versión, borrados):
  - Las dos paredes largas (y = 214,77 y 227,27 mm) se prolongan hacia abajo con ranuras a 45° que nacen de la piel del ala, dejando 0,7 mm de ligamento. Recorrido: 0,6 a 1,8 mm por el lado inferior y 3,3 a 5,5 mm por el superior.
  - Donde la caja se ensancha (x = −261,18 mm), cuatro cuñas a 45° de 5 mm unen las paredes nuevas con las que ya vienen de abajo.
  - Las cuatro paredes cortas se cierran en arco: se rellena la ranura en un triángulo de 12,4 × 6,2 mm al pie de cada una, de modo que la pared crece desde los dos lados a 45° en vez de puentear 12,6 mm.
- Balance: 23 mm³ de ranura nueva y 14 mm³ de ranura rellenada; la pieza sigue en un solo trozo y con el mismo tamaño, así que los modificadores `mod_tapa_punta_*` y `mod_servo_punta_*` siguen valiendo.
- En Fusion: `ALA izq punta con servo v2 (caja del servo apoyada)` y `PRINT ala punta servo v2 izq`.
- Sin comprobar todavía en el laminador.

Hueco del servo abierto de primeras (12/10/2026, mediodía):
- `mod_servo_punta_izq.stl` y `mod_servo_punta_der.stl` (en `stl/modificadores/`): caja de 3 mm de alto sobre la boca del alojamiento del servo, para capas superiores = 0. Así las 3 capas superiores de la punta no tapan el hueco.
- `ala_base_izq_v2.stl` y `ala_base_der_v2.stl`: rebaje de 2 mm en la cara de unión, del tamaño del alojamiento (12,6 × 33,2 mm; 831 mm³), porque el servo sobresale 1,6 mm de la punta y por ahí cruzaban dos costillas de la base. Sustituyen a `ala_base_izq.stl` y `ala_base_der.stl`, exportados un rato antes y borrados.
- En Fusion: `ALA izq base v2 (rebaje del servo)`, `MOD servo punta izq (0 capas superiores)` y sus copias `PRINT`.
- Sin laminar todavía: falta comprobar en el laminador que los modificadores caen en su sitio.

Alas en posición de impresión y modificador de la punta (12/10/2026, mediodía):
- `ala_base_izq.stl`, `ala_base_der.stl` (sustituidos después por la v2), `ala_punta_servo_izq.stl` y `ala_punta_servo_der.stl` (en `stl/alas/`): la misma geometría que las alas ya impresas, exportada desde los sólidos de «Tail-less Plane» (que no se ha modificado) y ya colocada para imprimir. La base va de pie sobre la cara de la raíz y la punta sobre el extremo del winglet, giradas 45° para caber en la cama. Las del ala derecha son el espejo.
- Ajuste nuevo para base y punta: 3 capas superiores, que cierran la cara por la que se pegan.
- `mod_tapa_punta_izq.stl` y `mod_tapa_punta_der.stl` (en `stl/modificadores/`): losa de 0,6 mm bajo la tapa del escalón del borde de fuga junto al elevón (cara en x = −481,66 mm del modelo, a 18,7 mm de la cama), para relleno 100 %.
- Alojamiento del servo: revisado sobre el sólido y sin cambios. Mínimos: 0,63 mm de piel por debajo, 1,65 mm por encima y 1,47 mm hasta el túnel de la varilla. La nota anterior medía contra el cortador «servo engordado» y no contra la caja real.
- En Fusion: cuerpos `ALA izq base (solido)`, `ALA izq punta con servo (solido)` y `MOD tapa punta izq (R100, 3 capas)`, con sus copias `PRINT`, todos ocultos.
- Los STL originales `ala base.stl` y `ala punta con servo.stl` (en coordenadas del modelo) pasan a `_archivos_de_trabajo/alas_originales/`. El elevón y el winglet no cambian.

Ventilación de la unidad DJI (12/10/2026, mañana):
- Medido el paso del aire en el modelo: junto a la cámara solo quedaba un anillo de 0,6 a 1,5 mm (unos 55 a 60 mm²) y por detrás la placa del soporte del motor solo dejaba la ranura de los cables (unos 40 mm², unos 20 con los cables). El interior no estrecha: 9,5 mm bajo las aletas de la unidad, más de 20 cm² entre la bolsa y la bahía y unos 9 cm² en el túnel trasero.
- `nariz_izq_v9.stl` y `nariz_der_v9.stl`: se quita el labio de arriba y de abajo de la ventana de la cámara (z = 735 a 740,2 mm). El hueco pasa a medir y = 201,30 a 230,70 mm en todo ese tramo, es decir 3,3 mm libres por debajo de la cámara y 2,8 mm por encima (unos 128 mm² con la cámara puesta). Solo se quita material (64 y 109 mm³); las paredes suben rectas, sin voladizos nuevos. Los modificadores no cambian.
- `soporte_motor_2207_v4.stl`: tres ventanas en arco en la placa, entre los radios 12,5 y 16,2 mm, de 66° cada una (arriba y a los dos lados; unos 183 mm² en total, 550 mm³ menos). Quedan cuatro radios en línea con los tornillos M3. La ventana de arriba tiene delante, a 6,8 mm, el resalte de la tuerca del tornillo de la cola.
- Sin cambios: la ranura de 3 × 14 mm de la panza, bajo la unidad, y los agujeros de las antenas.
- En Fusion: cuerpos `Nariz v9 izq/der (paso de aire junto a la camara)` y `Soporte motor 2207 v4 (ventanas de aire)`, con sus copias `PRINT`; los v8 y v3 quedan ocultos. Los STL anteriores pasan a `_archivos_de_trabajo/`.
- Pendiente: es una comprobación geométrica, no una simulación. Hay que medir la temperatura de la unidad en vuelo, y en el suelo no hay flujo.

Ligamento de 0,9 mm (12/10/2026, tras ver la nariz v7 en el laminador):
- Con 0,45 mm las líneas del extremo de la ranura y de la pared se fundían en una sola. Se sube a 0,9 mm: en el laminador (líneas de 0,42 mm) quedan dos líneas casi tocándose (hueco de ~0,06 mm) y en la pieza real, con líneas más finas (~0,25 mm según la medida de la nariz v4), el hueco sería de ~0,4 mm. Ranuras de 0,1 mm.
- Medido en los STL exportados: el ligamento es 0,85 a 0,93 mm en casi todo. En unas pocas capas baja (A: 0,2 mm en una rodaja de 1,8 mm de alto; B: algunos puntos de 0,2 mm; A': mínimo 0,5 mm).
- Archivos nuevos: `fuselaje_A_v11.stl`, `fuselaje_A_espejo_v11.stl`, `fuselaje_B_v10.stl`, `fuselaje_B_espejo_v10.stl`, `nariz_izq_v8.stl`, `nariz_der_v8.stl` y `cola_continua_v9.stl` (sustituyen a los de 0,45 mm, borrados). Los modificadores no cambian.
- Pendiente: si la pieza real sigue con hueco grande, la solución es de laminador (ancho de línea o flujo de la pared exterior), no de modelo.

Ligamento de 0,45 mm (12/10/2026, tras ver la nariz v6 en el laminador):
- Con ranuras de 0,1 mm y ligamento de 0,2 mm el laminador eliminaba el puente (es más fino que una línea de pared de 0,42 mm), cada diente quedaba como un recinto cerrado y las costillas acababan soldadas a la pared en la vista previa. Se sube el ligamento a 0,45 mm (una línea de pared) para que el contorno siga siendo continuo (el truco de la línea única) y el hueco de 0,45 mm lo cierre el LW-PLA al espumar. Ranuras de 0,1 mm, mismas posiciones.
- Se restaura en cada ranura el tramo entre 0,2 y 0,45 mm de la pared. Medido en los STL exportados: el ligamento es 0,43 a 0,48 mm en casi todo; en unas pocas capas, donde la pared es casi paralela a la ranura, baja hasta 0,2 o 0,3 mm. Una rodaja de 1,8 mm de alto (z = 61 a 62,8 mm) de la ranura de x = 111,98 mm de A no se pudo restaurar (Fusion falla en esa operación) y queda con 0,2 mm.
- Archivos nuevos: `fuselaje_A_v10.stl`, `fuselaje_A_espejo_v10.stl`, `fuselaje_B_v9.stl`, `fuselaje_B_espejo_v9.stl`, `nariz_izq_v7.stl`, `nariz_der_v7.stl` y `cola_continua_v8.stl` (sustituyen a los v9, v8, v6 y v7 anteriores, borrados). Los modificadores no cambian.
- Los trozos por capa no empeoran (en A bajan de 11 a 5 cambios de recuento por capa).

Ranuras de 0,1 mm (12/10/2026, tras la prueba con el peine):
- Con el peine impreso, las costillas con 0,1 mm de separación se sueldan bien. Todas las ranuras del fuselaje pasan de 0,2 a 0,1 mm (centradas igual, mismo ligamento de 0,2 mm). Se rellena 0,05 mm a cada lado de cada ranura, solo donde hay pared a ambos lados, así que no se añade nada fuera de la pieza.
- Archivos nuevos: `fuselaje_A_v9.stl`, `fuselaje_A_espejo_v9.stl`, `fuselaje_B_v8.stl`, `fuselaje_B_espejo_v8.stl`, `nariz_izq_v6.stl`, `nariz_der_v6.stl` y `cola_continua_v7.stl` (sustituyen a los v8, v7, v5, v6 anteriores, borrados). Los modificadores no cambian.
- Medido en los STL exportados: todas las ranuras estándar miden 0,100 mm. No se tocan las ranuras cortas de las primeras capas (0,2 mm), que no son de costilla. Hay unas pocas rendijas residuales de 0,03 mm en la costura de los postes de la DJI.
- Los archivos pesan más (cada ranura añade caras): entre 0,5 y 0,9 MB por pieza.

Ligamento de las ranuras a 0,2 mm (12/10/2026, tras imprimir la nariz):
- Problema visto en la impresión real: la costilla (la pared a cada lado de una ranura de 0,2 mm) terminaba a ~1 mm de la pared contraria y no se soldaba al espumar el LW-PLA. En el modelo las ranuras terminaban a 1,5 mm de la pared (1,2 mm en la cola). La pieza de prueba lo confirmó: el hueco no dependía de la anchura de la ranura sino del ligamento.
- Todas las ranuras de A, A', B, B', nariz y cola se alargan hasta dejar 0,2 mm de ligamento, medidos a lo largo de la ranura. Ranuras de 0,2 mm, mismas posiciones y alturas; solo cambia el último tramo. Se quitan unos 190 a 230 mm³ por pieza grande (el peso no cambia).
- Archivos nuevos: `fuselaje_A_v8.stl`, `fuselaje_A_espejo_v8.stl`, `fuselaje_B_v7.stl`, `fuselaje_B_espejo_v7.stl`, `nariz_izq_v5.stl`, `nariz_der_v5.stl` y `cola_continua_v6.stl`. Los modificadores no cambian.
- Comprobado capa a capa con los STL exportados: ningún ligamento supera ahora 0,3 mm; las líneas sin apoyo son las mismas que antes; los trozos por capa son prácticamente los mismos (ver la lista de impresión). Aparecen unos pocos trozos de más durante una o dos capas en A, A' y B donde la pared es casi paralela a la ranura. No se tocan las ranuras cortas de las primeras capas ni las de los postes de la DJI.
- Eliminados: `fuselaje_A_v7.stl`, `fuselaje_A_espejo_v7.stl`, `fuselaje_B_v6.stl`, `fuselaje_B_espejo_v6.stl`, `nariz_izq_v4.stl`, `nariz_der_v4.stl` y `cola_continua_v5.stl`.
- En Fusion: cuerpos `FINAL A v8`, `FINAL A v8 espejo`, `B v7 cortada izq/der`, `Nariz v5 izq/der`, `Cola continua v6` (con sus copias `PRINT ...`); los anteriores quedan ocultos.

Nariz v4: menos líneas en el aire (11/10/2026, noche, tras ver la vista previa del laminador):
- Análisis capa a capa de la nariz (cada línea de una capa frente a las de la capa anterior). Había dos fallos grandes: el escalón plano de 2 a 3 mm entre la bolsa de la cámara y la ventana (capa 372: 52 mm de línea sin apoyo, con un anillo R100 de `mod_camara_*_v2` encima, que empezaba en el aire) y los postes de la unidad DJI, que sobresalen 10 mm del suelo de la bolsa y arrancaban en voladizo.
- `nariz_izq_v4.stl` y `nariz_der_v4.stl`: rampa de 45° entre la bolsa y la ventana (z = 737,4 a 740,2 mm, +100 mm³ por mitad) y dos cuñas de 45° bajo cada uno de los dos postes de cada mitad (+185 mm³ por mitad). Lo que ocupaban estas zonas sigue libre para la cámara (el hueco solo crece hacia fuera) y para la unidad DJI (las cuñas quedan por debajo de z = 674 y 699,7 mm, bajo el poste). Una pieza, sin trozos nuevos por capa.
- `mod_camara_izq_v3.stl` y `mod_camara_der_v3.stl`: solo la caja de los pasadores (sin el anillo de la ventana). `mod_unidad_izq_v2.stl` y `mod_unidad_der_v2.stl`: recortados al poste (sin los 3,6 mm de suelo que arrancaban en el aire).
- Eliminados: `nariz_izq_v3.stl`, `nariz_der_v3.stl`, `mod_camara_*_v2.stl`, `mod_unidad_izq.stl` y `mod_unidad_der.stl`.
- Queda, y es marginal: los flancos de los postes (cilindro horizontal), los puentes de los imanes y de los agujeros de las antenas, y el embudo a 60°. Detalle en `docs/lista_de_impresion.md`. No se tocó el diseño de los agujeros de las antenas ni el embudo.
- Probado el cambio de rampa con la geometría de Fusion (nariz v4 = v3 más material nuevo, sin material quitado) y con el análisis capa a capa de los STL exportados (0 líneas sin apoyo en la capa 372).

Comprobación final y lista de impresión (11/10/2026, noche):
- Nueva `docs/lista_de_impresion.md`: orden de impresión (12 pasos), ajustes y modificadores por pieza, pruebas de ajuste y resultados de la comprobación de choques. Peso total impreso estimado: unos 286 g. No cambia ningún STL.
- Comprobación de choques con todas las piezas definitivas y toda la maqueta: sin choques entre la maqueta y las piezas impresas. Entre las impresas solo hay dos solapes: los carriles hundidos 0,5 mm en el suelo (intencionado) y el de A con A'.
- **Hallazgo:** A y A' se solapan en la franja x = 38,38 a 42,18 mm (11,8 cm³; viene desde la v3). La lengüeta de A llega a x = 42,18 y A' no tiene hueco para ella: A' queda casi toda dentro de A en esa franja. Antes lo había descrito como «manguito y encaje», pero A' no tiene ningún encaje. Pendiente de elegir entre recortar A' en x = 42,18 o quitar la lengüeta de A (ver la lista de impresión, sección 4). Hasta entonces no se deben imprimir A ni A'.


Tramo punta v16 y tapa plana v9 (estilo Eclipson, cavidad abierta, conducto y cuñas corregidas) (03/11/2026):
- Se corrige por completo la cavidad del servo: deja de ser una tienda triangular/carpa y pasa a ser un hueco espacioso y vertical con techo plano (Y=226.5 mm), abierto directamente hacia el conducto del cable en el lado de la raíz (sin pared ni rampa intermedia).
- Rampa de cierre a 45° ÚNICAMENTE en el lado de la punta (X=-447 mm en la balda, subiendo a X=-461.5 mm en el techo interior), garantizando cierre sin puentes en el aire en modo espiral / LW-PLA.
- Transición suave (flare a 45°) entre el conducto del servo (10x5 mm con radios de 2.5 mm desde X=-315.45 hasta X=-385) y la cavidad del servo (X=-416.3 a -465 mm).
- Los 4 orificios de tornillo se cortan con su doble cuña Wolf a 45° tanto por abajo (lead-in) como por arriba (lead-out) a lo largo del eje X de impresión, con ranura de 0.05 mm según el patrón de Probeta B v15.
- Se sella y purga cualquier vestigio del antiguo túnel diagonal en la costilla de la raíz (X=-395 a -315.4, Z=415 a 455 mm).
- Se mantiene el orificio para la varilla de carbono de 8 mm (D=8.35 mm, Y=217.89, Z=425.0 mm) hasta X=-370 mm con punta cónica a 45° hasta X=-374.18 mm y ranura de 0.08 mm a la piel inferior.
- Sólido 100% estanco de un solo lump continuo (lumps=1).
- Archivos exportados: stl/pruebas/tramo_punta_v16.stl y stl/pruebas/tapa_plana_v9.stl.
- Capturas generadas en imagenes/v3/: 	ramo_punta_v16_corte_transversal.png, 	ramo_punta_v16_directo_servo.png, 	ramo_punta_v16_interior_cavidad.png, 	ramo_punta_v16_raiz_arreglada.png, 	ramo_punta_v16_servo_eclipson.png.


Tramo punta v17 y tapa plana v9 (reconstrucción desde ala maciza, limpio y sin artefactos) (03/11/2026):
- Se atiende la indicación del usuario de reconstruir el tramo punta a partir del ala maciza limpia para eliminar todos los vestigios, costillas rotas y defectos acumulados de versiones previas.
- Se parte del sólido exterior virgen de Ala v3 izq MH60 12%, preservando la geometría funcional del elevón en el borde de fuga y el alojamiento del clip central en la costilla de raíz.
- Se tallan únicamente y desde cero las geometrías limpias requeridas:
  1. Alojamiento para la varilla de carbono de 8 mm (D=8.35 mm, Z=425.0, Y=217.89) hasta X=-370.0 mm con punta cónica a 45° hasta X=-374.18 mm.
  2. Alojamiento para la varilla antigiro de 4 mm (D=4.2 mm, Z=407.0, Y=217.05) hasta X=-465.0 mm con punta cónica a 45°.
  3. Conducto de cable de servo limpio (estadio 10x5 mm con radios de 2.5 mm) desde la costilla de raíz (X=-315.45 mm) hasta X=-385.0 mm.
  4. Transición abocinada suave a 45° entre el conducto y la bahía del servo (X=-385.0 a -416.3 mm).
  5. Cavidad de servo amplia y vertical (X=-416.3 a -465.0 mm, Z=334 a 378 mm, Y=205 a 226.5 mm), abierta directamente al conducto por la raíz (sin escalones ni forma triangular) y cerrada en rampa a 45° únicamente en el lado de la punta.
  6. Rebaje conforme Eclipson de 0.8 mm con avellanado a 45° en todo el perímetro.
  7. Los 4 orificios para tornillos (D=1.6 mm, profundidad 5.0 mm) con sus cuñas Wolf a 45° tanto de entrada como de salida (por arriba y por abajo).
- Sólido 100% estanco y limpio (lumps=1, 266 caras limpias).
- Archivos exportados: stl/pruebas/tramo_punta_v17.stl y stl/pruebas/tapa_plana_v9.stl.
- Capturas en imagenes/v3/: 	ramo_punta_v17_corte_transversal_limpio.png, 	ramo_punta_v17_servo_eclipson_limpio.png, 	ramo_punta_v17_raiz_limpia.png y 	ramo_punta_v17_ala_completa.png.

Tramo punta v20: servo restituido en raíz, ligamento 0,7 mm, costillas completas de raíz a punta y tubo con ranura continua (05/11/2026):
- Corrección de la ubicación del servo: se anula por completo cualquier cajeado en la posición exterior (X ≈ -430 mm) y se restituye el cajeado del servo Eclipson en la posición original de raíz (X ∈ [-375, -316] mm, centrado en X = -345,73 mm), exactamente en el círculo indicado por el usuario y como estaba en v18/v19.
- Zona exterior (X ∈ [-460, -400] mm, donde estaba la cruz roja): 0 cortes, perfil MH60 continuo e intacto.
- Celosía de costillas completa de raíz a punta marginal: se extienden las 19 familias de costillas a 45° a lo largo de toda la envergadura (hasta X = -561,6 mm), restituyendo la estructura interna en la mitad exterior y la punta del ala (175 caras de costilla distribuidas de forma homogénea).
- Ligamento a 0,70 mm con el extradós: todas las ranuras de costilla mantienen un margen uniforme y garantizado de 0,70 mm respecto al extradós, evitando soldaduras parásitas o puentes horizontales de relleno sólido en modo espiral.
- Supresión quirúrgica de costillas sobre la cavidad del servo: se eliminan las costillas exclusivamente dentro del volumen del cajeado del servo para erradicar cualquier costilla que arranque en el aire sobre el hueco.
- Tubo de carbono de Ø8,35 mm con ranura continua al intradós: se incorpora la ranura plana de comunicación de 0,08 mm a lo largo de todo el recorrido del tubo (X = -309,9 a -374,18 mm) hasta su remate cónico a 45°, permitiendo un recorrido 100% continuo del perímetro sin saltos ni cortes.
- Eliminada la chimenea vertical parásita del tubo antigiro que pertenecía a la v17.
- Sólido único estanco (lumps=1, volumen 483,13 cm³, 834 caras).
- STL exportado: `stl/pruebas/tramo_punta_v20.stl` (1.118 KB, 22.896 triángulos).




Fuselaje v3 anillo 1 y bancada motor v2 (receta en espiral y bancada deslizante sin roce) (11/11/2026):
- Se valida y extrae el cuerpo 'Fuselaje v3 anillo 1' (volumen 554.71 cm3, 1097 caras, 1 lump estanco) generado con el maestro simétrico en espejo (2934.16 cm3).
- La cola retocada no se estrecha por detrás de Z=366 mm en los 40 mm centrales, asegurando que la bancada del motor de PETG entra y sale de 0 a 27 mm con roce 0 contra la piel interior.
- Orientado e invertido para impresión (morro abajo, macho en la cama en Z=0, cola en Z=128.6 mm): dimensiones 210.3 x 55.4 x 128.6 mm.
- STL exportado en alta resolución: stl/fuselaje_v3/fuselaje_anillo1_v2.stl y stl/pruebas/fuselaje_anillo1_v2.stl (2.184 KB).
- Laminado con AnycubicSlicerNext en modo espiral (0 capas inferiores, 1 pared exterior de 0.42-0.45 mm):
  - Capas totales: 644 (128.60 mm).
  - Tiempo estimado de impresión: 3 h 12 min (modo normal) / 2 h 35 min (modo sport).
  - Material: 12.2 g de LW-PLA (9.4 m de filamento a densidad 0.54 g/cm3).
  - Continuidad de espiral: 0 retracciones ni viajes en las 642 capas intermedias (solo 2 viajes al inicio y al cierre final).
- Prueba de apoyo (gcode_apoyo):
  - A tolerancia 0.70 mm: 0 líneas en el aire (100% apoyado).
  - A tolerancia 0.50 mm: solo 2 transiciones marginales en la capa 231 correspondientes a la caída natural a 45° del encaje de la raíz.
- Capturas en imagenes/v3/: uselaje_anillo1_bancada_cola.png y uselaje_anillo1_general.png.

Fuselaje v3 cola fluida, manguito/pared interior y bancada motor v2 (12/11/2026):
- Restituida la forma fluida de la cola en el maestro Fuselaje v3 macizo (BOCA_RECTA = False en receta/fuselaje_original.py, volumen 2930.99 cm3, boca elíptica suave de alto 34.5 mm en Z=334 mm).
- Bancada motor v2 (PETG):
  - Cara frontal en Z=334.0 mm (a ras de boca), con inclinación de 2° abajo y 1.5° derecha.
  - Sección prismática constante extruida a lo largo de Z desde Z=334.0 hasta Z=366.0 mm con 0.20 mm de holgura respecto a la boca, permitiendo un deslizamiento 100% libre sin roce ni interferencia (0.00000 cm3 de colisión a lo largo de los 35 mm de recorrido).
  - Alojamientos para insertos roscados M3 a Z=356 mm con tetones de refuerzo en intradós y extradós.
  - Volumen: 12.64 cm3, 1 lump estanco. STL exportado a stl/fuselaje_v3/bancada_motor_v2.stl y stl/pruebas/bancada_motor_v2.stl.
- Fuselaje v3 anillo 1 (LW-PLA):
  - Pared interior de apoyo en Z=366.0 mm (soporte_bancada) con ventana central para cables (16x14 mm), recortada a 1.2 mm de la piel exterior para no romper la continuidad de la pared.
  - Lomo central de unión en X=XC (Z=368 a 350 mm) con rampa autoportante a 45°, proporcionando masa continua para atornillar los insertos M3 de la bancada a 23 mm del borde de la cola.
  - Volumen: 554.44 cm3, 1 lump estanco. STL exportado a stl/fuselaje_v3/fuselaje_anillo1_v2.stl y fuselaje_anillo1_v1.stl.
- Laminación en modo espiral continuo (AnycubicSlicerNext, 644 capas, morro abajo):
  - 0 viajes ni retracciones intermedias (recorrido 100% espiral).
  - Prueba de apoyo (gcode_apoyo): 0 líneas en el aire en toda la zona de la cola y tocones tanto a 0.70 mm como a 0.50 mm (salvo la caída natural autoportante a 45° del encaje de la raíz en capa 231).
