#!/usr/bin/env python3
"""Fetch genuine official brand & cloud SVG icons with viewBox normalization,
non-destructive manifest merging, safe local caching, and base64 URI injection.

Sources queried in order (genuine original artwork, never recolored):
1. Direct URL override (`alias=https://...`, never pollutes shared global cache)
2. Curated official CDN SVG endpoints (Devicon, Dashboard Icons, Apache/CNCF marks)
3. svgl.app public registry API (official modern dev/AI brand marks)
4. Dashboard Icons CDN & SimpleIcons CDN fallbacks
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

DEVICON_BASE = "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons"
DASHICON_BASE = "https://cdn.jsdelivr.net/gh/homarr-labs/dashboard-icons/svg"

# Curated verified official colored SVG endpoints
CURATED_MAP: dict[str, str] = {
    "redis": f"{DEVICON_BASE}/redis/redis-original.svg",
    "mysql": f"{DEVICON_BASE}/mysql/mysql-original.svg",
    "postgresql": f"{DEVICON_BASE}/postgresql/postgresql-original.svg",
    "postgres": f"{DEVICON_BASE}/postgresql/postgresql-original.svg",
    "mongodb": f"{DEVICON_BASE}/mongodb/mongodb-original.svg",
    "sqlite": f"{DEVICON_BASE}/sqlite/sqlite-original.svg",
    "kafka": f"{DEVICON_BASE}/apachekafka/apachekafka-original.svg",
    "flink": "https://cdn.simpleicons.org/apacheflink/E6526F",
    "apacheflink": "https://cdn.simpleicons.org/apacheflink/E6526F",
    "iceberg": f"{DASHICON_BASE}/apache-iceberg.svg",
    "apacheiceberg": f"{DASHICON_BASE}/apache-iceberg.svg",
    "minio": f"{DASHICON_BASE}/minio.svg",
    "duckdb": "https://cdn.simpleicons.org/duckdb/FFF000",
    "spark": f"{DEVICON_BASE}/apachespark/apachespark-original.svg",
    "airflow": f"{DEVICON_BASE}/apacheairflow/apacheairflow-original.svg",
    "clickhouse": f"{DEVICON_BASE}/clickhouse/clickhouse-original.svg",
    "trino": "https://cdn.simpleicons.org/trino/DD00A1",
    "dbt": "https://cdn.simpleicons.org/dbt/FF694B",
    "snowflake": "https://cdn.simpleicons.org/snowflake/29B5E8",
    "databricks": "https://cdn.simpleicons.org/databricks/FF3621",
    "kubernetes": f"{DEVICON_BASE}/kubernetes/kubernetes-original.svg",
    "k8s": f"{DEVICON_BASE}/kubernetes/kubernetes-original.svg",
    "docker": f"{DEVICON_BASE}/docker/docker-original.svg",
    "helm": f"{DEVICON_BASE}/helm/helm-original.svg",
    "argocd": f"{DEVICON_BASE}/argocd/argocd-original.svg",
    "nginx": f"{DEVICON_BASE}/nginx/nginx-original.svg",
    "envoy": f"{DEVICON_BASE}/envoy/envoy-original.svg",
    "traefik": f"{DEVICON_BASE}/traefikproxy/traefikproxy-original.svg",
    "python": f"{DEVICON_BASE}/python/python-original.svg",
    "pytest": f"{DEVICON_BASE}/pytest/pytest-original.svg",
    "java": f"{DEVICON_BASE}/java/java-original.svg",
    "go": f"{DEVICON_BASE}/go/go-original.svg",
    "rust": f"{DEVICON_BASE}/rust/rust-original.svg",
    "typescript": f"{DEVICON_BASE}/typescript/typescript-original.svg",
    "nodejs": f"{DEVICON_BASE}/nodejs/nodejs-original.svg",
    "react": f"{DEVICON_BASE}/react/react-original.svg",
    "nextjs": f"{DEVICON_BASE}/nextjs/nextjs-original.svg",
    "vuejs": f"{DEVICON_BASE}/vuejs/vuejs-original.svg",
    "fastapi": f"{DEVICON_BASE}/fastapi/fastapi-original.svg",
    "spring": f"{DEVICON_BASE}/spring/spring-original.svg",
    "pytorch": f"{DEVICON_BASE}/pytorch/pytorch-original.svg",
    "tensorflow": f"{DEVICON_BASE}/tensorflow/tensorflow-original.svg",
    "nvidia": "https://cdn.simpleicons.org/nvidia/76B900",
    "git": f"{DEVICON_BASE}/git/git-original.svg",
    "github": f"{DEVICON_BASE}/github/github-original.svg",
    "gitlab": f"{DEVICON_BASE}/gitlab/gitlab-original.svg",
    "prometheus": f"{DEVICON_BASE}/prometheus/prometheus-original.svg",
    "grafana": f"{DEVICON_BASE}/grafana/grafana-original.svg",
    "opentelemetry": f"{DEVICON_BASE}/opentelemetry/opentelemetry-original.svg",
    "otel": f"{DEVICON_BASE}/opentelemetry/opentelemetry-original.svg",
    "elasticsearch": f"{DEVICON_BASE}/elasticsearch/elasticsearch-original.svg",
    "cloudflare": f"{DEVICON_BASE}/cloudflare/cloudflare-original.svg",
    "aws": f"{DEVICON_BASE}/amazonwebservices/amazonwebservices-original-wordmark.svg",
    "gcp": f"{DEVICON_BASE}/googlecloud/googlecloud-original.svg",
    "azure": f"{DEVICON_BASE}/azure/azure-original.svg",
    "terraform": f"{DEVICON_BASE}/terraform/terraform-original.svg",
    "vercel": f"{DEVICON_BASE}/vercel/vercel-original.svg",
    "supabase": f"{DEVICON_BASE}/supabase/supabase-original.svg",
    "linux": f"{DEVICON_BASE}/linux/linux-original.svg",
    "rabbitmq": f"{DEVICON_BASE}/rabbitmq/rabbitmq-original.svg",
    "nats": "https://cdn.simpleicons.org/natsdotio/27AAE1",
    "grpc": f"{DEVICON_BASE}/grpc/grpc-original.svg",
    "graphql": f"{DEVICON_BASE}/graphql/graphql-plain.svg",
    "vault": f"{DEVICON_BASE}/vault/vault-original.svg",
    "consul": f"{DEVICON_BASE}/consul/consul-original.svg",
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
    "duckdb": "DuckDB",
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
    req = urllib.request.Request(url, headers={"User-Agent": "figure-studio-icon-fetcher/1.2"})
    with opener.open(req, timeout=timeout) as resp:
        return resp.read()


def query_svgl(opener, slug: str) -> tuple[str | None, str | None]:
    search_term = SVGL_TITLE_ALIASES.get(slug.lower(), slug)
    api_url = f"https://api.svgl.app?search={urllib.parse.quote(search_term)}"
    try:
        items = json.loads(http_get(opener, api_url, timeout=12).decode("utf-8"))
        if not isinstance(items, list) or not items:
            return None, None
        picked = next((x for x in items if str(x.get("title", "")).lower() == search_term.lower()), items[0])
        route = picked.get("route")
        svg_url = (route.get("light") or route.get("dark")) if isinstance(route, dict) else route
        if isinstance(svg_url, str) and svg_url.startswith("http"):
            return svg_url, f"svgl ({picked.get('title', slug)})"
    except Exception:
        return None, None
    return None, None


def normalize_svg_viewbox(svg_text: str) -> str:
    """Ensure the root <svg> has a valid viewBox so scaling inside <image> never clips."""
    m_open = re.search(r"<svg\b[^>]*>", svg_text, re.I | re.S)
    if not m_open:
        return svg_text
    tag = m_open.group(0)
    if re.search(r"\bviewBox\s*=", tag, re.I):
        return svg_text
    mw = re.search(r'\bwidth\s*=\s*["\']\s*([\d.]+)\s*(?:px|pt)?\s*["\']', tag, re.I)
    mh = re.search(r'\bheight\s*=\s*["\']\s*([\d.]+)\s*(?:px|pt)?\s*["\']', tag, re.I)
    if mw and mh:
        w, h = float(mw.group(1)), float(mh.group(1))
        if w > 0 and h > 0:
            vb_attr = f' viewBox="0 0 {w:g} {h:g}"'
            patched = tag[:-1] + vb_attr + ">"
            return svg_text[: m_open.start()] + patched + svg_text[m_open.end() :]
    return svg_text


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


def resolve_one(opener, raw_spec: str, out_dir: Path, use_global_cache: bool = True) -> dict[str, Any]:
    is_direct_url = False
    if "=" in raw_spec:
        alias, direct_url = raw_spec.split("=", 1)
        alias = alias.strip()
        slug = alias
        candidates = [(direct_url.strip(), "direct-url")]
        is_direct_url = True
    elif ":" in raw_spec:
        alias, slug = raw_spec.split(":", 1)
        alias, slug = alias.strip(), slug.strip()
        candidates = []
    else:
        alias = raw_spec.strip()
        slug = alias
        candidates = []

    safe_name = re.sub(r"[^a-zA-Z0-9_\-]", "_", alias)
    tint_hex: str | None = None
    if not candidates and slug.lower().startswith("lucide/"):
        glyph_spec = slug.split("/", 1)[1].strip()
        if "#" in glyph_spec:
            glyph_part, raw_hex = glyph_spec.split("#", 1)
            glyph = glyph_part.strip().lower()
            if re.fullmatch(r"[0-9a-fA-F]{3}|[0-9a-fA-F]{6}", raw_hex.strip()):
                tint_hex = "#" + raw_hex.strip().upper()
        else:
            glyph = glyph_spec.lower()
        candidates.append((f"https://cdn.jsdelivr.net/npm/lucide-static@latest/icons/{glyph}.svg", f"lucide ({glyph})"))

    cache_key = re.sub(r"[^a-zA-Z0-9_\-]", "_", slug.lower())
    cache_file = GLOBAL_CACHE / f"{cache_key}.svg"
    out_file = out_dir / f"{safe_name}.svg"

    def finalize_svg(raw_txt: str) -> str:
        norm = normalize_svg_viewbox(raw_txt)
        if tint_hex:
            norm = re.sub(r"currentColor", tint_hex, norm, flags=re.I)
        return norm

    # Use local cache first when enabled and not an explicit direct-url override
    if use_global_cache and not is_direct_url and not candidates and cache_file.exists() and cache_file.stat().st_size > 80:
        txt = finalize_svg(cache_file.read_text(encoding="utf-8", errors="replace"))
        svg_bytes = txt.encode("utf-8")
        out_file.write_bytes(svg_bytes)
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

    # Multi-registry fallback chain
    if not candidates:
        low = slug.lower()
        if low in SVGL_TITLE_ALIASES:
            svgl_url, svgl_src = query_svgl(opener, low)
            if svgl_url:
                candidates.append((svgl_url, svgl_src or "svgl"))
        if low in CURATED_MAP:
            candidates.append((CURATED_MAP[low], "curated"))
        else:
            candidates.append((f"{DEVICON_BASE}/{low}/{low}-original.svg", "devicon"))
            candidates.append((f"{DASHICON_BASE}/{low}.svg", "dashboard-icons"))
        if low not in SVGL_TITLE_ALIASES:
            svgl_url, svgl_src = query_svgl(opener, low)
            if svgl_url:
                candidates.append((svgl_url, svgl_src or "svgl"))
        simple_slug = re.sub(r"[^a-z0-9]", "", low)
        if simple_slug:
            candidates.append((f"https://cdn.simpleicons.org/{simple_slug}", "simpleicons"))

    last_err = "no matching source"
    for url, src in candidates:
        try:
            raw = http_get(opener, url, timeout=15)
            txt = raw.decode("utf-8", errors="replace").strip()
            if "<svg" not in txt.lower():
                last_err = f"non-svg payload from {url}"
                continue
            txt = finalize_svg(txt)
            norm_bytes = txt.encode("utf-8")
            if use_global_cache and not is_direct_url:
                GLOBAL_CACHE.mkdir(parents=True, exist_ok=True)
                cache_file.write_bytes(norm_bytes)
            out_file.write_bytes(norm_bytes)
            b64 = base64.b64encode(norm_bytes).decode("ascii")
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
    parser = argparse.ArgumentParser(description="Fetch genuine official SVG brand icons (with viewBox normalization and --inject).")
    parser.add_argument("--out", "-o", required=True, help="Output directory for downloaded SVGs & manifest.json.")
    parser.add_argument("--proxy", default=None, help="Optional HTTP proxy URL.")
    parser.add_argument("--inject", default="", help="Optional SVG file path: replaces {{ICON_<alias>}} placeholders using manifest.json.")
    parser.add_argument("--no-global-cache", action="store_true", help="Do not read from or write to the shared skill icon cache.")
    parser.add_argument("specs", nargs="*", help="Specs like 'redis', 'alias:slug', 'lucide/shield', or 'name=URL'.")
    args = parser.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / "manifest.json"

    existing_icons: dict[str, Any] = {}
    if manifest_path.exists():
        try:
            existing_icons = json.loads(manifest_path.read_text(encoding="utf-8")).get("icons", {})
        except Exception:
            existing_icons = {}

    if args.specs:
        opener = make_opener(detect_proxy(args.proxy))
        new_results = [resolve_one(opener, spec, out_dir, use_global_cache=not args.no_global_cache) for spec in args.specs]
        merged_icons = dict(existing_icons)
        for r in new_results:
            merged_icons[r["alias"]] = r
        results = list(merged_icons.values())
        manifest = {
            "out_dir": str(out_dir.resolve()),
            "ok_count": sum(1 for r in results if r.get("ok")),
            "total": len(results),
            "icons": merged_icons,
        }
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    elif existing_icons:
        results = list(existing_icons.values())
        manifest = {
            "out_dir": str(out_dir.resolve()),
            "ok_count": sum(1 for r in results if r.get("ok")),
            "total": len(results),
            "icons": existing_icons,
        }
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

    summary = {
        "out_dir": manifest["out_dir"],
        "manifest": str(manifest_path.resolve()),
        "ok_count": manifest["ok_count"],
        "total": manifest["total"],
        "injected_placeholders": injected_count,
        "icons": [{k: v for k, v in r.items() if k != "data_uri"} for r in results],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if manifest["ok_count"] > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
