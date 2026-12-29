# -*- coding: utf-8 -*-
"""博物館を作る：上から見た平らな絵を、大広間の3Dの博物館に作りなおし（来館者の動き・人気度の式・お金・グラフ・記事は元のまま）。 python3 scripts/renew_hakubutsukan_tsukuru.py"""
import io, os, re
from _kit_page import ROOT, group
from _renew3d import swap
OLD = io.open(os.path.join(ROOT, "_analysis", "simcheck", "renew3d", "hakubutsukan-tsukuru.old.html"), encoding="utf-8").read()
g1 = lambda p: re.search(p, OLD, re.S).group(0)
HINT = g1(r'    <p class="hk-hint">下のパレットで置くもの.*?</p>\n'); CLOCK = g1(r"  function clock\(\) \{.*?\n"); SPD = g1(r'    <div class="hk-chips" id="hkSpeed">.*?</div>\n')
swap(dict(slug="hakubutsukan-tsukuru", script="renew_hakubutsukan_tsukuru.py", id="hkK", wait="博物館をじゅんびしています",
    theme=dict(ac="#8a5a12", a1="#f0c36a", a2="#8a5a12", bg="linear-gradient(#2a211a,#4b3a2a 60%,#1c1713)", pn="rgba(34,24,14,.66)", tn="#fff", sb="#f6e3bd"),
    aria="3Dの博物館。大広間に、自分で置いた展示と通路がならび、来館者が歩いて見て回る。混んだ通路は、床が黄色や赤に光る",
    hud=[("日にち・時刻", "—"), ("館内の人", "—"), ("人気度", "—")],
    act='<button type="button" class="kx-bt sub" id="kAuto">▶ 通しで見る</button>',
    rows='<div class="kx-row">' + group("cam", "カメラ", [("all", "館内ぜんたい"), ("top", "真上から"), ("near", "展示のそば"), ("follow", "来館者についていく"), ("eye", "来館者の目線")]) + group("light", "明かり", [("day", "昼"), ("night", "夜の博物館")]) + '<div class="kx-gp" id="hkNx" hidden><button type="button" id="kNext">つぎの展示 →</button></div></div>',
    canvas=r'<canvas class="hk-cv" id="hkCv".*?</canvas>',
    cut=[("  const ICON = {", "  function clock() {", "  // 館の中の絵は3D（view3d.js）がかく。ここは計算とグラフだけ\n"),
         ("  function drawMain(dt) {", "  const PARTS = [[", ""),
         ("  const cellAt = e =>", "  $('hkFee').addEventListener('input'", "")],
    rep=[("  const $ = id => document.getElementById(id);", "  const $ = id => document.getElementById(id), VW = g;"),
         ("  function save() { try", "  function save() { if (VW.quiet) return; try"),
         ("play: false, speed: 30,", "play: false, speed: 1.5,"),
         ("    drawMain(dt); drawMeter(dt); renderDom();", "    drawMeter(dt); renderDom();"),
         ("acc += dt * st.speed;", "acc += dt * (VW.spd ? VW.spd(st.speed) : st.speed);"),
         ("fx.length < 50) fx.push({", "fx.length < 50 && !VW.fx?.(v)) fx.push({")],
    at="  window.__t = {",
    api="""  Object.assign(g, { CFG, K, COLS, ROWS, NC, NB, TY, EX, FAC, ENT, WD, st, placeAt, resetAll, score, curS, clock, starTxt, relayout, startDay, runDay, tick, shareText, startGrid, redo() { domKey = ''; }, fresh() { D = null; occ.fill(0); acc = 0; }, setAcc(v) { acc = v; }, getDay: () => ({ D, occ: occ.slice(), acc }), putDay(o) { D = o.D; occ.set(o.occ); acc = o.acc; fx = []; } });
  const RO = { A: () => A, D: () => D, occ: () => occ, heat: () => heat, acc: () => acc, TT: () => TT, RM: () => RM }; for (const k in RO) Object.defineProperty(g, k, { get: RO[k] });""",
    text=[(HINT, HINT.replace("下のパレットで", "下のボタンで").replace("通路の色は、すいていると砂色、混むと", "通路は明るい石の床で、混むと").replace("</b>になります。</p>", "</b>に光ります。絵を横にすべらせると、見る向きが変わります。置く場所をねらいにくい時は、カメラを「真上から」にしてください。</p>\n    <p class=\"hk-hint\">※3Dの展示は、マスに入るように大きさをそろえた模型です（恐竜の骨格や機関車は、本物よりずっと小さくしています）。</p>")),
          (SPD, SPD.replace('<button type="button" data-v="8">', '<button type="button" data-v="0.4">歩く速さ</button><button type="button" data-v="1.5">じっくり</button><button type="button" data-v="8">').replace("</div>\n", '<label class="hk-slow"><input type="checkbox" id="hkSlow" checked> 近くで見る時は、歩く速さにする</label></div>\n'))],
    css="""#hkK{margin:0 0 6px}#view3d.kx-st{height:min(74vh,640px);border-radius:16px;overflow:hidden}#view3d #kHud b{font-size:19px;white-space:nowrap}#view3d canvas.cine-cv:focus-visible{outline:3px solid #f0c36a;outline-offset:-4px}
.cine-l.hk-l span{background:rgba(34,24,14,.82);color:#fff;font-weight:800;font-size:13px;padding:4px 10px;border-radius:99px;white-space:nowrap}.cine-l.hk-l.rd span{background:#c8262b}
@media (max-width:640px){#view3d #kHud b{font-size:14px}#view3d #kHud small{font-size:10px;white-space:nowrap}#view3d #kHud div{padding:0 7px;min-width:0;flex:none}}@media (max-width:360px){#view3d #kHud b{font-size:12.5px}#view3d #kHud small{font-size:9px}#view3d #kHud div{padding:0 5px}}
.hk-slow{display:inline-flex;align-items:center;gap:6px;font-size:13px;font-weight:800;min-height:40px;padding:0 6px;cursor:pointer}.hk-slow input{width:20px;height:20px;accent-color:#b45309}"""))
