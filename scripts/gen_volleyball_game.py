# -*- coding: utf-8 -*-
"""バレーボールゲーム（2026-12-22・リクエスト「バレー作って」）
   sims/volleyball-game/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_volleyball_game.py
   ①ゲーム：横から見たコートで、レシーブ→トス→スパイクを「場所」と「タイミング」でつなぐ。1チーム2人。CPU 3段階・2人対戦・5点/15点。
   ②実験：打つ高さ h・ネットまで d・速さ v から、ネットをこえてコートに入る角度のはんい（入る窓）を計算。
   ゲームのスパイクも、同じ式の「窓」の中から角度をえらび、タイミングのずれの分だけ角度がぶれる。
   出どころのある数字は SRC、このページで決めた設定（めやす）は K。ボールは空気のていこう・回転の力なしの放物運動。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "volleyball-game"
NAME = "バレーボールゲーム"
CAT = "あそぶ・実験"
REQ = "バレー作って"   # 読者のリクエスト（原文のまま）
TITLE = "バレーボールゲーム｜レシーブ・トス・スパイクをつないで長いラリー！2人対戦OK＆打点10cmのちがいを実験｜シミュラボ"
DESC = ("レシーブ→トス→スパイクを、場所とタイミングでつなぐ無料のバレーボールゲーム。助走してジャンプし、強打・フェイント・コースを打ち分けます。"
        "CPUは3段階、同じ画面で2人対戦もOK。実験では、打つ高さが10cm上がると、ネットをこえてコートに入る角度がどれだけ広がるかを計算。コート・ネットの高さ・ボールの公式ルールも出典つきで解説。")
OG_T = "バレーボール\nゲーム"
OG_D = "レシーブ→トス→スパイク！ ラリーが続くほど会場がもり上がる。打つ高さが10cm上がると、入る角度の窓はどれだけ広がる？"
H1 = "バレーボール<br>ゲーム"

# 出どころのある数字（REFS の資料を開いて確かめたもの）
SRC = dict(
    NET_M=2.43, NET_W=2.24, HALF=9.0, COURT_L=18, COURT_W=9, ATT=3,   # 日本バレーボール協会 6人制競技規則 2026年度版 規則1・2／FIVB 2025-2028
    BC=(65, 67), BW=(260, 280),                                      # 同 規則3：ボールの円周（cm）・重さ（g）
    NET_K=2.00, HALF_K=8.0, ATT_K=2.7, BCK=(62, 64), BWK=(200, 220),  # 同 付録(2) 小学生バレーボール競技規則 第1条
    SPIKE_H=290.2, SPIKE_V=26.16, SPIKE_JV=3.47, SPIKE_N=11,          # Hu, Chen, Huang (2005) ISBS：高校生男子11人の平均
)
# このページで決めた設定（めやす）
K = dict(
    G=9.8, R=0.105, RK=0.100,        # 重力（m/s2）・計算で使うボールの半径（m）＝円周 66cm・63cm から
    BD=0.165,                        # 絵のボールの半径（見やすいように大きめ）
    HITY=2.90, JS=3.55, JB=3.20,     # ねらう打点（m）・スパイク／ブロックのとび出す速さ（m/s）
    W=[0.07, 0.15, 0.27],            # 判定のはば（秒）
    SPK=[16, 14, 12], SIG=[0.8, 2.0, 3.6], WMIN=2.0,   # 強打の速さ（m/s）・角度のぶれ（度）・窓がこれより小さいと山なりで返す
    FS=1.6, WOB=9, COV=0.75,                 # ゆれるサーブの強さ・ブロックの手に当たる割合
    LV=[dict(nm="やさしい", sp=0.72, wf=1.7, hold=0.5, **{"as": 1}, near=9, help=1.3, hd=1.0, hs=0.5, sk=1.0),
        dict(nm="ふつう", sp=0.86, wf=1.25, hold=0.2, **{"as": 0}, near=0.7, help=0.8, hd=1.2, hs=0.8, sk=1.08),
        dict(nm="むずかしい", sp=1.0, wf=1.0, hold=0.05, **{"as": 0}, near=0.3, help=0.55, hd=1.5, hs=1.0, sk=1.18)],
    AI=[dict(sg=0.25, re=0.5, run=3.5, blk=0.15, smart=0.1, quick=0.05, hr=1.0),
        dict(sg=0.135, re=0.25, run=4.4, blk=0.5, smart=0.55, quick=0.2, hr=2.2),
        dict(sg=0.10, re=0.14, run=4.75, blk=0.8, smart=0.85, quick=0.35, hr=3.3)],
    L=dict(h=2.90, v=26, d=1.0, up=10, hk=2.40, vk=14),
)


def win(h, v, d, net, half, r):
    """JS の win() と同じ：ネットをこえてコートに入る角度のはんい（度）"""
    k = K["G"] / (2 * v * v)

    def low(X, drop):
        q = X * X - 4 * k * X * X * (k * X * X - drop)
        return None if q < 0 else math.degrees(math.atan((X - math.sqrt(q)) / (2 * k * X * X)))
    lo, hi = low(d, h - net - r), low(d + half, h - r)
    hi = 45 if hi is None else hi
    return (lo, hi, 0.0) if lo is None else (lo, hi, max(0.0, hi - lo))


def wm(h, v=None, net=None): return win(h, v or K["L"]["v"], K["L"]["d"], net or SRC["NET_M"], SRC["HALF"], K["R"])
def wk(h, v=None): return win(h, v or K["L"]["vk"], K["L"]["d"], SRC["NET_K"], SRC["HALF_K"], K["RK"])


W0, W1 = wm(2.90), wm(3.00)
HZ = next(h / 100 for h in range(200, 400) if wm(h / 100)[2] > 0)   # 窓が開きはじめる高さ


def win_table():
    rows, prev = "", None
    for h in (2.6, 2.7, 2.8, 2.9, 3.0, 3.1, 3.2):
        a, b = wm(h), wm(h, 16)
        cell = lambda w: f"{w[2]:.1f}°" if w[2] > 0 else "0°"
        diff = "—" if prev is None else f"＋{a[2] - prev:.1f}°"
        rows += f"<tr><td>{h:.1f} m</td><td>{cell(a)}</td><td>{diff}</td><td>{cell(b)}</td></tr>"
        prev = a[2]
    return ('<div class="tbl-scroll"><table><thead><tr><th>打つ高さ</th><th>秒速26mの強打の窓</th><th>10cm低いときとの差</th><th>秒速16mの窓</th></tr></thead><tbody>' + rows + "</tbody></table></div>")


def rule_table():
    rows = [("コートの大きさ", "18 × 9 m（片側 9 × 9 m）", "16 × 8 m（片側 8 × 8 m）"),
            ("ネットの高さ", "男子 2.43 m・女子 2.24 m", "2.00 m"),
            ("アタックライン", "センターラインの中心から 3 m", "センターラインの中心から 2.7 m"),
            ("ボールの円周", "65〜67 cm", "62〜64 cm"), ("ボールの重さ", "260〜280 g", "200〜220 g")]
    return ('<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>6人制（公式）</th><th>小学生</th></tr></thead><tbody>' + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table></div>")


def const_table():
    lv = K["LV"]
    rows = [("コート・ネットの高さ", "片側 9 m・2.43 m（男子）", "公式ルール"),
            ("実験のはじめの打点・速さ", "2.90 m・秒速 26 m", "高校生の実測（290.2 cm・26.16 m/秒）から"),
            ("実験のネットまでのきょり", f"{K['L']['d']:.1f} m", "設定（めやす）"),
            ("ゲームの強打の速さ", "秒速 " + "・".join(str(v) for v in K["SPK"]) + " m（ぴったり・いいね・おしい）", "設定（本物よりおそい）"),
            ("タイミングのずれと、角度のぶれ", "・".join(f"{v}°" for v in K["SIG"]) + "（ぴったり・いいね・おしい。ばらつきの大きさ）", "設定（めやす）"),
            ("判定のはば（むずかしい）", "・".join(f"{v * 1000:.0f}" for v in K["W"]) + " ミリ秒", "設定（めやす）"),
            ("判定のはばの倍率", f"やさしい {lv[0]['wf']} 倍・ふつう {lv[1]['wf']} 倍・むずかしい {lv[2]['wf']} 倍", "設定（めやす）"),
            ("ゲームの時間の進み方", f"やさしい {lv[0]['sp']} 倍・ふつう {lv[1]['sp']} 倍・むずかしい {lv[2]['sp']} 倍", "設定（めやす）"),
            ("スパイクで とび出す速さ", f"秒速 {K['JS']} m", f"高校生の実測 {SRC['SPIKE_JV']} m/秒 を参考にした設定"),
            ("ブロックの手に当たる割合", f"{K['COV'] * 100:.0f}%（手の高さが合ったとき）", "設定（めやす）"),
            ("1チームの人数", "2人", "設定（本物の6人制は6人）")]
    return '<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>' + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table></div>"


LEAD = (f"レシーブ→トス→スパイクをつなぐバレーボールゲームです。打つ高さが2.9mから3.0mに10cm上がるだけで、強打が入る角度は約{W0[2]:.0f}度から約{W1[2]:.0f}度に広がります（下の実験の計算）。")
NOTE = (f"「{REQ}」というリクエストにこたえて作りました。コート・ネットの高さ・ボールは、日本バレーボール協会と国際バレーボール連盟（FIVB）の公式ルールで確かめた数字です。"
        "ゲームの速さ・判定・CPUの強さは、このページで決めた設定（めやす）です。選手とチームは、すべてオリジナルです。")

FAQ = [
    ("ジャンプが10cm高くなると、どれだけ有利ですか？",
     f"秒速26mの強打を、ネットから1mの所で打つ計算では、打つ高さ2.9mで入る角度のはばは{W0[2]:.1f}度、3.0mでは{W1[2]:.1f}度です。10cmで約{W1[2] / W0[2]:.1f}倍に広がります。空気のていこうと回転の力は入れていない計算です。"),
    ("バレーボールのネットの高さは何メートルですか？",
     "6人制の公式ルールでは、男子が2.43m、女子が2.24mです。日本の小学生のルールでは2.00mです（日本バレーボール協会の2026年度版の規則集）。"),
    ("バレーボールのコートの大きさは？",
     "6人制の公式ルールでは、18m×9mの長方形です。小学生のルールでは、16m×8mです。"),
    ("ボールには何回さわれますか？",
     "ブロックのほかに、1チーム3回までです。このゲームも同じで、レシーブ・トス・スパイクの3回で返します。同じ人が続けて2回さわれないので、2人がかわりばんこにさわります。"),
    ("無回転のサーブがゆれるのは、なぜですか？",
     "ボールのまわりの空気の流れが、不安定になる速さがあるからです。日本機械学会で発表された風洞実験では、不規則な変化は「臨界域」とよばれる速さのあたりで見られ、そこで横向きの力も変わることが確かめられています。"),
    ("ゲームで、スパイクがネットにかかります。コツは？",
     "ジャンプを、緑の輪がいちばん小さくなったときに合わせましょう。打点が低いと「入る窓」がせまくなり、少しのずれでネットかアウトになります。「打点」と「入る窓」は、打つたびに画面に出ます。"),
    ("1台のスマホで、2人で対戦できますか？",
     "できます。「2人で」をえらぶと、左半分が1P、右半分が2Pのボタンになります。パソコンでは、1つのキーボードで対戦できます。ラリーが長くなるほど、ちょうどのタイミングのはばがせまくなります（このゲームの設定）。"),
]
REL = [("soccer-free-kick", "⚽", "曲がるフリーキック シミュレーター"), ("yakyu-homerun", "⚾", "ホームランのしくみ 打撃シミュレーター"),
       ("houbutsu-undou", "🎯", "放物運動のシミュレーター"), ("vertical-jump", "🦘", "垂直跳び 評価シミュレーター"),
       ("trampoline-jump", "🤸", "トランポリン シミュレーター"), ("curling-game", "🥌", "カーリングゲーム シミュレーター")]

ARTICLE = f"""
<h2>答え：打つ高さが10cm上がると、入る角度が{W1[2] - W0[2]:.1f}度広がる</h2>
<p>スパイクは、<b>下向きすぎるとネット</b>に、<b>上向きすぎるとアウト</b>になります。その間の、ちょうど入る角度のはばを、このページでは「<b>入る窓</b>」とよびます。</p>
<p>ネットから1mの所で、秒速26m（時速約94km）で打つと、窓は次のように変わります。</p>
{win_table()}
<ul>
<li>打つ高さ<b>2.9m</b>：窓は<b>{W0[2]:.1f}度</b>（水平から下へ {-W0[1]:.1f}〜{-W0[0]:.1f}度）</li>
<li>打つ高さ<b>3.0m</b>：窓は<b>{W1[2]:.1f}度</b>。10cmで約{W1[2] / W0[2]:.1f}倍</li>
<li>打つ高さが<b>{HZ:.2f}m</b>より低いと、この速さでは窓が開きません。ネットの上（2.43m）から打っても、まっすぐな強打は入らないのです</li>
</ul>
<p>だから選手は、助走をつけて高くとび、いちばん高い所で打ちます。逆に、打点が低いときは、<b>速さを落とせば窓が広がります</b>。表の右はしが、秒速16mのときです。</p>

<h2>あそび方</h2>
<ol>
<li><b>レシーブ</b>：床の輪（落ちる場所の影）へ動いて、ボールが輪に来たらおします。</li>
<li><b>トス</b>：もう1人が、頭の上でボールを上げます。前へはらうと、低くて速いトスになり、相手のブロックがおくれます。</li>
<li><b>スパイク</b>：2回おします。1回目は<b>ジャンプ</b>（足もとの緑の輪が小さくなったら）。2回目は<b>打つ</b>（ボールが手のとどく、いちばん高い所で）。</li>
<li>打つときの向きで、コースが変わります。<b>前</b>＝おく、<b>後ろ・下</b>＝手前、<b>上</b>＝フェイント、なし＝まん中。</li>
<li><b>ブロック</b>：相手がとんだら、おします。まにあわなくても、後ろの人がレシーブできます。</li>
</ol>
<p>「やさしい」では、選手が落ちる場所へ自分で動くので、タイミングだけであそべます。「ふつう」と「むずかしい」では、自分で動かします。おすのがおくれても、正しい場所にいれば「おしい」で上がるので、まず場所を合わせましょう。</p>
<h3>CPUは、何を見て動いているの？</h3>
<ul>
<li><b>後ろの選手</b>は、相手の打つ高さとネットからのきょりで「入る窓」を計算し、落ちそうな所のまん中で待ちます。</li>
<li><b>前の選手</b>は、トスの場所と、相手がとんだのを見て、ブロックにとぶかを決めます。</li>
<li><b>打つ人</b>は、ブロックがとんでいるか、後ろの人がどこにいるかを見て、コースを変えます。</li>
</ul>

<h2>ゲームの「入る窓」は、実験と同じ式</h2>
<p>ゲームでスパイクを打つと、「打点」と「入る窓」が出ます。ボールの角度は、この窓の中からえらばれます。そこに、<b>タイミングのずれの分だけ、角度のぶれ</b>が加わります。窓が広いほど、ぶれても入ります。高くとぶ人が強い理由が、そのままゲームに入っています。</p>
<p>計算は、放物運動の式です。打つ高さを h、速さを v、角度を a（上向きが＋）、時間を t、重力を 9.8 m/s² とすると、</p>
<ul>
<li>進んだきょり ＝ v × cos(a) × t</li>
<li>高さ ＝ h ＋ v × sin(a) × t − 9.8 × t × t ÷ 2</li>
</ul>
<p>「ネットの真上で、ボールの下がネットより上にある」と「コートの線までに落ちる」の両方に合う角度を求めます。</p>

<h2>コート・ネット・ボールの公式ルール</h2>
{rule_table()}
<p>小学生のルールは、ネットが低いだけではありません。コートも小さく、ボールも軽くなっています。上の実験で「小学生」をえらぶと、このネットの高さとコートの広さで計算します。</p>
<ul>
<li>ボールにさわれるのは、<b>ブロックのほかに3回まで</b>です。</li>
<li>公式の試合は、第1〜4セットが<b>25点</b>、第5セットが<b>15点</b>。どちらも<b>2点の差</b>が必要です。このゲームの「15点」も、2点差がつくまで続きます。「5点」は、短くあそぶための設定です。</li>
<li>小学生のルールでは、第1・2セットが<b>21点</b>、第3セットが<b>15点</b>です。</li>
</ul>

<h2>高校生のスパイクを測った研究</h2>
<p>台湾の強い高校の男子選手11人（平均身長1.82m）を、高速カメラで測った研究があります。平均は次のとおりでした。</p>
<ul>
<li>打った高さ：<b>290.2cm</b>（男子のネットより47.2cm上）</li>
<li>ボールの速さ：<b>秒速26.16m</b>（時速約94km）</li>
<li>ふみきったときに、体の重心が上へ動く速さ：<b>秒速3.47m</b></li>
<li>肩→ひじ→手首→指の順に、だんだん速くなる</li>
</ul>
<p>このページの実験のはじめの値（2.90m・秒速26m）は、この数字に合わせました。ゲームの選手も、助走→しずみこむ→うでを後ろからふり上げる→空中で反る→うでをふる→ひざで着地、の順に動きます。ただし、ゲームのボールは、目で追えるようにおそくしています。</p>

<h2>無回転のサーブは、なぜゆれる？</h2>
<p>回転しないボールは、とちゅうで急に曲がったり、落ちたりすることがあります。</p>
<ul>
<li>日本機械学会で発表された研究（2017年）では、速さと風洞（風をあてる実験）を調べ、<b>不規則な変化は「臨界域」という速さのあたりで見られ、そこで横向きの力も変わる</b>ことが確かめられました。</li>
<li>筑波大学などの研究（2019年）では、ふつうのバレーボールは<b>パネル（はり合わせた皮）の向き</b>で、空気の受け方が変わり、飛び方が読みにくくなることが示されました。</li>
</ul>
<p>ボールは、速くなると、後ろにできる空気のうずが急に小さくなり、ていこうがガクンと減ります。その境目のあたりでは、空気の流れが少しのことで変わるのです。</p>
<p>ゲームで「ぴったり」のサーブがゆれるのは、これをまねた<b>演出の設定</b>です。空気の流れを計算したものではありません。</p>

<h2>使った数字</h2>
{const_table()}

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li><b>空気のていこうと、回転で曲がる力</b>は入れていません。本物の強打は、前回転で下へ曲がったり、空気でおそくなったりするので、窓の数字は変わります。</li>
<li>横から見た形だけなので、<b>左右のコース</b>はありません。ブロックは、手の高さが合っても、一定の割合で手のあいだをぬけます。</li>
<li>1チーム2人です。ローテーション、リベロ、タッチネットなどの反則は入れていません。</li>
<li>絵のボールは、見やすいように、本物の約1.6倍の大きさでかいています。</li>
<li>窓は「まっすぐな強打」の角度です。高く上げる山なりのボールは、入れていません。</li>
</ul>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "公益財団法人 日本バレーボール協会「2026年度版 バレーボール6人制競技規則」 " + a("https://www.jva.or.jp/wp-content/uploads/2026/04/Vb_6nin_WEB-V2.pdf") +
    " （規則1：コート18×9m、アタックライン3m。規則2：ネット 男子2.43m・女子2.24m。規則3：ボールの円周65〜67cm・重さ260〜280g。規則6：25点・15点と2点差。規則9：ブロックに加えて最大3回）",
    "同上 付録(2)「小学生バレーボール競技規則」第1条・第6条 （コート16×8m、アタックライン2.7m、ネット2.00m、ボールの円周62〜64cm・重さ200〜220g。21点・15点）",
    "国際バレーボール連盟（FIVB）「Official Volleyball Rules 2025-2028」 " + a("https://www.fivb.com/wp-content/uploads/2025/01/FIVB-Volleyball_Rules2025_2028-EN-v05.pdf") + " （ネット2.43m・2.24m、ボール65-67cm・260-280g）",
    "Hu, L.-H., Chen, Y.-H., Huang, C.（2005）「A 3D Analysis of the Volleyball Spike」ISBS 2005 " + a("https://ojs.ub.uni-konstanz.de/cpa/article/view/776/699") + " （高校生男子11人。打点の平均290.2cm、ボールの速さ26.16m/秒、ふみきりの重心の上向きの速さ3.47m/秒）",
    "川上悠大郎・水澤卓斗・岡永博夫（2017）「フローターサーブの飛翔軌道とバレーボールの空力特性」日本機械学会 シンポジウム：スポーツ・アンド・ヒューマン・ダイナミクス講演論文集 " + a("https://www.jstage.jst.go.jp/article/jsmeshd/2017/0/2017_B-23/_article/-char/ja") + " （抄録で確認）",
    "筑波大学「Hong, S., Asai, T., Weon, B. M.（2019）Surface Patterns for Drag Modification in Volleyballs」の研究紹介 " + a("https://www.tsukuba.ac.jp/en/research-news/20191010100000.html") + " （論文 DOI: 10.3390/app9194007）",
    "ゲームの速さ・判定のはば・角度のぶれ・CPUの強さ・ブロックの割合・実験のネットまでのきょりは、このページで決めた設定（めやす）です。入る窓の式は、空気のていこうなしの放物運動の基本の式です。",
]

STAGE = r"""
<style>
.panel h2.vb-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.vb-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fff1e4;border:1.5px solid #f2b48a;border-radius:12px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.vb-req b{color:#a93316;font-size:12.5px;white-space:nowrap}
.vb-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
.vb-note{font-size:13.5px;color:var(--ink);background:#f6efe2;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7;overflow-wrap:anywhere}
#vbWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #6d4a2c;background:#20363d}
#vbCv{display:block;width:100%;aspect-ratio:16/8.6;touch-action:pan-y;cursor:pointer;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;outline-offset:-3px}
.vb-ic{position:absolute;top:8px;width:38px;height:38px;border:0;border-radius:11px;background:rgba(20,18,30,.72);color:#fff;font-size:16px;cursor:pointer;padding:0;line-height:38px;text-align:center}
#vbSnd{left:8px}#vbPause{right:8px}
#vbPlay{position:absolute;left:50%;top:24%;transform:translateX(-50%);border:0;border-radius:999px;background:#ee5a36;color:#fff;font:inherit;font-size:22px;font-weight:900;padding:14px 34px 15px;box-shadow:0 5px 0 #a93316,0 10px 24px rgba(0,0,0,.4);cursor:pointer;white-space:nowrap}
#vbPlay:active{transform:translate(-50%,4px);box-shadow:0 1px 0 #a93316}
#vbRes{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:rgba(18,14,26,.55);padding:8px 10px}
.vb-rc{background:#fffaf0;border-radius:16px;padding:9px 12px 11px;width:min(400px,100%);text-align:center;box-shadow:0 12px 34px rgba(0,0,0,.45);color:#2b1c1c}
.vb-rc #resT{font-size:22px;font-weight:900;line-height:1.25}.vb-rc .w{color:#c23a18}.vb-rc .l{color:#41546b}
.vb-rc #resS{font-size:17px;font-weight:900;font-variant-numeric:tabular-nums}
#resG{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin:8px 0 10px}
#resG div{background:#f3e8d6;border-radius:9px;padding:3px 4px;line-height:1.45}#resG span{display:block;font-size:11px;font-weight:700;color:#6b574a}#resG b{font-size:15.5px;font-variant-numeric:tabular-nums}
.vb-rb{display:flex;gap:8px;justify-content:center}.vb-rb button{border:0;border-radius:11px;font:inherit;font-weight:900;font-size:14px;padding:11px 14px;min-height:44px;cursor:pointer;background:#ee5a36;color:#fff}.vb-rb #resN{background:#0f7f7c}
#vbMsg{font-size:13.5px;font-weight:700;line-height:1.6;margin:9px 2px;min-height:3.2em;color:var(--ink)}
.vb-ctl{display:grid;grid-template-columns:44fr 56fr;gap:9px;margin-top:9px}
.vb-pad{position:relative;height:104px;border-radius:16px;background:#e9dcc6;box-shadow:inset 0 2px 7px rgba(90,50,20,.28);touch-action:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;cursor:grab}
.vb-pad::before,.vb-pad::after{content:"";position:absolute;top:50%;margin-top:-9px;border:9px solid transparent}.vb-pad::before{left:6px;border-right-color:#a5672f;border-left:0}.vb-pad::after{right:6px;border-left-color:#a5672f;border-right:0}
.vb-pad i{position:absolute;left:50%;top:50%;width:54px;height:54px;margin:-27px 0 0 -27px;border-radius:50%;background:radial-gradient(circle at 35% 28%,#fff,#e8cfa8 60%,#c99c63);box-shadow:0 4px 9px rgba(80,40,10,.4)}
.vb-pad small{position:absolute;left:0;right:0;bottom:5px;text-align:center;font-size:11px;font-weight:800;color:#6d4421;pointer-events:none}
.vb-hit{border:0;border-radius:16px;background:#8b8177;color:#fff;font:inherit;height:104px;cursor:pointer;touch-action:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;box-shadow:0 5px 0 rgba(0,0,0,.28);padding:4px}
.vb-hit b{display:block;font-size:25px;font-weight:900;line-height:1.2}.vb-hit small{display:block;font-size:11.5px;font-weight:700;opacity:.95;line-height:1.35;margin-top:2px}
.vb-hit.dn{transform:translateY(4px);box-shadow:0 1px 0 rgba(0,0,0,.28)}
.vb-hit[data-k=a]{background:#a86a08}.vb-hit[data-k=b]{background:#15706d}.vb-hit[data-k=c]{background:#d1401c}.vb-hit[data-k=d]{background:#3d5480}.vb-hit[data-k=e]{background:#1d7a3c}
#vbC2{grid-template-columns:1fr 1fr;gap:12px}#vbC2 .vb-hit{width:100%;height:88px}#vbC2 .vb-pad{height:74px;margin-top:10px}#vbC2 .vb-pad i{width:42px;height:42px;margin:-21px 0 0 -21px}#vbC2 .vb-hit b{font-size:19px}#vbC2 .p{font-size:12px;font-weight:900;margin:0 0 5px}
.vb-row{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0;align-items:center}
.vb-row button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:42px}
.vb-row button.on{background:#fff1e4;border-color:#d1401c;color:#a93316}
.vb-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);min-width:4.6em}
.vb-start{width:100%;border:0;border-radius:14px;background:#ee5a36;color:#fff;font:inherit;font-size:18px;font-weight:900;min-height:54px;box-shadow:0 4px 0 #a93316;cursor:pointer;margin-top:4px}
.vb-hint{font-size:12.5px;color:var(--ink-2);margin:8px 0;line-height:1.7}
.vb-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:10px}
.vb-sum div{background:#f6efe2;border-radius:12px;padding:9px 6px;text-align:center;min-width:0}.vb-sum span{display:block;font-size:11.5px;color:#6b574a;font-weight:700}.vb-sum b{display:block;font-size:18px;color:#7a2b12;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}.vb-sum small{display:block;font-size:11px;color:#6b574a}
#vbLab{display:block;width:100%;aspect-ratio:16/7;border-radius:14px;background:#16303a}
#vbCh{display:block;width:100%;aspect-ratio:16/6;border-radius:12px;background:#fffaf0;border:1px solid var(--line);margin-top:10px}
.vb-big{display:grid;grid-template-columns:1fr auto 1fr;gap:8px;align-items:center;text-align:center;margin:10px 0}
.vb-big div{border-radius:12px;padding:8px 4px;background:#dff5ee}.vb-big div+span+div{background:#ffeed8}.vb-big span{font-size:12px;font-weight:700;color:#4a3d35}.vb-big b{display:block;font-size:26px;font-weight:900;font-variant-numeric:tabular-nums;line-height:1.2;color:#0b6e5c}.vb-big div+span+div b{color:#b85208}.vb-big>span b{font-size:17px;color:#a93316}
.vb-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px 18px;margin-top:6px}
.vb-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}.vb-sl label b{font-size:13.5px;color:#a93316;font-variant-numeric:tabular-nums;white-space:nowrap}.vb-sl{min-width:0}.vb-sl input{display:block;box-sizing:border-box;margin:0;width:100%;height:32px;accent-color:#d1401c}
.article .seo-refs li{overflow-wrap:anywhere}.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:460px}.article h3{font-size:16px;margin:18px 0 6px}
[hidden]{display:none!important}
@media (max-width:640px){#vbWrap,#vbC1,#vbC2{margin-left:-14px;margin-right:-14px}#vbCv{aspect-ratio:1/.98}#vbLab{aspect-ratio:16/12}#vbCh{aspect-ratio:16/9}.vb-grid{grid-template-columns:1fr}.vb-sum b{font-size:15.5px}.vb-sum{gap:5px}#vbPlay{font-size:20px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div id="vbWrap">
      <canvas id="vbCv" tabindex="0" aria-label="横から見たバレーボールのコート。左がきみのチーム、右があいてのチームです。絵をタップしても、ボタンと同じようにおせます"></canvas>
      <button type="button" class="vb-ic" id="vbSnd" aria-label="音" aria-pressed="false">🔇</button>
      <button type="button" class="vb-ic" id="vbPause" aria-label="とめる" hidden>⏸</button>
      <button type="button" id="vbPlay">▶ あそぶ</button>
      <div id="vbRes" hidden><div class="vb-rc"><div id="resT"></div><div id="resS"></div><div id="resG"></div><div class="vb-rb"><button type="button" id="resA">もう1回</button><button type="button" id="resN">つぎの強さへ</button></div></div></div>
    </div>
    <div class="vb-ctl" id="vbC1" hidden>
      <div class="vb-pad" id="pd0" role="group" aria-label="左右に動く"><i></i><small>うごく・ねらう</small></div>
      <button type="button" class="vb-hit" id="hB0"><b>サーブ</b></button>
    </div>
    <div class="vb-ctl" id="vbC2" hidden>
      <div><p class="p" style="color:#a93316">1P（左）</p><button type="button" class="vb-hit" id="hB1"></button><div class="vb-pad" id="pd1"><i></i></div></div>
      <div><p class="p" style="color:#085a5c;text-align:right">2P（右）</p><button type="button" class="vb-hit" id="hB2"></button><div class="vb-pad" id="pd2"><i></i></div></div>
    </div>
    <p id="vbMsg">レシーブ→トス→スパイク！ ボールが輪に来たら、おすだけ。</p>
    <div id="vbMenu">
      <div class="vb-row" role="group" aria-label="あいての強さ"><span class="vb-lab">つよさ</span><button type="button" data-lv="0" class="on" aria-pressed="true">やさしい</button><button type="button" data-lv="1" aria-pressed="false">ふつう</button><button type="button" data-lv="2" aria-pressed="false">むずかしい</button></div>
      <div class="vb-row" role="group" aria-label="人数"><span class="vb-lab">人数</span><button type="button" data-md="1" class="on" aria-pressed="true">1人で</button><button type="button" data-md="2" aria-pressed="false">2人で（同じ画面）</button></div>
      <div class="vb-row" role="group" aria-label="何点で勝ちか"><span class="vb-lab">点数</span><button type="button" data-pt="5" class="on" aria-pressed="true">5点先取</button><button type="button" data-pt="15" aria-pressed="false">15点先取</button></div>
      <button type="button" class="vb-start" id="vbStart">▶ 試合をはじめる</button>
      <p class="vb-hint" id="vbK"></p>
    </div>
    <div class="vb-sum"><div><span>最長ラリー</span><b id="rB">—</b></div><div><span>勝った数</span><b id="rW">—</b><small>やさしい順</small></div><div><span>いま</span><b id="rS">—</b></div><div><span>最高打点</span><b id="rT">—</b></div></div>

    <h2 class="vb-h">🔬 実験：10cm高くとぶと、どれだけ入りやすい？</h2>
    <canvas id="vbLab" aria-label="スパイクの入る窓の図。緑が今の打点で入る角度、オレンジがもっと高くとんだときに入る角度のはんいです"></canvas>
    <p class="vb-note" id="lNote" hidden style="font-weight:700"></p>
    <div class="vb-big"><div><span>いまの窓</span><b id="oW"></b></div><span>→<b id="oD"></b></span><div><span id="oU"></span><b id="oW2"></b></div></div>
    <p class="vb-hint" id="oT" aria-live="polite" style="font-size:13.5px;color:var(--ink)"></p>
    <button type="button" class="vb-start" id="lGo">この角度で うつ！</button>
    <div class="vb-grid" style="margin-top:12px">
      <div class="vb-sl"><label for="lH"><span>打つ高さ</span><b id="vH"></b></label><input type="range" id="lH" min="2" max="3.6" step="0.01"></div>
      <div class="vb-sl"><label for="lU"><span>もっと高くとんだら</span><b id="vU"></b></label><input type="range" id="lU" min="1" max="30" step="1"></div>
      <div class="vb-sl"><label for="lV"><span>ボールの速さ</span><b id="vV"></b></label><input type="range" id="lV" min="10" max="32" step="1"></div>
      <div class="vb-sl"><label for="lA"><span>打つ角度（−は下向き）</span><b id="vA"></b></label><input type="range" id="lA" min="-45" max="10" step="0.1"></div>
      <div class="vb-sl"><label for="lD"><span>ネットまでのきょり</span><b id="vD"></b></label><input type="range" id="lD" min="0.4" max="5" step="0.1"></div>
    </div>
    <div class="vb-row" role="group" aria-label="ネットの高さ"><span class="vb-lab">ネット</span><button type="button" data-net="0" class="on" aria-pressed="true">男子 2.43m</button><button type="button" data-net="1" aria-pressed="false">女子 2.24m</button><button type="button" data-net="2" aria-pressed="false">小学生 2.00m</button></div>
    <canvas id="vbCh" aria-label="打つ高さと、入る窓の広さの関係のグラフ"></canvas>
    <p class="vb-hint">グラフは、いまの速さときょりで、打つ高さだけを変えたときの窓です。空気のていこうと回転の力は入れていません。はじめの値（2.90m・秒速26m）は、高校生の選手を測った研究の平均に合わせました。小学生のはじめの値（2.40m・秒速14m）は設定（めやす）です。</p>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(function () {
  'use strict';
  const K = __CONST__, SRC = __SRC__;
  const $ = id => document.getElementById(id), D2 = Math.PI / 180, TAU = Math.PI * 2;
  const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, ez = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const RM = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  const Gv = K.G, R = K.R, NET = SRC.NET_M, HALF = SRC.HALF;
  const gauss = () => { let u = 0; while (!u) u = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(TAU * Math.random()); };

  // ---------- 入る窓の計算（解説・実験・ゲームで同じ式） ----------
  // 打つ高さ h・ネットまで d・速さ v のとき、ネットをこえてコートに入る角度のはんい（度。水平より下はマイナス）
  function win(h, v, d, net, half, r) {
    r = r || R; const k = Gv / (2 * v * v);
    const low = (X, drop) => { const q = X * X - 4 * k * X * X * (k * X * X - drop); return q < 0 ? null : Math.atan((X - Math.sqrt(q)) / (2 * k * X * X)) / D2; };
    const lo = low(d, h - net - r), hi0 = low(d + half, h - r), hi = hi0 === null ? 45 : hi0;
    if (lo === null) return { lo: null, hi, w: 0 };
    return { lo, hi, w: Math.max(0, hi - lo) };
  }
  function shot(h, v, d, a, net, half, r) {
    r = r || R; const c = v * Math.cos(a * D2), s = v * Math.sin(a * D2), tn = d / c, yn = h + s * tn - Gv * tn * tn / 2;
    const T = (s + Math.sqrt(s * s + 2 * Gv * (h - r))) / Gv, X = c * T - d;
    const res = X < 0 || yn < net + r ? 'net' : X > half ? 'out' : 'in';
    return { res, yn, X, T, tn };
  }

  // ---------- 選手 ----------
  const LEN = { th: .48, sh: .46, an: .08, w1: .29, w2: .28, hd: .24, ua: .32, fa: .29, hn: .10 };
  const KEYS = ['hx', 'hy', 't1', 't2', 'hd', 'sN', 'eN', 'sF', 'eF', 'nx', 'ny', 'np', 'fx', 'fy', 'fp'];
  const BASE = { hx: 0, hy: .95, t1: 4, t2: 8, hd: 0, sN: 12, eN: 30, sF: 18, eF: 30, nx: -.13, ny: 0, np: 0, fx: .15, fy: 0, fp: 0 };
  const REACH = 2.33;         // 設定：立って手をのばした高さ（m）
  const LOOK = [
    { skin: '#f2c39b', skinD: '#c98a62', hair: '#3a2417', hairL: '#6b4630', style: 0, no: '7' },
    { skin: '#d99a6c', skinD: '#a5673f', hair: '#1d1a20', hairL: '#4a4452', style: 1, no: '2' },
    { skin: '#f5cda8', skinD: '#cd9670', hair: '#8a4b1f', hairL: '#c47a3a', style: 2, no: '4' },
    { skin: '#b97a50', skinD: '#855233', hair: '#17141a', hairL: '#413b49', style: 3, no: '9' },
  ];
  const TEAM = [{ c: '#ee5a36', l: '#ff8a5e', d: '#a93316', s: '#2b2f45', sl: '#474d6b', sd: '#191c2c', nm: 'きみ' }, { c: '#0f8f8c', l: '#3fc0b4', d: '#085a5c', s: '#f1ead8', sl: '#ffffff', sd: '#bfb394', nm: 'あいて' }];
  function mkP(i) {
    const s = i >> 1, f = s ? -1 : 1, q = Object.assign({}, BASE), qv = {}; KEYS.forEach(k => qv[k] = 0);
    return { i, s, f, x: f * (i % 2 ? -2.4 : -6), vx: 0, y: 0, vy: 0, act: 'ready', at: 0, want: 0, lock: 0, z: i % 2 ? .45 : -.35, q, qv, ph: Math.random(), fc: 1, fs: 1, ikw: 0, ikx: 0, iky: 0, hair: 0, hairV: 0, air: '', sw: null, cont: null, role: i % 2, seed: Math.random() * 9 };
  }

  // ---------- 試合のようす ----------
  let G = null, HEAD = false;     // HEAD=絵なしで回す（自動対戦の計算用）
  const ctl = [null, null];       // 人がさわる側の入力 {ax, ay, fx, fy}
  function newMatch(o) {
    o = Object.assign({ level: 0, pts: 5, who: ['ai', 'ai'], par: [null, null], demo: false }, o);
    const lv = K.LV[o.level];
    G = { o, lv, t: 0, P: [0, 1, 2, 3].map(mkP), B: { x: -9.6, y: 1.2, vx: 0, vy: 0, rot: 0, w: 0, wob: 0, tw: 0, hot: 0, on: false, tr: [] }, sc: [0, 0], serve: 0, srv: [0, 2], ph: 'serve', pt: 0, T: { s: 0, n: 0, last: null, who: null },
      rally: 0, best: 0, rallies: [], touches: 0, heat: 0, slow: 1, stop: 0, net: 0, netV: 0, netY: 1.9, pops: [], dust: [], marks: [], call: null, stat: [mkS(), mkS()], why: '', plan: {}, over: false, win: -1, wig: Math.random() * 9, style: Math.random() * 4 | 0, shake: 0, flash: 0, cheer: 0 };
    G.par = [0, 1].map(s => o.par[s] || K.AI[o.level]);
    for (const s of [0, 1]) ctl[s] = { ax: 0, ay: 0, fx: 0, fy: 0, ft: -9 };
    G.serve = Math.random() < .5 || !o.demo ? 0 : 1; startServe();
  }
  const mkS = () => ({ perf: 0, hits: 0, top: 0, fast: 0, kill: 0, blk: 0, dig: 0, wsum: 0, wn: 0 });
  const sf = s => s ? -1 : 1, uOf = (x, s) => -x * sf(s), xOf = (u, s) => -u * sf(s), mates = s => [G.P[s * 2], G.P[s * 2 + 1]];
  const human = s => G.o.who[s] === 'human', tight = () => human(0) && human(1) ? 1 / (1 + Math.max(0, G.rally - 2) * .16) : 1, wfac = s => human(s) ? G.lv.wf * tight() : 1;   // 2人対戦は、ラリーが長いほど「ちょうど」の幅がせまくなる（終わらなくなるのをふせぐ設定）
  const set = (p, a) => { p.act = a; p.at = 0; };
  function startServe() {
    const s = G.serve; G.ph = 'serve'; G.pt = 0; G.T = { s, n: 0, last: null, who: null }; G.rally = 0; G.touches = 0; G.plan = {}; G.B.on = false; G.B.wob = 0; G.B.hot = 0; G.B.tr = []; G.why = '';
    G.sp = G.P[G.srv[s]]; for (const p of G.P) { p.cont = null; p.sw = null; p.lock = 0; p.fc = 1; p.after = null; if (p.act !== 'air') set(p, 'ready'); }
    mates(1 - s).forEach((p, j) => p.role = j);
    const m = mates(s).find(p => p !== G.sp); m.role = 1; G.sp.role = 0;
  }
  // ボールの行き先（いまの速さのまま飛んだとき）
  function tAt(y, B) { B = B || G.B; const q = B.vy * B.vy + 2 * Gv * (B.y - y); return q < 0 ? null : (B.vy + Math.sqrt(q)) / Gv; }
  function path() {
    const B = G.B, tl = tAt(R), out = { tl, xl: B.x + B.vx * tl, net: false };
    if (B.x * B.vx < 0) { const tn = -B.x / B.vx; if (tn < tl) { const y = B.y + B.vy * tn - Gv * tn * tn / 2; out.yn = y; out.tn = tn; if (y < NET + R && y > NET - 1.05) { out.net = true; out.xl = -Math.sign(B.vx) * .3; } } }
    return out;
  }
  function meet(n) {           // さわる場所：高さ・x・あと何秒
    const B = G.B; let hs = n === 1 ? [2.12, .95, .45] : n === 2 ? [2.12, .95, .45] : [.95, .45];
    for (const y of hs) { const t = tAt(y); if (t !== null && t > -.02 && (B.vy > 0 || B.y > y - .05)) { const pk = B.y + B.vy * B.vy / (2 * Gv); if (y > 2 && pk < 2.3) continue; let x = B.x + B.vx * t; return { y, x, t }; } }
    return { y: Math.max(.2, B.y), x: B.x, t: 0 };
  }
  function hitPt() { const B = G.B, pk = B.y + (B.vy > 0 ? B.vy * B.vy / (2 * Gv) : 0), y = Math.min(K.HITY, pk - .03), t = tAt(y); return { y, t: t === null ? 0 : t, x: B.x + B.vx * (t || 0) }; }
  function pickWho(s) {
    const T = G.T, m = mates(s); if (T.n >= 3) return null; if (T.last !== null) return m.find(p => p.i !== T.last);
    const e = meet(0); let b = null, bc = 1e9; for (const p of m) { const c = Math.abs(e.x - p.x) / 5 + (p.y > 0 || p.lock > 0 ? .55 : 0) + (p.role ? .12 : 0); if (c < bc) { bc = c; b = p; } } return b;
  }
  function afterHit(s) {       // ボールの向きが変わった直後：だれの番かを決めなおす
    const e = path(), land = e.net ? s : (e.xl < 0 ? 0 : 1), T = G.T;
    if (land !== T.s) { const o = land; G.T = { s: o, n: 0, last: null, who: null }; const m = mates(1 - o).slice().sort((a, b) => uOf(a.x, a.s) - uOf(b.x, b.s)); m[0].role = 1; m[1].role = 0; }
    const w = pickWho(G.T.s); G.T.who = w ? w.i : null; G.T.t0 = G.t; G.plan = {}; for (const p of G.P) if (p.sw === null && p.act !== 'air') p.cont = null;
  }
  const outBy = () => { const B = G.B, t = tAt(R); return Math.abs(B.x + B.vx * t) - HALF; };   // このまま落ちると、線からどれだけ外か（m）
  const hs = s => human(s) ? G.lv.hs : 1;        // 人の側のばらつきの倍率（やさしいほど小さい）
  const spd = () => Math.hypot(G.B.vx, G.B.vy);
  function launch(tx, ty, apex) { const B = G.B, H = Math.max(apex, B.y + .12, ty + .12), vy = Math.sqrt(2 * Gv * (H - B.y)), t = (vy + Math.sqrt(2 * Gv * (H - ty))) / Gv; B.vx = (tx - B.x) / t; B.vy = vy; B.w = -B.vx * .5; B.wob = 0; B.hot = 0; }
  const gradeOf = (e, wf) => { e = Math.abs(e); return e < K.W[0] * wf ? 0 : e < K.W[1] * wf ? 1 : e < K.W[2] * wf ? 2 : 3; };
  const GN = ['ぴったり！', 'いいね', 'おしい', ''], GC = ['#ffd447', '#a9f0c2', '#ffffff', '#fff'];
  function pop(x, y, s, c, big) { if (!HEAD) G.pops.push({ x, y, s, c, t: 0, big }); }
  function dust(x, n, v) { if (HEAD) return; for (let i = 0; i < n; i++) G.dust.push({ x: x + (Math.random() - .5) * .3, y: .04, vx: (Math.random() - .5) * 2.4 + (v || 0), vy: Math.random() * .9, t: 0, l: .35 + Math.random() * .3 }); }
  function mark(x, z, l) { if (HEAD) return; G.marks.push({ x, z: z + (Math.random() - .5) * .25, l, a: .32, r: Math.random() }); if (G.marks.length > 70) G.marks.shift(); }

  function dirOf(p) {          // 指・キーの向き → a:前(+)後(-)  up:上
    const s = p.s; if (!human(s)) { const d = G.plan.dir || [0, 0]; return { a: d[0], up: d[1] }; }
    const c = ctl[s], fresh = G.t - c.ft < .6; const x = fresh && (c.fx || c.fy) ? c.fx : c.ax, y = fresh && (c.fx || c.fy) ? c.fy : c.ay; return { a: x * p.f, up: y };
  }
  const aimOf = d => d.up > .45 && d.up >= Math.abs(d.a) * .8 ? 'feint' : d.a > .35 ? 'deep' : d.a < -.35 || d.up < -.45 ? 'near' : 'mid';
  const AIMN = { feint: 'フェイント', deep: 'おくへ強打', near: '手前へ強打', mid: '強打' };

  // ---------- 押したとき（人もCPUも同じ入口） ----------
  function press(s) {
    const T = G.T, B = G.B;
    if (G.ph === 'serve') { if (G.serve !== s || G.pt < .15) return; const p = G.sp; G.ph = 'toss'; G.pt = 0; set(p, 'toss'); B.on = true; B.x = p.x + p.f * .32; B.y = 1.45; B.vx = p.f * .16; B.vy = Math.sqrt(2 * Gv * (3.35 - 1.45)); B.w = 1; G.plan = {}; snd('toss'); return; }
    if (G.ph === 'toss') { if (G.serve !== s || G.sp.cont) return; const p = G.sp, t = tAt(2.4); if (B.vy > 0 && t > .5) return; const e = -t; if (t > K.W[2] * wfac(s) + .12) { set(p, 'whiff'); p.lock = .2; pop(p.x, 2.7, 'はやい', '#fff'); return; } p.cont = { t: G.t + Math.max(t, .05), k: 'serve', g: gradeOf(e, wfac(s)) }; set(p, 'swing'); return; }
    if (G.ph !== 'rally') return;
    if (T.s !== s) {           // 相手の番：前の選手がブロックにとぶ
      if (T.n < 1) return; const p = mates(s).find(q => q.role === 1); if (p && p.y === 0 && p.lock <= 0 && p.act !== 'plant' && uOf(p.x, s) < 2.2) { set(p, 'plant'); p.air = 'block'; p.pd = .09; }
      return;
    }
    const p = T.who === null ? null : G.P[T.who]; if (!p || p.cont || p.lock > 0) return;
    if (T.n === 2) return pressSpike(p);
    tryTouch(p, T.n === 1 ? 'set' : 'dig');
  }
  function tryTouch(p, kind, help) {
    const s = p.s, wf = wfac(s); let e = meet(kind === 'set' ? 1 : 0), late1 = 0;
    if (kind === 'set' && !help && G.B.vy < 0 && G.B.y < 2.12 && G.B.y > 1.35) { const tl = tAt(2.12); if (tl !== null && tl < 0) { late1 = tl; e = { y: 2.1, x: G.B.x, t: 0 }; } }      // 少しおそいトス：いまの高さで、すぐさわる
    const over = e.y > 2, off = over ? .1 : .4, fast = spd() > 8.5, W3 = K.W[2] * wf + (fast ? .2 : 0);
    let rem = e.t; const dx = e.x - p.f * off - p.x; if (e.x * p.f > .25) return;
    if (rem > W3 + .02) { if (rem < .75) { set(p, 'whiff'); p.lock = .2; pop(p.x, 2.2, 'はやい', '#fff'); } return; }
    const d = Math.abs(dx), late = e.y < .9 && kind === 'dig' && !over; let g = Math.min(late1 ? 2 : 3, gradeOf(late1 || (fast ? rem * .6 : rem), wf)); if (late || help) g = 2;
    const ok = .5 + 4.2 * Math.max(rem, .04), dv = ok + 1.25;
    if (d > dv) { set(p, 'dive'); p.fc = Math.sign(dx) * p.f || 1; p.vx = Math.sign(dx) * 4.2; p.lock = .75; pop(p.x, 1.6, 'とどかない', '#fff'); return; }
    const dive = d > ok; if (dive) g = Math.max(1, Math.min(2, g + 1));
    p.cont = { t: G.t + (dive ? Math.max(rem, Math.min(.09, tAt(R) - .03)) : Math.max(rem, .02)), k: kind, g, dive, help, over: over && !dive, off };
    set(p, dive ? 'dive' : over ? 'set' : 'dig'); if (dive) { p.fc = Math.sign(dx) * p.f || 1; p.lock = .8; }
    p.tx = e.x - (dive ? p.f * p.fc * .95 : p.f * off);
  }
  function pressSpike(p) {
    const s = p.s, wf = wfac(s), h = hitPt();
    if (p.act === 'plant' && p.air === 'spike') return;
    if (p.y === 0 && p.act !== 'plant') {
      const tj = h.t - .36 - .13; if (h.t < .16 || h.y < 2.35) return tryTouch(p, 'free'); if (tj > .75) return;
      const hold = human(s) ? G.lv.hold : .06; set(p, 'plant'); p.air = 'spike'; p.pd = .13 + clamp(tj, 0, hold); p.je = tj; return;
    }
    if (p.y > 0 && p.sw === null) {
      let tb = null; for (let t = 0; t < .7; t += .01) { const y = G.B.y + G.B.vy * t - Gv * t * t / 2, j = p.y + p.vy * t - Gv * t * t / 2; if (j < 0) break; const X = Math.abs(G.B.x + G.B.vx * t - (p.x + p.vx * t) - p.f * .25); if (y <= REACH + j + .04 && y > REACH + j - .75 && X < .85) { tb = t; break; } }
      const lead = .085; p.sw = G.t; if (tb === null || tb - lead > K.W[2] * wf) { p.lock = .3; pop(p.x, p.y + 2.5, tb === null ? 'からぶり' : 'はやい', '#fff'); snd('whoosh'); return; }
      p.cont = { t: G.t + Math.max(lead, tb), k: 'spike', g: gradeOf(lead - tb, wf) }; snd('whoosh');
    }
  }

  // ---------- ボールにさわった ----------
  function contact(p) {
    const c = p.cont, B = G.B, T = G.T, s = p.s, g = Math.min(2, c.g), st = G.stat[s]; p.cont = null; G.lts = s; st.hits++; G.touches++; if (g === 0) st.perf++;
    p.ikw = 1; p.ikx = B.x; p.iky = B.y; p.last = G.t;
    if (c.k === 'serve') {
      const a = aimOf(dirOf(p)), u = a === 'deep' ? 7.9 : a === 'near' || a === 'feint' ? 4.0 : 6.3; launch(xOf(u + gauss() * [.3, .6, 1][g] * hs(s), 1 - s), R, [3.55, 4.2, 5.1][g] + (a === 'near' ? .35 : 0));
      if (g === 0) { B.wob = K.WOB; B.tw = Math.random() * TAU; B.w = 0; } G.ph = 'rally'; G.T.n = 3; G.T.last = p.i; if (human(s) || g === 0) pop(p.x, 2.9, g === 0 ? 'ゆれるサーブ！' : GN[g], GC[g], g === 0); snd(g === 0 ? 'hit2' : 'hit'); G.B.hot = g === 0 ? .5 : 0; afterHit(s); p.role = 0; return;
    }
    if (c.k === 'spike') return spike(p, g);
    const fast = spd() > 8.5; T.n++; T.last = p.i; const dv = (c.dive ? 1.7 : 1) * (c.help ? G.lv.hd : 1);
    if (c.k === 'dig') {
      if (fast) st.dig++; const sg = [.22, .55, 1.05][g] * dv * (fast ? K.FS : 1) * hs(s); let u = 1.75 + gauss() * sg; if (u < .5 && Math.random() < .6) u = .7;
      launch(xOf(u, s), 2.12, [4.5, 4.3, 3.9][g] + gauss() * .15 * (g + 1) + (c.dive ? .5 : 0)); snd(fast ? 'dig2' : 'dig');
      if (fast && !HEAD) { G.cheer = Math.min(1, G.cheer + .3); G.shake = .3; }
    } else if (c.k === 'set') {
      const q = aimOf(dirOf(p)) === 'deep' && g < 2, sg = [.08, .24, .5][g] * dv * hs(s); let u = clamp(1.15 + gauss() * sg, .55, 4); launch(xOf(u, s), K.HITY, (q ? 3.75 : [4.75, 4.6, 4.3][g]) + gauss() * .08 * g); G.quick = q; snd('set');
      const h = mates(s).find(m => m !== p); if (Math.abs(p.x - p.f * 0) > 4.5) launch(xOf(clamp(uOf(p.x, s) * .35, 1.1, 3), s), K.HITY, 5.3); h.role = 1;
    } else { launch(xOf(6.4 + gauss() * [.6, 1.1, 1.9][g], 1 - s), R, 4.6); snd('set'); }
    pop(p.x, Math.max(B.y + .55, p.y + 2.45), c.dive ? 'とびついた！' : GN[g], GC[g], g === 0 || c.dive); if (c.dive) G.cheer = 1;
    afterHit(s);
  }
  function spike(p, g) {
    const B = G.B, s = p.s, st = G.stat[s], h = B.y, d = Math.max(.15, uOf(B.x, s)), aim = aimOf(dirOf(p)); G.T.n = 3; G.T.last = p.i; p.aim = aim;
    let v = K.SPK[g] * G.lv.sk, w = win(h, v, d, NET, HALF); const w0 = w; st.top = Math.max(st.top, h); st.wsum += w0.w; st.wn++;
    if (aim === 'feint' || w.w < K.WMIN) {
      const u = aim === 'feint' ? 2.7 + gauss() * [.25, .5, .9][g] : 6 + gauss() * [.8, 1.2, 1.8][g]; launch(xOf(u, 1 - s), R, aim === 'feint' ? Math.max(h + .25, 3.4) : Math.max(h + .5, 3.7)); v = spd(); snd('set');
    } else {
      const f = aim === 'deep' ? .84 : aim === 'near' ? .2 : .5, a = w.lo + f * (w.hi - w.lo) + gauss() * K.SIG[g] * hs(s); B.vx = p.f * v * Math.cos(a * D2); B.vy = v * Math.sin(a * D2); B.w = p.f * -34; B.hot = 1; B.wob = 0; st.fast = Math.max(st.fast, v);
      snd('spike'); if (!HEAD) { G.stop = .055; G.shake = RM ? .15 : .8; G.flash = 1; G.cheer = Math.min(1, G.cheer + .25); }
    }
    G.call = { t: 0, h, w: w0.w, v, s, x: B.x, aim, g }; pop(B.x, h + .5, aim === 'feint' ? 'フェイント！' : w0.w < K.WMIN ? 'ひくい！' : GN[g], aim === 'feint' ? '#9fe8ff' : GC[g], true);
    afterHit(s); if (human(1 - s) && B.hot && !RM) G.slowT = .3;
  }

  // ---------- CPU ----------
  function ai(s, dt) {
    const T = G.T, A = G.par[s], pl = G.plan, B = G.B, j = k => (pl[k] === undefined ? (pl[k] = gauss()) : pl[k]);
    if (G.ph === 'serve') { if (G.serve === s && G.pt > .9) { press(s); } return; }
    if (G.ph === 'toss') { if (G.serve !== s) return; const t = tAt(2.4); if (!pl.dir) { const r = Math.random(); pl.dir = r < .35 ? [1, 0] : r < .5 ? [-1, 0] : [0, 0]; } if (B.vy < 0 && t < j('a') * A.sg + .02) press(s); return; }
    if (G.ph !== 'rally') return;
    if (T.s !== s) {           // 守り：相手が打つ高さを見て、ブロックにとぶか決める
      if (T.n === 2 && B.hot === 0) { const key = 'blk' + s; const h = hitPt(), op = T.who === null ? null : G.P[T.who]; if (pl[key] === undefined) { const sty = s === 1 && !G.o.demo && G.style === 1 ? .2 : 0; pl[key] = op && uOf(h.x, T.s) < 2.1 && Math.random() < clamp((A.blk + sty) * (G.quick ? .5 : 1), 0, .97) ? 1 : 0; pl[key + 't'] = gauss() * A.sg * .9 + (G.quick ? .06 : 0); } if (pl[key] === 1 && h.t < .36 + .08 - pl[key + 't'] && op && (op.act === 'plant' || op.y > 0)) { pl[key] = 2; press(s); } }
      return;
    }
    const p = T.who === null ? null : G.P[T.who]; if (!p || p.cont || p.lock > 0) return; if (G.t - T.t0 < A.re * (B.hot ? A.hr : 1)) return;
    if (T.n === 2) {
      const h = hitPt(), tj = h.t - .49; if (!pl.dir) pl.dir = [0, 0];
      if (p.y === 0 && p.act !== 'plant') { if (tj < j('a') * A.sg * .8 && tj < .3) press(s); }
      else if (p.y > 0 && p.sw === null) { const t = bestT(p); if (t !== null && t - .085 < Math.max(-.07, j('b') * A.sg * .7)) { chooseAim(p, A); press(s); } }
      return;
    }
    if (T.n === 1 && !pl.dir) pl.dir = Math.random() < A.quick ? [1, 0] : [0, 0];
    if (T.n === 0 && outBy() > .12 + j('o') * A.sg * 3) return;       // アウトになりそうなら、さわらない
    if (human(s)) { if (pl.due === undefined) pl.due = G.t + meet(T.n).t; if (G.t > pl.due + j('a') * A.sg - .01) press(s); return; }      // 自動プレイは、早すぎ・おそすぎの両方をまねる
    const e = meet(T.n); if (e.t < Math.abs(j('a')) * A.sg + .015) press(s);
  }
  function bot(s, dt) {         // 人のかわりに押す「自動プレイ」（たしかめ用）：人と同じ入口・同じ判定で動く
    const c = ctl[s], T = G.T, A = G.par[s]; ai(s, dt); const d = G.plan.dir; if (d) { c.fx = d[0] * sf(s); c.fy = d[1]; c.ft = G.t; } c.ax = 0;
    if (G.lv.as < 1 && G.ph === 'rally' && T.s === s && T.who !== null && T.n < 2 && G.t - T.t0 > A.re) { const p = G.P[T.who], e = meet(T.n), dx = e.x - p.f * (e.y > 2 ? .1 : .4) - p.x; if (Math.abs(dx) > .22) c.ax = clamp(dx * 2.5, -1, 1); }
  }
  function bestT(p) { for (let t = 0; t < .6; t += .01) { const y = G.B.y + G.B.vy * t - Gv * t * t / 2, q = p.y + p.vy * t - Gv * t * t / 2; if (q < 0) return null; if (y <= REACH + q + .04) return t; } return null; }
  function chooseAim(p, A) {   // 相手のブロックと、うしろの選手の位置を見て、コースを決める
    const o = mates(1 - p.s), bl = o.find(q => q.y > .1 || q.act === 'plant'), df = o.find(q => q !== bl && q.role === 0) || o[0], du = uOf(df.x, df.s); let r = Math.random(), a;
    const sty = p.s === 1 && !G.o.demo ? G.style : -1;
    if (r > A.smart) a = ['mid', 'mid', 'deep', 'near', 'feint'][Math.random() * 5 | 0];
    else if (bl) a = du > 5 && Math.random() < .5 ? 'feint' : 'deep'; else a = [['near', 4], ['mid', 6], ['deep', 8], ['feint', 2.7]].map(q => [q[0], Math.abs(q[1] - du) + Math.random() * 1.6]).sort((x, y) => y[1] - x[1])[0][0];
    if (sty === 2 && Math.random() < .3) a = 'feint'; if (sty === 0 && Math.random() < .3) a = 'mid';
    G.plan.dir = { feint: [0, 1], deep: [1, 0], near: [-1, 0], mid: [0, 0] }[a];
  }

  // ---------- 動く場所 ----------
  function move(p, dt) {
    const s = p.s, T = G.T, c = ctl[s], A = G.par[s], own = T.s === s, hu = human(s); let x = null, sp = hu ? 5.2 : A.run, manual = false, assist = 1;
    if (G.ph === 'serve' || G.ph === 'toss') { x = p === G.sp ? xOf(9.45, s) : s === G.serve ? xOf(2.6, s) : xOf(p.role ? 2.7 : 6.3, s); sp = 4.4; }
    else if (G.ph === 'rally') {
      if (own && T.who === p.i && T.n < 2) { const e = meet(T.n), over = e.y > 2; x = e.x - p.f * (over ? .1 : .4); x = p.f * Math.min(p.f * x, -.35); if (!hu && G.t - T.t0 < A.re * (G.B.hot ? A.hr : 1)) x = p.x; if (hu) { manual = true; assist = G.lv.as; } }
      else if (own && T.who === p.i) {       // 助走
        const h = hitPt(), tx = h.x - p.f * (.25 + .45), tj = h.t - .49, dd = (tx - p.x) * p.f;
        if (h.y < 2.35) { const e = meet(2); x = e.x - p.f * .4; } else if (dd > .12) { const need = dd / 4.7 + .02; x = tj <= need ? tx : p.x; if (tj > need && uOf(p.x, s) > uOf(tx, s) + 3.2) x = tx - p.f * 2.6; sp = 6.2; } else x = tj < .25 ? tx : Math.min(0, dd) < -.1 ? tx - p.f * .9 : p.x;
      } else if (own) x = T.n === 0 ? xOf(1.75, s) : T.n === 1 ? xOf(4.1, s) : xOf(3.0, s);
      else if (p.role) x = xOf(T.n < 1 ? 1.1 : .46, s);
      else {                                 // 後ろの守り：入る窓から、落ちそうな所のまん中へ
        let u = 5.7; if (T.n === 2) { const h = hitPt(), d = Math.max(.2, uOf(h.x, T.s)), w = win(h.y, K.SPK[1] * G.lv.sk, d, NET, HALF); if (w.w > 1) { const a = shot(h.y, K.SPK[1] * G.lv.sk, d, w.lo, NET, HALF).X, b = shot(h.y, K.SPK[1] * G.lv.sk, d, w.hi, NET, HALF).X; u = clamp(lerp(a, b, .46) - .4, 3.6, 6.3); } }
        x = xOf(u, s); if (hu) { manual = true; assist = 1; }
      }
    } else { x = p.x; }
    let w = x === null ? 0 : clamp((x - p.x) * 7, -sp, sp);
    if (manual) { const ax = Math.abs(c.ax) > .15 ? clamp(c.ax * 1.3, -1, 1) : 0; if (ax) w = ax * 5.4; else w *= assist; if (hu && !ax && assist < 1 && Math.abs(x - p.x) < G.lv.near) w = clamp((x - p.x) * 7, -sp, sp); }
    if (G.ph !== 'serve' && G.ph !== 'toss') { const lim = p.x + w * .05; if (lim * p.f > -.32 && w * p.f > 0) w = 0; }
    p.want = w;
  }

  // ---------- 1こま ----------
  function step(dt) {
    G.t += dt; G.pt += dt; const B = G.B;
    if (!G.over) for (const s of [0, 1]) if (!human(s)) ai(s, dt); else if (G.o.bot) bot(s, dt);
    for (const p of G.P) {
      p.at += dt; if (p.lock > 0) p.lock -= dt; move(p, dt);
      if (p.y > 0 || p.vy > 0) {
        p.vy -= Gv * dt; p.y += p.vy * dt; p.x += p.vx * dt; if (p.x * p.f > -.3) p.x = -.3 * p.f;
        if (p.y <= 0) { p.y = 0; p.vy = 0; if (p.act === 'air') { set(p, 'land'); p.lock = Math.max(p.lock, .16); p.sw = null; if (p.cont && p.cont.k === 'spike') p.cont = null; dust(p.x, 7, p.vx * .3); mark(p.x + .1, p.z, .22); snd('land'); } }
      } else {
        const st = p.act;
        if (st === 'plant') { p.vx *= Math.exp(-dt * 16); if (p.at >= p.pd) { const blk = p.air === 'block'; set(p, 'air'); p.y = .001; p.vy = blk ? K.JB : K.JS; p.vx = blk ? 0 : p.f * 1.15; p.sw = null; dust(p.x, 5); mark(p.x, p.z, .3); snd('squeak'); } }
        else if (st === 'dive') { p.vx *= Math.exp(-dt * 4); p.x += p.vx * dt; if (p.at > .85) { set(p, 'ready'); p.fc = 1; } }
        else {
          if (st === 'land' && p.at > .42 || st === 'whiff' && p.at > .3 || st === 'swing' && !p.cont && p.at > .55 || (st === 'dig' || st === 'set') && !p.cont && p.at > .34) set(p, 'ready');
          let w = p.want; if (st === 'land') w *= p.at < .14 ? 0 : .6; if (p.cont && p.cont.k !== 'serve') w = clamp((p.tx - p.x) * 12, -6, 6); else if (st === 'dig' || st === 'set') w *= .25; if (st === 'swing' || st === 'toss') w = 0;
          if (p.after && p.act === 'ready' && G.ph !== 'rally') { set(p, p.after); p.after = null; }
          const ac = 26 * dt, dv = w - p.vx; if (Math.abs(dv) > 3.6 && Math.abs(p.vx) > 2 && !HEAD && Math.random() < dt * 14) { mark(p.x, p.z, .25); snd('squeak'); } p.vx += clamp(dv, -ac, ac); if (Math.abs(p.vx) < .02) p.vx = 0;
          p.x += p.vx * dt; const pu = uOf(p.x, s2(p)); if (pu < .32 && G.ph === 'rally') { p.x = xOf(.32, p.s); } if (pu > 11.2) { p.x = xOf(11.2, p.s); p.vx = 0; }
          if (G.ph === 'rally' && st === 'ready') p.fc = Math.abs(p.vx) > 3.4 && p.vx * p.f < 0 && G.T.who === p.i && G.T.s === p.s ? -1 : 1;
        }
        if (p.act === 'dive' && p.cont) p.x += clamp((p.tx - p.x) * 14, -7.5, 7.5) * dt;
      }
      if (p.ikw > 0) p.ikw = Math.max(0, p.ikw - dt / .14);
      if (!HEAD) pose(p, dt);
    }
    // おしおくれでも、正しい場所にいれば、うでに当たって「おしい」で上がる（はんいと、ばらつきは、むずかしさで変わる）
    if (G.ph === 'rally' && human(G.T.s) && G.T.n < 2 && G.T.who !== null && B.vy < 0 && B.y < .62) { const p = G.P[G.T.who]; if (!p.cont && p.lock <= 0 && p.act !== 'dive' && Math.abs(B.x - p.x - p.f * .3) < G.lv.help * (tight() < .5 ? 0 : tight()) && outBy() < .1) tryTouch(p, G.T.n ? 'set' : 'dig', true); }
    // ボール
    if (G.ph === 'serve') { const p = G.sp; B.x = p.x + p.f * .42; B.y = 1.12 + .02 * Math.sin(G.t * 3); B.vx = B.vy = 0; B.rot += dt; }
    else {
      const x0 = B.x; if (B.wob) { B.tw += dt * TAU / 1.05; B.vx += Math.sin(B.tw) * B.wob * dt; B.vy += Math.cos(B.tw * 1.3) * B.wob * .35 * dt; }
      B.vy -= Gv * dt; B.x += B.vx * dt; B.y += B.vy * dt - Gv * dt * dt / 2 + Gv * dt * dt; B.rot += B.w * dt;
      for (const p of G.P) if (p.cont && G.t >= p.cont.t) { if (G.ph === 'rally' && G.T.s !== p.s && p.cont.k !== 'serve') { p.cont = null; continue; } contact(p); break; }
      if (G.ph === 'toss' && B.y < 1.3 && B.vy < 0) { G.ph = 'serve'; G.pt = 0; set(G.sp, 'ready'); B.on = false; }
      if (G.ph === 'rally') { blockChk(); if (x0 * B.x <= 0 && x0 !== B.x) cross(x0); }
      else if (x0 * B.x < 0 && B.y < NET && B.y > NET - 1) { B.x = x0; B.vx *= -.2; }
      if (B.y <= R) { B.y = R; if (G.ph === 'rally') endRally(); if (B.vy < 0) { if (B.vy < -1.2) { snd('bounce'); dust(B.x, 4); } B.vy *= -.58; B.vx *= .72; B.w = -B.vx * 6; } }
      if (!HEAD) { B.tr.push(B.x, B.y); if (B.tr.length > 44) B.tr.splice(0, 2); }
    }
    G.netV += (-G.net * 260 - G.netV * 4.2) * dt; G.net += G.netV * dt;
    if (G.ph === 'dead' && G.pt > (HEAD ? .1 : 1.9)) { if (Math.max(...G.sc) >= G.o.pts && (G.o.pts < 15 || Math.abs(G.sc[0] - G.sc[1]) >= 2)) { G.over = true; G.win = G.sc[0] > G.sc[1] ? 0 : 1; G.ph = 'over'; G.pt = 0; } else startServe(); }
    if (HEAD) return;
    if (G.call) { G.call.t += dt; if (G.call.t > 2.6) G.call = null; }
    G.pops = G.pops.filter(q => (q.t += dt) < 1); G.dust = G.dust.filter(q => { q.t += dt; q.x += q.vx * dt; q.y += q.vy * dt; q.vy -= 2.4 * dt; q.vx *= .97; return q.t < q.l; });
    const h = clamp((G.rally - 2) / 9, 0, 1); G.heat += (h - G.heat) * dt * 1.6; G.cheer *= Math.exp(-dt * .9); for (const m of G.marks) m.a *= Math.exp(-dt * .035);
  }
  const s2 = p => p.s;
  function cross(x0) {
    const B = G.B; if (B.y > NET + R * .6) { G.rally++; if (B.y < NET + R * 1.6) { G.netV += Math.sign(B.vx) * 2.2; B.vx *= .55; afterHit(G.T.last === null ? G.T.s : G.T.last >> 1); if (!HEAD) snd('net'); } if (!HEAD && G.rally === 8) { pop(0, 3.6, 'ロングラリー！', '#ffd447', true); G.cheer = 1; } return; }
    if (B.y < NET - 1.02) return; G.netV += Math.sign(B.vx) * Math.min(9, Math.abs(B.vx) * .55); G.netY = B.y; B.x = x0; B.vx *= -.14; B.vy *= .3; B.w *= .3; B.hot = 0; B.wob = 0; snd('net'); G.why = 'net'; const s = B.x < 0 ? 0 : 1; if (G.T.s !== s) { G.T = { s, n: 3, last: G.T.last, who: null }; } afterHit(s);
  }
  function blockChk() {
    const B = G.B; for (const p of G.P) if (p.act === 'air' && p.air === 'block' && !p.bk) {
      const u = uOf(B.x, p.s); if (B.vx * p.f > 0 || u < -.06 || u > .5) continue; const top = REACH + p.y + .1, d = top - B.y; if (d < 0 || d > .8) continue; p.bk = true; if (Math.random() > K.COV) continue;
      p.ikw = 1; p.ikx = B.x; p.iky = B.y; G.touches++; B.wob = 0;
      if (d > .16 && B.hot) { B.vx = p.f * Math.abs(B.vx) * .33; B.vy = -1.2 + Math.random() * 2.6; G.stat[p.s].blk++; pop(B.x, B.y + .4, 'ブロック！', '#ffd447', true); if (!HEAD) { G.stop = .05; G.shake = .7; G.cheer = 1; } snd('block'); G.T = { s: 1 - p.s, n: 0, last: null, who: null }; G.lts = p.s; }
      else { B.vx *= .3; B.vy = 4 + Math.random() * 1.4; pop(B.x, B.y + .4, 'ワンタッチ', '#d7f7ff'); snd('dig'); G.T = { s: p.s, n: 0, last: null, who: null }; G.lts = p.s; }
      B.hot = 0; B.w *= -.3; G.rally += 0; afterHit(p.s); return;
    }
    for (const p of G.P) if (p.bk && p.y === 0) p.bk = false;
  }
  function endRally() {
    const B = G.B, land = B.x < 0 ? 0 : 1, inn = Math.abs(B.x) <= HALF + .02; const lt = G.lts; let w, why;
    if (inn) { w = 1 - land; why = G.why === 'net' && land === lt ? 'ネットに かかった' : lt === w ? 'コートに 入った！' : 'つながらなかった'; } else { w = 1 - lt; why = 'アウト'; }
    G.sc[w]++; G.rallies.push(G.rally); G.best = Math.max(G.best, G.rally); if (inn && lt === w) G.stat[w].kill++; G.ph = 'dead'; G.pt = 0; G.why = why; G.wside = w; G.T.who = null;
    if (w !== G.serve) { G.serve = w; G.srv[w] = w * 2 + (G.srv[w] % 2 ? 0 : 1); }
    for (const p of G.P) { p.cont = null; p.fc = 1; if (p.y === 0 && p.act !== 'dive') set(p, p.s === w ? 'joy' : 'sad'); else p.after = p.s === w ? 'joy' : 'sad'; }
    G.cheer = 1; B.hot = 0; B.wob = 0; snd('whistle'); if (G.rally >= 6) snd('crowd');
  }

  // ---------- 体の動き（関節の角度を、ばねで なめらかに追いかける） ----------
  const T0 = {};
  function pose(p, dt) {
    const o = Object.assign(T0, BASE), a = p.act, t = p.at, m = Math.abs(p.vx), dir = Math.sign(p.vx * p.f * p.fc) || 1; let w = 9 * TAU / 6, wl = 60, z = .72, foot = false;
    const own = G.T.s === p.s, meUp = G.T.who === p.i && own, B = G.B; w = 13;
    const cyc = (amp) => {
      const L = 1.2 + .27 * m, st = .42, S = L * st, k = Math.min(1, m / 1.1); p.ph = (p.ph + m * dt / L) % 1; foot = m > .35;
      const ft = f => { if (f < st) { const u = f / st; return [S * (.5 - u), 0, u > .65 ? (u - .65) * 120 : u < .2 ? -14 * (1 - u * 5) : 0]; } const u = (f - st) / (1 - st); return [S * (-.5 + ez(u)), .34 * Math.sin(Math.PI * Math.pow(u, .8)) * Math.min(1, m / 3.4), 62 * Math.sin(Math.PI * Math.min(1, u * 1.35)) * (u < .74 ? 1 : 0)]; };
      const n = ft(p.ph), f = ft((p.ph + .5) % 1), s = Math.sin(p.ph * TAU + .5); o.nx = lerp(o.nx, n[0] * dir, k); o.ny = n[1] * k; o.np = n[2] * k; o.fx = lerp(o.fx, f[0] * dir, k); o.fy = f[1] * k; o.fp = f[2] * k;
      o.hy = lerp(o.hy, .92 + .035 * Math.cos(p.ph * 2 * TAU), k); o.t1 += m * 2.4 * dir * k; o.t2 += m * 1.6 * dir * k; if (amp) { o.sN = lerp(o.sN, 8 - s * 52 * amp, k); o.eN = lerp(o.eN, 82, k); o.sF = lerp(o.sF, 8 + s * 52 * amp, k); o.eF = lerp(o.eF, 82, k); }
    };
    if (a === 'ready') {
      const br = Math.sin(G.t * 3.1 + p.seed) * .5 + .5;
      if (G.ph === 'serve' && p === G.sp) { o.sN = 58; o.eN = 34; o.sF = 48; o.eF = 40; o.hy = .95 + br * .01; o.hd = 4; if (m > .35) cyc(0); }
      else if (!own && p.role && G.ph === 'rally') { o.hy = .9 + br * .02; o.sN = 95; o.eN = 88; o.sF = 100; o.eF = 84; o.hd = -8; o.t1 = 8; if (m > .35) cyc(.3); }
      else { const low = own ? (meUp && G.T.n === 0 ? 1 : .35) : 1; o.hy = .95 - .15 * low + br * .025; o.t1 = 8 + 15 * low; o.t2 = 12 + 18 * low; o.hd = -12 * low; o.sN = 34; o.eN = 52; o.sF = 40; o.eF = 48; o.nx = -.2 - .08 * low; o.fx = .2 + .1 * low; if (m > .35) cyc(m > 2.2 ? 1 : .35); }
      if (meUp && !p.cont && m < 3 && G.ph === 'rally' && G.T.n < 2) { const e = meet(G.T.n); if (e.t < .42) { const k = ez((.42 - e.t) / .25); if (e.y > 2) { o.sN = lerp(o.sN, 138, k); o.eN = lerp(o.eN, 70, k); o.sF = lerp(o.sF, 146, k); o.eF = lerp(o.eF, 66, k); o.hd = -26 * k; } else { o.sN = lerp(o.sN, 50, k); o.eN = lerp(o.eN, 6, k); o.sF = lerp(o.sF, 52, k); o.eF = lerp(o.eF, 6, k); } } }
      if (own && G.T.n === 2 && meUp) o.hd = -22;
    } else if (a === 'plant') {      // 助走の「ため」：しずんで、うでを後ろへ
      const k = p.air === 'spike' ? 1 : .6; o.hy = lerp(.95, .66, k); o.hx = -.06 * k; o.t1 = 30 * k; o.t2 = 34 * k; o.hd = -34 * k; o.sN = p.air === 'spike' ? -82 : 80; o.eN = p.air === 'spike' ? 8 : 90; o.sF = p.air === 'spike' ? -70 : 84; o.eF = p.air === 'spike' ? 10 : 88; o.nx = -.1; o.fx = .27; w = 24;
    } else if (a === 'air') {
      const down = p.vy < 0 && p.y < .3;
      if (p.air === 'block') { o.hy = 1.03; o.t1 = 1; o.t2 = 5; o.hd = -8; o.sN = 168; o.eN = 6; o.sF = 172; o.eF = 6; o.nx = -.05; o.ny = .05; o.np = 45; o.fx = .06; o.fy = .05; o.fp = 45; w = 24; if (p.vy < -1.4) { o.sN = 120; o.sF = 126; o.eN = o.eF = 50; } }
      else if (p.sw === null) {      // 空中で反る：ひざを後ろへ、ひじを高く
        const k = ez(t / .22); o.hy = 1.03; o.hx = .05 * k; o.t1 = 6 - 14 * k; o.t2 = 8 - 36 * k; o.hd = -8; o.sN = 206; o.eN = 104; const an = Math.atan2(p.fs * p.f * (B.x - p.x), -(B.y - p.y - 1.55)) / D2; o.sF = clamp(an < 0 ? an + 360 : an, 120, 182); o.eF = 6; o.nx = -.46 * k; o.ny = .04 + .40 * k; o.np = 70; o.fx = -.30 * k + .08; o.fy = .03 + .24 * k; o.fp = 62; w = t < .16 ? 19 : 24;
      } else { const u = (G.t - p.sw) / .1; if (u < 1) { o.hy = 1.03; o.t1 = 9; o.t2 = 12; o.hd = 0; o.sN = 170; o.eN = 4; o.sF = 52; o.eF = 88; o.nx = .1; o.ny = .1; o.np = 40; o.fx = .16; o.fy = .1; o.fp = 40; w = 34; } else { o.hy = 1.0; o.t1 = 16; o.t2 = 30; o.hd = 4; o.sN = 24; o.eN = 22; o.sF = -26; o.eF = 58; o.nx = .02; o.ny = .06; o.np = 34; o.fx = .2; o.fy = .1; o.fp = 24; w = 19; } }
      if (down) { o.ny = 0; o.fy = 0; o.np = 24; o.fp = 24; o.nx = -.1; o.fx = .14; o.hy = .98; }
    } else if (a === 'land') { const k = t < .15 ? 1 : 1 - ez((t - .15) / .26); o.hy = .95 - .34 * k; o.hx = -.05 * k; o.t1 = 8 + 26 * k; o.t2 = 10 + 24 * k; o.hd = -14 * k; o.sN = 30 + 14 * k; o.eN = 40; o.sF = 34 + 24 * k; o.eF = 36; o.nx = -.14; o.fx = .2; w = t < .15 ? 19 : 11; z = .6; if (t > .2 && m > .5) cyc(.7); }
    else if (a === 'dig') { const h = p.cont ? 0 : 1; o.hy = lerp(.72, .84, h); o.t1 = 28 - 8 * h; o.t2 = 36 - 10 * h; o.hd = -26; o.sN = 56 + 22 * h; o.eN = 2; o.sF = 59 + 22 * h; o.eF = 2; o.nx = -.3; o.fx = .28; w = 20; if (m > 1.2) { cyc(0); o.hy = .8; } }
    else if (a === 'set') { const h = p.cont ? 0 : 1; o.hy = lerp(.86, 1.0, h); o.t1 = 2; o.t2 = 2 - 3 * h; o.hd = -28; o.sN = 140 + 28 * h; o.eN = 74 - 66 * h; o.sF = 146 + 26 * h; o.eF = 70 - 62 * h; o.np = o.fp = 24 * h; o.nx = -.14; o.fx = .2; w = 20; if (m > 1.2) cyc(0); }
    else if (a === 'dive') { const up = ez((t - .5) / .3); o.hy = lerp(.36, .85, up); o.t1 = lerp(74, 20, up); o.t2 = lerp(80, 24, up); o.hd = -40 * (1 - up); o.sN = lerp(100, 40, up); o.eN = 4 + 40 * up; o.sF = lerp(104, 44, up); o.eF = 4 + 40 * up; o.nx = lerp(-.86, -.2, up); o.ny = .1 * (1 - up); o.np = 70 * (1 - up); o.fx = lerp(-.7, .2, up); o.fy = .26 * (1 - up); o.fp = 60 * (1 - up); w = up ? 14 : 32; wl = 30; if (t > .16 && t < .5 && Math.random() < dt * 24) dust(p.x + p.f * p.fc * .4, 1); }
    else if (a === 'toss') { o.hy = .93; o.t1 = -4; o.t2 = -14; o.hd = -24; o.sF = t < .4 ? 150 : 165; o.eF = 6; o.sN = t < .3 ? 60 : 204; o.eN = t < .3 ? 50 : 100; o.nx = -.2; o.fx = .22; w = 12; }
    else if (a === 'swing') { o.hy = 1.0; o.t1 = 8; o.t2 = 16; o.nx = -.24; o.fx = .24; o.np = 30; if (p.cont) { o.sN = 180; o.eN = 40; o.sF = 90; o.eF = 60; o.t2 = -4; w = 20; } else { o.sN = 40; o.eN = 16; o.sF = -10; o.eF = 60; w = 18; o.t2 = 22; } }
    else if (a === 'whiff') { o.hy = .9; o.t1 = 16; o.t2 = 22; o.sN = 90; o.eN = 10; o.sF = 94; o.eF = 12; w = 20; }
    else if (a === 'joy') { const j = Math.abs(Math.sin((t + p.seed * .1) * 6.4)), g = Math.sin((t + p.seed * .1) * 6.4) > 0; o.hy = .84 + .16 * j; o.sN = g ? 176 : 120; o.eN = g ? 8 : 96; o.sF = g ? 130 : 172; o.eF = g ? 90 : 10; o.t1 = -3; o.t2 = -8; o.hd = -12; o.ny = o.fy = .16 * j; o.np = o.fp = 40 * j; w = 17; }
    else if (a === 'sad') { o.hy = .84; o.t1 = 26; o.t2 = 40; o.hd = 24; o.sN = 22; o.eN = 24; o.sF = 26; o.eF = 22; o.nx = -.15; o.fx = .2; w = 6; }
    const q = p.q, v = p.qv, kf = 1 - Math.exp(-dt * 46);
    for (const k of KEYS) { const leg = k === 'nx' || k === 'ny' || k === 'np' || k === 'fx' || k === 'fy' || k === 'fp'; if (leg && foot) { const n = q[k] + (o[k] - q[k]) * kf; v[k] = 0; q[k] = n; continue; } const W = leg && p.y === 0 ? Math.min(wl, w * 1.5) : w; v[k] += (W * W * (o[k] - q[k]) - 2 * z * W * v[k]) * dt; q[k] += v[k] * dt; }
    if (p.y === 0) { q.ny = Math.max(0, q.ny); q.fy = Math.max(0, q.fy); }
    p.fs += (p.fc - p.fs) * (1 - Math.exp(-dt * (p.act === 'dive' ? 45 : 20))); const tv = -p.vx * p.f * p.fc * 5 - p.vy * 9 * (p.y > 0 ? 1 : 0); p.hairV += ((clamp(tv, -45, 60) - p.hair) * 150 - p.hairV * 11) * dt; p.hair += p.hairV * dt;
  }
  const V = (a, l) => [Math.sin(a * D2) * l, Math.cos(a * D2) * l];
  function ik(dx, dy, a, b) { const d = clamp(Math.hypot(dx, dy), Math.abs(a - b) + .02, a + b - .004), e = Math.PI - Math.acos(clamp((a * a + b * b - d * d) / (2 * a * b), -1, 1)); return { th: Math.atan2(dx, -dy), e, d }; }
  function joints(p) {
    const q = p.q, hip = [q.hx, p.y + q.hy], w1 = V(q.t1, LEN.w1), wa = [hip[0] + w1[0], hip[1] + w1[1]], w2 = V(q.t2, LEN.w2), ch = [wa[0] + w2[0], wa[1] + w2[1]];
    const ha = q.t2 * .5 + q.hd, h = V(ha, LEN.hd), hd = [ch[0] + h[0] + .02, ch[1] + h[1]], J = { hip, wa, ch, hd, ha };
    for (const [n, ox, oy] of [['N', -.015, -.035], ['F', .035, -.02]]) {
      const sh = [ch[0] + ox, ch[1] + oy]; let s = q['s' + n], e = q['e' + n]; const lu = LEN.ua, lf = LEN.fa;
      let kw = p.ikw, tx = p.ikx, ty = p.iky; const c = p.cont; if (c) { const lead = c.k === 'spike' || c.k === 'serve' ? .05 : .11, u = 1 - (c.t - G.t) / lead; if (u > kw) { kw = ez(u); tx = G.B.x; ty = G.B.y; } }
      if (kw > 0 && !(n === 'F' && (p.act === 'air' && p.air === 'spike' || p.act === 'swing'))) { const X = (tx - p.x) * p.f / (Math.abs(p.fs) < .3 ? .3 * Math.sign(p.fs || 1) : p.fs), hit = p.act === 'air' || p.act === 'swing', r = ik(X - sh[0] + (hit ? -.07 : 0) - (n === 'F' ? .02 : .0), ty - sh[1] - (hit ? .02 : .1), lu, lf + (hit ? .06 : .02)); let ks = (r.th - Math.atan2((lf) * Math.sin(r.e), lu + lf * Math.cos(r.e))) / D2, ke = r.e / D2; while (ks < s - 180) ks += 360; while (ks > s + 180) ks -= 360; s = lerp(s, ks, kw); e = lerp(e, ke, kw); }
      const el = [sh[0] + Math.sin(s * D2) * lu, sh[1] - Math.cos(s * D2) * lu], f = s + e, wr = [el[0] + Math.sin(f * D2) * lf, el[1] - Math.cos(f * D2) * lf]; J['sh' + n] = sh; J['el' + n] = el; J['wr' + n] = wr; J['f' + n] = f;
    }
    for (const n of ['n', 'f']) {
      const hp = [hip[0] + (n === 'n' ? -.02 : .03), hip[1] - .02], pt = q[n + 'p'], an = [q[n + 'x'] + (pt > 0 ? .0 : 0), p.y + q[n + 'y'] + LEN.an + Math.sin(clamp(pt, 0, 90) * D2) * .13], r = ik(an[0] - hp[0], an[1] - hp[1], LEN.th, LEN.sh), up = r.th + Math.atan2(LEN.sh * Math.sin(r.e), LEN.th + LEN.sh * Math.cos(r.e));
      const kn = [hp[0] + Math.sin(up) * LEN.th, hp[1] - Math.cos(up) * LEN.th], lo = up - r.e; J['hp' + n] = hp; J['kn' + n] = kn; J['an' + n] = [kn[0] + Math.sin(lo) * LEN.sh, kn[1] - Math.cos(lo) * LEN.sh]; J['pt' + n] = pt;
    }
    return J;
  }

  // ---------- 選手をかく ----------
  function limb(c, a, b, ra, rb, col, hi, lo) {
    const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1e-4, nx = -dy / L, ny = dx / L, an = Math.atan2(ny, nx);
    c.beginPath(); c.arc(a[0], a[1], ra, an, an + Math.PI); c.arc(b[0], b[1], rb, an + Math.PI, an + TAU); c.closePath(); c.fillStyle = col; c.fill(); if (lo) { c.strokeStyle = lo; c.lineWidth = .014; c.stroke(); }
    if (hi) { const k = (nx * -.5 + ny * .86) > 0 ? 1 : -1, ox = nx * k, oy = ny * k; c.beginPath(); c.lineCap = 'round'; c.lineWidth = Math.min(ra, rb) * .62; c.strokeStyle = hi; c.moveTo(a[0] + ox * ra * .42, a[1] + oy * ra * .42); c.lineTo(b[0] + ox * rb * .42, b[1] + oy * rb * .42); c.stroke(); }
  }
  function drawP(c, p, flat) {
    const J = joints(p), k = LOOK[p.i], T = TEAM[p.s], fs = Math.abs(p.fs) < .18 ? .18 * (Math.sign(p.fs) || 1) : p.fs, H = !flat; c.save(); c.scale(p.f * fs, 1); c.lineJoin = 'round';
    const sk = k.skin, sd = k.skinD, hi = H ? 'rgba(255,255,255,.28)' : null;
    const arm = (n, far) => { const sh = J['sh' + n], el = J['el' + n], wr = J['wr' + n], f = J['f' + n] * D2, col = far ? sd : sk, lo = H ? (far ? 'rgba(60,25,15,.35)' : sd) : null; limb(c, el, wr, .046, .034, col, far ? null : hi, lo); limb(c, sh, el, .062, .047, col, far ? null : hi, lo);
      const hx = wr[0] + Math.sin(f) * .055, hy = wr[1] - Math.cos(f) * .055; c.beginPath(); c.ellipse(hx, hy, .068, .042, f - Math.PI / 2, 0, TAU); c.fillStyle = col; c.fill(); if (lo) { c.strokeStyle = lo; c.lineWidth = .012; c.stroke(); }
      const m = [lerp(sh[0], el[0], .52), lerp(sh[1], el[1], .52)]; limb(c, sh, m, .085, .076, far ? T.d : T.c, far || !H ? null : T.l, H ? T.d : null); if (H) { limb(c, [lerp(el[0], wr[0], .8), lerp(el[1], wr[1], .8)], [lerp(el[0], wr[0], .95), lerp(el[1], wr[1], .95)], .041, .038, far ? T.d : '#fff', null, null); } };
    const leg = (n, far) => { const hp = J['hp' + n], kn = J['kn' + n], an = J['an' + n], pt = J['pt' + n], col = far ? sd : sk, lo = H ? (far ? 'rgba(60,25,15,.35)' : sd) : null; limb(c, kn, an, .068, .043, col, far ? null : hi, lo); const so = [lerp(kn[0], an[0], .62), lerp(kn[1], an[1], .62)]; limb(c, so, an, .054, .047, far ? '#cfd3da' : '#fff', null, H ? '#aeb4c0' : null); limb(c, hp, kn, .108, .07, col, far ? null : hi, lo);
      c.beginPath(); c.arc(kn[0] + .012, kn[1], .077, 0, TAU); c.fillStyle = far ? '#16181f' : '#2a2e3b'; c.fill(); if (H && !far) { c.beginPath(); c.arc(kn[0] - .012, kn[1] + .024, .033, 0, TAU); c.fillStyle = 'rgba(255,255,255,.2)'; c.fill(); }
      const e = [lerp(hp[0], kn[0], .56), lerp(hp[1], kn[1], .56)]; limb(c, hp, e, .128, .115, far ? T.sd : T.s, far || !H ? null : T.sl, H ? T.sd : null);
      c.save(); c.translate(an[0], an[1]); c.rotate(-pt * D2); c.beginPath(); c.moveTo(-.075, .03); c.quadraticCurveTo(-.10, -.05, -.075, -.075); c.lineTo(.19, -.075); c.quadraticCurveTo(.215, -.03, .13, -.008); c.quadraticCurveTo(.06, .02, .045, .035); c.closePath(); c.fillStyle = far ? T.d : T.c; c.fill(); if (H) { c.strokeStyle = T.d; c.lineWidth = .012; c.stroke(); } c.fillStyle = far ? '#c9c9cf' : '#fff'; c.fillRect(-.082, -.085, .28, .026); if (H && !far) { c.strokeStyle = '#fff'; c.lineWidth = .02; c.beginPath(); c.moveTo(.0, -.045); c.lineTo(.07, -.005); c.stroke(); } c.restore(); };
    arm('F', true); leg('f', true);
    // 胴
    const h = J.hip, w = J.wa, ch = J.ch, n1 = V(p.q.t1 + 90, 1), n2 = V(p.q.t2 + 90, 1), nm = [(n1[0] + n2[0]) / 2, (n1[1] + n2[1]) / 2], up = V(p.q.t2, .05);
    const pt = (o, n, r) => [o[0] + n[0] * r, o[1] + n[1] * r], a1 = pt(h, n1, .125), a2 = pt(w, nm, .118), a3 = pt(ch, n2, .125), b1 = pt(h, n1, -.125), b2 = pt(w, nm, -.108), b3 = pt(ch, n2, -.125);
    limb(c, [h[0], h[1] + .03], [h[0], h[1] - .05], .128, .125, T.s, null, null);
    limb(c, ch, J.hd, .05, .05, sd, null, null);
    const body = () => { c.beginPath(); c.moveTo(a1[0], a1[1] - .02); c.quadraticCurveTo(a2[0], a2[1], a3[0], a3[1] - .04); c.quadraticCurveTo(a3[0] + up[0], a3[1] + up[1], ch[0] + up[0], ch[1] + up[1]); c.quadraticCurveTo(b3[0] + up[0], b3[1] + up[1], b3[0], b3[1] - .04); c.quadraticCurveTo(b2[0], b2[1], b1[0], b1[1] - .02); c.closePath(); };
    body(); c.fillStyle = T.c; c.fill(); if (H) {
      c.save(); c.clip(); c.lineCap = 'round'; c.lineWidth = .07; c.strokeStyle = T.l; c.beginPath(); c.moveTo(b1[0] + .01, b1[1]); c.quadraticCurveTo(b2[0] + .012, b2[1], b3[0] + .02, b3[1] + .02); c.globalAlpha = .75; c.stroke(); c.strokeStyle = T.d; c.globalAlpha = .55; c.lineWidth = .08; c.beginPath(); c.moveTo(a1[0], a1[1]); c.quadraticCurveTo(a2[0], a2[1], a3[0], a3[1]); c.stroke(); c.globalAlpha = 1; c.strokeStyle = '#fff'; c.lineWidth = .028; c.beginPath(); c.moveTo(b1[0], b1[1] + .1); c.lineTo(a1[0], a1[1] + .1); c.stroke(); c.restore();
      c.strokeStyle = T.d; c.lineWidth = .014; body(); c.stroke(); const mid = [lerp(w[0], ch[0], .45), lerp(w[1], ch[1], .45)]; c.save(); c.translate(mid[0], mid[1]); c.rotate(-(p.q.t2) * D2); c.scale(p.f * Math.sign(fs), -1); c.fillStyle = '#fff'; c.font = '900 .17px system-ui,sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(k.no, 0, 0); c.restore();
    }
    leg('n', false); head(c, p, J, k, H); arm('N', false); c.restore();
  }
  function head(c, p, J, k, H) {
    const r = .158; c.save(); c.translate(J.hd[0], J.hd[1]); c.rotate(-J.ha * D2); const hr = p.hair * D2;
    if (k.style === 2 || k.style === 0) { c.save(); c.translate(-r * .82, k.style === 2 ? .05 : .02); c.rotate(-hr * 1.0); c.beginPath(); if (k.style === 2) { c.moveTo(.03, .05); c.quadraticCurveTo(-.17, .06, -.17, -.14); c.quadraticCurveTo(-.17, -.29, -.09, -.33); c.quadraticCurveTo(-.04, -.16, .04, -.06); } else { c.moveTo(.06, .1); c.quadraticCurveTo(-.09, .02, -.07, -.13); c.quadraticCurveTo(.0, -.16, .08, -.1); } c.closePath(); c.fillStyle = k.hair; c.fill(); if (H && k.style === 2) { c.strokeStyle = k.hairL; c.lineWidth = .018; c.beginPath(); c.moveTo(-.04, .02); c.quadraticCurveTo(-.13, -.02, -.12, -.2); c.stroke(); c.fillStyle = TEAM[p.s].l; c.beginPath(); c.arc(0, .02, .032, 0, TAU); c.fill(); } c.restore(); }
    c.beginPath(); c.moveTo(-r, .02); c.bezierCurveTo(-r, .22, r * .98, .22, r * .96, .03); c.lineTo(r * 1.13, -.025); c.lineTo(r * .96, -.045); c.quadraticCurveTo(r * .95, -.16, .05, -.172); c.quadraticCurveTo(-r * .85, -.13, -r, .02); c.closePath(); c.fillStyle = k.skin; c.fill(); if (!H) { c.restore(); return; }
    c.save(); c.clip(); c.fillStyle = k.skinD; c.globalAlpha = .45; c.beginPath(); c.ellipse(-.02, -.16, .16, .055, 0, 0, TAU); c.fill(); c.globalAlpha = 1; c.restore(); c.strokeStyle = k.skinD; c.lineWidth = .013; c.stroke();
    // 髪
    c.fillStyle = k.hair; c.beginPath();
    if (k.style === 1) { c.moveTo(.13, .07); c.quadraticCurveTo(.02, .1, -.04, .03); c.lineTo(-.09, -.07); c.quadraticCurveTo(-.19, -.02, -.175, .06); c.bezierCurveTo(-.17, .2, .0, .22, .06, .2); c.lineTo(.10 , .235); c.lineTo(.115, .185); c.lineTo(.18, .19); c.quadraticCurveTo(.17, .12, .13, .07); }
    else if (k.style === 3) { c.moveTo(.15, .085); c.quadraticCurveTo(0, .1, -.06, .0); c.lineTo(-.09, -.09); c.quadraticCurveTo(-.18, -.05, -.17, .05); c.bezierCurveTo(-.17, .19, .13, .23, .15, .085); }
    else { c.moveTo(.155, .05); c.quadraticCurveTo(.09, .1, -.01, .06); c.quadraticCurveTo(-.05, 0, -.075, -.07); c.quadraticCurveTo(-.17, -.08, -.176, .04); c.bezierCurveTo(-.18, .22, .15, .25, .175, .07); c.quadraticCurveTo(.17, .03, .155, .05); }
    c.closePath(); c.fill(); c.strokeStyle = k.hairL; c.lineWidth = .022; c.lineCap = 'round'; c.beginPath(); c.arc(-.01, .03, .128, 1.7, 2.7); c.stroke(); if (k.style === 3) { c.strokeStyle = '#ffd447'; c.lineWidth = .036; c.beginPath(); c.moveTo(-.165, .035); c.quadraticCurveTo(-.03, .11, .148, .088); c.stroke(); }
    c.fillStyle = k.skinD; c.beginPath(); c.ellipse(-.045, -.035, .024, .034, .2, 0, TAU); c.fill();
    const blink = Math.sin(G.t * .9 + p.seed * 7) > .985, eff = p.act === 'air' || p.act === 'dive' || p.act === 'joy';
    c.fillStyle = '#fff'; c.beginPath(); c.ellipse(.088, .002, .03, blink ? .004 : .034, 0, 0, TAU); c.fill(); c.fillStyle = '#20151a'; if (!blink) { c.beginPath(); c.ellipse(.1, .002, .017, .026, 0, 0, TAU); c.fill(); }
    c.strokeStyle = k.hair; c.lineWidth = .017; c.beginPath(); c.moveTo(.055, eff ? .052 : .05); c.lineTo(.122, eff ? .036 : .052); c.stroke();
    if (eff) { c.fillStyle = '#7a2230'; c.beginPath(); c.ellipse(.092, -.085, .03, .026, 0, 0, TAU); c.fill(); } else { c.strokeStyle = '#8c4030'; c.lineWidth = .014; c.beginPath(); if (p.act === 'sad') c.arc(.095, -.115, .03, .5, 2.4); else c.arc(.09, -.07, .03, 3.6, 5.6); c.stroke(); }
    c.fillStyle = 'rgba(240,110,90,.28)'; c.beginPath(); c.ellipse(.045, -.055, .028, .017, 0, 0, TAU); c.fill(); c.restore();
  }

  // ---------- ボールの絵（球に模様をはって、先に1枚つくる） ----------
  let BALL = null, SHADE = null;
  function mkBall() {
    const n = 96, c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d'), im = x.createImageData(n, n), C = [[250, 246, 236], [240, 96, 62], [24, 78, 112]], rx = .62, ry = .5;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const u = (i + .5) / n * 2 - 1, v = (j + .5) / n * 2 - 1, d = u * u + v * v, o = (j * n + i) * 4; if (d > 1) continue; let X = u, Y = v, Z = Math.sqrt(1 - d); let t = Y * Math.cos(rx) - Z * Math.sin(rx); Z = Y * Math.sin(rx) + Z * Math.cos(rx); Y = t; t = X * Math.cos(ry) - Z * Math.sin(ry); Z = X * Math.sin(ry) + Z * Math.cos(ry); X = t;
      const A = [Math.abs(X), Math.abs(Y), Math.abs(Z)], m = Math.max(...A), ax = A.indexOf(m), s = ax === 0 ? Y / m : ax === 1 ? Z / m : X / m, e = ax === 0 ? Z / m : ax === 1 ? X / m : Y / m; let st = s < -.34 ? 0 : s < .34 ? 1 : 2, col = C[(ax + (st === 1 ? 1 : 0)) % 3]; const seam = Math.min(Math.abs(s + .34), Math.abs(s - .34), 1 - Math.abs(s), 1 - Math.abs(e)); const f = seam < .05 ? .5 : 1;
      im.data[o] = col[0] * f; im.data[o + 1] = col[1] * f; im.data[o + 2] = col[2] * f; im.data[o + 3] = clamp((1 - Math.sqrt(d)) * n / 2, 0, 1) * 255;
    } x.putImageData(im, 0, 0); BALL = c;
    SHADE = document.createElement('canvas'); SHADE.width = SHADE.height = n; const y = SHADE.getContext('2d'); let g = y.createRadialGradient(n * .34, n * .28, 2, n * .46, n * .44, n * .56); g.addColorStop(0, 'rgba(255,255,255,.75)'); g.addColorStop(.28, 'rgba(255,255,255,.1)'); g.addColorStop(.62, 'rgba(30,20,40,.08)'); g.addColorStop(1, 'rgba(25,12,30,.6)'); y.fillStyle = g; y.beginPath(); y.arc(n / 2, n / 2, n / 2 - .5, 0, TAU); y.fill();
  }

  // ---------- カメラと背景 ----------
  const cv = $('vbCv'), cx = cv.getContext('2d'); let W = 0, H = 0, DPR = 1, cam = { x: 0, s: 40, f: 0 }, BG = null; const DD = 20, CH = 2.7;
  function size() { const r = cv.getBoundingClientRect(); W = r.width; H = r.height; DPR = Math.min(2, window.devicePixelRatio || 1); cv.width = Math.round(W * DPR); cv.height = Math.round(H * DPR); const lc = $('vbLab').getBoundingClientRect(); if (lc.width) { lb.W = lc.width; lb.H = lc.height; $('vbLab').width = lc.width * DPR; $('vbLab').height = lc.height * DPR; } }
  const persp = z => DD / (DD + z), PX = (x, z) => W / 2 + (x - cam.x) * cam.s * persp(z), PY = (y, z) => cam.f - y * cam.s * persp(z) + CH * cam.s * (persp(z) - 1);
  function mkBG() {
    const m = 44, w = 40 * m, h = 9.5 * m, c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'), Y = v => h - v * m; let g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#20363d'); g.addColorStop(.45, '#35565a'); g.addColorStop(1, '#6f7f6c'); x.fillStyle = g; x.fillRect(0, 0, w, h);
    for (let i = 0; i < 40; i++) { x.fillStyle = i % 2 ? 'rgba(255,255,255,.018)' : 'rgba(0,0,0,.03)'; x.fillRect(i * m, 0, m, h); }
    // 天井のトラス
    x.strokeStyle = 'rgba(12,24,28,.7)'; x.lineWidth = 7; x.beginPath(); x.moveTo(0, Y(9.1)); x.lineTo(w, Y(9.1)); x.moveTo(0, Y(8.2)); x.lineTo(w, Y(8.2)); x.stroke(); x.lineWidth = 3; x.beginPath(); for (let i = 0; i < 40; i++) { x.moveTo(i * m, Y(i % 2 ? 9.1 : 8.2)); x.lineTo((i + 1) * m, Y(i % 2 ? 8.2 : 9.1)); } x.stroke();
    // 窓
    for (let i = 0; i < 8; i++) { const X = (1.2 + i * 5) * m, yw = Y(7.7), ww = 3 * m, hh = 1.9 * m; x.fillStyle = '#1b2c31'; x.fillRect(X - 6, yw - 6, ww + 12, hh + 12); g = x.createLinearGradient(0, yw, 0, yw + hh); g.addColorStop(0, '#ffe7b0'); g.addColorStop(1, '#ffc583'); x.fillStyle = g; x.fillRect(X, yw, ww, hh); x.fillStyle = 'rgba(255,255,255,.35)'; x.beginPath(); x.moveTo(X, yw + hh); x.lineTo(X + ww * .5, yw); x.lineTo(X + ww * .75, yw); x.lineTo(X + ww * .25, yw + hh); x.fill(); x.strokeStyle = '#1b2c31'; x.lineWidth = 4; x.beginPath(); for (let k = 1; k < 4; k++) { x.moveTo(X + ww * k / 4, yw); x.lineTo(X + ww * k / 4, yw + hh); } x.moveTo(X, yw + hh / 2); x.lineTo(X + ww, yw + hh / 2); x.stroke(); }
    // 手すりと2階
    g = x.createLinearGradient(0, Y(5.4), 0, Y(3.3)); g.addColorStop(0, '#24383a'); g.addColorStop(1, '#42554f'); x.fillStyle = g; x.fillRect(0, Y(5.3), w, 2.1 * m); x.fillStyle = '#d9b27a'; x.fillRect(0, Y(3.35), w, .34 * m); x.fillStyle = '#a57c48'; x.fillRect(0, Y(3.06), w, .08 * m);
    x.fillStyle = 'rgba(0,0,0,.22)'; x.fillRect(0, Y(2.98), w, .5 * m);
    // 下の壁：木の板
    g = x.createLinearGradient(0, Y(2.98), 0, h); g.addColorStop(0, '#b98d55'); g.addColorStop(1, '#8f683c'); x.fillStyle = g; x.fillRect(0, Y(2.98), w, 3 * m); x.fillStyle = 'rgba(0,0,0,.22)'; x.fillRect(0, Y(2.98), w, .3 * m); for (let i = 0; i < 80; i++) { x.fillStyle = `rgba(${i % 3 ? '60,30,10' : '255,220,160'},${.05 + (i * 37 % 10) * .006})`; x.fillRect(i * m / 2, Y(2.98), m / 2 - 1.5, 3 * m); }
    x.fillStyle = '#3b2a1b'; x.fillRect(0, Y(.16), w, .16 * m);
    // 三角の旗
    for (let i = 0; i < 80; i++) { const X = i * m / 2, d = Math.sin(i % 10 / 10 * Math.PI) * .28; x.fillStyle = ['#ee5a36', '#f4e6c4', '#1aa39a', '#f0b63c'][i % 4]; x.beginPath(); x.moveTo(X, Y(5.95 - d)); x.lineTo(X + m * .4, Y(5.95 - d)); x.lineTo(X + m * .2, Y(5.5 - d)); x.fill(); }
    BG = c;
  }
  const CROWD = Array.from({ length: 74 }, (_, i) => ({ x: -19 + i * .52 + (i * 7 % 5) * .05, r: i % 2, h: (i * 13 % 7) * .02, c: ['#ee5a36', '#d9c7a0', '#1aa39a', '#4b5d75', '#f0b63c', '#8d5a6b'][i * 5 % 6], s: ['#f2c39b', '#c98a62', '#e6b184', '#9c6641'][i * 3 % 4], k: ['#2a1b14', '#17141a', '#6d3f20', '#4a4a52'][i * 11 % 4], ph: i * 2.4 }));

  function camera(dt, snap) {
    if (!W) return;
    const B = G.B, near = W < 560 ? 8.4 : 12.4, xs = [B.x]; let top = 3.9; const two = human(0) && human(1);
    if (G.ph === 'rally') { const w = G.T.who === null ? null : G.P[G.T.who]; if (w) xs.push(w.x); const e = meet(G.T.n >= 2 ? 0 : G.T.n); if (Math.abs(e.x) < 11) xs.push(e.x); top = Math.max(top, B.y + (B.vy > 0 ? B.vy * B.vy / 19.6 : 0) + .5); if (human(0) && !two) { const m = mates(0).find(p => !p.role); if (G.T.s === 1 && G.T.n >= 2) xs.push(m.x); } if (G.T.s === 1 && G.T.n === 2) xs.push(-1); if (G.T.s === 0 && G.T.n === 2) xs.push(1.2); }
    else if (G.ph === 'dead' || G.ph === 'over') { const m = mates(G.wside); xs[0] = G.ph === 'over' ? m[0].x : clamp(B.x, -10, 10); xs.push(G.ph === 'over' ? m[1].x : m.slice().sort((a, b) => Math.abs(a.x - xs[0]) - Math.abs(b.x - xs[0]))[0].x); }
    else { xs.push(G.sp.x); if (G.ph === 'serve' || G.ph === 'toss') xs.push(G.sp.x * .52); if (G.ph === 'toss') top = 4; }
    const a = Math.min(...xs), b = Math.max(...xs); let vw = clamp(b - a + (W < 560 ? 3.2 : 5), near, 21), air = G.P.find(p => p.act === 'air' && p.air === 'spike'); if (air && !RM) vw = Math.max(near * .86, vw * .86);
    let s = Math.min(W / vw, H * .845 / (top + .25)); s = Math.max(s, W / 21); const fl = lerp(.70, .845, clamp((s - W / 19) / (W / near - W / 19), 0, 1)); let x = (a + b) / 2; const hw = W / s / 2; x = clamp(x, -11.5 + hw, 11.5 - hw); if (11.5 < hw) x = 0; const k = snap ? 1 : 1 - Math.exp(-dt * 3.6); cam.x += (x - cam.x) * k; cam.s += (s - cam.s) * k; cam.f += ((H * fl) - cam.f) * k;
  }
  function floorShape(c, x0, x1, z0, z1) { c.beginPath(); c.moveTo(PX(x0, z0), PY(0, z0)); c.lineTo(PX(x1, z0), PY(0, z0)); c.lineTo(PX(x1, z1), PY(0, z1)); c.lineTo(PX(x0, z1), PY(0, z1)); c.closePath(); }
  function draw() {
    const c = cx, s = cam.s, B = G.B; c.setTransform(DPR, 0, 0, DPR, 0, 0); c.clearRect(0, 0, W, H); c.save();
    if (G.shake > .02) c.translate(Math.sin(G.t * 90) * G.shake * 4, Math.cos(G.t * 77) * G.shake * 3);
    // 壁
    const zw = 9, kw = persp(zw), wy = PY(0, zw), bs = s * kw; c.drawImage(BG, PX(-20, zw), wy - 9.5 * bs, 40 * bs, 9.5 * bs); if (wy - 9.5 * bs > 0) { c.fillStyle = '#20363d'; c.fillRect(0, 0, W, wy - 9.5 * bs + 1); }
    const ex = clamp(G.heat * .8 + G.cheer, 0, 1);
    for (const q of CROWD) { const X = PX(q.x, zw), r = .2 * bs; if (X < -r * 2 || X > W + r * 2) continue; const j = RM ? 0 : Math.abs(Math.sin(G.t * (3 + ex * 5) + q.ph)) * (.03 + ex * .26), y = wy - (q.r ? 4.15 : 3.72) * bs - (q.h + j) * bs; c.globalAlpha = q.r ? .72 : .95; c.fillStyle = q.c; c.beginPath(); c.moveTo(X - r * 1.15, y + r * 3); c.quadraticCurveTo(X - r * 1.1, y + r * .8, X, y + r * .8); c.quadraticCurveTo(X + r * 1.1, y + r * .8, X + r * 1.15, y + r * 3); c.fill(); if (ex > .45) { c.strokeStyle = q.s; c.lineWidth = r * .45; c.lineCap = 'round'; c.beginPath(); c.moveTo(X - r, y + r * 1.3); c.lineTo(X - r * 1.4, y - r * (.4 + ex)); c.moveTo(X + r, y + r * 1.3); c.lineTo(X + r * 1.4, y - r * (.4 + ex)); c.stroke(); } c.fillStyle = q.s; c.beginPath(); c.arc(X, y, r * .82, 0, TAU); c.fill(); c.fillStyle = q.k; c.beginPath(); c.arc(X, y - r * .14, r * .86, Math.PI * .98, TAU * 1.01); c.fill(); }
    c.globalAlpha = 1; c.fillStyle = '#d9b27a'; c.fillRect(0, wy - 3.35 * bs, W, .34 * bs); c.fillStyle = '#a57c48'; c.fillRect(0, wy - 3.05 * bs, W, .08 * bs);
    if (G.heat > .02) { c.fillStyle = `rgba(14,10,34,${G.heat * .42})`; c.fillRect(0, 0, W, wy); }
    // 光のすじ
    c.save(); c.globalCompositeOperation = 'lighter'; for (let i = 0; i < 8; i++) { const X = PX(-20 + 2.7 + i * 5, zw); if (X < -W * .5 || X > W * 1.4) continue; const g = c.createLinearGradient(0, wy - 7 * bs, 0, wy + s * .6); g.addColorStop(0, 'rgba(255,214,150,.17)'); g.addColorStop(1, 'rgba(255,214,150,0)'); c.fillStyle = g; c.beginPath(); c.moveTo(X - bs * 1.4, wy - 7.4 * bs); c.lineTo(X + bs * 1.4, wy - 7.4 * bs); c.lineTo(X + bs * 4.6, wy + s * .7); c.lineTo(X + bs * .8, wy + s * .7); c.fill(); } c.restore();
    // ゆか
    let g = c.createLinearGradient(0, wy, 0, H); g.addColorStop(0, '#8d5f32'); g.addColorStop(.35, '#b98148'); g.addColorStop(1, '#d9a262'); c.fillStyle = g; c.fillRect(-10, wy, W + 20, H - wy + 10);
    floorShape(c, -9, 9, 4.5, -4.5); g = c.createLinearGradient(0, PY(0, 4.5), 0, PY(0, -4.5)); g.addColorStop(0, '#c2703f'); g.addColorStop(1, '#ea9a5b'); c.fillStyle = g; c.fill(); floorShape(c, -3, 3, 4.5, -4.5); c.fillStyle = 'rgba(150,60,24,.16)'; c.fill();
    c.strokeStyle = 'rgba(80,38,12,.17)'; c.lineWidth = 1; c.beginPath(); for (let z = -6; z < 9; z += .55) { const y = PY(0, z); if (y > H) continue; c.moveTo(0, y); c.lineTo(W, y); } c.stroke(); c.beginPath(); for (let i = 0; i < 90; i++) { const z = -6 + (i % 27) * .55, x = -20 + (i * 7.31 % 40), a = PX(x, z), b = PX(x, z + .55); if (a < 0 || a > W) continue; c.moveTo(a, PY(0, z)); c.lineTo(b, PY(0, z + .55)); } c.stroke();
    // 反射：窓と壁
    c.save(); c.beginPath(); c.rect(0, wy, W, H - wy); c.clip(); c.globalAlpha = .13; c.translate(0, wy); c.scale(1, -.42); c.drawImage(BG, PX(-20, zw), -9.5 * bs, 40 * bs, 9.5 * bs); c.restore();
    g = c.createLinearGradient(0, wy, 0, H); g.addColorStop(0, 'rgba(255,236,200,0)'); g.addColorStop(.5, 'rgba(255,240,210,.12)'); g.addColorStop(1, 'rgba(255,240,210,0)'); c.fillStyle = g; c.fillRect(0, wy, W, H - wy);
    // ライン
    c.fillStyle = '#fff8ea'; const ln = (x, w) => { floorShape(c, x - w, x + w, 4.5, -4.5); c.fill(); }; ln(-9, .035); ln(9, .035); ln(-3, .03); ln(3, .03); ln(0, .03); floorShape(c, -9, 9, 4.53, 4.46); c.fill(); floorShape(c, -9, 9, -4.46, -4.53); c.fill();
    for (const m of G.marks) { c.strokeStyle = `rgba(40,20,14,${m.a})`; c.lineWidth = Math.max(1, .035 * s); c.lineCap = 'round'; const X = PX(m.x, m.z), Y = PY(0, m.z); c.beginPath(); c.moveTo(X - m.l * s * .5, Y + m.r * 2); c.quadraticCurveTo(X, Y - 1.5, X + m.l * s * .5, Y - m.r); c.stroke(); }
    // 落ちる場所
    guide(c, s);
    // 反射：選手とボール
    c.save(); c.globalAlpha = .17; for (const p of G.P) { c.save(); const k = persp(p.z) * s; c.translate(PX(p.x, p.z), PY(0, p.z)); c.scale(k, k * .8); drawP(c, p, true); c.restore(); } if (G.B.y < 3) { c.globalAlpha = .2 * (1 - B.y / 3); const r = K.BD * s; c.drawImage(BALL, PX(B.x, 0) - r, PY(0, 0) + B.y * s * .8 - r, r * 2, r * 2); } c.restore();
    // かげ
    for (const p of G.P) { const k = clamp(1 - p.y * .5, .4, 1), X = PX(p.x + .07 + p.y * .15, p.z), Y = PY(0, p.z), w = (p.act === 'dive' ? .8 : .42) * s * (1.1 - k * .1); c.fillStyle = `rgba(50,20,10,${.36 * k})`; c.beginPath(); c.ellipse(X, Y + 1, w, .1 * s, 0, 0, TAU); c.fill(); c.fillStyle = `rgba(50,20,10,${.22 * k})`; c.beginPath(); c.ellipse(X, Y + 1, w * .6, .06 * s, 0, 0, TAU); c.fill(); }
    { const k = clamp(1 - B.y * .13, .25, 1); c.fillStyle = `rgba(40,14,8,${.5 * k})`; c.beginPath(); c.ellipse(PX(B.x + B.y * .02, 0), PY(0, 0) + 1, (.13 + B.y * .02) * s, (.045 + B.y * .007) * s, 0, 0, TAU); c.fill(); }
    netD(c, s, 1);
    const ord = G.P.slice().sort((a, b) => b.z - a.z); for (const p of ord) { const k = persp(p.z) * s, X = PX(p.x, p.z), Y = PY(0, p.z); if (X < -s * 2 || X > W + s * 2) continue; c.save(); c.translate(X, Y); c.scale(k, -k); drawP(c, p, false); c.restore(); }
    netD(c, s, 0);
    for (const q of G.dust) { c.fillStyle = `rgba(255,240,215,${.42 * (1 - q.t / q.l)})`; c.beginPath(); c.arc(PX(q.x, -.4), PY(q.y, -.4), (.03 + q.t * .2) * s, 0, TAU); c.fill(); }
    ballD(c, s); hud(c, s); c.restore();
    if (G.flash > .02 && !RM) { c.setTransform(DPR, 0, 0, DPR, 0, 0); c.fillStyle = `rgba(255,250,230,${G.flash * .22})`; c.fillRect(0, 0, W, H); }
  }
  function netX(y, z) { const u = clamp((y - (NET - 1)) / 1, 0, 1); return G.net * .16 * Math.sin(u * Math.PI * .8 + .3) * (1 - Math.abs(z) / 5.4) + Math.sin(G.t * 1.3 + z) * .006; }
  function netD(c, s, far) {
    const z0 = far ? 4.75 : 0, z1 = far ? 0 : -4.75, pole = z => { const a = [PX(0, z), PY(0, z)], b = [PX(0, z), PY(NET + .12, z)], w = .055 * s * persp(z); const g = c.createLinearGradient(a[0] - w, 0, a[0] + w, 0); g.addColorStop(0, '#dfe6e6'); g.addColorStop(.35, '#ffffff'); g.addColorStop(1, '#5d6b72'); c.fillStyle = g; c.fillRect(a[0] - w, b[1], w * 2, a[1] - b[1]); c.fillStyle = '#1b6d74'; c.fillRect(a[0] - w * 1.5, PY(1.5, z), w * 3, a[1] - PY(1.5, z)); c.fillStyle = 'rgba(255,255,255,.22)'; c.fillRect(a[0] - w * 1.1, PY(1.45, z), w * .7, a[1] - PY(1.45, z)); };
    if (far) pole(z0); const N = 10, M = 9; c.strokeStyle = far ? 'rgba(20,24,30,.42)' : 'rgba(20,24,30,.55)'; c.lineWidth = Math.max(.6, .011 * s); c.beginPath();
    for (let i = 0; i <= N * 2; i++) { const z = lerp(z0, z1, i / N / 2); for (let j = 0; j <= 4; j++) { const y = NET - j / 4, X = PX(netX(y, z), z), Y = PY(y, z); j ? c.lineTo(X, Y) : c.moveTo(X, Y); } } for (let j = 0; j <= M; j++) { const y = NET - j / M; for (let i = 0; i <= 6; i++) { const z = lerp(z0, z1, i / 6), X = PX(netX(y, z), z), Y = PY(y, z); i ? c.lineTo(X, Y) : c.moveTo(X, Y); } } c.stroke();
    const band = (ya, yb, col) => { c.fillStyle = col; c.beginPath(); for (let i = 0; i <= 6; i++) { const z = lerp(z0, z1, i / 6); c.lineTo(PX(netX(ya, z), z), PY(ya, z)); } for (let i = 6; i >= 0; i--) { const z = lerp(z0, z1, i / 6); c.lineTo(PX(netX(yb, z), z) + .035 * s, PY(yb, z)); } c.closePath(); c.fill(); }; band(NET + .01, NET - .07, '#fffdf4'); band(NET - .95, NET - 1, '#e8e4d8');
    const az = far ? 4.5 : -4.5, seg = 8; for (let i = 0; i < seg; i++) { c.strokeStyle = i % 2 ? '#fff' : '#e03a2f'; c.lineWidth = Math.max(1.4, .03 * s * persp(az)); c.lineCap = 'butt'; c.beginPath(); c.moveTo(PX(0, az), PY(NET - 1 + 1.8 * i / seg, az)); c.lineTo(PX(0, az), PY(NET - 1 + 1.8 * (i + 1) / seg, az)); c.stroke(); } if (!far) pole(z1);
  }
  function ballD(c, s) {
    const B = G.B, r = K.BD * s, X = PX(B.x, 0), Y = PY(B.y, 0), n = B.tr.length;
    if (n > 8 && (B.hot || G.heat > .3)) { c.lineCap = 'round'; for (let i = 2; i < n; i += 2) { const u = i / n; c.strokeStyle = B.hot ? `rgba(255,${120 + 120 * u | 0},60,${u * .55})` : `rgba(255,236,180,${u * .3 * G.heat})`; c.lineWidth = r * 2 * u * .9; c.beginPath(); c.moveTo(PX(B.tr[i - 2], 0), PY(B.tr[i - 1], 0)); c.lineTo(PX(B.tr[i], 0), PY(B.tr[i + 1], 0)); c.stroke(); } }
    c.save(); c.translate(X, Y); const v = spd(), st = RM ? 1 : 1 + clamp((v - 9) / 40, 0, .22), a = Math.atan2(-B.vy, B.vx); c.rotate(a); c.scale(st, 1 / st); c.rotate(-a); c.save(); c.rotate(B.rot); c.drawImage(BALL, -r, -r, r * 2, r * 2); c.restore(); c.drawImage(SHADE, -r, -r, r * 2, r * 2); c.restore();
  }
  function curP() { const T = G.T; if (G.ph === 'serve' || G.ph === 'toss') return human(G.serve) ? G.sp : null; if (G.ph !== 'rally' || T.who === null || !human(T.s)) return null; return G.P[T.who]; }
  function guide(c, s) {
    const T = G.T; if (G.ph !== 'rally') return; const B = G.B, p = T.who === null ? null : G.P[T.who], hu = human(T.s); let e = T.n >= 2 && p ? hitPt() : meet(T.n); if (Math.abs(e.x) > 12) return;
    const X = PX(e.x, 0), Y = PY(0, 0), k = clamp(1 - e.t / 1.6, .1, 1), col = hu ? '255,226,92' : '255,255,255'; c.lineWidth = Math.max(1.5, .05 * s); c.strokeStyle = `rgba(${col},${hu ? .95 : .4})`; const r = (.34 + e.t * .32) * s; c.beginPath(); c.ellipse(X, Y, r, r * .24, 0, 0, TAU); c.stroke(); c.fillStyle = `rgba(${hu ? '70,20,5' : '50,20,10'},${.18 + .34 * k})`; c.beginPath(); c.ellipse(X, Y, .34 * s, .34 * s * .24, 0, 0, TAU); c.fill();
    if (hu && T.n === 0 && outBy() > .05 && G.lv.wf > 1.1) txt(c, 'アウト！ さわらない', clamp(X, 74, W - 74), Y - 1.75 * s, '900 ' + (W < 560 ? 15 : 19) + F, '#9fe8ff', 'center', 4);
  }
  function ring(c, x, y, t, col, s, full) { const X = PX(x, 0), Y = PY(y, 0), r0 = .22 * s, near = Math.abs(t) < .07; c.lineWidth = Math.max(2, .045 * s); c.strokeStyle = near ? '#fff' : col; c.globalAlpha = .95; c.beginPath(); c.arc(X, Y, r0, 0, TAU); c.stroke(); if (t > 0 && t < full) { c.globalAlpha = clamp(1.25 - t / full, .15, 1); c.lineWidth = Math.max(1.6, .03 * s); c.beginPath(); c.arc(X, Y, r0 + t * 1.5 * s, 0, TAU); c.stroke(); } if (near) { c.globalAlpha = .35; c.fillStyle = col; c.beginPath(); c.arc(X, Y, r0 * 1.25, 0, TAU); c.fill(); } c.globalAlpha = 1; }
  function txt(c, s, x, y, f, col, al, st) { c.font = f; c.textAlign = al || 'center'; c.textBaseline = 'middle'; if (st) { c.lineWidth = st; c.strokeStyle = 'rgba(30,14,20,.86)'; c.lineJoin = 'round'; c.strokeText(s, x, y); } c.fillStyle = col; c.fillText(s, x, y); }
  const F = 'px "Hiragino Maru Gothic ProN","BIZ UDPGothic","Yu Gothic UI",system-ui,sans-serif';
  function hud(c, s) {
    const p = curP(), T = G.T, sm = W < 560;
    if (p) {           // 今うごかす選手の三角と、タイミングの輪
      const y = PY(p.y + 2.28, p.z) - 6 + Math.sin(G.t * 6) * 2, X = PX(p.x, p.z), col = p.s ? '#7ff0e0' : '#ffe25c'; if (p.act !== 'air') { c.fillStyle = col; c.strokeStyle = 'rgba(30,14,20,.7)'; c.lineWidth = 2; c.beginPath(); c.moveTo(X - 7, y - 9); c.lineTo(X + 7, y - 9); c.lineTo(X, y + 1); c.closePath(); c.stroke(); c.fill(); }
      if (G.ph === 'toss') { const t = tAt(2.4); if (t !== null && !p.cont) ring(c, G.B.x + G.B.vx * t, 2.4, t, col, s, .8); }
      if (G.ph === 'rally' && !p.cont) {
        if (T.n < 2) { const e = meet(T.n); ring(c, e.x, e.y, e.t, col, s, .8); const d = e.x - p.f * (e.y > 2 ? .1 : .4) - p.x; if (Math.abs(d) > .7) { const Y = PY(1.15, p.z), dr = Math.sign(d), x0 = X + dr * .55 * s; c.fillStyle = col; for (let i = 0; i < 3; i++) { c.globalAlpha = .35 + .65 * (Math.sin(G.t * 9 - i * 1.1) > 0); const q = x0 + dr * i * 11; c.beginPath(); c.moveTo(q, Y - 8); c.lineTo(q + dr * 9, Y); c.lineTo(q, Y + 8); c.fill(); } c.globalAlpha = 1; } }
        else if (p.y === 0) { const h = hitPt(), tj = h.t - .49; if (p.act !== 'plant' && h.t > .16) { if (tj < .9) ring(c, p.x, .25, Math.max(tj, 0), '#8fffb0', s, .9); } }
        else if (p.sw === null) { const t = bestT(p), h = hitPt(); if (t !== null) ring(c, G.B.x + G.B.vx * t, G.B.y + G.B.vy * t - 4.9 * t * t, Math.max(0, t - .085), '#ffb03c', s, .5); aimD(c, s, p, h); }
      }
    }
    if (G.o.demo) G.pops = [];
    for (const q of G.pops) { const a = q.t < .12 ? q.t / .12 : 1, o = q.t > .7 ? 1 - (q.t - .7) / .3 : 1, z = (q.big ? (sm ? 19 : 26) : (sm ? 14 : 18)) * (.6 + .4 * a + .25 * Math.sin(a * Math.PI)); c.globalAlpha = o; const tw = z * q.s.length * .5; txt(c, q.s, clamp(PX(q.x, 0), tw + 6, W - tw - 6), Math.max(sm ? 66 : 84, PY(q.y, 0) - q.t * 22), '900 ' + z + F, q.c, 'center', z * .28); } c.globalAlpha = 1;
    // 得点板
    const bw = sm ? 176 : 232, bh = sm ? 32 : 42, bx = W / 2 - bw / 2, by = 8, fs = sm ? 21 : 28; rr(c, bx, by, bw, bh, 9); c.fillStyle = 'rgba(20,18,30,.86)'; c.fill(); c.strokeStyle = 'rgba(255,235,200,.35)'; c.lineWidth = 1.5; c.stroke();
    const nm = human(0) && human(1) ? ['1P', '2P'] : G.o.demo ? ['CPU', 'CPU'] : ['きみ', 'あいて']; for (const i of [0, 1]) { const X = i ? bx + bw - 4 : bx + 4, w = sm ? 34 : 44; rr(c, i ? bx + bw / 2 + 5 : bx + bw / 2 - 5 - w, by + 3, w, bh - 6, 5); c.fillStyle = '#0c0b13'; c.fill(); txt(c, String(G.sc[i]), i ? bx + bw / 2 + 5 + w / 2 : bx + bw / 2 - 5 - w / 2, by + bh / 2 + 1, '900 ' + fs + F, i ? '#7ff0e0' : '#ff9a72'); txt(c, nm[i], X + (i ? -1 : 1) * (sm ? 24 : 30), by + bh / 2 + 1, '800 ' + (sm ? 11.5 : 14) + F, '#fff'); if (G.serve === i && G.ph !== 'over') { c.fillStyle = '#ffd447'; c.beginPath(); c.arc(X + (i ? -1 : 1) * 5, by + 7, 3, 0, TAU); c.fill(); } }
    if (G.rally > 0 && G.ph !== 'over') { const h = clamp(G.rally / 10, 0, 1), z = (sm ? 15 : 19) + h * (sm ? 9 : 12); txt(c, 'ラリー ' + G.rally, W / 2, by + bh + 8 + z * .6, '900 ' + z + F, h > .7 ? '#ffd447' : '#fff', 'center', z * .25); }
    if (G.call && G.ph !== 'over' && !G.o.demo) { const q = G.call, a = clamp(q.t / .15, 0, 1) * clamp((2.6 - q.t) / .4, 0, 1), w = sm ? 126 : 168, hh = sm ? 56 : 70, X = q.s ? W - w - 8 : 8, Y = by + bh + (sm ? 38 : 34); c.globalAlpha = a; rr(c, X, Y, w, hh, 9); c.fillStyle = 'rgba(255,250,238,.95)'; c.fill(); c.fillStyle = TEAM[q.s].c; rr(c, X, Y, 5, hh, 2); c.fill(); const f1 = sm ? 11.5 : 14; txt(c, '打点 ' + q.h.toFixed(2) + ' m', X + 12, Y + hh * .2, '900 ' + (f1 + 1.5) + F, '#2b1c1c', 'left'); txt(c, '入る窓 ' + q.w.toFixed(1) + '°', X + 12, Y + hh * .51, '800 ' + f1 + F, q.w < 4 ? '#c92a2a' : '#0b6e5c', 'left'); txt(c, (AIMN[q.aim]) + ' ' + Math.round(q.v * 3.6) + 'km/h', X + 12, Y + hh * .81, '700 ' + (f1 - 1) + F, '#5d4a44', 'left'); c.globalAlpha = 1; }
    if (G.ph === 'dead' && !G.o.demo) { const u = clamp(G.pt / .18, 0, 1), z = (sm ? 25 : 38) * (1.5 - .5 * ez(u)), y = H * .43; c.globalAlpha = u; const col = G.wside ? '#7ff0e0' : '#ffb08c'; c.fillStyle = 'rgba(20,14,26,.62)'; c.fillRect(0, y - z * 1.05, W, z * 2.35); txt(c, G.why, W / 2, y - z * .1, '900 ' + z + F, '#fff'); txt(c, nm[G.wside] + 'の ポイント', W / 2, y + z * .82, '800 ' + z * .5 + F, col); c.globalAlpha = 1; }
  }
  function aimD(c, s, p, h) { const d = aimOf(dirOf(p)), opt = { near: 4.4, mid: 6.2, deep: 8.2, feint: 2.7 }; for (const k in opt) { const on = k === d, x = p.f * opt[k], X = PX(x, 0), Y = PY(0, 0); c.fillStyle = on ? 'rgba(255,120,60,.95)' : 'rgba(255,255,255,.4)'; c.beginPath(); c.ellipse(X, Y, .3 * s, .08 * s, 0, 0, TAU); c.fill(); if (on) { c.strokeStyle = 'rgba(255,190,90,.8)'; c.setLineDash([5, 6]); c.lineWidth = 2; c.beginPath(); c.moveTo(PX(h.x, 0), PY(h.y, 0)); c.quadraticCurveTo(PX((h.x + x) / 2, 0), PY(k === 'feint' ? 4.6 : 1.9, 0), X, Y); c.stroke(); c.setLineDash([]); } } }
  function rr(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }

  // ---------- 音（はじめは消音） ----------
  let AC = null, son = false, amb = null, nb = null;
  function audio() { if (AC) return; const A = window.AudioContext || window.webkitAudioContext; if (!A) return; AC = new A(); nb = AC.createBuffer(1, AC.sampleRate, AC.sampleRate); const d = nb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; const n = AC.createBufferSource(); n.buffer = nb; n.loop = true; const f = AC.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 620; f.Q.value = .5; amb = AC.createGain(); amb.gain.value = 0; n.connect(f); f.connect(amb); amb.connect(AC.destination); n.start(); }
  function tone(f0, f1, t, v, ty, dl) { const n = AC.currentTime + (dl || 0), o = AC.createOscillator(), g = AC.createGain(); o.type = ty || 'sine'; o.frequency.setValueAtTime(f0, n); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), n + t); g.gain.setValueAtTime(v, n); g.gain.exponentialRampToValueAtTime(.001, n + t); o.connect(g); g.connect(AC.destination); o.start(n); o.stop(n + t + .02); }
  function nz(fr, q, t, v, dl) { const n = AC.currentTime + (dl || 0), s = AC.createBufferSource(), f = AC.createBiquadFilter(), g = AC.createGain(); s.buffer = nb; f.type = 'bandpass'; f.frequency.value = fr; f.Q.value = q; g.gain.setValueAtTime(v, n); g.gain.exponentialRampToValueAtTime(.001, n + t); s.connect(f); f.connect(g); g.connect(AC.destination); s.start(n, Math.random() * .5); s.stop(n + t + .02); }
  function snd(k) {
    if (HEAD || !son || !AC || G.o.demo) return; if (k === 'dig') { tone(210, 90, .12, .4); nz(700, 1, .06, .25); } else if (k === 'dig2') { tone(170, 60, .2, .6); nz(500, .8, .12, .5); } else if (k === 'set') { tone(330, 220, .07, .2); nz(1500, 1.5, .04, .16); } else if (k === 'spike') { tone(240, 45, .24, .8, 'triangle'); nz(1900, .5, .09, .9); nz(420, .7, .2, .5); } else if (k === 'hit' || k === 'hit2') { tone(220, 70, .16, .5); nz(1200, .7, .07, .45); } else if (k === 'block') { tone(300, 80, .16, .6, 'square'); nz(900, .8, .1, .7); } else if (k === 'net') nz(300, .6, .3, .45); else if (k === 'bounce') { tone(130, 60, .13, .45); nz(300, 1, .06, .25); } else if (k === 'squeak') { if (Math.random() < .7) tone(1500 + Math.random() * 700, 2300, .06, .035, 'triangle'); } else if (k === 'land') { tone(90, 50, .1, .3); } else if (k === 'whoosh') nz(900, .8, .13, .22); else if (k === 'toss') nz(600, .7, .08, .1); else if (k === 'whistle') { tone(2350, 2300, .22, .13, 'square'); tone(2420, 2380, .22, .1, 'square'); } else if (k === 'crowd') { for (let i = 0; i < 9; i++) nz(1200 + Math.random() * 900, 1, .05, .3, i * .08 + Math.random() * .05); } else if (k === 'drum') { tone(110, 55, .16, .35); }
  }
  let beat = 0;

  // ---------- 進める ----------
  let live = false, paused = false, vis = true, lastTs = 0, acc = 0, raf = 0;
  function advance(rd) {
    rd = Math.min(rd, .05); if (G.stop > 0) { G.stop -= rd; return; } if (G.slowT > 0) G.slowT -= rd; const air = G.P.some(p => human(p.s) && p.act === 'air' && p.air === 'spike' && p.sw === null), tgt = G.slowT > 0 ? .5 : air && !RM ? .82 : 1; G.slow += (tgt - G.slow) * (tgt < G.slow ? 1 : 1 - Math.exp(-rd * 9));
    acc += rd * (G.o.demo ? .8 : G.lv.sp) * G.slow; let n = 0; while (acc >= 1 / 120 && n++ < 12) { step(1 / 120); acc -= 1 / 120; } if (n >= 12) acc = 0; G.shake *= Math.exp(-rd * 9); G.flash *= Math.exp(-rd * 13); camera(rd);
    if (AC && amb) { amb.gain.value = son && live ? .012 + G.heat * .05 + G.cheer * .06 : 0; if (son && live && G.ph === 'rally' && G.heat > .25) { beat -= rd; if (beat <= 0) { beat = .52 - G.heat * .2; snd('drum'); } } }
    if (G.over && live) finish(); else if (G.over && !live && G.pt > 1.2) demo();
  }
  function loop(ts) { raf = 0; if (paused || !vis || document.hidden) return; const rd = lastTs ? (ts - lastTs) / 1000 : 0; lastTs = ts; advance(rd); draw(); ui(); raf = requestAnimationFrame(loop); }
  function wake() { lastTs = 0; if (!raf && !paused && vis && !document.hidden) raf = requestAnimationFrame(loop); }
  function demo() { newMatch({ level: 1, pts: 5, demo: true }); live = false; camera(0, true); }

  // ---------- 設定・記録 ----------
  let lvl = 0, two = false, pts = 5; const KEY = 'simulab:volleyball-game:1'; let sv = { best: [0, 0, 0], win: [0, 0, 0], streak: 0, top: 0 };
  try { const q = JSON.parse(localStorage.getItem(KEY)); if (q && q.best) sv = Object.assign(sv, q); } catch (e) { }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(sv)); } catch (e) { } };
  function recUi() { $('rB').textContent = Math.max(...sv.best) + '回'; $('rW').textContent = sv.win.join('・'); $('rS').textContent = sv.streak + '連勝'; $('rT').textContent = sv.top ? sv.top.toFixed(2) + ' m' : '—'; }
  function start() {
    newMatch({ level: lvl, pts, who: two ? ['human', 'human'] : ['human', 'ai'] }); live = true; paused = false; done = false; $('vbRes').hidden = true; $('vbPlay').hidden = true; $('vbMenu').hidden = true; $('vbC1').hidden = two; $('vbC2').hidden = !two; $('vbPause').hidden = false; $('vbPause').textContent = '⏸'; camera(0, true); lastLab = ''; msg(two ? '左の1Pと、右の2Pで対戦。ラリーが長いほど、タイミングがきびしくなるよ。' : ''); wake();
    const r = $('vbWrap').getBoundingClientRect(), hd = document.querySelector('.site-header'), hh = hd ? hd.getBoundingClientRect().height : 0, need = r.height + 175; if (r.top < hh || r.top + need > innerHeight) window.scrollTo({ top: scrollY + r.top - hh - 14, behavior: 'auto' });
  }
  let done = false, lastRes = null;
  function finish() {
    if (done || G.pt < .5) return; done = true; const st = G.stat[0], w = G.win === 0, nb2 = !two && G.best > sv.best[lvl]; if (!two) { sv.best[lvl] = Math.max(sv.best[lvl], G.best); if (w) { sv.win[lvl]++; sv.streak++; } else sv.streak = 0; } sv.top = Math.max(sv.top, st.top); save(); recUi();
    lastRes = { w, sc: G.sc.slice(), best: G.best, top: st.top, fast: st.fast * 3.6, perf: st.perf, hits: st.hits, win: st.wn ? st.wsum / st.wn : 0, lvl, two };
    $('resT').textContent = two ? (w ? '1P の かち！' : '2P の かち！') : w ? 'かった！' : 'おしい！ もう1回'; $('resT').className = w || two ? 'w' : 'l'; $('resS').textContent = G.sc[0] + ' - ' + G.sc[1]; $('resG').innerHTML = [['いちばん長いラリー', G.best + '回' + (nb2 ? ' 🎉' : '')], ['ぴったり', st.perf + ' / ' + st.hits + '回'], ['さいこう打点', st.top ? st.top.toFixed(2) + ' m' : '—'], ['入る窓の平均', st.wn ? (st.wsum / st.wn).toFixed(1) + '°' : '—']].map(q => '<div><span>' + q[0] + '</span><b>' + q[1] + '</b></div>').join('');
    $('resN').hidden = two || lvl > 1 || !w; $('vbRes').hidden = false; $('vbC1').hidden = $('vbC2').hidden = true; $('vbMenu').hidden = false; $('vbPause').hidden = true; if (st.top) { lb.h = +clamp(st.top, 2, 3.6).toFixed(2); $('lNote').hidden = false; $('lNote').textContent = 'いまの試合の さいこう打点 ' + st.top.toFixed(2) + ' m を、この実験に入れました。'; labUi(true); }
    msg(w ? 'つぎは、もっと長いラリーをめざそう。' : 'コツ：トスのあと、緑の輪が小さくなったら「ジャンプ」。いちばん高い所で「スパイク」。');
  }
  const msg = s => { if ($('vbMsg').textContent !== s) $('vbMsg').textContent = s; };

  function label(s) {
    const T = G.T; if (G.ph === 'serve') return G.serve === s ? ['サーブ', 'ボールを なげる', 'a'] : ['まつ', 'あいての サーブ', '']; if (G.ph === 'toss') return G.serve === s ? ['うつ！', '輪が かさなったら', 'c'] : ['まつ', 'サーブが くるよ', '']; if (G.ph !== 'rally') return ['…', '', ''];
    if (T.s !== s) return T.n === 2 ? ['ブロック', 'あいてが とんだら', 'd'] : ['まつ', T.n ? 'トスを 見よう' : '', '']; const p = T.who === null ? null : G.P[T.who]; if (!p) return ['…', '', '']; if (T.n === 0) return ['レシーブ', '影へ 動いて', 'a']; if (T.n === 1) return ['トス', '前へ はらうと 速いトス', 'b']; return p.y > 0 ? ['スパイク！', '向きで コース', 'c'] : ['ジャンプ', '緑の輪が 小さくなったら', 'e'];
  }
  const HINT = { 'サーブ': 'ボタンを1回で ボールを上へ。もう1回で うつ。', 'うつ！': 'ボールが輪と かさなった所で、もう1回！', 'レシーブ': '黄色い輪へ動いて、ボールが輪に入ったらおす。', 'トス': '頭の上の輪に入ったらおす。前へはらうと、速いトス。', 'ジャンプ': '足もとの緑の輪が小さくなったら、ジャンプ！', 'スパイク！': 'いちばん高い所で！ →おく ←手前 ↑フェイント', 'ブロック': 'あいてがとんだら、おしてブロック。まにあわなくても、うしろの人がひろうよ。' };
  let lastLab = '';
  function ui() {
    if (!live || done) return; const L = [0, 1].map(label), k = L.map(q => q[0]).join(); if (k === lastLab) return; lastLab = k;
    for (const [id, s] of two ? [['hB1', 0], ['hB2', 1]] : [['hB0', 0]]) { const b = $(id); b.innerHTML = '<b>' + L[s][0] + '</b><small>' + L[s][1] + '</small>'; b.dataset.k = L[s][2]; } if (!two && HINT[L[0][0]]) msg(HINT[L[0][0]]);
  }

  // ---------- 入力 ----------
  const okP = () => live && !paused && !done;
  function tapBtn(el, s) {
    let id = null, sx = 0, sy = 0; el.addEventListener('pointerdown', e => { e.preventDefault(); if (!okP()) return; id = e.pointerId; sx = e.clientX; sy = e.clientY; try { el.setPointerCapture(id); } catch (x) { } const c = ctl[s()]; c.fx = c.fy = 0; press(s()); el.classList.add('dn'); });
    el.addEventListener('pointermove', e => { if (e.pointerId !== id) return; const dx = e.clientX - sx, dy = e.clientY - sy, d = Math.hypot(dx, dy); if (d > 10) { const c = ctl[s()]; c.fx = dx / d; c.fy = -dy / d; c.ft = G.t; } });
    const up = e => { if (e.pointerId === id) { id = null; el.classList.remove('dn'); } }; el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); el.addEventListener('contextmenu', e => e.preventDefault()); el.addEventListener('click', e => { if (e.detail === 0 && okP()) press(s()); });
  }
  function pad(el, s) {
    let id = null, ox = 0, oy = 0; const kn = el.querySelector('i'); const mv = e => { const r = el.getBoundingClientRect(), R0 = Math.min(38, r.width * .3), dx = clamp((e.clientX - ox) / R0, -1, 1), dy = clamp((e.clientY - oy) / R0, -1, 1), c = ctl[s]; c.ax = Math.abs(dx) < .18 ? 0 : dx; c.ay = Math.abs(dy) < .3 ? 0 : -dy; kn.style.transform = 'translate(' + dx * 24 + 'px,' + dy * 14 + 'px)'; };
    el.addEventListener('pointerdown', e => { e.preventDefault(); id = e.pointerId; try { el.setPointerCapture(id); } catch (x) { } const r = el.getBoundingClientRect(); ox = r.left + r.width / 2; oy = r.top + r.height / 2; mv(e); }); el.addEventListener('pointermove', e => { if (e.pointerId === id) mv(e); });
    const up = e => { if (e.pointerId !== id) return; id = null; ctl[s].ax = ctl[s].ay = 0; kn.style.transform = ''; }; el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); el.addEventListener('contextmenu', e => e.preventDefault());
  }
  let cvS = 0; cv.addEventListener('pointerdown', e => { const r = cv.getBoundingClientRect(); cvS = two && e.clientX > r.left + r.width / 2 ? 1 : 0; }, true); tapBtn(cv, () => cvS);
  tapBtn($('hB0'), () => 0); tapBtn($('hB1'), () => 0); tapBtn($('hB2'), () => 1); pad($('pd0'), 0); pad($('pd1'), 0); pad($('pd2'), 1);
  const dn = {}; function keys() { const A = two ? [['KeyA', 'KeyD', 'KeyW', 'KeyS'], ['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown']] : [['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'KeyA', 'KeyD', 'KeyW', 'KeyS']]; A.forEach((k, s) => { const v = i => dn[k[i]] || dn[k[i + 4]] ? 1 : 0; ctl[s].ax = v(1) - v(0); ctl[s].ay = v(2) - v(3); }); }
  document.addEventListener('keydown', e => { const g = e.target && e.target.tagName; if (!okP() || e.ctrlKey || e.metaKey || e.altKey || g === 'INPUT' || g === 'TEXTAREA' || g === 'SELECT') return; const c = e.code; if (/^Arrow|^Key[ADWS]$/.test(c)) { dn[c] = 1; keys(); e.preventDefault(); return; } if (c === 'Space' || c === 'Enter' || c === 'KeyF') { e.preventDefault(); if (e.repeat) return; press(two && c === 'Enter' ? 1 : 0); } });
  document.addEventListener('keyup', e => { if (dn[e.code]) { dn[e.code] = 0; keys(); } });
  const pick = (sel, f) => document.querySelectorAll(sel).forEach(b => b.addEventListener('click', () => { document.querySelectorAll(sel).forEach(q => { q.classList.toggle('on', q === b); q.setAttribute('aria-pressed', q === b); }); f(b); }));
  pick('[data-lv]', b => lvl = +b.dataset.lv); pick('[data-md]', b => { two = b.dataset.md === '2'; $('vbK').textContent = two ? K2 : K1; }); pick('[data-pt]', b => pts = +b.dataset.pt);
  const K1 = 'パソコン：← → で動く（A・Dでも）／スペースキーで おす／スパイクのとき → おく・← 手前・↑ フェイント', K2 = 'パソコン：1P＝A・Dで動く＋スペース（W フェイント）／2P＝← →で動く＋Enter（↑ フェイント）'; $('vbK').textContent = K1;
  $('vbPlay').addEventListener('click', start); $('vbStart').addEventListener('click', start); $('resA').addEventListener('click', start); $('resN').addEventListener('click', () => { document.querySelector('[data-lv="' + (lvl + 1) + '"]').click(); start(); });
  $('vbPause').addEventListener('click', () => { paused = !paused; $('vbPause').textContent = paused ? '▶' : '⏸'; $('vbPause').setAttribute('aria-label', paused ? 'つづける' : 'とめる'); if (!paused) wake(); else if (amb) amb.gain.value = 0; });
  $('vbSnd').addEventListener('click', () => { son = !son; if (son) { audio(); if (AC && AC.resume) AC.resume(); } $('vbSnd').textContent = son ? '🔊' : '🔇'; $('vbSnd').setAttribute('aria-pressed', son); });
  if ('IntersectionObserver' in window) new IntersectionObserver(es => { vis = es[0].isIntersecting; if (vis) wake(); }).observe(cv);
  document.addEventListener('visibilitychange', () => { if (document.hidden) { if (amb) amb.gain.value = 0; } else wake(); });

  // ---------- 実験：入る窓 ----------
  const lb = { h: K.L.h, v: K.L.v, d: K.L.d, up: K.L.up, a: 0, net: 0, W: 0, H: 0, t: -1, raf: 0, last: 0, tried: false }; const NETS = [[SRC.NET_M, SRC.HALF, K.R], [SRC.NET_W, SRC.HALF, K.R], [SRC.NET_K, SRC.HALF_K, K.RK]];
  const lwin = h => win(h, lb.v, lb.d, ...NETS[lb.net]);
  let man = null;
  function labUi(rst) {
    const w = lwin(lb.h), w2 = lwin(lb.h + lb.up / 100); if (rst) { lb.a = w.w > 0 ? +((w.lo + w.hi) / 2).toFixed(1) : -10; } $('lH').value = lb.h; $('lV').value = lb.v; $('lD').value = lb.d; $('lU').value = lb.up; $('lA').value = lb.a;
    $('vH').textContent = lb.h.toFixed(2) + ' m'; $('vV').textContent = lb.v + ' m/秒（' + Math.round(lb.v * 3.6) + 'km/h）'; $('vD').textContent = lb.d.toFixed(1) + ' m'; $('vU').textContent = '＋' + lb.up + ' cm'; $('vA').textContent = lb.a.toFixed(1) + '°';
    $('oW').textContent = w.w.toFixed(1) + '°'; $('oW2').textContent = w2.w.toFixed(1) + '°'; $('oD').textContent = (w2.w - w.w >= 0 ? '＋' : '−') + Math.abs(w2.w - w.w).toFixed(1) + '°'; $('oU').textContent = 'ジャンプ＋' + lb.up + 'cm';
    $('oT').textContent = w.w <= 0 ? 'この高さと速さでは、まっすぐな強打は入りません（窓が0度）。高くとぶか、速さを下げてみよう。' + (w2.w > 0 ? 'あと' + lb.up + 'cm高ければ、' + w2.w.toFixed(1) + '度の窓が開きます。' : '') : '水平から下へ ' + (-w.hi).toFixed(1) + '〜' + (-w.lo).toFixed(1) + '度のあいだなら入ります。あと' + lb.up + 'cm高いと、窓は ' + w2.w.toFixed(1) + '度（' + (w2.w / w.w).toFixed(1) + '倍）になります。'; lb.t = -1; labDraw();
  }
  function labDraw() {
    const c = $('vbLab').getContext('2d'), W = lb.W, H = lb.H; if (!W || !G) return; const [net, half, r] = NETS[lb.net], x0 = -lb.d - 1.25, x1 = half + 1, s = W / (x1 - x0), fy = H - 30, X = x => (x - x0) * s, Y = y => fy - y * s, top = lb.h + lb.up / 100; c.setTransform(DPR, 0, 0, DPR, 0, 0);
    let g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#16303a'); g.addColorStop(1, '#3a5a58'); c.fillStyle = g; c.fillRect(0, 0, W, H); g = c.createLinearGradient(0, fy, 0, H); g.addColorStop(0, '#d58b50'); g.addColorStop(1, '#a9632f'); c.fillStyle = g; c.fillRect(0, fy, W, H - fy); c.fillStyle = '#fff'; c.fillRect(X(0), fy, X(half) - X(0), 3); c.fillRect(X(half) - 2, fy, 4, 9);
    c.strokeStyle = 'rgba(255,255,255,.09)'; c.lineWidth = 1; for (let y = 1; y < 6; y++) { c.beginPath(); c.moveTo(0, Y(y)); c.lineTo(W, Y(y)); c.stroke(); if (Y(y) > 12) txt(c, y + 'm', W - 5, Y(y) - 6, '600 10' + F, 'rgba(255,255,255,.6)', 'right'); }
    const pathOf = (h, a) => { const o = [], q = shot(h, lb.v, lb.d, a, net, half, r), vx = lb.v * Math.cos(a * D2), vy = lb.v * Math.sin(a * D2); for (let i = 0; i <= 26; i++) { const t = q.T * i / 26; o.push([X(vx * t - lb.d), Y(h + vy * t - Gv * t * t / 2)]); } return o; };
    const wedge = (h, w, f, st) => { if (w.w <= 0) return; const a = pathOf(h, w.hi), b = pathOf(h, w.lo).reverse(); c.beginPath(); a.concat(b).forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.closePath(); c.fillStyle = f; c.fill(); c.strokeStyle = st; c.lineWidth = 1.6; c.stroke(); }; const w = lwin(lb.h), w2 = lwin(top); wedge(top, w2, 'rgba(255,170,60,.30)', 'rgba(255,190,90,.95)'); wedge(lb.h, w, 'rgba(70,225,195,.42)', 'rgba(130,255,226,.95)');
    // ネット
    c.strokeStyle = 'rgba(255,255,255,.55)'; c.lineWidth = 1; c.beginPath(); for (let i = 0; i <= 8; i++) { const y = net - i / 8; c.moveTo(X(-.05), Y(y)); c.lineTo(X(.05), Y(y)); } c.stroke(); c.fillStyle = '#e9eef0'; c.fillRect(X(0) - 1.5, Y(net), 3, fy - Y(net)); c.fillStyle = '#fff'; c.fillRect(X(-.06), Y(net), .12 * s, Math.max(3, .07 * s)); txt(c, 'ネット ' + net.toFixed(2) + 'm', X(0) + 7, Y(net * .42), '700 11' + F, '#fff', 'left', 3);
    // 打つ人（ゲームと同じ、関節のある体）
    if (!man) man = mkP(0); man.x = -lb.d - .28; man.y = Math.max(0, lb.h - REACH); man.vy = 0; man.act = 'air'; man.air = 'spike'; man.cont = null; man.fs = 1; const gt = G.t; man.sw = gt - .05; for (let i = 0; i < 50; i++) pose(man, 1 / 60); man.ikw = 1; man.ikx = -lb.d; man.iky = lb.h; c.save(); c.translate(X(man.x), Y(0)); c.scale(s, -s); drawP(c, man, false); c.restore();
    c.strokeStyle = 'rgba(255,255,255,.7)'; c.setLineDash([3, 4]); c.beginPath(); c.moveTo(X(-lb.d), Y(lb.h)); c.lineTo(X(-lb.d) + 74, Y(lb.h)); c.stroke(); c.setLineDash([]); txt(c, '水平', X(-lb.d) + 78, Y(lb.h) - 2, '700 10' + F, '#fff', 'left', 3);
    const q = shot(lb.h, lb.v, lb.d, lb.a, net, half, r), vx = lb.v * Math.cos(lb.a * D2), vy = lb.v * Math.sin(lb.a * D2), te = q.res === 'net' ? q.tn : q.T, t = lb.t < 0 ? 0 : Math.min(lb.t, te); c.strokeStyle = '#fff'; c.lineWidth = 2; c.setLineDash([6, 5]); c.beginPath(); for (let i = 0; i <= 20; i++) { const u = te * i / 20; const a = X(vx * u - lb.d), b = Y(lb.h + vy * u - Gv * u * u / 2); i ? c.lineTo(a, b) : c.moveTo(a, b); } c.stroke(); c.setLineDash([]);
    let bx = vx * t - lb.d, by = lb.h + vy * t - Gv * t * t / 2; if (lb.t > te && q.res === 'net') { const u = Math.min(lb.t - te, .6); bx -= u * .8; by = Math.max(r, by - 5 * u * u); } const br = Math.max(6, K.BD * s); c.save(); c.translate(X(bx), Y(by)); c.save(); c.rotate(Math.max(0, lb.t) * 20); c.drawImage(BALL, -br, -br, br * 2, br * 2); c.restore(); c.drawImage(SHADE, -br, -br, br * 2, br * 2); c.restore();
    const f = W < 500 ? 12 : 15; txt(c, w.w.toFixed(1) + '°', 10, 16, '900 ' + (f + 5) + F, '#8dffe4', 'left', 4); txt(c, '打点 ' + lb.h.toFixed(2) + 'm の窓', 12 + (f + 5) * 2.9, 16, '700 ' + f + F, '#fff', 'left', 3); txt(c, w2.w.toFixed(1) + '°', 10, 16 + f * 1.9, '900 ' + (f + 5) + F, '#ffc46b', 'left', 4); txt(c, '＋' + lb.up + 'cm の窓', 12 + (f + 5) * 2.9, 16 + f * 1.9, '700 ' + f + F, '#fff', 'left', 3);
    if (lb.t > te) { const S = { in: ['入った！', '#ffd447'], net: ['ネット…', '#ff9a8a'], out: ['アウト！', '#ff9a8a'] }[q.res]; txt(c, S[0], W * .68, H * .30, '900 ' + f * 2.3 + F, S[1], 'center', 6); }
    chart(w, w2);
  }
  function chart(w, w2) {
    const e = $('vbCh'), r = e.getBoundingClientRect(), W = r.width, H = r.height; if (!W) return; if (e.width !== Math.round(W * DPR)) { e.width = Math.round(W * DPR); e.height = Math.round(H * DPR); } const c = e.getContext('2d'); c.setTransform(DPR, 0, 0, DPR, 0, 0); c.clearRect(0, 0, W, H); const l = 40, b = 34, tp = 14, a0 = 2, a1 = 3.7; let mx = 5; for (let h = a0; h <= a1; h += .02) mx = Math.max(mx, lwin(h).w); mx = Math.ceil(mx / 5) * 5; const X = h => l + (h - a0) / (a1 - a0) * (W - l - 12), Y = v => H - b - v / mx * (H - b - tp);
    c.strokeStyle = '#e4dccf'; c.lineWidth = 1; const stp = mx > 30 ? 10 : 5; for (let v = 0; v <= mx; v += stp) { c.beginPath(); c.moveTo(l, Y(v)); c.lineTo(W - 12, Y(v)); c.stroke(); txt(c, v + '°', l - 6, Y(v), '600 11' + F, '#5d5148', 'right'); } for (let h = 2; h <= 3.61; h += .4) txt(c, h.toFixed(1) + 'm', X(h), H - b + 12, '600 11' + F, '#5d5148'); txt(c, '打つ高さ', W / 2, H - 7, '700 11' + F, '#5d5148');
    const n = NETS[lb.net][0]; c.setLineDash([4, 4]); c.strokeStyle = '#8a7a6a'; c.beginPath(); c.moveTo(X(n), tp); c.lineTo(X(n), H - b); c.stroke(); c.setLineDash([]); txt(c, 'ネットの高さ', X(n) + 5, tp + 6, '700 10.5' + F, '#6b5b4b', 'left');
    c.beginPath(); for (let h = a0; h <= a1; h += .01) { const x = X(h), y = Y(lwin(h).w); h === a0 ? c.moveTo(x, y) : c.lineTo(x, y); } c.strokeStyle = '#0b8f7c'; c.lineWidth = 3; c.stroke(); for (const [h, q, k] of [[lb.h + lb.up / 100, w2, '#e8861a'], [lb.h, w, '#0b6e5c']]) { c.strokeStyle = k; c.lineWidth = 1.5; c.beginPath(); c.moveTo(X(h), H - b); c.lineTo(X(h), Y(q.w)); c.stroke(); c.fillStyle = k; c.beginPath(); c.arc(X(h), Y(q.w), 6, 0, TAU); c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 2; c.stroke(); }
    txt(c, w.w.toFixed(1) + '°', X(lb.h) - 10, Y(w.w) - 10, '900 13' + F, '#0b6e5c', 'right'); txt(c, w2.w.toFixed(1) + '°', X(lb.h + lb.up / 100) + (X(lb.h) > W * .8 ? -10 : 10), Y(w2.w) + (X(lb.h) > W * .8 ? -12 : 8), '900 13' + F, '#c2600a', X(lb.h) > W * .8 ? 'right' : 'left');
  }
  function labShot() { lb.t = 0; lb.last = 0; if (lb.raf) return; const f = ts => { const d = lb.last ? Math.min(.05, (ts - lb.last) / 1000) : 0; lb.last = ts; lb.t += d * .5; labDraw(); if (lb.t < 1.9) lb.raf = requestAnimationFrame(f); else { lb.raf = 0; } }; lb.raf = requestAnimationFrame(f); const q = shot(lb.h, lb.v, lb.d, lb.a, ...NETS[lb.net]); snd('spike'); return q; }
  for (const [id, k] of [['lH', 'h'], ['lV', 'v'], ['lD', 'd'], ['lU', 'up'], ['lA', 'a']]) $(id).addEventListener('input', e => { lb[k] = +e.target.value; labUi(k !== 'a'); });
  $('lGo').addEventListener('click', labShot); pick('[data-net]', b => { lb.net = +b.dataset.net; if (lb.net === 2) { lb.h = K.L.hk; lb.v = K.L.vk; } else { lb.h = K.L.h; lb.v = K.L.v; } labUi(true); });

  // ---------- シェア ----------
  const shareText = () => lastRes ? 'バレーボールゲームで ' + lastRes.sc.join('-') + (lastRes.two ? '（2人対戦）' : (lastRes.w ? ' でかった！' : ' でまけた…') + '（' + K.LV[lastRes.lvl].nm + '）') + ' いちばん長いラリー' + lastRes.best + '回・さいこう打点' + lastRes.top.toFixed(2) + 'm｜バレーボールゲーム' : 'レシーブ→トス→スパイクをつなぐ バレーボールゲーム｜打点が10cm上がると、入る角度の窓はどれだけ広がる？';
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { size(); camera(0, true); draw(); labDraw(); }, 120); });
  mkBall(); mkBG(); demo(); size(); camera(0, true); recUi(); labUi(true); for (let i = 0; i < 200; i++) step(1 / 120); draw(); wake();

  // ---------- テスト用 ----------
  window.__t = {
    K, SRC, win: (h, v, d, n) => { const q = win(h, v, d, ...NETS[n || 0]); return { lo: q.lo === null ? null : +q.lo.toFixed(3), hi: +q.hi.toFixed(3), w: +q.w.toFixed(3) }; }, shot: (h, v, d, a, n) => shot(h, v, d, a, ...NETS[n || 0]),
    get G() { return G; }, get s() { const p = G.T.who === null ? null : G.P[G.T.who]; return { live, done, ph: G.ph, sc: G.sc.slice(), rally: G.rally, best: G.best, T: Object.assign({}, G.T), act: p && p.act, lab: label(0)[0], cam: +cam.s.toFixed(1), lvl, two, pts, res: lastRes, style: G.style }; },
    lab: () => ({ h: lb.h, v: lb.v, w: lwin(lb.h).w, w2: lwin(lb.h + lb.up / 100).w }), press, ctl, start, meet, tAt, hitPt, bestT, outBy, step: (n) => { for (let i = 0; i < n; i++) step(1 / 120); if (n > 1) draw(); },
    play(par) { G.o.bot = 1; G.par[0] = Object.assign({}, K.AI[1], par || {}); if (two) G.par[1] = G.par[0]; }, freeze(v) { paused = v; if (!v) wake(); }, joints, draw, camTick: camera, cam,
    // 絵なしで n 試合まわす。bot＝人のかわりの自動プレイ（人と同じ判定・操作）。なしなら CPU どうし
    auto(o) { o = Object.assign({ n: 20, level: 0, pts: 5, bot: null }, o); const keep = G; HEAD = true; const R0 = [], sc = [0, 0], why = {}; let secs = 0, w = 0, tops = [], wins = [], blk = 0, sp = 0; for (let i = 0; i < o.n; i++) { newMatch({ level: o.level, pts: o.pts, who: [o.bot ? 'human' : 'ai', 'ai'], bot: !!o.bot, par: [o.bot ? Object.assign({}, K.AI[1], o.bot, { sg: o.bot.sg * K.LV[o.level].sp, re: o.bot.re * K.LV[o.level].sp }) : null, null] }); let g = 0, lp = ''; while (!G.over && g++ < 400000) { step(1 / 120); if (G.ph === 'dead' && lp !== 'dead') why[G.why] = (why[G.why] || 0) + 1; lp = G.ph; } secs += G.t / G.lv.sp; if (G.win === 0) w++; R0.push(...G.rallies); sc[0] += G.sc[0]; sc[1] += G.sc[1]; if (G.stat[0].top) tops.push(G.stat[0].top); wins.push(G.stat[0].wn ? G.stat[0].wsum / G.stat[0].wn : 0); blk += G.stat[0].blk + G.stat[1].blk; sp += G.stat[0].wn + G.stat[1].wn; } HEAD = false; G = keep; for (const s of [0, 1]) ctl[s] = { ax: 0, ay: 0, fx: 0, fy: 0, ft: -9 }; R0.sort((a, b) => a - b); const q = p => R0[Math.min(R0.length - 1, R0.length * p | 0)], av = a => +(a.reduce((x, y) => x + y, 0) / a.length).toFixed(2); return { win: w + '/' + o.n, sc, rallies: R0.length, mean: av(R0), p25: q(.25), p50: q(.5), p75: q(.75), p90: q(.9), max: q(1), ge8: +(R0.filter(x => x >= 8).length / R0.length).toFixed(3), le1: +(R0.filter(x => x <= 1).length / R0.length).toFixed(3), secPerMatch: +(secs / o.n).toFixed(0), top: av(tops), win_deg: av(wins), blkPerSpike: +(blk / sp).toFixed(2), why }; },
  };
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
    js = JS.replace("__CONST__", json.dumps(K, ensure_ascii=False)).replace("__SRC__", json.dumps(SRC, ensure_ascii=False))
    body = BODY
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
    <p class="vb-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
  </div>
{body}
  <p class="vb-note">{esc(NOTE)}</p>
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

<script>{js}</script>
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
