[English](README.md) · [Русский](README.ru.md)

# Redox 1u 2.2 · Vial for RP2040

From the firmware directory verify [the shared UF2](dist/Redox-1u-22-Vial.uf2) with `(cd dist && sha256sum -c SHA256SUMS)`. Export current Vial settings before updating. GP17 stays on while the firmware runs on each powered board. Use Matrix Tester to check the link.

## Wiring and flashing

1. See the [pin map](../README.md#pin-map--col2row) and the [manual](../docs/en/Redox-1u-22-Manual-EN.pdf), pp. 3–9. Connect blue columns to free socket tabs, C0 at the outer edge. Banded diode leads face green rows. Leave GP10–16 and GP26–29 free. With USB and TRRS unplugged, jumper GP1 locally to 3V3 on L and GND on R. Keep GP1 separate on each board.
2. Check continuity through the straight cable. Tip red 5V, Ring 1 free, Ring 2 yellow GP0, Sleeve black GND. Verify USB supplies 5V on the host module and the second module accepts 5V input. Check both directions before changing USB sides. Keep 5 V away from 3V3 and GPIO.
3. With TRRS out, hold BOOT, plug in USB, release BOOT and copy the UF2 to RPI-RP2. Unplug after reboot. Repeat on the second board. Avoid holding L00 during power-up (Bootmagic).
4. **Disconnect USB before changing TRRS.** Link the halves and plug in one USB on the verified side. In [Vial Web](https://vial.rocks/) (Chromium) or [Vial Desktop](https://get.vial.today/download/), check L11 (Q) and R11 (P), then every switch. Unlock with L00 and R00 (grave and minus). Save changes and load on the other controller if switching hosts.

## Layout

The current UF2 uses the [Vial keymap](keyboards/handwired/redox1u22/keymaps/vial/keymap.c). Hold L46 for Fn or tap R43 to toggle it. Fn + H/J/K/L sends arrows and Fn + Backspace sends Delete. Tap L41 to toggle the mouse layer, where H/J/K/L moves the pointer and R46/R45 click the left and right buttons. Layer 3 is transparent. The OS selects language.

Preview geometry in Vial Desktop via File → Load dummy JSON → [vial.json](keyboards/handwired/redox1u22/keymaps/vial/vial.json). [Wiring CSV](../hardware/wiring/wiring.csv) lists 70 positions, the four layers of the separate `default` keymap and Vial addresses. Semicolon separator, top view, origin at each plate's upper left, Y down, positive angles counterclockwise.

## Build and test

On Linux use Bash, Git, Python 3, a host C compiler, sha256sum and Docker or Podman as a regular user. Allow downloads from GitHub and ghcr.io. Run from this directory.

```bash
python3 check.py
python3 host_test.py
bash build.sh docker
python3 check.py dist/Redox-1u-22-Vial.uf2
```

The host test checks 280 positions per keymap, using the wiring CSV for `default` and the [reference keycodes](vial-keycodes.json) for `vial`. The Python check covers pinout, Vial geometry and wiring. Given a UF2, it also verifies the RP2040 container and the embedded Vial assignments. Electrical and USB tests require hardware. The build compiles default and vial, replaces the UF2 and checksum in dist, and leaves devices untouched. Discard stale output after errors. Choose podman or native instead of docker for Podman or a configured ARM QMK environment. Alternatively fork the whole project, enable Actions → Redox checks → Run workflow and download Redox-1u-22-Vial.

For an existing Vial-QMK checkout at `b6c8ff0defd4653b312b2de81d193cec68860e96`, copy keyboards/handwired/redox1u22 to the same location and run `make git-submodule`, `make handwired/redox1u22:default`, then `make handwired/redox1u22:vial`. Flash handwired_redox1u22_vial.uf2. No CONVERT_TO flag is needed.

## Release reproduction

Normal builds randomize BUILD_ID and can reset stored settings. For an exact copy unpack Firmware-Source.zip from [v2.2.0](https://github.com/dev0x0D/redox-1u/releases/tag/v2.2.0) and run `bash reproduce.sh ./vial-qmk` inside it with Linux and Docker. It fixes the original ID in a temporary tree and verifies SHA-256. Use ordinary builds for modified code.

GPL-2.0-or-later. USB VID/PID are for personal builds and confer no commercial registration.
