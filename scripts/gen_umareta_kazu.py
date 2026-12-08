# -*- coding: utf-8 -*-
"""生まれた数シミュレーター（2026-12-09・リクエスト「生まれた数をしれる」）
   sims/umareta-kazu/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_umareta_kazu.py
   ① いま世界で生まれている赤ちゃん（回る地球に光の点） ② 生年月日 → 生まれてから今日までに世界・日本で生まれた人数、
   同じ年生まれ・同じ日生まれのめやす ③ 1950年〜の年べつ出生数（世界・日本）の棒グラフ ④ 今まで地球に生まれた人の推定。
   入力した生年月日はブラウザの中だけで使い、保存も送信もしない。"""
import datetime as dt, html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "umareta-kazu"
NAME = "生まれた数シミュレーター"
CAT = "ふしぎ・現象"
TITLE = "生まれた数シミュレーター｜自分が生まれてから世界・日本で何人生まれた？いま1秒に何人？｜シミュラボ"
DESC = ("生年月日（年だけでもOK）を入れると、その日から今日までに世界と日本で生まれた赤ちゃんの数、同じ年に生まれた人の数、同じ日に生まれた人のめやすがわかるシミュレーター。"
        "回る地球の上で、いま生まれている赤ちゃんが光の点になって灯ります。1950年からの年べつ出生数のグラフつき。国連と厚生労働省の統計を使っています。")
OG_T = "自分が生まれてから\n世界で何人生まれた？"
OG_D = "生年月日を入れると、今日までに世界・日本で生まれた人数がわかります。いま世界では1秒に約4人。回る地球に光の点が灯ります。"
H1 = "生まれた数シミュレーター"
LEAD = ("いま世界では、1秒に約4人の赤ちゃんが生まれています。回る地球の上に、生まれるたびに光の点が灯ります。"
        "生年月日を入れると、あなたが生まれてから今日までに、世界と日本で何人が生まれたかも数えられます。")
NOTE = ("💌 このシミュレーターは、リクエスト「生まれた数をしれる」から作りました。"
        "世界の数字は国連、日本の数字は厚生労働省の統計です。入れた生年月日は、このページ（ブラウザ）の中だけで使い、保存も送信もしません。")

# ---------- 年べつ出生数（JS と同じ表。出どころは「参考にした資料」） ----------
# 世界・地域：国連 World Population Prospects 2024（2024年7月公表）の推定値 1950〜2023年。単位は千人。
#   Our World in Data「Births and deaths per year」(UN WPP 2024 を加工) の CSV で 2026-12-09 に確認し、千人に丸めた。
#   2024年より後は将来推計しかないので、このページでは 2023年の値のまま止めている。
W_Y0, W_Y1 = 1950, 2023
W_K = [
    91824, 92507, 97371, 97291, 100188, 101748, 101759, 106018, 104644, 102000,
    102378, 100951, 112039, 119803, 117292, 117837, 117233, 116920, 121826, 122228,
    124136, 123740, 123554, 123564, 122709, 121030, 121322, 120787, 122141, 125000,
    127447, 129716, 133207, 131968, 134365, 136374, 139301, 141347, 140986, 142249,
    143461, 138307, 136591, 135632, 135143, 134850, 134321, 133986, 133858, 134059,
    135758, 135380, 135396, 135701, 136596, 137166, 138469, 139936, 141759, 142968,
    143354, 143879, 146055, 145015, 145268, 144334, 144854, 143602, 140333, 138597,
    134720, 133449, 132475, 132110,
]
R_AS = [
    57064, 57272, 61583, 61027, 63291, 64333, 63764, 67363, 65466, 62244,
    62138, 60313, 71287, 78727, 76052, 76795, 76055, 75395, 80033, 79891,
    81211, 80314, 80022, 79808, 78226, 76064, 75729, 74473, 75209, 77233,
    78909, 80628, 83313, 81378, 83361, 84852, 87192, 88785, 88023, 89065,
    90015, 84848, 83185, 82282, 81717, 81108, 80267, 79627, 79063, 78786,
    79827, 79004, 78453, 77962, 77984, 77711, 78033, 78519, 79234, 79820,
    79596, 79627, 81134, 79733, 79332, 78112, 78604, 77407, 74270, 72705,
    69048, 67364, 66248, 65645,
]
R_AF = [
    10879, 11139, 11399, 11669, 11924, 12186, 12453, 12725, 12998, 13271,
    13575, 13891, 14225, 14549, 14874, 15201, 15574, 15946, 16331, 16733,
    17150, 17600, 18030, 18463, 18960, 19476, 19987, 20494, 21017, 21601,
    22153, 22677, 23259, 23852, 24307, 24811, 25251, 25715, 26172, 26591,
    26988, 27452, 27889, 28347, 28708, 29327, 29830, 30300, 30826, 31511,
    32158, 32815, 33444, 34165, 34947, 35809, 36597, 37359, 38223, 38935,
    39685, 40356, 41002, 41586, 42196, 42661, 42959, 43403, 43626, 43966,
    44374, 44893, 45469, 46064,
]
R_LA = [
    7305, 7492, 7677, 7866, 8057, 8246, 8444, 8637, 8826, 9022,
    9214, 9397, 9593, 9771, 9905, 10003, 10080, 10154, 10236, 10347,
    10469, 10598, 10717, 10839, 10934, 11051, 11183, 11313, 11429, 11530,
    11616, 11721, 11830, 11904, 11944, 11983, 12028, 12006, 11995, 12003,
    11999, 11993, 11959, 11979, 11962, 11939, 11873, 11840, 11798, 11713,
    11604, 11472, 11343, 11203, 11132, 11070, 10968, 10895, 10868, 10844,
    10800, 10790, 10721, 10678, 10648, 10542, 10323, 10238, 10172, 9957,
    9661, 9542, 9438, 9355,
]
R_EU = [
    12168, 12066, 12050, 11994, 12044, 12070, 12060, 12143, 12134, 12222,
    12182, 12061, 11763, 11671, 11456, 11102, 10962, 10971, 10777, 10670,
    10565, 10642, 10518, 10327, 10444, 10307, 10273, 10198, 10155, 10160,
    10195, 10087, 10145, 10202, 10105, 10007, 10118, 10070, 9917, 9575,
    9339, 8950, 8553, 8106, 7905, 7695, 7601, 7499, 7414, 7267,
    7308, 7248, 7318, 7461, 7580, 7562, 7709, 7907, 8201, 8227,
    8236, 8102, 8181, 8013, 8037, 7957, 7933, 7605, 7371, 7127,
    6947, 6904, 6521, 6338,
]
R_NA = [
    4059, 4182, 4292, 4361, 4493, 4524, 4641, 4739, 4803, 4816,
    4836, 4841, 4724, 4636, 4564, 4299, 4121, 4004, 3983, 4107,
    4252, 4069, 3756, 3637, 3661, 3659, 3688, 3846, 3871, 4015,
    4110, 4126, 4176, 4141, 4157, 4218, 4207, 4259, 4360, 4489,
    4577, 4523, 4454, 4365, 4297, 4227, 4194, 4160, 4195, 4213,
    4288, 4266, 4256, 4320, 4354, 4400, 4536, 4602, 4563, 4471,
    4358, 4323, 4327, 4315, 4372, 4368, 4338, 4252, 4192, 4146,
    4006, 4052, 4106, 4016,
]
R_OC = [
    349, 357, 370, 375, 379, 389, 398, 410, 417, 425,
    433, 448, 447, 448, 442, 437, 441, 450, 466, 479,
    489, 516, 510, 490, 485, 473, 463, 463, 460, 461,
    464, 477, 484, 491, 491, 501, 505, 511, 519, 527,
    544, 541, 551, 552, 553, 553, 557, 560, 561, 569,
    574, 575, 582, 590, 600, 614, 627, 655, 670, 671,
    678, 680, 690, 689, 683, 693, 697, 696, 702, 695,
    684, 694, 694, 693,
]
# 日本：厚生労働省「人口動態統計」の出生数（人）。1947〜2025年、すべて確定数（日本における日本人）。
#   1947〜2024年＝「令和7年(2025) 人口動態統計月報年計（概数）の概況」統計表 第1表（年次推移。2024年までは確定数）、
#   2025年＝「令和7年(2025) 人口動態統計（確定数）の概況」（2026年11月27日公表）第1表 671,270人。2026-12-09 に確認。
#   1947〜1972年は沖縄県を含まない数値（同表の注）。2026年より後はまだ数字がないので、2025年の値のまま止めている。
J_Y0, J_Y1 = 1947, 2025
J_N = [
    2678792, 2681624, 2696638, 2337507, 2137689, 2005162, 1868040, 1769580,
    1730692, 1665278, 1566713, 1653469, 1626088, 1606041, 1589372, 1618616,
    1659521, 1716761, 1823697, 1360974, 1935647, 1871839, 1889815, 1934239,
    2000973, 2038682, 2091983, 2029989, 1901440, 1832617, 1755100, 1708643,
    1642580, 1576889, 1529455, 1515392, 1508687, 1489780, 1431577, 1382946,
    1346658, 1314006, 1246802, 1221585, 1223245, 1208989, 1188282, 1238328,
    1187064, 1206555, 1191665, 1203147, 1177669, 1190547, 1170662, 1153855,
    1123610, 1110721, 1062530, 1092674, 1089818, 1091156, 1070036, 1071305,
    1050807, 1037232, 1029817, 1003609, 1005721, 977242, 946146, 918400,
    865239, 840835, 811622, 770759, 727288, 686173, 671270,
]
REG = [  # key, 名前, 色, 年べつ（千人）
    ("AS", "アジア", "#fbbf24", R_AS), ("AF", "アフリカ", "#fb7185", R_AF), ("LA", "中南米", "#c084fc", R_LA),
    ("EU", "ヨーロッパ", "#60a5fa", R_EU), ("NA", "北アメリカ", "#34d399", R_NA), ("OC", "オセアニア", "#f472b6", R_OC),
]
# 今まで地球に生まれた人の推定：Population Reference Bureau (PRB) “How Many People Have Ever Lived on Earth?”（2022年11月15日）Table 1。
#   (区切りの年, その区切りまでに生まれた人数, 生まれた人の合計)。2026-12-09 にページを開いて確認。
PRB = [
    ("紀元前5万年まで", 7856100000, 7856100002), ("紀元前8000年まで", 1137789769, 8993889771), ("紀元1年まで", 46025332354, 55019222125),
    ("1200年まで", 26591343000, 81610565125), ("1650年まで", 12782002453, 94392567578), ("1750年まで", 3171931513, 97564499091),
    ("1850年まで", 4046240009, 101610739100), ("1900年まで", 2900237856, 104510976956), ("1950年まで", 3390198215, 107901175171),
    ("2000年まで", 6064994884, 113966170055), ("2010年まで", 1364003405, 115330173460), ("2022年まで", 1690275115, 117020448575),
]
for _i in range(1, len(PRB)):
    assert PRB[_i - 1][2] + PRB[_i][1] == PRB[_i][2], PRB[_i]
EVER = PRB[-1][2]          # 117,020,448,575 人（2022年まで）
POP2022 = 7963500000        # 2022年なかばの世界人口（PRB Table 1）
LIVE_PCT = 6.8              # いま生きている人の割合 %（PRB Table 1・2）
STADIUM = 67750             # 国立競技場の観客席 67,750席（日本スポーツ振興センター 国立競技場のページで確認）
assert len(W_K) == W_Y1 - W_Y0 + 1 and len(J_N) == J_Y1 - J_Y0 + 1 and all(len(r[3]) == len(W_K) for r in REG)


def Wy(y): return W_K[min(max(y, W_Y0), W_Y1) - W_Y0] * 1000
def Jy(y): return J_N[min(max(y, J_Y0), J_Y1) - J_Y0]
def diy(y): return 366 if (y % 4 == 0 and y % 100 != 0) or y % 400 == 0 else 365


def calc(birth, ref):
    """birth・ref は 'YYYY-MM-DD'。birth の日の0時から ref の日の0時までに生まれた人数（1年の中は毎日同じ数として日割り）。"""
    b, r = dt.date.fromisoformat(birth), dt.date.fromisoformat(ref)
    w = j = 0.0
    for y in range(b.year, r.year + 1):
        s, e = max(b, dt.date(y, 1, 1)), min(r, dt.date(y + 1, 1, 1))
        if e > s:
            f = (e - s).days / diy(y)
            w += Wy(y) * f; j += Jy(y) * f
    return dict(days=(r - b).days, world=round(w), japan=round(j))


def nf(v, dg=0):
    s = f"{v:,.{dg}f}"
    if dg and "." in s: s = s.rstrip("0").rstrip(".")
    return s


def jp(n):
    """1億3,211万 / 67万1,270 のような書き方（1億以上は万より下を切りすて）。"""
    n = int(round(n)); oku, rem = divmod(n, 10 ** 8); man, one = divmod(rem, 10 ** 4)
    if oku: return f"{oku:,}億{man:,}万" if man else f"{oku:,}億"
    if man: return f"{man:,}万{one:,}" if one else f"{man:,}万"
    return f"{n:,}"


W_NOW, J_NOW = Wy(W_Y1), Jy(J_Y1)
W_DAY, W_MIN, W_SEC = W_NOW / 365, W_NOW / 365 / 1440, W_NOW / 365 / 86400
J_DAY, J_GAP = J_NOW / 365, 365 * 86400 / J_NOW
W_PEAK_Y = W_Y0 + W_K.index(max(W_K))
J_UNDER_M = next(y for y in range(J_Y0, J_Y1 + 1) if Jy(y) < 1000000)
SH = {k: (r[-1] / W_K[-1] * 100, r[0] / W_K[0] * 100) for k, _, _, r in REG}
EX1, EX2 = calc("2015-01-01", "2026-01-01"), calc("2000-01-01", "2026-01-01")


def year_table():
    rows = ""
    for y in range(J_Y1, J_Y0 - 1, -1):
        w = f"{jp(Wy(y))}人" + ("（2023年の値のまま）" if y > W_Y1 else "") if y >= W_Y0 else "—"
        sec = f"{Wy(y) / diy(y) / 86400:.2f}人" if y >= W_Y0 else "—"
        pct = f"{Jy(y) / Wy(y) * 100:.2f}%" if y >= W_Y0 else "—"
        rows += f"<tr><td><b>{y}年</b></td><td>{w}</td><td>{sec}</td><td>{nf(Jy(y))}人</td><td>{pct}</td></tr>"
    return ('<details class="uk-det"><summary>年べつの出生数の表を開く（1947年〜2025年）</summary><div class="tbl-scroll uk-tbl"><table><thead><tr><th>年</th><th>世界</th><th>世界で1秒に</th><th>日本</th><th>日本÷世界</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div></details>')


def reg_table():
    rows = "".join(f"<tr><td><b>{n}</b></td><td>{jp(r[0] * 1000)}人（{SH[k][1]:.1f}%）</td><td>{jp(r[-1] * 1000)}人（{SH[k][0]:.1f}%）</td></tr>" for k, n, _, r in REG)
    return ('<div class="tbl-scroll"><table><thead><tr><th>地域</th><th>1950年</th><th>2023年</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def prb_table():
    rows = "".join(f"<tr><td><b>{n}</b></td><td>{jp(b)}人</td><td>{jp(c)}人</td></tr>" for n, b, c in PRB)
    return ('<div class="tbl-scroll"><table><thead><tr><th>区切り</th><th>前の区切りからの間に生まれた人</th><th>生まれた人の合計</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


FAQ = [
    ("いま世界では、1秒に何人の赤ちゃんが生まれていますか？",
     f"国連の推定では、{W_Y1}年に世界で生まれた人は約{jp(W_NOW)}人です。365日でわると1日に約{jp(W_DAY)}人、1分に約{nf(W_MIN)}人、1秒に約{W_SEC:.1f}人になります。"
     "2024年より後は将来の見こみ（推計）しかないので、このページでは2023年の値のままにしています。"),
    ("日本では、1年に何人の赤ちゃんが生まれていますか？",
     f"厚生労働省の人口動態統計（確定数）では、{J_Y1}年の出生数は{nf(J_NOW)}人です。1日に約{nf(J_DAY)}人、約{J_GAP:.0f}秒に1人の計算です。日本に住む日本人の数で、外国人は入っていません。"),
    ("自分が生まれてから、世界で何人生まれましたか？",
     f"生年月日によります。たとえば2015年1月1日に生まれた人なら、2026年1月1日までに世界で約{jp(EX1['world'])}人、日本で約{jp(EX1['japan'])}人が生まれています。"
     f"2000年1月1日生まれなら、世界で約{jp(EX2['world'])}人、日本で約{jp(EX2['japan'])}人です。上のシミュレーターで、自分の生年月日で数えられます。"),
    ("第1次ベビーブーム・第2次ベビーブームとは何ですか？",
     f"日本で生まれる赤ちゃんがとくに多かった時期です。厚生労働省の資料では、第1次は1947〜1949年（いちばん多い1949年は{nf(Jy(1949))}人）、第2次は1971〜1974年（いちばん多い1973年は{nf(Jy(1973))}人）です。"),
    ("ひのえうま（丙午）の年は、なぜ出生数が少ないのですか？",
     f"1966年は「ひのえうま」という、60年に1回めぐってくる年でした。この年に生まれた子についての古い言い伝えを気にして、子どもを産むのをひかえた人が多かったといわれています。"
     f"出生数は{nf(Jy(1966))}人で、前の年（{nf(Jy(1965))}人）より約{jp(round((Jy(1965) - Jy(1966)) / 10000) * 10000)}人少なく、次の年（{nf(Jy(1967))}人）にはもどりました。言い伝えに科学的な理由はありません。"),
    ("今までに地球に生まれた人は、ぜんぶで何人ですか？",
     f"アメリカの研究団体 Population Reference Bureau（PRB）の推定では、2022年までに約{jp(EVER)}人（約1170億人）です。大むかしの人口の記録はないので、人口と生まれる割合を仮定して計算した「めやす」です。"
     f"2022年に生きていた約{jp(POP2022)}人は、そのうちの約{LIVE_PCT}%にあたります。"),
    ("入れた生年月日は、どこかに送られますか？",
     "送られません。生年月日は、このページを開いているブラウザの中だけで計算に使います。保存もしないので、ページを閉じると消えます。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "年ごとの出生数は、国連と厚生労働省の統計の値です。ただし、1年の中では毎日同じ数だけ生まれるとして日割りで計算しています。"
     "地球に灯る光の点は、地域ごとの割合に合わせてランダムに出していて、本当に生まれた時間や場所ではありません。"),
]
REL = [("jinsei-calendar", "🗓️", "人生カレンダーシミュレーター"), ("umareta-hi-tenki", "👶", "生まれた日の天気"),
       ("nenrei-keisan", "🎂", "年齢計算機"), ("hito-tanjou", "🤰", "人のたんじょうシミュレーター")]

QUIZ = [
    (f"問1　世界で1年に約{jp(W_NOW)}人生まれます。1日では、およそ何人？",
     f"<b>約{jp(W_DAY)}人</b>。{jp(W_NOW)} ÷ 365 で計算します。国立競技場（{nf(STADIUM)}席）の約{W_DAY / STADIUM:.1f}個分です。"),
    ("問2　日本で、1947年から2025年のあいだに、出生数がいちばん多かった年は？",
     f"<b>1949年</b>（{nf(Jy(1949))}人）。第1次ベビーブームの最後の年です。"),
    ("問3　1966年（ひのえうま）の次の年、日本の出生数はふえた？へった？",
     f"<b>ふえた</b>。1966年の{nf(Jy(1966))}人から、1967年は{nf(Jy(1967))}人にもどりました。"),
    (f"問4　2023年に世界で生まれた赤ちゃんのうち、アジアとアフリカを合わせると何%くらい？",
     f"<b>約{SH['AS'][0] + SH['AF'][0]:.0f}%</b>。アジアが約{SH['AS'][0]:.1f}%、アフリカが約{SH['AF'][0]:.1f}%です。"),
]

ARTICLE = f"""
<h2>このシミュレーターでわかること</h2>
<ul>
<li><b>いま</b>：世界で1秒・1分・1日に生まれている赤ちゃんの数。回る地球の上に、生まれるたびに光の点が灯ります。光の色は地域（アジア・アフリカなど）を表しています。</li>
<li><b>あなたが生まれてから</b>：生年月日（年だけでもOK）を入れると、その日から今日までに世界と日本で生まれた人数、同じ年に生まれた人の数、同じ日に生まれた人のめやすが出ます。</li>
<li><b>移り変わり</b>：1950年から今までの、世界と日本の1年ごとの出生数（生まれた赤ちゃんの数）を棒グラフで見られます。</li>
<li><b>今まで</b>：人類が生まれてから今までに、地球に生まれた人の合計の推定。</li>
</ul>
<p>入れた生年月日は、このページ（ブラウザ）の中だけで計算に使います。保存も送信もしません。</p>

<h2>いま世界で生まれている数</h2>
<p>国連の「世界人口推計 2024年版」によると、{W_Y1}年に世界で生まれた人は約<b>{jp(W_NOW)}人</b>です。これを時間でわると、次のようになります。</p>
<ul>
<li>1日に 約{jp(W_DAY)}人（{jp(W_NOW)} ÷ 365日）</li>
<li>1分に 約{nf(W_MIN)}人</li>
<li>1秒に 約{W_SEC:.1f}人</li>
</ul>
<p>日本は、厚生労働省の人口動態統計（確定数）で{J_Y1}年に<b>{nf(J_NOW)}人</b>。1日に約{nf(J_DAY)}人、約{J_GAP:.0f}秒に1人の計算です。</p>
<p>国連の統計で数字がたしかめられているのは2023年までです。2024年より後は将来の見こみ（推計）なので、このページでは2023年の値のまま止めています。日本も、まだ発表されていない2026年より後は、2025年の値のままです。</p>

<h2>計算のしかた</h2>
<ul>
<li><b>生まれてから今日までの人数</b>：年ごとの出生数を、日数で日割りして足します。たとえば2015年4月1日生まれなら、2015年は「4月1日〜12月31日の日数 ÷ 365日」の分だけ、2016年からは1年分ずつ、今年は「1月1日〜今日の日数」の分だけ足します。</li>
<li><b>年だけ入れたとき</b>：その年の7月1日（年のまん中）に生まれたとして計算します。</li>
<li><b>同じ年に生まれた人</b>：その年の出生数そのままです。</li>
<li><b>同じ日に生まれた人のめやす</b>：その年の出生数 ÷ その年の日数。本当は日によって多い少ないがあるので、めやすです。</li>
<li><b>同じ学年のめやす（日本）</b>：日本の学年は4月2日〜よく年4月1日生まれなので、2つの年の出生数を日割りして足しています。</li>
<li><b>例</b>：2015年1月1日生まれの人が2026年1月1日をむかえるまでに、世界で約{jp(EX1['world'])}人、日本で約{jp(EX1['japan'])}人が生まれました。</li>
</ul>

<h2>世界の出生数の移り変わり</h2>
<p>世界で1年に生まれる人は、1950年の約{jp(Wy(1950))}人から増えていき、国連の推定では{W_PEAK_Y}年の約{jp(Wy(W_PEAK_Y))}人がいちばん多い年でした。2023年は約{jp(W_NOW)}人です。</p>
<p>生まれる場所も変わりました。1950年はアジアが約{SH['AS'][1]:.0f}%、ヨーロッパが約{SH['EU'][1]:.0f}%、アフリカが約{SH['AF'][1]:.0f}%でした。2023年はアジアが約{SH['AS'][0]:.0f}%、アフリカが約{SH['AF'][0]:.0f}%、ヨーロッパが約{SH['EU'][0]:.0f}%です。</p>
{reg_table()}

<h2>日本の出生数の移り変わり</h2>
<ul>
<li><b>第1次ベビーブーム（1947〜1949年）</b>：毎年260万人以上が生まれました。1949年の{nf(Jy(1949))}人は、今の統計でいちばん多い数です。</li>
<li><b>ひのえうま（1966年）</b>：{nf(Jy(1966))}人。前の年より約{jp(round((Jy(1965) - Jy(1966)) / 10000) * 10000)}人少なく、次の年にはもどりました。</li>
<li><b>第2次ベビーブーム（1971〜1974年）</b>：第1次ベビーブームで生まれた人たちが親になった時期です。1973年は{nf(Jy(1973))}人。</li>
<li><b>そのあと</b>：出生数は少しずつへっていき、{J_UNDER_M}年に{nf(Jy(J_UNDER_M))}人と、はじめて100万人を下回りました。{J_Y1}年は{nf(J_NOW)}人です。</li>
</ul>
<p>生まれる赤ちゃんの数は、親になる年ごろの人の数や、結婚・子育てについての考え方、くらしのようすなど、いろいろなことで変わります。数字は「その年に何人生まれたか」という事実で、多い年・少ない年のどちらに生まれた人も、同じように大切なひとりです。</p>
{year_table()}

<h2>今まで地球に生まれた人は、ぜんぶで何人？</h2>
<p>アメリカの研究団体 Population Reference Bureau（PRB）は、人類（ホモ・サピエンス）が現れたとされる紀元前19万年から2022年までに生まれた人を、合計で約<b>{jp(EVER)}人（約1170億人）</b>と推定しています。</p>
<p>大むかしの人口の記録はありません。そこで「この時代の人口はこのくらい」「1000人あたり1年にこのくらい生まれた」と仮定して計算しています。PRB自身も「科学が半分、アートが半分」と書いている、大まかなめやすです。</p>
{prb_table()}
<p>2022年なかばに生きていた人は約{jp(POP2022)}人で、今までに生まれた人の約{LIVE_PCT}%にあたります。</p>

<h2>たしかめクイズ</h2>
<div class="uk-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>1年の中では、毎日・毎秒、同じ数だけ生まれるとして計算しています。本当は季節や曜日で少しちがいます。</li>
<li>世界の数字は国連の<b>推定値</b>です。出生届の記録がそろっていない国もあるので、国連が調査などから見つもった数です。2024年より後は2023年の値のままにしています。</li>
<li>日本の数字は、日本に住む日本人の出生数です（厚生労働省の人口動態統計の決まり）。1947〜1972年は沖縄県をふくみません。国連の日本の数字（外国人もふくむ）とは少しちがいます。</li>
<li>地球に灯る光は、地域ごとの割合（国連の2023年の値）に合わせて、ランダムなタイミングで出しています。地域の中のどのあたりに灯るかは、人口の多い場所をもとにしたイメージで、本当に生まれた場所ではありません。地球の陸の形も、かんたんにした絵です。</li>
<li>「ページを開いてから生まれた人数」は、再生している時間 × 1秒あたりの平均で進みます。早送り（10倍・60倍）にすると、その分だけ時間が早く進みます。</li>
<li>人のアイコンは、世界は1つで100万人、日本は1つで1万人です。はんぱな数は切りすてて、数字のほうに正しい値を出しています。</li>
<li>今まで生まれた人の推定は2022年までの値で、そのあとの分は足していません。</li>
</ul>
"""

REFS = [
    "United Nations, Department of Economic and Social Affairs, Population Division “World Population Prospects 2024” https://population.un.org/wpp/ （世界と地域の年べつ出生数。1950〜2023年の推定値）",
    "Our World in Data “Births and deaths per year”（UN, World Population Prospects 2024 を加工したデータ） https://ourworldindata.org/grapher/births-and-deaths-projected-to-2100 （上の国連の値は、このページのCSVで2026年12月9日に確かめ、千人の位に丸めました。"
    f"世界 1950年 {nf(W_K[0])}千人、{W_PEAK_Y}年 {nf(max(W_K))}千人、2023年 {nf(W_K[-1])}千人）",
    "厚生労働省「令和7年(2025) 人口動態統計（確定数）の概況」 https://www.mhlw.go.jp/toukei/saikin/hw/jinkou/kakutei25/index.html （2025年の出生数 671,270人・確定数。2026年11月27日公表）",
    "厚生労働省「令和7年(2025) 人口動態統計月報年計（概数）の概況」 https://www.mhlw.go.jp/toukei/saikin/hw/jinkou/geppo/nengai25/index.html （統計表 第1表「人口動態総覧の年次推移」：1947〜2024年の出生数（確定数）。"
    "結果の概要：第1次ベビーブーム 1947〜1949年、第2次ベビーブーム 1971〜1974年、1966年 ひのえうま。1947〜1972年は沖縄県を含まない）",
    "Toshiko Kaneda and Carl Haub, Population Reference Bureau “How Many People Have Ever Lived on Earth?”（2022年11月15日） https://www.prb.org/articles/how-many-people-have-ever-lived-on-earth/ "
    "（今までに生まれた人の推定 117,020,448,575人、2022年なかばの世界人口 7,963,500,000人、生きている人の割合 6.8%、時代ごとの内わけ Table 1）",
    "独立行政法人日本スポーツ振興センター「国立競技場」 https://www.jpnsport.go.jp/kokuritu/ （観客席 67,750席。「国立競技場 ○個分」のたとえに使いました）",
    "ひのえうまの年に出生数がへった理由（言い伝えを気にして出産をひかえた人が多かった）は、広く知られている説明で、このページでは資料を開いて確かめていません。出生数そのものは厚生労働省の統計の値です。",
]

STAGE = r"""
<style>
.panel h2.uk-h{margin:28px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.uk-h:first-of-type{margin-top:4px}
#ukStage{position:relative;border-radius:14px;overflow:hidden;background:#030712;border:1px solid #1e293b}
#ukGlobe{display:block;width:100%;aspect-ratio:16/10;touch-action:pan-y;cursor:grab}
#ukStage:fullscreen{display:flex;flex-direction:column;border-radius:0;border:0}
#ukStage:fullscreen #ukGlobe{flex:1;aspect-ratio:auto;min-height:0}
.uk-ov{position:absolute;right:8px;top:8px;display:flex;gap:6px;z-index:2}
.uk-ov button{border:0;border-radius:999px;background:rgba(30,41,59,.88);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;cursor:pointer;min-height:36px}
.uk-toast{position:absolute;left:50%;bottom:22%;transform:translate(-50%,12px) scale(.94);opacity:0;transition:opacity .35s,transform .45s cubic-bezier(.2,1.4,.4,1);background:rgba(255,251,235,.97);color:#78350f;font-weight:800;padding:8px 16px;border-radius:999px;pointer-events:none;font-size:14px;max-width:92%;text-align:center;box-shadow:0 8px 24px rgba(0,0,0,.35);white-space:nowrap}
.uk-toast.show{opacity:1;transform:translate(-50%,0) scale(1)}
.uk-chips{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 0;align-items:center}
.uk-chips .lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px}
.uk-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:7px 12px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:36px}
.uk-chips button.on{background:#eff6ff;border-color:#2563eb;color:#1d4ed8}
.uk-cards{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.uk-cards.uk-big{grid-template-columns:repeat(2,minmax(0,1fr))}
.uk-cards.uk-c3{grid-template-columns:repeat(3,minmax(0,1fr))}
.uk-cards div{background:#eff6ff;border-radius:12px;padding:9px 8px;text-align:center;min-width:0}
.uk-cards span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700;line-height:1.4}
.uk-cards b{display:block;font-size:16px;color:#1e3a8a;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.uk-cards small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.uk-cards.uk-big div{background:#fff7ed;padding:12px 8px}
.uk-cards.uk-big div.jp{background:#fdf2f8}
.uk-cards.uk-big b{font-size:24px;color:#9a3412}
.uk-cards.uk-big div.jp b{color:#9d174d}
.uk-note{font-size:13.5px;color:var(--ink);background:#eff6ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7}
.uk-priv{font-size:12.5px;color:#166534;background:#f0fdf4;border-radius:10px;padding:8px 12px;margin:8px 0 0;line-height:1.6;font-weight:700}
.uk-err{font-size:13.5px;color:#b91c1c;font-weight:800;margin:8px 0 0;min-height:0}
.uk-err:empty{display:none}
.uk-cv{display:block;width:100%;border-radius:14px;touch-action:pan-y}
#ukCrowd{aspect-ratio:16/10;background:#fff7ed;margin-top:12px}
#ukChart{aspect-ratio:16/11;background:#f8fafc;border:1px solid var(--line);cursor:pointer}
#ukEver{aspect-ratio:2/1;background:#0b1024}
.uk-in{display:grid;grid-template-columns:1.25fr 1fr 1fr auto;gap:8px;align-items:end}
.uk-in .field{margin:0}
.uk-in .field label{margin-bottom:4px}
.uk-in .field select{padding:10px 8px}
.uk-in .btn{width:auto;padding:10px 18px;min-height:48px;white-space:nowrap}
.uk-bar{display:flex;align-items:center;gap:10px;background:#fff;border:1px solid var(--line);border-radius:14px;padding:8px 12px;margin:0 0 10px}
.uk-yv{font-weight:900;font-size:22px;color:#1d4ed8;white-space:nowrap;font-variant-numeric:tabular-nums;min-width:84px}
.uk-bar input[type=range]{flex:1;min-width:0;accent-color:#2563eb;height:36px;margin:0}
.uk-ctrl{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 4px}
.uk-ctrl .btn{width:auto;padding:10px 18px;min-height:44px}
.uk-legend{display:flex;flex-wrap:wrap;gap:4px 12px;margin:8px 0 0;font-size:12.5px;font-weight:700;color:var(--ink-2)}
.uk-legend i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:4px;vertical-align:-1px}
.uk-formula{font-size:12.5px;color:var(--ink-2);margin:10px 0 0;line-height:1.7}
.article .seo-refs li{overflow-wrap:anywhere}
.uk-tbl{max-height:420px;overflow:auto}
.uk-tbl td,.uk-tbl th{white-space:nowrap}
.uk-det{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:12px 0;background:#fff}
.uk-det summary{cursor:pointer;font-weight:700;min-height:34px;display:flex;align-items:center}
.uk-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.uk-quiz summary{cursor:pointer;font-weight:700;min-height:34px;display:flex;align-items:center}
.uk-quiz p{margin:8px 0 2px}
@media (max-width:760px){.uk-cards{grid-template-columns:repeat(2,minmax(0,1fr))}.uk-cards.uk-c3{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:640px){#ukGlobe{aspect-ratio:1/1.24}#ukCrowd{aspect-ratio:1/1.5}#ukChart{aspect-ratio:1/1.3}#ukEver{aspect-ratio:1/1.02}
 .uk-in{grid-template-columns:1.3fr 1fr 1fr}.uk-in .btn{grid-column:1/-1;width:100%}
 .uk-cards.uk-big b{font-size:16px}.uk-cards.uk-c3{grid-template-columns:1fr}.uk-toast{font-size:13px}.uk-yv{font-size:19px;min-width:72px}.uk-ctrl .btn{padding:10px 14px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="uk-h">① いま、世界で生まれている赤ちゃん</h2>
    <div id="ukStage">
      <canvas id="ukGlobe" aria-label="回る地球の上に、赤ちゃんが生まれるたびに光の点が灯るアニメーション"></canvas>
      <div class="uk-ov"><button type="button" id="ukPlay">⏸ 一時停止</button><button type="button" id="ukFs">⛶ 全画面</button></div>
      <div class="uk-toast" id="ukToast"></div>
    </div>
    <div class="uk-chips" id="ukSpeed">
      <span class="lab">時間の速さ</span>
      <button type="button" data-s="1">1倍（本当の速さ）</button><button type="button" data-s="10">10倍</button><button type="button" data-s="60">60倍（1秒で1分）</button>
      <button type="button" id="ukReset">↺ 0から数えなおす</button>
    </div>
    <div class="uk-cards">
      <div><span>世界で 1秒に</span><b id="ukSec"></b><small>赤ちゃんが生まれる</small></div>
      <div><span>世界で 1分に</span><b id="ukMin"></b><small id="ukMinS"></small></div>
      <div><span>世界で 1日に</span><b id="ukDay"></b><small id="ukDayS"></small></div>
      <div><span>日本では</span><b id="ukJp"></b><small id="ukJpS"></small></div>
    </div>
    <p class="uk-note" id="ukLiveNote"></p>

    <h2 class="uk-h">② あなたが生まれてから、何人生まれた？</h2>
    <div class="uk-in">
      <div class="field"><label for="ukY">生まれた年</label><select id="ukY" aria-label="生まれた年"></select></div>
      <div class="field"><label for="ukM">月 <span class="hint">なくてもOK</span></label><select id="ukM" aria-label="生まれた月"></select></div>
      <div class="field"><label for="ukD">日 <span class="hint">なくてもOK</span></label><select id="ukD" aria-label="生まれた日"></select></div>
      <button class="btn btn-primary" id="ukGo" type="button">🎂 数える</button>
    </div>
    <p class="uk-priv">🔒 入れた生年月日は、このページ（ブラウザ）の中だけで使います。保存も送信もしません。</p>
    <p class="uk-err" id="ukErr" role="alert"></p>
    <div class="uk-cards uk-big">
      <div><span id="ukWl">生まれてから今日までに 世界で生まれた人</span><b id="ukW"></b><small id="ukWs"></small></div>
      <div class="jp"><span id="ukJl">生まれてから今日までに 日本で生まれた人</span><b id="ukJ"></b><small id="ukJs"></small></div>
    </div>
    <canvas class="uk-cv" id="ukCrowd" aria-label="誕生日ケーキと、同じ年に生まれた人を小さな人のアイコンで表した絵"></canvas>
    <div class="uk-cards">
      <div><span>同じ年に生まれた人（世界）</span><b id="ukSyW"></b><small id="ukSyWs"></small></div>
      <div><span>同じ年に生まれた人（日本）</span><b id="ukSyJ"></b><small id="ukSyJs"></small></div>
      <div><span>同じ日に生まれた人のめやす（世界）</span><b id="ukSdW"></b><small id="ukSdWs"></small></div>
      <div><span>同じ日に生まれた人のめやす（日本）</span><b id="ukSdJ"></b><small id="ukSdJs"></small></div>
    </div>
    <p class="uk-note" id="ukBnote"></p>

    <h2 class="uk-h">③ 年を動かす：世界と日本の出生数</h2>
    <div class="uk-bar">
      <div class="uk-yv" id="ukYv"></div>
      <input type="range" id="ukYr" min="1950" max="2025" step="1" value="2025" aria-label="年（1950年〜今）">
    </div>
    <canvas class="uk-cv" id="ukChart" aria-label="世界と日本の年べつ出生数の棒グラフ"></canvas>
    <div class="uk-legend" id="ukRegs"></div>
    <div class="uk-ctrl">
      <button class="btn btn-primary" id="ukAuto" type="button">▶ 1950年から自動で進める</button>
      <button class="btn btn-ghost" id="ukMine" type="button">🎂 生まれた年へ</button>
    </div>
    <div class="uk-cards">
      <div><span id="ukCy1">世界</span><b id="ukCw"></b><small id="ukCws"></small></div>
      <div><span id="ukCy2">日本</span><b id="ukCj"></b><small id="ukCjs"></small></div>
      <div><span>世界で1秒に</span><b id="ukCs"></b><small id="ukCss"></small></div>
      <div><span>世界の赤ちゃんのうち日本は</span><b id="ukCp"></b><small id="ukCps"></small></div>
    </div>
    <p class="uk-note" id="ukYnote"></p>

    <h2 class="uk-h">④ 今まで地球に生まれた人は？</h2>
    <canvas class="uk-cv" id="ukEver" aria-label="今までに地球に生まれた人、約1170億人を117個の点で表した絵"></canvas>
    <div class="uk-legend" id="ukEras"></div>
    <div class="uk-ctrl"><button class="btn btn-ghost" id="ukAgain" type="button">↺ もう一度 見る</button></div>
    <div class="uk-cards uk-c3">
      <div><span>今までに生まれた人（推定）</span><b id="ukE1"></b><small>PRBの推定・2022年まで</small></div>
      <div><span>そのうち 2022年に生きていた人</span><b id="ukE2"></b><small id="ukE2s"></small></div>
      <div><span>あなたが生まれてから生まれた人は</span><b id="ukE3"></b><small id="ukE3s"></small></div>
    </div>
    <p class="uk-formula">数字の出どころ：世界＝国連「World Population Prospects 2024」の推定値（1950〜2023年。2024年より後は2023年の値のまま）。日本＝厚生労働省「人口動態統計」の確定数（1947〜2025年。2026年より後は2025年の値のまま）。今までに生まれた人＝Population Reference Bureau の推定（2022年）。1年の中は、毎日同じ数だけ生まれるとして日割りで計算しています。</p>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 でシェア</button>
      <button class="btn btn-ghost" id="copyBtn">文をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
  const backOut = t => { const c = 1.70158; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const RND = rng(20261209), LRND = rng(77);
  const gauss = r => { let u = 0; for (let i = 0; i < 4; i++) u += r(); return (u - 2) * 1.73; };

  // ---------- データ（出どころは記事の「参考にした資料」。スクリプトの表と同じ値） ----------
  const D = __DATA__;
  const WY0 = D.wy0, WY1 = D.wy1, JY0 = D.jy0, JY1 = D.jy1, WK = D.w, JN = D.j, REG = D.reg, PRB = D.prb, EVER = D.ever, POP = D.pop, LIVEPCT = D.livePct, STAD = D.stadium;
  const Wy = y => WK[clamp(y, WY0, WY1) - WY0] * 1000, Jy = y => JN[clamp(y, JY0, JY1) - JY0];
  const leap = y => (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0, diy = y => leap(y) ? 366 : 365;
  const dim = (y, m) => [31, leap(y) ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1];
  const dnum = (y, m, d) => Math.round(Date.UTC(y, m - 1, d) / 864e5);
  const iso = (y, m, d) => y + '-' + String(m).padStart(2, '0') + '-' + String(d).padStart(2, '0');
  const W_NOW = Wy(WY1), J_NOW = Jy(JY1), RATE = W_NOW / 365 / 86400, J_GAP = 365 * 86400 / J_NOW;
  REG.forEach(r => { r.now = r.v[r.v.length - 1]; });
  const SUMR = REG.reduce((a, r) => a + r.now, 0), PJ = J_NOW / (REG[0].now * 1000);
  let WPEAK = WY0; for (let y = WY0; y <= WY1; y++) if (Wy(y) > Wy(WPEAK)) WPEAK = y;
  let JUNDER = JY1; for (let y = JY1; y >= JY0; y--) { if (Jy(y) < 1e6) JUNDER = y; else break; }

  const st = { paused: false, speed: 1, rot: -1.95, by: 2015, bm: 0, bd: 0, yr: 0, yrF: 0, auto: false, today: null };
  let T = 0, dirty = true;
  function today() {
    if (st.today) return { y: st.today.y, m: st.today.m, d: st.today.d, f: 0 };
    const n = new Date(); return { y: n.getFullYear(), m: n.getMonth() + 1, d: n.getDate(), f: (n.getHours() * 3600 + n.getMinutes() * 60 + n.getSeconds() + n.getMilliseconds() / 1000) / 86400 };
  }
  const YMAX = Math.max(JY1, new Date().getFullYear());
  st.yr = st.yrF = YMAX;

  // ---------- 計算 ----------
  function parse(s) {
    const m = String(s == null ? '' : s).trim().match(/^(\d{4})(?:[-\/.](\d{1,2})(?:[-\/.](\d{1,2}))?)?$/);
    if (!m) return null;
    const y = +m[1], mo = m[2] ? +m[2] : 0, d = m[3] ? +m[3] : (mo ? 1 : 0);
    if (mo && (mo < 1 || mo > 12 || d < 1 || d > dim(y, mo))) return null;
    return { y, m: mo, d };
  }
  function between(n0, n1, y0, y1) {
    let w = 0, j = 0;
    for (let y = y0; y <= y1; y++) { const s = Math.max(n0, dnum(y, 1, 1)), e = Math.min(n1, dnum(y + 1, 1, 1)); if (e > s) { const f = (e - s) / diy(y); w += Wy(y) * f; j += Jy(y) * f; } }
    return [w, j];
  }
  // calc('2015-04-10', '2026-12-09')：生まれた日の0時から、基準日の0時までに生まれた人数。年だけ（'2015'）なら7月1日生まれとして計算。
  function calc(birth, ref, frac) {
    const b = parse(birth); let r = ref == null ? today() : parse(ref);
    if (!b || !r) return { ok: false, reason: 'format' };
    if (!r.m) r = { y: r.y, m: 1, d: 1 };
    if (b.y < WY0) return { ok: false, reason: 'range' };
    const yearOnly = !b.m, n1 = dnum(r.y, r.m, r.d) + (frac || 0);
    let bm = b.m || 7, bd = b.m ? b.d : 1, n0 = dnum(b.y, bm, bd);
    if (yearOnly && n0 > n1 && b.y === r.y) { bm = 1; bd = 1; n0 = dnum(b.y, 1, 1); }
    if (n0 > n1) return { ok: false, reason: 'future' };
    const [w, j] = between(n0, n1, b.y, r.y);
    let age = r.y - b.y; if (!yearOnly && (r.m < bm || (r.m === bm && r.d < bd))) age--;
    let gaku = null, gy = null;
    if (!yearOnly) { gy = (bm > 4 || (bm === 4 && bd >= 2)) ? b.y : b.y - 1; if (gy >= JY0) gaku = Math.round(Jy(gy) * (dnum(gy + 1, 1, 1) - dnum(gy, 4, 2)) / diy(gy) + Jy(gy + 1) * (dnum(gy + 1, 4, 2) - dnum(gy + 1, 1, 1)) / diy(gy + 1)); }
    return { ok: true, birth: yearOnly ? String(b.y) : iso(b.y, bm, bd), ref: iso(r.y, r.m, r.d), yearOnly, year: b.y, days: Math.floor(n1 - n0), age,
      world: Math.round(w), japan: Math.round(j), worldRaw: w, japanRaw: j, worldYear: Wy(b.y), japanYear: Jy(b.y),
      sameDayWorld: Math.round(Wy(b.y) / diy(b.y)), sameDayJapan: Math.round(Jy(b.y) / diy(b.y)), gakunenJapan: gaku, gakunenYear: gy,
      stadiumsJapanYear: Jy(b.y) / STAD, everPct: w / EVER * 100, worldHeld: r.y > WY1, japanHeld: r.y > JY1, birthYearWorldHeld: b.y > WY1, birthYearJapanHeld: b.y > JY1,
      worldPerSec: Wy(r.y) / diy(r.y) / 86400, isBirthday: !yearOnly && r.m === bm && r.d === bd && n1 > n0 };
  }
  const birthStr = () => st.bm && st.bd ? iso(st.by, st.bm, st.bd) : String(st.by);

  // ---------- 数字の書き方 ----------
  const nf = (v, dg) => v.toLocaleString('ja-JP', { minimumFractionDigits: 0, maximumFractionDigits: dg || 0 });
  function jpn(n) { n = Math.round(n); const oku = Math.floor(n / 1e8), man = Math.floor(n % 1e8 / 1e4), one = n % 1e4; if (oku) return nf(oku) + '億' + (man ? nf(man) + '万' : ''); if (man) return nf(man) + '万' + (one ? nf(one) : ''); return nf(n); }
  function jpnA(n) { n = Math.round(n); if (n >= 1e8) return jpn(n); if (n >= 1e4) return nf(Math.round(n / 1e4)) + '万'; return nf(n); }
  function fdur(s) { s = Math.floor(s); const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), ss = s % 60; return (h ? h + '時間' : '') + (h || m ? m + '分' : '') + ss + '秒'; }
  const bdLabel = r => r.yearOnly ? r.year + '年' : r.year + '年' + (+r.birth.slice(5, 7)) + '月' + (+r.birth.slice(8, 10)) + '日';

  // ---------- キャンバスの道具 ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    return [w, h, d];
  }
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const EFONT = '"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif';
  function rrect(c, x, y, w, h, r) { c.beginPath(); if (c.roundRect) c.roundRect(x, y, w, h, r); else c.rect(x, y, w, h); }
  function pill(c, W, Hh, text, x, y, align, col, size, bg) {
    size = size || 12; c.font = `700 ${size}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 14, hh = size + 9;
    const x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 3, Math.max(3, W - w - 3)), y0 = clamp(y - hh / 2, 3, Hh - hh - 3);
    c.fillStyle = bg || 'rgba(4,6,16,.72)'; rrect(c, x0, y0, w, hh, hh / 2); c.fill();
    c.fillStyle = col || '#e2e8f0'; c.textAlign = 'left'; c.fillText(text, x0 + 7, y0 + hh / 2 + .5);
    return [x0, y0, w, hh];
  }
  function emoji(c, e, x, y, size, rot, flip) { c.save(); c.translate(x, y); if (flip) c.scale(-1, 1); if (rot) c.rotate(rot); c.font = `${size}px ${EFONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(e, 0, 0); c.restore(); }
  const onScreen = c => { const r = c.getBoundingClientRect(); return r.bottom > -40 && r.top < (window.innerHeight || 800) + 40; };

  // ---------- ① 地球 ----------
  const RAD = Math.PI / 180;
  const vec = (lon, lat) => [Math.cos(lat * RAD) * Math.sin(lon * RAD), Math.sin(lat * RAD), Math.cos(lat * RAD) * Math.cos(lon * RAD)];
  // 陸の形（かんたんにした絵。経度・緯度）
  const POLYS = [
    [[-168,66],[-156,71],[-128,70],[-110,68],[-95,72],[-82,73],[-78,62],[-64,60],[-56,52],[-66,45],[-70,42],[-76,35],[-81,31],[-80,25],[-84,30],[-90,29],[-97,26],[-97,20],[-90,21],[-87,16],[-83,10],[-78,8],[-85,11],[-92,15],[-105,20],[-110,24],[-114,31],[-117,33],[-124,40],[-124,48],[-135,58],[-150,60],[-160,56],[-165,61]],
    [[-45,60],[-22,70],[-20,80],[-35,83],[-60,82],[-72,78],[-55,70],[-52,64]],
    [[-78,8],[-72,12],[-62,10],[-52,5],[-50,0],[-36,-6],[-39,-14],[-41,-22],[-48,-27],[-54,-34],[-58,-38],[-65,-42],[-68,-52],[-72,-53],[-74,-45],[-72,-32],[-70,-18],[-76,-14],[-81,-5],[-80,1]],
    [[-17,15],[-16,22],[-10,30],[-5,36],[10,37],[20,32],[32,31],[35,24],[38,18],[43,12],[51,12],[48,5],[41,-2],[39,-10],[40,-16],[35,-24],[32,-29],[26,-34],[19,-34],[15,-27],[12,-17],[13,-8],[9,-1],[9,4],[4,6],[-4,5],[-10,5],[-15,10]],
    [[44,-16],[49,-13],[50,-17],[47,-25],[44,-24]],
    [[-9,37],[-9,43],[-1,44],[-4,48],[2,51],[8,54],[8,57],[12,56],[11,59],[5,59],[6,62],[14,68],[25,71],[40,67],[44,66],[60,69],[70,73],[90,75],[105,77],[115,74],[140,73],[160,70],[180,69],[180,65],[172,62],[163,60],[162,56],[156,51],[155,58],[142,59],[135,55],[141,52],[140,47],[133,43],[128,40],[129,35],[126,34],[125,39],[121,40],[118,38],[122,37],[120,32],[122,29],[118,24],[112,21],[108,21],[106,18],[109,13],[106,9],[103,10],[100,13],[103,3],[100,6],[98,9],[98,16],[94,17],[91,22],[87,21],[80,15],[80,9],[77,8],[73,17],[72,21],[67,24],[61,25],[57,26],[51,29],[48,30],[51,25],[56,24],[59,22],[55,17],[45,13],[43,14],[39,21],[35,28],[35,31],[36,36],[30,36],[27,37],[26,40],[29,41],[40,41],[41,43],[37,45],[30,46],[28,42],[24,40],[23,37],[20,40],[19,42],[13,45],[18,40],[16,38],[12,42],[8,44],[3,43],[0,39],[-2,37],[-5,36]],
    [[-5,50],[1,51],[0,54],[-2,56],[-3,58],[-6,57],[-4,54],[-5,52]], [[-24,65],[-14,66],[-14,64],[-22,63]],
    [[130,31],[131,34],[133,35.5],[136,36.5],[139,38],[140,41],[141.5,41],[142,39],[141,36],[138,34.5],[135,33.5],[132,33]], [[140,42],[141,45.5],[145,43.5],[143,42]],
    [[95,5],[104,-3],[106,-6],[100,-1]], [[109,1],[117,7],[118,1],[116,-4],[110,-3]], [[105,-6],[114,-7],[114,-8.5],[106,-7.5]],
    [[131,-1],[141,-3],[147,-6],[150,-10],[141,-9],[138,-8],[133,-4]], [[120,18],[122,18],[124,13],[126,7],[122,7],[120,13]],
    [[114,-22],[122,-17],[129,-15],[131,-12],[136,-12],[137,-16],[142,-11],[146,-19],[153,-26],[151,-34],[147,-38],[140,-38],[135,-35],[129,-32],[118,-35],[115,-33]],
    [[172.5,-34.5],[178,-38],[175,-41],[171,-44],[168,-46],[167,-45],[172,-41],[174,-39]],
  ];
  function inPoly(x, y, p) { let ins = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { const xi = p[i][0], yi = p[i][1], xj = p[j][0], yj = p[j][1]; if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) ins = !ins; } return ins; }
  const LAND = [];
  for (let lat = -88.75; lat < 90; lat += 2.5) {
    const n = Math.max(1, Math.round(144 * Math.cos(lat * RAD)));
    for (let i = 0; i < n; i++) { const lon = -180 + (i + .5) * 360 / n; let land = lat < -72; if (!land) for (const p of POLYS) if (inPoly(lon, lat, p)) { land = true; break; } if (land) LAND.push(vec(lon, lat)); }
  }
  // 光が灯る場所（地域の中のどのあたりかは、人の多い場所をもとにしたイメージ）[経度, 緯度, 広がり, 重み]
  const CENT = {
    AS: [[78, 22, 7, 30], [110, 32, 8, 16], [70, 30, 4, 10], [110, -5, 7, 8], [90, 24, 3, 6], [122, 13, 4, 4], [45, 31, 7, 9], [66, 40, 6, 4], [104, 15, 5, 6], [128, 37, 2, 1]],
    AF: [[8, 9, 5, 22], [38, 8, 5, 14], [23, -3, 6, 14], [31, 27, 3, 8], [35, -6, 5, 12], [27, -27, 5, 5], [-5, 12, 6, 12], [32, 14, 5, 7], [15, -12, 5, 6]],
    LA: [[-47, -16, 7, 28], [-100, 21, 5, 22], [-74, 5, 4, 12], [-62, -33, 5, 10], [-76, -10, 4, 8], [-88, 14, 3, 8], [-66, 8, 3, 6], [-72, 19, 2, 4]],
    EU: [[10, 50, 7, 40], [35, 55, 9, 25], [0, 45, 5, 15], [15, 42, 5, 12], [20, 60, 5, 5]],
    NA: [[-85, 38, 7, 50], [-118, 36, 4, 18], [-97, 31, 4, 16], [-78, 44, 4, 10], [-120, 49, 4, 6]],
    OC: [[148, -34, 4, 50], [145, -6, 3, 25], [175, -39, 2, 12], [116, -32, 2, 6], [178, -18, 1, 4]],
  };
  for (const k in CENT) CENT[k].sum = CENT[k].reduce((a, q) => a + q[3], 0);
  const gcv = $('ukGlobe'), gx = gcv.getContext('2d');
  const STARS = []; { const R = rng(3); for (let i = 0; i < 170; i++) STARS.push({ x: R(), y: R(), s: .5 + R() * 1.4, p: R() * 6.28, c: R() < .2 ? '#ffe2b8' : R() < .4 ? '#c7d8ff' : '#fff' }); }
  const LIGHTS = [], EMB = [], RING = [];
  const live = { t: 0, n: 0, jp: 0, reg: {}, next: 0, pop: 0, jpToast: -99 };
  const MILE = [10, 50, 100, 500, 1000, 5000, 10000, 50000, 100000, 500000, 1000000];
  function resetLive() { live.t = 0; live.n = 0; live.jp = 0; REG.forEach(r => { live.reg[r.k] = 0; }); live.next = -Math.log(1 - LRND()) / RATE; LIGHTS.length = 0; EMB.length = 0; RING.length = 0; dirty = true; }
  function ember(L) { EMB.push({ v: L.v, c: L.c }); if (EMB.length > 900) EMB.splice(0, EMB.length - 900); }
  function birth() {
    let u = LRND() * SUMR, reg = REG[0]; for (const r of REG) { if (u < r.now) { reg = r; break; } u -= r.now; }
    const jp = reg.k === 'AS' && LRND() < PJ;
    let lon, lat;
    if (jp) { lon = 137.5 + gauss(LRND) * 2; lat = 35.8 + gauss(LRND) * 1.3; }
    else { const cs = CENT[reg.k]; let w = LRND() * cs.sum, q = cs[0]; for (const o of cs) { if (w < o[3]) { q = o; break; } w -= o[3]; } lon = q[0] + gauss(LRND) * q[2]; lat = clamp(q[1] + gauss(LRND) * q[2] * .8, -60, 72); }
    live.n++; live.reg[reg.k]++; if (jp) live.jp++; live.pop = 1;
    const L = { v: vec(lon, lat), t: 0, c: reg.c, jp };
    if (LIGHTS.length < 520) LIGHTS.push(L); else ember(L);
    if (jp && T - live.jpToast > 5) { live.jpToast = T; toast('🗾 日本で ひとり 生まれました', 2.4); }
    if (MILE.indexOf(live.n) >= 0) { toast('🎉 ' + nf(live.n) + '人め の赤ちゃん！', 2.6); for (let i = 0; i < 46; i++) RING.push({ a: RND() * 6.283, t: 0, sp: .5 + RND() * .9, c: REG[i % 6].c }); }
  }
  function simLive(dt) {
    if (!drag) st.rot += dt * .11;
    live.t += dt * st.speed;
    let guard = 0;
    while (live.next <= live.t && guard++ < 4000) { birth(); live.next += -Math.log(1 - LRND()) / RATE; }
    for (let i = LIGHTS.length - 1; i >= 0; i--) { const L = LIGHTS[i]; L.t += dt; if (L.t > 2.6) { ember(L); LIGHTS.splice(i, 1); } }
    for (let i = RING.length - 1; i >= 0; i--) { RING[i].t += dt; if (RING[i].t > 1.3) RING.splice(i, 1); }
    live.pop = Math.max(0, live.pop - dt * 5);
  }
  const TILT = .33, CT = Math.cos(TILT), ST = Math.sin(TILT);
  function drawGlobe() {
    const [W, H, d] = fit(gcv), c = gx; c.setTransform(d, 0, 0, d, 0, 0);
    const narrow = W < 520;
    const bg = c.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, '#020617'); bg.addColorStop(1, '#0b1030'); c.fillStyle = bg; c.fillRect(0, 0, W, H);
    for (const s of STARS) { c.globalAlpha = .35 + .5 * (.5 + .5 * Math.sin(T * 1.3 + s.p)); c.fillStyle = s.c; c.fillRect(s.x * W, s.y * H, s.s, s.s); }
    c.globalAlpha = 1;
    const topH = narrow ? 126 : 0, botH = narrow ? 50 : 0;
    const r = narrow ? Math.min(W * .44, (H - topH - botH - 10) / 2) : Math.min(H * .43, W * .29);
    const cx = narrow ? W / 2 : W * .64, cy = narrow ? topH + (H - topH - botH) / 2 : H * .5;
    const cr = Math.cos(st.rot), sr = Math.sin(st.rot);
    const P = v => { const x = v[0] * cr + v[2] * sr, z = -v[0] * sr + v[2] * cr; return [cx + r * x, cy - r * (v[1] * CT - z * ST), v[1] * ST + z * CT]; };
    let g = c.createRadialGradient(cx, cy, r * .96, cx, cy, r * 1.22); g.addColorStop(0, 'rgba(125,211,252,.5)'); g.addColorStop(.4, 'rgba(96,165,250,.16)'); g.addColorStop(1, 'rgba(59,130,246,0)');
    c.fillStyle = g; c.beginPath(); c.arc(cx, cy, r * 1.22, 0, 6.3); c.fill();
    g = c.createRadialGradient(cx - r * .35, cy - r * .4, r * .1, cx, cy, r); g.addColorStop(0, '#2b62d6'); g.addColorStop(.6, '#143a8f'); g.addColorStop(1, '#0a1d52');
    c.fillStyle = g; c.beginPath(); c.arc(cx, cy, r, 0, 6.3); c.fill();
    const ds = Math.max(1, r * .0185);
    c.fillStyle = '#6ee7b7'; c.globalAlpha = .82; c.beginPath();
    for (const v of LAND) { const p = P(v); if (p[2] > .02) { const rr = ds * (.4 + .6 * p[2]); c.moveTo(p[0] + rr, p[1]); c.arc(p[0], p[1], rr, 0, 6.3); } }
    c.fill(); c.globalAlpha = 1;
    g = c.createRadialGradient(cx - r * .4, cy - r * .45, r * .2, cx, cy, r * 1.02); g.addColorStop(0, 'rgba(255,255,255,.10)'); g.addColorStop(.6, 'rgba(0,0,20,.08)'); g.addColorStop(1, 'rgba(0,0,25,.62)');
    c.fillStyle = g; c.beginPath(); c.arc(cx, cy, r, 0, 6.3); c.fill();
    c.globalCompositeOperation = 'lighter';
    const es = Math.max(1.1, r * .011);
    for (const e of EMB) { const p = P(e.v); if (p[2] > .03) { c.globalAlpha = .28 + .4 * p[2]; c.fillStyle = e.c; c.beginPath(); c.arc(p[0], p[1], es, 0, 6.3); c.fill(); } }
    const many = LIGHTS.length > 160;
    for (const L of LIGHTS) {
      const p = P(L.v); if (p[2] <= .03) continue;
      const a = clamp(L.t / 2.6, 0, 1), k = 1 - a, s = Math.max(.9, r / 160) * (L.jp ? 1.5 : 1);
      const zf = clamp(p[2] * 2.4, .2, 1) * (many ? .55 : 1);
      c.globalAlpha = .28 * k * zf; c.fillStyle = L.c; c.beginPath(); c.arc(p[0], p[1], (4 + (many ? 5 : 9) * k) * s, 0, 6.3); c.fill();
      c.globalAlpha = Math.min(1, k * 1.4) * zf; c.fillStyle = '#fff'; c.beginPath(); c.arc(p[0], p[1], (1.3 + 1.6 * k) * s, 0, 6.3); c.fill();
      if (!many || L.jp) { c.globalAlpha = k * .8; c.strokeStyle = L.jp ? '#fff' : L.c; c.lineWidth = L.jp ? 2 : 1.4; c.beginPath(); c.arc(p[0], p[1], (3 + 20 * a) * s, 0, 6.3); c.stroke(); }
    }
    for (const q of RING) { const k = 1 - q.t / 1.3, rr = r * (1.03 + q.t * q.sp * .28); c.globalAlpha = k; c.fillStyle = q.c; c.beginPath(); c.arc(cx + Math.cos(q.a) * rr, cy + Math.sin(q.a) * rr, 2.4, 0, 6.3); c.fill(); }
    c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1;
    for (const L of LIGHTS) if (L.jp && L.t < 2.2) { const p = P(L.v); if (p[2] > .1) pill(c, W, H, '日本', p[0], p[1] - 16, 'c', '#fff', 10.5, 'rgba(190,24,93,.9)'); }
    const x0 = narrow ? 12 : 18, y0 = narrow ? 52 : 20;
    c.textAlign = 'left'; c.textBaseline = 'top'; c.fillStyle = '#93c5fd'; c.font = `700 ${narrow ? 12 : 13}px ${FONT}`;
    if (narrow) c.fillText('ページを開いてから 世界で生まれた赤ちゃん', x0, y0);
    else { c.fillText('ページを開いてから', x0, y0); c.fillText('世界で生まれた赤ちゃん', x0, y0 + 18); }
    const ny = narrow ? y0 + 20 : y0 + 44, fs = narrow ? 36 : clamp(W * .062, 34, 54), txt = nf(live.n);
    c.save(); c.translate(x0, ny + fs * .5); const sc = 1 + .1 * live.pop; c.scale(sc, sc);
    c.font = `900 ${fs}px ${FONT}`; c.textBaseline = 'middle'; c.fillStyle = '#fff'; c.shadowColor = 'rgba(251,191,36,.7)'; c.shadowBlur = 8 + 14 * live.pop; c.fillText(txt, 0, 0);
    const tw0 = c.measureText(txt).width; c.shadowBlur = 0; c.font = `800 ${fs * .42}px ${FONT}`; c.fillStyle = '#fde68a'; c.fillText('人', tw0 + 5, fs * .16); c.restore();
    c.textBaseline = 'top'; c.font = `700 ${narrow ? 11.5 : 12.5}px ${FONT}`; c.fillStyle = '#cbd5e1';
    const l1 = '⏱ 再生した時間 ' + fdur(live.t) + (st.speed > 1 ? '（' + st.speed + '倍）' : ''), l2 = '🗾 そのうち日本 ' + nf(live.jp) + '人';
    if (narrow) { c.fillText(l1, x0, ny + fs + 4); c.fillText(l2, x0, ny + fs + 20); } else { c.fillText(l1, x0, ny + fs + 8); c.fillText(l2, x0, ny + fs + 28); }
    c.textBaseline = 'middle';
    REG.forEach((R, i) => {
      let lx, ly; if (narrow) { lx = 10 + (i % 3) * ((W - 14) / 3); ly = H - 36 + Math.floor(i / 3) * 19; } else { lx = x0; ly = H - 18 - (5 - i) * 23; }
      c.fillStyle = R.c; c.beginPath(); c.arc(lx + 5, ly, narrow ? 4 : 5, 0, 6.3); c.fill();
      c.fillStyle = '#e2e8f0'; c.font = `700 ${narrow ? 11 : 12.5}px ${FONT}`; c.textAlign = 'left'; c.fillText(R.n + ' ' + nf(live.reg[R.k]), lx + 13, ly + .5);
    });
    if (st.paused) pill(c, W, H, '⏸ 一時停止中', cx, cy, 'c', '#fff', 14, 'rgba(15,23,42,.85)');
  }
  let drag = null;
  gcv.addEventListener('pointerdown', e => { drag = { x: e.clientX, rot: st.rot }; gcv.style.cursor = 'grabbing'; try { gcv.setPointerCapture(e.pointerId); } catch (_) {} });
  gcv.addEventListener('pointermove', e => { if (drag) { st.rot = drag.rot + (e.clientX - drag.x) / Math.max(80, gcv.clientWidth * .3); } });
  ['pointerup', 'pointercancel', 'pointerleave'].forEach(n => gcv.addEventListener(n, () => { drag = null; gcv.style.cursor = 'grab'; }));
  let toastUntil = -1;
  function toast(t, sec) { const el = $('ukToast'); el.textContent = t; el.classList.add('show'); toastUntil = T + (sec || 2.4); }

  // ---------- ② 誕生日ケーキと同じ年生まれの人たち ----------
  const ccv = $('ukCrowd'), cc = ccv.getContext('2d');
  const CONF = [], crowd = { t: 99, res: null, kick: 0 };
  const CCOL = ['#f472b6', '#fbbf24', '#34d399', '#60a5fa', '#a78bfa', '#fb7185', '#facc15'];
  const PCOL = ['#60a5fa', '#34d399', '#f472b6', '#a78bfa', '#fb923c', '#22d3ee', '#f87171', '#84cc16'];
  function celebrate() {
    crowd.t = 0; crowd.kick = 1;
    const W = ccv.clientWidth || 600, H = ccv.clientHeight || 400, narrow = W < 560, bw = narrow ? W : W * .32, bh = narrow ? H * .27 : H;
    for (let s = 0; s < 2; s++) for (let i = 0; i < 46; i++) {
      const dir = s ? -1 : 1, a = (-65 + RND() * 40) * RAD, sp = (narrow ? 210 : 300) * (.5 + RND() * .7);
      CONF.push({ x: s ? bw * .86 : bw * .14, y: narrow ? bh * .78 : bh * .6, vx: Math.cos(a) * sp * dir * .8, vy: Math.sin(a) * sp, rot: RND() * 6.28, vr: (RND() - .5) * 14, c: CCOL[(i + s) % CCOL.length], life: 0, max: 1.6 + RND() * 1.4, w: 4 + RND() * 5, h: 3 + RND() * 3 });
    }
    if (CONF.length > 400) CONF.splice(0, CONF.length - 400);
  }
  function stepConf(dt, H) {
    for (let i = CONF.length - 1; i >= 0; i--) { const p = CONF[i]; p.life += dt; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 420 * dt; p.vx *= (1 - dt * .8); p.rot += p.vr * dt; if (p.life > p.max || p.y > H + 20) CONF.splice(i, 1); }
  }
  function drawCake(c, x, yb, s, age) {
    c.fillStyle = 'rgba(120,53,15,.12)'; c.beginPath(); c.ellipse(x, yb + s * .05, s * .62, s * .08, 0, 0, 6.3); c.fill();
    c.fillStyle = '#e5e7eb'; c.beginPath(); c.ellipse(x, yb, s * .62, s * .08, 0, 0, 6.3); c.fill(); c.fillStyle = '#f8fafc'; c.beginPath(); c.ellipse(x, yb - s * .012, s * .56, s * .06, 0, 0, 6.3); c.fill();
    const layer = (hw, y1, y2, body, cream, n) => {
      c.fillStyle = body; rrect(c, x - hw, y1, hw * 2, y2 - y1, s * .04); c.fill();
      c.fillStyle = 'rgba(190,24,93,.35)'; c.fillRect(x - hw, y1 + (y2 - y1) * .58, hw * 2, (y2 - y1) * .1);
      c.fillStyle = cream; rrect(c, x - hw - s * .012, y1 - s * .02, hw * 2 + s * .024, (y2 - y1) * .3, s * .05); c.fill();
      for (let i = 0; i < n; i++) { const dx = x - hw + (i + .5) * hw * 2 / n; c.beginPath(); c.ellipse(dx, y1 + (y2 - y1) * .27, hw / n * .82, (y2 - y1) * (.1 + .08 * ((i * 7) % 3) / 2), 0, 0, 6.3); c.fill(); }
    };
    layer(s * .46, yb - s * .34, yb - s * .02, '#fcd9a0', '#fff', 8);
    layer(s * .30, yb - s * .60, yb - s * .34, '#f9a8d4', '#fff', 5);
    const berry = (bx, by, rr) => { c.fillStyle = '#ef4444'; c.beginPath(); c.arc(bx, by, rr, 0, 6.3); c.fill(); c.fillStyle = '#22c55e'; c.beginPath(); c.ellipse(bx, by - rr * .85, rr * .6, rr * .3, 0, 0, 6.3); c.fill(); c.fillStyle = 'rgba(255,255,255,.7)'; c.beginPath(); c.arc(bx - rr * .3, by - rr * .2, rr * .18, 0, 6.3); c.fill(); };
    berry(x - s * .39, yb - s * .385, s * .045); berry(x + s * .39, yb - s * .385, s * .045);
    const top = yb - s * .62;
    const flame = (fx, fy, k) => {
      const fl = 1 + .18 * Math.sin(T * 11 + fx) + .08 * Math.sin(T * 23 + fx * 2), rr = s * .034 * k;
      const gg = c.createRadialGradient(fx, fy - rr, 0, fx, fy - rr, rr * 5); gg.addColorStop(0, 'rgba(253,224,71,.5)'); gg.addColorStop(1, 'rgba(253,224,71,0)'); c.fillStyle = gg; c.beginPath(); c.arc(fx, fy - rr, rr * 5, 0, 6.3); c.fill();
      c.fillStyle = '#fb923c'; c.beginPath(); c.ellipse(fx + Math.sin(T * 7 + fx) * rr * .15, fy - rr * 1.3 * fl, rr, rr * 1.7 * fl, 0, 0, 6.3); c.fill();
      c.fillStyle = '#fde047'; c.beginPath(); c.ellipse(fx, fy - rr * .9 * fl, rr * .55, rr * 1.0 * fl, 0, 0, 6.3); c.fill();
    };
    if (age >= 1 && age <= 10) {
      for (let i = 0; i < age; i++) { const fx = x + (i - (age - 1) / 2) * Math.min(s * .1, s * .52 / age), h = s * .17; c.fillStyle = PCOL[i % PCOL.length]; rrect(c, fx - s * .016, top - h, s * .032, h, s * .01); c.fill(); c.fillStyle = 'rgba(255,255,255,.6)'; for (let q = 0; q < 3; q++) c.fillRect(fx - s * .016, top - h + h * (.15 + q * .28), s * .032, h * .1); flame(fx, top - h, 1); }
    } else {
      const str = String(Math.max(0, age)), fs = s * .3; c.font = `900 ${fs}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'alphabetic';
      for (let i = 0; i < str.length; i++) { const fx = x + (i - (str.length - 1) / 2) * fs * .68; c.fillStyle = PCOL[(i * 3 + 2) % PCOL.length]; c.strokeStyle = '#fff'; c.lineWidth = s * .03; c.lineJoin = 'round'; c.strokeText(str[i], fx, top + s * .01); c.fillText(str[i], fx, top + s * .01); flame(fx, top - fs * .76, 1.15); }
    }
  }
  function person(c, x, y, s, col, gold) {
    c.fillStyle = col; c.beginPath(); c.arc(x, y - s * .2, s * .2, 0, 6.3); c.fill();
    c.beginPath(); c.moveTo(x - s * .28, y + s * .42); c.quadraticCurveTo(x - s * .3, y + s * .02, x, y + s * .02); c.quadraticCurveTo(x + s * .3, y + s * .02, x + s * .28, y + s * .42); c.closePath(); c.fill();
    if (gold) { c.strokeStyle = '#b45309'; c.lineWidth = Math.max(1, s * .08); c.beginPath(); c.arc(x, y - s * .2, s * .2, 0, 6.3); c.stroke(); }
  }
  function drawPanel(c, x, y, w, h, head, sub, n, tint, hc, t) {
    c.fillStyle = '#fff'; rrect(c, x, y, w, h, 12); c.fill(); c.strokeStyle = tint; c.lineWidth = 1.5; rrect(c, x, y, w, h, 12); c.stroke();
    c.textAlign = 'left'; c.textBaseline = 'top'; c.fillStyle = '#475569'; c.font = `700 12px ${FONT}`; c.fillText(head, x + 10, y + 8);
    c.fillStyle = hc; c.font = `900 ${w < 330 ? 14 : 15.5}px ${FONT}`; c.fillText(sub, x + 10, y + 25);
    const ax = x + 8, ay = y + 48, aw = w - 16, ah = h - 54;
    if (n < 1 || ah < 10) return;
    let cell = Math.min(34, Math.sqrt(aw * ah / n)), cols, rows;
    for (let k = 0; k < 80; k++) { cols = Math.max(1, Math.floor(aw / cell)); rows = Math.ceil(n / cols); if (rows * cell <= ah) break; cell *= .97; }
    const ox = ax + (aw - cols * cell) / 2, dly = Math.min(.03, 1.5 / n);
    for (let i = 0; i < n; i++) {
      const col = i % cols, row = Math.floor(i / cols), u = clamp((t - .15 - i * dly) / .4, 0, 1); if (u <= 0) continue;
      const s = cell * .92 * backOut(u), px = ox + (col + .5) * cell, py = ay + (row + .5) * cell + Math.sin(T * 3.2 - col * .45 - row * .6) * cell * .07;
      person(c, px, py, s, i === 0 ? '#f59e0b' : PCOL[(i * 5 + row) % PCOL.length], i === 0);
    }
  }
  function drawCrowd(dt) {
    const [W, H, d] = fit(ccv), c = cc; c.setTransform(d, 0, 0, d, 0, 0);
    const narrow = W < 560, r = crowd.res;
    const bg = c.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, '#fff7ed'); bg.addColorStop(1, '#fef3c7'); c.fillStyle = bg; c.fillRect(0, 0, W, H);
    crowd.t += dt; crowd.kick = Math.max(0, crowd.kick - dt * 2.2);
    const bw = narrow ? W : W * .32, bh = narrow ? H * .27 : H;
    if (!r || !r.ok) { c.fillStyle = '#92400e'; c.font = `800 14px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('今日より前の日を えらんでね', W / 2, H / 2); return; }
    const s = narrow ? Math.min(bw * .36, bh * .66) : Math.min(bw * .6, bh * .42), cxk = bw / 2, yb = narrow ? bh * .76 : bh * .6;
    const bob = Math.sin(T * 2) * s * .012;
    drawCake(c, cxk, yb + bob, s, r.age);
    const ek = 1 + crowd.kick * .35, esz = s * .34 * ek;
    const exo = narrow ? s * .86 : s * .6, eyo = narrow ? s * .1 : s * .62;
    emoji(c, '🎉', cxk - exo, yb - eyo, esz, -crowd.kick * .4, true); emoji(c, '🎉', cxk + exo, yb - eyo, esz, -crowd.kick * .4, false);
    const lab = bdLabel(r) + ' 生まれ', lab2 = r.yearOnly ? '今年 ' + r.age + 'さいに なる年' : (r.isBirthday ? '🎂 今日で ' : 'いま ') + r.age + 'さい';
    if (narrow) pill(c, W, H, lab + '・' + lab2, cxk, yb + s * .28, 'c', '#78350f', 12, 'rgba(255,255,255,.9)');
    else { pill(c, W, H, lab, cxk, yb + s * .3, 'c', '#78350f', 12.5, 'rgba(255,255,255,.9)'); pill(c, W, H, lab2, cxk, yb + s * .3 + 26, 'c', '#9d174d', 12.5, 'rgba(255,255,255,.9)'); if (!r.yearOnly) pill(c, W, H, '生まれてから ' + nf(r.days) + '日', cxk, yb + s * .3 + 52, 'c', '#1e3a8a', 12, 'rgba(255,255,255,.9)'); }
    if (r.isBirthday) pill(c, W, H, '🎉 おたんじょうび おめでとう！', cxk, narrow ? 14 : yb - s * 1.05, 'c', '#fff', 13, 'rgba(219,39,119,.92)');
    const px = narrow ? 8 : bw, py = narrow ? bh + 4 : 10, pw = narrow ? W - 16 : W - bw - 10, ph = ((narrow ? H - bh - 4 : H - 10) - 10 - 8) / 2;
    const nW = Math.floor(r.worldYear / 1e6), nJ = Math.floor(r.japanYear / 1e4);
    drawPanel(c, px, py, pw, ph, '🌍 ' + r.year + '年に 世界で生まれた人' + (r.birthYearWorldHeld ? '（2023年の値）' : ''), '約' + jpn(r.worldYear) + '人　🧍1つ＝100万人', nW, '#bfdbfe', '#1e3a8a', crowd.t);
    drawPanel(c, px, py + ph + 8, pw, ph, '🗾 ' + r.year + '年に 日本で生まれた人' + (r.birthYearJapanHeld ? '（2025年の値）' : ''), nf(r.japanYear) + '人　🧍1つ＝1万人', nJ, '#fbcfe8', '#9d174d', crowd.t - .5);
    stepConf(dt, H);
    for (const p of CONF) {
      c.save(); c.translate(p.x, p.y); c.rotate(p.rot); c.globalAlpha = clamp((p.max - p.life) * 2, 0, 1); c.fillStyle = p.c; const hh = p.h * Math.cos(p.life * 9); c.fillRect(-p.w / 2, -hh / 2, p.w, hh); c.restore();
    }
    c.globalAlpha = 1;
    if (r.isBirthday && RND() < dt * 14) CONF.push({ x: RND() * W, y: -8, vx: (RND() - .5) * 40, vy: 30 + RND() * 60, rot: RND() * 6.28, vr: (RND() - .5) * 10, c: CCOL[Math.floor(RND() * CCOL.length)], life: 0, max: 4, w: 4 + RND() * 5, h: 3 + RND() * 3 });
  }

  // ---------- ③ 年べつの棒グラフ ----------
  const hcv = $('ukChart'), hx = hcv.getContext('2d');
  const NY = YMAX - JY0 + 1, fW = new Array(NY).fill(0), fJ = new Array(NY).fill(0), shr = REG.map(r => r.now / SUMR);
  const chart = { intro: 0, seen: false, geo: null };
  const share = (R, y) => { const i = clamp(y, WY0, WY1) - WY0; return R.v[i] / WK[i]; };
  function stepBars(dt) {
    chart.intro += dt * 70; const kk = 1 - Math.exp(-dt * 9), yr = st.yr;
    for (let i = 0; i < NY; i++) { const y = JY0 + i, on = i <= chart.intro; fW[i] += ((on && y >= WY0 && y <= yr ? 1 : 0) - fW[i]) * kk; fJ[i] += ((on && (y < WY0 || y <= yr) ? 1 : 0) - fJ[i]) * kk; }
    REG.forEach((R, i) => { shr[i] += (share(R, yr) - shr[i]) * kk; });
  }
  function drawChart(dt) {
    const [W, H, d] = fit(hcv), c = hx; c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H);
    const narrow = W < 560, L = narrow ? 36 : 48, Rr = 8, pw = W - L - Rr, bw = pw / NY, X = y => L + (y - JY0) * bw;
    const A = { t: H * .075, b: H * .385 }, B = { t: H * .50, b: H * .80 }, C = { t: H * .905, b: H * .97 };
    chart.geo = { L, bw };
    if (!chart.seen) { chart.seen = true; chart.intro = 0; }
    stepBars(dt);
    const yr = st.yr, WMAX = 160e6, JMAX = 3.3e6, fsz = narrow ? 10 : 11;
    c.font = `700 ${fsz}px ${FONT}`; c.textBaseline = 'middle';
    const grid = (S, max, ticks, fmt) => { for (const v of ticks) { const y = S.b - (S.b - S.t) * v / max; c.strokeStyle = v ? '#e2e8f0' : '#94a3b8'; c.lineWidth = 1; c.beginPath(); c.moveTo(L, y + .5); c.lineTo(W - Rr, y + .5); c.stroke(); c.fillStyle = '#64748b'; c.textAlign = 'right'; c.fillText(fmt(v), L - 4, y); } };
    grid(A, WMAX, [0, 5e7, 1e8, 1.5e8], v => v ? (v >= 1e8 ? (v / 1e8) + '億' : (v / 1e4) + '万') : '0');
    grid(B, JMAX, [0, 1e6, 2e6, 3e6], v => v ? (v / 1e4) + '万' : '0');
    c.textAlign = 'center'; c.fillStyle = '#64748b';
    for (let y = 1950; y <= YMAX; y += narrow ? 20 : 10) { c.fillText(y + '', X(y) + bw / 2, A.b + 10); c.fillText(y + '', X(y) + bw / 2, B.b + 10); }
    c.textAlign = 'left'; c.fillStyle = '#1e3a8a'; c.font = `800 ${narrow ? 12 : 13}px ${FONT}`; c.fillText('🌍 世界で1年に生まれた人', L, H * .038);
    c.fillStyle = '#9d174d'; c.fillText('🗾 日本で1年に生まれた人', L, H * .462);
    c.font = `700 ${fsz}px ${FONT}`; c.fillStyle = '#64748b'; c.textAlign = 'right'; c.fillText(narrow ? 'うすい色＝前の年の値のまま' : 'うすい色＝数字がまだない年（前の年の値のまま）', W - Rr, H * .038);
    for (let i = 0; i < NY; i++) {
      const y = JY0 + i, x = X(y), bwid = Math.max(1, bw - (bw > 5 ? 1.5 : .6));
      if (y >= WY0) {
        const hF = (A.b - A.t) * Wy(y) / WMAX, held = y > WY1;
        c.fillStyle = 'rgba(96,165,250,.16)'; c.fillRect(x, A.b - hF, bwid, hF);
        c.fillStyle = y === yr ? '#1d4ed8' : held ? '#bfdbfe' : y === WPEAK ? '#3b82f6' : '#60a5fa'; c.fillRect(x, A.b - hF * fW[i], bwid, hF * fW[i]);
      }
      const hJ = (B.b - B.t) * Jy(y) / JMAX, heldJ = y > JY1, boom = (y >= 1947 && y <= 1949) || (y >= 1971 && y <= 1974);
      c.fillStyle = 'rgba(244,114,182,.16)'; c.fillRect(x, B.b - hJ, bwid, hJ);
      c.fillStyle = y === yr ? '#be185d' : heldJ ? '#fbcfe8' : y === 1966 ? '#a78bfa' : boom ? '#ec4899' : '#f9a8d4'; c.fillRect(x, B.b - hJ * fJ[i], bwid, hJ * fJ[i]);
    }
    const top = y => B.b - (B.b - B.t) * Jy(y) / JMAX;
    c.strokeStyle = '#64748b'; c.lineWidth = 1; c.fillStyle = '#334155'; c.textBaseline = 'middle';
    if (narrow) {
      [['①', 1948.5, top(1949) - 9], ['②', 1967, top(1966) - 9], ['③', 1973.5, top(1973) - 9]].forEach(m => { c.textAlign = 'center'; c.font = `800 12px ${FONT}`; c.fillText(m[0], X(m[1]), m[2]); });
      c.textAlign = 'left'; c.font = `700 10px ${FONT}`; const kx = X(1985);
      ['①第1次ベビーブーム 1947〜49', '②ひのえうま 1966', '③第2次ベビーブーム 1971〜74'].forEach((s, i) => c.fillText(s, kx, B.t + 8 + i * 14));
    } else {
      c.font = `700 11px ${FONT}`; c.textAlign = 'left';
      c.fillText('第1次ベビーブーム（1947〜49年）', X(1950.3), B.t + 2);
      c.textAlign = 'center'; c.fillText('ひのえうま（1966年）', X(1964), top(1973) - 12); c.beginPath(); c.moveTo(X(1966.5), top(1973) - 4); c.lineTo(X(1966.5), top(1966) - 3); c.stroke();
      c.textAlign = 'left'; c.fillText('第2次ベビーブーム（1971〜74年）', X(1976), top(1973) - 2); c.beginPath(); c.moveTo(X(1975.8), top(1973) - 2); c.lineTo(X(1975), top(1973) + 4); c.stroke();
    }
    const sx = X(yr) + bw / 2; c.strokeStyle = 'rgba(30,41,59,.55)'; c.setLineDash([4, 3]); c.beginPath(); c.moveTo(sx, A.t - 4); c.lineTo(sx, B.b); c.stroke(); c.setLineDash([]);
    const al = sx > W * .6 ? 'r' : 'l', off = al === 'r' ? -6 : 6;
    pill(c, W, H, yr + '年 約' + jpn(Wy(yr)) + '人', sx + off, clamp(A.b - (A.b - A.t) * Wy(yr) / WMAX - 12, A.t + 10, A.b - 12), al, '#fff', narrow ? 11 : 12, 'rgba(29,78,216,.94)');
    pill(c, W, H, yr + '年 ' + nf(Jy(yr)) + '人', sx + off, clamp(top(yr) - 12, B.t + (narrow ? 56 : 48), B.b - 12), al, '#fff', narrow ? 11 : 12, 'rgba(190,24,93,.94)');
    c.textBaseline = 'middle'; c.textAlign = 'left'; c.fillStyle = '#334155'; c.font = `800 ${narrow ? 11.5 : 12.5}px ${FONT}`; c.fillText('🌍 生まれた場所の割合（' + Math.min(yr, WY1) + '年）', L, H * .875);
    let bx = L; c.save(); rrect(c, L, C.t, pw, C.b - C.t, 6); c.clip();
    REG.forEach((R, i) => { const w = pw * shr[i]; c.fillStyle = R.c; c.fillRect(bx, C.t, w + .6, C.b - C.t); const tx = R.n + ' ' + Math.round(shr[i] * 100) + '%'; c.font = `800 ${narrow ? 10.5 : 11.5}px ${FONT}`; if (c.measureText(tx).width + 8 < w) { c.fillStyle = '#0f172a'; c.textAlign = 'center'; c.fillText(tx, bx + w / 2, (C.t + C.b) / 2 + .5); } bx += w; });
    c.restore();
  }
  function setYear(y) { y = clamp(Math.round(y), WY0, YMAX); if (y !== st.yr) { st.yr = y; dirty = true; } $('ukYr').value = y; }
  function chartPick(e) { if (!chart.geo) return; const r = hcv.getBoundingClientRect(), y = JY0 + Math.floor((e.clientX - r.left - chart.geo.L) / chart.geo.bw); st.auto = false; setYear(y); dirty = true; }
  let hdown = false;
  hcv.addEventListener('pointerdown', e => { hdown = true; chartPick(e); });
  hcv.addEventListener('pointermove', e => { if (hdown) chartPick(e); });
  ['pointerup', 'pointercancel', 'pointerleave'].forEach(n => hcv.addEventListener(n, () => { hdown = false; }));

  // ---------- ④ 今まで生まれた人 ----------
  const ecv = $('ukEver'), ex = ecv.getContext('2d');
  const ECOL = ['#7c3aed', '#8b5cf6', '#6366f1', '#3b82f6', '#0ea5e9', '#06b6d4', '#14b8a6', '#22c55e', '#84cc16', '#eab308', '#f59e0b', '#fb7185'];
  const NDOT = Math.round(EVER / 1e9), NLIVE = Math.round(POP / 1e9);
  const eraOf = i => { for (let e = 0; e < PRB.length; e++) if (PRB[e][2] / 1e9 > i + .5) return e; return PRB.length - 1; };
  const DOTERA = []; for (let i = 0; i < NDOT; i++) DOTERA.push(eraOf(i));
  const ever = { p: 0, seen: false };
  function drawEver(dt) {
    const [W, H, d] = fit(ecv), c = ex; c.setTransform(d, 0, 0, d, 0, 0);
    const narrow = W < 560, bg = c.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, '#0b1024'); bg.addColorStop(1, '#1e1b4b'); c.fillStyle = bg; c.fillRect(0, 0, W, H);
    if (!ever.seen) { ever.seen = true; ever.p = 0; }
    ever.p = Math.min(NDOT + 40, ever.p + dt * 24);
    const cols = narrow ? 13 : 18, rows = Math.ceil(NDOT / cols), gx0 = 14, gy0 = 40, gw = W - 28, gh = H - 40 - (narrow ? 70 : 44);
    const cell = Math.min(gw / cols, gh / rows), ox = gx0 + (gw - cols * cell) / 2, oy = gy0 + (gh - rows * cell) / 2;
    pill(c, W, H, '● 1つ ＝ 10億人（ぜんぶで ' + NDOT + 'こ）', 10, 20, 'l', '#e0e7ff', narrow ? 11.5 : 12.5, 'rgba(255,255,255,.1)');
    const res = crowd.res && crowd.res.ok ? crowd.res : null, mine = res ? res.worldRaw / 1e9 : 0, done = ever.p >= NDOT;
    for (let i = 0; i < NDOT; i++) {
      const u = clamp((ever.p - i) / 2.2, 0, 1); if (u <= 0) break;
      const x = ox + (i % cols + .5) * cell, y = oy + (Math.floor(i / cols) + .5) * cell, rr = cell * .36 * backOut(u) * (1 + .05 * Math.sin(T * 2 + i));
      c.fillStyle = ECOL[DOTERA[i]]; c.beginPath(); c.arc(x, y, rr, 0, 6.3); c.fill();
      c.fillStyle = 'rgba(255,255,255,.28)'; c.beginPath(); c.arc(x - rr * .3, y - rr * .3, rr * .28, 0, 6.3); c.fill();
      if (done && i >= NDOT - NLIVE) { const pu = .5 + .5 * Math.sin(T * 3 - i * .5); c.strokeStyle = `rgba(255,255,255,${.55 + .45 * pu})`; c.lineWidth = 2; c.beginPath(); c.arc(x, y, cell * (.43 + .03 * pu), 0, 6.3); c.stroke(); }
      if (done && mine > 0 && i >= NDOT - mine) { const fr = clamp(i + 1 - (NDOT - mine), 0, 1); c.strokeStyle = '#fde047'; c.lineWidth = 3; c.beginPath(); c.arc(x, y, cell * .27, -Math.PI / 2, -Math.PI / 2 + 6.283 * fr); c.stroke(); }
    }
    const ce = DOTERA[Math.min(NDOT - 1, Math.floor(ever.p))];
    const cap = !done ? PRB[ce][0] + '：合計 約' + jpn(Math.round(PRB[ce][2] / 1e8) * 1e8) + '人' : narrow ? '白いわく＝2022年に生きていた人（' + NLIVE + 'こ分）' : '白いわく ＝ 2022年に生きていた人（約' + jpn(Math.round(POP / 1e8) * 1e8) + '人・' + NLIVE + 'こ分）';
    pill(c, W, H, cap, W / 2, H - 22, 'c', '#fff', narrow ? 11.5 : 13, done ? 'rgba(30,64,175,.9)' : 'rgba(15,23,42,.85)');
    if (done && mine > 0) pill(c, W, H, narrow ? '黄色の線＝あなたが生まれてから生まれた人' : '黄色の線 ＝ あなたが生まれてから生まれた人', narrow ? W / 2 : W - 10, narrow ? H - 50 : 20, narrow ? 'c' : 'r', '#422006', narrow ? 11 : 12, 'rgba(253,224,71,.95)');
  }

  // ---------- 数字のカウントアップ ----------
  const TW = {};
  function tw(id, target, fmt) { const o = TW[id] || (TW[id] = { cur: 0, el: $(id), txt: null }); o.target = target; if (fmt) o.fmt = fmt; }
  function stepTw(dt, snap) {
    for (const k in TW) { const o = TW[k]; if (o.target == null) { if (o.txt !== '—') { o.el.textContent = '—'; o.txt = '—'; } o.cur = 0; continue; }
      const df = o.target - o.cur; if (snap || Math.abs(df) < Math.max(.6, Math.abs(o.target) * 1e-7)) o.cur = o.target; else o.cur += df * (1 - Math.exp(-dt * 5.5));
      const s = o.fmt(o.cur); if (s !== o.txt) { o.el.textContent = s; o.txt = s; } }
  }
  const set = (id, s) => { const el = $(id); if (el.textContent !== s) el.textContent = s; };

  // ---------- 画面の文字 ----------
  function liveRes() { const t = today(); return calc(birthStr(), iso(t.y, t.m, t.d), t.f); }
  function yearNote(y) {
    let s = '📅 ' + y + '年：世界で約' + jpn(Wy(y)) + '人、日本で' + nf(Jy(y)) + '人が生まれました。';
    if (y > WY1) s = '📅 ' + y + '年：世界は、2024年より後のたしかめられた数字がまだないので、2023年の値（約' + jpn(Wy(y)) + '人）のままにしています。' + (y > JY1 ? '日本も、まだ発表されていないので2025年の値（' + nf(Jy(y)) + '人）のままです。' : '日本は' + nf(Jy(y)) + '人（確定数）' + (y === JY1 ? 'で、いま発表されている中でいちばん新しい数字です。' : 'です。'));
    else if (y >= 1950 && y <= 1952) s += '第1次ベビーブーム（1947〜1949年）のすぐ後で、日本では1年に200万人以上が生まれていました。';
    else if (y === 1966) s += '日本は「ひのえうま」の年で、前の年より約' + jpnA(Math.round((Jy(1965) - Jy(1966)) / 1e4) * 1e4) + '人少なくなりました。';
    else if (y === 1967) s += 'ひのえうまの次の年で、日本の出生数はもとにもどりました。';
    else if (y >= 1971 && y <= 1974) s += '日本は第2次ベビーブーム（1971〜1974年）です。第1次ベビーブームで生まれた人たちが、親になった時期です。';
    else if (y === WPEAK) s += '国連の推定で、世界の出生数がいちばん多かった年です。';
    else if (y === JUNDER) s += '日本の出生数が、はじめて100万人を下回った年です。';
    return s;
  }
  function ui() {
    set('ukPlay', st.paused ? '▶ 再生' : '⏸ 一時停止');
    document.querySelectorAll('#ukSpeed button[data-s]').forEach(b => b.classList.toggle('on', +b.dataset.s === st.speed));
    set('ukSec', '約' + RATE.toFixed(1) + '人'); set('ukMin', '約' + nf(RATE * 60) + '人'); set('ukMinS', '1時間に 約' + jpnA(RATE * 3600) + '人');
    set('ukDay', '約' + jpnA(W_NOW / 365) + '人'); set('ukDayS', '国立競技場（' + nf(STAD) + '席）約' + (W_NOW / 365 / STAD).toFixed(1) + 'こ分');
    set('ukJp', '約' + Math.round(J_GAP) + '秒に1人'); set('ukJpS', '1日に 約' + nf(J_NOW / 365) + '人（' + JY1 + '年）');
    set('ukLiveNote', '🌍 光の色は、生まれた地域です。' + WY1 + '年に世界で生まれた約' + jpn(W_NOW) + '人のうち、' + REG.slice(0, 3).map(r => r.n + 'が約' + Math.round(r.now / SUMR * 100) + '%').join('、') + '。地球のうらがわで灯った光は見えません。指やマウスで地球を回せます。数字は' + WY1 + '年の値です（そのあとの年は、たしかめられた数字がまだありません）。');
    const r = liveRes(); crowd.res = r;
    set('ukErr', !r.ok && r.reason === 'future' ? 'まだ来ていない日です。今日より前の日をえらんでください。' : '');
    if (r.ok) {
      const head = r.yearOnly ? r.year + '年（7月1日生まれとして）から今日までに' : bdLabel(r) + 'から今日までに';
      set('ukWl', head + ' 世界で生まれた人'); set('ukJl', head + ' 日本で生まれた人');
      tw('ukW', r.worldRaw, v => nf(Math.floor(v)) + '人'); tw('ukJ', r.japanRaw, v => nf(Math.floor(v)) + '人');
      set('ukWs', '約' + jpnA(r.world) + '人' + (r.worldHeld ? '（2024年からは2023年の値で計算）' : '')); set('ukJs', '約' + jpnA(r.japan) + '人' + (r.japanHeld ? '（2026年からは2025年の値で計算）' : ''));
      tw('ukSyW', r.worldYear, v => '約' + jpn(Math.round(v / 1e4) * 1e4) + '人'); set('ukSyWs', r.year + '年' + (r.birthYearWorldHeld ? '（2023年の値）' : '') + '・国連の推定');
      tw('ukSyJ', r.japanYear, v => nf(Math.round(v)) + '人'); set('ukSyJs', r.year + '年' + (r.birthYearJapanHeld ? '（2025年の値）' : '') + '・国立競技場 約' + r.stadiumsJapanYear.toFixed(1) + 'こ分');
      tw('ukSdW', r.sameDayWorld, v => '約' + jpnA(Math.round(v)) + '人'); set('ukSdWs', '1年の数 ÷ ' + diy(r.year) + '日');
      tw('ukSdJ', r.sameDayJapan, v => '約' + nf(Math.round(v)) + '人'); set('ukSdJs', '35人のクラスなら 約' + nf(r.sameDayJapan / 35) + 'クラス分');
      let note = '🎂 ' + r.year + '年に日本で生まれた人は' + nf(r.japanYear) + '人。世界では約' + jpn(r.worldYear) + '人で、日本の約' + nf(r.worldYear / r.japanYear) + '倍です。';
      if (r.gakunenJapan != null) note += '同じ学年（' + r.gakunenYear + '年4月2日〜' + (r.gakunenYear + 1) + '年4月1日生まれ）は、日本で約' + jpnA(Math.round(r.gakunenJapan / 1000) * 1000) + '人（めやす）。';
      if (r.yearOnly) note += '月と日も入れると、もっとくわしく数えられます。';
      set('ukBnote', note);
      set('ukE3', '約' + (r.everPct < .1 ? r.everPct.toFixed(2) : r.everPct.toFixed(1)) + '%'); set('ukE3s', '約' + jpnA(r.world) + '人 ÷ 約1170億人（●' + (r.worldRaw / 1e9).toFixed(1) + 'こ分）');
    } else {
      ['ukW', 'ukJ', 'ukSyW', 'ukSyJ', 'ukSdW', 'ukSdJ'].forEach(id => tw(id, null, null));
      ['ukWs', 'ukJs', 'ukSyWs', 'ukSyJs', 'ukSdWs', 'ukSdJs', 'ukE3s'].forEach(id => set(id, '')); set('ukBnote', '生まれた年・月・日をえらんでください。'); set('ukE3', '—');
    }
    const y = st.yr, w = Wy(y), j = Jy(y);
    set('ukYv', y + '年'); set('ukCy1', '世界（' + y + '年）'); set('ukCy2', '日本（' + y + '年）');
    tw('ukCw', w, v => '約' + jpn(Math.round(v / 1e4) * 1e4) + '人'); set('ukCws', y > WY1 ? '2023年の値のまま' : y === WPEAK ? 'いちばん多かった年' : '国連の推定');
    tw('ukCj', j, v => nf(Math.round(v)) + '人'); set('ukCjs', y > JY1 ? '2025年の値のまま' : y <= 1972 ? '確定数（沖縄県をふくまない）' : '確定数');
    tw('ukCs', w / diy(y) / 86400 * 100, v => '約' + (v / 100).toFixed(2) + '人'); set('ukCss', '1日に 約' + jpnA(w / diy(y)) + '人');
    tw('ukCp', j / w * 1e4, v => '約' + (v / 100).toFixed(2) + '%'); set('ukCps', '約' + nf(w / j) + '人に1人');
    set('ukYnote', yearNote(y));
    set('ukAuto', st.auto ? '⏸ 止める' : '▶ 1950年から自動で進める');
    const rg = $('ukRegs'), html = REG.map(R => `<span><i style="background:${R.c}"></i>${R.n} ${(share(R, y) * 100).toFixed(1)}%</span>`).join('');
    if (rg.dataset.h !== html) { rg.innerHTML = html; rg.dataset.h = html; }
    set('ukE1', '約' + jpn(Math.round(EVER / 1e8) * 1e8) + '人'); set('ukE2', '約' + LIVEPCT + '%'); set('ukE2s', '約' + jpn(Math.round(POP / 1e6) * 1e6) + '人');
  }

  // ---------- 進める・かく ----------
  function simUi(dt) {
    T += dt;
    if (st.auto) { st.yrF += dt * 5; if (st.yrF >= YMAX) { st.yrF = YMAX; st.auto = false; dirty = true; } setYear(Math.floor(st.yrF)); }
    if (toastUntil >= 0 && T > toastUntil) { toastUntil = -1; $('ukToast').classList.remove('show'); }
  }
  let sec = -1;
  function drawAll(force, dt) {
    if (force || onScreen(gcv)) drawGlobe();
    if (force || onScreen(ccv)) drawCrowd(dt);
    if (force || onScreen(hcv)) drawChart(dt);
    if (force || onScreen(ecv)) drawEver(dt);
    const s = Math.floor(Date.now() / 1000); if (s !== sec) { sec = s; dirty = true; }
    if (dirty) { ui(); dirty = false; }
    stepTw(dt, force === 'snap');
  }
  let tPrev = performance.now();
  function loop(now) { const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now; if (!st.paused) simLive(dt); simUi(dt); drawAll(false, dt); requestAnimationFrame(loop); }

  // ---------- 操作 ----------
  const ySel = $('ukY'), mSel = $('ukM'), dSel = $('ukD');
  { const ty = new Date().getFullYear(); let h = ''; for (let y = ty; y >= WY0; y--) h += `<option value="${y}">${y}年</option>`; ySel.innerHTML = h; ySel.value = st.by;
    h = '<option value="0">－</option>'; for (let m = 1; m <= 12; m++) h += `<option value="${m}">${m}月</option>`; mSel.innerHTML = h; }
  function fillDays() { const n = st.bm ? dim(st.by, st.bm) : 31; let h = '<option value="0">－</option>'; for (let d = 1; d <= n; d++) h += `<option value="${d}">${d}日</option>`; dSel.innerHTML = h; if (st.bd > n) st.bd = n; dSel.value = st.bm ? st.bd : 0; dSel.disabled = !st.bm; }
  function setBirth(y, m, d, quiet) {
    st.by = clamp(Math.round(+y) || st.by, WY0, new Date().getFullYear()); st.bm = clamp(Math.round(+m) || 0, 0, 12); st.bd = st.bm ? clamp(Math.round(+d) || 1, 1, 31) : 0;
    ySel.value = st.by; mSel.value = st.bm; fillDays(); dirty = true; ui(); dirty = false; if (!quiet) celebrate();
  }
  ySel.addEventListener('change', () => setBirth(ySel.value, st.bm, st.bd));
  mSel.addEventListener('change', () => setBirth(st.by, mSel.value, st.bd || 1));
  dSel.addEventListener('change', () => setBirth(st.by, st.bm, dSel.value));
  $('ukGo').addEventListener('click', () => { setBirth(st.by, st.bm, st.bd); try { ccv.scrollIntoView({ behavior: 'smooth', block: 'center' }); } catch (_) {} });
  $('ukPlay').addEventListener('click', () => { st.paused = !st.paused; tPrev = performance.now(); dirty = true; });
  $('ukSpeed').addEventListener('click', e => { const b = e.target.closest('button[data-s]'); if (b) { st.speed = +b.dataset.s; st.paused = false; dirty = true; } });
  $('ukReset').addEventListener('click', () => { resetLive(); toast('0から数えなおします', 1.6); });
  $('ukYr').max = YMAX; $('ukYr').value = st.yr;
  $('ukYr').addEventListener('input', e => { st.auto = false; setYear(+e.target.value); dirty = true; });
  $('ukAuto').addEventListener('click', () => { if (st.auto) st.auto = false; else { st.auto = true; st.yrF = WY0; setYear(WY0); } dirty = true; });
  $('ukMine').addEventListener('click', () => { st.auto = false; setYear(st.by); dirty = true; });
  $('ukAgain').addEventListener('click', () => { ever.p = 0; });
  $('ukFs').addEventListener('click', () => {
    const el = $('ukStage');
    if (document.fullscreenElement) document.exitFullscreen && document.exitFullscreen();
    else if (el.requestFullscreen) el.requestFullscreen().catch(() => {});
    else if (el.webkitRequestFullscreen) el.webkitRequestFullscreen();
  });
  document.addEventListener('fullscreenchange', () => { $('ukFs').textContent = document.fullscreenElement ? '✕ もどる' : '⛶ 全画面'; });
  $('ukEras').innerHTML = PRB.map((p, i) => `<span><i style="background:${ECOL[i]}"></i>${p[0]} 約${jpnA(Math.round(p[1] / 1e7) * 1e7)}人</span>`).join('');

  // ---------- シェア（生年月日は入れない） ----------
  function shareText() { return `👶いま世界では、1秒に約${RATE.toFixed(1)}人、1日に約${jpnA(W_NOW / 365)}人の赤ちゃんが生まれています。このページを見ているあいだに${nf(live.n)}人！ 自分が生まれてから世界で何人生まれたかも数えられます🌍`; }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); toast('コピーしました', 1.6); } catch (e) { toast('コピーできませんでした', 1.6); } });

  // ---------- はじめる ----------
  resetLive(); fillDays(); ui(); celebrate(); drawAll(true, 0);
  requestAnimationFrame(loop);
  window.__t = {
    step(s) { const n = Math.max(1, Math.round(s * 60)), dt = s / n; for (let i = 0; i < n; i++) { if (!st.paused) simLive(dt); simUi(dt); crowd.t += dt; crowd.kick = Math.max(0, crowd.kick - dt * 2.2); stepConf(dt, ccv.clientHeight || 400); stepBars(dt); ever.p = Math.min(NDOT + 40, ever.p + dt * 24); } dirty = true; drawAll('snap', 0); },
    set(o) {
      o = o || {};
      if (o.today !== undefined) { const p = o.today ? parse(o.today) : null; st.today = p && p.m ? p : null; }
      if (o.birth != null) { const p = parse(o.birth); if (p) setBirth(p.y, p.m, p.d, o.celebrate === false); }
      if (o.year != null) { st.auto = false; setYear(+o.year); }
      if (o.speed != null && [1, 10, 60].indexOf(+o.speed) >= 0) st.speed = +o.speed;
      if (o.paused != null) st.paused = !!o.paused;
      if (o.auto === true) { st.auto = true; st.yrF = WY0; setYear(WY0); } else if (o.auto === false) st.auto = false;
      if (o.rot != null) st.rot = +o.rot;
      if (o.reset) resetLive();
      if (o.everAgain) ever.p = 0;
      dirty = true; drawAll('snap', 0);
    },
    get s() {
      return { paused: st.paused, speed: st.speed, rot: st.rot, T, live: { t: live.t, n: live.n, japan: live.jp, regions: Object.assign({}, live.reg) }, lights: LIGHTS.length, embers: EMB.length, land: LAND.length,
        birth: birthStr(), year: st.yr, auto: st.auto, yearMax: YMAX, confetti: CONF.length, everDots: Math.min(NDOT, Math.floor(ever.p)), toast: toastUntil >= 0 ? $('ukToast').textContent : '',
        perSec: RATE, perMin: RATE * 60, perDay: W_NOW / 365, japanGapSec: J_GAP, res: crowd.res, share: shareText() };
    },
    calc,
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def data_json():
    return json.dumps(dict(wy0=W_Y0, wy1=W_Y1, jy0=J_Y0, jy1=J_Y1, w=W_K, j=J_N, reg=[dict(k=k, n=n, c=c, v=v) for k, n, c, v in REG],
                           prb=[[a, b, c] for a, b, c in PRB], ever=EVER, pop=POP2022, livePct=LIVE_PCT, stadium=STADIUM), ensure_ascii=False, separators=(",", ":"))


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
    <p class="uk-note" style="font-weight:400">{esc(NOTE)}</p>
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

<script>{JS.replace("__DATA__", data_json())}</script>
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
    for b_, r_ in (("2015-04-10", "2026-12-09"), ("2000-01-01", "2026-12-09"), ("2015-01-01", "2026-01-01")):
        c = calc(b_, r_)
        print(f"  calc({b_}, {r_}): {c['days']:,}日 世界 {c['world']:,}人 日本 {c['japan']:,}人")
    print(f"  世界 {W_Y1}年 {W_NOW:,}人 → 1日 {W_DAY:,.0f} / 1分 {W_MIN:.1f} / 1秒 {W_SEC:.3f}　日本 {J_Y1}年 {J_NOW:,}人 → 1日 {J_DAY:,.0f}・{J_GAP:.1f}秒に1人")
