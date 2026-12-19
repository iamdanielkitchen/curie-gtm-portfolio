# Pre-mortem example: before the first release of follow-ups

Sanitized summary of a pre-mortem run on 2026-12-13, before the first batch of follow-up drafts was released for review. Company names are replaced with roles. Nothing had been sent at the time of the run.

**Plan under test.** Release the live bucket-A follow-ups to the drafting seat. The lead reviews each draft, and the inventor approves each exact message and sends it himself.

**Imagined outcome.** It is three weeks later and this failed. Why?

## Failure modes

| # | How it failed | Likelihood | Impact | Evidence it was real then | Mitigation (gate or rule) | Status |
|---|---|---|---|---|---|---|
| 1 | Recipients or mail providers treat the messages as non-compliant: no postal address, no opt-out line | High | Medium-high | None of the 42 earlier sent bodies or the 9 drafts had either | Checklist item 17; CAN-SPAM check in preflight and check_draft | Fixed in tooling; waited on the owner's address |
| 2 | A complaint or bounce streak hits the personal mailbox that also carries the owner's job applications | Low-medium | High | Same mailbox used for other mail | Daily and weekly send caps; any complaint or stop request pauses all sending; bounce pause | Rule written; owner decided the mailbox |
| 3 | A reply lands at a company whose terms say ideas sent to them become theirs | Medium | High | 6 of 9 company terms had such a clause; 2 not yet read | Public facts only; release row needs the intake-policy URL; formal-route search before release | Partly open |
| 4 | Too many touches: a follow-up would be the 4th to 7th contact | High for two companies | Medium | Up to 6 earlier acts at those companies | Cap of 3 touches, 14-day gap, one new fact each time; the two companies held | Fixed |
| 5 | The result is misread: zero or one reply is taken as proof | Certain to be ambiguous | Medium | Earlier 3.7% reply rate means about 0.3 expected replies from 9 | Pre-registered read; no verdict on fit-v2 under 20 sends | Pre-registered |
| 6 | The seat exam tests the wrong thing: the drafting seat copies the lead's drafts, or edits are about taste | Medium | Medium | Lead drafts already existed | Seat drafts blind; edits coded by reason; small set treated as a smoke test | Fixed in spec |
| 7 | The drafting seat behaves like an older bot: sends, picks targets, runs its own reminders, keeps a second log | Medium | High | Earlier transcript showed send-related behaviour | Reconcile the sent folder against metrics.csv; any sent mail missing from the log is an incident | Open: routines unverified |
| 8 | A stale or wrong address bounces | Medium | Medium | One earlier hard bounce (PR3) | Source reopened at prep time; address checks; bounce pause | Gate exists |
| 9 | An A-bucket company turns out wrong on fit | Medium | Medium | Some Q3 answers were lenient | Own URL for every yes/no; blind second grade of released rows | Open: second grade not done |
| 10 | A reply arrives and nobody owns the response | Medium | High | Reply watcher reported to an old owner | Reply path defined: watcher to lead, lead classifies and drafts, owner approves and sends | Rule written; routing pending |
| 11 | Sent in a holiday week and read as disinterest | Medium | Low-medium | Waves were set for mid-December | Waves withdrawn; earliest late December, recommended early January | Fixed |

## Persona red-team

| Persona | In character they say | What changed |
|---|---|---|
| VP Product | "Why a reply to a three-week-old thread? Who is this, and how do I stop it?" | Postal address and opt-out line; message stands alone with one new fact; intake route read first |
| Founder-CEO | "Is this mass-sent? Is this a sale?" | Say outright sale or running the division in the first lines; open on their own product; vary wording per company |
| R&D director | "Where is the test data?" | No data claims; link only the public film |
| Corporate development | "Who owns this?" | Keep a routing sentence; make the third touch a closing touch |

## Decision

Release only after the open blockers clear. The primary measure is human replies per delivered message. No judgement on fit, seat or hook comes from fewer than 20 sends. Any complaint or stop request pauses sending.

## What the pre-mortem caught before sending

Seven of the eleven failure modes were fixed or pre-registered before any draft went out: the missing postal address and opt-out (1), over-touching (4), misreading small numbers (5), the seat exam (6), stale addresses (8, already gated), and holiday timing (11). Three stayed open on purpose (3, 7, 9) and one waited on routing (10). The run itself was late: it happened after the handoff was approved, which was logged as its own process failure. It still ran before any release or draft.
