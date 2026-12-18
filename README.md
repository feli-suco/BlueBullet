🌐 **Idioma / Language:** **Español** | [English](README.en.md)

# Blue Bullet v3

[![Licencia: CC BY-NC-ND 4.0](https://img.shields.io/badge/Licencia-CC%20BY--NC--ND%204.0-lightgrey.svg)](LICENSE)

Ala volante FPV impresa en 3D con empuje trasero (*pusher*), **alas y morro desmontables**, diseñada para impresión continua en **modo espiral (LW-PLA, 0 % relleno, sin soportes ni modificadores)** y vídeo digital DJI.

![Blue Bullet v3 completo](docs/imagenes/00_avion_completo_iso.png)

---

## Especificaciones principales

| Parámetro | Valor |
|---|---|
| **Envergadura** | `1.205 mm` con winglets (`1.078 mm` sin winglets) |
| **Longitud fuselaje** | `412 mm` (`Z = 332 → 744 mm`) |
| **Perfil alar** | `MH60` (autotrimado para ala volante, borde de fuga reforzado `1,15 mm`) |
| **Superficie alar** | `~22 dm²` · **MAC**: `209,6 mm` · **CG objetivo**: `Z = 494–500 mm` (`32,5–38,5 mm` delante de la junta exterior `F01–F02`) |
| **Impresora / Laminador** | Anycubic Kobra 3 (`0,4 mm`) · Anycubic Slicer Next / OrcaSlicer |
| **Materiales** | **LW-PLA** (estructura espiral 0 % relleno), **PLA** (auxiliares/bandejas/tapas), **PETG** (bancada motor), **TPU** (soporte GPS) |
| **Motor y hélice** | Axisflying Bando 2207.5 1860 KV · Hélice 6×4 (*pusher*) |
| **Variador (ESC)** | BLHeli 50 A |
| **Controladora / Firmware** | Matek F405-Wing V2 · INAV |
| **Vídeo FPV** | DJI O4 Air Unit Pro + cámara + 2 antenas |
| **Receptor / GPS** | GEPRC ELRS GemX C3 (915 MHz + 2.4 GHz) · GEPRC GEP-M10-DQ |
| **Servos** | 2× MG90S (en tapas desmontables `AP05`) |
| **Batería** | LiPo 4S 1500 mAh (`77 × 40,5 × 34,5 mm`, ~183 g) |
| **Larguero principal** | Tubo de carbono Ø8 mm continuo (`Z = 425 mm`) |

---

## Documentación del proyecto

- **[Guía de Montaje paso a paso (con imágenes)](docs/GUIA_DE_MONTAJE.md)** — Lista de tornillería/insertos/carbono y secuencia completa de montaje de morro a cola.
- **[Lista de Impresión y Ajustes](docs/lista_de_impresion.md)** — Inventario completo de todos los STLs definitivos, medidas en cama y perfiles de laminación.
- **[Datos de Diseño y CG](docs/datos_de_diseno.md)** — Sistema de coordenadas, geometría, reparto en `Z`, centro de gravedad y margen estático.
- **[Tabla de Pesos](docs/pesos.md)** — Pesos reales y estimados de la versión v3 y efecto en el equilibrio.
- **[Programación y Configuración (INAV / EdgeTX)](docs/programacion_y_configuracion.md)** — Configuración real `INAV 8.0.1` ([respaldo `diff all`](docs/inav_diff_all_v3.txt)), puertos, modos y seguridades.
- **[Guía de Lanzamiento, Vuelo y Aterrizaje](docs/guia_de_vuelo.md)** — Checklist pre-vuelo, chuleta de interruptores, lanzamiento con `NAV LAUNCH`, aterrizaje en LW-PLA y ajustes tras el primer vuelo.
- **[Arquitectura y Recetas CAD](docs/especificaciones_tecnicas_blue_bullet.md)** · [Receta del ala](docs/receta_ala.md) · [Arquitectura fuselaje v3](docs/fuselaje_v3_plan.md)

---

## Estructura de carpetas

```text
Blue Bullet/
├── README.md                             Resumen general del proyecto (español)
├── README.en.md                          Project overview (English)
├── CAMBIOS.md                            Historial de versiones hasta v3 definitiva
├── Blue Bullet slicer project.3mf        Proyecto de laminación (Anycubic Slicer Next)
├── STL_DEFINITIVO_v3/                    Todos los STLs listos para imprimir (Z = 0 en cama)
│   ├── 01. FUSELAJE/
│   │   ├── 01A. Estructura Fuselaje (LW-PLA)/               F01 – F05
│   │   └── 01B. Piezas Auxiliares Fuselaje (PETG y PLA)/    FP01 – FP21 (incl. anillos morro FP20-FP21, TPU GPS y camisa FP19)
│   └── 02. ALAS, ELEVONES Y WINGLETS/
│       ├── 02A. Estructura Alas y Superficies (LW-PLA costillado)/  A01, A02, A04 – A07
│       └── 02B. Piezas Auxiliares Alas (PLA)/               AP01, AP02, AP04 – AP07
├── docs/                                 Guía de montaje, impresión, diseño, pesos e INAV (ES)
│   ├── en/                               Documentación completa en inglés (EN)
│   └── imagenes/                         Renders paso a paso del montaje v3 (compartidos ES/EN)
└── receta/                               Scripts paramétricos definitivos en Python (Fusion 360)
```

> **Diseño maestro en Fusion 360**: documento `Blue Bullet v3 limpio` → ensamblaje definitivo **`00. BLUE BULLET v3 - DEFINITIVO`**.

---

## Licencia

**© 2026 [feli-suco](https://github.com/feli-suco)** — Este proyecto se distribuye bajo la licencia **[Creative Commons Atribución-NoComercial-SinObraDerivada 4.0 Internacional (CC BY-NC-ND 4.0)](LICENSE)**.

- **Permitido:** descargar, imprimir y montar el aeromodelo para **uso personal y no comercial**, y compartir el enlace al repositorio original citando la autoría (`feli-suco`).
- **No permitido sin autorización previa por escrito:**
  - La **venta o explotación comercial** tanto de los archivos digitales (`STL`, `3MF`, scripts CAD `receta/`, documentación o renders) como de las **piezas, kits o aviones impresos físicamente** en cualquier plataforma (Etsy, Cults3D, Wallapop, eBay, tiendas, etc.).
  - La **redistribución de versiones modificadas o derivadas** del diseño.

Consulta el texto legal completo en [LICENSE](LICENSE).
