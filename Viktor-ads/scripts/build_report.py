#!/usr/bin/env python3
"""
Build the Viktor Watch light-mode HTML artifact from downloaded media + the
concept analysis. Regenerable: re-run any day after download_media.py.

Output: reports/html/<date>.html  (and copies to reports/html/index.html)
"""
import os, re, json, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID_MANIFEST = os.path.join(ROOT, "creatives", "manifest_videos.json")
VID_DIR = os.path.join(ROOT, "creatives", "videos")
THUMB_DIR = os.path.join(ROOT, "creatives", "thumbs")
IMG_DIR = os.path.join(ROOT, "creatives", "images")
DATE = sys.argv[1] if len(sys.argv) > 1 else "2026-06-24"

# ---- Concept clusters: what Viktor proposes + Demi's version -----------------
CONCEPTS = [
    {
        "id": "C1", "tag": "HERO", "share": "~80% of library",
        "name": "Revenue & Pipeline Report (the hero demo)",
        "proposes": "An employee @-mentions Viktor in Slack: “what’s our revenue this week & how’s pipeline?” Viktor silently pulls revenue from Stripe, pipeline from HubSpot, open tasks from Linear, and returns the full picture in one Slack message.",
        "copy": "“@Viktor, what’s our revenue so far this week & how’s our pipeline looking?” · It pulled revenue from Stripe, checked the pipeline in HubSpot, scanned open tasks in Linear, and had the full picture — in one Slack message. · 30 seconds. Zero tabs. Nobody told it where to look.",
        "mechanics": "Screen-recording of a real Slack thread. Tool logos flash as it works. Kicker line lands the payoff. Cut into ~15 durations (12–52s), rotated across 3 headlines and 2 domains.",
        "format": "Vertical screen-rec demo video",
        "demi": "Demi’s hero = the single most impressive autonomous workflow Demi runs today, shot the same way: real Slack/Teams @-mention → Demi executes across the user’s actual tools → one-message answer. Keep Viktor’s 3-beat copy spine (natural-language ask → “it did X, Y, Z in one message” → “30 seconds. Zero tabs.”). Show real tool logos. Produce 0:15 / 0:20 / 0:30 / 0:45 cuts on day one.",
    },
    {
        "id": "C2", "tag": "ICP-EXPANSION", "share": "small but strategic",
        "name": "Ad-Ops Automation (marketing ICP)",
        "proposes": "Same demo structure aimed at marketers: “@Viktor, pause any Meta ad sets with CPA over $40 and shift that budget to top performers.” Viktor pulls live campaign data, pauses losers, reallocates budget, logs every change to Google Sheets.",
        "copy": "“@Viktor, pause any Meta ad sets with CPA over $40 and shift that budget to the top performers.” · It pulled live performance data across all your campaigns, paused the underperformers, reallocated the budget, and logged every change to Google Sheets — in one Slack message.",
        "mechanics": "Identical demo template, swapped task + tools (Meta Ads, Google Sheets). Proves Viktor reuses ONE format across verticals to widen ICP cheaply.",
        "format": "Vertical screen-rec demo video",
        "demi": "Clone Demi’s hero template with a marketing task (e.g. “pause ad sets over target CPA / reallocate budget”) to reach growth/marketing buyers without filming a new format. One template, many ICP tasks = Viktor’s scaling trick.",
    },
    {
        "id": "C3", "tag": "TOF-CURIOSITY", "share": "~12% (cold traffic)",
        "name": "Curiosity / Thought-leadership hooks",
        "proposes": "Non-demo, hook-led videos that look like commentary, not ads: “OpenClaw Is Cool… But Is It Safe?”, “Are Companies Becoming AI-Native?”, “This Workload Makes No Sense”, “Still Doing Everything Manually?” Brand sign-off at the end.",
        "copy": "Question / pain-point opener → short take → Viktor brand card. CTA “Learn more” to getviktor.com.",
        "mechanics": "Cheap to produce, built for cold reach and retargeting-pool building. Pattern-interrupt openers that don’t read as advertising.",
        "format": "Talking-head / b-roll hook video (no product demo)",
        "demi": "Ship 3–4 Demi curiosity hooks per cycle: “Still doing [manual task] yourself?”, “Is your team actually AI-native?”, “[Competitor tool] is cool — but does it DO the work?” End on a clean Demi brand card. Use these to fill cold audiences cheaply, then retarget warm viewers with the hero demo (C1).",
    },
]

def vid_records():
    with open(VID_MANIFEST) as f:
        man = json.load(f)
    recs = []
    for key, v in man.items():
        fname = os.path.basename(v["file"])
        thumb = os.path.join("..", "..", "creatives", "thumbs", fname.replace(".mp4", ".jpg"))
        recs.append({
            "asset": key,
            "dur": v.get("duration_s") or 0,
            "mp4": os.path.join("..", "..", "creatives", "videos", fname),
            "thumb": thumb if os.path.exists(os.path.join(THUMB_DIR, fname.replace(".mp4", ".jpg"))) else "",
            "kb": (v.get("size_bytes") or 0) // 1024,
        })
    recs.sort(key=lambda r: r["dur"])
    return recs

def img_records():
    if not os.path.isdir(IMG_DIR):
        return []
    out = []
    for fn in sorted(os.listdir(IMG_DIR)):
        if fn.lower().endswith((".jpg", ".png")):
            out.append(os.path.join("..", "..", "creatives", "images", fn))
    return out

def bucket(d):
    if d <= 15: return "Short (≤15s)"
    if d <= 30: return "Mid (16–30s)"
    return "Long (31–60s)"

def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def main():
    vids = vid_records()
    imgs = img_records()
    buckets = {"Short (≤15s)": [], "Mid (16–30s)": [], "Long (31–60s)": []}
    for v in vids:
        buckets[bucket(v["dur"])].append(v)

    concept_html = ""
    for c in CONCEPTS:
        concept_html += f"""
      <div class="concept">
        <div class="chead"><span class="ctag">{c['tag']}</span><h3>{esc(c['name'])}</h3><span class="cshare">{esc(c['share'])}</span></div>
        <div class="cgrid">
          <div><div class="clabel">What Viktor proposes</div><p>{esc(c['proposes'])}</p>
               <div class="clabel">Ad copy</div><p class="copy">{esc(c['copy'])}</p>
               <div class="clabel">Creative mechanics</div><p>{esc(c['mechanics'])}</p>
               <div class="ctag2">{esc(c['format'])}</div></div>
          <div class="demi"><div class="clabel demi-l">→ Demi’s version</div><p>{esc(c['demi'])}</p></div>
        </div>
      </div>"""

    gallery_html = ""
    for bname in ["Short (≤15s)", "Mid (16–30s)", "Long (31–60s)"]:
        items = buckets[bname]
        if not items: continue
        cards = ""
        for v in items:
            poster = f'poster="{v["thumb"]}"' if v["thumb"] else ""
            cards += f"""
          <div class="vcard">
            <video controls preload="none" {poster}><source src="{v['mp4']}" type="video/mp4"></video>
            <div class="vmeta"><span>{v['dur']}s</span><span>{v['kb']} KB</span></div>
            <div class="vid">asset {v['asset']}</div>
          </div>"""
        gallery_html += f'<h3 class="bkt">{bname} <span>· {len(items)} videos</span></h3><div class="vgrid">{cards}</div>'

    img_html = "".join(f'<a href="{p}" target="_blank"><img loading="lazy" src="{p}"></a>' for p in imgs)

    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Viktor Watch — Ad Library — {DATE}</title>
<style>
:root{{--bg:#f6f7f9;--card:#fff;--ink:#15181c;--muted:#6b7280;--line:#e6e8eb;--accent:#4f46e5;--accent-soft:#eef2ff;--demi:#0f9d58;--demi-soft:#e9f7ef;--shadow:0 1px 2px rgba(0,0,0,.04),0 6px 20px rgba(0,0,0,.05)}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
.wrap{{max-width:1200px;margin:0 auto;padding:40px 24px 90px}}
header{{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;flex-wrap:wrap;margin-bottom:26px}}
h1{{font-size:27px;margin:0;letter-spacing:-.02em}}.sub{{color:var(--muted);margin-top:6px;font-size:14px}}
.pill{{display:inline-block;padding:3px 11px;border-radius:999px;font-size:12px;font-weight:600;background:var(--demi-soft);color:var(--demi)}}
.scorecards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin:18px 0 34px}}
.sc{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;box-shadow:var(--shadow)}}
.sc .n{{font-size:28px;font-weight:700;letter-spacing:-.02em}}.sc .l{{color:var(--muted);font-size:13px;margin-top:2px}}
h2{{font-size:19px;margin:40px 0 8px;letter-spacing:-.01em}}.lead{{color:var(--muted);max-width:820px;margin:0 0 20px}}
.concept{{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:20px 22px;box-shadow:var(--shadow);margin-bottom:16px}}
.chead{{display:flex;align-items:center;gap:12px;margin-bottom:6px}}.chead h3{{margin:0;font-size:17px;flex:1}}
.ctag{{font-size:11px;font-weight:700;letter-spacing:.04em;padding:3px 9px;border-radius:7px;background:var(--accent-soft);color:var(--accent)}}
.cshare{{font-size:12px;color:var(--muted)}}
.cgrid{{display:grid;grid-template-columns:1.3fr 1fr;gap:18px;margin-top:10px}}
@media(max-width:760px){{.cgrid{{grid-template-columns:1fr}}}}
.clabel{{font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);font-weight:700;margin:12px 0 3px}}
.clabel:first-child{{margin-top:0}}.concept p{{margin:0 0 4px;font-size:14px}}.concept .copy{{font-style:italic;color:#374151}}
.ctag2{{display:inline-block;margin-top:8px;font-size:12px;font-weight:600;background:#f1f5f9;color:#475569;padding:2px 9px;border-radius:6px}}
.demi{{background:var(--demi-soft);border-radius:12px;padding:14px 16px}}.demi-l{{color:var(--demi)}}
.bkt{{font-size:15px;margin:26px 0 12px}}.bkt span{{color:var(--muted);font-weight:400;font-size:13px}}
.vgrid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:14px}}
.vcard{{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;box-shadow:var(--shadow)}}
.vcard video{{width:100%;aspect-ratio:9/16;background:#000;display:block;object-fit:cover}}
.vmeta{{display:flex;justify-content:space-between;padding:7px 11px 2px;font-size:12px;font-weight:600}}
.vid{{padding:0 11px 9px;font-size:10px;color:var(--muted);font-family:ui-monospace,monospace}}
.igrid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}}
.igrid img{{width:100%;border-radius:10px;border:1px solid var(--line);display:block;background:#fff}}
footer{{margin-top:50px;padding-top:20px;border-top:1px solid var(--line);color:var(--muted);font-size:13px}}
</style></head><body><div class="wrap">
<header>
  <div><h1>Viktor Watch — Ad Library</h1>
  <div class="sub">Viktor (AI employee for Slack / Teams) · Page ID 973849642483367 · Meta Ad Library, US</div></div>
  <div style="text-align:right"><div class="pill">● 293 ADS ACTIVE</div><div class="sub">Captured: <strong>{DATE}</strong></div></div>
</header>

<div class="scorecards">
  <div class="sc"><div class="n">293</div><div class="l">Active ads (US)</div></div>
  <div class="sc"><div class="n">{len(vids)}</div><div class="l">Distinct videos saved</div></div>
  <div class="sc"><div class="n">{len(imgs)}</div><div class="l">Images saved</div></div>
  <div class="sc"><div class="n">3</div><div class="l">Core concepts</div></div>
  <div class="sc"><div class="n">12–54s</div><div class="l">Video durations</div></div>
</div>

<h2>The strategy</h2>
<p class="lead">Viktor scales with <strong>one hero demo concept manufactured into hundreds of variants</strong>. A single screen-recorded Slack demo is cut into ~15 durations, rotated across 3 headlines and 2 landing domains, and duplicated across ad sets. A small set of curiosity-hook videos feeds the top of funnel. Below: every concept with <strong>what Viktor proposes and Demi’s version</strong>, then the full downloaded creative library.</p>

<h2>Concept clusters → Demi versions</h2>
{concept_html}

<h2>Downloaded video library <span style="font-weight:400;color:var(--muted);font-size:14px">· {len(vids)} distinct, playable</span></h2>
<p class="lead">All videos preserved locally and grouped by cut length — the duration spread is the fingerprint of Viktor’s variant-manufacturing.</p>
{gallery_html}

<h2>Downloaded image / thumbnail library <span style="font-weight:400;color:var(--muted);font-size:14px">· {len(imgs)}</span></h2>
<div class="igrid">{img_html}</div>

<footer>All media downloaded from Meta’s public Ad Library for competitive analysis and preserved under Viktor-ads/creatives/. {len(vids)} videos + {len(imgs)} images. The ~293 active ads are largely duration/headline/domain variants of the concepts above. Generated by Viktor Watch · {DATE}.</footer>
</div></body></html>"""

    out = os.path.join(ROOT, "reports", "html", f"{DATE}.html")
    with open(out, "w") as f:
        f.write(html)
    with open(os.path.join(ROOT, "reports", "html", "index.html"), "w") as f:
        f.write(html)
    print(f"Wrote {out}")
    print(f"  videos: {len(vids)} | images: {len(imgs)} | concepts: {len(CONCEPTS)}")

if __name__ == "__main__":
    main()
