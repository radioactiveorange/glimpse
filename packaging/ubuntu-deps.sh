#!/bin/bash
# Installs what packaging/deb.sh needs on Ubuntu 24.04, except Blood itself.
set -euo pipefail

WGPU_VERSION=29.0.1.1
# Of wgpu-linux-x86_64-release.zip in that release.
WGPU_SHA256=95a4d90c071005a98d03eab348beaa6b07e16eb00d1dcdb9f8348f75eb97ec5a

root() { if [ "$(id -u)" = 0 ]; then "$@"; else sudo "$@"; fi; }

root apt-get update -q
root apt-get install -q -y --no-install-recommends ca-certificates curl unzip git dpkg-dev clang-19 \
    libwayland-dev libxcb1-dev libxkbcommon-dev libfreetype-dev libharfbuzz-dev libfontconfig-dev

zip=$(mktemp)
trap 'rm -f "$zip"' EXIT
curl -fsSL -o "$zip" "https://github.com/gfx-rs/wgpu-native/releases/download/v$WGPU_VERSION/wgpu-linux-x86_64-release.zip"
echo "$WGPU_SHA256  $zip" | sha256sum -c --quiet -
root unzip -q -o "$zip" 'include/webgpu/*' lib/libwgpu_native.so -d /usr/local
