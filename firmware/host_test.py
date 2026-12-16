"""Independent C initializer test using the LAYOUT order from keyboard.json.
Local sentinel codes only. No QMK HAL, USB, scanning or Vial protocol is emulated.
"""
from pathlib import Path
import tempfile, csv, json, subprocess, re
base=Path(__file__).resolve().parent
kb=base/'keyboards/handwired/redox1u22'
config=json.loads((kb/'keyboard.json').read_text())
matrix=[tuple(v['matrix']) for v in config['layouts']['LAYOUT']['layout']]
net=list(csv.DictReader((base.parent/'hardware/wiring/wiring.csv').read_text(encoding='utf-8-sig').splitlines(),delimiter=';'))
codes=sorted(set(x for row in net for x in [row[k] for k in ('Base','Fn','Nav','Mac')] if x.startswith('KC_')))
assert all(re.fullmatch(r'KC_[0-9A-Z_]+',code) for code in codes)
args=','.join('k%d%d'%x for x in matrix)
init=','.join('{'+','.join(f'k{r}{c}' for c in range(7))+'}' for r in range(10))
header='#include <stdint.h>\n#define MATRIX_ROWS 10\n#define MATRIX_COLS 7\n#define PROGMEM\n#define MO(n) (1000+(n))\n#define TG(n) (2000+(n))\n'
header+='enum { '+','.join(codes)+' };\n#define LAYOUT('+args+') {'+init+'}\n'
test='#include "keymap.c"\n_Static_assert(sizeof keymaps==560, "4 layers");\nint main(void) {\n'
for i,row in enumerate(net):
    for n,name in enumerate(('Base','Fn','Nav','Mac')):
        value=row[name]
        assert value in codes or value in ('MO(1)','MO(2)','TG(3)')
        test+=f'if (keymaps[{n}][{i//7}][{i%7}] != {value}) return 1;\n'
test+='return 0; }\n'
with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    (p/'test.c').write_text(test)
    (p/'test.h').write_text(header)
    for name in ('default','vial'):
        subprocess.run(['cc','-std=c11','-Wall','-Werror','-I'+str(kb/'keymaps'/name),'-I'+d,'-DQMK_KEYBOARD_H="test.h"',str(p/'test.c'),'-o',str(p/'test')],check=True)
        subprocess.run([str(p/'test')],check=True)
        print(name,': all 280 layer/position pairs match wiring.csv (host C harness only)')
