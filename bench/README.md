# How fast Glimpse is

Inside `blood/`, with any folder of photos on a local disk:

```sh
blood run --release glimpse.bench.main -- ~/Pictures
```

It prints the median time of each step: opening the folder in each order, and showing and changing up to 18 photos
from it. Photos and settings are not changed. The photo times run from the key press until the window is drawn, with the
app's own code and a hidden window of 1000 by 700. They include putting the photo on the GPU.

Medians from 2026-12-30, six photos of each kind, in ms. "Before" read every photo whole and scaled it again for each
step. "Now" the loader keeps a copy at the size the window needs, and reads a large JPEG at half size until a zoom needs
more.

| Step | 24 MP JPEG, before | now | 12 MP JPEG, before | now | 2 MP PNG, before | now |
|---|---|---|---|---|---|---|
| Next photo, pressed right away | 94.2 | 46.6 | 49.3 | 25.0 | 12.3 | 11.4 |
| Next photo, after a pause | 17.1 | 0.8 | 10.2 | 0.9 | 3.2 | 0.6 |
| Back to the previous photo | 16.9 | 0.7 | 10.1 | 0.8 | 3.1 | 0.6 |
| Grayscale on | 17.3 | 1.5 | 10.5 | 1.7 | 3.4 | 1.2 |
| Flip | 17.6 | 1.1 | 10.8 | 1.2 | 3.7 | 0.9 |
| Zoomed in to 300% | - | 5.3 | - | 2.8 | - | 2.0 |
| The same, with every pixel of the photo | - | 132.9 | - | 54.1 | - | 2.1 |
| Slowest frame while zooming back out | - | 0.2 | - | 0.2 | - | 0.1 |

Peak memory at the first photo, for a 24 MP JPEG, went from 370 to 302 MB.

## Against the Python app

[results.md](results.md) is the last comparison, from 2026-12-29, before the Python app was removed and before the
copies above. Its times end when the pixels are ready, before they go to the GPU. Both sides ran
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
