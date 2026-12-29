# -*- coding: utf-8 -*-
"""サンタの世界一周シミュレーター：平らな絵3まい（そりのゲーム・昼と夜の地球・世界地図）を3Dに作りなおし（計算・ゲームのきまり・記事は元のまま）。 python3 scripts/renew_santa_sekai.py"""
from _kit_page import tg
from _renew3d import swap
TH = dict(ac="#c9302c", a1="#ffd36b", a2="#c9302c", bg="linear-gradient(#0b1436,#2b3f78)", pn="rgba(11,18,48,.72)", tn="#fff7e2", sb="#c9d6ff")
ST = ";".join(f"--{k}:{v}" for k, v in TH.items())
slot = lambda m, a: f'<div class="kx cx-slot" data-m="{m}" style="{ST}" role="img" aria-label="{a}"></div>'
on = lambda m, h: f'<div class="st-vw" data-on="{m}" hidden>{h}</div>'
swap(dict(slug="santa-sekai", script="renew_santa_sekai.py", id="st3", wait="そりを じゅんびしています", theme=TH,
    aria="夜空を飛ぶサンタのそりの3D。8頭のトナカイが、6つの国の町の上を飛びます。タップすると、プレゼントを落とします",
    hud=[("時間", "0"), ("サンタのいる所", "―"), ("日本時間", "―")],
    act=on("fly", tg("vf", "見る所", [("side", "よこから"), ("back", "うしろから"), ("near", "ちかくで")])) + on("earth", tg("ve", "見る所", [("santa", "サンタをおう"), ("wide", "地球ぜんたい"), ("sun", "昼と夜の境目")])) + on("map", tg("vm", "見る所", [("tilt", "ななめ上"), ("top", "真上（地図）")])),
    canvas=r'<canvas id="stMain".*?</canvas>',
    cut=[("  const cv = $('stMain'), cx", "  const PL = [", ""),
         ("  const bgs = [];", "  const FX = {", ""),
         ("  const flakes = Array.from", "  function rr(", ""),
         ("  function chimney(", "  const GC = [[", ""),
         ("  function aurora(c, a) {", "  const pop = (s, x, y", "  const drawGame = () => {};\n"),
         ("    const wv = G.over ? 1 : G.v;", "    if (playing && sndOn && (bellT", ""),
         ("  const TW = 1024, TH = 512;", "  const GL = { u: 0", ""),
         ("  function drawGlobe() {", "  let gmT = 9;", "  const drawGlobe = () => {};\n"),
         ("  gc.addEventListener('pointerdown'", "  // ==================== ③", "\n"),
         ("  const mp = $('stMap')", "  function cityState(", "  const M0 = EVE0 - 14 * 36e5, M1 = EVE0 + 35 * 36e5, M = { live: true, ms: Date.now(), play: false };\n"),
         ("    const [w, h, d] = fit(mp)", "    const j = stamp(ms + 324e5), on", "    const ms = M.ms, key = String(Math.floor(ms / 6e4)); if (key === mapKey && !force) return; mapKey = key;\n"),
         ("  const vis = new Map(); const io", "  let rz = 0; window.addEventListener('resize'", """  const VIS = { fly: true, earth: true, map: true };
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => VIS[e.target.dataset.m] = e.isIntersecting), { rootMargin: '40px' }); document.querySelectorAll('.cx-slot').forEach(e => io.observe(e)); }
  function size() { meter(); mapKey = ''; }
  let lt = 0, cAcc = 9, ext3 = -1e9;
  function simTick(dt) { if (VIS.fly || g.all) frame(dt); if (VIS.earth || g.all) globeTick(dt); if (VIS.map || g.all) mapTick(dt); if ((cAcc += dt) > .25) { cAcc = 0; countUi(); } }
  // 3Dの1コマごとに呼ばれる。3Dが止まっている間（画面の外など）は、下の loop が計算だけを進める
  const frame3 = dt => { ext3 = performance.now(); simTick(dt); };
  function loop(ts) { const dt = lt ? Math.min(.05, (ts - lt) / 1000) : 0; lt = ts; if (ts - ext3 > 250) simTick(dt); requestAnimationFrame(loop); }
""")],
    rep=[("  cv.addEventListener('pointerdown', e => { if (demo) start(); else press(e); });\n", ""),
         ("prof(p) { bgs.length = 0; const a = performance.now(); buildBg(p); const b = performance.now(); drawGame(); cx.getImageData(0, 0, 1, 1); return [Math.round(b - a), Math.round(performance.now() - b)]; }", "prof() { return [0, 0]; }"),
         ("; $('stGo').addEventListener('click', start); if ($('stNx'))", "; $('stGo').addEventListener('click', start); g.onCard?.(); if ($('stNx'))"),
         ("function start() { demo = false;", "function start() { g.onStart?.(); demo = false;")],
    at="  window.__t = {",
    api="""  // 3Dの画面へわたす物。計算とゲームのきまりは、上のプログラムのまま
  Object.assign(g, { K, SRC, CTOP, HW, EAVE, PEAK, PL, CT, RINGS, P, GL, M, M0, M1, FX, SPAN, EVE0, RM, fallT, leadOf, hours, trip, sun, sunAlt, stamp, cityState, hh, press, start, startDemo, setLv, gPlay, globeUi, calcUi, mUi, drawMap, shareText, frame: frame3,
    // 見本の飛行：p 番の町から、ちょうどよい所で落とす（通し再生・共有画像用）
    fly(p, sec = 0, seed = 7, sd = .02) { demo = true; playing = false; G = newGame(0, seed); const h = G.houses.find(k => k.p === p); G.x = h.x - 34; G.houses.forEach(k => { if (k.p < p) k.passed = true; }); G.place = p; G.v = G.pv[p]; G.y = G.phh[p]; resetFx(p); for (let i = 0; i < sec * 60; i++) { botStep(G, sd); step(G, 1 / 60); events(); tickFx(1 / 60); } },
    dirSet(d) { document.querySelector(`[data-dir="${d}"]`).click(); },
    quitPlay() { if (!playing) return; playing = false; $('stDrop').hidden = true; const C = $('stCard'); C.className = 'st-card'; C.innerHTML = '<button type="button" id="stGo">▶ そりに のる</button>'; $('stGo').addEventListener('click', start); C.hidden = false; startDemo(); hud(); },
    save() { return { P: { ...P }, u: GL.u, pl: GL.play, h: GL.hold, M: { ...M }, m: $('stMsg').textContent }; },
    back(s) { Object.assign(P, s.P); document.querySelectorAll('[data-dir]').forEach(k => { const on = +k.dataset.dir === P.dir; k.classList.toggle('on', on); k.setAttribute('aria-pressed', on); }); GL.u = s.u; GL.hold = s.h; gPlay(s.pl); Object.assign(M, s.M); mUi(); drawMap(true); calcUi(); globeUi(); startDemo(); hud(); $('stMsg').textContent = s.m; } });
  Object.defineProperties(g, { G: { get: () => G }, playing: { get: () => playing }, demo: { get: () => demo }, stT: { get: () => stT }, level: { get: () => level }, sndOn: { get: () => sndOn } });""",
    text=[('<canvas id="stGlobe" aria-label="太陽の位置から計算した、昼と夜の地球の絵。サンタのそりが世界をまわります。横になぞると地球が回ります"></canvas>', slot("earth", "太陽の位置から計算した、昼と夜の地球の3D。サンタのそりが世界をまわります。なぞると、まわりから見られます")),
          ('<canvas id="stMap" role="img" aria-label="世界地図。昼と夜の境目と、それぞれの町が24日の夜かどうかを色で表します"></canvas>', slot("map", "立体の世界地図。昼と夜の境目と、それぞれの町が24日の夜かどうかを、光の柱の色で表します")),
          ('<button type="button" id="stSnd" aria-pressed="false">🔇 音を出す</button>', '<button type="button" id="stSnd" aria-pressed="false">🔇 音を出す</button>\n      <button type="button" id="kAuto">▶ 全部を通しで見る</button>'),
          ("<li>ゲームの町は、雰囲気をまねた絵です。本当にある町や建物ではありません。</li>", "<li>ゲームの町は、雰囲気をまねた絵です。本当にある町や建物ではありません。そり・トナカイ・月の大きさも、見やすいように大きくしています。</li>\n<li>地球と地図の絵で、そりと光の柱は、見やすいように大きくしています。雲とオーロラと山の高さはイメージです。</li>")],
    css="""#st3{margin:0;padding:0!important}.cx-slot{position:relative;height:min(72vh,620px);padding:0!important;margin:0;overflow:hidden;background:#101b3f}.cx-slot[data-m=earth]{height:min(74vh,640px)}.cx-slot[data-m=map]{height:min(62vh,500px);border-radius:16px}.cx-ph{position:absolute;inset:0;width:100%!important;height:100%!important;object-fit:cover;display:block}
.cx-slot>#view3d.kx-st:not(.og){position:absolute;inset:0;height:100%;width:100%;min-height:0;margin:0;box-shadow:none;border-radius:0}#view3d .cine-cv:focus-visible{box-shadow:inset 0 0 0 3px #ffd36b}#view3d .cine-zoom{display:none}#view3d .kx-ic{right:14px;top:14px}#view3d #kHud b{font-size:19px;white-space:nowrap}#view3d[data-mode=fly] #kHud{display:none}#view3d[data-play="1"] .cine-cv{cursor:pointer}
.st-prog{z-index:6}.st-hud{z-index:6;left:16px;right:118px;top:12px}.st-hud b{font-size:27px}.st-hud small{font-size:13.5px}.st-card{z-index:7;pointer-events:none;justify-content:flex-start;padding:22px 10px 0}.st-card.res{pointer-events:auto;justify-content:center;padding:10px}.st-card button{pointer-events:auto}.st-card button#stGo{box-shadow:0 5px 0 #7f1a18,0 10px 34px rgba(255,120,90,.45);background:linear-gradient(#ea5148,#b3231f)}#stWrap[data-auto="1"] .st-card,#stWrap[data-auto="1"] .st-hud{visibility:hidden}
.st-vw{display:flex;gap:8px;flex-wrap:wrap;justify-content:center}.st-vw[hidden]{display:none}#view3d[data-auto="1"] .st-vw{visibility:hidden}#view3d[data-auto="1"] #kPop{bottom:14px}
.st-pop{position:absolute;left:0;top:0;z-index:4;pointer-events:none;font-weight:900;white-space:nowrap;letter-spacing:.02em;text-shadow:0 0 3px #0c1430,0 0 3px #0c1430,0 2px 6px rgba(8,14,40,.9),0 0 14px rgba(8,14,40,.55);will-change:transform}.st-ban{position:absolute;left:0;right:0;top:3.4%;z-index:4;pointer-events:none;text-align:center;opacity:0;color:#fff;font-weight:900;font-size:clamp(20px,3.4vw,34px);letter-spacing:.06em;text-shadow:0 2px 14px rgba(8,14,40,.85),0 0 40px rgba(255,214,120,.35)}.st-ban small{display:block;font-size:.56em;color:#ffe5a0;font-weight:800;margin-top:.15em}
.st-l span{text-align:center;width:max-content;display:block;line-height:1.35;background:rgba(11,18,48,.78)!important;color:#fff;font-weight:800;font-size:12.5px;border-radius:12px;padding:.25em .75em}.st-l.y span{color:#1b2340;background:rgba(255,214,107,.95)!important}.st-l[data-k=n1] span{color:#1b2340;background:rgba(255,207,63,.95)!important}.st-l[data-k=n2] span{background:rgba(206,52,42,.93)!important}
@media (min-width:641px){#view3d #kAct{max-width:calc(100% - 28px)}}
#view3d #kPop{text-wrap:balance;word-break:auto-phrase}@media (max-width:640px){.st-ban{top:17%}#view3d[data-mode=map] .kx-ic{flex-direction:row}.cx-slot{height:min(60vh,470px)}.cx-slot[data-m=earth]{height:min(58vh,460px)}.cx-slot[data-m=map]{height:min(46vh,350px)}#view3d #kHud{left:8px;top:8px;padding:5px 2px 6px;border-radius:13px;max-width:calc(100% - 16px)}#view3d #kHud div{padding:0 8px;min-width:0}#view3d #kHud small{font-size:10.5px}#view3d #kHud b{font-size:13.5px;letter-spacing:-.02em}#view3d .kx-ic{right:8px;top:66px;flex-direction:column}.st-hud{left:10px;right:10px;top:9px}.st-hud b{font-size:22px}.st-hud small{font-size:12px}.st-vw{width:100%;gap:5px}.st-vw .kx-tg{margin:0 auto;width:auto;padding:3px}.st-vw button{min-height:36px}.st-l span{font-size:10.5px;padding:.2em .5em}#view3d #kPop{bottom:14px}#view3d #kPop b{font-size:15.5px}#view3d #kPop span{font-size:12.5px}}"""))
