# -*- coding: utf-8 -*-
"""全国大会で優勝するには何勝？シミュレーター（2026-12-09・リクエスト「自分たちが全国大会優勝するには何勝必要？」）
   sims/zenkoku-yuushou/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_zenkoku_yuushou.py
   ① 地区大会・ブロック大会・全国大会のチーム数 → 優勝までに必要な勝ち数（1回戦から＝最大／1回戦がない山＝最小）
   ② トーナメント表（やぐら）が下から伸びて、自分のチームの線が1勝ずつ光ってのぼる ③ 1試合に勝つ確率 → 全部勝ちぬく確率
   ④ 1,000回 大会をやってみる（何試合目で負けたかの分布）。負けたら終わりのトーナメントとして計算した「めやす」。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "zenkoku-yuushou"
NAME = "全国大会で優勝するには何勝？シミュレーター"
CAT = "あそぶ・実験"
TITLE = "全国大会で優勝するには何勝？シミュレーター｜地区大会から日本一まで何連勝？勝ちぬく確率も｜シミュラボ"
DESC = ("地区大会・ブロック大会・全国大会のチーム数を入れると、優勝までに必要な勝ち数がわかるシミュレーター。"
        "トーナメント表（やぐら）が下から伸びて、自分のチームが1勝ずつのぼっていきます。1試合に勝つ確率から、全部勝ちぬく確率も計算。"
        "夏の高校野球・高校サッカー・高校ラグビーなど、2026年度の実際のチーム数つき。")
OG_T = "全国大会で優勝するには\n何勝すればいい？"
OG_D = "地区大会から日本一まで、何連勝が必要？ チーム数を入れると、トーナメント表が伸びて必要な勝ち数と勝ちぬく確率がわかります。"
H1 = "全国大会で優勝するには何勝？"
LEAD = ("地区大会から全国大会まで、優勝するには何回勝てばいいのでしょう。チーム数を入れると、トーナメント表（やぐら）が下から伸びて、"
        "必要な勝ち数と、ぜんぶ勝ちぬく確率がわかります。")
NOTE = ("💌 このシミュレーターは、リクエスト「自分たちが全国大会優勝するには何勝必要？」から作りました。"
        "負けたら終わりのトーナメントとして計算した「めやす」です。リーグ戦や敗者復活戦がある大会では、数が変わります。")

# ---------- 実際の大会の数字（JS と同じ表。出どころは「参考にした資料」。2026-12-09 に確認） ----------
# 夏の高校野球：第108回全国高校野球選手権（2026年）地方大会の参加チーム数。日本高野連が 2026年6月28日に発表（3,662校・3,363チーム）。
#   49大会べつの数は、高校野球ドットコムの記事（2026年6月29日）の一覧で確認。合計 3,363・最多 愛知174・最少 鳥取21・100以上が10大会、
#   という点はデイリースポーツ（共同通信配信）の記事とも合っている。連合チームは1チームと数える。
KOSHIEN = [
    ("北北海道", 68), ("南北海道", 96), ("青森", 45), ("岩手", 49), ("秋田", 35), ("山形", 37), ("宮城", 56), ("福島", 62),
    ("茨城", 84), ("栃木", 52), ("群馬", 59), ("埼玉", 139), ("千葉", 148), ("東東京", 126), ("西東京", 118), ("神奈川", 172),
    ("新潟", 66), ("長野", 69), ("山梨", 32), ("静岡", 106), ("愛知", 174), ("岐阜", 62), ("三重", 57), ("富山", 39),
    ("石川", 42), ("福井", 27), ("滋賀", 47), ("京都", 71), ("大阪", 153), ("兵庫", 149), ("奈良", 33), ("和歌山", 36),
    ("岡山", 54), ("広島", 85), ("鳥取", 21), ("島根", 37), ("山口", 50), ("香川", 35), ("徳島", 29), ("愛媛", 46),
    ("高知", 24), ("福岡", 131), ("佐賀", 36), ("長崎", 47), ("熊本", 54), ("大分", 41), ("宮崎", 46), ("鹿児島", 62), ("沖縄", 56),
]
K_TEAMS, K_SCHOOLS, K_REPS = 3363, 3662, 49
assert len(KOSHIEN) == K_REPS and sum(n for _, n in KOSHIEN) == K_TEAMS
assert max(KOSHIEN, key=lambda x: x[1]) == ("愛知", 174) and min(KOSHIEN, key=lambda x: x[1]) == ("鳥取", 21)
assert sum(1 for _, n in KOSHIEN if n >= 100) == 10
KD = dict(KOSHIEN)

PRESETS = [  # id, 絵文字, ボタンの名前, 全国大会のチーム数, 正式な名前, 説明（年度・出どころ）
    ("koshien", "⚾", "夏の高校野球", K_REPS, "第108回全国高校野球選手権大会（2026年）",
     "2026年の夏の高校野球。地方大会には全国で3,363チーム（3,662校）が出て、49の代表が甲子園に進みました（日本高野連 2026年6月28日発表）。下の地方大会をえらぶと、その大会のチーム数が入ります。"),
    ("soccer", "⚽", "高校サッカー選手権", 48, "第105回全国高校サッカー選手権大会（2026年度）",
     "2026年度の全国大会は48チーム（46道府県から1チームずつ＋東京都から2チーム）のノックアウト方式です（JFAの大会概要）。地区大会のチーム数は都道府県でちがうので、自分の地区の数を入れてください。"),
    ("rugby", "🏉", "高校ラグビー（花園）", 51, "第106回全国高校ラグビー大会（2026年度）",
     "2026年度の全国大会は51チーム。そのうち13チームがシードです（日本ラグビーフットボール協会 2026年11月23日発表）。計算でも、64 − 51 ＝ 13チームが2回戦から出ることになります。地区大会のチーム数は都道府県でちがうので、自分の地区の数を入れてください。"),
    ("chugaku", "⚽", "全国中学校サッカー大会", 32, "第57回全国中学校サッカー大会（2026年度）",
     "2026年8月の全国大会は32チーム（北海道2・東北3・関東7・北信越2・東海3・近畿5・中国2・四国2・九州5・開催地1）のノックアウト方式です（JFAの大会概要）。都道府県大会・ブロック大会のチーム数は、自分の地区の数を入れてください。"),
    ("u12", "⚽", "全日本U-12サッカー（決勝ラウンド）", 16, "JFA 第50回全日本U-12サッカー選手権大会（2026年）",
     "2026年12月の全国大会は48チーム。はじめに4チームずつ12グループのリーグ戦（1チーム3試合）をして、16チームが決勝ラウンドに進みます。ここでは、ノックアウト方式の決勝ラウンド16チームだけを入れています（JFAの大会概要）。"),
]


def stage(teams, q=1):
    """teams チームのトーナメントから q チームにしぼるまでの勝ち数。max＝1回戦から出るとき、min＝1回戦がない山に入ったとき。"""
    teams = max(1, int(teams)); q = max(1, min(int(q or 1), teams))
    r = 0
    while q * 2 ** r < teams: r += 1
    size = 1
    while size < teams: size *= 2
    exact = q * 2 ** r == teams or size == teams
    return dict(teams=teams, q=q, max=r, min=r if exact else max(0, r - 1), games=teams - q, size=size)


def calc(local=0, block=0, national=0, localQ=1, blockQ=1):
    st = [(k, stage(n, q)) for k, n, q in (("local", local, localQ), ("block", block, blockQ), ("national", national, 1)) if n and n >= 1]
    return dict(stages=st, max=sum(s["max"] for _, s in st), min=sum(s["min"] for _, s in st), games=sum(s["games"] for _, s in st))


assert stage(64)["max"] == 6 and stage(64)["min"] == 6 and stage(49)["max"] == 6 and stage(49)["min"] == 5
assert stage(2)["max"] == 1 and stage(1)["max"] == 0 and stage(3)["min"] == 1 and stage(174)["max"] == 8 and stage(174)["min"] == 7
assert calc(174, 0, 49)["max"] == 14 and calc(174, 0, 49)["min"] == 12 and calc(174, 0, 49)["games"] == 173 + 48


def nf(v): return f"{v:,}"


def pc(x):
    v = x * 100
    return f"{v:.1f}" if v >= 1 else (f"{v:.2f}" if v >= 0.01 else f"{v:.4f}")


AI, TO = stage(KD["愛知"]), stage(KD["鳥取"])
NA = stage(K_REPS)
W_AI, W_TO = AI["max"] + NA["max"], TO["max"] + NA["max"]


def size_table():
    rows = ""
    for a, b in ((2, 2), (3, 4), (5, 8), (9, 16), (17, 32), (33, 64), (65, 128), (129, 256), (257, 512), (513, 1024), (1025, 2048), (2049, 4096)):
        r = stage(b)["max"]
        rows += f"<tr><td><b>{nf(a)}〜{nf(b)}チーム</b></td><td>{r}勝</td><td>{'—' if a == b else f'{r - 1}勝'}</td><td>2を{r}回かけると{nf(b)}</td></tr>" if a != b else \
                f"<tr><td><b>2チーム</b></td><td>1勝</td><td>—</td><td>2を1回で2</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>チーム数</th><th>1回戦から出ると</th><th>1回戦がない山だと<br>（きりのよくない数のとき）</th><th>考え方</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def real_table():
    rows = ""
    for name, n in (("夏の高校野球 愛知大会（2026年）", KD["愛知"]), ("夏の高校野球 神奈川大会（2026年）", KD["神奈川"]), ("夏の高校野球 大阪大会（2026年）", KD["大阪"]),
                    ("夏の高校野球 鳥取大会（2026年）", KD["鳥取"]), ("夏の甲子園（2026年・全国大会）", K_REPS),
                    ("全国高校サッカー選手権（2026年度・全国大会）", 48), ("全国高校ラグビー大会（2026年度・全国大会）", 51),
                    ("全国中学校サッカー大会（2026年度・全国大会）", 32), ("全日本U-12サッカー 決勝ラウンド（2026年）", 16)):
        s = stage(n)
        rows += f"<tr><td><b>{name}</b></td><td>{nf(n)}チーム</td><td>{s['max']}勝</td><td>{str(s['min']) + '勝' if s['min'] != s['max'] else '—'}</td><td>{nf(s['games'])}試合</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>大会</th><th>チーム数</th><th>優勝まで（1回戦から）</th><th>1回戦がない山だと</th><th>試合の数</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


P_COLS = (50, 60, 70, 80, 90, 95)


def prob_table():
    rows = "".join(f"<tr><td><b>{w}連勝</b></td>" + "".join(f"<td>{pc((p / 100) ** w)}%</td>" for p in P_COLS) + "</tr>" for w in (3, 5, 6, 8, 10, 12, 14))
    return ('<div class="tbl-scroll"><table><thead><tr><th>必要な勝ち数</th>' + "".join(f"<th>毎試合{p}%</th>" for p in P_COLS) + '</tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


FAQ = [
    ("全国大会で優勝するには、何勝すればいいですか？",
     "チーム数で決まります。トーナメントは1回勝つたびに残りのチームが半分になるので、「2を何回かけるとチーム数以上になるか」が必要な勝ち数です。"
     "32チームなら5勝、64チームなら6勝です。49チームのようにきりのよくない数のときは、1回戦から出るチームが6勝、1回戦がない山のチームが5勝になります。"),
    ("夏の甲子園で優勝するには、地方大会から数えて何勝必要ですか？",
     f"2026年（第108回）の数字で計算すると、参加チームがいちばん多い愛知大会（{KD['愛知']}チーム）は最大{AI['max']}勝、甲子園（{K_REPS}代表）は最大{NA['max']}勝で、合わせて最大{W_AI}勝です。"
     f"いちばん少ない鳥取大会（{KD['鳥取']}チーム）からだと、最大{TO['max']}勝＋{NA['max']}勝＝{W_TO}勝です。シードなどで1回戦がない山に入ると、その分だけ1勝少なくなります。"),
    ("トーナメントの試合数は、どうやって数えますか？",
     "「チーム数 − 1」です。1試合で1チームが負けて大会を去ります。優勝チームのほかは全員が1回ずつ負けるので、負けるチームの数と試合の数が同じになります。"
     f"2026年の夏の高校野球は地方大会に{nf(K_TEAMS)}チームが出たので、計算では地方大会が{nf(K_TEAMS - K_REPS)}試合、甲子園が{K_REPS - 1}試合、合わせて{nf(K_TEAMS - 1)}試合です。"),
    ("毎試合80%で勝てる強いチームなら、優勝できますか？",
     f"かんたんではありません。80%を勝ち数の回数だけかけ算します。6連勝なら約{pc(0.8 ** 6)}%、10連勝なら約{pc(0.8 ** 10)}%、{W_AI}連勝なら約{pc(0.8 ** W_AI)}%です。"
     "1試合ずつは勝つ見こみが高くても、連勝が長くなるほど、どこかで1回負ける確率が大きくなります。"),
    ("シード（不戦勝）があると、どう変わりますか？",
     "チーム数が2・4・8・16・32・64…ではないとき、1回戦がないチームが出ます。そのチームは、優勝までの勝ち数が1つ少なくなります。"
     "たとえば49チームなら、64 − 49 ＝ 15チームが2回戦から出ます。どのチームが2回戦から出るかは、大会ごとに抽選や前の大会の成績で決まります。"),
    ("リーグ戦がある大会は計算できますか？",
     "このシミュレーターは、負けたら終わりのトーナメントだけを計算します。全日本U-12サッカー選手権のように、はじめにグループでリーグ戦をする大会は、"
     "トーナメントになったところ（決勝ラウンド）のチーム数を入れてください。リーグ戦は負けても次の試合があるので、「何勝で通過」とは決まりません。"),
    ("「1,000回 大会をやってみる」は何をしていますか？",
     "コンピューターの乱数（サイコロのようなもの）で、1試合ごとに勝ち負けを決めて、大会を1,000回くり返しています。何試合目で負けたかを数えて、棒グラフにします。"
     "回数が多いほど、計算で出した確率に近づきます。押すたびに結果は少し変わります。"),
]
REL = [("kakuritsu-keisan", "🎲", "確率計算機（1回以上当たる確率）"), ("class-kumiawase", "🏫", "クラス分け組み合わせシミュレーター"),
       ("yakyu-kyusoku", "⚾", "球速→反応時間シミュレーター"), ("bukatsu", "📅", "部活引退カウントダウン")]

QUIZ = [
    ("問1　32チームのトーナメント。優勝するには何勝？",
     "<b>5勝</b>。32 → 16 → 8 → 4 → 2 → 1 と、5回半分にすると1チームになります。"),
    ("問2　100チームのトーナメント。優勝が決まるまでに、全部で何試合？",
     "<b>99試合</b>。優勝する1チームのほかの99チームが、1回ずつ負けるからです。"),
    ("問3　49チームの大会で、1回戦がないチームは何チーム？",
     "<b>15チーム</b>。49より大きくていちばん近い「2のかけ算の数」は64。64 − 49 ＝ 15チームが2回戦から出ます。1回戦は34チームで17試合です。"),
    ("問4　毎試合90%で勝てるチームが、10連勝できる確率は約何%？",
     f"<b>約{pc(0.9 ** 10)}%</b>。0.9を10回かけ算します。90%でも、10回つづけるとおよそ3回に1回しか成功しません。"),
]

ARTICLE = f"""
<h2>このシミュレーターでわかること</h2>
<ul>
<li><b>必要な勝ち数</b>：地区大会（都道府県大会など）・ブロック大会・全国大会のチーム数を入れると、優勝までに何回勝てばいいかが出ます。1回戦から出るとき（最大）と、1回戦がない山に入ったとき（最小）の両方がわかります。</li>
<li><b>トーナメント表（やぐら）</b>：表が下から上へ伸びて、自分のチームの線が1勝ごとに光ってのぼります。チーム数が多くて線がかききれない段は、しま模様の帯にちぢめています。その下の「自分の通り道」は、自分の試合だけを大きくした階段です。</li>
<li><b>勝ちぬく確率</b>：1試合に勝つ確率を入れると、全部勝って優勝する確率が出ます。</li>
<li><b>1,000回やってみる</b>：大会を1,000回くり返して、何試合目で負けることが多いかを棒グラフで見られます。</li>
</ul>

<h2>考え方①　試合の数は「チーム数 − 1」</h2>
<p>トーナメントでは、1試合で1チームが負けて大会を去ります。優勝するチームは1回も負けません。ほかのチームは、全員がちょうど1回ずつ負けます。</p>
<p>だから、<b>試合の数 ＝ 負けるチームの数 ＝ チーム数 − 1</b> です。64チームなら63試合、100チームなら99試合。シードがあっても同じです。</p>
<p>2026年の夏の高校野球は、地方大会に{nf(K_TEAMS)}チームが出ました。1回も負けずに終わるのは、優勝する1チームだけです。計算では、地方大会が{nf(K_TEAMS - K_REPS)}試合（{nf(K_TEAMS)} − {K_REPS}）、甲子園が{K_REPS - 1}試合、合わせて{nf(K_TEAMS - 1)}試合になります。</p>

<h2>考え方②　必要な勝ち数は「2を何回かけるか」</h2>
<p>1回勝つたびに、残りのチームは半分になります。逆から見ると、決勝は2チーム、準決勝は4チーム、準々決勝は8チーム…と、2倍ずつ増えていきます。</p>
<p>だから、<b>2を何回かけるとチーム数以上になるか</b>を数えれば、必要な勝ち数がわかります。64チームなら 2×2×2×2×2×2 ＝ 64 で6回。優勝まで6勝です。</p>
<p>算数や数学の言葉では、これを「log2（ログ2）のチーム数を、切り上げた数」といいます。log2 は「2を何回かけるとその数になるか」を表す記号です。49チームなら、2を5回かけると32（足りない）、6回かけると64（足りる）なので、6勝です。</p>
{size_table()}

<h2>きりのよくないチーム数のとき（シード・不戦勝）</h2>
<p>チーム数が 2・4・8・16・32・64… のどれかなら、全員が1回戦から出ます。そうでないときは、1回戦がないチームが出ます。</p>
<ul>
<li>49チームの大会：64 − 49 ＝ 15チームが2回戦から。1回戦は34チームで17試合。1回戦から出るチームは6勝、2回戦から出るチームは5勝で優勝です。</li>
<li>48チームの大会：64 − 48 ＝ 16チームが2回戦から。</li>
<li>51チームの大会：64 − 51 ＝ 13チームが2回戦から。2026年度の全国高校ラグビー大会（51チーム）は、シードが13チームです。</li>
</ul>
<p>このシミュレーターでは、1回戦から出るときを「最大」、1回戦がない山に入ったときを「最小」として出しています。</p>

<h2>実際の大会で計算すると</h2>
<p>2026年度の大会の数字です。年度や出どころは、ページの下の「参考にした資料」に書いています。</p>
{real_table()}
<ul>
<li><b>夏の高校野球（2026年・第108回）</b>：地方大会は49大会。参加チームがいちばん多いのは愛知の{KD['愛知']}チーム、いちばん少ないのは鳥取の{KD['鳥取']}チームです。愛知から優勝するには最大{AI['max']}＋{NA['max']}＝{W_AI}勝、鳥取からは最大{TO['max']}＋{NA['max']}＝{W_TO}勝。チーム数は約8倍ちがっても、勝ち数の差は{W_AI - W_TO}つです。</li>
<li><b>全国高校サッカー選手権（2026年度・第105回）</b>：全国大会は48チーム。最大6勝、2回戦から出ると5勝です。</li>
<li><b>全国高校ラグビー大会（2026年度・第106回）</b>：全国大会は51チーム。最大6勝、シードの13チームは5勝です。</li>
<li><b>全国中学校サッカー大会（2026年度・第57回）</b>：全国大会は32チームで、全員が1回戦から。5勝で優勝です。</li>
<li><b>全日本U-12サッカー選手権（2026年・第50回）</b>：48チームが、はじめに4チームずつのリーグ戦（1チーム3試合）をします。16チームが進む決勝ラウンドは、4勝で優勝です。</li>
</ul>

<h2>ぜんぶ勝ちぬく確率</h2>
<p>1試合に勝つ確率が同じだとすると、全部勝つ確率は、その確率を<b>勝ち数の回数だけかけ算</b>した数です。80%で6連勝なら、0.8×0.8×0.8×0.8×0.8×0.8 ＝ 約{pc(0.8 ** 6)}%です。</p>
{prob_table()}
<p>毎試合80%で勝てるチームでも、{W_AI}連勝できるのは約{pc(0.8 ** W_AI)}%。およそ{round(1 / 0.8 ** W_AI)}回に1回です。優勝するチームは、強いうえに、長い連勝をやりとげたチームだといえます。</p>
<p>反対に、負けたチームが弱いとはかぎりません。強いチームでも、長いトーナメントのどこかで1回負けることは、確率から見るとふつうに起こります。</p>

<h2>たしかめクイズ</h2>
<div class="zy-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>すべての大会を、負けたら終わりのトーナメントとして計算しています。リーグ戦・敗者復活戦・順位決定戦がある大会では、試合の数も勝ち数も変わります。出てくる数は「めやす」です。</li>
<li>シードの数や、だれが2回戦から出るかは、大会ごとにちがいます。このページでは「2のかけ算の数（2・4・8・16…）に足りない分だけ、1回戦がないチームがある」として計算しています。3回戦から出るような特別なシードは考えていません。</li>
<li>「次の大会へ進めるチーム数」を2以上にしたときは、そのチーム数にしぼられるまでの勝ち数を出しています。本当は3位決定戦や代表決定戦で決めることもあるので、めやすです。</li>
<li>1試合に勝つ確率は、どの試合も同じとしています。本当は、勝ち進むほど相手が強くなることが多く、確率は試合ごとに変わります。</li>
<li>試合の数は、引き分けの再試合や、出場をとりやめたチームの不戦敗を考えていない計算上の数です。</li>
<li>トーナメント表の形（どの山に入るか、1回戦がない山の場所）は、絵として均等にならべたもので、実際の組み合わせではありません。</li>
<li>実際の大会の数字は2026年度のものです。チーム数は毎年変わります。夏の高校野球の連合チームは、1チームとして数えています。</li>
</ul>
"""

REFS = [
    "デイリースポーツ（共同通信配信）「参加チーム33減の3363 夏の高校野球地方大会」（2026年6月28日） https://www.daily.co.jp/general/2026/06/28/0020528664.shtml "
    f"（日本高野連が2026年6月28日に発表した、第108回全国高校野球選手権 地方大会の参加チーム数 {nf(K_TEAMS)}。最多は愛知174、最少は鳥取21）",
    "高校野球ドットコム「【高校野球】この夏は3363チームが地方大会に参加！昨年より33チーム減」（2026年6月29日） https://www.hb-nippon.com/articles/14115 "
    f"（参加校数 {nf(K_SCHOOLS)}校・{nf(K_TEAMS)}チームと、49地方大会べつの参加チーム数の一覧。このページの49大会の数は、この一覧の値です。足すと{nf(K_TEAMS)}になることを確かめました）",
    "日本サッカー協会（JFA） 第105回全国高校サッカー選手権大会の大会概要ページ https://www.jfa.jp/match/alljapan_highschool_2026/about.html "
    "（2026年12月28日〜2027年1月11日。48チーム＝46道府県から各1チーム＋東京都2チーム。ノックアウト方式）",
    "リセマム「全国高校ラグビー、Aシードに桐蔭学園ら7校…12/5組合わせ抽選」（2026年11月24日） https://resemom.jp/article/2026/11/24/88409.html "
    "（日本ラグビーフットボール協会が2026年11月23日に発表した、第106回全国高校ラグビー大会のシード13チーム。出場は51チーム）",
    "日本サッカー協会（JFA） 令和8年度 全国中学校体育大会 第57回全国中学校サッカー大会の大会概要ページ https://www.jfa.jp/match/alljapan_juniorhs_2026/about.html "
    "（2026年8月18日〜23日。32チーム＝北海道2・東北3・関東7・北信越2・東海3・近畿5・中国2・四国2・九州5・開催地1。ノックアウト方式）",
    "日本サッカー協会（JFA） JFA 第50回全日本U-12サッカー選手権大会の大会概要ページ https://www.jfa.jp/match/japan_u12_football_championship_2026/about.html "
    "（2026年12月26日〜29日。48チーム＝都道府県代表47＋前年度優勝チーム枠1。1次ラウンドは4チーム×12グループのリーグ戦、決勝ラウンドは16チームのノックアウト方式）",
    "夏の高校野球と高校ラグビーの数字は、日本高野連・日本ラグビーフットボール協会の発表を伝えた報道記事で確かめました。両団体の公式サイトの発表ページそのものは開いていません。"
    "数字はすべて2026年12月9日に確認したものです。",
]

STAGE = r"""
<style>
.panel h2.zy-h{margin:28px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.zy-h:first-of-type{margin-top:4px}
.zy-chips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 10px;align-items:center}
.zy-chips .lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;flex:0 0 100%}
.zy-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:7px 12px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:36px}
.zy-chips button.on{background:#fff7ed;border-color:#ea580c;color:#9a3412}
.zy-src{font-size:12.5px;color:var(--ink-2);background:#f8fafc;border-radius:10px;padding:8px 12px;margin:0 0 12px;line-height:1.7}
.zy-src:empty{display:none}
.zy-src b{color:var(--ink)}
.zy-form{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.zy-st{border:1.5px solid var(--line);border-radius:14px;padding:12px;background:#fff;min-width:0;border-top-width:5px}
.zy-st.s1{border-top-color:#38bdf8}.zy-st.s2{border-top-color:#a78bfa}.zy-st.s3{border-top-color:#f472b6}
.zy-st.off .zy-in{display:none}
.zy-st .field{margin:10px 0 0}
.zy-st .field label{margin-bottom:4px}
.zy-tg{display:flex;align-items:center;gap:8px;font-weight:800;font-size:14px;cursor:pointer;min-height:32px;line-height:1.4}
.zy-tg input{width:20px;height:20px;accent-color:#2563eb;flex:0 0 auto;margin:0}
.zy-pair{display:flex;gap:8px;align-items:center}
.zy-pair input[type=range]{flex:1;min-width:0}
.zy-pair input[type=number]{flex:0 0 84px;width:84px;padding:9px 8px;border:1.5px solid var(--line);border-radius:10px;font:inherit;font-weight:800;font-size:16px;text-align:right;background:#fff;color:var(--ink)}
.zy-pair .u{flex:0 0 auto;font-size:12.5px;font-weight:700;color:var(--ink-2)}
.zy-seed{margin:12px 0 0;background:#f8fafc;border-radius:10px;padding:8px 12px}
.zy-pref select{width:100%;max-width:340px;padding:10px 8px;border:1.5px solid var(--line);border-radius:10px;font:inherit;font-weight:700;font-size:16px;background:#fff}
#zyStage{position:relative;border-radius:14px;overflow:hidden;background:#0b1024;border:1px solid #1e293b}
#zyMount{display:block;width:100%;aspect-ratio:16/11;touch-action:pan-y}
.zy-toast{position:absolute;left:50%;top:10px;transform:translate(-50%,-8px) scale(.94);opacity:0;transition:opacity .3s,transform .4s cubic-bezier(.2,1.4,.4,1);background:rgba(255,251,235,.97);color:#78350f;font-weight:800;padding:8px 16px;border-radius:999px;pointer-events:none;font-size:14px;max-width:94%;text-align:center;box-shadow:0 8px 24px rgba(0,0,0,.35);white-space:nowrap}
.zy-toast.show{opacity:1;transform:translate(-50%,0) scale(1)}
.zy-toast.bad{background:rgba(254,242,242,.97);color:#991b1b}
.zy-ctrl{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 4px}
.zy-ctrl .btn{width:auto;padding:10px 16px;min-height:44px}
.zy-cards{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.zy-cards div{background:#eff6ff;border-radius:12px;padding:9px 8px;text-align:center;min-width:0}
.zy-cards span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700;line-height:1.4}
.zy-cards b{display:block;font-size:22px;color:#1e3a8a;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.zy-cards small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.zy-cards div.hi{background:#fff7ed}.zy-cards div.hi b{color:#9a3412;font-size:26px}
.zy-cards div.pr{background:#fdf2f8}.zy-cards div.pr b{color:#9d174d}
.zy-note{font-size:13.5px;color:var(--ink);background:#eff6ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7}
.zy-cv{display:block;width:100%;border-radius:14px;touch-action:pan-y;margin-top:12px}
#zyPath{aspect-ratio:16/8;background:#fffbeb;border:1px solid #fde68a}
#zyHist{aspect-ratio:16/8;background:#f8fafc;border:1px solid var(--line)}
.zy-p{max-width:520px}
.zy-formula{font-size:12.5px;color:var(--ink-2);margin:10px 0 0;line-height:1.7}
.article .seo-refs li{overflow-wrap:anywhere}
.article td,.article th{white-space:nowrap}
.zy-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.zy-quiz summary{cursor:pointer;font-weight:700;min-height:34px;display:flex;align-items:center}
.zy-quiz p{margin:8px 0 2px}
@media (max-width:760px){.zy-form{grid-template-columns:1fr}.zy-cards{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#zyMount{aspect-ratio:1/1.32}#zyPath{aspect-ratio:1/.92}#zyHist{aspect-ratio:1/.9}
 .zy-toast{font-size:12.5px;padding:7px 12px}.zy-ctrl .btn{padding:10px 12px;font-size:14px}.zy-cards b{font-size:20px}.zy-cards div.hi b{font-size:23px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="zy-h">① 大会をえらぶ・チーム数を入れる</h2>
    <div class="zy-chips" id="zyPre"><span class="lab">実際の大会の数字を入れる（2026年度）</span></div>
    <div class="field zy-pref" id="fPref"><label for="zyPref">夏の高校野球の地方大会 <span class="hint">（49大会・2026年の参加チーム数）</span></label><select id="zyPref" aria-label="夏の高校野球の地方大会"></select></div>
    <p class="zy-src" id="zyPreNote"></p>
    <div class="zy-form">
      <div class="zy-st s1" id="bLocal">
        <label class="zy-tg"><input type="checkbox" id="cLocal" checked> 地区大会（都道府県大会など）</label>
        <div class="zy-in">
          <div class="field"><label for="nLocal">参加チーム数</label><div class="zy-pair"><input type="range" id="kLocal" min="2" max="300" step="1" value="174" aria-label="地区大会の参加チーム数（スライダー）"><input type="number" id="nLocal" min="1" max="10000" step="1" value="174" inputmode="numeric"><span class="u">チーム</span></div></div>
          <div class="field"><label for="nLocalQ">次の大会へ進めるチーム数 <span class="hint">（優勝だけなら1）</span></label><div class="zy-pair"><input type="number" id="nLocalQ" min="1" max="64" step="1" value="1" inputmode="numeric"><span class="u">チーム</span></div></div>
        </div>
      </div>
      <div class="zy-st s2 off" id="bBlock">
        <label class="zy-tg"><input type="checkbox" id="cBlock"> ブロック大会（関東大会など）</label>
        <div class="zy-in">
          <div class="field"><label for="nBlock">参加チーム数</label><div class="zy-pair"><input type="range" id="kBlock" min="2" max="64" step="1" value="16" aria-label="ブロック大会の参加チーム数（スライダー）"><input type="number" id="nBlock" min="1" max="10000" step="1" value="16" inputmode="numeric"><span class="u">チーム</span></div></div>
          <div class="field"><label for="nBlockQ">全国大会へ進めるチーム数 <span class="hint">（優勝だけなら1）</span></label><div class="zy-pair"><input type="number" id="nBlockQ" min="1" max="64" step="1" value="1" inputmode="numeric"><span class="u">チーム</span></div></div>
        </div>
      </div>
      <div class="zy-st s3" id="bNat">
        <div class="zy-tg" style="cursor:default">🏆 全国大会</div>
        <div class="zy-in">
          <div class="field"><label for="nNat">出場チーム数</label><div class="zy-pair"><input type="range" id="kNat" min="2" max="128" step="1" value="49" aria-label="全国大会の出場チーム数（スライダー）"><input type="number" id="nNat" min="1" max="10000" step="1" value="49" inputmode="numeric"><span class="u">チーム</span></div></div>
        </div>
      </div>
    </div>
    <div class="zy-seed"><label class="zy-tg" style="font-weight:700;font-size:13.5px"><input type="checkbox" id="cSeed"> 自分のチームは「1回戦がない山（シード・不戦勝）」に入ったことにする</label></div>

    <h2 class="zy-h">② トーナメント表（やぐら）をのぼる</h2>
    <div id="zyStage">
      <canvas id="zyMount" aria-label="トーナメント表が下から上へ伸びて、自分のチームの線が1勝ずつ光ってのぼるアニメーション"></canvas>
      <div class="zy-toast" id="zyToast"></div>
    </div>
    <div class="zy-ctrl">
      <button class="btn btn-primary" id="zyPlay" type="button">▶ 大会を1回やってみる</button>
      <button class="btn btn-ghost" id="zyWin" type="button">🏆 全部勝つところを見る</button>
      <button class="btn btn-ghost" id="zyGrow" type="button">↺ やぐらをのばしなおす</button>
    </div>
    <div class="zy-cards">
      <div class="hi"><span>優勝までに必要な勝ち数（1回戦から）</span><b id="zyMax"></b><small id="zyMaxS"></small></div>
      <div><span>1回戦がない山に入ると</span><b id="zyMin"></b><small id="zyMinS"></small></div>
      <div><span>優勝が決まるまでの試合の数</span><b id="zyGames"></b><small id="zyGamesS"></small></div>
      <div class="pr"><span id="zyProbL">全部勝ちぬく確率</span><b id="zyProb"></b><small id="zyProbS"></small></div>
    </div>
    <p class="zy-note" id="zyNote"></p>
    <canvas class="zy-cv" id="zyPath" aria-label="自分のチームの通り道を大きくした階段の絵。1勝ごとに1段のぼる"></canvas>

    <h2 class="zy-h">③ 1試合に勝つ確率を入れる</h2>
    <div class="field zy-p"><label for="nP">1試合に勝つ確率 <span class="hint">（どの試合も同じとして計算）</span></label><div class="zy-pair"><input type="range" id="kP" min="50" max="95" step="1" value="80" aria-label="1試合に勝つ確率（スライダー）"><input type="number" id="nP" min="1" max="99" step="1" value="80" inputmode="numeric"><span class="u">%</span></div></div>
    <p class="zy-note" id="zyPnote"></p>

    <h2 class="zy-h">④ 1,000回 大会をやってみる</h2>
    <div class="zy-ctrl"><button class="btn btn-primary" id="zySim" type="button">🎲 1,000回 大会をやってみる</button></div>
    <canvas class="zy-cv" id="zyHist" aria-label="大会を1,000回くり返したとき、何試合目で負けたかの棒グラフ"></canvas>
    <p class="zy-note" id="zyHnote"></p>
    <p class="zy-formula">計算のしかた：必要な勝ち数＝「2を何回かけるとチーム数以上になるか」（log2 の切り上げ）。試合の数＝チーム数 − 次へ進むチーム数。全部勝ちぬく確率＝（1試合に勝つ確率）を勝ち数の回数だけかけ算。負けたら終わりのトーナメントとして計算した「めやす」です。実際の大会の数字は2026年度のもので、出どころはページ下の「参考にした資料」に書いています。</p>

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
  const easeOut = t => 1 - Math.pow(1 - clamp(t, 0, 1), 3);
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const VR = rng(20261209);
  const D = __DATA__;
  const nf = v => Math.round(v).toLocaleString('ja-JP');
  function pc(x) { const v = x * 100; if (v >= 1) return v.toFixed(1); if (v >= 0.01) return v.toFixed(2); if (v >= 0.0001) return v.toFixed(4); return '0.0001より小さい'; }
  const COL = { local: '#38bdf8', block: '#a78bfa', national: '#f472b6' };
  const SNAME = { local: '地区大会', block: 'ブロック大会', national: '全国大会' };

  // ---------- 計算 ----------
  function stageCalc(teams, q) {
    teams = Math.max(1, Math.floor(teams)); q = clamp(Math.floor(q || 1), 1, teams);
    let r = 0; while (q * Math.pow(2, r) < teams) r++;
    let size = 1; while (size < teams) size *= 2;
    const exact = q * Math.pow(2, r) === teams || size === teams;
    return { teams, q, max: r, min: exact ? r : Math.max(0, r - 1), games: teams - q, size };
  }
  function calc(o) {
    o = o || {}; const stages = [];
    const add = (key, n, q) => { n = Math.floor(+n || 0); if (n >= 1) { const c = stageCalc(n, q); c.key = key; c.name = SNAME[key]; stages.push(c); } };
    add('local', o.local, o.localQ); add('block', o.block, o.blockQ); add('national', o.national, 1);
    const sum = k => stages.reduce((a, x) => a + x[k], 0);
    const r = { stages, max: sum('max'), min: sum('min'), games: sum('games') };
    stages.forEach(x => { r[x.key] = { teams: x.teams, max: x.max, min: x.min, games: x.games }; });
    return r;
  }

  // ---------- 状態 ----------
  const st = { useLocal: true, local: 174, localQ: 1, useBlock: false, block: 16, blockQ: 1, national: 49, p: 0.8, seed: false, preset: 'koshien', pref: '愛知' };
  const curIn = () => ({ local: st.useLocal ? st.local : 0, localQ: st.localQ, block: st.useBlock ? st.block : 0, blockQ: st.blockQ, national: st.national });
  let M = null, grow = 0, growSp = 6, T = 0, first = true;
  const run = { mode: 'idle', i: 0, f: 0, dur: .5, res: [], pending: '', force: false, champ: false, lostAt: -1, lit: 0 };
  const SP = [], CONF = [];
  const hist = { res: null, shown: 0, cnt: [], disp: [], drops: [], done: false };

  function rname(sg, k) {
    const R = sg.max;
    if (sg.q === 1) { if (k === R - 1) return '決勝'; if (k === R - 2) return '準決勝'; if (k === R - 3) return '準々決勝'; }
    return (k + 1) + '回戦';
  }
  function build() {
    const c = calc(curIn()); let base = 0, frac = 0.3; const rounds = [];
    c.stages.forEach(sg => {
      const R = sg.max, B = sg.size, half = B / 2, byes = B - sg.teams;
      sg.isBye = j => byes > 0 && Math.floor((j + 1) * byes / half) > Math.floor(j * byes / half);
      const want = st.seed && sg.min < sg.max;
      let best = -1, bd = 9;
      if (R > 0) for (let j = 0; j < half; j++) { if (sg.isBye(j) !== want) continue; const d = Math.abs((j + 0.5) / half - frac); if (d < bd) { bd = d; best = j; } }
      if (best < 0) best = 0;
      sg.myLeaf = best * 2; sg.myBye = R > 0 && sg.isBye(best); sg.base = base;
      for (let k = 0; k < R; k++) rounds.push({ sg, k, bye: k === 0 && sg.myBye, name: rname(sg, k), left: k === 0 ? sg.teams : B / Math.pow(2, k) });
      base += R;
      if (R > 0) frac = (Math.floor(sg.myLeaf / Math.pow(2, R)) + 0.5) / (B / Math.pow(2, R));
    });
    M = { c, stages: c.stages, rounds, total: base, real: rounds.filter(r => !r.bye) };
    resetRun(); hist.res = null; hist.done = false;
  }
  function resetRun() { run.mode = 'idle'; run.i = 0; run.f = 0; run.res = []; run.pending = ''; run.champ = false; run.lostAt = -1; run.lit = 0; SP.length = 0; CONF.length = 0; }
  const wins = () => M.real.length;
  const probAll = () => Math.pow(st.p, wins());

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
    const tw = c.measureText(text).width, w = tw + 12, hh = size + 7;
    const x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 2, Math.max(2, W - w - 2)), y0 = clamp(y - hh / 2, 2, Hh - hh - 2);
    c.fillStyle = bg || 'rgba(4,6,16,.74)'; rrect(c, x0, y0, w, hh, hh / 2); c.fill();
    c.fillStyle = col || '#e2e8f0'; c.textAlign = 'left'; c.fillText(text, x0 + 6, y0 + hh / 2 + .5);
  }
  function emoji(c, e, x, y, size) { c.save(); c.font = `${size}px ${EFONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#000'; c.fillText(e, x, y); c.restore(); }
  const onScreen = c => { const r = c.getBoundingClientRect(); return r.bottom > -40 && r.top < (window.innerHeight || 800) + 40; };
  function polyPart(c, pts, f) {
    let len = 0; const seg = [];
    for (let i = 1; i < pts.length; i++) { const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(l); len += l; }
    let rest = len * clamp(f, 0, 1), end = pts[0];
    c.beginPath(); c.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) {
      const l = seg[i - 1];
      if (rest >= l || l === 0) { c.lineTo(pts[i][0], pts[i][1]); rest -= l; end = pts[i]; }
      else { const t = rest / l; end = [lerp(pts[i - 1][0], pts[i][0], t), lerp(pts[i - 1][1], pts[i][1], t)]; c.lineTo(end[0], end[1]); break; }
    }
    c.stroke(); return end;
  }
  function trophy(c, x, y, s, lit, t) {
    c.save(); c.translate(x, y);
    if (lit > 0) {
      c.save(); c.translate(0, -s * .2); c.rotate(t * .5); c.globalAlpha = .3 * lit; c.fillStyle = '#fde68a';
      for (let i = 0; i < 12; i++) { c.rotate(Math.PI / 6); c.beginPath(); c.moveTo(0, 0); c.lineTo(-s * .16, -s * 1.7); c.lineTo(s * .16, -s * 1.7); c.closePath(); c.fill(); }
      c.restore();
      const k = 1 + .12 * Math.sin(t * 5) * lit; c.scale(k, k);
    }
    const g = c.createLinearGradient(-s * .5, 0, s * .5, 0);
    if (lit > 0) { g.addColorStop(0, '#f59e0b'); g.addColorStop(.45, '#fef3c7'); g.addColorStop(1, '#d97706'); } else { g.addColorStop(0, '#475569'); g.addColorStop(.5, '#94a3b8'); g.addColorStop(1, '#475569'); }
    c.fillStyle = g; c.strokeStyle = lit > 0 ? '#fbbf24' : '#64748b'; c.lineWidth = s * .1;
    c.beginPath(); c.arc(-s * .42, -s * .3, s * .19, Math.PI * .5, Math.PI * 1.5); c.stroke();
    c.beginPath(); c.arc(s * .42, -s * .3, s * .19, -Math.PI * .5, Math.PI * .5); c.stroke();
    c.beginPath(); c.moveTo(-s * .44, -s * .58); c.lineTo(s * .44, -s * .58); c.quadraticCurveTo(s * .42, s * .04, 0, s * .12); c.quadraticCurveTo(-s * .42, s * .04, -s * .44, -s * .58); c.closePath(); c.fill();
    c.fillRect(-s * .07, s * .1, s * .14, s * .2); c.fillRect(-s * .3, s * .3, s * .6, s * .14);
    c.restore();
  }
  function burst(x, y, n, cols) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.283, v = 40 + Math.random() * 120; SP.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 30, life: 1, c: cols[i % cols.length] }); } }
  function confetti(W) { const cols = ['#f472b6', '#fbbf24', '#34d399', '#60a5fa', '#c084fc', '#fb7185', '#fef08a']; for (let i = 0; i < 150; i++) CONF.push({ x: Math.random() * W, y: -20 - Math.random() * 260, vx: (Math.random() - .5) * 60, vy: 90 + Math.random() * 150, r: Math.random() * 6.28, vr: (Math.random() - .5) * 9, s: 4 + Math.random() * 5, c: cols[i % cols.length], life: 1 }); }

  // ---------- ② やぐら ----------
  const mcv = $('zyMount'), mctx = mcv.getContext('2d');
  let stripe = null;
  function layout(W, H) {
    const n = M.stages.length, top = 74, lab = 22;
    const lv = clamp((H - top - 6 - lab * n) / Math.max(1, M.total), 5, 46);
    let y = H - 6;
    M.stages.forEach(sg => { sg.yl = y - lab / 2; sg.y0 = y - lab; sg.lv = lv; y = sg.y0 - sg.max * lv; sg.yt = y; });
    M.padX = 12; M.W = W; M.topY = y; M.maxSlots = Math.floor((W - 24) / 3.4);
  }
  const nx = (sg, k, i) => M.padX + (i + 0.5) / (sg.size / Math.pow(2, k)) * (M.W - 2 * M.padX);
  const ny = (sg, k) => sg.y0 - k * sg.lv;
  function roundPts(i) {
    const r = M.rounds[i], sg = r.sg, k = r.k, a = Math.floor(sg.myLeaf / Math.pow(2, k)), b = Math.floor(a / 2);
    const pts = [[nx(sg, k, a), ny(sg, k)], [nx(sg, k, a), ny(sg, k + 1)], [nx(sg, k + 1, b), ny(sg, k + 1)]];
    if (k === sg.max - 1) {
      const nxt = M.stages[M.stages.indexOf(sg) + 1];
      if (nxt) { const x1 = nx(nxt, 0, nxt.myLeaf), ym = ny(sg, k + 1) - 9; pts.push([pts[2][0], ym], [x1, ym], [x1, nxt.y0]); }
      else pts.push([pts[2][0], pts[2][1] - 12]);
    }
    return pts;
  }
  function drawMount() {
    const [W, H, d] = fit(mcv), c = mctx; c.setTransform(d, 0, 0, d, 0, 0);
    const bg = c.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, '#1e1b4b'); bg.addColorStop(.5, '#0f172a'); bg.addColorStop(1, '#020617');
    c.fillStyle = bg; c.fillRect(0, 0, W, H);
    for (let i = 0; i < 46; i++) { const r = rng(i * 77 + 5), x = r() * W, y = r() * H * .7, tw = .35 + .35 * Math.sin(T * (1 + r() * 2) + i); c.fillStyle = `rgba(255,255,255,${tw * .5})`; c.fillRect(x, y, 1.4, 1.4); }
    layout(W, H);
    if (!stripe) { const pc_ = document.createElement('canvas'); pc_.width = 4; pc_.height = 4; const p = pc_.getContext('2d'); p.fillStyle = 'rgba(148,163,184,.6)'; p.fillRect(0, 0, 1, 4); stripe = c.createPattern(pc_, 'repeat'); }
    const small = W < 480;
    M.stages.forEach((sg, si) => {
      const R = sg.max, col = COL[sg.key];
      // 段ごと
      for (let k = 0; k < R; k++) {
        const f = clamp(grow - (sg.base + k), 0, 1); if (f <= 0) continue;
        const slots = sg.size / Math.pow(2, k), y0 = ny(sg, k), y1 = ny(sg, k + 1), yy = lerp(y0, y1, easeOut(f));
        if (slots > M.maxSlots) {
          // 線が多すぎる段は、しま模様の帯にちぢめる
          c.save(); c.globalAlpha = .9; c.fillStyle = stripe; c.fillRect(M.padX, yy, W - 2 * M.padX, y0 - yy); c.restore();
          c.fillStyle = col; c.globalAlpha = .16; c.fillRect(M.padX, yy, W - 2 * M.padX, y0 - yy); c.globalAlpha = 1;
          c.strokeStyle = 'rgba(148,163,184,.7)'; c.lineWidth = 1; c.beginPath(); c.moveTo(M.padX, yy); c.lineTo(W - M.padX, yy); c.stroke();
        } else {
          c.strokeStyle = 'rgba(203,213,225,.78)'; c.lineWidth = slots > 70 ? .8 : slots > 34 ? 1 : 1.4; c.beginPath();
          for (let i = 0; i < slots; i++) {
            const j = i >> 1, bye = k === 0 && sg.isBye(j);
            if (bye && (i & 1)) continue;
            const x = nx(sg, k, i);
            if (bye) { for (let q = y0; q > yy; q -= 6) { c.moveTo(x, q); c.lineTo(x, Math.max(yy, q - 3)); } }
            else { c.moveTo(x, y0); c.lineTo(x, yy); }
            if (f >= 1 && !(i & 1)) { const xm = nx(sg, k + 1, j); c.moveTo(x, y1); c.lineTo(bye ? xm : nx(sg, k, i + 1), y1); }
          }
          c.stroke();
        }
      }
      // 段の名前
      for (let k = 0; k < R; k++) {
        if (grow < sg.base + k + 1) continue;
        if (sg.lv < 15 && (R - 1 - k) % 2 === 1) continue;
        if (sg.lv < 9 && (R - 1 - k) % 4 !== 0) continue;
        const left = k === 0 ? sg.teams : sg.size / Math.pow(2, k), slots = sg.size / Math.pow(2, k);
        const txt = rname(sg, k) + (slots > M.maxSlots || !small ? '　' + nf(left) + 'チーム' : '');
        pill(c, W, H, txt, W - 4, ny(sg, k) - sg.lv / 2, 'r', '#e2e8f0', sg.lv < 15 ? 9.5 : 10.5, 'rgba(2,6,23,.66)');
      }
      // 大会の名前
      if (grow >= sg.base) {
        const t = `${sg.name}　${nf(sg.teams)}チーム` + (sg.q > 1 ? (small ? `（上位${sg.q}）` : `（${sg.q}チームが次へ）`) : '') + ` → ${sg.myBye ? sg.min : sg.max}勝`;
        c.font = `800 ${small ? 11.5 : 13}px ${FONT}`; c.textBaseline = 'middle'; c.fillStyle = col;
        // 下の大会からのぼってくる自分の線と重ならないほうへ寄せる
        const tw = c.measureText(t).width, hx = si > 0 && sg.max > 0 ? nx(sg, 0, sg.myLeaf) : -1;
        if (hx < 0 || Math.abs(hx - W / 2) > tw / 2 + 10) { c.textAlign = 'center'; c.fillText(t, W / 2, sg.yl + 1); }
        else if (hx > W / 2) { c.textAlign = 'left'; c.fillText(t, Math.max(M.padX, hx - 12 - tw), sg.yl + 1); }
        else { c.textAlign = 'right'; c.fillText(t, Math.min(W - M.padX, hx + 12 + tw), sg.yl + 1); }
      }
    });
    // 自分の道
    const n = M.rounds.length; let head = null;
    c.lineCap = 'round'; c.lineJoin = 'round';
    for (let i = 0; i < n; i++) {
      const r = M.rounds[i]; if (grow < r.sg.base + r.k + 1) break;
      const pts = roundPts(i);
      if (i === 0) head = pts[0];
      const done = run.res[i];
      if (!done && !(run.mode === 'play' && i === run.i)) { c.save(); c.setLineDash([4, 5]); c.strokeStyle = 'rgba(251,191,36,.5)'; c.lineWidth = 1.6; polyPart(c, pts, 1); c.restore(); continue; }
      let f = 1, lost = false;
      if (done === 'l') { f = .55; lost = true; } else if (!done) f = run.f;
      c.save(); c.shadowColor = r.bye || done === 'b' ? '#67e8f9' : '#fbbf24'; c.shadowBlur = 12; c.strokeStyle = r.bye ? '#67e8f9' : '#fbbf24'; c.lineWidth = 3.4;
      if (!done && run.pending === 'l') f = Math.min(f, .55);
      head = polyPart(c, pts, f); c.restore();
      c.strokeStyle = '#fffbeb'; c.lineWidth = 1; polyPart(c, pts, f);
      if (lost) { c.strokeStyle = '#f87171'; c.lineWidth = 3; c.beginPath(); c.moveTo(head[0] - 7, head[1] - 7); c.lineTo(head[0] + 7, head[1] + 7); c.moveTo(head[0] + 7, head[1] - 7); c.lineTo(head[0] - 7, head[1] + 7); c.stroke(); }
    }
    if (n === 0 && M.stages.length) { const sg = M.stages[M.stages.length - 1]; head = [nx(sg, 0, 0), sg.y0]; }
    // 優勝カップ
    const last = M.stages[M.stages.length - 1];
    if (last) {
      const tx = clamp(nx(last, last.max, Math.floor(last.myLeaf / Math.pow(2, last.max))), 44, W - 44), ty = Math.max(46, M.topY - 30);
      if (grow >= M.total) trophy(c, tx, ty, small ? 30 : 34, run.lit, T);
    }
    // 自分の点
    if (head && run.lostAt < 0 && grow >= 1) {
      const pu = 5 + 2 * Math.sin(T * 6);
      c.save(); c.shadowColor = '#fbbf24'; c.shadowBlur = 16; c.fillStyle = '#fffbeb'; c.beginPath(); c.arc(head[0], head[1], pu, 0, 6.283); c.fill(); c.restore();
      c.fillStyle = '#f59e0b'; c.beginPath(); c.arc(head[0], head[1], 2.6, 0, 6.283); c.fill();
      if (run.mode !== 'play' && run.res.length === 0) pill(c, W, H, '自分のチーム', head[0], head[1] - 15, 'c', '#78350f', 10.5, 'rgba(254,243,199,.95)');
    }
    M.head = head;
    // 火花・紙吹雪
    SP.forEach(p => { c.globalAlpha = clamp(p.life, 0, 1); c.fillStyle = p.c; c.beginPath(); c.arc(p.x, p.y, 2.2, 0, 6.283); c.fill(); }); c.globalAlpha = 1;
    CONF.forEach(p => { c.save(); c.translate(p.x, p.y); c.rotate(p.r); c.globalAlpha = clamp(p.life * 2, 0, 1); c.fillStyle = p.c; c.fillRect(-p.s / 2, -p.s / 4, p.s, p.s / 2); c.restore(); });
    if (run.champ) { c.font = `900 ${small ? 20 : 26}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#fef08a'; c.shadowColor = '#f59e0b'; c.shadowBlur = 14; c.fillText('優勝！', W / 2, 20); c.shadowBlur = 0; }
  }

  // ---------- 自分の通り道（階段） ----------
  const pcv = $('zyPath'), pctx = pcv.getContext('2d');
  function drawPath() {
    const [W, H, d] = fit(pcv), c = pctx; c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H);
    const n = M.rounds.length, padL = 12, padR = 44, padT = 86, padB = 34;
    c.font = `800 13px ${FONT}`; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillStyle = '#78350f';
    c.fillText('自分の通り道（大きくした図）：1勝で1段のぼる', 10, 14);
    if (n === 0) { c.font = `700 14px ${FONT}`; c.textAlign = 'center'; c.fillStyle = '#92400e'; c.fillText('試合なしで次へ進めます', W / 2, H / 2); return; }
    const sw = (W - padL - padR) / n, sh = (H - padT - padB) / n, P = i => [padL + i * sw, H - padB - i * sh];
    // 大会ごとの色の帯
    M.stages.forEach(sg => { if (!sg.max) return; const x0 = P(sg.base)[0], x1 = P(sg.base + sg.max)[0]; c.fillStyle = COL[sg.key]; c.globalAlpha = .14; c.fillRect(x0, 26, x1 - x0, H - 26); c.globalAlpha = 1;
      c.font = `800 ${sw * sg.max < 80 ? 10 : 12}px ${FONT}`; c.textAlign = 'center'; c.fillStyle = '#334155'; const nm = sw * sg.max < 64 ? sg.name.replace('大会', '') : sg.name; c.fillText(nm, (x0 + x1) / 2, H - 12); });
    c.lineCap = 'round'; c.lineJoin = 'round';
    let head = P(0), wonN = 0, realI = 0;
    for (let i = 0; i < n; i++) {
      const r = M.rounds[i], a = P(i), b = P(i + 1), pts = [a, [b[0], a[1]], b], done = run.res[i];
      // 相手
      if (!r.bye) { const ox = Math.min(sw * .55, 18); c.strokeStyle = '#94a3b8'; c.lineWidth = 2; c.beginPath(); c.moveTo(b[0], a[1]); c.lineTo(b[0] + ox, a[1]); c.stroke(); c.fillStyle = '#94a3b8'; c.beginPath(); c.arc(b[0] + ox, a[1], 3.2, 0, 6.283); c.fill(); }
      c.strokeStyle = '#d6d3d1'; c.lineWidth = 4; polyPart(c, pts, 1);
      const cur = run.mode === 'play' && i === run.i;
      if (done || cur) {
        let f = done === 'l' ? .5 : done ? 1 : run.f; if (cur && run.pending === 'l') f = Math.min(f, .5);
        c.save(); c.shadowColor = '#f59e0b'; c.shadowBlur = 8; c.strokeStyle = r.bye ? '#06b6d4' : '#f59e0b'; c.lineWidth = 4.5; head = polyPart(c, pts, f); c.restore();
      }
      if (!r.bye) realI++;
      if (done === 'w') wonN++;
      const fs = sw < 20 ? 9 : 11;
      c.font = `800 ${fs}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = done === 'w' ? '#b45309' : '#78716c';
      const lab = r.bye ? (sw >= 40 ? '不戦勝' : '休') : (sw >= 46 ? realI + '勝目' : '' + realI);
      if (sw >= 13 || i % 2 === n % 2) c.fillText(lab, (a[0] + b[0]) / 2, a[1] + 11);
      if (sw >= 62) { c.font = `700 10px ${FONT}`; c.fillStyle = '#57534e'; c.fillText(r.name, (a[0] + b[0]) / 2, a[1] - 9); }
    }
    const tp = P(n); trophy(c, clamp(tp[0] + 4, 26, W - 24), tp[1] - 30, 24, run.lit, T);
    const face = run.champ ? '🥳' : run.lostAt >= 0 ? '😢' : '🙂';
    emoji(c, face, head[0] - (run.champ ? 30 : 0), head[1] - 13 + (run.mode === 'play' ? Math.sin(T * 14) * 2 : 0), 20);
    if (run.lostAt >= 0) pill(c, W, H, `ここまで${wonN}勝。${M.rounds[run.lostAt].sg.name}の${M.rounds[run.lostAt].name}で負け`, head[0] + 14, head[1] - 34, 'l', '#fff', 11, 'rgba(153,27,27,.9)');
    c.font = `700 11px ${FONT}`; c.textAlign = 'left'; c.fillStyle = '#92400e'; c.fillText(`優勝まで ぜんぶで ${wins()}勝` + (M.rounds.length > wins() ? `（不戦勝 ${M.rounds.length - wins()}回は数えません）` : ''), 10, 34);
  }

  // ---------- ④ 1,000回 ----------
  const hcv = $('zyHist'), hctx = hcv.getContext('2d');
  function simulate(n, rnd) {
    const Wn = wins(), lost = new Array(Wn).fill(0), seq = []; let champ = 0;
    for (let t = 0; t < n; t++) { let k = 0; while (k < Wn && rnd() < st.p) k++; if (k === Wn) champ++; else lost[k]++; seq.push(k); }
    return { n, wins: Wn, p: st.p, lost, champ, rate: champ / n, seq };
  }
  function startHist(res) { hist.res = res; hist.shown = 0; hist.cnt = new Array(res.wins + 1).fill(0); hist.disp = new Array(res.wins + 1).fill(0); hist.drops = []; hist.done = false; }
  function drawHist() {
    const [W, H, d] = fit(hcv), c = hctx; c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H);
    const res = hist.res;
    c.textBaseline = 'middle';
    if (!res) { c.font = `700 14px ${FONT}`; c.textAlign = 'center'; c.fillStyle = '#64748b'; c.fillText('ボタンをおすと、1,000回分の結果がここに出ます', W / 2, H / 2 - 10); emoji(c, '🎲', W / 2, H / 2 + 24, 26); return; }
    const nb = res.wins + 1, padL = 10, padR = 10, padT = 44, padB = 40, bw = (W - padL - padR) / nb, gh = H - padT - padB;
    const exp = []; for (let k = 0; k < res.wins; k++) exp.push(res.n * Math.pow(res.p, k) * (1 - res.p)); exp.push(res.n * Math.pow(res.p, res.wins));
    const top = Math.max(1, Math.max.apply(null, res.lost.concat([res.champ]).concat(exp))) * 1.18;
    c.font = `800 13px ${FONT}`; c.textAlign = 'left'; c.fillStyle = '#0f172a'; c.fillText(`大会を ${nf(Math.min(res.n, Math.floor(hist.shown)))}回 やってみた結果`, 10, 14);
    c.font = `700 11px ${FONT}`; c.fillStyle = '#64748b'; c.fillText('棒＝その試合で負けた回数　横線＝計算どおりならこのくらい', 10, 31);
    c.strokeStyle = '#cbd5e1'; c.lineWidth = 1; c.beginPath(); c.moveTo(padL, H - padB); c.lineTo(W - padR, H - padB); c.stroke();
    let mx = 0; for (let k = 0; k < res.wins; k++) if (res.lost[k] > res.lost[mx]) mx = k;
    for (let k = 0; k < nb; k++) {
      const x = padL + k * bw, v = hist.disp[k], h = v / top * gh, champ = k === res.wins;
      const g = c.createLinearGradient(0, H - padB - h, 0, H - padB);
      if (champ) { g.addColorStop(0, '#fbbf24'); g.addColorStop(1, '#f59e0b'); } else { g.addColorStop(0, '#60a5fa'); g.addColorStop(1, '#2563eb'); }
      c.fillStyle = g; rrect(c, x + bw * .14, H - padB - h, bw * .72, h, Math.min(5, bw * .2)); c.fill();
      const ey = H - padB - exp[k] / top * gh; c.strokeStyle = '#0f172a'; c.lineWidth = 3; c.beginPath(); c.moveTo(x + bw * .08, ey); c.lineTo(x + bw * .92, ey); c.stroke();
      c.strokeStyle = '#fff'; c.lineWidth = 1.4; c.beginPath(); c.moveTo(x + bw * .08, ey); c.lineTo(x + bw * .92, ey); c.stroke();
      if (bw >= 24 || k === mx || champ) { c.font = `800 ${bw >= 30 ? 12 : 10.5}px ${FONT}`; c.textAlign = 'center'; c.fillStyle = champ ? '#b45309' : '#1e3a8a'; c.fillText(nf(hist.cnt[k]), x + bw / 2, Math.min(H - padB - h, ey) - 9); }
      c.font = `700 ${bw >= 24 ? 11 : 9.5}px ${FONT}`; c.textAlign = 'center'; c.fillStyle = '#475569';
      if (champ) emoji(c, '🏆', x + bw / 2, H - padB + 12, Math.min(16, bw * .9)); else if (bw >= 14 || k % 2 === 0) c.fillText(bw >= 46 ? (k + 1) + '試合目' : '' + (k + 1), x + bw / 2, H - padB + 11);
    }
    c.font = `700 11px ${FONT}`; c.textAlign = 'center'; c.fillStyle = '#64748b'; c.fillText('← 何試合目で負けたか（右はしは優勝）→', W / 2, H - 9);
    hist.drops.forEach(p => { const x = padL + (p.k + .5) * bw; c.fillStyle = p.k === res.wins ? '#f59e0b' : '#3b82f6'; c.beginPath(); c.arc(x + p.dx * bw * .25, p.y * (H - padB - 6 - padT) + padT, 2.6, 0, 6.283); c.fill(); });
  }

  // ---------- 進める ----------
  const toastEl = $('zyToast'); let toastT = -1;
  function toast(s, sec, bad) { toastEl.textContent = s; toastEl.classList.toggle('bad', !!bad); toastEl.classList.add('show'); toastT = T + (sec || 2); }
  function decide() {
    if (run.i >= M.rounds.length) { champion(); return; }
    const r = M.rounds[run.i]; run.pending = r.bye ? 'b' : (run.force || Math.random() < st.p ? 'w' : 'l'); run.f = 0;
  }
  function champion() {
    run.mode = 'done'; run.champ = true; run.lit = 1; confetti(mcv.clientWidth || 600);
    if (M.head) burst(M.head[0], M.head[1], 40, ['#fde68a', '#fbbf24', '#fff']);
    toast(`🏆 優勝！ ${wins()}連勝でした`, 3.5); ui();
  }
  function settle() {
    const r = M.rounds[run.i], pd = run.pending;
    if (pd === 'l') { run.res.push('l'); run.lostAt = run.i; run.mode = 'done'; const w = run.res.filter(x => x === 'w').length; toast(`${r.sg.name}の${r.name}で負け…（ここまで${w}勝）`, 3.5, true); ui(); return; }
    run.res.push(pd);
    if (M.head) burst(M.head[0], M.head[1], 14, pd === 'b' ? ['#67e8f9', '#fff'] : ['#fde68a', '#fbbf24', '#fff']);
    const w = run.res.filter(x => x === 'w').length;
    if (pd === 'b') toast('不戦勝（1回戦なし）で次へ', 1.4); else toast(`${w}勝目！　${r.sg.name} ${r.name}を勝ちぬけ`, 1.4);
    run.i++; decide();
  }
  function play(force) { resetRun(); run.force = !!force; run.mode = 'play'; run.dur = M.rounds.length > 12 ? .38 : M.rounds.length > 7 ? .5 : .65; if (grow < M.total + 1) growSp = Math.max(growSp, 14); decide(); ui(); }
  function tick(dt) {
    T += dt;
    if (grow < M.total + 1) grow = Math.min(M.total + 1, grow + dt * growSp);
    else if (first) { first = false; play(true); }
    if (run.mode === 'play' && grow >= M.total + 1) {
      run.f += dt / run.dur;
      let guard = 0; while (run.mode === 'play' && run.f >= (run.pending === 'l' ? .55 : 1) && guard++ < 50) settle();
    }
    for (let i = SP.length - 1; i >= 0; i--) { const p = SP[i]; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 220 * dt; p.life -= dt * 1.6; if (p.life <= 0) SP.splice(i, 1); }
    const Hh = mcv.clientHeight || 500;
    for (let i = CONF.length - 1; i >= 0; i--) { const p = CONF[i]; p.x += (p.vx + Math.sin(T * 3 + i) * 30) * dt; p.y += p.vy * dt; p.r += p.vr * dt; if (p.y > Hh - 30) p.life -= dt * 2; if (p.life <= 0 || p.y > Hh + 20) CONF.splice(i, 1); }
    if (toastT >= 0 && T > toastT) { toastEl.classList.remove('show'); toastT = -1; }
    if (hist.res) {
      const res = hist.res;
      if (hist.shown < res.n) {
        const a = Math.floor(hist.shown); hist.shown = Math.min(res.n, hist.shown + res.n / 2.6 * dt); const b = Math.floor(hist.shown);
        for (let i = a; i < b; i++) { const k = res.seq[i]; hist.cnt[k]++; if (hist.drops.length < 70 && i % Math.ceil(res.n / 260) === 0) hist.drops.push({ k, y: 0, dx: (VR() - .5) * 2 }); }
        if (hist.shown >= res.n && !hist.done) { hist.done = true; histNote(); }
      }
      for (let k = 0; k < hist.disp.length; k++) hist.disp[k] += (hist.cnt[k] - hist.disp[k]) * Math.min(1, dt * 12);
      for (let i = hist.drops.length - 1; i >= 0; i--) { const p = hist.drops[i]; p.y += dt * 2.4; if (p.y >= 1) hist.drops.splice(i, 1); }
    }
  }
  function drawAll(force) { if (force || onScreen(mcv)) drawMount(); if (force || onScreen(pcv)) drawPath(); if (force || onScreen(hcv)) drawHist(); }
  let lastT = 0;
  function loop(ts) { const dt = Math.min(.05, (ts - lastT) / 1000 || 0); lastT = ts; tick(dt); drawAll(false); requestAnimationFrame(loop); }

  // ---------- 表示 ----------
  function histNote() {
    const r = hist.res; if (!r) { $('zyHnote').textContent = `1試合に勝つ確率を${Math.round(st.p * 100)}%として、${wins()}連勝が必要な大会を1,000回くり返します。何試合目で負けることが多いか、予想してからおしてみましょう。`; return; }
    if (!hist.done) { $('zyHnote').textContent = `${nf(r.n)}回の大会を集計しています…`; return; }
    let mx = 0; for (let k = 0; k < r.wins; k++) if (r.lost[k] > r.lost[mx]) mx = k;
    $('zyHnote').textContent = `${nf(r.n)}回のうち、優勝できたのは${nf(r.champ)}回（${(r.rate * 100).toFixed(1)}%）。計算で出した確率は${pc(Math.pow(r.p, r.wins))}%です。` + (r.wins ? `いちばん多かったのは「${mx + 1}試合目で負け」の${nf(r.lost[mx])}回でした。` : '') + 'おすたびに結果は少し変わります。';
  }
  function ui() {
    const c = M.c, w = wins(), P = probAll();
    $('zyMax').textContent = c.max + '勝';
    $('zyMaxS').textContent = c.stages.length ? c.stages.map(s => s.name.replace('大会', '') + ' ' + s.max).join(' ＋ ') + '（勝）' : 'チーム数を入れてください';
    $('zyMin').textContent = c.min + '勝';
    $('zyMinS').textContent = c.min < c.max ? c.stages.map(s => s.name.replace('大会', '') + ' ' + s.min).join(' ＋ ') + '（勝）' : '全員が1回戦から出る大会です';
    $('zyGames').textContent = nf(c.games) + '試合';
    $('zyGamesS').textContent = c.stages.map(s => `${s.name.replace('大会', '')} ${nf(s.games)}`).join(' ＋ ') + '。負けるチームの数と同じ';
    $('zyProbL').textContent = `毎試合${Math.round(st.p * 100)}%で勝てるチームが ${w}連勝する確率`;
    $('zyProb').textContent = pc(P) + '%';
    $('zyProbS').textContent = P >= 1 ? '試合がないので100%' : P > 0 && 1 / P < 1e9 ? `およそ${nf(1 / P)}回に1回` : 'ほとんど0に近い';
    const big = c.stages.map(s => `${s.name}は${nf(s.teams)}チーム` + (s.q > 1 ? `（${s.q}チームが次へ）` : '')).join('、');
    $('zyNote').textContent = c.stages.length ? `${big}。優勝まで、1回戦から出ると${c.max}勝` + (c.min < c.max ? `、1回戦がない山に入ると${c.min}勝` : '') + `が必要です。` + (st.seed && c.min < c.max ? '（いまは「1回戦がない山」で絵をかいています）' : '') : '';
    const need = w > 0 ? Math.pow(.5, 1 / w) * 100 : 0;
    $('zyPnote').textContent = w > 0 ? `毎試合${Math.round(st.p * 100)}%で勝てるチームでも、${w}連勝できるのは約${pc(P)}%` + (1 / P < 1e9 ? `（およそ${nf(1 / P)}回に1回）` : '') + `。優勝の確率を半分（50%）にするには、1試合に勝つ確率が約${need.toFixed(1)}%必要です。` : '試合がありません。チーム数を2以上にしてください。';
    $('bLocal').classList.toggle('off', !st.useLocal); $('bBlock').classList.toggle('off', !st.useBlock);
    $('fPref').style.display = st.preset === 'koshien' ? '' : 'none';
    const pr = D.presets.find(p => p.id === st.preset);
    $('zyPreNote').innerHTML = pr ? `<b>${pr.full}</b>：${pr.note}` : '';
    document.querySelectorAll('#zyPre button').forEach(b => b.classList.toggle('on', b.dataset.id === st.preset));
    histNote();
  }
  function syncInputs() {
    $('cLocal').checked = st.useLocal; $('cBlock').checked = st.useBlock; $('cSeed').checked = st.seed;
    [['Local', st.local], ['Block', st.block], ['Nat', st.national]].forEach(([k, v]) => { $('n' + k).value = v; $('k' + k).value = clamp(v, +$('k' + k).min, +$('k' + k).max); });
    $('nLocalQ').value = st.localQ; $('nBlockQ').value = st.blockQ; $('nP').value = Math.round(st.p * 100); $('kP').value = clamp(Math.round(st.p * 100), 50, 95); $('zyPref').value = st.pref;
  }
  function refresh(keepPreset) { first = false; if (!keepPreset) st.preset = ''; build(); grow = 0; growSp = Math.max(8, M.total * 1.6); syncInputs(); ui(); }
  function bindNum(key, sk, lo, hi) {
    const n = $('n' + key), k = $('k' + key);
    const set = (v, src) => { v = clamp(Math.round(+v || lo), lo, hi); st[sk] = v; refresh(false); if (src === 'n') n.value = v; };
    if (k) k.addEventListener('input', () => set(k.value, 'k'));
    n.addEventListener('change', () => set(n.value, 'n'));
    n.addEventListener('input', () => { if (n.value !== '' && +n.value >= lo && +n.value <= hi) { st[sk] = Math.round(+n.value); st.preset = ''; build(); grow = 0; growSp = Math.max(8, M.total * 1.6); if (k) k.value = clamp(st[sk], +k.min, +k.max); ui(); } });
  }
  bindNum('Local', 'local', 1, 10000); bindNum('Block', 'block', 1, 10000); bindNum('Nat', 'national', 1, 10000); bindNum('LocalQ', 'localQ', 1, 64); bindNum('BlockQ', 'blockQ', 1, 64);
  function setP(v) { st.p = clamp(Math.round(+v || 50), 1, 99) / 100; resetRun(); hist.res = null; $('nP').value = Math.round(st.p * 100); $('kP').value = clamp(Math.round(st.p * 100), 50, 95); ui(); }
  $('kP').addEventListener('input', () => setP($('kP').value)); $('nP').addEventListener('change', () => setP($('nP').value));
  $('cLocal').addEventListener('change', e => { st.useLocal = e.target.checked; refresh(st.preset !== 'koshien'); });
  $('cBlock').addEventListener('change', e => { st.useBlock = e.target.checked; refresh(true); });
  $('cSeed').addEventListener('change', e => { st.seed = e.target.checked; refresh(true); });
  function applyPreset(id, pref) {
    const pr = D.presets.find(p => p.id === id); if (!pr) return;
    st.preset = id; st.national = pr.national; st.useBlock = false;
    if (id === 'koshien') { if (pref) st.pref = pref; const kk = D.koshien.find(x => x[0] === st.pref) || D.koshien[0]; st.pref = kk[0]; st.useLocal = true; st.local = kk[1]; st.localQ = 1; }
    else st.useLocal = false;
    refresh(true);
  }
  D.presets.forEach(p => { const b = document.createElement('button'); b.type = 'button'; b.dataset.id = p.id; b.textContent = `${p.emoji} ${p.label}（${p.national}）`; b.addEventListener('click', () => applyPreset(p.id)); $('zyPre').appendChild(b); });
  D.koshien.forEach(k => { const o = document.createElement('option'); o.value = k[0]; o.textContent = `${k[0]}（${k[1]}チーム）`; $('zyPref').appendChild(o); });
  $('zyPref').addEventListener('change', e => applyPreset('koshien', e.target.value));
  $('zyPlay').addEventListener('click', () => { play(false); $('zyStage').scrollIntoView({ block: 'nearest', behavior: 'smooth' }); });
  $('zyWin').addEventListener('click', () => { play(true); $('zyStage').scrollIntoView({ block: 'nearest', behavior: 'smooth' }); });
  $('zyGrow').addEventListener('click', () => { resetRun(); grow = 0; growSp = Math.max(4, M.total * .7); ui(); });
  $('zySim').addEventListener('click', () => { startHist(simulate(1000, Math.random)); histNote(); });

  // ---------- シェア ----------
  function shareText() {
    const c = M.c, w = wins();
    return `🏆全国大会で優勝するには何勝？ ` + c.stages.map(s => `${s.name}${nf(s.teams)}チーム`).join('→') + `だと、優勝まで${w}連勝が必要。毎試合${Math.round(st.p * 100)}%で勝てるチームでも、全部勝ちぬける確率は約${pc(probAll())}%！`;
  }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); toast('コピーしました', 1.6); } catch (e) { toast('コピーできませんでした', 1.6); } });

  // ---------- はじめる ----------
  build(); growSp = 5; syncInputs(); ui(); drawAll(true);
  requestAnimationFrame(ts => { lastT = ts; requestAnimationFrame(loop); });
  window.addEventListener('resize', () => drawAll(true));
  window.__t = {
    calc,
    prob(p, n) { p = p == null ? st.p : +p; const w = n == null ? wins() : +n, c = M.c; return { p, wins: w, all: Math.pow(p, w), max: Math.pow(p, c.max), min: Math.pow(p, c.min), need50: w > 0 ? Math.pow(.5, 1 / w) : 0 }; },
    sim(n, seed) { const r = simulate(n || 1000, seed == null ? Math.random : rng(seed)); startHist(r); hist.shown = r.n; hist.cnt = r.lost.concat([r.champ]); hist.disp = hist.cnt.slice(); hist.done = true; histNote(); drawAll(true); return { n: r.n, wins: r.wins, p: r.p, lost: r.lost, champ: r.champ, rate: r.rate, expect: Math.pow(r.p, r.wins) }; },
    set(o) {
      o = o || {};
      if (o.preset) applyPreset(o.preset, o.pref);
      ['local', 'block', 'national', 'localQ', 'blockQ'].forEach(k => { if (o[k] != null) { st[k] = Math.max(1, Math.round(+o[k])); st.preset = o.preset || ''; } });
      if (o.local != null) st.useLocal = true; if (o.block != null) st.useBlock = true;
      if (o.useLocal != null) st.useLocal = !!o.useLocal; if (o.useBlock != null) st.useBlock = !!o.useBlock;
      if (o.seed != null) st.seed = !!o.seed;
      if (o.p != null) st.p = clamp(+o.p, .01, .99);
      first = false; build(); syncInputs(); ui(); grow = o.grow === false ? 0 : M.total + 1; drawAll(true);
    },
    play(force) { first = false; grow = M.total + 1; play(force !== false); },
    step(s) { const n = Math.max(1, Math.round(s * 60)), dt = s / n; for (let i = 0; i < n; i++) tick(dt); drawAll(true); },
    get s() {
      return { input: curIn(), p: st.p, seed: st.seed, preset: st.preset, pref: st.pref, max: M.c.max, min: M.c.min, games: M.c.games, wins: wins(), rounds: M.rounds.map(r => r.sg.key + ':' + r.name + (r.bye ? '(不戦勝)' : '')),
        prob: probAll(), grow, total: M.total, mode: run.mode, res: run.res.join(''), champ: run.champ, lostAt: run.lostAt, confetti: CONF.length, sparks: SP.length, toast: toastEl.textContent,
        hist: hist.res ? { shown: Math.floor(hist.shown), cnt: hist.cnt.slice(), done: hist.done } : null, share: shareText() };
    },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def data_json():
    return json.dumps(dict(koshien=[[a, b] for a, b in KOSHIEN],
                           presets=[dict(id=i, emoji=e, label=l, national=n, full=f, note=t) for i, e, l, n, f, t in PRESETS]),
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
    <p class="zy-note" style="font-weight:400">{esc(NOTE)}</p>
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
    for n_ in (2, 16, 21, 32, 48, 49, 51, 64, 174, 3363):
        s_ = stage(n_)
        print(f"  {n_:>5}チーム: 最大{s_['max']}勝・最小{s_['min']}勝・{s_['games']}試合（やぐらの大きさ {s_['size']}）")
    c_ = calc(174, 0, 49)
    print(f"  愛知174→甲子園49: 最大{c_['max']}勝・最小{c_['min']}勝・{c_['games']}試合　80%で{c_['max']}連勝 {pc(0.8 ** c_['max'])}%　地方大会の合計 {sum(n for _, n in KOSHIEN):,}チーム")
