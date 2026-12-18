# -*- coding: utf-8 -*-
"""自分だけの学校を作るシミュレーター（2026-12-18・リクエスト「学校」）
   sims/gakkou-tsukuru/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_gakkou_tsukuru.py
   ① 上から見た敷地のマス目に、教室・ろうか・校庭・体育館・プール・図書室・理科室・音楽室・図工室・給食室・保健室・職員室・トイレ・花だんを置く
   ② チャイムが鳴ると子どもが登校し、時間わりにそって教室を移動し、休み時間に校庭へ出る（Canvas）
   ③ 4つの点数（たのしさ・まなび・あんぜん・ゆとり＝こみぐあい）  ④ 学校の1日のグラフ  ⑤ 国のきまりとくらべる
   ※ 小学校の数・児童数・教員数は 文部科学省「令和8年度学校基本統計（学校基本調査の結果）確定値」（STAT）。
   ※ 1クラスの人数・学校にそなえる施設・面積・授業時数は法令（e-Gov法令検索）。外国の学級の人数は 文部科学省「諸外国の教育統計」令和7（2025）年版。
   ※ 子どもの動き方、1日の時こく、点数の式（CFG）は、このページで決めた設定（めやす）。実在の学校は出さない。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "gakkou-tsukuru"
NAME = "自分だけの学校を作るシミュレーター"
CAT = "あそぶ・実験"
REQ = "学校"   # 読者のリクエスト（原文のまま）
TITLE = "自分だけの学校を作るシミュレーター｜教室・校庭・ろうかをならべて、時間わりで子どもが動く｜シミュラボ"
DESC = ("上から見た敷地のマス目に、教室・ろうか・校庭・体育館・プール・図書室・理科室・音楽室・給食室・保健室・トイレなどを置いて、自分だけの学校を作るシミュレーター。"
        "チャイムが鳴ると子どもたちが登校し、時間わりにそって教室を移動し、休み時間に校庭へ出ます。たのしさ・まなび・あんぜん・こみぐあいの点数と、計算式も全部のせています。")
OG_T = "自分だけの学校を作るシミュレーター"
OG_D = "教室・ろうか・校庭をならべてチャイムを鳴らすと、子どもたちが登校して時間わりどおりに動く。たのしさ・まなび・あんぜん・こみぐあいは何点？"
H1 = "自分だけの学校を作る<br>シミュレーター"
LEAD = ("マス目に教室やろうか、校庭を置いて、自分だけの学校を作りましょう。チャイムが鳴ると、子どもたちが校門から登校して、時間わりのとおりに教室を移動します。"
        "ろうかがつながっているか、トイレが遠すぎないかで、4つの点数が変わります。")
NOTE = ("日本の小学校の数や児童の数は、文部科学省の令和8年度学校基本統計、1クラスの人数や学校にそなえる部屋は法令の数字です。"
        "子どもの動き方、1日の時こく、点数の計算式は、このページで決めた設定（めやす）で、本当の学校を採点するものではありません（式は下の解説に全部のせています）。")

# ---------- 設定（めやす）。JS にそのまま渡す。本文の表もここから作る ----------
# kind: walk＝子どもが歩く所／room＝となりのろうか・校庭から入る部屋／deco＝かざり
TYPES = [
    dict(id="hall", n="ろうか", e="🟫", kind="walk", bg="#e9cf9c", tip="子どもが歩く所。部屋どうしをつなぐ"),
    dict(id="yard", n="校庭", e="🏃", kind="walk", bg="#ecdcae", tip="休み時間に遊ぶ所。歩いて通ることもできる"),
    dict(id="class", n="教室", e="✏️", kind="room", tag="教", bg="#fff7e0", tip="1マスが1クラス。置いた数だけ子どもがふえる"),
    dict(id="wc", n="トイレ", e="🚻", kind="room", tag="ト", bg="#e0e7ff", tip="休み時間に使う。1マスに1度に3人まで"),
    dict(id="gym", n="体育館", e="🏀", kind="room", tag="体", bg="#f3d9a4", tip="体育の授業で使う"),
    dict(id="pool", n="プール", e="🏊", kind="room", tag="プ", bg="#7dd3fc", tip="水泳の授業で使う"),
    dict(id="library", n="図書室", e="📖", kind="room", tag="図", bg="#fde7c7", tip="読書の授業と、休み時間に使う"),
    dict(id="science", n="理科室", e="🧪", kind="room", tag="理", bg="#d9f2e6", tip="理科の授業で使う"),
    dict(id="music", n="音楽室", e="🎹", kind="room", tag="音", bg="#fbdcec", tip="音楽の授業で使う"),
    dict(id="art", n="図工室", e="🎨", kind="room", tag="工", bg="#e9e2fb", tip="図工の授業で使う"),
    dict(id="lunch", n="給食室", e="🍲", kind="room", tag="給", bg="#ffe3cf", tip="給食当番が給食を取りに行く"),
    dict(id="nurse", n="保健室", e="🩹", kind="room", tag="保", bg="#e3f6ff", tip="けがや病気のときに行く"),
    dict(id="staff", n="職員室", e="📋", kind="room", tag="職", bg="#e5e7eb", tip="先生がじゅんびをする部屋"),
    dict(id="flower", n="花だん", e="🌷", kind="deco", bg="#bfe3a3", tip="かざり。どこに置いてもよい"),
]
# room: その教科で使う部屋／fun: 「体を動かす・つくる」教科
SUBJ = [
    dict(id="kokugo", n="国語", room="class", fun=0, col="#ef4444"), dict(id="sansu", n="算数", room="class", fun=0, col="#3b82f6"),
    dict(id="shakai", n="社会", room="class", fun=0, col="#a16207"), dict(id="eigo", n="外国語", room="class", fun=0, col="#0891b2"),
    dict(id="rika", n="理科", room="science", fun=0, col="#16a34a"), dict(id="ongaku", n="音楽", room="music", fun=1, col="#db2777"),
    dict(id="zuko", n="図工", room="art", fun=1, col="#7c3aed"), dict(id="taiiku", n="体育", room="gym", fun=1, col="#ea580c"),
    dict(id="suiei", n="水泳", room="pool", fun=1, col="#0284c7"), dict(id="dokusho", n="読書", room="library", fun=0, col="#b45309"),
]
COLS, ROWS = 10, 9
K = dict(
    COLS=COLS, ROWS=ROWS, GATE=(ROWS - 1) * COLS + 4, SEED=4107,   # 校門のマス（いちばん下の列・左から5番目）
    START_H=8, T_ARR=25, T_HR=15, T_LES=45, T_GAP=5, T_REC=20, T_LUNCH=45, T_CLEAN=15, T_BYE=10, T_LEAVE=20,   # 分。授業の45分だけは学校教育法施行規則の1単位時間
    ARR_SPAN=40, LEAVE_SPAN=14, DELAY=8, LATE=6, LOG=10,           # ここから下は「こま」＝30秒。1こまで1マス歩く
    CAP_OK=5, CAP_MAX=9, PAT=6,                                    # ろうか1マスに6人以上で「こんでいる」。9人いるマスには入れない
    WC_P=.22, WC_CAP=3, WC_DW=4, YARD_P=.6, LIB_P=.1, PLAY_MIN=10, WANDER=.5,
    LUNCH_N=4, LUNCH_DW=3, LUNCH_LIM=30, CLEAN_R=4,
    SIZE0=28, SIZE_MIN=10, CLASS_MAX=35, SIZE_OK=20, Y_PER=14, W_NEAR=5, D_OK=6, D_SPAN=10, BAL_N=5, FUN_N=2,
    M_CLASS=20, M_ROOM=45, M_LIB=15, M_BAL=20,                                   # まなび100点
    T_YARD=30, T_PLAY=25, T_GYM=6, T_POOL=5, T_FLOWER=4, T_LUNCHP=15, T_FUN=15,   # たのしさ100点
    A_NURSE=20, A_STAFF=12, A_LINK=20, A_GATE=18, A_WC=15, A_CROWD=15,            # あんぜん100点
    Y_HALL=40, Y_SIZE=20, Y_YARD=20, Y_WC=20,                                     # ゆとり（こみぐあい）100点
)
assert K["M_CLASS"] + K["M_ROOM"] + K["M_LIB"] + K["M_BAL"] == 100
assert K["T_YARD"] + K["T_PLAY"] + K["T_GYM"] + K["T_POOL"] + K["T_FLOWER"] + K["T_LUNCHP"] + K["T_FUN"] == 100
assert K["A_NURSE"] + K["A_STAFF"] + K["A_LINK"] + K["A_GATE"] + K["A_WC"] + K["A_CROWD"] == 100
assert K["Y_HALL"] + K["Y_SIZE"] + K["Y_YARD"] + K["Y_WC"] == 100
TT0 = ["kokugo", "sansu", "rika", "taiiku", "ongaku", "shakai"]
START = [(4, 7, "hall"), (4, 6, "hall"), (4, 5, "hall")] + [(x, 4, "hall") for x in range(1, 8)] \
    + [(2, 3, "class"), (3, 3, "class"), (5, 3, "class"), (6, 3, "class"), (7, 5, "wc")] \
    + [(x, y, "yard") for x in (1, 2, 3) for y in (6, 7)]
CFG = dict(types=TYPES, subj=SUBJ, k=K, start=START, tt0=TT0)

# ---------- 公的な数字 ----------
U = dict(
    kihon="https://www.mext.go.jp/content/20261216-mxt_chousa01-000050842_01.pdf.pdf",
    kihon_top="https://www.mext.go.jp/b_menu/toukei/chousa01/kihon/kekka/k_detail/2026_00001.htm",
    estat="https://www.e-stat.go.jp/stat-search/files?page=1&toukei=00400001&tstat=000001011528",
    hyojun="https://laws.e-gov.go.jp/law/333AC0000000116",
    secchi="https://laws.e-gov.go.jp/law/414M60000080014",
    sekou="https://laws.e-gov.go.jp/law/322M40000080011",
    hoken="https://laws.e-gov.go.jp/law/333AC0000000056",
    tosho="https://laws.e-gov.go.jp/law/328AC1000000185",
    kyushoku="https://laws.e-gov.go.jp/law/329AC0000000160",
    shogai="https://www.mext.go.jp/content/20250515-mxt_chousa01-000042476_01.pdf",
)
# 文部科学省「令和8年度学校基本統計（学校基本調査の結果）確定値」表1（令和8年5月1日現在・令和8年12月16日公表）
ES = dict(n=18383, kuni=66, kou=18065, shi=252, d_n=-224, kids=5654466, k_kuni=34101, k_kou=5542144, k_shi=78221, d_kids=-157909, teach=424389)
assert ES["kuni"] + ES["kou"] + ES["shi"] == ES["n"] and ES["k_kuni"] + ES["k_kou"] + ES["k_shi"] == ES["kids"]
PER_SCHOOL = ES["kids"] / ES["n"]          # 1校あたりの児童数（このページでわり算）
PER_TEACH = ES["kids"] / ES["teach"]       # 教員1人あたりの児童数（このページでわり算）
# 学校教育法施行規則 別表第一（第51条関係）第4学年の授業時数
G4 = [("国語", 245), ("社会", 90), ("算数", 175), ("理科", 105), ("音楽", 60), ("図画工作", 60), ("体育", 105),
      ("特別の教科 道徳", 35), ("外国語活動", 35), ("総合的な学習の時間", 70), ("特別活動", 35)]
TOTALS = [850, 910, 980, 1015, 1015, 1015]   # 第1〜第6学年の総授業時数
assert sum(h for _, h in G4) == TOTALS[3]


def area_house(n): return 500 if n <= 40 else 500 + 5 * (n - 40) if n <= 480 else 2700 + 3 * (n - 480)    # 小学校設置基準 別表イ
def area_yard(n): return 2400 if n <= 240 else 2400 + 10 * (n - 240) if n <= 720 else 7200                 # 小学校設置基準 別表ロ


assert area_house(480) == 2700 and area_yard(720) == 7200
TY = {t["id"]: t for t in TYPES}
SB = {s["id"]: s for s in SUBJ}


def tbl(head, rows, cls="tbl-scroll"):
    return (f'<div class="{cls}"><table><thead><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")


def hm(m):
    m += K["START_H"] * 60
    return f"{m // 60}:{m % 60:02d}"


def day_rows():
    rows, m = [], 0
    def add(label, dur, gap=0, what=""):
        nonlocal m
        m += gap
        rows.append((f"<b>{label}</b>", f"{hm(m)}〜{hm(m + dur)}", f"{dur}分", what))
        m += dur
    add("登校", K["T_ARR"], 0, "校門から自分の教室へ歩く")
    add("朝の会", K["T_HR"], 0, "教室")
    for i in range(6):
        add(f"{i + 1}時間目", K["T_LES"], K["T_GAP"], "時間わりの教科の部屋" + ("（なしにもできる）" if i == 5 else ""))
        if i == 1: add("中休み", K["T_REC"], 0, "校庭・図書室・トイレ・教室")
        if i == 3:
            add("給食", K["T_LUNCH"], 0, "当番が給食室へ取りに行き、教室で食べる")
            add("昼休み", K["T_REC"], 0, "校庭・図書室・トイレ・教室")
            add("そうじ", K["T_CLEAN"], 0, "教室と、近くのろうか（なしにもできる）")
    add("帰りの会", K["T_BYE"], K["T_GAP"], "教室")
    add("下校", K["T_LEAVE"], 0, "校門へ歩く")
    return rows


SCORE_ROWS = dict(
    M=[("教室がある", K["M_CLASS"], "校門からたどりつける教室が1つでもあれば満点"),
       ("正しい部屋で授業ができた", K["M_ROOM"], f'{K["M_ROOM"]}点 ×（その教科の部屋に、始まりから{K["LATE"] // 2}分以内に入れた子どもの割合）。部屋がない・足りない教科は0'),
       ("図書室がある", K["M_LIB"], "たどりつける図書室があれば満点"),
       ("時間わりのバランス", K["M_BAL"], f'{K["M_BAL"]}点 ×（時間わりに入れた教科の種類 ÷ {K["BAL_N"]}）。{K["BAL_N"]}種類以上で満点')],
    T=[("校庭の広さ", K["T_YARD"], f'{K["T_YARD"]}点 ×（校庭のマス × {K["Y_PER"]}人 ÷ 子どもの数）。1より大きいときは1'),
       ("休み時間に外で遊べた", K["T_PLAY"], f'{K["T_PLAY"]}点 ×（校庭に行きたかった子のうち、{K["PLAY_MIN"] // 2}分以上遊べた割合）'),
       ("体育館・プール・花だん", K["T_GYM"] + K["T_POOL"] + K["T_FLOWER"], f'体育館 {K["T_GYM"]}点／プール {K["T_POOL"]}点／花だん {K["T_FLOWER"]}点（あれば）'),
       ("給食が時間どおりにとどいた", K["T_LUNCHP"], f'{K["T_LUNCHP"]}点 ×（給食の始まりから{K["LUNCH_LIM"] // 2}分以内に、当番が教室にもどったクラスの割合）'),
       ("体を動かす・つくる教科", K["T_FUN"], f'{K["T_FUN"]}点 ×（時間わりの中の体育・水泳・音楽・図工のコマ数 ÷ {K["FUN_N"]}）。{K["FUN_N"]}コマ以上で満点')],
    A=[("保健室がある", K["A_NURSE"], "たどりつける保健室があれば満点"),
       ("職員室がある", K["A_STAFF"], "たどりつける職員室があれば満点"),
       ("全部の部屋がつながっている", K["A_LINK"], f'{K["A_LINK"]}点 ×（校門からたどりつける部屋の数 ÷ 置いた部屋の数）'),
       ("校門から教室が遠すぎない", K["A_GATE"], f'教室から校門までの平均が{K["D_OK"]}マス以内なら満点。{K["D_OK"] + K["D_SPAN"]}マスで0点'),
       ("トイレが近い", K["A_WC"], f'{K["A_WC"]}点 ×（トイレまで{K["W_NEAR"]}マス以内の教室の割合）'),
       ("ろうかがこみすぎない", K["A_CROWD"], f'{K["A_CROWD"]}点 ×（1 − ろうかで、こんだマスにいた時間の割合）')],
    Y=[("ろうかのゆとり", K["Y_HALL"], f'{K["Y_HALL"]}点 ×（1 − ろうかで、こんだマスにいた時間の割合）。1マスに{K["CAP_OK"] + 1}人以上で「こんでいる」'),
       ("1クラスの人数", K["Y_SIZE"], f'{K["SIZE_OK"]}人以下で満点、{K["CLASS_MAX"]}人で0点（その間はまっすぐな線）'),
       ("校庭のゆとり", K["Y_YARD"], f'{K["Y_YARD"]}点 ×（校庭のマス × {K["Y_PER"]}人 ÷ 子どもの数）。1より大きいときは1'),
       ("トイレに行けた", K["Y_WC"], f'{K["Y_WC"]}点 ×（休み時間にトイレに行きたかった子のうち、入れた割合）')],
)
for kk in SCORE_ROWS: assert sum(r[1] for r in SCORE_ROWS[kk]) == 100
SCORE_NAME = dict(M="📘 まなび", T="🎈 たのしさ", A="🛟 あんぜん", Y="🍃 ゆとり（こみぐあい）")


def score_tables():
    return "".join(f"<h3>{SCORE_NAME[k]}（100点）</h3>" + tbl(["項目", "満点", "計算のしかた"], [(f"<b>{a}</b>", f"{b}点", c) for a, b, c in SCORE_ROWS[k]]) for k in "MTAY")


WORLD = [
    ("日本", "小学校：35人（標準）", "法律で国が標準を決め、都道府県の教育委員会が基準を決める"),
    ("アメリカ", "州によってちがう。テキサス州の例：就学前〜4年生 22人（上限）", "決めている学年も、州によってちがう"),
    ("イギリス", "初等学校の1〜2年生：30人（上限）。3〜6年生：決まりなし", "1998年の法律で入った決まり"),
    ("フランス", "小学校：国全体の決まりはなし", "県にあたる単位の国の教育事務局長が、毎年決める"),
    ("ドイツ", "ノルトライン・ヴェストファーレン州の例：基礎学校（1〜4年生）は、児童29人までなら1学級", "30〜56人なら2学級（1学級15〜28人）"),
    ("中国", "小学校：都市部 40〜45人（標準）", "この数字を参考に、省などが決める"),
    ("韓国", "初等学校：国全体の決まりはなし", "広域市・道の教育庁の長（教育監）が決める"),
]

FAQ = [
    ("4つの点数は、どうやって決まるのですか？",
     "置いたものと、そのならべ方で決まります。まず、今の学校で1日（登校から下校まで）を計算の中で動かし、「正しい部屋で授業ができた割合」「ろうかがこんだ時間」「トイレに行けた割合」などを数えます。"
     "それを、このページの「点数の計算式」の表に当てはめて、まなび・たのしさ・あんぜん・ゆとり（こみぐあい）を100点満点で出します。式と点数は、このページで決めた設定（めやす）です。"),
    ("部屋を置いたのに、赤い「！」が出ます。",
     "その部屋が、校門からつながっていないしるしです。部屋は、となり（上下左右）のろうかか校庭から入ります。ろうかを置いて、校門（下のまん中）までつなげてください。"),
    ("時間わりに理科を入れたのに、まなびの点が上がりません。",
     "理科室がない、または足りないと、そのクラスは教室にのこり、「正しい部屋で授業ができた」に数えません。クラスごとに時間わりを1コマずつずらして回しているので、"
     "同じ教科が同じ時間に重なるほどクラスが多いときは、その部屋を2つ置くと全員が使えます。"),
    ("「こみぐあい」は、点が高いほうがよいのですか？",
     "はい。このページでは「ゆとり（こみぐあい）」として、すいているほど高い点にしています。ろうかを2列にする、1クラスの人数をへらす、校庭を広げる、トイレをふやすと上がります。"),
    ("日本に小学校はいくつありますか？",
     f'文部科学省の令和8年度学校基本統計（令和8年5月1日現在・確定値）では、小学校は{ES["n"]:,}校、児童は{ES["kids"]:,}人です。'
     f'わり算すると、1校あたり約{PER_SCHOOL:.1f}人になります（わり算はこのページで行いました）。'),
    ("1クラスは、何人までですか？",
     f'公立の小学校は、法律（公立義務教育諸学校の学級編制及び教職員定数の標準に関する法律 第3条）で、同じ学年の子どもで作る学級は{K["CLASS_MAX"]}人が標準です。'
     f'たとえば1学年が{K["CLASS_MAX"] + 1}人なら、2クラスに分かれます。都道府県の教育委員会は、これより少ない人数を基準にすることもできます。'),
    ("このシミュレーターは、本当の学校と同じですか？",
     "いいえ。子どもの歩く速さ、休み時間の行き先、1日の時こく、点数の式は、このページで決めた設定（めやす）です。本当の学校には、階だん、2階や3階、げた箱、特別支援学級の教室、先生の動きなど、"
     "ここに入れていないものがたくさんあります。実在の学校をまねたものでもありません。"),
]
REL = [("hakubutsukan-tsukuru", "🏛️", "博物館を作るシミュレーター"), ("gakkou-jikan-okane", "🎒", "学校の時間とお金シミュレーター"),
       ("gakkyu-hensei", "🧑‍🏫", "学級編成シミュレーター（35人学級）"), ("class-kumiawase", "🔀", "クラス分け組み合わせシミュレーター"),
       ("hinan-crowd", "🚪", "群衆避難シミュレーター"), ("queue-docchi", "🧍", "行列、1列並び vs レジ別 どっちが速い？")]
QUIZ = [
    (f"問1　公立の小学校で、同じ学年の子どもで作る1クラスの人数の標準は？", f'<b>{K["CLASS_MAX"]}人</b>（公立義務教育諸学校の学級編制及び教職員定数の標準に関する法律 第3条）。'),
    ("問2　小学校設置基準で、校舎に「少なくとも備える」と決められている部屋は？", "<b>教室（普通教室・特別教室など）、図書室、保健室、職員室</b>（第9条）。校舎と運動場のほかに、体育館も備えることになっています（第10条）。"),
    ("問3　小学校の授業の1単位時間は何分？", "<b>45分</b>（学校教育法施行規則 別表第一の備考）。"),
    (f"問4　令和8年5月1日現在、日本の小学校は何校？", f'<b>{ES["n"]:,}校</b>（文部科学省 令和8年度学校基本統計）。児童は{ES["kids"]:,}人です。'),
    ("問5　このシミュレーターで、ろうかがこんでしまうとき、どうすればよい？", "<b>ろうかを2列にする・回り道を作る・1クラスの人数をへらす</b>。同じ時間に同じ所を通る人がへると、こみにくくなります。"),
]

ARTICLE = f"""
<h2>先に答え：いい学校は「つながっている・近い・そろっている」</h2>
<p>このシミュレーターで点が高くなる学校には、3つの共通点があります。</p>
<ul>
<li><b>つながっている</b>：全部の部屋が、ろうかで校門までつながっている。ろうかは、人が多い所だけ2列にする。</li>
<li><b>近い</b>：トイレ・校庭・給食室が、教室から近い。遠いと、休み時間のうちに行って帰れません。</li>
<li><b>そろっている</b>：時間わりに入れた教科の部屋（理科室・音楽室・図工室・体育館・プール・図書室）と、保健室・職員室がある。</li>
</ul>
<p>下に、使い方、点数の計算式、そして本当の学校の数字（日本の小学校の数、1クラスの人数のきまり、学校にそなえる部屋）をまとめました。</p>

<h2>このシミュレーターのしくみ</h2>
<ul>
<li><b>置く</b>：パレットから置くものをえらび、マス目をタップ（クリック）します。同じものをもう一度タップすると消せます。「けす」をえらんでタップしても消せます。</li>
<li><b>つなぐ</b>：子どもは、ろうかと校庭の上を歩きます。教室などの部屋には、となり（上下左右）のろうか・校庭から入ります。校門（下のまん中）からつながっていない部屋には、赤い「！」が出ます。</li>
<li><b>教室＝クラス</b>：教室を1つ置くと、1クラスふえます。1クラスの人数は、スライダーで{K['SIZE_MIN']}人から{K['CLASS_MAX']}人まで変えられます（はじめは{K['SIZE0']}人）。</li>
<li><b>チャイムを鳴らす</b>：「▶ チャイムを鳴らす」をおすと、子どもが校門から登校し、時間わりのとおりに動きます。</li>
<li><b>時間わり</b>：1時間目から6時間目まで、教科をえらべます。クラスごとに1コマずつずらして回すので、1組が理科のとき、2組は次の教科をしています。</li>
<li><b>休み時間</b>：校庭に出る子、図書室に行く子、トイレに行く子、教室にのこる子に分かれます。</li>
<li><b>保存</b>：置いたもの・時間わり・クラスの人数は、このブラウザに自動で保存されます（「はじめから」で消せます）。どこにも送信しません。</li>
</ul>

<h2>点数の計算式（設定・めやす）</h2>
<p>点数は、まなび・たのしさ・あんぜん・ゆとり（こみぐあい）の4つで、それぞれ100点満点です。総合点は、4つの平均です。<b>この式と点数は、このページで決めた設定（めやす）</b>で、本当の学校のよしあしを決める式があるわけではありません。計算式はかくさず、全部ここにのせます。</p>
{score_tables()}
<h3>1日の時こく（設定）</h3>
<p>授業1コマの45分は、国の決まり（学校教育法施行規則）の1単位時間です。そのほかの時こくは、このページで決めた設定です。学校によってちがいます。</p>
{tbl(["すること", "時こく", "長さ", "子どもがいる所"], day_rows())}
<h3>子どもの動き方（設定）</h3>
<ul>
<li>計算は30秒を1こまとして進めます。子どもは1こまで1マス歩きます。</li>
<li>ろうか1マスに{K['CAP_OK'] + 1}人以上いると「こんでいる」。{K['CAP_MAX']}人いるマスには入れず、手前で待ちます（{K['PAT']}こま待ったら、すき間から進みます）。校庭は広いので、こみぐあいには数えません。</li>
<li>休み時間には、{K['YARD_P'] * 100:.0f}%の子が校庭へ、{K['LIB_P'] * 100:.0f}%の子が図書室へ行こうとします。のこりの子は教室にいます。また、{K['WC_P'] * 100:.0f}%の子は、先にトイレに行きます。</li>
<li>トイレは、1マスに1度に{K['WC_CAP']}人まで。1人{K['WC_DW'] // 2}分使います。いっぱいのときは、前で待ちます。</li>
<li>給食は、クラスの当番{K['LUNCH_N']}人が給食室へ取りに行き、教室にもどります。</li>
<li>体育は、体育館があれば体育館で、なければ校庭でします。理科・音楽・図工・水泳・読書は、その部屋がないと教室にのこります。1つの部屋を1度に使えるのは1クラスです。</li>
<li>子どもの数や行き先を決める乱数は、毎回同じものを使います。同じ学校なら、点数はいつも同じになります。</li>
</ul>

<h2>日本の小学校は、いくつある？</h2>
<p>文部科学省は、毎年5月1日現在の学校の数や子どもの数を「学校基本調査」で調べています。令和8年度（令和8年5月1日現在）の確定値は、次のとおりです。</p>
{tbl(["", "合計", "国立", "公立", "私立"], [("<b>小学校の数</b>", f'{ES["n"]:,}校', f'{ES["kuni"]}校', f'{ES["kou"]:,}校', f'{ES["shi"]}校'),
                                             ("<b>児童の数</b>", f'{ES["kids"]:,}人', f'{ES["k_kuni"]:,}人', f'{ES["k_kou"]:,}人', f'{ES["k_shi"]:,}人')])}
<ul>
<li>小学校の数は、前の年度より{-ES['d_n']}校へりました。児童の数は{-ES['d_kids']:,}人へって、調査が始まってからいちばん少なくなりました。</li>
<li>児童の数を学校の数でわると、<b>1校あたり約{PER_SCHOOL:.1f}人</b>です（わり算はこのページで行いました。大きな学校と小さな学校では、大きくちがいます）。</li>
<li>小学校の先生（本務の教員）は{ES['teach']:,}人です。児童の数を先生の数でわると、先生1人あたり約{PER_TEACH:.1f}人になります（これも、このページのわり算です。1クラスの人数とはちがいます）。</li>
</ul>
<p>このシミュレーターで、1クラス{K['SIZE0']}人の教室を11こ置くと{K['SIZE0'] * 11}人。日本の平均にいちばん近い大きさの学校になります。</p>

<h2>1クラスは、何人まで？</h2>
<p>公立の小学校の1クラスの人数は、「公立義務教育諸学校の学級編制及び教職員定数の標準に関する法律」の第3条で、標準が決められています。</p>
{tbl(["学級の分け方", "小学校の1クラスの人数（標準）"], [("同じ学年の子どもで作る学級", f'<b>{K["CLASS_MAX"]}人</b>'), ("2つの学年の子どもで作る学級（複式学級）", "16人（1年生をふくむときは8人）"), ("特別支援学級", "8人")])}
<ul>
<li>これは「これより多くしない」ための標準です。1学年が{K['CLASS_MAX']}人なら1クラス、{K['CLASS_MAX'] + 1}人なら2クラス（{(K['CLASS_MAX'] + 1) // 2}人ずつ）になります。</li>
<li>都道府県の教育委員会は、子どもの様子を考えて、これより少ない人数を基準にすることもできます。</li>
<li>中学校も、令和8年4月1日からの法律の表では35人になりました。ただし、令和10年3月31日までは、学年ごとに少しずつ進める決まり（経過措置）があります。</li>
<li>もう1つの決まり「小学校設置基準」の第4条は、1学級の児童数を、法令に特別の定めがある場合をのぞいて40人以下としています。</li>
</ul>
<p>くわしい計算は、<a href="../gakkyu-hensei/">学級編成シミュレーター</a>でためせます。</p>

<h2>学校に、かならずそなえる部屋</h2>
<p>文部科学省の「小学校設置基準」は、小学校を作るときの、いちばん下の基準です。</p>
<ul>
<li><b>校舎に少なくともそなえるもの</b>（第9条）：教室（普通教室、特別教室など）、図書室、保健室、職員室。</li>
<li><b>校舎と運動場のほかにそなえるもの</b>（第10条）：体育館（地域の特別な事情があるときをのぞく）。</li>
<li><b>保健室</b>：学校保健安全法の第7条も、健康診断や救急処置などのために、学校に保健室をもうけるとしています。</li>
<li><b>図書館</b>：学校図書館法の第3条は、「学校には、学校図書館を設けなければならない」としています。</li>
<li><b>給食</b>：学校給食法の第4条は、学校を作る人（市町村など）は、給食が行われるように「努めなければならない」としています。給食室は、設置基準の「少なくともそなえるもの」には入っていません。</li>
</ul>
<h3>校舎と運動場の広さ</h3>
<p>設置基準の別表は、児童の数に合わせて、校舎と運動場の面積（これ以上にする広さ）を決めています。</p>
{tbl(["児童の数", "校舎の面積（平方メートル）", "児童の数", "運動場の面積（平方メートル）"],
     [("1〜40人", "500", "1〜240人", "2,400"), ("41〜480人", "500 ＋ 5 ×（児童数 − 40）", "241〜720人", "2,400 ＋ 10 ×（児童数 − 240）"), ("481人以上", "2,700 ＋ 3 ×（児童数 − 480）", "721人以上", "7,200")])}
<p>たとえば、児童が{K['SIZE0'] * 4}人（{K['SIZE0']}人×4クラス）なら、校舎は{area_house(K['SIZE0'] * 4):,}平方メートル以上、運動場は{area_yard(K['SIZE0'] * 4):,}平方メートル以上。児童が{K['SIZE0'] * 11}人なら、校舎は{area_house(K['SIZE0'] * 11):,}平方メートル以上、運動場は{area_yard(K['SIZE0'] * 11):,}平方メートル以上です（式に当てはめて、このページで計算しました）。シミュレーターの「国のきまりとくらべる」には、今の学校の人数での数字が出ます。</p>

<h2>時間わりと、1年間の授業の時間</h2>
<p>小学校の授業の時間は、学校教育法施行規則の別表第一で、学年と教科ごとに標準が決められています。1単位時間は45分です。4年生は、次のとおりです。</p>
{tbl(["教科など（4年生）", "1年間の授業時数"], [(a, f"{b}") for a, b in G4] + [("<b>合計</b>", f"<b>{TOTALS[3]:,}</b>")])}
<p>1年間の合計は、1年生{TOTALS[0]}、2年生{TOTALS[1]}、3年生{TOTALS[2]}、4〜6年生は{TOTALS[3]:,}です。国語や算数が多く、音楽や図画工作は少なめです。このシミュレーターの時間わりは1日分だけなので、すきな教科をならべてかまいません。12年間の授業の時間やお金は、<a href="../gakkou-jikan-okane/">学校の時間とお金シミュレーター</a>で見られます。</p>

<h2>世界の「1クラスの人数」のきまり</h2>
<p>1クラスの人数の決め方は、国によってちがいます。文部科学省の「諸外国の教育統計」令和7（2025）年版にのっている、初等教育（小学校にあたる学校）のきまりです。</p>
{tbl(["国", "1クラスの人数のきまり", "だれが決めるか・メモ"], [(f"<b>{a}</b>", b, c) for a, b, c in WORLD])}
<p>国全体で数字を決めている国もあれば、州や地方にまかせている国もあります。なお、この資料では日本の中学校は40人とのっていますが、上に書いたとおり、令和8年4月から法律の表は35人に変わっています。</p>

<h2>たしかめクイズ</h2>
<div class="gt-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>学校は1階だけで、全部の部屋が1マスの大きさです。本当の体育館やプール、校庭は、教室よりずっと広いです。マスの数は、本当の広さを表していません。</li>
<li>階だん、げた箱、特別支援学級の教室、家庭科室、パソコンの部屋、先生や職員の動き、登下校の道、雨の日は入れていません。</li>
<li>全部のクラスを同じ人数にしています。学年のちがいも入れていません（1年生から6年生で、授業の数や教科はちがいます）。</li>
<li>給食は、給食室で作る形だけにしています。本当は、給食センターから運ぶ学校もあります。</li>
<li>休み時間の行き先の割合、歩く速さ、1日の時こく、点数の式は、このページで決めた設定（めやす）です。</li>
<li>実在の学校をまねたものではありません。絵は、ふんいきを伝えるための表現です。</li>
</ul>

<h2>まとめ</h2>
<p>学校は、教室だけではできていません。ろうかでつなぎ、トイレや校庭を近くに置き、理科室や図書室、保健室をそろえると、子どもが動きやすくなります。日本には{ES['n']:,}の小学校があり、1校あたりの児童は約{PER_SCHOOL:.0f}人です。自分の学校の校舎を思いうかべて、「なぜ、ここにトイレがあるのかな」と考えてみてください。</p>
"""

REFS = [
    f'文部科学省「令和8年度学校基本統計（学校基本調査の結果）確定値について公表します」（令和8年12月16日。調査期日：令和8年5月1日現在） <a href="{U["kihon"]}" target="_blank" rel="noopener">{U["kihon"]}</a> '
    f'／結果の概要のページ <a href="{U["kihon_top"]}" target="_blank" rel="noopener">{U["kihon_top"]}</a> '
    f'（表1：小学校 {ES["n"]:,}校〔国立{ES["kuni"]}・公立{ES["kou"]:,}・私立{ES["shi"]}〕、児童 {ES["kids"]:,}人〔国立{ES["k_kuni"]:,}・公立{ES["k_kou"]:,}・私立{ES["k_shi"]:,}〕、前年度より{-ES["d_n"]}校・{-ES["d_kids"]:,}人の減少、教員（本務者）{ES["teach"]:,}人）',
    f'政府統計の総合窓口 e-Stat「学校基本調査」 <a href="{H.escape(U["estat"])}" target="_blank" rel="noopener">{H.escape(U["estat"])}</a> （くわしい集計表）',
    f'公立義務教育諸学校の学級編制及び教職員定数の標準に関する法律（昭和33年法律第116号）第3条　e-Gov法令検索 <a href="{U["hyojun"]}" target="_blank" rel="noopener">{U["hyojun"]}</a> '
    f'（小学校：同学年の児童で編制する学級 35人、二の学年の児童で編制する学級 16人〔第1学年をふくむときは8人〕、特別支援学級 8人。中学校：同学年の生徒で編制する学級 35人〔令和8年4月1日施行。附則に令和10年3月31日までの経過措置〕）',
    f'小学校設置基準（平成14年文部科学省令第14号）第4条・第8条・第9条・第10条・別表　e-Gov法令検索 <a href="{U["secchi"]}" target="_blank" rel="noopener">{U["secchi"]}</a> '
    '（1学級の児童数は40人以下。校舎に備える施設：教室・図書室・保健室・職員室。体育館。校舎と運動場の面積の表）',
    f'学校教育法施行規則（昭和22年文部省令第11号）別表第一　e-Gov法令検索 <a href="{U["sekou"]}" target="_blank" rel="noopener">{U["sekou"]}</a> '
    f'（小学校の教科ごとの授業時数。総授業時数：{"・".join(f"{t:,}" for t in TOTALS)}。1単位時間は45分）',
    f'学校保健安全法（昭和33年法律第56号）第7条 <a href="{U["hoken"]}" target="_blank" rel="noopener">{U["hoken"]}</a> ／学校図書館法（昭和28年法律第185号）第3条 <a href="{U["tosho"]}" target="_blank" rel="noopener">{U["tosho"]}</a> '
    f'／学校給食法（昭和29年法律第160号）第4条 <a href="{U["kyushoku"]}" target="_blank" rel="noopener">{U["kyushoku"]}</a> （保健室・学校図書館・学校給食についての決まり）',
    f'文部科学省「諸外国の教育統計」令和7（2025）年版　2.1 学級編制基準 <a href="{U["shogai"]}" target="_blank" rel="noopener">{U["shogai"]}</a> '
    '（アメリカ〔テキサス州の例〕・イギリス・フランス・ドイツ〔ノルトライン・ヴェストファーレン州の例〕・中国・韓国の学級編制基準）',
    f'1校あたりの児童数（約{PER_SCHOOL:.1f}人）、教員1人あたりの児童数（約{PER_TEACH:.1f}人）、面積の計算の例は、上の資料の数字と式から、このページで計算したものです。上の資料は、2026年12月18日に開いて確かめました。',
    "置くものの種類、子どもの動き方（歩く速さ・休み時間の行き先の割合・トイレや給食の時間）、授業の45分をのぞく1日の時こく、4つの点数の式は、このページで決めた設定（めやす）です。実在の学校の数字ではありません。",
]

STAGE = r"""
<style>
.panel h2.gt-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.gt-h:first-child{margin-top:0}
.gt-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#eaf6e4;border:1.5px solid #a9d48f;border-radius:12px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.gt-req b{color:#2f6b1a;font-size:12.5px;white-space:nowrap}
.gt-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
.gt-cv{display:block;width:100%;border-radius:14px;border:1px solid #b9d7a4;background:#f4faef}
#gtCv{touch-action:manipulation;cursor:pointer;aspect-ratio:10/10.6;-webkit-user-select:none;user-select:none}
#gtMeter{aspect-ratio:16/7}
#gtDay{aspect-ratio:16/6.4}
.gt-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.gt-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.gt-ctrl .btn{width:auto;padding:11px 16px;min-height:44px}
.gt-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.gt-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 12px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px}
.gt-chips button.on{background:#e3f4d7;border-color:#3f8f1f;color:#23520f}
.gt-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center;flex:0 0 100%}
.gt-slider{margin-top:12px}
.gt-slider label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:14px;margin-bottom:4px}
.gt-slider label b{font-size:20px;color:#2f7d12;font-variant-numeric:tabular-nums;text-align:right}
.gt-slider input[type=range]{width:100%;height:34px;accent-color:#3f8f1f}
.gt-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:0 0 12px}
.gt-sum div{background:#eef8e6;border-radius:12px;padding:10px 6px;text-align:center;min-width:0}
.gt-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.gt-sum b{display:block;font-size:19px;color:#23520f;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.gt-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.gt-note{font-size:13.5px;color:var(--ink);background:#eef8e6;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700}
.gt-now{font-size:12.5px;line-height:1.7;margin:8px 0 0;color:var(--ink);background:#fff;border:1px solid var(--line);border-radius:10px;padding:8px 12px;overflow-wrap:anywhere}
.gt-now b{color:#2f7d12}
.gt-tool{font-size:13px;line-height:1.6;margin:8px 0 0;color:var(--ink)}
.gt-tt{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:6px;margin-top:8px}
.gt-tt label{display:block;font-size:11.5px;font-weight:800;color:var(--ink-2);min-width:0}
.gt-tt select{display:block;width:100%;margin-top:3px;font:inherit;font-size:14px;font-weight:700;padding:9px 4px;border:1.5px solid var(--line);border-radius:10px;background:#fff;color:var(--ink);min-height:44px}
.gt-tbl{overflow-x:auto;margin-top:10px}
.gt-tbl table{width:100%;border-collapse:collapse;font-size:12.5px;min-width:280px}
.gt-tbl th,.gt-tbl td{border:1px solid var(--line);padding:6px 8px;text-align:center}
.gt-tbl th{background:#f3faec}
.gt-tbl td:first-child{text-align:left}
.gt-tbl tr.sec td{background:#f8fafc;font-weight:800;text-align:left}
.gt-law{list-style:none;margin:10px 0 0;padding:0;font-size:13.5px;line-height:1.7}
.gt-law li{padding:6px 0;border-bottom:1px solid var(--line);display:grid;grid-template-columns:26px minmax(0,1fr);gap:4px}
.gt-law li i{font-style:normal;font-weight:900}
.gt-law li.ok i{color:#15803d}.gt-law li.ng i{color:#dc2626}
.gt-law small{color:var(--ink-2);display:block;font-size:12px}
.gt-end{background:linear-gradient(135deg,#eef8e6,#fff7d6);border:1px solid #cfe7bd;border-radius:14px;padding:14px 16px;margin-top:12px;font-size:14px;line-height:1.8}
.gt-end b{color:#2f7d12}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}
.gt-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.gt-quiz summary{cursor:pointer;font-weight:700}
.gt-quiz p{margin:8px 0 2px}
@media (max-width:760px){.gt-sum{grid-template-columns:repeat(2,minmax(0,1fr))}.gt-tt{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:640px){#gtMeter{aspect-ratio:1/1.02}#gtDay{aspect-ratio:16/11}.gt-sum b{font-size:17px}.gt-ctrl .btn{padding:11px 13px}.gt-slider label b{font-size:17px}.gt-chips button{padding:8px 10px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="gt-h">① 学校を作って、チャイムを鳴らす</h2>
    <div class="gt-sum">
      <div><span>📘 まなび</span><b id="sM"></b><small id="sMS"></small></div>
      <div><span>🎈 たのしさ</span><b id="sT"></b><small id="sTS"></small></div>
      <div><span>🛟 あんぜん</span><b id="sA"></b><small id="sAS"></small></div>
      <div><span>🍃 ゆとり（こみぐあい）</span><b id="sY"></b><small id="sYS"></small></div>
    </div>
    <canvas class="gt-cv" id="gtCv" aria-label="上から見た学校。マス目に教室・ろうか・校庭などがならび、子どもたちが時間わりにそって歩いています"></canvas>
    <p class="gt-now" id="gtNow" aria-live="off"></p>
    <p class="gt-hint">下のパレットで置くものをえらんで、<b>マス目をタップ</b>すると置けます。同じものをもう一度タップすると消えます。子どもは<b>ろうか</b>と<b>校庭</b>の上を歩くので、部屋のとなりにろうかを置き、<b>校門（下のまん中）までつなげて</b>ください。ろうかは、こむと<b>黄色→赤</b>になります。</p>
    <div class="gt-chips" id="gtTools" role="group" aria-label="置くものをえらぶ"></div>
    <p class="gt-tool" id="gtToolInfo"></p>
    <p class="gt-note" id="gtNote" aria-live="polite"></p>

    <div class="gt-ctrl">
      <button class="btn btn-primary" id="gtPlay" type="button">▶ チャイムを鳴らす</button>
      <button class="btn btn-ghost" id="gtAgain" type="button">⏮ 朝にもどす</button>
      <button class="btn btn-ghost" id="gtSnd" type="button" aria-pressed="false">🔇 音：オフ</button>
    </div>
    <div class="gt-chips" id="gtSpeed"><button type="button" data-v="4">ゆっくり</button><button type="button" data-v="10">ふつう</button><button type="button" data-v="30">はやい</button><button type="button" data-v="90">とてもはやい</button></div>

    <h2 class="gt-h">② 時間わりと、クラスの人数を決める</h2>
    <div class="gt-tt" id="gtTT"></div>
    <div class="gt-chips" id="gtClean"><button type="button" data-v="1">🧹 そうじ：あり</button><button type="button" data-v="0">そうじ：なし</button></div>
    <p class="gt-hint">クラスごとに、時間わりを1コマずつずらして回します（1組が1時間目に国語なら、2組は1時間目に2番目の教科）。給食と休み時間は、全部のクラスが同じ時間です。</p>
    <div class="gt-slider">
      <label for="gtSize"><span>👧 1クラスの人数</span><b id="gtSizeV"></b></label>
      <input type="range" id="gtSize" min="10" max="35" step="1" value="28" aria-label="1クラスの人数">
      <p class="gt-hint" id="gtSizeS" style="margin:2px 0 0"></p>
    </div>
    <div class="gt-ctrl">
      <button class="btn btn-ghost" id="gtClear" type="button">🧹 ぜんぶ消す</button>
      <button class="btn btn-ghost" id="gtRe" type="button">↩ はじめから</button>
    </div>

    <h2 class="gt-h">③ 4つの点数（うちわけ）</h2>
    <canvas class="gt-cv" id="gtMeter" aria-label="総合点のメーターと、まなび・たのしさ・あんぜん・ゆとりの点数のぼうグラフ"></canvas>
    <div class="gt-tbl" id="gtBreak"></div>
    <p class="gt-hint">それぞれ100点満点。総合点は4つの平均です。式は下の「点数の計算式」に全部のせています（このページで決めた設定・めやす）。</p>

    <h2 class="gt-h">④ 学校の1日：子どもは、どこにいる？</h2>
    <canvas class="gt-cv" id="gtDay" aria-label="登校から下校まで、教室・とくべつな部屋・校庭・ろうかにいる子どもの数を色分けしたグラフ"></canvas>
    <p class="gt-hint">今の学校で1日を動かしたとき、子どもがどこにいるかを5分ごとに数えたグラフです。休み時間に、校庭（緑）がふくらみます。</p>

    <h2 class="gt-h">⑤ 国のきまりとくらべる</h2>
    <ul class="gt-law" id="gtLaw"></ul>
    <p class="gt-hint">小学校設置基準（文部科学省令）などの決まりです。面積は、今の学校の子どもの数を、基準の式に当てはめた数字です（マスの数とは関係ありません）。</p>

    <div class="gt-end" id="gtEnd"></div>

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
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const TAU = Math.PI * 2, PI = Math.PI;
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';

  // ---------- 設定（めやす）。Python 側の CFG と同じもの ----------
  const CFG = /*CFG*/;
  const K = CFG.k, COLS = K.COLS, ROWS = K.ROWS, NC = COLS * ROWS, GATE = K.GATE;
  const TY = {}; CFG.types.forEach(t => { TY[t.id] = t; });
  const SB = {}; CFG.subj.forEach(s => { SB[s.id] = s; });
  const KEY = 'shimulabo-gakkou-tsukuru-v1';
  const NB = []; for (let c = 0; c < NC; c++) { const x = c % COLS, y = (c / COLS) | 0, a = []; if (y > 0) a.push(c - COLS); if (x < COLS - 1) a.push(c + 1); if (y < ROWS - 1) a.push(c + COLS); if (x > 0) a.push(c - 1); NB.push(a); }
  const isWalk = t => t === 'hall' || t === 'yard';
  const isRoom = t => !!t && TY[t].kind === 'room';

  // ---------- 状態 ----------
  const st = { g: [], tt: CFG.tt0.slice(), clean: 1, size: K.SIZE0, tool: 'hall', play: false, speed: 10, snd: false };
  let A = null, R0 = null, sim = null, fx = [], heat = new Float32Array(NC), acc = 0, TT = 0, domKey = '', hover = -1, msgT = -99, bellT = 0, ended = false;
  const disp = { tot: 0, parts: [0, 0, 0, 0], spark: 0 };
  function startGrid() { const g = new Array(NC).fill(''); CFG.start.forEach(([x, y, t]) => { g[y * COLS + x] = t; }); g[GATE] = 'hall'; return g; }
  function save() { try { localStorage.setItem(KEY, JSON.stringify({ v: 1, g: st.g, tt: st.tt, clean: st.clean, size: st.size })); } catch (_) { } }
  function load() {
    try {
      const o = JSON.parse(localStorage.getItem(KEY) || 'null'); if (!o || o.v !== 1 || !Array.isArray(o.g) || o.g.length !== NC) return false;
      st.g = o.g.map(t => (t && TY[t]) ? t : ''); st.g[GATE] = 'hall';
      if (Array.isArray(o.tt) && o.tt.length === 6 && o.tt.every((s, i) => SB[s] || (i === 5 && s === 'none'))) st.tt = o.tt.slice();
      st.clean = o.clean ? 1 : 0; st.size = clamp(Math.round(+o.size) || K.SIZE0, K.SIZE_MIN, K.CLASS_MAX); return true;
    } catch (_) { return false; }
  }
  const periods = () => st.tt.filter(s => s !== 'none');

  // ---------- つながりを調べる ----------
  function bfs(src) { const d = new Int16Array(NC).fill(-1), q = []; src.forEach(c => { if (d[c] < 0) { d[c] = 0; q.push(c); } }); for (let i = 0; i < q.length; i++) { const c = q[i]; for (const n of NB[c]) if (d[n] < 0 && isWalk(st.g[n])) { d[n] = d[c] + 1; q.push(n); } } return d; }
  function analyze() {
    const reach = bfs([GATE]), F = {}, accs = {}, R = {}, ok = new Uint8Array(NC), yards = []; let nRoom = 0, nOk = 0, flower = 0, hallN = 0;
    for (let c = 0; c < NC; c++) {
      const t = st.g[c]; if (!t) continue;
      if (t === 'flower') { flower++; continue; }
      if (t === 'yard') { if (reach[c] >= 0) yards.push(c); continue; }
      if (t === 'hall') { if (reach[c] >= 0) hallN++; continue; }
      nRoom++; const a = NB[c].filter(n => isWalk(st.g[n]) && reach[n] >= 0);
      if (a.length) { nOk++; ok[c] = 1; accs[c] = a; F[c] = bfs(a); (R[t] = R[t] || []).push(c); }
    }
    const classes = R.class || [], cf = {};
    let gd = 0, near = 0; classes.forEach(c => { let m = 1e9, w = 1e9; for (const a of accs[c]) { if (reach[a] < m) m = reach[a]; for (const wc of (R.wc || [])) { const d = F[wc][a]; if (d >= 0 && d < w) w = d; } } gd += m + 1; if (w + 1 <= K.W_NEAR) near++; });
    A = { reach, F, acc: accs, R, ok, yards, yardN: yards.length, Fy: yards.length ? bfs(yards) : null, classes, nRoom, nOk, nUn: nRoom - nOk, flower, hallN,
      gateDist: classes.length ? gd / classes.length : 0, wcNear: classes.length ? near / classes.length : 0,
      cellF(c) { return cf[c] || (cf[c] = bfs([c])); } };
  }

  // ---------- 1日のシミュレーション（1こま＝30秒） ----------
  function buildPhases() {
    const P = []; let m = 0, prev = 0;
    const add = (kind, label, dur, gap, p) => { m += gap || 0; P.push({ kind, label, t0: m * 2, t1: (m + dur) * 2, as: prev * 2, p: p == null ? -1 : p }); m += dur; prev = m; };
    add('arrive', '登校', K.T_ARR); add('hr', '朝の会', K.T_HR);
    periods().forEach((s, i) => { add('lesson', `${i + 1}時間目`, K.T_LES, K.T_GAP, i); if (i === 1) add('recess', '中休み', K.T_REC); if (i === 3) { add('lunch', '給食', K.T_LUNCH); add('recess', '昼休み', K.T_REC); if (st.clean) add('clean', 'そうじ', K.T_CLEAN); } });
    add('bye', '帰りの会', K.T_BYE, K.T_GAP); add('leave', '下校', K.T_LEAVE); return P;
  }
  function makeSim() {
    const r = rng(K.SEED), n = st.size, kids = [];
    const cls = A.classes.map((cell, ci) => ({ cell, ci, kids: [], back: 0, dutyN: 0, due: 0, cur: '', near: [] }));
    cls.forEach(c => {
      const f = A.F[c.cell]; for (let x = 0; x < NC; x++) if (f[x] >= 0 && f[x] <= K.CLEAN_R && st.g[x] === 'hall') c.near.push(x);
      for (let i = 0; i < n; i++) { const k = { id: kids.length, ci: c.ci, si: i, home: c.cell, c: -1, p: -1, in: -1, dk: c.cell, dc: -1, spawn: Math.floor(r() * K.ARR_SPAN), wait: 0, dwell: 0, need: '', due: 0, cred: 0, after: null, duty: 0, play: 0, yw: 0, pat: 0, mv: 0, idle: 0, gone: false, hue: (c.ci * 67 + 205) % 360, ox: (r() - .5) * .56, oy: (r() - .5) * .56 }; kids.push(k); c.kids.push(k); }
    });
    const S = { lessonNeed: 0, lessonOK: 0, moveNeed: 0, moveOK: 0, walkT: 0, crowdT: 0, wcNeed: 0, wcOK: 0, yardWant: 0, yardOK: 0, lunchNeed: 0, lunchOK: 0, miss: {}, peak: 0 };
    const s = { t: 0, r, occ: new Int16Array(NC), ins: new Int16Array(NC), kids, cls, S, ph: buildPhases(), pi: -1, done: false, log: [], prevKind: '' };
    s.end = s.ph[s.ph.length - 1].t1; return s;
  }
  const posOf = k => k.in >= 0 ? A.acc[k.in][0] : (k.c >= 0 ? k.c : GATE);
  function nearRoom(type, pos, used) { let b = -1, bd = 1e9; for (const rm of (A.R[type] || [])) { if (used && used[rm]) continue; const d = A.F[rm][pos]; if (d >= 0 && d < bd) { bd = d; b = rm; } } return b; }
  function setDest(s, k, dk, dc) { k.dk = dk; k.dc = dc == null ? -1 : dc; k.idle = 0; k.dwell = 0; k.pat = 0; k.wait = Math.floor(s.r() * K.DELAY); }
  function go(s, k, dk, need, due, cred) {
    const S = s.S; S.moveNeed++; if (need === 'L') S.lessonNeed++;
    if (k.in >= 0 && k.in === dk) { S.moveOK++; if (need === 'L') S.lessonOK += cred; k.dk = dk; k.idle = 0; k.dwell = 0; return; }
    setDest(s, k, dk); k.need = need; k.due = due; k.cred = cred;
  }
  function credit(s, k) { if (!k.need) return; if (s.t <= k.due) { s.S.moveOK++; if (k.need === 'L') s.S.lessonOK += k.cred; } k.need = ''; }
  function assign(s, ph) {
    const { kids, cls, S, r } = s;
    if (s.prevKind === 'recess') for (const k of kids) { if (k.yw && k.play >= K.PLAY_MIN) S.yardOK++; k.yw = 0; }
    s.prevKind = ph.kind;
    for (const k of kids) { k.need = ''; k.after = null; k.duty = 0; k.play = 0; }
    if (ph.kind === 'arrive') { for (const k of kids) { k.need = 'M'; k.due = ph.t1 + K.LATE; S.moveNeed++; } cls.forEach(c => { c.cur = '登校'; }); return; }
    if (ph.kind === 'hr') { cls.forEach(c => { c.cur = '朝の会（教室）'; }); return; }
    if (ph.kind === 'bye') { for (const k of kids) go(s, k, k.home, 'M', ph.t0 + K.LATE, 0); cls.forEach(c => { c.cur = '帰りの会（教室）'; }); return; }
    if (ph.kind === 'leave') { for (const k of kids) { setDest(s, k, 'gate'); k.wait = Math.floor(r() * K.LEAVE_SPAN); } cls.forEach(c => { c.cur = '下校'; }); return; }
    if (ph.kind === 'lesson') {
      const per = periods(), used = {};
      cls.forEach(c => {
        const sid = per[(ph.p + c.ci) % per.length], sb = SB[sid], pos = A.acc[c.cell][0]; let dk = c.cell, cred = 1, where = '教室';
        if (sb.room !== 'class') {
          const b = nearRoom(sb.room, pos, used);
          if (b >= 0) { used[b] = 1; dk = b; where = TY[sb.room].n; }
          else if (sid === 'taiiku' && A.yardN) { dk = 'yard'; where = '校庭'; }
          else { cred = 0; S.miss[sid] = (S.miss[sid] || 0) + 1; where = `教室。${TY[sb.room].n}が${(A.R[sb.room] || []).length ? '足りない' : 'ない'}`; }
        }
        c.cur = `${sb.n}（${where}）`; for (const k of c.kids) go(s, k, dk, 'L', ph.t0 + K.LATE, cred);
      }); return;
    }
    if (ph.kind === 'recess') {
      for (const k of kids) {
        const wc = r() < K.WC_P, x = r(), act = x < K.YARD_P ? 'yard' : x < K.YARD_P + K.LIB_P ? 'lib' : 'stay', pos = posOf(k); let dk = k.home;
        if (act === 'yard') { S.yardWant++; if (A.yardN) { dk = 'yard'; k.yw = 1; } } else if (act === 'lib') { const b = nearRoom('library', pos); if (b >= 0) dk = b; }
        if (wc) { S.wcNeed++; const w = nearRoom('wc', pos); if (w >= 0) { k.after = dk; dk = w; } }
        setDest(s, k, dk);
      }
      cls.forEach(c => { c.cur = ph.label; }); return;
    }
    if (ph.kind === 'lunch') {
      S.lunchNeed += cls.length;
      cls.forEach(c => { c.back = 0; c.due = ph.t0 + K.LUNCH_LIM; const lr = nearRoom('lunch', A.acc[c.cell][0]); c.dutyN = lr >= 0 ? Math.min(K.LUNCH_N, c.kids.length) : 0;
        c.kids.forEach((k, i) => { if (i < c.dutyN) { setDest(s, k, lr); k.duty = 1; } else setDest(s, k, k.home); }); c.cur = '給食' + (lr < 0 ? '（給食室がなくて、とどかない）' : ''); });
      return;
    }
    if (ph.kind === 'clean') { cls.forEach(c => { c.kids.forEach((k, i) => { if (i % 3 === 0 && c.near.length) setDest(s, k, 'cell', c.near[Math.floor(r() * c.near.length)]); else setDest(s, k, k.home); }); c.cur = 'そうじ'; }); }
  }
  const fieldOf = k => k.dk === 'yard' ? A.Fy : k.dk === 'gate' ? A.reach : k.dk === 'cell' ? A.cellF(k.dc) : A.F[k.dk];
  function stepK(s, k) {
    if (k.gone) return; const { occ, ins, S, r } = s, g = st.g;
    if (k.c < 0) { if (s.t >= k.spawn) { k.c = k.p = GATE; occ[GATE]++; } return; }
    if (k.wait > 0) { k.wait--; k.mv = 0; k.p = k.c; return; }
    if (k.in >= 0) {
      if (k.dk === k.in) {
        if (k.dwell > 0 && --k.dwell === 0) {
          if (g[k.in] === 'wc') { k.dk = k.after == null ? k.home : k.after; k.after = null; }
          else if (k.duty === 1) { k.duty = 2; k.dk = k.home; }
        }
        return;
      }
      const f = fieldOf(k), ac = A.acc[k.in]; let b = ac[0], bd = 1e9; if (f) for (const a of ac) { const d = f[a]; if (d >= 0 && d < bd) { bd = d; b = a; } }
      if (g[k.in] === 'wc') ins[k.in]--;
      k.from = k.in; k.in = -1; k.c = k.p = b; occ[b]++; k.mv = 0; return;
    }
    const cell = k.c; k.p = cell; k.mv = 0;
    if (g[cell] === 'hall' && !k.idle) { S.walkT++; if (occ[cell] > K.CAP_OK) S.crowdT++; }
    const f = fieldOf(k); if (!f || f[cell] < 0) { k.idle = 1; return; }
    if (f[cell] === 0) {
      if (typeof k.dk === 'number') {
        const room = k.dk; if (g[room] === 'wc') { if (ins[room] >= K.WC_CAP) return; ins[room]++; S.wcOK++; k.dwell = K.WC_DW; }
        occ[cell]--; k.in = room; credit(s, k);
        if (k.duty === 1 && g[room] === 'lunch') k.dwell = K.LUNCH_DW;
        else if (k.duty === 2 && room === k.home) { k.duty = 0; const c = s.cls[k.ci]; c.back++; if (c.back === c.dutyN && s.t <= c.due) S.lunchOK++; }
        return;
      }
      if (k.dk === 'gate') { occ[cell]--; k.gone = true; return; }
      if (k.dk === 'yard') { credit(s, k); k.play++; if (r() < K.WANDER) { const o = NB[cell].filter(n => g[n] === 'yard' && A.reach[n] >= 0); if (o.length) { const n = o[Math.floor(r() * o.length)]; occ[cell]--; occ[n]++; k.c = n; k.mv = 1; } } return; }
      k.idle = 1; k.sweep = 1; return;
    }
    let nb = -1, bo = 1e9; for (const n of NB[cell]) if (f[n] === f[cell] - 1) { const o = occ[n] + r() * .9; if (o < bo) { bo = o; nb = n; } }
    if (nb < 0) return;
    if (g[nb] === 'hall' && occ[nb] >= K.CAP_MAX && k.pat < K.PAT) { k.pat++; return; }
    k.pat = 0; occ[cell]--; occ[nb]++; k.c = nb; k.mv = 1;
  }
  function tick(s) {
    while (s.pi + 1 < s.ph.length && s.t >= s.ph[s.pi + 1].as) { s.pi++; assign(s, s.ph[s.pi]); }
    const ks = s.kids; for (let i = 0; i < ks.length; i++) { ks[i].sweep = 0; stepK(s, ks[i]); }
    if (s.t % K.LOG === 0) { let a = 0, b = 0, y = 0, h = 0; for (const k of ks) { if (k.gone || k.c < 0) continue; if (k.in >= 0) { if (st.g[k.in] === 'class') a++; else b++; } else if (st.g[k.c] === 'yard') y++; else h++; } s.log.push([a, b, y, h]); if (a + b + y + h > s.S.peak) s.S.peak = a + b + y + h; }
    s.t++; if (s.t >= s.end) { if (s.prevKind === 'recess') { for (const k of ks) { if (k.yw && k.play >= K.PLAY_MIN) s.S.yardOK++; k.yw = 0; } } s.done = true; }
  }
  function runSilent() { const s = makeSim(); let g = 0; while (!s.done && g++ < 5000) tick(s); return s; }
  const phaseAt = (s, t) => { for (const p of s.ph) if (t >= p.t0 && t < p.t1) return p; return null; };
  const nextPhase = (s, t) => { for (const p of s.ph) if (p.t0 > t) return p; return null; };

  // ---------- 点数（それぞれ100点） ----------
  function score() {
    const S = R0.S, nC = A.classes.length, N = nC * st.size, has = t => !!(A.R[t] && A.R[t].length), per = periods();
    const rate = { lesson: S.lessonNeed ? S.lessonOK / S.lessonNeed : 0, crowd: S.walkT ? S.crowdT / S.walkT : 0, wc: S.wcNeed ? S.wcOK / S.wcNeed : 1, yard: S.yardWant ? S.yardOK / S.yardWant : 0, lunch: S.lunchNeed ? S.lunchOK / S.lunchNeed : 0, move: S.moveNeed ? S.moveOK / S.moveNeed : 0 };
    const yardR = N ? Math.min(1, A.yardN * K.Y_PER / N) : 0, distinct = new Set(per).size, fun = per.filter(s => SB[s].fun).length, z = nC ? 1 : 0;
    const it = {
      M: [['教室がある', z * K.M_CLASS, K.M_CLASS], ['正しい部屋で授業ができた', z * K.M_ROOM * rate.lesson, K.M_ROOM], ['図書室がある', z * (has('library') ? K.M_LIB : 0), K.M_LIB], ['時間わりのバランス', z * K.M_BAL * Math.min(1, distinct / K.BAL_N), K.M_BAL]],
      T: [['校庭の広さ', K.T_YARD * yardR, K.T_YARD], ['休み時間に外で遊べた', K.T_PLAY * rate.yard, K.T_PLAY], ['体育館・プール・花だん', z * ((has('gym') ? K.T_GYM : 0) + (has('pool') ? K.T_POOL : 0) + (A.flower ? K.T_FLOWER : 0)), K.T_GYM + K.T_POOL + K.T_FLOWER], ['給食が時間どおりにとどいた', K.T_LUNCHP * rate.lunch, K.T_LUNCHP], ['体を動かす・つくる教科', z * K.T_FUN * Math.min(1, fun / K.FUN_N), K.T_FUN]],
      A: [['保健室がある', z * (has('nurse') ? K.A_NURSE : 0), K.A_NURSE], ['職員室がある', z * (has('staff') ? K.A_STAFF : 0), K.A_STAFF], ['全部の部屋がつながっている', z * K.A_LINK * (A.nRoom ? A.nOk / A.nRoom : 0), K.A_LINK], ['校門から教室が遠すぎない', z * K.A_GATE * clamp(1 - (A.gateDist - K.D_OK) / K.D_SPAN, 0, 1), K.A_GATE], ['トイレが近い', K.A_WC * A.wcNear, K.A_WC], ['ろうかがこみすぎない', z * K.A_CROWD * (1 - rate.crowd), K.A_CROWD]],
      Y: [['ろうかのゆとり', z * K.Y_HALL * (1 - rate.crowd), K.Y_HALL], ['1クラスの人数', z * K.Y_SIZE * clamp((K.CLASS_MAX - st.size) / (K.CLASS_MAX - K.SIZE_OK), 0, 1), K.Y_SIZE], ['校庭のゆとり', K.Y_YARD * yardR, K.Y_YARD], ['トイレに行けた', z * (has('wc') ? K.Y_WC * rate.wc : 0), K.Y_WC]],
    };
    const sum = a => a.reduce((p, q) => p + q[1], 0), M = sum(it.M), T = sum(it.T), Aa = sum(it.A), Y = sum(it.Y);
    return { M, T, A: Aa, Y, total: (M + T + Aa + Y) / 4, it, rate, yardR, kids: N, classes: nC };
  }
  function relayout(keepT) {
    analyze(); R0 = runSilent();
    const t0 = (keepT && sim) ? Math.min(sim.t, R0.end - 1) : 0; sim = makeSim(); let g = 0; while (sim.t < t0 && g++ < 5000) tick(sim);
    if (!keepT) { ended = false; acc = 0; } domKey = '';
  }

  // ---------- 置く・消す ----------
  function say(s) { $('gtNote').textContent = s; msgT = TT; }
  function placeAt(c, tool, quiet) {
    if (c < 0 || c >= NC) return false;
    if (c === GATE) { if (!quiet) say('校門は動かせません。校門から、ろうかをつなげていきましょう。'); return false; }
    const cur = st.g[c];
    if (tool === 'erase' || cur === tool) { if (!cur) return false; st.g[c] = ''; if (!quiet) { say(`${TY[cur].n}を消しました。`); beep(300, .05); } }
    else { if (!TY[tool]) return false; st.g[c] = tool; if (!quiet) beep(TY[tool].kind === 'room' ? 660 : 520, .05); }
    relayout(true); save();
    const t = st.g[c];
    if (!quiet && t && isRoom(t) && !A.ok[c]) say(`${TY[t].n}を置きました。でも、まだつながっていません。となりにろうかを置いて、校門までつなげましょう。`);
    else if (!quiet && t) say(t === 'class' ? `教室を置きました。${A.classes.length}クラス・子ども${A.classes.length * st.size}人の学校です。` : `${TY[t].n}を置きました。`);
    return true;
  }

  // ---------- 音（はじめはオフ） ----------
  let AC = null;
  function tone(f, at, d) { try { const o = AC.createOscillator(), g = AC.createGain(); o.type = 'sine'; o.frequency.value = f; g.gain.setValueAtTime(.0001, AC.currentTime + at); g.gain.exponentialRampToValueAtTime(.08, AC.currentTime + at + .03); g.gain.exponentialRampToValueAtTime(.001, AC.currentTime + at + d); o.connect(g); g.connect(AC.destination); o.start(AC.currentTime + at); o.stop(AC.currentTime + at + d + .05); } catch (_) { } }
  function audio() { if (!st.snd) return false; try { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); if (AC.state === 'suspended') AC.resume(); return true; } catch (_) { return false; } }
  function beep(f, d) { if (audio()) tone(f, 0, d + .08); }
  function chime() { bellT = 1; if (audio() && st.speed <= 30) [659.3, 523.3, 587.3, 392].forEach((f, i) => tone(f, i * .42, .6)); }

  // ---------- 絵 ----------
  function fit(c, h) { const w = c.clientWidth || 600; if (h) { const hs = Math.round(h) + 'px'; if (c.style.height !== hs) { c.style.height = hs; c.style.aspectRatio = 'auto'; } } const hh = h || c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1); if (c.width !== Math.round(w * d) || c.height !== Math.round(hh * d)) { c.width = Math.round(w * d); c.height = Math.round(hh * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [w, hh, g]; }
  function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function poly(g, p, fill, stroke, lw) { g.beginPath(); for (let i = 0; i < p.length; i += 2) i ? g.lineTo(p[i], p[i + 1]) : g.moveTo(p[i], p[i + 1]); g.closePath(); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw || 1; g.stroke(); } }
  function line(g, p, col, lw) { g.beginPath(); for (let i = 0; i < p.length; i += 2) i ? g.lineTo(p[i], p[i + 1]) : g.moveTo(p[i], p[i + 1]); g.strokeStyle = col; g.lineWidth = lw || 1; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); }
  function circ(g, x, y, r, fill, stroke, lw) { g.beginPath(); g.arc(x, y, r, 0, TAU); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw || 1; g.stroke(); } }
  function ell(g, x, y, a, b, rot, fill) { g.beginPath(); g.ellipse(x, y, a, b, rot || 0, 0, TAU); g.fillStyle = fill; g.fill(); }
  function star(g, x, y, r, col) { g.beginPath(); for (let i = 0; i < 10; i++) { const a = -PI / 2 + i * PI / 5, q = i % 2 ? r * .45 : r; g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } g.closePath(); g.fillStyle = col; g.fill(); }
  // 部屋の絵。座標は −18〜18。n は中にいる子どもの数
  const ICON = {
    class(g, t, n) { g.fillStyle = '#1f6f4a'; rr(g, -13, -16, 26, 5, 1.2); g.fill(); line(g, [-9, -13.5, -3, -13.5], 'rgba(255,255,255,.7)', .8); if (!n) for (let j = 0; j < 3; j++) for (let i = 0; i < 4; i++) { g.fillStyle = '#c99a5b'; g.fillRect(-12.5 + i * 6.6, -6 + j * 7, 4.6, 3.4); } },
    gym(g, t, n) { for (let i = -3; i <= 3; i++) line(g, [i * 5, -16, i * 5, 16], 'rgba(160,110,50,.28)', .6); g.strokeStyle = '#fff'; g.lineWidth = 1.1; g.strokeRect(-14, -13, 28, 26); line(g, [-14, 0, 14, 0], '#fff', 1); circ(g, 0, 0, 4.5, null, '#fff', 1); const b = RM ? 0 : Math.abs(Math.sin(t * 3.2)) * 6; if (!n) { circ(g, 8, 8 - b, 2.6, '#f97316', '#7c2d12', .6); } line(g, [-3, -13, 3, -13], '#ef4444', 2); },
    pool(g, t, n) { g.fillStyle = '#38bdf8'; rr(g, -15, -14, 30, 28, 3); g.fill(); for (let j = -1; j <= 1; j++) { g.setLineDash([2.5, 2]); line(g, [-15, j * 7, 15, j * 7], 'rgba(255,255,255,.75)', .9); g.setLineDash([]); } for (let j = 0; j < 4; j++) { const y = -10.5 + j * 7, ph = RM ? 0 : t * 2 + j; g.beginPath(); for (let x = -13; x <= 13; x += 2) g.lineTo(x, y + Math.sin(x * .7 + ph) * .9); g.strokeStyle = 'rgba(255,255,255,.55)'; g.lineWidth = .8; g.stroke(); } },
    library(g) { for (let j = 0; j < 3; j++) { const y = -14 + j * 10; g.fillStyle = '#8b5a2b'; g.fillRect(-14, y + 7, 28, 1.6); const cols = ['#ef4444', '#3b82f6', '#f59e0b', '#10b981', '#8b5cf6', '#ec4899', '#0ea5e9']; for (let i = 0; i < 9; i++) { g.fillStyle = cols[(i + j * 3) % 7]; const h = 5 + ((i * 7 + j * 5) % 3); g.fillRect(-13.5 + i * 3, y + 7 - h, 2.4, h); } } },
    science(g, t, n) { poly(g, [-3, -14, 3, -14, 3, -5, 10, 9, 8, 13, -8, 13, -10, 9, -3, -5], 'rgba(255,255,255,.8)', '#0f766e', 1.2); poly(g, [-6.5, 3, 6.5, 3, 9.2, 9, 7.6, 12, -7.6, 12, -9.2, 9], '#34d399'); line(g, [-4, -14, 4, -14], '#0f766e', 1.8); for (let i = 0; i < 3; i++) { const p = RM ? .4 : (t * .7 + i / 3) % 1; g.globalAlpha = 1 - p; circ(g, -3 + i * 3, 2 - p * 12, 1 + p * 1.2, '#a7f3d0', '#0f766e', .5); } g.globalAlpha = 1; },
    music(g, t, n) { g.fillStyle = '#111827'; rr(g, -14, -4, 28, 16, 2); g.fill(); g.fillStyle = '#fff'; g.fillRect(-12.5, 3, 25, 7.5); for (let i = 1; i < 8; i++) line(g, [-12.5 + i * 3.125, 3, -12.5 + i * 3.125, 10.5], '#9ca3af', .5); [0, 1, 3, 4, 5].forEach(i => { g.fillStyle = '#111827'; g.fillRect(-10.4 + i * 3.125, 3, 2, 4.4); }); const b = RM ? 0 : Math.sin(t * 3) * 1.6; g.fillStyle = '#be185d'; g.font = '900 11px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('♪', -6, -10 + b); g.fillText('♫', 7, -11 - b); },
    art(g) { ell(g, -1, 1, 14, 11, -.2, '#fef3c7'); g.strokeStyle = '#a16207'; g.lineWidth = 1; g.beginPath(); g.ellipse(-1, 1, 14, 11, -.2, 0, TAU); g.stroke(); circ(g, 4, 6, 2.4, '#e9e2fb'); [['#ef4444', -8, -3], ['#3b82f6', -3, -6], ['#22c55e', 3, -5], ['#f59e0b', 8, -1], ['#ec4899', -8, 4]].forEach(p => circ(g, p[1], p[2], 2.2, p[0])); line(g, [5, 13, 15, -8], '#92400e', 1.8); line(g, [14, -6, 16, -11], '#1f2937', 2.6); },
    lunch(g, t) { for (let i = 0; i < 3; i++) { const p = RM ? .4 : (t * .5 + i / 3) % 1; g.globalAlpha = (1 - p) * .7; circ(g, -5 + i * 5 + Math.sin(p * 6 + i) * 1.2, -7 - p * 9, 1.6 + p * 1.6, '#fff'); } g.globalAlpha = 1; g.fillStyle = '#9ca3af'; rr(g, -11, -3, 22, 14, 3); g.fill(); g.fillStyle = '#f59e0b'; g.fillRect(-10, -3, 20, 3); line(g, [-14, 0, -11, 0], '#6b7280', 2.2); line(g, [11, 0, 14, 0], '#6b7280', 2.2); line(g, [3, -4, 9, -13], '#d1d5db', 1.6); g.fillStyle = '#fff'; rr(g, -13, 12.5, 26, 2.5, 1); g.fill(); },
    nurse(g) { g.fillStyle = '#fff'; rr(g, -14, -2, 28, 11, 2); g.fill(); g.strokeStyle = '#94a3b8'; g.lineWidth = .8; g.stroke(); g.fillStyle = '#bae6fd'; rr(g, -5, -1, 18, 9, 1.5); g.fill(); g.fillStyle = '#e2e8f0'; rr(g, -13, 0, 7, 6, 1.5); g.fill(); line(g, [-14, 9, -14, 13], '#64748b', 1.5); line(g, [14, 9, 14, 13], '#64748b', 1.5); g.fillStyle = '#16a34a'; g.fillRect(-2.2, -15, 4.4, 11); g.fillRect(-5.5, -11.7, 11, 4.4); },
    staff(g) { g.fillStyle = '#a16207'; rr(g, -14, 0, 28, 6, 1.5); g.fill(); g.fillRect(-12, 6, 2.4, 8); g.fillRect(9.6, 6, 2.4, 8); g.fillStyle = '#fff'; g.fillRect(-10, -5, 7, 5); line(g, [-9, -3.4, -4, -3.4], '#94a3b8', .6); line(g, [-9, -1.8, -5, -1.8], '#94a3b8', .6); g.fillStyle = '#1f2937'; rr(g, 1, -9, 10, 7.5, 1); g.fill(); g.fillStyle = '#93c5fd'; g.fillRect(2, -8, 8, 5.5); g.fillRect(5, -1.5, 2, 1.5); circ(g, -11, -12, 3.6, '#fff', '#334155', 1); line(g, [-11, -12, -11, -14.4], '#334155', .8); line(g, [-11, -12, -9.4, -11.4], '#334155', .8); },
    wc(g) { line(g, [0, -12, 0, 12], '#94a3b8', 1); circ(g, -7, -8, 3, '#2563eb'); g.fillStyle = '#2563eb'; rr(g, -10, -4, 6, 10, 1.5); g.fill(); g.fillRect(-9.6, 6, 2.2, 6); g.fillRect(-6.6, 6, 2.2, 6); circ(g, 7, -8, 3, '#e11d48'); poly(g, [7, -4.5, 12, 7, 2, 7], '#e11d48'); g.fillStyle = '#e11d48'; g.fillRect(4.6, 7, 2, 5); g.fillRect(7.4, 7, 2, 5); },
    flower(g, t) { g.fillStyle = '#7a5230'; rr(g, -15, 2, 30, 12, 3); g.fill(); [['#f43f5e', -9], ['#facc15', -3], ['#fb7185', 3], ['#a78bfa', 9]].forEach((p, i) => { const sw = RM ? 0 : Math.sin(t * 1.8 + i * 1.3) * 1.6, x = p[1], y = -6 - (i % 2) * 3; line(g, [x, 6, x + sw, y], '#15803d', 1.3); ell(g, x + 2.4, 1, 2.4, 1.1, .5, '#22c55e'); for (let a = 0; a < 5; a++) circ(g, x + sw + Math.cos(a * TAU / 5) * 2.5, y + Math.sin(a * TAU / 5) * 2.5, 1.7, p[0]); circ(g, x + sw, y, 1.3, '#fde047'); }); },
  };
  const WALL = { class: '#c98d3b', gym: '#a8763a', pool: '#0284c7', library: '#b7791f', science: '#0f766e', music: '#be185d', art: '#7c3aed', lunch: '#c2410c', nurse: '#0369a1', staff: '#475569', wc: '#4f46e5', flower: '#4d7c0f' };
  function drawItem(g, id, cx, cy, cs, t, ok, n) {
    const T = TY[id], s = cs / 40; g.save(); g.translate(cx, cy); g.scale(s, s);
    if (id !== 'flower') { g.fillStyle = 'rgba(40,60,20,.22)'; rr(g, -18, -17, 37, 37, 4); g.fill(); g.fillStyle = T.bg; rr(g, -19, -19, 38, 38, 4); g.fill(); g.strokeStyle = WALL[id]; g.lineWidth = 2; g.stroke(); }
    ICON[id](g, t, n || 0);
    if (T.tag) { g.fillStyle = WALL[id]; rr(g, -19, -19, 11, 10, 3); g.fill(); g.fillStyle = '#fff'; g.font = '900 7.5px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(T.tag, -13.4, -13.6); }
    if (!ok) { circ(g, 13, -13, 6, '#dc2626', '#fff', 1.2); g.fillStyle = '#fff'; g.font = '900 9px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('!', 13, -12.6); }
    g.restore();
  }
  function heatCol(h) { if (h <= 1.6) return null; const a = clamp((h - 1.6) / (K.CAP_MAX - 1.6), 0, 1); return h > K.CAP_OK ? `rgba(239,68,68,${.3 + a * .45})` : `rgba(250,204,21,${.18 + a * .5})`; }
  const HUD = 32, STRIP = 12, TOP = HUD + STRIP;
  const PCOL = { arrive: '#94a3b8', hr: '#fcd34d', lesson: '#60a5fa', recess: '#4ade80', lunch: '#fb923c', clean: '#c4b5fd', bye: '#fcd34d', leave: '#94a3b8' };
  function clock(t) { const m = K.START_H * 60 + Math.floor(t / 2); return Math.floor(m / 60) + ':' + String(m % 60).padStart(2, '0'); }
  function kidDot(g, px, py, s, hue, bob, hat, light) {
    ell(g, px, py + s * 1.25, s * .8, s * .3, 0, 'rgba(0,0,0,.18)');
    ell(g, px, py + s * .35 - bob, s * .82, s * 1.02, 0, `hsl(${hue},64%,${light}%)`); circ(g, px, py - s * .95 - bob, s * .62, '#fde2c4', 'rgba(0,0,0,.25)', .6);
    if (hat) { g.beginPath(); g.arc(px, py - s * 1.05 - bob, s * .66, PI, TAU); g.fillStyle = '#facc15'; g.fill(); }
  }
  function drawMain() {
    const c = $('gtCv'), w0 = c.clientWidth || 600, cs = w0 / COLS, [W, Hh, g] = fit(c, TOP + cs * ROWS + cs * .4), t = TT, G = st.g;
    g.clearRect(0, 0, W, Hh); g.fillStyle = '#8cc56b'; g.fillRect(0, 0, W, Hh);
    g.save(); g.translate(0, TOP);
    for (let c2 = 0; c2 < NC; c2++) { const x = (c2 % COLS) * cs, y = ((c2 / COLS) | 0) * cs; if (((c2 % COLS) + ((c2 / COLS) | 0)) % 2) { g.fillStyle = 'rgba(255,255,255,.07)'; g.fillRect(x, y, cs, cs); } }
    for (let c2 = 0; c2 < NC; c2++) {
      const cx = c2 % COLS, cy = (c2 / COLS) | 0, x = cx * cs, y = cy * cs, ty = G[c2];
      if (ty === 'hall') {
        g.fillStyle = A.reach[c2] >= 0 ? '#e9cf9c' : '#cbd5c0'; g.fillRect(x, y, cs, cs);
        g.strokeStyle = 'rgba(146,104,48,.25)'; g.lineWidth = 1; for (let i = 1; i < 3; i++) { g.beginPath(); g.moveTo(x, y + cs * i / 3); g.lineTo(x + cs, y + cs * i / 3); g.stroke(); }
        const hc = heatCol(heat[c2]); if (hc) { g.fillStyle = hc; g.fillRect(x, y, cs, cs); }
      } else if (ty === 'yard') {
        g.fillStyle = A.reach[c2] >= 0 ? '#ecdcae' : '#d9d3bd'; g.fillRect(x, y, cs, cs);
        g.fillStyle = 'rgba(150,120,60,.22)'; for (let i = 0; i < 4; i++) g.fillRect(x + ((c2 * 37 + i * 53) % 100) / 100 * (cs - 2), y + ((c2 * 71 + i * 29) % 100) / 100 * (cs - 2), 1.4, 1.4);
        g.strokeStyle = 'rgba(255,255,255,.9)'; g.lineWidth = 1.6; g.setLineDash([4, 3]);
        [[0, -1, x + 3, y + 3, x + cs - 3, y + 3], [1, 0, x + cs - 3, y + 3, x + cs - 3, y + cs - 3], [0, 1, x + 3, y + cs - 3, x + cs - 3, y + cs - 3], [-1, 0, x + 3, y + 3, x + 3, y + cs - 3]].forEach(e => { const nx = cx + e[0], ny = cy + e[1]; if (nx < 0 || nx >= COLS || ny < 0 || ny >= ROWS || G[ny * COLS + nx] !== 'yard') { g.beginPath(); g.moveTo(e[2], e[3]); g.lineTo(e[4], e[5]); g.stroke(); } });
        g.setLineDash([]);
      } else if (!ty) { g.strokeStyle = 'rgba(40,80,20,.2)'; g.lineWidth = 1; g.setLineDash([2, 3]); g.strokeRect(x + 1.5, y + 1.5, cs - 3, cs - 3); g.setLineDash([]); }
    }
    // 校門
    const ex = (GATE % COLS) * cs, ey = ((GATE / COLS) | 0) * cs;
    g.fillStyle = '#d7c7a5'; g.fillRect(ex + cs * .1, ey + cs, cs * .8, cs * .4);
    g.fillStyle = '#7c5a3a'; g.fillRect(ex + cs * .02, ey + cs * .62, cs * .16, cs * .5); g.fillRect(ex + cs * .82, ey + cs * .62, cs * .16, cs * .5);
    g.fillStyle = '#fff'; rr(g, ex + cs * .2, ey + cs * .3, cs * .6, cs * .34, 3); g.fill(); g.fillStyle = '#7c2d12'; g.font = `900 ${Math.max(8, cs * .22)}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('校門', ex + cs / 2, ey + cs * .48);
    // 部屋の中にいる子ども
    const inRoom = {}; if (sim) for (const k of sim.kids) if (!k.gone && k.in >= 0) (inRoom[k.in] = inRoom[k.in] || []).push(k);
    for (let c2 = 0; c2 < NC; c2++) {
      const ty = G[c2]; if (!ty || isWalk(ty)) continue; const cx = (c2 % COLS + .5) * cs, cy = (((c2 / COLS) | 0) + .5) * cs, ks = inRoom[c2];
      drawItem(g, ty, cx, cy, cs, t + c2, ty === 'flower' || !!A.ok[c2], ks ? ks.length : 0);
      if (ks) { const n = ks.length, cols = n > 28 ? 7 : n > 15 ? 6 : n > 8 ? 5 : 4, rows = Math.ceil(n / cols), r0 = Math.min(cs * .055, cs * .5 / (cols + 1)), sw = ty === 'pool' || ty === 'gym';
        ks.forEach((k, i) => { const u = (i % cols + .5) / cols, v = (((i / cols) | 0) + .5) / Math.max(rows, 3); let px = cx + (u - .5) * cs * .74, py = cy + (v - .5) * cs * .56 + cs * .08;
          if (sw && !RM) { px += Math.sin(t * 2.2 + k.id) * cs * .05; py += Math.cos(t * 1.7 + k.id * 1.3) * cs * .04; }
          circ(g, px, py, r0 * 1.25, `hsl(${k.hue},64%,48%)`, 'rgba(0,0,0,.25)', .5); circ(g, px, py - r0 * .25, r0 * .7, '#fde2c4'); }); }
    }
    if (hover >= 0 && hover !== GATE) { const x = (hover % COLS) * cs, y = ((hover / COLS) | 0) * cs; g.strokeStyle = '#166534'; g.lineWidth = 2; g.strokeRect(x + 1, y + 1, cs - 2, cs - 2); }
    // 歩いている子ども
    if (sim) {
      const fr = st.play ? clamp(acc, 0, 1) : 1, hat = sim.prevKind === 'arrive' || sim.prevKind === 'hr' || sim.prevKind === 'leave';
      const vs = sim.kids.filter(k => !k.gone && k.in < 0 && k.c >= 0).sort((a, b) => (a.c - b.c) || (a.oy - b.oy));
      for (const k of vs) {
        const ax = k.p % COLS, ay = (k.p / COLS) | 0, bx = k.c % COLS, by = (k.c / COLS) | 0, f2 = k.mv ? fr : 1, px = (lerp(ax, bx, f2) + .5 + k.ox) * cs, py = (lerp(ay, by, f2) + .5 + k.oy) * cs;
        const s = cs * .105, onY = G[k.c] === 'yard', bob = (!RM && (k.mv || (onY && k.dk === 'yard'))) ? Math.abs(Math.sin(t * 9 + k.id)) * s * .4 : 0;
        kidDot(g, px, py, s, k.hue, bob, hat, 48);
        if (k.sweep) { const a = RM ? .3 : Math.sin(t * 6 + k.id) * .5; line(g, [px + s, py - s, px + s * 1.8 + a * s, py + s * 1.2], '#92400e', 1.2); line(g, [px + s * 1.5 + a * s, py + s * 1.3, px + s * 2.2 + a * s, py + s * 1.3], '#f59e0b', 2); }
        else if (k.duty === 2) { g.fillStyle = '#e5e7eb'; rr(g, px - s * .9, py - s * .1 - bob, s * 1.8, s * .9, 1.5); g.fill(); g.strokeStyle = '#6b7280'; g.lineWidth = .6; g.stroke(); }
        else if (k.pat > 1) { circ(g, px + s * 1.05, py - s * 1.5, s * .3, '#38bdf8'); }
      }
    }
    for (const f of fx) { const x = (f.c % COLS + .5 + f.ox) * cs, y = (((f.c / COLS) | 0) + .2 - (1 - f.life) * .7) * cs; g.globalAlpha = clamp(f.life * 1.4, 0, 1); g.fillStyle = f.col; g.font = `900 ${cs * .3}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(f.ch, x, y); }
    g.globalAlpha = 1; g.restore();
    // 上の帯と、1日の時間の帯
    const nar = W < 330; g.fillStyle = '#23411a'; g.fillRect(0, 0, W, HUD);
    g.font = `800 ${nar ? 11 : W < 420 ? 12.5 : 14}px ${FONT}`; g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillStyle = '#fef08a'; g.fillText(sim ? clock(Math.min(sim.t, sim.end)) : '8:00', nar ? 6 : 10, HUD / 2 + 1);
    const ph = sim ? phaseAt(sim, sim.t) : null, lab = !sim || !A.classes.length ? '教室を置こう' : ended ? '下校しました' : ph ? ph.label : 'いどう・じゅんび';
    g.textAlign = 'center'; g.fillStyle = '#fff'; g.fillText(lab, W / 2, HUD / 2 + 1);
    if (bellT > 0) { const bx = W / 2 - g.measureText(lab).width / 2 - 14, a = RM ? 0 : Math.sin(TT * 22) * .45 * bellT; g.save(); g.translate(bx, HUD / 2 - 3); g.rotate(a); g.fillStyle = '#facc15'; g.beginPath(); g.moveTo(-6, 7); g.quadraticCurveTo(-5.5, -5, 0, -6); g.quadraticCurveTo(5.5, -5, 6, 7); g.closePath(); g.fill(); circ(g, 0, 8.5, 1.8, '#f59e0b'); g.restore(); for (let i = 0; i < 2; i++) { g.globalAlpha = bellT * .7; g.beginPath(); g.arc(bx, HUD / 2, 10 + (1 - bellT) * 12 + i * 5, -.6, .6); g.strokeStyle = '#fde68a'; g.lineWidth = 1.4; g.stroke(); g.beginPath(); g.arc(bx, HUD / 2, 10 + (1 - bellT) * 12 + i * 5, PI - .6, PI + .6); g.stroke(); } g.globalAlpha = 1; }
    let inN = 0; if (sim) for (const k of sim.kids) if (!k.gone && k.c >= 0) inN++;
    g.textAlign = 'right'; g.fillStyle = '#fef08a'; g.fillText(`${nar ? '' : '学校に '}${inN}人`, W - (nar ? 6 : 10), HUD / 2 + 1);
    g.fillStyle = '#e5e7eb'; g.fillRect(0, HUD, W, STRIP);
    if (sim) { for (const p of sim.ph) { g.fillStyle = PCOL[p.kind]; g.fillRect(W * p.t0 / sim.end, HUD, Math.max(1, W * (p.t1 - p.t0) / sim.end - 1), STRIP); } const mx = W * Math.min(sim.t, sim.end) / sim.end; g.fillStyle = '#111827'; g.fillRect(mx - 1.5, HUD - 2, 3, STRIP + 4); }
  }
  const PARTS = [['M', 'まなび', '#3b82f6'], ['T', 'たのしさ', '#f59e0b'], ['A', 'あんぜん', '#10b981'], ['Y', 'ゆとり', '#8b5cf6']];
  function drawMeter(dt, sc) {
    const [W, Hh, g] = fit($('gtMeter')), tall = W < 520, k = RM ? 1 : clamp(dt * 5, 0, 1);
    if (sc.total > disp.tot + .4 && !RM) disp.spark = 1; disp.tot = lerp(disp.tot, sc.total, k); PARTS.forEach((p, i) => { disp.parts[i] = lerp(disp.parts[i], sc[p[0]], k); }); disp.spark = Math.max(0, disp.spark - dt * .8);
    g.clearRect(0, 0, W, Hh); g.fillStyle = '#f7fcf2'; g.fillRect(0, 0, W, Hh);
    const gw = tall ? W : W * .44, gh = tall ? Hh * .52 : Hh, cx = gw / 2, R = Math.min(gw * .4, gh * .62), cy = gh * .5 + R * .52;
    [[0, 40, '#fca5a5'], [40, 70, '#fde68a'], [70, 100, '#86efac']].forEach(([a, b, col]) => { g.beginPath(); g.arc(cx, cy, R, PI + PI * a / 100, PI + PI * b / 100); g.strokeStyle = col; g.lineWidth = R * .2; g.lineCap = 'butt'; g.stroke(); });
    for (let i = 0; i <= 10; i++) { const a = PI + PI * i / 10; line(g, [cx + Math.cos(a) * R * .86, cy + Math.sin(a) * R * .86, cx + Math.cos(a) * R * .78, cy + Math.sin(a) * R * .78], '#365314', i % 5 ? 1 : 2); }
    g.fillStyle = '#365314'; g.font = `700 ${Math.max(9, R * .1)}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; [0, 100].forEach(v => { const a = PI + PI * v / 100; g.fillText(v, cx + Math.cos(a) * R * .66, cy + Math.sin(a) * R * .66); });
    const na = PI + PI * clamp(disp.tot, 0, 100) / 100; line(g, [cx - Math.cos(na) * R * .08, cy - Math.sin(na) * R * .08, cx + Math.cos(na) * R * .84, cy + Math.sin(na) * R * .84], '#b91c1c', Math.max(2.5, R * .035)); circ(g, cx, cy, R * .08, '#23411a');
    if (disp.spark > 0) for (let i = 0; i < 6; i++) { const a = na + (i - 2.5) * .22, r2 = R * (1.02 + (1 - disp.spark) * .25); g.globalAlpha = disp.spark; star(g, cx + Math.cos(a) * r2, cy + Math.sin(a) * r2, R * .05, '#f59e0b'); } g.globalAlpha = 1;
    const sy = cy + R * .26, sr = Math.min(R * .13, gw * .05), st5 = disp.tot / 20;
    for (let i = 0; i < 5; i++) { const x = cx + (i - 2) * sr * 2.3; star(g, x, sy, sr, '#e5e7eb'); const f = clamp(st5 - i, 0, 1); if (f > 0) { g.save(); g.beginPath(); g.rect(x - sr, sy - sr, sr * 2 * f, sr * 2); g.clip(); star(g, x, sy, sr, '#f59e0b'); g.restore(); } }
    g.fillStyle = '#23411a'; g.font = `900 ${R * .3}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(Math.round(disp.tot) + '点', cx, cy - R * .3);
    g.font = `700 ${Math.max(10, R * .11)}px ${FONT}`; g.fillText('総合点', cx, cy - R * .54);
    const bx = tall ? 14 : gw + 6, bw = (tall ? W : W - gw) - 28, by0 = tall ? gh + 4 : Hh * .1, bh = ((tall ? Hh - gh : Hh * .82) - 6) / 4, fs = clamp(bh * .3, 10, 14);
    PARTS.forEach((p, i) => {
      const y = by0 + i * bh, v = disp.parts[i]; g.fillStyle = '#374151'; g.font = `800 ${fs}px ${FONT}`; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(p[1], bx, y + bh * .28);
      g.textAlign = 'right'; g.fillText(`${v.toFixed(1)} / 100`, bx + bw, y + bh * .28);
      const hh = Math.min(bh * .3, 16); g.fillStyle = '#e5e7eb'; rr(g, bx, y + bh * .52, bw, hh, hh / 2); g.fill(); const fw = bw * clamp(v / 100, 0, 1); if (fw > 1) { g.fillStyle = p[2]; rr(g, bx, y + bh * .52, Math.max(fw, hh), hh, hh / 2); g.fill(); }
    });
  }
  const LCOL = ['#60a5fa', '#a78bfa', '#4ade80', '#fbbf24'], LNAME = ['教室', 'とくべつな部屋', '校庭', 'ろうか'];
  function drawDay() {
    const [W, Hh, g] = fit($('gtDay')), L = R0.log, n = L.length; g.clearRect(0, 0, W, Hh); g.fillStyle = '#fff'; g.fillRect(0, 0, W, Hh);
    const mx = Math.max(1, R0.S.peak);
    if (!A.classes.length) { g.fillStyle = '#64748b'; g.font = `700 13px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('教室を置くと、ここに1日のグラフが出ます', W / 2, Hh / 2); return; }
    const Lp = 34, Rp = 8, T = 30, B = 34, pw = W - Lp - Rp, ph = Hh - T - B, X = i => Lp + pw * (i * K.LOG) / R0.end, Yv = v => T + ph * (1 - v / mx);
    g.font = `700 10px ${FONT}`; g.textBaseline = 'middle';
    for (let i = 0; i <= 2; i++) { const y = T + ph * (1 - i / 2); g.strokeStyle = '#e2e8f0'; g.lineWidth = 1; g.beginPath(); g.moveTo(Lp, y); g.lineTo(Lp + pw, y); g.stroke(); g.fillStyle = '#475569'; g.textAlign = 'right'; g.fillText(Math.round(mx * i / 2), Lp - 4, y); }
    const base = new Array(n).fill(0);
    for (let s = 0; s < 4; s++) { g.beginPath(); for (let i = 0; i < n; i++) g.lineTo(X(i), Yv(base[i] + L[i][s])); for (let i = n - 1; i >= 0; i--) g.lineTo(X(i), Yv(base[i])); g.closePath(); g.fillStyle = LCOL[s]; g.fill(); for (let i = 0; i < n; i++) base[i] += L[i][s]; }
    for (const p of R0.ph) { const x0 = Lp + pw * p.t0 / R0.end, x1 = Lp + pw * p.t1 / R0.end; g.fillStyle = PCOL[p.kind]; g.fillRect(x0, T + ph + 3, Math.max(1, x1 - x0 - 1), 6); }
    g.fillStyle = '#475569'; g.textAlign = 'center'; g.textBaseline = 'top'; const step = W < 420 ? 2 : 1; for (let h = K.START_H, j = 0; h * 60 <= K.START_H * 60 + R0.end / 2; h++, j++) { if (j % step) continue; const x = Lp + pw * ((h - K.START_H) * 120) / R0.end; g.fillText(h + '時', x, T + ph + 12); }
    if (sim && sim.t > 0 && !ended) { const x = Lp + pw * Math.min(sim.t, R0.end) / R0.end; g.strokeStyle = '#111827'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(x, T - 3); g.lineTo(x, T + ph + 9); g.stroke(); }
    g.textBaseline = 'middle'; g.textAlign = 'left'; let lx = Lp; const fs = W < 420 ? 10 : 11.5; g.font = `800 ${fs}px ${FONT}`; LNAME.forEach((nm, i) => { g.fillStyle = LCOL[i]; g.fillRect(lx, 8, 10, 10); g.fillStyle = '#374151'; g.fillText(nm, lx + 13, 13.5); lx += 13 + g.measureText(nm).width + 10; });
  }

  // ---------- 文字の表示 ----------
  const starTxt = p => { const n = clamp(Math.round(p / 20), 0, 5); return '★'.repeat(n) + '☆'.repeat(5 - n); };
  const word = v => v >= 85 ? 'とてもよい' : v >= 70 ? 'よい' : v >= 50 ? 'まあまあ' : v >= 30 ? 'もう少し' : 'これから';
  function advice(sc) {
    const has = t => !!(A.R[t] && A.R[t].length), S = R0.S;
    if (!A.classes.length) return (st.g.indexOf('class') >= 0) ? '教室が校門とつながっていません。教室のとなりにろうかを置いて、校門までつなげましょう。' : 'まず教室を置きましょう。教室1つが1クラスです。';
    if (A.nUn) return `つながっていない部屋が${A.nUn}こあります（赤い「！」）。となりにろうかを置いて、校門までつなげましょう。`;
    const miss = Object.keys(S.miss); if (miss.length) { const s = SB[miss[0]], r = TY[s.room]; return `時間わりに${s.n}がありますが、${r.n}が${has(s.room) ? '足りません。もう1つ置くか、時間わりを見直しましょう' : 'ありません。' + r.n + 'を置きましょう'}。`; }
    if (!has('wc')) return 'トイレがありません。休み時間にこまる子が出ます。教室の近くに置きましょう。';
    if (!A.yardN) return '校庭がありません。休み時間に外で遊べるように、校庭を置きましょう。';
    if (!has('nurse')) return '保健室がありません。けがをしたときのために置きましょう（あんぜん＋' + K.A_NURSE + '点）。';
    if (!has('lunch')) return '給食室がありません。給食がとどくように置きましょう。';
    if (!has('library')) return '図書室を置くと、まなびの点が上がり、休み時間の行き先もふえます。';
    if (!has('staff')) return '職員室を置くと、あんぜんの点が上がります。';
    if (sc.rate.crowd > .2) return `ろうかがこんでいます（こんだ時間 ${(sc.rate.crowd * 100).toFixed(0)}%）。ろうかを2列にするか、回り道を作りましょう。`;
    if (sc.rate.lunch < 1) return '給食が時間どおりにとどかないクラスがあります。給食室を教室の近くに置きましょう。';
    if (sc.rate.wc < .85) return `トイレに行けなかった子がいます（行けた割合 ${(sc.rate.wc * 100).toFixed(0)}%）。トイレをふやすか、教室の近くに置きましょう。`;
    if (sc.yardR < 1) return `校庭がせまいようです。子ども${sc.kids}人には、校庭が${Math.ceil(sc.kids / K.Y_PER)}マスあるとゆとりが出ます（設定）。`;
    if (A.wcNear < 1) return 'トイレから遠い教室があります。そのあたりにもトイレを置きましょう。';
    if (sc.rate.yard < .9) return '休み時間に、校庭でじゅうぶん遊べない子がいます。校庭を教室の近くに置きましょう。';
    if (st.size > K.SIZE_OK + 4) return '1クラスの人数をへらすと、ゆとりの点が上がります。';
    return 'とてもいい学校です！ 時間わりを変えたり、教室をふやしたりして、ためしてみましょう。';
  }
  const areaH = n => n <= 0 ? 0 : n <= 40 ? 500 : n <= 480 ? 500 + 5 * (n - 40) : 2700 + 3 * (n - 480);
  const areaY = n => n <= 0 ? 0 : n <= 240 ? 2400 : n <= 720 ? 2400 + 10 * (n - 240) : 7200;
  function shareText(sc) { sc = sc || score(); return `🏫 わたしの学校：総合 ${starTxt(sc.total)} ${sc.total.toFixed(0)}点（まなび${sc.M.toFixed(0)}・たのしさ${sc.T.toFixed(0)}・あんぜん${sc.A.toFixed(0)}・ゆとり${sc.Y.toFixed(0)}）。${sc.classes}クラス・子ども${sc.kids}人。教室と校庭をならべて、自分だけの学校を作ろう！`; }
  function renderDom(sc) {
    const key = [sc.total.toFixed(2), sc.kids, st.tool, st.play, st.speed, st.snd, st.clean, st.tt.join(), A.nUn, ended, sim ? sim.pi : -1, st.g.join('').length].join('|');
    if (key === domKey) return; domKey = key;
    [['M', 'sM'], ['T', 'sT'], ['A', 'sA'], ['Y', 'sY']].forEach(([k, id]) => { $(id).textContent = sc[k].toFixed(0) + '点'; $(id + 'S').textContent = word(sc[k]); });
    $('gtPlay').textContent = st.play ? '⏸ 止める' : ended ? '▶ もう一度チャイムを鳴らす' : (sim && sim.t > 0 ? '▶ つづきを見る' : '▶ チャイムを鳴らす');
    $('gtSnd').textContent = st.snd ? '🔊 音：オン' : '🔇 音：オフ'; $('gtSnd').setAttribute('aria-pressed', st.snd ? 'true' : 'false');
    document.querySelectorAll('#gtTools button').forEach(b => { const on = b.dataset.v === st.tool; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    document.querySelectorAll('#gtSpeed button').forEach(b => b.classList.toggle('on', +b.dataset.v === st.speed));
    document.querySelectorAll('#gtClean button').forEach(b => b.classList.toggle('on', +b.dataset.v === st.clean));
    const T = TY[st.tool]; $('gtToolInfo').innerHTML = st.tool === 'erase' ? '<b>🧹 けす</b>：タップした所のものを消します。' : `<b>${T.e} ${T.n}</b>：${T.tip}`;
    $('gtSizeV').textContent = st.size + '人'; $('gtSizeS').textContent = `教室 ${sc.classes}こ × ${st.size}人 ＝ 子ども ${sc.kids}人。公立小学校の標準は、1クラス${K.CLASS_MAX}人までです（法律）。`;
    if (TT - msgT > 6 || !$('gtNote').textContent) $('gtNote').textContent = advice(sc);
    const ph = sim ? (phaseAt(sim, sim.t) || nextPhase(sim, sim.t)) : null;
    $('gtNow').innerHTML = !A.classes.length ? 'クラスがまだありません。教室を置いて、ろうかで校門までつなげましょう。' : ended ? '<b>下校しました。</b>「もう一度チャイムを鳴らす」で、また朝からはじまります。' : `<b>${ph ? ph.label : ''}</b>　` + sim.cls.slice(0, 8).map(c => `${c.ci + 1}組：${c.cur || '―'}`).join('／') + (sim.cls.length > 8 ? ` ほか${sim.cls.length - 8}クラス` : '');
    const NM = { M: '📘 まなび', T: '🎈 たのしさ', A: '🛟 あんぜん', Y: '🍃 ゆとり（こみぐあい）' };
    $('gtBreak').innerHTML = '<table><thead><tr><th>項目</th><th>点</th><th>満点</th></tr></thead><tbody>' + ['M', 'T', 'A', 'Y'].map(k => `<tr class="sec"><td colspan="3">${NM[k]}：${sc[k].toFixed(1)}点</td></tr>` + sc.it[k].map(r => `<tr><td>${r[0]}</td><td>${r[1].toFixed(1)}</td><td>${r[2]}</td></tr>`).join('')).join('') + `<tr><td><b>総合点（4つの平均）</b></td><td><b>${sc.total.toFixed(1)}</b></td><td>100</td></tr></tbody></table>`;
    const has = t => !!(A.R[t] && A.R[t].length), li = (ok, a, b) => `<li class="${ok ? 'ok' : 'ng'}"><i>${ok ? '✓' : '×'}</i><span>${a}<small>${b}</small></span></li>`;
    $('gtLaw').innerHTML = li(sc.classes > 0, `教室：${sc.classes}こ`, '小学校設置基準 第9条（校舎に少なくともそなえる）') + li(has('library'), '図書室', '小学校設置基準 第9条・学校図書館法 第3条') + li(has('nurse'), '保健室', '小学校設置基準 第9条・学校保健安全法 第7条')
      + li(has('staff'), '職員室', '小学校設置基準 第9条') + li(has('gym'), '体育館', '小学校設置基準 第10条') + li(A.yardN > 0, `運動場（校庭）：${A.yardN}マス`, '小学校設置基準 第8条')
      + li(st.size <= K.CLASS_MAX, `1クラス ${st.size}人（標準は${K.CLASS_MAX}人まで）`, '公立義務教育諸学校の学級編制及び教職員定数の標準に関する法律 第3条')
      + (sc.kids ? `<li class="ok"><i>📐</i><span>子ども${sc.kids}人の小学校の面積の基準：校舎 ${areaH(sc.kids).toLocaleString('ja-JP')}平方メートル以上・運動場 ${areaY(sc.kids).toLocaleString('ja-JP')}平方メートル以上<small>小学校設置基準 別表の式に当てはめた数字</small></span></li>` : '');
    $('gtEnd').innerHTML = sc.classes ? `今の学校は <b>${sc.classes}クラス・子ども${sc.kids}人</b>。総合点は <b>${starTxt(sc.total)} ${sc.total.toFixed(1)}点</b> です。正しい部屋で授業ができた割合 <b>${(sc.rate.lesson * 100).toFixed(0)}%</b>、ろうかでこんだ時間 <b>${(sc.rate.crowd * 100).toFixed(0)}%</b>、トイレに行けた割合 <b>${(sc.rate.wc * 100).toFixed(0)}%</b>、校庭で遊べた割合 <b>${(sc.rate.yard * 100).toFixed(0)}%</b>。${advice(sc)}` : advice(sc);
    drawDay();
  }

  // ---------- 動かす ----------
  let last = 0, dayT = -1; const hOcc = new Int16Array(NC);
  function loop(ts) {
    const dt = Math.min(.1, (ts - last) / 1000 || .016); last = ts; TT += dt;
    if (st.play && sim && A.classes.length) {
      acc += dt * st.speed; let n = 0;
      while (acc >= 1 && n++ < 200 && !sim.done) {
        acc -= 1; tick(sim);
        for (const p of sim.ph) if (p.t0 === sim.t && p.kind !== 'arrive' && p.kind !== 'leave') { chime(); if (!RM && fx.length < 30) A.classes.slice(0, 6).forEach(c => fx.push({ c, ch: '♪', col: '#be185d', life: 1, ox: 0 })); }
      }
      if (acc > 1) acc = 1;
      if (sim.done) { st.play = false; ended = true; domKey = ''; say('下校しました。1日がおわりました。置き方や時間わりを変えて、もう一度チャイムを鳴らしてみましょう。'); }
    } else if (st.play) { st.play = false; domKey = ''; }
    const hk = RM ? 1 : clamp(dt * 5, 0, 1); hOcc.fill(0); if (sim && !ended) for (const k of sim.kids) if (!k.gone && k.in < 0 && k.c >= 0 && !k.sweep) hOcc[k.c]++;   // そうじ中の子は、こみぐあいの色に入れない
    for (let c = 0; c < NC; c++) heat[c] = lerp(heat[c], hOcc[c], hk);
    for (const f of fx) f.life -= dt * 1.1; fx = fx.filter(f => f.life > 0); bellT = Math.max(0, bellT - dt * .5);
    const sc = score(); drawMain(); drawMeter(dt, sc); renderDom(sc);
    if (sim && sim.t !== dayT && (sim.t % 6 === 0 || !st.play)) { dayT = sim.t; drawDay(); }
    requestAnimationFrame(loop);
  }

  // ---------- そうさ ----------
  const tb = $('gtTools'), mk = (v, label) => `<button type="button" data-v="${v}" aria-pressed="false">${label}</button>`;
  const tl = k => CFG.types.filter(t => t.kind === k).map(t => mk(t.id, `${t.e} ${t.n}`)).join('');
  tb.innerHTML = '<span class="gt-lab">歩く所</span>' + tl('walk') + mk('erase', '🧹 けす') + '<span class="gt-lab">部屋</span>' + tl('room') + tl('deco');
  tb.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.tool = b.dataset.v; domKey = ''; msgT = -99; });
  $('gtSpeed').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.speed = +b.dataset.v; domKey = ''; });
  $('gtClean').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.clean = +b.dataset.v; relayout(false); save(); });
  function buildTT() { $('gtTT').innerHTML = st.tt.map((s, i) => `<label>${i + 1}時間目<select data-i="${i}" aria-label="${i + 1}時間目の教科">${CFG.subj.map(x => `<option value="${x.id}"${x.id === s ? ' selected' : ''}>${x.n}</option>`).join('')}${i === 5 ? `<option value="none"${s === 'none' ? ' selected' : ''}>なし</option>` : ''}</select></label>`).join(''); }
  $('gtTT').addEventListener('change', e => { const s = e.target.closest('select'); if (!s) return; st.tt[+s.dataset.i] = s.value; relayout(false); save(); say('時間わりを変えました。朝からやり直します。'); });
  $('gtSize').addEventListener('input', e => { st.size = clamp(+e.target.value, K.SIZE_MIN, K.CLASS_MAX); relayout(false); save(); });
  const cellAt = e => { const c = $('gtCv'), r = c.getBoundingClientRect(), cs = r.width / COLS, x = Math.floor((e.clientX - r.left) / cs), y = Math.floor((e.clientY - r.top - TOP) / cs); return (x < 0 || x >= COLS || y < 0 || y >= ROWS) ? -1 : y * COLS + x; };
  let drag = false, dragSeen = -1;
  const paintable = () => st.tool === 'hall' || st.tool === 'yard' || st.tool === 'erase';
  $('gtCv').addEventListener('click', e => { if (dragSeen >= 0) { dragSeen = -1; return; } const c = cellAt(e); if (c >= 0) placeAt(c, st.tool); });
  $('gtCv').addEventListener('pointerdown', e => { if (e.pointerType === 'mouse' && e.button === 0 && paintable()) { drag = true; dragSeen = -1; } });
  $('gtCv').addEventListener('pointermove', e => { if (e.pointerType !== 'mouse') return; const c = cellAt(e); hover = c; if (drag && c >= 0 && c !== dragSeen) { if (st.tool === 'erase' ? !!st.g[c] : !st.g[c]) placeAt(c, st.tool); dragSeen = c; } });
  window.addEventListener('pointerup', () => { drag = false; setTimeout(() => { dragSeen = -1; }, 0); });
  $('gtCv').addEventListener('pointerleave', () => { hover = -1; });
  function restart() { sim = makeSim(); ended = false; acc = 0; fx = []; domKey = ''; }
  $('gtPlay').addEventListener('click', () => { if (!A.classes.length) { say('教室がまだありません。教室を置いて、ろうかで校門までつなげてから、チャイムを鳴らしましょう。'); return; } if (ended || (sim && sim.done)) restart(); st.play = !st.play; if (st.play && sim.t === 0) chime(); domKey = ''; });
  $('gtAgain').addEventListener('click', () => { restart(); st.play = false; say('朝8時にもどしました。'); });
  $('gtSnd').addEventListener('click', () => { st.snd = !st.snd; domKey = ''; beep(700, .08); });
  function twice(id, label, fn) { let armed = 0; $(id).addEventListener('click', () => { const b = $(id); if (Date.now() - armed < 3500) { armed = 0; b.textContent = label; fn(); } else { armed = Date.now(); b.textContent = 'もう一度おすと実行します'; setTimeout(() => { if (armed && Date.now() - armed >= 3400) { armed = 0; b.textContent = label; } }, 3500); } }); }
  twice('gtClear', '🧹 ぜんぶ消す', () => { for (let c = 0; c < NC; c++) if (c !== GATE) st.g[c] = ''; st.play = false; relayout(false); save(); say('ぜんぶ消しました。校門から、ろうかを置いていきましょう。'); });
  function resetAll() { st.g = startGrid(); st.tt = CFG.tt0.slice(); st.clean = 1; st.size = K.SIZE0; st.play = false; $('gtSize').value = st.size; buildTT(); relayout(false); save(); }
  twice('gtRe', '↩ はじめから', () => { resetAll(); say('はじめの学校にもどしました。'); });
  window.addEventListener('resize', () => { domKey = ''; });
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  if (!load()) st.g = startGrid();
  $('gtSize').value = st.size; buildTT(); relayout(false); st.play = !RM && A.classes.length > 0; disp.tot = score().total;
  { const m = /^#tick=(\d+)$/.exec(location.hash || ''); if (m && sim) { let n = Math.min(+m[1], sim.end - 1); while (sim.t < n) tick(sim); st.play = false; } }   // テスト用：#tick=300 で、その時こくの様子から始める
  requestAnimationFrame(loop);
  const r2 = v => +v.toFixed(2);
  const brk = () => { const s = score(); return { total: r2(s.total), manabi: r2(s.M), tanoshisa: r2(s.T), anzen: r2(s.A), yutori: r2(s.Y), classes: s.classes, kids: s.kids, rates: { lesson: r2(s.rate.lesson), crowd: r2(s.rate.crowd), wc: r2(s.rate.wc), yard: r2(s.rate.yard), lunch: r2(s.rate.lunch), onTime: r2(s.rate.move) }, items: s.it }; };
  window.__t = {
    CFG,
    // place(type, x, y)：type は 'hall' 'yard' 'class' 'wc' 'gym' 'pool' 'library' 'science' 'music' 'art' 'lunch' 'nurse' 'staff' 'flower'。'erase' で消す
    place(type, x, y) { const c = y * COLS + x; if (x < 0 || x >= COLS || y < 0 || y >= ROWS) return false; if (type !== 'erase' && st.g[c] === type) return true; return placeAt(c, type, true); },   // 画面のタップとちがい、同じものを重ねても消えない
    remove(x, y) { return placeAt(y * COLS + x, 'erase', true); },
    clear() { for (let c = 0; c < NC; c++) if (c !== GATE) st.g[c] = ''; relayout(false); save(); return this.score(); },
    // set({size, tt:[6つの教科id。6番目は 'none' も可], clean, speed, play, tool, sound})
    set(o) { o = o || {}; let re = false; if (o.size != null) { st.size = clamp(Math.round(+o.size), K.SIZE_MIN, K.CLASS_MAX); $('gtSize').value = st.size; re = true; } if (Array.isArray(o.tt) && o.tt.length === 6 && o.tt.every((s, i) => SB[s] || (i === 5 && s === 'none'))) { st.tt = o.tt.slice(); buildTT(); re = true; } if (o.clean != null) { st.clean = o.clean ? 1 : 0; re = true; }
      if (o.speed != null) st.speed = +o.speed; if (o.play != null) st.play = !!o.play; if (o.tool && (TY[o.tool] || o.tool === 'erase')) st.tool = o.tool; if (o.sound != null) st.snd = !!o.sound; if (re) { relayout(false); save(); } domKey = ''; return this.score(); },
    score() { return brk(); },
    // run()：今の学校で1日を計算して、数えた結果を返す。step(n)：画面のアニメをnこま（1こま＝30秒）進める
    run() { const s = runSilent(); return { stats: Object.assign({}, s.S), ticks: s.t, phases: s.ph.map(p => [p.label, clock(p.t0), clock(p.t1)]), log: s.log.slice() }; },
    step(n) { n = Math.max(1, n | 0); for (let i = 0; i < n && !sim.done; i++) tick(sim); if (sim.done) { ended = true; st.play = false; } domKey = ''; return this.s; },
    reset() { resetAll(); return this.score(); },
    get s() { let inN = 0, walking = 0; for (const k of sim.kids) { if (!k.gone && k.c >= 0) { inN++; if (k.in < 0) walking++; } } const p = phaseAt(sim, sim.t);
      return { clock: clock(sim.t), tick: sim.t, phase: p ? p.label : 'いどう', play: st.play, ended, speed: st.speed, sound: st.snd, tool: st.tool, size: st.size, tt: st.tt.slice(), clean: st.clean, reducedMotion: RM, grid: st.g.slice(), cols: COLS, rows: ROWS, gate: [GATE % COLS, (GATE / COLS) | 0],
        classes: A.classes.length, unreachable: A.nUn, yard: A.yardN, inside: inN, walking, now: sim.cls.map(c => c.cur), score: brk(), share: shareText() }; },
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
    js = JS.replace("/*CFG*/", json.dumps(CFG, ensure_ascii=False, separators=(",", ":")))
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
    <p class="gt-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
    <p class="gt-note" style="font-weight:400">{esc(NOTE)}</p>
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

<script>{js}</script>
<script src="../../assets/share-counter.js?v=4"></script>
<script>ShareCounter.initSim({{ simId:'{SLUG}', badgeEl:document.getElementById('shareCount'), shareBtnIds:['shareBtn'] }});</script>
<script src="../../assets/lang-toggle.js?v=4"></script>
</body>
</html>
"""


if __name__ == "__main__":
    for s, _, _ in REL:
        assert os.path.isdir(os.path.join(ROOT, "sims", s)), f"関連シミュが見つかりません: {s}"
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out)
    print(f"  小学校 {ES['n']:,}校 / 児童 {ES['kids']:,}人 / 1校あたり {PER_SCHOOL:.1f}人 / 教員1人あたり {PER_TEACH:.1f}人")
