🌐 **Idioma / Language:** **Español** | [English](en/WEIGHTS.md)

# Blue Bullet v3 — Tabla de Pesos

Última actualización: **28/12/2026** (Versión definitiva v3 reforzada, con pesos reales medidos en báscula del avión completo terminado: **`917 g` sin batería / `1.100 g` AUW con LiPo 4S 1500 mAh**).

> **Cómo interpretar los pesos estimados:**
> - **LW-PLA (modo espiral `0,45 mm`, flujo `55 %`)**: peso real físico en báscula para eSUN ePLA-LW (`1,60 g/m` de trayectoria a flujo nominal, equivalente a `55 %` de filamento sin espumar a `1,21 g/cm³`).
> - **PLA / PETG / TPU**: calculado en OrcaSlicer sobre los STLs definitivos (`1,24 g/cm³` PLA, `1,23 g/cm³` PETG).
> - Conforme imprimas y peses en báscula cada pieza, sustituye el valor estimado por el medido.

---

## 1. Fuselaje — Estructura LW-PLA (`01A`)

| ID | Pieza | Cant. | Longitud fil. (100 %) | Peso est. real (g) | Dato |
|---|---|---:|---:|---:|---|
| **F01** | Fuselaje Anillo 1 – Cola (costillado cruzado `8+8`, pozos M2 y pasacables GPS) | 1 | 26,92 m | **45,2** | **Medido** |
| **F02** | Fuselaje Anillo 2 – Centro | 1 | 22,04 m | **36,8** | **Medido** |
| **F03** | Fuselaje Anillo 3 – Delantero (cuello macho Capa 1, celosía completa) | 1 | 36,09 m | **61,6** | **Medido** |
| **F04** | Morro desmontable (monocasco 360° Capa 1, cuello macho, 0 huecos) | 1 | 12,52 m | **21,3** | **Medido** |
| **F05** | Tapa bahía superior | 1 | 11,39 m | 18,2 | OrcaSlicer |
| | **Subtotal Fuselaje LW-PLA** | **5** | | **~183 g** | |

---

## 2. Fuselaje — Piezas Auxiliares (`01B`: PETG, PLA y TPU)

| ID | Pieza | Mat. | Cant. | Vol. total (cm³) | Peso (g) | Dato |
|---|---|---|---:|---:|---:|---|
| **FP01** | Bancada motor aligerada | PETG | 1 | 9,39 | 11,4 | Estimado |
| **FP02** | Placas raíz fuselaje (IZQ + DER) | PLA | 2 | 24,67 | 22,0 | Estimado |
| **FP05** | Lengüeta trasera tapa | PLA | 1 | 2,79 | 2,8 | Estimado |
| **FP06** | Caja guía pestillo tapa | PLA | 1 | 4,92 | 4,5 | Estimado |
| **FP07** | Pestillo deslizante muelle Ø4,5 | PLA | 1 | 1,83 | 2,0 | Estimado |
| **FP10** | Trineo FPV DJI O4 Pro unificado | PLA | 1 | 10,66 | 12,5 | Estimado |
| **FP11** | Rejilla antenas DJI | PLA | 1 | 1,73 | 1,8 | Estimado |
| **FP13** | Tapa frontal aerodinámica cámara | PLA | 1 | 2,18 | 2,3 | Estimado |
| **FP14** | Vainas antenas DJI 45° (IZQ + DER) | PLA | 2 | 0,48 | 0,6 | Estimado |
| **FP15** | Pestaña delantera rejilla | PLA | 1 | 0,18 | 0,2 | Estimado |
| **FP16** | Bandeja Matek F405-Wing V2 (tope `FP20` + clips + 2 lengüetas/tope `FP17`) | PLA | 1 | 8,25 | 9,2 | Estimado |
| **FP17** | Bandeja batería (`121 mm`, 4 cajeados para clips `FP22`, sin CA) | PLA | 1 | 18,37 | 14,8 | Estimado |
| **FP18** | Soporte GPS GEP-M10-DQ (M2) | TPU | 1 | 1,60 | 2,0 | Estimado |
| **FP19** | Camisa machihembrada `F01–F02` | PLA | 1 | 4,11 | 4,7 | Estimado |
| **FP20** | Anillo unión morro `F03` (collar exterior + 4× M3 + ranura `FP07`) | **PETG** | 1 | 9,30 | **9,9** | **Medido** |
| **FP21** | Anillo unión morro `F04` (brida `6 mm` + collar + 4× M3 + orejeta M2 `FP11` integrada) | **PETG** | 1 | 20,52 | **17,1** | **Medido** *(10 %, 3 par.)* |
| **FP22** | Clips sujeción bandeja batería (encaje a presión raíl superior + cajeado `FP17`) | **PETG** | 4 | 3,50 | 4,4 | Estimado *(1,1 g c/u)* |
| **FP23** | Clips sujeción exterior antenas ELRS (`Ø 2,2 mm`, clic elástico) | **PETG** | 4 | 0,53 | 0,7 | Estimado *(0,17 g c/u)* |
| | **Subtotal Auxiliares Fuselaje** | | **26** | **123,32** | **~121 g** | |

*(Las antiguas `FP04`, `FP08`, `FP09` y `FP12` fueron sustituidas e integradas en los anillos `FP20` y `FP21`.)*

---

## 3. Alas, Elevones y Winglets — Estructura LW-PLA (`02A`)

| ID | Pieza | Cant. | Fil. c/u (100 %) | Peso est. par (g) | Dato |
|---|---|---:|---:|---:|---|
| **A01** | Ala tramo raíz (IZQ + DER, costillado `±45°` paso `20 mm`) | 2 | 43,60 m | **147,2** *(73,6 c/u)* | **Medido** |
| **A02** | Ala tramo punta (IZQ + DER, costillado `±45°` paso `20 mm` hasta punta) | 2 | 22,49 m | **75,0** *(37,5 c/u)* | **Medido** |
| **A04** | Elevón mitad A interior (IZQ + DER) | 2 | 1,91 m | 6,1 | OrcaSlicer |
| **A05** | Elevón mitad B exterior (IZQ + DER) | 2 | 1,75 m | 5,6 | OrcaSlicer |
| **A06** | Winglet mitad raíz (IZQ + DER, 15 costillas zigzag, sin pines carbono) | 2 | 3,13 m | **11,0** *(5,5 c/u)* | **Medido** |
| **A07** | Winglet mitad punta (IZQ + DER, 11 costillas zigzag, sin pines carbono) | 2 | 4,60 m | **16,0** *(8,0 c/u)* | **Medido** |
| | **Subtotal Alas LW-PLA** | **12** | | **~261 g** | |

---

## 4. Alas — Piezas Auxiliares en PLA (`02B`)

| ID | Pieza | Cant. | Vol. total (cm³) | Peso est. par (g) |
|---|---|---:|---:|---:|
| **AP01** | Placas raíz ala (IZQ + DER) | 2 | 26,35 | 24,0 |
| **AP02** | Clips centrales elevón (IZQ + DER) | 2 | 0,18 | 0,3 |
| **AP04** | Patillas elevón reforzadas (IZQ + DER) | 2 | 1,52 | 1,9 |
| **AP05** | Tapas servo ala macizas (IZQ + DER) | 2 | 9,20 | 11,4 |
| **AP06** | Cuñas refuerzo bisagra `A01` (IZQ + DER) | 2 | 1,47 | 1,5 |
| **AP07** | Cuñas refuerzo bisagra `A06` (IZQ + DER) | 2 | 0,47 | 0,6 |
| | **Subtotal Auxiliares Alas** | **12** | **39,19** | **~40 g** |

---

## 5. Electrónica, Carbono y Montaje

| Grupo / Elemento | Peso (g) | Origen |
|---|---:|---|
| **Batería LiPo 4S 1500 mAh** (`77 × 40,5 × 34,5 mm`) | 183,0 | Medido |
| **Variador (ESC) BLHeli 50 A** | 40,0 | Medido |
| **Motor Axisflying 2207.5 1860 KV + hélice 6×4 + tuerca** | 46,0 | Ficha / est. |
| **2× Servos MG90S** | 24,0 | Ficha |
| **Matek F405-Wing V2** | 25,0 | Ficha |
| **GPS GEP-M10-DQ** (sin soporte TPU) | 8,0 | Ficha |
| **Receptor ELRS GemX C3 + 2 antenas T doble banda** | 11,7 | Ficha |
| **Unidad DJI O4 Air Unit Pro + cámara + 2 antenas** | 36,2 | Ficha |
| **Cableado interno** | 25,0 | Estimado |
| **Carbono (`C01` Ø8 + `C02` 6× Ø2,3×15)** | 34,0 | Estimado |
| **Tornillería M2/M3, 6× insertos M3, muelle, varillas, velcros y CA** | 28,5 | Estimado |
| **Subtotal Electrónica + Montaje** | **~461 g** | |

---

## 6. Resumen Total (AUW Real Medido)

| Bloque | Peso (g) | Dato |
|---|---:|---|
| Estructura impresa LW-PLA (`01A` + `02A`) | ~444 | Mayoría medido |
| Piezas auxiliares impresas PLA / PETG / TPU (`01B` + `02B`, incl. `FP22` y `FP23`) | ~161 | Parcial medido |
| Electrónica, propulsión, carbono, tornillería, CA y pintura (sin batería) | ~312 | Diferencia real |
| **Avión completo terminado sin batería** | **917 g** | **Medido en báscula** |
| Batería LiPo 4S 1500 mAh | **183 g** | **Medido en báscula** |
| **Peso total listo para volar (AUW)** | **1.100 g** | **Medido real** |

- **Incremento total de los refuerzos estructurales** (`F01`, `F03`, `F04`, `FP20/FP21`, `A01`, `A02`, `A06`, `A07`): **`~+105 g`** respecto a la v3 inicial.
- **Carga alar real** (sobre `22 dm²`): **`50,0 g/dm²`** (`16,4 oz/ft²`), en el punto dulce para un ala volante FPV rápida con propulsión 4S 2207.5 (empuje/peso `~1,1:1`).
- **Velocidades orientativas**: pérdida `~38–42 km/h`, crucero `~70–85 km/h`.
