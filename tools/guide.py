from design import *
import cairo as cr
from math import pi,cos,sin,radians
W,H=1188,840
pdf=cr.PDFSurface(str(D.parent/'docs/ru/Redox-1u-22-Manual-RU.pdf'),297*72/25.4,210*72/25.4)
pdf.set_metadata(cr.PDF_METADATA_TITLE,'Redox 1u  •  Сборка, пайка и Vial  /  2.2')
pdf.set_metadata(cr.PDF_METADATA_AUTHOR,'Redox 1u  /  Мастерская')
g=cr.Context(pdf);g.scale(72/101.6,72/101.6)
g.set_line_cap(1);g.set_line_join(1)
ink='122A36';mut='4E6673';soft='EAF1F2';hair='CBDADB';white='FFFFFF';paper='FAFBF8';mint='BFF1DD';teal='006C63';blue='1364C2';green='078053';red='CD3535';yellow='F2C629';amber='906006';black='171C23';gray='8899A2';cream='FFF1D8';bad='FCEAE6';pale='E1EEFF';pg=0
def rgb(col):g.set_source_rgb(*[int(col[i:i+2],16)/255 for i in [0,2,4]])
def paint(fill,edge=None,lw=1):
    if fill:rgb(fill);g.fill_preserve()
    if edge:rgb(edge);g.set_line_width(lw);g.stroke()
    else:g.new_path()
def rect(x,y,w,h,f,r=0,e=None,lw=1):
    g.new_path()
    if not r:g.rectangle(x,y,w,h)
    else:
        for xx,yy,b in [(x+w-r,y+r,-90),(x+w-r,y+h-r,0),(x+r,y+h-r,90),(x+r,y+r,180)]:g.arc(xx,yy,r,radians(b),radians(b+90))
        g.close_path()
    paint(f,e,lw)
def dot(x,y,r,f,e=None,lw=1):
    g.new_path();g.arc(x,y,r,0,2*pi);paint(f,e,lw)
def path(pts,c=ink,lw=2,fill=None):
    g.new_path();g.move_to(*pts[0])
    for pt in pts[1:]:g.line_to(*pt)
    if fill:g.close_path()
    paint(fill,c,lw)
def line(x,y,a,b,c=hair,lw=1.5):path([(x,y),(a,b)],c,lw)
def font(size,b=0,mono=0):
    g.select_font_face('Noto Sans Mono' if mono else 'Noto Sans',0,int(bool(b)));g.set_font_size(size)
def txt(x,y,s,size=18,c=ink,b=0,align='l',mono=False,fit=None):
    s=str(s).replace('↗','›')
    def select(sz):
        font(sz,b,mono)
        if any(u in s for u in '→↑↓←↔'):
            g.select_font_face('Liberation Sans',0,int(bool(b)));g.set_font_size(sz)
    select(size);w=g.text_extents(s).x_advance
    if fit and w>fit:
        if w>1.17*fit:print('shrink',pg,s[:36],round(fit/w,2))
        select(size*fit/w);w=g.text_extents(s).x_advance
    if any(v[0]==0 for v in g.get_scaled_font().text_to_glyphs(x,y,s,False)):print('glyph missing',pg,s)
    x-=w*(0.5 if align=='c' else 1 if align=='r' else 0)
    rgb(c);g.move_to(x,y);g.show_text(s)
def para(x,y,s,w,size=17,c=mut,space=1.42,b=0):
    font(size,b);linebuf=''
    for k in s.split(' '):
        if linebuf and g.text_extents(linebuf+' '+k).x_advance>w:
            txt(x,y,linebuf,size,c,b);linebuf='';y+=size*space
        linebuf+=(' ' if linebuf else '')+k
    txt(x,y,linebuf,size,c,b);return y
def badge(x,y,w,s,bg=teal,fg=white,h=31,size=15):
    rect(x,y,w,h,bg,7);txt(x+w/2,y+h*.68,s,size,fg,1,'c',True,w-10)
def card(x,y,w,h,title,body,bg=soft,size=17):
    rect(x,y,w,h,bg,13);txt(x+20,y+33,title,20,ink,1,fit=w-40)
    end=para(x+20,y+65,body,w-40,size,ink)
    if end>y+h-9: print('card overflow',pg,title,round(end-y-h))
def step(x,y,w,n,title,body,sz=17):
    dot(x+17,y-5,17,teal);txt(x+17,y+1,n,16,white,1,'c')
    txt(x+48,y+1,title,20,ink,1,fit=w-50)
    return para(x+48,y+30,body,w-50,sz)
def start(section,title,sub,night=False):
    global pg
    pg+=1
    pdf.add_outline(0,f"{pg:02d}   {title or 'Redox 1u  /  Содержание'}",f"page={pg}",0)
    rect(0,0,W,H,ink if night else paper)
    tag= mint if night else teal
    txt(45,43,'REDOX   /   1u     +     2.2',16,tag,1,mono=1)
    txt(1143,43,section.upper(),15,tag,1,'r',1)
    line(45,60,1143,60,'466371' if night else hair)
    if title:txt(45,111,title,37,white if night else ink,1,fit=1098)
    if sub:txt(46,145,sub,18,mint if night else mut,fit=1090)
def finish(note='',night=False):
    col='BED4DB' if night else mut
    line(45,785,1143,785,'466371' if night else hair)
    txt(45,813,note or 'REDOX 1u   /   RP2040    •    Kailh MX    •    Vial',14,col,fit=988)
    txt(1143,813,'%02d   /   22'%pg,15,col,1,'r',True)
    g.show_page()
def local(s,i,u,v,back=True):
    x,y,a=point(s,i);a=radians(a)
    if back:x=171.053-x
    else:a=-a
    return (x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a))
def profile(s,back=False,fill=soft,stroke=hair):
    def xy(x,y):return (171.053-x if back else x,-y)
    path([xy(*p) for p in geom[s]['outline']],stroke,.42,fill)
    for p in geom[s]['bolts']:dot(*xy(*p),2,white,gray,.45)
def keys(s,x,y,scale,mode='top',layer=0):
    g.save();g.translate(x,y);g.scale(scale,scale)
    back=mode=='back'
    profile(s,back,'F0F4F3' if back else 'D6E4E4',gray)
    for i in range(35):
        xx,yy,a=point(s,i);g.save();g.translate(*local(s,i,0,0,back));g.rotate(radians(a if back else -a))
        w=14.1 if back else (27 if i in (13,33,34) else 22.5 if i in (7,14,21,32) else 17.4)
        h=14.1 if back else 17.4
        if mode=='back':rect(-w/2,-h/2,w,h,white,1,'A4B8C0',.32)
        elif mode=='plate':rect(-7,-7,14,14,paper,.4,gray,.4)
        else:
            leg=legend(s,i,layer)
            bg=white
            if leg in ['W','A','S','D']:bg='F6DFAA'
            if leg in ['Nav','H','J','K','L']:bg='DDE8FB'
            if leg in ['←','↓','↑','→']:bg='B7E5D6'
            if layer:bg=white if leg=='·' else mint
            rect(-w/2,-h/2+.68,w,h,'91A9AE',2.45)
            rect(-w/2,-h/2,w,h,bg,2.4,'819DA4',.32)
            if mode=='cover':
                # Legends stay upright on the two vertical auxiliary keys.
                if i==13:
                    g.rotate(pi/2); w,h=h,w
                second=ru.get(layers[0][s][i],'')
                if second:
                    txt(-w/2+1.6,-h/2+6,leg,5.6,ink,1,fit=w-3)
                    txt(w/2-1.6,h/2-2,second,4.4,mut,0,'r',fit=w-3)
                    if leg in 'HJKL':txt(-w/2+1.3,h/2-2,legend(s,i,2),4,blue)
                elif leg in '←↓↑→':txt(0,2.4,leg,9.3,ink,1,'c')
                else:txt(0,1.8,leg,5.1,ink,1,'c',fit=w-2.3)
            elif mode=='top':
                txt(0,.15,leg,4.55,ink,1,'c',fit=w-2)
                txt(0,5.5,s+code(i),3.35,teal,0,'c',1)
            elif leg in '←↓↑→':txt(0,2.5,leg,10,ink,1,'c')
            else:txt(0,1.8,leg,5.5,teal if leg!='·' else gray,1,'c',fit=w-2)
        g.restore()
    if back:
        def col(i):return local(s,i,-5.09,-5.08)
        def row(i):return local(s,i,6.36,3.55)
        def pad(i):return local(s,i,6.36,-2.54)
        for j in range(7):
            pts=[col(i) for i in range(j,35,7)]
            if j==6:
                if s=='L':pts=[col(6),(35.5,38),col(13),(30,46),(26,71),col(20),col(27),(14,96),col(34)]
                else:pts=[col(6),(125.4,36),col(13),(141,51),(141,64),col(20),col(27),(144,93),col(34)]
            if j==5 and s=='R':pts.insert(-1,(107,87))
            path(pts,white,1.75);path(pts,blue,1.02)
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
            path(pts,white,1.9);path(pts,green,1.04)
        for i in range(35):
            g.save();g.translate(*local(s,i,0,0));g.rotate(radians(point(s,i)[2]))
            line(6.36,-2.54,6.36,3.55,white,1.85)
            line(6.36,-2.54,6.36,3.55,ink,.5)
            rect(5.42,-.97,1.88,3.32,'FFBD77',.4,ink,.22)
            rect(5.42,1.24,1.88,.72,black)
            g.restore()
            dot(*col(i),1.48,blue,white,.37);dot(*pad(i),1.07,ink,white,.28);dot(*row(i),1.17,green,white,.28)
        for i in range(35):
            ax,ay=local(s,i,-.6,-.6)
            rect(ax-4.1,ay-3,8.2,5.65,white,.6)
            sym=legend(s,i)
            txt(ax,ay-.33,'Spc' if sym=='Пробел' else sym,4.35 if sym in '←↓↑→' else 2.95,ink,1,'c',fit=8)
            txt(ax,ay+2.18,code(i),2.45,mut,1,'c',1)
        # Flying leads are labelled at the edge, with the controller shown separately.
        for j,pin in enumerate(cols):
            cx,cy=col(j)
            path([(cx,cy),(cx,-1)],white,1.72)
            path([(cx,cy),(cx,-1)],blue,.94)
            dot(cx,cy,1.39,blue,white,.28)
            rect(cx-7.7,-10.65,15.4,9.3,blue,1.45)
            txt(cx,-7,'C'+str(j),3.25,white,1,'c',1)
            txt(cx,-2.62,'GP'+str(pin),3.84,white,1,'c',1)
        for j,pin in enumerate(rows):
            rx,ry=row(7*j);bx=170.55 if s=='L' else -.5
            z=ry if s=='L' else ry+2.7
            seg=[(rx,ry),(rx,z),(bx,z)]
            path(seg,white,1.93);path(seg,green,.99)
            dot(rx,ry,1.17,green,white,.26)
            rect(bx-6.75,z-4.65,13.5,9.3,green,1.35)
            txt(bx,z-.96,'R'+str(j),3.25,white,1,'c',1)
            txt(bx,z+3.33,'GP'+str(pin),3.84,white,1,'c',1)
    g.restore()
def wire(x,y,w,c):
    if c==yellow:line(x,y,x+w,y,amber,9)
    line(x,y,x+w,y,c,7)
    for a in [x,x+w]:dot(a,y,5.2,c,amber if c==yellow else c,1)
def link(x,y,label,url,w=470):
    g.tag_begin(cr.TAG_LINK,"uri='"+url+"'")
    txt(x,y,label,17,teal,1,fit=w);g.tag_end(cr.TAG_LINK)
def table(x,y,w,titles,lines,ratios,hh=37,sz=16):
    for j,cells in enumerate([titles]+lines):
        rect(x,y+j*hh,w,hh,ink if j==0 else (white if j%2 else soft),4)
        left=x
        for n,(s,f) in enumerate(zip(cells,ratios)):
            txt(left+12,y+j*hh+.66*hh,s,sz,white if not j else (teal if n==0 else ink),int(j==0 or n==0),fit=w*f-19)
            left+=w*f
# 01
start('Руководство   /   70 клавиш','','',True)
txt(44,150,'Redox 1u',76,white,1)
txt(48,198,'Сборка корпуса, пайка и настройка Vial',31,mint,1)
txt(1140,139,'RP2040   ×   2',25,white,1,'r',1)
txt(1140,182,'5 × 7   /   COL2ROW',19,'BBD0D8',1,'r',1)
keys('L',75,237,2.9,'cover');keys('R',616,237,2.9,'cover')
for j,(num,name) in enumerate([('02','Детали'),('03–04','Плата и TRRS'),('05','Сторона GP1'),('06–09','Пайка'),('10–16','Корпус'),('17–22','Vial и бирки')]):
    x=48+183*j
    g.tag_begin(cr.TAG_LINK,f"page={int(num[:2])} rect=[{x} 650 174 75]")
    txt(x,680,num,18,mint,1,mono=1);txt(x,711,name,20,white,1);g.tag_end(cr.TAG_LINK)
txt(48,760,'Перед любым подключением или отключением TRRS выньте USB из обеих половин.',19,'FFDF8D',1)
finish('Проводная сборка  •  Без печатной платы матрицы  •  Сторона по GP1  •  Пять цветов провода',True)
# 02
start('Комплект   /   до пайки','Что разложить на столе','На каждую половину приходится 35 переключателей, 35 сокетов и 35 диодов. В таблице указано количество на обе стороны.')
table(46,177,614,['Деталь','Всего','Как проверить'],[
['RP2040 Pro Micro','2','Два ряда по 13 отверстий, стр. 3'],
['Kailh MX CPG151101S11','70','Посадка в TestCarrier'],
['Переключатели MX','70','Ножки входят без изгиба'],
['Диоды 1N4148','70','Выводные, с полосой на катоде'],
['Колпачки','70','56 × 1u, 8 × 1,25u, 6 × 1,5u'],
['Гнёзда 3,5 мм TRRS','2','Определить выводы по кабелю'],
['Кабель TRRS ↔ TRRS','1','Прямой, четыре контакта'],
['USB-C для данных','1','Должен передавать данные'],
['Втулки M3 Ø4,2 × 8','14','Латунь под термоустановку'],
['Винты M3 × 14','14','ISO 7380-1, по 7 на сторону'],
['Нейлоновые стяжки','4','2 до 2,5 мм и 2 по 1,8–2 мм']
],[.39,.12,.49],38,16)
card(46,654,614,108,'Инструменты','Мультиметр, паяльник с подставкой, припой, флюс, пинцет, кусачки, стриппер, тонкий гибкий провод и термоусадка.',soft,16)
for k,(name,size,ex) in enumerate([('Plate','5,8','пластина под MX'),('Carrier','3,5','держатель сокетов'),('Base','13,6','основание')]):
    g.save();g.translate(689,177+128*k);g.scale(1.38,.79);g.transform(cr.Matrix(1,0,.32,1,0,0))
    profile('L',False,['C5D6EB','AADFD4','79999F'][k])
    if k!=2:
        for i in range(35):
            g.save();g.translate(*point('L',i)[:2]);g.rotate(-radians(point('L',i)[2]))
            if k==0:rect(-7,-7,14,14,paper,.6)
            else:rect(-6,-5,12,7,teal,2);dot(0,0,2.1,white)
            g.restore()
    g.restore();txt(975,213+128*k,name,21,ink,1);txt(975,238+128*k,ex,15,mut,fit=168);txt(975,261+128*k,size+' мм',16,teal,1)
card(688,574,455,188,'Сначала сухая примерка','Проверьте TestUSB с верхом и кабелем, TestTRRS с верхом, пару TestPlate и TestCarrier и посадку втулок на TestM3. Не ставьте всю партию, пока один узел собирается с усилием.',cream,16)
finish('В сборе 22,9 мм без колпачков и ножек. Используйте отдельные файлы L и R из версии 2.2. Детали не зеркалить.')
# 03
start('Электрика   /   контроллер','Куда припаять провода на RP2040','Вид со стороны кнопок, USB-C сверху. Матрица и TRRS одинаковы. Перемычки GP1 различаются, см. стр. 5.')
pad_rows=[['10','0','1','G','G','2','3','4','5','6','7','8','9'],['11','5V','G','RST','3V3','29','28','27','26','22','20','23','21']]
def controller():
    x,y=475,194
    rect(x,y,238,475,'24383D',12);rect(x+64,y-18,110,69,'99AEB6',9,ink)
    rect(x+74,y-11,90,16,'314550',6);txt(x+119,y+37,'USB-C',16,ink,1,'c')
    for d,name in [(60,'BOOT'),(178,'RESET')]:
        rect(x+d-23,y+112,46,57,'8FA7AA',5)
        dot(x+d,y+140,15,'344349')
        txt(x+d,y+190,name,13,white,1,'c')
    g.save();g.translate(x+119,y+303);g.rotate(pi/4);rect(-61,-61,122,122,'0F1C23',6,'4B646A',2);g.restore()
    txt(x+119,y+308,'RP2040',17,mint,1,'c',1)
    for k in range(5):dot(x+51+34*k,y+453,8,ink,'CDBD93',3)
    txt(x+119,y+429,'12   13   14   15   16',12,white,0,'c',1)
    for side,labels2 in enumerate(pad_rows):
        for j,lab in enumerate(labels2):
            pin='GP'+lab if lab.isdigit() else lab
            sig=next((k for k,v in pins.items() if 'GP'+str(v)==pin),'')
            col=green if sig.startswith('R') else blue if sig else gray
            if pin=='GP0':sig='DATA';col=yellow
            if pin=='G' and side==1:sig='GND';col=black
            if pin=='5V':sig='+5 V';col=red
            disabled=lab in ['26','27','28','29']
            px=x+(219 if side else 19);py=y+21+36*j
            if sig:
                nm={green:'Зелёный',blue:'Синий',red:'Красный',yellow:'Жёлтый',black:'Чёрный'}[col]
                if sig=='DATA':nm+='  /  Ring 2'
                if sig=='+5 V':nm+='  /  Tip'
                if sig=='GND':nm+='  /  Sleeve'
                a=962 if side else 226
                wire(px,py,a-px,col)
                badge(725 if side else 387,py-15,76,pin,col,ink if col==yellow else white,30,18)
                badge(877 if side else 236,py-15,76,sig,col,ink if col==yellow else white,30,17)
                txt(977 if side else 211,py+6,nm,17,amber if col==yellow else col,1,'l' if side else 'r',fit=164)
            else:
                if disabled:rect(724,py-14,418,28,bad,6)
                txt(761 if side else 425,py+5,pin,15,red if disabled else mut,1,'c',True)
                if pin=='GP1':
                    badge(232,py-14,142,'L / R   стр. 5',teal,h=28)
                    badge(387,py-15,76,pin,teal,h=30,size=18)
                if disabled:txt(903,py+5,'×    НЕ ПАЯТЬ',14,red,1,mono=True)
            dot(px,py,9.3,col if sig else '122128','EDCF94',2.5)
            if sig:dot(px,py,3.8,white)
controller()
txt(48,198,'ЛЕВЫЙ РЯД ПЛОЩАДОК',15,mut,1,mono=True)
txt(1142,198,'ПРАВЫЙ РЯД ПЛОЩАДОК',15,mut,1,'r',True)
para(49,323,'L   GP1 к 3V3, красный. R   GP1 к G, чёрный. См. стр. 5. Бирки на стр. 22.',300,15,mut,1.32)
txt(881,339,'G на плате означает GND.',15,mut,1)
rect(46,689,1097,78,cream,12)
txt(66,717,'Проверьте питание до пайки красного провода',18,ink,1)
txt(66,747,'Проверьте питание через 5V по стр. 4. Перемычку GP1 слева паяйте только к 3V3. Не подавайте 5 В на GPIO. GP26–GP29 не используйте.',16,ink,fit=1053)
finish('RP2040 Pro Micro USB-C. Подпишите оба конца проводов до пайки. GP20 и GP23 идут именно в этом порядке.')
# 04
start('Электрика   /   кабель','Как соединить половины через TRRS','Назначение контактов выбрано для этой сборки. Даже похожее гнездо другой модели может иметь другой порядок ножек.')
rect(45,170,1098,244,soft,14)
txt(72,203,'Штекер 3,5 мм',20,ink,1)
txt(72,230,'Считать от кончика к кабелю',16,mut)
line(868,253,1097,253,black,22);rect(728,211,235,84,ink,18)
for j in range(4):line(883+j*16,224,883+j*16,282,'4A6069',5)
rect(413,232,330,42,black,3)
path([(310,253),(331,232),(359,232),(373,239),(391,232),(410,232),(410,274),(391,274),(373,267),(359,274),(331,274)],ink,1.3,red)
for x,w,c in [(422,88,gray),(522,88,yellow),(622,106,'303D46')]:rect(x,232,w,42,c,2,ink)
for x,c,sig,sub,tx in [(360,red,'T   /   Tip','5V',256),(466,gray,'R1   /   Ring 1','свободно',461),(566,amber,'R2   /   Ring 2','GP0',684),(676,black,'S   /   Sleeve','GND',903)]:
    path([(x,278),(x,291),(tx,318),(tx,328)],c,2)
    txt(tx,352,sig,17,ink,1,'c',True);txt(tx,384,sub,20,c if c!=gray else mut,1,'c')
rect(46,435,506,36,ink,6)
txt(61,459,'Вывод слева',16,white,1);txt(300,459,'TRRS',16,white,1,'c');txt(536,459,'Вывод справа',16,white,1,'r')
for j,(pin,seg,co) in enumerate([('5V *','Tip',red),('—','Ring 1   /   свободен',gray),('GP0','Ring 2',yellow),('GND','Sleeve',black)]):
    yy=492+j*38
    if co!=gray:
        wire(102,yy,396,co)
        badge(46,yy-14,84,pin,co,ink if co==yellow else white,28)
        badge(468,yy-14,84,pin,co,ink if co==yellow else white,28)
    rect(190,yy-15,220,30,paper,4)
    txt(300,yy+6,seg,16,amber if co==yellow else co,1,'c')
para(47,650,'* По схеме модуля проверьте выход 5V от USB и вход 5V второй платы. Для смены стороны проверьте обратное направление. Пока нет подтверждения, оставьте Tip отключённым.',500,15,mut,1.32)
step(583,457,555,1,'Отключите обе платы от USB','Прозвоните кабель отдельно. Каждый участок штекера должен звониться только на такой же участок другого конца. Кабель TRS с двумя кольцами изоляции не подходит.',16)
step(583,575,555,2,'Найдите ножки каждого гнезда','Вставьте кабель в одно гнездо до конца. Один щуп приложите к T свободного штекера, вторым найдите его ножку. Повторите для R1, R2 и S. Пометьте ножки, затем проверьте второе гнездо.',16)
rect(46,719,1097,49,bad,10)
txt(594,750,'Снимайте питание перед подключением и снятием TRRS. При соединённых половинах используйте один USB.',18,red,1,'c',fit=1050)
finish('Не подключайте наушники или аудиоустройства. При пайке извлеките кабель. После пайки снова проверьте все линии.')
# 05
start('Электрика   /   сторона по GP1','По одной перемычке на каждую плату','Вид со стороны кнопок. USB-C сверху на обеих платах. Показаны верхние шесть площадок каждого ряда. Отсоедините USB и TRRS.')
for k,side in enumerate('LR'):
    x=45+558*k
    rail,cname=jumpers[side]
    color=black if k else red
    rect(x,173,540,405,soft,14)
    badge(x+18,190,43,side,ink,h=37,size=22)
    txt(x+74,217,'Правая половина' if k else 'Левая половина',22,ink,1)
    badge(x+349,190,173,'GP1  →  '+rail,color,h=37,size=19)
    cx=x+270
    rect(cx-116,262,232,272,'234249',13)
    rect(cx-57,243,114,71,'AAC3C9',9,ink,2)
    rect(cx-47,252,94,15,'344651',5)
    txt(cx,295,'USB-C',17,ink,1,'c')
    for bx,label in [(cx-48,'BOOT'),(cx+48,'RESET')]:
        rect(bx-22,438,44,48,'9CABB0',4);dot(bx,462,14,'314348')
        txt(bx,511,label,13,white,1,'c',True)
    contacts={}
    for colnum,labels in enumerate(pad_rows):
        for n,label in enumerate(labels[:6]):
            nm='GP'+label if label.isdigit() else label
            px=cx+(94 if colnum else -94);py=287+n*44
            if (not colnum and nm=='GP1') or (not colnum and n==3 and rail=='GND' and nm=='G') or (colnum and rail=='3V3' and nm=='3V3'):
                contacts['GND' if nm=='G' else nm]=(px,py)
                active=True
            else:active=False
            dot(px,py,11,ink,'EDCF94',3)
            labx=px+(22 if colnum else -118)
            if active:badge(labx,py-16,96,'GND' if nm=='G' else nm,color,h=32,size=18)
            else:txt(labx+48,py+6,nm,17,mut,1,'c',1)
    assert contacts['GP1']==(cx-94,375) and contacts[rail]==((cx-94,419) if k else (cx+94,463))
    route=[contacts['GP1']]
    if not k:route.extend([(cx-63,375),(cx-28,406),(cx+65,406),(cx+76,430),(cx+76,463)])
    route.append(contacts[rail])
    path(route,white,12);path(route,color,8)
    for a,b in (route[0],route[-1]):dot(a,b,11,color,white,2);dot(a,b,3,white)
    txt(cx,561,('Чёрный провод   •   GP1 и G сразу под ним' if k else 'Красный провод   •   GP1 и 3V3 под RST'),17,color,1,'c')
for j,(title,body) in enumerate([
('Найдите GP1','GP1 находится сразу под GP0. На плате L пятый контакт справа сверху — 3V3. На R возьмите G под GP1. Используйте изолированный провод.'),
('Проверьте без питания','Прозвоните обе перемычки отдельно. Исключите замыкание GP1 с GP0 и 5V, а также 3V3 с GND. Пометьте платы L и R.'),
('Один UF2 на обе платы','При запуске GP1 задаёт сторону. USB выбирает ведущую плату. Смена стороны USB допустима после проверки питания по стр. 4.')]):
    card(45+370*j,594,358,174,title,body,cream if not j else soft,15.5)
finish('Никогда не соединяйте GP1 с 5V. Не соединяйте GP1 двух плат между собой. К TRRS идут GP0, 5V и GND.')
# 06
start('Матрица   /   один узел','Один сокет, один диод','Вид со стороны пайки. Для каждой клавиши ток проходит от столбца через переключатель и диод к ряду. Режим COL2ROW.')
rect(45,176,1098,289,soft,16)
txt(72,213,'Синий  •  C4  /  GP20',19,blue,1)
line(136,243,136,411,blue,8)
line(136,298,323,298,blue,7)
dot(136,298,8,blue)
rect(303,252,282,123,ink,23)
rect(333,300,104,75,soft,14)
rect(311,278,41,40,'C8D1D1',5)
rect(532,318,41,40,'C8D1D1',5)
dot(331,298,11,blue);dot(553,338,11,white)
dot(390,279,13,soft);dot(493,326,13,soft)
txt(470,278,'Kailh',18,white,1)
line(553,338,763,338,ink,5);line(839,338,1021,338,green,6);rect(719,315,144,46,'FFB375',14,ink,2)
rect(822,315,17,46,black)
line(1021,243,1021,411,green,8);dot(1021,338,9,green)
txt(1010,213,'Зелёный  •  R2  /  GP4',19,green,1,'c')
txt(795,287,'1N4148',21,ink,1,'c',True)
txt(699,392,'A  •  анод',16,mut,1,'c')
txt(881,392,'K  •  катод',16,mut,1,'c')
path([(828,368),(828,410),(928,410),(964,410)],ink,1.7)
txt(889,442,'Полоса к зелёному проводу',17,green,1,'c')
txt(441,426,'Пример R24  /  J  •  О',17,ink,1,'c')
step(47,506,524,1,'Залудите выводы','Возьмите один пробный узел. Залудите концы проводов и лепестки. Не допускайте попадания припоя в пружинные контакты. Дайте пластику остыть.',16)
step(47,627,524,2,'Подключите синий провод','На схемах синий кружок — прямое соединение с общей линией C. Выключатель симметричен электрически. Сам сокет ставьте по форме кармана.',16)
step(606,506,523,3,'Припаяйте анод к другому лепестку','Анод — конец без полосы. Конец с полосой соедините с зелёной шиной R. Каждый из семи диодов одного ряда подключайте к ней отдельно.',16)
step(606,627,523,4,'Проверьте до подключения платы','В режиме проверки диодов поставьте красный щуп на C, чёрный на R. С нажатым свичем будет прямое падение напряжения, в обратную сторону — обрыв.',16)
finish('С ненажатой клавишей — обрыв в обе стороны. Цвета щупов мультиметра и цвета проводов матрицы имеют разный смысл.')
# 07–08
for s,name in [('L','Левая'),('R','Правая')]:
    start('Матрица   /   '+s+'   •   вид снизу',name+' половина со стороны пайки','Переверните держатель слева направо, оставив кромку с разъёмами сверху. Цифры под символом обозначают ряд и столбец.')
    rect(43,172,751,584,white,14,hair)
    txt(762 if s=='R' else 67,205,'USB ↑',14,mut,1,'r' if s=='R' else 'l')
    keys(s,76,222,4,'back')
    # scale marker below the drawing, on the outside of the thumb cluster
    x=90 if s=='R' else 563
    line(x,703,x+160,703,mut,1.5)
    for off in range(0,161,40):line(x+off,697,x+off,709,mut,1.5)
    txt(x+80,732,'40 мм',15,mut,1,'c')
    txt(820,197,'К выводам RP2040',21,ink,1)
    for j,(sig,pin) in enumerate(pins.items()):
        co=green if j<5 else blue
        y=227+30*j+(8 if j>=5 else 0)
        wire(831,y,276,co)
        badge(847,y-13,55,sig,co,h=26,size=15)
        badge(1030,y-13,67,'GP'+str(pin),co,h=26,size=15)
        rect(918,y-11,95,22,paper,4)
        txt(966,y+5,'зелёный' if j<5 else 'синий',15,co,1,'c')
    for j,(co,sig,ends) in enumerate([(yellow,'GP0','Ring 2'),(red,'5V','Tip'),(black,'GND','Sleeve')]):
        yy=608+j*30
        wire(830,yy,58,co)
        txt(909,yy+5,sig,16,ink,1,mono=1)
        txt(1000,yy+5,'TRRS  /  '+ends,15,ink,1)
    co=red if s=='L' else black
    wire(830,699,58,co)
    txt(909,704,'GP1',16,ink,1,mono=1)
    txt(1000,704,jumpers[s][0]+'  /  стр. 5',16,co,1)
    para(822,735,'Чёрная точка — анод. На пересечениях без точек изолируйте провода.',313,15,mut,1.3)
    finish('A4 при 100 % без подгонки. Spc — пробел. Чёрная полоса на диоде обозначает катод. При укладке обходите стойки.')
# 09
start('Матрица   /   монтажный лист','Двенадцать линий на каждой половине','Повторите таблицу дважды. На левой стороне добавляйте к номеру L, на правой — R. Галочку ставьте после прозвонки.')
for h,(x,name) in enumerate([(46,'Линия'),(153,'Вывод'),(281,'Контакты одной цепи'),(995,'Слева'),(1077,'Справа')]):
    txt(x,192,name,16,mut,1)
for j,(sig,pin) in enumerate(pins.items()):
    r=sig[0]=='R';co=green if r else blue;idx=int(sig[-1])
    ids=range(idx*7,idx*7+7) if r else range(idx,35,7)
    y=205+j*38+(10 if not r else 0)
    rect(45,y,1098,35,'E7F5EB' if r else pale,5)
    badge(53,y+3,67,sig,co,h=29)
    badge(139,y+3,88,'GP'+str(pin),co,h=29,size=17)
    line(227,y+17,296+96*(len(ids)-1),y+17,co,4)
    for k,i in enumerate(ids):
        x=296+96*k;rect(x-21,y+4,42,27,white,6);txt(x,y+24,code(i),17,ink,1,'c',1)
    for x in (1009,1092):rect(x,y+8,19,19,white,3,mut,1.3)
card(45,686,1098,85,'Пример для R24   /   основная клавиша J','Один лепесток соедините с синим C4 → GP20. Второй через свой диод, полосой к зелёному R2 → GP4. Адрес Vial — 7,4.',soft,16)
finish('Каждый ряд объединяет 7 катодов. Каждый столбец соединяет 5 свободных лепестков. Между половинами линии матрицы не соединять.')
# 10
start('Корпус   /   подготовка','Сначала проверьте семь образцов','Начните с папки 3MF/03_Samples. Размеры гнезда, втулок, сокета и USB-C требуют примерки до печати двух корпусов.')
for i,(a,b) in enumerate([('Материал','PLA'),('Сопло','0,4 мм'),('Слой','0,2 мм'),('Периметры','4'),('Масштаб','100 %')]):
    x=46+221*i
    rect(x,171,211,79,ink,11)
    txt(x+16,199,a,16,mint,1)
    txt(x+16,231,b,24,white,1)
table(46,275,1096,['Пробники','Что проверить до печати','Схема'],[
    ['TestUSB + TestUSBTop','Просвет 18,1 мм, пайка снизу и на торце, кабель и стяжка','стр. 14'],
    ['TestTRRS + TestTRRSTop','Посадка PJ, полный ход штекера и лента между выводами','стр. 14'],
    ['TestCarrier + TestPlate','Вход под перемычку, доступ к лепесткам и смена свича','стр. 15'],
    ['TestM3','Втулка Ø4,2 × 8 мм сидит заподлицо и не проворачивается','стр. 11, 16']
],[.30,.57,.13],43,16)
card(46,509,532,152,'После примерки   /   6 деталей','Возьмите Base, Carrier и Plate из 01_Left и 02_Right по одному экземпляру. Не отражайте модели. Base печатается дном вниз, Plate лицом вниз, Carrier перемычками вверх.',soft,16)
card(593,509,549,152,'Перед запуском принтера','Сохраните ориентацию 3MF. В слайсере проверьте уступы, короткие мосты и щели стяжек. Поддержки могут забить карманы сокетов. При тугой посадке остановитесь на пробнике.',cream,16)
txt(47,696,'Геометрия   /   CC BY',17,ink,1)
link(47,726,'MattDB • контур и окна Plate1u','https://www.thingiverse.com/thing:2704567',331)
link(401,726,'xzeus626 • профиль сокета','https://www.thingiverse.com/thing:3831034',326)
link(750,726,'jak0lantash • сравнение модулей','https://www.thingiverse.com/thing:5227949',375)
txt(47,757,'Изменены цековки и перемычки. Основание и окна разъёмов разработаны под этот корпус. Ориентация при сборке показана на стр. 12.',15,mut,fit=1096)
finish('Для карт пайки на стр. 7–8 выберите A4 и фактический размер. Проверьте линейкой контрольный отрезок 40 мм.')
# 11
start('Механика   /   версия 2.2','Порядок сборки','Схемы корпуса на стр. 12–16. Прошейте платы по отдельности по стр. 17. Перед пайкой отсоедините USB и TRRS.')
items=[
('Подготовьте основания','По образцу TestM3 подберите посадку. Установите в пустые Base по семь втулок Ø4,2 × 8 заподлицо. Дождитесь остывания. Проверьте, что втулки не вращаются.'),
('Соберите один узел MX','Примерьте сокет к Carrier. Заведите один конец под перемычку, посадите второй без перекоса. Сверьте с Plate и пробным свичем. Затем снимите свич.'),
('Установите остальные сокеты','Круглые выступы смотрят к Plate, лепестки доступны снизу. Ведите счёт по картам 7–8. Поддерживайте сокет при вставке переключателя.'),
('Спаяйте матрицу','Начните с диодов и зелёных рядов. Затем проложите синие столбцы. Подпишите 12 хвостов каждой стороны. Проверьте все линии по стр. 9 до подключения GPIO.'),
('Примерьте электронику','Проденьте стяжки в Base. Примерьте плату USB-C к окну, гнездо PJ выводами вверх. Оставьте запас для подъёма Carrier. Выньте компоненты для пайки.'),
('Подключите провода и проверьте','Припаяйте GP1 по стр. 5, 12 линий матрицы и 3 провода PJ. Прозвоните, изолируйте и закрепите плату и PJ стяжками.'),
('Закройте корпус','Введите язычки Carrier в окна Base. Уложите Plate. Совместите семь отверстий. Освободите стойки от проводов. Затягивайте M3 × 14 поэтапно.'),
('Добавьте свичи и колпачки','Снимите питание. Перед вставкой выпрямите обе ножки MX. При сопротивлении проверьте сокет. Запустите полный тест всех 70 клавиш по стр. 20.')]
for j,(name,body) in enumerate(items):
    x=46+557*(j//4);y=191+122*(j%4)
    end=step(x,y,529,j+1,name,body,16)
    if end>y+124: print('step',j,end-y)
rect(46,665,1097,109,cream,11)
rect(69,681,308,47,'537A88',5)
dot(69,704,8,cream)
for j,label in enumerate(['3,8','3,9','4,0','4,1']):
    xx=113+74*j
    dot(xx,704,20,'8FADB6',yellow if j==2 else white,2)
    dot(xx,704,8+j*.2,ink)
    txt(xx,754,label,17,amber if j==2 else ink,1,'c',True)
txt(403,695,'TestM3   /   диаметры от края с выемкой, мм',19,ink,1)
para(403,724,'Начните с третьего отверстия Ø4,0 мм. Втулка M3 Ø4,2 × 8 мм после остывания должна сидеть без проворота, трещин и выпирания. На каждую пробу берите новую втулку.',720,15,ink,1.3)
finish('До печати корпуса проверьте все семь пробников. Паяйте с вытяжкой на термостойкой подложке. Номера страниц сквозные.')
# 12–16
exec(compile((D/'case_pages.py').read_text(),'case_pages.py','exec'))
# 17
start('Прошивка   /   Vial-QMK','Как получить и записать UF2','Одна прошивка для обеих сторон. Проект настроен напрямую на RP2040. Параметр CONVERT_TO=rp2040_ce здесь не нужен.')
rect(45,174,532,595,soft,15)
txt(68,214,'01   Откройте папку firmware',23,ink,1)
para(68,254,'В полном комплекте откройте папку dist и возьмите готовый файл для обеих плат. Для проверки файла выполните из папки firmware следующие команды.',480,17)
rect(66,350,490,93,ink,9)
txt(82,385,'python3 check.py dist/Redox-1u-22-Vial.uf2',17,mint,1,mono=True)
txt(82,419,'(cd dist && sha256sum -c SHA256SUMS)',17,white,1,mono=True)
para(68,479,'Первая команда проверяет раскладку, распиновку и формат UF2 для RP2040. Вторая сверяет контрольную сумму. Если есть ошибки, остановитесь до записи.',480,17)
txt(68,592,'dist/Redox-1u-22-Vial.uf2',20,teal,1,mono=True)
para(68,634,'Для пересборки из исходников под Linux нужны Git, Python 3, доступ к GitHub и Docker или Podman. Из папки firmware выполните bash build.sh. При настроенном QMK используйте bash build.sh native.',475,16)
txt(613,214,'02   Прошейте по одной плате',23,ink,1)
step(613,264,517,1,'Разъедините половины','Отключите оба USB, извлеките TRRS. При первой прошивке удобнее работать с платами вне корпуса.',16)
step(613,376,517,2,'Удерживайте BOOT','Подключите одну плату кабелем USB для данных. Отпустите BOOT. Дождитесь появления диска RPI-RP2.',16)
step(613,485,517,3,'Скопируйте готовый UF2','Перенесите файл на диск RPI-RP2. После перезапуска диск исчезнет. Отключите USB и повторите с другой платой.',16)
step(613,605,517,4,'Запустите собранную клавиатуру','Проверьте GP1 и цепь 5V по стр. 4–5. Вставьте TRRS без питания. Подключите один USB с проверенной стороны. Протестируйте обе половины по стр. 20.',16)
finish('После запуска прошивки на каждой плате постоянно горит встроенный светодиод GP17. Связь между половинами проверьте отдельно.')
# 18
start('Раскладка   /   вид сверху','Основной слой','QWERTY и ЙЦУКЕН (ПК) используют одни физические клавиши. Язык переключается в системе. Цвет фона здесь означает группу клавиш.')
keys('L',75,210,2.9,'cover');keys('R',616,210,2.9,'cover')
for j,(head,t) in enumerate([('01    Открыть Vial','В Chromium откройте vial.rocks и выберите Redox 1u 22.'),('02    Разблокировать','По запросу удерживайте L00 и R00. Это крайние верхние Ё (`) и минус.'),('03    Сохранить','Сделайте копию раскладки через File → Save current layout.')]):
    x=46+372*j
    txt(x,688,head,19,teal,1);para(x,715,t,345,16,ink,1.3)
finish('При смене стороны USB проверьте назначения в Vial. Если они отличаются, загрузите сохранённую раскладку на второй контроллер.')
# 19
start('Раскладка   /   дополнительные слои','Fn, Nav и модификаторы macOS','Удерживайте клавишу слоя и нажимайте нужную клавишу. Точка означает, что продолжает действовать назначение нижнего слоя.')
for j,(n,key,head,body) in enumerate([(1,'L43   /   Fn','Функции и звук','Верхний ряд — F1–F12. Слева громкость и управление плеером. Fn + Backspace даёт Delete. Fn + Esc переключает режим Mac.'),(2,'L46   /   Nav','Стрелки на H J K L','Зажмите Nav левым большим пальцем. H — влево, J — вниз, K — вверх, L — вправо. Отдельные стрелки работают и без Nav.')]):
    y=181+257*j
    rect(46,y,1097,242,soft,13)
    badge(68,y+22,154,key)
    txt(68,y+91,head,21,ink,1)
    para(68,y+125,body,337,16)
    keys('L',439,y+7,1.78,'layer',n);keys('R',796,y+7,1.78,'layer',n)
txt(46,720,'Fn + Esc   /   Mac',20,teal,1)
para(265,719,'Ctrl под левым большим пальцем (L45) становится Command. Ещё одно нажатие возвращает Ctrl. Super работает как Command, а Alt и RAlt — как Option. После отключения питания снова активен Linux.',865,16,ink,1.29)
finish('Fn и режим Mac настроены для этого проекта. Все четыре слоя можно переназначить в Vial.')
# 20
start('Контроль   /   поиск ошибок','Проверка перед закрытием','Проведите первые две проверки без питания. Сопротивление и диоды измеряйте только на обесточенной схеме.')
for j,(t,body) in enumerate([
('Кабель и питание','Снимите USB. Проверьте связь 5V ↔ 5V, G ↔ G, GP0 ↔ GP0. Между разными линиями не должно быть устойчивого короткого замыкания.'),
('Матрица без плат','До пайки к GPIO проверьте 35 пар на каждой стороне. Чёрный щуп на ряд, красный на столбец. Нажатие должно открыть только один путь через диод.'),
('Тест в Vial','После проверки питания соедините TRRS и подключите один USB. В Matrix Tester проверьте L11 (Q), R11 (P), затем все 70 позиций и Nav + H/J/K/L.')]):
    card(45+371*j,176,355,214,t,body,soft,16)
table(45,416,1098,['Симптом','Что проверить в первую очередь'],[
['Одна клавиша молчит','Ножки MX, два лепестка, пайка анода и направление полосы.'],
['Нет семи клавиш','Ищите обрыв зелёного ряда между катодами и GP2–GP6.'],
['Нет пяти клавиш','Сверьте синий столбец и его GPIO со стр. 9. Особенно GP22, GP20, GP23, GP21.'],
['Срабатывает соседняя','Осмотрите пересечение шин, мостик припоя или замыкание до диода.'],
['Вторая половина молчит','Снимите USB. Проверьте GP0, 5V, GND, кабель и одинаковый UF2 на платах.'],
['Клавиши зеркальные','Прозвоните GP1 без питания. Слева — 3V3, справа — GND. Проверьте C0.'],
['Нет диска RPI-RP2','Попробуйте другой кабель данных и повторите включение с зажатой BOOT.'],
['Vial не видит клавиатуру','Проверьте сборку vial, разрешение WebHID и правила udev в Linux.']
],[.299,.701],38,16)
finish('Если плата нагревается или USB отключается, сразу снимите питание. Ищите замыкание до повторного подключения.')
# 21
start('Справочник   /   источники','Документация и границы проверки','Заголовки открывают первоисточники. Нумерацию GPIO сверяйте с маркировкой модуля, а номер ножки гнезда определяйте прозвонкой.')
refs=[
('Redox handwire • MattDB, CC BY','https://www.thingiverse.com/thing:2704567','PlateL1u и PlateR1u, Redox-schematic.pdf, Switch-location.PNG. Геометрия взята из Datum 2.2.'),
('Redox • проект Mattia Dal Ben','https://github.com/mattdibi/redox-keyboard','Исходная матрица 5 × 7. Здесь изменены GPIO и связь между половинами.'),
('Kailh • CPG151101S11, KH-PS1607-10','https://datasheet.lcsc.com/datasheet/pdf/c24d7c63f0ac4778e002f8a2a7511a4a.pdf?productCode=C2803348','Сокет MX. Прямая пайка проводов на лепестки требует проверки на образце.'),
('Vishay • 1N4148, документ 81857','https://www.vishay.com/docs/81857/1n4148.pdf','Кольцо маркирует катод. Полоса каждого диода направлена к ряду.'),
('XKB • PJ-320A','https://uploadcdn.oneyac.com/attachments/files/brand_pdf/xkbconnectivity/PJ-320A.pdf','Для сравнения с фото гнезда. Точная модель не подтверждена.'),
('PJ-320D • второй вариант','https://atta.szlcsc.com/upload/public/pdf/source/20240312/583ADA867A8F55F876F84E7F2CE2047E.pdf','Обозначения контактов из чужого чертежа не заменяют прозвонку.'),
('Raspberry Pi • RP2040 Datasheet','https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf','GPIO и электрические ограничения кристалла. Схема питания конкретного модуля проверяется отдельно.'),
('Raspberry Pi Forums • тема 390955','https://forums.raspberrypi.com/viewtopic.php?t=390955','Сообщения о проблемах на отдельных платах. В проекте GP26–GP29 не назначены.'),
('QMK • ручная пайка и диоды','https://docs.qmk.fm/hand_wire','Монтаж матрицы, пайка шины после диода и проверка контактов.'),
('QMK • Split Keyboard','https://docs.qmk.fm/features/split_keyboard','SPLIT_HAND_PIN, определение ведущей платы и порядок подключения TRRS.'),
('QMK • Serial Driver','https://docs.qmk.fm/drivers/serial','RP2040 PIO, полудуплекс по GP0. Дополнительная подтяжка для этого драйвера не требуется.'),
('Vial • сборка и разблокировка','https://get.vial.today/docs/porting-to-vial.html','Отдельная карта vial.json, уникальный UID, разблокировка двумя физическими клавишами.')]
for j,(head,url,desc) in enumerate(refs):
    x=47+557*(j//6);y=193+83*(j%6)
    link(x,y,head+'   ↗',url,520);para(x,y+24,desc,513,15,mut,1.3)
line(45,686,1143,686)
for j,(head,url) in enumerate([('Режим BOOTSEL','https://www.raspberrypi.com/documentation/microcontrollers/pico-series.html'),('Vial для Linux','https://get.vial.today/manual/first-use.html'),('Vial Web','https://vial.rocks/'),('Исходники Vial-QMK','https://github.com/vial-kb/vial-qmk'),('Описание Vial JSON','https://get.vial.today/docs/porting-to-via.html')]):
    link(47+222*j,726,head+'  ↗',url,202)
txt(47,762,'Проверьте маркировку своего RP2040 Pro Micro. Карты проводки, прошивка и выбор цветов относятся только к этой сборке.',15,mut)
finish('Комплект 2.2    /    Схема и исходники согласованы программно. Автор собрал рабочий экземпляр.')
# 22 • identification flags
start('Для вырезания   /   оба конца провода','Бирки для пяти цветов проводов','По две бирки на каждую линию. L и R перед точкой означают половину клавиатуры. Прикрепите бирки снаружи у концов провода.')
for k,(s,caption) in enumerate([('L','Левая половина'),('R','Правая половина')]):
    x=46+555*k
    txt(x,188,caption,20,teal,1)
    for j,(net,pin) in enumerate(list(pins.items())+[('DATA','GP0'),('Tip','5V'),('Sleeve','GND'),('GP1',jumpers[s][0])]):
        colr=green if j<5 else blue if j<12 else [yellow,red,black,red if s=="L" else black][j-12]
        yy=202+35*j
        for dup in range(2):
            xx=x+268*dup
            rect(xx,yy,259,34,white,0,gray,.6)
            wire(xx+12,yy+17,32,colr)
            tag='GP'+str(pin) if j<12 else pin
            txt(xx+58,yy+23,s+' · '+net,16,ink,1,mono=1)
            txt(xx+246,yy+23,tag,17,amber if colr==yellow else colr,1,'r',True)
finish('Красную перемычку GP1 пометьте 3V3 до пайки. Красный провод TRRS помечен 5V. Не соединяйте эти линии.')
assert pg==22
pdf.finish()
