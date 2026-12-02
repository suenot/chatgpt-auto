"""Technical check of a produced picture: real alpha channel, and a light/dark theme preview to look at.

The preview puts the picture side by side on a light (#F9F9F9) and a dark (#242424) page background, so one Read
shows whether it works in both themes (halos, white backplates, lost silhouettes).
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image

LIGHT, DARK = (0xF9, 0xF9, 0xF9), (0x24, 0x24, 0x24)


def analyze(path: str | Path) -> dict:
    im = Image.open(path)
    info = {"mode": im.mode, "w": im.width, "h": im.height, "has_alpha": False}
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        a = im.convert("RGBA").getchannel("A")
        hist = a.histogram()
        total = im.width * im.height
        transparent = hist[0] / total
        partial = sum(hist[1:255]) / total
        lo, hi = a.getextrema()
        info.update(has_alpha=lo < 255, alpha_min=lo, alpha_max=hi, transparent_pct=round(100 * transparent, 1),
                    partial_pct=round(100 * partial, 1))
        # corners fully opaque = probably a baked background even though the file has an alpha channel
        corners = [a.getpixel(p) for p in ((0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1))]
        info["corners_transparent"] = sum(c == 0 for c in corners)
        # a clean isolated subject leaves the frame border transparent; haze / backplates show up there first
        b = max(4, min(im.width, im.height) // 40)
        band = [a.crop(box) for box in ((0, 0, im.width, b), (0, im.height - b, im.width, im.height),
                                        (0, 0, b, im.height), (im.width - b, 0, im.width, im.height))]
        n = sum(x.width * x.height for x in band)
        visible = sum(sum(x.histogram()[25:]) for x in band)
        info["border_visible_pct"] = round(100 * visible / n, 1)
    if not info["has_alpha"]:
        info["note"] = "no transparency: the picture has a baked background"
    elif info.get("transparent_pct", 0) < 5:
        info["note"] = "alpha channel present but almost nothing is transparent: likely a baked background"
    elif info.get("border_visible_pct", 0) > 5:
        info["note"] = ("frame border is not transparent: haze, backplate or a cropped subject; check the preview on the "
                        "dark side and regenerate from a full prompt rather than editing")
    elif info.get("transparent_pct", 0) > 98:
        info["note"] = "almost everything is transparent: the subject may be missing"
    return info


def theme_preview(path: str | Path, out: str | Path, side: int = 560) -> str:
    """Side-by-side preview on the light and dark page background (scaled to `side` px high)."""
    im = Image.open(path).convert("RGBA")
    im.thumbnail((side * 2, side))
    pad = 24
    sheet = Image.new("RGB", (2 * (im.width + 2 * pad), im.height + 2 * pad), LIGHT)
    for k, bg in enumerate((LIGHT, DARK)):
        tile = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), bg + (255,))
        tile.alpha_composite(im, (pad, pad))
        sheet.paste(tile.convert("RGB"), (k * (im.width + 2 * pad), 0))
    sheet.save(out)
    return str(out)
