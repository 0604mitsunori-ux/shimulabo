# -*- coding: utf-8 -*-
"""「紙飛行機になって飛ぶ 3D」（リクエスト：自分が紙飛行機になって飛ぶシミュレーター）のページを書き出す。
   python -X utf8 scripts/gen_kami_hikouki_tobu.py  →  python -X utf8 scripts/_patch_fig3d.py kami-hikouki-tobu
   主役の3D = sims/kami-hikouki-tobu/view3d.js（world 谷と風／flight 飛び方／land 景色／town 村／plane 紙飛行機／day 空の時間／air 粒）、解説の図 = figs.js
   折り方ごとの数字は sims/kami-hikouki-tobu/flight.js の FOLDS と同じ式で、ここでも計算して表に出す"""
import html as H, io, json, math, os, hashlib, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "kami-hikouki-tobu"
NAME = "紙飛行機になって飛ぶ 3D"
CAT = "ふしぎ・現象"
REQ = "自分が紙飛行機になって飛ぶシミュレーター"   # 読者のリクエスト（原文のまま）
TITLE = "紙飛行機になって飛ぶ 3D｜夕方の谷を風にのって飛ぶ・失速と上昇気流が体でわかる｜シミュラボ"
DESC = ("自分が紙飛行機になって、夕方の谷を飛ぶ無料の3Dシミュレーター。画面をなぞって機首を上げ下げし、日なたからのぼる上昇気流にのって高く上がれます。"
        "上げすぎると失速、下げると速くなる動きは、うく力・空気のじゃま・重さの計算どおり。折り方3つ、夕焼けから星空まで。")
OG_T = "紙飛行機になって飛ぶ\n夕方の谷を、風にのって"
OG_D = "丘の上から投げられた紙飛行機が、あなた。画面をなぞって風にのり、村と湖の上を飛ぼう。"
LEAD = "丘の上から投げられた紙飛行機が、<b>あなた</b>です。エンジンはありません。たよりは、風だけ。"
NOTE = "うく力・空気のじゃま・重さを、1秒に240回ずつ計算して動かしています。谷の景色、風と上昇気流の強さ、折り方ごとの数字は、このページで決めた<b>設定（めやす）</b>です。3Dは本当の<b>2倍の早回し</b>で進み、左右のかたむきは見やすいように<b>約3倍</b>に強調しています。「速さ」「時間」「きょり」は、早回しする前の値です。「おまかせ」のときだけは、長く飛べるように、低い所と谷のはしで上向きの風を少し足しています。谷のはしに来ると、自動で内がわへ向きをもどします。"

G, RHO, MASS = 9.8, 1.2, .297 * .21 * .09     # flight.js と同じ
src = io.open(os.path.join(ROOT, "sims", SLUG, "flight.js"), encoding="utf-8").read()
FOLDS = {}
for k, n, b, S, cd0 in re.findall(r"(\w+): \{ n: '([^']+)', b: ([.\d]+), S: ([.\d]+), cd0: ([.\d]+)", src):
    b, S, cd0 = float(b), float(S), float(cd0); AR = b * b / S; ki = 1 / (math.pi * AR * .7); cl = math.sqrt(cd0 / ki)
    v = math.sqrt(2 * MASS * G / (RHO * S * cl)); LD = 1 / (2 * math.sqrt(cd0 * ki)); FOLDS[k] = dict(n=n, b=b, S=S, v=v, LD=LD, sink=v * math.sin(math.atan(1 / LD)), cl=cl)
assert len(FOLDS) == 3
HILL = 54      # 投げる場所と、谷の底の高さの差（m・設定）


def a(url, t=None): return f'<a href="{url}" target="_blank" rel="noopener">{t or url}</a>'


U = dict(
    g3="https://www.nasa.gov/aeronautics/aeronautics-stem/bga/three-forces-on-a-glider/",
    lift="https://www.nasa.gov/aeronautics/aeronautics-stem/bga/lift-equation/",
    inc="https://www.nasa.gov/aeronautics/aeronautics-stem/bga/effects-of-inclination-on-lift-interactive/",
    nsf="https://www.nsf.gov/news/scientists-experiment-paper-planes-study",
    si="https://howthingsfly.si.edu/ask-an-explainer/paper-airplanes-dont-have-classic-airfoil-shape-so-how-do-they-fly",
    f9="https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/glider_handbook/gfh_chapter_9.pdf",
    f10="https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/glider_handbook/gfh_chapter_10.pdf",
    gt="https://www.guinnessworldrecords.com/world-records/longest-time-flying-a-paper-aircraft",
    gd="https://www.guinnessworldrecords.com/world-records/farthest-flight-by-a-paper-aircraft",
    gn="https://www.guinnessworldrecords.com/news/2026/5/evolution-of-the-paper-plane-flight-and-how-far-its-actually-possible-to-throw-one",
    nao="https://eco.mtk.nao.ac.jp/koyomi/wiki/C7F6CCC0.html",
)
REFS = [
    a(U["g3"], "NASA「Three Forces on a Glider」") + "：エンジンのないグライダーと紙飛行機にはたらく3つの力",
    a(U["lift"], "NASA「Lift Equation」") + "：うく力（揚力）の式",
    a(U["inc"], "NASA「Effects of Inclination on Lift」") + "：つばさの角度とうく力、失速",
    a(U["nsf"], "アメリカ国立科学財団（NSF）") + "：紙飛行機が安定して飛ぶわけの研究",
    a(U["si"], "スミソニアン国立航空宇宙博物館「How Things Fly」") + "：平らなつばさでも飛べるわけ",
    a(U["f9"], "アメリカ連邦航空局（FAA）グライダー飛行の手引き 9章") + "・" + a(U["f10"], "10章") + "（英語・PDF）：上昇気流のしくみと、さがし方",
    a(U["gt"], "ギネス世界記録「紙飛行機の滞空時間」") + "・" + a(U["gd"], "「紙飛行機の飛行きょり」") + "・" + a(U["gn"], "記録のうつりかわり"),
    a(U["nao"], "国立天文台 暦Wiki「薄明」") + "：日がしずんでから、空が暗くなるまで",
]
fo = FOLDS["normal"]
FAQ = [
    ("紙飛行機は、エンジンがないのにどうして飛ぶの？", f"高さを速さにかえながら、つばさで空気を下へ押して、うく力をもらっているからです。まわりの空気に対しては、いつも少しずつ下りています。このページの「ふつう」の折り方は、1m下りるあいだに約{fo['LD']:.1f}m前へ進む設定です。"),
    ("紙飛行機が急に落ちるのはなぜ？", "機首を上げすぎて「失速（しっそく）」したからです。つばさを立てすぎると、空気がつばさの上からはがれて、うく力が急にへります。機首を下げて速さをもどすと、また飛べます。"),
    ("本物の紙飛行機も、上昇気流で上がれるの？", "まわりの空気が、紙飛行機の下りる速さより速く上がっていれば、地面から見て上がっていきます。グライダーが長く飛べるのと同じしくみです。外では、風で思わぬ所へ飛ぶので、道路や川の近くでは飛ばさないでください。"),
    ("紙飛行機の世界記録は、何秒・何メートル？", f"ギネス世界記録では、飛んでいた時間は31.2秒（2026年2月）、とんだきょりは98.43m（2025年12月）です（2026年12月に確認）。どちらも屋内で、人が手で投げた記録です。"),
    ("何もしなくても飛びますか？", "はい。開くと、紙飛行機が「おまかせ」で谷をめぐります。「飛ぶ」を押すと、もう一度丘から投げて、自分で動かせます。とちゅうで「おまかせ」にもどすこともできます。「おまかせ」は、低くなると上向きの風を少し足して飛びつづける設定なので、使った回は自分の記録に入りません。"),
    ("どの折り方がいちばんよく飛びますか？", "このページの設定では、長く飛べるのは「はば広」、速いのは「細長い」です。はば広は、つばさが大きくて軽くうけるので、ゆっくり下ります。本物では、紙の厚さや折り目の正確さ、投げ方でも変わります。"),
]
REL = [("kami-hikouki", "✈️", "紙飛行機を飛ばす（横から見る）"), ("tanpopo-watage", "🌬️", "たんぽぽの綿毛を飛ばす"), ("kumo-dekikata", "☁️", "雲のでき方"),
       ("kaze-gomu", "🍃", "風とゴムの力"), ("coaster-energy", "🎢", "ジェットコースターのエネルギー"), ("rocket-uchiage", "🚀", "次のロケット打ち上げまで")]

STYLE = """<style>
.kh-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fdf3e1;border:1.5px solid #ecc98a;border-radius:12px;padding:9px 13px;margin:12px 0 12px;font-size:13.5px;line-height:1.6}
.kh-req b{color:#8a5200;font-size:12.5px;white-space:nowrap}.kh-req q{word-break:auto-phrase;quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px}
.kh-lead b{color:#a24a12;background:linear-gradient(transparent 62%,#ffe3ad 62%)}
.kh-note{font-size:12.5px;line-height:1.75;color:var(--ink-2);margin:8px 0 14px}
#view3d{overflow:clip;background:linear-gradient(#5f7ea6 0,#e9c48f 46%,#f3dcae 58%,#8f9a57 60%,#55692f 100%);box-shadow:0 16px 38px rgba(70,52,20,.28)}
#view3d .load{color:#fff;text-shadow:0 1px 10px rgba(60,40,10,.7);align-content:center;gap:16px}#view3d .load::before{content:"";width:92px;height:62px;margin:auto;background:linear-gradient(100deg,#fff 0 49%,#e6dcc8 50% 54%,#fbf7ee 55%);clip-path:polygon(0 58%,100% 0,46% 100%,42% 68%);filter:drop-shadow(0 8px 12px rgba(60,40,10,.4));animation:khf 2.4s ease-in-out infinite}
@keyframes khf{50%{transform:translate(8px,-10px) rotate(-5deg)}}
.kh-ui{position:absolute;z-index:3;border:0;border-radius:999px;font:inherit;font-weight:800;color:#fff;background:rgba(26,30,40,.52);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);cursor:pointer;min-height:44px;padding:0 16px;font-size:14px;touch-action:manipulation}.kh-ui:hover{background:rgba(26,30,40,.72)}.kh-ui[aria-pressed=true]{background:rgba(255,250,238,.94);color:#5a3a08}.kh-ui[hidden]{display:none}
#bFly{left:50%;bottom:20px;transform:translateX(-50%);background:linear-gradient(#fffdf6,#ffe9bd);color:#6b3a00;font-size:20px;font-weight:900;min-height:60px;padding:0 38px 0 30px;box-shadow:0 10px 26px rgba(60,36,0,.38),inset 0 -3px 0 rgba(190,120,20,.28);display:flex;align-items:center;gap:10px}#bFly[hidden]{display:none}#bFly svg{width:30px;height:24px}#bFly:hover{filter:brightness(1.04)}#bFly:active{transform:translateX(-50%) scale(.97)}
#bSnd{right:12px;top:12px;width:46px;height:46px;min-height:0;padding:0;font-size:18px;display:grid;place-items:center}#bEye{right:66px;top:13px}#bAuto{left:12px;bottom:14px}#bStop{right:12px;bottom:14px}
#hud{position:absolute;left:12px;top:12px;z-index:3;color:#fff;pointer-events:none;text-shadow:0 1px 8px rgba(30,20,0,.75);font-weight:800;line-height:1.1;font-variant-numeric:tabular-nums}#hud b{display:block;font-size:30px;font-weight:900}#hud b::after{content:"";display:inline-block;margin-left:7px;border:8px solid transparent;border-bottom:12px solid #fff;border-top:0;opacity:0;transition:opacity .3s}#hud.up b::after{opacity:1}#hud span{font-size:15px}#hud.st span{color:#ffd0b8}#hud small{font-size:12px;margin-right:5px;opacity:.9}
#hint{position:absolute;left:50%;bottom:78px;transform:translateX(-50%);z-index:3;pointer-events:none;color:#fff;font-weight:800;font-size:14.5px;line-height:1.6;text-align:center;background:rgba(26,30,40,.58);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);border-radius:16px;padding:10px 18px;opacity:0;transition:opacity .5s;width:max-content;max-width:88%}#hint.on{opacity:1}#hint b{display:inline-block;white-space:nowrap;margin:0 .45em;font-weight:800}#hint .pc{display:none}@media (hover:hover) and (pointer:fine){#hint .pc{display:inline}}
.stick{position:absolute;z-index:2;width:104px;height:104px;margin:-52px 0 0 -52px;border-radius:50%;border:2px solid rgba(255,255,255,.5);background:rgba(255,255,255,.09);pointer-events:none;opacity:0;transition:opacity .25s}.stick.on{opacity:1}.stick i{position:absolute;left:50%;top:50%;width:38px;height:38px;margin:-19px;border-radius:50%;background:rgba(255,250,238,.88);box-shadow:0 3px 10px rgba(40,24,0,.35)}
#result{position:absolute;left:50%;bottom:16px;transform:translate(-50%,20px);z-index:4;width:min(430px,calc(100% - 24px));background:rgba(255,251,241,.95);border-radius:20px;padding:15px 18px 14px;box-shadow:0 14px 40px rgba(50,30,0,.35);opacity:0;pointer-events:none;transition:opacity .6s,transform .6s;color:#3b2a12}#result.on{opacity:1;pointer-events:auto;transform:translate(-50%,0)}#result h2{margin:0;font-size:19px;font-weight:900;line-height:1.35}#result p{margin:3px 0 9px;font-size:13px;line-height:1.65}#result dl{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:0 0 11px}#result dl div{background:#f6e9cd;border-radius:11px;padding:6px 4px;text-align:center}#result dt{font-size:11.5px;font-weight:700;opacity:.8}#result dd{margin:0;font-size:17px;font-weight:900;font-variant-numeric:tabular-nums}#result .bt{display:flex;gap:8px}#result button{flex:1;min-height:46px;border-radius:999px;font:inherit;font-weight:800;font-size:15px;border:0;cursor:pointer;background:#c9621f;color:#fff}#result #bEnd{flex:0 0 92px;background:#ecdcb9;color:#5a3a08}#rN{display:inline-block;background:#c9621f;color:#fff;font-size:11.5px;border-radius:99px;padding:1px 9px;margin-left:8px;vertical-align:3px}#rN[hidden]{display:none}
.og .kh-ui,.og #hud,.og #hint,.og #result,.og .stick{display:none!important}
.kh-num{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:#e6d9bd;border:1px solid #e6d9bd;border-radius:16px;overflow:hidden;margin:12px 0}.kh-num div{background:#fffdf7;padding:10px 12px 9px;min-width:0}.kh-num dt{font-size:12.5px;font-weight:700;color:var(--ink-2)}.kh-num dd{margin:0;font-weight:900;font-size:25px;line-height:1.25;font-variant-numeric:tabular-nums;white-space:nowrap}.kh-num dd small{font-size:13px;margin-left:2px}.kh-num p{margin:0;font-size:12px;color:var(--ink-2);line-height:1.5;min-height:18px}.kh-num .w{grid-column:1/-1;display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 12px;padding:8px 12px}.kh-num .w dd{font-size:18px;min-width:9.6em}.kh-num .w p{font-size:13px;font-weight:700;color:#a24a12}
.kh-set{display:grid;grid-template-columns:1fr 1fr;gap:14px 20px}.kh-set h2{font-size:15px;margin:0 0 7px}.kh-seg{display:grid;gap:7px}.kh-seg.f{grid-template-columns:repeat(3,1fr)}.kh-seg.s{grid-template-columns:repeat(5,1fr)}.kh-seg button{border:1.5px solid var(--line);background:#fff;border-radius:13px;font:inherit;font-weight:800;font-size:14.5px;min-height:52px;padding:6px 3px;cursor:pointer;color:var(--ink);line-height:1.3}.kh-seg button svg{display:block;margin:2px auto 3px;height:34px;width:auto}.kh-seg button[aria-pressed=true]{background:#fdf0d5;border-color:#c9621f;box-shadow:inset 0 -4px 0 #c9621f}
.kh-seg.s button{position:relative;overflow:hidden;color:#fff;border:0;text-shadow:0 1px 5px rgba(0,0,0,.55);min-height:62px}.kh-seg.s button[aria-pressed=true]{outline:3px solid #c9621f;outline-offset:2px;box-shadow:none}.kh-seg.s [data-sky=auto]{background:linear-gradient(90deg,#e8b45c,#c65a3a 45%,#1a2450)}.kh-seg.s [data-sky="0"]{background:linear-gradient(#6f93bb,#f0c981)}.kh-seg.s [data-sky="1"]{background:linear-gradient(#5a5a86,#e2703a 80%)}.kh-seg.s [data-sky="1.6"]{background:linear-gradient(#2c3a78,#b0688e 58%,#f0a056)}.kh-seg.s [data-sky="3"]{background:radial-gradient(circle at 24% 28%,#fff 0 1px,transparent 1.6px),radial-gradient(circle at 70% 20%,#fff 0 1px,transparent 1.6px),radial-gradient(circle at 52% 52%,#fff 0 .8px,transparent 1.4px),linear-gradient(#0a1230,#263a6b)}
.kh-spec{font-size:13px;line-height:1.7;margin:8px 0 0;color:var(--ink-2)}.kh-spec b{color:var(--ink);font-variant-numeric:tabular-nums}
@media (max-width:640px){.kh-req q{font-size:13.5px}.kh-num{grid-template-columns:1fr 1fr}.kh-num dd{font-size:22px}.kh-set{grid-template-columns:1fr}#bFly{font-size:18px;min-height:56px;bottom:16px}#hud b{font-size:26px}#hint{font-size:13.5px;bottom:74px}.kh-ui{font-size:13px;padding:0 13px}#result{padding:12px 14px}#result h2{font-size:17px}}
@media (prefers-reduced-motion:reduce){#view3d .load::before{animation:none}}
.kh-tb{overflow-x:auto}.kh-tb table{border-collapse:collapse;width:100%;font-size:14.5px}.kh-tb th,.kh-tb td{border:1px solid var(--line);padding:8px 10px;text-align:left;line-height:1.55}.kh-tb thead th{background:#fbf1dc}.kh-tb td{font-variant-numeric:tabular-nums}
</style>"""

IC = {  # 上から見た形
    "normal": '<svg viewBox="0 0 60 44" aria-hidden="true"><path d="M30 3 57 40H3Z" fill="#fff" stroke="#8a6a3a" stroke-width="2" stroke-linejoin="round"/><path d="M30 3v37M22 14h16M14 26h32" stroke="#c9ab78" stroke-width="1.6"/></svg>',
    "narrow": '<svg viewBox="0 0 60 44" aria-hidden="true"><path d="M30 1 44 42H16Z" fill="#fff" stroke="#8a6a3a" stroke-width="2" stroke-linejoin="round"/><path d="M30 1v41M25 17h10M21 29h18" stroke="#c9ab78" stroke-width="1.6"/></svg>',
    "wide": '<svg viewBox="0 0 60 44" aria-hidden="true"><path d="M20 10h20l18 9v17H2V19Z" fill="#fff" stroke="#8a6a3a" stroke-width="2" stroke-linejoin="round"/><path d="M30 10v26M4 23h52" stroke="#c9ab78" stroke-width="1.6"/></svg>',
}
FB = "".join(f'<button type="button" data-fold="{k}" aria-pressed="{"true" if k == "normal" else "false"}">{IC[k]}{f["n"]}</button>' for k, f in FOLDS.items())
BODY = f"""
  <div id="view3d" role="group" aria-label="紙飛行機になって夕方の谷を飛ぶ3Dの景色"><div class="load">空をぬっています…</div>
    <div id="hud" aria-hidden="true"><b id="hH">56m</b><span><small>速さ</small><span id="hV">0.0m/s</span></span></div>
    <button class="kh-ui" id="bEye" type="button" aria-pressed="false">紙飛行機の目</button><button class="kh-ui" id="bSnd" type="button" aria-label="音を出す">♪</button>
    <button class="kh-ui" id="bFly" type="button"><svg viewBox="0 0 34 26" aria-hidden="true"><path d="M1 13 33 1 21 25 15 16Z" fill="#fff" stroke="#8a4b00" stroke-width="1.8" stroke-linejoin="round"/><path d="M15 16 33 1" stroke="#8a4b00" stroke-width="1.4"/></svg>飛ぶ</button>
    <button class="kh-ui" id="bAuto" type="button" aria-pressed="false" hidden>おまかせ</button><button class="kh-ui" id="bStop" type="button" hidden>終わる</button>
    <div id="hint">画面をなぞって<span class="pc">（または矢印キーで）</span>、かたむけよう<br><b>上＝機首を上げる</b> <b>下＝速くなる</b> <b>左右＝まがる</b></div>
    <div id="result" role="status"><h2><span id="rP"></span><span id="rN" hidden>自分の記録</span></h2><p id="rS"></p><dl><div><dt>飛んだ時間</dt><dd id="rT"></dd></div><div><dt>きょり</dt><dd id="rD"></dd></div><div><dt>いちばん高い所</dt><dd id="rH"></dd></div></dl><div class="bt"><button type="button" id="bAgain">もう一度 飛ぶ</button><button type="button" id="bEnd">景色へ</button></div></div>
  </div>
  <dl class="kh-num">
    <div><dt>高さ</dt><dd><span id="nH">56</span><small>m</small></dd><p>地面から <span id="nA">1</span>m</p></div>
    <div><dt>速さ</dt><dd><span id="nV">0.0</span><small>m/s</small></dd><p>時速 <span id="nK">0</span>km</p></div>
    <div><dt>飛んだきょり</dt><dd><span id="nD">0</span><small>m</small></dd><p>自分の記録 <span id="bD">—</span></p></div>
    <div><dt>飛んでいる時間</dt><dd id="nT">0.0秒</dd><p>自分の記録 <span id="bT">—</span></p></div>
    <div class="w"><dt>今の風</dt><dd id="nW">—</dd><p id="nN"></p></div>
  </dl>
  <section class="panel">
    <div class="kh-set">
      <div><h2>折り方</h2><div class="kh-seg f">{FB}</div><p class="kh-spec">いちばん遠くへ行ける速さ <b><span id="fV">{fo['v']:.1f}</span>m/s</b>。1m下りるあいだに <b><span id="fL">{fo['LD']:.1f}</span>m</b> 進み、1秒に <b><span id="fS">{fo['sink']:.1f}</span>m</b> 下りる（設定）。</p></div>
      <div><h2>空の時間</h2><div class="kh-seg s"><button type="button" data-sky="auto" aria-pressed="true">自動で<br>進む</button><button type="button" data-sky="0" aria-pressed="false">夕方</button><button type="button" data-sky="1" aria-pressed="false">夕焼け</button><button type="button" data-sky="1.6" aria-pressed="false">夕やみ</button><button type="button" data-sky="3" aria-pressed="false">星空</button></div><p class="kh-spec">花びらや草の種がうずをまく所、鳥が輪をえがく所では、空気が上がっています。中で回ると、高く上がれます。</p></div>
    </div>
    <div style="text-align:center;margin-top:14px;"><span id="shareCount" class="share-count" style="display:none"></span></div><div class="share-row"><button class="btn btn-x" id="shareBtn" type="button">𝕏 でシェア</button></div>
  </section>
"""
rows = "".join(f"<tr><th>{f['n']}</th><td>{f['b'] * 100:.0f}cm</td><td>{f['v']:.1f}m/s（時速{f['v'] * 3.6:.0f}km）</td><td>約{f['LD']:.1f}m</td><td>約{f['sink']:.1f}m</td><td>約{HILL * f['LD']:.0f}m・約{HILL / f['sink']:.0f}秒</td></tr>" for f in FOLDS.values())
ARTICLE = f"""
    <h2>紙飛行機は、落ちながら前へ進んでいる</h2>
    <p>紙飛行機には、エンジンがありません。はたらく力は、<b>重さ</b>・<b>うく力（揚力）</b>・<b>空気のじゃま（抗力）</b>の3つだけです。NASAの説明でも、紙飛行機にはたらく力は、ライト兄弟のグライダーとまったく同じです。</p>
    <p>前へ進む力のもとは、高さです。少しずつ下りることで速さを保ち、その速さでうく力を作ります。だから、まわりの空気に対しては、いつも下りています。</p>
    <p>うく力は、速さが2倍になると4倍になります。このページの「ふつう」の折り方では、秒速{fo['v']:.1f}mで、うく力がちょうど紙の重さ（約{MASS * 1000:.1f}g）をささえます。遅すぎると足りず、速いと余って上へ行きます。</p>

    <h2>上げすぎると、うく力が消える「失速」</h2>
    <p>高く上がりたくて機首をぐっと上げると、はじめは上がります。ところが、つばさを立てすぎると、空気がつばさの上からはがれて、うく力が急にへります。これが<b>失速（しっそく）</b>です。</p>
    <p>失速したら、<b>機首を下げる</b>のが正解です。落ちて速さがもどると、空気がまたつばさにそって流れます。「上げたいときほど、まず下げる」。紙飛行機になってみると、体で分かります。</p>

    <h2>空気が上がっている所をさがそう</h2>
    <p>いつも下りている紙飛行機が、高く上がる方法が1つあります。<b>自分が下りるより速く上がっている空気</b>に入ることです。グライダーの手引きにのっている、さがし方の目じるしは次のとおりです。</p>
    <ul>
      <li><b>日なたのかわいた畑・町・岩場</b>：日で地面が温まり、上の空気も温まって上がります（上昇気流）。水辺やぬれた所は弱めです</li>
      <li><b>輪をえがく鳥</b>：羽ばたかずに回っている鳥は、上がる空気にのっています</li>
      <li><b>風がぶつかる山の斜面</b>：風は斜面にそって上へ曲がります</li>
    </ul>
    <p>この谷では、上がる空気が見えるように、花びらと草の種をうずにしてのせました。うずの中を回ると、「ふつう」の折り方が1秒に約{fo['sink']:.1f}m下りるのより速く空気が上がるので、高くなっていきます。</p>

    <h2>折り方で、飛び方はどう変わる？</h2>
    <p>同じA4の紙1枚でも、つばさのはばが変わると、速さも下り方も変わります。はばの広いつばさは、うく力を作るときのむだが少なく、ゆっくり下ります。細長い形は、空気のじゃまが小さく、速く飛びます。</p>
    <div class="kh-tb"><table><thead><tr><th>折り方</th><th>つばさのはば</th><th>遠くへ行ける速さ</th><th>1m下りるあいだに進む</th><th>1秒に下りる</th><th>風のない日に、高さ{HILL}mの丘から</th></tr></thead><tbody>{rows}</tbody></table></div>
    <p class="kh-note">A4の紙（297×210mm・1m²あたり90g）、空気1m³あたり1.2kgとして、このページの設定で計算した値（めやす）です。本物は、紙・折り目・投げ方で大きく変わります。</p>

    <h2>本物の紙飛行機は、どこまで飛んだ？</h2>
    <p>ギネス世界記録では、飛んでいた時間は<b>31.2秒</b>（2026年2月11日・中国）、飛んだきょりは<b>98.43m</b>（2025年12月28日・中国）です。きょりの記録は屋内で、1m²あたり100gより軽いA4の紙1枚というルールで行われています（2026年12月に確認）。</p>
    <p>風のない部屋の中では、上がる空気はたよれません。このページで何分も飛べるのは、丘の高さと、上昇気流があるからです。</p>

    <h2>夕焼けから星空まで</h2>
    <p>日がしずんでも、空はすぐには暗くなりません。太陽が地平線の下6度までの明るい時間、12度まで、18度まで、と少しずつ夜になります。この時間を<b>薄明（はくめい）</b>といいます。このページでは、太陽を少しずつ下げて、最後は地平線の下15度の、星が見える空にしています。日がしずんだあとの橙・桃色・紺の色は、見やすいように決めた色です（設定）。</p>

    <h2>おうちでためそう</h2>
    <p>紙飛行機のうしろのはしを、ほんの少し上へ曲げると、機首が上がりやすくなります。上がりすぎて落ちるなら曲げを小さく、すぐ下を向くなら大きくします。先のほうにクリップを1つつけて、重さの中心を前へ動かしても、飛び方が変わります。1つずつ変えて、くらべてみてください。</p>
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    og_t = OG_T.replace("\n", " ")
    ld_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": url, "description": DESC,
              "applicationCategory": "EducationalApplication", "operatingSystem": "Any", "inLanguage": "ja", "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}}
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "ホーム", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": NAME, "item": url}]}
    ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a_}} for q, a_ in FAQ]}
    for s, _, _ in REL:
        assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンクのページがありません: {s}"
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a_}</dd>" for q, a_ in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    body = BODY
    # 3Dは7つに分けてある。どれが変わっても、まとめて新しく読ませる
    h = hashlib.md5()
    for f in ("view3d", "world", "flight", "land", "town", "plane", "day", "air"):
        h.update(io.open(os.path.join(ROOT, "sims", SLUG, f + ".js"), "rb").read())
    ver = h.hexdigest()[:8]
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
    <!-- seo-head -->
    <link rel="icon" type="image/svg+xml" href="../../favicon.svg">
    <link rel="icon" type="image/png" sizes="32x32" href="../../favicon-32x32.png">
    <link rel="icon" type="image/png" sizes="16x16" href="../../favicon-16x16.png">
    <link rel="apple-touch-icon" href="../../apple-touch-icon.png">
    <meta property="og:site_name" content="シミュラボ">
    <meta property="og:url" content="{url}">
    <meta property="og:image" content="{BASE}/ogp/{SLUG}.png">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:image" content="{BASE}/ogp/{SLUG}.png">
<title>{esc(TITLE)}</title>
<meta name="description" content="{esc(DESC)}">
<meta property="og:title" content="{esc(og_t)}">
<meta property="og:description" content="{esc(OG_D)}">
<meta property="og:type" content="website">
<link rel="stylesheet" href="../../assets/style.css?v=4">
<link rel="stylesheet" href="../../assets/cine/cine.css?v=1">
<link rel="modulepreload" href="../../assets/three/three.module.js">
    <!-- seo-internal -->
    <link rel="canonical" href="{url}">
    <meta property="og:locale" content="ja_JP">
    <meta name="robots" content="index,follow">
    <script type="application/ld+json">{json.dumps(ld_app, ensure_ascii=False)}</script>
    <script type="application/ld+json">{json.dumps(ld_bc, ensure_ascii=False)}</script>
    <script type="application/ld+json">{json.dumps(ld_faq, ensure_ascii=False)}</script>
    <!-- ga4 -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-R72MT9H7PT"></script>
    <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","G-R72MT9H7PT");</script>
    <!-- adsense -->
    <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-4521532459480990"
         crossorigin="anonymous"></script>
{STYLE}
</head>
<body>

<header class="site-header">
  <div class="inner">
    <a class="brand" href="../../">
      <span class="mark">
        <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M9 3h6M10 3v5.2L5.4 16.4A2.4 2.4 0 0 0 7.5 20h9a2.4 2.4 0 0 0 2.1-3.6L14 8.2V3" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M7.7 14.5h8.6" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/>
          <circle cx="10.3" cy="16.7" r="1" fill="#fff"/>
          <circle cx="13.4" cy="17.4" r=".7" fill="#fff"/>
        </svg>
      </span>
      <span class="name">シミュ<b>ラボ</b></span>
    </a>
    <span class="spacer"></span>
    <a class="back" href="../../">← 一覧へ</a>
  </div>
</header>

<main class="wrap">

  <nav class="breadcrumb" aria-label="breadcrumb"><a href="../../">ホーム</a><span>›</span>{esc(CAT)}<span>›</span><span class="cur">{esc(NAME)}</span></nav>

  <div class="sim-head">
    <div class="cat">{esc(CAT)}</div>
    <h1>{esc(NAME)}</h1>
    <p class="kh-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead kh-lead">{LEAD}</p>
  </div>
{body}
  <p class="kh-note">{NOTE}</p>
  <article class="article">
{ARTICLE}
    <h2>よくある質問</h2>
    <dl class="faq">{faq}</dl>
    <h2>参考にした資料</h2>
    <ul class="seo-refs">{refs}</ul>
  </article>

  <nav class="related" aria-label="related">
    <h2>関連するシミュレーター</h2>
    <div class="related-grid">{rel}</div>
  </nav>

  <section class="req-banner">
    <h2>💡 こんなシミュレーターも見てみたい？</h2>
    <p>あなたの「これシミュレーションしてみたい」を送ってください。面白い案から実際に作って、できたらお知らせします。</p>
    <a class="btn btn-primary" style="width:auto;display:inline-flex;padding:14px 30px;" href="../../request/">リクエストする →</a>
  </section>

</main>

<footer class="site-footer">
  <div class="inner">
    <p><a href="../../">← シミュラボ トップへ戻る</a></p>
    <p style="margin-top:8px;font-size:.85em"><!-- footer-links --><a href="../../about/">運営者情報</a>　<a href="../../privacy/">プライバシーポリシー</a>　<a href="../../terms/">利用規約</a>　<a href="../../contact/">お問い合わせ</a></p>
    <p style="margin-top:10px;opacity:.7">© 2026 シミュラボ</p>
  </div>
</footer>

<script>
document.getElementById('shareBtn').addEventListener('click', () => {{
  let r = 0; try {{ r = Math.max(0, ...Object.values(JSON.parse(localStorage.getItem('kami-tobu')) || {{}}).map(b => b.t || 0)); }} catch (e) {{}}
  const t = (r > 5 ? '紙飛行機になって、夕方の谷を' + r.toFixed(0) + '秒飛びました。' : '紙飛行機になって、夕方の谷を飛べるシミュレーター。') + '\\n#シミュラボ\\n';
  window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(t) + '&url=' + encodeURIComponent('{url}'), '_blank', 'noopener');
}});
</script>
<script type="module" src="view3d.js?v={ver}"></script>
<script src="../../assets/share-counter.js?v=4"></script>
<script>ShareCounter.initSim({{ simId:'{SLUG}', badgeEl:document.getElementById('shareCount'), shareBtnIds:['shareBtn'] }});</script>
<script src="../../assets/lang-toggle.js?v=4"></script>
</body>
</html>
"""


if __name__ == "__main__":
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out)
