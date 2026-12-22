# -*- coding: utf-8 -*-
"""ドッジボール シミュレーター（2026-12-22・リクエスト「ドッヂボール」）
   sims/dodgeball-game/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_dodgeball_game.py
   ①試合：ななめ上から見た体育館（three.js）。なぞって動く・はじいて投げる・タイミングよく「とる」。内野と外野、パス回し、3対3〜6対6、CPU 3段階、同じ画面で2人。
   ②実験：投げてから届くまでの時間 t = (e^(kd)-1)/(kv) と、「反応の時間＋動く時間」をくらべて、何m はなれていれば とれる・よけられるかを出す。
   人の体は、骨16本を入れた1つの網（SkinnedMesh）を、このファイルの中の式で作っている（絵の素材は使っていない）。
   コートの大きさ・決まりは日本ドッジボール協会、反応の時間は論文2本で確かめた数字＝SRC。それ以外（速さ・ボールの大きさと重さ・判定・点数）は設定（めやす）＝K。
   sims/court-ookisa-3d（いろいろなコートの大きさ）・sims/reaction-test（反応の測定だけ）とは別のページ。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "dodgeball-game"
NAME = "ドッジボール シミュレーター"
CAT = "あそぶ・実験"
REQ = "ドッヂボール"   # 読者のリクエスト（原文のまま）
TITLE = "ドッジボール ゲーム｜とる・よける・はさみうち！3対3〜6対6・2人対戦＋何mはなれていればよけられる？の実験｜シミュラボ"
DESC = ("なぞって動き、はじいて投げ、タイミングよく「とる」！体育館で遊ぶ無料のドッジボールゲーム。内野と外野のパス回しで、はさみうち。3対3〜6対6、強さ3段階、同じ画面の2人対戦も。"
        "実験では、ボールがとどく時間と、反応して動く時間をくらべて「何mはなれていればよけられる？」を計算します。")
OG_T = "ドッジボール\nシミュレーター"
OG_D = "なぞって動く、はじいて投げる、来たボールは「とる」！ 味方の外野とはさみうち。何mはなれていれば、よけられる？"
H1 = "ドッジボール<br>シミュレーター"

# ---------- 設定（めやす）：すべて、このページで決めた値 ----------
K = dict(
    G=9.8, RHO=1.2, R=0.105, M=0.33, CD=0.47, CLMAX=0.3, E=0.72, ROLL=1.1, SPIN=6.0,
    BODY=0.19, REACH=0.56, NEAR=0.62, TURN=0.25,
    VMAX=3.6, ACC=16, LEAP=4.6, RUN=0.4, BOOST=1.15, USP=9.5, UMIN=8.0, UMAX=13.5,
    PERF=0.17, CREC=0.28, SAVE=0.45,
    ML=6.2, MW=5.8, MO=1.6,
    DACC=8.0, HAND=0.2,
    LV=[
        dict(react=0.39, miss=0.20, catch=0.19, jit=0.10, win=0.30, sp=[8.0, 9.2], wind=0.75, think=[1.0, 1.9], go=0.42, cv=0.0, curve=0.0, err=0.22, run=2.5, cut=0.03, slow=0.35, uwin=0.62, ureach=0.80),
        dict(react=0.32, miss=0.11, catch=0.36, jit=0.07, win=0.30, sp=[9.2, 10.9], wind=0.55, think=[0.6, 1.3], go=0.44, cv=0.25, curve=0.5, err=0.13, run=3.0, cut=0.08, slow=0.5, uwin=0.50, ureach=0.70),
        dict(react=0.24, miss=0.05, catch=0.50, jit=0.05, win=0.30, sp=[10.6, 12.6], wind=0.4, think=[0.35, 0.8], go=0.46, cv=0.45, curve=0.8, err=0.09, run=3.4, cut=0.14, slow=0.7, uwin=0.33, ureach=0.60),
    ],
)
# ---------- 出どころのある数字（REFS を開いて確かめたもの） ----------
SRC = dict(
    IN=10, OUT=3,            # 日本ドッジボール協会：内野 10m×10m・外野 3m の幅
    TEAM=12, TMAX=20,        # 同：1チーム12名以上20名以内・試合は12名対12名
    MIN=5, SEC=5, PASS=4,    # 同：試合5分間・5秒ルール・パスは4回まで
    KID=632.03, KIDSD=97.38, KIDN=119,   # Reigal ほか 2019 表1：かんたんな反応の課題の平均と標準偏差（ミリ秒）、10～12さい119人
    ADULT=231, ADULTN=1469,  # Woods ほか 2015：18～65さい1469人の、かんたんな反応時間の平均（ミリ秒）
)

KD = 0.5 * K["RHO"] * math.pi * K["R"] ** 2 * K["CD"] / K["M"]


def t_arr(d, v): return (math.exp(KD * d) - 1) / (KD * v)
def d_for(t, v): return math.log(1 + KD * v * t) / KD


MOVE = math.sqrt(2 * (K["BODY"] + K["R"]) / K["DACC"])
RA = SRC["ADULT"] / 1000
T_C, T_D, T_K = RA + K["HAND"], RA + MOVE, SRC["KID"] / 1000
V0 = 11.0
kmh = lambda v: f"{v * 3.6:.0f}"
LEAD = ("ボールがとどくまでの時間より、「気づいて、体を動かすまで」の時間が短ければ、よけられます。まずは試合！ なぞって動き、はじいて投げ、来たボールは当たる少し前に「とる」。"
        "味方の外野とパスを回して、はさみうちにしましょう。")
NOTE = (f"このシミュレーターは、「{REQ}」というリクエストにこたえて作りました。コートの大きさとおもな決まりは日本ドッジボール協会の説明、反応の時間は2つの論文で確かめた数字です。"
        "ボールの速さ・大きさ・重さ、とれるタイミングのはば、点数は、このページで決めた設定（めやす）です。")


def dist_table():
    body = "".join(f"<tr><td>{v} m/秒（時速{kmh(v)}km）</td><td>{t_arr(5, v):.2f} 秒</td><td>{t_arr(10, v):.2f} 秒</td><td>{d_for(T_C, v):.1f} m</td><td><b>{d_for(T_D, v):.1f} m</b></td></tr>" for v in (6, 8, 10, 12, 14))
    return ('<div class="tbl-scroll"><table><thead><tr><th>投げたときの速さ</th><th>5m先に とどくまで</th><th>10m先に とどくまで</th><th>とるなら 間に合う きょり</th><th>よけられる きょり</th></tr></thead>'
            f"<tbody>{body}</tbody></table></div>")


def rule_table():
    rows = [("コート", f"内野は{SRC['IN']}m×{SRC['IN']}m、外野は{SRC['OUT']}mのはば", f"あそびやすい小さめ（3対3で、内野のおくゆき{K['ML']}m・はば{K['MW']}m＝設定）。「協会の大きさ」にも切りかえられます"),
            ("人数", f"{SRC['TEAM']}人対{SRC['TEAM']}人（1チーム{SRC['TEAM']}〜{SRC['TMAX']}人）", "内野3〜6人＋外野1人"),
            ("時間", f"{SRC['MIN']}分間", "1分30秒・3分・5分からえらべる"),
            ("顔や頭に当たったとき", "セーフ。相手の内野ボールになる", "同じ。コンピューターも、ねらいは胸より下だけ"),
            ("当たったボールを味方がとったとき", "ノーバウンドなら、当たった人はセーフ", "同じ（なしにもできる）"),
            ("パス", f"{SRC['PASS']}回まで。内野どうし・外野どうしのパスは禁止", "同じ（回数の決まりは、なしにもできる）"),
            ("ボールを持つ時間", f"{SRC['SEC']}秒以内に投げる", f"同じ。{SRC['SEC']}秒たつと、かってに投げます"),
            ("外野が当てたとき", "内野にもどれる（もどらなくてもよい）", "かならずもどる（なしにもできる）")]
    return '<div class="tbl-scroll"><table><thead><tr><th>こうもく</th><th>日本ドッジボール協会（小学生のルール）</th><th>このページ</th></tr></thead><tbody>' + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table></div>"


def const_table():
    L = K["LV"]
    rows = [("コートの大きさ（協会の大きさ）・5秒・パス4回・5分", "日本ドッジボール協会の説明"),
            (f"大人の反応の時間 {SRC['ADULT']/1000:.3f}秒", f"Woods ほか（2015）・{SRC['ADULTN']}人の平均"),
            (f"10〜12さいの「光を見て手でさわるまで」 {T_K:.3f}秒", f"Reigal ほか（2019）・{SRC['KIDN']}人の平均"),
            (f"ボール：半径{K['R']*100:.1f}cm・重さ{K['M']*1000:.0f}g・はね返り{K['E']}", "設定（めやす）"),
            (f"空気のていこうの係数{K['CD']}・空気の重さ{K['RHO']}kg/m³・重力{K['G']}m/s²", "設定（めやす）"),
            (f"カーブの回転：いちばん強くて1秒に{K['SPIN']:.0f}回転", "設定（めやす）"),
            (f"体のはばの半分{K['BODY']*100:.0f}cm・横にずれる加速{K['DACC']:.0f}m/s²・手を出す時間{K['HAND']:.2f}秒", "設定（めやす）"),
            (f"相手の投げる速さ：やさしい{L[0]['sp'][0]}〜{L[0]['sp'][1]}／ふつう{L[1]['sp'][0]}〜{L[1]['sp'][1]}／むずかしい{L[2]['sp'][0]}〜{L[2]['sp'][1]} m/秒", "設定（めやす）"),
            (f"「とる」が有効な時間：やさしい{L[0]['uwin']:.2f}／ふつう{L[1]['uwin']:.2f}／むずかしい{L[2]['uwin']:.2f}秒（{K['PERF']:.2f}秒以内なら「ぴったり」）", "設定（めやす）"),
            (f"「とる」がとどく はんい：やさしい{L[0]['ureach']:.2f}／ふつう{L[1]['ureach']:.2f}／むずかしい{L[2]['ureach']:.2f}m", "設定（めやす）"),
            (f"当たりそうなときのスロー：やさしい{L[0]['slow']}倍／ふつう{L[1]['slow']}倍／むずかしい{L[2]['slow']}倍の速さ", "設定（めやす）"),
            ("点数：当てた100・とった60・ぴったり100・ギリギリよけた30・勝ち300×むずかしさ・のこった人数×50", "設定（めやす）")]
    return '<div class="tbl-scroll"><table><thead><tr><th>値</th><th>出どころ</th></tr></thead><tbody>' + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in rows) + "</tbody></table></div>"


FAQ = [
    ("何m はなれていれば、よけられますか？",
     f"このページの計算では、時速{kmh(V0)}km（{V0:.0f}m/秒）のボールなら、およそ{d_for(T_D, V0):.1f}mです。大人の反応の時間の平均（{SRC['ADULT']/1000:.3f}秒・資料）に、体を横にずらす時間（{MOVE:.2f}秒・設定からの計算）を足して、そのあいだにボールが進むきょりを出しました。反応の時間は人によってちがうので、実験で自分の反応をはかって、くらべてみてください。"),
    ("ドッジボールのコートの大きさは？",
     f"日本ドッジボール協会の小学生のルールでは、内野が{SRC['IN']}m×{SRC['IN']}m、外野が{SRC['OUT']}mのはばです。このゲームは、少ない人数でも遊びやすいように小さめのコート（設定）から始まりますが、「協会の大きさ」にも切りかえられます。"),
    ("どうやったら、うまく「とる」ことができますか？",
     f"ボールが体に当たる少し前に「とる」をおします。おしてから{K['PERF']:.2f}秒以内にボールがとどくと「ぴったり」になり、つぎに投げるボールが{K['BOOST']}倍の速さになります（設定）。早くおしすぎると、手をもどしている間に当たってしまいます。"),
    ("相手に当てるコツは？",
     "外野とパスを回すことです。相手は、近くのボールからはなれようとして動き、ふり向くにも時間がかかります。パスを受けてすぐ投げると、相手の用意ができていないうちにボールがとどきます。前に走りながら投げると、そのぶんボールも速くなります。"),
    ("ボールをまげることはできますか？",
     "できます。指を弓なりにはじくと、ボールに横の回転がかかって、まがります。回転しているボールは、空気から横むきの力をうけるからです（マグヌス効果）。"),
    ("顔に当たったら、どうなりますか？",
     "セーフです。日本ドッジボール協会のルールでも、顔や頭に当たったときはセーフで、相手の頭や顔をねらうのは反則です。このゲームは、ねらいをいつも胸より下にしています。"),
    ("2人で遊べますか？",
     "遊べます。「2人で」をえらぶと、1つの画面の下半分があか組、上半分があお組の操作になります。パソコンなら、あか組は矢印キーとM（とる・なげる）・N（よける・パス）、あお組はWASDとF・Gです。"),
]
REL = [("onigokko-game", "🏃", "おにごっこゲーム"), ("soccer-free-kick", "⚽", "曲がるフリーキック シミュレーター"), ("reaction-test", "⚡", "反応速度テスト"),
       ("court-ookisa-3d", "🏟️", "コートの大きさ 3D"), ("houbutsu-undou", "🎯", "放物運動のシミュレーター"), ("trampoline-jump", "🤸", "トランポリン シミュレーター")]

ARTICLE = f"""
<h2>答え：「とどく時間」が「気づいて動く時間」より長ければ、よけられる</h2>
<p>投げられたボールをよけるには、2つの時間がいります。<b>①ボールに気づくまでの時間（反応の時間）</b>と、<b>②体を動かす時間</b>です。この2つを足した時間より、ボールがとどくまでの時間が長ければ、よけられます。</p>
<p>大人の反応の時間の平均{SRC['ADULT']/1000:.3f}秒（資料）で計算すると、次のようになりました。体を動かす時間は、このページの設定（めやす）です。</p>
{dist_table()}
<p>ボールが速いほど、遠くにいないと間に合いません。「とる」は手を前に出すだけなので、「よける」より少し近くても間に合う計算です。</p>

<h2>子どもの反応は、どのくらい？</h2>
<p>スペインの小学生（10〜12さい・{SRC['KIDN']}人）を調べた研究では、<b>光がついてから、40cm先のセンサーを手でさわるまでの時間</b>は、平均{T_K:.2f}秒でした。気づく時間と、手を動かす時間の両方が入っています。</p>
<p>もしボールが時速{kmh(V0)}kmなら、{T_K:.2f}秒のあいだに、およそ{d_for(T_K, V0):.1f}m進みます。まん中の線の近くに立っていると、とても間に合わないことが分かります。だから、相手がボールを持ったら、<b>うしろに下がる</b>のが正しい作戦です。</p>
<p>ただし、机の前で光を待つテストと、走りまわるドッジボールは同じではありません。投げるかまえを見て、先に動き出すこともできます。数字は「めやす」として見てください。</p>

<h2>あそび方</h2>
<h3>指であそぶ（スマホ・タブレット）</h3>
<ul>
<li><b>なぞる</b>：黄色い三角がついた子が、その向きに走ります。</li>
<li><b>はじく</b>：ボールを持っているときは、その向きへ投げます。速くはじくほど速く、弓なりにはじくとカーブします。守っているときは、さっと横へとんでよけます。</li>
<li><b>とる</b>：画面をトンとたたくか、「とる」のボタン。当たる少し前がねらい目です。</li>
<li><b>パス</b>：外野と内野のあいだで、ボールを回します。</li>
</ul>
<h3>キーボードであそぶ（パソコン）</h3>
<p>矢印キー（またはWASD）で動き、スペースキーで「なげる・とる」、Xキーで「パス・よける」です。</p>

<h2>はさみうちが強いわけ</h2>
<p>ボールを持った人が前にいれば、相手はうしろへ下がれます。ところが、うしろの外野にパスがわたると、さっきまで「遠い所」だった場所が、急に「近い所」になります。</p>
<ul>
<li><b>きょりが短くなる</b>ので、とどくまでの時間がへります。</li>
<li><b>ふり向く時間</b>がかかるので、気づくのがおくれます（このゲームでは、うしろ向きのとき{K['TURN']:.2f}秒おくれる設定です）。</li>
</ul>
<p>パスを受けてすぐ投げるのが、いちばんよけにくいタイミングです。</p>

<h2>ルール：協会の決まりと、このページのちがい</h2>
{rule_table()}
<p>学校やクラスによって、ドッジボールの決まりはいろいろです。日本ドッジボール協会も、学校や先生がちがうだけでルールがちがっていたことを、しょうかいしています。始める前に、みんなで決まりをそろえておくと、気持ちよく遊べます。</p>

<h2>ボールの動きの計算</h2>
<ul>
<li><b>重力</b>：ボールは飛びながら、少しずつ下へ落ちます。遠くへ投げるときほど、少し上に向けて投げています。</li>
<li><b>空気のていこう</b>：進むほど、おそくなります。きょり d まで進む時間は、t ＝（e<sup>k×d</sup> − 1）÷（k × v）で計算しました。k は、ボールの大きさ・重さ・空気の重さから出した{KD:.4f}（1mあたり）です。</li>
<li><b>カーブ</b>：回転するボールには、横むきの力がかかります（マグヌス効果）。相手はまがりを読みきれず、よけるのがおくれることがあります。</li>
<li><b>はね返り</b>：ゆかに当たると、落ちてきた速さの{K['E']}倍で上へもどります。1回はずんだボールに当たっても、アウトになりません。</li>
</ul>

<h2>このページで使った値</h2>
{const_table()}

<h2>楽しくあそぶために</h2>
<ul>
<li>顔や頭は、ねらわない。</li>
<li>当たった人を、わらったりせめたりしない。外野にも、たいせつな役目があります。</li>
<li>同じ人ばかりをねらわず、みんながボールにさわれるように、パスを回す。</li>
<li>相手との力の差が大きいときは、近くから強く投げない。</li>
</ul>

<h2>まとめ</h2>
<p>時速{kmh(V0)}kmのボールなら、大人の平均の反応で、およそ{d_for(T_D, V0):.1f}mはなれていれば、よけられる計算です。近いほど間に合わないので、守るときは下がる、攻めるときはパスで近づく。試合の「とどくまで◯秒」の数字と、実験のきょりを見くらべて、自分だけの作戦を見つけてください。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "一般財団法人 日本ドッジボール協会「ドッジのルール」（小学生のルール） " + a("https://dodgeball.or.jp/about-dodgeball/") +
    f" （内野{SRC['IN']}m×{SRC['IN']}m、外野{SRC['OUT']}mの幅、{SRC['TEAM']}名対{SRC['TEAM']}名、5分間、パスは4回まで、5秒ルール、顔や頭に当たった場合はセーフ、など。2026年12月4日更新の版で確かめた）",
    "日本ドッジボール協会「ルール表」（ひらがな・上のページの添付資料） " + a("https://dodgeball.or.jp/wp-content/uploads/9724605ae812f12e0f7b41f1694e3ea0.pdf") + " （外野からアタックを決めると内野にもどれる。もどらなくてもよい）",
    "Reigal R. E. ほか（2019）「Relationships Between Reaction Time, Selective Attention, Physical Activity, and Physical Fitness in Children」Frontiers in Psychology 10:2278 " + a("https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2019.02278/full") +
    f" （10〜12さい{SRC['KIDN']}人。机に手をおいて待ち、中心から40cmの所にならんだライトに手で反応する課題の平均 {SRC['KID']}ミリ秒・標準偏差 {SRC['KIDSD']}ミリ秒＝表1）",
    "Woods D. L. ほか（2015）「Factors influencing the latency of simple reaction time」Frontiers in Human Neuroscience 9:131 " + a("https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2015.00131/full") +
    f" （18〜65さい{SRC['ADULTN']}人の、かんたんな反応時間の平均 {SRC['ADULT']}ミリ秒。機械のおくれをふくむ）",
    "ボールの大きさと重さ・投げる速さ・とれるタイミング・体を動かす時間・点数・小さめのコートの大きさは、このページで決めた設定（めやす）です。協会の公認球のくわしい寸法は、協会のサイトで公開されている資料からは確かめられなかったため、協会の数字としては書いていません。",
]

STAGE = r"""
<style>
.db-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fff4e6;border:1.5px solid #f2b880;border-radius:12px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.db-req b{color:#b0420f;font-size:12.5px;white-space:nowrap}
.db-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
.sim-head .lead{margin-top:14px}
@media(max-width:600px){.article .tbl-scroll table{min-width:0!important;width:100%;font-size:12.5px}.article .tbl-scroll th,.article .tbl-scroll td{padding:9px 5px;line-height:1.55;overflow-wrap:anywhere}}
.db-note{font-size:13.5px;color:var(--ink);background:#fbf3e4;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7;overflow-wrap:anywhere}
.db-tabs{display:grid;grid-template-columns:minmax(0,.62fr) minmax(0,1fr) 44px 44px;gap:6px;margin:0 0 10px}
.db-tabs button{border:0;border-radius:12px;background:#efe3cd;color:#5b3a1c;font:inherit;font-weight:800;font-size:13.5px;line-height:1.3;min-height:46px;cursor:pointer;padding:6px}
.db-tabs button.on{background:#8a4a1c;color:#fff}
#dbWrap{position:relative;border-radius:16px;overflow:hidden;background:#d9c7a4;aspect-ratio:16/10;max-height:86vh;width:100%;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none}
#dbWrap canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
#dbMain{touch-action:pan-y;outline-offset:-3px}
#dbWrap.playing #dbMain{touch-action:none}
#dbOv{pointer-events:none}
.db-load{position:absolute;inset:0;display:grid;place-items:center;font-weight:800;color:#5b3a1c}
.db-hud{position:absolute;left:0;right:0;top:0;display:flex;justify-content:space-between;align-items:flex-start;padding:8px;pointer-events:none;gap:4px}
.db-tm{display:flex;gap:1px;background:rgba(58,32,20,.72);border-radius:10px;padding:5px 7px;min-height:32px;align-items:center}
.db-tm svg{width:14px;height:20px}
.db-mid{text-align:center;color:#fff;font-weight:900;background:rgba(58,32,20,.82);border-radius:12px;padding:4px 12px 5px;line-height:1.15;font-variant-numeric:tabular-nums}
.db-mid b{display:block;font-size:20px}.db-mid span{font-size:12px;color:#ffe45c}
.db-btns{position:absolute;right:10px;bottom:12px;display:flex;align-items:flex-end;gap:10px;touch-action:none}
.db-btns.p2{right:auto;bottom:auto;left:10px;top:52px;transform:rotate(180deg)}
.db-btns button{border:4px solid #fff;border-radius:50%;font:inherit;font-weight:900;color:#fff;cursor:pointer;touch-action:none;box-shadow:0 5px 0 rgba(58,32,20,.55);text-shadow:0 2px 0 rgba(58,32,20,.5);padding:0;line-height:1.15}
.db-btns button.dn{transform:translateY(4px);box-shadow:0 1px 0 rgba(58,32,20,.55)}
.db-btns .m{width:92px;height:92px;font-size:23px;background:#e8492e}
.db-btns .m[data-k=catch]{background:#e79a10}
.db-btns .m.dim{opacity:.72}
.db-btns .m.hot{background:#ff2f1f;outline:6px solid rgba(255,228,92,.9)}
.db-btns .s{width:66px;height:66px;font-size:15px;background:#2f7d5b;border-width:3px}
.db-btns .s.sm{font-size:11px}
#dbWrap.two .db-btns{flex-direction:column;align-items:center;gap:9px;right:5px}
#dbWrap.two .db-btns.p2{right:auto;left:5px;top:60px}
#dbWrap.two .db-btns .m{width:66px;height:66px;font-size:16px;border-width:3px}#dbWrap.two .db-btns .s{width:52px;height:52px;font-size:12px}#dbWrap.two .db-btns .s.sm{font-size:10px}
.db-tip{position:absolute;left:10px;bottom:16px;max-width:calc(100% - 205px);background:rgba(255,253,246,.94);color:#4a2a14;font-weight:800;font-size:13px;border-radius:12px;padding:8px 11px;line-height:1.45;pointer-events:none;white-space:pre-line}
.db-ban{position:absolute;left:0;right:0;top:31%;text-align:center;pointer-events:none;opacity:0}
.db-ban b{display:block;font-size:clamp(32px,10vw,54px);font-weight:900;color:#fff;-webkit-text-stroke:9px #3a1c10;paint-order:stroke fill;line-height:1.15}
.db-ban i{display:block;font-style:normal;font-weight:900;font-size:17px;color:#ffe45c;-webkit-text-stroke:6px #3a1c10;paint-order:stroke fill;margin-top:4px}
.db-ban.on{animation:dbBan 1.5s both}
@keyframes dbBan{0%{opacity:0;transform:scale(1.9)}14%{opacity:1;transform:scale(.95)}22%{transform:scale(1)}80%{opacity:1;transform:scale(1)}100%{opacity:0;transform:scale(1.02)}}
.db-panel{position:absolute;left:50%;bottom:12px;transform:translateX(-50%);width:min(430px,calc(100% - 20px));background:rgba(255,252,244,.96);border-radius:18px;padding:13px 13px 12px;box-shadow:0 8px 0 rgba(58,32,20,.25);text-align:center;color:#4a2a14}
.db-row{display:flex;align-items:center;justify-content:center;gap:5px;margin:0 0 8px;flex-wrap:nowrap}
.db-row span{font-size:12px;font-weight:800;min-width:42px;text-align:left}
.db-row button,.db-rules button{flex:1;border:2px solid #dcc7a3;background:#fff;color:#5b3a1c;border-radius:10px;font:inherit;font-weight:800;font-size:12.5px;min-height:40px;padding:3px 4px;cursor:pointer;white-space:nowrap}
.db-row button.on,.db-rules button.on{background:#8a4a1c;border-color:#8a4a1c;color:#fff}
.db-go{display:block;width:100%;border:0;border-radius:14px;background:#e8492e;color:#fff;font:inherit;font-weight:900;font-size:23px;min-height:60px;cursor:pointer;box-shadow:0 5px 0 #a02a14;margin:2px 0 9px}
.db-go:active{transform:translateY(3px);box-shadow:0 2px 0 #a02a14}
.db-panel p{margin:0;font-size:12.5px;font-weight:700}
#dbEnd{bottom:auto;top:50%;transform:translate(-50%,-50%)}
#dbEt{font-size:29px;font-weight:900;margin:0 0 2px;display:block}#dbEt.w{color:#d23c1f}#dbEt.l{color:#1f66ad}
#dbEp{font-size:14px;font-weight:800;margin:0 0 8px;display:flex;gap:8px;justify-content:center;align-items:baseline;flex-wrap:wrap}#dbEp b{font-size:30px;line-height:1.1}#dbEp em{font-style:normal;background:#ffe45c;border-radius:8px;padding:2px 9px}
.db-es{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:0 0 9px}
.db-es div{background:#f6ead2;border-radius:10px;padding:6px 2px}.db-es span{display:block;font-size:11px;font-weight:800;white-space:nowrap}.db-es b{font-size:18px;white-space:nowrap}.db-es i{font-style:normal;font-size:10.5px}
.db-two{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:9px}
.db-two button{border:2px solid #8a4a1c;background:#fff;color:#6b3813;border-radius:12px;font:inherit;font-weight:800;font-size:13px;min-height:44px;cursor:pointer;padding:4px}
.db-up{display:block;width:100%;border:0;border-radius:12px;background:#2f7d5b;color:#fff;font:inherit;font-weight:900;font-size:15px;min-height:46px;margin-bottom:0;cursor:pointer}
.db-rules{border:1px solid #e4d3b4;border-radius:14px;padding:2px 13px;margin:12px 0 0;background:#fffdf7}
.db-rules summary{font-weight:800;padding:10px 0;cursor:pointer}
.db-rules .r{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;align-items:center;padding:7px 0;border-top:1px dashed #e4d3b4;font-size:13.5px;font-weight:700}
.db-rules .r div{display:flex;gap:5px}.db-rules .r button{min-width:56px;padding:3px 9px}
.db-rules small{display:block;font-weight:500;color:var(--ink-2);font-size:12px;line-height:1.5}
#dbRn{font-size:12.5px;font-weight:800;color:#a13f00;margin:0 0 8px}
.db-lt{position:absolute;left:8px;bottom:8px;right:8px;display:flex;gap:8px;justify-content:space-between}
.db-lt button{border:0;border-radius:12px;background:#e8492e;color:#fff;font:inherit;font-weight:900;font-size:15px;min-height:44px;padding:4px 16px;cursor:pointer;box-shadow:0 4px 0 #a02a14}
.db-lt button+button{background:#2f7d5b;box-shadow:0 4px 0 #1b5139}
.db-sl{margin:10px 0 0}.db-sl label{display:flex;justify-content:space-between;font-weight:800;font-size:14px}.db-sl input{width:100%;height:34px;accent-color:#c4531f}
.db-chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 0;align-items:center}
.db-chips span{font-size:12.5px;font-weight:800}
.db-chips button{border:2px solid #dcc7a3;background:#fff;color:#5b3a1c;border-radius:10px;font:inherit;font-weight:800;font-size:12.5px;min-height:40px;padding:4px 12px;cursor:pointer}
.db-chips button.on{background:#8a4a1c;border-color:#8a4a1c;color:#fff}
.db-ans{font-size:15px;font-weight:700;line-height:1.75;background:#fbf3e4;border-radius:12px;padding:11px 14px;margin:12px 0}.db-ans b{font-size:18px;color:#b0420f}.db-ans .g{color:#1c7a4c}.db-ans .y{color:#9a6700}.db-ans .r{color:#c4301a}
.db-bars .b{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 8px;margin:0 0 9px;font-size:13px;font-weight:800}
.db-bars .b i{grid-column:1/-1;grid-row:2;position:relative;height:15px;background:#eee3cf;border-radius:5px;display:block}
.db-bars .b u{position:absolute;left:0;top:0;bottom:0;border-radius:5px;display:block}.db-bars .k{background:#8a4a1c}.db-bars .g{background:#3aa572}.db-bars .r{background:#ee5a43}.db-bars .n{background:#9a94a6}
.db-bars .b s{position:absolute;top:-3px;bottom:-3px;width:0;border-left:2.5px dashed #4a2a14}
.db-bars .b em{grid-column:1/-1;font-style:normal;font-weight:500;font-size:12px;color:var(--ink-2);line-height:1.4}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}
.article h3{font-size:16px;margin:18px 0 6px}
.sim-head .db-how{display:none}
[hidden]{display:none!important}
@media (max-width:640px){#dbWrap{aspect-ratio:3/4.8;margin:0 -6px;width:calc(100% + 12px)}#dbWrap.lab{aspect-ratio:1/1}}
@media (min-width:641px){.db-tm svg{width:18px;height:25px}.db-mid b{font-size:25px}#dbWrap.two .db-btns{flex-direction:column;align-items:center;gap:9px;right:5px}
#dbWrap.two .db-btns.p2{right:auto;left:5px;top:60px}
#dbWrap.two .db-btns .m{width:66px;height:66px;font-size:16px;border-width:3px}#dbWrap.two .db-btns .s{width:52px;height:52px;font-size:12px}#dbWrap.two .db-btns .s.sm{font-size:10px}
.db-tip{font-size:15px}#dbWrap.two{aspect-ratio:1/1;max-width:820px;margin:0 auto}}
@media (prefers-reduced-motion:reduce){.db-ban.on{animation:dbBanR 1.5s both}@keyframes dbBanR{0%{opacity:0}15%{opacity:1}80%{opacity:1}100%{opacity:0}}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div class="db-tabs" role="group" aria-label="モードをえらぶ">
      <button type="button" id="mGame" class="on" aria-pressed="true">試合</button>
      <button type="button" id="mLab" aria-pressed="false">実験：何mなら<br>よけられる？</button>
      <button type="button" class="t" id="dbSnd" aria-pressed="false" aria-label="音をだす">🔇</button><button type="button" class="t" id="dbPause" aria-label="とめる・つづける">⏸</button>
    </div>
    <div id="dbWrap">
      <canvas id="dbMain" tabindex="0" aria-label="ななめ上から見た体育館のドッジボールの絵。なぞると動き、はじくと投げ、たたくとボールをとります"></canvas>
      <canvas id="dbOv" aria-hidden="true"></canvas>
      <div class="db-load" id="dbLoad">体育館を じゅんびしています…</div>
      <div class="db-hud" id="dbHud" hidden><div class="db-tm" id="dbA" role="img" aria-label="あか組の のこり"></div><div class="db-mid"><b id="dbTm">1:30</b><span id="dbPt">0点</span></div><div class="db-tm" id="dbB" role="img" aria-label="あお組の のこり"></div></div>
      <div class="db-ban" id="dbBan" aria-live="polite"></div>
      <div class="db-tip" id="dbTip" hidden></div>
      <div class="db-btns" id="dbBtn" hidden><button type="button" class="s" id="dbS1">よける</button><button type="button" class="m" id="dbM1" data-k="catch">とる</button></div>
      <div class="db-btns p2" id="dbBtn2" hidden><button type="button" class="s" id="dbS2">よける</button><button type="button" class="m" id="dbM2" data-k="catch">とる</button></div>
      <div class="db-panel" id="dbStart">
        <button type="button" class="db-go" id="dbGo">あそぶ！</button>
        <div class="db-row"><button type="button" data-o="lv=0">やさしい</button><button type="button" data-o="lv=1">ふつう</button><button type="button" data-o="lv=2">むずかしい</button></div>
        <div class="db-row"><button type="button" data-o="n=3">3対3</button><button type="button" data-o="n=4">4対4</button><button type="button" data-o="n=5">5対5</button><button type="button" data-o="n=6">6対6</button></div>
        <div class="db-row"><button type="button" data-o="two=false">1人で</button><button type="button" data-o="two=true">2人で（同じ画面）</button></div>
        <p id="dbBest"></p>
      </div>
      <div class="db-panel" id="dbEnd" hidden>
        <span id="dbEt"></span><div id="dbEp"></div><div class="db-es" id="dbEs"></div>
        <button type="button" class="db-go" id="dbAg">もう1回！</button>
        <button type="button" class="db-up" id="dbUp" hidden></button>
        <div class="db-two"><button type="button" id="dbHm">設定に もどる</button><button type="button" id="dbToLab">実験で たしかめる</button></div>
        <p id="dbEm" style="margin-top:8px"></p>
      </div>
      <div class="db-lt" id="dbLT" hidden><button type="button" id="lThrow">なげる</button><button type="button" id="lRt">反応をはかる（5回）</button></div>
    </div>
    <div id="dbGameBox">
      <details class="db-rules"><summary>決まりを えらぶ</summary>
        <div class="r"><div style="display:block">外野が当てたら、内野に もどれる<small>なしにすると、へるいっぽう。みじかい試合に</small></div><div><button type="button" data-o="back=true">あり</button><button type="button" data-o="back=false">なし</button></div></div>
        <div class="r"><div style="display:block">当たっても、おちる前に味方がとれば セーフ<small>協会のルールと同じ</small></div><div><button type="button" data-o="safe=true">あり</button><button type="button" data-o="safe=false">なし</button></div></div>
        <div class="r"><div style="display:block">パスは 4回まで<small>協会のルールと同じ</small></div><div><button type="button" data-o="pass=true">あり</button><button type="button" data-o="pass=false">なし</button></div></div>
        <div class="r"><div style="display:block">コート<small>協会の大きさ＝内野10m×10m・外野3m</small></div><div><button type="button" data-o="off=false">小さめ</button><button type="button" data-o="off=true">協会</button></div></div>
        <div class="r"><div style="display:block">試合の時間</div><div><button type="button" data-o="time=90">1分半</button><button type="button" data-o="time=180">3分</button><button type="button" data-o="time=300">5分</button></div></div>
        <p id="dbRn">顔は いつも セーフ。ねらいは 胸より下だけです。</p>
      </details>
      <p class="db-note"><b>なぞる</b>＝うごく　<b>はじく</b>＝なげる・よける　<b>トン</b>＝とる。スロー中が「とる」のチャンス！</p>
    </div>
    <div id="dbLabBox" hidden>
      <p class="db-ans" id="lAns" aria-live="polite"></p>
      <div class="db-sl"><label for="sD"><span>はなれる きょり</span><b id="vD"></b></label><input type="range" id="sD" min="2" max="13" step="0.5"></div>
      <div class="db-sl"><label for="sV"><span>ボールの速さ</span><b id="vV"></b></label><input type="range" id="sV" min="5" max="16" step="0.5"></div>
      <div class="db-chips"><span>どうする</span><button type="button" data-l="act=dodge">よける</button><button type="button" data-l="act=catch">とる</button><button type="button" data-l="slow=true">ゆっくり見る</button><button type="button" data-l="slow=false">ほんとうの速さ</button></div>
      <div class="db-chips"><span>だれの反応</span><button type="button" data-l="who=adult">大人の平均 0.231秒</button><button type="button" data-l="who=me" id="lWho">あなた（まだ）</button></div>
      <h2 class="db-h" style="font-size:16px;margin:18px 0 10px">時間くらべ（点線＝とどくとき）</h2>
      <div class="db-bars" id="dbBars"></div>
      <p class="db-note">ゆかの色は、<b>赤＝間に合わない・黄＝とるなら間に合う・緑＝よけられる</b> きょりです。手を出す時間と、体をずらす時間は、このページの設定（めやす）。スマホの画面ではかる反応には、機械のおくれも入ります。</p>
    </div>
    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
import { THREE } from '../../assets/three/sim3d.js';
const K = __CONST__, SRC = __SRC__;
const $ = id => document.getElementById(id);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
const TAU = Math.PI * 2, hyp = Math.hypot, sgn = v => v < 0 ? -1 : 1;
const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
const store = { get(k, d) { try { const v = JSON.parse(localStorage.getItem('dodgeball:' + k)); return v == null ? d : v; } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem('dodgeball:' + k, JSON.stringify(v)); } catch (e) {} } };
let rnd = Math.random;
const gauss = () => { let s = 0; for (let i = 0; i < 4; i++) s += rnd(); return (s - 2) * 1.73; };
function seeded(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// ================= 計算（絵とは切りはなしてある） =================
// ボール：重力・空気のていこう・回転でまがる力（マグヌス力）
const AREA = Math.PI * K.R * K.R, KD = 0.5 * K.RHO * AREA * K.CD / K.M, KL = 0.5 * K.RHO * AREA / K.M;
function acc(v, w, o) {
  const s = hyp(v.x, v.y, v.z);
  o.x = -KD * s * v.x; o.y = -K.G - KD * s * v.y; o.z = -KD * s * v.z;
  const wm = hyp(w.x, w.y, w.z);
  if (wm > 0.1 && s > 0.5) {
    const cx = w.y * v.z - w.z * v.y, cy = w.z * v.x - w.x * v.z, cz = w.x * v.y - w.y * v.x, c = hyp(cx, cy, cz);
    if (c > 1e-6) { const f = KL * Math.min(K.CLMAX, K.R * wm / s) * s * s / c; o.x += cx * f; o.y += cy * f; o.z += cz * f; }
  }
  return o;
}
const _a = { x: 0, y: 0, z: 0 };
function fly(p, v, w, T, dt = 1 / 60, cb) {
  let x = p.x, y = p.y, z = p.z; const u = { x: v.x, y: v.y, z: v.z }; let t = 0;
  while (t < T - 1e-9) { const h = Math.min(dt, T - t); acc(u, w, _a); x += u.x * h + _a.x * h * h / 2; y += u.y * h + _a.y * h * h / 2; z += u.z * h + _a.z * h * h / 2; u.x += _a.x * h; u.y += _a.y * h; u.z += _a.z * h; t += h; if (cb && cb(t, x, y, z) === false) break; }
  return { x, y, z };
}
// T 秒後に q へとどく、投げはじめの速さをさがす
function solve(p, q, T, w) {
  const v = { x: (q.x - p.x) / T, y: (q.y - p.y) / T + K.G * T / 2, z: (q.z - p.z) / T };
  for (let i = 0; i < 6; i++) { const r = fly(p, v, w, T); v.x -= (r.x - q.x) / T; v.y -= (r.y - q.y) / T; v.z -= (r.z - q.z) / T; }
  return v;
}
function aimAt(p, q, speed, w) {
  let T = Math.max(0.12, hyp(q.x - p.x, q.y - p.y, q.z - p.z) / speed), v;
  for (let i = 0; i < 6; i++) { v = solve(p, q, T, w); T = clamp(T * hyp(v.x, v.y, v.z) / speed, 0.08, 2.2); }
  return { v: solve(p, q, T, w), T };
}
// 実験の式：きょり d（m）を、速さ v（m/秒）で投げたボールが進む時間（空気のていこうこみ・横むきだけ）
const tArr = (d, v) => (Math.exp(KD * d) - 1) / (KD * v);
const dFor = (t, v) => Math.log(1 + KD * v * t) / KD;
const tDodge = r => r + Math.sqrt(2 * (K.BODY + K.R) / K.DACC), tCatch = r => r + K.HAND;

const LV = K.LV, NAMES = ['やさしい', 'ふつう', 'むずかしい'];
const OPT = Object.assign({ n: 3, lv: 0, two: false, back: true, safe: true, pass: true, off: false, time: 90 }, store.get('opt', {}));
OPT.n = clamp(OPT.n | 0, 3, 6); OPT.lv = clamp(OPT.lv | 0, 0, 2); OPT.two = false;
const RIVAL = [{ n: '速い球が とくい', k: 'fast' }, { n: 'カーブが とくい', k: 'curve' }, { n: 'パス回しが とくい', k: 'pass' }, { n: 'とるのが とくい', k: 'catch' }];
let C = { L: 5.5, W: 5.6, O: 1.6 };
function court() { C = OPT.off ? { L: SRC.IN, W: SRC.IN, O: SRC.OUT } : { L: K.ML + (OPT.n - 3) * 0.2, W: K.MW + (OPT.n - 3) * 0.4, O: K.MO }; }

let P = [], B, G, now = 0, bot = null, silent = false;
const ctl = [null, null], stick = [{ x: 0, z: 0, on: false, idle: 9 }, { x: 0, z: 0, on: false, idle: 9 }];
const side = t => t ? -1 : 1;
const ev = []; // 絵と音への知らせ
const emit = (k, o) => { if (!silent) ev.push(Object.assign({ k }, o)); };

function mk(team, role, orig, i) { return { id: P.length, team, role, orig, i, x: 0, y: 0, z: 0, vx: 0, vz: 0, face: team ? 0 : Math.PI, act: 'free', t: 0, dur: 0, plan: null, path: null, dest: null, home: rnd() * 2 - 1, jx: 0, jz: 0, jt: 0, lx: 0, lz: 0, w: null, near: 9, phase: 0, cel: 0, seen: 0 }; }
function setup(demo) {
  court(); P = []; now = 0;
  for (let t = 0; t < 2; t++) { for (let i = 0; i < OPT.n; i++) P.push(mk(t, 'in', false, i)); P.push(mk(t, 'out', true, 0)); }
  for (const p of P) {
    const s = side(p.team);
    if (p.role === 'in') { const row = i => i % 2; p.x = ((p.i + 0.5) / OPT.n - 0.5) * (C.W - 1.2); p.z = s * (C.L * (row(p.i) ? 0.72 : 0.45)); }
    else { p.x = 0; p.z = -s * (C.L + C.O * 0.55); }
  }
  B = { st: 'held', x: 0, y: 1, z: 0, v: { x: 0, y: 0, z: 0 }, w: { x: 0, y: 0, z: 0 }, holder: null, thrower: null, team: 0, kind: '', live: false, target: null, pend: null, t0: 0, cool: 0, bounce: 0, loose: 0, tried: {}, rot: 0 };
  G = { phase: demo ? 'demo' : 'ready', t: 0, left: OPT.time, passes: 0, hold: 0, slow: 1, stop: 0, over: null, sudden: false, last: [false, false], riv: RIVAL[Math.floor(rnd() * RIVAL.length)],
    s: [mkStat(), mkStat()], pts: 0, boost: [0, 0], thr: { x: 0, z: 0 }, end: 0 };
  const ft = demo || OPT.lv === 0 || rnd() < 0.5 ? 0 : 1, first = P.filter(p => p.team === ft && p.role === 'in')[1];
  give(first); ctl[0] = P[1]; ctl[1] = P.find(p => p.team === 1); stick.forEach(s => { s.x = s.z = 0; s.on = false; s.idle = 9; });
}
function mkStat() { return { hit: 0, cat: 0, perf: 0, near: 0, thr: 0, top: 0, arr: [], ret: 0 }; }
const lvOf = t => (G.phase === 'demo' ? LV[1] : t === 1 ? LV[OPT.lv] : LV[1]);
const inf = t => P.filter(p => p.team === t && (p.role === 'in' || (p.role === 'walk' && p.dest === 'in')));
const human = t => G.phase !== 'demo' && (t === 0 || OPT.two);
const isCtl = p => human(p.team) && ctl[p.team] === p;

function give(p) {
  B.st = 'held'; B.holder = p; B.team = p.team; B.live = false; B.pend = null; B.target = null; B.loose = 0; G.hold = 0; p.plan = null;
  if (G.lastTeam !== p.team) G.passes = 0; G.lastTeam = p.team; p.think = lerp(lvOf(p.team).think[0], lvOf(p.team).think[1], rnd()) * (G.quick ? 0.35 : 1); G.quick = false;
  B.w.x = B.w.y = B.w.z = 0;
}
// --- 投げる ---
function wind(p, o) { if (B.holder !== p || p.act === 'wind') return false; p.act = 'wind'; p.t = 0; p.w = o; p.dur = o.wt; if (o.target) p.face0 = 0; if (o.kind === 'atk') { B.target = o.target; emit('wind', { p, target: o.target }); } return true; }
function release(p) {
  const o = p.w, q = o.target, s = { x: p.x + Math.sin(p.face) * 0.32, y: 1.18 + p.y, z: p.z + Math.cos(p.face) * 0.32 };
  let run = Math.max(0, p.vx * Math.sin(p.face) + p.vz * Math.cos(p.face));
  B.w = { x: 0, y: 0, z: 0 }; let r;
  if (o.kind === 'pass') {
    const d = hyp(q.x - s.x, q.z - s.z), T = clamp(0.42 + d * 0.085, 0.6, 1.5); r = { v: solve(s, { x: q.x, y: 1.05, z: q.z }, T, B.w), T };
    B.land = { x: q.x, z: q.z, t: now + T }; G.passes++;
  } else {
    let sp = o.speed + run * K.RUN; if (G.boost[p.team]) { sp *= K.BOOST; G.boost[p.team] = 0; B.fire = true; } else B.fire = false;
    B.w.y = (o.curve || 0) * K.SPIN * TAU;
    let tx, tz, ty = 0.78;
    if (q) { const T0 = hyp(q.x - s.x, q.z - s.z) / sp, e = o.err || 0; tx = q.x + q.vx * T0 * (o.lead ?? 0.5) + gauss() * e; tz = q.z + q.vz * T0 * (o.lead ?? 0.5); ty += gauss() * e * 0.4; }
    else { tx = s.x + o.dx * 7; tz = s.z + o.dz * 7; }
    r = aimAt(s, { x: tx, y: clamp(ty, 0.35, 0.98), z: tz }, sp, B.w);
    G.s[p.team].thr++; G.passes = 0;
  }
  B.st = 'air'; B.x = s.x; B.y = s.y; B.z = s.z; B.v = r.v; B.holder = null; B.thrower = p; B.team = p.team; B.kind = o.kind; B.live = o.kind === 'atk'; B.target = q; B.t0 = now; B.from = { x: s.x, z: s.z, role: p.role }; B.sp0 = hyp(r.v.x, r.v.y, r.v.z); B.bounce = 0; B.tried = {}; B.cool = 0.1; B.T = r.T;
  p.act = 'follow'; p.t = 0; p.dur = 0.32; for (const e of P) e.near = 9;
  emit('throw', { p, atk: B.live, sp: B.sp0 });
  if (B.live) for (const e of P) if (e.team !== p.team && e.role === 'in' && e.act !== 'hit') read(e);
}
// 相手（AI）が、とんでくるボールを読む。まがる球は、読みきれないことがある
function closest(e, w) {
  let best = { d: 9, t: 0, y: 1 };
  fly(B, B.v, w, 1.7, 1 / 60, (t, x, y, z) => { if (y < K.R) return false; const d = hyp(x - e.x, z - e.z); if (d < best.d && y < 1.7) best = { d, t, y, x, z }; });
  return best;
}
function read(e) {
  e.plan = null; const lv = lvOf(e.team), c = closest(e, { x: 0, y: B.w.y * lv.curve, z: 0 }); e.th = c; e.thAt = now + c.t;
  if (c.d > 0.62) return;
  const da = Math.abs(angd(Math.atan2(B.x - e.x, B.z - e.z), e.face)), react = lv.react * (0.82 + rnd() * 0.36) + (da > 1.7 ? K.TURN : da > 0.9 ? K.TURN * 0.4 : 0);
  if (rnd() < lv.miss + (OPT.n - 3) * 0.04) return;
  const cp = clamp(lv.catch * (1 - (B.sp0 - 9) * 0.06) + (e.team === 1 && G.riv.k === 'catch' && G.phase !== 'demo' ? 0.12 : 0), 0, 0.95);
  if (rnd() < cp && c.t > react + 0.05) e.plan = { at: now + Math.max(react, c.t - lv.win * 0.55 + gauss() * lv.jit), k: 'catch' };
  else { const vx = B.v.x, vz = B.v.z, m = hyp(vx, vz) || 1, off = ((e.x - c.x) * -vz + (e.z - c.z) * vx) / m, sd = Math.abs(off) > 0.05 ? sgn(off) : (e.x * -vz > 0 ? -1 : 1); e.plan = { at: now + react, k: 'leap', x: -vz / m * sd, z: vx / m * sd }; }
}
const angd = (a, b) => { let d = (a - b) % TAU; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return d; };
const free = p => p.act === 'free' || p.act === 'follow';
function doCatch(p) { if (!p || !free(p) || p.role === 'walk' || B.holder === p) return false; p.act = 'catch'; p.t = 0; p.dur = lvWin(p) + K.CREC; p.press = now; emit('ready', { p }); return true; }
const uReach = () => LV[OPT.two ? 1 : OPT.lv].ureach;
const lvWin = p => (human(p.team) ? LV[OPT.two ? 1 : OPT.lv].uwin : lvOf(p.team).win);
function leap(p, dx, dz) { if (!p || !free(p) || p.role !== 'in' || B.holder === p) return false; const m = hyp(dx, dz) || 1; p.act = 'leap'; p.t = 0; p.dur = 0.46; p.lx = dx / m; p.lz = dz / m; emit('leap', { p }); return true; }

// 作戦：ねらいやすさ（とどく時間と、相手が動き出せる時間の差）
function margin(p, e, sp) { const d = hyp(e.x - p.x, e.z - p.z), t = tArr(d, sp), da = Math.abs(angd(Math.atan2(p.x - e.x, p.z - e.z), e.face)); return t - (da > 1.7 ? K.TURN : 0) - (e.act !== 'free' ? 0.12 : 0); }
const foes = p => P.filter(e => e.team !== p.team && e.role === 'in' && e.act !== 'hit');
function bestFoe(p, sp = 10) { let b = null, m = 9; for (const e of foes(p)) { const v = margin(p, e, sp); if (v < m) { m = v; b = e; } } return b; }
function passTo(p) { // 内野と外野のあいだだけでパス
  let b = null, m = 9; for (const q of P) if (q.team === p.team && q !== p && q.role !== p.role && q.role !== 'walk' && free(q)) { let v = 9; for (const e of foes(p)) v = Math.min(v, margin(q, e, 10)); if (v < m) { m = v; b = q; } } return b;
}
const canPass = () => !OPT.pass || G.passes < SRC.PASS;
function doPass(p, q) { q = q || passTo(p); if (!q || !canPass()) return false; return wind(p, { kind: 'pass', target: q, wt: 0.2 }); }
function aiHold(p, dt) {
  const lv = lvOf(p.team), cpu = p.team === 1 && G.phase !== 'demo', rk = cpu ? G.riv.k : '';
  p.think -= dt; const s = side(p.team);
  if (p.role === 'in') { const t = bestFoe(p); p.goX = clamp(t ? t.x * 0.5 : 0, -C.W / 2 + 0.5, C.W / 2 - 0.5); p.goZ = s * 0.35; }
  else { const t = bestFoe(p); if (t) { p.goX = p.x; p.goZ = p.z; const r = edgeNear(p, t); p.goX = r.x; p.goZ = r.z; } }
  if (p.think > 0 && G.hold < SRC.SEC - 0.7) return;
  const sp = lerp(lv.sp[0], lv.sp[1], rnd()) * (rk === 'fast' ? 1.1 : 1), t = bestFoe(p, sp); if (!t) return;
  const good = margin(p, t, sp) < lv.go + rnd() * 0.12, mp = rk === 'pass' ? 0.2 : 0.42;
  if (!good && canPass() && rnd() > mp && doPass(p)) { G.quick = true; return; }
  const list = foes(p), tt = rnd() < 0.25 ? list[Math.floor(rnd() * list.length)] : t;
  wind(p, { kind: 'atk', target: tt, speed: sp, curve: rnd() < (rk === 'curve' ? 0.8 : lv.cv) ? (rnd() < 0.5 ? -1 : 1) * (0.5 + rnd() * 0.5) : 0, err: lv.err, wt: lv.wind, lead: 0.6 });
}
function edgeNear(p, t) { // 外野の中で、ねらう相手にいちばん近い所
  const s = side(p.team), m = 0.35, a = { x: clamp(t.x, -C.W / 2 - C.O + m, C.W / 2 + C.O - m), z: -s * (C.L + m) }, bx = (C.W / 2 + m) * sgn(p.x || 1), b = { x: bx, z: -s * clamp(-s * t.z, 0.4, C.L) };
  return hyp(a.x - p.x, a.z - p.z) + hyp(a.x - t.x, a.z - t.z) <= hyp(b.x - p.x, b.z - p.z) + hyp(b.x - t.x, b.z - t.z) ? a : b;
}
let fetcher = null;
function region() { const inX = Math.abs(B.x) <= C.W / 2, t = B.z > 0 ? 0 : 1; if (inX && Math.abs(B.z) <= C.L) return { t, role: 'in' }; return { t: 1 - t, role: 'out' }; }
function pickFetcher() { if (B.st !== 'loose') { fetcher = null; return; } const r = region(); let b = null, m = 99; for (const p of P) if (p.team === r.t && p.role === r.role && p.act !== 'hit') { const d = hyp(p.x - B.x - B.v.x * 0.25, p.z - B.z - B.v.z * 0.25) - (p === fetcher ? 0.4 : 0); if (d < m) { m = d; b = p; } } fetcher = b; }

function think(p, dt) {
  const s = side(p.team), lv = lvOf(p.team);
  if (p.plan && now >= p.plan.at) { const q = p.plan; p.plan = null; if (q.k === 'catch') doCatch(p); else leap(p, q.x, q.z); }
  p.jt -= dt; if (p.jt < 0) { p.jt = 0.6 + rnd() * 1.1; p.jx = (rnd() - 0.5) * 1.1; p.jz = (rnd() - 0.5) * 0.9; }
  let gx = p.x, gz = p.z, sp = lv.run;
  if (B.holder === p) { aiHold(p, dt); gx = p.goX ?? p.x; gz = p.goZ ?? p.z; sp = 2.6; }
  else if (fetcher === p) { gx = B.x + B.v.x * 0.2; gz = B.z + B.v.z * 0.2; sp = 3.7; }
  else if (B.st === 'air' && B.kind === 'pass' && B.target === p) { gx = B.land.x; gz = B.land.z; sp = 3.6; }
  else if (p.role === 'out') {
    const outs = P.filter(q => q.team === p.team && q.role === 'out').sort((a, b) => a.x - b.x || a.id - b.id), no = outs.length, oi = outs.indexOf(p), k = no === 1 ? 0 : no === 2 ? (outs[0].x + outs[1].x > 0 ? (oi ? 2 : 0) : oi ? 0 : 1) : oi === 0 ? 1 : oi === no - 1 ? 2 : 0, back = oi - (no - 1) / 2, es = foes(p); let cx = 0, cz = 0; es.forEach(e => { cx += e.x; cz += -s * e.z; }); if (es.length) { cx /= es.length; cz /= es.length; }
    if (k === 0) { gx = clamp(cx * 0.8 + p.jx + (no > 3 ? back * 1.4 : 0), -C.W / 2, C.W / 2); gz = -s * (C.L + C.O * 0.4); }
    else { gx = (k === 1 ? -1 : 1) * (C.W / 2 + C.O * 0.45); gz = -s * clamp(cz + p.jz, 0.6, C.L); }
  } else {
    const mates = P.filter(q => q.team === p.team && q.role === 'in'), k = mates.indexOf(p), m = mates.length, u = m > 1 ? k / (m - 1) - 0.5 : 0;
    if (B.team === p.team && B.st === 'held') { gx = u * (C.W - 1.2) + p.jx * 0.5; gz = s * (C.L * 0.5 + p.jz); }
    else { const tx = G.thr.x, tz = G.thr.z * s; // 自分のコートを手前＋とした、ボールの場所
      gx = u * (C.W - 1.3) + p.jx * 0.6; gz = tz < 0.2 ? C.L * 0.8 : tz > C.L ? C.L * 0.2 : C.L * 0.5;
      if (Math.abs(tx) > C.W / 2 && tz > 0 && tz < C.L) { gx = -sgn(tx) * C.W * 0.3 + p.jx * 0.5; gz = C.L * 0.5 + u * C.L * 0.7; }
      gz = s * (gz + p.jz * 0.6);
    }
  }
  const dx = gx - p.x, dz = gz - p.z, d = hyp(dx, dz), k = Math.min(1, d / 0.35); return d < 0.06 ? [0, 0] : [dx / d * sp * k, dz / d * sp * k];
}
function keep(p) {
  const s = side(p.team), e = 0.2;
  if (p.role === 'in') { p.x = clamp(p.x, -C.W / 2 + e, C.W / 2 - e); p.z = s * clamp(p.z * s, e, C.L - e); }
  else if (p.role === 'out') {
    p.x = clamp(p.x, -C.W / 2 - C.O - 0.2, C.W / 2 + C.O + 0.2); let q = clamp(-p.z * s, 0.25, C.L + C.O + 0.2);
    if (Math.abs(p.x) < C.W / 2 + e && q < C.L + e) { if (C.L + e - q < C.W / 2 + e - Math.abs(p.x) || Math.abs(p.x) < C.W * 0.25) q = C.L + e; else p.x = sgn(p.x) * (C.W / 2 + e); }
    p.z = -s * q;
  }
}
function sendTo(p, dest) { p.role = 'walk'; p.dest = dest; p.orig = false; p.plan = null; const s = side(p.team), sx = sgn(p.x || 1) * (C.W / 2 + C.O * 0.7); p.path = dest === 'out' ? [[sx, p.z], [sx, -s * C.L * (0.3 + rnd() * 0.5)]] : [[sx, p.z], [sx, s * C.L * 0.5], [sx * 0.4, s * C.L * 0.55]]; }

function stepP(p, dt) {
  p.t += dt; let ax = 0, az = 0, rate = 15;
  if (p.act !== 'free' && p.act !== 'hit' && p.t >= p.dur) { if (p.act === 'wind') { release(p); } else { p.act = 'free'; p.t = 0; } }
  let want = [0, 0];
  if (G.phase === 'end') { p.vx *= 0.9; p.vz *= 0.9; return; }
  if (p.act === 'hit') { p.vx *= Math.exp(-3 * dt); p.vz *= Math.exp(-3 * dt); if (p.t > 0.95 && p.out) { p.out = false; p.act = 'free'; sendTo(p, 'out'); } else if (p.t > 0.95 && B.pend !== p) p.act = 'free'; }
  else if (p.role === 'walk') { const q = p.path[0], dx = q[0] - p.x, dz = q[1] - p.z, d = hyp(dx, dz); want = [dx / (d || 1) * 4.1, dz / (d || 1) * 4.1]; if (d < 0.25) { p.path.shift(); if (!p.path.length) { p.role = p.dest; keep(p); } } }
  else if (p.act === 'leap') { const k = p.t < 0.26 ? K.LEAP : K.LEAP * Math.max(0, 1 - (p.t - 0.26) / 0.12) * 0.5; p.vx = p.lx * k; p.vz = p.lz * k; rate = 0; p.y = p.t < 0.3 ? 0.17 * Math.sin(p.t / 0.3 * Math.PI) : 0; }
  else {
    const st = stick[p.team], me = isCtl(p) && !bot; let w = null;
    if (me) { st.idle += dt; if (st.on && hyp(st.x, st.z) > 0.12) { st.idle = 0; w = [st.x * K.VMAX, st.z * K.VMAX]; } }
    if (!w) { if (me && st.idle < 1.2 && fetcher !== p) w = [0, 0]; else if (me && B.holder === p) w = [0, 0]; else if (me && B.team !== p.team && B.st === 'held' && !OPT.two && st.idle < 4) w = [0, 0]; else if (me && B.live) w = [0, 0]; else w = isCtl(p) && bot ? bot(p, dt) : think(p, dt); }
    want = w; const f = p.act === 'catch' ? 0.25 : p.act === 'wind' ? 0.45 : p.act === 'follow' ? 0.4 : 1; want = [want[0] * f, want[1] * f];
  }
  if (rate) { ax = (want[0] - p.vx) * rate; az = (want[1] - p.vz) * rate; const am = hyp(ax, az), mx = K.ACC; if (am > mx) { ax *= mx / am; az *= mx / am; } p.vx += ax * dt; p.vz += az * dt; if (p.act !== 'leap') p.y = Math.max(0, p.y - 2 * dt); }
  p.x += p.vx * dt; p.z += p.vz * dt;
  if (p.role !== 'walk') { for (const q of P) if (q !== p && q.team === p.team && q.role === p.role) { const dx = p.x - q.x, dz = p.z - q.z, d = hyp(dx, dz); if (d < 0.75 && d > 1e-4) { const f = (0.75 - d) * 2.2 * dt / d; p.x += dx * f; p.z += dz * f; } } keep(p); }
  // 体の向き
  let f = p.face; const mv = hyp(p.vx, p.vz);
  if (p.role === 'walk') f = Math.atan2(p.vx, p.vz);
  else if (p.act === 'wind' && p.w) f = p.w.target ? Math.atan2(p.w.target.x - p.x, p.w.target.z - p.z) : Math.atan2(p.w.dx, p.w.dz);
  else if (p.act === 'hit') f = p.face;
  else if (B.holder === p) { const t = bestFoe(p); if (t) f = Math.atan2(t.x - p.x, t.z - p.z); }
  else f = Math.atan2(B.x - p.x, B.z - p.z);
  p.face += clamp(angd(f, p.face), -11 * dt, 11 * dt); p.phase += mv * dt * 4.4;
}

function hold(p, how) {
  const st = G.s[p.team];
  if (how === 'catch') {
    st.cat++; const late = now - p.press, perf = late <= K.PERF; if (perf) { st.perf++; G.boost[p.team] = 1; } st.top = Math.max(st.top, B.vNow * 3.6); if (p.team === 0 && !G.demo) G.pts += perf ? 100 : 60;
    emit('catch', { p, perf, kmh: B.vNow * 3.6, t: now - B.t0 }); G.stop = perf ? 0.13 : 0.08; p.act = 'got'; p.t = 0; p.dur = 0.34;
  } else if (how === 'pass') { emit('recv', { p }); p.act = 'free'; }
  give(p);
}
function out(v) { // アウトがきまる
  const by = B.by; v.out = true; B.pend = null; v.act === 'hit' ? 0 : sendTo(v, 'out');
  G.s[by.team].hit++; if (by.team === 0) G.pts += 100; emit('out', { p: v, by });
  if (OPT.back && by.role === 'out' && !by.orig && by.act !== 'hit') { sendTo(by, 'in'); if (B.holder === by) { } G.s[by.team].ret++; emit('back', { p: by }); }
  v.role = 'walk'; v.dest = 'out'; v.path = [[v.x, v.z]]; // かぞえるときは、もう外
  for (let t = 0; t < 2; t++) { const n = inf(t).length; if (n === 1 && !G.last[t]) { G.last[t] = true; emit('last', { t }); } if (n > 1) G.last[t] = false; }
  if (G.phase === 'play' || G.phase === 'demo') { if (!inf(v.team).length) finish(by.team); else if (G.sudden) finish(by.team); }
}
function finish(w) { G.over = w; G.phase = 'end'; G.end = 0; emit('end', { w }); }
function stepB(dt) {
  B.cool -= dt;
  if (B.st === 'held') { const p = B.holder; B.x = p.x + Math.sin(p.face) * 0.25; B.z = p.z + Math.cos(p.face) * 0.25; B.y = 0.9; G.thrOwn = p.team;
    if (G.phase !== 'ready') G.hold += dt;
    if (G.hold >= SRC.SEC && p.act === 'free') { const t = bestFoe(p); if (t) { emit('five', { p }); wind(p, { kind: 'atk', target: t, speed: 8, wt: 0.2, err: 0.1 }); } }
    return; }
  acc(B.v, B.w, _a); const g = B.st === 'loose' && B.y <= K.R + 0.004 && Math.abs(B.v.y) < 0.35;
  B.v.x += _a.x * dt; B.v.z += _a.z * dt; if (!g) B.v.y += _a.y * dt; else { B.v.y = 0; B.y = K.R; const s = hyp(B.v.x, B.v.z), f = Math.max(0, 1 - K.ROLL * dt / (s || 1)); B.v.x *= f; B.v.z *= f; }
  const x0 = B.x, z0 = B.z; B.x += B.v.x * dt; B.y += B.v.y * dt; B.z += B.v.z * dt; B.vNow = hyp(B.v.x, B.v.y, B.v.z); B.rot += B.vNow * dt / K.R * 0.6;
  // かべ
  const mx = C.W / 2 + C.O + 0.5, mz = C.L + C.O + 0.5;
  if (Math.abs(B.x) > mx) { B.x = sgn(B.x) * mx; B.v.x *= -0.45; B.v.z *= 0.8; emit('wall', {}); if (B.kind !== 'pass' || B.st === 'loose') ground(); }
  if (Math.abs(B.z) > mz) { B.z = sgn(B.z) * mz; B.v.z *= -0.45; B.v.x *= 0.8; emit('wall', {}); ground(); }
  // ゆか
  if (B.y < K.R && B.v.y < 0) { const vy = -B.v.y; B.y = K.R; B.v.y = vy * K.E; if (B.v.y < 0.35) B.v.y = 0; B.v.x *= 0.82; B.v.z *= 0.82; B.w.y *= 0.5; if (vy > 0.5) emit('bounce', { v: vy }); ground(); }
  if (B.st === 'air') {
    for (const p of P) {
      if (p.role === 'walk' && !p.out) continue; const d = hyp(p.x - B.x, p.z - B.z), by = B.y - p.y;
      if (B.pend) { // 当たったあと、おちる前に味方がとる
        if (OPT.safe && p.team === B.pend.team && p.role === 'in' && p !== B.pend && now - B.pt > 0.12 && d < 0.72 && by > 0.15 && by < 1.8 && !B.tried[p.id]) { B.tried[p.id] = 1; if (p.act === 'catch' || rnd() < K.SAVE) { const v = B.pend; v.act = 'free'; B.pend = null; emit('save', { p, v }); hold(p, 'pass'); return; } }
        continue; }
      if (B.kind === 'pass') {
        if (p.team === B.team) { if (p !== B.thrower && p.role !== B.from.role && d < 0.62 && by > 0.1 && by < 1.75 && now - B.t0 > 0.2) { hold(p, 'pass'); return; } }
        else if (p.role === 'in' && d < 0.6 && by < 1.5 && (p.act === 'catch' || (!isCtl(p) && !B.tried[p.id] && (B.tried[p.id] = 1) && rnd() < lvOf(p.team).cut))) { p.press = now - 0.3; hold(p, 'catch'); return; }
        continue; }
      if (!B.live) continue;
      if (p.team !== B.team && p.role === 'in' && p.act !== 'hit') {
        p.near = Math.min(p.near, hyp(d, Math.max(0, by - 1.4)));
        const hu = human(p.team), on = p.act === 'catch' && p.t > (hu ? 0 : 0.04) && p.t < p.dur - K.CREC + 0.04;
        if (on && d < (hu ? uReach() : K.REACH) && by > 0.1 && by < 1.75) { hold(p, 'catch'); return; }
        const body = p.act === 'leap' ? K.BODY * 0.85 : K.BODY;
        if (by > 1.14 && by < 1.4 + K.R && d < 0.14 + K.R) { B.live = false; B.v.x *= -0.2; B.v.z *= -0.2; B.v.y = 1.5; B.team = p.team; emit('face', { p }); hold(p, 'pass'); return; } // 顔はセーフ
        if (by > -K.R && by < 1.14 && d < body + K.R) { hitP(p); return; }
      } else if (p.team === B.team && p !== B.thrower && p.role !== B.from.role && d < 0.6 && by < 1.8 && now - B.t0 > 0.25) { // 外野・内野がそのままうけとる
        B.live = false; for (const e of P) nearMiss(e); hold(p, 'pass'); G.passes++; return; }
    }
    if (B.live) for (const e of P) if (e.near < K.NEAR && !e.nm && hyp(e.x - B.x, e.z - B.z) > e.near + 0.5) nearMiss(e);
  } else if (B.st === 'loose') {
    B.loose += dt; const r = region();
    for (const p of P) if (B.cool <= 0 && p.team === r.t && p.role === r.role && p.act !== 'hit' && hyp(p.x - B.x, p.z - B.z) < 0.5 && B.y < 1.35) { emit('pick', { p }); p.act = 'free'; give(p); return; }
    if (B.loose > 7) { const q = P.find(p => p.team === r.t && p.role === r.role && p.act !== 'hit') || P.find(p => p.team === r.t && p.role === 'in'); if (q) give(q); }
  }
}
function nearMiss(e) { if (e.near < K.NEAR && !e.nm && e.role === 'in' && e.act !== 'hit') { e.nm = true; G.s[e.team].near++; if (e.team === 0) G.pts += 30; emit('near', { p: e, cm: Math.max(1, Math.round((e.near - K.BODY - K.R) * 100)) }); } e.near = 9; }
function ground() { // ワンバウンドしたら、もうアウトにならない
  if (B.pend) out(B.pend); if (B.live) for (const e of P) nearMiss(e); B.live = false; if (B.st === 'air') { B.st = 'loose'; B.loose = 0; B.kind = ''; B.target = null; }
}
function hitP(p) {
  const t = now - B.t0, d = hyp(p.x - B.from.x, p.z - B.from.z); G.s[B.team].arr.push(t); B.live = false; B.pend = p; B.pt = now; B.by = B.thrower; p.act = 'hit'; p.t = 0; p.dur = 9; p.plan = null; p.near = 9;
  const nx = B.x - p.x, nz = B.z - p.z, m = hyp(nx, nz) || 1, vn = B.v.x * nx / m + B.v.z * nz / m; p.vx = B.v.x * 0.12; p.vz = B.v.z * 0.12;
  B.v.x = (B.v.x - 1.5 * vn * nx / m) * 0.3 + (rnd() - 0.5) * 1.6; B.v.z = (B.v.z - 1.5 * vn * nz / m) * 0.3 + (rnd() - 0.5) * 0.8; B.v.y = 3 + rnd() * 1.4; B.w.y = 0; G.stop = 0.1; emit('hit', { p, by: B.thrower, t, d });
}
function control() {
  for (let t = 0; t < 2; t++) {
    let c = ctl[t]; const mine = p => p && p.team === t;
    if (B.st === 'held' && mine(B.holder)) c = B.holder;
    else if (B.st === 'held' && B.holder.act === 'wind' && B.holder.w.kind === 'atk' && mine(B.holder.w.target)) c = B.holder.w.target;
    else if (B.st === 'air' && mine(B.target) && !B.pend) c = B.target;
    else if (B.st === 'loose' && mine(fetcher)) c = fetcher;
    else if (!c || c.role !== 'in' || c.act === 'hit') { let m = 99; c = null; for (const p of P) if (p.team === t && p.role === 'in' && p.act !== 'hit') { const d = hyp(p.x - B.x, p.z - B.z); if (d < m) { m = d; c = p; } } c = c || P.find(p => p.team === t && p.role === 'out'); }
    if (c !== ctl[t]) { ctl[t] = c; emit('sw', { p: c }); }
  }
}
function tick(dt) {
  now += dt; G.t += dt;
  if (G.phase === 'ready') { if (G.t > 1.5) { G.phase = 'play'; emit('go', {}); } G.slow = 1; return; }
  if (G.phase === 'end') { G.end += dt; for (const p of P) stepP(p, dt); if (B.st !== 'held') stepB(dt); return; }
  if (G.phase === 'play' && !G.sudden) { const a = G.left; G.left = Math.max(0, G.left - dt); if (a > 10 && G.left <= 10) emit('ten', {}); if (G.left <= 0 && !B.live && !B.pend) { const a0 = inf(0).length, a1 = inf(1).length; if (a0 !== a1) { finish(a0 > a1 ? 0 : 1); return; } G.sudden = true; emit('sudden', {}); } }
  // ボールの場所を、すこしおくれて知る
  const k = 1 - Math.exp(-dt / 0.28); G.thr.x += (B.x - G.thr.x) * k; G.thr.z += (B.z - G.thr.z) * k;
  pickFetcher(); control(); for (const p of P) { if (p.near === 9) p.nm = false; stepP(p, dt); } stepB(dt);
  // 当たりそうなとき、いっしゅんスロー（あそぶ人が守っているときだけ）
  let slow = 1; if (B.live && G.phase === 'play') for (let t = 0; t < 2; t++) if (human(t) && B.team !== t) for (const p of P) if (p.team === t && p.role === 'in' && isCtl(p)) { const rx = p.x - B.x, rz = p.z - B.z, v2 = B.v.x ** 2 + B.v.z ** 2, tt = (rx * B.v.x + rz * B.v.z) / v2; if (tt > 0 && tt < 0.42 && hyp(rx - B.v.x * tt, rz - B.v.z * tt) < uReach()) slow = OPT.two ? 0.6 : LV[OPT.lv].slow; }
  G.slow = slow;
}
// あそぶ人の操作
function uThrow(t, o = {}) {
  const p = ctl[t]; if (!p || B.holder !== p || p.act !== 'free' || G.phase !== 'play') return false;
  let q = o.target || null; if (!q && o.dx !== undefined) { let m = 0.62; for (const e of foes(p)) { const a = Math.abs(angd(Math.atan2(e.x - p.x, e.z - p.z), Math.atan2(o.dx, o.dz))); if (a < m) { m = a; q = e; } } }
  if (!q && o.dx === undefined) q = bestFoe(p); if (!q && o.dx === undefined) return false;
  return wind(p, { kind: 'atk', target: q, dx: o.dx, dz: o.dz, speed: clamp(o.speed || K.USP, K.UMIN, K.UMAX), curve: clamp(o.curve || 0, -1, 1), wt: 0.24, err: o.err || 0.04, lead: 0.75 });
}
function act(t) { if (G.phase !== 'play') return false; const p = ctl[t]; return B.holder === p ? uThrow(t) : doCatch(p); }
function sub(t, dx, dz) { if (G.phase !== 'play') return false; const p = ctl[t]; if (B.holder === p) return doPass(p); if (dx === undefined) { const st = stick[t]; if (st.on && hyp(st.x, st.z) > 0.3) { dx = st.x; dz = st.z; } else { const m = hyp(B.v.x, B.v.z) || 1, s = p.x > 0 ? -1 : 1; if (B.live) { dx = Math.abs(B.v.z / m) * s; dz = -B.v.x / m * s * sgn(B.v.z || 1); } else { dx = s; dz = 0; } } } return leap(p, dx, dz); }

// ================= 自動プレイ（勝てるかどうかを数でたしかめる） =================
function mkBot(o) {
  return (p, dt) => {
    if (B.holder === p) { p.think = p.think ?? 1; p.bt = (p.bt || 0) + dt; const s = side(p.team), t = bestFoe(p); let g = [0, 0]; if (p.role === 'in') { g = [clamp((t ? t.x : 0) - p.x, -1, 1) * 1.5, clamp(s * 0.4 - p.z, -1, 1) * 3]; }
      if (p.act === 'free' && p.bt > o.wait) { p.bt = 0; if (rnd() < o.pass && passTo(p) && canPass()) doPass(p); else uThrow(0, { target: t, speed: o.sp + gauss() * 0.7, curve: rnd() < o.curve ? (rnd() < 0.5 ? -0.8 : 0.8) : 0, err: o.err }); } return g; }
    p.bt = 0;
    if (B.live && B.team !== p.team && B.t0 !== o.seen) { o.seen = B.t0; const c = closest(p, B.w), sl = LV[OPT.lv].slow, rt = o.react * (0.85 + rnd() * 0.3), slowPart = Math.min(c.t, 0.42), realT = c.t - slowPart + slowPart / sl; o.do = null; if (c.d < 0.6) { const u = rnd(); if (u < o.none) { } else { const press = Math.max(rt, realT - 0.2 / sl + gauss() * o.jit), sim = press < c.t - slowPart ? press : c.t - slowPart + (press - (c.t - slowPart)) * sl; o.do = { at: now + sim, k: u < o.none + o.dodge ? 'l' : 'c' }; } } }
    if (o.do && now >= o.do.at) { const k = o.do.k; o.do = null; if (k === 'c') doCatch(p); else sub(0); }
    return fetcher === p || B.kind === 'pass' ? think(p, dt) : B.live ? [0, 0] : think(p, dt).map(v => v * o.move);
  };
}
const BOTS = {
  first: { wait: 1.8, pass: 0.1, sp: 9.5, curve: 0, err: 0.16, react: 0.42, jit: 0.17, none: 0.25, dodge: 0.2, move: 0.4 },
  used: { wait: 1.0, pass: 0.4, sp: 11, curve: 0.4, err: 0.08, react: 0.32, jit: 0.08, none: 0.08, dodge: 0.25, move: 0.9 },
  good: { wait: 0.7, pass: 0.5, sp: 12.2, curve: 0.6, err: 0.05, react: 0.27, jit: 0.05, none: 0.03, dodge: 0.2, move: 1 },
};

// ================= 絵（3D） =================
const cv = $('dbMain'), ov = $('dbOv'), wrap = $('dbWrap'), octx = ov.getContext('2d');
let R3 = null; try { R3 = new THREE.WebGLRenderer({ canvas: cv, antialias: true, powerPreference: 'high-performance' }); } catch (e) { $('dbLoad').textContent = 'この端末では、3Dの絵が出せません（下の表と解説は読めます）'; throw e; }
R3.shadowMap.enabled = true; R3.shadowMap.type = THREE.PCFSoftShadowMap; R3.outputColorSpace = THREE.SRGBColorSpace;
const scene = new THREE.Scene(); scene.background = new THREE.Color(0xd9c7a4); scene.fog = new THREE.Fog(0xe6d6b6, 34, 80);
const cam = new THREE.PerspectiveCamera(42, 0.75, 0.3, 90);
const hemi = new THREE.HemisphereLight(0xfff6e4, 0xc79a62, 1.75); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff0d2, 2.3); sun.castShadow = true; sun.shadow.mapSize.set(1536, 1536); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.02; scene.add(sun, sun.target);
const TEAM = [{ c: 0xf0573c, d: 0xb9301c, css: '#e8492e', name: 'あか組' }, { c: 0x2f86d8, d: 0x1a58a0, css: '#2174c9', name: 'あお組' }];
function canvasTex(w, h, f, rep) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); } return t; }
const rs = seeded(11);
// ---- 体育館 ----
const gym = new THREE.Group(); scene.add(gym);
const floorTex = canvasTex(1024, 1024, (g, w, h) => {
  const cols = 16, cw = w / cols; for (let i = 0; i < cols; i++) { let y = -rs() * 400; while (y < h) { const L = 220 + rs() * 260, t = rs(); g.fillStyle = `hsl(${31 + t * 5},${52 + t * 12}%,${61 + (rs() - 0.5) * 9}%)`; g.fillRect(i * cw, y, cw, L);
    g.globalAlpha = 0.10; g.strokeStyle = '#7a4318'; for (let k = 0; k < 7; k++) { const x = i * cw + rs() * cw; g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x + 5, y + L * 0.3, x - 5, y + L * 0.7, x + 2, y + L); g.lineWidth = 0.6 + rs() * 1.6; g.stroke(); } g.globalAlpha = 1;
    g.fillStyle = 'rgba(96,52,18,.5)'; g.fillRect(i * cw, y + L - 1.5, cw, 1.5); y += L; } g.fillStyle = 'rgba(96,52,18,.32)'; g.fillRect(i * cw, 0, 1.3, h); }
}, [5, 5]);
const lam = (c, o = {}) => new THREE.MeshLambertMaterial(Object.assign({ color: c }, o)), box = (w, h, d, m) => new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(46, 46), new THREE.MeshStandardMaterial({ map: floorTex, roughness: 0.42, metalness: 0 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
function buildGym() {
  gym.clear(); const X = C.W / 2 + C.O + 2.2, Zf = C.L + C.O + 2.0, H = 11;
  const wood = canvasTex(512, 256, (g, w, h) => { for (let i = 0; i < 16; i++) { g.fillStyle = `hsl(28,${44 + rs() * 8}%,${50 + rs() * 7}%)`; g.fillRect(i * 32, 0, 32, h); g.fillStyle = 'rgba(70,35,10,.35)'; g.fillRect(i * 32, 0, 1.5, h); } const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, 'rgba(255,240,210,.18)'); q.addColorStop(1, 'rgba(60,25,5,.28)'); g.fillStyle = q; g.fillRect(0, 0, w, h); }, [6, 1]);
  const wm = lam(0xffffff, { map: wood }), cream = lam(0xf3e8d0);
  const wall = (w, x, z, ry) => { const a = box(w, 1.7, 0.12, wm), b = box(w, H - 1.7, 0.1, cream), c = box(w, 0.1, 0.2, lam(0x8a5a30)); a.position.y = 0.85; b.position.y = 1.7 + (H - 1.7) / 2; c.position.y = 1.72; const g = new THREE.Group(); g.add(a, b, c); g.position.set(x, 0, z); g.rotation.y = ry; a.receiveShadow = true; gym.add(g); return g; };
  const back = wall(X * 2, 0, -Zf, 0), lw = wall(40, -X, 0, Math.PI / 2), rw = wall(40, X, 0, -Math.PI / 2);
  // ステージ（おくのかべ）
  const sw = Math.min(X * 1.25, 7), st = new THREE.Group(); st.position.z = -Zf + 0.1; gym.add(st);
  const inn = box(sw, 3.3, 0.06, lam(0x5b2430)); inn.position.set(0, 2.55, 0.02); st.add(inn);
  const cur = canvasTex(512, 256, (g, w, h) => { for (let i = 0; i < w; i++) { const v = Math.sin(i / 7.5) * 0.5 + 0.5; g.fillStyle = `hsl(352,58%,${22 + v * 22}%)`; g.fillRect(i, 0, 1, h); } g.fillStyle = '#d9a441'; g.fillRect(0, h - 16, w, 8); });
  for (const s of [-1, 1]) { const c = new THREE.Mesh(new THREE.PlaneGeometry(sw * 0.36, 3.2), lam(0xffffff, { map: cur })); c.position.set(s * sw * 0.33, 2.55, 0.12); st.add(c); }
  const top = box(sw, 0.55, 0.12, lam(0xffffff, { map: cur })); top.position.set(0, 4.05, 0.2); st.add(top); const lip = box(sw + 0.5, 0.95, 0.5, lam(0xa9733f)); lip.position.set(0, 0.47, 0.2); lip.receiveShadow = true; st.add(lip); const lt = box(sw + 0.6, 0.08, 0.6, lam(0xd8a468)); lt.position.set(0, 0.97, 0.2); st.add(lt);
  // バスケットのゴール
  const hoop = new THREE.Group(); const bd = box(1.7, 1.05, 0.05, lam(0xffffff)); const fr = box(0.6, 0.45, 0.06, lam(0xe4572e)); const fi = box(0.5, 0.35, 0.07, lam(0xffffff)); fr.position.y = fi.position.y = -0.15; const ring = new THREE.Mesh(new THREE.TorusGeometry(0.23, 0.02, 8, 24), lam(0xe4572e)); ring.rotation.x = Math.PI / 2; ring.position.set(0, -0.4, 0.28); hoop.add(bd, fr, fi, ring); hoop.position.set(0, 4.7, -Zf + 0.9); gym.add(hoop);
  // 窓と、さしこむ光
  const win = canvasTex(256, 256, (g, w, h) => { const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, '#bfe6ff'); q.addColorStop(1, '#fffbe8'); g.fillStyle = q; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(255,255,255,.8)'; g.beginPath(); g.ellipse(80, 90, 50, 18, 0, 0, 7); g.ellipse(180, 150, 60, 20, 0, 0, 7); g.fill(); g.strokeStyle = '#8b98a5'; g.lineWidth = 9; g.strokeRect(4, 4, w - 8, h - 8); g.lineWidth = 6; g.beginPath(); g.moveTo(w / 2, 0); g.lineTo(w / 2, h); g.moveTo(0, h / 2); g.lineTo(w, h / 2); g.stroke(); });
  const wmat = new THREE.MeshBasicMaterial({ map: win }), pat = canvasTex(256, 256, (g, w, h) => { g.filter = 'blur(7px)'; g.fillStyle = '#fff'; for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) g.fillRect(24 + a * 108, 24 + b * 108, 94, 94); });
  const pm = new THREE.MeshBasicMaterial({ map: pat, alphaMap: pat, transparent: true, opacity: 0.2, color: 0xfff0c4, depthWrite: false, blending: THREE.AdditiveBlending });
  const shaft = canvasTex(64, 128, (g, w, h) => { const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, '#fff'); q.addColorStop(1, '#000'); g.fillStyle = q; g.fillRect(0, 0, w, h); }), sm2 = new THREE.MeshBasicMaterial({ alphaMap: shaft, transparent: true, opacity: 0.09, color: 0xfff2cc, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending });
  for (let i = 0; i < 6; i++) { const z = -Zf + 2 + i * 3.4; for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 1.9), wmat); w.position.set(s * (X - 0.08), 3.6, z); w.rotation.y = -s * Math.PI / 2; gym.add(w); }
    const f = new THREE.Mesh(new THREE.PlaneGeometry(3.1, 2.4), pm); f.rotation.x = -Math.PI / 2; f.rotation.z = 0.35; f.position.set(-X + 4.6, 0.006, z + 1.3); gym.add(f);
    const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute([-X, 4.5, z - 1, -X, 4.5, z + 1, -X + 5.6, 0.02, z + 0.4, -X + 5.6, 0.02, z + 2.5], 3)); q.setAttribute('uv', new THREE.Float32BufferAttribute([0, 1, 1, 1, 0, 0, 1, 0], 2)); q.setIndex([0, 1, 2, 1, 3, 2]); gym.add(new THREE.Mesh(q, sm2)); }
  // ろくぼく・とび箱・マット
  const bar = lam(0xd9a45f); for (let k = 0; k < 2; k++) { const g = new THREE.Group(); for (let i = 0; i < 11; i++) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.5, 6), bar); b.rotation.x = Math.PI / 2; b.position.y = 0.3 + i * 0.22; g.add(b); } for (const s of [-1, 1]) { const b = box(0.1, 2.8, 0.09, bar); b.position.set(0, 1.4, s * 0.76); g.add(b); } g.position.set(X - 0.25, 0, -Zf + 3.6 + k * 1.7); g.children.forEach(m => m.castShadow = true); gym.add(g); }
  const vb = new THREE.Group(); for (let i = 0; i < 5; i++) { const w = 1.0 - i * 0.07; const b = box(w, 0.19, 0.62 - i * 0.05, lam(i === 4 ? 0xf4f0e4 : i % 2 ? 0xe0ad6b : 0xd49a55)); b.position.y = 0.1 + i * 0.2; b.castShadow = true; vb.add(b); } vb.position.set(X - 1.0, 0, -Zf + 1.0); vb.rotation.y = -0.4; gym.add(vb);
  for (let i = 0; i < 3; i++) { const m = box(1.9, 0.1, 1.1, lam(i % 2 ? 0xf1f4f7 : 0x5fb7a5)); m.position.set(-X + 1.2, 0.05 + i * 0.1, -Zf + 1.0); m.rotation.y = 0.05 * i; m.castShadow = m.receiveShadow = true; gym.add(m); }
  // コート
  const ln = (w, d, x, z, c = 0xffffff, y = 0.008, op = 1) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshLambertMaterial({ color: c, transparent: op < 1, opacity: op, depthWrite: op >= 1, polygonOffset: true, polygonOffsetFactor: -1 })); m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); m.receiveShadow = true; gym.add(m); return m; };
  const W = C.W, L = C.L, O = C.O, t = 0.06;
  ln(W, L, 0, L / 2, TEAM[0].c, 0.003, 0.36); ln(W, L, 0, -L / 2, 0x2f8cf0, 0.003, 0.66);
  for (const z of [-L, 0, L]) ln(W + t, t, 0, z); for (const x of [-W / 2, W / 2]) ln(t, L * 2, x, 0);
  for (const z of [-L - O, L + O]) ln(W + O * 2 + t, t, 0, z, 0xfff2b0); for (const x of [-W / 2 - O, W / 2 + O]) ln(t, L * 2 + O * 2, x, 0, 0xfff2b0);
  for (const x of [-1, 1]) ln(O, t, x * (W / 2 + O / 2), 0, 0xfff2b0);
  sun.position.set(-7, 13, 5); sun.target.position.set(0, 0, 0); const sc = sun.shadow.camera, r = Math.max(L + O, W / 2 + O) + 1; sc.left = -r * 0.95; sc.right = r * 0.95; sc.top = r; sc.bottom = -r; sc.near = 1; sc.far = 40; sc.updateProjectionMatrix();
}

// ---- 人（1つの体に、骨を入れて動かす） ----
const BN = ['hip', 'sp', 'ch', 'hd', 'uaL', 'faL', 'haL', 'uaR', 'faR', 'haR', 'thL', 'shL', 'ftL', 'thR', 'shR', 'ftR'], BI = {}; BN.forEach((n, i) => BI[n] = i);
const JP = { hip: [0, 0.70, 0], sp: [0, 0.80, 0], ch: [0, 0.93, 0], hd: [0, 1.10, 0], uaL: [0.155, 1.045, 0], faL: [0.175, 0.835, 0], haL: [0.185, 0.645, 0], thL: [0.078, 0.68, 0], shL: [0.082, 0.375, 0.005], ftL: [0.084, 0.075, 0] };
for (const k of ['ua', 'fa', 'ha', 'th', 'sh', 'ft']) JP[k + 'R'] = [-JP[k + 'L'][0], JP[k + 'L'][1], JP[k + 'L'][2]];
const PAR = { sp: 'hip', ch: 'sp', hd: 'ch', uaL: 'ch', faL: 'uaL', haL: 'faL', uaR: 'ch', faR: 'uaR', haR: 'faR', thL: 'hip', shL: 'thL', ftL: 'shL', thR: 'hip', shR: 'thR', ftR: 'shR' };
const col = h => new THREE.Color(h);
function bodyGeo(o) {
  const pos = [], cl = [], si = [], sw = [], idx = [];
  // rings: [中心x,y,z, 半径a, 半径b, 色, [骨,重み,骨,重み]]、ax='y'（たて）か'z'（くつ）
  const tube = (rings, seg = 12, ax = 'y', sq = 0) => { const b0 = pos.length / 3; rings.forEach(r => { for (let i = 0; i < seg; i++) { const a = i / seg * TAU; let c = Math.cos(a), s = Math.sin(a); if (sq) { c = sgn(c) * Math.pow(Math.abs(c), 1 - sq); s = sgn(s) * Math.pow(Math.abs(s), 1 - sq); }
      if (ax === 'y') pos.push(r[0] + c * r[3], r[1], r[2] + s * r[4]); else pos.push(r[0] + c * r[3], r[1] + s * r[4], r[2]); cl.push(r[5].r, r[5].g, r[5].b); const w = r[6]; si.push(BI[w[0]], w[2] ? BI[w[2]] : 0, 0, 0); sw.push(w[1], w[3] || 0, 0, 0); } });
    for (let j = 0; j < rings.length - 1; j++) for (let i = 0; i < seg; i++) { const a = b0 + j * seg + i, b = b0 + j * seg + (i + 1) % seg, c = a + seg, d = b + seg; idx.push(a, b, c, b, d, c); } };
  const skin = col(o.skin), shirt = col(o.shirt), white = col(0xfdfbf4), nav = col(0x27344f), navD = col(0x1d2740), sole = col(0xfafafa), shoe = col(o.shoe), hairC = col(o.hair), band = col(o.shirt), e = 0.001;
  const W1 = b => [b, 1], W2 = (a, x, b) => [a, x, b, 1 - x];
  // 胴（上から下へ）
  tube([[0, 1.105, -0.005, 0.045, 0.042, skin, W1('ch')], [0, 1.092, -0.005, 0.052, 0.05, skin, W1('ch')], [0, 1.09, -0.005, 0.062, 0.058, white, W1('ch')], [0, 1.078, -0.005, 0.082, 0.066, white, W1('ch')], [0, 1.076, -0.005, 0.088, 0.068, shirt, W1('ch')], [0, 1.055, -0.004, 0.142, 0.083, shirt, W1('ch')], [0, 1.02, 0, 0.163, 0.096, shirt, W1('ch')], [0, 0.965, 0.004, 0.158, 0.102, shirt, W1('ch')], [0, 0.96, 0.004, 0.158, 0.1025, white, W1('ch')], [0, 0.925, 0.004, 0.154, 0.103, white, W2('ch', 0.75, 'sp')], [0, 0.92, 0.004, 0.153, 0.103, shirt, W2('ch', 0.7, 'sp')], [0, 0.86, 0.004, 0.148, 0.102, shirt, W2('ch', 0.25, 'sp')], [0, 0.80, 0.002, 0.148, 0.104, shirt, W2('sp', 0.75, 'hip')], [0, 0.74, 0, 0.158, 0.113, shirt, W2('sp', 0.3, 'hip')], [0, 0.695, 0, 0.166, 0.12, shirt, W1('hip')], [0, 0.69, 0, 0.15, 0.106, shirt, W1('hip')], [0, 0.688, 0, 0.144, 0.103, nav, W1('hip')], [0, 0.65, 0, 0.142, 0.103, nav, W1('hip')], [0, 0.61, 0, 0.09, 0.08, nav, W1('hip')], [0, 0.6, 0, e, e, nav, W1('hip')]], 18);
  for (const s of [1, -1]) { const S = s > 0 ? 'L' : 'R', ua = 'ua' + S, fa = 'fa' + S, ha = 'ha' + S, th = 'th' + S, sh = 'sh' + S, ft = 'ft' + S;
    // うで
    tube([[s * 0.125, 1.075, 0, e, e, shirt, W2('ch', 0.6, ua)], [s * 0.145, 1.066, 0, 0.04, 0.045, shirt, W2('ch', 0.45, ua)], [s * 0.16, 1.035, 0, 0.057, 0.06, shirt, W2('ch', 0.2, ua)], [s * 0.168, 0.985, 0, 0.061, 0.061, shirt, W1(ua)], [s * 0.173, 0.925, 0, 0.063, 0.063, shirt, W1(ua)], [s * 0.173, 0.922, 0, 0.063, 0.063, white, W1(ua)], [s * 0.174, 0.905, 0, 0.063, 0.063, white, W1(ua)], [s * 0.174, 0.904, 0, 0.044, 0.044, skin, W1(ua)], [s * 0.175, 0.87, 0, 0.04, 0.04, skin, W2(ua, 0.85, fa)], [s * 0.176, 0.835, 0, 0.038, 0.039, skin, W2(ua, 0.5, fa)], [s * 0.177, 0.8, 0, 0.04, 0.04, skin, W2(ua, 0.12, fa)], [s * 0.18, 0.75, 0, 0.038, 0.037, skin, W1(fa)], [s * 0.184, 0.68, 0, 0.029, 0.028, skin, W1(fa)], [s * 0.185, 0.65, 0, 0.028, 0.026, skin, W2(fa, 0.5, ha)], [s * 0.186, 0.62, 0.002, 0.027, 0.04, skin, W1(ha)], [s * 0.186, 0.585, 0.004, 0.026, 0.045, skin, W1(ha)], [s * 0.183, 0.55, 0.004, 0.023, 0.041, skin, W1(ha)], [s * 0.179, 0.525, 0.004, 0.015, 0.028, skin, W1(ha)], [s * 0.177, 0.518, 0.004, e, e, skin, W1(ha)]], 10);
    tube([[s * 0.18, 0.625, 0.03, e, e, skin, W1(ha)], [s * 0.178, 0.612, 0.045, 0.014, 0.013, skin, W1(ha)], [s * 0.172, 0.585, 0.058, 0.013, 0.012, skin, W1(ha)], [s * 0.168, 0.57, 0.062, e, e, skin, W1(ha)]], 7);
    // 足
    tube([[s * 0.075, 0.7, 0, 0.07, 0.085, nav, W2('hip', 0.75, th)], [s * 0.08, 0.64, 0, 0.082, 0.092, nav, W2('hip', 0.35, th)], [s * 0.083, 0.56, 0.002, 0.086, 0.09, nav, W1(th)], [s * 0.084, 0.495, 0.004, 0.088, 0.09, nav, W1(th)], [s * 0.084, 0.492, 0.004, 0.088, 0.09, white, W1(th)], [s * 0.084, 0.478, 0.004, 0.088, 0.09, white, W1(th)], [s * 0.084, 0.476, 0.004, 0.058, 0.06, skin, W1(th)], [s * 0.083, 0.42, 0.006, 0.05, 0.053, skin, W2(th, 0.85, sh)], [s * 0.082, 0.375, 0.008, 0.047, 0.051, skin, W2(th, 0.5, sh)], [s * 0.082, 0.33, 0, 0.047, 0.051, skin, W2(th, 0.12, sh)], [s * 0.083, 0.27, -0.008, 0.049, 0.053, skin, W1(sh)], [s * 0.083, 0.2, -0.006, 0.042, 0.045, skin, W1(sh)], [s * 0.083, 0.198, -0.006, 0.046, 0.049, white, W1(sh)], [s * 0.084, 0.12, -0.002, 0.036, 0.04, white, W1(sh)], [s * 0.084, 0.075, 0, 0.038, 0.042, white, W2(sh, 0.4, ft)], [s * 0.084, 0.05, 0, e, e, white, W1(ft)]], 11);
    tube([[s * 0.085, 0.045, -0.075, e, e, shoe, W1(ft)], [s * 0.085, 0.05, -0.07, 0.034, 0.034, shoe, W1(ft)], [s * 0.085, 0.056, -0.03, 0.045, 0.05, shoe, W1(ft)], [s * 0.086, 0.055, 0.03, 0.047, 0.05, shoe, W1(ft)], [s * 0.088, 0.042, 0.085, 0.05, 0.036, shoe, W1(ft)], [s * 0.088, 0.036, 0.125, 0.042, 0.028, white, W1(ft)], [s * 0.087, 0.032, 0.152, 0.022, 0.018, white, W1(ft)], [s * 0.087, 0.03, 0.158, e, e, white, W1(ft)]], 12, 'z');
    tube([[s * 0.086, 0.012, -0.08, e, e, sole, W1(ft)], [s * 0.086, 0.012, -0.078, 0.04, 0.012, sole, W1(ft)], [s * 0.087, 0.012, 0.04, 0.052, 0.012, sole, W1(ft)], [s * 0.088, 0.012, 0.13, 0.044, 0.012, sole, W1(ft)], [s * 0.087, 0.012, 0.16, e, e, sole, W1(ft)]], 10, 'z');
    // 耳
    tube([[s * 0.128, 1.265, 0, e, e, skin, W1('hd')], [s * 0.138, 1.252, 0, 0.017, 0.022, skin, W1('hd')], [s * 0.138, 1.222, 0, 0.016, 0.022, skin, W1('hd')], [s * 0.13, 1.2, 0.004, e, e, skin, W1('hd')]], 8); }
  // 頭：あごを細く
  const hy = HC[1], hr = []; for (let i = 0; i <= 14; i++) { const a = i / 14 * Math.PI, y = Math.cos(a), r = Math.max(0.008, Math.sin(a)), j = y < 0 ? 1 - 0.2 * Math.pow(-y, 1.3) : 1; hr.push([0, hy + y * 0.15, y < 0 ? 0.012 * -y : 0, 0.134 * r * j, 0.14 * r * j, skin, W1('hd')]); } tube(hr, 20);
  // かみ：顔の所だけ、内がわへしまう
  { const seg = 30, rows = 18, rings = [], b0 = pos.length / 3, st = o.style; for (let i = 0; i <= rows; i++) { const th = i / rows * Math.PI * 0.86, y = Math.cos(th), sr = Math.sin(th); for (let k = 0; k < seg; k++) { const a = k / seg * TAU, fx = Math.sin(a), fz = Math.cos(a); // fz=前
        const zig = 0.07 * Math.abs(((k * (st === 'spike' ? 5 : 3) / seg) % 1) - 0.5) * 2, hl = fz > 0.12 ? (st === 'side' ? 0.40 + fx * 0.22 : 0.42) + zig : Math.abs(fz) <= 0.12 ? 0.05 : -0.55; const side2 = Math.abs(fx) > 0.62 && fz > -0.1 && fz < 0.75; const low = st === 'bob' || st === 'long' ? (side2 ? -0.62 : fz < 0 ? -0.85 : hl) : side2 && fz < 0.35 ? -0.02 : hl;
        const inn = y < low; let R = inn ? 0.84 : 1.12; if (!inn && st === 'spike') R += 0.10 * Math.max(0, Math.sin(k * 1.9 + i * 2.3)) * (y > 0.2 ? 1 : 0.3); if (!inn && (st === 'bob' || st === 'long') && y < 0) R += 0.05; if (!inn) R += 0.012 * Math.sin(a * 9);
        const wy = (st === 'long' && fz < 0.2 && y < -0.2 && !inn) ? 0.05 * (-y) : 0;
        pos.push(fx * sr * 0.136 * R, hy + y * 0.152 * R - wy + (inn ? 0 : 0.004), fz * sr * 0.142 * R - 0.004); const sh = 1 + 0.12 * Math.sin(a * 9); cl.push(hairC.r * sh, hairC.g * sh, hairC.b * sh); si.push(BI.hd, 0, 0, 0); sw.push(1, 0, 0, 0); } }
    for (let j = 0; j < rows; j++) for (let i = 0; i < seg; i++) { const a = b0 + j * seg + i, b = b0 + j * seg + (i + 1) % seg, c = a + seg, d = b + seg; idx.push(a, c, b, b, c, d); } }
  if (o.style === 'tail' || o.style === 'twin') for (const s of o.style === 'twin' ? [1, -1] : [0]) { const x = s * 0.15, z = s ? -0.05 : -0.15, y = 1.31; tube([[x, y + 0.03, z, e, e, hairC, W1('hd')], [x, y + 0.02, z, 0.022, 0.022, band, W1('hd')], [x + s * 0.01, y, z - 0.012, 0.026, 0.026, band, W1('hd')], [x + s * 0.02, y - 0.004, z - 0.02, 0.04, 0.036, hairC, W1('hd')], [x + s * 0.035, y - 0.07, z - 0.045, 0.046, 0.042, hairC, W1('hd')], [x + s * 0.035, y - 0.15, z - 0.045, 0.034, 0.032, hairC, W1('hd')], [x + s * 0.025, y - 0.22, z - 0.03, 0.012, 0.012, hairC, W1('hd')], [x + s * 0.02, y - 0.235, z - 0.028, e, e, hairC, W1('hd')]], 10); }
  // はちまき
  tube([[0, 1.318, -0.006, 0.146, 0.153, band, W1('hd')], [0, 1.317, -0.006, 0.157, 0.164, band, W1('hd')], [0, 1.29, -0.008, 0.161, 0.168, band, W1('hd')], [0, 1.289, -0.008, 0.148, 0.155, band, W1('hd')]], 24);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(cl, 3)); g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(si, 4)); g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sw, 4)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
const HC = [0, 1.235, 0];
// 顔の絵（4つの表情）
const faceTex = canvasTex(1024, 256, (g) => {
  const eye = (x, y, m) => { g.lineCap = 'round'; if (m === 'joy') { g.strokeStyle = '#2b1a14'; g.lineWidth = 9; g.beginPath(); g.arc(x, y + 8, 20, Math.PI * 1.12, Math.PI * 1.88); g.stroke(); return; } if (m === 'gt') { const s = x % 256 < 128 ? 1 : -1; g.strokeStyle = '#2b1a14'; g.lineWidth = 9; g.beginPath(); g.moveTo(x - 15 * s, y - 14); g.lineTo(x + 13 * s, y); g.lineTo(x - 15 * s, y + 14); g.stroke(); return; }
    const h = m === 'eff' ? 22 : 29; g.fillStyle = '#fff'; g.beginPath(); g.ellipse(x, y, 21, h, 0, 0, TAU); g.fill(); g.fillStyle = '#3a2116'; g.beginPath(); g.ellipse(x, y + 3, 15, h - 5, 0, 0, TAU); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.ellipse(x - 5, y - 8, 6, 8, 0, 0, TAU); g.fill(); g.strokeStyle = '#2b1a14'; g.lineWidth = 7; g.beginPath(); g.arc(x, y - 1, 24, Math.PI * 1.15, Math.PI * 1.85); g.stroke(); };
  ['nor', 'eff', 'joy', 'gt'].forEach((m, i) => { const X = i * 256; eye(X + 80, 118, m); eye(X + 176, 118, m); g.strokeStyle = '#4a2a1a'; g.lineWidth = 8; const by = m === 'eff' ? 80 : 72, k = m === 'eff' ? 10 : m === 'gt' ? -8 : -2; g.beginPath(); g.moveTo(X + 58, by - k); g.lineTo(X + 98, by + k); g.moveTo(X + 198, by - k); g.lineTo(X + 158, by + k); g.stroke();
    g.fillStyle = 'rgba(255,110,90,.34)'; g.beginPath(); g.ellipse(X + 50, 158, 20, 12, 0, 0, TAU); g.ellipse(X + 206, 158, 20, 12, 0, 0, TAU); g.fill();
    g.fillStyle = 'rgba(170,90,60,.55)'; g.beginPath(); g.ellipse(X + 128, 150, 6, 4, 0, 0, TAU); g.fill();
    if (m === 'nor') { g.strokeStyle = '#8c3a2a'; g.lineWidth = 7; g.beginPath(); g.arc(X + 128, 170, 18, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke(); } else if (m === 'eff') { g.fillStyle = '#8c2f25'; g.beginPath(); g.ellipse(X + 128, 186, 13, 10, 0, 0, TAU); g.fill(); } else { g.fillStyle = '#8c2f25'; g.beginPath(); g.moveTo(X + 98, 172); g.quadraticCurveTo(X + 128, 180, X + 158, 172); g.quadraticCurveTo(X + 152, 214, X + 128, 214); g.quadraticCurveTo(X + 104, 214, X + 98, 172); g.fill(); g.fillStyle = '#ff9a8a'; g.beginPath(); g.ellipse(X + 128, 205, 16, 8, 0, 0, TAU); g.fill(); } });
});
faceTex.generateMipmaps = true;
const gradT = new THREE.DataTexture(new Uint8Array([150, 205, 255]), 3, 1, THREE.RedFormat); gradT.minFilter = gradT.magFilter = THREE.NearestFilter; gradT.needsUpdate = true;
const bodyMat = new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: gradT });
const lineMat = new THREE.MeshBasicMaterial({ color: 0x3a2014, side: THREE.BackSide }); lineMat.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', 'vec3 transformed = position + normal * 0.0085;').replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normal;'); };
function faceGeo(k) { const g = new THREE.BufferGeometry(), pos = [], uv = [], idx = [], n = 10; for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const u = i / n, v = j / n, a = (u - 0.5) * 1.75, y = 0.52 - v * 1.38, r = Math.sqrt(Math.max(0.02, 1 - y * y)), q = y < 0 ? 1 - 0.2 * Math.pow(-y, 1.3) : 1; pos.push(Math.sin(a) * r * q * 0.1375, y * 0.153, Math.cos(a) * r * q * 0.1435 + (y < 0 ? 0.012 * -y : 0)); uv.push((k + u) / 4, 1 - v); } for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i; idx.push(a, a + n + 1, a + 1, a + 1, a + n + 1, a + n + 2); } g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); return g; }
const FG = [0, 1, 2, 3].map(faceGeo), faceMat = new THREE.MeshBasicMaterial({ map: faceTex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
const SKINS = [0xffd9b8, 0xf6c69c, 0xffe0c4, 0xe3a878, 0xf9cfa8, 0xc98d5e], HAIRS = [0x3a2418, 0x241814, 0x5a3520, 0x6d4223, 0x2d2430, 0x4a2c1a], STY = ['short', 'tail', 'spike', 'bob', 'side', 'twin', 'long'];
class Actor {
  constructor(team, i) {
    const id = team * 7 + i; this.geo = bodyGeo({ skin: SKINS[(id * 5 + 1) % 6], shirt: TEAM[team].c, shoe: [0x3fa7a0, 0xe9b83c, 0x7a6bd0, 0xef7f9b][id % 4], hair: HAIRS[(id * 7 + 2) % 6], style: STY[(id * 2 + team) % 7] });
    this.bones = BN.map(() => new THREE.Bone()); BN.forEach((n, k) => { const p = PAR[n]; const a = JP[n], b = p ? JP[p] : [0, 0, 0]; this.bones[k].position.set(a[0] - b[0], a[1] - b[1], a[2] - b[2]); if (p) this.bones[BI[p]].add(this.bones[k]); });
    this.g = new THREE.Group(); this.g.add(this.bones[0]); this.g.updateMatrixWorld(true); const sk = new THREE.Skeleton(this.bones);
    this.m = new THREE.SkinnedMesh(this.geo, bodyMat); this.o = new THREE.SkinnedMesh(this.geo, lineMat); for (const m of [this.m, this.o]) { this.g.add(m); m.bind(sk, new THREE.Matrix4()); m.frustumCulled = false; } this.m.castShadow = true; this.m.receiveShadow = false;
    this.f = new THREE.Mesh(FG[0], faceMat); this.f.position.set(0, HC[1] - JP.hd[1], 0); this.bones[BI.hd].add(this.f); this.f.renderOrder = 3; this.sz = 1.12 + ((id * 37) % 10) / 100; this.q = BN.map(() => new THREE.Quaternion()); this.hy = 0.7; this.hx = 0; this.roll = 0; scene.add(this.g); this.t = i * 0.7;
  }
  hand(k, v) { return this.bones[BI[k]].getWorldPosition(v); }
  dispose() { scene.remove(this.g); this.geo.dispose(); }
}
const _e = new THREE.Euler(), _q = new THREE.Quaternion(), V0 = [0, 0, 0];
const mix = (A, B2, k) => { const o = {}; for (const n of BN) { const a = A[n] || V0, b = B2[n] || V0; o[n] = [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)]; } o.dy = lerp(A.dy || 0, B2.dy || 0, k); o.up = lerp(A.up || 0, B2.up || 0, k); return o; };
function squat(P2, d, sp = 0.1) { const a = Math.acos(clamp(1 - d / 0.6, 0.3, 1)); P2.dy = -d; P2.thL = [-a, 0, sp]; P2.thR = [-a, 0, -sp]; P2.shL = [a * 2, 0, 0]; P2.shR = [a * 2, 0, 0]; P2.ftL = [-a, 0, -sp]; P2.ftR = [-a, 0, sp]; return P2; }
const POSE = {
  stand: t => squat({ sp: [0.05, 0, 0], hd: [0, Math.sin(t * 0.8) * 0.15, 0], uaL: [0.05, 0, 0.14], uaR: [0.05, 0, -0.14], faL: [-0.25, 0, 0], faR: [-0.25, 0, 0] }, 0.012 + 0.006 * Math.sin(t * 2.4), 0.06),
  ready: t => squat({ hip: [0.12, 0, 0], sp: [0.18, 0, 0], ch: [0.06, 0, 0], hd: [-0.3, 0, 0], uaL: [-0.62, 0, 0.22], uaR: [-0.62, 0, -0.22], faL: [-0.95, 0, -0.25], faR: [-0.95, 0, 0.25], haL: [-0.2, 0, 0], haR: [-0.2, 0, 0] }, 0.075 + 0.02 * Math.abs(Math.sin(t * 5)), 0.17),
  catch: () => squat({ hip: [0.2, 0, 0], sp: [0.25, 0, 0], ch: [0.08, 0, 0], hd: [-0.4, 0, 0], uaL: [-1.05, 0, -0.1], uaR: [-1.05, 0, 0.1], faL: [-0.55, 0, -0.22], faR: [-0.55, 0, 0.22], haL: [-0.5, 0, 0], haR: [-0.5, 0, 0] }, 0.15, 0.24),
  hug: () => squat({ hip: [0.25, 0, 0], sp: [0.38, 0, 0], ch: [0.2, 0, 0], hd: [-0.2, 0, 0], uaL: [-0.6, 0, -0.05], uaR: [-0.6, 0, 0.05], faL: [-1.5, 0, -0.5], faR: [-1.5, 0, 0.5] }, 0.2, 0.2),
  hold: t => squat({ sp: [0.06, 0, 0], ch: [0, -0.15, 0], hd: [0, 0.12, 0], uaL: [-0.55, 0, -0.02], uaR: [-0.55, 0, 0.02], faL: [-1.05, 0, -0.42], faR: [-1.05, 0, 0.42] }, 0.03 + 0.012 * Math.sin(t * 4), 0.12),
  back: () => ({ dy: -0.06, hip: [-0.08, -0.55, 0], sp: [-0.12, -0.3, 0], ch: [-0.1, -0.45, 0], hd: [0.1, 0.95, 0], uaL: [-1.35, 0, 0.35], faL: [-0.35, 0, 0], uaR: [0.55, 0, -1.75], faR: [0, 0, -1.25], haR: [0, 0, -0.35], thL: [-0.95, 0.3, 0.05], shL: [0.95, 0, 0], ftL: [0.1, 0, 0], thR: [0.12, 0, -0.1], shR: [0.3, 0, 0], ftR: [-0.3, 0.3, 0] }),
  snap: () => ({ dy: -0.11, hip: [0.15, 0.35, 0], sp: [0.25, 0.2, 0], ch: [0.2, 0.4, 0], hd: [-0.35, -0.6, 0], uaL: [0.5, 0, 0.35], faL: [-1.2, 0, 0], uaR: [-1.9, 0, 0.1], faR: [-0.12, 0, 0], thL: [-0.72, 0, 0.05], shL: [0.62, 0, 0], ftL: [-0.05, 0, 0], thR: [0.55, 0, -0.08], shR: [0.35, 0, 0], ftR: [0.5, 0, 0] }),
  follow: () => ({ dy: -0.14, hip: [0.25, 0.5, 0], sp: [0.38, 0.25, 0], ch: [0.25, 0.4, 0], hd: [-0.5, -0.7, 0], uaL: [0.7, 0, 0.3], faL: [-1.3, 0, 0], uaR: [-0.55, 0, 0.55], faR: [-0.35, 0, 0.2], thL: [-0.78, 0, 0.05], shL: [0.8, 0, 0], ftL: [-0.1, 0, 0], thR: [0.4, 0, -0.08], shR: [1.0, 0, 0], ftR: [0.6, 0, 0] }),
  push: () => ({ dy: -0.02, sp: [0.12, 0, 0], ch: [0.05, 0, 0], hd: [-0.15, 0, 0], uaL: [-1.9, 0, 0.12], uaR: [-1.9, 0, -0.12], faL: [-0.15, 0, 0], faR: [-0.15, 0, 0], thL: [-0.35, 0, 0], shL: [0.35, 0, 0], thR: [0.25, 0, 0], shR: [0.1, 0, 0], ftR: [0.35, 0, 0] }),
  oops: t => ({ dy: 0, up: 0, sp: [-0.28, 0.12 * Math.sin(t * 13), 0], ch: [-0.12, 0, 0], hd: [-0.18, 0, 0.18 * Math.sin(t * 13)], uaL: [0.1, 0, 2.45 + 0.3 * Math.sin(t * 22)], uaR: [0.1, 0, -2.45 + 0.3 * Math.sin(t * 22)], faL: [0, 0, 0.45], faR: [0, 0, -0.45], thL: [-0.5, 0, 0.35], shL: [0.9, 0, 0], thR: [-0.2, 0, -0.4], shR: [0.75, 0, 0], ftL: [0.3, 0, 0], ftR: [0.3, 0, 0] }),
  yay: t => { const j = Math.max(0, Math.sin(t * 7)), o = squat({ sp: [-0.1, 0, 0], hd: [-0.2, 0, 0], uaL: [0, 0, 2.6], uaR: [0, 0, -2.6], faL: [0, 0, 0.35 * (1 - j)], faR: [0, 0, -0.35 * (1 - j)] }, 0.09 * (1 - j), 0.12); o.up = j * 0.24; return o; },
  bow: () => ({ hip: [0.5, 0, 0], sp: [0.45, 0, 0], ch: [0.1, 0, 0], hd: [0.15, 0, 0], uaL: [-0.5, 0, 0.02], uaR: [-0.5, 0, -0.02], faL: [-0.1, 0, 0], faR: [-0.1, 0, 0], thL: [-0.5, 0, 0], thR: [-0.5, 0, 0] }),
};
function runPose(ph, m, lx, lz, base, arms) { // ph=足の回り、(lx,lz)=体から見た進む向き
  const o = Object.assign({}, base), A = 0.95 * m, s = Math.sin(ph), c = Math.cos(ph), leg = (S, f, r) => { const kn = 0.25 * m + 1.25 * m * Math.max(0, r); o['th' + S] = [-A * f * lz - 0.18 * m - 0.35 * m * Math.max(0, r), 0, A * f * lx * 0.62]; o['sh' + S] = [kn, 0, 0]; o['ft' + S] = [0.35 * m * -f, 0, 0]; };
  leg('L', s, c * sgn(lz + 0.01)); leg('R', -s, -c * sgn(lz + 0.01)); o.dy = -0.035 * m + 0.045 * m * Math.abs(c); const l0 = base.hip || V0; o.hip = [l0[0] + 0.14 * m * lz, 0.18 * m * s * lz, -0.12 * lx * m]; o.sp = [(base.sp || V0)[0] + 0.12 * m * lz, -0.2 * m * s * lz, -0.06 * lx * m]; o.ch = [0.04, -0.16 * m * s * lz, 0];
  if (arms) { o.uaL = [0.95 * m * s, 0, 0.16]; o.uaR = [-0.95 * m * s, 0, -0.16]; o.faL = [-1.5 * m, 0, -0.1]; o.faR = [-1.5 * m, 0, 0.1]; o.hd = [-0.12, 0, 0]; } return o;
}
const actors = [];
const ball = new THREE.Group(); { const tx = canvasTex(256, 128, (g, w, h) => { g.fillStyle = '#ffd23c'; g.fillRect(0, 0, w, h); g.strokeStyle = '#c98a10'; g.lineWidth = 3; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(i * 64 + 6, 0); g.bezierCurveTo(i * 64 + 40, 40, i * 64 - 20, 88, i * 64 + 6, h); g.stroke(); } g.fillStyle = '#fff'; g.fillRect(0, 54, w, 20); g.fillStyle = '#e8492e'; g.fillRect(0, 60, w, 8); });
  const m = new THREE.Mesh(new THREE.SphereGeometry(K.R, 24, 16), new THREE.MeshStandardMaterial({ map: tx, roughness: 0.45 })); const o = new THREE.Mesh(new THREE.SphereGeometry(K.R * 1.1, 18, 12), new THREE.MeshBasicMaterial({ color: 0x4a2a0a, side: THREE.BackSide })); ball.add(m, o); ball.ball = m; scene.add(ball); }
const flat = (g, c, op = 1) => { const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: op, depthWrite: false })); m.rotation.x = -Math.PI / 2; m.position.y = 0.014; m.visible = false; m.renderOrder = 1; scene.add(m); return m; };
const ringMe = [0, 1].map(t => flat(new THREE.RingGeometry(0.3, 0.38, 40), t ? 0x8fd0ff : 0xffe45c)), ringT = flat(new THREE.RingGeometry(0.34, 0.45, 40), 0xff2f1f), ringB = flat(new THREE.CircleGeometry(0.15, 24), 0x2a1608, 0.42), ringP = flat(new THREE.RingGeometry(0.16, 0.24, 30), 0xffffff, 0.8);
const TR = 22, trG = new THREE.BufferGeometry(), trP = new Float32Array(TR * 6), trC = new Float32Array(TR * 8); trG.setAttribute('position', new THREE.BufferAttribute(trP, 3)); trG.setAttribute('color', new THREE.BufferAttribute(trC, 4)); { const ix = []; for (let i = 0; i < TR - 1; i++) { const a = i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } trG.setIndex(ix); }
const trail = new THREE.Mesh(trG, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending })); trail.frustumCulled = false; scene.add(trail); let trPts = [];

const _v = new THREE.Vector3(), _v2 = new THREE.Vector3(), _v3 = new THREE.Vector3();
function sync() { while (actors.length) actors.pop().dispose(); for (const p of P) actors.push(new Actor(p.team, p.orig ? 6 : p.i)); buildGym(); }
function poseOf(p, a, dt) {
  const t = a.t, mv = hyp(p.vx, p.vz), m = clamp(mv / 3.4, 0, 1), cs = Math.cos(p.face), sn = Math.sin(p.face), lz = mv > 0.05 ? (p.vx * sn + p.vz * cs) / mv : 1, lx = mv > 0.05 ? (p.vx * cs - p.vz * sn) / mv : 0;
  let o, k = 16, face = 0; const near = B.team !== p.team && p.role === 'in';
  if (G.phase === 'end') { const w = G.over === p.team; if (G.end < 1.9) { o = w ? POSE.yay(t) : POSE.stand(t); face = w ? 2 : 0; } else if (G.end < 3.1) { o = POSE.bow(); k = 9; } else { o = w ? POSE.yay(t) : POSE.stand(t); face = 2; } if (p.role === 'walk') { } return [o, k, face]; }
  if (p.act === 'hit') { const u = p.t; o = POSE.oops(t); o.up = u < 0.55 ? 0.34 * Math.sin(u / 0.55 * Math.PI) : 0; if (u > 0.55) { o = squat(o, 0.05 + 0.02 * Math.sin(t * 20), 0.12); o.up = 0; } return [o, 24, 3]; }
  if (p.act === 'wind') { const u = p.t / p.dur; if (p.w.kind === 'pass') { o = u < 0.5 ? POSE.hug() : POSE.push(); return [o, 26, 1]; } o = u < 0.72 ? mix(POSE.hold(t), POSE.back(), sm(u / 0.4)) : mix(POSE.back(), POSE.snap(), sm((u - 0.72) / 0.28)); return [o, 34, 1]; }
  if (p.act === 'follow') { o = p.w && p.w.kind === 'pass' ? POSE.push() : mix(POSE.snap(), POSE.follow(), sm(p.t / 0.12)); return [o, 28, 1]; }
  if (p.act === 'catch') return [POSE.catch(), 34, 1];
  if (p.act === 'got') return [POSE.hug(), 32, 2];
  if (p.act === 'leap') { const cs2 = (p.lx * cs - p.lz * sn), u = p.t / p.dur; o = squat({ hip: [0, 0, -0.42 * cs2], sp: [0.1, 0, -0.3 * cs2], ch: [0, 0, -0.1 * cs2], hd: [0, 0, 0.35 * cs2], uaL: [-0.3, 0, 1.25], uaR: [-0.3, 0, -1.25], faL: [0, 0, 0.5], faR: [0, 0, -0.5] }, u > 0.55 ? 0.16 : 0.05, 0.15); if (cs2 > 0) { o.thL[2] = 0.7; o.thR[2] = -0.25; } else { o.thR[2] = -0.7; o.thL[2] = 0.25; } return [o, 26, 1]; }
  const held = B.holder === p, base = held ? POSE.hold(t) : near && p.role === 'in' ? POSE.ready(t) : POSE.stand(t);
  if (p.role === 'walk') { o = runPose(p.phase, m, lx, lz, base, true); if (p.dest === 'out') { o.uaR = [0, 0, -2.75 + 0.35 * Math.sin(t * 11)]; o.faR = [0, 0, -0.2]; } else { o.uaL = [0, 0, 2.6]; o.uaR = [0, 0, -2.6]; } return [o, 18, 2]; }
  if (B.st === 'air' && B.target === p && B.kind === 'pass') { o = Object.assign({}, base, { uaL: [-1.7, 0, 0.1], uaR: [-1.7, 0, -0.1], faL: [-0.3, 0, 0], faR: [-0.3, 0, 0] }); return [m > 0.08 ? runPose(p.phase, m, lx, lz, o, false) : o, 18, 0]; }
  o = m > 0.08 ? runPose(p.phase, m, lx, lz, base, !held && !near) : base; return [o, 18, held ? 1 : 0];
}
function applyPose(a, o, k, dt) {
  const f = 1 - Math.exp(-k * dt); for (let i = 0; i < BN.length; i++) { const e = o[BN[i]] || V0; _e.set(e[0], e[1], e[2]); _q.setFromEuler(_e); a.q[i].slerp(_q, f); a.bones[i].quaternion.copy(a.q[i]); }
  a.hy = lerp(a.hy, 0.7 + (o.dy || 0), f); a.upy = lerp(a.upy || 0, o.up || 0, Math.min(1, f * 1.6)); a.bones[0].position.y = a.hy + a.upy;
}
function drawActors(dt) {
  P.forEach((p, i) => { const a = actors[i]; if (!a) return; a.t += dt; const [o, k, fc] = poseOf(p, a, dt); applyPose(a, o, k, dt); a.g.position.set(p.x, p.y, p.z); a.g.rotation.y = p.face; a.g.scale.setScalar(a.sz); a.f.geometry = FG[fc]; a.g.updateMatrixWorld(true); });
}
function placeBall(dt) {
  if (B.st === 'held' && B.holder) { const p = B.holder, a = actors[P.indexOf(p)]; if (a) { a.hand('haL', _v); a.hand('haR', _v2); if (p.act === 'wind' && p.w.kind === 'atk') { const u = clamp(p.t / p.dur / 0.25, 0, 1); a.bones[BI.haR].localToWorld(_v3.set(0.02, -0.13, 0.03)); _v.lerp(_v2, 0.5).lerp(_v3, u); } else { _v.lerp(_v2, 0.5); _v.x += Math.sin(p.face) * 0.05; _v.z += Math.cos(p.face) * 0.05; _v.y += 0.01; } ball.position.lerp(_v, 1 - Math.exp(-40 * dt)); } trPts = []; }
  else { ball.position.set(B.x, B.y, B.z); ball.ball.rotation.x += B.v.z / K.R * dt * 0.7; ball.ball.rotation.z -= B.v.x / K.R * dt * 0.7; ball.ball.rotation.y += B.w.y * dt; }
  ringB.visible = true; ringB.position.set(ball.position.x, 0.012, ball.position.z); ringB.scale.setScalar(clamp(1.05 - ball.position.y * 0.18, 0.5, 1)); ringB.material.opacity = B.st === 'held' ? 0 : clamp(0.5 - ball.position.y * 0.1, 0.2, 0.5);
  // 飛んだあと
  if (B.st === 'air' && (B.live || B.pend)) trPts.unshift(ball.position.clone()); else if (trPts.length) trPts.pop(); if (trPts.length > TR) trPts.length = TR;
  const c = B.fire ? [1, 0.45, 0.1] : [1, 0.9, 0.5]; for (let i = 0; i < TR; i++) { const p = trPts[Math.min(i, trPts.length - 1)] || ball.position, w = K.R * 0.95 * (1 - i / TR), al = trPts.length ? (1 - i / TR) * 0.55 : 0; const q = trPts[Math.min(i + 1, trPts.length - 1)] || p; _v.subVectors(p, q); _v2.subVectors(cam.position, p); _v.cross(_v2); if (_v.lengthSq() < 1e-9) _v.set(1, 0, 0); _v.normalize().multiplyScalar(w); trP.set([p.x + _v.x, p.y + _v.y, p.z + _v.z, p.x - _v.x, p.y - _v.y, p.z - _v.z], i * 6); trC.set([c[0], c[1], c[2], al, c[0], c[1], c[2], al], i * 8); }
  trG.attributes.position.needsUpdate = trG.attributes.color.needsUpdate = true;
}

// ---- カメラ ----
let W = 0, Hh = 0, asp = 0.75; const cs = { x: 0, z: 0, zoom: 1, kick: 0, sh: 0, dir: 0 };
const camP = { x: 0, y: 8, z: 12, tx: 0, ty: 0.6, tz: 0 };
function camera(dt) {
  if (mode === 'lab') { labCam(dt); return; }
  const wide = asp > 1.1, two = OPT.two && G.phase !== 'demo'; let pitch = two ? 1.02 : wide ? 0.6 : 0.72, fov = wide ? 36 : 44;
  const full = C.W + C.O * 2 + 0.6, need = wide ? (C.L + C.O) * 2 * (OPT.off ? 0.5 : 0.62) : Math.min(full, OPT.off ? 11 : full) * (two ? 1 : 0.8);
  const hf = Math.tan(fov * Math.PI / 360); let D = wide ? need / (2 * hf) * 1.02 : need / (2 * hf * asp); if (two) D = Math.max(D, (C.L + C.O) * 2 * Math.sin(pitch) / (2 * hf) * 1.12);
  let fx = B.x, fz = B.z; const me = ctl[0]; if (!two && me && G.phase !== 'demo') { fx = lerp(me.x, B.x, 0.35); }
  const last = G.phase === 'play' && !two && (G.last[0] || G.last[1]); let zoom = last ? 0.9 : 1, foc = 0;
  if (G.phase === 'play' && !two && G.slow < 1 && !RM) { zoom *= 0.86; foc = 0.55; }
  if (G.phase === 'end' && !two) { const w = inf(G.over)[0]; if (w) { zoom = 0.62; foc = 1; fx = w.x; fz = w.z; } } else if (G.phase === 'ready') zoom = 1.06 - 0.06 * sm(G.t / 1.2);
  const mxx = wide ? 0 : Math.max(0, full / 2 - need * zoom / 2 + 0.15), tz0 = two ? 0 : wide ? (G.phase === 'demo' ? C.L * 0.55 : 0.6) + (OPT.off ? clamp(B.z * 0.4, -4, 4) : 0) : (C.L * (G.phase === 'demo' ? 0.62 : 0.12)) + (OPT.off ? clamp(B.z * 0.35, -3, 3) : 0);
  const gx = foc && G.phase === 'end' ? fx * 0.8 : clamp(fx * (wide ? 0.15 : 0.55), -mxx, mxx), gz = foc ? lerp(tz0, me && G.phase !== 'end' ? me.z - 1.2 : fz, foc * 0.7) : tz0;
  const q = 1 - Math.exp(-dt * (foc ? 6 : 3)); cs.x += (gx - cs.x) * q; cs.z += (gz - cs.z) * q; cs.zoom += (zoom - cs.zoom) * q; cs.sh *= Math.exp(-dt * 9);
  const d = D * cs.zoom, sx = RM ? 0 : Math.sin(performance.now() * 0.09) * cs.sh * 0.09, sy = RM ? 0 : Math.cos(performance.now() * 0.11) * cs.sh * 0.07;
  cam.fov = fov; cam.aspect = asp; cam.position.set(cs.x + sx, 0.6 + Math.sin(pitch) * d + sy, cs.z + Math.cos(pitch) * d); cam.lookAt(cs.x + sx, 0.6, cs.z); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
}
const proj = (x, y, z) => { _v3.set(x, y, z).project(cam); return { x: (_v3.x * 0.5 + 0.5) * W, y: (0.5 - _v3.y * 0.5) * Hh }; };

// ---- 上にかさねる絵（文字・つぶ・しるし） ----
const pops = [], bits = [];
const pop = (s, x, y, z, c = '#fff', size = 22, life = 1.0, sub2 = '') => { pops.push({ s, x, y, z, c, size, t: 0, life, sub2 }); if (pops.length > 7) pops.shift(); };
function burst(x, y, z, n, c, v = 3) { for (let i = 0; i < (RM ? n / 3 : n); i++) { const a = Math.random() * TAU, u = Math.random() * 0.8 + 0.2; bits.push({ x, y, z, vx: Math.cos(a) * v * u, vy: Math.random() * v * 0.9, vz: Math.sin(a) * v * u, t: 0, life: 0.45 + Math.random() * 0.4, c: Array.isArray(c) ? c[i % c.length] : c, r: 2 + Math.random() * 3.4, a: Math.random() * 6 }); } }
let flash = 0, waves = [];
function overlay(dt) {
  const g = octx, S = Math.min(1.35, Math.max(0.9, W / 420)); g.clearRect(0, 0, W, Hh);
  if (mode === 'lab') { labOverlay(g, S); return; }
  if (G.phase === 'play' && (G.last[0] || (OPT.two && G.last[1])) ) { const a = 0.22 + 0.1 * Math.sin(now * 5), q = g.createRadialGradient(W / 2, Hh / 2, Hh * 0.35, W / 2, Hh / 2, Hh * 0.75); q.addColorStop(0, 'rgba(120,20,0,0)'); q.addColorStop(1, `rgba(120,20,0,${a})`); g.fillStyle = q; g.fillRect(0, 0, W, Hh); }
  if (G.slow < 1 && G.phase === 'play') { const c = proj(B.x, B.y, B.z); g.strokeStyle = 'rgba(255,255,255,.4)'; g.lineWidth = 2; for (let i = 0; i < 22; i++) { const a = i / 22 * TAU + now, r = Hh * (0.42 + 0.06 * ((i * 7) % 5)); g.beginPath(); g.moveTo(c.x + Math.cos(a) * r, c.y + Math.sin(a) * r); g.lineTo(c.x + Math.cos(a) * r * 1.6, c.y + Math.sin(a) * r * 1.6); g.stroke(); } }
  for (let i = waves.length - 1; i >= 0; i--) { const w = waves[i]; w.t += dt; const u = w.t / 0.4; if (u > 1) { waves.splice(i, 1); continue; } const c = proj(w.x, w.y, w.z); g.strokeStyle = w.c; g.globalAlpha = 1 - u; g.lineWidth = 9 * (1 - u) + 1; g.beginPath(); g.arc(c.x, c.y, (14 + 62 * Math.sqrt(u)) * S, 0, TAU); g.stroke(); if (w.star) for (let k = 0; k < 10; k++) { const a = k / 10 * TAU + 0.2, r0 = (20 + 40 * u) * S, r1 = (30 + 74 * Math.sqrt(u)) * S; g.beginPath(); g.moveTo(c.x + Math.cos(a) * r0, c.y + Math.sin(a) * r0); g.lineTo(c.x + Math.cos(a) * r1, c.y + Math.sin(a) * r1); g.stroke(); } g.globalAlpha = 1; }
  for (let i = bits.length - 1; i >= 0; i--) { const b = bits[i]; b.t += dt; if (b.t > b.life) { bits.splice(i, 1); continue; } b.vy -= 7 * dt; b.x += b.vx * dt; b.y = Math.max(0.02, b.y + b.vy * dt); b.z += b.vz * dt; const c = proj(b.x, b.y, b.z); g.save(); g.translate(c.x, c.y); g.rotate(b.a + b.t * 7); g.globalAlpha = 1 - b.t / b.life; g.fillStyle = b.c; g.fillRect(-b.r, -b.r * 0.6, b.r * 2, b.r * 1.2); g.restore(); }
  // あなたのしるし
  if (G.phase !== 'demo' && G.phase !== 'end') for (let t = 0; t < (OPT.two ? 2 : 1); t++) { const p = ctl[t]; if (!p) continue; const c = proj(p.x, 1.72 + p.y, p.z), y = Math.max(c.y, 100) - 5 * Math.abs(Math.sin(now * 5)); g.fillStyle = t ? '#7cc8ff' : '#ffe45c'; g.strokeStyle = '#3a2014'; g.lineWidth = 2.5; g.beginPath(); g.moveTo(c.x - 9 * S, y - 11 * S); g.lineTo(c.x + 9 * S, y - 11 * S); g.lineTo(c.x, y); g.closePath(); g.stroke(); g.fill();
    if (B.holder === p && G.phase === 'play') { const u = 1 - G.hold / SRC.SEC, bx = c.x, by = y - 27 * S; g.lineWidth = 5; g.strokeStyle = 'rgba(40,20,10,.55)'; g.beginPath(); g.arc(bx, by, 11 * S, 0, TAU); g.stroke(); g.strokeStyle = u < 0.35 ? '#ff4a2e' : '#fff'; g.beginPath(); g.arc(bx, by, 11 * S, -Math.PI / 2, -Math.PI / 2 + TAU * u); g.stroke(); g.fillStyle = '#fff'; g.font = `900 ${12 * S}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(Math.ceil(SRC.SEC - G.hold), bx, by + 1); } }
  const h = B.st === 'held' && B.holder.act === 'wind' && B.holder.w.kind === 'atk' && human(1 - B.holder.team) ? B.holder.w.target : null; if (h && G.phase === 'play') { const c = proj(h.x, 1.95, h.z); g.font = `900 ${34 * S}px ${FONT}`; txt(g, '！', c.x, c.y - 30 * S, '#ff3b22', 6); }
  for (const f of trace) if (f && f.length > 1) { g.lineCap = 'round'; for (let i = 1; i < f.length; i++) { g.strokeStyle = `rgba(255,255,255,${0.65 * i / f.length})`; g.lineWidth = 9 * i / f.length; g.beginPath(); g.moveTo(f[i - 1].x, f[i - 1].y); g.lineTo(f[i].x, f[i].y); g.stroke(); } }
  let used = []; for (let i = pops.length - 1; i >= 0; i--) { const q = pops[i]; q.t += dt; if (q.t > q.life) { pops.splice(i, 1); continue; } const c = proj(q.x, q.y, q.z), k = q.t < 0.12 ? 0.5 + q.t / 0.12 * 0.75 : q.t < 0.2 ? 1.25 - (q.t - 0.12) / 0.08 * 0.25 : 1; g.font = `900 ${q.size * S * k}px ${FONT}`; const w = g.measureText(q.s).width / 2 + 8; let x = clamp(c.x, w, W - w), y = clamp(c.y - q.t * 24, 74, Hh - 90); for (const u of used) if (Math.abs(u.y - y) < 34 && Math.abs(u.x - x) < w + u.w) y = u.y - 36; used.push({ x, y, w }); g.globalAlpha = clamp((q.life - q.t) / 0.25, 0, 1); txt(g, q.s, x, y, q.c, 6); if (q.sub2) { g.font = `800 ${12.5 * S}px ${FONT}`; txt(g, q.sub2, clamp(x, g.measureText(q.sub2).width / 2 + 6, W - g.measureText(q.sub2).width / 2 - 6), y + q.size * 0.85 * S, '#fff', 4); } g.globalAlpha = 1; }
  if (flash > 0) { g.fillStyle = `rgba(255,255,255,${flash * 0.5})`; g.fillRect(0, 0, W, Hh); flash = Math.max(0, flash - dt * 5); }
}
function txt(g, s, x, y, c, lw) { g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.strokeStyle = '#3a1c10'; g.lineWidth = lw; g.strokeText(s, x, y); g.fillStyle = c; g.fillText(s, x, y); }

// ================= 音（はじめは消音） =================
let AC = null, snd = false, nbuf = null;
function audio() { if (!AC) { AC = new (window.AudioContext || window.webkitAudioContext)(); nbuf = AC.createBuffer(1, AC.sampleRate, AC.sampleRate); const d = nbuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; } if (AC.state === 'suspended') AC.resume(); }
function tone(f0, f1, d, v = 0.2, ty = 'sine', at = 0) { if (!snd || !AC) return; const t = AC.currentTime + at, o = AC.createOscillator(), g = AC.createGain(); o.type = ty; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + d); g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(0.001, t + d); o.connect(g).connect(AC.destination); o.start(t); o.stop(t + d + 0.02); }
function noise(f, q, d, v = 0.3, at = 0, ty = 'bandpass') { if (!snd || !AC) return; const t = AC.currentTime + at, s = AC.createBufferSource(), b = AC.createBiquadFilter(), g = AC.createGain(); s.buffer = nbuf; s.loop = true; b.type = ty; b.frequency.value = f; b.Q.value = q; g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(0.001, t + d); s.connect(b).connect(g).connect(AC.destination); s.start(t); s.stop(t + d); }
const SE = { throw: a => noise(a ? 900 : 500, 1, 0.22, a ? 0.35 : 0.15), catch: p => { noise(1800, 0.7, 0.09, 0.7); tone(190, 80, 0.14, 0.5); if (p) { tone(880, 880, 0.12, 0.13, 'triangle', 0.05); tone(1320, 1320, 0.22, 0.13, 'triangle', 0.13); } }, hit: () => { tone(260, 90, 0.18, 0.45); noise(500, 0.8, 0.12, 0.4); tone(520, 260, 0.28, 0.12, 'triangle', 0.1); }, bounce: v => tone(150, 70, 0.12, Math.min(0.35, v * 0.07)), go: () => { for (let i = 0; i < 6; i++) tone(2300, 2350, 0.05, 0.1, 'square', i * 0.05); tone(2350, 2300, 0.35, 0.1, 'square', 0.3); }, near: () => { noise(2500, 2, 0.16, 0.25); tone(700, 1100, 0.12, 0.1, 'triangle', 0.05); }, cheer: () => { noise(1100, 0.5, 1.4, 0.22); noise(1900, 0.7, 1.1, 0.13, 0.1); [523, 659, 784, 1047].forEach((f, i) => tone(f, f, 0.22, 0.14, 'triangle', i * 0.11)); }, lose: () => [523, 440, 392].forEach((f, i) => tone(f, f, 0.26, 0.12, 'triangle', i * 0.17)), beat: () => { tone(70, 45, 0.13, 0.5); tone(60, 40, 0.13, 0.35, 'sine', 0.17); }, tap: () => tone(600, 700, 0.05, 0.08, 'triangle') };

// ================= 知らせ → 絵・音・文字 =================
const km = v => Math.round(v), s2 = v => v.toFixed(2);
function events() {
  for (const e of ev.splice(0)) { const p = e.p, me = p && p.team === 0;
    if (e.k === 'throw') SE.throw(e.atk);
    else if (e.k === 'catch') { SE.catch(e.perf); waves.push({ x: p.x, y: 0.95, z: p.z, t: 0, c: e.perf ? '#ffe45c' : '#fff', star: e.perf }); burst(p.x, 1, p.z, e.perf ? 26 : 12, e.perf ? ['#ffe45c', '#fff', '#ff9d3c'] : ['#fff', '#ffe9b0'], e.perf ? 4 : 2.6); cs.sh = e.perf ? 1.1 : 0.6; if (e.perf && !RM) flash = 0.5;
      pop(e.perf ? 'ぴったり！' : me || OPT.two ? 'とった！' : 'とられた！', p.x, 1.9, p.z, e.perf ? '#ffe45c' : me ? '#fff' : '#bfe2ff', e.perf ? 36 : 27, 1.15, '時速' + km(e.kmh) + 'km・とどくまで' + s2(e.t) + '秒'); if (e.perf && me && navigator.vibrate) try { navigator.vibrate(25); } catch (x) {} }
    else if (e.k === 'hit') { SE.hit(); const q = B; waves.push({ x: q.x, y: q.y, z: q.z, t: 0, c: '#ff9d3c' }); burst(q.x, q.y, q.z, 18, ['#ffb03c', '#fff', '#ff6a4a'], 3.4); cs.sh = 0.9; pop('やられた〜！', p.x, 2.0, p.z, me ? '#ffb5a6' : '#cfe8ff', 25, 1.3, s2(e.d) + 'm を ' + s2(e.t) + '秒で'); }
    else if (e.k === 'out') { if (!me && G.phase !== 'demo') pop('アウト！', p.x, 1.4, p.z, '#ffe45c', 30, 0.9); }
    else if (e.k === 'near') { SE.near(); pop('ギリギリ よけた！', p.x, 1.95, p.z, me ? '#a8ffcf' : '#fff', me ? 27 : 19, 1, me ? 'あと ' + e.cm + 'cm' : ''); }
    else if (e.k === 'bounce') { SE.bounce(e.v); if (e.v > 1.5) burst(B.x, 0.05, B.z, 4, ['#f4dcb0'], 1.2); }
    else if (e.k === 'wall') SE.bounce(3);
    else if (e.k === 'save') { SE.near(); pop('セーフ！', e.v.x, 2, e.v.z, '#a8ffcf', 30, 1.2, 'おちる前に みかたが とった'); }
    else if (e.k === 'face') pop('顔は セーフ', p.x, 2, p.z, '#fff', 24, 1.2, 'ボールは 当てられたチームへ');
    else if (e.k === 'five') pop('5びょう！', p.x, 2, p.z, '#ff9d8a', 25);
    else if (e.k === 'back') { pop('もどってきた！', p.x, 2, p.z, '#a8ffcf', 24, 1.2); }
    else if (e.k === 'last') { if (G.phase === 'play') banner(e.t === 0 ? 'さいごの 1人！' : 'あと 1人！', e.t === 0 ? 'ねばれば まだ かてる' : 'きめれば かち'); }
    else if (e.k === 'sudden') banner('えんちょう！', 'つぎに 当てた ほうの かち');
    else if (e.k === 'ten') banner('のこり 10秒', '');
    else if (e.k === 'go') { SE.go(); banner('はじめ！', ''); }
    else if (e.k === 'end') { if (G.demo || demoRun) { demoEnd = 2.6; } else { ended(e.w); } }
    else if (e.k === 'leap') noise(700, 1, 0.1, 0.08);
  }
}
let bT = 0; function banner(a, b) { const el = $('dbBan'); el.innerHTML = '<b></b><i></i>'; el.firstChild.textContent = a; el.lastChild.textContent = b; el.classList.remove('on'); void el.offsetWidth; el.classList.add('on'); clearTimeout(bT); bT = setTimeout(() => el.classList.remove('on'), 1500); }

// ================= 画面のまわり =================
let mode = 'game', demoRun = true, demoEnd = 0, paused = false, vis = true;
const icon = c => `<svg viewBox="0 0 16 22" aria-hidden="true"><circle cx="8" cy="5" r="4" fill="${c}"/><path d="M2.5 21v-6.2c0-3 2.2-4.8 5.5-4.8s5.5 1.8 5.5 4.8V21h-3.6v-4h-3.8v4z" fill="${c}"/></svg>`;
let hudKey = '';
function hud() {
  const a = inf(0).length, b = inf(1).length, t = Math.ceil(G.left), k = [a, b, t, G.sudden, G.pts, G.phase, OPT.n].join(); if (k !== hudKey) { hudKey = k;
    const row = (n, c) => { let s = ''; for (let i = 0; i < Math.max(OPT.n, n); i++) s += icon(i < n ? c : 'rgba(255,255,255,.28)'); return s; };
    $('dbA').innerHTML = row(a, '#ff7a60'); $('dbB').innerHTML = row(b, '#6db9ff'); $('dbTm').textContent = G.sudden ? 'えんちょう' : Math.floor(t / 60) + ':' + String(t % 60).padStart(2, '0'); $('dbPt').textContent = OPT.two ? '2人対戦' : G.pts + '点'; }
  for (let i = 0; i < (OPT.two ? 2 : 1); i++) { const p = ctl[i], has = B.holder && B.holder === p, m = $(i ? 'dbM2' : 'dbM1'), s = $(i ? 'dbS2' : 'dbS1'), mt = has ? 'なげる' : 'とる', st = has ? (canPass() ? 'パス' : 'パスは4回まで') : 'よける'; if (m.textContent !== mt) { m.textContent = mt; m.dataset.k = has ? 'throw' : 'catch'; } if (s.textContent !== st) { s.textContent = st; s.classList.toggle('sm', st.length > 4); }
    const hot = !has && B.live && B.target === p; m.classList.toggle('hot', hot); m.classList.toggle('dim', !has && B.team === i && B.st === 'held'); }
  const hint = $('dbTip'); let h = ''; if (!demoRun && G.phase === 'play' && !OPT.two && tipN < 5) { if (B.holder === ctl[0]) h = 'はじくと\nなげるよ'; else if (B.team === 1 && (B.live || (B.holder && B.holder.act === 'wind'))) h = '当たる 直前に\n「とる」！'; else if (B.team === 1) h = 'なぞると\nうごくよ'; } if (hint.textContent !== h) hint.textContent = h; hint.hidden = !h;
}
let tipN = store.get('tips', 0);
function start() { if (snd) audio(); pops.length = 0; ev.length = 0; waves.length = 0; demoRun = false; bot = null; setup(false); G.demo = false; sync(); $('dbStart').hidden = true; $('dbEnd').hidden = true; $('dbHud').hidden = false; $('dbBtn').hidden = false; $('dbBtn2').hidden = !OPT.two; wrap.classList.add('playing'); wrap.classList.toggle('two', OPT.two); setTimeout(() => { if (G.phase === 'ready') banner(OPT.two ? 'あか組 たい あお組' : 'あいては あお組', OPT.two ? '下が あか・上が あお' : RIVAL.indexOf(G.riv) >= 0 ? G.riv.n : ''); }, 60); cs.zoom = 1.15; tipN++; store.set('tips', tipN); hudKey = ''; paused = false; $('dbPause').textContent = '⏸'; wrap.scrollIntoView({ block: 'nearest', behavior: RM ? 'auto' : 'smooth' }); }
function demo() { demoRun = true; bot = null; setup(true); G.demo = true; sync(); $('dbStart').hidden = false; $('dbEnd').hidden = true; $('dbHud').hidden = true; $('dbBtn').hidden = $('dbBtn2').hidden = true; $('dbTip').hidden = true; wrap.classList.remove('playing', 'two'); chips(); }
let endInfo = null;
const bkey = () => 'best:' + OPT.lv + ':' + OPT.n;
function ended(w) {
  $('dbBtn').hidden = $('dbBtn2').hidden = $('dbTip').hidden = true; const st = G.s[0], alive = inf(0).length, win = w === 0; SE.go(); if (win || OPT.two) SE.cheer(); else SE.lose(); banner(OPT.two ? (win ? 'あか組の かち！' : 'あお組の かち！') : win ? 'かち！' : 'まけちゃった', OPT.two ? 'ナイスゲーム' : win ? 'ナイスプレー' : 'おしい！ もう1回');
  if (win) { G.pts += 300 * (OPT.lv + 1) + alive * 50; const q = P.find(p => p.team === 0) || { x: 0, z: 2 }; burst(q.x, 1.8, q.z, 50, ['#ffe45c', '#ff7a60', '#6db9ff', '#a8ffcf', '#fff'], 6); }
  const old = store.get(bkey(), 0), rec = !OPT.two && G.pts > old; if (rec) store.set(bkey(), G.pts); const wk = 'win:' + OPT.lv; if (!OPT.two) { if (win) store.set(wk, store.get(wk, 0) + 1); store.set('streak', win ? store.get('streak', 0) + 1 : 0); }
  endInfo = { win, rec, old, pts: G.pts }; const avg = st.arr.concat(G.s[1].arr); const m = avg.length ? avg.reduce((a, b) => a + b, 0) / avg.length : 0;
  setTimeout(() => { if (demoRun || G.phase !== 'end') return; $('dbEnd').hidden = false; $('dbBtn').hidden = $('dbBtn2').hidden = true; wrap.classList.remove('playing');
    $('dbEt').textContent = OPT.two ? (win ? 'あか組の かち！' : 'あお組の かち！') : win ? 'かち！' : 'つぎは かてる！'; $('dbEt').className = win ? 'w' : 'l'; const sk = store.get('streak', 0);
    $('dbEp').innerHTML = OPT.two ? '' : `<b>${G.pts}</b>点 ${rec ? '<em>自己ベスト！</em>' : `<small>ベスト ${Math.max(old, G.pts)}点</small>`}${sk > 1 ? `<small>${sk}連勝中</small>` : ''}`;
    const cell = (a, b) => `<div><span>${a}</span><b>${b}</b></div>`; const s1 = G.s[1]; $('dbEs').innerHTML = OPT.two ? cell('あか 当てた', st.hit + '回') + cell('あか とった', st.cat + '回') + cell('あお 当てた', s1.hit + '回') + cell('あお とった', s1.cat + '回') : cell('当てた', st.hit + '<i>回</i>') + cell('とった', st.cat + '<i>回</i>') + cell('ぴったり', st.perf + '<i>回</i>') + cell('とった最高', st.top ? km(st.top) + '<i>km/時</i>' : '—');
    $('dbEm').textContent = m ? `この試合で当たったボールは、投げてから 平均${s2(m)}秒で とどいていたよ。` : ''; $('dbUp').hidden = OPT.two || !win || OPT.lv === 2; $('dbUp').textContent = '「' + NAMES[Math.min(2, OPT.lv + 1)] + '」に ちょうせん'; }, 2300);
}
function chips() {
  document.querySelectorAll('[data-o]').forEach(b => { const [k, v] = b.dataset.o.split('='), on = String(OPT[k]) === v; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
  const b = store.get(bkey(), 0); $('dbBest').textContent = OPT.two ? '1つの画面を、上と下から さわってあそぶよ' : b ? `ベスト ${b}点（${NAMES[OPT.lv]}・${OPT.n}対${OPT.n}）` : '光っている子を うごかすよ';
}
document.querySelectorAll('[data-o]').forEach(b => b.addEventListener('click', () => { const [k, v] = b.dataset.o.split('='), old = OPT.n + '' + OPT.off; OPT[k] = v === 'true' ? true : v === 'false' ? false : +v; store.set('opt', OPT); if (demoRun && old !== OPT.n + '' + OPT.off) demo(); chips(); SE.tap(); if (!demoRun) $('dbRn').textContent = 'つぎの試合から かわります'; }));
$('dbGo').addEventListener('click', start); $('dbAg').addEventListener('click', start); $('dbUp').addEventListener('click', () => { OPT.lv = Math.min(2, OPT.lv + 1); store.set('opt', OPT); start(); }); $('dbHm').addEventListener('click', demo);
$('dbSnd').addEventListener('click', () => { snd = !snd; if (snd) { audio(); SE.tap(); } $('dbSnd').textContent = snd ? '🔊' : '🔇'; $('dbSnd').setAttribute('aria-pressed', snd); $('dbSnd').setAttribute('aria-label', snd ? '音をけす' : '音をだす'); });
$('dbPause').addEventListener('click', () => { paused = !paused; $('dbPause').textContent = paused ? '▶' : '⏸'; if (paused) banner('ちょっと きゅうけい', '▶ で つづき'); });

// ================= 指・マウス・キーボード =================
const trace = [null, null], ptr = new Map(), R0 = 46;
function local(e) { const r = cv.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top, t: e.timeStamp || performance.now() }; }
cv.addEventListener('pointerdown', e => {
  if (mode === 'lab') { labTap(); return; } if (demoRun || G.phase !== 'play' || paused) return; e.preventDefault(); const q = local(e), t = OPT.two && q.y < Hh / 2 ? 1 : 0; if (trace[t]) return; try { cv.setPointerCapture(e.pointerId); } catch (x) {}
  ptr.set(e.pointerId, { t, ax: q.x, ay: q.y, s: q, had: B.holder === ctl[t] }); trace[t] = [q];
});
cv.addEventListener('pointermove', e => {
  const o = ptr.get(e.pointerId); if (!o) return; const q = local(e), f = trace[o.t]; f.push(q); while (f.length > 2 && q.t - f[0].t > 260) f.shift();
  let dx = q.x - o.ax, dy = q.y - o.ay, d = hyp(dx, dy); if (d > R0) { o.ax = q.x - dx / d * R0; o.ay = q.y - dy / d * R0; } const st = stick[o.t], m = Math.min(1, d / R0); if (d > 7) { st.on = true; st.x = dx / d * m; st.z = dy / d * m; } else { st.x = st.z = 0; }
});
function up(e) {
  const o = ptr.get(e.pointerId); if (!o) return; ptr.delete(e.pointerId); const q = local(e), f = trace[o.t] || [q]; trace[o.t] = null; const st = stick[o.t]; st.on = false; st.x = st.z = 0; if (e.type === 'pointercancel' || G.phase !== 'play') return;
  const all = hyp(q.x - o.s.x, q.y - o.s.y), dur = q.t - o.s.t; f.push(q); const a = f.find(k => q.t - k.t < 170) || f[0], dx = q.x - a.x, dy = q.y - a.y, d = hyp(dx, dy), v = d / Math.max(12, q.t - a.t), p = ctl[o.t], has = B.holder === p;
  if (all < 13 && dur < 320) { tapAt(o.t, q); return; }
  if (d > 24 && v > (has ? 0.28 : 0.42)) { if (has) { let dev = 0; for (const k of f) { if (k.t < a.t) continue; const c = (dx * (k.y - a.y) - dy * (k.x - a.x)) / d; if (Math.abs(c) > Math.abs(dev)) dev = c; } const curve = Math.abs(dev) / d < 0.05 ? 0 : clamp(dev / d * 5, -1, 1); uThrow(o.t, { dx: dx / d, dz: dy / d, speed: K.UMIN + Math.max(0, v - 0.42) * 3.6, curve }); } else leap(p, dx, dy); }
}
cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
function tapAt(t, q) { const p = ctl[t]; if (B.holder !== p) { doCatch(p); return; } let b = null, m = 46; for (const e of P) if (e !== p && e.role !== 'walk') { const c = proj(e.x, 0.8, e.z), d = hyp(c.x - q.x, c.y - q.y); if (d < m) { m = d; b = e; } } if (b && b.team === t) { if (b.role !== p.role) doPass(p, b); } else uThrow(t, { target: b && b.role === 'in' ? b : null }); }
for (const [id, t, f] of [['dbM1', 0, act], ['dbM2', 1, act], ['dbS1', 0, sub], ['dbS2', 1, sub]]) { const b = $(id); b.addEventListener('pointerdown', e => { e.preventDefault(); if (paused) return; f(t); b.classList.add('dn'); setTimeout(() => b.classList.remove('dn'), 110); }); b.addEventListener('click', e => { if (e.detail === 0 && !paused) f(t); }); }
const keys = {}; const KM = { ArrowLeft: [0, -1, 0], ArrowRight: [0, 1, 0], ArrowUp: [0, 0, -1], ArrowDown: [0, 0, 1], KeyA: [1, -1, 0], KeyD: [1, 1, 0], KeyW: [1, 0, -1], KeyS: [1, 0, 1] };
function keyStick() { for (let t = 0; t < 2; t++) { if ([...ptr.values()].some(o => o.t === t)) continue; let x = 0, z = 0; for (const k in KM) if (keys[k] && (OPT.two ? KM[k][0] === t : t === 0)) { x += KM[k][1]; z += KM[k][2]; } const m = hyp(x, z); stick[t].on = m > 0; stick[t].x = m ? x / m : 0; stick[t].z = m ? z / m : 0; } }
document.addEventListener('keydown', e => { if (mode !== 'game' || demoRun || !vis || e.ctrlKey || e.metaKey || e.altKey) return; const tg = e.target.tagName; if (tg === 'INPUT' || tg === 'TEXTAREA' || tg === 'SUMMARY') return; const c = e.code; if (KM[c]) { e.preventDefault(); keys[c] = true; keyStick(); return; } if (e.repeat || paused) return;
  if (OPT.two) { const M = { KeyM: [act, 0], Enter: [act, 0], KeyN: [sub, 0], KeyF: [act, 1], KeyG: [sub, 1] }[c]; if (M) { e.preventDefault(); M[0](M[1]); } } else if (c === 'Space' || c === 'Enter') { if (tg === 'BUTTON' && G.phase !== 'play') return; e.preventDefault(); act(0); } else if (c === 'KeyX' || c === 'ShiftRight') { e.preventDefault(); sub(0); } });
document.addEventListener('keyup', e => { if (KM[e.code]) { keys[e.code] = false; keyStick(); } });

// ================= 実験：何m はなれていれば よけられる？ =================
const LB = { d: 6, v: 11, who: 'adult', me: store.get('react', 0), act: 'dodge', slow: true, t: -1, ok: false, pts: [], T: 0, rt: null };
let labA = null, labR = null; const zone = []; for (const c of [0xff5a45, 0xffc93c, 0x4fc98a]) { const m = flat(new THREE.PlaneGeometry(1, 1), c, 0.86); m.position.y = 0.016; zone.push(m); }
const reactS = () => LB.who === 'me' && LB.me ? LB.me : SRC.ADULT / 1000;
function labCalc() { const r = reactS(), t = tArr(LB.d, LB.v), a = tCatch(r), b = tDodge(r); return { r, t, tc: a, td: b, dc: dFor(a, LB.v), dd: dFor(b, LB.v) }; }
const LX = 6.5; // なげる人の場所（左）
const lx0 = () => -LB.d / 2, lx1 = () => LB.d / 2;
function labThrow() { const c = labCalc(); LB.t = -0.62; LB.res = ''; LB.arr = c.t; const s = { x: lx0() + 0.32, y: 1.18, z: 0 }, q = { x: lx1(), y: 0.86, z: 0 }; const r = aimAt(s, q, LB.v, { x: 0, y: 0, z: 0 }); LB.vv = r.v; LB.T = r.T; LB.ok = LB.act === 'dodge' ? c.t >= c.td : c.t >= c.tc; }
function labEnter(on) { mode = on ? 'lab' : 'game'; wrap.classList.toggle('lab', on); $('mGame').classList.toggle('on', !on); $('mLab').classList.toggle('on', on); $('mGame').setAttribute('aria-pressed', !on); $('mLab').setAttribute('aria-pressed', on); $('dbLabBox').hidden = !on; $('dbGameBox').hidden = on; $('dbLT').hidden = !on;
  if (on) { ['dbStart', 'dbEnd', 'dbHud', 'dbBtn', 'dbBtn2', 'dbTip'].forEach(i => $(i).hidden = true); wrap.classList.remove('playing'); $('dbBan').classList.remove('on'); demoRun = true; if (!labA) { labA = new Actor(1, 1); labR = new Actor(0, 0); } labUi(); labThrow(); } else demo(); for (const a of actors) a.g.visible = !on; if (labA) labA.g.visible = labR.g.visible = on; zone.forEach(z => z.visible = on); size(); }
function labUi() {
  const c = labCalc(); $('vD').textContent = LB.d.toFixed(1) + ' m'; $('vV').textContent = LB.v.toFixed(1) + ' m/秒（時速' + km(LB.v * 3.6) + 'km）'; $('sD').value = LB.d; $('sV').value = LB.v;
  document.querySelectorAll('[data-l]').forEach(b => { const [k, v] = b.dataset.l.split('='), on = String(LB[k]) === v; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
  $('lWho').textContent = LB.me ? 'あなた ' + LB.me.toFixed(3) + '秒' : 'あなた（まだ）'; const mx = Math.max(1, c.t, c.td, SRC.KID / 1000) * 1.08;
  const bar = (n, t, cl, note) => `<div class="b"><span>${n}</span><i><u class="${cl}" style="width:${t / mx * 100}%"></u><s style="left:${c.t / mx * 100}%"></s></i><b>${s2(t)}秒</b>${note ? `<em>${note}</em>` : ''}</div>`;
  $('dbBars').innerHTML = bar('ボールが とどくまで', c.t, 'k') + bar('とるのに いる時間', c.tc, c.t >= c.tc ? 'g' : 'r', `反応${c.r.toFixed(2)}＋手を出す${K.HAND.toFixed(2)}`) + bar('よけるのに いる時間', c.td, c.t >= c.td ? 'g' : 'r', `反応${c.r.toFixed(2)}＋体をずらす${(c.td - c.r).toFixed(2)}`) + bar('資料：10〜12さい119人', SRC.KID / 1000, 'n', '光を見て、40cm先を手でさわるまで（平均）');
  $('lAns').innerHTML = `時速${km(LB.v * 3.6)}kmのボールなら、<b>${c.dd.toFixed(1)}m</b> はなれていれば よけられる計算。<br>「とる」だけなら <b>${c.dc.toFixed(1)}m</b>。いまの ${LB.d.toFixed(1)}m は、${c.t >= c.td ? '<b class="g">よけられる きょり</b>' : c.t >= c.tc ? '<b class="y">とるなら 間に合う きょり</b>' : '<b class="r">どちらも 間に合わない きょり</b>'}です。`;
}
$('sD').addEventListener('input', () => { LB.d = +$('sD').value; labUi(); labThrow(); }); $('sV').addEventListener('input', () => { LB.v = +$('sV').value; labUi(); labThrow(); });
document.querySelectorAll('[data-l]').forEach(b => b.addEventListener('click', () => { const [k, v] = b.dataset.l.split('='); if (k === 'who' && v === 'me' && !LB.me) { rtStart(); return; } LB[k] = v === 'true' ? true : v === 'false' ? false : v; labUi(); labThrow(); }));
$('mGame').addEventListener('click', () => { if (mode !== 'game') labEnter(false); }); $('mLab').addEventListener('click', () => { if (mode !== 'lab') labEnter(true); }); $('dbToLab').addEventListener('click', () => labEnter(true)); $('lThrow').addEventListener('click', () => { LB.rt = null; labThrow(); });
$('lRt').addEventListener('click', rtStart);
function rtStart() { LB.rt = { a: [], st: 'wait', at: performance.now() + 1500 + Math.random() * 1700, m: '' }; LB.t = -1; wrap.scrollIntoView({ block: 'center', behavior: RM ? 'auto' : 'smooth' }); }
function labTap() { const r = LB.rt; if (!r) { labThrow(); return; } const n = performance.now(); if (r.st === 'wait') { r.m = 'まだだよ！ 光ってから おしてね'; r.at = n + 1200 + Math.random() * 1700; return; } if (r.st === 'go') { r.a.push(n - r.s); SE.tap(); r.m = Math.round(n - r.s) + ' ミリ秒'; if (r.a.length >= 5) { const s = [...r.a].sort((a, b) => a - b); LB.me = Math.round(s[2]) / 1000; store.set('react', LB.me); LB.who = 'me'; r.st = 'done'; r.end = n + 2600; labUi(); } else { r.st = 'wait'; r.at = n + 1200 + Math.random() * 1700; } } }
function labCam(dt) { const wide = asp > 1.4, need = Math.max(5.4, LB.d + 2.4), fov = 32, D = need / (2 * Math.tan(fov * Math.PI / 360) * asp); cs.ld = cs.ld ? lerp(cs.ld, D, 1 - Math.exp(-dt * 6)) : D; const d = cs.ld, p = 0.27; cam.fov = fov; cam.aspect = asp; cam.position.set(0, 0.75 + Math.sin(p) * d, Math.cos(p) * d); cam.lookAt(0, 0.95, 0); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); }
function labStep(dt) {
  const c = labCalc(), sl = LB.slow ? 0.3 : 1; if (LB.rt) { const n = performance.now(); if (LB.rt.st === 'wait' && n > LB.rt.at) { LB.rt.st = 'go'; LB.rt.s = n; LB.rt.m = ''; } if (LB.rt.st === 'done' && n > LB.rt.end) { LB.rt = null; labThrow(); } } else { LB.t += dt * (LB.t < 0 ? 1 : LB.t > LB.arr + 0.1 ? 0.8 : sl); if (LB.t > LB.arr + 1.6) labThrow(); }
  const t = LB.t, A = labA, R = labR; A.t += dt; R.t += dt; let a = POSE.hold(A.t), b = POSE.ready(R.t), fz = 0, fa = 0, fb = 0;
  if (!LB.rt) { if (t < 0) { const u = (t + 0.62) / 0.62; a = u < 0.72 ? mix(POSE.hold(A.t), POSE.back(), sm(u / 0.4)) : mix(POSE.back(), POSE.snap(), sm((u - 0.72) / 0.28)); fa = 1; } else a = t < 0.6 ? POSE.follow() : POSE.stand(A.t);
    const m = t - c.r; if (m > 0 && t < LB.arr + 1.2) { if (LB.act === 'dodge') { const T1 = Math.max(c.td - c.r, 0.1); fz = Math.min(0.75, 0.5 * K.DACC * m * m); b = squat({ hip: [0, 0, 0.42], sp: [0.1, 0, 0.3], hd: [0, 0, -0.35], uaL: [-0.3, 0, 1.2], uaR: [-0.3, 0, -1.2] }, 0.1, 0.15); b.thR[2] = -0.7; if (fz > 0.7) b = POSE.stand(R.t); fb = 1; } else { b = m > K.HAND * 0.5 ? POSE.catch() : mix(POSE.ready(R.t), POSE.catch(), m / K.HAND * 2); fb = 1; } }
    if (t > LB.arr) { if (!LB.res) { LB.res = LB.ok ? (LB.act === 'dodge' ? 'よけられた！' : 'とれた！') : 'まにあわない…'; if (LB.ok) SE.near(); else SE.hit(); if (!LB.ok || LB.act === 'catch') cs.sh = 0.5; } if (!LB.ok) { b = POSE.oops(R.t); b.up = 0.3 * Math.max(0, Math.sin((t - LB.arr) * 6)); fb = 3; } else { if (LB.act === 'catch') b = POSE.hug(); fb = 2; } } }
  A.g.position.set(lx0(), 0, 0); A.g.rotation.y = Math.PI / 2 - 0.12; R.g.position.set(lx1(), 0, fz); R.g.rotation.y = -Math.PI / 2 + 0.25; A.f.geometry = FG[fa]; R.f.geometry = FG[fb]; const k = t > 0 && t < LB.arr ? 16 * Math.max(sl, 0.6) : 22; applyPose(A, a, k, dt); applyPose(R, b, k, dt); A.g.updateMatrixWorld(true); R.g.updateMatrixWorld(true);
  // ボール
  if (LB.rt || t < 0) { A.hand('haL', _v); A.hand('haR', _v2); const u = LB.rt ? 0 : clamp((t + 0.62) / 0.15, 0, 1); A.bones[BI.haR].localToWorld(_v3.set(0.02, -0.13, 0.03)); ball.position.copy(_v.lerp(_v2, 0.5).lerp(_v3, u)); }
  else if (t <= LB.arr) { const p = fly({ x: lx0() + 0.32, y: 1.18, z: 0 }, LB.vv, { x: 0, y: 0, z: 0 }, t / LB.arr * LB.T); ball.position.set(p.x, p.y, 0); }
  else { const u = t - LB.arr; if (LB.ok && LB.act === 'catch') { R.hand('haL', _v); R.hand('haR', _v2); ball.position.copy(_v.lerp(_v2, 0.5)); } else if (LB.ok) ball.position.set(lx1() + LB.v * 0.6 * u, Math.max(K.R, 0.86 - 3 * u * u), 0); else ball.position.set(lx1() - 0.3 - u * 1.5, Math.max(K.R, 0.9 + 2.4 * u - 4.9 * u * u), 0.1); }
  ball.ball.rotation.z -= dt * 6; ringB.visible = true; ringB.position.set(ball.position.x, 0.02, ball.position.z); ringB.material.opacity = 0.35; ringB.scale.setScalar(0.9); trail.visible = false; ringT.visible = ringP.visible = false; ringMe.forEach(r => r.visible = false);
  const x0 = lx0(), end = Math.max(LB.d + 1, 3), e = [0, Math.min(c.dc, end), Math.min(c.dd, end), end]; zone.forEach((z, i) => { const w = Math.max(0.001, e[i + 1] - e[i]); z.scale.set(w, 1.1, 1); z.position.x = x0 + (e[i] + e[i + 1]) / 2; z.position.z = 0; });
}
function labOverlay(g, S) {
  const c = labCalc(), x0 = lx0(); g.font = `800 ${12 * S}px ${FONT}`; for (let m = 0; m <= LB.d + 0.9; m += LB.d > 8 ? 2 : 1) { const a = proj(x0 + m, 0.02, 0.48), b = proj(x0 + m, 0.02, 0.66); g.strokeStyle = '#3a1c10'; g.lineWidth = 2; g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); g.stroke(); txt(g, m + 'm', b.x, b.y + 10, '#fff', 4); }
  const mark = (d, s, col2, up2) => { if (d > LB.d + 0.95) return; const a = proj(x0 + d, 0.02, -0.48), b = proj(x0 + d, 1.72 + up2, -0.48); g.strokeStyle = col2; g.lineWidth = 3; g.setLineDash([5, 4]); g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); g.stroke(); g.setLineDash([]); g.font = `900 ${13 * S}px ${FONT}`; const w = g.measureText(s).width / 2 + 5; txt(g, s, clamp(b.x, w, W - w), b.y - 9, col2, 5); };
  mark(c.dc, 'とれる ' + c.dc.toFixed(1) + 'm〜', '#ffd65c', 0); mark(c.dd, 'よけられる ' + c.dd.toFixed(1) + 'm〜', '#8df0b8', 0.42);
  if (LB.rt) { const r = LB.rt, on = r.st === 'go'; if (on) { g.fillStyle = 'rgba(60,220,120,.55)'; g.fillRect(0, 0, W, Hh); } g.font = `900 ${on ? 44 * S : 21 * S}px ${FONT}`; txt(g, on ? 'いま！' : r.st === 'done' ? 'あなたの反応 ' + LB.me.toFixed(3) + '秒' : '光ったら がめんを おす', W / 2, Hh * 0.24, '#fff', 7); g.font = `800 ${15 * S}px ${FONT}`; txt(g, (r.m ? r.m + '　' : '') + Math.min(5, r.a.length + (r.st === 'done' ? 0 : 1)) + '/5回', W / 2, Hh * 0.24 + 32 * S, '#ffe45c', 5); return; }
  const t = clamp(LB.t, 0, LB.arr); g.font = `900 ${27 * S}px ${FONT}`; txt(g, t.toFixed(2) + '秒', W / 2, 30 * S, '#fff', 6); if (LB.res) { const u = LB.t - LB.arr, k = u < 0.12 ? 0.6 + u * 4 : 1; g.font = `900 ${31 * S * k}px ${FONT}`; txt(g, LB.res, W / 2, Hh * 0.19, LB.ok ? '#a8ffcf' : '#ffb5a6', 7); } else if (LB.t > c.r && LB.t > 0) { g.font = `900 ${15 * S}px ${FONT}`; const p = proj(lx1(), 1.65, 0); txt(g, 'きづいた！', clamp(p.x, 50, W - 50), p.y - 4, '#fff', 5); }
}

// ================= くりかえし =================
let dpr = 1, cost = 0;
function size() { const r = wrap.getBoundingClientRect(); W = Math.max(200, r.width); Hh = Math.max(200, r.height); asp = W / Hh; R3.setPixelRatio(dpr); R3.setSize(W, Hh, false); ov.width = Math.round(W * dpr); ov.height = Math.round(Hh * dpr); octx.setTransform(dpr, 0, 0, dpr, 0, 0); }
let lastT = 0, raf = 0, accu = 0, slowK = 1, fpsN = -90, fpsT = 0, beatT = 0;
function frame(dt) {
  if (mode === 'game') {
    if (!paused) { let sd = dt; if (G.stop > 0) { G.stop -= dt; sd = 0; } slowK += (G.slow - slowK) * (1 - Math.exp(-dt * 30)); accu += sd * (G.phase === 'play' ? slowK : 1); let n = 0; while (accu >= 1 / 120 && n++ < 12) { tick(1 / 120); accu -= 1 / 120; if (G.stop > 0) { accu = 0; break; } } if (n > 11) accu = 0; events(); }
    if (demoRun && G.phase === 'end') { demoEnd -= dt; if (demoEnd <= 0) { const h = $('dbStart').hidden; demo(); $('dbStart').hidden = h; } }
    if (G.phase === 'play' && G.last[0] && !paused) { beatT -= dt; if (beatT <= 0) { beatT = 0.95; SE.beat(); } }
    trail.visible = true; const pd = paused ? 0 : G.stop > 0 ? dt * 0.12 : dt * (G.phase === 'play' ? Math.max(0.3, slowK) : 1); if (pd) { drawActors(pd); placeBall(pd); }
    for (let t = 0; t < 2; t++) { const p = ctl[t], r = ringMe[t]; r.visible = !!p && G.phase !== 'demo' && G.phase !== 'end' && (t === 0 || OPT.two); if (r.visible) { r.position.x = p.x; r.position.z = p.z; r.scale.setScalar(1 + 0.08 * Math.sin(now * 7)); } }
    const atk = B.st === 'held' && B.holder.act === 'wind' && B.holder.w.kind === 'atk' ? B.holder.w.target : B.live ? B.target : G.phase === 'play' && B.st === 'held' && human(B.team) ? bestFoe(B.holder) : null; ringT.visible = !!atk && atk.role === 'in' && G.phase !== 'end'; if (ringT.visible) { ringT.position.x = atk.x; ringT.position.z = atk.z; ringT.scale.setScalar(1.05 + 0.13 * Math.sin(now * 12)); ringT.material.opacity = B.live || B.holder && B.holder.act === 'wind' ? 0.95 : 0.4; }
    ringP.visible = B.st === 'air' && B.kind === 'pass' && !B.live && !!B.land; if (ringP.visible) { ringP.position.x = B.land.x; ringP.position.z = B.land.z; }
    hud();
  } else labStep(dt);
  camera(dt); R3.render(scene, cam); overlay(dt);
}
function loop(ts) { raf = 0; if (!vis || document.hidden) { lastT = 0; return; } raf = requestAnimationFrame(loop); const dt = lastT ? Math.min(0.05, (ts - lastT) / 1000) : 0.016; const raw = lastT ? ts - lastT : 16; lastT = ts; const c0 = performance.now(); frame(dt); cost += (performance.now() - c0 - cost) * 0.05;
  fpsN++; if (fpsN > 0) fpsT += raw; if (fpsN >= 50) { const f = 1000 * fpsN / fpsT; const lo = Math.min(1.25, window.devicePixelRatio || 1); if (f < 42 && dpr > lo) { dpr = Math.max(lo, dpr - 0.25); size(); } else if (f < 34 && sun.shadow.mapSize.x > 800) { sun.shadow.mapSize.set(768, 768); if (sun.shadow.map) { sun.shadow.map.dispose(); sun.shadow.map = null; } } fpsN = fpsT = 0; } }
const wake = () => { if (!raf && vis && !document.hidden) { lastT = 0; raf = requestAnimationFrame(loop); } };
document.addEventListener('visibilitychange', () => { if (document.hidden && !demoRun && G.phase === 'play' && !paused) $('dbPause').click(); wake(); });
if (window.IntersectionObserver) new IntersectionObserver(e => { vis = e[0].isIntersecting; wake(); }, { threshold: 0.05 }).observe(wrap);
let rz = 0; if (window.ResizeObserver) new ResizeObserver(() => { clearTimeout(rz); rz = setTimeout(size, 60); }).observe(wrap);

const shareText = () => LB.me && mode === 'lab' ? `わたしの反応は${LB.me.toFixed(3)}秒。時速${km(LB.v * 3.6)}kmのボールは、${labCalc().dd.toFixed(1)}mはなれていれば よけられる計算！｜ドッジボール シミュレーター` : endInfo && !OPT.two ? `ドッジボールで${endInfo.win ? '勝ち' : 'おしくも負け'}！ ${endInfo.pts}点（${NAMES[OPT.lv]}・${OPT.n}対${OPT.n}）｜ドッジボール シミュレーター` : 'とる・よける・はさみうち！ ドッジボール シミュレーター';
function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
$('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
$('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

dpr = Math.min(2, window.devicePixelRatio || 1); size(); demo(); $('dbLoad').hidden = true; for (let i = 0; i < 60; i++) tick(1 / 120); ev.length = 0; raf = requestAnimationFrame(loop);

// ================= テスト用 =================
window.__t = {
  K, SRC, OPT, tArr, dFor, tCatch, tDodge, aimAt, fly, KD, ctl, stick, lab: LB, labCalc,
  get G() { return G; }, get B() { return B; }, get P() { return P; }, cam, scene, POSE, R3,
  get s() { return { phase: G.phase, left: +G.left.toFixed(1), a: inf(0).length, b: inf(1).length, pts: G.pts, ball: B.st, team: B.team, live: B.live, holder: B.holder ? B.holder.team + B.holder.role : null, me: ctl[0] ? [+ctl[0].x.toFixed(2), +ctl[0].z.toFixed(2), ctl[0].act, ctl[0].role] : null, slow: G.slow, dpr, ms: +cost.toFixed(1), st: G.s[0], calls: R3.info.render.calls, tri: R3.info.render.triangles }; },
  start, demo, act, sub, lab2: labEnter, opt(o) { Object.assign(OPT, o); chips(); },
  proj: (x, y, z) => proj(x, y, z), foe() { const b = ctl[0] && bestFoe(ctl[0]); return b ? proj(b.x, 0.8, b.z) : null; }, mePx() { const c = ctl[0]; return proj(c.x, 0.8, c.z); },
  autoplay(b, seed) { bot = b ? mkBot(Object.assign({}, BOTS[b])) : null; if (seed) rnd = seeded(seed); },
  // 相手の内野が、ふだんの強さ・ぶれで、あなたへ1球投げる（「とる」の確かめ用）
  feed() { start(); G.phase = 'play'; const L = LV[OPT.lv], p = P.filter(q => q.team === 1 && q.role === 'in')[Math.floor(rnd() * 3)]; give(p); return wind(p, { kind: 'atk', target: ctl[0], speed: lerp(L.sp[0], L.sp[1], rnd()), curve: rnd() < L.cv ? (rnd() < 0.5 ? -1 : 1) * (0.5 + rnd() * 0.5) : 0, err: L.err, wt: L.wind, lead: 0.6 }); },
  // 絵なしで n 試合まわして、勝率を出す
  sim(lv, b, n, m) { const o = Object.assign({}, OPT); silent = true; let w = 0, t = 0; const R = []; for (let i = 0; i < n; i++) { rnd = seeded(i * 77 + 5); OPT.lv = lv; OPT.n = m || 3; OPT.two = false; setup(false); G.phase = 'play'; bot = mkBot(Object.assign({}, BOTS[b])); let k = 0; while (G.phase !== 'end' && k++ < 48000) tick(1 / 120); w += G.over === 0; t += now; R.push(G.pts); } silent = false; Object.assign(OPT, o); bot = null; rnd = Math.random; demo(); return { win: w + '/' + n, sec: Math.round(t / n), pts: Math.round(R.reduce((a, c) => a + c, 0) / n) }; },
};
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    og_t = OG_T.replace("\n", "")
    ld_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": url, "description": DESC,
              "applicationCategory": "GameApplication", "operatingSystem": "Any", "inLanguage": "ja", "isAccessibleForFree": True,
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
    <p class="db-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
  </div>
{body}
  <p class="db-note">{esc(NOTE)}</p>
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
