# -*- coding: utf-8 -*-
"""ラーメンのスープ飲み干し塩分：大きな画面を3Dに作りなおし（塩分の計算・飲む動き・実験・図鑑・記事は元のまま）。 python3 scripts/renew_ramen_enbun.py"""
from _kit_page import btn
from _renew3d import swap
LIFT = """  function liftAct(real) {
    const q = kd(), tsu = q.id === 'tsuke', T = real ? 2.5 : 3.4; let fired = false;
    return { kind: 'lift', tsu, t: 0, T, real, step() { if (real && !fired && this.t > 1.45) { fired = true; snd('slurp'); } if (this.t > 0.38 && this.t < 0.5) G.sloshV += 0.05; }, end() { if (real) applyBite(); } };
  }
"""
SPOON = """  function spoon() {
    if (G.acts.some(a => a.real)) return; touch(); if (G.v / V0 < 0.02) { say('スープは、もう のこっていません。'); return; }
    let got = false; G.acts = [{ kind: 'spoon', t: 0, T: 2.1, real: true, step() { if (!got && this.t > 0.72) { got = true; const m = Math.min(G.v, K.SPOON / soupG() * V0); G.v -= m; G.sloshV += 0.9; G.slxV += 0.8; snd('sip'); afterChange(); } }, end() { finishCheck(); } }];
  }

"""
swap(dict(slug="ramen-enbun", script="renew_ramen_enbun.py", id="rmK", wait="ラーメンを作っています",
    theme=dict(ac="#b8371f", a1="#ffb547", a2="#d2452a", bg="radial-gradient(circle at 50% 40%,#6a3216,#1c0b05)", pn="rgba(34,12,4,.66)", tn="#fff1da", sb="#f5d5a8"),
    aria="夜のラーメン屋さんのカウンターにおかれた、湯気の立つラーメンの3D。どんぶりを下へなぞるとかたむいてスープが流れ、タップすると箸でめんを持ち上げてすする。飲みほすと、どんぶりの底の絵が出てくる",
    hud=[("とった食塩", "0.00", "g"), ("スープ", "100", "%"), ("今日 あと", "7.5", "g")],
    act=btn("kCam", "🔍 ちかくで見る", True) + btn("kAuto", "▶ 通しで見る", True),
    canvas=r'<canvas id="rmCv".*?</canvas>\s*<div class="rm-hud">.*?</div>\s*<div class="rm-ov">.*?</div>', cut=[
        ("  const cv = $('rmCv')", "  // 具：x,y は", "  const DPR = Math.min(2, window.devicePixelRatio || 1);\n  function rr(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }\n  function size() { for (const o of [bodyC, grC]) if (o) o.fit(); }\n"),
        ("  function drawTop(c, t) {", "  const lvl = () => depth(G.v);", ""),
        ("  const baseCv = ", "  // ---------- 箸で", ""),
        ("  const HS = Array.from", "  function applyBite()", LIFT),
        ("  function spoon() {", "  // ================= 音", SPOON),
        ("  let ac = null, sOn", "  // ================= 進める", "  let gulpT = 0; const snd = k => g.snd?.(k);\n"),
        ("  const inBowl = ", "  const syncChips = ", ""),
        ("  let slowN = 0", "  function loop(ts)", ""),
        ("  if (window.IntersectionObserver)", "  document.addEventListener('visibilitychange'", "  if (window.IntersectionObserver) { const io = new IntersectionObserver(es => { es.forEach(e => { if (e.target === bodyC.el) { bodyC.vis = e.isIntersecting; if (e.isIntersecting && !seen && !RM) { seen = true; L.t = 0; L.play = true; plB(); } } else grC.vis = e.isIntersecting; }); wake(); }, { threshold: 0.05 }); [bodyC.el, grC.el].forEach(e => io.observe(e)); } else bodyC.vis = grC.vis = true;\n"),
    ],
    rep=[("for (const p of steam) { p.t += dt * (RM ? 0.06 : 0.17) * (0.8 + p.s * 0.5); if (p.t > 1) { p.t -= 1; p.x = Math.random() * 2 - 1; p.k = (p.k + 1) % 3; } } ", ""),
         ("$('hSalt').textContent = hide ? '？' : f2(sh); $('hL').textContent = G.mode === 'ch' ? 'スープから とった塩' : 'とった食塩';", "g.hud = { s: hide ? '？' : f2(sh), g: f1(CH.target), r: g.hud?.r ?? f1(goalV()), over: g.hud?.over };"),
         ("const g = goalV(), al =", "const gl = goalV(), al ="), ("Math.max(g * 1.15, parts", "Math.max(gl * 1.15, parts"), ("$('gLine').style.left = pc(g); $('gLineT').textContent = '1日の目標 ' + f1(g) + ' g';", "$('gLine').style.left = pc(gl); $('gLineT').textContent = '1日の目標 ' + f1(gl) + ' g';"), ("g / al > 0.6", "gl / al > 0.6"), ("const rest = g - L.other - c.total, rl", "const rest = gl - L.other - c.total; g.hud.r = f1(Math.abs(rest)); g.hud.over = rest < 0; const rl"),
         ("$('bStop').disabled = false; document.querySelector('.rm-hud').style.visibility = '';", "$('bStop').disabled = false;"), ("$('bStop').disabled = true; document.querySelector('.rm-hud').style.visibility = 'hidden';", "$('bStop').disabled = true;"), ("G.mode = m; document.querySelector('.rm-hud').style.visibility = '';", "G.mode = m;"),
         ("!(vis || bodyC.vis || grC.vis)", "!(bodyC.vis || grC.vis)"), ("if (last && vis) perf(ts - last); ", ""), ("    if (vis) { const n = Math.ceil(dt / 0.012); for (let i = 0; i < n; i++) step(dt / n); visual(dt); drawScene(); ui(false); } else G.t += dt;\n", "    G.lab = 1;\n"), ("if (dirty && !vis) ui(true); requestAnimationFrame(loop);", "requestAnimationFrame(loop);"),
         ("{ size(); drawScene(); dirty = true; wake(); }", "{ size(); dirty = true; wake(); }"), ("ui(true); drawScene(); wake();", "ui(true); wake();"),
         ("bench(n) { const t = performance.now(); for (let i = 0; i < n; i++) { G.t += 1 / 60; drawScene(); } cx.getImageData(0, 0, 1, 1); return (performance.now() - t) / n; }, ", "")],
    drop=["const steam = Array.from", "$('hSub').textContent", "const flash = s =>", "const MEN = []", "menCv = document"], at="  // ================= テスト用",
    api="  Object.assign(g, { G, K, KINDS, TOPS, NEGI, ARTS, CH, V0, THMAX, NB, depth, cur, newBowl, liftAct, bite, spoon, applyBite, setHold, setMode, touch, finishCheck, shareText, sync: syncChips, dirt() { dirty = true; }, get oil() { return oil; }, frame(dt) { const n = Math.ceil(dt / 0.012); for (let i = 0; i < n; i++) step(dt / n); visual(dt); ui(false); } });",
    text=[], css="#rmWrap{background:#2a1108}#rmK{margin:0}#rmRes{z-index:7}#kAct [hidden]{display:none}@media(min-width:760px){#rmRes{left:auto;right:12px;bottom:66px;width:360px}}"))
