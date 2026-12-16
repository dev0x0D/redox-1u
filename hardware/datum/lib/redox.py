"""XY сверху. Задняя стенка y=0, клавиши идут к -Y."""
from math import atan2, degrees
from shapely.geometry import Polygon, Point, LineString, box as rect
from shapely.affinity import rotate as turn, translate
from shapely.ops import unary_union
from datum.build import P, imported, bed_centre
from datum.geom import align, rotate, move, section_xy, extrude, diff, union, box, cyl_y, cyl_z, cone_z

def top(side):
    return align(rotate(imported('Plate'+side+'1u'),rx=-90,rz=180),'-X+Y-Z',(0,0,0))

def place(body,side,profile,z):
    x,y=bed_centre()
    if side=='R':
        z+=P.CASE_H+P.LAYER_H+P.TOP_H+P.RISER+P.HALF_GAP
    return move(body,x-profile.bounds[2]/2,y-profile.bounds[1]/2,z)

def layout(side):
    section=section_xy(top(side),P.TOP_H/4)
    outline=Polygon(section.exterior).simplify(.01)
    screws, keys=[],[]
    for hole in section.interiors:
        face=Polygon(hole).simplify(.005)
        x,y=face.centroid.coords[0]
        if face.area < P.RELIEF**2/2:
            screws.append((x,y))
        else:
            # Длинная прямая грань окна параллельна локальной X свича.
            edges=list(face.exterior.coords)
            a,b=max(zip(edges,edges[1:]),key=lambda e:Point(e[0]).distance(Point(e[1])))
            angle=round((degrees(atan2(b[1]-a[1],b[0]-a[0]))+90)%180-90)
            if angle==-90: angle=90
            keys.append((x,y,angle))
    assert len(keys)==35 and len(screws)==7
    # Один и тот же замкнутый периметр для всех трёх деталей, включая стойки.
    boss=max(P.BOSS,P.HEAD_D+2*(P.EDGE+P.RIM))
    outer=unary_union([outline]+[disk(x,y,boss) for x,y in screws])
    outer=outer.buffer(P.BLEND,quad_segs=32).buffer(-P.BLEND,quad_segs=32).simplify(.004)
    return outer,screws,keys

def at(obj,key):
    x,y,a=key
    return translate(turn(obj,a,origin=(0,0)),x,y)

def disk(x,y,d):
    return Point(x,y).buffer(d/2,quad_segs=12)

def cut_bolts(points):
    return unary_union([disk(x,y,P.FASTENER) for x,y in points])

from shapely.affinity import scale

def socket_cell():
    # Исходный STL показан снизу. Отразить локальный X один раз для вида сверху.
    raw=align(imported('Kailh3831034'),'-X-Y-Z',(0,0,0))
    def contours(z):
        shape=section_xy(raw,z)
        if shape.geom_type=='MultiPolygon':
            cc=list(shape.geoms)
        else:
            cc=[Polygon(h) for h in shape.interiors]
        t=P.TEST_PITCH/2
        local=[translate(c,-P.REF_X,-P.REF_Y) for c in cc]
        return sorted([scale(c.simplify(.025),xfact=-1,origin=(0,0))
                       for c in local if abs(c.centroid.x)<t and abs(c.centroid.y)<t],
                      key=lambda c:c.area)
    small,large,_=contours(P.BRIDGE/2)
    socket,_=contours(P.LAYER_H/2)
    strap,=contours(P.LAYER_H-P.BRIDGE/2)
    u=P.PITCH
    # Скруглённые лепестки доступны с тыльной стороны, без отдельной решётки.
    pads=[rect(x-P.TAB_X/2,y-P.PITCH/2,x+P.TAB_X/2,y+P.PITCH/2)
          for x,y in [(-1.5*u-P.TAB_X,u),(u+P.TAB_X,2*u)]]
    stem=disk(0,0,P.STEM)
    pegs=[disk(2*u,0,P.PEG),disk(-2*u,0,P.PEG)]
    bosses=[disk(-1.5*u,u,P.CONTACT_D),disk(u,2*u,P.CONTACT_D)]
    # Объединяем близкие отверстия, исключая перемычки тоньше сопла.
    throat=unary_union([pegs[0],stem,
             LineString([(-2*u,0),(-2*u,u)]).buffer(P.PEG/2),
             LineString([(0,0),(-1.5*u,u)]).buffer(P.PEG/2)])
    large=large.intersection(rect(-P.TEST_PITCH,-P.TEST_PITCH,-P.PEG/2,P.TEST_PITCH))
    upper=unary_union([small,large]).buffer(P.POCKET_FIT).union(unary_union(bosses+[throat]))
    lower=unary_union([socket.buffer(P.POCKET_FIT),upper]+pads)
    # Перемычка на стороне дальнего от края контакта. Освобождаем пайку.
    strap=translate(strap,xoff=P.PITCH/3).difference(unary_union(pads))
    return upper,lower,strap

def face_depth(jack):
    nose=P.JACK_NOSE if jack else P.OVERHANG
    return max(P.WALL-P.BRIDGE, nose-P.FACE_REVEAL-P.FIT)

def port_axis(jack):
    if jack: return P.FLOOR+P.JACK_LIFT+P.JACK_H/2
    return P.FLOOR+P.LIFT-P.PORT_DROP+P.PORT_H/2

def port_shape(x,jack):
    z=port_axis(jack)
    if jack: return disk(x,z,P.BARREL)
    w,h=P.PORT_W/2,P.PORT_H/2
    return rect(x-w,z-h,x+w,z+h).buffer(-P.USB_RADIUS).buffer(P.USB_RADIUS)

def across(poly,y0,y1):
    return rotate(extrude(poly,-y1,-y0),rx=90)

def port_cutter(x,jack):
    return across(port_shape(x,jack).buffer(P.PORT_CLEAR),-P.FENCE-P.WALL,P.WALL)

def face_span(jack):
    return P.CABLE_D if jack else P.PLUG_W

def closure(x,jack):
    wall=face_depth(jack)
    w=face_span(jack)/2-P.PORT_SEAM
    z=port_axis(jack)
    # Широкое основание язычка над корпусом гнезда, тонкая кромка у разъёма.
    ledge=max(z+(P.JACK_H/2+P.JACK_WIRE if jack else 0)+P.FIT,
              P.FLOOR+P.LIFT+P.PCB_T+P.HEAD_Z+P.FIT)
    body=union([box(x-w,x+w,-wall,0,z+P.PORT_SEAM,P.CASE_H+P.SOCKET_STRAP),
                box(x-w,x+w,-P.WALL,0,ledge,P.CASE_H+P.SOCKET_STRAP)])
    return diff(body,[port_cutter(x,jack)])

def carrier(side):
    outline,bolts,keys=layout(side)
    upper,lower,strap=socket_cell()
    face=outline.difference(cut_bolts(bolts))
    spine=unary_union([outline.difference(outline.buffer(-P.WALL))]+
                  [disk(x,y,P.BOSS) for x,y in bolts]).intersection(face)
    hi=P.CASE_H+P.LAYER_H
    lo=P.CASE_H+P.SOCKET_STRAP
    sections=[]
    for hole,z0,z1 in [(lower,lo,hi-P.BRIDGE),(upper,hi-P.BRIDGE,hi)]:
        holes=unary_union([at(hole,k) for k in keys])
        sections.append(extrude(face.difference(holes),z0,z1))
    bars=unary_union([spine]+[at(strap,k) for k in keys])
    a,b=positions(side,outline)
    body=union(sections+[extrude(bars,P.CASE_H,lo),closure(a,False),closure(b,True)])
    return place(body,side,outline,0)

def positions(side,profile):
    if side=='L':return P.BOARD_X,P.JACK_X
    width=section_xy(top(side),P.TOP_H/4).bounds[2]
    return width-P.BOARD_X,width-P.JACK_X

def insert_cut(x,y,d,h):
    return union([cyl_z(d,h-P.PILOT_DEPTH,h+P.FIT,x,y),
                  cone_z(d,d+2*P.LEAD,h-P.LEAD,h,x,y)])

def usb_ribs(x,z,r):
    """Два наружных усиления со скосами 45° у проёма под штекер."""
    from datum.geom import prism_xy,prism_yz
    t=P.USB_RIB
    inner=P.PLUG_W/2+t
    outer=r+P.FENCE
    lo,hi=z-P.PLUG_H/2,z+P.PLUG_H/2
    ribs=[]
    for sign in (-1,1):
        a,b=sorted((x+sign*inner,x+sign*outer))
        profile=prism_xy([(a,0),(b,0),(b-t,t),(a+t,t)],lo,hi)
        ramp=prism_yz([(0,lo),(t,lo+t),(t,hi-t),(0,hi)],a,b)
        ribs.append(profile ^ ramp)
    return ribs

def tray(side):
    outline,bolts,keys=layout(side)
    h=P.CASE_H
    inner=outline.buffer(-P.WALL).difference(unary_union([disk(x,y,P.BOSS) for x,y in bolts]))
    inner=inner.buffer(-P.WALL/2).buffer(P.WALL/2)
    reinforced=outline
    posts=reinforced.difference(inner)
    add=[extrude(reinforced,0,P.FLOOR),extrude(posts,P.FLOOR,h)]
    cut=[insert_cut(x,y,P.PILOT,h) for x,y in bolts]
    usb,jack=positions(side,outline)
    for is_jack,x,w,l,z,band,tie in [
         (False,usb,P.PCB_W,P.PCB_L,P.FLOOR+P.LIFT,P.BOARD_BAND,P.TIE_W),
         (True,jack,P.JACK_W,P.JACK_L,P.FLOOR+P.JACK_LIFT,P.JACK_BAND,P.JACK_TIE)]:
        wall=face_depth(is_jack)
        zaxis=port_axis(is_jack)
        width=face_span(is_jack)/2
        r=w/2+(P.FIT if is_jack else P.BOARD_FIT)
        if not is_jack:
            add.extend(usb_ribs(x,zaxis,r))
        # Карман сдвинут к наружной плоскости. Штекер упирается в разъём.
        cut.extend([box(x-width,x+width,-P.WALL-P.FIT,P.FIT,zaxis,h+P.FIT),
                    # По бокам USB-C оставляем стенку полной толщины до низа платы.
                    box(x-r,x+r,-P.WALL-P.FIT,-wall,(P.FLOOR if is_jack else z),h+P.FIT),
                    port_cutter(x,is_jack)])
        depth=wall+l+2*P.FIT
        seat=w if is_jack else P.PAD_W
        # Упор остаётся на месте, под поперечным рядом пайки открываем дно кармана.
        seat_start=-depth if is_jack else -depth+P.TAIL_CLEAR
        stop=z+(P.JACK_H/2 if is_jack else P.PCB_T+P.HEAD_Z)
        add.extend([box(x-seat/2,x+seat/2,seat_start,(-wall if is_jack else -wall-P.PORT_L-P.FIT),P.FLOOR,z),
                    box(x-r-P.FENCE,x+r+P.FENCE,-depth-P.FENCE,-depth,P.FLOOR,stop)])
        cy=-wall-P.FIT-band
        for sign in (-1,1):
            a,b=sorted([x+sign*r,x+sign*(r+P.FENCE)])
            for start,end in [(-depth,min(-depth+P.STOP_L,cy-tie/2-P.FIT)),
                              (max(-wall-P.STOP_L,cy+tie/2+P.FIT),-wall)]:
                if end-start>=P.WALL:
                    if is_jack:
                        add.append(box(a,b,start,end,P.FLOOR,stop))
                    else:
                        # Место под припой у кромки, уклон направляющих 45°.
                        from datum.geom import prism_xz
                        edge=x+sign*r
                        dx=sign*P.BRIDGE
                        outside=edge+sign*P.FENCE
                        add.append(prism_xz([(edge+dx,P.FLOOR),(outside,P.FLOOR),
                            (outside,stop),(edge,stop),(edge,z),(edge+dx,z-P.BRIDGE)],start,end))
            left,right=sorted([x+sign*r,x+sign*(r+P.TIE_T)])
            cut.append(box(left,right,cy-tie/2,cy+tie/2,-P.FIT,h+P.FIT))
        cut.append(box(x-r-P.TIE_T,x+r+P.TIE_T,cy-tie/2,cy+tie/2,-P.FIT,P.TRACK))
    return place(diff(union(add),cut),side,outline,0)

from datum.geom import slab, hole_z

def plate(side):
    outline,bolts,keys=layout(side)
    rim=outline
    blank=slab(rim,0,P.TOP_H,chamfer_top=P.EDGE)
    cuts=[hole_z(P.FASTENER,-P.FIT,P.TOP_H,x,y,cbore=(P.HEAD_D,P.HEAD_SEAT))
          for x,y in bolts]
    for lo,hi in [(-P.FIT,P.TOP_H-P.CLIP_H),(P.TOP_H-P.CLIP_H,P.TOP_H+P.FIT)]:
        holes=section_xy(top(side),(lo+hi)/2).interiors
        switches=[Polygon(h).simplify(.004) for h in holes if Polygon(h).area>P.RELIEF**2/2]
        assert len(switches)==len(keys)
        cuts.append(extrude(unary_union(switches),lo,hi))
    # Поле под MX утоплено в единую пластину. Уступ защёлки 1,5 мм сохранён.
    t=P.RELIEF/2
    relief=rect(-t,-t,t,t)
    ribs=outline.difference(cut_bolts(bolts)).difference(unary_union([at(relief,k) for k in keys]))
    body=union([move(diff(blank,cuts),dz=P.RISER),extrude(ribs,0,P.RISER)])
    return place(body,side,outline,P.CASE_H+P.LAYER_H)
