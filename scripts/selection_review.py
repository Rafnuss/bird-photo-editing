#!/usr/bin/env python3
"""Interactive selection review for bird photo series (standard library only).

Usage:
  python3 selection_review.py build <workdir>          # write <workdir>/index.html only
  python3 selection_review.py serve <workdir> [--port 8765]
      # write index.html, serve <workdir> on 127.0.0.1, wait for "Validate & submit",
      # write decisions.json (+ decisions-<timestamp>.json) and exit 0.

<workdir>/series.json:
{
  "title": "Mexico 2026 - duplicates, batch 1",
  "series": [
    {
      "id": "s001",
      "species": "Least Sandpiper",          # common name
      "code": "leasan",                       # optional eBird code
      "checklist": "S413843992",              # optional
      "place": "Playon de Chuburna Puerto",    # optional
      "time": "2026-11-28 16:45",              # optional, local time of the first photo
      "note": "3 near-identical bursts",       # optional, shown under the title
      "photos": [
        {"id": 1503, "file": "RN0_7856", "thumb": "thumbs/RN0_7856.jpg",
         "time": "16:45:12", "pick": true, "suggest": "keep",
         "reason": "best eye", "group": "a",   # group = near-duplicate cluster (optional)
         "raw": "/path/RN0_7856.NEF",          # optional: full-resolution viewer source
         "rotate": 0,                          # optional: degrees clockwise to display upright
         "crop": [0.1, 0.2, 0.8, 0.9, 0]}      # optional: Lightroom CropLeft/Top/Right/Bottom/Angle
      ]
    }
  ]
}

Full-resolution viewer (serve mode only): GET /full/<id>.jpg extracts the raw file's embedded
full-size JPEG (exiftool -JpgFromRaw, else PreviewImage; JPEG/TIFF files are used as they are),
rotates it with sips if "rotate" is set, and caches it in <workdir>/full/. It is the camera's
unedited, uncropped image: the right thing for judging focus. The Lightroom crop is drawn on top.

decisions.json:
{"submitted": "<iso time>", "title": ..., "keep": [ids], "drop": [ids],
 "series": {"s001": {"keep": [...], "drop": [...]}}, "changed_from_suggestion": [ids]}
"""
import html
import json
import re
import shutil
import subprocess
import sys
import threading
from collections import defaultdict
from urllib.parse import urlsplit
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
:root{--bg:#f6f5f2;--card:#fff;--ink:#1d1d1b;--muted:#6b6a66;--line:#dddbd5;--keep:#1f7a4d;--keep-bg:#e3f2ea;--drop:#9a9893;--accent:#b5462e;--sugg:#c98a12}
@media (prefers-color-scheme:dark){:root{--bg:#161615;--card:#222220;--ink:#ecebe7;--muted:#a3a19b;--line:#3a3936;--keep:#5cc492;--keep-bg:#1b3328;--drop:#6d6b66;--accent:#e07a5f;--sugg:#e5b04a}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
header{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);padding:12px 16px;display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center}
h1{font-size:17px;margin:0;flex:1 1 260px}
.stats{color:var(--muted);font-variant-numeric:tabular-nums}
.stats b{color:var(--ink)}
button{font:inherit;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:7px;padding:6px 11px;cursor:pointer}
button:hover{border-color:var(--muted)}
button.primary{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:600}
main{padding:12px 16px 80px;max-width:1500px;margin:0 auto}
.help{color:var(--muted);margin:4px 0 14px}
section{background:var(--card);border:1px solid var(--line);border-radius:10px;margin:0 0 16px;padding:12px}
section h2{font-size:16px;margin:0}
.meta{color:var(--muted);font-size:13px}
.shead{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:baseline;margin-bottom:10px}
.shead .count{margin-left:auto;font-variant-numeric:tabular-nums}
.shead .tools{display:flex;gap:6px;flex-wrap:wrap}
.shead .tools button{padding:3px 8px;font-size:13px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(var(--tile,220px),1fr));gap:10px}
.ph{position:relative;border:3px solid transparent;border-radius:8px;overflow:hidden;cursor:pointer;background:var(--bg);user-select:none}
.ph img{display:block;width:100%;aspect-ratio:3/2;object-fit:contain;background:#000}
.ph .cap{padding:5px 7px;font-size:12px;line-height:1.35}
.ph .cap .r{color:var(--muted)}
.ph.keep{border-color:var(--keep);background:var(--keep-bg)}
.ph.drop img{opacity:.38;filter:grayscale(.6)}
.ph.drop .cap{color:var(--drop)}
.badge{position:absolute;top:6px;left:6px;font-size:11px;font-weight:700;padding:2px 6px;border-radius:5px;background:rgba(0,0,0,.6);color:#fff}
.ph.keep .badge{background:var(--keep)}
.flags{position:absolute;top:6px;right:6px;display:flex;gap:4px}
.flags span{font-size:11px;padding:2px 6px;border-radius:5px;background:rgba(0,0,0,.6);color:#fff}
.flags .chg{background:var(--sugg);color:#000}
.grp{font-size:11px;color:var(--muted)}
.flags .vw{cursor:zoom-in;background:rgba(0,0,0,.75);font-size:13px;padding:1px 7px}
.flags .vw:hover{background:#fff;color:#000}
#viewer{position:fixed;inset:0;background:#0d0d0c;color:#eee;display:none;flex-direction:column;z-index:30}
#vbar{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;padding:7px 12px;border-bottom:1px solid #333;font-size:14px}
#vbar button{background:#2a2a28;color:#eee;border-color:#444;padding:3px 9px;font-size:13px}
#vbar button.on{background:#e8e6e1;color:#111;border-color:#e8e6e1}
#vbar .grp2{display:flex;gap:3px;align-items:center}
#vtitle{font-weight:600}
#vpos,#vhelp{color:#9a9893;font-size:12.5px}
#vhelp{flex-basis:100%}
#panes{flex:1;display:grid;gap:4px;padding:4px;min-height:0}
.pane{display:flex;flex-direction:column;min-width:0;min-height:0;border:3px solid #444;border-radius:6px;overflow:hidden}
.pane.keep{border-color:var(--keep)}
.pane.act{outline:1px solid #888}
.stage{position:relative;flex:1;overflow:hidden;background:#000;cursor:zoom-in;touch-action:none}
.stage.zoomed{cursor:grab}
.layer{position:absolute}
.layer img{width:100%;height:100%;display:block;user-select:none;-webkit-user-drag:none}
.cropbox{position:absolute;border:1.5px dashed rgba(255,214,0,.95);box-shadow:0 0 0 100000px rgba(0,0,0,.4);pointer-events:none;display:none}
.ld{position:absolute;left:8px;top:8px;font-size:12px;background:rgba(0,0,0,.65);padding:2px 7px;border-radius:4px}
.pcap{padding:5px 8px;font-size:12.5px;background:#1a1a19;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pcap .r{color:#9a9893}
.pcap .zl{color:#9a9893;float:right;margin-left:8px}
.pcap .kp{font-size:12px;font-weight:700;padding:2px 9px;margin-right:6px;border:0;border-radius:5px;background:#555;color:#ddd}
.pane.keep .kp{background:var(--keep);color:#fff}
#done{display:none;background:var(--keep-bg);border:1px solid var(--keep);padding:12px;border-radius:8px;margin-bottom:14px}
@media (max-width:600px){.grid{grid-template-columns:repeat(2,1fr)}header{padding:10px 16px}}
</style></head><body>
<header>
  <h1>__TITLE__</h1>
  <div class="stats">Keep <b id="nk">0</b> · drop <b id="nd">0</b> · changes vs current picks: <b id="nc">0</b> · your edits to suggestion: <b id="ne">0</b></div>
  <label class="stats"><input type="checkbox" id="multi" onchange="filt()"> only series with 2+ photos</label>
  <label class="stats"><input type="checkbox" id="chg" onchange="filt()"> only series with a suggested drop</label>
  <label class="stats">tile size <input type="range" min="160" max="560" value="220" oninput="document.documentElement.style.setProperty('--tile', this.value + 'px')"></label>
  <button onclick="setAll('suggest')">Reset to suggestion</button>
  <button onclick="setAll('current')">Reset to current picks</button>
  <button class="primary" onclick="submit()">Validate &amp; submit</button>
</header>
<main>
  <div id="done"></div>
  <p class="help">Green = keep (stays or becomes <b>Pick</b>). Grey = drop (becomes <b>unflagged</b>, not rejected). Click a photo to toggle. <b>⤢</b> (or shift+click) opens it at full resolution; <b>compare</b> on a series shows frames side by side with linked zoom. <b>P</b> = currently picked in Lightroom, orange = differs from the current flag.</p>
  <div id="list"></div>
</main>
<div id="viewer">
  <div id="vbar">
    <span id="vtitle"></span><span id="vpos"></span>
    <span class="grp2"><button onclick="step(-1)" title="previous (←)">◀</button><button onclick="step(1)" title="next (→)">▶</button></span>
    <span class="grp2">side by side <button data-n="1" onclick="setN(1)">1</button><button data-n="2" onclick="setN(2)">2</button><button data-n="3" onclick="setN(3)">3</button><button data-n="4" onclick="setN(4)">4</button></span>
    <span class="grp2"><button id="bsrcf" onclick="setSrc('full')" title="camera image, full resolution, unedited (E)">original full-res</button><button id="bsrce" onclick="setSrc('edit')" title="Lightroom render, small (E)">Lightroom edit</button></span>
    <button id="bcrop" onclick="V.crop=!V.crop;paintPanes()" title="Lightroom crop frame (C)">crop frame</button>
    <button id="bsync" onclick="V.sync=!V.sync;if(V.sync)V.views.fill({...V.views[V.active]}).forEach((v,i,a)=>a[i]={...v});paintPanes();layoutAll()" title="link zoom and pan across panes (S)">link zoom</button>
    <span class="grp2"><button onclick="zoomTo('fit')" title="Z toggles">fit</button><button onclick="zoomTo('100')">100%</button></span>
    <button onclick="closeViewer()" style="margin-left:auto" title="Esc">✕ close</button>
    <span id="vhelp">Click image = 100% at that point / back to fit · drag = pan · pinch or ctrl+scroll = zoom, scroll = pan · + − zoom · ← → next frame (zoom kept) · ↑ ↓ previous/next series · 1–4 panes · K or space = keep/drop the pane under the mouse · E original/edit · C crop · Esc close</span>
  </div>
  <div id="panes"></div>
</div>
<script>
const DATA = __DATA__;
const FULL = __FULL__;   // true when served: /full/<id>.jpg gives the full-resolution camera image
const state = {};   // id -> true(keep)/false(drop)
const byId = {};
DATA.series.forEach(s => s.photos.forEach(p => { byId[p.id] = {p, s}; state[p.id] = p.suggest === 'keep'; }));
try { const saved = JSON.parse(localStorage.getItem('selrev:' + DATA.title) || 'null');
      if (saved) Object.keys(saved).forEach(k => { if (k in state) state[k] = saved[k]; }); } catch (e) {}
function esc(t){return String(t ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function render(){
  const list = document.getElementById('list'); list.innerHTML = '';
  DATA.series.forEach(s => {
    const sec = document.createElement('section'); sec.id = 's-' + s.id;
    const meta = [s.code, s.place, s.time, s.checklist].filter(Boolean).map(esc).join(' · ');
    sec.innerHTML = `<div class="shead"><h2>${esc(s.species)}</h2><span class="meta">${meta}</span>
      <span class="tools"><button data-a="compare">compare</button><button data-a="suggest">suggested</button><button data-a="all">keep all</button><button data-a="none">keep none</button></span>
      <span class="count meta" id="c-${esc(s.id)}"></span></div>${s.note ? `<div class="meta" style="margin:-4px 0 8px">${esc(s.note)}</div>` : ''}<div class="grid"></div>`;
    sec.querySelectorAll('.tools button').forEach(b => b.onclick = () => {
      if (b.dataset.a === 'compare') { openViewer(s, 0, Math.min(3, s.photos.length)); return; }
      s.photos.forEach(p => state[p.id] = b.dataset.a === 'all' ? true : b.dataset.a === 'none' ? false : p.suggest === 'keep');
      update();
    });
    const grid = sec.querySelector('.grid');
    s.photos.forEach((p, idx) => {
      const d = document.createElement('div'); d.className = 'ph'; d.dataset.id = p.id;
      d.innerHTML = `<img loading="lazy" src="${esc(p.thumb)}" alt="${esc(p.file)}"><span class="badge"></span>
        <div class="flags">${p.pick ? '<span>P</span>' : ''}<span class="chg" style="display:none">change</span><span class="vw" title="view full resolution">⤢</span></div>
        <div class="cap"><b>${esc(p.file)}</b> ${esc(p.time)} ${p.group ? `<span class="grp">· group ${esc(p.group)}</span>` : ''}<br><span class="r">${esc(p.reason)}</span></div>`;
      d.onclick = e => {
        if (e.shiftKey || e.target.classList.contains('vw')) { openViewer(s, idx, 1); return; }
        state[p.id] = !state[p.id]; update();
      };
      grid.appendChild(d);
    });
    list.appendChild(sec);
  });
  update();
}
function update(){
  let nk = 0, nd = 0, nc = 0, ne = 0;
  document.querySelectorAll('.ph').forEach(d => {
    const {p} = byId[d.dataset.id]; const k = state[p.id];
    d.className = 'ph ' + (k ? 'keep' : 'drop');
    d.querySelector('.badge').textContent = k ? 'KEEP' : 'drop';
    const changed = k !== !!p.pick; d.querySelector('.chg').style.display = changed ? '' : 'none';
    k ? nk++ : nd++; if (changed) nc++; if (k !== (p.suggest === 'keep')) ne++;
  });
  DATA.series.forEach(s => { const k = s.photos.filter(p => state[p.id]).length;
    const el = document.getElementById('c-' + s.id); el.textContent = `${k} / ${s.photos.length} kept`;
    el.style.color = k === 0 ? 'var(--accent)' : ''; });
  for (const [id, v] of [['nk', nk], ['nd', nd], ['nc', nc], ['ne', ne]]) document.getElementById(id).textContent = v;
  try { localStorage.setItem('selrev:' + DATA.title, JSON.stringify(state)); } catch (e) {}
}
function filt(){
  const m = document.getElementById('multi').checked, c = document.getElementById('chg').checked;
  DATA.series.forEach(s => { const el = document.getElementById('s-' + s.id);
    const hide = (m && s.photos.length < 2) || (c && !s.photos.some(p => p.suggest !== 'keep'));
    el.style.display = hide ? 'none' : ''; });
}
function setAll(mode){ DATA.series.forEach(s => s.photos.forEach(p => state[p.id] = mode === 'current' ? !!p.pick : p.suggest === 'keep')); update(); }
function decisions(){
  const out = {submitted: new Date().toISOString(), title: DATA.title, keep: [], drop: [], series: {}, changed_from_suggestion: []};
  DATA.series.forEach(s => { const o = {keep: [], drop: []};
    s.photos.forEach(p => { (state[p.id] ? o.keep : o.drop).push(p.id); (state[p.id] ? out.keep : out.drop).push(p.id);
      if (state[p.id] !== (p.suggest === 'keep')) out.changed_from_suggestion.push(p.id); });
    out.series[s.id] = o; });
  return out;
}
async function submit(){
  const empty = DATA.series.filter(s => !s.photos.some(p => state[p.id]));
  if (empty.length && !confirm(`${empty.length} series would have no photo kept (${empty.map(s => s.species).join(', ')}). Submit anyway?`)) return;
  const d = decisions(); const box = document.getElementById('done');
  try {
    const r = await fetch('submit', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(d)});
    if (!r.ok) throw new Error(r.status);
    box.innerHTML = `<b>Submitted.</b> ${d.keep.length} to keep, ${d.drop.length} to drop. Claude will now apply the flags in Lightroom. You can close this page.`;
  } catch (e) {
    const url = URL.createObjectURL(new Blob([JSON.stringify(d, null, 1)], {type: 'application/json'}));
    box.innerHTML = `The local server is not running, so nothing was sent. <a download="decisions.json" href="${url}">Download decisions.json</a> and save it in the review folder, then tell Claude.`;
  }
  box.style.display = 'block'; window.scrollTo(0, 0);
}

// ---------- full-resolution viewer / side-by-side compare ----------
const V = {s: null, i: 0, want: 1, n: 1, src: FULL ? 'full' : 'edit', crop: true, sync: true, active: 0, views: []};
function fullUrl(p){ return FULL && p.raw ? `full/${p.id}.jpg` : (p.full || p.thumb); }
function resetViews(){ V.views = [0, 1, 2, 3].map(() => ({z: 1, cx: .5, cy: .5})); }
function vw(k){ return V.sync ? V.views[0] : V.views[k]; }
function panes(){ return [...document.querySelectorAll('#panes .pane')]; }
function openViewer(s, i, n){
  V.s = s; V.want = n || V.want; V.n = Math.min(V.want, s.photos.length);
  V.i = Math.max(0, Math.min(i, s.photos.length - V.n)); V.active = 0; resetViews();
  document.getElementById('viewer').style.display = 'flex'; document.body.style.overflow = 'hidden'; drawPanes();
}
function closeViewer(){
  document.getElementById('viewer').style.display = 'none'; document.body.style.overflow = '';
  const t = V.s && document.querySelector(`.ph[data-id="${V.s.photos[V.i + V.active].id}"]`);
  if (t) t.scrollIntoView({block: 'center'});
}
function isOpen(){ return document.getElementById('viewer').style.display === 'flex'; }
function drawPanes(){
  const box = document.getElementById('panes'), s = V.s; box.innerHTML = '';
  box.style.gridTemplateColumns = `repeat(${V.n}, minmax(0, 1fr))`;
  for (let k = 0; k < V.n; k++) {
    const p = s.photos[V.i + k], pane = document.createElement('div');
    pane.className = 'pane'; pane.dataset.k = k; pane._p = p; pane._natW = 0;
    pane._aspect = V.src === 'full' && (p.rotate || 0) % 180 ? 2 / 3 : 3 / 2;
    pane.innerHTML = `<div class="stage"><div class="layer"><img class="im" alt="" draggable="false"><div class="cropbox"></div></div><div class="ld">loading ${V.src === 'full' ? 'full resolution' : 'Lightroom preview'}…</div></div>
      <div class="pcap"><button class="kp"></button><b>${esc(p.file)}</b> ${esc(p.time)}${p.group ? ' · group ' + esc(p.group) : ''} <span class="r">${esc(p.reason)}</span><span class="zl"></span></div>`;
    const im = pane.querySelector('.im');
    im.onload = () => { pane._aspect = im.naturalWidth / im.naturalHeight; pane._natW = im.naturalWidth;
      pane.querySelector('.ld').style.display = 'none'; layoutAll(); };
    im.onerror = () => { pane.querySelector('.ld').textContent = 'could not load this image'; };
    im.src = V.src === 'full' ? fullUrl(p) : p.thumb;
    pane.querySelector('.kp').onclick = e => { e.stopPropagation(); state[p.id] = !state[p.id]; update(); paintPanes(); };
    pane.onmouseenter = () => { V.active = k; paintPanes(); };
    wireStage(pane); box.appendChild(pane);
  }
  document.getElementById('vtitle').textContent = [s.species, s.place, s.time].filter(Boolean).join(' · ');
  document.getElementById('vpos').textContent = (V.n === 1 ? `${V.i + 1}` : `${V.i + 1}–${V.i + V.n}`) + ` of ${s.photos.length}`;
  paintPanes(); layoutAll();
  for (const p of s.photos.slice(V.i + V.n, V.i + 2 * V.n)) if (V.src === 'full') new Image().src = fullUrl(p);
}
function paintPanes(){
  panes().forEach(pane => {
    const p = pane._p, k = state[p.id];
    pane.classList.toggle('keep', k); pane.classList.toggle('act', V.n > 1 && +pane.dataset.k === V.active);
    pane.querySelector('.kp').textContent = k ? 'KEEP ✓' : 'drop';
    const cb = pane.querySelector('.cropbox'), c = p.crop;
    const show = V.src === 'full' && V.crop && c && !(p.rotate || 0) && !(c[0] <= 0 && c[1] <= 0 && c[2] >= 1 && c[3] >= 1);
    cb.style.display = show ? 'block' : 'none';
    if (show) Object.assign(cb.style, {left: c[0] * 100 + '%', top: c[1] * 100 + '%', width: (c[2] - c[0]) * 100 + '%',
      height: (c[3] - c[1]) * 100 + '%', transform: c[4] ? `rotate(${-c[4]}deg)` : ''});
  });
  document.querySelectorAll('#vbar [data-n]').forEach(b => b.classList.toggle('on', +b.dataset.n === V.n));
  document.getElementById('bsrcf').classList.toggle('on', V.src === 'full');
  document.getElementById('bsrce').classList.toggle('on', V.src === 'edit');
  document.getElementById('bsrcf').style.display = FULL ? '' : 'none';
  document.getElementById('bcrop').classList.toggle('on', V.crop);
  document.getElementById('bsync').classList.toggle('on', V.sync);
}
function layout(pane){
  const st = pane.querySelector('.stage'), L = pane.querySelector('.layer'), W = st.clientWidth, H = st.clientHeight, a = pane._aspect;
  let fw = W, fh = W / a; if (fh > H) { fh = H; fw = H * a; }
  const v = vw(+pane.dataset.k), w = fw * v.z, h = fh * v.z;
  const x = w > W ? Math.min(0, Math.max(W - w, W / 2 - v.cx * w)) : (W - w) / 2;
  const y = h > H ? Math.min(0, Math.max(H - h, H / 2 - v.cy * h)) : (H - h) / 2;
  if (w > W) v.cx = (W / 2 - x) / w; if (h > H) v.cy = (H / 2 - y) / h;
  Object.assign(L.style, {left: x + 'px', top: y + 'px', width: w + 'px', height: h + 'px'});
  pane._g = {W, H, fw, fh, w, h, x, y}; st.classList.toggle('zoomed', v.z > 1.01);
  pane.querySelector('.zl').textContent = pane._natW ? Math.round(100 * w * devicePixelRatio / pane._natW) + '%' : '';
}
function layoutAll(){ panes().forEach(layout); }
function z100(pane){ return pane._natW ? Math.max(1, pane._natW / (pane._g.fw * devicePixelRatio)) : 4; }
function zoomAt(pane, z, mx, my){   // keep the image point under (mx, my) in place
  const g = pane._g, v = vw(+pane.dataset.k), u = (mx - g.x) / g.w, t = (my - g.y) / g.h;
  v.z = Math.max(1, Math.min(z100(pane) * 4, z));
  v.cx = u - (mx - g.W / 2) / (g.fw * v.z); v.cy = t - (my - g.H / 2) / (g.fh * v.z); layoutAll();
}
function zoomTo(what){
  const targets = V.sync ? [panes()[0]] : panes();
  targets.forEach(pn => { if (!pn) return; const v = vw(+pn.dataset.k);
    if (what === 'fit') { v.z = 1; v.cx = .5; v.cy = .5; layoutAll(); } else zoomAt(pn, z100(pn), pn._g.W / 2, pn._g.H / 2); });
}
let drag = null;
function wireStage(pane){
  const st = pane.querySelector('.stage');
  st.addEventListener('pointerdown', e => { if (e.button !== 0) return; e.preventDefault();
    drag = {pane, x: e.clientX, y: e.clientY, moved: false}; V.active = +pane.dataset.k; });
  st.addEventListener('wheel', e => { e.preventDefault(); const r = st.getBoundingClientRect();
    if (e.ctrlKey || e.metaKey) zoomAt(pane, vw(+pane.dataset.k).z * Math.exp(-e.deltaY * 0.01), e.clientX - r.left, e.clientY - r.top);
    else { const v = vw(+pane.dataset.k), g = pane._g; v.cx += e.deltaX / g.w; v.cy += e.deltaY / g.h; layoutAll(); }
  }, {passive: false});
}
window.addEventListener('pointermove', e => {
  if (!drag) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
  if (!drag.moved && Math.hypot(dx, dy) < 4) return;
  drag.moved = true; drag.x = e.clientX; drag.y = e.clientY;
  const v = vw(+drag.pane.dataset.k), g = drag.pane._g; v.cx -= dx / g.w; v.cy -= dy / g.h; layoutAll();
});
window.addEventListener('pointerup', e => {
  if (!drag) return; const d = drag; drag = null; if (d.moved) return;
  const pn = d.pane, v = vw(+pn.dataset.k), r = pn.querySelector('.stage').getBoundingClientRect();
  if (v.z > 1.01) { v.z = 1; v.cx = .5; v.cy = .5; layoutAll(); } else zoomAt(pn, z100(pn), e.clientX - r.left, e.clientY - r.top);
});
function visibleSeries(){ return DATA.series.filter(s => document.getElementById('s-' + s.id).style.display !== 'none'); }
function jumpSeries(d, toEnd){
  const vis = visibleSeries(), j = vis.indexOf(V.s) + d; if (j < 0 || j >= vis.length) return;
  const s = vis[j]; openViewer(s, toEnd ? s.photos.length : 0, V.want);
}
function step(d){
  const i = V.i + d;
  if (i >= 0 && i + V.n <= V.s.photos.length) { V.i = i; drawPanes(); } else jumpSeries(d, d < 0);
}
function setN(n){ V.want = n; V.n = Math.min(n, V.s.photos.length); V.i = Math.max(0, Math.min(V.i, V.s.photos.length - V.n)); V.active = 0; drawPanes(); }
function setSrc(src){ if (src === 'full' && !FULL) return; V.src = src; resetViews(); drawPanes(); }
document.addEventListener('keydown', e => {
  if (!isOpen() || e.metaKey || e.altKey) return; const k = e.key;
  if (k === 'Escape') closeViewer();
  else if (k === 'ArrowRight') step(1); else if (k === 'ArrowLeft') step(-1);
  else if (k === 'ArrowDown' || k === 'PageDown') jumpSeries(1); else if (k === 'ArrowUp' || k === 'PageUp') jumpSeries(-1);
  else if ('1234'.includes(k) && k.length === 1) setN(+k);
  else if (k === ' ' || k === 'k' || k === 'K') { const p = V.s.photos[V.i + V.active]; state[p.id] = !state[p.id]; update(); paintPanes(); }
  else if (k === 'z' || k === 'Z') zoomTo(vw(V.active).z > 1.01 ? 'fit' : '100');
  else if (k === '+' || k === '=') { const pn = panes()[V.active]; zoomAt(pn, vw(V.active).z * 1.5, pn._g.W / 2, pn._g.H / 2); }
  else if (k === '-' || k === '_') { const pn = panes()[V.active]; zoomAt(pn, vw(V.active).z / 1.5, pn._g.W / 2, pn._g.H / 2); }
  else if (k === 'e' || k === 'E') setSrc(V.src === 'full' ? 'edit' : 'full');
  else if (k === 'c' || k === 'C') { V.crop = !V.crop; paintPanes(); }
  else if (k === 's' || k === 'S') document.getElementById('bsync').click();
  else return;
  e.preventDefault();
});
window.addEventListener('resize', () => { if (isOpen()) layoutAll(); });
render();
</script></body></html>"""


def build(workdir: Path, full: bool = False) -> Path:
    data = json.loads((workdir / "series.json").read_text())
    title = data.get("title", "Selection review")
    page = (PAGE.replace("__TITLE__", html.escape(title))
                .replace("__FULL__", "true" if full else "false")
                .replace("__DATA__", json.dumps(data).replace("</", "<\\/")))
    out = workdir / "index.html"
    out.write_text(page)
    n = sum(len(s["photos"]) for s in data["series"])
    print(f"wrote {out} ({len(data['series'])} series, {n} photos)", flush=True)
    return out


EXIFTOOL = shutil.which("exiftool") or "/opt/homebrew/bin/exiftool"
SIPS = shutil.which("sips")


def make_full(raw: Path, rotate: int, out: Path) -> None:
    """Write the full-size camera JPEG for one photo to `out` (atomic)."""
    out.parent.mkdir(exist_ok=True)
    tmp = out.with_suffix(".tmp.jpg")
    if raw.suffix.lower() in (".jpg", ".jpeg", ".tif", ".tiff", ".png"):
        shutil.copyfile(raw, tmp)
    else:
        for tag in ("-JpgFromRaw", "-PreviewImage", "-OtherImage"):
            data = subprocess.run([EXIFTOOL, "-b", tag, str(raw)], capture_output=True).stdout
            if len(data) > 100_000:
                tmp.write_bytes(data)
                break
        else:
            return
    if rotate % 360 and SIPS:
        subprocess.run([SIPS, "-r", str(rotate % 360), str(tmp)], capture_output=True)
    tmp.replace(out)


def serve(workdir: Path, port: int) -> None:
    build(workdir, full=True)
    data = json.loads((workdir / "series.json").read_text())
    raws = {str(p["id"]): (Path(p["raw"]), int(p.get("rotate") or 0))
            for s in data["series"] for p in s["photos"] if p.get("raw")}
    locks = defaultdict(threading.Lock)

    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=str(workdir), **kw)

        def log_message(self, *a):
            pass

        def do_GET(self):
            m = re.fullmatch(r"/full/(\d+)\.jpg", urlsplit(self.path).path)
            if m:   # only photos listed in series.json can be served
                pid = m.group(1)
                if pid not in raws:
                    self.send_error(404)
                    return
                out = workdir / "full" / f"{pid}.jpg"
                with locks[pid]:
                    if not out.exists():
                        try:
                            make_full(*raws[pid], out)
                        except Exception as e:  # noqa: BLE001
                            print(f"full {pid}: {e}", flush=True)
                if not out.exists():
                    self.send_error(404)
                    return
            super().do_GET()

        def do_POST(self):
            if self.path.rstrip("/") != "/submit":
                self.send_error(404)
                return
            body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            dec = json.loads(body)
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            for name in ("decisions.json", f"decisions-{stamp}.json"):
                (workdir / name).write_text(json.dumps(dec, indent=1))
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"ok":true}')
            print(f"SUBMITTED keep={len(dec['keep'])} drop={len(dec['drop'])} "
                  f"edited={len(dec['changed_from_suggestion'])} -> {workdir / 'decisions.json'}", flush=True)
            threading.Thread(target=httpd.shutdown, daemon=True).start()

    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"serving http://127.0.0.1:{port}/index.html  (waiting for submit)", flush=True)
    httpd.serve_forever()


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("build", "serve"):
        print(__doc__)
        sys.exit(2)
    wd = Path(sys.argv[2]).expanduser().resolve()
    p = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8765
    build(wd) if sys.argv[1] == "build" else serve(wd, p)
