# -*- coding: utf-8 -*-
"""先生になったらどうなる？シミュレーター（2026-12-09・リクエスト「先生になったらどうなるか」）
   sims/sensei-ni-nattara/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_sensei_ni_nattara.py
   ① 先生になるまでの道 ② 1日のタイムライン（教室・校庭・職員室のアニメーション） ③ えらぶ場面とメーター
   ④ 1日のまとめ（国の調査の平均とならべる） ⑤ 1年の行事カレンダー。小学校 / 中学校を切りかえられる。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "sensei-ni-nattara"
NAME = "先生になったらどうなる？シミュレーター"
CAT = "仕事・働き方"
TITLE = "先生になったらどうなる？シミュレーター｜小学校・中学校の先生の1日を体験｜シミュラボ"
DESC = ("小学校・中学校の先生になった「1日」を、教室のアニメーションで体験するシミュレーター。朝の会・授業・給食・そうじ・放課後の丸つけや会議まで、"
        "時計が進みます。えらぶ場面で「子どもの理解」「クラスの雰囲気」「先生の元気」「残っている仕事」が動き、最後に国の調査（教員勤務実態調査）の平均とくらべられます。")
OG_T = "先生になったら\nどうなる？"
OG_D = "朝の会、授業、給食、そうじ、放課後の丸つけ。先生の1日を体験して、国の調査の平均とくらべてみよう。"
H1 = "先生になったら<br>どうなる？シミュレーター"
LEAD = ("学校の先生になった「1日」を体験してみましょう。朝の出勤から、朝の会・授業・給食・そうじ・休み時間、放課後の丸つけや会議、退勤まで、時計が進みます。"
        "ところどころで、どうするかをえらびます。正解は1つではありません。")
NOTE = ("💌 このシミュレーターは、リクエスト「先生になったらどうなるか」から作りました。"
        "時間の数字は、文部科学省「教員勤務実態調査（令和4年度）」などの公的な資料の値です。時間割とメーターの動き方は、このページで決めたものです。")

# ---------- 国の調査の値（分）。文部科学省「教員勤務実態調査（令和4年度）集計【確定値】」10・11月・教諭・1日あたり ----------
SV_RAW = {
    "e": dict(zaiko=645, donichi=36, asa=41, shu=253, hojo=20, junbi=76, gakushu=21, seiseki=25, shudan=59, kobetsu=4, bukatsu=3, jidokai=2,
              gyoji=15, kaigi=19, uchi=5, hogosha=6, h28=675),
    "j": dict(zaiko=661, donichi=138, asa=44, shu=196, hojo=23, junbi=83, gakushu=13, seiseki=36, shudan=54, kobetsu=14, bukatsu=37, jidokai=5,
              gyoji=15, kaigi=18, uchi=6, hogosha=9, h28=692),
}
WEEK_MIN = 38 * 60 + 45          # 1週間の正規の勤務時間 38時間45分（同じ資料の注）
SCHOOL = {"e": "小学校", "j": "中学校"}


def group(r):
    g = dict(jugyo=r["shu"] + r["hojo"], junbi=r["junbi"], seiseki=r["seiseki"], shidou=r["asa"] + r["shudan"] + r["kobetsu"] + r["gakushu"],
             kaigi=r["kaigi"] + r["uchi"], gyoji=r["gyoji"] + r["bukatsu"] + r["jidokai"], hogosha=r["hogosha"])
    g["hoka"] = r["zaiko"] - sum(g.values())
    g["zaiko"] = r["zaiko"]
    return g


SV = {k: group(v) for k, v in SV_RAW.items()}
CATS = [("jugyo", "授業", "#2563eb"), ("junbi", "授業の準備", "#0d9488"), ("seiseki", "丸つけ・成績", "#dc2626"),
        ("shidou", "朝の仕事・子どもへの指導", "#f59e0b"), ("kaigi", "会議・打ち合わせ", "#7c3aed"), ("gyoji", "行事・部活など", "#db2777"),
        ("hogosha", "保護者への連絡", "#0891b2"), ("hoka", "そのほか", "#94a3b8")]

# ---------- 標準授業時数（学校教育法施行規則 別表第一・第二の総授業時数）と 1学級の人数の標準 ----------
JISU_E = [850, 910, 980, 1015, 1015, 1015]
JISU_J = [1015, 1015, 1015]
UNIT = {"e": 45, "j": 50}

# ---------- 1日の時間割（このページで決めためやす）。[開始(分), id, 名前, 場面, 動き, 分類, 教科, 仕事] ----------
SEG = {
    "e": [
        [450, "shukkin", "出勤・朝のじゅんび", "class", "prep", "shidou"],
        [490, "toko", "登校", "class", "arrive", "shidou"],
        [505, "asakai", "朝の会", "class", "asakai", "shidou"],
        [525, "p1", "1時間目　国語", "class", "lesson", "jugyo", "kokugo"],
        [570, "b1", "休み時間", "class", "break", "shidou"],
        [575, "p2", "2時間目　算数", "class", "lesson", "jugyo", "sansu"],
        [620, "naka", "中休み", "yard", "yasumi", "shidou"],
        [640, "p3", "3時間目　理科", "class", "lesson", "jugyo", "rika"],
        [685, "b2", "休み時間", "class", "break", "shidou"],
        [690, "p4", "4時間目　体育", "yard", "taiiku", "jugyo"],
        [735, "kyushoku", "給食", "class", "kyushoku", "shidou"],
        [780, "hiru", "昼休み", "yard", "yasumi", "shidou"],
        [800, "souji", "そうじ", "class", "souji", "shidou"],
        [815, "b3", "休み時間", "class", "break", "shidou"],
        [820, "p5", "5時間目　社会", "class", "lesson", "jugyo", "shakai"],
        [865, "b4", "休み時間", "class", "break", "shidou"],
        [870, "p6", "6時間目　総合（学級会）", "class", "lesson", "jugyo", "sogo"],
        [915, "kaeri", "帰りの会", "class", "kaeri", "shidou"],
        [930, "geko", "下校の見送り", "class", "leave", "shidou"],
    ],
    "j": [
        [450, "shukkin", "出勤・朝のじゅんび", "class", "prep", "shidou"],
        [495, "toko", "登校", "class", "arrive", "shidou"],
        [505, "asakai", "朝の会（朝の学活）", "class", "asakai", "shidou"],
        [520, "b0", "休み時間", "class", "break", "shidou"],
        [525, "p1", "1時間目　数学（自分のクラス）", "class", "lesson", "jugyo", "sugaku"],
        [575, "b1", "休み時間", "class", "break", "shidou"],
        [585, "p2", "2時間目　数学（となりのクラス）", "class", "lesson", "jugyo", "sugaku2"],
        [635, "b2", "休み時間", "class", "break", "shidou"],
        [645, "aki1", "3時間目　空き時間（授業の準備）", "staff", "junbi", "junbi", "", ["junbi", 0.7]],
        [695, "b3", "休み時間", "class", "break", "shidou"],
        [705, "p4", "4時間目　数学", "class", "lesson", "jugyo", "sugaku"],
        [755, "kyushoku", "給食", "class", "kyushoku", "shidou"],
        [785, "hiru", "昼休み", "yard", "yasumi", "shidou"],
        [805, "p5", "5時間目　数学", "class", "lesson", "jugyo", "sugaku2"],
        [855, "b4", "休み時間", "class", "break", "shidou"],
        [865, "aki2", "6時間目　空き時間（丸つけ）", "staff", "maru", "seiseki", "", ["maru", 0.7]],
        [915, "souji", "そうじ", "class", "souji", "shidou"],
        [930, "kaeri", "帰りの会（帰りの学活）", "class", "kaeri", "shidou"],
    ],
}
END = {"e": 945, "j": 945}
AFTER = {
    "e": [
        dict(id="kaigi", label="職員会議・学年の打ち合わせ", scene="staff", mode="kaigi", cat="kaigi", dur=45),
        dict(id="maru", label="丸つけ", scene="class", mode="maru", cat="seiseki", by="maru", durs=[50, 25, 0], work=["maru", [0, 0.5, 1]]),
        dict(id="junbi2", label="あしたの授業の準備", scene="staff", mode="junbi", cat="junbi", by="junbi", durs=[60, 30], work=["junbi", [0, 0.45]]),
        dict(id="gyoji", label="行事の準備", scene="staff", mode="gyoji", cat="gyoji", dur=20, work=["gyoji", [0]]),
        dict(id="renraku", label="保護者への連絡", scene="staff", mode="renraku", cat="hogosha", by="renraku", durs=[15, 5], work=["renraku", [0, 0.5]]),
        dict(id="jimu", label="事務・かたづけ", scene="staff", mode="jimu", cat="hoka", dur=10),
    ],
    "j": [
        dict(id="bukatsu", label="部活動", scene="yard", mode="bukatsu", cat="gyoji", dur=75),
        dict(id="kaigi", label="学年の打ち合わせ", scene="staff", mode="kaigi", cat="kaigi", dur=15),
        dict(id="maru", label="丸つけ", scene="staff", mode="maru", cat="seiseki", by="maru", durs=[40, 20, 0], work=["maru", [0, 0.5, 1]]),
        dict(id="junbi2", label="あしたの授業の準備", scene="staff", mode="junbi", cat="junbi", by="junbi", durs=[45, 20], work=["junbi", [0, 0.45]]),
        dict(id="gyoji", label="行事の準備", scene="staff", mode="gyoji", cat="gyoji", dur=10, work=["gyoji", [0]]),
        dict(id="renraku", label="保護者への連絡", scene="staff", mode="renraku", cat="hogosha", by="renraku", durs=[15, 5], work=["renraku", [0, 0.5]]),
        dict(id="jimu", label="事務・かたづけ", scene="staff", mode="jimu", cat="hoka", dur=10),
    ],
}
CAL = [
    (4, "🌸", "入学式・始業式／新しいクラス", "入学式・始業式／新しいクラス"),
    (5, "🏃", "運動会（春にする学校）・面談", "体育祭（春にする学校）・中間テスト"),
    (6, "🏊", "プール開き・授業参観", "期末テスト・部活動の大会"),
    (7, "📋", "通知表・終業式 → 夏休みへ", "通知表・終業式・面談 → 夏休みへ"),
    (8, "🌻", "夏休み（先生は 研修・2学期の準備・休み）", "夏休み（先生は 部活動・研修・準備・休み）"),
    (9, "🎒", "始業式・避難訓練", "始業式・避難訓練"),
    (10, "🎽", "運動会（秋にする学校）・遠足", "文化祭・合唱コンクール"),
    (11, "🎵", "音楽会・学習発表会", "期末テスト・職場体験"),
    (12, "❄️", "通知表・終業式 → 冬休みへ", "通知表・面談・終業式 → 冬休みへ"),
    (1, "🎍", "始業式・書きぞめ", "始業式／3年生は入試のじゅんび"),
    (2, "✏️", "6年生を送る会のじゅんび・授業参観", "学年末テスト／3年生は入試"),
    (3, "🎓", "卒業式・修了式・通知表", "卒業式・修了式・通知表"),
]


def hm(m):
    m = int(round(m))
    return f"{m // 60}時間{m % 60}分" if m % 60 else f"{m // 60}時間"


def hc(m): return f"{m // 60}:{m % 60:02d}"


def day_range(k):
    lo = END[k] + sum(min(a["durs"]) if "durs" in a else a["dur"] for a in AFTER[k])
    hi = END[k] + sum(max(a["durs"]) if "durs" in a else a["dur"] for a in AFTER[k])
    return lo, hi


def jugyo_min(k): return sum((SEG[k][i + 1][0] if i + 1 < len(SEG[k]) else END[k]) - s[0] for i, s in enumerate(SEG[k]) if s[5] == "jugyo")


def timetable(k):
    rows = ""
    segs = SEG[k]
    for i, s in enumerate(segs):
        if s[1].startswith("b"): continue
        t1 = segs[i + 1][0] if i + 1 < len(segs) else END[k]
        rows += f"<tr><td>{hc(s[0])}〜{hc(t1)}</td><td>{s[2]}</td></tr>"
    t = END[k]
    for a in AFTER[k]:
        d = "・".join(f"{x}分" for x in a["durs"]) if "durs" in a else f"{a['dur']}分"
        rows += f"<tr><td>{'放課後' if t == END[k] else '　〃'}</td><td>{a['label']}（{d}{'　※えらび方で変わる' if 'durs' in a else ''}）</td></tr>"
        t += 1
    lo, hi = day_range(k)
    rows += f"<tr><td>{hc(lo)}〜{hc(hi)}</td><td>退勤（えらび方で変わる）</td></tr>"
    return f'<div class="tbl-scroll"><table><thead><tr><th>時間</th><th>{SCHOOL[k]}の先生（このページのめやす）</th></tr></thead><tbody>{rows}</tbody></table></div>'


def survey_table():
    items = [("学校にいた時間（在校等時間）・平日", "zaiko"), ("　〃　土日（1日あたり）", "donichi"), ("授業（主担当）", "shu"), ("授業（補助）", "hojo"), ("授業準備", "junbi"),
             ("成績処理（丸つけなど）", "seiseki"), ("朝の業務", "asa"), ("生徒指導（集団）※給食・そうじ・休み時間の指導など", "shudan"), ("生徒指導（個別）", "kobetsu"),
             ("学習指導（補習・個別の指導など）", "gakushu"), ("学校行事", "gyoji"), ("部活動・クラブ活動", "bukatsu"), ("職員会議・学年会などの会議", "kaigi"),
             ("個別の打ち合わせ", "uchi"), ("保護者・PTA対応", "hogosha")]
    rows = "".join(f"<tr><td>{n}</td><td>{hm(SV_RAW['e'][key]) if SV_RAW['e'][key] >= 60 else str(SV_RAW['e'][key]) + '分'}</td>"
                   f"<td>{hm(SV_RAW['j'][key]) if SV_RAW['j'][key] >= 60 else str(SV_RAW['j'][key]) + '分'}</td></tr>" for n, key in items)
    return ('<div class="tbl-scroll"><table><thead><tr><th>1日あたり（教諭・10〜11月）</th><th>小学校</th><th>中学校</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def group_table():
    rows = ""
    note = {"jugyo": "授業（主担当）＋授業（補助）", "junbi": "授業準備", "seiseki": "成績処理", "shidou": "朝の業務＋生徒指導（集団・個別）＋学習指導",
            "kaigi": "職員会議・学年会などの会議＋個別の打ち合わせ", "gyoji": "学校行事＋部活動・クラブ活動＋児童会・生徒会指導", "hogosha": "保護者・PTA対応",
            "hoka": "学校にいた時間から、上の合計を引いた残り（学年・学級経営、学校経営、事務、研修など）"}
    for key, n, col in CATS:
        rows += f'<tr><td><span class="sn-dot" style="background:{col}"></span>{n}</td><td>{hm(SV["e"][key])}</td><td>{hm(SV["j"][key])}</td><td>{note[key]}</td></tr>'
    return ('<div class="tbl-scroll"><table><thead><tr><th>このページのまとめ方</th><th>小学校</th><th>中学校</th><th>調査のどの項目を足したか</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


E, J = SV_RAW["e"], SV_RAW["j"]
LO_E, HI_E = day_range("e")
LO_J, HI_J = day_range("j")
JE, JJ = jugyo_min("e"), jugyo_min("j")
DAY_MIN = WEEK_MIN / 5

FAQ = [
    ("小学校の先生は、1日に何時間くらい学校にいますか？",
     f"文部科学省の「教員勤務実態調査（令和4年度）」では、小学校の教諭が平日に学校にいた時間（在校等時間）は、平均で1日{hm(E['zaiko'])}でした。中学校は{hm(J['zaiko'])}です。"
     f"10〜11月の調査で、ひとりひとり、学校によっても ちがいます。"),
    ("先生は、授業のほかに どんな仕事をしていますか？",
     f"同じ調査では、小学校の教諭の平日1日のうち、授業（主担当）が{hm(E['shu'])}、授業準備が{hm(E['junbi'])}、成績処理（丸つけなど）が{E['seiseki']}分、朝の業務が{E['asa']}分、"
     f"給食・そうじ・休み時間などの指導（生徒指導・集団）が{E['shudan']}分、会議が{E['kaigi']}分などでした。"),
    ("先生になるには、どうすればいいですか？",
     "大学や短期大学などの「教職課程」で必要な単位をとって卒業し、都道府県の教育委員会から教員免許状をもらいます。小学校・中学校の免許には、7日間以上の介護等体験も必要です。"
     "公立の学校の先生になるには、そのあと、都道府県や指定都市の教育委員会などが行う採用試験（採用選考）を受けます。"),
    ("小学校と中学校の先生は、何がちがいますか？",
     f"小学校は、担任の先生が多くの教科を教えます（高学年では、教科ごとに先生がかわる学校もあります）。中学校は、教科ごとに先生がかわり、放課後に部活動があります。"
     f"調査では、平日の授業（主担当）は小学校{hm(E['shu'])}・中学校{hm(J['shu'])}、部活動・クラブ活動は小学校{E['bukatsu']}分・中学校{J['bukatsu']}分でした。"),
    ("1クラスの人数は、何人までですか？",
     "国の法律（義務標準法）で決められた、公立学校の1学級の人数の標準は、小学校が35人です。中学校は40人から35人に引き下げられ、令和8年度は1年生、令和9年度は2年生まで、令和10年度に全学年が35人になります。"
     "都道府県によっては、もっと少ない人数にしているところもあります。"),
    ("このシミュレーターのメーターは、本当の数字ですか？",
     "いいえ。「子どもの理解」「クラスの雰囲気」「先生の元気」「残っている仕事」のメーターと、その動き方は、ゲームとして このページで置いた値です。"
     "どれをえらんでも、良いところと、むずかしいところがあるようにしています。国の調査の値を使っているのは、最後の「まとめ」のくらべる数字です。"),
]
REL = [("saiten-jikan", "✍️", "採点時間シミュレーター"), ("kinmu-jikan", "⏱", "勤務時間 計算"), ("kid-gakushu-jikan", "📚", "家庭学習時間の目安シミュレーター"),
       ("jibun-jishushitsu", "🪑", "自分だけの自習室を作る"), ("chikyu-10bai", "🌍", "地球が10倍の大きさになったらシミュレーター")]

ARTICLE = f"""
<h2>このシミュレーターでできること</h2>
<p>小学校（または中学校）の先生になって、朝の出勤から退勤までの「1日」を体験します。教室・校庭・職員室のようすがアニメーションで動き、時計が進みます。とちゅうで何回か、どうするかをえらぶ場面があります。えらび方で、4つのメーターと、学校を出る時間が変わります。1日が終わると、授業の時間・授業以外の仕事の時間・学校にいた時間を、国の調査の平均とならべて見られます。</p>
<p><b>正解は1つではありません。</b>本当の先生も、子どもたちや そのときのようすを見ながら、そのたびに考えてえらんでいます。</p>

<h2>先生になるまでの道</h2>
<ol>
<li><b>大学などの教職課程で学ぶ</b>：先生になるための授業（教職課程）がある大学・短期大学などで、必要な単位をとって卒業します。小学校・中学校の一種免許状（大学卒業ていど）では、67単位以上が必要です。学校で実際に教える「教育実習」もあります。小学校・中学校の免許には、7日間以上の「介護等体験」も必要です。</li>
<li><b>教員免許状をもらう</b>：免許状をわたすのは、都道府県の教育委員会です。ふつうの免許状には、専修（大学院）・一種（大学）・二種（短期大学）の3つがあり、教えられる はんいは同じです。</li>
<li><b>採用試験を受ける</b>：公立の学校の先生になるには、都道府県や指定都市の教育委員会などが行う採用試験（採用選考）を受けます。私立の学校は、学校ごとに採用します。</li>
<li><b>学校へ</b>：合格すると、学校に配属されて、先生としての1年目が始まります。</li>
</ol>

<h2>このページの時間割（めやす）</h2>
<p>時間割は、学校や学年、曜日によってちがいます。下の表は、このページで決めた<b>めやす</b>です。授業1コマの長さ（小学校45分・中学校50分）は、国の決まり（学校教育法施行規則）の「1単位時間」に合わせています。</p>
{timetable("e")}
<p>このページの小学校の先生は、6コマすべて（{hm(JE)}）を教えます。放課後の仕事の長さは、えらび方で変わり、学校にいる時間は{hm(LO_E - 450)}〜{hm(HI_E - 450)}になります。</p>
{timetable("j")}
<p>このページの中学校の先生は、数学の先生で、6コマのうち4コマ（{hm(JJ)}）を教えます。残りの2コマは「空き時間」で、授業の準備や丸つけをします。学校にいる時間は{hm(LO_J - 450)}〜{hm(HI_J - 450)}になります。</p>

<h2>国の調査では、先生の1日は こうなっている</h2>
<p>文部科学省は、令和4年度に「教員勤務実態調査」を行いました。小学校1,200校・中学校1,200校などの先生に、連続する7日間、何にどれだけ時間を使ったかを記録してもらった調査です。下の表は、10・11月の「教諭」（主幹教諭・指導教諭をふくむ）の1日あたりの平均です（1分未満は切り捨て）。</p>
{survey_table()}
<p>平日に学校にいた時間は、小学校で{hm(E['zaiko'])}、中学校で{hm(J['zaiko'])}でした。前の調査（平成28年度）の{hm(E['h28'])}・{hm(J['h28'])}より、それぞれ{E['h28'] - E['zaiko']}分・{J['h28'] - J['zaiko']}分 短くなりましたが、文部科学省は「依然として長時間勤務の教師が多い状況」としています。先生の決められた勤務時間は1週間に38時間45分で、5日で割ると1日{hm(DAY_MIN)}です。</p>
<p>夏休みのある8月は ようすがちがいます。同じ調査では、8月の平日20日のうち、決められた時間どおり働いた日は、小学校で平均5.6日、中学校で8.4日でした（残りは、年休などの休みや、一部だけ休んだ日です）。</p>
<p>シミュレーターの「まとめ」では、調査の項目を、下のようにまとめ直して、あなたの1日とならべています。</p>
{group_table()}

<h2>授業の数は、国の決まりがある</h2>
<p>1年間に何コマ授業をするかの標準（標準授業時数）は、学校教育法施行規則で決められています。</p>
<div class="tbl-scroll"><table><thead><tr><th>学年</th><th>小1</th><th>小2</th><th>小3</th><th>小4</th><th>小5</th><th>小6</th><th>中1</th><th>中2</th><th>中3</th></tr></thead>
<tbody><tr><td>1年間の授業のコマ数</td>{"".join(f"<td>{v}</td>" for v in JISU_E + JISU_J)}</tr></tbody></table></div>
<p>1コマは、小学校が45分、中学校が50分です。たとえば小学4年生の1015コマは、45分 × 1015 ＝ {1015 * 45:,}分（約{1015 * 45 / 60:.0f}時間）になります。</p>

<h2>1クラスの人数</h2>
<p>公立の小学校・中学校の1クラスの人数の標準は、法律（公立義務教育諸学校の学級編制及び教職員定数の標準に関する法律）で決められています。小学校は35人です。中学校は、令和8年4月から、40人を35人に引き下げることになりました（令和8年度は1年生、令和9年度は2年生まで、令和10年度に3年生まで）。シミュレーターの教室の絵は、見やすいように24人でかいています。</p>

<h2>大変なことと、やりがい</h2>
<ul>
<li><b>大変なこと</b>：授業をしながら、たくさんの子どものようすを同時に見ること。授業のあとに、丸つけ・授業の準備・会議・行事の準備・保護者への連絡などが続くこと。調査でも、学校にいる時間は長くなっています。</li>
<li><b>やりがい</b>：「わかった！」という顔を目の前で見られること。4月にはできなかったことが、3月にはできるようになっていく、その1年をいっしょにすごせること。行事をやりとげたときのクラスのよろこびを、いっしょに味わえること。</li>
</ul>
<p>国や学校では、先生の仕事を見直したり、先生の仕事を助ける人を学校に置いたりして、先生が子どもと向き合う時間をふやす取り組みが進められています。</p>

<h2>メーターについて（ゲームとして置いた値）</h2>
<ul>
<li>4つのメーター（子どもの理解・クラスの雰囲気・先生の元気・残っている仕事）は、<b>ゲームとして このページで置いた値</b>です。国の調査の数字ではありません。</li>
<li>「先生の元気」は時間がたつと少しずつ下がり、給食で少しもどります。「子どもの理解」は、授業のあいだ少しずつ上がります。</li>
<li>「残っている仕事」は、丸つけ・授業の準備・行事の準備・保護者への連絡の4つを足したものです。放課後にその仕事をすると、へっていきます。</li>
<li>どの選び方にも、上がるメーターと下がるメーターがあるようにしています。点数の高い・低いで、良い先生かどうかが決まるわけではありません。</li>
</ul>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>時間割、放課後の仕事の順番と長さ（丸つけ50分など）は、このページで決めためやすです。本当は、日によって、学校によって、大きくちがいます。</li>
<li>先生には、勤務時間のとちゅうに休けい時間が決められていますが、このページの1日には入れていません。</li>
<li>家に持ち帰った仕事の時間は、「学校にいた時間」に入れていません（調査でも、べつに集計されています）。</li>
<li>小学校は、ひとりの担任がすべての授業をすることにしています。本当は、音楽や理科などを ほかの先生が教えることもあります。</li>
<li>中学校は、数学の先生で、学級担任と部活動の顧問をしていることにしています。部活動は、地域のクラブなどに移す取り組みも進んでいます。</li>
<li>窓の外の明るさは、調査と同じ秋（10〜11月ごろ）のめやすでかいています。</li>
<li>行事カレンダーは、よくある例です。運動会の時期、通知表の回数（3学期制・2学期制）などは、学校や地域でちがいます。</li>
<li>お給料の金額は、このページでは あつかっていません。</li>
</ul>
"""

REFS = [
    "文部科学省「教員勤務実態調査（令和4年度）集計【確定値】」（令和6年4月公表） https://www.mext.go.jp/content/20240404-mxt_zaimu01-100003067-1.pdf "
    f"（教諭の1日あたりの在校等時間：平日 小学校10:45・中学校11:01、土日 小学校0:36・中学校2:18／10・11月の業務内容別の在校等時間／1週間あたりの正規の勤務時間38時間45分／8月の勤務日数。調査対象は小学校1,200校・中学校1,200校・高等学校300校のフルタイムの常勤教員）",
    "文部科学省「教員勤務実態調査（令和４年度）【速報値】について」 https://www.mext.go.jp/b_menu/houdou/mext_01232.html （調査の案内ページ）",
    "文部科学省 中央教育審議会 教育課程部会（第124回・令和3年6月28日）資料4「標準授業時数について」 https://www.mext.go.jp/content/20210629-mxt_kyoiku01-000016453_4.pdf "
    "（学校教育法施行規則に定める標準授業時数：小学校 850・910・980・1015・1015・1015、中学校 各学年1015／1単位時間は小学校45分・中学校50分）",
    "学校教育法施行規則（昭和22年文部省令第11号）第51条・別表第一、第73条・別表第二 https://laws.e-gov.go.jp/law/322M40000080011",
    "文部科学省「公立義務教育諸学校の学級編制及び教職員定数の標準に関する法律の一部を改正する法律等の施行について（通知）」（令和8年4月1日・8文科初第32号） "
    "https://www.mext.go.jp/content/20260408-mxt_syoto01-000044454_04.pdf （中学校の学級編制の標準を40人から35人に。令和8年度は中学1年、令和9年度は2年まで、令和10年度に全学年。小学校の35人学級は令和7年度に完成）",
    "文部科学省「教員免許状に関するQ&A」 https://www.mext.go.jp/a_menu/shotou/kyoin/main13_a2.htm （教職課程での単位修得、免許状の授与は都道府県の教育委員会、専修・一種・二種、一種免許状は67単位以上、7日間以上の介護等体験）",
    "文部科学省「公立学校教員採用選考」 https://www.mext.go.jp/a_menu/shotou/senkou/1243155.htm （採用選考は、67の都道府県・指定都市教育委員会と大阪府豊能地区教職員人事協議会が実施）",
    "時間割（朝7時30分に出勤、放課後の仕事の長さなど）と、4つのメーターの動き方は、このページで決めためやす・ゲームとして置いた値です。公的な統計の値ではありません。",
]

STAGE = r"""
<style>
.panel h2.sn-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.sn-h:first-of-type{margin-top:4px}
.sn-sw{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin:0 0 10px}
.sn-sw button{border:1.5px solid var(--line);background:#fff;border-radius:12px;padding:6px;font:inherit;font-size:14px;font-weight:800;cursor:pointer;color:var(--ink);min-height:42px}
.sn-sw button.on{background:#14532d;border-color:#14532d;color:#fff}
#snStage{position:relative;border-radius:14px;overflow:hidden;background:#fff;border:1px solid var(--line)}
#snCvWrap{position:relative;background:#0f172a}
#snMain{display:block;width:100%;aspect-ratio:16/10;touch-action:pan-y}
#snStage:fullscreen{display:flex;flex-direction:column;border-radius:0;border:0;overflow:auto}
#snStage:fullscreen #snCvWrap{flex:1;min-height:0;display:flex}
#snStage:fullscreen #snMain{flex:1;aspect-ratio:auto;min-height:0;height:100%}
#snStage.sn-fs{position:fixed;inset:0;z-index:9999;display:flex;flex-direction:column;border-radius:0;border:0;overflow:auto}
#snStage.sn-fs #snCvWrap{flex:1;min-height:0;display:flex}
#snStage.sn-fs #snMain{flex:1;aspect-ratio:auto;min-height:0;height:100%}
.sn-ov{position:absolute;right:8px;top:8px;display:flex;gap:6px;z-index:2}
.sn-ov button{border:0;border-radius:999px;background:rgba(15,23,42,.72);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;cursor:pointer;min-height:36px}
.sn-meters{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;padding:10px 10px 4px}
.sn-m{min-width:0;position:relative}
.sn-m .t{display:flex;justify-content:space-between;align-items:baseline;gap:4px;font-size:12px;font-weight:800;color:var(--ink);white-space:nowrap}
.sn-m .t b{font-variant-numeric:tabular-nums;font-size:14px}
.sn-m .bar{height:12px;border-radius:999px;background:#eef2f7;overflow:hidden;margin-top:3px}
.sn-m .bar i{display:block;height:100%;width:50%;border-radius:999px;transition:background .4s}
.sn-m .dl{position:absolute;right:2px;top:15px;font-size:12.5px;font-weight:900;opacity:0;pointer-events:none;background:#fff;border-radius:999px;padding:0 7px;line-height:18px;box-shadow:0 1px 5px rgba(0,0,0,.25)}
.sn-m .dl.go{animation:snUp 1.8s ease-out}
@keyframes snUp{0%{opacity:0;transform:translateY(8px)}15%{opacity:1}70%{opacity:1}100%{opacity:0;transform:translateY(-16px)}}
.sn-box{margin:6px 10px 10px;border:1.5px solid var(--line);border-radius:14px;padding:10px 12px;min-height:168px;background:#fffdf7}
.sn-box.ask{border-color:#f59e0b;background:#fffbeb;box-shadow:0 0 0 3px rgba(245,158,11,.18)}
.sn-box .tt{font-weight:900;font-size:15px;margin:0 0 4px;line-height:1.5}
.sn-box .tx{font-size:14px;line-height:1.75;margin:0 0 8px}
.sn-box .last{font-size:13px;line-height:1.7;color:var(--ink-2);margin:6px 0 0;border-top:1px dashed var(--line);padding-top:6px}
.sn-opts{display:grid;gap:6px}
.sn-opts button{border:1.5px solid #d6a23a;background:#fff;border-radius:12px;padding:9px 12px;font:inherit;font-size:14px;font-weight:800;cursor:pointer;color:var(--ink);min-height:44px;text-align:left;line-height:1.45}
.sn-opts button:hover{background:#fef3c7}
.sn-hint{font-size:12.5px;color:var(--ink-2);margin:6px 0 0}
.sn-ctrl{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 4px}
.sn-ctrl .btn{width:auto;padding:10px 16px;min-height:44px}
.sn-note{font-size:13.5px;color:var(--ink);background:#f0fdf4;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7}
.sn-wait{font-size:14px;color:var(--ink-2);background:#f8fafc;border:1px dashed var(--line);border-radius:12px;padding:14px;text-align:center}
.sn-cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:10px}
.sn-cards div{background:#f0fdf4;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.sn-cards span{display:block;font-size:12px;color:var(--ink-2);font-weight:700}
.sn-cards b{display:block;font-size:17px;color:#14532d;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0}
.sn-cards small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.5}
#snSum{display:block;width:100%;aspect-ratio:16/7;margin-top:10px}
.sn-leg{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:12px;color:var(--ink-2);margin:6px 0 0}
.sn-dot{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;vertical-align:-1px}
.sn-msg{font-size:14.5px;line-height:1.8;background:#fffbeb;border-radius:12px;padding:10px 14px;margin:10px 0 0}
.sn-cal{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px}
.sn-cal div{border:1.5px solid var(--line);border-radius:12px;padding:7px 8px;background:#fff;min-width:0;transition:transform .4s,box-shadow .4s,border-color .4s,background .4s}
.sn-cal div.on{border-color:#16a34a;background:#f0fdf4;transform:translateY(-3px);box-shadow:0 6px 14px rgba(22,163,74,.18)}
.sn-cal b{display:block;font-size:13px}
.sn-cal span{display:block;font-size:12px;line-height:1.5;color:var(--ink-2);overflow-wrap:anywhere}
.article .seo-refs li{overflow-wrap:anywhere}
.article table td,.article table th{font-size:13.5px}
@media (max-width:760px){.sn-meters{grid-template-columns:repeat(2,minmax(0,1fr))}.sn-cal{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:640px){#snMain{aspect-ratio:1/1.02}#snSum{aspect-ratio:4/3}.sn-cards{grid-template-columns:1fr}.sn-cal{grid-template-columns:repeat(2,minmax(0,1fr))}
 .sn-ctrl .btn{padding:10px 12px;font-size:13.5px}.sn-box{min-height:236px}.sn-ov button{padding:8px 10px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div class="sn-sw" id="snSw">
      <button type="button" data-s="e">🎒 小学校の先生</button>
      <button type="button" data-s="j">📐 中学校の先生</button>
    </div>

    <h2 class="sn-h">先生の1日</h2>
    <div id="snStage">
      <div id="snCvWrap">
        <canvas id="snMain" aria-label="先生の1日のアニメーション。教室・校庭・職員室のようすと時計"></canvas>
        <div class="sn-ov"><button type="button" id="snSnd" aria-pressed="false">🔕 音</button><button type="button" id="snFs">⛶ 全画面</button></div>
      </div>
      <div class="sn-meters" id="snMeters">
        <div class="sn-m" data-k="rikai"><div class="t"><span>💡 子どもの理解</span><b>50</b></div><div class="bar"><i style="background:#2563eb"></i></div><span class="dl"></span></div>
        <div class="sn-m" data-k="fun"><div class="t"><span>😊 クラスの雰囲気</span><b>50</b></div><div class="bar"><i style="background:#f59e0b"></i></div><span class="dl"></span></div>
        <div class="sn-m" data-k="genki"><div class="t"><span>💪 先生の元気</span><b>100</b></div><div class="bar"><i style="background:#16a34a"></i></div><span class="dl"></span></div>
        <div class="sn-m" data-k="shigoto"><div class="t"><span>📚 残っている仕事</span><b>80</b></div><div class="bar"><i style="background:#dc2626"></i></div><span class="dl"></span></div>
      </div>
      <div class="sn-box" id="snBox" aria-live="polite"></div>
    </div>
    <div class="sn-ctrl">
      <button class="btn btn-primary" id="snPlay" type="button">⏸ 一時停止</button>
      <button class="btn btn-ghost" id="snSpd" type="button">⏩ 早送り ×1</button>
      <button class="btn btn-ghost" id="snRe" type="button">🔁 最初から</button>
    </div>
    <p class="sn-hint">メーターの動き方は、ゲームとして このページで置いた値です。正解は1つではありません。</p>

    <h2 class="sn-h">1日のまとめ（国の調査の平均とくらべる）</h2>
    <div id="snWait" class="sn-wait">1日が終わると、ここに まとめが出ます。</div>
    <div id="snRes" style="display:none">
      <div class="sn-cards">
        <div><span>授業の時間</span><b id="snR1"></b><small id="snR1s"></small></div>
        <div><span>授業以外の仕事の時間</span><b id="snR2"></b><small id="snR2s"></small></div>
        <div><span>学校にいた時間</span><b id="snR3"></b><small id="snR3s"></small></div>
      </div>
      <canvas id="snSum" aria-label="あなたの1日と、国の調査の平均の、時間の内わけのグラフ"></canvas>
      <div class="sn-leg" id="snLeg"></div>
      <p class="sn-msg" id="snMsg"></p>
      <p class="sn-hint">国の調査：文部科学省「教員勤務実態調査（令和4年度）」確定値。10・11月の平日、教諭の1日あたりの平均です。項目のまとめ方は、下の記事に書いています。</p>
    </div>

    <h2 class="sn-h">1年の行事カレンダー（よくある例）</h2>
    <div class="sn-cal" id="snCal"></div>
    <p class="sn-hint">行事の時期や回数は、学校や地域でちがいます。先生は、ふだんの授業をしながら、行事の準備も進めています。</p>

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
  const ss = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const ease = t => t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  const hsh = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
  const tri = v => { const f = v - Math.floor(v); return f < .5 ? f * 2 : 2 - f * 2; };

  // ---------- データ（時間割はこのページのめやす。SV は文部科学省「教員勤務実態調査（令和4年度）」確定値をまとめ直した分） ----------
  const SEG = __SEG__, END = __END__, AFTER = __AFTER__, SV = __SV__, CATS = __CATS__, CAL = __CAL__;
  const T0 = 450, TASK0 = { maru: 34, junbi: 28, gyoji: 10, renraku: 8 }, SPEEDS = [1, 3, 8], MPS = 3, INTRO = 13;
  const MKEY = ['rikai', 'fun', 'genki'], MNAME = { rikai: '子どもの理解', fun: 'クラスの雰囲気', genki: '先生の元気', shigoto: '残っている仕事' }, MICON = { rikai: '💡', fun: '😊', genki: '💪', shigoto: '📚' };
  const BOARD = {
    asa: ['きょうの めあて', 'あいさつを 自分から', '日直：◯◯さん'], kokugo: ['めあて', '気持ちを 読みとろう', 'だれが・いつ・どうした'], sansu: ['めあて', '面積の もとめ方', 'たて × よこ ＝ ？'],
    rika: ['めあて', '水の すがた', 'あたためると…？'], shakai: ['めあて', 'ごみの ゆくえ', 'もえるごみ → ？'], sogo: ['学級会', 'お楽しみ会の 計画', '① ② ③ 多数決'],
    sugaku: ['めあて', '比例の グラフ', 'y ＝ 3x'], sugaku2: ['めあて', '比例の 式', 'y ＝ ax'], kaeri: ['あしたの 連絡', '・持ちもの', '・宿題'],
    kaigi: ['きょうの 話し合い', '・行事の かかり', '・来週の 予定', '・安全点検'], yotei: ['今週の 予定', '月　火　水　木　金', '行事・会議・出張'],
  };
  const NARR = {
    shukkin: '朝の学校は しずか。教室の窓をあけて、1日の じゅんびをします。', toko: '子どもたちが 登校してきました。「おはようございます！」',
    asakai: '朝の会。ひとりずつ名前をよんで、元気かどうかを たしかめます（健康観察）。',
    lesson: '黒板に めあてを書いて、授業スタート。質問をして、手が挙がるのを待ち、ノートを見て回ります。子どもたち ひとりひとりの ようすを見るのも、大事な仕事です。',
    taiiku: '校庭で 体育。けががないように気をつけながら、いっしょに 体を動かします。', break: '休み時間。黒板を消して、次の授業の じゅんびをします。',
    naka: '中休み。校庭は 子どもたちの声で いっぱいです。', hiru: '昼休み。校庭や教室で、子どもたちが 思い思いに すごします。先生は 安全を見守ります。',
    kyushoku: '給食。当番が配るのを手伝って、みんなで「いただきます」。食べるようすや、アレルギーにも 気をくばります。',
    souji: 'そうじの時間。つくえを下げて、ほうきで はき、ぞうきんで ふきます。先生も いっしょに そうじします。',
    kaeri: '帰りの会。あしたの連絡をして、「さようなら」。', geko: '下校。子どもたちを 見送ります。教室が 急に しずかになりました。',
    kaigi: '職員室で 話し合い。行事のかかりや、気になることを、先生どうしで 相談します。', maru: '丸つけ。まちがいの多い問題を見つけて、あしたの授業に 生かします。',
    junbi2: 'あしたの授業の準備。どんな質問をするか、黒板に何を書くかを 考えます。', gyoji: '行事の準備。かかりの仕事を 少しずつ進めます。',
    renraku: '保護者への連絡。子どもの がんばりや、気になることを 伝えます。', jimu: '書類を かたづけて、あしたの持ちものを たしかめます。もうすぐ 退勤です。',
    aki1: '授業のない「空き時間」。職員室で、次の授業の準備をします。', aki2: '授業のない「空き時間」。小テストの 丸つけを進めます。',
    bukatsu: '放課後は 部活動。けががないように 見守りながら、練習を進めます。',
  };
  const EVD = {
    asa: { title: '朝の時間、何をする？', text: '学校に つきました。子どもたちが来るまで、少し時間があります。', opts: [
      { t: '黒板に めあてを書いて、授業の準備をする', d: [5, 0, -2], task: { junbi: -6 }, say: '1時間目を スムーズに始められそうです。' },
      { t: '教室で 子どもたちをむかえて、ひとりずつ声をかける', d: [0, 6, -2], say: '「おはよう！」元気のない子に、早く気づけました。' },
      { t: '職員室で お茶を飲んで、ひと息つく', d: [0, 0, 6], say: '落ち着いて 1日を始められます。' }] },
    te: { title: 'だれも 手を挙げない…', text: '「わかる人？」と聞きましたが、教室は しーん。どうする？', opts: [
      { t: '前の席の子を 指名する', d: [4, -3, 0], say: '答えは出ました。でも、ドキドキした子も いたかもしれません。' },
      { t: '30秒、だまって待つ', d: [3, 2, -1], say: '少しずつ 手が挙がりました。待つのも、先生の仕事です。' },
      { t: 'となりの人と 話し合う時間をとる', d: [2, 5, -1], task: { junbi: 2 }, say: '教室が にぎやかになり、そのあと 手が挙がりました。授業は少し おくれました。' }] },
    yasumi: { title: '休み時間、どう すごす？', text: '子どもたちは 外へ かけ出していきました。先生は どうする？', opts: [
      { t: '校庭で いっしょに あそぶ', d: [0, 7, -6], say: 'おにごっこで 全力ダッシュ。子どもたちは大よろこび、先生は ヘトヘトです。' },
      { t: '教室で 丸つけを進める', d: [0, -1, -2], task: { maru: -8 }, say: '放課後の仕事が 少しへりました。' },
      { t: '元気のない子の 話を聞く', d: [1, 5, -2], say: '「あのね、先生…」話してくれて、表情が 明るくなりました。' }] },
    kenka: { title: '言い合いが 起きた', text: '休み時間のあと、2人が「ボールの順番」のことで 言い合いをしています。もう 授業の時間です。', opts: [
      { t: 'ろうかで、2人の話を 順番に聞く', d: [-3, 5, -3], say: '2人とも 言いたいことを言えて、なかなおり。授業は 5分おくれました。' },
      { t: 'クラスみんなで「どうしたらいいか」話し合う', d: [-4, 7, -2], task: { junbi: 3 }, say: 'みんなで ルールを決めました。授業は進みませんでしたが、クラスの力になりました。' },
      { t: '「昼休みに ゆっくり聞くね」と約束して、授業を始める', d: [3, -1, -1], say: '授業は 予定どおり。約束どおり、あとで 2人の話を聞きました。' }] },
    kyushoku: { title: '給食の時間、どう すごす？', text: 'みんなで「いただきます」。先生も 同じ給食を食べます。', opts: [
      { t: '子どもたちと おしゃべりしながら 食べる', d: [0, 4, 3], say: '好きな食べ物の話で もり上がりました。' },
      { t: '早く食べて、連絡帳に 返事を書く', d: [0, -1, -3], task: { renraku: -4 }, say: '放課後の仕事は へりましたが、ゆっくり 味わえませんでした。' },
      { t: '食べるのが ゆっくりな子の そばで食べる', d: [0, 3, 1], say: '「もう少しで 食べ終わるね」安心して 食べられたようです。' }] },
    wakaran: { title: 'まだ わかっていない子がいる', text: 'ノートを見て回ると、手が止まっている子が 何人かいます。どうする？', opts: [
      { t: 'みんなを止めて、ちがう説明を もう一度する', d: [7, 0, -3], task: { junbi: 3 }, say: '「あ、そういうことか！」の声。予定より 進みませんでした。' },
      { t: '予定どおり進んで、宿題で おぎなう', d: [-2, -1, 0], task: { maru: 6 }, say: '授業は 予定どおり。丸つけする宿題が ふえました。' },
      { t: 'わかった子が「ミニ先生」になって 教え合う', d: [4, 4, -1], say: '教える子も、教わる子も、いい顔をしています。' }] },
    bukatsu: { title: '部活動、どう かかわる？', text: '放課後は 部活動の時間です。先生は 顧問をしています。', opts: [
      { t: 'いっしょに 体を動かして 教える', d: [0, 5, -6], say: 'いっしょに走って、生徒は うれしそう。先生は 汗びっしょりです。' },
      { t: '安全を見守りながら、声をかける', d: [0, 2, -2], say: 'けがもなく、練習が 終わりました。' },
      { t: '練習メニューを 生徒と相談して決める', d: [0, 4, -3], say: '自分たちで決めた練習に、生徒は 真剣に取り組みました。' }] },
    maru: { title: '丸つけ、いつ やる？', text: 'テストと 宿題の 丸つけが 残っています。', opts: [
      { t: '今日のうちに 全部やる', d: [3, 0, -6], say: '全員分に ひとことも書けました。帰りは おそくなります。' },
      { t: '半分だけやって、残りは あした', d: [1, 0, -3], say: '半分 終わりました。残りは あしたの 空いた時間に。' },
      { t: '家に 持ち帰る', d: [0, 0, -2], say: '早く 学校を出られます。でも、家でする仕事は「学校にいた時間」に入りません。' }] },
    junbi: { title: 'あしたの授業の準備、どこまで やる？', text: 'あしたも 授業があります。準備は、やろうと思えば いくらでも できます。', opts: [
      { t: '実験や プリントまで、しっかり準備する', d: [6, 1, -5], say: 'あしたの授業が 楽しみになりました。時間は かかりました。' },
      { t: '教科書を読んで、流れだけ決める', d: [2, 0, -2], say: '大事なところだけ おさえました。' }] },
    renraku: { title: 'おうちの人に 伝えたいことがある', text: 'きょう、発表を がんばった子がいました。おうちの人にも 伝えたい。', opts: [
      { t: 'きょうのうちに 電話する', d: [0, 4, -2], say: '「家でも ほめます！」おうちの人も うれしそうでした。' },
      { t: 'あした、連絡帳で 伝える', d: [0, 2, 0], say: 'メモを書いて、あしたの朝 わたす じゅんびをしました。' }] },
  };
  const EVO = {
    e: [['asa', 'shukkin', 0], ['te', 'p1', 18], ['yasumi', 'naka', 0], ['kenka', 'p3', 0], ['kyushoku', 'kyushoku', 12], ['wakaran', 'p5', 27], ['maru', 'maru', 0], ['junbi', 'junbi2', 0], ['renraku', 'renraku', 0]],
    j: [['asa', 'shukkin', 0], ['te', 'p1', 20], ['kenka', 'p4', 0], ['kyushoku', 'kyushoku', 10], ['yasumi', 'hiru', 0], ['wakaran', 'p5', 30], ['bukatsu', 'bukatsu', 0], ['maru', 'maru', 0], ['junbi', 'junbi2', 0], ['renraku', 'renraku', 0]],
  };
  const INTRO_TX = ['🎓 大学や短期大学などの「教職課程」で、先生になるための勉強をします。', '🏫 学校で 実際に子どもたちに教える「教育実習」に行きます。',
    '📜 必要な単位をとって卒業すると、都道府県の教育委員会から「教員免許状」をもらえます。', '📝 公立の学校の先生になるには、都道府県などの「採用試験」を受けます。', '🎉 合格！ きょうから、あなたは先生です。'];

  // ---------- 状態 ----------
  const st = {}, an = { T: 0, dt: 1 / 60, md: {}, tx: .5, ty: .13, chime: 0, fade: 0, sumP: 0, key: '', lastBoard: null, cal: -1, chimeTxt: '' };
  let plan = [], planEnd = 0, boxKey = '';
  const K = s => st.school === 'j' ? s.replace(/子どもたち/g, '生徒たち').replace(/子ども/g, '生徒') : s;
  const clock = m => { m = Math.round(m); return Math.floor(m / 60) + ':' + String(m % 60).padStart(2, '0'); };
  const hmS = m => { m = Math.round(m); const h = Math.floor(m / 60), r = m % 60; return h ? (r ? h + '時間' + r + '分' : h + '時間') : r + '分'; };
  const shigoto = () => { const t = st.tasks; return t.maru + t.junbi + t.gyoji + t.renraku; };

  function reset(school) {
    Object.assign(st, { school: school === 'j' ? 'j' : 'e', phase: 'intro', introT: 0, t: T0, paused: false, pending: null, ei: 0, ch: {}, m: { rikai: 50, fun: 50, genki: 100 },
      tasks: Object.assign({}, TASK0), w0: {}, cat: {}, last: null, sum: null, cur: '' });
    if (st.sp == null) st.sp = 0;
    buildPlan(); an.sumP = 0; an.fade = 0; an.chime = 0; an.lastBoard = null; boxKey = '';
    an.md = { rikai: 50, fun: 50, genki: 100, shigoto: shigoto() };
    $('snRes').style.display = 'none'; $('snWait').style.display = '';
    document.querySelectorAll('#snSw button').forEach(b => b.classList.toggle('on', b.dataset.s === st.school));
    calBuild(); ctrlUi(); renderBox();
  }
  function catOf(id, cat) {
    if (id === 'shukkin') return st.ch.asa === 0 ? 'junbi' : st.ch.asa === 2 ? 'hoka' : cat;
    if ((st.school === 'e' && id === 'naka') || (st.school === 'j' && id === 'hiru')) return st.ch.yasumi === 1 ? 'seiseki' : cat;
    return cat;
  }
  function buildPlan() {
    const a = SEG[st.school], out = [];
    a.forEach((s, i) => out.push({ t0: s[0], t1: i + 1 < a.length ? a[i + 1][0] : END[st.school], id: s[1], label: s[2], scene: s[3], mode: s[4], cat: catOf(s[1], s[5]), sub: s[6] || '', work: s[7] ? { key: s[7][0], frac: s[7][1] } : null }));
    let t = END[st.school];
    for (const s of AFTER[st.school]) {
      let d = s.dur, fr = s.work ? s.work[1][0] : 1;
      if (s.by) { const c = st.ch[s.by] == null ? 1 : st.ch[s.by]; d = s.durs[c]; if (s.work) fr = s.work[1][c]; }
      if (d <= 0) continue;
      out.push({ t0: t, t1: t + d, id: s.id, label: s.label, scene: s.scene, mode: s.mode, cat: s.cat, sub: '', work: s.work ? { key: s.work[0], frac: fr } : null }); t += d;
    }
    plan = out; planEnd = t;
  }
  function segAt(t) { for (let i = plan.length - 1; i >= 0; i--) if (t >= plan[i].t0 - 1e-9) return plan[i]; return plan[0]; }
  function evTime(e) { const s = plan.find(p => p.id === e[1]); return s ? s.t0 + e[2] : null; }
  function tick(sg, d) {
    st.cat[sg.cat] = (st.cat[sg.cat] || 0) + d;
    const m = st.m;
    let g = sg.cat === 'jugyo' ? -.055 : sg.id === 'kyushoku' ? .04 : sg.t0 >= END[st.school] ? -.05 : -.03;
    m.genki = clamp(m.genki + g * d, 0, 100);
    if (sg.cat === 'jugyo') m.rikai = clamp(m.rikai + .025 * d * (.6 + m.fun / 125), 0, 100);
    if (sg.work) {
      const k = sg.work.key; if (st.w0[sg.id] == null) st.w0[sg.id] = st.tasks[k];
      const p = clamp((st.t + d - sg.t0) / (sg.t1 - sg.t0), 0, 1); st.tasks[k] = st.w0[sg.id] * (1 - (1 - sg.work.frac) * p);
    }
  }
  function advance(d) {
    let guard = 0;
    while (d > 1e-9 && st.phase === 'day' && !st.pending && guard++ < 2000) {
      const e = EVO[st.school][st.ei]; let et = null;
      if (e) { et = evTime(e); if (et == null) { st.ei++; continue; } }
      if (et != null && st.t >= et - 1e-9) { st.pending = Object.assign({ id: e[0] }, EVD[e[0]]); break; }
      const sg = segAt(st.t); let lim = Math.min(planEnd, sg.t1); if (et != null) lim = Math.min(lim, et);
      const stp = Math.min(d, lim - st.t);
      if (stp > 0) { tick(sg, stp); st.t += stp; d -= stp; }
      if (st.t >= planEnd - 1e-9) { finish(); break; }
    }
    if (st.phase === 'day' && !st.pending) { const e = EVO[st.school][st.ei]; if (e) { const et = evTime(e); if (et != null && st.t >= et - 1e-9) st.pending = Object.assign({ id: e[0] }, EVD[e[0]]); } }
    sync();
  }
  function sync() {
    if (st.phase !== 'day') return;
    const sg = segAt(st.t);
    if (sg.id !== st.cur) {
      const first = st.cur === ''; st.cur = sg.id; an.fade = 1;
      if (!first) { an.chime = 2.2; an.chimeTxt = sg.mode === 'lesson' || sg.mode === 'taiiku' ? '🔔 キーン コーン カーン コーン' : '🔔 ' + K(sg.label.split('　')[0]); if (sg.cat === 'jugyo' || sg.mode === 'kyushoku' || sg.mode === 'kaeri') bell(); }
    }
    renderBox();
  }
  function choose(i) {
    const ev = st.pending; if (!ev) return;
    const o = ev.opts[i], before = shigoto(); st.ch[ev.id] = i;
    MKEY.forEach((k, n) => { st.m[k] = clamp(st.m[k] + o.d[n], 0, 100); });
    if (o.task) for (const k in o.task) st.tasks[k] = Math.max(0, st.tasks[k] + o.task[k]);
    st.pending = null; st.ei++; buildPlan();
    const dl = { rikai: o.d[0], fun: o.d[1], genki: o.d[2], shigoto: Math.round(shigoto() - before) };
    st.last = { title: ev.title, pick: o.t, say: o.say, dl };
    for (const k in dl) chip(k, dl[k]);
    boxKey = ''; sync();
  }
  function startDay() { if (st.phase !== 'intro') return; st.phase = 'day'; st.t = T0; st.cur = ''; an.fade = 1; boxKey = ''; advance(0); }
  function finish() {
    st.phase = 'end'; st.t = planEnd;
    const zaiko = planEnd - T0, cats = {}; CATS.forEach(c => cats[c[0]] = Math.round(st.cat[c[0]] || 0));
    st.sum = { school: st.school, start: clock(T0), end: clock(planEnd), zaiko, jugyo: cats.jugyo, igai: zaiko - cats.jugyo, cats, mochikaeri: st.ch.maru === 2,
      meters: { rikai: Math.round(st.m.rikai), fun: Math.round(st.m.fun), genki: Math.round(st.m.genki), shigoto: Math.round(shigoto()) } };
    an.fade = 1; an.sumP = 0; showSum(); boxKey = ''; renderBox();
  }

  // ---------- 画面の文字（DOM） ----------
  function chip(k, v) {
    if (!v) return; const el = document.querySelector('.sn-m[data-k="' + k + '"] .dl'); if (!el) return;
    const good = k === 'shigoto' ? v < 0 : v > 0; el.textContent = (v > 0 ? '+' : '−') + Math.abs(v); el.style.color = good ? '#15803d' : '#b91c1c';
    el.classList.remove('go'); void el.offsetWidth; el.classList.add('go');
  }
  function lastHtml() {
    const l = st.last; if (!l) return '';
    const ds = Object.keys(l.dl).filter(k => l.dl[k]).map(k => MICON[k] + (l.dl[k] > 0 ? '+' : '−') + Math.abs(l.dl[k])).join('　');
    return '<p class="last">えらんだこと：「' + K(l.pick) + '」<br>→ ' + K(l.say) + (ds ? '（' + ds + '）' : '') + '<br>ほかの えらび方にも、それぞれ 良いところがあります。</p>';
  }
  const introIdx = () => clamp(Math.floor(st.introT / INTRO * 5), 0, 4);
  function renderBox() {
    const b = $('snBox'); let h = '', key = st.phase + '|' + st.school, ask = false;
    if (st.phase === 'intro') {
      const i = introIdx(); key += i;
      h = '<p class="tt">🚶 先生になるまでの道（' + (i + 1) + ' / 5）</p><p class="tx">' + INTRO_TX[i] + '</p><div class="sn-opts"><button type="button" data-skip="1">▶ 先生の1日を はじめる</button></div>';
    } else if (st.pending) {
      const ev = st.pending; key += 'p' + ev.id; ask = true;
      h = '<p class="tt">❓ ' + K(ev.title) + '</p><p class="tx">' + K(ev.text) + '</p><div class="sn-opts">' + ev.opts.map((o, i) => '<button type="button" data-i="' + i + '">' + 'ABC'[i] + '　' + K(o.t) + '</button>').join('') + '</div><p class="sn-hint">正解は1つではありません。</p>';
    } else if (st.phase === 'end') {
      key += 'end';
      h = '<p class="tt">🌙 ' + clock(st.t) + '　退勤。おつかれさまでした！</p><p class="tx">学校にいた時間は ' + hmS(st.sum.zaiko) + '。下の「1日のまとめ」で、国の調査の平均と くらべてみましょう。</p>' + lastHtml();
    } else {
      const sg = segAt(st.t); key += sg.id + (st.last ? st.last.pick : '');
      h = '<p class="tt">🕘 ' + K(sg.label) + '</p><p class="tx">' + K(NARR[sg.id] || NARR[sg.mode] || '') + '</p>' + lastHtml();
    }
    if (key === boxKey) return; boxKey = key; b.className = 'sn-box' + (ask ? ' ask' : ''); b.innerHTML = h;
  }
  function meterUi(force) {
    const tgt = { rikai: st.m.rikai, fun: st.m.fun, genki: st.m.genki, shigoto: shigoto() }, k1 = force ? 1 : 1 - Math.exp(-an.dt * 5);
    document.querySelectorAll('.sn-m').forEach(el => {
      const k = el.dataset.k; an.md[k] = lerp(an.md[k] == null ? tgt[k] : an.md[k], tgt[k], k1);
      const v = an.md[k], r = Math.round(v), bar = el.querySelector('i'), num = el.querySelector('b');
      const w = clamp(v, 0, 100).toFixed(1) + '%'; if (bar.style.width !== w) bar.style.width = w;
      if (num.textContent !== String(r)) num.textContent = r;
      if (k === 'genki') { const c = v < 35 ? '#dc2626' : v < 60 ? '#f59e0b' : '#16a34a'; if (bar.dataset.c !== c) { bar.dataset.c = c; bar.style.background = c; } }
    });
  }
  function ctrlUi() {
    $('snPlay').textContent = st.paused ? '▶ 再生' : '⏸ 一時停止'; $('snSpd').textContent = '⏩ 早送り ×' + SPEEDS[st.sp];
  }
  function calBuild() {
    $('snCal').innerHTML = CAL.map(c => '<div><b>' + c[1] + ' ' + c[0] + '月</b><span>' + (st.school === 'j' ? c[3] : c[2]) + '</span></div>').join(''); an.cal = -1;
  }
  function showSum() {
    const s = st.sum, sv = SV[st.school];
    $('snWait').style.display = 'none'; $('snRes').style.display = '';
    $('snR1').textContent = hmS(s.jugyo); $('snR1s').textContent = '国の調査の平均 ' + hmS(sv.jugyo) + '（主担当＋補助）';
    $('snR2').textContent = hmS(s.igai); $('snR2s').textContent = '国の調査の平均 ' + hmS(sv.zaiko - sv.jugyo);
    $('snR3').textContent = hmS(s.zaiko); $('snR3s').textContent = s.start + '〜' + s.end + '／国の調査の平均 ' + hmS(sv.zaiko);
    $('snLeg').innerHTML = CATS.map(c => '<span><i class="sn-dot" style="background:' + c[2] + '"></i>' + c[1] + '</span>').join('');
    const up = s.meters.rikai - 50 >= s.meters.fun - 50 ? 'rikai' : 'fun', df = s.zaiko - sv.zaiko;
    let msg = 'きょうは「' + K(MNAME[up]) + '」が いちばん上がった1日でした（' + MICON.rikai + s.meters.rikai + '　' + MICON.fun + s.meters.fun + '　' + MICON.genki + s.meters.genki + '　' + MICON.shigoto + s.meters.shigoto + '）。';
    msg += '学校にいた時間は、国の調査の平均より ' + (df === 0 ? '同じ' : hmS(Math.abs(df)) + (df > 0 ? ' 長い' : ' 短い')) + 'です。';
    msg += s.meters.genki < 35 ? 'かなり つかれました。今夜は 早めに休みましょう。' : s.meters.genki < 60 ? 'ほどよく つかれました。' : 'まだ 元気が残っています。';
    msg += s.meters.shigoto > 25 ? '仕事は、あしたに 少し残っています。' : 'きょうの仕事は、ほとんど終わりました。';
    if (s.mochikaeri) msg += '丸つけは 家に持ち帰りました（その時間は「学校にいた時間」に入っていません）。';
    msg += '<br>📮 つくえの上に、' + K('子ども') + 'からの手紙がありました。「先生、きょうの授業、楽しかった！」<br>えらび方をかえて、もう1回 やってみましょう。正解は1つではありません。';
    $('snMsg').innerHTML = msg;
  }
  function shareText() {
    const n = st.school === 'j' ? '中学校' : '小学校', sv = SV[st.school];
    if (!st.sum) return '先生になったらどうなる？ ' + n + 'の先生の1日を体験中。国の調査では、先生が学校にいる時間は平日 平均' + hmS(sv.zaiko) + '。';
    const s = st.sum; return n + 'の先生の1日を体験！ ' + s.start + '〜' + s.end + '、学校に' + hmS(s.zaiko) + '（授業' + hmS(s.jugyo) + '・授業以外' + hmS(s.igai) + '）。国の調査の平均は' + hmS(sv.zaiko) + '。';
  }

  // ---------- 音（チャイム。ボタンでオンにしたときだけ） ----------
  let AC = null, snd = false;
  function bell() {
    if (!snd || SPEEDS[st.sp] > 3) return;
    try {
      AC = AC || new (window.AudioContext || window.webkitAudioContext)(); const t0 = AC.currentTime;
      [659.25, 523.25, 587.33, 392].forEach((fq, i) => { const o = AC.createOscillator(), g = AC.createGain(); o.type = 'sine'; o.frequency.value = fq; g.gain.setValueAtTime(.0001, t0 + i * .42); g.gain.linearRampToValueAtTime(.1, t0 + i * .42 + .02); g.gain.exponentialRampToValueAtTime(.0005, t0 + i * .42 + .8); o.connect(g); g.connect(AC.destination); o.start(t0 + i * .42); o.stop(t0 + i * .42 + .9); });
    } catch (e) {}
  }
"""

JS += r"""
  // ---------- キャンバスの道具 ----------
  const cv = $('snMain'), cx = cv.getContext('2d');
  let W = 600, Hh = 380, G = { u: 1 };
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1), pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    return [w, h, d];
  }
  function rr(x, y, w, h, r) { r = Math.max(0, Math.min(r, w / 2, h / 2)); cx.beginPath(); cx.moveTo(x + r, y); cx.arcTo(x + w, y, x + w, y + h, r); cx.arcTo(x + w, y + h, x, y + h, r); cx.arcTo(x, y + h, x, y, r); cx.arcTo(x, y, x + w, y, r); cx.closePath(); }
  function poly(p) { cx.beginPath(); for (let i = 0; i < p.length; i++) i ? cx.lineTo(p[i][0], p[i][1]) : cx.moveTo(p[i][0], p[i][1]); cx.closePath(); }
  function circ(x, y, r) { cx.beginPath(); cx.arc(x, y, Math.max(0, r), 0, 6.2832); }
  function ell(x, y, a, b) { cx.beginPath(); cx.ellipse(x, y, Math.max(0, a), Math.max(0, b), 0, 0, 6.2832); }
  function ln(x1, y1, x2, y2) { cx.beginPath(); cx.moveTo(x1, y1); cx.lineTo(x2, y2); cx.stroke(); }
  const hex = c => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];
  function mix(a, b, t) { const A = hex(a), B = hex(b); return 'rgb(' + Math.round(lerp(A[0], B[0], t)) + ',' + Math.round(lerp(A[1], B[1], t)) + ',' + Math.round(lerp(A[2], B[2], t)) + ')'; }
  const SKY = [[420, '#f7b97a', '#fde3c0'], [500, '#7ec3f7', '#d6eeff'], [900, '#6bb7f2', '#cfe9ff'], [985, '#f2a05a', '#fbd38d'], [1035, '#7c5aa6', '#f08a5d'], [1085, '#1e2a5a', '#3b3a6e'], [1150, '#0b1230', '#131a3f']];
  function sky(t) { let i = 0; while (i < SKY.length - 2 && t > SKY[i + 1][0]) i++; const a = SKY[i], b = SKY[i + 1], k = clamp((t - a[0]) / (b[0] - a[0]), 0, 1); return [mix(a[1], b[1], k), mix(a[2], b[2], k)]; }
  const night = t => ss(1000, 1085, t), dusk = t => ss(930, 1000, t) * (1 - ss(1040, 1090, t));
  function pill(text, x, y, o) {
    o = o || {}; const fs = o.fs || 13; cx.save(); cx.font = '800 ' + fs + 'px ' + FONT; const tw = cx.measureText(text).width, w = Math.min(o.max || 1e9, tw + fs * 1.3), h = fs * 1.9;
    let bx = o.align === 'left' ? x : x - w / 2; bx = clamp(bx, 4, Math.max(4, W - w - 4));
    cx.globalAlpha = o.a == null ? 1 : o.a; cx.fillStyle = o.bg || 'rgba(15,23,42,.8)'; rr(bx, y - h / 2, w, h, h / 2); cx.fill();
    cx.fillStyle = o.col || '#fff'; cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.fillText(text, bx + w / 2, y + .5, w - fs * .8); cx.restore();
  }
  function bubble(x, y, text, a, col) {
    if (!(a > 0)) return; cx.save(); cx.globalAlpha = clamp(a, 0, 1); const fs = Math.max(10.5, 12.5 * G.u); cx.font = '800 ' + fs + 'px ' + FONT;
    const w = cx.measureText(text).width + 14, h = fs + 10, bx = clamp(x - w / 2, 4, W - w - 4), by = Math.max(4, y - h - 7);
    cx.fillStyle = col || '#fff'; rr(bx, by, w, h, h / 2); cx.fill(); poly([[x - 4, by + h - 1], [x + 4, by + h - 1], [x, by + h + 5]]); cx.fill();
    cx.fillStyle = '#1f2937'; cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.fillText(text, bx + w / 2, by + h / 2 + .5); cx.restore();
  }

  // ---------- へや（教室・職員室）を ななめ上から見た形 ----------
  function setG() { const u = Math.min(W / 520, Hh / 350); G = { u, top: Hh * .37, bot: Hh * .945, xl0: W * .2, xr0: W * .9, xl1: W * .015, xr1: W * .985, wh: Hh * .25 }; }
  function P(x, y, z) { const g = G, s = lerp(.8, 1.12, y) * g.u; return [lerp(lerp(g.xl0, g.xl1, y), lerp(g.xr0, g.xr1, y), x), lerp(g.top, g.bot, y) - (z || 0) * s, s]; }
  function WL(y, h) { const g = G; return [lerp(g.xl0, g.xl1, y), lerp(g.top, g.bot, y) - h * g.wh * lerp(1, 1.45, y)]; }
  function WR(y, h) { const g = G; return [lerp(g.xr0, g.xr1, y), lerp(g.top, g.bot, y) - h * g.wh * lerp(1, 1.45, y)]; }
  function room(kind, t) {
    const g = G, sk = sky(t), nt = night(t), du = dusk(t);
    cx.fillStyle = '#1b2433'; cx.fillRect(0, 0, W, Hh);
    poly([P(0, 0), P(1, 0), P(1, 1), P(0, 1)]); cx.fillStyle = kind === 'staff' ? '#d9d4c7' : '#e6cfa4'; cx.fill();
    cx.strokeStyle = 'rgba(120,90,50,.16)'; cx.lineWidth = 1; for (let i = 1; i < 10; i++) { const a = P(0, i / 10), b = P(1, i / 10); ln(a[0], a[1], b[0], b[1]); }
    // 光のすじ（窓から入る日ざし）
    const L = t < 720 ? lerp(.55, .2, ss(450, 720, t)) : lerp(.2, .62, ss(720, 1000, t));
    if (nt < .95) for (let j = 0; j < 3; j++) { const y0 = .07 + j * .31, y1 = y0 + .25; poly([P(0, y0), P(0, y1), P(L, Math.min(1, y1 + .05)), P(L, y0 + .05)]); cx.fillStyle = 'rgba(255,' + Math.round(lerp(248, 185, du)) + ',' + Math.round(lerp(205, 105, du)) + ',' + ((.22 + .14 * du) * (1 - nt)).toFixed(3) + ')'; cx.fill(); }
    // 奥のかべ
    cx.fillStyle = '#f4eee1'; cx.fillRect(g.xl0, g.top - g.wh, g.xr0 - g.xl0, g.wh); cx.fillStyle = '#d8cdb8'; cx.fillRect(g.xl0, g.top - g.wh * .06, g.xr0 - g.xl0, g.wh * .06);
    // 左のかべと窓
    poly([WL(0, 0), WL(0, 1), WL(1, 1), WL(1, 0)]); cx.fillStyle = '#ece5d6'; cx.fill();
    const sh = t < 720 ? lerp(.5, .92, ss(420, 720, t)) : lerp(.92, .3, ss(720, 1010, t)), sp = WL(clamp(.5 + (t - 720) / 1400, 0, 1), sh);
    for (let j = 0; j < 3; j++) {
      const y0 = .07 + j * .31, y1 = y0 + .25, q = [WL(y0, .3), WL(y0, .9), WL(y1, .9), WL(y1, .3)];
      cx.save(); poly(q); cx.clip();
      const gr = cx.createLinearGradient(0, q[1][1], 0, q[3][1]); gr.addColorStop(0, sk[0]); gr.addColorStop(1, sk[1]); cx.fillStyle = gr; cx.fillRect(0, 0, W, Hh);
      if (nt < .9) { cx.fillStyle = 'rgba(255,' + Math.round(lerp(250, 170, du)) + ',' + Math.round(lerp(200, 90, du)) + ',' + (.95 * (1 - nt)).toFixed(3) + ')'; circ(sp[0], sp[1], 7 * g.u); cx.fill(); }
      if (nt > .3) { cx.fillStyle = 'rgba(255,255,255,' + (nt * .9).toFixed(3) + ')'; for (let k = 0; k < 6; k++) { const s2 = WL(y0 + hsh(j, k) * .25, .35 + hsh(k, j + 3) * .5); cx.fillRect(s2[0], s2[1], 1.5, 1.5); } }
      cx.restore();
      cx.strokeStyle = '#fff'; cx.lineWidth = 2.2 * g.u; poly(q); cx.stroke(); const m0 = WL((y0 + y1) / 2, .3), m1 = WL((y0 + y1) / 2, .9); ln(m0[0], m0[1], m1[0], m1[1]);
    }
    // 右のかべ（ドアと けいじ物）
    poly([WR(0, 0), WR(0, 1), WR(1, 1), WR(1, 0)]); cx.fillStyle = '#e6dfd0'; cx.fill();
    poly([WR(.72, 0), WR(.72, .78), WR(.95, .78), WR(.95, 0)]); cx.fillStyle = kind === 'staff' ? '#b9c4cf' : '#c9b08a'; cx.fill(); cx.strokeStyle = '#8b7355'; cx.lineWidth = 1.2; cx.stroke();
    [['#fca5a5', .08], ['#93c5fd', .27], ['#86efac', .46]].forEach(c => { poly([WR(c[1], .42), WR(c[1], .82), WR(c[1] + .14, .82), WR(c[1] + .14, .42)]); cx.fillStyle = c[0]; cx.fill(); });
  }
  function board(lines, bp, alpha, kind) {
    const g = G, x0 = lerp(g.xl0, g.xr0, .17), x1 = lerp(g.xl0, g.xr0, .83), y0 = g.top - g.wh * .88, y1 = g.top - g.wh * .2, bw = x1 - x0, bh = y1 - y0;
    cx.fillStyle = '#8b6b43'; rr(x0 - 3, y0 - 3, bw + 6, bh + 6, 3); cx.fill(); cx.fillStyle = kind === 'white' ? '#f8fafc' : '#1f5d45'; cx.fillRect(x0, y0, bw, bh);
    cx.fillStyle = '#b08a5a'; cx.fillRect(x0, y1 + 3, bw, 3 * g.u);
    let tip = null; if (!lines) return tip;
    const n = lines.length, fs = Math.max(8.5, Math.min(bh / (n + .7) * .78, bw / 15)); cx.save(); cx.globalAlpha = clamp(alpha, 0, 1);
    cx.font = '700 ' + fs + 'px ' + FONT; cx.textAlign = 'left'; cx.textBaseline = 'middle';
    const tot = lines.reduce((a, l) => a + l.length, 0); let done = bp * tot;
    for (let i = 0; i < n; i++) {
      const tx = lines[i], y = y0 + bh * (i + .75) / (n + .5), w = Math.min(cx.measureText(tx).width, bw * .9), p = clamp(done / tx.length, 0, 1); done -= tx.length;
      if (p <= 0) continue;
      cx.save(); cx.beginPath(); cx.rect(x0 + bw * .05, y - fs, w * p + 1, fs * 2); cx.clip();
      cx.fillStyle = kind === 'white' ? (i ? '#1e293b' : '#b91c1c') : (i ? '#f8fafc' : '#fde68a'); cx.fillText(tx, x0 + bw * .05, y, bw * .9); cx.restore();
      if (p < 1) tip = [x0 + bw * .05 + w * p, y];
    }
    cx.restore(); return tip;
  }
  function ambient(t) {
    const nt = night(t), du = dusk(t);
    if (du > .02) { cx.fillStyle = 'rgba(255,150,70,' + (.13 * du).toFixed(3) + ')'; cx.fillRect(0, 0, W, Hh); }
    if (nt > .02) { cx.fillStyle = 'rgba(12,20,56,' + (.42 * nt).toFixed(3) + ')'; cx.fillRect(0, 0, W, Hh); }
  }
  function lamps(t) {
    const nt = night(t); if (nt < .1) return; cx.save(); cx.globalCompositeOperation = 'lighter';
    for (const p of [[.3, .3], [.7, .3], [.3, .72], [.7, .72]]) { const q = P(p[0], p[1]), r = 120 * q[2], gr = cx.createRadialGradient(q[0], q[1], 0, q[0], q[1], r); gr.addColorStop(0, 'rgba(255,236,180,' + (.26 * nt).toFixed(3) + ')'); gr.addColorStop(1, 'rgba(255,236,180,0)'); cx.fillStyle = gr; cx.fillRect(q[0] - r, q[1] - r, r * 2, r * 2); }
    cx.restore();
  }

  // ---------- 人・つくえ ----------
  function fig(p, o) {
    o = o || {}; const sx = p[0], s = p[2] * (o.big || 1), ph = o.ph || 0, T = an.T; let sy = p[1];
    cx.fillStyle = 'rgba(0,0,0,.15)'; ell(sx, sy + 1.5 * s, 8 * s, 3 * s); cx.fill();
    let lift = (o.jump || 0) * s; if (o.walk) lift += Math.abs(Math.sin(T * 9 + ph)) * 2 * s; sy -= lift;
    const bh = (o.low ? 8 : 14) * s, bw = 6.6 * s, by = sy - bh - 1.5 * s; cx.lineCap = 'round';
    if (o.walk || o.stand) { const l = o.walk ? Math.sin(T * 9 + ph) * 3 * s : 0; cx.strokeStyle = o.leg || '#334155'; cx.lineWidth = 3 * s; ln(sx - 2.6 * s, sy - 3 * s, sx - 2.6 * s + l, sy + .8 * s); ln(sx + 2.6 * s, sy - 3 * s, sx + 2.6 * s - l, sy + .8 * s); }
    cx.fillStyle = o.shirt || '#60a5fa'; rr(sx - bw, by, bw * 2, bh, 4.5 * s); cx.fill();
    if (o.collar) { cx.fillStyle = o.collar; rr(sx - bw, by, bw * 2, 3.6 * s, 3 * s); cx.fill(); }
    if (o.apron) { cx.fillStyle = '#fff'; rr(sx - bw * .82, by + 2 * s, bw * 1.64, bh - 2 * s, 3 * s); cx.fill(); }
    if (o.bag) { cx.fillStyle = o.bag; rr(sx - 5 * s, by + 1 * s, 10 * s, 9.5 * s, 2.6 * s); cx.fill(); }
    const skin = '#f6d3b0'; cx.strokeStyle = skin; cx.lineWidth = 2.8 * s;
    if (o.hand > .02) { const hx = sx + bw * .95, hy = by + 2 * s; cx.lineWidth = 3.2 * s; ln(hx, hy, hx + 2 * s, hy - 18 * s * o.hand); cx.fillStyle = skin; circ(hx + 2 * s, hy - 18 * s * o.hand - 1.5 * s, 3 * s); cx.fill(); cx.lineWidth = 2.8 * s; }
    if (o.write) { const wv = Math.sin(T * 11 + ph) * 1.6 * s; ln(sx + bw * .7, by + 4 * s, sx + bw * .5 + wv, by - 3.5 * s); }
    if (o.tool === 'broom') { const sw = Math.sin(T * 5 + ph) * 6 * s, ex = sx + bw + 6 * s + sw; cx.strokeStyle = '#a16207'; cx.lineWidth = 1.8 * s; ln(sx + bw, by + 3 * s, ex, sy + 2 * s); cx.fillStyle = '#ca8a04'; poly([[ex - 3.5 * s, sy + 2 * s], [ex + 3.5 * s, sy + 2 * s], [ex + 5 * s, sy + 6 * s], [ex - 5 * s, sy + 6 * s]]); cx.fill(); }
    if (o.tool === 'zoukin') { cx.fillStyle = '#f1f5f9'; rr(sx - 6 * s, sy - 1 * s, 12 * s, 4.5 * s, 1.5 * s); cx.fill(); }
    if (o.tool === 'cup') { cx.fillStyle = '#fff'; rr(sx + bw, by + 2 * s, 5 * s, 5 * s, 1.2 * s); cx.fill(); cx.strokeStyle = 'rgba(255,255,255,.8)'; cx.lineWidth = 1.2 * s; const w2 = Math.sin(T * 3) * 1.5 * s; ln(sx + bw + 2.5 * s, by, sx + bw + 2.5 * s + w2, by - 6 * s); }
    if (o.tray) { cx.fillStyle = '#fde68a'; rr(sx - 6.5 * s, by + 3 * s, 13 * s, 5 * s, 1.5 * s); cx.fill(); }
    const hy = by - 5.2 * s, hr = 6 * s;
    cx.fillStyle = skin; circ(sx, hy, hr); cx.fill(); cx.fillStyle = o.hair || '#3b2f2f';
    if (o.face) { cx.beginPath(); cx.arc(sx, hy, hr, Math.PI * 1.02, Math.PI * 1.98); cx.closePath(); cx.fill(); cx.fillStyle = '#3b2f2f'; circ(sx - 2.1 * s, hy + .8 * s, .85 * s); cx.fill(); circ(sx + 2.1 * s, hy + .8 * s, .85 * s); cx.fill(); cx.strokeStyle = '#c2410c'; cx.lineWidth = .9 * s; cx.beginPath(); cx.arc(sx, hy + 2 * s, 1.9 * s, .25, Math.PI - .25); cx.stroke(); }
    else { circ(sx, hy - .4 * s, hr * 1.02); cx.fill(); if (o.tail) { circ(sx + hr * .95, hy + hr * .55, 2.2 * s); cx.fill(); } }
    if (o.cap) { cx.fillStyle = '#fff'; cx.beginPath(); cx.arc(sx, hy - .8 * s, hr * 1.06, Math.PI, 0); cx.closePath(); cx.fill(); }
    if (o.me) { const b = Math.sin(T * 4) * 1.5 * s; cx.fillStyle = '#ef4444'; poly([[sx - 4.5 * s, hy - hr - 10 * s + b], [sx + 4.5 * s, hy - hr - 10 * s + b], [sx, hy - hr - 3.5 * s + b]]); cx.fill(); }
    return [sx, hy - hr];
  }
  const SH = ['#60a5fa', '#f87171', '#34d399', '#fbbf24', '#a78bfa', '#fb923c', '#f472b6', '#22d3ee'], HR = ['#2b2222', '#3b2f2f', '#4a3728', '#1f2937'], BG = ['#ef4444', '#1f2937', '#3b82f6', '#ec4899', '#92400e', '#7c3aed'];
  const KIDS = []; for (let i = 0; i < 24; i++) KIDS.push({ i, r: Math.floor(i / 6), x: .16 + (i % 6) * .136, y: .43 + Math.floor(i / 6) * .15, sh: SH[Math.floor(hsh(i, 1) * 8)], hr: HR[Math.floor(hsh(i, 2) * 4)], bg: BG[Math.floor(hsh(i, 3) * 6)], tail: hsh(i, 4) < .4, ph: hsh(i, 5) * 6.28 });
  function ko(k, ex) { const j = st.school === 'j'; return Object.assign({ shirt: j ? (k.i % 2 ? '#f8fafc' : '#e8eef7') : k.sh, collar: j ? '#1e3a8a' : null, hair: k.hr, tail: k.tail, ph: k.ph, big: j ? 1.1 : 1 }, ex || {}); }
  const ME = ex => Object.assign({ shirt: '#0f766e', hair: '#2b2222', big: 1.4, me: true, stand: true, leg: '#1e293b' }, ex || {});
  function desk(x, y, item, col, wd) {
    const hw = wd || .047, a = P(x - hw, y - .085), b = P(x + hw, y - .085), c = P(x + hw + .003, y - .035), d = P(x - hw - .003, y - .035), th = 4 * a[2];
    cx.fillStyle = '#b08a5a'; poly([d, c, [c[0], c[1] + th], [d[0], d[1] + th]]); cx.fill();
    cx.fillStyle = col || '#e9c99a'; poly([a, b, c, d]); cx.fill(); cx.strokeStyle = 'rgba(120,80,30,.35)'; cx.lineWidth = 1; cx.stroke();
    const mx = (a[0] + c[0]) / 2, my = (a[1] + c[1]) / 2, s = a[2];
    if (item === 'note') { cx.fillStyle = '#fff'; rr(mx - 5 * s, my - 3 * s, 10 * s, 6 * s, 1); cx.fill(); cx.strokeStyle = '#94a3b8'; cx.lineWidth = .7; ln(mx - 3 * s, my - 1 * s, mx + 3 * s, my - 1 * s); ln(mx - 3 * s, my + 1 * s, mx + 2 * s, my + 1 * s); }
    if (item === 'tray') { cx.fillStyle = '#fde68a'; rr(mx - 7 * s, my - 3.6 * s, 14 * s, 7.2 * s, 1.5 * s); cx.fill(); cx.fillStyle = '#fff'; circ(mx - 3 * s, my, 2.3 * s); cx.fill(); cx.fillStyle = '#fb923c'; circ(mx + 2.5 * s, my - .3 * s, 2 * s); cx.fill(); cx.fillStyle = '#fff'; rr(mx + 5 * s, my - 3 * s, 1.8 * s, 3.2 * s, .8); cx.fill(); }
    if (item === 'pc') { cx.fillStyle = '#334155'; rr(mx - 5 * s, my - 6.5 * s, 10 * s, 6.5 * s, 1); cx.fill(); cx.fillStyle = '#bae6fd'; rr(mx - 4.2 * s, my - 5.8 * s, 8.4 * s, 4.8 * s, .8); cx.fill(); cx.fillStyle = '#475569'; rr(mx - 5 * s, my + .6 * s, 10 * s, 2.6 * s, .8); cx.fill(); }
    if (item === 'paper') { cx.fillStyle = '#fff'; rr(mx - 6.5 * s, my - 3.5 * s, 6.5 * s, 7 * s, .8); cx.fill(); rr(mx + .8 * s, my - 3 * s, 6 * s, 6.5 * s, .8); cx.fill(); }
    if (item === 'pot') { cx.fillStyle = '#cbd5e1'; ell(mx - 9 * s, my, 6 * s, 3.4 * s); cx.fill(); cx.fillStyle = '#fef3c7'; ell(mx - 9 * s, my - .4 * s, 4.6 * s, 2.3 * s); cx.fill(); cx.fillStyle = '#e2e8f0'; rr(mx + 2 * s, my - 3 * s, 12 * s, 6 * s, 1.2 * s); cx.fill(); }
  }
  function moveMe(x, y) { const d = Math.hypot(x - an.tx, y - an.ty); if (an.fade > .7 || d > .9) { an.tx = x; an.ty = y; return false; } const k = 1 - Math.exp(-an.dt * 5.5); an.tx = lerp(an.tx, x, k); an.ty = lerp(an.ty, y, k); return d > .015; }

  // ---------- 教室 ----------
  function drawClass(sg, f, mode, t) {
    room('class', t);
    const pend = st.pending ? st.pending.id : '', T = an.T;
    let lines = null, bp = 0, ba = 1;
    if (mode === 'lesson') { lines = BOARD[sg.sub] || BOARD.kokugo; bp = clamp(f / .28, 0, 1); an.lastBoard = lines; }
    else if (mode === 'prep') { lines = BOARD.asa; bp = st.ch.asa === 1 ? clamp(f / .3, 0, 1) : clamp(f / .75, 0, 1); }
    else if (mode === 'arrive' || mode === 'asakai') { lines = BOARD.asa; bp = 1; }
    else if (mode === 'break') { lines = an.lastBoard; bp = 1; ba = 1 - f * 1.2; }
    else if (mode === 'kaeri' || mode === 'leave') { lines = BOARD.kaeri; bp = mode === 'leave' ? 1 : clamp(f / .4, 0, 1); }
    const tip = board(lines, bp, ba, 'green');
    const D = [], add = (y, fn) => D.push({ y, fn }), sweep = mode === 'souji', empty = mode === 'prep' || mode === 'maru';
    add(.19, () => desk(.5, .25, mode === 'lesson' ? 'paper' : null, '#d9b27c', .06));
    add(.2, () => desk(.09, .26, mode === 'maru' || mode === 'marumini' ? 'paper' : null, '#d9b27c'));
    if (mode === 'kyushoku' && f < .4) add(.27, () => { desk(.36, .33, 'pot', '#e2e8f0', .07); desk(.6, .33, 'pot', '#e2e8f0', .07); });
    let mx = .5, my = .13, mo = { face: true }, msay = '', gsay = '';
    KIDS.forEach(k => {
      let x = k.x, y = k.y, show = !empty, item = null, dy = k.y; const o = {};
      if (sweep) dy = .7 + k.r * .072;
      if (mode === 'arrive' || mode === 'leave') {
        const f0 = k.i / 24 * (mode === 'arrive' ? .72 : .6); let q = (f - f0) / .26; if (mode === 'leave') q = 1 - q;
        if (q < 0) show = false;
        else if (q < 1) { o.walk = true; o.bag = k.bg; const ax = k.x + .068; if (q < .45) { const u = q / .45; x = lerp(1.0, ax, u); y = lerp(.9, .975, Math.min(1, u * 3)); } else if (q < .9) { x = ax; y = lerp(.975, k.y, (q - .45) / .45); } else { x = lerp(ax, k.x, (q - .9) / .1); } }
      } else if (mode === 'asakai') { const idx = Math.floor(f * 25); if (k.i === idx) { o.hand = 1; o.say = 'はい、元気です！'; } }
      else if (mode === 'lesson') {
        item = 'note';
        if (pend === 'kenka' && k.i >= 22) { x = .8 + (k.i - 22) * .09; y = .96; o.stand = true; if (Math.floor(T * 1.2) % 2 === k.i % 2) o.say = k.i === 22 ? 'ぼくが先！' : 'わたしが先！'; item = null; }
        else if (f >= .28 && f < .58) { const sl = Math.floor(T / 2.4), fr = (T / 2.4) % 1, pH = pend === 'te' ? 0 : .12 + st.m.rikai / 100 * .5; if (hsh(k.i, sl) < pH) o.hand = Math.pow(Math.sin(Math.PI * fr), .5); }
        else if (f >= .58) { o.write = true; if (pend === 'wakaran') { if (k.i % 7 === 3) { o.write = false; o.say = 'うーん…'; } } else if (hsh(k.i, Math.floor(T / 2.8)) < .03 + st.m.rikai / 100 * .05) o.say = 'できた！'; }
      } else if (mode === 'break') { if (hsh(k.i, 7) < .4) { x = k.x + .05 * Math.sin(T * .8 + k.ph); y = k.y + .035 * Math.cos(T * .7 + k.ph); o.walk = true; } if (hsh(k.i, Math.floor(T / 3) + 11) < .05) o.say = '♪'; }
      else if (mode === 'kyushoku') {
        const ap = k.i < 4;
        if (f < .4) {
          if (ap) { x = .3 + k.i * .105; y = .2; o.apron = true; o.cap = true; o.face = true; o.stand = true; }
          else { const q = (f - (.02 + (k.i - 4) / 20 * .27)) / .09; if (q >= 1) item = 'tray'; else if (q > 0) { o.walk = true; const gx = .33 + (k.i % 4) * .1; if (q < .5) { x = lerp(k.x, gx, q * 2); y = lerp(k.y, .4, q * 2); } else { x = lerp(gx, k.x, q * 2 - 1); y = lerp(.4, k.y, q * 2 - 1); o.tray = true; } } }
        } else { item = f < .93 ? 'tray' : null; if (f > .46 && f < .9) o.jump = Math.abs(Math.sin(T * 3 + k.ph)) * .7; }
      } else if (sweep) {
        o.stand = true;
        if (k.i < 10) { x = .1 + k.i * .088; y = .2 + .4 * ((T * .1 + hsh(k.i, 9)) % 1); o.tool = 'broom'; o.walk = true; }
        else if (k.i < 16) { x = .08 + .84 * tri(T * .13 + hsh(k.i, 2)); y = .24 + (k.i - 10) * .068; o.low = true; o.tool = 'zoukin'; o.walk = true; }
        else if (k.i < 18) { x = .34 + (k.i - 16) * .3 + .05 * Math.sin(T * 2 + k.i); y = .06; o.hand = .6 + .4 * Math.sin(T * 6 + k.i); }
        else { x = .13 + (k.i - 18) * .148; y = .985; o.write = true; }
      } else if (mode === 'kaeri') { if (f > .72) { o.stand = true; o.bag = k.bg; } }
      else if (mode === 'marumini') { show = k.i % 4 === 1; item = show ? 'note' : null; }
      else if (mode === 'hanashi') { show = k.i % 5 === 2 || k.i === 10; if (k.i === 10 && Math.floor(T / 2.2) % 2 === 0) o.say = 'あのね、先生…'; }
      add(dy - .045, () => desk(k.x, dy, item));
      if (show) add(y, () => { const top = fig(P(x, y), ko(k, o)); if (o.say) bubble(top[0], top[1] - 2, o.say, 1); });
    });
    // 先生
    if (mode === 'prep') { if (st.ch.asa === 1) { mx = .88; my = .8; mo = { face: true, hand: .5 + .5 * Math.sin(T * 5) }; } else if (tip) { mx = clamp((tip[0] - G.xl0) / (G.xr0 - G.xl0), .2, .82) + .02; my = .05; mo = { hand: 1 }; } else { mx = .15; my = .5; mo = {}; } }
    else if (mode === 'arrive') { mx = .86; my = .74; mo = { face: true, hand: .5 + .5 * Math.sin(T * 5) }; if (Math.floor(T / 1.6) % 2 === 0) msay = 'おはよう！'; }
    else if (mode === 'asakai') { msay = Math.floor(T / 1.5) % 2 ? '' : '◯◯さん'; }
    else if (mode === 'lesson') {
      if (pend === 'kenka') { mx = .7; my = .93; mo = { face: true }; }
      else if (f < .28 && tip) { mx = clamp((tip[0] - G.xl0) / (G.xr0 - G.xl0), .2, .82) + .02; my = .05; mo = { hand: 1 }; }
      else if (f < .58) { mx = .7; my = .14; mo = { face: true, hand: pend === 'te' ? 0 : .3 }; msay = pend === 'te' ? '…（しーん）' : (Math.floor(T / 2.4) % 2 ? 'わかる人？' : ''); }
      else { const q = (f - .58) / .42; mx = .228 + .136 * Math.floor(q * 4.999); my = .4 + .52 * tri(q * 2.5); mo = {}; if (pend === 'wakaran') msay = 'どこで こまってる？'; }
    }
    else if (mode === 'break') { mx = .35 + .3 * f; my = .05; mo = { hand: .6 + .4 * Math.sin(T * 7) }; }
    else if (mode === 'kyushoku') { if (f < .4) { mx = .76; my = .34; mo = { face: true }; } else if (st.ch.kyushoku === 1) { mx = .09; my = .3; mo = { write: true }; } else if (st.ch.kyushoku === 2) { mx = KIDS[15].x + .068; my = KIDS[15].y; mo = { low: true }; } else { mx = .568; my = .515; mo = { face: true, low: true }; } if (f >= .4 && f < .47) gsay = 'いただきます！'; if (f > .93) gsay = 'ごちそうさまでした！'; }
    else if (sweep) { mx = .5 + .25 * Math.sin(T * .45); my = .52; mo = { tool: 'broom' }; }
    else if (mode === 'kaeri') { if (f > .72) gsay = 'さようなら！'; }
    else if (mode === 'leave') { mx = .86; my = .74; mo = { face: true, hand: .5 + .5 * Math.sin(T * 5) }; if (f < .75 && Math.floor(T / 1.6) % 2 === 0) msay = 'また あした！'; }
    else if (mode === 'maru' || mode === 'marumini') { mx = .09; my = .33; mo = { write: true }; }
    else if (mode === 'hanashi') { mx = KIDS[10].x + .07; my = KIDS[10].y + .01; mo = { low: true }; if (Math.floor(T / 2.2) % 2 === 1) msay = 'うん、うん。'; }
    const mv = moveMe(mx, my); if (mv) mo.walk = true;
    add(an.ty + .001, () => { const top = fig(P(an.tx, an.ty), ME(mo)); if (msay) bubble(top[0], top[1] - 12 * G.u, msay, 1, '#ecfdf5'); });
    D.sort((a, b) => a.y - b.y).forEach(o => o.fn());
    if (sweep) { cx.fillStyle = 'rgba(255,255,255,.75)'; for (let i = 0; i < 16; i++) { const p = P(.1 + hsh(i, 21) * .8, .22 + .4 * ((T * .1 + hsh(i, 22)) % 1) + .03, 4 + 6 * ((T * 1.5 + i) % 1)); circ(p[0], p[1], 1.4 * p[2]); cx.fill(); } }
    if (gsay) { const p = P(.5, .5); bubble(p[0], p[1], gsay, 1, '#fef9c3'); }
    ambient(t); lamps(t);
    if (mode === 'maru' || mode === 'marumini') inset('maru');
  }

  // ---------- 職員室 ----------
  const COL = [['#f472b6', 1085], ['#60a5fa', 1040], ['#fbbf24', 1120], ['#a78bfa', 1015], ['#fb923c', 1150]];
  const CSAY = ['運動会の かかりは…', '来週の 予定は…', '安全点検を…', 'それ、いいですね', 'なるほど'];
  function drawStaff(sg, f, mode, t) {
    room('staff', t);
    const T = an.T, kg = mode === 'kaigi', daytime = t < END[st.school];
    board(kg ? BOARD.kaigi : BOARD.yotei, kg ? clamp(f / .85, 0, 1) : 1, 1, 'white');
    const D = [], add = (y, fn) => D.push({ y, fn });
    for (let r = 0; r < 3; r++) { const y = .46 + r * .2; add(y - .06, () => { desk(.41, y, 'pc', '#d6d3d1', .085); desk(.59, y, r === 1 ? 'paper' : 'pc', '#d6d3d1', .085); }); }
    COL.forEach((c, i) => {
      const x = i === 4 ? .73 : (i % 2 === 0 ? .27 : .73), y = i === 4 ? .84 : .44 + Math.floor(i / 2) * .2, here = daytime ? i % 3 === 0 : t < c[1];
      if (here) add(y, () => { const top = fig(P(x, y), { shirt: c[0], hair: HR[i % 4], big: 1.35, write: !kg, ph: i * 1.7, tail: i % 2 === 0 }); if (kg && Math.floor(T / 2) % 6 === i) bubble(top[0], top[1], CSAY[i], 1); });
    });
    const mo = mode === 'tea' ? { tool: 'cup', face: true } : { write: !kg && mode !== 'renraku' };
    an.tx = .27; an.ty = .84;
    add(.841, () => {
      const top = fig(P(.27, .84), ME(mo)), by = top[1] - 12 * G.u;
      if (mode === 'tea' && Math.floor(T / 2) % 2 === 0) bubble(top[0], by, '☕ ふう…', 1, '#ecfdf5');
      if (kg && Math.floor(T / 2) % 6 === 5) bubble(top[0], by, 'はい、やります', 1, '#ecfdf5');
      if (mode === 'renraku' && st.ch.renraku === 0) bubble(top[0], by, Math.floor(T / 2.4) % 2 ? '発表、がんばっていましたよ' : 'もしもし、担任の…', 1, '#ecfdf5');
    });
    D.sort((a, b) => a.y - b.y).forEach(o => o.fn());
    ambient(t); lamps(t);
    if (mode === 'junbi') inset('print'); else if (mode === 'gyoji') inset('flag'); else if (mode === 'renraku') { if (!st.pending) inset(st.ch.renraku === 1 ? 'note' : 'phone'); } else if (mode === 'jimu') inset('pc'); else if (mode === 'maru') inset('maru');
  }

  // ---------- 手もとのアップ（丸つけ・プリントづくり など） ----------
  const INS = { maru: '🖍 丸つけ', print: '📄 あしたの プリント', flag: '🚩 行事の じゅんび', phone: '☎ 電話', note: '📔 連絡帳', pc: '💻 事務' };
  function inset(kind) {
    const T = an.T, u = G.u, w = Math.min(W * .43, 250), h = Math.min(Hh * .46, w * .82), x = W - w - 10, y = Hh - h - 20;
    cx.save(); cx.shadowColor = 'rgba(0,0,0,.35)'; cx.shadowBlur = 14; cx.shadowOffsetY = 4; cx.fillStyle = '#fffdf5'; rr(x, y, w, h, 12); cx.fill(); cx.restore();
    cx.fillStyle = '#334155'; cx.font = '800 ' + Math.max(10.5, 12 * u) + 'px ' + FONT; cx.textAlign = 'left'; cx.textBaseline = 'middle'; cx.fillText(INS[kind], x + 9, y + 13);
    const ix = x + 10, iy = y + 26, iw = w - 20, ih = h - 34; cx.save(); cx.beginPath(); cx.rect(ix, iy, iw, ih); cx.clip();
    if (kind === 'maru') {
      const sp = .3, cyc = (T * sp) % 1, idx = Math.floor(T * sp), sl = cyc > .86 ? (cyc - .86) / .14 : 0, px = ix + iw * .08 - sl * iw * 1.1, pw = iw * .62, ph2 = ih * .96, py = iy + ih * .02;
      cx.fillStyle = '#e2e8f0'; rr(ix + iw * .1, py + 3, pw, ph2, 3); cx.fill(); cx.fillStyle = '#fff'; rr(px, py, pw, ph2, 3); cx.fill(); cx.strokeStyle = '#cbd5e1'; cx.lineWidth = 1; cx.stroke();
      let pen = null;
      for (let r = 0; r < 5; r++) {
        const ry = py + ph2 * (.16 + r * .17), q = clamp((cyc - r * .15) / .15, 0, 1);
        cx.strokeStyle = '#94a3b8'; cx.lineWidth = 1.6; cx.beginPath(); for (let k = 0; k <= 8; k++) { const xx = px + pw * (.2 + k * .07), yy = ry + Math.sin(k * 2.1 + r + idx) * 2.2; k ? cx.lineTo(xx, yy) : cx.moveTo(xx, yy); } cx.stroke();
        cx.fillStyle = '#64748b'; cx.font = '700 ' + Math.max(8, ph2 * .09) + 'px ' + FONT; cx.textAlign = 'left'; cx.fillText('①②③④⑤'[r], px + pw * .05, ry);
        if (q <= 0) continue; const ok = hsh(idx, r) < .78, cxx = px + pw * .45, rad = ph2 * .075; cx.strokeStyle = '#ef4444'; cx.lineWidth = 2.2; cx.lineCap = 'round';
        if (ok) { cx.beginPath(); cx.ellipse(cxx, ry, pw * .3, rad, 0, -1.2, -1.2 + 6.4 * q); cx.stroke(); if (q < 1) pen = [cxx + Math.cos(-1.2 + 6.4 * q) * pw * .3, ry + Math.sin(-1.2 + 6.4 * q) * rad]; }
        else { const a = [px + pw * .3, ry - rad * .2], b = [px + pw * .38, ry + rad], c = [px + pw * .62, ry - rad]; cx.beginPath(); cx.moveTo(a[0], a[1]); if (q < .4) { const k = q / .4; cx.lineTo(lerp(a[0], b[0], k), lerp(a[1], b[1], k)); pen = [lerp(a[0], b[0], k), lerp(a[1], b[1], k)]; } else { const k = (q - .4) / .6; cx.lineTo(b[0], b[1]); cx.lineTo(lerp(b[0], c[0], k), lerp(b[1], c[1], k)); if (q < 1) pen = [lerp(b[0], c[0], k), lerp(b[1], c[1], k)]; } cx.stroke(); }
      }
      if (cyc > .75) { const q = clamp((cyc - .75) / .11, 0, 1); cx.strokeStyle = '#ef4444'; cx.lineWidth = 2; cx.beginPath(); for (let a = 0; a < q * 12.6; a += .2) { const r2 = 2 + a * 1.1 * u, xx = px + pw * .84 + Math.cos(a) * r2, yy = py + ph2 * .12 + Math.sin(a) * r2; a ? cx.lineTo(xx, yy) : cx.moveTo(xx, yy); } cx.stroke(); }
      if (pen) { cx.save(); cx.translate(pen[0], pen[1]); cx.rotate(-.9); cx.fillStyle = '#dc2626'; rr(0, -3, 34 * u, 6, 3); cx.fill(); cx.fillStyle = '#7f1d1d'; poly([[0, -3], [0, 3], [-5, 0]]); cx.fill(); cx.restore(); }
      const left = Math.ceil(st.tasks.maru - 1e-6); cx.fillStyle = '#334155'; cx.font = '800 ' + Math.max(10, 12 * u) + 'px ' + FONT; cx.textAlign = 'center';
      cx.fillText('のこり', ix + iw * .87, iy + ih * .36); cx.fillStyle = '#b91c1c'; cx.font = '900 ' + Math.max(16, 24 * u) + 'px ' + FONT; cx.fillText(String(left), ix + iw * .87, iy + ih * .56);
      for (let k = 0; k < Math.min(8, Math.ceil(left / 5)); k++) { cx.fillStyle = k % 2 ? '#f1f5f9' : '#fff'; cx.strokeStyle = '#cbd5e1'; cx.lineWidth = 1; rr(ix + iw * .76, iy + ih * .92 - k * 3, iw * .22, 4, 1); cx.fill(); cx.stroke(); }
    } else if (kind === 'print') {
      const cyc = (T * .22) % 1, sl = cyc > .88 ? (cyc - .88) / .12 : 0, px = ix + iw * .14, py = iy + ih * .03 - sl * ih * 1.1, pw = iw * .6, ph2 = ih * .94;
      cx.fillStyle = '#fff'; rr(px, py, pw, ph2, 3); cx.fill(); cx.strokeStyle = '#cbd5e1'; cx.lineWidth = 1; cx.stroke();
      const q = cyc / .88; cx.fillStyle = '#0f766e'; cx.fillRect(px + pw * .1, py + ph2 * .08, pw * .5 * clamp(q * 5, 0, 1), ph2 * .06);
      cx.strokeStyle = '#64748b'; cx.lineWidth = 1.5; for (let r = 0; r < 4; r++) { const k = clamp(q * 5 - 1 - r * .5, 0, 1); if (k > 0) ln(px + pw * .1, py + ph2 * (.24 + r * .09), px + pw * (.1 + .8 * k), py + ph2 * (.24 + r * .09)); }
      const k2 = clamp((q - .55) / .4, 0, 1); if (k2 > 0) { const A = [px + pw * .25, py + ph2 * .88], B = [px + pw * .75, py + ph2 * .88], C = [px + pw * .6, py + ph2 * .62], pts = [A, B, C, A]; cx.strokeStyle = '#2563eb'; cx.lineWidth = 2; cx.beginPath(); cx.moveTo(A[0], A[1]); const sg2 = k2 * 3; for (let i = 0; i < 3; i++) { const kk = clamp(sg2 - i, 0, 1); if (kk > 0) cx.lineTo(lerp(pts[i][0], pts[i + 1][0], kk), lerp(pts[i][1], pts[i + 1][1], kk)); } cx.stroke(); }
      const n = Math.floor(T * .22) % 6 + 1; for (let k = 0; k < n; k++) { cx.fillStyle = '#fff'; cx.strokeStyle = '#cbd5e1'; cx.lineWidth = 1; rr(ix + iw * .8, iy + ih * .86 - k * 4, iw * .18, 5, 1); cx.fill(); cx.stroke(); }
    } else if (kind === 'flag') {
      const q = (T * .12) % 1, n = 9, FC = ['#ef4444', '#f59e0b', '#22c55e', '#3b82f6', '#a855f7'];
      cx.strokeStyle = '#475569'; cx.lineWidth = 1.5; cx.beginPath(); for (let k = 0; k <= 30; k++) { const xx = ix + iw * k / 30, yy = iy + ih * (.1 + .14 * Math.sin(Math.PI * k / 30)); k ? cx.lineTo(xx, yy) : cx.moveTo(xx, yy); } cx.stroke();
      for (let i = 0; i < n; i++) { const a = clamp(q * 1.25 * n - i, 0, 1); if (a <= 0) continue; const xx = ix + iw * (i + .5) / n, yy = iy + ih * (.1 + .14 * Math.sin(Math.PI * (i + .5) / n)), sw = Math.sin(T * 3 + i) * 2; cx.globalAlpha = a; cx.fillStyle = FC[i % 5]; poly([[xx - iw * .045, yy], [xx + iw * .045, yy], [xx + sw, yy + ih * .18 * a]]); cx.fill(); cx.globalAlpha = 1; }
      const L = ['プログラム', 'かかりの表', '用具の点検']; cx.font = '800 ' + Math.max(10, 12.5 * u) + 'px ' + FONT; cx.textAlign = 'left';
      L.forEach((s, i) => { const done = q > .3 + i * .22; cx.fillStyle = done ? '#15803d' : '#475569'; cx.fillText((done ? '☑ ' : '☐ ') + s, ix + iw * .08, iy + ih * (.55 + i * .16)); });
    } else if (kind === 'phone') {
      const cxm = ix + iw * .26, cym = iy + ih * .5; cx.font = Math.round(ih * .4) + 'px "Segoe UI Emoji","Apple Color Emoji","Noto Color Emoji",sans-serif'; cx.textAlign = 'center'; cx.fillStyle = '#0f172a'; cx.fillText('☎️', cxm, cym);
      cx.strokeStyle = '#0891b2'; cx.lineWidth = 2; for (let k = 0; k < 3; k++) { const a = ((T * .8 + k / 3) % 1); cx.globalAlpha = 1 - a; cx.beginPath(); cx.arc(cxm, cym, ih * (.28 + a * .3), -1, .2); cx.stroke(); } cx.globalAlpha = 1;
      const tx = Math.floor(T / 2.4) % 2 ? ['ありがとう', 'ございます！'] : ['家でも', 'ほめます！']; cx.fillStyle = '#ecfeff'; rr(ix + iw * .53, iy + ih * .2, iw * .46, ih * .54, 10); cx.fill();
      cx.fillStyle = '#155e75'; cx.font = '800 ' + Math.max(10, 12 * u) + 'px ' + FONT; cx.fillText(tx[0], ix + iw * .76, iy + ih * .38, iw * .42); cx.fillText(tx[1], ix + iw * .76, iy + ih * .57, iw * .42);
    } else if (kind === 'note') {
      const q = (T * .2) % 1; cx.fillStyle = '#fef3c7'; rr(ix + iw * .1, iy + ih * .04, iw * .8, ih * .92, 4); cx.fill(); cx.strokeStyle = '#fbbf24'; cx.lineWidth = 1; for (let r = 0; r < 5; r++) ln(ix + iw * .16, iy + ih * (.26 + r * .15), ix + iw * .84, iy + ih * (.26 + r * .15));
      cx.strokeStyle = '#1e293b'; cx.lineWidth = 1.8; let pen = null; for (let r = 0; r < 4; r++) { const k = clamp(q * 4.4 - r, 0, 1); if (k <= 0) continue; cx.beginPath(); for (let i = 0; i <= 24 * k; i++) { const xx = ix + iw * (.18 + i * .026), yy = iy + ih * (.22 + r * .15) + Math.sin(i * 1.9 + r) * 2.4; i ? cx.lineTo(xx, yy) : cx.moveTo(xx, yy); if (k < 1) pen = [xx, yy]; } cx.stroke(); }
      if (pen) { cx.save(); cx.translate(pen[0], pen[1]); cx.rotate(-.9); cx.fillStyle = '#1d4ed8'; rr(0, -3, 32 * u, 6, 3); cx.fill(); cx.restore(); }
    } else {
      const q = (T * .25) % 1; cx.fillStyle = '#1e293b'; rr(ix + iw * .08, iy + ih * .04, iw * .84, ih * .74, 6); cx.fill(); cx.fillStyle = '#e0f2fe'; rr(ix + iw * .11, iy + ih * .08, iw * .78, ih * .66, 3); cx.fill();
      cx.fillStyle = '#334155'; for (let r = 0; r < 5; r++) { const k = clamp(q * 6 - r, 0, 1); cx.fillRect(ix + iw * .16, iy + ih * (.15 + r * .11), iw * .62 * k * (.6 + .4 * hsh(r, 3)), ih * .045); }
      cx.fillStyle = '#94a3b8'; rr(ix + iw * .02, iy + ih * .82, iw * .96, ih * .14, 4); cx.fill(); cx.fillStyle = '#fff'; const kx = Math.floor(T * 9) % 10; rr(ix + iw * (.06 + kx * .09), iy + ih * .85, iw * .07, ih * .08, 2); cx.fill();
    }
    cx.restore();
  }
"""

JS += r"""
  // ---------- 校庭 ----------
  function PY(x, y) { const s = lerp(.6, 1.12, y) * G.u; return [lerp(lerp(W * .1, -W * .05, y), lerp(W * .9, W * 1.05, y), x), lerp(Hh * .43, Hh * .985, y), s]; }
  function drawYard(mode, f, t) {
    const sk = sky(t), nt = night(t), T = an.T, u = G.u, hz = Hh * .43;
    const gr = cx.createLinearGradient(0, 0, 0, hz); gr.addColorStop(0, sk[0]); gr.addColorStop(1, sk[1]); cx.fillStyle = gr; cx.fillRect(0, 0, W, hz);
    const sq = ss(360, 1060, t), sx = W * (.12 + .76 * sq), sy = Hh * (.34 - .26 * Math.sin(Math.PI * sq));
    if (nt < .9) { cx.fillStyle = 'rgba(255,' + Math.round(lerp(245, 170, dusk(t))) + ',' + Math.round(lerp(190, 90, dusk(t))) + ',' + (1 - nt).toFixed(3) + ')'; circ(sx, sy, 13 * u); cx.fill(); }
    if (nt > .3) { cx.fillStyle = 'rgba(255,255,255,' + (nt * .9).toFixed(3) + ')'; for (let k = 0; k < 26; k++) cx.fillRect(hsh(k, 31) * W, hsh(k, 32) * hz * .55, 1.6, 1.6); cx.fillStyle = 'rgba(254,249,195,' + nt.toFixed(3) + ')'; circ(W * .8, Hh * .09, 9 * u); cx.fill(); }
    cx.fillStyle = 'rgba(255,255,255,' + (.85 * (1 - nt)).toFixed(3) + ')'; for (let k = 0; k < 3; k++) { const cxx = ((T * 6 * (1 + k * .3) + k * W * .4) % (W + 160)) - 80, cy = Hh * (.05 + k * .04); ell(cxx, cy, 30 * u, 8 * u); cx.fill(); ell(cxx + 18 * u, cy - 5 * u, 18 * u, 8 * u); cx.fill(); }
    // 校舎
    const bx = W * .14, bw = W * .72, by = Hh * .16, bh = hz - by;
    cx.fillStyle = '#2f6b3a'; circ(W * .07, hz - 14 * u, 26 * u); cx.fill(); circ(W * .93, hz - 14 * u, 26 * u); cx.fill();
    cx.fillStyle = '#f1e9d8'; cx.fillRect(bx, by, bw, bh); cx.fillRect(W * .44, by - bh * .2, W * .12, bh * .2); cx.fillStyle = '#cbbfa6'; cx.fillRect(bx, by, bw, bh * .05);
    for (let r = 0; r < 3; r++) for (let c = 0; c < 12; c++) { if (r === 2 && (c === 5 || c === 6)) continue; const lit = hsh(c, r + 40) < (mode === 'night' ? .22 : .5); cx.fillStyle = nt > .5 ? (lit ? '#fde68a' : '#334155') : mix('#cfe9ff', '#ffffff', .25 + .2 * hsh(c, r)); cx.fillRect(bx + bw * (.035 + c * .079), by + bh * (.12 + r * .28), bw * .055, bh * .17); }
    cx.fillStyle = '#8b7355'; cx.fillRect(W * .47, hz - bh * .24, W * .06, bh * .24);
    cx.fillStyle = '#fff'; circ(W * .5, by - bh * .09, bh * .075); cx.fill(); cx.strokeStyle = '#1f2937'; cx.lineWidth = 1.4; const ha = (t / 60 % 12) / 12 * 6.2832 - 1.5708, ma = (t % 60) / 60 * 6.2832 - 1.5708; ln(W * .5, by - bh * .09, W * .5 + Math.cos(ha) * bh * .04, by - bh * .09 + Math.sin(ha) * bh * .04); ln(W * .5, by - bh * .09, W * .5 + Math.cos(ma) * bh * .06, by - bh * .09 + Math.sin(ma) * bh * .06);
    // 地面とトラック
    cx.fillStyle = '#dcc197'; cx.fillRect(0, hz, W, Hh - hz);
    cx.strokeStyle = 'rgba(255,255,255,.85)'; cx.lineWidth = 2 * u; for (const k of [1, .8]) { cx.beginPath(); for (let a = 0; a <= 64; a++) { const th = a / 64 * 6.2832, p = PY(.5 + .38 * k * Math.cos(th), .52 + .36 * k * Math.sin(th)); a ? cx.lineTo(p[0], p[1]) : cx.moveTo(p[0], p[1]); } cx.stroke(); }
    const D = [], add = (y, fn) => D.push({ y, fn }), put = (x, y, o, say, col) => add(y, () => { const top = fig(PY(x, y), o); if (say) bubble(top[0], top[1] - (o.me ? 12 * u : 2), say, 1, col); });
    const ball = (x, y, z) => add(y, () => { const p = PY(x, y); cx.fillStyle = 'rgba(0,0,0,.15)'; ell(p[0], p[1], 4 * p[2], 1.6 * p[2]); cx.fill(); cx.fillStyle = '#fff'; cx.strokeStyle = '#475569'; cx.lineWidth = 1; circ(p[0], p[1] - (4 + z) * p[2], 3.6 * p[2]); cx.fill(); cx.stroke(); });
    let mx = .1, my = .22, mo = { face: true }, msay = '';
    if (mode === 'yasumi') {
      KIDS.forEach(k => {
        const i = k.i; let x, y; const o = { walk: true, stand: true };
        if (i < 9) { x = .5 + .34 * Math.sin(T * (.5 + .05 * i) + i * 1.7); y = .5 + .34 * Math.sin(T * (.43 + .04 * i) + i * 2.3); }
        else if (i < 15) { x = .74 + .15 * Math.sin(T * .7 + i); y = .62 + .2 * Math.cos(T * .6 + i * 1.9); }
        else if (i < 19) { x = .12 + (i - 15) * .055 + (i > 16 ? .02 : 0); y = .8; if (i === 15 || i === 18) { o.walk = false; o.hand = .5 + .5 * Math.sin(T * 7); } else { o.walk = false; o.jump = Math.max(0, Math.sin(T * 7 + .6)) * 6; } }
        else { x = .2 + (i - 19) * .06; y = .22 + .03 * Math.sin(T + i); o.walk = false; o.hand = i % 2 ? .8 : 0; }
        put(x, y, ko(k, o), hsh(i, Math.floor(T / 3) + 3) < .04 ? ['まてー！', 'パス！', 'いーれーて！'][i % 3] : '');
      });
      ball(.74 + .14 * Math.sin(T * 1.3), .62 + .18 * Math.sin(T * 1.7 + 1), Math.abs(Math.sin(T * 4)) * 5);
      add(.8, () => { const a = PY(.12, .8), b = PY(.305, .8), s = a[2]; cx.strokeStyle = '#be123c'; cx.lineWidth = 1.8 * s; cx.beginPath(); cx.moveTo(a[0] + 6 * s, a[1] - 14 * s); cx.quadraticCurveTo((a[0] + b[0]) / 2, a[1] - 14 * s - Math.cos(T * 7) * 30 * s, b[0] - 6 * s, b[1] - 14 * s); cx.stroke(); });
      add(.21, () => { const a = PY(.17, .2), b = PY(.47, .2), s = a[2]; cx.strokeStyle = '#64748b'; cx.lineWidth = 2.4 * s; ln(a[0], a[1], a[0], a[1] - 20 * s); ln(b[0], b[1], b[0], b[1] - 20 * s); ln(a[0], a[1] - 20 * s, b[0], b[1] - 20 * s); });
      const play = (st.school === 'e' ? st.cur === 'naka' : st.cur === 'hiru') && st.ch.yasumi === 0;
      if (play) { mx = .5 + .3 * Math.sin(T * .6 + 2); my = .5 + .3 * Math.sin(T * .5 + 4); mo = { walk: true }; msay = Math.floor(T / 2) % 2 ? 'まてまてー！' : ''; } else { mx = .9; my = .3; }
    } else if (mode === 'taiiku' || mode === 'bukatsu') {
      const run = mode === 'taiiku' ? 24 : 12;
      KIDS.forEach(k => {
        const i = k.i;
        if (i < run) { const th = T * .85 - i * (mode === 'taiiku' ? .24 : .3); put(.5 + .34 * Math.cos(th), .52 + .32 * Math.sin(th), ko(k, { walk: true, stand: true, shirt: mode === 'taiiku' ? '#f8fafc' : (i % 2 ? '#fde68a' : '#bfdbfe'), collar: null, cap: mode === 'taiiku' && st.school === 'e' })); }
        else { const pr = Math.floor((i - 12) / 2), left = i % 2 === 0; put(.3 + pr * .08 + (left ? -.0 : .0), left ? .42 : .64, ko(k, { stand: true, shirt: left ? '#fde68a' : '#bfdbfe', collar: null, hand: (tri(T * .5 + pr * .17) > .5) === left ? .7 : 0 })); if (left) ball(.3 + pr * .08, lerp(.44, .62, tri(T * .5 + pr * .17)), Math.sin(Math.PI * tri(T * .5 + pr * .17)) * 10); }
      });
      if (mode === 'taiiku') { mx = .5; my = .52; msay = Math.floor(T / 1.8) % 3 === 0 ? 'ピッ！' : Math.floor(T / 1.8) % 3 === 1 ? 'いいペース！' : ''; }
      else if (st.ch.bukatsu === 0) { const th = T * .85 + .5; mx = .5 + .34 * Math.cos(th); my = .52 + .32 * Math.sin(th); mo = { walk: true }; }
      else { mx = .5; my = .52; msay = st.ch.bukatsu === 2 ? (Math.floor(T / 2.5) % 2 ? 'きょうの メニューは？' : '') : (Math.floor(T / 2.5) % 2 ? 'ナイス パス！' : ''); }
    } else { mx = .5; my = lerp(.2, .9, clamp(an.endT / 6, 0, 1)); mo = { walk: an.endT < 6, face: true, bag: null }; }
    const mv = mode === 'night' ? false : moveMe(mx, my); if (mode === 'night') { an.tx = mx; an.ty = my; } if (mv) mo.walk = true;
    put(an.tx, an.ty, ME(mo), msay, '#ecfdf5');
    D.sort((a, b) => a.y - b.y).forEach(o => o.fn());
    ambient(t);
    if (mode === 'night') { pill('🌙 おつかれさまでした！', W / 2, Hh * .3, { fs: Math.max(15, 20 * u), bg: 'rgba(254,249,195,.95)', col: '#713f12' }); }
  }

  // ---------- 先生になるまでの道 ----------
  const STN = [['🎓', '教職課程'], ['🏫', '教育実習'], ['📜', '教員免許状'], ['📝', '採用試験'], ['🎉', '先生に！']];
  function drawIntro() {
    const u = G.u, T = an.T, q = clamp(st.introT / INTRO, 0, 1), idx = introIdx();
    const gr = cx.createLinearGradient(0, 0, 0, Hh); gr.addColorStop(0, '#93c5fd'); gr.addColorStop(.6, '#dbeafe'); gr.addColorStop(1, '#fef9c3'); cx.fillStyle = gr; cx.fillRect(0, 0, W, Hh);
    cx.fillStyle = 'rgba(255,255,255,.9)'; for (let k = 0; k < 3; k++) { const x = ((T * 8 * (1 + k * .3) + k * W * .45) % (W + 160)) - 80, y = Hh * (.14 + k * .07); ell(x, y, 34 * u, 9 * u); cx.fill(); ell(x + 20 * u, y - 6 * u, 20 * u, 9 * u); cx.fill(); }
    cx.fillStyle = '#86efac'; ell(W * .25, Hh * 1.02, W * .5, Hh * .3); cx.fill(); cx.fillStyle = '#4ade80'; ell(W * .8, Hh * 1.05, W * .55, Hh * .34); cx.fill();
    const pts = STN.map((s, i) => [W * (.11 + .195 * i), Hh * (.84 - .09 * i + (i % 2 ? .05 : 0))]);
    cx.strokeStyle = '#fff'; cx.lineWidth = 9 * u; cx.lineCap = 'round'; cx.lineJoin = 'round'; cx.beginPath(); pts.forEach((p, i) => i ? cx.lineTo(p[0], p[1]) : cx.moveTo(p[0], p[1])); cx.stroke();
    cx.strokeStyle = '#f59e0b'; cx.lineWidth = 3 * u; cx.setLineDash([8 * u, 8 * u]); cx.lineDashOffset = -T * 20; cx.beginPath(); pts.forEach((p, i) => i ? cx.lineTo(p[0], p[1]) : cx.moveTo(p[0], p[1])); cx.stroke(); cx.setLineDash([]);
    const pos = q * 5, seg = clamp(Math.floor(pos) , 0, 4), fr = clamp(pos - seg, 0, 1), mvk = ease(clamp(fr / .6, 0, 1));
    const from = seg === 0 ? [pts[0][0] - W * .1, pts[0][1] + Hh * .05] : pts[seg - 1], to = pts[seg], wx = lerp(from[0], to[0], mvk), wy = lerp(from[1], to[1], mvk);
    STN.forEach((s, i) => {
      const p = pts[i], reached = i < idx || (i === idx && mvk >= 1), r = (20 + (i === idx ? 3 * Math.sin(T * 5) : 0)) * u, cy = p[1] - 70 * u;
      cx.fillStyle = reached ? '#fff' : 'rgba(255,255,255,.7)'; circ(p[0], cy, r); cx.fill(); cx.strokeStyle = reached ? '#16a34a' : '#94a3b8'; cx.lineWidth = 3 * u; cx.stroke();
      cx.font = Math.round(22 * u) + 'px "Segoe UI Emoji","Apple Color Emoji","Noto Color Emoji",sans-serif'; cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.fillStyle = '#0f172a'; cx.globalAlpha = reached ? 1 : .55; cx.fillText(s[0], p[0], cy + 1); cx.globalAlpha = 1;
      pill(s[1], p[0], cy - r - 13 * u, { fs: Math.max(10, 12 * u), bg: reached ? '#16a34a' : 'rgba(51,65,85,.75)' });
    });
    fig([wx, wy, 1.5 * u], ME({ walk: mvk < 1, face: true }));
    if (idx === 4 && mvk >= 1) for (let k = 0; k < 40; k++) { const x = hsh(k, 51) * W, y = ((T * (60 + hsh(k, 52) * 80) + hsh(k, 53) * Hh) % Hh); cx.fillStyle = SH[k % 8]; cx.save(); cx.translate(x, y); cx.rotate(T * 3 + k); cx.fillRect(-3 * u, -2 * u, 6 * u, 4 * u); cx.restore(); }
    pill('先生になるまでの道', 8, 22 * Math.max(.9, u), { fs: Math.max(12.5, 15 * u), align: 'left' });
  }

  // ---------- 時計・場面の名前・1日のバー ----------
  function hud(t, label) {
    const u = clamp(G.u, .8, 1.3), r = 19 * u, x = 10 + r, y = 10 + r;
    cx.fillStyle = 'rgba(255,255,255,.96)'; circ(x, y, r + 3); cx.fill(); cx.strokeStyle = '#0f172a'; cx.lineWidth = 2; circ(x, y, r); cx.stroke();
    for (let k = 0; k < 12; k++) { const a = k / 12 * 6.2832; cx.lineWidth = k % 3 ? 1 : 2; ln(x + Math.cos(a) * r * .82, y + Math.sin(a) * r * .82, x + Math.cos(a) * r * .95, y + Math.sin(a) * r * .95); }
    const ha = (t / 60 % 12) / 12 * 6.2832 - 1.5708, ma = (t % 60) / 60 * 6.2832 - 1.5708; cx.lineCap = 'round'; cx.lineWidth = 3; ln(x, y, x + Math.cos(ha) * r * .5, y + Math.sin(ha) * r * .5); cx.lineWidth = 2; cx.strokeStyle = '#dc2626'; ln(x, y, x + Math.cos(ma) * r * .78, y + Math.sin(ma) * r * .78);
    pill(clock(t), x + r + 8, y - r * .35, { align: 'left', fs: 17 * u, bg: 'rgba(15,23,42,.82)' });
    if (SPEEDS[st.sp] > 1 && !st.paused && !st.pending) pill('⏩×' + SPEEDS[st.sp], x + r + 8 + 68 * u, y - r * .35, { align: 'left', fs: 11 * u, bg: 'rgba(220,38,38,.85)' });
    if (label) pill(label, 8, y + r + 16 * u, { align: 'left', fs: Math.max(11.5, 13 * u), bg: 'rgba(20,83,45,.9)', max: W - 16 });
    const bx = 10, bw = W - 20, by = Hh - 10, bh = 5, tot = planEnd - T0; cx.fillStyle = 'rgba(15,23,42,.55)'; rr(bx - 2, by - 2, bw + 4, bh + 4, 4); cx.fill();
    plan.forEach(s => { cx.fillStyle = (CATS.find(c => c[0] === s.cat) || CATS[7])[2]; cx.globalAlpha = s.t1 <= t ? 1 : .35; cx.fillRect(bx + bw * (s.t0 - T0) / tot, by, Math.max(1, bw * (s.t1 - s.t0) / tot - .6), bh); }); cx.globalAlpha = 1;
    cx.fillStyle = '#fff'; cx.strokeStyle = '#0f172a'; cx.lineWidth = 1.5; circ(bx + bw * clamp((t - T0) / tot, 0, 1), by + bh / 2, 5); cx.fill(); cx.stroke();
    if (an.chime > 0) { const a = clamp(Math.min(an.chime * 2.5, (2.2 - an.chime) * 5), 0, 1); pill(an.chimeTxt, W / 2 + Math.sin(an.T * 14) * 2 * a, Hh * .31, { fs: Math.max(13, 16 * u), bg: 'rgba(254,243,199,.97)', col: '#78350f', a, max: W - 16 }); }
    if (st.paused) pill('⏸ 一時停止中', W / 2, Hh - 30 * u, { fs: 12 * u });
  }
  function render() {
    const f3 = fit(cv); W = f3[0]; Hh = f3[1]; cx.setTransform(f3[2], 0, 0, f3[2], 0, 0); setG();
    if (st.phase === 'intro') { drawIntro(); }
    else if (st.phase === 'end') { drawYard('night', 1, st.t); hud(st.t, '退勤'); }
    else {
      const sg = segAt(st.t), f = clamp((st.t - sg.t0) / (sg.t1 - sg.t0), 0, 1); let sc = sg.scene, md = sg.mode;
      const yas = st.school === 'e' ? sg.id === 'naka' : sg.id === 'hiru';
      if (yas && st.ch.yasumi > 0) { sc = 'class'; md = st.ch.yasumi === 1 ? 'marumini' : 'hanashi'; }
      if (sg.id === 'shukkin' && st.ch.asa === 2) { sc = 'staff'; md = 'tea'; }
      const key = sc + md; if (key !== an.key) { an.key = key; an.fade = Math.max(an.fade, 1); }
      if (sc === 'class') drawClass(sg, f, md, st.t); else if (sc === 'yard') drawYard(md, f, st.t); else drawStaff(sg, f, md, st.t);
      hud(st.t, K(sg.label));
    }
    if (an.fade > .01) { cx.fillStyle = 'rgba(255,255,255,' + (an.fade * an.fade * .85).toFixed(3) + ')'; cx.fillRect(0, 0, W, Hh); }
  }

  // ---------- まとめのグラフ ----------
  function drawSum() {
    const c = $('snSum'); if (!st.sum || !c.clientWidth) return; const f3 = fit(c), w = f3[0], h = f3[1], x = c.getContext('2d'); x.setTransform(f3[2], 0, 0, f3[2], 0, 0); x.clearRect(0, 0, w, h);
    const sv = SV[st.school], rows = [['あなたの きょう', st.sum.cats, st.sum.zaiko], ['国の調査の平均', sv, sv.zaiko]];
    const max = Math.max(720, Math.ceil(Math.max(st.sum.zaiko, sv.zaiko) / 60) * 60), L = 8, bw = w - 16, p = ease(clamp(an.sumP, 0, 1)), fs = clamp(w / 42, 11, 14), bh = Math.min(h * .2, 46);
    rows.forEach((r, i) => {
      const y0 = h * (.04 + i * .42); x.fillStyle = '#14181d'; x.font = '800 ' + (fs + 1) + 'px ' + FONT; x.textAlign = 'left'; x.textBaseline = 'alphabetic'; x.fillText(r[0] + '（学校に ' + hmS(r[2]) + '）', L, y0 + fs + 2);
      let xx = L; const by = y0 + fs + 10; x.fillStyle = '#eef2f7'; x.fillRect(L, by, bw, bh);
      CATS.forEach(cn => { const v = r[1][cn[0]] || 0, ww = bw * v / max * p; if (ww <= 0) return; x.fillStyle = cn[2]; x.fillRect(xx, by, Math.max(0, ww - 1), bh); if (ww > fs * 3) { x.fillStyle = '#fff'; x.font = '700 ' + (fs - 1) + 'px ' + FONT; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(Math.floor(v / 60) + ':' + String(v % 60).padStart(2, '0'), xx + ww / 2, by + bh / 2); } xx += ww; });
    });
    x.strokeStyle = '#cbd5e1'; x.fillStyle = '#64748b'; x.font = '600 ' + (fs - 1) + 'px ' + FONT; x.textAlign = 'center'; x.textBaseline = 'alphabetic';
    for (let m = 0; m <= max; m += 120) { const xx = L + bw * m / max; x.beginPath(); x.moveTo(xx, h * .88); x.lineTo(xx, h * .91); x.stroke(); if (w >= 430 || m % 240 === 0) x.fillText(m / 60 + '時間', clamp(xx, L + 18, L + bw - 20), h * .98); }
  }

  // ---------- 動かす ----------
  function snap() { an.md = { rikai: st.m.rikai, fun: st.m.fun, genki: st.m.genki, shigoto: shigoto() }; an.fade = 0; an.chime = 0; if (st.sum) an.sumP = 1; meterUi(true); }
  let tPrev = performance.now(); an.endT = 0;
  function loop(now) {
    const dt = Math.min(.05, Math.max(0, (now - tPrev) / 1000)); tPrev = now; an.dt = dt;
    if (!st.paused) {
      an.T += dt;
      if (st.phase === 'intro') { st.introT += dt * (st.sp ? 2.5 : 1); if (st.introT >= INTRO) startDay(); else renderBox(); }
      else if (st.phase === 'day' && !st.pending) advance(dt * MPS * SPEEDS[st.sp]);
      else if (st.phase === 'end') { an.endT += dt; an.sumP = Math.min(1, an.sumP + dt * .7); }
      an.chime = Math.max(0, an.chime - dt); an.fade = Math.max(0, an.fade - dt * 2.4);
    }
    if (st.phase !== 'end') an.endT = 0;
    meterUi(false);
    const ci = Math.floor(now / 1300) % 12; if (ci !== an.cal) { an.cal = ci; const el = $('snCal').children; for (let i = 0; i < el.length; i++) el[i].classList.toggle('on', i === ci); }
    render(); if (st.phase === 'end') drawSum();
    requestAnimationFrame(loop);
  }

  // ---------- ボタン ----------
  $('snBox').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.skip) startDay(); else if (b.dataset.i != null) choose(+b.dataset.i); });
  $('snSw').addEventListener('click', e => { const b = e.target.closest('button'); if (b && b.dataset.s !== st.school) reset(b.dataset.s); });
  $('snPlay').addEventListener('click', () => { st.paused = !st.paused; ctrlUi(); });
  $('snSpd').addEventListener('click', () => { st.sp = (st.sp + 1) % SPEEDS.length; ctrlUi(); });
  $('snRe').addEventListener('click', () => reset(st.school));
  $('snSnd').addEventListener('click', () => { snd = !snd; $('snSnd').textContent = snd ? '🔔 音' : '🔕 音'; $('snSnd').setAttribute('aria-pressed', snd ? 'true' : 'false'); if (snd) { const s = st.sp; st.sp = 0; bell(); st.sp = s; } });
  const stage = $('snStage');
  function fsUi() { const on = document.fullscreenElement === stage || document.webkitFullscreenElement === stage || stage.classList.contains('sn-fs'); $('snFs').textContent = on ? '✕ もどる' : '⛶ 全画面'; }
  $('snFs').addEventListener('click', () => {
    if (document.fullscreenElement || document.webkitFullscreenElement) { (document.exitFullscreen || document.webkitExitFullscreen).call(document); }
    else if (stage.classList.contains('sn-fs')) stage.classList.remove('sn-fs');
    else if (stage.requestFullscreen) stage.requestFullscreen().catch(() => { stage.classList.add('sn-fs'); fsUi(); });
    else if (stage.webkitRequestFullscreen) stage.webkitRequestFullscreen();
    else stage.classList.add('sn-fs');
    fsUi();
  });
  document.addEventListener('fullscreenchange', fsUi); document.addEventListener('webkitfullscreenchange', fsUi);
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { const b = $('copyBtn'); try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); b.textContent = 'コピーしました'; } catch (e) { b.textContent = 'コピーできませんでした'; } setTimeout(() => { b.textContent = '結果をコピー'; }, 1600); });

  // ---------- はじめる ----------
  reset('e'); meterUi(true); render();
  requestAnimationFrame(loop);
  window.__t = {
    set(o) {
      o = o || {};
      if ((o.school && o.school !== st.school) || o.reset) reset(o.school || st.school);
      if (o.speed != null) { const i = SPEEDS.indexOf(+o.speed); st.sp = i < 0 ? 0 : i; }
      if (o.paused != null) st.paused = !!o.paused;
      if (o.introT != null && st.phase === 'intro') { st.introT = clamp(+o.introT, 0, INTRO - .01); boxKey = ''; renderBox(); }
      if (o.skipIntro && st.phase === 'intro') startDay();
      if (o.T != null) an.T = +o.T;
      ctrlUi(); snap(); render(); return this.s;
    },
    step(min) { if (st.phase === 'intro') startDay(); advance(Math.max(0, +min || 0)); an.T += .37; an.dt = 1; an.tx = -9; snap(); render(); render(); an.dt = 1 / 60; if (st.phase === 'end') { an.endT = 6; render(); drawSum(); } return this.s; },
    choose(i) { if (!st.pending) return false; choose(clamp(i | 0, 0, st.pending.opts.length - 1)); snap(); render(); return true; },
    auto(pat) { pat = pat || []; let n = 0, g = 0; if (st.phase === 'intro') startDay(); while (st.phase === 'day' && g++ < 5000) { if (st.pending) { choose(clamp(pat[n] | 0, 0, st.pending.opts.length - 1)); n++; } else advance(5); } an.endT = 6; snap(); render(); drawSum(); return this.s; },
    get s() {
      const sg = st.phase === 'day' ? segAt(st.t) : null;
      return { school: st.school, phase: st.phase, time: clock(st.t), min: st.t, scene: sg ? sg.scene : st.phase, seg: sg ? sg.id : st.phase, label: sg ? sg.label : '', paused: st.paused, speed: SPEEDS[st.sp],
        meters: { rikai: Math.round(st.m.rikai), fun: Math.round(st.m.fun), genki: Math.round(st.m.genki), shigoto: Math.round(shigoto()) }, tasks: Object.assign({}, st.tasks),
        pending: st.pending ? { id: st.pending.id, title: st.pending.title, options: st.pending.opts.map(o => o.t) } : null, choices: Object.assign({}, st.ch), done: st.phase === 'end', planEnd: clock(planEnd),
        summary: st.sum, share: shareText() };
    },
  };
})();
"""
JS = (JS.replace("__SEG__", json.dumps(SEG, ensure_ascii=False)).replace("__END__", json.dumps(END)).replace("__AFTER__", json.dumps(AFTER, ensure_ascii=False))
      .replace("__SV__", json.dumps(SV)).replace("__CATS__", json.dumps([list(c) for c in CATS], ensure_ascii=False)).replace("__CAL__", json.dumps([list(c) for c in CAL], ensure_ascii=False)))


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
    <p class="sn-note">{esc(NOTE)}</p>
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
    for k in "ej":
        lo, hi = day_range(k)
        print(SCHOOL[k], "授業", hm(jugyo_min(k)), "／退勤", hc(lo), "〜", hc(hi), "／学校に", hm(lo - 450), "〜", hm(hi - 450), "／調査", hm(SV[k]["zaiko"]), SV[k])
