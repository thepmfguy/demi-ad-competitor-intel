#!/usr/bin/env python3
"""
build_ads.py <slug> <date>

Fuses a competitor's captured page-text (ad copy) + media-map (per-ad video/static
flag and creative file numbers) into structured per-ad records, and builds the
image manifest the dashboard reads. Reusable for any competitor captured the same
way (OpenAI, Cursor, ...).

Inputs  (under <dir>/data/):
  pagetext-<date>.txt   blocks separated by "Library ID: <id>" with body/headline/cta
  media-map-<date>.txt  lines: <id>|V|S|<posterNum>|<imgNum1,imgNum2,...>
Creatives already downloaded to <dir>/creatives/images/ by download_media.py.

Outputs (under <dir>/):
  data/ads_raw.json                 per-ad: id, started, body, headline, cta, format, files
  creatives/manifest_images.json    keyed by fbcdn file-id; representative image per ad,
                                    kind = static_ad | video_frame, carries ad_id/format/started
"""
import os, re, sys, json, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def slug_dir(slug):
    cfg = json.load(open(os.path.join(ROOT, "competitors.json")))
    for c in cfg["competitors"]:
        if c["slug"] == slug:
            return c["dir"]
    raise SystemExit(f"unknown slug {slug}")

def parse_pagetext(path):
    """Return {id: {started, body, headline, cta, is_video}}."""
    raw = open(path).read()
    blocks = re.split(r"Library ID:\s*", raw)
    out = {}
    for b in blocks[1:]:
        m = re.match(r"(\d+)", b)
        if not m:
            continue
        aid = m.group(1)
        lines = [l.strip() for l in b.splitlines() if l.strip()]
        started = ""
        for l in lines:
            sm = re.match(r"Started running on (.+)", l)
            if sm:
                started = sm.group(1).strip()
                break
        is_video = "0:00 / 0:00" in b
        # body = first substantive line after Sponsored; headline/cta = trailing lines
        try:
            si = next(i for i, l in enumerate(lines) if l == "Sponsored")
        except StopIteration:
            si = 0
        tail = [l for l in lines[si+1:]
                if l not in ("0:00 / 0:00",) and not l.startswith("Started running")]
        # drop domain-only lines like CHATGPT.COM / OPENAI.COM and brand line
        ctas = {"Sign Up", "Sign up", "Learn More", "Learn more", "See details", "Shop Now",
                "Try Codex today", "Try Codex for free", "Try ChatGPT Business today",
                "Try Codex with ChatGPT Pro.", "Get Started", "Download", "Get offer"}
        body = tail[0] if tail else ""
        cta = next((l for l in reversed(tail) if l in ctas or l.startswith("Try ") or l.startswith("Get ")), "")
        headline = ""
        # headline = a short line that's not body/cta/domain/brand
        for l in tail[1:]:
            if l in (body, cta): continue
            if re.match(r"^[A-Z0-9.\-]+\.(COM|AI|IO)$", l): continue
            if l in ("OpenAI", "Cursor"): continue
            headline = l; break
        out[aid] = {"started": started, "body": body, "headline": headline,
                    "cta": cta, "is_video": is_video}
    return out

def parse_mediamap(path):
    """Return ordered list of {id, fmt, poster_num, img_nums, concept}.
    Line format: id|V/S|posterNum|imgNums[,..][|concept]"""
    rows = []
    for line in open(path):
        line = line.strip()
        if not line: continue
        parts = line.split("|")
        if len(parts) < 4: continue
        aid, vs, poster, imgs = parts[0], parts[1], parts[2], parts[3]
        concept = parts[4] if len(parts) > 4 else ""
        started = parts[5] if len(parts) > 5 else ""
        rows.append({"id": aid, "fmt": "video" if vs == "V" else "static",
                     "poster_num": poster, "img_nums": [x for x in imgs.split(",") if x],
                     "concept": concept, "started": started})
    return rows

def resolve(num, img_dir):
    """First downloaded file whose fbcdn id starts with this leading number."""
    if not num: return None
    hits = sorted(glob.glob(os.path.join(img_dir, f"image_{num}_*")))
    return os.path.basename(hits[0]) if hits else None

def fbid(fname):
    m = re.match(r"image_(\d+_\d+_\d+_n)\.", fname)
    return m.group(1) if m else fname

def main(slug, date):
    cdir = slug_dir(slug)
    ddir = os.path.join(ROOT, cdir, "data")
    img_dir = os.path.join(ROOT, cdir, "creatives", "images")
    vid_dir = os.path.join(ROOT, cdir, "creatives", "videos")
    pt = os.path.join(ddir, f"pagetext-{date}.txt")
    copy = parse_pagetext(pt) if os.path.exists(pt) else {}
    rows = parse_mediamap(os.path.join(ddir, f"media-map-{date}.txt"))
    # ad_id -> video asset id (from video_assetmap.json, written during capture)
    assetmap = {}
    amf = os.path.join(ddir, "video_assetmap.json")
    if os.path.exists(amf):
        assetmap = json.load(open(amf))
    def video_for(aid):
        asset = assetmap.get(aid)
        if not asset: return None, 0
        hits = sorted(glob.glob(os.path.join(vid_dir, f"video_{asset}_*.mp4")))
        if not hits: return None, 0
        fn = os.path.basename(hits[0])
        d = re.search(r"_(\d+)s\.mp4$", fn)
        return f"creatives/videos/{fn}", int(d.group(1)) if d else 0

    ads, manifest = [], {}
    missing = 0
    for r in rows:
        aid = r["id"]; c = copy.get(aid, {})
        fmt = r["fmt"]
        # representative image: poster for video ads, first creative image for statics
        rep_num = r["poster_num"] if fmt == "video" else (r["img_nums"][0] if r["img_nums"] else "")
        rep_file = resolve(rep_num, img_dir)
        all_files = [f for f in (resolve(n, img_dir) for n in
                     ([r["poster_num"]] + r["img_nums"])) if f]
        if not rep_file and all_files:
            rep_file = all_files[0]
        if not rep_file:
            missing += 1
        started = c.get("started", "") or r.get("started", "")
        ad = {"ad_id": aid, "format": fmt, "started": started,
              "body": c.get("body", ""), "headline": c.get("headline", ""),
              "cta": c.get("cta", ""), "concept": r.get("concept", ""),
              "is_video": fmt == "video",
              "rep_file": rep_file, "files": all_files,
              "n_versions": len(set(all_files))}
        vfile, vdur = (video_for(aid) if fmt == "video" else (None, 0))
        ad["video_file"] = vfile
        ads.append(ad)
        if rep_file:
            key = fbid(rep_file)
            entry = {
                "file": f"creatives/images/{rep_file}",
                "kind": "video_frame" if fmt == "video" else "static_ad",
                "ad_format": fmt, "ad_id": aid, "concept": r.get("concept", ""),
                "first_seen": _date_iso(started, date),
                "size_bytes": os.path.getsize(os.path.join(img_dir, rep_file)),
            }
            if vfile:                       # playable video downloaded for this ad
                entry["video_file"] = vfile
                entry["duration_s"] = vdur
            manifest[key] = entry
    json.dump(ads, open(os.path.join(ddir, "ads_raw.json"), "w"), indent=2)
    json.dump(manifest, open(os.path.join(ROOT, cdir, "creatives", "manifest_images.json"), "w"), indent=2)
    # ensure an (empty) videos manifest exists
    vm = os.path.join(ROOT, cdir, "creatives", "manifest_videos.json")
    if not os.path.exists(vm):
        json.dump({}, open(vm, "w"))
    nvid = sum(1 for a in ads if a["is_video"])
    print(f"{slug}: {len(ads)} ads ({nvid} video / {len(ads)-nvid} static), "
          f"{len(manifest)} mapped to image, {missing} unmapped")

MONTHS = {m: f"{i:02d}" for i, m in enumerate(
    ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"], 1)}
def _date_iso(started, fallback):
    m = re.search(r"([A-Z][a-z]{2}) (\d{1,2}), (\d{4})", started or "")
    if m:
        return f"{m.group(3)}-{MONTHS[m.group(1)]}-{int(m.group(2)):02d}"
    return fallback

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
