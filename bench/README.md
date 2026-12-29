# How fast Glimpse is

Inside `blood/`, with any folder of photos on a local disk:

```sh
blood run --release glimpse.bench.main -- ~/Pictures
```

It prints the median time of each step: opening the folder in each order, and showing and changing up to 18 photos
from it. Photos and settings are not changed. The times end when the pixels are ready, before they go to the GPU.

## Against the Python app

[results.md](results.md) is the last comparison, from 2026-12-29, before the Python app was removed. Both sides ran
their own code on the same files, in turns, and were checked to find the same files and decode the same photos.

| Line | Python | Blood |
|---|---|---|
| Start to first photo | start the program, open a folder with one photo, save the window as PNG, quit | the same |
| Peak memory at that point | most memory the process used, without memory on the GPU | the same |
| Open a collection | find and sort the files | the same |
| Next photo, pressed after a pause | read and decode, because Python did not read ahead | scale the photo that was read ahead |
| Next photo, pressed right away | the same as above | read, decode and scale |
| Back to the previous photo | scale the cached photo, fast and rough | scale the cached photo, smoothly |
| Grayscale on, Flip | change the photo on screen | the same |

- "Start to first photo" includes a fixed pause of 0.5 s in Python.
- Blood saved four times as many pixels there, and loaded the graphics driver, which Python did not. That added time
  and memory to its side.
- "Pressed right away" can take up to 15 ms longer in the window, because it looks for finished photos every 15 ms.
- Python used Pillow. It would have been faster with TurboJPEG, which needs libjpeg-turbo 3.

To run the comparison again, check out commit `6888292`.
