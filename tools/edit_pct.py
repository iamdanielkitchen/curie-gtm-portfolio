#!/usr/bin/env python3
"""Word-level changed percent between a draft and the final text Daniel approved.

  python3 tools/edit_pct.py DRAFT.md FINAL.md
  python3 tools/edit_pct.py DRAFT.md FINAL.md --update-csv D-2026-12-14-001   # writes words_changed_pct into draft_edits.csv

Definition (SYSTEM.md section 6 / seats/email-desk.md): the body is split into
words (lowercased, punctuation stripped). difflib matches the longest common
runs; every non-matching run counts max(words deleted, words inserted).
words_changed_pct = 100 * changed / words in the DRAFT body (capped at 100).
A reorder counts as changes. Subject lines are scored separately with --subject.
Front matter, "**To:**"-style header lines, and markdown quote marks (">") are ignored.
Read-only except --update-csv.
"""
import argparse, csv, difflib, re, sys
from pathlib import Path

CSV = Path(__file__).resolve().parent.parent / "sample_data" / "draft_edits.csv"


def body(path):
    t = Path(path).read_text()
    if t.startswith("---"):
        parts = t.split("\n---", 1)
        if len(parts) == 2:
            t = parts[1].split("\n", 1)[1] if "\n" in parts[1] else ""
    out = []
    for line in t.splitlines():
        if re.match(r"^\*\*(To|Subject|Thread|Act|Wave|Why now|Days silent)", line.strip()):
            continue
        out.append(re.sub(r"^\s*>\s?", "", line))
    return "\n".join(out)


def words(text):
    return [w for w in re.sub(r"[^\w\s']", " ", text.lower()).replace("'", "").split() if w]


def pct(a, b):
    wa, wb = words(a), words(b)
    if not wa:
        return 100.0 if wb else 0.0
    sm = difflib.SequenceMatcher(None, wa, wb, autojunk=False)
    changed = sum(max(i2 - i1, j2 - j1) for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != "equal")
    return min(100.0, round(100.0 * changed / len(wa), 1)), changed, len(wa)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("draft")
    ap.add_argument("final")
    ap.add_argument("--subject", nargs=2, metavar=("DRAFT_SUBJECT", "FINAL_SUBJECT"))
    ap.add_argument("--update-csv", metavar="DRAFT_ID")
    a = ap.parse_args()
    p, changed, n = pct(body(a.draft), body(a.final))
    print("words_changed_pct=%s (changed %d of %d draft words)" % (p, changed, n))
    if a.subject:
        sp = pct(a.subject[0], a.subject[1])
        print("subject_changed_pct=%s" % sp[0])
    if a.update_csv:
        rows = list(csv.DictReader(open(CSV, newline="")))
        hit = [r for r in rows if r["draft_id"] == a.update_csv]
        if not hit:
            sys.exit("draft_id %s not in draft_edits.csv" % a.update_csv)
        hit[0]["words_changed_pct"] = str(p)
        fn = list(rows[0].keys())
        w = csv.DictWriter(open(CSV, "w", newline=""), fieldnames=fn)
        w.writeheader()
        w.writerows(rows)
        print("updated", a.update_csv)


if __name__ == "__main__":
    main()
