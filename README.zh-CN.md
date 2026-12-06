# 手势圣诞树 · Hand-Gesture Christmas Tree

[English](README.md) | 中文

对着摄像头，空手让一棵梵高风格的金色圣诞树长出来、挂上彩灯、转起来。在空中画圈让树长出来，再画圈绕上彩灯，捏住星星放到树顶，让天空下雪，最后两只手比个心，迎来结尾动画。

整个游戏只有一个 HTML 文件：不用服务器，不用安装，也不用编译。摄像头画面不会离开你的电脑。

## 怎么玩

1. 用 **Chrome** 或 Edge 打开 `index.html`。Safari 不允许直接从本地打开的文件使用摄像头，想用 Safari 的话，请把它放到 `https` 网址上（比如 GitHub Pages）。
2. 点 **开启摄像头** 并允许访问摄像头；没有摄像头也可以点 **先用鼠标试试**。
3. 离摄像头大约半臂远，光线充足效果更好。

| 步骤 | 手势 | 效果 |
|---|---|---|
| 1 | 在树的上方空中画圈，画满 4 圈 | 树沿着发光的螺旋线一笔笔画出来 |
| 2 | 把手移到树的底部，再画 3 圈 | 一串彩灯绕着树往上缠 |
| 3 | 拇指和食指捏住星星，拖到树顶 | 星星"咔"地装上，火花四溅 |
| 4 | 张开手掌，向左一扫 | 树转起来，还会带着惯性继续转 |
| 5 | 握拳停一下，再张开手 | 从你手的位置开始下雪 |
| 6 | 两只手比一个心 | 爱心放大铺满屏幕：*Merry Christmas* |

**鼠标和键盘：** 拖着鼠标画圈，让树长出来、挂上彩灯；把星星拖到树顶；按住 Shift 拖，或者用右键向左拖（也可以按 ← / →）让树转起来。<kbd>空格</kbd> 下雪，<kbd>H</kbd> 播放结尾动画，<kbd>R</kbd> 重新开始。

页面可以切换中文和英文（默认跟随浏览器语言），横屏和竖屏都有对应的排版。

## 这是手语识别吗？

不是。游戏识别的是几种简单的**手势**，不是手语。里面没有手语模型，也看不懂手语表达的词句。

它用的是 **Google MediaPipe Hand Landmarker（手部关键点模型）**：在每一帧视频里找到手，每只手返回 21 个关键点（手腕、指关节和指尖）。游戏再用自己写的简单几何规则，根据这些点判断你在做哪个手势。

| | |
|---|---|
| 模型 | MediaPipe Hand Landmarker，`hand_landmarker.task`（float16），从 Google 的模型存储加载 |
| 库 | `@mediapipe/tasks-vision` 0.10.14（WebAssembly），从 jsDelivr CDN 加载 |
| 设置 | 视频模式，最多 2 只手，检测和跟踪置信度 0.5，优先用 GPU，不行就自动改用 CPU |
| 在哪运行 | 在你的浏览器里、你自己的设备上。画面不会上传到任何地方 |

第一次开启摄像头时，要下载模型和库（几 MB），所以需要联网。鼠标模式可以离线玩。

### 每个手势是怎么判断的

所有距离都会除以手的大小（手腕到中指根部关节的距离），所以离摄像头远一点、近一点都能识别。

- **手指伸直：** 指尖到手腕的距离，比这根手指中间关节到手腕的距离大（超过 1.12 倍）。
- **画圈：** 跟踪你最近 1.4 秒的食指指尖轨迹（食指弯着的话改用手掌），算出轨迹的中心，再累计你绕着它转了多少角度。只有在树上方的发光区域里画圈才算数。
- **捏合：** 拇指尖和食指尖的距离小于 0.32 个手长就算捏住；要张开到 0.5 以上才算松开，这样星星不会一闪一闪地掉下来。
- **转动：** 至少伸直 3 根手指，同时手掌向左移动。
- **下雪：** 先握拳（没有手指伸直，拇指收起来）保持 0.35 秒，然后在 1 秒内张开手掌并保持 0.15 秒。下完一次要等 3 秒才能再下。
- **比心：** 两只手的食指尖碰在一起，拇指尖也碰在一起，拇指在食指下方，保持 0.45 秒。

## 用了哪些技术

- **纯 HTML、CSS 和 JavaScript**，全部在一个文件里。没有用框架，也没有打包工具。
- **Canvas 2D** 负责所有画面。天空、山丘、房子、雪地和结尾背景都是页面加载时现画的：几千道短笔触顺着旋涡状的流场排列，模仿《星月夜》的风格。用了固定种子的随机数，所以每次画出来都一样。
- **圣诞树**是一张透明背景的画。转动时，游戏把它切成很多细竖条，包到一个圆锥上。另外还有一张边缘填满的副本（`tree-core`），保证树转起来时中间不会露出空洞。
- **图片**（树、星星、雪花）以 WebP 数据的形式直接嵌在 HTML 里，所以单个文件放到哪都能用。
- **MediaPipe Tasks Vision** 负责手部追踪，上面已经介绍过。

## 换成你自己的主题

换上你自己的树、树顶装饰、雪花、文字和配色，就能生成一个新的单文件游戏。所有选项的默认值都是现在这套主题：什么选项都不加的话，脚本重新生成的 `index.html` 和现在的一模一样。

```bash
# 需要先装 uv（https://docs.astral.sh/uv/），它会自动为脚本装好 Pillow、NumPy 和 SciPy
uv run tools/build_theme.py \
  --tree my-tree.png \
  --star my-star.png \
  --title-zh "我们家的树" --greeting "Happy Holidays" \
  --sky "#2a0d3a,#3b1450,#4f1c6b,#6a2a8a,#8a42a8,#a970c4,#cba3df,#efdcf7" \
  --out dist/our-tree.html
```

不用 uv 的话：先 `pip install pillow numpy scipy`，再用同样的参数运行 `python tools/build_theme.py ...`。

| 选项 | 改什么 | 默认值 |
|---|---|---|
| `--tree` | 树的图片：竖直、尖朝上，透明背景效果最好 | `themes/default/tree.webp` |
| `--remove-bg` | 把树照片里纯色的背景抠掉 | 关 |
| `--bg-tolerance` | 和四角颜色多接近就算背景（配合 `--remove-bg` 使用） | `40` |
| `--star` | 拖到树顶的装饰 | `themes/default/star.webp` |
| `--snowflake` | 飘落的雪花 | `themes/default/snowflake.webp` |
| `--tree-cx` | 树图片的中心线位置（像素） | 根据树尖自动识别（默认树是 `399`） |
| `--tree-cut` | 树叶结束、树干开始的那一行 | 自动识别（默认树是 `1254`） |
| `--title-zh` | 中文标题 | `手势圣诞树` |
| `--title-en` | 英文标题 | `Hand-Gesture Christmas Tree` |
| `--greeting` | 结尾动画的大字 | `Merry Christmas` |
| `--subline-zh` | 大字下面的中文小字 | `圣诞快乐` |
| `--subline-en` | 大字下面的英文小字 | `Happy Holidays` |
| `--sky` | 天空的 8 种笔触颜色，从深到浅 | `#0e2566,#173a8c,#2150ad,#3466c4,#4e82d6,#7aa3e2,#a9c5ee,#dbe7f7` |
| `--sky-base` | 笔触下面的天空底色 | `#173a8c` |
| `--moon` | 月亮颜色 | `#f2c94c` |
| `--night` | 页面背景色 | `#0d1d4a` |
| `--accent` | 按钮和高亮色 | `#f4c542` |
| `--finale-palette` | 结尾动画的 8 种笔触颜色 | `#ff5fb2,#ff8cc8,#ffc2e2,#e8358f,#ff3d9e,#ffe1f1,#ff74bd,#d42a83` |
| `--finale-gradient` | 结尾背景的 3 种颜色，从中心到边缘 | `#ffb8de,#ff5fb2,#c81f78` |
| `--heart-gradient` | 爱心里面的 3 种颜色，从高光到边缘 | `#ffc4e4,#ff5fb2,#d6237f` |
| `--turns` | 要画几圈树才长出来（1–12） | `4` |
| `--out` | 输出文件 | `index.html` |

运行 `uv run tools/build_theme.py --help` 也能看到这份列表。

**图片小贴士：** 只要是竖直、顶部尖的形状都可以，不一定非得是树。脚本会裁掉空白边，把图片缩小，让整个文件保持在半 MB 左右，自动算出树的轮廓和树干位置，并生成转动时用的边缘填充副本。

### 让 Claude Code 帮你做

这个仓库自带一个 Claude Code skill：`.claude/skills/retheme-tree`。用 [Claude Code](https://claude.com/claude-code) 打开这个文件夹，说一句"用这张照片做一个我自己的圣诞树"或者"把圣诞树换成紫色和银色"就行。Claude 会逐项问你想改什么（并告诉你默认值），把风格描述换成具体颜色，生成文件，再截图检查效果。

想在任何文件夹都能用这个 skill，就把 `.claude/skills/retheme-tree` 复制到 `~/.claude/skills/`。

## 项目结构

```
index.html                       游戏本体，原版主题（由模板生成）
src/template.html                带 {{占位符}} 的游戏模板
tools/build_theme.py             生成换了主题的 index.html；所有选项默认都是原版
themes/default/                  原版的树、tree-core、星星和雪花图片
.claude/skills/retheme-tree/     一步步带用户换主题的 Claude Code skill
```

想改游戏本身的话，编辑 `src/template.html`，再运行 `uv run tools/build_theme.py` 重新生成 `index.html`。

## 浏览器支持

电脑上较新版本的 Chrome、Edge、Firefox 都可以用；Safari 需要通过 `https` 打开。使用摄像头一定要用 `https` 网址，或者直接打开本地文件（仅限 Chrome、Edge、Firefox）。鼠标和触屏模式在所有浏览器里都能用。
