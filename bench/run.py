"""Compares the Python app with the Blood port in `../blood`. See README.md.

uv run bench/run.py [--photos FOLDER] [--rounds N]
"""

import argparse
import os
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
PORT = HERE.parent / "blood"
CACHE = (
    Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "glimpse-bench"
)
IMAGE_TYPES = {".jpg", ".jpeg", ".png", ".bmp", ".gif"}
FILES = 20_000
PHOTOS = 6  # the first one warms up and does not count
LAUNCHES = 3
SETS = {
    "jpeg24": ("24 MP JPEG", (6000, 4000), "jpg"),
    "jpeg12": ("12 MP JPEG", (4000, 3000), "jpg"),
    "png2": ("2 MP PNG", (1920, 1080), "png"),
}


def make_photo(path, size, seed):
    """Saves noise at several scales, which compresses about as well as a detailed photo."""
    rng = np.random.default_rng(seed)
    w, h = size
    out = np.full((h, w, 3), 128, np.float32)
    for cells, strength in ((3, 160), (12, 90), (60, 50), (300, 24), (1200, 12)):
        small = rng.integers(0, 256, (cells, cells, 3), np.uint8)
        layer = Image.fromarray(small).resize(size, Image.Resampling.BICUBIC)
        out += (np.asarray(layer, np.float32) / 255 - 0.5) * strength
    out += rng.normal(0, 6, (h, w, 1)).astype(np.float32)
    Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(path, quality=90)


def make_data():
    """Makes the test files once. The same seed gives the same files on every machine."""
    data = CACHE / "data-1"
    if data.exists():
        return data
    print("Making test files (once)...", flush=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    part = Path(tempfile.mkdtemp(dir=CACHE))
    rng = np.random.default_rng(1)
    # Every file has its own name and time, so there is only one right order.
    times = rng.permutation(FILES)
    for i, number in enumerate(rng.permutation(FILES)):
        folder = part / "tree" / f"trip {i % 20}" / f"day {i % 200}"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"IMG_{number}.jpg"
        path.touch()
        os.utime(path, (1_700_000_000 + int(times[i]),) * 2)
    # Each photo needs about 1 GB while it is made, so only a few at a time.
    with ProcessPoolExecutor(4) as pool:
        made = []
        for name, (_, size, kind) in SETS.items():
            (part / name).mkdir()
            made += [
                pool.submit(make_photo, part / name / f"{i}.{kind}", size, i)
                for i in range(PHOTOS)
            ]
        for one in made:
            one.result()
    part.rename(data)
    return data


def find_images(folder, seconds):
    """The images under `folder` that turn up within `seconds`. A network share can take minutes."""
    found, pending, end = [], [folder], time.monotonic() + seconds
    while pending:
        try:
            with os.scandir(pending.pop()) as entries:
                for entry in entries:
                    if time.monotonic() > end:
                        return found
                    if entry.is_dir(follow_symlinks=False):
                        pending.append(entry.path)
                    elif os.path.splitext(entry.name)[1].lower() in IMAGE_TYPES:
                        found.append(entry.path)
        except OSError as e:
            print(f"Skipping a folder: {e}")
    return found


def own_photos(folder, work):
    """Copies photos spread evenly over what is found in `folder`, which is only read. Copies on the
    local disk keep the speed of a network share out of the times. Returns {copy: original}."""
    print(f"Looking for photos in {folder}, for 10 s at most...", flush=True)
    found = sorted(find_images(Path(folder).expanduser().resolve(), 10))
    count = min(len(found), 3 * PHOTOS)
    picked = [found[i * len(found) // count] for i in range(count)]
    print(f"Found {len(found):,} images. Copying {count} of them...", flush=True)
    (work / "own").mkdir()

    def copy(i):
        to = work / "own" / f"{i:03}{Path(picked[i]).suffix}"
        try:
            shutil.copyfile(picked[i], to)
        except OSError as e:
            print(f"Leaving out a photo: {e}")
            to.unlink(missing_ok=True)
            return None
        return to, picked[i]

    with ThreadPoolExecutor(6) as pool:
        copies = dict(filter(None, pool.map(copy, range(count))))
    if len(copies) < 3:
        sys.exit(f"{folder} needs at least 3 images that can be read.")
    return copies


def build(name, out):
    blood = shutil.which("blood") or Path.home() / ".blood/bin/blood"
    subprocess.run(
        [blood, "build", name, "-o", out],
        cwd=PORT,
        check=True,
        stdout=subprocess.DEVNULL,
    )
    return subprocess.run(
        [blood, "--version"], capture_output=True, text=True
    ).stdout.split(" (")[0]


def run(cmd, env):
    """Runs `cmd` and returns its output, wall time in ms and peak memory in MB."""
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        start = time.perf_counter()
        child = subprocess.Popen(cmd, env=env, stdout=out, stderr=err)
        _, status, usage = os.wait4(child.pid, 0)
        ms = (time.perf_counter() - start) * 1000
        child.returncode = os.waitstatus_to_exitcode(status)
        out.seek(0)
        err.seek(0)
        if child.returncode != 0:
            sys.exit(f"{cmd[0]} failed with {child.returncode}:\n{err.read().decode()}")
        return out.read().decode(), ms, usage.ru_maxrss / 1024


def check_lists(work):
    """Stops unless both sides found the same files, in the same order."""
    for method in ("random", "name", "date"):
        lists = [
            (work / side / method).read_text().split("\n")
            for side in ("python", "blood")
        ]
        if method == "random":
            lists = [sorted(paths) for paths in lists]
        if lists[0] != lists[1] or len(lists[0]) != FILES:
            sys.exit(f"The two sides disagree on the files, sorted by {method}.")


def unequal(checks, sets):
    """The photos that the two sides did not decode to the same size and average color."""
    out = []
    for name, folder in sets.items():
        for i, file in enumerate(sorted(folder.iterdir())):
            a, b = (
                checks[side].get(f"check {name}/{i}") for side in ("python", "blood")
            )
            if not (a and b and all(abs(x - y) < 1.5 for x, y in zip(a, b))):
                out.append(file)
    return out


def check_shown(png, photo_path):
    """Stops unless the window in `png` shows the photo."""
    shot, source = Image.open(png).convert("RGB"), Image.open(photo_path).convert("RGB")
    w, h = shot.size
    middle = np.asarray(
        shot.crop((w * 2 // 5, h * 2 // 5, w * 3 // 5, h * 3 // 5)), np.float32
    )
    if middle.std() < 1 and np.asarray(source.resize((64, 64))).std() > 5:
        sys.exit(f"{png} does not show the photo.")


def row(label, python, blood):
    """One line of the report. Both lists hold the same photos or launches in the same order."""

    def quarters(values):
        return statistics.quantiles(values, n=4, method="inclusive")

    def show(values):
        low, middle, high = quarters(values)
        return f"{middle:,.1f} ({low:,.1f} to {high:,.1f})"

    low, ratio, high = quarters([p / b for p, b in zip(python, blood, strict=True)])
    if low > 1 and ratio >= 1.1:
        verdict = f"**Blood**, {ratio:.1f}x"
    elif high < 1 and ratio <= 1 / 1.1:
        verdict = f"**Python**, {1 / ratio:.1f}x"
    else:
        verdict = "no clear difference"
    return f"| {label} | {show(python)} | {show(blood)} | {verdict} |"


def report(times, sets, labels):
    head = "| {} | Python | Blood | Better |\n|---|---|---|---|"

    def line(label, python, blood):
        return row(label, times["python"][python], times["blood"][blood])

    out = [
        head.format("Whole app"),
        line("Start to first photo, ms", "launch", "launch"),
        line("Peak memory at that point, MB", "memory", "memory"),
        "",
        head.format(f"Open a collection of {FILES:,} files, ms"),
        line("Random order", "open_random", "open_random"),
        line("Sorted by name", "open_name", "open_name"),
        line("Sorted by date", "open_date", "open_date"),
    ]
    for name in sets:
        out += [
            "",
            head.format(f"{labels[name]}, ms"),
            line("Next photo, pressed after a pause", f"{name}/new", f"{name}/ready"),
            line("Next photo, pressed right away", f"{name}/new", f"{name}/new"),
            line(
                "The same, with adaptive background",
                f"{name}/new_adaptive",
                f"{name}/new",
            ),
            line("Back to the previous photo", f"{name}/back", f"{name}/ready"),
            line("Grayscale on", f"{name}/gray", f"{name}/gray"),
            line("Flip", f"{name}/flip", f"{name}/flip"),
        ]
    return "\n".join(out)


def machine(blood_version):
    from importlib.metadata import version

    try:
        from turbojpeg import TurboJPEG

        TurboJPEG()
        decoder = "TurboJPEG"
    except Exception:
        decoder = "Pillow (TurboJPEG did not load)"
    cpu = platform.processor() or platform.machine()
    if Path("/proc/cpuinfo").exists():
        info = Path("/proc/cpuinfo").read_text()
        cpu = next(
            (
                x.split(":")[1].strip()
                for x in info.splitlines()
                if x.startswith("model name")
            ),
            cpu,
        )
    return (
        f"{date.today()}, {cpu}, {platform.system()} {platform.release()}. "
        f"Python {platform.python_version()}, PySide6 {version('pyside6')}, JPEG through {decoder}. "
        f"{blood_version.capitalize()}, release build."
    )


def main():
    args = argparse.ArgumentParser(
        description="Compares the Python app with the Blood port."
    )
    args.add_argument(
        "--photos",
        metavar="FOLDER",
        help="use your own photos; the folder is only read",
    )
    args.add_argument(
        "--rounds", type=int, default=3, help="runs of each side (default 3)"
    )
    args = args.parse_args()
    if args.rounds < 1:
        sys.exit("--rounds must be at least 1")
    if sys.platform != "linux":
        sys.exit(
            "This runs on Linux only: elsewhere the Python app would use your real settings."
        )

    data = make_data()
    print("Building the Blood port...", flush=True)
    app, bench = CACHE / "glimpse", CACHE / "glimpse-bench"
    build("glimpse.main", app)
    version = build("glimpse.bench.main", bench)

    with tempfile.TemporaryDirectory(prefix="glimpse-bench-") as tmp:
        work = Path(tmp)
        if args.photos:
            copies = own_photos(args.photos, work)
            sets, labels = {"own": work / "own"}, {"own": "Your photos"}
        else:
            copies = {}
            sets, labels = (
                {name: data / name for name in SETS},
                {name: SETS[name][0] for name in SETS},
            )
        # Neither app may touch the user's settings and collections.
        env = os.environ | {
            "XDG_CONFIG_HOME": str(work / "config"),
            "XDG_DATA_HOME": str(work / "data"),
            "QT_QPA_PLATFORM": "offscreen",
        }
        for name in ("config", "data", "python", "blood", "first"):
            (work / name).mkdir()
        python = [sys.executable, str(HERE / "python_side.py")]
        named = [f"{name}={folder}" for name, folder in sets.items()]
        shot = {side: str(work / f"{side}.png") for side in ("python", "blood")}
        launch = {
            "python": [*python, "launch", str(work / "first"), shot["python"]],
            "blood": [
                app,
                work / "first",
                "--headless-render",
                shot["blood"],
                "--frames",
                "1",
            ],
        }
        steps = {"python": [*python, "steps"], "blood": [bench]}

        def take_steps(side, out):
            output, _, _ = run([*steps[side], data / "tree", out, *named], env)
            return [line.split("\t") for line in output.splitlines()]

        # The first runs fill the file cache and show that both sides do the same work.
        print("Checking that both sides do the same work", flush=True)
        checks = {}
        for side in steps:
            found = take_steps(side, work / side)
            checks[side] = {
                name: [float(x) for x in value.split()]
                for name, value in found
                if name.startswith("check ")
            }
        check_lists(work)
        odd = unequal(checks, sets)
        if odd and not args.photos:
            sys.exit(f"The two sides disagree on {odd}.")
        for photo in odd:
            print(f"Leaving out {copies[photo]}: the two sides read it differently.")
            photo.unlink()
        if args.photos and len(list(sets["own"].iterdir())) < 3:
            sys.exit("Too few photos are left to compare.")
        # One photo, because the port would otherwise also read the next one before it saves the window.
        first = min(next(iter(sets.values())).iterdir())
        (work / "first" / first.name).symlink_to(first.resolve())
        for side in launch:
            run(launch[side], env)
            check_shown(shot[side], first)

        times = {"python": {}, "blood": {}}
        for number in range(1, args.rounds + 1):
            print(f"Round {number} of {args.rounds}", flush=True)
            order = ("python", "blood") if number % 2 else ("blood", "python")
            for _ in range(LAUNCHES):
                for side in order:
                    _, ms, mb = run(launch[side], env)
                    times[side].setdefault("launch", []).append(ms)
                    times[side].setdefault("memory", []).append(mb)
            for side in order:
                for name, value in take_steps(side, "-"):
                    times[side].setdefault(name, []).append(float(value))

        text = f"{machine(version)}\n\nMedian, and in brackets the middle half of the runs.\n\n{report(times, sets, labels)}\n"
    print(f"\n{text}")
    # Results from the user's own photos stay out of the repository.
    if not args.photos:
        (HERE / "results.md").write_text(
            f"# Results\n\nWritten by `run.py`. README.md says what each line means.\n\n{text}"
        )
        print("Saved to bench/results.md")


if __name__ == "__main__":
    main()
