#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
python3 "$here/check.py"
python3 "$here/host_test.py"
revision=b6c8ff0defd4653b312b2de81d193cec68860e96
kb=handwired/redox1u22
work="$(mktemp -d "${TMPDIR:-/tmp}/redox-vial.XXXXXXXX")"
trap 'rm -rf -- "$work"' EXIT
cd "$work"
git init -q
git remote add origin https://github.com/vial-kb/vial-qmk.git
git fetch --depth=1 origin "$revision"
git checkout -q --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$revision"
git submodule update --init --depth 1 --jobs 4
mkdir -p keyboards/handwired
cp -R "$here/keyboards/$kb" "keyboards/handwired/"
case "${1:-auto}" in
  auto)
    if command -v arm-none-eabi-gcc >/dev/null && command -v qmk >/dev/null; then mode=native
    elif command -v podman >/dev/null && podman info >/dev/null 2>&1; then mode=podman
    else mode=docker; fi ;;
  native|docker|podman) mode=$1 ;;
  *) echo 'Usage: bash build.sh [auto|native|docker|podman]' >&2; exit 2 ;;
esac
build_target() {
    if [[ "$mode" == native ]]; then
        make -j2 "$kb:$1"
    elif [[ "$mode" == podman ]]; then
        # Rootless podman maps host uid to container root; keep-id keeps
        # this user's uid so the mounted tree stays readable and writable.
        podman run --rm --userns=keep-id -e HOME=/tmp -v "$work:/qmk_firmware:Z" -w /qmk_firmware ghcr.io/qmk/qmk_cli@sha256:b7d7fa8fb4432b569931de5ad59098cb788f440ed61a62c5126746b71aee0f4a make QMK_USERSPACE= -j2 "$kb:$1"
    else
        docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$work:/qmk_firmware:Z" -w /qmk_firmware ghcr.io/qmk/qmk_cli@sha256:b7d7fa8fb4432b569931de5ad59098cb788f440ed61a62c5126746b71aee0f4a make QMK_USERSPACE= -j2 "$kb:$1"
    fi
}
build_target default
build_target vial
uf2=handwired_redox1u22_vial.uf2
python3 "$here/check.py" "$uf2"
mkdir -p "$here/dist"
cp "$uf2" "$here/dist/Redox-1u-22-Vial.uf2"
cd "$here/dist"
sha256sum Redox-1u-22-Vial.uf2 > SHA256SUMS
echo "Built $here/dist/Redox-1u-22-Vial.uf2"
