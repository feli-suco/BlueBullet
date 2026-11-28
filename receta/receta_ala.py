"""Ala v3 de Blue Bullet: receta unica (docs/receta_ala.md).

Construye siempre todo desde el solido maestro, sin copiar geometria de versiones anteriores.
Uso desde Fusion: construir(caja_x=None) -> (tramo_raiz, tramo_punta) como cuerpos temporales.
caja_x = (x0, x1) recorta el ala a una probeta antes de los pasos caros (costillas).
"""
import math, os, time, adsk.core, adsk.fusion

P = adsk.core.Point3D.create
V = adsk.core.Vector3D.create
DIFF = adsk.fusion.BooleanTypes.DifferenceBooleanType
INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType
UNION = adsk.fusion.BooleanTypes.UnionBooleanType
D = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(D, 'receta_log.txt')

# ---------------------------------------------------------------- parametros (receta, seccion 2)
MAESTRO_OCC, MAESTRO = 'Ala v3 maestra', 'Ala v3 izq MH60'
X_RAIZ, X_PUNTA = -69.25, -561.6
PLACA_RAIZ = 2.5                                # R16 del fuselaje (Feli, 08/11): placa de PLA en la raiz, el tramo se acorta
LE_Z0, LE_PEND = 621.6, 0.5759                 # borde de ataque: z = 621.6 + 0.5759 (x + 69.25)
RAJA, RAJA_CUNA = 0.08, 0.05
LIG = 0.70                                      # costilla -> extradÃ³s
LIG_MACHO = 0.70                                # costilla -> piel del macho (con 0,35 el laminador partia el macho)
PASO_CAPA = 0.2
# union
X_CORTE, MACHO, MACHO_IN, CHAFLAN = -315.4, 5.5, 0.60, 0.8
# tubo principal (eliminado el tubo delantero de 6 mm en v3)
TUBO = dict(y=217.89, z=425.0, r=8.35 / 2, x_fin=-369.6)
VARILLA = None
APARTE = 1.5                                    # costillas a 1,5 mm del conducto
RODEO = 0.7                                     # las costillas rodean los tubos a 0,7 mm de su pared
# conducto del cable
C0, C1 = (-344.85, 220.7, 356.3), (-66.0, 217.2, 407.2)
CON_ANCHO, CON_ALTO = 10.0, 5.0
# hueco del servo
CX, CZ = -344.85, 356.3
AB_LARGO, AB_ANCHO = 38.25, 43.5                # abertura; hacia la punta acaba en V a 45 grados
PIEL_ARRIBA, LABIO = 0.85, 0.85
REB_HONDO, REB_R = 0.8, 6.0
REB = (CX + 21.125, CX - 44.625, 30.5)          # x raiz, x punta, semiancho en z
TORNILLOS = [(CX - 37.25, CZ - 26.0), (CX - 37.25, CZ + 26.0), (CX + 13.9, CZ - 26.0), (CX + 13.9, CZ + 26.0)]
TORN_D, TORN_HONDO = 1.45, 5.0
LABIO_RAIZ, EMBUDO = 2.5, 36.0
MARGEN_SERVO = 2.5
# costillas
COST_A0, COST_B0, COST_PASO = -228.33, -629.60, 40.0
COST_LE = 2.0
# elevon
ELEVON = ('Elevon mitad A v5 (interior)', 'Elevon mitad B v5 (exterior)', 'Clip central v9 (perno 2,5, PLA)')
PERNO_RAIZ = 'Perno raiz O3'
HOLGURA = 0.3
BISAGRA_A, BISAGRA_PEND = (-316.2, 323.2), 0.381    # borde delantero del elevon
MARGEN_BISAGRA = 2.5
# union con el winglet (v3, Feli 13/11): 2 pletinas planas de PLA (16 x 10 x 2,4 mm) en lugar de los pernos de 3 mm
PLETINAS_WL = (dict(y=219.3, z=300.0), dict(y=220.47, z=252.0))
WL_ANCHO_Z, WL_ALTO_Y, WL_HONDO = 10.3, 2.6, 8.3
R_GIRO_ELEVON = 1.25                            # varilla carbono 2,30 mm -> agujero de giro libre 2,50 mm (R=1,25)


# ---------------------------------------------------------------- utilidades
def box(tm, x0, x1, y0=190.0, y1=250.0, z0=150.0, z1=700.0):
    c = P((x0 + x1) / 20, (y0 + y1) / 20, (z0 + z1) / 20)
    return tm.createBox(adsk.core.OrientedBoundingBox3D.create(c, V(1, 0, 0), V(0, 1, 0), abs(x1 - x0) / 10, abs(y1 - y0) / 10, abs(z1 - z0) / 10))


def obox(tm, c, ax, ay, lx, ly, lz):
    return tm.createBox(adsk.core.OrientedBoundingBox3D.create(P(c[0] / 10, c[1] / 10, c[2] / 10), V(*ax), V(*ay), lx / 10, ly / 10, lz / 10))


def mv(tm, b, v):
    m = adsk.core.Matrix3D.create()
    m.translation = V(v[0] / 10, v[1] / 10, v[2] / 10)
    tm.transform(b, m)
    return b


def cil(tm, a, b, r):
    return tm.createCylinderOrCone(P(a[0] / 10, a[1] / 10, a[2] / 10), r / 10, P(b[0] / 10, b[1] / 10, b[2] / 10), r / 10)


def semiespacio(tm, punto, normal, lejos=400.0):
    """todo lo que queda detras del plano (lado contrario a la normal)"""
    k = math.sqrt(sum(q * q for q in normal))
    n = tuple(q / k for q in normal)
    ref = (0.0, 0.0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0)
    a = (n[1] * ref[2] - n[2] * ref[1], n[2] * ref[0] - n[0] * ref[2], n[0] * ref[1] - n[1] * ref[0])   # n x ref
    ka = math.sqrt(sum(q * q for q in a))
    a = tuple(q / ka for q in a)
    c = tuple(punto[i] - n[i] * lejos for i in range(3))
    return obox(tm, c, n, a, 2 * lejos, 3000.0, 3000.0)


def rrect(tm, x0, x1, z0, z1, r, y0=190.0, y1=250.0):
    b = box(tm, x0 - r, x1 + r, y0, y1, z0, z1)
    tm.booleanOperation(b, box(tm, x0, x1, y0, y1, z0 + r, z1 - r), UNION)
    for xc in (x0 - r, x1 + r):
        for zc in (z0 + r, z1 - r):
            tm.booleanOperation(b, cil(tm, (xc, y0, zc), (xc, y1, zc), r), UNION)
    return b


def lerp(a, b, t):
    return a + (b - a) * t


def linea_conducto(x):
    f = (x - C0[0]) / (C1[0] - C0[0])
    return lerp(C0[1], C1[1], f), lerp(C0[2], C1[2], f)


def z_bisagra(x):
    return BISAGRA_A[1] + BISAGRA_PEND * (x - BISAGRA_A[0])


class Ctx:
    def __init__(self):
        self.app = adsk.core.Application.get()
        self.des = adsk.fusion.Design.cast(self.app.activeProduct)
        self.root = self.des.rootComponent
        self.tm = adsk.fusion.TemporaryBRepManager.get()
        occ = [o for o in self.root.occurrences if o.name.startswith(MAESTRO_OCC)][0]
        self.H = [b for b in occ.bRepBodies if b.name.startswith(MAESTRO)][0]
        self.log = []
        self.t0 = time.time()

    def say(self, s):
        self.log.append('%5.0f s  %s' % (time.time() - self.t0, s))
        open(LOG, 'w', encoding='utf-8').write('\n'.join(self.log))

    def Hs(self, dy):
        """el ala desplazada en y: Hs(+t) = al menos t por encima del intradÃ³s, Hs(-t) = t por debajo del extradÃ³s"""
        return mv(self.tm, self.tm.copy(self.H), (0, dy, 0))

    def techo(self, t):
        """lo que queda a t mm o mas del extradós medidos en perpendicular a la piel (no en vertical): el ala movida
        t mm hacia abajo y en abanico hacia delante y hacia atras. Donde la piel cae (nariz del borde de ataque),
        0,7 en vertical son solo 0,5 de verdad y el laminador parte el contorno (probeta 3, capa 130)."""
        if not hasattr(self, '_techo'):
            self._techo = {}
        if t not in self._techo:
            r = self.Hs(-t)
            for a in (25.0, 45.0, 60.0):
                c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
                for sg in (1.0, -1.0):
                    self.tm.booleanOperation(r, mv(self.tm, self.tm.copy(self.H), (0, -t * c, sg * t * s)), INTER)
            # junto al intradós no se recorta nada: las costillas siguen abiertas abajo
            banda = self.Hs(-t)
            self.tm.booleanOperation(banda, self.Hs(0.6), DIFF)
            self.tm.booleanOperation(r, banda, UNION)
            self._techo[t] = r
        return self.tm.copy(self._techo[t])

    def body(self, name):
        """cuerpo por nombre, en la raiz o en cualquier componente (en el documento limpio el elevon va en el suyo)"""
        b = self.root.bRepBodies.itemByName(name)
        if b is None:
            for o in self.root.allOccurrences:
                b = o.bRepBodies.itemByName(name)
                if b is not None:
                    break
        return b


# ---------------------------------------------------------------- elementos
def hueco_servo(cx, W):
    """R4: rebaje, abertura con V hacia la punta, piel de 0,85 encima, labio y embudo hacia el conducto, tornillos."""
    tm = cx.tm
    tope = cx.Hs(-PIEL_ARRIBA)
    rx_r, rx_t, rz = REB
    reb = None
    n = 8
    for i in range(n):                                       # rebaje de 0,8 siguiendo la piel, borde a 45 grados
        d0, d1 = REB_HONDO * i / n, REB_HONDO * (i + 1) / n
        capa = rrect(tm, rx_r - d0, rx_t + d0, CZ - rz + d0, CZ + rz - d0, REB_R - d0)
        banda = tm.copy(cx.H)
        tm.booleanOperation(banda, cx.Hs(d1), DIFF)
        tm.booleanOperation(capa, banda, INTER)
        reb = capa if reb is None else (tm.booleanOperation(reb, capa, UNION) and reb)
    tm.booleanOperation(W, reb, DIFF)
    ox_r, ox_t, oz = CX + AB_LARGO / 2, CX - AB_LARGO / 2, AB_ANCHO / 2
    # abertura de esquinas vivas: redondeadas, al pasar a la V las esquinas aparecerian de golpe
    corte = box(tm, ox_r, ox_t + 0.03, 190, 250, CZ - oz, CZ + oz)
    k = 0
    while oz - PASO_CAPA * (k + 1) > 0.3:                    # V a 45 grados, una capa por paso
        hw = oz - PASO_CAPA * (k + 0.5)
        tm.booleanOperation(corte, box(tm, ox_t - PASO_CAPA * k + 0.03, ox_t - PASO_CAPA * (k + 1), 190, 250, CZ - hw, CZ + hw), UNION)
        k += 1
    punta_v = ox_t - PASO_CAPA * k
    tm.booleanOperation(corte, tm.copy(tope), INTER)
    zona_raja = None
    col = box(tm, ox_r - 1.0, ox_r + LABIO_RAIZ, 190, 250, CZ - oz, CZ + oz)   # bajo el labio de la raiz
    tm.booleanOperation(col, tm.copy(tope), INTER)
    zona_raja = tm.copy(col)
    tm.booleanOperation(col, cx.Hs(REB_HONDO + LABIO), INTER)
    tm.booleanOperation(corte, col, UNION)
    xr = ox_r + LABIO_RAIZ
    nf = int(EMBUDO / PASO_CAPA)
    for i in range(nf):                                      # embudo hasta 1 mm dentro del ovalo del conducto
        xa, xb = xr + PASO_CAPA * i - 0.1, xr + PASO_CAPA * (i + 1)
        t = (i + 1) / nf
        yc, zc = linea_conducto(xb)
        zl, zh = lerp(CZ - oz, zc - CON_ANCHO / 2 + 1.0, t), lerp(CZ + oz, zc + CON_ANCHO / 2 - 1.0, t)
        yl, yh = lerp(205.0, yc - CON_ALTO / 2 + 1.0, t), lerp(235.0, yc + CON_ALTO / 2 - 1.0, t)
        c = box(tm, xa, xb, 190, yh, zl, zh)
        tm.booleanOperation(c, tm.copy(tope), INTER)
        tm.booleanOperation(zona_raja, c, UNION)
        cav = box(tm, xa, xb, yl, yh, zl, zh)
        tm.booleanOperation(cav, tm.copy(tope), INTER)
        tm.booleanOperation(cav, cx.Hs(REB_HONDO + LABIO), INTER)
        tm.booleanOperation(corte, cav, UNION)
    tm.booleanOperation(W, corte, DIFF)
    k2 = math.sqrt(0.5)
    for x, z in TORNILLOS:                                   # rombo (puntas arriba y abajo al imprimir) + cuna
        h = obox(tm, (x, 220.0, z), (k2, 0, k2), (0, 1, 0), TORN_D, 40.0, TORN_D)
        tm.booleanOperation(h, cx.Hs(REB_HONDO + TORN_HONDO), DIFF)
        tm.booleanOperation(W, h, DIFF)
        c = box(tm, x - 0.05, x + 0.05, 190, 250, z - 0.05, z + 0.05)
        tm.booleanOperation(c, tm.copy(cx.H), INTER)
        ylo = c.boundingBox.minPoint.y * 10
        yb, yt = ylo - 1.0, ylo + REB_HONDO + TORN_HONDO + 1.5
        s = (yt - yb) * math.sqrt(2.0)
        w = obox(tm, (x, yb, z), (k2, k2, 0), (-k2, k2, 0), s, s, RAJA_CUNA)
        tm.booleanOperation(w, box(tm, x - 15, x + 15, yb, yt + 1, z - 1, z + 1), INTER)
        tm.booleanOperation(W, w, DIFF)
    xf = xr + EMBUDO
    zona = box(tm, punta_v - MARGEN_SERVO, xf + MARGEN_SERVO, 190, 250, CZ - rz - MARGEN_SERVO, CZ + rz + MARGEN_SERVO)
    cx.say('hueco del servo: abertura x %.1f..%.1f (V hasta %.1f), embudo hasta x %.1f' % (ox_r, ox_t, punta_v, xf))
    return zona_raja, xf, zona


def vaina(cx, W, t):
    """R3: vaina con cono a 45 grados al final y raja al intradÃ³s; devuelve su zona sin costillas"""
    tm = cx.tm
    xe = t['x_fin'] - t['r']
    tm.booleanOperation(W, cil(tm, (X_RAIZ + 5, t['y'], t['z']), (t['x_fin'], t['y'], t['z']), t['r']), DIFF)
    tm.booleanOperation(W, tm.createCylinderOrCone(P(t['x_fin'] / 10 + 0.001, t['y'] / 10, t['z'] / 10), t['r'] / 10, P(xe / 10, t['y'] / 10, t['z'] / 10), 0.0005), DIFF)
    tm.booleanOperation(W, box(tm, X_RAIZ + 5, xe, 190, t['y'], t['z'] - RAJA / 2, t['z'] + RAJA / 2), DIFF)
    # alma (como Eclipson): una sola pared de tubo, y del tubo hacia arriba una raja hasta 0,7 mm del extradós, a lo
    # largo de todo el tubo y de su cono, asi el tubo queda colgado de las dos pieles y el cono se imprime apoyado
    alma = box(tm, X_RAIZ + 5, xe, t['y'], 250, t['z'] - RAJA / 2, t['z'] + RAJA / 2)
    tm.booleanOperation(alma, cx.techo(LIG), INTER)
    tm.booleanOperation(W, alma, DIFF)


def conducto(cx, W, xf, zona_raja):
    """R3: ovalo 10 x 5 recto desde el embudo a la raiz, con raja al intradÃ³s (tambiÃ©n la del embudo y el labio)"""
    tm = cx.tm
    ya, za = linea_conducto(xf - 3.0)
    a, b = (xf - 3.0, ya, za), C1
    L = math.sqrt(sum((b[i] - a[i]) ** 2 for i in range(3)))
    ex = tuple((b[i] - a[i]) / L for i in range(3))
    ez = (ex[2], 0.0, -ex[0])
    kz = math.hypot(ez[0], ez[2])
    ez = (ez[0] / kz, 0.0, ez[2] / kz)
    ey = (ez[1] * ex[2] - ez[2] * ex[1], ez[2] * ex[0] - ez[0] * ex[2], ez[0] * ex[1] - ez[1] * ex[0])
    if ey[1] < 0:
        ey = tuple(-q for q in ey)
    mid = tuple((a[i] + b[i]) / 2 for i in range(3))
    con = obox(tm, mid, ex, ey, L, CON_ALTO, CON_ANCHO - CON_ALTO)
    for s in (-1, 1):
        o = (CON_ANCHO - CON_ALTO) / 2 * s
        tm.booleanOperation(con, cil(tm, (a[0] + ez[0] * o, a[1], a[2] + ez[2] * o), (b[0] + ez[0] * o, b[1], b[2] + ez[2] * o), CON_ALTO / 2), UNION)
    tm.booleanOperation(W, con, DIFF)
    up = (-ex[1] * ex[0], 1.0 - ex[1] * ex[1], -ex[1] * ex[2])
    ku = math.sqrt(sum(q * q for q in up))
    up = tuple(q / ku for q in up)
    hs = mid[1] - 190.0
    tm.booleanOperation(W, obox(tm, tuple(mid[i] - up[i] * hs / 2 for i in range(3)), ex, up, L, hs, RAJA), DIFF)
    # alma (Feli, 06/11, como en el tubo): raja del conducto hacia arriba hasta 0,7 mm del extradós, asi queda
    # sujeto a las dos pieles
    ha = 250.0 - mid[1]
    alma = obox(tm, tuple(mid[i] + up[i] * ha / 2 for i in range(3)), ex, up, L, ha, RAJA)
    tm.booleanOperation(alma, cx.techo(LIG), INTER)
    tm.booleanOperation(W, alma, DIFF)
    # raja del labio y del embudo, por la linea del conducto
    ox_r = CX + AB_LARGO / 2
    y0, z0 = linea_conducto(ox_r - 1.0)
    y1, z1 = linea_conducto(xf + 1.0)
    Lf = math.hypot(xf + 2.0 - ox_r, z1 - z0)
    ef = ((xf + 2.0 - ox_r) / Lf, 0.0, (z1 - z0) / Lf)
    fs = obox(tm, ((ox_r - 1.0 + xf + 1.0) / 2, 220.0, (z0 + z1) / 2), ef, (0, 1, 0), Lf, 60.0, RAJA)
    tm.booleanOperation(fs, zona_raja, INTER)
    tm.booleanOperation(W, fs, DIFF)
    exh = (ex[0], 0.0, ex[2])
    kh = math.hypot(exh[0], exh[2])
    exh = (exh[0] / kh, 0.0, exh[2] / kh)
    return obox(tm, (mid[0], 220.0, mid[2]), exh, (0, 1, 0), L * kh, 60.0, CON_ANCHO + 2 * APARTE)


def pernos_winglet(cx, W):
    """v3: cajeras de las 2 pletinas planas de union del winglet en la punta (10,3 x 2,6 mm, 8,3 de hondo, techo a 45
    hacia dentro). Devuelve sus zonas sin costillas."""
    tm = cx.tm
    zonas_wl = []
    xs = X_PUNTA - 1.0
    xf = X_PUNTA + WL_HONDO
    hz = WL_ANCHO_Z / 2.0
    hy = WL_ALTO_Y / 2.0
    k2 = math.sqrt(0.5)
    for pw in PLETINAS_WL:
        y, z = pw['y'], pw['z']
        apex = (xf + hz, y, z)
        apex_al = (xf + hz, y + hy + 0.2, z)
        caj = box(tm, xs, xf, y - hy, y + hy, z - hz, z + hz)
        s = hz * math.sqrt(2.0)
        techo45 = obox(tm, (xf, y, z), (k2, 0, k2), (-k2, 0, k2), s, s, WL_ALTO_Y)
        tm.booleanOperation(techo45, box(tm, xf - 0.2, apex[0] + 1.0, y - hy, y + hy, z - hz, z + hz), INTER)
        tm.booleanOperation(caj, techo45, UNION)
        tm.booleanOperation(W, caj, DIFF)
        x1 = apex[0] + 16.0
        rj = box(tm, xs, x1, 190.0, y, z - RAJA / 2, z + RAJA / 2)
        tm.booleanOperation(rj, semiespacio(tm, apex_al, (1.0, 1.0, 0.0)), INTER)
        tm.booleanOperation(W, rj, DIFF)
        al = box(tm, xs, x1, y, 250.0, z - RAJA / 2, z + RAJA / 2)
        tm.booleanOperation(al, semiespacio(tm, apex_al, (1.0, 1.0, 0.0)), INTER)
        tm.booleanOperation(al, cx.techo(LIG), INTER)
        tm.booleanOperation(W, al, DIFF)
        zonas_wl.append(box(tm, xs, apex[0] + 2.5, 190.0, 250.0, z - hz - 2.0, z + hz + 2.0))
    cx.say('pletinas del winglet: %d cajeras de %.1f x %.1f, %.1f mm de hondo' % (len(zonas_wl), WL_ANCHO_Z, WL_ALTO_Y, WL_HONDO))
    return zonas_wl


def zona_elevon(cx):
    """parte de la punta por detras de la bisagra: ahi no hay costillas. El margen se cuenta desde lo mas adelantado
    del hueco del elevon (sus labios entran unos 3,8 mm por delante de la bisagra), no desde la bisagra: con el
    margen desde la bisagra una costilla corria paralela a 0,4 mm del labio y el laminador se saltaba la lengüeta
    del ala que entra en el elevon (probeta 3, capa 130)."""
    tm = cx.tm
    kl = math.sqrt(1.0 + BISAGRA_PEND ** 2)
    n = (-BISAGRA_PEND / kl, 0.0, 1.0 / kl)
    A = (BISAGRA_A[0], 220.0, BISAGRA_A[1])
    frente = 0.0
    for nm in ELEVON:                                  # lo que sobresale cada pieza por delante de la bisagra
        b = cx.body(nm)
        lo, hi = 0.0, 12.0
        for _ in range(12):
            s = (lo + hi) / 2
            q = (A[0] + n[0] * s, A[1], A[2] + n[2] * s)
            c = tm.copy(b)
            tm.booleanOperation(c, semiespacio(tm, q, tuple(-v for v in n)), INTER)
            if c.volume > 1e-7:
                lo = s
            else:
                hi = s
        frente = max(frente, hi)
    m = frente + HOLGURA + MARGEN_BISAGRA
    cx.say('zona del elevon: el hueco llega %.2f mm por delante de la bisagra, costillas a %.2f mm de ella' % (frente + HOLGURA, m))
    z = semiespacio(tm, (A[0] + n[0] * m, 220.0, A[2] + n[2] * m), n)
    tm.booleanOperation(z, box(tm, X_PUNTA - 5, X_CORTE + MACHO + 8.0), INTER)   # hasta pasado el perno del muñón
    return z


def costillas(cx, W, zonas, tubos=(), sube=-1.0, borde_ataque=True, cama_x=None):
    """R1: costillas a +-45 grados, del intradós a 0,7 mm del extradós, cortadas recto donde llegan a una zona
    sin costillas. Los tubos los cruzan sin tocarlos: los rodean con un arco a RODEO mm de su pared.
    borde_ataque=False: la zona del borde de ataque la pone quien llama (winglet)."""
    tm = cx.tm
    kl = math.sqrt(1.0 + LE_PEND ** 2)
    nle = (-LE_PEND / kl, 0.0, 1.0 / kl)
    zonas = list(zonas)
    if borde_ataque:
        zonas.append(semiespacio(tm, (X_RAIZ, 220.0, LE_Z0 - COST_LE), tuple(-q for q in nle)))
    Z = None
    for z in zonas:
        Z = tm.copy(z) if Z is None else (tm.booleanOperation(Z, z, UNION) and Z)
    hb = cx.H.boundingBox
    wb = W.boundingBox
    nr, na = 0, 0
    k = math.sqrt(0.5)
    # paso 1: cada costilla con su cuña de arranque (r0) y lo que la cuña le quita (wp)
    costs = []
    for nrm, d0 in (((k, 0.0, k), COST_A0), ((k, 0.0, -k), COST_B0)):
        region_nw = cx.techo(LIG)
        # solo donde hay ala (en y y z, con la caja de la pieza: con la caja fija de y 190..250 la punta del winglet,
        # que en su sistema de impresion queda mas arriba, se quedaba sin costillas)
        tm.booleanOperation(region_nw, box(tm, wb.minPoint.x * 10 - 1, wb.maxPoint.x * 10 + 1, wb.minPoint.y * 10 - 5, wb.maxPoint.y * 10 + 5, wb.minPoint.z * 10 - 5, wb.maxPoint.z * 10 + 5), INTER)
        tm.booleanOperation(region_nw, Z, DIFF)
        region = tm.copy(region_nw)
        # cuña (Feli, 06/11): donde la costilla empieza al subir la impresion junto a una zona sin costillas (servo,
        # conducto, bisagra, borde de ataque) nace en el intradós y sube a 45 grados dentro de su propio plano; donde
        # termina acaba plana. Es la zona movida t mm hacia donde avanza la costilla, quitando lo que queda a mas de
        # t mm del intradós. Los tubos no van aqui: los rodea el arco.
        av = (-k, 0.0, k) if nrm[2] > 0 else (-k, 0.0, -k)          # hacia donde avanza la costilla al subir (-x)
        if sube > 0:                                                # pieza que se imprime hacia +x (mitad B del elevon)
            av = tuple(-q for q in av)
        i = 1
        while 0.3 * i < 32.0:
            t = 0.3 * i + 0.0007 * (i % 5)
            for jj in (0.0, 0.0023, -0.0031):
                try:
                    c = mv(tm, tm.copy(Z), (av[0] * t + jj, jj, av[2] * t - jj))
                    tm.booleanOperation(c, cx.Hs(t + jj), INTER)
                    tm.booleanOperation(region, c, DIFF)
                    break
                except Exception:
                    pass
            i += 1
        for kk in range(-25, 26):
            d = d0 + COST_PASO * kk
            ccx, ccz = -315.0, 410.0
            off = d - (nrm[0] * ccx + nrm[2] * ccz)
            yc = (wb.minPoint.y + wb.maxPoint.y) * 5.0
            p0 = (ccx + nrm[0] * off, yc, ccz + nrm[2] * off)              # un punto del plano de la costilla
            # todo el alto de la pieza (antes 40 mm fijos alrededor de y 218: en el winglet las costillas se cortaban)
            s = obox(tm, p0, nrm, (0, 1, 0), RAJA, (wb.maxPoint.y - wb.minPoint.y) * 10 + 20.0, 1200.0)
            sb = s.boundingBox
            if sb.maxPoint.x < wb.minPoint.x or sb.minPoint.x > wb.maxPoint.x:
                continue
            for j in (0.0, 0.003, -0.004, 0.007):
                try:
                    sj = mv(tm, tm.copy(s), (nrm[0] * j, 0, nrm[2] * j))
                    r0 = tm.copy(sj)
                    tm.booleanOperation(r0, tm.copy(region), INTER)
                    wp = tm.copy(sj)
                    tm.booleanOperation(wp, tm.copy(region_nw), INTER)
                    if r0.volume > 0:
                        tm.booleanOperation(wp, tm.copy(r0), DIFF)
                    if r0.volume > 0 or wp.volume > 0:
                        costs.append(dict(nrm=nrm, d=d, p0=p0, j=j, r=r0, wp=wp))
                    break
                except Exception:
                    pass
    # paso 1b (Feli, 07/11, winglet): una costilla que nace en la cama no necesita cuña, porque ya empieza apoyada en
    # ella. Los trozos de costilla (costilla + lo que le quito la cuña) que tocan la cama se dejan enteros.
    nc = 0
    TOCA_CAMA = 1.3      # las costillas paran a 0,85 de la cara de la cama: empiezan sobre las capas macizas
    if cama_x is not None:
        for cf in costs:
            if cf['wp'].volume <= 0:
                continue
            full = tm.copy(cf['r']) if cf['r'].volume > 0 else None
            if full is None:
                full = tm.copy(cf['wp'])
            else:
                tm.booleanOperation(full, tm.copy(cf['wp']), UNION)
            cx.say('  costilla d %.1f: trozos con cuña, x max %s' % (cf['d'], ' '.join('%.2f' % (l.boundingBox.maxPoint.x * 10) for l in full.lumps)))
            for l in full.lumps:
                lb = l.boundingBox
                toca = (lb.maxPoint.x * 10 >= cama_x - TOCA_CAMA) if sube < 0 else (lb.minPoint.x * 10 <= cama_x + TOCA_CAMA)
                if toca:
                    lc = tm.copy(l)
                    if cf['r'].volume > 0:
                        tm.booleanOperation(cf['r'], lc, UNION)
                    else:
                        cf['r'] = lc
                    nc += 1
            w2 = tm.copy(cf['wp'])
            tm.booleanOperation(w2, tm.copy(cf['r']), DIFF)
            cf['wp'] = w2
        cx.say('costillas que nacen en la cama, sin cuña: %d trozos' % nc)
    # paso 2 (Feli, 06/11): si dentro de la cuña la costilla se cruza con una costilla de la otra familia que ya esta
    # ahi, no hace falta la cuña a partir del cruce: nace recta apoyada en ella
    nap = 0
    for cf in (costs if sube < 0 else []):                         # (el apoyo en el cruce, solo hacia -x)
        if cf['wp'].volume <= 0:
            continue
        for cg in costs:
            if cg['nrm'] == cf['nrm'] or cg['r'].volume <= 0:
                continue
            try:
                x_ = tm.copy(cf['wp'])
                tm.booleanOperation(x_, tm.copy(cg['r']), INTER)
                if x_.volume <= 1e-9:
                    continue
                # solo si la otra esta entera en el cruce (si ella tambien esta en cuña ahi, no sirve de apoyo)
                if cg['wp'].volume > 0:
                    y_ = tm.copy(cf['wp'])
                    tm.booleanOperation(y_, tm.copy(cg['wp']), INTER)
                    if y_.volume > 1e-9:
                        continue
                # las dos costillas se cruzan en una linea vertical, en la capa x_c: en esa capa la costilla coincide con
                # la otra y desde ahi (capas de mas arriba, x < x_c) va entera
                x_c = (cf['d'] + cg['d']) / (2.0 * k)
                z_c = ((cf['d'] - cg['d']) if cf['nrm'][2] > 0 else (cg['d'] - cf['d'])) / (2.0 * k)
                # la otra tiene que estar ya entera en las capas de justo debajo del cruce (si no, no hay apoyo)
                caja = box(tm, x_c + 0.15, x_c + 1.0, 190, 250, z_c - 1.5, z_c + 1.5)
                g_ = tm.copy(cg['r'])
                tm.booleanOperation(g_, caja, INTER)
                f_ = tm.copy(cf['r'])
                tm.booleanOperation(f_, tm.copy(cf['wp']), UNION)
                tm.booleanOperation(f_, box(tm, x_c - 1.0, x_c + 1.0, 190, 250, z_c - 1.5, z_c + 1.5), INTER)
                if g_.volume <= 0 or f_.volume <= 0:
                    continue
                if (g_.boundingBox.maxPoint.y - g_.boundingBox.minPoint.y) < (f_.boundingBox.maxPoint.y - f_.boundingBox.minPoint.y) - 0.05:
                    continue
                rec = tm.copy(cf['wp'])
                tm.booleanOperation(rec, box(tm, x_c - 600.0, x_c), INTER)
                # solo el trozo de cuña que empieza en el cruce (la misma costilla puede tener otras cuñas mas arriba)
                pegados = [tm.copy(l) for l in rec.lumps if l.boundingBox.maxPoint.x * 10 >= x_c - 0.3]
                if not pegados:
                    continue
                rec = pegados[0]
                for l in pegados[1:]:
                    tm.booleanOperation(rec, l, UNION)
                if rec.volume > 0:
                    rb = rec.boundingBox
                    cx.say('  apoyo en cruce x_c %.1f z_c %.1f: restaura x %.1f..%.1f z %.1f..%.1f' % (x_c, z_c, rb.minPoint.x * 10, rb.maxPoint.x * 10, rb.minPoint.z * 10, rb.maxPoint.z * 10))
                    tm.booleanOperation(cf['r'], rec, UNION)
                    nap += 1
            except Exception:
                pass
    # paso 3: tubos (arco) y quitar las costillas del ala
    fallos = []
    for cf in costs:
        r, nrm, d, p0, j = cf['r'], cf['nrm'], cf['d'], cf['p0'], cf['j']
        if r.volume <= 0:
            continue
        try:
            for t in tubos:
                # la costilla no toca el tubo: dentro de RODEO mm de su pared se quita y la une un arco
                # concentrico por el lado corto (el que no contiene el eje en esa capa), pegado al tubo
                R = t['r'] + RODEO
                g = d / k + (-t['z'] if nrm[2] > 0 else t['z'])       # capa en que la costilla pasa por el eje
                # en las capas en que pasa por el eje (+-0,35 mm) coincide con el alma: ahi sigue recta por ella
                W_ = 0.35
                lo, hi = t.get('x_lo', t['x_fin']), t.get('x_hi', X_RAIZ + 5.0)   # tramo de x que ocupa el tubo
                for xa_, xb_ in ((lo, g - W_), (g + W_, hi)):
                    xa_, xb_ = max(xa_, lo), min(xb_, hi)   # nunca mas alla del final del tubo (dejaba costillas cortadas)
                    if xa_ < xb_:
                        tm.booleanOperation(r, cil(tm, (xb_, t['y'], t['z']), (xa_, t['y'], t['z']), R), DIFF)
                for xa_, xb_, sgn in ((g - R, g - W_, 1.0), (g + W_, g + R, -1.0)):
                    xa_, xb_ = max(xa_, lo), min(xb_, hi)
                    if xa_ >= xb_:
                        continue
                    lado = -sgn                       # semiespacio por el lado del plano sin el eje
                    arco = cil(tm, (xa_, t['y'], t['z']), (xb_, t['y'], t['z']), R + RAJA / 2)
                    tm.booleanOperation(arco, cil(tm, (xa_ - 1, t['y'], t['z']), (xb_ + 1, t['y'], t['z']), R - RAJA / 2), DIFF)
                    tm.booleanOperation(arco, semiespacio(tm, mv_p(p0, nrm, j), tuple(lado * q for q in nrm)), INTER)
                    tm.booleanOperation(arco, cx.techo(LIG), INTER)
                    if arco.volume > 0:
                        tm.booleanOperation(r, arco, UNION)
                        na += 1
            if r.volume > 0:
                tm.booleanOperation(W, r, DIFF)
                nr += 1
        except Exception as e:
            fallos.append(str(e)[:60])
    cx.say('costillas: %d trozos de costilla, %d con volumen quitados, %d rodeos de tubo, %d apoyadas en otra en vez de cuña, fallos: %s' % (len(costs), nr, na, nap, fallos))


def mv_p(p, n, j):
    return tuple(p[i] + n[i] * j for i in range(3))

def inset(tm, body, d):
    r = tm.copy(body)
    if d <= 0:
        return r
    k = d * math.sqrt(0.5)
    for v in ((0, d, 0), (0, -d, 0), (0, 0, d), (0, 0, -d), (0, k, k), (0, k, -k), (0, -k, k), (0, -k, -k)):
        tm.booleanOperation(r, mv(tm, tm.copy(body), v), INTER)
    return r


def tramos(cx, W):
    """R2: tramo raiz con hembra de piel lisa; tramo punta con macho (las costillas lo cruzan a 0,35 de su piel)"""
    tm = cx.tm

    def parte(b, x0, x1):
        t = tm.copy(b)
        tm.booleanOperation(t, box(tm, x0, x1), INTER)
        return t

    raiz = parte(W, X_CORTE + MACHO, X_RAIZ - PLACA_RAIZ)
    tm.booleanOperation(raiz, parte(cx.H, X_CORTE, X_CORTE + MACHO), UNION)
    punta = parte(W, X_PUNTA - 1, X_CORTE - MACHO_IN)
    losa = parte(cx.H, X_CORTE - MACHO_IN - 0.5, X_CORTE + MACHO + 0.5)
    huecos = tm.copy(losa)
    tm.booleanOperation(huecos, parte(W, X_CORTE - MACHO_IN - 0.5, X_CORTE + MACHO + 0.5), DIFF)
    n = 6
    esc = [(X_CORTE - MACHO_IN * (i + 1) / n, X_CORTE - MACHO_IN * i / n, MACHO_IN * (1.0 - i / n)) for i in range(n)]
    esc.append((X_CORTE, X_CORTE + MACHO - CHAFLAN, MACHO_IN))
    esc += [(X_CORTE + MACHO - CHAFLAN + CHAFLAN * i / 4, X_CORTE + MACHO - CHAFLAN + CHAFLAN * (i + 1) / 4, MACHO_IN + CHAFLAN * (i + 0.5) / 4) for i in range(4)]
    for xa, xb, d in esc:
        s = inset(tm, losa, d)
        tm.booleanOperation(s, box(tm, xa, xb), INTER)
        h = tm.copy(huecos)
        tm.booleanOperation(h, mv(tm, tm.copy(losa), (0, -(d + LIG_MACHO), 0)), INTER)
        tm.booleanOperation(h, box(tm, xa - 0.001, xb + 0.001), INTER)
        if h.volume > 0:
            tm.booleanOperation(s, h, DIFF)
        tm.booleanOperation(punta, s, UNION)
    cx.say('tramos: raiz %.1f cm3, punta con macho %.1f cm3' % (raiz.volume, punta.volume))
    return raiz, punta


def elevon(cx, raiz, punta):
    """R5: en el tramo punta, hueco = elevon + clip + 0,3 mm y todo lo de detras de la bisagra hasta la cama (sin
    muñón). En el tramo raiz, el muñón: agujero del perno de la raiz (3 mm + 0,1 por lado), que empieza en cono a
    45 grados, con raja al intradós."""
    tm = cx.tm
    k = HOLGURA
    kd = HOLGURA * math.sqrt(1.0 / 3.0)
    dirs = [(k, 0, 0), (-k, 0, 0), (0, k, 0), (0, -k, 0), (0, 0, k), (0, 0, -k)]
    dirs += [(sx * kd, sy * kd, sz * kd) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    hueco = None
    for nm in ELEVON:
        b = cx.body(nm)
        for v in [(0, 0, 0)] + dirs:
            for j in (1.0, 1.013, 0.987, 1.029):              # si el nucleo falla con una copia, se mueve un pelo
                try:
                    c = mv(tm, tm.copy(b), tuple(q * j for q in v))
                    if hueco is None:
                        hueco = c
                    else:
                        tm.booleanOperation(hueco, c, UNION)
                    break
                except Exception:
                    pass
    xA = cx.body(ELEVON[0]).boundingBox.maxPoint.x * 10
    xs = xA + HOLGURA
    kl = math.sqrt(1.0 + BISAGRA_PEND ** 2)
    nb = (-BISAGRA_PEND / kl, 0.0, 1.0 / kl)
    detras = semiespacio(tm, (BISAGRA_A[0], 220.0, BISAGRA_A[1]), nb)
    # la ranura delante de la bisagra (nariz del elevon + holgura) empieza a 45 grados en la raiz del elevon
    delante = tm.copy(hueco)
    tm.booleanOperation(delante, semiespacio(tm, (BISAGRA_A[0], 220.0, BISAGRA_A[1]), tuple(-q for q in nb)), INTER)
    tm.booleanOperation(delante, semiespacio(tm, (xs, 220.0, z_bisagra(xs)), (1.0, 0.0, 1.0)), INTER)
    # todo lo de detras del borde delantero del elevon, de la punta hasta la cama del tramo punta: sin muñón, y sin
    # la tira de borde de fuga que el elevon (algo mas corto) dejaria suelta
    tm.booleanOperation(detras, box(tm, X_PUNTA - 5, X_CORTE + MACHO + 1.0), INTER)
    tm.booleanOperation(detras, delante, UNION)
    tm.booleanOperation(punta, detras, DIFF)
    # muñón en el tramo raiz
    pb = cx.body(PERNO_RAIZ)
    cyl = [f.geometry for f in pb.faces if isinstance(f.geometry, adsk.core.Cylinder)][0]
    o = (cyl.origin.x * 10, cyl.origin.y * 10, cyl.origin.z * 10)
    a = (cyl.axis.x, cyl.axis.y, cyl.axis.z)
    if a[0] < 0:
        a = tuple(-q for q in a)                          # hacia la raiz
    def p(s):
        return tuple(o[i] + a[i] * s for i in range(3))
    s_top = (X_CORTE - 1.0 - o[0]) / a[0]                 # sale por el extremo del tramo raiz
    s_fin = (pb.boundingBox.maxPoint.x * 10 + 0.3 - o[0]) / a[0]
    r = R_GIRO_ELEVON
    tm.booleanOperation(raiz, cil(tm, p(s_top), p(s_fin), r), DIFF)
    tm.booleanOperation(raiz, tm.createCylinderOrCone(P(*[q / 10 for q in p(s_fin - 0.001)]), r / 10, P(*[q / 10 for q in p(s_fin + r)]), 0.0005), DIFF)
    # raja: empieza 4 mm antes de la punta del cono, creciendo desde el intradós a 45 grados (no aparece de golpe)
    apex = p(s_fin + r)
    m0, m1 = p(s_top), p(s_fin + r + 4.0 / a[0])
    mid = tuple((m0[i] + m1[i]) / 2 for i in range(3))
    ah = (a[0], 0.0, a[2])
    kh = math.hypot(ah[0], ah[2])
    ah = (ah[0] / kh, 0.0, ah[2] / kh)
    L = math.dist(m0, m1) * kh
    hs = mid[1] - 190.0
    rj = obox(tm, (mid[0], (190.0 + mid[1]) / 2, mid[2]), ah, (0, 1, 0), L, hs, RAJA)
    tm.booleanOperation(rj, semiespacio(tm, apex, (1.0, 1.0, 0.0)), INTER)
    tm.booleanOperation(raiz, rj, DIFF)
    # alma (Feli, 06/11): del agujero hacia arriba hasta 0,7 mm del extradós, tambien en su cono, empezando a 45
    # grados como la raja de abajo
    ha = 250.0 - mid[1]
    al = obox(tm, (mid[0], (250.0 + mid[1]) / 2, mid[2]), ah, (0, 1, 0), L, ha, RAJA)
    tm.booleanOperation(al, semiespacio(tm, apex, (1.0, 1.0, 0.0)), INTER)   # nace en el vertice y sube a 45
    tm.booleanOperation(al, cx.techo(LIG), INTER)
    tm.booleanOperation(raiz, al, DIFF)
    cx.say('elevon: hueco con %.1f mm de holgura hasta la cama; muñón con perno en el tramo raiz' % HOLGURA)
    return raiz, punta

# ---------------------------------------------------------------- receta completa
def construir(caja_x=None):
    cx = Ctx()
    tm = cx.tm
    W = tm.copy(cx.H)
    if caja_x:
        tm.booleanOperation(W, box(tm, caja_x[0], caja_x[1]), INTER)
    cx.say('ala maciza: %.1f cm3' % W.volume)
    zona_raja, xf, z_servo = hueco_servo(cx, W)
    z_tubo = vaina(cx, W, TUBO)
    if VARILLA is not None:
        vaina(cx, W, VARILLA)
    z_con = conducto(cx, W, xf, zona_raja)
    z_wl = pernos_winglet(cx, W)
    cx.say('vainas y conducto hechos')
    tubos_lista = (TUBO,) + ((VARILLA,) if VARILLA is not None else ())
    costillas(cx, W, [z_servo, z_con, zona_elevon(cx)] + z_wl, tubos=tubos_lista)
    raiz, punta = tramos(cx, W)
    raiz, punta = elevon(cx, raiz, punta)
    for nm, b in (('raiz', raiz), ('punta', punta)):
        # astillas sin volumen que quedan entre la raja de la costilla y el alma del tubo donde la costilla pasa por
        # el eje (menos de 0,05 mm3): se quita su caja, que solo ensancha la raja unas centesimas
        for _ in range(3):
            chicos = [l.boundingBox for l in b.lumps if l.volume < 1e-4]
            if not chicos:
                break
            for bb in chicos:
                tm.booleanOperation(b, tm.createBox(adsk.core.OrientedBoundingBox3D.create(
                    adsk.core.Point3D.create((bb.minPoint.x + bb.maxPoint.x) / 2, (bb.minPoint.y + bb.maxPoint.y) / 2, (bb.minPoint.z + bb.maxPoint.z) / 2),
                    adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
                    bb.maxPoint.x - bb.minPoint.x + 0.0004, bb.maxPoint.y - bb.minPoint.y + 0.0004, bb.maxPoint.z - bb.minPoint.z + 0.0004)), DIFF)
            cx.say('tramo %s: quitadas %d astillas sin volumen' % (nm, len(chicos)))
        cx.say('tramo %s: %d trozos, %.1f cm3' % (nm, b.lumps.count, b.volume))
    return cx, raiz, punta


def guardar(cx, raiz, punta, etiqueta):
    """los dos tramos como cuerpos de una funcion base nueva (la anterior con la misma etiqueta se borra)"""
    root = cx.root
    nombre = 'Receta ala ' + etiqueta
    for f in list(root.features.baseFeatures):
        if f.name == nombre:
            f.deleteMe()
    bf = root.features.baseFeatures.add()
    bf.startEdit()
    root.bRepBodies.add(raiz, bf)
    root.bRepBodies.add(punta, bf)
    bf.finishEdit()
    bf.name = nombre
    bf.bodies.item(0).name = 'Tramo raiz (%s)' % etiqueta
    bf.bodies.item(1).name = 'Tramo punta (%s)' % etiqueta
    cx.say('guardado como %s' % nombre)
    return bf.bodies.item(0).name, bf.bodies.item(1).name
