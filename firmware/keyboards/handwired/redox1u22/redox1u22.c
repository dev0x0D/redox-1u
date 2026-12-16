// SPDX-License-Identifier: GPL-2.0-or-later
#include "quantum.h"
#ifdef VIA_ENABLE
#include "via.h"
#include "raw_hid.h"
#endif

// Keep the onboard LED lit on both halves, independent of USB role and lock keys.
void keyboard_pre_init_kb(void) {
    gpio_set_pin_output(POWER_LED_PIN);
    gpio_write_pin_high(POWER_LED_PIN);
    keyboard_pre_init_user();
}

#ifdef VIA_ENABLE
// Live keyboard state for host widgets (e.g. the dev0x0D.vialkbd Omarchy plugin).
//
// Query: host sends command 0x2A, raw_hid_receive_kb() fills the reply and
// via.c sends the buffer back:  [0x2A, layer, default_layer, mods, 0...]
// Push:  firmware emits [0xAB, layer, default_layer, mods, 0...] whenever the
// layer or the active modifiers change. The 0xAB magic never collides with
// VIA commands (0x01-0x15), the Vial prefix (0xFE) or query replies.
#define REDOX1U22_STATE_CMD  0x2A
#define REDOX1U22_STATE_PUSH 0xAB
#define REDOX1U22_HID_SIZE   32

static void redox1u22_state_fill(uint8_t *data) {
    data[1] = get_highest_layer(layer_state);
    data[2] = get_highest_layer(default_layer_state);
    data[3] = get_mods() | get_oneshot_mods() | get_weak_mods();
}

static void redox1u22_state_push(void) {
    uint8_t pkt[REDOX1U22_HID_SIZE] = {REDOX1U22_STATE_PUSH};
    redox1u22_state_fill(pkt);
    raw_hid_send(pkt, sizeof(pkt));
}

// Unknown VIA command: answer only ours, mark the rest unhandled.
// Do not call raw_hid_send() here - via.c sends the buffer back itself.
void raw_hid_receive_kb(uint8_t *data, uint8_t length) {
    if (data[0] == REDOX1U22_STATE_CMD && length >= 4) {
        redox1u22_state_fill(data);
        return;
    }
    data[0] = id_unhandled;
}

layer_state_t layer_state_set_kb(layer_state_t state) {
    state = layer_state_set_user(state);
    redox1u22_state_push();
    return state;
}

void keyboard_post_init_kb(void) {
    // Best effort: the host may not have the raw HID pipe open yet.
    redox1u22_state_push();
    keyboard_post_init_user();
}

void housekeeping_task_kb(void) {
    static uint8_t last_mods;
    uint8_t mods = get_mods() | get_oneshot_mods() | get_weak_mods();
    if (mods != last_mods) {
        last_mods = mods;
        redox1u22_state_push();
    }
}
#endif
