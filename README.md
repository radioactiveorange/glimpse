<p align="center">
  <img src="app_icon.png" alt="Glimpse" width="128" height="128">
</p>

# Glimpse

**Random image viewer for collections.** Shows the images of your folders in random or sorted order, by hand or on
a timer. Made for reference studies, for browsing large image libraries and for rediscovering artwork.

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)

Glimpse is written in [Blood](https://blood-lang.org/) and runs on **Linux**.

> **Windows and macOS:** use [version 1.7.1](https://github.com/radioactiveorange/glimpse/releases/tag/v1.7.1). It is
> the last version of the earlier Python app, which is no longer developed. On Linux both versions use the same
> collections.

## What it does

- **Collections** of several folders, each with its own order: random, name, path, size or date
- **Natural sorting**: `image2.jpg` comes before `image10.jpg`
- **Timer** from 5 seconds to an hour, with play, pause and stop
- **Zoom, pan, flip and grayscale**
- **Pixel art**: small images start at their own size, and stay sharp in a zoom with anti-aliasing off
- **Background** in black, gray, or a dark color taken from the image
- **History** with thumbnails
- JPG, PNG, BMP and GIF files, in subfolders too

## Install

Download the `.deb` from the [latest release](https://github.com/radioactiveorange/glimpse/releases/latest), and
install it from the folder it is in:

```sh
sudo apt install ./glimpse-viewer-*-linux-x64.deb
```

A last line saying "Download is performed unsandboxed as root" is harmless: `apt` only notes that your home folder is
private.

It replaces version 1.7.1 and keeps your collections. You need Ubuntu 24.04, Linux Mint 22, Debian 13 or newer, an
x86-64 processor with AVX2, and a graphics driver with Vulkan.

### Build it yourself

On Ubuntu 24.04, with [Blood](https://github.com/anomalyco/blood/releases/tag/v0.0.26) 0.0.26 on the `PATH`:

```sh
git clone https://github.com/radioactiveorange/glimpse.git
cd glimpse
packaging/ubuntu-deps.sh   # Clang 19, development packages, and wgpu-native in /usr/local
packaging/deb.sh           # writes the package to dist/
```

[blood/README.md](blood/README.md) says how to run the app without a package.

## Use

1. Start `glimpse`. It lists your collections.
2. Pick **New** to make a collection, or **Open folder** to look at one folder. Folders are typed or pasted as a path.
3. Choose a timer and an order, and start.

You can also name a folder or a collection: `glimpse ~/Pictures` or `glimpse "Collection 1"`.

| Key | Does |
|---|---|
| Left, Right | previous, next image |
| Space | start or pause the timer |
| F, V, G | flip across, flip down, grayscale |
| A | anti-aliasing: smooth or sharp pixels |
| B, H | background, history panel |
| Ctrl + / - / 0 | zoom in, out, reset |
| Wheel | zoom at the pointer |
| Drag | pan |
| Right-click | menu with everything |
| Escape | collections and back |

Collections are JSON files in `~/.local/share/glimpse/collections`, and settings are in `~/.config/glimpse/blood.json`.

## Work on it

[blood/README.md](blood/README.md) has the commands and a map of the files, and [bench/](bench/README.md) shows how
fast it is. [CONTRIBUTING.md](CONTRIBUTING.md) explains commit messages. Please report bugs in
[issues](https://github.com/radioactiveorange/glimpse/issues), with your system, the steps, and what you expected.

## Thanks

- [ShuffleBird](https://github.com/AvantinumCode/ShuffleBird), a random image viewer, for the start page
- [GestureSesh](https://github.com/AvantinumCode/GestureSesh), for figure drawing, for the timer

Glimpse was made together with Claude Code. License: [GPL v3](LICENSE).
