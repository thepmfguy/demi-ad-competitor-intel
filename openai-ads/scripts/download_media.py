#!/usr/bin/env python3
"""
Download Viktor ad media from a Claude-in-Chrome network-request dump.

Input: one or more tool-result JSON files (the persisted output of
read_network_requests). Each contains a text blob listing fbcdn URLs.

What it does:
- Pulls every video (.mp4) and creative image URL out of the dump.
- Decodes the `efg` query param (base64 JSON) to get xpv_asset_id + duration_s.
- Dedupes videos by asset_id, images by the fbcdn file id.
- curls each distinct asset into creatives/videos or creatives/images.
- Maintains manifest JSONs so re-runs are incremental (skip already-saved).

Usage: python3 download_media.py [--date YYYY-MM-DD] <dump1.json> [dump2.json ...]
       --date stamps first_seen on newly saved assets (defaults to today's scan).
"""
import sys, os, re, json, base64, subprocess, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # Viktor-ads/
VID_DIR = os.path.join(ROOT, "creatives", "videos")
IMG_DIR = os.path.join(ROOT, "creatives", "images")
VID_MANIFEST = os.path.join(ROOT, "creatives", "manifest_videos.json")
IMG_MANIFEST = os.path.join(ROOT, "creatives", "manifest_images.json")
os.makedirs(VID_DIR, exist_ok=True)
os.makedirs(IMG_DIR, exist_ok=True)

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
REFERER = "https://www.facebook.com/"

def load_manifest(p):
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return {}

def save_manifest(p, d):
    with open(p, "w") as f:
        json.dump(d, f, indent=2)

def decode_efg(url):
    """Return (asset_id, duration_s) from the efg base64 param, or (None, None)."""
    m = re.search(r"[?&]efg=([^&]+)", url)
    if not m:
        return None, None
    raw = urllib.parse.unquote(m.group(1))
    raw += "=" * (-len(raw) % 4)  # pad
    try:
        d = json.loads(base64.b64decode(raw))
        return str(d.get("xpv_asset_id")), d.get("duration_s")
    except Exception:
        return None, None

def fbcdn_file_id(url):
    """Stable id for an image: the numeric fbcdn filename stem."""
    m = re.search(r"/([0-9]+_[0-9]+_[0-9]+_n)\.(jpg|png|webp)", url)
    if m:
        return m.group(1)
    m = re.search(r"/([0-9]{6,})_", url)
    return m.group(1) if m else None

def extract_urls(dump_path):
    with open(dump_path) as f:
        data = json.load(f)
    text = ""
    if isinstance(data, list):
        text = "\n".join(item.get("text", "") for item in data if isinstance(item, dict))
    elif isinstance(data, dict):
        text = data.get("text", "") or json.dumps(data)
    else:
        text = str(data)
    return re.findall(r"https://[^\s\"]+", text)

def curl(url, dest):
    r = subprocess.run(
        ["curl", "-sS", "-A", UA, "-e", REFERER, "--max-time", "120", "-o", dest, url],
        capture_output=True, text=True,
    )
    return r.returncode == 0 and os.path.exists(dest) and os.path.getsize(dest) > 1000

def main(dumps, scan_date=None):
    vman = load_manifest(VID_MANIFEST)
    iman = load_manifest(IMG_MANIFEST)
    seen_v, seen_i = set(), set()
    new_v = new_i = 0

    for dump in dumps:
        for url in extract_urls(dump):
            base = url.split("?")[0]
            # VIDEOS
            if ".mp4" in base and "video" in url:
                aid, dur = decode_efg(url)
                key = aid or base.rsplit("/", 1)[-1]
                if key in seen_v or key in vman:
                    continue
                seen_v.add(key)
                fname = f"video_{key}_{dur or 'NA'}s.mp4"
                dest = os.path.join(VID_DIR, fname)
                if curl(url, dest):
                    vman[key] = {"file": f"creatives/videos/{fname}",
                                 "asset_id": aid, "duration_s": dur,
                                 "size_bytes": os.path.getsize(dest),
                                 "first_seen": scan_date}
                    new_v += 1
                    print(f"  [video] {fname}  ({os.path.getsize(dest)//1024} KB, {dur}s)")
            # CREATIVE IMAGES (t39.35426-6 = ad creative; skip tiny profile/thumb)
            elif (".jpg" in base or ".png" in base) and "t39.35426" in url:
                fid = fbcdn_file_id(url)
                if not fid or fid in seen_i or fid in iman:
                    continue
                # prefer full-size; skip the s60x60 thumbnails
                if "s60x60" in url:
                    continue
                seen_i.add(fid)
                ext = "png" if ".png" in base else "jpg"
                fname = f"image_{fid}.{ext}"
                dest = os.path.join(IMG_DIR, fname)
                if curl(url, dest):
                    iman[fid] = {"file": f"creatives/images/{fname}",
                                 "size_bytes": os.path.getsize(dest),
                                 "first_seen": scan_date}
                    new_i += 1
                    print(f"  [image] {fname}  ({os.path.getsize(dest)//1024} KB)")

    save_manifest(VID_MANIFEST, vman)
    save_manifest(IMG_MANIFEST, iman)
    print(f"\nNEW this run: {new_v} videos, {new_i} images")
    print(f"TOTAL preserved: {len(vman)} distinct videos, {len(iman)} distinct images")

if __name__ == "__main__":
    args = sys.argv[1:]
    scan_date = None
    if args and args[0] == "--date":
        scan_date = args[1]; args = args[2:]
    if not args:
        print("usage: download_media.py [--date YYYY-MM-DD] <dump.json> [...]"); sys.exit(1)
    main(args, scan_date)
