# Glimpse

The app, in [Blood](https://blood-lang.org/) 0.0.26. It reads and writes the same collection files as the Python app
that Glimpse was up to 1.7.1.

## Run

```sh
blood run glimpse.main -- /path/to/images   # a folder
blood run glimpse.main -- "Collection 1"    # a saved collection
blood run glimpse.main                      # pick from the saved collections
blood test                                  # needs no window or GPU
```

Opening a window on Linux needs `wgpu-native` v29 in `/usr/local` and Clang 19 or newer. Without
`wgpu-native` the app still builds, but it exits with status 2 instead of opening a window.

Without an argument the window lists the saved collections. From there you can create, edit, delete
and open collections, or open a folder. Folders are typed or pasted as a path, because Blood has no
file dialog on Linux.

## Keys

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
| Right-click | menu, with everything above and more |
| Wheel over the history panel | scroll it |
| Escape | collection list and back; cancels a form or a search for images |

When the timer moves on, or on Random, the next image starts without zoom, flips and grayscale. Left
and Right keep them.

An image that is smaller than the window starts at its own size, one pixel of the screen for each of
its own. When Left or Right goes from a zoomed small image to a larger one, that one takes up no more
of the window than the small one did.

## Settings

The background, grayscale, anti-aliasing, the history panel, the timer interval and the last folder
are saved in `glimpse/blood.json` in the user's config folder (`~/.config` on Linux). The Python app
keeps its own settings file, and neither app reads the other's.

## Files

| File | Holds |
|---|---|
| `library`, `natural` | finding and sorting images |
| `collections`, `settings` | collection files, the settings file |
| `session` | history and the next image |
| `countdown`, `viewport`, `strip`, `pixels` | timer, zoom and pan, history scrolling, image processing |
| `form`, `menu`, `keys` | the collection form and viewing settings, the right-click menu, the shortcuts |
| `app` | state and messages, with no file or GPU access |
| `icons` | the button icons |
| `view`, `start` | what the window shows during a session, and before one |
| `jobs` | saving, deleting and opening, as `app` asks for it |
| `loader` | scanning and decoding on two worker threads, large JPEGs at half size when that is enough |
| `gallery`, `thumbs` | which images and thumbnails to read, keep and drop |
| `main` | arguments, the window loop, textures |
| `bench` | times what the user waits for, see `../bench` |

`app` never waits for a file. It says what it needs, `gallery` hands that to a loader, and `jobs.take`
takes the answer. An answer that comes late, or after a cancel, changes nothing on screen or on disk.

## Missing

The Python app had these:

- Mouse back and forward buttons, which Blood's `ui` does not deliver.
- A dialog to pick a folder, which Blood does not have on Linux.
