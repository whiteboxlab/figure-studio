#!/usr/bin/env python3
"""Fetch genuine official brand & cloud SVG icons with local caching and base64 URI export.

Sources queried in order (genuine original artwork, never recolored):
1. Direct URL override (`alias=https://...`)
2. Curated official CDN/raw SVG endpoints (Devicon colored marks, Wikimedia/brand repos, Lucide UI glyphs)
3. svgl.app public registry API (official modern dev/AI brand marks)

Writes SVG files to --out and prints/saves manifest.json with ready-to-embed
`data:image/svg+xml;base64,...` URIs for pure-SVG <image> embedding.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
GLOBAL_CACHE = SKILL_ROOT / "data" / "icon_cache"

# Reliable direct official colored SVG URLs (Devicon / official icon CDNs)
DEVICON_MAP: dict[str, str] = {
    "redis": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/redis/redis-original.svg",
    "mysql": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/mysql/mysql-original.svg",
    "postgresql": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/postgresql/postgresql-original.svg",
    "postgres": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/postgresql/postgresql-original.svg",
    "mongodb": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/mongodb/mongodb-original.svg",
    "sqlite": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/sqlite/sqlite-original.svg",
    "kafka": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/apachekafka/apachekafka-original.svg",
    "kubernetes": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/kubernetes/kubernetes-original.svg",
    "k8s": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/kubernetes/kubernetes-original.svg",
    "docker": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/docker/docker-original.svg",
    "nginx": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/nginx/nginx-original.svg",
    "python": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/python/python-original.svg",
    "java": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/java/java-original.svg",
    "go": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/go/go-original.svg",
    "rust": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/rust/rust-original.svg",
    "typescript": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/typescript/typescript-original.svg",
    "nodejs": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/nodejs/nodejs-original.svg",
    "react": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/react/react-original.svg",
    "nextjs": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/nextjs/nextjs-original.svg",
    "vuejs": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/vuejs/vuejs-original.svg",
    "fastapi": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/fastapi/fastapi-original.svg",
    "spring": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/spring/spring-original.svg",
    "pytorch": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/pytorch/pytorch-original.svg",
    "tensorflow": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/tensorflow/tensorflow-original.svg",
    "github": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/github/github-original.svg",
    "gitlab": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/gitlab/gitlab-original.svg",
    "prometheus": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/prometheus/prometheus-original.svg",
    "grafana": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/grafana/grafana-original.svg",
    "opentelemetry": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/opentelemetry/opentelemetry-original.svg",
    "otel": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/opentelemetry/opentelemetry-original.svg",
    "elasticsearch": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/elasticsearch/elasticsearch-original.svg",
    "cloudflare": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/cloudflare/cloudflare-original.svg",
    "aws": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/amazonwebservices/amazonwebservices-original-wordmark.svg",
    "gcp": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/googlecloud/googlecloud-original.svg",
    "azure": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/azure/azure-original.svg",
    "terraform": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/terraform/terraform-original.svg",
    "vercel": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/vercel/vercel-original.svg",
    "supabase": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/supabase/supabase-original.svg",
    "linux": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/linux/linux-original.svg",
    "rabbitmq": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/rabbitmq/rabbitmq-original.svg",
    "grpc": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/grpc/grpc-original.svg",
    "graphql": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/graphql/graphql-plain.svg",
    "clickhouse": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/clickhouse/clickhouse-original.svg",
}

SVGL_TITLE_ALIASES: dict[str, str] = {
    "openai": "OpenAI",
    "anthropic": "Anthropic",
    "claude": "Claude AI",
    "gemini": "Gemini",
    "deepseek": "DeepSeek",
    "huggingface": "Hugging Face",
    "stripe": "Stripe",
    "clerk": "Clerk",
    "neon": "Neon",
    "hono": "Hono",
    "qwen": "Qwen",
    "ollama": "Ollama",
    "langchain": "LangChain",
    "vllm": "vLLM",
}


def detect_proxy(explicit: str | None) -> str | None:
    if explicit is not None:
        return explicit or None
    for env_k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
        if os.environ.get(env_k):
            return os.environ[env_k]
    sys_proxies = urllib.request.getproxies()
    return sys_proxies.get("https") or sys_proxies.get("http") or None


def make_opener(proxy: str | None):
    handlers = [urllib.request.ProxyHandler({"http": proxy, "https": proxy})] if proxy else []
    return urllib.request.build_opener(*handlers)


def http_get(opener, url: str, timeout: int = 15) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "figure-studio-icon-fetcher/1.0"})
    with opener.open(req, timeout=timeout) as resp:
        return resp.read()


def query_svgl(opener, slug: str) -> tuple[str | None, str | None]:
    search_term = SVGL_TITLE_ALIASES.get(slug.lower(), slug)
    api_url = f"https://api.svgl.app?search={urllib.parse.quote(search_term)}"
    try:
        items = json.loads(http_get(opener, api_url, timeout=12).decode("utf-8"))
        if not isinstance(items, list) or not items:
            return None, None
        # Prefer exact case-insensitive title match first
        picked = next((x for x in items if str(x.get("title", "")).lower() == search_term.lower()), items[0])
        route = picked.get("route")
        if isinstance(route, dict):
            svg_url = route.get("light") or route.get("dark")
        else:
            svg_url = route
        if isinstance(svg_url, str) and svg_url.startswith("http"):
            return svg_url, f"svgl ({picked.get('title', slug)})"
    except Exception:
        return None, None
    return None, None


def parse_svg_aspect(svg_text: str) -> dict[str, Any]:
    vb = re.search(r'viewBox\s*=\s*["\']\s*([\d.\-]+)[\s,]+([\d.\-]+)[\s,]+([\d.\-]+)[\s,]+([\d.\-]+)\s*["\']', svg_text, re.I)
    if vb:
        w, h = float(vb.group(3)), float(vb.group(4))
        if w > 0 and h > 0:
            ratio = round(w / h, 2)
            return {"viewBox": [w, h], "aspect_ratio": ratio, "wide_wordmark": ratio > 1.8}
    return {"viewBox": None, "aspect_ratio": 1.0, "wide_wordmark": False}


def is_likely_white_only(svg_text: str) -> bool:
    fills = re.findall(r'fill\s*[:=]\s*["\']?(#[0-9a-fA-F]{3,6}|white|rgb\([^)]+\))', svg_text, re.I)
    if not fills:
        return False
    norm = {f.lower() for f in fills}
    return norm.issubset({"#fff", "#ffffff", "white", "rgb(255,255,255)"})


def resolve_one(opener, raw_spec: str, out_dir: Path) -> dict[str, Any]:
    if "=" in raw_spec:
        alias, direct_url = raw_spec.split("=", 1)
        alias = alias.strip()
        slug = alias
        candidates = [(direct_url.strip(), "direct-url")]
    elif ":" in raw_spec:
        alias, slug = raw_spec.split(":", 1)
        alias, slug = alias.strip(), slug.strip()
        candidates = []
    else:
        alias = raw_spec.strip()
        slug = alias
        candidates = []

    safe_name = re.sub(r"[^a-zA-Z0-9_\-]", "_", alias)
    cache_file = GLOBAL_CACHE / f"{re.sub(r'[^a-zA-Z0-9_\\-]', '_', slug.lower())}.svg"
    out_file = out_dir / f"{safe_name}.svg"

    # Handle lucide/<icon> monochrome UI glyph shortcut
    if not candidates and slug.lower().startswith("lucide/"):
        glyph = slug.split("/", 1)[1].strip().lower()
        candidates.append((f"https://cdn.jsdelivr.net/npm/lucide-static@latest/icons/{glyph}.svg", f"lucide ({glyph})"))

    # Use local cache first if present
    if not candidates and cache_file.exists() and cache_file.stat().st_size > 80:
        svg_bytes = cache_file.read_bytes()
        out_file.write_bytes(svg_bytes)
        txt = svg_bytes.decode("utf-8", errors="replace")
        b64 = base64.b64encode(svg_bytes).decode("ascii")
        return {
            "alias": alias,
            "slug": slug,
            "ok": True,
            "source": "local-cache",
            "path": str(out_file),
            "white_only": is_likely_white_only(txt),
            **parse_svg_aspect(txt),
            "data_uri": f"data:image/svg+xml;base64,{b64}",
        }

    # Build source chain: svgl for modern AI/SaaS marks + Devicon CDN
    if not candidates:
        low = slug.lower()
        if low in SVGL_TITLE_ALIASES:
            svgl_url, svgl_src = query_svgl(opener, low)
            if svgl_url:
                candidates.append((svgl_url, svgl_src or "svgl"))
        if low in DEVICON_MAP:
            candidates.append((DEVICON_MAP[low], "devicon"))
        else:
            candidates.append((f"https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/{low}/{low}-original.svg", "devicon"))
        if low not in SVGL_TITLE_ALIASES:
            svgl_url, svgl_src = query_svgl(opener, low)
            if svgl_url:
                candidates.append((svgl_url, svgl_src or "svgl"))

    last_err = "no matching source"
    for url, src in candidates:
        try:
            raw = http_get(opener, url, timeout=15)
            txt = raw.decode("utf-8", errors="replace").strip()
            if "<svg" not in txt.lower():
                last_err = f"non-svg payload from {url}"
                continue
            GLOBAL_CACHE.mkdir(parents=True, exist_ok=True)
            cache_file.write_bytes(raw)
            out_file.write_bytes(raw)
            b64 = base64.b64encode(raw).decode("ascii")
            return {
                "alias": alias,
                "slug": slug,
                "ok": True,
                "source": src,
                "url": url,
                "path": str(out_file),
                "white_only": is_likely_white_only(txt),
                **parse_svg_aspect(txt),
                "data_uri": f"data:image/svg+xml;base64,{b64}",
            }
        except Exception as exc:
            last_err = f"{src}: {exc}"

    return {"alias": alias, "slug": slug, "ok": False, "error": last_err}


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch genuine official SVG brand icons (and optionally inject {{ICON_<alias>}} into SVG).")
    parser.add_argument("--out", "-o", required=True, help="Output directory for downloaded SVGs & manifest.json.")
    parser.add_argument("--proxy", default=None, help="Optional HTTP proxy URL.")
    parser.add_argument("--inject", default="", help="Optional SVG file path: replaces {{ICON_<alias>}} placeholders using manifest.json.")
    parser.add_argument("specs", nargs="*", help="Specs like 'redis', 'alias:slug', 'lucide/shield', or 'name=URL'.")
    args = parser.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / "manifest.json"

    if args.specs:
        opener = make_opener(detect_proxy(args.proxy))
        results = [resolve_one(opener, spec, out_dir) for spec in args.specs]
        manifest = {
            "out_dir": str(out_dir.resolve()),
            "ok_count": sum(1 for r in results if r["ok"]),
            "total": len(results),
            "icons": {r["alias"]: r for r in results},
        }
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    elif manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        results = list(manifest.get("icons", {}).values())
    else:
        print("ERROR: provide icon specs or an existing manifest.json with --inject", file=sys.stderr)
        return 1

    injected_count = 0
    if args.inject:
        svg_p = Path(args.inject)
        if not svg_p.exists():
            print(f"ERROR: SVG file not found for --inject: {svg_p}", file=sys.stderr)
            return 1
        svg_txt = svg_p.read_text(encoding="utf-8")
        for alias, meta in manifest.get("icons", {}).items():
            if meta.get("ok") and meta.get("data_uri"):
                token = f"{{{{ICON_{alias}}}}}"
                if token in svg_txt:
                    svg_txt = svg_txt.replace(token, meta["data_uri"])
                    injected_count += 1
        svg_p.write_text(svg_txt, encoding="utf-8")

    # Compact console summary (omit long base64 data_uri from stdout to save agent context)
    summary = {
        "out_dir": manifest["out_dir"],
        "manifest": str(manifest_path.resolve()),
        "ok_count": manifest["ok_count"],
        "total": manifest["total"],
        "injected_placeholders": injected_count,
        "icons": [
            {k: v for k, v in r.items() if k != "data_uri"}
            for r in results
        ],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if manifest["ok_count"] > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
