# -*- coding: utf-8 -*-
"""満員電車の押し合い：上から見た平らな絵を、3Dの車内（体格どおりの人・つり革・ドア・ホーム）に作りなおし（計算と記事は元のまま）。 python3 scripts/renew_manin_oshiai.py"""
from _kit_page import tg
from _renew3d import swap
TH = dict(ac="#0b4f70", a1="#2aa0c8", a2="#0b6d95", bg="linear-gradient(#a9bfca,#5e6a72)", pn="rgba(10,26,36,.74)", tn="#e6f4fa", sb="#c2dfeb")
swap(dict(slug="manin-oshiai", script="renew_manin_oshiai.py", id="mo3", wait="電車をじゅんびしています", theme=TH,
    aria="屋根をはずした満員電車の3D。体格どおりの人が乗っていて、服の色と、人と人をつなぐ光の帯で、おされている力を表します。青い服のあなたを動かせます",
    hud=[("おされている力", "0", "N"), ("だいたい", "0", "kg"), ("乗車率", "180", "%")],
    act=tg("vw", "見る所", [("up", "ななめ上"), ("top", "真上"), ("near", "そば"), ("eye", "あなたの目"), ("home", "ホーム")]),
    canvas=r'<canvas id="moMain".*?</canvas>',
    cut=[("const cv = $('moMain'), g =", "const kg = n =>", "const mt = $('moMeter'), gm = mt.getContext('2d'), gr = $('moGraph'), gg = gr.getContext('2d');\n"),
         ("const mk = (w, h) =>", "// ---- ふくろのメーター ----", "const leg = {}; let px0 = 0, vv = 1, plat = 0, lx = 0, ly = 0, lvx = 0, lvy = 0;\nconst drawScene = () => { };\n"),
         ("function size() {", "// ---------- 音", "function size() { dpr = Math.min(2, window.devicePixelRatio || 1); fit(mt, M); fit(gr, Gz); }\n\n"),
         ("// 指でうごかす\n", "// ---------- 毎フレーム", """// 3Dの画面から：あなたを (x,y) へうつす（指ではなした所・タップした所）
const canMove = () => mode === 'lab' && cr.door === 'closed';
function put(x, y) { const m = hyp(wrapd(x - cr.you.x), y - cr.you.y); if (m <= .12) return; cr.you.dx = x; cr.you.dy = y; moveYou(x, y, -1); sfx.tap(); msg(cr.you.hold ? 'ここに立ちました。つり革（柱）につかまっています。' : 'ここに立ちました。つかまる物は、ありません。'); }
function tapAt(x, y) { if (!canMove() || y <= 0 || y >= K.W) return; touch(); moveYou(x, y, -1); sfx.tap(); msg('タップした場所に、うつりました。'); }

"""),
         ("function loop(t) {", "const shareText = () =>", """// 3Dの1コマごとに呼ばれる。3Dが止まっている間（画面の外など）は、下の loop が進める
let ext3 = -1e9;
function frame(dt) { ext3 = performance.now(); if (running) { tick(dt); if (mt._v !== false) drawMeter(dt); if ((uiT += dt) > .1) { uiT = 0; if (gr._v !== false) drawGraph(); stats(); } } if (job) runJob(running ? 7 : 14); }
const kick = () => { };
if (window.IntersectionObserver) { const ob = new IntersectionObserver(es => { for (const e of es) e.target._v = e.isIntersecting; onScreen = !!(mt._v || gr._v); }); [mt, gr].forEach(c => ob.observe(c)); }
requestAnimationFrame(function loop(t) { requestAnimationFrame(loop); const dt = Math.min(.05, (t - last) / 1000 || .016); last = t; if (performance.now() - ext3 > 250 && !document.hidden && (onScreen || job)) { const e = ext3; frame(dt); ext3 = e; } });
"""),
         ("let rz = 0, lw = 0;", "make(); syncSl();", "let rz = 0, lw = 0; window.addEventListener('resize', () => { if (mt.clientWidth === lw) return; clearTimeout(rz); rz = setTimeout(() => { lw = mt.clientWidth; size(); drawMeter(.016); drawGraph(); }, 120); });\nsize(); lw = mt.clientWidth; ")],
    rep=[("<b>右</b>（絵の下）へ", "<b>右</b>（ひらくドアの側）へ"), ("<b>左</b>（絵の上）へ", "<b>左</b>（反対のドアの側）へ"), ("hum.a.gain.value = .05 + .07 * vv;", "hum.a.gain.value = g.snd3 ? 0 : .05 + .07 * vv;"), ("rub.a.gain.value = clamp(c.you.Fs / 300, 0, 1) * .05; }", "rub.a.gain.value = clamp(c.you.Fs / 300, 0, 1) * .05; }\n  g.after?.(dt);"),
         ("$('moSnd').setAttribute('aria-pressed', sound); if (sound)", "$('moSnd').setAttribute('aria-pressed', sound); g.onSnd?.(sound); if (sound)"), ("$('moCmp').disabled = false; lastCmp = s;", "$('moCmp').disabled = false; lastCmp = s; g.onCmp?.(s);"), ('  const rows = [4, 3, 2, 1],', '  g.pix?.cushion(k, cx, y0, cw, sq, w);\n  const rows = [4, 3, 2, 1],'), ("function sack(k, x, y, w, h, tag) { const q", "function sack(k, x, y, w, h, tag) { if (g.pix) { g.pix.bag(k, x, y, w, h); if (tag) { k.fillStyle = '#7a3a12'; k.font = `900 ${Math.max(9, h * .44)}px ${FONT}`; k.textAlign = 'center'; k.textBaseline = 'middle'; k.fillText('5kg', x, y - h * .46); } return; } const q"), ("const later = () => { touch(); ui();", "const later = () => { touch(); ui(); g.off?.();")],
    at="window.__t = {",
    api="""// 3Dの画面へわたす物。計算は、上のプログラムのまま
Object.assign(g, { K, SPOTS, LV, SN, S, G, leg, hist, kgs, kg, f0, heatRGB, heatT, legal, wrapd, fire, EVO, Crowd, frame, shareText, canMove, touch, sfx, put, tapAt, gamePick, setMode,
  // 通し再生：今のようすを、とっておいて、もどす
  save() { return { S: { ...S }, G: { ...G }, cr, mode, running, demo, demoT, demoI, hist: hist.slice(), marks: marks.slice(), ht, plat, vv, lastEv, job, curveN, msg: $('moMsg').innerHTML }; },
  back(o) { Object.assign(S, o.S); for (const k in G) delete G[k]; Object.assign(G, o.G); cr = o.cr; mode = o.mode; demo = o.demo; demoT = o.demoT; demoI = o.demoI; hist.length = marks.length = 0; hist.push(...o.hist); marks.push(...o.marks); ht = o.ht; plat = o.plat; vv = o.vv; lastEv = o.lastEv; job = o.job; curveN = o.curveN; for (const k in leg) delete leg[k]; setRun(o.running); $('moDemo').hidden = !demo; msg(o.msg); syncSl(); ui(); },
  scene(o) { mode = 'lab'; demo = false; job = null; Object.assign(S, { rate: 180, z: 0, mean: 0, spread: 1, spot: 1, wide: false, drive: 1, seed: 7, x: null, y: null }, o); lastEv = null; plat = 0; make(false); resetMax(); if (!running) setRun(true); syncSl(); ui(); },
  ev(l) { for (const e of l) cr.push(e, EVO[e]); },
  // 6つの場所を、同じ人たちの中でくらべる（③と同じ計算）
  six(o, seq) { return SPOTS.map((s, i) => { const c = new Crowd({ rate: 180, z: 0, mean: 0, spread: 1, drive: 1, seed: 7, wide: false, ...o, spot: i }); c.bump = K.BUMP; for (const e of seq) c.push(e, EVO[e]); let n = 0; while (n++ < 5400) { c.step(K.DT); if (!c.busy()) break; } return { spot: i, max: c.max }; }); } });
Object.defineProperties(g, { cr: { get: () => cr }, lx: { get: () => lx }, ly: { get: () => ly }, px0: { get: () => px0 }, plat: { get: () => plat }, vv: { get: () => vv }, mode: { get: () => mode }, demo: { get: () => demo }, running: { get: () => running }, lastCmp: { get: () => lastCmp } });""",
    text=[('電車は、絵の右へ進んでいます。</p>', '電車は、絵の右へ進んでいます。（「ななめ上」と「真上」の見え方のとき）</p>'),
          ('<span class="g"><button type="button" id="moPause"', '<span class="g"><button type="button" id="kAuto">▶ 通しで見る</button><button type="button" id="moPause"'),
          ('<li>荷物は、絵の一部の人にかいてあるだけで、計算には入れていません。</li>', '<li>荷物は、絵の一部の人にかいてあるだけで、計算には入れていません。</li>\n<li>3Dの絵の、顔・服・車内の形・外の景色はイメージで、実在の電車や駅ではありません。人の体の大きさ・立っている場所・色と光の帯の太さは、計算の結果です。車内の左右（絵のはし）は、同じ人たちのくり返しです。</li>')],
    css="""#mo3{margin:0;padding:0!important}#moWrap{border:0!important;border-radius:16px!important;background:none!important}@media (min-width:900px){#moWrap{max-width:none!important}}
#mo3 #view3d.kx-st:not(.og){height:min(70vh,600px);margin:0;width:100%;box-shadow:none;border-radius:16px}#view3d .cine-cv{cursor:grab}#view3d .cine-cv:focus-visible{box-shadow:inset 0 0 0 3px #2aa0c8}#view3d .cine-zoom{display:none}#view3d #kSnd{display:none}#view3d .kx-ic{right:14px;top:14px}#view3d #kHud b{font-size:20px}#moDemo{left:auto!important;right:68px!important;top:19px!important;bottom:auto!important;transform:none!important;z-index:4}#view3d[data-auto="1"] #kAct{visibility:hidden}#view3d[data-auto="1"] #kPop{bottom:16px}#moWrap:has(#view3d[data-auto="1"]) #moDemo{display:none}
.st-l.you span{background:#0b5f86!important;font-weight:900;font-size:14px;box-shadow:0 0 0 2px #fff,0 6px 16px rgba(0,0,0,.35)}.st-l.you span::after{content:"";position:absolute;left:50%;bottom:-9px;margin-left:-6px;border:6px solid transparent;border-top-color:#fff;border-bottom:0}.st-l.you[data-k="1"] span{background:#c98a12!important}.st-l.you[data-k="2"] span{background:#d5551d!important}.st-l.you[data-k="3"] span{background:#a81f3a!important}
.st-l.ar span{background:rgba(9,92,122,.92)!important;font-weight:800}.st-l.sp span{background:#fff!important;color:#0b3a52;font-size:18px;font-weight:900;width:36px;height:36px;line-height:36px;padding:0;text-align:center;box-shadow:0 0 0 3px #0b4f70,0 6px 16px rgba(0,0,0,.35)}.st-l.sp i{font-style:normal;font-size:12px;margin-left:3px}.st-l.sp[data-k=on] span{width:auto;padding:0 12px;border-radius:99px;white-space:nowrap;background:#ffd640!important;box-shadow:0 0 0 3px #e08a00,0 6px 16px rgba(0,0,0,.35)}
.st-l.pl span{text-align:center;background:rgba(10,26,36,.86)!important;line-height:1.3;border-radius:11px;font-size:11.5px;font-weight:700}.st-l.pl span b{display:block;font-size:1.35em;font-weight:900}.st-l.pl[data-k=ok] span{background:rgba(6,95,70,.94)!important}.st-l.pl[data-k=ng] span{background:rgba(158,24,56,.94)!important}
#view3d #kPop{text-wrap:balance;word-break:auto-phrase}@media (max-width:640px){#mo3 #view3d.kx-st:not(.og){height:min(48vh,384px);margin:0;width:100%}.lab #moWrap{top:62px!important}#view3d #kHud{left:7px;top:7px;padding:4px 1px 5px;border-radius:12px;max-width:calc(100% - 60px)}#view3d #kHud div{padding:0 8px;min-width:0}#view3d #kHud small{font-size:10px}#view3d #kHud b{font-size:15.5px}#view3d .kx-ic{right:7px;top:7px;flex-direction:column}#view3d .kx-ic button{width:36px;height:36px}#view3d #kAct{bottom:7px}#view3d .kx-tg{padding:3px;border-radius:14px}#view3d .kx-tg button{min-height:38px;font-size:12px;padding:3px 2px;letter-spacing:-.03em}#moDemo{top:auto!important;right:auto!important;left:50%!important;transform:translateX(-50%)!important;bottom:60px!important}#view3d #kPop{bottom:12px}#view3d #kPop b{font-size:14.5px}#view3d #kPop span{font-size:12px}.mo-ov{flex-wrap:wrap}.st-l.sp[data-k=on] span{padding:0 9px}.st-l.sp i{font-size:10px}.st-l.pl span{font-size:9.5px;padding:.2em .42em;border-radius:8px}.mo-ov .g button{padding:6px 10px}}"""))
