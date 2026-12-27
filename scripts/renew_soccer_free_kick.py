# -*- coding: utf-8 -*-
"""曲がるフリーキック：3Dに作りなおし（リクエスト「サッカーゲーム作って」）。 python3 scripts/renew_soccer_free_kick.py"""
from _kit_page import group, btn, slider, chart
from _renew3d import renew
P = dict(slug="soccer-free-kick", wait="スタジアムのじゅんび中",
  theme=dict(ac="#a3281c", a1="#ff6a4a", a2="#d3202f", bg="linear-gradient(180deg,#0a1230,#1a2c5c 55%,#24502c)", pn="rgba(10,16,38,.66)", tn="#fdeee9", sb="#d3def8"),
  aria="夜の大きなスタジアム。赤いユニフォームの選手がフリーキックをけり、ボールが青いかべの選手たちをよけて曲がり、ゴールへ飛んでいく3D。光の筋が、ボールの通り道をあらわす",
  hud=[("ボールの速さ", "94", "km/時"), ("曲がったはば", "0.0", "m"), ("けってから", "0.00", "秒")],
  act=btn("kGo", "⚽ ける！") + btn("kCh", "🎯 的あて5本") + btn("kRep", "🔁 リプレイ", True) + btn("kAuto", "▶ 通しで見る", True),
  rows='<div class="kx-row">' + group("pre", "おてほん", [("0", "右に曲げる"), ("1", "左に曲げる"), ("2", "かべをこえて落とす"), ("3", "回転なし"), ("4", "遠くから強く")]) + '</div><div class="kx-row">' + group("cam", "見る場所", [("back", "うしろ"), ("ball", "ボールを追う"), ("top", "上から"), ("side", "よこ"), ("gk", "キーパーの目"), ("net", "ゴールのうしろ"), ("foot", "足もと"), ("air", "🌀 空気の流れ")]) + '</div><div class="kx-row">' + group("gk", "キーパー", [("x", "なし"), ("0", "やさしい"), ("1", "ふつう"), ("2", "つよい")]) + group("wall", "かべ", [("0", "なし"), ("1", "立つ"), ("2", "ジャンプ")]) + '</div><div class="kx-row">' + group("slow", "時間の速さ", [("1", "ふつう"), ("5", "5分の1"), ("12", "12分の1")]) + group("guide", "予想の線", [("0", "とちゅうまで"), ("1", "ゴールまで")]) + '</div><div class="kx-sls">' + slider("spin", "横の回転", -12, 12, .5, 8) + slider("top", "たての回転", -8, 8, .5, 0) + slider("speed", "ボールの速さ", 15, 32, .5, 26) + slider("elev", "打ち上げる角度", 4, 32, .1, 16.5) + slider("dir", "ける向き", -20, 20, .2, -2) + slider("dist", "ゴールまでのきょり", 16.5, 35, .5, 22) + slider("pos", "ボールの場所", -10, 10, .5, 0) + "</div>",
  after=chart("fkTop", "上から見た図（右がゴール）", "オレンジが今のけり方、灰色の点線は回転なしでけった時。", [("#f0641e", "今のけり方"), ("#8a96aa", "回転なし")])
    + chart("fkSide", "横から見た図", "かべの上をこえて、バーの下に入るでしょうか。", [("#f0641e", "今のけり方"), ("#8a96aa", "回転なし"), ("#2f74d0", "空気がない所（真空）")]) + chart("fkA", "回転をふやすと、どれだけ曲がる？", "今のきょり・速さ・角度で、横の回転だけを変えた計算です。"),
  css="""#fkGrab{position:absolute;z-index:3;width:104px;height:104px;margin:-52px 0 0 -52px;left:0;top:0;border-radius:50%;cursor:grab;touch-action:none;opacity:0;pointer-events:none;transition:opacity .3s}#fkGrab.on{opacity:1;pointer-events:auto}#fkGrab::before{content:"";position:absolute;inset:16px;border-radius:50%;border:2.5px solid rgba(255,214,90,.95);box-shadow:0 0 18px rgba(255,190,60,.6);animation:fkP 1.5s ease-in-out infinite}@keyframes fkP{50%{transform:scale(1.16);opacity:.45}}#fkGrab.pull::before{animation:none;opacity:.5}
#fkBand{position:absolute;inset:0;width:100%;height:100%;z-index:2;pointer-events:none;overflow:visible}
#fkPad{position:absolute;left:14px;top:84px;z-index:3;width:104px;text-align:center;border-radius:18px;background:var(--pn);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);padding:5px 6px 6px;transition:opacity .3s}#fkPad small{display:block;color:var(--sb);font-size:11.5px;font-weight:700}#fkPad svg{display:block;width:100%;cursor:crosshair;touch-action:none}#fkPad.off{opacity:0;pointer-events:none}
#view3d .fk-lb span{background:rgba(255,206,70,.95);color:#2a1a00;font-size:15px;font-weight:900}#view3d .fk-lb.w span{background:rgba(10,18,40,.72);color:#eaf3ff;font-size:13px}
#fkRep{position:absolute;inset:0;z-index:2;pointer-events:none;opacity:0;transition:opacity .25s}#fkRep.on{opacity:1}#fkRep::before,#fkRep::after{content:"";position:absolute;left:0;right:0;height:7%;background:#000}#fkRep::before{top:0}#fkRep::after{bottom:0}#fkRep b{position:absolute;right:16px;top:calc(7% + 14px);color:#fff;font-weight:900;font-size:15px;letter-spacing:.08em;background:#d3202f;border-radius:6px;padding:3px 10px}.fk-in #kHud,.fk-in #fkPad,.fk-in .kx-ic,.fk-in .cine-zoom{opacity:0;pointer-events:none}#kHud,.kx-ic{transition:opacity .25s}
#fkFx{position:absolute;left:50%;top:30%;transform:translate(-50%,-50%) scale(.6);z-index:3;color:#fff;font-weight:900;font-size:clamp(34px,8vw,84px);white-space:nowrap;pointer-events:none;opacity:0;text-shadow:0 4px 30px rgba(0,0,0,.6),0 0 50px rgba(255,190,60,.55);transition:opacity .25s,transform .35s cubic-bezier(.2,1.6,.4,1)}#fkFx.on{opacity:1;transform:translate(-50%,-50%) scale(1)}
#fkCh{position:absolute;left:50%;top:14px;transform:translateX(-50%);z-index:3;display:flex;gap:7px;background:var(--pn);border-radius:99px;padding:7px 14px;color:#fff;font-weight:900;font-size:14px;align-items:center;-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px)}#fkCh i{font-style:normal;width:22px;height:22px;border-radius:50%;display:grid;place-items:center;font-size:12px;background:rgba(255,255,255,.16)}#fkCh i.g{background:#f0a01e}#fkCh i.h{background:#e23a2a}#fkCh i.m{background:#5b6680}#fkCh i.n{outline:2px solid #ffd24a}#fkCh[hidden]{display:none}
#fkTop,#fkSide{min-height:0}.fk-svg{display:block;width:100%;height:auto;border-radius:12px}.fk-svg text{font-size:13px;font-weight:700}
@media (max-width:640px){#fkPad{left:10px;top:74px;width:86px}#fkCh{top:auto;bottom:134px;font-size:13px;padding:6px 11px}#fkFx{top:34%}#fkGrab{width:96px;height:96px;margin:-48px 0 0 -48px}}
@media (prefers-reduced-motion:reduce){#fkGrab::before{animation:none}#fkFx{transition:opacity .2s}}""",
  deps=["sims/pk-3d/players.js", "sims/pk-3d/stadium.js"],
  text=[
    ("ボールのどこを蹴るかをえらび、画面を引っぱってはなすと、フリーキックが飛んでいきます。回転をかけると、ボールはかべをよけて曲がります。なぜ曲がるのでしょう。蹴りながら、しくみをたしかめましょう。", "夜のスタジアムで、フリーキック。ボールを引っぱって、はなすと飛んでいきます。回転をかけると、ボールはかべをよけて曲がります。なぜ曲がるのでしょう。リプレイと「空気の流れ」で、しくみをたしかめましょう。"),
    ("<li><b>ボールのどこを蹴るか</b>を、ボールの絵をタップしてえらびます。中心からずれた所を蹴ると、ボールに回転がかかります。</li>", "<li><b>ボールのどこを蹴るか</b>を、画面の左にあるボールの絵をさわってえらびます。中心からずれた所を蹴ると、ボールに回転がかかります。</li>"),
    ("<li>大きな画面を<b>下に引っぱって、はなす</b>と蹴ります。", "<li>黄色い輪のついたボールを<b>下に引っぱって、はなす</b>と蹴ります。"),
    ("「⚽ このまま蹴る」ボタンでも蹴れます。</li>", "「⚽ ける！」ボタンでも蹴れます。<b>ゴールの中をさわる</b>と、そこを通るように向きと角度を合わせます。</li>"),
    ("<li>蹴ったあと、<b>曲がった幅・最高の高さ・ゴールまでの時間・ゴールでの速さ</b>が出ます。下の図で「回転なしならこう飛ぶ」点線とくらべられます。</li>", "<li>蹴ったあと、<b>曲がった幅・最高の高さ・ゴールまでの時間・ゴールでの速さ</b>が出ます。白い点線は「回転なしならこう飛ぶ」線です。ゴールが決まると、スローのリプレイが流れます。</li>\n<li>「見る場所」を<b>🌀 空気の流れ</b>にすると、回転するボールのまわりで、空気がどう流れるかを見られます（式でかいた模式図です）。</li>"),
    ("下の図の「空気なしもくらべる」を入れると、真空での軌道が水色の点線で出ます。", "上の「横から見た図」では、真空での軌道を青い点線で見くらべられます。"),
    ("<li>かべの人は、高さ1.8m・はば0.5mで、ジャンプしないとしています。人数はきょりと位置で3〜5人にしています。これはゲーム用の設定です。</li>", "<li>かべの人は、高さ1.8m・はば0.5mとしています。はじめはジャンプしません。「ジャンプ」をえらぶと、いちばん高い時で約43cmとび上がります。人数はきょりと位置で3〜5人にしています。これはゲーム用の設定です。</li>\n<li>選手の動き、ボールがはね返る様子、あみのゆれは、見た目のためのもので、計算の結果は変えていません。空気の流れの絵は、回転する円柱のまわりの流れの式をもとにした模式図です。</li>"),
  ])
if __name__ == "__main__": renew(P)
