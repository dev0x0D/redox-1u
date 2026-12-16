// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
// Hardware handedness, independent of which USB port is in use.
// L: GP1 to local 3V3. R: GP1 to local GND. Never connect GP1 to 5V.
#define SPLIT_HAND_PIN GP1
#define SERIAL_USART_TX_PIN GP0
#define POWER_LED_PIN GP17
#define DYNAMIC_KEYMAP_LAYER_COUNT 4
