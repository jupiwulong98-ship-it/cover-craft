#!/usr/bin/env python3
"""CoverCraft zero-dependency mobile feed simulator & safe-zone inspector.

Uses ONLY Python 3 standard library.
Generates a single self-contained offline HTML simulator (`feed_preview.html`)
allowing instant live preview of 1-4 cover candidates inside realistic Chinese
content platform feeds:
  - xhs      : Xiaohongshu 2-column discovery feed (3:4 cards mixed with peers)
  - douyin   : Douyin 3-column profile 3:4 grid + 9:16 For-You UI obstruction overlay
  - wechat   : WeChat Official Account 2.35:1 headline + 1:1 friend-share crop check
  - bilibili : Bilibili 16:9 home recommendation cards with duration badge check

Features an interactive Safe-Zone Overlay toggle in the HTML viewer.
If Google Chrome / Chromium / Edge is installed locally, automatically renders
a crisp high-DPI PNG screenshot (`feed_preview_<platform>.png`) for instant visual QA.
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import mimetypes
import os
import shutil
import subprocess
from pathlib import Path

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "google-chrome",
    "chromium",
    "chromium-browser",
    "msedge",
]


def to_data_uri(path: Path) -> str:
    mime, _ = mimetypes.guess_type(str(path))
    mime = mime or "image/png"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def find_browser() -> str | None:
    for cand in CHROME_CANDIDATES:
        if os.path.isabs(cand):
            if os.path.isfile(cand) and os.access(cand, os.X_OK):
                return cand
        else:
            hit = shutil.which(cand)
            if hit:
                return hit
    return None


def build_html(
    covers: list[dict[str, str]],
    default_platform: str,
    title: str,
    author: str,
    show_safezone: bool,
) -> str:
    safe_covers_json = json.dumps(covers, ensure_ascii=False)
    safe_title = html.escape(title)
    safe_author = html.escape(author)
    safe_flag = "true" if show_safezone else "false"

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>封面导演 · 信息流预览</title>
<style>
  :root {{
    --bg: #0f1115;
    --panel: #171a21;
    --border: rgba(255,255,255,0.09);
    --text: #f3f4f6;
    --muted: #9ca3af;
    --accent: #ff4d1c;
    --safe: rgba(255, 77, 28, 0.9);
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
    background: radial-gradient(circle at top, #1b202b 0%, var(--bg) 55%);
    color: var(--text);
    min-height: 100vh;
    padding: 24px 20px 44px;
  }}
  .header {{
    max-width: 1120px;
    margin: 0 auto 22px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    padding: 16px 20px;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 16px;
  }}
  .brand {{
    display: flex;
    flex-direction: column;
    gap: 4px;
  }}
  .brand h1 {{
    font-size: 18px;
    font-weight: 700;
    letter-spacing: -0.02em;
  }}
  .brand p {{
    font-size: 12px;
    color: var(--muted);
  }}
  .controls {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
  }}
  .tab {{
    border: 1px solid var(--border);
    background: rgba(255,255,255,0.04);
    color: #d1d5db;
    padding: 8px 14px;
    border-radius: 999px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: all .15s ease;
  }}
  .tab:hover {{ background: rgba(255,255,255,0.1); }}
  .tab.active {{
    background: var(--accent);
    color: #fff;
    border-color: var(--accent);
  }}
  .toggle {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 8px 12px;
    border-radius: 999px;
    border: 1px solid rgba(255,77,28,0.4);
    background: rgba(255,77,28,0.1);
    color: #ffd3c7;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    user-select: none;
  }}
  .stage {{
    max-width: 1120px;
    margin: 0 auto;
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 28px;
    align-items: flex-start;
  }}

  /* Realistic Phone Shell */
  .phone {{
    width: 390px;
    border-radius: 40px;
    padding: 12px;
    background: #090a0d;
    border: 2px solid #2b303c;
    box-shadow: 0 28px 65px rgba(0,0,0,0.55);
  }}
  .screen {{
    border-radius: 30px;
    overflow: hidden;
    background: #f5f6f8;
    color: #111;
    height: 800px;
    overflow-y: auto;
    scrollbar-width: none;
    position: relative;
  }}
  .screen.dark {{
    background: #121318;
    color: #f5f5f7;
  }}
  .statusbar {{
    height: 36px;
    padding: 0 22px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 12px;
    font-weight: 700;
  }}
  .appbar {{
    height: 40px;
    padding: 0 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 22px;
    font-size: 15px;
    font-weight: 600;
    border-bottom: 1px solid rgba(0,0,0,0.06);
  }}
  .dark .appbar {{ border-bottom-color: rgba(255,255,255,0.08); }}
  .appbar .cur {{
    position: relative;
    font-weight: 800;
  }}
  .appbar .cur::after {{
    content: "";
    position: absolute;
    left: 20%;
    right: 20%;
    bottom: -7px;
    height: 2.5px;
    border-radius: 2px;
    background: #ff2442;
  }}

  /* Safe Zone Overlays */
  .media-box {{
    position: relative;
    overflow: hidden;
    background: #1d2028;
  }}
  .media-box img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }}
  .sz {{
    position: absolute;
    inset: 0;
    pointer-events: none;
    display: none;
  }}
  body.show-safezone .sz {{ display: block; }}
  .sz-margin {{
    position: absolute;
    inset: 10%;
    border: 1.5px dashed rgba(255, 77, 28, 0.95);
    box-shadow: 0 0 0 999px rgba(255, 77, 28, 0.14);
  }}
  .sz-badge {{
    position: absolute;
    bottom: 4px;
    right: 4px;
    background: rgba(255, 77, 28, 0.92);
    color: #fff;
    font-size: 9px;
    font-weight: 700;
    padding: 2px 5px;
    border-radius: 4px;
  }}
  .sz-dy-center {{
    position: absolute;
    left: 0;
    right: 0;
    top: 18%;
    bottom: 24%;
    border-top: 1.5px dashed #facc15;
    border-bottom: 1.5px dashed #facc15;
    background: rgba(250, 204, 21, 0.08);
  }}
  .sz-wc-square {{
    position: absolute;
    top: 0;
    bottom: 0;
    left: 50%;
    transform: translateX(-50%);
    aspect-ratio: 1 / 1;
    height: 100%;
    border-left: 2px dashed #22c55e;
    border-right: 2px dashed #22c55e;
    background: rgba(34, 197, 94, 0.12);
  }}
  .sz-bili-corner {{
    position: absolute;
    right: 0;
    bottom: 0;
    width: 24%;
    height: 18%;
    border-top: 1.5px dashed #ff4d1c;
    border-left: 1.5px dashed #ff4d1c;
    background: rgba(255, 77, 28, 0.25);
  }}

  /* XHS 2-col feed */
  .xhs-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    padding: 8px;
  }}
  .xhs-card {{
    background: #fff;
    border-radius: 10px;
    overflow: hidden;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
  }}
  .xhs-card.mine {{
    box-shadow: 0 0 0 2px #ff4d1c, 0 6px 16px rgba(255,77,28,0.18);
  }}
  .xhs-media {{ aspect-ratio: 3 / 4; }}
  .xhs-meta {{ padding: 8px 8px 9px; }}
  .xhs-title {{
    font-size: 12.5px;
    line-height: 1.38;
    font-weight: 600;
    color: #1f2329;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
    margin-bottom: 6px;
  }}
  .xhs-foot {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 10.5px;
    color: #86909c;
  }}
  .mine-inline-pill {{
    display: inline-block;
    background: #ff4d1c;
    color: #fff;
    font-size: 9.5px;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 4px;
    margin-right: 4px;
    vertical-align: 1px;
  }}
  .mine-pill {{
    position: absolute;
    bottom: 6px;
    right: 6px;
    z-index: 3;
    background: rgba(255,77,28,0.92);
    color: #fff;
    font-size: 9.5px;
    font-weight: 700;
    padding: 1.5px 6px;
    border-radius: 999px;
  }}
  .peer-art {{
    width: 100%;
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
    padding: 12px 12px 26px;
    color: #fff;
    font-weight: 800;
    font-size: 15px;
    line-height: 1.3;
  }}

  /* Douyin profile + 9:16 overlay */
  .dy-head {{
    padding: 16px;
    display: flex;
    align-items: center;
    gap: 12px;
    border-bottom: 1px solid rgba(255,255,255,0.08);
  }}
  .dy-avatar {{
    width: 48px;
    height: 48px;
    border-radius: 50%;
    background: linear-gradient(135deg, #ff4d1c, #facc15);
    display: grid;
    place-items: center;
    font-weight: 800;
    color: #111;
    font-size: 16px;
  }}
  .dy-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 2px;
    padding-top: 2px;
  }}
  .dy-cell {{
    aspect-ratio: 3 / 4;
    position: relative;
  }}
  .dy-likes {{
    position: absolute;
    left: 6px;
    bottom: 6px;
    font-size: 10px;
    font-weight: 700;
    color: #fff;
    text-shadow: 0 1px 3px rgba(0,0,0,0.85);
  }}
  .dy-stage-916 {{
    position: relative;
    aspect-ratio: 9 / 16;
    width: 100%;
    background: #000;
  }}
  .dy-ui-right {{
    position: absolute;
    right: 10px;
    bottom: 115px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    align-items: center;
    color: #fff;
    font-size: 10px;
    font-weight: 600;
    text-shadow: 0 1px 4px rgba(0,0,0,0.8);
  }}
  .dy-dot {{
    width: 34px;
    height: 34px;
    border-radius: 50%;
    background: rgba(255,255,255,0.2);
    backdrop-filter: blur(4px);
    display: grid;
    place-items: center;
    font-size: 14px;
  }}
  .dy-ui-bottom {{
    position: absolute;
    left: 14px;
    right: 68px;
    bottom: 22px;
    color: #fff;
    text-shadow: 0 1px 4px rgba(0,0,0,0.9);
  }}
  .dy-ui-bottom strong {{ display: block; font-size: 14px; margin-bottom: 4px; }}
  .dy-ui-bottom span {{ font-size: 12px; opacity: 0.9; line-height: 1.35; display: block; }}

  /* WeChat Official Account */
  .wc-wrap {{ padding: 14px; display: flex; flex-direction: column; gap: 16px; }}
  .wc-card {{
    background: #fff;
    border-radius: 10px;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  }}
  .wc-banner {{ aspect-ratio: 2.35 / 1; }}
  .wc-caption {{ padding: 11px 12px; font-size: 14px; font-weight: 700; color: #111; }}
  .wc-share-box {{
    background: #fff;
    border-radius: 10px;
    padding: 12px;
    border: 1px solid #e5e7eb;
  }}
  .wc-share-label {{ font-size: 11px; color: #6b7280; margin-bottom: 8px; font-weight: 600; }}
  .wc-share-row {{ display: flex; gap: 10px; align-items: center; }}
  .wc-share-text {{ flex: 1; font-size: 13px; font-weight: 600; color: #111; line-height: 1.4; }}
  .wc-share-thumb {{ width: 64px; height: 64px; border-radius: 6px; flex-shrink: 0; }}

  /* Bilibili 16:9 */
  .bili-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    padding: 10px;
  }}
  .bili-card {{
    background: #fff;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06);
  }}
  .bili-card.mine {{ box-shadow: 0 0 0 2px #ff4d1c; }}
  .bili-media {{ aspect-ratio: 16 / 9; }}
  .bili-dur {{
    position: absolute;
    right: 5px;
    bottom: 5px;
    background: rgba(0,0,0,0.72);
    color: #fff;
    font-size: 9.5px;
    padding: 1px 5px;
    border-radius: 4px;
    font-weight: 600;
  }}
  .bili-stat {{
    position: absolute;
    left: 5px;
    bottom: 5px;
    color: #fff;
    font-size: 9.5px;
    text-shadow: 0 1px 3px rgba(0,0,0,0.9);
  }}
  .bili-meta {{ padding: 7px 8px; }}
  .bili-title {{ font-size: 11.5px; font-weight: 600; line-height: 1.35; color: #18191c; height: 31px; overflow: hidden; }}
  .bili-up {{ font-size: 10px; color: #9499a0; margin-top: 4px; }}

  /* Right Inspector Panel */
  .inspector {{
    width: 340px;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 18px;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }}
  .inspector h2 {{ font-size: 15px; font-weight: 700; }}
  .checklist {{ list-style: none; display: flex; flex-direction: column; gap: 9px; font-size: 12.5px; color: #d1d5db; }}
  .checklist li {{
    padding: 9px 11px;
    border-radius: 10px;
    background: rgba(255,255,255,0.04);
    border: 1px solid var(--border);
    line-height: 1.45;
  }}
  .checklist strong {{ color: #fff; }}
  .thumb-strip {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 10px;
  }}
  .mini-card {{
    background: rgba(255,255,255,0.04);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 8px;
    text-align: center;
  }}
  .mini-card img {{
    width: 100%;
    aspect-ratio: 3 / 4;
    object-fit: cover;
    border-radius: 6px;
    margin-bottom: 6px;
  }}
  .mini-card span {{ font-size: 11px; color: var(--muted); font-weight: 600; }}
</style>
</head>
<body>
  <div class="header">
    <div class="brand">
      <h1>封面导演 · 信息流预览</h1>
      <p>检查缩图和裁切效果。界面、账号与互动数据仅作模拟。</p>
    </div>
    <div class="controls">
      <button class="tab" data-p="xhs">小红书双列 (3:4)</button>
      <button class="tab" data-p="douyin">抖音主页+全屏</button>
      <button class="tab" data-p="wechat">公众号 (2.35:1 + 1:1)</button>
      <button class="tab" data-p="bilibili">B站推荐流 (16:9)</button>
      <label class="toggle">
        <input type="checkbox" id="szToggle" />
        安全区红线透视
      </label>
    </div>
  </div>

  <div class="stage">
    <div class="phone">
      <div class="screen" id="phoneScreen"></div>
    </div>
    <div class="inspector">
      <h2>缩图检查</h2>
      <ul class="checklist">
        <li><strong>1. 看标题</strong>　缩到双列或九宫格后，能一眼读懂吗？</li>
        <li><strong>2. 看裁切</strong>　打开安全线，检查标题和五官是否完整。</li>
        <li><strong>3. 看细节</strong>　手指、道具和光影是否自然？</li>
        <li><strong>4. 看文案</strong>　作品标题能为封面补充哪些信息？</li>
      </ul>
      <h2>本次封面</h2>
      <div class="thumb-strip" id="thumbStrip"></div>
    </div>
  </div>

<script>
const COVERS = {safe_covers_json};
const TITLE = {json.dumps(safe_title, ensure_ascii=False)};
const AUTHOR = {json.dumps(safe_author, ensure_ascii=False)};
let currentPlatform = {json.dumps(default_platform)};

const PEERS = [
  {{ title: "窗边自然光怎么拍人像", author: "小光圈", likes: "2136", bg: "linear-gradient(155deg,#245756,#1e3130)", text: "窗边人像\\n自然光拍摄" }},
  {{ title: "坚持早起30天，身体发生了什么真实变化", author: "林间日记", likes: "1.2万", bg: "linear-gradient(155deg,#d8c8b6,#8f7a68)", text: "早起 30 天\\n真实记录" }},
  {{ title: "打工人租房改造：800块把出租屋变咖啡角", author: "软装阿宁", likes: "8642", bg: "linear-gradient(155deg,#334155,#1e293b)", text: "800 元改造\\n出租屋实拍" }},
  {{ title: "2026 必装的 5 个免费效率插件合集", author: "效率研究所", likes: "5310", bg: "linear-gradient(155deg,#1f2937,#4b5563)", text: "5 个效率神器\\n亲测免费" }},
  {{ title: "新手买相机避坑指南，这 3 台闭眼选", author: "光影慢拍", likes: "3920", bg: "linear-gradient(155deg,#78350f,#b45309)", text: "第一台相机\\n千万别买错" }}
];

function renderThumbStrip() {{
  const el = document.getElementById("thumbStrip");
  el.innerHTML = COVERS.map((c, i) => `
    <div class="mini-card">
      <img src="${{c.uri}}" alt="${{c.label}}" />
      <span>${{c.label}}</span>
    </div>
  `).join("");
}}

function peerCardXhs(p) {{
  return `
    <div class="xhs-card">
      <div class="media-box xhs-media">
        <div class="peer-art" style="background:${{p.bg}}">${{p.text.replace("\\n","<br/>")}}</div>
      </div>
      <div class="xhs-meta">
        <div class="xhs-title">${{p.title}}</div>
        <div class="xhs-foot"><span>${{p.author}}</span><span>♡ ${{p.likes}}</span></div>
      </div>
    </div>
  `;
}}

function mineCardXhs(c, idx) {{
  return `
    <div class="xhs-card mine">
      <div class="media-box xhs-media">
        <img src="${{c.uri}}" alt="${{c.label}}" />
        <div class="sz"><div class="sz-margin"><span class="sz-badge">10% 安全框</span></div></div>
      </div>
      <div class="xhs-meta">
        <div class="xhs-title"><span class="mine-inline-pill">${{c.label}}</span>${{TITLE}}</div>
        <div class="xhs-foot"><span>${{AUTHOR}}</span><span>♡ 预览中</span></div>
      </div>
    </div>
  `;
}}

function renderXhs() {{
  const cards = [];
  if (COVERS[0]) cards.push(mineCardXhs(COVERS[0], 0));
  if (COVERS[1]) cards.push(mineCardXhs(COVERS[1], 1));
  else cards.push(peerCardXhs(PEERS[0]));
  cards.push(peerCardXhs(PEERS[1]));
  if (COVERS[2]) cards.push(mineCardXhs(COVERS[2], 2));
  else cards.push(peerCardXhs(PEERS[2]));
  if (COVERS[3]) cards.push(mineCardXhs(COVERS[3], 3));
  else cards.push(peerCardXhs(PEERS[3]));
  if (COVERS.length >= 3) cards.push(peerCardXhs(PEERS[0]));
  return `
    <div class="statusbar"><span>11:20</span><span>5G 100%</span></div>
    <div class="appbar"><span>关注</span><span class="cur">发现</span><span>附近</span></div>
    <div class="xhs-grid">${{cards.join("")}}</div>
  `;
}}

function renderDouyin() {{
  const main = COVERS[0];
  const cells = [
    ...COVERS.map(c => `
      <div class="media-box dy-cell">
        <span class="mine-pill">${{c.label}}</span>
        <img src="${{c.uri}}" alt="${{c.label}}" />
        <div class="dy-likes">▶ 预览</div>
        <div class="sz"><div class="sz-margin"><span class="sz-badge">3:4 主页框</span></div></div>
      </div>
    `),
    ...PEERS.slice(0, 6 - COVERS.length).map(p => `
      <div class="media-box dy-cell">
        <div class="peer-art" style="background:${{p.bg}};font-size:12px;">${{p.text.replace("\\n","<br/>")}}</div>
        <div class="dy-likes">▶ ${{p.likes}}</div>
      </div>
    `)
  ];
  return `
    <div class="statusbar"><span>11:20</span><span>5G 100%</span></div>
    <div class="dy-head">
      <div class="dy-avatar">${{AUTHOR.slice(0,1)}}</div>
      <div>
        <div style="font-size:15px;font-weight:700;">${{AUTHOR}}</div>
        <div style="font-size:11px;color:#9ca3af;margin-top:3px;">主页 3:4 瀑布流 + 下方 9:16 推荐流遮挡检查</div>
      </div>
    </div>
    <div class="dy-grid">${{cells.join("")}}</div>
    <div style="padding:12px 14px 8px;font-size:12px;color:#9ca3af;font-weight:600;">9:16 推荐流按钮与文案遮挡模拟（图1）</div>
    <div class="media-box dy-stage-916">
      <img src="${{main.uri}}" alt="${{main.label}}" />
      <div class="dy-ui-right">
        <div><div class="dy-dot">♥</div>1.4w</div>
        <div><div class="dy-dot">💬</div>682</div>
        <div><div class="dy-dot">★</div>3910</div>
      </div>
      <div class="dy-ui-bottom">
        <strong>@${{AUTHOR}}</strong>
        <span>${{TITLE}} #实战分享 #干货</span>
      </div>
      <div class="sz"><div class="sz-dy-center"><span class="sz-badge" style="background:#eab308;color:#111;">3:4 核心居中安全区</span></div></div>
    </div>
  `;
}}

function renderWechat() {{
  return `
    <div class="statusbar"><span>11:20</span><span>5G 100%</span></div>
    <div class="appbar"><span class="cur">订阅号消息</span></div>
    <div class="wc-wrap">
      ${{COVERS.map(c => `
        <div class="wc-card">
          <div class="media-box wc-banner">
            <span class="mine-pill">${{c.label}} · 2.35:1</span>
            <img src="${{c.uri}}" alt="${{c.label}}" />
            <div class="sz"><div class="sz-wc-square"><span class="sz-badge" style="background:#16a34a;">1:1 转发框</span></div></div>
          </div>
          <div class="wc-caption">${{TITLE}}</div>
        </div>
        <div class="wc-share-box">
          <div class="wc-share-label">转发给好友 / 朋友圈 1:1 居中裁切预览（${{c.label}}）</div>
          <div class="wc-share-row">
            <div class="wc-share-text">${{TITLE}}</div>
            <div class="media-box wc-share-thumb">
              <img src="${{c.uri}}" alt="${{c.label}}" />
            </div>
          </div>
        </div>
      `).join("")}}
    </div>
  `;
}}

function renderBilibili() {{
  const items = [
    ...COVERS.map(c => `
      <div class="bili-card mine">
        <div class="media-box bili-media">
          <span class="mine-pill">${{c.label}}</span>
          <img src="${{c.uri}}" alt="${{c.label}}" />
          <span class="bili-stat">▶ 2.8万</span>
          <span class="bili-dur">08:42</span>
          <div class="sz"><div class="sz-bili-corner"><span class="sz-badge">时长遮挡区</span></div></div>
        </div>
        <div class="bili-meta">
          <div class="bili-title">${{TITLE}}</div>
          <div class="bili-up">UP ${{AUTHOR}}</div>
        </div>
      </div>
    `),
    ...PEERS.map(p => `
      <div class="bili-card">
        <div class="media-box bili-media">
          <div class="peer-art" style="background:${{p.bg}};font-size:12px;">${{p.text.replace("\\n","<br/>")}}</div>
          <span class="bili-stat">▶ ${{p.likes}}</span>
          <span class="bili-dur">11:15</span>
        </div>
        <div class="bili-meta">
          <div class="bili-title">${{p.title}}</div>
          <div class="bili-up">UP ${{p.author}}</div>
        </div>
      </div>
    `)
  ];
  return `
    <div class="statusbar"><span>11:20</span><span>5G 100%</span></div>
    <div class="appbar"><span>直播</span><span class="cur">推荐</span><span>热门</span></div>
    <div class="bili-grid">${{items.join("")}}</div>
  `;
}}

function render() {{
  const screen = document.getElementById("phoneScreen");
  screen.classList.toggle("dark", currentPlatform === "douyin");
  if (currentPlatform === "xhs") screen.innerHTML = renderXhs();
  else if (currentPlatform === "douyin") screen.innerHTML = renderDouyin();
  else if (currentPlatform === "wechat") screen.innerHTML = renderWechat();
  else screen.innerHTML = renderBilibili();

  document.querySelectorAll(".tab").forEach(btn => {{
    btn.classList.toggle("active", btn.dataset.p === currentPlatform);
  }});
}}

document.querySelectorAll(".tab").forEach(btn => {{
  btn.addEventListener("click", () => {{
    currentPlatform = btn.dataset.p;
    render();
  }});
}});

const szToggle = document.getElementById("szToggle");
szToggle.checked = {safe_flag};
document.body.classList.toggle("show-safezone", szToggle.checked);
szToggle.addEventListener("change", () => {{
  document.body.classList.toggle("show-safezone", szToggle.checked);
}});

renderThumbStrip();
render();
</script>
</body>
</html>
"""


def try_screenshot(html_path: Path, png_path: Path) -> tuple[bool, str]:
    browser = find_browser()
    if not browser:
        return False, "No local Chrome/Chromium/Edge binary found; HTML preview is ready to open directly."
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--disable-background-networking",
        "--disable-sync",
        "--no-first-run",
        "--hide-scrollbars",
        "--window-size=1180,1080",
        f"--screenshot={png_path}",
        html_path.as_uri(),
    ]
    try:
        import tempfile
        with tempfile.TemporaryDirectory(dir=html_path.parent, ignore_cleanup_errors=True) as profile:
            cmd.insert(1, f"--user-data-dir={profile}")
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=False)
        if proc.returncode == 0 and png_path.is_file() and png_path.stat().st_size > 0:
            return True, str(png_path)
        return False, (proc.stderr or proc.stdout or f"exit={proc.returncode}")[:300]
    except Exception as exc:  # noqa: BLE001
        return False, str(exc)


def main() -> int:
    parser = argparse.ArgumentParser(description="CoverCraft mobile feed preview generator")
    parser.add_argument("--platform", choices=["xhs", "douyin", "wechat", "bilibili"], default="xhs")
    parser.add_argument("--cover", action="append", required=True, help="Cover image path (1-4 images)")
    parser.add_argument("--label", action="append", default=[], help="Optional label per cover (e.g. 版本A)")
    parser.add_argument("--title", default="作品标题预览", help="Simulated post title")
    parser.add_argument("--author", default="创作者预览", help="Simulated account name")
    parser.add_argument("--safezone", action="store_true", help="Enable safe-zone redline overlay by default")
    parser.add_argument("--no-screenshot", action="store_true", help="Skip headless browser PNG screenshot")
    parser.add_argument("--out-dir", required=True, help="Directory to save preview HTML (and optional PNG)")
    args = parser.parse_args()

    covers: list[dict[str, str]] = []
    for idx, raw in enumerate(args.cover[:4]):
        p = Path(raw).expanduser().resolve()
        if not p.is_file():
            print(json.dumps({"ok": False, "error": f"Cover image not found: {p}"}, ensure_ascii=False))
            return 2
        default_lbl = "封面" if len(args.cover) == 1 else f"封面 {idx + 1}"
        lbl = args.label[idx] if idx < len(args.label) else default_lbl
        covers.append({"label": html.escape(lbl), "uri": to_data_uri(p)})

    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    html_path = out_dir / "feed_preview.html"
    html_text = build_html(
        covers=covers,
        default_platform=args.platform,
        title=args.title,
        author=args.author,
        show_safezone=args.safezone,
    )
    html_path.write_text(html_text, encoding="utf-8")

    png_path = out_dir / f"feed_preview_{args.platform}.png"
    png_ok = False
    png_note = "Skipped by --no-screenshot"
    if not args.no_screenshot:
        png_ok, png_note = try_screenshot(html_path, png_path)

    print(
        json.dumps(
            {
                "ok": True,
                "platform": args.platform,
                "covers_count": len(covers),
                "html_preview": str(html_path),
                "png_preview": str(png_path) if png_ok else None,
                "png_note": png_note,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
