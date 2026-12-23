# Curie GTM System: Sanitized Portfolio View

**GTM engineering for a one-inventor hardware exit.** Curie is a patent-pending piezoelectric essential-oil diffuser. Its inventor wants an outright sale, or to be hired to run the buyer's division. This repo is a sanitized copy of the go-to-market system built for that search: **LLM agents draft, deterministic Python gates decide what is allowed out, and a human approves every exact message.**

> Everything in this repo is synthetic or aggregated. Companies, people, and addresses in `sample_data/` are invented (`example.com`). The funnel numbers below are real aggregates from the production record.

## Architecture at a glance

![Curie GTM Architecture](visuals/architecture.svg)

## Front-of-funnel flow (one company, end to end)

![Front-of-Funnel Flow](visuals/front_of_funnel.svg)

## Production funnel & CRM hygiene (Nov 9 – Nov 26, 2026)

![Production Funnel Dashboard](visuals/funnel_dashboard.svg)

| Metric | Production Value |
|---|---|
| Outreach acts logged | **80** (`E1-A`: 20, `E1-B`: 20, `pre-E1`: 33, `FU1`: 7) |
| Emails sent | **63** (26 work emails enriched via **Clay**; 0 Apollo credits spent) |
| Companies contacted | **54** (universe: 13 Bucket A, 16 Bucket B, 69 Bucket C) |
| Hard-bounce rate | **1.6%** (1 of 63 — drove `F-09 -> PR3 -> verify_email.py`) |
| Spam-complaint rate | **0%** |
| CRM sync conflicts (metrics log vs. Linear) | **0** (reconciled down from 52, read-only) |
| Golden regression set | **22/22 pass** (vacuous rows explicitly disclosed) |
| Human replies | **2, both declines; 0 positive yet** |

The last row is the honest part. The engine, guardrails, and CRM reconciliation are solid; the next wave iterates on the hook one variable at a time without calling a false winner under 20 sends per arm (`P-MET-02`).

## Quickstart (3-beat Loom demo)

Python 3.9+, standard library only. Run from the repo root:

```bash
# Interactive 3-beat walkthrough (press Enter per beat; zero typing)
python3 demo.py

# Or run the 3 core beats non-interactively
python3 demo.py --all

# Extended 6-beat sequence (adds draft_pass.md + validate.py)
python3 demo.py --all-steps --all
```

Individual commands:

```bash
# 1. Deterministic draft check (12 failures caught -> exit 1; fixed draft -> exit 0)
python3 tools/check_draft.py sample_data/drafts/draft_fail.md
python3 tools/check_draft.py sample_data/drafts/draft_pass.md

# 2. Brain-to-code bounce gate (F-09 -> PR3: printed email + live MX != verified mailbox)
python3 verify_email.py --offline contact01@example.com contact14@example.com

# 3. Record integrity + 22-row golden regression set
python3 tools/validate.py --strict

# 4. Funnel summary + idempotent Linear CRM reconciler (3 planted conflicts -> 0)
python3 build_metrics.py
python3 build_metrics.py --linear sample_data/snapshots/linear_sample_fixed.json
```

## What is in here

| Path | What it shows |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | The 11-stage pipeline, fit vs. readiness, guardrails, reconciler, and writeback loops |
| [docs/GTM-BRAIN.md](docs/GTM-BRAIN.md) | Versioned GTM brain index, `F-09 -> PR3 -> verify_email.py` trace, and tagged experiment arms |
| [docs/BOUNCE-POSTMORTEM.md](docs/BOUNCE-POSTMORTEM.md) | One hard bounce (`550 5.4.1`), traced to a wrong assumption and turned into a Python gate |
| [docs/PREMORTEM-EXAMPLE.md](docs/PREMORTEM-EXAMPLE.md) | Pre-mortem failure-mode review run before a first release |
| [demo.py](demo.py) | One-key 3-beat (or 6-beat `--all-steps`) live terminal walkthrough runner |
| [LOOM-SCRIPT.md](LOOM-SCRIPT.md) | Tight 2:50 walkthrough script synced beat-for-beat to the visuals and `demo.py` |
| [tools/check_draft.py](tools/check_draft.py) | Per-draft mechanical gate (17-item checklist, bucket/release gate, copy bans, CAN-SPAM) |
| [tools/validate.py](tools/validate.py) | Schema integrity, derived 3-question bucket check, and 22-row golden regression set |
| [build_metrics.py](build_metrics.py) | Funnel aggregation and read-only idempotent Linear CRM reconciler |
| [verify_email.py](verify_email.py) | Pre-send syntax, DNS MX, and prior-bounce checks |
| [preflight.py](preflight.py) | Shared rules: copy bans, bucket gate, CAN-SPAM block, Tue–Thu send window, bounce stop |
| [visuals/](visuals/) | Crisp 1080p SVG & HTML architecture, front-of-funnel, and production dashboard visuals |

## Stack & design choices

- **Stack:** Clay (26 verified work emails; 0 Apollo credits spent), Linear (CRM, reconciled read-only to 0 conflicts), and pure Python standard library for deterministic gates and evals.
- **Fit and readiness are never blended (`P-SCORE-01`):** Fit is derived from 3 yes/no/unknown questions; readiness is a separate 90-day dated signal used only as a tiebreak inside a bucket.
- **Rules are pinned by tests (`P-SCORE-05`):** The 22-row golden set runs on every validation and explicitly reports vacuous rows instead of hiding them.
- **Failures become permanent gates (`F-09 -> PR3`):** Every real incident updates the GTM brain and tightens the Python gate.
- **One writer for the record (`P-CRM-01`):** Agents propose, the lead commits, and the reconciler never mutates the CRM.
- **Volume-matched deliverability (`P-DEL-06`):** Under 10 targeted sends/day uses an established mailbox for threading; SaaS scale uses isolated secondary domains with warm-up.
