# -*- coding: utf-8 -*-
"""自分だけの空港を作る：上から見た平らな絵を、海にうかぶ3Dの空港と、形が変わる旅客機に作りなおし（飛行機の式・1日の動き・人気度・グラフ・記事は元のまま）。 python3 scripts/renew_kuukou_tsukuru.py"""
import io, os, re
from _kit_page import ROOT, btn, group
from _renew3d import swap
OLD = io.open(os.path.join(ROOT, "_analysis", "simcheck", "renew3d", "kuukou-tsukuru.old.html"), encoding="utf-8").read()
g1 = lambda p: re.search(p, OLD, re.S).group(0)
CV2 = g1(r'      <canvas class="kk-cv" id="kkCv".*?</canvas>\n'); NOTE = g1(r'      <p class="kk-note" id="aNote".*?</p>\n'); HINT = g1(r'      <p class="kk-hint">下のパレットで.*?</p>\n'); TOOLS = g1(r'      <div class="kk-chips" id="kkTools".*?</div>\n      <p class="kk-tool" id="kkToolInfo"></p>\n')
CTRL = g1(r'      <div class="kk-ctrl">\s*<button class="btn btn-primary" id="kkPlay".*?</div>\n'); SPD = g1(r'      <div class="kk-chips" id="kkSpeed">.*?</div>\n'); NAME = g1(r'      <div class="kk-name">.*?</div>\n      <p class="kk-hint" style="margin-top:2px">.*?</p>\n')
swap(dict(slug="kuukou-tsukuru", script="renew_kuukou_tsukuru.py", id="kkK", wait="空港をじゅんびしています",
    theme=dict(ac="#0369a1", a1="#38bdf8", a2="#0369a1", bg="linear-gradient(#7fbfe8,#d7eefb 60%,#5fa6c4)", pn="rgba(8,32,54,.62)", tn="#fff", sb="#cfe9fb"),
    aria="3Dの空港と、自分で作った旅客機。飛行機は、つばさの大きさ・エンジンの数・座席の数・色が、えらんだとおりの形になる",
    hud=[("重さ", "—"), ("離陸の速さ", "—"), ("必要な滑走路", "—")],
    act='<button type="button" class="kx-bt sub" id="kAuto">▶ 通しで見る</button>',
    rows='<div class="kx-row" data-on="plane">' + group("pcam", "見え方", [("fly", "空の上"), ("lift", "離陸のしくみ"), ("front", "正面"), ("eng", "エンジンの近く")]) + '</div><div class="kx-row" data-on="air">' + group("cam", "カメラ", [("all", "空港ぜんたい"), ("follow", "飛行機についていく"), ("run", "滑走路のわき"), ("gate", "ゲートのそば"), ("tower", "管制塔から"), ("top", "真上から")]) + "</div>",
    canvas=r'<div id="pnlP">\s*<canvas class="kk-cv" id="kkPlane".*?</canvas>',
    cut=[("  // --- ① 飛行機の画面 ---", "  function drawLift() {", "  // 飛行機と空港の絵は3D（view3d.js）がかく。ここはグラフだけ\n"),
         ("  // --- ② 空港の画面 ---", "  function drawHist() {", ""),
         ("    const cv = $('kkCv'), cellAt", "    const shareText = () =>", "")],
    rep=[("  const $ = id => document.getElementById(id);", "  const $ = id => document.getElementById(id), VW = g;"),
         ("  function save() { try", "  function save() { if (VW.quiet) return; try"),
         ("fx.push({ x: q[0], y: q[1], t: TT, k: 'smoke' });", "VW.fx?.('land', q, p);"),
         ("acc += dt * st.speed;", "acc += dt * (VW.spd ? VW.spd(st.speed) : st.speed);"),
         ("{ step(D, .25, true); acc -= .25;", "{ VW.snap?.(D); step(D, .25, true); acc -= .25;"),
         ("      drawAir(); drawHist();\n    } else { drawBuilder(); drawLift(); }", "      drawHist();\n    } else drawLift();"),
         ("  function commit(res) {", "  function commit(res) { VW.fx?.('day', res);")],
    at="  window.__t = {",
    api="""  Object.assign(g, { CFG, K, COLS, ROWS, NC, NB, TY, WDN, LIM, st, cc, geom, engPos, starTxt, fmt, fixPlane, placeAt, sync, ctlSync, resetAll, shareText: () => st._share(), redo() { domKey = ''; }, fresh() { D = null; acc = 0; } });
  const RO = { A: () => A, P: () => P, TR: () => TR, D: () => D, acc: () => acc, TT: () => TT, RM: () => RM }; for (const k in RO) Object.defineProperty(g, k, { get: RO[k] }); g.setTT = v => { TT = v; };""",
    text=[('<div class="kk-chips" id="kkCol"', '<div id="pnlP">\n      <div class="kk-chips" id="kkCol"'), (CV2, ""), (NAME, ""), (NOTE, ""), (HINT, ""), (TOOLS, ""), (CTRL, ""), (SPD, ""),
          ('    <div id="pnlA" hidden>\n', '    <div id="pnlA" hidden>\n' + NOTE + TOOLS + CTRL + SPD.replace('<button type="button" data-v="1.2">', '<button type="button" data-v="0.35">じっくり</button><button type="button" data-v="1.2">').replace("</div>\n", '<label class="kk-slow"><input type="checkbox" id="kkSlow" checked> 離着陸のときは、ゆっくり見る</label></div>\n') + HINT.replace("下のパレットで", "上のボタンで").replace("</p>\n", " 絵を横にすべらせると、見る向きが変わります。置く場所をねらいにくい時は、カメラを「真上から」にしてください。</p>\n") + NAME),
          ("空港の動き方、人気度の計算式は、このページで決めた設定", "空港の動き方、人気度の計算式は、このページで決めた設定")],
    css="""#kkK{margin:0 0 6px}#view3d.kx-st{height:min(74vh,640px);border-radius:16px;overflow:hidden}#view3d #kHud b{font-size:19px;white-space:nowrap}#view3d canvas.cine-cv:focus-visible{outline:3px solid #7dd3fc;outline-offset:-4px}
.cine-l.kk-l span{background:rgba(8,32,54,.78);color:#fff;font-weight:800;font-size:13px;padding:4px 10px;border-radius:99px;white-space:nowrap}.cine-l.kk-l.bl span{background:#0b6fd0}.cine-l.kk-l.rd span{background:#c8262b}
@media (max-width:640px){#view3d #kHud b{font-size:14px}#view3d #kHud small{font-size:10px;white-space:nowrap}#view3d #kHud div{padding:0 7px;min-width:0;flex:none}}@media (max-width:360px){#view3d #kHud b{font-size:12.5px}#view3d #kHud small{font-size:9px}#view3d #kHud div{padding:0 5px}}
.kk-slow{display:inline-flex;align-items:center;gap:6px;font-size:13px;font-weight:800;min-height:40px;padding:0 6px;cursor:pointer}.kk-slow input{width:20px;height:20px;accent-color:#0284c7}"""))
