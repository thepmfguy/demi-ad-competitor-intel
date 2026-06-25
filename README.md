# Ad Competitor Intel

A breathing competitive-intelligence product for Meta ads. Point it at any competitor's
Facebook page; it scans their active ads, preserves every creative, breaks each down by
**concept**, and hands you a **"spin up Demi's version"** action item — all in one filterable
dashboard. Today Viktor; tomorrow add any page.

## The app
Launch the product UI (zero dependencies, stdlib only):
```
python3 scripts/server.py        # → http://localhost:8765
```
A clean SaaS-style interface with:
- **Sidebar** of tracked competitors (live/pending status + counts) and an **Overview**.
- **Concepts & Demi actions** view — each concept with what they propose + Demi's version.
- **Creative library** view with a **Video / Static pill split**, length buckets, playable videos.
- **Month filter** for date-wise / month-wise browsing.
- **+ Add competitor** — register any advertiser from inside the product (paste their Ad Library
  URL or page ID); it scaffolds the folder, marks them *Pending scan*, then `/scan <slug>` fills it in.

A static, shareable export is also available via `python3 scripts/build_dashboard.py` → `dashboard.html`.

## Triggers
- **Manual:** in Claude Code, run `/scan viktor` (or `/scan` for all active competitors).
- **Scheduled:** a daily cloud routine running the same `/scan` (see "Scheduling" below).

Both run one pipeline:
`API index → diff (new/killed) → capture + download new creatives → classify concepts → Demi action items → refresh dashboard → digest`.

## Add a competitor
Append to `competitors.json`:
```json
{ "slug": "acme", "name": "Acme", "page_id": "<meta_page_id>", "dir": "Acme-ads",
  "country": "US", "category": "...", "active": true, "added": "YYYY-MM-DD" }
```
Then run `/scan acme`. It creates the folder, downloads creatives, and joins the dashboard.

## Layout
```
meta-ad-automation/
├── competitors.json            registry of who we track
├── dashboard.html              unified, filterable dashboard
├── scripts/build_dashboard.py  regenerates the dashboard from disk
├── .claude/commands/scan.md    the /scan trigger (the routine)
└── <competitor>/  (e.g. Viktor-ads/)   self-contained per competitor
    ├── data/{snapshots,diffs,concepts.json}
    ├── creatives/{videos,images,thumbs} + manifest_*.json
    ├── scripts/download_media.py        media capture → curl downloader
    ├── analysis/{playbook.md,demi-creative-briefs.md}
    ├── reports/daily/*.md
    └── CLAUDE.md / HANDOFF.md            mechanics + live state
```

## Scheduling (daily scan)
Use the `/schedule` skill to run `/scan` daily as a cloud routine. Honest constraint: the
**media-download leg needs the live browser + extension**, which a headless cloud run can't
drive. So the scheduled run does API index + diff + concept refresh + dashboard update and
flags "N new ads, media pending"; a manual `/scan` then pulls the media. See each competitor's
`CLAUDE.md` for the browser mechanics and the standing-permission fix.

## Current state
- **viktor:** 108 distinct videos + 146 images preserved; 3 concepts with Demi briefs. ~293 active US ads (sample/coverage notes in `Viktor-ads/HANDOFF.md`).
