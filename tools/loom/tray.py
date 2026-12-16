"""Tray views. Copper paths are layout suggestions, not cable length templates."""
from pathlib import Path
exec(Path('tools/loom/render.py').read_text().split('for tag in sys.argv')[0])
def tray(s,lift=0):
    a,d=(25,120.5) if s=='L' else (146.053,50.553)
    part('Base'+s,base,0,s);inserts(s);board(a);pj(d)
    ties(a,-24.45,9.95,2.4,8.5);ties(d,-8.1,4.2,1.9,9.7)
    for k in (-1,1):
        for i in range(13):
            if k==-1 and i in (0,4):continue
            if k==1 and i not in (1,2,9,10,11,12) and not(i==4 and s=='L'):continue
            if k==-1 and i==3 and s=='L':continue
            ball((a+k*7.25,-2.7-2.54*i,8),.64,solder)
    if s=='L':
        smooth([(17.75,-7.78,8),(20,-8.1,8.6),(29,-9.6,8.6),(32.25,-12.86,8)],.35,red,1.5)
    else:
        chain([(a-7.25,-7.78,8),(a-7.25,-10.32,8)],.38,black)
    # TRRS cable ends represented as a bundle next to PJ. Individual lug order depends on jack.
    for j,m in enumerate([yellow,red,black]):
        x0=a+(-7.25 if j==0 else 7.25)
        y0=-2.7-2.54*(1 if j<2 else 2)
        sign=1 if s=='L' else -1
        z=3.82+.14*j
        x1=a+sign*(15+j)
        y1=-6.93-j*1.25
        if s=='R':y1=(-8.45,-6.42,-7.43)[j]
        pts=[(x0,y0,7.85),(x0,y0,4.05),(x0,y1,z),(x1,y1,z),(x1+8*sign,-16-j*1.5,z),(d-14*sign,-16-j*1.5,z),(d-sign*8,-11-j*1.35,6),(d-sign*3,-10.7-j*1.2,9.65)]
        smooth(pts,.46,m,2.4)
    flush('TRRS')
    # One flat fan on each side of the controller. Attach to the closest practical solder node.
    for group,n,m in [('R',5,green),('B',3,blue),('C',4,blue)]:
        for j in range(n):
            key=j if group!='C' else j+3
            isrow=group=='R'
            i=j*7 if isrow else (14+key if group=="B" else 7+key)
            u,v=(6.36,3.55) if isrow else (-5.09,-5.08)
            ex,ey,ez=P(s,i,u,v,12.85 if isrow else 11.35)
            left=group!='C'
            idx={'R':5,'B':10,'C':9}[group]+j
            ax=a+(-7.25 if left else 7.25);ay=-2.7-idx*2.54
            sign=-1 if left else 1
            r={'R':20.2,'B':14.7,'C':17.2}[group]-j*1.07
            tx=a+sign*r
            z={'R':4.1,'B':5.65,'C':4.35}[group]
            end=ey
            route=[(ax,ay,7.9),(ax,ay,6.1),(tx,ay,z),(tx,-40,z)]
            if s=='R':
                if group=='R':
                    route.extend([(tx,-49+1.1*j,z),(tx+6,-58+1.1*j,4.7),(150-j,-58+1.1*j,6.1),(156-j,-50+j*1.1,7.6),(158-j,ey,8.5)])
                elif group=='B':
                    route.extend([(tx,-67+1.2*j,z),(tx+8,-71+1.2*j,6.2),(ex,-68+1.2*j,8.2),(ex,ey,9.4)])
                else:
                    route.extend([(tx,-67+j*1.1,z),(tx-6,-75+j*1.1,4.7),(138,-75+j*1.1,5.1),(121,-65+j*1.1,6.2),(ex,-65+j*1.1,7.2),(ex,ey,7.65)])
                route.append((ex,ey,ez))
                smooth(route,.408,m,3.6)
                continue
            # Keep slack in the open well, clear of the board's rear stop.
            if lift:
                bend=-42-1.6*j
                route.extend([(tx,bend,z+1),(tx+2*sign,bend-5,15),(tx+2*sign,bend-4,ez+lift-5)])
            else:
                if group=='R':
                    route.extend([(tx,-54+j*1.1,z),(tx+3,-60+j*1.1,5),(tx+6,-59+j*1.1,6.8),(tx+7,-51+j*1.1,8.1)])
                if group=='B':
                    route.extend([(tx,-69+j*1.2,5.7),(tx+4,-75+j*1.2,6),(tx+14,-74+j*1.2,6.9),(tx+19,-68+j,7.7)])
                if group=='C':
                    route.extend([(tx,-66-j*1.2,4.4),(tx+6,-71-j*1.2,5.4),(tx+18+j*2.15,-70-j*1.2,6.2),(tx+24+j*2.2,-64-j*1.2,7.1)])
            high=lift+(8.3 if group=='R' else (9.5 if group=='B' else 7.65))
            if group=='R':
                route.extend([(tx+7,-47+1.1*j,high),(tx+7,ey,high)])
            if group=='B':
                route.extend([(ex,-62-j,high),(ex,ey,high)])
            if group=='C':
                route.extend([(ex,-59-j*1.3,high),(ex,ey,high)])
            route.append((ex,ey,ez+lift))
            smooth(route,.408,m,3.6)
    flush('Flex tails')
    if not lift:
        for xx,yy,w,z in [(7,-37,6.0,4.59),(11.3,-43,3.8,6.14),(40.65,-47,5.8,4.84)]:
            cube(xx+a-25,yy,z,w,3,.1,tape)
def make(t):
    clear()
    if t=='right':
        tray('R');image('right',(85,-63,0),(0,0,1),180,135,1080)
    if t=='open':
        lift=26
        matrix('L')
        for o in list(sc.objects):
            if o.type=='MESH':o.location.z+=lift
        tray('L',lift)
        image('raise',(77,-53,21),(-.49,-1,.27),207,108,1320)
    if t in ['tray','detail','iso']:
        tray('L')
        if t=='tray':image('tray',(85,-63,0),(0,0,1),180,135,1220)
        if t=='detail':image('detail',(31,-27,4),(-.22,-.38,1),72,58,1000)
        if t=='iso':image('iso',(71,-47,7),(-1,-.28,.97),162,137,1000)
for tag in sys.argv[sys.argv.index('--')+1:]:make(tag)
