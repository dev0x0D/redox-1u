#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Only for reproducing the exact v2.2.0 release from a disposable source tree.
set -euo pipefail
src="$(realpath "${1:?Pass path to the unpacked vial-qmk directory}")"
test -f "$src/keyboards/handwired/redox1u22/config.h"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cp -a "$src/." "$tmp/"
printf '%s\n' 'print("#define BUILD_ID ((uint32_t)0x00C8B24C)")' > "$tmp/util/build_id.py"
docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$tmp:/qmk_firmware:Z" -w /qmk_firmware ghcr.io/qmk/qmk_cli@sha256:b7d7fa8fb4432b569931de5ad59098cb788f440ed61a62c5126746b71aee0f4a make QMK_USERSPACE= -j4 handwired/redox1u22:vial
echo "e377fb62124923dfe01985c75b3788959fbf5f3d40f2c8c506d1aa4adfea6293  $tmp/handwired_redox1u22_vial.uf2" | sha256sum -c -
