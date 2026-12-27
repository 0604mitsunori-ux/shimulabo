# -*- coding: utf-8 -*-
"""ホットケーキを焼く：大きな画面を3Dに作りなおし（計算・つまみ・採点・実験・記事は元のまま）。 python3 scripts/renew_hotcake_yaku.py"""
from _kit_page import btn
from _renew3d import swap
swap(dict(slug="hotcake-yaku", script="renew_hotcake_yaku.py", id="hcWrap3", wait="台所をじゅんびしています",
    theme=dict(ac="#b4560f", a1="#f0a23c", a2="#c4581c", bg="radial-gradient(circle at 50% 40%,#e9d8bd,#b08a62)", pn="rgba(58,34,16,.62)", tn="#fbf0df", sb="#f0dcc0"),
    aria="朝の台所の3D。ボウルで生地をまぜ、ガスの火にかけたフライパンに流し、表面に泡がプツプツ出てきたらひっくり返し、お皿にのせてバターとシロップをかける",
    hud=[("フライパン", "—", "℃"), ("焼いた時間", "0:00", "おもて"), ("厚さ", "—", "cm")],
    act=btn("kGo", "🥣 まずは、まぜる") + btn("kStir", "🥄 5回まぜる", True) + btn("kCut", "🔪 切って見る", True) + btn("kHeat", "🌡 温度の色", True) + btn("kAuto", "▶ お手本を見る", True),
    canvas=r'<div id="hcWrap">.*?</div>\s*</div>(?=\s*<p class="hc-stat")', cut=[
        ("  function draw() {", "  // ---------- 画面の文字", ""),
        ("  function drawBowl(g, w, h) {", "  function drawSection(", ""),
        ("  let pd = null;", "  document.addEventListener('keydown'", ""),
    ],
    rep=[("$('hcHud').innerHTML = s; ", ""), ("if (mainVis) draw(); ", ""), ("ui(); labUI(); draw();", "ui(); labUI();"), ("() => { draw(); labDraw(); }", "() => { labDraw(); }"), ("$('hcMain').getBoundingClientRect()", "$('view3d').getBoundingClientRect()"), (" io.observe($('hcMain'));", ""),
         ("type: 'pour', t: 0, dur: RM ? 0.01 : 1.1", "type: 'pour', t: 0, dur: RM ? 0.01 : 2.6"), ("type: 'flip', t: 0, dur: RM ? 0.01 : 0.75", "type: 'flip', t: 0, dur: RM ? 0.01 : 1.5"), ("type: 'plate', t: 0, dur: RM ? 0.01 : 0.9", "type: 'plate', t: 0, dur: RM ? 0.01 : 1.3")],
    drop=["$('hcSnd').add"], at="  let lastT = 0;", api="  Object.assign(g, { C, st, stir, act, reset, ui, step, flip, finish, result, newSim, shareText });",
    text=[], css="#hcWrap3{margin:0 0 10px}#kAct [hidden]{display:none}#kAct .kx-bt.on{background:#f0a23c;color:#3a2010}#kGo:disabled{opacity:.55}"))
