# The Viktor Playbook — how they scale, and how Demi catches up

_Living document. Updated as daily intel accumulates. Last update: 2026-06-24._

## What Viktor is doing (observed)

### 1. One concept, manufactured into volume
Viktor does **not** run 293 distinct ideas. They run a handful of concepts and mass-produce variants:
- **Hero demo** ("@Viktor, what's our revenue…") appears across ~40+ ads in the 50-ad sample alone.
- Variation axes: **duration** (0:12 → 0:52, ~15 cut lengths) × **headline** (3) × **landing domain** (2) × duplication across ad sets ("2 ads use this creative and text", "multiple versions").
- Many ads created within seconds of each other → **bulk creation** (API or bulk-duplication tooling).

**Lesson for Demi:** scale comes from variant manufacturing on proven winners, not from constantly inventing new creative. Find one demo that converts, then flood the duration/headline/domain matrix.

### 2. The hero creative formula
- **Format:** short vertical video, screen-recording style.
- **Structure:** real human @-mentions the product in Slack → product silently executes a multi-tool workflow (Stripe → HubSpot → Linear) → delivers a complete answer in one message.
- **Copy spine (verbatim across ads):**
  - Hook: a natural-language request in quotes.
  - Payoff: "It pulled X, checked Y, scanned Z … in one Slack message."
  - Kicker: "30 seconds. Zero tabs. Nobody told it where to look."
- **Positioning line:** "Not a Chatbot. A Coworker." — sells autonomy/agency, not chat.

### 3. Audience laddering
- **Bottom/Mid:** product-demo videos (revenue/pipeline, ad-ops) for founders/RevOps/growth.
- **Top:** curiosity/thought-leadership hooks ("Still Doing Everything Manually?", "Are Companies Becoming AI-Native?", "Is OpenClaw Safe?") that don't look like ads.

### 4. Distribution mechanics
- Two landing domains (VIKTOR.COM, GETVIKTOR.COM) — likely domain/LP A/B or deliverability hedging.
- Slack AND Teams variants of the same creative to widen ICP.

## Use-case taxonomy (running)
| ID | Use case | Tools shown | First seen |
|---|---|---|---|
| UC-1 | Weekly revenue & pipeline report | Stripe, HubSpot, Linear | 2026-06-24 |
| UC-2 | Meta ad-ops auto-optimization | Meta Ads, Google Sheets | 2026-06-24 |
| UC-3 | Curiosity / category framing | — (no demo) | 2026-06-24 |

## Creative-format taxonomy (running)
| ID | Format | Notes | First seen |
|---|---|---|---|
| F-1 | Screen-rec demo video | Slack message → workflow → result | 2026-06-24 |
| F-2 | Curiosity hook video | Question/pain open, brand sign-off | 2026-06-24 |
| F-3 | Static image | Minority; "asking AI questions" style | 2026-06-24 |

## Demi's path to Viktor-scale
1. **Pick the hero.** Demi's single most demo-able autonomous workflow. Script it on the exact copy spine above.
2. **Build the variant machine.** Template the video so producing 0:15/0:20/0:30/0:45 cuts + 3 headlines is cheap and repeatable.
3. **Ship a daily batch.** Target a steady cadence of new variants/day; let Meta find winners, then duplicate winners aggressively (the Viktor move).
4. **Feed the top of funnel.** 3–4 curiosity videos per cycle for cheap reach and retargeting pools.
5. **Instrument.** Use Demi's own ad account `1878592629492109` insights to kill losers fast and re-duplicate winners — mirror Viktor's churn.
6. **Track the gap.** Each daily report logs Viktor's active-ad count and new concepts so we measure Demi's catch-up velocity against it.

## Open questions to resolve
- Full 293-ad pagination (current cap 50). Options: Meta Ad Library web scrape with scroll, or Graph API `ads_archive` with paging token.
- Impression/spend proxies: the API doesn't expose them for non-political ads in the US; infer scale from ad count + variant breadth instead.
