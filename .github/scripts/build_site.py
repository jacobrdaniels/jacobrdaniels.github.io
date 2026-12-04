#!/usr/bin/env python3
"""Build the published copy of the site with WebP images.

    python3 .github/scripts/build_site.py _site

Copies the repository (minus dotfiles) into the output directory, converts
every PNG and JPEG to WebP beside the original, and points relative image
references in the copied HTML and CSS at the WebP files. The repository's
own files are never changed, and the originals are still published, so
absolute URLs such as the social preview image keep working.

PNGs are converted losslessly and JPEGs at quality 80. An image whose WebP
would not be smaller is left alone. Any failure stops the build.

Requires Pillow.
"""

import os
import posixpath
import re
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
SOURCE_TYPES = {".png", ".jpg", ".jpeg"}
REWRITE_TYPES = {".html", ".css"}
JPEG_QUALITY = 80

# A relative path or root-relative path ending in an image extension, with an
# optional query string. Absolute URLs are excluded by the lookbehind.
REFERENCE = re.compile(
    r"""(?<![\w/:.-])(/?(?:[\w.-]+/)*[\w.-]+)\.(png|jpe?g)(?=[?"')\s#]|$)""",
    re.IGNORECASE,
)


def convert(path_str):
    """Write path.webp next to path; return the path if it is worth using."""
    path = Path(path_str)
    target = path.with_suffix(".webp")
    if target.exists():
        raise SystemExit(f"{target} already exists; refusing to overwrite it")
    with Image.open(path) as image:
        image = ImageOps.exif_transpose(image)
        options = {"method": 6}
        if image.info.get("icc_profile"):
            options["icc_profile"] = image.info["icc_profile"]
        if path.suffix.lower() == ".png":
            if image.mode not in ("RGB", "RGBA"):
                has_alpha = "A" in image.mode or "transparency" in image.info
                image = image.convert("RGBA" if has_alpha else "RGB")
            image.save(target, "WEBP", lossless=True, **options)
        else:
            if image.mode != "RGB":
                image = image.convert("RGB")
            image.save(target, "WEBP", quality=JPEG_QUALITY, **options)
    before, after = path.stat().st_size, target.stat().st_size
    if after >= before:
        target.unlink()
        return path_str, before, None
    return path_str, before, after


def rewrite(file, out, converted):
    """Point this file's relative image references at converted WebP files."""
    text = file.read_text(encoding="utf-8")
    base = file.parent.relative_to(out).as_posix()

    def swap(match):
        reference = match.group(1) + "." + match.group(2)
        if reference.startswith("/"):
            resolved = posixpath.normpath(reference.lstrip("/"))
        else:
            resolved = posixpath.normpath(posixpath.join(base, reference))
        if resolved in converted:
            return match.group(1) + ".webp"
        return match.group(0)

    updated, count = REFERENCE.subn(swap, text)
    if updated != text:
        file.write_text(updated, encoding="utf-8")
    return sum(1 for _ in REFERENCE.finditer(text)) - sum(1 for _ in REFERENCE.finditer(updated))


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    out = Path(sys.argv[1]).resolve()
    if out.exists():
        shutil.rmtree(out)

    def skip(directory, names):
        hidden = {n for n in names if n.startswith(".")}
        if Path(directory).resolve() == ROOT:
            hidden |= {n for n in names if (ROOT / n).resolve() == out}
        return hidden

    shutil.copytree(ROOT, out, ignore=skip)

    images = sorted(
        str(p) for p in out.rglob("*") if p.is_file() and p.suffix.lower() in SOURCE_TYPES
    )
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as pool:
        results = list(pool.map(convert, images))

    converted = set()
    total_before = total_after = 0
    for path_str, before, after in results:
        name = Path(path_str).relative_to(out).as_posix()
        if after is None:
            print(f"  kept     {name} ({before / 1024:.0f} KB; WebP was not smaller)")
            continue
        converted.add(name)
        total_before += before
        total_after += after
        print(f"  {before / 1024:6.0f} -> {after / 1024:5.0f} KB  {name}")
    print(f"converted {len(converted)} of {len(images)} images: "
          f"{total_before / 1024:.0f} -> {total_after / 1024:.0f} KB")

    rewritten = 0
    for file in sorted(out.rglob("*")):
        if file.is_file() and file.suffix.lower() in REWRITE_TYPES:
            rewritten += rewrite(file, out, converted)
    print(f"rewrote {rewritten} references")


if __name__ == "__main__":
    main()
