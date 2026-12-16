"""Blender background renderer for the assembly manual. Run from the project root."""
import bpy as b,math,json,sys
from pathlib import Path
from mathutils import Vector
from math import radians as rad
root=Path.cwd()
out=root/'tools/figures'
geo=json.loads((root/'tools/geometry.json').read_text())
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
sc.render.engine="CYCLES"
sc.cycles.samples=3
sc.cycles.use_denoising=True
sc.cycles.max_bounces=3
sc.render.film_transparent=True
sc.world=b.data.worlds.new("Sky")
sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.82,.9,1,1)
sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
sc.view_settings.view_transform="AgX"
sc.view_settings.look="AgX - Medium High Contrast"
def color(h,metal=0):
    m=b.data.materials.new(h);m.use_nodes=True
    nd=m.node_tree.nodes['Principled BSDF']
    nd.inputs['Base Color'].default_value=tuple((int(h[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
    nd.inputs['Metallic'].default_value=metal
    return m
base,car,plate,pcb,jack,alu,gold,tie=[color(*a) for a in [('537A88',),('66CAB7',),('879FE1',),('108057',),('242F41',),('D8E3ED',.55),('F1B448',.42),('F59C31',)]]
def view(pos,obj):
    obj.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
for pos,en in [((-240,140,330),2800000),((200,-150,210),1250000)]:
    b.ops.object.light_add(type='AREA',location=pos)
    o=b.context.object;o.data.energy=en;o.data.shape='DISK';o.data.size=240;view(pos,o)
b.ops.object.camera_add();cam=b.context.object;sc.camera=cam;cam.data.type='ORTHO';cam.data.clip_end=2000
def image(name,center,pos,w,h,res=1500):
    print(name,flush=True)
    cam.location=Vector(center)+Vector(pos).normalized()*460
    if pos==(0,0,1):cam.rotation_euler=(0,0,0)
    else:view(pos,cam)
    cam.data.ortho_scale=max(w,h)
    sc.render.resolution_x=int(res*w/max(w,h));sc.render.resolution_y=int(res*h/max(w,h))
    sc.render.filepath=str(out/(name+'.png'))
    b.ops.render.render(write_still=True)
def clear():
    for obj in list(sc.objects):
        if obj.type=='MESH':b.data.objects.remove(obj,do_unlink=True)
def mat(m,bev=0):
    o=b.context.object;o.data.materials.append(m)
    if bev:
        md=o.modifiers.new('edge','BEVEL');md.width=bev;md.segments=3
    return o
def cube(x,y,z,w,l,h,m,bev=0):
    b.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
    o=b.context.object;o.dimensions=(w,l,h)
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return mat(m,bev)
def cyl(x,y,z,d,h,m,axis=False):
    b.ops.mesh.primitive_cylinder_add(vertices=48,radius=d/2,depth=h,location=(x,y,z))
    o=mat(m,.05)
    if axis:o.rotation_euler.x=rad(90)
    return o
def part(n,m,z,s='L'):
    b.ops.wm.stl_import(filepath=str(root/'hardware/stl'/(n+'.stl')))
    o=mat(m)
    xs,ys=zip(*geo[s]['outline'])
    x=(min(xs)+max(xs))/2
    y=(min(ys)+(0.8 if n.startswith('Base') else max(ys)))/2
    if n.startswith('Test'):x=y=0
    if n.startswith(('Plate','Carrier','TestCarrier','TestPlate','TestUSBTop','TestTRRSTop')):
        o.rotation_euler.x=rad(180);o.location=(x-128,y+128,z)
    else:o.location=(x-128,y-128,z)
    return o
def board(a,z=0):
    cube(a,-17.95,7+z,17,33,1.6,pcb,.18)
    cube(a,-3.7,7+z,9.2,7.5,3.4,alu,.7)
    cube(a,.05,7+z,7.9,.12,2.1,jack,.05)
    cube(a,.12,7+z,5.6,.12,.6,alu)
    cube(a,-15,8.35+z,7,7,1,jack,.2).rotation_euler.z=rad(45)
    for k in (-1,1):
        for i in range(13):
            cyl(a+7.25*k,-2.7-2.54*i,7.83+z,1.7,.1,gold)
            cyl(a+7.25*k,-2.7-2.54*i,7.89+z,1,.1,jack)
def pj(a,z=0):
    cube(a,-8,6.7+z,6.1,12.2,5,jack,.2)
    cyl(a,-1,6.7+z,5,2.2,jack,True)
    cyl(a,.11,6.7+z,3.55,.1,alu,True)
    cyl(a,.17,6.7+z,3.2,.1,jack,True)
def ties(x,y,half,w,z):
    for k in [-1,1]:cube(x+half*k,y,(z+.5)/2,.68,w,z-.5,tie,.2)
    cube(x,y,z,half*2+.6,w,.72,tie,.23)
    cube(x,y,.67,half*2+.6,w,.72,tie,.23)
def inserts(s):
    for x,y in geo[s]['bolts']:
        cyl(x,y,13.55,4.2,.22,gold);cyl(x,y,13.69,2.85,.1,jack)
def screws(s,z):
    for x,y in geo[s]['bolts']:
        cyl(x,y,z-7,3,14,alu);cyl(x,y,z+.45,5.7,.9,alu)
        cyl(x,y,z+1.15,4.7,.6,alu)
        cyl(x,y,z+1.48,2.3,.1,jack)
def run(t):
    clear()
    if t=='stack':
        part('BaseL',base,0);inserts('L');board(25,10);pj(120.5,10)
        part('CarrierL',car,86);part('PlateL',plate,156);screws('L',180)
        image('stack',(84,-61,89),(0.235,-1,.405),211,242,1792)
    if t in ['L','R']:
        a,d=(25,120.5) if t=='L' else (146.053,50.553)
        part('Base'+t,base,0,t);inserts(t);board(a);pj(d)
        ties(a,-24.45,9.95,2.4,8.5);ties(d,-8.1,4.2,1.9,9.7)
        image('map'+t,(85,-63,0),(0,0,1),180,135,1050)
    if t=='mx':
        part('TestCarrier',car,3.5)
        image('under',(0,0,1.75),(.0001,-.28,-1),30,30,670)
        part('TestPlate',plate,21)
        image('cell',(0,0,10),(.45,-1,.78),39,41,710)
    if t in ['usb','pj']:
        u=t=='usb';a=25 if u else 120.5
        part('BaseL',base,0)
        if u:board(a,11)
        else:pj(a,9)
        image('seat'+t,(a,-17 if u else -9,10),(.25,-1,1.6),52 if u else 36,45 if u else 31,720)
        clear()
        part('BaseL',base,0)
        if u:board(a)
        else:pj(a)
        part('CarrierL',car,24.1)
        image('window'+t,(a,0,12),(.25,1,.28),39,28,720)
    if t=='close':
        part('BaseL',base,0);board(25);pj(120.5);part('CarrierL',car,17.1);part('PlateL',plate,22.9);screws('L',20.9)
        image('closed',(83,-54,11),(.34,1,.49),211,109,1100)
        image('top',(85,-63,0),(0,0,1),180,135,1050)
for tag in sys.argv[sys.argv.index('--')+1:]:run(tag)
