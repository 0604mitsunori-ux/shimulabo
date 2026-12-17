# -*- coding: utf-8 -*-
"""来年の今日の運勢占い（2026-12-17・リクエスト「来年の今日の運勢占い」）
   sims/rainen-kyou-unsei/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_rainen_kyou_unsei.py
   ①計算で分かること（来年の同じ日の曜日・今日からの日数・うるう年・年れい・月齢の近似）と、
   ②あそびの運勢（誕生日と日付から決まる乱数。未来を当てるものではない）を分けて出す。
   曜日はユリウス日（日付の通し番号）から計算。月齢は、国立天文台の朔（新月）1回と平均の朔望月から数える近似。
   運勢の確率・ことば・色などは、このページで決めた設定（めやす）。数字はこのファイルの定数 K から計算して、本文と JS の両方に入れる。"""
import datetime as dt, html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "rainen-kyou-unsei"
NAME = "来年の今日の運勢占い"
CAT = "あそぶ・実験"
TITLE = "来年の今日の運勢占い｜来年の同じ日は何曜日？月の形・年れいの計算と、あそびのおみくじ｜シミュラボ"
DESC = ("「来年の今日」をのぞく無料の占いあそび。来年の同じ日の曜日・今日からの日数・うるう年かどうか・自分の年れい・月の形（月齢の近似）は、式で計算します。"
        "総合運やラッキーカラーは、誕生日と日付から決まる乱数で作ったお楽しみで、未来を当てるものではありません。"
        "1000人ぶん引いて大吉の人数を数える、乱数の実験つき。誕生日はどこにも送りません。")
OG_T = "来年の今日の\n運勢占い"
OG_D = "カレンダーが1年ぶんパラパラめくれて、おみくじが開く。来年の同じ日の曜日と月の形は計算で、運勢は乱数のお楽しみ。1000人ぶん引く実験つき。"
H1 = "来年の今日の<br>運勢占い"
LEAD = ("ボタンをおすと、カレンダーが1年ぶんめくれて、来年の同じ日が出てきます。"
        "曜日・今日からの日数・月の形は、式で計算した本当の数字。運勢は、乱数で作ったあそびのおみくじです。誕生日は入れなくても使えます。")
NOTE = ("💌 リクエストから生まれました：「来年の今日の運勢占い」。"
        "このページの運勢は、誕生日と日付から決まる乱数で作ったお楽しみで、未来を当てるものではありません。"
        "曜日・日数・うるう年・年れいは式で計算した数字、月齢は平均の周期で数えた近似です（くわしくは下の解説と参考資料）。"
        "入れた誕生日は、この端末の中だけで使い、どこにも送りません。保存もしません。")

# ---------- 定数 ----------
# 出どころのある数字（REFS を見て確かめたもの）
P_SYN = 29.530589                                   # 朔望月の平均の長さ（日）。国立天文台 暦Wiki「月の満ち欠け」
REF = dict(y=2027, m=1, d=8, h=5, min=24)           # 国立天文台 暦要項 令和9年(2027) 朔弦望：朔 1月8日 5時24分（中央標準時）
NAOJ_SAKU_2027 = [(1, 8, 5, 24), (2, 7, 0, 56), (3, 8, 18, 29), (4, 7, 8, 51), (5, 6, 19, 59), (6, 5, 4, 40), (7, 4, 12, 2),
                  (8, 2, 19, 5), (9, 1, 2, 41), (9, 30, 11, 36), (10, 29, 22, 37), (11, 28, 12, 24), (12, 28, 5, 12)]
FNV_OFFSET, FNV_PRIME = 2166136261, 16777619        # FNV-1a 32ビット（RFC 9923）
# このページで決めた設定（めやす）
K = dict(
    P=P_SYN, REF=REF,
    RANKS=[["大吉", 10], ["中吉", 20], ["小吉", 25], ["吉", 30], ["末吉", 15]],   # 設定：総合運の出やすさ（%）。合計100
    CATS=[["study", "📚", "勉強・仕事"], ["friend", "🤝", "友だち"], ["money", "💰", "金運（おこづかい）"], ["try", "🚀", "チャレンジ"]],
    STARW=["たねまきの日", "じっくりの日", "あんていの日", "のぼり調子", "ぜっこうちょう"],   # 設定：★1〜★5のことば（★は1〜5が同じ出やすさ）
    COLORS=[["あか", "#e11d48"], ["オレンジ", "#f97316"], ["きいろ", "#eab308"], ["きみどり", "#84cc16"], ["みどり", "#16a34a"], ["みずいろ", "#38bdf8"],
            ["あお", "#2563eb"], ["むらさき", "#8b5cf6"], ["ピンク", "#ec4899"], ["ちゃいろ", "#92400e"], ["しろ", "#f8fafc"], ["きんいろ", "#d4a017"]],
    ITEMS=["えんぴつ", "ハンカチ", "くつした", "水とう", "ノート", "けしゴム", "ぼうし", "カレンダー", "本", "おにぎり", "かさ", "シール"],
    WORDS={
        "大吉": ["やってみたいことを1つ、紙に書いておこう。", "えがおのあいさつが、いい1日のスイッチ。", "「ありがとう」を、いつもより1回多く言ってみよう。"],
        "中吉": ["こつこつ続けたことが、形になりそう。", "朝、まどをあけて空を見てみよう。", "気になっていた本を開いてみよう。"],
        "小吉": ["小さな「できた」を数えてみよう。", "つくえの上をかたづけると、すっきり。", "だれかの良いところを1つ見つけよう。"],
        "吉": ["いつもどおりが、いちばん強い。", "深こきゅうを1回してから始めよう。", "おいしいごはんを、ゆっくり味わおう。"],
        "末吉": ["のびしろたっぷり。ここから、じわじわ上がる。", "あせらず、自分のペースで大じょうぶ。", "小さな一歩が、あとで大きな力になる。"],
    },
    EXPAN=36525,      # 設定：実験の「でたらめな誕生日」は、今日より前の100年ぶん（36,525日）からえらぶ
    EXPN=[10, 100, 1000, 10000],
    T1=2.6, T2=0.7, T3=1.2,   # 設定：アニメの長さ（秒）。めくる・よせる・おみくじが開く
)
assert sum(p for _, p in K["RANKS"]) == 100
WD = "月火水木金土日"


# ---------- こよみの計算（JS と同じ式。ここでは表づくりと、式の確かめに使う） ----------
def jdn(y, m, d):
    a = (14 - m) // 12; yy = y + 4800 - a; mm = m + 12 * a - 3
    return d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045


def is_leap(y): return (y % 4 == 0 and y % 100 != 0) or y % 400 == 0


JREF = jdn(REF["y"], REF["m"], REF["d"]) - 0.5 + (REF["h"] + REF["min"] / 60 - 9) / 24


def moon_age_jd(jd): return ((jd - JREF) % P_SYN + P_SYN) % P_SYN
def moon_age(y, m, d): return moon_age_jd(jdn(y, m, d) - 0.5 + (12 - 9) / 24)   # その日の正午（日本の時刻）


def self_check():
    """式の確かめ：1900〜2100年の全部の日で、曜日が Python のカレンダーと合うこと。ユリウス日の基準（2000年1月1日＝2451545）。"""
    assert jdn(2000, 1, 1) == 2451545
    d = dt.date(1900, 1, 1); n = 0
    while d <= dt.date(2100, 12, 31):
        assert jdn(d.year, d.month, d.day) % 7 == d.weekday(), d
        assert jdn(d.year, d.month, d.day) - jdn(1900, 1, 1) == (d - dt.date(1900, 1, 1)).days
        d += dt.timedelta(days=1); n += 1
    return n


def moon_check():
    """国立天文台の2027年の朔13回の時刻に、このページの式を当てたときのずれ（時間）。0なら、ぴったり。"""
    out = []
    for mo, d, h, mi in NAOJ_SAKU_2027:
        a = moon_age_jd(jdn(2027, mo, d) - 0.5 + (h + mi / 60 - 9) / 24)
        if a > P_SYN / 2: a -= P_SYN
        out.append((mo, d, h, mi, a * 24))
    return out


CHECK_DAYS = self_check()
MOON = moon_check()
MOON_MAX = max(abs(r[4]) for r in MOON)
MOON_MAX_H = round(MOON_MAX)


def newyear_table():
    rows = ""
    for y in range(2026, 2033):
        w0, w1 = dt.date(y, 1, 1).weekday(), dt.date(y + 1, 1, 1).weekday()
        n = (dt.date(y + 1, 1, 1) - dt.date(y, 1, 1)).days
        rows += (f"<tr><td>{y}年</td><td>{WD[w0]}曜日</td><td>{'うるう年' if is_leap(y) else '平年'}（{n}日）</td>"
                 f"<td>{y + 1}年は {WD[w1]}曜日（{n % 7}つ先）</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>年</th><th>1月1日の曜日</th><th>その年の長さ</th><th>次の年の1月1日</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def moon_table():
    rows = ""
    for mo, d, h, mi, e in MOON:
        s = "ぴったり（基準）" if abs(e) < 0.01 else (f"約{abs(e):.1f}時間 {'おそい' if e > 0 else '早い'}")
        rows += f"<tr><td>{mo}月{d}日 {h}時{mi:02d}分</td><td>{s}</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>国立天文台が発表した2027年の朔（新月）</th><th>このページの式の新月とのずれ</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def band(n, p):
    mu = n * p / 100; sd = math.sqrt(n * p / 100 * (1 - p / 100))
    return mu, sd, max(0, math.ceil(mu - 2 * sd)), math.floor(mu + 2 * sd)


def exp_table():
    p = K["RANKS"][0][1]; rows = ""
    for n in K["EXPN"]:
        mu, sd, lo, hi = band(n, p)
        rows += f"<tr><td>{n:,}人</td><td>{mu:,.0f}人</td><td>{lo:,}〜{hi:,}人</td><td>{lo / n * 100:.1f}〜{hi / n * 100:.1f}%</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>引く人数</th><th>大吉の人数（設定どおりなら）</th><th>だいたいおさまるはんい（めやす）</th><th>割合でいうと</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def rank_table():
    rows = "".join(f"<tr><td>{k}</td><td>{p}%</td><td>{'・'.join(K['WORDS'][k][:1])} など</td></tr>" for k, p in K["RANKS"])
    return ('<div class="tbl-scroll"><table><thead><tr><th>総合運</th><th>出やすさ（設定）</th><th>ひとことの例</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def const_table():
    rows = [
        ("うるう年の決まり", "4でわり切れる年はうるう年。ただし100でわり切れて400でわり切れない年は平年", "国立天文台"),
        ("ユリウス日の基準", "2000年1月1日＝2451545日", "国立天文台 暦Wiki"),
        ("曜日の出し方", "ユリウス日を7でわったあまり（0＝月曜…6＝日曜）", f"このページの式。1900〜2100年の全部の日（{CHECK_DAYS:,}日）でカレンダーと合うことを確かめた"),
        ("朔望月（月の満ち欠けの周期）の平均", f"{P_SYN}日", "国立天文台 暦Wiki"),
        ("月齢を数える基準の新月", f"{REF['y']}年{REF['m']}月{REF['d']}日 {REF['h']}時{REF['min']}分（日本の時刻）", "国立天文台 暦要項"),
        ("月齢を出す時刻", "その日の正午（日本の時刻）", "設定（正午月齢）"),
        ("総合運の出やすさ", "・".join(f"{k}{p}%" for k, p in K["RANKS"]), "設定（めやす）"),
        ("★の数", "★1〜★5が同じ出やすさ", "設定（めやす）"),
        ("ラッキーカラー・アイテム・数字", f"{len(K['COLORS'])}色・{len(K['ITEMS'])}こ・1〜9", "設定（めやす）"),
        ("文字を数にまぜる計算", f"FNV-1a（32ビット。はじめの数 {FNV_OFFSET}、かける数 {FNV_PRIME}）", "RFC 9923"),
        ("実験のでたらめな誕生日", f"今日より前の100年ぶん（{K['EXPAN']:,}日）から、かさならないようにえらぶ", "設定（めやす）"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字・決まり</th><th>出どころ</th></tr></thead><tbody>{body}</tbody></table></div>'


def week_svg():
    cells = ""
    for i in range(8):
        x = 14 + i * 42; last = i == 7
        cells += (f'<rect x="{x}" y="34" width="36" height="36" rx="7" fill="{"#fde68a" if last else "#e0f2fe"}" stroke="{"#b45309" if last else "#0369a1"}" stroke-width="1.5"/>'
                  f'<text x="{x + 18}" y="57" font-size="12.5" text-anchor="middle" fill="#14181d" font-weight="700">{"＋1日" if last else "1週"}</text>')
    return ('<figure style="margin:14px 0"><svg viewBox="0 0 360 100" role="img" aria-label="365日は、7日の週が52回と、あまり1日でできている図" '
            'style="width:100%;max-width:520px;height:auto;display:block;margin:0 auto;background:#f8fafc;border-radius:12px">'
            '<text x="180" y="22" font-size="13" text-anchor="middle" fill="#14181d" font-weight="700">365日 ＝ 7日 × 52週 ＋ 1日</text>'
            f'{cells}<text x="150" y="90" font-size="11.5" text-anchor="middle" fill="#475569">（青い箱は7つだけですが、本当は52週あります）</text>'
            '</svg><figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">図：52週ぶんは同じ曜日にもどります。あまった1日のぶんだけ、曜日が1つ先に進みます。</figcaption></figure>')


P0 = K["RANKS"][0][1]
MU1000, SD1000, LO1000, HI1000 = band(1000, P0)

FAQ = [
    ("来年の今日は、何曜日になりますか？",
     "ふつうは、今日の曜日の「1つ先」です。365日は52週と1日なので、1日ぶんだけ曜日がずれます。"
     "今日から来年の今日までのあいだに2月29日（うるう日）が入るときは366日になるので、「2つ先」になります。上のボタンをおすと、今日の日付で計算した答えが出ます。"),
    ("この占いは当たりますか？",
     "当たるようには作っていません。運勢は、誕生日と日付の文字を数にまぜて作った乱数で決めた、あそびのおみくじです。未来を当てるものではありません。"
     "いっぽう、曜日・今日からの日数・うるう年・年れいは、式で計算した数字です。"),
    ("同じ誕生日を入れると、毎回同じ結果になりますか？",
     "はい。同じ誕生日と同じ「今日」なら、何回おしても同じ結果です。乱数のもとになる数（たね）を、誕生日と日付から作っているからです。"
     "日付が変わると、結果も変わります。同じ誕生日の人どうしは、同じ結果になります。"),
    ("入れた誕生日は、どこかに送られますか？",
     "いいえ。計算はすべて、この端末のブラウザの中で行います。誕生日はどこにも送りませんし、保存もしません。ページを閉じると消えます。誕生日を入れなくても、あそべます。"),
    ("悪い結果が出たら、どうすればいいですか？",
     "気にしなくて大じょうぶです。このページのおみくじは、大吉・中吉・小吉・吉・末吉の5つだけで、どれも前向きなひとことにしています。"
     "乱数で決めたあそびなので、本当の来年の1日は、自分の行動で決まります。"),
    ("月の形（月齢）は、どのくらい正確ですか？",
     f"めやすです。国立天文台が発表した2027年1月8日の新月を基準に、月の満ち欠けの平均の周期（{P_SYN}日）で数えています。"
     f"本当の周期は毎回少しずつちがうので、2027年の新月13回でくらべると、最大で約{MOON_MAX_H}時間のずれがありました。月齢でいうと、1日より小さいずれです。正確な月齢は、国立天文台の「今月のこよみ」などで見られます。"),
    (f"1000人ぶん引くと、大吉はちょうど{MU1000:.0f}人になりますか？",
     f"ぴったりにはなりません。大吉の出やすさは{P0}%の設定なので、1000人なら{MU1000:.0f}人の前後になります。めやすとして、{LO1000}〜{HI1000}人のあいだにおさまることが多いです。"
     "人数を10人・100人・1万人に変えて、ばらつきの大きさをくらべてみてください。"),
]
REL = [("kotoshi-unsei", "🎍", "今年の運勢占い"), ("tanjyobi-uranai", "🔢", "誕生日でわかる運命数"), ("yesno-uranai", "🔮", "イエス・ノー占い"),
       ("kyou-no-tsuki", "🌙", "今日の月（月齢・満ち欠け）"), ("shukujitsu-calendar", "📅", "祝日カレンダー"), ("kakuritsu-keisan", "🎲", "確率計算機")]

QUIZ = [
    ("問1　ふつうの年（365日）のあと、来年の同じ日の曜日は、いくつ先に進む？",
     "<b>1つ先</b>。365日＝7日×52週＋1日。あまった1日のぶんだけ進みます。"),
    ("問2　2028年2月29日をまたぐとき、来年の同じ日の曜日は、いくつ先に進む？",
     "<b>2つ先</b>。あいだが366日＝7日×52週＋2日になるからです。"),
    ("問3　2100年は、うるう年？ 平年？",
     "<b>平年</b>。4でわり切れますが、100でわり切れて400でわり切れない年は平年にする決まりです。"),
    ("問4　月の満ち欠けは、平均でおよそ何日でひとまわりする？",
     f"<b>約29.5日</b>（くわしくは{P_SYN}日）。これを朔望月（さくぼうげつ）といいます。"),
    (f"問5　出やすさ{P0}%の大吉を1000人ぶん引くと、大吉はかならず{MU1000:.0f}人になる？",
     f"<b>ならない</b>。{MU1000:.0f}人の前後でばらつきます。めやすは{LO1000}〜{HI1000}人。人数をふやすほど、割合は{P0}%に近づきます。"),
]

ARTICLE = f"""
<h2>結論：来年の今日の曜日は「1つ先」。うるう日をまたぐと「2つ先」</h2>
<p>来年の同じ日の曜日は、計算でぴったり分かります。ふつうは今日の<b>1つ先</b>の曜日、あいだに2月29日が入るときは<b>2つ先</b>の曜日です。月の形も、めやすなら計算できます。</p>
<p>いっぽう、「運がいいかどうか」は計算できません。このページの運勢は、<b>誕生日と日付から決まる乱数で作ったお楽しみ</b>です。未来を当てるものではありません。計算で分かることと、あそびの部分を、はっきり分けて見せるのが、このページのねらいです。</p>

<h2>このシミュレーターのしくみ・あそび方</h2>
<ol>
<li><b>誕生日を入れる（入れなくてもよい）</b>：入れると、来年の今日の年れいと、自分だけのおみくじが出ます。入れないと、その日みんなに共通のおみくじになります。</li>
<li><b>「来年の今日をのぞく」をおす</b>：カレンダーが12か月ぶんめくれて、月が満ち欠けし、星が流れます。来年の同じ日で止まると、おみくじが開きます。</li>
<li><b>①計算で分かること</b>を見る：曜日、今日からの日数、うるう年かどうか、年れい、月の形。</li>
<li><b>②あそびの運勢</b>を見る：総合運、勉強・仕事、友だち、金運（おこづかい）、チャレンジ、ラッキーカラーなど。</li>
<li><b>③乱数の実験</b>：同じおみくじを1000人ぶん引いて、大吉が何人いるか数えます。</li>
</ol>
<p>「今日の日付」は変えられます。来年の誕生日や、行事の日が何曜日かを調べるのにも使えます。</p>

<h2>曜日が1つ進む理由：365日は52週と1日</h2>
<p>1週間は7日です。365を7でわると、52あまり1。つまり1年は「52週と1日」です。52週ぶんは同じ曜日にもどるので、あまった1日のぶんだけ、曜日が先に進みます。</p>
{week_svg()}
<p>うるう年は366日で、「52週と2日」です。だから、今日から来年の今日までのあいだに2月29日が入ると、曜日は2つ先に進みます。1月1日の曜日をならべると、こうなります。</p>
{newyear_table()}
<p>2028年はうるう年なので、2029年の1月1日は2つ先に進んでいます。表の曜日は、計算機のカレンダーで確かめたものです。</p>

<h2>うるう年の決まり</h2>
<p>国立天文台の説明によると、今のこよみ（グレゴリオ暦）では、うるう年を次のように決めています。</p>
<ul>
<li>西暦が4でわり切れる年は、うるう年。</li>
<li>ただし、100でわり切れて400でわり切れない年は、平年。</li>
</ul>
<p>だから、2028年はうるう年、2100年は平年、2000年はうるう年です。地球が太陽のまわりを1周するのに約365.24219日かかるので、ときどき1日足して、こよみと季節がずれないようにしています。</p>
<p>今日が2月29日のときは、来年に同じ日がありません。このページでは、来年の2月28日を「来年の今日」とする設定にしています。</p>

<h2>曜日の計算のしかた：日付を通し番号にする</h2>
<p>このページは、日付を<b>ユリウス日</b>という通し番号になおしてから計算しています。ユリウス日は、大昔のある日から数えた日数で、2000年1月1日は2451545日です（国立天文台 暦Wiki）。</p>
<ul>
<li><b>今日からの日数</b>＝来年の今日のユリウス日 − 今日のユリウス日</li>
<li><b>曜日</b>＝ユリウス日を7でわったあまり（0なら月曜、1なら火曜…6なら日曜）</li>
</ul>
<p>日付からユリウス日を出す式が正しいかどうかは、1900年1月1日から2100年12月31日までの全部の日（{CHECK_DAYS:,}日）で、計算機のカレンダーの曜日・日数と合うことを確かめました。</p>

<h2>月の形の計算：新月から何日たったか（月齢）</h2>
<p>月齢（げつれい）は、新月（朔・さく）から何日たったかを表す数です。新月のしゅんかんが0で、1日たつごとに1ふえます（国立天文台 暦Wiki）。月齢が7くらいなら右半分が光る半月（上弦）、15くらいなら満月、22くらいなら左半分が光る半月（下弦）です。</p>
<p>このページでは、次のように近似しています。</p>
<ul>
<li>基準：国立天文台が発表した新月の時刻（{REF['y']}年{REF['m']}月{REF['d']}日 {REF['h']}時{REF['min']}分）。</li>
<li>周期：月の満ち欠けの平均の周期（朔望月）＝{P_SYN}日。</li>
<li>月齢＝（その日の正午 − 基準の新月）を{P_SYN}日でわったあまり。</li>
</ul>
<p>本当の満ち欠けの周期は、29.3〜29.8日ほどのはばで毎回変わります。そのため、この式は<b>めやす</b>です。国立天文台が発表した2027年の新月13回とくらべると、ずれは最大で約{MOON_MAX_H}時間でした。</p>
{moon_table()}
<p>絵の月の光っている広さは、月齢から「（1 − cos（360度 × 月齢 ÷ {P_SYN}））÷ 2」で出した、かんたんな近似です。日本など北半球から見たときの向き（新月のあと、右がわから光る）でかいています。</p>

<h2>年れいの計算</h2>
<p>年れいは、「来年の年 − 生まれた年」を出して、来年の今日がまだ誕生日の前なら1を引きます。誕生日の当日なら、ちょうど年れいが1つふえた日です。2月29日生まれの人は、うるう年でない年は3月1日から年れいが上がる数え方にしています。「生まれてから何日」は、2つの日付のユリウス日の引き算です。</p>

<h2>運勢のしくみ：誕生日と日付から決まる乱数</h2>
<p>運勢は、次の手じゅんで作っています。どれも、あそびのための<b>設定</b>です。</p>
<ol>
<li>「誕生日」と「来年の今日の日付」の文字をつなげる（誕生日を入れないときは、日付だけ）。</li>
<li>その文字を、FNV-1a というまぜ方で、1つの大きな数にする。これが乱数の「たね」です。</li>
<li>たねから、0以上1未満の数を順番に作る（疑似乱数）。1つめで総合運、2〜5つめで★の数、そのあとでラッキーカラーなどを決める。</li>
</ol>
<p>たねが同じなら、出てくる数もいつも同じです。だから、同じ入力なら同じ結果になります。本物のサイコロのように毎回変わるわけではないので、「疑似（ぎじ）乱数」とよびます。</p>
{rank_table()}
<p>「凶」は入れていません。病気・けが・事故などの予言も、出ないようにしています。出やすさの数字は、このページで決めたもので、神社やお寺のおみくじの割合とは関係ありません。</p>

<h2>実験：1000人ぶん引いたら、大吉は何人？</h2>
<p>大吉の出やすさは{P0}%の設定です。では、1000人が引いたら、大吉はちょうど{MU1000:.0f}人でしょうか。上の③でためすと、{MU1000:.0f}人ぴったりになることは少なく、前後にばらつきます。</p>
<p>ばらつきの大きさは、計算でめやすが出せます。当たる確率が p のくじを n 人が引くと、当たる人数の標準偏差（ばらつきの目安）は √（n × p ×（1 − p））です。n＝1000、p＝0.1 なら約{SD1000:.1f}人。「平均 ± 標準偏差2つぶん」のはんいに、およそ95%がおさまると言われています（正規分布で近似したとき）。</p>
{exp_table()}
<p>人数が少ないと、割合は大きくゆれます（10人では、この近似はあらくなります）。人数をふやすと、割合は{P0}%に近づいていきます。もし1万人引いても{P0}%から大きくはなれていたら、乱数の作り方にかたよりがあるサインです。実験の図は、このページの乱数にかたよりがないかを、自分の目で確かめるためのものです。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="ry-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>月齢は、平均の周期で数えた近似です。本当の月齢とは、1日より小さいはばでずれることがあります。基準からはなれた年では、ずれ方が変わることがあります。</li>
<li>月齢は、その日の正午（日本の時刻）の数字です。月の出入りの時刻や、見える方角は計算していません。</li>
<li>日付は、今のこよみ（グレゴリオ暦）で計算しています。「今日」は、端末の時計の日付を使います。</li>
<li>祝日かどうか、天気、日の出入りは、出していません。</li>
<li>運勢の出やすさ・ことば・色・アイテムは、すべてこのページで決めた設定です。未来を当てるものではありません。</li>
<li>実験の誕生日は、今日より前の100年ぶんの日から、でたらめにえらんでいます。同じ誕生日の人は同じ結果になるので、誕生日がかさならないようにしています。本当の人の誕生日の集まりではありません。</li>
</ul>

<h2>まとめ：計算できる未来と、できない未来</h2>
<p>来年の今日の曜日や日数は、式でぴったり計算できます。月の形も、めやすなら計算できます。でも、その日がどんな1日になるかは、だれにも計算できません。おみくじは乱数のあそびとして楽しんで、来年の今日にやりたいことを、1つ考えてみてください。カレンダーに書いておけば、1年後にたしかめられます。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "国立天文台「よくある質問 質問3-6 どの年がうるう年になるの？」 " + a("https://www.nao.ac.jp/faq/a0306.html") +
    " （西暦が4でわり切れる年はうるう年。100でわり切れて400でわり切れない年は平年。地球が太陽を1周するのは約365.24219日）",
    "国立天文台 暦計算室 暦Wiki「グレゴリオ暦」 " + a("https://eco.mtk.nao.ac.jp/koyomi/wiki/A5B0A5ECA5B4A5EAA5AACEF1.html") +
    " （うるう年の入れ方。400年の合計日数は7の倍数なので、400年後の同じ月日は同じ曜日になる）",
    "国立天文台 暦計算室 暦Wiki「ユリウス日」 " + a("https://eco.mtk.nao.ac.jp/koyomi/wiki/A5E6A5EAA5A6A5B9C6FC.html") +
    " （ユリウス日は、紀元前4713年1月1日から数えた日数。グレゴリオ暦の2000年1月1日は2451545日。日数の計算に広く使われる）",
    "国立天文台 暦計算室 暦Wiki「月の満ち欠け」 " + a("https://eco.mtk.nao.ac.jp/koyomi/wiki/B7EEA4CECBFEA4C1B7E7A4B1.html") +
    " （月は、朔（新月）→上弦→望（満月）→下弦と形が変わる。周期は約29.5日、より正確には29.530589日（朔望月））",
    "国立天文台 暦計算室 暦Wiki「月の満ち欠け／月齢」 " + a("https://eco.mtk.nao.ac.jp/koyomi/wiki/B7EEA4CECBFEA4C1B7E7A4B12FB7EECEF0.html") +
    " （月齢は、朔からの経過時間を日の単位で表したもの。正午月齢など、決まった時刻の月齢を表示することが多い。満ち欠けの周期は29.3〜29.8日ほどのはばで変わる）",
    "国立天文台 暦計算室「令和9年（2027）暦要項 朔弦望」 " + a("https://eco.mtk.nao.ac.jp/koyomi/yoko/2027/rekiyou273.html") +
    " （2027年の朔（新月）13回の日付と時刻。月齢の基準にした1月8日5時24分と、式の確かめに使った）",
    "RFC 9923「The FNV Non-Cryptographic Hash Algorithm」（2026年2月） " + a("https://www.rfc-editor.org/rfc/rfc9923.txt") +
    " （文字を数にまぜる計算 FNV-1a の説明。誕生日と日付から、乱数のたねを作るのに使った）",
    "ウィキペディア日本語版「二項分布」 " + a("https://ja.wikipedia.org/wiki/%E4%BA%8C%E9%A0%85%E5%88%86%E5%B8%83") +
    " （確率 p のことを n 回ためしたとき、起こる回数の平均は np、分散は np(1−p)。n が大きいと正規分布で近似できる）",
    "ウィキペディア日本語版「68–95–99.7則」 " + a("https://ja.wikipedia.org/wiki/68%E2%80%9395%E2%80%9399.7%E5%89%87") +
    " （正規分布では、平均から標準偏差2つぶんのはんいに約95%が入る）",
    f"総合運の出やすさ（{'・'.join(f'{k}{p}%' for k, p in K['RANKS'])}）、★の数、ひとこと、ラッキーカラー・アイテム・数字、たねから乱数を作る計算の組み合わせ、"
    "今日が2月29日のときに来年の2月28日を使うこと、月齢を正午の数字にすること、月の光っている広さの近似、実験の誕生日のえらび方、アニメの長さは、"
    "このページで決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.ry-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.ry-h:first-child{margin-top:0}
.ry-form{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 14px;margin-bottom:12px}
.ry-form label{display:block;font-weight:800;font-size:13px;margin-bottom:6px}
.ry-form label small{font-weight:600;color:var(--ink-2);font-size:11.5px}
.ry-form input[type=date]{display:block;width:100%;max-width:100%;min-width:0;box-sizing:border-box;font:inherit;font-weight:700;font-size:16px;padding:10px 10px;border:1.5px solid var(--line);border-radius:10px;background:#fff;color:var(--ink);min-height:46px;-webkit-appearance:none;appearance:none}
.ry-form input[type=date]:focus{outline:none;border-color:#6d5bd0;box-shadow:0 0 0 3px rgba(109,91,208,.18)}
.ry-mini{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}
.ry-mini button,.ry-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:7px 12px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:38px}
.ry-chips{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0;align-items:center}
.ry-chips button.on{background:#ede9fe;border-color:#6d5bd0;color:#3b2a8c}
.ry-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px}
.ry-err{color:#b91c1c;font-weight:800;font-size:13px;margin:6px 0 0;min-height:1.2em}
#ryWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #2a2f55;background:#0d1030;max-width:720px;margin:12px auto 0}
#ryMain{display:block;width:100%;aspect-ratio:4/3}
.ry-ov{position:absolute;right:8px;bottom:8px}
.ry-ov button{border:0;border-radius:999px;background:rgba(255,255,255,.16);color:#fff;font:inherit;font-weight:800;font-size:12px;padding:7px 11px;cursor:pointer;min-height:36px}
.ry-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.ry-facts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.ry-facts div{background:#eef2ff;border-radius:12px;padding:10px 10px;min-width:0}
.ry-facts span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.ry-facts b{display:block;font-size:18px;color:#27227a;line-height:1.4;margin:2px 0;overflow-wrap:anywhere;font-variant-numeric:tabular-nums}
.ry-facts small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.5;overflow-wrap:anywhere}
.ry-note{font-size:13.5px;color:var(--ink);background:#eef2ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
.ry-warn{font-size:13px;color:#5b3a12;background:#fff7e0;border:1.5px dashed #d4a017;border-radius:10px;padding:9px 12px;margin:0 0 10px;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
.ry-fo{display:grid;grid-template-columns:minmax(0,150px) minmax(0,1fr);gap:10px;align-items:stretch}
.ry-rank{background:#fffdf5;border:2px solid #b91c1c;border-radius:12px;text-align:center;padding:12px 6px;min-width:0}
.ry-rank span{display:block;font-size:11.5px;font-weight:800;color:#7f1d1d}
.ry-rank b{display:block;font-size:40px;line-height:1.25;color:#b91c1c;font-weight:900;letter-spacing:.05em}
.ry-rank small{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.ry-rows{display:grid;gap:6px;min-width:0}
.ry-rows div{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;background:#fff7e0;border-radius:10px;padding:7px 10px;font-size:13px;font-weight:800;min-width:0}
.ry-rows div i{font-style:normal;color:#d4a017;letter-spacing:.06em;font-size:14px;white-space:nowrap}
.ry-rows div i u{text-decoration:none;color:#e5dcc3}
.ry-rows div small{font-size:11.5px;color:var(--ink-2);font-weight:700}
.ry-lucky{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.ry-lucky span{display:inline-flex;align-items:center;gap:6px;font-size:13px;font-weight:800;border-radius:999px;padding:6px 12px;background:#fff;border:1.5px solid var(--line);overflow-wrap:anywhere}
.ry-lucky em{display:inline-block;width:16px;height:16px;border-radius:50%;border:1.5px solid rgba(0,0,0,.25);flex:none}
.ry-wait{font-size:13.5px;font-weight:700;color:var(--ink-2);background:#f4f5f7;border-radius:10px;padding:14px 12px;text-align:center}
#ryExp{display:block;width:100%;aspect-ratio:16/8;border-radius:14px;background:#fbfaff;border:1px solid var(--line)}
.ry-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:10px 0 4px}
.ry-ctrl .btn{width:auto;padding:11px 16px;min-height:46px}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}
.ry-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.ry-quiz summary{cursor:pointer;font-weight:700}
.ry-quiz p{margin:8px 0 2px}
@media (max-width:760px){.ry-facts{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#ryMain{aspect-ratio:1/1}#ryExp{aspect-ratio:4/3}.ry-form{grid-template-columns:minmax(0,1fr)}.ry-fo{grid-template-columns:minmax(0,1fr)}.ry-facts b{font-size:16.5px}.ry-rank b{font-size:36px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="ry-h">来年の今日をのぞく</h2>
    <div class="ry-form">
      <div>
        <label for="ryBirth">🎂 誕生日 <small>（入れなくてもOK）</small></label>
        <input type="date" id="ryBirth" min="1900-01-01" autocomplete="off">
        <div class="ry-mini"><button type="button" id="ryClear">誕生日を消す</button></div>
      </div>
      <div>
        <label for="ryToday">📅 今日の日付 <small>（変えてもOK）</small></label>
        <input type="date" id="ryToday" min="1900-01-01" max="2998-12-31" autocomplete="off">
        <div class="ry-mini"><button type="button" id="ryNow">今日にもどす</button></div>
      </div>
    </div>
    <button class="btn btn-primary" id="ryGo" type="button">🔮 来年の今日をのぞく</button>
    <p class="ry-err" id="ryErr" role="alert"></p>
    <p class="ry-hint">🔒 入れた誕生日は、この端末の中だけで使います。どこにも送りません。保存もしません。</p>
    <div id="ryWrap">
      <canvas id="ryMain" role="img" aria-label="夜空の下で、日めくりカレンダーが1年ぶんめくれて、来年の同じ日で止まり、おみくじが開く絵"></canvas>
      <div class="ry-ov"><button type="button" id="rySkip">⏩ すぐ結果を見る</button></div>
    </div>

    <h2 class="ry-h">① 計算で分かること（本当の数字）</h2>
    <div class="ry-facts" id="ryFacts" aria-live="polite"></div>
    <p class="ry-note" id="ryFactNote"></p>

    <h2 class="ry-h">② あそびの運勢（乱数のおみくじ）</h2>
    <p class="ry-warn">⚠️ ここから下は<b>あそび</b>です。誕生日と日付から決まる乱数で作ったお楽しみで、未来を当てるものではありません。同じ入力なら、何回おしても同じ結果になります。</p>
    <div id="ryFo" aria-live="polite"><p class="ry-wait">「🔮 来年の今日をのぞく」をおすと、おみくじが開きます。</p></div>

    <h2 class="ry-h">③ 乱数の実験：たくさんの人が引いたら、大吉は何人？</h2>
    <canvas id="ryExp" role="img" aria-label="おみくじをたくさんの人が引いたときの、大吉・中吉・小吉・吉・末吉の人数をくらべる棒グラフ"></canvas>
    <div class="ry-chips" id="ryN"><span class="ry-lab">引く人数</span></div>
    <div class="ry-ctrl"><button class="btn btn-ghost" id="ryAgain" type="button">🎲 べつの人たちで、もう一度引く</button></div>
    <p class="ry-note" id="ryExpNote"></p>
    <p class="ry-hint">※ 1人ずつ、でたらめな誕生日（今日より前の100年ぶんから、かさならないようにえらぶ設定）を作って、上と同じおみくじを引いています。点線は「設定どおりなら、この人数」、うすい帯は「だいたいこのはんいにおさまる」めやすです。</p>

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
  const K = __CONST__;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const ease = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const eout = t => 1 - Math.pow(1 - t, 3);
  const TAU = Math.PI * 2, fl = Math.floor;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches); if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const WD = ['月', '火', '水', '木', '金', '土', '日'];

  // ---------- こよみの計算 ----------
  // 日付 → ユリウス日（日付の通し番号）。2000年1月1日＝2451545
  function jdn(y, m, d) { const a = fl((14 - m) / 12), yy = y + 4800 - a, mm = m + 12 * a - 3; return d + fl((153 * mm + 2) / 5) + 365 * yy + fl(yy / 4) - fl(yy / 100) + fl(yy / 400) - 32045; }
  function fromJdn(J) { const f = J + 1401 + fl(fl((4 * J + 274277) / 146097) * 3 / 4) - 38, e = 4 * f + 3, g = fl((e % 1461) / 4), h = 5 * g + 2; const D = fl((h % 153) / 5) + 1, M = (fl(h / 153) + 2) % 12 + 1; return { y: fl(e / 1461) - 4716 + fl((14 - M) / 12), m: M, d: D }; }
  const isLeap = y => (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
  const mlen = (y, m) => [31, isLeap(y) ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1];
  const wdOf = o => ((jdn(o.y, o.m, o.d) % 7) + 7) % 7;   // 0＝月曜 … 6＝日曜
  function parse(s) { if (s && typeof s === 'object') return s; const m = /^(\d{4})-(\d{1,2})-(\d{1,2})$/.exec(String(s || '').trim()); if (!m) return null; const y = +m[1], mo = +m[2], d = +m[3]; if (y < 1600 || y > 2998 || mo < 1 || mo > 12 || d < 1 || d > mlen(y, mo)) return null; return { y, m: mo, d }; }
  const iso = o => o.y + '-' + String(o.m).padStart(2, '0') + '-' + String(o.d).padStart(2, '0');
  const jp = o => o.y + '年' + o.m + '月' + o.d + '日';
  const nextYear = o => ({ y: o.y + 1, m: o.m, d: (o.m === 2 && o.d === 29) ? 28 : o.d });
  // 月齢（近似）：国立天文台の朔（新月）1回を基準に、平均の朔望月で数える。その日の正午（日本の時刻）
  const JREF = jdn(K.REF.y, K.REF.m, K.REF.d) - 0.5 + (K.REF.h + K.REF.min / 60 - 9) / 24;
  const moonAge = o => { const jd = jdn(o.y, o.m, o.d) - 0.5 + (12 - 9) / 24; return (((jd - JREF) % K.P) + K.P) % K.P; };
  const moonLit = age => (1 - Math.cos(TAU * age / K.P)) / 2;
  function moonName(age) { const p = age / K.P; return p < 0.04 || p >= 0.96 ? '新月ごろ' : p < 0.2 ? '三日月ごろ' : p < 0.3 ? '上弦の月（右半分）ごろ' : p < 0.46 ? 'ふくらんだ月' : p < 0.54 ? '満月ごろ' : p < 0.7 ? '少しかけた月' : p < 0.8 ? '下弦の月（左半分）ごろ' : '細い月（明け方）'; }
  function localToday() { const t = new Date(); return { y: t.getFullYear(), m: t.getMonth() + 1, d: t.getDate() }; }

  function facts(today, birth) {
    const tg = nextYear(today), J0 = jdn(today.y, today.m, today.d), J1 = jdn(tg.y, tg.m, tg.d), days = J1 - J0;
    const f = { today: iso(today), target: iso(tg), targetJp: jp(tg), jdnToday: J0, jdnTarget: J1, days, weeks: fl(days / 7), rest: days % 7,
      weekdayToday: WD[wdOf(today)], weekday: WD[wdOf(tg)], weekdayIndex: wdOf(tg), leap: isLeap(tg.y), yearLen: isLeap(tg.y) ? 366 : 365,
      dayOfYear: J1 - jdn(tg.y, 1, 1) + 1, feb29: today.m === 2 && today.d === 29,
      moonAgeToday: +moonAge(today).toFixed(1), moonAge: +moonAge(tg).toFixed(1), moonName: moonName(moonAge(tg)), moonLit: Math.round(moonLit(moonAge(tg)) * 100), age: null, livedDays: null, birthday: false };
    if (birth) {
      const before = tg.m < birth.m || (tg.m === birth.m && tg.d < birth.d);
      f.age = tg.y - birth.y - (before ? 1 : 0); f.livedDays = J1 - jdn(birth.y, birth.m, birth.d);
      f.birthday = (tg.m === birth.m && tg.d === birth.d) || (birth.m === 2 && birth.d === 29 && !isLeap(tg.y) && tg.m === 3 && tg.d === 1);
    }
    return f;
  }

  // ---------- あそびの運勢（乱数） ----------
  function fnv(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  function prng(a) { return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function rankIdx(r) { let c = 0; for (let i = 0; i < K.RANKS.length; i++) { c += K.RANKS[i][1] / 100; if (r < c) return i; } return K.RANKS.length - 1; }
  const keyOf = (birthIso, targetIso) => (birthIso || 'minna') + '|' + targetIso;
  function draw1(key) {
    const seed = fnv(key), r = prng(seed), ri = rankIdx(r()), stars = {};
    for (const c of K.CATS) stars[c[0]] = 1 + fl(r() * 5);
    const col = K.COLORS[fl(r() * K.COLORS.length)], item = K.ITEMS[fl(r() * K.ITEMS.length)], num = 1 + fl(r() * 9), rank = K.RANKS[ri][0], ws = K.WORDS[rank];
    return { seed, rank, rankIndex: ri, stars, color: col[0], colorHex: col[1], item, number: num, word: ws[fl(r() * ws.length)] };
  }
  const rankOnly = key => rankIdx(prng(fnv(key))());

  // ---------- 状態 ----------
  const S = { today: null, birth: null, f: null, fo: null, pages: [], phase: 'idle', t: 0, clock: 0, revealed: false, burst: false };
  function compute(today, birth) {
    S.today = today; S.birth = birth || null; S.f = facts(today, S.birth); const tg = parse(S.f.target);
    S.fo = draw1(keyOf(S.birth ? iso(S.birth) : '', S.f.target));
    S.pages = []; for (let k = 0; k <= 12; k++) { const mi = today.m - 1 + k, y = today.y + fl(mi / 12), m = mi % 12 + 1; S.pages.push(k === 12 ? tg : { y, m, d: Math.min(today.d, mlen(y, m)) }); }
  }

  // ---------- 絵 ----------
  const cv = $('ryMain');
  function fit(c) { const w = c.clientWidth || 600, h = c.clientHeight || 400, d = Math.min(2, window.devicePixelRatio || 1); if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [w, h, g]; }
  let sd = 20261217; const rnd = () => { sd = (sd * 1664525 + 1013904223) >>> 0; return sd / 4294967296; };
  const stars = []; for (let i = 0; i < 150; i++) stars.push({ x: rnd(), y: rnd() * 0.82, s: 0.5 + rnd() * rnd() * 1.9, ph: rnd() * TAU, sp: 0.6 + rnd() * 2.2, c: rnd() });
  const shoot = [], FX = [];
  function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function star4(g, x, y, r, rot) { g.beginPath(); for (let i = 0; i < 8; i++) { const a = rot + i * Math.PI / 4, q = i % 2 ? r * 0.38 : r; g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } g.closePath(); g.fill(); }
  function drawMoon(g, cx, cy, r, age) {
    const p = age / K.P, c = Math.cos(TAU * p), wax = p < 0.5;
    const gl = g.createRadialGradient(cx, cy, r * 0.6, cx, cy, r * 2.3); gl.addColorStop(0, 'rgba(255,244,200,' + (0.1 + 0.3 * moonLit(age)).toFixed(3) + ')'); gl.addColorStop(1, 'rgba(255,244,200,0)'); g.fillStyle = gl; g.beginPath(); g.arc(cx, cy, r * 2.3, 0, TAU); g.fill();
    g.save(); g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.clip();
    g.fillStyle = '#2b2f55'; g.fillRect(cx - r, cy - r, r * 2, r * 2);
    g.fillStyle = '#fff3c4'; g.beginPath(); g.arc(cx, cy, r, -Math.PI / 2, Math.PI / 2, !wax); g.closePath(); g.fill();
    g.fillStyle = c > 0 ? '#2b2f55' : '#fff3c4'; g.beginPath(); g.ellipse(cx, cy, Math.max(0.01, r * Math.abs(c)), r, 0, 0, TAU); g.fill();
    g.fillStyle = 'rgba(120,110,70,.16)'; for (const q of [[-0.3, -0.25, 0.2], [0.25, 0.1, 0.26], [-0.1, 0.42, 0.15], [0.42, -0.42, 0.11]]) { g.beginPath(); g.arc(cx + q[0] * r, cy + q[1] * r, q[2] * r, 0, TAU); g.fill(); }
    g.restore(); g.strokeStyle = 'rgba(255,255,255,.22)'; g.lineWidth = 1; g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.stroke();
  }
  function drawPage(g, x, y, cw, ch, p, alpha, rot) {
    const w = wdOf(p), hc = w === 6 ? '#d6336c' : w === 5 ? '#2563eb' : '#0f766e', hh = ch * 0.23, rad = cw * 0.07;
    g.save(); g.translate(x, y); g.rotate(rot || 0); g.globalAlpha = alpha;
    g.fillStyle = 'rgba(0,0,0,.3)'; rr(g, -cw / 2 + 4, -ch / 2 + 6, cw, ch, rad); g.fill();
    g.fillStyle = '#fffefb'; rr(g, -cw / 2, -ch / 2, cw, ch, rad); g.fill();
    g.save(); rr(g, -cw / 2, -ch / 2, cw, ch, rad); g.clip(); g.fillStyle = hc; g.fillRect(-cw / 2, -ch / 2, cw, hh); g.restore();
    g.fillStyle = 'rgba(255,255,255,.9)'; for (const q of [-0.26, 0.26]) { g.beginPath(); g.arc(q * cw, -ch / 2 + hh * 0.26, cw * 0.028, 0, TAU); g.fill(); }
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff'; g.font = '800 ' + (cw * 0.125).toFixed(1) + 'px ' + FONT; g.fillText(p.y + '年 ' + p.m + '月', 0, -ch / 2 + hh * 0.64, cw * 0.92);
    g.fillStyle = '#14181d'; g.font = '900 ' + (ch * 0.4).toFixed(1) + 'px ' + FONT; g.fillText(String(p.d), 0, ch * 0.09, cw * 0.9);
    g.fillStyle = hc; g.font = '800 ' + (cw * 0.15).toFixed(1) + 'px ' + FONT; g.fillText(WD[w] + '曜日', 0, ch * 0.38, cw * 0.9);
    g.restore();
  }
  function tl() {   // いまのアニメの進みぐあい
    if (S.phase === 'idle') return { e: 0, s: 0, u: 0 };
    if (S.phase === 'done') return { e: 12, s: 1, u: 1 };
    const t = S.t, a = K.T1, b = a + K.T2;
    return { e: t < a ? ease(t / a) * 12 : 12, s: ease(clamp((t - a) / K.T2, 0, 1)), u: eout(clamp((t - b) / K.T3, 0, 1)) };
  }
  function draw() {
    const [w, h, g] = fit(cv), m = Math.min(w, h), q = tl(), f = S.f, flipping = S.phase === 'run' && S.t < K.T1;
    // 夜空
    let gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#0a0d2c'); gr.addColorStop(0.6, '#1c1f5a'); gr.addColorStop(1, '#43306e'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    const speed = flipping ? Math.sin(Math.PI * clamp(S.t / K.T1, 0, 1)) : 0;
    for (const s of stars) {
      const tw = RM ? 0.8 : 0.45 + 0.55 * Math.abs(Math.sin(S.clock * s.sp + s.ph)), x = ((s.x - S.clock * 0.004 * (0.3 + s.c) - q.e * 0.02 * (0.3 + s.c)) % 1 + 1) % 1 * w, y = s.y * h;
      g.strokeStyle = g.fillStyle = 'rgba(' + (s.c > 0.8 ? '255,226,170' : s.c < 0.15 ? '190,215,255' : '255,255,255') + ',' + tw.toFixed(3) + ')';
      if (speed > 0.05) { g.lineWidth = s.s; g.lineCap = 'round'; g.beginPath(); g.moveTo(x, y); g.lineTo(x + speed * m * 0.06 * (0.3 + s.c), y); g.stroke(); }
      else { g.beginPath(); g.arc(x, y, s.s, 0, TAU); g.fill(); }
    }
    // 流れ星
    g.lineCap = 'round';
    for (const p of shoot) { const k = 1 - p.life / p.max, L = m * 0.16; const lg = g.createLinearGradient(p.x * w, p.y * h, p.x * w - p.vx * L, p.y * h - p.vy * L); lg.addColorStop(0, 'rgba(255,255,255,' + (0.95 * k).toFixed(3) + ')'); lg.addColorStop(1, 'rgba(255,255,255,0)'); g.strokeStyle = lg; g.lineWidth = 2.2; g.beginPath(); g.moveTo(p.x * w, p.y * h); g.lineTo(p.x * w - p.vx * L, p.y * h - p.vy * L); g.stroke(); g.fillStyle = 'rgba(255,250,220,' + k.toFixed(3) + ')'; g.beginPath(); g.arc(p.x * w, p.y * h, 2.4, 0, TAU); g.fill(); }
    // 丘
    g.fillStyle = '#141433'; g.beginPath(); g.moveTo(0, h); for (let i = 0; i <= 24; i++) { const x = i / 24 * w; g.lineTo(x, h * (0.9 - 0.035 * Math.sin(i * 0.55 + 1) - 0.02 * Math.sin(i * 1.3))); } g.lineTo(w, h); g.closePath(); g.fill();
    g.fillStyle = '#0b0b24'; g.beginPath(); g.moveTo(0, h); for (let i = 0; i <= 24; i++) { const x = i / 24 * w; g.lineTo(x, h * (0.95 - 0.02 * Math.sin(i * 0.8 + 3))); } g.lineTo(w, h); g.closePath(); g.fill();
    // 月（めくるあいだ、日数ぶん満ち欠けする）
    const ageNow = (((f.moonAgeRaw0 + f.days * q.e / 12) % K.P) + K.P) % K.P, mr = m * 0.075, mx = w - mr * 1.9, my = mr * 1.75;
    drawMoon(g, mx, my, mr, q.e >= 12 ? f.moonAgeRaw1 : ageNow);
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = 'rgba(255,255,255,.88)'; g.font = '700 ' + Math.max(10.5, m * 0.034).toFixed(1) + 'px ' + FONT;
    g.fillText('月齢 約' + (q.e >= 12 ? f.moonAgeRaw1 : ageNow).toFixed(1), mx, my + mr * 1.55);
    // 日数カウンター
    const dn = Math.round(f.days * q.e / 12); g.textAlign = 'left'; g.font = '900 ' + Math.max(15, m * 0.062).toFixed(1) + 'px ' + FONT; g.fillStyle = '#fde68a';
    g.fillText(S.phase === 'idle' ? '今日' : '＋' + dn + '日', 12, mr * 1.1);
    g.font = '700 ' + Math.max(10.5, m * 0.034).toFixed(1) + 'px ' + FONT; g.fillStyle = 'rgba(255,255,255,.85)';
    g.fillText(S.phase === 'idle' ? jp(S.today) : q.e >= 12 ? '来年の今日に とうちゃく' : '1年ぶん、めくっています…', 12, mr * 1.1 + Math.max(18, m * 0.062));
    // カレンダー
    const cw = Math.min(w * 0.4, h * 0.46), ch = cw * 1.22, sc = lerp(1, 0.8, q.s), cx = lerp(w * 0.5, w * 0.27, q.s), cy = h * 0.56;
    const cur = Math.min(12, fl(q.e)), fr = q.e - cur;
    for (let i = 3; i >= 1; i--) { g.fillStyle = 'rgba(255,255,255,' + (0.16 + 0.1 * (3 - i)) + ')'; rr(g, cx - cw * sc / 2 + i * 2.5, cy - ch * sc / 2 + i * 3, cw * sc, ch * sc, cw * 0.07 * sc); g.fill(); }
    if (cur < 12) { drawPage(g, cx, cy, cw * sc, ch * sc, S.pages[cur + 1], 1, 0); drawPage(g, cx - fr * cw * 0.95, cy - fr * ch * 0.45 - Math.sin(fr * Math.PI) * ch * 0.22, cw * sc, ch * sc, S.pages[cur], 1 - fr * fr, -fr * 1.15); }
    else drawPage(g, cx, cy, cw * sc, ch * sc, S.pages[12], 1, 0);
    // おみくじ
    if (q.u > 0) {
      const fo = S.fo, pw = Math.min(w * 0.3, 150), ph = h * 0.6, ox = w * 0.7, top = h * 0.31, rev = ph * q.u;
      g.fillStyle = 'rgba(0,0,0,.28)'; g.fillRect(ox - pw / 2 + 4, top + 5, pw, rev);
      g.save(); g.beginPath(); g.rect(ox - pw / 2, top, pw, rev); g.clip();
      g.fillStyle = '#fffdf5'; g.fillRect(ox - pw / 2, top, pw, ph); g.strokeStyle = '#b91c1c'; g.lineWidth = 2; g.strokeRect(ox - pw / 2 + 5, top + 5, pw - 10, ph - 10);
      g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#7f1d1d'; g.font = '800 ' + Math.max(10, pw * 0.105).toFixed(1) + 'px ' + FONT; g.fillText('来年の今日', ox, top + pw * 0.2, pw - 16);
      g.font = '700 ' + Math.max(9, pw * 0.085).toFixed(1) + 'px ' + FONT; g.fillText('あそびのおみくじ', ox, top + pw * 0.34, pw - 16);
      g.strokeStyle = 'rgba(185,28,28,.5)'; g.lineWidth = 1; g.beginPath(); g.moveTo(ox - pw * 0.34, top + pw * 0.44); g.lineTo(ox + pw * 0.34, top + pw * 0.44); g.stroke();
      const chs = fo.rank.split(''), fs = Math.min(pw * 0.44, (ph - pw * 1.1) / (chs.length * 1.08)); g.fillStyle = '#b91c1c'; g.font = '900 ' + fs.toFixed(1) + 'px ' + FONT;
      const y0 = top + pw * 0.5 + (ph - pw * 1.05) / 2 - (chs.length - 1) * fs * 0.54; chs.forEach((c, i) => g.fillText(c, ox, y0 + i * fs * 1.08));
      const ly = top + ph - pw * 0.3; g.fillStyle = '#7f1d1d'; g.font = '700 ' + Math.max(9, pw * 0.085).toFixed(1) + 'px ' + FONT; g.fillText('ラッキーカラー', ox, ly - pw * 0.13, pw - 16);
      g.fillStyle = fo.colorHex; g.beginPath(); g.arc(ox, ly + pw * 0.05, pw * 0.085, 0, TAU); g.fill(); g.strokeStyle = 'rgba(0,0,0,.3)'; g.lineWidth = 1; g.stroke();
      g.restore();
      const bar = (y, hh) => { const bg = g.createLinearGradient(0, y, 0, y + hh); bg.addColorStop(0, '#d9a760'); bg.addColorStop(0.5, '#f1d29a'); bg.addColorStop(1, '#9c6b2e'); g.fillStyle = bg; rr(g, ox - pw / 2 - 6, y, pw + 12, hh, hh / 2); g.fill(); };
      bar(top - pw * 0.05, pw * 0.1); if (q.u < 1) bar(top + rev - pw * 0.06, pw * 0.13);
    }
    // きらきら
    for (const p of FX) { const k = 1 - p.life / p.max; g.globalAlpha = clamp(k * 1.5, 0, 1); g.fillStyle = p.c; star4(g, p.x * w, p.y * h, p.s * m * (0.6 + 0.4 * k), p.r + p.life * 3); }
    g.globalAlpha = 1;
    if (S.phase === 'idle') { const tx = '「🔮 来年の今日をのぞく」をおしてね'; g.textAlign = 'center'; g.font = '800 ' + Math.max(12, m * 0.04).toFixed(1) + 'px ' + FONT; g.fillStyle = 'rgba(255,255,255,.92)'; g.fillText(tx, w / 2, h * 0.93, w - 20); }
  }
  function burst() {
    S.burst = true; if (RM) return; const cols = ['#fde68a', '#ffffff', S.fo.colorHex, '#fca5a5', '#a5b4fc'];
    for (let i = 0; i < 70; i++) { const a = Math.random() * TAU, v = 0.12 + Math.random() * 0.5; FX.push({ x: 0.7, y: 0.5, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 0.12, life: 0, max: 0.9 + Math.random() * 0.9, c: cols[i % cols.length], s: 0.012 + Math.random() * 0.02, r: Math.random() * 3 }); }
  }
  function update(dt) {
    S.clock += dt;
    if (S.phase === 'run') {
      S.t += dt; const tot = K.T1 + K.T2 + K.T3;
      if (S.t < K.T1 && Math.random() < dt * 9) spawnShoot();
      if (!S.revealed && S.t >= K.T1 + K.T2 + K.T3 * 0.55) reveal();
      if (S.t >= tot) { S.phase = 'done'; if (!S.burst) burst(); syncUi(); }
    } else if (!RM && Math.random() < dt * 0.22) spawnShoot();
    for (let i = shoot.length - 1; i >= 0; i--) { const p = shoot[i]; p.life += dt; p.x += p.vx * dt * 0.9; p.y += p.vy * dt * 0.9; if (p.life > p.max) shoot.splice(i, 1); }
    for (let i = FX.length - 1; i >= 0; i--) { const p = FX[i]; p.life += dt; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 0.5 * dt; if (p.life > p.max) FX.splice(i, 1); }
  }
  function spawnShoot() { if (shoot.length > 7) return; const a = 0.5 + Math.random() * 0.5; shoot.push({ x: 0.25 + Math.random() * 0.85, y: Math.random() * 0.35, vx: -Math.cos(a), vy: Math.sin(a), life: 0, max: 0.55 + Math.random() * 0.5 }); }
  let raf = 0, last = 0, vis = true;
  const wantLoop = () => S.phase === 'run' || FX.length > 0 || (vis && !RM && !document.hidden);
  function frame(ts) { raf = 0; const dt = last ? Math.min(0.05, (ts - last) / 1000) : 1 / 60; last = ts; update(dt); draw(); if (EX.q < 1) expStep(dt); if (wantLoop() || EX.q < 1) raf = requestAnimationFrame(frame); else last = 0; }
  function wake() { if (!raf) raf = requestAnimationFrame(frame); }
  if ('IntersectionObserver' in window) new IntersectionObserver(es => { vis = es[0].isIntersecting; if (vis) wake(); }).observe(cv);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) wake(); });

  // ---------- 表示 ----------
  const starStr = n => '★'.repeat(n) + '<u>' + '★'.repeat(5 - n) + '</u>';
  function renderFacts() {
    const f = S.f, card = (a, b, c) => '<div><span>' + a + '</span><b>' + b + '</b><small>' + c + '</small></div>';
    let h = card('来年の今日', f.targetJp, f.weekday + '曜日（今日は' + f.weekdayToday + '曜日）')
      + card('今日から', f.days + '日後', f.weeks + '週と' + f.rest + '日 → 曜日は' + f.rest + 'つ先')
      + card(f.target.slice(0, 4) + '年は', f.leap ? 'うるう年' : '平年', '1年は' + f.yearLen + '日。その日は' + f.dayOfYear + '日目')
      + card('その日の月（近似）', '月齢 約' + f.moonAge.toFixed(1), f.moonName + '。光って見える広さ 約' + f.moonLit + '%');
    if (S.birth) h += card('あなたの年れい', f.age + 'さい', f.birthday ? '🎂 ちょうど、年れいが1つふえる日' : '誕生日がきたら1つふえる数え方') + card('生まれてから', f.livedDays.toLocaleString('ja-JP') + '日', '約' + fl(f.livedDays / 7).toLocaleString('ja-JP') + '週');
    else h += card('あなたの年れい', '—', '誕生日を入れると出ます');
    $('ryFacts').innerHTML = h;
    $('ryFactNote').textContent = (f.feb29 ? '今日は2月29日です。来年に2月29日はないので、2月28日を「来年の今日」にしています（設定）。' : '')
      + (f.days === 366 ? 'あいだに2月29日（うるう日）が入るので366日。曜日は2つ先に進みます。' : f.days === 365 ? '365日＝52週と1日。だから曜日は1つ先に進みます。' : '')
      + ' 今日の月齢は約' + f.moonAgeToday.toFixed(1) + '。月齢は平均の周期で数えた近似です。';
  }
  function renderFortune() {
    const fo = S.fo; let rows = '';
    for (const c of K.CATS) { const n = fo.stars[c[0]]; rows += '<div><span>' + c[1] + ' ' + c[2] + '</span><i>' + starStr(n) + '</i><small>' + n + '／5・' + K.STARW[n - 1] + '</small></div>'; }
    $('ryFo').innerHTML = '<div class="ry-fo"><div class="ry-rank"><span>総合運（あそび）</span><b>' + fo.rank + '</b><small>' + (S.birth ? 'あなたのおみくじ' : 'みんな共通のおみくじ') + '</small></div><div class="ry-rows">' + rows + '</div></div>'
      + '<div class="ry-lucky"><span><em style="background:' + fo.colorHex + '"></em>ラッキーカラー：' + fo.color + '</span><span>🎒 ラッキーアイテム：' + fo.item + '</span><span>🔢 ラッキーナンバー：' + fo.number + '</span></div>'
      + '<p class="ry-note">💬 ' + fo.word + '</p>';
  }
  function reveal() { S.revealed = true; renderFortune(); }
  function syncUi() { $('rySkip').style.display = S.phase === 'run' ? '' : 'none'; }
  function readInputs() {
    const tv = $('ryToday').value, bv = $('ryBirth').value, today = parse(tv), birth = bv ? parse(bv) : null;
    if (!today) return { err: '「今日の日付」を、正しく入れてください。' };
    if (bv && !birth) return { err: '誕生日を、正しく入れてください（消してもあそべます）。' };
    if (birth && jdn(birth.y, birth.m, birth.d) > jdn(today.y, today.m, today.d)) return { err: '誕生日は、「今日の日付」より前の日にしてください。' };
    return { today, birth };
  }
  function go(skip) {
    const r = readInputs(); if (r.err) { $('ryErr').textContent = r.err; return false; }
    $('ryErr').textContent = ''; compute(r.today, r.birth); S.f.moonAgeRaw0 = moonAge(r.today); S.f.moonAgeRaw1 = moonAge(parse(S.f.target));
    renderFacts(); FX.length = 0; S.revealed = false; S.burst = false; S.t = 0;
    if (skip || RM) { S.phase = 'done'; reveal(); burst(); }
    else { S.phase = 'run'; $('ryFo').innerHTML = '<p class="ry-wait">カレンダーをめくっています…</p>'; }
    syncUi(); draw(); expRun(false); wake(); return true;
  }
  function idle() {   // 入力が変わったら、計算の部分だけ出しなおす
    const r = readInputs(); if (r.err) { $('ryErr').textContent = r.err; return; }
    $('ryErr').textContent = ''; compute(r.today, r.birth); S.f.moonAgeRaw0 = moonAge(r.today); S.f.moonAgeRaw1 = moonAge(parse(S.f.target));
    S.phase = 'idle'; S.t = 0; S.revealed = false; FX.length = 0; renderFacts();
    $('ryFo').innerHTML = '<p class="ry-wait">「🔮 来年の今日をのぞく」をおすと、おみくじが開きます。</p>'; syncUi(); draw(); expRun(false);
  }
  $('ryGo').addEventListener('click', () => { if (go(false)) { try { $('ryWrap').scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'center' }); } catch (_) {} } });
  $('rySkip').addEventListener('click', () => { if (S.phase === 'run') { S.phase = 'done'; if (!S.revealed) reveal(); if (!S.burst) burst(); syncUi(); draw(); wake(); } });
  $('ryClear').addEventListener('click', () => { $('ryBirth').value = ''; idle(); });
  $('ryNow').addEventListener('click', () => { $('ryToday').value = iso(localToday()); idle(); });
  $('ryBirth').addEventListener('change', idle); $('ryToday').addEventListener('change', idle);

  // ---------- ③ 乱数の実験 ----------
  const EX = { n: 1000, seed: 1, arr: null, c: [0, 0, 0, 0, 0], q: 1, drops: [] };
  function experiment(n, seed, today) {
    n = Math.max(1, Math.min(K.EXPAN, n | 0)); const tg = iso(nextYear(today)), J0 = jdn(today.y, today.m, today.d), r = prng(fnv('exp|' + seed + '|' + tg)), arr = new Uint8Array(n), c = K.RANKS.map(() => 0);
    // 同じ誕生日の人は同じ結果になるので、誕生日がかさならないようにえらぶ（途中までのシャッフル）
    const idx = new Uint32Array(K.EXPAN); for (let i = 0; i < K.EXPAN; i++) idx[i] = i;
    for (let i = 0; i < n; i++) { const j = i + fl(r() * (K.EXPAN - i)), v = idx[j]; idx[j] = idx[i]; idx[i] = v; const k = rankOnly(keyOf(iso(fromJdn(J0 - 1 - v)), tg)); arr[i] = k; c[k]++; }
    return { arr, c };
  }
  const band = (n, p) => { const mu = n * p / 100, sd = Math.sqrt(n * p / 100 * (1 - p / 100)); return { mu, sd, lo: Math.max(0, Math.ceil(mu - 2 * sd)), hi: fl(mu + 2 * sd) }; };
  function expRun(animate) { if (!S.today) return; const e = experiment(EX.n, EX.seed, S.today); EX.arr = e.arr; EX.c = e.c; EX.q = animate && !RM ? 0 : 1; EX.drops.length = 0; expNote(); drawExp(); if (EX.q < 1) wake(); }
  function expStep(dt) { EX.q = Math.min(1, EX.q + dt / 1.5); const shown = fl(eout(EX.q) * EX.n); if (EX.q < 1) for (let i = 0; i < 3; i++) EX.drops.push({ k: EX.arr[Math.min(EX.n - 1, shown + i)], y: 0, v: 0.9 + Math.random() * 0.8 }); for (let i = EX.drops.length - 1; i >= 0; i--) { const d = EX.drops[i]; d.y += d.v * dt * 2.4; if (d.y > 1) EX.drops.splice(i, 1); } drawExp(); if (EX.q >= 1) { EX.drops.length = 0; drawExp(); } }
  function drawExp() {
    const c = $('ryExp'), [w, h, g] = fit(c), n = EX.n, shown = EX.q >= 1 ? n : fl(eout(EX.q) * n), cnt = K.RANKS.map(() => 0);
    if (EX.q >= 1) EX.c.forEach((v, i) => cnt[i] = v); else for (let i = 0; i < shown; i++) cnt[EX.arr[i]]++;
    const L = 12, R = 12, T = 30, B = 44, pw = w - L - R, ph = h - T - B, bw = pw / K.RANKS.length;
    let ymax = 1; K.RANKS.forEach((rk, i) => { const b = band(n, rk[1]); ymax = Math.max(ymax, b.mu + 2 * b.sd, EX.c[i]); }); ymax *= 1.2;
    const Y = v => T + ph * (1 - v / ymax), cols = ['#d4a017', '#e879a6', '#60a5fa', '#34d399', '#a78bfa'];
    g.clearRect(0, 0, w, h); g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = '#14181d'; g.font = '800 12.5px ' + FONT; g.fillText(n.toLocaleString('ja-JP') + '人が引いたら（いま ' + shown.toLocaleString('ja-JP') + '人）', w / 2, 14, w - 16);
    g.strokeStyle = '#cbd5e1'; g.lineWidth = 1; g.beginPath(); g.moveTo(L, T + ph); g.lineTo(w - R, T + ph); g.stroke();
    K.RANKS.forEach((rk, i) => {
      const x = L + bw * i + bw / 2, b = band(n, rk[1]), bx = bw * 0.56;
      g.fillStyle = 'rgba(109,91,208,.13)'; g.fillRect(x - bw * 0.44, Y(b.mu + 2 * b.sd), bw * 0.88, Y(Math.max(0, b.mu - 2 * b.sd)) - Y(b.mu + 2 * b.sd));
      const top = Y(cnt[i]); const bg = g.createLinearGradient(0, top, 0, T + ph); bg.addColorStop(0, cols[i]); bg.addColorStop(1, cols[i] + '99'); g.fillStyle = bg; rr(g, x - bx / 2, top, bx, Math.max(0.5, T + ph - top), Math.min(6, bx / 4)); g.fill();
      g.strokeStyle = '#3b2a8c'; g.setLineDash([4, 3]); g.lineWidth = 1.5; g.beginPath(); g.moveTo(x - bw * 0.44, Y(b.mu)); g.lineTo(x + bw * 0.44, Y(b.mu)); g.stroke(); g.setLineDash([]);
      g.fillStyle = '#14181d'; g.font = '800 ' + (bw < 60 ? 11.5 : 13) + 'px ' + FONT; g.fillText(cnt[i].toLocaleString('ja-JP') + '人', x, Math.min(top, Y(b.mu + 2 * b.sd)) - 9, bw - 2);
      g.font = '800 13px ' + FONT; g.fillText(rk[0], x, T + ph + 14); g.font = '700 11px ' + FONT; g.fillStyle = '#475569'; g.fillText('設定' + rk[1] + '%', x, T + ph + 31, bw - 2);
    });
    for (const d of EX.drops) { const x = L + bw * d.k + bw / 2; g.fillStyle = cols[d.k]; g.beginPath(); g.arc(x + Math.sin(d.y * 9 + d.v * 7) * bw * 0.12, T + ph * d.y * 0.9, 3, 0, TAU); g.fill(); }
  }
  function expNote() {
    const n = EX.n, p = K.RANKS[0][1], b = band(n, p), k = EX.c[0], inb = k >= b.lo && k <= b.hi;
    $('ryExpNote').textContent = n.toLocaleString('ja-JP') + '人のうち、大吉は ' + k.toLocaleString('ja-JP') + '人（' + (k / n * 100).toFixed(1) + '%）。設定の' + p + '%どおりなら ' + b.mu.toLocaleString('ja-JP') + '人。めやすのはんいは ' + b.lo.toLocaleString('ja-JP') + '〜' + b.hi.toLocaleString('ja-JP') + '人 → '
      + (inb ? '今回は、はんいの中でした。' : '今回は、はんいの外でした（20回に1回くらいは、外に出ます）。') + (n <= 10 ? ' 人数が少ないと、割合は大きくゆれます。' : n >= 10000 ? ' 人数が多いと、割合は設定に近づきます。' : '');
  }
  $('ryN').insertAdjacentHTML('beforeend', K.EXPN.map(n => '<button type="button" data-n="' + n + '">' + n.toLocaleString('ja-JP') + '人</button>').join(''));
  const chipSync = () => { for (const b of $('ryN').querySelectorAll('button')) { const on = +b.dataset.n === EX.n; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); } };
  $('ryN').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; EX.n = +b.dataset.n; chipSync(); expRun(true); });
  $('ryAgain').addEventListener('click', () => { EX.seed++; expRun(true); });

  // ---------- シェア ----------
  const shareText = () => '来年の今日（' + S.f.targetJp + '）は' + S.f.weekday + '曜日、今日から' + S.f.days + '日後。' + (S.revealed ? 'あそびのおみくじは「' + S.fo.rank + '」でした（乱数のお楽しみ）' : '') + '｜来年の今日の運勢占い';
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめ ----------
  const t0 = localToday(); $('ryToday').value = iso(t0); $('ryBirth').max = iso(t0);
  chipSync(); idle();
  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { draw(); drawExp(); }, 120); });
  wake();

  // ---------- テスト用 ----------
  window.__t = {
    K, jdn, fromJdn: J => iso(fromJdn(J)), isLeap,
    weekday(s) { const o = parse(s); return o ? WD[wdOf(o)] : null; },
    moonAge(s) { const o = parse(s); return o ? +moonAge(o).toFixed(3) : null; },
    nextYear(s) { const o = parse(s); return o ? iso(nextYear(o)) : null; },
    // 例: __t.fortune({birth:'2015-04-01', today:'2026-12-17'})
    fortune(opt) { opt = opt || {}; const today = parse(opt.today) || localToday(), birth = opt.birth ? parse(opt.birth) : null, f = facts(today, birth); return Object.assign({}, f, draw1(keyOf(birth ? iso(birth) : '', f.target))); },
    experiment(n, seed, today) { n = Math.max(1, Math.min(K.EXPAN, (n || 1000) | 0)); const e = experiment(n, seed || 1, parse(today) || S.today); return { n, counts: e.c, ranks: K.RANKS.map(r => r[0]), band: K.RANKS.map(r => { const b = band(n, r[1]); return [b.lo, b.hi]; }) }; },
    run(opt) { opt = opt || {}; $('ryToday').value = opt.today || iso(localToday()); $('ryBirth').value = opt.birth || ''; return go(opt.skip !== false) ? this.s : $('ryErr').textContent; },
    frames(n, dt) { for (let i = 0; i < (n || 1); i++) update(dt || 1 / 60); draw(); return this.s; },
    get s() { return { phase: S.phase, t: +S.t.toFixed(2), revealed: S.revealed, today: S.f.today, target: S.f.target, weekday: S.f.weekday, days: S.f.days, rank: S.fo.rank, pages: S.pages.map(iso), exp: { n: EX.n, seed: EX.seed, counts: EX.c.slice(), q: EX.q }, fx: FX.length, shoot: shoot.length, reducedMotion: RM, running: !!raf, err: $('ryErr').textContent, share: shareText(), factNote: $('ryFactNote').textContent, expNote: $('ryExpNote').textContent }; },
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
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a_}</dd>" for q, a_ in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    js = JS.replace("__CONST__", json.dumps(K, ensure_ascii=False))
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
    <p class="lead">{esc(LEAD)}</p>
    <p class="ry-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  曜日の式：1900〜2100年の{CHECK_DAYS:,}日でカレンダーと一致")
    print(f"  月齢の式：2027年の朔13回とのずれ 最大{MOON_MAX:.1f}時間")
    t = dt.date(2026, 12, 17); n = dt.date(2027, 12, 17)
    print(f"  例：{t} ({WD[t.weekday()]}) → {n} ({WD[n.weekday()]})・{(n - t).days}日後・月齢 約{moon_age(2027, 12, 17):.1f}")
