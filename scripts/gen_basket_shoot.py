# -*- coding: utf-8 -*-
"""バスケ シュート シミュレーター（2026-12-22・リクエスト「バスケゲーム」「バスケっと」）
   sims/basket-shoot/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_basket_shoot.py
   指ではじいてシュートする 3D（assets/three）のバスケゲーム。
   物理：重力・空気の抵抗・バックスピン（回転で曲がる力とまさつ）・リング（太さのある輪）・バックボード・ゆか・ネットを 1/1000 秒きざみで計算。
   「スウィッシュ」「ボード」「くるくる回って入る／こぼれる」は、演出ではなく計算の結果（kind() が当たりの記録から名前をつけるだけ）。
   ①60秒チャレンジ ②1対1（手の高さをこえる） ③実験（角度×速さで1000本 → 入った割合の地図・ばらつきごとの最適な角度）
   寸法は FIBA 2026 と JBA ミニバス 2026 の規則（RULE / REFS）。はね返り・まさつ・空気の係数・ゲームのきまりは設定（めやす）。
   解説の表 TBL は、このページの計算（window.__t.table('std')）の写し。物理の定数を変えたら、表も取りなおすこと。
   sims/soccer-free-kick（曲がるボール）・sims/houbutsu-undou（放物運動）とは別のページ。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "basket-shoot"
NAME = "バスケ シュート シミュレーター"
CAT = "あそぶ・実験"
REQS = ["バスケゲーム", "バスケっと"]   # 読者のリクエスト（原文のまま）
TITLE = "バスケ シュート シミュレーター｜指ではじく3Dバスケゲーム＆いちばん入りやすい角度を1000本で実験｜シミュラボ"
DESC = ("指で上へはじくだけの無料バスケゲーム。リングやボードでのはね返り、ゆれるネットを3Dの物理で計算し、スウィッシュも「くるくる回ってこぼれる」も自然に起きます。"
        "60秒チャレンジ、手の上をこえる1対1、角度と速さを変えて1000本なげる実験つき。リングの高さ・ボールの大きさは公式ルールで確認しました。")
OG_T = "バスケ シュート\nシミュレーター"
OG_D = "指ではじいて、スウィッシュ！ 60秒で何点とれる？ 1000本いっきになげて、いちばん入りやすい角度もさがせます。"
H1 = "バスケ シュート<br>シミュレーター"
LEAD = "画面のボールを、指で上へはじくとシュート。はじく長さで強さ、向きで左右が決まります。60秒で何点とれるか、チャレンジしてみましょう。"

# ---------- 定数 ----------
K = dict(
    # 資料で確かめた寸法（FIBA 2026・JBA 2026。はばのあるものは、その中の値）
    RING_ID=0.4545, RING_T=0.018, RING_GAP=0.151, BOARD_W=1.8, BOARD_H=1.05, BOARD_DROP=0.15, NET=0.42,
    RULE=dict(mini=dict(hoop=2.60, circ=692.5, mass=480, rel=1.55, ft=3.622, end=1.228),
              std=dict(hoop=3.05, circ=760, mass=600, rel=2.10, ft=4.225, end=1.575)),
    # 物理
    G=9.80665, RHO=1.2, CD=0.5, CLK=0.6, CLMAX=0.25, MU=0.5, E_RIM=0.58, E_BOARD=0.72, E_FLOOR=0.767, SPIN=3, AIM=0.03, NETK=110, SWIRL=4.4, SDA=1.5, LABYAW=0.6,
    # ゲーム（設定）
    TIME=60, CLOCK=8, HOT=3, DN=10, V0=4, V1=10,
    LV=[dict(rule="mini", yw=.12, zn=1, gd=.8, sp=[[2.4, 0], [3.0, 25], [3.62, 0], [3.2, 50], [2.6, 65]], goal=[12, 30, 50], dg=[2, 5, 8],
             dd=[2.6, 3.7], h0=1.45, h1=2.05, dh=.03, hm=2.4, T=2.8, gap=1.0, tx="ミニバスのゴール（2.60m）。飛ぶ道すじの線が、長く出ます。", td="ミニバスのゴール（2.60m）。飛ぶ道すじの線が長く出て、相手の手はひくめです。", **{"as": .32}),
        dict(rule="std", yw=.18, zn=1, gd=.4, sp=[[3.2, 0], [4.22, 0], [4.0, 45], [5.0, 25], [4.6, 70], [6.95, 0]], goal=[14, 30, 50], dg=[3, 6, 9],
             dd=[3.4, 5.4], h0=2.25, h1=2.9, dh=.04, hm=3.3, T=2.5, gap=1.1, tx="一般のゴール（3.05m）。線は短くなり、3点の場所もまざります。", td="一般のゴール（3.05m）。線は短くなり、相手の手が高くなります。", **{"as": .5}),
        dict(rule="std", yw=.26, zn=0, gd=0, sp=[[4.22, 0], [5.4, 40], [6.95, 0], [6.95, 35], [6.95, 60], [5.0, 75]], goal=[12, 28, 46], dg=[3, 5, 8],
             dd=[4.2, 7.0], h0=2.5, h1=3.1, dh=.045, hm=3.45, T=2.1, gap=1.1, tx="線も緑のめやすもなし。前の1本の印だけがたより。3点の場所が多めです。", td="線も緑のめやすもなし。前の1本の印だけがたより。相手の手がいちばん高く、動きも速く、きょりも長めです。", **{"as": .72})],
)

DIA = {k: v["circ"] / math.pi / 10 for k, v in K["RULE"].items()}          # ボールの直径 cm
RING = K["RING_ID"] * 100                                                       # リングの内がわ cm
MIN_A = {k: math.degrees(math.asin(d / RING)) for k, d in DIA.items()}          # さわらずに通れる、いちばん小さい入射角
E_FL = math.sqrt(1.060 / 1.800)                                                 # 規則のはずみ方（1.8m→1.035〜1.085m）から
def see(a): return RING * math.sin(math.radians(a))

# 角度, 速さm/s, 入る角度, いちばん高い所m, 時間秒, 入る速さのはば%, スウィッシュのはば%（フリースロー 4.225m・ボールの中心 2.10m からなげる）
TBL = [(44, 7.58, 30.7, 3.48, 0.84, 7.0, 0.0), (48, 7.49, 36.9, 3.64, 0.92, 7.5, 0.6), (52, 7.50, 43.3, 3.83, 1.00, 7.9, 1.1), (56, 7.61, 49.4, 4.06, 1.09, 8.0, 1.5),
       (60, 7.83, 55.5, 4.35, 1.20, 8.4, 1.8), (64, 8.20, 61.2, 4.73, 1.32, 8.4, 2.1), (68, 8.77, 66.7, 5.25, 1.48, 7.9, 2.3)]


def tbl_shot():
    b = "".join(f"<tr><td>{a}°</td><td>{v:.2f} m/秒</td><td>{e:.0f}°</td><td>{see(e):.1f} cm</td><td>{t:.2f} m</td><td>{w:.1f}%</td><td>{s:.1f}%</td></tr>" for a, v, e, t, _, w, s in TBL)
    return ('<div class="tbl-scroll"><table><thead><tr><th>なげ上げる角度</th><th>ねらいに届く速さ</th><th>リングに入る角度</th><th>リングの見えるはば</th><th>いちばん高い所</th><th>入る速さのはば</th><th>スウィッシュのはば</th></tr></thead><tbody>'
            + b + "</tbody></table></div>")


def eye_svg():
    out = ""
    for i, a_ in enumerate((90, 60, 45, 30)):
        cx, k, d = 56 + i * 112, 1.7, DIA["std"]
        R, ry, r = RING / 2 * k, RING / 2 * k * math.sin(math.radians(a_)), d / 2 * k
        ok = see(a_) > d
        out += (f'<path d="M{cx - R:.1f} 74 A{R:.1f} {ry:.1f} 0 0 1 {cx + R:.1f} 74" fill="none" stroke="#a83508" stroke-width="4"/>'
                f'<circle cx="{cx}" cy="74" r="{r:.1f}" fill="#df7327" stroke="#5a2408" stroke-width="1.5"/><path d="M{cx - r:.1f} 74 H{cx + r:.1f} M{cx} {74 - r:.1f} V{74 + r:.1f}" stroke="#5a2408" stroke-width="1.2"/>'
                f'<path d="M{cx - R:.1f} 74 A{R:.1f} {ry:.1f} 0 0 0 {cx + R:.1f} 74" fill="none" stroke="{"#ff6a2a" if ok else "#d6202a"}" stroke-width="4"/>'
                f'<text x="{cx}" y="136" font-size="15" font-weight="800" text-anchor="middle" fill="#3a2415">{a_}°</text>'
                f'<text x="{cx}" y="154" font-size="12.5" font-weight="700" text-anchor="middle" fill="#3a2415">{see(a_):.1f} cm</text>'
                f'<text x="{cx}" y="171" font-size="11.5" font-weight="700" text-anchor="middle" fill="{"#0b6b48" if ok else "#b3141f"}">{"通れる" if ok else "かならず当たる"}</text>')
    return ('<figure style="margin:14px 0"><svg viewBox="0 0 448 182" role="img" aria-label="ボールから見たリングの形。90度では丸く、45度ではだ円になり、30度ではボールよりせまくなる" '
            'style="width:100%;max-width:620px;height:auto;display:block;margin:0 auto;background:#fbf1e2;border-radius:12px">' + out +
            f'</svg><figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">図1：ボールから見たリング（計算どおりの形）。角度が小さいほど、たてにつぶれて見えます。ボールの直径は {DIA["std"]:.1f} cm。</figcaption></figure>')


def rule_table():
    m, s = K["RULE"]["mini"], K["RULE"]["std"]
    rows = [("リングの高さ（上のはし）", "3.05 m", "2.60 m"), ("リングの内がわの直径", "45.0〜45.9 cm", "45.0〜45.9 cm"), ("ボール", "7号：周り 75〜77 cm・580〜620 g", "5号：周り 68.5〜70 cm・465〜495 g"),
            ("（6号）", "周り 71.5〜73 cm・510〜550 g", "—"), ("フリースローライン", "エンドラインから 5.80 m", "ボードの表面から 4.00 m"), ("3点の線", "リングの真下から 6.75 m", "なし（適用しない）"), ("ボードとリングのすきま", "15.1 cm", "15.1 cm"), ("バックボード", "180 × 105 cm", "一般用を下げて使ってもよい")]
    return ('<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>一般（FIBA）</th><th>ミニバス（日本）</th></tr></thead><tbody>' + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table></div>")


def const_table():
    m, s = K["RULE"]["mini"], K["RULE"]["std"]
    rows = [("リングの内がわ・太さ", f"{RING:.2f} cm・{K['RING_T'] * 1000:.0f} mm", "FIBA の はんい（450〜459 mm・16〜20 mm）の中の値"), ("ボール（一般）", f"周り {s['circ'] / 10:.0f} cm・{s['mass']} g", "FIBA の7号の はんいの中の値"),
            ("ボール（ミニ）", f"周り {m['circ'] / 10:.2f} cm・{m['mass']} g", "FIBA の5号の はんいの中の値"), ("ゆかの はね返り", f"{K['E_FLOOR']}", f"規則のはずみ方（1.8 m から落とすと 1.035〜1.085 m）から計算"),
            ("ボードの はね返り", f"{K['E_BOARD']}", "設定（規則は「1.8 m から落として高さ50%以上」）"), ("リングの はね返り", f"{K['E_RIM']}", "設定（規則は「リングがエネルギーの35〜50%を吸収」）"), ("まさつ係数", f"{K['MU']}", "設定（めやす）"),
            ("空気の抵抗の係数", f"{K['CD']}", "NASA の資料の「なめらかな球」のめやす"), ("回転で曲がる力", f"係数＝{K['CLK']} ×（回転の速さ ÷ 飛ぶ速さ）", "設定（めやす）"), ("バックスピン", f"1秒に {K['SPIN']} 回", "NC州立大の研究のおすすめの値"),
            ("ボールをはなす高さ", f"一般 {s['rel']:.2f} m・ミニ {m['rel']:.2f} m", "設定（めやす）"), ("ゲーム", f"{K['TIME']}秒・2点（3点の線の外は3点）・スウィッシュ +1・{K['HOT']}れんぞくの つぎから2ばい。1対1は{K['DN']}本・1本{K['CLOCK']}秒いない", "設定（めやす）"),
            ("手助け", "はじいた強さを、ちょうどの強さへ少し近づける（むずかしいほど弱い）", "設定（めやす）")]
    return '<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>' + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table></div>"


R52, R44, R60 = TBL[2], TBL[0], TBL[4]
FAQ = [
    ("バスケのシュートは、何度で投げるのがいいですか？",
     f"このページの計算では、フリースローのきょりで、強さのばらつきが2%くらいの人なら、およそ52〜58°がいちばん入りやすくなりました。NC州立大学の研究では、フリースローは52°がすすめられています。"
     "ただし、よい角度は、きょり・はなす高さ・ばらつきで変わります。実験モードで、変えてくらべられます。"),
    ("アーチが高いと、なぜ入りやすいのですか？",
     f"上から落ちてくるほど、リングが丸く、広く見えるからです。まっすぐ上からなら {RING:.1f} cm、45°なら {see(45):.1f} cm、30°なら {see(30):.1f} cm。7号のボールの直径は {DIA['std']:.1f} cm なので、およそ{MIN_A['std']:.0f}°より浅いと、かならずリングに当たります。"),
    ("では、アーチは高ければ高いほどいいのですか？",
     f"いいえ。高く投げるには、速さがいります。角度が少しずれたときに、落ちる場所が大きく変わるので、高すぎても入りにくくなります。リングが広く見えることと、ねらいがずれにくいことの、つり合いで決まります。"),
    ("バックスピンは、なぜかけるのですか？",
     "リングやボードに当たったとき、うしろ向きの回転がブレーキになって、はね方がやわらかくなるからです。このページの計算でも、回転なしより、1秒に3回のほうが、入る割合がふえました。"),
    ("リングの高さは何メートルですか？ ミニバスは？",
     "一般のバスケは 3.05 m（305 cm）、日本のミニバスは 2.60 m（260 cm）です。どちらも、リングの上のはしまでの高さです。リングの内がわの直径は、どちらも45 cm以上45.9 cm以下です。"),
    ("くるくる回って入るのは、わざと作った動きですか？",
     "いいえ。ボールの速さと回転が、リングとのまさつでどう変わるかを、1000分の1秒ごとに計算した結果です。同じはじき方をすれば、同じ動きになります。"),
    ("このゲームがうまくなれば、本物のシュートもうまくなりますか？",
     "体の使い方は練習できないので、そうとは言えません。ただ、「アーチの高さ」や「ばらつきを小さくする」という考え方は、本物のシュートでも同じです。"),
]
REL = [("soccer-free-kick", "⚽", "曲がるフリーキック シミュレーター"), ("houbutsu-undou", "🎯", "放物運動のシミュレーター"), ("court-ookisa-3d", "🏟️", "コートの大きさ 3D"),
       ("yakyu-homerun", "⚾", "ホームランのしくみ 打撃シミュレーター"), ("galton", "🔔", "ガルトンボード（ばらつきの形）"), ("vertical-jump", "🦘", "垂直跳び 評価シミュレーター")]

ARTICLE = f"""
<h2>答え：入りやすいのは「高すぎず、低すぎず」のアーチ</h2>
<p>フリースローのきょりで、いろいろな角度と速さのシュートを計算しました。強さのばらつきが2%くらいの人なら、<b>およそ52〜58°</b>で投げ上げると、いちばん入りやすくなります。理由は2つです。</p>
<ul>
<li><b>低すぎると</b>、リングがつぶれて見えて、ボールの通り道がせまくなります。</li>
<li><b>高すぎると</b>、速さがいるうえに、角度の小さなずれで、落ちる場所が大きく変わります。</li>
</ul>
<p>アメリカのノースカロライナ州立大学の研究では、コンピューターでたくさんのフリースローを計算し、<b>52°・1秒に約3回のバックスピン・リングのおくねらい</b>をすすめています。いっぽう、2017年の別の研究は、よい角度は人のばらつき方によってちがう、としています。</p>

<h2>あそび方</h2>
<ol>
<li>ボールを指で<b>上へはじいて、はなす</b>と、シュートします。はじく<b>長さ</b>が強さ、<b>向き</b>が左右です。</li>
<li>右のゲージの<b>緑のところ</b>が、ちょうどよい強さのめやすです（「むずかしい」では出ません）。白い線は、前の1本の強さです。</li>
<li><b>アーチ</b>のボタンで、投げ上げる角度を変えられます。</li>
<li>外れたら、「○cm おくへ＝少し弱く」などのヒントを見て、つぎの1本をなおします。</li>
</ol>
<p>パソコンでは、マウスで上へはじくか、画面をクリックしてからスペースキーを長くおして、はなします（上下キーでアーチ）。</p>

<h2>ボールから見ると、リングは丸くない</h2>
{eye_svg()}
<p>ななめから見たリングは、だ円に見えます。たての見えるはばは、<b>内がわの直径 × sin（入る角度）</b>です。</p>
<ul>
<li>7号のボール（直径 {DIA['std']:.1f} cm）が、さわらずに通れるのは、入る角度が<b>およそ {MIN_A['std']:.0f}° より大きい</b>とき。</li>
<li>5号のボール（直径 {DIA['mini']:.1f} cm）なら、<b>およそ {MIN_A['mini']:.0f}°</b>。ボールが小さいぶん、すきまが広くなります。</li>
</ul>
<p>「投げ上げる角度」と「入る角度」は、ちがいます。リングは手より高い所にあるので、入る角度のほうが小さくなります。52°で投げると、入る角度は約{R52[2]:.0f}°です。</p>

<h2>角度ごとの計算（フリースロー）</h2>
{tbl_shot()}
<p>リングの中心から {K['RULE']['std']['ft']} m（一般のフリースローライン）、ボールをはなす高さ {K['RULE']['std']['rel']:.2f} m（設定）、7号のボールでの計算です。「入る速さのはば」は、左右のずれがないときに、入った速さのはんいの合計です（ボードやリングに当たって入る場合もふくみます）。</p>
<p>52°のとき、必要な速さは約{R52[1]:.1f} m/秒＝時速{R52[1] * 3.6:.0f} km。リングにさわらない「スウィッシュ」になるのは、速さのずれが<b>合わせて{R52[6]:.1f}%のはばにおさまったとき</b>だけです。{R60[0]}°まで上げると{R60[6]:.1f}%に広がりますが、速さは{R60[1]:.1f} m/秒いります。</p>

<h2>1000本の地図に、明るい帯が2本出るわけ</h2>
<p>実験の地図には、「笑った口」のような形の明るい帯が、上下に2本出ます。<b>下の帯</b>はリングへ直接入るシュート、<b>上の帯</b>は、ボードに当たって、はね返ってから入るシュートです。</p>
<p>フリースローのきょりで52°のとき、ちょうどの速さより<b>4.5〜9%ほど強い</b>と、ボードを使って入りました。そのあいだの2〜4%だけ強いところは、リングのおくに当たって、外れやすくなります。</p>

<h2>ばらつきを小さくすると、結果が変わる</h2>
<p>毎回まったく同じ強さで投げられる人は、いません。実験モードの「強さのばらつき」を動かすと、角度ごとの入る割合が変わります。ばらつきが半分になると、どの角度でも入りやすくなります。</p>
<ul>
<li><b>点が、ねらいから同じ向きにずれている</b>：くせがあります。長さか向きをなおすと、すぐよくなります。</li>
<li><b>点が、ばらばらに散っている</b>：同じはじき方を、くり返す練習がききます。</li>
</ul>
<p>「着地点マップ」の＋の印が平均の場所です。まず＋をまん中へ、つぎに点のちらばりを小さく。この順番だと、うまくなる方向が分かりやすくなります。</p>

<h2>スウィッシュも「くるくる」も、計算から生まれる</h2>
<p>このページのボールは、次の力とはね返りを、リングの近くでは1000分の1秒ごとに計算しています。</p>
<ul>
<li><b>重力</b>と<b>空気の抵抗</b>：抵抗があるので、52°のフリースローは、空気がない場合の7.2 m/秒より少し速い7.5 m/秒がいります。</li>
<li><b>バックスピン</b>：回転でボールが少しうき、リングに当たると、うしろ向きのブレーキになります。</li>
<li><b>リング</b>：太さのある輪として、当たった向きにはね返します。輪のふちにそって転がると、くるくる回ります。</li>
<li><b>ネット</b>：つぎ目を重さのある点としてつないでいて、ボールにおされてふくらみ、はね上がります。</li>
</ul>
<p>52°・ばらつき2%で2万本ためすと、スウィッシュが約19%、ボードを使って入るのが約11%、4分の3周ほど以上回って入るのが約4%、回ってこぼれるのが約2%でした。</p>

<h2>コートとボールの大きさ（公式のルール）</h2>
{rule_table()}
<p>ミニバスは、小学生が使うルールです。リングが45 cm低く、ボールも小さく軽くなります。「やさしい」は、このミニバスの大きさで遊べます。</p>

<h2>使った数字</h2>
{const_table()}

<h2>かんたんにしていること</h2>
<ul>
<li>リング・ボード・柱は、動かないものとしています。本物のリングは、当たると少ししなります。</li>
<li>ボールは、当たってもへこまないものとし、はね返り係数でまとめています。空気の係数は、速さが変わっても同じ値です。</li>
<li>ボールとボール、ボールと柱の当たりは、計算していません。</li>
<li>投げる人の体の動きは、計算していません。「はじく長さ」を、ボールの速さにおきかえています。</li>
<li>1対1の相手は、決まったリズムで手を上げ下げします。ファウルなどのルールはありません。</li>
</ul>

<h2>まとめ</h2>
<p>シュートの入りやすさは、リングの見えるはばと、ねらいのずれにくさの、つり合いで決まります。フリースローなら52〜58°くらい。そのうえで、ばらつきを小さくするほど、入る本数がふえていきます。60秒チャレンジで、自分の「いちばん入るアーチ」をさがしてみてください。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "国際バスケットボール連盟（FIBA）「Official Basketball Rules 2026 - Basketball Equipment」（2026年10月1日から有効） " + a("https://assets.fiba.basketball/image/upload/documents-corporate-fiba-official-rules-2026-equipment-v1-0.pdf") +
    " （1.1 バックボード 1,800 × 1,050 mm・四角のしるし 590 × 450 mm、1.2 リング 内径450〜459 mm・太さ16〜20 mm・高さ3,050 mm・ボードから151 mm・エネルギーの吸収35〜50%、1.3 ネット 400〜450 mm・12か所、2 ボール 表1とはずみ方）",
    "FIBA「Official Basketball Rules 2026」 " + a("https://assets.fiba.basketball/image/upload/documents-corporate-fiba-official-rules-2026-v1-0.pdf") + " （2.5.3 フリースローライン 5.80 m、2.5.4 3点の線 6.75 m・リングの中心の真下はエンドラインから1.575 m）",
    "日本バスケットボール協会（JBA）「2026 ミニバスケットボール競技規則」（2026年4月1日施行） " + a("https://www.japanbasketball.jp/wp-content/uploads/2026rule_MiniBasketball_v1.pdf") +
    " （2-5-3 フリースローライン ボードの表面の真下から4.00 m、2-5-4 スリーポイントは適用しない、第3条 リングの高さ2.60 m・内径450〜459 mm・5号または軽量5号のボール）",
    "ノースカロライナ州立大学「Nothing But Net: The Physics of Free-Throw Shooting」（2009年11月3日） " + a("https://news.ncsu.edu/2009/11/161mkfreethrow/") + " （52°・約3ヘルツのバックスピン・リングのおくから約5 cm のところをねらう）",
    "Irina Barzykina「The physics of an optimal basketball free throw」（2017年・arXiv:1702.07234） " + a("https://arxiv.org/abs/1702.07234") + " （角度と速さの図で、入るはんいが「笑った口」の形になる。よい条件は、その人のばらつきで変わる）",
    "NASA グレン研究センター「Drag on a Baseball」 " + a("https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/drag-on-a-baseball/") + " （なめらかな球の抵抗の係数は、およそ0.5）。バスケットボールをはかった値ではないので、めやすです。",
    "リングとボードのはね返り・まさつ・回転で曲がる力の係数、ボールをはなす高さ、手助けの強さ、点数、相手の手の動きは、このページで決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.bs-h{margin:24px 0 8px;padding:0;border:0;font-size:17px;color:var(--ink);display:block}
.bs-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fff3e4;border:1.5px solid #f3b878;border-radius:12px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.bs-req b{color:#a83b00;font-size:12.5px;white-space:nowrap}
.bs-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
#bsWrap{position:relative;border-radius:16px;overflow:hidden;background:#4a3423;box-shadow:0 10px 26px -14px rgba(70,35,8,.7);-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;outline-offset:3px}
#bsMain{display:block;width:100%;aspect-ratio:3/4;max-height:80vh}
#bsLoad{position:absolute;inset:0;display:grid;place-items:center;color:#ffe9cf;font-weight:800;font-size:14px;padding:20px;text-align:center}
#bsPad{position:absolute;left:0;right:0;bottom:0;top:58px;touch-action:none;cursor:grab}
#bsPad:active{cursor:grabbing}
.bs-hud{position:absolute;left:8px;right:8px;top:8px;display:flex;gap:6px;align-items:flex-start;pointer-events:none}
.bs-hud>div{background:rgba(33,18,8,.76);color:#fff;border-radius:11px;padding:5px 11px 6px;line-height:1.15;min-width:62px;text-align:center}
.bs-hud b{display:block;font-size:24px;font-weight:900;font-variant-numeric:tabular-nums}
.bs-hud small{font-size:11px;font-weight:700;color:#ffd9ae}
.bs-hud button{pointer-events:auto;margin-left:auto;border:0;border-radius:11px;background:rgba(33,18,8,.76);font-size:19px;width:46px;height:46px;cursor:pointer}
.low .bs-hud>div:first-child{background:#c4161c}
#hS{position:absolute;left:8px;bottom:8px;background:rgba(33,18,8,.6);color:#fff;font-size:11.5px;font-weight:700;border-radius:8px;padding:3px 8px;pointer-events:none}
#hS2{position:absolute;left:8px;top:68px;background:#1b1008;color:#ffcf4a;font-size:17px;font-weight:900;border-radius:8px;padding:3px 9px;pointer-events:none;font-variant-numeric:tabular-nums}
#hS2.bad{background:#c4161c;color:#fff}
#hC{align-self:center;background:#fff!important;color:#8a3a00!important;font-size:12.5px;font-weight:900;min-width:0!important;padding:7px 10px!important}
#hC.hot{background:linear-gradient(90deg,#ff4b12,#ff9d1e)!important;color:#fff!important;text-shadow:0 1px 2px rgba(120,30,0,.6)}
.bs-pop{position:absolute;left:6px;right:6px;top:68px;text-align:center;pointer-events:none;opacity:0}
.bs-pop b{display:block;font-size:clamp(20px,6.3vw,38px);font-weight:900;color:#fff;-webkit-text-stroke:6px #40200a;paint-order:stroke fill;line-height:1.25}
.bs-pop span{display:inline-block;font-size:13px;font-weight:800;color:#fff;background:rgba(33,18,8,.82);border-radius:999px;padding:4px 13px;margin-top:4px}
.bs-pop span:empty{display:none}
.bs-pop.ok b{color:#ffe14d}.bs-pop.sw b{color:#8dffcf}.bs-pop.hot b{color:#ffb12b;-webkit-text-stroke-color:#8c1500}.bs-pop.no b{color:#e6eef4;font-size:clamp(19px,5.6vw,29px);-webkit-text-stroke-color:#2b3a45}
.bs-pop.go{animation:bsPop 1.5s cubic-bezier(.2,1.2,.4,1) both}
@keyframes bsPop{0%{opacity:0;transform:scale(.5)}14%{opacity:1;transform:scale(1.08)}24%{transform:scale(1)}78%{opacity:1;transform:none}100%{opacity:0;transform:translateY(-14px)}}
#bsGa{position:absolute;right:10px;bottom:14px;width:22px;height:46%;border-radius:12px;background:rgba(33,18,8,.72);border:2px solid rgba(255,255,255,.85);overflow:hidden;pointer-events:none}
#gaZ{position:absolute;left:0;right:0;background:#2fd18c}
#gaF{position:absolute;left:4px;right:4px;bottom:0;background:linear-gradient(0deg,#ffb347,#ff5a1f);border-radius:6px 6px 0 0}
#gaF.in{background:linear-gradient(0deg,#ffe88a,#fff)}
#gaM{position:absolute;left:0;right:0;height:3px;background:#fff;box-shadow:0 0 0 1px #331}
#bsGo{position:absolute;left:50%;bottom:12px;transform:translateX(-50%);display:flex;flex-direction:column;align-items:center;border:0;background:none;color:#fff;font:inherit;pointer-events:none;width:92%}
#bsGo .ar{width:30px;height:64px;margin-bottom:104px;animation:bsUp 1.25s ease-in-out infinite}
#bsGo strong{background:#e8480c;border-radius:999px;padding:8px 20px;font-size:16px;font-weight:900;box-shadow:0 4px 0 #8f2600,0 10px 18px rgba(0,0,0,.35);white-space:nowrap}
#bsGo small{margin-top:11px;font-size:13px;font-weight:800;background:rgba(33,18,8,.8);border-radius:999px;padding:3px 12px}
@keyframes bsUp{0%{transform:translateY(16px);opacity:0}35%{opacity:1}100%{transform:translateY(-20px);opacity:0}}
#bsOver{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;text-align:center;color:#fff;background:radial-gradient(circle at 50% 35%,rgba(74,36,10,.82),rgba(22,11,4,.94));padding:14px}
#oT{font-size:25px;font-weight:900;color:#ffd76a}#oS{font-size:42px;line-height:1}#oS i{font-style:normal;color:rgba(255,255,255,.22)}#oS i.on{color:#ffc93c;display:inline-block;animation:bsStar .5s cubic-bezier(.2,1.7,.4,1) both}
@keyframes bsStar{from{transform:scale(0) rotate(-60deg)}to{transform:none}}
#oV b{font-size:56px;font-weight:900;line-height:1.05;font-variant-numeric:tabular-nums}#oV{font-weight:800}#oB{font-size:13.5px;font-weight:800;color:#ffe3c2}#oB.nb{background:#ffc93c;color:#5a2400;border-radius:999px;padding:3px 14px}
#oD,#oA{font-size:12.5px;line-height:1.6;margin:0;max-width:430px}#oN{font-size:14px;font-weight:900;color:#8dffcf}#oA{background:rgba(255,255,255,.12);border-radius:10px;padding:7px 12px}
.bs-ob{display:flex;gap:9px;margin-top:9px}.bs-ob button{border:0;border-radius:13px;font:inherit;font-weight:900;font-size:16px;padding:13px 20px;min-height:48px;cursor:pointer;background:#e8480c;color:#fff;box-shadow:0 4px 0 #8f2600}.bs-ob #bNext{background:#fff3e0;color:#6a2c00;box-shadow:0 4px 0 #c49a68;font-size:13.5px}
.bs-row{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:0 0 9px}
.bs-row>span{font-size:12.5px;font-weight:800;color:var(--ink-2)}
.bs-row button,.bs-row select{border:1.5px solid #dcc9b2;background:#fff;border-radius:12px;padding:8px 12px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:42px}
.bs-row button.on{background:#fff0df;border-color:#e8590c;color:#9a3500}
.bs-mode{display:grid;grid-template-columns:repeat(3,minmax(0,1fr))}.bs-mode button{padding:8px 4px;line-height:1.35}
.bs-arc{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;margin:10px 0 0}
.bs-arc button{border:1.5px solid #dcc9b2;background:#fff;border-radius:12px;padding:4px 2px 6px;font:inherit;font-size:12px;font-weight:800;cursor:pointer;color:var(--ink);min-height:58px;line-height:1.3}
.bs-arc button.on{background:#fff0df;border-color:#e8590c;color:#9a3500;box-shadow:inset 0 0 0 1px #e8590c}
.bs-arc svg{display:block;margin:0 auto;width:52px;height:26px}
.bs-tip{font-size:13.5px;line-height:1.7;margin:10px 0 0;background:#fdf4e8;border-radius:10px;padding:9px 12px}
.bs-note{font-size:13px;color:var(--ink-2);line-height:1.7;margin:7px 0 0}
.bs-big{display:block;width:100%;border:0;border-radius:14px;background:#e8480c;color:#fff;font:inherit;font-weight:900;font-size:17px;min-height:56px;cursor:pointer;box-shadow:0 4px 0 #8f2600;margin:10px 0 12px}.bs-big:disabled{opacity:.55}
.bs-sl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2px 18px}.bs-sl label,.bs-one label{display:flex;justify-content:space-between;font-size:13px;font-weight:800}.bs-sl b,.bs-one b{color:#a83b00;font-variant-numeric:tabular-nums}
.bs-sl input,.bs-one input{width:100%;height:32px;accent-color:#e8590c}
#cvMap,#cvProf,#cvTop,#cvEye{display:block;width:100%;border-radius:12px}#cvMap{aspect-ratio:1/1;background:#fbf7f0}#cvProf{aspect-ratio:16/10;background:#fbf7f0}#cvTop{aspect-ratio:7/5}#cvEye{aspect-ratio:16/8}
.bs-two{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.bs-key{display:flex;align-items:center;gap:7px;font-size:12px;font-weight:700;color:var(--ink-2);margin:6px 0;flex-wrap:wrap}.bs-key i{width:110px;height:11px;border-radius:6px;background:linear-gradient(90deg,#1b263b,#5a2d46,#c44a22,#ff9a2e,#fff0aa)}.bs-key u{width:11px;height:11px;border-radius:50%;border:2px solid #111;background:#35e0a0}.bs-key u.w{background:#fff}
.article .seo-refs li{overflow-wrap:anywhere}.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:560px}
[hidden]{display:none!important}
@media (min-width:761px){#bsMain{aspect-ratio:16/10}#bsGo{bottom:14px}}
@media (max-width:760px){.bs-two{grid-template-columns:1fr;gap:4px}}
@media (max-width:480px){#bsOver{gap:3px;padding:8px}#oT{font-size:21px}#oS{font-size:32px}#oV b{font-size:44px}#oD,#oA{font-size:12px;line-height:1.5}#oA{padding:5px 10px}.bs-ob{margin-top:5px}.bs-ob button{padding:8px 16px;line-height:1.3}.bs-sl{grid-template-columns:1fr}.bs-mode button{font-size:12.5px}}
@media (prefers-reduced-motion:reduce){#bsGo .ar,#oS i.on{animation:none}.bs-pop.go{animation-timing-function:linear}}
</style>
"""


def arc_btn(el, nm):
    h = (el - 38) * .8
    return (f'<button type="button" data-el="{el}"><svg viewBox="0 0 52 26" aria-hidden="true"><path d="M5 24 Q{26 - h * .1:.1f} {24 - h * 2.0:.1f} 44 13" fill="none" stroke="currentColor" stroke-width="2.4" stroke-dasharray="3 3"/>'
            f'<path d="M39 13 H50" stroke="#e8590c" stroke-width="3" stroke-linecap="round"/><circle cx="5" cy="23" r="3" fill="#e8773a"/></svg>{nm.replace(' ', '<br>')}</button>')


BODY = r"""
  <section class="panel" id="resultPanel">
    <div class="bs-row bs-mode" role="group" aria-label="あそび方をえらぶ">
      <button type="button" id="m_time">⏱ 60秒<br>チャレンジ</button>
      <button type="button" id="m_duel">✋ 1対1<br>手をこえろ</button>
      <button type="button" id="m_lab">🔬 実験<br>1000本</button>
    </div>
    <div class="bs-row" id="lvRow" role="group" aria-label="むずかしさ">
      <button type="button" data-lv="0">やさしい</button><button type="button" data-lv="1">ふつう</button><button type="button" data-lv="2">むずかしい</button>
    </div>
    <div id="bsWrap" tabindex="0" aria-label="体育館のバスケットゴール。指で上へはじくとシュートします">
      <canvas id="bsMain" aria-label="体育館とバスケットゴールの3Dの絵"></canvas>
      <div id="bsLoad">体育館を じゅんびしています…</div>
      <div id="hS"></div><div id="hS2" hidden></div>
      <div class="bs-pop" id="bsPop" aria-live="polite"></div>
      <div id="bsGa" aria-hidden="true"><div id="gaZ"></div><div id="gaF"></div><div id="gaM" hidden></div></div>
      <div id="bsGo"><svg class="ar" viewBox="0 0 30 64" aria-hidden="true"><path d="M15 60 V8 M4 20 L15 6 L26 20" fill="none" stroke="#40200a" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/><path d="M15 60 V8 M4 20 L15 6 L26 20" fill="none" stroke="#ffe14d" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg><strong>上へ はじいて シュート！</strong><small id="goT" hidden></small></div>
      <div id="bsPad"></div>
      <div class="bs-hud"><div><b id="hA">60</b><small id="hAl">のこり秒</small></div><div><b id="hB">0</b><small id="hBl">てん</small></div><div id="hC" hidden></div><button type="button" id="bSnd" aria-pressed="false" aria-label="音を出す">🔇</button></div>
      <div id="bsOver" hidden><div id="oT"></div><div id="oS"></div><div id="oV"></div><div id="oB"></div><div id="oN"></div><p id="oD"></p><p id="oA"></p><div class="bs-ob"><button type="button" id="bAgain">もう1回！</button><button type="button" id="bNext">むずかしさを<br>かえる</button></div></div>
    </div>
    <div class="bs-arc" id="elC" role="group" aria-label="アーチの高さ（投げ上げる角度）">__ARC__</div>
    <div class="bs-one" id="elR0"><label for="elR"><span>アーチ（投げ上げる角度）</span><b id="elV">52°</b></label><input type="range" id="elR" min="36" max="72" step="1" value="52" hidden></div>
    <p class="bs-tip" id="bsTip"></p>
    <p class="bs-note" id="lvTxt"></p>

    <div id="labBox" hidden>
      <h2 class="bs-h">🔬 どの角度が、いちばん入りやすい？</h2>
      <button type="button" class="bs-big" id="bLab">🏀 1000本 いっきに なげる</button>
      <div class="bs-row" role="group" aria-label="きょり"><span>きょり</span><button type="button" data-ld="2.5">近く 2.5m</button><button type="button" data-ld="4.225" class="on">フリースロー</button><button type="button" data-ld="6.75">3点の線</button><button type="button" id="lAir" class="on" aria-pressed="true">空気の抵抗 あり</button></div>
      <div class="bs-sl"><div><label for="lSp"><span>バックスピン</span><b id="lSpV">3.0 回/秒</b></label><input type="range" id="lSp" min="0" max="6" step="0.5" value="3"></div><div><label for="lH"><span>はなす高さ</span><b id="lHV">2.10 m</b></label><input type="range" id="lH" min="1.4" max="2.7" step="0.05" value="2.1"></div></div>
      <div class="bs-two"><div>
        <h2 class="bs-h">入った割合の地図</h2><canvas id="cvMap" aria-label="横が角度、たてが速さ。明るいほど、入った割合が高い地図"></canvas>
        <div class="bs-key"><span>0%</span><i></i><span>100%入る</span></div><div class="bs-key">あなたのシュート： <u></u>入った <u class="w"></u>外れた</div>
        <p class="bs-note">点は、ゲームもふくめた、あなたの最近のシュートです（ちょうどの速さとのずれを、このきょりに直しています）。点線は、リングのまん中へ届く速さ。<b>その上にある、もう1本の明るい帯</b>は、ボードではね返って入るシュートです。</p>
      </div><div>
        <h2 class="bs-h">ばらつきを変えると、どうなる？</h2>
        <div class="bs-one"><label for="lSd"><span>強さのばらつき</span><b id="lSdV">2.0%</b></label><input type="range" id="lSd" min="0.5" max="6" step="0.1" value="2"></div>
        <canvas id="cvProf" aria-label="角度ごとの入る割合の棒グラフ"></canvas>
        <p class="bs-tip" id="labTxt">計算しています…</p>
        <div class="bs-row" style="margin-top:8px"><button type="button" id="lMe">わたしの ばらつきで計算</button></div>
      </div></div>
    </div>

    <h2 class="bs-h">🎯 あなたの着地点マップ（リングを真上から）</h2>
    <canvas id="cvTop" aria-label="リングを真上から見た図。シュートがリングの高さを通った場所の点"></canvas>
    <p class="bs-tip" id="topTxt"></p>
    <div class="bs-row" style="margin-top:8px"><button type="button" id="bClr">点を消す</button></div>

    <h2 class="bs-h">👀 ボールから見た リングの広さ</h2>
    <canvas id="cvEye" aria-label="ボールの進む向きから見たリング。角度が小さいと、だ円につぶれる"></canvas>
    <div class="bs-one"><label for="eyeR"><span>リングに入る角度</span><b id="eyeV">43°</b></label><input type="range" id="eyeR" min="15" max="90" step="1" value="43"></div>
    <div class="bs-row"><select id="eyeB" aria-label="ボールの大きさ"><option value="7">7号のボール（一般）</option><option value="5">5号のボール（ミニバス）</option></select><button type="button" id="eyeL">さっきのシュートの角度にする</button></div>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row"><button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button><button class="btn btn-ghost" id="copyBtn">結果をコピー</button></div>
  </section>
"""

JS = r"""
(() => {
'use strict';
const K = __CONST__;
/*PHYS*/
const TAU = Math.PI * 2, rad = d => d * Math.PI / 180, deg = r => r * 180 / Math.PI;
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t;
function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const gauss = r => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(TAU * r());
// コート・リング・ボールの寸法をまとめる。原点＝リングの中心の真下のゆか、y＝上、+z＝コートの中のほう
function mkC(rule) {
  const Q = K.RULE[rule], ri = K.RING_ID / 2, rt = K.RING_T / 2;
  return { rule, hy: Q.hoop, ty: Q.hoop - rt, ri, rt, RC: ri + rt, bz: -(K.RING_GAP + ri), bt: 0.03, bw: K.BOARD_W / 2, by0: Q.hoop - K.BOARD_DROP, by1: Q.hoop - K.BOARD_DROP + K.BOARD_H,
    rb: Q.circ / 1000 / TAU, m: Q.mass / 1000, hr: Q.rel, ft: Q.ft, ka: 0, air: true, spin: K.SPIN, end: Q.end };
}
function setAir(C) { C.ka = C.air ? K.RHO * Math.PI * C.rb * C.rb / (2 * C.m) : 0; return C; }
// ぶつかり：n＝相手からボールへの向き、e＝はね返り係数
function hit(b, nx, ny, nz, e, mu, C) {
  const vn = b.vx * nx + b.vy * ny + b.vz * nz; if (vn >= 0) return 0;
  const rb = C.rb, cx = b.vx + (b.wy * -nz - b.wz * -ny) * rb, cy = b.vy + (b.wz * -nx - b.wx * -nz) * rb, cz = b.vz + (b.wx * -ny - b.wy * -nx) * rb;
  const J = -(1 + (vn > -0.12 ? 0 : e)) * vn, cn = cx * nx + cy * ny + cz * nz, tx = cx - cn * nx, ty = cy - cn * ny, tz = cz - cn * nz, tl = Math.sqrt(tx * tx + ty * ty + tz * tz);
  b.vx += J * nx; b.vy += J * ny; b.vz += J * nz;
  if (tl > 1e-6) {               // まさつ。中が空の球（慣性モーメント 2/3 m r²）が、すべらなくなるまで
    const jt = Math.min(mu * J, 0.4 * tl) / tl, fx = -tx * jt, fy = -ty * jt, fz = -tz * jt, q = -1.5 / rb;
    b.vx += fx; b.vy += fy; b.vz += fz;
    b.wx += (ny * fz - nz * fy) * q; b.wy += (nz * fx - nx * fz) * q; b.wz += (nx * fy - ny * fx) * q;
  }
  return -vn;
}
function box(b, x0, x1, y0, y1, z0, z1, C, e) {
  const qx = clamp(b.x, x0, x1), qy = clamp(b.y, y0, y1), qz = clamp(b.z, z0, z1), dx = b.x - qx, dy = b.y - qy, dz = b.z - qz, d2 = dx * dx + dy * dy + dz * dz;
  if (d2 >= C.rb * C.rb || d2 < 1e-12) return 0;
  const d = Math.sqrt(d2), nx = dx / d, ny = dy / d, nz = dz / d; b.x = qx + nx * C.rb; b.y = qy + ny * C.rb; b.z = qz + nz * C.rb;
  return hit(b, nx, ny, nz, e, K.MU, C) || 1e-9;
}
function newBall(C, sx, sz, v, el, yaw, spin) {   // el＝打ち出す角度(°)、yaw＝左右(°・右が＋)
  const L = Math.hypot(sx, sz), fx = -sx / L, fz = -sz / L, a = rad(yaw), dx = fx * Math.cos(a) - fz * Math.sin(a), dz = fz * Math.cos(a) + fx * Math.sin(a), c = Math.cos(rad(el)), s = Math.sin(rad(el));
  const w = TAU * spin;          // バックスピン＝ −(上 × 進む向き)
  return { x: sx, y: C.hr, z: sz, vx: v * c * dx, vy: v * s, vz: v * c * dz, wx: -w * dz, wy: 0, wz: w * dx, t: 0, net: false, res: null, rim: 0, board: 0, block: 0, floor: 0, last: -9, az: 0, swirl: 0, top: C.hr, tr: 0, ent: null };
}
// 1きざみ進める。on(種類, 強さ) は音と絵のための知らせ
function step(b, h, C, caps, on) {
  const v = Math.sqrt(b.vx * b.vx + b.vy * b.vy + b.vz * b.vz); let ax = 0, ay = -K.G, az = 0;
  if (C.ka && v > 0.01) {
    const kd = C.ka * K.CD * v, cx = b.wy * b.vz - b.wz * b.vy, cy = b.wz * b.vx - b.wx * b.vz, cz = b.wx * b.vy - b.wy * b.vx, cm = Math.sqrt(cx * cx + cy * cy + cz * cz);
    const kl = cm > 1e-6 ? C.ka * Math.min(K.CLMAX, K.CLK * C.rb * cm / (v * v)) * v * v / cm : 0;
    ax = -kd * b.vx + kl * cx; ay += -kd * b.vy + kl * cy; az = -kd * b.vz + kl * cz;
  }
  const y0 = b.y;
  b.x += (b.vx + ax * h / 2) * h; b.y += (b.vy + ay * h / 2) * h; b.z += (b.vz + az * h / 2) * h; b.vx += ax * h; b.vy += ay * h; b.vz += az * h; b.t += h;
  if (b.y > b.top) b.top = b.y;
  const rb = C.rb, r = Math.sqrt(b.x * b.x + b.z * b.z); let s;
  if (r < 1.5 && b.y > C.hy - 0.7) {
    // リング＝太さのある輪。輪の中心線でいちばん近い点との、きょりで当たりを見る
    if (r > 1e-6) {
      const qx = b.x / r * C.RC, qz = b.z / r * C.RC, dx = b.x - qx, dy = b.y - C.ty, dz = b.z - qz, d = Math.sqrt(dx * dx + dy * dy + dz * dz), lim = rb + C.rt;
      if (d < lim) {
        const nx = dx / d, ny = dy / d, nz = dz / d; b.x = qx + nx * lim; b.y = C.ty + ny * lim; b.z = qz + nz * lim;
        s = hit(b, nx, ny, nz, K.E_RIM, K.MU, C); if (b.t - b.last > 0.03 || s > 0.5) { b.rim++; if (on) on('rim', s); }
        b.last = b.t;
      }
    }
    s = box(b, -C.bw, C.bw, C.by0, C.by1, C.bz - C.bt, C.bz, C, K.E_BOARD); if (s) { if (s > 0.3) { b.board++; if (on) on('board', s); } }
    s = box(b, -0.05, 0.05, C.hy - 0.03, C.hy - 0.012, C.bz, -C.RC - 0.02, C, K.E_RIM); if (s > 0.3) { b.rim++; if (on) on('rim', s); }
    // リングの上での回りぐあい
    const a = Math.atan2(b.z, b.x); if (b.t - b.last < 0.16 && b.y > C.hy - 0.05) { let da = a - b.az; if (da > Math.PI) da -= TAU; if (da < -Math.PI) da += TAU; b.swirl += da; } b.az = a;
    if (y0 >= C.hy && b.y < C.hy && r < C.RC) b.net = true;
    if (b.net && (b.y > C.hy || b.y < C.hy - 0.62)) b.net = false;
    if (b.net && b.y > C.hy - K.NET) {   // ネット：下へいくほど細い。こすれて、少しだけ止める
      const q = (C.hy - b.y) / K.NET, rn = lerp(C.ri, C.rb * 0.86, Math.pow(q, 0.8)), pen = rb + r - rn;
      if (pen > 0) { const f = Math.exp(-K.NETK * pen * h); b.vx *= f; b.vy *= f; b.vz *= f; if (r > 1e-4) { const ux = b.x / r, uz = b.z / r, vr = b.vx * ux + b.vz * uz, k = 600 * pen * h + (vr > 0 ? vr * Math.min(1, 45 * h) : 0); b.vx -= ux * k; b.vz -= uz * k; } }
      if (!b.res && b.y < C.hy - 0.16) { b.res = 'in'; b.tr = b.t; if (on) on('in', v); }
    }
  }
  if (caps && !b.res) for (let i = 0; i < caps.length; i++) {
    const c = caps[i], ex = c[3] - c[0], ey = c[4] - c[1], ez = c[5] - c[2], u = clamp(((b.x - c[0]) * ex + (b.y - c[1]) * ey + (b.z - c[2]) * ez) / (ex * ex + ey * ey + ez * ez + 1e-9), 0, 1);
    const dx = b.x - c[0] - ex * u, dy = b.y - c[1] - ey * u, dz = b.z - c[2] - ez * u, d = Math.sqrt(dx * dx + dy * dy + dz * dz), lim = rb + c[6];
    if (d < lim && d > 1e-6) { const nx = dx / d, ny = dy / d, nz = dz / d; b.x += nx * (lim - d); b.y += ny * (lim - d); b.z += nz * (lim - d); s = hit(b, nx, ny, nz, 0.35, K.MU, C); if (s > 0.2) { b.block++; if (on) on('block', s); } }
  }
  if (b.y < rb && b.vy < 0) { b.y = rb; s = hit(b, 0, 1, 0, K.E_FLOOR, K.MU, C); if (s > 0.3) { b.floor++; if (on) on('floor', s); } }
  if (!b.res && ((b.y < C.hy - 0.35 && b.vy < 0 && !b.net) || b.floor || b.t > 9)) { b.res = 'out'; b.tr = b.t; if (on) on('out', v); }
}
const near = (b, C) => b.y > C.hy - 0.65 && b.x * b.x + b.z * b.z < 0.8;
function adv(b, dt, C, caps, on) { let g = 0; while (dt > 1e-7 && g++ < 400) { const h = Math.min(dt, near(b, C) || caps ? 0.001 : 0.004); step(b, h, C, caps, on); dt -= h; } }
// ぶつからないとしたら、リングの高さのどこを通るか（奥＋・右＋）。入る角度も
function land(C, sx, sz, v, el, yaw, spin) {
  const b = newBall(C, sx, sz, v, el, yaw || 0, spin == null ? C.spin : spin), L = Math.hypot(sx, sz), fx = -sx / L, fz = -sz / L, h = 0.004, C2 = Object.assign({}, C, { hy: 99, by0: 99, by1: 100 }); C2.ty = 99;
  let x = b.x, y = b.y, z = b.z;
  for (let i = 0; i < 1500; i++) {
    x = b.x; y = b.y; z = b.z; step(b, h, C2);
    if (b.vy < 0 && b.y <= C.hy) { if (y <= C.hy) return null; const f = (y - C.hy) / (y - b.y), px = lerp(x, b.x, f), pz = lerp(z, b.z, f); return { fwd: px * fx + pz * fz, side: px * -fz + pz * fx, ang: deg(Math.atan2(-b.vy, Math.hypot(b.vx, b.vz))), v: Math.hypot(b.vx, b.vy, b.vz), t: b.t, top: b.top }; }
  }
  return null;
}
function best(C, sx, sz, el, off, spin) {      // その角度で、ちょうどねらいに届く速さ
  let a = 2.5, c = 16; off = off == null ? K.AIM : off;
  for (let i = 0; i < 30; i++) { const m = (a + c) / 2, l = land(C, sx, sz, m, el, 0, spin); if (l && l.fwd > off) c = m; else a = m; }
  return (a + c) / 2;
}
function shoot(C, sx, sz, v, el, yaw, spin, rec) {   // 最後まで計算して結果だけ返す
  const b = newBall(C, sx, sz, v, el, yaw, spin == null ? C.spin : spin); let k = 0;
  while (!b.res && b.t < 9) { if (rec && k % 1 === 0) rec(b); adv(b, 1 / 60, C); k++; }
  return b;
}
const kind = b => b.res === 'in' ? (Math.abs(b.swirl) > K.SWIRL ? 'swirl' : b.rim === 0 && b.board === 0 ? 'swish' : b.board > 0 ? 'bank' : 'rimin') : b.block ? 'block' : Math.abs(b.swirl) > K.SWIRL ? 'spill' : b.rim ? 'rimout' : b.board ? 'boardout' : 'air';
/*END*/
// ---------- 3Dの舞台（体育館） ----------
let THREE;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
function cvs(w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
const std = (color, o) => new THREE.MeshStandardMaterial(Object.assign({ color, roughness: .8, metalness: 0 }, o || {}));
const FW = 18, FZ0 = -5, FZ1 = 11;           // 床の絵がうつる はんい(m)
function courtTex(C) {
  const W = 2048, S = W / FW, H = Math.round((FZ1 - FZ0) * S), X = x => (x + FW / 2) * S, Z = z => (z - FZ0) * S, R = rng(77);
  return cvs(W, H, c => {
    c.fillStyle = '#c98f55'; c.fillRect(0, 0, W, H);
    const pw = 10;
    for (let x = 0; x < W; x += pw) { let y = -R() * 200; while (y < H) { const L = 130 + R() * 210, k = R(); c.fillStyle = `hsl(${29 + k * 6},${46 + R() * 12}%,${52 + R() * 12}%)`; c.fillRect(x, y, pw, L); c.strokeStyle = 'rgba(90,50,15,.10)'; c.lineWidth = 1; for (let i = 0; i < 2; i++) { const gx = x + R() * pw; c.beginPath(); c.moveTo(gx, y); c.lineTo(gx + (R() - .5) * 3, y + L); c.stroke(); } c.fillStyle = 'rgba(70,36,8,.34)'; c.fillRect(x, y, pw, 1.2); y += L; } c.fillStyle = 'rgba(70,36,8,.22)'; c.fillRect(x, 0, 1, H); }
    const E = -C.end, hw = C.rule === 'std' ? 7.5 : 7, ft = C.rule === 'std' ? E + 5.8 : C.bz + 4.0, lw = .05 * S;
    c.fillStyle = 'rgba(22,92,112,.62)'; c.fillRect(X(-2.45), Z(E), 4.9 * S, (ft - E) * S);
    // ほかの競技の線（学校の体育館らしく、うすく）
    c.lineWidth = lw; c.strokeStyle = 'rgba(250,214,80,.6)'; c.strokeRect(X(-4.5), Z(.6), 9 * S, 14 * S); c.strokeStyle = 'rgba(70,150,90,.55)'; c.strokeRect(X(-3.05), Z(1.9), 6.1 * S, 14 * S);
    c.strokeStyle = '#fffaf0'; c.beginPath();
    c.moveTo(X(-hw), Z(FZ1)); c.lineTo(X(-hw), Z(E)); c.lineTo(X(hw), Z(E)); c.lineTo(X(hw), Z(FZ1)); c.stroke();
    c.strokeRect(X(-2.45), Z(E), 4.9 * S, (ft - E) * S - lw / 2);
    c.beginPath(); c.arc(X(0), Z(ft - .025), 1.8 * S, 0, Math.PI); c.stroke();
    if (C.rule === 'std') { const xs = hw - .9, a = Math.acos(xs / 6.725); c.beginPath(); c.moveTo(X(xs), Z(E)); c.lineTo(X(xs), Z(Math.sin(a) * 6.725)); c.arc(X(0), Z(0), 6.725 * S, a, Math.PI - a); c.lineTo(X(-xs), Z(E)); c.stroke(); }
    // こすれ・ワックスのむら
    for (let i = 0; i < 90; i++) { c.strokeStyle = `rgba(40,20,5,${.03 + R() * .06})`; c.lineWidth = 1 + R() * 3; const x = R() * W, y = R() * H; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + R() * 50, y + R() * 50, x + (R() - .5) * 130, y + (R() - .5) * 130); c.stroke(); }
  });
}
function ballTex() {
  const W = 512, H = 256, R = rng(5), mk = bump => cvs(W, H, c => {
    const im = c.createImageData(W, H), d = im.data;
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
      const th = (j + .5) / H * Math.PI, ph = i / W * TAU, x = Math.sin(th) * Math.cos(ph), y = Math.cos(th), z = Math.sin(th) * Math.sin(ph);
      const s = Math.min(Math.abs(y), Math.abs(z), Math.abs(Math.abs(x) - .62) * .85 + (Math.abs(y) < .02 ? 0 : 0)), k = clamp((s - .012) / .012, 0, 1), n = R(), o = (j * W + i) * 4;
      if (bump) { const q = 60 + k * (110 + n * 85); d[o] = d[o + 1] = d[o + 2] = q; } else { d[o] = lerp(30, 214 + n * 16, k); d[o + 1] = lerp(20, 98 + n * 14, k); d[o + 2] = lerp(18, 34 + n * 10, k); }
      d[o + 3] = 255;
    } c.putImageData(im, 0, 0); });
  const b = mk(true); b.colorSpace = THREE.NoColorSpace; return [mk(false), b];
}
const G3 = {};
function limb(mesh, a, b) { mesh.position.copy(a).add(b).multiplyScalar(.5); const d = b.clone().sub(a), L = d.length() || 1e-6; mesh.scale.y = L; mesh.quaternion.setFromUnitVectors(G3.up, d.multiplyScalar(1 / L)); }
function ik(a, t, l1, l2, pole) {      // 2本の骨：ひじ・ひざの場所
  const d = t.clone().sub(a); let L = d.length(); const mx = (l1 + l2) * .999; if (L > mx) { t = a.clone().addScaledVector(d, mx / L); L = mx; d.copy(t).sub(a); }
  const u = d.multiplyScalar(1 / (L || 1)), q = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - q * q)), p = pole.clone().addScaledVector(u, -pole.dot(u)).normalize();
  return [a.clone().addScaledVector(u, q).addScaledVector(p, h), t];
}
function handMesh(mat, side) {        // 指が＋y、手のひらが＋z
  const g = new THREE.Group(), palm = new THREE.Mesh(G3.sph, mat); palm.scale.set(.044, .052, .02); palm.position.y = .045; g.add(palm);
  [-.031, -.0105, .0105, .031].forEach((x, i) => { const L = [.058, .07, .067, .05][i], f = new THREE.Mesh(G3.fing, mat); f.scale.set(1, L / .06, 1); f.position.set(x * 1.12, .088 + L / 2, .006); f.rotation.set(.22, 0, -x * 5.5); g.add(f); });
  const t = new THREE.Mesh(G3.fing, mat); t.scale.set(1.15, .95, 1.15); t.position.set(-side * .056, .058, .012); t.rotation.set(.25, 0, side * .85); g.add(t); return g;
}
function jersey(col, col2, num) {
  return cvs(512, 256, (c, w, h) => { c.fillStyle = col; c.fillRect(0, 0, w, h); const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, 'rgba(255,255,255,.12)'); g.addColorStop(1, 'rgba(0,0,0,.18)'); c.fillStyle = g; c.fillRect(0, 0, w, h);
    c.fillStyle = col2; [.25, .75].forEach(u => { c.fillRect(u * w - 13, 0, 26, h); }); c.fillRect(0, h - 24, w, 9); c.fillRect(0, 40, w, 6);
    c.font = '900 104px "Arial Narrow",Arial,sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineWidth = 9; c.strokeStyle = 'rgba(0,0,0,.35)'; [0, w / 2, w].forEach(x => { c.strokeText(num, x, 142); c.fillStyle = col2; c.fillText(num, x, 142); }); });
}
function kid(o) {
  const g = new THREE.Group(), sk = std(o.skin, { roughness: .62 }), hr = std(o.hair, { roughness: .55 }), dk = std('#1d1a1c', { roughness: .4 }), wh = std('#ffffff', { roughness: .35 }), jt = jersey(o.shirt, o.trim, o.num), js = std('#ffffff', { map: jt, roughness: .75 }), sh = std(o.shirt, { roughness: .8 });
  const M = (geo, m, p) => { const e = new THREE.Mesh(geo, m); e.castShadow = !!o.shadow; (p || g).add(e); return e; };
  const body = new THREE.Group(); g.add(body);
  const torso = M(G3.torso, js, body); torso.scale.z = .66;
  const pel = M(G3.pelvis, sh, body); pel.scale.z = .74;
  const neck = M(G3.cyl, sk, body); neck.scale.set(.046, .1, .046); neck.position.y = .53;
  const head = new THREE.Group(); head.position.y = .68; body.add(head);
  const sk1 = M(G3.sph, sk, head); sk1.scale.set(.104, .118, .11); const jaw = M(G3.sph, sk, head); jaw.scale.set(.077, .068, .078); jaw.position.set(0, -.062, .022);
  [-1, 1].forEach(s => {
    const ear = M(G3.sph, sk, head); ear.scale.set(.018, .032, .022); ear.position.set(s * .104, -.012, 0);
    const e1 = M(G3.sph, wh, head); e1.scale.set(.021, .024, .012); e1.position.set(s * .04, .002, .1); const e2 = M(G3.sph, dk, head); e2.scale.set(.0125, .0165, .008); e2.position.set(s * .038, 0, .11);
    const e3 = M(G3.sph, wh, head); e3.scale.setScalar(.004); e3.position.set(s * .038 + .004, .007, .117); const br = M(G3.sph, hr, head); br.scale.set(.025, .0055, .008); br.position.set(s * .042, .041, .105); br.rotation.z = -s * (o.brow || .12);
  });
  const nose = M(G3.sph, sk, head); nose.scale.set(.012, .013, .015); nose.position.set(0, -.024, .112);
  const mo = M(G3.mouth, std('#8c2f2a'), head); mo.position.set(0, -.052, .098); mo.rotation.z = Math.PI; if (o.smile) mo.scale.set(1.25, 1.35, 1);
  const cap = M(G3.cap, hr, head); cap.scale.set(.114, .13, .121); cap.rotation.x = -.34;
  const tuft = (x, y, z, sx, sy, rx, rz) => { const t = M(G3.cone, hr, head); t.scale.set(sx, sy, sx * .8); t.position.set(x, y, z); t.rotation.set(rx, 0, rz); };
  if (o.style === 'spike') for (let i = 0; i < 13; i++) { const a = i / 13 * TAU, q = i % 2 ? .055 : .085; tuft(Math.sin(a) * q, .105 + (i % 2) * .022, Math.cos(a) * q * .9 - .012, .034, .062, Math.cos(a) * .9, -Math.sin(a) * .9); }
  if (o.style === 'part') { [-.075, -.035, .01, .055, .085].forEach((x, i) => tuft(x, .062 - Math.abs(x) * .25, .09 - Math.abs(x) * .4, .03, .07, 2.5, -.5 + i * .12)); }
  if (o.style === 'bob') { const b = M(G3.sph, hr, head); b.scale.set(.121, .112, .09); b.position.set(0, -.022, -.045); [-1, 1].forEach(s => tuft(s * .098, -.04, .03, .032, .15, Math.PI, 0)); [-.05, 0, .05].forEach(x => tuft(x, .062, .093, .034, .06, 2.7, x * 3)); }
  if (o.style === 'pony') { [-.06, -.02, .03, .07].forEach(x => tuft(x, .07, .088, .03, .058, 2.6, x * 5)); const b = M(G3.sph, hr, head); b.scale.set(.045, .1, .045); b.position.set(0, .0, -.155); b.rotation.x = .5; const r = M(G3.sph, std(o.trim), head); r.scale.set(.026, .022, .02); r.position.set(0, .075, -.118); }
  if (o.band) { const b = M(G3.band, std(o.band), head); b.rotation.x = Math.PI / 2 - .12; b.position.y = .042; }
  const L = {}; [-1, 1].forEach(s => {
    const k = s < 0 ? 'l' : 'r', q = L[k] = {};
    q.ua = M(G3.uarm, sk); q.fa = M(G3.farm, sk); q.el = M(G3.sph, sk); q.el.scale.setScalar(.04); q.sh = M(G3.sph, js.clone ? sh : sh); q.sh.scale.set(.062, .066, .058); q.hand = handMesh(sk, s); g.add(q.hand); q.hand.traverse(e => { if (e.isMesh) e.castShadow = !!o.shadow; });
    q.th = M(G3.thigh, sk); q.sn = M(G3.shin, sk); q.kn = M(G3.sph, sk); q.kn.scale.setScalar(.055); q.st = M(G3.short, sh); q.so = M(G3.sock, wh); q.ft = M(G3.shoe, std(o.shoe || '#e8edf2', { roughness: .55 })); q.fs = M(G3.sole, std('#f6f3ea')); if (o.sleeve && s > 0) { q.fa.material = std(o.sleeve); }
  });
  g.userData = { body, head, L, o }; return g;
}
// p: hip, lean(前), hl/hr(手首), fl/fr(足首), yaw頭
function pose(g, p) {
  const u = g.userData, B = u.body, L = u.L; B.position.copy(p.hip); B.rotation.set(p.lean || 0, 0, p.roll || 0); B.updateMatrix(); u.head.rotation.set((p.hp || 0) - (p.lean || 0) * .8, p.hy || 0, 0);
  const at = (x, y, z) => V(x, y, z).applyMatrix4(B.matrix), tips = [];
  [['l', -1], ['r', 1]].forEach(([k, s]) => {
    const q = L[k], sh = at(s * .165, .435, 0), [el, wr] = ik(sh, k === 'l' ? p.hl : p.hr, .285, .27, p.ap || V(s * .8, -.35, .25));
    q.sh.position.copy(sh); limb(q.ua, sh, el); limb(q.fa, el, wr); q.el.position.copy(el); q.hand.position.copy(wr);
    const dir = wr.clone().sub(el).normalize(); q.hand.quaternion.setFromUnitVectors(G3.up, dir); if (p.palm) q.hand.rotateY(p.palm * s);
    tips.push([el, wr.clone().addScaledVector(dir, .16)]);
    const hp = at(s * .085, .0, 0), [kn, an] = ik(hp, k === 'l' ? p.fl : p.fr, .44, .42, p.kp || V(s * .25, .1, 1));
    limb(q.th, hp, kn); limb(q.sn, kn, an); q.kn.position.copy(kn); limb(q.st, hp.clone().add(V(0, .03, 0)), hp.clone().lerp(kn, .74)); limb(q.so, an.clone().lerp(kn, .36), an);
    q.ft.position.copy(an); q.fs.position.copy(an); const tr = p.toe || 0; q.ft.rotation.set(tr, s * .16, 0); q.fs.rotation.copy(q.ft.rotation);
  });
  return tips;
}
function initGeo() {
  G3.up = V(0, 1, 0); G3.sph = new THREE.SphereGeometry(1, 20, 14); G3.cyl = new THREE.CylinderGeometry(1, 1, 1, 14); G3.cone = new THREE.ConeGeometry(1, 1, 8); G3.fing = new THREE.CapsuleGeometry(.0098, .042, 4, 8);
  const cy = (a, b) => new THREE.CylinderGeometry(b, a, 1, 12, 1);          // a＝根元(下) b＝先(上)
  G3.uarm = cy(.052, .038); G3.farm = cy(.041, .027); G3.thigh = cy(.08, .054); G3.shin = cy(.054, .035); G3.short = cy(.092, .108); G3.sock = cy(.05, .04);
  const P = a => a.map(q => new THREE.Vector2(q[0], q[1]));
  G3.torso = new THREE.LatheGeometry(P([[.02, -.03], [.138, -.02], [.14, .05], [.134, .16], [.152, .28], [.17, .37], [.165, .43], [.115, .485], [.058, .515], [.05, .53]]), 28);
  G3.pelvis = new THREE.LatheGeometry(P([[.01, -.12], [.13, -.1], [.152, -.04], [.143, .04]]), 22);
  G3.cap = new THREE.SphereGeometry(1, 22, 12, 0, TAU, 0, 1.62); G3.mouth = new THREE.TorusGeometry(.02, .0045, 6, 14, Math.PI); G3.band = new THREE.TorusGeometry(.108, .013, 8, 28);
  const s = new THREE.Shape(); s.moveTo(-.075, -.035); s.lineTo(.17, -.035); s.quadraticCurveTo(.2, -.02, .165, .012); s.quadraticCurveTo(.09, .028, .055, .07); s.lineTo(-.045, .085); s.quadraticCurveTo(-.085, .03, -.075, -.035);
  G3.shoe = new THREE.ExtrudeGeometry(s, { depth: .05, bevelEnabled: true, bevelSize: .018, bevelThickness: .018, bevelSegments: 3, curveSegments: 6 }); G3.shoe.translate(0, 0, -.025); G3.shoe.rotateY(-Math.PI / 2);
  const s2 = new THREE.Shape(); s2.moveTo(-.09, -.062); s2.lineTo(.18, -.062); s2.quadraticCurveTo(.2, -.045, .185, -.032); s2.lineTo(-.092, -.032);
  G3.sole = new THREE.ExtrudeGeometry(s2, { depth: .066, bevelEnabled: true, bevelSize: .006, bevelThickness: .014, bevelSegments: 2 }); G3.sole.translate(0, 0, -.033); G3.sole.rotateY(-Math.PI / 2);
}
const S3 = {};
function initScene(cv) {
  initGeo();
  const ren = S3.ren = new THREE.WebGLRenderer({ canvas: cv, antialias: true, powerPreference: 'high-performance' });
  ren.shadowMap.enabled = true; ren.shadowMap.type = THREE.PCFSoftShadowMap; ren.toneMapping = THREE.ACESFilmicToneMapping; ren.toneMappingExposure = 1.24;
  const sc = S3.sc = new THREE.Scene(); sc.background = new THREE.Color('#3b2f28'); sc.fog = new THREE.Fog('#6b5544', 14, 34);
  S3.cam = new THREE.PerspectiveCamera(40, 1, .1, 60);
  sc.add(new THREE.HemisphereLight('#fff3df', '#a06c3e', 1.25));
  const sun = S3.sun = new THREE.DirectionalLight('#ffe2b4', 2.7); sun.position.set(5.5, 11, 6.5); sun.target.position.set(0, 0, 1.6); sun.castShadow = true; sun.shadow.mapSize.set(1536, 1536); const sh = sun.shadow.camera; sh.left = -7; sh.right = 7; sh.top = 8; sh.bottom = -7; sh.near = 2; sh.far = 26; sun.shadow.bias = -.0006; sun.shadow.normalBias = .02; sun.shadow.radius = 4; sc.add(sun, sun.target);
  const rimL = new THREE.DirectionalLight('#8fb8ff', .7); rimL.position.set(-7, 5, -4); sc.add(rimL);
  const add = (geo, m, x, y, z, p) => { const e = new THREE.Mesh(geo, m); e.position.set(x, y, z); (p || sc).add(e); return e; }, bx = (w, h, d) => new THREE.BoxGeometry(w, h, d);
  // ゆか（うつりこみ）
  S3.rt = new THREE.WebGLRenderTarget(512, 512, { samples: 0 }); S3.vcam = new THREE.PerspectiveCamera(); S3.mRef = new THREE.Matrix4(); S3.uK = { value: 1 };
  const fm = S3.fm = std('#ffffff', { roughness: .42 }); fm.onBeforeCompile = s => {
    s.uniforms.tRef = { value: S3.rt.texture }; s.uniforms.mRef = { value: S3.mRef }; s.uniforms.uK = S3.uK;
    s.vertexShader = 'uniform mat4 mRef; varying vec4 vRef; varying vec3 vWp;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n vec4 wq = modelMatrix * vec4(position,1.0); vWp = wq.xyz; vRef = mRef * wq;');
    s.fragmentShader = 'uniform sampler2D tRef; uniform float uK; varying vec4 vRef; varying vec3 vWp;\n' + s.fragmentShader.replace('#include <opaque_fragment>', `
      vec2 ru = vRef.xy / vRef.w; float wob = sin(vWp.x*70.0)*.0011; ru.x += wob; vec3 rc = vec3(0.0); float ws = 0.0;
      for (int i=-3;i<=3;i++){ for(int j=-1;j<=1;j++){ float w = exp(-float(i*i)*.22-float(j*j)*.6); rc += w*texture2D(tRef, ru + vec2(float(j)*.0045, float(i)*.0065)).rgb; ws += w; } }
      rc /= ws; float fr = clamp(.13 + .62*pow(1.0 - clamp(dot(normalize(vViewPosition), normal),0.0,1.0), 2.2), 0.0, .62);
      outgoingLight = mix(outgoingLight, rc, fr*uK);
      #include <opaque_fragment>`);
  };
  const fl = S3.floor = add(new THREE.PlaneGeometry(FW, FZ1 - FZ0), fm, 0, 0, (FZ0 + FZ1) / 2); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true;
  // かべとステージ
  const wall = cvs(1024, 512, (c, w, h) => { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#d8c6a4'); g.addColorStop(1, '#efe0c2'); c.fillStyle = g; c.fillRect(0, 0, w, h); const R = rng(3); for (let i = 0; i < 400; i++) { c.fillStyle = `rgba(120,90,50,${R() * .035})`; c.fillRect(R() * w, R() * h, 60 * R(), 60 * R()); } });
  const panel = cvs(1024, 256, (c, w, h) => { const R = rng(9); for (let x = 0; x < w; x += 32) { c.fillStyle = `hsl(${26 + R() * 6},${42 + R() * 10}%,${36 + R() * 9}%)`; c.fillRect(x, 0, 32, h); for (let i = 0; i < 9; i++) { c.strokeStyle = `rgba(50,24,8,${.06 + R() * .12})`; const gx = x + R() * 32; c.beginPath(); c.moveTo(gx, 0); c.bezierCurveTo(gx + 4, h * .3, gx - 5, h * .6, gx + 2, h); c.stroke(); } c.fillStyle = 'rgba(30,14,4,.55)'; c.fillRect(x, 0, 2, h); c.fillStyle = 'rgba(255,230,190,.16)'; c.fillRect(x + 2, 0, 1.5, h); } });
  wall.wrapS = panel.wrapS = THREE.RepeatWrapping;
  const wz = -5, wm = std('#ffffff', { map: wall }), pm = std('#ffffff', { map: panel, roughness: .5 });
  [-1, 1].forEach(s => { add(new THREE.PlaneGeometry(4.4, 9), wm, s * 6.9, 4.5, wz); add(bx(4.4, 2.3, .1), pm, s * 6.9, 1.15, wz + .05); add(bx(4.4, .08, .16), std('#5b3417'), s * 6.9, 2.33, wz + .08);
    const sw = add(new THREE.PlaneGeometry(18, 9), std('#ffffff', { map: wall }), s * 9, 4.5, 4); sw.rotation.y = -s * Math.PI / 2; const sp = add(new THREE.PlaneGeometry(18, 2.3), pm, s * 8.97, 1.15, 4); sp.rotation.y = -s * Math.PI / 2;
    for (let i = 0; i < 5; i++) { const w = add(new THREE.PlaneGeometry(2.2, 1.7), new THREE.MeshBasicMaterial({ color: s > 0 ? '#fff1cf' : '#cfe3f5' }), s * 8.94, 5.7, -3 + i * 3); w.rotation.y = -s * Math.PI / 2; [-.55, 0, .55].forEach(q => { const f = add(bx(.04, 1.7, .05), std('#7d6a50'), s * 8.92, 5.7, -3 + i * 3 + q); f.name = 'f'; }); }
    // 2階の通路
    add(bx(1.1, .14, 17), std('#8a5a30'), s * 8.45, 4.1, 3.5); for (let i = 0; i < 18; i++) add(bx(.03, .8, .03), std('#e9e0cf'), s * 7.92, 4.55, -4.8 + i); add(bx(.05, .05, 17), std('#e9e0cf'), s * 7.92, 4.95, 3.5); });
  add(new THREE.PlaneGeometry(9.6, 3.6), wm, 0, 7.2, wz); add(bx(9.7, .5, .3), pm, 0, 5.35, wz + .1); add(bx(9.4, .95, .5), pm, 0, .475, wz + .2); add(bx(9.5, .07, .72), std('#a9713d', { roughness: .4 }), 0, .97, wz + .25);
  const cg = new THREE.PlaneGeometry(9.4, 4.4, 220, 1), cp = cg.attributes.position; for (let i = 0; i < cp.count; i++) { const x = cp.getX(i); cp.setZ(i, Math.sin(x * 15) * .085 + Math.sin(x * 6.1 + 1) * .05); } cg.computeVertexNormals();
  add(cg, std('#1f5a4c', { roughness: .92 }), 0, 3.15, wz - .55); const vg = new THREE.PlaneGeometry(9.4, .75, 220, 1), vp = vg.attributes.position; for (let i = 0; i < vp.count; i++) { const x = vp.getX(i); vp.setZ(i, Math.sin(x * 22) * .06); if (vp.getY(i) < 0) vp.setY(i, -.375 + Math.abs(Math.sin(x * 1.67)) * .16); } vg.computeVertexNormals(); add(vg, std('#c8963a', { roughness: .7 }), 0, 4.95, wz - .3);
  { const ck = add(new THREE.CircleGeometry(.42, 32), new THREE.MeshStandardMaterial({ map: cvs(256, 256, c => { c.fillStyle = '#3b2a1c'; c.beginPath(); c.arc(128, 128, 128, 0, TAU); c.fill(); c.fillStyle = '#fffdf4'; c.beginPath(); c.arc(128, 128, 112, 0, TAU); c.fill(); c.strokeStyle = '#222'; for (let i = 0; i < 12; i++) { const a = i * TAU / 12; c.lineWidth = i % 3 ? 5 : 10; c.beginPath(); c.moveTo(128 + Math.sin(a) * 88, 128 - Math.cos(a) * 88); c.lineTo(128 + Math.sin(a) * 102, 128 - Math.cos(a) * 102); c.stroke(); } c.lineCap = 'round'; c.lineWidth = 10; c.beginPath(); c.moveTo(128, 128); c.lineTo(168, 172); c.stroke(); c.lineWidth = 6; c.beginPath(); c.moveTo(128, 128); c.lineTo(76, 66); c.stroke(); }) }), 0, 6.5, wz + .02); ck.name = 'clock'; }
  // 天井のはり と 照明
  add(new THREE.PlaneGeometry(18, 17), std('#8a7560', { emissive: '#4a3b2e', emissiveIntensity: .8 }), 0, 9, 3).rotation.x = Math.PI / 2;
  for (let i = 0; i < 6; i++) { const z = -4 + i * 2.6; add(bx(18, .16, .16), std('#b9a78c'), 0, 7.7, z); add(bx(18, .1, .1), std('#b9a78c'), 0, 8.4, z); for (let k = -8; k < 8; k += 2) { const d = add(bx(.06, .98, .06), std('#9b8a70'), k + .5, 8.05, z); d.rotation.z = .75; const d2 = add(bx(.06, .98, .06), std('#9b8a70'), k + 1.5, 8.05, z); d2.rotation.z = -.75; } if (i % 2 === 0) [-4.5, 0, 4.5].forEach(x => { add(new THREE.ConeGeometry(.32, .3, 20, 1, true), std('#4b5963', { side: THREE.DoubleSide }), x, 7.45, z); add(new THREE.SphereGeometry(.17, 14, 10), new THREE.MeshBasicMaterial({ color: '#fffbe8' }), x, 7.33, z); }); }
  // 窓からの光のすじ
  const shaft = cvs(64, 256, (c, w, h) => { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, 'rgba(255,226,170,.55)'); g.addColorStop(1, 'rgba(255,226,170,0)'); c.fillStyle = g; c.fillRect(0, 0, w, h); const e = c.createLinearGradient(0, 0, w, 0); e.addColorStop(0, 'rgba(0,0,0,1)'); e.addColorStop(.3, 'rgba(0,0,0,0)'); e.addColorStop(.7, 'rgba(0,0,0,0)'); e.addColorStop(1, 'rgba(0,0,0,1)'); c.globalCompositeOperation = 'destination-out'; c.fillStyle = e; c.fillRect(0, 0, w, h); });
  S3.shafts = [-3, 0, 3].map(z => { const m = add(new THREE.PlaneGeometry(1.9, 9.5), new THREE.MeshBasicMaterial({ map: shaft, transparent: true, opacity: .32, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }), 5.6, 3.1, z - .6); m.rotation.set(0, 0, -.85); return m; });
  // ゴール
  const hg = S3.hoop = new THREE.Group(); sc.add(hg);
  // ボール
  const [bt, bb] = ballTex(); S3.bmat = std('#ffffff', { map: bt, bumpMap: bb, bumpScale: 1.1, roughness: .62 }); S3.hot = std('#ffffff', { map: bt, bumpMap: bb, bumpScale: 1.1, roughness: .5, emissive: '#ff5a10', emissiveMap: bt, emissiveIntensity: .55 });
  S3.bgeo = new THREE.SphereGeometry(1, 36, 24); S3.held = add(S3.bgeo, S3.bmat, 0, 0, 0); S3.held.castShadow = true;
  S3.pool = Array.from({ length: 5 }, () => { const m = add(S3.bgeo, S3.bmat, 0, -9, 0); m.castShadow = true; m.visible = false; return m; });
  // 残像・きらめき
  S3.trail = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshBasicMaterial({ color: '#ffb35c', transparent: true, opacity: .3, depthWrite: false, blending: THREE.AdditiveBlending }), 26); S3.trail.frustumCulled = false; sc.add(S3.trail);
  S3.conf = new THREE.InstancedMesh(new THREE.PlaneGeometry(.055, .032), new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: .6 }), 130); S3.conf.frustumCulled = false; sc.add(S3.conf); S3.cp = []; { const cl = ['#ff7a1a', '#ffd23f', '#2fb5a0', '#ffffff', '#e64980'].map(q => new THREE.Color(q)); for (let i = 0; i < 130; i++) { S3.conf.setColorAt(i, cl[i % 5]); S3.cp.push({ on: 0 }); } }
  // ねらいの線
  S3.guide = new THREE.InstancedMesh(new THREE.SphereGeometry(.034, 10, 8), new THREE.MeshBasicMaterial({ color: '#fff7d6', transparent: true, opacity: .95 }), 24); S3.guide.frustumCulled = false; sc.add(S3.guide);
  // 1000本のボール
  S3.cloud = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 9, 7), std('#ffffff', { roughness: .7 }), 1000); S3.cloud.frustumCulled = false; S3.cloud.visible = false; sc.add(S3.cloud); for (let i = 0; i < 1000; i++) S3.cloud.setColorAt(i, new THREE.Color('#ff9a3c'));
  // ステージにすわる友だち
  S3.fans = [{ x: -3.3, skin: '#f0c39c', hair: '#33221a', shirt: '#e0633a', trim: '#fff4e0', num: '4', style: 'bob', smile: 1 }, { x: -2.35, skin: '#e2ab7f', hair: '#1e1a1d', shirt: '#2f7fb8', trim: '#ffe08a', num: '11', style: 'spike', smile: 1 }, { x: 2.45, skin: '#c98d62', hair: '#2a1a12', shirt: '#f0b429', trim: '#24405a', num: '8', style: 'pony', smile: 1 }, { x: 3.35, skin: '#f3cba8', hair: '#5a3823', shirt: '#7a5aa8', trim: '#ffffff', num: '5', style: 'part', smile: 1 }].map((o, i) => { const k = kid(o); k.position.set(o.x, .98, wz + .5); k.scale.setScalar(.84); k.rotation.y = -o.x * .06; k.userData.ph = i * 1.7; sc.add(k); return k; });
  // ディフェンス
  S3.def = kid({ skin: '#d9a273', hair: '#241a18', shirt: '#26456e', trim: '#ffcf4a', num: '3', style: 'spike', band: '#ffcf4a', shoe: '#e8590c', sleeve: '#1b2f4b', brow: .3, shadow: 1 }); S3.def.visible = false; sc.add(S3.def);
  // 自分の手
  { const m = std('#efc29a', { roughness: .6 }); S3.hands = [-1, 1].map(s => { const g = new THREE.Group(), h = handMesh(m, s); h.scale.setScalar(1.12); g.add(h); const f = new THREE.Mesh(new THREE.CylinderGeometry(.03, .048, .5, 14), m); f.position.y = -.24; g.add(f); const w = new THREE.Mesh(new THREE.CylinderGeometry(.036, .038, .05, 14), std(s > 0 ? '#ff7a1a' : '#ffffff')); w.position.y = -.05; g.add(w); g.traverse(e => { if (e.isMesh) e.castShadow = true; }); sc.add(g); return g; }); }
}
function buildHoop(C) {
  const g = S3.hoop; while (g.children.length) { const c = g.children[0]; g.remove(c); if (c.geometry) c.geometry.dispose(); }
  const add = (geo, m, x, y, z) => { const e = new THREE.Mesh(geo, m); e.position.set(x, y, z); e.castShadow = true; g.add(e); return e; }, bx = (w, h, d) => new THREE.BoxGeometry(w, h, d), navy = std('#1d3a5c', { roughness: .6 }), steel = std('#c9ced2', { roughness: .35, metalness: .6 });
  const w = K.BOARD_W, h = K.BOARD_H, bt = cvs(1024, 597, (c, W, H) => { const S = W / w; c.fillStyle = '#fbfaf5'; c.fillRect(0, 0, W, H); const gr = c.createLinearGradient(0, 0, W, H); gr.addColorStop(0, 'rgba(255,255,255,.5)'); gr.addColorStop(1, 'rgba(120,140,160,.16)'); c.fillStyle = gr; c.fillRect(0, 0, W, H); const l = .05 * S; c.strokeStyle = '#15181c'; c.lineWidth = l; c.strokeRect(l / 2, l / 2, W - l, H - l); const bw = .59 * S, bh = .45 * S; c.strokeRect(W / 2 - bw / 2 + l / 2, H - .15 * S - bh + l / 2, bw - l, bh - l); });
  const bd = add(bx(w, h, .03), [navy, navy, navy, navy, std('#ffffff', { map: bt, roughness: .3, emissive: '#ffffff', emissiveMap: bt, emissiveIntensity: .34 }), navy], 0, C.by0 + h / 2, C.bz - .015); bd.receiveShadow = true;
  add(bx(w + .03, .07, .06), navy, 0, C.by0 - .02, C.bz - .02);
  const or = std('#f0531c', { roughness: .32, metalness: .25 }), ring = add(new THREE.TorusGeometry(C.RC, C.rt, 12, 56), or, 0, C.ty, 0); ring.rotation.x = Math.PI / 2; ring.receiveShadow = true;
  const L = -C.RC - C.bz; add(bx(.13, .012, L + .03), or, 0, C.hy - .02, C.bz + L / 2); add(bx(.16, .12, .012), or, 0, C.hy - .075, C.bz + .008); [-1, 1].forEach(s => { const r = add(bx(.012, .012, L + .06), or, s * .075, C.hy - .06, C.bz + L / 2 + .02); r.rotation.x = -.3; r.rotation.y = -s * .25; });
  // 支柱
  const zb = -3.45; add(bx(.9, .32, 1.5), navy, 0, .16, zb); add(bx(.34, 1.9, .34), navy, 0, 1.1, zb + .15); add(bx(.16, C.hy - .7, .16), steel, 0, (C.hy - .7) / 2 + .6, zb + .1);
  const arm = (y0, y1) => { const a = V(0, y0, zb + .1), b = V(0, y1, C.bz - .03), m = add(new THREE.CylinderGeometry(.045, .045, 1, 12), steel, 0, 0, 0); limb(m, a, b); }; arm(C.hy - .2, C.by0 + .16); arm(C.hy + .15, C.by1 - .2); [-1, 1].forEach(s => { const m = add(new THREE.CylinderGeometry(.022, .022, 1, 8), steel, 0, 0, 0); limb(m, V(0, C.hy - .05, zb + .5), V(s * .7, C.by1 - .15, C.bz - .03)); });
  // ネット（12か所でつり、ひし形にあんだひも）
  const N = S3.net = { n: 12, m: 7, p: [], C }; for (let j = 0; j < N.m; j++) for (let i = 0; i < 12; i++) { const q = j / (N.m - 1), a = (i + (j % 2) * .5) / 12 * TAU, r = lerp(C.RC, C.rb * .98, Math.pow(q, .72)) * (q > .85 ? 1.03 : 1), x = Math.cos(a) * r, y = C.ty - .01 - q * K.NET, z = Math.sin(a) * r; N.p.push({ x, y, z, ox: x, oy: y, oz: z, rx: x, ry: y, rz: z, k: lerp(.2, .035, q) }); }
  N.e = []; for (let j = 0; j < N.m - 1; j++) for (let i = 0; i < 12; i++) { const a = j * 12 + i, o = j % 2, b = (j + 1) * 12 + i, c2 = (j + 1) * 12 + (i + (o ? 1 : 11)) % 12; [b, c2].forEach(q => { const u = N.p[a], v = N.p[q]; N.e.push([a, q, Math.hypot(u.x - v.x, u.y - v.y, u.z - v.z)]); }); }
  N.mesh = new THREE.InstancedMesh(new THREE.CylinderGeometry(.0052, .0052, 1, 6), std('#ffffff', { roughness: .85 }), N.e.length); N.mesh.castShadow = true; N.mesh.frustumCulled = false; g.add(N.mesh); N.knot = new THREE.InstancedMesh(new THREE.SphereGeometry(.0085, 7, 5), std('#fdfbf4', { roughness: .85 }), N.p.length); N.knot.frustumCulled = false; g.add(N.knot);
  S3.fm.map = courtTex(C); S3.fm.needsUpdate = true; S3.held.scale.setScalar(C.rb); S3.pool.forEach(m => m.scale.setScalar(C.rb)); S3.cloud.userData.r = C.rb;
}
function netStep(h, bs) {
  const N = S3.net, C = N.C, P = N.p, lim = C.rb + .008;
  for (let i = 12; i < P.length; i++) { const q = P[i], vx = (q.x - q.ox) * .972, vy = (q.y - q.oy) * .972, vz = (q.z - q.oz) * .972; q.ox = q.x; q.oy = q.y; q.oz = q.z; q.x += vx + (q.rx - q.x) * q.k * .5; q.y += vy + (q.ry - q.y) * q.k - K.G * h * h * .1; q.z += vz + (q.rz - q.z) * q.k * .5; }
  for (const b of bs) if (Math.abs(b.x) < .6 && Math.abs(b.z) < .6 && b.y < C.hy + .2 && b.y > C.hy - .75) for (let i = 12; i < P.length; i++) { const q = P[i], dx = q.x - b.x, dy = q.y - b.y, dz = q.z - b.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz); if (d < lim && d > 1e-5) { const k = lim / d; q.x = b.x + dx * k; q.y = b.y + dy * k + b.vy * h * .3; q.z = b.z + dz * k; } }
  for (let it = 0; it < 3; it++) for (const e of N.e) { const a = P[e[0]], b = P[e[1]], dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-6, f = (d - e[2]) / d * (d > e[2] ? .5 : .12), fa = e[0] < 12 ? 0 : 1; a.x += dx * f * fa; a.y += dy * f * fa; a.z += dz * f * fa; const fb = fa ? 1 : 2; b.x -= dx * f * fb; b.y -= dy * f * fb; b.z -= dz * f * fb; }
}
function netDraw() {
  const N = S3.net, m = S3.m4 || (S3.m4 = new THREE.Matrix4()), q = S3.q4 || (S3.q4 = new THREE.Quaternion()), a = V(0, 0, 0), d = V(0, 0, 0), s = V(1, 1, 1);
  N.e.forEach((e, i) => { const u = N.p[e[0]], v = N.p[e[1]]; a.set((u.x + v.x) / 2, (u.y + v.y) / 2, (u.z + v.z) / 2); d.set(v.x - u.x, v.y - u.y, v.z - u.z); const L = d.length() || 1e-6; d.multiplyScalar(1 / L); q.setFromUnitVectors(G3.up, d); s.set(1, L, 1); m.compose(a, q, s); N.mesh.setMatrixAt(i, m); });
  N.p.forEach((p, i) => { m.makeTranslation(p.x, p.y, p.z); N.knot.setMatrixAt(i, m); }); N.mesh.instanceMatrix.needsUpdate = N.knot.instanceMatrix.needsUpdate = true;
}
function render3() {
  const { ren, sc, cam, vcam, floor } = S3; cam.updateMatrixWorld();
  if (S3.uK.value > 0) {
    const d = cam.getWorldDirection(V(0, 0, 0)); vcam.position.set(cam.position.x, -cam.position.y, cam.position.z); vcam.up.set(0, 1, 0); vcam.lookAt(cam.position.x + d.x, -cam.position.y - d.y, cam.position.z + d.z); vcam.projectionMatrix.copy(cam.projectionMatrix); vcam.updateMatrixWorld(); vcam.matrixWorldInverse.copy(vcam.matrixWorld).invert();
    S3.mRef.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(vcam.projectionMatrix).multiply(vcam.matrixWorldInverse);
    const vis = [S3.guide.visible, S3.shafts[0].visible]; floor.visible = false; S3.guide.visible = false; S3.shafts.forEach(s => s.visible = false); const au = ren.shadowMap.autoUpdate; ren.shadowMap.autoUpdate = false; ren.setRenderTarget(S3.rt); ren.clear(); ren.render(sc, vcam); ren.setRenderTarget(null); ren.shadowMap.autoUpdate = au; floor.visible = true; S3.guide.visible = vis[0]; S3.shafts.forEach(s => s.visible = vis[1]);
  }
  ren.render(sc, cam);
}
// ---------- ゲーム ----------
const $ = id => document.getElementById(id), RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const LS = 'shimulabo_basket_shoot_v1'; let SV = { b: {}, log: [], lv: 0 };
try { const q = JSON.parse(localStorage.getItem(LS) || 'null'); if (q && typeof q === 'object') { SV.b = q.b && typeof q.b === 'object' ? q.b : {}; SV.log = Array.isArray(q.log) ? q.log.filter(d => d && isFinite(d.f) && isFinite(d.s) && isFinite(d.q) && isFinite(d.el)).slice(-60) : []; SV.lv = q.lv === 1 || q.lv === 2 ? q.lv : 0; } } catch (_) {}
const save = () => { try { localStorage.setItem(LS, JSON.stringify(SV)); } catch (_) {} };
const CS = { mini: setAir(mkC('mini')), std: setAir(mkC('std')) };
const S = { mode: 'time', lv: SV.lv, ph: 'demo', C: null, spot: { x: 0, z: 4, d: 4 }, el: 52, balls: [], ready: 0, wait: 0, left: K.TIME, on: false, score: 0, made: 0, shots: 0, combo: 0, maxCombo: 0, sw: 0, bk: 0, life: 3, clock: K.CLOCK, stage: 0, tryN: 0, cnt: {}, T: 0, lastL: null, shake: 0, hotT: 0, cheer: 0, drag: null, camK: 0, camT: 0, slow: 1, rel: 9, lab: null, def: null, last: null, session: [], spotI: 0 };
let RG = rng((Date.now() ^ 0x5bd1e995) >>> 0), QUIET = false;
const LV = () => K.LV[S.lv];

// 音
let AC = null, SND = false, NB = null;
function snd(t, v) {
  if (!SND || QUIET || !AC) return; const now = AC.currentTime, g = AC.createGain(); g.connect(AC.destination); v = clamp(v, 0, 1);
  const noise = (f, q, d, a, type) => { const s = AC.createBufferSource(); s.buffer = NB; s.loop = true; const fl = AC.createBiquadFilter(); fl.type = type || 'bandpass'; fl.frequency.setValueAtTime(f, now); fl.Q.value = q; const e = AC.createGain(); e.gain.setValueAtTime(0, now); e.gain.linearRampToValueAtTime(a, now + .012); e.gain.exponentialRampToValueAtTime(.0008, now + d); s.connect(fl); fl.connect(e); e.connect(g); s.start(now, Math.random()); s.stop(now + d); return fl; };
  const tone = (f, d, a, w, f2, t0) => { t0 = now + (t0 || 0); const o = AC.createOscillator(), e = AC.createGain(); o.type = w || 'sine'; o.frequency.setValueAtTime(f, t0); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t0 + d); e.gain.setValueAtTime(0, t0); e.gain.linearRampToValueAtTime(a, t0 + .006); e.gain.exponentialRampToValueAtTime(.0008, t0 + d); o.connect(e); e.connect(g); o.start(t0); o.stop(t0 + d + .02); };
  if (t === 'net') { noise(3400, .8, .34, .5).frequency.exponentialRampToValueAtTime(1300, now + .3); noise(900, 1, .16, .22); }
  else if (t === 'rim') { [410, 655, 1130, 1720].forEach((f, i) => tone(f, .5 - i * .08, .16 * v / (i + 1), 'triangle')); noise(1800, 2, .06, .25 * v); }
  else if (t === 'board') { tone(150, .16, .5 * v, 'sine', 90); noise(700, 1, .07, .35 * v); }
  else if (t === 'floor') { tone(105, .13, .6 * v, 'sine', 58); noise(420, .8, .05, .2 * v); }
  else if (t === 'block') { tone(190, .1, .5, 'sine', 80); noise(1100, .7, .09, .5); }
  else if (t === 'throw') noise(700, .7, .16, .16).frequency.exponentialRampToValueAtTime(1500, now + .14);
  else if (t === 'cheer') { noise(1050, .6, .95, .16 * (1 + v)); noise(1900, .8, .8, .08 * (1 + v)); }
  else if (t === 'good') [660, 880, 1320].slice(0, v > .5 ? 3 : 2).forEach((f, i) => tone(f, .22, .12, 'triangle', 0, i * .07));
  else if (t === 'buzz') { tone(196, .8, .22, 'sawtooth'); tone(247, .8, .16, 'square'); }
  else if (t === 'tick') tone(880, .05, .1, 'square');
}
function sndOn() { if (!AC) { const A = window.AudioContext || window.webkitAudioContext; if (!A) return; AC = new A(); NB = AC.createBuffer(1, AC.sampleRate, AC.sampleRate); const d = NB.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; } if (AC.state === 'suspended') AC.resume(); }

// 画面の文字
let popT = 0;
function pop(a, b, cl) { if (QUIET) return; const e = $('bsPop'); e.innerHTML = `<b></b><span></span>`; e.firstChild.textContent = a; e.lastChild.textContent = b || ''; e.className = 'bs-pop ' + (cl || ''); void e.offsetWidth; e.classList.add('go'); popT = S.T + 1.5; }
function hud() {
  if (QUIET) return; const t = S.mode === 'time';
  $('hA').textContent = t ? Math.ceil(Math.max(0, S.left)) : S.mode === 'duel' ? Math.max(0, S.life) : S.lab && S.lab.n ? S.lab.n.toLocaleString() : '0'; $('hAl').textContent = t ? 'のこり秒' : S.mode === 'duel' ? 'のこり本数' : 'なげた数';
  $('hB').textContent = t ? S.score : S.mode === 'duel' ? S.made : S.lab && S.lab.n ? Math.round(S.lab.hit / S.lab.n * 100) + '%' : '—'; $('hBl').textContent = t ? 'てん' : S.mode === 'duel' ? '本 きめた' : '入った割合';
  const c = $('hC'); c.hidden = S.mode === 'lab' || S.combo < 2; c.textContent = S.combo >= K.HOT ? `🔥 アツアツ ${S.combo}れんぞく${t ? ' ×2' : ''}` : `${S.combo} れんぞく`; c.classList.toggle('hot', S.combo >= K.HOT);
  $('bsWrap').classList.toggle('low', t && S.on && S.left <= 10);
  const n = S.C.rule === 'mini' ? 'ミニバス' : '一般'; $('hS').textContent = `${n}・リングまで ${S.spot.d.toFixed(1)}m` + (S.spot.p3 ? '（3点）' : ''); $('hS').hidden = S.ph === 'demo';
}

// 場所
function setSpot(d, a, p3) { S.spot = { d, a, x: Math.sin(rad(a)) * d, z: Math.cos(rad(a)) * d, p3: !!p3 }; S.vs = {}; hud(); }
const vstar = el => S.vs[el] || (S.vs[el] = best(S.C, S.spot.x, S.spot.z, el));
function nextSpot() {
  const L = LV(), P = L.sp; let i; do i = Math.floor(RG() * P.length); while (P.length > 1 && i === S.spotI); S.spotI = i; const q = P[i]; S.tryN = 0;
  if (S.mode === 'duel') { const d = lerp(L.dd[0], L.dd[1], RG()); setSpot(d, (RG() - .5) * 100, false); newDef(); }
  else setSpot(q[0], q[1] * (RG() < .5 ? -1 : 1), q[0] > 6.75 && L.rule === 'std');
}
function setRule(r) { if (S.C === CS[r]) return; S.C = CS[r]; if (S3.sc) buildHoop(S.C); }
// ディフェンス：手の先の高さが、上下する。段が進むほど高く、速くなる
function newDef() { const L = LV(), n = S.made; S.def = { t: RG() * 2, lo: L.h0 + Math.min(n, 12) * L.dh * .5, hi: Math.min(L.hm, L.h1 + Math.min(n, 12) * L.dh), T: Math.max(1.25, L.T - n * .06), gap: L.gap, sc: L.rule === 'mini' ? .86 : 1.08, y: 2, caps: [], in: 0 }; }
function defStep(dt) {
  const D = S.def; if (!D) return; D.t += dt; D.in = Math.min(1, D.in + dt * 3); const q = .5 - .5 * Math.cos(TAU * D.t / D.T), top = lerp(D.lo, D.hi, q * q * (3 - 2 * q)); D.y = top;
  const L = S.spot.d, ux = -S.spot.x / L, uz = -S.spot.z / L, sway = Math.sin(D.t * 1.9) * .1, x = S.spot.x + ux * D.gap + uz * sway, z = S.spot.z + uz * D.gap - ux * sway; D.x = x; D.z = z; D.yaw = Math.atan2(-ux, -uz);
  // 手2本＝うで(ひじ→指先)、頭
  const sx = uz, sz = -ux, w = .15 * D.sc, r = .055 * D.sc; D.w = w; D.caps = [-1, 1].map(s => [x + sx * w * s * 1.5, top - .44 * D.sc, z + sz * w * s * 1.5, x + sx * w * s, top - r, z + sz * w * s, r]); D.caps.push([x, top - .75 * D.sc, z, x, top - .6 * D.sc, z, .12 * D.sc]);
}

// はじく → 速さと向き
const vOf = L => K.V0 + K.V1 * L, lOf = v => (v - K.V0) / K.V1;
function aimOf(L, ang) { const a = S.mode === 'lab' ? .6 : LV().as, vs = vstar(S.el); return { v: clamp(vs + (vOf(L) - vs) * a, 2.5, 15), yaw: clamp(ang, -70, 70) * (S.mode === 'lab' ? .22 : LV().yw), vs }; }
function shot(L, ang) {
  if (S.ready < 1) return false; if (S.ph === 'over') return false; if (S.ph !== 'play' && S.ph !== 'demo') return false;
  const o = aimOf(L, ang), C = S.C; launch(o.v, S.el, o.yaw, false); if (S.ph === 'play' && S.mode !== 'lab') S.on = true; return true;
}
function launch(v, el, yaw, demo) {
  const C = S.C, b = newBall(C, S.spot.x, S.spot.z, v, el, yaw, C.spin); b.m = 0; b.demo = demo; b.hot = S.combo >= K.HOT; b.l = land(C, S.spot.x, S.spot.z, v, el, yaw); b.el = el; b.q = v / vstar(el) - 1; b.p3 = S.spot.p3; b.dy = null; b.d = S.spot.d;
  b.M = [0, 0, 0, 1]; S.balls.push(b); if (S.balls.length > 5) S.balls.shift(); S.ready = 0; S.wait = 9; S.rel = 0; S.drag = null; S.last = b; if (!demo) { S.shots++; S.tryN++; S.lastL = lOf(v); } snd('throw', 1);
}
const NAME = { swish: 'スウィッシュ！', bank: 'ボードを使ってイン！', rimin: 'リングに当たって イン！', swirl: 'くるくる…イン！', spill: 'くるくる…こぼれた', rimout: 'おしい！', boardout: 'ボードに当たって外れた', air: 'とどかない…', block: 'ブロックされた！' };
function why(b) { const l = b.l; if (!l) return 'もっと強く'; const a = [], f = l.fwd - K.AIM, cm = v => Math.round(Math.abs(v) * 100); if (Math.abs(f) > .06) a.push(f > 0 ? `${cm(f)}cm おくへ＝少し弱く` : `${cm(f)}cm 手前＝少し強く`); if (Math.abs(l.side) > .06) a.push(`${l.side > 0 ? '右' : '左'}へ ${cm(l.side)}cm`); return a.join('・') || 'ほんの少しのずれ'; }
function decide(b) {
  const k = kind(b), ok = b.res === 'in'; b.k = k; if (b.demo) { if (ok) { S.cheer = 1; } S.wait = .7; return; }
  S.cnt[k] = (S.cnt[k] || 0) + 1; const rec = { f: b.l ? +(b.l.fwd - K.AIM).toFixed(3) : -1, s: b.l ? +b.l.side.toFixed(3) : 0, q: +b.q.toFixed(4), el: b.el, k }; if (k !== 'block') { SV.log.push(rec); if (SV.log.length > 60) SV.log.shift(); } S.session.push(rec);
  if (S.mode === 'lab') { S.wait = .5; pop(NAME[k === 'air' && b.l && b.l.fwd > 0 ? 'boardout' : k], ok ? `入る角度 ${b.l ? b.l.ang.toFixed(0) : '?'}°` : why(b), ok ? 'ok' : 'no'); S.lab.dirty = true; panel(); return; }
  if (ok) {
    S.made++; S.combo++; S.maxCombo = Math.max(S.maxCombo, S.combo); const base = b.p3 ? 3 : 2, bonus = k === 'swish' ? 1 : 0, x = S.combo > K.HOT || b.hot ? 2 : 1, p = (base + bonus) * x; S.score += p; if (k === 'swish') S.sw++; if (k === 'bank') S.bk++;
    S.cheer = S.combo >= K.HOT ? 1.6 : 1; if (!QUIET) { snd('good', k === 'swish' ? 1 : .4); snd('cheer', S.combo >= K.HOT ? 1 : .3); if (k === 'swish' || S.combo === K.HOT) burst(k === 'swish' ? 34 : 70); }
    const ex = S.mode === 'time' ? `+${p}てん` + (k === 'swish' ? '（リングにさわらず +1）' : '') : b.over != null ? `手を ${Math.round(b.over * 100)}cm こえた` : '';
    if (S.combo === K.HOT) pop('🔥 アツアツ！', '3れんぞく！ つぎから てん2ばい', 'ok hot'); else pop(NAME[k], ex, 'ok' + (k === 'swish' ? ' sw' : '')); if (S.combo >= K.HOT && !RM) S.shake = .25;
  } else {
    S.combo = 0; if (!QUIET && k === 'block' && !RM) S.shake = .4;
    pop(k === 'air' && b.l && b.l.fwd > 0 ? 'とびこえた！' : NAME[k], k === 'block' ? 'アーチを高く、または 手が下がったとき' : why(b), 'no');
  }
  if (S.mode === 'duel') S.life--; S.wait = ok ? .5 : .42; b.moved = ok || S.tryN >= 2 || S.mode === 'duel'; hud(); if (!QUIET) drawTop();
  if (S.mode === 'duel' && S.life <= 0) { S.wait = 9; S.endT = 1.1; }
}
function start(keep) { S.ph = 'play'; S.on = false; S.left = K.TIME; S.score = S.made = S.shots = S.combo = S.maxCombo = S.sw = S.bk = 0; S.life = K.DN; S.clock = K.CLOCK; S.cnt = {}; S.session = []; S.balls = S.balls.filter(b => 0); S.endT = 0; S.lastL = null; S.spotI = -1; if (S.mode !== 'lab') { setRule(LV().rule); if (!keep) nextSpot(); } S.ready = .5; S.wait = 0; $('bsOver').hidden = true; $('bsGo').hidden = true; hud(); }
function demo() { S.ph = 'demo'; S.on = false; S.balls = []; S.def = null; S.combo = 0; S.score = S.made = 0; S.life = K.DN; S.left = K.TIME; S.spotI = -1; S.res = null; if (S.mode !== 'lab') { setRule(LV().rule); nextSpot(); } S.ready = 1; S.wait = .5; S.dm = .4; S.lastL = null; $('bsOver').hidden = true; $('bsGo').hidden = S.mode === 'lab'; hud(); }
function finish() {
  S.ph = 'over'; S.on = false; S.def = S.mode === 'duel' ? S.def : null; const L = LV(), t = S.mode === 'time', v = t ? S.score : S.made, g = t ? L.goal : L.dg, st = v >= g[2] ? 3 : v >= g[1] ? 2 : v >= g[0] ? 1 : 0, key = S.mode + S.lv, old = +SV.b[key] || 0, nb = v > old; if (nb) SV.b[key] = v; S.star = st; S.res = { v, st, nb, old }; if (!QUIET) save();
  if (QUIET) return; snd('buzz', 1); if (st) { snd('cheer', 1); burst(120); S.cheer = 2; }
  $('oT').textContent = st ? ['', 'クリア！', 'すごい！', 'シュートの名人！'][st] : 'もう少し！'; $('oS').innerHTML = [1, 2, 3].map(i => `<i class="${i <= st ? 'on' : ''}" style="animation-delay:${i * .16}s">★</i>`).join('');
  $('oV').innerHTML = `<b>${v}</b>${t ? 'てん' : '本'}`; $('oB').textContent = nb ? `自己ベスト！${old ? `（前は ${old}）` : ''}` : `自己ベスト ${old}`; $('oB').className = nb ? 'nb' : '';
  const nx = st < 3 ? `★${st + 1}まで あと ${g[st] - v}${t ? 'てん' : '本'}` : S.lv < 2 ? 'つぎのむずかしさにも チャレンジ！' : 'これ以上ない うで前です';
  $('oD').textContent = `${S.shots}本なげて ${S.made}本イン（${S.shots ? Math.round(S.made / S.shots * 100) : 0}%）・スウィッシュ ${S.sw}本・最高 ${S.maxCombo}れんぞく`; $('oN').textContent = nx; $('oA').textContent = advice(S.session).t; $('bsOver').hidden = false; $('bsOver').style.touchAction = 'none'; setTimeout(() => { $('bsOver').style.touchAction = ''; }, 1000); panel(); hud();
}
function advice(a) {
  a = a.filter(d => d.k !== 'block' && Math.abs(d.f) < 3); const n = a.length; if (n < 5) return { t: `あと ${5 - n}本なげると、くせが分かります。`, n };
  const m = k => a.reduce((s, d) => s + d[k], 0) / n, f = m('f'), s = m('s'), q = m('q'), sd = Math.sqrt(a.reduce((t, d) => t + (d.q - q) ** 2, 0) / (n - 1)), ss = Math.sqrt(a.reduce((t, d) => t + (d.s - s) ** 2, 0) / (n - 1)); let t;
  if (Math.abs(f) > .1 && Math.abs(f) >= Math.abs(s)) t = f > 0 ? `平均すると ${Math.round(f * 100)}cm おくへ行きすぎ。はじく長さを少し短く。` : `平均すると ${Math.round(-f * 100)}cm 手前に落ちています。はじく長さを少し長く。`;
  else if (Math.abs(s) > .08) t = `平均すると ${s > 0 ? '右' : '左'}へ ${Math.round(Math.abs(s) * 100)}cm。まっすぐ上へはじいてみよう。`;
  else t = sd > .02 ? `ねらいのまん中は合っています。つぎは「強さのばらつき」（いま ${(sd * 100).toFixed(1)}%）を小さくしよう。` : `ねらいもばらつきも、とてもいい感じ！（強さのばらつき ${(sd * 100).toFixed(1)}%）`;
  return { t, n, f, s, q, sd, ss };
}

// 1コマ進める（絵とは別。自動プレイのときも同じ計算）
function tick(dt) {
  S.T += dt; S.rel += dt; S.cheer = Math.max(0, S.cheer - dt * .8); S.shake = Math.max(0, S.shake - dt);
  if (S.on && S.mode === 'time') { const o = Math.ceil(S.left); S.left -= dt; if (Math.ceil(S.left) !== o) { if (S.left <= 5 && S.left > 0) snd('tick', 1); hud(); } if (S.left <= 0 && !S.balls.some(b => !b.res)) { S.left = 0; finish(); } }
  if (S.ph === 'play' && S.mode === 'duel' && S.on && S.ready >= 1) { S.clock -= dt; if (S.clock <= 0) { S.life--; S.combo = 0; pop('時間ぎれ！', `${K.CLOCK}秒いないに なげよう`, 'no'); hud(); S.clock = K.CLOCK; if (S.life <= 0) { S.endT = .8; S.ready = 0; S.wait = 9; } else nextSpot(); } }
  if (S.endT > 0) { S.endT -= dt; if (S.endT <= 0) { finish(); return; } }
  if (S.def) defStep(dt);
  for (const b of S.balls) {
    const caps = S.def && !b.demo ? S.def.caps : null, near2 = caps && b.t < .7 && !b.res;
    if (caps && b.dy === null) { const g = Math.hypot(b.x - S.spot.x, b.z - S.spot.z); if (g > S.def.gap) { b.dy = b.y; b.over = b.y - S.C.rb - S.def.y; } }
    adv(b, dt, S.C, near2 ? caps : null, QUIET ? null : (t, s) => { if (t === 'in') snd('net', 1); else if (t !== 'out') snd(t, s / 6); if (t === 'rim' && s > 1.5 && S.ph === 'play') S.shake = Math.max(S.shake, RM ? 0 : .08); });
    const w = Math.hypot(b.wx, b.wy, b.wz); if (w > 1e-3 && THREE && !QUIET) { const q = S.qt || (S.qt = new THREE.Quaternion()), m = b.Q || (b.Q = new THREE.Quaternion()); q.setFromAxisAngle(V(b.wx / w, b.wy / w, b.wz / w), w * dt); m.premultiply(q); }
    if (b.z < -4.3 && b.vz < 0) { b.z = -4.3; b.vz *= -.4; } if (b.res && !b.done) { b.done = true; decide(b); if (S.ph === 'over') return; }
  }
  if (S.balls.length) S.balls = S.balls.filter(b => !b.res || b.t - b.tr < 3.2);
  if (S.ready < 1) { S.wait -= dt; if (S.wait <= 0) { if (S.last && S.last.moved) { S.last.moved = false; nextSpot(); S.clock = K.CLOCK; } else if (S.last && S.last.demo) { S.last = null; nextSpot(); } S.ready = Math.min(1, S.ready + dt * 5.5); if (S.ready >= 1) S.clock = K.CLOCK; } }
  if (S.ph === 'demo' && S.mode !== 'lab' && !S.drag && S.ready >= 1) { S.dm -= dt; if (S.dm <= 0) { S.dm = 1.1; launch(vstar(S.el) * (1 + (RG() - .5) * .035), S.el, (RG() - .5) * 1.4, true); } }
}

// ---------- 実験室 ----------
const AN0 = 36, AN1 = 72, NC = 20, NR = 25;
function labInit() { const o = S.labO || (S.labO = { d: 4.225, h: 2.1, sp: 3, air: true, sd: .02, rule: 'std' }); const C = Object.assign({}, CS.std); C.hr = o.h; C.spin = o.sp; C.air = o.air; setAir(C); S.C = C; setSpot(o.d, 0, o.d > 6.7); const vb = []; let lo = 99, hi = 0; for (let e = AN0; e <= AN1; e += 2) { const v = best(C, 0, o.d, e); vb.push(v); lo = Math.min(lo, v); hi = Math.max(hi, v); } S.lab = { C, vb, v0: lo * .94, v1: Math.min(hi * 1.03, lo * 1.32), cell: new Uint16Array(NC * NR), hitc: new Uint16Array(NC * NR), swc: new Uint16Array(NC * NR), n: 0, hit: 0, sw: 0, job: null, prof: [], pi: 0, dirty: true, fly: null }; hud(); }
const labV = el => { const q = (clamp(el, AN0, AN1) - AN0) / 2, i = Math.min(S.lab.vb.length - 2, Math.floor(q)); return lerp(S.lab.vb[i], S.lab.vb[i + 1], q - i); };
function labThrow() { const L = S.lab; if (!L || L.fly) return; S.balls = []; L.fly = { i: 0, t: 0, tr: [], done: 0, seen: 0 }; if (S3.cloud) S3.cloud.visible = true; $('bLab').disabled = true; }
function labCompute(ms) {           // 1000本ぶんを、少しずつ計算
  const L = S.lab, F = L.fly, t0 = performance.now(), d = S.labO.d, w = (AN1 - AN0) / NC, hv = (L.v1 - L.v0) / NR;
  while (F && F.i < 1000 && performance.now() - t0 < ms) {
    const c = Math.floor(F.i / 50), r = Math.floor((F.i % 50) / 2), el = AN0 + (c + RG()) * w, v = L.v0 + (r + RG()) * hv, tr = [], b = shoot(L.C, 0, d, v, el, gauss(RG) * K.LABYAW, L.C.spin, q => tr.push(q.x, q.y, q.z));
    for (let k = 0; k < 26; k++) { tr.push(b.x, b.y, b.z); adv(b, 1 / 60, L.C); } F.tr.push({ tr, el, v, c: r * NC + c, ok: b.res === 'in', sw: kind(b) === 'swish', T: b.tr, t0: c * .1 + (r % 5) * .02, on: 0 }); F.i++;
  }
  if (!F && L.pi < 19 * 49) { while (L.pi < 19 * 49 && performance.now() - t0 < ms) { const a = Math.floor(L.pi / 49), k = L.pi % 49, el = AN0 + a * 2, v = L.vb[a] * (1 + (k - 24) * .005); let s = 0; for (const y of [0, .7]) if (shoot(L.C, 0, d, v, el, y, L.C.spin).res === 'in') s += .5; L.prof[L.pi++] = s; } if (L.pi >= 19 * 49) { labBest(); L.dirty = true; } }
}
function labFly(dt) {
  const L = S.lab, F = L.fly; if (!F) return; if (F.i < 50) return; F.t += dt * (S.labR || 1); let left = 0; const m = S3.m4 || (S3.m4 = new THREE.Matrix4()), r = S3.cloud.userData.r, col = labFly.c || (labFly.c = [new THREE.Color('#ff9a3c'), new THREE.Color('#4dff8a'), new THREE.Color('#5a6672')]);
  for (let i = 0; i < 1000; i++) { const q = F.tr[i]; if (!q) { m.makeScale(0, 0, 0); S3.cloud.setMatrixAt(i, m); left++; continue; } const t = F.t - q.t0, k = Math.floor(t * 60), n = q.tr.length / 3; let s = r;
    if (t < 0) s = 0; if (k >= n - 1) s = 0; if (k < n - 1) left++; const j = clamp(k, 0, n - 2) * 3, f = clamp(t * 60 - k, 0, 1);
    if (t >= q.T && !q.on) { q.on = 1; L.cell[q.c]++; L.n++; if (q.ok) { L.hitc[q.c]++; L.hit++; } if (q.sw) { L.swc[q.c]++; L.sw++; } L.dirty = true; S3.cloud.setColorAt(i, col[q.ok ? 1 : 2]); S3.cloud.instanceColor.needsUpdate = true; if (q.ok && L.hit % 9 === 0) snd('net', .3); } else if (!q.on && F.t < .1) S3.cloud.setColorAt(i, col[0]);
    if (q.on && !q.ok) s *= .8; m.makeScale(s, s, s); m.setPosition(lerp(q.tr[j], q.tr[j + 3], f), lerp(q.tr[j + 1], q.tr[j + 4], f), lerp(q.tr[j + 2], q.tr[j + 5], f)); S3.cloud.setMatrixAt(i, m); }
  S3.cloud.instanceMatrix.needsUpdate = true; if (!left) { L.fly = null; S3.cloud.visible = false; $('bLab').disabled = false; $('bLab').textContent = 'もう1000本 なげる（地図がこくなる）'; S.ready = 1; hud(); panel(); }
}
// ばらつき sd（速さの割合）と 角度のばらつき K.SDA のとき、角度ごとの入る割合
function labP(sd) { const L = S.lab, out = []; for (let a = 0; a < 19; a++) { let s = 0, w = 0; for (let i = -4; i <= 4; i++) { const de = i * .5 * K.SDA, wa = Math.exp(-i * i / 8), e2 = clamp(AN0 + a * 2 + de, AN0, AN1), a2 = Math.min(17, Math.floor((e2 - AN0) / 2)), f = (e2 - AN0) / 2 - a2, v2 = lerp(L.vb[a2], L.vb[a2 + 1], f); for (let j = -10; j <= 10; j++) { const u = j * .3, wv = Math.exp(-u * u / 2), rt = L.vb[a] * (1 + u * sd) / v2 - 1, g = (q => { const x = rt / .005 + 24, k = Math.floor(x); if (k < 0 || k > 47) return 0; return lerp(L.prof[q * 49 + k], L.prof[q * 49 + k + 1], x - k); }); s += wa * wv * lerp(g(a2), g(a2 + 1), f); w += wa * wv; } } out.push(s / w); } return out; }
function labBest() { const L = S.lab; if (L.pi < 19 * 49) return; L.P = labP(S.labO.sd); let k = 0; const sm3 = L.P.map((v, i) => (v + (L.P[i - 1] ?? v) + (L.P[i + 1] ?? v)) / 3); k = 2; sm3.forEach((v, i) => { if (i > 1 && i < 17 && v > sm3[k]) k = i; }); L.bk = k; L.W = Array.from({ length: 19 }, (_, a) => { let s = 0; for (let k2 = 0; k2 < 49; k2++) s += L.prof[a * 49 + k2]; return s * .5; });
  $('labTxt').innerHTML = `強さのばらつきが <b>${(S.labO.sd * 100).toFixed(1)}%</b> の人なら、いちばん入りやすい角度は <b>およそ ${AN0 + k * 2}°</b>（入る割合 ${Math.round(L.P[k] * 100)}%）。速さは <b>${L.vb[k].toFixed(2)} m/秒</b>（時速${Math.round(L.vb[k] * 3.6)}km）。`; }

// ---------- 平らな図 ----------
function fit2(c) { const w = c.clientWidth || 320, h = c.clientHeight || 200, d = Math.min(2, devicePixelRatio || 1), W = Math.round(w * d), H = Math.round(h * d); if (c.width !== W || c.height !== H) { c.width = W; c.height = H; } const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); x.clearRect(0, 0, w, h); return [x, w, h]; }
const FN = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif', DC = { swish: '#0b7a55', bank: '#0b7a55', rimin: '#0b7a55', swirl: '#0b7a55' };
const tx = (c, s, x, y, z, col, al, w) => { c.font = `${w || 700} ${z}px ${FN}`; c.textAlign = al || 'left'; c.textBaseline = 'middle'; c.fillStyle = col; c.fillText(s, x, y); };
function ramp(p) { const a = [[27, 38, 59], [90, 45, 70], [196, 74, 34], [255, 154, 46], [255, 240, 170]], q = clamp(p, 0, 1) * 4, i = Math.min(3, Math.floor(q)), f = q - i; return `rgb(${a[i].map((v, k) => Math.round(lerp(v, a[i + 1][k], f))).join(',')})`; }
function drawMap() {
  const [c, w, h] = fit2($('cvMap')), L = S.lab, x0 = 44, x1 = w - 10, y0 = 12, y1 = h - 38, X = e => x0 + (e - AN0) / (AN1 - AN0) * (x1 - x0), Y = v => y1 - (v - L.v0) / (L.v1 - L.v0) * (y1 - y0);
  c.fillStyle = '#e9e4da'; c.fillRect(x0, y0, x1 - x0, y1 - y0); const cw = (x1 - x0) / NC, ch = (y1 - y0) / NR; for (let i = 0; i < NC * NR; i++) if (L.cell[i]) { c.fillStyle = ramp(L.hitc[i] / L.cell[i]); c.fillRect(x0 + (i % NC) * cw, y1 - (Math.floor(i / NC) + 1) * ch, cw + .5, ch + .5); }
  if (!L.n) tx(c, '「1000本なげる」で 色がつきます', (x0 + x1) / 2, (y0 + y1) / 2, 13, '#5b5348', 'center', 800);
  c.save(); c.beginPath(); c.rect(x0, y0, x1 - x0, y1 - y0); c.clip(); c.strokeStyle = L.n ? 'rgba(255,255,255,.85)' : '#8a8072'; c.setLineDash([5, 4]); c.lineWidth = 1.6; c.beginPath(); L.vb.forEach((v, i) => { const e = AN0 + i * 2; i ? c.lineTo(X(e), Y(v)) : c.moveTo(X(e), Y(v)); }); c.stroke(); c.setLineDash([]);
  SV.log.slice(-40).forEach((d, i) => { const ok = !!DC[d.k], j = ((i * 7) % 5 - 2) * 2.2; c.beginPath(); c.arc(X(clamp(d.el, AN0, AN1)) + j, Y(labV(d.el) * (1 + d.q)), 4.2, 0, TAU); c.fillStyle = ok ? '#35e0a0' : '#ffffff'; c.fill(); c.lineWidth = 1.6; c.strokeStyle = '#111'; c.stroke(); }); c.restore();
  for (let e = 40; e <= 70; e += 10) { tx(c, e + '°', X(e), y1 + 12, 11.5, '#4a443b', 'center'); c.fillStyle = '#4a443b'; c.fillRect(X(e), y1, 1, 4); } const st = (L.v1 - L.v0) > 2.4 ? 1 : .5; for (let v = Math.ceil(L.v0 / st) * st; v <= L.v1; v += st) tx(c, v.toFixed(1), x0 - 6, Y(v), 11.5, '#4a443b', 'right');
  tx(c, 'なげ上げる角度 →', x1, h - 9, 11.5, '#4a443b', 'right'); c.save(); c.translate(9, (y0 + y1) / 2); c.rotate(-Math.PI / 2); tx(c, '速さ（m/秒）→', 0, 0, 11.5, '#4a443b', 'center'); c.restore();
}
function drawProf() {
  const [c, w, h] = fit2($('cvProf')), L = S.lab, x0 = 40, x1 = w - 12, y0 = 22, y1 = h - 34; if (!L.P) { tx(c, '計算しています…', w / 2, h / 2, 13, '#5b5348', 'center'); return; }
  const mx = Math.max(.2, Math.ceil(Math.max(...L.P) * 5) / 5), X = i => x0 + (i - 1.5) / 15 * (x1 - x0), Y = p => y1 - p / mx * (y1 - y0); c.strokeStyle = '#ddd5c7'; c.lineWidth = 1; for (let p = 0; p <= mx + .001; p += .2) { c.beginPath(); c.moveTo(x0, Y(p)); c.lineTo(x1, Y(p)); c.stroke(); tx(c, Math.round(p * 100) + '%', x0 - 6, Y(p), 11, '#5b5348', 'right'); }
  L.P.forEach((p, i) => { if (i < 2 || i > 16) return; const bw = (x1 - x0) / 15 - 3; c.fillStyle = i === L.bk ? '#e8590c' : '#d9b38c'; c.beginPath(); c.roundRect ? c.roundRect(X(i) - bw / 2, Y(p), bw, y1 - Y(p), [3, 3, 0, 0]) : c.rect(X(i) - bw / 2, Y(p), bw, y1 - Y(p)); c.fill(); if (i % 3 === 2) tx(c, AN0 + i * 2 + '°', X(i), y1 + 11, 11, '#5b5348', 'center'); });
  tx(c, `ここ！ ${AN0 + L.bk * 2}°`, clamp(X(L.bk), 60, w - 50), Y(L.P[L.bk]) - 10, 12.5, '#b53d00', 'center', 800); tx(c, 'なげ上げる角度 →', x1, h - 8, 11, '#5b5348', 'right');
}
function drawTop() {      // 着地点を真上から
  const cv = $('cvTop'); if (!cv.clientWidth) return; const [c, w, h] = fit2(cv), C = S.C, a = S.session.length ? S.session : SV.log.slice(-30), k = Math.min(w / 1.9, h / 1.35), X = s => w / 2 + s * k, Y = f => h * .47 - f * k;
  const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#d9a469'); g.addColorStop(1, '#c48a4e'); c.fillStyle = g; c.fillRect(0, 0, w, h); c.strokeStyle = 'rgba(80,42,12,.22)'; for (let x = 6; x < w; x += 15) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h); c.stroke(); }
  c.fillStyle = 'rgba(50,25,5,.22)'; c.beginPath(); c.arc(X(0) + 6, Y(0) + 8, C.RC * k, 0, TAU); c.arc(X(0) + 6, Y(0) + 8, C.ri * k * .93, 0, TAU, true); c.fill('evenodd'); const by = Y(-C.bz); c.fillStyle = 'rgba(50,25,5,.2)'; c.fillRect(X(-.9) + 5, by - 3, 1.8 * k, 10); c.fillStyle = '#fff'; c.fillRect(X(-.9), by - 7, 1.8 * k, 7); c.fillStyle = '#1d3a5c'; c.fillRect(X(-.9), by - 9, 1.8 * k, 3); c.fillStyle = '#f0531c'; c.fillRect(X(-.06), by, .12 * k, (-C.bz - C.RC) * k);
  c.strokeStyle = '#f0531c'; c.lineWidth = Math.max(3, .018 * k * 1.4); c.beginPath(); c.arc(X(0), Y(0), C.RC * k, 0, TAU); c.stroke(); c.fillStyle = 'rgba(255,255,255,.28)'; c.beginPath(); c.arc(X(0), Y(0), C.ri * k, 0, TAU); c.fill(); c.strokeStyle = 'rgba(90,40,10,.6)'; c.lineWidth = 1.2; c.setLineDash([3, 3]); c.beginPath(); c.arc(X(0), Y(0), Math.max(2, (C.ri - C.rb) * k), 0, TAU); c.stroke(); c.setLineDash([]);
  a.forEach((d, i) => { if (d.k === 'block') return; const ok = !!DC[d.k], x = clamp(X(d.s), 7, w - 7), y = clamp(Y(d.f + K.AIM), 7, h - 24); c.globalAlpha = .55 + .45 * (i + 1) / a.length; c.fillStyle = ok ? '#0fa36b' : '#fff'; c.strokeStyle = ok ? '#04432c' : '#7a2a12'; c.lineWidth = 2; c.beginPath(); c.arc(x, y, i === a.length - 1 ? 7 : 5, 0, TAU); c.fill(); c.stroke(); if (!ok) { c.beginPath(); c.moveTo(x - 2.5, y - 2.5); c.lineTo(x + 2.5, y + 2.5); c.moveTo(x + 2.5, y - 2.5); c.lineTo(x - 2.5, y + 2.5); c.stroke(); } }); c.globalAlpha = 1;
  const A = advice(a); if (A.n >= 5) { const x = X(clamp(A.s, -.8, .8)), y = Y(clamp(A.f, -.5, .5) + K.AIM); c.strokeStyle = '#102a43'; c.lineWidth = 3; c.beginPath(); c.moveTo(x - 9, y); c.lineTo(x + 9, y); c.moveTo(x, y - 9); c.lineTo(x, y + 9); c.stroke(); } c.fillStyle = 'rgba(30,15,4,.72)'; c.fillRect(0, h - 20, w, 20); tx(c, '●', 8, h - 10, 12, '#35e0a0'); tx(c, '入った　× 外れた　＋ 平均', 21, h - 10, 11.5, '#fff'); tx(c, '↓ あなた', w - 8, h - 10, 11.5, '#fff', 'right'); $('topTxt').textContent = a.length ? A.t : 'なげると、ボールがリングの高さを通った場所が、ここに点でのこります。';
}
function drawEye() {      // ボールから見たリング
  const cv = $('cvEye'); if (!cv.clientWidth) return; const [c, w, h] = fit2(cv), C = CS[$('eyeB').value === '5' ? 'mini' : 'std'], th = +$('eyeR').value, s = Math.sin(rad(th)), k = Math.min((w * .56) / .6, h * .72 / .56), cx = w * .3, cy = h * .5, R = C.ri * k, rb = C.rb * k, need = deg(Math.asin(C.rb / C.ri));
  const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#24445c'); g.addColorStop(1, '#12283a'); c.fillStyle = g; c.fillRect(0, 0, w, h); const k2 = Math.min(k, (w * .27) / C.ri, h * .43 / C.ri); const RR = C.ri * k2, rr = C.rb * k2;
  c.fillStyle = 'rgba(255,255,255,.1)'; c.beginPath(); c.ellipse(cx, cy, RR, Math.max(1, RR * s), 0, 0, TAU); c.fill(); c.lineWidth = Math.max(4, C.rt * 2 * k2); c.strokeStyle = '#a83508'; c.beginPath(); c.ellipse(cx, cy, RR, Math.max(1, RR * s), 0, Math.PI, TAU); c.stroke();
  const ok = th >= need, bg = c.createRadialGradient(cx - rr * .35, cy - rr * .4, rr * .1, cx, cy, rr); bg.addColorStop(0, '#ffb066'); bg.addColorStop(.7, '#db6a22'); bg.addColorStop(1, '#8a3a0c'); c.fillStyle = bg; c.beginPath(); c.arc(cx, cy, rr, 0, TAU); c.fill(); c.strokeStyle = '#2a1408'; c.lineWidth = 1.6; c.beginPath(); c.moveTo(cx - rr, cy); c.lineTo(cx + rr, cy); c.moveTo(cx, cy - rr); c.lineTo(cx, cy + rr); c.stroke(); c.beginPath(); c.ellipse(cx - rr, cy, rr * .55, rr * .8, 0, -1.25, 1.25); c.stroke(); c.beginPath(); c.ellipse(cx + rr, cy, rr * .55, rr * .8, 0, Math.PI - 1.25, Math.PI + 1.25); c.stroke();
  c.lineWidth = Math.max(4, C.rt * 2 * k2); c.strokeStyle = ok ? '#ff6a2a' : '#ff3b3b'; c.beginPath(); c.ellipse(cx, cy, RR, Math.max(1, RR * s), 0, 0, Math.PI); c.stroke();
  const L = C.ri * 200 * s, x = w * .61, fs = w < 380 ? 12 : 14; tx(c, `見えるはば（たて）`, x, h * .2, fs - 1, '#cfe0ec'); tx(c, `${L.toFixed(1)} cm`, x, h * .33, fs + 8, '#fff', 'left', 900); tx(c, `ボールは ${(C.rb * 200).toFixed(1)} cm`, x, h * .47, fs - 1, '#ffd9b0'); const gp = L - C.rb * 200; tx(c, gp > 0 ? `すきま ${gp.toFixed(1)} cm` : `${(-gp).toFixed(1)} cm たりない`, x, h * .63, fs + 2, gp > 0 ? '#7ff0b8' : '#ff9c9c', 'left', 900); tx(c, gp > 0 ? 'さわらずに通れる' : 'かならずリングに当たる', x, h * .77, fs - 1, '#cfe0ec');
  $('eyeV').textContent = th + '°';
}
function panel() { if (QUIET) return; drawTop(); if (S.lab && S.mode === 'lab') { S.lab.dirty = false; drawMap(); drawProf(); } }

// ---------- カメラと絵 ----------
const camP = {}; let sW = 0, sH = 0, slowF = 0, frN = 0, frT = 0, RES = 1;
function size() { const w = $('bsMain').clientWidth, h = $('bsMain').clientHeight; if (!w || (w === sW && h === sH)) return; sW = w; sH = h; const d = Math.min(w < 700 ? 1.75 : 1.5, devicePixelRatio || 1) * RES; S3.ren.setPixelRatio(d); S3.ren.setSize(w, h, false); S3.cam.aspect = w / h; S3.rt.setSize(Math.round(w * d * .5), Math.round(h * d * .5)); }
function camPose() {
  const C = S.C, L = S.spot.d, ux = -S.spot.x / L, uz = -S.spot.z / L, asp = sW / sH, fov = asp < 1.1 ? 42 : 38, back = 2.35, want = fov * .5, tgt = C.hy + .1;
  let a = C.hr, b = C.hr + 4; for (let i = 0; i < 20; i++) { const y = (a + b) / 2, t = deg(Math.atan((y - C.hr) / back) + Math.atan((tgt - y) / (L + back))); if (t < want) a = y; else b = y; } const y = a, off = S.mode === 'duel' ? .42 : 0;
  const pos = [S.spot.x - ux * back + uz * off, y, S.spot.z - uz * back - ux * off], el = Math.atan((tgt - y) / (L + back)), pt = el - rad(fov * .2), yaw = Math.atan2(-pos[0], -pos[2]);
  return { pos, dir: [Math.sin(yaw) * Math.cos(pt), Math.sin(pt), Math.cos(yaw) * Math.cos(pt)], fov };
}
function draw(dt) {
  size(); const C = S.C, cam = S3.cam, A = camPose(), sm = 1 - Math.exp(-dt * 9);
  if (!camP.pos) { camP.pos = A.pos.slice(); camP.dir = A.dir.slice(); camP.fov = A.fov; } for (let i = 0; i < 3; i++) { camP.pos[i] += (A.pos[i] - camP.pos[i]) * sm; camP.dir[i] += (A.dir[i] - camP.dir[i]) * sm; } camP.fov += (A.fov - camP.fov) * sm;
  // 飛んでいる間は、ゴールへ寄る
  const b = S.last && S.balls.includes(S.last) ? S.last : null, fl = b && S.ready < .5 && S.wait > .12; let kT = 0; if (fl) kT = clamp((b.t - .15) / Math.max(.4, (b.l ? b.l.t : 1) * .8), 0, 1) * (RM ? .4 : .8); const labF = S.lab && S.mode === 'lab' && S.lab.fly; if (labF) kT = 0;
  S.camK += (kT - S.camK) * (1 - Math.exp(-dt * (kT > S.camK ? 5 : 8))); const k = S.camK * S.camK * (3 - 2 * S.camK), L = Math.hypot(S.spot.x, S.spot.z), ux = -S.spot.x / L, uz = -S.spot.z / L, r = 2.35;
  const hp = [-ux * r + uz * .5, C.hy + .42, -uz * r - ux * .5], p = camP.pos.map((v, i) => lerp(v, hp[i], k)); p[1] += Math.sin(k * Math.PI) * .25; const td = [-p[0], C.hy - .12 - p[1], -p[2]], tl = Math.hypot(...td), d = camP.dir.map((v, i) => lerp(v, td[i] / tl, k)); if (p[2] < C.bz + .5 && Math.abs(p[0]) < 1.5) p[2] = C.bz + .5;
  S.labK = (S.labK || 0) + ((labF ? 1 : 0) - (S.labK || 0)) * (1 - Math.exp(-dt * 3.5)); if (S.labK > .002) { const q = S.labK, D = S.spot.d, n = asp1() < 1.1 ? 1.75 : 1.15, sp = [D * .62 * n + 2.4, 3.3, D * .55 + D * .32 * n], tg = [0, 3.1, D * .42]; const m = sp.map((v, i) => lerp(p[i], v, q)), e = tg.map((v, i) => v - m[i]), el = Math.hypot(...e); for (let i = 0; i < 3; i++) { p[i] = m[i]; d[i] = lerp(d[i], e[i] / el, q); } }
  const sh = S.shake > 0 ? S.shake * .05 : 0; cam.position.set(p[0] + Math.sin(S.T * 71) * sh, p[1] + Math.cos(S.T * 63) * sh, p[2]); cam.lookAt(p[0] + d[0], p[1] + d[1], p[2] + d[2]); cam.fov = lerp(lerp(camP.fov, 46, k), asp1() < 1.1 ? 62 : 46, S.labK > .002 ? S.labK : 0); cam.updateProjectionMatrix();
  // ボール
  S3.pool.forEach((m, i) => { const q = S.balls[i]; m.visible = !!q; if (!q) return; m.position.set(q.x, q.y, q.z); if (q.Q) m.quaternion.copy(q.Q); const old = q.res ? clamp((3.2 - (q.t - q.tr)) / .4, 0, 1) : 1; m.scale.setScalar(C.rb * old); m.material = q.hot ? S3.hot : S3.bmat; });
  // 手に持つボール：指についてくる「ため」
  const h = S3.held, R = S.ready, g = S.drag, pw = g ? clamp(g.L / .55, 0, 1.2) : 0, dip = g ? Math.sin(Math.min(1, pw * 1.6) * Math.PI) * .07 : 0, bob = g ? 0 : Math.sin(S.T * 2.6) * .012, hy = C.hr - (1 - R) * .9 + bob - dip * .5 + pw * .03, hx = S.spot.x, hz = S.spot.z; h.visible = R > .02 && S.ph !== 'over' && !labF; h.position.set(hx, hy, hz); h.rotation.set(.3 - pw * .5, Math.atan2(ux, uz) + .4, .12); h.material = S.combo >= K.HOT ? S3.hot : S3.bmat;
  { const yaw = Math.atan2(-ux, -uz), F = V(ux, 0, uz), rt = V(-uz, 0, ux), rel = clamp(S.rel / .5, 0, 1), show = (R > .02 || S.rel < .5) && S.ph !== 'over' && !labF; S3.hands.forEach((m, i) => { const s = i ? 1 : -1; m.visible = show; const by = R > .02 ? hy : C.hr + .1 * Math.sin(rel * Math.PI) - rel * rel * 1.1, up = R > .02 ? 0 : 1; const o = V(hx, by, hz).addScaledVector(rt, s * (C.rb * (s > 0 ? .62 : .98))).addScaledVector(F, -C.rb * (s > 0 ? .92 : .2) + up * .12); o.y -= C.rb * (s > 0 ? .62 : .5); m.position.copy(o); m.rotation.order = 'YXZ'; m.rotation.set(s > 0 ? lerp(-.12, 1.15, up * Math.min(1, rel * 3)) + (g ? -.1 * pw : 0) : -.05, yaw + Math.PI + (s > 0 ? -.25 : 1.2), s > 0 ? -.12 : -.3); }); }
  // 残像
  { const m = S3.m4 || (S3.m4 = new THREE.Matrix4()); let q = null; for (const e of S.balls) if (!e.res) q = e; if (q) { q.h = q.h || []; q.h.unshift([q.x, q.y, q.z]); if (q.h.length > 26) q.h.pop(); } S3.trail.visible = !!q && !RM; if (q) { S3.trail.material.color.set(q.hot ? '#ff5a10' : '#ffd9a0'); S3.trail.material.opacity = q.hot ? .3 : .085; for (let i = 0; i < 26; i++) { const e = q.h[i + 1], s = e ? C.rb * (q.hot ? .95 : .72) * (1 - i / 26) : 0; m.makeScale(s, s, s); if (e) m.setPosition(e[0], e[1], e[2]); S3.trail.setMatrixAt(i, m); } S3.trail.instanceMatrix.needsUpdate = true; } }
  // ねらいの線
  { const gd = S.mode === 'lab' ? .5 : LV().gd, on = g && g.L > .04 && gd > 0 && R >= 1; S3.guide.visible = !!on; if (on) { const o = aimOf(g.L, g.a), q = newBall(C, S.spot.x, S.spot.z, o.v, S.el, o.yaw, C.spin), T = (land(C, S.spot.x, S.spot.z, o.v, S.el, 0) || { t: 1 }).t * gd, m = S3.m4; const C2 = Object.assign({}, C, { hy: 99, ty: 99 }); for (let i = 0; i < 24; i++) { adv(q, T / 24, C2); const s = 1 - i / 34; m.makeScale(s, s, s); m.setPosition(q.x, q.y, q.z); S3.guide.setMatrixAt(i, m); } S3.guide.instanceMatrix.needsUpdate = true; } }
  // ディフェンス
  S3.def.visible = !!S.def && S.camK < .72; if (S.def) { const D = S.def, G = S3.def, s = D.sc, lt = D.y / s, reach = 2.02, hip = Math.min(.86, Math.max(.7, lt - reach + .86)), jp = Math.max(0, lt - reach), e = Math.sin(D.t * 5) * .012; G.position.set(D.x, 0, D.z); G.rotation.y = D.yaw; G.scale.setScalar(s * (.6 + .4 * D.in)); const wy = lt - .165, f = jp > .02 ? jp * .9 : 0; pose(G, { hip: V(0, hip + jp + e, -.04), lean: .1 - jp * .2, hp: -.2, hl: V(-D.w / s, wy, .02), hr: V(D.w / s, wy, .02), fl: V(-.2, .075 + jp, .1 - f * .3), fr: V(.2, .075 + jp, -.1 - f * .5), toe: jp > .02 ? .5 : 0, palm: 0 }); }
  // 友だち
  S3.fans.forEach((G, i) => { const ph = G.userData.ph, ch = clamp(S.cheer, 0, 1), j = ch * Math.abs(Math.sin(S.T * 8 + ph)) * .1, sw = Math.sin(S.T * 1.9 + ph) * .1, w = .12 * Math.sin(S.T * 11 + ph) * ch; pose(G, { hip: V(0, .1 + j, -.05), lean: .06, hy: clamp((b ? b.x : 0) * .1 - G.position.x * .05, -.5, .5), hl: V(lerp(-.2, -.3, ch) + w, lerp(.2, 1.12, ch), lerp(.26, .06, ch)), hr: V(lerp(.2, .3, ch) + w, lerp(.2, 1.12, ch), lerp(.26, .06, ch)), fl: V(-.12, -.42 + j, .42 + sw), fr: V(.12, -.42 + j, .42 - sw), kp: V(0, 1, .6) }); });
  confDraw(dt); netDraw(); render3(); gauge();
}
const asp1 = () => sW / sH;
function burst(n) { if (RM) n = Math.round(n * .3); if (!S3.cp) return; let c = 0; for (const p of S3.cp) { if (p.on > 0) continue; if (c++ >= n) break; const a = Math.random() * TAU, v = .6 + Math.random() * 1.9; p.on = 1.6 + Math.random(); p.x = 0; p.y = S.C.hy - .1; p.z = 0; p.vx = Math.cos(a) * v; p.vy = 1 + Math.random() * 2.6; p.vz = Math.sin(a) * v; p.r = Math.random() * 6; p.w = 4 + Math.random() * 9; } }
function confDraw(dt) { const o = S3.dm || (S3.dm = new THREE.Object3D()); let any = false; S3.cp.forEach((p, i) => { if (p.on > 0) { any = true; p.on -= dt; p.vy -= 3.4 * dt; const f = Math.exp(-1.6 * dt); p.vx *= f; p.vy *= f; p.vz *= f; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.r += p.w * dt; o.position.set(p.x, p.y, p.z); o.rotation.set(p.r, p.r * .7, p.r * .3); o.scale.setScalar(Math.min(1, p.on * 3)); } else o.scale.setScalar(0); o.updateMatrix(); S3.conf.setMatrixAt(i, o.matrix); }); S3.conf.visible = any; S3.conf.instanceMatrix.needsUpdate = true; }
function gauge() {
  const G = $('bsGa'), on = S.ph !== 'over' && !(S.lab && S.lab.fly) ; G.hidden = !on; if (!on) return; const mx = .85, vs = vstar(S.el), a = S.mode === 'lab' ? .6 : LV().as, l = lOf(vs), hw = vs * .022 / a / K.V1, p = v => clamp(v / mx, 0, 1) * 100, g = S.drag, z = $('gaZ'), hide = S.mode !== 'lab' && !LV().zn; z.hidden = hide; z.style.bottom = p(l - hw) + '%'; z.style.height = p(l + hw) - p(l - hw) + '%';
  $('gaF').style.height = (g ? p(g.L) : 0) + '%'; $('gaF').className = g && Math.abs(g.L - l) < hw && !hide ? 'in' : ''; const m = $('gaM'); m.hidden = S.lastL == null || !S.last || S.last.demo; if (!m.hidden) { m.style.bottom = p(l + (S.lastL - l) / a) + '%'; }
}
let raf = 0, tp = 0, VIS = true, acc = 0;
function loop(t) {
  raf = 0; if (!VIS || document.hidden) { tp = 0; return; } raf = requestAnimationFrame(loop); const dt0 = tp ? (t - tp) / 1000 : 1 / 60; tp = t; const dt = Math.min(.05, dt0); frT += dt0; frN++;
  if (frT > 2) { const f = frN / frT; if (f < 38 && sW) { if (++slowF === 1) { RES = .8; sW = 0; } else if (slowF === 2) { S3.uK.value = 0; } else if (slowF === 3) { RES = .6; sW = 0; } } S.fps = f; frT = frN = 0; }
  const b = S.last; let sl = 1; if (!RM && b && !b.res && Math.abs(b.swirl) > 2 && S.camK > .3) sl = .55; S.slow += (sl - S.slow) * .2;
  if (S.mode === 'lab') { labCompute(7); labFly(dt); if (S.lab.dirty && (frN % 6 === 0)) { panel(); hud(); } }
  tick(dt * S.slow); acc = Math.min(.05, acc + dt * S.slow); while (acc > 1 / 120) { netStep(1 / 120, S.balls); acc -= 1 / 120; } if (popT && S.T > popT) { popT = 0; $('bsPop').className = 'bs-pop'; } draw(dt);
  if (S.mode === 'duel' && S.ph === 'play') { const c = $('hS2'); c.hidden = false; const v = Math.ceil(S.clock); if (c.textContent !== v + '秒') c.textContent = v + '秒'; c.classList.toggle('bad', v <= 3); } else $('hS2').hidden = true;
}
const wake = () => { if (!raf && VIS && !document.hidden && S3.ren) { tp = 0; raf = requestAnimationFrame(loop); } };

// ---------- 操作 ----------
function texts() { const m = S.mode; $('lvTxt').textContent = m === 'duel' ? LV().td : LV().tx;
  $('bsTip').innerHTML = { time: '<b>上へはじくとシュート。</b>はじく長さ＝強さ。' + (LV().zn ? '右のゲージの<b>緑</b>に合わせよう。' : '右のゲージの<b>白い線</b>（前の1本）を手がかりに。') + '3れんぞくで「アツアツ」、てんが2ばい！', duel: '<b>手の上をこえて決めよう。</b>手が下がったときをねらうか、アーチを高くする。ぜんぶで10本、決めるほど相手の手が高くなります。', lab: '<b>下のボタンで1000本いっきに。</b>自分でもはじいて、点が明るい所に入るか、ためしてみよう。' }[m]; }
function setMode(m) { S.mode = m; ['time', 'duel', 'lab'].forEach(k => { const b = $('m_' + k); b.classList.toggle('on', k === m); b.setAttribute('aria-pressed', k === m); }); const lab = m === 'lab'; $('labBox').hidden = !lab; $('lvRow').hidden = $('lvTxt').hidden = lab; $('bsPad').style.touchAction = 'none'; if (S3.cloud) S3.cloud.visible = false; S.def = null; $('elR').hidden = $('elR0').hidden = !lab; $('elC').hidden = lab;
  texts();
  if (lab) { S.ph = 'play'; S.balls = []; S.combo = 0; S.last = null; setRule('std'); labInit(); S.ready = 1; $('bsGo').hidden = true; $('bsOver').hidden = true; setEl(+$('elR').value); panel(); } else { S.lab = null; if (![44, 52, 58, 64].includes(S.el)) setEl(52); $('goT').textContent = m === 'time' ? '60秒チャレンジ' : '1対1 しょうぶ'; demo(); } hud(); }
function setEl(e) { S.el = e; S.vs = S.vs || {}; document.querySelectorAll('[data-el]').forEach(b => { const o = +b.dataset.el === e; b.classList.toggle('on', o); b.setAttribute('aria-pressed', o); }); $('elV').textContent = e + '°'; }
function setLv(i) { S.lv = SV.lv = i; save(); document.querySelectorAll('[data-lv]').forEach(b => { const o = +b.dataset.lv === i; b.classList.toggle('on', o); b.setAttribute('aria-pressed', o); }); texts(); if (S.mode !== 'lab') demo(); }
const pos2 = e => { const r = $('bsMain').getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top, Math.min(r.height, 480)]; };
function bind() {
  const pad = $('bsPad'); let id = null, x0 = 0, y0 = 0, H = 1;
  pad.addEventListener('pointerdown', e => { if (e.button) return; if (SND) sndOn(); id = e.pointerId; try { pad.setPointerCapture(id); } catch (_) {} [x0, y0, H] = pos2(e); if (S.ph === 'demo' && S.mode !== 'lab') { const mv = S.last && S.last.demo && S.ready < 1; start(!mv); S.last = null; S.ready = 1; } S.drag = { L: 0, a: 0 }; e.preventDefault(); });
  pad.addEventListener('pointermove', e => { if (e.pointerId !== id) return; const [x, y] = pos2(e), dy = Math.max(0, y0 - y), dx = x - x0; S.drag = { L: dy / H, a: deg(Math.atan2(dx, Math.max(dy, 30))) }; });
  const up = e => { if (e.pointerId !== id) return; id = null; const g = S.drag; S.drag = null; if (!g || e.type === 'pointercancel') return; if (g.L < .06) { if (S.ph === 'play' && S.ready >= 1) pop('上へ はじこう！', '指を上にすべらせて、はなす', 'tip'); return; } shot(g.L, g.a); };
  pad.addEventListener('pointerup', up); pad.addEventListener('pointercancel', up);
  let kd = 0; $('bsMain').parentNode.addEventListener('keydown', e => { if (e.target.tagName === 'BUTTON') return; if (e.key === ' ') { e.preventDefault(); if (e.repeat || kd) return; if (S.ph === 'demo') { start(); S.ready = 1; } kd = performance.now(); const f = () => { if (!kd) return; S.drag = { L: Math.min(.85, (performance.now() - kd) / 1500), a: 0 }; requestAnimationFrame(f); }; f(); } if (e.key === 'ArrowUp' || e.key === 'ArrowDown') { e.preventDefault(); const a = [44, 52, 58, 64], i = a.indexOf(S.el); if (S.mode !== 'lab') setEl(a[clamp(i + (e.key === 'ArrowUp' ? 1 : -1), 0, 3)]); } });
  window.addEventListener('keyup', e => { if (e.key === ' ' && kd) { kd = 0; const g = S.drag; S.drag = null; if (g && g.L > .05) shot(g.L, 0); } });
  ['time', 'duel', 'lab'].forEach(k => $('m_' + k).onclick = () => setMode(k)); document.querySelectorAll('[data-el]').forEach(b => b.onclick = () => setEl(+b.dataset.el)); document.querySelectorAll('[data-lv]').forEach(b => b.onclick = () => setLv(+b.dataset.lv));
  $('elR').oninput = () => setEl(+$('elR').value); $('bsGo').onclick = () => start(); $('bAgain').onclick = () => start(); $('bNext').onclick = () => { setLv((S.lv + 1) % 3); };
  $('bSnd').onclick = () => { SND = !SND; if (SND) sndOn(); $('bSnd').textContent = SND ? '🔊' : '🔇'; $('bSnd').setAttribute('aria-pressed', SND); $('bSnd').setAttribute('aria-label', SND ? '音を消す' : '音を出す'); };
  $('bLab').onclick = () => { labThrow(); $('bsWrap').scrollIntoView({ block: 'center', behavior: RM ? 'auto' : 'smooth' }); }; const lo = () => { S.balls = []; if (S3.cloud) S3.cloud.visible = false; $('bLab').disabled = false; $('bLab').textContent = '🏀 1000本 いっきに なげる'; labInit(); panel(); };
  document.querySelectorAll('[data-ld]').forEach(b => b.onclick = () => { document.querySelectorAll('[data-ld]').forEach(q => q.classList.toggle('on', q === b)); S.labO.d = +b.dataset.ld; lo(); }); $('lSp').oninput = () => { $('lSpV').textContent = (+$('lSp').value).toFixed(1) + ' 回/秒'; }; $('lSp').onchange = () => { S.labO.sp = +$('lSp').value; lo(); }; $('lH').oninput = () => { $('lHV').textContent = (+$('lH').value).toFixed(2) + ' m'; }; $('lH').onchange = () => { S.labO.h = +$('lH').value; lo(); };
  $('lAir').onclick = () => { S.labO.air = !S.labO.air; $('lAir').classList.toggle('on', S.labO.air); $('lAir').setAttribute('aria-pressed', S.labO.air); $('lAir').textContent = S.labO.air ? '空気の抵抗 あり' : '空気の抵抗 なし'; lo(); };
  $('lSd').oninput = () => { S.labO.sd = +$('lSd').value / 100; $('lSdV').textContent = (+$('lSd').value).toFixed(1) + '%'; labBest(); panel(); }; $('lMe').onclick = () => { const a = advice(SV.log); if (a.n < 5) { $('labTxt').textContent = a.t; return; } $('lSd').value = clamp(a.sd * 100, .5, 6).toFixed(1); $('lSd').oninput(); };
  $('eyeR').oninput = drawEye; $('eyeB').onchange = drawEye; $('eyeL').onclick = () => { if (S.last && S.last.l) { $('eyeR').value = Math.round(clamp(S.last.l.ang, 15, 90)); drawEye(); } };
  $('bClr').onclick = () => { SV.log = []; S.session = []; save(); panel(); }; $('copyBtn').onclick = () => { const t = shareText() + '\n' + location.href; const ok = () => { $('copyBtn').textContent = 'コピーしました'; setTimeout(() => $('copyBtn').textContent = '結果をコピー', 1600); }; if (navigator.clipboard) navigator.clipboard.writeText(t).then(ok, () => {}); }; $('shareBtn').addEventListener('click', () => { window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText()) + '&url=' + encodeURIComponent(location.href.split('#')[0]), '_blank', 'noopener'); });
  setInterval(() => { if (S.mode !== 'lab' || !S.lab || raf || document.hidden || !S3.cloud) return; if (!S.lab.fly && S.lab.pi >= 19 * 49 && !S.lab.dirty) return; labCompute(12); labFly(.05); if (S.lab.dirty) { panel(); hud(); } }, 50);   // 画面の外でも、計算と地図は進める
  window.addEventListener('resize', () => { panel(); drawEye(); }); document.addEventListener('visibilitychange', wake); if ('IntersectionObserver' in window) new IntersectionObserver(e => { VIS = e[0].isIntersecting; wake(); }, { rootMargin: '60px' }).observe($('bsWrap'));
}
function shareText() { const r = S.res, l = ['やさしい', 'ふつう', 'むずかしい'][S.lv]; if (S.lab && S.lab.P) return `バスケのシュート1000本を計算！ ばらつき${(S.labO.sd * 100).toFixed(1)}%なら、いちばん入りやすい角度は およそ${AN0 + S.lab.bk * 2}°でした。`; if (r) return S.mode === 'time' ? `バスケ60秒チャレンジ（${l}）で ${r.v}てん ${'★'.repeat(r.st)}！ スウィッシュ${S.sw}本・最高${S.maxCombo}れんぞく。` : `バスケ1対1（${l}）で ディフェンスの上から ${r.v}本きめた！ ${'★'.repeat(r.st)}`; return '指ではじいてシュート！ バスケ シュート シミュレーター'; }

// 自動プレイ（確かめるため）：手のぶれ px と 度 を入れて、同じ計算で最後まで遊ぶ
function bot(mode, lv, px, ad, seed) {
  QUIET = true; const keep = { S: Object.assign({}, S), RG }; const sv = JSON.stringify(SV); RG = rng(seed || 1); S.mode = mode; S.lv = lv; S.el = 52; S.lab = null; const R = rng((seed || 1) * 977); S.C = CS[LV().rule]; const br = S.C; start(); let hold = .7, g = 0, bias = gauss(R) * px * .5;
  while (S.ph !== 'over' && g++ < 60000) { tick(1 / 60); if (S.ph === 'over') break; if (S.ready >= 1 && S.endT <= 0) { hold -= 1 / 60; let go = hold <= 0; if (mode === 'duel' && go) { const D = S.def, need = el => { const v = vstar(el), x = D.gap, c = Math.cos(rad(el)); return S.C.hr + x * Math.tan(rad(el)) - K.G * x * x / (2 * v * v * c * c) - S.C.rb; }; const y2 = lerp(D.lo, D.hi, (q => q * q * (3 - 2 * q))(.5 - .5 * Math.cos(TAU * (D.t + .25) / D.T))); S.el = 52; for (const e of [52, 58, 64]) { S.el = e; if (need(e) > y2 + .06) break; } go = need(S.el) > y2 + .06 || S.clock < 1; } if (go) { const m = lOf(vstar(S.el)); shot(m + (gauss(R) * px + bias) / 440, gauss(R) * ad); bias *= .8; hold = .75 + R() * .3; } } }
  const o = { score: S.score, made: S.made, shots: S.shots, star: S.star, sw: S.sw, combo: S.maxCombo, cnt: S.cnt, life: S.life }; Object.assign(S, keep.S); RG = keep.RG; SV = JSON.parse(sv); QUIET = false; return o;
}
function table(rule, d, els) { const C = CS[rule]; d = d || C.ft; return (els || [40, 44, 48, 52, 56, 60, 64, 68]).map(el => { const v = best(C, 0, d, el), l = land(C, 0, d, v, el); let a = 0, s = 0; for (let k = -80; k <= 80; k++) { const b = shoot(C, 0, d, v * (1 + k * .001), el, 0); if (b.res === 'in') a++; if (kind(b) === 'swish') s++; } return { el, v: +v.toFixed(2), ang: +l.ang.toFixed(1), top: +l.top.toFixed(2), t: +l.t.toFixed(2), wid: +(a * .1).toFixed(1), sw: +(s * .1).toFixed(1) }; }); }
window.__t = { S, K, CS, SV, best, land, shoot, kind, table, bot, setMode, setLv, setEl, start, shot, lOf, vstar, labThrow, labP, finish: () => { S.left = 0; finish(); }, get fps() { return S.fps; }, S3, cam: camP };

async function main() {
  setLv(S.lv); bind(); setEl(52); drawEye();
  try { THREE = await import('../../assets/three/three.module.js'); initScene($('bsMain')); buildHoop(S.C); } catch (e) { $('bsLoad').textContent = 'この端末では3Dの画面が使えません（下の図と解説は読めます）'; console.warn(e); return; }
  $('bsLoad').remove(); setMode(S.mode); drawTop(); wake();
}
S.C = CS[LV().rule]; main();
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    og_t = OG_T.replace("\n", "")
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
    js = JS.replace("__CONST__", json.dumps(K, ensure_ascii=False))
    body = (BODY.replace("__ARC__", arc_btn(44, "ひくい 44°") + arc_btn(52, "ふつう 52°") + arc_btn(58, "高い 58°") + arc_btn(64, "ふんわり 64°")))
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
{STAGE}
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
    <h1>{H1}</h1>
    <p class="bs-req"><b>💌 リクエストから生まれました</b>{"".join(f"<q>{esc(r)}</q>" for r in REQS)}</p>
    <p class="lead">{esc(LEAD)}</p>
  </div>
{body}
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

<script type="module">{js}</script>
<script src="../../assets/share-counter.js?v=4"></script>
<script>ShareCounter.initSim({{ simId:'{SLUG}', badgeEl:document.getElementById('shareCount'), shareBtnIds:['shareBtn'] }});</script>
<script src="../../assets/lang-toggle.js?v=4"></script>
</body>
</html>
"""


if __name__ == "__main__":
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out)
