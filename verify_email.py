#!/usr/bin/env python3
"""Pre-send address checks (sanitized portfolio edition).

  python3 verify_email.py contact01@example.com [more addresses] [--offline]

Checks: syntax, role-address flag (info@, sales@ ...), MX presence, and prior
bounces in sample_data/metrics.csv. MX is read from sample_data/mx_sample.json
with --offline, otherwise from public DNS-over-HTTPS.

A live MX record is NOT a verified mailbox: a domain can accept mail for the
domain and still reject one address (see docs/BOUNCE-POSTMORTEM.md). The result
is therefore "deliverable domain", never "verified mailbox".
Never sends mail. Exit 0 = no hard failure, 1 = syntax failure, no MX, or prior bounce.
"""
import csv, json, re, sys, argparse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SD = ROOT / "sample_data"
ROLE = {"info", "sales", "support", "contact", "hello", "admin", "office", "marketing",
        "partnerships", "press", "help", "team", "orders", "wholesale"}
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def lookup_mx(domain, offline):
    if offline:
        table = json.loads((SD / "mx_sample.json").read_text())
        return table.get(domain, [])
    try:
        with urllib.request.urlopen("https://dns.google/resolve?name=%s&type=MX" % domain, timeout=10) as r:
            return [a["data"] for a in json.load(r).get("Answer", []) if a.get("type") == 15]
    except Exception as e:  # network unavailable
        return ["lookup failed: %s" % e]


def prior_bounces(email):
    with open(SD / "metrics.csv", newline="") as f:
        return [r["act_id"] for r in csv.DictReader(f)
                if r["address_or_handle"].lower() == email.lower() and "bounce" in r["outcome"].lower()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("emails", nargs="+")
    ap.add_argument("--offline", action="store_true")
    a = ap.parse_args()
    worst = 0
    for e in a.emails:
        res = []
        ok = True
        if not EMAIL_RE.match(e):
            res.append("syntax FAIL"); ok = False
        else:
            local, domain = e.lower().split("@", 1)
            if local in ROLE:
                res.append("role address (lower reply odds)")
            mx = lookup_mx(domain, a.offline)
            if mx and not str(mx[0]).startswith("lookup failed"):
                res.append("MX present (%d) - deliverable domain, mailbox not verified" % len(mx))
            else:
                res.append("no MX found"); ok = False
        pb = prior_bounces(e)
        if pb:
            res.append("PRIOR BOUNCE in metrics (%s)" % ", ".join(pb)); ok = False
        print("%-32s %s  %s" % (e, "OK" if ok else "FAIL", "; ".join(res)))
        worst = max(worst, 0 if ok else 1)
    return worst


if __name__ == "__main__":
    sys.exit(main())
