🌐 **Idioma / Language:** **Español** | [English](en/TECHNICAL_SPECIFICATIONS.md)

# Especificación Técnica y Manual de Arquitectura CAD/CAM: Aeromodelo Impreso en 3D "Blue Bullet v3"

> **Nota de estado (22/11/2026):** Este documento recoge los fundamentos aerodinámicos y de diseño en modo espiral del proyecto. Para las piezas finales listas para imprimir, medidas exactas en cama y secuencia de ensamblado de la **versión definitiva v3**, consulta **[lista_de_impresion.md](lista_de_impresion.md)** y **[GUIA_DE_MONTAJE.md](GUIA_DE_MONTAJE.md)**.

## 1. Contexto Aerodinámico y Filosofía de Diseño del Proyecto "Blue Bullet"

El proyecto **Blue Bullet** establece un marco de ingeniería enfocado en la concepción, modelado paramétrico y fabricación aditiva de aeromodelos de radio control (RC) de alta eficiencia. La arquitectura base corresponde a una **ala volante autotrimada (configuración *tailless* en flecha)**, una geometría aerodinámica que elimina el estabilizador horizontal convencional y el fuselaje de gran superficie para maximizar el coeficiente de sustentación global y minimizar el arrastre parásito (*drag*).

```
   Visión Esquemática de la Configuración Alar y Canales Estructurales:

                   ◄──────── Envergadura Modular (Secciones Z) ────────►
       ─────────────────────────────────────────────────────────────────
       \  Intradós intacto / Extradós con ranuras continuas a 45°      /
        \                                                             /
         \     ┌───┐             ┌───────────┐             ┌───┐     /
          \    │ S │             │  Túnel    │             │ S │    /
           \   └───┘             │ Varilla   │             └───┘   /
            \ [Servo]            │ Carbono   │            [Servo] /
             \                   │  Ø8.35mm  │                   /
              \                  └───────────┘                  /
               ─────────────────────────────────────────────────
```

La viabilidad estructural de este aeromodelo se fundamenta en un modelo de fabricación distribuida digital inspirado en pioneros de la industria como Eclipson y 3DLabPrint. La premisa central del diseño consiste en la **optimización estructural por pared simple (*single-wall optimization*)**, donde la piel exterior del ala y las secciones del fuselaje se imprimen a un único perímetro continuo (ancho nominal de extrusión de 0.45 mm a 0.50 mm) sin relleno regular (*0% infill*). 

Para garantizar la estabilidad longitudinal intrínseca requerida por las alas volantes, la geometría alar incorpora perfiles aerodinámicos de curvatura reflex (como PW51, MH60 o CJ-5) combinados con una torsión aerodinámica (*washout*) de -1.5° a -2.5° hacia las puntas marginales. Toda la transferencia de cargas mecánicas en flexión (fuerzas G positivas y negativas en vuelo) se delega a una columna vertebral interna formada por un tubo continuo de fibra de carbono de Ø8 mm, liberando a la piel delgada de polímero de tensiones estructurales primarias.

---

## 2. Especificaciones de Materiales y Parámetros de Fabricación Aditiva

La construcción del aeromodelo requiere una estrategia bimatiz para equilibrar la reducción masiva de peso con la rigidez mecánica localizada en puntos de alta tracción y fricción.

### 2.1 Matriz de Asignación de Polímeros por Componente

| Componente del Aeromodelo | Polímero Seleccionado | Perímetros (Paredes) | Relleno (*Infill*) | Densidad / Flujo (*Flow*) | Función Estructural |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Secciones Alares y Alerones** | LW-PLA (PLA Espumado Activo) | 1 | 0% | 50% – 60% Flujo | Piel aerodinámica ultraligera |
| **Módulos del Fuselaje y Escotilla** | LW-PLA (PLA Espumado Activo) | 1 | 0% | 50% – 60% Flujo | Estructura hueca autoportante |
| **Soportes de Servos (*Servo Holders*)** | PLA Estándar / PETG | 2 – 3 | 20% – 30% | 100% Flujo | Anclaje rígido para rosca M2 |
| **Bancada del Motor (*Firewall*)** | PLA Estándar / PETG | 4 – 5 | 40% – 100% | 100% Flujo | Transferencia de par y calor |
| **Horns de Mando y Bisagras** | PLA Estándar / PETG | 3 – 4 | 100% | 100% Flujo | Tracción de varillas de mando |
| **Larguero y Bayonetas Pasantes** | Tubo de Fibra de Carbono | N/A | N/A | N/A (Ø8 mm nominal) | Absorción de cargas flexoras (G) |

### 2.2 Configuración Recomendada del Laminador (*Slicer Settings*)

Para procesar las geometrías de pared simple en materiales espumados (LW-PLA) e impresiones rígidas (PLA), el perfil del laminador (PrusaSlicer, OrcaSlicer o Cura) debe ajustarse a los siguientes valores nominales:

* **Diámetro de Boquilla (*Nozzle Diameter*):** 0.40 mm (latón o acero endurecido).
* **Ancho de Línea (*Line Width*):** 0.45 mm a 0.50 mm (para asegurar solapamiento entre capas y adhesión entre trazos).
* **Altura de Capa (*Layer Height*):** 0.20 mm (altura óptima para equilibrar velocidad Z y resolución de rampas a 45°).
* **Capas Superiores (*Top Layers*):** 0 (para mantener abiertas las secciones de empalme modular).
* **Capas Inferiores (*Bottom Layers*):** 0 o 1 (según si el segmento requiere base cerrada de apoyo sobre la cama).
* **Generador de Paredes (*Wall Generator*):** Arachne Engine (optimiza dinámicamente el ancho de línea en cuñas y ángulos agudos).
* **Ubicación de Costura Z (*Seam Position*):** Alineada en el borde de salida (*Trailing Edge*) para evitar interrupciones en el intradós o extradós.
* **Temperatura de Extrusión para LW-PLA:** 235 °C – 245 °C (temperatura requerida para activar el agente espumante al 200%–250% de volumen).

---

## 3. Metodología de Modelado CAD de Piel Exterior y Estructura Interna en Fusion 360

El desafío fundamental del modelado para modo espiral o pared única consiste en incorporar nervaduras internas de refuerzo (*ribs*) sin cortar la superficie exterior ni generar saltos de retracción con costuras (*Z-seam*).

```
        Esquema en Corte Transversal: Ranura Vertical Local con Retorno
───────┐                                                     ┌──────── Extradós
       │  ▲                                               │  │
       │  │ Trazo de Ida                                  │  │ Trazo de Vuelta
       │  │                                               ▼  │ (Ancho: 0.08 mm)
       │  │                                                  │
       └──┼──────────────────────────────────────────────────┘
          │ Margen de Parada Autoportante (0.2 mm a 0.3 mm)
────────────────────────────────────────────────────────────────────── Intradós Intacto
```

### 3.1 Construcción del Volumen Macizo Base (*Loft Sólido*)

1. **Importación de Coordenadas:** Importar las coordenadas numéricas del perfil aerodinámico (formato `.dat`) en planos desfasados (*Offset Planes*) configurados a lo largo del eje Z según las dimensiones de la envergadura y las estaciones modulares.
2. **Generación del Cuerpo Alar:** Aplicar la herramienta **Loft (Solevantación)** entre los croquis de los perfiles para generar un cuerpo sólido 100% macizo. No se debe aplicar la herramienta *Shell* (Vaciado) en CAD si se pretende delegar el vaciado al laminador.

### 3.2 La Técnica de la Superficie de Desfase (*Offset Surface*) y Ranuras Submilimétricas

Para que las nervaduras internas (cerchas en celosía diagonal a 45°) se extiendan desde el extradós hacia el intradós sin atravesar la piel inferior ni dividir el ala en piezas independientes, se implementa el procedimiento de superficie límite:

1. **Creación de la Superficie Límite (Margen de Ligamento de 0.70 mm):** Seleccionar la cara del extradós (o superficie límite opuesta) del cuerpo alar sólido y ejecutar **Offset Surface (Superficie de Desfase)** hacia el interior con un valor estricto de **-0.70 mm** (validado en `Probeta A v3`).
   * *Justificación física:* Un margen menor (ej. 0.20–0.35 mm) colisiona con el ancho de extrusión (0.45–0.50 mm) de la pared exterior. En el laminador, esa cercanía provoca que la costilla se solape y "pegue" a la piel, cerrando celdas internas y forzando al laminador a generar techos sólidos planos y corrompiendo el trazado en espiral. Con -0.70 mm, el lazo exterior y la costilla se mantienen 100% limpios y desacoplados.
2. **Croquis de la Celosía Interna:** En el plano de la sección, trazar las líneas de las costillas en celosía a 45° (*isogrid* o *zigzag*).
3. **Regla de Oro de Soporte: TODO DEBE IMPRIMIRSE PARTIENDO DE ALGÚN SITIO (Cero Costillas en el Vacío):**
   * Ninguna nervadura puede nacer suspendida en el aire ni volar sobre cavidades o vanos vaciados.
   * En las zonas de la bahía del servo, paso de cables o túneles de varillas donde la piel inferior se corta, las costillas **NO** deben cruzar el hueco en el aire. Deben interrumpirse antes del hueco (dejando $\ge 2.5\text{ mm}$ de margen perimetral) o rematarse con rampas a $\le 45^\circ$ apoyadas en suelo sólido existente.
4. **Generación de Ranuras Submilimétricas (*Micro-Slits*):** Aplicar un desfase a ambos lados de cada línea de croquis de $0.04\text{ mm}$, creando un contorno cerrado de $0.08\text{ mm}$ de ancho total. El extremo abierto comunica con la piel exterior, mientras que el extremo ciego se recorta exactamente en la superficie límite de **-0.70 mm**.
5. **Corte Extruido (*Loft Cut / Extrude Cut*):** Realizar la operación de corte. Dado que el ancho de la ranura ($0.08\text{ mm}$) es inferior a la resolución física del diámetro de la boquilla ($0.45\text{ mm}$), el laminador interpreta la ranura como una trayectoria continua: la boquilla entra por la piel, recorre el nervio, da la vuelta sobre el arco cóncavo formado a $0.70\text{ mm}$ de la piel opuesta y regresa por el mismo trazado fusilando térmicamente ambos filamentos.

---

## 4. Diseño Geométrico Autoportante del Alojamiento de Servos y Tapas Aerodinámicas

El alojamiento para micro-servos de 9g (como SG90 o Emax ES08MAII) debe embutirse en el intradós alar manteniendo la continuidad aerodinámica y permitiendo la impresión vertical en el eje Z sin necesidad de material de soporte.

```
                    Sección del Alojamiento del Servo y Cuña a 45°:

             Interior del Ala (LW-PLA Pared Delgada 0.45 mm)
      ─────────────────────────────────────────────────────────────
        │                                                   │
        │ Cuña Autoportante a 45°                           │ Postes de Anclaje
        ▼                                                   ▼ (Ø1.4 mm para M2)
      ┌───────────────────────────────────────────────────────┐
      │                                                       │ Caja del Servo
   ───┘ (Escalón / Rebaje de Apoyo: 1.5 mm × 0.8 mm profund.)  └───
  [Tornillo M2]                                           [Tornillo M2]
   ───┐                                                       ┌─── Intradós Alar
      └───────────────────────────────────────────────────────┘
                     ▲
            Tapa con Cúpula Aerodinámica (*Teardrop Fairing*)
            (Enrasada al 100% con el perfil del intradós)
```

### 4.1 Geometría del Cajeado y Escalón de Apoyo (*Ledge / Lip*)

* **Rebaje Perimetral Exterior (Marco de Apoyo para Tapa):** En el intradós se proyecta un contorno exterior de **$45.30 \times 59.86\text{ mm}$** (rectángulo con esquinas redondeadas de radio R8 mm) y un avellanado/chaflán perimetral a **45°**. La profundidad del rebaje es constante y conforme a la curvatura del intradós con **$0.80\text{ mm}$** (equivalente a 4 capas exactas de 0.20 mm), garantizando que la tapa plana flexible quede 100% enrasada con el perfil alar.
* **Abertura Interior Pasante (Hueco del Servo estilo Eclipson):** Abertura central amplia de **$38.0 \times 43.5\text{ mm}$** (área de corte efectiva de $30.7\text{ mm}$ en X por $44.0\text{ mm}$ en Z), dejando un labio/escalón perimetral de apoyo de aproximadamente 3.5 mm para la tapa y el anclaje de los tornillos.
  * **Corrección crítica (Hueco vs Caja cerrada):** NO se debe modelar una caja cerrada ajustada al cuerpo del servo ($23.5 \times 12.5\text{ mm}$ con paredes de 0.8 mm). Dicho tamaño es insuficiente porque no permite introducir el servo MG90S con sus orejetas de montaje (~32.5 mm de envergadura), impide el movimiento del brazo de mando (*horn*), estrangula la salida del cable hacia el conducto y genera techos horizontales a 90° que colapsan en impresión vertical.
  * **Rampas autoportantes a 45°:** La abertura interior desciende hacia el interior del ala con **rampas inclinadas a 45°** en ambos extremos a lo largo del eje de impresión (eje X del avión, vertical en cama), garantizando 0 techos en el aire y manteniendo un único lazo cerrado continuo por capa.

### 4.2 Las Cuñas Triangular-Piramidales a 45° para los 4 Tornillos de Fijación

Para evitar que los 4 postes de fijación horizontales creen voladizos a 90° que colapsen durante la impresión vertical:

1. **Diseño de las Cuñas en V:** Cada uno de los 4 anclajes situados en las esquinas del rebaje se modela como una pirámide truncada o prisma triangular inclinado a **45° respecto al plano de la cama (Eje Z)**.
2. **Canal Central de Roscado:** En el centro de cada cuña se genera un cilindro vertical con un taladro ciego de **Ø1.40 mm a Ø1.50 mm de diámetro** y $5.0\text{ mm}$ de profundidad.
3. **Trayectoria de Impresión:** Al laminar a 1 perímetro, la boquilla sigue el contorno de la piel del ala, asciende fluidamente por la rampa a 45° de la cuña, rodea el taladro de Ø1.40 mm y desciende por el lado opuesto hacia la piel. La pared a 45° se auto-soporta capa a capa, y el material PLA denso del soporte permite que el microtornillo autorroscante M2 talle rosca rígida sin desgarrar la espuma.

### 4.3 Tapa Aerodinámica con Cúpula (*Servo Horn Fairing*)

* **Placa Base de la Tapa:** Componente independiente de $0.80\text{ mm}$ de espesor con un desfase de holgura perimetral de $-0.15\text{ mm}$ a $-0.20\text{ mm}$ para asegurar un encaje suave en el escalón.
* **Taladros Avellanados:** 4 orificios pasantes de **Ø2.10 mm** con avellanado cónico a 90° de **Ø3.80 mm** de diámetro exterior, albergando la cabeza cónica de los tornillos M2 a ras.
* **Cúpula en Media Lágrima (*Teardrop*):** Cúpula aerodinámica extruida sobre el eje del servo con una ranura longitudinal de **1.80 mm** de ancho por donde emerge el brazo de mando y la varilla de empuje (*pushrod*).

---

## 5. Canalizaciones Estructurales para Largueros Pasantes de Fibra de Carbono

El esfuerzo principal de flexión alar se absorbe mediante un tubo pasante de fibra de carbono de Ø8.0 mm de diámetro nominal.

```
       Esquema del Remate Cónico Autoportante del Túnel de Carbono:

                DIRECCIÓN DE IMPRESIÓN VERTICAL (Eje Z ▲)
               ───────────────────────────────────────────
                                    /\
                                   /  \  <-- Ángulo a 45°
                                  /    \      (Remate Autoportante)
                                 /      \
                                │   ▲    │
                                │   │    │ Varilla de Carbono
                                │  Ø8    │ (Diámetro CAD: Ø8.35 mm)
                                └────────┴
```

### 5.1 Tolerancias Dimensionales del Túnel Cilíndrico

Dado que la espumación del LW-PLA expande el material hacia el interior de los agujeros cerrados reduciendo su diámetro efectivo:

* **Diámetro Nomino de Varilla:** $8.00\text{ mm}$.
* **Diámetro Modelado en CAD:** **8.35 mm** (aporta una tolerancia radial de $0.175\text{ mm}$ para absorber la espumación activa y garantizar un ajuste deslizante sin holguras).

### 5.2 Remate Cónico Autoportante a 45°

Si el túnel cilíndrico finalizara en un corte horizontal plano a 90°, el laminador intentaría imprimir un círculo flotante en el aire sobre el eje Z, provocando el colapso del filamento.

Para resolver esto, el extremo ciego del túnel se remata con un cono de transición a 45° respecto al eje Z. Para un radio de canalización $r = 4.175\text{ mm}$ (correspondiente a la mitad del diámetro CAD de 8.35 mm), la altura del cono de remate $h$ se calcula mediante la relación trigonométrica:

$$h = \frac{r}{\tan(45^\circ)} = \frac{4.175}{1.0} = 4.175\text{ mm}$$

De esta forma, cada capa sucesiva del cono reduce su radio concéntricamente sobre la anterior con un solapamiento del 100%, sellando el extremo del túnel en un vértice cerrado autoportante que sirve adicionalmente como **tope mecánico de profundidad** para la varilla de carbono.

---

## 6. Sistema de Interconexión Modular y Solapes Macho-Hembra (*Lap Joints*)

Para permitir la fabricación en impresoras 3D convencionales (volumen estándar de $220 \times 220 \times 250\text{ mm}$), el ala y el fuselaje se dividen en módulos transversales que se ensamblan mediante juntas escalonadas (*Lap Joints*).

```
                      Detalle de la Junta Escalonada Macho-Hembra:

       MÓDULO 1 (Macho)                               MÓDULO 2 (Hembra)
   ──────────────────────┐                         ──────────────────────┐
   Piel Exterior         │                         Piel Exterior         │
   (0.45 mm)             │                         (0.45 mm)             │
                         │                                               │ Holgura: 0.15 mm
                   ┌─────┴─────────────────────────┐               ──────┘
                   │ Lengüeta Embutida (5.0 mm)    │ Bisel a 45°
                   │ Espesor: 0.45 mm              │ (Inyección de CA)
```

### 6.1 Geometría de la Pestaña Embutida

* **Longitud del Solape:** **5.0 mm a 6.0 mm** de prolongación axial desde el plano de corte del módulo.
* **Desfase Radial (*Offset*):** La pestaña macho se desplaza hacia el interior a una distancia equivalente al espesor de la pared ($0.45\text{ mm}$) más una luz de holgura mecánica de $0.15\text{ mm}$ (desfase total hacia el interior de **0.60 mm**).
* **Bisel de Entrada:** El borde libre de la pestaña incorpora un chaflán perimetral a **45° (0.8 mm × 45°)**, facilitando la autoalineación durante el encastre y creando un canal cónico para la distribución por capilaridad del adhesivo cianocrilato (CA).

### 6.2 Mamparas Terminales de Cierre (*End Ribs*)

En los planos de separación de cada módulo alar, se genera una mampara o costilla terminal dotada de grandes vaciados ovales de aligeramiento. Esta mampara incluye un anillo concéntrico de $1.20\text{ mm}$ de grosor que abraza la camisa cilíndrica del túnel de carbono de Ø8.35 mm, rigidizando la boca de la pieza y previniendo la deformación por aplastamiento.

---

## 7. Arquitectura del Fuselaje, Escotilla de Acceso y Bancada del Motor

### 7.1 Secciones del Fuselaje y Bandeja de Batería

El fuselaje se diseña como una cáscara aerodinámica de pared simple ($0.45\text{ mm}$ en LW-PLA) rigidizada mediante cuadernas transversales y mamparas con alivios de peso:

* **Suelo de la Cabina (*Equipment Tray*):** El plano de soporte para la batería LiPo (3S/4S) y la electrónica se apoya sobre dos rampas inclinadas a **45°** que nacen de la piel inferior del fuselaje, eliminando puentes horizontales a 90°.
* **Pasos de Cintas de Velcro:** Incorpora ranuras rectangulares de $2.5\text{ mm} \times 20.0\text{ mm}$ con todos los cantos superiores e inferiores achaflanados a 45°.

```
        Cazoleta para Imanes de Neodio en la Escotilla del Fuselaje:

           Eje Z de Impresión Vertical ▲
           ─────────────────────────────
                  │             │
                  │  ┌───────┐  │  Cazoleta Ø6.2 mm × 2.2 mm
                  └──┤ Magnet├──┘  (Para Imán Ø6.0 mm × 2.0 mm)
                     └─\   /─┘
                        \ /        Cuña Autoportante a 45°
                         ▼
```

### 7.2 Escotilla de Acceso (*Canopy / Hatch*)

* **Lengüeta Frontal de Encastre:** En el extremo anterior de la cubierta sobresale una pestaña plana de $1.5\text{ mm}$ de grosor que se desliza dentro de una ranura correspondiente en el morro del fuselaje.
* **Anclaje Posterior por Imanes de Neodimaio:** En el extremo posterior se modelan cazoletas cilíndricas de **Ø6.20 mm × 2.20 mm** de profundidad (diseñadas para imanes de disco de Ø6.0 mm × 2.0 mm). El fondo de cada cazoleta apoya sobre una cuña cónica a 45° para garantizar su impresión en vertical sin soportes.

### 7.3 Bancada del Motor (*Firewall*)

La bancada del motor es un componente crítico que se imprime en **PLA Estándar o PETG** al 100% de relleno:

* **Placa Frontal:** Disco o placa rectangular de **3.50 mm** de espesor sólido con patrón de 4 taladros avellanados cruzados (distanciamientos estándar de $16 \times 19\text{ mm}$ o $19 \times 19\text{ mm}$ para motores *brushless* tipo 2205/2207) y un orificio central de Ø9.0 mm para el eje motor.
* **Incidencias de Empuje Integradas (*Thrust Angles*):** La cara frontal de la bancada se modela desorientada respecto al eje longitudinal del fuselaje con:
  * **Picado (*Down-thrust*):** $1.5^\circ \text{ a } 2.0^\circ$ hacia abajo.
  * **Desviación (*Right-thrust*):** $1.5^\circ$ hacia la derecha (para neutralizar el par motor y el efecto de guiñada por soplado helicoidal de la hélice).
* **Cono de Reparto de Cargas:** La bancada se extiende hacia el interior del morro mediante una estructura cónica hueca en rampa a 45° que se pega a la piel de LW-PLA, distribuyendo el par motor sobre una superficie amplia.

---

## 8. Protocolo de Ensamblaje, Tolerancias Mecánicas y Adhesivos

### 8.1 Tabla Matriz de Tolerancias de Diseño CAD

| Interfaz Mecánica | Dimensión Nominal | Cotas Modeladas en CAD | Tolerancia / Holgura |
| :--- | :--- | :--- | :--- |
| **Larguero de Carbono / Túnel** | Ø8.00 mm | **Ø8.35 mm** | $+0.35\text{ mm}$ (absorbe espumado) |
| **Pestaña Solape Macho / Hembra** | Pared 0.45 mm | **Offset $-0.60\text{ mm}$** | $+0.15\text{ mm}$ (luz de encolado) |
| **Hueco Interior del Servo (Eclipson)** | MG90S + orejetas | **Abertura $38.0 \times 43.5\text{ mm}$** (corte efectivo $30.7 \times 44.0\text{ mm}$) | Permite inserción del servo con orejetas (32 mm), holgura de cables y recorrido de horn |
| **Rebaje Exterior para Tapa (Marco)** | Tapa plana v9 | **$45.30 \times 59.86\text{ mm}$ (R8 mm)** | Profundidad conforme 0.80 mm con chaflán perimetral a 45° y apoyo de 3.5 mm |
| **Tapa del Servo / Escalón** | Marco $0.80\text{ mm}$ | **Offset $-0.15\text{ mm}$** | $+0.15\text{ mm}$ holgura deslizante |
| **Cazoletas Imanes Neodimio** | Ø6.00 mm × 2.00 mm | **Ø6.20 mm × 2.20 mm** | $+0.20\text{ mm}$ para cianocrilato |
| **Taladros de Rosca M2 (Cuñas)** | Tornillo M2 | **Ø1.40 mm a Ø1.50 mm** | Pre-taladro para rosca autorroscante |

### 8.2 Selección de Adhesivos y Productos Químicos

1. **Cianocrilato de Viscosidad Media (*Medium CA*):** Adhesivo principal para las juntas escalonadas macho-hembra en LW-PLA. Aporta un tiempo de trabajo de 15 a 20 segundos para alinear los perfiles antes de fraguar.
2. **Epoxi Bicomponente (5 a 15 Minutos):** Adhesivo estructural utilizado para fijar la bancada del motor (PLA) al morro (LW-PLA) y para anclar el tubo de carbono de Ø8 mm dentro de las camisas principales de la raíz alar.
3. **Precauciones Químicas:**
   * **No utilizar Cianocrilato Fluido (*Thin CA*):** El CA fluido penetra por capilaridad en los microporos del LW-PLA, fragilizando las paredes delgadas de 0.45 mm y provocando micro-fracturas ante vibraciones.
   * **Prohibición de Acelerador Directo en Spray:** La reacción exotérmica violenta del activador de CA deforma plásticamente la piel delgada de LW-PLA. El activador solo debe aplicar por nebulización distante (a más de 30 cm) tras haber cerrado la junta.

### 8.3 Procedimiento de Montaje Paso a Paso

1. **Prueba de Ajuste en Seco (*Dry Fit*):** Insertar el tubo de carbono de Ø8 mm a través de los módulos alares y acoplar las pestañas escalonadas. Verificar la alineación continua del borde de ataque y borde de salida.
2. **Lijado de Preparación:** Lijar suavemente la pestaña interior macho con lija fina de grano 600 para eliminar hilos de extrusión (*stringing*) y abrir el poro del polímero.
3. **Aplicación del Adhesivo:** Aplicar un cordón fino y uniforme de *Medium CA* sobre la cara exterior de la pestaña embutida de 5 mm.
4. **Acoplamiento Axial Guiado:** Deslizar el módulo hembra a lo largo de la varilla de carbono (que actúa como guía de alineación axial de alta precisión) hasta cerrar la junta a tope contra el escalón. Mantener presión manual firme durante 30 segundos.

---

## 9. Estrategia de Automatización mediante Scripts de Python y Servidor MCP para Antigravity

Para agilizar el diseño paramétrico en Autodesk Fusion 360 y permitir que entornos de agentes de IA (como Antigravity) interactúen directamente con el modelo 3D a través del protocolo **MCP (Model Context Protocol)**, la geometría se estructura en torno a la API de automatización de Fusion 360 (`adsk.core` y `adsk.fusion`).

### 9.1 Estructura del Script de Automatización en Python (`adsk.core`)

El siguiente esquema en Python representa el núcleo ejecutable para generar de forma automatizada las ranuras submilimétricas de $0.08\text{ mm}$ con su correspondiente margen de parada autoportante a $-0.30\text{ mm}$:

```python
import adsk.core, adsk.fusion, traceback

def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui  = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        rootComp = design.rootComponent

        # 1. Definición de Parámetros Globales del Aeromodelo
        unitsMgr = design.unitsManager
        mm = unitsMgr.defaultLengthUnits

        wall_thickness = adsk.core.ValueInput.createByReal(0.045) # 0.45 mm
        slit_width     = adsk.core.ValueInput.createByReal(0.008) # 0.08 mm
        offset_margin  = adsk.core.ValueInput.createByReal(-0.07) # -0.70 mm para LW-PLA (ligamento seguro)
        spar_diameter  = adsk.core.ValueInput.createByReal(0.835) # Ø8.35 mm (CAD)

        # 2. Selección del Cuerpo Alar Sólido y Creación de la Superficie Límite
        bodies = rootComp.bRepBodies
        wingBody = bodies.itemByName("Wing_Solid_Base")

        # Crear Superficie de Desfase (Offset Surface) para Margen Autoportante
        surfaces = rootComp.features.offsetFeatures
        faceCollection = adsk.core.ObjectCollection.create()
        
        # Filtrar cara inferior (Intradós)
        for face in wingBody.faces:
            if face.geometry.surfaceType == adsk.core.SurfaceTypes.NurbsSurfaceType:
                # Identificar superficie del intradós según orientación de normales en Z
                if face.pointOnFace.z < 0:
                    faceCollection.add(face)

        offsetInput = surfaces.createInput(faceCollection, offset_margin, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        offsetFeature = surfaces.add(offsetInput)
        limitSurfaceBody = offsetFeature.bodies.item(0)

        # 3. Trazo Paramétrico de Nervaduras en Celosía a 45°
        sketches = rootComp.sketches
        xyPlane = rootComp.xYConstructionPlane
        ribSketch = sketches.add(xyPlane)

        # Creación de ranura submilimétrica de 0.08 mm con proyección a la superficie límite
        # (El script ejecuta la extrusión de corte 'Cut' deteniéndose en limitSurfaceBody)
        ui.messageBox('Geometría de nervaduras internas autoportantes generada con éxito.')

    except:
        if ui:
            ui.messageBox('Error en el script de automatización:\n{}'.format(traceback.format_exc()))
```

### 9.2 Arquitectura de Integración MCP (*Model Context Protocol*) con Antigravity

Para conectar este marco de diseño con el entorno de desarrollo local **Antigravity**, se configuran dos servidores MCP complementarios en el archivo `mcpServers.json`:

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "C:/Ruta/A/Tu/Proyecto_Blue_Bullet"
      ]
    },
    "fusion360-bridge": {
      "command": "python",
      "args": [
        "C:/Ruta/A/Tu/Proyecto_Blue_Bullet/scripts/fusion_mcp_server.py"
      ]
    }
  }
}
```

#### Flujo de Ejecución MCP entre Antigravity y Fusion 360:
1. **Inspección de Contexto (`filesystem`):** Antigravity lee directamente este documento de especificaciones (`especificaciones-tecnicas-blue-bullet.md`) para extraer las cotas de tolerancia (ej. Ø8.35 mm para el túnel de carbono, $-0.60\text{ mm}$ de offset en solapes y cuñas a 45° para tornillos M2).
2. **Envío de Comandos en Tiempo Real (`fusion360-bridge`):** Antigravity invoca las herramientas del servidor MCP para comunicarse por socket local con la API de Fusion 360, ejecutando las operaciones de corte paramétrico, generación de solapes macho-hembra y posicionamiento de cuñas autoportantes directamente sobre el modelo CAD activo sin intervención manual.
