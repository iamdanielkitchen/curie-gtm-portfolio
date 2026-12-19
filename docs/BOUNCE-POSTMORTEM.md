# Bounce postmortem: one hard bounce, one wrong assumption

Sanitized. The company is called "an essential-oil ingredients supplier" and the address is shown as `contact14@example.com`.

## What happened

| Item | Detail |
|---|---|
| Act | A follow-up email in the third wave (sample row S14) |
| Result | Hard bounce: `550 5.4.1 Recipient address rejected: Access denied` |
| Address source | Printed on the company's own public page |
| Pre-send check | Domain had a live MX record, so the address was treated as good |
| Share of sends | 1 of 63 emails, a 1.6% bounce rate |

A `550 5.4.1` is the receiving server saying the mailbox does not accept mail. The domain was real and accepted mail, but this mailbox did not.

## Root cause

**The assumption:** an address printed by the company, on a domain with a live MX record, is a working mailbox.

**Why it failed:** MX proves the domain accepts mail. It says nothing about one mailbox. Printed addresses go stale when people leave, mailboxes are retired, or a page lists an address that forwards nowhere.

Written up as lesson **PR3**: *a printed address plus a live MX record is not a verified mailbox.*

## What changed

| Before | After |
|---|---|
| Printed address + MX = usable | Printed address + MX = "deliverable domain, mailbox not verified" |
| Source checked when the address was found | Source reopened on the day of drafting, with URL and timestamp in the draft front matter (`contact_source_url`, `contact_verified_at`) |
| No prior-bounce memory | `verify_email.py` checks metrics.csv for earlier bounces to the same address and fails on a hit |
| Bounce handled after the fact | `preflight.py` stops a batch when the bounce rate reaches 3% |
| Check result not recorded | `verify_email_result` is a required draft field that `check_draft.py` reads |

## How to see it in this repo

```
python3 verify_email.py --offline contact01@example.com contact14@example.com
```

```
contact01@example.com            OK  MX present (1) - deliverable domain, mailbox not verified
contact14@example.com            FAIL  MX present (1) - deliverable domain, mailbox not verified; PRIOR BOUNCE in metrics (S14)
```

Both addresses have a live MX record. Only the prior-bounce check separates them. The tool deliberately never reports "verified mailbox", because MX cannot prove that.

## Takeaway

A deterministic gate is worth adding when a failure shows that a human-readable signal (printed on the site, MX is live) was standing in for the thing that actually matters (this mailbox accepts mail). The lesson is recorded once, and the code enforces it on every draft after that.
