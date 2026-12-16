// SPDX-License-Identifier: GPL-2.0-or-later
#include QMK_KEYBOARD_H

// Regenerated from the live device keymap (VIA dump 2026-12-16, evening):
// matches the exported keymap.vil of this keyboard, so a dynamic keymap
// reset restores exactly what the user runs.
const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {
    [0] = LAYOUT(
        KC_GRV, KC_1, KC_2, KC_3, KC_4, KC_5, KC_6, KC_7, KC_8, KC_9, KC_0, KC_MINUS,
        KC_TAB, KC_Q, KC_W, KC_E, KC_R, KC_T, KC_EQUAL, KC_RBRC, KC_Y, KC_U, KC_I, KC_O, KC_P, KC_LBRC,
        KC_ESCAPE, KC_A, KC_S, KC_D, KC_F, KC_G, KC_BACKSLASH, KC_SLASH, KC_H, KC_J, KC_K, KC_L, KC_SCLN, KC_QUOTE,
        KC_LSFT, KC_Z, KC_X, KC_C, KC_V, KC_B, KC_HOME, KC_END, KC_PAGE_UP, KC_PGDN, KC_N, KC_M, KC_COMMA, KC_DOT, KC_UP, KC_RSFT,
        KC_LCTL, TG(2), KC_LEFT_ALT, KC_LGUI, KC_SPACE, KC_LGUI, MO(1), KC_BSPC, KC_ENTER, KC_SPACE, TG(1), KC_LEFT, KC_DOWN, KC_RIGHT
    ),
    [1] = LAYOUT(
        KC_ESCAPE, KC_F1, KC_F2, KC_F3, KC_F4, KC_F5, KC_F6, KC_F7, KC_F8, KC_F9, KC_F10, KC_F11,
        _______, KC_AUDIO_MUTE, KC_AUDIO_VOL_DOWN, KC_AUDIO_VOL_UP, _______, _______, KC_F12, _______, KC_HOME, KC_PGDN, KC_PAGE_UP, KC_END, KC_LBRC, KC_RBRC,
        _______, _______, _______, _______, _______, _______, _______, KC_PSCR, KC_LEFT, KC_DOWN, KC_UP, KC_RIGHT, _______, _______,
        _______, KC_UNDO, KC_CUT, KC_COPY, KC_PASTE, _______, _______, _______, _______, _______, _______, _______, KC_KP_COMMA, KC_KP_DOT, _______, _______,
        _______, _______, _______, _______, _______, _______, _______, KC_DELETE, LCTL(KC_SPACE), _______, TG(1), _______, _______, _______
    ),
    [2] = LAYOUT(
        _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______,
        _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______,
        _______, _______, _______, _______, _______, _______, _______, _______, KC_MS_L, KC_MS_D, KC_MS_U, KC_MS_R, _______, _______,
        _______, _______, _______, _______, _______, _______, _______, _______, KC_WH_D, KC_WH_U, _______, _______, _______, _______, _______, _______,
        _______, TG(2), _______, _______, _______, _______, _______, KC_BTN1, KC_BTN2, _______, _______, _______, _______, _______
    ),
    [3] = LAYOUT(
        _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______,
        _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______,
        _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______,
        _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______,
        _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______
    ),
};
