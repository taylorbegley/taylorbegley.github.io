"""Crop and resize the headshot into the sizes the site uses.

Run from the project folder:   python tools/prep_headshot.py
Reads the original photo location from local.toml and writes small,
web-ready copies into assets/img/. The original is never modified.
"""
from pathlib import Path
import tomllib

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img"

# Crop boxes are (left, top, right, bottom) in pixels of the 1664x2025 original.
SQUARE_BOX = (0, 50, 1664, 1714)      # head and shoulders, 1:1
PORTRAIT_BOX = (22, 0, 1642, 2025)    # nearly the full frame, 4:5

SQUARE_SIZES = [200, 400, 600]        # displayed at up to ~200px, 2x and 3x for sharp screens
PORTRAIT_SIZES = [(400, 500), (800, 1000)]


def main() -> None:
    local = tomllib.loads((ROOT / "local.toml").read_text(encoding="utf-8"))
    src = Path(local["headshot_source"])
    OUT.mkdir(parents=True, exist_ok=True)

    with Image.open(src) as im:
        im = im.convert("RGB")
        square = im.crop(SQUARE_BOX)
        for s in SQUARE_SIZES:
            out = OUT / f"headshot-square-{s}.jpg"
            square.resize((s, s), Image.LANCZOS).save(out, "JPEG", quality=86, optimize=True, progressive=True)
            print(f"wrote {out.name} ({out.stat().st_size // 1024} KB)")
        portrait = im.crop(PORTRAIT_BOX)
        for w, h in PORTRAIT_SIZES:
            out = OUT / f"headshot-portrait-{w}.jpg"
            portrait.resize((w, h), Image.LANCZOS).save(out, "JPEG", quality=86, optimize=True, progressive=True)
            print(f"wrote {out.name} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
