#!/usr/bin/env python3
"""Deterministic pre-flight gate (sanitized portfolio edition).

Shared rules used by tools/check_draft.py and tools/validate.py:
  - norm_name / bucket_gate : fit-v2 bucket gate (A, or B with its check cleared; C never)
  - lint_copy               : copy bans from tools/word_bans.json
  - canspam_block           : postal address + opt-out line (guardrail 2)
  - send_window_check       : Tue-Thu, 9-11 AM recipient time
  - bounce_stats            : cumulative email bounce rate, stop line 3%

  python3 preflight.py sample_data/drafts/draft_pass.md [more drafts] [--planned-send "2027-01-05 10:00"]

Read-only. Exit 0 = PASS, 1 = FAIL.
"""
import csv, json, re, sys, argparse, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SORT_PATH = ROOT / "sample_data" / "abc_sort.csv"
BANS_PATH = ROOT / "tools" / "word_bans.json"
METRICS_PATH = ROOT / "sample_data" / "metrics.csv"
BOUNCE_STOP = 0.03

LEGAL = {"inc", "llc", "ltd", "co", "company", "corp", "the", "group", "of", "and"}


def norm_name(s):
    s = (s or "").lower().replace("&", " and ").replace("/", " ")
    return " ".join(t for t in re.sub(r"[^a-z0-9]+", " ", s).split() if t not in LEGAL)


def load_sort(path=SORT_PATH):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def bucket_gate(company, sort_rows):
    """PASS only for bucket A, or B whose check is cleared with a URL."""
    nc = norm_name(company)
    best = next((r for r in sort_rows if norm_name(r["company"]) == nc), None)
    if best is None:
        return [f"bucket: {company} is not in the fit-v2 sort (unknown goes to research)"]
    b = best["bucket"]
    if b == "A":
        return []
    if b == "C":
        return [f"bucket: {best['company']} is C ({best.get('reason', '')[:80]}); no contact"]
    if b == "B":
        if best.get("check_cleared", "").strip().lower() == "yes" and re.search(r"https?://", best.get("check_cleared_evidence", "")):
            return []
        return [f"bucket: {best['company']} is B and its check is not cleared (check: {best.get('check_needed', '')[:80]})"]
    return [f"bucket: invalid bucket {b!r}"]


def load_bans(path=BANS_PATH):
    return json.loads(Path(path).read_text())


def lint_copy(subject, body, bans):
    text = f"{subject}\n{body}"
    for allow in bans.get("allow_substrings", []):
        text = re.sub(re.escape(allow), " ", text, flags=re.I)
    fails = []
    for pat in bans.get("fail_patterns", []) + bans.get("opposite_framing_patterns", []):
        m = re.search(pat["regex"], text, re.I)
        if m:
            fails.append(f"copy:{pat['id']} ({m.group(0)})")
    return fails


def canspam_block(body):
    out = []
    t = body or ""
    if not re.search(r"opt[- ]?out|unsubscribe|(?:reply|write|let me know)[^\n]{0,60}\b(?:stop|remove|won't follow up|will not follow up)\b|won't follow up|will not follow up", t, re.I):
        out.append("canspam: no opt-out line (guardrail 2)")
    has_zip = re.search(r"\b[A-Z]{2}\s+\d{5}(?:-\d{4})?\b", t)
    has_street = re.search(r"\b\d{1,6}\s+[A-Za-z0-9][^\n]{2,60}|P\.?\s?O\.?\s+Box\s+\d+", t)
    if not (has_zip and has_street):
        out.append("canspam: no valid physical postal address in the signature (guardrail 2)")
    return out


def send_window_check(when):
    if when is None:
        return True, "no planned send time given"
    ok = when.weekday() in (1, 2, 3) and 9 <= when.hour < 11
    return ok, f"{when:%a %Y-%m-%d %H:%M} recipient time: " + ("inside Tue-Thu 9-11 AM" if ok else "outside Tue-Thu 9-11 AM")


def bounce_stats(path=METRICS_PATH):
    with open(path, newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["channel"] == "email"]
    b = sum(1 for r in rows if "bounce" in r["outcome"].lower())
    return {"emails": len(rows), "bounces": b, "rate": (b / len(rows)) if rows else 0.0}


def split_draft(path):
    t = Path(path).read_text()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", t, re.S)
    fm = {}
    rest = t
    if m:
        for line in m.group(1).splitlines():
            k, _, v = line.partition(":")
            if _:
                fm[k.strip()] = v.split("#")[0].strip()
        rest = m.group(2)
    bm = re.search(r"##\s*Body\s*\n(.*?)(?:\n##\s|\Z)", rest, re.S)
    body = re.sub(r"^\s*>\s?", "", bm.group(1), flags=re.M).strip() if bm else ""
    return fm, body


def main():
    ap = argparse.ArgumentParser(description="pre-flight gate for drafts")
    ap.add_argument("drafts", nargs="+")
    ap.add_argument("--planned-send", help="YYYY-MM-DD HH:MM recipient time")
    a = ap.parse_args()
    sort, bans = load_sort(), load_bans()
    when = dt.datetime.strptime(a.planned_send, "%Y-%m-%d %H:%M") if a.planned_send else None
    wok, wmsg = send_window_check(when)
    bs = bounce_stats()
    worst = 0
    for d in a.drafts:
        fm, body = split_draft(d)
        fails = bucket_gate(fm.get("company", ""), sort) + lint_copy(fm.get("subject", ""), body, bans) + canspam_block(body)
        if not wok:
            fails.append("send window: " + wmsg)
        if bs["rate"] >= BOUNCE_STOP:
            fails.append(f"bounce: cumulative {bs['rate']:.1%} >= 3% stop line")
        print(f"PREFLIGHT  {Path(d).name}  ->  {'FAIL' if fails else 'PASS'}")
        for x in fails:
            print("  FAIL", x)
        print(f"  info  send window: {wmsg}; bounces {bs['bounces']}/{bs['emails']} = {bs['rate']:.1%}")
        worst = max(worst, 1 if fails else 0)
    return worst


if __name__ == "__main__":
    sys.exit(main())
