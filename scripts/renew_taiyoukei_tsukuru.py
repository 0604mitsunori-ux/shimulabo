# -*- coding: utf-8 -*-
"""自分だけの太陽系を作ろう：3Dに作りなおし（リクエスト「太陽系を作れる」）。 python3 scripts/renew_taiyoukei_tsukuru.py"""
from _kit_page import group, btn, slider
from _renew3d import renew
sum_ = "".join(f'<div><span>{a}</span><b id="{i}"></b><small id="{i}s"></small></div>' for i, a in [("sT", "たった時間"), ("sP", "残っている惑星"), ("sH", "水の帯の中の惑星"), ("sE", "できごと")])
P = dict(slug="taiyoukei-tsukuru", wait="宇宙を作っています",
  theme=dict(ac="#4a3fb8", a1="#8a7cff", a2="#4a3fd0", bg="radial-gradient(circle at 50% 45%,#2a2010,#060814 60%)", pn="rgba(10,12,28,.66)", tn="#eeeafc", sb="#d4d3ec"),
  aria="宇宙の3D。まんなかで燃える星のまわりを、海と雲のある惑星、しまもようのガスの惑星、輪のある惑星、尾をひく彗星が回っている。緑色に光る帯は、水が液体でいられる場所",
  hud=[("たった時間", "0.00", "年"), ("惑星", "—", "個"), ("水の帯の中", "—", "個")],
  act=btn("kGo", "⏸ 一時停止") + btn("kBack", "↩ 全体にもどる", True) + btn("kReal", "🌍 本物の太陽系", True) + btn("kAuto", "▶ 通しで見る", True),
  rows='<p class="tk-note" id="tkNote" aria-live="polite"></p><div class="kx-row">' + group("hand", "画面をさわると", [("place", "👆 星を置く"), ("look", "🎥 見る向きを変える")]) + group("cam", "見る場所", [("all", "全体"), ("star", "⭐ 中心の星"), ("one", "🪐 惑星のそば")]) + btn("kNext", "次の惑星 ▶", True) + '</div><div class="kx-row">'
    + group("type", "置く星", [("rock", "🪨 岩石の星"), ("gas", "🪐 ガスの巨大な星"), ("ice", "🧊 氷の星"), ("comet", "☄️ 彗星")]) + group("size", "大きさ", [("0", "小"), ("1", "中"), ("2", "大")]) + '<p id="tyCm" hidden>彗星（すいせい）は、氷とちりでできた小さな天体。星に近づくと尾がのびます。タップすると、細長い軌道になるように、おそめの速さで置かれます。</p></div><div class="kx-row">'
    + group("star", "中心の星", [("m4", "🔴 赤い小さな星"), ("k5", "🟠 オレンジの星"), ("g2", "🟡 太陽とおなじ星"), ("f5", "⚪ 白い星"), ("a5", "🔵 青白い大きな星")]) + '<p class="tk-info" id="tkStarInfo"></p></div><div class="kx-row">'
    + group("spd", "時間の速さ（1秒で）", [(".02", "約7日"), (".08", "約1か月"), (".25", "3か月"), ("1", "1年"), ("5", "5年"), ("25", "25年")]) + btn("kWarp", "⏩ 100年後まで", True) + btn("kUndo", "↩ 1つもどす", True) + btn("kClear", "🗑 ぜんぶ消す", True) + '</div><div class="kx-sls">' + slider("r", "見るはんい", 0, 1000, 1, 500) + '</div><div class="kx-row">' + btn("kFit", "🔭 ぜんぶ見る", True) + group("gap", "きょりの見せ方", [("1", "本物の比"), (".5", "遠くを縮める")]) + "</div>",
  after='<div class="tk-res" id="tkRes" hidden></div><div class="kx-ch"><h3>いまの太陽系</h3><div class="tk-sum">' + sum_ + '</div><p>名前をおすと、その星のそばまで行けます。</p><ul id="tkList"></ul></div>',
  css="""#view3d .ty-nm span{background:rgba(8,10,26,.62);color:#fff;font-size:12.5px;font-weight:800;padding:1px 8px}#view3d .ty-hz span{background:rgba(4,60,44,.78);color:#c8ffe6;font-size:13px;font-weight:900}#view3d .ty-pin span{background:rgba(255,255,255,.95);color:#2a1f80;font-size:14px;font-weight:900}
#tyCard{position:absolute;left:14px;top:84px;z-index:3;width:216px;background:var(--pn);border-radius:16px;padding:11px 14px;color:#fff;-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px)}#tyCard[hidden]{display:none}#tyCard b{display:block;font-size:19px;line-height:1.3}#tyCard span{display:block;font-size:13px;line-height:1.65;color:var(--sb)}#tyCard small{display:block;font-size:12.5px;line-height:1.6;margin-top:5px}#tyCard em{display:inline-block;font-style:normal;font-weight:900;font-size:12.5px;margin-top:5px;border-radius:99px;padding:2px 10px;color:#fff}.z-1{background:#b23a0e}.z0{background:#0b7a55}.z1{background:#2a57b8}
#tyBan{position:absolute;left:50%;top:22%;transform:translate(-50%,-14px);z-index:4;background:rgba(190,255,226,.96);color:#05402c;font-size:17px;border-radius:99px;padding:9px 20px;opacity:0;transition:.5s;pointer-events:none;white-space:nowrap}#tyBan.on{opacity:1;transform:translate(-50%,0)}
.tk-note{margin:2px 2px 10px;font-size:14.5px;line-height:1.75;font-weight:700;color:#33306a;min-height:1.75em}#tyCm,.tk-info{width:100%;margin:6px 0 0;font-size:13.5px;line-height:1.8;color:#3c4658}.kx [data-g=size] small{font-weight:600;opacity:.78}.kx button[hidden],.kx [data-g][hidden]{display:none}
.tk-res{background:#e8fbf2;border-radius:12px;padding:12px 15px;margin:14px 2px;font-size:15px;line-height:1.8;color:#0a4a34}.tk-sum{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:10px 0}.tk-sum div{background:#f4f3fb;border-radius:12px;padding:10px 12px}.tk-sum span,.tk-sum small{display:block;font-size:12.5px;color:#4c5262;line-height:1.5}.tk-sum b{display:block;font-size:20px;color:#4a3fb8}
#tkList{list-style:none;margin:8px 0 0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:8px}#tkList li{margin:0;display:block;padding:0;border:0;background:none}.tk-res[hidden]{display:none}#tkList li>span{display:block;padding:8px;font-size:14px;color:#4c5262}#tkList button{width:100%;display:grid;grid-template-columns:18px 1fr auto;gap:10px;align-items:center;text-align:left;background:#f7f6fc;border:1.5px solid #e2dff2;border-radius:12px;padding:9px 12px;cursor:pointer;font:inherit;color:#1c2030}#tkList button.on,#tkList button:hover{border-color:#6a5cf0;background:#efecff}#tkList i{width:16px;height:16px;border-radius:50%;box-shadow:inset -4px -3px 6px rgba(0,0,0,.45)}#tkList b{display:block;font-size:15px}#tkList span{font-size:12.5px;color:#4c5262;line-height:1.5}#tkList em{font-style:normal;font-size:12px;font-weight:800;color:#fff;border-radius:99px;padding:3px 9px;white-space:nowrap}
@media (max-width:640px){#tyCard{left:10px;top:74px;width:178px;padding:8px 11px}#tyCard b{font-size:16px}#tyCard span,#tyCard small{font-size:11.5px}#tyBan{font-size:14px}.tk-sum{grid-template-columns:1fr 1fr}#tkList{grid-template-columns:1fr}}""",
  deps=[],
  text=[
    ("<b>宇宙に置く</b>：黒い画面を<b>タップ（クリック）</b>すると", "<b>宇宙に置く</b>：3Dの宇宙を<b>タップ（クリック）</b>すると"),
    ("「早送り」や「100年後まで進める」で", "「時間の速さ」や「100年後まで」のボタンで"),
    ("「🌍 本物の太陽系を置く」をおすと", "「🌍 本物の太陽系」をおすと"),
    ("「＋」「−」で拡大・縮小ができます（スマホは2本指でも）。右上の「帯のあたり」「全体」で、見るはんいを切りかえられます。", "惑星の名前や「惑星のそば」をおすと、表面のもようが見えるところまで近づけます（そばで見ている間は、時間がゆっくり進みます）。「見るはんい」のつまみで広く見たりせまく見たりでき、「見る向きを変える」をえらぶと、指やマウスでぐるりと見回せます。"),
    ("「本物の太陽系を置く」で使っている数字です", "「本物の太陽系」のボタンで使っている数字です"),
    ("このシミュレーターでは、帯の中にある岩石の星を、青い海の星の絵にしています。「海を持てるかもしれない」という意味です。", "このシミュレーターでは、帯の中にある岩石の星を、海と雲のある星にしています。「海を持てるかもしれない」という意味です。帯の内がわでは岩や溶岩の星、外がわでは氷の星に変わります。"),
    ("<li>「本物の太陽系を置く」では、", "<li>「本物の太陽系」では、"),
    ("<li>星と惑星の絵の大きさは、本物の比ではありません。本物の比でかくと、惑星は小さすぎて見えません。</li>", "<li>星と惑星の大きさは、本物の比ではありません。本物の比でかくと、惑星は小さすぎて見えません。表面のもよう（大陸・雲・しま・クレーター）は、それらしく作ったもので、本物の地図ではありません。</li>\n<li>「遠くを縮める」をえらぶと、遠い惑星までいちどに見えるように、星からのきょりを縮めてかきます。そのため、細長い軌道の形は、本物の形と少しちがって見えます。計算は、どちらでも同じです。</li>"),
  ])
if __name__ == "__main__": renew(P)
