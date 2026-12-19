# Architecture

Sanitized description of the Curie GTM system. Names of companies and people in examples are invented.

## 1. The 11-stage pipeline

```mermaid
flowchart LR
  U[1 Universe] -->|G1 US, deduped, parent known| F[2 Fit: 3 questions]
  F -->|G2 bucket A or B, evidence per answer| R[3 Readiness]
  F -->|C| X[Parked: no contact]
  R -->|G3 dated signal or 'none found'| I[4 Intake policy]
  I -->|G4 policy read; route allowed| P[5 Person]
  I -->|formal-only route| H[Held for owner]
  P -->|G5 one person, litigants split| V[6 Verify contact]
  V -->|G6 source reopened today| D[7 Draft]
  D -->|G7 message checklist 100%| A[8 Owner approves exact text]
  A -->|G8 explicit yes| S[9 Owner sends]
  S --> L[10 Log outcome]
  L --> W[11 Write back]
  W -.rubric or rule change.-> F
```

| # | Stage | Output | Pass gate | On fail |
|---|---|---|---|---|
| 1 | Universe | Candidate row with parent, country, source URL | US; not a duplicate or same parent as a live row | Held or dropped |
| 2 | Fit (fit-v2) | Three answers with evidence; bucket **derived** | Bucket equals the derived value; every yes/no has a source | C is parked; unknown gets one named check |
| 3 | Readiness | Dated signal or "none found" | Signal typed and dated | Research |
| 4 | Intake policy | Policy URL, quoted rule, allowed route | Policy read this cycle; route allowed | Held for the owner |
| 5 | Person | One named person per company | One person per company per wave; competitors split across waves | Re-pick |
| 6 | Verify contact | Address, source URL, timestamp, check result | Source reopened on drafting day; no prior bounce | Back to stage 5 |
| 7 | Draft | Draft with front matter and checklist | `check_draft.py` passes | Redraft |
| 8 | Approval | Owner sees the exact text | Explicit yes on that exact message | Edit or drop |
| 9 | Send | Owner sends by hand | Inside the send window | Wait |
| 10 | Log | Act row in metrics.csv | Every send and reply logged | Incident |
| 11 | Write back | Lesson, rule change, changelog line | Evidence cited | n/a |

Stages run **by hand first (P-ITR-01)**. A stage is automated only after it has been run by hand end to end with stable results. Sending and approval are never automated.

## 2. Fit v2 vs. readiness (P-SCORE-01)

Fit answers one question: does this company sell what Curie serves? It uses three answers:

| Question | Meaning |
|---|---|
| Q1 | Sells natural fragrance to consumers |
| Q2 | Delivers it through a device or refill |
| Q3 | Showed an advancement in 2024 to 2026 |

| Bucket | Rule | Action |
|---|---|---|
| A | Q1, Q2 and Q3 all yes | Eligible |
| B | Not C, and not all yes (an unknown remains) | Eligible only after the named check is cleared |
| C | Q1 or Q2 is no | Parked, no contact |

```python
def derive(q1, q2, q3):
    if "no" in (q1, q2): return "C"
    if (q1, q2, q3) == ("yes", "yes", "yes"): return "A"
    return "B"
```

**Readiness** is kept in a separate column: a dated signal such as a launch, funding round, hire or new device line, or "none found". It changes the order **inside** a bucket. It never changes the bucket and is never added to fit to make one score. `validate.py` recomputes every bucket from the three answers and flags any bucket that was typed by hand.

## 3. Deterministic pre-flight guardrails

The LLM drafts. Code checks. Each check is a plain function with a fixed result:

| Check | Where | What fails it |
|---|---|---|
| Release row exists | `check_draft.py` | Draft's release ID is not in `released.csv` |
| Bucket gate | `preflight.bucket_gate` | C, or B without a cleared check |
| Contact freshness | `check_draft.py` | Source not verified on drafting day |
| Copy bans | `preflight.lint_copy` + `tools/word_bans.json` | Unapproved product descriptors, health or "wellness" claims, prices, any-oil pitch, in-person demo offers, patent wording beyond "patent pending", deal structures other than an outright sale |
| Plain product words | `check_draft.py` | Body does not say "essential oils" |
| CAN-SPAM block | `preflight.canspam_block` | Missing postal address or opt-out line |
| Word count | `check_draft.py` | Declared count differs from the body by more than 2 |
| Checklist | `check_draft.py` | Any of 17 boxes unticked |
| Repeat recipient | `check_draft.py` | Warning: address already has acts in metrics.csv |
| Send window | `preflight.send_window_check` | Outside Tuesday to Thursday, 9 to 11 |
| Bounce stop | `preflight.bounce_stats` | Bounce rate at or above 3% |
| Address checks | `verify_email.py` | Bad syntax, no MX, prior bounce |

Exit codes are stable: 0 means pass and 1 means fail, so the checks can sit in a script or CI step.

## 4. Idempotent CRM reconciler

`build_metrics.py` reads `metrics.csv` (the act log) and a read-only CRM snapshot (Linear). It writes a summary and a traceability report. It never writes to the CRM, so running it twice gives the same result.

- **Join key:** the act's card ID. If the ID is blank, it falls back to an exact person + company match and links only when exactly one card matches. Unresolved blanks are listed, not counted as conflicts.
- **Conflict checks:**

| Check | Flags when |
|---|---|
| Missing card | Linked card is not in the snapshot |
| Stale state | Card has acts but sits in "To reach" or "Not yet" |
| Stale due date | Card labeled overdue has a due date earlier than the last act |
| Orphan state | Card is Waiting, Replied or Talking with no linked act |
| Decline | A decline is logged but the card is not Closed |

In production, filling 39 blank card IDs and fixing 13 cards took the conflict count from 52 to 1, and closing the last declined card took it to 0. All 52 started as record-keeping gaps, not lost outreach.

## 5. Pre-mortem loop

Before any first-of-its-kind or externally visible step, the plan is imagined to have failed three weeks later. Each failure mode gets a likelihood, impact, evidence that it is real today, and a mitigation written as a gate or check. Persona red-teams then read the planned message as the recipient would. See [docs/PREMORTEM-EXAMPLE.md](docs/PREMORTEM-EXAMPLE.md).

## 6. Writeback loop

Stage 11 turns outcomes into durable rules. A bounce, a decline reason or a failed check becomes a lesson with an ID (for example PR3), and the lesson becomes a gate in code where it can be checked. Each change gets one changelog line citing the principle or lesson. The next cycle starts from the updated rules, which is the dotted arrow back to stage 2 in the diagram.
