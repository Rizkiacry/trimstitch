import subprocess
import sys
import os
import glob

HOME = os.path.expanduser("~")
DEFAULT_DIR = os.path.join(HOME, "storage", "downloads")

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

def find_input_image(input_dir=DEFAULT_DIR):
    images = []
    for ext in ("*.png", "*.jpg", "*.jpeg"):
        images.extend(glob.glob(os.path.join(input_dir, ext)))
    if not images:
        print(f"No images found in {input_dir}/")
        sys.exit(1)
    return max(images, key=os.path.getmtime)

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
    n = None
    input_dir = DEFAULT_DIR
    output_dir = DEFAULT_DIR

    args = sys.argv[1:]
    if len(args) >= 1:
        n = int(args[0])
    if len(args) >= 2:
        input_dir = args[1]
    if len(args) >= 3:
        output_dir = args[2]

    input_path = find_input_image(input_dir)
    width, height = get_image_dimensions(input_path)

    print(f"Image: {os.path.basename(input_path)} ({width}x{height})")

    if n is None:
        n = int(input("Number of strips: "))

    if n < 1:
        print("N must be >= 1")
        sys.exit(1)

    if n > height:
        print(f"N ({n}) exceeds image height ({height})")
        sys.exit(1)

    geo = calc_strip_geometry(width, height, n)

    output_path = os.path.join(output_dir, "sliced.png")
    os.makedirs(output_dir, exist_ok=True)

    cmd = build_command(input_path, output_path, geo["width"], geo["strip_height"], geo["trimmed_height"])
    print(f"Running: {' '.join(cmd)}")
    subprocess.run(cmd, check=True)
    print(f"Done \u2192 {output_path}")
    print(f"Output: {geo['width'] * n}x{geo['strip_height']}")

if __name__ == "__main__":
    main()
