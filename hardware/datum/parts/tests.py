"""Образцы — фрагменты тех же деталей в их собственной позе печати."""
from datum.build import P,part,centre_on_bed,bed_centre
from datum.geom import box,union
from lib.redox import layout,plate,carrier,tray,face_depth

def clip(solid,x,y,w,l,n,frame=None):
    outline,_,_=layout('L')
    cx,cy=bed_centre()
    x+=cx-outline.bounds[2]/2
    y+=cy-outline.bounds[1]/2
    crop=box(x-w/2,x+w/2,y-l/2,y+l/2,-P.FIT,P.CASE_H+P.LAYER_H+P.RISER+P.TOP_H+P.FIT)
    body=solid ^ crop
    if frame:
        # У одиночной ячейки нет соседей. Бортик удерживает высоту пакета.
        lo,hi=frame
        edge=P.TEST_MARGIN
        outer=box(x-w/2-edge,x+w/2+edge,y-l/2-edge,y+l/2+edge,lo,hi)
        body=union([body,outer-crop])
    return centre_on_bed(body,dx=n*P.TEST_STEP,dy=P.TEST_ROW)

def one_switch(source,n):
    outline,_,keys=layout('L')
    x,y,a=min(keys,key=lambda k: abs(k[0]-outline.centroid.x)+abs(k[1]-outline.centroid.y))
    assert a==0
    levels=[P.CASE_H+P.LAYER_H+P.RISER+P.TOP_H,P.CASE_H+P.LAYER_H,P.CASE_H]
    return clip(source('L'),x,y,P.TEST_PITCH,P.TEST_PITCH,n,(levels[n+1],levels[n]))

@part("TestPlate",print_up="-Z",color="#647799")
def test_plate():return one_switch(plate,0)
@part("TestCarrier",print_up="-Z",color="#92c3c6")
def test_carrier():return one_switch(carrier,1)
@part("TestUSB",print_up="+Z",color="#50848a")
def test_usb():
    depth=P.WALL+P.PCB_L+2*P.FIT+P.FENCE+P.TEST_MARGIN
    # Более узкое поле не захватывает тонкий срез соседней винтовой стойки.
    w=P.PCB_W+2*(P.BOARD_FIT+P.FENCE+P.WALL)
    return clip(tray('L'),P.BOARD_X,(P.USB_RIB-depth)/2,w,depth+P.USB_RIB,-2)
@part("TestTRRS",print_up="+Z",color="#50848a")
def test_trrs():
    depth=P.WALL+P.JACK_L+2*P.FIT+P.FENCE+P.TEST_MARGIN
    w=P.JACK_W+2*(P.FIT+P.FENCE+P.TEST_MARGIN)
    return clip(tray('L'),P.JACK_X,-depth/2,w,depth,-1)

@part("TestM3",print_up="+Z",color="#50848a")
def test_m3():
    from lib.redox import disk,rect,unary_union,extrude,insert_cut,diff
    pitch=P.BOSS+P.TEST_MARGIN
    h=P.CASE_H
    land=rect(-P.BOSS/2,-P.BOSS/2,3*pitch+P.BOSS/2,P.BOSS/2)
    land=land.difference(disk(-P.BOSS/2,0,P.TEST_MARGIN))
    foot=extrude(land,0,P.FLOOR)
    towers=[extrude(disk(i*pitch,0,P.BOSS),P.FLOOR,h) for i in range(4)]
    cutters=[insert_cut(i*pitch,0,P.INSERT_OD-(4-i)*P.DIA_STEP,h) for i in range(4)]
    body=diff(union([foot]+towers),cutters)
    return centre_on_bed(body,dy=-P.TEST_ROW)

def port_sample(jack,n):
    from lib.redox import closure,face_span,extrude,rect
    x=P.JACK_X if jack else P.BOARD_X
    w=(P.JACK_W if jack else P.PCB_W)+2*(P.FIT+P.FENCE+P.TEST_MARGIN)
    h=P.CASE_H
    crown=box(x-w/2,x+w/2,-P.WALL-P.TEST_MARGIN,0,h,h+P.LAYER_H)
    return centre_on_bed(union([closure(x,jack),crown]),dx=n*P.TEST_STEP,dy=-P.TEST_ROW)

@part("TestUSBTop",print_up="-Z",color="#92c3c6")
def usb_top():return port_sample(False,-2)
@part("TestTRRSTop",print_up="-Z",color="#92c3c6")
def jack_top():return port_sample(True,2)
