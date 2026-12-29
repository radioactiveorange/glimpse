# Python app against Blood port

From the root of the repository:

```sh
uv run bench/run.py                      # about a minute; writes results.md
uv run bench/run.py --photos ~/Pictures  # with your own photos; prints only
```

From any other folder, add `--directory` with the path of the repository:
`uv run --directory ~/repos/glimpse bench/run.py`.

With `--photos` it looks through the folder for at most 10 seconds, copies up to 18 photos to a
temporary folder and deletes them at the end. The times then do not depend on a network share.

Close other heavy programs first. The first run also makes about 100 MB of test files in
`~/.cache/glimpse-bench`. Runs on Linux only, and needs what `../blood/README.md` asks for.

[results.md](results.md) has the latest results.

## How it measures

- Both sides run the app's own code on the same files, in turns, so that a busy moment hits both.
- Before anything counts, one run checks that both sides find the same files in the same order,
  decode each photo to the same size and average color, and show the photo in the window. If not, it
  stops. With `--photos` it leaves out the photos that differ and names them.
- A side is better when it wins clearly: in the middle half of the paired runs, and by 10% or more.
- Your settings, collections and photos are not changed.

## What each line means

| Line | Python | Blood |
|---|---|---|
| Start to first photo | start the program, open a folder with one photo, save the window as PNG, quit | the same |
| Peak memory at that point | most memory the process used, without memory on the GPU | the same |
| Open a collection | find and sort the files | the same |
| Next photo, pressed after a pause | read and decode, because Python does not read ahead | scale the photo that was read ahead |
| Next photo, pressed right away | the same as above | read, decode and scale |
| Back to the previous photo | scale the cached photo, fast and rough | scale the cached photo, smoothly |
| Grayscale on, Flip | change the photo on screen | the same |

Both include the thumbnail that each app makes for a new photo.

## Keep in mind

- **Start to first photo** includes a fixed pause of 0.5 s in Python, in `on_loading_finished` in
  `../src/ui/loading_dialog.py`.
- It also draws without a screen. The port then renders and saves four times as many pixels as the
  Python app, and loads the graphics driver, which Python does not. That adds time and memory to
  the Blood side.
- The photo lines stop when the pixels are ready, before either side draws them. While the port
  waits for a photo it looks for it every 15 ms, so "pressed right away" can take up to 15 ms longer
  in the window than here.
- Files come from the system's file cache. A slow disk adds the same wait to both.
- Python uses TurboJPEG when it finds libjpeg-turbo 3, and the slower Pillow when it does not.
  `results.md` says which one ran.
