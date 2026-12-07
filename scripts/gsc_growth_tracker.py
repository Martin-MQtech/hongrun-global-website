#!/usr/bin/env python3
"""
GSC 100x Growth Tracker & Opportunity Analyzer for Hongrun Technology (www.hongrun1995.cn).

Usage:
  python3 scripts/gsc_growth_tracker.py --report
  python3 scripts/gsc_growth_tracker.py --ingest-queries path/to/Queries.csv [--ingest-pages path/to/Pages.csv] [--date 2026-12-06]
"""

import argparse
import csv
import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANALYTICS_DIR = ROOT / "assets" / "data" / "analytics"
BASELINE_FILE = ANALYTICS_DIR / "gsc_baseline_20261115.json"

BRAND_TERMS = ("hongrun", "宏润", "hongrun1995", "martinchen", "hrmedaircom")


def load_baseline():
    data = json.loads(BASELINE_FILE.read_text(encoding="utf-8"))
    overall = data["overall"]
    calc_ctr = round(overall["clicks"] / overall["impressions"] * 100, 2)
    assert abs(calc_ctr - overall["ctr_pct"]) < 0.05, f"CTR mismatch: {calc_ctr} vs {overall['ctr_pct']}"
    aio_share = round(data["ai_overviews"]["impressions"] / overall["impressions"] * 100, 1)
    assert abs(aio_share - data["ai_overviews"]["share_of_total_impressions_pct"]) < 0.2
    return data


def print_report():
    data = load_baseline()
    ov = data["overall"]
    aio = data["ai_overviews"]
    print("=" * 74)
    print(f"HONGRUN GSC 100x GROWTH TRACKER | Property: {data['property']}")
    print(f"Baseline Date: {data['snapshot_date']}")
    print("=" * 74)
    print(
        f"Baseline Metrics -> Clicks: {ov['clicks']} | Impressions: {ov['impressions']} | "
        f"CTR: {ov['ctr_pct']}% | Avg Position: {ov['avg_position']}"
    )
    print(
        f"AI Overviews     -> Impressions: {aio['impressions']} "
        f"({aio['share_of_total_impressions_pct']}% of total impressions)"
    )
    print("\n100x Growth Milestones (Baseline Clicks = 38):")
    for m in data["milestones_100x"]:
        mult = round(m["target_clicks"] / ov["clicks"], 1)
        print(
            f"  - {m['phase']:<24} | Target Clicks: {m['target_clicks']:>5} ({mult:>5}x) | "
            f"Est. Impressions: {m['target_impressions']:>6}"
        )

    snapshots = sorted(ANALYTICS_DIR.glob("gsc_snapshot_*.json"))
    if snapshots:
        print(f"\nIngested GSC Snapshots Found ({len(snapshots)}):")
        for s in snapshots[-5:]:
            snap = json.loads(s.read_text(encoding="utf-8"))
            print(
                f"  - {s.name}: {snap['summary']['total_clicks']} clicks, "
                f"{snap['summary']['total_impressions']} imp, "
                f"non-brand clicks={snap['summary']['non_brand_clicks']}"
            )
    else:
        print("\nNo post-baseline GSC CSV snapshots ingested yet. Export Queries.csv from GSC and run --ingest-queries.")


def _parse_num(val: str) -> float:
    cleaned = val.strip().replace(",", "").replace("%", "")
    return float(cleaned) if cleaned else 0.0


def _pick_col(fieldnames, candidates):
    lowered = {f.lower(): f for f in fieldnames}
    for c in candidates:
        if c in lowered:
            return lowered[c]
    raise KeyError(f"None of {candidates} found in CSV headers: {fieldnames}")


def ingest_csv(queries_path: Path, pages_path: Path | None, date_str: str):
    baseline = load_baseline()
    rows = []
    with queries_path.open("r", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        q_col = _pick_col(reader.fieldnames, ["top queries", "query", "queries", "热门查询"])
        c_col = _pick_col(reader.fieldnames, ["clicks", "点击次数"])
        i_col = _pick_col(reader.fieldnames, ["impressions", "展示次数"])
        p_col = _pick_col(reader.fieldnames, ["position", "平均排名"])
        for r in reader:
            q = r[q_col].strip()
            clicks = int(_parse_num(r[c_col]))
            imp = int(_parse_num(r[i_col]))
            pos = _parse_num(r[p_col])
            ctr = round(clicks / imp * 100, 2) if imp else 0.0
            is_brand = any(bt in q.lower() for bt in BRAND_TERMS)
            rows.append({
                "query": q,
                "clicks": clicks,
                "impressions": imp,
                "ctr_pct": ctr,
                "position": pos,
                "is_brand": is_brand,
            })

    total_clicks = sum(r["clicks"] for r in rows)
    total_imp = sum(r["impressions"] for r in rows)
    brand_clicks = sum(r["clicks"] for r in rows if r["is_brand"])
    non_brand_clicks = sum(r["clicks"] for r in rows if not r["is_brand"])
    assert brand_clicks + non_brand_clicks == total_clicks

    striking_distance = sorted(
        [r for r in rows if 4.0 <= r["position"] <= 15.0 and r["impressions"] >= 20],
        key=lambda x: x["impressions"],
        reverse=True,
    )[:25]

    low_ctr_opportunities = sorted(
        [r for r in rows if r["impressions"] >= 50 and r["ctr_pct"] < 2.0 and r["position"] <= 10.0],
        key=lambda x: x["impressions"],
        reverse=True,
    )[:20]

    page_rows = []
    if pages_path and pages_path.exists():
        with pages_path.open("r", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            u_col = _pick_col(reader.fieldnames, ["top pages", "page", "pages", "热门网页"])
            c_col = _pick_col(reader.fieldnames, ["clicks", "点击次数"])
            i_col = _pick_col(reader.fieldnames, ["impressions", "展示次数"])
            p_col = _pick_col(reader.fieldnames, ["position", "平均排名"])
            for r in reader:
                clicks = int(_parse_num(r[c_col]))
                imp = int(_parse_num(r[i_col]))
                page_rows.append({
                    "page": r[u_col].strip(),
                    "clicks": clicks,
                    "impressions": imp,
                    "ctr_pct": round(clicks / imp * 100, 2) if imp else 0.0,
                    "position": _parse_num(r[p_col]),
                })

    snapshot = {
        "snapshot_date": date_str,
        "baseline_clicks": baseline["overall"]["clicks"],
        "summary": {
            "total_queries": len(rows),
            "total_clicks": total_clicks,
            "total_impressions": total_imp,
            "brand_clicks": brand_clicks,
            "non_brand_clicks": non_brand_clicks,
            "growth_vs_baseline_x": round(total_clicks / baseline["overall"]["clicks"], 2),
        },
        "striking_distance_pos_4_to_15": striking_distance,
        "low_ctr_meta_rewrite_candidates": low_ctr_opportunities,
        "top_pages": sorted(page_rows, key=lambda x: x["clicks"], reverse=True)[:30],
    }

    out_file = ANALYTICS_DIR / f"gsc_snapshot_{date_str}.json"
    out_file.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved snapshot to {out_file}")
    print(json.dumps(snapshot["summary"], indent=2))


def main():
    parser = argparse.ArgumentParser(description="Hongrun GSC 100x Growth Tracker")
    parser.add_argument("--report", action="store_true", help="Show baseline and 100x milestones")
    parser.add_argument("--ingest-queries", type=Path, help="GSC Queries.csv export")
    parser.add_argument("--ingest-pages", type=Path, help="Optional GSC Pages.csv export")
    parser.add_argument("--date", default=dt.date.today().isoformat(), help="Snapshot date YYYY-MM-DD")
    args = parser.parse_args()

    if args.ingest_queries:
        ingest_csv(args.ingest_queries, args.ingest_pages, args.date)
    else:
        print_report()


if __name__ == "__main__":
    main()
