# CoverCraft V2 · 看图选封面

把选题和编号一起发给助手，例如“用 04 做一期 AI 剪辑教程，先给两套大字”。也可以只发选题，看完图再点号。

![十款模板总览](showcase/template-gallery.png)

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

01–05 侧重真人动作，06–08 适合系列主页，09–10 适合不露脸教程。样图展示构图，07 的效率说法和 10 的对比数字仅供演示，不代表实测收益。请换成自己能核实的内容。样图中的人物仅供选型。

## 四种上手方式

1. **Antigravity**　将解压后的 cover-craft 文件夹放到项目的 `.agent/skills/`，重新打开项目，输入“用 cover-craft 给这篇稿子做封面”。有原生生图能力时可直接生成。
2. **Codex**　把整个文件夹放入项目 `.agents/skills/`，重新打开会话，输入“用 $cover-craft 做 01 和 04 对比”。当前会话能使用图像工具时再上传授权照片。
3. **Claude Code**　放进项目 `.claude/skills/`，输入 `/cover-craft` 和选题。可使用已连接的图像工具或已授权的 [接口脚本](scripts/render_cover.py)。
4. **即梦 / 豆包**　无需安装。点上表母版，复制“完整高质量范例提示词”，替换引号中的大字和场景，按提示上传自己的图，选择 3:4。也可让助手“只给提示词”。没有图2时删掉对应描述。

如果客户端没有自动发现 Skill，直接打开文件夹，让助手按 [SKILL.md](SKILL.md) 执行。首次约 20 秒选择真人照、原创 IP 或不露脸，按需保存[本地偏好](config.example.md)。工具可用性和费用取决于所选服务。

## 爆款版式复刻

发参考图并说“拆解大字行数和人物占比，换成我自己的选题和照片”。助手只提炼布局、光影和阅读顺序，替换原作者的肖像、文案和素材。想长期复用，再说“存为我的模板”，编号从 11 开始。详见[拆解方法](references/reverse-engineer.md)。

## 手机信息流模拟

在解压后的 cover-craft 目录使用 Python 3.10 或更新版本运行以下命令。打开输出的 feed_preview.html 切换平台与安全线。本机有兼容浏览器时另存 PNG。最多重复四次 --cover，可把两版放在同一页面比较。模拟图仅供检查，上传前仍需核对客户端裁切。

```bash
python3 scripts/preview_feed.py --platform xhs --cover showcase/04_torn_collage.png --safezone --out-dir covers_output/xhs
python3 scripts/preview_feed.py --platform douyin --cover showcase/06_giant_3d_word.png --out-dir covers_output/douyin
```

[小红书双列示例](showcase/preview/feed_preview_xhs.png) · [抖音主页示例](showcase/preview_douyin/feed_preview_douyin.png)

## 公开包检查

运行 `python3 scripts/package_release.py --check-only` 审计公开清单、敏感词和本地链接。运行 `python3 scripts/package_release.py --out tmp/cover-craft-public.zip` 输出带 cover-craft 顶层目录的压缩包。脚本只收公开文件。图片内容和使用权仍需人工核对，切勿直接压缩工作目录。使用范围见[许可](LICENSE)。
