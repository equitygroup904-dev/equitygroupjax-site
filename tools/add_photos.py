#!/usr/bin/env python3
"""Turn deal photos into web-ready files for a deal page.

Usage:
  python3 -I tools/add_photos.py <name-prefix> <alt-prefix> photo1.jpg [photo2.jpg ...]

  name-prefix  e.g. "1922-college-cir-s-jacksonville-32209"
  alt-prefix   e.g. "1922 College Cir S, Jacksonville FL 32209"

Each photo is turned upright, stripped of all metadata (GPS, camera info),
resized to 1280 px on the long side and saved as img/deals/<name-prefix>-<n>.webp.
Prints the JSON "photos" list to paste into content/deals.json (edit the alt
text so each one says what the photo shows, e.g. "Front of the house at ...").
Existing files are never overwritten; numbering continues after them.
"""
import json, os, re, sys
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "img", "deals")


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    prefix, alt_prefix, files = sys.argv[1], sys.argv[2], sys.argv[3:]
    assert re.fullmatch(r"[a-z0-9-]+", prefix), "name-prefix: lowercase letters, digits and dashes only"
    os.makedirs(OUT, exist_ok=True)
    taken = [int(m.group(1)) for f in os.listdir(OUT) if (m := re.fullmatch(re.escape(prefix) + r"-(\d+)\.webp", f))]
    n = max(taken, default=0)
    photos = []
    for f in files:
        im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
        im.thumbnail((1280, 1280), Image.LANCZOS)
        clean = Image.new("RGB", im.size)  # fresh image = no EXIF/GPS carried over
        clean.paste(im)
        n += 1
        name = f"{prefix}-{n}.webp"
        clean.save(os.path.join(OUT, name), "WEBP", quality=72, method=6)
        photos.append({"src": f"/img/deals/{name}", "alt": f"{alt_prefix} (photo {n})"})
        print(f"{f} -> img/deals/{name} {clean.size[0]}x{clean.size[1]} {os.path.getsize(os.path.join(OUT, name)) // 1024} KB", file=sys.stderr)
    print(json.dumps(photos, indent=2))


if __name__ == "__main__":
    main()
