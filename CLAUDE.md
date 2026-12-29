# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

**Glimpse** is a random image viewer for Linux, written in [Blood](https://blood-lang.org/) 0.0.26. Everything is in
`blood/`. Until 1.7.1 it was a Python app; that code is in git under the tag `v1.7.1`.

- `blood/`: the app and its tests. `blood/README.md` has the file map, the keys and the commands.
- `bench/`: how fast the app is, and the last comparison with the Python app.
- `.scratch/`: plans, not in git.

## Commands

Run these inside `blood/`. The compiler is at `~/.blood/bin/blood` and may not be on `PATH`.

```sh
blood test                                        # after each edit; needs no window or GPU
blood check && blood lint                         # once at the end
blood build glimpse.main -o /tmp/glimpse
/tmp/glimpse FOLDER --headless-render out.png --frames 1   # a picture of the window
blood run --release glimpse.bench.main -- FOLDER  # times
```

Load the `blood` skill first. Blood is pre-alpha and changes between versions, so `package.blood` pins 0.0.26. Trust
`blood guide TOPIC` and `blood show --docs NAME` over memory.

## How it is built

- `app.blood` holds the state (`App`), the messages (`Msg`) and `App.update`. It never touches files or the GPU. When a
  message needs either, it sets `a.job`.
- `view.blood` draws the state and turns input into messages.
- `loader.blood` scans and decodes on worker threads. `gallery.blood` decides what to read, keep and drop.
- `main.blood` runs the window loop and puts pixels on the GPU.

Keep this split: it is why `view_tests.blood` can drive the real view and state without a screen. An answer from a
loader that comes late, or after a cancel, must change nothing on screen or on disk.

## Care

- `~/.local/share/glimpse/collections` and `~/.config/glimpse` hold the user's real collections and settings. Set
  `XDG_DATA_HOME` and `XDG_CONFIG_HOME` to empty folders for tests and experiments.
- The format of the collection files is shared with the installed Python version 1.7.1. Do not change it.
- The user's shell is fish. Commands for them must be valid fish.

## Agent skills

### Issue tracker

Issues are tracked as local markdown files under `.scratch/<feature>/` — no remote issue tracker. See `docs/agents/issue-tracker.md`.

### Triage labels

Default five-role vocabulary: needs-triage, needs-info, ready-for-agent, ready-for-human, wontfix. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context layout: one `CONTEXT.md` + `docs/adr/` at the repo root. See `docs/agents/domain.md`.
