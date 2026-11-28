"""Tapa del servo v10 para el rebaje nuevo (65,75 x 61, R6, 0,8 de hondo siguiendo la piel, borde a 45 grados).
- Placa: el mismo rebaje de la receta, 0,15 mm mas pequeño por cada lado, asi queda enrasada con el intradós.
- Postes del servo: los dos de la tapa v9 (aprobada), movidos con el servo (+86 mm en x, misma y y z) y alargados
  hasta la placa nueva.
- 4 tornillos M2 en las posiciones nuevas: agujero de 2,2 con avellanado a 90 grados de 4,0.
- Los 2 agujeros de 2 mm de la v9 (sujecion del carenado del brazo), movidos igual.
Se construye en el documento activo (el limpio) en el componente 'Servo izq'."""
import adsk.core, adsk.fusion, importlib.util, math, os, traceback

D = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(D, 'tapa_servo.txt')
HOLG = 0.15
DX = 86.0                      # el servo de la v9 (x -447,2..-414,5) y el actual (x -361,2..-328,5)
SUBIR = 1.25                    # el servo se sube 1,5 mm: asi su base libra la placa (que sigue la piel) y arriba
                               # le quedan unos 0,3 mm hasta la piel del extradós (con 1,2 tocaba la placa, con 1,8 la piel)
EJE = (-360.3, 350.25, 3.5)    # eje de salida del servo: agujero de 7 mm en la tapa
RANURA = (-364.7, -355.9, 334.5, 377.5, 1.0)   # corte para el movimiento del brazo, como lo marco Feli (x, x, z, z, R)


def run():
    out = []
    try:
        s = importlib.util.spec_from_file_location('receta_ala', os.path.join(D, 'receta_ala.py'))
        r = importlib.util.module_from_spec(s)
        s.loader.exec_module(r)
        app = adsk.core.Application.get()
        cx = r.Ctx()
        tm = cx.tm
        INTER, DIFF, UNION = r.INTER, r.DIFF, r.UNION
        rx_r, rx_t, rz = r.REB
        # placa: capas del rebaje (cada una 0,1 de hondo, metida hacia dentro lo que baja: borde a 45) menos holgura
        placa = None
        n = 8
        for i in range(n):
            d0, d1 = r.REB_HONDO * i / n, r.REB_HONDO * (i + 1) / n
            capa = r.rrect(tm, rx_r - d0 - HOLG, rx_t + d0 + HOLG, r.CZ - rz + d0 + HOLG, r.CZ + rz - d0 - HOLG, r.REB_R - d0 - HOLG)
            banda = tm.copy(cx.H)
            tm.booleanOperation(banda, cx.Hs(d1), DIFF)
            tm.booleanOperation(capa, banda, INTER)
            placa = capa if placa is None else (tm.booleanOperation(placa, capa, UNION) and placa)
        out.append('placa: %.3f cm3' % placa.volume)
        # soportes del servo v12 (Feli, 07/11): uno por orejeta, pegado a su cara de atras (0,3 mm), con
        # contrafuerte a 45 hacia atras y la base ensanchada a 45 hacia fuera, y agujero para tornillo M2 en gota
        # (punta a 45 hacia arriba al imprimir la tapa con la cara de fuera abajo). La placa no cambia.
        agujeros = []
        src = [d for d in app.documents if d.name.startswith('Blue Bullet v3 v')][0]
        sdes = adsk.fusion.Design.cast(src.products.itemByProductType('DesignProductType'))
        k2 = 0.70710678
        X_OREJA, X_PILAR, X_PIE = -346.5 + 0.3, -341.7, -336.0
        Y_ALTO, Y_AGUJERO, R_TORN = 223.8, 220.51, 0.8   # agujero bajado 0,25 con el servo (Feli, 07/11)
        sobre = tm.copy(cx.H)                                    # dentro del ala y desde la placa hacia arriba
        tm.booleanOperation(sobre, cx.Hs(0.4), INTER)
        soportes = None
        giro_servo = adsk.core.Matrix3D.create()
        giro_servo.setToRotation(math.atan2(0.05, 1.0), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Point3D.create(-34.25, 21.975, 35.63))
        for (z0, z1, zh, lado) in ((339.3, 344.2, 342.38, -1), (368.4, 373.3, 370.34, 1)):
            zf = z0 - 6.0 if lado < 0 else z1 + 6.0
            s = r.box(tm, X_OREJA, X_PILAR, 205.0, Y_ALTO, z0, z1)                                         # pilar
            cf = r.box(tm, X_PILAR - 0.01, X_PIE, 205.0, Y_ALTO, z0, z1)                                   # contrafuerte
            tm.booleanOperation(cf, r.semiespacio(tm, (X_PILAR, 217.0, 0.0), (1.0, 1.0, 0.0)), INTER)
            pie = r.box(tm, X_OREJA, X_PIE, 205.0, Y_ALTO, min(z0, zf), max(z1, zf))                     # pie hacia fuera
            if lado < 0:
                tm.booleanOperation(pie, r.semiespacio(tm, (0.0, 216.0, z0), (0.0, 1.0, -1.0)), INTER)
            else:
                tm.booleanOperation(pie, r.semiespacio(tm, (0.0, 216.0, z1), (0.0, 1.0, 1.0)), INTER)
            tm.booleanOperation(pie, r.semiespacio(tm, (X_PILAR, 217.0, 0.0), (1.0, 1.0, 0.0)), INTER)
            tm.booleanOperation(s, cf, UNION)
            tm.booleanOperation(s, pie, UNION)
            agujero_y_soporte_girado = True
            gota = r.cil(tm, (X_OREJA - 1.0, Y_AGUJERO, zh), (X_PIE + 1.0, Y_AGUJERO, zh), R_TORN)
            tm.booleanOperation(gota, r.obox(tm, ((X_OREJA + X_PIE) / 2, Y_AGUJERO + R_TORN * k2, zh), (1, 0, 0), (0, k2, k2), 14.0, R_TORN, R_TORN), UNION)
            tm.booleanOperation(s, gota, DIFF)
            # el servo esta girado ~2,9 grados alrededor de x (sus caras laterales tienen normal (0, 0,05, -1)): el
            # soporte y su agujero se giran con el, alrededor del centro del servo, para quedar paralelos a sus orejetas
            tm.transform(s, giro_servo)
            tm.booleanOperation(s, tm.copy(sobre), INTER)
            soportes = s if soportes is None else (tm.booleanOperation(soportes, s, UNION) and soportes)
        tm.booleanOperation(placa, soportes, UNION)
        # tornillos: 2,2 pasante y avellanado de 4,0 a 90 grados desde la cara de fuera (intradós)
        for (x, z) in r.TORNILLOS:
            c = tm.copy(cx.H)
            tm.booleanOperation(c, r.box(tm, x - 0.05, x + 0.05, 190, 250, z - 0.05, z + 0.05), INTER)
            y0 = c.boundingBox.minPoint.y * 10                  # cara de fuera en ese punto
            tm.booleanOperation(placa, r.cil(tm, (x, 195.0, z), (x, 235.0, z), 1.1), DIFF)
            cono = tm.createCylinderOrCone(r.P(x / 10, (y0 - 1.0) / 10, z / 10), 0.30, r.P(x / 10, (y0 + 0.9) / 10, z / 10), 0.11)
            tm.booleanOperation(placa, cono, DIFF)
        tm.booleanOperation(placa, r.cil(tm, (EJE[0], 195.0, EJE[1]), (EJE[0], 235.0, EJE[1]), EJE[2]), DIFF)
        tm.booleanOperation(placa, r.rrect(tm, RANURA[1], RANURA[0], RANURA[2], RANURA[3], RANURA[4], 195.0, 235.0), DIFF)
        for (x, z, rr) in agujeros:
            tm.booleanOperation(placa, r.cil(tm, (x + DX, 195.0, z), (x + DX, 235.0, z), 1.0), DIFF)
        out.append('tapa: %.3f cm3, %d trozos' % (placa.volume, placa.lumps.count))
        # al componente del servo
        occ = [o for o in cx.root.occurrences if o.component.name == 'Servo izq'][0]
        comp = occ.component
        nombre = 'Tapa servo v14 (servo 0,25 mas cerca)'
        for f in list(comp.features.baseFeatures):
            if f.name == nombre or f.name.startswith('Tapa servo v10') or f.name.startswith('Tapa servo v11') or f.name.startswith('Tapa servo v12') or f.name.startswith('Tapa servo v13') or f.name.startswith('Tapa servo v14'):
                f.deleteMe()
        bf = comp.features.baseFeatures.add()
        bf.startEdit()
        comp.bRepBodies.add(placa, bf)
        bf.finishEdit()
        bf.name = nombre
        bf.bodies.item(0).name = nombre
        # el servo subido SUBIR mm (una sola vez: se marca en el nombre)
        sv = sdes.rootComponent.bRepBodies.itemByName('MAQ MG90S (ala completa v3)')      # del documento viejo
        if True:
            nb = r.mv(tm, tm.copy(sv), (0, SUBIR, 0))
            for f in list(comp.features.baseFeatures):
                if f.name == 'Servo izq':
                    f.deleteMe()
            fsv = comp.features.baseFeatures.add()
            fsv.startEdit()
            comp.bRepBodies.add(nb, fsv)
            fsv.finishEdit()
            fsv.name = 'Servo izq'
            fsv.bodies.item(0).name = 'MG90S (no se imprime, subido 1,25)'
        sv = comp.bRepBodies.itemByName('MG90S (no se imprime, subido 1,25)')
        ch = tm.copy(placa)
        tm.booleanOperation(ch, tm.copy(sv), INTER)
        out.append('choque tapa-servo: %.4f cm3' % ch.volume)
    except Exception:
        out.append(traceback.format_exc())
    open(LOG, 'w', encoding='utf-8').write('\n'.join(out))
