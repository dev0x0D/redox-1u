"""Coordinates from Datum lib.redox.layout, read at the Plate1u revision of v2.2."""
from pathlib import Path
import json, csv, math
D=Path(__file__).resolve().parent
geom=json.loads((D/'geometry.json').read_text())
fw=D.parent/'firmware'
kb=fw/'keyboards/handwired/redox1u22'
vi=kb/'keymaps/vial'
rows=[2,3,4,5,6]
cols=[7,8,9,22,20,23,21]
data=0
hand=1
led=17
jumpers={'L':('3V3','Красный'),'R':('GND','Чёрный')}
# Matrix keys, outer edge first on BOTH sides.
pins={'R'+str(i):p for i,p in enumerate(rows)}|{'C'+str(i):p for i,p in enumerate(cols)}
ix=[4,5,1,0,2,3,6, 11,12,8,7,9,10,14, 18,19,15,13,16,17,26, 24,25,21,20,22,23,28, 31,32,29,27,30,33,34]
def code(i):return str(i//7)+str(i%7)
def cell(s,i):return [i//7+5*int(s=='R'),i%7]
def point(s,i):
    x,y,a=geom['L']['keys'][ix[i]]
    if s=='R':
        x,y,a=min(geom['R']['keys'],key=lambda t: math.hypot(t[0]+x-171.053,t[1]-y))
    return x,-y,a
base={'L':'''GRV 1 2 3 4 5 EQL
TAB Q W E R T BSLS
ESC A S D F G HOME
LSFT Z X C V B END
LCTL LGUI LALT MO(1) SPC LCTL MO(2)''',
'R':'''MINS 0 9 8 7 6 RBRC
LBRC P O I U Y SLSH
QUOT SCLN L K J H PGDN
RSFT UP DOT COMM M N PGUP
RGHT DOWN LEFT RALT SPC ENT BSPC'''}
layers=[{s:base[s].split() for s in 'LR'}]+[{s:['TRNS']*35 for s in 'LR'} for _ in range(3)]
layers[1]['L'][:6]='F1 F2 F3 F4 F5 F6'.split()
layers[1]['R'][:6]='F12 F11 F10 F9 F8 F7'.split()
layers[1]['L'][8:13]='MUTE VOLD VOLU MPRV MNXT'.split()
layers[1]['L'][17]='MPLY'
layers[1]['L'][14]='TG(3)'
layers[1]['R'][34]='DEL'
layers[2]['R'][16:20]='RGHT UP DOWN LEFT'.split()
# Both the dedicated Super key and the additional thumb modifier send GUI on macOS.
layers[3]['L'][33]='LGUI'
ru=dict(zip('QWERTYUIOPASDFGHJKLZXCVBNM','ЙЦУКЕНГШЩЗФЫВАПРОЛДЯЧСМИТЬ'))
ru.update(GRV='Ё',LBRC='Х',RBRC='Ъ',SCLN='Ж',QUOT='Э',COMM='Б',DOT='Ю',SLSH='.')
labels=dict(ESC='Esc',TAB='Tab',CAPS='Caps',LSFT='Shift',LGUI='GUI',LALT='Alt',LCTL='Ctrl',RSFT='Shift',RCTL='Ctrl',RGUI='GUI',RALT='Alt',SPC='Space',BSPC='Bksp',ENT='Enter',LBRC='[',RBRC=']',QUOT="'",MINS='−',EQL='=',GRV='`',BSLS=chr(92),SLSH='/',SCLN=';',DOT='.',COMM=',',PGDN='PgDn',PGUP='PgUp',DEL='Del',HOME='Home',END='End',TRNS='·',RGHT='→',LEFT='←',UP='↑',DOWN='↓',INS='Ins',VOLD='Vol−',VOLU='Vol+',MUTE='Mute',MPRV='Prev',MNXT='Next',MPLY='Play',EXLM='!',AT='@',HASH='#',DLR='$',PERC='%',RPRN=')',LPRN='(',ASTR='*',AMPR='&',CIRC='^',TILD='~',LCBR='{',RCBR='}',PIPE='|',UNDS='_',PLUS='+',LT='<',GT='>')
labels.update({'MO(1)':'Fn','MO(2)':'Nav','TG(3)':'Mac','LGUI':'Super','SPC':'Пробел'})
def legend(s,i,n=0):
    k=layers[n][s][i]
    return labels.get(k,k)
def kc(k):return k if k.startswith(('MO(','TG(')) else 'KC_'+k
def dump(file,ob):file.write_text(json.dumps(ob,indent=2,ensure_ascii=False)+'\n')
def make():
    assert set(pins.values()).isdisjoint(range(26,30))
    assert len(set(pins.values())|{data,hand,led})==15
    assert all(len(set(point(s,i) for i in range(35)))==35 for s in 'LR')
    assert all(len(l[s])==35 for l in layers for s in 'LR')
    # KLE columns are grouped by physical row, including the two inner auxiliary keys.
    visual=[list(range(6)),[*range(7,13),6],[*range(14,20),13],[*range(21,27),20,27],list(range(28,35))]
    kle=[];layout=[];order=[]
    for y,ids in enumerate(visual):
        for s in 'LR':
            for i in (ids if s=='L' else ids[::-1]):
                order.append((s,i))
                matrix=cell(s,i)
                xx,yy,ang=point(s,i)
                cx=round(xx/19.05+(9.5 if s=='R' else 0),4)
                cy=round(yy/19.05,4)
                w=1.25 if i in (7,14,21,32) else 1
                h=1.5 if i in (13,33,34) else 1
                rot=(-ang+90)%180-90
                if h>1:rot=(rot+180)%180-90
                pos=dict(r=rot,rx=cx,ry=cy,x=-w/2,y=-h/2,w=w,h=h)
                kle.append([pos.copy(),'%d,%d'%tuple(matrix)])
                pos.update(x=round(cx-w/2,4),y=round(cy-h/2,4))
                layout.append(dict(matrix=matrix,**pos))
    board={'keyboard_name':'Redox 1u 22','manufacturer':'Handwired','maintainer':'redox1u22',
        'processor':'RP2040','bootloader':'rp2040','usb':{'vid':'0xFEED','pid':'0xD22A','device_version':'2.2.0'},
        'features':{'bootmagic':True,'extrakey':True,'nkro':True},
        'diode_direction':'COL2ROW','matrix_pins':{'rows':['GP%d'%p for p in rows],'cols':['GP%d'%p for p in cols]},
        'split':{'enabled':True},'layouts':{'LAYOUT':{'layout':layout}}}
    dump(kb/'keyboard.json',board)
    dump(vi/'vial.json',{'name':board['keyboard_name'],'vendorId':board['usb']['vid'],'productId':board['usb']['pid'],'lighting':'none','matrix':{'rows':10,'cols':7},'layouts':{'keymap':kle}})
    (kb/'rules.mk').write_text('SERIAL_DRIVER = vendor\n')
    (kb/'redox1u22.c').write_text('''// SPDX-License-Identifier: GPL-2.0-or-later
#include "quantum.h"

// Keep the onboard LED lit on both halves, independent of USB role and lock keys.
void keyboard_pre_init_kb(void) {
    gpio_set_pin_output(POWER_LED_PIN);
    gpio_write_pin_high(POWER_LED_PIN);
    keyboard_pre_init_user();
}
''')
    (kb/'config.h').write_text(f'''// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
// Hardware handedness, independent of which USB port is in use.
// L: GP1 to local 3V3. R: GP1 to local GND. Never connect GP1 to 5V.
#define SPLIT_HAND_PIN GP{hand}
#define SERIAL_USART_TX_PIN GP{data}
#define POWER_LED_PIN GP{led}
#define DYNAMIC_KEYMAP_LAYER_COUNT 4
''')
    (vi/'config.h').write_text('''// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
#define VIAL_KEYBOARD_UID {0xC2, 0x78, 0x59, 0x5D, 0x0F, 0xAC, 0xA1, 0x98}
#define VIAL_UNLOCK_COMBO_ROWS {0, 5}
#define VIAL_UNLOCK_COMBO_COLS {0, 0}
''')
    (vi/'rules.mk').write_text('VIA_ENABLE = yes\nVIAL_ENABLE = yes\n')
    text='''// SPDX-License-Identifier: GPL-2.0-or-later
#include QMK_KEYBOARD_H

const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {
'''
    for n,l in enumerate(layers):
        cursor=0;lines=[]
        for ids in visual:
            line=order[cursor:cursor+2*len(ids)]
            lines.append('        '+', '.join(kc(l[s][i]) for s,i in line))
            cursor+=len(line)
        text+=f'    [{n}] = LAYOUT(\n'+',\n'.join(lines)+'\n    ),\n'
    text+='};\n'
    (vi/'keymap.c').write_text(text)
    default=kb/'keymaps/default';default.mkdir(exist_ok=True)
    (default/'keymap.c').write_text(text)
    with (D.parent/'hardware/wiring/wiring.csv').open('w',encoding='utf-8-sig',newline='') as f:
        csvw=csv.writer(f,delimiter=';',lineterminator='\n')
        csvw.writerow(['ID','Row','Row_GP','Col','Col_GP','Vial_Row','Vial_Col','Base','Fn','Nav','Mac','X_mm_top','Y_mm_top','Rotation_CCW','Key','RU_PC','Row_color','Col_color'])
        for s in 'LR':
            for i in range(35):
                r,c=divmod(i,7)
                csvw.writerow([s+code(i),'R%d'%r,rows[r],'C%d'%c,cols[c],*cell(s,i),*(kc(l[s][i]) for l in layers),*(round(v,3) for v in point(s,i)),legend(s,i),ru.get(layers[0][s][i],''),'Green / Зелёный','Blue / Синий'])
    with (D.parent/'hardware/wiring/pins.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f,delimiter=';',lineterminator='\n')
        out.writerow(['Line / Линия','RP2040 pin / Контакт RP2040','Wire / Цвет провода','Connect to (GP1 local to each board) / Куда припаять (L и R отдельно для GP1)'])
        for name,pin in pins.items():
            row=name.startswith('R')
            out.writerow([name,'GP'+str(pin),'Green / Зелёный' if row else 'Blue / Синий','7 banded cathodes / 7 катодов с полосой' if row else '5 free tabs / 5 свободных лепестков'])
        out.writerows([['DATA','GP0','Yellow / Жёлтый','TRRS Ring 2'],['+5 V','5V','Red / Красный','TRRS Tip, verify power input / проверить вход питания'],['GND','G','Black / Чёрный','TRRS Sleeve'],['NC','—','—','TRRS Ring 1 leave open / оставить свободным']])
        for side,(rail,color) in jumpers.items():
            out.writerow(['HAND_'+side,'GP'+str(hand),('Red / ' if side=='L' else 'Black / ')+color,rail+' / local to '+side+' / только '+side+' на этой же плате'])
if __name__=='__main__':make()
