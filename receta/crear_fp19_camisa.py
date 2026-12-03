import adsk.core, adsk.fusion, os, math

def run(_context):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()

    XC = 38.38
    X_RAIZ_IZQ = -66.75
    X_RAIZ_DER = 2.0 * XC - X_RAIZ_IZQ   # 143.51
    Z_JUNTA = 461.50
    HALF_H = 5.50
    Z0 = Z_JUNTA - HALF_H                # 456.00 (5.5 mm dentro de F01)
    Z1 = Z_JUNTA + HALF_H                # 467.00 (5.5 mm dentro de F02)
    INS_OUT = 0.60                       # 0.15 mm holgura real frente a piel 0.45 mm de F01 y F02
    WALL = 1.00                          # 1.00 mm pared maciza PLA (2 paredes solidas, ~5.1 g, muy rigida!)
    INS_IN = INS_OUT + WALL              # 1.60 mm
    K = math.sqrt(0.5)

    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF  = adsk.fusion.BooleanTypes.DifferenceBooleanType
    INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

    def P(x, y, z): return adsk.core.Point3D.create(x / 10.0, y / 10.0, z / 10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def obox(c, ax, ay, lx, ly, lz):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P(*c), V(*ax), V(*ay), lx / 10.0, ly / 10.0, lz / 10.0
        ))
    def box(x0, x1, y0, y1, z0, z1):
        return obox(((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0),
                    (1, 0, 0), (0, 1, 0), abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
    def mv(b, dx, dy, dz):
        m = adsk.core.Matrix3D.create()
        m.translation = V(dx / 10.0, dy / 10.0, dz / 10.0)
        tm.transform(b, m)
        return b
    def b_op(target, tool, op):
        for j in (0.0, 0.0011, -0.0017, 0.0029):
            try:
                t_copy = tm.copy(tool)
                if j: mv(t_copy, j, j, j)
                r = tm.copy(target)
                tm.booleanOperation(r, t_copy, op)
                return r
            except Exception:
                pass
        tm.booleanOperation(target, tool, op)
        return target
    def inset_xy8(b, d):
        r = tm.copy(b)
        k = d * K
        for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d), (k, k), (-k, k), (k, -k), (-k, -k)):
            r = b_op(r, mv(tm.copy(b), dx, dy, 0), INTER)
        return r

    print("1. Construyendo camisa machihembrada FP19 (PLA, 1.00 mm pared, Z=456.0..467.0)...")
    occ_m = root.occurrences.itemByName('Fuselaje v3 maestro:1')
    F = tm.copy(occ_m.component.bRepBodies.itemByName('Fuselaje v3 macizo'))
    tm.booleanOperation(F, box(X_RAIZ_IZQ, X_RAIZ_DER, 150.0, 300.0, Z0 - 2.0, Z1 + 2.0), INTER)

    ext = inset_xy8(F, INS_OUT)
    inn = inset_xy8(F, INS_IN)
    camisa = b_op(ext, inn, DIFF)
    tm.booleanOperation(camisa, box(-100.0, 180.0, 150.0, 300.0, Z0, Z1), INTER)

    # Abertura superior coincidente con hueco de tapa F05 / mensulas F02 (X = [-0.50, +77.26], Y >= 234.0)
    # Deja 0.88 mm libres al escalon lateral de tapa de F02 (X=0.38/76.38) y 4.0 mm bajo el nicho FP05 de F01 (Y=238.0)!
    top_open = box(XC - 38.88, XC + 38.88, 234.0, 270.0, Z0 - 1.0, Z1 + 1.0)
    tm.booleanOperation(camisa, top_open, DIFF)

    bb = camisa.boundingBox
    print(f"   FP19 generada: vol={camisa.volume:.3f} cm3 (~{camisa.volume*1.24:.1f} g PLA), caras={camisa.faces.count}, lumps={camisa.lumps.count}")
    print(f"   BBox Fusion: X=[{bb.minPoint.x*10:.2f},{bb.maxPoint.x*10:.2f}] Y=[{bb.minPoint.y*10:.2f},{bb.maxPoint.y*10:.2f}] Z=[{bb.minPoint.z*10:.2f},{bb.maxPoint.z*10:.2f}]")
    if camisa.lumps.count != 1:
        raise AssertionError(f"ERROR FP19 lumps={camisa.lumps.count}")

    # Colocar en 00. BLUE BULLET v3 - DEFINITIVO / 01. FUSELAJE / 01B. Piezas Auxiliares
    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_fus = [c for c in occ_top.childOccurrences if '01. FUSELAJE' in c.component.name][0]
    occ_pla = [c for c in occ_fus.childOccurrences if '01B.' in c.component.name][0]
    for c in list(occ_pla.childOccurrences):
        if c.component.name.startswith('FP19.'):
            c.deleteMe()
    nc = occ_pla.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    nc.component.name = 'FP19. Camisa machihembrada F01-F02 (PLA)'
    bf = nc.component.features.baseFeatures.add()
    bf.startEdit()
    nb = nc.component.bRepBodies.add(tm.copy(camisa), bf)
    nb.name = 'FP19 Camisa machihembrada F01-F02 PLA'
    bf.finishEdit()

    # Exportar STL apoyado plano en Z=456.0 (det=+1, sin voltear: Z=456.0 -> Z_stl=0)
    bc = tm.copy(camisa)
    bb2 = bc.boundingBox
    mv(bc, -(bb2.minPoint.x + bb2.maxPoint.x) * 5.0, -(bb2.minPoint.y + bb2.maxPoint.y) * 5.0, -bb2.minPoint.z * 10.0)
    bb3 = bc.boundingBox
    print(f"   FP19 en cama (mm): {(bb3.maxPoint.x-bb3.minPoint.x)*10:.2f} x {(bb3.maxPoint.y-bb3.minPoint.y)*10:.2f} x {(bb3.maxPoint.z-bb3.minPoint.z)*10:.2f}")

    to = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    to.component.name = 'TEMP_EXP_FP19'
    bf2 = to.component.features.baseFeatures.add()
    bf2.startEdit(); to.component.bRepBodies.add(bc, bf2); bf2.finishEdit()
    fpath = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\01. FUSELAJE\01B. Piezas Auxiliares Fuselaje (PETG y PLA)\FP19. Camisa machihembrada F01-F02 (PLA).stl"
    opts = des.exportManager.createSTLExportOptions(to.component.bRepBodies.item(0), fpath)
    opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    opts.sendToPrintUtility = False
    des.exportManager.execute(opts)
    to.deleteMe()
    print(f"   STL FP19 OK ({os.path.getsize(fpath)/1024:.1f} KB)")

if __name__ == '__main__':
    run(None)
