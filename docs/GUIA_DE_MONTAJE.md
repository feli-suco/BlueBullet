🌐 **Idioma / Language:** **Español** | [English](en/ASSEMBLY_GUIDE.md)

# Guía de Montaje — Blue Bullet v3

Manual paso a paso para construir el ala volante FPV **Blue Bullet v3** desde las piezas recién impresas hasta la comprobación previa al primer vuelo.

![Blue Bullet v3 completo](imagenes/00_avion_completo_iso.png)

---

## 1. Visión general y lista de materiales (BOM)

**Blue Bullet v3** es un ala volante *pusher* de **1.205 mm** de envergadura con **alas y morro desmontables**, impresa en **LW-PLA en modo espiral continuo (0 % relleno, sin modificadores)** y reforzada con piezas auxiliares en **PLA, PETG y TPU**.

![Planta superior completa](imagenes/01_planta_completa.png)

### 1.1 Fibra de carbono y varillaje
| Cant. | Elemento | Medida / Detalle | Uso |
|---:|---|---|---|
| 1 | Tubo de carbono principal (`C01`) | Ø8 mm ext. (Ø6 mm int.) × **~815 mm** (o 2 tramos de 406 mm unidos con varilla Ø6 × 125 mm + epoxi) | Larguero principal continuo a través de `F01`, `FP02`, `AP01`, `A01` y `A02` (`Z = 425 mm`) |
| 6 | Pernos de carbono (`C02`) | Ø2,3 mm × **15 mm** (3 por ala) | Ejes de giro de los elevones (`A04` y `A05`) |
| 2 | Varillas de mando metálicas + clevis / Z-bend | Ø1,2–1,5 mm, longitud **~46,4 mm** entre ejes | Conexión servo `MG90S` → patilla `AP04` |

### 1.2 Tornillería, insertos y muelle
| Cant. | Elemento | Medida exacta | Uso |
|---:|---|---|---|
| 6 | Insertos térmicos de latón | **`M3 × Ø5 × L4 mm`** (Ø exterior 5,0 mm, largo 4,0 mm; agujeros calibrados a Ø4,30 mm) | 2 en bancada motor (`FP01`) + 4 en anillo de morro (`FP21`) |
| 4 | Tuercas M3 (mejor autoblocantes o estándar con fijatornillos) | M3 | 2 en cada placa raíz de ala (`AP01`) para atornillar las alas desmontables |
| 4 | Tornillos M3 × 8–10 mm *(recomendado `M3 × 8 mm`)* | Cabeza cilíndrica (Allen) | Fijación axial del morro desmontable desde la bahía (`FP20` → insertos M3 de `FP21`) |
| 4 | Tornillos M3 × 12–16 mm | Cabeza cilíndrica | Sujeción de las alas desmontables desde abajo (`FP02` → `AP01`) |
| 2 | Tornillos M3 × 8–10 mm | Cabeza avellanada | Fijación superior/inferior de la bancada motor (`F01` → `FP01`) |
| 4 | Tornillos M3 × 6 mm *(no más largos)* | Cabeza cilíndrica | Motor 2207.5 a la bancada `FP01` |
| 4 | Tornillos M2 × 8–10 mm | Cabeza cilíndrica/botón | Fijación de la Matek F405-Wing V2 desde abajo en la bandeja `FP16` |
| 4 | Tornillos M2 × 8–10 mm | Cabeza cilíndrica | Soporte GPS `FP18` (TPU) directo sobre los 4 pozos romboidales de `F01` |
| 8 | Tornillos M2 × 6–8 mm | Cabeza avellanada | 4 por cada tapa de servo (`AP05` → `A02`) |
| 4 | Tornillos M2 × 6 mm | Cabeza cilíndrica | Servos `MG90S` a los postes de `AP05` (2 por servo) |
| 5 | Tornillos M2 × 6 mm | Cabeza cilíndrica | 4 para unidad DJI en `FP10` + 1 para fijar rejilla `FP11` a la orejeta M2 integrada en `FP21` |
| 4 | Tornillos M2 cámara DJI | Incluidos con la cámara | Sujeción de la cámara DJI al trineo `FP10` (ranura de inclinación) |
| 1 | Muelle de compresión | **Ø4,5 mm ext. × 20 mm largo**, hilo `0,4 mm` *(vale de bolígrafo)* | Mecanismo del pestillo de la tapa (`FP06` + `FP07`) |
| 2 | Cintas de velcro para batería | Ancho **20 mm** | Sujeción de la LiPo 4S en la bandeja `FP17` |

### 1.3 Electrónica recomendada
- **Controladora de vuelo**: Matek F405-Wing V2
- **Sistema FPV**: DJI O4 Air Unit Pro + cámara + 2 antenas
- **Receptor RC**: GEPRC ELRS GemX C3 (915 MHz + 2.4 GHz)
- **GPS**: GEPRC GEP-M10-DQ
- **Motor y hélice**: Axisflying Bando 2207.5 1860 KV + hélice 6×4 (montaje *pusher*)
- **Variador (ESC)**: BLHeli 50 A (máx. 12 mm de grosor, montado de pie junto a la batería)
- **Servos**: 2× MG90S (piñonería metálica)
- **Batería**: LiPo 4S 1500 mAh (`77 × 40,5 × 34,5 mm`, ~183 g)

### 1.4 Adhesivos y herramientas
- Cianoacrilato (CA) medio + activador (para todas las uniones LW-PLA y PLA).
- Epoxi 5 min (opcional para reforzar la bancada o el empalme de varilla de carbono).
- Soldador de estaño (para insertar los 6 insertos térmicos de latón M3 (`Ø5 × L4 mm`)).
- Cúter afilado (para abrir las membranas finas de `0,65–0,85 mm` en `F01`, `A01` y `A02`), lija fina (grano 240–400), llaves Allen M2/M3.

---

## 2. Preparación previa de piezas impresas

Antes de empezar a pegar, prepara estos 3 detalles rápidos:

1. **Insertos térmicos M3 (6 uds.)**: con el soldador a ~200–220 °C, inserta al ras:
   - **2× insertos térmicos de latón `M3 × Ø5 × L4 mm`** en los alojamientos superior e inferior de la bancada **`FP01`** (PETG).
   - **4× insertos térmicos de latón `M3 × Ø5 × L4 mm`** en los 4 alojamientos enrasados de **`FP21`** (entrando **por la cara delantera del anillo**, la que quedará mirando hacia el interior de `F04`, de forma que el tornillo tire del inserto contra la brida en modo anti-arrancamiento). **Hazlo obligatoriamente ANTES de pegar `FP21` a `F04`**: una vez pegado, esa cara queda cerrada dentro del morro y no podrás meter el soldador.
2. **Abrir membranas finas con cúter** *(diseñadas para mantener el modo espiral continuo sin puentes)*:
   - En **`F01`** (ambas caras de raíz): corta siguiendo las marcas guía hundidas de `0,35 mm` para destapar el paso del **tubo Ø8** y el **pasacables de servo**.
   - En **`F01`** (lomo superior, detrás de los 4 pozos del GPS): corta la marca guía rectangular de `9,5 × 4,0 mm` para destapar el **pasacables del GPS**.
   - En **`F05`** (techo delantero de la tapa, a `10,6 mm` del borde frontal): corta la marca guía rectangular hundida de `0,35 mm` (**`10,8 × 17,0 mm`**) para abrir la ventana del botón deslizante del pestillo **`FP07`**.
   - En **`A01`** y **`A02`**: repasa el paso del tubo Ø8 si hubiera algún hilo fino (las uniones `A02–A06` y `A06–A07` salen listas de impresora sin necesidad de cúter).
3. **Prueba en seco**: comprueba siempre el encaje en seco de cada solape macho/hembra antes de aplicar CA.

---

## 3. Paso 1 — Fuselaje principal (`F01` + `F02` + `F03`), placas de raíz (`FP02`) y bancada motor (`FP01`)

![Montaje de los 3 anillos del fuselaje, placas de raíz y bancada motor](imagenes/02_fuselaje_anillos_y_bancada.png)

1. **Unir los 3 anillos del fuselaje**:
   - Encaja en seco **`F01`** (Anillo 1 – Cola) y **`F02`** (Anillo 2 – Centro) mediante la **camisa machihembrada `FP19`** (`5,5 mm` dentro de `F01` + `5,5 mm` dentro de `F02`). Comprueba que los bordes laterales de la raíz quedan perfectamente alineados y pega con CA medio.

![Detalle de la camisa machihembrada FP19 sobresaliendo 5,5 mm por la cara delantera de F01 junto a las placas de raíz FP02](imagenes/02b_camisa_fp19_y_uniones_fuselaje.png)
   - Repite el proceso uniendo **`F02`** con **`F03`** (Anillo 3 – Delantero) mediante su solape macho/hembra. Asegúrate de que el suelo de la bahía (`Y = 200`) y los labios superiores de la tapa queden completamente alineados y planos.
2. **Pegar las placas de raíz del fuselaje (`FP02` IZQ y DER)**:
   - Comprueba en seco que cada placa **`FP02`** apoya plana contra el costado de `F01+F02+F03`, haciendo coincidir el agujero Ø8 del larguero, las 2 ventanas de los cajetines de ala y el óvalo del cable de servo.
   - Pega ambas placas **`FP02`** con CA bien repartido sobre toda la cara de contacto.
   - Usa los dos agujeros guía de la cara inferior para confirmar que los tornillos M3 de sujeción de las alas suben limpios hacia las ventanas.
3. **Montar la bancada del motor (`FP01`, PETG)**:
   - Atornilla primero el **motor 2207.5** a la cara trasera plana de **`FP01`** con 4× tornillos **M3 × 6 mm** (verifica que los cables del motor salgan alineados con el arco inferior de salida de cables).
   - Pasa los 3 cables del motor hacia delante por el túnel central Ø32 de `F01`.
   - Desliza **`FP01`** dentro de la boca trasera de `F01` hasta que su reborde cónico haga tope al ras de la cola y fija la bancada con los **2× tornillos M3 avellanados** (arriba y abajo de `F01` hacia los insertos de `FP01`).
   - *Nota: no montes aún la hélice hasta completar todas las pruebas de banco.*

---

## 4. Paso 2 — Montaje del GPS (`FP18`) y verificación del túnel principal en `F01`

![Montaje del soporte GPS en TPU sobre F01 y tubo principal](imagenes/03_gps_y_anillo1.png)

1. **Preparar el paso de cable**: confirma que la membrana rectangular del lomo de `F01` (`9,5 × 4,0 mm`, justo detrás de los 4 pozos M2) está limpia y abierta hacia el túnel central Ø32.
2. **Pasar el conector del GPS (`GEP-M10-DQ`)**: introduce el conector del cable por el boquete hacia el interior del túnel Ø32 y llévalo hacia delante hasta la bahía de la Matek (`F03`).
3. **Fijar el soporte TPU (`FP18`)**:
   - Encaja el módulo GPS en el soporte de TPU **`FP18`**.
   - Alinea los 4 agujeros `Ø2,2 mm` de las orejetas de **`FP18`** sobre los **4 pozos romboidales M2** del lomo de `F01`.
   - Atornilla suavemente **4× tornillos M2 × 8–10 mm** directamente en los pozos de LW-PLA *(sin apretar en exceso para no pasar la rosca en la espuma; quedan firmes gracias a las vainas cerradas y las 2 costillas internas que pasan justo debajo)*.
4. **Comprobar el tubo de carbono `C01`**: desliza el tubo Ø8 por el túnel transversal de `F01` para verificar que pasa libre de lado a lado sin rozar los cables del motor ni del GPS (los cables pasan holgadamente por debajo/encima dentro del túnel Ø32).

---

## 5. Paso 3 — Bahía electrónica: bandeja de batería (`FP17`) y bandeja Matek (`FP16`)

![Interior de la bahía electrónica con bandejas FP16 y FP17](imagenes/04_bahia_electronica_bandejas.png)

1. **Instalar la bandeja de batería (`FP17`) SIN PEGAMENTO con los `4×` clips a presión (`FP22`)**:
   - Introduce **`FP17`** inclinada por la abertura superior de la bahía (o deslizando desde delante antes de pegar `FP20`), con el **tope delantero anti-impacto mirando hacia delante** (`Z = 601,0 mm`), hasta que apoye plana sobre los **dos raíles laterales de `F02+F03` (`Y = 205,0 mm`)** cubriendo todo el ancho (`70,2 mm`).
   - **Fijación mecánica desmontable (`4× FP22`):** encaja los **4 clips `FP22` (PETG)** pegados a las paredes laterales de `F02/F03` (2 delante y 2 detrás): su pie inferior se empotra **`1,2 mm` dentro de los 4 cajeados macizos de `FP17`** y su uña superior entra **a presión contra el raíl superior de `F03/F02`**, dejando `FP17` completamente inmovilizada sin usar una gota de CA y 100 % desmontable para mantenimiento.
   - **Túnel inferior de `5,1 mm`**: debajo de **`FP17`** queda un paso libre de `5,1 mm` de alto de lado a lado para pasar cómodamente las **2 cintas de velcro de 20 mm** por sus ranuras verticales y todos los cables del motor/ESC/GPS.
   - Añade una tira de velcro adhesivo o goma antideslizante encima para que la LiPo 4S no resbale. El **ESC de pie** (`12 × 28 mm`) encaja directamente sobre el carril izquierdo integrado de la propia bandeja (`12,4 mm` libres, con ventanas de refrigeración).
2. **Montar la controladora en la bandeja Matek (`FP16`) y sujetar las antenas ELRS (`4× FP23`)**:
   - Fuera del avión, atornilla la **Matek F405-Wing V2** sobre las 4 torretas de **`FP16`** metiendo **4× tornillos M2 × 8–10 mm desde la cara inferior** (sus cabezas quedan totalmente embutidas en los avellanados cónicos).
   - Conecta servos, ESC, GPS y receptor (el receptor ELRS **GemX C3** se fija con doble cara encima de la Matek).
   - **Sujeción exterior de las antenas ELRS (`4× FP23`):** saca las 2 antenas en "T" del receptor ELRS hacia el exterior (por ejemplo sobre las alas, separadas de la LiPo, carbono y DJI O4 Pro) y fija cada uno de los **4 extremos** usando los **4 clips elásticos `FP23`** (`Ø 2,2 mm` interior, base plana de `10 × 6 mm` pegada con una gotita de CA — las antenas entran y salen haciendo *clic*).
   - **Anclaje sin herramientas de `FP16` (3 puntos):** inclina ligeramente **`FP16`** para meter primero sus **2 lengüetas traseras (`5,5 mm`) por debajo del borde delantero de `FP17`** (con escalón bajo de `2,3 mm` que hace tope con `FP17` sin rozar la Matek), aprieta los dos tiradores delanteros hacia dentro, bájala hasta apoyar en el suelo de `F03` y suelta — **los dos dientes harán clic dentro de las muescas laterales de `F03` (`Y = 211,8..220,4`)**, dejándola bloqueada delante y detrás sin juego vertical. Para sacarla, pinza los dos tiradores, levanta el morro ~15° y extrae hacia arriba.

![Detalle del enclavamiento en 3 puntos: topes delanteros de FP16 contra FP20 y doble lengüeta trasera de FP16 encajada bajo FP17](imagenes/04b_detalle_lenguetas_fp16_fp17.png)

![Esquema de fijacion sin pegamento con 4x clips FP22 en FP17 y sujecion exterior de antenas ELRS con 4x clips FP23](imagenes/05b_clips_bateria_y_antena.png)

---

## 6. Paso 4 — Tapa superior (`F05`) y mecanismo del pestillo con muelle (`FP05`–`FP07` + `FP20`)

![Vista general de la tapa F05 con FP06+FP07 en el cajeado delantero y FP05 en el trasero](imagenes/05_tapa_y_pestillo.png)

1. **Pegar el anillo de unión frontal (`FP20`) al cuello macho de `F03`**:
   - Presenta en seco **`FP20`** deslizando su **collar exterior de `5 mm`** por fuera del cuello delantero de **`F03`** hasta hacer tope firme al ras del fuselaje (`0` cúter, centrado automático 360°). Verifica que la ranura rectangular superior de bloqueo para **`FP07`** queda arriba y centrada, y pega **`FP20`** a **`F03`** con CA medio bien repartido en todo el collar.
2. **Pegar la lengüeta trasera (`FP05`) en el cajeado trasero de `F05`**:
   - **`F05`** lleva un **cajeado trasero autocentrado** (con tope en rampa a 45°). Encaja **`FP05`** en ese alojamiento con la pestaña sobresaliendo hacia atrás (para enganchar bajo el lomo trasero de `F01`), comprueba que `F05` asienta plana sobre `F02+F03` y pega **`FP05`** con CA.
3. **Abrir la ventana superior del botón en `F05`**:
   - En el techo delantero exterior de **`F05`** (a `10,6 mm` del borde frontal) verás la **marca rectangular hundida de `0,35 mm` (`10,8 × 17,0 mm`)**.
   - Corta esa membrana de LW-PLA con cúter afilado siguiendo el rectángulo y suaviza los bordes con lija fina para que el botón estriado de **`FP07`** (`9,6 × 9,5 mm`) deslice libre los `6–7 mm` de recorrido.
4. **Ensamblar `FP07` y el muelle DENTRO de `FP06` ANTES de pegar nada a `F05`** ⚠️:

![Detalle superior 3/4 de caja guía FP06 y pestillo FP07](imagenes/05c_detalle_pestillo_exterior.png)

![Vista interior transparente de FP06 mostrando el túnel del muelle Ø5,3 mm, ambos pivotes guía y la lengüeta entrando en la ranura frontal](imagenes/05b_detalle_pestillo_interior.png)

   > **¡MUY IMPORTANTE!** La caja guía **`FP06`** es abierta por arriba y cerrada por abajo: una vez pegada contra el techo de `F05`, ya **no** cabe meter `FP07` ni el muelle después. Monta y prueba el mecanismo completo fuera de la tapa primero.

   - **Suavizado previo (sin muelle):** coloca **`FP07`** desde arriba dentro del canal central de `12,0 mm` de **`FP06`** (botón estriado hacia arriba, lengüeta lisa asomando por la ventana frontal de `FP06`, pivote cilíndrico trasero `Ø3,2 × 5,0 mm` mirando hacia el túnel del muelle). Comprueba que desliza muy suave de extremo a extremo; si notas cualquier roce de capa inicial, da una pasada ligera de lija fina en los laterales de `FP07`.
   - **Montaje del muelle (`Ø4,5 × 20 mm`, hilo `0,4 mm`, vale muelle de bolígrafo):**
     1. Introduce el muelle dentro del **túnel cilíndrico trasero (`Ø5,3 mm`) de `FP06`** hasta que apoye al fondo centrado sobre el **pivote trasero (`Ø3,0 × 2,5 mm`)** de `FP06`.
     2. Presenta **`FP07`** inclinado desde arriba: ensarta primero su **pivote trasero (`Ø3,2 × 5,0 mm`)** dentro del extremo delantero del muelle, empuja hacia atrás comprimiendo el muelle `~5 mm` (`20 mm → 15 mm` en reposo) y baja la parte delantera de `FP07` hasta que la lengüeta salga por la ventana frontal de `FP06` (sobresale `5,4 mm` en reposo).
     3. Prueba con el pulgar: al tirar hacia atrás `~6 mm`, la lengüeta debe esconderse por completo dentro de `FP06`, y al soltar debe volver con fuerza hacia delante.
5. **Presentar en seco y pegar `FP06` dentro del cajeado delantero de `F05`**:
   - **`F05`** lleva un **cajeado delantero autocentrado** de `21,6 mm` de ancho con tope trasero en rampa a 45° donde **`FP06`** (`21,0 mm` de ancho) encaja en una única posición, con su cara frontal al ras del borde delantero de `F05` y su cara trasera biselada contra la rampa.
   - Presenta en seco **`FP06` (ya con `FP07` + muelle montados dentro)** haciendo salir el botón estriado por la ventana de `F05`, y coloca la tapa sobre el fuselaje para comprobar que:
     - Al soltar el botón, la lengüeta entra limpia en la ventana integrada de **`FP20`** y bloquea la tapa sin holgura.
     - Al tirar del botón hacia atrás, la tapa libera limpia y sale hacia arriba.
   - **Pegado sin bloquear el pestillo:** aplica **CA en gel o CA medio en muy poca cantidad SOLO en las caras exteriores laterales y en la cara trasera biselada de `FP06`** (nunca en el borde interior del canal ni cerca de `FP07`). Encaja `FP06` en su cajeado de `F05` sacando el botón por la ventana y **acciona el botón adelante y atrás 2–3 veces mientras cura** *(sin echar activador en spray dentro del canal)* para garantizar que `FP07` queda 100 % libre.

---

## 7. Paso 5 — Unión del morro desmontable (`FP20` ↔ `FP21`) y piezas interiores de PLA (`FP10`–`FP15`)

El morro **`F04`** va sujeto a **`F03`** de forma **100 % desmontable y rígida** mediante dos anillos estructurales de PLA macizo con collar exterior (al estilo de las placas de raíz de las alas) unidos por **4 tornillos axiales `M3 × 10 mm`** apretados desde el interior de la bahía:
- **`FP20`** (pegado en **`F03`**): brida frontal `2,5 mm` + collar exterior `5 mm` abrazando el cuello macho de `F03`, con 4 taladros pasantes M3 y la ranura superior del pestillo `FP07`.
- **`FP21`** (pegado en **`F04`**): brida trasera `6,0 mm` enrasada (`0 mm` saliente en `F04`) + collar exterior `5 mm` abrazando el cuello macho de `F04`, con **4 alojamientos anti-arrancamiento enrasados** para los 4 insertos térmicos de latón **`M3 × Ø5 × L4 mm`** y la **orejeta rosca M2 integrada** para la rejilla `FP11` (sustituye `FP12`).

![Conjunto de unión del morro desmontable: anillos FP20 y FP21 enfrentados, pestillo FP07, trineo FP10 con DJI O4 Pro y rejilla FP11](imagenes/06b_union_morro_fp20_fp21.png)

### 7.1 Preparación y pegado de `FP21` en el morro `F04`

1. **Instalar los 4 insertos térmicos M3 en `FP21` ANTES de pegarlo a `F04`** ⚠️:

![Cara delantera de FP21 mostrando los 4 alojamientos enrasados donde se instalan los insertos térmicos M3 antes de pegar el anillo a F04, la ranura de FP10 y la orejeta M2 superior](imagenes/06c_insertos_fp21_cara_delantera.png)

   > **¡MUY IMPORTANTE!** Los 4 insertos entran **por la cara delantera de `FP21`** (la que queda mirando hacia dentro de `F04`). Si pegas primero `FP21` al morro, esa cara queda inaccesible para el soldador y además derretirías el LW-PLA. Instala y comprueba los 4 insertos siempre **con `FP21` suelto sobre la mesa**.

   - Inserta con el soldador a ~200–220 °C los **4× insertos de latón `M3 × Ø5 × L4 mm`** al ras en los 4 alojamientos enrasados de la brida de `6,0 mm` (entrando por la cara delantera hacia `F04`), de modo que al apretar los tornillos desde atrás (desde la bahía de `F03`) los insertos trabajen a compresión contra el cuerpo de `FP21` y no puedan arrancarse.
   - Comprueba roscando a mano un tornillo M3 desde la cara trasera plana que los 4 pasos entran limpios y rectos.
2. **Pegar `FP21` al cuello macho trasero de `F04`**:
   - Presenta en seco el cuello macho trasero de **`F04`** dentro del collar exterior de `5 mm` de **`FP21`** hasta hacer tope firme al ras exterior (`0` cúter, centrado automático 360°): la orejeta M2 integrada de `FP21` entra limpiamente por debajo del asiento trasero de la rejilla `FP11` con `0,10 mm` de holgura bajo el techo de `F04`.
   - Pega **`FP21`** a **`F04`** aplicando CA medio en todo el contorno interior del collar exterior *(sin manchar la cara plana trasera de apoyo con `FP20` ni las roscas M3/M2)*.

### 7.2 Pegado de las piezas interiores del morro `F04` (`FP10`, `FP13`, `FP15`) y conjunto DJI (`FP11`, `FP14`)

![Vista desde atrás del interior de F04 con FP10, FP13, FP11 y FP14](imagenes/06d_morro_interior_piezas_pla.png)

1. **Pestaña delantera (`FP15`) en el techo interior de `F04`**:
   - **`FP15`** se pega en el borde **delantero interior** de la ventana superior de `F04` (su labio inferior sujeta la punta delantera de la rejilla `FP11`). *(La rosca trasera M2 ya viene integrada y alineada en **`FP21`**; ya no hace falta pegar `FP12`.)*
   - *Consejo*: presenta **`FP11`** en seco encima de `F04` con el tornillo M2 apuntado en **`FP21`** mientras pegas `FP15` por debajo para clavar el enrase de la rejilla al milímetro.
2. **Trineo FPV DJI unificado (`FP10`)**:
   - Fuera del morro, atornilla la **unidad DJI O4 Air Unit Pro** a los 4 agujeros de la base de **`FP10`** con **4× tornillos M2 × 6 mm** *(nunca más largos de 6 mm para no dañar la PCB de DJI)*, con las aletas de refrigeración hacia la ventana central de `FP10` y el conector de cámara hacia delante.
   - Atornilla la **cámara DJI** entre las dos paredes verticales frontales de **`FP10`** (eje inferior + ranura superior en arco para elegir el ángulo de inclinación).
   - Desliza el conjunto **`FP10`** (`52,20 mm` de ancho) por la ranura trasera de **`FP21`** (`52,36 mm`): entra **ajustado a presión (`0,08 mm/lado`)** sin necesidad de pegamento, apoyando centrado sobre el suelo plano interior de `F04` hasta que el frente de la cámara quede enrasado con la boca delantera *(queda desmontable para mantenimiento; si prefieres fijarlo definitivamente, añade un punto mínimo de CA o velcro fino)*.
3. **Tapa frontal aerodinámica (`FP13`)**:
   - Encaja **`FP13`** en la cara delantera de **`F04`** verificando que la lente de la cámara queda centrada y que las rendijas de ventilación superior/inferior quedan completamente despejadas, y pégala con CA.

![Vista delantera 3/4 del morro completo con FP13, FP10, FP15, FP11 y vainas FP14](imagenes/06_morro_fpv_dji.png)

4. **Rejilla superior (`FP11`) y vainas de antenas a 45° (`FP14A`, `FP14B`)**:
   - Introduce las 2 antenas DJI en las vainas **`FP14A`** (izq) y **`FP14B`** (der) aprovechando la ranura lateral para pasar el cable coaxial, y apoya ambas vainas en las escotaduras de la rejilla **`FP11`** (quedan inclinadas a 45° hacia atrás/arriba en V).
   - Engancha la punta delantera de **`FP11`** por debajo de **`FP15`** y cierra la parte trasera con **1× tornillo M2 × 6 mm** directo en la orejeta M2 integrada en **`FP21`**.
5. **Cierre final del morro desmontable**:
   - Conecta el cable DJI hacia la Matek, enfrenta las caras planas de **`FP21`** (morro `F04`) y **`FP20`** (`F03`), y aprieta desde el interior de la bahía los **4× tornillos `M3 × 8 mm`** (`FP20` → insertos M3 de `FP21`; también valen `M3 × 10 mm`).

---

## 8. Paso 6 — Alas desmontables (`A01` + `A02` + `AP01`) y unión al fuselaje

![Montaje de alas desmontables, placa raíz AP01 y tubo principal C01](imagenes/07_alas_y_uniones.png)

Repite estos pasos para el ala izquierda (`IZQ`) y el ala derecha (`DER`):

1. **Pegar la cuña de refuerzo de bisagra (`AP06`) en `A01` y unir `A01` + `A02`**:

![Detalle del encaje a ras de la cuña de refuerzo AP06 dentro del hueco trasero de A01 abrazando el perno C02](imagenes/07b_detalle_ap06_a01.png)

   - **Antes de unir `A01` y `A02`**, presenta en seco la cuña de PLA **`AP06`** en el hueco trasero abierto de **`A01`** (deslizándola paralela al eje del perno `C02` hasta que abrace la vaina y quede **100 % a ras** con el borde de `A01`, sin invadir los `0,80 mm` libres hacia el elevón `A04`). Pégala con CA medio en sus caras de contacto para reforzar la bisagra interior del elevón.
   - Presenta en seco **`A01`** y **`A02`** usando el tubo de carbono **`C01`** Ø8 como guía de alineación.
   - Comprueba que el solape macho/hembra asienta a tope, que el extradós e intradós continúan lisos sin escalón y que el conducto pasacables del servo queda alineado. Pega la unión con CA medio.
2. **Preparar y pegar la placa de raíz del ala (`AP01`)**:

![Detalle de las placas de raíz desmontables FP02 y AP01 enfrentadas sobre el tubo de carbono principal C01](imagenes/07c_placas_raiz_fp02_ap01.png)
   - Inserta las **2 tuercas M3** en sus cajetines hexagonales dentro de **`AP01`** (una gota minúscula de CA en el borde exterior de la tuerca evita que se caiga al desmontar el ala; no manches la rosca).
   - Prueba en seco **`AP01`** en la cara de raíz de **`A01`** alineándola con el tubo Ø8 y el óvalo del cable de servo, y pégala con CA.
3. **Montaje desmontable en el fuselaje**:
   - Introduce el tubo de carbono **`C01`** a través de `F01`, pasa el cable de servo desde el ala por el óvalo de `AP01` → `FP02` → túnel de `F01` hacia la Matek, y desliza el ala hasta hacer tope limpio contra **`FP02`**.
   - Atornilla los **2× tornillos M3** desde debajo de `F01`/`F03` hacia las 2 tuercas de **`AP01`**.

---

## 9. Paso 7 — Servos (`AP05`), elevones (`A04` + `A05` + `AP02` + `C02`) y patillas (`AP04`)

![Montaje inferior de tapa servo AP05, patilla AP04, elevones A04/A05 y bisagra](imagenes/08_servo_elevon_y_patilla.png)

Repite para ambos lados (`IZQ` y `DER`):

1. **Montar el elevón en 2 piezas (`A04` + `A05`) y el clip central (`AP02`)**:
   - **Presentación en seco (macho-hembra hueco de `5,8 mm`)**: introduce el **macho hueco aerodinámico de `A05`** dentro de la **base hembra abierta de `A04`** *(impresa con `Bottom = 0`)* y ensarta provisionalmente el **perno central `C02` (`Ø2,3 × 15 mm`)** a través de los taladros `Ø2,55 mm` pasando por el clip **`AP02`** en su bolsillo central para asegurar la coaxialidad exacta de la bisagra.
   - Comprueba sobre una mesa plana que el borde de fuga queda completamente recto y sin alabeo, y pega la unión macho-hembra `A05 → A04` y el perno central en `A04`/`A05` con CA medio *(sin echar pegamento dentro del agujero de giro del clip **`AP02`**, que debe girar libre sobre el perno central)*.
2. **Pegar la patilla de mando (`AP04`) en `A04`**:
   - Encaja la base biselada de **`AP04`** en el **rebaje a 45°** de la cara inferior de **`A04`** (solo tiene una posición posible, centrada a `X = ±360,3 mm` en línea con el brazo del servo). Pégala con CA.
3. **Articular el elevón al ala con los pernos de carbono (`C02`)**:
   - Inserta los **3 pernos de carbono `Ø2,3 × 15 mm`** en los alojamientos de bisagra (interior, centro sobre `AP02` y exterior) para unir el elevón al borde trasero de `A02`.
   - Comprueba que el elevón gira libremente **±35° arriba y abajo** sin roces ni atascos.
4. **Montar el servo `MG90S` en su tapa (`AP05`)**:
   - Antes de cerrar, **centra eléctricamente el servo** con un probador de servos o con la Matek, y coloca el brazo a 90° respecto a la caja.
   - Atornilla el `MG90S` a los dos postes de **`AP05`** con 2× tornillos M2 × 6 mm (el brazo sale por la ranura longitudinal de la tapa).
   - Pasa el cable del servo por el conducto interno de `A02 → A01` hacia la raíz y atornilla la tapa **`AP05`** en el rebaje inferior de `A02` con **4× tornillos M2 × 6–8 mm** avellanados (roscan directo en los 4 pozos romboidales del ala).
5. **Conectar la varilla de mando**:
   - Mide y ajusta la varilla de mando (**`~46,4 mm`** entre ejes) conectando el brazo del `MG90S` con el agujero único `Ø1,60 mm` de la patilla **`AP04`** (queda completamente horizontal y en relación 1:1).

---

## 10. Paso 8 — Winglets (`A06` + `A07` + `AP07`)

![Ensamblaje del winglet v3: macho de A02 entrando en base hembra abierta de A06, cuña AP07 tras el perno C02 y unión plana a 45° A06-A07](imagenes/09_winglets_a06_a07.png)

Repite para ambos lados (`IZQ` y `DER`), **con el elevón (`A04+A05`) ya presentado en el ala** para dejar el perno exterior `C02` atrapado en su bisagra:

1. **Pegar la cuña de refuerzo de bisagra (`AP07`) en `A06`**:
   - Por la base abierta de **`A06`** *(impresa obligatoriamente con `Bottom shell layers = 0`)*, desliza en seco la cuña de PLA **`AP07`** en el hueco trasero entre la vaina del perno `C02` y la costilla trasera hasta que quede **100 % a ras** con la base de `A06` (respetando la holgura de `0,60 mm` con `A05`). Pégala con una gota de CA en sus caras de contacto.
2. **Unir `A06` y `A07` a tope en plano a 45° (sin pines de carbono)**:
   - Presenta en seco la base plana a 45° de **`A07`** sobre el corte superior a 45° de **`A06`** alineando exactamente el borde de ataque, el borde de fuga y ambas pieles (`0,00 mm` de rendija, centrado visual directo).
   - Pega toda la junta plana y las costillas internas en contacto con CA medio.
3. **Encajar y pegar el winglet (`A06+A07`) sobre el macho de `A02` atrapando el perno `C02`**:
   - Comprueba que el **perno exterior `C02` (`Ø2,3 × 15 mm`)** del elevón `A05` sobresale recto hacia fuera en su eje de giro.
   - Presenta en seco el winglet montado (`A06+A07`), deslizando simultáneamente la **boca hembra abierta de `A06`** sobre el **macho hueco de `3,60 mm` de `A02`** (sin pletinas auxiliares) mientras introduces el perno `C02` en su taladro de `A06`.
   - Comprueba que el elevón gira libre **±35°** sin rozar ni con `A06` ni con `AP07`, y que la junta exterior `A02–A06` cierra limpia en todo el contorno.
   - Aplica CA medio **solo sobre el macho de `A02`** *(nunca cerca del taladro de `C02` para no pegar el perno de giro del elevón)* y desliza el winglet hasta hacer tope firme.

---

## 11. Verificación final antes del primer vuelo

1. **Centro de Gravedad (CG)**:
   - Con **todo montado** (batería, morro, DJI, tapa y hélice), el CG objetivo está entre **`Z = 494 y 500 mm`** (margen estático **4 % – 7 %** respecto al punto neutro `Z = 485,6 mm`; mide desde la unión exterior `F01–F02` en `Z = 461,5 mm`: el CG debe quedar **`32,5 a 38,5 mm` por delante de la junta `F01–F02`**).
   - Desliza la batería hacia delante o hacia atrás sobre la bandeja **`FP17`** y fíjala con los 2 velcros hasta equilibrar en ese punto.
2. **Sentido de los elevones y recorridos** *(en INAV / emisora)*:
   - Palanca atrás (subir): **ambos elevones suben**.
   - Palanca derecha (alabear derecha): **elevón derecho sube, elevón izquierdo baja**.
   - Recorridos iniciales recomendados: `±12–15 mm` en borde de fuga con `25–30 %` de expo.
3. **Motor y hélice *pusher***:
   - Comprueba el sentido de giro del motor **sin hélice**.
   - Monta la hélice 6×4 en posición *pusher* (los números/letras de la pala mirando **hacia delante**, hacia la nariz del avión) y aprieta bien la tuerca autoblocante.
4. **Control de bloqueos**:
   - Verifica el cierre del pestillo **`FP07`** de la tapa en **`FP20`**, los **4 tornillos M3** del morro (`FP20 ↔ FP21`), los 4 tornillos M3 de las alas y los clips de la bandeja **`FP16`**.
5. **Configuración de INAV y autolanzamiento**: consulta [programacion_y_configuracion.md](programacion_y_configuracion.md).
