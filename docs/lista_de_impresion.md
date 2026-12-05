# Blue Bullet v3 — Lista de Impresión y Ajustes

Última actualización: **05/12/2026** (Versión definitiva v3).

Todos los archivos definitivos se encuentran en **`STL_DEFINITIVO_v3/`**, ya **orientados en posición de impresión (`Z = 0` sobre la cama)** y auditados en **OrcaSlicer / Anycubic Slicer Next** (generadores *Arachne* y *Classic*). **No gires ninguna pieza y no se requiere ningún modificador (`R100`/`S3`/`S4`).**

---

## 1. Perfiles de impresión (Anycubic Kobra 3 · Boquilla 0,4 mm)

| Perfil | Material | Capa | Paredes | Relleno | Capas sup. / inf. | Flujo / Temp. | Soportes |
|---|---|---:|---:|---:|---:|---:|---|
| **LW-PLA Espiral** | eSUN ePLA-LW | **0,20 mm** *(fija, sin capa variable)* | **1** *(Modo Espiral, `0,45 mm`)* | **0 %** | **0 sup.** / **0 inf.** *(o 2–3 en base cerrada)* | **55 %** · 235 °C | **Ninguno** *(Brim 5–8 mm)* |
| **PLA Precisión** *(tapas servo `AP05`, `AP02`, `AP04`, `AP06`, `AP07`, `FP07`, `FP08`, `FP09`, `FP12`, `FP14`)* | PLA estándar | **0,16 – 0,20 mm** | 2–4 | 25–100 % | 3–5 / 3–5 | 100 % · 205–215 °C | **Ninguno** |
| **PLA Auxiliar** *(placas raíz, trineo, bandejas, rejilla, etc.)* | PLA estándar | **0,20 mm** | 3 | 20–30 % | 4 / 4 | 100 % · 205–215 °C | **Ninguno** |
| **PETG Bancada** (`FP01`) | PETG | **0,20 mm** | 4–5 | 60–100 % | 5 / 5 | 100 % · 235–245 °C | **Ninguno** |
| **TPU GPS** (`FP18`) | TPU 95A | **0,20 mm** | 3 | 20 % | 4 / 4 | 100 % · 220–230 °C | **Ninguno** |

> **Ajustes clave en LW-PLA Espiral (Anycubic Slicer Next / OrcaSlicer):**
> - **Ancho de línea `Outer wall = 0,45 mm`** (garantiza fusión limpia de costillas contra la piel tanto en alas/winglets `LIG = 0,70 mm` como en fuselaje `LIG = 0,74–0,79 mm` en `F01`/`F02`/`F03`/`F05` y pliegues dobles en `F04`, además de holguras perfectas en todos los machihembrados), **`Slice gap closing radius = 0`**, **`Resolution = 0,005 mm`**, generador *Arachne* (o *Classic*).
> - **Altura de capa fija `0,20 mm` (NO usar altura de capa variable):** en LW-PLA espumante cambiar la altura de capa altera el caudal volumétrico y provoca bandas sobre-espumadas.
> - **Cooling y temperatura:** misma temperatura en capa 1 y demás capas (`235 °C`), ventilador `Min 30 % (60 s)` → `Max 60 % (5 s)` con **`Slow printing down for better layer cooling = OFF`** (frenar en capas cortas hace sobre-espumar el LW-PLA).
> - **Capas inferiores (`Bottom shell layers`):** usar **`0`** en **`A01`**, **`A02`**, **`A04`** y **`A06`** (muy importante en **`A04`** y **`A06`** para no tapar sus bocas hembra abiertas). En piezas donde quieras **`2–3` capas inferiores** (p. ej. `A05`, `A07`), usa patrón **`Concentric`** en `Bottom surface` y `Internal solid infill`, flujo `0,85` en ambas, `Apply gap fill = Nowhere` y `Number of slow layers = 1` para evitar acumulaciones en las capas 1–2.
> - **PLA Precisión (`0,16 mm`)**: especialmente recomendado en **`AP05`** (`5 × 0,16 = 0,80 mm` exactos de placa, avellanados M2 y agujeros en gota del `MG90S` mucho más nítidos).
> - **Brim exterior**: `5–8 mm` en piezas LW-PLA altas y esbeltas (`A01`, `A02`, `A04`, `A05`, `F05`, `A06`, `A07`) para garantizar adhesión perfecta.

---

## 2. Fuselaje — Estructura en LW-PLA (`STL_DEFINITIVO_v3/01. FUSELAJE/01A. Estructura Fuselaje (LW-PLA)/`)

| ID | Archivo STL | Cant. | Medidas en cama (mm) | Peso est. (g) | Notas de impresión |
|---|---|---:|---|---:|---|
| **F01** | `F01. Fuselaje Anillo 1 - Cola (LW-PLA costillado).stl` | 1 | `210,3 × 56,1 × 126,9` | ~42 | Cara delantera lisa a ras en `Z = 461,5` (hembra `5,5 mm` para camisa `FP19`), **túneles cerrados continuos `Ø8` carbono y pasacables servo**, 7+7 costillas + **5 costillas sobre nicho `FP05`** (`maxOv = 0,69 mm`), 4 pozos M2 + pasacables GPS. **Imprimir con `Bottom = 0` + Brim 5 mm** |
| **F02** | `F02. Fuselaje Anillo 2 - Centro (LW-PLA costillado).stl` | 1 | `210,3 × 65,7 × 99,0` | ~37,5 | Cara trasera hembra limpia `6 mm` para camisa `FP19` + cuello macho delantero 360° hacia `F03`, celosía zigzag `±35°` soldada nodo a nodo y a las paredes de bahía (`0,76–0,79 mm`, `maxOv = 0,43 mm`). Imprimir con `Bottom = 0` + Brim 5 mm |
| **F03** | `F03. Fuselaje Anillo 3 - Delantero (LW-PLA costillado).stl` | 1 | `210,3 × 70,1 × 111,5` | ~40 | Cuello delantero liso, celosía zigzag `±34°` soldada nodo a nodo y a las paredes de bahía (`0,76–0,79 mm`, `maxOv = 0,46 mm`) y bolsillos `FP08`. Imprimir con `Bottom = 0` + Brim 5 mm |
| **F04** | `F04. Morro desmontable (LW-PLA costillado).stl` | 1 | `138,9 × 72,7 × 79,5` | ~16 | Punta delantera plana en cama (`Bottom = 0` + Brim 5 mm). Costillas y carriles `FP10` por pliegue doble directo desde la piel (`0,08 mm`, 100 % fusionados) + conos laterales para `FP09` |
| **F05** | `F05. Tapa bahia superior (LW-PLA costillado).stl` | 1 | `75,2 × 23,5 × 197,8` | ~19,4 | De pie (`197,8 mm` alto). 13 costillas verticales de techo (`72–90°`) + 6 horizontales de falda (`90°`), ranura estrecha `0,04 mm` y ligamento `0,74 mm` (fusión `+0,16 mm` a `0,45 mm`, 0 fallos de `0,42` a `0,50 mm`, `maxOv = 0,38 mm`). **Usar `Slice gap closing radius = 0` + Brim 8 mm** |

---

## 3. Fuselaje — Piezas Auxiliares (`STL_DEFINITIVO_v3/01. FUSELAJE/01B. Piezas Auxiliares Fuselaje (PETG y PLA)/`)

| ID | Archivo STL | Mat. | Cant. | Medidas en cama (mm) | Relleno | Notas |
|---|---|---|---:|---|---:|---|
| **FP01** | `FP01. Bancada motor (PETG).stl` | **PETG** | 1 | `64,3 × 34,3 × 30,0` | 45 % *(Gyroid, 4 paredes)* | **Aligerada (`11,4 g` PETG, `−39 %` peso)**, cara trasera plana en cama (`0` soportes: 6 ventanas 45° + ventana cables 45° cerrada en `Z = 12,5 mm` + 2 ranuras refrigeración + orejas vaciadas). Brim 8 mm, cama 80 °C, vent. 20–30 %. Lleva 2 insertos térmicos de latón `M3 × Ø5 × L4 mm` |
| **FP02** | `FP02. Placas raiz fuselaje izq y der (2x PLA) - IZQ / DER.stl` | PLA | 2 | `259,3 × 31,2 × 9,6` | 30 % | Colocar en diagonal si tu cama es de 250 mm (`259,3 mm` de largo) |
| **FP04** | `FP04. Pletina frontal cierre tapa (PLA).stl` | PLA | 1 | `75,6 × 20,9 × 6,5` | 30–100 % | **Ajustada (`3,87 g` PLA, `lumps = 1`, `0` soportes):** arco subido a ras del cuello de `F03` (`0,13 mm` dentro de piel `0,45 mm` de `F04`), patas asentadas en `Y = 234,05` (`+0,62 mm` real) y puente reforzado sobre ranura |
| **FP05** | `FP05. Lengueta trasera tapa (PLA).stl` | PLA | 1 | `21,5 × 11,0 × 18,8` | 50 % | Tope trasero de `F05`, lengüeta engrosada a `3,25 mm` (`0,25 mm` de ajuste firme bajo `F01` + chaflán de entrada `45°`) |
| **FP06** | `FP06. Caja guia pestillo tapa (PLA).stl` | PLA | 1 | `21,0 × 43,4 × 9,6` | 30 % | Aloja muelle `Ø4,5 × 20 mm` |
| **FP07** | `FP07. Pestillo deslizante muelle O4.5 (PLA).stl` | PLA | 1 | `36,3 × 10,8 × 12,0` | 50 % | Orientado para máxima resistencia a cizalladura |
| **FP08** | `FP08. Soportes inserto M3 morro izq y der (2x PLA) - IZQ / DER.stl` | PLA | 2 | `17,2 × 8,0 × 9,5` | 100 % | 1 inserto térmico de latón `M3 × Ø5 × L4 mm` por pieza. Cara delantera plana **a ras del borde de `F03`** (`Z = 666,5`) para colocación intuitiva y mayor rigidez; imprime plano en `Z = 0` sin soportes |
| **FP09** | `FP09. Refuerzos conicos morro izq y der (2x PLA) - IZQ / DER.stl` | PLA | 2 | `8,4 × 8,4 × 6,4` | 100 % | Cara plana trasera en cama |
| **FP10** | `FP10. Trineo FPV DJI O4 Pro unificado (PLA).stl` | PLA | 1 | `51,6 × 70,7 × 33,4` | 25 % | **Optimizado DJI O4 Air Unit Pro (`12,47 g` PLA, `0` soportes):** base prolongada hasta tope con `FP13` (`0,10 mm`) y `F03` atrás, laterales de cámara `+1,5 mm` (`+1,25 mm` libres frente a O4 Pro y `0 %` viñeteo en `155°` Ultra-Wide) |
| **FP11** | `FP11. Rejilla antenas DJI (PLA).stl` | PLA | 1 | `39,2 × 56,5 × 14,4` | 30 % | Ventilación superior DJI |
| **FP12** | `FP12. Orejeta rosca M2 rejilla (PLA).stl` | PLA | 1 | `12,5 × 5,6 × 13,5` | 100 % | **Con espiga trasera de centrado (`0,68 g` PLA, `0,16 mm`, `0` soportes):** encaja `1,45 mm` en la ranura de `FP04` (`0,15 mm` holgura/cara, `0,25 mm` libre del pestillo `FP07`). Apoya 100 % plana sobre su cara delantera `Z = 0` |
| **FP13** | `FP13. Tapa frontal aerodinamica camara (PLA).stl` | PLA | 1 | `62,0 × 36,6 × 7,3` | 30 % | Cara plana en cama |
| **FP14A/B** | `FP14A / FP14B. Vaina antena DJI izq / der a 45 deg (PLA).stl` | PLA | 2 | `6,5 × 6,6 × 16,1` | 100 % | Usar Brim pequeño (piezas ligeras) |
| **FP15** | `FP15. Pestana delantera rejilla antenas (PLA).stl` | PLA | 1 | `13,3 × 7,1 × 7,0` | 100 % | Enganche delantero de `FP11` |
| **FP16** | `FP16. Bandeja Matek F405-Wing V2 (PLA).stl` | PLA | 1 | `76,4 × 57,7 × 31,7` | 25 % *(3 paredes)* | **Aligerada (`8,27 g` PLA, `−44 %`, `0` soportes):** base `1,60 mm` con 3 ventanas, puente de flexión reforzado `14,5 × 2,2 mm` + cartelas `45°`, 4 torretas Matek en cota exacta y **tiradores superiores plegados con labio para uña/dedo** |
| **FP17** | `FP17. Bandeja bateria (PLA).stl` | PLA | 1 | `70,2 × 118,0 × 9,0` | 25 % | 100 % plana en cama (`0` puentes, `0` soportes). Apoya de raíl a raíl (`Y = 205,1`) dejando `5,1 mm` libres debajo para velcros y cables |
| **FP18** | `FP18. Soporte GPS GEP-M10-DQ (TPU).stl` | **TPU** | 1 | `31,6 × 30,1 × 10,7` | 20 % | Orejetas planas apoyadas en `Z = 0`, 4 taladros M2 |
| **FP19** | `FP19. Camisa machihembrada F01-F02 (PLA).stl` | PLA | 1 | `209,1 × 49,5 × 11,0` | 100 % *(3 paredes)* | **Camisa de unión 360° (`4,7 g` PLA, `0` soportes):** solapa `5,5 mm` en `F01` + `5,5 mm` en `F02` (`1,0 mm` pared maciza, `0,15 mm` holgura) |

*(Nota: `FP03` se eliminó en v3 al integrarse el enrase de la tapa directamente en `F01`.)*

---

## 4. Alas, Elevones y Winglets — Estructura en LW-PLA (`STL_DEFINITIVO_v3/02. ALAS, ELEVONES Y WINGLETS/02A. Estructura Alas y Superficies (LW-PLA costillado)/`)

| ID | Archivo STL | Cant. | Medidas en cama (mm) | Peso est. par (g) | Notas de impresión |
|---|---|---:|---|---:|---|
| **A01** | `A01. Ala tramo raiz izq y der (2x LW-PLA costillado) - IZQ / DER.stl` | 2 | `339,5 × 31,1 × 243,7` | ~128 | **Girar en diagonal (~45°)** en cama de 250×250 mm (`243,7 mm` alto). `Bottom = 0`. Cono del perno `C02` unido a la costilla diagonal piel a piel; borde de fuga `1,15 mm` |
| **A02** | `A02. Ala tramo punta izq y der (2x LW-PLA costillado) - IZQ / DER.stl` | 2 | `251,8 × 24,4 × 255,3` | ~68 | Girar ligeramente en diagonal (`255,3 mm` alto; entra en camas de 256–260 mm). `Bottom = 0`, Brim 8 mm. Incluye macho superior hueco (`3,60 mm`) para `A06` |
| **A04** | `A04. Elevon mitad A interior izq y der (2x LW-PLA costillado) - IZQ / DER.stl` | 2 | `83,0 × 7,0 × 119,2` | ~6,3 | **Imprimir con `Bottom shell layers = 0`** + Brim 8 mm (base abierta hembra `6,6 mm` para el macho de `A05`). Costillado denso `±45°` paso `20 mm`, taladros `C02` `Ø2,55 mm`, rebaje a 45° para `AP04` y TE `1,15 mm` |
| **A05** | `A05. Elevon mitad B exterior izq y der (2x LW-PLA costillado) - IZQ / DER.stl` | 2 | `77,5 × 6,0 × 131,4` | ~5,8 | Apoya plano en la punta exterior (`Bottom = 2` en `Concentric` + Brim 8 mm). **Macho hueco cerrado de `5,8 mm`** arriba con costilla interna, costillado denso paso `20 mm`, taladros `C02` `Ø2,55 mm` y TE `1,15 mm` |
| **A06** | `A06. Winglet mitad raiz izq y der (2x LW-PLA costillado) - IZQ / DER.stl` | 2 | `151,1 × 26,1 × 37,0` | ~8 | **Imprimir con `Bottom shell layers = 0`** + Brim 6 mm (base abierta hembra para `A02`). 7 costillas delanteras con **doble rampa simétrica a 45° desde ambas pieles** (soldadas en el centro `LIG = 0,70 mm`) + 2 costillas traseras desde Capa 1 y corte superior plano a 45° con 2 pozos `Ø2,50 mm` |
| **A07** | `A07. Winglet mitad punta izq y der (2x LW-PLA costillado) - IZQ / DER.stl` | 2 | `135,6 × 40,3 × 68,1` | ~14 | Base 100 % plana sobre el corte a 45° (`Bottom = 0` o `2–3` en `Concentric`), 9 costillas piel a piel (`LIG = 0,70 mm`) y 2 pozos verticales `Ø2,50 mm`. Usar Brim 6 mm |

---

## 5. Alas — Piezas Auxiliares en PLA (`STL_DEFINITIVO_v3/02. ALAS, ELEVONES Y WINGLETS/02B. Piezas Auxiliares Alas (PLA)/`)

| ID | Archivo STL | Cant. | Medidas en cama (mm) | Relleno | Notas |
|---|---|---:|---|---:|---|
| **AP01** | `AP01. Placas raiz ala izq y der (2x PLA) - IZQ / DER.stl` | 2 | `258,7 × 31,1 × 12,0` | 30 % | Colocar en diagonal en cama de 250 mm. Alojan 2 tuercas M3 cada una |
| **AP02** | `AP02. Clips centrales elevon izq y der (2x PLA) - IZQ / DER.stl` | 2 | `10,1 × 7,8 × 4,8` | 100 % | Refuerzo central de bisagra |
| **AP04** | `AP04. Patillas elevon izq y der (2x PLA) - IZQ / DER.stl` | 2 | `9,4 × 22,3 × 16,1` | **100 % *(5 paredes)*** | **Reforzada (`~0,95 g` PLA, `0,16 mm`, `0` soportes):** base trapezoidal `45°` exacta al rebaje de `A04` (`2,40 mm` espesor + cartelas raíz `45°` con empalmes curvos), **aleta `2,00 mm`**, punta `Ø7,0 mm` (`2,70 mm` pared alrededor del agujero `Ø1,60 mm`). Apoya plana en `Z = 0` |
| **AP05** | `AP05. Tapa servo ala izq y der (2x PLA) - IZQ / DER.stl` | 2 | `65,5 × 61,0 × 12,2` | **100 % *(5–6 paredes)*** | **Capa `0,16 mm` y 100 % macizo (`5–6` paredes, `~5,7 g`)** para máxima resistencia al atornillar. Torretas reforzadas `8,15 × 8,0 mm` (`23,7 mm` libres), contrafuertes hasta `Y = 220,5` y taladros M2 `Ø1,86 mm`, `0` soportes |
| **AP06** | `AP06. Cuña refuerzo bisagra A01 izq y der (2x PLA) - IZQ / DER.stl` | 2 | `27,2 × 5,7 × 10,0` | 25–100 % | Apoya plana sobre cara exterior (`Z = 0`), 0 soportes. Refuerza la bisagra interior `C02` dentro del hueco trasero de `A01` |
| **AP07** | `AP07. Cuña refuerzo bisagra A06 izq y der (2x PLA) - IZQ / DER.stl` | 2 | `15,3 × 4,5 × 8,0` | 25–100 % | Apoya plana sobre cara exterior (`Z = 0`), 0 soportes. Refuerza la bisagra exterior `C02` dentro de la boca trasera abierta de `A06` |

*(Nota: las antiguas pletinas `AP03` se eliminaron en la v3 definitiva al pasar la unión `A02` ↔ `A06` a machihembrado directo sin piezas auxiliares.)*

---

## 6. Orden de impresión recomendado

1. **Bloque 1 — Fuselaje LW-PLA**: `F01`, `F02`, `F03`, `F04`, `F05`.
2. **Bloque 2 — Auxiliares Fuselaje (PETG / PLA / TPU)**: `FP01` (PETG), `FP18` (TPU), y el resto de `FP02..FP17` (PLA, puedes agrupar varias piezas pequeñas en una sola cama).
3. **Bloque 3 — Alas LW-PLA**: `A01` (IZQ/DER), `A02` (IZQ/DER), `A04` (IZQ/DER, **`Bottom = 0`**), `A05` (IZQ/DER), `A06` (IZQ/DER, **`Bottom = 0`**), `A07` (IZQ/DER).
4. **Bloque 4 — Auxiliares Alas (PLA)**: `AP01`, `AP02`, `AP04`, `AP05`, `AP06`, `AP07` (IZQ/DER).

> **Proyecto preconfigurado**: tienes también [Blue Bullet slicer project.3mf](../Blue%20Bullet%20slicer%20project.3mf) en la raíz del proyecto para abrirlo directamente en Anycubic Slicer Next.
