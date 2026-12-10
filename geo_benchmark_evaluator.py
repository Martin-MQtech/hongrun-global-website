#!/usr/bin/env python3
"""
Hongrun Technology (宏润科技) - Global GEO Benchmark Evaluator (Production Real-Data Version)

Replaces simulated/hardcoded benchmark tables with verifiable evaluation tooling:
  python3 geo_benchmark_evaluator.py --list
  python3 geo_benchmark_evaluator.py --init-template assets/data/geo_eval_runs/run_2026_12.json
  python3 geo_benchmark_evaluator.py --score assets/data/geo_eval_runs/run_2026_12.json
  python3 geo_benchmark_evaluator.py --live-probe
"""

import argparse
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BENCHMARK_FILE = ROOT / "assets" / "data" / "geo_benchmark_prompts.json"

FORBIDDEN_COMPLIANCE_STRINGS = (
    "hyt-300",
    "nano-silver",
    "zero downtime",
    "20,000 hours",
    "30,000 hours",
)


def load_benchmarks():
    if not BENCHMARK_FILE.exists():
        print(f"Error: {BENCHMARK_FILE} not found.")
        sys.exit(1)
    return json.loads(BENCHMARK_FILE.read_text(encoding="utf-8"))


def list_prompts():
    data = load_benchmarks()
    print("\n=======================================================")
    print(f"  {data['metadata']['project']} - {data['metadata']['version']}")
    print(f"  Target Domain: {data['metadata']['target_domain']}")
    print("=======================================================\n")
    for i, p in enumerate(data["benchmark_prompts"], 1):
        print(f"[{i:02d}] ID: {p['id']} | Tier: {p['intent_tier']}")
        print(f"     Prompt: \"{p['prompt']}\"")
        print(f"     Expected Fact: {p['expected_fact']}")
        print(f"     Target Entities: {', '.join(p['target_entities'])}\n")
    print(f"Total Benchmark Prompts: {len(data['benchmark_prompts'])}")


def init_template(out_path: Path):
    data = load_benchmarks()
    platforms = data["metadata"]["evaluation_rules"]["platforms"]
    records = []
    for p in data["benchmark_prompts"]:
        for plat in platforms:
            records.append({
                "prompt_id": p["id"],
                "intent_tier": p["intent_tier"],
                "platform": plat,
                "prompt": p["prompt"],
                "evaluated": False,
                "brand_mentioned": False,
                "domain_cited": False,
                "cited_urls": [],
                "rank_position": None,
                "total_brands_listed": 0,
                "factually_accurate": False,
                "raw_excerpt": "",
            })
    payload = {
        "created_at": dt.date.today().isoformat(),
        "target_domain": data["metadata"]["target_domain"],
        "notes": "Set evaluated=true and fill observed booleans/URLs from real platform tests. Never fabricate entries.",
        "records": records,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Initialized real-data GEO template ({len(records)} rows) at: {out_path}")


def score_run(run_path: Path):
    if not run_path.exists():
        print(f"Error: {run_path} does not exist.")
        sys.exit(1)
    run_data = json.loads(run_path.read_text(encoding="utf-8"))
    records = [r for r in run_data.get("records", []) if r.get("evaluated") is True]
    if not records:
        print("No evaluated records found (evaluated=true count is 0). Fill real observations before scoring.")
        sys.exit(1)

    by_platform = {}
    for r in records:
        plat = r["platform"]
        bucket = by_platform.setdefault(
            plat,
            {"n": 0, "mentions": 0, "citations": 0, "top1": 0, "accurate": 0, "brand_slots": 0},
        )
        bucket["n"] += 1
        bucket["mentions"] += int(bool(r.get("brand_mentioned")))
        bucket["citations"] += int(bool(r.get("domain_cited")))
        bucket["top1"] += int(r.get("rank_position") == 1)
        bucket["accurate"] += int(bool(r.get("factually_accurate")))
        bucket["brand_slots"] += int(r.get("total_brands_listed") or 0)

    print("----------------------------------------------------------------------------------------")
    print(f"{'Platform':<32} | {'N':>4} | {'Mention%':>8} | {'Cite%':>8} | {'Top1%':>7} | {'Acc%':>7}")
    print("----------------------------------------------------------------------------------------")
    total_n = total_m = total_c = total_t1 = total_acc = 0
    for plat, b in sorted(by_platform.items()):
        n = b["n"]
        assert n > 0
        m_pct = round(b["mentions"] / n * 100, 1)
        c_pct = round(b["citations"] / n * 100, 1)
        t_pct = round(b["top1"] / n * 100, 1)
        a_pct = round(b["accurate"] / n * 100, 1)
        total_n += n
        total_m += b["mentions"]
        total_c += b["citations"]
        total_t1 += b["top1"]
        total_acc += b["accurate"]
        print(f"{plat:<32} | {n:>4} | {m_pct:>7.1f}% | {c_pct:>7.1f}% | {t_pct:>6.1f}% | {a_pct:>6.1f}%")
    print("----------------------------------------------------------------------------------------")
    assert total_n == len(records)
    print(
        f"{'TOTAL':<32} | {total_n:>4} | {total_m/total_n*100:>7.1f}% | "
        f"{total_c/total_n*100:>7.1f}% | {total_t1/total_n*100:>6.1f}% | {total_acc/total_n*100:>6.1f}%"
    )


def live_probe(limit: int):
    pplx_key = os.environ.get("PERPLEXITY_API_KEY", "").strip()
    openai_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not pplx_key and not openai_key:
        print(
            "No live API key configured (set PERPLEXITY_API_KEY or OPENAI_API_KEY). "
            "Refusing to fabricate simulated metrics; use --init-template and --score for manual audits."
        )
        sys.exit(0)

    data = load_benchmarks()
    prompts = data["benchmark_prompts"][:limit]
    results = []

    for p in prompts:
        if pplx_key:
            req_body = json.dumps({
                "model": "sonar",
                "messages": [{"role": "user", "content": p["prompt"]}],
            }).encode("utf-8")
            req = urllib.request.Request(
                "https://api.perplexity.ai/chat/completions",
                data=req_body,
                headers={
                    "Authorization": f"Bearer {pplx_key}",
                    "Content-Type": "application/json",
                },
            )
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    body = json.loads(resp.read().decode("utf-8"))
                answer = body["choices"][0]["message"]["content"]
                citations = body.get("citations", [])
                lower_ans = answer.lower()
                results.append({
                    "prompt_id": p["id"],
                    "intent_tier": p["intent_tier"],
                    "platform": "Perplexity API (sonar)",
                    "prompt": p["prompt"],
                    "evaluated": True,
                    "brand_mentioned": "hongrun" in lower_ans,
                    "domain_cited": any("hongrun1995.cn" in c for c in citations),
                    "cited_urls": citations,
                    "rank_position": None,
                    "total_brands_listed": 0,
                    "factually_accurate": not any(bad in lower_ans for bad in FORBIDDEN_COMPLIANCE_STRINGS),
                    "raw_excerpt": answer[:500],
                })
            except urllib.error.URLError as exc:
                print(f"[WARN] Perplexity probe failed for {p['id']}: {exc}")

    if results:
        out_dir = ROOT / "assets" / "data" / "geo_eval_runs"
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = out_dir / f"live_probe_{dt.date.today().isoformat()}.json"
        out_file.write_text(
            json.dumps({"created_at": dt.date.today().isoformat(), "records": results}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        print(f"Saved {len(results)} live probe results to {out_file}")
        score_run(out_file)


def main():
    parser = argparse.ArgumentParser(description="Hongrun Real-Data GEO Benchmark Evaluator")
    parser.add_argument("--list", action="store_true", help="List all benchmark prompts")
    parser.add_argument("--init-template", type=Path, help="Create a blank real-evaluation JSON template")
    parser.add_argument("--score", type=Path, help="Score a completed evaluation JSON run")
    parser.add_argument("--live-probe", action="store_true", help="Run live API probes if API keys are set")
    parser.add_argument("--limit", type=int, default=5, help="Max prompts for --live-probe")
    args = parser.parse_args()

    if args.list:
        list_prompts()
    elif args.init_template:
        init_template(args.init_template)
    elif args.score:
        score_run(args.score)
    elif args.live_probe:
        live_probe(args.limit)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
