import adsk.core, adsk.fusion

def run(_context):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tm = adsk.fusion.TemporaryBRepManager.get()

    top_name = '00. BLUE BULLET v3 - DEFINITIVO'
    for o in list(root.occurrences):
        if o.component.name == top_name:
            o.deleteMe()

    # Helpers to fetch source bodies
    occ_def = root.occurrences.itemByName('0. PIEZAS DEFINITIVAS IMPRESION:1')
    occ_rev = root.occurrences.itemByName('1. REVISION SOLIDOS ANILLO3 + MORRO + ALAS:1')
    occ_ala = root.occurrences.itemByName('Maqueta CAD Alas, Elevones y Winglets v3:1')
    occ_pl  = root.occurrences.itemByName('Placas raiz v2 (PLA):1')

    def get_sub_bodies(parent_occ, substr):
        for s in parent_occ.childOccurrences:
            if substr.lower() in s.component.name.lower():
                return [tm.copy(b) for b in s.component.bRepBodies]
        raise RuntimeError(f"No se encontro subcomponente '{substr}' en '{parent_occ.component.name}'")

    def get_body(occ, exact_name):
        b = occ.component.bRepBodies.itemByName(exact_name)
        if b is None:
            raise RuntimeError(f"No se encontro cuerpo '{exact_name}' en '{occ.component.name}'")
        return tm.copy(b)

    def make_group(parent_comp, name):
        o = parent_comp.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        o.component.name = name
        return o

    def add_part(parent_comp, comp_name, named_bodies):
        o = parent_comp.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        o.component.name = comp_name
        bf = o.component.features.baseFeatures.add()
        bf.startEdit()
        for bname, bobj in named_bodies:
            nb = o.component.bRepBodies.add(bobj, bf)
            nb.name = bname
        bf.finishEdit()
        return o

    # =========================================================================
    # CREAR ARBOL DEFINITIVO LIMPIO
    # =========================================================================
    occ_top = make_group(root, top_name)
    c_top = occ_top.component

    # --- 01. FUSELAJE ---
    occ_fus = make_group(c_top, '01. FUSELAJE')
    c_fus = occ_fus.component

    occ_fus_lw = make_group(c_fus, '01A. Estructura Fuselaje (LW-PLA)')
    c_fus_lw = occ_fus_lw.component
    add_part(c_fus_lw, 'F01. Fuselaje Anillo 1 - Cola (LW-PLA costillado)',
             [('F01 Anillo 1 Cola LW-PLA', get_sub_bodies(occ_def, 'anillo 1')[0])])
    add_part(c_fus_lw, 'F02. Fuselaje Anillo 2 - Centro (LW-PLA costillado)',
             [('F02 Anillo 2 Centro LW-PLA', get_sub_bodies(occ_def, 'anillo 2')[0])])
    add_part(c_fus_lw, 'F03. Fuselaje Anillo 3 - Delantero (LW-PLA - PENDIENTE COSTILLADO)',
             [('F03 Anillo 3 Solido', get_sub_bodies(occ_rev, 'anillo 3')[0])])
    add_part(c_fus_lw, 'F04. Morro desmontable (LW-PLA - PENDIENTE COSTILLADO)',
             [('F04 Morro Solido', get_sub_bodies(occ_rev, 'morro desmontable')[0])])
    add_part(c_fus_lw, 'F05. Tapa bahia superior (LW-PLA - PENDIENTE COSTILLADO)',
             [('F05 Tapa Bahia Solida', get_sub_bodies(occ_rev, 'tapa bahia')[0])])

    occ_fus_pla = make_group(c_fus, '01B. Piezas Auxiliares Fuselaje (PETG y PLA)')
    c_fus_pla = occ_fus_pla.component
    add_part(c_fus_pla, 'FP01. Bancada motor (PETG)',
             [('FP01 Bancada motor PETG', get_sub_bodies(occ_def, 'bancada')[0])])
    add_part(c_fus_pla, 'FP02. Placas raiz fuselaje izq y der (2x PLA)',
             [('FP02 Placa raiz fuselaje izq PLA', get_body(occ_pl, 'Placa raiz fuselaje izq v2 (PLA)')),
              ('FP02 Placa raiz fuselaje der PLA', get_body(occ_pl, 'Placa raiz fuselaje der v2 (PLA)'))])
    add_part(c_fus_pla, 'FP03. Pletina trasera enrase tapa (PLA)',
             [('FP03 Pletina trasera tapa PLA', get_sub_bodies(occ_def, 'pletina enrase')[0])])
    add_part(c_fus_pla, 'FP04. Pletina frontal cierre tapa (PLA)',
             [('FP04 Pletina frontal tapa PLA', get_sub_bodies(occ_rev, 'p6. pletina frontal')[0])])
    add_part(c_fus_pla, 'FP05. Lengueta trasera tapa (PLA)',
             [('FP05 Lengueta trasera tapa PLA', get_sub_bodies(occ_rev, 'p9. lengueta')[0])])
    add_part(c_fus_pla, 'FP06. Caja guia pestillo tapa (PLA)',
             [('FP06 Caja guia pestillo PLA', get_sub_bodies(occ_rev, 'p7. caja guia')[0])])
    add_part(c_fus_pla, 'FP07. Pestillo deslizante muelle O4.5 (PLA)',
             [('FP07 Pestillo deslizante PLA', get_sub_bodies(occ_rev, 'p8. pestillo')[0])])
    sop_m3 = get_sub_bodies(occ_rev, 'p3. soportes inserto')
    add_part(c_fus_pla, 'FP08. Soportes inserto M3 morro izq y der (2x PLA)',
             [('FP08 Soporte M3 izq PLA', sop_m3[0]),
              ('FP08 Soporte M3 der PLA', sop_m3[1])])
    ref_m3 = get_sub_bodies(occ_rev, 'p4. refuerzos conicos')
    add_part(c_fus_pla, 'FP09. Refuerzos conicos morro izq y der (2x PLA)',
             [('FP09 Refuerzo conico izq PLA', ref_m3[0]),
              ('FP09 Refuerzo conico der PLA', ref_m3[1])])
    add_part(c_fus_pla, 'FP10. Trineo FPV DJI O4 Pro unificado (PLA)',
             [('FP10 Trineo FPV PLA', get_sub_bodies(occ_rev, 'p1. trineo')[0])])
    add_part(c_fus_pla, 'FP11. Rejilla antenas DJI a 45 deg (PLA)',
             [('FP11 Rejilla antenas PLA', get_sub_bodies(occ_rev, 'p2. rejilla')[0])])
    add_part(c_fus_pla, 'FP12. Orejeta rosca M2 rejilla (PLA)',
             [('FP12 Orejeta M2 rejilla PLA', get_sub_bodies(occ_rev, 'p10. orejeta')[0])])
    add_part(c_fus_pla, 'FP13. Tapa frontal aerodinamica camara (PLA)',
             [('FP13 Tapa frontal camara PLA', get_sub_bodies(occ_rev, 'p5. tapa frontal')[0])])

    # --- 02. ALAS, ELEVONES Y WINGLETS ---
    occ_alas = make_group(c_top, '02. ALAS, ELEVONES Y WINGLETS')
    c_alas = occ_alas.component

    occ_alas_lw = make_group(c_alas, '02A. Estructura Alas y Superficies (LW-PLA costillado)')
    c_alas_lw = occ_alas_lw.component
    add_part(c_alas_lw, 'A01. Ala tramo raiz izq y der (2x LW-PLA costillado)',
             [('A01 Ala raiz izq LW-PLA', get_body(occ_ala, '2. Tramo raiz ala izq v3 (LW-PLA costillado)')),
              ('A01 Ala raiz der LW-PLA', get_body(occ_ala, '3. Tramo raiz ala der v3 (LW-PLA costillado)'))])
    add_part(c_alas_lw, 'A02. Ala tramo punta izq y der (2x LW-PLA costillado)',
             [('A02 Ala punta izq LW-PLA', get_body(occ_ala, '4. Tramo punta ala izq v3 (LW-PLA costillado)')),
              ('A02 Ala punta der LW-PLA', get_body(occ_ala, '5. Tramo punta ala der v3 (LW-PLA costillado)'))])
    add_part(c_alas_lw, 'A03. Tapa servo ala izq y der (2x LW-PLA)',
             [('A03 Tapa servo izq LW-PLA', get_body(occ_ala, '6. Tapa servo izq v14 (LW-PLA)')),
              ('A03 Tapa servo der LW-PLA', get_body(occ_ala, '7. Tapa servo der v14 (LW-PLA)'))])
    add_part(c_alas_lw, 'A04. Elevon mitad A interior izq y der (2x LW-PLA costillado)',
             [('A04 Elevon A izq LW-PLA', get_body(occ_ala, '8. Elevon mitad A izq v8 (LW-PLA costillado)')),
              ('A04 Elevon A der LW-PLA', get_body(occ_ala, '9. Elevon mitad A der v8 (LW-PLA costillado)'))])
    add_part(c_alas_lw, 'A05. Elevon mitad B exterior izq y der (2x LW-PLA costillado)',
             [('A05 Elevon B izq LW-PLA', get_body(occ_ala, '10. Elevon mitad B izq v8 (LW-PLA costillado)')),
              ('A05 Elevon B der LW-PLA', get_body(occ_ala, '11. Elevon mitad B der v8 (LW-PLA costillado)'))])
    add_part(c_alas_lw, 'A06. Winglet mitad raiz izq y der (2x LW-PLA costillado)',
             [('A06 Winglet raiz izq LW-PLA', get_body(occ_ala, '18. Winglet mitad raiz izq v3 (LW-PLA costillado)')),
              ('A06 Winglet raiz der LW-PLA', get_body(occ_ala, '19. Winglet mitad raiz der v3 (LW-PLA costillado)'))])
    add_part(c_alas_lw, 'A07. Winglet mitad punta izq y der (2x LW-PLA costillado)',
             [('A07 Winglet punta izq LW-PLA', get_body(occ_ala, '20. Winglet mitad punta izq v3 (LW-PLA costillado)')),
              ('A07 Winglet punta der LW-PLA', get_body(occ_ala, '21. Winglet mitad punta der v3 (LW-PLA costillado)'))])

    occ_alas_pla = make_group(c_alas, '02B. Piezas Auxiliares Alas (PLA)')
    c_alas_pla = occ_alas_pla.component
    add_part(c_alas_pla, 'AP01. Placas raiz ala izq y der (2x PLA)',
             [('AP01 Placa raiz ala izq PLA', get_body(occ_pl, 'Placa raiz ala izq v2 (PLA)')),
              ('AP01 Placa raiz ala der PLA', get_body(occ_pl, 'Placa raiz ala der v2 (PLA)'))])
    add_part(c_alas_pla, 'AP02. Clips centrales elevon izq y der (2x PLA)',
             [('AP02 Clip central elevon izq PLA', get_body(occ_ala, '12. Clip central elevon izq v10 (PLA: giro O2,5)')),
              ('AP02 Clip central elevon der PLA', get_body(occ_ala, '13. Clip central elevon der v10 (PLA: giro O2,5)'))])
    add_part(c_alas_pla, 'AP03. Pletinas union winglet izq y der (4x PLA)',
             [('AP03 Pletinas winglet izq PLA', get_body(occ_ala, '16. Pletinas union winglet izq (2x PLA)')),
              ('AP03 Pletinas winglet der PLA', get_body(occ_ala, '17. Pletinas union winglet der (2x PLA)'))])

    occ_carb = make_group(c_alas, '02C. Carbono (compra, no se imprime)')
    c_carb = occ_carb.component
    add_part(c_carb, 'C01. Tubo principal carbono O8 (Z=425)',
             [('C01 Tubo carbono O8', get_body(occ_ala, '1. Tubo principal carbono O8 (Z=425)'))])
    add_part(c_carb, 'C02. Pernos bisagra elevon carbono O2.3 (6x)',
             [('C02 Pernos elevon izq O2.3', get_body(occ_ala, '14. Pernos elevon izq carbono O2,30 mm (3x)')),
              ('C02 Pernos elevon der O2.3', get_body(occ_ala, '15. Pernos elevon der carbono O2,30 mm (3x)'))])

    # =========================================================================
    # OCULTAR ABSOLUTAMENTE TODO LO ANTERIOR Y DEJAR VISIBLE SOLO LO DEFINITIVO
    # =========================================================================
    for o in root.occurrences:
        o.isLightBulbOn = (o.component.name == top_name)
    for b in root.bRepBodies:
        b.isLightBulbOn = False

    vp = app.activeViewport
    cam = vp.camera
    cam.isSmoothTransition = False
    cam.target = adsk.core.Point3D.create(3.838, 22.0, 48.0)
    cam.eye = adsk.core.Point3D.create(95.0, 85.0, 125.0)
    cam.upVector = adsk.core.Vector3D.create(0, 1, 0)
    vp.camera = cam
    vp.fit()
    vp.refresh()
    vp.saveAsImageFile(r'C:\Users\felip\.gemini\antigravity\brain\98f6aafa-72d9-4173-b7a2-7f76a5cd1a2c\blue_bullet_v3_definitivo_completo.png', 1600, 950)
    print("ORGANIZACION COMPLETADA CON EXITO: 00. BLUE BULLET v3 - DEFINITIVO")

if __name__ == '__main__':
    run(None)
