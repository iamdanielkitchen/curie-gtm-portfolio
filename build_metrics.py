#!/usr/bin/env python3
"""Funnel metrics + idempotent CRM reconciler (sanitized portfolio edition).

  python3 build_metrics.py                                   # uses sample_data/
  python3 build_metrics.py --linear sample_data/snapshots/linear_sample_fixed.json

Inputs (read-only): sample_data/metrics.csv (one row per act) and a Linear snapshot JSON.
Outputs: out/metrics_summary.csv and out/traceability.md.
The reconciler compares the act log with the CRM snapshot and lists every disagreement.
It never edits either source, so running it twice gives the same result (idempotent).
Acts with a blank card ID are matched by person + company and listed separately.
"""
import csv, json, argparse, sys
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent
SD = ROOT / "sample_data"


def cls(o):
    o = (o or "").strip().lower()
    if o.startswith("decline"):
        return "no"
    if "bounce" in o:
        return "bounce"
    if o.startswith("auto-reply"):
        return "ooo"
    if o.startswith("canned"):
        return "canned"
    return "none"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--metrics", default=str(SD / "metrics.csv"))
    ap.add_argument("--linear", default=str(SD / "snapshots" / "linear_sample.json"))
    ap.add_argument("--out", default=str(ROOT / "out"))
    a = ap.parse_args()
    rows = list(csv.DictReader(open(a.metrics, newline="")))
    lin = json.load(open(a.linear))["issues"]
    by_id = {i["id"]: i for i in lin}

    blank, fallback, unresolved = [], [], []
    for r in rows:
        r["_card"] = r["linear_card"].strip()
        if r["_card"]:
            continue
        blank.append(r["act_id"])
        hits = [i["id"] for i in lin if r["person"].split()[-1].lower() in i["title"].lower()
                and r["company"].split()[0].lower() in i["title"].lower()]
        if len(hits) == 1:
            r["_card"] = hits[0]; fallback.append(r["act_id"] + "->" + hits[0])
        else:
            unresolved.append(r["act_id"])

    emails = [r for r in rows if r["channel"] == "email"]
    bounces = [r for r in emails if cls(r["outcome"]) == "bounce"]
    comps = sorted({r["company"] for r in rows})
    replied = sorted({r["company"] for r in rows if cls(r["outcome"]) == "no"})
    cards = sorted({r["_card"] for r in rows if r["_card"]})
    pct = lambda n, d: round(100.0 * n / d, 1) if d else 0.0
    summary = [
        ("acts", len(rows)), ("email_sends", len(emails)), ("companies_contacted", len(comps)),
        ("cards_with_acts", len(cards)), ("companies_human_replied", len(replied)),
        ("reply_pct", pct(len(replied), len(comps))), ("bounces", len(bounces)),
        ("bounce_pct", pct(len(bounces), len(emails))), ("complaints", 0),
    ]
    for dim in ("fit_bucket", "segment", "touch_type", "experiment_arm", "channel"):
        for v, n in sorted(Counter(r[dim] for r in rows).items()):
            summary.append((dim + ":" + v, n))

    conflicts = []
    last = {}
    for r in rows:
        if r["_card"]:
            last[r["_card"]] = max(last.get(r["_card"], r["date_et"]), r["date_et"])
    for c in cards:
        i = by_id.get(c)
        if not i:
            conflicts.append(c + ": in metrics but not in the CRM snapshot"); continue
        if i["status"] in ("To reach", "Not yet"):
            conflicts.append("%s (%s): has acts but CRM state is %s" % (c, i["title"], i["status"]))
        if "overdue" in i.get("labels", []) and i.get("dueDate") and i["dueDate"] < last[c]:
            conflicts.append("%s (%s): last act %s but CRM due date %s is earlier and labeled overdue" % (c, i["title"], last[c], i["dueDate"]))
    for i in lin:
        if i["status"] in ("Waiting", "Replied", "Talking") and i["id"] not in cards:
            conflicts.append("%s (%s): CRM %s but no act in metrics" % (i["id"], i["title"], i["status"]))
    for r in rows:
        c = r["_card"]
        if cls(r["outcome"]) == "no" and c in by_id and not by_id[c]["status"].startswith("Closed"):
            conflicts.append("%s (%s): decline in metrics (%s) but CRM state is %s" % (c, r["company"], r["act_id"], by_id[c]["status"]))
    conflicts = list(dict.fromkeys(conflicts))
    summary.append(("crm_sync_conflicts", len(conflicts)))

    out = Path(a.out); out.mkdir(exist_ok=True)
    with open(out / "metrics_summary.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["metric", "value"]); w.writerows(summary)
    T = ["# Traceability (sample data)", "",
         "- metrics: %s (%d acts)" % (Path(a.metrics).name, len(rows)),
         "- CRM snapshot: %s (%d cards)" % (Path(a.linear).name, len(lin)), "",
         "## Funnel", "", "| metric | value |", "|---|---|"]
    T += ["| %s | %s |" % (k, v) for k, v in summary if ":" not in k]
    T += ["", "## Breakdowns", ""] + ["- %s = %s" % (k, v) for k, v in summary if ":" in k]
    T += ["", "## Card links for acts with a blank card ID",
          "- blank: %d (%s)" % (len(blank), " ".join(blank) or "none"),
          "- linked by person + company fallback: %d (%s)" % (len(fallback), ", ".join(fallback) or "none"),
          "- unresolved: %s" % (" ".join(unresolved) or "none"), "",
          "## Conflicts between sources"]
    T += ["- " + c for c in conflicts] or ["- none found"]
    (out / "traceability.md").write_text("\n".join(T) + "\n")
    for k, v in summary:
        if ":" not in k:
            print("%-26s %s" % (k, v))
    print("conflicts: %d" % len(conflicts))
    for c in conflicts:
        print("  -", c)
    print("wrote out/metrics_summary.csv and out/traceability.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
