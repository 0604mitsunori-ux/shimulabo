# -*- coding: utf-8 -*-
"""津波の強さシミュレーター：平らな絵3まいを、3Dの町・波の水そう・にげる道に作りなおし（計算と記事は元のまま）。 python3 scripts/renew_tsunami_tsuyosa.py"""
from _kit_page import tg
from _renew3d import swap
TH = dict(ac="#0e7490", a1="#22a6bd", a2="#0e7490", bg="linear-gradient(#9fc3dc,#5f7f86)", pn="rgba(8,30,42,.72)", tn="#eafaff", sb="#bfe6f2")
ST = ";".join(f"--{k}:{v}" for k, v in TH.items())
slot = lambda m, a: f'<div class="kx cx-slot" data-m="{m}" style="{ST}" role="img" aria-label="{a}"></div>'
on = lambda m, h: f'<div class="tn-vw" data-on="{m}" hidden>{h}</div>'
swap(dict(slug="tsunami-tsuyosa", script="renew_tsunami_tsuyosa.py", id="tn3", wait="町をじゅんびしています", theme=TH,
    aria="横から切った海辺の町の3D。左から海、防潮堤、人の目じるし、車、木造の家、津波避難ビル、高台。深さと流れの速さに合わせて、にごった水が流れこみます",
    hud=[("浸水の深さ", "0"), ("流れの速さ", "0"), ("いまのようす", "―")],
    act=on("town", tg("vt", "見る所", [("all", "町ぜんたい"), ("man", "人のそば"), ("home", "車と家"), ("high", "高い所")])) + on("sea", tg("vs", "見る所", [("both", "両方"), ("wind", "ふつうの波"), ("tsu", "津波")])) + on("run", tg("vr", "見る所", [("side", "ななめ上"), ("map", "真上（地図）")])),
    canvas=r'<canvas class="ts-cv" id="tsTown".*?</canvas>',
    cut=[("  // ---------- 描画の道具 ----------", "  // ---------- ② ふつうの波と津波 ----------\n", """  // ---------- 見えるはば（がれきの計算でも使う。元のページの絵の決まりのまま） ----------
  function drawTown() {
    const tw = st.h <= 1 ? 20 : Math.min(56, 20 + (st.h - 1) * 9), a = st.calm ? 1 : 0.06;
    cam.w = lerp(cam.w, tw, a); if (Math.abs(cam.w - tw) < 0.02) cam.w = tw;
    cam.xl = -2 - (cam.w - 20) / 36 * 6;
  }

"""),
         ("  function drawCmp(now) {", "  function cmpDom() {", "  const drawCmp = () => {}, drawEsc = () => {};\n"),
         ("  function drawEsc() {", "  function escDom() {", ""),
         ("  const VIS = { tsTown", "  // ---------- 操作 ----------", """  const VIS = { town: true, sea: true, run: true };
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => VIS[e.target.dataset.m] = e.isIntersecting), { rootMargin: '80px' }); document.querySelectorAll('.cx-slot').forEach(e => io.observe(e)); }
  let last = performance.now(), ext3 = -1e9;
  function simTick(dt) {
    if (VIS.town || g.all) { if (st.run && !st.calm) step(dt); drawTown(); }
    if (VIS.sea || g.all) { if (!st.calm || st.cmpPlay) cmpStep(dt); cmpCount(); }
    if (VIS.run || g.all) { if (st.eRun) { st.et += dt * escEnd() / 8; if (st.et >= escEnd()) { st.et = escEnd(); st.eRun = false; st.eDone = true; } } }
  }
  // 3Dの1コマごとに呼ばれる。3Dが止まっている間（画面の外など）は、下の loop が計算だけを進める
  const frame = dt => { ext3 = performance.now(); simTick(dt); };
  function loop(now) { const dt = Math.min(0.05, (now - last) / 1000 || 0); last = now; if (now - ext3 > 250) simTick(dt); requestAnimationFrame(loop); }

""")],
    rep=[("  function changed(now) {\n", "  function changed(now) {\n    g.onReset?.();\n")],
    at="  window.__t = {",
    api="""  // 3Dの画面へわたす物。計算は、上のプログラムのまま
  const sl = () => { for (const [i, k] of [['tsTw', 'Tw'], ['tsTt', 'Tt'], ['eD1', 'd1'], ['eD2', 'd2'], ['eW', 'walk'], ['eDl', 'delay'], ['eA', 'arrive']]) $(i).value = st[k]; };
  Object.assign(g, { st, cam, WORLD, P, G9: G, calc, escapeCalc, vLong, dep, Lf, tsc, fmt, hTxt, kgTxt, escNow, escEnd, escPlay, setH, frame, shareText,
    town(h, sec) { st.auto = true; st.calm = false; setH(h); for (let i = 0; i < Math.round((sec || 0) / .05); i++) { step(.05); drawTown(); } },
    sea(o) { Object.assign(st, o); if (o.t != null) { const k = st.cmpX; st.ct = 0; cmpFlood = 0; st.cmpX = 1; for (let i = 0; i < o.t * 2; i++) cmpStep(.5); st.cmpX = k; } st.cmpPlay = true; sl(); cmpDom(); cmpCount(); },
    run(o) { Object.assign(st, o); sl(); escDom(); escPlay(); },
    save() { return { st: { ...st }, car: { ...car }, hs: { ...hs }, db: debris.map(d => ({ ...d })), sk: streaks.map(d => ({ ...d })), cam: { ...cam }, fl: cmpFlood, seed }; },
    back(s) { for (const k in st) if (!(k in s.st)) delete st[k]; Object.assign(st, s.st); car = s.car; hs = s.hs; debris = s.db; streaks = s.sk; Object.assign(cam, s.cam); cmpFlood = s.fl; seed = s.seed; sl(); dom(); cmpDom(); lastKN = ''; cmpCount(); escDom(); } });
  Object.defineProperties(g, { car: { get: () => car }, hs: { get: () => hs }, debris: { get: () => debris }, flood: { get: () => cmpFlood } });""",
    text=[('<canvas class="ts-cv" id="tsCmp" aria-label="上はふつうの波、下は津波。どちらも高さ1m。ふつうの波は浜で行ったり来たりするだけですが、津波は海全体がゆっくり高くなり、陸のおくまで流れこみます"></canvas>', slot("sea", "2つの波の水そう。上はふつうの波、下は津波。どちらも高さ1m。ふつうの波は浜で行ったり来たりするだけですが、津波は海全体がゆっくり高くなり、陸のおくまで流れこみます")),
          ('<canvas class="ts-cv" id="tsEsc" aria-label="海の近くの家から、高台または津波避難ビルへ歩いて避難するようす。出発までの時間と歩く速さで、津波がとどく前に着けるかが変わります"></canvas>', slot("run", "海の近くの家から、高台または津波避難ビルへ歩いて避難するようすの3Dの地図。出発までの時間と歩く速さで、津波がとどく前に着けるかが変わります")),
          ('<button class="btn btn-primary" id="tsPlay" type="button">▶ もう一度 流す</button>', '<button class="btn btn-primary" id="tsPlay" type="button">▶ もう一度 流す</button>\n      <button class="btn btn-ghost" id="kAuto" type="button">▶ 全部を通しで見る</button>'),
          ("人の絵は深さをくらべる目じるしで、流されるようすはえがいていません。", "立っている人形は深さをくらべる目じるしで、人が流されるようすはえがいていません（絵の中の人は、みんな高い所にいます）。水の色と形、建物のこわれ方、奥行きと小物はイメージです。"),
          ("模式図です（たて方向を大きく引きのばしています）。", "2つの水そうは模式図です（たて方向を大きく引きのばしています。小船は、海面の動きを見るための目じるしです）。"),
          ("本当の避難場所は、市区町村のハザードマップでたしかめてください。</p>\n\n", "本当の避難場所は、市区町村のハザードマップでたしかめてください。絵の人・建物・高台は見やすいように大きくしていて、道のりとは比べられません。人が間に合わない時は、その場所に赤い目じるしを立てます。</p>\n\n")],
    css="""#tn3{margin:0;padding:0!important}.cx-slot{position:relative;height:min(74vh,640px);padding:0!important;margin:0;border-radius:16px;overflow:hidden;background:#8fb3c4}#tn3 .cx-slot{border-radius:0}.cx-slot[data-m=sea]{height:min(74vh,620px)}.cx-slot[data-m=run]{height:min(66vh,540px)}.cx-ph{position:absolute;inset:0;width:100%!important;height:100%!important;object-fit:cover;display:block}
.cx-slot>#view3d.kx-st:not(.og){position:absolute;inset:0;height:100%;width:100%;min-height:0;margin:0;box-shadow:none;border-radius:0}#view3d .cine-cv:focus-visible{box-shadow:inset 0 0 0 3px #22a6bd}#view3d .cine-zoom{display:none}#view3d .kx-ic{right:14px;top:14px}#view3d #kHud b{font-size:19px;white-space:nowrap}
.tn-vw{display:flex;gap:8px;flex-wrap:wrap;justify-content:center}.tn-vw[hidden]{display:none}#view3d[data-auto="1"] .tn-vw{visibility:hidden}#view3d[data-auto="1"] #kPop{bottom:14px}
.tn-l span{text-align:center;width:max-content;display:block;line-height:1.35;background:rgba(8,30,42,.80)!important;color:#fff;font-weight:800;font-size:12.5px;border-radius:12px;padding:.3em .8em}.tn-l span b{display:block;font-size:1.22em}.tn-l span small{display:block;font-size:.82em;font-weight:700;opacity:.9}.tn-l[data-k=n1] span{background:rgba(180,83,9,.92)!important}.tn-l[data-k=n2] span,.tn-l.b span,.tn-l[data-k=ng] span{background:rgba(190,18,60,.92)!important}.tn-l.g span,.tn-l[data-k=ok] span{background:rgba(6,95,70,.92)!important}.tn-l.w span{background:rgba(255,255,255,.92)!important;color:#0f2a36}.tn-l.w span b{font-size:1em;color:#0e7490}
@media (min-width:641px){#view3d #kAct{max-width:calc(100% - 28px)}}
#view3d #kPop{text-wrap:balance;word-break:auto-phrase}@media (max-width:640px){.cx-slot{height:min(54vh,430px)}.cx-slot[data-m=sea]{height:min(64vh,500px)}.cx-slot[data-m=run]{height:min(54vh,420px)}#view3d #kHud{left:8px;top:8px;padding:5px 2px 6px;border-radius:13px;max-width:calc(100% - 16px)}#view3d #kHud div{padding:0 8px;min-width:0}#view3d #kHud small{font-size:10.5px}#view3d #kHud b{font-size:13.5px;letter-spacing:-.02em}#view3d .kx-ic{right:8px;top:66px;flex-direction:column}.tn-vw{width:100%;gap:5px}.tn-vw .kx-tg{margin:0 auto;width:auto;padding:3px}.tn-vw button{min-height:36px}.tn-l span{font-size:10.5px;padding:.22em .55em}#view3d #kPop{bottom:14px}#view3d #kPop b{font-size:15.5px}#view3d #kPop span{font-size:12.5px}}"""))
