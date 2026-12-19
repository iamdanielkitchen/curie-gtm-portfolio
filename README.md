# Curie GTM System: sanitized portfolio view

**GTM engineering for a one-inventor hardware exit.** Curie is a patent-pending piezoelectric essential-oil diffuser. Its inventor wants an outright sale, or to be hired to run the buyer's division. This repo is a cleaned copy of the go-to-market system built for that search. It shows how LLM agents draft outreach while deterministic code and a human approval gate decide what is allowed to leave.

> Everything in this repo is synthetic or aggregated. Companies, people and addresses in `sample_data/` are invented (`example.com`). The funnel numbers below are real aggregates from the production record.

## Live results (production record, Nov 9 to Nov 26, 2026)

| Metric | Value |
|---|---|
| Outreach acts logged | 80 |
| Emails sent | 63 |
| Companies contacted | 54 |
| Hard-bounce rate | 1.6% (1 of 63) |
| Spam-complaint rate | 0% |
| CRM sync conflicts (metrics log vs. Linear) | 0 |
| Golden regression set | 22 rows |
| Human replies | 2, both declines; 0 positive |

The last row is the honest part. The system is reliable, and its guardrails work, but the message has not earned a positive reply yet. The next iteration targets that (see [LOOM-SCRIPT.md](LOOM-SCRIPT.md)).

## Architecture in one picture

```mermaid
flowchart LR
  subgraph LLM["LLM agents (draft and propose)"]
    RES[Research: fit questions,<br/>readiness signals, intake policy]
    DR[Email Desk drafts<br/>one message per person]
  end
  subgraph DET["Deterministic guardrails (code, no model judgement)"]
    VAL[validate.py<br/>bucket derived from 3 answers<br/>+ 22-row golden set]
    VE[verify_email.py<br/>syntax, MX, prior bounce]
    CD[check_draft.py<br/>release row, bucket gate,<br/>copy bans, CAN-SPAM block]
    PF[preflight.py<br/>send window, bounce stop]
  end
  subgraph HUMAN["Human approval gate"]
    LEAD[Lead review]
    OWNER[Inventor approves<br/>the exact text and sends]
  end
  REC[build_metrics.py<br/>funnel + idempotent CRM reconciler]
  WB[(Writeback:<br/>lessons, changelog)]

  RES --> VAL --> DR --> CD --> PF --> LEAD --> OWNER
  VE --> CD
  OWNER --> REC --> WB
  WB -. rule or rubric change .-> RES
  CD -- fail --> DR
  PF -- fail --> DR
```

The split is deliberate:

- **The LLM** does the work that needs reading and judgement: researching companies, answering fit questions with evidence, and drafting.
- **Deterministic code** decides pass or fail on rules that can be checked exactly: bucket math, banned claims, the postal address and opt-out line, release lists, send windows, bounce stops.
- **The human** approves each exact message. Nothing in this repo sends anything.

## Quickstart

Python 3.9 or newer, standard library only. Run these from the repo root:

```bash
# 1. Check one draft against every release rule
python3 tools/check_draft.py sample_data/drafts/draft_fail.md   # MECHANICAL FAIL, exit 1
python3 tools/check_draft.py sample_data/drafts/draft_pass.md   # MECHANICAL PASS, exit 0

# 2. Validate the company record and run the 22-row golden set
python3 tools/validate.py                                      # ERRORS 0, GOLDEN 22/22, exit 0
python3 tools/validate.py --strict                             # release gate, exit 0

# 3. Batch pre-flight before a planned send
python3 preflight.py sample_data/drafts/*.md --planned-send "2027-01-05 10:00"   # fail draft FAIL, pass drafts PASS, exit 1
python3 preflight.py sample_data/drafts/draft_pass.md --planned-send "2027-01-04 10:00"   # Monday: outside Tue-Thu window, exit 1

# 4. Address checks (offline fixture; drop --offline for live DNS-over-HTTPS)
python3 verify_email.py --offline contact01@example.com contact14@example.com

# 5. How much the reviewer changed a draft
python3 tools/edit_pct.py sample_data/drafts/draft_pass.md sample_data/drafts/draft_pass_edited.md

# 6. Funnel + CRM reconciliation
python3 build_metrics.py                                                               # 3 planted conflicts
python3 build_metrics.py --linear sample_data/snapshots/linear_sample_fixed.json         # 0 conflicts
```

## What is in here

| Path | What it shows |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | The 11-stage pipeline, fit vs. readiness, guardrails, reconciler, pre-mortem and writeback loops |
| [tools/check_draft.py](tools/check_draft.py) | Per-draft mechanical check (17-item checklist plus front matter) |
| [tools/validate.py](tools/validate.py) | Record integrity, release gate, golden regression set |
| [tools/edit_pct.py](tools/edit_pct.py) | Words changed between the agent's draft and the reviewer's final |
| [build_metrics.py](build_metrics.py) | Funnel summary and idempotent CRM reconciler |
| [preflight.py](preflight.py) | Shared rules: copy bans, bucket gate, CAN-SPAM block, send window, bounce stop |
| [verify_email.py](verify_email.py) | Pre-send address checks |
| [docs/BOUNCE-POSTMORTEM.md](docs/BOUNCE-POSTMORTEM.md) | One hard bounce, traced to a wrong assumption, fixed with a new gate |
| [docs/PREMORTEM-EXAMPLE.md](docs/PREMORTEM-EXAMPLE.md) | A pre-mortem run before a first release |
| [LOOM-SCRIPT.md](LOOM-SCRIPT.md) | A 3-minute walkthrough script |

## Design choices worth noting

- **Fit and readiness are never blended (P-SCORE-01).** Fit comes from three yes/no questions and is derived, never typed. Readiness (a dated signal) only changes the order inside a bucket.
- **Unknown means research, not a guess.** An unknown answer becomes a named check. A B-bucket company is releasable only after that check is cleared.
- **Rules are pinned by tests (P-SCORE-05).** The 22-row golden set runs on every validation. Rows that pass only because the company is absent are reported as vacuous, not counted as proof.
- **Failures become gates.** The one hard bounce became a written lesson (PR3) and a stricter contact check. See the postmortem.
- **One writer for the record (P-CRM-01).** Agents propose, and the lead commits. The reconciler only reports disagreements and never edits the CRM.
