#!/usr/bin/env python3
"""
Ad Competitor Intel — unified dashboard builder.

Reads competitors.json + each competitor's media manifests, concepts.json, and
snapshot dates, then emits a single filterable dashboard.html at the project root:
  - filter by COMPETITOR and by MONTH (date-wise / month-wise)
  - CONCEPT breakdown per competitor (what's proposed) + Demi action item
  - dated creative gallery (playable videos + images)

Run:  python3 scripts/build_dashboard.py
Re-run any time; it is fully regenerable from disk.
"""
import os, re, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, "competitors.json")

def load(p, default=None):
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return default

def snapshot_dates(cdir):
    sd = os.path.join(ROOT, cdir, "data", "snapshots")
    if not os.path.isdir(sd):
        return []
    out = []
    for fn in os.listdir(sd):
        m = re.match(r"(\d{4}-\d{2}-\d{2})\.json$", fn)
        if m:
            out.append(m.group(1))
    return sorted(out)

def gather():
    cfg = load(CONFIG, {})
    competitors = []
    creatives = []
    concepts = []
    for c in cfg.get("competitors", []):
        if not c.get("active", True):
            continue
        cdir = c["dir"]
        dates = snapshot_dates(cdir)
        first_date = dates[0] if dates else "unknown"
        competitors.append({
            "slug": c["slug"], "name": c["name"],
            "category": c.get("category", ""), "page_id": c.get("page_id", ""),
            "scan_dates": dates,
        })
        # concepts
        cj = load(os.path.join(ROOT, cdir, "data", "concepts.json"), {"concepts": []})
        for con in cj.get("concepts", []):
            con = dict(con)
            con["competitor"] = c["slug"]
            con["first_seen"] = con.get("first_seen", first_date)
            concepts.append(con)
        # videos
        vman = load(os.path.join(ROOT, cdir, "creatives", "manifest_videos.json"), {})
        for key, v in vman.items():
            fn = os.path.basename(v["file"])
            thumb_rel = f"{cdir}/creatives/thumbs/" + fn.replace(".mp4", ".jpg")
            has_thumb = os.path.exists(os.path.join(ROOT, cdir, "creatives", "thumbs", fn.replace(".mp4", ".jpg")))
            fs = v.get("first_seen", first_date)
            creatives.append({
                "competitor": c["slug"], "type": "video",
                "src": f"{cdir}/creatives/videos/{fn}",
                "thumb": thumb_rel if has_thumb else "",
                "dur": v.get("duration_s") or 0, "asset": key,
                "first_seen": fs, "month": fs[:7] if fs != "unknown" else "unknown",
                "concept": v.get("concept", ""),
            })
        # images
        iman = load(os.path.join(ROOT, cdir, "creatives", "manifest_images.json"), {})
        for key, im in iman.items():
            fn = os.path.basename(im["file"])
            fs = im.get("first_seen", first_date)
            creatives.append({
                "competitor": c["slug"], "type": "image",
                "src": f"{cdir}/creatives/images/{fn}", "thumb": "",
                "dur": 0, "asset": key,
                "first_seen": fs, "month": fs[:7] if fs != "unknown" else "unknown",
                "concept": im.get("concept", ""),
            })
    return cfg, competitors, creatives, concepts

def main():
    cfg, competitors, creatives, concepts = gather()
    data = {"competitors": competitors, "creatives": creatives, "concepts": concepts,
            "owner": cfg.get("owner", {})}
    blob = json.dumps(data).replace("</", "<\\/")
    nvid = sum(1 for x in creatives if x["type"] == "video")
    nimg = sum(1 for x in creatives if x["type"] == "image")

    html = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ad Competitor Intel</title>
<style>
:root{--bg:#f6f7f9;--card:#fff;--ink:#15181c;--muted:#6b7280;--line:#e6e8eb;--accent:#4f46e5;--accent-soft:#eef2ff;--demi:#0f9d58;--demi-soft:#e9f7ef;--shadow:0 1px 2px rgba(0,0,0,.04),0 6px 20px rgba(0,0,0,.05)}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
.wrap{max-width:1240px;margin:0 auto;padding:34px 24px 90px}
header{display:flex;justify-content:space-between;align-items:flex-end;gap:20px;flex-wrap:wrap;margin-bottom:18px}
h1{font-size:25px;margin:0;letter-spacing:-.02em}.sub{color:var(--muted);margin-top:5px;font-size:14px}
.bar{display:flex;gap:10px;flex-wrap:wrap;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 14px;box-shadow:var(--shadow);position:sticky;top:10px;z-index:5}
.bar label{font-size:12px;color:var(--muted);font-weight:600;margin-right:4px}
select,.seg button{font:inherit;font-size:14px;border:1px solid var(--line);border-radius:9px;padding:7px 11px;background:#fff;color:var(--ink);cursor:pointer}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:9px;overflow:hidden}
.seg button{border:0;border-radius:0;background:#fff}.seg button.on{background:var(--accent);color:#fff}
.spacer{flex:1}
.scorecards{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px;margin:18px 0 26px}
.sc{background:var(--card);border:1px solid var(--line);border-radius:13px;padding:14px 16px;box-shadow:var(--shadow)}
.sc .n{font-size:25px;font-weight:700;letter-spacing:-.02em}.sc .l{color:var(--muted);font-size:12px;margin-top:2px}
h2{font-size:18px;margin:34px 0 6px}.lead{color:var(--muted);max-width:840px;margin:0 0 18px}
.concept{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 20px;box-shadow:var(--shadow);margin-bottom:14px}
.chead{display:flex;align-items:center;gap:11px;margin-bottom:4px}.chead h3{margin:0;font-size:16px;flex:1}
.ctag{font-size:10px;font-weight:700;letter-spacing:.04em;padding:3px 8px;border-radius:7px;background:var(--accent-soft);color:var(--accent)}
.cshare{font-size:12px;color:var(--muted)}
.cgrid{display:grid;grid-template-columns:1.3fr 1fr;gap:16px;margin-top:8px}
@media(max-width:760px){.cgrid{grid-template-columns:1fr}}
.clabel{font-size:10px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);font-weight:700;margin:11px 0 2px}
.clabel:first-child{margin-top:0}.concept p{margin:0 0 3px;font-size:13.5px}.concept .copy{font-style:italic;color:#374151}
.fmt{display:inline-block;margin-top:7px;font-size:12px;font-weight:600;background:#f1f5f9;color:#475569;padding:2px 9px;border-radius:6px}
.demi{background:var(--demi-soft);border-radius:12px;padding:13px 15px}.demi .clabel{color:var(--demi)}
.bkt{font-size:14px;margin:22px 0 10px;color:var(--muted)}
.vgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:13px}
.vcard{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;box-shadow:var(--shadow)}
.vcard video{width:100%;aspect-ratio:9/16;background:#000;display:block;object-fit:cover}
.vcard img{width:100%;display:block;background:#fff}
.vmeta{display:flex;justify-content:space-between;padding:7px 11px 2px;font-size:12px;font-weight:600}
.vid{padding:0 11px 9px;font-size:10px;color:var(--muted);font-family:ui-monospace,monospace}
.empty{color:var(--muted);padding:30px;text-align:center}
footer{margin-top:46px;padding-top:18px;border-top:1px solid var(--line);color:var(--muted);font-size:13px}
.hidden{display:none}
</style></head><body><div class="wrap">
<header>
  <div><h1>Ad Competitor Intel</h1><div class="sub" id="subtitle"></div></div>
  <div class="sub">Demi · competitive intelligence</div>
</header>

<div class="bar">
  <span><label>Competitor</label><select id="fCompetitor"></select></span>
  <span><label>Month</label><select id="fMonth"></select></span>
  <span class="spacer"></span>
  <span class="seg" id="viewSeg">
    <button data-v="concepts" class="on">Concepts + Demi actions</button>
    <button data-v="creatives">Creative library</button>
  </span>
</div>

<div class="scorecards" id="scorecards"></div>
<div id="conceptsView"></div>
<div id="creativesView" class="hidden"></div>

<footer id="foot"></footer>
</div>
<script id="DATA" type="application/json">__BLOB__</script>
<script>
const DATA = JSON.parse(document.getElementById('DATA').textContent);
const $ = s => document.querySelector(s);
let view = 'concepts';

function months(){
  const set = new Set(DATA.creatives.map(c=>c.month).filter(m=>m && m!=='unknown'));
  DATA.concepts.forEach(c=>{ if(c.first_seen) set.add(c.first_seen.slice(0,7)); });
  return [...set].sort().reverse();
}
function fill(sel, opts, allLabel){
  sel.innerHTML = '<option value="__all">'+allLabel+'</option>' +
    opts.map(o=>`<option value="${o.v}">${o.l}</option>`).join('');
}
function esc(s){return (s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}

function render(){
  const comp = $('#fCompetitor').value, mon = $('#fMonth').value;
  const compName = comp==='__all' ? 'All competitors' : (DATA.competitors.find(c=>c.slug===comp)||{}).name;
  $('#subtitle').textContent = compName + (mon==='__all'?' · all dates':' · '+mon);

  const cre = DATA.creatives.filter(c=>(comp==='__all'||c.competitor===comp)&&(mon==='__all'||c.month===mon));
  const con = DATA.concepts.filter(c=>(comp==='__all'||c.competitor===comp)&&(mon==='__all'||(c.first_seen||'').slice(0,7)===mon||mon==='__all'));
  const nv = cre.filter(c=>c.type==='video').length, ni = cre.filter(c=>c.type==='image').length;

  $('#scorecards').innerHTML = [
    ['Competitors', comp==='__all'?DATA.competitors.length:1],
    ['Concepts', con.length],
    ['Videos', nv],['Images', ni],
    ['Showing', mon==='__all'?'all dates':mon],
  ].map(([l,n])=>`<div class="sc"><div class="n">${n}</div><div class="l">${l}</div></div>`).join('');

  // concepts view
  $('#conceptsView').innerHTML = con.length ? con.map(c=>`
    <div class="concept">
      <div class="chead"><span class="ctag">${esc(c.tag||'')}</span><h3>${esc(c.name)}</h3><span class="cshare">${esc(c.share||'')} · first seen ${esc(c.first_seen||'')}</span></div>
      <div class="cgrid">
        <div><div class="clabel">What ${esc((DATA.competitors.find(x=>x.slug===c.competitor)||{}).name||'they')} propose</div><p>${esc(c.proposes)}</p>
          <div class="clabel">Ad copy</div><p class="copy">${esc(c.copy)}</p>
          <div class="clabel">Mechanics</div><p>${esc(c.mechanics)}</p>
          <span class="fmt">${esc(c.format||'')}</span></div>
        <div class="demi"><div class="clabel">→ Demi's version (action item)</div><p>${esc(c.demi_action)}</p></div>
      </div>
    </div>`).join('') : '<div class="empty">No concepts for this filter yet.</div>';

  // creatives view
  const vids = cre.filter(c=>c.type==='video').sort((a,b)=>a.dur-b.dur);
  const imgs = cre.filter(c=>c.type==='image');
  const buckets = {'Short (≤15s)':[], 'Mid (16–30s)':[], 'Long (31–60s)':[]};
  vids.forEach(v=>{ buckets[v.dur<=15?'Short (≤15s)':v.dur<=30?'Mid (16–30s)':'Long (31–60s)'].push(v); });
  let h = '';
  for(const [bn,items] of Object.entries(buckets)){
    if(!items.length) continue;
    h += `<div class="bkt">${bn} · ${items.length}</div><div class="vgrid">` + items.map(v=>`
      <div class="vcard"><video controls preload="none" ${v.thumb?`poster="${v.thumb}"`:''}><source src="${v.src}" type="video/mp4"></video>
      <div class="vmeta"><span>${v.dur}s</span><span>${esc(v.first_seen)}</span></div>
      <div class="vid">${esc(v.competitor)} · ${esc(v.asset)}</div></div>`).join('') + '</div>';
  }
  if(imgs.length){
    h += `<div class="bkt">Images · ${imgs.length}</div><div class="vgrid">` + imgs.map(im=>`
      <div class="vcard"><a href="${im.src}" target="_blank"><img loading="lazy" src="${im.src}"></a>
      <div class="vid">${esc(im.competitor)} · ${esc(im.first_seen)}</div></div>`).join('') + '</div>';
  }
  $('#creativesView').innerHTML = h || '<div class="empty">No creatives for this filter.</div>';

  $('#conceptsView').classList.toggle('hidden', view!=='concepts');
  $('#creativesView').classList.toggle('hidden', view!=='creatives');
  $('#foot').textContent = `Ad Competitor Intel · ${DATA.competitors.length} competitor(s) tracked · regenerate with scripts/build_dashboard.py`;
}

// init
fill($('#fCompetitor'), DATA.competitors.map(c=>({v:c.slug,l:c.name})), 'All competitors');
fill($('#fMonth'), months().map(m=>({v:m,l:m})), 'All dates');
$('#fCompetitor').onchange = render; $('#fMonth').onchange = render;
document.querySelectorAll('#viewSeg button').forEach(b=>b.onclick=()=>{
  view=b.dataset.v; document.querySelectorAll('#viewSeg button').forEach(x=>x.classList.toggle('on',x===b)); render();
});
render();
</script></body></html>"""

    html = html.replace("__BLOB__", blob)
    out = os.path.join(ROOT, "dashboard.html")
    with open(out, "w") as f:
        f.write(html)
    print(f"Wrote {out}")
    print(f"  competitors: {len(competitors)} | concepts: {len(concepts)} | videos: {nvid} | images: {nimg}")

if __name__ == "__main__":
    main()
