"""Cross-check the Vial GUI, physical wiring, layer order, and optionally the RP2040 UF2."""
if not __debug__:
    raise SystemExit("Run check.py without -O or PYTHONOPTIMIZE.")
from pathlib import Path
import json,re,csv,sys,struct
root=Path(__file__).resolve().parent
kb=root/'keyboards/handwired/redox1u22'
vi=kb/'keymaps/vial'
board=json.loads((kb/'keyboard.json').read_text())
gui=json.loads((vi/'vial.json').read_text())
with (root.parent/'hardware/wiring/wiring.csv').open(encoding='utf-8-sig') as f: net=list(csv.DictReader(f,delimiter=';'))
mapping=[k['matrix'] for k in board['layouts']['LAYOUT']['layout']]
assert gui['matrix']=={'rows':10,'cols':7}
assert board['split']['enabled'] and board['diode_direction']=='COL2ROW'
assert sorted(mapping)==[[r,c] for r in range(10) for c in range(7)]
assert [[int(x) for x in k.split(',')] for line in gui['layouts']['keymap'] for k in line if isinstance(k,str)]==mapping
cfg=(kb/'config.h').read_text()
tx=re.search(r'#define SERIAL_USART_TX_PIN (GP\d+)',cfg)[1]
gp=board['matrix_pins']
hand=re.findall(r'^#define SPLIT_HAND_PIN (GP[0-9]+)$',cfg,re.M)
assert tx=='GP0' and hand==['GP1']
led=re.findall(r'^#define POWER_LED_PIN (GP[0-9]+)$',cfg,re.M)
assert led==['GP17'] and (kb/'redox1u22.c').is_file()
assert len(set(gp['rows']+gp['cols']+[tx]+hand+led))==15
assert board['split']=={'enabled':True}
assert (kb/'rules.mk').read_text().strip()=='SERIAL_DRIVER = vendor'
for path in kb.rglob('*.h'):
    assert not re.search(r'^\s*#\s*define\s+(MASTER_LEFT|MASTER_RIGHT|EE_HANDS|SPLIT_HAND_PIN_LOW_IS_LEFT|SPLIT_HAND_MATRIX_GRID|SERIAL_USART_FULL_DUPLEX|SERIAL_USART_RX_PIN)\b',path.read_text(),re.M),path
assert gp=={"rows":["GP2","GP3","GP4","GP5","GP6"],"cols":["GP7","GP8","GP9","GP22","GP20","GP23","GP21"]}
for file in kb.rglob("*"):
    if file.suffix in (".h",".c",".json",".mk"):
        assert not re.search(r"\bGP2[6789]\b",file.read_text()),file
assert len(net)==70
# wiring.csv documents the default layout. host_test.py checks the Vial layout separately.
source=(kb/'keymaps/default/keymap.c').read_text()
assert (vi/'keymap.c').is_file()
assert re.search(r'^MOUSEKEY_ENABLE\s*=\s*yes\s*$', (vi/'rules.mk').read_text(), re.M)
for layer,name in enumerate(('Base','Fn','Nav','Mac')):
    seq=source.split(f'[{layer}] = LAYOUT(')[1].split('\n    ),')[0]
    keys=[key.strip() for key in seq.split(',')]
    assert len(keys)==70
    for (r,c),key in zip(mapping,keys):
        item=net[7*r+c]
        assert item['ID']=='LR'[r//5]+str(r%5)+str(c)
        assert [int(item['Vial_Row']),int(item['Vial_Col'])]==[r,c]
        assert key==item[name]
        assert 'GP'+item['Row_GP']==gp['rows'][r%5] and 'GP'+item['Col_GP']==gp['cols'][c]
# Independent transcription of the supplied top view: every row left to right.
physical=[
    "GRV 1 2 3 4 5 6 7 8 9 0 MINS",
    "TAB Q W E R T EQL RBRC Y U I O P LBRC",
    "ESC A S D F G BSLS SLSH H J K L SCLN QUOT",
    "LSFT Z X C V B HOME END PGUP PGDN N M COMM DOT UP RSFT",
    "LCTL LGUI LALT MO(1) SPC LCTL MO(2) BSPC ENT SPC RALT LEFT DOWN RGHT"]
expected=[k if k.startswith('MO(') else 'KC_'+k for line in physical for k in line.split()]
assert [net[r*7+c]['Base'] for r,c in mapping]==expected
assert {k['Base']:k['Nav'] for k in net if k['Nav']!='KC_TRNS'}==dict(KC_H='KC_LEFT',KC_J='KC_DOWN',KC_K='KC_UP',KC_L='KC_RGHT')
assert net[33]['Mac']=='KC_LGUI' and net[14]['Fn']=='TG(3)'
for (pos,_),key in zip(gui['layouts']['keymap'],board['layouts']['LAYOUT']['layout']):
    r,c=key['matrix']; row=net[r*7+c]
    assert (pos['w'],pos['h'],pos['r'])==(key['w'],key['h'],key['r'])
    assert abs(pos['rx']+pos['x']-key['x'])<0.0001 and abs(pos['ry']+pos['y']-key['y'])<0.0001
    assert abs(pos['rx']-(9.5 if r>=5 else 0)-float(row['X_mm_top'])/19.05)<0.0001
    assert abs(pos['ry']-float(row['Y_mm_top'])/19.05)<0.0001
    assert row['Row_color']=='Green / Зелёный' and row['Col_color']=='Blue / Синий'
with (root.parent/'hardware/wiring/pins.csv').open(encoding='utf-8-sig') as f: leads=list(csv.reader(f,delimiter=';'))[1:]
assert [line[1] for line in leads[:12]]==gp['rows']+gp['cols']
assert [line[2] for line in leads[:15]]==['Green / Зелёный']*5+['Blue / Синий']*7+['Yellow / Жёлтый','Red / Красный','Black / Чёрный']
assert leads[12:16]==[['DATA','GP0','Yellow / Жёлтый','TRRS Ring 2'],['+5 V','5V','Red / Красный','TRRS Tip, verify power input / проверить вход питания'],['GND','G','Black / Чёрный','TRRS Sleeve'],['NC','—','—','TRRS Ring 1 leave open / оставить свободным']]
assert leads[16:]==[['HAND_L','GP1','Red / Красный','3V3 / local to L / только L на этой же плате'],['HAND_R','GP1','Black / Чёрный','GND / local to R / только R на этой же плате']]
assert net[8]['Base']=='KC_Q' and net[43]['Base']=='KC_P'
assert 'VIAL_UNLOCK_COMBO_ROWS {0, 5}' in (vi/'config.h').read_text()
assert 'VIAL_UNLOCK_COMBO_COLS {0, 0}' in (vi/'config.h').read_text()
print("OK: 70 keys, 15 distinct GPIOs per side, GP17 LED, GP1 L=3V3/R=GND, 4 default layers, GUI, unlock and wiring agree.")
if len(sys.argv)>1:
    data=Path(sys.argv[1]).read_bytes()
    assert data and len(data)%512==0
    blocks={}
    for i in range(len(data)//512):
        a,b,flags,addr,n,seq,total,family=struct.unpack_from('<8I',data,512*i)
        assert (a,b)==(0x0A324655,0x9E5D5157)
        assert struct.unpack_from('<I',data,512*i+508)[0]==0x0AB16F30
        assert seq==i and total==len(data)//512 and 0<n<=476
        assert flags&0x2000 and family==0xE48BFF56
        assert addr not in blocks and 0x10000000<=addr<addr+n<=0x11000000
        blocks[addr]=data[512*i+32:512*i+32+n]

    # Reassemble the flash image by target address, excluding UF2 headers and padding.
    # This RP2040 build stores keymaps[4][10][7] as contiguous little-endian uint16_t.
    image=bytearray()
    for addr, payload in sorted(blocks.items()):
        assert addr==0x10000000+len(image), "Unexpected gap or overlap in the RP2040 image"
        image.extend(payload)
    vial=json.loads((root/'vial-keycodes.json').read_text())
    assert len(vial)==4 and all(len(layer)==70 for layer in vial)
    expected=b''.join(struct.pack('<70H', *layer) for layer in vial)
    assert expected in image, "UF2 does not contain the expected Vial keymap. Rebuild firmware/dist."
    print("OK: RP2040 UF2 container,",len(blocks),"blocks, all 280 Vial assignments found")
