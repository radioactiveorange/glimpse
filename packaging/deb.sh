#!/bin/bash
# Builds dist/glimpse-viewer-VERSION-linux-x64.deb, with the version from blood/package.blood.
# Needs Blood on the PATH, and what packaging/ubuntu-deps.sh installs.
set -euo pipefail
cd "$(dirname "$0")/.."

# Blood takes wgpu-native only from /usr/local. This is the one in its release v29.0.1.1.
WGPU=/usr/local/lib/libwgpu_native.so
WGPU_SHA256=be0d8270dd9d78e1039eeb413ee21be8a89776a752e56d6b0f57eefbbc2d749c
# Where the installed app finds libwgpu_native.so, which Debian and Ubuntu do not have.
PRIVATE=/usr/lib/glimpse-viewer

version=$(sed -n 's/^ *version: "\(.*\)"$/\1/p' blood/package.blood)
[ -n "$version" ] || { echo "no version in blood/package.blood" >&2; exit 1; }

echo "$WGPU_SHA256  $WGPU" | sha256sum -c --quiet -

build=$PWD/build
root=$build/deb
mkdir -p "$build" dist

# Tells the app where to look for its library. The name has to end in "clang", or Blood does not
# treat it as Clang. Blood also asks for the version alone, where the option would be an error.
cat > "$build/glimpse-clang" <<END
#!/bin/sh
[ "\$1" = -v ] || set -- -Wl,-rpath,$PRIVATE "\$@"
exec "${CLANG:-clang-19}" "\$@"
END
chmod +x "$build/glimpse-clang"

rm -rf "$root"
install -d -m 755 "$root/DEBIAN" "$root/usr/bin"
(cd blood && BLOOD_CC="$build/glimpse-clang" blood build glimpse.main -o "$root/usr/bin/glimpse")
chmod 755 "$root/usr/bin/glimpse"

# Without the headers of one of these, Blood leaves the library out and builds an app with no window.
needed=$(readelf -d "$root/usr/bin/glimpse")
for lib in wayland-client xkbcommon xcb wgpu_native harfbuzz fontconfig freetype; do
    grep -q "NEEDED.*\[lib$lib\.so" <<< "$needed" || { echo "the app was built without lib$lib" >&2; exit 1; }
done

install -D -m 644 "$WGPU" "$root$PRIVATE/libwgpu_native.so"
install -D -m 644 packaging/glimpse.desktop "$root/usr/share/applications/glimpse.desktop"
install -D -m 644 app_icon.svg "$root/usr/share/icons/hicolor/scalable/apps/glimpse.svg"
install -D -m 644 app_icon.png "$root/usr/share/icons/hicolor/512x512/apps/glimpse.png"
install -D -m 644 packaging/copyright "$root/usr/share/doc/glimpse-viewer/copyright"

# dpkg-shlibdeps finds the packages of the linked libraries. It wants a source package around it.
mkdir -p "$build/debian"
printf 'Source: glimpse-viewer\n\nPackage: glimpse-viewer\nArchitecture: amd64\n' > "$build/debian/control"
libraries=$(cd "$build" && dpkg-shlibdeps -O --ignore-missing-info "-l$root$PRIVATE" \
    -e"$root/usr/bin/glimpse" -e"$root$PRIVATE/libwgpu_native.so" | sed -n 's/^shlibs:Depends=//p')
[ -n "$libraries" ] || { echo "dpkg-shlibdeps found no libraries" >&2; exit 1; }

cat > "$root/DEBIAN/control" <<END
Package: glimpse-viewer
Version: $version
Section: graphics
Priority: optional
Architecture: amd64
Installed-Size: $(du -k -s --exclude=DEBIAN "$root" | cut -f1)
Depends: $libraries, libvulkan1, mesa-vulkan-drivers | vulkan-icd, xdg-utils
Maintainer: radioactiveorange <github.com/radioactiveorange>
Homepage: https://github.com/radioactiveorange/glimpse
Description: Random image viewer for collections
 Shows the images of your folders in random or sorted order, by hand or on a
 timer. Made for reference studies, for browsing large image libraries and for
 rediscovering artwork.
 .
 Needs a processor with AVX2 and a graphics driver with Vulkan.
END

deb=dist/glimpse-viewer-$version-linux-x64.deb
dpkg-deb --build --root-owner-group "$root" "$deb"
