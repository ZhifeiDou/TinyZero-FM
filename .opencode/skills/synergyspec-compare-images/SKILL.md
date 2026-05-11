---
name: synergyspec-compare-images
description: "Pixel-level image comparison utility. Compares two images and reports the percentage of differing pixels, optionally saving a visual diff image."
license: MIT
compatibility: "Requires uv (https://docs.astral.sh/uv/). Run scripts with: uv run scripts/compare_images.py"
metadata:
  author: synergyspec
  version: "1.0"
  generatedBy: "1.1.1"
---

## Overview

Compare two images pixel-by-pixel and report how many pixels differ. Optionally save a visual diff image highlighting the differences.

## Available scripts

- **`scripts/compare_images.py`** — Self-contained comparison script. Accepts all input via CLI flags; outputs JSON to stdout.

## Workflow

### Basic comparison

```bash
uv run scripts/compare_images.py IMAGE1 IMAGE2
```

### Save a diff image

```bash
uv run scripts/compare_images.py IMAGE1 IMAGE2 --diff-output diff.png
```

### Adjust sensitivity

```bash
uv run scripts/compare_images.py IMAGE1 IMAGE2 --threshold 0.05
```

### Preview without writing files

```bash
uv run scripts/compare_images.py IMAGE1 IMAGE2 --diff-output diff.png --dry-run
```

## Script reference

```
uv run scripts/compare_images.py [OPTIONS] IMAGE1 IMAGE2

Compare two images pixel-by-pixel and report differences.

Arguments:
  IMAGE1            Path to the first (baseline) image
  IMAGE2            Path to the second (actual) image

Options:
  --diff-output FILE   Save a visual diff image to FILE (PNG)
  --threshold FLOAT    Per-pixel sensitivity, 0.0–1.0 (default: 0.1)
                       Lower = stricter. 0.1 treats colours within ~10%
                       brightness as matching.
  --include-aa         Count anti-aliased pixels as differences
  --dry-run            Validate inputs and report what would happen;
                       do not write any files
  --help               Show this message and exit

Exit codes:
  0   Images are identical (within threshold)
  1   Images differ
  2   Error (missing file, unsupported format, invalid arguments)
```

## Output format

On success the script writes a JSON object to stdout:

```json
{
  "success": true,
  "diff_pixels": 42,
  "total_pixels": 307200,
  "percent_diff": 0.0137,
  "width": 640,
  "height": 480,
  "diff_image_path": "/abs/path/to/diff.png",
  "message": "Comparison complete: 42 pixels differ (0.01%)"
}
```

On error the script writes to stderr and exits with code 2:

```
Error: IMAGE1 not found: /path/to/missing.png
Usage: uv run scripts/compare_images.py IMAGE1 IMAGE2 [OPTIONS]
```

## Notes

- Supported formats: PNG, JPEG/JPG, BMP, GIF (first frame), WebP.
- If the images have different dimensions they are resized to the smaller of the two before comparison.
- `diff_image_path` is omitted from the JSON when `--diff-output` is not supplied.
- All dependencies are declared inline (PEP 723) — no separate `pip install` step needed when using `uv run`.
- Requires [uv](https://docs.astral.sh/uv/) (`pip install uv` or `brew install uv`).

