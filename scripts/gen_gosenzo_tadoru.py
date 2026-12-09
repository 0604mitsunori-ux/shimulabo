# -*- coding: utf-8 -*-
"""ご先祖様をたどるシミュレーター（2026-12-09・リクエスト「名前を記入してご先祖様を知る」）
   sims/gosenzo-tadoru/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_gosenzo_tadoru.py
   名前から本当の先祖はわからないので、「自分を根にした家系図の木がさかのぼって伸び、ご先祖が“いつごろ・何人”いたか」を見るページ。
   ① 名前（ブラウザの中だけ・送らない・保存しない）と生まれた年・1世代の年数 → 木が上へ枝分かれして伸び、世代が増えると光の扇になる
   ② 各世代の「何年ごろ・何時代・そのころの出来事・人数（2のn乗）」 ③ 先祖の数 vs そのころの日本の人口（追いこす世代＝先祖の重なり）
   ④ 木の1点をタップ → そこから自分までの線が消えて自分も消える → もどす。 どれも計算上の「めやす」。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "gosenzo-tadoru"
NAME = "ご先祖様をたどるシミュレーター"
CAT = "ふしぎ・現象"
TITLE = "ご先祖様をたどるシミュレーター｜家系図の木がのびて、何代前に何人いたか・いつの時代かがわかる｜シミュラボ"
DESC = ("名前と生まれた年を入れると、自分を出発点にした家系図の木が上へのびていくシミュレーター。"
        "10代前は1,024人、20代前は1,048,576人。何年ごろ・何時代のご先祖かと、そのころの日本の人口もわかります。"
        "ご先祖の数が人口を追いこす「先祖の重なり」もグラフで説明。名前はどこにも送りません。")
OG_T = "ご先祖様をたどると\n何代前に何人いる？"
OG_D = "名前と生まれた年を入れると、家系図の木が上へのびて「いつごろ・何人」のご先祖がいたかがわかります。名前はどこにも送りません。"
H1 = "ご先祖様をたどるシミュレーター"
LEAD = ("名前と生まれた年を入れると、あなたを出発点にした家系図の木が、お父さん・お母さん、おじいさん・おばあさん…と上へのびていきます。"
        "ご先祖様が「いつごろ・何人」いたかを、時代の絵といっしょに見てみましょう。")
NOTE1 = ("⚠️ はじめに：名前から本当のご先祖の名前や身分がわかるわけではありません。"
         "名前は木のいちばん下に表示するためだけに使い、どこにも送りません（保存もしません）。")
NOTE2 = ("💌 このシミュレーターは、リクエスト「名前を記入してご先祖様を知る」から作りました。"
         "ご先祖の数・年・時代は、計算で出した「めやす」です。")

# ---------- 使う数字（JS と同じ表。出どころは「参考にした資料」。2026-12-09 に確認） ----------
# 近代以前の人口：国立社会保障・人口問題研究所『人口統計資料集 2025』表1-6「近代以前の日本人口」（鬼頭宏『人口から読む日本の歴史』講談社，2000年による）。単位 千人。
KITO = [(725, 4512.2), (800, 5506.2), (1150, 6836.9), (1600, 12273.0), (1721, 31278.5), (1786, 30103.8), (1792, 29869.7), (1846, 32297.2)]
KITO_ERA = {725: "奈良", 800: "平安", 1150: "平安", 1600: "慶長", 1721: "享保", 1786: "天明", 1792: "寛政", 1846: "弘化"}
# 1872年〜：同 表1-1「総人口および人口増加：1872〜2023年」（総務省統計局『国勢調査報告』など。1872・1900年は旧内閣統計局の推計）。単位 千人。
MODERN = [(1872, 34806), (1900, 43847), (1920, 55963), (1925, 59737), (1930, 64450), (1935, 69254), (1940, 71933), (1945, 72147),
          (1950, 83200), (1955, 89276), (1960, 93419), (1965, 98275), (1970, 104665), (1975, 111940), (1980, 117060), (1985, 121049),
          (1990, 123611), (1995, 125570), (2000, 126926), (2005, 127768), (2010, 128057), (2015, 127095), (2020, 126146), (2023, 124352)]
POP = KITO + MODERN
POP_MIN = POP[0][0]
# 母の平均出生年齢（歳）：同 表4-16「出生順位別合計特殊出生率および平均出生年齢：1950〜2023年」（年齢別出生率をもとにした値）。(総数, 第1子)
AGE = {1950: (29.62, 24.83), 1975: (27.46, 25.66), 2000: (29.65, 28.00), 2023: (32.01, 30.72)}
GEN_DEF = 29.6    # 1950年の総数 29.62歳 → 初期値（表でいちばん古い年）
YEAR_DEF = 2015
GEN_CHIPS = [(29.6, "1950年 29.6歳"), (27.5, "1975年 27.5歳"), (29.7, "2000年 29.7歳"), (32.0, "2023年 32.0歳")]
MAXN = 40

ERAS = [  # はじまりの年, キー, 名前, 表示
    (2019, "reiwa", "令和", "令和"), (1989, "heisei", "平成", "平成"), (1926, "showa", "昭和", "昭和"), (1912, "taisho", "大正", "大正時代"),
    (1868, "meiji", "明治", "明治時代"), (1603, "edo", "江戸", "江戸時代"), (1573, "azuchi", "安土桃山", "安土桃山時代"),
    (1336, "muromachi", "室町", "室町時代"), (1333, "kenmu", "建武", "建武の新政のころ"), (1185, "kamakura", "鎌倉", "鎌倉時代"),
    (794, "heian", "平安", "平安時代"), (710, "nara", "奈良", "奈良時代"),
]
EVENTS = [
    (710, "奈良の平城京に都がうつる"), (743, "墾田永年私財法が出される"), (752, "東大寺の大仏の開眼式"), (794, "京都の平安京に都がうつる"),
    (804, "最澄と空海が唐（中国）へわたる"), (866, "応天門の変"), (894, "遣唐使がとりやめになる"), (905, "『古今和歌集』がまとめられる"),
    (1016, "藤原道長が摂政になる"), (1053, "平等院鳳凰堂ができる"), (1086, "白河上皇が院政を始める"), (1124, "中尊寺金色堂ができる"),
    (1156, "保元の乱"), (1167, "平清盛が太政大臣になる"), (1185, "壇ノ浦の戦いで平氏がほろびる"), (1192, "源頼朝が征夷大将軍になる"),
    (1221, "承久の乱"), (1232, "御成敗式目ができる"), (1274, "元がせめてくる（文永の役）"), (1281, "元がふたたびせめてくる（弘安の役）"),
    (1333, "鎌倉幕府がほろびる"), (1338, "足利尊氏が征夷大将軍になる"), (1392, "南北朝が1つにまとまる"), (1397, "足利義満が金閣を建てる"),
    (1428, "正長の土一揆"), (1467, "応仁の乱が始まる"), (1488, "加賀の一向一揆"), (1549, "ザビエルがキリスト教を伝える"),
    (1573, "室町幕府がほろびる"), (1582, "本能寺の変"), (1590, "豊臣秀吉が全国を統一する"), (1600, "関ヶ原の戦い"),
    (1603, "徳川家康が江戸幕府を開く"), (1637, "島原・天草一揆"), (1657, "江戸で明暦の大火"), (1689, "松尾芭蕉が『おくのほそ道』の旅に出る"),
    (1707, "富士山が噴火する（宝永噴火）"), (1716, "享保の改革が始まる"), (1732, "享保のききん"), (1774, "『解体新書』が出版される"),
    (1787, "寛政の改革が始まる"), (1821, "伊能忠敬の測量をもとにした日本地図が完成"), (1837, "大塩平八郎の乱"), (1853, "ペリーが浦賀に来る"),
    (1868, "元号が明治になる"), (1872, "新橋〜横浜に鉄道が開業"), (1889, "大日本帝国憲法が発布される"), (1904, "日露戦争が始まる"),
    (1912, "元号が大正になる"), (1923, "関東大震災"), (1926, "元号が昭和になる"), (1945, "太平洋戦争が終わる"),
    (1964, "東京オリンピック・東海道新幹線の開業"), (1970, "大阪で万国博覧会"), (1989, "元号が平成になる"), (1995, "阪神・淡路大震災"),
    (2011, "東日本大震災"), (2019, "元号が令和になる"),
]
EV_NEAR = 40
assert all(POP[i][0] < POP[i + 1][0] for i in range(len(POP) - 1)) and all(EVENTS[i][0] < EVENTS[i + 1][0] for i in range(len(EVENTS) - 1))


def rnd(x): return int(math.floor(x + 0.5))


def year_of(n, year=YEAR_DEF, gen=GEN_DEF): return rnd(year - n * gen)


def pop_at(y):
    """y年の日本の人口（人）。表の年のあいだは、前後の値を「同じ割合で変わった」としてつないだめやす。725年より前は None。"""
    if y < POP_MIN: return None
    if y >= POP[-1][0]: return POP[-1][1] * 1000
    for (y0, v0), (y1, v1) in zip(POP, POP[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            return math.exp(math.log(v0) + (math.log(v1) - math.log(v0)) * t) * 1000


def era_of(y):
    for e in ERAS:
        if y >= e[0]: return e
    return ERAS[-1]


def event_near(y):
    b = min(EVENTS, key=lambda e: abs(e[0] - y))
    return b if abs(b[0] - y) <= EV_NEAR else None


def max_n(year=YEAR_DEF, gen=GEN_DEF): return max(1, min(MAXN, int(math.floor((year - POP_MIN) / gen))))


def info(n, year=YEAR_DEF, gen=GEN_DEF):
    y = year_of(n, year, gen)
    return dict(n=n, year=y, era=era_of(y), count=2 ** n, total=2 ** (n + 1) - 2, pop=pop_at(y), event=event_near(y))


def cross(year=YEAR_DEF, gen=GEN_DEF):
    for n in range(1, max_n(year, gen) + 1):
        i = info(n, year, gen)
        if i["pop"] is not None and i["count"] > i["pop"]: return n
    return None


assert info(10)["count"] == 1024 and info(20)["count"] == 1048576 and info(10)["total"] == 2046
assert abs(pop_at(725) - 4512200) < 1 and abs(pop_at(1600) - 12273000) < 1 and abs(pop_at(2030) - 124352000) < 1 and pop_at(700) is None
assert era_of(2020)[2] == "令和" and era_of(1700)[2] == "江戸" and era_of(1200)[2] == "鎌倉" and era_of(1335)[2] == "建武" and era_of(800)[2] == "平安"
CR = cross()
assert CR and info(CR)["count"] > info(CR)["pop"] and info(CR - 1)["count"] <= info(CR - 1)["pop"]
IC, IC1 = info(CR), info(CR - 1)
NMAX = max_n()


def nf(v): return f"{int(round(v)):,}"


def jp(v):
    """1,048,576 → 104万8,576"""
    v = int(round(v))
    if v < 10000: return nf(v)
    cho, oku, man, r = v // 10 ** 12, v % 10 ** 12 // 10 ** 8, v % 10 ** 8 // 10 ** 4, v % 10 ** 4
    return (f"{nf(cho)}兆" if cho else "") + (f"{nf(oku)}億" if oku else "") + (f"{nf(man)}万" if man else "") + (nf(r) if r else "")


def approx(v):
    v = float(v)
    if v >= 1e12: return f"約{v / 1e12:.1f}兆"
    if v >= 1e8:
        m = int(v % 1e8 // 1e4)
        return f"約{nf(v // 1e8)}億" + (f"{nf(m)}万" if m else "")
    if v >= 1e4: return f"約{nf(v / 1e4)}万"
    return nf(v)


YOBI = {1: "お父さん・お母さん（父母）", 2: "おじいさん・おばあさん（祖父母）", 3: "ひいおじいさん・ひいおばあさん（曽祖父母）", 4: "ひいひいおじいさん・ひいひいおばあさん（高祖父母）"}


def gen_table():
    rows = ""
    for n in sorted(set([1, 2, 3, 4, 5, 10, 15, 20, CR - 1, CR, 25, 30, NMAX])):
        if n > NMAX: continue
        i = info(n)
        ov = "追いこす" if i["count"] > i["pop"] else "—"
        rows += (f"<tr{' class=hl' if n == CR else ''}><td><b>{n}代前</b></td><td>{i['year']}年ごろ</td><td>{i['era'][3]}</td><td>{nf(i['count'])}人</td>"
                 f"<td>{approx(i['pop'])}人</td><td>{ov}</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>何代前</th><th>いつごろ</th><th>時代</th><th>計算上のご先祖の数</th><th>そのころの日本の人口（めやす）</th><th>人口を…</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def pop_table():
    rows = "".join(f"<tr><td><b>{y}年</b>（{KITO_ERA[y]}）</td><td>{approx(v * 1000)}人</td><td>{nf(v * 1000)}人</td></tr>" for y, v in KITO)
    rows += "".join(f"<tr><td><b>{y}年</b></td><td>{approx(v * 1000)}人</td><td>{nf(v * 1000)}人</td></tr>" for y, v in MODERN if y in (1872, 1900, 1920, 1950, 2000, 2023))
    return ('<div class="tbl-scroll"><table><thead><tr><th>年</th><th>日本の人口</th><th>表の値</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def age_table():
    rows = "".join(f"<tr><td><b>{y}年</b></td><td>{a:.2f}歳</td><td>{b:.2f}歳</td></tr>" for y, (a, b) in AGE.items())
    return ('<div class="tbl-scroll"><table><thead><tr><th>年</th><th>母の平均出生年齢（すべての子）</th><th>うち第1子</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


COUSIN_SVG = """
<figure class="gz-fig">
<svg viewBox="0 0 640 300" role="img" aria-label="お父さんとお母さんがいとこ同士のとき、ひいおじいさん・ひいおばあさんが8人ではなく6人になることを表した図">
<g stroke="#94a3b8" stroke-width="2" fill="none">
<path d="M320 262 L230 206 M320 262 L410 206"/>
<path d="M230 206 L150 140 M230 206 L280 140 M410 206 L360 140 M410 206 L490 140"/>
<path d="M150 140 L110 62 M150 140 L190 62 M490 140 L450 62 M490 140 L530 62"/>
</g>
<g stroke="#e11d48" stroke-width="3" fill="none"><path d="M280 140 L290 62 M280 140 L350 62 M360 140 L290 62 M360 140 L350 62"/></g>
<path d="M280 140 L360 140" stroke="#e11d48" stroke-width="2" stroke-dasharray="5 4"/>
<g font-family="system-ui,sans-serif" font-size="17" font-weight="700" text-anchor="middle">
<circle cx="320" cy="264" r="23" fill="#fde68a" stroke="#b45309" stroke-width="2"/><text x="320" y="270" fill="#78350f" font-size="16">自分</text>
<circle cx="230" cy="206" r="17" fill="#bfdbfe" stroke="#1d4ed8" stroke-width="2"/><text x="230" y="212" fill="#1e3a8a">父</text>
<circle cx="410" cy="206" r="17" fill="#fbcfe8" stroke="#be185d" stroke-width="2"/><text x="410" y="212" fill="#831843">母</text>
<g fill="#e2e8f0" stroke="#475569" stroke-width="2"><circle cx="150" cy="140" r="13"/><circle cx="280" cy="140" r="13"/><circle cx="360" cy="140" r="13"/><circle cx="490" cy="140" r="13"/>
<circle cx="110" cy="62" r="12"/><circle cx="190" cy="62" r="12"/><circle cx="450" cy="62" r="12"/><circle cx="530" cy="62" r="12"/></g>
<g class="gz-pulse" fill="#fecdd3" stroke="#e11d48" stroke-width="3"><circle cx="290" cy="62" r="14"/><circle cx="350" cy="62" r="14"/></g>
<text x="320" y="128" fill="#be123c" font-size="15">きょうだい</text>
<text x="320" y="28" fill="#be123c" font-size="18">この2人は、父の家系にも母の家系にも出てくる</text>
<text x="46" y="68" fill="#475569" font-size="16">3代前</text><text x="46" y="146" fill="#475569" font-size="16">2代前</text><text x="46" y="212" fill="#475569" font-size="16">1代前</text>
<text x="596" y="68" fill="#be123c" font-size="20">6人</text><text x="596" y="146" fill="#0f172a" font-size="20">4人</text><text x="596" y="212" fill="#0f172a" font-size="20">2人</text>
</g>
</svg>
<figcaption>お父さんとお母さんがいとこ同士だと、3代前のご先祖は 8人ではなく 6人になります（赤い2人が2回出てくる）。</figcaption>
</figure>
"""

FAQ = [
    ("名前を入れると、本当のご先祖の名前や身分がわかりますか？",
     "わかりません。名前から本当のご先祖を調べることはできないので、このページでは「ご先祖がいつごろ・何人いたか」を計算で見ます。"
     "入れた名前は、木のいちばん下に表示するためだけに使います。どこにも送らず、保存もしません。ページを閉じると消えます。"),
    ("10代前・20代前のご先祖は何人ですか？",
     "1代さかのぼるごとに2倍になるので、10代前は2を10回かけた1,024人、20代前は2を20回かけた1,048,576人（104万8,576人）です。"
     "ただし、これは「全員がちがう人だったら」という計算上の数です。"),
    ("ご先祖の数が、昔の日本の人口より多くなるのはなぜですか？",
     f"同じ人が家系図に何回も出てくるからです。{YEAR_DEF}年生まれ・1世代{GEN_DEF}年で計算すると、{CR}代前（{IC['year']}年ごろ）の計算上のご先祖は{jp(IC['count'])}人で、"
     f"そのころの日本の人口のめやす（{approx(IC['pop'])}人）より多くなります。昔は近い地域の中で結婚することが多く、遠い親せき同士が結婚すると、同じご先祖が父の側にも母の側にも出てきます。"
     "これを「先祖の重なり」といいます。"),
    ("1世代は何年で計算していますか？",
     f"はじめの値は{GEN_DEF}年です。国立社会保障・人口問題研究所『人口統計資料集 2025』にある、母の平均出生年齢（すべての子）の1950年の値 {AGE[1950][0]}歳を使いました。"
     f"1975年は{AGE[1975][0]}歳、2023年は{AGE[2023][0]}歳です。スライダーで20〜35年に変えられます。1950年より前の値はこの表にないので、昔の世代も同じ年数として計算しています。"),
    ("昔のお母さんは、もっと若かったのではないですか？",
     f"1人目の子を産んだ年齢は、1950年が{AGE[1950][1]}歳、2023年が{AGE[2023][1]}歳で、昔のほうが若いです。"
     f"でも昔はきょうだいが多く、3人目・4人目の子もたくさんいました。ご先祖は1人目の子とはかぎらないので、すべての子の平均（1950年 {AGE[1950][0]}歳）を使っています。"),
    ("「何年ごろ」「何時代」は、どのくらい正しいですか？",
     "めやすです。「生まれた年 −（何代前 × 1世代の年数）」で計算しています。本当は、家や人によって親になった年齢がちがうので、"
     "同じ「10代前」のご先祖でも、生まれた年には何十年もはばがあります。"),
    ("木のご先祖をタップすると、なぜ自分が消えるのですか？",
     "そのご先祖がいなければ、その子どもが生まれず、その子どもの子どもも生まれず…と、あなたまでの線がとぎれるからです。"
     "何代前のだれか1人でも欠けていたら、今のあなたはいません。「もどす」を押すと、もとにもどります。"),
]
REL = [("senzo-ninzu", "👪", "先祖の人数 計算（◯代前は何人？）"), ("ketsuen", "🧬", "血のつながり 計算"),
       ("umareta-kazu", "👶", "生まれた数シミュレーター"), ("jinko-pyramid", "📊", "日本の人口ピラミッド 動く年表"),
       ("wareki-henkan", "📅", "和暦・西暦 変換")]

QUIZ = [
    ("問1　5代前のご先祖は、計算上 何人？", "<b>32人</b>。2×2×2×2×2 ＝ 32 です。"),
    ("問2　10代前のご先祖は何人？", "<b>1,024人</b>。2を10回かけます。5代前の32人の、さらに32倍です。"),
    ("問3　1代前から10代前までを全部たすと、何人？", "<b>2,046人</b>。2＋4＋8＋…＋1,024 ＝ 2,046。「10代前の人数の2倍 − 2」で出せます。"),
    ("問4　お父さんとお母さんがいとこ同士だと、3代前のご先祖は何人？", "<b>6人</b>。ふつうは8人ですが、2人が父の側と母の側の両方に出てくるので、8 − 2 ＝ 6人です。"),
]

ARTICLE = f"""
<h2>このシミュレーターでわかること</h2>
<ul>
<li><b>ご先祖の数</b>：1代さかのぼるごとに、ご先祖は2倍になります。10代前は1,024人、20代前は1,048,576人です。</li>
<li><b>いつごろ・何時代</b>：生まれた年と「1世代の年数」から、何年ごろ・何時代のご先祖かを計算します。そのころの出来事も1つ出ます。</li>
<li><b>そのころの日本の人口</b>：ご先祖の数と、そのころの日本の人口をくらべます。さかのぼっていくと、ご先祖の数が人口を追いこします。</li>
<li><b>1人でも欠けたら</b>：木の上のご先祖を1人タップすると、そこからあなたまでの線が消えて、あなたも消えます。</li>
</ul>
<p>名前から本当のご先祖の名前や身分を調べることはできません。本当の家系を知りたいときは、戸籍（こせき）をさかのぼって取りよせる、家に伝わる記録やお墓を調べる、家族や親せきに話を聞く、といった方法があります。</p>

<h2>考え方①　ご先祖は1代ごとに2倍</h2>
<p>だれにでも、お父さんとお母さんが1人ずついます。そのお父さんにも、お母さんにも、それぞれお父さんとお母さんがいます。だから、1代さかのぼるたびに、ご先祖の数は2倍になります。</p>
<p>式で書くと、<b>n代前のご先祖の数 ＝ 2をn回かけた数</b>（2のn乗）です。{YEAR_DEF}年生まれ・1世代{GEN_DEF}年で計算すると、次のようになります。</p>
{gen_table()}
<p>1代前から{CR - 1}代前までを全部たすと、{jp(IC1['total'])}人。計算上は、これだけの人がいて、今のあなたがいます。</p>

<h2>考え方②　いつごろのご先祖？</h2>
<p><b>ご先祖が生まれた年のめやす ＝ 自分が生まれた年 −（何代前 × 1世代の年数）</b> で計算しています。</p>
<p>「1世代の年数」は、親が子を産んだときの年齢の平均です。このページでは、国立社会保障・人口問題研究所の表にある「母の平均出生年齢」を使いました。</p>
{age_table()}
<p>はじめの値は、表でいちばん古い1950年の {AGE[1950][0]}歳（→ {GEN_DEF}年）です。1人目の子だけで見ると1950年は{AGE[1950][1]}歳で、今より若いです。でも昔はきょうだいが多く、3人目・4人目の子もたくさんいたので、すべての子の平均は{AGE[1950][0]}歳になります。ご先祖は1人目の子とはかぎらないので、すべての子の平均を使っています。</p>
<p>お父さんの年齢はこの表にないので、入れていません。1950年より前の値もないので、昔の世代も同じ年数で計算しています。スライダーで20〜35年に変えると、時代がどのくらい動くかをたしかめられます。</p>

<h2>考え方③　ご先祖の数が、日本の人口を追いこす</h2>
<p>昔の日本の人口は、今よりずっと少なかったと考えられています。研究者の鬼頭宏さんの推計と、明治からあとの調べの数字です。</p>
{pop_table()}
<p>ところが、ご先祖の数は2倍、2倍…と増えつづけます。{YEAR_DEF}年生まれ・1世代{GEN_DEF}年の計算では、{CR - 1}代前（{IC1['year']}年ごろ）は{jp(IC1['count'])}人で、まだ人口のめやす（{approx(IC1['pop'])}人）より少ないです。
次の<b>{CR}代前（{IC['year']}年ごろ・{IC['era'][3]}）で{jp(IC['count'])}人になり、そのころの人口のめやす（{approx(IC['pop'])}人）を追いこします。</b></p>
<p>日本にいた人より、自分のご先祖のほうが多い。これはおかしいですね。</p>

<h2>答え：同じ人が、家系図に何回も出てくる（先祖の重なり）</h2>
<p>「2のn乗」は、<b>全員がちがう人だったら</b>という計算です。本当は、同じ人が家系図の中に何回も出てきます。</p>
{COUSIN_SVG}
<p>たとえば、お父さんとお母さんがいとこ同士だとします。すると、お父さんのおじいさん・おばあさんと、お母さんのおじいさん・おばあさんのうち、2人が同じ人です。3代前のご先祖は、8人ではなく6人になります。</p>
<p>いとこでなくても、もっと遠い親せき同士（何代も前に同じご先祖がいる人同士）が結婚すれば、同じことが起こります。昔は近い地域の中で結婚することが多かったので、さかのぼるほど重なりが増えます。</p>
<p>だから、本当のご先祖の人数は「2のn乗」よりずっと少なく、そのころの人口をこえることはありません。そして、たくさんの人と、どこかで同じご先祖を持っていることになります。</p>

<h2>もし1人でも欠けていたら</h2>
<p>木の上のご先祖をどれか1人タップしてみてください。その人がいなければ、その子どもは生まれません。その子どもの子どもも生まれません。線は下へ下へと消えていき、最後にあなたも消えます。</p>
<p>何百年ものあいだ、ご先祖の全員が大人になるまで生きて、子どもを育てたから、今のあなたがいます。</p>

<h2>たしかめクイズ</h2>
<div class="gz-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>ご先祖の数は「全員がちがう人」として2倍ずつ増やした、計算上の数です。本当は先祖の重なりがあるので、もっと少なくなります。本当の人数は、家ごとにちがうので計算できません。</li>
<li>1世代の年数は、どの時代も同じ（はじめの値は{GEN_DEF}年）としています。1950年より前の平均出生年齢は、参考にした表にありません。お父さんの年齢も入れていません。</li>
<li>「何年ごろ」は、その代のご先祖が生まれた年のめやすです。本当は、同じ代のご先祖でも生まれた年に何十年ものはばがあります。</li>
<li>日本の人口は、表にある年の値だけがもとの数字です。あいだの年は、前の値と後の値を「同じ割合で変わった」としてつないだめやすです。725年より前は、年のはっきりした値が表にないので、さかのぼるのは725年までにしています。</li>
<li>昔の人口は、研究者による推計です。研究者によって数字がちがい、このページでは鬼頭宏さんの推計（国立社会保障・人口問題研究所の資料集にのっている値）を使いました。</li>
<li>ご先祖が全員、日本に住んでいたとして日本の人口とくらべています。外国にルーツのあるご先祖がいる場合は、あてはまりません。</li>
<li>時代の区切りは、鎌倉時代を1185年から、室町時代を1336年から、安土桃山時代を1573年から、江戸時代を1603年からとしました。区切りの年には、ほかの考え方もあります。</li>
<li>時代ごとの背景や服の絵は、その時代のイメージです。あなたのご先祖の身分・仕事・服そうを表すものではありません。木の左右（父の側・母の側）のならびも、絵としてならべたものです。</li>
<li>「そのころの出来事」は、計算した年にいちばん近い出来事を1つ出しています（{EV_NEAR}年より遠いときは出しません）。ご先祖がその出来事に関わったという意味ではありません。</li>
</ul>
"""

REFS = [
    "国立社会保障・人口問題研究所『人口統計資料集 2025』表1-6「近代以前の日本人口」 https://www.ipss.go.jp/syoushika/tohkei/Popular/P_Detail2025.asp?fname=T01-06.htm "
    "（鬼頭宏『人口から読む日本の歴史』講談社、2000年による。" + "、".join(f"{y}年 {nf(v * 1000)}人" for y, v in KITO) + "。このページの725〜1846年の人口は、この表の値です）",
    "国立社会保障・人口問題研究所『人口統計資料集 2025』表1-1「総人口および人口増加：1872〜2023年」 https://www.ipss.go.jp/syoushika/tohkei/Popular/P_Detail2025.asp?fname=T01-01.htm "
    f"（総務省統計局『国勢調査報告』『人口推計』による。1872年 {nf(34806000)}人と1900年 {nf(43847000)}人は旧内閣統計局の推計。1920年 {nf(55963000)}人、2023年 {nf(124352000)}人など。"
    "このページでは1872・1900年と、1920〜2020年の5年ごと（1947年をのぞく）、2023年の値を使いました）",
    "国立社会保障・人口問題研究所『人口統計資料集 2025』表4-16「出生順位別合計特殊出生率および平均出生年齢：1950〜2023年」 https://www.ipss.go.jp/syoushika/tohkei/Popular/P_Detail2025.asp?fname=T04-16.htm "
    "（平均出生年齢 総数・第1子：" + "、".join(f"{y}年 {a:.2f}歳・{b:.2f}歳" for y, (a, b) in AGE.items()) + "。年齢別出生率をもとにした値で、1972年以前は沖縄県をふくみません。"
    "厚生労働省『人口動態統計』の、出生数から出した平均年齢とは少しちがいます）",
    "鬼頭宏『人口から読む日本の歴史』（講談社学術文庫、2000年）。本そのものは開いておらず、上の資料集にのっている値を使いました。",
    "時代の区切りと出来事の年は、小学校・中学校の歴史の教科書で広く使われている年です。数字はすべて2026年12月9日に確認したものです。",
]

STAGE = r"""
<style>
.panel h2.gz-h{margin:28px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.gz-h:first-of-type{margin-top:4px}
.gz-note{font-size:13.5px;color:var(--ink);background:#eff6ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7}
.gz-warn{font-size:14px;color:#7c2d12;background:#fff7ed;border:1.5px solid #fdba74;border-radius:12px;padding:10px 14px;margin:12px 0 0;line-height:1.75;font-weight:700}
.gz-form{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.gz-st{border:1.5px solid var(--line);border-radius:14px;padding:12px;background:#fff;min-width:0;border-top-width:5px}
.gz-st.s1{border-top-color:#f59e0b}.gz-st.s2{border-top-color:#38bdf8}.gz-st.s3{border-top-color:#a78bfa}
.gz-st .field{margin:0}
.gz-st .field label{margin-bottom:6px}
.gz-st input[type=text]{width:100%;box-sizing:border-box;font-size:16px}
.gz-st small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.55;margin-top:6px}
.gz-pair{display:flex;gap:8px;align-items:center}
.gz-pair input[type=range]{flex:1;min-width:0}
.gz-pair input[type=number]{flex:0 0 84px;width:84px;padding:9px 8px;border:1.5px solid var(--line);border-radius:10px;font:inherit;font-weight:800;font-size:16px;text-align:right;background:#fff;color:var(--ink)}
.gz-pair .u{flex:0 0 auto;font-size:12.5px;font-weight:700;color:var(--ink-2)}
.gz-pair output{flex:0 0 auto;font-weight:800;font-size:18px;min-width:52px;text-align:right;font-variant-numeric:tabular-nums}
.gz-chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 0}
.gz-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:6px 10px;font:inherit;font-size:12px;font-weight:800;cursor:pointer;color:var(--ink);min-height:34px}
.gz-chips button.on{background:#f5f3ff;border-color:#7c3aed;color:#5b21b6}
#gzWrap{position:relative;border-radius:14px;overflow:hidden;background:#0b1024;border:1px solid #1e293b}
#gzStage{display:block;width:100%;aspect-ratio:16/11;touch-action:pan-y;cursor:pointer}
.gz-toast{position:absolute;left:50%;top:64px;transform:translate(-50%,-8px) scale(.94);opacity:0;transition:opacity .3s,transform .4s cubic-bezier(.2,1.4,.4,1);background:rgba(255,251,235,.97);color:#78350f;font-weight:800;padding:8px 16px;border-radius:14px;pointer-events:none;font-size:14px;max-width:92%;width:max-content;text-align:center;box-shadow:0 8px 24px rgba(0,0,0,.35);line-height:1.5}
.gz-toast.show{opacity:1;transform:translate(-50%,0) scale(1)}
.gz-toast.bad{background:rgba(254,242,242,.97);color:#991b1b}
.gz-ctrl{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 4px}
.gz-ctrl .btn{width:auto;padding:10px 16px;min-height:44px}
.gz-ctrl .btn[hidden]{display:none}
.gz-slide{margin:8px 0 0}
.gz-info{display:grid;grid-template-columns:150px minmax(0,1fr);gap:10px;margin-top:12px;align-items:stretch}
#gzAv{display:block;width:150px;height:100%;min-height:128px;border-radius:12px}
.gz-cards{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}
.gz-cards div{background:#eff6ff;border-radius:12px;padding:9px 8px;text-align:center;min-width:0}
.gz-cards span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700;line-height:1.4}
.gz-cards b{display:block;font-size:21px;color:#1e3a8a;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.gz-cards small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.gz-cards b.sm{font-size:14px;line-height:1.9}
.gz-cards div.hi{background:#fff7ed}.gz-cards div.hi b{color:#9a3412}
.gz-cards div.ov{background:#fdf2f8}.gz-cards div.ov b{color:#9d174d}
.gz-cv{display:block;width:100%;border-radius:14px;touch-action:pan-y;margin-top:12px}
#gzPop{aspect-ratio:16/8;background:#f8fafc;border:1px solid var(--line)}
.gz-formula{font-size:12.5px;color:var(--ink-2);margin:10px 0 0;line-height:1.7}
.gz-fig{margin:14px 0}
.gz-fig svg{display:block;width:100%;max-width:640px;height:auto;margin:0 auto;background:#f8fafc;border:1px solid var(--line);border-radius:12px}
.gz-fig figcaption{font-size:13px;color:var(--ink-2);text-align:center;margin-top:6px;line-height:1.6}
.gz-pulse{animation:gzPulse 1.6s ease-in-out infinite}
@keyframes gzPulse{0%,100%{opacity:1}50%{opacity:.45}}
@media (prefers-reduced-motion:reduce){.gz-pulse{animation:none}}
.article .seo-refs li{overflow-wrap:anywhere}
.article td,.article th{white-space:nowrap}
.article tr.hl td{background:#fdf2f8}
.gz-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.gz-quiz summary{cursor:pointer;font-weight:700;min-height:34px;display:flex;align-items:center}
.gz-quiz p{margin:8px 0 2px}
@media (max-width:760px){.gz-form{grid-template-columns:1fr}.gz-cards{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#gzStage{aspect-ratio:1/1.22}#gzPop{aspect-ratio:1/.9}
 .gz-toast{font-size:12.5px;padding:7px 12px}.gz-ctrl .btn{padding:10px 12px;font-size:14px}.gz-cards b{font-size:18px}.gz-cards b.sm{font-size:13px;line-height:1.9}
 .gz-info{grid-template-columns:1fr}#gzAv{width:100%;height:120px;min-height:0}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="gz-h">① 名前と生まれた年を入れる</h2>
    <div class="gz-form">
      <div class="gz-st s1">
        <div class="field"><label for="gzName">名前 <span class="hint">（ニックネームでOK・入れなくても動きます）</span></label>
          <input type="text" id="gzName" maxlength="12" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="例：はると"></div>
        <small>🔒 名前はこの画面の中だけで使います。どこにも送らず、保存もしません。</small>
      </div>
      <div class="gz-st s2">
        <div class="field"><label for="gzYear">生まれた年 <span class="hint">（西暦）</span></label>
          <div class="gz-pair"><input type="range" id="gzYearK" min="1930" max="2026" step="1" value="2015" aria-label="生まれた年（スライダー）"><input type="number" id="gzYear" min="1930" max="2026" step="1" value="2015" inputmode="numeric"><span class="u">年</span></div></div>
      </div>
      <div class="gz-st s3">
        <div class="field"><label for="gzGen">1世代の年数 <span class="hint">（親が子を産んだ年齢の平均）</span></label>
          <div class="gz-pair"><input type="range" id="gzGen" min="20" max="35" step="0.1" value="29.6" aria-label="1世代の年数（スライダー）"><output id="gzGenO" for="gzGen">29.6</output><span class="u">年</span></div></div>
        <div class="gz-chips" id="gzChips" aria-label="母の平均出生年齢（すべての子）から入れる"></div>
        <small>ボタンは、母の平均出生年齢（すべての子）の値です。出どころはページ下に書いています。</small>
      </div>
    </div>

    <h2 class="gz-h">② 家系図の木をさかのぼる</h2>
    <div id="gzWrap">
      <canvas id="gzStage" aria-label="自分を根にした家系図の木が上へ枝分かれしてのび、世代が増えると光の扇になるアニメーション。タップしたご先祖から自分までの線が消える"></canvas>
      <div class="gz-toast" id="gzToast"></div>
    </div>
    <div class="gz-ctrl">
      <button class="btn btn-primary" id="gzPlay" type="button">▶ さかのぼる</button>
      <button class="btn btn-ghost" id="gzMinus" type="button">− 1代もどる</button>
      <button class="btn btn-ghost" id="gzPlus" type="button">＋ 1代さかのぼる</button>
      <button class="btn btn-ghost" id="gzReset" type="button">↺ 自分にもどる</button>
      <button class="btn btn-primary" id="gzRestore" type="button" hidden>🌳 もどす</button>
    </div>
    <div class="field gz-slide"><label for="gzN">何代前まで見る <span class="hint" id="gzNmax"></span></label><input type="range" id="gzN" min="0" max="43" step="1" value="0" aria-label="何代前まで見るか（スライダー）"></div>
    <p class="gz-note">👆 <b>木の上のご先祖を1人タップ</b>してみてください。その人がいなかったら…？（もう一度タップするか「もどす」で、もとにもどります）</p>
    <div class="gz-info">
      <canvas id="gzAv" aria-label="その時代のイメージの服を着た2人の絵"></canvas>
      <div class="gz-cards">
        <div class="hi"><span>いま見ているのは</span><b id="gzC1"></b><small id="gzC1s"></small></div>
        <div><span>いつごろ</span><b id="gzC2"></b><small id="gzC2s"></small></div>
        <div class="hi"><span>計算上のご先祖の数</span><b id="gzC3"></b><small id="gzC3s"></small></div>
        <div id="gzC4box"><span>そのころの日本の人口（めやす）</span><b id="gzC4"></b><small id="gzC4s"></small></div>
      </div>
    </div>
    <p class="gz-note" id="gzNote"></p>

    <h2 class="gz-h">③ ご先祖の数 と そのころの日本の人口</h2>
    <canvas class="gz-cv" id="gzPop" aria-label="何代前かを横、人数をたてにしたグラフ。計算上のご先祖の数の線が、そのころの日本の人口の線を追いこす"></canvas>
    <p class="gz-note" id="gzX"></p>
    <p class="gz-formula">計算のしかた：n代前のご先祖の数＝2をn回かけた数（全員がちがう人だったら、という計算上の数）。いつごろ＝生まれた年 −（何代前 × 1世代の年数）。日本の人口は、表にある年の値を、あいだの年は「同じ割合で変わった」としてつないだめやすです。グラフのたてのめもりは、1つ上がるごとに1,000倍です。使った数字と出どころは、ページ下の「参考にした資料」に書いています。</p>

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
  const easeOut = t => 1 - Math.pow(1 - clamp(t, 0, 1), 3), sstep = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const VR = rng(20261209);
  const D = __DATA__;
  const nf = v => Math.round(v).toLocaleString('ja-JP');
  function jp(v) {
    v = Math.round(v); if (v < 10000) return nf(v);
    const cho = Math.floor(v / 1e12), oku = Math.floor(v % 1e12 / 1e8), man = Math.floor(v % 1e8 / 1e4), r = v % 1e4;
    return (cho ? nf(cho) + '兆' : '') + (oku ? nf(oku) + '億' : '') + (man ? nf(man) + '万' : '') + (r ? nf(r) : '');
  }
  function approx(v) {
    if (v >= 1e12) return '約' + (v / 1e12).toFixed(1) + '兆';
    if (v >= 1e8) { const m = Math.floor(v % 1e8 / 1e4); return '約' + nf(Math.floor(v / 1e8)) + '億' + (m ? nf(m) + '万' : ''); }
    if (v >= 1e4) return '約' + nf(v / 1e4) + '万';
    return nf(v);
  }
  const rnd = x => Math.floor(x + 0.5);

  // ---------- 計算 ----------
  const st = { name: '', year: D.def.year, gen: D.def.gen };
  const POP = D.pop, PMIN = POP[0][0];
  function popAt(y) {
    if (y < PMIN) return null;
    const L = POP[POP.length - 1]; if (y >= L[0]) return L[1] * 1000;
    for (let i = 0; i < POP.length - 1; i++) {
      const a = POP[i], b = POP[i + 1];
      if (y >= a[0] && y <= b[0]) { const t = (y - a[0]) / (b[0] - a[0]); return Math.exp(Math.log(a[1]) + (Math.log(b[1]) - Math.log(a[1])) * t) * 1000; }
    }
    return null;
  }
  const eraOf = y => D.eras.find(e => y >= e[0]) || D.eras[D.eras.length - 1];
  function eventNear(y) { let b = null, bd = 1e9; D.events.forEach(e => { const d = Math.abs(e[0] - y); if (d < bd) { bd = d; b = e; } }); return bd <= D.evNear ? b : null; }
  const yearOf = n => rnd(st.year - n * st.gen);
  const maxN = () => clamp(Math.floor((st.year - PMIN) / st.gen), 1, D.maxN);
  function info(n) {
    n = Math.round(n); const y = yearOf(n), e = eraOf(y), ev = eventNear(y), count = Math.pow(2, n), pop = popAt(y);
    return { n, year: y, era: e[2], eraKey: e[1], eraLabel: e[3], count, total: Math.pow(2, n + 1) - 2, pop: pop == null ? null : Math.round(pop), over: pop != null && count > pop, event: ev ? { year: ev[0], text: ev[1] } : null };
  }
  function cross() { const N = maxN(); for (let n = 1; n <= N; n++) { const i = info(n); if (i.pop != null && i.count > i.pop) return n; } return null; }
  const YOBI = ['自分', 'お父さん・お母さん', 'おじいさん・おばあさん', 'ひいおじいさん・ひいおばあさん', 'ひいひいおじいさん・ひいひいおばあさん'];
  const who = () => { const s = st.name.trim(); return s ? s + 'さん' : 'あなた'; };

  // ---------- 時代の色・絵 ----------
  const PAL = {
    reiwa: { ring: [125, 211, 252], s1: [11, 16, 36], s2: [30, 58, 138], scene: 'city', wear: 'modern' },
    heisei: { ring: [94, 234, 212], s1: [8, 18, 30], s2: [19, 78, 74], scene: 'city', wear: 'modern' },
    showa: { ring: [253, 186, 116], s1: [28, 20, 16], s2: [124, 45, 18], scene: 'showa', wear: 'showa' },
    taisho: { ring: [249, 168, 212], s1: [26, 15, 31], s2: [112, 26, 117], scene: 'meiji', wear: 'meiji' },
    meiji: { ring: [252, 165, 165], s1: [26, 12, 12], s2: [127, 29, 29], scene: 'meiji', wear: 'meiji' },
    edo: { ring: [253, 224, 71], s1: [15, 23, 42], s2: [66, 32, 6], scene: 'edo', wear: 'edo' },
    azuchi: { ring: [251, 191, 36], s1: [28, 25, 23], s2: [113, 63, 18], scene: 'edo', wear: 'edo' },
    muromachi: { ring: [163, 230, 53], s1: [12, 20, 16], s2: [54, 83, 20], scene: 'pagoda', wear: 'bushi' },
    kenmu: { ring: [190, 242, 100], s1: [12, 20, 16], s2: [63, 98, 18], scene: 'pagoda', wear: 'bushi' },
    kamakura: { ring: [134, 239, 172], s1: [10, 21, 18], s2: [20, 83, 45], scene: 'torii', wear: 'bushi' },
    heian: { ring: [196, 181, 253], s1: [18, 11, 36], s2: [76, 29, 149], scene: 'palace', wear: 'heian' },
    nara: { ring: [240, 171, 252], s1: [26, 11, 34], s2: [107, 33, 168], scene: 'palace', wear: 'heian' },
  };
  const rgb = (c, a) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a == null ? 1 : a})`;
  const mix = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];

  // ---------- 状態 ----------
  let g = 0, tg = 0, playing = false, view = 3, T = 0, lastShown = -1;
  let sky1 = PAL.reiwa.s1.slice(), sky2 = PAL.reiwa.s2.slice();
  let scNow = 'city', scPrev = 'city', scT = 1, wearNow = 'modern', wearPop = 0;
  const cut = { on: false, n: 0, j: 0, t: 0, step: .2, done: false };
  const SP = [];
  const STARS = Array.from({ length: 90 }, () => ({ x: VR(), y: VR(), r: .5 + VR() * 1.2, p: VR() * 6.28, s: .6 + VR() * 1.6 }));
  const shown = () => Math.floor(g + 1e-6);

  // ---------- キャンバスの道具 ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    return [w, h, d];
  }
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  function rrect(c, x, y, w, h, r) { c.beginPath(); if (c.roundRect) c.roundRect(x, y, w, h, r); else c.rect(x, y, w, h); }
  function pill(c, W, Hh, text, x, y, align, col, size, bg) {
    size = size || 12; c.font = `700 ${size}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 14, hh = size + 8;
    const x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 2, Math.max(2, W - w - 2)), y0 = clamp(y - hh / 2, 2, Hh - hh - 2);
    c.fillStyle = bg || 'rgba(4,6,16,.74)'; rrect(c, x0, y0, w, hh, hh / 2); c.fill();
    c.fillStyle = col || '#e2e8f0'; c.textAlign = 'left'; c.fillText(text, x0 + 7, y0 + hh / 2 + .5);
  }

  // ---------- 時代の服（イメージ） ----------
  const WEAR = {
    modern: { m: ['#3b82f6', '#1e293b'], f: ['#fb7185', '#7c3aed'] },
    showa: { m: ['#f8fafc', '#44403c'], f: ['#fde68a', '#57534e'] },
    meiji: { m: ['#475569', '#1f2937'], f: ['#f472b6', '#7f1d1d'] },
    edo: { m: ['#1e3a8a', '#0f172a'], f: ['#dc2626', '#fbbf24'] },
    bushi: { m: ['#166534', '#3f3f46'], f: ['#f59e0b', '#78350f'] },
    heian: { m: ['#7c3aed', '#4c1d95'], f: ['#f43f5e', '#16a34a'] },
  };
  function person(c, bx, by, h, style, fem, alpha) {
    const u = h / 10, W_ = WEAR[style] || WEAR.modern, col = fem ? W_.f : W_.m, skin = '#fcd9b6', hair = '#1c1917';
    const hy = by - 8.6 * u, hr = 1.3 * u, sh = by - 7.2 * u;
    c.save(); c.globalAlpha *= alpha == null ? 1 : alpha; c.lineCap = 'round'; c.lineJoin = 'round';
    const quad = (x1, y1, x2, y2, x3, y3, x4, y4, f) => { c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.lineTo(x3, y3); c.lineTo(x4, y4); c.closePath(); c.fillStyle = f; c.fill(); };
    const western = style === 'modern' || style === 'showa';
    // 後ろ髪
    if (fem && (style === 'heian' || style === 'bushi')) { const len = style === 'heian' ? 8.2 : 5; quad(bx - 1.2 * u, hy, bx + 1.2 * u, hy, bx + 1.9 * u, hy + len * u, bx - 1.9 * u, hy + len * u, hair); }
    if (western) {
      c.strokeStyle = skin; c.lineWidth = .8 * u; c.beginPath(); c.moveTo(bx - 1.8 * u, sh + .6 * u); c.lineTo(bx - 2.2 * u, sh + 3.2 * u); c.moveTo(bx + 1.8 * u, sh + .6 * u); c.lineTo(bx + 2.2 * u, sh + 3.2 * u); c.stroke();
      if (fem) { quad(bx - 1.5 * u, by - 3.9 * u, bx + 1.5 * u, by - 3.9 * u, bx + 2.3 * u, by - 1.4 * u, bx - 2.3 * u, by - 1.4 * u, col[1]); c.fillStyle = skin; c.fillRect(bx - 1 * u, by - 1.4 * u, .6 * u, 1.2 * u); c.fillRect(bx + .4 * u, by - 1.4 * u, .6 * u, 1.2 * u); }
      else { c.fillStyle = col[1]; c.fillRect(bx - 1.4 * u, by - 3.9 * u, 1.25 * u, 3.7 * u); c.fillRect(bx + .15 * u, by - 3.9 * u, 1.25 * u, 3.7 * u); }
      c.fillStyle = col[0]; rrect(c, bx - 1.6 * u, sh, 3.2 * u, 3.5 * u, .5 * u); c.fill();
      c.fillRect(bx - 2.2 * u, sh + .1 * u, .9 * u, 1.5 * u); c.fillRect(bx + 1.3 * u, sh + .1 * u, .9 * u, 1.5 * u);
      if (style === 'showa' && fem) { c.fillStyle = 'rgba(255,255,255,.92)'; rrect(c, bx - 1.25 * u, sh + .9 * u, 2.5 * u, 3.6 * u, .4 * u); c.fill(); }
    } else {
      const wide = style === 'heian' ? 1.35 : style === 'bushi' ? 1.15 : 1, hem = (fem ? 2.1 : 2.3) * u * wide;
      const slW = (style === 'heian' ? 2.1 : style === 'bushi' ? 1.7 : 1.25) * u, slH = (style === 'heian' ? 4 : 3) * u;
      c.fillStyle = col[0]; c.fillRect(bx - 1.6 * u - slW, sh + .1 * u, slW + .3 * u, slH); c.fillRect(bx + 1.3 * u, sh + .1 * u, slW + .3 * u, slH);
      quad(bx - 1.65 * u, sh, bx + 1.65 * u, sh, bx + hem, by - .25 * u, bx - hem, by - .25 * u, col[0]);
      const hakama = (style === 'meiji') || (style === 'bushi' && !fem) || (style === 'heian' && !fem);
      if (hakama) { quad(bx - 1.75 * u, by - 4.7 * u, bx + 1.75 * u, by - 4.7 * u, bx + hem, by - .25 * u, bx - hem, by - .25 * u, col[1]); c.strokeStyle = 'rgba(255,255,255,.25)'; c.lineWidth = Math.max(.6, .12 * u); c.beginPath(); c.moveTo(bx, by - 4.5 * u); c.lineTo(bx, by - .3 * u); c.stroke(); }
      else { c.fillStyle = col[1]; c.fillRect(bx - 1.75 * u, by - 5.3 * u, 3.5 * u, (fem ? 1.1 : .6) * u); }
      c.strokeStyle = 'rgba(255,255,255,.9)'; c.lineWidth = Math.max(.8, .22 * u); c.beginPath(); c.moveTo(bx - .9 * u, sh); c.lineTo(bx + .15 * u, sh + 1.9 * u); c.moveTo(bx + .9 * u, sh); c.lineTo(bx - .15 * u, sh + 1.9 * u); c.stroke();
      if (style === 'heian' && fem) { ['#fde047', '#4ade80', '#f9a8d4'].forEach((k, i) => { c.strokeStyle = k; c.beginPath(); c.moveTo(bx - (1.15 + i * .25) * u, sh); c.lineTo(bx, sh + (2.3 + i * .45) * u); c.lineTo(bx + (1.15 + i * .25) * u, sh); c.stroke(); }); }
      c.fillStyle = '#292524'; c.beginPath(); c.ellipse(bx - .8 * u, by - .1 * u, .7 * u, .28 * u, 0, 0, 6.3); c.ellipse(bx + .8 * u, by - .1 * u, .7 * u, .28 * u, 0, 0, 6.3); c.fill();
    }
    // 顔
    c.fillStyle = skin; c.beginPath(); c.arc(bx, hy, hr, 0, 6.3); c.fill();
    // 髪・かぶりもの
    c.fillStyle = hair;
    const cap = (k) => { c.beginPath(); c.arc(bx, hy, hr * 1.04, Math.PI * (1 + k), Math.PI * (2 - k)); c.closePath(); c.fill(); };
    if (style === 'modern') { if (fem) { c.beginPath(); c.arc(bx, hy - .1 * u, hr * 1.12, Math.PI * .92, Math.PI * 2.08); c.lineTo(bx + hr * 1.12, hy + 1.1 * u); c.lineTo(bx + hr * .7, hy + .2 * u); c.lineTo(bx - hr * .7, hy + .2 * u); c.lineTo(bx - hr * 1.12, hy + 1.1 * u); c.closePath(); c.fill(); } else cap(.08); }
    else if (style === 'showa') { if (fem) { c.beginPath(); c.arc(bx, hy - .1 * u, hr * 1.1, Math.PI * .95, Math.PI * 2.05); c.lineTo(bx + hr * 1.1, hy + .7 * u); c.lineTo(bx + hr * .75, hy - .2 * u); c.lineTo(bx - hr * .75, hy - .2 * u); c.lineTo(bx - hr * 1.1, hy + .7 * u); c.closePath(); c.fill(); } else { cap(.1); c.fillStyle = '#1e293b'; rrect(c, bx - hr * 1.05, hy - hr * 1.25, hr * 2.1, hr * .75, hr * .3); c.fill(); c.fillRect(bx - hr * .2, hy - hr * .62, hr * 1.7, hr * .2); } }
    else if (style === 'meiji') { if (fem) { cap(.06); c.beginPath(); c.arc(bx, hy - hr * 1.15, hr * .55, 0, 6.3); c.fill(); } else { cap(.12); c.fillStyle = '#0f172a'; rrect(c, bx - hr * .85, hy - hr * 1.75, hr * 1.7, hr * 1.1, hr * .45); c.fill(); c.fillRect(bx - hr * 1.4, hy - hr * .78, hr * 2.8, hr * .22); } }
    else if (style === 'edo') { if (fem) { c.beginPath(); c.ellipse(bx, hy - hr * .35, hr * 1.5, hr * .85, 0, Math.PI, Math.PI * 2); c.fill(); c.beginPath(); c.arc(bx, hy - hr * 1.25, hr * .6, 0, 6.3); c.fill(); c.fillStyle = '#facc15'; c.fillRect(bx + hr * .3, hy - hr * 1.5, hr * 1.1, hr * .16); } else { c.beginPath(); c.arc(bx, hy, hr * 1.04, Math.PI * .9, Math.PI * 1.3); c.lineTo(bx, hy); c.closePath(); c.fill(); c.beginPath(); c.arc(bx, hy, hr * 1.04, Math.PI * 1.7, Math.PI * 2.1); c.lineTo(bx, hy); c.closePath(); c.fill(); rrect(c, bx - hr * .2, hy - hr * 1.35, hr * .9, hr * .36, hr * .15); c.fill(); } }
    else if (style === 'bushi') { if (fem) cap(.05); else { cap(.14); c.beginPath(); c.moveTo(bx - hr * .9, hy - hr * .7); c.lineTo(bx + hr * 1.05, hy - hr * .8); c.lineTo(bx + hr * .2, hy - hr * 2); c.closePath(); c.fill(); } }
    else { if (fem) cap(.03); else { cap(.14); rrect(c, bx - hr * .5, hy - hr * 2.5, hr * 1, hr * 1.9, hr * .45); c.fill(); } }
    // 目・口
    c.fillStyle = '#292524'; c.beginPath(); c.arc(bx - hr * .38, hy + hr * .12, Math.max(.6, hr * .11), 0, 6.3); c.arc(bx + hr * .38, hy + hr * .12, Math.max(.6, hr * .11), 0, 6.3); c.fill();
    c.strokeStyle = '#b45309'; c.lineWidth = Math.max(.6, hr * .1); c.beginPath(); c.arc(bx, hy + hr * .3, hr * .3, Math.PI * .2, Math.PI * .8); c.stroke();
    c.restore();
  }

  // ---------- 時代の景色（かげ絵） ----------
  function scene(c, key, x0, x1, yb, a) {
    const w = x1 - x0; if (a <= .01 || w < 40) return;
    c.save(); c.globalAlpha *= a; const base = 'rgba(226,232,240,.22)', lit = 'rgba(253,224,71,.8)'; c.fillStyle = base;
    const R = (px, py, pw, ph) => c.fillRect(x0 + px * w, yb - py - ph, pw * w, ph);
    const P = pts => { c.beginPath(); pts.forEach((p, i) => { const X = x0 + p[0] * w, Y = yb - p[1]; i ? c.lineTo(X, Y) : c.moveTo(X, Y); }); c.closePath(); c.fill(); };
    if (key === 'city') {
      const B = [[.02, .13, 28], [.17, .1, 44], [.29, .15, 22], [.47, .11, 36], [.6, .14, 48], [.77, .09, 30], [.88, .1, 20]];
      B.forEach(b => R(b[0], 0, b[1], b[2])); R(.215, 44, .008, 8);
      c.fillStyle = lit; B.forEach((b, k) => { for (let yy = 5; yy < b[2] - 3; yy += 6) for (let xx = 3; xx < b[1] * w - 3; xx += 6) if (((xx * 7 + yy * 13 + k * 5) | 0) % 3) c.fillRect(x0 + b[0] * w + xx, yb - yy - 2, 2, 2.4); });
    } else if (key === 'showa') {
      [[.04, .26], [.36, .22], [.68, .26]].forEach(h => { R(h[0], 0, h[1], 15); P([[h[0] - .02, 15], [h[0] + h[1] + .02, 15], [h[0] + h[1] / 2, 28]]); });
      R(.6, 0, .012, 44); R(.57, 38, .07, 2); R(.14, 26, .006, 12); R(.12, 34, .05, 1.5);
      c.strokeStyle = base; c.lineWidth = 1; c.beginPath(); c.moveTo(x0, yb - 34); c.quadraticCurveTo(x0 + .3 * w, yb - 30, x0 + .6 * w, yb - 39); c.quadraticCurveTo(x0 + .8 * w, yb - 32, x1, yb - 36); c.stroke();
      c.fillStyle = lit; [[.1, 5], [.44, 5], [.78, 5]].forEach(q => R(q[0], q[1], .05, 5));
    } else if (key === 'meiji') {
      R(.08, 0, .52, 28); P([[.06, 28], [.62, 28], [.34, 40]]); R(.5, 28, .04, 16);
      R(.8, 0, .012, 30); c.fillStyle = lit; c.beginPath(); c.arc(x0 + .806 * w, yb - 33, 3.4, 0, 6.3); c.fill();
      for (let i = 0; i < 5; i++) { const xx = x0 + (.13 + i * .095) * w; c.beginPath(); c.arc(xx + .02 * w, yb - 17, .02 * w, Math.PI, 0); c.rect(xx, yb - 17, .04 * w, 9); c.fill(); }
      c.fillStyle = 'rgba(226,232,240,.12)'; c.beginPath(); c.arc(x0 + .53 * w, yb - 48, 4, 0, 6.3); c.arc(x0 + .56 * w, yb - 53, 5, 0, 6.3); c.fill();
    } else if (key === 'edo') {
      P([[.18, 0], [.72, 0], [.66, 12], [.24, 12]]); R(.3, 12, .3, 8); P([[.23, 20], [.67, 20], [.6, 25], [.3, 25]]); R(.36, 25, .18, 7); P([[.3, 32], [.6, 32], [.54, 37], [.36, 37]]);
      R(.41, 37, .08, 5); P([[.36, 42], [.54, 42], [.45, 50]]);
      R(.87, 0, .014, 20); c.beginPath(); c.ellipse(x0 + .877 * w, yb - 22, .07 * w, 5, 0, 0, 6.3); c.ellipse(x0 + .85 * w, yb - 30, .05 * w, 4, 0, 0, 6.3); c.fill();
      c.fillStyle = lit; R(.43, 15, .02, 3); R(.5, 15, .02, 3);
    } else if (key === 'pagoda') {
      for (let i = 0; i < 5; i++) { const bw = .2 - i * .025, y = i * 9; R(.4 - bw / 2, y, bw, 5); P([[.4 - bw / 2 - .07, y + 5], [.4 + bw / 2 + .07, y + 5], [.4 + bw / 2, y + 9], [.4 - bw / 2, y + 9]]); }
      R(.396, 45, .008, 9);
      P([[.7, 0], [.94, 0], [.94, 9], [.7, 9]]); P([[.66, 9], [.98, 9], [.82, 22]]);
    } else if (key === 'torii') {
      c.fillStyle = 'rgba(226,232,240,.1)'; P([[0, 0], [.22, 30], [.42, 8], [.62, 38], [.9, 6], [1, 14], [1, 0]]);
      c.fillStyle = 'rgba(248,113,113,.6)'; R(.3, 0, .022, 34); R(.5, 0, .022, 34); R(.25, 32, .32, 4); R(.28, 24, .26, 2.6);
      c.fillStyle = base; P([[.74, 0], [.94, 0], [.94, 8], [.74, 8]]); P([[.71, 8], [.97, 8], [.84, 19]]);
    } else {
      R(.06, 6, .88, 3); for (let i = 0; i < 8; i++) R(.1 + i * .112, 9, .016, 14); P([[.04, 23], [.96, 23], [.8, 37], [.2, 37]]); R(.3, 0, .4, 6);
      c.fillStyle = 'rgba(248,113,113,.5)'; R(.06, 4, .88, 2);
    }
    c.restore();
  }

  // ---------- 木（扇）の絵 ----------
  let GEO = null;
  const MG = .05, SPAN = Math.PI - 2 * MG;
  function pos(n, f, rOverride) { const G_ = GEO, a = Math.PI + MG + f * SPAN, r = (rOverride == null ? n : rOverride) / view; return [G_.cx + G_.Rx * r * Math.cos(a), G_.cy + G_.Ry * r * Math.sin(a)]; }
  const rAt = n => { const a = clamp(g - (n - 1), 0, 1); return n <= 0 ? 0 : lerp(n - 1, n, easeOut(a)); };
  function cutFade(nn) { if (!cut.on || nn > cut.n) return 0; return clamp((cut.t - .45 - (cut.n - nn) * cut.step) / .3, 0, 1); }
  const onPath = (nn, j) => cut.on && nn <= cut.n && j === Math.floor(cut.j / Math.pow(2, cut.n - nn));

  function drawStage() {
    const cv = $('gzStage'), c = cv.getContext('2d'); const [W, Hh, d] = fit(cv); c.setTransform(d, 0, 0, d, 0, 0);
    const Gd = 78, cx = W / 2, cy = Hh - Gd, Rx = W / 2 - 12, Ry = cy - 54;
    GEO = { W, H: Hh, cx, cy, Rx, Ry };
    // 空
    const sk = c.createLinearGradient(0, 0, 0, cy + 20); sk.addColorStop(0, rgb(sky1)); sk.addColorStop(1, rgb(sky2)); c.fillStyle = sk; c.fillRect(0, 0, W, Hh);
    STARS.forEach(s => { c.globalAlpha = .25 + .55 * (0.5 + 0.5 * Math.sin(T * s.s + s.p)); c.fillStyle = '#fff'; c.beginPath(); c.arc(s.x * W, s.y * (cy - 4), s.r, 0, 6.3); c.fill(); });
    c.globalAlpha = 1;
    const sh = shown(), top = Math.min(maxN(), Math.ceil(g - 1e-6));
    const gl = c.createRadialGradient(cx, cy, 4, cx, cy, Math.max(Rx, Ry) * clamp(g / view + .15, .15, 1.05));
    const rc0 = PAL[info(Math.max(sh, 0)).eraKey].ring; gl.addColorStop(0, rgb(rc0, .34)); gl.addColorStop(1, rgb(rc0, 0)); c.fillStyle = gl; c.fillRect(0, 0, W, cy + 2);
    // 世代の輪
    const meA = 1 - cutFade(0);
    for (let n = top; n >= 1; n--) {
      const a = clamp(g - (n - 1), 0, 1); if (a <= 0) continue;
      const rr = rAt(n) / view, cnt = Math.pow(2, n), spacing = SPAN * (Rx + Ry) / 2 * rr / cnt;
      const nodeA = n <= 8 ? sstep(3.2, 6.5, spacing) : 0, bandA = 1 - nodeA, col = PAL[info(n).eraKey].ring;
      if (bandA > .01) {
        const lw = clamp(Ry / view * .55, 1.4, 9), tw = .82 + .18 * Math.sin(T * 1.7 + n * 1.3);
        c.beginPath(); c.ellipse(cx, cy, Math.max(.1, Rx * rr), Math.max(.1, Ry * rr), 0, Math.PI + MG, 2 * Math.PI - MG);
        c.lineCap = 'round'; c.strokeStyle = rgb(col, .2 * a * bandA); c.lineWidth = lw * 2.4; c.stroke();
        c.strokeStyle = rgb(col, .85 * a * bandA * tw); c.lineWidth = Math.max(1.2, lw * .55); c.stroke();
      }
      if (nodeA > .01) {
        const nr = clamp(spacing * .3, 1.5, 9), prr = rAt(n - 1);
        for (let j = 0; j < cnt; j++) {
          const p = pos(n, (j + .5) / cnt, rAt(n)), q = pos(n - 1, (Math.floor(j / 2) + .5) / (cnt / 2), prr);
          let al = a * nodeA;
          const lost = onPath(n, j); if (lost) al *= 1 - cutFade(n);
          const childLost = onPath(n - 1, Math.floor(j / 2)) ? 1 - cutFade(n - 1) : 1;
          c.strokeStyle = rgb(col, .5 * al * Math.min(1, childLost + .0)); c.lineWidth = clamp(nr * .35, .7, 2.2);
          c.beginPath(); c.moveTo(q[0], q[1]); c.quadraticCurveTo(q[0], lerp(q[1], p[1], .55), p[0], p[1]); c.stroke();
          c.fillStyle = j % 2 ? `rgba(251,207,232,${al})` : `rgba(191,219,254,${al})`; c.beginPath(); c.arc(p[0], p[1], nr, 0, 6.3); c.fill();
          c.strokeStyle = rgb(col, al); c.lineWidth = Math.max(.8, nr * .22); c.stroke();
        }
      }
    }
    // かがやき
    for (let i = SP.length - 1; i >= 0; i--) { const s = SP[i]; if (s.life <= 0) { SP.splice(i, 1); continue; } const p = pos(s.n, s.f, rAt(s.n) + s.dr * (1 - s.life)); c.globalAlpha = clamp(s.life * 1.6, 0, 1); c.fillStyle = '#fffbeb'; c.beginPath(); c.arc(p[0], p[1], s.r * (.5 + s.life), 0, 6.3); c.fill(); }
    c.globalAlpha = 1;
    // 消える線（タップしたご先祖 → 自分）
    if (cut.on) {
      for (let nn = cut.n; nn >= 1; nn--) {
        const fa = 1 - cutFade(nn - 1), f1 = (Math.floor(cut.j / Math.pow(2, cut.n - nn)) + .5) / Math.pow(2, nn), f0 = (Math.floor(cut.j / Math.pow(2, cut.n - nn + 1)) + .5) / Math.pow(2, nn - 1);
        const p = pos(nn, f1), q = pos(nn - 1, f0);
        c.strokeStyle = `rgba(248,113,113,${.95 * fa})`; c.lineWidth = 2.6; c.setLineDash(cutFade(nn) > 0 ? [4, 5] : []); c.beginPath(); c.moveTo(p[0], p[1]); c.lineTo(q[0], q[1]); c.stroke(); c.setLineDash([]);
        const na = 1 - cutFade(nn); if (na > 0.01) { c.fillStyle = `rgba(254,202,202,${na})`; c.beginPath(); c.arc(p[0], p[1], nn === cut.n ? 6 : 3.5, 0, 6.3); c.fill(); }
      }
      const p0 = pos(cut.n, (cut.j + .5) / Math.pow(2, cut.n)), k = clamp(cut.t / .45, 0, 1);
      c.strokeStyle = `rgba(254,226,226,${1 - k * .4})`; c.lineWidth = 3; c.beginPath(); c.arc(p0[0], p0[1], 7 + k * 12, 0, 6.3); c.stroke();
      c.strokeStyle = '#fecaca'; c.lineWidth = 3; c.beginPath(); c.moveTo(p0[0] - 6, p0[1] - 6); c.lineTo(p0[0] + 6, p0[1] + 6); c.moveTo(p0[0] + 6, p0[1] - 6); c.lineTo(p0[0] - 6, p0[1] + 6); c.stroke();
    }
    // 地面・景色
    c.fillStyle = 'rgba(2,6,23,.55)'; c.fillRect(0, cy + 20, W, Hh - cy - 20);
    const yb = Hh - 5, sx1 = cx - 62, sa = sstep(0, 1, scT);
    const nar = W < 480, rx0 = cx + 62 + (W - cx - 62) * .45;
    if (sa < 1) { scene(c, scPrev, 4, sx1, yb, 1 - sa); if (!nar) scene(c, scPrev, rx0, W - 4, yb, (1 - sa) * .7); }
    scene(c, scNow, 4, sx1, yb, sa); if (!nar) scene(c, scNow, rx0, W - 4, yb, sa * .7);
    // その時代の服の2人（イメージ）
    const px = cx + 62 + (W - cx - 62) * (nar ? .62 : .22), bob = wearPop > 0 ? Math.sin(wearPop * Math.PI) * 6 : 0;
    person(c, px - 11, yb - bob, 40, wearNow, false, 1); person(c, px + 11, yb - bob, 38, wearNow, true, 1);
    // めもり（左＝何代前、右＝時代）
    c.strokeStyle = 'rgba(226,232,240,.35)'; c.lineWidth = 1; c.beginPath(); c.moveTo(cx - Rx, cy + .5); c.lineTo(cx + Rx, cy + .5); c.stroke();
    if (sh >= 1) {
      c.font = `700 10px ${FONT}`; c.textBaseline = 'middle'; c.textAlign = 'center';
      const stepN = sh <= 8 ? 1 : sh <= 16 ? 2 : 5;
      for (let n = stepN; n <= sh; n += stepN) { const xx = cx - Rx * n / view; if (xx < 8) break; c.fillStyle = 'rgba(226,232,240,.9)'; c.fillText(String(n), xx, cy + 10); }
      let n0 = 1;
      while (n0 <= sh) { const e = info(n0).eraKey; let n1 = n0; while (n1 + 1 <= sh && info(n1 + 1).eraKey === e) n1++;
        const xa = cx + Rx * (n0 - .5) / view, xb = Math.min(cx + Rx, cx + Rx * (n1 + .5) / view), col = PAL[e].ring;
        c.fillStyle = rgb(col, .9); c.fillRect(xa + 1, cy + 4, Math.max(1, xb - xa - 2), 3);
        const nm = info(n0).era; if (c.measureText(nm).width < xb - xa - 2) { c.fillStyle = rgb(col); c.fillText(nm, (xa + xb) / 2, cy + 14); }
        n0 = n1 + 1; }
    }
    // 自分
    const meR = 15;
    c.save(); c.globalAlpha = .25 + .75 * meA;
    c.fillStyle = `rgba(253,230,138,${.25 + .1 * Math.sin(T * 3)})`; c.beginPath(); c.arc(cx, cy, meR + 7, 0, 6.3); c.fill();
    c.fillStyle = meA > .5 ? '#fde68a' : '#475569'; c.beginPath(); c.arc(cx, cy, meR, 0, 6.3); c.fill(); c.strokeStyle = meA > .5 ? '#b45309' : '#94a3b8'; c.lineWidth = 2; if (meA <= .5) c.setLineDash([3, 3]); c.stroke(); c.setLineDash([]);
    if (meA > .5) { c.fillStyle = '#78350f'; c.beginPath(); c.arc(cx - 5, cy - 2, 1.7, 0, 6.3); c.arc(cx + 5, cy - 2, 1.7, 0, 6.3); c.fill(); c.strokeStyle = '#78350f'; c.lineWidth = 1.6; c.beginPath(); c.arc(cx, cy + 1.5, 6, Math.PI * .2, Math.PI * .8); c.stroke(); }
    else { c.fillStyle = '#e2e8f0'; c.font = `800 15px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('？', cx, cy + 1); }
    c.restore();
    const nm = st.name.trim() || 'あなた';
    pill(c, W, Hh, meA > .5 ? nm : nm + '（いない）', cx, cy + 34, 'c', meA > .5 ? '#78350f' : '#e2e8f0', 13, meA > .5 ? 'rgba(255,251,235,.96)' : 'rgba(71,85,105,.9)');
    // 上の見出し
    if (sh <= 0 && g < .05) { pill(c, W, Hh, 'いちばん下が ' + nm + '。▶ でご先祖様へ', cx, 18, 'c', '#fef3c7', W < 420 ? 12 : 13); }
    else { const i = info(Math.max(1, sh));
      pill(c, W, Hh, `${i.n}代前 ・ ${i.year}年ごろ（${i.eraLabel}）`, cx, 16, 'c', rgb(PAL[i.eraKey].ring), W < 420 ? 12 : 13.5);
      pill(c, W, Hh, `ご先祖 ${nf(i.count)}人` + (i.over ? '（人口より多い！）' : ''), cx, 40, 'c', i.over ? '#fecdd3' : '#fff', W < 420 ? 13 : 15.5, i.over ? 'rgba(136,19,55,.85)' : 'rgba(4,6,16,.74)'); }
  }

  // ---------- 服の絵（カードの横） ----------
  function drawAv() {
    const cv = $('gzAv'), c = cv.getContext('2d'); const [W, Hh, d] = fit(cv); c.setTransform(d, 0, 0, d, 0, 0);
    const i = info(shown()), pl = PAL[i.eraKey]; const gr = c.createLinearGradient(0, 0, 0, Hh); gr.addColorStop(0, rgb(pl.s1)); gr.addColorStop(1, rgb(pl.s2)); c.fillStyle = gr; c.fillRect(0, 0, W, Hh);
    scene(c, pl.scene, 4, W - 4, Hh - 14, .8); c.fillStyle = 'rgba(2,6,23,.5)'; c.fillRect(0, Hh - 14, W, 14);
    const h = Math.min(Hh - 34, 86), bob = wearPop > 0 ? Math.sin(wearPop * Math.PI) * 6 : 0;
    person(c, W / 2 - h * .3, Hh - 8 - bob, h, pl.wear, false, 1); person(c, W / 2 + h * .3, Hh - 8 - bob, h * .95, pl.wear, true, 1);
    pill(c, W, Hh, i.n === 0 ? 'いま' : i.eraLabel + 'のイメージ', W / 2, 13, 'c', rgb(pl.ring), 11.5);
  }

  // ---------- グラフ ----------
  function drawPop() {
    const cv = $('gzPop'), c = cv.getContext('2d'); const [W, Hh, d] = fit(cv); c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, Hh);
    const N = maxN(), L = 62, R = 26, Tp = 22, B = 40, pw = W - L - R, ph = Hh - Tp - B, YM = Math.max(9, Math.ceil(Math.log10(Math.pow(2, N)) + .4));
    const X = n => L + n / N * pw, Y = v => Tp + ph - Math.log10(Math.max(1, v)) / YM * ph;
    c.font = `600 11px ${FONT}`; c.textBaseline = 'middle';
    [[0, '1人'], [3, '1,000人'], [6, '100万人'], [9, '10億人'], [12, '1兆人']].forEach(q => { if (q[0] > YM) return; const y = Tp + ph - q[0] / YM * ph; c.strokeStyle = '#e2e8f0'; c.lineWidth = 1; c.beginPath(); c.moveTo(L, y); c.lineTo(W - R, y); c.stroke(); c.fillStyle = '#64748b'; c.textAlign = 'right'; c.fillText(q[1], L - 6, y); });
    const stp = Math.max(1, Math.ceil(N / (W < 480 ? 5 : 8) / 5) * 5); c.textAlign = 'center';
    for (let n = 0; n <= N; n += stp) { const x = X(n); c.strokeStyle = '#e2e8f0'; c.beginPath(); c.moveTo(x, Tp); c.lineTo(x, Tp + ph); c.stroke(); c.fillStyle = '#334155'; c.fillText(n === 0 ? '自分' : n + '代前', x, Tp + ph + 12); c.fillStyle = '#64748b'; c.fillText(yearOf(n) + '年', x, Tp + ph + 27); }
    const cr = cross(), gg = clamp(g, 0, N);
    // 重なりのところ
    if (cr != null && gg > cr - 1) {
      c.fillStyle = 'rgba(244,114,182,.2)'; c.beginPath(); let started = false;
      for (let n = cr - 1; n <= gg + 1e-6; n += .25) { const nn = Math.min(n, gg); const x = X(nn), y = Y(Math.max(Math.pow(2, nn), popAt(st.year - nn * st.gen) || 1)); started ? c.lineTo(x, y) : c.moveTo(x, y); started = true; }
      for (let n = gg; n >= cr - 1; n -= .25) { c.lineTo(X(n), Y(popAt(st.year - n * st.gen) || 1)); } c.closePath(); c.fill();
    }
    // 人口の線
    c.strokeStyle = '#2563eb'; c.lineWidth = 2.6; c.lineJoin = 'round'; c.beginPath();
    for (let n = 0; n <= N + 1e-6; n += .25) { const v = popAt(st.year - n * st.gen); if (v == null) break; const x = X(n), y = Y(v); n ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke();
    // ご先祖の線
    c.strokeStyle = '#ea580c'; c.lineWidth = 3; c.beginPath(); c.moveTo(X(0), Y(1)); for (let n = .25; n <= gg + 1e-6; n += .25) c.lineTo(X(n), Y(Math.pow(2, n))); c.lineTo(X(gg), Y(Math.pow(2, gg))); c.stroke();
    c.fillStyle = '#ea580c'; c.beginPath(); c.arc(X(gg), Y(Math.pow(2, gg)), 5 + Math.sin(T * 4), 0, 6.3); c.fill();
    c.font = `800 12px ${FONT}`; c.textAlign = 'left';
    c.fillStyle = '#1d4ed8'; c.fillText('そのころの日本の人口', L + 8, Y(popAt(st.year) || 1e8) - 12);
    c.fillStyle = '#c2410c'; c.textAlign = 'right'; c.fillText('計算上のご先祖の数（2倍ずつふえる）', W - R - 2, Tp + ph - 12); c.textAlign = 'left';
    if (cr != null) {
      const x = X(cr), y = Y(info(cr).count); c.strokeStyle = '#be185d'; c.setLineDash([5, 4]); c.lineWidth = 1.6; c.beginPath(); c.moveTo(x, Tp); c.lineTo(x, Tp + ph); c.stroke(); c.setLineDash([]);
      if (gg >= cr - .01) { c.strokeStyle = `rgba(190,24,93,${.9 - .5 * ((T * .8) % 1)})`; c.lineWidth = 2.4; c.beginPath(); c.arc(x, y, 6 + ((T * .8) % 1) * 12, 0, 6.3); c.stroke(); }
      pill(c, W, Hh, `${cr}代前で追いこす`, x, Tp + 2, 'c', '#fff', 11.5, 'rgba(190,24,93,.92)');
      if (gg >= cr + 1.5) pill(c, W, Hh, '同じ人が何回も出てくる', X((cr + Math.min(gg, N)) / 2), (Y(Math.pow(2, gg)) + Y(popAt(yearOf(cr)) || 1)) / 2, 'c', '#9d174d', W < 480 ? 11 : 12.5, 'rgba(253,242,248,.94)');
    }
  }

  // ---------- 文字のところ ----------
  const toastEl = $('gzToast'); let toastT = 0;
  function toast(msg, sec, bad) { toastEl.textContent = msg; toastEl.classList.toggle('bad', !!bad); toastEl.classList.add('show'); toastT = sec || 2.4; }
  function ui() {
    const N = maxN(), sh = shown(), i = info(sh), cr = cross();
    $('gzN').max = N; $('gzN').value = Math.round(tg); $('gzNmax').textContent = `（0〜${N}代前。${yearOf(N)}年ごろまで）`;
    $('gzYear').value = st.year; $('gzYearK').value = st.year; $('gzGen').value = st.gen; $('gzGenO').textContent = st.gen.toFixed(1);
    Array.from($('gzChips').children).forEach(b => b.classList.toggle('on', Math.abs(+b.dataset.v - st.gen) < .05));
    $('gzPlay').textContent = playing ? '⏸ とめる' : (sh >= N ? '▶ もう一度さかのぼる' : '▶ さかのぼる');
    $('gzRestore').hidden = !cut.on;
    $('gzC1').textContent = sh === 0 ? '自分' : sh + '代前'; $('gzC1s').textContent = sh < YOBI.length ? YOBI[sh] : sh + '代前のご先祖';
    $('gzC2').textContent = i.year + '年' + (sh ? 'ごろ' : ''); $('gzC2s').textContent = i.eraLabel + (i.event ? `／このころ：${i.event.year}年 ${i.event.text}` : '');
    $('gzC3').textContent = sh === 0 ? '—' : nf(i.count) + '人'; $('gzC3').classList.toggle('sm', sh > 0 && nf(i.count).length > 11); $('gzC3s').textContent = sh === 0 ? '▶ を押すとさかのぼります' : (i.count >= 10000 ? jp(i.count) + '人。' : '') + `1代前からの合計は ${jp(i.total)}人`;
    $('gzC4').textContent = i.pop == null ? '—' : approx(i.pop) + '人'; $('gzC4box').className = i.over ? 'ov' : '';
    $('gzC4s').textContent = i.pop == null ? '' : sh === 0 ? '表にある年の値から' : i.over ? `ご先祖の数は人口の 約${i.count / i.pop >= 10 ? nf(i.count / i.pop) : (i.count / i.pop).toFixed(1)}倍` : `ご先祖の数は人口の 約${i.pop / i.count >= 10 ? nf(i.pop / i.count) : (i.pop / i.count).toFixed(1)}分の1`;
    let t;
    if (sh === 0) t = `いちばん下が ${who()}（${st.year}年生まれ）です。▶ を押すと、お父さん・お母さん、おじいさん・おばあさん…と、木が上へのびていきます。`;
    else if (!i.over) t = `${sh}代前のご先祖は、計算上 ${nf(i.count)}人。生まれたのは ${i.year}年ごろ（${i.eraLabel}）です。` + (i.event ? `このころ、${i.event.year}年に「${i.event.text}」がありました。` : '') + `このうち1人でも欠けていたら、${who()}は生まれていません。`;
    else t = `${sh}代前（${i.year}年ごろ・${i.eraLabel}）のご先祖は、計算上 ${jp(i.count)}人。そのころの日本の人口のめやす（${approx(i.pop)}人）より多くなりました。本当は、同じ人が家系図に何回も出てくるので、じっさいの人数はもっと少なくなります。`;
    $('gzNote').textContent = t;
    if (cr == null) $('gzX').textContent = 'この設定では、表にある725年までのあいだに、ご先祖の数は人口を追いこしません。';
    else { const a = info(cr), b = info(cr - 1); $('gzX').textContent = `${st.year}年生まれ・1世代${st.gen.toFixed(1)}年で計算すると、${cr - 1}代前（${b.year}年ごろ）は ${jp(b.count)}人で、人口のめやす ${approx(b.pop)}人より少ないです。${cr}代前（${a.year}年ごろ・${a.eraLabel}）で ${jp(a.count)}人になり、そのころの人口のめやす ${approx(a.pop)}人を追いこします。日本にいた人より多いのは、同じ人が家系図に何回も出てくるからです（先祖の重なり）。`; }
    const pl = PAL[i.eraKey]; if (pl.scene !== scNow) { scPrev = scNow; scNow = pl.scene; scT = 0; } if (pl.wear !== wearNow) { wearNow = pl.wear; wearPop = 1; }
    drawAv();
  }

  // ---------- 動き ----------
  function tick(dt) {
    T += dt; const N = maxN();
    if (playing) { tg = N; g = Math.min(N, g + dt * Math.max(1.15, N / 15)); if (g >= N - 1e-6) { g = N; playing = false; ui(); } }
    else if (Math.abs(tg - g) > 1e-4) { const sp = Math.max(2.2, Math.abs(tg - g) * 3.2) * dt; g = Math.abs(tg - g) <= sp ? tg : g + Math.sign(tg - g) * sp; }
    const vt = Math.max(g, 2.3) + .6; view = Math.abs(vt - view) < .002 ? vt : lerp(view, vt, 1 - Math.exp(-dt * 5));
    const pl = PAL[info(shown()).eraKey], k = 1 - Math.exp(-dt * 3.2); sky1 = mix(sky1, pl.s1, k); sky2 = mix(sky2, pl.s2, k);
    if (scT < 1) scT = Math.min(1, scT + dt * 1.8); if (wearPop > 0) { wearPop = Math.max(0, wearPop - dt * 2.4); drawAv(); }
    const sh = shown();
    if (sh !== lastShown) { if (sh > lastShown && sh >= 1) for (let k2 = 0; k2 < 14; k2++) SP.push({ n: sh, f: VR(), life: .6 + VR() * .6, r: 1 + VR() * 1.8, dr: (VR() - .3) * .5 }); lastShown = sh; ui(); }
    if (VR() < dt * 5 && sh >= 1) SP.push({ n: 1 + Math.floor(VR() * sh), f: VR(), life: .5 + VR() * .5, r: .8 + VR() * 1.2, dr: 0 });
    SP.forEach(s => { s.life -= dt; });
    if (cut.on) { cut.t += dt; if (!cut.done && cutFade(0) >= 1) { cut.done = true; toast(`この人がいなかったら、${who()}は生まれていません`, 5, true); } }
    if (toastT > 0) { toastT -= dt; if (toastT <= 0) toastEl.classList.remove('show'); }
  }
  function drawAll() { drawStage(); drawPop(); }
  let lastT = 0;
  function loop(ts) { const dt = clamp((ts - lastT) / 1000, 0, .05); lastT = ts; tick(dt); drawAll(); requestAnimationFrame(loop); }

  function restore() { if (!cut.on) return; cut.on = false; cut.done = false; toast('もどしました。全員がそろって、' + who() + 'がいます', 2.6); ui(); }
  function doCut(n, j) { cut.on = true; cut.n = n; cut.j = j; cut.t = 0; cut.done = false; cut.step = Math.min(.22, 1.6 / n); playing = false; tg = Math.round(g) < n ? n : Math.round(g); toast(`${n}代前のこの人が、もし いなかったら…`, 2.2, true); ui(); }
  function setGen(n) { playing = false; tg = clamp(Math.round(n), 0, maxN()); if (cut.on && tg < cut.n) { cut.on = false; } ui(); }
  function changed() { const N = maxN(); playing = false; cut.on = false; tg = clamp(Math.round(tg), 0, N); g = clamp(g, 0, N); lastShown = -1; ui(); }

  // ---------- 入力 ----------
  $('gzName').addEventListener('input', e => { st.name = e.target.value.slice(0, 12); ui(); });
  const setYear = v => { v = Math.round(+v); if (!isFinite(v)) return; st.year = clamp(v, 1930, 2026); changed(); };
  $('gzYearK').addEventListener('input', e => setYear(e.target.value));
  $('gzYear').addEventListener('change', e => setYear(e.target.value));
  $('gzGen').addEventListener('input', e => { st.gen = clamp(Math.round(+e.target.value * 10) / 10, 20, 35); changed(); });
  D.chips.forEach(ch => { const b = document.createElement('button'); b.type = 'button'; b.dataset.v = ch[0]; b.textContent = ch[1]; b.addEventListener('click', () => { st.gen = ch[0]; changed(); }); $('gzChips').appendChild(b); });
  $('gzPlay').addEventListener('click', () => { if (playing) { playing = false; tg = Math.ceil(g - 1e-6); } else { if (cut.on) restore(); if (shown() >= maxN()) { g = 0; lastShown = -1; } playing = true; } ui(); $('gzWrap').scrollIntoView({ block: 'nearest', behavior: 'smooth' }); });
  $('gzPlus').addEventListener('click', () => setGen(Math.round(tg) + 1));
  $('gzMinus').addEventListener('click', () => setGen(Math.round(tg) - 1));
  $('gzReset').addEventListener('click', () => { cut.on = false; setGen(0); });
  $('gzRestore').addEventListener('click', restore);
  $('gzN').addEventListener('input', e => setGen(+e.target.value));
  $('gzStage').addEventListener('click', e => {
    if (!GEO) return; if (cut.on) { restore(); return; }
    const r = e.currentTarget.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, sh = shown();
    const dx = (x - GEO.cx) / GEO.Rx, dy = (GEO.cy - y) / GEO.Ry; if (dy < -.02 || sh < 1) { if (sh < 1 && y < GEO.cy) toast('まず ▶ でご先祖様へさかのぼってみましょう', 2.2); return; }
    const rr = Math.hypot(dx, dy) * view, n = clamp(Math.round(rr), 1, sh); if (rr < .5 || rr > sh + .7) return;
    const ang = Math.atan2(Math.max(0, dy), dx), cnt = Math.pow(2, n), j = clamp(Math.floor((Math.PI - ang - MG) / SPAN * cnt), 0, cnt - 1);
    doCut(n, j);
  });

  // ---------- シェア（名前は入れません） ----------
  function shareText() {
    const cr = cross(), a = cr == null ? null : info(cr);
    return `🌳ご先祖様をたどってみた。10代前は1,024人、20代前は104万8,576人。` + (a ? `${cr}代前（${a.year}年ごろ・${a.eraLabel}）で、計算上のご先祖の数がそのころの日本の人口を追いこします。同じ人が家系図に何回も出てくるから！` : '');
  }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); toast('コピーしました', 1.6); } catch (e) { toast('コピーできませんでした', 1.6); } });

  // ---------- はじめる ----------
  ui(); drawAll();
  requestAnimationFrame(ts => { lastT = ts; requestAnimationFrame(loop); });
  window.addEventListener('resize', () => { drawAll(); drawAv(); });
  window.__t = {
    set(o) { o = o || {}; if (o.name != null) { st.name = String(o.name).slice(0, 12); $('gzName').value = st.name; } if (o.year != null) st.year = clamp(Math.round(+o.year), 1930, 2026); if (o.gen != null) st.gen = clamp(Math.round(+o.gen * 10) / 10, 20, 35); changed(); drawAll(); },
    go(n) { playing = false; cut.on = false; tg = g = clamp(Math.round(n), 0, maxN()); view = Math.max(g, 2.3) + .6; const pl = PAL[info(shown()).eraKey]; sky1 = pl.s1.slice(); sky2 = pl.s2.slice(); lastShown = shown(); ui(); scT = 1; wearPop = 0; drawAll(); drawAv(); return info(g); },
    info(n) { const i = info(n == null ? shown() : n); return { year: i.year, era: i.era, count: i.count, pop: i.pop, total: i.total, over: i.over, event: i.event, eraLabel: i.eraLabel }; },
    cross, popAt, maxN,
    play() { $('gzPlay').click(); },
    cut(n, j) { doCut(clamp(Math.round(n), 1, Math.max(1, shown())), Math.max(0, Math.round(j || 0))); },
    restore,
    step(s) { const n = Math.max(1, Math.round(s * 60)), dt = s / n; for (let i = 0; i < n; i++) tick(dt); drawAll(); },
    get s() { return { name: st.name, year: st.year, gen: st.gen, N: maxN(), g, tg, shown: shown(), playing, view, cross: cross(), cut: cut.on ? { n: cut.n, j: cut.j, t: cut.t, done: cut.done, meAlpha: 1 - cutFade(0) } : null, scene: scNow, wear: wearNow, sparks: SP.length, toast: toastEl.textContent, note: $('gzNote').textContent, share: shareText() }; },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def data_json():
    return json.dumps(dict(pop=[[y, v] for y, v in POP], eras=[list(e) for e in ERAS], events=[list(e) for e in EVENTS],
                           chips=[list(c) for c in GEN_CHIPS], evNear=EV_NEAR, maxN=MAXN, **{"def": dict(year=YEAR_DEF, gen=GEN_DEF)}),
                      ensure_ascii=False, separators=(",", ":"))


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
    <p class="gz-warn">{esc(NOTE1)}</p>
    <p class="gz-note">{esc(NOTE2)}</p>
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
    print(f"  初期値: {YEAR_DEF}年生まれ・1世代{GEN_DEF}年・最大{NMAX}代前（{year_of(NMAX)}年ごろ）")
    for n_ in sorted(set([1, 5, 10, 20, CR - 1, CR, 30, NMAX])):
        i_ = info(n_)
        print(f"  {n_:>2}代前: {i_['year']}年ごろ {i_['era'][2]}  {i_['count']:,}人  人口めやす {round(i_['pop']):,}人  {'★追いこす' if i_['count'] > i_['pop'] else ''}  出来事 {i_['event']}")
    print(f"  人口を追いこす世代: {CR}代前")
    for y_, g_ in ((1960, 27.5), (1990, 32.0), (2026, 20.0), (1930, 35.0)):
        print(f"  {y_}年生まれ・{g_}年: 追いこす {cross(y_, g_)}代前 / 最大 {max_n(y_, g_)}代前")
