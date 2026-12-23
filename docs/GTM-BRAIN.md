# GTM Brain: Versioned Knowledge Base & Writeback Loop

Most outreach systems are static prompts or fragile spreadsheets that repeat the same mistakes across runs. The Curie GTM system runs on a **versioned knowledge base ("GTM brain")** that turns every real-world failure, ruling, and experiment into a permanent rule or deterministic Python gate.

> Everything in this document is sanitized. Company names, contact details, and private paths are omitted; the principle IDs, failure loop, and aggregate experiment counts reflect the production system.

## The 5-step operating loop

```
Retrieve  -->  Reason  -->  Simulate (pre-mortem)  -->  Gate & Act  -->  Writeback
   ^                                                                          |
   +---------------------- changelog + rule / code update --------------------+
```

1. **Retrieve:** Before any targeting, scoring, or release decision, the lead agent pulls the relevant principles, failure logs, and guardrails by ID instead of improvising from scratch.
2. **Reason:** Fit and readiness are evaluated with evidence and source URLs. Unknown answers become named research checks, never guesses.
3. **Simulate:** First-of-its-kind or irreversible moves run through a pre-mortem before execution (see [PREMORTEM-EXAMPLE.md](PREMORTEM-EXAMPLE.md)).
4. **Gate & Act:** Deterministic Python scripts enforce every checkable rule (`validate.py`, `verify_email.py`, `check_draft.py`, `preflight.py`). The inventor approves each exact message before anything leaves.
5. **Writeback:** Every bounce, decline, rubric change, or CRM conflict is logged in a structured failure/lesson file and appended to `CHANGELOG.md` with the IDs it touched.

## Sanitized principle & failure index

| ID | Category | Rule | Enforced by |
|---|---|---|---|
| `P-SCORE-01` | Scoring | **Never blend fit and readiness.** Fit is derived from 3 yes/no/unknown questions (Bucket A / B / C); readiness is a separate dated 90-day signal used only as a tiebreak inside a bucket. | `tools/validate.py` |
| `P-SCORE-05` | Eval hygiene | **Version the rubric and pin it with tests.** Every rubric change must pass the 22-row golden regression set; vacuous rows (absent companies) are disclosed explicitly, never counted as proof. | `tools/validate.py` + `fit-golden.csv` |
| `P-CRM-01` | Data integrity | **One writer for the record.** Agents propose; the lead commits. The CRM reconciler is strictly read-only and idempotent—it flags disagreements without mutating Linear. | `build_metrics.py` |
| `P-DEL-06` | Deliverability | **Match mailbox strategy to volume.** At under 10 targeted one-to-one sends per day, an established personal mailbox preserves threading and deliverability; at SaaS scale (hundreds/week), isolate dedicated secondary domains with warm-up and rotation. | Release plan & `preflight.py` |
| `P-MET-02` | Experimentation | **Respect sample size.** Never call an A/B winner under 20 sends per arm (and recognize that true statistical significance at low reply rates requires ~550/arm). Use small waves for directional learning, changing one variable at a time. | `metrics.csv` arm tagging |
| `PR3` | Contact hygiene | **Printed email + live MX is not a verified mailbox.** A published company address on a domain with live MX records can still hard-bounce (`550 5.4.1`). | `verify_email.py` |
| `F-09` | Failure log | **Hard bounce from unverified published address.** Logged after a `550 5.4.1` rejection on an address pulled directly from a company website with live MX. Triggered `PR3` and the prior-bounce gate. | `docs/BOUNCE-POSTMORTEM.md` |

## Concrete proof: `F-09 -> PR3 -> verify_email.py`

A single production hard bounce (`550 5.4.1 Recipient address rejected: Access denied`, 1 of 63 emails = **1.6%** bounce rate) drove a full writeback cycle:

1. **Incident (`F-09`):** An address printed on a target company's public website passed syntax and DNS MX checks, then hard-bounced on delivery.
2. **Lesson (`PR3`):** Recorded in the brain that *printed address + live MX != verified mailbox*, and updated the contact-verification checklist.
3. **Permanent code gate (`verify_email.py`):** Added automatic prior-bounce detection against `metrics.csv` and explicit "mailbox not verified" warnings so the same address or assumption can never slip through a future release.

See the full writeup in [BOUNCE-POSTMORTEM.md](BOUNCE-POSTMORTEM.md).

## Tagged experiment arms (production record)

Every logged outreach act in production carries `fit_bucket`, `segment`, `touch_type`, and `experiment_arm`:

| Experiment arm | Logged acts | Notes |
|---|---:|---|
| `E1-A` | 20 | First structured hook variant (1 human reply, decline) |
| `E1-B` | 20 | Second structured hook variant (0 human replies) |
| `pre-E1` | 33 | Early exploratory outreach before structured arm tagging (1 human reply, decline) |
| `FU1` | 7 | First follow-up wave on released threads |
| **Total** | **80** | **63 emails, 54 companies, 1.6% bounce, 0% complaints, 0 CRM conflicts** |

**Discipline (`P-MET-02` / `PR6`):** With 20 sends per arm and 2 declines total, `E1-A` vs. `E1-B` is inconclusive—not a winner. The next wave changes one hook variable at a time on released Bucket A accounts rather than declaring a false win.

## Stack accuracy note

- **Enrichment:** **Clay** sourced **26 verified work emails** in production. Apollo's free tier blocked enrichment (**0 Apollo credits spent**).
- **CRM:** **Linear** tracks account states (`To reach`, `Waiting`, `Replied`, `Closed · no`), reconciled read-only by `build_metrics.py` (**52 conflicts -> 0**).
- **Guardrails & Eval:** Pure Python standard library (`tools/check_draft.py`, `tools/validate.py`, `verify_email.py`, `preflight.py`, `build_metrics.py`).
