# -*- coding: utf-8 -*-
"""学校の時間とお金シミュレーター（2026-12-09・リクエスト「学校」／ジャンル：お金・時間）
   sims/gakkou-jikan-okane/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_gakkou_jikan_okane.py
   ① 学年・公立/私立・1日に学校にいる時間をえらぶ ② 小1→高3の12年の道をキャラクターが歩き、時間の積み木とコインが積み上がる
   ③ 授業の時間の積み木（1こ＝100時間） ④ 授業1コマぶんのコインが落ちる（国・自治体のお金＋おうちのお金）。
   sims/gakuhi（大学までの教育費の総額）・sims/jugyou-jisuu（先生向けの年間授業時数チェック）とは別もの。
   えらんだ内容はブラウザの中だけで使い、保存も送信もしない。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "gakkou-jikan-okane"
NAME = "学校の時間とお金シミュレーター"
CAT = "お金・時間"
TITLE = "学校の時間とお金シミュレーター｜小1〜高3の授業は全部で何時間？授業1コマはいくら？｜シミュラボ"
DESC = ("いまの学年をえらぶと、小学1年から高校3年までの12年間に学校ですごす授業の時間（これまで・のこり）、学校に行く日数、給食の回数、"
        "そして学校に使われているお金（おうちが出すお金と、国や自治体が出すお金）がわかるシミュレーター。"
        "キャラクターが12年の道を歩き、時間の積み木とコインが積み上がります。授業1コマあたりの金額も計算。文部科学省などの統計を使っています。")
OG_T = "学校ですごす時間は\n全部で何時間？"
OG_D = "小1から高3までの授業は約9,500時間。授業1コマには、いくらのお金が使われている？12年の道を歩きながら、時間とお金が積み上がります。"
H1 = "学校の時間とお金シミュレーター"
LEAD = ("小学1年生から高校3年生までの12年間。授業はぜんぶで何時間あるでしょう？ 学校には、どのくらいのお金が使われているでしょう？"
        "学年をえらぶと、キャラクターが12年の道を歩きながら、時間の積み木とコインを積み上げていきます。")
NOTE = ("💌 このシミュレーターは、リクエスト「学校」から作りました。"
        "授業の時間は国の決まり（標準授業時数）、お金は文部科学省の調査の数字です。えらんだ学年などは、このページ（ブラウザ）の中だけで使い、保存も送信もしません。")

# ---------- データ（JS と同じ表。出どころは「参考にした資料」。すべて 2026-12-09 に原典を開いて確認） ----------
LAB = ["小1", "小2", "小3", "小4", "小5", "小6", "中1", "中2", "中3", "高1", "高2", "高3"]
# 授業時数（単位時間＝コマ）。小・中：学校教育法施行規則 別表第一・別表第二の「総授業時数」（標準）。1単位時間は小45分・中50分（同表の備考）。
#   高：高等学校学習指導要領（平成30年告示）総則「全日制の課程における週当たりの授業時数は30単位時間を標準」「年間35週行うことを標準」→ 30×35＝1,050。1単位時間50分。
UNITS = [850, 910, 980, 1015, 1015, 1015, 1015, 1015, 1015, 1050, 1050, 1050]
MINS = [45] * 6 + [50] * 6
GRAD_CREDITS, UNITS_PER_CREDIT = 74, 35   # 高校の卒業に必要な単位（施行規則 第96条）と、1単位＝35単位時間（学習指導要領）
# 学校に行く日数（年間の総授業日数）：文部科学省「令和7年度 公立小・中学校等における教育課程の編成・実施状況調査【概要】」
#   令和6年度実績の全学校平均 小5 202.4日・中2 203.0日。ほかの学年もこの値を使う。高校は全国平均の調査を確かめていないので、中2と同じ値を「めやす」として使う。
DAYS = [202.4] * 6 + [203.0] * 6
# 給食の回数：文部科学省「令和7年度 学校給食実施状況等調査」（令和7年5月1日現在）公立 小学校 191回・中学校 187回（年間）。高校は 0。
LUNCH = [191] * 6 + [187] * 3 + [0] * 3
# おうちが出しているお金：文部科学省「令和5年度 子供の学習費調査」学年別の年額（円）。令和8年1月16日の訂正後の統計表（別添2）の値。
#   tot＝学習費総額、sch＝学校教育費、lun＝学校給食費、out＝学校外活動費（塾・習いごとなど）。高校は全日制。
FAM = {
    "pub": dict(
        tot=[395394, 297710, 318916, 359778, 392755, 432708, 545239, 473569, 607325, 700240, 580958, 503697],
        sch=[142349, 49973, 51967, 53389, 60729, 90254, 227889, 98284, 126903, 505049, 355197, 184497],
        lun=[36195, 35818, 35956, 35115, 36488, 35109, 39035, 33694, 34326, 0, 0, 0],
        out=[216850, 211919, 230993, 271274, 295538, 307345, 278315, 341591, 446096, 195191, 225761, 319200]),
    "pri": dict(
        tot=[2165693, 1493663, 1548734, 1638939, 1736557, 1874114, 1869839, 1281980, 1519770, 1392712, 1150924, 977725],
        sch=[1454628, 827411, 886319, 891111, 880733, 932449, 1488776, 910379, 971659, 1099413, 769651, 609865],
        lun=[57092, 55481, 53938, 55633, 48975, 50256, 9507, 9545, 8885, 0, 0, 0],
        out=[653973, 610771, 608477, 692195, 806849, 891409, 371556, 362056, 539226, 293299, 381273, 367860]),
}
# 国や自治体が出しているお金：文部科学省「令和6年度 地方教育費調査（令和5会計年度）」確定値 第3表「教育分野別在学者・国民一人当たり経費（年額）」
#   公立学校の在学者1人あたり学校教育費（教育費総額。円未満を四捨五入）小学校 1,031,997円・中学校 1,154,598円・高等学校（全日制課程）1,264,621円。
PUB = [1031997] * 6 + [1154598] * 3 + [1264621] * 3
# 平均寿命：厚生労働省「令和7年簡易生命表」男 81.35年・女 87.33年。
LIFE_M, LIFE_F = 81.35, 87.33
HPD0 = 7.0          # 1日に学校にいる時間の初期値（めやす。統計の数字ではない。例：朝8時半に着いて15時半に出ると7時間）
YH = 365.25 * 24    # 1年の時間数（1年を365.25日として）

# ---------- 検算（原典の合計と合うか） ----------
assert sum(UNITS[:6]) == 5785 and sum(UNITS[6:9]) == 3045 and sum(UNITS[9:]) == 3150
SUM3 = {("pub", 0): 2197261, ("pri", 0): 10457700, ("pub", 1): 1626133, ("pri", 1): 4671589, ("pub", 2): 1784895, ("pri", 2): 3521361}  # 訂正後の表3（学年別の合計）
SPAN = [(0, 6), (6, 9), (9, 12)]
for (_t, _s), _v in SUM3.items():
    _a, _b = SPAN[_s]
    assert sum(FAM[_t]["tot"][_a:_b]) == _v, (_t, _s)
for _t in FAM:
    for _i in range(12):
        assert FAM[_t]["sch"][_i] + FAM[_t]["lun"][_i] + FAM[_t]["out"][_i] == FAM[_t]["tot"][_i], (_t, _i)


def stage(i): return "e" if i < 6 else "j" if i < 9 else "h"


def calc(grade=5, month_index=0, types=None, hpd=HPD0):
    """grade 1〜12（小1〜高3）、month_index 0〜11（4月＝0…3月＝11）、types {'e','j','h'} → 'pub' / 'pri'。JS の calc と同じ式。"""
    ty = dict(e="pub", j="pub", h="pub"); ty.update(types or {})
    prog = grade - 1 + month_index / 12
    r = dict(unitsTotal=0, unitsDone=0.0, hoursTotal=0.0, hoursDone=0.0, daysTotal=0.0, daysDone=0.0, lunchTotal=0, lunchDone=0.0,
             costFamily=0, costFamilySchool=0, costFamilyOut=0, costPublic=0, publicYears=0, rows=[])
    for i in range(12):
        t = ty[stage(i)]; F = FAM[t]; u = UNITS[i]; h = u * MINS[i] / 60; f = min(1.0, max(0.0, prog - i))
        sch = F["sch"][i] + F["lun"][i]; p = PUB[i] if t == "pub" else None; lun = LUNCH[i] if t == "pub" else 0
        r["rows"].append(dict(units=u, hours=h, family=F["tot"][i], familySchool=sch, familyOut=F["out"][i], pub=p,
                              perUnit=((p or 0) + sch) / u, perDay=((p or 0) + sch) / DAYS[i]))
        r["unitsTotal"] += u; r["unitsDone"] += u * f; r["hoursTotal"] += h; r["hoursDone"] += h * f
        r["daysTotal"] += DAYS[i]; r["daysDone"] += DAYS[i] * f; r["lunchTotal"] += lun; r["lunchDone"] += lun * f
        r["costFamily"] += F["tot"][i]; r["costFamilySchool"] += sch; r["costFamilyOut"] += F["out"][i]
        if p: r["costPublic"] += p; r["publicYears"] += 1
    cur = r["rows"][grade - 1]
    r.update(hoursLeft=r["hoursTotal"] - r["hoursDone"], inSchoolTotal=r["daysTotal"] * hpd, perHour=cur["perUnit"], perDay=cur["perDay"],
             perClockHour=cur["perUnit"] * 60 / MINS[grade - 1])
    return r


def nf(v, dg=0):
    s = f"{v:,.{dg}f}"
    if dg and "." in s: s = s.rstrip("0").rstrip(".")
    return s


def man(v): return f"{nf(round(v / 1e4))}万"


A = calc(5, 0)                                      # ぜんぶ公立
B = calc(5, 0, dict(e="pri", j="pri", h="pri"))     # ぜんぶ私立
HT, UT = A["hoursTotal"], A["unitsTotal"]
H_E, H_J, H_H = (sum(UNITS[a:b][k] * MINS[a:b][k] / 60 for k in range(b - a)) for a, b in SPAN)
IN_SCHOOL = A["inSchoolTotal"]
H18 = 18 * YH
PU = [r["perUnit"] for r in A["rows"]]
PU_MIN, PU_MAX = min(PU), max(PU)
EX = calc(5, 0)   # 小5の4月（説明の例）


def grade_table():
    rows = ""
    for i in range(12):
        a, b = A["rows"][i], B["rows"][i]
        rows += (f"<tr><td><b>{LAB[i]}</b></td><td>{nf(UNITS[i])}コマ（{MINS[i]}分）</td><td>{nf(a['hours'], 2)}時間</td>"
                 f"<td>{nf(a['familySchool'])}円</td><td>{nf(b['familySchool'])}円</td><td>{nf(PUB[i])}円</td><td>約{nf(a['perUnit'])}円</td></tr>")
    return ('<details class="gk-det"><summary>学年べつの表を開く（授業の時間・お金）</summary><div class="tbl-scroll gk-tbl"><table><thead><tr><th>学年</th><th>1年の授業</th><th>時間になおすと</th>'
            '<th>おうち（公立）</th><th>おうち（私立）</th><th>国・自治体（公立）</th><th>公立の1コマあたり</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>'
            '<p class="gk-small">「おうち」は学校教育費＋学校給食費（塾や習いごとはふくまない）。「公立の1コマあたり」＝（国・自治体＋おうち（公立））÷ 1年の授業のコマ数。</p></details>')


def family_table():
    def row(n, t, a, b):
        F = FAM[t]
        return (f"<tr><td><b>{n}</b></td><td>{nf(sum(F['tot'][a:b]))}円</td><td>{nf(sum(F['sch'][a:b]))}円</td>"
                f"<td>{nf(sum(F['lun'][a:b])) + '円' if sum(F['lun'][a:b]) else '—'}</td><td>{nf(sum(F['out'][a:b]))}円</td></tr>")
    rows = "".join(row(n, t, a, b) for n, t, (a, b) in (("公立小学校（6年間）", "pub", SPAN[0]), ("私立小学校（6年間）", "pri", SPAN[0]), ("公立中学校（3年間）", "pub", SPAN[1]),
                                                       ("私立中学校（3年間）", "pri", SPAN[1]), ("公立高校（3年間）", "pub", SPAN[2]), ("私立高校（3年間）", "pri", SPAN[2])))
    return ('<div class="tbl-scroll"><table><thead><tr><th>学校</th><th>合計（学習費総額）</th><th>学校教育費</th><th>学校給食費</th><th>学校外活動費（塾・習いごとなど）</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


FAQ = [
    ("小学校から高校までの授業は、ぜんぶで何時間ですか？",
     f"国の決まり（標準授業時数）で数えると、小学校6年間が{nf(sum(UNITS[:6]))}コマ、中学校3年間が{nf(sum(UNITS[6:9]))}コマ、高校3年間（全日制のめやす）が{nf(sum(UNITS[9:]))}コマで、合わせて{nf(UT)}コマです。"
     f"1コマは小学校45分、中学校・高校50分なので、時間になおすと約{nf(HT)}時間になります。行事や休み時間、放課後の活動は入っていません。"),
    ("小学校6年間の授業は何時間ですか？",
     f"標準授業時数は、1年生850、2年生910、3年生980、4〜6年生が1,015コマで、6年間の合計は{nf(sum(UNITS[:6]))}コマです。1コマ45分なので、約{nf(H_E)}時間です。"),
    ("中学校3年間の授業は何時間ですか？",
     f"標準授業時数は各学年1,015コマで、3年間の合計は{nf(sum(UNITS[6:9]))}コマです。1コマ50分なので、約{nf(H_J)}時間です。"),
    ("授業1コマには、いくらのお金が使われていますか？",
     f"公立の学校で計算すると、国や自治体が出しているお金と、おうちが学校に出しているお金（学校教育費と給食費）を合わせて、1コマあたり約{nf(PU_MIN)}円〜約{nf(PU_MAX)}円です（学年によってちがいます）。"
     f"たとえば小学5年生は、（{nf(PUB[4])}円＋{nf(A['rows'][4]['familySchool'])}円）÷ 1,015コマ ＝ 約{nf(PU[4])}円です。先生の給料、校舎、電気や水道、教材などをぜんぶふくんだ数字です。"),
    ("公立の学校には、1人あたりいくらの税金が使われていますか？",
     f"文部科学省の地方教育費調査（令和5会計年度）では、公立学校の子ども1人あたりの学校教育費は、1年で小学校{nf(PUB[0])}円、中学校{nf(PUB[6])}円、高校（全日制）{nf(PUB[9])}円です。"
     f"小1から高3まで12年間公立に通うと、合計で約{man(A['costPublic'])}円になります。"),
    ("教科書は、なぜ無料なのですか？",
     "小学校と中学校（義務教育）の教科書は、国が買って、子どもに無料でわたす決まりになっています（義務教育諸学校の教科用図書の無償措置に関する法律）。国立・公立・私立のどの学校でも同じです。高校の教科書は、おうちが買います。"),
    ("給食は、小学校から中学校までで何回食べますか？",
     f"文部科学省の調査（令和7年5月1日現在）では、公立学校の給食は1年に小学校191回、中学校187回です。小学校6年間と中学校3年間で、191×6＋187×3＝{nf(A['lunchTotal'])}回になります。給食のない学校や、回数のちがう学校もあります。"),
    ("えらんだ学年などは、どこかに送られますか？",
     "送られません。学年や公立・私立のえらび方は、このページを開いているブラウザの中だけで計算に使います。保存もしないので、ページを閉じると消えます。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "授業の時間は国の決まりの「標準」の数字で、じっさいの学校では少し多いことがふつうです。お金は全国の平均です。学校や地域、おうちによって大きくちがいます。「だいたいこのくらい」というめやすとして見てください。"),
]
REL = [("gakuhi", "🎓", "学費総額シミュレーター"), ("jugyou-jisuu", "🏫", "年間授業時数シミュレーター"),
       ("jinsei-calendar", "🗓️", "人生カレンダーシミュレーター"), ("kid-gakushu-jikan", "📚", "家庭学習時間の目安シミュレーター")]

QUIZ = [
    ("問1　小学1年生と小学6年生、1年の授業のコマ数が多いのはどっち？ 何コマちがう？",
     f"<b>6年生</b>。1年生は850コマ、6年生は1,015コマで、165コマちがいます。"),
    ("問2　小学校（1コマ45分）の1,015コマと、中学校（1コマ50分）の1,015コマ。時間になおすと、どちらが何時間長い？",
     f"<b>中学校が約{nf(1015 * 5 / 60, 1)}時間長い</b>。小学校は1,015×45÷60＝{nf(1015 * .75, 2)}時間、中学校は1,015×50÷60＝約{nf(1015 * 50 / 60, 1)}時間です。"),
    (f"問3　18さいの誕生日までの時間（18年）のうち、授業の時間（約{nf(HT)}時間）は何%くらい？",
     f"<b>約{HT / H18 * 100:.1f}%</b>。18年は、18×365.25×24＝{nf(H18)}時間です。"),
    ("問4　公立の小学校で、国や自治体が1人に1年で出しているお金（約103万円）を、学校に行く日数（約202日）でわると、1日あたりいくら？",
     f"<b>約{nf(PUB[0] / DAYS[0])}円</b>。{nf(PUB[0])}円 ÷ {DAYS[0]}日で計算します。"),
]

ARTICLE = f"""
<h2>このシミュレーターでわかること</h2>
<ul>
<li><b>時間</b>：小学1年から高校3年までの12年間の授業が、ぜんぶで何コマ・何時間か。いまの学年までに終わった時間と、のこりの時間。</li>
<li><b>日数と給食</b>：学校に行く日数のめやすと、給食を食べる回数のめやす。</li>
<li><b>お金</b>：おうちが出しているお金と、国や自治体が出しているお金。授業1コマあたり・1日あたりになおした金額。</li>
<li><b>人生の中での大きさ</b>：18さいまでの時間や、人生ぜんたいの時間のうち、学校の時間が何%か。</li>
</ul>
<p>このページは、子どもが自分で「いま何年生で、これまで・これからどのくらい学校ですごすのか」をたしかめるためのものです。大学までの教育費を計画したい人は「学費総額シミュレーター」、先生が年間の授業時数をたしかめたいときは「年間授業時数シミュレーター」が向いています。</p>

<h2>授業の時間は、国の決まりで数える</h2>
<p>小学校と中学校は、1年に何コマ授業をするかの「標準」が、国の決まり（学校教育法施行規則）で学年ごとに決まっています。これを<b>標準授業時数</b>といいます。1コマ（1単位時間）は、小学校が45分、中学校が50分です。</p>
<ul>
<li>小学校：1年 850、2年 910、3年 980、4〜6年 1,015コマ → 6年間で <b>{nf(sum(UNITS[:6]))}コマ</b>（約{nf(H_E)}時間）</li>
<li>中学校：各学年 1,015コマ → 3年間で <b>{nf(sum(UNITS[6:9]))}コマ</b>（約{nf(H_J)}時間）</li>
<li>高校（全日制）：1週間に30コマ・1年に35週が標準 → 1年 1,050コマ、3年間で <b>{nf(sum(UNITS[9:]))}コマ</b>（{nf(H_H)}時間）。1コマは50分</li>
</ul>
<p>合わせると <b>{nf(UT)}コマ、約{nf(HT)}時間</b>です。高校は、卒業するのに{GRAD_CREDITS}単位以上が必要で、1単位は35コマの授業です（{GRAD_CREDITS}×35＝{nf(GRAD_CREDITS * UNITS_PER_CREDIT)}コマ以上）。このページでは、高校は「1週間30コマ×35週」のほうで数えています。</p>
<p>コマ数にふくまれるのは、教科の授業・道徳・総合的な学習の時間・学級活動です。運動会などの行事、休み時間、給食、そうじ、部活動はふくまれません。</p>
{grade_table()}

<h2>学校に行く日数と、給食の回数</h2>
<p>文部科学省の調査では、公立学校で授業のある日（総授業日数）は、令和6年度の全国平均で小学5年生が{DAYS[0]}日、中学2年生が{DAYS[6]}日でした。1年365日のうち、半分より少し多いくらいです。このページでは、小学校は{DAYS[0]}日、中学校は{DAYS[6]}日をどの学年にも使い、12年間で約{nf(A['daysTotal'])}日としています（高校は全国平均の数字を確かめていないので、中学校と同じ{DAYS[9]}日をめやすにしています）。</p>
<p>給食は、公立の小学校が1年に191回、中学校が187回（令和7年5月1日現在）。9年間で <b>{nf(A['lunchTotal'])}回</b>です。</p>
<p>「1日に学校にいる時間」は、自分で変えられます。はじめは{nf(HPD0, 1)}時間にしてあります（朝8時半に着いて、15時半に出ると7時間。統計ではなく、めやすです）。{nf(HPD0, 1)}時間なら、12年間に学校にいる時間は約{nf(IN_SCHOOL)}時間です。</p>

<h2>学校のお金には、2つのさいふがある</h2>
<p>学校に使われるお金は、大きく分けて2つあります。</p>
<ul>
<li><b>① おうちのさいふ</b>：文部科学省「子供の学習費調査」（令和5年度）でわかります。学校に払うお金や学用品・制服など（学校教育費）、給食費、そして塾や習いごとなど学校の外の活動のお金（学校外活動費）です。</li>
<li><b>② みんなのさいふ（国・都道府県・市町村）</b>：文部科学省「地方教育費調査」（令和5会計年度）でわかります。先生の給料、校舎を建てたり直したりするお金、電気・水道、教材や図書などです。もとは、みんなが納めた税金などです。</li>
</ul>
<p>公立学校の子ども1人あたり、②は1年で小学校<b>{nf(PUB[0])}円</b>、中学校<b>{nf(PUB[6])}円</b>、高校（全日制）<b>{nf(PUB[9])}円</b>。12年間公立なら、合計で約<b>{man(A['costPublic'])}円</b>です。</p>
<p>①のおうちのお金は、次のとおりです（学年ごとの平均の合計）。</p>
{family_table()}
<p>12年間ぜんぶ公立なら、おうちのお金は合計で約{man(A['costFamily'])}円（うち学校教育費と給食費が約{man(A['costFamilySchool'])}円、塾や習いごとなどが約{man(A['costFamilyOut'])}円）。ぜんぶ私立なら約{man(B['costFamily'])}円です。</p>
<p>私立の学校にも、国や都道府県からお金（補助金）が出ています。ただ、このページで使った調査は公立学校だけを調べたものなので、私立をえらんだときの「国・自治体のお金」は「—」にしています。</p>

<h2>授業1コマは、いくら？</h2>
<p>このページでは、「（国・自治体のお金 ＋ おうちが学校に出すお金）÷ 1年の授業のコマ数」で、授業1コマあたりの金額を出しています。おうちのお金は、学校教育費と給食費だけを入れ、塾や習いごとは入れていません。</p>
<ul>
<li>例：公立の小学5年生 … （{nf(PUB[4])}円 ＋ {nf(A['rows'][4]['familySchool'])}円）÷ 1,015コマ ＝ <b>約{nf(PU[4])}円</b></li>
<li>公立の学年べつでは、約{nf(PU_MIN)}円〜約{nf(PU_MAX)}円</li>
<li>1日あたり（小学5年生）… （{nf(PUB[4])}円 ＋ {nf(A['rows'][4]['familySchool'])}円）÷ {DAYS[4]}日 ＝ 約{nf(A['rows'][4]['perDay'])}円</li>
</ul>
<p>教室でふつうに受けている1コマの授業に、千円さつ1まい分より多いお金が使われている計算です。授業のお金には、行事や給食、休み時間のための分もまざっています。「1コマの値段」ではなく、1年分のお金をコマ数でわった、わり算のめやすです。</p>

<h2>教科書は、なぜ無料？</h2>
<p>小学校と中学校の教科書は、お店で買わずに学校でもらいます。これは、国が教科書を買って、子どもに無料でわたす決まり（義務教育諸学校の教科用図書の無償措置に関する法律）があるからです。国立・公立・私立のどの小学校・中学校でも同じです。高校の教科書は、おうちが買います。</p>

<h2>人生の中の、学校の時間</h2>
<p>授業の約{nf(HT)}時間は、長いようで、くらべ方によっては意外と小さく見えます。</p>
<ul>
<li>18さいの誕生日までの時間（18年＝{nf(H18)}時間）のうち、授業は約<b>{HT / H18 * 100:.1f}%</b>。学校にいる時間（1日{nf(HPD0, 1)}時間のとき）でも約{IN_SCHOOL / H18 * 100:.1f}%です。</li>
<li>人生ぜんたい（平均寿命：男{LIFE_M}年、女{LIFE_F}年）のうち、授業は約<b>{HT / (LIFE_M * YH) * 100:.1f}%</b>（男）〜約{HT / (LIFE_F * YH) * 100:.1f}%（女）です。</li>
</ul>
<p>ねている時間や、家ですごす時間、休みの日のほうが、ずっと長いのです。</p>

<h2>たしかめクイズ</h2>
<div class="gk-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>授業のコマ数は、国の決まりの<b>標準</b>の数字です。じっさいの学校は、標準より少し多く授業をしていることがふつうです。行事、欠席、学級閉鎖、学校ごとのちがいは入っていません。</li>
<li>高校は、全日制に進んで3年で卒業する場合です。「1週間30コマ×35週」という標準で数えています。高校に進まない人、定時制・通信制の人、高等専門学校の人は、数字が変わります。</li>
<li>「これまで」の時間は、4月から3月までを12か月に分けて、「いまの月のはじめ」までを月の数でわり算しています。夏休みなどは考えていません。</li>
<li>学校に行く日数は、小学5年生と中学2年生の全国平均を、ほかの学年にも使っています。高校は、中学校と同じ値をめやすとして使っています。</li>
<li>給食の回数は、公立学校の平均です。給食のない学校もあります。私立をえらんだ学校の分は数えていません。</li>
<li>お金は、どれも全国の平均です。おうちのお金は令和5年度、国・自治体のお金は令和5会計年度の数字で、12年間ずっとその金額だとして足しています。物の値段が上がることは考えていません。</li>
<li>国・自治体のお金には、校舎を建てるお金や、そのための借金を返すお金もふくまれます。子どもの数が少ない学校ほど、1人あたりは大きくなります。</li>
<li>公立高校の授業料など、ごく一部は「おうちのお金」と「国・自治体のお金」の両方に入っています。合わせた金額は、その分だけ少し多めです。</li>
<li>キャラクターの絵や、せいふく・ランドセルは、イメージです。積み木は1こ＝授業100時間、道のコインは1まい＝20万円、④のコインは1まい＝100円で、はんぱは小さくかいています。</li>
</ul>
"""

REFS = [
    "学校教育法施行規則（昭和22年文部省令第11号）別表第一・別表第二、第51条・第73条・第96条　e-Gov法令検索 https://laws.e-gov.go.jp/law/322M40000080011 "
    "（総授業時数：小学校 850・910・980・1,015・1,015・1,015＝6年間5,785、中学校 各学年1,015＝3年間3,045。1単位時間は小学校45分・中学校50分。高校の卒業は74単位以上）",
    "文部科学省「高等学校学習指導要領（平成30年告示）」第1章 総則 https://www.mext.go.jp/content/20230120-mxt_kyoiku02-100002604_03.pdf "
    "（1単位時間を50分とし、35単位時間の授業を1単位とする。全日制の授業は年間35週、週当たり30単位時間が標準）",
    "文部科学省「令和7年度 公立小・中学校等における教育課程の編成・実施状況調査【概要】」（令和8年2月2日 教育課程企画特別部会 参考資料3-1） https://www.mext.go.jp/content/20260202-mxt-kyoiku-000047088_12.pdf "
    "（総授業日数：令和6年度実績の全学校平均 小学5年 202.4日、中学2年 203.0日）",
    "文部科学省「令和7年度 学校給食実施状況等調査の結果」（令和8年7月31日。令和7年5月1日現在） https://www.mext.go.jp/content/20261202-mxt_chousa01-000053584_04.pdf "
    "（公立の給食回数：小学校 191回、中学校 187回）",
    "文部科学省「『子供の学習費調査』結果の訂正について」（令和8年1月16日）別添2 令和5年度調査 訂正後の統計表 https://www.mext.go.jp/content/20260116-mxt_chousa01-000046779_01.pdf "
    "／政府統計の総合窓口 e-Stat「子供の学習費調査」 https://www.e-stat.go.jp/statistics/00400201 "
    f"（令和5年度の学年別の学習費総額・学校教育費・学校給食費・学校外活動費。訂正後の年額の平均：公立小 366,599円、私立小 1,741,516円、公立中 542,450円、私立中 1,560,359円、公立高（全日制）596,954円、私立高（全日制）1,179,261円。"
    f"学年別の合計：公立小 {nf(SUM3[('pub', 0)])}円、公立中 {nf(SUM3[('pub', 1)])}円、公立高 {nf(SUM3[('pub', 2)])}円）",
    "文部科学省「令和6年度 地方教育費調査（令和5会計年度）の確定値について」（令和8年1月30日） https://www.mext.go.jp/b_menu/toukei/001/005/2024.htm "
    "／e-Stat「地方教育費調査」第3表 教育分野別在学者・国民一人当たり経費（年額） https://www.e-stat.go.jp/statistics/00400202 "
    "（公立学校の在学者1人当たり学校教育費：小学校 1,031,997円、中学校 1,154,598円、高等学校（全日制課程）1,264,621円。円未満は四捨五入）",
    "厚生労働省「令和7年簡易生命表の概況」（令和8年7月24日） https://www.mhlw.go.jp/toukei/saikin/hw/life/life25/index.html （平均寿命：男 81.35年、女 87.33年）",
    "義務教育諸学校の教科用図書の無償措置に関する法律（昭和38年法律第182号）第3条・第5条　e-Gov法令検索 https://laws.e-gov.go.jp/law/338AC0000000182 （国が教科書を買い、学校を通じて児童・生徒に無償でわたす）",
    "「1日に学校にいる時間」のはじめの値（7時間）と、高校の登校日数（203.0日）は、統計で確かめた数字ではなく、めやすです。上の資料は、2026年12月9日に開いて確かめました。",
]

STAGE = r"""
<style>
.panel h2.gk-h{margin:28px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.gk-h:first-of-type{margin-top:4px}
.gk-in{display:grid;grid-template-columns:1fr 1fr;gap:10px 12px;align-items:end}
.gk-in .field{margin:0}
.gk-in .field label{margin-bottom:4px}
.gk-in .field select{padding:10px 8px}
.gk-types{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:10px}
.gk-types>div{background:#f8fafc;border:1px solid var(--line);border-radius:12px;padding:8px}
.gk-types .lab{display:block;font-size:12.5px;font-weight:800;color:var(--ink-2);margin-bottom:6px}
.gk-seg{display:flex;gap:6px}
.gk-seg button,.gk-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:7px 10px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:38px}
.gk-seg button{flex:1;min-width:0}
.gk-seg button.on,.gk-chips button.on{background:#fff7ed;border-color:#ea580c;color:#c2410c}
.gk-sl{display:flex;align-items:center;gap:10px;background:#fff;border:1px solid var(--line);border-radius:14px;padding:8px 12px;margin:10px 0 0}
.gk-sl label{font-size:12.5px;font-weight:800;color:var(--ink-2);flex:0 0 auto;max-width:44%}
.gk-sl input[type=range]{flex:1;min-width:0;accent-color:#ea580c;height:36px;margin:0}
.gk-sl b{font-weight:900;font-size:18px;color:#c2410c;white-space:nowrap;font-variant-numeric:tabular-nums;min-width:74px;text-align:right}
.gk-priv{font-size:12.5px;color:#166534;background:#f0fdf4;border-radius:10px;padding:8px 12px;margin:8px 0 0;line-height:1.6;font-weight:700}
.gk-stage{position:relative;border-radius:14px;overflow:hidden;border:1px solid #bae6fd;background:#e0f2fe}
.gk-cv{display:block;width:100%;border-radius:14px;touch-action:pan-y}
#gkRoad{aspect-ratio:16/9;border-radius:0}
#gkBlocks{aspect-ratio:16/8;background:#f8fafc;border:1px solid var(--line)}
#gkCoin{aspect-ratio:16/8;background:#fffbeb;border:1px solid #fde68a}
.gk-toast{position:absolute;left:50%;bottom:14%;transform:translate(-50%,12px) scale(.94);opacity:0;transition:opacity .35s,transform .45s cubic-bezier(.2,1.4,.4,1);background:rgba(255,251,235,.97);color:#78350f;font-weight:800;padding:8px 16px;border-radius:999px;pointer-events:none;font-size:14px;max-width:92%;text-align:center;box-shadow:0 8px 24px rgba(0,0,0,.25);white-space:nowrap}
.gk-toast.show{opacity:1;transform:translate(-50%,0) scale(1)}
.gk-chips{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 0;align-items:center}
.gk-chips .lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px}
.gk-cards{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.gk-cards.gk-c3{grid-template-columns:repeat(3,minmax(0,1fr))}
.gk-cards.gk-big{grid-template-columns:repeat(2,minmax(0,1fr))}
.gk-cards div{background:#eff6ff;border-radius:12px;padding:9px 8px;text-align:center;min-width:0}
.gk-cards span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700;line-height:1.4}
.gk-cards b{display:block;font-size:17px;color:#1e3a8a;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.gk-cards small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.gk-cards.gk-money div{background:#fffbeb}
.gk-cards.gk-money b{color:#92400e}
.gk-cards.gk-big div{padding:12px 8px}
.gk-cards.gk-big b{font-size:24px}
.gk-cards div.gk-fam{background:#fdf2f8}
.gk-cards div.gk-fam b{color:#9d174d}
.gk-note{font-size:13.5px;color:var(--ink);background:#eff6ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7}
.gk-note.gk-y{background:#fffbeb}
.gk-bars{margin:12px 0 0;display:grid;gap:8px}
.gk-bar{background:#fff;border:1px solid var(--line);border-radius:12px;padding:8px 12px}
.gk-bar p{margin:0 0 6px;font-size:12.5px;font-weight:800;color:var(--ink-2);line-height:1.5}
.gk-bar p b{color:#1d4ed8;font-size:15px}
.gk-track{position:relative;height:16px;border-radius:999px;background:#e2e8f0;overflow:hidden}
.gk-track i{position:absolute;left:0;top:0;bottom:0;width:0;border-radius:999px;transition:width .9s cubic-bezier(.2,.8,.2,1)}
.gk-track i.a{background:#bfdbfe}.gk-track i.b{background:#2563eb}
.gk-formula{font-size:12.5px;color:var(--ink-2);margin:10px 0 0;line-height:1.7}
.gk-small{font-size:12px;color:var(--ink-2);margin:8px 0 0;line-height:1.6}
.article .seo-refs li{overflow-wrap:anywhere}
.gk-tbl{max-height:460px;overflow:auto}
.gk-tbl td,.gk-tbl th{white-space:nowrap}
.gk-tbl tr.cur td{background:#fff7ed;font-weight:800}
.gk-det{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:12px 0;background:#fff}
.gk-det summary{cursor:pointer;font-weight:700;min-height:34px;display:flex;align-items:center}
.gk-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.gk-quiz summary{cursor:pointer;font-weight:700;min-height:34px;display:flex;align-items:center}
.gk-quiz p{margin:8px 0 2px}
@media (max-width:760px){.gk-cards{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#gkRoad{aspect-ratio:1/1.42}#gkBlocks{aspect-ratio:1/1.12}#gkCoin{aspect-ratio:1/1.05}
 .gk-types{grid-template-columns:1fr}.gk-types>div{display:flex;align-items:center;gap:8px}.gk-types .lab{margin:0;flex:0 0 58px}.gk-seg{flex:1}
 .gk-cards.gk-big b{font-size:19px}.gk-cards.gk-c3{grid-template-columns:1fr}.gk-toast{font-size:13px}.gk-sl{flex-wrap:wrap}.gk-sl label{max-width:none;flex:1 1 60%}.gk-sl input[type=range]{flex:1 1 100%;order:3}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="gk-h">① いまの学年をえらぼう</h2>
    <div class="gk-in">
      <div class="field"><label for="gkG">いまの学年</label><select id="gkG" aria-label="いまの学年"></select></div>
      <div class="field"><label for="gkM">いまは何月？ <span class="hint">自動で今月</span></label><select id="gkM" aria-label="いまの月"></select></div>
    </div>
    <div class="gk-types" id="gkTypes">
      <div><span class="lab">小学校</span><div class="gk-seg" data-k="e"><button type="button" data-v="pub">公立</button><button type="button" data-v="pri">私立</button></div></div>
      <div><span class="lab">中学校</span><div class="gk-seg" data-k="j"><button type="button" data-v="pub">公立</button><button type="button" data-v="pri">私立</button></div></div>
      <div><span class="lab">高校</span><div class="gk-seg" data-k="h"><button type="button" data-v="pub">公立</button><button type="button" data-v="pri">私立</button></div></div>
    </div>
    <div class="gk-sl">
      <label for="gkH">1日に学校にいる時間（めやす）</label>
      <input type="range" id="gkH" min="4" max="11" step="0.5" value="7" aria-label="1日に学校にいる時間">
      <b id="gkHv"></b>
    </div>
    <p class="gk-priv">🔒 えらんだ内容は、このページ（ブラウザ）の中だけで使います。保存も送信もしません。まだ決まっていない中学校・高校は、「公立」のままでだいじょうぶです。</p>

    <h2 class="gk-h">② 小1から高3まで、12年の道を歩く</h2>
    <div class="gk-stage" id="gkStage">
      <canvas class="gk-cv" id="gkRoad" aria-label="小学1年から高校3年までの道をキャラクターが歩き、学年を通るたびに時間の積み木とコインが積み上がるアニメーション"></canvas>
      <div class="gk-toast" id="gkToast"></div>
    </div>
    <div class="gk-chips" id="gkCtl">
      <button type="button" id="gkPlay">⏸ 止める</button>
      <button type="button" id="gkAgain">↺ 小1から歩く</button>
      <button type="button" id="gkNow">🚩 いまの学年まで</button>
      <span class="lab">はやさ</span>
      <button type="button" data-s="1">ふつう</button><button type="button" data-s="3">はやい</button>
    </div>
    <div class="gk-cards gk-big">
      <div><span id="gkDoneL">これまでに受けた授業</span><b id="gkDone"></b><small id="gkDoneS"></small></div>
      <div><span id="gkLeftL">高3までの のこりの授業</span><b id="gkLeft"></b><small id="gkLeftS"></small></div>
    </div>
    <div class="gk-cards">
      <div><span>12年間の授業（合計）</span><b id="gkTot"></b><small id="gkTotS"></small></div>
      <div><span>学校に行く日（12年間）</span><b id="gkDays"></b><small id="gkDaysS"></small></div>
      <div><span>給食を食べる回数</span><b id="gkLunch"></b><small id="gkLunchS"></small></div>
      <div><span>学校にいる時間（12年間）</span><b id="gkIn"></b><small id="gkInS"></small></div>
    </div>
    <p class="gk-note" id="gkRoadNote"></p>

    <h2 class="gk-h">③ 時間の積み木：1こ＝100時間</h2>
    <div class="gk-chips" id="gkMode">
      <span class="lab">積むのは</span>
      <button type="button" data-m="class">授業の時間</button><button type="button" data-m="school">学校にいる時間</button>
      <button type="button" id="gkDrop">↺ もう一度 積む</button>
    </div>
    <canvas class="gk-cv" id="gkBlocks" style="margin-top:10px" aria-label="授業の時間を、1こ100時間の積み木で表した絵。これまでの分はこい色、これからの分はうすい色"></canvas>
    <div class="gk-bars">
      <div class="gk-bar"><p id="gkB1t"></p><div class="gk-track"><i class="a" id="gkB1a"></i><i class="b" id="gkB1b"></i></div></div>
      <div class="gk-bar"><p id="gkB2t"></p><div class="gk-track"><i class="a" id="gkB2a"></i><i class="b" id="gkB2b"></i></div></div>
    </div>
    <p class="gk-note" id="gkTimeNote"></p>

    <h2 class="gk-h">④ 授業1コマに、いくら使われている？</h2>
    <canvas class="gk-cv" id="gkCoin" aria-label="授業1コマのあいだに、使われているお金のコインがびんに落ちていくアニメーション"></canvas>
    <div class="gk-chips">
      <button type="button" id="gkSound">🔇 音なし</button>
      <span class="lab" id="gkCoinLab"></span>
    </div>
    <div class="gk-cards gk-money">
      <div><span id="gkPuL">授業1コマあたり</span><b id="gkPu"></b><small id="gkPuS"></small></div>
      <div><span>60分あたりになおすと</span><b id="gkPc"></b><small id="gkPcS"></small></div>
      <div><span>学校に行く1日あたり</span><b id="gkPd"></b><small id="gkPdS"></small></div>
      <div><span>この学年の1年分</span><b id="gkPy"></b><small id="gkPyS"></small></div>
    </div>
    <div class="gk-cards gk-money gk-c3">
      <div><span>国・自治体が出すお金（12年間）</span><b id="gkCp"></b><small id="gkCpS"></small></div>
      <div class="gk-fam"><span>おうちが学校に出すお金（12年間）</span><b id="gkCf"></b><small id="gkCfS"></small></div>
      <div class="gk-fam"><span>塾・習いごとなど（12年間）</span><b id="gkCo"></b><small id="gkCoS"></small></div>
    </div>
    <p class="gk-note gk-y" id="gkMoneyNote"></p>
    <details class="gk-det"><summary>えらんだ内容で、学年べつの表を見る</summary><div class="tbl-scroll gk-tbl" id="gkTable"></div>
      <p class="gk-small">「おうち（学校）」＝学校教育費＋学校給食費。「1コマあたり」＝（国・自治体＋おうち（学校））÷ 授業のコマ数。私立は、国・自治体のお金の数字がこの調査にないので「—」です。</p></details>
    <p class="gk-formula">数字の出どころ：授業のコマ数＝学校教育法施行規則の標準授業時数（小・中）と、高等学校学習指導要領の標準（週30コマ×35週）。学校に行く日数＝文部科学省の調査（令和6年度実績。高校は中学校と同じ値をめやすに使用）。給食＝学校給食実施状況等調査（令和7年5月1日現在・公立）。おうちのお金＝子供の学習費調査（令和5年度・訂正後）。国・自治体のお金＝地方教育費調査（令和5会計年度・公立）。平均寿命＝令和7年簡易生命表。どれも全国の平均で、学校やおうちによってちがいます。</p>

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
  const bounce = t => { const n = 7.5625, d = 2.75; if (t < 1 / d) return n * t * t; if (t < 2 / d) return n * (t -= 1.5 / d) * t + .75; if (t < 2.5 / d) return n * (t -= 2.25 / d) * t + .9375; return n * (t -= 2.625 / d) * t + .984375; };
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const RND = rng(20261209);

  // ---------- データ（出どころは記事の「参考にした資料」。スクリプトの表と同じ値） ----------
  const D = __DATA__;
  const G = 12, LAB = D.lab, YH = 365.25 * 24, H18 = 18 * YH;
  const stg = i => i < 6 ? 'e' : i < 9 ? 'j' : 'h';
  const SNAME = { e: '小学校', j: '中学校', h: '高校' }, SCOL = { e: '#f59e0b', j: '#10b981', h: '#8b5cf6' }, SDARK = { e: '#b45309', j: '#047857', h: '#6d28d9' }, SPALE = { e: '#fde68a', j: '#a7f3d0', h: '#ddd6fe' };
  const MON = [4, 5, 6, 7, 8, 9, 10, 11, 12, 1, 2, 3];
  const st = { grade: 5, mi: (new Date().getMonth() + 9) % 12, types: { e: 'pub', j: 'pub', h: 'pub' }, hpd: D.hpd0, mode: 'class', paused: false, speed: 1, sound: false };
  let T = 0, dirty = true;

  // ---------- 計算 ----------
  // calc() はいまの画面の内容で、calc({grade:5, monthIndex:0, types:{e:'pub',j:'pri',h:'pub'}, hoursPerDay:7}) のように上書きもできる。
  function calc(o) {
    o = o || {};
    const g = clamp(Math.round(o.grade != null ? +o.grade : st.grade), 1, G), mi = clamp(Math.round(o.monthIndex != null ? +o.monthIndex : st.mi), 0, 11);
    const ty = Object.assign({}, st.types, o.types || {}), hpd = o.hoursPerDay != null ? +o.hoursPerDay : st.hpd, prog = g - 1 + mi / 12, rows = [];
    const a = { unitsTotal: 0, unitsDone: 0, hoursTotal: 0, hoursDone: 0, daysTotal: 0, daysDone: 0, lunchTotal: 0, lunchDone: 0, lunchYears: 0,
      costFamily: 0, costFamilySchool: 0, costFamilyOut: 0, costPublic: 0, publicYears: 0 };
    for (let i = 0; i < G; i++) {
      const s = stg(i), t = ty[s] === 'pri' ? 'pri' : 'pub', F = D.fam[t], u = D.units[i], h = u * D.mins[i] / 60, f = clamp(prog - i, 0, 1);
      const sch = F.sch[i] + F.lun[i], p = t === 'pub' ? D.pub[i] : null, lun = t === 'pub' ? D.lunch[i] : 0;
      rows.push({ i, label: LAB[i], stage: s, type: t, units: u, minutes: D.mins[i], hours: h, days: D.days[i], lunch: lun, family: F.tot[i], familySchool: sch, familyOut: F.out[i], pub: p,
        school: (p || 0) + sch, perUnit: ((p || 0) + sch) / u, perUnitPublic: p == null ? null : p / u, perUnitFamily: sch / u, perDay: ((p || 0) + sch) / D.days[i], done: f });
      a.unitsTotal += u; a.unitsDone += u * f; a.hoursTotal += h; a.hoursDone += h * f; a.daysTotal += D.days[i]; a.daysDone += D.days[i] * f;
      a.lunchTotal += lun; a.lunchDone += lun * f; if (lun) a.lunchYears++;
      a.costFamily += F.tot[i]; a.costFamilySchool += sch; a.costFamilyOut += F.out[i]; if (p != null) { a.costPublic += p; a.publicYears++; }
    }
    const cur = rows[g - 1];
    return Object.assign(a, { grade: g, monthIndex: mi, month: MON[mi], progress: prog, types: ty, hoursPerDay: hpd, hoursLeft: a.hoursTotal - a.hoursDone, unitsLeft: a.unitsTotal - a.unitsDone,
      inSchoolTotal: a.daysTotal * hpd, inSchoolDone: a.daysDone * hpd, perHour: cur.perUnit, perHourPublic: cur.perUnitPublic, perHourFamily: cur.perUnitFamily, perClockHour: cur.perUnit * 60 / cur.minutes, perDay: cur.perDay,
      yearSchool: cur.school, pct18Class: a.hoursTotal / H18 * 100, pct18School: a.daysTotal * hpd / H18 * 100, pctLifeM: a.hoursTotal / (D.lifeM * YH) * 100, pctLifeF: a.hoursTotal / (D.lifeF * YH) * 100, rows });
  }

  // ---------- 数字の書き方 ----------
  const nf = (v, dg) => v.toLocaleString('ja-JP', { minimumFractionDigits: 0, maximumFractionDigits: dg || 0 });
  const man = v => nf(Math.round(v / 1e4)) + '万円';
  const yen = v => nf(Math.round(v)) + '円';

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
  function emoji(c, e, x, y, size, rot) { c.save(); c.translate(x, y); if (rot) c.rotate(rot); c.font = `${size}px ${EFONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(e, 0, 0); c.restore(); }
  const onScreen = c => { const r = c.getBoundingClientRect(); return r.bottom > -40 && r.top < (window.innerHeight || 800) + 40; };
  function coin(c, x, y, r, col, edge, mark) {
    c.fillStyle = edge; c.beginPath(); c.ellipse(x, y + r * .22, r, r * .42, 0, 0, 6.3); c.fill();
    c.fillStyle = col; c.beginPath(); c.ellipse(x, y, r, r * .42, 0, 0, 6.3); c.fill();
    c.fillStyle = 'rgba(255,255,255,.55)'; c.beginPath(); c.ellipse(x - r * .3, y - r * .08, r * .35, r * .1, 0, 0, 6.3); c.fill();
    if (mark && r > 7) { c.fillStyle = edge; c.font = `900 ${r * .62}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('¥', x, y + .5); }
  }
  let toastUntil = -1;
  function toast(t, sec) { const el = $('gkToast'); el.textContent = t; el.classList.add('show'); toastUntil = T + (sec || 2.4); }

  // ---------- ② 12年の道 ----------
  const rcv = $('gkRoad'), rx = rcv.getContext('2d');
  const walk = { s: 0, target: G, playing: true, dir: 1, ph: 0, wave: 0, lastInt: 0, started: false };
  const FLY = [], FLOAT = [], PETAL = [], CONF = [];
  const CLOUD = []; { const R = rng(5); for (let i = 0; i < 6; i++) CLOUD.push({ x: R(), y: .02 + R() * .16, s: .7 + R() * .8, v: .004 + R() * .006 }); }
  const TUFT = []; { const R = rng(9); for (let i = 0; i < 46; i++) TUFT.push({ x: R(), y: R(), k: R() }); }
  const UB = 100, UC = 200000;     // 積み木1こ＝授業100時間、コイン1まい＝20万円
  let res = null, geo = null;
  function layout(W, H) {
    const narrow = W < 560, cols = narrow ? 4 : 7, rows = Math.ceil(13 / cols), hud = narrow ? 104 : 74, bot = narrow ? 50 : 32;
    const cw = (W - 16) / cols, rh = (H - hud - bot) / rows, P = [];
    for (let k = 0; k < 13; k++) { const r = Math.floor(k / cols), c0 = k % cols, cc = r % 2 ? cols - 1 - c0 : c0; P.push([8 + (cc + .5) * cw, hud + (r + .8) * rh]); }
    return { narrow, cols, rows, hud, cw, rh, P, W, H };
  }
  function posAt(s) { const P = geo.P, i = Math.floor(clamp(s, 0, 11.9999)), f = clamp(s - i, 0, 1); return [lerp(P[i][0], P[i + 1][0], f), lerp(P[i][1], P[i + 1][1], f), P[i + 1][0] - P[i][0]]; }
  function cum(s) { let u = 0, h = 0, m = 0, l = 0; for (const r of res.rows) { const f = clamp(s - r.i, 0, 1); if (f <= 0) break; u += r.units * f; h += r.hours * f; m += r.school * f; l += r.lunch * f; } return { u, h, m, l }; }
  function petals(x, y, n) { for (let i = 0; i < n; i++) PETAL.push({ x: x + (RND() - .5) * 30, y: y - 20 - RND() * 30, vx: (RND() - .5) * 50, vy: -30 - RND() * 50, rot: RND() * 6.28, vr: (RND() - .5) * 8, t: 0, max: 1.6 + RND() * 1.2 }); if (PETAL.length > 260) PETAL.splice(0, PETAL.length - 260); }
  function confetti(x, y, n) { const C = ['#f472b6', '#fbbf24', '#34d399', '#60a5fa', '#a78bfa', '#fb7185']; for (let i = 0; i < n; i++) { const a = -Math.PI / 2 + (RND() - .5) * 2.4, sp = 120 + RND() * 220; CONF.push({ x, y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, rot: RND() * 6.28, vr: (RND() - .5) * 14, c: C[i % C.length], t: 0, max: 1.6 + RND() * 1.3, w: 4 + RND() * 5, h: 3 + RND() * 3 }); } if (CONF.length > 320) CONF.splice(0, CONF.length - 320); }
  function restart(target) { walk.s = 0; walk.lastInt = 0; walk.target = target == null ? G : target; walk.playing = true; walk.wave = 0; st.paused = false; FLY.length = 0; FLOAT.length = 0; PETAL.length = 0; CONF.length = 0; dirty = true; }
  function simWalk(dt) {
    if (!geo || !res) return;
    walk.ph += dt * (walk.playing ? 9 : 0); walk.wave = Math.max(0, walk.wave - dt);
    if (walk.playing) {
      const before = cum(walk.s), s0 = walk.s;
      walk.s = Math.min(walk.target, walk.s + dt * st.speed * .5);
      const p = posAt(walk.s); if (Math.abs(p[2]) > 1) walk.dir = p[2] > 0 ? 1 : -1;
      const after = cum(walk.s), gi = Math.min(G - 1, Math.floor(s0)), P = geo.P;
      const nb = Math.floor(after.h / UB) - Math.floor(before.h / UB), nc = Math.floor(after.m / UC) - Math.floor(before.m / UC);
      for (let k = 0; k < Math.min(3, nb); k++) FLY.push({ x0: p[0], y0: p[1] - 40, x1: P[gi][0] - geo.cw * .2, y1: P[gi][1] - 14, t: -k * .08, kind: 'b', c: SCOL[stg(gi)] });
      for (let k = 0; k < Math.min(3, nc); k++) FLY.push({ x0: p[0], y0: p[1] - 40, x1: P[gi][0] + geo.cw * .2, y1: P[gi][1] - 14, t: -k * .08, kind: 'c' });
      const ni = Math.floor(walk.s + 1e-9);
      if (ni > walk.lastInt) {
        for (let k = walk.lastInt + 1; k <= ni; k++) {
          const r = res.rows[k - 1], q = P[k - 1];
          FLOAT.push({ x: q[0], y: q[1] - 56, t: 0, txt: r.label + ' ＋' + nf(r.units) + 'コマ', c: SDARK[r.stage] });
          FLOAT.push({ x: q[0], y: q[1] - 40, t: -.25, txt: '＋' + man(r.school), c: '#92400e' });
          if (k === 6 || k === 9) { petals(P[k][0], P[k][1], 34); toast('🌸 ' + (k === 6 ? '中学校に入学！' : '高校に入学！'), 2.2); }
          if (k === G) { confetti(P[G][0], P[G][1] - 30, 90); toast('🎓 高3を卒業！ 12年間で 授業' + nf(res.unitsTotal) + 'コマ', 3.4); }
        }
        walk.lastInt = ni;
      }
      if (walk.s >= walk.target - 1e-9) { walk.s = walk.target; walk.playing = false; walk.wave = 2.5; if (walk.target < G) toast('🚩 いまは ' + LAB[res.grade - 1] + ' の' + res.month + '月', 2.6); dirty = true; }
    }
    for (let i = FLY.length - 1; i >= 0; i--) { FLY[i].t += dt * 2.2; if (FLY[i].t >= 1) FLY.splice(i, 1); }
    for (let i = FLOAT.length - 1; i >= 0; i--) { FLOAT[i].t += dt; if (FLOAT[i].t > 1.8) FLOAT.splice(i, 1); }
    for (let i = PETAL.length - 1; i >= 0; i--) { const p = PETAL[i]; p.t += dt; p.x += p.vx * dt + Math.sin(p.t * 5 + i) * 14 * dt; p.y += p.vy * dt; p.vy += 70 * dt; p.rot += p.vr * dt; if (p.t > p.max) PETAL.splice(i, 1); }
    for (let i = CONF.length - 1; i >= 0; i--) { const p = CONF[i]; p.t += dt; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 380 * dt; p.vx *= (1 - dt * .8); p.rot += p.vr * dt; if (p.t > p.max) CONF.splice(i, 1); }
  }
  function kid(c, x, y, k, s, ph, dir, wave) {
    const u = 11.5 * k, sw = Math.sin(ph), body = s === 'e' ? '#38bdf8' : s === 'j' ? '#1f2937' : '#1e3a8a', leg = s === 'e' ? '#1e40af' : '#111827';
    c.save(); c.translate(x, y - Math.abs(sw) * u * .08); c.scale(dir, 1); c.lineCap = 'round';
    c.fillStyle = 'rgba(15,23,42,.16)'; c.beginPath(); c.ellipse(0, Math.abs(sw) * u * .08 + 1, u * .6, u * .14, 0, 0, 6.3); c.fill();
    c.strokeStyle = leg; c.lineWidth = u * .24; c.beginPath(); c.moveTo(-u * .1, -u * .95); c.lineTo(-u * .1 + sw * u * .38, -u * .06); c.moveTo(u * .1, -u * .95); c.lineTo(u * .1 - sw * u * .38, -u * .06); c.stroke();
    if (s === 'e') { c.fillStyle = '#dc2626'; rrect(c, -u * .7, -u * 1.9, u * .46, u * .86, u * .13); c.fill(); c.fillStyle = '#f87171'; rrect(c, -u * .7, -u * 1.9, u * .46, u * .34, u * .13); c.fill(); }
    else { c.fillStyle = s === 'j' ? '#475569' : '#7c2d12'; rrect(c, -u * .66, -u * 1.22, u * .5, u * .42, u * .08); c.fill(); c.strokeStyle = c.fillStyle; c.lineWidth = u * .08; c.beginPath(); c.moveTo(u * .22, -u * 1.92); c.lineTo(-u * .4, -u * 1.2); c.stroke(); }
    c.fillStyle = body; rrect(c, -u * .34, -u * 1.95, u * .68, u * 1.08, u * .2); c.fill();
    if (s === 'j') { c.fillStyle = '#fbbf24'; for (let i = 0; i < 3; i++) { c.beginPath(); c.arc(u * .16, -u * (1.72 - i * .28), u * .05, 0, 6.3); c.fill(); } }
    if (s === 'h') { c.fillStyle = '#fff'; c.beginPath(); c.moveTo(u * .02, -u * 1.95); c.lineTo(u * .3, -u * 1.95); c.lineTo(u * .16, -u * 1.5); c.closePath(); c.fill(); c.fillStyle = '#dc2626'; c.beginPath(); c.moveTo(u * .13, -u * 1.9); c.lineTo(u * .21, -u * 1.9); c.lineTo(u * .2, -u * 1.5); c.lineTo(u * .14, -u * 1.5); c.closePath(); c.fill(); }
    c.strokeStyle = body; c.lineWidth = u * .2; c.beginPath(); c.moveTo(u * .05, -u * 1.75);
    if (wave > 0) c.lineTo(u * .5, -u * (2.3 + Math.sin(T * 12) * .12)); else c.lineTo(u * .05 - sw * u * .32, -u * 1.15); c.stroke();
    c.fillStyle = '#fcd9b6'; c.beginPath(); c.arc(0, -u * 2.38, u * .44, 0, 6.3); c.fill();
    c.fillStyle = '#3f2a1d'; c.beginPath(); c.arc(0, -u * 2.44, u * .46, Math.PI * 1.02, Math.PI * 2.02); c.fill(); c.beginPath(); c.arc(-u * .26, -u * 2.34, u * .22, 0, 6.3); c.fill();
    if (s === 'e') { c.fillStyle = '#facc15'; c.beginPath(); c.arc(0, -u * 2.56, u * .42, Math.PI, 0); c.fill(); rrect(c, -u * .1, -u * 2.6, u * .66, u * .1, u * .05); c.fill(); }
    c.fillStyle = '#1f2937'; c.beginPath(); c.arc(u * .2, -u * 2.36, u * .055, 0, 6.3); c.fill();
    c.strokeStyle = '#b45309'; c.lineWidth = u * .05; c.beginPath(); c.arc(u * .16, -u * 2.24, u * .1, .2, 1.6); c.stroke();
    c.restore();
  }
  function drawRoad() {
    const [W, H, d] = fit(rcv), c = rx; c.setTransform(d, 0, 0, d, 0, 0);
    geo = layout(W, H); const { narrow, P, cw, rh, hud } = geo;
    const bg = c.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, '#bae6fd'); bg.addColorStop(.45, '#e0f2fe'); bg.addColorStop(.46, '#dcfce7'); bg.addColorStop(1, '#bbf7d0'); c.fillStyle = bg; c.fillRect(0, 0, W, H);
    c.fillStyle = 'rgba(255,255,255,.85)';
    for (const q of CLOUD) { const x = ((q.x + T * q.v) % 1.2 - .1) * W, y = q.y * H + (narrow ? 0 : 0), s = 16 * q.s; c.beginPath(); c.arc(x, y, s, 0, 6.3); c.arc(x + s * .9, y + s * .15, s * .75, 0, 6.3); c.arc(x - s * .9, y + s * .2, s * .65, 0, 6.3); c.fill(); }
    c.strokeStyle = 'rgba(22,163,74,.35)'; c.lineWidth = 1.5;
    for (const q of TUFT) { const x = q.x * W, y = hud + q.y * (H - hud); c.beginPath(); c.moveTo(x - 3, y); c.lineTo(x - 1, y - 5 - q.k * 3); c.moveTo(x + 3, y); c.lineTo(x + 1, y - 5 - q.k * 3); c.stroke(); }
    // 道
    const path = () => { c.beginPath(); c.moveTo(P[0][0] - cw * .3, P[0][1]); for (const q of P) c.lineTo(q[0], q[1]); };
    c.lineJoin = 'round'; c.lineCap = 'round';
    c.strokeStyle = 'rgba(120,83,36,.28)'; c.lineWidth = narrow ? 20 : 24; path(); c.stroke();
    c.strokeStyle = '#f5e6c8'; c.lineWidth = narrow ? 16 : 20; path(); c.stroke();
    for (let i = 0; i < G; i++) { const f = clamp(walk.s - i, 0, 1); if (f <= 0) break; c.strokeStyle = SPALE[stg(i)]; c.lineWidth = narrow ? 16 : 20; c.beginPath(); c.moveTo(P[i][0], P[i][1]); c.lineTo(lerp(P[i][0], P[i + 1][0], f), lerp(P[i][1], P[i + 1][1], f)); c.stroke(); }
    c.strokeStyle = 'rgba(255,255,255,.9)'; c.lineWidth = 2; c.setLineDash([6, 8]); path(); c.stroke(); c.setLineDash([]);
    // 学年ごとの積み木とコイン
    const uh = clamp((rh * .8 - 30) / 12, 3.2, narrow ? 6.5 : 9), bw = narrow ? 9 : 14;
    for (let i = 0; i < G; i++) {
      const r = res.rows[i], f = clamp(walk.s - i, 0, 1), x = P[i][0], y = P[i][1], s = r.stage;
      if (i === 0 || i === 6 || i === 9) emoji(c, '🏫', x - cw * .34, y - 30, narrow ? 20 : 26);
      if (f > 0) {
        const nb = r.hours / UB * f, np = (r.pub || 0) / UC * f, nfm = r.familySchool / UC * f, bx = x - cw * .2, cx2 = x + cw * .2, base = y - 13;
        for (let k = 0; k < nb; k++) { const hgt = Math.min(1, nb - k) * (uh - 1); c.fillStyle = SCOL[s]; rrect(c, bx - bw / 2, base - k * uh - hgt, bw, hgt, 1.5); c.fill(); c.fillStyle = 'rgba(255,255,255,.4)'; c.fillRect(bx - bw / 2 + 1, base - k * uh - hgt, bw - 2, Math.min(1.4, hgt)); }
        const nc = np + nfm;
        for (let k = 0; k < nc; k++) { const fr = Math.min(1, nc - k), fam = k >= Math.floor(np + 1e-9) && k + 1 > np + 1e-9; coin(c, cx2, base - k * uh - uh * .3, (bw * .62) * (.55 + .45 * fr), fam ? '#f9a8d4' : '#fbbf24', fam ? '#be185d' : '#b45309', false); }
      }
      // 学年のふだ
      const on = walk.s >= i, lab = LAB[i]; c.font = `800 ${narrow ? 11 : 12}px ${FONT}`; const tw = c.measureText(lab).width + 12;
      c.fillStyle = on ? SCOL[s] : '#fff'; c.strokeStyle = SCOL[s]; c.lineWidth = 1.5; rrect(c, x - tw / 2, y + (narrow ? 12 : 15), tw, 18, 9); c.fill(); c.stroke();
      c.fillStyle = on ? '#fff' : SDARK[s]; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(lab, x, y + (narrow ? 21.5 : 24.5));
      c.fillStyle = '#fff'; c.strokeStyle = SCOL[s]; c.lineWidth = 2.5; c.beginPath(); c.arc(x, y, 5, 0, 6.3); c.fill(); c.stroke();
    }
    // ゴール
    emoji(c, '🎓', P[G][0], P[G][1] - 24 + Math.sin(T * 2.4) * 2, narrow ? 24 : 30);
    pill(c, W, H, '卒業', P[G][0], P[G][1] + (narrow ? 21 : 24), 'c', '#fff', narrow ? 11 : 12, 'rgba(109,40,217,.92)');
    // いまここ の旗
    { const p = posAt(res.progress), bob = Math.sin(T * 4) * 2;
      c.strokeStyle = '#7f1d1d'; c.lineWidth = 2; c.beginPath(); c.moveTo(p[0], p[1]); c.lineTo(p[0], p[1] - 34 + bob); c.stroke();
      c.fillStyle = '#ef4444'; c.beginPath(); c.moveTo(p[0], p[1] - 34 + bob); c.lineTo(p[0] + 15 + Math.sin(T * 6) * 1.5, p[1] - 28 + bob); c.lineTo(p[0], p[1] - 22 + bob); c.closePath(); c.fill();
      pill(c, W, H, 'いまここ', p[0], p[1] - 44 + bob, 'c', '#fff', 10.5, 'rgba(220,38,38,.94)'); }
    // 飛んでいく積み木とコイン
    for (const q of FLY) { if (q.t < 0) continue; const t = q.t, x = lerp(q.x0, q.x1, t), y = lerp(q.y0, q.y1, t) - Math.sin(t * Math.PI) * 26; if (q.kind === 'b') { c.fillStyle = q.c; rrect(c, x - 5, y - 4, 10, 8, 2); c.fill(); } else coin(c, x, y, 6, '#fbbf24', '#b45309', false); }
    // キャラクター
    { const p = posAt(walk.s), gi = Math.min(G - 1, Math.floor(walk.s)), k = (narrow ? 1.02 : 1.3) * lerp(.8, 1.34, clamp(walk.s / G, 0, 1));
      kid(c, p[0], p[1] - 1, k, walk.s >= G ? 'h' : stg(gi), walk.ph, walk.dir, walk.wave); }
    for (const p of PETAL) { c.save(); c.translate(p.x, p.y); c.rotate(p.rot); c.globalAlpha = clamp((p.max - p.t) * 2, 0, 1); c.fillStyle = '#f9a8d4'; c.beginPath(); c.ellipse(0, 0, 5, 2.6, 0, 0, 6.3); c.fill(); c.restore(); }
    for (const p of CONF) { c.save(); c.translate(p.x, p.y); c.rotate(p.rot); c.globalAlpha = clamp((p.max - p.t) * 2, 0, 1); c.fillStyle = p.c; const hh = p.h * Math.cos(p.t * 9); c.fillRect(-p.w / 2, -hh / 2, p.w, hh); c.restore(); }
    c.globalAlpha = 1;
    for (const q of FLOAT) { if (q.t < 0) continue; const a = clamp(1.8 - q.t, 0, 1), sc = q.t < .25 ? backOut(q.t / .25) : 1; c.save(); c.globalAlpha = a; c.translate(clamp(q.x, 76, W - 76), Math.max(hud + 14, q.y - q.t * 16)); c.scale(sc, sc); pill(c, 1e5, 1e5, q.txt, 0, 0, 'c', '#fff', narrow ? 10.5 : 11.5, q.c); c.restore(); }
    c.globalAlpha = 1;
    // 上の数字
    const cu = cum(walk.s), gi = Math.min(G - 1, Math.floor(walk.s)), now = walk.s >= G ? '高3を卒業' : LAB[gi] + '（' + SNAME[stg(gi)] + '）';
    c.fillStyle = 'rgba(255,255,255,.88)'; rrect(c, 6, 6, W - 12, hud - 12, 12); c.fill();
    c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillStyle = '#0f172a'; c.font = `900 ${narrow ? 15 : 17}px ${FONT}`; c.fillText('🚶 ' + now, 16, 24);
    c.font = `700 ${narrow ? 11 : 12}px ${FONT}`; c.fillStyle = '#64748b'; c.textAlign = 'right'; c.fillText('小1からここまでの合計', W - 16, 24);
    const items = [['⏰ 授業', nf(Math.floor(cu.h)) + '時間', '（' + nf(Math.floor(cu.u)) + 'コマ）', '#1d4ed8'], ['💰 学校のお金', man(cu.m), '', '#92400e'], ['🍱 給食', nf(Math.floor(cu.l)) + '回', '', '#047857']];
    let ix = 16, iy = narrow ? 50 : 52; const colW = narrow ? (W - 32) / 2 : (W - 32) / 3;
    items.forEach((it, n) => {
      if (narrow && n === 2) { ix = 16; iy += 26; } else if (n > 0) ix += colW;
      c.textAlign = 'left'; c.font = `700 ${narrow ? 10.5 : 12}px ${FONT}`; c.fillStyle = '#475569'; c.fillText(it[0], ix, iy - (narrow ? 0 : 0));
      const lw = c.measureText(it[0]).width + 6; c.font = `900 ${narrow ? 14.5 : 17}px ${FONT}`; c.fillStyle = it[3]; c.fillText(it[1], ix + lw, iy);
      if (it[2] && !narrow) { const vw = c.measureText(it[1]).width; c.font = `700 11px ${FONT}`; c.fillStyle = '#64748b'; c.fillText(it[2], ix + lw + vw + 3, iy + 1); }
    });
    if (narrow) { c.textAlign = 'left'; c.font = `700 10.5px ${FONT}`; c.fillStyle = '#64748b'; c.fillText('授業 ' + nf(Math.floor(cu.u)) + 'コマ', 16 + colW, iy); }
    // 下の説明
    c.fillStyle = 'rgba(255,255,255,.82)'; rrect(c, 6, H - 26, W - 12, 20, 10); c.fill();
    c.textBaseline = 'middle'; c.textAlign = 'left'; c.font = `700 ${narrow ? 10 : 11.5}px ${FONT}`; let lx = 14; const ly = H - 15.5;
    c.fillStyle = SCOL.e; rrect(c, lx, ly - 4, 9, 8, 2); c.fill(); lx += 13; c.fillStyle = '#334155'; const t1 = narrow ? '1こ＝100時間' : '1こ＝授業100時間'; c.fillText(t1, lx, ly); lx += c.measureText(t1).width + 10;
    coin(c, lx + 5, ly - 1, 5, '#fbbf24', '#b45309', false); lx += 14; const t2 = narrow ? '1まい20万円（国・自治体）' : '1まい＝20万円（国・自治体）'; c.fillStyle = '#334155'; c.fillText(t2, lx, ly); lx += c.measureText(t2).width + 10;
    coin(c, lx + 5, ly - 1, 5, '#f9a8d4', '#be185d', false); lx += 14; c.fillStyle = '#334155'; c.fillText('おうち', lx, ly);
    if (!walk.playing && walk.s < walk.target - 1e-6 && st.paused) pill(c, W, H, '⏸ 止まっています', W / 2, hud + 16, 'c', '#fff', 13, 'rgba(15,23,42,.8)');
  }

  // ---------- ③ 時間の積み木 ----------
  const bcv = $('gkBlocks'), bx2 = bcv.getContext('2d');
  const blk = { p: 0, seen: false };
  function drawBlocks(dt) {
    const [W, H, d] = fit(bcv), c = bx2; c.setTransform(d, 0, 0, d, 0, 0);
    const narrow = W < 560, school = st.mode === 'school';
    const bg = c.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, '#f8fafc'); bg.addColorStop(1, '#e0e7ff'); c.fillStyle = bg; c.fillRect(0, 0, W, H);
    if (!blk.seen) { blk.seen = true; blk.p = 0; }
    const tot = school ? res.inSchoolTotal : res.hoursTotal, done = school ? res.inSchoolDone : res.hoursDone, n = tot / UB, N = Math.ceil(n - 1e-9);
    blk.p = Math.min(N + 30, blk.p + dt * (school ? 70 : 42));
    const edges = []; { let a = 0; for (const r of res.rows) { a += school ? r.days * res.hoursPerDay : r.hours; edges.push(a); } }
    const stageOf = h => { for (let i = 0; i < G; i++) if (h < edges[i]) return stg(i); return 'h'; };
    const top = 34, bot = narrow ? 50 : 34, gw = W - 20, gh = H - top - bot;
    let cols = narrow ? 10 : 19, cell, rows;
    for (let k = 0; k < 60; k++) { rows = Math.ceil(N / cols); cell = Math.min(gw / cols, gh / rows); if (rows * cell <= gh + .5 && cols * cell <= gw + .5 && cell >= gw / (cols + 1) - .01) break; cols++; }
    cell = Math.min(gw / cols, gh / rows, narrow ? 34 : 40);
    const ox = 10 + (gw - cols * cell) / 2, oy = H - bot;
    for (let j = 0; j < N; j++) {
      const u = clamp((blk.p - j) / 6, 0, 1); if (u <= 0) break;
      const col = j % cols, row = Math.floor(j / cols), x = ox + col * cell, yT = oy - (row + 1) * cell, y = yT - (1 - bounce(u)) * (yT + cell + 10);
      const fw = Math.min(1, n - j), fd = clamp(done / UB - j, 0, 1), s = stageOf(j * UB + UB / 2), g2 = cell * .08, w = (cell - g2 * 2) * fw, h2 = cell - g2 * 2, rr = Math.min(5, cell * .16);
      c.fillStyle = SPALE[s]; rrect(c, x + g2, y + g2, w, h2, rr); c.fill();
      c.strokeStyle = SCOL[s]; c.lineWidth = 1; c.setLineDash([3, 2]); rrect(c, x + g2 + .5, y + g2 + .5, w - 1, h2 - 1, rr); c.stroke(); c.setLineDash([]);
      if (fd > 0) { c.save(); rrect(c, x + g2, y + g2, w, h2, rr); c.clip(); c.fillStyle = SCOL[s]; c.fillRect(x + g2, y + g2, (cell - g2 * 2) * fd, h2); c.fillStyle = 'rgba(255,255,255,.35)'; c.fillRect(x + g2, y + g2, (cell - g2 * 2) * fd, h2 * .28); c.restore(); }
    }
    const shown = Math.min(n, Math.max(0, blk.p - 5));
    pill(c, W, H, (school ? '🏫 学校にいる時間 ' : '⏰ 授業の時間 ') + nf(Math.floor(Math.min(tot, shown * UB))) + '時間（積み木 ' + nf(Math.min(n, shown), 1) + 'こ）', 10, 18, 'l', '#fff', narrow ? 11.5 : 13, 'rgba(30,58,138,.92)');
    c.textBaseline = 'middle'; c.textAlign = 'left'; c.font = `700 ${narrow ? 10.5 : 12}px ${FONT}`;
    let lx = 12, ly = H - (narrow ? 34 : 17);
    for (const k of ['e', 'j', 'h']) { c.fillStyle = SCOL[k]; rrect(c, lx, ly - 5, 10, 10, 2.5); c.fill(); lx += 14; c.fillStyle = '#334155'; c.fillText(SNAME[k], lx, ly + .5); lx += c.measureText(SNAME[k]).width + 10; }
    if (narrow) { lx = 12; ly += 18; }
    c.fillStyle = '#334155'; c.fillText('こい色＝これまで（' + nf(Math.round(done)) + '時間）　うすい色＝これから', lx, ly + .5);
  }

  // ---------- ④ 授業1コマのコイン ----------
  const ccv = $('gkCoin'), cx = ccv.getContext('2d');
  const les = { t: 0, landed: 0, LEN: 6, HOLD: 2.2 };
  let actx = null;
  function ching() {
    if (!st.sound) return;
    try { actx = actx || new (window.AudioContext || window.webkitAudioContext)(); const t = actx.currentTime;
      [1568, 2349].forEach((f, i) => { const o = actx.createOscillator(), g = actx.createGain(); o.type = 'triangle'; o.frequency.value = f; g.gain.setValueAtTime(.0001, t + i * .05); g.gain.exponentialRampToValueAtTime(.07, t + i * .05 + .012); g.gain.exponentialRampToValueAtTime(.0001, t + i * .05 + .3); o.connect(g); g.connect(actx.destination); o.start(t + i * .05); o.stop(t + i * .05 + .32); });
    } catch (e) {}
  }
  function coinPlan() { const r = res.rows[res.grade - 1], np = Math.round((r.perUnitPublic || 0) / 100), nfm = Math.max(r.perUnitFamily > 0 ? 1 : 0, Math.round(r.perUnit / 100) - np); return { r, np, n: np + nfm }; }
  function simLesson(dt, quiet) {
    const pl = coinPlan(); les.t += dt; if (les.t > les.LEN + les.HOLD) { les.t = 0; les.landed = 0; }
    let landed = 0; for (let k = 0; k < pl.n; k++) if (les.t >= (k + .5) / pl.n * les.LEN) landed++;
    if (landed > les.landed && !quiet) ching(); les.landed = landed;
  }
  function drawCoin() {
    const [W, H, d] = fit(ccv), c = cx; c.setTransform(d, 0, 0, d, 0, 0);
    const narrow = W < 560, pl = coinPlan(), r = pl.r, prog = clamp(les.t / les.LEN, 0, 1), end = les.t >= les.LEN;
    const bg = c.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, '#fffbeb'); bg.addColorStop(1, '#fef3c7'); c.fillStyle = bg; c.fillRect(0, 0, W, H);
    // 黒板と時計
    const bw = narrow ? W - 24 : W * .5, bh = narrow ? H * .36 : H * .62, bx = 12, by = narrow ? 12 : H * .14;
    c.fillStyle = '#92400e'; rrect(c, bx - 4, by - 4, bw + 8, bh + 8, 10); c.fill(); c.fillStyle = '#166534'; rrect(c, bx, by, bw, bh, 7); c.fill();
    c.fillStyle = 'rgba(255,255,255,.92)'; c.textAlign = 'left'; c.textBaseline = 'top'; c.font = `800 ${narrow ? 14 : 17}px ${FONT}`; c.fillText(r.label + ' の授業 1コマ（' + r.minutes + '分）', bx + 12, by + 10);
    c.font = `700 ${narrow ? 11.5 : 13}px ${FONT}`; c.fillStyle = 'rgba(254,249,195,.95)';
    c.fillText('この1コマに使われているお金', bx + 12, by + (narrow ? 32 : 38));
    const shownYen = end ? r.perUnit : r.perUnit * les.landed / Math.max(1, pl.n);
    c.font = `900 ${narrow ? 26 : 36}px ${FONT}`; c.fillStyle = '#fff'; c.fillText('約' + nf(Math.round(shownYen)) + '円', bx + 12, by + (narrow ? 50 : 62));
    const cr = narrow ? Math.min(bh * .36, 36) : Math.min(bh * .3, 46), ccx = bx + bw - cr - 14, ccy = by + bh - cr - 12;
    c.fillStyle = '#fff'; c.beginPath(); c.arc(ccx, ccy, cr, 0, 6.3); c.fill(); c.strokeStyle = '#1f2937'; c.lineWidth = 3; c.stroke();
    c.fillStyle = 'rgba(37,99,235,.22)'; c.beginPath(); c.moveTo(ccx, ccy); c.arc(ccx, ccy, cr - 3, -Math.PI / 2, -Math.PI / 2 + 6.283 * prog * r.minutes / 60); c.closePath(); c.fill();
    c.strokeStyle = '#1f2937'; c.lineWidth = 1.5; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; c.beginPath(); c.moveTo(ccx + Math.cos(a) * cr * .84, ccy + Math.sin(a) * cr * .84); c.lineTo(ccx + Math.cos(a) * cr * .94, ccy + Math.sin(a) * cr * .94); c.stroke(); }
    const ma = -Math.PI / 2 + 6.283 * prog * r.minutes / 60; c.lineWidth = 3; c.lineCap = 'round'; c.beginPath(); c.moveTo(ccx, ccy); c.lineTo(ccx + Math.cos(ma) * cr * .74, ccy + Math.sin(ma) * cr * .74); c.stroke();
    c.fillStyle = '#ef4444'; c.beginPath(); c.arc(ccx, ccy, 3, 0, 6.3); c.fill();
    c.fillStyle = '#fef9c3'; c.font = `800 ${narrow ? 12 : 13.5}px ${FONT}`; c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.fillText(end ? 'キーンコーン♪ おわり' : nf(Math.floor(prog * r.minutes)) + '分 たちました', bx + 12, by + bh - 12);
    // びんとコイン
    const jx = narrow ? W * .5 : bx + bw + (W - bx - bw) / 2, jw = narrow ? Math.min(W * .56, 210) : Math.min((W - bx - bw) * .6, 200), jt = narrow ? by + bh + 34 : H * .2, jb = H - (narrow ? 44 : 40), jh = jb - jt;
    c.fillStyle = 'rgba(255,255,255,.55)'; rrect(c, jx - jw / 2, jt, jw, jh, 16); c.fill(); c.strokeStyle = 'rgba(100,116,139,.6)'; c.lineWidth = 2.5; rrect(c, jx - jw / 2, jt, jw, jh, 16); c.stroke();
    c.fillStyle = 'rgba(100,116,139,.6)'; rrect(c, jx - jw * .56, jt - 7, jw * 1.12, 9, 4); c.fill();
    const per = 4, rows = Math.ceil(pl.n / per), cr2 = Math.min(jw / per * .42, (jh - 16) / Math.max(rows, 4) * .78, 22), stepY = Math.min(cr2 * 1.02, (jh - 20 - cr2) / Math.max(1, rows - 1) || cr2);
    const slot = k => { const row = Math.floor(k / per), col = k % per, off = row % 2 ? cr2 * .5 : 0; return [jx - jw / 2 + jw * (col + .5) / per + off * .5 - cr2 * .12, jb - 12 - cr2 * .3 - row * stepY]; };
    for (let k = 0; k < pl.n; k++) {
      const t0 = (k + .5) / pl.n * les.LEN - .38, u = clamp((les.t - t0) / .38, 0, 1); if (les.t < t0) continue;
      const [sx, sy] = slot(k), fam = k >= pl.np, y = lerp(jt - 30, sy, u * u), sq = u >= 1 ? 1 + Math.max(0, .25 - (les.t - t0 - .38)) * 1.2 : 1;
      coin(c, sx, y, cr2 * sq, fam ? '#f9a8d4' : '#fbbf24', fam ? '#be185d' : '#b45309', true);
      if (u >= 1 && les.t - t0 - .38 < .3) { const a = 1 - (les.t - t0 - .38) / .3; c.strokeStyle = `rgba(245,158,11,${a})`; c.lineWidth = 2; for (let q = 0; q < 6; q++) { const an = q * 1.047 + k; c.beginPath(); c.moveTo(sx + Math.cos(an) * cr2 * 1.1, sy + Math.sin(an) * cr2 * .6); c.lineTo(sx + Math.cos(an) * cr2 * (1.3 + (1 - a) * .6), sy + Math.sin(an) * cr2 * (.7 + (1 - a) * .4)); c.stroke(); } }
    }
    pill(c, W, H, 'コイン1まい＝100円', jx, jt - 22, 'c', '#78350f', narrow ? 11 : 12, 'rgba(255,255,255,.92)');
    c.textBaseline = 'middle'; c.textAlign = 'left'; c.font = `700 ${narrow ? 10.5 : 12}px ${FONT}`; let lx = narrow ? 12 : bx + bw + 14; const ly = H - 18;
    coin(c, lx + 6, ly - 1, 6, '#fbbf24', '#b45309', false); lx += 16; c.fillStyle = '#334155'; const s1 = '国・自治体 ' + (r.perUnitPublic == null ? '—' : '約' + nf(Math.round(r.perUnitPublic)) + '円'); c.fillText(s1, lx, ly); lx += c.measureText(s1).width + 10;
    coin(c, lx + 6, ly - 1, 6, '#f9a8d4', '#be185d', false); lx += 16; c.fillStyle = '#334155'; c.fillText('おうち 約' + nf(Math.round(r.perUnitFamily)) + '円', lx, ly);
    if (end) pill(c, W, H, '🪙 チャリン！ 1コマで 約' + nf(Math.round(r.perUnit)) + '円ぶん', jx, jt + jh * .16, 'c', '#fff', narrow ? 12 : 13.5, 'rgba(180,83,9,.94)');
  }

  // ---------- 数字のカウントアップ ----------
  const TW = {};
  function tw(id, target, fmt) { const o = TW[id] || (TW[id] = { cur: 0, el: $(id), txt: null }); o.target = target; if (fmt) o.fmt = fmt; }
  function stepTw(dt, snap) {
    for (const k in TW) { const o = TW[k]; if (o.target == null) { if (o.txt !== '—') { o.el.textContent = '—'; o.txt = '—'; } o.cur = 0; continue; }
      const df = o.target - o.cur; if (snap || Math.abs(df) < Math.max(.4, Math.abs(o.target) * 1e-5)) o.cur = o.target; else o.cur += df * (1 - Math.exp(-dt * 5.5));
      const s = o.fmt(o.cur); if (s !== o.txt) { o.el.textContent = s; o.txt = s; } }
  }
  const set = (id, s) => { const el = $(id); if (el.textContent !== s) el.textContent = s; };

  // ---------- 画面の文字 ----------
  function ui() {
    res = calc(); const r = res, cur = r.rows[r.grade - 1], gl = LAB[r.grade - 1];
    $('gkG').value = st.grade; $('gkM').value = st.mi; $('gkH').value = st.hpd; set('gkHv', nf(st.hpd, 1) + '時間');
    document.querySelectorAll('#gkTypes .gk-seg').forEach(sg => sg.querySelectorAll('button').forEach(b => b.classList.toggle('on', st.types[sg.dataset.k] === b.dataset.v)));
    document.querySelectorAll('#gkCtl button[data-s]').forEach(b => b.classList.toggle('on', +b.dataset.s === st.speed));
    document.querySelectorAll('#gkMode button[data-m]').forEach(b => b.classList.toggle('on', b.dataset.m === st.mode));
    set('gkPlay', walk.playing ? '⏸ 止める' : walk.s >= walk.target - 1e-6 ? '▶ もう一度' : '▶ 歩く');
    set('gkSound', st.sound ? '🔔 音あり' : '🔇 音なし');
    set('gkDoneL', 'これまでに受けた授業（小1〜' + gl + 'の' + r.month + '月）'); set('gkLeftL', '高3の卒業までの のこりの授業');
    tw('gkDone', r.hoursDone, v => '約' + nf(Math.round(v)) + '時間'); set('gkDoneS', '約' + nf(Math.round(r.unitsDone)) + 'コマ・12年間の' + (r.hoursDone / r.hoursTotal * 100).toFixed(1) + '%');
    tw('gkLeft', r.hoursLeft, v => '約' + nf(Math.round(v)) + '時間'); set('gkLeftS', '約' + nf(Math.round(r.unitsLeft)) + 'コマ・積み木 ' + nf(r.hoursLeft / UB, 1) + 'こ分');
    tw('gkTot', r.hoursTotal, v => '約' + nf(Math.round(v)) + '時間'); set('gkTotS', nf(r.unitsTotal) + 'コマ（小' + nf(5785) + '＋中' + nf(3045) + '＋高' + nf(3150) + '）');
    tw('gkDays', r.daysTotal, v => '約' + nf(Math.round(v)) + '日'); set('gkDaysS', 'これまで 約' + nf(Math.round(r.daysDone)) + '日（めやす）');
    tw('gkLunch', r.lunchYears ? r.lunchTotal : null, v => nf(Math.round(v)) + '回'); set('gkLunchS', r.lunchYears ? 'これまで 約' + nf(Math.round(r.lunchDone)) + '回（公立の平均）' : '公立の調査の数字なので、私立は数えていません');
    tw('gkIn', r.inSchoolTotal, v => '約' + nf(Math.round(v)) + '時間'); set('gkInS', '1日' + nf(r.hoursPerDay, 1) + '時間 × 約' + nf(Math.round(r.daysTotal)) + '日');
    set('gkRoadNote', '🚩 ' + gl + 'の' + r.month + '月のあなたは、12年の道の ' + (r.progress / G * 100).toFixed(0) + '% のところにいます。これまでに授業を約' + nf(Math.round(r.hoursDone)) + '時間（まる' + nf(r.hoursDone / 24, 0) + '日分）受けました。高3の卒業まで、あと約' + nf(Math.round(r.hoursLeft)) + '時間です。');
    const p1a = r.pct18School, p1b = r.pct18Class;
    $('gkB1t').innerHTML = '18さいまでの時間（18年）のうち：授業は <b>' + p1b.toFixed(1) + '%</b>、学校にいる時間は ' + p1a.toFixed(1) + '%';
    $('gkB1a').style.width = clamp(p1a, 0, 100) + '%'; $('gkB1b').style.width = clamp(p1b, 0, 100) + '%';
    $('gkB2t').innerHTML = '人生ぜんたい（平均寿命 男' + D.lifeM + '年・女' + D.lifeF + '年）のうち：授業は <b>' + r.pctLifeM.toFixed(1) + '%</b>（男）〜 ' + r.pctLifeF.toFixed(1) + '%（女）';
    $('gkB2a').style.width = clamp(r.inSchoolTotal / (D.lifeM * YH) * 100, 0, 100) + '%'; $('gkB2b').style.width = clamp(r.pctLifeM, 0, 100) + '%';
    set('gkTimeNote', '⏰ 授業' + nf(Math.round(r.hoursTotal)) + '時間は、休まずつづけると まる' + nf(r.hoursTotal / 24, 0) + '日分。でも、18さいまでの時間ぜんたいで見ると ' + p1b.toFixed(1) + '% です。ねている時間や、家や外ですごす時間のほうが、ずっと長いのです。');
    const pubTxt = cur.pub == null ? '—' : '約' + nf(Math.round(cur.perUnitPublic)) + '円';
    set('gkPuL', gl + 'の授業 1コマ（' + cur.minutes + '分）あたり'); tw('gkPu', r.perHour, v => '約' + nf(Math.round(v)) + '円'); set('gkPuS', '国・自治体 ' + pubTxt + ' ＋ おうち 約' + nf(Math.round(cur.perUnitFamily)) + '円');
    tw('gkPc', r.perClockHour, v => '約' + nf(Math.round(v)) + '円'); set('gkPcS', '1コマは' + cur.minutes + '分なので ×60÷' + cur.minutes);
    tw('gkPd', r.perDay, v => '約' + nf(Math.round(v)) + '円'); set('gkPdS', '1年分 ÷ ' + cur.days + '日');
    tw('gkPy', r.yearSchool, v => '約' + man(v)); set('gkPyS', (cur.pub == null ? '国・自治体 —' : '国・自治体 ' + man(cur.pub)) + ' ＋ おうち ' + man(cur.familySchool));
    tw('gkCp', r.publicYears ? r.costPublic : null, v => '約' + man(v)); set('gkCpS', r.publicYears === G ? '公立12年分・1人あたり' : r.publicYears ? '公立の' + r.publicYears + '年分だけ（私立の分は数字なし）' : '私立の分は、この調査に数字がありません');
    tw('gkCf', r.costFamilySchool, v => '約' + man(v)); set('gkCfS', '学校教育費＋給食費');
    tw('gkCo', r.costFamilyOut, v => '約' + man(v)); set('gkCoS', '学校の外の活動（全国の平均）');
    set('gkCoinLab', 'コインは ' + gl + '（' + (cur.type === 'pub' ? '公立' : '私立') + '）の1コマ分です');
    set('gkMoneyNote', '💰 ' + gl + 'の教室で受けている1コマの授業には、約' + nf(Math.round(r.perHour)) + '円ぶんのお金が使われている計算です。' + (cur.pub == null ? '（私立は、おうちが出すお金だけで計算しています。国や都道府県からの補助金は入っていません。）' : 'そのうち約' + nf(Math.round(cur.perUnitPublic)) + '円は、国や自治体のお金（もとは税金など）です。') + 'もし1コマ ぼんやりしていたら、約' + nf(Math.round(r.perHour)) + '円ぶんが通りすぎたことに。小学校・中学校の教科書は、これとは別に、国が買ってみんなに無料でくばっています。');
    const key = JSON.stringify([st.grade, st.types]); const tb = $('gkTable');
    if (tb.dataset.k !== key) {
      tb.dataset.k = key;
      tb.innerHTML = '<table><thead><tr><th>学年</th><th>授業</th><th>時間</th><th>国・自治体</th><th>おうち（学校）</th><th>塾・習いごとなど</th><th>1コマあたり</th></tr></thead><tbody>' +
        r.rows.map(q => `<tr class="${q.i === r.grade - 1 ? 'cur' : ''}"><td><b>${q.label}</b>（${q.type === 'pub' ? '公立' : '私立'}）</td><td>${nf(q.units)}コマ</td><td>${nf(q.hours, 1)}時間</td><td>${q.pub == null ? '—' : yen(q.pub)}</td><td>${yen(q.familySchool)}</td><td>${yen(q.familyOut)}</td><td>約${yen(q.perUnit)}</td></tr>`).join('') + '</tbody></table>';
    }
  }

  // ---------- 進める・かく ----------
  function simUi(dt) { T += dt; if (toastUntil >= 0 && T > toastUntil) { toastUntil = -1; $('gkToast').classList.remove('show'); } }
  function drawAll(force, dt) {
    if (dirty) { ui(); dirty = false; }
    if (force || onScreen(rcv)) drawRoad();
    if (force || onScreen(bcv)) drawBlocks(dt);
    if (force || onScreen(ccv)) drawCoin();
    stepTw(dt, force === 'snap');
  }
  let tPrev = performance.now();
  function loop(now) {
    const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now; simUi(dt);
    if (onScreen(rcv)) { if (!walk.started) { walk.started = true; } simWalk(dt); }
    if (onScreen(ccv)) simLesson(dt, false);
    drawAll(false, dt); requestAnimationFrame(loop);
  }

  // ---------- 操作 ----------
  $('gkG').innerHTML = LAB.map((l, i) => `<option value="${i + 1}">${['小学', '中学', '高校'][i < 6 ? 0 : i < 9 ? 1 : 2]}${i < 6 ? i + 1 : i < 9 ? i - 5 : i - 8}年（${l}）</option>`).join('');
  $('gkM').innerHTML = MON.map((m, i) => `<option value="${i}">${m}月</option>`).join('');
  function change(restartWalk) { dirty = true; ui(); dirty = false; les.t = 0; les.landed = 0; if (restartWalk) { blk.p = 0; } }
  $('gkG').addEventListener('change', e => { st.grade = clamp(+e.target.value, 1, G); change(true); });
  $('gkM').addEventListener('change', e => { st.mi = clamp(+e.target.value, 0, 11); change(true); });
  $('gkH').addEventListener('input', e => { st.hpd = clamp(+e.target.value, 4, 11); change(false); });
  $('gkTypes').addEventListener('click', e => { const b = e.target.closest('button[data-v]'); if (!b) return; st.types[b.parentNode.dataset.k] = b.dataset.v; change(true); restart(walk.target); });
  $('gkPlay').addEventListener('click', () => { if (walk.playing) { walk.playing = false; st.paused = true; } else if (walk.s >= walk.target - 1e-6) restart(walk.target); else { walk.playing = true; st.paused = false; } tPrev = performance.now(); dirty = true; });
  $('gkAgain').addEventListener('click', () => restart(G));
  $('gkNow').addEventListener('click', () => restart(Math.max(.02, res.progress)));
  $('gkCtl').addEventListener('click', e => { const b = e.target.closest('button[data-s]'); if (b) { st.speed = +b.dataset.s; dirty = true; } });
  $('gkMode').addEventListener('click', e => { const b = e.target.closest('button[data-m]'); if (b) { st.mode = b.dataset.m; blk.p = 0; dirty = true; } });
  $('gkDrop').addEventListener('click', () => { blk.p = 0; });
  $('gkSound').addEventListener('click', () => { st.sound = !st.sound; dirty = true; if (st.sound) ching(); });

  // ---------- シェア（えらんだ学年などは入れない） ----------
  function shareText() { const a = calc({ types: { e: 'pub', j: 'pub', h: 'pub' } }); return `🏫小1から高3までの授業は、ぜんぶで約${nf(Math.round(a.hoursTotal))}時間（${nf(a.unitsTotal)}コマ）。公立の学校には、国や自治体から1人あたり12年間で約${man(a.costPublic)}が使われています。授業1コマはいくら？🪙`; }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); toast('コピーしました', 1.6); } catch (e) { toast('コピーできませんでした', 1.6); } });

  // ---------- はじめる ----------
  ui(); dirty = false; drawAll(true, 0);
  requestAnimationFrame(loop);
  window.__t = {
    step(s) { const n = Math.max(1, Math.round(s * 60)), dt = s / n; for (let i = 0; i < n; i++) { simUi(dt); simWalk(dt); simLesson(dt, true); blk.p += dt * (st.mode === 'school' ? 70 : 42); } dirty = true; drawAll('snap', 0); },
    set(o) {
      o = o || {};
      if (o.grade != null) st.grade = clamp(Math.round(+o.grade), 1, G);
      if (o.month != null) { const k = MON.indexOf(Math.round(+o.month)); if (k >= 0) st.mi = k; }
      if (o.monthIndex != null) st.mi = clamp(Math.round(+o.monthIndex), 0, 11);
      if (o.types) ['e', 'j', 'h'].forEach(k => { if (o.types[k] === 'pub' || o.types[k] === 'pri') st.types[k] = o.types[k]; });
      if (o.hoursPerDay != null) st.hpd = clamp(+o.hoursPerDay, 4, 11);
      if (o.mode === 'class' || o.mode === 'school') st.mode = o.mode;
      if (o.speed != null && [1, 3].indexOf(+o.speed) >= 0) st.speed = +o.speed;
      if (o.sound != null) st.sound = !!o.sound;
      dirty = true; ui(); dirty = false;
      if (o.restart) restart(o.restart === 'now' ? Math.max(.02, res.progress) : G);
      if (o.walk != null) { walk.s = clamp(+o.walk, 0, G); walk.lastInt = Math.floor(walk.s); walk.playing = false; }
      if (o.playing != null) walk.playing = !!o.playing;
      if (o.blocks != null) blk.p = +o.blocks;
      if (o.lesson != null) { les.t = +o.lesson; les.landed = 0; }
      dirty = true; drawAll('snap', 0);
    },
    get s() {
      const pl = res ? coinPlan() : { n: 0, np: 0 };
      return { grade: st.grade, month: MON[st.mi], monthIndex: st.mi, types: Object.assign({}, st.types), hoursPerDay: st.hpd, mode: st.mode, speed: st.speed, sound: st.sound, T,
        walk: { s: walk.s, target: walk.target, playing: walk.playing }, road: geo ? { cols: geo.cols, rows: geo.rows, narrow: geo.narrow } : null,
        fly: FLY.length, floats: FLOAT.length, petals: PETAL.length, confetti: CONF.length, blocks: blk.p, lesson: { t: les.t, landed: les.landed, coins: pl.n, publicCoins: pl.np },
        toast: toastUntil >= 0 ? $('gkToast').textContent : '', share: shareText(), res };
    },
    calc,
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def data_json():
    return json.dumps(dict(lab=LAB, units=UNITS, mins=MINS, days=DAYS, lunch=LUNCH, fam=FAM, pub=PUB, lifeM=LIFE_M, lifeF=LIFE_F, hpd0=HPD0),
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
    <p class="gk-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  授業: 小 {sum(UNITS[:6]):,} + 中 {sum(UNITS[6:9]):,} + 高 {sum(UNITS[9:]):,} = {UT:,}コマ / {HT:,.2f}時間（小 {H_E:,.2f}・中 {H_J:,.2f}・高 {H_H:,.2f}）")
    print(f"  日数 {A['daysTotal']:,.1f}日 / 給食 {A['lunchTotal']:,}回 / 学校にいる時間（{HPD0}h）{IN_SCHOOL:,.1f}時間")
    print(f"  ぜんぶ公立: おうち {A['costFamily']:,}円（学校 {A['costFamilySchool']:,}・学校外 {A['costFamilyOut']:,}）/ 国・自治体 {A['costPublic']:,}円")
    print(f"  ぜんぶ私立: おうち {B['costFamily']:,}円（学校 {B['costFamilySchool']:,}・学校外 {B['costFamilyOut']:,}）")
    print("  公立の1コマあたり: " + " ".join(f"{LAB[i]} {PU[i]:,.0f}" for i in range(12)))
    print(f"  小5の4月: これまで {EX['hoursDone']:,.2f}時間 / のこり {EX['hoursLeft']:,.2f}時間 / 1コマ {EX['perHour']:,.1f}円 / 1日 {EX['perDay']:,.1f}円 / 60分 {EX['perClockHour']:,.1f}円")
    print(f"  18年 {H18:,.0f}時間のうち 授業 {HT / H18 * 100:.2f}% / 人生 男 {HT / (LIFE_M * YH) * 100:.2f}% 女 {HT / (LIFE_F * YH) * 100:.2f}%")
