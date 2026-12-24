---
name: cover-craft
description: 封面导演。根据选题、标题或稿件制作小红书、抖音、公众号和 B 站封面。支持看九宫格点选风格、AI 自动选风格、用本人照片出图、只写生图提示词，以及检查和精修已有封面。
---

# 封面导演

默认交付一张成图。所有资源路径相对于本 Skill 目录，如有本地 `config.md` 就读取偏好，本次要求优先。只看样图、只写提示词或只诊断时，做到用户要求的这一步就停。

## 取得选题和风格

- 从上下文、标题或稿件提取本期内容。缺选题才问“这期讲什么？发一句话或整篇稿子都行。”有平台要求按[平台画幅](references/platform-safezones.md)安排，其余默认 3:4。
- **看图点选**。用户只想浏览时展示[九宫格](showcase/template-gallery.png)，点号后沿用已给的选题。用户要自己挑时只问风格编号。已指定编号、名称或明确的画面特征，直接采用。
- **自动选择**。用户交给 AI 时，按下表选最能说明选题的一种，直接制作。只给选题要求出图时，沿用本地选风格偏好，未配置则自动选择。只在用户明确要求多张或对比时增加数量。
- 首次无可用人像时，顺带建议“想让封面里的人像你，可以发一张清晰正脸照，也可以直接做。”不要为此单独停下来等回复。

| 风格与制作方法 | 适合的内容 | 样图 |
|---|---|---|
| [01 深色大字风](references/styles/01-bold-type.md) | 纠错、观点、避坑 | [原图](showcase/01_bold_type.png) |
| [02 产品展示风](references/styles/02-product-shot.md) | 产品、工具、开箱 | [原图](showcase/02_product_shot.png) |
| [03 海报拼贴风](references/styles/03-paper-collage.md) | 选题、灵感、资料整理 | [原图](showcase/03_paper_collage.png) |
| [04 微缩场景风](references/styles/04-miniature-scene.md) | 拍摄、搭建、复杂制作过程 | [原图](showcase/04_miniature_scene.png) |
| [05 实体巨字风](references/styles/05-giant-letters.md) | 动手教程、工具开发、从零做成品 | [原图](showcase/05_giant_letters.png) |
| [06 电影剧照风](references/styles/06-film-still.md) | 悬念、故事、风险提醒 | [原图](showcase/06_film_still.png) |
| [07 超现实创意风](references/styles/07-surreal.md) | 突破限制、跨界、新奇能力 | [原图](showcase/07_surreal.png) |
| [08 杂志人像风](references/styles/08-editorial.md) | 人物、经验、生活方式 | [原图](showcase/08_editorial.png) |
| [09 真人漫画风](references/styles/09-photo-comic.md) | 技能反差、创作演示、轻松教程 | [原图](showcase/09_photo_comic.png) |

## 选定后直接制作

1. 只读所选风格的制作方法。结合[封面大字](references/hook-copywriting.md)和[人物与材质](references/anti-ai-plastic.md)，自行确定一组文字、动作、服装、场景、道具、配色和排版。按当期内容改写示例，用户指定的字逐字保留。无需用户挑文案、确认构图或看画面方案。
2. 人像按本次授权的照片、本地 `config.md` 中已授权且可读的肖像、虚构成年人物的顺序选用。明确不要用本人照时跳过照片。没有照片也能生成写实人像，说明人物为虚构。若明确要求必须是本人却缺图，才请对方补一张。只有明确要求记住时才按[本地偏好](config.example.md)保存。
3. 样图仅供看风格，不能作为人物素材或生图附件。上传本人照时将它放在第一张，仅用于保持身份。其余授权的产品图、作品或截图逐张说明用途，按实际附件顺序编号。无附件就去掉图号。对外部封面不提供版式复刻，保留选题并从内置风格设计。
4. 将画幅、身份来源、视觉重点、各行原文和位置写进一段可执行提示词。只给提示词时交付这段文字和必要的附件顺序。出图时优先用已授权、能接收所需附件的原生图像工具，核对图片确实传入。指定工具不可用时说明限制，不擅自换服务。仅在明确允许接口、费用和素材外发时使用[接口脚本](scripts/render_cover.py)，先运行 `python3 scripts/render_cover.py --check`，再以 `--provider` 指定已授权服务，传入 `--prompt-file`、`--aspect`、`--out`，按需重复 `--image`。无可用工具则提供提示词并说明未出图。
5. 实看原图与缩图，按[质检清单](references/qa-checklist.md)检查、修正。展示最终图片和文件位置，简述所用风格及未解决的问题。按需提供提示词或[信息流预览](README.md#信息流预览)。修改时保留用户已认可的部分。未经授权不发布。

如用户已在本机建立自己的原创风格，按需读取[自定义目录](custom-styles/README.md)。
