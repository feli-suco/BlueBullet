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
| 4 | Pines de carbono de alineación (`A06–A07`) | Ø2,3 mm × **12 mm** (2 por winglet, del mismo sobrante de `C02`) | Unión plana a tope entre `A06` y `A07` (en los pozos `Ø2,50 mm`) |
| 2 | Varillas de mando metálicas + clevis / Z-bend | Ø1,2–1,5 mm, longitud **~46,4 mm** entre ejes | Conexión servo `MG90S` → patilla `AP04` |

### 1.2 Tornillería, insertos y muelle
| Cant. | Elemento | Medida exacta | Uso |
|---:|---|---|---|
| 4 | Insertos térmicos de latón | **`M3 × Ø5 × L4 mm`** (Ø exterior 5,0 mm, largo 4,0 mm; agujeros calibrados a Ø4,30 mm) | 2 en bancada motor (`FP01`) + 2 en soportes de morro (`FP08`) |
| 4 | Tuercas M3 (mejor autoblocantes o estándar con fijatornillos) | M3 | 2 en cada placa raíz de ala (`AP01`) para atornillar las alas desmontables |
| 2 | Tornillos M3 × 16–18 mm | Cabeza avellanada o cilíndrica | Fijación lateral del morro desmontable (`F04` + `FP09` → `FP08`) |
| 4 | Tornillos M3 × 12–16 mm | Cabeza cilíndrica | Sujeción de las alas desmontables desde abajo (`FP02` → `AP01`) |
| 2 | Tornillos M3 × 8–10 mm | Cabeza avellanada | Fijación superior/inferior de la bancada motor (`F01` → `FP01`) |
| 4 | Tornillos M3 × 6 mm *(no más largos)* | Cabeza cilíndrica | Motor 2207.5 a la bancada `FP01` |
| 4 | Tornillos M2 × 8–10 mm | Cabeza cilíndrica/botón | Fijación de la Matek F405-Wing V2 desde abajo en la bandeja `FP16` |
| 4 | Tornillos M2 × 8–10 mm | Cabeza cilíndrica | Soporte GPS `FP18` (TPU) directo sobre los 4 pozos romboidales de `F01` |
| 8 | Tornillos M2 × 6–8 mm | Cabeza avellanada | 4 por cada tapa de servo (`AP05` → `A02`) |
| 4 | Tornillos M2 × 6 mm | Cabeza cilíndrica | Servos `MG90S` a los postes de `AP05` (2 por servo) |
| 5 | Tornillos M2 × 6 mm | Cabeza cilíndrica | 4 para unidad DJI en `FP10` + 1 para fijar rejilla `FP11` a `FP12` |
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
- Soldador de estaño (para insertar los 4 insertos térmicos de latón M3 (`Ø5 × L4 mm`)).
- Cúter afilado (para abrir las membranas finas de `0,65–0,85 mm` en `F01`, `A01` y `A02`), lija fina (grano 240–400), llaves Allen M2/M3.

---

## 2. Preparación previa de piezas impresas

Antes de empezar a pegar, prepara estos 3 detalles rápidos:

1. **Insertos térmicos M3 (4 uds.)**: con el soldador a ~200–220 °C, inserta al ras:
   - **2× insertos térmicos de latón `M3 × Ø5 × L4 mm`** en los alojamientos superior e inferior de la bancada **`FP01`** (PETG).
   - **2× insertos térmicos de latón `M3 × Ø5 × L4 mm`** en los soportes de morro **`FP08`** (IZQ y DER, entrando por el lado del bisel de entrada).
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
   - Encaja en seco **`F01`** (Anillo 1 – Cola) con **`F02`** (Anillo 2 – Centro) mediante su solape macho/hembra a 45°. Comprueba que los bordes laterales de la raíz quedan perfectamente alineados y pega con CA medio.
   - Repite el proceso uniendo **`F02`** con **`F03`** (Anillo 3 – Delantero). Asegúrate de que el suelo de la bahía (`Y = 200`) y los labios superiores de la tapa queden completamente alineados y planos.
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

## 5. Paso 3 — Bahía electrónica: bandeja de batería (`FP17`), bandeja Matek (`FP16`) y soportes de morro (`FP08`)

![Interior de la bahía electrónica con bandejas FP16 y FP17 y soportes FP08](imagenes/04_bahia_electronica_bandejas.png)

1. **Pegar los 2 soportes de inserto del morro (`FP08` IZQ y DER)** *(ver fotos de primer plano en la sección 7.1)*:
   - Introduce cada **`FP08`** (ya con su inserto M3 instalado) desde el interior de `F03` hacia los bolsillos laterales delanteros (`Z = 651..665 mm`).
   - Su geometría en esquina a 45° los **autocentra contra el fondo del bolsillo** sin posibilidad de error. Verifica que la rosca M3 coincide con el orificio lateral de `F03` y pégalos con CA.
2. **Pegar la bandeja de batería (`FP17`) apoyada sobre los dos raíles laterales**:
   - Introduce **`FP17`** deslizando desde delante por la boca de `F03` (antes de montar el morro `F04` y la Matek `FP16`), o ligeramente inclinada por la tapa, con el **tope delantero anti-impacto mirando hacia delante** (a `4 mm` de `FP16`).
   - **Apoyo y pegado**: **`FP17`** asienta directamente sobre los **dos raíles laterales de `F02+F03` (`Y = 205,0 mm`)** puenteando la junta `F02–F03`; pega con CA tanto el asiento inferior sobre ambos raíles como las dos pestañas laterales exteriores contra las paredes de la bahía.
   - **Túnel inferior de `5,1 mm`**: debajo de **`FP17`** queda un paso libre de `5,1 mm` de alto de lado a lado para pasar cómodamente las **2 cintas de velcro de 20 mm** por sus ranuras verticales y todos los cables del motor/ESC/GPS.
   - Añade una tira de velcro adhesivo o goma antideslizante encima para que la LiPo 4S no resbale. El **ESC de pie** (`12 × 28 mm`) encaja directamente sobre el carril izquierdo integrado de la propia bandeja (`12,4 mm` libres, con ventanas de refrigeración).
3. **Montar la controladora en la bandeja Matek (`FP16`)**:
   - Fuera del avión, atornilla la **Matek F405-Wing V2** sobre las 4 torretas de **`FP16`** metiendo **4× tornillos M2 × 8–10 mm desde la cara inferior** (sus cabezas quedan totalmente embutidas en los avellanados cónicos).
   - Conecta servos, ESC, GPS y receptor (el receptor ELRS **GemX C3** se fija con doble cara encima de la Matek).
   - **Anclaje sin herramientas**: sujeta **`FP16`** por las dos pestañas superiores de sus brazos elásticos, apriétalas ligeramente hacia dentro, bájala recta por la abertura de la bahía hasta apoyar en el suelo de `F03` y suelta — **los dos dientes harán clic dentro de los rebajes laterales de `FP08`**, bloqueándola en los 3 ejes. Para sacarla en el campo, basta con apretar de nuevo las dos pestañas hacia dentro y tirar hacia arriba.

---

## 6. Paso 4 — Tapa superior (`F05`) y mecanismo del pestillo con muelle (`FP04`–`FP07`)

![Vista general de la tapa F05 con FP04 delante, FP06+FP07 en el cajeado delantero y FP05 en el trasero](imagenes/05_tapa_y_pestillo.png)

1. **Pegar la pletina frontal (`FP04`) al fuselaje (`F03`)**:
   - Encaja **`FP04`** en el borde superior delantero de **`F03`** (`Z = 660..667,9 mm`), comprobando que su ventana rectangular central de bloqueo queda centrada y que el arco superior enrasa con el lomo de `F03`. Pégala con CA medio.
2. **Pegar la lengüeta trasera (`FP05`) en el cajeado trasero de `F05`**:
   - **`F05`** lleva un **cajeado trasero autocentrado** (con tope en rampa a 45°). Encaja **`FP05`** en ese alojamiento con la pestaña sobresaliendo hacia atrás (para enganchar bajo el lomo trasero de `F01`), comprueba que `F05` asienta plana sobre `F02+F03` y pega **`FP05`** con CA.
3. **Abrir la ventana superior del botón en `F05`**:
   - En el techo delantero exterior de **`F05`** (a `10,6 mm` del borde frontal) verás la **marca rectangular hundida de `0,35 mm` (`10,8 × 17,0 mm`)**.
   - Corta esa membrana de LW-PLA con cúter afilado siguiendo el rectángulo y suaviza los bordes con lija fina para que el botón estriado de **`FP07`** (`9,6 × 9,5 mm`) deslice libre los `6–7 mm` de recorrido.
4. **Ensamblar `FP07` y el muelle DENTRO de `FP06` ANTES de pegar nada a `F05`** ⚠️:

![Detalle superior 3/4 de FP04, caja guía FP06 y pestillo FP07](imagenes/05c_detalle_pestillo_exterior.png)

![Vista interior transparente de FP06 mostrando el túnel del muelle Ø5,3 mm, ambos pivotes guía y la lengüeta entrando en FP04](imagenes/05b_detalle_pestillo_interior.png)

   > **¡MUY IMPORTANTE!** La caja guía **`FP06`** es abierta por arriba y cerrada por abajo: una vez pegada contra el techo de `F05`, ya **no** cabe meter `FP07` ni el muelle después. Monta y prueba el mecanismo completo fuera de la tapa primero.

   - **Suavizado previo (sin muelle):** coloca **`FP07`** desde arriba dentro del canal central de `12,0 mm` de **`FP06`** (botón estriado hacia arriba, lengüeta lisa asomando por la ventana frontal de `FP06`, pivote cilíndrico trasero `Ø3,2 × 5,0 mm` mirando hacia el túnel del muelle). Comprueba que desliza muy suave de extremo a extremo; si notas cualquier roce de capa inicial, da una pasada ligera de lija fina en los laterales de `FP07`.
   - **Montaje del muelle (`Ø4,5 × 20 mm`, hilo `0,4 mm`, vale muelle de bolígrafo):**
     1. Introduce el muelle dentro del **túnel cilíndrico trasero (`Ø5,3 mm`) de `FP06`** hasta que apoye al fondo centrado sobre el **pivote trasero (`Ø3,0 × 2,5 mm`)** de `FP06`.
     2. Presenta **`FP07`** inclinado desde arriba: ensarta primero su **pivote trasero (`Ø3,2 × 5,0 mm`)** dentro del extremo delantero del muelle, empuja hacia atrás comprimiendo el muelle `~5 mm` (`20 mm → 15 mm` en reposo) y baja la parte delantera de `FP07` hasta que la lengüeta salga por la ventana frontal de `FP06` (sobresale `5,4 mm` en reposo).
     3. Prueba con el pulgar: al tirar hacia atrás `~6 mm`, la lengüeta debe esconderse por completo dentro de `FP06`, y al soltar debe volver con fuerza hacia delante.
5. **Presentar en seco y pegar `FP06` dentro del cajeado delantero de `F05`**:
   - **`F05`** lleva un **cajeado delantero autocentrado** de `21,6 mm` de ancho con tope trasero en rampa a 45° donde **`FP06`** (`21,0 mm` de ancho) encaja en una única posición, con su cara frontal al ras del borde delantero de `F05` y su cara trasera biselada contra la rampa.
   - Presenta en seco **`FP06` (ya con `FP07` + muelle montados dentro)** haciendo salir el botón estriado por la ventana de `F05`, y coloca la tapa sobre el fuselaje para comprobar que:
     - Al soltar el botón, la lengüeta entra **`4,8 mm`** en la ventana de **`FP04`** y bloquea la tapa sin holgura.
     - Al tirar del botón hacia atrás, la tapa libera limpia y sale hacia arriba.
   - **Pegado sin bloquear el pestillo:** aplica **CA en gel o CA medio en muy poca cantidad SOLO en las caras exteriores laterales y en la cara trasera biselada de `FP06`** (nunca en el borde interior del canal ni cerca de `FP07`). Encaja `FP06` en su cajeado de `F05` sacando el botón por la ventana y **acciona el botón adelante y atrás 2–3 veces mientras cura** *(sin echar activador en spray dentro del canal)* para garantizar que `FP07` queda 100 % libre.

---

## 7. Paso 5 — Unión del morro desmontable (`F03` ↔ `F04`) y piezas interiores de PLA (`FP08`–`FP15`)

El morro **`F04`** va sujeto a **`F03`** de forma **100 % desmontable** mediante **2 tornillos laterales M3 × 16–18 mm**, sin imanes y sin pegar `F04` a `F03`. Cada lado consta de una pareja de piezas internas en PLA:
- **`FP08`** (pegada **dentro de `F03`**): aloja el inserto térmico de latón **`M3 × Ø5 × L4 mm`** y transmite la tracción a la estructura del fuselaje.
- **`FP09`** (pegada **dentro de `F04`**): refuerza por dentro el cono avellanado de LW-PLA del morro para que al apretar el tornillo M3 no aplaste la espuma.

![Vista general de la unión F03-F04 con FP04, FP08 y FP09 en ambos lados](imagenes/06b_union_morro_fp08_fp09.png)

### 7.1 Pegado exacto de los soportes de inserto `FP08` (en `F03`) y refuerzos cónicos `FP09` (en `F04`)

![Detalle en planta del autocentrado de FP08 contra la esquina a 45° de F03 y alineación coaxial con FP09](imagenes/06c_detalle_esquina_fp08_fp09.png)

1. **Preparar `FP08` (IZQ y DER)**:
   - Coloca el inserto térmico de latón **`M3 × Ø5 × L4 mm`** con el soldador entrando por el lado del **bisel de entrada a 45°** (la cara que mirará hacia fuera, hacia el tornillo M3). Comprueba que el inserto queda al ras y perpendicular.
2. **Pegar `FP08` dentro de los bolsillos laterales de `F03`**:
   - Introduce cada **`FP08`** por el interior de la bahía de `F03` deslizándolo hacia el fondo exterior de su bolsillo lateral (`Y = 211,8..220,2`, `Z = 651..665 mm`).
   - **Orientación sin error (autocentrado)**: tal como se ve en la imagen superior, la cara trasera en chaflán de `FP08` **asienta directamente contra la esquina trasera a 45° del bolsillo de `F03`**, dejando la boca del inserto M3 mirando hacia fuera y alineada con el hueco lateral del morro.
   - Aplica CA medio en las caras superior, inferior y trasera de `FP08` (nunca en la rosca) y empújalo hasta hacer tope firme contra la esquina a 45°.
3. **Pegar `FP09` dentro de los conos laterales de `F04`**:
   - Presenta cada refuerzo cónico **`FP09`** (IZQ y DER) por el interior de la pared lateral de **`F04`**, con su cara cónica apoyando al ras contra el cono avellanado interior de `F04` y su cara plana mirando hacia dentro (hacia `FP08`).
   - **Truco para alineación 100 % coaxial**: antes de que cure el CA, presenta **`F04`** en seco sobre **`F03`** y rosca suavemente el **tornillo M3 × 16–18 mm** pasando desde fuera por `F04 → FP09 → FP08` *(sin apretar fuerte ni manchar de CA el tornillo ni la junta `F03–F04`!)*. Así `FP09` queda pegado a `F04` exactamente coaxial con el tornillo y con `FP08`. Una vez curado el CA, desenrosca los 2 tornillos y separa `F04` para terminar de montar el interior del morro.

### 7.2 Pegado de las piezas interiores del morro `F04` (`FP10`, `FP12`, `FP13`, `FP15`) y conjunto DJI (`FP11`, `FP14`)

![Vista desde atrás del interior de F04 con FP10, FP12, FP13, FP11 y FP14](imagenes/06d_morro_interior_piezas_pla.png)

1. **Pestaña delantera (`FP15`) y orejeta trasera M2 (`FP12`) en el techo interior de `F04`**:
   - **`FP15`** se pega en el borde **delantero interior** de la ventana superior de `F04` (su labio inferior sujeta la punta delantera de la rejilla `FP11`).
   - **`FP12`** (bloque rectangular con taladro M2, visible arriba a la derecha en la imagen) se pega en el borde **trasero interior** de la misma ventana, centrado en `X`, con el orificio M2 coincidiendo con el agujero trasero de la rejilla **`FP11`**.
   - *Consejo*: presenta **`FP11`** en seco encima de `F04` con el tornillo M2 apuntado en `FP12` mientras pegas `FP12` y `FP15` por debajo para clavar el enrase de la rejilla al milímetro.
2. **Trineo FPV DJI unificado (`FP10`)**:
   - Fuera del morro, atornilla la **unidad DJI O4 Air Unit Pro** a los 4 agujeros de la base de **`FP10`** con **4× tornillos M2 × 6 mm** *(nunca más largos de 6 mm para no dañar la PCB de DJI)*, con las aletas de refrigeración hacia la ventana central de `FP10` y el conector de cámara hacia delante.
   - Atornilla la **cámara DJI** entre las dos paredes verticales frontales de **`FP10`** (eje inferior + ranura superior en arco para elegir el ángulo de inclinación).
   - Introduce el conjunto **`FP10`** por la boca trasera de **`F04`**, apóyalo centrado sobre el suelo plano interior del morro hasta que el frente de la cámara quede enrasado con la boca delantera, y pega la base de `FP10` al suelo de `F04` con CA (o velcro de perfil bajo si quieres extraer la unidad sin despegar).
3. **Tapa frontal aerodinámica (`FP13`)**:
   - Encaja **`FP13`** en la cara delantera de **`F04`** verificando que la lente de la cámara queda centrada y que las rendijas de ventilación superior/inferior quedan completamente despejadas, y pégala con CA.

![Vista delantera 3/4 del morro completo con FP13, FP10, FP15, FP11 y vainas FP14](imagenes/06_morro_fpv_dji.png)

4. **Rejilla superior (`FP11`) y vainas de antenas a 45° (`FP14A`, `FP14B`)**:
   - Introduce las 2 antenas DJI en las vainas **`FP14A`** (izq) y **`FP14B`** (der) aprovechando la ranura lateral para pasar el cable coaxial, y apoya ambas vainas en las escotaduras de la rejilla **`FP11`** (quedan inclinadas a 45° hacia atrás/arriba en V).
   - Engancha la punta delantera de **`FP11`** por debajo de **`FP15`** y cierra la parte trasera con **1× tornillo M2 × 6 mm** en la orejeta **`FP12`**.
5. **Cierre final del morro desmontable**:
   - Conecta el cable DJI hacia la Matek, desliza **`F04`** sobre el solape frontal de **`F03`** hasta hacer tope limpio y fija ambos lados con los **2× tornillos M3 × 16–18 mm** (`F04/FP09` → insertos M3 de `FP08`).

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

![Ensamblaje del winglet v3: macho de A02 entrando en base hembra abierta de A06, cuña AP07 tras el perno C02 y unión plana a 45° A06-A07 con 2 pines de carbono Ø2,3×12 mm](imagenes/09_winglets_a06_a07.png)

Repite para ambos lados (`IZQ` y `DER`), **con el elevón (`A04+A05`) ya presentado en el ala** para dejar el perno exterior `C02` atrapado en su bisagra:

1. **Pegar la cuña de refuerzo de bisagra (`AP07`) en `A06`**:
   - Por la base abierta de **`A06`** *(impresa obligatoriamente con `Bottom shell layers = 0`)*, desliza en seco la cuña de PLA **`AP07`** en el hueco trasero entre la vaina del perno `C02` y la costilla trasera hasta que quede **100 % a ras** con la base de `A06` (respetando la holgura de `0,60 mm` con `A05`). Pégala con una gota de CA en sus caras de contacto.
2. **Unir `A06` y `A07` a tope con los 2 pines de carbono (`Ø2,3 × 12 mm`)**:
   - Corta **2 pines de varilla de carbono `Ø2,3 × 12 mm`** (del mismo sobrante que `C02`) e introdúcelos en seco en los **2 pozos verticales `Ø2,50 mm`** de la base plana a 45° de **`A07`** (`7,0 mm` dentro de `A07`, dejando `5,0 mm` fuera).
   - Presenta **`A06`** sobre ambos pines y comprueba que las dos caras planas a 45° cierran completamente a tope (`0,00 mm` de rendija y borde de ataque/fuga totalmente enrasados). Pega los pines y toda la junta plana con CA medio.
3. **Encajar y pegar el winglet (`A06+A07`) sobre el macho de `A02` atrapando el perno `C02`**:
   - Comprueba que el **perno exterior `C02` (`Ø2,3 × 15 mm`)** del elevón `A05` sobresale recto hacia fuera en su eje de giro.
   - Presenta en seco el winglet montado (`A06+A07`), deslizando simultáneamente la **boca hembra abierta de `A06`** sobre el **macho hueco de `3,60 mm` de `A02`** (sin pletinas auxiliares) mientras introduces el perno `C02` en su taladro de `A06`.
   - Comprueba que el elevón gira libre **±35°** sin rozar ni con `A06` ni con `AP07`, y que la junta exterior `A02–A06` cierra limpia en todo el contorno.
   - Aplica CA medio **solo sobre el macho de `A02`** *(nunca cerca del taladro de `C02` para no pegar el perno de giro del elevón)* y desliza el winglet hasta hacer tope firme.

---

## 11. Verificación final antes del primer vuelo

1. **Centro de Gravedad (CG)**:
   - Con **todo montado** (batería, morro, DJI, tapa y hélice), el CG objetivo está entre **`Z = 494 y 500 mm`** (margen estático **4 % – 7 %** respecto al punto neutro `Z = 485,6 mm`; mide desde la unión `F01–F02` en `Z = 456 mm`: el CG debe quedar **`38 a 44 mm` por delante de la junta `F01–F02`**).
   - Desliza la batería hacia delante o hacia atrás sobre la bandeja **`FP17`** y fíjala con los 2 velcros hasta equilibrar en ese punto.
2. **Sentido de los elevones y recorridos** *(en INAV / emisora)*:
   - Palanca atrás (subir): **ambos elevones suben**.
   - Palanca derecha (alabear derecha): **elevón derecho sube, elevón izquierdo baja**.
   - Recorridos iniciales recomendados: `±12–15 mm` en borde de fuga con `25–30 %` de expo.
3. **Motor y hélice *pusher***:
   - Comprueba el sentido de giro del motor **sin hélice**.
   - Monta la hélice 6×4 en posición *pusher* (los números/letras de la pala mirando **hacia delante**, hacia la nariz del avión) y aprieta bien la tuerca autoblocante.
4. **Control de bloqueos**:
   - Verifica el cierre del pestillo **`FP07`** de la tapa, los 2 tornillos M3 del morro **`F04`**, los 4 tornillos M3 de las alas y los clips de la bandeja **`FP16`**.
5. **Configuración de INAV y autolanzamiento**: consulta [programacion_y_configuracion.md](programacion_y_configuracion.md).
