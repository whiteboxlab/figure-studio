#!/usr/bin/env python3
"""Offline bilingual selector over Figure Studio's curated layout archetypes."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
ARCHETYPES_PATH = SKILL_ROOT / "data" / "archetypes.json"

DOMAIN_ALIASES = {
    "auto": "auto",
    "academic": "academic",
    "academic-paper": "academic",
    "paper": "academic",
    "research": "academic",
    "engineering": "engineering",
    "engineering-rfc": "engineering",
    "open-source-readme": "engineering",
    "readme": "engineering",
    "rfc": "engineering",
    "analytical": "analytical",
    "analysis": "analytical",
    "data-plot": "analytical",
}

ZH_BRIDGE = {
    "多智能体": ["multi-agent", "agent", "framework", "orchestration"],
    "智能体": ["agent", "framework", "orchestration"],
    "论文": ["academic", "framework", "pipeline", "conceptual"],
    "架构": ["architecture", "gateway", "stack", "layer"],
    "网关": ["gateway", "router", "api", "fallback"],
    "高并发": ["concurrency", "redis", "mysql", "idempotent", "transaction"],
    "库存扣减": ["concurrency", "redis", "lock", "idempotent", "inventory"],
    "秒杀": ["concurrency", "redis", "lock", "idempotent", "inventory"],
    "幂等": ["idempotent", "transaction", "compensation"],
    "分布式事务": ["transaction", "redis", "mysql", "compensation", "saga"],
    "两地三中心": ["multi-region", "active-active", "dr", "failover", "raft", "rpo"],
    "双活": ["multi-region", "active-active", "dr", "failover", "raft"],
    "多活": ["multi-region", "active-active", "dr", "failover"],
    "容灾": ["multi-region", "dr", "failover", "rpo", "rto", "state"],
    "异地灾备": ["multi-region", "dr", "failover", "async", "replication"],
    "切流": ["failover", "state", "gslb", "dr"],
    "检索": ["rag", "retrieval", "vector", "rerank"],
    "向量": ["rag", "vector", "embedding"],
    "记忆": ["memory", "conceptual", "forgetting", "contrast"],
    "对比": ["comparison", "conceptual", "contrast", "delta"],
    "演进": ["delta", "migration", "before", "after"],
    "时序": ["sequence", "protocol", "handshake", "rpc"],
    "状态机": ["state", "lifecycle", "fsm"],
    "数据库": ["erd", "schema", "sql", "mysql", "database"],
    "表结构": ["erd", "schema", "sql"],
    "全景": ["taxonomy", "panorama", "governance", "observability"],
    "治理": ["governance", "security", "policy", "observability", "taxonomy"],
    "可观测": ["observability", "trace", "waterfall", "monitoring"],
    "安全": ["security", "sandbox", "isolation", "zero-trust"],
    "流计算": ["streaming", "kafka", "flink", "dataflow", "lakehouse"],
    "湖仓": ["lakehouse", "streaming", "kafka", "flink", "iceberg", "cdc"],
    "消息队列": ["kafka", "queue", "streaming", "event"],
    "云架构": ["cloud", "aws", "gcp", "azure", "vpc", "stack"],
    "技术栈": ["stack", "cloud", "deployment"],
    "发布": ["cicd", "deploy", "canary", "release"],
    "灰度": ["canary", "deploy", "rollback"],
    "象限": ["quadrant", "matrix", "tradeoff"],
    "瀑布流": ["waterfall", "trace", "latency"],
    "桑基": ["sankey", "funnel", "allocation"],
    "分层": ["layer", "stack", "platform"],
    "机器人": ["robot", "embodied", "teaser", "3d"],
    "多模态": ["multimodal", "vlm", "dual-stream", "fusion"],
    "强化学习": ["rl", "dpo", "policy", "reward", "iterative"],
    "量子": ["quantum", "decoder", "closed-loop", "dual-stream", "framework"],
}


def extract_terms(text: str) -> list[str]:
    low = text.lower()
    terms = re.findall(r"[a-z0-9][a-z0-9\-+]*", low)
    extra: list[str] = []
    for t in terms:
        if "-" in t:
            extra.extend(part for part in t.split("-") if len(part) >= 2)
    for zh, mapped in ZH_BRIDGE.items():
        if zh in text:
            extra.extend(mapped)
    zh_runs = re.findall(r"[\u4e00-\u9fff]+", text)
    for run in zh_runs:
        if len(run) >= 2:
            extra.append(run)
            for i in range(len(run) - 1):
                extra.append(run[i : i + 2])
    return [t for t in terms + extra if len(t) >= 2]


def rank_archetypes(
    items: list[dict[str, Any]],
    query: str,
    domain: str,
    category: str,
) -> list[tuple[float, dict[str, Any]]]:
    q_terms = extract_terms(query)
    q_counter = Counter(q_terms)

    doc_bags: list[Counter[str]] = []
    df: Counter[str] = Counter()
    for it in items:
        bag_text = " ".join([
            it.get("id", ""),
            it.get("domain", ""),
            it.get("category", ""),
            it.get("title", ""),
            it.get("flow", ""),
            " ".join(it.get("keywords", [])),
            " ".join(it.get("micro_visuals", [])),
        ])
        bag = Counter(extract_terms(bag_text))
        doc_bags.append(bag)
        for k in bag:
            df[k] += 1

    n_docs = max(1, len(items))
    avg_len = sum(sum(b.values()) for b in doc_bags) / n_docs
    k1, b_param = 1.4, 0.7

    ranked: list[tuple[float, dict[str, Any]]] = []
    for it, bag in zip(items, doc_bags):
        if domain != "auto" and it.get("domain") != domain:
            continue
        if category and it.get("category") != category:
            continue

        dl = max(1, sum(bag.values()))
        bm25 = 0.0
        for term, qf in q_counter.items():
            tf = bag.get(term, 0)
            if tf <= 0:
                continue
            idf = math.log(1.0 + (n_docs - df[term] + 0.5) / (df[term] + 0.5))
            bm25 += idf * (tf * (k1 + 1.0)) / (tf + k1 * (1.0 - b_param + b_param * dl / avg_len)) * (1.0 + 0.1 * min(qf - 1, 3))

        kw_hits = sum(1 for kw in it.get("keywords", []) if kw.lower() in query.lower() or kw in query)
        score = bm25 + 1.35 * kw_hits
        ranked.append((round(score, 4), it))

    ranked.sort(key=lambda pair: pair[0], reverse=True)
    return ranked


def main() -> int:
    parser = argparse.ArgumentParser(description="Select matching layout archetypes offline.")
    parser.add_argument("--query", "-q", required=True, help="Diagram topic or requirements (EN or ZH).")
    parser.add_argument(
        "--domain",
        default="auto",
        help="Domain filter: auto, academic, engineering, analytical (also accepts audience aliases like engineering-rfc / academic-paper / open-source-readme).",
    )
    parser.add_argument("--category", default="", help="Optional category filter (framework, pipeline, architecture, etc.).")
    parser.add_argument("--top", "-k", type=int, default=3, help="Number of archetypes to return.")
    parser.add_argument("--json-out", default="", help="Optional file path to save output JSON.")
    args = parser.parse_args()

    norm_domain = DOMAIN_ALIASES.get(args.domain.strip().lower())
    if not norm_domain:
        print(f"ERROR: unsupported --domain {args.domain!r}; use auto, academic, engineering, or analytical.", file=sys.stderr)
        return 1

    if not ARCHETYPES_PATH.exists():
        print(f"ERROR: archetype catalog missing: {ARCHETYPES_PATH}", file=sys.stderr)
        return 1

    items = json.loads(ARCHETYPES_PATH.read_text(encoding="utf-8"))
    ranked = rank_archetypes(items, args.query, norm_domain, args.category)
    if not ranked:
        ranked = rank_archetypes(items, args.query, "auto", "")

    payload = {
        "query": args.query,
        "domain": norm_domain,
        "count": min(args.top, len(ranked)),
        "archetypes": [{"match_score": sc, **item} for sc, item in ranked[: args.top]],
    }
    encoded = json.dumps(payload, ensure_ascii=False, indent=2)
    if args.json_out:
        out_p = Path(args.json_out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(encoded, encoding="utf-8")
    print(encoded)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
