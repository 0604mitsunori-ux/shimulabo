# -*- coding: utf-8 -*-
"""溶岩は何度？：平らな絵を、まん中で切った3Dの火山と、溶岩の湖に作りなおし（流れる計算・とけるかの判定・記事は元のまま）。 python3 scripts/renew_yougan_ondo.py"""
import io, os, re
from _kit_page import ROOT, btn, group
from _renew3d import swap
TH = dict(ac="#c2410c", a1="#ff9a3c", a2="#dc3b12", bg="linear-gradient(#141a33 0,#3d2a4d 45%,#8a4a4a 70%,#1c1310 100%)", pn="rgba(28,14,12,.64)", tn="#fff", sb="#ffd9b8")
ST = ";".join(f"--{k}:{v}" for k, v in TH.items())
slot = lambda m, a: f'<div class="kx cx-slot" data-m="{m}" style="{ST}" role="img" aria-label="{a}"></div>'
OLD = io.open(os.path.join(ROOT, "_analysis", "simcheck", "renew3d", "yougan-ondo.old.html"), encoding="utf-8").read()
# 3Dの火山が最初に見えるように、温度計は③へ移す
i = OLD.index('    <h2 class="yo-h">① 温度くらべ'); j = OLD.index('    <h2 class="yo-h">② 溶岩を流してみる'); k = OLD.index('    <h2 class="yo-h">④ マグマと溶岩'); THM = OLD[i:j]
swap(dict(slug="yougan-ondo", script="renew_yougan_ondo.py", id="yo3", wait="火山をじゅんびしています", theme=TH,
    aria="まん中で切った3Dの火山。地下のマグマが通り道をのぼって火口からふき出し、溶岩が斜面を流れて、黄色から赤、黒へと冷えて固まる",
    hud=[("いちばん熱い所", "—"), ("広がったはば", "0%"), ("つもった厚さ", "0%")],
    act='<div class="yo-bt" data-on="main"><button type="button" class="kx-bt sub" id="yoReset">↩ もとの山</button><button type="button" class="kx-bt" id="yoPlay">▶ ふき出させる</button></div><div class="yo-bt" data-on="drop" hidden><button type="button" class="kx-bt" id="yoAgain">🔁 もう一度のせる</button></div>',
    rows='<div class="yo-rw">' + btn("kAuto", "▶ 通しで見る", True) + group("cam", "見る所", [("cut", "切り口"), ("all", "山ぜんぶ"), ("top", "火口"), ("foot", "ふもと")]) + '</div>',
    canvas=r'<div class="yo-cv"><canvas id="yoFlow".*?</canvas></div>',
    cut=[("  // ---------- 絵 ----------", "  function probeText(i)", "  const drawFlow = () => {};\n"), ("  function particles(dt) {", "  // ---------- 表示 ----------", "\n"),
         ("  let raf = 0, last = 0, acc = 0;", "  function runSync(sec)", "  let raf = 0, acc = 0;\n  function frame(dt) { if (st.run) { acc += dt; let n = 0; while (acc >= K.DT && n < 16 && st.run) { step(K.DT); acc -= K.DT; n++; } if (n >= 16) acc = 0; } st.anim += dt; uiFlow(false); }   // 3Dの1コマごとに呼ばれる\n  const wake = () => {};\n"),
         ("  const probeAt = e =>", "  document.addEventListener('visibilitychange'", ""),
         ("  const MAT = {", "  function dropLoop(ts)", "  const drawDrop = () => {};\n"), ("  function dropLoop(ts)", "  function uiDrop()", "")],
    rep=[(" if (RM) drawDrop(); else if (!d3.raf) d3.raf = requestAnimationFrame(dropLoop); }", " d3.n = (d3.n || 0) + 1; }"), ("'▶ もう一度ふき出させる（上に重ねる）'", "'▶ もう一度（上に重ねる）'")],
    all=[("このページの②で形のちがい", "このページの①で形のちがい")],
    at="  window.__t = {",
    api="""  Object.defineProperties(g, Object.getOwnPropertyDescriptors({ st, K, N, C, TY, D, IT, d3, b0, b, hh, TT, heat, get strata() { return strata; }, get trees() { return trees; }, get RM() { return RM; }, step, measure, melts, probeText, colName, rgbT, nf, erupt, pause, resetFlow, setType, setTemp, setSlope, pick, setT3, frame, uiFlow, shareText }));""",
    text=[(THM, ""), ('    <h2 class="yo-h">④ マグマと溶岩', THM.replace("① 温度くらべ", "③ 温度くらべ") + '    <h2 class="yo-h">④ マグマと溶岩'), ("② 溶岩を流してみる", "① 溶岩を流してみる"), ("③ 物をのせたら、どうなる？</h2>\n    <div", "② 物をのせたら、どうなる？</h2>\n    <div"),
          (re.search(r'<div class="yo-cv"><canvas id="yoDrop".*?</canvas></div>', OLD).group(0), slot("drop", "溶岩の湖に物をのせるようす。とける温度や燃え出す温度が溶岩より低い物は、とけたり燃えたりする")),
          (re.search(r'    <div class="yo-ctrl">\s*<button class="btn btn-primary" id="yoPlay".*?</div>\n', OLD, re.S).group(0), ""),
          ("絵をなぞる（タップする）と、その場所の温度が出ます。", "👆 3Dの画面は、なぞると見る向きが変わります。山をタップする（マウスは重ねる）と、その場所の温度が出ます。"),
          ("<li>火口の火花、けむり、木が燃える絵は、かざりです。", "<li>3Dの山は、切り口の形が計算の結果です。おくゆきの広がり方、地下のマグマだまりと通り道の形や大きさ、木や岩、のせる物の大きさは、しくみを伝えるための絵です。</li>\n<li>火口の火花、けむり、木が燃える絵は、かざりです。"),
          ("たて方向に最大1.5倍に引きのばしています", "たて方向に1.5倍に引きのばしています")],
    css="""#yo3{margin:0;position:relative}.cx-slot{position:relative;height:min(74vh,640px);padding:0!important;margin:0 0 10px;border-radius:18px;overflow:hidden;background:#1c1310}.cx-ph{position:absolute;inset:0;width:100%!important;height:100%!important;object-fit:cover;display:block}
.cx-slot>#view3d.kx-st:not(.og){position:absolute;inset:0;height:100%;width:100%;min-height:0;margin:0;box-shadow:none}#view3d .cine-cv:focus-visible{box-shadow:inset 0 0 0 3px #ff9a3c}
#view3d .cine-zoom{display:none}#view3d .kx-ic{right:14px;top:14px}#view3d #kHud b{font-size:20px}#view3d[data-mode="main"] #kHud div:first-child b{color:#ffd48a}
.yo-bt{display:flex;gap:10px;align-items:center}#kAct [hidden]{display:none}#yoPlay,#yoAgain{min-width:190px;font-size:16.5px;line-height:1.25}#yoReset{min-height:46px;font-size:13.5px;padding:4px 16px;white-space:nowrap}#view3d[data-auto="1"] #kAct{display:none}#view3d[data-auto="1"] #kPop{bottom:22px}
.yo-rw{display:flex;gap:10px;align-items:center;margin:10px 0 8px;flex-wrap:wrap}.yo-rw .kx-bt{background:#fff;color:#9a3412;border:1.5px solid #fdba74;box-shadow:none;min-height:46px;font-size:14px;flex:0 0 auto}#yo3 .kx-gp button{min-height:46px}
.yo-tg span{background:rgba(20,10,8,.72)!important;font-size:13px!important;font-weight:800;line-height:1.4!important;padding:.3em .8em!important;border-radius:12px!important;text-align:center;color:#fff}.yo-tg.m span{background:rgba(196,48,14,.86)!important}.yo-tg i{display:block;font-style:normal;font-size:11.5px;font-weight:700;color:#ffdcb8}.yo-pb span{background:#fff!important;color:#431407!important;font-weight:900!important;font-size:13px!important;text-shadow:none!important}
@media (max-width:640px){.cx-slot{height:min(66vh,520px);margin-left:-14px;margin-right:-14px;border-radius:14px}#view3d #kHud{left:8px;top:8px;padding:5px 2px 6px;border-radius:13px}#view3d #kHud div{padding:0 9px;min-width:0}#view3d #kHud small{font-size:10.5px}#view3d #kHud b{font-size:14.5px}#view3d .kx-ic{right:8px;top:66px;flex-direction:column}#yoPlay,#yoAgain{min-width:150px;min-height:50px;font-size:15px}#yoReset{font-size:12.5px;padding:4px 12px}.yo-rw{gap:7px}.yo-rw .kx-bt{width:100%}#yo3 .kx-gp{width:100%;flex-wrap:nowrap;gap:5px}#yo3 .kx-gp small{display:none}#yo3 .kx-gp button{flex:1;padding:4px 2px;font-size:12.5px}#view3d #kPop{bottom:14px}#view3d #kPop b{font-size:16px}#view3d #kPop span{font-size:12.5px}.yo-tg span,.yo-pb span{font-size:11.5px!important}.yo-tg i{font-size:10.5px}}"""))
