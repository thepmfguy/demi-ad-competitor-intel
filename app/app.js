"use strict";
const $ = s => document.querySelector(s);
const esc = s => (s||"").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
const fmtNum = n => (n==null?"—":(""+n).replace(/\B(?=(\d{3})+(?!\d))/g,","));
const PAGE = 12;
const STATIC = !!window.STATIC;                 // true on GitHub Pages (no backend)
const M = p => p ? (STATIC ? p : "/"+p) : "";   // media path: relative when static
const DATA_URL = STATIC ? "data.json" : "/api/data";

let DATA = {competitors:[], creatives:[], concepts:[], owner:{}};
const st = {competitor:"__home", view:"concepts", format:"all", concept:"__all", month:"__all", search:"", page:1, group:false};

async function load(){
  DATA = await (await fetch(DATA_URL)).json();
  if(st.competitor!=="__home" && !DATA.competitors.find(c=>c.slug===st.competitor)) st.competitor="__home";
  renderAll();
}
function compName(slug){const c=DATA.competitors.find(x=>x.slug===slug);return c?c.name:slug;}
function findCreative(asset,comp){return DATA.creatives.find(c=>c.asset===asset&&c.competitor===comp);}
function thumbOf(c){return c.type==="video"?M(c.thumb):M(c.src);}

/* ---------- sidebar ---------- */
function renderNav(){
  let h=`<div class="nav-item ${st.competitor==="__home"?"on":""}" data-c="__home"><span class="ico">⌂</span><span class="nm">Home</span></div>`;
  h+=`<div class="nav-label" style="padding-top:10px">Competitors</div>`;
  h+=DATA.competitors.map(c=>`<div class="nav-item ${st.competitor===c.slug?"on":""}" data-c="${c.slug}">
      <span class="dot ${c.status}"></span><span class="nm">${esc(c.name)}</span><span class="nav-count">${c.n_video+c.n_static||""}</span></div>`).join("");
  const ns=(DATA.studio||[]).length;
  h+=`<div class="nav-label" style="padding-top:10px">Generate</div>
      <div class="nav-item ${st.competitor==="__studio"?"on":""}" data-c="__studio"><span class="ico">✦</span><span class="nm">Demi Studio</span><span class="nav-count">${ns||""}</span></div>`;
  $("#nav").innerHTML=h;
  document.querySelectorAll("#nav .nav-item").forEach(el=>el.onclick=()=>go(el.dataset.c));
}
function go(c){st.competitor=c;st.view="concepts";st.month="__all";st.concept="__all";st.search="";st.page=1;st.format="all";renderAll();window.scrollTo(0,0);}

/* ---------- HOME ---------- */
function renderHome(){
  const tv=DATA.creatives.filter(c=>c.type==="video").length, ts=DATA.creatives.filter(c=>c.type==="static").length;
  const an=DATA.creatives.filter(c=>c.blurb).length;
  $("#topbar").innerHTML=`
    <div class="tb-row"><h1 class="tb-title">Ad Competitor Intel</h1></div>
    <div class="tb-sub">Track competitors' Meta ads, see every creative broken down by concept, and spin up Demi versions faster.</div>
    <div class="tb-stats">
      <div class="stat"><div class="n">${DATA.competitors.length}</div><div class="l">Competitors</div></div>
      <div class="stat"><div class="n">${fmtNum(tv+ts)}</div><div class="l">Creatives tracked</div></div>
      <div class="stat"><div class="n">${fmtNum(an)}</div><div class="l">Analyzed</div></div>
      <div class="stat"><div class="n">${fmtNum(tv)} / ${fmtNum(ts)}</div><div class="l">Video / Static</div></div>
    </div>`;
  $("#toolbar").innerHTML="";
  const cards=DATA.competitors.map(c=>{
    const tot=c.n_video+c.n_static||1, vpct=Math.round(100*c.n_video/tot);
    const chips=(c.top_concepts||[]).map(t=>`<span class="chip">${esc(t.name)} <b>${t.count}</b></span>`).join("");
    return `<div class="comp-card" data-c="${c.slug}">
      <div class="cc-head"><div class="cc-logo">${esc(c.name[0]||"?")}</div>
        <div class="cc-id"><div class="cc-name">${esc(c.name)}</div><div class="cc-cat">${esc(c.category||"")}</div></div>
        <span class="badge ${c.status}">${c.status==="pending"?"Pending":"Active"}</span></div>
      <div class="cc-stats">
        <div><b>${fmtNum(c.active_total)}</b><span>active ads</span></div>
        <div><b>${fmtNum(c.n_video)}</b><span>videos</span></div>
        <div><b>${fmtNum(c.n_static)}</b><span>statics</span></div></div>
      <div class="cc-split"><div class="vid" style="width:${vpct}%"></div><div class="sta" style="width:${100-vpct}%"></div></div>
      <div class="cc-splitlbl"><span>${vpct}% video</span><span>${100-vpct}% static</span></div>
      ${chips?`<div class="cc-concepts">${chips}</div>`:""}
      <div class="cc-foot"><span>${c.last_scan?"Last scan "+c.last_scan:"Not scanned"}</span><span class="cta">View intelligence →</span></div>
    </div>`;
  }).join("");
  const sch=DATA.schedule||{};
  const scanbar=`<div class="scanbar">
    <div class="scan-timer"><div class="ring">⏱</div>
      <div><div class="lab">Next scheduled scan</div><div class="val" id="scanCountdown">—</div></div></div>
    <div class="scan-meta">Last scan: <b>${esc(sch.last_scan||"—")}</b> · daily at ${esc(sch.daily_time||"—")}</div>
    <div class="scan-spacer"></div>
    ${STATIC?"":'<button class="scan-now" id="scanNowBtn">⟳ Scan now</button>'}</div>`;
  const addCard=STATIC?"":`<div class="comp-card add" id="addCard"><div class="add-in"><div class="plus">+</div><div>Add a competitor</div>
      <div class="add-sub">Paste any Meta Ad Library URL or page ID</div></div></div>`;
  $("#content").innerHTML=scanbar+`<div class="comp-grid">${cards}${addCard}</div>`;
  document.querySelectorAll(".comp-card[data-c]").forEach(el=>el.onclick=()=>go(el.dataset.c));
  const ac=$("#addCard"); if(ac)ac.onclick=openModal;
  const sb=$("#scanNowBtn"); if(sb)sb.onclick=scanNow;
  startCountdown();
}
let cdTimer=null;
function startCountdown(){
  if(cdTimer)clearInterval(cdTimer);
  function tick(){
    const e=document.getElementById("scanCountdown");
    if(!e){clearInterval(cdTimer);cdTimer=null;return;}
    const nx=DATA.schedule&&DATA.schedule.next_scan?new Date(DATA.schedule.next_scan):null;
    if(!nx){e.textContent="not scheduled";return;}
    let ms=nx-new Date(); if(ms<0)ms=0;
    const h=Math.floor(ms/3.6e6),m=Math.floor(ms%3.6e6/6e4),s=Math.floor(ms%6e4/1000);
    e.textContent=`${String(h).padStart(2,"0")}h ${String(m).padStart(2,"0")}m ${String(s).padStart(2,"0")}s`;
  }
  tick();cdTimer=setInterval(tick,1000);
}
async function scanNow(){
  const btn=$("#scanNowBtn"); if(btn){btn.disabled=true;btn.textContent="Requesting…";}
  try{
    const res=await (await fetch("/api/scan",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({})})).json();
    toast(res.message||"Scan requested.");
  }catch(e){toast("Could not reach server.");}
  if(btn){btn.disabled=false;btn.textContent="⟳ Scan now";}
}

/* ---------- COMPETITOR ---------- */
function renderTopbar(){
  const c=DATA.competitors.find(x=>x.slug===st.competitor)||{};
  $("#topbar").innerHTML=`
    <div class="crumb" id="crumb">← All competitors</div>
    <div class="tb-row"><h1 class="tb-title">${esc(c.name)}</h1>
      <span class="badge ${c.status}">${c.status==="pending"?"Pending scan":"Active"}</span><span class="tb-cat">${esc(c.category||"")}</span></div>
    <div class="tb-stats">
      <div class="stat"><div class="n">${fmtNum(c.active_total)}</div><div class="l">Active ads (Meta)</div></div>
      <div class="stat"><div class="n">${fmtNum(c.n_video)}</div><div class="l">Videos</div></div>
      <div class="stat"><div class="n">${fmtNum(c.n_static)}</div><div class="l">Statics</div></div>
      <div class="stat"><div class="n">${fmtNum(c.n_analyzed)}</div><div class="l">Analyzed</div></div>
      <div class="stat"><div class="n">${c.last_scan||"—"}</div><div class="l">Last scan</div></div>
    </div>`;
  $("#crumb").onclick=()=>go("__home");
}
function baseScope(){return DATA.creatives.filter(c=>c.competitor===st.competitor&&(st.month==="__all"||c.month===st.month));}
function scopeCreatives(){
  const q=st.search.trim().toLowerCase();
  return baseScope().filter(c=>(st.format==="all"||c.type===st.format)&&(st.concept==="__all"||(c.concept||"")===st.concept)&&
    (!q||(c.blurb||"").toLowerCase().includes(q)||(c.brief||"").toLowerCase().includes(q)||(c.concept||"").toLowerCase().includes(q)));
}
function monthList(){return [...new Set(DATA.creatives.filter(c=>c.competitor===st.competitor).map(c=>c.month).filter(Boolean))].sort().reverse();}
function conceptList(){return [...new Set(baseScope().map(c=>c.concept).filter(Boolean))].sort();}

function renderToolbar(){
  const all=baseScope(), nv=all.filter(c=>c.type==="video").length, ns=all.filter(c=>c.type==="static").length;
  const months=monthList(), concepts=conceptList();
  const cc = st.view==="creatives" ? `
    <div class="pills">
      <button class="pill ${st.format==="all"?"on":""}" data-f="all">All <span class="cnt">${nv+ns}</span></button>
      <button class="pill video ${st.format==="video"?"on":""}" data-f="video">Video <span class="cnt">${nv}</span></button>
      <button class="pill static ${st.format==="static"?"on":""}" data-f="static">Static <span class="cnt">${ns}</span></button></div>
    <select class="sel" id="conceptSel"><option value="__all">All concepts</option>${concepts.map(c=>`<option ${st.concept===c?"selected":""}>${esc(c)}</option>`).join("")}</select>
    <input class="search" id="searchBox" placeholder="Search blurbs, briefs…" value="${esc(st.search)}">
    <label class="toggle"><input type="checkbox" id="groupTog" ${st.group?"checked":""}> Group by concept</label>` : "";
  $("#toolbar").innerHTML=`
    <div class="tabs">
      <button data-v="concepts" class="${st.view==="concepts"?"on":""}">Concept playbook</button>
      <button data-v="creatives" class="${st.view==="creatives"?"on":""}">Creative library</button></div>
    ${cc}<select class="sel" id="monthSel" style="margin-left:auto"><option value="__all">All dates</option>${months.map(m=>`<option ${st.month===m?"selected":""}>${m}</option>`).join("")}</select>`;
  document.querySelectorAll("#toolbar .tabs button").forEach(b=>b.onclick=()=>{st.view=b.dataset.v;st.page=1;renderToolbar();renderContent();});
  document.querySelectorAll("#toolbar .pill").forEach(b=>b.onclick=()=>{st.format=b.dataset.f;st.page=1;renderToolbar();renderContent();});
  const cs=$("#conceptSel"); if(cs)cs.onchange=e=>{st.concept=e.target.value;st.page=1;renderContent();};
  const sb=$("#searchBox"); if(sb)sb.oninput=e=>{st.search=e.target.value;st.page=1;renderContent();};
  const gt=$("#groupTog"); if(gt)gt.onchange=e=>{st.group=e.target.checked;st.page=1;renderContent();};
  $("#monthSel").onchange=e=>{st.month=e.target.value;st.page=1;renderToolbar();renderContent();};
}
function renderContent(){
  const c=DATA.competitors.find(x=>x.slug===st.competitor);
  if(c&&c.status==="pending"){$("#content").innerHTML=`<div class="pending-banner"><div>⏳</div><div><strong>${esc(c.name)} is queued.</strong> Run <code>/scan ${esc(c.slug)}</code> to pull their ads, download creatives, and break them into concepts.</div></div>`;return;}
  $("#content").innerHTML = st.view==="concepts" ? renderPlaybook() : renderCreatives();
  wire();
}

/* ----- concept playbook (evidence-backed) ----- */
function renderPlaybook(){
  const cons=DATA.concepts.filter(c=>c.competitor===st.competitor);
  if(!cons.length) return `<div class="empty"><div class="big">No concepts yet</div>Run a scan, then the briefs workflow, to break this competitor's ads into concepts.</div>`;
  return `<div class="section-h">${cons.length} concepts · derived from ${cons.reduce((a,c)=>a+c.count,0)} analyzed creatives · click any thumbnail for its brief</div>`+
    cons.map(c=>{
      const ex=c.examples.map(e=>`<div class="ex" data-con="${esc(c.name)}"><img loading="lazy" src="${e.type==="video"?M(e.thumb):M(e.src)}">${e.type==="video"?'<span class="exv">▶</span>':''}</div>`).join("");
      return `<div class="concept2">
        <div class="c2-head"><h3>${esc(c.name)}</h3>
          <span class="c2-count">${c.count} creatives · ${c.share}% · <b>${c.video}</b> video / <b>${c.static}</b> static</span></div>
        <div class="c2-bar"><div style="width:${c.share}%"></div></div>
        <div class="c2-body">
          <div><div class="clabel">What they propose <span class="ev">${c.count} creatives</span></div><p>${esc(c.proposition||"—")}</p></div>
          <div class="demi"><div class="clabel">→ Demi play</div><p>${esc(c.demi_play||"—")}</p></div></div>
        <div class="c2-exlabel">Evidence</div><div class="c2-ex">${ex}</div>
        <button class="viewall" data-con="${esc(c.name)}">View all ${c.count} creatives with briefs →</button></div>`;
    }).join("");
}

/* ----- creative library ----- */
function seg(label,text,cls){
  if(!text) return "";
  return `<div class="seg ${cls||""}"><div class="l">${label}<button class="copy" data-copy="${esc(text).replace(/"/g,"&quot;")}">copy</button></div><p>${esc(text)}</p></div>`;
}
function rowHTML(c){
  const nb=c.is_new?`<span class="nb">NEW</span>`:"";
  const media=c.type==="video"
    ? (c.src
        ? `<div class="row-media"><span class="ftag video">▶ Video</span>${nb}${c.dur?`<span class="dur">${c.dur}s</span>`:""}<video controls preload="none" ${c.thumb?`poster="${M(c.thumb)}"`:""}><source src="${M(c.src)}" type="video/mp4"></video></div>`
        : `<div class="row-media"><span class="ftag video">▶ Video ad</span>${nb}<img loading="lazy" src="${M(c.thumb)}"></div>`)
    : `<div class="row-media static"><span class="ftag static">▦ Static</span>${nb}<img loading="lazy" src="${M(c.src)}"></div>`;
  const analyzed=c.blurb||c.brief||c.demi_action;
  const info=`<div class="row-info">
    <div class="row-top">${c.concept?`<span class="cchip">${esc(c.concept)}</span>`:""}<span class="row-meta">${c.type==="video"&&c.dur?c.dur+"s · ":""}seen ${esc(c.first_seen||"")} · ${esc(c.asset)}</span></div>
    ${analyzed?`${seg("What it targets",c.blurb)}${seg("Creative brief",c.brief)}${seg("→ Demi version to spin up",c.demi_action,"demi")}`
      :`<div class="row-pending">Per-creative analysis pending for this one.</div>`}</div>`;
  return `<div class="row">${media}${info}</div>`;
}
let CUR=[];
function renderCreatives(){
  CUR=scopeCreatives();
  if(!CUR.length) return `<div class="empty"><div class="big">Nothing matches</div>Try a different filter or search.</div>`;
  if(st.group){
    const g={};CUR.forEach(c=>{(g[c.concept||"Unclassified"]=g[c.concept||"Unclassified"]||[]).push(c);});
    return Object.keys(g).sort((a,b)=>g[b].length-g[a].length).map((k,gi)=>`<div class="acc ${gi===0?"open":""}">
      <div class="acc-h"><span class="chev">▸</span><h3>${esc(k)}</h3><span class="n">${g[k].length} creative${g[k].length>1?"s":""}</span></div>
      <div class="acc-body"><div class="feed">${g[k].map(c=>rowHTML(c)).join("")}</div></div></div>`).join("");
  }
  const pages=Math.ceil(CUR.length/PAGE); if(st.page>pages)st.page=1;
  const start=(st.page-1)*PAGE, slice=CUR.slice(start,start+PAGE);
  return `<div class="gridmeta"><span>${CUR.length} creative${CUR.length>1?"s":""}${st.concept!=="__all"?" · "+esc(st.concept):""}</span><span>Page ${st.page} of ${pages}</span></div>
    <div class="feed">${slice.map(c=>rowHTML(c)).join("")}</div>${pager(pages)}`;
}
function pager(pages){
  if(pages<=1)return"";let nums=[];
  for(let p=1;p<=pages;p++){if(p===1||p===pages||Math.abs(p-st.page)<=1)nums.push(p);else if(nums[nums.length-1]!=="…")nums.push("…");}
  return `<div class="pager"><button data-p="${st.page-1}" ${st.page===1?"disabled":""}>‹</button>
    ${nums.map(p=>p==="…"?`<span class="ell">…</span>`:`<button data-p="${p}" class="${p===st.page?"on":""}">${p}</button>`).join("")}
    <button data-p="${st.page+1}" ${st.page===pages?"disabled":""}>›</button></div>`;
}
function toConcept(name){st.view="creatives";st.concept=name;st.format="all";st.page=1;renderToolbar();renderContent();window.scrollTo({top:0,behavior:"smooth"});}
function wire(){
  document.querySelectorAll(".acc-h").forEach(el=>el.onclick=()=>el.parentElement.classList.toggle("open"));
  document.querySelectorAll(".pager button[data-p]").forEach(b=>b.onclick=()=>{st.page=+b.dataset.p;renderContent();window.scrollTo({top:0,behavior:"smooth"});});
  document.querySelectorAll(".copy").forEach(b=>b.onclick=e=>{e.stopPropagation();navigator.clipboard&&navigator.clipboard.writeText(b.dataset.copy);const t=b.textContent;b.textContent="copied";setTimeout(()=>b.textContent=t,1200);});
  document.querySelectorAll("[data-con]").forEach(el=>el.onclick=()=>toConcept(el.dataset.con));
}

/* ---------- drawer ---------- */
function drSec(label,text,cls){if(!text)return"";return `<div class="dr-sec ${cls||""}"><div class="l">${label}<button class="copy" data-copy="${esc(text).replace(/"/g,"&quot;")}">copy</button></div><p>${esc(text)}</p></div>`;}
function openDrawer(c){
  if(!c)return;
  const media=c.type==="video"
    ? (c.src
        ? `<div class="dr-media"><video controls autoplay muted ${c.thumb?`poster="${M(c.thumb)}"`:""}><source src="${M(c.src)}" type="video/mp4"></video></div>`
        : `<div class="dr-media"><img src="${M(c.thumb)}"></div>`)
    : `<div class="dr-media"><img src="${M(c.src)}"></div>`;
  const analyzed=c.blurb||c.brief||c.demi_action;
  const body=analyzed?`${c.concept?`<span class="dr-chip">${esc(c.concept)}</span>`:""}
       ${drSec("What it targets",c.blurb)}${drSec("Creative brief",c.brief)}${drSec("→ Demi version to spin up",c.demi_action,"demi")}`
    :`<div class="dr-pending">Per-creative analysis pending for this one.</div>`;
  $("#drawer").innerHTML=`<div class="dr-head"><span class="ftag2 ${c.type}">${c.type==="video"?"▶ Video":"▦ Static"}</span>
      <h3>${esc(compName(c.competitor))}${c.dur?` · ${c.dur}s`:""}</h3><button class="x" id="drClose">✕</button></div>
    <div class="dr-body">${media}${body}<div class="dr-meta">${esc(c.first_seen||"")} · asset ${esc(c.asset)}</div></div>`;
  $("#drawer").classList.remove("hidden");$("#drawerBackdrop").classList.remove("hidden");
  $("#drClose").onclick=closeDrawer;$("#drawerBackdrop").onclick=closeDrawer;
  document.querySelectorAll("#drawer .copy").forEach(b=>b.onclick=e=>{e.stopPropagation();navigator.clipboard?.writeText(b.dataset.copy);b.textContent="copied";setTimeout(()=>b.textContent="copy",1200);});
}
function closeDrawer(){$("#drawer").classList.add("hidden");$("#drawerBackdrop").classList.add("hidden");}

/* ---------- modal ---------- */
function openModal(){$("#modalMsg").textContent="";$("#modalMsg").className="modal-msg";$("#addForm").reset();$("#addForm").country.value="US";$("#modal").classList.remove("hidden");$("#addForm").name.focus();}
function closeModal(){$("#modal").classList.add("hidden");}
function toast(html){const t=$("#toast");t.innerHTML=html;t.classList.remove("hidden");setTimeout(()=>t.classList.add("hidden"),6000);}
$("#addBtn").onclick=openModal;$("#modalClose").onclick=closeModal;$("#modalCancel").onclick=closeModal;
$("#modal").onclick=e=>{if(e.target===$("#modal"))closeModal();};
$("#addForm").onsubmit=async e=>{
  e.preventDefault();const f=e.target,btn=$("#modalSave"),msg=$("#modalMsg");
  btn.disabled=true;btn.textContent="Adding…";msg.className="modal-msg";msg.textContent="";
  try{
    const r=await fetch("/api/competitors",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({name:f.name.value,page:f.page.value,country:f.country.value,category:f.category.value})});
    const res=await r.json();
    if(!res.ok){msg.textContent=res.error||"Could not add.";btn.disabled=false;btn.textContent="Add & queue scan";return;}
    closeModal();await load();go(res.competitor.slug);
    toast(`Added <b>${esc(res.competitor.name)}</b>. Run <code>/scan ${esc(res.competitor.slug)}</code> to pull their ads.`);
  }catch(err){msg.textContent="Server error: "+err.message;}
  btn.disabled=false;btn.textContent="Add & queue scan";
};
document.addEventListener("keydown",e=>{if(e.key==="Escape"){closeDrawer();closeModal();}});

function renderStudio(){
  const jobs=DATA.studio||[];
  $("#topbar").innerHTML=`<div class="tb-row"><h1 class="tb-title">Demi Studio</h1><span class="badge pending">Preview</span>
      <span class="tb-cat">On-brand creatives generated from competitor intel</span></div>
    <div class="tb-sub">Each is a Demi version of a winning competitor concept. These are composite mockups (placeholder branding + brand-gradient stand-in scenes); real generation uses Masonry once authed. See studio/STATUS.md.</div>`;
  $("#toolbar").innerHTML="";
  if(!jobs.length){$("#content").innerHTML=`<div class="empty"><div class="big">No creatives yet</div>Run <code>python3 studio/scripts/pipeline.py</code> to populate this.</div>`;return;}
  $("#content").innerHTML=`<div class="section-h">${jobs.length} generated creatives</div><div class="feed">`+
    jobs.map(j=>{
      const media=j.type==="video"
        ? `<div class="row-media"><span class="ftag video">▶ Video</span><video controls preload="none"><source src="${M(j.src)}" type="video/mp4"></video></div>`
        : `<div class="row-media static"><span class="ftag static">▦ Static</span><img loading="lazy" src="${M(j.src)}"></div>`;
      const c=j.copy||{};
      return `<div class="row">${media}<div class="row-info">
        <div class="row-top"><span class="cchip">${esc(j.concept)}</span><span class="row-meta">${j.demo?"demo · ":""}${esc(j.model)} · ${esc(j.job_id)}</span></div>
        <div class="seg"><div class="l">Headline</div><p style="font-size:17px;font-weight:700;color:var(--ink)">${esc(c.headline||"")}</p></div>
        ${c.cta?`<div class="seg"><div class="l">CTA</div><p>${esc(c.cta)}${c.domain?" · "+esc(c.domain):""}</p></div>`:""}
        ${j.demi_action?`<div class="seg demi"><div class="l">→ Why this (from intel)</div><p>${esc(j.demi_action)}</p></div>`:""}
      </div></div>`;
    }).join("")+`</div>`;
}
function renderAll(){
  renderNav();
  if(st.competitor==="__home"){renderHome();return;}
  if(st.competitor==="__studio"){renderStudio();return;}
  renderTopbar();renderToolbar();renderContent();
}
if(STATIC){const a=document.getElementById("addBtn"); if(a)a.style.display="none";}
load();
