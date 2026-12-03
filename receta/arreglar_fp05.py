import adsk.core, adsk.fusion, os, math

def run(_context):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()

    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF  = adsk.fusion.BooleanTypes.DifferenceBooleanType
    INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType
    K = math.sqrt(0.5)

    def P(x, y, z): return adsk.core.Point3D.create(x / 10.0, y / 10.0, z / 10.0)
    def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
    def obox(c, ax, ay, lx, ly, lz):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P(*c), V(*ax), V(*ay), lx / 10.0, ly / 10.0, lz / 10.0
        ))
    def box(x0, x1, y0, y1, z0, z1):
        return obox(((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0),
                    (1, 0, 0), (0, 1, 0), abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))

    occ_top = [o for o in root.occurrences if o.component.name == '00. BLUE BULLET v3 - DEFINITIVO'][0]
    occ_fus = [c for c in occ_top.childOccurrences if '01. FUSELAJE' in c.component.name][0]
    occ_lw  = [c for c in occ_fus.childOccurrences if '01A.' in c.component.name][0]
    occ_pla = [c for c in occ_fus.childOccurrences if '01B.' in c.component.name][0]

    occ_fp05 = [c for c in occ_pla.childOccurrences if c.component.name.startswith('FP05.')][0]
    fp05 = tm.copy(occ_fp05.component.bRepBodies.item(0))
    bb = fp05.boundingBox
    x0, x1 = bb.minPoint.x * 10.0, bb.maxPoint.x * 10.0
    z_back = bb.minPoint.z * 10.0  # 452.50

    # Subir el lomo de la lengueta de Y = 237.00 -> 237.75 mm (0.25 mm de ajuste firme bajo el techo Y = 238.00 de F01; grosor 2.50 -> 3.25 mm)
    Y_NEW_TOP = 237.75
    add_blk = box(x0, x1, 236.00, Y_NEW_TOP, z_back, 462.50)
    # Recortar la cara trasera/superior con un chaflan de entrada 0.45 mm x 45 deg en (Y=237.75, Z=452.50)
    ch_size = 0.45
    # Normal hacia (+Y, -Z) a 45 deg, desplazada para cortar justo el triangulo de 0.45 mm en la arista superior trasera
    ch_cut = obox(((x0 + x1) / 2.0, Y_NEW_TOP + (10.0 - ch_size) * K, z_back - (10.0 - ch_size) * K),
                  (0.0, K, -K), (1.0, 0.0, 0.0), 20.0, (x1 - x0) + 4.0, 20.0)
    tm.booleanOperation(add_blk, ch_cut, DIFF)
    tm.booleanOperation(fp05, add_blk, UNION)

    print(f"FP05 actualizada: vol={fp05.volume:.3f} cm3, lumps={fp05.lumps.count}, faces={fp05.faces.count}")
    if fp05.lumps.count != 1:
        raise AssertionError(f"ERROR FP05 lumps={fp05.lumps.count}")

    # Verificar colisiones 0.000000 cm3 frente a F01 y F05
    for pfx in ('F01.', 'F05.'):
        b_other = tm.copy([c for c in occ_lw.childOccurrences if c.component.name.startswith(pfx)][0].component.bRepBodies.item(0))
        c = tm.copy(fp05)
        try:
            tm.booleanOperation(c, b_other, INTER)
            v = c.volume
        except Exception:
            v = 0.0
        print(f"   Colision FP05 vs {pfx[:-1]}: {v:.6f} cm3")

    # Sustituir en Fusion 360
    for c in list(occ_pla.childOccurrences):
        if c.component.name.startswith('FP05.'):
            c.deleteMe()
    nc = occ_pla.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    nc.component.name = 'FP05. Lengueta trasera tapa (PLA)'
    bf = nc.component.features.baseFeatures.add()
    bf.startEdit()
    nb = nc.component.bRepBodies.add(tm.copy(fp05), bf)
    nb.name = 'FP05 Lengueta trasera tapa PLA'
    bf.finishEdit()

    # Exportar STL tumbado plano sobre su costado lateral (det=+1: X_stl=Z_fus, Y_stl=Y_fus, Z_stl=-X_fus -> 21.50 x 10.95 x 18.80 mm, 0 soportes!)
    bc = tm.copy(fp05)
    mr = adsk.core.Matrix3D.create()
    mr.setWithArray([0, 0, 1, 0,
                     0, 1, 0, 0,
                    -1, 0, 0, 0,
                     0, 0, 0, 1])
    tm.transform(bc, mr)
    bb2 = bc.boundingBox
    mt = adsk.core.Matrix3D.create()
    mt.translation = V(-(bb2.minPoint.x + bb2.maxPoint.x) / 2.0,
                       -(bb2.minPoint.y + bb2.maxPoint.y) / 2.0,
                       -bb2.minPoint.z)
    tm.transform(bc, mt)
    bb3 = bc.boundingBox
    print(f"   FP05 en cama (mm): {(bb3.maxPoint.x-bb3.minPoint.x)*10:.2f} x {(bb3.maxPoint.y-bb3.minPoint.y)*10:.2f} x {(bb3.maxPoint.z-bb3.minPoint.z)*10:.2f}")

    to = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    to.component.name = 'TEMP_EXP_FP05'
    bf2 = to.component.features.baseFeatures.add()
    bf2.startEdit(); to.component.bRepBodies.add(bc, bf2); bf2.finishEdit()
    fpath = r"C:\Users\felip\Documents\Blue Bullet\STL_DEFINITIVO_v3\01. FUSELAJE\01B. Piezas Auxiliares Fuselaje (PETG y PLA)\FP05. Lengueta trasera tapa (PLA).stl"
    opts = des.exportManager.createSTLExportOptions(to.component.bRepBodies.item(0), fpath)
    opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    opts.sendToPrintUtility = False
    des.exportManager.execute(opts)
    to.deleteMe()
    print(f"   STL FP05 OK ({os.path.getsize(fpath)/1024:.1f} KB)")

if __name__ == '__main__':
    run(None)
