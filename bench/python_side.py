"""Times what the user waits for in the Python app, by calling the app's own code.

`run.py` runs this next to `../blood/bench.blood`, which takes the same steps:

    python_side.py steps TREE OUT NAME=FOLDER...   prints lines of `name<TAB>value`, in ms.
                                                   OUT gets what it found, unless it is `-`
    python_side.py launch FOLDER PNG               opens FOLDER and saves the window as PNG
"""

import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication

from src.ui.main_window import GlimpseViewer
from src.ui.styles import DARK_STYLESHEET

# Runs of each step that count. One more goes first and does not.
SAMPLES = 5
# The part of a 1000 x 700 window that the Blood port gives the image.
STAGE = (988, 688)


def timed(name, run, step):
    start = time.perf_counter()
    result = step()
    if run > 0:
        print(f"{name}\t{(time.perf_counter() - start) * 1000}")
    return result


def open_tree(tree, out):
    """Find and order the images under `tree`, as opening a collection does."""
    from src.core.collections import Collection
    from src.ui.loading_dialog import ImageLoadingWorker

    def scan():
        found = []
        worker = ImageLoadingWorker([tree])
        worker.loading_finished.connect(found.extend)
        worker.run()
        return found

    steps = {"random": scan}
    for method in ("name", "date"):
        steps[method] = Collection(
            "bench", [tree], sort_method=method
        ).get_sorted_images
    for method, step in steps.items():
        for run in range(SAMPLES + 1):
            images = timed(f"open_{method}", run, step)
        if out != "-":
            with open(os.path.join(out, method), "w") as f:
                f.write("\n".join(images))


def describe(pixmap):
    """Size and average color, to compare with what the Blood port decoded."""
    import numpy as np
    from PySide6.QtGui import QImage

    img = pixmap.toImage().convertToFormat(QImage.Format_RGB888)
    rows = np.frombuffer(img.constBits(), np.uint8).reshape(img.height(), -1)
    mean = rows[:, : img.width() * 3].reshape(-1, 3).mean(axis=0)
    return " ".join(map(str, (img.width(), img.height(), *mean)))


def show_photos(app, viewer, name, folder, check):
    """Show the photos in `folder` one after the other, and change each one once."""
    display = viewer.image_display
    history = viewer.history_manager
    paths = sorted(os.path.join(folder, f) for f in os.listdir(folder))

    def forget():
        history.clear_history()
        display._pixmap_cache.clear()

    def show(path):
        viewer.images = [path]  # leaves one image to pick at random
        history.set_images(viewer.images)
        viewer.show_next_or_random_image()  # what the Right key does

    forget()
    for run, path in enumerate(paths):
        timed(f"{name}/new", run, lambda: show(path))
        app.processEvents()
        if display.current_image != path or display._cached_pixmap is None:
            continue
        if check:
            print(f"check {name}/{run}\t{describe(display._cached_pixmap)}")

        for change, toggle in (
            ("gray", display.toggle_grayscale),
            ("flip", display.flip_horizontal),
        ):
            timed(f"{name}/{change}", run, toggle)
            toggle()
        if run > 0:
            timed(f"{name}/back", run, viewer.show_previous_image)
            viewer.show_next_image()
        app.processEvents()

    forget()
    display.settings.setValue("bg_mode", "Adaptive Color")
    for run, path in enumerate(paths):
        timed(f"{name}/new_adaptive", run, lambda: show(path))
        app.processEvents()
    display.settings.setValue("bg_mode", "Black")


def launch(app, folder, png):
    """What `main.py` does once a folder is picked in the startup dialog."""
    viewer = GlimpseViewer()
    viewer.resize(1000, 700)
    viewer.show()
    viewer.center_on_screen()
    viewer.load_folder(folder, False, 60)
    app.processEvents()
    viewer.grab().save(png)
    viewer.close()


def main():
    app = QApplication(sys.argv[:1])
    app.setStyleSheet(DARK_STYLESHEET)
    if sys.argv[1] == "launch":
        launch(app, *sys.argv[2:])
        return
    tree, out, *sets = sys.argv[2:]
    open_tree(tree, out)
    viewer = GlimpseViewer()
    viewer.show()
    viewer.image_label.setFixedSize(*STAGE)
    app.processEvents()
    for name, folder in (s.split("=", 1) for s in sets):
        show_photos(app, viewer, name, folder, out != "-")
    viewer.close()


if __name__ == "__main__":
    main()
