🌐 **Idioma / Language:** **Español** | [English](en/WING_RECIPE.md)

# Receta del ala v3 (Versión Definitiva Reforzada — 17/12/2026)

Esta es la documentación paramétrica del ala de **Blue Bullet v3** (`receta/receta_ala.py` + scripts de refuerzo v3).

> **Actualizaciones definitivas cerradas en v3 reforzada (17/12/2026):**
> - **Costillado geodésico `±45°` paso `20 mm` en `A01` y `A02` (`reforzar_alas_20mm_v3.py`, `envolver_conducto_a01_v3.py`, `corregir_base_a02_v3.py`, `extender_costillas_punta_a02_v3.py`)**: densidad de costillas duplicada (`40 → 20 mm`) en ambas semialas; en **`A01`** ambas familias envuelven continuamente tanto el tubo `Ø8` como el conducto ovalado `10 × 5 mm` del cable de servo (`0` cortes al aire, malla de alta resolución `0,005 mm`); en **`A02`** las costillas arrancan desde **Capa 1** y llegan hasta el borde superior del macho hueco de `3,60 mm` (`L1277`).
> - **Borde de fuga reforzado (`1,15 mm`)**: engrosado suavemente mediante Loft en `A01`, `A04`, `A05` y `A06` para eliminar cualquier pérdida de cuerda al laminar en modo espiral (`real_loss = 0,00 mm` en *Arachne* y *Classic*).
> - **Refuerzo de bisagras en `A01` y `A06` (`reforzar_cono_a01.py`, `AP06` y `AP07`)**: en `A01`, la costilla diagonal `A` (`x + z = 16,50 mm`) se prolonga hasta `X = −307,09 mm` empalmándose directamente al vértice del cono del perno `C02` (alma piel a piel hasta `X = −315,40 mm`, voladizo del cono reducido de `0,44 → 0,22 mm/capa`). Se añaden dos cuñas auxiliares de PLA a ras que abrazan la vaina de `C02` por detrás: **`AP06`** (`10 mm`, en `A01`) y **`AP07`** (`8 mm`, en `A06`).
> - **Elevones reforzados (`A04` + `A05`, `reconstruir_elevones_v3.py`) y patillas (`AP04`)**: sustituida la antigua pestaña de `0,80 mm` por una **unión machihembrada hueca de `5,80 mm`** (macho aerodinámico cerrado en `A05` con `inset = 0,68 mm` y costilla interna longitudinal + hembra abierta de `6,60 mm` en la base de `A04`, imprimir `A04` con **`Bottom = 0`**); **4 taladros `C02` ampliados a `Ø2,55 mm`** con conos `≤ 42°` y raja frontal única `0,14 mm` (nariz 360° cerrada); **costillado denso `±45°` paso `20 mm`** (`LIG = 0,70 mm`, `11` costillas en `A04` y `11+1` en `A05`); mantiene íntegros el borde de fuga `1,15 mm`, el rebaje a 45° para **`AP04`** en `A04` (`X = ±360,30 mm`, 1 agujero `Ø1,60 mm`, varilla horizontal `46,4 mm`) y el bolsillo del clip `AP02` en `A05`.
> - **Tapas de servo (`AP05`)**: reclasificadas en **PLA** dentro de `02B. Piezas Auxiliares Alas (PLA)`.
> - **Winglets reforzados sin pines de carbono (`A06` + `A07`, `reforzar_winglets_a06_a07_v3.py`)**: eliminadas las antiguas pletinas `AP03` y los 4 pines de carbono de alineación (`A06–A07` se pega directo a tope en plano a 45°); unión `A02` ↔ `A06` **100 % machihembrada** (macho hueco `3,60 mm` en `A02`, hembra abierta `3,85 mm` en `A06` con `Bottom = 0`); **`A06`** cuenta con **`15` costillas** (`13` en celosía zigzag en contrafase con convergencia simétrica en V a `~40°`, relevo continuo sin hueco arriba y escudo de nariz `1,05 mm` + 2 traseras desde Capa 1); **`A07`** cuenta con **`11` costillas zigzag completas desde Capa 1 hasta la punta** (`LIG = 0,82 mm`).
> - **Eliminación de la varilla antigiro Ø6**: la alineación de las alas desmontables se realiza mediante el larguero `C01` Ø8 + placas raíz `FP02`/`AP01` y 2 tornillos M3 por ala (`Z = 440` y `600`).

---

## 1. Cómo se trabaja

1. Cada elemento tiene su regla escrita aquí. Antes de programarla te enseño un dibujo y espero tu visto bueno.
2. Un elemento nuevo se prueba primero en una **probeta de 40 mm** cortada del ala con la misma receta. Si la apruebas, entra en el ala.
3. Cada construcción pasa dos controles:
   - **El validador geométrico** (`validador_espiral.py`): un solo lazo por capa y nada a más de 0,44 mm de la capa de abajo.
   - **El laminador de verdad**, Anycubic Slicer Next con el perfil «0.20mm eSun - PLA-LW - Modo Spiral - 55%». Intentaré lanzarlo desde la línea de comandos; si no se puede, te paso una captura de cada tramo antes de dártelo.
4. Un cambio cada vez. No se pasa al siguiente hasta que das por bueno el anterior.
5. Los STL nuevos llevan versión y se apuntan en `CAMBIOS.md`.

---

## 2. Parámetros

### Ala de partida
| Parámetro | Valor |
|---|---|
| Sólido maestro | «Ala v3 izq MH60 12% (superficie exterior)» de «Ala v3 maestra:1» (no se toca) |
| Raíz / punta | x = −69,25 / x = −561,6 mm |
| Borde de ataque (recto) | z = 621,6 + 0,5759 · (x + 69,25) |
| Ejes | x envergadura (negativo hacia la punta), y arriba, z hacia delante |

### Impresión (perfil de espiral actual)
| Parámetro | Valor |
|---|---|
| Altura de capa / ancho de línea | 0,20 / 0,48 mm, 1 pared, Arachne |
| Cierre de huecos del laminador | 0 (las rajas de 0,08 se respetan) |
| Capas inferiores macizas | **0** (antes 4, que cerraban la base del macho) |
| Compensación de pata de elefante | **0** (con 0,1 la primera capa perdía 15 mm de un extremo del macho) |
| Orientación | de pie, raíz en la cama, en diagonal |
| Raja de unión a la piel | 0,08 mm (cuñas de tornillo 0,05) |
| Ligamento al extradós | 0,70 mm |
| Pendiente máxima | 45° respecto a la vertical de impresión |

### Tramos y unión
| Parámetro | Valor |
|---|---|
| Corte | x = −315,4 (dos tramos de 246,2 mm) |
| Macho | en el tramo punta, 5,5 mm de largo, 0,60 mm hacia dentro |
| Entrada del macho | chaflán 0,8 × 45° |
| Escalón del macho a la piel | a 45° |
| Hembra | los 5,5 mm finales del tramo raíz, solo piel |

### Tubo, varilla y cable
| Elemento | Valor |
|---|---|
| Tubo de carbono | Ø8,35 en y 217,89, z 425, de la raíz a x −369,6, fin en cono a 45°, raja al intradós |
| Tubo antitorsión (Feli, 08/11; sustituye a la varilla de Ø4 en z 505) | Carbono 6×4 × 125 mm: agujero Ø6,30 en y 219,5, z 575 (≈18 % de la cuerda de la raíz), 55 mm dentro del ala y 70 en el fuselaje; fin en cono a 45°, una pared y alma (R3) |
| Conducto del cable | óvalo 10 × 5, recto desde el hueco del servo hasta la raíz por detrás del tubo (llega a la raíz en z ≈ 407), raja al intradós |

### Hueco del servo (MG90S)
| Parámetro | Valor |
|---|---|
| Centro | x −344,85, z 356,3 |
| Abertura | 38,25 × 43,5 mm, acabada hacia la punta en V a 45° |
| Piel que queda encima | 0,85 mm |
| Rebaje de la tapa | 0,8 mm siguiendo la piel, 65,75 × 61 mm, esquinas R6, borde a 45° |
| Tornillos | 4, agujero en rombo para Ø1,45, 5 mm de hondo, cuña de 0,05 a 45° |
| Hacia la raíz | embudo de 36 mm que baja hasta el conducto |

### Costillas
| Parámetro | Valor |
|---|---|
| Familias | dos, a +45° y −45°, cada 40 mm |
| Alto | del intradós (abiertas por abajo) hasta 0,70 mm del extradós |
| Delante | paran 2 mm antes del borde de ataque |

### Elevón
| Parámetro | Valor |
|---|---|
| Piezas | mitades A y B v4 y clip central v8, ya hechos (no se tocan) |
| Línea de bisagra | borde delantero del elevón: z = 323,2 + 0,381 · (x + 316,2) |

---

## 3. Reglas por elemento

**R1. Costillas.** Van de la piel de abajo hasta 0,70 mm del extradós **en toda el ala**, sin rebajarlas en rampa. Solo se cortan donde hay un hueco de verdad: servo, conducto y bisagra.
- **Decidido (Feli, 06/11, tras la probeta 2):** donde una costilla entra o sale de uno de esos huecos (servo, conducto, bisagra, borde de ataque) lleva **cuña donde empieza** (nace en el intradós y sube a 45° dentro de su plano) y **acaba plana** donde termina (Feli: así la cuña trabaja mejor contra el extradós). Si dentro de la cuña se cruza con una costilla de la otra familia que ya está entera, **nace recta apoyada en ella** desde ese cruce. Alrededor de los tubos, arco (R3).

**R2. Unión.** Las costillas cruzan el macho y se quedan a **0,7 mm** de su piel estrechada (con 0,35 el laminador cortaba el contorno y no imprimía los extremos del macho, probeta 1). La hembra es solo piel.
- **Decidido (Feli, 05/11):** el perfil de las alas pasa a **0 capas inferiores**. La base del macho y la raíz quedan abiertas.

**R3. Tubo, varilla y conducto.** (Feli, 06/11, como Eclipson) El tubo y la varilla llevan **una sola pared** y un **alma**: raja de 0,08 del tubo al intradós y del tubo hacia arriba hasta 0,7 mm del extradós, a lo largo del tubo y de su cono a 45°. **Las costillas cruzan el tubo sin tocarlo:** a 0,7 mm de su pared las une un arco concéntrico por el lado corto, así lo que se imprime junto al tubo se apoya en él. El conducto, por ahora, con raja al intradós y las costillas a 1,5 mm.
- **Decidido (Feli, 06/11, tras los tramos v1):** **todo hueco de varilla o cable lleva alma**, quedando sujeto a las dos pieles: el conducto del cable del servo y el agujero del perno de la raíz (también su cono) llevan, además de la raja al intradós, la raja hacia arriba hasta 0,7 mm del extradós. En el perno, la de arriba nace en el vértice del cono y sube a 45°.

**Probeta 1 (unión) aprobada por Feli el 06/11.** Así quedó resuelta, y así se hace siempre:
- Tubo y varilla: una sola pared y alma (raja al intradós y raja hacia arriba hasta 0,7 mm del extradós, a lo largo del tubo y de su cono).
- Costillas que cruzan un tubo: se quitan dentro de r + 0,7 y las une un arco concéntrico de 0,08 por el lado corto (el lado del plano de la costilla sin el eje del tubo en esa capa), partido en dos tramos donde la costilla pasa por el eje; en ±0,35 mm alrededor de ese punto la costilla sigue recta por el alma.
- Dentro del macho, las costillas a 0,7 mm de su piel.
- Cada hueco interior, unido a la piel por un solo camino (si no, queda un trozo suelto entre dos rajas).
- Perfil del laminador para las alas: 0 capas inferiores y 0 de compensación de pata de elefante.
- Control: validador geométrico + laminado con el perfil y revisión del G-code (viajes, retracciones y saltos del contorno entre capas).

**R4. Hueco del servo.** Como en la tabla. Las costillas paran a 2,5 mm del hueco (guía).

**Probeta 2 (servo) aprobada por Feli el 06/11:** caja del servo sin bordes raros, abertura de esquinas vivas que acaba en V a 45° para imprimirse bien; costillas con cuña donde empiezan junto a una zona, final plano y arranque recto apoyado en otra costilla cuando se cruzan dentro de la cuña.

**R5. Elevón y bisagra.** El corte del ala sale de **las piezas del elevón y el clip más una holgura**, no de copiar un tramo viejo.
- **Decidido (Feli, 05/11):** holgura de **0,3 mm** entre el elevón (y el clip) y el ala.
- **Decidido (Feli, 05/11):** bisagra con **pernos Ø3 en los extremos y clip central v8**. Los pernos van a lo largo de la línea de bisagra. Como el perno va casi en la dirección de impresión (20° de inclinación), su agujero puede ser redondo.
- **Decidido (Feli, 05/11, cambio sobre el dibujo):** el **muñón del perno de la raíz va en el tramo raíz**, en sus últimos 5,5 mm, detrás de la bisagra: agujero Ø3,2 a lo largo del perno, empezando en cono a 45° y con raja al intradós. El tramo punta no lleva muñón: su hueco del elevón baja limpio hasta la cama. (Con el muñón en el tramo punta, la cara de la bisagra aparecía en el aire encima del muñón.)
- **Decidido (Feli, 05/11):** **sin muñón en la punta**. El perno de la punta (x −551 a −567,5) pasa por el hueco del elevón en los últimos 5 mm del ala y se sujeta solo en el winglet.
- Dibujos de R1, R2 y R5 aprobados por Feli el 05/11.
- **Probeta 3 (06/11):** las costillas paran a 2,5 mm de lo más adelantado del hueco del elevón (sus labios entran 3,5 mm por delante de la bisagra), no a 2,5 mm de la bisagra. Con el margen contado desde la bisagra, una costilla corría paralela a 0,4 mm del labio y el laminador se saltaba la lengüeta del ala que entra en el elevón (capa 130).

**R7. Elevón** (`receta/receta_elevon.py`, aprobado por Feli el 06-07/11). Parte de las mitades A y B v5 (alargadas hasta el borde de fuga del ala maciza).
- De pie y en espiral, las dos subiendo hacia +x: A de pie sobre la cara plana de la unión, B desde la punta.
- Costillas en los mismos planos que el ala (la retícula sigue continua), con las reglas de R1. Paran a 2,5 mm de la nariz (rebajada bajo los labios del ala), de los agujeros y de la unión.
- **Unión A-B como Eclipson:** a tope, con 0,2 mm entre caras, junto al clip. A tiene la cara plana y entera y un rebaje en el intradós de 12 × 10 × 1 mm, hacia la nariz (donde es grueso), con el fondo a 45°. B tiene una pletina de 0,8 mm con la misma forma, enrasada y con 0,15 mm de holgura, y el hueco del clip, con el fondo paralelo a la bisagra a 0,3 mm del clip.
- **Perno central de 2,5 mm** en el eje de la bisagra: 10 mm a presión en cada mitad (agujero de 2,3), y el clip v9 gira sobre él (agujero de 2,7). Con 3 mm el anillo de la nariz quedaba en 0,6 mm.
- **Perno de la punta (3 mm) a presión en B** (agujero de 2,8), gira en el winglet. Perno de la raíz, en A.
- **Agujeros de los pernos:** acaban en cono a 45° y llevan raja a la piel y raja cerrada a 0,7 mm de la piel, sin raja hacia delante en el central. Si el vértice del cono se imprime antes que el resto del agujero, la raja abierta nace en la piel 6 mm antes y sube a 45° hasta el vértice, y la cerrada sale del vértice a 45° (Feli, 07/11).
- Clip v9 aparte, en PLA normal.

**R8. Winglet izquierdo v2: unión al ala** (aprobada por Feli el 07/11; dibujo `renders/wl_union_reglas.svg`). Hecho: `receta_ala.pernos_winglet` (tramo punta) y `receta/winglet_union.py` (winglet). **Cambio aprobado (Feli, 07/11): perno de la punta de 2,5** (agujero de 2,3 a presión en el elevón B v7, 2,7 en el winglet): con 3,2 la pared de arriba en el winglet quedaba en 0,5 mm; con 2,7 queda en 0,74. Forma aprobada: `receta/winglet_forma.py` (curva de 75°, cant de 15° hacia fuera).
- **Pegado a tope** en x = −561,6: la cara de la raíz del winglet contra la punta del tramo punta.
- **La raíz del winglet se imprime sobre la cama con 3 capas macizas** (0,6 mm): queda cerrada junto al elevón y da cara para el pegamento. El tramo punta sigue con 0 capas: su punta queda abierta, solo piel y costillas.
- **2 pernos de alineación Ø3 × 16** (la misma varilla que los de la bisagra), agujero de 3,2, a lo largo de x, 8,3 mm en cada pieza: perno 1 en z 300 (grueso 17), perno 2 en z 252 (grueso 10,5), los dos lejos de las costillas.
  - En el winglet empiezan en la cama y acaban en cono a 45°.
  - En el tramo punta acaban en cono hacia dentro; como el vértice se imprime primero, sus rajas nacen en cuña (R7).
  - Los dos con alma (R3): raja al intradós y raja cerrada hasta 0,7 mm del extradós. Las costillas que pasen a menos de 0,7 los rodean con arco.
- **Lado del elevón:** detrás de la bisagra la cara del winglet sigue plana. La punta del elevón B acaba en x −561,0, así que quedan 0,6 mm de holgura (en el plan dije 0,3; con 0,6 no hay que añadir nada).
- **Agujero del perno de la punta:** Ø3,2 (gira), a lo largo del eje de la bisagra (20,7° respecto a x), desde la cama hasta 1 mm más allá del perno. Termina en cono a 45° **respecto a la dirección de impresión** (x), no a su eje, para que ningún lado pase de 45°. Con alma como los otros. Paredes de 1,1 mm (grueso 5,4 en el perno).

**R9. Winglet: dos mitades** (Feli, 07/11; `receta/winglet_corte.py`). Corte por la sección del loft a 45° de la curva. Mitad raíz de pie sobre la raíz (3 capas macizas, abierta arriba en el corte); mitad punta sobre la cara del corte (3 capas macizas). Laminar con `$env:PROCESO='proceso_espiral_base3.json'`. Pegadas a tope con 2 pernos Ø3 × 16 perpendiculares al corte (8,3 mm en cada una, agujero 3,2): uno en lo más grueso (z 280, 15,4 mm) y otro hacia el borde de fuga (z 234, 9,5 mm).
- Mitad punta: agujero vertical desde la cama, cono a 45° arriba, raja al intradós y raja cerrada a 0,85 del extradós (con 0,7 medidos con pocas direcciones el ligamento real quedaba en 0,5 y el laminador partía la sección).
- Mitad raíz: el agujero baja a 45° desde el corte y acaba en cono vertical metido en su sección. **Una sola raja, abierta hacia el extradós** (hasta la piel o la cara del corte): con la del intradós, en las capas en que el agujero se separa de la cara del corte la sección quedaba partida (el laminador se dejaba media capa). Por debajo del vértice nace en la piel y crece a 45°.
- Pendiente: cierre de la punta del winglet (la cara plana de arriba queda abierta en espiral) y costillas.

**R10. Winglet: costillas** (aprobada por Feli el 07/11; `receta/winglet_costillas.py`). Lecciones al construirlas: la zona de los bordes se saca moviendo en z una copia engordada solo en y (si no, coge una capa a lo largo de las pieles); la región de las costillas sale por debajo del intradós (si no, la raja acaba justo en la piel y queda cerrada); en la mitad raíz paran a 0,85 de la cara del corte. **Corregido (Feli, 07/11):** la placa de cada costilla ocupa todo el alto de la pieza (antes 40 mm fijos alrededor de y 218: en la mitad punta las costillas de arriba se cortaban y no llegaban al extradós), y las costillas que nacen en la cama no llevan cuña ni se separan de ella (en la mitad raíz empiezan justo encima de las capas macizas). Giro del elevón: libre hasta ±40°; a ±50° la nariz de B roza 0,3 mm junto al perno (el rebaje en el winglet partía la sección, no se aplica). Punta del winglet: plano horizontal a y 298,4 y arco R9 en el extradós (`winglet_forma.py`); el arco no se acerca a menos de 1 mm del intradós (Feli, 07/11: hacia el borde de fuga se comía el perfil fino y los últimos ~9 mm del borde de fuga no se imprimían). **Borde de fuga del winglet engrosado como cuña** (Feli, 07-08/11): cada piel se separa 0,45 mm (en el perfil de la raíz) de la línea media en el borde, menguando en coseno hasta 0 a 16 mm, entrando de 25° a 45° de la curva; el lado de cada punto se toma por su orden en el lazo. Queda ~1,0–1,3 mm en toda la mitad punta. Con el borde fino (0,4–0,6) el laminador se dejaba los últimos 1,9 mm; con un grueso mínimo constante salía un bulbo en el borde. Comprobado con `laminar/gcode_vs_modelo.py` en las capas 5 a 305.
- Mitad raíz: los mismos planos que el ala (la retícula sigue igual desde la punta del ala, y casa con sus costillas en la unión).
- Mitad punta: la misma retícula girada 45° con el corte, porque se imprime sobre el corte: así cada costilla cruza las capas a 45° como en el ala.
- Del intradós hasta 0,85 mm del extradós (en perpendicular), con las reglas de R1: cuña donde empiezan junto a una zona sin costillas y final plano.
- Paran a 2 mm del borde de ataque y donde el perfil baja de 3 mm de grueso hacia el borde de fuga.
- Pernos de alineación de la raíz (a lo largo de x): arco como los tubos (R3). Perno de la punta y pernos del corte (inclinados): las costillas paran a 2,5 mm.

**Ligamento al extradós:** los 0,7 mm se miden **en perpendicular a la piel**, no en vertical. Donde la piel cae (nariz del borde de ataque) 0,7 en vertical se quedan en 0,5.

**Control del laminado:** además del salto de contorno, se dibujan capas del G-code (`laminar/dibujar_capas.ps1`) para ver lo que el laminador se salta.

**R6. Cada tramo** se valida por separado con los dos controles antes de exportar.

---

## 4. Pendiente fuera del ala

- Agujero del tubo antitorsión en el fuselaje: Ø6,30 en y 219,5, z 575, 70 mm hacia dentro desde cada raíz (el derecho queda justo libre del variador).
- Tapa del servo para el rebaje nuevo (65,75 × 61 con la V).
