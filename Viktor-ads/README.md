# Viktor Watch

Daily competitive-intelligence on **Viktor**'s Meta ads, built to help **Demi** reach Viktor-scale on Meta.

## What it produces every day
- `reports/html/YYYY-MM-DD.html` — clean light-mode visual report (the artifact to share)
- `reports/daily/YYYY-MM-DD.md` — digest + action items for Demi (+ Slack push)
- `data/snapshots/` + `data/diffs/` — raw index + day-over-day NEW/KILLED changes
- `analysis/playbook.md` — the running "how Viktor scales / how Demi catches up" doc

## How to run it
In Claude Code, from the project root, say:

> Run today's Viktor Watch.

Claude will: pull Viktor's active ads (Meta Ad Library API) → diff against the last snapshot → read new creatives in the browser → tag use-cases/formats → regenerate the HTML + digest → push to Slack.

## Layout
```
Viktor-ads/
├── README.md · CLAUDE.md · HANDOFF.md
├── data/snapshots/   daily ad index (JSON)
├── data/diffs/       new / killed ads per day
├── creatives/<ad_id> per-creative copy + (optional) media
├── analysis/         playbook, use-case + format taxonomies
└── reports/
    ├── daily/        markdown digests
    └── html/         light-mode artifacts
```

## Notes
- Read `CLAUDE.md` for data-source mechanics and gotchas, `HANDOFF.md` for current state.
- Facebook tools are scoped read-only in `.claude/settings.json`; nothing spends money without a prompt.
- Current coverage: 50 of ~293 active ads per run (API pagination cap) — see HANDOFF.md pending items.
