# trimstitch: slice vertical image → side-by-side strips

## What

Single script that:
1. Takes a tall vertical image (Chrome screenshot, 1080×5747)
2. Asks user for N (number of equal horizontal strips)
3. Slices image into N equal strips
4. Stitches them side-by-side horizontally
5. Saves to `output/`

## Tool

**ImageMagick `magick`** — already installed on `$PATH`.
Python wrapper (stdlib only) to prompt for N and invoke ImageMagick.

## Command

```
magick input.png -crop 100%x(N%) +repage +append output.png
```

Where N% = (100/N). For N=4: `-crop 100%x25%`.

Remainder pixels: bottom edge trimmed if height not divisible by N.

## Output

`output/{input-basename}_stitched_N.png`

## File

Single script: `scripts/trimstitch.py`
