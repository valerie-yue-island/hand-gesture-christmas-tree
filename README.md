# Hand-Gesture Christmas Tree · 手势圣诞树

English | [中文](README.zh-CN.md)

Grow, decorate and spin a Van Gogh-style golden Christmas tree with your bare hands, in front of your webcam. Draw circles in the air to grow the tree, wind on fairy lights, pinch the star onto the top, make it snow, and make a heart with both hands for the finale.

Everything is one HTML file. There's no server, no install and no build step to play it. The camera picture never leaves your computer.

## Play

1. Open `index.html` in **Chrome** or Edge. Safari blocks the camera for files opened from disk, so for Safari host it on an `https` address such as GitHub Pages.
2. Click **Turn on camera** (开启摄像头) and allow camera access. Or click **Try with mouse** (先用鼠标试试) to play without a camera.
3. Stand about half an arm from the camera, in good light.

| Step | Gesture | What happens |
|---|---|---|
| 1 | Draw circles in the air over the tree, 4 turns | The tree paints itself in along a glowing spiral |
| 2 | Bring your hand to the bottom of the tree, then 3 more circles | A string of fairy lights winds up the tree |
| 3 | Pinch thumb and index finger on the star, drag it to the tip | The star snaps on with a burst of sparks |
| 4 | Open hand, sweep to the left | The tree spins, and keeps turning with momentum |
| 5 | Make a fist, hold it a moment, then open your hand | Snow falls from where your hand is |
| 6 | Make a heart with both hands | The heart grows to fill the screen: *Merry Christmas* |

**Mouse and keyboard:** drag in circles to grow the tree and hang the lights. Drag the star to the top. Shift-drag or right-drag to the left (or press ← / →) to spin. <kbd>Space</kbd> makes it snow, <kbd>H</kbd> plays the finale, <kbd>R</kbd> restarts.

The page switches between Chinese and English (it starts in your browser's language), and between portrait and landscape layouts.

## Is this sign language recognition?

No. The game recognizes a small set of **hand gestures**, not sign language. It has no sign-language model and doesn't understand signed words.

It uses **Google MediaPipe Hand Landmarker**, which finds hands in each video frame and returns 21 points per hand (wrist, knuckles and fingertips). The game then applies its own simple geometric rules to those points to decide which gesture you're making.

| | |
|---|---|
| Model | MediaPipe Hand Landmarker, `hand_landmarker.task` (float16), loaded from Google's model storage |
| Library | `@mediapipe/tasks-vision` 0.10.14 (WebAssembly), loaded from the jsDelivr CDN |
| Settings | Video mode, up to 2 hands, detection and tracking confidence 0.5, GPU with automatic fallback to CPU |
| Where it runs | In your browser, on your device. Frames aren't uploaded anywhere |

The first camera start downloads the model and library (a few MB), so it needs an internet connection. Mouse mode works offline.

### How each gesture is detected

All distances are divided by the size of your hand (wrist to middle knuckle), so they work at any distance from the camera.

- **Finger extended:** the fingertip is farther from the wrist than its middle joint is (×1.12).
- **Circle:** the game follows your index fingertip (or palm if the finger is curled) over the last 1.4 seconds, finds the center of that path, and adds up how far you've turned around it. Circling only counts inside the glowing area over the tree.
- **Pinch:** thumb tip and index tip come closer than 0.32 hand sizes. They have to open past 0.5 to let go, so the star doesn't flicker loose.
- **Spin:** at least 3 fingers extended while the palm moves left.
- **Snow:** a fist (no fingers extended, thumb tucked) held 0.35 s, then a wide-open palm held 0.15 s within 1 s. After that it waits 3 s before it can snow again.
- **Heart:** two hands, both index tips touching, both thumb tips touching, thumbs below the index fingers, held for 0.45 s.

## What it's built with

- **Plain HTML, CSS and JavaScript** in a single file. No framework and no bundler.
- **Canvas 2D** for all drawing. The sky, hills, houses, snowy ground and finale background are painted at load time from thousands of short brush strokes that follow a swirling flow field, in the style of *The Starry Night*. A seeded random generator makes the painting look the same every time.
- **The tree** is a painted image with a transparent background. To spin it, the game slices it into thin columns and wraps them around a cone. A second, edge-filled copy of the painting (`tree-core`) keeps the turning tree free of holes.
- **Images** (tree, star, snowflake) are embedded in the HTML as WebP data, so the single file works anywhere.
- **MediaPipe Tasks Vision** for hand tracking, as described above.

## Make your own theme

Swap in your own tree picture, topper, snowflake, text and colors, and get a new single-file game. Every option defaults to the current theme: with no options, the script rebuilds `index.html` exactly as it is now.

```bash
# needs uv (https://docs.astral.sh/uv/); it installs Pillow, NumPy and SciPy for the script
uv run tools/build_theme.py \
  --tree my-tree.png \
  --star my-star.png \
  --title-en "Our Family Tree" --greeting "Happy Holidays" \
  --sky "#2a0d3a,#3b1450,#4f1c6b,#6a2a8a,#8a42a8,#a970c4,#cba3df,#efdcf7" \
  --out dist/our-tree.html
```

Without uv: `pip install pillow numpy scipy`, then run `python tools/build_theme.py ...` the same way.

| Option | What it changes | Default |
|---|---|---|
| `--tree` | The tree picture: upright, tip at the top, transparent background works best | `themes/default/tree.webp` |
| `--remove-bg` | Cut out a plain, solid background from the tree photo | off |
| `--bg-tolerance` | How close to the corner color counts as background (with `--remove-bg`) | `40` |
| `--star` | The topper you drag onto the tree | `themes/default/star.webp` |
| `--snowflake` | The falling snowflake | `themes/default/snowflake.webp` |
| `--tree-cx` | Center line of the tree picture, in pixels | detected from the tip (`399` for the default tree) |
| `--tree-cut` | Row where the foliage ends and the trunk starts | detected (`1254` for the default tree) |
| `--title-zh` | Chinese title | `手势圣诞树` |
| `--title-en` | English title | `Hand-Gesture Christmas Tree` |
| `--greeting` | Big line on the finale | `Merry Christmas` |
| `--subline-zh` | Chinese line under the greeting | `圣诞快乐` |
| `--subline-en` | English line under the greeting | `Happy Holidays` |
| `--sky` | 8 sky brush colors, dark to light | `#0e2566,#173a8c,#2150ad,#3466c4,#4e82d6,#7aa3e2,#a9c5ee,#dbe7f7` |
| `--sky-base` | Sky fill under the strokes | `#173a8c` |
| `--moon` | Moon color | `#f2c94c` |
| `--night` | Page background | `#0d1d4a` |
| `--accent` | Buttons and highlights | `#f4c542` |
| `--finale-palette` | 8 brush colors for the finale | `#ff5fb2,#ff8cc8,#ffc2e2,#e8358f,#ff3d9e,#ffe1f1,#ff74bd,#d42a83` |
| `--finale-gradient` | 3 background colors, center to edge | `#ffb8de,#ff5fb2,#c81f78` |
| `--heart-gradient` | 3 colors inside the heart, highlight to edge | `#ffc4e4,#ff5fb2,#d6237f` |
| `--turns` | Circles needed to grow the tree (1–12) | `4` |
| `--out` | Output file | `index.html` |

Run `uv run tools/build_theme.py --help` for the same list.

**Picture tips:** any upright shape with a pointed top works, not only trees. The script trims empty borders, scales the picture down to keep the file around half a megabyte, works out the tree's outline and trunk line, and creates the edge-filled copy used for spinning.

### Let Claude Code do it

This repository includes a Claude Code skill, `.claude/skills/retheme-tree`. Open the folder in [Claude Code](https://claude.com/claude-code) and say something like *"make my own version of the tree with this photo"* or *"re-theme the tree in purple and silver"*. Claude asks for each option (showing the defaults), turns style words into colors, builds the file and checks a screenshot.

To use the skill from any folder, copy `.claude/skills/retheme-tree` into `~/.claude/skills/`.

## Project layout

```
index.html                       the game, original theme (built from the template)
src/template.html                the game with {{placeholders}} for the theme
tools/build_theme.py             builds a themed index.html; all options default to the original
themes/default/                  original tree, tree-core, star and snowflake images
.claude/skills/retheme-tree/     Claude Code skill that walks a user through re-theming
```

To change the game itself, edit `src/template.html` and run `uv run tools/build_theme.py` to rebuild `index.html`.

## Browser support

Works in current Chrome, Edge and Firefox on desktop, and in Safari when served over `https`. Camera access always needs `https` or a file opened locally (Chrome, Edge, Firefox). Mouse and touch mode work everywhere.
