# -*- coding: utf-8 -*-
"""つみきの街をこわせ（2026-12-18・リクエスト「街を壊せ」）
   sims/machi-kowase/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_machi_kowase.py
   人や生き物のいない、つみき（ブロック）の街を、クレーンの鉄球（ふりこ）・上から落とすボール・ハンマーでくずす物理あそび。
   物理は外部ライブラリなしの自作（箱と円の剛体・順番に力積を解く方式・固定の時間きざみ）。
   出どころのある数字は SRC と REFS（重力加速度・ふりこの式・解体工事の決まり・鉄球の重さ）。
   ブロックの重さ・ボールの重さと大きさ・ハンマーの強さ・点数・「たおれた」の線は、このページで決めた設定（めやす）＝定数 K。
   数字は K / SRC から計算して、本文と JS の両方に入れる。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "machi-kowase"
NAME = "つみきの街をこわせ"
CAT = "あそぶ・実験"
TITLE = "つみきの街をこわせ｜鉄球のふりこでブロックの街をくずす物理ゲーム（位置エネルギーと速さ v=√(2gh)）｜シミュラボ"
DESC = ("だれもいない、つみきの街を、クレーンの鉄球（ふりこ）・上から落とす大きなボール・ハンマーでくずす無料の物理ゲーム。"
        "鉄球の重さ・引く高さ・ロープの長さを変えて、少ない回数でぜんぶたおすと高い点。ステージ5つと、自分で街を組み立ててからこわす「つくってこわす」モードつき。"
        "ふりこの速さ v=√(2gh)、重いほど・高いほど当たりが強い理由、本物のビルの解体のしかたを、出典つきでやさしく解説します。")
OG_T = "つみきの街をこわせ\n鉄球のふりこで何回でくずせる？"
OG_D = "だれもいない、つみきの街を、鉄球のふりこ・落とすボール・ハンマーでくずす物理ゲーム。重さ・高さ・ロープの長さを変えて、少ない回数でぜんぶたおそう。"
H1 = "つみきの街をこわせ<br>鉄球のふりこで何回でくずせる？"
LEAD = ("だれもいない、つみきの街です。人も生き物もいません。クレーンの鉄球をふりこのように当てて、つみきの建物をくずしましょう。"
        "鉄球の重さ・引く高さ・ロープの長さを変えて、少ない回数でぜんぶたおすと、高い点になります。")
REQ = "街を壊せ"
NOTE = (f"💌 リクエストから生まれました：「{REQ}」。"
        "こわすのは、おもちゃのつみきでできた街です。人や生き物は出てきません。何度でも元にもどせます。"
        "ふりこの速さは、出どころのある式と数字で計算しています。つみきの重さや点数は、このページで決めた設定（めやす）です（くわしくは下の解説と参考資料）。")

# ---------- 出どころのある数字（REFS を参照） ----------
SRC = dict(G=9.80665, G_YEAR=1901, OS_L=1.0, OS_DEG=30, OS_V=1.62, WB_MIN=450, WB_MAX=5400, SPEC_Y="令和4年版")

# ---------- 定数（G 以外は、このページで決めた設定＝めやす） ----------
K = dict(
    G=SRC["G"], U=0.25,                     # U：つみきを置くマス目（m）
    VX0=-1.5, VX1=11.25, VY0=-0.9, VY1=7.5,  # 画面にうつす範囲（m）
    WALL_L=-1.5, WALL_R=11.25,               # 見えないかべ（m）
    AY=6.6, BOOM=7.0,                        # ふりこの支点の高さ・クレーンのうでの高さ（m）
    DENS=4.0,                                # つみきの重さ（1平方メートルあたりkg。四角1こ＝1kg）
    F_BLOCK=0.5, F_BALL=0.3, F_GROUND=0.6,   # まさつ
    M_MIN=2, M_MAX=20, M_DEF=8,              # ボールの重さ（kg）
    L_MIN=2.0, L_MAX=5.5, L_DEF=4.5,         # ロープの長さ（m）
    X_MIN=3.0, X_MAX=7.0, X_DEF=4.2,         # クレーンの位置（m）
    H_MIN=0.2, H_DEF=2.0,                    # 引く高さ（m）
    DX_MIN=5.5, DX_MAX=11.0, DX_DEF=7.0,     # 落とす場所（m）
    DH_MIN=0.5, DH_MAX=6.0, DH_DEF=4.0,      # 落とす高さ（m）
    BALL_R=0.2,                              # ボールの半径 ＝ BALL_R × 重さの3乗根（m）
    HAMMER=5.0,                              # ハンマーの強さ（力積 kg·m/s）
    MOVE=0.2, TILT=20,                       # 「たおれた」の線：元の場所から何m動いたか／何度かたむいたか
    DT=1 / 120, ITER=10, BETA=0.2, SLOP=0.01, TMAX=10,
    SCORE_MAX=1000, SCORE_STEP=150, SCORE_MIN=100,
    BUILD_MAX=36, BX0=5.5, BX1=11.0, BH=6.0,
    TYPES=dict(S=[0.25, 0.25], W=[0.5, 0.25], P=[0.75, 0.125], C=[0.125, 0.5]),  # つみきの半分の大きさ（m）
)


def frame(x, floors):
    """柱2本＋板1まい を floors 階ぶん（はば6マス）"""
    out = []
    for i in range(floors):
        y = i * 5
        out += [["C", x, y], ["C", x + 5, y], ["P", x, y + 4]]
    return out


def stack(t, x, n, y0=0):
    hh = int(K["TYPES"][t][1] * 2 / K["U"])
    return [[t, x, y0 + i * hh] for i in range(n)]


# ステージ：[種類, 左はしのマス, 下はしのマス]（1マス＝0.25m）。par＝★3つになる回数（設定）
STAGES = [
    dict(name="はじめての塔", par=2, b=stack("S", 26, 6) + stack("S", 32, 3)),
    dict(name="ならんだ家", par=2, b=sum(([["C", x, 0], ["C", x + 5, 0], ["P", x, 4], ["S", x + 2, 5]] for x in (23, 30, 37)), [])),
    dict(name="高いビル", par=2, b=frame(27, 4) + stack("S", 35, 2) + stack("S", 37, 2)),
    dict(name="橋のある街", par=3, b=stack("W", 24, 4) + stack("W", 32, 4) + [["P", 27, 8], ["S", 24, 8], ["S", 34, 8]]
         + [["C", 38, 0], ["C", 43, 0], ["P", 38, 4], ["S", 40, 5]]),
    dict(name="つみきの大通り", par=4, b=frame(22, 3) + stack("S", 29, 5) + stack("W", 32, 3) + [["P", 31, 6], ["S", 33, 7]]
         + frame(38, 2) + [["S", 40, 10]]),
]
SAMPLE = frame(26, 2) + [["S", 28, 10]] + stack("W", 34, 2) + [["P", 33, 4], ["C", 35, 5]]


def check(blocks, name):
    """重なりなし・下にささえがある・範囲内 をたしかめる"""
    U = K["U"]
    rs = []
    for t, x, y in blocks:
        w, h = int(K["TYPES"][t][0] * 2 / U), int(K["TYPES"][t][1] * 2 / U)
        assert x * U >= K["BX0"] - 1e-9 and (x + w) * U <= K["WALL_R"] + 1e-9, (name, t, x, y)
        for (x2, y2, w2, h2) in rs:
            assert not (x < x2 + w2 and x2 < x + w and y < y2 + h2 and y2 < y + h), (name, "overlap", t, x, y)
        assert y == 0 or any(y == y2 + h2 and x < x2 + w2 and x2 < x + w for (x2, y2, w2, h2) in rs), (name, "float", t, x, y)
        rs.append((x, y, w, h))
    assert len(blocks) <= K["BUILD_MAX"], name


for s_ in STAGES:
    check(s_["b"], s_["name"])
check(SAMPLE, "sample")
NMAX = max(len(s_["b"]) for s_ in STAGES)

g_ = K["G"]


def v_of(h): return math.sqrt(2 * g_ * h)


def speed_table():
    rows = "".join(f"<tr><td>{h:g} m</td><td>{v_of(h):.2f} m/s</td><td>時速 約{v_of(h) * 3.6:.0f} km</td></tr>" for h in (0.2, 0.5, 1, 2, 3, 4, 5.5))
    return ('<div class="tbl-scroll"><table><thead><tr><th>引く高さ h</th><th>いちばん下での速さ √(2gh)</th><th>時速になおすと</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def energy_table():
    hs = (1, 2, 4)
    rows = "".join(f"<tr><td>{m} kg</td>" + "".join(f"<td>{m * g_ * h:.0f} J</td>" for h in hs) + "</tr>" for m in (2, 8, 20))
    return ('<div class="tbl-scroll"><table><thead><tr><th>ボールの重さ</th>' + "".join(f"<th>高さ {h} m</th>" for h in hs) + '</tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def score_table():
    rows = "".join(f"<tr><td>{n}回</td><td>{max(K['SCORE_MIN'], K['SCORE_MAX'] - K['SCORE_STEP'] * (n - 1))}点</td></tr>" for n in (1, 2, 3, 4, 5, 7))
    st = "".join(f"<tr><td>{i + 1}　{s_['name']}</td><td>{len(s_['b'])}こ</td><td>{s_['par']}回まで</td></tr>" for i, s_ in enumerate(STAGES))
    return ('<div class="tbl-scroll"><table><thead><tr><th>ぜんぶたおすまでの回数</th><th>点（設定・めやす）</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>'
            '<div class="tbl-scroll"><table><thead><tr><th>ステージ</th><th>つみきの数</th><th>★3つになる回数（設定）</th></tr></thead>'
            f'<tbody>{st}</tbody></table></div>')


def pend_svg():
    return ('<figure style="margin:14px 0"><svg viewBox="0 0 360 210" role="img" aria-label="ふりこの図。高いところでは位置エネルギーが大きく、いちばん下では運動エネルギーが大きい。高さhから下りたときの速さは、ルート2ghになる" '
            'style="width:100%;max-width:520px;height:auto;display:block;margin:0 auto;background:#f6f8fb;border-radius:12px">'
            '<line x1="60" y1="24" x2="300" y2="24" stroke="#5b6470" stroke-width="4" stroke-linecap="round"/>'
            '<circle cx="180" cy="24" r="5" fill="#14181d"/>'
            '<path d="M70 96 A131 131 0 0 0 180 155" fill="none" stroke="#9aa3ae" stroke-width="1.5" stroke-dasharray="4 4"/>'
            '<line x1="180" y1="24" x2="70" y2="96" stroke="#14181d" stroke-width="2"/>'
            '<line x1="180" y1="24" x2="180" y2="155" stroke="#9aa3ae" stroke-width="2"/>'
            '<circle cx="70" cy="96" r="15" fill="#2f6fed"/><circle cx="180" cy="155" r="15" fill="#e5731a"/>'
            '<line x1="30" y1="96" x2="30" y2="155" stroke="#16a34a" stroke-width="2.5"/>'
            '<line x1="24" y1="96" x2="50" y2="96" stroke="#16a34a" stroke-width="1.5"/><line x1="24" y1="155" x2="160" y2="155" stroke="#16a34a" stroke-width="1.5" stroke-dasharray="3 3"/>'
            '<text x="14" y="130" font-size="14" font-weight="700" fill="#16a34a">h</text>'
            '<text x="92" y="84" font-size="12" fill="#1d4fc4" font-weight="700">位置エネルギー m×g×h</text>'
            '<text x="92" y="100" font-size="11.5" fill="#5b6470">（速さは0）</text>'
            '<text x="204" y="150" font-size="12" fill="#b4540a" font-weight="700">運動エネルギー ½×m×v²</text>'
            '<text x="204" y="166" font-size="11.5" fill="#5b6470">（いちばん速い）</text>'
            '<text x="180" y="198" font-size="13" text-anchor="middle" fill="#14181d" font-weight="700">m×g×h ＝ ½×m×v²　→　v ＝ √(2gh)</text>'
            '</svg><figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">図：ふりこの高さと速さ。高さのエネルギーが、速さのエネルギーに変わります（空気のていこうは考えない場合）。</figcaption></figure>')


FAQ = [
    ("人や動物は出てきますか？",
     "出てきません。だれもいない、おもちゃのつみきの街です。くずしたつみきは、「はじめから」をおすと、何度でも元にもどせます。"),
    ("重い鉄球のほうが、速く動きますか？",
     "いいえ。同じ高さからはなすと、重くても軽くても、いちばん下での速さは同じです。速さの式 v＝√(2gh) には、重さが入っていません。"
     "ただし、エネルギー（m×g×h）は重さにぴったり比例するので、重いほど、つみきをおす力が強くなります。"),
    ("引く高さを2倍にすると、速さも2倍になりますか？",
     f"なりません。速さは高さの平方根（ルート）で決まるので、高さを2倍にしても、速さは約1.41倍です。たとえば高さ1mで{v_of(1):.2f} m/s、2mで{v_of(2):.2f} m/sです。"
     "エネルギーは、高さにぴったり比例して2倍になります。"),
    ("ロープの長さを変えると、何が変わりますか？",
     "同じ高さだけ引いたなら、いちばん下での速さは変わりません。変わるのは、鉄球が通る道すじです。ロープが長いと、低いところを大きくふれます。短いと、高いところを小さくふれます。"
     "また、ロープが長いほど、高くまで引けます（このページでは、真横までしか引けません）。"),
    ("どうして、下のつみきをこわすと、上もくずれるのですか？",
     "上のつみきの重さは、下のつみきがささえているからです。重力は、いつも下向きに引いています。ささえがなくなると、上のつみきは下に落ちます。"
     "ハンマーで、いちばん下の柱をたたいてみると、よくわかります。"),
    ("本物のビルも、鉄球でこわすのですか？",
     "いまは、鉄球はあまり使われていません。日本の国の建物の解体の決まり（国土交通省の共通仕様書）では、上の階から作業するときは「上階から順に、1層ごとに解体する」とされています。"
     "コンクリートをはさんでくだく機械（圧砕機）などを使い、ほこりが出るところには、いつも水をまきます。"),
    ("点数は、どうやって決まりますか？",
     f"ぜんぶのつみきをたおすまでの回数で決まります。1回なら{K['SCORE_MAX']}点で、1回ふえるごとに{K['SCORE_STEP']}点へります（いちばん低くて{K['SCORE_MIN']}点）。"
     "これは、このページでゲーム用に決めた設定（めやす）です。"),
    ("スマホでも動きますか？",
     f"動きます。重くならないように、つみきの数は1つの街で{K['BUILD_MAX']}こまでにしています。鉄球は指で引っぱれます。ハンマーは、たたきたいつみきをタップします。"),
]
REL = [("furiko-jikken", "⏱️", "振り子の実験シミュレーター"), ("coaster-energy", "🎢", "ジェットコースターで学ぶエネルギー"),
       ("domino-taoshi", "🁢", "ドミノ倒しシミュレーター"), ("double-pendulum", "🌀", "二重振り子シミュレーター"),
       ("houbutsu-undou", "🏀", "放物運動のシミュレーター"), ("pendulum-wave", "〰️", "振り子の波")]
for s_, _, _ in REL:
    assert os.path.isfile(os.path.join(ROOT, "sims", s_, "index.html")), s_

QUIZ = [
    ("問1　同じ高さから、2kgと20kgの鉄球をはなしました。いちばん下で速いのは、どっち？",
     "<b>同じ速さ</b>。速さの式 v＝√(2gh) には、重さ（m）が入っていません。ただし、エネルギーは20kgのほうが10倍です。"),
    ("問2　引く高さを1mから4mにすると、いちばん下での速さは何倍？",
     f"<b>2倍</b>。高さが4倍になると、速さは√4＝2倍です（{v_of(1):.2f} m/s → {v_of(4):.2f} m/s）。"),
    ("問3　8kgの鉄球を2mの高さまで引きました。位置エネルギーは、およそ何J（ジュール）？",
     f"<b>およそ{8 * g_ * 2:.0f} J</b>。m×g×h＝8×{g_}×2 で計算します。"),
    ("問4　つみきの塔の、いちばん下の1こをぬくと、上のつみきはどうなる？",
     "<b>下に落ちる</b>。上のつみきの重さをささえていたものが、なくなるからです。"),
    ("問5　本物の建物を、上の階から機械でくだいてこわすとき、どの順番でこわす？",
     "<b>上の階から順に、1層（1階ぶん）ずつ</b>。国土交通省の共通仕様書に書かれています。"),
]

ARTICLE = f"""
<h2>このページのしくみ・あそび方</h2>
<p><b>だれもいない、つみきの街を、できるだけ少ない回数でぜんぶたおすゲームです。</b>人や生き物は出てきません。くずれたつみきは、ボタン1つで元にもどせます。</p>
<ol>
<li><b>道具をえらぶ</b>：クレーンの鉄球（ふりこ）・上から落とすボール・ハンマーの3つです。</li>
<li><b>重さ・高さ・ロープの長さを決める</b>：スライダーを動かすか、絵の中のボールを指で引っぱります。</li>
<li><b>「はなす」をおす</b>：鉄球が動いて、つみきがくずれます。ハンマーは、たたきたいつみきをタップします。</li>
<li><b>ぜんぶたおすとクリア</b>：元の場所から{K['MOVE'] * 100:.0f}cmより大きく動くか、{K['TILT']}度より大きくかたむいたつみきを、「たおれた」と数えます（設定）。</li>
</ol>
<p>「つくってこわす」モードでは、自分でつみきを積んで街を作ってから、こわせます。つみきは{K['BUILD_MAX']}こまで置けます。</p>

<h2>ふりこの速さは、「引く高さ」で決まる</h2>
<p><b>鉄球がいちばん下にきたときの速さは、v＝√(2gh) です。</b>h は引き上げた高さ（m）、g は重力加速度（{g_} m/s²）です。</p>
<p>高いところにある物は、「位置エネルギー」を持っています。大きさは、重さ×g×高さ（m×g×h）です。鉄球をはなすと、下がるにつれて位置エネルギーがへり、そのぶん「運動エネルギー」（½×m×v²）がふえます。いちばん下では、位置エネルギーがぜんぶ運動エネルギーに変わります。</p>
{pend_svg()}
<p>m×g×h ＝ ½×m×v² の両がわに同じ m があるので、m は消えます。だから、<b>速さは重さに関係なく、高さだけで決まります</b>。大学の物理の教科書（OpenStax）の例でも、長さ{SRC['OS_L']:g}mのふりこを{SRC['OS_DEG']}度からはなすと、いちばん下で約{SRC['OS_V']} m/s になると計算されています。このページの計算でも、同じ数字になります。</p>
{speed_table()}
<p>高さを4倍にして、やっと速さが2倍です。高さを上げても、速さはゆっくりとしかふえません。</p>

<h2>重いほど・高いほど、当たりが強い理由</h2>
<p><b>鉄球が持っているエネルギー（m×g×h）が大きいからです。</b>エネルギーは、重さにも高さにも、ぴったり比例します。重さを2倍にすればエネルギーは2倍、高さを2倍にしてもエネルギーは2倍です。</p>
{energy_table()}
<p>J（ジュール）は、エネルギーの単位です。同じ速さでも、重い鉄球は止まりにくいので、つみきを遠くまでおしのけます。軽い鉄球は、つみきに当たると、自分のほうがはね返されやすくなります。ゲームの中で、重さだけを変えてくらべてみてください。</p>

<h2>下の階がこわれると、上もくずれる理由</h2>
<p><b>上のつみきの重さは、下のつみきがささえているからです。</b>重力は、いつも下向きに引いています。下のつみきが動いて、ささえがなくなると、上のつみきは落ちます。</p>
<p>だから、高いところに当てて上のつみきを少しずつ落とすより、下の柱をはずしたほうが、一度にたくさんくずれることがあります。ハンマーで、いちばん下の柱を1本だけたたいて、ためしてみましょう。</p>
<p>本物の解体工事にも、このしくみを、向きを決めて安全に使う方法があります。国土交通省の共通仕様書では、「転倒解体」を、柱やかべのたおれる方向を決めて、足もとの一部をこわし、決めた方向にたおす方法、と説明しています。一度にたおす高さは「1層分以下」と決められています。</p>

<h2>本物のビルは、どうやってこわす？</h2>
<p><b>外せるものを先に外して、上の階から順に、少しずつこわします。</b>ゲームのように、いきなり横から鉄球を当てることは、しません。国の建物の工事に使われる「建築物解体工事共通仕様書（{SRC['SPEC_Y']}）」には、次のように書かれています。</p>
<ul>
<li><b>順番</b>：①設備と内装を外す → ②屋根の材料を外す → ③外がわの材料をこわす → ④骨組み（柱・はり・床など）をこわす → ⑤土台とくいをこわす。①と②は、手作業が基本です。</li>
<li><b>上から順に</b>：上の階から機械でくだくときは、「上階から順に、1層ごとに解体する」。</li>
<li><b>使う機械</b>：コンクリートをはさんでくだく「圧砕機」や、たたいてくだく「ブレーカー」など。重い機械を建物にのせるときは、床やはりを強くしておきます。</li>
<li><b>ほこりをおさえる</b>：機械でほこりが出るところには、「常時散水を行う」（いつも水をまく）。</li>
<li><b>分ける</b>：コンクリート・鉄筋・鉄骨・木材などを、種類ごとに分けてこわします。</li>
</ul>
<p>鉄球（レッキングボール）について、英語版のウィキペディアには、重さはおよそ{SRC['WB_MIN']}kgから{SRC['WB_MAX']:,}kgで、クレーンからつるし、ふりこのようにふったり、上から落としたりして使う、と書かれています。こわす力は、すべて鉄球の運動エネルギーです。ただ、鉄球のふれ方を思いどおりにするのがむずかしく、長いうでを持つ油圧ショベルより作業がおそいため、いまはあまり使われなくなった、と説明されています。</p>
<p>このゲームの鉄球は{K['M_MIN']}〜{K['M_MAX']}kgで、本物よりずっと軽い、おもちゃの大きさです。</p>

<h2>点数の付け方（このページの設定・めやす）</h2>
<p>点数は、このページでゲーム用に決めたものです。研究や決まりにもとづく数字ではありません。鉄球をはなす・ボールを落とす・ハンマーでたたく、のどれも「1回」と数えます。</p>
{score_table()}

<h2>たしかめクイズ</h2>
<div class="mk-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このページで単純にしていること（めやす）</h2>
<ul>
<li>つみきは、こわれない四角い板として計算しています。本物のコンクリートのように、われたり、くだけたりはしません。</li>
<li>空気のていこうと、ロープの重さ・のびは、考えていません。</li>
<li>つみきの重さ（四角1こ＝{K['DENS'] * 0.25:g}kg）、ボールの重さ（{K['M_MIN']}〜{K['M_MAX']}kg）と大きさ、まさつの大きさ、ハンマーの強さは、ゲーム用に決めた設定です。</li>
<li>物のぶつかり方は、1秒を{round(1 / K['DT'])}こまに分けて、少しずつ計算しています。本物の動きと、ぴったり同じにはなりません。</li>
<li>計算は平らな画面の中（たて・よこの2方向）だけです。おくゆきはありません。</li>
<li>「たおれた」の線（{K['MOVE'] * 100:.0f}cm・{K['TILT']}度）と、点数・★の数は、設定です。</li>
</ul>

<h2>まとめ：高さがエネルギーになり、エネルギーが街をくずす</h2>
<p>鉄球のいちばん下での速さは v＝√(2gh) で、引く高さだけで決まります。当たりの強さ（エネルギー m×g×h）は、重さと高さの両方に比例します。そして、建物は下がささえをなくすと、上もいっしょにくずれます。本物の解体工事は、このしくみをよく知ったうえで、上の階から順に、少しずつ、安全に進められています。つみきの街で、重さ・高さ・ロープの長さをいろいろ変えて、ためしてみてください。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "国際度量衡局（BIPM）「第3回国際度量衡総会（1901年）の決議 Declaration 2」 " + a("https://www.bipm.org/en/committees/cg/cgpm/3-1901/resolution-2") +
    f" （標準の重力加速度は980.665 cm/s²＝{g_} m/s²。このページの計算は、すべてこの値を使っています）",
    "Moebs W, Ling SJ, Sanny J (2016) &quot;University Physics Volume 1&quot; 8.3 Conservation of Energy, OpenStax "
    + a("https://openstax.org/books/university-physics-volume-1/pages/8-3-conservation-of-energy") +
    f" （ふりこの例。mgh＝½mv² から v＝√(2gh)。重さは式から消える。長さ{SRC['OS_L']:g}m・{SRC['OS_DEG']}度で、いちばん下の速さは約{SRC['OS_V']} m/s）",
    f"国土交通省 大臣官房官庁営繕部「建築物解体工事共通仕様書 {SRC['SPEC_Y']}」 " + a("https://www.mlit.go.jp/common/001472934.pdf") +
    " （3.3.1 解体順序：建築設備及び内装材の取外し→屋根葺材等の取外し→外装材の取壊し→躯体の取壊し→基礎及び杭の取壊し。3.3.2：はじめの2つは手作業。"
    "3.8.2：階上からの作業による破砕解体は「上階から順に、1層ごとに解体する」。重機などを使うときは床・はりなどを補強。転倒解体の高さは1層分以下。"
    "3.1.2：破砕解体・転倒解体のことばの説明。2.2.1：圧砕機などの粉じんが出るところには常時散水。3.8.1：コンクリート・鉄筋・鉄骨・木材などに分けて解体）",
    "Wikipedia（英語版）「Wrecking ball」 " + a("https://en.wikipedia.org/wiki/Wrecking_ball") +
    f" （鉄球の重さは約{SRC['WB_MIN']}kg〜約{SRC['WB_MAX']:,}kg。クレーンからつるし、ふりこのようにふるか、上から落として使う。こわす力は鉄球の運動エネルギー。"
    "ふれ方を完全にコントロールするのがむずかしく、長いうでの油圧ショベルより作業の効率がひくいため、使われることがへった）",
    f"つみきの重さ（四角1こ＝{K['DENS'] * 0.25:g}kg）・ボールの重さ（{K['M_MIN']}〜{K['M_MAX']}kg）と大きさ・ロープの長さ（{K['L_MIN']:g}〜{K['L_MAX']:g}m）・まさつ・"
    f"ハンマーの強さ・「たおれた」の線（{K['MOVE'] * 100:.0f}cm・{K['TILT']}度）・点数（{K['SCORE_MAX']}点から1回ごとに{K['SCORE_STEP']}点ずつへる）・★の回数・ステージの形は、"
    "このページでゲーム用に決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.mk-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.mk-h:first-child{margin-top:0}
.mk-chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0;align-items:center}
.mk-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:42px;min-width:42px}
.mk-chips button.on{background:#e8f0ff;border-color:#2f6fed;color:#1d4fc4}
.mk-chips button:disabled{opacity:.45;cursor:default}
.mk-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px}
.mk-sl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 16px;margin:10px 0}
.mk-sl label{display:block;min-width:0;font-size:13px;font-weight:800;color:var(--ink)}
.mk-sl label b{float:right;font-variant-numeric:tabular-nums;color:#1d4fc4}
.mk-sl input[type=range]{display:block;width:100%;margin:6px 0 0;min-height:30px;accent-color:#2f6fed}
#mkWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #c9d6e6;background:#dff1ff;max-width:860px;margin:0 auto}
#mkMain{display:block;width:100%;aspect-ratio:__ASPECT__;touch-action:pan-y;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent;cursor:pointer}
.mk-bar{display:flex;flex-wrap:wrap;gap:6px;padding:8px;background:#14181d;align-items:center}
.mk-bar button{border:0;border-radius:999px;background:#2b3340;color:#fff;font:inherit;font-weight:800;font-size:13px;padding:9px 13px;cursor:pointer;min-height:42px}
.mk-bar button.go{background:#e5731a;font-size:15px;padding:9px 18px;flex:1 1 auto}
.mk-bar button:disabled{opacity:.5;cursor:default}
.mk-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.mk-note{font-size:13.5px;color:var(--ink);background:#eef3fb;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
.mk-res{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:12px 0 0}
.mk-res div{border:1.5px solid var(--line);border-radius:12px;padding:8px 6px;text-align:center;background:#fff;min-width:0}
.mk-res span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.mk-res b{display:block;font-size:19px;font-variant-numeric:tabular-nums;white-space:nowrap}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:340px}
.mk-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.mk-quiz summary{cursor:pointer;font-weight:700}
.mk-quiz p{margin:8px 0 2px}
@media (max-width:640px){.mk-sl{grid-template-columns:1fr}.mk-bar button{font-size:12.5px;padding:9px 11px}.mk-res b{font-size:16px}.mk-chips button{padding:8px 11px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="mk-h">① あそび方をえらぶ</h2>
    <div class="mk-chips" role="group" aria-label="あそび方">
      <button type="button" id="mkMode0" class="on" aria-pressed="true">🎯 ステージ</button>
      <button type="button" id="mkMode1" aria-pressed="false">🧱 つくってこわす</button>
    </div>
    <div class="mk-chips" id="mkStages" role="group" aria-label="ステージ"><span class="mk-lab">ステージ</span></div>
    <div id="mkBuild" hidden>
      <div class="mk-chips" id="mkPal" role="group" aria-label="置くつみき"><span class="mk-lab">置くつみき</span>
        <button type="button" data-t="S" class="on">🟧 四角</button>
        <button type="button" data-t="W">🟦 よこ長</button>
        <button type="button" data-t="P">🟥 板（屋根・床）</button>
        <button type="button" data-t="C">🟨 柱</button>
      </div>
      <div class="mk-chips">
        <button type="button" id="mkUndo">↩ 1つもどす</button>
        <button type="button" id="mkClear">🗑 ぜんぶ消す</button>
        <button type="button" id="mkSample">🏠 おてほんを置く</button>
        <button type="button" id="mkEdit" hidden>🧱 街をつくり直す</button>
      </div>
      <p class="mk-hint" id="mkBuildHint">絵の右がわ（点線のわくの中）をタップすると、そこにつみきが積まれます。できたら「この街をこわす」をおします。</p>
    </div>

    <h2 class="mk-h">② 道具をえらんで、強さを決める</h2>
    <div class="mk-chips" id="mkTools" role="group" aria-label="道具">
      <button type="button" data-t="pend" class="on">🏗 鉄球のふりこ</button>
      <button type="button" data-t="drop">⚫ ボールを落とす</button>
      <button type="button" data-t="hammer">🔨 ハンマー</button>
    </div>
    <div class="mk-sl" id="mkSl">
      <label id="lM">ボールの重さ <b id="oM"></b><input type="range" id="sM" step="1"></label>
      <label id="lH"><span id="tH">引く高さ h</span> <b id="oH"></b><input type="range" id="sH" step="0.1"></label>
      <label id="lL">ロープの長さ <b id="oL"></b><input type="range" id="sL" step="0.1"></label>
      <label id="lX"><span id="tX">クレーンの位置</span> <b id="oX"></b><input type="range" id="sX" step="0.1"></label>
    </div>
    <p class="mk-note" id="mkInfo"></p>

    <h2 class="mk-h">③ こわす</h2>
    <div id="mkWrap">
      <canvas id="mkMain" tabindex="0" aria-label="つみきの街の絵。左にクレーンと鉄球、右につみきの建物があります。人や生き物はいません"></canvas>
      <div class="mk-bar">
        <button type="button" class="go" id="mkGo">▶ はなす</button>
        <button type="button" id="mkReset">↺ はじめから</button>
        <button type="button" id="mkSlow" aria-pressed="true">🐢 スロー：オン</button>
        <button type="button" id="mkSnd" aria-pressed="false">🔇 音：オフ</button>
      </div>
    </div>
    <p class="mk-hint">👆 絵の中のボールは、指で引っぱって動かせます。ハンマーは、たたきたいつみきをタップ（左がわをたたくと右へ、右がわをたたくと左へ動きます）。だれもいない、つみきの街です。</p>
    <p class="mk-note" id="mkStat" aria-live="polite"></p>
    <div class="mk-res" aria-label="いまの成績">
      <div><span>のこり（こ）</span><b id="rRemain">–</b></div>
      <div><span>回数</span><b id="rMoves">0</b></div>
      <div><span>点（設定）</span><b id="rScore">–</b></div>
      <div><span>★</span><b id="rStar">–</b></div>
    </div>
    <p class="mk-hint">※ 点数・★・つみきの重さは、このページで決めた<b>設定（めやす）</b>です。速さの計算（√(2gh)）は、下の解説と参考資料を見てください。</p>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  'use strict';
  const K = __CONST__, STAGES = __STAGES__, SAMPLE = __SAMPLE__;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const TAU = Math.PI * 2, U = K.U, G = K.G, DT = K.DT, TILT = K.TILT * Math.PI / 180;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches); if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const r1 = v => (Math.round(v * 10) / 10).toFixed(1), r2 = v => (Math.round(v * 100) / 100).toFixed(2);

  // ---------- 計算（出どころのある式） ----------
  const speed = h => Math.sqrt(2 * G * Math.max(0, h));       // いちばん下での速さ v = √(2gh)
  const energy = (m, h) => m * G * h;                           // 位置エネルギー m×g×h
  // ---------- 設定（めやす） ----------
  const ballR = m => K.BALL_R * Math.cbrt(m);
  const scoreOf = moves => Math.max(K.SCORE_MIN, K.SCORE_MAX - K.SCORE_STEP * (moves - 1));
  const starsOf = (moves, par) => moves <= par ? 3 : moves <= par + 2 ? 2 : 1;
  function hMax(L, x) { const s = clamp((x - K.VX0 - 0.3) / L, 0, 1); return Math.max(K.H_MIN, Math.floor(L * (1 - Math.sqrt(1 - s * s)) * 10 + 1e-6) / 10); }

  // ---------- 物理（自作：箱と円の剛体。順番に力積を解く） ----------
  function mkBox(type, x, y, ci) { const hw = K.TYPES[type][0], hh = K.TYPES[type][1], m = K.DENS * 4 * hw * hh, I = m * (hw * hw + hh * hh) / 3;
    return { k: 0, id: ci, type, x, y, a: 0, vx: 0, vy: 0, w: 0, hw, hh, rad: Math.hypot(hw, hh), m, im: 1 / m, iI: 1 / I, f: K.F_BLOCK, x0: x, y0: y, down: false, ci }; }
  function mkBall(x, y, m) { const r = ballR(m), I = 0.5 * m * r * r; return { k: 1, id: 999, x, y, a: 0, vx: 0, vy: 0, w: 0, r, rad: r, m, im: 1 / m, iI: 1 / I, f: K.F_BALL }; }
  const FIX = { k: 2, x: 0, y: 0, vx: 0, vy: 0, w: 0, im: 0, iI: 0, f: K.F_GROUND };
  const PL = [[0, 1, 0], [1, 0, K.WALL_L], [-1, 0, -K.WALL_R]];
  function newWorld(list) {
    const W = { b: [], ball: null, rope: null, arb: new Map(), t: 0, hitV: null, hitT: null, vMax: 0, ev: [], calm: 0, ret: false, slowT: 0, moves: 0, tool: null, gone: null, m: 0, h: 0, yref: 0 };
    list.forEach((q, i) => { const d = K.TYPES[q[0]]; W.b.push(mkBox(q[0], q[1] * U + d[0], q[2] * U + d[1], i)); }); return W;
  }
  function boxPlane(A, p, out) { const c = Math.cos(A.a), s = Math.sin(A.a);
    for (let i = 0; i < 4; i++) { const sx = (i & 1 ? 1 : -1) * A.hw, sy = (i & 2 ? 1 : -1) * A.hh, cx = A.x + c * sx - s * sy, cy = A.y + s * sx + c * sy, sep = p[0] * cx + p[1] * cy - p[2];
      if (sep <= 0) out.push({ px: cx, py: cy, nx: p[0], ny: p[1], sep }); } }
  function ballPlane(B, p, out) { const sep = p[0] * B.x + p[1] * B.y - p[2] - B.r; if (sep <= 0) out.push({ px: B.x - p[0] * B.r, py: B.y - p[1] * B.r, nx: p[0], ny: p[1], sep }); }
  function boxBall(A, B, out) {
    const c = Math.cos(A.a), s = Math.sin(A.a), dx = B.x - A.x, dy = B.y - A.y, lx = c * dx + s * dy, ly = -s * dx + c * dy;
    let qx = clamp(lx, -A.hw, A.hw), qy = clamp(ly, -A.hh, A.hh), ex = lx - qx, ey = ly - qy, d2 = ex * ex + ey * ey, nlx, nly, sep;
    if (d2 > B.r * B.r) return;
    if (d2 > 1e-12) { const d = Math.sqrt(d2); nlx = ex / d; nly = ey / d; sep = d - B.r; }
    else { const px = A.hw - Math.abs(lx), py = A.hh - Math.abs(ly);
      if (px < py) { nlx = lx < 0 ? -1 : 1; nly = 0; qx = nlx * A.hw; sep = -px - B.r; } else { nlx = 0; nly = ly < 0 ? -1 : 1; qy = nly * A.hh; sep = -py - B.r; } }
    out.push({ px: A.x + c * qx - s * qy, py: A.y + s * qx + c * qy, nx: c * nlx - s * nly, ny: s * nlx + c * nly, sep });
  }
  function incident(h0, h1, px, py, c, s, fx, fy) {
    const nx = -(c * fx + s * fy), ny = -(-s * fx + c * fy); let ax, ay, bx, by;
    if (Math.abs(nx) > Math.abs(ny)) { if (nx > 0) { ax = h0; ay = -h1; bx = h0; by = h1; } else { ax = -h0; ay = h1; bx = -h0; by = -h1; } }
    else { if (ny > 0) { ax = h0; ay = h1; bx = -h0; by = h1; } else { ax = -h0; ay = -h1; bx = h0; by = -h1; } }
    return [px + c * ax - s * ay, py + s * ax + c * ay, px + c * bx - s * by, py + s * bx + c * by];
  }
  function clip(v, nx, ny, off) {
    const d0 = nx * v[0] + ny * v[1] - off, d1 = nx * v[2] + ny * v[3] - off, o = [];
    if (d0 <= 0) o.push(v[0], v[1]); if (d1 <= 0) o.push(v[2], v[3]);
    if (d0 * d1 < 0) { const t = d0 / (d0 - d1); o.push(v[0] + t * (v[2] - v[0]), v[1] + t * (v[3] - v[1])); }
    return o;
  }
  function boxBox(A, B, out) {
    const cA = Math.cos(A.a), sA = Math.sin(A.a), cB = Math.cos(B.a), sB = Math.sin(B.a), dx = B.x - A.x, dy = B.y - A.y;
    const dAx = cA * dx + sA * dy, dAy = -sA * dx + cA * dy, dBx = cB * dx + sB * dy, dBy = -sB * dx + cB * dy;
    const c11 = Math.abs(cA * cB + sA * sB), c12 = Math.abs(-cA * sB + sA * cB), c21 = Math.abs(-sA * cB + cA * sB), c22 = c11;
    const fAx = Math.abs(dAx) - A.hw - (c11 * B.hw + c12 * B.hh); if (fAx > 0) return;
    const fAy = Math.abs(dAy) - A.hh - (c21 * B.hw + c22 * B.hh); if (fAy > 0) return;
    const fBx = Math.abs(dBx) - (c11 * A.hw + c21 * A.hh) - B.hw; if (fBx > 0) return;
    const fBy = Math.abs(dBy) - (c12 * A.hw + c22 * A.hh) - B.hh; if (fBy > 0) return;
    let axis = 0, sep = fAx, nx = dAx > 0 ? cA : -cA, ny = dAx > 0 ? sA : -sA;
    if (fAy > 0.95 * sep + 0.01 * A.hh) { axis = 1; sep = fAy; nx = dAy > 0 ? -sA : sA; ny = dAy > 0 ? cA : -cA; }
    if (fBx > 0.95 * sep + 0.01 * B.hw) { axis = 2; sep = fBx; nx = dBx > 0 ? cB : -cB; ny = dBx > 0 ? sB : -sB; }
    if (fBy > 0.95 * sep + 0.01 * B.hh) { axis = 3; sep = fBy; nx = dBy > 0 ? -sB : sB; ny = dBy > 0 ? cB : -cB; }
    let fx, fy, front, snx, sny, neg, pos, inc;
    if (axis === 0) { fx = nx; fy = ny; front = A.x * fx + A.y * fy + A.hw; snx = -sA; sny = cA; const side = A.x * snx + A.y * sny; neg = -side + A.hh; pos = side + A.hh; inc = incident(B.hw, B.hh, B.x, B.y, cB, sB, fx, fy); }
    else if (axis === 1) { fx = nx; fy = ny; front = A.x * fx + A.y * fy + A.hh; snx = cA; sny = sA; const side = A.x * snx + A.y * sny; neg = -side + A.hw; pos = side + A.hw; inc = incident(B.hw, B.hh, B.x, B.y, cB, sB, fx, fy); }
    else if (axis === 2) { fx = -nx; fy = -ny; front = B.x * fx + B.y * fy + B.hw; snx = -sB; sny = cB; const side = B.x * snx + B.y * sny; neg = -side + B.hh; pos = side + B.hh; inc = incident(A.hw, A.hh, A.x, A.y, cA, sA, fx, fy); }
    else { fx = -nx; fy = -ny; front = B.x * fx + B.y * fy + B.hh; snx = cB; sny = sB; const side = B.x * snx + B.y * sny; neg = -side + B.hw; pos = side + B.hw; inc = incident(A.hw, A.hh, A.x, A.y, cA, sA, fx, fy); }
    let c1 = clip(inc, -snx, -sny, neg); if (c1.length < 4) return;
    c1 = clip(c1, snx, sny, pos); if (c1.length < 4) return;
    for (let i = 0; i < 4; i += 2) { const s = fx * c1[i] + fy * c1[i + 1] - front; if (s <= 0) out.push({ px: c1[i] - s * fx, py: c1[i + 1] - s * fy, nx, ny, sep: s }); }
  }
  function step(W, dt) {
    const inv = 1 / dt, bs = W.ball ? W.b.concat(W.ball) : W.b, n = bs.length, arb = new Map(), tmp = [];
    const add = (key, A, B) => { if (!tmp.length) return; const old = W.arb.get(key), cs = tmp.splice(0);
      for (const c of cs) { c.Pn = 0; c.Pt = 0; if (old) for (const o of old.c) if (Math.abs(o.px - c.px) + Math.abs(o.py - c.py) < 0.08) { c.Pn = o.Pn; c.Pt = o.Pt; break; } }
      arb.set(key, { A, B, c: cs, f: Math.sqrt(A.f * B.f), fresh: !old }); };
    for (let i = 0; i < n; i++) { const A = bs[i];
      for (let p = 0; p < 3; p++) { const q = PL[p]; if (q[0] * A.x + q[1] * A.y - q[2] > A.rad) continue; if (A.k === 0) boxPlane(A, q, tmp); else ballPlane(A, q, tmp); add(1e6 + p * 1000 + A.id, FIX, A); }
      for (let j = i + 1; j < n; j++) { const B = bs[j], rr = A.rad + B.rad; if (Math.abs(B.x - A.x) > rr || Math.abs(B.y - A.y) > rr) continue;
        if (B.k === 0) boxBox(A, B, tmp); else { boxBall(A, B, tmp); if (tmp.length && W.hitV === null) { W.hitV = Math.hypot(B.vx, B.vy); W.hitT = W.t; } }
        add(A.id * 1000 + B.id, A, B); } }
    const damp = 1 / (1 + dt * (W.t > 4 ? 0.12 + (W.t - 4) * 0.5 : 0.12));   // 長引いたら、少しずつ止まりやすくする（設定）
    for (const b of bs) { b.vy -= G * dt; if (b.k === 0) { b.vx *= damp; b.vy *= damp; b.w *= damp; } }
    const rp = W.ball && W.rope ? W.rope : null; let rnx = 0, rny = 0, rb = 0, rOn = false;
    if (rp) { const dx = W.ball.x - rp.ax, dy = W.ball.y - rp.ay, d = Math.hypot(dx, dy); rp.P = 0; if (d >= rp.L - 1e-4) { rOn = true; rnx = dx / d; rny = dy / d; rb = K.BETA * inv * Math.max(0, d - rp.L); } }
    for (const ar of arb.values()) { const A = ar.A, B = ar.B;
      for (const c of ar.c) { const ax = c.px - A.x, ay = c.py - A.y, bx = c.px - B.x, by = c.py - B.y, tx = c.ny, ty = -c.nx;
        const rn1 = ax * c.nx + ay * c.ny, rn2 = bx * c.nx + by * c.ny, rt1 = ax * tx + ay * ty, rt2 = bx * tx + by * ty, a2 = ax * ax + ay * ay, b2 = bx * bx + by * by;
        c.mn = 1 / (A.im + B.im + A.iI * (a2 - rn1 * rn1) + B.iI * (b2 - rn2 * rn2)); c.mt = 1 / (A.im + B.im + A.iI * (a2 - rt1 * rt1) + B.iI * (b2 - rt2 * rt2));
        c.bias = -K.BETA * inv * Math.min(0, c.sep + K.SLOP); c.ax = ax; c.ay = ay; c.bx = bx; c.by = by;
        const Px = c.Pn * c.nx + c.Pt * tx, Py = c.Pn * c.ny + c.Pt * ty;
        A.vx -= A.im * Px; A.vy -= A.im * Py; A.w -= A.iI * (ax * Py - ay * Px); B.vx += B.im * Px; B.vy += B.im * Py; B.w += B.iI * (bx * Py - by * Px); } }
    for (let it = 0; it < K.ITER; it++) {
      if (rOn) { const b = W.ball, vn = b.vx * rnx + b.vy * rny; let dP = -b.m * (vn + rb); const P0 = rp.P; rp.P = Math.min(P0 + dP, 0); dP = rp.P - P0; b.vx += dP * rnx * b.im; b.vy += dP * rny * b.im; }
      for (const ar of arb.values()) { const A = ar.A, B = ar.B;
        for (const c of ar.c) { const tx = c.ny, ty = -c.nx;
          let dvx = B.vx - B.w * c.by - A.vx + A.w * c.ay, dvy = B.vy + B.w * c.bx - A.vy - A.w * c.ax;
          let dP = c.mn * (-(dvx * c.nx + dvy * c.ny) + c.bias); const P0 = c.Pn; c.Pn = Math.max(P0 + dP, 0); dP = c.Pn - P0;
          let Px = dP * c.nx, Py = dP * c.ny;
          A.vx -= A.im * Px; A.vy -= A.im * Py; A.w -= A.iI * (c.ax * Py - c.ay * Px); B.vx += B.im * Px; B.vy += B.im * Py; B.w += B.iI * (c.bx * Py - c.by * Px);
          dvx = B.vx - B.w * c.by - A.vx + A.w * c.ay; dvy = B.vy + B.w * c.bx - A.vy - A.w * c.ax;
          let dT = c.mt * -(dvx * tx + dvy * ty); const mx = ar.f * c.Pn, T0 = c.Pt; c.Pt = clamp(T0 + dT, -mx, mx); dT = c.Pt - T0;
          Px = dT * tx; Py = dT * ty;
          A.vx -= A.im * Px; A.vy -= A.im * Py; A.w -= A.iI * (c.ax * Py - c.ay * Px); B.vx += B.im * Px; B.vy += B.im * Py; B.w += B.iI * (c.bx * Py - c.by * Px); } }
    }
    for (const b of bs) { b.x += b.vx * dt; b.y += b.vy * dt; b.a += b.w * dt; }
    if (W.ev.length < 40) for (const ar of arb.values()) if (ar.fresh) { let p = 0; for (const c of ar.c) p += c.Pn; if (p > 0.5) W.ev.push({ x: ar.c[0].px, y: ar.c[0].py, p, ball: ar.B.k === 1 }); }
    W.arb = arb; W.t += dt;
    if (W.ball && W.hitT === null) W.vMax = Math.max(W.vMax, Math.hypot(W.ball.vx, W.ball.vy));
  }
  // 1こま進めたあとの、ゲームの決まり。true＝ぜんぶ止まった
  function tick(W, dt) {
    for (const b of W.b) if (!b.down && (Math.hypot(b.x - b.x0, b.y - b.y0) > K.MOVE || Math.abs(b.a) > TILT)) b.down = true;
    const q = W.ball;
    if (q) { let out = W.t > 7 || (W.hitT !== null && W.t - W.hitT > 2.5);
      const sp = Math.hypot(q.vx, q.vy); W.slowT = sp < 0.2 && W.t > 0.3 ? W.slowT + dt : 0; if (W.slowT > 0.5) out = true;
      if (W.tool === 'pend') { if (!W.ret && q.vx < 0 && W.t > 0.15) W.ret = true; else if (W.ret && (q.x < W.rope.ax || q.vx > 0)) out = true; }
      if (out) { W.gone = { x: q.x, y: q.y, r: q.r, ax: W.rope ? W.rope.ax : q.x, pend: !!W.rope }; W.ball = null; W.rope = null; } }
    let still = !W.ball; if (still) for (const b of W.b) if (b.vx * b.vx + b.vy * b.vy > 0.012 || Math.abs(b.w) > 0.25) { still = false; break; }
    W.calm = still ? W.calm + dt : 0;
    return W.calm > 0.6 || W.t > K.TMAX;
  }
  function startPos(o) { if (o.tool === 'pend') { const th = Math.acos(clamp(1 - o.h / o.L, -1, 1)); return { x: o.x - o.L * Math.sin(th), y: K.AY - o.L * Math.cos(th), th }; } return { x: o.x, y: ballR(o.m) + o.h }; }
  function blocked(W, o) { const p = startPos(o), q = mkBall(p.x, p.y, o.m), t = []; for (const b of W.b) boxBall(b, q, t); return t.some(c => c.sep < -0.02); }
  function begin(W) { W.t = 0; W.hitV = null; W.hitT = null; W.vMax = 0; W.ret = false; W.calm = 0; W.slowT = 0; W.gone = null; W.moves++; for (const b of W.b) { b.vx = b.vy = b.w = 0; } W.arb = new Map(); }
  function launch(W, o) { begin(W); const p = startPos(o); W.ball = mkBall(p.x, p.y, o.m); W.tool = o.tool; W.m = o.m; W.h = o.h;
    if (o.tool === 'pend') { W.rope = { ax: o.x, ay: K.AY, L: o.L, P: 0 }; W.yref = K.AY - o.L; } else { W.rope = null; W.yref = W.ball.r; } }
  function hammer(W, b, dir, py) { begin(W); W.tool = 'hammer'; W.ball = null; W.rope = null; const J = dir * K.HAMMER; b.vx += J * b.im; b.w += b.iI * -(clamp(py - b.y, -b.rad, b.rad)) * J; }
  function runToSettle(W) { for (let i = 0, n = Math.ceil(K.TMAX / DT) + 10; i < n; i++) { step(W, DT); W.ev.length = 0; if (tick(W, DT)) break; } return W; }
  const remain = W => W.b.reduce((s, b) => s + (b.down ? 0 : 1), 0);

  // ---------- 状態 ----------
  const st = { mode: 'stage', stage: 0, tool: 'pend', m: K.M_DEF, h: K.H_DEF, L: K.L_DEF, x: K.X_DEF, dx: K.DX_DEF, dh: K.DH_DEF, phase: 'aim', W: null,
    slow: true, snd: false, btype: 'S', build: [], edit: false, best: {}, last: null, score: null, stars: 0, msg: '', lastDown: 0 };
  const cv = $('mkMain'), g = cv.getContext('2d');
  let CW = 300, CH = 200, S = 20, dpr = 1, bg = null;
  const X = x => (x - K.VX0) * S, Y = y => CH - (y - K.VY0) * S;
  const cur = () => st.mode === 'stage' ? STAGES[st.stage].b : st.build;
  const opt = () => st.tool === 'drop' ? { tool: 'drop', m: st.m, h: st.dh, x: st.dx } : { tool: 'pend', m: st.m, h: st.h, L: st.L, x: st.x };
  function reload() { st.W = newWorld(cur()); st.phase = 'aim'; st.score = null; st.stars = 0; st.last = null; FX.length = 0; shake = 0; slowUntil = 0; }
  function setMode(m) { if (st.phase === 'run') finish(); st.mode = m; st.edit = m === 'build'; reload(); say(m === 'build' ? 'つみきを置いて、自分の街を作りましょう（' + K.BUILD_MAX + 'こまで）。' : ''); ui(); }
  function setStage(i) { if (st.phase === 'run') finish(); st.stage = clamp(i | 0, 0, STAGES.length - 1); st.mode = 'stage'; st.edit = false; reload(); say(''); ui(); }
  function setTool(t) { if (st.phase === 'run') return; st.tool = t; say(''); ui(); }
  function say(s) { st.msg = s; }

  // ---------- つくってこわす ----------
  function place(type, wx) {
    if (st.build.length >= K.BUILD_MAX) { say('つみきは' + K.BUILD_MAX + 'こまでです。'); return false; }
    const d = K.TYPES[type], w = Math.round(d[0] * 2 / U), h = Math.round(d[1] * 2 / U);
    const xl = clamp(Math.round((wx - d[0]) / U), Math.round(K.BX0 / U), Math.round(K.BX1 / U) - w); let y = 0;
    for (const q of st.build) { const e = K.TYPES[q[0]], w2 = Math.round(e[0] * 2 / U), h2 = Math.round(e[1] * 2 / U); if (xl < q[1] + w2 && q[1] < xl + w) y = Math.max(y, q[2] + h2); }
    if ((y + h) * U > K.BH + 1e-9) { say('これより高くは積めません（高さ' + K.BH + 'mまで）。'); return false; }
    st.build.push([type, xl, y]); st.W = newWorld(st.build); say('つみき ' + st.build.length + '／' + K.BUILD_MAX + 'こ。'); return true;
  }

  // ---------- えんしゅつ（ほこり・星・紙ふぶき・ゆれ・スロー） ----------
  const FX = []; let shake = 0, slowUntil = 0, AC = null, lastBeep = 0;
  function beep(f, d, v) { if (!st.snd || !AC) return; const n = performance.now(); if (n - lastBeep < 45) return; lastBeep = n; try { const o = AC.createOscillator(), a = AC.createGain(); o.type = 'triangle'; o.frequency.value = f; a.gain.value = v || 0.08; a.gain.exponentialRampToValueAtTime(0.0001, AC.currentTime + d); o.connect(a); a.connect(AC.destination); o.start(); o.stop(AC.currentTime + d); } catch (e) {} }
  function puff(x, y, p, ball) {
    const n = Math.min(7, 2 + Math.floor(p * 0.8)); if (FX.length > 150) return;
    for (let i = 0; i < n; i++) { const a = Math.random() * Math.PI, v = 0.3 + Math.random() * 0.9; FX.push({ k: 0, x, y, vx: Math.cos(a) * v * (Math.random() < 0.5 ? -1 : 1), vy: Math.sin(a) * v * 0.6 + 0.2, r: 0.08 + Math.random() * 0.12, t: 0, T: 0.6 + Math.random() * 0.5 }); }
    if (ball && p > 3) for (let i = 0; i < 6; i++) { const a = Math.random() * TAU, v = 1.5 + Math.random() * 2.5; FX.push({ k: 1, x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, r: 0.07, t: 0, T: 0.35 + Math.random() * 0.25 }); }
  }
  function confetti() { for (let i = 0; i < 70; i++) FX.push({ k: 2, x: K.VX0 + Math.random() * (K.VX1 - K.VX0), y: K.VY1 + Math.random() * 3, vx: (Math.random() - 0.5) * 1.2, vy: -1.5 - Math.random() * 2, r: 0.09 + Math.random() * 0.06, t: 0, T: 4.5, c: ['#e5484d', '#2f6fed', '#16a34a', '#f59e0b', '#9333ea', '#db2777'][i % 6], s: Math.random() * TAU }); }
  function fxStep(dt) { for (let i = FX.length - 1; i >= 0; i--) { const f = FX[i]; f.t += dt; if (f.t > f.T) { FX.splice(i, 1); continue; } f.x += f.vx * dt; f.y += f.vy * dt; if (f.k === 0) { f.vx *= 0.96; f.vy *= 0.96; f.r += dt * 0.25; } else if (f.k === 1) f.vy -= 6 * dt; else if (f.k === 2) { f.vx += Math.sin(f.t * 3 + f.s) * dt; } }
    shake *= Math.pow(0.02, dt); if (shake < 0.002) shake = 0; }

  // ---------- 進行 ----------
  function fire() {
    if (st.phase === 'clear') { if (st.mode === 'stage' && st.stage < STAGES.length - 1) setStage(st.stage + 1); else { reload(); say(''); ui(); } return; }
    if (st.phase !== 'aim') return;
    if (st.edit) { if (!st.build.length) { say('まず、つみきを1こ以上置いてください。'); ui(); return; } st.edit = false; reload(); say('街ができました。道具をえらんで、こわしてみましょう。'); ui(); return; }
    if (st.tool === 'hammer') { say('ハンマーは、絵の中のつみきをタップしてたたきます。'); ui(); return; }
    const o = opt(); if (blocked(st.W, o)) { say('ボールがつみきに重なっています。場所や高さを変えてください。'); ui(); return; }
    st.lastDown = st.W.b.length - remain(st.W); launch(st.W, o); st.phase = 'run'; say(''); ui();
  }
  function hitAt(wx, wy) {
    let best = null, bd = 1e9;
    for (const b of st.W.b) { const c = Math.cos(b.a), s = Math.sin(b.a), dx = wx - b.x, dy = wy - b.y, lx = c * dx + s * dy, ly = -s * dx + c * dy;
      if (Math.abs(lx) <= b.hw + 0.14 && Math.abs(ly) <= b.hh + 0.14) { const d = dx * dx + dy * dy; if (d < bd) { bd = d; best = b; } } }
    if (!best) { say('つみきの上をタップしてください。'); ui(); return false; }
    const dir = wx <= best.x ? 1 : -1; st.lastDown = st.W.b.length - remain(st.W);
    hammer(st.W, best, dir, wy); st.phase = 'run'; FX.push({ k: 3, x: wx, y: wy, vx: 0, vy: 0, r: dir, t: 0, T: 0.35 }); puff(wx, wy, 2, false); beep(180, 0.12, 0.1); say(''); ui(); return true;
  }
  function settle() {
    const W = st.W, rem = remain(W), tot = W.b.length, got = tot - rem - st.lastDown;
    st.last = { tool: W.tool, got, vHit: W.hitV, vCalc: W.tool === 'hammer' ? null : speed(W.h), m: W.m, h: W.h };
    if (rem === 0) { st.phase = 'clear'; st.score = scoreOf(W.moves); st.stars = st.mode === 'stage' ? starsOf(W.moves, STAGES[st.stage].par) : 0;
      if (st.mode === 'stage') { const b = st.best[st.stage]; if (!b || st.score > b) st.best[st.stage] = st.score; }
      if (!RM) confetti(); beep(880, 0.25, 0.09); }
    else st.phase = 'aim';
    let s = '今回たおした数：' + got + 'こ。';
    if (W.tool !== 'hammer') s += W.hitV !== null ? '当たる直前の速さは ' + r1(W.hitV) + ' m/s でした（' + (W.tool === 'pend' ? 'いちばん下での計算は ' : '地面の高さでの計算は ') + r2(speed(W.h)) + ' m/s）。' : 'つみきに当たりませんでした。場所・高さ・ロープの長さを変えてみましょう。';
    if (rem === 0) s = '🎉 ぜんぶたおしました！ ' + W.moves + '回・' + st.score + '点' + (st.stars ? '（' + '★'.repeat(st.stars) + '）' : '') + '。' + s;
    say(s); ui();
  }
  function finish() { if (st.phase !== 'run') return; runToSettle(st.W); settle(); }

  // ---------- 絵 ----------
  const PALS = { S: ['#f59e0b', '#fb7185', '#34d399', '#60a5fa', '#a78bfa'], W: ['#60a5fa', '#34d399', '#fbbf24', '#f472b6'], P: ['#ef6b5a', '#e2574c'], C: ['#f3d08a', '#eec477'] };
  function resize() { const r = cv.getBoundingClientRect(); dpr = Math.min(2, window.devicePixelRatio || 1); CW = Math.max(200, r.width); CH = CW * (K.VY1 - K.VY0) / (K.VX1 - K.VX0); S = CW / (K.VX1 - K.VX0);
    const w = Math.round(CW * dpr), h = Math.round(CH * dpr); if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; bg = null; } }
  function rr(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  function makeBg() {
    bg = document.createElement('canvas'); bg.width = cv.width; bg.height = cv.height; const c = bg.getContext('2d'); c.setTransform(dpr, 0, 0, dpr, 0, 0);
    const gy = Y(0), sky = c.createLinearGradient(0, 0, 0, gy); sky.addColorStop(0, '#bfe3ff'); sky.addColorStop(1, '#f1f9ff'); c.fillStyle = sky; c.fillRect(0, 0, CW, gy);
    c.fillStyle = '#d5ecd4'; c.beginPath(); c.moveTo(0, gy); for (let i = 0; i <= 24; i++) { const x = i / 24 * CW; c.lineTo(x, gy - S * (0.9 + 0.5 * Math.sin(i * 0.9) + 0.3 * Math.sin(i * 2.3 + 1))); } c.lineTo(CW, gy); c.closePath(); c.fill();
    c.fillStyle = '#c3e3c8'; c.beginPath(); c.moveTo(0, gy); for (let i = 0; i <= 24; i++) { const x = i / 24 * CW; c.lineTo(x, gy - S * (0.45 + 0.3 * Math.sin(i * 1.4 + 2))); } c.lineTo(CW, gy); c.closePath(); c.fill();
    const fl = c.createLinearGradient(0, gy, 0, CH); fl.addColorStop(0, '#e9c896'); fl.addColorStop(1, '#d8b27c'); c.fillStyle = fl; c.fillRect(0, gy, CW, CH - gy);
    c.strokeStyle = 'rgba(120,80,30,.22)'; c.lineWidth = 1; for (let x = K.VX0; x < K.VX1; x += 1.5) { c.beginPath(); c.moveTo(X(x), gy); c.lineTo(X(x) - 6, CH); c.stroke(); }
    c.fillStyle = 'rgba(255,255,255,.55)'; c.fillRect(0, gy, CW, 2);
    // かんばん
    const bx = X(K.VX0 + 0.25), by = gy + 4, fs = Math.max(9, Math.min(12, S * 0.36)); c.font = '800 ' + fs + 'px ' + FONT; const t = 'だれもいない、つみきの街', tw = c.measureText(t).width;
    c.fillStyle = 'rgba(255,255,255,.85)'; rr(c, bx, by, tw + 12, fs + 5, 5); c.fill(); c.fillStyle = '#5b4525'; c.textBaseline = 'middle'; c.textAlign = 'left'; c.fillText(t, bx + 6, by + (fs + 5) / 2 + 0.5);
  }
  function drawBlock(b, hl) {
    const w = b.hw * 2 * S, h = b.hh * 2 * S, pal = PALS[b.type], col = pal[b.ci % pal.length], r = Math.min(3, w * 0.18, h * 0.3);
    g.save(); g.translate(X(b.x), Y(b.y)); g.rotate(-b.a);
    g.fillStyle = col; rr(g, -w / 2, -h / 2, w, h, r); g.fill();
    g.fillStyle = 'rgba(255,255,255,.28)'; g.fillRect(-w / 2 + r, -h / 2 + 1, w - r * 2, Math.max(1.2, h * 0.13));
    g.fillStyle = 'rgba(0,0,0,.10)'; g.fillRect(-w / 2 + r, h / 2 - Math.max(1.2, h * 0.12) - 0.5, w - r * 2, Math.max(1.2, h * 0.12));
    if (b.type === 'S' || b.type === 'W') { const n = b.type === 'S' ? 1 : 2, ww = h * 0.4; g.fillStyle = 'rgba(255,253,240,.92)'; for (let i = 0; i < n; i++) { const cx = n === 1 ? 0 : (i ? w * 0.24 : -w * 0.24); g.fillRect(cx - ww / 2, -ww / 2, ww, ww); g.fillStyle = 'rgba(0,0,0,.18)'; g.fillRect(cx - 0.5, -ww / 2, 1, ww); g.fillRect(cx - ww / 2, -0.5, ww, 1); g.fillStyle = 'rgba(255,253,240,.92)'; } }
    else if (b.type === 'P') { g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = 1; for (let i = 1; i < 6; i++) { const x = -w / 2 + i * w / 6; g.beginPath(); g.moveTo(x, -h / 2 + 1); g.lineTo(x, h / 2 - 1); g.stroke(); } }
    else { g.strokeStyle = 'rgba(130,90,30,.3)'; g.lineWidth = 1; g.beginPath(); g.moveTo(0, -h / 2 + 2); g.lineTo(0, h / 2 - 2); g.stroke(); }
    g.strokeStyle = 'rgba(40,30,20,.38)'; g.lineWidth = 1; rr(g, -w / 2, -h / 2, w, h, r); g.stroke();
    if (hl) { g.strokeStyle = 'rgba(255,255,255,' + hl + ')'; g.lineWidth = 2.5; rr(g, -w / 2 - 2, -h / 2 - 2, w + 4, h + 4, r + 2); g.stroke(); }
    g.restore();
  }
  function drawBall(x, y, r, al) { const px = X(x), py = Y(y), pr = r * S; g.save(); g.globalAlpha = al; const gr = g.createRadialGradient(px - pr * 0.35, py - pr * 0.4, pr * 0.1, px, py, pr); gr.addColorStop(0, '#9aa5b4'); gr.addColorStop(0.5, '#4b5563'); gr.addColorStop(1, '#1f2937'); g.fillStyle = gr; g.beginPath(); g.arc(px, py, pr, 0, TAU); g.fill(); g.strokeStyle = 'rgba(0,0,0,.45)'; g.lineWidth = 1; g.stroke(); g.restore(); }
  function drawCrane(tx, ty, bx, by, rope) {
    const mx = X(K.VX0 + 0.55), top = Y(K.BOOM), gy = Y(0), mw = Math.max(5, S * 0.22);
    g.fillStyle = '#f2b705'; g.fillRect(mx - mw / 2, top, mw, gy - top); g.strokeStyle = 'rgba(90,60,0,.45)'; g.lineWidth = 1;
    for (let y = top; y < gy - 2; y += mw * 1.6) { g.beginPath(); g.moveTo(mx - mw / 2, y); g.lineTo(mx + mw / 2, Math.min(gy, y + mw * 1.6)); g.stroke(); }
    g.fillStyle = '#6b7280'; g.fillRect(mx - mw * 1.4, gy - mw * 0.7, mw * 2.8, mw * 0.7);
    g.fillStyle = '#f2b705'; g.fillRect(mx - mw, top - mw * 0.7, CW - (mx - mw) - 4, mw * 0.7);
    g.fillStyle = '#374151'; for (let x = mx + mw * 2; x < CW - 8; x += mw * 2.4) g.fillRect(x, top - mw * 0.7, 1.5, mw * 0.7);
    const ax = X(tx), ay = Y(ty); g.fillStyle = '#374151'; g.fillRect(ax - mw * 0.9, top, mw * 1.8, mw * 0.55);
    g.strokeStyle = '#374151'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(ax, top + mw * 0.5); g.lineTo(ax, ay); g.stroke(); g.fillStyle = '#111827'; g.beginPath(); g.arc(ax, ay, 2.8, 0, TAU); g.fill();
    if (rope) { g.strokeStyle = '#1f2937'; g.lineWidth = 1.6; g.beginPath(); g.moveTo(ax, ay); g.lineTo(X(bx), Y(by)); g.stroke(); }
  }
  function label(t, x, y, al) { const fs = Math.max(10, Math.min(13, S * 0.4)); g.font = '800 ' + fs + 'px ' + FONT; const tw = g.measureText(t).width + 10; x = clamp(x, tw / 2 + 3, CW - tw / 2 - 3); y = clamp(y, fs, CH - fs);
    g.fillStyle = 'rgba(255,255,255,.9)'; rr(g, x - tw / 2, y - fs / 2 - 3, tw, fs + 6, 5); g.fill(); g.fillStyle = '#14181d'; g.textAlign = al || 'center'; g.textBaseline = 'middle'; g.textAlign = 'center'; g.fillText(t, x, y + 0.5); }
  function energyBar(pe, ke, e0) {
    const w = Math.min(150, CW * 0.36), h = 9, x = 8, y = 8, fs = Math.max(9, Math.min(11, S * 0.34)); if (!(e0 > 0)) return;
    g.fillStyle = 'rgba(255,255,255,.88)'; rr(g, x - 4, y - 4, w + 8, h * 2 + fs * 2 + 18, 6); g.fill(); g.font = '800 ' + fs + 'px ' + FONT; g.textAlign = 'left'; g.textBaseline = 'top';
    g.fillStyle = '#1d4fc4'; g.fillText('位置エネルギー ' + Math.round(Math.max(0, pe)) + ' J', x, y); g.fillStyle = '#dbe6fb'; g.fillRect(x, y + fs + 2, w, h); g.fillStyle = '#2f6fed'; g.fillRect(x, y + fs + 2, w * clamp(pe / e0, 0, 1), h);
    const y2 = y + fs + h + 6; g.fillStyle = '#b4540a'; g.fillText('運動エネルギー ' + Math.round(ke) + ' J', x, y2); g.fillStyle = '#fbe4cf'; g.fillRect(x, y2 + fs + 2, w, h); g.fillStyle = '#e5731a'; g.fillRect(x, y2 + fs + 2, w * clamp(ke / e0, 0, 1), h);
  }
  let cloudT = 0;
  function draw() {
    if (!bg) makeBg(); const W = st.W; g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(bg, 0, 0); g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.fillStyle = 'rgba(255,255,255,.85)'; for (let i = 0; i < 3; i++) { const cx = ((i * 4.7 + cloudT * (0.12 + i * 0.04)) % (K.VX1 - K.VX0 + 3)) + K.VX0 - 1.5, cy = 6.3 - i * 0.75; for (let j = 0; j < 4; j++) { g.beginPath(); g.arc(X(cx + j * 0.42), Y(cy + (j % 2) * 0.16), S * (0.3 + (j % 2) * 0.1), 0, TAU); g.fill(); } }
    g.save(); if (shake && !RM) g.translate((Math.random() - 0.5) * shake * S, (Math.random() - 0.5) * shake * S);
    const o = opt(), aim = st.phase === 'aim' && !st.edit, sp = aim && st.tool !== 'hammer' ? startPos(o) : null;
    // クレーン
    if (W.ball) drawCrane(W.rope ? W.rope.ax : W.ball.x, W.rope ? K.AY : K.BOOM - 0.25, W.ball.x, W.ball.y, !!W.rope);
    else if (sp) drawCrane(o.x, st.tool === 'pend' ? K.AY : Math.min(K.BOOM - 0.25, sp.y + o.m * 0 + ballR(o.m) + 0.15), sp.x, sp.y, true);
    else drawCrane(st.tool === 'drop' ? st.dx : st.x, K.AY, 0, 0, false);
    // つくるモードのわく
    if (st.edit) { g.strokeStyle = 'rgba(47,111,237,.6)'; g.setLineDash([5, 4]); g.lineWidth = 1.5; g.strokeRect(X(K.BX0), Y(K.BH), (K.BX1 - K.BX0) * S, K.BH * S); g.setLineDash([]); if (!st.build.length) label('このわくの中をタップ', X((K.BX0 + K.BX1) / 2), Y(K.BH / 2)); }
    // ねらいの線
    if (sp && st.tool === 'pend') { g.strokeStyle = 'rgba(31,41,55,.45)'; g.setLineDash([3, 4]); g.lineWidth = 1.5; g.beginPath(); for (let i = 0; i <= 28; i++) { const a = sp.th - (2 * sp.th) * i / 28, x = o.x - o.L * Math.sin(a), y = K.AY - o.L * Math.cos(a); if (i) g.lineTo(X(x), Y(y)); else g.moveTo(X(x), Y(y)); } g.stroke(); g.setLineDash([]);
      g.strokeStyle = '#16a34a'; g.lineWidth = 2; g.beginPath(); g.moveTo(X(sp.x), Y(sp.y)); g.lineTo(X(sp.x), Y(K.AY - o.L)); g.stroke(); g.setLineDash([2, 3]); g.lineWidth = 1; g.beginPath(); g.moveTo(X(sp.x), Y(K.AY - o.L)); g.lineTo(X(o.x), Y(K.AY - o.L)); g.stroke(); g.setLineDash([]); }
    if (sp && st.tool === 'drop') { g.strokeStyle = '#16a34a'; g.setLineDash([3, 4]); g.lineWidth = 1.5; g.beginPath(); g.moveTo(X(sp.x), Y(sp.y)); g.lineTo(X(sp.x), Y(0)); g.stroke(); g.setLineDash([]); }
    // つみき
    const rem = remain(W), pulse = aim && rem > 0 && rem <= 6 && W.moves > 0 ? 0.55 + 0.4 * Math.sin(cloudT * 5) : 0;
    for (const b of W.b) drawBlock(b, !b.down && pulse ? pulse : 0);
    // ボール
    if (W.ball) drawBall(W.ball.x, W.ball.y, W.ball.r, 1);
    else if (sp) { drawBall(sp.x, sp.y, ballR(o.m), 1); g.strokeStyle = 'rgba(47,111,237,.75)'; g.lineWidth = 2; g.setLineDash([4, 3]); g.beginPath(); g.arc(X(sp.x), Y(sp.y), ballR(o.m) * S + 5 + 1.5 * Math.sin(cloudT * 4), 0, TAU); g.stroke(); g.setLineDash([]); }
    if (W.gone && W.gone.a > 0) drawBall(W.gone.x, W.gone.y, W.gone.r, W.gone.a);
    // えんしゅつ
    for (const f of FX) { const al = 1 - f.t / f.T;
      if (f.k === 0) { g.fillStyle = 'rgba(214,196,160,' + (al * 0.6).toFixed(3) + ')'; g.beginPath(); g.arc(X(f.x), Y(f.y), f.r * S, 0, TAU); g.fill(); }
      else if (f.k === 1) { g.fillStyle = 'rgba(250,204,21,' + al.toFixed(3) + ')'; g.beginPath(); g.arc(X(f.x), Y(f.y), Math.max(1.2, f.r * S * al), 0, TAU); g.fill(); }
      else if (f.k === 2) { g.save(); g.translate(X(f.x), Y(f.y)); g.rotate(f.t * 4 + f.s); g.fillStyle = f.c; g.globalAlpha = Math.min(1, al * 3); g.fillRect(-f.r * S, -f.r * S * 0.5, f.r * S * 2, f.r * S); g.restore(); }
      else { g.save(); g.translate(X(f.x) - f.r * S * 0.5, Y(f.y) - S * 0.35); g.rotate(f.r * (-1.1 + 1.3 * Math.min(1, f.t / 0.14))); g.font = Math.round(Math.max(18, S * 0.9)) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.globalAlpha = Math.min(1, al * 2.5); if (f.r < 0) g.scale(-1, 1); g.fillText('🔨', 0, 0); g.restore(); } }
    g.restore();
    // 文字
    if (sp && st.tool === 'pend') { label('h ' + r1(o.h) + 'm', X(sp.x) + 26, Y((sp.y + K.AY - o.L) / 2)); label('いちばん下で ' + r1(speed(o.h)) + ' m/s', X(o.x), Y(K.AY - o.L) + ballR(o.m) * S + 14); }
    if (sp && st.tool === 'drop') label('h ' + r1(o.h) + 'm → ' + r1(speed(o.h)) + ' m/s', X(sp.x), Y(sp.y) - ballR(o.m) * S - 14);
    if (aim && st.tool === 'hammer') label('🔨 たたきたい つみきをタップ', CW / 2, 16);
    if (W.ball && W.tool !== 'hammer') { const q = W.ball; energyBar(q.m * G * (q.y - W.yref), 0.5 * q.m * (q.vx * q.vx + q.vy * q.vy), energy(W.m, W.h)); }
    else if (sp) energyBar(energy(o.m, o.h), 0, energy(o.m, o.h));
    if (st.phase === 'run' && performance.now() < slowUntil) label('🐢 スロー', CW - 44, 16);
    if (st.phase === 'clear') { const fs = Math.max(16, Math.min(30, S * 0.95)); g.font = '900 ' + fs + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; const t = 'ぜんぶたおした！', tw = g.measureText(t).width + 28; g.fillStyle = 'rgba(255,255,255,.92)'; rr(g, CW / 2 - tw / 2, CH * 0.34 - fs, tw, fs * 2.9, 12); g.fill(); g.fillStyle = '#e5731a'; g.fillText(t, CW / 2, CH * 0.34 - fs * 0.15); g.fillStyle = '#14181d'; g.font = '800 ' + Math.round(fs * 0.6) + 'px ' + FONT; g.fillText(st.W.moves + '回・' + st.score + '点 ' + '★'.repeat(st.stars), CW / 2, CH * 0.34 + fs * 1.05); }
  }

  // ---------- 画面の部品 ----------
  function rng(el, min, max, v) { el.min = min; el.max = max; el.value = v; }
  function ui() {
    const W = st.W, run = st.phase === 'run', pend = st.tool === 'pend', drop = st.tool === 'drop', ham = st.tool === 'hammer';
    $('mkMode0').classList.toggle('on', st.mode === 'stage'); $('mkMode1').classList.toggle('on', st.mode === 'build'); $('mkMode0').setAttribute('aria-pressed', st.mode === 'stage'); $('mkMode1').setAttribute('aria-pressed', st.mode === 'build');
    $('mkStages').hidden = st.mode !== 'stage'; $('mkBuild').hidden = st.mode !== 'build';
    for (const el of $('mkStages').querySelectorAll('button')) { const on = +el.dataset.i === st.stage; el.classList.toggle('on', on); el.setAttribute('aria-pressed', on); el.textContent = (+el.dataset.i + 1) + ' ' + STAGES[+el.dataset.i].name + (st.best[el.dataset.i] ? ' ✓' : ''); }
    for (const el of $('mkPal').querySelectorAll('button')) { el.classList.toggle('on', el.dataset.t === st.btype); el.disabled = !st.edit; }
    $('mkUndo').disabled = $('mkClear').disabled = !st.edit || !st.build.length; $('mkSample').disabled = !st.edit; $('mkEdit').hidden = st.edit; $('mkEdit').disabled = run;
    for (const el of $('mkTools').querySelectorAll('button')) { const on = el.dataset.t === st.tool; el.classList.toggle('on', on); el.setAttribute('aria-pressed', on); el.disabled = run; }
    const hm = hMax(st.L, st.x); if (st.h > hm) st.h = hm; if (st.h < K.H_MIN) st.h = K.H_MIN;
    $('lM').hidden = ham; $('lH').hidden = ham; $('lL').hidden = !pend; $('lX').hidden = ham;
    rng($('sM'), K.M_MIN, K.M_MAX, st.m); $('oM').textContent = st.m + ' kg';
    if (drop) { rng($('sH'), K.DH_MIN, K.DH_MAX, st.dh); $('oH').textContent = r1(st.dh) + ' m'; $('tH').textContent = '落とす高さ h'; rng($('sX'), K.DX_MIN, K.DX_MAX, st.dx); $('oX').textContent = r1(st.dx) + ' m'; $('tX').textContent = '落とす場所'; }
    else { rng($('sH'), K.H_MIN, hm, st.h); $('oH').textContent = r1(st.h) + ' m'; $('tH').textContent = '引く高さ h'; rng($('sX'), K.X_MIN, K.X_MAX, st.x); $('oX').textContent = r1(st.x) + ' m'; $('tX').textContent = 'クレーンの位置'; }
    rng($('sL'), K.L_MIN, K.L_MAX, st.L); $('oL').textContent = r1(st.L) + ' m';
    for (const id of ['sM', 'sH', 'sL', 'sX']) $(id).disabled = run;
    const o = opt();
    $('mkInfo').textContent = ham ? 'ハンマーの強さは、いつも同じです（設定）。下の柱をたたくと、上のつみきもいっしょにくずれます。1回たたくと、1回と数えます。'
      : '位置エネルギー m×g×h ＝ ' + o.m + '×' + G + '×' + r1(o.h) + ' ＝ ' + Math.round(energy(o.m, o.h)) + ' J　→　' + (pend ? 'いちばん下' : '地面の高さ') + 'での速さ √(2gh) ＝ ' + r2(speed(o.h)) + ' m/s（時速 約' + Math.round(speed(o.h) * 3.6) + ' km）。速さは、重さを変えても同じです。';
    const go = $('mkGo'); go.disabled = run;
    go.textContent = st.phase === 'clear' ? (st.mode === 'stage' && st.stage < STAGES.length - 1 ? '▶ つぎのステージへ' : '↺ もう一度あそぶ') : st.edit ? '▶ この街をこわす' : ham ? '🔨 つみきをタップ' : pend ? '▶ はなす（鉄球をふる）' : '▶ はなす（ボールを落とす）';
    $('mkSlow').textContent = st.slow ? '🐢 スロー：オン' : '🐢 スロー：オフ'; $('mkSlow').setAttribute('aria-pressed', st.slow);
    $('mkSnd').textContent = st.snd ? '🔊 音：オン' : '🔇 音：オフ'; $('mkSnd').setAttribute('aria-pressed', st.snd);
    const rem = remain(W), tot = W.b.length;
    $('rRemain').textContent = tot ? rem + '／' + tot : '–'; $('rMoves').textContent = W.moves + '回'; $('rScore').textContent = st.score !== null ? st.score + '点' : '–';
    $('rStar').textContent = st.stars ? '★'.repeat(st.stars) + '☆'.repeat(3 - st.stars) : st.mode === 'stage' ? STAGES[st.stage].par + '回で★3' : '–'; $('rStar').style.fontSize = st.stars ? '' : '12px'; $('rStar').style.lineHeight = st.stars ? '' : '2';
    $('mkStat').textContent = st.msg || (run ? 'くずれています…（止まるまで、少し待ってください）' : st.edit ? 'つみきを置いて、自分の街を作りましょう（' + K.BUILD_MAX + 'こまで）。'
      : 'だれもいない、つみきの街です。のこり ' + rem + 'こ。' + (ham ? 'たたきたいつみきを、タップしてください。' : '「はなす」をおすと、ボールが動きます。'));
  }
  function buildStages() { STAGES.forEach((s, i) => { const b = document.createElement('button'); b.type = 'button'; b.dataset.i = i; b.addEventListener('click', () => setStage(i)); $('mkStages').appendChild(b); }); }

  // ---------- 入力 ----------
  const wpos = e => { const r = cv.getBoundingClientRect(); return { x: K.VX0 + (e.clientX - r.left) / S, y: K.VY0 + (CH - (e.clientY - r.top)) / S }; };
  function nearBall(p) { if (st.phase !== 'aim' || st.edit || st.tool === 'hammer') return false; const o = opt(), s = startPos(o); return Math.hypot(p.x - s.x, p.y - s.y) < ballR(o.m) + Math.max(0.45, 22 / S); }
  let drag = false;
  function dragTo(p) {
    if (st.tool === 'pend') { const th = clamp(Math.atan2(st.x - p.x, K.AY - p.y), 0, Math.PI / 2); st.h = clamp(Math.round(st.L * (1 - Math.cos(th)) * 10) / 10, K.H_MIN, hMax(st.L, st.x)); }
    else { st.dx = clamp(Math.round(p.x * 10) / 10, K.DX_MIN, K.DX_MAX); st.dh = clamp(Math.round((p.y - ballR(st.m)) * 10) / 10, K.DH_MIN, K.DH_MAX); }
    ui();
  }
  cv.addEventListener('touchstart', e => { const t = e.touches[0]; if (t && nearBall(wpos(t))) e.preventDefault(); }, { passive: false });
  cv.addEventListener('pointerdown', e => { const p = wpos(e);
    if (st.phase !== 'aim') return;
    if (st.edit) { place(st.btype, p.x); ui(); return; }
    if (st.tool === 'hammer') { hitAt(p.x, p.y); return; }
    if (nearBall(p)) { drag = true; try { cv.setPointerCapture(e.pointerId); } catch (err) {} e.preventDefault(); } });
  cv.addEventListener('pointermove', e => { if (drag) dragTo(wpos(e)); });
  const endDrag = () => { drag = false; }; cv.addEventListener('pointerup', endDrag); cv.addEventListener('pointercancel', endDrag);
  $('mkMode0').addEventListener('click', () => setMode('stage')); $('mkMode1').addEventListener('click', () => setMode('build'));
  for (const el of $('mkTools').querySelectorAll('button')) el.addEventListener('click', () => setTool(el.dataset.t));
  for (const el of $('mkPal').querySelectorAll('button')) el.addEventListener('click', () => { st.btype = el.dataset.t; ui(); });
  $('sM').addEventListener('input', e => { st.m = +e.target.value; ui(); });
  $('sH').addEventListener('input', e => { if (st.tool === 'drop') st.dh = +e.target.value; else st.h = +e.target.value; ui(); });
  $('sL').addEventListener('input', e => { st.L = +e.target.value; ui(); });
  $('sX').addEventListener('input', e => { if (st.tool === 'drop') st.dx = +e.target.value; else st.x = +e.target.value; ui(); });
  $('mkGo').addEventListener('click', fire);
  $('mkReset').addEventListener('click', () => { reload(); if (st.mode === 'build' && !st.build.length) st.edit = true; say('はじめの形にもどしました。'); ui(); });
  $('mkSlow').addEventListener('click', () => { st.slow = !st.slow; ui(); });
  $('mkSnd').addEventListener('click', () => { st.snd = !st.snd; if (st.snd && !AC) { try { AC = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { st.snd = false; } } if (AC && AC.state === 'suspended') AC.resume(); ui(); beep(520, 0.1); });
  $('mkUndo').addEventListener('click', () => { st.build.pop(); st.W = newWorld(st.build); say('1つもどしました。'); ui(); });
  $('mkClear').addEventListener('click', () => { st.build = []; st.W = newWorld(st.build); say('ぜんぶ消しました。'); ui(); });
  $('mkSample').addEventListener('click', () => { st.build = SAMPLE.map(q => q.slice()); st.W = newWorld(st.build); say('おてほんを置きました。つみきを足したり、もどしたりできます。'); ui(); });
  $('mkEdit').addEventListener('click', () => { if (st.phase === 'run') return; st.edit = true; reload(); say('街をつくり直せます。'); ui(); });

  // ---------- シェア ----------
  const shareText = () => { const nm = st.mode === 'stage' ? 'ステージ「' + STAGES[st.stage].name + '」' : '自分で作った街'; return st.phase === 'clear' ? 'つみきの街の' + nm + 'を、' + st.W.moves + '回でぜんぶたおした！（' + st.score + '点）｜つみきの街をこわせ' : 'だれもいない、つみきの街を、鉄球のふりこでくずす物理ゲーム。速さは v=√(2gh)｜つみきの街をこわせ'; };
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- ループ ----------
  let last = 0, acc = 0, raf = 0;
  function frame(ts) {
    const real = Math.min(0.05, (ts - last) / 1000 || 0); last = ts; if (!RM) cloudT += real;
    if (st.phase === 'run') { const W = st.W, sc = performance.now() < slowUntil ? 0.22 : 1; acc += real * sc; let done = false, hadHit = W.hitT !== null;
      while (acc >= DT && !done) { acc -= DT; step(W, DT); done = tick(W, DT); }
      for (const e of W.ev) { puff(e.x, e.y, e.p, e.ball); if (!RM) shake = Math.min(0.16, shake + e.p * (e.ball ? 0.006 : 0.0015)); beep(e.ball ? 110 : 160 + Math.random() * 80, 0.09, Math.min(0.12, 0.02 + e.p * 0.01)); } W.ev.length = 0;
      if (!hadHit && W.hitT !== null && st.slow && !RM && W.hitV > 2) slowUntil = performance.now() + 800;
      if (W.gone && W.gone.a === undefined) W.gone.a = 1;
      $('rRemain').textContent = remain(W) + '／' + W.b.length;
      if (done) { acc = 0; settle(); } }
    const gn = st.W.gone; if (gn && gn.a > 0) { gn.a = Math.max(0, gn.a - real * 2.5); gn.y += real * 3; }
    fxStep(real); draw(); raf = requestAnimationFrame(frame);
  }
  buildStages(); reload(); resize(); ui(); draw();
  window.addEventListener('resize', () => { resize(); draw(); });
  if (window.ResizeObserver) new ResizeObserver(() => { resize(); }).observe(cv);
  document.addEventListener('visibilitychange', () => { if (document.hidden) { cancelAnimationFrame(raf); raf = 0; } else if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } });
  raf = requestAnimationFrame(frame);

  // ---------- テスト用 ----------
  window.__t = {
    K, STAGES, speed, energy, ballR, scoreOf, starsOf, hMax,
    // 1回ふって（または落として）、止まるまで計算する。画面の街は変えない。o: {stage, blocks, tool, m, h, L, x}
    swing(o) { o = Object.assign({ tool: 'pend', m: st.m, h: st.h, L: st.L, x: st.x }, o || {}); if (o.tool === 'drop' && (!('x' in (arguments[0] || {})))) o.x = st.dx;
      const W = newWorld(o.blocks || STAGES[o.stage === undefined ? st.stage : o.stage].b); if (blocked(W, o)) return { error: 'blocked' }; launch(W, o); runToSettle(W);
      return { total: W.b.length, remain: remain(W), down: W.b.length - remain(W), vHit: W.hitV, vMax: W.vMax, vTheory: speed(o.h), t: +W.t.toFixed(2) }; },
    // つみきなしで、ふりこをいちばん下まで動かして、速さをたしかめる
    pendulum(o) { o = Object.assign({ tool: 'pend', m: 8, h: 2, L: 4.5, x: 4.2 }, o || {}); const W = newWorld([]); launch(W, o); let v = 0; for (let i = 0; i < 2000 && W.ball.x < o.x; i++) { step(W, DT); v = Math.hypot(W.ball.vx, W.ball.vy); }
      return { vSim: v, vTheory: speed(o.h), err: v / speed(o.h) - 1 }; },
    // 何もしないで置いておいたとき、自分でくずれないか
    rest(o) { const W = newWorld((o && o.blocks) || STAGES[(o && o.stage) || 0].b); for (let i = 0; i < 600; i++) { step(W, DT); tick(W, DT); } return { down: W.b.length - remain(W), maxMove: Math.max(...W.b.map(b => Math.hypot(b.x - b.x0, b.y - b.y0))) }; },
    set(o) { if (st.phase === 'run') finish(); for (const k of ['m', 'h', 'L', 'x', 'dx', 'dh', 'slow']) if (k in o) st[k] = o[k]; if (o.tool) st.tool = o.tool; ui(); return this.s; },
    stage(i) { setStage(i); return this.s; }, mode(m) { setMode(m); return this.s; },
    fire() { fire(); return this.s; }, finish() { finish(); return this.s; }, reset() { $('mkReset').click(); return this.s; },
    hammer(i, dir) { if (st.phase !== 'aim' || st.edit) return null; const b = st.W.b[i]; return hitAt(b.x + (dir < 0 ? 0.05 : -0.05), b.y); },
    place(type, x) { const ok = st.edit && place(type, x); ui(); return ok; },
    get s() { const W = st.W; return { mode: st.mode, stage: st.stage, tool: st.tool, phase: st.phase, edit: st.edit, m: st.m, h: st.h, L: st.L, x: st.x, dx: st.dx, dh: st.dh, total: W.b.length, remain: remain(W), moves: W.moves, score: st.score, stars: st.stars, build: st.build.length, fx: FX.length, msg: $('mkStat').textContent, info: $('mkInfo').textContent, go: $('mkGo').textContent, share: shareText(), CW: Math.round(CW), CH: Math.round(CH), running: !!raf, reducedMotion: RM }; },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    og_t = OG_T.replace("\n", "｜")
    ld_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": url, "description": DESC,
              "applicationCategory": "GameApplication", "operatingSystem": "Any", "inLanguage": "ja", "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}}
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "ホーム", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": NAME, "item": url}]}
    ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a_}} for q, a_ in FAQ]}
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a_}</dd>" for q, a_ in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    js = (JS.replace("__CONST__", json.dumps(K, ensure_ascii=False)).replace("__STAGES__", json.dumps(STAGES, ensure_ascii=False))
          .replace("__SAMPLE__", json.dumps(SAMPLE)))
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
{STAGE.replace('__ASPECT__', f"{(K['VX1'] - K['VX0']) * 100:.0f}/{(K['VY1'] - K['VY0']) * 100:.0f}")}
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
    <p class="lead">{esc(LEAD)}</p>
    <p class="mk-note" style="font-weight:400">{esc(NOTE)}</p>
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
    for i, s_ in enumerate(STAGES):
        print(f"  ステージ{i + 1} {s_['name']}: つみき{len(s_['b'])}こ・★3は{s_['par']}回まで")
    print(f"  v(2m)={v_of(2):.3f} m/s / OpenStaxの例 L=1m・30度: {v_of(1 - math.cos(math.radians(30))):.3f} m/s")
