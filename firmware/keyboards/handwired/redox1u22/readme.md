# Redox 1u 2.2

Handwired 70-key Redox, two RP2040 Pro Micro controllers, 5 rows and 7 columns per hand, COL2ROW. GP0 half-duplex PIO transport. GP1 selects the hand (left to 3V3, right to GND). Use one USB after checking the power path. GP17 lights on both halves. The two sides use the same firmware. Unplug USB before touching the TRRS connection.

Build from Vial-QMK with `make handwired/redox1u22:vial`. Hold BOOT on one isolated controller at a time and plug in USB. Copy the vial UF2 to RPI-RP2. Repeat for the second half.
