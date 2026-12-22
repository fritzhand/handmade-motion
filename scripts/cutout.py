"""Cut drawn figures out of a plain background: motion cutout <image|dir> [...]

Flood-fills the background colour in from the border, so ink lines stay crisp where a matting model
would blur them. Needs a plain background; use `motion clean` for photographs and busy scenes.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

IMAGES = {".png", ".jpg", ".jpeg", ".webp"}
EDGE = 12  # px of border sampled for the background colour


def cut(src: Path, tolerance: int, crop: bool) -> Image.Image:
    im = Image.open(src).convert("RGB")
    a = np.asarray(im).astype(float)
    e = EDGE
    border = np.concatenate([x.reshape(-1, 3) for x in (a[:e], a[-e:], a[:, :e], a[:, -e:])])
    near = np.abs(a - np.median(border, axis=0)).max(axis=2) < tolerance
    # only background that touches the border goes, so a white shirt or a page survives
    labels, _ = ndimage.label(near)
    touching = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
    figure = ~np.isin(labels, touching[touching > 0])
    parts, n = ndimage.label(figure)
    if not n:
        raise ValueError("nothing left after removing the background; try a lower --tolerance")
    sizes = ndimage.sum(figure, parts, range(1, n + 1))
    figure = np.isin(parts, np.flatnonzero(sizes > sizes.max() * 0.02) + 1)
    mask = Image.fromarray((figure * 255).astype("uint8"))
    im.putalpha(mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8)))
    return im.crop(mask.getbbox()) if crop else im


def main() -> int:
    ap = argparse.ArgumentParser(prog="motion cutout", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+", type=Path)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1] / "out" / "cutout",
                    help="folder for the results (default: out/cutout)")
    ap.add_argument("--tolerance", type=int, default=20, help="how far from the background colour still counts as it (0-255)")
    ap.add_argument("--no-crop", action="store_true", help="keep the full canvas, so poses painted on one canvas stay aligned")
    ap.add_argument("--check", action="store_true", help="also write check.png: every cut-out on a loud colour")
    a = ap.parse_args()
    files = [f for p in a.inputs for f in
             (sorted(x for x in p.iterdir() if x.suffix.lower() in IMAGES) if p.is_dir() else [p])]
    a.out.mkdir(parents=True, exist_ok=True)
    done, failed = [], 0
    for f in files:
        dst = a.out / f"{f.stem}.png"
        try:
            if dst.resolve() == f.resolve():
                raise ValueError("would overwrite the original; choose another --out")
            im = cut(f, a.tolerance, not a.no_crop)
        except (OSError, ValueError) as err:
            print(f"  !! {f}: {err}", file=sys.stderr)
            failed += 1
            continue
        im.save(dst, optimize=True)
        done.append(im)
        print(f"  -> {dst} ({im.width}x{im.height})")
    if a.check and done:
        small = [i.resize((max(1, round(i.width * 480 / i.height)), 480)) for i in done]
        sheet = Image.new("RGB", (sum(i.width + 20 for i in small), 500), (90, 170, 120))
        x = 10
        for i in small:
            sheet.paste(i, (x, 10), i)
            x += i.width + 20
        sheet.save(a.out / "check.png")
        print(f"  -> {a.out / 'check.png'}")
    return 1 if failed or not files else 0


if __name__ == "__main__":
    raise SystemExit(main())
