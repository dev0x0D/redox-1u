from datum.checks.result import CheckResult
from datum.doc.project import check

@check("stack.screws",title="Винты входят в стойки, дно не пробито",group="analytic")
def screw_stack(P):
    depth=P.SCREW_LEN-(P.TOP_H-P.HEAD_SEAT+P.LAYER_H+P.RISER)
    unused=P.INSERT_L-depth
    floor=P.CASE_H-P.PILOT_DEPTH
    margin=min(depth-1.5*P.FASTENER,unused-P.FIT,floor-P.FLOOR,P.PILOT_DEPTH-P.INSERT_L-P.FIT,(P.BOSS-P.INSERT_OD)/2-P.FENCE)
    return CheckResult(id="stack.screws",title="Длина винтов",group="analytic",
        status="pass" if margin>=0 else "fail",op=">=",threshold=0,value=margin,unit="mm",
        message=f"В резьбе втулки {depth:.2f} мм, до торца втулки {unused:.2f} мм, до стола от глухого отверстия {floor:.2f} мм")

@check("stack.usb",title="Окна корпуса",group="analytic")
def usb(P):
    from lib.redox import face_depth,port_axis
    from datum.build import use_params
    with use_params(P):
        u=P.OVERHANG-face_depth(False)-P.FIT
        j=P.JACK_NOSE-face_depth(True)-P.FIT
        axis=port_axis(False)
        depth=max(face_depth(False),face_depth(True))
    gap=min(u,j,P.PLUG_W-P.PORT_W-2*P.PORT_CLEAR,P.CABLE_D-P.BARREL-2*P.PORT_CLEAR,
            P.LIFT-P.PORT_DROP-P.FIT,axis-P.PLUG_GAP-P.FLOOR,
            P.CASE_H-axis-P.PLUG_H/2,P.WALL-depth)
    return CheckResult(id="stack.usb",title="Окна корпуса",group="analytic",
        status="pass" if gap>=0 else "fail",op=">=",threshold=0,value=gap,unit="mm",
        message=f"Выступ торца USB-C {u:.2f} мм, TRRS {j:.2f} мм, зазор к окну {P.PORT_CLEAR:.2f} мм на сторону. Сверить на пробнике.")

@check("stack.wires",title="Объём под пайку",group="fit")
def wiring(P,parts):
    from datum.geom import box,union
    from datum.geom.measure import inter_vol
    from datum.geom import anchor
    collisions=[]
    for side in 'LR':
        u,by,_=anchor(parts('RP2040'+side),'-Y')
        y=by+P.PCB_L
        z=anchor(parts('Base'+side),'-Z')[2]+P.FLOOR+P.LIFT
        # Боковые ряды и поперечный ряд напротив USB-C.
        samples=[box(x,x+P.SOLDER_ROW,y-P.PCB_L+P.FIT,y-P.PITCH/2,
                     z-P.SOLDER_DEPTH,z) for x in (u-P.PCB_W/2,u+P.PCB_W/2-P.SOLDER_ROW)]
        # Проверяем весь ход до обоих торцевых упоров и боковых направляющих.
        half=P.PCB_W/2+P.BOARD_FIT
        samples.append(box(u-half,u+half,by-P.FIT,by+P.SOLDER_ROW+P.FIT,
                           z-P.SOLDER_DEPTH,z))
        j,by,z=anchor(parts("PJ"+side),"-Y+Z")
        y=by+P.JACK_L
        samples.append(box(j-P.JACK_W/2,j+P.JACK_W/2,y-P.JACK_L,y,z,z+P.JACK_WIRE))
        gauge=union(samples)
        collisions.extend([inter_vol(gauge,parts(key+side)) for key in ('Base','Carrier')])
    worst=max(collisions)
    return CheckResult(id="stack.wires",title="Объём под пайку",group="fit",
        status="pass" if worst<=0.01 else "fail",op="<=",threshold=0.01,value=worst,unit="mm³",
        message=f"Под платами два продольных ряда и торец напротив USB-C {P.SOLDER_ROW}×{P.SOLDER_DEPTH} мм, над PJ {P.JACK_WIRE} мм. Пересечение до {worst:.3f} мм³.",
        inputs=("BaseL","CarrierL","BaseR","CarrierR","RP2040L","RP2040R","PJL","PJR"))

@check("stack.pad",title="Под стяжкой есть опора, под контактами свободно",group="analytic")
def pad(P):
    free=P.TAIL_CLEAR-2*P.FIT
    front=P.BOARD_BAND-P.TIE_W/2-P.PORT_L
    back=P.PCB_L+P.FIT-P.TAIL_CLEAR-P.BOARD_BAND-P.TIE_W/2
    margin=min(front,back,free-P.SOLDER_ROW,P.LIFT-P.SOLDER_DEPTH,
               (P.PCB_W-P.PAD_W)/2-P.BOARD_FIT-P.SOLDER_ROW)
    return CheckResult(id="stack.pad",title="Опора платы",group="analytic",
        status="pass" if margin>=0 else "fail",op=">=",threshold=0,value=margin,unit="mm",
        message=f"Карман {P.PCB_W+2*P.BOARD_FIT:.2f} мм, под торцом минимум {free:.2f}×{P.LIFT:.2f} мм. Опора за стяжкой ещё {back:.2f} мм.")

@check("stack.usb_free",title="Просвет под плату и рукоять USB-C",group="fit")
def usb_free(P,parts):
    from datum.geom import box,anchor
    from datum.geom.measure import inter_vol
    from datum.build import use_params
    from lib.redox import face_depth,port_axis
    with use_params(P):
        wall=face_depth(False)
        axis=port_axis(False)
    half=P.PCB_W/2+P.BOARD_FIT
    errors=[]
    for side in 'LR':
        base=parts("Base"+side)
        u,y,_=anchor(parts("RP2040"+side),"-Y")
        z=anchor(base,"-Z")[2]
        front=y+P.PCB_L+P.FIT+wall
        top=z+P.FLOOR+P.LIFT
        # Отдельно проверяем ширину под текстолит. Обойму ограничивает своё окно.
        board=box(u-half,u+half,y,y+P.PCB_L,top,top+P.PCB_T)
        plug=box(u-P.PLUG_W/2,u+P.PLUG_W/2,front,front+P.USB_RIB+P.FIT,
                 z+axis-P.PLUG_H/2,z+axis+P.PLUG_H/2)
        for solid in (base,parts("Carrier"+side)):
            errors.extend([inter_vol(solid,board),inter_vol(solid,plug)])
    worst=max(errors)
    return CheckResult(id="stack.usb_free",title="Ширина посадки и штекер",group="fit",
        status="pass" if worst<=0.01 else "fail",op="<=",threshold=0.01,value=worst,unit="mm³",
        message=f"Под текстолит {2*half:.2f} мм, под штекер {P.PLUG_W}×{P.PLUG_H} мм. Пересечение до {worst:.3f} мм³.",
        inputs=("BaseL","CarrierL","BaseR","CarrierR","RP2040L","RP2040R"))
