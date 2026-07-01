#!/usr/bin/env python3
"""
Ad Competitor Intel — shared data layer.
Used by the local web app (server.py) and the static exporter (build_dashboard.py).

gather()          -> aggregated dict {competitors, creatives, concepts, owner}
add_competitor()  -> register a new competitor + scaffold its folder
"""
import os, re, json, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, "competitors.json")

def _load(p, default=None):
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return default

def _save(p, d):
    with open(p, "w") as f:
        json.dump(d, f, indent=2)

def slugify(name):
    s = re.sub(r"[^a-z0-9]+", "-", (name or "").lower()).strip("-")
    return s or "competitor"

def parse_page_id(raw):
    """Accept a raw numeric id or a Meta Ad Library URL and return the page id."""
    raw = (raw or "").strip()
    if raw.isdigit():
        return raw
    m = re.search(r"view_all_page_id=(\d+)", raw) or re.search(r"[?&]id=(\d+)", raw) or re.search(r"(\d{6,})", raw)
    return m.group(1) if m else None

def _snapshot_dates(cdir):
    sd = os.path.join(ROOT, cdir, "data", "snapshots")
    if not os.path.isdir(sd):
        return []
    return sorted(m.group(1) for fn in os.listdir(sd)
                  for m in [re.match(r"(\d{4}-\d{2}-\d{2})\.json$", fn)] if m)

def latest_total(cdir):
    dates = _snapshot_dates(cdir)
    if not dates:
        return None
    snap = _load(os.path.join(ROOT, cdir, "data", "snapshots", dates[-1] + ".json"), {})
    return snap.get("estimated_total_count")

SCHEDULE = os.path.join(ROOT, "schedule.json")

def schedule_info():
    s = _load(SCHEDULE, {}) or {}
    daily = s.get("daily_time", "09:00")
    try:
        hh, mm = (int(x) for x in daily.split(":"))
    except Exception:
        hh, mm = 9, 0
    now = datetime.datetime.now()
    nxt = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if nxt <= now:
        nxt += datetime.timedelta(days=1)
    return {"enabled": s.get("enabled", True), "daily_time": daily,
            "next_scan": nxt.isoformat(), "last_scan": s.get("last_scan"),
            "last_requested": s.get("last_requested")}

def request_scan(slug=None):
    s = _load(SCHEDULE, {}) or {}
    s["last_requested"] = datetime.datetime.now().isoformat()
    s["requested_slug"] = slug or "all"
    _save(SCHEDULE, s)
    cmd = f"/scan {slug}" if slug else "/scan"
    return {"ok": True, "command": cmd,
            "message": f"Scan requested. Run `{cmd}` in Claude Code to execute it now."}

def studio_jobs():
    """List generated Demi creatives in studio/generated/ that have a final asset."""
    gdir = os.path.join(ROOT, "studio", "generated")
    out = []
    if not os.path.isdir(gdir):
        return out
    for jid in sorted(os.listdir(gdir)):
        d = os.path.join(gdir, jid)
        job = _load(os.path.join(d, "job.json"))
        if not job:
            continue
        ext = "mp4" if job.get("format", "").startswith("video") else "png"
        final = os.path.join(d, f"final.{ext}")
        raw = os.path.join(d, f"raw.{ext}")
        has_final = os.path.exists(final)
        src = f"studio/generated/{jid}/final.{ext}" if has_final else (
            f"studio/generated/{jid}/raw.{ext}" if os.path.exists(raw) else "")
        if not src:
            continue
        out.append({
            "job_id": jid, "concept": job.get("concept", ""),
            "format": job.get("format", "static"),
            "type": "video" if ext == "mp4" else "image",
            "src": src, "composited": has_final,
            "demi_action": job.get("demi_action", ""),
            "copy": job.get("copy", {}), "model": job.get("model", ""),
            "demo": bool(job.get("demo")), "status": job.get("status", ""),
        })
    return out

def gather():
    cfg = _load(CONFIG, {}) or {}
    competitors, creatives, concepts = [], [], []
    for c in cfg.get("competitors", []):
        if not c.get("active", True):
            continue
        cdir = c["dir"]
        dates = _snapshot_dates(cdir)
        first_date = dates[0] if dates else None
        vman = _load(os.path.join(ROOT, cdir, "creatives", "manifest_videos.json"), {}) or {}
        iman = _load(os.path.join(ROOT, cdir, "creatives", "manifest_images.json"), {}) or {}
        # Only genuine static image ads count as "static"; video poster frames
        # (kind == "video_poster", set by classify_statics.py) are hidden — the
        # video itself already represents that ad.
        briefs = _load(os.path.join(ROOT, cdir, "data", "briefs.json"), {}) or {}
        synth = (_load(os.path.join(ROOT, cdir, "data", "concept_synthesis.json"), {}) or {}).get("concepts", {})
        static_imgs = {k: im for k, im in iman.items() if im.get("kind") != "video_poster"}
        pending = (len(vman) + len(iman)) == 0

        def brief_of(key):
            b = briefs.get(key, {})
            return {"blurb": b.get("blurb", ""), "brief": b.get("brief", ""),
                    "demi_action": b.get("demi_action", ""), "concept": b.get("concept", "")}

        latest = dates[-1] if dates else None
        def is_new(fs):
            return bool(fs and latest and fs == latest and len(dates) > 1)
        # build this competitor's creatives
        cre_c = []
        # Two video models:
        #  - Viktor: video ads live in vman (real mp4 + thumb); iman posters are hidden.
        #  - OpenAI/Cursor: video ads are iman "video_frame" entries (poster + concept),
        #    with the mp4 attached via video_file. Here vman is just a download artifact,
        #    so suppress it entirely to avoid concept-less duplicates.
        iman_video_model = any(im.get("kind") == "video_frame" for im in iman.values())
        attached = set()
        for im in iman.values():
            m = re.search(r"video_(\d+)_", im.get("video_file") or "")
            if m:
                attached.add(m.group(1))
        for key, v in ({} if iman_video_model else vman).items():
            fn = os.path.basename(v["file"]); stem = fn.replace(".mp4", ".jpg")
            has_thumb = os.path.exists(os.path.join(ROOT, cdir, "creatives", "thumbs", stem))
            fs = v.get("first_seen") or first_date
            cre_c.append({
                "competitor": c["slug"], "type": "video",
                "src": f"{cdir}/creatives/videos/{fn}",
                "thumb": f"{cdir}/creatives/thumbs/{stem}" if has_thumb else "",
                "dur": v.get("duration_s") or 0, "asset": key,
                "first_seen": fs, "month": (fs or "")[:7], "is_new": is_new(fs), **brief_of(key)})
        for key, im in static_imgs.items():
            fn = os.path.basename(im["file"]); fs = im.get("first_seen") or first_date
            # video_frame = a video ad. If we downloaded the mp4 it plays (src=video,
            # thumb=poster); otherwise it's poster-only (src="", thumb=poster).
            is_vid = im.get("kind") == "video_frame"
            path = f"{cdir}/creatives/images/{fn}"
            vfile = im.get("video_file")
            cre_c.append({
                "competitor": c["slug"], "type": "video" if is_vid else "static",
                "src": (f"{cdir}/{vfile}" if vfile else "") if is_vid else path,
                "thumb": path if is_vid else "",
                "dur": im.get("duration_s", 0) if is_vid else 0, "asset": key,
                "first_seen": fs, "month": (fs or "")[:7], "is_new": is_new(fs), **brief_of(key)})
        creatives.extend(cre_c)

        # derive concepts FROM the analyzed creatives (data-driven, with evidence)
        groups = {}
        for cr in cre_c:
            cn = cr.get("concept")
            if cn:
                groups.setdefault(cn, []).append(cr)
        total = sum(len(v) for v in groups.values())
        comp_concepts = []
        for name, items in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            s = synth.get(name, {})
            examples = [{"asset": x["asset"], "type": x["type"], "thumb": x.get("thumb", ""),
                         "src": x["src"], "blurb": x.get("blurb", "")} for x in items[:6]]
            comp_concepts.append({
                "competitor": c["slug"], "name": name, "count": len(items),
                "share": round(100 * len(items) / total) if total else 0,
                "video": sum(1 for x in items if x["type"] == "video"),
                "static": sum(1 for x in items if x["type"] == "static"),
                "proposition": s.get("proposition", ""), "demi_play": s.get("demi_play", ""),
                "examples": examples})
        concepts.extend(comp_concepts)

        img_video = sum(1 for im in static_imgs.values() if im.get("kind") == "video_frame")
        img_static = sum(1 for im in static_imgs.values() if im.get("kind") != "video_frame")
        vman_shown = 0 if iman_video_model else len(vman)
        competitors.append({
            "slug": c["slug"], "name": c["name"], "category": c.get("category", ""),
            "page_id": c.get("page_id", ""), "scan_dates": dates,
            "last_scan": dates[-1] if dates else None,
            "active_total": latest_total(cdir),
            "n_video": vman_shown + img_video, "n_static": img_static, "n_analyzed": total,
            "top_concepts": [{"name": cc["name"], "count": cc["count"]} for cc in comp_concepts[:4]],
            "status": "pending" if pending else "active",
        })
    return {"competitors": competitors, "creatives": creatives,
            "concepts": concepts, "owner": cfg.get("owner", {}), "schedule": schedule_info(),
            "studio": studio_jobs()}

def add_competitor(name, page_id_or_url, country="US", category=""):
    cfg = _load(CONFIG, {}) or {}
    page_id = parse_page_id(page_id_or_url)
    if not name or not page_id:
        return {"ok": False, "error": "Need a name and a valid page id or Ad Library URL."}
    slug = slugify(name)
    existing = {c["slug"] for c in cfg.get("competitors", [])}
    if slug in existing or any(c.get("page_id") == page_id for c in cfg.get("competitors", [])):
        return {"ok": False, "error": "That competitor (slug or page id) already exists."}
    cdir = f"{slug}-ads"
    for sub in ["data/snapshots", "data/diffs", "creatives/videos", "creatives/images",
                "creatives/thumbs", "analysis", "reports/daily"]:
        os.makedirs(os.path.join(ROOT, cdir, sub), exist_ok=True)
    _save(os.path.join(ROOT, cdir, "creatives", "manifest_videos.json"), {})
    _save(os.path.join(ROOT, cdir, "creatives", "manifest_images.json"), {})
    _save(os.path.join(ROOT, cdir, "data", "concepts.json"), {"competitor": slug, "concepts": []})
    entry = {"slug": slug, "name": name, "page_id": page_id, "dir": cdir,
             "country": country, "category": category, "active": True,
             "added": datetime.date.today().isoformat()}
    cfg.setdefault("competitors", []).append(entry)
    _save(CONFIG, cfg)
    return {"ok": True, "competitor": entry,
            "next": f"Run /scan {slug} to pull this competitor's ads."}
