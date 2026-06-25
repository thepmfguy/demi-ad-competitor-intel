# CLAUDE.md — Viktor Watch

Durable context for the Viktor competitive-intelligence pipeline. Read this first when resuming.

## Purpose
Every day, study competitor **Viktor**'s active Meta ads, understand the use cases and creative formats they promote, and turn it into action items so **Demi** (a direct AI-coworker competitor) can reach Viktor's ad scale fast. Output: a clean light-mode HTML artifact + a markdown digest + a Slack push.

## Key facts
- **Viktor** = "The AI employee that lives in Slack / Teams." AI SaaS, connects to 3,200+ tools. Domains: viktor.com, getviktor.com.
- **Viktor Meta page ID:** `973849642483367`. ~293 active US ads as of 2026-06-24.
- **Demi Meta ad account:** `1878592629492109` (name "demi", business "Demi", payment method attached, queryable). A second bare account `1645236460156098` exists (no payment method).
- **Demi positioning:** direct competitor (same AI-coworker category).

## Data sources
1. **Meta Ad Library API** via `mcp__claude_ai_Facebook__ads_library_search` (page_ids=[973849642483367], countries=["US"], ad_active_status=ACTIVE). Returns id, link title, timestamps, snapshot_url. **Caps at 50/call, no pagination cursor.** Does NOT return media or body copy.
2. **Browser** (Claude in Chrome) opens each `ad_snapshot_url`; `get_page_text` returns full body copy, headlines, CTAs, video durations, landing domains. This is the channel that works — JS-return and base64 channels are BLOCKED by anti-exfiltration filters.

## Daily pipeline (6 stages)
1. API pull → `data/snapshots/YYYY-MM-DD.json`
2. Diff vs prior snapshot → `data/diffs/YYYY-MM-DD.json` (NEW / KILLED ads)
3. Browser-read new ads' snapshot pages → copy/format/duration per creative
4. Tag use-case + format (model judgment) → update `analysis/*`
5. Build light-mode HTML → `reports/html/YYYY-MM-DD.html`
6. Markdown digest + action items → `reports/daily/YYYY-MM-DD.md` + Slack push

## Conventions
- Folder layout: `data/{snapshots,diffs}/`, `creatives/<ad_id>/`, `analysis/`, `reports/{daily,html}/`.
- Dates are absolute `YYYY-MM-DD`. Timestamps in snapshots are Unix epoch.
- HTML = light mode, self-contained (inline CSS), no external deps.
- No em-dashes anywhere (user global Rule 14).

## Gotchas
- Don't trust JS-tool return values for CDN URLs / base64 — they get filtered. Use `get_page_text`.
- Raw media download = file-download policy + extraction blocks. We work from text + screenshots, not mp4 files, unless the user explicitly opts in.
- The Facebook MCP needs the caller to have an active ad account or it errors.
- Permissions allowlist lives in project `.claude/settings.json`; Facebook is scoped to read-only search only (no auto-approved spend).

## Status
See `HANDOFF.md` for live state and exact next steps.
