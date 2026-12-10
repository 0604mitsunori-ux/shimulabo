# -*- coding: utf-8 -*-
"""太陽系シミュレーター（sims/solar-system/）を作り直す生成スクリプト。単独で動く。
  python scripts/gen_solar_system.py
・URL・slug・フォルダ名は前のまま。view3d.js と solar-system-1/2.png/.svg はさわらない（3D表示は window.__solar をそのまま使う）。
・惑星の位置は JPL「Approximate Positions of the Planets」の軌道要素（Table 1＝1800〜2050年、Table 2a/2b＝それ以外）で計算。
・惑星の数字は NASA Planetary Fact Sheet（2026年11月13日更新版）。
・下の HORIZONS は検算用（JPL Horizons の太陽中心・J2000黄道の黄経）。実行すると差を表示し、記事にも最大の差を書きこむ。
"""
import datetime, html as H, io, json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "solar-system"
NAME = "太陽系シミュレーター"
CAT = "あそぶ・実験"
TITLE = "太陽系シミュレーター｜惑星の公転を眺める無料シミュレーター（今日の惑星の位置・本当の縮尺・火星の逆行）｜シミュラボ"
DESC = ("水星から海王星まで8つの惑星が、それぞれの速さで太陽のまわりを回る様子を眺められる無料シミュレーター。スピードも変えられます。"
        "今日の惑星の位置からはじまり、日付を進めたり、距離と大きさを本当の比にしたり、火星の逆行・光がとどく時間・惑星がならぶ日を自分でたしかめられます。3D表示つき。")
OG_T = "太陽系シミュレーター｜惑星の公転を眺める"
OG_D = "8惑星がそれぞれの速さで公転。スピード調整も。今日の惑星の位置・本当の縮尺・火星の逆行・光がとどく時間も見られます。"
LEAD = ("水星はせかせか、海王星はゆったり。8つの惑星が、それぞれの速さで太陽を回ります。内側ほど速い——その理由も体感できます。"
        "今日の惑星の並びからはじまるので、日付を進めたり、きょりや大きさを「本当の比」にしたりして、太陽系のしくみをたしかめましょう。")

# ---------- 定数（出典は REFS） ----------
AU_KM = 149597870.7     # 1天文単位 km（国際天文学連合 2012年の定義）
C_KMS = 299792.458      # 光の速さ km/s（定義値）
SUN_D = 1392700.0       # 太陽の直径 km（NASA Sun Fact Sheet: 半径 695,700 km）
SUN_T = 5772            # 太陽の表面温度（有効温度）K（NASA Sun Fact Sheet）
FS_DATE = "2026年11月13日"   # NASA Planetary Fact Sheet の最終更新日（衛星の数の「◯時点」）
J2000 = 2451545.0

# key, 名前, 直径km, 重力m/s², 自転周期h（−は逆向き）, 太陽からのきょり 10^6km, 公転周期 日, 公転の速さ km/s, 衛星の数, 平均温度℃, 種類
#   … ここまで NASA Planetary Fact Sheet の数字そのまま
# 色, 見やすい表示の半径px（このページの設定）, [前のページの 軌道半径px, 点の大きさ, 色, 周期（年）] ＝ 3D表示（view3d.js）が使う値。変えない
PLANETS = [
    ("mercury", "水星", 4879, 3.7, 1407.6, 57.9, 88.0, 47.4, 0, 167, "岩石の惑星（地球型）", "#b8b8b8", 3.0, [44, 2.6, "#b8b8b8", 0.24]),
    ("venus", "金星", 12104, 8.9, -5832.5, 108.2, 224.7, 35.0, 0, 464, "岩石の惑星（地球型）", "#e8c98a", 4.6, [66, 4.2, "#e0a060", 0.62]),
    ("earth", "地球", 12756, 9.8, 23.9, 149.6, 365.2, 29.8, 1, 15, "岩石の惑星（地球型）", "#4a90e2", 4.8, [88, 4.6, "#4a90e2", 1]),
    ("mars", "火星", 6792, 3.7, 24.6, 228.0, 687.0, 24.1, 2, -65, "岩石の惑星（地球型）", "#e0563a", 3.8, [110, 3.6, "#e0563a", 1.88]),
    ("jupiter", "木星", 142984, 23.1, 9.9, 778.5, 4331, 13.1, 95, -110, "ガスの大きな惑星（木星型）", "#d9a066", 10.0, [150, 9, "#d9a066", 11.9]),
    ("saturn", "土星", 120536, 9.0, 10.7, 1432.0, 10747, 9.7, 274, -140, "ガスの大きな惑星（木星型）", "#e6c98a", 8.4, [195, 7.5, "#e6c98a", 29.5]),
    ("uranus", "天王星", 51118, 8.7, -17.2, 2867.0, 30589, 6.8, 28, -195, "氷の大きな惑星（木星型のなかま）", "#9ad0e6", 6.4, [230, 6, "#9ad0e6", 84]),
    ("neptune", "海王星", 49528, 11.0, 16.1, 4515.0, 59800, 5.4, 16, -200, "氷の大きな惑星（木星型のなかま）", "#5a7de0", 6.2, [260, 6, "#5a7de0", 165]),
]
G_EARTH = 9.8
P_EARTH = 365.2

# JPL Approximate Positions of the Planets（https://ssd.jpl.nasa.gov/planets/approx_pos.html）
# [a(au), e, I(度), L(度), 近日点黄経(度), 昇交点黄経(度),  それぞれの100年あたりの変化]
E1 = [  # Table 1：1800〜2050年
    [0.38709927, 0.20563593, 7.00497902, 252.25032350, 77.45779628, 48.33076593, 0.00000037, 0.00001906, -0.00594749, 149472.67411175, 0.16047689, -0.12534081],
    [0.72333566, 0.00677672, 3.39467605, 181.97909950, 131.60246718, 76.67984255, 0.00000390, -0.00004107, -0.00078890, 58517.81538729, 0.00268329, -0.27769418],
    [1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193, 0.0, 0.00000562, -0.00004392, -0.01294668, 35999.37244981, 0.32327364, 0.0],
    [1.52371034, 0.09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891, 0.00001847, 0.00007882, -0.00813131, 19140.30268499, 0.44441088, -0.29257343],
    [5.20288700, 0.04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909, -0.00011607, -0.00013253, -0.00183714, 3034.74612775, 0.21252668, 0.20469106],
    [9.53667594, 0.05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448, -0.00125060, -0.00050991, 0.00193609, 1222.49362201, -0.41897216, -0.28867794],
    [19.18916464, 0.04725744, 0.77263783, 313.23810451, 170.95427630, 74.01692503, -0.00196176, -0.00004397, -0.00242939, 428.48202785, 0.40805281, 0.04240589],
    [30.06992276, 0.00859048, 1.77004347, -55.12002969, 44.96476227, 131.78422574, 0.00026291, 0.00005105, 0.00035372, 218.45945325, -0.32241464, -0.00508664],
]
E2 = [  # Table 2a：紀元前3000年〜西暦3000年
    [0.38709843, 0.20563661, 7.00559432, 252.25166724, 77.45771895, 48.33961819, 0.00000000, 0.00002123, -0.00590158, 149472.67486623, 0.15940013, -0.12214182],
    [0.72332102, 0.00676399, 3.39777545, 181.97970850, 131.76755713, 76.67261496, -0.00000026, -0.00005107, 0.00043494, 58517.81560260, 0.05679648, -0.27274174],
    [1.00000018, 0.01673163, -0.00054346, 100.46691572, 102.93005885, -5.11260389, -0.00000003, -0.00003661, -0.01337178, 35999.37306329, 0.31795260, -0.24123856],
    [1.52371243, 0.09336511, 1.85181869, -4.56813164, -23.91744784, 49.71320984, 0.00000097, 0.00009149, -0.00724757, 19140.29934243, 0.45223625, -0.26852431],
    [5.20248019, 0.04853590, 1.29861416, 34.33479152, 14.27495244, 100.29282654, -0.00002864, 0.00018026, -0.00322699, 3034.90371757, 0.18199196, 0.13024619],
    [9.54149883, 0.05550825, 2.49424102, 50.07571329, 92.86136063, 113.63998702, -0.00003065, -0.00032044, 0.00451969, 1222.11494724, 0.54179478, -0.25015002],
    [19.18797948, 0.04685740, 0.77298127, 314.20276625, 172.43404441, 73.96250215, -0.00020455, -0.00001550, -0.00180155, 428.49512595, 0.09266985, 0.05739699],
    [30.06952752, 0.00895439, 1.77005520, 304.22289287, 46.68158724, 131.78635853, 0.00006447, 0.00000818, 0.00022400, 218.46515314, 0.01009938, -0.00606302],
]
X2 = [None, None, None, None,  # Table 2b：木星〜海王星の平均近点角に足す項 [b, c, s, f]
      [-0.00012452, 0.06064060, -0.35635438, 38.35125000], [0.00025899, -0.13434469, 0.87320147, 38.35125000],
      [0.00058331, -0.97731848, 0.17689245, 7.67025000], [-0.00041348, 0.68346318, -0.10162547, 7.67025000]]

# 検算用：JPL Horizons（2026-12-09 に取得。太陽中心・J2000黄道の黄経［度］。地球は地球の中心、火星〜海王星は惑星系の重心）
HORIZONS = {
    "1700-01-01T00:00": [28.6783, 312.4657, 104.9040, 172.3996, 284.5073, 337.2359, 103.0073, 8.8749],
    "1900-06-15T00:00": [159.7104, 250.0099, 264.7993, 30.2351, 248.8185, 272.8650, 252.0279, 88.0885],
    "2000-01-01T12:00": [253.7776, 182.5974, 100.3728, 359.4427, 36.2921, 45.7203, 316.4174, 303.9278],
    "2026-12-09T00:00": [213.2549, 104.1363, 76.5311, 118.1103, 136.6073, 13.1642, 63.4414, 3.0651],
    "2049-03-01T00:00": [283.9292, 150.8603, 160.1395, 55.6111, 91.5828, 289.2347, 163.1788, 52.4180],
    "2500-01-01T00:00": [246.6643, 84.8875, 93.5167, 287.0755, 94.1901, 34.9903, 300.5208, 315.9365],
    "2900-01-01T00:00": [183.5155, 152.1322, 87.8402, 172.2655, 345.0724, 251.3735, 213.8437, 111.5583],
}
# 国立天文台 暦計算室「天象」2027年（日本時間 UT+9）：火星の留 1/12 01:10・衝 2/20 00:51・留 4/3 02:33
#   ※国立天文台の留は赤経の向きが変わる時刻。このページは黄経で決めているので、留は1日あまり早くなる。
#   ※JPL Horizons の見かけの黄経（1日きざみ）では、向きが変わるのは 1/10〜1/11 と 4/1〜4/2（世界時）＝このページの計算と同じ日。
NAOJ_MARS_2027 = ("2027年1月12日", "2027年2月20日", "2027年4月3日")

# ---------- このページで決めた表示上の設定（めやす） ----------
VIEW_AU = {"all": 31.5, "jup": 5.9, "mars": 1.9}   # 「本当の比」のとき、画面のはしまでのきょり（au）
SUN_EASY = 15.0          # 見やすい表示の太陽の半径 px
SUN_REALSIZE = 30.0      # きょりは見やすく・大きさだけ本当の比のときの太陽の半径 px
BELT_N = 520             # 小惑星帯の点の数
BELT_RANGE = (2.1, 3.3)  # 小惑星帯のはんい au（メインベルトのめやす）
BELT_GAPS = (2.50, 2.82, 2.96)   # すき間（カークウッドの空隙）の場所 au（めやす）
LIGHT_RATES = [60, 600, 1800]    # 光のアニメ：1秒で進める時間（秒）


def norm360(d): return d % 360.0
def norm180(d): return (d + 180.0) % 360.0 - 180.0


def helio(i, jd):
    """太陽から見た惑星の位置（J2000黄道座標, au）。JS と同じ計算。"""
    T = (jd - J2000) / 36525.0
    in1 = -2.0 <= T <= 0.5
    el = (E1 if in1 else E2)[i]
    a, e, I, L, wb, Om = (el[k] + el[k + 6] * T for k in range(6))
    M = L - wb
    if not in1 and X2[i]:
        b, c, s, f = X2[i]
        M += b * T * T + c * math.cos(math.radians(f * T)) + s * math.sin(math.radians(f * T))
    M = math.radians(norm180(M)); E = M + e * math.sin(M)
    for _ in range(8): E -= (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
    xp, yp = a * (math.cos(E) - e), a * math.sqrt(1 - e * e) * math.sin(E)
    w, O, I = math.radians(wb - Om), math.radians(Om), math.radians(I)
    cw, sw, cO, sO, cI, sI = math.cos(w), math.sin(w), math.cos(O), math.sin(O), math.cos(I), math.sin(I)
    x = (cw * cO - sw * sO * cI) * xp + (-sw * cO - cw * sO * cI) * yp
    y = (cw * sO + sw * cO * cI) * xp + (-sw * sO + cw * cO * cI) * yp
    z = sw * sI * xp + cw * sI * yp
    return x, y, z


def hlon(i, jd): x, y, _z = helio(i, jd); return norm360(math.degrees(math.atan2(y, x)))
def glon(i, jd):
    e, p = helio(2, jd), helio(i, jd); return norm360(math.degrees(math.atan2(p[1] - e[1], p[0] - e[0])))
def jd_of(iso):
    t = datetime.datetime.strptime(iso, "%Y-%m-%dT%H:%M")
    return (t - datetime.datetime(2000, 1, 1, 12)).total_seconds() / 86400.0 + J2000
def jst(jd):
    t = datetime.datetime(2000, 1, 1, 12) + datetime.timedelta(days=jd - J2000, hours=9)
    return f"{t.year}年{t.month}月{t.day}日"
def bisect(f, a, b):
    fa = f(a)
    for _ in range(50):
        m = (a + b) / 2; fm = f(m)
        if (fm > 0) == (fa > 0): a, fa = m, fm
        else: b = m
    return (a + b) / 2
def mars_retro(jd0):
    """jd0 よりあとの最初の火星の衝と、その前後の留（黄経の向きが変わる日）"""
    f = lambda j: norm180(hlon(3, j) - hlon(2, j))
    j = jd0
    while not (f(j) > 0 >= f(j + 4) and abs(f(j)) < 90): j += 4
    opp = bisect(f, j, j + 4)
    d = lambda j: norm180(glon(3, j + .25) - glon(3, j - .25))
    a = opp
    while d(a) < 0: a -= 1
    b = opp
    while d(b) < 0: b += 1
    return bisect(d, a, a + 1), opp, bisect(d, b - 1, b)


# ---------- 検算 ----------
CHECK = {}
for iso, ref in HORIZONS.items():
    CHECK[iso] = [norm180(hlon(i, jd_of(iso)) - ref[i]) for i in range(8)]
IN_KEYS = [k for k in HORIZONS if 1800 <= int(k[:4]) <= 2050]
ERR_IN = max(abs(v) for k in IN_KEYS for v in CHECK[k])
ERR_OUT = max(abs(v) for k in HORIZONS if k not in IN_KEYS for v in CHECK[k])
ERR_TODAY = max(abs(v) for v in CHECK["2026-12-09T00:00"])
R27 = mars_retro(jd_of("2026-06-01T00:00"))
R27_TXT = [jst(v) for v in R27]
A_AU = [e[0] for e in E1]
P_YR = [p[6] / 365.25 for p in PLANETS]
KEP = [(A_AU[i] ** 3, P_YR[i] ** 2) for i in range(8)]
KEP_MAX = max(abs(t2 / a3 - 1) for a3, t2 in KEP) * 100
LIGHT_S = [p[5] * 1e6 / C_KMS for p in PLANETS]
SYN_MARS = 1 / (1 / PLANETS[2][6] - 1 / PLANETS[3][6])


def f_light(s):
    s = round(s)
    if s < 3600: return f"{s // 60}分{s % 60}秒"
    return f"{s // 3600}時間{s % 3600 // 60}分"
def f_rot(h):
    t = f"{abs(h):g}時間" if abs(h) < 48 else f"{abs(h) / 24:.1f}日"
    return t + ("（逆向き）" if h < 0 else "")
def f_per(d): return f"{d:g}日" if d < 1000 else f"{d / 365.25:.1f}年（{d:,.0f}日）"
def f_oku(mkm): return f"{mkm / 100:.2f}億km"


DATA = {
    "AU_KM": AU_KM, "C": C_KMS, "sunD": SUN_D, "sunT": SUN_T, "fsDate": FS_DATE, "gE": G_EARTH, "pE": P_EARTH,
    "E1": E1, "E2": E2, "X": X2, "view": VIEW_AU, "sunEasy": SUN_EASY, "sunReal": SUN_REALSIZE,
    "beltN": BELT_N, "beltRange": BELT_RANGE, "beltGaps": BELT_GAPS, "lightRates": LIGHT_RATES,
    "pl": [{"k": p[0], "n": p[1], "d": p[2], "g": p[3], "rot": p[4], "dist": p[5], "per": p[6], "v": p[7], "moons": p[8], "temp": p[9],
            "type": p[10], "col": p[11], "es": p[12], "a": A_AU[i], "er": p[13][0] / 272.0} for i, p in enumerate(PLANETS)],
    "P3D": [p[13] for p in PLANETS],
}


def planet_table():
    rows = "".join(
        f"<tr><td>{p[1]}</td><td>{p[2]:,}km<br><small>地球の{p[2] / 12756:.2f}倍</small></td><td>{f_oku(p[5])}<br><small>{A_AU[i]:.2f}天文単位</small></td>"
        f"<td>{f_per(p[6])}</td><td>{f_rot(p[4])}</td><td>{p[8]}</td><td>{f_light(LIGHT_S[i])}</td></tr>" for i, p in enumerate(PLANETS))
    return ('<div class="tbl-scroll"><table class="seo-table"><tr><th>惑星</th><th>直径</th><th>太陽からのきょり</th><th>公転周期（1周）</th><th>自転周期（1回転）</th>'
            f'<th>衛星の数</th><th>太陽の光がとどくまで</th></tr>{rows}</table></div>')


def kepler_table():
    rows = "".join(
        f"<tr><td>{p[1]}</td><td>{A_AU[i]:.2f}</td><td>{p[6]:g}日（{P_YR[i]:.2f}年）</td><td>{KEP[i][0]:,.3f}</td><td>{KEP[i][1]:,.3f}</td><td>{p[7]}km</td></tr>"
        for i, p in enumerate(PLANETS))
    return ('<div class="tbl-scroll"><table class="seo-table"><tr><th>惑星</th><th>距離（天文単位）</th><th>公転周期</th><th>きょりを3回かけた数</th>'
            f'<th>周期（年）を2回かけた数</th><th>公転の速さ（1秒に）</th></tr>{rows}</table></div>')


def check_table():
    def row(k):
        return f"<tr><td>{k[:10]}</td>" + "".join(f"<td>{v:+.2f}°</td>" for v in CHECK[k]) + "</tr>"
    return ('<div class="tbl-scroll"><table class="seo-table"><tr><th>日付（世界時）</th>' + "".join(f"<th>{p[1]}</th>" for p in PLANETS) + "</tr>"
            + "".join(row(k) for k in HORIZONS) + "</table></div>")


PM = {p[0]: p for p in PLANETS}
FAQ = [
    ("距離は正確？",
     "「見やすくつめて」の表示は、見やすさ優先で圧縮しています。周期の比は実際に近づけています。"
     "「距離を本当の比で」に切りかえると、太陽からのきょりが本物と同じ比になります。内側の4つの惑星が太陽のすぐ近くにかたまり、外側がとても広いことがわかります。"),
    ("データは送信されますか？", "いいえ。すべてブラウザ内で動きます。入力した年齢や体重も、どこにも送られません。"),
    ("内側ほど速いのはなぜ？",
     "太陽に近いほど重力が強いため、落ちずに回り続けるには速い速度が必要です。"
     f"水星は秒速約{PM['mercury'][7]:.0f}km、海王星は秒速約{PM['neptune'][7]}kmで公転しています。「競走」モードで、同じ場所からスタートさせてくらべられます。"),
    ("惑星が一直線に並ぶことはある？",
     "周期がバラバラなので、8惑星が完全に一直線になることは事実上ありません。「惑星直列」と呼ばれる現象も、空の一定範囲に集まる程度のものです。"
     "「ならぶ日」モードで、えらんだ惑星が太陽から見ていちばんせまい角度に集まる日を探せます。"),
    ("今日の惑星の位置は、どうやって計算していますか？ どのくらい正確ですか？",
     "アメリカのJPL（ジェット推進研究所）が公開している、かんたんな軌道要素（だ円の大きさ・つぶれぐあい・向きなど）から計算しています。"
     f"このページで、JPLのくわしい計算サービス（Horizons）の値とくらべたところ、太陽から見た向き（黄経）の差は、1800〜2050年の4つの日付で最大{ERR_IN:.2f}°、"
     f"それ以外の3つの日付（1700年・2500年・2900年）で最大{ERR_OUT:.2f}°でした。画面で見るには十分ですが、望遠鏡を向けるなどの正確な用途には使えません。"),
    ("火星の逆行とは何ですか？ 次はいつですか？",
     "火星は、ふだんは星座の中を西から東へ動いて見えます（順行）。ところが約2年2か月ごとに、しばらく東から西へもどるように見える時期があります。これが逆行です。"
     "火星が本当にもどるのではなく、内側を速く回る地球が、火星を追いこすために起こります。"
     f"このページの計算では、次の逆行は{R27_TXT[0]}ごろから{R27_TXT[2]}ごろまでです（国立天文台の計算では、留が{NAOJ_MARS_2027[0]}と{NAOJ_MARS_2027[2]}、衝が{NAOJ_MARS_2027[1]}。留の決め方がちがうので、1日ほどずれます）。"),
    ("太陽の光は、地球まで何分でとどきますか？",
     f"約8分20秒です（平均のきょり{PM['earth'][5]}×100万kmを、光の速さ 秒速{C_KMS:,.3f}kmでわると{LIGHT_S[2]:.0f}秒＝{f_light(LIGHT_S[2])}）。"
     f"いちばん遠い海王星までは約{f_light(LIGHT_S[7])}かかります。「光の速さ」モードで、光の玉が進むようすを見られます。"),
    ("ほかの惑星では、年齢や体重はどうなりますか？",
     "年齢は、その惑星が太陽を1周する時間を「1年」として数えなおしたものです。たとえば水星の1年は地球の88日なので、地球で10才の人は、水星では約41.5才になります。"
     "体重は、体そのものの量（質量）は変わりませんが、重力のちがいで体重計の目もりが変わります。火星では地球の約0.38倍、木星では約2.36倍です"
     "（木星などガスの惑星には、立てる地面はありません。雲の上のほうの、1気圧の高さでの重力でくらべています）。"),
    ("衛星の数は、いくつですか？",
     f"NASAの資料（Planetary Fact Sheet、{FS_DATE}更新）では、水星0・金星0・地球1・火星2・木星{PM['jupiter'][8]}・土星{PM['saturn'][8]}・天王星{PM['uranus'][8]}・海王星{PM['neptune'][8]}です。"
     "小さな衛星は今も新しく見つかっているので、数はこれからも変わります。資料によって数がちがうことがあります。"),
]

REL = [("taiyoukei-tsukuru", "🪐", "自分だけの太陽系を作ろう"), ("tsuki-michikake", "🌓", "月の満ち欠けの仕組みシミュレーター（月の形と見える時刻・方角）"),
       ("hoshi-ugoki", "✨", "星の1日・1年の動き（日周運動・年周運動・季節の星座）"), ("taiyou-ugoki", "☀️", "太陽の1日の動きと季節（透明半球・南中高度・昼の長さ）"),
       ("rika-ichimon-ittou", "📝", "中学理科 一問一答"), ("gesshoku-nisshoku", "🌘", "月食・日食シミュレーター（起こるしくみと、毎月は起きない理由）"),
       ("taiyou-made-iku", "🚀", "太陽まで行ってみる"), ("tsuki-kyori-3d", "🌕", "地球と月の本当の距離 3D"),
       ("gravity", "🌌", "重力シミュレーター"), ("lorenz", "🦋", "ローレンツ・アトラクタ"), ("pendulum-wave", "🎐", "振り子の波")]
for _s, _e, _t in REL:
    assert os.path.exists(os.path.join(ROOT, "sims", _s, "index.html")), _s

QUIZ = [
    ("問1　太陽に近い惑星と遠い惑星では、どちらが速く回る？",
     f"<b>近い惑星</b>。水星は1秒に約{PM['mercury'][7]}km、海王星は約{PM['neptune'][7]}km進みます。1周の時間も、水星は{PM['mercury'][6]:g}日、海王星は約{P_YR[7]:.0f}年です。"),
    ("問2　太陽の光が地球にとどくまでの時間は、およそどれくらい？",
     f"<b>約8分20秒</b>。いま見えている太陽は、約8分前に出た光です。海王星までは約{f_light(LIGHT_S[7])}かかります。"),
    ("問3　火星が、星座の中を逆向きに動いて見えることがあるのは、なぜ？",
     f"<b>内側を速く回る地球が、火星を追いこすから</b>。火星がもどっているのではありません。追いこしは約{SYN_MARS:.0f}日（約2年2か月）ごとに起こります。"),
    ("問4　太陽系の惑星を「地球型惑星」と「木星型惑星」に分けると、地球型惑星はどれ？",
     "<b>水星・金星・地球・火星</b>。小さくて、おもに岩石でできています。木星・土星・天王星・海王星は木星型惑星で、大きくて、おもに気体などでできています。"),
    ("問5　太陽の直径は、地球の直径のおよそ何倍？",
     f"<b>約109倍</b>（太陽 {SUN_D:,.0f}km ÷ 地球 {PM['earth'][2]:,}km ＝ {SUN_D / PM['earth'][2]:.0f}）。「大きさを本当の比で」にすると、ちがいがわかります。"),
]

PP_SCALE = 0.04 / (SUN_D * 1000)   # 太陽を直径4cmのピンポン玉にしたときの縮尺
ARTICLE = f"""
<h2>あそび方</h2>
<ol>
<li><b>ながめる</b>：開いたときは、今日の惑星の並びです。そのまま時間が進み、8つの惑星がそれぞれの速さで回ります。「スピード」で、1秒に進む時間を1時間〜10年に変えられます。</li>
<li><b>日付を動かす</b>：日付を入れたり、「＋1年」などのボタンをおすと、惑星がその日の位置に動きます（1600年〜2999年）。「今日」でもどります。</li>
<li><b>本当の比にする</b>：「きょり」と「大きさ」を、それぞれ「本当の比」に切りかえられます。両方を本当の比にすると、惑星も太陽も点になってしまいます。太陽系は、ほとんどが何もない空間です。</li>
<li><b>惑星をタップ</b>：直径・太陽からのきょり・公転周期・自転周期・衛星の数などのカードが出ます。年齢と体重を入れると、その惑星での年齢と体重計の目もりも出ます。</li>
<li><b>4つの発見</b>：画面の上のボタンで、「競走」「火星の逆行」「光の速さ」「ならぶ日」をためせます。</li>
</ol>

<h2>内側ほど速いのはなぜ？</h2>
<p>太陽に近い惑星ほど重力を強く受け、速く回らないと落ちてしまいます。だから水星の1年は88日、海王星は165年。このシミュレーターでは、惑星を本物の公転周期で回しています（距離は、はじめは見やすく圧縮しています）。</p>
<!-- rika-figs:start -->
<div class="rika-figs">
  <figure class="rika-fig" id="zu1">
    <a class="zoom" href="solar-system-1.png" target="_blank" rel="noopener"><img src="solar-system-1.svg" width="1200" height="675" loading="lazy" decoding="async" alt="太陽系の8つの惑星の大きさくらべの図。水星・金星・地球・火星・木星・土星・天王星・海王星を直径の比が正しくなるように並べ、地球の直径を1としたときの倍率（木星は約11.2倍）と直径（km）、太陽の直径が地球の約109倍であることを示す。"></a>
    <figcaption><b>図1</b>　惑星の大きさくらべ（地球＝1）。木星は地球の約11倍、太陽は約109倍。<span class="dl"><a href="solar-system-1.png" download>PNGで保存</a>・<a href="solar-system-1.svg" download>SVG</a></span></figcaption>
  </figure>
  <figure class="rika-fig" id="zu2">
    <a class="zoom" href="solar-system-2.png" target="_blank" rel="noopener"><img src="solar-system-2.svg" width="1200" height="675" loading="lazy" decoding="async" alt="太陽から8つの惑星までのきょりを同じ縮尺のものさしで示した図と、水星から火星までの拡大図、各惑星のきょり（天文単位・億km）と公転周期（水星88日〜海王星165年）の早見表。"></a>
    <figcaption><b>図2</b>　太陽からのきょりと公転周期。内側の4つは太陽の近くにかたまり、遠い惑星ほど1周に時間がかかる。<span class="dl"><a href="solar-system-2.png" download>PNGで保存</a>・<a href="solar-system-2.svg" download>SVG</a></span></figcaption>
  </figure>
  <p class="fig-note">図はタップすると大きく表示されます。資料やSNSに使うときは、出典「シミュラボ」とページのURLを添えてください。</p>
</div>
<!-- rika-figs:end -->

<h2>8つの惑星の数字</h2>
<p>太陽系には8つの惑星があります。内側の水星・金星・地球・火星は、小さくて岩石でできた<b>地球型惑星</b>。外側の木星・土星・天王星・海王星は、大きくて気体などでできた<b>木星型惑星</b>です（天王星と海王星は、氷が多いので「天王星型惑星」と分けることもあります）。火星と木星のあいだには、小さな岩のかけら（小惑星）がたくさん回っている<b>小惑星帯</b>があります。</p>
{planet_table()}
<p>数字はNASAのPlanetary Fact Sheet（{FS_DATE}更新）のものです。天文単位の列だけは、JPLの軌道要素の値です。衛星の数は、新しい発見でふえていきます。自転周期の「逆向き」は、ほかの惑星と反対向きに回っているという意味です。「太陽の光がとどくまで」は、太陽からの平均のきょりを光の速さ（秒速{C_KMS:,.3f}km）でわって、このページで計算しました。</p>

<h2>ケプラーの第3法則：T² ∝ a³（発見①競走）</h2>
<p>惑星の公転周期 T の2乗は、太陽からの距離 a の3乗に比例します。距離が4倍なら周期は8倍。本シミュレーターは実際の周期でそれぞれの惑星を回しています。</p>
<p>「競走」モードで「スタート」をおすと、8つの惑星を同じ向きに一直線にならべて、いっせいに回しはじめます。内側の惑星がどんどん先に行き、外側の惑星はなかなか進みません。遠い惑星は、道のりが長いうえに、進む速さもおそいからです。</p>
{kepler_table()}
<p>「きょり（天文単位）を3回かけた数」と「周期（年）を2回かけた数」は、どの惑星でもほとんど同じです（ちがいは最大{KEP_MAX:.2f}%）。これがケプラーの第3法則です。グラフにすると、8つの惑星が1本の線の上にならびます。</p>

<h2>火星の逆行：地球が追いこす（発見②）</h2>
<p>地球から見た火星は、ふだんは星座の中を西から東へ少しずつ動いています（順行）。ところが約{SYN_MARS:.0f}日（約2年2か月）ごとに、しばらくのあいだ東から西へもどるように見えます。これを<b>逆行</b>といい、向きが変わるときを<b>留（りゅう）</b>といいます。</p>
<p>火星が本当にもどるわけではありません。地球は火星より内側を速く回っているので、ときどき火星を追いこします。高速道路で速い車がおそい車を追いこすと、おそい車が後ろへ下がって見えるのと同じです。「火星の逆行」モードでは、地球から火星へのばした線（見ている向き）が、追いこしのあいだだけ逆にふれるのを見られます。</p>
<p>このページの計算では、次の逆行は<b>{R27_TXT[0]}ごろ〜{R27_TXT[2]}ごろ</b>、地球が火星を追いこす日（衝）は{R27_TXT[1]}ごろです。国立天文台の計算では、留が{NAOJ_MARS_2027[0]}と{NAOJ_MARS_2027[2]}、衝が{NAOJ_MARS_2027[1]}です（どちらも日本時間）。衝の日は同じです。留が1日あまりずれるのは、国立天文台は「赤経」、このページは「黄経」という、別の目もりで向きの変わり目を決めているからです。</p>

<h2>光の速さでも、こんなにかかる（発見③）</h2>
<p>光は1秒に約30万km（地球を7回り半）進みます。それでも、太陽から地球までは約8分20秒、海王星までは約{f_light(LIGHT_S[7])}かかります。「光の速さ」モードでは、太陽から出た光の玉が、それぞれの惑星にとどくまでを見られます。内側の4つにはすぐとどきますが、木星から先はなかなかとどきません。</p>

<h2>惑星がならぶ日（発見④）</h2>
<p>8つの惑星は、ほぼ同じ平らな面の上を回っていますが、1周の時間がバラバラなので、きれいに一直線にならぶことはまずありません。「ならぶ日」モードでは、えらんだ惑星が、太陽から見てどれくらいの角度のはんいに集まっているかを計算して、いちばん集まる日を探します。2つだけえらぶと、その2つが太陽から見て同じ向きにそろう日（地球と外側の惑星なら「衝」のころ）がわかります。</p>
<p>ここで調べているのは「太陽から見た向き」です。地球の空で惑星が近づいて見える日とは、同じではありません。</p>

<h2>本当の縮尺だとどうなる？</h2>
<p>距離を正確にすると、太陽をピンポン玉（直径4cm）にしたとき地球は<b>約{PM['earth'][5] * 1e9 * PP_SCALE:.1f}m先の砂粒</b>（直径約{PM['earth'][2] * 1000 * PP_SCALE * 1000:.2f}mm）、海王星は約{PM['neptune'][5] * 1e9 * PP_SCALE:.0f}m先になります。画面に収めるために、はじめは距離を圧縮しているのはそのためです。1天文単位は約1億5,000万km。光でも8分20秒かかる距離です。</p>
<p>「きょり」と「大きさ」の両方を「本当の比」にすると、画面の下に「太陽の直径は◯ピクセル」と出ます。1ピクセルより小さいものは、見えるように小さな点でかいています。</p>

<h2>学校の理科とのつながり</h2>
<ul>
<li><b>中学3年「地球と宇宙」の「太陽系と恒星」</b>：太陽系の8つの惑星、地球型惑星と木星型惑星のちがい、惑星が太陽のまわりを同じ向きに、ほぼ同じ面の上で公転していること。金星や火星の見え方が変わるのは、地球と惑星の位置の関係が変わるから、という学習にもつながります。</li>
<li><b>小学6年「月と太陽」</b>：月の形の見え方は、月と太陽の位置の関係で変わります。惑星も、月と同じように太陽の光をはね返して光っています。このページの惑星も、太陽のほうを向いた側が明るくなっています。</li>
<li><b>高校 物理「万有引力」・地学「太陽系」</b>：ケプラーの法則（だ円の軌道、近いほど速い、T²∝a³）。</li>
</ul>
<p>月の形の変わり方は「<a href="../tsuki-michikake/">月の満ち欠けの仕組みシミュレーター</a>」、星や太陽の1日の動きは「<a href="../hoshi-ugoki/">星の1日・1年の動き</a>」「<a href="../taiyou-ugoki/">太陽の1日の動きと季節</a>」で見られます。惑星を自分で置いて重力で回したいときは「<a href="../taiyoukei-tsukuru/">自分だけの太陽系を作ろう</a>」へ。</p>

<h2>たしかめクイズ</h2>
<div class="ss-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターの計算と、単純にしていること（めやす）</h2>
<ul>
<li><b>位置の計算</b>：JPLが公開している、かんたんな軌道要素（1800〜2050年用。それ以外の年は長い期間用）から、だ円の軌道上の位置を計算しています。惑星どうしの引き合いによる細かいゆれは入っていません。</li>
<li><b>正確さ</b>：JPLのくわしい計算（Horizons）とくらべた、太陽から見た向き（黄経）の差は下の表のとおりです。1800〜2050年の4つの日付で最大{ERR_IN:.2f}°、それ以外の3つの日付で最大{ERR_OUT:.2f}°でした。日食や、望遠鏡を向けるための計算には使えません。</li>
<li><b>地球の位置</b>：正しくは「地球と月の重心」の位置です（地球の中心とのちがいは、最大で約4,700km）。</li>
<li><b>平らな面でかいている</b>：惑星の軌道は少しずつかたむいていますが、上（北）から見た図としてかいています。</li>
<li><b>日付</b>：日本時間の日付です。「日付を入れる」と、その日の午前9時（世界時の0時）の位置になります。うるう秒などの細かい時刻のずれは入れていません。</li>
<li><b>見やすい表示</b>：「きょりを本当の比で」のときは、太陽が内側の惑星をかくさないように、太陽を小さめにかいています。「見やすくつめて」のきょり、「見やすく」の大きさ、太陽の大きさは、このページで決めた設定です。「きょりは見やすく・大きさは本当の比」のときは、太陽の半径を{SUN_REALSIZE:.0f}ピクセルとして、惑星を同じ比でかいています。</li>
<li><b>小惑星帯</b>：{BELT_N}個の点は、小惑星帯のだいたいの場所（太陽から{BELT_RANGE[0]}〜{BELT_RANGE[1]}天文単位）を表すためのもので、本物の小惑星の1つ1つではありません。まるい軌道で回しています。</li>
<li><b>尾（軌跡）</b>：尾の長さは、およそ1.6秒ぶんの動きです（見えるように、最低の長さを決めています）。</li>
<li><b>競走モード</b>：スタートの位置をそろえ、まるい軌道を一定の速さで回しています。本当の並びではありません。</li>
<li><b>火星の逆行モード</b>：外側の点線の輪は「遠くの星空」のかわりです。本当の星はずっと遠くにあるので、輪の上の点の動きはめやすです。下の「空での見かけの動き」の図は、地球から見た向き（黄経と黄緯）を計算したもので、上下の動きは3倍に強調しています。</li>
<li><b>光の速さモード</b>：光が進むあいだ、日付は止めています（海王星まで約4時間。そのあいだ惑星はほとんど動きません）。とどくまでの時間は、その日のきょりで計算するので、上の表（平均のきょり）と少しちがいます。</li>
<li><b>体重</b>：惑星の自転による見かけのちがいなどは入れず、NASAの表の重力の値の比でかんたんに計算しています。</li>
</ul>
{check_table()}
<p>表の数字は「このページの計算 − JPL Horizons」です（太陽から見たJ2000黄道の黄経。Horizonsの値は2026年12月9日に取得）。</p>

<h2>まとめ：太陽系は、広くて、ほとんどからっぽ</h2>
<p>8つの惑星は、太陽に近いほど速く、遠いほどゆっくり回っています。そのちがいが、火星の逆行のようなふしぎな見え方を生みます。そして本当の比でかいてみると、惑星は広い空間にうかぶ小さな点です。日付を動かして、自分の誕生日の惑星の並びも見てみてください。</p>
"""

REFS = [
    f"NASA NSSDCA “Planetary Fact Sheet - Metric”（Last Updated: 13 November 2026） https://nssdc.gsfc.nasa.gov/planetary/factsheet/ （8つの惑星の直径・重力・自転周期・太陽からのきょり・公転周期・公転の速さ・平均温度・衛星の数）",
    f"NASA NSSDCA “Sun Fact Sheet” https://nssdc.gsfc.nasa.gov/planetary/factsheet/sunfact.html （太陽の半径 695,700km、有効温度 {SUN_T}K）",
    "JPL Solar System Dynamics “Approximate Positions of the Planets”（E. M. Standish） https://ssd.jpl.nasa.gov/planets/approx_pos.html （軌道要素 Table 1＝1800〜2050年、Table 2a・2b＝紀元前3000年〜西暦3000年、計算の手順）",
    "JPL Horizons System https://ssd.jpl.nasa.gov/horizons/ （検算に使った、太陽中心・J2000黄道の黄経。2026年12月9日取得）",
    "国立天文台 暦計算室「天象」2027年 https://eco.mtk.nao.ac.jp/cgi-bin/koyomi/cande/phenomena_en.cgi?lst=9&amp;year=2027 （日本時間で、火星の留 2027年1月12日 1時10分・4月3日 2時33分、衝 2月20日 0時51分）",
    f"国際天文学連合（IAU）2012年決議B2：1天文単位＝{AU_KM:,.1f}km（定義）。光の速さ＝秒速{C_KMS:,.3f}km（定義）。",
    "文部科学省「中学校学習指導要領（平成29年告示）解説 理科編」第2分野（6）地球と宇宙「太陽系と恒星」、「小学校学習指導要領（平成29年告示）解説 理科編」第6学年「月と太陽」 https://www.mext.go.jp/a_menu/shotou/new-cs/1387014.htm",
    f"このページで計算した数字：光がとどく時間（きょり÷光の速さ）、ケプラーの法則の表（ちがい最大{KEP_MAX:.2f}%）、火星の会合周期 1÷(1/{PM['earth'][6]}−1/{PM['mars'][6]:g})＝{SYN_MARS:.0f}日、ピンポン玉の縮尺、位置の検算の表。",
    "「見やすい」きょりと大きさ、小惑星帯の点、尾の長さ、輪や模様の絵は、このページで決めた表示上の設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.ss-h{margin:22px 0 8px;padding:0;border:0;font-size:16px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.ss-h:first-child{margin-top:0}
#ssWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #1e293b;background:#05060f;max-width:680px;margin:8px auto 0}
#cv{display:block;width:100%;aspect-ratio:1/1;cursor:pointer;-webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent}
.ss-hud{position:absolute;left:8px;top:8px;background:rgba(5,8,22,.72);color:#e2e8f0;border-radius:10px;padding:5px 10px;font-size:12px;line-height:1.5;pointer-events:none;max-width:calc(100% - 16px);box-shadow:0 0 0 1px rgba(148,163,184,.25) inset}
.ss-hud b{display:block;font-size:16px;color:#fff;font-variant-numeric:tabular-nums}
.ss-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px;align-items:center}
.ss-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;gap:6px}
.ss-chips button.on{background:#eef2ff;border-color:#4f46e5;color:#3730a3}
.ss-chips button i{width:12px;height:12px;border-radius:50%;display:inline-block;box-shadow:0 0 0 1px rgba(15,23,42,.25)}
.ss-chips button:disabled{opacity:.45;cursor:default}
.ss-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;min-width:3.6em}
.ss-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:10px 0 4px}
.ss-ctrl .btn{width:auto;padding:11px 16px;min-height:44px}
.ss-ctrl input[type=date]{font:inherit;font-size:16px;padding:8px 10px;border:1.5px solid var(--line);border-radius:10px;min-height:44px;background:#fff;color:var(--ink);max-width:100%}
.ss-note{font-size:13px;color:var(--ink);background:#eef2ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;min-height:1.6em;line-height:1.7}
.ss-info{font-size:13px;color:var(--ink);background:#f1f5f9;border-radius:10px;padding:8px 12px;margin:8px 0 0;line-height:1.7}
.ss-mode{border:1px solid var(--line);border-radius:12px;padding:10px 12px;margin-top:10px;background:#fff}
.ss-mode canvas{display:block;width:100%;border-radius:10px;background:#0b1020;margin-top:8px}
#ssG{aspect-ratio:16/9;max-width:560px;margin-left:auto;margin-right:auto}
#ssSky{aspect-ratio:16/6}
.ss-small{font-size:12.5px;color:var(--ink-2);line-height:1.7;margin:6px 0 0}
#ssLight{list-style:none;margin:8px 0 0;padding:0;display:grid;gap:5px}
#ssLight li{display:grid;grid-template-columns:4.2em 1fr 7.4em;gap:8px;align-items:center;font-size:12.5px}
#ssLight li b{font-size:13px}
#ssLight li span{height:10px;border-radius:99px;background:#e2e8f0;overflow:hidden;display:block}
#ssLight li span i{display:block;height:100%;width:0;background:linear-gradient(90deg,#fde68a,#f59e0b);border-radius:99px}
#ssLight li em{font-style:normal;font-variant-numeric:tabular-nums;text-align:right;color:var(--ink-2);font-weight:700}
#ssLight li.hit em{color:#b45309}
.ss-card{border:1px solid var(--line);border-radius:14px;padding:12px 14px;margin-top:10px;background:linear-gradient(135deg,#f8fafc,#eef2ff)}
.ss-card h3{margin:0 0 2px;font-size:18px;display:flex;align-items:center;gap:8px}
.ss-card h3 i{width:16px;height:16px;border-radius:50%;display:inline-block;box-shadow:0 0 0 1px rgba(15,23,42,.25)}
.ss-card .ty{font-size:12.5px;color:var(--ink-2);margin:0 0 8px}
.ss-card dl{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:0}
.ss-card dl div{background:#fff;border-radius:10px;padding:8px 10px;min-width:0}
.ss-card dt{font-size:11.5px;color:var(--ink-2);font-weight:700}
.ss-card dd{margin:2px 0 0;font-size:14.5px;font-weight:800;line-height:1.4;overflow-wrap:anywhere;font-variant-numeric:tabular-nums}
.ss-card dd small{display:block;font-size:11.5px;font-weight:400;color:var(--ink-2)}
.ss-card .me{margin:10px 0 0;font-size:13.5px;line-height:1.7;background:#fff7ed;border-radius:10px;padding:8px 12px}
.ss-me{display:flex;flex-wrap:wrap;gap:10px;margin-top:6px}
.ss-me label{font-size:13px;font-weight:700;display:flex;align-items:center;gap:6px}
.ss-me input{font:inherit;font-size:16px;width:5.5em;padding:8px 10px;border:1.5px solid var(--line);border-radius:10px;min-height:44px}
.ss-tbl{overflow-x:auto;margin-top:8px}
.ss-tbl table{width:100%;border-collapse:collapse;font-size:13px;min-width:340px}
.ss-tbl th,.ss-tbl td{padding:6px 8px;border-bottom:1px solid var(--line);text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.ss-tbl th:first-child,.ss-tbl td:first-child{text-align:left}
.ss-tbl td b{color:#3730a3}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:620px}
.article .seo-table small{color:var(--ink-2)}
.ss-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.ss-quiz summary{cursor:pointer;font-weight:700}
.ss-quiz p{margin:8px 0 2px}
@media (max-width:640px){.ss-card dl{grid-template-columns:repeat(2,minmax(0,1fr))}.ss-ctrl .btn{padding:11px 13px;font-size:13.5px}.ss-chips button{padding:8px 11px}.ss-hud b{font-size:14.5px}#ssSky{aspect-ratio:16/8}#ssG{aspect-ratio:4/3}#ssLight li{grid-template-columns:3.6em 1fr 6.6em;gap:6px}.ss-tbl table{min-width:0;font-size:12.5px}.ss-tbl th,.ss-tbl td{padding:6px 4px}}
</style>
"""

SKY3D = """<!-- sky3d:start -->
    <div class="v3d-block" style="width:100%;margin-top:18px;">
      <h3 style="margin:0 0 8px;font-size:15px;">🧊 3Dで見る（ドラッグで回転・上の操作と連動）</h3>
      <div class="view3d dark" id="view3d"><div class="load">3D模型を読み込み中…</div><div class="hud" id="hud3d" style="display:none"></div></div>
      <div class="cam-row" id="camRow3d"><button data-v="persp" class="on">ななめ上から</button><button data-v="top">北の上から（上の図と同じ向き）</button><button data-v="side">横から（軌道の面）</button></div>
      <p class="lab-legend" style="margin-top:6px;text-align:center;color:var(--ink-2);font-size:13px;line-height:1.7;">上の図と同じ8つの惑星を、同じ角度・同じ速さ（実際の公転周期の比）で回しています。北の上から見て反時計回りが、実際の回る向きです。「本当の距離の比率」にすると、ページの表の距離（天文単位）どおりに並びかえます。惑星と太陽の大きさは見やすく誇張しています。上の「スピード」「軌道を表示」「一時停止」と連動します。</p>
    </div>
<!-- sky3d:end -->"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="ss-h">① 太陽系を見る・4つの発見</h2>
    <div class="ss-chips" id="ssMode">
      <button type="button" data-m="free" class="on">🪐 じゆうに見る</button>
      <button type="button" data-m="race">🏁 競走（近いほど速い）</button>
      <button type="button" data-m="retro">🔁 火星の逆行</button>
      <button type="button" data-m="light">💡 光の速さ</button>
      <button type="button" data-m="align">📏 ならぶ日</button>
    </div>
    <div id="ssWrap">
      <canvas id="cv" role="img" aria-label="太陽のまわりを回る8つの惑星。惑星をタップすると、くわしいカードが出ます"></canvas>
      <div class="ss-hud"><b id="ssDate"></b><span id="ssSub"></span></div>
    </div>
    <p class="ss-note" id="ssNote" aria-live="polite"></p>

    <div class="ss-mode" id="ssM_race" hidden>
      <div class="ss-chips"><button type="button" id="ssRaceGo">🏁 ならべてスタート</button><button type="button" id="ssRaceEnd">本当の並びにもどす</button></div>
      <canvas id="ssG" role="img" aria-label="太陽からのきょりと公転周期のグラフ。8つの惑星が1本の線の上にならぶ"></canvas>
      <p class="ss-small" id="ssGInfo"></p>
    </div>
    <div class="ss-mode" id="ssM_retro" hidden>
      <div class="ss-chips"><button type="button" id="ssRetroGo">⏭ 次の逆行の少し前へ</button><button type="button" id="ssRetroPrev">⏮ 前の逆行へ</button></div>
      <canvas id="ssSky" role="img" aria-label="地球から見た火星の、空での見かけの動き"></canvas>
      <p class="ss-small" id="ssRetroInfo"></p>
    </div>
    <div class="ss-mode" id="ssM_light" hidden>
      <div class="ss-chips"><button type="button" id="ssLightGo">☀ 太陽から光を出す</button><span class="ss-lab" style="margin-left:6px">進み方</span><span id="ssLightRate" style="display:contents"></span></div>
      <ul id="ssLight"></ul>
      <p class="ss-small">光が進むあいだ、日付は止めています。時間は、その日の太陽からのきょりで計算しています。</p>
    </div>
    <div class="ss-mode" id="ssM_align" hidden>
      <div class="ss-chips" id="ssAlignSel"><span class="ss-lab">惑星</span></div>
      <p class="ss-info" id="ssAlignInfo"></p>
      <div class="ss-chips"><button type="button" id="ssAlignBest">🔎 この先100年で、いちばん集まる日へ</button></div>
      <div class="ss-chips"><span class="ss-lab">角度</span><span id="ssAlignThr" style="display:contents"></span><button type="button" id="ssAlignNext">⏭ 次にこの角度の中に集まる日へ</button></div>
    </div>

    <div class="ss-ctrl">
      <button class="btn btn-primary" id="pause" type="button">⏸ 一時停止</button>
      <button class="btn btn-ghost" id="ssToday" type="button">📅 今日</button>
      <button class="btn btn-ghost" id="ssDir" type="button">▶ 未来へ</button>
    </div>
    <div class="ss-ctrl">
      <label class="ss-lab" for="ssDateIn">日付</label>
      <input type="date" id="ssDateIn" min="1600-01-01" max="2999-12-31">
    </div>
    <div class="ss-chips" id="ssJump"><span class="ss-lab">動かす</span>
      <button type="button" data-y="-10">−10年</button><button type="button" data-y="-1">−1年</button><button type="button" data-mo="-1">−1か月</button>
      <button type="button" data-mo="1">＋1か月</button><button type="button" data-y="1">＋1年</button><button type="button" data-y="10">＋10年</button>
    </div>
    <div class="field" style="margin:12px 0 4px;"><div class="slider-head" style="display:flex;justify-content:space-between;"><label for="spd" style="margin:0;">スピード</label><span class="val" id="spdL" style="font-weight:800;color:var(--teal-d);"></span></div><input type="range" id="spd" min="0" max="8" value="4" step="1" style="width:100%;"></div>

    <h2 class="ss-h">② 表示を切りかえる</h2>
    <div class="ss-chips" id="ssDist"><span class="ss-lab">きょり</span><button type="button" data-v="easy" class="on">見やすくつめて</button><button type="button" data-v="real">距離を本当の比で</button></div>
    <div class="ss-chips" id="ssZoom"><span class="ss-lab">見るはんい</span><button type="button" data-v="all" class="on">海王星まで</button><button type="button" data-v="jup">木星まで</button><button type="button" data-v="mars">火星まで</button></div>
    <div class="ss-chips" id="ssSize"><span class="ss-lab">大きさ</span><button type="button" data-v="easy" class="on">見やすく</button><button type="button" data-v="real">大きさを本当の比で</button></div>
    <div class="ss-chips" id="ssShow"><span class="ss-lab">出すもの</span><button type="button" data-k="orbit" class="on">軌道を表示</button><button type="button" data-k="trail" class="on">尾（軌跡）</button><button type="button" data-k="names" class="on">名前</button><button type="button" data-k="belt" class="on">小惑星帯</button></div>
    <input type="hidden" id="orbit" value="1">
    <p class="ss-info" id="ssScale"></p>

    <h2 class="ss-h">③ 惑星カード（画面の惑星をタップしてもOK）</h2>
    <div class="ss-chips" id="ssPick"></div>
    <div class="ss-card" id="ssCard"></div>

    <h2 class="ss-h">④ ほかの惑星での、あなたの年齢と体重</h2>
    <div class="ss-me">
      <label>年齢 <input type="number" id="ssAge" min="0" max="130" step="1" inputmode="decimal" placeholder="例 11"> 才</label>
      <label>体重 <input type="number" id="ssKg" min="0" max="300" step="0.1" inputmode="decimal" placeholder="例 36"> kg</label>
    </div>
    <div class="ss-tbl"><table id="ssMeTbl"></table></div>
    <p class="ss-small">年齢は、その惑星が太陽を1周する時間を「1年」として数えたもの。体重は、体重計の目もり（重力の比）です。入力した数字は、どこにも送られません。</p>

    <p style="text-align:center;color:var(--ink-2);font-size:13px;margin-top:14px;">内側の惑星ほど速く回ります（ケプラーの法則）。太陽の重力が強く働くためです。</p>
/*SKY3D*/
    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 でシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  const D = /*DATA*/null;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
  const TAU = Math.PI * 2, RAD = Math.PI / 180, DEG = 180 / Math.PI, J2000 = 2451545;
  const norm360 = d => ((d % 360) + 360) % 360, norm180 = d => norm360(d + 180) - 180;
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const PL = D.pl, N = PL.length, AU_KM = D.AU_KM, C = D.C, IDX = {}; PL.forEach((p, i) => IDX[p.k] = i);
  const SUN = { k: 'sun', n: '太陽', col: '#ffd36b' };

  // ---------- 日付 ----------
  const jdOf = (y, m, d) => Date.UTC(y, m - 1, d) / 864e5 + 2440587.5;
  const JD_MIN = jdOf(1600, 1, 1), JD_MAX = jdOf(2999, 12, 31);
  const jst = jd => new Date((jd - 2440587.5) * 864e5 + 9 * 36e5);
  const fmtDate = jd => { const t = jst(jd); return t.getUTCFullYear() + '年' + (t.getUTCMonth() + 1) + '月' + t.getUTCDate() + '日'; };
  const iso = jd => { const t = jst(jd), p = n => String(n).padStart(2, '0'); return t.getUTCFullYear() + '-' + p(t.getUTCMonth() + 1) + '-' + p(t.getUTCDate()); };
  const parseISO = s => { const m = /^(\d{4})-(\d{1,2})-(\d{1,2})$/.exec(String(s)); return m ? jdOf(+m[1], +m[2], +m[3]) : NaN; };
  const nowJD = () => Date.now() / 864e5 + 2440587.5;

  // ---------- 惑星の位置（JPL のかんたんな軌道要素。J2000黄道座標, au） ----------
  function helio(i, jd, Mfix) {
    const T = (jd - J2000) / 36525, in1 = T >= -2 && T <= 0.5, el = (in1 ? D.E1 : D.E2)[i];
    const a = el[0] + el[6] * T, e = el[1] + el[7] * T, I = (el[2] + el[8] * T) * RAD, L = el[3] + el[9] * T, wb = el[4] + el[10] * T, Om = el[5] + el[11] * T;
    let M = L - wb; const xt = D.X[i];
    if (!in1 && xt) M += xt[0] * T * T + xt[1] * Math.cos(xt[3] * T * RAD) + xt[2] * Math.sin(xt[3] * T * RAD);
    if (Mfix != null) M = Mfix;
    M = norm180(M) * RAD; let E = M + e * Math.sin(M);
    for (let k = 0; k < 7; k++) E -= (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E));
    const xp = a * (Math.cos(E) - e), yp = a * Math.sqrt(1 - e * e) * Math.sin(E), w = (wb - Om) * RAD, O = Om * RAD;
    const cw = Math.cos(w), sw = Math.sin(w), cO = Math.cos(O), sO = Math.sin(O), cI = Math.cos(I), sI = Math.sin(I);
    const X = (cw * cO - sw * sO * cI) * xp + (-sw * cO - cw * sO * cI) * yp, Y = (cw * sO + sw * cO * cI) * xp + (-sw * sO + cw * cO * cI) * yp, Z = sw * sI * xp + cw * sI * yp;
    return { x: X, y: Y, z: Z, r: Math.hypot(X, Y), r3: Math.hypot(X, Y, Z), lon: norm360(Math.atan2(Y, X) * DEG), L: L };
  }
  function geo(i, jd) { const e = helio(2, jd), p = helio(i, jd), dx = p.x - e.x, dy = p.y - e.y, dz = p.z - e.z; return { lon: norm360(Math.atan2(dy, dx) * DEG), lat: Math.atan2(dz, Math.hypot(dx, dy)) * DEG, dist: Math.hypot(dx, dy, dz) }; }
  function bisect(f, a, b) { let fa = f(a); for (let k = 0; k < 40; k++) { const m = (a + b) / 2, fm = f(m); if ((fm > 0) === (fa > 0)) { a = m; fa = fm; } else b = m; } return (a + b) / 2; }

  // ---------- 状態 ----------
  const SPD = [[1 / 24, '1時間'], [1, '1日'], [3, '3日'], [7, '1週間'], [30, '1か月'], [91, '3か月'], [365.25, '1年'], [1095.75, '3年'], [3652.5, '10年']];
  const st = { jd: nowJD(), play: true, dir: 1, spd: 4, dist: 'easy', size: 'easy', zoom: 'all', orbit: true, trail: true, names: true, belt: true, sel: 'earth', mode: 'free', race: null, note: '' };
  const view = { k: 0, ks: 0, au: D.view.all };
  const light = { t: 0, on: false, rate: D.lightRates[1], hit: new Array(N).fill(0), ti: new Array(N).fill(0) };
  const align = { sel: PL.map(() => true), thr: 90, msg: '' };
  let saved = null, TT = 0;

  // ---------- 画面 ----------
  const cv = $('cv'), x = cv.getContext('2d');
  let cw = 560, ch = 560, dpr = 1, cx = 280, cy = 280, R = 266, BG = null, STARS = [];
  function resize() {
    const w = Math.max(240, Math.round(cv.clientWidth)), h = Math.max(240, Math.round(cv.clientHeight || w)); dpr = Math.min(2, window.devicePixelRatio || 1);
    if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr) || !BG) { cw = w; ch = h; cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); cx = w / 2; cy = h / 2; R = Math.min(w, h) / 2 - 14; mkBG(); }
  }
  function mkBG() {
    BG = document.createElement('canvas'); BG.width = cv.width; BG.height = cv.height; const g = BG.getContext('2d'); g.scale(dpr, dpr);
    const gr = g.createRadialGradient(cx, cy, 10, cx, cy, Math.max(cw, ch) * .75); gr.addColorStop(0, '#0d1230'); gr.addColorStop(.55, '#070a1c'); gr.addColorStop(1, '#03040b'); g.fillStyle = gr; g.fillRect(0, 0, cw, ch);
    g.save(); g.translate(cx, cy); g.rotate(-.6); const mw = g.createLinearGradient(0, -ch * .22, 0, ch * .22); mw.addColorStop(0, 'rgba(120,140,220,0)'); mw.addColorStop(.5, 'rgba(120,140,220,.07)'); mw.addColorStop(1, 'rgba(120,140,220,0)'); g.fillStyle = mw; g.fillRect(-cw, -ch * .22, cw * 2, ch * .44); g.restore();
    const r = rng(7), n = Math.round(cw * ch / 1100), cols = ['255,255,255', '200,215,255', '255,235,200', '255,210,190']; STARS = [];
    for (let i = 0; i < n; i++) { const sx = r() * cw, sy = r() * ch, m = r(), s = m > .97 ? 1.5 : m > .85 ? 1.1 : .7, a = .25 + r() * .6, c = cols[Math.floor(r() * cols.length)];
      if (i < 26) { STARS.push([sx, sy, s + .3, c, r() * TAU, 1 + r() * 2]); continue; }
      g.fillStyle = 'rgba(' + c + ',' + a.toFixed(2) + ')'; g.beginPath(); g.arc(sx, sy, s, 0, TAU); g.fill(); }
  }

  // ---------- きょりと大きさの換算 ----------
  const KN = [[0, 0]].concat(PL.map(p => [p.a, p.er]));
  function fEasy(au) { for (let k = 1; k < KN.length; k++) if (au <= KN[k][0]) return lerp(KN[k - 1][1], KN[k][1], (au - KN[k - 1][0]) / (KN[k][0] - KN[k - 1][0])); const a = KN[KN.length - 2], b = KN[KN.length - 1]; return b[1] + (au - b[0]) * (b[1] - a[1]) / (b[0] - a[0]); }
  const rpx = au => R * lerp(fEasy(au), au / view.au, view.k);
  function XY(px, py) { const r = Math.hypot(px, py), s = r > 1e-9 ? rpx(r) / r : 0; return [cx + px * s, cy - py * s]; }
  const kmToPx = () => lerp(D.sunReal * (R / 272) / (D.sunD / 2), (R / view.au) / AU_KM, view.k);
  const bodyR = (km, easy) => lerp(easy * R / 272, km * kmToPx(), view.ks);
  const sunR = () => lerp(Math.min(D.sunEasy * R / 272, Math.max(2.5, rpx(PL[0].a) * .55)), D.sunD / 2 * kmToPx(), view.ks);   // 見やすい表示でも、水星の軌道より小さくする

  // ---------- 絵（惑星の模様・かげ） ----------
  function mkSprite(i) {
    const S = 128, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'), r = S / 2 - 1, rd = rng(100 + i);
    g.save(); g.beginPath(); g.arc(S / 2, S / 2, r, 0, TAU); g.clip();
    const base = (c0, c1) => { const gr = g.createRadialGradient(S * .42, S * .4, 4, S / 2, S / 2, r); gr.addColorStop(0, c0); gr.addColorStop(1, c1); g.fillStyle = gr; g.fillRect(0, 0, S, S); };
    const blob = (bx, by, rx, ry, col, rot) => { g.fillStyle = col; g.beginPath(); g.ellipse(bx, by, rx, ry, rot || 0, 0, TAU); g.fill(); };
    const band = (by, h, col) => blob(S / 2, by, r * 1.3, h, col);
    switch (PL[i].k) {
      case 'mercury': base('#d2cdc5', '#8d867c'); for (let k = 0; k < 11; k++) { const cr = 4 + rd() * 9; blob(14 + rd() * 100, 14 + rd() * 100, cr, cr, 'rgba(70,64,58,.33)'); } break;
      case 'venus': base('#f8e6b6', '#d9a84e'); for (let k = 0; k < 6; k++) blob(S / 2 + (rd() - .5) * 20, 16 + k * 19, r * 1.1, 4 + rd() * 3, 'rgba(255,250,225,.3)', (rd() - .5) * .5); break;
      case 'earth': base('#63b3f4', '#1d5fbf'); blob(44, 46, 20, 26, '#3f9d57', .5); blob(84, 78, 17, 22, '#4aa35c', -.4); blob(88, 34, 12, 8, '#57a866', .2); blob(34, 96, 12, 7, '#3f9d57'); blob(S / 2, 5, 30, 7, 'rgba(255,255,255,.9)'); blob(S / 2, S - 4, 34, 7, 'rgba(255,255,255,.9)');
        for (let k = 0; k < 6; k++) blob(20 + rd() * 90, 20 + rd() * 90, 14 + rd() * 14, 3 + rd() * 2, 'rgba(255,255,255,.6)', (rd() - .5) * .8); break;
      case 'mars': base('#f29263', '#b8431f'); blob(50, 60, 26, 12, 'rgba(110,40,20,.38)', .3); blob(86, 84, 18, 9, 'rgba(110,40,20,.34)', -.3); blob(78, 40, 14, 7, 'rgba(120,50,25,.3)'); blob(S / 2, 5, 24, 8, '#fff'); blob(S / 2, S - 3, 16, 5, 'rgba(255,255,255,.85)'); break;
      case 'jupiter': base('#f3dcb4', '#caa069'); [[20, 6, 'rgba(150,95,55,.5)'], [36, 5, 'rgba(255,240,212,.45)'], [50, 8, 'rgba(160,92,50,.6)'], [66, 5, 'rgba(255,238,205,.4)'], [82, 8, 'rgba(150,88,48,.55)'], [98, 5, 'rgba(240,215,170,.4)'], [112, 6, 'rgba(140,90,55,.5)']].forEach(b => band(b[0], b[1], b[2])); blob(84, 86, 13, 8, '#c8553a'); blob(84, 86, 8, 4.5, 'rgba(240,150,110,.8)'); break;
      case 'saturn': base('#f5e5b6', '#cfa965'); [[26, 5], [46, 6], [70, 7], [92, 5], [110, 5]].forEach(b => band(b[0], b[1], 'rgba(170,130,70,.3)')); break;
      case 'uranus': base('#d2f5f5', '#73c5d6'); band(S / 2, 12, 'rgba(255,255,255,.16)'); break;
      case 'neptune': base('#86a6ff', '#2f4fc2'); band(40, 6, 'rgba(160,190,255,.25)'); blob(50, 74, 14, 8, 'rgba(20,30,110,.5)'); blob(82, 48, 16, 3, 'rgba(255,255,255,.6)', -.15); break;
    }
    g.restore(); return c;
  }
  const SPR = PL.map((p, i) => mkSprite(i));
  const SHD = (() => { const S = 128, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'); g.beginPath(); g.arc(S / 2, S / 2, S / 2 - .5, 0, TAU); g.clip(); const gr = g.createLinearGradient(S * .3, 0, S, 0); gr.addColorStop(0, 'rgba(2,3,12,0)'); gr.addColorStop(.55, 'rgba(2,3,12,.5)'); gr.addColorStop(1, 'rgba(2,3,12,.82)'); g.fillStyle = gr; g.fillRect(0, 0, S, S); return c; })();
  function ringHalf(px, py, r, front) {
    x.save(); x.translate(px, py); x.rotate(-.42); x.scale(1, .36);
    x.beginPath(); x.arc(0, 0, r * 1.85, front ? 0 : Math.PI, front ? Math.PI : TAU); x.strokeStyle = 'rgba(228,208,164,.82)'; x.lineWidth = r * .72; x.stroke();
    x.beginPath(); x.arc(0, 0, r * 1.98, front ? 0 : Math.PI, front ? Math.PI : TAU); x.strokeStyle = 'rgba(40,30,20,.5)'; x.lineWidth = r * .07; x.stroke(); x.restore();
  }
  function drawPlanet(i, px, py, r, ang) {
    const p = PL[i];
    if (r < 1.3) { x.fillStyle = p.col; x.beginPath(); x.arc(px, py, Math.max(r, .9), 0, TAU); x.fill(); return; }
    if (p.k === 'saturn') ringHalf(px, py, r, false);
    x.drawImage(SPR[i], px - r, py - r, r * 2, r * 2);
    x.save(); x.translate(px, py); x.rotate(ang); x.drawImage(SHD, -r, -r, r * 2, r * 2); x.restore();
    if (p.k === 'saturn') ringHalf(px, py, r, true);
    if (p.k === 'uranus' && r > 3) { x.save(); x.translate(px, py); x.rotate(.25); x.scale(.3, 1); x.beginPath(); x.arc(0, 0, r * 1.7, 0, TAU); x.strokeStyle = 'rgba(210,240,245,.5)'; x.lineWidth = Math.max(.6, r * .1); x.stroke(); x.restore(); }
  }
  function drawSun(r) {
    const pul = 1 + .05 * Math.sin(TT * 1.7), gr0 = Math.max(r * 4.2 * pul, 7);
    let g = x.createRadialGradient(cx, cy, 0, cx, cy, gr0); g.addColorStop(0, 'rgba(255,236,160,.75)'); g.addColorStop(.3, 'rgba(251,191,36,.28)'); g.addColorStop(1, 'rgba(251,146,60,0)'); x.fillStyle = g; x.beginPath(); x.arc(cx, cy, gr0, 0, TAU); x.fill();
    if (r < 1.3) { x.fillStyle = '#fff3b0'; x.beginPath(); x.arc(cx, cy, Math.max(r, 1), 0, TAU); x.fill(); return; }
    x.save(); x.translate(cx, cy); x.rotate(TT * .05); x.strokeStyle = 'rgba(255,210,110,.18)'; x.lineWidth = Math.max(1, r * .12);
    for (let k = 0; k < 12; k++) { const a = k / 12 * TAU, l = r * (1.5 + .25 * Math.sin(TT * 2 + k * 1.9)); x.beginPath(); x.moveTo(Math.cos(a) * r * 1.05, Math.sin(a) * r * 1.05); x.lineTo(Math.cos(a) * l, Math.sin(a) * l); x.stroke(); } x.restore();
    g = x.createRadialGradient(cx - r * .25, cy - r * .25, r * .1, cx, cy, r); g.addColorStop(0, '#fffbe0'); g.addColorStop(.55, '#ffd766'); g.addColorStop(1, '#f59e0b'); x.fillStyle = g; x.beginPath(); x.arc(cx, cy, r, 0, TAU); x.fill();
  }

  // ---------- 小惑星帯（場所のめやす） ----------
  const BELT = (() => { const r = rng(31), n = D.beltN, a = new Float32Array(n), p = new Float32Array(n), w = new Float32Array(n); let i = 0;
    while (i < n) { const v = lerp(D.beltRange[0], D.beltRange[1], (r() + r()) / 2); if (D.beltGaps.some(g => Math.abs(v - g) < .03)) continue; a[i] = v; p[i] = r() * TAU; w[i] = TAU / (365.25 * Math.pow(v, 1.5)); i++; } return { a, p, w, n }; })();

  // ---------- 位置 ----------
  const PER_J = PL.map((p, i) => 36525 * 360 / D.E1[i][9]);   // 公転周期（日）＝ 360° ÷ 平均の動き
  function P(i, jd) {
    if (st.race) { const a = st.race.a0 + TAU * (jd - st.race.jd0) / PL[i].per, r = PL[i].a; return { x: r * Math.cos(a), y: r * Math.sin(a), z: 0, r: r, r3: r, lon: norm360(a * DEG), ang: a }; }
    const h = helio(i, jd); h.ang = (h.L + norm180(h.lon - h.L)) * RAD; return h;
  }
  const ORB = PL.map(() => ({ key: '', pts: new Float32Array(98 * 2) }));
  function orbit(i) {
    const o = ORB[i], key = st.race ? 'race' : 'T' + Math.round((st.jd - J2000) / 36525 * 4);
    if (o.key !== key) { o.key = key; for (let k = 0; k <= 96; k++) { let px, py; if (st.race) { px = PL[i].a * Math.cos(k / 96 * TAU); py = PL[i].a * Math.sin(k / 96 * TAU); } else { const h = helio(i, st.jd, k / 96 * 360); px = h.x; py = h.y; } o.pts[k * 2] = px; o.pts[k * 2 + 1] = py; } }
    return o.pts;
  }
  const SP = PL.map(() => ({ x: 0, y: 0, r: 0 })), ANG = new Array(N).fill(0), CUR = new Array(N);
  window.__solar = { P: D.P3D, st: () => ({ ang: ANG, playing: st.play && st.mode !== 'light' }) };   // 3D表示（view3d.js）が読む

  // ---------- 火星の逆行 ----------
  const fOpp = j => norm180(helio(3, j).lon - helio(2, j).lon);
  function nextOpp(jd0) { let j = jd0; for (let k = 0; k < 260; k++, j += 4) { const a = fOpp(j), b = fOpp(j + 4); if (a > 0 && b <= 0 && a < 90) return bisect(fOpp, j, j + 4); } return NaN; }
  const dLon = j => norm180(geo(3, j + .25).lon - geo(3, j - .25).lon);
  let RET = null;
  function retroAt(opp) {
    let a = opp, b = opp; while (dLon(a) < 0 && opp - a < 80) a -= 1; while (dLon(b) < 0 && b - opp < 80) b += 1;
    const o = { opp: opp, s1: bisect(dLon, a, a + 1), s2: bisect(dLon, b - 1, b), pts: [] }, l0 = geo(3, opp).lon;
    for (let j = opp - 150; j <= opp + 150.01; j += 2) { const g = geo(3, j); o.pts.push([j, norm180(g.lon - l0), g.lat]); }
    return o;
  }
  function retroNear(jd) { if (RET && jd > RET.opp - 600 && jd <= RET.opp + 150) return RET; const o = nextOpp(jd - 150); if (isNaN(o)) return RET; RET = retroAt(o); return RET; }

  // ---------- ならぶ日 ----------
  function spread(jd) {
    const l = []; for (let i = 0; i < N; i++) if (align.sel[i]) l.push(helio(i, jd).lon); if (l.length < 2) return { sp: 0, from: l[0] || 0, n: l.length };
    l.sort((a, b) => a - b); let mg = -1, at = 0; for (let k = 0; k < l.length; k++) { const g = norm360(l[(k + 1) % l.length] - l[k]) || (l.length === 1 ? 360 : 0); if (g > mg) { mg = g; at = (k + 1) % l.length; } }
    return { sp: 360 - mg, from: l[at], n: l.length };
  }
  function refine(j0) { let b = 1e9, bj = j0; for (let j = j0 - 2.5; j <= j0 + 2.5; j += .05) { const s = spread(j).sp; if (s < b) { b = s; bj = j; } } return { jd: bj, sp: b }; }
  function findBest(years) { const lim = Math.min(JD_MAX, st.jd + years * 365.25); let b = 1e9, bj = st.jd; for (let j = st.jd + 1; j <= lim; j += 2) { const s = spread(j).sp; if (s < b) { b = s; bj = j; } } return refine(bj); }
  function findNext(thr) {
    const lim = Math.min(JD_MAX, st.jd + 300 * 365.25); let j = st.jd, s = spread(j).sp;
    while (j < lim && s <= thr) { j += 2; s = spread(j).sp; } while (j < lim && s > thr) { j += 2; s = spread(j).sp; }
    if (j >= lim) return null; let b = s, bj = j; for (let k = 2; k < 12000 && j + k < JD_MAX; k += 2) { const s2 = spread(j + k).sp; if (s2 < b) { b = s2; bj = j + k; } else if (s2 > thr) break; }
    return refine(bj);
  }

  // ---------- 文字のたすけ ----------
  const fNum = (v, d) => v.toLocaleString('ja-JP', { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 });
  const fAu = v => v < 10 ? v.toFixed(2) : v.toFixed(1);
  const fLight = s => { s = Math.round(s); return s < 60 ? s + '秒' : s < 3600 ? Math.floor(s / 60) + '分' + (s % 60) + '秒' : Math.floor(s / 3600) + '時間' + Math.floor(s % 3600 / 60) + '分'; };
  const fRot = h => (Math.abs(h) < 48 ? Math.abs(h) + '時間' : (Math.abs(h) / 24).toFixed(1) + '日') + (h < 0 ? '（逆向き）' : '');
  const fPer = d => d < 1000 ? d + '日' : (d / 365.25).toFixed(1) + '年';
  const fAge = v => v >= 100 ? fNum(v) : v >= 10 ? v.toFixed(1) : v >= 1 ? v.toFixed(2) : v.toFixed(3);
  const fPx = v => v >= 10 ? v.toFixed(0) : v >= 1 ? v.toFixed(1) : v >= .01 ? v.toFixed(2) : v.toFixed(4);
  const me = () => { const a = parseFloat($('ssAge').value), k = parseFloat($('ssKg').value); return { age: a > 0 && a <= 130 ? a : null, kg: k > 0 && k <= 300 ? k : null }; };

  // ---------- かく ----------
  function render(dt) {
    resize(); TT += dt;
    view.k += ((st.dist === 'real' ? 1 : 0) - view.k) * Math.min(1, dt * 4); view.ks += ((st.size === 'real' ? 1 : 0) - view.ks) * Math.min(1, dt * 4);
    view.au = Math.exp(lerp(Math.log(view.au), Math.log(D.view[st.zoom]), Math.min(1, dt * 4)));
    if (Math.abs(view.k - (st.dist === 'real' ? 1 : 0)) < .002) view.k = st.dist === 'real' ? 1 : 0; if (Math.abs(view.ks - (st.size === 'real' ? 1 : 0)) < .002) view.ks = st.size === 'real' ? 1 : 0;
    x.setTransform(dpr, 0, 0, dpr, 0, 0); x.clearRect(0, 0, cw, ch); x.drawImage(BG, 0, 0, cw, ch);
    for (const s of STARS) { x.fillStyle = 'rgba(' + s[3] + ',' + (.35 + .45 * (.5 + .5 * Math.sin(TT * s[5] + s[4]))).toFixed(2) + ')'; x.beginPath(); x.arc(s[0], s[1], s[2], 0, TAU); x.fill(); }
    const jd = st.jd;
    for (let i = 0; i < N; i++) { const p = CUR[i] = P(i, jd), q = XY(p.x, p.y); SP[i].x = q[0]; SP[i].y = q[1]; SP[i].r = bodyR(PL[i].d / 2, PL[i].es); ANG[i] = p.ang; }
    x.save(); x.beginPath(); x.rect(0, 0, cw, ch); x.clip();

    // ならぶ日：集まっているはんい
    if (st.mode === 'align') { const s = spread(jd); if (s.n >= 2) { const a0 = s.from * RAD, a1 = (s.from + s.sp) * RAD, rr = Math.max(cw, ch); x.beginPath(); x.moveTo(cx, cy); x.arc(cx, cy, rr, -a0, -a1, true); x.closePath(); x.fillStyle = 'rgba(250,204,21,.13)'; x.fill(); x.strokeStyle = 'rgba(250,204,21,.6)'; x.lineWidth = 1; x.setLineDash([5, 5]); x.beginPath(); x.moveTo(cx + Math.cos(a0) * rr, cy - Math.sin(a0) * rr); x.lineTo(cx, cy); x.lineTo(cx + Math.cos(a1) * rr, cy - Math.sin(a1) * rr); x.stroke(); x.setLineDash([]); } }

    // 軌道の線
    if (st.orbit) for (let i = 0; i < N; i++) { const pts = orbit(i), sel = st.sel === PL[i].k; x.beginPath(); for (let k = 0; k <= 96; k++) { const q = XY(pts[k * 2], pts[k * 2 + 1]); k ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]); }
      x.strokeStyle = sel ? 'rgba(165,180,252,.75)' : i === 2 ? 'rgba(96,165,250,.42)' : 'rgba(255,255,255,.16)'; x.lineWidth = sel ? 1.4 : 1; x.stroke(); }

    // 小惑星帯
    if (st.belt) { const dj = jd - J2000, B = BELT; x.fillStyle = 'rgba(205,190,165,.55)';
      for (let k = 0; k < B.n; k++) { const a = B.p[k] + B.w[k] * dj, rr = rpx(B.a[k]); if (rr > R * 1.5) continue; const s = (k & 3) === 0 ? 1.5 : 1; x.fillRect(cx + Math.cos(a) * rr - s / 2, cy - Math.sin(a) * rr - s / 2, s, s); } }

    // 光の輪
    if (st.mode === 'light') { const dAU = C * light.t / AU_KM, rr = rpx(dAU); if (rr < Math.max(cw, ch)) { x.beginPath(); x.arc(cx, cy, Math.max(rr, .5), 0, TAU); x.strokeStyle = 'rgba(253,230,138,.55)'; x.lineWidth = 2; x.shadowColor = '#fde68a'; x.shadowBlur = 10; x.stroke(); x.shadowBlur = 0; } }

    // 尾（軌跡）
    if (st.trail) { const sd = SPD[st.spd][0]; x.lineCap = 'round';
      for (let i = 0; i < N; i++) { const per = st.race ? PL[i].per : PER_J[i], wd = clamp(sd * 1.6, per * .012, per * .6) * (st.race ? 1 : st.dir), n = 18; let px = SP[i].x, py = SP[i].y;
        for (let k = 1; k <= n; k++) { const p = P(i, jd - wd * k / n), q = XY(p.x, p.y), f = 1 - k / (n + 1); x.beginPath(); x.moveTo(px, py); x.lineTo(q[0], q[1]); x.strokeStyle = PL[i].col; x.globalAlpha = .7 * f * f; x.lineWidth = Math.max(1, Math.min(SP[i].r, 5) * .8 * f + .6); x.stroke(); px = q[0]; py = q[1]; } }
      x.globalAlpha = 1; }

    // 火星の逆行：視線と「遠くの星空」
    if (st.mode === 'retro') {
      const Rr = R * 1.03; x.setLineDash([2, 6]); x.strokeStyle = 'rgba(226,232,240,.5)'; x.lineWidth = 1; x.beginPath(); x.arc(cx, cy, Rr, 0, TAU); x.stroke(); x.setLineDash([]);
      const hitRim = (ex, ey, mx, my) => { let dx = mx - ex, dy = my - ey; const l = Math.hypot(dx, dy) || 1; dx /= l; dy /= l; const bx = ex - cx, by = ey - cy, b = bx * dx + by * dy, c = bx * bx + by * by - Rr * Rr, t = -b + Math.sqrt(Math.max(0, b * b - c)); return [ex + dx * t, ey + dy * t]; };
      let pl = null, pq = null;
      for (let k = 60; k >= 0; k--) { const j = jd - k * 4, e = P(2, j), m = P(3, j), qe = XY(e.x, e.y), qm = XY(m.x, m.y), q = hitRim(qe[0], qe[1], qm[0], qm[1]), lon = Math.atan2(m.y - e.y, m.x - e.x) * DEG;
        if (pq) { x.beginPath(); x.moveTo(pq[0], pq[1]); x.lineTo(q[0], q[1]); x.strokeStyle = norm180(lon - pl) < 0 ? '#f87171' : '#7dd3fc'; x.globalAlpha = .25 + .75 * (1 - k / 60); x.lineWidth = 3; x.stroke(); } pl = lon; pq = q; }
      x.globalAlpha = 1; const E = SP[2], M = SP[3], q = hitRim(E.x, E.y, M.x, M.y);
      x.beginPath(); x.moveTo(E.x, E.y); x.lineTo(q[0], q[1]); x.strokeStyle = 'rgba(255,255,255,.85)'; x.lineWidth = 1.3; x.stroke();
      x.fillStyle = '#fff'; x.beginPath(); x.arc(q[0], q[1], 4, 0, TAU); x.fill(); x.strokeStyle = dLon(jd) < 0 ? '#f87171' : '#7dd3fc'; x.lineWidth = 2; x.beginPath(); x.arc(q[0], q[1], 7, 0, TAU); x.stroke();
    }

    // 太陽と惑星
    drawSun(sunR());
    for (let i = 0; i < N; i++) { const s = SP[i]; drawPlanet(i, s.x, s.y, s.r, Math.atan2(s.y - cy, s.x - cx));
      if (s.r < 1.3 && view.ks > .5) { x.strokeStyle = PL[i].col; x.globalAlpha = .55; x.lineWidth = 1; x.beginPath(); x.arc(s.x, s.y, 6, 0, TAU); x.stroke(); x.globalAlpha = 1; } }

    // 光の玉
    if (st.mode === 'light') { const dAU = C * light.t / AU_KM;
      for (let i = 0; i < N; i++) { const p = CUR[i], s = SP[i]; if (!light.hit[i]) { const f = Math.min(1, dAU / p.r3), q = XY(p.x * f, p.y * f); const g = x.createRadialGradient(q[0], q[1], 0, q[0], q[1], 7); g.addColorStop(0, '#fff'); g.addColorStop(.4, 'rgba(253,230,138,.9)'); g.addColorStop(1, 'rgba(253,230,138,0)'); x.fillStyle = g; x.beginPath(); x.arc(q[0], q[1], 7, 0, TAU); x.fill(); }
        else { const a = TT - light.hit[i]; if (a < .9) { x.strokeStyle = 'rgba(253,230,138,' + (1 - a / .9).toFixed(2) + ')'; x.lineWidth = 2; x.beginPath(); x.arc(s.x, s.y, Math.max(s.r, 3) + a * 26, 0, TAU); x.stroke(); } x.fillStyle = '#fde68a'; x.font = '700 10px system-ui,sans-serif'; x.textAlign = 'center'; x.fillText('✓', s.x, s.y - Math.max(s.r, 3) - 4); } } }

    // えらんだ星のしるし
    if (st.sel && st.sel !== 'sun') { const s = SP[IDX[st.sel]], rr = Math.max(s.r * (st.sel === 'saturn' ? 2.5 : 1) + 5, 9); x.strokeStyle = 'rgba(255,255,255,.9)'; x.lineWidth = 1.5; x.setLineDash([4, 4]); x.lineDashOffset = -TT * 8; x.beginPath(); x.arc(s.x, s.y, rr, 0, TAU); x.stroke(); x.setLineDash([]); }

    // 名前
    if (st.names) { x.font = '700 ' + (cw < 420 ? 10.5 : 12) + 'px system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif'; x.textBaseline = 'middle'; x.shadowColor = 'rgba(0,0,0,.9)'; x.shadowBlur = 4; const placed = [];
      [2, 4, 5, 3, 7, 6, 1, 0].forEach(i => { const s = SP[i], sel = st.sel === PL[i].k, d = Math.hypot(s.x - cx, s.y - cy); if (s.x < -20 || s.x > cw + 20 || s.y < -20 || s.y > ch + 20) return;
        let t = PL[i].n; if (st.race) t += ' ' + ((st.jd - st.race.jd0) / PL[i].per).toFixed((st.jd - st.race.jd0) / PL[i].per < 10 ? 2 : 1) + '周';
        const w = x.measureText(t).width, off = Math.max(s.r * (i === 5 ? 2.3 : 1), 3) + 5, right = s.x >= cx ? s.x + off + w < cw - 2 : s.x - off - w < 2, tx = right ? s.x + off : s.x - off - w, ty = clamp(s.y, 8, ch - 8);
        if (!sel && (d < 13 || placed.some(b => Math.abs(b[0] - (tx + w / 2)) < (b[2] + w) / 2 + 2 && Math.abs(b[1] - ty) < 13))) return; placed.push([tx + w / 2, ty, w]);
        x.textAlign = 'left'; x.fillStyle = sel ? '#fff' : 'rgba(226,232,240,.88)'; x.fillText(t, tx, ty); });
      if (st.mode === 'retro') { x.fillStyle = 'rgba(226,232,240,.8)'; x.textAlign = 'center'; x.fillText('外の輪＝遠くの星空（めやす）', cx, ch - 9); }
      x.shadowBlur = 0; }
    x.restore();
  }

  // ---------- グラフ（ケプラーの第3法則） ----------
  function fit2(c) { const w = Math.round(c.clientWidth), h = Math.round(c.clientHeight), d = Math.min(2, window.devicePixelRatio || 1); if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, w, h); return [g, w, h]; }
  function drawGraph() {
    const c = $('ssG'); if (!c.clientWidth) return; const [g, w, h] = fit2(c), L = 46, Rg = 12, T = 14, B = 30, lx = v => L + (Math.log10(v) - Math.log10(.3)) / (Math.log10(40) - Math.log10(.3)) * (w - L - Rg), ly = v => h - B - (Math.log10(v) - Math.log10(.2)) / (Math.log10(200) - Math.log10(.2)) * (h - T - B);
    g.font = '11px system-ui,sans-serif'; g.strokeStyle = 'rgba(148,163,184,.25)'; g.fillStyle = '#94a3b8'; g.lineWidth = 1;
    [1, 10].forEach(v => { g.beginPath(); g.moveTo(lx(v), T); g.lineTo(lx(v), h - B); g.stroke(); g.textAlign = 'center'; g.fillText(v, lx(v), h - B + 13); });
    [1, 10, 100].forEach(v => { g.beginPath(); g.moveTo(L, ly(v)); g.lineTo(w - Rg, ly(v)); g.stroke(); g.textAlign = 'right'; g.fillText(v + '年', L - 5, ly(v) + 4); });
    g.textAlign = 'center'; g.fillText('太陽からのきょり（天文単位・1目もりで10倍）→', (L + w - Rg) / 2, h - 4); g.save(); g.translate(11, T + 4); g.textAlign = 'left'; g.fillText('↑ 1周の時間', 0, 0); g.restore();
    g.strokeStyle = 'rgba(253,230,138,.7)'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(lx(.3), ly(Math.pow(.3, 1.5))); g.lineTo(lx(34), ly(Math.pow(34, 1.5))); g.stroke();
    PL.forEach((p, i) => { const px = lx(p.a), py = ly(p.per / 365.25), sel = st.sel === p.k; g.fillStyle = p.col; g.beginPath(); g.arc(px, py, sel ? 6.5 : 4.5, 0, TAU); g.fill(); if (sel) { g.strokeStyle = '#fff'; g.lineWidth = 1.5; g.stroke(); }
      g.fillStyle = sel ? '#fff' : '#cbd5e1'; g.font = (sel ? '700 ' : '') + '11px system-ui,sans-serif'; const lf = i % 2 && i < 7; g.textAlign = lf ? 'left' : 'right'; g.fillText(p.n, px + (lf ? 8 : -8), py + (lf ? 9 : i === 7 ? 13 : -4)); });
    const k = st.sel && st.sel !== 'sun' ? st.sel : 'mars', p = PL[IDX[k]], yr = p.per / 365.25;
    $('ssGInfo').innerHTML = '黄色い線は「きょりを3回かけた数＝周期を2回かけた数」の線です。<b>' + p.n + '</b>：きょり ' + p.a.toFixed(2) + ' → 3回かけると <b>' + fNum(Math.pow(p.a, 3), 2) + '</b>。1周 ' + yr.toFixed(2) + '年 → 2回かけると <b>' + fNum(yr * yr, 2) + '</b>。公転の速さは1秒に' + p.v + 'km。惑星をタップすると数字が変わります。';
  }

  // ---------- 空での見かけの動き（火星） ----------
  function drawSky() {
    const c = $('ssSky'); if (!c.clientWidth) return; const o = retroNear(st.jd); if (!o) return; const [g, w, h] = fit2(c);
    let mn = 1e9, mx = -1e9, la = 1e9, lb = -1e9; for (const p of o.pts) { mn = Math.min(mn, p[1]); mx = Math.max(mx, p[1]); la = Math.min(la, p[2]); lb = Math.max(lb, p[2]); }
    const pad = 16, sx = (w - pad * 2) / (mx - mn), X = v => w - pad - (v - mn) * sx, sy = Math.min(sx * 3, (h / 2 - 26) / Math.max((lb - la) / 2, .5)), Y = v => h / 2 + 6 - (v - (la + lb) / 2) * sy;
    const r = rng(Math.round(o.opp)); for (let k = 0; k < 60; k++) { g.fillStyle = 'rgba(255,255,255,' + (.15 + r() * .5).toFixed(2) + ')'; g.fillRect(r() * w, r() * h, 1.2, 1.2); }
    g.lineWidth = 1.5; g.strokeStyle = 'rgba(148,163,184,.4)'; g.beginPath(); o.pts.forEach((p, k) => k ? g.lineTo(X(p[1]), Y(p[2])) : g.moveTo(X(p[1]), Y(p[2]))); g.stroke();
    g.lineWidth = 3; g.lineCap = 'round'; for (let k = 1; k < o.pts.length; k++) { const a = o.pts[k - 1], b = o.pts[k]; if (a[0] > st.jd) break; g.strokeStyle = b[1] < a[1] ? '#f87171' : '#7dd3fc'; g.beginPath(); g.moveTo(X(a[1]), Y(a[2])); g.lineTo(X(b[1]), Y(b[2])); g.stroke(); }
    g.font = '11px system-ui,sans-serif'; g.fillStyle = '#cbd5e1'; g.textAlign = 'left'; g.fillText('← 東', 6, 13); g.textAlign = 'right'; g.fillText('西 →', w - 6, 13);
    const md = j => { const t = jst(j); return (t.getUTCMonth() + 1) + '/' + t.getUTCDate(); }, l0 = geo(3, o.opp).lon;
    [[o.s1, '留 '], [o.opp, '衝 '], [o.s2, '留 ']].forEach((s, k) => { const q = geo(3, s[0]), px = X(norm180(q.lon - l0)), py = Y(q.lat); g.fillStyle = '#fde68a'; g.beginPath(); g.arc(px, py, 3, 0, TAU); g.fill(); g.textAlign = 'center'; g.fillText(s[1] + md(s[0]), clamp(px, 30, w - 30), k === 1 ? py + 16 : py - 8); });
    if (st.jd >= o.pts[0][0] && st.jd <= o.pts[o.pts.length - 1][0]) { const q = geo(3, st.jd), px = X(norm180(q.lon - l0)), py = Y(q.lat); g.fillStyle = '#e0563a'; g.beginPath(); g.arc(px, py, 6, 0, TAU); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 1.5; g.stroke(); }
    const back = dLon(st.jd) < 0, yr = jst(o.opp).getUTCFullYear();
    $('ssRetroInfo').innerHTML = 'いまの火星は <b style="color:' + (back ? '#dc2626' : '#0369a1') + '">' + (back ? '逆行（東から西へ）' : '順行（西から東へ）') + '</b>。図は、' + yr + '年の追いこし（衝 ' + fmtDate(o.opp) + 'ごろ）の前後300日に、地球から見た火星が星空の中を動く道すじです（水色＝順行、赤＝逆行。上下は3倍に強調）。逆行は <b>' + fmtDate(o.s1) + 'ごろ〜' + fmtDate(o.s2) + 'ごろ</b>（このページの計算）。';
  }

  // ---------- 画面の文字 ----------
  const lightRows = [];
  function buildUI() {
    $('ssPick').innerHTML = '<button type="button" data-k="sun"><i style="background:' + SUN.col + '"></i>太陽</button>' + PL.map(p => '<button type="button" data-k="' + p.k + '"><i style="background:' + p.col + '"></i>' + p.n + '</button>').join('');
    $('ssAlignSel').insertAdjacentHTML('beforeend', PL.map((p, i) => '<button type="button" data-i="' + i + '" class="on"><i style="background:' + p.col + '"></i>' + p.n + '</button>').join(''));
    $('ssAlignThr').innerHTML = [30, 60, 90, 120].map(v => '<button type="button" data-v="' + v + '"' + (v === align.thr ? ' class="on"' : '') + '>' + v + '°</button>').join('');
    $('ssLightRate').innerHTML = D.lightRates.map(v => '<button type="button" data-v="' + v + '"' + (v === light.rate ? ' class="on"' : '') + '>1秒で' + (v / 60) + '分</button>').join('');
    $('ssLight').innerHTML = PL.map(p => '<li><b>' + p.n + '</b><span><i></i></span><em></em></li>').join('');
    document.querySelectorAll('#ssLight li').forEach(li => lightRows.push([li, li.querySelector('i'), li.querySelector('em')]));
  }
  function note(s) { st.note = s; $('ssNote').innerHTML = s; }
  const NOTES = {
    free: '👆 惑星をタップすると、くわしいカードが出ます。日付を動かすと、その日の並びになります。',
    race: '🏁 「ならべてスタート」をおすと、8つの惑星を一直線にならべて、いっせいに回します。名前の横の数字は、回った回数です（競走中は本当の並びではありません）。',
    retro: '🔁 白い線は、地球から火星を見ている向きです。地球が火星を追いこすあいだ、外の輪の上の点が逆向き（赤）に動きます。「次の逆行の少し前へ」をおしてみましょう。',
    light: '💡 太陽から出た光の玉が、それぞれの惑星にとどくまでの時間です。内側の4つはすぐですが、海王星までは約4時間かかります。',
    align: '📏 黄色いおうぎ形は、えらんだ惑星が、太陽から見て集まっているはんいです。角度が小さいほど、よくならんでいます。',
  };
  let lastDay = '', lastSub = '', lastScale = '';
  function updateText(force) {
    const day = st.race ? 'スタートから ' + fNum(st.jd - st.race.jd0) + '日' : fmtDate(st.jd) + (st.spd === 0 && st.mode !== 'light' ? ' ' + jst(st.jd).getUTCHours() + '時' : '');
    if (day !== lastDay) { lastDay = day; $('ssDate').textContent = day; if (document.activeElement !== $('ssDateIn')) $('ssDateIn').value = iso(st.jd); }
    let sub;
    if (st.mode === 'light') sub = '光が出てから ' + fLight(light.t) + (light.on ? '' : light.t > 0 ? '（海王星にとどきました）' : '');
    else if (st.race) sub = '地球が ' + ((st.jd - st.race.jd0) / PL[2].per).toFixed(2) + '周するあいだに…（1秒＝' + SPD[st.spd][1] + '）';
    else sub = (st.play ? '1秒＝' + SPD[st.spd][1] + (st.dir < 0 ? '（過去へ）' : '') : '一時停止中') + '・日本時間';
    if (sub !== lastSub) { lastSub = sub; $('ssSub').textContent = sub; }
    const sc = st.dist + st.size + st.zoom + Math.round(R) + (view.k > .99 || view.k < .01) + (view.ks > .99 || view.ks < .01);
    if (force || sc !== lastScale) { lastScale = sc; const k = kmToPx(), sd = D.sunD * k, ed = PL[2].d * k, jd2 = PL[4].d * k; let t;
      if (st.size === 'real' && st.dist === 'real') t = '<b>きょりも大きさも本当の比</b>です。この画面では、太陽の直径は ' + fPx(sd) + 'ピクセル、木星は ' + fPx(jd2) + 'ピクセル、地球は ' + fPx(ed) + 'ピクセル。1ピクセルより小さいので、見えるように小さな点と丸いしるしでかいています。太陽系は、ほとんどが何もない空間です。';
      else if (st.size === 'real') t = '<b>大きさだけ本当の比</b>です（太陽の半径を' + D.sunReal + 'ピクセルとした設定）。太陽の直径は地球の約' + Math.round(D.sunD / PL[2].d) + '倍、木星は地球の約' + (PL[4].d / PL[2].d).toFixed(1) + '倍。きょりは見やすくつめています。';
      else if (st.dist === 'real') t = '<b>きょりは本当の比</b>です。内側の4つの惑星は、太陽のすぐ近くにかたまっています。「見るはんい」で拡大できます。大きさは見やすく大きくかいています。';
      else t = 'きょりも大きさも、<b>見やすくした表示</b>です（設定）。「本当の比」に切りかえると、太陽系の本当の広さがわかります。';
      $('ssScale').innerHTML = t; }
    if (st.mode === 'light') lightRows.forEach((r, i) => { const ti = light.ti[i], f = clamp(light.t / ti, 0, 1), hit = !!light.hit[i]; r[1].style.width = (f * 100).toFixed(1) + '%'; r[0].className = hit ? 'hit' : ''; r[2].textContent = (hit ? '✓ ' : '') + fLight(ti); });
    if (st.mode === 'align') { const s = spread(st.jd), t = s.n < 2 ? '惑星を2つ以上えらんでください。' : 'えらんだ' + s.n + '個の広がり：いま <b>' + s.sp.toFixed(1) + '°</b>（' + fmtDate(st.jd) + '・太陽から見た向き）' + (align.msg ? '<br>' + align.msg : ''); if (t !== $('ssAlignInfo')._t) { $('ssAlignInfo')._t = t; $('ssAlignInfo').innerHTML = t; } }
  }
  function cardHTML(k) {
    const m = me();
    if (k === 'sun') return '<h3><i style="background:' + SUN.col + '"></i>太陽</h3><p class="ty">自分で光っている星（恒星）。太陽系の中心</p><dl>'
      + '<div><dt>直径</dt><dd>' + fNum(D.sunD) + 'km<small>地球の約' + Math.round(D.sunD / PL[2].d) + '倍</small></dd></div>'
      + '<div><dt>表面の温度</dt><dd>約' + fNum(Math.round((D.sunT - 273) / 100) * 100) + '℃<small>' + fNum(D.sunT) + 'K</small></dd></div>'
      + '<div><dt>地球までのきょり</dt><dd>' + (PL[2].dist / 100).toFixed(2) + '億km<small>光で' + fLight(PL[2].dist * 1e6 / C) + '</small></dd></div></dl>';
    const i = IDX[k], p = PL[i], h = CUR[i] && !st.race ? CUR[i] : helio(i, st.jd), ls = p.dist * 1e6 / C;
    let s = '<h3><i style="background:' + p.col + '"></i>' + p.n + '</h3><p class="ty">' + p.type + '・太陽から' + (i + 1) + '番目</p><dl>'
      + '<div><dt>直径</dt><dd>' + fNum(p.d) + 'km<small>地球の' + (p.d / PL[2].d).toFixed(2) + '倍</small></dd></div>'
      + '<div><dt>太陽からのきょり（平均）</dt><dd>' + (p.dist / 100).toFixed(2) + '億km<small>' + p.a.toFixed(2) + '天文単位・いまは' + h.r3.toFixed(2) + '</small></dd></div>'
      + '<div><dt>公転周期（1周）</dt><dd>' + fPer(p.per) + '<small>1秒に' + p.v + 'km進む</small></dd></div>'
      + '<div><dt>自転周期（1回転）</dt><dd>' + fRot(p.rot) + '</dd></div>'
      + '<div><dt>衛星の数</dt><dd>' + p.moons + '<small>' + D.fsDate + '時点・NASA</small></dd></div>'
      + '<div><dt>太陽の光がとどくまで</dt><dd>' + fLight(ls) + '<small>平均の温度 ' + p.temp + '℃</small></dd></div></dl>';
    const a = [];
    if (m.age != null) a.push('年齢は <b>' + fAge(m.age * D.pE / p.per) + '才</b>');
    if (m.kg != null) a.push('体重計の目もりは <b>' + (m.kg * p.g / D.gE).toFixed(1) + 'kg</b>');
    s += '<p class="me">' + (a.length ? 'あなたは' + p.n + 'では、' + a.join('、') + ' です。' : '下の④に年齢と体重を入れると、' + p.n + 'での年齢と体重計の目もりが出ます。') + '</p>';
    return s;
  }
  function select(k, quiet) { st.sel = k; document.querySelectorAll('#ssPick button').forEach(b => b.classList.toggle('on', b.dataset.k === k)); $('ssCard').innerHTML = cardHTML(k); if (st.mode === 'race') drawGraph(); if (!quiet && st.mode === 'free') note('🔎 <b>' + (k === 'sun' ? '太陽' : PL[IDX[k]].n) + '</b> のカードを下に出しました。'); }
  function meTable() {
    const m = me(); let s = '<tr><th>惑星</th><th>1年の長さ</th><th>' + (m.age != null ? '年齢' : '地球の1才は') + '</th><th>' + (m.kg != null ? '体重計' : '重さは地球の') + '</th></tr>';
    PL.forEach(p => { s += '<tr><td>' + p.n + '</td><td>' + fPer(p.per) + '</td><td><b>' + fAge((m.age != null ? m.age : 1) * D.pE / p.per) + '才</b></td><td><b>' + (m.kg != null ? (m.kg * p.g / D.gE).toFixed(1) + 'kg' : (p.g / D.gE).toFixed(2) + '倍') + '</b></td></tr>'; });
    $('ssMeTbl').innerHTML = s; if (st.sel) $('ssCard').innerHTML = cardHTML(st.sel);
  }
  function chips(id, key, val) { document.querySelectorAll('#' + id + ' button').forEach(b => b.classList.toggle('on', b.dataset[key] === String(val))); }
  function ui() {
    chips('ssMode', 'm', st.mode); chips('ssDist', 'v', st.dist); chips('ssSize', 'v', st.size); chips('ssZoom', 'v', st.zoom);
    document.querySelectorAll('#ssZoom button').forEach(b => b.disabled = st.dist !== 'real');
    document.querySelectorAll('#ssShow button').forEach(b => b.classList.toggle('on', !!st[b.dataset.k]));
    $('orbit').value = st.orbit ? 1 : 0; $('spd').value = st.spd; $('spdL').textContent = '1秒で' + SPD[st.spd][1];
    $('pause').textContent = st.play ? '⏸ 一時停止' : '▶ 再生'; $('ssDir').textContent = st.dir > 0 ? '▶ 未来へ' : '◀ 過去へ';
    ['race', 'retro', 'light', 'align'].forEach(m => $('ssM_' + m).hidden = st.mode !== m);
    $('ssRaceEnd').disabled = !st.race;
    updateText(true); if (st.mode === 'race') drawGraph(); if (st.mode === 'retro') drawSky();
  }

  // ---------- 操作 ----------
  function setJD(jd) { st.jd = clamp(jd, JD_MIN, JD_MAX); if (st.race) st.race = null; if (st.mode === 'light') startLight(); if (st.sel) $('ssCard').innerHTML = cardHTML(st.sel); lastDay = ''; }
  function startLight() { light.t = 0; light.on = true; light.hit.fill(0); for (let i = 0; i < N; i++) light.ti[i] = helio(i, st.jd).r3 * AU_KM / C; }
  function startRace() { st.race = { jd0: st.jd, a0: Math.PI / 2 }; st.play = true; st.dir = 1; }
  function setMode(m) {
    if (st.mode === m) return;
    if (st.mode === 'race') st.race = null; if (st.mode === 'light') light.on = false;
    if (saved) { st.dist = saved.dist; st.zoom = saved.zoom; st.spd = saved.spd; saved = null; }
    st.mode = m; align.msg = '';
    if (m !== 'free' && m !== 'align') saved = { dist: st.dist, zoom: st.zoom, spd: st.spd };
    if (m === 'race') { st.dist = 'easy'; st.spd = 4; }
    if (m === 'retro') { st.dist = 'real'; st.zoom = 'mars'; st.spd = 3; st.names = true; st.play = true; st.dir = 1; select('mars', true); }
    if (m === 'light') { st.dist = 'real'; st.zoom = 'all'; st.play = true; startLight(); }
    note(NOTES[m]); ui();
  }
  $('ssMode').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setMode(b.dataset.m); });
  $('pause').addEventListener('click', () => { st.play = !st.play; ui(); });
  $('ssDir').addEventListener('click', () => { st.dir = -st.dir; st.play = true; ui(); });
  $('ssToday').addEventListener('click', () => { setJD(nowJD()); ui(); note('📅 今日（' + fmtDate(st.jd) + '）の並びにもどしました。'); });
  $('ssDateIn').addEventListener('change', e => { const j = parseISO(e.target.value); if (!isNaN(j)) { setJD(j); ui(); note('📅 ' + fmtDate(st.jd) + ' の並びです。'); } });
  $('ssJump').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const t = new Date((st.jd - 2440587.5) * 864e5); if (b.dataset.y) t.setUTCFullYear(t.getUTCFullYear() + +b.dataset.y); else t.setUTCMonth(t.getUTCMonth() + +b.dataset.mo); setJD(t.getTime() / 864e5 + 2440587.5); ui(); });
  $('spd').addEventListener('input', e => { st.spd = +e.target.value; ui(); });
  $('ssDist').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.dist = b.dataset.v; ui(); });
  $('ssSize').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.size = b.dataset.v; ui(); });
  $('ssZoom').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || b.disabled) return; st.zoom = b.dataset.v; ui(); });
  $('ssShow').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st[b.dataset.k] = !st[b.dataset.k]; ui(); });
  $('ssPick').addEventListener('click', e => { const b = e.target.closest('button'); if (b) select(b.dataset.k); });
  $('ssAge').addEventListener('input', meTable); $('ssKg').addEventListener('input', meTable);
  $('ssRaceGo').addEventListener('click', () => { startRace(); ui(); note('🏁 スタート！ 内側の惑星ほど、どんどん先に行きます。地球が1周するあいだに、水星は約4周、海王星はほとんど動きません。'); });
  $('ssRaceEnd').addEventListener('click', () => { st.race = null; ui(); note('本当の並び（' + fmtDate(st.jd) + '）にもどしました。'); });
  let retroGone = 0;
  function gotoRetro(o) { if (!o) return; RET = o; retroGone = o.opp; st.jd = clamp(o.s1 - 45, JD_MIN, JD_MAX); st.play = true; st.dir = 1; st.spd = 3; lastDay = ''; ui(); note('🔁 ' + fmtDate(o.s1) + 'ごろから逆行がはじまります。外の輪の点が赤くなって、もどりはじめるのを見ていてください。'); }
  $('ssRetroGo').addEventListener('click', () => { let o = nextOpp(st.jd + 60); if (Math.abs(o - retroGone) < 1) o = nextOpp(o + 200);   // 同じ逆行にいるときは、その次へ
    if (!isNaN(o) && o < JD_MAX - 200) gotoRetro(retroAt(o)); });
  $('ssRetroPrev').addEventListener('click', () => { const c = retroNear(st.jd), o = nextOpp((c ? Math.min(c.opp, st.jd) : st.jd) - 900); if (!isNaN(o) && o > JD_MIN + 200) gotoRetro(retroAt(o)); });
  $('ssLightGo').addEventListener('click', () => { startLight(); st.play = true; ui(); });
  $('ssLightRate').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; light.rate = +b.dataset.v; chips('ssLightRate', 'v', light.rate); });
  $('ssAlignSel').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const i = +b.dataset.i; align.sel[i] = !align.sel[i]; b.classList.toggle('on', align.sel[i]); align.msg = ''; updateText(true); });
  $('ssAlignThr').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; align.thr = +b.dataset.v; chips('ssAlignThr', 'v', align.thr); });
  function alignGo(r, txt) { if (!r) { align.msg = 'この先300年（2999年まで）では見つかりませんでした。惑星をへらすか、角度を広げてみてください。'; updateText(true); return; } st.jd = r.jd; st.play = false; lastDay = ''; align.msg = txt + '：<b>' + fmtDate(r.jd) + '</b>（広がり ' + r.sp.toFixed(1) + '°）。一時停止しています。'; ui(); if (st.sel) $('ssCard').innerHTML = cardHTML(st.sel); }
  $('ssAlignBest').addEventListener('click', () => { if (spread(st.jd).n < 2) return; alignGo(findBest(100), 'この先100年でいちばん集まる日'); });
  $('ssAlignNext').addEventListener('click', () => { if (spread(st.jd).n < 2) return; alignGo(findNext(align.thr), '次に' + align.thr + '°の中に集まる日'); });
  function pick(e) { const r = cv.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top; let b = null, bd = 26; for (let i = 0; i < N; i++) { const d = Math.hypot(SP[i].x - mx, SP[i].y - my) - Math.min(SP[i].r, 14); if (d < bd) { bd = d; b = PL[i].k; } } if (!b && Math.hypot(mx - cx, my - cy) < Math.max(sunR(), 12) + 6) b = 'sun'; return b; }
  cv.addEventListener('click', e => { const k = pick(e); if (k) select(k); });

  // ---------- シェア ----------
  function shareText() {
    const m = me();
    if (m.age != null) return '🪐 太陽系シミュレーターでしらべたら、わたしは水星では' + fAge(m.age * D.pE / PL[0].per) + '才、海王星では' + fAge(m.age * D.pE / PL[7].per) + '才だった！ 今日の惑星の並びも見られるよ。';
    return '🪐 8つの惑星がそれぞれの速さで太陽を回る…太陽系シミュレーター、内側ほど速いのが分かる。' + fmtDate(st.jd) + 'の惑星の並びを見たよ。';
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  let vis = true, tPrev = performance.now(), skyT = 0;
  if ('IntersectionObserver' in window) new IntersectionObserver(es => es.forEach(e => vis = e.isIntersecting), { rootMargin: '160px' }).observe(cv);
  function tick(dt) {
    if (st.mode === 'light') { if (st.play && light.on) { light.t += dt * light.rate; let all = true; for (let i = 0; i < N; i++) { if (!light.hit[i] && light.t >= light.ti[i]) light.hit[i] = TT || 1e-3; if (!light.hit[i]) all = false; } if (all) { light.on = false; light.t = Math.max.apply(null, light.ti); } } }
    else if (st.play) { st.jd += dt * SPD[st.spd][0] * (st.race ? 1 : st.dir); if (st.jd <= JD_MIN || st.jd >= JD_MAX) { st.jd = clamp(st.jd, JD_MIN, JD_MAX); st.play = false; ui(); } }
  }
  function loop(now) {
    const dt = clamp((now - tPrev) / 1000, 0, .05); tPrev = now;
    try { tick(dt); if (!vis) for (let i = 0; i < N; i++) ANG[i] = P(i, st.jd).ang;   // 画面の外でも、下の3D表示は動かす
      if (vis) { render(dt); if (st.mode === 'retro' && (skyT += dt) > .12) { skyT = 0; drawSky(); } } updateText(false); } catch (e) { console.error(e); }
    requestAnimationFrame(loop);
  }
  buildUI(); resize(); select('earth', true); meTable(); note(NOTES.free); ui(); render(.016);
  window.addEventListener('resize', () => { if (st.mode === 'race') drawGraph(); if (st.mode === 'retro') drawSky(); });
  requestAnimationFrame(loop);

  // ---------- テスト用 ----------
  window.__t = {
    setDate(s) { const j = typeof s === 'number' ? s : parseISO(s); if (isNaN(j)) return false; setJD(j); ui(); render(.016); return iso(st.jd); },
    pos(jd) { const o = {}; PL.forEach((p, i) => o[p.k] = +helio(i, jd == null ? st.jd : jd).lon.toFixed(4)); return o; },
    helio(k, jd) { return helio(IDX[k], jd == null ? st.jd : jd); }, geo(k, jd) { return geo(IDX[k], jd == null ? st.jd : jd); },
    set(o) { o = o || {}; if (o.mode != null) setMode(o.mode); if (o.scale != null) st.dist = o.scale === 'real' ? 'real' : 'easy'; if (o.dist != null) st.dist = o.dist; if (o.size != null) st.size = o.size; if (o.zoom != null) st.zoom = o.zoom;
      ['orbit', 'trail', 'names', 'belt', 'play'].forEach(k => { if (o[k] != null) st[k] = !!o[k]; }); if (o.speed != null) st.spd = clamp(Math.round(+o.speed), 0, 8); if (o.dir != null) st.dir = o.dir < 0 ? -1 : 1;
      if (o.snap) { view.k = st.dist === 'real' ? 1 : 0; view.ks = st.size === 'real' ? 1 : 0; view.au = D.view[st.zoom]; } ui(); render(.016); return this.s; },
    card(k) { select(k); return $('ssCard').textContent; }, me(age, kg) { $('ssAge').value = age == null ? '' : age; $('ssKg').value = kg == null ? '' : kg; meTable(); return $('ssMeTbl').textContent; },
    step(days) { st.jd = clamp(st.jd + (+days || 0), JD_MIN, JD_MAX); lastDay = ''; render(.016); updateText(true); return iso(st.jd); },
    race() { startRace(); ui(); }, light(sec) { if (sec != null) { light.t = +sec; for (let i = 0; i < N; i++) light.hit[i] = light.t >= light.ti[i] ? 1e-3 : 0; } render(.016); updateText(true); return { t: light.t, ti: light.ti.slice(), hit: light.hit.map(h => !!h) }; },
    retro(jd) { const o = retroAt(nextOpp(jd == null ? st.jd : jd)); return { start: iso(o.s1), opp: iso(o.opp), end: iso(o.s2), jd: [o.s1, o.opp, o.s2] }; },
    spread(jd) { return spread(jd == null ? st.jd : jd); }, findBest, findNext, iso, fmtDate, jdOf, periods: PER_J,
    get s() { return { jd: st.jd, date: iso(st.jd), play: st.play, dir: st.dir, speed: st.spd, speedDays: SPD[st.spd][0], dist: st.dist, size: st.size, zoom: st.zoom, orbit: st.orbit, trail: st.trail, names: st.names, belt: st.belt, sel: st.sel, mode: st.mode, race: !!st.race,
      view: { k: view.k, ks: view.ks, au: view.au, R: R, cw: cw, ch: ch, dpr: dpr }, px: PL.map((p, i) => ({ k: p.k, x: +SP[i].x.toFixed(1), y: +SP[i].y.toFixed(1), r: +SP[i].r.toFixed(4) })), sunR: sunR(),
      light: { t: light.t, on: light.on, rate: light.rate }, marsRetro: dLon(st.jd) < 0, spread: spread(st.jd).sp, belt_n: BELT.n, note: st.note, share: shareText(), solarAng: ANG.slice() }; },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    js = JS.replace("/*DATA*/null", json.dumps(DATA, ensure_ascii=False))
    body = BODY.replace("/*SKY3D*/", SKY3D)
    ld_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": url, "description": DESC,
              "applicationCategory": "EducationalApplication", "operatingSystem": "Any", "inLanguage": "ja", "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"},
              "publisher": {"@type": "Organization", "name": "シミュラボ", "url": BASE + "/"},
              "image": [f"{url}solar-system-1.png", f"{url}solar-system-2.png"]}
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
<link rel="stylesheet" href="../../assets/three/sim3d.css?v=1">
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
<style id="rika-fig-style">.rika-figs{{margin:8px 0 22px}}.rika-fig{{margin:0 0 18px}}.rika-fig a.zoom{{display:block}}.rika-fig img{{display:block;width:100%;height:auto;border:1px solid var(--line,#e2ded4);border-radius:8px;background:#faf8f3}}.rika-fig figcaption{{font-size:13.5px;line-height:1.7;margin-top:6px;color:var(--ink-2,#3d434b)}}.rika-fig .dl{{white-space:nowrap;margin-left:6px;font-size:12.5px}}.rika-figs .fig-note{{font-size:12.5px;color:var(--ink-2,#3d434b);margin:0}}</style>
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
    <h1>{esc(NAME)}</h1>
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

<!-- rika-links:start -->
  <section class="rika-box" aria-label="理科の授業で使うとき" style="margin:28px 0;padding:18px 18px 14px;border:1px solid var(--line,#e3ded3);border-radius:12px;">
    <h2 style="margin-top:0;">🔬 理科の授業で使うとき</h2>
    <ul style="margin:0 0 12px;padding-left:1.2em;line-height:1.7;"><li><b>中3 太陽系と恒星</b>　8つの惑星の公転の速さの違い。内側の惑星ほど速く回る。</li><li><b>物理 万有引力</b>　太陽からの距離と公転の速さの関係（ケプラーの法則）を見る。</li><li><b>地学 宇宙の構造（太陽系）</b>　惑星の公転の速さの違いを見る。</li></ul>
    <p style="font-size:13.5px;font-weight:700;margin:0 0 8px;">同じ単元の授業向けシミュ</p><div class="related-grid"><a class="related-card" href="../kougousei/"><span class="e">🔬</span><span>光合成と呼吸のシミュレーター（気体の出入り・BTB溶液・ヨウ素液・蒸散）</span></a><a class="related-card" href="../saibou-bunretsu/"><span class="e">🔬</span><span>細胞分裂シミュレーター（体細胞分裂・減数分裂と受精）</span></a><a class="related-card" href="../chisou/"><span class="e">🔬</span><span>地層のでき方と柱状図シミュレーター（鍵層・化石・断層・しゅう曲）</span></a><a class="related-card" href="../kazan-kaseigan/"><span class="e">🔬</span><span>火山の形と火成岩シミュレーター（マグマのねばりけ・冷え方）</span></a></div>
    <p style="margin:12px 0 0;"><a href="../../rika/#chu">中学校の単元から授業向けシミュを探す（小学校〜高校・103本）→</a></p>
  </section>
<!-- rika-links:end -->
  <nav class="related" aria-label="related">
    <h2>関連するシミュレーター</h2>
    <div class="related-grid">{rel}</div>
  </nav>

  <section class="req-banner">
    <h2>💡 こんなシミュも見てみたい？</h2>
    <p>あなたの「これ見てみたい」を送ってください。面白い案から実際に作って、できたらお知らせします。</p>
    <a class="btn btn-primary" style="width:auto;display:inline-flex;padding:14px 30px;" href="../../request/">リクエストする →</a>
    <div style="margin-top:12px;"><a href="../../board/" style="font-size:13px;font-weight:800;">📋 みんなのリクエストと進み具合を見る →</a></div>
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
<!-- sky3d-loader:start -->
<script>(()=>{{const el=document.getElementById('view3d');if(!el)return;const go=()=>import('./view3d.js?v=1').catch(()=>{{const l=el.querySelector('.load');if(l)l.textContent='3D表示を読み込めませんでした';}});if('IntersectionObserver' in window){{const io=new IntersectionObserver(es=>{{if(es[0].isIntersecting){{io.disconnect();go();}}}},{{rootMargin:'300px'}});io.observe(el);}}else go();}})();</script>
<!-- sky3d-loader:end -->
<script src="../../assets/share-counter.js?v=4"></script>
<script>ShareCounter.initSim({{ simId:'{SLUG}', badgeEl:document.getElementById('shareCount'), shareBtnIds:['shareBtn'] }});</script>
<script src="../../assets/result-fx.js?v=4"></script>
<script src="../../assets/lang-toggle.js?v=4"></script>
</body>
</html>
"""


if __name__ == "__main__":
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out, os.path.getsize(out), "bytes")
    print("  位置の検算（このページ − JPL Horizons, 度）  水星 金星 地球 火星 木星 土星 天王星 海王星")
    for k, v in CHECK.items():
        print("   ", k, " ".join(f"{d:+.3f}" for d in v))
    print(f"  最大の差：1800〜2050年 {ERR_IN:.3f}°／それ以外 {ERR_OUT:.3f}°／2026-12-09 {ERR_TODAY:.3f}°")
    print(f"  ケプラー a³ と T² のちがい 最大 {KEP_MAX:.3f}%")
    print(f"  火星の逆行（計算・日本時間） 留 {R27_TXT[0]}／衝 {R27_TXT[1]}／留 {R27_TXT[2]}  ← 国立天文台 {NAOJ_MARS_2027}")
    r25 = mars_retro(jd_of("2024-06-01T00:00"))
    print("  参考：2024〜25年の逆行（計算）", [jst(v) for v in r25])
    print("  光がとどく時間", [f_light(s) for s in LIGHT_S], f" 火星の会合周期 {SYN_MARS:.1f}日")
