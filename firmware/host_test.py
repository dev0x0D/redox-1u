"""Independent C initializer test using the LAYOUT order from keyboard.json.
Local keycode subset. No QMK HAL, USB, scanning or Vial protocol is emulated.
"""
from pathlib import Path
import tempfile, csv, json, subprocess
if not __debug__:
    raise SystemExit('Run host_test.py without -O or PYTHONOPTIMIZE.')
base=Path(__file__).resolve().parent
kb=base/'keyboards/handwired/redox1u22'
config=json.loads((kb/'keyboard.json').read_text())
matrix=[tuple(v['matrix']) for v in config['layouts']['LAYOUT']['layout']]
net=list(csv.DictReader((base.parent/'hardware/wiring/wiring.csv').read_text(encoding='utf-8-sig').splitlines(),delimiter=';'))
# Used subset of quantum/keycodes.h from the revision pinned in build.sh.
values = """
enum {
    KC_0 = 0x27, KC_1 = 0x1E, KC_2 = 0x1F, KC_3 = 0x20, KC_4 = 0x21, KC_5 = 0x22,
    KC_6 = 0x23, KC_7 = 0x24, KC_8 = 0x25, KC_9 = 0x26, KC_A = 0x04, KC_AUDIO_MUTE = 0xA8,
    KC_AUDIO_VOL_DOWN = 0xAA, KC_AUDIO_VOL_UP = 0xA9, KC_B = 0x05, KC_BACKSLASH = 0x31,
    KC_BSLS = 0x31, KC_BSPC = 0x2A, KC_C = 0x06, KC_COMM = 0x36, KC_COMMA = 0x36,
    KC_COPY = 0x7C, KC_CUT = 0x7B, KC_D = 0x07, KC_DEL = 0x4C, KC_DELETE = 0x4C,
    KC_DOT = 0x37, KC_DOWN = 0x51, KC_E = 0x08, KC_END = 0x4D, KC_ENT = 0x28,
    KC_ENTER = 0x28, KC_EQL = 0x2E, KC_EQUAL = 0x2E, KC_ESC = 0x29, KC_ESCAPE = 0x29,
    KC_F = 0x09, KC_F1 = 0x3A, KC_F10 = 0x43, KC_F11 = 0x44, KC_F12 = 0x45,
    KC_F2 = 0x3B, KC_F3 = 0x3C, KC_F4 = 0x3D, KC_F5 = 0x3E, KC_F6 = 0x3F,
    KC_F7 = 0x40, KC_F8 = 0x41, KC_F9 = 0x42, KC_G = 0x0A, KC_GRV = 0x35,
    KC_H = 0x0B, KC_HOME = 0x4A, KC_I = 0x0C, KC_J = 0x0D, KC_K = 0x0E, KC_KP_COMMA = 0x85,
    KC_KP_DOT = 0x63, KC_L = 0x0F, KC_LALT = 0xE2, KC_LBRC = 0x2F, KC_LCTL = 0xE0,
    KC_LEFT = 0x50, KC_LEFT_ALT = 0xE2, KC_LGUI = 0xE3, KC_LSFT = 0xE1, KC_M = 0x10,
    KC_MINS = 0x2D, KC_MINUS = 0x2D, KC_MNXT = 0xAB, KC_MPLY = 0xAE, KC_MPRV = 0xAC,
    KC_MUTE = 0xA8, KC_N = 0x11, KC_O = 0x12, KC_P = 0x13, KC_PAGE_UP = 0x4B,
    KC_PASTE = 0x7D, KC_PGDN = 0x4E, KC_PGUP = 0x4B, KC_PSCR = 0x46, KC_Q = 0x14,
    KC_QUOT = 0x34, KC_QUOTE = 0x34, KC_R = 0x15, KC_RALT = 0xE6, KC_RBRC = 0x30,
    KC_RGHT = 0x4F, KC_RIGHT = 0x4F, KC_RSFT = 0xE5, KC_S = 0x16, KC_SCLN = 0x33,
    KC_SLASH = 0x38, KC_SLSH = 0x38, KC_SPACE = 0x2C, KC_SPC = 0x2C, KC_T = 0x17,
    KC_TAB = 0x2B, KC_TRNS = 0x01, KC_U = 0x18, KC_UNDO = 0x7A, KC_UP = 0x52,
    KC_V = 0x19, KC_VOLD = 0xAA, KC_VOLU = 0xA9, KC_W = 0x1A, KC_X = 0x1B,
    KC_Y = 0x1C, KC_Z = 0x1D, MS_BTN1 = 0xD1, MS_BTN2 = 0xD2, MS_DOWN = 0xCE,
    MS_LEFT = 0xCF, MS_RGHT = 0xD0, MS_UP = 0xCD, MS_WHLD = 0xDA, MS_WHLU = 0xD9,
};
#define _______ KC_TRNS
#define LCTL(k) (0x0100 | (k))
#define MO(n) (0x5220 | (n))
#define TG(n) (0x5260 | (n))
"""
args=','.join('k%d%d'%x for x in matrix)
init=','.join('{'+','.join(f'k{r}{c}' for c in range(7))+'}' for r in range(10))
header = """#include <stdint.h>
#define MATRIX_ROWS 10
#define MATRIX_COLS 7
#define PROGMEM
""" + values + f"#define LAYOUT({args}) {{{init}}}\n"
vial = json.loads((base/'vial-keycodes.json').read_text())
assert len(vial) == 4 and all(len(layer) == 70 for layer in vial)
assert all(type(code) is int and 0 <= code <= 65535 for layer in vial for code in layer)
factory = [[row[layer] for row in net] for layer in ('Base', 'Fn', 'Nav', 'Mac')]
with tempfile.TemporaryDirectory() as d:
    p = Path(d)
    (p/'test.h').write_text(header)
    for name, reference in (('default', factory), ('vial', vial)):
        rows = ['{' + ','.join(map(str, layer)) + '}' for layer in reference]
        test = """#include <stdio.h>
#include "keymap.c"
_Static_assert(sizeof keymaps==560, "4 layers");
static const uint16_t expected[4][70] = {""" + ','.join(rows) + """};
int main(void) {
    for (int l=0; l<4; ++l)
        for (int r=0; r<10; ++r)
            for (int c=0; c<7; ++c)
                if (keymaps[l][r][c] != expected[l][r*7+c]) {
                    fprintf(stderr, "layer %d, row %d, col %d: got 0x%04x, expected 0x%04x\\n",
                            l, r, c, keymaps[l][r][c], expected[l][r*7+c]);
                    return 1;
                }
    return 0;
}
"""
        (p/'test.c').write_text(test)
        subprocess.run(['cc','-std=c11','-Wall','-Werror','-I'+str(kb/'keymaps'/name),
                        '-I'+d,'-DQMK_KEYBOARD_H="test.h"',str(p/'test.c'),'-o',str(p/'test')],check=True)
        subprocess.run([p/'test'], check=True)
        print(name, ': verified 280 positions against', 'wiring.csv' if name == 'default' else 'Vial export')
