# -*- coding: utf-8 -*-
"""地球が10倍の大きさになったらシミュレーター（2026-12-07・リクエスト「地球が10倍の大きさになったら」）
   sims/chikyu-10bai/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_chikyu_10bai.py
   ① 倍率スライダーで地球をふくらませ、月・火星・土星・木星とくらべる ② 地上（ジャンプ・犬・木・ボール投げ）
   ③ 体重計 ④ ロケットは飛び出せる？ ⑤ 地平線と空気の層。中身のつまり方は A（同じ岩のまま）/ B（重さはそのまま）。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "chikyu-10bai"
NAME = "地球が10倍の大きさになったらシミュレーター"
CAT = "ふしぎ・現象"
TITLE = "地球が10倍の大きさになったらどうなる？シミュレーター｜重力・体重・ジャンプ・地平線・ロケット｜シミュラボ"
DESC = ("地球の大きさを0.1倍〜10倍に変えて、月・火星・土星・木星とくらべながら、重力・体重・ジャンプの高さ・ボールのとぶ距離・"
        "地平線までの距離・ロケットが飛び出せるかを、アニメーションで確かめるシミュレーター。「同じ岩のまま大きくなる」と「重さはそのまま」の2通りで計算します。")
OG_T = "地球が10倍の大きさになったら\nどうなる？"
OG_D = "地球をふくらませると、体重計の数字は？ジャンプの高さは？ロケットは飛び出せる？ 月・火星・土星・木星とくらべながら見られます。"
H1 = "地球が10倍の大きさに<br>なったらシミュレーター"
LEAD = ("スライダーで地球を大きくしたり小さくしたりしてみましょう。宇宙から見た大きさを月・火星・土星・木星とくらべられます。"
        "地上では、ジャンプの高さ、ボールのとぶ距離、体重計の数字、地平線までの遠さ、ロケットが宇宙へ飛び出せるかが、どう変わるかを見られます。")
NOTE = ("💌 このシミュレーターは、リクエスト「地球が10倍の大きさになったら」から作りました。"
        "数字は NASA の資料の値と、重力の式で計算しています。地球の中身がどうつまっているかで答えが変わるので、2通り（A・B）えらべます。")

# ---------- 定数（JS と同じ値。出どころは「参考にした資料」） ----------
D_E = 12756.0       # 地球の直径 km（NASA Planetary Fact Sheet）
R_M = 6371.0        # 地球の平均半径 km（NASA Earth Fact Sheet: Volumetric mean radius 6371.000）
M_E = 5.9722e24     # 地球の質量 kg（NASA Earth Fact Sheet）
M_J = 1898e24       # 木星の質量 kg（NASA Planetary Fact Sheet）
G_E = 9.820         # 地球の表面の重力 m/s²（NASA Earth Fact Sheet: Surface gravity (mean)）
V_E = 11.186        # 地球の脱出速度 km/s（NASA Earth Fact Sheet）
RHO = 5513.0        # 地球の平均密度 kg/m³（NASA Earth Fact Sheet）
H_E = 8.5           # 大気のスケールハイト km（NASA Earth Fact Sheet）
EYE = 1.5           # 目の高さ m（このページで決めためやす）
BODIES = [  # key, 名前, 直径km, 重力m/s², 脱出速度km/s（NASA Planetary Fact Sheet）
    ("moon", "月", 3475, 1.6, 2.4), ("mercury", "水星", 4879, 3.7, 4.3), ("mars", "火星", 6792, 3.7, 5.0),
    ("venus", "金星", 12104, 8.9, 10.4), ("earth", "地球", 12756, 9.8, 11.2), ("neptune", "海王星", 49528, 11.0, 23.5),
    ("uranus", "天王星", 51118, 8.7, 21.3), ("saturn", "土星", 120536, 9.0, 35.5), ("jupiter", "木星", 142984, 23.1, 59.5),
]
BD = {b[0]: b for b in BODIES}
KS = [0.1, 0.5, 1, 2, 5, 10]


def calc(k, mode, w=30.0, jump=0.30, ball=20.0):
    gR = k if mode == "A" else 1 / k ** 2
    mR = k ** 3 if mode == "A" else 1.0
    R = R_M * k
    vesc = V_E * math.sqrt(mR / k)
    return dict(D=D_E * k, R=R, mR=mR, g=G_E * gR, gR=gR, rho=RHO * mR / k ** 3, w=w * gR, jump=jump / gR,
                ball=ball / gR, vesc=vesc, hor=math.sqrt(2 * R * EYE / 1000 + (EYE / 1000) ** 2), sh=H_E / gR,
                esc=vesc <= V_E * (1 + 1e-9), rmax=None if vesc <= V_E * (1 + 1e-9) else R * V_E ** 2 / (vesc ** 2 - V_E ** 2))


def nf(v, dg=0):
    s = f"{v:,.{dg}f}"
    if dg and "." in s: s = s.rstrip("0").rstrip(".")
    return s


def fm(m):
    if m < 1: return f"{nf(m * 100, 1 if m < 0.1 else 0)}cm"
    if m < 1000: return f"{nf(m, 1 if m < 10 else 0)}m"
    return f"{nf(m / 1000, 1 if m < 1e4 else 0)}km"


def fkm(km):
    if km < 1: return f"{nf(km * 1000)}m"
    if km < 10: return f"{nf(km, 1)}km"
    return f"{nf(km)}km"


def bai(v):
    if v >= 100: return f"{nf(v)}倍"
    if v >= 10: return f"{nf(v, 1)}倍"
    if v >= 0.995: return f"{nf(v, 2)}倍"
    iv = 1 / v
    return f"{nf(iv, 1 if iv < 10 else 0)}分の1"


def ktxt(k): return f"{nf(k, 1)}倍"


def table(mode):
    rows = ""
    for k in KS:
        c = calc(k, mode)
        rk = "飛び出せる" if c["esc"] else f"高さ約{fkm(c['rmax'])}で もどる"
        rows += (f"<tr><td><b>{ktxt(k)}</b></td><td>{fkm(c['D'])}</td><td>{bai(c['mR'])}</td><td>{nf(c['g'], 2 if c['g'] < 10 else 1)}m/s²<br>（{bai(c['gR'])}）</td>"
                 f"<td>{nf(c['w'], 1)}kg</td><td>{fm(c['jump'])}</td><td>秒速{nf(c['vesc'], 1)}km</td><td>{rk}</td><td>約{fkm(c['hor'])}</td></tr>")
    return ('<div class="tbl-scroll ck-tbl"><table><thead><tr><th>大きさ</th><th>直径</th><th>重さ（質量）</th><th>表面の重力</th><th>体重計<br>（地球で30kg）</th>'
            '<th>ジャンプ<br>（地球で30cm）</th><th>脱出速度</th><th>秒速11.2kmのロケット</th><th>地平線まで</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def body_table():
    rows = ""
    for key, n, d, g, v in BODIES:
        rows += f"<tr><td><b>{n}</b></td><td>{nf(d)}km</td><td>{nf(d / D_E, 2)}倍</td><td>{g}m/s²</td><td>秒速{v}km</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>天体</th><th>直径</th><th>地球の何倍</th><th>表面の重力</th><th>脱出速度</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


A10, B10, A2, B2, E1 = calc(10, "A"), calc(10, "B"), calc(2, "A"), calc(2, "B"), calc(1, "A")
K_JUP, K_SAT = BD["jupiter"][2] / D_E, BD["saturn"][2] / D_E
MJ10 = M_E * 1000 / M_J

FAQ = [
    ("地球が10倍の大きさになったら、重力はどうなりますか？",
     f"中身のつまり方で変わります。同じ岩のまま10倍になると（A）、重さ（質量）は1000倍になり、表面の重力は10倍（約{nf(A10['g'], 0)}m/s²）になります。"
     f"重さはそのままで10倍にふくらむと（B）、表面の重力は100分の1（約{nf(B10['g'], 3)}m/s²）になります。"),
    ("10倍の地球で体重計にのると、何kgになりますか？",
     f"地球で30kgの人なら、Aでは約{nf(A10['w'])}kg、Bでは約{nf(B10['w'], 1)}kgをさします。体の重さ（質量）は変わりませんが、引っぱる力が変わるので、体重計の数字が変わります。"),
    ("10倍の地球は、どの惑星と同じくらいの大きさですか？",
     f"直径は約{fkm(A10['D'])}で、土星（{nf(BD['saturn'][2])}km、地球の約{K_SAT:.1f}倍）より少し大きく、木星（{nf(BD['jupiter'][2])}km、地球の約{K_JUP:.1f}倍）より少し小さい大きさです。"),
    ("木星は地球の約11倍も大きいのに、重力はなぜ約2.4倍なのですか？",
     f"木星は、おもに水素とヘリウムのガスでできていて、平均の密度が地球の約4分の1（1326kg/m³）しかないからです。"
     f"もし地球が同じ岩のまま10倍になったら（A）、重さは木星の約{MJ10:.1f}倍、重力は地球の10倍になります。"),
    ("大きい地球から、ロケットは宇宙へ飛び出せますか？",
     f"星から飛び出すには「脱出速度」以上の速さが必要です。地球は秒速{V_E}kmです。Aで2倍の地球では秒速{nf(A2['vesc'], 1)}km、10倍では秒速{nf(A10['vesc'], 1)}kmが必要になり、"
     f"いまの地球から飛び出せる速さ（秒速{V_E}km）で打ち上げても、もどってきてしまいます。Bでは脱出速度が小さくなるので、飛び出しやすくなります。"),
    ("地球が大きくなると、地平線は遠くなりますか？",
     f"はい。目の高さ1.5mから見た地平線までの距離は、いまの地球で約{fkm(E1['hor'])}、10倍の地球で約{fkm(A10['hor'])}です。地球の半径が10倍になると、地平線までの距離は約3.2倍（10の平方根）になります。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "地球や惑星の大きさ・重さ・重力・脱出速度は NASA の資料の値を使い、重力の式で計算しています。"
     "ただし、自転の速さや形、温度、空気の量は変えていません。本当に地球が大きくなったら、中が自分の重さでぎゅっとつまったり、空気や海の量も変わったりするので、ここでの数字は「中身のつまり方を決めたときの計算」です。"),
]
REL = [("solar-system", "🪐", "太陽系シミュレーター"), ("gravity", "🌌", "重力シミュレーター"),
       ("houbutsu-undou", "⚾", "放物運動のシミュレーター"), ("taiyou-made-iku", "☀️", "太陽まで行ってみるシミュレーター"),
       ("tsuki-kyori-3d", "🌕", "地球と月の本当の距離 3D")]

QUIZ = [
    ("問1　同じ岩のまま、地球が2倍の大きさになったら、重さ（質量）は何倍？",
     "<b>8倍</b>。たて・よこ・高さがそれぞれ2倍になるので、体積は2×2×2＝8倍。同じ岩なら重さも8倍です。"),
    ("問2　そのとき、表面の重力は何倍？",
     "<b>2倍</b>。重力は「重さ ÷ 半径の2乗」に比例するので、8 ÷（2×2）＝2倍です。"),
    ("問3　重さはそのままで、地球が2倍の大きさにふくらんだら、表面の重力は？",
     "<b>4分の1</b>。重さは同じで、中心からの距離（半径）が2倍になるので、1 ÷（2×2）＝4分の1です。"),
    ("問4　10倍の地球は、土星と木星のどちらに近い大きさ？",
     f"<b>どちらとも近い</b>。直径は地球の10倍で、土星（約{K_SAT:.1f}倍）より少し大きく、木星（約{K_JUP:.1f}倍）より少し小さい大きさです。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ</h2>
<p>地球の直径（{nf(D_E)}km）を、スライダーで0.1倍から10倍まで変えます。大きくなった地球で、表面の重力、体重計の数字、ジャンプの高さ、ボールのとぶ距離、宇宙へ飛び出すのに必要な速さ（脱出速度）、地平線までの距離が、どう変わるかを計算しています。</p>
<p>ここで大事なのは、<b>大きくなった地球の中身が、どうつまっているか</b>です。中身しだいで、答えがまったくちがいます。そこで2通りをえらべるようにしました。</p>
<ul>
<li><b>A　同じ岩のまま大きくなる</b>（密度はそのまま）：たて・よこ・高さがそれぞれ○倍になるので、体積も重さ（質量）も○×○×○倍になります。表面の重力は「重さ ÷ 半径の2乗」に比例するので、<b>○倍</b>になります。</li>
<li><b>B　重さはそのままでふくらむ</b>（中身がスカスカになる）：重さは同じで、中心からの距離（半径）だけが○倍になるので、表面の重力は<b>○×○分の1</b>になります。</li>
</ul>

<h2>使っている式</h2>
<ul>
<li><b>表面の重力</b> ＝ 地球の重力（{G_E:.3f}m/s²）× 重さの倍率 ÷（大きさの倍率）²</li>
<li><b>体重計の数字</b> ＝ 地球での体重 × 重力の倍率（体の重さ＝質量は変わりません。体重計は「引っぱられる力」をはかっています）</li>
<li><b>ジャンプの高さ・ボールのとぶ距離</b> ＝ 地球での値 ÷ 重力の倍率（同じ速さでとび上がる・投げるとしたとき。空気のじゃまは入れていません）</li>
<li><b>脱出速度</b> ＝ 地球の脱出速度（秒速{V_E}km）×（重さの倍率 ÷ 大きさの倍率）の平方根</li>
<li><b>地平線までの距離</b> ＝（2 × 半径 × 目の高さ ＋ 目の高さ²）の平方根。三平方の定理から出る式で、目の高さは1.5m（めやす）にしています。</li>
<li><b>空気の層の高さのめやす</b>：地球の大気は、高さが約{H_E}km上がるごとに、空気のこさが約0.37倍（e分の1。e は約2.72）になります（スケールハイト）。この高さは重力に反比例するので、地球の値 ÷ 重力の倍率 で計算しています。</li>
</ul>

<h2>A　同じ岩のまま大きくなったら</h2>
{table("A")}
<p>Aでは、大きくなるほど重力が強くなります。10倍の地球では重力が10倍、体重計の数字も10倍です。体がとても重く感じて、立っているだけでも大変です。ジャンプは10分の1の高さしか上がれません。脱出速度は秒速{nf(A10['vesc'], 1)}kmになり、いまのロケットではとても飛び出せません。重さは地球の1000倍で、木星の約{MJ10:.1f}倍にもなります。</p>

<h2>B　重さはそのままでふくらんだら</h2>
{table("B")}
<p>Bでは、大きくなるほど重力が弱くなります。10倍の地球では重力が100分の1。地球で30cmとべる人なら30mもとび上がれます。そのかわり、空気を引きとめる力も弱くなります（脱出速度が小さくなる）。</p>

<h2>惑星とくらべると</h2>
{body_table()}
<p>NASAの資料の値です（重力・脱出速度は、資料に出ている桁のまま）。10倍の地球（直径{fkm(A10['D'])}）は、土星より少し大きく、木星より少し小さい大きさです。でも木星や土星は、おもにガスでできた星で、密度が小さいので、Aの10倍の地球よりずっと重力が弱いのです（木星の表面の重力は23.1m/s²、土星は9.0m/s²）。</p>

<h2>空気はどうなる？</h2>
<p>星の重力が強いほど、空気のつぶ（分子）は宇宙へにげにくくなります。にげにくさのめやすが脱出速度です。Aで大きくなると脱出速度が大きくなるので、空気はにげにくくなり、長いあいだにたくさんの空気をためこむと考えられます。いっぽうで、重力が強いほど空気は地面に強く引きよせられるので、空気の層の高さ（スケールハイト）は低くなります。</p>
<p>シミュレーターの宇宙の絵では、地球のまわりの小さな点が空気のつぶのイメージです。にげにくいときは上がってはもどり、にげやすいときは宇宙へ飛んでいきます。これは考え方を見せる絵で、本当のつぶの速さを計算したものではありません。</p>

<h2>たしかめクイズ</h2>
<div class="ck-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>地球は、形（ほぼ球）と自転の速さを変えずに、大きさだけが変わることにしています。自転で生まれる遠心力は入れていません。</li>
<li>Aは「中身の密度がどこでも今のまま」、Bは「重さが今のまま」としています。本当に大きな星では、中が自分の重さでぎゅっとおしつぶされて密度が上がるので、Aよりもさらに重力が強くなると考えられます。</li>
<li>ジャンプやボールは、地球と同じ速さでとび上がる・投げるとして、空気のじゃまはないものとしています。本当は、重力が強いと体を支えるだけで力を使うので、もっととべないかもしれません。</li>
<li>ロケットは、地上から秒速{V_E}km（いまの地球の脱出速度）で、まっすぐ上へ打ち上げたとして計算しています。空気のじゃまや、とちゅうでエンジンをふかすことは入れていません。</li>
<li>空気の層の高さのめやすは、気温と空気の種類が今のままとして計算しています。空気の量そのものがどれだけ増えたりへったりするかは、計算していません。</li>
<li>地上の絵の人（身長130cm）、犬、木（高さ5m）は、大きさをくらべるための絵です。ジャンプやボールの時間は、見やすいように早送り・スローにしていて、本当の時間は数字で出しています。</li>
<li>目の高さ1.5m、地球でとべる高さ30cm・投げられる距離20m・体重30kgは、このページで決めためやすです（スライダーで変えられます）。</li>
</ul>
"""

REFS = [
    "NASA Goddard Space Flight Center “Planetary Fact Sheet - Metric” https://nssdc.gsfc.nasa.gov/planetary/factsheet/ （直径：月3475km・水星4879km・金星12,104km・地球12,756km・火星6792km・木星142,984km・土星120,536km・天王星51,118km・海王星49,528km／表面の重力・脱出速度・木星の質量1898×10²⁴kg・密度1326kg/m³）",
    "NASA Goddard Space Flight Center “Earth Fact Sheet” https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html （質量5.9722×10²⁴kg、平均半径6371.000km、平均密度5513kg/m³、表面の重力（平均）9.820m/s²、脱出速度11.186km/s、大気のスケールハイト8.5km）",
    "表面の重力 g＝GM/R²、脱出速度 v＝√(2GM/R)（ニュートンの万有引力の法則から出る式）。このページでは、地球の値に対する倍率で計算しているので、万有引力定数 G の値は使っていません。",
    "地平線までの距離 d＝√(2Rh＋h²)（三平方の定理から出る式。空気による光の曲がりは入れていません）。目の高さ h＝1.5m は、このページで決めためやすです。",
]

STAGE = r"""
<style>
.panel h2.ck-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.ck-h:first-of-type{margin-top:4px}
.ck-bar{position:sticky;top:var(--ck-top,58px);z-index:20;background:rgba(255,255,255,.96);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);border:1px solid var(--line);border-radius:14px;padding:8px 12px 10px;margin:0 0 12px;box-shadow:0 6px 18px rgba(20,24,29,.08)}
.ck-bar .row{display:flex;align-items:center;gap:10px}
.ck-kv{font-weight:900;font-size:19px;color:#1d4ed8;white-space:nowrap;font-variant-numeric:tabular-nums;min-width:118px}
.ck-kv small{font-size:11.5px;color:var(--ink-2);font-weight:700;display:block;line-height:1.1}
.ck-bar input[type=range]{flex:1;min-width:0;accent-color:#2563eb;height:34px;margin:0}
.ck-modes{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:6px}
.ck-modes button{border:1.5px solid var(--line);background:#fff;border-radius:12px;padding:6px 6px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:38px;line-height:1.25}
.ck-modes button.on{background:#1e3a8a;border-color:#1e3a8a;color:#fff}
#ckStage{position:relative;border-radius:14px;overflow:hidden;background:#030712;border:1px solid #1e293b}
#ckMain{display:block;width:100%;aspect-ratio:16/10;touch-action:pan-y}
#ckStage:fullscreen{display:flex;flex-direction:column;border-radius:0;border:0}
#ckStage:fullscreen #ckMain{flex:1;aspect-ratio:auto;min-height:0}
#ckStage:fullscreen .ck-bar{position:static;margin:0;border-radius:0}
.ck-ov{position:absolute;right:8px;top:8px;display:flex;gap:6px;z-index:2}
#ckStage:fullscreen .ck-ov{top:auto;bottom:10px}
.ck-ov button{border:0;border-radius:999px;background:rgba(30,41,59,.85);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;cursor:pointer;min-height:36px}
.ck-toast{position:absolute;left:50%;top:46%;transform:translate(-50%,12px) scale(.94);opacity:0;transition:opacity .35s,transform .45s cubic-bezier(.2,1.4,.4,1);background:rgba(255,251,235,.97);color:#78350f;font-weight:800;padding:8px 16px;border-radius:999px;pointer-events:none;font-size:14px;max-width:92%;text-align:center;box-shadow:0 8px 24px rgba(0,0,0,.35)}
.ck-toast.show{opacity:1;transform:translate(-50%,0) scale(1)}
.ck-chips{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 0;align-items:center}
.ck-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:7px 12px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:36px}
.ck-chips button.on{background:#eff6ff;border-color:#2563eb;color:#1d4ed8}
.ck-ctrl{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 4px}
.ck-ctrl .btn{width:auto;padding:10px 18px;min-height:44px}
.ck-cards{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.ck-cards.ck-cards2{grid-template-columns:repeat(2,minmax(0,1fr))}
.ck-cards div{background:#eff6ff;border-radius:12px;padding:9px 8px;text-align:center;min-width:0}
.ck-cards span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.ck-cards b{display:block;font-size:16px;color:#1e3a8a;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.ck-cards small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.ck-note{font-size:13.5px;color:var(--ink);background:#eff6ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7}
.ck-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.ck-cv{display:block;width:100%;border-radius:14px;touch-action:pan-y}
#ckJump{aspect-ratio:16/9;background:#bfe3ff}
#ckBall{aspect-ratio:5/2;background:#bfe3ff}
#ckRocket{aspect-ratio:16/10;background:#030712}
#ckHor{aspect-ratio:2/1;background:#bfe3ff}
#ckScale{aspect-ratio:4/3;background:#fef9ec}
.ck-in{display:grid;grid-template-columns:1fr 1fr;gap:4px 14px;margin-top:8px}
.ck-in .field{margin:0}
.ck-in input[type=range]{height:34px}
.ck-weight{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:12px;align-items:center}
.ck-slotbox{text-align:center}
.ck-slotbox .lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-bottom:4px}
.ck-slot{display:inline-flex;align-items:flex-end;justify-content:center;font-size:46px;font-weight:900;line-height:1;font-variant-numeric:tabular-nums;background:#0f172a;color:#a7f3d0;border-radius:14px;padding:12px 14px 10px;box-shadow:inset 0 0 0 3px #1e293b,0 6px 16px rgba(15,23,42,.25);text-shadow:0 0 10px rgba(167,243,208,.55)}
.ck-slot .c{display:inline-block;height:1.1em;overflow:hidden;width:.64em;text-align:center;transition:width .5s ease}
.ck-slot .c.off{width:0}
.ck-slot .s{display:block;transition:transform 1s cubic-bezier(.2,1.25,.35,1)}
.ck-slot .s span{display:block;height:1.1em;line-height:1.1em}
.ck-slot .dot{width:.3em;text-align:center}
.ck-slot .u{font-size:.42em;margin:0 0 .12em .25em;color:#6ee7b7}
.ck-cmp{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;margin-top:10px}
.ck-cmp div{background:#f8fafc;border:1px solid var(--line);border-radius:10px;padding:6px 4px;font-size:12px;text-align:center;line-height:1.45}
.ck-cmp b{display:block;font-size:13.5px;color:#1e3a8a;font-variant-numeric:tabular-nums}
.ck-formula{font-size:12.5px;color:var(--ink-2);margin:8px 0 0;line-height:1.7}
.article .seo-refs li{overflow-wrap:anywhere}
.ck-tbl table{min-width:760px}.ck-tbl td,.ck-tbl th{white-space:nowrap}
.ck-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.ck-quiz summary{cursor:pointer;font-weight:700}
.ck-quiz p{margin:8px 0 2px}
@media (max-width:760px){.ck-cards{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#ckMain{aspect-ratio:1/1.08}#ckJump{aspect-ratio:4/3}#ckBall{aspect-ratio:2/1}#ckRocket{aspect-ratio:1/1}#ckHor{aspect-ratio:3/2}
 .ck-weight{grid-template-columns:1fr}.ck-slot{font-size:40px}.ck-in{grid-template-columns:1fr}.ck-cmp{grid-template-columns:repeat(2,minmax(0,1fr))}
 .ck-kv{font-size:17px;min-width:104px}.ck-modes button{font-size:12px}.ck-ctrl .btn{padding:10px 14px}.ck-toast{font-size:13px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div class="ck-bar" id="ckBar">
      <div class="row">
        <div class="ck-kv"><small>地球の大きさ</small><span id="ckKv">1倍</span></div>
        <input type="range" id="ckK" min="0" max="1000" step="1" value="500" aria-label="地球の大きさの倍率（0.1倍〜10倍）">
      </div>
      <div class="ck-modes" id="ckMode">
        <button type="button" data-m="A">🪨 A 同じ岩のまま大きくなる</button>
        <button type="button" data-m="B">🎈 B 重さはそのままでふくらむ</button>
      </div>
    </div>

    <h2 class="ck-h">① 宇宙から見た大きさ</h2>
    <div id="ckStage">
      <canvas id="ckMain" aria-label="宇宙から見た地球と、月・火星・土星・木星との大きさくらべ"></canvas>
      <div class="ck-ov"><button type="button" id="ckFs">⛶ 全画面</button></div>
      <div class="ck-toast" id="ckToast"></div>
    </div>
    <div class="ck-chips" id="ckPre">
      <button type="button" data-k="0.1">0.1倍</button><button type="button" data-k="0.5">0.5倍</button><button type="button" data-k="1">1倍（いまの地球）</button><button type="button" data-k="2">2倍</button><button type="button" data-k="5">5倍</button><button type="button" data-k="10">10倍</button>
    </div>
    <div class="ck-ctrl">
      <button class="btn btn-primary" id="ckTour" type="button">🎬 0.1倍→10倍 ツアー</button>
      <button class="btn btn-ghost" id="ckPlay" type="button">⏸ 一時停止</button>
    </div>
    <div class="ck-cards">
      <div><span>直径</span><b id="ckD"></b><small id="ckDs"></small></div>
      <div><span>重さ（質量）</span><b id="ckM"></b><small id="ckMs"></small></div>
      <div><span>表面の重力</span><b id="ckG"></b><small id="ckGs"></small></div>
      <div><span>中身のつまり方（密度）</span><b id="ckR"></b><small id="ckRs"></small></div>
    </div>
    <p class="ck-note" id="ckNote"></p>

    <h2 class="ck-h">② 地上では？ ジャンプ・犬・木</h2>
    <canvas class="ck-cv" id="ckJump" aria-label="地上でジャンプする人、走る犬、木"></canvas>
    <h2 class="ck-h" style="margin-top:14px">　ボールを投げると</h2>
    <canvas class="ck-cv" id="ckBall" aria-label="ボールを投げたときの放物線"></canvas>
    <div class="ck-in">
      <div class="field"><label>🦘 地球でとべる高さ <span class="hint">（<b id="ckJv"></b>）</span></label><input type="range" id="ckJin" min="10" max="60" step="1" value="30" aria-label="地球でとべる高さ（cm）"></div>
      <div class="field"><label>⚾ 地球で投げられる距離 <span class="hint">（<b id="ckBv"></b>）</span></label><input type="range" id="ckBin" min="5" max="50" step="1" value="20" aria-label="地球で投げられる距離（m）"></div>
    </div>
    <div class="ck-cards">
      <div><span>ジャンプの高さ</span><b id="ckJ"></b><small id="ckJs"></small></div>
      <div><span>空中にいる時間</span><b id="ckJt"></b><small id="ckJts"></small></div>
      <div><span>ボールのとぶ距離</span><b id="ckB"></b><small id="ckBs"></small></div>
      <div><span>ボールがとんでいる時間</span><b id="ckBt"></b><small id="ckBts"></small></div>
    </div>

    <h2 class="ck-h">③ 体重計にのってみる</h2>
    <div class="ck-weight">
      <canvas class="ck-cv" id="ckScale" aria-label="体重計にのった人"></canvas>
      <div class="ck-slotbox">
        <div class="lab">体重計の数字</div>
        <div class="ck-slot" id="ckSlot" aria-live="polite"></div>
        <div class="field" style="margin:10px 0 0"><label>地球での体重 <span class="hint">（<b id="ckWv"></b>）</span></label><input type="range" id="ckWin" min="15" max="80" step="1" value="30" aria-label="地球での体重（kg）"></div>
        <div class="ck-cmp" id="ckCmp"></div>
      </div>
    </div>
    <p class="ck-note" id="ckWnote"></p>

    <h2 class="ck-h">④ ロケットは宇宙へ飛び出せる？</h2>
    <canvas class="ck-cv" id="ckRocket" aria-label="秒速11.2kmで打ち上げたロケットが、飛び出せるか、もどってくるか"></canvas>
    <div class="ck-cards">
      <div><span>飛び出すのに必要な速さ（脱出速度）</span><b id="ckV"></b><small id="ckVs"></small></div>
      <div><span>打ち上げの速さ</span><b>秒速11.2km</b><small>いまの地球から、ぎりぎり飛び出せる速さ</small></div>
      <div><span>結果</span><b id="ckRk"></b><small id="ckRks"></small></div>
      <div><span>空気のにげにくさ</span><b id="ckAe"></b><small>脱出速度で、いまの地球とくらべたもの</small></div>
    </div>

    <h2 class="ck-h">⑤ 地平線と空気の層</h2>
    <canvas class="ck-cv" id="ckHor" aria-label="地平線の向こうへ遠ざかる船と、空気の層"></canvas>
    <div class="ck-cards ck-cards2">
      <div><span>地平線まで（目の高さ1.5m）</span><b id="ckH"></b><small id="ckHs"></small></div>
      <div><span>空気の層の高さのめやす</span><b id="ckA"></b><small id="ckAs"></small></div>
    </div>
    <p class="ck-formula">計算のしかた：重力 ＝ 9.820m/s² × 重さの倍率 ÷ 大きさの倍率²。脱出速度 ＝ 秒速11.186km × √（重さの倍率 ÷ 大きさの倍率）。地平線まで ＝ √（2×半径×目の高さ＋目の高さ²）。空気の層の高さのめやす ＝ 8.5km ÷ 重力の倍率。地球の値は NASA の資料から。</p>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
  const ease = t => t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const RND = rng(2026);

  // ---------- 定数（出どころは記事の「参考にした資料」：NASA Planetary / Earth Fact Sheet） ----------
  const DE = 12756, RM = 6371.0, ME = 5.9722e24, MJ = 1898e24, GE = 9.820, VE = 11.186, RHO = 5513, HE = 8.5, EYE = .0015, KMIN = .1, KMAX = 10;
  const BODY = {
    moon: { n: '月', e: '🌙', d: 3475, g: 1.6, v: 2.4 }, mercury: { n: '水星', e: '⚪', d: 4879, g: 3.7, v: 4.3 },
    mars: { n: '火星', e: '🔴', d: 6792, g: 3.7, v: 5.0 }, venus: { n: '金星', e: '🟡', d: 12104, g: 8.9, v: 10.4 },
    earth: { n: '地球', e: '🌍', d: 12756, g: 9.8, v: 11.2 }, neptune: { n: '海王星', e: '🔵', d: 49528, g: 11.0, v: 23.5 },
    uranus: { n: '天王星', e: '🔵', d: 51118, g: 8.7, v: 21.3 }, saturn: { n: '土星', e: '🪐', d: 120536, g: 9.0, v: 35.5 },
    jupiter: { n: '木星', e: '🟠', d: 142984, g: 23.1, v: 59.5 },
  };
  const MILES = ['moon', 'mercury', 'mars', 'venus', 'earth', 'neptune', 'uranus', 'saturn'];
  const MILE_TXT = { moon: '🌙 月と同じくらいの大きさ！', mercury: '⚪ 水星と同じくらいの大きさ！', mars: '🔴 火星と同じくらいの大きさ！', venus: '🟡 金星と同じくらいの大きさ！',
    earth: '🌍 いまの地球の大きさ', neptune: '🔵 海王星と同じくらいの大きさ！', uranus: '🔵 天王星と同じくらいの大きさ！', saturn: '🪐 土星の大きさをこえた！' };

  const st = { k: 1, mode: 'A', jump: .30, ball: 20, w: 30, paused: false, tour: false, tourT: 0 };
  const an = { kd: 1, kc: 1, mix: 0, T: 0, shake: 0, kPrev: 1 };
  let dirty = true;

  // ---------- 計算 ----------
  function calcMix(k, m) {
    const lk = Math.log(k), gR = Math.exp(lerp(lk, -2 * lk, m)), mR = Math.exp(lerp(3 * lk, 0, m));
    const R = RM * k, g = GE * gR, vEsc = VE * Math.sqrt(mR / k);
    const jump = st.jump / gR, v0 = Math.sqrt(st.ball * GE), esc = vEsc <= VE * (1 + 1e-9);
    let near = 'earth', best = 1e9; for (const key in BODY) { const dd = Math.abs(Math.log(DE * k / BODY[key].d)); if (dd < best) { best = dd; near = key; } }
    return { k, diameterKm: DE * k, radiusKm: R, massRatio: mR, massKg: ME * mR, massJupiter: ME * mR / MJ, densityKgM3: RHO * mR / (k * k * k),
      gravity: g, gravityRatio: gR, weightEarthKg: st.w, weightKg: st.w * gR, jumpEarthM: st.jump, jumpM: jump, jumpAirSec: 2 * Math.sqrt(2 * jump / g),
      ballEarthM: st.ball, ballM: st.ball / gR, ballAirSec: Math.SQRT2 * v0 / g, escapeKms: vEsc, escapeRatio: vEsc / VE,
      horizonKm: Math.sqrt(2 * R * EYE + EYE * EYE), scaleHeightKm: HE / gR, rocketKms: VE, rocketEscapes: esc,
      rocketMaxKm: esc ? null : R * VE * VE / (vEsc * vEsc - VE * VE), nearest: BODY[near].n, nearestRatio: DE * k / BODY[near].d };
  }
  function calc(k, mode) { const c = calcMix(clamp(+k || 1, .01, 100), mode === 'B' ? 1 : 0); c.mode = mode === 'B' ? 'B' : 'A'; return c; }

  // ---------- 数字の書き方 ----------
  const nf = (v, dg) => v.toLocaleString('ja-JP', { minimumFractionDigits: 0, maximumFractionDigits: dg || 0 });
  function fm(m) { if (m < 1) return nf(m * 100, m < .1 ? 1 : 0) + 'cm'; if (m < 1000) return nf(m, m < 10 ? 1 : 0) + 'm'; return nf(m / 1000, m < 1e4 ? 1 : 0) + 'km'; }
  function fkm(km) { if (km < 1) return nf(km * 1000) + 'm'; if (km < 10) return nf(km, 1) + 'km'; return nf(km) + 'km'; }
  function bai(v) { if (v >= 100) return nf(v) + '倍'; if (v >= 10) return nf(v, 1) + '倍'; if (v >= .995) return nf(v, 2) + '倍'; const iv = 1 / v; return nf(iv, iv < 10 ? 1 : 0) + '分の1'; }
  function fsec(s) { if (s < 1) return nf(s, 2) + '秒'; if (s < 60) return nf(s, 1) + '秒'; return Math.floor(s / 60) + '分' + Math.round(s % 60) + '秒'; }
  const kTxt = k => nf(k, k < 1 ? 2 : 1) + '倍';
  const k2v = k => Math.round(Math.log(k / KMIN) / Math.log(KMAX / KMIN) * 1000), v2k = v => KMIN * Math.pow(KMAX / KMIN, v / 1000);

  // ---------- キャンバスの道具 ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    return [w, h, d];
  }
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const EFONT = '"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif';
  function pill(c, W, Hh, text, x, y, align, col, size, bg) {
    size = size || 12; c.font = `700 ${size}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 14, hh = size + 9;
    const x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 3, W - w - 3), y0 = clamp(y - hh / 2, 3, Hh - hh - 3);
    c.fillStyle = bg || 'rgba(4,6,16,.72)'; c.beginPath(); c.roundRect ? c.roundRect(x0, y0, w, hh, hh / 2) : c.rect(x0, y0, w, hh); c.fill();
    c.fillStyle = col || '#e2e8f0'; c.textAlign = 'left'; c.fillText(text, x0 + 7, y0 + hh / 2 + .5);
    return [x0, y0, w, hh];
  }
  function emoji(c, e, x, y, size, rot) { c.save(); c.translate(x, y); if (rot) c.rotate(rot); c.font = `${size}px ${EFONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(e, 0, 0); c.restore(); }
  const onScreen = c => { const r = c.getBoundingClientRect(); return r.bottom > -40 && r.top < (window.innerHeight || 800) + 40; };

  // ---------- 粒子（きらめき・土けむり・ほのお） ----------
  const PARTS = [];
  function burst(canvasId, x, y, n, kind) {
    for (let i = 0; i < n; i++) {
      const a = RND() * 6.283, sp = kind === 'dust' ? 15 + RND() * 45 : 40 + RND() * 140;
      PARTS.push({ cv: canvasId, x, y, vx: Math.cos(a) * sp, vy: kind === 'dust' ? -Math.abs(Math.sin(a)) * sp * .6 : Math.sin(a) * sp, life: 0, max: .6 + RND() * .8, kind, s: 1.5 + RND() * 2.5, hue: RND() });
    }
    if (PARTS.length > 600) PARTS.splice(0, PARTS.length - 600);
  }
  function stepParts(dt) { for (let i = PARTS.length - 1; i >= 0; i--) { const p = PARTS[i]; p.life += dt; p.x += p.vx * dt; p.y += p.vy * dt; if (p.kind === 'spark') { p.vx *= .97; p.vy = p.vy * .97 + 20 * dt; } else { p.vx *= .92; p.vy *= .92; } if (p.life > p.max) PARTS.splice(i, 1); } }
  function drawParts(c, id) {
    for (const p of PARTS) if (p.cv === id) {
      const a = 1 - p.life / p.max;
      if (p.kind === 'spark') { c.globalAlpha = a; c.fillStyle = p.hue < .5 ? '#fde68a' : '#bae6fd'; const s = p.s * (1 + .5 * Math.sin(p.life * 30)); c.beginPath(); c.moveTo(p.x, p.y - s * 2); c.lineTo(p.x + s * .6, p.y); c.lineTo(p.x, p.y + s * 2); c.lineTo(p.x - s * .6, p.y); c.closePath(); c.fill(); c.fillRect(p.x - s * 2, p.y - .5, s * 4, 1); }
      else if (p.kind === 'fire') { c.globalAlpha = a * .9; c.fillStyle = p.hue < .4 ? '#fde047' : p.hue < .75 ? '#fb923c' : '#f87171'; c.beginPath(); c.arc(p.x, p.y, p.s * (1 + p.life * 3), 0, 6.3); c.fill(); }
      else { c.globalAlpha = a * .55; c.fillStyle = '#a8a29e'; c.beginPath(); c.arc(p.x, p.y, p.s * (1 + p.life * 2.5), 0, 6.3); c.fill(); }
    }
    c.globalAlpha = 1;
  }

  // ---------- 地球の絵 ----------
  const CONT = []; { const R = rng(11); for (let i = 0; i < 12; i++) { const lon = R() * 6.283, lat = (R() - .5) * 2.2, s = .1 + R() * .14; for (let j = 0; j < 6; j++) CONT.push({ lon: lon + (R() - .5) * .5, lat: clamp(lat + (R() - .5) * .45, -1.4, 1.4), s: s * (.5 + R() * .6), c: R() < .7 ? 0 : 1 }); } }
  const CLOUD = []; { const R = rng(12); for (let i = 0; i < 34; i++) CLOUD.push({ lon: R() * 6.283, lat: (R() - .5) * 2.4, s: .05 + R() * .09, st: .5 + R() * 1.5 }); }
  function drawGlobe(c, x, y, r, rot, glow) {
    if (r < 2.2) { c.fillStyle = '#60a5fa'; c.beginPath(); c.arc(x, y, Math.max(1.2, r), 0, 6.3); c.fill(); return; }
    if (glow) { const gw = glow, g = c.createRadialGradient(x, y, r * .98, x, y, r + gw); g.addColorStop(0, 'rgba(125,211,252,.6)'); g.addColorStop(.5, 'rgba(96,165,250,.2)'); g.addColorStop(1, 'rgba(59,130,246,0)'); c.fillStyle = g; c.beginPath(); c.arc(x, y, r + gw, 0, 6.3); c.fill(); }
    c.save(); c.beginPath(); c.arc(x, y, r, 0, 6.3); c.clip();
    const o = c.createRadialGradient(x - r * .35, y - r * .35, 0, x, y, r); o.addColorStop(0, '#7cc4ff'); o.addColorStop(.55, '#2563eb'); o.addColorStop(1, '#1e3a8a');
    c.fillStyle = o; c.fillRect(x - r, y - r, 2 * r, 2 * r);
    if (r > 5) {
      const blob = (lon, lat, s, col, al) => { const z = Math.cos(lat) * Math.cos(lon); if (z < .02) return; const px = x + r * Math.cos(lat) * Math.sin(lon), py = y - r * Math.sin(lat), rr = r * s; c.globalAlpha = al * clamp((z - .02) * 2.2, 0, 1); c.fillStyle = col; c.beginPath(); c.ellipse(px, py, rr * Math.max(z, .25), rr, 0, 0, 6.3); c.fill(); };
      for (const q of CONT) blob(q.lon + rot, q.lat, q.s, q.c ? '#b08d57' : '#3f9b4f', .95);
      c.globalAlpha = .9; c.fillStyle = '#f1f5f9'; c.beginPath(); c.ellipse(x, y - r * .97, r * .55, r * .12, 0, 0, 6.3); c.fill(); c.beginPath(); c.ellipse(x, y + r * .98, r * .5, r * .1, 0, 0, 6.3); c.fill();
      for (const q of CLOUD) blob(q.lon + rot * 1.35 + q.st * an.T * .02, q.lat, q.s, '#ffffff', .55);
      c.globalAlpha = 1;
    }
    const sh = c.createRadialGradient(x - r * .45, y - r * .45, r * .15, x, y, r * 1.05); sh.addColorStop(0, 'rgba(255,255,255,.12)'); sh.addColorStop(.55, 'rgba(0,0,20,.05)'); sh.addColorStop(1, 'rgba(0,0,25,.72)');
    c.fillStyle = sh; c.fillRect(x - r, y - r, 2 * r, 2 * r);
    c.restore();
    c.strokeStyle = 'rgba(147,197,253,.55)'; c.lineWidth = 1.2; c.beginPath(); c.arc(x, y, r, 0, 6.3); c.stroke();
  }
  function drawBall(c, key, x, y, r) {
    if (r < 1.2) { c.fillStyle = '#ddd'; c.beginPath(); c.arc(x, y, 1.2, 0, 6.3); c.fill(); return; }
    const pal = { moon: ['#f3f4f6', '#9ca3af', '#6b7280'], mars: ['#fdba74', '#dc2626', '#7f1d1d'], saturn: ['#fef3c7', '#e0b45a', '#8a6a2a'], jupiter: ['#fde7c7', '#d39b62', '#7c4a1e'] }[key];
    const g = c.createRadialGradient(x - r * .35, y - r * .35, 0, x, y, r); g.addColorStop(0, pal[0]); g.addColorStop(.6, pal[1]); g.addColorStop(1, pal[2]);
    c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 6.3); c.fill();
    if ((key === 'jupiter' || key === 'saturn') && r > 6) {
      c.save(); c.beginPath(); c.arc(x, y, r, 0, 6.3); c.clip();
      const bands = key === 'jupiter' ? [-.6, -.35, -.1, .15, .42, .65] : [-.45, -.1, .3];
      bands.forEach((b, i) => { c.fillStyle = i % 2 ? 'rgba(120,63,20,.35)' : 'rgba(255,240,215,.35)'; c.fillRect(x - r, y + b * r + Math.sin(an.T * .5 + i) * r * .01, 2 * r, r * .12); });
      if (key === 'jupiter') { c.fillStyle = 'rgba(190,70,40,.75)'; c.beginPath(); c.ellipse(x + r * .3, y + r * .28, r * .15, r * .08, 0, 0, 6.3); c.fill(); }
      c.restore();
    }
    if (key === 'moon' && r > 5) { c.fillStyle = 'rgba(107,114,128,.5)'; [[-.3, -.2, .18], [.25, .1, .14], [-.05, .35, .1]].forEach(([a, b, s]) => { c.beginPath(); c.arc(x + a * r, y + b * r, s * r, 0, 6.3); c.fill(); }); }
  }
  function saturnRing(c, x, y, r, front) {
    c.save(); c.translate(x, y); c.rotate(-.35); c.lineWidth = Math.max(1, r * .22); c.strokeStyle = 'rgba(232,206,150,.85)';
    c.beginPath(); c.ellipse(0, 0, r * 2.05, r * .55, 0, front ? 0 : Math.PI, front ? Math.PI : 6.283); c.stroke(); c.restore();
  }

  // ---------- ① 宇宙 ----------
  const cv = $('ckMain'), ctx = cv.getContext('2d');
  const STARS = []; { const R = rng(3); for (let i = 0; i < 230; i++) STARS.push({ x: R(), y: R(), s: .5 + R() * 1.5, p: R() * 6.28, c: R() < .2 ? '#ffe2b8' : R() < .4 ? '#c7d8ff' : '#fff' }); }
  const AIR = [];
  const LINE = ['moon', 'mars', 'earth0', 'saturn', 'jupiter', 'now'];
  const LX = {};
  let lastHit = '', hitPulse = 0;
  function drawMain(dt) {
    const [w, h, d] = fit(cv), c = ctx;
    const sx = an.shake > 0 ? (RND() - .5) * 10 * an.shake : 0, sy = an.shake > 0 ? (RND() - .5) * 10 * an.shake : 0;
    c.setTransform(d, 0, 0, d, 0, 0);
    const bg = c.createRadialGradient(w * .5, h * .3, 0, w * .5, h * .3, Math.hypot(w, h) * .7); bg.addColorStop(0, '#0b1533'); bg.addColorStop(1, '#02040b');
    c.fillStyle = bg; c.fillRect(0, 0, w, h);
    c.translate(sx, sy);
    const zoom = Math.log(an.kc);
    for (const s of STARS) { const px = (w * .5 + (s.x - .5) * w * (1 - zoom * .04)), py = (h * .3 + (s.y - .3) * h * (1 - zoom * .04)); c.globalAlpha = .35 + .5 * (.5 + .5 * Math.sin(an.T * 2 + s.p)); c.fillStyle = s.c; c.fillRect(px, py, s.s, s.s); }
    c.globalAlpha = 1;
    // 地球（上の部分）
    const gh = h * .6, cx = w * .5, cy = gh * .53, base = Math.min(w * .3, gh * .36), z = 1 / Math.max(an.kc, 1);
    const r = base * an.kd * z, rG = base * z;
    const cm = calcMix(an.kd, an.mix);
    // 太陽の光（左上から）
    const sun = c.createRadialGradient(0, 0, 0, 0, 0, w * .5); sun.addColorStop(0, 'rgba(255,220,150,.18)'); sun.addColorStop(1, 'rgba(255,220,150,0)'); c.fillStyle = sun; c.fillRect(0, 0, w, gh);
    const glow = r * clamp(.07 * Math.pow(1 / cm.gravityRatio, .35), .018, .35) + 2.5;
    drawGlobe(c, cx, cy, r, an.T * .25, glow);
    // 空気のつぶ（イメージ）
    if (r > 14 && !st.paused) { const n = dt * 22; for (let i = 0; i < n || (i === 0 && RND() < n); i++) AIR.push({ a: RND() * 6.283, t: 0, u: RND(), dur: .9 + RND() * .8 }); }
    const thr = clamp(.9 * cm.escapeRatio, .04, 3);
    for (let i = AIR.length - 1; i >= 0; i--) {
      const p = AIR[i]; if (!st.paused) p.t += dt;
      const esc = p.u > thr, s = p.t / p.dur;
      if (s > 1 || r <= 14) { AIR.splice(i, 1); continue; }
      const alt = esc ? r * (.03 + s * s * 1.1) : r * .18 * Math.min(1, Math.pow(p.u / thr, 2)) * 4 * s * (1 - s) + r * .02;
      const px = cx + Math.cos(p.a) * (r + alt), py = cy + Math.sin(p.a) * (r + alt);
      if (px < -5 || px > w + 5 || py < -5 || py > gh + 10) continue;
      c.globalAlpha = esc ? (1 - s) * .9 : .85; c.fillStyle = esc ? '#fca5a5' : '#bae6fd';
      c.beginPath(); c.arc(px, py, esc ? 1.8 : 1.5, 0, 6.3); c.fill();
    }
    c.globalAlpha = 1;
    const nar0 = w < 520;
    if (Math.abs(an.kd - 1) > .06) {
      c.setLineDash([5, 5]); c.strokeStyle = 'rgba(226,232,240,.75)'; c.lineWidth = 1.4; c.beginPath(); c.arc(cx, cy, Math.max(rG, 2), 0, 6.3); c.stroke(); c.setLineDash([]);
      pill(c, w, h, '点線＝いまの地球', 8, gh - 40, 'l', '#e2e8f0', nar0 ? 9.5 : 10.5);
    }
    drawParts(c, 'main');
    const nar = w < 520;
    pill(c, w, h, `🌍 ${kTxt(an.kd)}・直径 ${fkm(cm.diameterKm)}`, 8, 20, 'l', '#bfdbfe', nar ? 12 : 13);
    pill(c, w, h, `重力 ${bai(cm.gravityRatio)}・重さ ${bai(cm.massRatio)}`, 8, 46, 'l', '#fde68a', nar ? 11 : 12);
    pill(c, w, h, `${cm.nearest}${Math.abs(Math.log(cm.nearestRatio)) < .06 ? 'と同じくらい' : 'に近い大きさ'}`, 8, 72, 'l', '#e9d5ff', nar ? 10.5 : 11.5);
    pill(c, w, h, `空気のつぶ（イメージ）：青＝もどる 赤＝にげる`, w - 8, gh - 14, 'r', '#cbd5e1', nar ? 9.5 : 10.5);
    // 大きさくらべ（下の部分）
    const y0 = gh, sh = h - gh;
    c.fillStyle = 'rgba(15,23,42,.65)'; c.fillRect(-20, y0, w + 40, sh + 20);
    c.strokeStyle = 'rgba(148,163,184,.25)'; c.beginPath(); c.moveTo(0, y0); c.lineTo(w, y0); c.stroke();
    c.font = `700 ${nar ? 10.5 : 11.5}px ${FONT}`; c.fillStyle = '#94a3b8'; c.textAlign = 'left'; c.textBaseline = 'top'; c.fillText('同じ縮尺でくらべると', 8, y0 + 6);
    const diam = id => id === 'now' ? DE * an.kd : id === 'earth0' ? DE : BODY[id].d;
    const lab = id => id === 'now' ? ['いまの地球', '×' + nf(an.kd, an.kd < 1 ? 2 : 1)] : id === 'earth0' ? ['もとの地球', '×1'] : [BODY[id].n, '×' + nf(BODY[id].d / DE, 2)];
    let s0 = (sh * .5) / 142984; const lw = nar ? 46 : 58, gap = nar ? 4 : 10;
    const slotW = id => Math.max(diam(id) * s0 * (id === 'saturn' ? 2.1 : 1) + gap, lw);
    const order = LINE.slice().sort((a, b) => diam(a) - diam(b) || (a === 'now' ? 1 : -1));
    for (let it = 0; it < 12; it++) { const tot = order.reduce((a, id) => a + slotW(id), 0); if (tot <= w - 12) break; s0 *= .9; }
    const tot = order.reduce((a, id) => a + slotW(id), 0); let xx = (w - tot) / 2;
    const ly = y0 + sh * .46;
    for (const id of order) { const sw = slotW(id), tx = xx + sw / 2; xx += sw; LX[id] = LX[id] == null ? tx : lerp(LX[id], tx, 1 - Math.exp(-dt * 7)); }
    const near = MILES.concat(['jupiter']).filter(k => LINE.includes(k)).find(k => Math.abs(Math.log(DE * an.kd / BODY[k].d)) < .06);
    for (const id of LINE) {
      const x = LX[id], rr = diam(id) * s0 / 2;
      if (id === 'saturn') saturnRing(c, x, ly, rr, false);
      if (id === 'now' || id === 'earth0') drawGlobe(c, x, ly, rr, an.T * .25, id === 'now' ? rr * .12 + 1 : 0); else drawBall(c, id, x, ly, rr);
      if (id === 'saturn') saturnRing(c, x, ly, rr, true);
      if (id === 'now') { c.strokeStyle = `rgba(250,204,21,${.55 + .35 * Math.sin(an.T * 4)})`; c.lineWidth = 2; c.beginPath(); c.arc(x, ly, rr + 4 + Math.sin(an.T * 4), 0, 6.3); c.stroke(); }
      if (id === near) { c.strokeStyle = `rgba(167,243,208,${.5 + .4 * Math.sin(an.T * 6)})`; c.lineWidth = 2; c.beginPath(); c.arc(x, ly, rr + 6, 0, 6.3); c.stroke(); }
      const [a, b] = lab(id), ty = y0 + sh - (nar ? 26 : 30);
      c.font = `800 ${nar ? 10.5 : 12}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'top'; c.fillStyle = id === 'now' ? '#fde047' : '#e2e8f0'; c.fillText(a, x, ty);
      c.font = `700 ${nar ? 9.5 : 10.5}px ${FONT}`; c.fillStyle = id === 'now' ? '#fde68a' : '#94a3b8'; c.fillText(b, x, ty + (nar ? 12 : 14));
    }
    c.setTransform(1, 0, 0, 1, 0, 0);
  }

  // ---------- ② ジャンプ・犬・木 ----------
  const jc = $('ckJump'), jx = jc.getContext('2d');
  const jp = { t: 0, vh: 7, landed: false, dog: 0, dogDir: 1 };
  const CLOUDS = [{ x: .15, y: .12, s: 1 }, { x: .55, y: .2, s: .8 }, { x: .85, y: .1, s: 1.2 }];
  function jumpDur(c) { return clamp(c.jumpAirSec, .9, 3.2); }
  function kid(c, x, yFeet, hpx, pose, col) {
    // かんたんな人の絵（pose: 0=立つ 1=しゃがむ 2=空中）
    const u = hpx / 10; c.save(); c.translate(x, yFeet); c.lineCap = 'round'; c.lineJoin = 'round';
    const crouch = pose === 1 ? .2 : 0, by = -u * (5.2 - crouch * 6), hy = by - u * 2.6;
    c.strokeStyle = '#334155'; c.lineWidth = Math.max(1.2, u * .9);
    c.beginPath(); c.moveTo(0, by + u * 1.2); c.lineTo(-u * (pose === 2 ? 1.6 : 1), pose === 1 ? -u * 1.5 : 0); c.moveTo(0, by + u * 1.2); c.lineTo(u * (pose === 2 ? 1.6 : 1), pose === 1 ? -u * 1.5 : 0); c.stroke();
    if (pose === 1) { c.beginPath(); c.moveTo(-u * 1, -u * 1.5); c.lineTo(-u * .6, 0); c.moveTo(u, -u * 1.5); c.lineTo(u * .6, 0); c.stroke(); }
    c.fillStyle = col || '#f97316'; c.beginPath(); c.roundRect ? c.roundRect(-u * 1.3, by - u * 1.2, u * 2.6, u * 3, u * .8) : c.rect(-u * 1.3, by - u * 1.2, u * 2.6, u * 3); c.fill();
    c.beginPath(); if (pose === 2) { c.moveTo(-u * 1.1, by - u * .6); c.lineTo(-u * 2.4, by - u * 3); c.moveTo(u * 1.1, by - u * .6); c.lineTo(u * 2.4, by - u * 3); } else { c.moveTo(-u * 1.1, by - u * .6); c.lineTo(-u * 1.9, by + u * 1.4); c.moveTo(u * 1.1, by - u * .6); c.lineTo(u * 1.9, by + u * 1.4); } c.stroke();
    c.fillStyle = '#fde3c8'; c.beginPath(); c.arc(0, hy, u * 1.5, 0, 6.3); c.fill(); c.strokeStyle = '#334155'; c.lineWidth = Math.max(.8, u * .3); c.stroke();
    if (u > 2) { c.fillStyle = '#1e293b'; c.beginPath(); c.arc(-u * .5, hy - u * .2, u * .18, 0, 6.3); c.arc(u * .5, hy - u * .2, u * .18, 0, 6.3); c.fill(); c.beginPath(); if (pose === 1) { c.moveTo(-u * .45, hy + u * .65); c.lineTo(u * .45, hy + u * .65); } else c.arc(0, hy + u * .35, u * .5, .2, Math.PI - .2); c.stroke(); }
    c.restore();
  }
  function dogDraw(c, x, y, L, dir, t) {
    const u = L / 10; c.save(); c.translate(x, y); c.scale(dir, 1); c.lineCap = 'round';
    c.strokeStyle = '#7c4a1e'; c.lineWidth = Math.max(1, u * 1.1);
    const sw = Math.sin(t * 14) * u * 1.6;
    c.beginPath(); c.moveTo(-u * 3, -u * 3); c.lineTo(-u * 3 - sw, 0); c.moveTo(-u * 2, -u * 3); c.lineTo(-u * 2 + sw, 0); c.moveTo(u * 2.6, -u * 3); c.lineTo(u * 2.6 + sw, 0); c.moveTo(u * 3.4, -u * 3); c.lineTo(u * 3.4 - sw, 0); c.stroke();
    c.fillStyle = '#c08443'; c.beginPath(); c.ellipse(0, -u * 4, u * 4.4, u * 1.9, 0, 0, 6.3); c.fill();
    c.beginPath(); c.ellipse(u * 4.6, -u * 5.6, u * 1.9, u * 1.6, 0, 0, 6.3); c.fill();
    c.fillStyle = '#7c4a1e'; c.beginPath(); c.ellipse(u * 4, -u * 6.3, u * .7, u * 1.4, .5, 0, 6.3); c.fill();
    c.fillStyle = '#1e293b'; c.beginPath(); c.arc(u * 6.3, -u * 5.4, u * .45, 0, 6.3); c.fill(); c.beginPath(); c.arc(u * 5.1, -u * 6, u * .3, 0, 6.3); c.fill();
    c.strokeStyle = '#c08443'; c.lineWidth = Math.max(1, u * .8); c.beginPath(); c.moveTo(-u * 4.2, -u * 4.4); c.quadraticCurveTo(-u * 5.5, -u * 6.5 + Math.sin(t * 18) * u, -u * 6, -u * 7); c.stroke();
    c.restore();
  }
  function tree(c, x, gy, hpx, t) {
    const sway = Math.sin(t * 1.3) * hpx * .015;
    c.fillStyle = '#8b5a2b'; c.fillRect(x - hpx * .04, gy - hpx * .45, hpx * .08, hpx * .45);
    [[0, .62, .26], [-.14, .5, .2], [.14, .5, .2], [0, .82, .2]].forEach(([dx, dy, rr], i) => { c.fillStyle = i % 2 ? '#3f9b4f' : '#2f855a'; c.beginPath(); c.arc(x + dx * hpx + sway * (dy * 1.5), gy - dy * hpx, rr * hpx, 0, 6.3); c.fill(); });
  }
  function ruler(c, x, gy, scale, vh, h) {
    const steps = [.5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000]; let st0 = steps.find(s => s * scale > 34) || 5000;
    c.strokeStyle = 'rgba(30,41,59,.5)'; c.fillStyle = '#1e293b'; c.lineWidth = 1; c.font = `700 10px ${FONT}`; c.textAlign = 'left'; c.textBaseline = 'middle';
    c.beginPath(); c.moveTo(x, gy); c.lineTo(x, 8); c.stroke();
    if (!(scale > 0)) return; for (let m = st0, n = 0; m * scale < gy - 10 && n < 60; m += st0, n++) { const y = gy - m * scale; c.beginPath(); c.moveTo(x, y); c.lineTo(x + 6, y); c.stroke(); c.fillText(fm(m), x + 8, y); }
  }
  function drawJump(dt) {
    const [w, h, d] = fit(jc), c = jx; c.setTransform(d, 0, 0, d, 0, 0);
    const cm = calcMix(an.kd, an.mix), apex = cm.jumpM, TREE = 5, PH = 1.3;
    const vhT = Math.max(7.5, apex * 1.22 + PH + 1.2); jp.vh = lerp(jp.vh, vhT, 1 - Math.exp(-dt * 3));
    const gy = h * .86, scale = (gy - 12) / jp.vh;
    const shk = an.shake > 0 ? (RND() - .5) * 8 * an.shake : 0; c.translate(0, shk);
    const sky = c.createLinearGradient(0, 0, 0, gy); sky.addColorStop(0, '#7cc0f5'); sky.addColorStop(1, '#dff1ff'); c.fillStyle = sky; c.fillRect(0, -10, w, gy + 10);
    for (const cl of CLOUDS) { const x = ((cl.x + an.T * .006 * cl.s) % 1.2 - .1) * w, y = cl.y * h, s = 18 * cl.s; c.fillStyle = 'rgba(255,255,255,.9)'; c.beginPath(); c.arc(x, y, s, 0, 6.3); c.arc(x + s, y + 4, s * .8, 0, 6.3); c.arc(x - s, y + 5, s * .7, 0, 6.3); c.fill(); }
    c.fillStyle = '#86c06c'; c.fillRect(0, gy, w, h - gy + 10); c.fillStyle = '#6aa653'; c.fillRect(0, gy, w, 3);
    ruler(c, 8, gy, scale, jp.vh, h);
    const px = w * .3;
    // 木（高さ5m）
    const tx = px + Math.max(3.4 * scale, 60); tree(c, tx, gy, TREE * scale, an.T);
    // ジャンプ
    const D = jumpDur(cm), cyc = .35 + D + .35 + .45; let t = jp.t % cyc, y = 0, pose = 0;
    if (t < .35) pose = 1; else if (t < .35 + D) { const s = (t - .35) / D; y = apex * (1 - Math.pow(2 * s - 1, 2)); pose = 2; jp.landed = false; }
    else { if (!jp.landed) { jp.landed = true; burst('jump', px, gy, 12, 'dust'); if (cm.gravityRatio > 2.5) an.shake = Math.max(an.shake, .25); } pose = t < .35 + D + .2 ? 1 : 0; }
    const hp = PH * scale;
    if (pose === 2) { c.fillStyle = 'rgba(0,0,0,.15)'; c.beginPath(); c.ellipse(px, gy + 2, Math.max(4, hp * .25) * (1 - .5 * clamp(y / (apex + .01), 0, 1)), 2.5, 0, 0, 6.3); c.fill(); }
    kid(c, px, gy - y * scale, Math.max(hp, 4), pose);
    if (apex > .05 && pose === 2) { c.setLineDash([3, 4]); c.strokeStyle = 'rgba(30,41,59,.45)'; c.beginPath(); c.moveTo(px - 24, gy - apex * scale - hp); c.lineTo(px + 24, gy - apex * scale - hp); c.stroke(); c.setLineDash([]); }
    // 犬（走る・はねる）
    const dogL = Math.max(.75 * scale, 14), hop = clamp(.12 / cm.gravityRatio, 0, jp.vh * .4);
    jp.dog += jp.dogDir * dt * Math.max(40, w * .09) * (st.paused ? 0 : 1);
    const xmin = px + 30, xmax = w - dogL * .8 - 8; if (jp.dog < 0) jp.dog = 0; if (xmin + jp.dog > xmax) { jp.dog = xmax - xmin; jp.dogDir = -1; } if (jp.dog <= 0 && jp.dogDir < 0) jp.dogDir = 1;
    const hopT = clamp(Math.sqrt(8 * hop / cm.gravity), .25, 1.6), dh = hop * scale * Math.abs(Math.sin(an.T * Math.PI / hopT));
    dogDraw(c, xmin + jp.dog, gy - dh, dogL, jp.dogDir, an.T);
    drawParts(c, 'jump');
    const nar = w < 520;
    pill(c, w, h, `🦘 ジャンプ ${fm(st.jump)} → ${fm(apex)}`, w - 8, 18, 'r', '#fde68a', nar ? 11.5 : 12.5);
    const real = cm.jumpAirSec, tag = real > 3.2 * 1.15 ? `⏩ 早送り（本当は${fsec(real)}）` : real < .9 / 1.15 ? `🐢 スロー（本当は${fsec(real)}）` : `空中 ${fsec(real)}`;
    pill(c, w, h, tag, w - 8, 44, 'r', '#e2e8f0', nar ? 10.5 : 11.5);
    const ky = gy - y * scale - Math.max(hp, 4) / 2;
    if (hp < 16) pill(c, w, h, '← 身長130cmの人', px + 8, ky, 'l', '#e2e8f0', 10);
    if (apex + PH > TREE && pose === 2 && y + PH > TREE) pill(c, w, h, '🌳 木（高さ5m）より高い！', px + 8, ky + (hp < 16 ? 24 : -hp), 'l', '#bbf7d0', 11);
    c.setTransform(1, 0, 0, 1, 0, 0);
  }

  // ---------- ② ボール ----------
  const bc = $('ckBall'), bx = bc.getContext('2d');
  const bp = { t: 0, vw: 28, landed: false, trail: [] };
  function drawBallScene(dt) {
    const [w, h, d] = fit(bc), c = bx; c.setTransform(d, 0, 0, d, 0, 0);
    const cm = calcMix(an.kd, an.mix), R = cm.ballM, nar = w < 520;
    bp.vw = lerp(bp.vw, Math.max(8, R * 1.2, st.ball * 1.12), 1 - Math.exp(-dt * 3));
    const gy = h * .84, x0 = w * .06, scale = (w * .9) / bp.vw;
    const sky = c.createLinearGradient(0, 0, 0, gy); sky.addColorStop(0, '#7cc0f5'); sky.addColorStop(1, '#e7f5ff'); c.fillStyle = sky; c.fillRect(0, 0, w, gy);
    c.fillStyle = '#86c06c'; c.fillRect(0, gy, w, h - gy); c.fillStyle = '#6aa653'; c.fillRect(0, gy, w, 3);
    // 地面のめもり
    const steps = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000]; const s0 = steps.find(s => s * scale > (nar ? 56 : 70)) || 10000;
    c.font = `700 10px ${FONT}`; c.fillStyle = '#14532d'; c.textAlign = 'center'; c.textBaseline = 'top'; c.strokeStyle = 'rgba(20,83,45,.5)';
    for (let m = s0, n = 0; scale > 0 && x0 + m * scale < w - 10 && n < 60; m += s0, n++) { const x = x0 + m * scale; c.beginPath(); c.moveTo(x, gy); c.lineTo(x, gy + 5); c.stroke(); c.fillText(fm(m), x, gy + 7); }
    // 地球での落ちる場所
    if (Math.abs(R / st.ball - 1) > .05) { const ex = x0 + st.ball * scale; c.setLineDash([4, 4]); c.strokeStyle = 'rgba(30,41,59,.6)'; c.beginPath(); c.moveTo(ex, gy); c.lineTo(ex, gy - 26); c.stroke(); c.setLineDash([]); pill(c, w, h, `地球なら${fm(st.ball)}`, ex, gy - 34, 'c', '#e2e8f0', 10); }
    const ph = Math.max(1.3 * scale, 6), hand = 1.3 * .75;
    const D = clamp(cm.ballAirSec, 1, 3.2), cyc = .45 + D + 1.2; const t = bp.t % cyc;
    let pose = 0, s = -1;
    if (t < .45) pose = 1; else if (t < .45 + D) { s = (t - .45) / D; bp.landed = false; } else s = 1;
    if (t < .05) bp.trail = [];
    kid(c, x0, gy, ph, pose === 1 ? 0 : 0, '#0ea5e9');
    if (s >= 0) {
      const bxw = R * s, byw = (R * s - R * s * s) + hand * (1 - s);
      const X = x0 + bxw * scale, Y = gy - byw * scale;
      if (s < 1) { bp.trail.push([X, Y]); if (bp.trail.length > 90) bp.trail.shift(); }
      c.fillStyle = 'rgba(255,255,255,.85)'; bp.trail.forEach((p, i) => { if (i % 3) return; c.globalAlpha = i / bp.trail.length; c.beginPath(); c.arc(p[0], p[1], 2, 0, 6.3); c.fill(); }); c.globalAlpha = 1;
      c.fillStyle = '#fff'; c.strokeStyle = '#ef4444'; c.lineWidth = 1.5; c.beginPath(); c.arc(X, Y - 4, 5, 0, 6.3); c.fill(); c.stroke();
      if (s >= 1 && !bp.landed) { bp.landed = true; burst('ball', X, gy - 4, 26, 'spark'); burst('ball', X, gy, 8, 'dust'); }
      if (s >= 1) { c.strokeStyle = '#475569'; c.lineWidth = 2; c.beginPath(); c.moveTo(X + 8, gy); c.lineTo(X + 8, gy - 30); c.stroke(); c.fillStyle = '#ef4444'; c.beginPath(); c.moveTo(X + 8, gy - 30); c.lineTo(X + 24, gy - 25); c.lineTo(X + 8, gy - 20); c.fill(); pill(c, w, h, fm(R), X + 8, gy - 46, 'c', '#fde68a', 12); }
    } else { c.fillStyle = '#fff'; c.strokeStyle = '#ef4444'; c.lineWidth = 1.5; c.beginPath(); c.arc(x0 + 4, gy - hand * scale - 4, 5, 0, 6.3); c.fill(); c.stroke(); }
    drawParts(c, 'ball');
    if (ph < 14) pill(c, w, h, '↑ 投げる人', x0 - 6, gy + 22, 'l', '#e2e8f0', 9.5);
    pill(c, w, h, `⚾ ${fm(st.ball)} → ${fm(R)}`, w - 8, 18, 'r', '#fde68a', nar ? 11.5 : 12.5);
    const real = cm.ballAirSec; pill(c, w, h, real > 3.2 * 1.15 ? `⏩ 早送り（本当は${fsec(real)}）` : real < 1 / 1.15 ? `🐢 スロー（本当は${fsec(real)}）` : `とんでいる時間 ${fsec(real)}`, w - 8, 44, 'r', '#e2e8f0', nar ? 10.5 : 11.5);
    c.setTransform(1, 0, 0, 1, 0, 0);
  }

  // ---------- ③ 体重計 ----------
  const scv = $('ckScale'), scx = scv.getContext('2d');
  const sp = { y: 0, v: 0 };
  function drawScale(dt) {
    const [w, h, d] = fit(scv), c = scx; c.setTransform(d, 0, 0, d, 0, 0);
    const cm = calcMix(an.kd, an.mix), gR = cm.gravityRatio;
    c.fillStyle = '#fef9ec'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#e7dcc4'; c.fillRect(0, h * .82, w, h * .18);
    // 体重計のしずみ（ばね）
    const target = clamp(Math.log10(gR) * 3, -3, 6); if (!st.paused) { const a = (target - sp.y) * 120 - sp.v * 9; sp.v += a * dt; sp.y += sp.v * dt; }
    const sw = Math.min(w * .5, 170), sxp = w / 2 - sw / 2, sy = h * .82 - 16 + Math.max(0, sp.y) * .7;
    c.fillStyle = '#cbd5e1'; c.beginPath(); c.roundRect ? c.roundRect(sxp, sy, sw, 20, 8) : c.rect(sxp, sy, sw, 20); c.fill();
    c.fillStyle = '#0f172a'; c.fillRect(w / 2 - 22, sy + 5, 44, 10); c.fillStyle = '#a7f3d0'; c.font = `800 8px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(nf(cm.weightKg, 1), w / 2, sy + 10.5);
    // 人
    const light = gR < .6, heavy = gR > 1.6, float = light ? (4 + 6 * Math.min(1, -Math.log10(gR))) * (1 + Math.sin(an.T * 2.2)) * .5 : 0;
    const hp = Math.min(h * .62, 150);
    kid(c, w / 2, sy - float, hp, heavy ? 1 : 0, '#a855f7');
    if (heavy) { c.fillStyle = '#7dd3fc'; for (let i = 0; i < 3; i++) { const t = (an.T * .9 + i / 3) % 1; c.globalAlpha = 1 - t; c.beginPath(); c.arc(w / 2 + hp * .2 + i * 4, sy - hp * .78 + t * 24, 3, 0, 6.3); c.fill(); } c.globalAlpha = 1; }
    if (light) { for (let i = 0; i < 4; i++) { const a = an.T * 1.5 + i * 1.57; emoji(c, '✨', w / 2 + Math.cos(a) * hp * .45, sy - hp * .6 + Math.sin(a) * hp * .25, 13); } }
    const say = heavy ? (gR > 5 ? '体がとても重い…！' : '体が重い…') : light ? (gR < .1 ? 'ふわっふわ！' : 'からだが かるい！') : 'いつもどおり';
    pill(c, w, h, '💬 ' + say, w / 2, 18, 'c', '#1e293b', 12.5, 'rgba(255,255,255,.95)');
  }
  // スロット（体重計の数字）
  const SLOT = $('ckSlot'); let slotStr = '';
  (function buildSlot() {
    let html = '';
    for (let i = 0; i < 5; i++) { if (i === 4) html += '<span class="c dot">.</span>'; html += `<span class="c"><span class="s" data-i="${i}">${['&nbsp;', 0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map(v => `<span>${v}</span>`).join('')}</span></span>`; }
    SLOT.innerHTML = html + '<span class="u">kg</span>';
  })();
  function setSlot(v) {
    const s = (Math.round(v * 10) / 10).toFixed(1), [ip, dp] = s.split('.'); const pad = ip.padStart(4, ' ');
    const str = pad + dp; if (str === slotStr) return; slotStr = str;
    SLOT.querySelectorAll('.s').forEach((el, i) => { const ch = str[i], idx = ch === ' ' ? 0 : +ch + 1; el.style.transitionDelay = (i * .07) + 's'; el.style.transform = `translateY(${-idx * 1.1}em)`; el.parentNode.classList.toggle('off', ch === ' '); });
    SLOT.setAttribute('aria-label', s + 'kg');
  }

  // ---------- ④ ロケット ----------
  const rcv = $('ckRocket'), rcx = rcv.getContext('2d');
  const rk = { t: 0, sig: '', top: 3, landed: false };
  function rocketPhase(cm) {
    const esc = cm.rocketEscapes, amax = esc ? 0 : cm.rocketMaxKm / cm.radiusKm;
    const UP = 2.8, HOLD = .5, DOWN = 2.6, REST = 1.4;
    const t = rk.t; let a = 0, ph = 'pad';
    if (esc) { if (t < .4) ph = 'pad'; else if (t < .4 + 3.4) { const u = (t - .4) / 3.4; a = 3.4 * u * u; ph = 'up'; } else { a = 9; ph = 'gone'; } }
    else { if (t < .4) ph = 'pad'; else if (t < .4 + UP) { const u = (t - .4) / UP; a = amax * (1 - (1 - u) * (1 - u)); ph = 'up'; } else if (t < .4 + UP + HOLD) { a = amax; ph = 'top'; } else if (t < .4 + UP + HOLD + DOWN) { const u = (t - .4 - UP - HOLD) / DOWN; a = amax * (1 - u * u * (3 - 2 * u)); ph = 'down'; } else { a = 0; ph = 'back'; } }
    const len = esc ? .4 + 3.4 + 1.8 : .4 + UP + HOLD + DOWN + REST;
    return { a, ph, amax, len, esc };
  }
  function drawRocket(dt) {
    const [w, h, d] = fit(rcv), c = rcx; c.setTransform(d, 0, 0, d, 0, 0);
    const cm = calcMix(an.kd, an.mix), sig = cm.escapeKms.toFixed(3);
    if (sig !== rk.sig) { rk.sig = sig; rk.t = 0; rk.landed = false; }
    const P = rocketPhase(cm); if (rk.t > P.len) { rk.t = 0; rk.landed = false; }
    const topT = P.esc ? 3.2 : P.amax * 1.35; rk.top = lerp(rk.top, topT, 1 - Math.exp(-dt * 4)); if (Math.abs(rk.top / topT - 1) > 3) rk.top = topT;
    const gy = h * .86, scale = (gy - 34) / rk.top; // 1R あたりのpx
    const bg = c.createLinearGradient(0, 0, 0, gy); bg.addColorStop(0, '#02040b'); bg.addColorStop(1, '#0b1a3a'); c.fillStyle = bg; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 70; i++) { const R = STARS[i]; c.globalAlpha = .3 + .5 * (.5 + .5 * Math.sin(an.T * 2 + R.p)); c.fillStyle = '#fff'; c.fillRect(R.x * w, R.y * gy * .95, R.s, R.s); } c.globalAlpha = 1;
    // 星（惑星）の円：半径 1R
    const pr = scale, pcx = w / 2, pcy = gy + pr;
    const atm = Math.max(2, cm.scaleHeightKm * 5 / cm.radiusKm * scale);
    c.fillStyle = 'rgba(125,211,252,.25)'; c.beginPath(); c.arc(pcx, pcy, pr + atm, 0, 6.3); c.fill();
    if (pr < 4000) { const g = c.createRadialGradient(pcx, pcy - pr * .6, 0, pcx, pcy, pr); g.addColorStop(0, '#60a5fa'); g.addColorStop(1, '#1e3a8a'); c.fillStyle = g; c.beginPath(); c.arc(pcx, pcy, pr, 0, 6.3); c.fill(); }
    else { c.fillStyle = '#1e40af'; c.fillRect(0, gy, w, h - gy); }
    c.fillStyle = '#3f9b4f'; c.beginPath(); c.ellipse(pcx, gy + 2, Math.min(w * .25, 70), 6, 0, 0, 6.3); c.fill();
    // 高さのめもり
    const steps = [10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 1e4, 2e4, 5e4, 1e5, 2e5, 5e5, 1e6]; const kmPx = scale / cm.radiusKm, s0 = steps.find(s => s * kmPx > 44) || 1e6;
    c.font = `700 10px ${FONT}`; c.fillStyle = '#94a3b8'; c.textAlign = 'left'; c.textBaseline = 'middle'; c.strokeStyle = 'rgba(148,163,184,.4)';
    c.beginPath(); c.moveTo(14, gy); c.lineTo(14, 10); c.stroke();
    for (let m = s0, n = 0; kmPx > 0 && gy - m * kmPx > 14 && n < 60; m += s0, n++) { const y = gy - m * kmPx; c.beginPath(); c.moveTo(14, y); c.lineTo(20, y); c.stroke(); c.fillText(fkm(m), 23, y); }
    // 最高点の線
    if (!P.esc) { const yT = gy - P.amax * scale; c.setLineDash([5, 5]); c.strokeStyle = 'rgba(253,224,71,.6)'; c.beginPath(); c.moveTo(w * .35, yT); c.lineTo(w * .65, yT); c.stroke(); c.setLineDash([]); }
    const ry = gy - P.a * scale - 14, rxp = pcx;
    if (P.ph === 'up' && rk.t < 1.3 && !st.paused) for (let i = 0; i < 3; i++) PARTS.push({ cv: 'rocket', x: rxp + (RND() - .5) * 6, y: ry + 18, vx: (RND() - .5) * 30, vy: 60 + RND() * 60, life: 0, max: .5 + RND() * .4, kind: 'fire', s: 2 + RND() * 2, hue: RND() });
    if ((P.ph === 'back') && !rk.landed) { rk.landed = true; burst('rocket', rxp, gy, 12, 'dust'); burst('rocket', rxp, gy - 10, 16, 'spark'); }
    drawParts(c, 'rocket');
    if (P.ph !== 'gone') {
      if (P.ph === 'down' || P.ph === 'top') { const pr2 = 18; c.strokeStyle = 'rgba(226,232,240,.8)'; c.lineWidth = 1; c.beginPath(); c.moveTo(rxp - 6, ry - 8); c.lineTo(rxp - pr2, ry - 34); c.moveTo(rxp + 6, ry - 8); c.lineTo(rxp + pr2, ry - 34); c.stroke(); for (let i = 0; i < 4; i++) { c.fillStyle = i % 2 ? '#f97316' : '#fff'; c.beginPath(); c.moveTo(rxp, ry - 34); c.arc(rxp, ry - 34, pr2, Math.PI + i * Math.PI / 4, Math.PI + (i + 1) * Math.PI / 4); c.closePath(); c.fill(); } }
      emoji(c, '🚀', rxp, ry, 28, -Math.PI / 4);
    }
    const nar = w < 520;
    pill(c, w, h, `🚀 打ち上げ 秒速${nf(VE, 1)}km`, w - 8, 18, 'r', '#bae6fd', nar ? 11 : 12);
    pill(c, w, h, `飛び出すのに必要 秒速${nf(cm.escapeKms, 1)}km`, w - 8, 44, 'r', cm.rocketEscapes ? '#bbf7d0' : '#fecaca', nar ? 11 : 12);
    const v = Math.sqrt(Math.max(0, VE * VE - cm.escapeKms * cm.escapeKms * (1 - 1 / (1 + P.a))));
    if (P.ph === 'up' || P.ph === 'top' || P.ph === 'down') pill(c, w, h, `高さ ${fkm(P.a * cm.radiusKm)}${P.ph === 'down' ? '（パラシュートで もどる）' : `・秒速${nf(v, 1)}km`}`, w / 2, Math.min(gy - 10, ry + 34), 'c', '#fde68a', nar ? 10.5 : 11.5);
    if (P.ph === 'gone') pill(c, w, h, '🌌 宇宙へ飛び出した！', w / 2, h * .4, 'c', '#bbf7d0', 15);
    if (P.ph === 'back') pill(c, w, h, `高さ${fkm(cm.rocketMaxKm)}まで上がって、もどってきた`, w / 2, h * .4, 'c', '#fecaca', nar ? 12 : 14);
    c.setTransform(1, 0, 0, 1, 0, 0);
  }

  // ---------- ⑤ 地平線 ----------
  const hcv = $('ckHor'), hcx = hcv.getContext('2d');
  let boatT = 0;
  function drawHor(dt) {
    const [w, h, d] = fit(hcv), c = hcx; c.setTransform(d, 0, 0, d, 0, 0);
    const cm = calcMix(an.kd, an.mix), nar = w < 520;
    const e = clamp(w * .035, 16, 28), cpx = Math.pow(.62 * w, 2) / (20 * e), Rp = cpx * an.kd;
    const ox = w * .12, topY = h * .52, ccx = ox, ccy = topY + Rp;
    const sky = c.createLinearGradient(0, 0, 0, h); sky.addColorStop(0, '#6db6f2'); sky.addColorStop(1, '#e6f4ff'); c.fillStyle = sky; c.fillRect(0, 0, w, h);
    // 空気の層（イメージ）
    const band = clamp(22 * Math.pow(cm.scaleHeightKm / HE, .5), 3, h * .45);
    const ag = c.createRadialGradient(ccx, ccy, Rp, ccx, ccy, Rp + band); ag.addColorStop(0, 'rgba(59,130,246,.45)'); ag.addColorStop(1, 'rgba(59,130,246,0)');
    c.fillStyle = ag; c.beginPath(); c.arc(ccx, ccy, Rp + band, 0, 6.3); c.fill();
    // 海
    const sea = c.createLinearGradient(0, topY, 0, h); sea.addColorStop(0, '#2b7bd6'); sea.addColorStop(1, '#123e7a'); c.fillStyle = sea; c.beginPath(); c.arc(ccx, ccy, Rp, 0, 6.3); c.fill();
    for (let i = 0; i < 6; i++) { const a = -Math.PI / 2 + (i * .12 + an.T * .01) % .7; c.strokeStyle = 'rgba(255,255,255,.25)'; c.beginPath(); c.arc(ccx, ccy, Rp - 6 - i * 5, a, a + .05); c.stroke(); }
    // 見る人（めやす：絵は目の高さを大きくかいています）
    const eyeY = topY - e;
    c.fillStyle = '#a16207'; c.fillRect(ox - 14, topY - 3, 28, 6);
    kid(c, ox, topY - 2, e * 1.15, 0, '#f97316');
    // 地平線の点
    const th = Math.acos(Rp / (Rp + e)), hx = ccx + Rp * Math.sin(th), hy = ccy - Rp * Math.cos(th);
    const dx = hx - ox, dy = hy - eyeY, L = Math.hypot(dx, dy), ux = dx / L, uy = dy / L;
    c.setLineDash([5, 5]); c.strokeStyle = 'rgba(15,23,42,.7)'; c.lineWidth = 1.4; c.beginPath(); c.moveTo(ox, eyeY); c.lineTo(ox + ux * w * 2, eyeY + uy * w * 2); c.stroke(); c.setLineDash([]);
    c.fillStyle = '#facc15'; c.beginPath(); c.arc(hx, hy, 4 + Math.sin(an.T * 5), 0, 6.3); c.fill();
    // 船（地平線の向こうへ）
    if (!st.paused) boatT += dt; const maxA = Math.min(th * 2.1, Math.asin(clamp((w - ox - 10) / Rp, 0, 1)) || th * 2);
    const ba = th * .25 + ((boatT / 7) % 1) * (maxA - th * .25), bxp = ccx + Rp * Math.sin(ba), byp = ccy - Rp * Math.cos(ba);
    c.save();
    // 見えるのは、地平線より手前 or 視線より上の部分
    c.beginPath(); c.moveTo(ox, eyeY); c.lineTo(ox + ux * w * 3, eyeY + uy * w * 3); c.lineTo(ox + ux * w * 3 + uy * w * 3, eyeY + uy * w * 3 - ux * w * 3); c.lineTo(ox + uy * w * 3, eyeY - ux * w * 3); c.closePath();
    if (ba < th) { c.rect(0, 0, w, h); }
    c.clip();
    c.translate(bxp, byp); c.rotate(ba); const bs = clamp(e * .9, 14, 24);
    c.fillStyle = '#7c2d12'; c.beginPath(); c.moveTo(-bs * .6, -bs * .1); c.lineTo(bs * .6, -bs * .1); c.lineTo(bs * .42, bs * .25); c.lineTo(-bs * .42, bs * .25); c.closePath(); c.fill();
    c.fillStyle = '#fff'; c.beginPath(); c.moveTo(0, -bs * .15); c.lineTo(0, -bs * 1.2); c.lineTo(bs * .5, -bs * .2); c.closePath(); c.fill();
    c.fillStyle = '#ef4444'; c.beginPath(); c.moveTo(0, -bs * 1.2); c.lineTo(bs * .25, -bs * 1.1); c.lineTo(0, -bs); c.fill();
    c.restore();
    pill(c, w, h, `地平線まで 約${fkm(cm.horizonKm)}`, hx, hy - 22, 'c', '#fde68a', nar ? 11.5 : 12.5);
    pill(c, w, h, `いまの地球なら 約${fkm(Math.sqrt(2 * RM * EYE))}`, w - 8, 18, 'r', '#e2e8f0', nar ? 10.5 : 11.5);
    pill(c, w, h, `空気の層（イメージ） 高さのめやす ${fkm(cm.scaleHeightKm)}`, w - 8, 44, 'r', '#bfdbfe', nar ? 10.5 : 11.5);
    pill(c, w, h, '※ 地面の丸みと目の高さは大きくかいています', 8, h - 14, 'l', '#e2e8f0', nar ? 9.5 : 10);
  }

  // ---------- 文字の更新 ----------
  const CMPB = ['moon', 'mars', 'saturn', 'jupiter'];
  function noteText(c, mode) {
    const k = c.k;
    if (Math.abs(k - 1) < .005) return '🌍 いまの地球です。スライダーを右へ動かすと大きく、左へ動かすと小さくなります。A と B をくらべてみましょう。';
    if (mode === 'A') return k > 1
      ? `🪨 同じ岩のまま${kTxt(k)}になると、重さは${bai(c.massRatio)}、表面の重力は${bai(c.gravityRatio)}。体がとても重く感じて、ジャンプは${fm(c.jumpM)}しか上がれません。宇宙へ飛び出すには秒速${nf(c.escapeKms, 1)}kmが必要です。`
      : `🪨 同じ岩のまま${kTxt(k)}になると、重さは${bai(c.massRatio)}、重力も${bai(c.gravityRatio)}に。体がかるく、ジャンプで${fm(c.jumpM)}も上がれます。そのかわり、空気が宇宙へにげやすくなります。`;
    return k > 1
      ? `🎈 重さはそのままで${kTxt(k)}にふくらむと、中身がスカスカになり、表面の重力は${bai(c.gravityRatio)}。ジャンプで${fm(c.jumpM)}も上がれます。空気も宇宙へにげやすくなります。`
      : `🎈 重さはそのままで${kTxt(k)}にちぢむと、中身がぎゅっとつまり、表面の重力は${bai(c.gravityRatio)}。体がとても重く感じます。`;
  }
  function ui() {
    const cm = calcMix(an.kd, an.mix), ct = calc(st.k, st.mode);
    $('ckKv').textContent = kTxt(an.kd);
    $('ckD').textContent = fkm(cm.diameterKm); $('ckDs').textContent = `いまの地球の${kTxt(an.kd)}・${cm.nearest}${Math.abs(Math.log(cm.nearestRatio)) < .06 ? 'と同じくらい' : 'に近い'}`;
    $('ckM').textContent = 'いまの地球の' + bai(cm.massRatio); $('ckMs').textContent = `木星の${cm.massJupiter >= .1 ? nf(cm.massJupiter, 2) + '倍' : bai(cm.massJupiter)}`;
    $('ckG').textContent = nf(cm.gravity, cm.gravity < 1 ? 3 : cm.gravity < 10 ? 2 : 1) + 'm/s²'; $('ckGs').textContent = 'いまの地球の' + bai(cm.gravityRatio);
    $('ckR').textContent = nf(cm.densityKgM3, cm.densityKgM3 < 10 ? 2 : 0) + 'kg/m³'; $('ckRs').textContent = an.mix < .5 ? '同じ岩なので、いまの地球と同じ' : `いまの地球の${bai(cm.densityKgM3 / RHO)}`;
    $('ckNote').textContent = noteText(cm, st.mode);
    $('ckJv').textContent = fm(st.jump); $('ckBv').textContent = fm(st.ball); $('ckWv').textContent = st.w + 'kg';
    $('ckJ').textContent = fm(cm.jumpM); $('ckJs').textContent = `地球では${fm(st.jump)}`;
    $('ckJt').textContent = fsec(cm.jumpAirSec); $('ckJts').textContent = `地球では${fsec(2 * Math.sqrt(2 * st.jump / GE))}`;
    $('ckB').textContent = fm(cm.ballM); $('ckBs').textContent = `地球では${fm(st.ball)}`;
    $('ckBt').textContent = fsec(cm.ballAirSec); $('ckBts').textContent = '同じ速さ・同じ角度（45度）で投げたとき';
    setSlot(ct.weightKg);
    $('ckCmp').innerHTML = CMPB.map(k => `<div>${BODY[k].e} ${BODY[k].n}なら<b>${nf(st.w * BODY[k].g / 9.8, 1)}kg</b></div>`).join('');
    $('ckWnote').textContent = `⚖ 地球で${st.w}kgの人は、ここでは体重計が約${nf(ct.weightKg, 1)}kgをさします。体の重さ（質量）は${st.w}kgのまま。体重計は「星に引っぱられる力」をはかっているので、数字が変わります。（月・火星・土星・木星は NASA の資料の重力で計算）`;
    $('ckV').textContent = `秒速${nf(cm.escapeKms, 1)}km`; $('ckVs').textContent = `いまの地球は秒速${nf(VE, 1)}km`;
    $('ckRk').textContent = ct.rocketEscapes ? '🌌 飛び出せる' : '↩ もどってくる'; $('ckRks').textContent = ct.rocketEscapes ? (Math.abs(st.k - 1) < .005 ? 'ちょうど、ぎりぎり' : '必要な速さより速い') : `高さ約${fkm(ct.rocketMaxKm)}まで上がって落ちてくる`;
    $('ckAe').textContent = bai(cm.escapeRatio);
    $('ckH').textContent = '約' + fkm(cm.horizonKm); $('ckHs').textContent = `いまの地球なら約${fkm(Math.sqrt(2 * RM * EYE))}`;
    $('ckA').textContent = '約' + fkm(cm.scaleHeightKm); $('ckAs').textContent = 'この高さ上がるごとに、空気のこさが約0.37倍に（いまの地球は8.5km）';
    document.querySelectorAll('#ckMode button').forEach(b => b.classList.toggle('on', b.dataset.m === st.mode));
    document.querySelectorAll('#ckPre button').forEach(b => b.classList.toggle('on', Math.abs(+b.dataset.k / st.k - 1) < .01));
    $('ckPlay').textContent = st.paused ? '▶ 再生' : '⏸ 一時停止';
    $('ckTour').textContent = st.tour ? '⏹ ツアーをとめる' : '🎬 0.1倍→10倍 ツアー';
    if (document.activeElement !== $('ckK')) $('ckK').value = k2v(st.k);
  }

  // ---------- トースト ----------
  let toastUntil = -1;
  function toast(s, sec) { $('ckToast').textContent = s; toastUntil = an.T + (sec || 2.2); $('ckToast').classList.add('show'); }

  // ---------- 動かす ----------
  function setK(k, fromTour) { st.k = clamp(k, KMIN, KMAX); if (!fromTour) st.tour = false; dirty = true; }
  function sim(dt) {
    if (st.paused) return;
    an.T += dt; jp.t += dt; bp.t += dt; rk.t += dt;
    if (st.tour) { st.tourT += dt; const u = clamp(st.tourT / 16, 0, 1); setK(KMIN * Math.pow(KMAX / KMIN, ease(u)), true); if (u >= 1) { st.tour = false; dirty = true; } }
    const kOld = an.kd;
    an.kd = Math.exp(lerp(Math.log(an.kd), Math.log(st.k), 1 - Math.exp(-dt * 5)));
    an.kc = Math.exp(lerp(Math.log(an.kc), Math.log(an.kd), 1 - Math.exp(-dt * 1.6)));
    an.mix = lerp(an.mix, st.mode === 'B' ? 1 : 0, 1 - Math.exp(-dt * 4)); if (Math.abs(an.mix - (st.mode === 'B' ? 1 : 0)) < 1e-3) an.mix = st.mode === 'B' ? 1 : 0;
    if (Math.abs(Math.log(an.kd / st.k)) < 1e-4) an.kd = st.k;
    // 惑星の大きさを通りすぎたとき
    let hit = null;
    for (const m of MILES) { const r = BODY[m].d / DE; if ((kOld - r) * (an.kd - r) < 0 || (an.kd === r && kOld !== r)) hit = m; }
    if (an.kd >= KMAX - 1e-6 && kOld < KMAX - 1e-6) hit = 'max';
    if (hit) {
      toast(hit === 'max' ? '🪐 10倍！ 土星より大きく、木星（地球の約11.2倍）まで あと少し' : MILE_TXT[hit]);
      const [w, h] = [cv.clientWidth || 600, cv.clientHeight || 375], gh = h * .6, base = Math.min(w * .3, gh * .36), r = base * an.kd / Math.max(an.kc, 1);
      for (let i = 0; i < 36; i++) { const a = RND() * 6.283; burst('main', w * .5 + Math.cos(a) * r, gh * .53 + Math.sin(a) * r, 1, 'spark'); }
      an.shake = Math.max(an.shake, .45);
    }
    an.shake = Math.max(0, an.shake - dt * 1.8);
    stepParts(dt);
    if (toastUntil >= 0 && an.T > toastUntil) { toastUntil = -1; $('ckToast').classList.remove('show'); }
    dirty = true;
  }
  let lastDt = 1 / 60;
  function drawAll(force) {
    const dt = st.paused ? 0 : lastDt;
    if (force || onScreen(cv)) drawMain(dt);
    if (force || onScreen(jc)) drawJump(dt);
    if (force || onScreen(bc)) drawBallScene(dt);
    if (force || onScreen(scv)) drawScale(dt);
    if (force || onScreen(rcv)) drawRocket(dt);
    if (force || onScreen(hcv)) drawHor(dt);
    if (dirty) { ui(); dirty = false; }
  }
  let tPrev = performance.now();
  function loop(now) { const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now; lastDt = dt; sim(dt); drawAll(false); requestAnimationFrame(loop); }

  // ---------- 操作 ----------
  $('ckK').addEventListener('input', e => setK(v2k(+e.target.value)));
  $('ckMode').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || b.dataset.m === st.mode) return; st.mode = b.dataset.m; an.shake = .35; toast(st.mode === 'A' ? '🪨 A：同じ岩のまま大きくなる' : '🎈 B：重さはそのままでふくらむ', 1.8); dirty = true; });
  $('ckPre').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setK(+b.dataset.k); });
  $('ckTour').addEventListener('click', () => { if (st.tour) { st.tour = false; } else { st.tour = true; st.tourT = 0; st.paused = false; st.k = KMIN; } dirty = true; });
  $('ckPlay').addEventListener('click', () => { st.paused = !st.paused; tPrev = performance.now(); dirty = true; });
  $('ckJin').addEventListener('input', e => { st.jump = +e.target.value / 100; dirty = true; });
  $('ckBin').addEventListener('input', e => { st.ball = +e.target.value; dirty = true; });
  $('ckWin').addEventListener('input', e => { st.w = +e.target.value; dirty = true; });
  const bar = $('ckBar'), barHome = bar.parentNode, barNext = bar.nextSibling;
  $('ckFs').addEventListener('click', () => {
    const el = $('ckStage');
    if (document.fullscreenElement) document.exitFullscreen && document.exitFullscreen();
    else if (el.requestFullscreen) el.requestFullscreen().catch(() => {});
    else if (el.webkitRequestFullscreen) el.webkitRequestFullscreen();
  });
  document.addEventListener('fullscreenchange', () => {
    const fs = !!document.fullscreenElement; $('ckFs').textContent = fs ? '✕ もどる' : '⛶ 全画面';
    if (fs) $('ckStage').insertBefore(bar, $('ckStage').firstChild); else barHome.insertBefore(bar, barNext);
  });
  function setTop() { const hd = document.querySelector('.site-header'); document.documentElement.style.setProperty('--ck-top', ((hd ? hd.offsetHeight : 56) + 6) + 'px'); }
  setTop(); window.addEventListener('resize', setTop);

  // ---------- シェア ----------
  function shareText() {
    const c = calc(st.k, st.mode);
    return `🌍地球が${kTxt(st.k)}の大きさになったら（${st.mode === 'A' ? '同じ岩のまま' : '重さはそのまま'}）→ 重力は${bai(c.gravityRatio)}、体重${st.w}kgの人は体重計で${nf(c.weightKg, 1)}kg、ジャンプ${fm(st.jump)}は${fm(c.jumpM)}に！ ロケットは${c.rocketEscapes ? '宇宙へ飛び出せる' : 'もどってくる'}🚀`;
  }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); toast('コピーしました', 1.6); } catch (e) { toast('コピーできませんでした', 1.6); } });

  // ---------- はじめる ----------
  ui(); drawAll(true);
  requestAnimationFrame(loop);
  window.__t = {
    step(sec) { const p = st.paused; st.paused = false; const n = Math.max(1, Math.round(sec * 60)); for (let i = 0; i < n; i++) { lastDt = sec / n; sim(sec / n); } st.paused = p; lastDt = 1 / 60; dirty = true; drawAll(true); },
    set(o) {
      o = o || {};
      if (o.mode != null && (o.mode === 'A' || o.mode === 'B')) st.mode = o.mode;
      if (o.k != null) setK(+o.k);
      if (o.jumpCm != null) { st.jump = clamp(Math.round(+o.jumpCm), 10, 60) / 100; $('ckJin').value = st.jump * 100; }
      if (o.ballM != null) { st.ball = clamp(Math.round(+o.ballM), 5, 50); $('ckBin').value = st.ball; }
      if (o.w != null) { st.w = clamp(Math.round(+o.w), 15, 80); $('ckWin').value = st.w; }
      if (o.paused != null) st.paused = !!o.paused;
      if (o.tour === true) { st.tour = true; st.tourT = 0; st.k = KMIN; } else if (o.tour === false) st.tour = false;
      if (o.snap !== false) { an.kd = st.k; an.kc = st.k; an.mix = st.mode === 'B' ? 1 : 0; for (const id in LX) delete LX[id]; }
      dirty = true; drawAll(true);
    },
    get s() {
      return { k: st.k, mode: st.mode, kShown: an.kd, camera: an.kc, mix: an.mix, paused: st.paused, tour: st.tour, T: an.T, jumpCm: st.jump * 100, ballM: st.ball, w: st.w,
        slot: slotStr, toast: toastUntil >= 0 ? $('ckToast').textContent : '', rocketPhase: rocketPhase(calcMix(an.kd, an.mix)).ph, particles: PARTS.length, calc: calc(st.k, st.mode), share: shareText() };
    },
    calc,
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    ld_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": url, "description": DESC,
              "applicationCategory": "EducationalApplication", "operatingSystem": "Any", "inLanguage": "ja", "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}}
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "ホーム", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": NAME, "item": url}]}
    ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a}</dd>" for q, a in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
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
<meta property="og:title" content="{esc(OG_T.replace(chr(10), ''))}">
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
    <p class="lead">{esc(LEAD)}</p>
    <p class="ck-note" style="font-weight:400">{esc(NOTE)}</p>
  </div>
{BODY}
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

<script>{JS}</script>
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
    for m in "AB":
        for k in (1, 2, 10):
            c = calc(k, m)
            rk = "脱出" if c["esc"] else f"最高{c['rmax']:.0f}km"
            print(f"  {m} {k}倍: g={c['g']:.3f} 体重30kg→{c['w']:.1f} ジャンプ30cm→{fm(c['jump'])} 脱出{c['vesc']:.2f}km/s 地平線{c['hor']:.2f}km 空気層{c['sh']:.2f}km ロケット{rk}")
