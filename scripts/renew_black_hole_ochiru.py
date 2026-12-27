# -*- coding: utf-8 -*-
"""ブラックホールに近づいたら・落ちたら：3Dに作りなおし（リクエスト「ブラックホール」）。 python3 scripts/renew_black_hole_ochiru.py"""
from _kit_page import group, btn, slider, chart
from _renew3d import renew
sum_ = lambda L: '<div class="kx-ch"><h3>今の場所の数字</h3><div class="bh-sum">' + "".join(f'<div><span>{a}</span><b id="{i}"></b><small id="{i}S">{s}</small></div>' for i, a, s in L) + "</div></div>"
P = dict(slug="black-hole-ochiru", wait="光の道すじを計算中",
  theme=dict(ac="#a8481a", a1="#ff9a4a", a2="#d8541e", bg="radial-gradient(circle at 60% 40%,#3a2010,#070912 60%)", pn="rgba(10,12,26,.66)", tn="#fdf0e6", sb="#d8d3e8"),
  aria="宇宙船の前に広がるブラックホールの3D。まっ黒な丸のまわりを、オレンジ色に光るガスの円盤が回り、円盤の奥がわが、重力で曲がった光のために、黒い丸の上にもち上がって見える",
  hud=[("中心からの距離", "10.0", "×rs"), ("時計の速さ", "—", "%"), ("頭と足の差", "—", "×地球")],
  act=btn("kGo", "🕳 落ちてみる") + btn("kBack", "↩ もとにもどす", True) + btn("kSync", "⟲ 時計を合わせる", True) + btn("kAuto", "▶ 通しで見る", True),
  rows='<div class="kx-sls bh-1">' + slider("k", "🚀 中心からの距離", 0, 1000, 1, 333) + '</div><div class="kx-row bh-g">' + group("jump", "場所", [("1000", "1000倍"), ("100", "100倍"), ("30", "30倍"), ("10", "10倍"), ("3", "3倍（円盤のふち）"), ("1.5", "1.5倍（光子球）"), ("1.01", "1.01倍（地平面のすぐ外）")]) + '</div><div class="kx-row">' + group("tab", "見るもの", [("ship", "🚀 宇宙船で近づく"), ("body", "🧍 体にかかる力")]) + group("cam", "見る向き", [("hole", "ブラックホールの方"), ("out", "ふり返って外の方")]) + '</div><div class="kx-row">' + group("pre", "ブラックホール", [("star", "⭐ 恒星質量（太陽の10倍）"), ("sgr", "🌌 いて座A*（約400万倍）"), ("m87", "🌀 M87*（約65億倍）")]) + '<p id="bhInfo"></p></div><div class="kx-sls">' + slider("m", "重さを自分で決める", .5, 10.5, .01, 6.6) + slider("h", "身長", 100, 200, 5, 150) + "</div>",
  after='<p class="bh-n" id="bhNote"></p>' + sum_([("rRs", "シュバルツシルト半径（rs）", ""), ("rPo", "宇宙船の場所", ""), ("rDi", "時間の進み方", ""), ("rTd", "頭と足の重力の差", ""), ("rSp", "スパゲッティ化がはじまる場所", ""), ("rIn", "地平面から中心までの時間", "落ちる人の時計で（どんな落ち方でも、これより短い）")])
    + '<div class="kx-ch"><h3>落ちてみる：2つの時計</h3><p id="bhRes"></p><div class="bh-two"><div><em id="bhFas"></em>自分の時計：<b id="bhFa"></b><br>場所：<b id="bhFax"></b></div><div><em id="bhFbs"></em>遠くの時計：<b id="bhFb"></b><br>見える場所：<b id="bhFbx"></b><br>見える時計：<b id="bhFbt"></b><br>光の波長：<b id="bhFbz"></b></div></div></div>'
    + chart("bhC1", "近づくほど、時計はおそくなる", "オレンジの丸が、今の場所です。横の目もりは、右へ行くほど大きくまとめています。") + chart("bhC2", "軽いブラックホールほど、体が引きのばされる", "点線は、地球の重力の10倍（スパゲッティ化のめやす）です。", [("#e0453a", "恒星質量"), ("#d99a0c", "いて座A*"), ("#2f74d0", "M87*")]),
  css="""#bhCk{position:absolute;left:14px;top:84px;z-index:3;display:flex;gap:8px;background:var(--pn);border-radius:16px;padding:8px 10px;color:#fff;text-align:center;-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px)}#bhCk[hidden]{display:none}#bhCk>div{width:78px}#bhCk svg{width:62px;height:62px;display:block;margin:0 auto 2px}#bhCk small{display:block;font-size:11px;color:var(--sb);font-weight:700}#bhCk b{font-size:15px;font-variant-numeric:tabular-nums}
#bhPip{position:absolute;z-index:3;color:#fff;pointer-events:none;display:flex;flex-direction:column;justify-content:space-between;padding:8px 11px;text-shadow:0 1px 6px #000}#bhPip[hidden]{display:none}#bhPip.far{height:auto!important;background:var(--pn);border-radius:14px;gap:2px}#bhPip b{font-size:13.5px}#bhPip span{font-size:12px;font-weight:700;line-height:1.5;white-space:pre-line}
#bhFall{position:absolute;left:14px;top:84px;z-index:3;background:var(--pn);border-radius:16px;padding:8px 14px;color:#fff;-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px)}#bhFall[hidden]{display:none}#bhFall small{display:block;font-size:12px;color:#ffc890;font-weight:800}#bhFall b{display:block;font-size:23px;line-height:1.25;font-variant-numeric:tabular-nums}#bhFall span{font-size:11.5px;color:var(--sb)}
#view3d .bh-lb span{background:rgba(255,240,226,.94);color:#5a2208;font-size:14.5px;font-weight:900}
#bhInfo{width:100%;margin:6px 0 0;font-size:13.5px;line-height:1.8;color:#3c4658}.bh-n{font-size:15px;line-height:1.85;margin:14px 2px;font-weight:700;color:#5a2a10;background:#fdf1e6;border-radius:12px;padding:10px 14px}
.bh-sum{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:10px}.bh-sum div,.bh-two div{background:#f5f4f8;border-radius:12px;padding:10px 12px}.bh-sum span,.bh-sum small{display:block;font-size:12.5px;color:#4c5262;line-height:1.55}.bh-sum b{display:block;font-size:18px;color:#a8481a;line-height:1.4}.bh-two{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:8px;font-size:14px;line-height:1.9}.bh-two em{display:block;font-style:normal;font-weight:900;color:#a8481a}
@media (max-width:640px){#kHud b{font-size:15px}#kHud small{font-size:10px;letter-spacing:-.03em;white-space:nowrap}#kHud em{font-size:9px}#kHud>div{padding-left:7px;padding-right:7px}#bhCk{left:10px;top:74px;padding:6px 7px;gap:4px}#bhCk>div{width:66px}#bhCk svg{width:48px;height:48px}#bhFall{left:10px;top:74px;padding:6px 11px;max-width:48%}#bhFall b{font-size:18px}#bhFall small{font-size:11px}#bhPip b{font-size:12px}#bhPip span{font-size:10.5px}.bh-sum{grid-template-columns:repeat(2,1fr)}.bh-two{grid-template-columns:1fr}}""",
  deps=[],
  text=[
    ("絵は「それらしく見える表現」で、光の道すじを1本ずつ正確に追いかけた映像（光線追跡）ではありません。", "3Dの景色は、画面の1点ずつ、光の道すじをこの式で逆にたどって（光線追跡）かいています。"),
    ("さいごに「落ちてみる」をおすと、", "「落ちてみる」をおすと、"),
    ("こちらに近づいてくる側（左）が明るく見えるようにしています。", "こちらに近づいてくる側が明るく、遠ざかる側が暗く赤く見えるのは、光のドップラー効果です。その強さも式で計算しています。"),
    ("重力で光が曲がるためです。この絵では、弱い重力のときに使う簡単な式（点レンズの近似）で場所をずらしています。背景の星がのびて見えるのも同じ式です。", "重力で光が曲がるためです。3Dの景色では、画面の1点ずつ、光の道すじをシュバルツシルト解の式で逆にたどって、どこから来た光かを調べています。背景の星がのびて見えるのも、同じ計算の結果です。"),
    ("宇宙船や宇宙飛行士は、見やすいように大きくかいています。", "円盤の色ともよう、星の明るさは、見やすくするためのものです。画面の広さは、遠い時は望遠鏡のように大きく、近い時は広くしています。宇宙船や宇宙飛行士は、見やすいように大きくかいています。"),
  ])
if __name__ == "__main__": renew(P)
