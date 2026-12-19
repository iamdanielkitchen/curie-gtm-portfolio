#!/usr/bin/env python3
"""Record validator + golden regression set (sanitized portfolio edition).

  python3 tools/validate.py            # default: record integrity
  python3 tools/validate.py --strict   # release gate for sample_data/released.csv

Checks sample_data/abc_sort.csv, queue.csv, released.csv and metrics.csv:
required columns, allowed values, bucket derived from the three fit questions,
evidence for every yes/no, B releasable only with a cleared check, no live
follow-up in C, queue/sort agreement, one person per company per wave,
named competitors split across waves, release rows complete, cadence cap
(3 touches per company). Then runs the 22-row golden set and reports rows that
pass only because the company is absent (vacuous).
Read-only. Exit 0 = no errors, 1 = errors.
"""
import csv, re, sys, argparse
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import preflight as P  # noqa: E402

SD = ROOT / "sample_data"
ANS = {"yes", "no", "unknown", "not assessed"}
LIVE_FU = {"survives", "survives (on hold)"}
SORT_REQ = ["company", "bucket", "q1", "q1_evidence", "q2", "q2_evidence", "q3", "q3_evidence", "reason",
            "evidence_url", "followup_status", "rubric_version", "check_cleared"]
REL_REQ = ["release_id", "company", "bucket", "intake_policy_url", "person", "readiness_signal_type", "wave", "touch"]


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def derive(q1, q2, q3):
    if "no" in (q1, q2):
        return "C"
    if (q1, q2, q3) == ("yes", "yes", "yes"):
        return "A"
    return "B"


def load(p):
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    errors, warns = [], []
    E = lambda code, row, msg: errors.append((code, row, msg))
    sort = load(SD / "abc_sort.csv")
    queue = load(SD / "queue.csv")
    rel = load(SD / "released.csv")
    mets = load(SD / "metrics.csv")

    for c in SORT_REQ:
        if c not in sort[0]:
            E("S0-column", "-", "missing column " + c)
    for n, k in Counter(norm(r["company"]) for r in sort).items():
        if k > 1:
            E("S1-duplicate", n, "company appears %d times" % k)
    for r in sort:
        c = r["company"]
        for f in SORT_REQ:
            if not (r.get(f) or "").strip():
                E("S2-required", c, "empty " + f)
        for q in ("q1", "q2", "q3"):
            if r[q] not in ANS:
                E("S3-allowed", c, "%s=%r" % (q, r[q]))
        d = derive(r["q1"], r["q2"], r["q3"])
        if r["bucket"] != d:
            E("R1-derived", c, "bucket %s but answers derive %s" % (r["bucket"], d))
        for q in ("q1", "q2", "q3"):
            if r[q] in ("yes", "no") and (not r[q + "_evidence"].strip() or r[q + "_evidence"].lower().startswith("not assessed")):
                E("R2-evidence", c, "%s=%s with no evidence" % (q, r[q]))
        if r["bucket"] == "B" and not r.get("check_needed", "").strip():
            E("R3-check", c, "B row has no named check")
        if r["bucket"] == "C" and r["followup_status"] in LIVE_FU:
            E("R4-c-live", c, "C company has a live follow-up")
        if r["bucket"] == "B" and r["followup_status"] == "survives" and r["check_cleared"] != "yes":
            E("R5-b-survives", c, "B marked survives before its check")
    by_n = {q["queue_n"]: q for q in queue}
    for r in sort:
        q = by_n.get(r["queue_n"])
        if q and q["abc"] != r["bucket"]:
            E("Q2-queue-mismatch", r["company"], "queue abc=%s, sort=%s" % (q["abc"], r["bucket"]))

    sort_by = {norm(r["company"]): r for r in sort}
    wave_person = Counter((x["wave"], norm(x["company"])) for x in rel)
    wave_lit = {}
    for x in rel:
        c = x["company"]
        for f in REL_REQ:
            if not (x.get(f) or "").strip():
                E("R11-released", c, "empty " + f)
        s = sort_by.get(norm(c))
        if not s:
            E("R11-released", c, "not in sort"); continue
        if x["bucket"] != s["bucket"]:
            E("R11-released", c, "release bucket %s != sort %s" % (x["bucket"], s["bucket"]))
        if s["bucket"] == "C" or (s["bucket"] == "B" and not (s["check_cleared"] == "yes" and x.get("check_cleared") == "yes")):
            E("R11-released", c, "bucket %s is not releasable" % s["bucket"])
        if not x["intake_policy_url"].startswith("http"):
            E("R11-released", c, "intake policy not recorded")
        if x["readiness_signal_type"] != "none found" and not x.get("readiness_url", "").startswith("http"):
            E("R11-released", c, "readiness signal has no URL")
        mine = [m for m in mets if norm(m["company"]) == norm(c)]
        if len(mine) >= 3:
            E("R13-cadence", c, "%d acts already on record (cap 3 touches per company)" % len(mine))
        if x.get("litigant", "").lower() == "yes":
            wave_lit.setdefault(x["wave"], []).append(c)
    for (wv, c), k in wave_person.items():
        if k > 1:
            E("R7-one-per-company", c, "%d people released in wave %s" % (k, wv))
    for wv, cs in wave_lit.items():
        if len(cs) > 1:
            E("R8-litigants", wv, "competitors released in one wave: " + ", ".join(cs))
    if a.strict:
        for x in rel:
            s = sort_by.get(norm(x["company"]))
            if s:
                for q in ("q1", "q2", "q3"):
                    if s[q] in ("yes", "no") and not s["evidence_url"].startswith("http"):
                        E("R11-strict", x["company"], q + " has no URL")

    # golden set
    gold = load(SD / "fit-golden.csv")
    bans = P.load_bans()
    gres = []
    def find(subject):
        k = norm(subject)
        return next((r for n, r in sort_by.items() if n == k or k in n or n in k), None)
    for g in gold:
        ok, note, vac = True, "", False
        if g["kind"] == "company":
            r = find(g["subject"]); e = g["expect"]
            if e.startswith("bucket="):
                ok = bool(r) and r["bucket"] == e.split("=")[1]
            elif e.startswith("bucket_in="):
                ok = bool(r) and r["bucket"] in e.split("=")[1].split("|")
            elif e.startswith("absent_or="):
                ok = r is None or r["bucket"] == e.split("=")[1]
                vac = r is None
            note = "found " + (r["bucket"] if r else "absent")
        else:
            chk, bad = g["expect"], []
            if chk == "patent_pending_ok":
                if P.lint_copy("x", "Curie, which is patent pending, runs a piezo disk.", bans):
                    bad.append("'patent pending' blocked")
                if not P.lint_copy("x", "We will file a provis" + "ional patent.", bans):
                    bad.append("'early patent filing wording' not blocked")
            if chk == "video_only" and not P.lint_copy("x", "I can show you the unit in person.", bans):
                bad.append("in-person demo offer not blocked")
            if chk == "no_any_oil" and not P.lint_copy("x", "Curie runs any oil.", bans):
                bad.append("'any oil' pitch not blocked")
            for r in sort:
                q1, q2, b = r["q1"], r["q2"], r["bucket"]
                if chk == "c_requires_question_no" and b == "C" and "no" not in (q1, q2):
                    bad.append(r["company"])
                if chk == "a_requires_all_yes" and b == "A" and (q1, q2, r["q3"]) != ("yes",) * 3:
                    bad.append(r["company"])
                if chk == "q2_no_is_c" and q2 == "no" and b != "C":
                    bad.append(r["company"])
                if chk == "c_needs_evidenced_no" and b == "C" and not [q for q in ("q1", "q2") if r[q] == "no" and r[q + "_evidence"].strip()]:
                    bad.append(r["company"])
                if chk == "no_cap_reason" and re.search(r"\bcap\b", r["reason"], re.I):
                    bad.append(r["company"])
                if chk == "no_nozzle_only_c" and b == "C" and re.search(r"nozzle|piezo", r["reason"], re.I):
                    bad.append(r["company"])
                if chk == "no_contact_in_c" and b == "C" and r["followup_status"] in LIVE_FU:
                    bad.append(r["company"])
            if chk == "litigants_split":
                bad = [e[1] for e in errors if e[0] == "R8-litigants"]
            if chk == "one_per_company_wave":
                bad = [e[1] for e in errors if e[0] == "R7-one-per-company"]
            ok = not bad
            note = ("violations: " + "; ".join(bad[:5])) if bad else "0 violations"
        gres.append((g["id"], ok, vac, note))
        if not ok:
            E("G-golden", g["id"], g["subject"] + " -> " + note)

    print("validate.py  mode=%s" % ("strict" if a.strict else "default"))
    print("rows %d | queue %d | released %d | buckets %s" % (len(sort), len(queue), len(rel), dict(Counter(r["bucket"] for r in sort))))
    for code, row, msg in errors:
        print("  ERROR [%s] %s: %s" % (code, row, msg))
    print("ERRORS %d" % len(errors))
    gp = sum(1 for g in gres if g[1]); gv = sum(1 for g in gres if g[2])
    print("GOLDEN %d/%d pass (%d vacuous: company absent from the sort, so the test proves nothing)" % (gp, len(gres), gv))
    for gid, ok, vac, note in gres:
        print("  %s %s%s  %s" % (gid, "pass" if ok else "FAIL", " (vacuous)" if vac else "", note))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
