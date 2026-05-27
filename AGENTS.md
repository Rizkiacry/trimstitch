# trimstitch — AGENTS.md

## Usage

```
just slice N           # slice newest image in ~/storage/downloads → sliced.png
```

## Default dirs

Input/output both default to `~/storage/downloads` (Android Termux storage). Override:

```
python3 scripts/trimstitch.py N [input_dir] [output_dir]
```

## Script

- `scripts/trimstitch.py` — finds most recent image in input dir, slices into N equal strips, stitches side-by-side, saves `sliced.png` to output dir
- `scripts/test_trimstitch.py` — 7 unit tests
- `justfile` — `just slice N` entry point

## Tooling

- Python 3.13, ffmpeg, ImageMagick 7 (`magick`), `just` — all on `$PATH`

## Git

Repo: https://github.com/Rizkiacry/trimstitch
