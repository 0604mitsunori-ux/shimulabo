# -*- coding: utf-8 -*-
"""スライム牧場：平らな絵を、光がすけるゼリーの体・草原・夜の光・100ぴき実験・落とす実験の3Dに作りなおし（体の計算、遺伝、頼まれごと、記事、保存は元のまま）。 python3 scripts/renew_slime_bokujou.py"""
import io, os, re
from _kit_page import ROOT, btn, group
from _renew3d import swap
TH = dict(ac="#2f7a4d", a1="#6bd391", a2="#2f8a55", bg="linear-gradient(#8fd0ef,#dff3e6 58%,#7fb85a)", pn="rgba(18,44,30,.62)", tn="#eef7f0", sb="#cdeed8")
OLD = io.open(os.path.join(ROOT, "_analysis", "simcheck", "renew3d", "slime-bokujou.old.html"), encoding="utf-8").read()
g1 = lambda p: re.search(p, OLD, re.S).group(0)
ASK = g1(r'<div class="sb-ask" id="sbAsk">.*?</div></div>'); TOOLS = g1(r'<div class="sb-tools" role="group".*?</button>\s*</div>')
swap(dict(slug="slime-bokujou", script="renew_slime_bokujou.py", id="sbK", wait="牧場をじゅんびしています", theme=TH,
    aria="3Dの草原の牧場。光がすけるゼリーのような生きもの「つゆのこ」が、はねています",
    hud=[("牧場の子", "6ひき"), ("会わせた", "0回"), ("図かん", "0/32")], act=btn("kAuto", "▶ 通しで見る", True),
    rows='<div data-on="farm">' + TOOLS.replace('class="sb-tools"', 'class="sb-tools sb-t3"') + '</div><div class="kx-row" data-on="farm">' + group("cam", "見る所", [("all", "ぜんたい"), ("near", "そばで見る"), ("low", "草の高さ"), ("top", "上から")]) + "</div>",
    canvas=r'<div id="tFarm">.*?<div class="sb-tip" id="sbTip" aria-live="polite"></div>\s*</div>',
    cut=[("const cvs = $('sbMain'), ctx = cvs.getContext('2d', { alpha: false });", "let lite = 0,", "const VW = g, cvs = { scrollIntoView: o => $('view3d').scrollIntoView(o) }; "),
         ("let AC = null, snd = false; function tone(", "const sPoke = ", "const tone = (f, d, v, type, f2, at) => VW.tone?.(f, d, v, type, f2, at);\n"),
         ("// ----- 背景 -----", "// ----- 動き -----", ""),
         ("// ----- 描く -----", "// ----- 画面の表示 -----", "function draw() { }\n"),
         ("function pickAt(X, Y) {", "function select(m) {", ""),
         ("cvs.addEventListener('pointerdown', e => {", "$('bMeet').addEventListener('click'", "function giveFood(x, z) { foods.push({ k: tool, x, z: clamp(z, 0, 1), y: 2.4, v: 0, n: 3, t: 0 }); if (foods.length > 6) foods.shift(); tone(300, .1, .06, 'sine', 200); }\n"),
         ("function size() {", "// ===== 実験（LAB） =====", "function size() { const r = $('view3d').getBoundingClientRect(); if (r.width < 10) return; const ow = wx(); W = r.width; HH = innerWidth <= 640 ? W * 1.08 : W * 9 / 16; U = clamp(W / 10.2, 30, 62); const k = wx() / ow; if (Math.abs(k - 1) > .01) for (const m of S.mem) { const d = m.b.cx * (k - 1); for (let i = 0; i < N; i++) m.b.x[i] += d; m.b.cx += d; } VW.place?.(wx()); }\n\n\n"),
         ("function sprite(ph) {", "function setCx(k) {", ""), ("function draw1() {", "function drawVar() {", "function draw1() { }\n"), ("function draw2() {", "const pctOf = ", ""),
         ("let vis = true, lastT = 0, heavy = 0;", "// ----- 確かめ用 -----", """addEventListener('resize', () => { if (tab === 'farm') size(); else if (tab === 'lab1') drawVar(); else drawCur(); }); addEventListener('pagehide', save); document.addEventListener('visibilitychange', () => { if (document.hidden) save(); });
VW.frame = dt => { if (tab === 'farm') { if (drag && drag.m.b.grab) VW.grab?.(); update(dt); } else if (tab === 'lab1') step1(dt); else { now += dt; step2(dt); } };
""")],
    rep=[("function mini(cv, ph, o) { o = o || {};", "function mini(cv, ph, o) { o = o || {}; if (VW.mini?.(cv, ph, o)) return;"), ("function save() { try {", "function save() { if (VW.quiet) return; try {"),
         ("function puff(m) {", "function puff(m) { VW.fx?.('puff', m);"), ("function eat(m, q) {", "function eat(m, q) { VW.fx?.('eat', m, q.k);"), ("learn(m, M.a, M.b); m.nw = 1;", "learn(m, M.a, M.b); m.nw = 1; VW.fx?.('born', m);"), ("function win(m) {", "function win(m) { VW.fx?.('win', m);"),
         ("$('sbTip').textContent = t; $('sbTip').hidden = !t;", "if (VW.mute) return; $('sbTip').textContent = t; $('sbTip').hidden = !t;"),
         ("const C1 = $('sbLab1'), C2 = $('sbLab2'), fit =", "const C1 = cvs, C2 = cvs, fit ="), ("function setTab(t) { tab = t;", "function setTab(t) { tab = t; VW.tab?.(t);"),
         ("if (drag && drag.m.b.grab) moveGrab(); update(1 / 60);", "if (drag && drag.m.b.grab) VW.grab?.(); update(1 / 60);"),
         ("at: i => { const m = S.mem[i], r = cvs.getBoundingClientRect(), p = scr(m, .5 * m.b.size); return [r.left + p[0], r.top + p[1]]; }", "at: i => VW.at(i)")],
    drop=["$('bSnd').addEventListener('click'"], at="window.__t = { tick(n) {",
    api="""Object.assign(g, { N, Q0, QM, REST, EYE: .52 - REST, affine, mkSoft, grabAt, poke, S, X1, X2, HSL, TINT, COL, PAT, BNC, LEAF, DECO, KIDS, bodyCol, pheno, phId, idPh, cross, gFrom, seedsOf, wx, eat, hop, select, giveFood, doMeet, refreshPair, refreshAll, showReq, hideWin, tip, newMem, wake, fresh, newReq, setTab, setCx, run1, reset2, cats, sPoke, shareText, resize: size, cam3: cam,
  redraw() { [...$('sbZu').children].forEach(d => d.dataset.s = ''); showReq(); refreshPair(); refreshAll(); },
  snap() { const pk = m => ({ id: m.id, g: m.g, x: m.x, z: m.z, size: m.size, kr: m.kr.slice(), fed: m.fed, food: m.food, fa: m.fa, born: m.born, star: m.star || 0, f: m.b ? m.b.f : 1 }); return JSON.stringify({ s: { ...S, mem: S.mem.map(pk), hill: S.hill.map(pk) }, slot: slot.map(m => m ? m.id : 0), win: $('sbWin').hidden ? '' : $('sbWin').innerHTML, tool }); },
  restore(t) { const d = JSON.parse(t), un = m => ({ ...m, ph: pheno(m.g), par: null }); meet = null; drag = null; foods = []; parts = []; cam.z = cam.tz = 1; Object.assign(S, d.s); S.mem = d.s.mem.map(m => { const o = wake(un(m)); o.b.f = o.tf = m.f < 0 ? -1 : 1; return o; }); S.hill = d.s.hill.map(un); slot = d.slot.map(i => S.mem.find(m => m.id === i) || null); $('sbWin').innerHTML = d.win; $('sbWin').hidden = !d.win; showReq(); refreshPair(); refreshAll(); } });
for (const [k, r, w] of [['foods', () => foods], ['meet', () => meet, v => meet = v], ['slot', () => slot, v => { slot = v; refreshPair(); }], ['tool', () => tool, v => tool = v], ['drag', () => drag, v => drag = v], ['now', () => now], ['tabNow', () => tab], ['kbd', () => kbd, v => kbd = v]]) Object.defineProperty(g, k, { get: r, set: w });""",
    text=[('<div class="kx" style=', ASK + '\n      <div class="kx" style='), (TOOLS, '<div id="tFarm">'), ('<div id="kBar"></div>', '<div id="kBar"></div><div class="sb-win" id="sbWin" hidden></div><div class="sb-tip" id="sbTip" aria-live="polite"></div>'),
          ('<canvas id="sbLab1" role="img" aria-label="生まれた子が、色ごとに積み上がるようす"></canvas>', ""), ('<canvas id="sbLab2" role="img" aria-label="2ひきを落として、はずむ高さをくらべる"></canvas>', ""),
          ("<li>体は平面（たてと横）で計算しています。奥ゆきの厚みは、計算していません。</li>", "<li>体は平面（たてと横）で計算しています。奥ゆきの厚みは、計算していません。3Dの体は、その計算の形に、厚みをつけて見せた絵です。</li>")],
    css="""#sbK{margin:0;padding-top:0!important}#sbK .sb-t3{border-radius:0 0 16px 16px;margin:0}#view3d.kx-st{border-radius:0;height:min(76vh,640px);box-shadow:none}#view3d .cine-cv:focus-visible{box-shadow:inset 0 0 0 3px #ffe27a}.kx-row[hidden],[data-on][hidden],.sb-ask[hidden]{display:none!important}
#view3d .sb-tip{bottom:84px;z-index:3}#view3d .sb-win{top:14%;z-index:3}#view3d[data-auto="1"] .sb-tip,#view3d[data-auto="1"] .sb-win{display:none}#view3d[data-auto="1"] #kPop{bottom:86px}#view3d #kPop{z-index:4}#view3d.lab{border-radius:16px}#view3d #kHud b{font-size:20px}
#view3d .cine-l.sb-n span{background:rgba(18,50,32,.90);color:#fff;font-weight:900;font-size:14px;border-radius:99px;min-width:14px;text-align:center;padding:2px 8px}#view3d .cine-l.sb-n.b span{color:#ffe27a}#view3d .cine-l.sb-st span{background:none;color:#ffe27a;font-size:27px;text-shadow:0 2px 0 #8a5200,0 0 12px rgba(120,70,0,.6);padding:0}
#view3d .cine-l.sb-c span{background:rgba(255,253,246,.95);color:#123822;font-size:15px;font-weight:900;border-radius:12px;padding:4px 12px;text-shadow:none;text-align:center;line-height:1.35;white-space:nowrap}#view3d .cine-l.sb-c small{display:block;font-size:11.5px;color:#a03018;font-weight:800}#view3d .cine-l.sb-pk span{background:rgba(157,51,32,.95);color:#fff;font-size:19px;font-weight:900;border-radius:99px;padding:3px 14px}
@media (max-width:640px){#view3d.kx-st{height:min(68vh,520px)}#view3d .sb-tip{bottom:74px;font-size:12px}#view3d #kHud b{font-size:16px}#sbK .kx-gp{flex-wrap:nowrap;gap:5px;width:100%}#sbK .kx-gp small{display:none}#sbK .kx-gp button{flex:1;padding:4px 3px;font-size:12px;white-space:normal;line-height:1.25}#sbK .sb-t3{margin:0 -10px;border-radius:0 0 12px 12px}.sb-ask{margin:0 -10px;border-radius:12px 12px 0 0}#view3d .cine-l.sb-c span{font-size:11.5px;padding:3px 4px;border-radius:9px}#view3d .cine-l.sb-c small{font-size:9.5px}}"""))
