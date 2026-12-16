// SPDX-License-Identifier: GPL-2.0-or-later
#include "quantum.h"

// Keep the onboard LED lit on both halves, independent of USB role and lock keys.
void keyboard_pre_init_kb(void) {
    gpio_set_pin_output(POWER_LED_PIN);
    gpio_write_pin_high(POWER_LED_PIN);
    keyboard_pre_init_user();
}
