# -*- coding: utf-8 -*-
"""ブラックホールに近づいたら・落ちたらシミュレーター（2026-12-03・リクエスト「ブラックホール」）
   sims/black-hole-ochiru/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_black_hole_ochiru.py
   既存の sims/black-hole/（光の曲がり）とは別物。近づいたときの時間の遅れ・潮汐力・落下を体験する。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "black-hole-ochiru"
NAME = "ブラックホールに近づいたら・落ちたらシミュレーター"
CAT = "ふしぎ・現象"
TITLE = "ブラックホールに近づいたら・落ちたらどうなる？シミュレーター｜時間の遅れ・スパゲッティ化・事象の地平面｜シミュラボ"
DESC = ("恒星質量・いて座A*・M87*の3つのブラックホールに宇宙船で近づいて、時間の遅れ、頭と足の重力の差（潮汐力・スパゲッティ化）、"
        "事象の地平面に落ちるようすをアニメーションで確かめるシミュレーター。シュバルツシルト半径 rs＝2GM/c² から、その場で計算します。")
OG_T = "ブラックホールに近づいたら・落ちたらどうなる？シミュレーター"
OG_D = "宇宙船で近づくと、時計がおそくなり、体が引きのばされる。落ちる人と遠くで見る人のちがいをならべて見られます。"
H1 = "ブラックホールに近づいたら・落ちたら<br>どうなる？シミュレーター"
LEAD = ("宇宙船でブラックホールに近づいてみましょう。近づくほど時計の進み方がおそくなり、頭と足を引っぱる重力の差が大きくなります。"
        "さいごに「落ちてみる」をおすと、落ちる人から見たようすと、遠くから見たようすを、ならべて見られます。")
NOTE = ("💌 このシミュレーターは、リクエスト「ブラックホール」から作りました。数字は、回転していないブラックホール（シュバルツシルト解）の式で計算しています。"
        "絵は「それらしく見える表現」で、光の道すじを1本ずつ正確に追いかけた映像（光線追跡）ではありません。")

# ---------- 定数（JS と同じ値。表の数字はここで計算して本文に入れる） ----------
G_ = 6.67430e-11          # 万有引力定数 m^3 kg^-1 s^-2（CODATA）
C_ = 299792458.0          # 光の速さ m/s（定義値）
MS_ = 1.98841e30          # 太陽の質量 kg（IAU 2015 B3 の (GM)☉=1.3271244e20 を G で割った値）
G0_ = 9.80665             # 標準重力加速度 m/s^2
R_EARTH_ = 6378.1         # 地球の赤道半径 km（IAU 2015 B3）
R_SUN_ = 695700.0         # 太陽の半径 km（IAU 2015 B3）
AU_ = 149597870.7         # 天文単位 km（IAU 2012 B2）
H_ = 1.5                  # 表で使う身長 m
LIMIT_ = 10               # スパゲッティ化の目安（地球の重力の何倍か）
PRESETS = [("恒星質量（例）", 10), ("いて座A*", 4.0e6), ("M87*", 6.5e9)]


def _sig(v, n): return float(f"{v:.{n}g}")
def _f(x): return f"{x:,.6g}"


def jp(v, n=3):
    s = _sig(v, n)
    for unit, name in ((1e16, "京"), (1e12, "兆"), (1e8, "億"), (1e4, "万")):
        if s >= unit: return _f(s / unit) + name
    return _f(s)


def fmt_t(s):
    if s < 1e-3: return f"{_sig(s * 1e6, 3):g}マイクロ秒"
    if s < 1: return f"{_sig(s * 1e3, 3):g}ミリ秒"
    if s < 60: return f"{_sig(s, 3):g}秒"
    if s < 3600: return f"{int(s // 60)}分{int(s % 60)}秒"
    if s < 172800: return f"{_sig(s / 3600, 3):g}時間"
    return f"{_sig(s / 86400, 3):g}日"


def bai(v):
    if v >= 1000: return "約" + jp(v, 2) + "倍"
    if v >= 0.001: return f"約{_sig(v, 2):g}倍"
    return "約" + jp(1 / v, 2) + "分の1"


def table_html():
    cols = []
    for name, m in PRESETS:
        M = m * MS_
        rs = 2 * G_ * M / C_ ** 2
        km = rs / 1000
        if km < R_EARTH_ / 2: size = f"直径 約{_sig(2 * km, 2):g}km"
        elif km < AU_ / 2: size = f"太陽の半径の約{jp(km / R_SUN_, 2)}倍"
        else: size = f"太陽から地球までの距離の約{jp(km / AU_, 3)}倍"
        tide = 2 * G_ * M * H_ / rs ** 3 / G0_
        rl = (2 * G_ * M * H_ / (LIMIT_ * G0_)) ** (1 / 3)
        xs = rl / rs
        sp = (f"地平面の外（rsの約{_sig(xs, 3):g}倍・中心から約{jp(rl / 1000, 3)}km）" if xs > 1
              else f"地平面の内がわ（rsの約{_sig(xs, 2):g}倍）")
        cols.append({
            "name": name, "m": ("太陽の10倍" if m == 10 else f"太陽の約{jp(m, 3)}倍"),
            "rs": f"約{jp(km, 3)}km", "size": size, "tide": "地球の重力の" + bai(tide), "sp": sp,
            "tau": "約" + fmt_t(math.pi * G_ * M / C_ ** 3),
        })
    rows = [("重さ", "m"), ("シュバルツシルト半径（rs）", "rs"), ("大きさのめやす", "size"),
            ("地平面での、頭と足の重力の差", "tide"), ("スパゲッティ化がはじまる場所（目安）", "sp"),
            ("地平面から中心までの時間（最長）", "tau")]
    th = "".join(f"<th>{c['name']}</th>" for c in cols)
    body = "".join("<tr><td><b>" + lab + "</b></td>" + "".join(f"<td>{c[k]}</td>" for c in cols) + "</tr>" for lab, k in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th></th>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def m_crit():
    """地平面での頭と足の差が、ちょうど目安（10倍）になる重さ（太陽の何倍か）"""
    return math.sqrt(H_ * C_ ** 6 / (4 * LIMIT_ * G0_)) / G_ / MS_


FAQ = [
    ("ブラックホールに落ちたら、どうなりますか？",
     "落ちる人の時計では、短い時間で事象の地平面を通りすぎ、そのまま中心に向かいます。地平面には壁や目印はありません。"
     "いっぽう、遠くから見ている人には、落ちる人が地平面の手前でだんだんおそくなり、赤く暗くなって見えなくなっていきます。"
     "また、軽いブラックホールでは、地平面に着くずっと前に、体がたてに引きのばされてしまいます（スパゲッティ化）。"),
    ("スパゲッティ化とは何ですか？",
     "ブラックホールに足を向けて近づくと、足のほうが頭より中心に近いので、足が強く引っぱられます。この「頭と足の重力の差」を潮汐力（ちょうせきりょく）といいます。"
     "差が大きくなると、体はたてに引きのばされ、横からはおしつぶされて、スパゲッティのように細長くなると考えられています。"),
    ("なぜ、大きいブラックホールのほうが、地平面で引きのばされないのですか？",
     "頭と足の重力の差は「重さ ÷ 距離の3乗」に比例します。いっぽう、地平面の半径（rs）は重さに比例して大きくなります。"
     "そのため、地平面での差は「重さの2乗」に反比例し、重さが10倍になると、地平面での差は100分の1になります。重いブラックホールほど、地平面のあたりの重力の変わり方はゆるやかです。"),
    ("ブラックホールの近くでは、なぜ時間がおそく進むのですか？",
     "アインシュタインの一般相対性理論では、重力が強い場所ほど、時間の進み方がおそくなります。回転していないブラックホールでは、"
     "中心から距離 r の場所に止まっている時計は、遠くの時計の √(1 − rs ÷ r) 倍の速さで進みます。これは地球でもごくわずかに起きていて、GPS衛星の時計はそのぶんを直しています。"),
    ("事象の地平面と光子球は、何がちがいますか？",
     "事象の地平面（rs）は、そこより内がわからは光も出てこられない境目です。光子球（rsの1.5倍）は、光がブラックホールのまわりを円をえがいて回れる場所です。"
     "ただし、この回り方は不安定で、少しでもずれると、光は中に落ちるか、外に飛んでいきます。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "大きさ・時間の遅れ・頭と足の重力の差・落ちるのにかかる時間は、回転していないブラックホール（シュバルツシルト解）の式で計算しています。"
     "絵（降着円盤・星のゆがみ・色）は、ふんいきを伝えるための表現です。本物のブラックホールの多くは回転していて、まわりのガスは高温で強い光や放射線を出しています。"
     "また、体がたえられる限界を「地球の重力の10倍の差」としているのは、このシミュレーターの目安です。"),
    ("いて座A*やM87*の重さは、どうやって分かったのですか？",
     "まわりを回る星やガスの動き、そして「イベント・ホライズン・テレスコープ（EHT）」という地球サイズの電波望遠鏡で撮影した影の大きさなどから求められています。"
     "このページでは、国立天文台などが発表した数字（いて座A*は太陽の約400万倍・地球から約2万7000光年、M87*は太陽の約65億倍・地球から約5500万光年）を使っています。"),
]
REL = [("black-hole", "🕳️", "ブラックホール 光の曲がり シミュレーター"), ("gravity", "🌌", "重力シミュレーター"),
       ("solar-system", "🪐", "太陽系シミュレーター"), ("galaxy-collision", "🌌", "銀河衝突シミュレーター")]

ARTICLE = f"""
<h2>このシミュレーターのしくみ</h2>
<p>ブラックホールは、重力がとても強く、ある境目より内がわからは光も出てこられない天体です。この境目を<b>事象の地平面</b>、その半径を<b>シュバルツシルト半径（rs）</b>といいます。</p>
<p>このページでは、回転していないブラックホール（シュバルツシルト解）の式を使って、次の3つを計算しています。</p>
<ul>
<li><b>大きさ</b>：rs ＝ 2GM ÷ c²。太陽1個ぶんの重さで約{2 * G_ * MS_ / C_ ** 2 / 1000:.2f}kmです。重さが2倍になると、rsも2倍になります。</li>
<li><b>時間の遅れ</b>：中心から距離 r の場所に止まっている人の時計は、遠くの時計の √(1 − rs ÷ r) 倍の速さで進みます。</li>
<li><b>頭と足の重力の差（潮汐力）</b>：身長 h の人では、およそ 2GMh ÷ r³ です。</li>
</ul>
<p>G は万有引力定数（6.67430×10⁻¹¹ m³/(kg·s²)）、c は光の速さ（秒速299,792,458m）、M はブラックホールの重さです。太陽の重さは 1.98841×10³⁰kg として計算しています。</p>

<h2>3つのブラックホールをくらべる</h2>
<p>身長150cmの人が、足をブラックホールに向けて近づく場合の数字です。</p>
{table_html()}
<p>頭と足の重力の差は「重さ ÷ 距離の3乗」に比例し、rs は重さに比例します。そのため、地平面での差は「重さの2乗」に反比例します。重いブラックホールほど、地平面を通るときには何も感じません。</p>
<p>このシミュレーターでは「頭と足の差が地球の重力の10倍をこえたら、体はたえられない」と考えて、そこから内がわを<b>スパゲッティ化ゾーン</b>としています。10倍は目安で、正確な限界ではありません。ただし、差は距離の3乗で変わるので、目安を1倍や100倍に変えても、境目の場所は2倍ほどしか動きません。この目安では、太陽の約{jp(m_crit(), 3)}倍より重いブラックホールなら、スパゲッティ化の前に地平面を通りすぎます。</p>

<h2>落ちる人と、遠くで見ている人のちがい</h2>
<ul>
<li><b>落ちる人</b>：自分の時計では、かぎられた時間で地平面を通りすぎます。通りすぎたあとは、どれだけエンジンをふかしても中心に向かいます。地平面から中心までの時間は、落ち方によって少し変わりますが、どんなに長くても πGM ÷ c³ です。</li>
<li><b>遠くで見ている人</b>：落ちる人から出た光は、地平面に近いほど、ぬけ出すのに時間がかかり、波長がのびて（赤くなって）暗くなります。そのため、落ちる人は地平面の手前で止まったように見え、やがて見えなくなります。地平面をこえるところは、いつまで待っても見えません。</li>
</ul>
<p>どちらかがまちがっているのではなく、見る立場によって時間の進み方がちがう、というのが相対性理論の考え方です。</p>
<p>「落ちてみる」は、宇宙船の場所で止まった状態から、手をはなしてまっすぐ落ちる計算です。「遠くから見ると」の時計は、遠くの人の時間（シュバルツシルト座標の時間）で、光が目に届くまでの時間は入れていません。</p>

<h2>ためしてみたいこと</h2>
<ul>
<li><b>距離を「1.01倍」にして、時計を見る</b>：宇宙船の時計は、遠くの時計の約10分の1の速さでしか進みません。どのブラックホールでも、rs の何倍かが同じなら、時間の遅れは同じです。</li>
<li><b>恒星質量をえらんで、遠くから近づける</b>：rs の100倍よりずっと手前で、宇宙飛行士がのびはじめます。</li>
<li><b>M87* をえらんで、地平面のすぐ外まで近づける</b>：時間はおそくなりますが、宇宙飛行士の形は変わりません。</li>
<li><b>重さのスライダーを動かす</b>：スパゲッティ化がはじまる場所が、地平面の外から内がわに入るところをさがしてみましょう。</li>
<li><b>3つのブラックホールで「落ちてみる」</b>：地平面から中心までの時間が、1秒よりずっと短い時間から、半日以上まで変わります。</li>
</ul>

<h2>絵について（本物とのちがい）</h2>
<ul>
<li><b>降着円盤</b>：ブラックホールのまわりを回りながら落ちていくガスの円盤です。回転していないブラックホールでは、rs の3倍より内がわでは安定して回りつづけられないので、円盤の内がわのふちを rs の3倍にしています。そこでのガスの速さは光の速さの半分です。こちらに近づいてくる側（左）が明るく見えるようにしています。</li>
<li><b>円盤の奥がわが上に持ち上がって見える</b>：重力で光が曲がるためです。この絵では、弱い重力のときに使う簡単な式（点レンズの近似）で場所をずらしています。背景の星がのびて見えるのも同じ式です。</li>
<li><b>黒い丸のまわりの細い光の輪</b>：光子球のあたりを回ってきた光が見えるところで、遠くから見ると rs の約2.6倍の大きさになります。</li>
<li><b>考えていないこと</b>：ブラックホールの回転、円盤の熱や放射線、宇宙船がその場に止まるために必要な力は入れていません。じっさいの降着円盤はとても高温で、近づくことはできません。宇宙船や宇宙飛行士は、見やすいように大きくかいています。</li>
</ul>
"""

REFS = [
    "国立天文台「天の川銀河中心のブラックホールの撮影に初めて成功」（2022年5月12日）https://www.nao.ac.jp/news/science/2022/20220512-eht.html （いて座A*：太陽の400万倍・地球から約2万7000光年）",
    "国立天文台「史上初、ブラックホールの撮影に成功 ― 地球サイズの電波望遠鏡で、楕円銀河M87に潜む巨大ブラックホールに迫る」（2019年4月10日）https://www.nao.ac.jp/news/science/2019/20190410-eht.html （M87：太陽の65億倍・地球から5500万光年）",
    "ESO “Astronomers reveal first image of the black hole at the heart of our galaxy” (eso2208-eht-mw, 2022-05-12)／“Astronomers Capture First Image of a Black Hole” (eso1907, 2019-04-10)（イベント・ホライズン・テレスコープの発表。上の2つと同じ数字）",
    "NASA Science “New NASA Black Hole Visualization Takes Viewers Beyond the Brink” (2024-05-06) https://science.nasa.gov/supermassive-black-holes/new-nasa-black-hole-visualization-takes-viewers-beyond-the-brink/ （スパゲッティ化、遠くからは地平面の手前で止まって見えること）",
    "NASA Science “Black Hole Anatomy” https://science.nasa.gov/universe/black-holes/anatomy/ （事象の地平面・降着円盤・近づく側が明るく見えること）／“Black Hole Types” https://science.nasa.gov/universe/black-holes/types/ （恒星質量・超大質量ブラックホールの重さのはんい）",
    "NIST “CODATA Value: Newtonian constant of gravitation”（G＝6.67430×10⁻¹¹ m³ kg⁻¹ s⁻²）／IAU 2015 Resolution B3（太陽の半径 6.957×10⁸m、(GM)☉＝1.3271244×10²⁰ m³/s²、地球の赤道半径 6.3781×10⁶m）",
    "Misner, C. W., Thorne, K. S. & Wheeler, J. A. (1973) Gravitation. W. H. Freeman.（シュバルツシルト解・まっすぐ落ちるときの時間・潮汐力の式）",
]

STAGE = r"""
<style>
.panel h2.bh2-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.bh2-h:first-child{margin-top:0}
.bh2-seg{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:14px}
.bh2-seg button{border:1.5px solid var(--line);background:#fff;border-radius:14px;padding:10px 6px;font:inherit;font-size:14px;font-weight:800;cursor:pointer;color:var(--ink);line-height:1.35}
.bh2-seg button small{display:block;font-size:11.5px;font-weight:600;color:var(--ink-2)}
.bh2-seg button.on{background:#1e1b4b;border-color:#1e1b4b;color:#fff}
.bh2-seg button.on small{color:#c7d2fe}
.bh2-info{font-size:13.5px;color:var(--ink-2);margin:8px 0 0}
#bh2Wrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #1e293b;background:#04050c}
#bh2Main{display:block;width:100%;aspect-ratio:16/10;touch-action:pan-y;cursor:grab}
#bh2Main.drag{cursor:grabbing}
.bh2-play{position:absolute;right:10px;top:10px;display:flex;gap:6px}
.bh2-play button{border:0;border-radius:999px;background:rgba(30,41,59,.85);color:#fff;font:inherit;font-weight:800;font-size:12px;padding:7px 11px;cursor:pointer}
.bh2-play button.on{background:#f59e0b;color:#111}
.bh2-msg{position:absolute;left:50%;bottom:10px;transform:translateX(-50%);background:rgba(15,23,42,.88);color:#fff;font-size:12.5px;font-weight:700;border-radius:12px;padding:6px 14px;max-width:92%;text-align:center;pointer-events:none;opacity:0;transition:opacity .3s}
.bh2-msg.show{opacity:1}
.bh2-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.bh2-dock{position:sticky;top:66px;z-index:6;background:rgba(255,255,255,.97);border:1px solid var(--line);border-radius:14px;padding:10px 14px 4px;margin-top:10px;box-shadow:0 6px 18px rgba(15,23,42,.10)}
.bh2-dock .field{margin:0}
.bh2-dock .field label{margin-bottom:2px}
.bh2-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.bh2-chips button,.bh2-mini{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:7px 12px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink)}
.bh2-sum{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:12px}
.bh2-sum div{background:#eef2ff;border-radius:12px;padding:10px 8px;text-align:center}
.bh2-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.bh2-sum b{display:block;font-size:16.5px;color:#312e81;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0}
.bh2-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45}
.bh2-sum div.warn{background:#fef2f2}.bh2-sum div.warn b{color:#b91c1c}
.bh2-note{font-size:13.5px;color:var(--ink);background:#eef2ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700}
.bh2-two{display:grid;grid-template-columns:1fr 1fr;gap:6px 22px}
.bh2-two p{font-size:13.5px;margin:8px 0}
#bh2Clock{display:block;width:100%;height:178px}
#bh2Tide{display:block;width:100%;height:250px;border-radius:12px}
#bh2Fall{display:block;width:100%;height:330px}
.bh2-fallcols{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px}
.bh2-fallcols div{background:#f8fafc;border:1px solid var(--line);border-radius:12px;padding:8px 10px;font-size:12.5px;color:var(--ink-2);line-height:1.65}
.bh2-fallcols b{color:var(--ink);font-variant-numeric:tabular-nums}
.bh2-fallcols em{display:block;font-style:normal;font-weight:800;color:#312e81;min-height:1.65em}
.bh2-btns{display:flex;gap:10px;flex-wrap:wrap;margin:8px 0 12px}
@media (max-width:640px){#bh2Main{aspect-ratio:1/1}.bh2-sum{grid-template-columns:repeat(2,1fr)}.bh2-two{grid-template-columns:1fr}.bh2-seg{gap:6px}.bh2-seg button{font-size:12.5px;padding:9px 2px}.bh2-seg button small{font-size:10.5px}.bh2-sum b{font-size:15px}.bh2-play button{padding:6px 10px}.bh2-dock{top:60px;padding:8px 12px 2px}#bh2Fall{height:310px}.bh2-fallcols div{padding:7px 8px;font-size:12px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="bh2-h">① ブラックホールをえらぶ</h2>
    <div class="bh2-seg" id="bh2Pre">
      <button type="button" data-p="star">⭐ 恒星質量<small>太陽の10倍</small></button>
      <button type="button" data-p="sgr">🌌 いて座A*<small>太陽の約400万倍</small></button>
      <button type="button" data-p="m87">🌀 M87*<small>太陽の約65億倍</small></button>
    </div>
    <div class="field"><label>重さ（質量）を自分で決める <span class="hint">（<b id="bh2MV"></b>）</span></label><input type="range" id="bh2M" min="0.5" max="10.5" step="0.01" value="6.6" aria-label="ブラックホールの重さ"></div>
    <p class="bh2-info" id="bh2Info"></p>

    <div class="bh2-zone">
    <h2 class="bh2-h">② 宇宙船を近づける</h2>
    <div id="bh2Wrap">
      <canvas id="bh2Main" aria-label="ブラックホールと降着円盤、近づいていく宇宙船の絵"></canvas>
      <div class="bh2-play"><button type="button" id="bh2Play">⏸ 止める</button><button type="button" id="bh2Lab" class="on">🏷 名前</button></div>
      <div class="bh2-msg" id="bh2Msg"></div>
    </div>
    <p class="bh2-hint">👆 絵の上を指でなぞる（ドラッグする）と、宇宙船がついてきます。下のスライダーやボタンでも動かせます。</p>
    <div class="bh2-dock">
      <div class="field"><label>🚀 中心からの距離 <span class="hint">（<b id="bh2XV"></b>）</span></label><input type="range" id="bh2X" min="0" max="1000" step="1" value="667" aria-label="宇宙船の、中心からの距離"></div>
    </div>
    <div class="bh2-chips" id="bh2Chips">
      <button type="button" data-x="1000">rsの1000倍</button><button type="button" data-x="100">100倍</button><button type="button" data-x="10">10倍</button><button type="button" data-x="3">3倍（円盤のふち）</button><button type="button" data-x="1.5">1.5倍（光子球）</button><button type="button" data-x="1.01">1.01倍（地平面のすぐ外）</button>
    </div>
    <div class="bh2-sum">
      <div><span>シュバルツシルト半径（rs）</span><b id="bh2Rs"></b><small id="bh2RsS"></small></div>
      <div><span>宇宙船の場所</span><b id="bh2Pos"></b><small id="bh2PosS"></small></div>
      <div><span>時間の進み方</span><b id="bh2Dil"></b><small id="bh2DilS"></small></div>
      <div id="bh2TdBox"><span>頭と足の重力の差</span><b id="bh2Td"></b><small id="bh2TdS"></small></div>
      <div><span>スパゲッティ化がはじまる場所</span><b id="bh2Sp"></b><small id="bh2SpS"></small></div>
      <div><span>地平面から中心までの時間</span><b id="bh2In"></b><small>落ちる人の時計で（どんな落ち方でも、これより短い）</small></div>
    </div>
    <p class="bh2-note" id="bh2Note"></p>

    <div class="bh2-two">
      <div>
        <h2 class="bh2-h">③ 時間の遅れ</h2>
        <canvas id="bh2Clock" aria-label="遠くの時計と宇宙船の時計"></canvas>
        <p id="bh2ClockTxt"></p>
        <button type="button" class="bh2-mini" id="bh2Sync">⟲ 2つの時計を合わせる</button>
      </div>
      <div>
        <h2 class="bh2-h">④ 頭と足の重力の差（スパゲッティ化）</h2>
        <canvas id="bh2Tide" aria-label="重力の差で引きのばされる宇宙飛行士の絵"></canvas>
        <div class="field" style="margin-top:10px"><label>身長 <span class="hint">（<b id="bh2HV"></b>）</span></label><input type="range" id="bh2H" min="100" max="200" step="5" value="150" aria-label="身長"></div>
        <p id="bh2TideTxt"></p>
      </div>
    </div>
    </div>

    <h2 class="bh2-h">⑤ 落ちてみる</h2>
    <p class="bh2-hint" id="bh2FallHint"></p>
    <div class="bh2-btns">
      <button class="btn btn-primary" id="bh2Go" type="button" style="width:auto;padding:12px 22px;">🕳 落ちてみる</button>
      <button class="btn btn-ghost" id="bh2Back" type="button" style="width:auto;padding:12px 16px;">↩ もとにもどす</button>
    </div>
    <canvas id="bh2Fall" aria-label="落ちる人から見たようすと、遠くから見たようす"></canvas>
    <div class="bh2-fallcols">
      <div><em id="bh2FAs"></em>自分の時計：<b id="bh2FA"></b><br>場所：<b id="bh2FAx"></b></div>
      <div><em id="bh2FBs"></em>遠くの時計：<b id="bh2FB"></b><br>見える場所：<b id="bh2FBx"></b><br>見える時計：<b id="bh2FBt"></b><br>光の波長：<b id="bh2FBz"></b></div>
    </div>
    <p class="bh2-note" id="bh2FallRes"></p>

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
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const PR = rng(20261203);

  // ---------- 定数 ----------
  const GC = 6.67430e-11, C = 299792458, MSUN = 1.98841e30, G0 = 9.80665;
  const RS_SUN_KM = 2 * GC * MSUN / (C * C) / 1000;          // 太陽1個ぶんの rs（約2.95km）
  const R_EARTH = 6378.1, R_SUN = 695700, AU = 149597870.7;  // km
  const YEAR = 365.25 * 86400, LIMIT_G = 10;
  const PRE = {
    star: { m: 10, name: '恒星質量ブラックホール', info: '重い星が一生の終わりにつぶれてできる種類のブラックホールです。ここでは例として、重さを太陽の10倍にしています。' },
    sgr: { m: 4.0e6, name: 'いて座A*', info: 'いて座A*（エースター）は、天の川銀河の中心にあるブラックホールです。地球から約2万7000光年、重さは太陽の約400万倍。2022年にEHT（イベント・ホライズン・テレスコープ）が影の撮影を発表しました。' },
    m87: { m: 6.5e9, name: 'M87*', info: 'M87*（エムはちじゅうなな・スター）は、楕円銀河M87の中心にあるブラックホールです。地球から約5500万光年、重さは太陽の約65億倍。2019年にEHTが、史上初めてブラックホールの影の撮影を発表しました。' },
  };
  const st = { preset: 'sgr', m: 4.0e6, x: 10, xGo: null, h: 1.5, ang: 0.5, labels: true, playing: true };
  let T = 0, clockFar = 0, clockShip = 0, fall = null, sv = 0, zoomHold = false, dirty = true;

  // ---------- 計算 ----------
  const rsKm = () => RS_SUN_KM * st.m;
  const unitT = () => rsKm() * 1000 / C;                       // rs ÷ c（秒）
  const dil = x => Math.sqrt(Math.max(0, 1 - 1 / x));          // dτ/dt
  const tideG = x => 2 * GC * st.m * MSUN * st.h / Math.pow(x * rsKm() * 1000, 3) / G0;   // 頭と足の差（地球の重力の何倍か）
  const xSpag = () => Math.cbrt(2 * GC * st.m * MSUN * st.h / (LIMIT_G * G0)) / (rsKm() * 1000);
  const tauMax = () => Math.PI / 2 * unitT();                  // ＝ πGM/c³
  const bhName = () => st.preset ? PRE[st.preset].name : '太陽の約' + jp(st.m, 3) + '倍のブラックホール';

  // ---------- 数字の書き方 ----------
  const sig = (v, n) => Number(v.toPrecision(n));
  const num = v => Number(v.toPrecision(6)).toLocaleString('ja-JP', { maximumFractionDigits: 6 });
  function jp(v, n) {
    const s = sig(v, n || 3);
    if (s >= 1e16) return num(s / 1e16) + '京';
    if (s >= 1e12) return num(s / 1e12) + '兆';
    if (s >= 1e8) return num(s / 1e8) + '億';
    if (s >= 1e4) return num(s / 1e4) + '万';
    return num(s);
  }
  const f3 = v => v < 10 ? v.toFixed(2) : v < 100 ? v.toFixed(1) : v.toFixed(0);
  function fmtT(s) {
    if (!isFinite(s)) return '∞';
    if (s < 1e-6) return f3(s * 1e9) + 'ナノ秒';
    if (s < 1e-3) return f3(s * 1e6) + 'マイクロ秒';
    if (s < 1) return f3(s * 1e3) + 'ミリ秒';
    if (s < 60) return f3(s) + '秒';
    if (s < 3600) return Math.floor(s / 60) + '分' + Math.floor(s % 60) + '秒';
    if (s < 172800) return Math.floor(s / 3600) + '時間' + Math.floor(s % 3600 / 60) + '分';
    if (s < YEAR) return f3(s / 86400) + '日';
    return jp(s / YEAR, 3) + '年';
  }
  function fmtHMS(s) {
    s = Math.round(s);
    if (s >= 172800) return '約' + f3(s / 86400) + '日';
    const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), ss = s % 60;
    return (h ? h + '時間' : '') + m + '分' + (ss ? ss + '秒' : '');
  }
  const fmtKm = km => km >= 1e4 ? jp(km, 3) + 'km' : km >= 100 ? Math.round(km).toLocaleString('ja-JP') + 'km' : km.toFixed(1) + 'km';
  const fmtX = x => x < 1.1 ? x.toFixed(3) : x < 10 ? x.toFixed(2) : x < 100 ? x.toFixed(1) : String(Math.round(x));
  function bai(v) {
    if (v >= 1000) return '約' + jp(v, 2) + '倍';
    if (v >= 0.001) return '約' + sig(v, 2) + '倍';
    return '約' + jp(1 / v, 2) + '分の1';
  }
  function sizeCmp(km) {
    if (km < R_EARTH / 2) return '直径は約' + fmtKm(2 * km);
    if (km < R_SUN / 2) return '直径は地球 約' + jp(km / R_EARTH, 2) + '個ぶん';
    if (km < AU / 2) return '直径は太陽 約' + jp(km / R_SUN, 2) + '個ぶん（地球なら約' + jp(km / R_EARTH, 2) + '個ぶん）';
    return '半径は、太陽から地球までの距離の約' + jp(km / AU, 3) + '倍';
  }
  const stage = g => g < 0.1 ? 'ほとんど感じません' : g < 1 ? '頭と足を引っぱられる感じがします' : g < LIMIT_G ? '強く引っぱられます' : 'スパゲッティ化のゾーンです';

  // ---------- キャンバスの準備 ----------
  const cv = $('bh2Main'), ctx = cv.getContext('2d');
  const cc = $('bh2Clock'), ccx = cc.getContext('2d'), tc = $('bh2Tide'), tcx = tc.getContext('2d'), fc = $('bh2Fall'), fcx = fc.getContext('2d');
  let W = 600, Hh = 375, cx = 250, cy = 187, sMax = 20, neb = null;
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    return [w, h, d];
  }
  function makeNeb(pw, ph) {
    neb = document.createElement('canvas'); neb.width = pw; neb.height = ph;
    const c = neb.getContext('2d'), R = rng(11), cols = ['56,44,120', '20,60,110', '90,30,80', '16,70,90'];
    c.fillStyle = '#04050c'; c.fillRect(0, 0, pw, ph);
    for (let i = 0; i < 7; i++) {
      const x = R() * pw, y = R() * ph, r = (.25 + R() * .35) * pw, g = c.createRadialGradient(x, y, 0, x, y, r);
      g.addColorStop(0, `rgba(${cols[i % 4]},.2)`); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(0, 0, pw, ph);
    }
  }
  function sprite(rgb) {
    const s = document.createElement('canvas'); s.width = s.height = 32; const c = s.getContext('2d'), g = c.createRadialGradient(16, 16, 0, 16, 16, 16);
    g.addColorStop(0, `rgba(${rgb},1)`); g.addColorStop(.35, `rgba(${rgb},.45)`); g.addColorStop(1, `rgba(${rgb},0)`); c.fillStyle = g; c.fillRect(0, 0, 32, 32); return s;
  }
  const GLOW = [sprite('255,236,200'), sprite('255,170,90'), sprite('230,90,40')];

  // ---------- 背景の星 ----------
  const STARS = []; { const R = rng(5); for (let i = 0; i < 320; i++) STARS.push({ u: R(), v: R(), s: .75 + R() * R() * 1.9, c: R() < .15 ? '#ffd9a8' : R() < .3 ? '#b9d2ff' : '#ffffff', a: .45 + R() * .55, tw: R() * 6.28, tf: .6 + R() * 2 }); }
  function drawStars(E, shadow) {
    const F = Math.max(W, Hh) * 1.5, ox = (W - F) / 2, oy = (Hh - F) / 2, drift = T * .006;
    ctx.lineCap = 'round';
    for (const s of STARS) {
      const px = ((s.u + drift) % 1) * F + ox, py = s.v * F + oy, dx = px - cx, dy = py - cy, b = Math.hypot(dx, dy) || .01;
      const al = s.a * (.75 + .25 * Math.sin(T * s.tf + s.tw));
      ctx.fillStyle = ctx.strokeStyle = s.c;
      if (E < 1.5 || b > E * 9) { if (px < -4 || px > W + 4 || py < -4 || py > Hh + 4) continue; ctx.globalAlpha = al; ctx.fillRect(px - s.s * .7, py - s.s * .7, s.s * 1.4, s.s * 1.4); continue; }
      // 点レンズの近似：本当の場所 b → 見える場所 th（外がわ）と th2（反対がわ・内がわ）
      const root = Math.sqrt(b * b + 4 * E * E), th = (b + root) / 2, th2 = (root - b) / 2, ang = Math.atan2(dy, dx), stretch = th / b;
      if (stretch < 1.12) { ctx.globalAlpha = al; ctx.fillRect(cx + dx / b * th - s.s * .7, cy + dy / b * th - s.s * .7, s.s * 1.4, s.s * 1.4); }
      else { const da = Math.min(1.35, s.s * .6 * stretch / th); ctx.globalAlpha = Math.min(1, al * Math.min(1.8, Math.sqrt(stretch))); ctx.lineWidth = Math.max(.8, s.s * 1.25 * th / root); ctx.beginPath(); ctx.arc(cx, cy, th, ang - da, ang + da); ctx.stroke(); }
      if (th2 > shadow + 1) { const da = Math.min(1.35, s.s * .7 / b); ctx.globalAlpha = al * .7 * Math.min(1, th2 / th * 1.2); ctx.lineWidth = Math.max(.6, s.s * 1.5 * th2 / root); ctx.beginPath(); ctx.arc(cx, cy, th2, ang + Math.PI - da, ang + Math.PI + da); ctx.stroke(); }
    }
    ctx.globalAlpha = 1;
  }

  // ---------- 降着円盤（つぶが回りながら、ゆっくり内がわへ） ----------
  const NP = 2200, P = [], RIN = 3, ROUT = 8.5, W0 = 1.5, VIN = .2, COSI = .16, SINI = Math.sqrt(1 - COSI * COSI);
  const omega = r => W0 * Math.pow(RIN / Math.max(r, 1.6), 1.5);
  const wind = r => W0 * Math.pow(RIN, 1.5) * 2 * (1 / Math.sqrt(r) - 1 / Math.sqrt(ROUT)) / VIN;
  const gauss = () => (PR() + PR() + PR() + PR() - 2) * .87;
  let streamPh = 0;
  function seedP(p, fresh) {
    p.r = fresh ? ROUT - PR() * .3 : RIN + (ROUT - RIN) * PR();
    const diffuse = PR() < .3, arm = Math.floor(PR() * 3);
    p.ph = diffuse ? PR() * 6.2832 : arm * 2.0944 + streamPh + gauss() * .5 + (fresh ? 0 : omega(ROUT) * (ROUT - p.r) / VIN - wind(p.r));
    p.sz = .8 + PR() * 1.1; p.br = .35 + PR() * .65; p.fl = PR() * 6.28; p.halo = PR() < .14;
    return p;
  }
  for (let i = 0; i < NP; i++) P.push(seedP({}, false));
  const SPOTS = [{ r: 3.7, ph: 1 }, { r: 5, ph: 3.4 }, { r: 6.6, ph: 5.2 }];
  function stepDisk(dt) {
    streamPh -= omega(ROUT) * dt;
    for (const p of P) {
      p.ph -= omega(p.r) * dt;
      p.r -= (p.r > RIN ? VIN : .9 + (RIN - p.r) * 2.4) * dt;
      if (p.r < 1.03) seedP(p, true);
    }
    for (const q of SPOTS) q.ph -= omega(q.r) * dt;
  }
  // 色（内がわほど白く熱い × 近づく側は明るく青白く、遠ざかる側は暗く赤く）
  const PAL = []; {
    const mix = (a, b, t) => a.map((v, i) => Math.round(v + (b[i] - v) * t));
    for (let i = 0; i < 4; i++) for (let q = 0; q < 4; q++) {
      const t = (i + .5) / 4, base = t < .4 ? mix([255, 243, 214], [255, 190, 104], t / .4) : mix([255, 190, 104], [214, 84, 38], (t - .4) / .6), D = .5 + (q + .5) / 4 * 1.3;
      const c = D > 1 ? mix(base, [215, 232, 255], Math.min(.7, (D - 1) * .8)) : mix(base, [170, 40, 14], Math.min(.8, (1 - D) * 1.3));
      PAL.push(`rgb(${c})`);
    }
  }
  function diskPoint(r, ph) {      // 円盤の上の点 → 画面での場所（rs単位）。奥がわは重力レンズでずらす
    const s = Math.sin(ph), c = Math.cos(ph), yd = r * s; let X = r * c, Y = yd * COSI, X2 = 0, Y2 = 0, has2 = false, th2 = 0;
    if (yd < 0) {
      const b = Math.hypot(X, Y) || 1e-6, root = Math.sqrt(b * b + 8 * (-yd) * SINI), th = (b + root) / 2; th2 = (root - b) / 2;
      X2 = -X / b * th2; Y2 = -Y / b * th2; has2 = th2 > 1.05; X *= th / b; Y *= th / b;
    }
    const bv = r > RIN ? Math.sqrt(.5 / (r - 1)) : .5, D = Math.sqrt(1 - bv * bv) / (1 + bv * c * SINI);   // 左がわ（c<0）がこちらに近づく
    return { X, Y, X2, Y2, has2, back: yd < 0, D, th2 };
  }
  // 円盤の「地」の光（内がわほど明るく、左ほど明るく）。ズームが変わったときだけ、別のキャンバスにかき直す
  let glow = null, glowSv = 0, glowAt = 0;
  const GX = ROUT + 1.2, GT = 6.2, GB = 2.2;       // かく範囲（rs単位：左右・上・下）
  function renderGlow(d) {
    const k = sv * d, ox = GX * k, oy = GT * k, NB = 16;
    if (!glow) glow = document.createElement('canvas');
    glow.width = Math.max(2, Math.ceil(2 * GX * k)); glow.height = Math.max(2, Math.ceil((GT + GB) * k));
    const c = glow.getContext('2d'); c.globalCompositeOperation = 'lighter';
    for (let half = 0; half < 2; half++) for (let i = 0; i < NB; i++) {
      const r1 = RIN + (ROUT + .6 - RIN) * i / NB, r2 = RIN + (ROUT + .6 - RIN) * (i + 1) / NB, rm = (r1 + r2) / 2;
      const a = .62 * Math.pow(RIN / rm, 1.7) * clamp((ROUT + .6 - rm) / 1.8, 0, 1), a0 = half ? Math.PI : 0, N = half ? 80 : 40;
      c.beginPath();
      for (let j = 0; j <= N; j++) { const q = diskPoint(r2, a0 + Math.PI * j / N); j ? c.lineTo(ox + q.X * k, oy + q.Y * k) : c.moveTo(ox + q.X * k, oy + q.Y * k); }
      for (let j = N; j >= 0; j--) { const q = diskPoint(r1, a0 + Math.PI * j / N); c.lineTo(ox + q.X * k, oy + q.Y * k); }
      c.closePath();
      const g = c.createLinearGradient(ox - ROUT * k, 0, ox + ROUT * k, 0);
      g.addColorStop(0, `rgba(255,214,150,${a})`); g.addColorStop(.42, `rgba(255,160,80,${a * .7})`); g.addColorStop(1, `rgba(190,60,26,${a * .22})`);
      c.fillStyle = g; c.fill();
    }
    glowSv = sv; glowAt = performance.now();
  }
  // つぶは「色 × 明るさ」のグループにまとめて、まとめてぬる（軽くするため）
  const NCOL = 16, NAL = 4, AL = [.14, .32, .6, 1], BK = []; for (let i = 0; i < NCOL * NAL + 2; i++) BK.push([]);
  function drawDisk(d) {
    const now = performance.now(), gr = glowSv ? sv / glowSv : 0;
    if (!glow || (Math.abs(gr - 1) > .012 && (now - glowAt > 110 || gr > 1.5 || gr < .66))) renderGlow(d);
    const gk = sv / glowSv;
    ctx.globalAlpha = .92 + .08 * Math.sin(T * 1.7);
    ctx.drawImage(glow, cx - GX * sv, cy - GT * sv, glow.width / d * gk, glow.height / d * gk);
    const kz = clamp(sv / 18, .55, 1.7), stepN = sv >= 11 ? 1 : sv >= 6 ? 2 : sv >= 3 ? 4 : 8;
    for (const b of BK) b.length = 0;
    for (let i = 0; i < NP; i += stepN) {
      const p = P[i], sn = Math.sin(p.ph), cs = Math.cos(p.ph), yd = p.r * sn; let X = p.r * cs, Y = yd * COSI, has2 = false, X2 = 0, Y2 = 0;
      if (yd < 0) { const b = Math.hypot(X, Y) || 1e-6, root = Math.sqrt(b * b - 8 * yd * SINI), th = (b + root) / 2, th2 = (root - b) / 2; if (th2 > 1.05) { has2 = true; X2 = -X / b * th2; Y2 = -Y / b * th2; } X *= th / b; Y *= th / b; }
      const bv = p.r > RIN ? Math.sqrt(.5 / (p.r - 1)) : .5, D = Math.sqrt(1 - bv * bv) / (1 + bv * cs * SINI);
      let al = p.br * (.75 + .25 * Math.sin(T * 3 + p.fl)) * D * D * .75; if (p.r < RIN) al *= clamp((p.r - 1) / 1.6, 0, 1) * 1.6;
      const ti = Math.floor(clamp((p.r - RIN) / (ROUT - RIN), 0, .999) * 4), qi = Math.floor(clamp((D - .5) / 1.3, 0, .999) * 4);
      const z = p.sz * kz, px = cx + X * sv, py = cy + Y * sv;
      BK[(ti * 4 + qi) * NAL + (al > .75 ? 3 : al > .42 ? 2 : al > .2 ? 1 : 0)].push(px - z / 2, py - z / 2, z);
      if (p.halo) { const z2 = z * 4.6; ctx.globalAlpha = Math.min(.6, al * .36); ctx.drawImage(GLOW[ti < 1 ? 0 : ti < 3 ? 1 : 2], px - z2 / 2, py - z2 / 2, z2, z2); }
      if (has2) BK[NCOL * NAL + (al > .5 ? 1 : 0)].push(cx + X2 * sv - z * .4, cy + Y2 * sv - z * .4, z * .8);
    }
    for (let bi = 0; bi < BK.length; bi++) {
      const b = BK[bi]; if (!b.length) continue;
      if (bi < NCOL * NAL) { ctx.fillStyle = PAL[bi >> 2]; ctx.globalAlpha = AL[bi & 3]; } else { ctx.fillStyle = '#ffb070'; ctx.globalAlpha = bi > NCOL * NAL ? .3 : .13; }
      ctx.beginPath(); for (let j = 0; j < b.length; j += 3) ctx.rect(b[j], b[j + 1], b[j + 2], b[j + 2]); ctx.fill();
    }
    for (const q of SPOTS) {
      const dp = diskPoint(q.r, q.ph), z = sv * 1.7 * (.85 + .15 * Math.sin(T * 5 + q.r));
      ctx.globalAlpha = clamp(Math.pow(dp.D, 2.2) * .6, .1, .95); ctx.drawImage(GLOW[q.r < 4.5 ? 0 : 1], cx + dp.X * sv - z / 2, cy + dp.Y * sv - z / 2, z, z);
    }
    ctx.globalAlpha = 1;
  }

  // ---------- 光子球を回る光 ----------
  const PHO = [];
  function newPhoton(o, init) { o.a = PR() * 6.283; o.w = (PR() < .5 ? -1 : 1) * (2.2 + PR() * .9); o.inc = PR() * Math.PI; o.tilt = PR() * Math.PI; o.r = 1.5; o.life = init ? PR() * 4 : 0; o.end = 2.5 + PR() * 4; o.mode = 0; o.dir = PR() < .5 ? -1 : 1; o.tr = []; return o; }
  for (let i = 0; i < 9; i++) PHO.push(newPhoton({}, true));
  function stepPhotons(dt) {
    for (const o of PHO) {
      o.a += o.w * dt; o.life += dt;
      if (!o.mode && o.life > o.end) o.mode = o.dir;
      if (o.mode) o.r += o.mode * (Math.abs(o.r - 1.5) + .03) * 2.2 * dt;
      if (o.r < 1.02 || o.r > 2.6) { newPhoton(o, false); continue; }
      const x3 = o.r * Math.cos(o.a), y3 = o.r * Math.sin(o.a) * Math.cos(o.inc), z3 = o.r * Math.sin(o.a) * Math.sin(o.inc), ct = Math.cos(o.tilt), sn = Math.sin(o.tilt);
      o.tr.push([x3 * ct - y3 * sn, x3 * sn + y3 * ct, z3]); if (o.tr.length > 14) o.tr.shift();
    }
  }
  function drawPhotons() {
    if (sv < 7) return;
    ctx.lineCap = 'round'; ctx.strokeStyle = ctx.fillStyle = '#fff7c2';
    for (const o of PHO) {
      const fade = clamp((2.6 - o.r) / .5, 0, 1) * clamp((o.r - 1.02) / .2, 0, 1), n = o.tr.length;
      for (let i = 1; i < n; i++) {
        const a = o.tr[i - 1], q = o.tr[i]; if (q[2] < 0 && Math.hypot(q[0], q[1]) < 1.03) continue;
        const f = i / (n - 1);
        ctx.globalAlpha = f * f * (q[2] < 0 ? .4 : .9) * fade; ctx.lineWidth = clamp(sv * .05, 1, 2.4) * (.4 + .6 * f);
        ctx.beginPath(); ctx.moveTo(cx + a[0] * sv, cy + a[1] * sv); ctx.lineTo(cx + q[0] * sv, cy + q[1] * sv); ctx.stroke();
      }
      const q = o.tr[n - 1]; if (!q || (q[2] < 0 && Math.hypot(q[0], q[1]) < 1.03)) continue;
      ctx.globalAlpha = (q[2] < 0 ? .5 : 1) * fade; ctx.beginPath(); ctx.arc(cx + q[0] * sv, cy + q[1] * sv, clamp(sv * .06, 1.2, 2.6), 0, 6.3); ctx.fill();
    }
    ctx.globalAlpha = 1;
  }

  // ---------- 宇宙船 ----------
  const mixRGB = (a, b, t) => `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * t))})`;
  function drawShip(px, py, ang, thrust, red, alpha) {
    const k = clamp(W / 520, .95, 1.45);
    ctx.save(); ctx.translate(px, py); ctx.rotate(ang); ctx.scale(k, k); ctx.globalAlpha = alpha;
    if (thrust > 0) {            // 炎はブラックホールの側へ（その場に止まるためにふんばっている）
      const L = 7 + 14 * thrust + 2.5 * Math.sin(T * 31) + 1.8 * Math.sin(T * 47 + 1), g = ctx.createLinearGradient(-8, 0, -9 - L, 0);
      g.addColorStop(0, 'rgba(255,255,255,.95)'); g.addColorStop(.35, 'rgba(125,211,252,.85)'); g.addColorStop(1, 'rgba(59,130,246,0)');
      ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(-8, -3.6); ctx.quadraticCurveTo(-9 - L * .5, -2.2, -9 - L, 0); ctx.quadraticCurveTo(-9 - L * .5, 2.2, -8, 3.6); ctx.closePath(); ctx.fill();
    }
    ctx.fillStyle = mixRGB([249, 115, 22], [110, 14, 8], red);
    ctx.beginPath(); ctx.moveTo(-3, -4.5); ctx.lineTo(-11.5, -9.5); ctx.lineTo(-8, -4); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(-3, 4.5); ctx.lineTo(-11.5, 9.5); ctx.lineTo(-8, 4); ctx.closePath(); ctx.fill();
    ctx.fillStyle = mixRGB([241, 245, 249], [150, 24, 12], red);
    ctx.beginPath(); ctx.moveTo(12, 0); ctx.quadraticCurveTo(7, -6.2, -6, -5.2); ctx.lineTo(-8.5, -5.2); ctx.lineTo(-8.5, 5.2); ctx.lineTo(-6, 5.2); ctx.quadraticCurveTo(7, 6.2, 12, 0); ctx.closePath(); ctx.fill();
    ctx.fillStyle = mixRGB([56, 189, 248], [90, 10, 6], red); ctx.beginPath(); ctx.arc(3, 0, 2.5, 0, 6.3); ctx.fill();
    ctx.restore();
  }

  // ---------- 文字ラベル ----------
  function pill(text, x, y, align, col) {
    ctx.font = '700 11px system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif'; ctx.textBaseline = 'middle';
    const tw = ctx.measureText(text).width, w = tw + 12, x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 3, W - w - 3), y0 = clamp(y - 9, 3, Hh - 21);
    ctx.fillStyle = 'rgba(4,6,16,.72)'; ctx.beginPath(); ctx.roundRect ? ctx.roundRect(x0, y0, w, 18, 9) : ctx.rect(x0, y0, w, 18); ctx.fill();
    ctx.fillStyle = col || '#e2e8f0'; ctx.textAlign = 'left'; ctx.fillText(text, x0 + 6, y0 + 9.5);
    return [x0, y0, w];
  }
  function leader(text, lx, ly, px, py, col) {
    const [x0, y0, w] = pill(text, lx, ly, 'l', col);
    ctx.strokeStyle = 'rgba(226,232,240,.55)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(clamp(px, x0, x0 + w), y0 + (py > y0 ? 18 : 0)); ctx.lineTo(px, py); ctx.stroke();
    ctx.fillStyle = '#e2e8f0'; ctx.beginPath(); ctx.arc(px, py, 1.8, 0, 6.3); ctx.fill();
  }

  // ---------- メインの絵 ----------
  function edgeDist(a) {
    const c = Math.cos(a), s = Math.sin(a); let L = 1e9;
    if (c > 1e-6) L = Math.min(L, (W - cx) / c); if (c < -1e-6) L = Math.min(L, -cx / c);
    if (s > 1e-6) L = Math.min(L, (Hh - cy) / s); if (s < -1e-6) L = Math.min(L, -cy / s);
    return Math.max(30, L - 30);
  }
  const shipX = () => fall ? Math.max(1, fall.xB) : st.x;
  const zoomTarget = () => Math.min(sMax, edgeDist(st.ang) / shipX());
  function layout() {
    const [w, h, d] = fit(cv); W = w; Hh = h; cx = w * .42; cy = h * .5; sMax = Math.min(w * .42 / 8.2, h / 2 / 5.4);
    if (!neb || neb.width !== cv.width || neb.height !== cv.height) makeNeb(cv.width, cv.height);
    if (!sv) sv = zoomTarget();
    return d;
  }
  function drawMain() {
    const d = layout(), c = ctx;
    c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.drawImage(neb, 0, 0);
    c.setTransform(d, 0, 0, d, 0, 0);
    const rpx = Math.max(1.6, sv), far = sv < 1.2;
    drawStars(3.4 * sv, 2.6 * sv);
    // 影（rs の約2.6倍まで暗い）
    if (sv > 2) { const g = c.createRadialGradient(cx, cy, rpx, cx, cy, 2.6 * sv); g.addColorStop(0, 'rgba(0,0,0,.78)'); g.addColorStop(.75, 'rgba(0,0,0,.6)'); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.beginPath(); c.arc(cx, cy, 2.6 * sv, 0, 6.3); c.fill(); }
    c.globalCompositeOperation = 'lighter';
    if (far) { const z = Math.max(9, sv * 20); c.globalAlpha = .9; c.drawImage(GLOW[1], cx - z / 2, cy - z / 4, z, z / 2); c.globalAlpha = 1; }
    c.globalCompositeOperation = 'source-over';
    c.fillStyle = '#000'; c.beginPath(); c.arc(cx, cy, rpx, 0, 6.3); c.fill();
    if (sv > 3) { c.strokeStyle = 'rgba(165,180,255,.55)'; c.lineWidth = 1.2; c.stroke(); }
    c.globalCompositeOperation = 'lighter';
    if (sv > 3) { c.strokeStyle = `rgba(255,214,160,${.3 + .08 * Math.sin(T * 2.3)})`; c.lineWidth = Math.max(1, sv * .07); c.beginPath(); c.arc(cx, cy, 2.6 * sv, 0, 6.3); c.stroke(); }
    if (sv > 7) { c.setLineDash([3, 4]); c.strokeStyle = 'rgba(255,247,194,.5)'; c.lineWidth = 1; c.beginPath(); c.arc(cx, cy, 1.5 * sv, 0, 6.3); c.stroke(); c.setLineDash([]); }
    drawPhotons();
    if (!far) drawDisk(d);
    c.globalCompositeOperation = 'source-over';
    // スパゲッティ化がはじまる場所（地平面の外にあるときだけ）
    const xs = xSpag();
    if (xs > 1.02 && xs * sv < Math.max(W, Hh) * 1.5 && xs * sv > 4) {
      c.setLineDash([6, 5]); c.strokeStyle = 'rgba(248,113,113,.85)'; c.lineWidth = 1.4; c.beginPath(); c.arc(cx, cy, xs * sv, 0, 6.3); c.stroke(); c.setLineDash([]);
      const g = c.createRadialGradient(cx, cy, Math.max(0, xs * sv - 26), cx, cy, xs * sv); g.addColorStop(0, 'rgba(248,113,113,0)'); g.addColorStop(1, 'rgba(248,113,113,.16)'); c.fillStyle = g; c.beginPath(); c.arc(cx, cy, xs * sv, 0, 6.3); c.fill();
    }
    // 宇宙船
    const xr = shipX(), sx = cx + Math.cos(st.ang) * xr * sv, sy = cy + Math.sin(st.ang) * xr * sv;
    c.setLineDash([2, 5]); c.strokeStyle = 'rgba(148,163,184,.55)'; c.lineWidth = 1; c.beginPath(); c.moveTo(cx + Math.cos(st.ang) * rpx, cy + Math.sin(st.ang) * rpx); c.lineTo(sx, sy); c.stroke(); c.setLineDash([]);
    if (fall) { const q = clamp(1 / fall.z, 0, 1); drawShip(sx, sy, st.ang, 0, 1 - Math.sqrt(q), clamp(Math.pow(q, .4), .25, 1)); }
    else drawShip(sx, sy, st.ang, clamp(.12 + .88 * Math.min(1, 1.2 / (st.x * st.x * dil(st.x))), 0, 1), 0, 1);
    // ものさし
    let n = 1; const steps = [1, 2, 5]; for (let e = 0; e < 5 && n * sv < 44; e++) for (const q of steps) { n = q * Math.pow(10, e); if (n * sv >= 44) break; }
    const bw = n * sv, bx = 12, by = Hh - 14;
    c.strokeStyle = '#cbd5e1'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(bx, by - 4); c.lineTo(bx, by); c.lineTo(bx + bw, by); c.lineTo(bx + bw, by - 4); c.stroke();
    c.font = '600 10.5px system-ui,sans-serif'; c.fillStyle = '#cbd5e1'; c.textAlign = 'left'; c.textBaseline = 'bottom'; c.fillText(`rsの${n}倍 ＝ 約${fmtKm(n * rsKm())}`, 12, by - 6);
    // 名前
    if (st.labels) {
      if (sv >= 9) {
        const a1 = -2.5, a2 = -2.05;
        leader('事象の地平面（rs）', 8, 16, cx + Math.cos(a1) * rpx, cy + Math.sin(a1) * rpx);
        leader('光子球（rsの1.5倍）', 8, 40, cx + Math.cos(a2) * 1.5 * sv, cy + Math.sin(a2) * 1.5 * sv);
        { const dp = diskPoint(5.6, 3.9); leader('降着円盤（ガスの円盤）', 8, 64, cx + dp.X * sv, cy + dp.Y * sv); }
      } else leader(far ? 'ブラックホール（小さくて点に見えます）' : 'ブラックホールと降着円盤', 8, 16, cx, cy);
      if (xs > 1.02 && xs * sv > 30 && xs * sv < Math.max(W, Hh)) { const a = -1.05; pill('ここから内がわはスパゲッティ化（目安）', cx + Math.cos(a) * xs * sv, cy + Math.sin(a) * xs * sv - 12, 'c', '#fecaca'); }
      const off = sy > Hh - 40 ? -22 : 22;
      pill(fall ? '遠くから見た宇宙船' : `宇宙船：rsの${fmtX(st.x)}倍`, sx, sy + off, 'c', '#fde68a');
    }
  }

  // ---------- 時計 ----------
  function dial(c, x, y, r, sec, col, name) {
    c.fillStyle = '#fff'; c.strokeStyle = col; c.lineWidth = 3; c.beginPath(); c.arc(x, y, r, 0, 6.3); c.fill(); c.stroke();
    c.strokeStyle = '#94a3b8';
    for (let i = 0; i < 12; i++) { const a = i / 12 * 6.2832; c.lineWidth = i % 3 ? 1 : 2; c.beginPath(); c.moveTo(x + Math.sin(a) * r * .86, y - Math.cos(a) * r * .86); c.lineTo(x + Math.sin(a) * r * .95, y - Math.cos(a) * r * .95); c.stroke(); }
    const ah = sec / 43200 * 6.2832, am = sec / 3600 * 6.2832;
    c.lineCap = 'round'; c.strokeStyle = '#0f172a'; c.lineWidth = 4; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.sin(ah) * r * .5, y - Math.cos(ah) * r * .5); c.stroke();
    c.strokeStyle = col; c.lineWidth = 2.5; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.sin(am) * r * .8, y - Math.cos(am) * r * .8); c.stroke();
    c.fillStyle = '#0f172a'; c.beginPath(); c.arc(x, y, 3, 0, 6.3); c.fill();
    c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = col; c.font = '800 12.5px system-ui,sans-serif'; c.fillText(name, x, y - r - 13);
    c.fillStyle = '#0f172a'; c.font = '700 13px system-ui,sans-serif'; c.fillText(Math.floor(sec / 3600) + '時間' + String(Math.floor(sec % 3600 / 60)).padStart(2, '0') + '分', x, y + r + 15);
  }
  function drawClock() {
    const [w, h, d] = fit(cc), c = ccx; c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, w, h);
    const r = Math.min(w * .17, h / 2 - 30);
    dial(c, w * .22, h / 2, r, clockFar, '#2563eb', '遠くの時計'); dial(c, w * .78, h / 2, r, clockShip, '#ea580c', '宇宙船の時計');
    c.fillStyle = '#475569'; c.font = '700 11.5px system-ui,sans-serif'; c.textAlign = 'center'; c.fillText('進む速さ', w / 2, h / 2 - 12);
    c.fillStyle = '#ea580c'; c.font = '800 14px system-ui,sans-serif'; c.fillText('×' + dil(st.x).toFixed(3), w / 2, h / 2 + 7);
  }

  // ---------- 宇宙飛行士 ----------
  function rr(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  function drawAstro(c, hb, S, wS, red, alpha) {      // 原点＝体のまん中。たてに S 倍、よこに wS 倍
    const u = hb / 80, suit = mixRGB([248, 250, 252], [165, 28, 14], red), dark = mixRGB([148, 163, 184], [96, 14, 8], red);
    c.save(); c.scale(u * wS, u * S); c.globalAlpha = alpha; c.lineCap = 'round'; c.lineJoin = 'round';
    c.fillStyle = dark; rr(c, -13.5, -20, 27, 25, 5); c.fill();
    c.strokeStyle = suit; c.lineWidth = 6.5; c.beginPath(); c.moveTo(-10, -13); c.lineTo(-17, 4); c.moveTo(10, -13); c.lineTo(17, 4); c.stroke();
    c.fillStyle = dark; c.beginPath(); c.arc(-17.5, 6, 3.7, 0, 6.3); c.arc(17.5, 6, 3.7, 0, 6.3); c.fill();
    c.strokeStyle = suit; c.lineWidth = 8.5; c.beginPath(); c.moveTo(-5.5, 8); c.lineTo(-6.5, 31); c.moveTo(5.5, 8); c.lineTo(6.5, 31); c.stroke();
    c.fillStyle = dark; rr(c, -12, 30, 10.5, 7.5, 3); c.fill(); rr(c, 1.5, 30, 10.5, 7.5, 3); c.fill();
    c.fillStyle = suit; rr(c, -11, -18, 22, 28, 7); c.fill();
    c.fillStyle = mixRGB([56, 189, 248], [120, 16, 10], red); rr(c, -5, -9, 10, 6, 2); c.fill();
    c.fillStyle = suit; c.beginPath(); c.arc(0, -28, 11.5, 0, 6.3); c.fill();
    c.fillStyle = mixRGB([15, 23, 42], [40, 4, 4], red); c.beginPath(); c.ellipse(0, -27.5, 8.2, 6.6, 0, 0, 6.3); c.fill();
    c.strokeStyle = 'rgba(255,255,255,.7)'; c.lineWidth = 1.6; c.beginPath(); c.arc(0, -27.5, 5.4, 3.5, 4.6); c.stroke();
    c.restore();
  }
  function stretchOf(g) {          // 重力の差 → 絵ののび方（絵のための決めごと）
    const lg = Math.log10(Math.max(g, 1e-30));
    const S = lg <= -1 ? 1 : lg <= 1 ? 1 + .5 * (lg + 1) : Math.min(2.5, 2 + .12 * (lg - 1));
    const wS = 1 / Math.sqrt(S) * (lg > 1 ? Math.max(.35, 1 - .12 * (lg - 1)) : 1);
    return { S, wS, lg };
  }
  function drawTide() {
    const [w, h, d] = fit(tc), c = tcx; c.setTransform(d, 0, 0, d, 0, 0);
    const bg = c.createLinearGradient(0, 0, 0, h); bg.addColorStop(0, '#0b1020'); bg.addColorStop(1, '#190d1c'); c.fillStyle = bg; c.fillRect(0, 0, w, h);
    const gw = 104, aw = w - gw, ax = aw / 2, g = tideG(st.x), sp = stretchOf(g);
    const R = rng(3); c.fillStyle = '#fff'; for (let i = 0; i < 26; i++) { c.globalAlpha = .25 + R() * .5; c.fillRect(R() * aw, R() * h, 1.2, 1.2); } c.globalAlpha = 1;
    const gl = c.createRadialGradient(ax, h + 40, 10, ax, h + 40, 120); gl.addColorStop(0, 'rgba(251,146,60,.75)'); gl.addColorStop(1, 'rgba(251,146,60,0)'); c.fillStyle = gl; c.fillRect(0, h - 90, aw, 90);
    c.fillStyle = '#fed7aa'; c.font = '700 11px system-ui,sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('↓ ブラックホールはこちら', ax, h - 11);
    // 宇宙飛行士
    const hb = Math.min(98, 188 / sp.S), shake = clamp(sp.lg + 1, 0, 2.2), ay = h / 2 - 8 + Math.sin(T * 1.3) * 3;
    c.save(); c.translate(ax + Math.sin(T * 41) * shake * .6, ay + Math.sin(T * 53 + 1) * shake * .5); c.rotate(Math.sin(T * .9) * .035);
    drawAstro(c, hb, sp.S, sp.wS, clamp((sp.lg - .3) / 3, 0, .55), 1); c.restore();
    // 頭と足を引く力の矢印
    const half = hb * sp.S / 2, kf = clamp((sp.lg + 7) / 8, .04, .62), Lf = 40, Lh = Lf * (1 - kf), xa = ax - Math.max(34, 26 * sp.wS + 22);
    const arrow = (x, y, L, col, t) => { c.strokeStyle = c.fillStyle = col; c.lineWidth = 3; c.beginPath(); c.moveTo(x, y); c.lineTo(x, y + L - 6); c.stroke(); c.beginPath(); c.moveTo(x - 5.5, y + L - 7); c.lineTo(x + 5.5, y + L - 7); c.lineTo(x, y + L); c.closePath(); c.fill(); c.font = '700 10.5px system-ui,sans-serif'; c.textAlign = 'center'; c.fillText(t, Math.max(x, 30), y - 9); };
    arrow(xa, ay - half + 14, Lh, '#7dd3fc', '頭を引く力'); arrow(xa, ay + half - 30, Lf, '#fb923c', '足を引く力');
    // ものさし（下ほど小さい。対数めもり）
    const bx = aw + 8, y0 = 26, y1 = h - 20, LO = -12, HI = 9, Y = v => y1 - (clamp(v, LO, HI) - LO) / (HI - LO) * (y1 - y0);
    const zones = [[1, HI, '#ef4444'], [0, 1, '#f97316'], [-1, 0, '#facc15'], [LO, -1, '#22c55e']];
    for (const z of zones) { c.fillStyle = z[2]; c.fillRect(bx, Y(z[1]), 12, Y(z[0]) - Y(z[1])); }
    c.fillStyle = '#e2e8f0'; c.font = '700 10.5px system-ui,sans-serif'; c.textAlign = 'left'; c.fillText('頭と足の差', bx - 4, 12);
    c.textAlign = 'left'; c.font = '600 10px system-ui,sans-serif';
    c.fillStyle = '#fecaca'; c.fillText('スパゲッティ化', bx + 16, Y(5)); c.fillStyle = '#fed7aa'; c.fillText('10倍（目安）', bx + 16, Y(1) - 1);
    c.fillStyle = '#fef08a'; c.fillText('0.1倍', bx + 16, Y(-1) + 2); c.fillStyle = '#bbf7d0'; c.fillText('感じない', bx + 16, Y(-6.5));
    const mark = (v, t, col, fill) => { const y = Y(Math.log10(Math.max(v, 1e-30))); c.fillStyle = c.strokeStyle = col; c.lineWidth = 1.5; c.beginPath(); c.moveTo(bx - 2, y); c.lineTo(bx - 10, y - 5); c.lineTo(bx - 10, y + 5); c.closePath(); fill ? c.fill() : c.stroke(); c.textAlign = 'right'; c.font = '700 10.5px system-ui,sans-serif'; c.fillText(t, bx - 13, y); };
    mark(tideG(1), Math.abs(Math.log10(tideG(1)) - Math.log10(g)) < 1.3 ? '' : '地平面', '#cbd5e1', false); mark(g, 'いま', '#ffffff', true);
  }

  // ---------- 落ちてみる ----------
  const D1 = 4.5, D2 = 4.5, D3 = 5.5, D4 = 4;
  function startFall() {
    fall = null; fallTexts();   // 説明の文を、いまのブラックホールと場所に合わせてから始める
    const x0 = st.x, U = unitT(), k = Math.pow(x0, 1.5) / 2;
    const etaH = Math.acos(clamp(2 / x0 - 1, -1, 1)), psiH = 2 * Math.asin(Math.sqrt(1 / x0));
    const tauEnd = k * Math.PI * U, inside = k * (psiH - Math.sin(psiH)) * U;
    // 遠くから見て「地平面のすぐ手前」に来るまでの、遠くの時計の時間（ここまでは同じ速さで時計を進める）
    const dxS = Math.min(3e-4, (x0 - 1) * 1e-3), tSlow = Math.max(tCoord({ x0 }, Math.acos(clamp(2 * (1 + dxS) / x0 - 1, -1, 1))) * U, tauEnd + 3 * U);
    fall = { x0, U, k, etaH, tauEnd, inside, tauH: tauEnd - inside, tSlow, tMax: Math.max(100 * YEAR, tSlow * 1000), s: 0, phase: 1, xA: x0, xB: x0, T: 0, TB: 0, seen: 0, z: 1 / dil(x0), scroll: 0 };
    stepFall(0); dirty = true;
  }
  function resetFall() { if (fall) { fall = null; dirty = true; } }
  // 遠くの時計（シュバルツシルト座標の時間。rs/c 単位）
  function tCoord(f, eta) { const q = Math.sqrt(f.x0 - 1), tn = Math.tan(eta / 2); return Math.log(Math.abs((q + tn) / (q - tn))) + q * (eta + f.x0 / 2 * (eta + Math.sin(eta))); }
  function stepFall(dt) {
    const f = fall, xPrev = f.xA; f.s += dt;
    if (f.s < D1) { f.phase = 1; const eta = f.etaH * (f.s / D1); f.xA = f.x0 / 2 * (1 + Math.cos(eta)); f.T = f.k * (eta + Math.sin(eta)) * f.U; f.TB = f.T; }
    else if (f.s < D1 + D2) { f.phase = 2; f.xA = Math.max(0, 1 - (f.s - D1) / D2); const psi = 2 * Math.asin(Math.sqrt(f.xA / f.x0)); f.T = f.tauEnd - f.k * (psi - Math.sin(psi)) * f.U; f.TB = f.T; }
    else if (f.s < D1 + D2 + D3) { f.phase = 3; f.xA = 0; f.T = f.tauEnd; f.TB = f.tauEnd + (f.tSlow - f.tauEnd) * (f.s - D1 - D2) / D3; }
    else if (f.s < D1 + D2 + D3 + D4) { f.phase = 4; f.xA = 0; f.T = f.tauEnd; f.TB = f.tSlow * Math.pow(f.tMax / f.tSlow, (f.s - D1 - D2 - D3) / D4); }
    else { if (f.phase !== 5) dirty = true; f.phase = 5; f.xA = 0; f.T = f.tauEnd; f.TB = f.tMax; }
    f.scroll += Math.abs(Math.log(Math.max(xPrev, .02)) - Math.log(Math.max(f.xA, .02))) * 60 + dt * 6;
    // 遠くの時計が TB のとき、落ちる人はどこにいるように見えるか
    const tt = f.TB / f.U; let lo = 0, hi = f.etaH;
    for (let i = 0; i < 64; i++) { const mid = (lo + hi) / 2; if (tCoord(f, mid) < tt) lo = mid; else hi = mid; }
    const dx = f.x0 * Math.sin((f.etaH + lo) / 2) * Math.sin((f.etaH - lo) / 2);       // ＝ xB − 1
    f.xB = 1 + dx; f.seen = f.k * (lo + Math.sin(lo)) * f.U;
    const fB = dx / (1 + dx), E = Math.sqrt(1 - 1 / f.x0), ratio = fB / (E + Math.sqrt(Math.max(0, E * E - fB)));
    f.z = ratio > 0 ? 1 / ratio : Infinity;
  }
  function drawFall() {
    const [w, h, d] = fit(fc), c = fcx; c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, w, h);
    const gap = 8, cw = (w - gap) / 2, f = fall, x0 = f ? f.x0 : st.x;
    const yT = 92, yB = h - 20, yH = yT + (yB - yT) * .56;
    const Yof = x => x >= 1 ? yH - (yH - yT) * Math.log(x) / Math.log(x0) : yH + (yB - yH) * (1 - x);
    for (let i = 0; i < 2; i++) {
      const x = i * (cw + gap), mx = x + cw / 2;
      c.save(); rr(c, x, 0, cw, h, 12); c.clip();
      const bg = c.createLinearGradient(0, 0, 0, h); bg.addColorStop(0, '#0b1020'); bg.addColorStop(.6, '#0a0a16'); bg.addColorStop(1, '#000'); c.fillStyle = bg; c.fillRect(x, 0, cw, h);
      c.fillStyle = 'rgba(127,29,29,.22)'; c.fillRect(x, yH, cw, h - yH);
      // 星（落ちる人の側では、上に流れていく）
      const R = rng(40 + i); c.fillStyle = '#fff';
      for (let j = 0; j < 22; j++) { const sx = x + R() * cw; let sy = R() * (yH - 8); if (!i && f) sy = ((sy - f.scroll * (.5 + R())) % (yH - 8) + (yH - 8)) % (yH - 8); c.globalAlpha = .25 + R() * .5; c.fillRect(sx, sy, 1.2, !i && f && f.phase < 3 ? 1.2 + Math.min(9, f.s * 1.2) : 1.2); }
      c.globalAlpha = 1;
      // 地平面と中心
      c.setLineDash([5, 4]); c.strokeStyle = 'rgba(165,180,252,.9)'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(x + 6, yH); c.lineTo(x + cw - 6, yH); c.stroke(); c.setLineDash([]);
      c.font = '700 10.5px system-ui,sans-serif'; c.textBaseline = 'middle'; c.textAlign = 'left'; c.fillStyle = '#c7d2fe'; c.fillText('事象の地平面', x + 8, yH - 9);
      c.fillStyle = '#fca5a5'; c.fillText('地平面の内がわ', x + 8, yH + 11);
      const gl = c.createRadialGradient(mx, yB, 0, mx, yB, 26); gl.addColorStop(0, 'rgba(255,255,255,.9)'); gl.addColorStop(.25, 'rgba(196,181,253,.5)'); gl.addColorStop(1, 'rgba(196,181,253,0)'); c.fillStyle = gl; c.fillRect(mx - 26, yB - 26, 52, 52);
      c.fillStyle = '#e9d5ff'; c.textAlign = 'center'; c.fillText('中心', mx + 30, yB - 2);
      c.strokeStyle = 'rgba(148,163,184,.5)'; c.lineWidth = 1; c.beginPath(); c.moveTo(x + cw - 14, yT); c.lineTo(x + cw - 6, yT); c.lineTo(x + cw - 6, yT - 28); c.stroke();
      c.fillStyle = '#94a3b8'; c.textAlign = 'right'; c.font = '600 10px system-ui,sans-serif'; c.fillText(`スタート rsの${fmtX(x0)}倍`, x + cw - 8, yT - 36);
      c.fillStyle = '#fff'; c.textAlign = 'center'; c.font = '800 12.5px system-ui,sans-serif'; c.fillText(i ? '② 遠くから見ると' : '① 落ちる人から見ると', mx, 16);
      // 宇宙飛行士
      const xr = f ? (i ? f.xB : f.xA) : x0, y = Yof(xr), sp = stretchOf(tideG(Math.max(xr, .02)));
      const hb0 = clamp(cw * .13, 34, 46); let red = 0, al = 1, hb = hb0;
      if (i && f) { const q = clamp(1 / f.z, 0, 1); red = 1 - Math.sqrt(q); al = clamp(Math.pow(q, .35), .24, 1); }
      if (!i && f && f.xA < .12) { al = clamp(f.xA / .12, 0, 1); hb = hb0 * (.4 + .6 * al); }
      const bob = f ? 0 : Math.sin(T * 1.4 + i) * 2.5;
      c.save(); c.translate(mx, y + bob - 4); drawAstro(c, hb, sp.S, sp.wS, Math.max(red, clamp((sp.lg - .3) / 3, 0, .5)), al); c.restore();
      if (!i && f && f.phase >= 3) { const t = f.s - D1 - D2, a = Math.max(0, 1 - t / 1.2); if (a > 0) { c.strokeStyle = `rgba(233,213,255,${a})`; c.lineWidth = 2; c.beginPath(); c.arc(mx, yB, 6 + t * 40, 0, 6.3); c.stroke(); } }
      if (!i && f && f.phase === 2 && f.s - D1 < 1.3) { c.fillStyle = `rgba(253,230,138,${1 - (f.s - D1) / 1.3})`; c.font = '800 12px system-ui,sans-serif'; c.fillText('地平面を通過！', mx, 36); }
      if (i && f && f.phase >= 3) { c.fillStyle = '#fecaca'; c.font = '700 11px system-ui,sans-serif'; c.fillText(f.phase >= 4 ? 'まだ地平面の手前に見える' : 'だんだんおそく、赤くなっていく', mx, 36); }
      if (!f) { c.fillStyle = '#cbd5e1'; c.font = '600 11px system-ui,sans-serif'; c.fillText('ボタンをおすと落ちはじめます', mx, 34); }
      c.restore();
    }
  }
  function fallTexts() {
    const f = fall, nm = bhName();
    $('bh2Go').textContent = !f ? '🕳 落ちてみる' : f.phase < 5 ? '落下中…' : '🕳 もう一度落ちてみる'; $('bh2Go').disabled = !!f && f.phase < 5; $('bh2Back').style.visibility = f ? 'visible' : 'hidden';
    if (!f) {
      $('bh2FallHint').textContent = `いまの場所（rsの${fmtX(st.x)}倍）で止まった状態から、${nm}に向かってまっすぐ落ちます。2つの時計は、同じ秒数だけ進めています。`;
      $('bh2FAs').textContent = '落ちる前'; $('bh2FBs').textContent = '落ちる前';
      $('bh2FA').textContent = $('bh2FB').textContent = $('bh2FBt').textContent = fmtT(0); $('bh2FAx').textContent = $('bh2FBx').textContent = 'rsの' + fmtX(st.x) + '倍'; $('bh2FBz').textContent = '×' + f3(1 / dil(st.x));
      $('bh2FallRes').textContent = '👆「落ちてみる」をおすと、落ちる人の時計と、遠くの人の時計をくらべられます。'; return;
    }
    $('bh2FAs').textContent = f.phase === 1 ? '落下中' : f.phase === 2 ? '地平面の内がわ' : '中心に着きました';
    $('bh2FA').textContent = fmtT(f.T); $('bh2FAx').textContent = f.xA >= 1 ? 'rsの' + fmtX(f.xA) + '倍' : f.xA > 0 ? 'rsの' + f.xA.toFixed(2) + '倍（内がわ）' : '中心';
    $('bh2FBs').textContent = f.phase < 3 ? '落下中' : f.phase === 3 ? 'おそく、赤く見える' : '止まって見える';
    $('bh2FB').textContent = fmtT(f.TB); $('bh2FBx').textContent = 'rsの' + (f.xB - 1 < 1e-4 ? '1.0000' : f.xB < 1.1 ? f.xB.toFixed(4) : fmtX(f.xB)) + '倍';
    $('bh2FBt').textContent = fmtT(f.seen) + (f.phase >= 4 ? '（ここで止まる）' : ''); $('bh2FBz').textContent = f.z > 1e6 ? '100万倍以上（見えない）' : '×' + (f.z < 1000 ? f3(f.z) : jp(f.z, 2));
    if (f.phase === 5) $('bh2FallRes').textContent = '🕳 ' + fallSentence();
    else $('bh2FallRes').textContent = f.phase === 1 ? '落ちはじめは、どちらの時計で見ても、ほとんど同じ動きです。' : f.phase === 2 ? '落ちる人は、自分の時計で地平面を通りすぎました。遠くの時計が同じ時間だけ進んだとき、遠くの人から見ると、まだ地平面の外にいます。'
      : f.phase === 3 ? '落ちる人は、もう中心に着きました。遠くからは、地平面に近づくほど動きがおそくなり、赤く暗くなって見えます。' : `遠くの時計を早送りしています（${fmtT(f.TB)}後）。地平面をこえるところは、いつまで待っても見えません。`;
  }
  function fallSentence() {
    const f = fall, xs = xSpag(), gH = tideG(1);
    const tide = xs > 1 ? `ただし、地平面に着く前（rsの${fmtX(xs)}倍）で、体はスパゲッティのように引きのばされます。` : `地平面を通るときの頭と足の重力の差は、地球の重力の${bai(gH)}で、${gH < .1 ? '何も感じません' : '体が引っぱられます'}。`;
    return `${bhName()}に、rsの${fmtX(f.x0)}倍の場所から落ちると、自分の時計では${fmtT(f.tauH)}で地平面を通りすぎ、その${fmtT(f.inside)}後に中心に着きます。遠くからは、地平面の手前で止まり、赤く暗くなって見えなくなります。${tide}`;
  }

  // ---------- 数字とひとこと ----------
  function noteText() {
    const x = st.x, g = tideG(x);
    if (g >= LIMIT_G) return '🍝 頭と足の重力の差が、地球の重力の10倍をこえました。体がたてに引きのばされる「スパゲッティ化」のゾーンです。';
    if (x < 1.05) return `⏱ 地平面のすぐ外です。宇宙船の時計は、遠くの時計の${(dil(x) * 100).toFixed(1)}%の速さでしか進みません。`;
    if (x < 1.5) return '💡 光子球（rsの1.5倍）の内がわです。ここでは光も、外に近い向きに出さないと、ブラックホールに落ちていきます。';
    if (x < 3) return '🌀 円盤の内がわのふち（rsの3倍）より内がわです。ここでは、エンジンなしで回りつづけることはできません。';
    if (x < 8.5) return '🔥 降着円盤のあたりです。内がわのふちでは、ガスが光の速さの半分で回っています。';
    if (x < 100) return '🚀 ブラックホールが大きく見えてきました。時計の進み方が、少しずつおそくなっています。';
    return '🔭 まだ遠くです。時間の進み方は、遠くとほとんど変わりません。';
  }
  function ui() {
    if (!dirty) return; dirty = false;
    const km = rsKm(), x = st.x, dl = dil(x), g = tideG(x), xs = xSpag();
    document.querySelectorAll('#bh2Pre button').forEach(b => b.classList.toggle('on', b.dataset.p === st.preset));
    $('bh2MV').textContent = st.m === 10 ? '太陽の10倍' : '太陽の約' + jp(st.m, 3) + '倍';
    $('bh2Info').textContent = st.preset ? PRE[st.preset].info : 'スライダーで決めた重さのブラックホールです。恒星質量ブラックホール（太陽の数倍〜数百倍）から、銀河の中心にある超大質量ブラックホール（太陽の数十万倍〜数十億倍）まで、重さはさまざまです。';
    $('bh2XV').textContent = `rsの${fmtX(x)}倍・約${fmtKm(x * km)}`;
    $('bh2Rs').textContent = '約' + fmtKm(km); $('bh2RsS').textContent = sizeCmp(km);
    $('bh2Pos').textContent = `rsの${fmtX(x)}倍`; $('bh2PosS').textContent = `中心から約${fmtKm(x * km)}（地平面まであと約${fmtKm((x - 1) * km)}）`;
    $('bh2Dil').textContent = `遠くの${(dl * 100).toFixed(2)}%`; $('bh2DilS').textContent = `ここで1時間すごすと、遠くでは${fmtHMS(3600 / dl)}`;
    $('bh2Td').textContent = '地球の重力の' + bai(g); $('bh2TdS').textContent = stage(g); $('bh2TdBox').classList.toggle('warn', g >= LIMIT_G);
    $('bh2Sp').textContent = xs > 1 ? `rsの${fmtX(xs)}倍` : '地平面の内がわ';
    $('bh2SpS').textContent = xs > 1 ? `地平面の外（中心から約${fmtKm(xs * km)}）。地平面に着く前に引きのばされます` : `rsの${sig(xs, xs > .1 ? 3 : 2)}倍。地平面を通るときの差は、地球の重力の${bai(tideG(1))}`;
    $('bh2In').textContent = '最長 ' + fmtT(tauMax());
    $('bh2Note').textContent = noteText();
    $('bh2ClockTxt').textContent = `宇宙船の時計は、遠くの時計の${(dl * 100).toFixed(2)}%の速さで進みます。宇宙船で1時間すごすと、遠くでは${fmtHMS(3600 / dl)}たちます。（絵の時計は、1秒で10分進む早回しです）`;
    $('bh2HV').textContent = Math.round(st.h * 100) + 'cm';
    $('bh2TideTxt').textContent = `身長${Math.round(st.h * 100)}cmの人の、頭と足の重力の差は、地球の重力の${bai(g)}。${stage(g)}。` + (xs > 1 ? `このブラックホールでは、rsの${fmtX(xs)}倍まで近づくと、差が地球の重力の10倍になります。` : `このブラックホールでは、地平面まで行っても${bai(tideG(1))}です。`);
    fallTexts();
  }

  // ---------- 動かす ----------
  function view(dt) {            // 見え方（止めていても動く）
    if (st.xGo != null) {
      const L = Math.log(st.x - 1), Lt = Math.log(st.xGo - 1), stp = dt * 4.5;
      if (Math.abs(Lt - L) <= stp) { st.x = st.xGo; st.xGo = null; } else st.x = 1 + Math.exp(L + Math.sign(Lt - L) * stp);
      syncX(); dirty = true;
    }
    const tg = zoomTarget(); if (!sv) sv = tg; else if (!zoomHold) sv = Math.min(sv * Math.exp((Math.log(tg) - Math.log(sv)) * Math.min(1, dt * 4)), (edgeDist(st.ang) + 22) / shipX());
  }
  function sim(dt) {             // 時間が進むもの
    T += dt; stepDisk(dt); stepPhotons(dt);
    clockFar += dt * 600; clockShip += dt * 600 * dil(st.x);
    if (fall && fall.phase < 5) stepFall(dt);
  }
  const onScreen = c => { const r = c.getBoundingClientRect(); return r.bottom > -40 && r.top < (window.innerHeight || 800) + 40; };
  let lastFallUI = 0;
  function drawAll(force) {
    if (force || onScreen(cv)) drawMain();
    if (force || onScreen(cc)) drawClock();
    if (force || onScreen(tc)) drawTide();
    if (force || onScreen(fc)) drawFall();
    const now = performance.now();
    if (fall && fall.phase < 5 && (force || now - lastFallUI > 70)) { lastFallUI = now; fallTexts(); }
    ui();
  }
  let tPrev = performance.now();
  function loop(now) {
    const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now;
    view(dt); if (st.playing) sim(dt);
    drawAll(false); requestAnimationFrame(loop);
  }

  // ---------- 操作 ----------
  function flash(s) { const el = $('bh2Msg'); el.textContent = s; el.classList.add('show'); clearTimeout(flash.t); flash.t = setTimeout(() => el.classList.remove('show'), 2400); }
  const x2v = x => clamp((Math.log10(x - 1) + 3) / 6 * 1000, 0, 1000), v2x = v => 1 + Math.pow(10, -3 + 6 * v / 1000);
  function syncX() { $('bh2X').value = Math.round(x2v(st.x)); }
  function setX(x, go) { resetFall(); x = clamp(x, 1.001, 1001); if (go && st.playing) st.xGo = x; else { st.x = x; st.xGo = null; syncX(); } dirty = true; }
  function setMass(m, preset) { resetFall(); st.m = m; st.preset = preset || null; $('bh2M').value = Math.log10(m).toFixed(2); dirty = true; }
  $('bh2Pre').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; setMass(PRE[b.dataset.p].m, b.dataset.p); flash(PRE[b.dataset.p].name + 'に切りかえました'); });
  $('bh2M').addEventListener('input', e => { const m = sig(Math.pow(10, +e.target.value), 3); resetFall(); st.m = m; st.preset = null; dirty = true; });
  $('bh2X').addEventListener('input', e => { resetFall(); st.x = v2x(+e.target.value); st.xGo = null; dirty = true; });
  $('bh2Chips').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; setX(+b.dataset.x, true); });
  $('bh2H').addEventListener('input', e => { resetFall(); st.h = +e.target.value / 100; dirty = true; });
  $('bh2Play').addEventListener('click', () => { st.playing = !st.playing; $('bh2Play').textContent = st.playing ? '⏸ 止める' : '▶ 動かす'; });
  $('bh2Lab').addEventListener('click', () => { st.labels = !st.labels; $('bh2Lab').classList.toggle('on', st.labels); });
  $('bh2Sync').addEventListener('click', () => { clockFar = clockShip = 0; });
  $('bh2Go').addEventListener('click', () => { st.xGo = null; if (!st.playing) { st.playing = true; $('bh2Play').textContent = '⏸ 止める'; } startFall(); });
  $('bh2Back').addEventListener('click', () => resetFall());
  // 絵の上をなぞって宇宙船を動かす
  let ptr = null;
  function ptrApply(e) {
    const r = cv.getBoundingClientRect(), dx = e.clientX - r.left - cx, dy = e.clientY - r.top - cy, dist = Math.hypot(dx, dy);
    if (dist < 2) return; resetFall(); st.ang = Math.atan2(dy, dx); st.x = clamp(dist / sv, 1.001, 1001); st.xGo = null; syncX(); dirty = true;
  }
  cv.addEventListener('pointerdown', e => {
    ptr = { id: e.pointerId, x: e.clientX, y: e.clientY, drag: e.pointerType === 'mouse' };
    try { cv.setPointerCapture(e.pointerId); } catch (err) {}
    if (ptr.drag) { zoomHold = true; cv.classList.add('drag'); ptrApply(e); }
  });
  cv.addEventListener('pointermove', e => {
    if (!ptr || e.pointerId !== ptr.id) return;
    if (!ptr.drag && Math.abs(e.clientX - ptr.x) > 6 && Math.abs(e.clientX - ptr.x) >= Math.abs(e.clientY - ptr.y)) { ptr.drag = true; zoomHold = true; cv.classList.add('drag'); }
    if (ptr.drag) ptrApply(e);
  });
  const ptrEnd = (e, cancel) => { if (!ptr || e.pointerId !== ptr.id) return; if (!ptr.drag && !cancel) ptrApply(e); ptr = null; zoomHold = false; cv.classList.remove('drag'); };
  cv.addEventListener('pointerup', e => ptrEnd(e, false)); cv.addEventListener('pointercancel', e => ptrEnd(e, true));

  // ---------- シェア ----------
  function shareText() {
    if (fall && fall.phase === 5) return `${bhName()}に落ちてみたら、自分の時計では${fmtT(fall.tauH)}で事象の地平面を通りすぎ、その${fmtT(fall.inside)}後に中心へ。遠くからは、地平面の手前で止まって赤く暗くなっていくように見えます🕳️`;
    const x = st.x, g = tideG(x);
    return `${bhName()}に、シュバルツシルト半径の${fmtX(x)}倍まで近づいてみました。ここで1時間すごすと遠くでは${fmtHMS(3600 / dil(x))}。頭と足の重力の差は、地球の重力の${bai(g)}（${stage(g)}）🕳️`;
  }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flash('コピーしました'); } catch (e) { flash('コピーできませんでした'); } });

  // ---------- はじめる ----------
  $('bh2M').value = Math.log10(st.m).toFixed(2); syncX(); layout();
  for (let i = 0; i < 40; i++) stepPhotons(.03);
  window.addEventListener('resize', () => { sv = 0; glowSv = 0; });
  requestAnimationFrame(loop);
  window.__t = {
    step(sec) { const n = Math.max(1, Math.round(sec * 30)); for (let i = 0; i < n; i++) { view(sec / n); sim(sec / n); } dirty = true; drawAll(true); },
    set(o) {
      if (o.preset) setMass(PRE[o.preset].m, o.preset);
      if (o.m != null) setMass(o.m, null);
      if (o.h != null) { resetFall(); st.h = o.h; $('bh2H').value = Math.round(o.h * 100); }
      if (o.ang != null) st.ang = o.ang;
      if (o.x != null) setX(o.x, false);
      if (o.labels != null) { st.labels = !!o.labels; $('bh2Lab').classList.toggle('on', st.labels); }
      if (o.playing != null) { st.playing = !!o.playing; $('bh2Play').textContent = st.playing ? '⏸ 止める' : '▶ 動かす'; }
      if (o.fall === true) startFall(); if (o.fall === false) resetFall();
      sv = 0; dirty = true; drawAll(true);
    },
    get s() {
      const x = st.x, f = fall;
      return { T, preset: st.preset, name: bhName(), m: st.m, x, h: st.h, ang: st.ang, rsKm: rsKm(), rKm: x * rsKm(), dil: dil(x), hourFarH: 1 / dil(x), tideG: tideG(x), tideHorizonG: tideG(1), xSpag: xSpag(), tauMaxS: tauMax(),
        zoom: sv, clockFar, clockShip, labels: st.labels, playing: st.playing, share: shareText(),
        fall: f ? { phase: f.phase, s: f.s, x0: f.x0, xA: f.xA, xB: f.xB, T: f.T, TB: f.TB, tauH: f.tauH, tauEnd: f.tauEnd, inside: f.inside, seen: f.seen, z: f.z } : null };
    },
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
<meta property="og:title" content="{esc(OG_T)}">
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
    <p class="bh2-note" style="font-weight:400">{esc(NOTE)}</p>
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
