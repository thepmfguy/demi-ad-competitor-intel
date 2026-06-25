---
description: Run an Ad Competitor Intel scan (manual trigger) for one competitor or all
argument-hint: "[competitor-slug]  (omit for all active competitors)"
---

# Ad Competitor Intel — Scan routine

Run a scan for the competitor slug in `$ARGUMENTS` (e.g. `viktor`). If empty, scan every
`active` competitor in `competitors.json`. Use today's date as `<date>` (YYYY-MM-DD).

For each target competitor (resolve `slug`, `page_id`, `country`, `dir` from `competitors.json`):

1. **API index.** Call `mcp__claude_ai_Facebook__ads_library_search` with the competitor's
   `page_id`, its `country`, `ad_active_status: ACTIVE`, `limit: 50`. Save the result to
   `<dir>/data/snapshots/<date>.json` (include estimated_total_count + retrieved ads).

2. **Diff + longevity.** Compare today's ad IDs against the most recent prior snapshot in
   `<dir>/data/snapshots/`. Write NEW and KILLED ad IDs to `<dir>/data/diffs/<date>.json`.
   The signal: long-running creatives = winners (kept working), NEW = fresh experiments,
   KILLED (gone vs yesterday) = not working. The API snapshot already carries
   `ad_delivery_start_time` per ad; when capturing media in step 3, ALSO record each ad's
   "Started running on <date>" and "Total active time" from its card, and write per creative
   a `started` date + `active_days` into the manifest so the dashboard can show real Meta
   longevity (not just our first_seen). Set `first_seen`/`last_seen` on every creative each run.

3. **Media capture** (interactive sessions only — skip if running headless/scheduled and
   note "media pending"). In Chrome: open the page's Ad Library grid, scroll to load ads,
   and use `read_network_requests` (clear:true, high limit) — large outputs persist to a
   tool-results JSON file. Then download + dedup:
   `python3 <dir>/scripts/download_media.py --date <date> <persisted-dump.json> [...]`
   Repeat scroll→read→download until the new-video count tapers to ~0.
   NOTE: media needs the Claude-for-Chrome extension with facebook.com set to standing
   site-permission, or it prompts per action. The network-requests channel is the one that
   works (JS-return / base64 are filtered). See `Viktor-ads/CLAUDE.md` for the mechanics.
   Then split real static ads from video poster frames (the image bucket contains both):
   `python3 scripts/classify_statics.py <slug>` — tags each image static_ad vs video_poster
   so the Static pill only shows genuine image ads.

4. **Concept breakdown.** For NEW creatives, read their on-page copy, cluster by message,
   and update `<dir>/data/concepts.json`: for each concept set `name`, `tag`, `proposes`,
   `copy`, `mechanics`, `format`, and a concrete `demi_action` (how Demi spins up its version).
   Keep existing concepts; add/append new ones with `first_seen: <date>`.

5. **Build the dashboard.** `python3 scripts/build_dashboard.py` (regenerates `dashboard.html`
   with the competitor + month filters and concept→Demi-action breakdown). Then `open dashboard.html`.

6. **Digest.** Write `<dir>/reports/daily/<date>.md`: counts, NEW/KILLED, top concepts, and
   Demi action items. If a Slack channel is configured, push it via the Slack tool.

7. **Update** `<dir>/HANDOFF.md` with what changed this scan.

Report a short summary: competitor, active-ad count, NEW/KILLED, new concepts, and the Demi
action items generated.
