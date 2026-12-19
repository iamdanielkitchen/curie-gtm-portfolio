# Loom script: Curie GTM system (2:45 to 2:55)

Spoken lines are in quotes. Stage directions are in brackets. Times are targets; read at a normal pace.

## Screen prep (do this before recording)

Clear the terminal (`clear`) and set a large font. Open these four tabs or windows, in this order:

| # | Tab / window | Ready state |
|---|---|---|
| 1 | README.md rendered (GitHub preview or editor preview) | Scrolled to the results table at the top |
| 2 | ARCHITECTURE.md rendered | Scrolled to the 11-stage Mermaid diagram |
| 3 | Terminal in the repo root | Run `python3 demo.py` and stop at the opening prompt (press **Enter** once per beat; zero typing on camera) |
| 4 | Out folder: `out/traceability.md` and `docs/BOUNCE-POSTMORTEM.md` | Traceability from the "fixed" run (0 conflicts) |

`demo.py` runs these 6 beats in order on each Enter press (and prints the exact command before running it):

1. `python3 tools/check_draft.py sample_data/drafts/draft_fail.md`
2. `python3 tools/check_draft.py sample_data/drafts/draft_pass.md`
3. `python3 tools/validate.py`
4. `python3 verify_email.py --offline contact01@example.com contact14@example.com`
5. `python3 build_metrics.py`
6. `python3 build_metrics.py --linear sample_data/snapshots/linear_sample_fixed.json`

Use `python3 demo.py --step N` if you ever want to re-run a single beat.

Before recording, run `python3 build_metrics.py --linear sample_data/snapshots/linear_sample_fixed.json` once so `out/traceability.md` shows 0 conflicts, then `clear`.

## Script

### 0:00 to 0:25: Hook and live numbers (tab 1: README)

[Tab 1, results table on screen.]

"I built the go-to-market system for Curie, a patent-pending piezoelectric essential-oil diffuser from a solo inventor. It's a small, careful outreach system: 80 logged acts, 63 emails, 54 companies, a 1.6 percent bounce rate, zero complaints, and zero conflicts between the outreach log and the CRM. And it has a 22-row golden test set that checks the scoring rules every time they change."

[Point at the last row.]

"It's also honest: two human replies, both declines. The system works. The message hasn't earned a yes yet, and I'll come back to that."

### 0:25 to 1:08: Architecture and live guardrail demo (tab 2, then tab 3)

[Tab 2, 11-stage diagram.]

"The design splits three jobs. Language-model agents do research and drafting. Plain code makes every pass-or-fail decision that can be checked exactly. And a human approves each exact message. Nothing here sends on its own."

[Tab 3. Press Enter — Beat 1/6: check_draft on draft_fail.]

"Here's a draft that shouldn't go out. The checker fails it twelve times: the company is bucket C, it isn't on the release list, the contact check is stale, it makes a wellness claim and mentions price, and the signature has no postal address or opt-out line."

[Press Enter — Beat 2/6: check_draft on draft_pass.]

"The corrected draft passes. One warning stays, because this address has been contacted before, and a follow-up is allowed only if it was released. The model can write whatever it likes. The gate decides."

### 1:08 to 1:55: Golden set, the bounce, and the GTM brain (tab 3, then tab 4)

[Press Enter — Beat 3/6: validate.py.]

"Fit comes from three yes-or-no questions, and the bucket is calculated, never typed. Readiness is a separate column and never gets mixed into fit. This validator recomputes every bucket and reruns the 22-row golden set: 22 of 22 pass. It also flags five that pass only because the company is absent, so they prove nothing."

[Press Enter — Beat 4/6: verify_email. Then tab 4, bounce postmortem.]

"One hard bounce, a 550 5.4.1. The address was printed on the company's own site and the domain had live mail records, so we trusted it. Lesson PR3: a printed email plus live MX is not a verified mailbox."

"It didn't stay a note. It went into the GTM brain, my versioned knowledge base of principles, failure logs, pre-mortems and a writeback loop: logged as failure F-09, written up as lesson PR3, and turned into this permanent Python check, so the mistake can't repeat. The checker never says verified, it flags earlier bounces, and the source must be reopened on drafting day."

### 1:55 to 2:30: Funnel metrics and the reconciler (tab 3, then tab 4)

[Press Enter — Beat 5/6: build_metrics on the default snapshot.]

"This builds the funnel from the act log and compares it with a CRM snapshot. In this sample it finds three planted conflicts: a card that was contacted but still says 'to reach', a stale overdue date, and a decline that isn't closed."

[Press Enter — Beat 6/6: build_metrics with the fixed snapshot. Then tab 4, traceability.]

"After the fixes, zero. The reconciler only reads. It never writes to the CRM, so running it twice gives the same answer. In production it went from 52 conflicts to zero, and almost all of that was missing card IDs, not lost outreach."

### 2:30 to 2:50: Next iteration (tab 1)

[Tab 1.]

"Next, I'm working on positive replies. I'll change one thing at a time in the opening line and the hook, log how much each draft gets edited, and read the reasons behind replies, not just the count. Small numbers stay directional until there are enough sends."

[If asked about the inbox, off camera: we kept the inventor's established personal mailbox. At under ten one-to-one sends a day, an aged inbox with history beats a new domain (principle P-DEL-06).]

"Thanks for watching."

## Timing check

| Beat | Target length |
|---|---|
| Hook and numbers | 25 s |
| Architecture and demo | 43 s |
| Golden set, bounce and GTM brain | 47 s |
| Funnel and reconciler | 35 s |
| Next iteration and close | 20 s |
| **Total** | **2:50** |
