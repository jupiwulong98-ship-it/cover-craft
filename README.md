# 封面导演

**给一句选题，做一张封面。** 你可以看图选风格，也可以把选择交给 AI。标题、场景、动作和排版由 AI 设计。

作者 **橘皮Juuip** · [九张高清样图](showcase/README.md) · [个人与自媒体创作许可](LICENSE)

![封面导演的九种风格，按从左到右、从上到下的顺序编号 01 至 09](showcase/template-gallery.png)

## 第一次用

在 GitHub 仓库首页点击 **Code → Download ZIP** 并解压，把含有 `SKILL.md` 的文件夹从 `cover-craft-main` 改名为 `cover-craft`。根据你使用的工具，把整个文件夹放到项目中对应的位置，重新打开项目或新会话。

| 工具 | 放在哪里 | 可以直接这样说 |
|---|---|---|
| Codex | `.agents/skills/cover-craft/` | 用 $cover-craft 做一张封面，讲如何一个人拍电影，风格你定。 |
| Claude Code | `.claude/skills/cover-craft/` | /cover-craft 用 05 做一期手搓 APP 的教程。 |
| Antigravity | `.agent/skills/cover-craft/` | 用封面导演给这篇稿子做封面，先让我看九宫格。 |

没有自动识别时，让助手读取 [SKILL.md](SKILL.md) 并按其中的流程操作。直接用生图软件的读者也可以打开[风格目录](showcase/README.md)，复制对应示例，换成自己的主题和文字。

## 三种说法

- **自己选**　“先让我看九种风格。” 看完回复“用 03，这期讲新手怎么找选题。”
- **让 AI 选**　“这是我的口播稿，做一张抖音主页封面。” 附上稿子即可。
- **只拿提示词**　“用 06 表现声音被冒用的风险，只给生图提示词。”

想让画面里的人像你，建议附一张光线均匀、五官清楚的正脸照。不传也能用，默认设计虚构人物。样图中的作者肖像仅供展示。想长期沿用自己的照片，可按[配置示例](config.example.md)在本地保存。

选好风格就直接做，默认出一张。可以指定封面上的原文，也可以拿到图后继续说“只把第二行改成拍大片”。默认竖版 3:4，横版请说明平台或画幅。

## 需要什么工具

Skill 提供设计方法和提示词。实际出图需要当前助手能调用图像生成工具。使用本人照还需要工具支持图片输入。没有生图能力时会拿到可直接使用的提示词。模型可用性、价格和图片处理方式由所用服务决定。

可选的 [Python 接口脚本](scripts/render_cover.py) 支持 Gemini、OpenAI、火山方舟和兼容接口。用 Python 3.10 或更新版本运行 `python3 scripts/render_cover.py --check` 可检查本地环境变量配置，不发起生图。请勿把密钥、私人照片或个人配置提交到仓库。

## 信息流预览

[小红书双列](showcase/preview/feed_preview_xhs.png) · [抖音主页](showcase/preview_douyin/feed_preview_douyin.png)

在 Skill 目录运行下列命令，打开生成的 `feed_preview.html` 切换平台和安全线。预览中的账号、数据和界面均为模拟，发布前请在客户端核对裁切。

```bash
python3 scripts/preview_feed.py --platform xhs --cover showcase/04_miniature_scene.png --title "一个人怎么拍出追车戏" --safezone --out-dir covers_output/xhs
python3 scripts/preview_feed.py --platform douyin --cover showcase/05_giant_letters.png --title "从想法到第一个 APP" --out-dir covers_output/douyin
```

## 分享和授权

欢迎直接分享本仓库链接。个人与自媒体创作可免费使用，禁止转售、打包进付费课程或盗用样图肖像，详见[许可](LICENSE)。如需从本地打包，运行 `python3 scripts/package_release.py --out tmp/cover-craft.zip`，仅收录公开清单内的文件。
