"""
live_graph.py  —  Animated force-directed Markov chain web (canvas + vanilla JS).
Nodes drift under a small physics simulation, particles flow along edges at a
speed proportional to P(w'|w), and a "walker" samples the chain in real time.
"""
import json
from collections import Counter
import streamlit as st


HINT = '<div id="hint">DRAG NODES · HOVER TO INSPECT · CLICK TO JUMP WALKER</div>'


def live_graph(model, top_n=40, height=560, path=None, walker=True, overlay=None):
    """Render the live web. `path` (list of words) makes the walker trace that sequence.
    `overlay` is trusted app HTML drawn over the top-left corner instead of the hint."""
    freq = Counter({w: len(n) for w, n in model.transitions.items()})
    keep = {w for w, _ in freq.most_common(top_n)} | set(path or [])
    nodes = [{"id": w, "f": max(freq.get(w, 0), 1),
              "top": sorted(model.transition_probs.get(w, {}).items(), key=lambda x: -x[1])[:5]}
             for w in keep]
    edges = [{"s": u, "t": v, "p": p}
             for u, probs in model.transition_probs.items() if u in keep
             for v, p in probs.items() if v in keep and v != u]
    data = {"nodes": nodes, "edges": edges, "path": path or [], "walker": walker, "cx": 0.64 if overlay else 0.5}
    # Corpus is user-editable: stop a word like "</script>" from closing the tag
    payload = json.dumps(data).replace("</", "<\\/")
    page = _HTML.replace("__HINT__", f'<div id="ov">{overlay}</div>' if overlay else HINT)
    st.iframe(page.replace("__DATA__", payload).replace("__H__", str(height)), height=height + 4)


_HTML = r"""
<style>
  html,body{margin:0;background:transparent;font-family:'Space Mono',ui-monospace,monospace;}
  #wrap{position:relative;height:__H__px;border-radius:16px;overflow:hidden;
    border:1px solid rgba(0,245,212,.14);
    background:radial-gradient(ellipse at 20% 10%,rgba(123,97,255,.16),transparent 55%),
               radial-gradient(ellipse at 85% 90%,rgba(0,245,212,.12),transparent 55%),#080c17;}
  canvas{width:100%;height:100%;display:block;cursor:grab;touch-action:none;}
  canvas.drag{cursor:grabbing;}
  #tip{position:absolute;pointer-events:none;display:none;min-width:170px;padding:.6rem .75rem;
    background:rgba(13,19,33,.94);border:1px solid rgba(0,245,212,.3);border-radius:10px;
    color:#E2E8F0;font-size:11px;box-shadow:0 8px 30px rgba(0,0,0,.5);backdrop-filter:blur(6px);}
  #tip b{color:#00F5D4;font-size:13px;}
  .row{display:flex;align-items:center;gap:6px;margin-top:4px;}
  .row span:first-child{flex:0 0 70px;overflow:hidden;text-overflow:ellipsis;color:#CBD5E1;}
  .bar{height:5px;border-radius:3px;background:linear-gradient(90deg,#7B61FF,#00F5D4);}
  #hud{position:absolute;top:10px;right:10px;display:flex;gap:6px;}
  #hud button{background:rgba(13,19,33,.8);color:#00F5D4;border:1px solid rgba(0,245,212,.3);
    border-radius:999px;padding:4px 11px;font:inherit;font-size:11px;cursor:pointer;}
  #hud button:hover{background:rgba(0,245,212,.15);}
  #hint{position:absolute;top:12px;left:14px;color:#64748B;font-size:10px;letter-spacing:.08em;}
  #ov{position:absolute;top:26px;left:30px;max-width:min(520px,80%);pointer-events:none;
    text-shadow:0 2px 18px #080c17;}
  #ov .eyebrow{font-size:10px;font-weight:700;letter-spacing:.22em;color:#00F5D4;text-transform:uppercase;}
  #ov h1{font-family:'Syne','Segoe UI',sans-serif;font-weight:800;font-size:clamp(26px,4.4vw,46px);line-height:1.05;
    margin:.45rem 0 .6rem;background:linear-gradient(120deg,#00F5D4,#60A5FA 45%,#A78BFA 75%,#FF6B9D);
    -webkit-background-clip:text;background-clip:text;color:transparent;}
  #ov p{color:#94A3B8;font-size:12.5px;line-height:1.8;margin:0;}
  #ov p b{color:#E2E8F0;}
  #ticker{position:absolute;left:0;right:0;bottom:0;padding:.65rem 1rem;font-size:13px;
    color:#94A3B8;display:flex;justify-content:flex-end;gap:.6em;overflow:hidden;
    background:linear-gradient(0deg,rgba(8,12,23,.95),rgba(8,12,23,0));}
  #ticker .w{flex-shrink:0;}   /* newest word stays at the right edge; oldest scroll off the left */
  #ticker .now{color:#00F5D4;text-shadow:0 0 10px rgba(0,245,212,.8);}
</style>
<div id="wrap">
  <canvas id="c"></canvas>
  __HINT__
  <div id="hud"><button id="play">❚❚ walker</button><button id="shake">✦ shake</button></div>
  <div id="tip"></div>
  <div id="ticker"></div>
</div>
<script>
const D = __DATA__;
const cv = document.getElementById('c'), ctx = cv.getContext('2d');
const tip = document.getElementById('tip'), ticker = document.getElementById('ticker');
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
let W = 0, H = 0;
function resize(){
  const dpr = window.devicePixelRatio || 1;
  W = cv.clientWidth; H = cv.clientHeight;
  cv.width = W*dpr; cv.height = H*dpr; ctx.setTransform(dpr,0,0,dpr,0,0);
}
addEventListener('resize', resize); resize();

const idx = {};
const N = D.nodes.map((n,i) => { idx[n.id] = i; const a = i*2.399, r = 12*Math.sqrt(i+1);
  return {...n, x:W/2+Math.cos(a)*r, y:H/2+Math.sin(a)*r, vx:0, vy:0, out:[], ph:Math.random()*6.28, flash:0}; });
const maxF = Math.max(1, ...N.map(n => n.f));
N.forEach(n => n.r = 5 + 13*Math.sqrt(n.f/maxF));
const E = D.edges.map(e => ({a:N[idx[e.s]], b:N[idx[e.t]], p:e.p}));
E.forEach(e => e.a.out.push(e));
const pairs = new Set(E.map(e => e.a.id + '\u0001' + e.b.id));
E.forEach(e => e.bi = pairs.has(e.b.id + '\u0001' + e.a.id));
const deg = Math.max(1, ...N.map(n => n.out.length));
N.forEach(n => n.hue = 172 + 150*(n.out.length/deg));   // teal → purple → pink
const parts = [];
E.forEach(e => { for (let k = 0; k < (e.p > .3 ? 2 : 1); k++) parts.push({e, t:Math.random()}); });

// ── geometry: quadratic curve bowed sideways (more if the reverse edge exists) ──
function ctrl(e){
  const dx = e.b.x-e.a.x, dy = e.b.y-e.a.y, bow = e.bi ? .2 : .08;
  return [(e.a.x+e.b.x)/2 - dy*bow, (e.a.y+e.b.y)/2 + dx*bow];
}
function at(e, t, c){
  const u = 1-t;
  return [u*u*e.a.x + 2*u*t*c[0] + t*t*e.b.x, u*u*e.a.y + 2*u*t*c[1] + t*t*e.b.y];
}

// ── physics ──
function step(time){
  const L = Math.max(48, Math.min(W,H)*.95/Math.sqrt(N.length)), rep = L*L*.7;
  for (let i = 0; i < N.length; i++) for (let j = i+1; j < N.length; j++){
    const a = N[i], b = N[j]; let dx = a.x-b.x, dy = a.y-b.y;
    const d2 = Math.max(dx*dx+dy*dy, 30), d = Math.sqrt(d2), f = rep/d2;
    dx = dx/d*f; dy = dy/d*f; a.vx += dx; a.vy += dy; b.vx -= dx; b.vy -= dy;
  }
  for (const e of E){
    const dx = e.b.x-e.a.x, dy = e.b.y-e.a.y, d = Math.hypot(dx,dy) || 1;
    const f = (d-L)*.006*(.4+e.p)/d;
    e.a.vx += dx*f; e.a.vy += dy*f; e.b.vx -= dx*f; e.b.vy -= dy*f;
  }
  for (const n of N){
    n.flash *= .95;
    if (n === drag) { n.vx = n.vy = 0; continue; }
    n.vx += (W*D.cx-n.x)*.003 + (calm ? 0 : Math.cos(time*.0006+n.ph)*.04);
    n.vy += (H/2-n.y)*.003 + (calm ? 0 : Math.sin(time*.0005+n.ph*1.3)*.04);
    n.vx *= .82; n.vy *= .82;
    n.x = Math.min(W-n.r-4, Math.max(n.r+4, n.x+n.vx));
    n.y = Math.min(H-n.r-34, Math.max(n.r+4, n.y+n.vy));
  }
}

// ── walker ──
const pathMode = D.path.length > 1;
let playing = D.walker && N.length > 0 && !calm, pi = 0, words = [];
const Wk = {cur:null, nxt:null, edge:null, t:0, trail:[]};
function sample(n){
  if (!n.out.length) return [N[Math.floor(Math.random()*N.length)], null];   // dead end → teleport
  const tot = n.out.reduce((s,e) => s+e.p, 0); let r = Math.random()*tot;
  for (const e of n.out){ r -= e.p; if (r <= 0) return [e.b, e]; }
  const e = n.out[n.out.length-1]; return [e.b, e];
}
function startAt(n){ Wk.cur = n; Wk.t = 0; Wk.trail = []; n.flash = 1; words = [n.id]; pi = 0; pickNext(); }
function pickNext(){
  if (pathMode){
    pi++;
    if (pi >= D.path.length){ Wk.nxt = N[idx[D.path[0]]]; Wk.edge = null; pi = -1; return; }
    Wk.nxt = N[idx[D.path[pi]]]; Wk.edge = Wk.cur.out.find(e => e.b === Wk.nxt) || null;
  } else [Wk.nxt, Wk.edge] = sample(Wk.cur);
}
function advance(){
  Wk.cur = Wk.nxt; Wk.cur.flash = 1; Wk.t = 0;
  if (pathMode && pi === -1){ words = [Wk.cur.id]; pi = 0; }
  else words.push(Wk.cur.id);
  if (words.length > 60) words.shift();
  pickNext(); renderTicker();
}
function renderTicker(){
  ticker.innerHTML = words.map((w,i) => `<span class="w${i === words.length-1 ? ' now' : ''}">${w.replace(/[&<>]/g,'')}</span>`).join(' ');
}
if (N.length){ startAt(pathMode ? N[idx[D.path[0]]] : N[0]); renderTicker(); }

// ── interaction ──
let hover = null, drag = null, moved = false;
function pick(x, y){ for (const n of N) if (Math.hypot(n.x-x, n.y-y) < n.r+5) return n; return null; }
function xy(ev){ const b = cv.getBoundingClientRect(); return [ev.clientX-b.left, ev.clientY-b.top]; }
cv.addEventListener('pointerdown', ev => { const [x,y] = xy(ev); drag = pick(x,y); moved = false;
  if (drag){ cv.setPointerCapture(ev.pointerId); cv.classList.add('drag'); } });
cv.addEventListener('pointermove', ev => {
  const [x,y] = xy(ev);
  if (drag){ drag.x = x; drag.y = y; moved = true; return; }
  hover = pick(x,y); showTip(hover, x, y);
});
cv.addEventListener('pointerup', () => {
  if (drag && !moved && !pathMode){ startAt(drag); renderTicker(); }
  drag = null; cv.classList.remove('drag');
});
cv.addEventListener('pointerleave', () => { hover = null; tip.style.display = 'none'; });
function showTip(n, x, y){
  if (!n){ tip.style.display = 'none'; return; }
  tip.innerHTML = `<b>${n.id.replace(/[&<>]/g,'')}</b> <span style="color:#64748B">· ${n.f} transitions</span>` +
    (n.top.length ? n.top.map(([w,p]) => `<div class="row"><span>${w.replace(/[&<>]/g,'')}</span>
      <div class="bar" style="width:${Math.max(4,p*90)}px"></div><span style="color:#FBBF24">${p.toFixed(2)}</span></div>`).join('')
      : '<div class="row" style="color:#FF6B9D">absorbing — no successors</div>');
  tip.style.display = 'block';
  tip.style.left = Math.min(x+14, W-tip.offsetWidth-6) + 'px';
  tip.style.top = Math.min(y+14, H-tip.offsetHeight-6) + 'px';
}
const playBtn = document.getElementById('play');
function syncBtn(){ playBtn.textContent = playing ? '❚❚ walker' : '▶ walker'; }
playBtn.onclick = () => { playing = !playing; syncBtn(); }; syncBtn();
document.getElementById('shake').onclick = () => N.forEach(n => { n.vx += (Math.random()-.5)*60; n.vy += (Math.random()-.5)*60; });

// ── render ──
function draw(time){
  step(time);
  ctx.clearRect(0,0,W,H);
  const focus = hover || drag;
  const near = focus ? new Set([focus, ...focus.out.map(e => e.b), ...E.filter(e => e.b === focus).map(e => e.a)]) : null;

  for (const e of E){
    const c = ctrl(e), lit = focus && (e.a === focus || e.b === focus), walk = e === Wk.edge;
    let alpha = .1 + .55*e.p, col = '0,245,212';
    if (focus){ alpha = lit ? .9 : .04; if (lit && e.b === focus) col = '255,107,157'; }
    if (walk){ alpha = 1; col = '251,191,36'; }
    ctx.strokeStyle = `rgba(${col},${alpha})`; ctx.lineWidth = .6 + 3.2*e.p + (walk ? 1.5 : 0);
    ctx.beginPath(); ctx.moveTo(e.a.x, e.a.y); ctx.quadraticCurveTo(c[0], c[1], e.b.x, e.b.y); ctx.stroke();
    if (alpha > .2){   // arrowhead just outside the target node
      const d = Math.hypot(e.b.x-e.a.x, e.b.y-e.a.y) || 1, t = Math.max(.5, 1-(e.b.r+3)/d);
      const [hx,hy] = at(e, t, c), [px,py] = at(e, t-.04, c), ang = Math.atan2(hy-py, hx-px), s = 5+2*e.p;
      ctx.fillStyle = `rgba(${col},${alpha})`; ctx.beginPath(); ctx.moveTo(hx,hy);
      ctx.lineTo(hx-s*Math.cos(ang-.45), hy-s*Math.sin(ang-.45)); ctx.lineTo(hx-s*Math.cos(ang+.45), hy-s*Math.sin(ang+.45)); ctx.fill();
    }
  }
  if (!calm) for (const q of parts){   // probability flow
    q.t = (q.t + .002 + .012*q.e.p) % 1;
    if (focus && q.e.a !== focus && q.e.b !== focus) continue;
    const [x,y] = at(q.e, q.t, ctrl(q.e));
    ctx.fillStyle = `rgba(167,139,250,${.35+.6*q.e.p})`; ctx.beginPath(); ctx.arc(x, y, 1.2+1.6*q.e.p, 0, 6.29); ctx.fill();
  }

  if (Wk.cur){   // walker comet
    if (playing){ Wk.t += pathMode ? .022 : .028; if (Wk.t >= 1) advance(); }
    let x, y;
    if (Wk.edge) [x,y] = at(Wk.edge, Wk.t, ctrl(Wk.edge));
    else { x = Wk.cur.x + (Wk.nxt.x-Wk.cur.x)*Wk.t; y = Wk.cur.y + (Wk.nxt.y-Wk.cur.y)*Wk.t;
      ctx.setLineDash([4,6]); ctx.strokeStyle = 'rgba(255,107,157,.5)'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(Wk.cur.x, Wk.cur.y); ctx.lineTo(Wk.nxt.x, Wk.nxt.y); ctx.stroke(); ctx.setLineDash([]); }
    Wk.trail.push([x,y]); if (Wk.trail.length > 28) Wk.trail.shift();
    Wk.trail.forEach(([tx,ty],i) => { ctx.fillStyle = `rgba(251,191,36,${i/Wk.trail.length*.5})`;
      ctx.beginPath(); ctx.arc(tx, ty, 1+3*i/Wk.trail.length, 0, 6.29); ctx.fill(); });
    ctx.shadowColor = '#FBBF24'; ctx.shadowBlur = 18; ctx.fillStyle = '#FFF3C4';
    ctx.beginPath(); ctx.arc(x, y, 5, 0, 6.29); ctx.fill(); ctx.shadowBlur = 0;
  }

  for (const n of N){
    const dim = near && !near.has(n), r = n.r*(1 + .35*n.flash);
    ctx.globalAlpha = dim ? .18 : 1;
    ctx.shadowColor = `hsl(${n.hue},100%,60%)`; ctx.shadowBlur = 10 + 25*n.flash + (n === focus ? 20 : 0);
    const g = ctx.createRadialGradient(n.x-r*.3, n.y-r*.3, r*.1, n.x, n.y, r);
    g.addColorStop(0, `hsl(${n.hue},100%,82%)`); g.addColorStop(1, `hsl(${n.hue},85%,42%)`);
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(n.x, n.y, r, 0, 6.29); ctx.fill(); ctx.shadowBlur = 0;
    if (n.flash > .05){ ctx.strokeStyle = `rgba(251,191,36,${n.flash})`; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(n.x, n.y, r + 6*(1-n.flash) + 3, 0, 6.29); ctx.stroke(); }
    ctx.font = `${n === focus ? 700 : 400} ${n === focus ? 13 : 10.5}px 'Space Mono', monospace`;
    ctx.textAlign = 'center'; ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(8,12,23,.9)';
    ctx.strokeText(n.id, n.x, n.y-r-5); ctx.fillStyle = n === focus ? '#fff' : '#CBD5E1'; ctx.fillText(n.id, n.x, n.y-r-5);
    ctx.globalAlpha = 1;
  }
  requestAnimationFrame(draw);
}
requestAnimationFrame(draw);
</script>
"""
