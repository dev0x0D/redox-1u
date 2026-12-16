"""Габариты для проверки упоров. Jacks показаны без штырей и проводов."""
from datum.build import P,part
from datum.geom import box,union,cyl_y
from lib.redox import layout,place,positions,face_depth,port_shape,across

def envelope(side,jack):
    outline,_,_=layout(side)
    a,b=positions(side,outline)
    y=-face_depth(jack)-P.FIT
    if jack:
        w=P.JACK_W/2
        shell=box(b-w,b+w,y-P.JACK_L,y,0,P.JACK_H)
        barrel=cyl_y(P.BARREL,y-P.FIT,y+P.JACK_NOSE,b,P.JACK_H/2)
        return place(union([shell,barrel]),side,outline,P.FLOOR+P.JACK_LIFT)
    w=P.PCB_W/2
    pcb=box(a-w,a+w,y-P.PCB_L,y,0,P.PCB_T)
    port=across(port_shape(a,False),y+P.OVERHANG-P.PORT_L,y+P.OVERHANG)
    from datum.geom import move
    port=move(port,dz=-P.FLOOR-P.LIFT)
    return place(union([pcb,port]),side,outline,P.FLOOR+P.LIFT)

@part("RP2040L",printed=False,color="#39755f")
def pcb_l():return envelope('L',False)
@part("RP2040R",printed=False,color="#39755f")
def pcb_r():return envelope('R',False)
@part("PJL",printed=False,color="#272942")
def jack_l():return envelope('L',True)
@part("PJR",printed=False,color="#272942")
def jack_r():return envelope('R',True)
