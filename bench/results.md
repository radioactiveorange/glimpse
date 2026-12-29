# Results

The last comparison with the Python app. README.md says what each line means.

2026-12-29, 13th Gen Intel(R) Core(TM) i5-13600KF, Linux 6.8.0-163-generic. Python 3.13.5, PySide6 6.9.1, JPEG through Pillow (TurboJPEG did not load). Blood 0.0.26, release build.

Median, and in brackets the middle half of the runs.

| Whole app | Python | Blood | Better |
|---|---|---|---|
| Start to first photo, ms | 1,180.9 (1,160.6 to 1,201.0) | 409.4 (404.7 to 416.6) | **Blood**, 2.8x |
| Peak memory at that point, MB | 344.7 (344.4 to 344.8) | 370.0 (369.6 to 370.2) | no clear difference |

| Open a collection of 20,000 files, ms | Python | Blood | Better |
|---|---|---|---|
| Random order | 29.9 (29.8 to 30.2) | 13.7 (13.6 to 13.8) | **Blood**, 2.2x |
| Sorted by name | 44.8 (44.6 to 44.9) | 20.2 (20.2 to 20.4) | **Blood**, 2.2x |
| Sorted by date | 55.6 (55.1 to 56.3) | 39.7 (39.5 to 39.9) | **Blood**, 1.4x |

| 24 MP JPEG, ms | Python | Blood | Better |
|---|---|---|---|
| Next photo, pressed after a pause | 325.7 (320.8 to 330.4) | 16.0 (16.0 to 16.0) | **Blood**, 20.3x |
| Next photo, pressed right away | 325.7 (320.8 to 330.4) | 94.6 (94.3 to 97.3) | **Blood**, 3.4x |
| The same, with adaptive background | 479.7 (474.3 to 481.6) | 94.6 (94.3 to 97.3) | **Blood**, 5.1x |
| Back to the previous photo | 2.4 (2.3 to 2.5) | 16.0 (16.0 to 16.0) | **Python**, 6.8x |
| Grayscale on | 76.4 (75.8 to 76.9) | 16.4 (16.4 to 16.5) | **Blood**, 4.6x |
| Flip | 16.8 (16.0 to 17.8) | 16.8 (16.8 to 16.8) | no clear difference |

| 12 MP JPEG, ms | Python | Blood | Better |
|---|---|---|---|
| Next photo, pressed after a pause | 162.5 (159.1 to 163.7) | 9.1 (9.1 to 9.1) | **Blood**, 17.8x |
| Next photo, pressed right away | 162.5 (159.1 to 163.7) | 49.0 (48.8 to 50.5) | **Blood**, 3.2x |
| The same, with adaptive background | 242.5 (240.0 to 244.1) | 49.0 (48.8 to 50.5) | **Blood**, 4.9x |
| Back to the previous photo | 2.1 (2.0 to 2.1) | 9.1 (9.1 to 9.1) | **Python**, 4.4x |
| Grayscale on | 38.7 (38.4 to 38.8) | 9.6 (9.5 to 9.6) | **Blood**, 4.0x |
| Flip | 8.7 (8.5 to 9.1) | 10.0 (9.9 to 10.0) | **Python**, 1.2x |

| 2 MP PNG, ms | Python | Blood | Better |
|---|---|---|---|
| Next photo, pressed after a pause | 58.8 (58.5 to 59.6) | 2.5 (2.5 to 2.5) | **Blood**, 23.5x |
| Next photo, pressed right away | 58.8 (58.5 to 59.6) | 11.6 (11.5 to 11.8) | **Blood**, 5.1x |
| The same, with adaptive background | 62.6 (61.3 to 62.7) | 11.6 (11.5 to 11.8) | **Blood**, 5.3x |
| Back to the previous photo | 1.5 (1.5 to 1.6) | 2.5 (2.5 to 2.5) | **Python**, 1.6x |
| Grayscale on | 6.7 (6.6 to 6.8) | 2.9 (2.8 to 2.9) | **Blood**, 2.3x |
| Flip | 1.7 (1.7 to 1.7) | 3.1 (3.1 to 3.1) | **Python**, 1.8x |
