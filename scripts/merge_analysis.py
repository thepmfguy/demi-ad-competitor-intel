#!/usr/bin/env python3
"""
merge_analysis.py — fold the agents' visual analyses into per-creative briefs.

Reads scratchpad/out/<slug>_*.json (each: [{fbids, ad_id, visual, mechanic, demi_spec}])
and writes them into <slug>-ads/data/briefs.json, keeping each creative's concept:
  blurb       (What it targets)          <- visual  (what's on screen + audience)
  brief       (Creative brief / why)     <- mechanic
  demi_action (Demi version to spin up)  <- demi_spec (concrete shot list / layout)
"""
import os, json, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = "/private/tmp/claude-501/-Users-gauravsinghbisen-Documents-Demi-claude-meta-ad-automation/8c08b431-1641-4061-bac6-4b2d1cf75ca7/scratchpad/out"

def slug_dir(slug):
    cfg = json.load(open(os.path.join(ROOT, "competitors.json")))
    return next(c["dir"] for c in cfg["competitors"] if c["slug"] == slug)

def main():
    for slug in ("openai", "cursor"):
        cdir = slug_dir(slug)
        bf = os.path.join(ROOT, cdir, "data", "briefs.json")
        briefs = json.load(open(bf))
        applied = 0
        for f in sorted(glob.glob(os.path.join(OUT, f"{slug}_*.json"))):
            try:
                rows = json.load(open(f))
            except Exception as e:
                print(f"  !! skip {os.path.basename(f)}: {e}"); continue
            for r in rows:
                for fb in (r.get("fbids") or []):
                    if fb not in briefs:
                        continue
                    briefs[fb]["blurb"] = r.get("visual", briefs[fb].get("blurb", ""))
                    briefs[fb]["brief"] = r.get("mechanic", briefs[fb].get("brief", ""))
                    briefs[fb]["demi_action"] = r.get("demi_spec", briefs[fb].get("demi_action", ""))
                    applied += 1
        json.dump(briefs, open(bf, "w"), indent=2)
        print(f"{slug}: applied {applied} visual analyses -> {bf}")

if __name__ == "__main__":
    main()
