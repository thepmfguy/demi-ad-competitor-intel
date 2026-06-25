#!/usr/bin/env python3
"""
Separate REAL static image ads from VIDEO POSTER frames using OCR.

Insight (per the operator): a static image ad is a DESIGNED creative — it carries
the brand domain (viktor.com / getviktor.com) or a CTA ("Learn more", "1 click
connect", "Hire him"). A video poster is raw footage of a person or a screen,
maybe a caption fragment, but no brand domain/CTA. So: read the text in each image
(macOS Vision OCR via scripts/ocr.swift) and keep it as a static ad only if it
contains a brand/CTA/tagline marker.

This beats pixel-matching, which fails because Viktor reuses the same designed
graphics as frames inside videos (so they match a video frame but ARE static ads).

Writes into manifest_images.json: "kind" (static_ad|video_poster), "marker", "ocr".

Usage: python3 scripts/classify_statics.py [slug ...]   (default: all active)
"""
import os, sys, json, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, "competitors.json")
OCR = os.path.join(ROOT, "scripts", "ocr.swift")

# CTA / tagline markers that only appear on a designed ad card (not raw footage).
CTA = ["learn more", "click connect", "get started", "start free", "start for free",
       "sign up", "book a demo", "hire him", "hire viktor", "claim your", "one click",
       "1 click", "get viktor", "try viktor"]
TAGLINE = ["the ai employee", "ai employee that lives", "not a chatbot", "a coworker",
           "lives in slack", "lives in teams", "integrations available", "one hire",
           "built in slack", "3,200", "3200", "not a tool", "a hire", "viktor works",
           "copilot talks", "ai coworker", "one system running", "one hire."]

def domain_cores(domains):
    """OCR-robust cores: drop the first 2 chars of the stem so leading-letter
    misreads (e.g. viktor.com -> uiktor.com) still match on 'ktor.com'."""
    cores = set()
    for d in domains:
        d = d.lower().replace(" ", "")
        cores.add(d)
        stem, _, tld = d.partition(".")
        if len(stem) > 4 and tld:
            cores.add(stem[2:] + "." + tld)   # viktor.com -> ktor.com
            cores.add(stem[2:] + tld)          # dot dropped by OCR
    return cores

def load(p, d=None): return json.load(open(p)) if os.path.exists(p) else d
def save(p, d): json.dump(d, open(p, "w"), indent=2)

def ocr_all(paths):
    """Run the Vision OCR helper over all paths in one call -> {path: text}."""
    if not paths:
        return {}
    out = {}
    r = subprocess.run(["swift", OCR] + paths, capture_output=True, text=True)
    for line in r.stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            o = json.loads(line)
            out[o["path"]] = o.get("text", "")
        except Exception:
            pass
    return out

def find_marker(text, cores):
    low = text.lower()
    nospace = low.replace(" ", "")
    for d in cores:
        if d in nospace:
            return "viktor.com" if "ktor" in d else d
    for c in CTA:
        if c in low:
            return c
    for g in TAGLINE:
        if g in low:
            return g
    return None

def classify(c):
    cdir = c["dir"]
    cores = domain_cores(c.get("domains") or [f"{c['slug']}.com"])
    iman = load(os.path.join(ROOT, cdir, "creatives", "manifest_images.json"), {}) or {}
    if not iman:
        print(f"  [{cdir}] no images"); return
    abspaths, key_by_abs = [], {}
    for k, im in iman.items():
        p = os.path.join(ROOT, cdir, im["file"])
        if os.path.exists(p):
            abspaths.append(p); key_by_abs[p] = k
    print(f"  [{cdir}] OCR over {len(abspaths)} images (Vision) ...")
    texts = ocr_all(abspaths)
    statics = posters = 0
    for p, k in key_by_abs.items():
        t = texts.get(p, "")
        marker = find_marker(t, cores)
        im = iman[k]
        im["kind"] = "static_ad" if marker else "video_poster"
        im["marker"] = marker or ""
        im["ocr"] = t[:220]
        im.pop("match_dist", None)
        statics += im["kind"] == "static_ad"
        posters += im["kind"] == "video_poster"
    save(os.path.join(ROOT, cdir, "creatives", "manifest_images.json"), iman)
    print(f"  [{cdir}] static_ad: {statics}   video_poster: {posters}   (cores: {', '.join(sorted(cores))})")

def main(slugs):
    cfg = load(CONFIG, {}) or {}
    for c in cfg.get("competitors", []):
        if not slugs or c["slug"] in slugs:
            classify(c)

if __name__ == "__main__":
    main(sys.argv[1:])
