# trimstitch Slice-and-Stitch Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build Python script that slices a vertical image into N equal horizontal strips and stitches them side-by-side.

**Architecture:** Single Python script (`scripts/trimstitch.py`) using stdlib to orchestrate ImageMagick. Gets image dimensions via ffprobe, calculates strip geometry, runs magick command. No external Python deps.

**Tech Stack:** Python 3.13 stdlib, ImageMagick 7 (`magick` CLI), ffprobe

---

### Task 1: Write unit tests for geometry + command logic

**Files:**
- Create: `scripts/test_trimstitch.py`

- [ ] **Step 1: Write the tests**

```python
import unittest
from trimstitch import calc_strip_geometry, build_command

class TestCalcStripGeometry(unittest.TestCase):
    def test_four_strips_with_remainder(self):
        result = calc_strip_geometry(1080, 5747, 4)
        self.assertEqual(result["width"], 1080)
        self.assertEqual(result["strip_height"], 1436)
        self.assertEqual(result["trimmed_height"], 5744)

    def test_even_division(self):
        result = calc_strip_geometry(100, 100, 5)
        self.assertEqual(result["strip_height"], 20)
        self.assertEqual(result["trimmed_height"], 100)

    def test_single_strip(self):
        result = calc_strip_geometry(500, 1000, 1)
        self.assertEqual(result["strip_height"], 1000)
        self.assertEqual(result["trimmed_height"], 1000)

    def test_two_strips(self):
        result = calc_strip_geometry(800, 600, 2)
        self.assertEqual(result["strip_height"], 300)
        self.assertEqual(result["trimmed_height"], 600)

class TestBuildCommand(unittest.TestCase):
    def test_builds_expected_command(self):
        cmd = build_command("in.png", "out.png", 1080, 1436, 5744)
        expected = [
            "magick", "in.png",
            "-crop", "1080x5744+0+0",
            "+repage",
            "-crop", "1080x1436",
            "+repage",
            "+append",
            "out.png"
        ]
        self.assertEqual(cmd, expected)

    def test_remainder_calculation_integration(self):
        geo = calc_strip_geometry(1080, 5747, 4)
        self.assertEqual(geo["trimmed_height"], geo["strip_height"] * 4)

    def test_n_larger_than_height_returns_zero(self):
        result = calc_strip_geometry(100, 10, 20)
        self.assertEqual(result["strip_height"], 0)
        self.assertEqual(result["trimmed_height"], 0)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest scripts.test_trimstitch -v`
Expected: FAIL with "ModuleNotFoundError: No module named 'trimstitch'"

### Task 2: Write trimstitch.py

**Files:**
- Create: `scripts/trimstitch.py`

- [ ] **Step 1: Write implementation**

```python
import subprocess
import sys
import os
import glob

def calc_strip_geometry(width, height, n):
    strip_height = height // n
    trimmed_height = strip_height * n
    return {
        "width": width,
        "strip_height": strip_height,
        "trimmed_height": trimmed_height,
    }

def get_image_dimensions(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=width,height",
         "-of", "default=noprint_wrappers=1", path],
        capture_output=True, text=True, check=True
    )
    dims = {}
    for line in result.stdout.strip().split("\n"):
        if "=" in line:
            k, v = line.split("=", 1)
            dims[k] = int(v)
    return dims["width"], dims["height"]

def find_input_image(input_dir="input"):
    for ext in ("*.png", "*.jpg", "*.jpeg"):
        images = glob.glob(os.path.join(input_dir, ext))
        if images:
            return images[0]
    print(f"No images found in {input_dir}/")
    sys.exit(1)

def build_command(input_path, output_path, width, strip_height, trimmed_height):
    return [
        "magick", input_path,
        "-crop", f"{width}x{trimmed_height}+0+0",
        "+repage",
        "-crop", f"{width}x{strip_height}",
        "+repage",
        "+append",
        output_path
    ]

def main():
    input_path = find_input_image()
    width, height = get_image_dimensions(input_path)

    print(f"Image: {os.path.basename(input_path)} ({width}x{height})")

    try:
        n = int(input("Number of strips: "))
    except ValueError:
        print("Enter a number")
        sys.exit(1)

    if n < 1:
        print("N must be >= 1")
        sys.exit(1)

    if n > height:
        print(f"N ({n}) exceeds image height ({height})")
        sys.exit(1)

    geo = calc_strip_geometry(width, height, n)

    basename = os.path.splitext(os.path.basename(input_path))[0]
    output_path = os.path.join("output", f"{basename}_stitched_{n}.png")
    os.makedirs("output", exist_ok=True)

    cmd = build_command(input_path, output_path, geo["width"], geo["strip_height"], geo["trimmed_height"])
    print(f"Running: {' '.join(cmd)}")
    subprocess.run(cmd, check=True)
    print(f"Done → {output_path}")
    print(f"Output: {geo['width'] * n}x{geo['strip_height']}")

if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run tests to verify they pass**

Run: `python3 -m unittest scripts.test_trimstitch -v`
Expected: PASS for all 5 tests

### Task 3: End-to-end smoke test

- [ ] **Step 1: Run against actual input image with N=3**

Run: `echo "3" | python3 scripts/trimstitch.py`
Expected: Output printed, file created in `output/`

- [ ] **Step 2: Verify output dimensions**

Run: `python3 -c "
import subprocess
r = subprocess.run(['ffprobe','-v','error','-show_entries','stream=width,height','-of','default=noprint_wrappers=1', '--'] + __import__('glob').glob('output/*_stitched_3.png'), capture_output=True, text=True)
print(r.stdout)
"`

Expected: width = 3240 (1080×3), height = 1915 (5747//3)

- [ ] **Step 3: Verify output image is valid**

Run: `file output/*_stitched_3.png`
Expected: "PNG image data, 3240 x 1915"

### Task 4: Clean up and commit (if user asks)

- [ ] **Step 1: Remove test file (scaffold only, not for production)**

Run: `rm scripts/test_trimstitch.py`
