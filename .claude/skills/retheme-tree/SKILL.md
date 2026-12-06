---
name: retheme-tree
description: Re-theme the Hand-Gesture Christmas Tree game with the user's own tree picture, star, snowflake, text and colors, and build a new self-contained HTML file. Use when the user wants their own version of the hand-gesture tree, a different tree or topper image, a different greeting or language text, a different color scheme, or a different number of circles to grow the tree.
---

# Re-theme the Hand-Gesture Christmas Tree

The game is one HTML file built from `src/template.html` by `tools/build_theme.py`. Every option defaults to the original theme, so you only pass what the user wants changed.

## 1. Ask the user for their theme

Ask in one message, list every option with its current default, and say they can skip any to keep the default. If they attached images in the chat, save them in `themes/<theme-name>/` first and use those paths.

| Option | What it is | Default |
|---|---|---|
| `--tree` | Tree picture, upright, tip at the top. Transparent PNG/WebP is best. | gold impasto tree (`themes/default/tree.webp`) |
| `--remove-bg` | Add when the tree photo has a plain, solid background | off |
| `--star` | Topper the player drags onto the tree (square-ish, transparent) | gold star (`themes/default/star.webp`) |
| `--snowflake` | Falling snowflake sprite (square, transparent) | white flake (`themes/default/snowflake.webp`) |
| `--title-zh` / `--title-en` | Title on the start screen and browser tab | `手势圣诞树` / `Hand-Gesture Christmas Tree` |
| `--greeting` | Big line on the heart finale | `Merry Christmas` |
| `--subline-zh` / `--subline-en` | Line under the greeting | `圣诞快乐` / `Happy Holidays` |
| `--sky` | 8 sky brush colors, dark to light | `#0e2566,#173a8c,#2150ad,#3466c4,#4e82d6,#7aa3e2,#a9c5ee,#dbe7f7` |
| `--sky-base` | Sky fill under the strokes | `#173a8c` |
| `--moon` | Crescent moon | `#f2c94c` |
| `--night` | Page background | `#0d1d4a` |
| `--accent` | Buttons and highlights | `#f4c542` |
| `--finale-palette` | 8 brush colors for the finale | `#ff5fb2,#ff8cc8,#ffc2e2,#e8358f,#ff3d9e,#ffe1f1,#ff74bd,#d42a83` |
| `--finale-gradient` | 3 colors behind the finale, center to edge | `#ffb8de,#ff5fb2,#c81f78` |
| `--heart-gradient` | 3 colors inside the heart, highlight to edge | `#ffc4e4,#ff5fb2,#d6237f` |
| `--turns` | Hand circles needed to grow the tree (1–12) | `4` |
| `--out` | Output file | `index.html` |

When the user describes a style in words ("purple and silver", "warm sunset"), turn it into concrete hex colors for `--sky`, `--finale-palette` and the gradients, and show them the colors you picked before building.

Picture tips to pass on:
- Any upright shape with a pointed top works: a tree, a cake, a cat silhouette. The game wraps it around a cone when it spins.
- A picture with a transparent background gives the cleanest edge. For a photo on a plain wall or white paper, use `--remove-bg`; raise `--bg-tolerance` (default 40) if background is left over, lower it if the tree gets eaten.
- If the trunk is detected wrongly (the lights sit too low or high), pass `--tree-cut <y>`: the pixel row where the foliage ends in the trimmed picture.

## 2. Build

From the repository root:

```bash
uv run tools/build_theme.py --tree themes/<name>/tree.png --title-en "..." --out dist/<name>.html
```

`uv` installs Pillow, NumPy and SciPy for the script automatically. Without `uv`: `pip install pillow numpy scipy` then `python tools/build_theme.py ...`.

Don't overwrite the root `index.html` unless the user asks to replace the original theme. With no arguments, the script rebuilds the original byte for byte.

## 3. Check it

1. Confirm the script printed `wrote <file>` and the file is under ~1 MB.
2. If Chrome is available, take a headless screenshot of the finished scene and look at it before reporting:
   ```bash
   sed 's#</body>#<script>setTimeout(()=>document.getElementById("startMouse").click(),300);setTimeout(()=>window.__dbg.forceEnd(),1200);</script></body>#' dist/<name>.html > /tmp/shot.html
   "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --window-size=450,800 --virtual-time-budget=2600 --screenshot=/tmp/shot.png file:///tmp/shot.html
   ```
   The tree should be fully drawn on the sky, with a small heart starting to grow. A blank scene can just be timing: run it once more before debugging.
3. Tell the user how to play it: open the file in Chrome (Safari blocks the camera for local files), or host it on any https address such as GitHub Pages.
