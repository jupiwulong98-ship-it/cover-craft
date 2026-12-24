#!/usr/bin/env python3
"""CoverCraft zero-dependency universal image generation adapter.

Uses ONLY Python 3 standard library (no pip install required).
Auto-detects configured API providers via environment variables:
  1. GEMINI_API_KEY       -> Google Gemini native image generation (Nano Banana)
  2. OPENAI_API_KEY       -> OpenAI Images API (gpt-image-1 generate & edit)
  3. ARK_API_KEY          -> Volcengine Ark / Doubao Seedream compatible API
  4. COVER_CRAFT_API_KEY  -> Custom OpenAI-compatible Images endpoint

If no API key is configured, exits cleanly with a structured JSON guidance payload
so the calling Agent can fall back to native tools or prompt-only delivery.
"""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from typing import Any

ASPECT_TO_OPENAI_SIZE = {
    "3:4": "1024x1536",
    "9:16": "1024x1536",
    "16:9": "1536x1024",
    "2.35:1": "1536x1024",
    "1:1": "1024x1024",
}

ASPECT_TO_ARK_SIZE = {
    "3:4": "1440x1920",
    "9:16": "1152x2048",
    "16:9": "1920x1080",
    "2.35:1": "2048x872",
    "1:1": "1440x1440",
}

ASPECT_TO_GEMINI_RATIO = {
    "3:4": "3:4",
    "9:16": "9:16",
    "16:9": "16:9",
    "2.35:1": "21:9",
    "1:1": "1:1",
}


def detect_providers() -> list[dict[str, str]]:
    """Detect available API providers from environment variables."""
    found: list[dict[str, str]] = []
    if os.environ.get("GEMINI_API_KEY", "").strip():
        found.append(
            {
                "provider": "gemini",
                "model": os.environ.get("COVER_CRAFT_GEMINI_MODEL", "gemini-2.5-flash-image-preview"),
                "env": "GEMINI_API_KEY",
            }
        )
    if os.environ.get("OPENAI_API_KEY", "").strip():
        found.append(
            {
                "provider": "openai",
                "model": os.environ.get("COVER_CRAFT_OPENAI_MODEL", "gpt-image-1"),
                "env": "OPENAI_API_KEY",
            }
        )
    if os.environ.get("ARK_API_KEY", "").strip():
        found.append(
            {
                "provider": "ark",
                "model": os.environ.get("SEEDREAM_MODEL", "doubao-seedream-4-0-250828"),
                "env": "ARK_API_KEY",
            }
        )
    if os.environ.get("COVER_CRAFT_API_KEY", "").strip() and os.environ.get("COVER_CRAFT_API_BASE", "").strip():
        found.append(
            {
                "provider": "custom",
                "model": os.environ.get("COVER_CRAFT_MODEL", "gpt-image-1"),
                "env": "COVER_CRAFT_API_KEY",
            }
        )
    return found


def load_prompt(prompt: str | None, prompt_file: str | None) -> str:
    if prompt and prompt_file:
        raise ValueError("Pass either --prompt or --prompt-file, not both.")
    if prompt_file:
        text = Path(prompt_file).expanduser().resolve().read_text(encoding="utf-8")
    elif prompt is not None:
        text = prompt
    elif not sys.stdin.isatty():
        text = sys.stdin.read()
    else:
        raise ValueError("Provide --prompt, --prompt-file, or stdin.")
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Prompt text is empty.")
    return cleaned


def guess_mime(path: Path) -> str:
    mime, _ = mimetypes.guess_type(str(path))
    return mime or "image/png"


def http_json(url: str, payload: dict[str, Any], headers: dict[str, str], timeout: int = 180) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    req_headers = {"Content-Type": "application/json", **headers}
    req = urllib.request.Request(url, data=body, headers=req_headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:800]
        raise RuntimeError(f"HTTP {exc.code} from {url}: {detail}") from exc


def http_multipart(
    url: str,
    fields: list[tuple[str, str]],
    files: list[tuple[str, Path]],
    headers: dict[str, str],
    timeout: int = 180,
) -> dict[str, Any]:
    boundary = f"----CoverCraftBoundary{uuid.uuid4().hex}"
    chunks: list[bytes] = []
    for key, value in fields:
        chunks.append(f"--{boundary}\r\n".encode("utf-8"))
        chunks.append(f'Content-Disposition: form-data; name="{key}"\r\n\r\n'.encode("utf-8"))
        chunks.append(value.encode("utf-8"))
        chunks.append(b"\r\n")
    for field_name, file_path in files:
        mime = guess_mime(file_path)
        data = file_path.read_bytes()
        chunks.append(f"--{boundary}\r\n".encode("utf-8"))
        chunks.append(
            f'Content-Disposition: form-data; name="{field_name}"; filename="{file_path.name}"\r\n'.encode("utf-8")
        )
        chunks.append(f"Content-Type: {mime}\r\n\r\n".encode("utf-8"))
        chunks.append(data)
        chunks.append(b"\r\n")
    chunks.append(f"--{boundary}--\r\n".encode("utf-8"))

    body = b"".join(chunks)
    req_headers = {"Content-Type": f"multipart/form-data; boundary={boundary}", **headers}
    req = urllib.request.Request(url, data=body, headers=req_headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:800]
        raise RuntimeError(f"HTTP {exc.code} from {url}: {detail}") from exc


def download_bytes(url: str, timeout: int = 120) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "CoverCraft/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def generate_gemini(prompt: str, images: list[Path], aspect: str, model: str) -> bytes:
    api_key = os.environ["GEMINI_API_KEY"].strip()
    base = os.environ.get("GEMINI_API_BASE", "https://generativelanguage.googleapis.com").rstrip("/")
    url = f"{base}/v1beta/models/{model}:generateContent"

    parts: list[dict[str, Any]] = []
    for idx, img in enumerate(images, start=1):
        parts.append({"text": f"[参考图{idx}: {img.name}]"})
        parts.append(
            {
                "inline_data": {
                    "mime_type": guess_mime(img),
                    "data": base64.b64encode(img.read_bytes()).decode("ascii"),
                }
            }
        )
    parts.append({"text": prompt})

    payload: dict[str, Any] = {
        "contents": [{"parts": parts}],
        "generationConfig": {
            "responseModalities": ["IMAGE", "TEXT"],
            "imageConfig": {
                "aspectRatio": ASPECT_TO_GEMINI_RATIO.get(aspect, "3:4"),
            },
        },
    }
    data = http_json(url, payload, headers={"x-goog-api-key": api_key})
    for cand in data.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                return base64.b64decode(inline["data"])
    raise RuntimeError(f"Gemini response did not contain image bytes: {json.dumps(data, ensure_ascii=False)[:600]}")


def generate_openai_like(
    prompt: str,
    images: list[Path],
    aspect: str,
    model: str,
    api_key: str,
    base_url: str,
) -> bytes:
    base = base_url.rstrip("/")
    headers = {"Authorization": f"Bearer {api_key}"}
    size = ASPECT_TO_OPENAI_SIZE.get(aspect, "1024x1536")

    if images:
        url = f"{base}/images/edits"
        fields = [
            ("model", model),
            ("prompt", prompt),
            ("size", size),
            ("n", "1"),
        ]
        field_key = "image[]" if len(images) > 1 else "image"
        files = [(field_key, img) for img in images]
        data = http_multipart(url, fields=fields, files=files, headers=headers)
    else:
        url = f"{base}/images/generations"
        payload = {
            "model": model,
            "prompt": prompt,
            "size": size,
            "n": 1,
        }
        data = http_json(url, payload, headers=headers)

    item = (data.get("data") or [{}])[0]
    if item.get("b64_json"):
        return base64.b64decode(item["b64_json"])
    if item.get("url"):
        return download_bytes(item["url"])
    raise RuntimeError(f"OpenAI-compatible response missing image data: {json.dumps(data, ensure_ascii=False)[:600]}")


def generate_ark_seedream(prompt: str, images: list[Path], aspect: str, model: str) -> bytes:
    api_key = os.environ["ARK_API_KEY"].strip()
    base = os.environ.get("ARK_API_BASE", "https://ark.cn-beijing.volces.com/api/v3").rstrip("/")
    url = f"{base}/images/generations"
    payload: dict[str, Any] = {
        "model": model,
        "prompt": prompt,
        "size": ASPECT_TO_ARK_SIZE.get(aspect, "1440x1920"),
        "response_format": "b64_json",
        "watermark": False,
    }
    if images:
        encoded = [
            f"data:{guess_mime(img)};base64,{base64.b64encode(img.read_bytes()).decode('ascii')}" for img in images
        ]
        payload["image"] = encoded[0] if len(encoded) == 1 else encoded

    data = http_json(url, payload, headers={"Authorization": f"Bearer {api_key}"})
    item = (data.get("data") or [{}])[0]
    if item.get("b64_json"):
        return base64.b64decode(item["b64_json"])
    if item.get("url"):
        return download_bytes(item["url"])
    raise RuntimeError(f"Ark Seedream response missing image data: {json.dumps(data, ensure_ascii=False)[:600]}")


def main() -> int:
    parser = argparse.ArgumentParser(description="CoverCraft zero-dependency cover image generator")
    parser.add_argument("--check", action="store_true", help="Inspect detected API providers and exit")
    parser.add_argument("--provider", choices=["auto", "gemini", "openai", "ark", "custom"], default="auto")
    parser.add_argument("--prompt", help="Prompt text")
    parser.add_argument("--prompt-file", help="Path to prompt text file")
    parser.add_argument("--aspect", choices=["3:4", "9:16", "16:9", "2.35:1", "1:1"], default="3:4")
    parser.add_argument("--image", action="append", default=[], help="Ordered reference image path (repeatable)")
    parser.add_argument("--out", help="Output PNG file path")
    args = parser.parse_args()

    providers = detect_providers()
    if args.check:
        print(
            json.dumps(
                {
                    "ok": True,
                    "detected_providers": providers,
                    "fallback_hint": (
                        "Configuration detected. Model access has not been tested."
                        if providers
                        else "No external API key detected. Use native Agent image tool (Antigravity/Codex/MCP) or prompt-only mode."
                    ),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    if not args.out:
        print(json.dumps({"ok": False, "error": "--out is required unless --check is set."}, ensure_ascii=False))
        return 2

    if not providers:
        print(
            json.dumps(
                {
                    "ok": False,
                    "code": "NO_API_KEY",
                    "message": "未检测到 GEMINI_API_KEY / OPENAI_API_KEY / ARK_API_KEY / COVER_CRAFT_API_KEY。",
                    "next_action": "请优先调用当前宿主原生生图工具（Antigravity image-generator / Codex image_gen / MCP），或切入兜底模式输出高精提示词。",
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 3

    selected = None
    if args.provider == "auto":
        selected = providers[0]
    else:
        for p in providers:
            if p["provider"] == args.provider:
                selected = p
                break
        if not selected:
            print(
                json.dumps(
                    {
                        "ok": False,
                        "error": f"Provider '{args.provider}' is not configured in environment.",
                        "detected_providers": providers,
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 2

    try:
        prompt_text = load_prompt(args.prompt, args.prompt_file)
        ref_paths: list[Path] = []
        for raw in args.image:
            p = Path(raw).expanduser().resolve()
            if not p.is_file():
                raise FileNotFoundError(f"Reference image not found: {p}")
            ref_paths.append(p)

        prov = selected["provider"]
        model = selected["model"]
        if prov == "gemini":
            img_bytes = generate_gemini(prompt_text, ref_paths, args.aspect, model)
        elif prov == "openai":
            img_bytes = generate_openai_like(
                prompt_text,
                ref_paths,
                args.aspect,
                model,
                api_key=os.environ["OPENAI_API_KEY"].strip(),
                base_url=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"),
            )
        elif prov == "ark":
            img_bytes = generate_ark_seedream(prompt_text, ref_paths, args.aspect, model)
        else:
            img_bytes = generate_openai_like(
                prompt_text,
                ref_paths,
                args.aspect,
                model,
                api_key=os.environ["COVER_CRAFT_API_KEY"].strip(),
                base_url=os.environ["COVER_CRAFT_API_BASE"].strip(),
            )

        out_path = Path(args.out).expanduser().resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(img_bytes)

        print(
            json.dumps(
                {
                    "ok": True,
                    "provider": prov,
                    "model": model,
                    "aspect": args.aspect,
                    "references": [str(p) for p in ref_paths],
                    "output": str(out_path),
                    "bytes": len(img_bytes),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
