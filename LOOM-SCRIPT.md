# Loom script: Curie GTM system (2:50)

Spoken lines are in quotes. Stage directions are in brackets. Total runtime is **2:50** (~155–160 words per minute—calm, clear, never rushed).

## Screen prep (if recording live)

Open these four views in order (or record voiceover directly against the pre-rendered silent 1080p MP4):

| # | View | Ready state |
|---|---|---|
| 1 | `visuals/architecture.html` & `visuals/front_of_funnel.html` | Full-screen 1080p browser tab |
| 2 | Terminal in repo root | Run `python3 demo.py` (3 core beats on Enter; zero typing on camera) |
| 3 | `docs/GTM-BRAIN.md` | Scrolled to the `F-09 -> PR3 -> verify_email.py` loop |
| 4 | `visuals/funnel_dashboard.html` | Full-screen 1080p production dashboard |

`demo.py` runs the **3 core terminal beats** on one Enter press each (use `--all-steps` for the extended 6-beat sequence):

1. `python3 tools/check_draft.py sample_data/drafts/draft_fail.md`
2. `python3 verify_email.py --offline contact01@example.com contact14@example.com`
3. `python3 build_metrics.py` then `python3 build_metrics.py --linear sample_data/snapshots/linear_sample_fixed.json`

---

## Script (2:50 total)

### 0:00 – 0:22 · Architecture Hero

[Show `visuals/architecture.html` — 3-way split diagram.]

"AI agents draft. Code decides what's allowed out. I approve every message. Here's proof it works. I built this go-to-market system for Curie, a patent-pending piezoelectric essential-oil diffuser. Instead of a fragile prompt chain, it splits three jobs: LLMs research and draft, deterministic Python gates enforce every rule, and a human approves each exact email."

### 0:22 – 0:42 · Front-of-Funnel Flow (1 Anonymized Company)

[Show `visuals/front_of_funnel.html` — `Northwind Plug-In Co` flowing left-to-right.]

"Here's how one company enters the funnel. Research answers three yes-or-no fit questions with source URLs—so Bucket A is calculated, never typed. Readiness sits in a separate 90-day signal column and never blends into fit. Before contact, we read the company's idea-intake policy, enrich work emails via Clay—26 verified in production, zero Apollo credits spent—verify MX and bounce history, and track state in Linear."

### 0:42 – 1:07 · Live Terminal Beat 1/3: Deterministic Draft Gate

[Terminal — Press Enter for Beat 1/3: `check_draft.py` on `draft_fail.md`, then show pass banner for `draft_pass.md`.]

"Now watch the guardrail catch a bad draft live. Twelve mechanical failures in one pass: the company is Bucket C, it isn't on the release list, the contact check is stale, the copy makes a wellness claim and mentions price, and the signature is missing an opt-out and postal address. Fix those rules, and the draft passes with zero failures. The model can write whatever it wants—the code decides what's allowed out."

### 1:07 – 1:32 · GTM Brain Loop + Live Terminal Beat 2/3: Bounce Gate

[Show `docs/GTM-BRAIN.md` (`F-09 -> PR3 -> verify_email.py`), then Terminal Beat 2/3: `verify_email.py`.]

"The whole system runs on a versioned GTM brain—principles, failure logs, pre-mortems, and a writeback loop so it never repeats a mistake. When one email hard-bounced with a 550 5.4.1, we logged failure F-09, wrote rule PR3—a printed email plus live MX is not a verified mailbox—and turned it into this permanent Python gate that catches prior bounces before any send."

### 1:32 – 2:00 · Golden Eval Set & Hygiene Card

[Show `validate.py` 22/22 golden eval card.]

"Scoring rules are pinned by a 22-row golden regression set derived from real rulings and outcomes. Every time the rubric changes, `validate.py` recomputes every bucket from scratch and runs all 22 tests. And look at the honesty check: it explicitly flags vacuous rows—five in this sample, six in production—that only pass because the company is absent from the sort, so we never mistake an empty test for proof."

### 2:00 – 2:28 · Live Terminal Beat 3/3: Reconciler + Production Dashboard

[Terminal Beat 3/3: `build_metrics.py` (3 conflicts -> 0), then `visuals/funnel_dashboard.html`.]

"Finally, CRM hygiene. Here's the read-only, idempotent reconciler catching three planted Linear mismatches—missing state updates, overdue dates, and a decline still marked Replied—and dropping them to zero after fixes. In production, that took Linear from 52 sync conflicts to zero across 80 logged acts, 63 emails, 54 companies, a 1.6 percent bounce rate, and zero spam complaints."

### 2:28 – 2:50 · Close, Honest Numbers & Next Iteration

[Show Closing Summary card with `E1-A` / `E1-B` arms and repo link.]

"The honest part: two human replies so far, both declines, zero positive yet. Under rule P-MET-02, 20 sends per arm across E1-A and E1-B isn't enough to declare a winner, so the next wave changes one hook variable at a time on released A accounts. And at under ten targeted emails a day, I kept an aged inbox for threading—at SaaS scale, I'd isolate secondary domains with warm-up. The sanitized repo is linked below."
