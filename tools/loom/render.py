"""Render illustrative harnesses in the v2.2 CAD context. Run with blender -b -t 7 -P tools/loom/render.py -- L etc."""
from pathlib import Path
src=Path('tools')
exec((src/'render_case.py').read_text().split('def run(t):')[0])
import types
sys.path.insert(0,str(src.resolve()))
from design import point
from math import cos,sin,pi,radians
out=src.resolve()/'loom'
sc.cycles.samples=2
sc.cycles.max_bounces=2
for o in sc.objects:
    if o.type=='LIGHT':o.data.energy*=.42
sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.48
for pos,en in [((-170,90,-230),580000),((190,-190,-190),680000)]:
    b.ops.object.light_add(type='AREA',location=pos)
    o=b.context.object;o.data.energy=en;o.data.shape='DISK';o.data.size=190;view(pos,o)
green,blue,orange,black,silver,sock,brass,solder,gr,tape,red,yellow,deep=[color(*a) for a in [('009641',),('0054E8',),('E86818',.1),('090E19',),('D2D7E6',.82),('1D232D',),('BE7E27',.8),('A8B1C2',.7),('88B9B0',),('EDA032',),('E31918',),('FED600',),('323F56',)]]
from mathutils import Matrix
from collections import defaultdict
bag=defaultdict(lambda:[[],[]])
def add(m,v,f):
    verts,faces=bag[m];i=len(verts);verts.extend(v)
    faces.extend([tuple(a+i for a in t) for t in f])
def flush(label):
    for m,(v,f) in bag.items():
        mesh=b.data.meshes.new(label);mesh.from_pydata(v,[],f);mesh.update()
        obj=b.data.objects.new(label,mesh);sc.collection.objects.link(obj)
        obj.data.materials.append(m)
    bag.clear()
def tube(p,q,r,m,r1=None,sides=18):
    p,q=Vector(p),Vector(q);ax=q-p
    if ax.length<.0001:return
    ex=ax.orthogonal().normalized();ey=ax.cross(ex).normalized()
    v=[c+(ex*cos(i*2*pi/sides)+ey*sin(i*2*pi/sides))*rr for c,rr in [(p,r),(q,r1 if r1!=None else r)] for i in range(sides)]
    f=[tuple(reversed(range(sides))),tuple(range(sides,2*sides))]
    f.extend((i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides))
    add(m,v,f)
def ball(p,r,m):
    x,y,z=p
    for j in range(-4,4):
        a,b=j*pi/8,(j+1)*pi/8
        tube((x,y,z+r*sin(a)),(x,y,z+r*sin(b)),max(.0001,r*cos(a)),m,max(.0001,r*cos(b)),12)
def chain(points,r,m):
    for a,c in zip(points,points[1:]):tube(a,c,r,m)
    for p in points[1:-1]:ball(p,r,m)
def smooth(pts,r,m,d=2.2):
    v=[Vector(p) for p in pts];result=[v[0]]
    for a,k,c in zip(v,v[1:],v[2:]):
        p=k+(a-k).normalized()*min(d,(a-k).length*.44)
        q=k+(c-k).normalized()*min(d,(c-k).length*.44)
        result.extend(p*(1-t)**2+2*t*(1-t)*k+q*t*t for t in (0,.25,.5,.75,1))
    result.append(v[-1])
    chain(result,r,m)
def patch(coords,z0,z1,m):
    n=len(coords);v=[(x,y,z) for z in [z0,z1] for x,y in coords]
    f=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    add(m,v,f)
def local(s,i,u,v):
    x,y,a=point(s,i);a=rad(a)
    return 171.053-x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)
def world(x,y,z):return (171.053-x,-y,z)
def P(s,i,u,v,z):return world(*local(s,i,u,v),z)
def nodes(s):
    def col(i):return local(s,i,-5.09,-5.08)
    def row(i):return local(s,i,6.36,3.55)
    net={}
    for j in range(7):
        pts=[col(i) for i in range(j,35,7)]
        if j==6:
            if s=='L':pts=[col(6),(35.5,38),col(13),(30,46),(26,71),col(20),col(27),(14,96),col(34)]
            else:pts=[col(6),(125.4,36),col(13),(141,51),(141,64),col(20),col(27),(144,93),col(34)]
        if j==5 and s=='R':pts.insert(-1,(107,87))
        net['C'+str(j)]=pts
    for j in range(5):
        pts=[row(i) for i in range(j*7,j*7+7)]
        if s=='L':
            if j==0:pts[-1:]=[(52,24),(52,31),row(6)]
            if j==1:pts[-1:]=[(50,44),(50,61),(37,61),row(13)]
            if j==2:pts[-1:]=[(58,63),(47,66),(47,79),row(20)]
            if j==3:pts[-1:]=[(54,83),(39,89),row(27)]
            if j==4:pts[-2:]=[(64,101),(59,110),(50,113),row(33),(45,118),(35,122),row(34)]
        else:
            if j==0:pts[-1:]=[(121,31),row(6)]
            if j==2:pts[-1:]=[(123,64),(123,81),(132,87),row(20)]
            if j==3:pts[-1:]=[(122,89),(143,97),row(27)]
            if j==4:pts[-2:]=[(109,108),(125,106),row(33),(134,97),(144,100),row(34)]
        net['R'+str(j)]=pts
    return net
def matrix(s,stage=3):
    part('Carrier'+s,gr,17.1,s)
    for i in range(35):
        def p(u,v,z):return P(s,i,u,v,z)
        def poly(c,z0,z1,m):patch([p(x,y,0)[:2] for x,y in c],z0,z1,m)
        poly([(-4.52,-6.94),(-4.16,-7.21),(.68,-7.21),(1.2,-6.8),(2.47,-4.7),(4.92,-4.7),(5.48,-4.1),(5.48,-.77),(5.06,-.44),(2.32,-.44),(.4,-3.02),(-4.1,-3.02),(-4.52,-3.55)],14.47,16.18,sock)
        for u,v in [(-2.54,-5.08),(3.81,-2.54)]:
            tube(p(u,v,14.4),p(u,v,14.47),1.2,black)
            tube(p(u,v,14.35),p(u,v,14.42),.63,brass)
            tube(p(u,v,14.32),p(u,v,14.37),.42,black)
        for x,y in [(-5.09,-5.08),(6.36,-2.54)]:
            poly([(x-1.09,y-1.07),(x+1.09,y-1.07),(x+1.09,y+1.07),(x-1.09,y+1.07)],14.4,14.8,silver)
        if stage:
            a=p(6.36,-2.54,14.42);end=p(6.36,3.55,12.85)
            chain([a,p(6.36,-2.54,12.55),p(6.36,3.55,12.55),end],.23,silver)
            ball(p(6.36,-2.54,14.16),.73,solder)
            for y0,y1,r,r1,m in [(-1.38,-1.13,.62,.9,orange),(-1.13,1.4,.9,.9,orange),(1.4,2.1,.94,.94,black),(2.1,2.38,.9,.9,orange),(2.38,2.59,.9,.62,orange)]:
                tube(p(6.36,y0,12.55),p(6.36,y1,12.55),r,m,r1,26)
        if stage>=2:ball(p(6.36,3.55,12.79),.7,solder)
        if stage>=3:
            a=p(-5.09,-5.08,11.35)
            tube(a,p(-5.09,-5.08,14.52),.31,silver)
            ball(p(-5.09,-5.08,14.2),.73,solder);ball(a,.68,solder)
    flush('Kailh + 1N4148')
    for key,pts in nodes(s).items():
        isrow=key[0]=='R'
        if stage<(2 if isrow else 3):continue
        z,m=(12.85,green) if isrow else (11.35,blue)
        contacts=[local(s,i,6.36,3.55) if isrow else local(s,i,-5.09,-5.08) for i in range(35)]
        assert sum(t in contacts for t in pts)==(7 if isrow else 5)
        for a,c in zip(pts,pts[1:]):
            p,q=[Vector(world(*t,z)) for t in (a,c)]
            v=(q-p).normalized()
            tube(p,q,.205,silver)
            tube(p+v*(.95 if a in contacts else 0),q-v*(.95 if c in contacts else 0),.49,m)
            if a not in contacts:ball(p,.49,m)
    flush('Matrix')
def runloom(tag):
    clear()
    if tag in ['L','R','hero','macro','thumb','side','diodes','rows']:
        s='R' if tag=='R' else 'L'
        matrix(s,{'diodes':1,'rows':2}.get(tag,3))
        if tag in ['L','R']:image('loom'+tag,(85.5,-63,12),(0,.0001,-1),180,135,1400)
        if tag=='hero':image(tag,(82,-65,13),(-.28,.6,-.62),207,132,1380)
        if tag=='macro':image(tag,(71,-50,13),(.23,.41,-1),34,24,1080)
        if tag=='side':image(tag,(69,-53,13),(-.42,.97,-.39),39,21,1060)
        if tag=='thumb':image(tag,(132,-94,13),(-.12,.25,-1),76,60,980)
        if tag in ['diodes','rows']:image(tag,(73,-51,13),(0,.001,-1),59,42,780)
for tag in sys.argv[sys.argv.index('--')+1:]:runloom(tag)
