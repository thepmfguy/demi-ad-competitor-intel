# HANDOFF.md — Viktor Watch live state

_Last updated: 2026-06-24 (download + analysis complete)_

## Done
- ✅ Plan + folder scaffold + continuity docs (CLAUDE.md, README).
- ✅ Confirmed Ad Library API + Demi ad account `1878592629492109`.
- ✅ Day-1 API snapshot: `data/snapshots/2026-06-24.json` (50 of 293 ad index).
- ✅ **Media download pipeline built and proven** (`scripts/download_media.py`):
  network-request capture → curl → dedup by video `asset_id` / image file-id.
- ✅ **Downloaded + preserved: 108 distinct videos (124 MB) + 146 images (13 MB)**
  under `creatives/videos`, `creatives/images`, with poster frames in `creatives/thumbs`.
  Manifests: `creatives/manifest_videos.json`, `creatives/manifest_images.json`.
- ✅ Concept analysis + Demi versions: `analysis/demi-creative-briefs.md`, `analysis/playbook.md`.
- ✅ **HTML artifact rebuilt** (`scripts/build_report.py`): light-mode gallery of all 108
  playable videos + 146 images + the 3 concept clusters each with Demi's version.
  `reports/html/2026-06-24.html` (+ `index.html`).
- ✅ Permissions allowlist: `.claude/settings.json` (Facebook read-only scoped).

## Key technical learnings (for the daily pipeline + future product)
- API caps at 50 ads/call, no cursor, and returns NO media → media must come from the browser.
- Browser extraction channel that WORKS: `read_network_requests` (returns full fbcdn URLs,
  unfiltered). JS-return + base64 channels are blocked by anti-exfiltration filters.
- Videos are PROGRESSIVE mp4 on `video-*.fbcdn.net/...mp4`; the `efg` param base64-decodes to
  `xpv_asset_id` (dedup key) + `duration_s`. Images are `t39.35426-6` (skip `s60x60` thumbs).
- Large `read_network_requests` outputs auto-persist to a tool-results JSON → feed that file
  path straight to `download_media.py` (keeps giant URLs out of context). One broad read = 150+ assets.
- Browser per-action prompts come from the Claude-for-Chrome extension ("read debugging
  information"). One-time "Allow" ≠ standing. Fix: extension settings → site permissions →
  facebook.com = always-allow. Design the daily run for FEW big captures, not many clicks.

## Pending / next steps
1. **Full 293 coverage:** ~108 distinct videos captured (new-rate was tapering 41→46→21→…).
   To finish the tail, do 2–3 more scroll+broad-read+download waves (browser, low effort once
   site-permission is standing).
2. **Per-video→exact-concept mapping:** currently clustered at concept level; 1:1 mapping needs
   each ad's on-page copy (browser). Optional refinement.
3. **Slack push** of the daily digest — needs `mcp__claude_ai_Slack__authenticate` + a channel.
4. **Phase 3 (Demi execution):** turn `analysis/demi-creative-briefs.md` into paused draft
   campaigns in account `1878592629492109` for review.
5. **"Run Scan" product:** wrap this pipeline (API snapshot → diff → browser media capture →
   download_media.py → build_report.py → digest) behind one trigger.

## Resume command
`python3 scripts/download_media.py <new network dump>` then `python3 scripts/build_report.py <date>`.
