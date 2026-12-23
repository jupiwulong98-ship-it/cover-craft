#!/usr/bin/env python3
"""Audit a CoverCraft public release and optionally create a ZIP (stdlib only)."""
from __future__ import annotations

import argparse
import html
import hashlib
import os
import posixpath
import re
import sys
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
SLUGS = (
    "close-up-prop", "screen-pointer", "grid-wall", "torn-collage",
    "miniature-workshop", "giant-3d-word", "top-banner-grid", "ip-in-reality",
    "geek-dark-guide", "proof-annotation",
)
PUBLIC = {
    "LICENSE", "README.md", "SKILL.md", ".gitignore", "config.example.md",
    "assets/.gitkeep", "custom-styles/README.md", "showcase/README.md",
    "showcase/template-gallery.png", "showcase/preview/feed_preview.html",
    "showcase/preview/feed_preview_xhs.png", "showcase/preview_douyin/feed_preview.html",
    "showcase/preview_douyin/feed_preview_douyin.png",
    "scripts/render_cover.py", "scripts/preview_feed.py", "scripts/package_release.py",
    "references/anti-ai-plastic.md", "references/hook-copywriting.md",
    "references/platform-safezones.md", "references/qa-checklist.md",
    "references/reverse-engineer.md",
}
for number, slug in enumerate(SLUGS, 1):
    PUBLIC.add(f"references/styles/{number:02}-{slug}.md")
    PUBLIC.add(f"showcase/{number:02}_{slug.replace('-', '_')}.png")

# Compare fixed-length substrings without shipping the private terms themselves.
PRIVATE_DIGESTS = {
    2: {'87bbd5f12788e4ccdea95675dfa80f2cca6dfd255a2f736345b046f4a6f3db0e', 'ccafab1a918552addbe85bde5b59b492cb3bb2ecb1634ba9863c097032b188cd'},
    10: {'fc189502f17567d014de30faf60e60cbe30c076db80214cb48f71bb7b56b0e79'},
    4: {'9c44b49839371a34c8f3f15ff7368d2313d8d9e1bf40147d93fccf2aced27474'},
    17: {'ac38db83260f072e57232b61d449dd655594833ec2205361b2e21e85877f50f1'},
    12: {'527981e497c160952ab708fadec8e3ba776bbd48b93cc3c902900264ff71ffc5'},
}


def contains_private_text(line: str) -> bool:
    line = line.casefold()
    for size, digests in PRIVATE_DIGESTS.items():
        for i in range(len(line) - size + 1):
            if hashlib.sha256(line[i:i + size].encode()).hexdigest() in digests:
                return True
    return False


DENY = re.compile(
    r"12\s*套|R[1]-editorial|N[2]-native|X[4]-bold|"
    r"(?<![A-Za-z0-9])(?:R|N|X)[1-4](?![A-Za-z0-9])|"
    r"/[U]sers/[^/\s]+/|/[h]ome/[^/\s]+/|(?:sk|ghp)[-_][a-zA-Z0-9_-]{20,}",
    re.I,
)
DATA = re.compile(r"data:image/[\w.+-]+;base64,[A-Za-z0-9+/=]+")
LINK = re.compile(r"""(?:\]\(\s*|^\s*\[[^\]]+\]:\s*|\b(?:href|src)\s*=\s*["'])(?:<([^>]+)>|([^)"'\s>]+))""", re.I)


def audit(files: dict[str, bytes]) -> list[str]:
    problems = []
    for name, data in files.items():
        if name.endswith(".png"):
            if not data.startswith(b"\x89PNG\r\n\x1a\n") or len(data) < 32:
                problems.append(f"{name}: invalid PNG")
            elif re.match(r"showcase/\d\d_", name):
                w, h = (int.from_bytes(data[i:i+4], "big") for i in (16, 20))
                if not w or w * 4 != h * 3:
                    problems.append(f"{name}: expected 3:4, got {w}x{h}")
            continue
        try:
            content = data.decode("utf-8-sig")
        except UnicodeError:
            problems.append(f"{name}: invalid UTF-8")
            continue
        for no, line in enumerate(content.splitlines(), 1):
            if "data:image/" in line:
                line = DATA.sub("data:image", line)
            if DENY.search(line) or contains_private_text(line):
                problems.append(f"{name}:{no}: blocked text: {line.strip()[:180]}")
            if not name.endswith((".md", ".html")):
                continue
            for match in LINK.finditer(line):
                ref = html.unescape(match[1] or match[2])
                if ref.startswith(("#", "https://", "http://", "mailto:", "data:", "$"+"{")):
                    continue
                path = unquote(urlsplit(ref).path)
                dest = posixpath.normpath(posixpath.join(posixpath.dirname(name), path))
                if dest not in files and not any(f.startswith(dest + "/") for f in files):
                    problems.append(f"{name}:{no}: broken link: {ref}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("--out", type=Path, default=Path("/tmp/cover-craft-public.zip"))
    args = parser.parse_args()
    files, problems = {}, []
    for name in sorted(PUBLIC):
        path = ROOT / name
        if path.resolve() != path or not path.is_file() or path.stat().st_nlink != 1:
            problems.append(f"{name}: missing or unsafe file")
            continue
        files[name] = path.read_bytes()
    problems.extend(audit(files))
    if problems:
        print("\n".join(problems), file=sys.stderr)
        print(f"FAIL: {len(problems)} issue(s). ZIP not written.", file=sys.stderr)
        return 1
    print(f"PASS: {len(files)} files, 0 blocked matches, 0 broken local links.")
    if args.check_only:
        return 0
    out = args.out.expanduser().absolute()
    if out.suffix.lower() != ".zip" or out.is_symlink():
        parser.error("Choose a .zip output path, not a symlink.")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as folder:
        temp = Path(folder) / "release.zip"
        with zipfile.ZipFile(temp, "w", zipfile.ZIP_DEFLATED) as archive:
            for name, data in files.items():
                archive.writestr("cover-craft/" + name, data)
        os.replace(temp, out)
    for name in files:
        print(name)
    print(f"{out}: {out.stat().st_size:,} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
