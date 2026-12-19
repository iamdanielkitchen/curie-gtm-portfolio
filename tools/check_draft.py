#!/usr/bin/env python3
"""Mechanical review of one outreach draft (sanitized portfolio edition).

  python3 tools/check_draft.py sample_data/drafts/draft_pass.md

Read-only checks: required front matter; release row exists in sample_data/released.csv;
fit-v2 bucket gate (A, or B with its check cleared); contact source reopened on the day of
drafting; per-answer URLs; word count; all 17 checklist boxes ticked; copy bans
(tools/word_bans.json); postal address + opt-out line; 'essential oils' said plainly;
repeat-recipient warning from sample_data/metrics.csv.
It does not judge tone or whether the hook fits the company: that is the lead's reading,
and Daniel approves every exact message before anything is sent.
Exit 0 = mechanical PASS, 1 = FAIL.
"""
import csv, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import preflight as P  # noqa: E402

REQ = ["draft_id", "release_id", "company", "person", "role", "to", "subject", "wave", "order_in_wave", "touch",
       "bucket", "check_cleared", "rubric_version", "contact_source_url", "contact_verified_at", "contact_basis",
       "verify_email_result", "q1_url", "q2_url", "q3_url", "intake_policy_checked_at", "word_count",
       "drafted_by", "drafted_at", "status"]


def main(path):
    fm, body = P.split_draft(path)
    text = Path(path).read_text()
    fails, warns = [], []
    F = fails.append
    for k in REQ:
        if not fm.get(k):
            F("front matter: missing %s" % k)
    if not body:
        F("body: no '## Body' section")
    chk = re.search(r"##\s*Checklist\s*\n(.*?)(?:\n##\s|\Z)", text, re.S)
    boxes = chk.group(1) if chk else ""
    if boxes.count("- [x]") < 17 or "- [ ]" in boxes:
        F("checklist: need all 17 boxes ticked (found %d ticked, %d open)" % (boxes.count("- [x]"), boxes.count("- [ ]")))
    rel = [r for r in csv.DictReader(open(ROOT / "sample_data" / "released.csv", newline="")) if r["release_id"] == fm.get("release_id")]
    if not rel:
        F("release: %s not in sample_data/released.csv (a draft may exist only for a released company)" % fm.get("release_id"))
    else:
        r = rel[0]
        if r["company"].strip().lower() != fm.get("company", "").strip().lower():
            F("release: company differs from released.csv (%s)" % r["company"])
        if not r.get("intake_policy_url", "").startswith("http"):
            F("release: released row has no intake_policy_url")
    fails.extend(P.bucket_gate(fm.get("company", ""), P.load_sort()))
    if fm.get("contact_verified_at", "")[:10] != fm.get("drafted_at", "")[:10]:
        F("contact: verified %r is not the day of drafting %r (reopen the source)" % (fm.get("contact_verified_at"), fm.get("drafted_at")))
    for k in ("contact_source_url", "q1_url", "q2_url", "q3_url"):
        if fm.get(k) and not fm[k].startswith("http"):
            F("%s must be a URL" % k)
    if re.search(r"linkedin|zoominfo", " ".join(fm.values()), re.I):
        F("sources: excluded data source")
    if fm.get("word_count", "").isdigit():
        n = len(re.findall(r"\S+", body))
        if abs(n - int(fm["word_count"])) > 2:
            F("word_count says %s, body has %d" % (fm["word_count"], n))
    fails.extend(P.lint_copy(fm.get("subject", ""), body, P.load_bans()))
    fails.extend(P.canspam_block(body))
    if "essential oil" not in (body + " " + fm.get("subject", "")).lower():
        F("copy: say 'essential oils' plainly")
    prior = [m for m in csv.DictReader(open(ROOT / "sample_data" / "metrics.csv", newline=""))
             if fm.get("to", "").lower() and fm["to"].lower() == m.get("address_or_handle", "").lower()]
    if prior:
        warns.append("repeat recipient: %d prior act(s) to this address (%s); OK only for a released follow-up" % (len(prior), ", ".join(x["act_id"] for x in prior)))
    print("check_draft %s  company=%s" % (Path(path).name, fm.get("company")))
    for x in fails:
        print("  FAIL", x)
    for x in warns:
        print("  WARN", x)
    print("MECHANICAL", "FAIL" if fails else "PASS", "(%d fail, %d warn; tone and hook still need the lead's read)" % (len(fails), len(warns)))
    return 1 if fails else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
