---
name: cover-craft
description: 为小红书、抖音、公众号、B站制作封面。看图选模板，拟两套大字，拆解参考图并原创换题，支持默认人像或 IP、生成与精修、旧图诊断、信息流预览和纯提示词交付。
---

# CoverCraft V2

所有相对路径以本 Skill 所在目录为准。本次指定覆盖本地默认。只读选中的母版，跳过已确认的问题。

## 首次约 20 秒配置

有 config.md 就核对所选图片仍可读。否则只问一次“以后默认用真人照、原创 IP，还是不露脸？出图自动选工具，还是只拿提示词？”允许跳过。用户同意保存后，按[配置样例](config.example.md)写 config.md，真人与 IP 分别保存至 assets/default-person.png、assets/default-ip.png。只转码副本，不覆盖未授权的原图。09、10 不加载人像。公开样图里的脸永远不能当作用户默认脸。

## 第 1 步　看图选风格，同时独立给 A/B 大字

先展示下图，必要时把本地文件作为图片发给用户。按[文案方法](references/hook-copywriting.md)提供 A 痛点、B 成品两组逐行大字，与编号自由组合。只问“选哪个编号和哪套大字？也可以发参考图。”可选两个编号对比。图片打不开就给下表的单图链接。

![看图点号](showcase/template-gallery.png)

| 编号与母版 | 类型 | 画面 | 样图 |
|---|---|---|---|
| [01 巨物近景破框风](references/styles/01-close-up-prop.md) | 强互动真人 | 把手机递到观众手边，先看成品，再看是谁做的。 | [看大图](showcase/01_close_up_prop.png) |
| [02 实景画面指点风](references/styles/02-screen-pointer.md) | 强互动真人 | 用指尖落点告诉观众，具体要看哪一帧。 | [看大图](showcase/02_screen_pointer.png) |
| [03 案例阵列震撼风](references/styles/03-grid-wall.md) | 强互动真人 | 成排案例向远处收拢，让人看见素材规模。 | [看大图](showcase/03_grid_wall.png) |
| [04 撕纸拼贴杂志风](references/styles/04-torn-collage.md) | 强互动真人 | 双手举起两版稿子，纸面的破口把前后差异连起来。 | [看大图](showcase/04_torn_collage.png) |
| [05 微缩工坊大片风](references/styles/05-miniature-workshop.md) | 强互动真人 | 把抽象的剪辑动作变成指尖可以移动的一格胶片。 | [看大图](showcase/05_miniature_workshop.png) |
| [06 实体巨字工坊风](references/styles/06-giant-3d-word.md) | 固定系列 | 真人在木桌上装配一座巨型单词，观众能看出重量。 | [看大图](showcase/06_giant_3d_word.png) |
| [07 顶部双行网格风](references/styles/07-top-banner-grid.md) | 固定系列 | 每期固定标题基线，桌上的作品随主题变化。 | [看大图](showcase/07_top_banner_grid.png) |
| [08 IP 闯入实景风](references/styles/08-ip-in-reality.md) | 固定系列 | 让一个手掌大的原创角色在真实键盘上处理废稿。 | [看大图](showcase/08_ip_in_reality.png) |
| [09 极客黑底攻略风](references/styles/09-geek-dark-guide.md) | 不露脸攻略 | 白、绿、橘三行依次说清工具、起点和教程深度。 | [看大图](showcase/09_geek_dark_guide.png) |
| [10 实证红圈批注风](references/styles/10-proof-annotation.md) | 不露脸攻略 | 一支红笔把视线从问题引到真正变化的那个数。 | [看大图](showcase/10_proof_annotation.png) |

按数字扫描 [custom-styles](custom-styles/README.md)，从 11 起补列用户模板。用户直接发参考图时走[爆款版式拆解](references/reverse-engineer.md)，无需重复选内置编号。旧稿诊断先看实际缩图。

## 第 2 步　确认画面

读取选中母版、[材质与互动](references/anti-ai-plastic.md)和[安全区](references/platform-safezones.md)。把选定文字逐行放进引号，明确画幅、空间、动作和禁止改动项。图1、图2按母版指定用途绑定，未提供的可选素材删去对应指令并重编号。缺关键实证时先索取脱敏素材，不能虚构数据。范例里的数字和品牌承诺不自动沿用。

## 第 3 步　按可用能力出图

1. 优先选当前环境可用且支持所需参考图的原生工具，例如 Antigravity、Codex image_gen 或已连接的 Claude Code 图像工具。确认输入图已实际附上。遵守用户指定的工具与授权范围。
2. 允许使用接口时运行 `python3 scripts/render_cover.py --check`。确认服务、费用及素材外发权限后，执行 `python3 scripts/render_cover.py --prompt-file prompt.txt --aspect 3:4 --image assets/default-person.png --out covers_output/draft.png`。按图序重复 --image，无图时省略。检查返回文件尺寸和比例。
3. 工具不可用、无授权或指定纯提示词时，交付一段可直接粘贴的完整提示词、上传顺序、画幅与逐字标题。不要声称已出图。用户回传图片后继续质检。

## 第 4 步　实看、精修、交付

按[六项质检](references/qa-checklist.md)看原图与缩略图。有问题用初稿和原始参考图定向精修，最多两轮。运行 `python3 scripts/preview_feed.py --platform xhs --cover covers_output/draft.png --safezone --out-dir covers_output/check`，通过重复 --cover 对照最多四张。检查截图或打开 HTML；这是手机界面模拟。返回图片、最终大字、提示词、预览路径、六项结果与精修次数，明确未验证项。未经授权不发布。
