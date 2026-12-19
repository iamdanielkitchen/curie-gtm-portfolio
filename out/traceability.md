# Traceability (sample data)

- metrics: metrics.csv (40 acts)
- CRM snapshot: linear_sample_fixed.json (13 cards)

## Funnel

| metric | value |
|---|---|
| acts | 40 |
| email_sends | 38 |
| companies_contacted | 12 |
| cards_with_acts | 12 |
| companies_human_replied | 1 |
| reply_pct | 8.3 |
| bounces | 1 |
| bounce_pct | 2.6 |
| complaints | 0 |
| crm_sync_conflicts | 0 |

## Breakdowns

- fit_bucket:A = 7
- fit_bucket:B = 3
- fit_bucket:C = 30
- segment:brand-home = 11
- segment:device-maker = 5
- segment:fragrance-house = 7
- segment:ingredients = 14
- segment:scent-marketing = 3
- touch_type:first touch = 12
- touch_type:follow-up = 28
- experiment_arm:E1-A = 3
- experiment_arm:E1-B = 4
- experiment_arm:FU1 = 2
- experiment_arm:pre-E1 = 31
- channel:email = 38
- channel:form = 1
- channel:mailed card = 1

## Card links for acts with a blank card ID
- blank: 7 (S10 S11 S12 S13 S14 S15 S16)
- linked by person + company fallback: 7 (S10->CARD-02, S11->CARD-03, S12->CARD-06, S13->CARD-11, S14->CARD-14, S15->CARD-12, S16->CARD-08)
- unresolved: none

## Conflicts between sources
- none found
