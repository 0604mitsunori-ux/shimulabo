# -*- coding: utf-8 -*-
"""海が、熱湯だったらシミュレーター（2026-12-07・リクエスト「海が、熱湯だったら」）
   sims/umi-nettou/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_umi_nettou.py
   ① 海辺の場面（水温スライダーで湯気・雲・霧・雨・空の色が変わる） ② 生きものは何℃まで平気？ ③ 人の感じ方メーター
   ④ 地球全体（水蒸気の温室効果・暴走温室効果・金星） ⑤ 深い海では100℃でも沸とうしない（水圧と沸点・熱水噴出孔）"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "umi-nettou"
NAME = "海が、熱湯だったらシミュレーター"
CAT = "ふしぎ・現象"
TITLE = "海が、熱湯だったらシミュレーター｜水温40℃・60℃・100℃で空・生きもの・人・地球はどうなる？｜シミュラボ"
DESC = ("海の水温を今の海（約21℃）から40℃・60℃・80℃・100℃まで上げると、湯気・雲・霧・雨、海の生きもの、人の体、地球全体がどう変わるかを"
        "アニメーションで確かめるシミュレーター。深い海では水圧で沸点が上がり、300℃をこえる熱水噴出孔でも沸とうしないわけも見られます。")
OG_T = "海が、熱湯だったらシミュレーター"
OG_D = "海の水温を100℃まで上げてみよう。湯気と雲で空はどうなる？ 魚やサンゴは？ お風呂ならどのくらい？ 地球は金星みたいになる？"
H1 = "海が、熱湯だったら<br>シミュレーター"
LEAD = ("海の水温を、今の海から40℃、60℃、100℃と上げてみましょう。海から湯気が立ちのぼり、空や雲や雨はどう変わるでしょう。"
        "海の生きもの、人の体、そして地球全体への影響も、アニメーションでたしかめられます。")
NOTE = ("💌 このシミュレーターは、リクエスト「海が、熱湯だったら」から作りました。"
        "本当には起きない「もしも」の世界です。水蒸気の量・沸点・水圧などは式で計算し、生きものや人への影響は公的な資料や研究の数字を使っています（くわしくは下の解説と参考資料）。")

# ---------- 定数（JS と同じ値。本文の数字はここで計算して入れる） ----------
T_NOW = 20.9      # 今の海面の平均水温 ℃（Climate Reanalyzer・NOAA OISST v2.1、60°S〜60°N の2024年の年平均をデータから計算）
T_9120 = 20.35    # 同・1991〜2020年の平均 ℃
T_TROP = 30.0     # 熱帯の海面 約30℃（NOAA Ocean Explorer）
T_POLE = -2.0     # 極地方の海面 約−2℃（NOAA Ocean Explorer）
T_DEEP = 4.0      # 深さ約200mより深い海の平均 約4℃（NOAA Ocean Explorer）
P0 = 0.101325     # 1気圧 MPa
RHO = 1025.0      # 海水の密度 kg/m³（めやす）
G0 = 9.80665      # 標準重力加速度 m/s²
PC = 22.064       # 水の臨界圧力 MPa（IAPWS）
TCRIT = 647.096 - 273.15   # 水の臨界温度 ℃（IAPWS）
VENT_F = 700.0    # 熱水噴出孔の水 700°F以上（NOAA Ocean Service）
VENT_C = (VENT_F - 32) * 5 / 9
VENT_D = 2450.0   # 122℃で増える微生物がとれた熱水域の深さ m（JAMSTEC 2008）
VENUS_K = 737.0   # 金星の地表の平均温度 K（NASA Venus Fact Sheet）
VENUS_BAR = 92.0  # 金星の地表の気圧 bar（同）
N = [0, 0.11670521452767e4, -0.72421316598842e6, -0.17073846940092e2, 0.12020824702470e5, -0.32325550322333e7,
     0.14915108613530e2, -0.48232657361591e4, 0.40511340542057e6, -0.23855557567849, 0.65017534844798e3]  # IAPWS-IF97 領域4


def psat(tc):
    """水の飽和蒸気圧 MPa（IAPWS-IF97 式30）"""
    T = tc + 273.15
    th = T + N[9] / (T - N[10])
    A = th * th + N[1] * th + N[2]; B = N[3] * th * th + N[4] * th + N[5]; C = N[6] * th * th + N[7] * th + N[8]
    return (2 * C / (-B + math.sqrt(B * B - 4 * A * C))) ** 4


def tsat(p):
    """圧力 p MPa での水の沸点 ℃（IAPWS-IF97 式31）"""
    b = p ** .25
    E = b * b + N[3] * b + N[6]; F = N[1] * b * b + N[4] * b + N[7]; G = N[2] * b * b + N[5] * b + N[8]
    D = 2 * G / (-F - math.sqrt(F * F - 4 * E * G))
    return (N[10] + D - math.sqrt((N[10] + D) ** 2 - 4 * (N[9] + N[10] * D))) / 2 - 273.15


def depth_p(d): return P0 + RHO * G0 * d / 1e6


T_BOIL = tsat(P0)
D_CRIT = (PC - P0) * 1e6 / (RHO * G0)
VENUS_C = VENUS_K - 273.15


def vap(t): return psat(t) / psat(T_NOW)


LIFE = [  # key, 名前, 平気な上限, すめなくなる温度, 説明
    ("coral", "サンゴ", 29, 40, "23〜29℃でいちばんよく育つ。短い時間なら40℃までたえる種類もある"),
    ("fish", "魚・クラゲ・イカなど", T_TROP, 40, "今の海でいちばん温かいのは熱帯の約30℃。それより熱い海は、ふだんの海の動物にとって未知の世界（めやす）"),
    ("euk", "熱に強い藻・カビのなかま", 60, 60, "細胞に核がある生きものは、約60℃より上では一生をすごせない"),
    ("bact", "熱に強い細菌", 100, 100, "細菌で増えられるのは100℃まで"),
    ("arch", "深海の微生物（古細菌）", 122, 122, "高い水圧のもとで122℃でも増えた記録がある"),
]


def life_status(t, ok, mx):
    if t <= ok: return "すめる"
    if t <= mx: return "くるしい"
    return "すめない"


def human(t):
    if t < 37: return "体温より低い", "海に入ると、体の熱が少しずつうばわれる（泳げる）"
    if t <= 41: return "お風呂くらい", "お風呂は41℃以下・10分までがめやす"
    if t < 44: return "熱いお風呂", "42℃に10分つかると、体温が38℃近くまで上がる"
    if t < 46: return "低温やけどの温度", "44℃に3〜4時間ふれていると、低温やけどになるといわれる"
    if t < 50: return "やけどに注意", "46℃なら30分〜1時間で低温やけどになるといわれる"
    if t < 60: return "すぐにやけど", "50℃なら2〜3分でやけどになるといわれる"
    if t < T_BOIL: return "さわれない", "もっと短い時間でやけどする（めやす）"
    return "沸とう", "海がぐつぐつにえたつ。湯気（水蒸気）でもやけどする"


PRESETS = [("今の海", T_NOW), ("30℃", 30), ("40℃", 40), ("60℃", 60), ("80℃", 80), ("100℃", 100)]


def f1(v): return f"{v:.1f}".rstrip("0").rstrip(".") if abs(v) < 100 else f"{v:,.0f}"


def vap_table():
    rows = ""
    for n, t in PRESETS:
        h = human(t)
        alive = sum(1 for _k, _n, ok, mx, _d in LIFE if t <= mx)
        rows += (f"<tr><td><b>{n}</b>{'' if n.endswith('℃') else f'（約{t:.0f}℃）'}</td><td>{psat(t) * 1000:,.1f}kPa</td>"
                 f"<td>約{f1(vap(t))}倍</td><td>{h[0]}</td><td>{alive}／{len(LIFE)}</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>海の水温</th><th>水がつくる水蒸気の圧力<br>（飽和水蒸気圧）</th>'
            '<th>空気がふくめる水蒸気<br>（今の海の何倍）</th><th>人の感じ方</th><th>すめる生きもの<br>（下の5種類のうち）</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def life_table():
    rows = "".join(f"<tr><td><b>{n}</b></td><td>{'約' if k in ('euk',) else ''}{ok:g}℃まで</td><td>{d}</td></tr>"
                   for k, n, ok, mx, d in LIFE)
    return ('<div class="tbl-scroll"><table><thead><tr><th>生きもの</th><th>平気な温度</th><th>わかっていること</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def depth_table():
    rows = ""
    for d in (0, 10, 100, 500, 1000, 2000):
        p = depth_p(d)
        rows += f"<tr><td><b>{d:,}m</b></td><td>{p:.2f}MPa（約{p / P0:,.0f}気圧）</td><td>約{tsat(p):.0f}℃</td></tr>"
    rows += (f"<tr><td><b>約{D_CRIT:,.0f}m より深い</b></td><td>{PC}MPa（約{PC / P0:,.0f}気圧）より大きい</td>"
             f"<td>沸とうという境目がなくなる（超臨界）</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>海の深さ</th><th>水圧（海面の空気の重さもふくむ）</th><th>水が沸とうする温度</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


V40, V60, V100 = vap(40), vap(60), vap(100)

FAQ = [
    ("本当の海の水温は、平均で何℃くらいですか？",
     f"海面の水温は、南緯60度から北緯60度までの平均で約{T_NOW:.0f}℃です（2024年の年平均 {T_NOW}℃、アメリカ海洋大気庁NOAAの観測データをメイン大学のClimate Reanalyzerが集計したもの）。"
     f"熱帯では約{T_TROP:.0f}℃、北極や南極の近くでは約{T_POLE:.0f}℃です。深さ約200mより深い海は、平均で約{T_DEEP:.0f}℃と冷たくなっています。"),
    ("海が40℃になったら、泳げますか？",
     "40℃はお風呂くらいの温度です。お風呂は「41℃以下・10分まで」がめやすとされていて、42℃に10分つかると体温が38℃近くまで上がるといわれます。"
     "体の熱をにがせないので、長く泳ぐのはとても危険です。サンゴも40℃では生きていけず、魚も多くは、すめなくなると考えられます。"),
    ("海が熱くなると、なぜ雲や雨がふえるのですか？",
     f"水は温度が高いほど、たくさん蒸発します。空気がふくめる水蒸気の量は、気温が1℃上がるごとに約7%ふえます（IPCC）。"
     f"このシミュレーターの計算では、海が40℃なら今の約{f1(V40)}倍、60℃なら約{f1(V60)}倍、100℃なら約{f1(V100)}倍の水蒸気を空気がふくめます。"
     "ふえた水蒸気が空の上で冷やされると、雲や霧になり、雨になって落ちてきます。"),
    ("水蒸気がふえると、なぜもっと暑くなるのですか？",
     "水蒸気は、地球でいちばん大きな温室効果ガスです（自然の温室効果への寄与は二酸化炭素の約2〜3倍）。地面や海から宇宙へにげようとする熱（赤外線）を吸いこんで、地球をあたためます。"
     "海が熱い→水蒸気がふえる→熱がにげにくい→もっと熱い、というくり返しが止まらなくなることを「暴走温室効果」といいます。金星は、この暴走温室効果で地表が約464℃になったと考えられています。"),
    ("深い海では、なぜ100℃をこえても沸とうしないのですか？",
     f"水が沸とうする温度（沸点）は、上からおされる力（圧力）が大きいほど高くなります。海では10m深くなるごとに、水圧が約1気圧ずつふえます。"
     f"深さ1000mでは約{tsat(depth_p(1000)):.0f}℃にならないと沸とうしません。さらに約{D_CRIT:,.0f}mより深いと、水は「沸とう」という境目のない状態（超臨界）になります。"
     "海底の熱水噴出孔からは、700°F（約371℃）をこえる水が出ていますが、高い水圧のために沸とうしません（NOAA）。"),
    ("いちばん熱さに強い生きものは、何℃まで生きられますか？",
     "深海の熱水噴出孔のまわりで見つかった微生物（メタノピュルス・カンドレリ 116株）は、高い水圧のもとで122℃でも増えることが確かめられています（JAMSTEC、2008年）。"
     "いっぽう、細胞に核がある生きもの（動物・植物・カビなど）は、約60℃より上では一生をすごせないと考えられています。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "水蒸気の量・沸点・水圧は、水と水蒸気の国際的な計算式（IAPWS-IF97）などで計算しています。生きものや人への影響は、参考資料の数字を使っています。"
     "ただし、「海全体の温度がいっせいに上がる」こと自体が本当には起きないので、空や雲や雨のようすは、ふんいきを伝えるための表現です。魚などの「平気な温度」は、種類によってちがうのでめやすです。"),
]
REL = [("umi-mizuon", "🌊", "いま海、冷たい？水温チェッカー"), ("joutai-henka", "🧊", "状態変化のシミュレーター"),
       ("shinkai-dive", "🐙", "深海へもぐるシミュレーター"), ("shinkai-suiatsu-3d", "🫧", "深海の水圧 3Dシミュレーター"),
       ("ondanka-taikan", "🌡️", "あなたの街、40年でこれだけ暑くなった"), ("taifuu-shikumi", "🌀", "台風のしくみシミュレーター")]

QUIZ = [
    ("問1　海の水温が40℃になると、空気がふくめる水蒸気は、今の海（約21℃）の何倍くらい？",
     f"<b>約{f1(V40)}倍</b>。水が蒸発する力（飽和水蒸気圧）は、温度が上がるとどんどん大きくなります。100℃なら約{f1(V100)}倍です。"),
    ("問2　お風呂の温度のめやすは、何℃以下？",
     "<b>41℃以下</b>（お湯につかるのは10分まで）。42℃に10分つかると、体温が38℃近くまで上がるといわれます。"),
    ("問3　深さ1000mの海の水は、何℃で沸とうする？",
     f"<b>約{tsat(depth_p(1000)):.0f}℃</b>。深さ1000mの水圧は約{depth_p(1000) / P0:.0f}気圧。上からおされる力が大きいほど、沸とうしにくくなります。"),
    ("問4　水蒸気は温室効果ガス？",
     "<b>はい</b>。しかも、地球でいちばん大きな温室効果ガスです。だから海が熱くなって水蒸気がふえると、地球はもっと暑くなります。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ</h2>
<p>上のスライダーで<b>海全体の水温</b>を、今の海（約{T_NOW:.0f}℃）から100℃まで変えられます。「▶ 温度を上げていく」をおすと、自動でゆっくり上がっていきます。水温に合わせて、次のものが変わります。</p>
<ul>
<li><b>空気がふくめる水蒸気の量</b>：水がつくる水蒸気の圧力（飽和水蒸気圧）を、水と水蒸気の国際的な計算式（IAPWS-IF97）で計算し、今の海の何倍かを出しています。湯気・雲・霧・雨の多さは、この倍率で決めています。</li>
<li><b>生きもの</b>：サンゴ・魚など・熱に強い藻やカビ・熱に強い細菌・深海の微生物の5種類が、その温度で「すめる」「くるしい」「すめない」のどれかを、参考資料の数字で決めています。</li>
<li><b>人の感じ方</b>：お風呂の温度のめやすと、やけどになる温度と時間の数字で決めています。</li>
<li><b>深い海の沸点</b>：海の深さから水圧を計算し、その圧力で水が沸とうする温度を、同じ計算式で出しています。</li>
</ul>

<h2>本当の海は、何℃？</h2>
<p>海面の水温は、南緯60度から北緯60度までの平均で<b>約{T_NOW:.0f}℃</b>です（2024年の年平均 {T_NOW}℃）。熱帯の海では約{T_TROP:.0f}℃、北極や南極の近くでは約{T_POLE:.0f}℃です。深さ約200mより深い海はとても冷たく、平均で約{T_DEEP:.0f}℃です。</p>
<p>この海面の平均水温は、1991〜2020年の平均（{T_9120}℃）とくらべて、2024年は約{T_NOW - T_9120:.1f}℃高くなっていました。0.6℃は小さく見えますが、海はとても大きいので、あたためるには大きなエネルギーが要ります。</p>

<h2>海が熱くなると、空はどうなる？</h2>
<p>水は温度が高いほど、たくさん蒸発します。空気がふくめる水蒸気の量は、気温が1℃上がるごとに約7%ふえます（IPCC）。温度が高くなるほど、ふえ方はどんどん大きくなります。</p>
{vap_table()}
<p>水蒸気は目に見えませんが、空の上で冷やされると小さな水のつぶになり、雲や霧になります。つぶが集まって重くなると、雨になって落ちてきます。だから、海が熱くなるほど、湯気・雲・霧・雨がふえ、太陽の光は雲にさえぎられていきます。</p>

<h2>海の生きものは、何℃まで平気？</h2>
{life_table()}
<p>サンゴは、夏のいつもの最高の水温より1℃高い状態が続くだけで「白化（はっか）」しやすくなります（NOAA Coral Reef Watch）。白化とは、サンゴの中にすむ小さな藻がいなくなって、サンゴが白く見えることです。白化が長く続くと、サンゴは死んでしまいます。</p>
<p>いっぽう、深海の熱水噴出孔のまわりには、100℃をこえても生きられる微生物がいます。生きものの中には、とても熱さに強いなかまもいるのです。</p>

<h2>人にとっての温度</h2>
<ul>
<li><b>お風呂は41℃以下・10分まで</b>がめやすです。42℃のお湯に10分つかると、体温が38℃近くまで上がり、意識がぼんやりする危険が高まるといわれます（政府広報）。</li>
<li><b>低温やけど</b>：44℃では3〜4時間、46℃では30分〜1時間、50℃では2〜3分ふれていると、やけどになるといわれます（東京都）。</li>
<li>それより熱いお湯は、もっと短い時間でやけどします。100℃の湯気（水蒸気）でもやけどします。</li>
</ul>
<p>このシミュレーターでは、波打ちぎわのぬれた砂も、海の水とほぼ同じ温度になると考えています。海が熱湯なら、はだしで歩くこともできません。</p>

<h2>地球全体では？ 水蒸気の温室効果</h2>
<p>水蒸気は、地球でいちばん大きな温室効果ガスです。自然の温室効果への寄与は、二酸化炭素の約2〜3倍と計算されています（IPCC）。地面や海は、宇宙へ熱（赤外線）を出して冷えますが、水蒸気はこの熱を吸いこんで、地球をあたためます。</p>
<p>海が熱くなると水蒸気がふえ、熱がにげにくくなって、もっと熱くなります。このくり返しが止まらなくなることを<b>暴走温室効果</b>といいます。金星は、若いころには海があったかもしれないと考えられていますが、今は暴走温室効果で地表が約{VENUS_C:.0f}℃（{VENUS_K:.0f}K）、気圧は地球の約{VENUS_BAR:.0f}倍です（NASA）。海が熱湯の地球は、金星のような星に近づいていくイメージです。</p>

<h2>深い海では、100℃でも沸とうしない</h2>
<p>水が沸とうする温度（沸点）は、上からおされる力（圧力）で変わります。山の上で気圧が低いと100℃より低い温度で沸とうするのと反対に、海の深い所では水圧が大きいので、100℃をこえても沸とうしません。海水の密度を{RHO:,.0f}kg/m³として計算すると、次のようになります。</p>
{depth_table()}
<p>水は、圧力が{PC}MPa、温度が約{TCRIT:.0f}℃をこえると、液体とも気体ともいえない「超臨界」という状態になり、「沸とう」という境目がなくなります。海底の熱水噴出孔からは、700°F（約{VENT_C:.0f}℃）をこえる水がふき出していますが、高い水圧のために沸とうしません（NOAA）。122℃で増える微生物がとれたのも、インド洋の深さ{VENT_D:,.0f}mの熱水域でした（JAMSTEC）。</p>

<h2>たしかめクイズ</h2>
<div class="un-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>海全体の水温が、深い所までいっせいに同じ温度になるとしています。本当には起きない「もしも」の世界です。</li>
<li>空・雲・霧・雨のようすは、空気がふくめる水蒸気の量（倍率）に合わせた表現で、天気を計算したものではありません。</li>
<li>海水は塩がとけているので、真水より少しだけ沸点が高くなりますが、ここでは真水の式で計算しています。</li>
<li>深い海の水圧は、海水の密度を{RHO:,.0f}kg/m³（めやす）で一定として計算しています。本当は深いほど少しだけ重くなります。</li>
<li>魚・クラゲなどの「平気な温度」は種類によって大きくちがうので、めやすです。熱帯の海の約{T_TROP:.0f}℃までを「平気」、40℃をこえると「すめない」としています。</li>
<li>波打ちぎわの砂は、海の水と同じ温度として考えています。</li>
<li>地球全体の絵の温度計は、くり返しのしくみを伝えるためのイメージで、地球の気温を計算したものではありません。</li>
</ul>

<h2>まとめ：本当の海は約{T_NOW:.0f}℃。今の海の温度は大事</h2>
<p>本当の海の海面は平均で約{T_NOW:.0f}℃、深い海は約{T_DEEP:.0f}℃です。海が熱湯になることはありませんが、海の温度が少し上がるだけでも、サンゴが白化したり、空気中の水蒸気がふえて大雨がふえたりします。海の温度は、地球の天気や生きものを守るカギです。電気を大切に使う、ごみをへらすなど、身近なことから海を守っていきましょう。</p>
"""

REFS = [
    "Climate Reanalyzer（米メイン大学 Climate Change Institute）“Daily Sea Surface Temperature” World (60°S–60°N)、データ：NOAA OISST v2.1 https://climatereanalyzer.org/clim/sst_daily/ （日ごとのデータから年平均を計算：2024年 20.9℃、1991〜2020年平均 20.35℃）",
    "NOAA Ocean Exploration “How does the temperature of ocean water vary?” https://oceanexplorer.noaa.gov/facts/temp-vary.html （熱帯 約30℃、極 約−2℃、深さ約200mより深い海 平均約4℃）",
    "NOAA Ocean Service “What is a hydrothermal vent?” https://oceanservice.noaa.gov/facts/vents.html （熱水噴出孔の水は700°F以上、高い水圧のため沸とうしない）",
    "IAPWS R7-97(2012) “Revised Release on the IAPWS Industrial Formulation 1997 for the Thermodynamic Properties of Water and Steam” https://www.iapws.org/relguide/IF97-Rev.html （飽和水蒸気圧・沸点の式、臨界点 22.064MPa・647.096K）",
    "気象庁 訳「IPCC第5次評価報告書 第1作業部会 よくある質問と回答 FAQ 8.1 水蒸気は気候変動にどのように重要なのか？」https://www.data.jma.go.jp/cpdinfo/ipcc/ar5/ipcc_ar5_wg1_faq8.1_jpn.pdf （水蒸気は第一の温室効果ガス・二酸化炭素の約2〜3倍、気温1℃あたり水蒸気が約7%増加）",
    "NASA “Venus Fact Sheet” https://nssdc.gsfc.nasa.gov/planetary/factsheet/venusfact.html （地表の平均温度 737K、地表の気圧 92bar）／NASA Science “Venus: Facts” https://science.nasa.gov/venus/venus-facts/ （暴走温室効果、若いころは海があった可能性）",
    "NOAA Ocean Service “Corals: Coral Reef Distribution” https://oceanservice.noaa.gov/education/tutorial_corals/coral05_distribution.html （23〜29℃でよく育つ、短時間なら40℃までたえる種類も）",
    "NOAA Coral Reef Watch “Methodology” https://coralreefwatch.noaa.gov/product/5km/methodology.php （夏のいつもの最高の月平均水温より1℃高い温度が白化のしきい値）",
    "Clarke, A. (2014) “The thermal limits to life on Earth”, International Journal of Astrobiology 13: 141–154 https://doi.org/10.1017/S1473550413000438 （核のある生きものは約60℃より上で一生をすごせない、細菌は100℃、古細菌は122℃まで）",
    "JAMSTEC プレスリリース（2008年7月29日）「122℃で増殖する超好熱メタン菌」https://www.jamstec.go.jp/j/about/press_release/20080729/ （Methanopyrus kandleri 116株、高圧下で122℃、インド洋 水深2,450mの熱水域）",
    "政府広報オンライン 音声広報CD「明日への声」2022年11月 トラック5 https://www.gov-online.go.jp/pr/media/cd/202211/202211_05.html （湯温は41度以下・10分まで、42度10分で体温38度近く）",
    "東京都生活文化局 低温やけどの注意喚起（2020年11月30日）https://www.shouhiseikatu.metro.tokyo.lg.jp/attention/documents/20201130_teionyakedo.pdf （44℃で3〜4時間、46℃で30分〜1時間、50℃で2〜3分。もとは山田幸生「低温やけどについて」製品と安全72号）",
    "海水の密度 1,025kg/m³ は、このページで使っためやすです。60℃をこえるお湯の「すぐにやけど」も、めやすの表現です。",
]

STAGE = r"""
<style>
.panel h2.un-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.un-h:first-child{margin-top:0}
#unWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #cbd5e1;background:#a9dcff}
#unMain{display:block;width:100%;aspect-ratio:16/10;touch-action:pan-y}
#unWrap:fullscreen{display:flex;flex-direction:column;border-radius:0;border:0;background:#000}
#unWrap:fullscreen #unMain{flex:1;aspect-ratio:auto;min-height:0}
#unWrap:fullscreen .un-fsbar{display:flex}
.un-ov{position:absolute;right:8px;top:8px;display:flex;gap:6px}
.un-ov button{border:0;border-radius:999px;background:rgba(15,23,42,.78);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;cursor:pointer;min-height:38px}
.un-fsbar{display:none;align-items:center;gap:10px;padding:8px 12px;background:#0f172a;color:#fff;font-size:13px;font-weight:700}
.un-fsbar input{flex:1}
.un-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.un-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.un-ctrl .btn{width:auto;padding:11px 18px;min-height:44px}
.un-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.un-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px}
.un-chips button.on{background:#fff1f2;border-color:#e11d48;color:#9f1239}
.un-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.un-slider{margin-top:10px}
.un-slider label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:14px;margin-bottom:4px}
.un-slider label b{font-size:22px;color:#be123c;font-variant-numeric:tabular-nums}
.un-slider input[type=range]{width:100%;height:34px;accent-color:#e11d48}
.un-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.un-sum div{background:#fff1f2;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.un-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.un-sum b{display:block;font-size:16.5px;color:#9f1239;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.un-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.un-sum.un-sum3{grid-template-columns:repeat(3,minmax(0,1fr))}
.un-note{font-size:13.5px;color:var(--ink);background:#fff1f2;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700}
#unLife{display:block;width:100%;border-radius:14px;background:#f8fafc;border:1px solid var(--line)}
#unHuman{display:block;width:100%;aspect-ratio:3/1;border-radius:14px;background:#0f172a}
#unEarth{display:block;width:100%;aspect-ratio:16/10;border-radius:14px;background:#030712}
#unDeep{display:block;width:100%;aspect-ratio:16/11;border-radius:14px;background:#0b2545;touch-action:pan-y}
.un-cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:10px}
.un-cards div{background:#f8fafc;border:1px solid var(--line);border-radius:12px;padding:10px 12px;font-size:13px;line-height:1.65;min-width:0}
.un-cards b{display:block;color:#9f1239;font-size:14px}
.un-formula{font-size:12.5px;color:var(--ink-2);margin:8px 0 0;line-height:1.7}
.un-end{background:linear-gradient(135deg,#e0f2fe,#ecfeff);border:1px solid #bae6fd;border-radius:14px;padding:14px 16px;margin-top:12px;font-size:14px;line-height:1.8}
.un-end b{color:#0369a1}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:560px}
.un-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.un-quiz summary{cursor:pointer;font-weight:700}
.un-quiz p{margin:8px 0 2px}
@media (max-width:760px){.un-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#unMain{aspect-ratio:1/1}#unHuman{aspect-ratio:3/1.3}#unEarth{aspect-ratio:1/1.4}#unDeep{aspect-ratio:4/5}.un-cards{grid-template-columns:1fr}.un-sum.un-sum3{grid-template-columns:1fr}.un-sum3 div{display:grid;grid-template-columns:1fr auto;align-items:center;text-align:left;column-gap:8px}.un-sum3 small{grid-column:1/-1}.un-sum b{font-size:15px}.un-ctrl .btn{padding:11px 14px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="un-h">① 海の水温を上げてみる</h2>
    <div id="unWrap">
      <canvas id="unMain" aria-label="海辺の場面。水温が上がると湯気・雲・霧・雨がふえ、空の色が変わります"></canvas>
      <div class="un-ov"><button type="button" id="unPlay2" aria-label="再生・一時停止">▶</button><button type="button" id="unFs">⛶ 全画面</button></div>
      <div class="un-fsbar"><span>🌊 水温</span><input type="range" id="unT2" min="0" max="1000" step="1" value="0" aria-label="海の水温（全画面）"><span id="unTV2"></span></div>
    </div>
    <div class="un-slider">
      <label for="unT"><span>🌊 海の水温</span><b id="unTV"></b></label>
      <input type="range" id="unT" min="0" max="1000" step="1" value="0" aria-label="海の水温">
    </div>
    <div class="un-chips" id="unPre"></div>
    <div class="un-ctrl">
      <button class="btn btn-primary" id="unPlay" type="button">▶ 温度を上げていく</button>
      <button class="btn btn-ghost" id="unReset" type="button">↩ 今の海にもどす</button>
    </div>
    <div class="un-sum">
      <div><span>海の水温</span><b id="sT"></b><small id="sTs"></small></div>
      <div><span>空気がふくめる水蒸気</span><b id="sV"></b><small>今の海とくらべて</small></div>
      <div><span>人の感じ方</span><b id="sH"></b><small id="sHs"></small></div>
      <div><span>すめる生きもの</span><b id="sL"></b><small>下の5種類のうち</small></div>
    </div>
    <p class="un-note" id="unNote"></p>

    <h2 class="un-h">② 海の生きものは、何℃まで平気？</h2>
    <canvas id="unLife" aria-label="5種類の生きものが平気な温度の帯と、いまの海の水温"></canvas>
    <p class="un-hint">緑の帯＝平気、黄色＝くるしい、赤＝すめない。赤い線が、いまの海の水温です（上のスライダーと連動）。</p>

    <h2 class="un-h">③ 人にとっては？ 3つのメーター</h2>
    <canvas id="unHuman" aria-label="お風呂メーター、やけど危険メーター、水蒸気メーター"></canvas>
    <div class="un-cards">
      <div><b>🛁 お風呂メーター</b><span id="cBath"></span></div>
      <div><b>🔥 やけど危険メーター</b><span id="cBurn"></span></div>
      <div><b>💨 水蒸気メーター</b><span id="cVap"></span></div>
    </div>

    <h2 class="un-h">④ 地球全体では？ 水蒸気の温室効果</h2>
    <canvas id="unEarth" aria-label="地球と、熱がにげにくくなるくり返しのしくみ"></canvas>
    <p class="un-note" id="unEarthNote"></p>

    <h2 class="un-h">⑤ 深い海では、100℃でも沸とうしない？</h2>
    <canvas id="unDeep" aria-label="海の深さと、水が沸とうする温度のグラフ。熱水噴出孔のようす"></canvas>
    <div class="un-slider">
      <label for="unD"><span>⬇ しらべる深さ</span><b id="unDV"></b></label>
      <input type="range" id="unD" min="0" max="3000" step="5" value="1000" aria-label="しらべる深さ">
    </div>
    <div class="un-chips" id="unDP"><span class="un-lab">深さ</span>
      <button type="button" data-d="0">海面</button><button type="button" data-d="10">10m</button><button type="button" data-d="100">100m</button><button type="button" data-d="1000">1000m</button><button type="button" data-d="crit">超臨界の境目</button><button type="button" data-d="vent">熱水噴出孔</button>
    </div>
    <div class="un-sum un-sum3">
      <div><span>水圧</span><b id="dP"></b><small id="dPs"></small></div>
      <div><span>水が沸とうする温度</span><b id="dB"></b><small id="dBs"></small></div>
      <div><span>いまの海（①の水温）は？</span><b id="dS"></b><small id="dSs"></small></div>
    </div>
    <p class="un-formula">計算のしかた：水圧（MPa）＝ 0.101325 ＋ 1025 × 9.80665 × 深さ（m）÷ 1,000,000。沸点は、水と水蒸気の国際的な計算式（IAPWS-IF97）でその圧力から計算しています。</p>

    <div class="un-end" id="unEnd"></div>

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
  const lerp = (a, b, t) => a + (b - a) * t;
  const sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const R = rng(20261207);

  // ---------- 定数（出どころは記事の「参考にした資料」） ----------
  const T_NOW = 20.9, T_MAX = 100, T_TROP = 30, T_DEEP = 4, P0 = 0.101325, RHO = 1025, G0 = 9.80665, PC = 22.064, TCRIT = 647.096 - 273.15;
  const VENT_C = (700 - 32) * 5 / 9, VENT_D = 2450, VENUS_C = 737 - 273.15;
  const N = [0, 0.11670521452767e4, -0.72421316598842e6, -0.17073846940092e2, 0.12020824702470e5, -0.32325550322333e7, 0.14915108613530e2, -0.48232657361591e4, 0.40511340542057e6, -0.23855557567849, 0.65017534844798e3];
  function psat(tc) { const T = tc + 273.15, th = T + N[9] / (T - N[10]), A = th * th + N[1] * th + N[2], B = N[3] * th * th + N[4] * th + N[5], C = N[6] * th * th + N[7] * th + N[8]; return Math.pow(2 * C / (-B + Math.sqrt(B * B - 4 * A * C)), 4); }
  function tsat(p) { const b = Math.pow(p, .25), E = b * b + N[3] * b + N[6], F = N[1] * b * b + N[4] * b + N[7], G = N[2] * b * b + N[5] * b + N[8], D = 2 * G / (-F - Math.sqrt(F * F - 4 * E * G)); return (N[10] + D - Math.sqrt((N[10] + D) * (N[10] + D) - 4 * (N[9] + N[10] * D))) / 2 - 273.15; }
  const T_BOIL = tsat(P0);
  const depthP = d => P0 + RHO * G0 * d / 1e6;
  const D_CRIT = (PC - P0) * 1e6 / (RHO * G0);
  const boilAt = d => { const p = depthP(d); return p >= PC ? null : tsat(p); };
  const PS_NOW = psat(T_NOW), vap = t => psat(t) / PS_NOW, VMAX = vap(T_MAX);
  const wetK = t => clamp(Math.log(vap(t)) / Math.log(VMAX), 0, 1);   // 0（今の海）〜1（100℃）水蒸気の多さ（対数）
  const LIFE = [
    { k: 'coral', n: 'サンゴ', ok: 29, max: 40, why: ['23〜29℃でよく育つ', '白くなる（白化）', '40℃をこえて すめない'] },
    { k: 'fish', n: '魚・クラゲなど', ok: T_TROP, max: 40, why: ['ふだんの海', '熱帯より熱い（めやす）', '40℃をこえて すめない（めやす）'] },
    { k: 'euk', n: '熱に強い藻・カビ', ok: 60, max: 60, why: ['約60℃まで平気', '', '約60℃をこえて すめない'] },
    { k: 'bact', n: '熱に強い細菌', ok: 100, max: 100, why: ['100℃まで増えられる', '', '100℃をこえて すめない'] },
    { k: 'arch', n: '深海の微生物', ok: 122, max: 122, why: ['高い水圧で122℃まで', '', ''] },
  ];
  const lifeStat = (L, t) => t <= L.ok + 1e-9 ? 'ok' : t <= L.max + 1e-9 ? 'warn' : 'no';
  const STAT_T = { ok: 'すめる', warn: 'くるしい', no: 'すめない' };
  function human(t) {
    if (t < 37) return { lv: 0, n: '体温より低い', s: '泳げる', d: '海に入ると、体の熱が少しずつうばわれます。泳ぐことができます。', face: t < 30 ? '😄' : '🙂' };
    if (t <= 41) return { lv: 1, n: 'お風呂くらい', s: '長く入らない', d: 'お風呂は「41℃以下・10分まで」がめやす。泳ぎつづけると体に熱がこもります。', face: '😌' };
    if (t < 44) return { lv: 2, n: '熱いお風呂', s: '危ない', d: '42℃に10分つかると、体温が38℃近くまで上がるといわれます。', face: '😅' };
    if (t < 46) return { lv: 3, n: '低温やけど', s: '3〜4時間で', d: '44℃に3〜4時間ふれていると、低温やけどになるといわれます。', face: '😣' };
    if (t < 50) return { lv: 4, n: 'やけど注意', s: '30分〜1時間で', d: '46℃なら30分〜1時間で、低温やけどになるといわれます。', face: '🥵' };
    if (t < 60) return { lv: 5, n: 'すぐやけど', s: '2〜3分で', d: '50℃なら2〜3分でやけどになるといわれます。', face: '🥵' };
    if (t < T_BOIL - 1e-6) return { lv: 6, n: 'さわれない', s: 'すぐにやけど', d: 'もっと短い時間でやけどします（めやす）。海には近づけません。', face: '😱' };
    return { lv: 7, n: '沸とう', s: '近づけない', d: '海がぐつぐつにえたっています。湯気（水蒸気）でもやけどします。', face: '😱' };
  }
  function calc(t) {
    t = clamp(+t, T_NOW, T_MAX);
    const h = human(t), life = LIFE.map(L => ({ k: L.k, name: L.n, status: lifeStat(L, t), statusText: STAT_T[lifeStat(L, t)], okUpTo: L.ok, limit: L.max }));
    const k = wetK(t);
    return {
      T: +t.toFixed(2), boilC: +T_BOIL.toFixed(2), boiling: t >= T_BOIL - 1e-6, psatKPa: +(psat(t) * 1000).toFixed(2), vaporRatio: +vap(t).toFixed(2),
      vaporPctPerC: +((psat(t + .5) / psat(t - .5) - 1) * 100).toFixed(1),
      human: { level: h.lv, title: h.n, text: h.d }, life, liveCount: life.filter(x => x.status !== 'no').length,
      earth: { feedback: +k.toFixed(3), text: earthText(k), venusC: Math.round(VENUS_C) },
      scene: { steam: +k.toFixed(3), fog: +sm((k - .15) / .85).toFixed(3), rain: +clamp((k - .35) / .65, 0, 1).toFixed(3), boil: +clamp((t - 85) / (T_BOIL - 85), 0, 1).toFixed(3) },
    };
  }
  function earthText(k) {
    if (k < .08) return '今の地球。水蒸気は熱を吸いこみますが、熱の一部は宇宙へにげて、つりあっています。';
    if (k < .4) return '海から水蒸気がふえ、宇宙へにげる熱が少しへりました。地球は今より暑くなっていきます。';
    if (k < .8) return '水蒸気がとても多くなり、熱がにげにくい→もっと暑い→もっと水蒸気、のくり返しが強くなっています。';
    return '「暴走温室効果」のイメージ。くり返しが止まらなくなると、金星（地表 約' + Math.round(VENUS_C) + '℃）のような星に近づきます。';
  }

  // ---------- 状態 ----------
  const st = { T: T_NOW, Td: T_NOW, play: false, rate: 1, depth: 1000, depthD: 1000 };
  let TT = 0;
  const f1 = v => v < 10 ? v.toFixed(1) : v < 100 ? v.toFixed(0) : Math.round(v).toLocaleString('ja-JP');
  const tFromS = v => T_NOW + (T_MAX - T_NOW) * v / 1000, sFromT = t => Math.round((t - T_NOW) / (T_MAX - T_NOW) * 1000);
  const tTxt = t => (Math.abs(t - T_NOW) < .05 ? '約21℃（今の海）' : (t >= 99.95 ? '100' : t.toFixed(t < 99.5 ? 0 : 1)) + '℃');

  // ---------- キャンバス ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x];
  }
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const EFONT = '"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif';
  function pill(c, W, Hh, text, x, y, align, col, size, bg) {
    size = size || 12; c.font = `700 ${size}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 14, hh = size + 10;
    const x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 3, Math.max(3, W - w - 3)), y0 = clamp(y - hh / 2, 3, Hh - hh - 3);
    c.fillStyle = bg || 'rgba(15,23,42,.72)'; c.beginPath(); c.roundRect ? c.roundRect(x0, y0, w, hh, hh / 2) : c.rect(x0, y0, w, hh); c.fill();
    c.fillStyle = col || '#f8fafc'; c.textAlign = 'left'; c.fillText(text, x0 + 7, y0 + hh / 2 + .5);
    return { x: x0, y: y0, w, h: hh };
  }
  function emoji(c, e, x, y, size, flip) { c.save(); c.translate(x, y); if (flip) c.scale(-1, 1); c.font = `${size}px ${EFONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(e, 0, 0); c.restore(); }
  function mix(a, b, t) { t = clamp(t, 0, 1); const p = s => [parseInt(s.slice(1, 3), 16), parseInt(s.slice(3, 5), 16), parseInt(s.slice(5, 7), 16)]; const A = p(a), B = p(b); return `rgb(${Math.round(lerp(A[0], B[0], t))},${Math.round(lerp(A[1], B[1], t))},${Math.round(lerp(A[2], B[2], t))})`; }
  function keys(list, t) { t = clamp(t, 0, 1); const n = list.length - 1, i = Math.min(n - 1, Math.floor(t * n)); return mix(list[i], list[i + 1], t * n - i); }
  // やわらかい丸（湯気・雲・霧用のスプライト）
  const PUFF = document.createElement('canvas'); PUFF.width = PUFF.height = 64;
  { const p = PUFF.getContext('2d'), g = p.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.5, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)'); p.fillStyle = g; p.fillRect(0, 0, 64, 64); }
  const SMOKE = document.createElement('canvas'); SMOKE.width = SMOKE.height = 64;
  { const p = SMOKE.getContext('2d'), g = p.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(150,150,160,1)'); g.addColorStop(.55, 'rgba(110,112,124,.5)'); g.addColorStop(1, 'rgba(90,92,104,0)'); p.fillStyle = g; p.fillRect(0, 0, 64, 64); }

  // ---------- 生きものの絵 ----------
  function drawFish(c, x, y, s, dir, col, ph) {
    c.save(); c.translate(x, y); c.scale(dir, 1);
    const wag = Math.sin(ph) * .35;
    c.fillStyle = col; c.beginPath(); c.ellipse(0, 0, s, s * .5, 0, 0, 6.3); c.fill();
    c.beginPath(); c.moveTo(-s * .8, 0); c.lineTo(-s * 1.5, -s * (.5 + wag)); c.lineTo(-s * 1.5, s * (.5 - wag)); c.closePath(); c.fill();
    c.fillStyle = 'rgba(255,255,255,.35)'; c.beginPath(); c.ellipse(s * .1, -s * .15, s * .5, s * .14, 0, 0, 6.3); c.fill();
    c.fillStyle = '#0f172a'; c.beginPath(); c.arc(s * .55, -s * .1, Math.max(1.2, s * .1), 0, 6.3); c.fill();
    c.restore();
  }
  function drawJelly(c, x, y, s, ph, col) {
    c.save(); c.translate(x, y);
    const pul = 1 + Math.sin(ph) * .12;
    c.fillStyle = col || 'rgba(244,190,255,.75)'; c.beginPath(); c.ellipse(0, 0, s * pul, s * .75 / pul, 0, Math.PI, 0); c.closePath(); c.fill();
    c.strokeStyle = 'rgba(244,190,255,.6)'; c.lineWidth = 1.4;
    for (let i = -2; i <= 2; i++) { c.beginPath(); c.moveTo(i * s * .32, 0); for (let j = 1; j <= 6; j++) c.lineTo(i * s * .32 + Math.sin(ph * 1.3 + j * .9 + i) * s * .14, j * s * .28); c.stroke(); }
    c.restore();
  }
  function drawCoral(c, x, y, s, bleach, seed) {
    const r = rng(seed), col = mix('#fb7185', '#f8fafc', bleach), col2 = mix('#f97316', '#e2e8f0', bleach);
    c.save(); c.lineCap = 'round';
    function br(x0, y0, a, len, w, d) {
      const x1 = x0 + Math.cos(a) * len, y1 = y0 + Math.sin(a) * len;
      c.strokeStyle = d % 2 ? col2 : col; c.lineWidth = w; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke();
      if (d < 4) { br(x1, y1, a - .35 - r() * .3, len * .72, w * .72, d + 1); br(x1, y1, a + .35 + r() * .3, len * .72, w * .72, d + 1); }
      else { c.fillStyle = col; c.beginPath(); c.arc(x1, y1, w * .9, 0, 6.3); c.fill(); }
    }
    br(x, y, -Math.PI / 2 + (r() - .5) * .3, s, s * .22, 0);
    c.restore();
  }
  function drawMicrobe(c, x, y, s, k, ph) {
    c.save(); c.translate(x, y); c.rotate(ph * .3);
    if (k === 'euk') { c.fillStyle = '#4ade80'; c.beginPath(); c.arc(0, 0, s * .55, 0, 6.3); c.fill(); c.fillStyle = '#166534'; c.beginPath(); c.arc(s * .12, -s * .05, s * .2, 0, 6.3); c.fill(); }
    else if (k === 'bact') { c.fillStyle = '#facc15'; c.beginPath(); c.roundRect ? c.roundRect(-s * .7, -s * .28, s * 1.4, s * .56, s * .28) : c.rect(-s * .7, -s * .28, s * 1.4, s * .56); c.fill(); c.strokeStyle = '#a16207'; c.lineWidth = 1.2; c.beginPath(); c.moveTo(s * .7, 0); for (let i = 1; i < 5; i++) c.lineTo(s * .7 + i * s * .15, Math.sin(ph * 4 + i) * s * .15); c.stroke(); }
    else { c.fillStyle = '#fb923c'; c.beginPath(); for (let i = 0; i < 16; i++) { const a = i / 16 * 6.283, rr = i % 2 ? s * .4 : s * .6; c.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); } c.closePath(); c.fill(); c.fillStyle = '#7c2d12'; c.beginPath(); c.arc(0, 0, s * .16, 0, 6.3); c.fill(); }
    c.restore();
  }
  function noMark(c, x, y, r, a) {
    if (a <= .01) return; c.save(); c.globalAlpha = a; c.strokeStyle = '#e11d48'; c.lineWidth = Math.max(2, r * .18);
    c.beginPath(); c.arc(x, y, r, 0, 6.3); c.stroke(); c.beginPath(); c.moveTo(x - r * .7, y - r * .7); c.lineTo(x + r * .7, y + r * .7); c.stroke(); c.restore();
  }

  // ---------- ① 海辺の場面 ----------
  const cv = $('unMain');
  const CLOUDS = Array.from({ length: 16 }, (_, i) => ({ x: R(), y: .05 + R() * .26, s: .6 + R() * .9, v: .006 + R() * .012, a: 0, n: 4 + Math.floor(R() * 4), o: Array.from({ length: 7 }, () => [R() - .5, R() - .5, .5 + R() * .6]) }));
  const DROPS = Array.from({ length: 260 }, () => ({ x: R(), y: R(), v: .9 + R() * .5, l: .5 + R() * .7 }));
  const STEAM = []; const BUB = [];
  const FISH = Array.from({ length: 8 }, (_, i) => ({ x: R(), y: .25 + R() * .55, s: .7 + R() * .5, v: (.03 + R() * .03) * (R() < .5 ? -1 : 1), ph: R() * 6, col: ['#f59e0b', '#38bdf8', '#f472b6', '#facc15', '#34d399'][i % 5] }));
  const JELLY = Array.from({ length: 3 }, () => ({ x: .1 + R() * .45, y: .25 + R() * .3, ph: R() * 6, v: .005 + R() * .01 }));
  const MICRO = Array.from({ length: 26 }, () => ({ x: R() * .6, y: R(), ph: R() * 6 }));
  const vis = { coral: 1, fish: 1, jelly: 1, swim: 1, micro: 1 };
  let steamAcc = 0, bubAcc = 0, flash = 0, flashT = 3;
  function simScene(dt, W, Hh) {
    const t = st.Td, k = wetK(t), boil = clamp((t - 85) / (T_BOIL - 85), 0, 1), hz = Hh * .44;
    for (const cl of CLOUDS) { cl.x += cl.v * dt * (1 + k * 2.5); if (cl.x > 1.25) cl.x -= 1.5; }
    const nCloud = 3 + k * 13;
    CLOUDS.forEach((cl, i) => { const tgt = i < nCloud ? clamp(nCloud - i, 0, 1) : 0; cl.a += (tgt - cl.a) * (1 - Math.exp(-dt * 2)); });
    const rain = clamp((k - .35) / .65, 0, 1);
    for (const d of DROPS) { d.y += d.v * dt * 1.6; d.x -= dt * .05 * (1 + k); if (d.y > 1) { d.y -= 1; d.x = R() * 1.1; } if (d.x < -.05) d.x += 1.1; }
    // 湯気
    const seaR = W * .66;
    steamAcc += dt * (k * k * 90 + k * 25 + boil * 120);
    while (steamAcc > 1) { steamAcc -= 1; if (STEAM.length < 420) STEAM.push({ x: R() * seaR, y: hz + 4 + R() * 10, vx: -4 - R() * 10 - k * 14, vy: -(14 + R() * 22) * (1 + boil), s: 6 + R() * 10, life: 0, max: 2.4 + R() * 2.6 }); }
    for (let i = STEAM.length - 1; i >= 0; i--) { const p = STEAM[i]; p.life += dt; p.x += p.vx * dt; p.y += p.vy * dt; p.s += dt * (10 + k * 14); if (p.life > p.max) STEAM.splice(i, 1); }
    // あわ
    bubAcc += dt * boil * boil * 70;
    while (bubAcc > 1) { bubAcc -= 1; if (BUB.length < 120) BUB.push({ x: R() * seaR * .95, y: Hh - R() * (Hh - hz) * .3, r: 1 + R() * 2, v: 40 + R() * 60 }); }
    for (let i = BUB.length - 1; i >= 0; i--) { const b = BUB[i]; b.y -= b.v * dt; b.r += dt * 1.2; b.x += Math.sin(TT * 6 + i) * .4; if (b.y < hz + 6) { BUB.splice(i, 1); if (STEAM.length < 420) STEAM.push({ x: b.x, y: hz + 2, vx: -6, vy: -40 - R() * 30, s: 5 + b.r * 2, life: 0, max: 1.6 }); } }
    for (const f of FISH) { const slow = lifeStat(LIFE[1], t) === 'ok' ? 1 : .45; f.x += f.v * dt * slow; f.ph += dt * 8 * slow; if (f.x > .62) { f.v = -Math.abs(f.v); } if (f.x < .03) f.v = Math.abs(f.v); const tgtY = lifeStat(LIFE[1], t) === 'warn' ? .8 : f.y; f.y += (tgtY - f.y) * dt * .4; }
    for (const j of JELLY) { j.ph += dt * 2.2; j.y += Math.sin(j.ph) * dt * .02; j.x += j.v * dt; if (j.x > .58 || j.x < .05) j.v *= -1; }
    const tgt = { coral: t <= 40 ? 1 : 0, fish: t <= 40 ? 1 : 0, jelly: t <= 40 ? 1 : 0, swim: t <= 37 ? 1 : 0, micro: 1 };
    for (const key in vis) vis[key] += (tgt[key] - vis[key]) * (1 - Math.exp(-dt * 2.5));
    if (k > .75) { flashT -= dt; if (flashT < 0) { flash = 1; flashT = 3 + R() * 5; } }
    flash = Math.max(0, flash - dt * 3.5);
  }
  let W1 = 600, H1 = 375;
  function drawScene() {
    const [w, h, c] = fit(cv); W1 = w; H1 = h;
    const t = st.Td, k = wetK(t), fog = sm((k - .15) / .85), rain = clamp((k - .35) / .65, 0, 1), boil = clamp((t - 85) / (T_BOIL - 85), 0, 1), hz = h * .44;
    // 空
    const sky = c.createLinearGradient(0, 0, 0, hz);
    sky.addColorStop(0, keys(['#2f86d6', '#5b8fbf', '#6f8496', '#8a9095'], k)); sky.addColorStop(1, keys(['#bfe6ff', '#d4e2ec', '#d9dde0', '#eceeef'], k));
    c.fillStyle = sky; c.fillRect(0, 0, w, hz + 2);
    // 太陽
    const sx = w * .8, sy = h * .13, sr = Math.min(w, h) * .055, sa = 1 - fog * .82;
    const g = c.createRadialGradient(sx, sy, sr * .5, sx, sy, sr * (3.2 - fog * 1.5));
    g.addColorStop(0, `rgba(255,244,200,${.75 * sa})`); g.addColorStop(1, 'rgba(255,244,200,0)'); c.fillStyle = g; c.beginPath(); c.arc(sx, sy, sr * 3.4, 0, 6.3); c.fill();
    c.fillStyle = `rgba(${Math.round(lerp(255, 245, fog))},${Math.round(lerp(214, 245, fog))},${Math.round(lerp(90, 235, fog))},${lerp(1, .35, fog)})`; c.beginPath(); c.arc(sx, sy, sr, 0, 6.3); c.fill();
    // 雲
    const ccol = keys(['#ffffff', '#f1f5f9', '#cbd5e1', '#9aa3ab'], k);
    for (const cl of CLOUDS) {
      if (cl.a < .01) continue;
      const cx = cl.x * w * 1.2 - w * .1, cy = cl.y * hz * 1.3 + 10, s = cl.s * Math.min(w, 700) * .09 * (1 + k * .6);
      c.globalAlpha = cl.a * .95; c.fillStyle = ccol;
      for (const [ox, oy, rr] of cl.o) { c.beginPath(); c.ellipse(cx + ox * s * 2.2, cy + oy * s * .7, s * rr, s * rr * .7, 0, 0, 6.3); c.fill(); }
      c.fillStyle = 'rgba(100,116,139,.18)'; c.beginPath(); c.ellipse(cx, cy + s * .35, s * 1.3, s * .3, 0, 0, 6.3); c.fill();
    }
    c.globalAlpha = 1;
    // 海
    const amp = 2 + k * 7 + boil * 3, seaTop = keys(['#2b8fd3', '#4b8fb4', '#7ba0b0', '#9db3bb'], k), seaBot = keys(['#0b3f73', '#164a6e', '#2f5568', '#3d5d6b'], k);
    const wy = x => hz + Math.sin(x * .018 + TT * 1.6) * amp + Math.sin(x * .043 - TT * 2.3) * amp * .5 + (boil ? Math.sin(x * .2 + TT * 13) * boil * 1.5 : 0);
    const sg = c.createLinearGradient(0, hz, 0, h); sg.addColorStop(0, seaTop); sg.addColorStop(1, seaBot);
    c.fillStyle = sg; c.beginPath(); c.moveTo(0, h); for (let x = 0; x <= w; x += 6) c.lineTo(x, wy(x)); c.lineTo(w, h); c.closePath(); c.fill();
    // 光のゆらぎ（水中）
    c.save(); c.globalAlpha = .1 * (1 - fog); c.fillStyle = '#fff';
    for (let i = 0; i < 6; i++) { const x0 = ((i * .19 + TT * .02) % 1.2 - .1) * w; c.beginPath(); c.moveTo(x0, hz); c.lineTo(x0 + 30, hz); c.lineTo(x0 - 40 + 30, h); c.lineTo(x0 - 70, h); c.closePath(); c.fill(); }
    c.restore();
    // 水中の生きもの
    const uh = h - hz, U = Math.min(w, h);
    const cs = clamp(U * .1, 18, 46), bleach = clamp((t - 29) / 8, 0, 1);
    c.globalAlpha = vis.coral; [[.07, 1], [.17, 2], [.28, 3], [.4, 4]].forEach(([fx, sd]) => drawCoral(c, w * fx, h - 2, cs * (sd % 2 ? 1 : .8), bleach, sd)); c.globalAlpha = 1;
    noMark(c, w * .17, h - cs * .7, cs * .45, (1 - vis.coral) * .85);
    c.globalAlpha = vis.fish;
    for (const f of FISH) drawFish(c, f.x * w, hz + 18 + f.y * (uh - 50), clamp(U * .028, 7, 15) * f.s, f.v > 0 ? 1 : -1, f.col, f.ph);
    c.globalAlpha = vis.jelly;
    for (const j of JELLY) drawJelly(c, j.x * w, hz + 20 + j.y * (uh - 60), clamp(U * .03, 8, 16), j.ph);
    c.globalAlpha = 1;
    noMark(c, w * .36, hz + uh * .45, clamp(U * .045, 12, 22), (1 - vis.fish) * .85);
    for (const m of MICRO) drawMicrobe(c, m.x * w + Math.sin(TT + m.ph) * 3, h - 6 - m.y * 18, 4, ['euk', 'bact', 'arch'][Math.floor(m.ph) % 3], TT + m.ph);
    if (t > 60) { c.globalAlpha = .9; c.fillStyle = 'rgba(15,23,42,.5)'; } c.globalAlpha = 1;
    // あわ
    c.strokeStyle = 'rgba(255,255,255,.75)'; c.lineWidth = 1;
    for (const b of BUB) { c.beginPath(); c.arc(b.x, b.y, b.r, 0, 6.3); c.stroke(); }
    // 白い波頭
    c.strokeStyle = `rgba(255,255,255,${.35 + k * .4})`; c.lineWidth = 1.6;
    for (let L = 0; L < 3; L++) { c.beginPath(); for (let x = 0; x <= w; x += 6) { const y = wy(x) + L * (6 + amp) + 3; x ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); }
    // 砂浜
    const bx = w * .64, by = h, tx = w, ty = hz + h * .1;
    const sand = c.createLinearGradient(bx, h, w, ty); sand.addColorStop(0, keys(['#e9c98f', '#d9b98a', '#c9ab86'], k)); sand.addColorStop(1, keys(['#f6e2b3', '#ead4ac', '#dcc7a7'], k));
    c.fillStyle = sand; c.beginPath(); c.moveTo(bx, by); c.quadraticCurveTo(w * .8, hz + h * .2, tx, ty); c.lineTo(w, h); c.closePath(); c.fill();
    // 波打ちぎわ
    const sw = Math.sin(TT * 1.4) * 8;
    c.strokeStyle = 'rgba(255,255,255,.85)'; c.lineWidth = 3; c.beginPath(); c.moveTo(bx + sw * .3, by); c.quadraticCurveTo(w * .79 + sw, hz + h * .22, tx, ty + 6 + sw * .2); c.stroke();
    // 泳ぐ人
    if (vis.swim > .02) { c.globalAlpha = vis.swim; emoji(c, '🏊', w * .5 + Math.sin(TT * .5) * w * .04, wy(w * .5) + 2, clamp(U * .08, 20, 38), true); c.globalAlpha = 1; }
    // 砂浜の人と温度計
    const H0 = human(t), px = w * .87, py = ty + (h - ty) * .42, es = clamp(U * .085, 22, 40);
    emoji(c, H0.face, px, py - es * .1 + Math.sin(TT * 3) * (H0.lv >= 5 ? 2 : .8), es);
    const thx = w * .955, thy0 = ty - h * .02, thh = clamp(h * .3, 60, 130), thy1 = thy0 + thh;
    c.fillStyle = 'rgba(255,255,255,.92)'; c.beginPath(); c.roundRect ? c.roundRect(thx - 6, thy0 - 6, 12, thh + 10, 6) : c.rect(thx - 6, thy0 - 6, 12, thh + 10); c.fill();
    c.beginPath(); c.arc(thx, thy1 + 6, 10, 0, 6.3); c.fill();
    const fillH = thh * clamp(t / 100, 0, 1), tcol = keys(['#38bdf8', '#f59e0b', '#ef4444', '#b91c1c'], t / 100);
    c.fillStyle = tcol; c.fillRect(thx - 3, thy1 - fillH, 6, fillH + 4); c.beginPath(); c.arc(thx, thy1 + 6, 7, 0, 6.3); c.fill();
    // 霧・湯気
    for (const p of STEAM) { const a = Math.sin(Math.PI * p.life / p.max) * (.25 + .35 * k); c.globalAlpha = a; c.drawImage(PUFF, p.x - p.s, p.y - p.s, p.s * 2, p.s * 2); }
    c.globalAlpha = 1;
    if (fog > 0) { const fg = c.createLinearGradient(0, hz - h * .3, 0, h); fg.addColorStop(0, 'rgba(236,240,243,0)'); fg.addColorStop(.35, `rgba(236,240,243,${fog * .55})`); fg.addColorStop(1, `rgba(220,226,230,${fog * .4})`); c.fillStyle = fg; c.fillRect(0, 0, w, h); }
    // 雨
    if (rain > 0) {
      c.strokeStyle = `rgba(226,232,240,${.35 + rain * .35})`; c.lineWidth = 1.1; c.beginPath();
      const n = Math.round(DROPS.length * rain);
      for (let i = 0; i < n; i++) { const d = DROPS[i], x = d.x * w, y = d.y * (hz + 6) - 14, L = 8 + d.l * 10; c.moveTo(x, y); c.lineTo(x - L * .25, y + L); }
      for (let i = 0; i < n; i += 7) { const d = DROPS[i], x = d.x * w, ry = (d.y * 3 % 1); c.moveTo(x + 2 + ry * 6, hz + 2); c.arc(x, hz + 2, 2 + ry * 6, 0, 6.3); }
      c.stroke();
    }
    if (flash > 0) { c.fillStyle = `rgba(255,255,255,${flash * .35})`; c.fillRect(0, 0, w, h); }
    // 文字
    const nar = w < 520;
    pill(c, w, h, `🌊 海の水温 ${tTxt(t)}`, 8, 20, 'l', '#fff', nar ? 13 : 14.5, 'rgba(159,18,57,.85)');
    pill(c, w, h, `${H0.face} ${H0.n}`, 8, nar ? 46 : 50, 'l', '#fef3c7', 12);
    pill(c, w, h, `💨 水蒸気 今の${f1(vap(t))}倍`, 8, nar ? 70 : 78, 'l', '#e0f2fe', 12);
    if (t >= T_BOIL - .05) pill(c, w, h, '♨ 沸とう中！', w * .33, hz - 22, 'c', '#fff', 13, 'rgba(225,29,72,.88)');
    const L = calc(t).liveCount; pill(c, w, h, `生きもの ${L}／5 すめる`, 8, h - 16, 'l', L >= 4 ? '#bbf7d0' : L >= 3 ? '#fde68a' : '#fecaca', 11.5);
    const lab = pill(c, w, h, `${f1(t)}℃`, thx, thy0 - 18, 'r', '#fff', 11.5, 'rgba(15,23,42,.7)');
  }

  // ---------- ② 生きもの ----------
  const lc = $('unLife'), Lvis = LIFE.map(() => ({ a: 1, mk: 0 }));
  let lifeH = 0;
  function drawLife(dt) {
    const w0 = lc.clientWidth || 600, nar = w0 < 560, rowH = nar ? 70 : 54, top = 30, hh = top + rowH * LIFE.length + 8;
    if (Math.abs(lifeH - hh) > 1) { lc.style.height = hh + 'px'; lifeH = hh; }
    const [w, h, c] = fit(lc); const t = st.Td;
    c.clearRect(0, 0, w, h);
    const bx0 = nar ? 46 : 210, bx1 = w - (nar ? 12 : 104), TMAXB = 130, X = v => bx0 + (bx1 - bx0) * clamp(v, 0, TMAXB) / TMAXB;
    // めもり
    c.font = `700 11px ${FONT}`; c.fillStyle = '#64748b'; c.textAlign = 'center'; c.textBaseline = 'middle';
    for (let v = 0; v <= 120; v += nar ? 40 : 20) { c.fillText(v + '℃', X(v), 14); c.strokeStyle = 'rgba(148,163,184,.25)'; c.lineWidth = 1; c.beginPath(); c.moveTo(X(v), 22); c.lineTo(X(v), h - 6); c.stroke(); }
    LIFE.forEach((L, i) => {
      const y0 = top + i * rowH, st0 = lifeStat(L, t), V = Lvis[i];
      V.a += ((st0 === 'no' ? .25 : 1) - V.a) * (1 - Math.exp(-(dt || .016) * 4)); V.mk += ((st0 === 'no' ? 1 : 0) - V.mk) * (1 - Math.exp(-(dt || .016) * 4));
      const by = nar ? y0 + 42 : y0 + rowH / 2, bh = 12;
      // 絵
      const ix = nar ? 20 : 22, iy = nar ? y0 + 16 : by, ph = TT * 2 + i;
      c.save(); c.globalAlpha = V.a;
      if (L.k === 'coral') drawCoral(c, ix, iy + 11, 14, clamp((t - 29) / 8, 0, 1), 3);
      else if (L.k === 'fish') drawFish(c, ix + 2 + Math.sin(ph) * 2, iy, 9, 1, '#38bdf8', ph * 3);
      else drawMicrobe(c, ix, iy, 16, L.k, ph);
      c.restore(); noMark(c, ix, iy, 12, V.mk * .9);
      c.font = `800 ${nar ? 13 : 13.5}px ${FONT}`; c.textAlign = 'left'; c.fillStyle = '#0f172a';
      c.fillText(L.n, nar ? 40 : 44, nar ? y0 + 16 : by - 7);
      c.font = `600 11px ${FONT}`; c.fillStyle = '#64748b';
      const why = L.why[st0 === 'ok' ? 0 : st0 === 'warn' ? 1 : 2] || L.why[0];
      if (!nar) c.fillText(why, 44, by + 10);
      // 帯
      c.fillStyle = '#fecaca'; c.fillRect(bx0, by - bh / 2, bx1 - bx0, bh);
      c.fillStyle = '#86efac'; c.fillRect(X(0), by - bh / 2, X(L.ok) - X(0), bh);
      if (L.max > L.ok) { c.fillStyle = '#fde68a'; c.fillRect(X(L.ok), by - bh / 2, X(L.max) - X(L.ok), bh); }
      c.fillStyle = '#334155'; c.font = `700 10.5px ${FONT}`; c.textAlign = 'center';
      const okLab = (L.k === 'euk' ? '約' : '') + (L.ok === T_TROP && L.k === 'fish' ? '30' : L.ok) + '℃';
      c.fillText(okLab, clamp(X(L.ok), bx0 + 14, bx1 - 14), nar ? by + bh / 2 + 8 : by - bh / 2 - 7);
      // ステータス
      const bc = st0 === 'ok' ? '#16a34a' : st0 === 'warn' ? '#d97706' : '#e11d48';
      const tx = STAT_T[st0]; c.font = `800 12px ${FONT}`; const tw = c.measureText(tx).width + 16;
      const sx = nar ? w - tw - 8 : w - tw - 10, sy = nar ? y0 + 6 : by - 11;
      c.fillStyle = bc; c.beginPath(); c.roundRect ? c.roundRect(sx, sy, tw, 22, 11) : c.rect(sx, sy, tw, 22); c.fill();
      c.fillStyle = '#fff'; c.textAlign = 'center'; c.fillText(tx, sx + tw / 2, sy + 11.5);
    });
    // いまの水温の線
    const mx = X(t); c.strokeStyle = '#e11d48'; c.lineWidth = 2.5; c.setLineDash([5, 4]); c.lineDashOffset = -TT * 20;
    c.beginPath(); c.moveTo(mx, 24); c.lineTo(mx, h - 6); c.stroke(); c.setLineDash([]);
    c.fillStyle = '#e11d48'; c.beginPath(); c.moveTo(mx - 6, 22); c.lineTo(mx + 6, 22); c.lineTo(mx, 30); c.closePath(); c.fill();
  }

  // ---------- ③ 人のメーター ----------
  const hc = $('unHuman'), GA = [{ a: 0 }, { a: 0 }, { a: 0 }];
  function gauge(c, cx, cy, r, frac, zones, title, val, G, dt, shake) {
    const a0 = Math.PI * .85, a1 = Math.PI * 2.15, tgt = a0 + (a1 - a0) * clamp(frac, 0, 1);
    G.a = G.a ? G.a + (tgt - G.a) * (1 - Math.exp(-(dt || .016) * 5)) : tgt;
    zones.forEach(([f0, f1, col]) => { c.strokeStyle = col; c.lineWidth = r * .2; c.beginPath(); c.arc(cx, cy, r, a0 + (a1 - a0) * f0, a0 + (a1 - a0) * f1); c.stroke(); });
    c.strokeStyle = 'rgba(255,255,255,.5)'; c.lineWidth = 1;
    for (let i = 0; i <= 10; i++) { const a = a0 + (a1 - a0) * i / 10; c.beginPath(); c.moveTo(cx + Math.cos(a) * r * .72, cy + Math.sin(a) * r * .72); c.lineTo(cx + Math.cos(a) * r * .82, cy + Math.sin(a) * r * .82); c.stroke(); }
    const a = G.a + (shake ? Math.sin(TT * 40) * .03 : 0);
    c.strokeStyle = '#f8fafc'; c.lineWidth = 3; c.lineCap = 'round'; c.beginPath(); c.moveTo(cx - Math.cos(a) * r * .12, cy - Math.sin(a) * r * .12); c.lineTo(cx + Math.cos(a) * r * .86, cy + Math.sin(a) * r * .86); c.stroke();
    c.fillStyle = '#e11d48'; c.beginPath(); c.arc(cx, cy, r * .1, 0, 6.3); c.fill();
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillStyle = '#fff'; c.font = `800 ${clamp(r * .27, 12, 20)}px ${FONT}`; c.fillText(val, cx, cy + r * .48);
    c.fillStyle = '#cbd5e1'; c.font = `700 ${clamp(r * .22, 11, 14)}px ${FONT}`; c.fillText(title, cx, cy + r * .9);
  }
  function drawHuman(dt) {
    const [w, h, c] = fit(hc); const t = st.Td, H0 = human(t);
    c.fillStyle = '#0f172a'; c.fillRect(0, 0, w, h);
    const r = Math.min(w / 3 * .37, h * .38), cy = h * .46;
    gauge(c, w / 6, cy, r, (t - 20) / 40, [[0, 17 / 40, '#38bdf8'], [17 / 40, 21 / 40, '#22c55e'], [21 / 40, 24 / 40, '#f59e0b'], [24 / 40, 1, '#ef4444']], '🛁 お風呂', (t >= 99.95 ? '100' : t.toFixed(0)) + '℃', GA[0], dt, t > 60);
    gauge(c, w / 2, cy, r, H0.lv / 7, [[0, 2 / 7, '#22c55e'], [2 / 7, 3 / 7, '#f59e0b'], [3 / 7, 5 / 7, '#f97316'], [5 / 7, 1, '#ef4444']], '🔥 やけど危険', H0.n, GA[1], dt, H0.lv >= 6);
    const vf = Math.log(vap(t)) / Math.log(50);
    gauge(c, w * 5 / 6, cy, r, vf, [[0, .3, '#7dd3fc'], [.3, .65, '#a5b4fc'], [.65, 1, '#f0abfc']], '💨 水蒸気', '×' + f1(vap(t)), GA[2], dt, false);
    // 湯気（メーターの上）
    if (t > 40) { c.globalAlpha = .25; for (let i = 0; i < 5; i++) { const x = w / 6 + Math.sin(TT * 1.3 + i * 2) * r * .5, y = cy - r * .6 - ((TT * 18 + i * 13) % 40); c.drawImage(PUFF, x - 10, y - 10, 20, 20); } c.globalAlpha = 1; }
    $('cBath').textContent = t <= 41 ? (t < 37 ? '体温（約37℃）より低い水。お風呂としてはぬるめです。' : 'お風呂くらい。お風呂は「41℃以下・10分まで」がめやすです（政府広報）。') : t < 44 ? '熱いお風呂。42℃に10分つかると、体温が38℃近くまで上がるといわれます。' : 'お風呂にはとても入れない熱さです。';
    $('cBurn').textContent = H0.d;
    $('cVap').textContent = `空気がふくめる水蒸気は、今の海の約${f1(vap(t))}倍。波打ちぎわのぬれた砂も、海とほぼ同じ${f1(t)}℃（単純化）。`;
  }

  // ---------- ④ 地球全体 ----------
  const ec = $('unEarth');
  const IR = Array.from({ length: 46 }, () => ({ a: R() * 6.283, r: R(), out: 1, life: R() }));
  const CONT = [[0, .3, .5, .32], [1.6, -.2, .45, .4], [2.7, .5, .35, .22], [3.9, -.4, .5, .3], [5.0, .2, .4, .28], [4.4, .75, .3, .14]];
  let loopP = 0, thermD = T_NOW;
  function drawEarth(dt) {
    const [w, h, c] = fit(ec); const t = st.Td, k = wetK(t), nar = w < 560; dt = dt || .016;
    c.fillStyle = '#030712'; c.fillRect(0, 0, w, h);
    const S = rng(5); for (let i = 0; i < 90; i++) { c.globalAlpha = .25 + S() * .5; c.fillStyle = '#fff'; c.fillRect(S() * w, S() * h, 1.2, 1.2); } c.globalAlpha = 1;
    const ex = nar ? w * .5 : w * .3, ey = nar ? h * .25 : h * .5, er = nar ? Math.min(w * .21, h * .15) : Math.min(w * .17, h * .3);
    // 太陽の光（左から）
    c.strokeStyle = 'rgba(253,224,71,.75)'; c.lineWidth = 2; c.setLineDash([10, 8]); c.lineDashOffset = -TT * 40;
    for (let i = -2; i <= 2; i++) { const y = ey + i * er * .38; c.beginPath(); c.moveTo(4, y); c.lineTo(ex - er * 1.15, y); c.stroke(); }
    c.setLineDash([]);
    c.font = `700 11px ${FONT}`; c.fillStyle = '#fde68a'; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText('☀ 太陽の光', 6, ey - er * 1.0);
    // 大気のもや
    const ath = er * (1.08 + .32 * k), ag = c.createRadialGradient(ex, ey, er * .95, ex, ey, ath);
    ag.addColorStop(0, `rgba(${Math.round(lerp(147, 255, k))},${Math.round(lerp(197, 240, k))},${Math.round(lerp(253, 220, k))},${.5 + .4 * k})`); ag.addColorStop(1, 'rgba(147,197,253,0)');
    c.fillStyle = ag; c.beginPath(); c.arc(ex, ey, ath, 0, 6.3); c.fill();
    // 地球
    c.save(); c.beginPath(); c.arc(ex, ey, er, 0, 6.3); c.clip();
    const og = c.createRadialGradient(ex - er * .35, ey - er * .35, 0, ex, ey, er); og.addColorStop(0, keys(['#60a5fa', '#7fb3d6', '#a3bccb'], k)); og.addColorStop(1, keys(['#1e3a8a', '#28466e', '#3b4f5e'], k));
    c.fillStyle = og; c.fillRect(ex - er, ey - er, er * 2, er * 2);
    const rot = TT * .25;
    for (const [lon, lat, sw, sh] of CONT) { const l = lon - rot, cs = Math.cos(l); if (Math.sin(l) < -.2) continue; const x = ex + Math.cos(l) * er * Math.cos(lat) * -1, y = ey - Math.sin(lat) * er; c.fillStyle = keys(['#22c55e', '#84cc16', '#a8a29e'], k); c.beginPath(); c.ellipse(x, y, er * sw * Math.max(.15, Math.sin(l)), er * sh, 0, 0, 6.3); c.fill(); }
    // 雲の帯
    const nb = 2 + Math.round(k * 7);
    const CR = rng(11); c.fillStyle = '#fff';
    for (let i = 0; i < nb * 4; i++) { const lat = (CR() - .5) * 1.8, sp = .15 + CR() * .25, xx = ex + (((CR() + TT * sp * .1) % 1) * 2.4 - 1.2) * er, yy = ey + lat * er * .95; c.globalAlpha = (.25 + .5 * k) * (.6 + CR() * .4); c.beginPath(); c.ellipse(xx, yy, er * (.12 + .18 * k) * (.6 + CR()), er * (.035 + .035 * k), (CR() - .5) * .5, 0, 6.3); c.fill(); }
    c.globalAlpha = 1;
    const sh2 = c.createRadialGradient(ex + er * .5, ey + er * .4, er * .2, ex, ey, er * 1.1); sh2.addColorStop(0, 'rgba(0,0,0,0)'); sh2.addColorStop(1, 'rgba(0,0,0,.45)'); c.fillStyle = sh2; c.fillRect(ex - er, ey - er, er * 2, er * 2);
    c.restore();
    // 熱（赤外線）
    const esc = 1 - .85 * k;
    for (let i = 0; i < IR.length; i++) {
      const p = IR[i]; p.life += dt * .5;
      if (p.life > 1) { p.life = 0; p.a = (i / IR.length) * 6.283 + R() * .2; p.out = R() < esc ? 1 : 0; }
      let rr;
      if (p.out) rr = er + p.life * er * 1.4; else { const q = p.life < .5 ? p.life * 2 : 2 - p.life * 2; rr = er + q * (ath - er + 4); }
      const x = ex + Math.cos(p.a) * rr, y = ey + Math.sin(p.a) * rr;
      c.globalAlpha = p.out ? 1 - p.life : .9; c.fillStyle = p.out ? '#fb923c' : '#ef4444';
      c.beginPath(); c.arc(x, y, p.out ? 2.2 : 2.8, 0, 6.3); c.fill();
    }
    c.globalAlpha = 1;
    c.font = `700 11px ${FONT}`; c.textAlign = 'center';
    pill(c, w, h, `宇宙へにげる熱 ${esc > .9 ? 'たくさん' : esc > .5 ? 'へってきた' : 'わずか'}`, ex, ey + er * 1.35 + 10, 'c', '#fed7aa', 11.5);
    c.fillStyle = '#fb923c'; c.beginPath(); c.arc(12, h - 34, 4, 0, 6.3); c.fill(); c.fillStyle = '#ef4444'; c.beginPath(); c.arc(12, h - 15, 4, 0, 6.3); c.fill();
    c.font = `700 11px ${FONT}`; c.fillStyle = '#e2e8f0'; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText('宇宙へにげる熱', 21, h - 34); c.fillText('水蒸気にもどされる熱', 21, h - 15);
    // 温度計
    const tx = nar ? w * .1 : w * .58, ty0 = nar ? h * .52 : h * .14, th = nar ? h * .3 : h * .62;
    c.fillStyle = '#e2e8f0'; c.beginPath(); c.roundRect ? c.roundRect(tx - 7, ty0, 14, th, 7) : c.rect(tx - 7, ty0, 14, th); c.fill(); c.beginPath(); c.arc(tx, ty0 + th + 6, 12, 0, 6.3); c.fill();
    const fh = th * clamp(thermD / 100, 0, 1), tg = c.createLinearGradient(0, ty0 + th, 0, ty0); tg.addColorStop(0, '#38bdf8'); tg.addColorStop(.4, '#f59e0b'); tg.addColorStop(1, '#dc2626');
    c.fillStyle = tg; c.fillRect(tx - 4, ty0 + th - fh, 8, fh + 6); c.fillStyle = mix('#38bdf8', '#dc2626', thermD / 100); c.beginPath(); c.arc(tx, ty0 + th + 6, 9, 0, 6.3); c.fill();
    c.font = `800 12px ${FONT}`; c.fillStyle = '#fff'; c.textAlign = 'center'; c.fillText('海', tx, ty0 - 10);
    pill(c, w, h, `${f1(thermD)}℃`, tx + 12, ty0 + th - fh, 'l', '#fff', 11.5, 'rgba(225,29,72,.8)');
    // くり返しの輪
    const lx = nar ? w * .6 : w * .8, ly = nar ? h * .72 : h * .5, lr = nar ? Math.min(w * .25, h * .145) : Math.min(w * .13, h * .3);
    const nodes = ['海が あつい', '水蒸気が ふえる', '熱が にげにくい', 'もっと あつく'];
    c.strokeStyle = `rgba(248,113,113,${.35 + .5 * k})`; c.lineWidth = 2 + 3 * k; c.beginPath(); c.arc(lx, ly, lr, 0, 6.3); c.stroke();
    loopP += dt * (.08 + .5 * k);
    for (let j = 0; j < 3; j++) { const a = loopP * 6.283 - j * .18 - Math.PI / 2; c.globalAlpha = 1 - j * .3; c.fillStyle = '#fde047'; c.beginPath(); c.arc(lx + Math.cos(a) * lr, ly + Math.sin(a) * lr, 5 - j, 0, 6.3); c.fill(); }
    c.globalAlpha = 1;
    nodes.forEach((s, i) => {
      const a = i / 4 * 6.283 - Math.PI / 2, x = lx + Math.cos(a) * lr, y = ly + Math.sin(a) * lr;
      const glow = .5 + .5 * Math.max(0, Math.cos(loopP * 6.283 - Math.PI / 2 - a));
      const [l1, l2] = s.split(' '); c.font = `800 11.5px ${FONT}`;
      const bw = Math.max(c.measureText(l1).width, c.measureText(l2).width) + 14, bh = 34;
      c.fillStyle = `rgba(${Math.round(lerp(30, 190, glow * k))},${Math.round(lerp(41, 18, glow * k))},${Math.round(lerp(59, 60, glow * k))},.95)`;
      c.strokeStyle = 'rgba(248,113,113,.6)'; c.lineWidth = 1;
      const bx = clamp(x - bw / 2, 3, w - bw - 3), by = clamp(y - bh / 2, 3, h - bh - 3);
      c.beginPath(); c.roundRect ? c.roundRect(bx, by, bw, bh, 8) : c.rect(bx, by, bw, bh); c.fill(); c.stroke();
      c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(l1, bx + bw / 2, by + 10); c.fillText(l2, bx + bw / 2, by + 24);
    });
    // 金星
    const va = sm((k - .75) / .2);
    if (va > .01) {
      c.globalAlpha = va; const vx = nar ? w - 18 : w - 34, vy = nar ? 16 : 34, vr = nar ? 11 : 16;
      const vg = c.createRadialGradient(vx - 5, vy - 5, 2, vx, vy, vr); vg.addColorStop(0, '#fef3c7'); vg.addColorStop(1, '#d97706'); c.fillStyle = vg; c.beginPath(); c.arc(vx, vy, vr, 0, 6.3); c.fill();
      pill(c, w, h, `金星：地表 約${Math.round(VENUS_C)}℃`, vx - vr - 6, vy, 'r', '#fde68a', 11.5); c.globalAlpha = 1;
    }
  }

  // ---------- ⑤ 深さと沸点 ----------
  const dc = $('unDeep'); const PLUME = []; const DBUB = []; let plAcc = 0;
  const DMAX = 3000, TMAXD = 420;
  function deepGeom(w, h) { const nar = w < 520, L = nar ? 44 : 56, Rr = 12, T0 = 34, B = 12; return { L, Rr, T0, B, X: v => L + (w - L - Rr) * clamp(v, 0, TMAXD) / TMAXD, Y: d => T0 + (h - T0 - B) * clamp(d, 0, DMAX) / DMAX, nar }; }
  function drawDeep(dt) {
    const [w, h, c] = fit(dc); dt = dt || .016; const G = deepGeom(w, h), { X, Y } = G, t = st.Td;
    st.depthD += (st.depth - st.depthD) * (1 - Math.exp(-dt * 6));
    // 海の色
    const bg = c.createLinearGradient(0, Y(0), 0, Y(DMAX)); bg.addColorStop(0, '#1d6fb8'); bg.addColorStop(.25, '#0e3f73'); bg.addColorStop(1, '#03122b');
    c.fillStyle = '#bfe6ff'; c.fillRect(0, 0, w, Y(0)); c.fillStyle = bg; c.fillRect(0, Y(0), w, h - Y(0));
    // 沸とうする領域
    c.fillStyle = 'rgba(251,146,60,.16)'; c.beginPath(); c.moveTo(X(TMAXD), Y(0));
    for (let d = 0; d <= D_CRIT; d += 10) c.lineTo(X(boilAt(d)), Y(d));
    c.lineTo(X(TCRIT), Y(D_CRIT)); c.lineTo(X(TMAXD), Y(D_CRIT)); c.closePath(); c.fill();
    // 超臨界
    c.fillStyle = 'rgba(167,139,250,.12)'; c.fillRect(X(TCRIT), Y(D_CRIT), X(TMAXD) - X(TCRIT), Y(DMAX) - Y(D_CRIT));
    c.strokeStyle = 'rgba(196,181,253,.7)'; c.setLineDash([4, 4]); c.lineWidth = 1.2; c.beginPath(); c.moveTo(X(0), Y(D_CRIT)); c.lineTo(X(TMAXD), Y(D_CRIT)); c.stroke(); c.setLineDash([]);
    // めもり
    c.font = `700 11px ${FONT}`; c.textBaseline = 'middle'; c.fillStyle = '#334155'; c.textAlign = 'center';
    for (let v = 0; v <= 400; v += 100) { c.fillText(v + '℃', clamp(X(v), 16, w - 20), 12); }
    c.fillText('温度 →', X(TMAXD * .5) + (G.nar ? 0 : 0), 26 - 2 > 0 ? 25 : 25);
    c.textAlign = 'right'; c.fillStyle = '#e2e8f0';
    for (let d = 0; d <= DMAX; d += 500) { c.fillText(d === 0 ? '海面' : d + 'm', G.L - 5, clamp(Y(d), Y(0) + 7, h - 8)); c.strokeStyle = 'rgba(148,163,184,.18)'; c.lineWidth = 1; c.beginPath(); c.moveTo(G.L, Y(d)); c.lineTo(w - G.Rr, Y(d)); c.stroke(); }
    for (let v = 100; v <= 400; v += 100) { c.strokeStyle = 'rgba(148,163,184,.14)'; c.beginPath(); c.moveTo(X(v), Y(0)); c.lineTo(X(v), h - G.B); c.stroke(); }
    // ふつうの海の温度（めやす）
    c.strokeStyle = '#7dd3fc'; c.lineWidth = 2.5; c.beginPath();
    for (let d = 0; d <= DMAX; d += 20) { const v = d < 200 ? lerp(T_NOW, 12, d / 200) : d < 1000 ? lerp(12, T_DEEP, (d - 200) / 800) : T_DEEP - (d - 1000) / 2000 * 1.5; d ? c.lineTo(X(v), Y(d)) : c.moveTo(X(v), Y(d)); }
    c.stroke();
    // 沸点の線
    c.strokeStyle = '#fb923c'; c.lineWidth = 3; c.setLineDash([12, 6]); c.lineDashOffset = -TT * 30; c.beginPath();
    for (let d = 0; d <= D_CRIT; d += 10) { const v = boilAt(d); d ? c.lineTo(X(v), Y(d)) : c.moveTo(X(v), Y(d)); }
    c.lineTo(X(TCRIT), Y(D_CRIT)); c.stroke(); c.setLineDash([]);
    c.fillStyle = '#c4b5fd'; c.beginPath(); c.arc(X(TCRIT), Y(D_CRIT), 5 + Math.sin(TT * 3), 0, 6.3); c.fill();
    // ①の水温の線
    const xs = X(t); c.strokeStyle = '#f43f5e'; c.lineWidth = 2; c.setLineDash([3, 4]); c.beginPath(); c.moveTo(xs, Y(0)); c.lineTo(xs, h - G.B); c.stroke(); c.setLineDash([]);
    // 沸とうのあわ（①の水温が沸点をこえる深さまで）
    let dBoil = 0; if (t >= T_BOIL - .05) { for (let d = 0; d <= D_CRIT; d += 1) { if (boilAt(d) > t) { dBoil = d; break; } } }
    if (dBoil > 0) { plAcc += dt * 40; while (plAcc > 1) { plAcc -= 1; DBUB.push({ x: xs + (R() - .5) * 30, y: Y(dBoil * R()), r: 1 + R() * 2, v: 20 + R() * 30 }); } }
    for (let i = DBUB.length - 1; i >= 0; i--) { const b = DBUB[i]; b.y -= b.v * dt; b.r += dt; if (b.y < Y(0) || DBUB.length > 120) DBUB.splice(i, 1); }
    c.strokeStyle = 'rgba(255,255,255,.8)'; c.lineWidth = 1; for (const b of DBUB) { c.beginPath(); c.arc(b.x, b.y, b.r, 0, 6.3); c.stroke(); }
    // 海底と熱水噴出孔
    const fy = Y(VENT_D);
    c.fillStyle = '#292524'; c.beginPath(); c.moveTo(G.L, h); c.lineTo(G.L, fy + 18);
    for (let x = G.L; x <= w; x += 20) c.lineTo(x, fy + 14 + Math.sin(x * .07) * 5); c.lineTo(w, h); c.closePath(); c.fill();
    const vx = X(VENT_C), cw = 16;
    c.fillStyle = '#44403c'; c.beginPath(); c.moveTo(vx - cw, fy + 18); c.lineTo(vx - 5, fy - 14); c.lineTo(vx + 5, fy - 14); c.lineTo(vx + cw, fy + 18); c.closePath(); c.fill();
    c.fillStyle = 'rgba(251,146,60,.8)'; c.beginPath(); c.ellipse(vx, fy - 14, 5, 2.5, 0, 0, 6.3); c.fill();
    if (PLUME.length < 90 && R() < dt * 40) PLUME.push({ x: vx + (R() - .5) * 4, y: fy - 14, vx: (R() - .5) * 8, vy: -(40 + R() * 25), s: 5, life: 0, max: 3 + R() * 1.8 });
    for (let i = PLUME.length - 1; i >= 0; i--) { const p = PLUME[i]; p.life += dt; p.x += p.vx * dt + Math.sin(TT * 2 + i) * .2; p.y += p.vy * dt; p.vy *= (1 - dt * .3); p.s += dt * 15; if (p.life > p.max) PLUME.splice(i, 1); }
    for (const p of PLUME) { c.globalAlpha = Math.sin(Math.PI * p.life / p.max) * .75; c.drawImage(SMOKE, p.x - p.s, p.y - p.s, p.s * 2, p.s * 2); }
    c.globalAlpha = 1;
    // しらべる深さ
    const dd = st.depthD, yy = Y(dd), b = boilAt(dd);
    c.strokeStyle = 'rgba(253,224,71,.9)'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(G.L, yy); c.lineTo(w - G.Rr, yy); c.stroke();
    if (b != null) { c.fillStyle = '#fde047'; c.beginPath(); c.arc(X(b), yy, 6 + Math.sin(TT * 5) * 1.5, 0, 6.3); c.fill(); }
    emoji(c, '🤿', G.L + 16 + Math.sin(TT * 2) * 3, yy, 18, true);
    // ラベル
    const nar = G.nar;
    pill(c, w, h, nar ? 'これより右で沸とう' : '線より右の温度だと 沸とうする', X(boilAt(300)) + 8, Y(300), 'l', '#fed7aa', 11);
    pill(c, w, h, nar ? `約${Math.round(D_CRIT)}mより深い：超臨界` : `約${Math.round(D_CRIT)}mより深いと、沸とうという境目がない（超臨界）`, w - G.Rr - 2, Y(D_CRIT) - 14, 'r', '#ddd6fe', 11);
    pill(c, w, h, nar ? '熱水噴出孔 約371℃〜' : '熱水噴出孔：700°F（約371℃）をこえても沸とうしない', w - G.Rr - 2, fy + 40, 'r', '#fde68a', 11);
    pill(c, w, h, nar ? 'ふつうの海' : 'ふつうの海の水温（めやす）', X(T_DEEP) + 8, Y(DMAX * .62), 'l', '#bae6fd', 11);
    const lbl = b == null ? `深さ${Math.round(dd)}m：超臨界` : `深さ${Math.round(dd)}m：沸点 約${Math.round(b)}℃`;
    pill(c, w, h, lbl, b == null ? G.L + 34 : clamp(X(b) + 12, G.L + 34, w), yy - 16, 'l', '#fef08a', 11.5);
    if (dBoil > 0) pill(c, w, h, '海面だけ沸とう', xs + 6, Y(0) + 14, 'l', '#fecdd3', 11);
  }

  // ---------- 文字の表示 ----------
  let lastKey = '';
  function updateText() {
    const t = st.Td, C = calc(t), H0 = human(t), key = t.toFixed(1) + '|' + Math.round(st.depth) + '|' + st.play;
    if (key === lastKey) return; lastKey = key;
    $('unTV').textContent = tTxt(t); $('unTV2').textContent = tTxt(t);
    $('sT').textContent = tTxt(t); $('sTs').textContent = t >= T_BOIL - .05 ? '海面で沸とうする温度' : `沸とうまで あと${Math.max(0, T_BOIL - t).toFixed(0)}℃`;
    $('sV').textContent = `約${f1(C.vaporRatio)}倍`;
    $('sH').textContent = H0.face + ' ' + H0.n; $('sHs').textContent = H0.s;
    $('sL').textContent = `${C.liveCount}／5`;
    const dead = C.life.filter(x => x.status === 'no').map(x => x.name), warn = C.life.filter(x => x.status === 'warn').map(x => x.name);
    $('unNote').textContent = t < 25 ? '今の海に近い温度です。スライダーを右に動かすか「▶ 温度を上げていく」をおしてみましょう。'
      : (dead.length ? `${dead.join('・')}は、すめなくなりました。` : warn.length ? `${warn.join('・')}が、くるしくなってきました。` : '') + (C.scene.rain > .05 ? ' 湯気から雲ができ、雨がふりはじめています。' : C.scene.steam > .15 ? ' 海から湯気がふえてきました。' : '');
    $('unEarthNote').textContent = C.earth.text;
    const d = st.depth, p = depthP(d), b = boilAt(d);
    $('unDV').textContent = d === 0 ? '海面（0m）' : `${d.toLocaleString('ja-JP')}m`;
    $('dP').textContent = `約${f1(p / P0)}気圧`; $('dPs').textContent = `${p.toFixed(2)}MPa`;
    $('dB').textContent = b == null ? '境目なし' : `約${Math.round(b)}℃`; $('dBs').textContent = b == null ? `${PC}MPaより大きい＝超臨界` : (d < 1 ? '海面は約100℃' : `海面より${Math.round(b - T_BOIL)}℃高い`);
    $('dS').textContent = b == null ? '沸とうしない' : t >= b - .05 ? '沸とうする' : '沸とうしない';
    $('dSs').textContent = b == null ? '超臨界の深さ' : `${f1(t)}℃ ${t >= b - .05 ? '≧' : '＜'} 沸点 約${Math.round(b)}℃`;
    const pb = $('unPlay'); pb.textContent = st.play ? '⏸ 一時停止' : (t >= T_MAX - .01 ? '▶ もう一度 上げていく' : '▶ 温度を上げていく'); $('unPlay2').textContent = st.play ? '⏸' : '▶';
    document.querySelectorAll('#unPre button').forEach(bt => bt.classList.toggle('on', Math.abs(+bt.dataset.t - st.T) < .05));
    $('unEnd').innerHTML = `🌏 <b>本当の海は、海面の平均で約21℃</b>（2024年の平均 ${T_NOW}℃）、深い海は約4℃です。いちばん温かい熱帯の海でも約30℃。海が熱湯になることはありませんが、少し温度が上がるだけでもサンゴが白化したり、雨がふえたりします。<b>今の海の温度は、地球の天気と生きものを守る大事なカギ</b>です。`;
  }

  // ---------- 動き ----------
  function sim(dt) {
    TT += dt;
    if (st.play) { st.T = Math.min(T_MAX, st.T + dt * 4.2 * st.rate); if (st.T >= T_MAX) st.play = false; $('unT').value = sFromT(st.T); $('unT2').value = $('unT').value; }
    st.Td += (st.T - st.Td) * (1 - Math.exp(-dt * 3.5)); if (Math.abs(st.T - st.Td) < .005) st.Td = st.T;
    simScene(dt, W1, H1);
    thermD += (st.Td - thermD) * (1 - Math.exp(-dt * 2));
  }
  const VIS = { unMain: true, unLife: true, unHuman: true, unEarth: true, unDeep: true };
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => VIS[e.target.id] = e.isIntersecting), { rootMargin: '80px' }); Object.keys(VIS).forEach(id => io.observe($(id))); }
  function drawAll(dt, force) {
    if (force || VIS.unMain) drawScene();
    if (force || VIS.unLife) drawLife(dt);
    if (force || VIS.unHuman) drawHuman(dt);
    if (force || VIS.unEarth) drawEarth(dt);
    if (force || VIS.unDeep) drawDeep(dt);
    updateText();
  }
  let tPrev = performance.now();
  function loop(now) { const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now; sim(dt); drawAll(dt, false); requestAnimationFrame(loop); }

  // ---------- 操作 ----------
  function setT(t) { st.T = clamp(+t, T_NOW, T_MAX); $('unT').value = sFromT(st.T); $('unT2').value = $('unT').value; }
  function play() { if (st.play) { st.play = false; return; } if (st.T >= T_MAX - .01) { setT(T_NOW); st.Td = T_NOW; } st.play = true; }
  const PRE = [['今の海', T_NOW], ['30℃', 30], ['40℃', 40], ['60℃', 60], ['80℃', 80], ['100℃', 100]];
  $('unPre').innerHTML = '<span class="un-lab">水温</span>' + PRE.map(([n, t]) => `<button type="button" data-t="${t}">${n}</button>`).join('');
  $('unPre').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.play = false; setT(+b.dataset.t); } });
  $('unT').addEventListener('input', e => { st.play = false; setT(tFromS(+e.target.value)); });
  $('unT2').addEventListener('input', e => { st.play = false; setT(tFromS(+e.target.value)); });
  $('unPlay').addEventListener('click', play); $('unPlay2').addEventListener('click', play);
  $('unReset').addEventListener('click', () => { st.play = false; setT(T_NOW); });
  const DPRE = { crit: Math.round(D_CRIT), vent: VENT_D };
  function setDepth(d) { st.depth = clamp(Math.round(+d), 0, DMAX); $('unD').value = st.depth; }
  $('unD').addEventListener('input', e => setDepth(+e.target.value));
  $('unDP').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setDepth(DPRE[b.dataset.d] != null ? DPRE[b.dataset.d] : +b.dataset.d); });
  // 深さのグラフをなぞる
  dc.addEventListener('pointerdown', e => { const r = dc.getBoundingClientRect(), G = deepGeom(r.width, r.height), y = e.clientY - r.top; if (e.pointerType === 'mouse' || true) setDepth((y - G.T0) / (r.height - G.T0 - G.B) * DMAX); });
  $('unFs').addEventListener('click', () => {
    const el = $('unWrap');
    if (document.fullscreenElement) document.exitFullscreen && document.exitFullscreen();
    else if (el.requestFullscreen) el.requestFullscreen().catch(() => {});
    else if (el.webkitRequestFullscreen) el.webkitRequestFullscreen();
  });
  document.addEventListener('fullscreenchange', () => { $('unFs').textContent = document.fullscreenElement ? '✕ もどる' : '⛶ 全画面'; });

  // ---------- シェア ----------
  function shareText() {
    const t = st.Td, C = calc(t), H0 = human(t);
    if (t < 25) return '🌊 本当の海は平均約21℃。海が熱湯だったら、空・生きもの・人・地球はどうなる？ シミュレーターで100℃まで上げてみよう！';
    return `🌊 海が${tTxt(t)}だったら…水蒸気は今の約${f1(C.vaporRatio)}倍、人は「${H0.n}」、生きものは5種類中${C.liveCount}種類しかすめない！ 深い海では100℃でも沸とうしないって知ってた？`;
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  setT(T_NOW); setDepth(1000); st.depthD = 1000; drawAll(.016, true);
  requestAnimationFrame(loop);
  window.__t = {
    calc,
    step(sec) { const n = Math.max(1, Math.round(sec * 30)); for (let i = 0; i < n; i++) sim(sec / n); drawAll(sec / n, true); },
    set(o) {
      o = o || {};
      if (o.T != null) { st.play = false; setT(+o.T); if (o.instant !== false) st.Td = st.T; }
      if (o.preset != null) { const p = PRE.find(x => x[0] === o.preset || x[1] === +o.preset); if (p) { st.play = false; setT(p[1]); st.Td = st.T; } }
      if (o.play != null) { if (o.play && !st.play) play(); else if (!o.play) st.play = false; }
      if (o.rate != null) st.rate = clamp(+o.rate, .1, 20);
      if (o.depth != null) { setDepth(DPRE[o.depth] != null ? DPRE[o.depth] : +o.depth); st.depthD = st.depth; }
      lastKey = ''; drawAll(.016, true);
    },
    get s() { return { T: st.T, Td: st.Td, play: st.play, rate: st.rate, depth: st.depth, depthP_MPa: depthP(st.depth), boilAtDepth: boilAt(st.depth), critDepth: D_CRIT, time: TT, steamParticles: STEAM.length, bubbles: BUB.length, visible: { ...vis }, share: shareText(), calc: calc(st.Td) }; },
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
    <p class="un-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  沸点(1気圧) {T_BOIL:.2f}℃  超臨界の深さ {D_CRIT:,.0f}m  水蒸気 40℃×{vap(40):.2f} 60℃×{vap(60):.2f} 100℃×{vap(100):.2f}")
