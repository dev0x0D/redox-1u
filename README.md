[English](README.md) · [Русский](README.ru.md)　 /　 [Release 2.2.0](https://github.com/dev0x0D/redox-1u/releases/tag/v2.2.0)

![Redox 1u · 70 keys · RP2040](docs/images/cover.jpg)

# Redox 1u — a handwired split keyboard

Two independent halves, 35 keys each. This adaptation of [Redox](https://github.com/mattdibi/redox-keyboard) uses a printed socket carrier in place of a matrix PCB. You can change MX switches without touching the solder joints. The case measures 22.9 mm high before keycaps and feet.

**[Download the complete kit ↓](https://github.com/dev0x0D/redox-1u/releases/download/v2.2.0/Redox-1u-2.2.0-Complete.zip)**　·　[Build manual · PDF](docs/en/Redox-1u-22-Manual-EN.pdf)　·　[Cable routing · PDF](docs/en/Redox-1u-22-Cable-Management-EN.pdf)　·　[Parts list](docs/bom/README.md)　·　[UF2](firmware/dist/Redox-1u-22-Vial.uf2)

**Built and working.** The author assembled revision 2.2. Both boards enumerated separately over USB and all 280 assignments read back correctly through Vial. The build has no recorded exhaustive test of every physical switch or both directions of USB power.

## From model to keyboard

| [Datum](hardware/datum) | [Finished build](docs/images/build-9.jpg) |
|---|---|
| ![Datum](docs/images/thumb-datum.jpg) | ![Redox](docs/images/thumb-9.jpg) |

| 01 · Diodes | 02 · Matrix | 03 · Controllers |
|---|---|---|
| [![Diode rows](docs/images/thumb-1.jpg)](docs/images/build-1.jpg) | [![Column wiring](docs/images/thumb-2.jpg)](docs/images/build-2.jpg) | [![Controllers](docs/images/thumb-3.jpg)](docs/images/build-3.jpg) |
| **04 · Wiring** | **05 · Case** | **06 · Switches** |
| [![Harnesses](docs/images/thumb-4.jpg)](docs/images/build-4.jpg) | [![Cases](docs/images/thumb-5.jpg)](docs/images/build-5.jpg) | [![Switches](docs/images/thumb-7.jpg)](docs/images/build-7.jpg) |

[Build poster](docs/images/poster.jpg) · [CAD screenshot](docs/images/datum.png) · [3MF](hardware/3mf) · [STL](hardware/stl)

## Build sequence

1. **Check the parts.** Match the exact board footprint, GPIO labels and jack shape on pp. 2–5. Print the seven Test parts first. The 17.5 and 17.7 mm USB samples were tight. This revision uses 18.1 mm between rails. Check your solder joints, rear pins, tie and plug.
2. **Print six pieces.** One Base, Carrier and Plate per hand. Keep each file's orientation, never mirror. Target PLA, 0.4 mm nozzle, 0.2 mm layers, four walls, 100% scale. Check bridges and socket pockets in your slicer. Install seven inserts per empty Base.
3. **Flash separately.** With TRRS out, hold BOOT while connecting one USB data cable. Copy the same UF2 to RPI-RP2 on each board in turn. Unplug before wiring. GP17 lights on both halves at startup.
4. **Wire the sockets.** Follow the solder-side maps on pp. 7–9. I joined the banded leads of seven diodes to form each row. This saves a separate row wire. Insulate column crossings. Check continuity end to end and isolation between rows. With switches fitted and boards disconnected, test in diode mode, red on column and black on row. Press for a forward reading, release for open circuit. Reverse probes for open circuit.
5. **Connect and close.** Check hand jumpers, jack terminals and power routing first. Leave slack to lift Carrier and keep C6 off the left thumb post. Close by hand, tighten gradually, support sockets when inserting switches. Follow p. 20 to test both halves.

> [!WARNING]
> Disconnect USB before inserting or removing TRRS. Use one USB when linked. Verify 5V output and input on the actual modules before wiring Tip. Never apply 5 V to GPIO or 3V3. Keep audio equipment away.

## Pin map · COL2ROW

| Line | RP2040 Pro Micro USB-C |
|---|---|
| R0–R4 | GP2 · GP3 · GP4 · GP5 · GP6 |
| C0–C6 | GP7 · GP8 · GP9 · GP22 · GP20 · GP23 · GP21 |
| GP1 | L → 3V3 · R → GND |
| TRRS | Tip → 5V · Ring 1 → NC · Ring 2 → GP0 · Sleeve → GND |

C0 starts at the outer edge of each half. GP0 uses half-duplex PIO. Leave GP26–GP29 unused. [Pins](hardware/wiring/pins.csv) · [70 positions](hardware/wiring/wiring.csv)

## Vial

Use [Vial](https://vial.rocks/) to remap four layers. Hold the outer top keys (grave and minus) to unlock. In the current UF2, hold L46 for Fn or tap R43 to toggle it. Fn + H/J/K/L sends arrows. Tap L41 to toggle mouse controls. Keycap legends in the photos are decorative. Follow the maps for assignments. The OS selects language.

[Firmware guide](firmware/README.md) · [Development](CONTRIBUTING.md) · [Changes](CHANGELOG.md) · [Licences](LICENSE.md)

## Credits & acknowledgements

[MattDB](https://www.thingiverse.com/thing:2704567) · [xzeus626](https://www.thingiverse.com/thing:3831034) · [Datum](https://github.com/HelpFreedom/Datum) · [Vial-QMK](https://github.com/vial-kb/vial-qmk) · [Full credits](ATTRIBUTION.md)
