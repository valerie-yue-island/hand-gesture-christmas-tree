# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=10", "numpy>=1.24", "scipy>=1.10"]
# ///
"""Build a themed copy of the Hand-Gesture Christmas Tree as one self-contained HTML file.

Every option defaults to the original theme, so running with no arguments rebuilds
the original game byte for byte:

    uv run tools/build_theme.py                       # -> index.html (original theme)
    uv run tools/build_theme.py --tree my-tree.png --title-en "Our Tree" --out dist/our-tree.html

Run with --help for the full list.
"""
from __future__ import annotations

import argparse
import base64
import html
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "src" / "template.html"
DEFAULT_THEME = ROOT / "themes" / "default"

# ---- the original theme: every value here is a default for the matching option ----
DEFAULTS = {
    "tree": DEFAULT_THEME / "tree.webp",
    "tree_core": DEFAULT_THEME / "tree-core.webp",
    "star": DEFAULT_THEME / "star.webp",
    "snowflake": DEFAULT_THEME / "snowflake.webp",
    "tree_cx": 399,  # geometry of the default tree painting
    "tree_cut": 1254,
    "title_zh": "手势圣诞树",
    "title_en": "Hand-Gesture Christmas Tree",
    "greeting": "Merry Christmas",
    "subline_zh": "圣诞快乐",
    "subline_en": "Happy Holidays",
    "turns": 4,
    "night": "#0d1d4a",
    "accent": "#f4c542",
    "sky": ["#0e2566", "#173a8c", "#2150ad", "#3466c4", "#4e82d6", "#7aa3e2", "#a9c5ee", "#dbe7f7"],
    "sky_base": "#173a8c",
    "moon": "#f2c94c",
    "finale_palette": ["#ff5fb2", "#ff8cc8", "#ffc2e2", "#e8358f", "#ff3d9e", "#ffe1f1", "#ff74bd", "#d42a83"],
    "finale_gradient": ["#ffb8de", "#ff5fb2", "#c81f78"],
    "heart_gradient": ["#ffc4e4", "#ff5fb2", "#d6237f"],
}

ALPHA_SOLID = 100  # alpha above this counts as part of the tree
TREE_MAX_H = 1372  # keeps the file around half a megabyte
STAR_MAX = 160
FLAKE_MAX = 190
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


# ---------------- argument parsing ----------------
def color(v: str) -> str:
    if not HEX.match(v):
        raise argparse.ArgumentTypeError(f"{v!r} is not a #rrggbb color")
    return v.lower()


def colors(n: int):
    def parse(v: str) -> list[str]:
        out = [color(c.strip()) for c in v.split(",") if c.strip()]
        if len(out) != n:
            raise argparse.ArgumentTypeError(f"expected {n} comma-separated colors, got {len(out)}")
        return out
    return parse


def parse_args(argv=None) -> argparse.Namespace:
    d = DEFAULTS
    p = argparse.ArgumentParser(description="Re-theme the Hand-Gesture Christmas Tree. Every option defaults to the original theme.",
                                formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    p.add_argument("--out", type=Path, default=ROOT / "index.html", help="where to write the finished HTML")

    g = p.add_argument_group("images (PNG/WebP/JPG; transparent background works best)")
    g.add_argument("--tree", type=Path, default=d["tree"], help="the tree picture, upright, tip at the top")
    g.add_argument("--remove-bg", action="store_true", help="the tree photo has a plain background: cut it out by flood-filling from the corners")
    g.add_argument("--bg-tolerance", type=int, default=40, help="how different a pixel can be from the corner color and still count as background (with --remove-bg)")
    g.add_argument("--star", type=Path, default=d["star"], help="the topper the player drags onto the tree")
    g.add_argument("--snowflake", type=Path, default=d["snowflake"], help="the falling snowflake sprite")
    g.add_argument("--tree-cx", type=int, default=None, help="x of the tree's center line in the tree picture (default: the tip's column; 399 for the default tree)")
    g.add_argument("--tree-cut", type=int, default=None, help="y where the foliage ends and the trunk starts (default: detected; 1254 for the default tree)")

    g = p.add_argument_group("text")
    g.add_argument("--title-zh", default=d["title_zh"], help="Chinese title")
    g.add_argument("--title-en", default=d["title_en"], help="English title")
    g.add_argument("--greeting", default=d["greeting"], help="big line on the heart finale")
    g.add_argument("--subline-zh", default=d["subline_zh"], help="Chinese line under the greeting")
    g.add_argument("--subline-en", default=d["subline_en"], help="English line under the greeting")

    g = p.add_argument_group("colors")
    g.add_argument("--night", type=color, default=d["night"], help="page background behind the scene")
    g.add_argument("--accent", type=color, default=d["accent"], help="buttons and highlights")
    g.add_argument("--sky", type=colors(8), default=d["sky"], help="8 sky brush colors, dark to light")
    g.add_argument("--sky-base", type=color, default=d["sky_base"], help="sky fill under the brush strokes")
    g.add_argument("--moon", type=color, default=d["moon"], help="crescent moon")
    g.add_argument("--finale-palette", type=colors(8), default=d["finale_palette"], help="8 brush colors for the heart finale")
    g.add_argument("--finale-gradient", type=colors(3), default=d["finale_gradient"], help="3 colors, center to edge, behind the finale")
    g.add_argument("--heart-gradient", type=colors(3), default=d["heart_gradient"], help="3 colors, highlight to edge, inside the heart")

    g = p.add_argument_group("gameplay")
    g.add_argument("--turns", type=int, default=d["turns"], choices=range(1, 13), metavar="1-12", help="hand circles needed to grow the tree")
    return p.parse_args(argv)


# ---------------- images ----------------
def data_uri(raw: bytes) -> str:
    return "data:image/webp;base64," + base64.b64encode(raw).decode()


def webp(img) -> bytes:
    buf = io.BytesIO()
    img.save(buf, "WEBP", quality=88, method=6)
    return buf.getvalue()


def load_rgba(path: Path):
    from PIL import Image, ImageOps
    if not path.is_file():
        sys.exit(f"image not found: {path}")
    return ImageOps.exif_transpose(Image.open(path)).convert("RGBA")


def remove_background(img, tolerance: int):
    """Clear every pixel connected to the border whose color is close to the corners' color."""
    import numpy as np
    from scipy import ndimage
    a = np.array(img)
    rgb = a[:, :, :3].astype(int)
    corners = np.array([rgb[0, 0], rgb[0, -1], rgb[-1, 0], rgb[-1, -1]])
    bg = np.median(corners, axis=0)
    near = np.sqrt(((rgb - bg) ** 2).sum(2)) <= tolerance
    lab, _ = ndimage.label(near)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    a[np.isin(lab, list(edge)), 3] = 0
    from PIL import Image
    return Image.fromarray(a)


def fit(img, max_w: int, max_h: int):
    from PIL import Image
    bbox = img.getchannel("A").point(lambda v: 255 if v > ALPHA_SOLID else 0).getbbox()
    if bbox:
        img = img.crop(bbox)
    s = min(1.0, max_w / img.width, max_h / img.height)
    if s < 1:
        img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    return img


def sprite(path: Path, default: Path, size: int) -> str:
    if path.resolve() == default.resolve():
        return data_uri(default.read_bytes())
    return data_uri(webp(fit(load_rgba(path), size, size)))


def tree_geometry(alpha, cx: int | None, cut: int | None) -> dict:
    """The game needs the tree's width at every 4th row, its center line and where the trunk starts."""
    import numpy as np
    solid = alpha > ALPHA_SOLID
    h, w = solid.shape
    rows = np.where(solid.any(1))[0]
    if not len(rows):
        sys.exit("the tree picture is fully transparent")
    if cx is None:
        cx = int(round(np.where(solid[rows[0]])[0].mean()))
    hw = []
    for y in range(0, h, 4):
        xs = np.where(solid[y])[0]
        hw.append(int(max(cx - xs[0], xs[-1] - cx)) if len(xs) else 0)
    if cut is None:
        spans = [(np.ptp(np.where(solid[y])[0]) if solid[y].any() else 0) for y in range(h)]
        cut, widest = rows[-1], 0
        for y in range(h):
            widest = max(widest, spans[y])
            if y > h * 0.5 and spans[y] < widest * 0.35:
                cut = y
                break
    return {"w": w, "h": h, "cx": cx, "cut": int(cut), "hw": hw}


def core_fill(img) -> bytes:
    """Fill the transparent area with the nearest tree color, so spinning never samples empty pixels."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    a = np.array(img)
    _, (iy, ix) = ndimage.distance_transform_edt(a[:, :, 3] <= ALPHA_SOLID, return_indices=True)
    return webp(Image.fromarray(a[iy, ix, :3]))


def tree_assets(args) -> tuple[str, str, dict]:
    import numpy as np
    d = DEFAULTS
    if args.tree.resolve() == d["tree"].resolve() and not args.remove_bg:
        from PIL import Image
        alpha = np.array(Image.open(d["tree"]).convert("RGBA"))[:, :, 3]
        geo = tree_geometry(alpha, args.tree_cx if args.tree_cx is not None else d["tree_cx"],
                            args.tree_cut if args.tree_cut is not None else d["tree_cut"])
        return data_uri(d["tree"].read_bytes()), data_uri(d["tree_core"].read_bytes()), geo
    img = load_rgba(args.tree)
    if args.remove_bg:
        img = remove_background(img, args.bg_tolerance)
    if not (np.array(img)[:, :, 3] <= ALPHA_SOLID).any():
        sys.exit("the tree picture has no transparent background; add --remove-bg or cut it out first")
    img = fit(img, round(TREE_MAX_H * 0.62), TREE_MAX_H)
    geo = tree_geometry(np.array(img)[:, :, 3], args.tree_cx, args.tree_cut)
    return data_uri(webp(img)), data_uri(core_fill(img)), geo


# ---------------- template ----------------
def js(v) -> str:
    return json.dumps(v, ensure_ascii=False).replace("</", "<\\/")


def build(args) -> str:
    tree, core, geo = tree_assets(args)
    v = {
        "title_zh": args.title_zh, "title_en": args.title_en, "greeting": args.greeting,
        "subline_zh": args.subline_zh, "subline_en": args.subline_en,
        "s1_zh": f"手在树的位置画圈，转 {args.turns} 圈树就长出来",
        "s1_en": f"Circle over the tree — {args.turns} turns and it grows",
        "turns": str(args.turns), "night": args.night, "accent": args.accent,
        "sky": args.sky, "sky_base": args.sky_base, "moon": args.moon,
        "finale_palette": args.finale_palette, "finale_palette_7": args.finale_palette[:7],
        "finale_gradient": args.finale_gradient, "heart_gradient": args.heart_gradient,
    }
    imgs = {"tree": tree, "tree_core": core,
            "star": sprite(args.star, DEFAULTS["star"], STAR_MAX),
            "snowflake": sprite(args.snowflake, DEFAULTS["snowflake"], FLAKE_MAX)}

    def fill(m: re.Match) -> str:
        kind, key = m.group(1), m.group(2)
        if kind == "TGEO":
            return json.dumps(geo)
        if kind == "IMG":
            return imgs[key]
        name, _, idx = key.partition(".")
        val = v[name][int(idx)] if idx else v[name]
        return {"JS": js, "JSON": lambda x: json.dumps(x, separators=(",", ":")),
                "HTML": lambda x: html.escape(x, quote=False), "RAW": str}[kind](val)

    # placeholders look like {{TGEO}} or {{KIND:key}}, e.g. {{JS:title_en}}, {{JS:sky.0}}
    return re.sub(r"\{\{([A-Z]+)(?::([a-z_0-9.]+))?\}\}", fill, TEMPLATE.read_text(encoding="utf-8"))


def main(argv=None):
    args = parse_args(argv)
    out = build(args)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(out, encoding="utf-8")
    print(f"wrote {args.out} ({len(out.encode()) / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
