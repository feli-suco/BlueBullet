🌐 **Idioma / Language:** **Español** | [English](en/PRINTING_LIST.md)

# Blue Bullet v3 — Lista de Impresión y Ajustes

Última actualización: **17/12/2026** (Versión definitiva v3 reforzada).

Todos los archivos definitivos se encuentran en **`STL_DEFINITIVO_v3/`**, ya **orientados en posición de impresión (`Z = 0` sobre la cama)** y auditados en **OrcaSlicer / Anycubic Slicer Next** (generadores *Arachne* y *Classic*). **No gires ninguna pieza y no se requiere ningún modificador (`R100`/`S3`/`S4`).**

---

## 1. Perfiles de impresión (Anycubic Kobra 3 · Boquilla 0,4 mm)

| Perfil | Material | Capa | Paredes | Relleno | Capas sup. / inf. | Flujo / Temp. | Soportes |
|---|---|---:|---:|---:|---:|---:|---|
| **LW-PLA Espiral** | eSUN ePLA-LW | **0,20 mm** *(fija, sin capa variable)* | **1** *(Modo Espiral, `0,45 mm`)* | **0 %** | **0 sup.** / **0 inf.** *(o 2–3 en base cerrada)* | **55 %** · 235 °C | **Ninguno** *(Brim 5–8 mm)* |
| **PLA Precisión** *(tapas servo `AP05`, `AP02`, `AP04`, `AP06`, `AP07`, `FP07`, `FP14`)* | PLA estándar | **0,16 – 0,20 mm** | 2–4 | 25–100 % | 3–5 / 3–5 | 100 % · 205–215 °C | **Ninguno** |
| **PLA Auxiliar** *(placas raíz, anillos unión morro `FP20`/`FP21`, trineo, bandejas, rejilla, etc.)* | PLA estándar | **0,20 mm** | 3–4 | 25–30 % *(o 100 % en `FP20`/`FP21`)* | 4 / 4 | 100 % · 205–215 °C | **Ninguno** |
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
| **F01** | `F01. Fuselaje Anillo 1 - Cola (LW-PLA costillado).stl` | 1 | `210,3 × 56,6 × 126,9` | ~43 | Cara delantera lisa a ras en `Z = 461,5` (hembra `5,5 mm` para camisa `FP19`), **túneles cerrados continuos `Ø8` carbono y pasacables servo**, **costillado reforzado cruzado `8+8` delante y `8+8` detrás** cerrando el hueco del cable servo + 5 costillas sobre nicho `FP05`, 4 pozos M2 + pasacables GPS. **Imprimir con `Bottom = 0` + Brim 5 mm** |
| **F02** | `F02. Fuselaje Anillo 2 - Centro (LW-PLA costillado).stl` | 1 | `210,3 × 65,7 × 99,0` | ~35 | Cara trasera hembra limpia `6 mm` para camisa `FP19` + cuello macho delantero 360° hacia `F03`, celosía zigzag `±35°` soldada nodo a nodo y a las paredes de bahía (`0,76–0,79 mm`, `maxOv = 0,43 mm`). Imprimir con `Bottom = 0` + Brim 5 mm |
| **F03** | `F03. Fuselaje Anillo 3 - Delantero (LW-PLA costillado).stl` | 1 | `210,3 × 70,1 × 105,0` | ~58 | **Cuello macho exterior (`5 mm`, `Z = 655..660`) para collar `FP20` (0 cúter)**, celosía densa en panza, mejillas, tocones y muro escalera de bahía desde **Capa 1** + muescas libres para clips `FP16` (`Y = 211,8..220,4`). Imprimir con `Bottom = 0` + Brim 5 mm |
| **F04** | `F04. Morro desmontable (LW-PLA costillado).stl` | 1 | `126,2 × 70,4 × 71,0` | ~20 | **Cuello macho exterior (`5 mm`, `Z = 668,5..673,5`) para collar `FP21`**, **costillado monocasco 360° completo desde Capa 1 sin ningún hueco** (panza, flancos techo↔panza soldados a `0,58 mm`, tabiques en L alrededor de `FP10`/DJI O4 Pro y lomo delantero). Imprimir con `Bottom = 0` + Brim 5 mm |
| **F05** | `F05. Tapa bahia superior (LW-PLA costillado).stl` | 1 | `75,2 × 23,5 × 197,8` | ~18 | De pie (`197,8 mm` alto). 13 costillas verticales de techo (`72–90°`) + 6 horizontales de falda (`90°`), ranura estrecha `0,04 mm` y ligamento `0,74 mm` (fusión `+0,16 mm` a `0,45 mm`, 0 fallos de `0,42` a `0,50 mm`, `maxOv = 0,38 mm`). **Usar `Slice gap closing radius = 0` + Brim 8 mm** |

---

## 3. Fuselaje — Piezas Auxiliares (`STL_DEFINITIVO_v3/01. FUSELAJE/01B. Piezas Auxiliares Fuselaje (PETG y PLA)/`)

| ID | Archivo STL | Mat. | Cant. | Medidas en cama (mm) | Relleno | Notas |
|---|---|---|---:|---|---:|---|
| **FP01** | `FP01. Bancada motor (PETG).stl` | **PETG** | 1 | `64,3 × 34,3 × 30,0` | 45 % *(Gyroid, 4 paredes)* | **Aligerada (`11,4 g` PETG, `−39 %` peso)**, cara trasera plana en cama (`0` soportes: 6 ventanas 45° + ventana cables 45° cerrada en `Z = 12,5 mm` + 2 ranuras refrigeración + orejas vaciadas). Brim 8 mm, cama 80 °C, vent. 20–30 %. Lleva 2 insertos térmicos de latón `M3 × Ø5 × L4 mm` |
| **FP02** | `FP02. Placas raiz fuselaje izq y der (2x PLA) - IZQ / DER.stl` | PLA | 2 | `259,3 × 31,2 × 9,6` | 30 % | Colocar en diagonal si tu cama es de 250 mm (`259,3 mm` de largo) |
| **FP05** | `FP05. Lengueta trasera tapa (PLA).stl` | PLA | 1 | `21,5 × 11,0 × 18,8` | 50 % | Tope trasero de `F05`, lengüeta engrosada a `3,25 mm` (`0,25 mm` de ajuste firme bajo `F01` + chaflán de entrada `45°`) |
| **FP06** | `FP06. Caja guia pestillo tapa (PLA).stl` | PLA | 1 | `21,0 × 43,4 × 9,6` | 30 % | Aloja muelle `Ø4,5 × 20 mm` |
| **FP07** | `FP07. Pestillo deslizante muelle O4.5 (PLA).stl` | PLA | 1 | `36,3 × 10,8 × 12,0` | 50 % | Orientado para máxima resistencia a cizalladura |
| **FP10** | `FP10. Trineo FPV DJI O4 Pro unificado (PLA).stl` | PLA | 1 | `52,2 × 70,7 × 33,4` | 25 % | **Optimizado DJI O4 Air Unit Pro (`~12,5 g`, `0` soportes):** ensanchado a `52,2 mm` para ajuste firme a presión en `FP21` (`0,08 mm/lado`) con chaflán guía `0,5 mm`, base hasta tope con `FP13` (`0,10 mm`) y laterales de cámara `+1,5 mm` (`0 %` viñeteo en `155°`) |
| **FP11** | `FP11. Rejilla antenas DJI (PLA).stl` | PLA | 1 | `39,2 × 56,5 × 14,4` | 30 % | Ventilación superior DJI (atornilla atrás directo sobre la orejeta M2 integrada en `FP21`) |
| **FP13** | `FP13. Tapa frontal aerodinamica camara (PLA).stl` | PLA | 1 | `62,0 × 36,6 × 7,3` | 30 % | Cara plana en cama |
| **FP14A/B** | `FP14A / FP14B. Vaina antena DJI izq / der a 45 deg (PLA).stl` | PLA | 2 | `6,5 × 6,6 × 16,1` | 100 % | Usar Brim pequeño (piezas ligeras) |
| **FP15** | `FP15. Pestana delantera rejilla antenas (PLA).stl` | PLA | 1 | `13,3 × 7,1 × 7,0` | 100 % | Enganche delantero de `FP11` |
| **FP16** | `FP16. Bandeja Matek F405-Wing V2 (PLA).stl` | PLA | 1 | `76,4 × 64,2 × 31,7` | 25 % *(3 paredes)* | **Adelantada `+4 mm` con tope delantero contra `FP20` y 2 lengüetas + tope trasero contra `FP17` (`~9,2 g`, `0` soportes):** bloqueada en los 3 ejes sin juego, canal central `26,8 mm` para cables y clips delanteros reforzados |
| **FP17** | `FP17. Bandeja bateria (PLA).stl` | PLA | 1 | `70,2 × 121,0 × 9,0` | 25 % | 100 % plana en cama (`0` puentes, `0` soportes). Apoya de raíl a raíl (`Y = 205,1`, `5,1 mm` libres debajo para velcros/cables) y **llega hasta `Z = 601,0` haciendo tope directo con `FP16`** |
| **FP18** | `FP18. Soporte GPS GEP-M10-DQ (TPU).stl` | **TPU** | 1 | `31,6 × 30,1 × 10,7` | 20 % | Orejetas planas apoyadas en `Z = 0`, 4 taladros M2 |
| **FP19** | `FP19. Camisa machihembrada F01-F02 (PLA).stl` | PLA | 1 | `209,1 × 49,5 × 11,0` | 100 % *(3 paredes)* | **Camisa de unión 360° (`4,7 g` PLA, `0` soportes):** solapa `5,5 mm` en `F01` + `5,5 mm` en `F02` (`1,0 mm` pared maciza, `0,15 mm` holgura) |
| **FP20** | `FP20. Anillo union morro F03 (PLA).stl` | **PETG** *(o PLA)* | 1 | `143,8 × 72,9 × 7,5` | 10–30 % *(3 paredes)* | **Collar exterior de unión en `F03` (`9,9 g` medido en PETG, `0` soportes):** brida `2,5 mm` + collar exterior `5 mm` que abraza a ras el cuello de `F03`, **4 taladros pasantes M3** y **ranura integrada para el pestillo `FP07`** |
| **FP21** | `FP21. Anillo union morro F04 (PLA).stl` | **PETG** *(o PLA)* | 1 | `136,5 × 72,4 × 16,0` | 10–30 % *(3 paredes)* | **Collar exterior de unión en `F04` (`17,1 g` medido en PETG al 10 %, `0` soportes):** brida `6,0 mm` enrasada + collar exterior `5 mm`, **4 alojamientos anti-arrancamiento para insertos M3**, bolsa ciega para `FP07` y **orejeta rosca M2 integrada para la rejilla `FP11`** (sustituye `FP12`) |

*(Nota: `FP03` se eliminó en v3 al integrarse el enrase de la tapa en `F01`; las antiguas `FP04`, `FP08`, `FP09` y `FP12` se sustituyeron e integraron en los anillos `FP20` y `FP21`.)*

---

## 4. Alas, Elevones y Winglets — Estructura en LW-PLA (`STL_DEFINITIVO_v3/02. ALAS, ELEVONES Y WINGLETS/02A. Estructura Alas y Superficies (LW-PLA costillado)/`)

| ID | Archivo STL | Cant. | Medidas en cama (mm) | Peso est. par (g) | Notas de impresión |
|---|---|---:|---|---:|---|
| **A01** | `A01. Ala tramo raiz izq y der (2x LW-PLA costillado) - IZQ / DER.stl` | 2 | `339,5 × 31,1 × 243,7` | ~140 | **Girar en diagonal (~45°)** en cama de 250×250 mm (`243,7 mm` alto). `Bottom = 0`. **Costillado geodésico `±45°` paso `20 mm`** envolviendo de forma continua el tubo `Ø8` y el conducto ovalado del servo (`0` cortes al aire); cono del perno `C02` unido a la costilla diagonal; borde de fuga `1,15 mm` |
| **A02** | `A02. Ala tramo punta izq y der (2x LW-PLA costillado) - IZQ / DER.stl` | 2 | `251,8 × 24,4 × 255,3` | ~72 | Girar ligeramente en diagonal (`255,3 mm` alto; entra en camas de 256–260 mm). `Bottom = 0`, Brim 8 mm. **Costillado `±45°` paso `20 mm` desde Capa 1 hasta el borde superior del macho hueco (`3,60 mm`)** para `A06` |
| **A04** | `A04. Elevon mitad A interior izq y der (2x LW-PLA costillado) - IZQ / DER.stl` | 2 | `83,0 × 7,0 × 119,2` | ~6,1 | **Imprimir con `Bottom shell layers = 0`** + Brim 8 mm (base abierta hembra `6,6 mm` para el macho de `A05`). Costillado denso `±45°` paso `20 mm`, taladros `C02` `Ø2,55 mm`, rebaje a 45° para `AP04` y TE `1,15 mm` |
| **A05** | `A05. Elevon mitad B exterior izq y der (2x LW-PLA costillado) - IZQ / DER.stl` | 2 | `77,5 × 6,0 × 131,4` | ~5,6 | Apoya plano en la punta exterior (`Bottom = 2` en `Concentric` + Brim 8 mm). **Macho hueco cerrado de `5,8 mm`** arriba con costilla interna, costillado denso paso `20 mm`, taladros `C02` `Ø2,55 mm` y TE `1,15 mm` |
| **A06** | `A06. Winglet mitad raiz izq y der (2x LW-PLA costillado) - IZQ / DER.stl` | 2 | `151,1 × 27,6 × 37,0` | ~10 | **Imprimir con `Bottom shell layers = 0`** + Brim 6 mm (base abierta hembra `3,85 mm` para `A02`). **15 costillas** (`13` en celosía zigzag en contrafase soldadas a `0,60 mm`, unión central `0,58 mm`, convergencia en V a 40° y soldadura directa a cara de pegado a 45° + 2 traseras desde Capa 1), corte superior plano a 45° **sin pines de carbono** |
| **A07** | `A07. Winglet mitad punta izq y der (2x LW-PLA costillado) - IZQ / DER.stl` | 2 | `135,5 × 42,4 × 68,1` | ~15 | Base 100 % plana sobre el corte a 45° (`Bottom = 0` o `2–3` en `Concentric`), **11 costillas zigzag completas desde Capa 1 hasta la punta** (nodos soldados a `0,60 mm`, `LIG = 0,75 mm` en cara lisa), **sin pines de carbono**. Usar Brim 6 mm |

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
2. **Bloque 2 — Auxiliares Fuselaje (PETG / PLA / TPU)**: `FP01` (PETG), `FP18` (TPU), y el resto de `FP02, FP05..FP07, FP10..FP17, FP19..FP21` (PLA, puedes agrupar varias piezas pequeñas en una sola cama).
3. **Bloque 3 — Alas LW-PLA**: `A01` (IZQ/DER), `A02` (IZQ/DER), `A04` (IZQ/DER, **`Bottom = 0`**), `A05` (IZQ/DER), `A06` (IZQ/DER, **`Bottom = 0`**), `A07` (IZQ/DER).
4. **Bloque 4 — Auxiliares Alas (PLA)**: `AP01`, `AP02`, `AP04`, `AP05`, `AP06`, `AP07` (IZQ/DER).

> **Proyecto preconfigurado**: tienes también [Blue Bullet slicer project.3mf](../Blue%20Bullet%20slicer%20project.3mf) en la raíz del proyecto para abrirlo directamente en Anycubic Slicer Next.
