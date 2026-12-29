# -*- coding: utf-8 -*-
"""自分だけの学校を作る：上から見た平らな絵を、子どもたちが動く3Dの学校に作りなおし（1日の動き・4つの点数・グラフ・記事は元のまま）。 python3 scripts/renew_gakkou_tsukuru.py"""
import io, os, re
from _kit_page import ROOT, group
from _renew3d import swap
OLD = io.open(os.path.join(ROOT, "_analysis", "simcheck", "renew3d", "gakkou-tsukuru.old.html"), encoding="utf-8").read()
g1 = lambda p: re.search(p, OLD, re.S).group(0)
HINT = g1(r'    <p class="gt-hint">下のパレットで置くもの.*?</p>\n'); SPD = g1(r'    <div class="gt-chips" id="gtSpeed">.*?</div>\n')
swap(dict(slug="gakkou-tsukuru", script="renew_gakkou_tsukuru.py", id="gtK", wait="学校をじゅんびしています",
    theme=dict(ac="#2f7a3a", a1="#f7cf5a", a2="#2f7a3a", bg="linear-gradient(#bfe3f7,#e8f4e0 60%,#9ac47a)", pn="rgba(20,46,26,.66)", tn="#fff", sb="#fff0b8"),
    aria="3Dの学校。マス目に教室・ろうか・校庭などがならび、子どもたちが時間わりにそって歩いている。混んだろうかは、ゆかが黄色や赤に光る",
    hud=[("時刻", "—"), ("学校にいる子", "—"), ("総合点", "—")],
    act='<button type="button" class="kx-bt sub" id="kAuto">▶ 通しで見る</button>',
    rows='<div class="kx-row">' + group("cam", "カメラ", [("all", "学校ぜんたい"), ("top", "真上から"), ("near", "部屋の中"), ("follow", "子どもについていく"), ("eye", "子どもの目線")]) + '<div class="kx-gp" id="gtNx" hidden><button type="button" id="kNext">つぎの部屋 →</button></div><div class="kx-gp" id="gtNk" hidden><button type="button" id="kKid">べつの子 →</button></div></div><div class="kx-row">' + group("roof", "屋根", [("0", "はずす"), ("1", "のせる")]) + group("season", "季節", [("spring", "春"), ("summer", "夏"), ("autumn", "秋")]) + '</div>',
    canvas=r'<canvas class="gt-cv" id="gtCv".*?</canvas>',
    cut=[("  // 部屋の絵。座標は", "  const PCOL = {", "  // 学校の絵は3D（view3d.js）がかく。ここは計算とグラフだけ\n"),
         ("  function kidDot(", "  const PARTS = [[", ""),
         ("  const cellAt = e =>", "  function restart() {", "")],
    rep=[("  const $ = id => document.getElementById(id);", "  const $ = id => document.getElementById(id), VW = g;"),
         ("  function save() { try", "  function save() { if (VW.quiet) return; try"),
         ("play: false, speed: 10,", "play: false, speed: 1.5,"),
         ("const sc = score(); drawMain(); drawMeter", "const sc = score(); drawMeter"),
         ("acc += dt * st.speed;", "acc += dt * (VW.spd ? VW.spd(st.speed) : st.speed);"),
         ("forEach(c => fx.push({", "forEach(c => VW.fx?.(c) || fx.push({")],
    at="  window.__t = {",
    api="""  Object.assign(g, { CFG, K, COLS, ROWS, NC, GATE, NB, TY, SB, st, placeAt, resetAll, score, clock, starTxt, relayout, tick, shareText, startGrid, isRoom, redo() { domKey = ''; }, phase() { const p = sim ? phaseAt(sim, sim.t) : null; return !A.classes.length ? '' : ended ? '下校しました' : p ? p.label : 'いどう'; }, getSim: () => ({ sim, acc, ended }), putSim(o) { sim = o.sim; acc = o.acc; ended = o.ended; fx = []; domKey = ''; dayT = -1; } });
  const RO = { A: () => A, sim: () => sim, R0: () => R0, heat: () => heat, acc: () => acc, TT: () => TT, RM: () => RM, ended: () => ended }; for (const k in RO) Object.defineProperty(g, k, { get: RO[k] });""",
    text=[(HINT, HINT.replace("下のパレットで", "下のボタンで").replace("ろうかは、こむと<b>黄色→赤</b>になります。</p>", "ろうかは、こむと<b>黄色→赤</b>に光ります。絵を横にすべらせると、見る向きが変わります。置く場所をねらいにくい時は、カメラを「真上から」にしてください。</p>\n    <p class=\"gt-hint\">※3Dの学校は、1マスを同じ大きさの部屋にした模型です（体育館・プール・校庭は、本物よりずっと小さくしています）。</p>")),
          (SPD, SPD.replace('<button type="button" data-v="4">', '<button type="button" data-v="0.28">歩く速さ</button><button type="button" data-v="1.5">じっくり</button><button type="button" data-v="4">').replace("</div>\n", '<label class="gt-ck"><input type="checkbox" id="gtSlow" checked> 近くで見る時は、歩く速さにする</label><label class="gt-ck"><input type="checkbox" id="gtFf" checked> だれも歩いていない時は、早送り</label></div>\n'))],
    css="""#gtK{margin:0 0 6px}#view3d.kx-st{height:min(74vh,640px);border-radius:16px;overflow:hidden}#view3d #kHud b{font-size:19px;white-space:nowrap}#view3d canvas.cine-cv:focus-visible{outline:3px solid #f7cf5a;outline-offset:-4px}
.cine-l.gt-l span{background:rgba(20,46,26,.84);color:#fff;font-weight:800;font-size:13px;padding:4px 10px;border-radius:99px;white-space:nowrap}
@media (max-width:640px){#view3d #kHud b{font-size:14px}#view3d #kHud small{font-size:10px;white-space:nowrap}#view3d #kHud div{padding:0 7px;min-width:0;flex:none}}@media (max-width:360px){#view3d #kHud b{font-size:12.5px}#view3d #kHud small{font-size:9px}#view3d #kHud div{padding:0 5px}}
.gt-ck{display:inline-flex;align-items:center;gap:6px;font-size:13px;font-weight:800;min-height:40px;padding:0 6px;cursor:pointer}.gt-ck input{width:20px;height:20px;accent-color:#2f7a3a}"""))
