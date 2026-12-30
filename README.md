<p align="center">
  <img src="app_icon.png" alt="Glimpse" width="128" height="128">
</p>

# Glimpse

**Random image viewer for collections.** Shows the images of your folders in random or sorted order, by hand or on
a timer. Made for reference studies, for browsing large image libraries and for rediscovering artwork.

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)

Glimpse is written in [Blood](https://blood-lang.org/) and runs on **Linux**.

> **Windows and macOS, or a ready-made package:** use
> [version 1.7.1](https://github.com/radioactiveorange/glimpse/releases/tag/v1.7.1). It is the last version of the
> earlier Python app, which is no longer developed. On Linux both versions use the same collections.

## What it does

- **Collections** of several folders, each with its own order: random, name, path, size or date
- **Natural sorting**: `image2.jpg` comes before `image10.jpg`
- **Timer** from 5 seconds to an hour, with play, pause and stop
- **Zoom, pan, flip and grayscale**
- **Background** in black, gray, or a dark color taken from the image
- **History** with thumbnails
- JPG, PNG, BMP and GIF files, in subfolders too

## Install

There is no package yet, so you build it yourself. You need:

- An x86-64 computer with AVX2, and a Vulkan graphics driver
- [Blood](https://github.com/anomalyco/blood/releases/tag/v0.0.26) 0.0.26 and Clang 19 or newer
- [`wgpu-native`](https://github.com/gfx-rs/wgpu-native/releases) v29 in `/usr/local`
- The development packages for Wayland, XCB, xkbcommon, FreeType, HarfBuzz and Fontconfig

```sh
git clone https://github.com/radioactiveorange/glimpse.git
cd glimpse/blood
blood build glimpse.main -o glimpse
./glimpse
```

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
