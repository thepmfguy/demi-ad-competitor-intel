#!/usr/bin/env python3
"""
prep_analysis.py <slug>

Prepares creatives for genuine visual analysis:
  - for each video, builds a 4-frame horizontal filmstrip JPEG (so the whole arc
    is viewable in one Read) under FRAMES_DIR/<slug>/
  - emits an analysis inventory JSON: one row per dashboard creative with its
    concept, ad copy, and the media file to look at (static image or filmstrip).

Output: <FRAMES_DIR>/<slug>/*.jpg  +  <ddir>/analysis_inventory.json
"""
import os, re, sys, json, subprocess, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRAMES = "/private/tmp/claude-501/-Users-gauravsinghbisen-Documents-Demi-claude-meta-ad-automation/8c08b431-1641-4061-bac6-4b2d1cf75ca7/scratchpad/frames"

def slug_dir(slug):
    cfg = json.load(open(os.path.join(ROOT, "competitors.json")))
    return next(c["dir"] for c in cfg["competitors"] if c["slug"] == slug)

def filmstrip(mp4, dur, out):
    if os.path.exists(out):
        return True
    dur = max(dur, 2)
    ts = [max(0.3, dur*f) for f in (0.08, 0.38, 0.66, 0.92)]
    tmp = []
    for i, t in enumerate(ts):
        f = out.replace(".jpg", f"_f{i}.jpg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}",
                        "-i", mp4, "-frames:v", "1", "-vf", "scale=320:-1", f],
                       capture_output=True)
        if os.path.exists(f):
            tmp.append(f)
    if not tmp:
        return False
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] +
                   sum([["-i", f] for f in tmp], []) +
                   ["-filter_complex", f"hstack=inputs={len(tmp)}", out], capture_output=True)
    for f in tmp:
        os.remove(f)
    return os.path.exists(out)

def main(slug):
    cdir = slug_dir(slug)
    ddir = os.path.join(ROOT, cdir, "data")
    outdir = os.path.join(FRAMES, slug)
    os.makedirs(outdir, exist_ok=True)
    ads = {a["ad_id"]: a for a in json.load(open(os.path.join(ddir, "ads_raw.json")))}
    # concept display name per ad (from briefs, keyed by fbid); fall back to concept key
    man = json.load(open(os.path.join(ROOT, cdir, "creatives", "manifest_images.json")))
    briefs = json.load(open(os.path.join(ddir, "briefs.json")))
    inv = []
    for key, im in man.items():
        aid = im["ad_id"]; ad = ads.get(aid, {})
        concept = briefs.get(key, {}).get("concept", "")
        copy = " / ".join(x for x in [ad.get("body",""), ad.get("headline",""), ad.get("cta","")] if x).strip()
        img_path = os.path.join(ROOT, cdir, im["file"])   # file is relative to cdir
        if im["kind"] == "static_ad":
            media = img_path
        else:  # video_frame -> build filmstrip from the mp4 if we have it
            vf = im.get("video_file")
            vpath = os.path.join(ROOT, cdir, vf) if vf else None
            if vpath and os.path.exists(vpath):
                strip = os.path.join(outdir, f"{aid}.jpg")
                ok = filmstrip(vpath, im.get("duration_s", 15), strip)
                media = strip if ok else img_path
            else:
                media = img_path   # poster only
        inv.append({"competitor": slug, "ad_id": aid, "fbid": key,
                    "type": "video" if im["kind"] == "video_frame" else "static",
                    "concept": concept, "copy": copy[:400], "media": media,
                    "has_video": bool(im.get("video_file"))})
    json.dump(inv, open(os.path.join(ddir, "analysis_inventory.json"), "w"), indent=2)
    nvid = sum(1 for r in inv if r["type"] == "video")
    print(f"{slug}: {len(inv)} creatives ({nvid} video / {len(inv)-nvid} static), "
          f"filmstrips in {outdir}")

if __name__ == "__main__":
    main(sys.argv[1])
