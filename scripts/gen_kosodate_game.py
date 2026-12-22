# -*- coding: utf-8 -*-
"""子育てゲーム（2026-12-22・リクエスト「子供を育てる過程のゲーム」）
   sims/kosodate-game/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_kosodate_game.py
   生まれて1か月から、18歳で家を出る日までを、12の「ある1日」で見守る。
   ①遊び：表情と仕草（サイン）を見て、時間と体力をやりくりしながら関わり方をえらぶ。気質・すきなこと・くせは毎回ちがう。
     点数はつけない。最後は、その子らしさと、実際に遊んだ場面を描き直したアルバムで終わる。
   ②実験：公的な調査の数字で、のびる速さ・できるようになる時期のはば・ねむりのめやすを動かして見る。
   絵は、関節のある体を Canvas で描く（画像ファイルは使わない）。体の大きさは、調査の身長をそのまま cm で使う。
   体力・時間・気質・声の高さなどは、このページの設定（めやす）。体罰や放置にあたる選択肢は入れない。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "kosodate-game"
NAME = "子育てゲーム"
CAT = "あそぶ・実験"
REQ = "子供を育てる過程のゲーム"   # 読者のリクエスト（原文のまま）
TITLE = "子育てゲーム｜赤ちゃんから家を出る日まで、表情を見て育てる無料シミュレーター｜シミュラボ"
DESC = ("赤ちゃんが生まれてから18歳で家を出る日までを、10分ほどで見守る無料の子育てゲーム。泣いている理由を表情と仕草から当て、時間と体力をやりくりします。"
        "生まれつきの気質は毎回ちがい、正解は1つではありません。最後は点数ではなく、思い出のアルバムに。"
        "身長ののびる速さ、歩き始める時期のはば、ねむりの時間のめやすも、公的な調査の数字で動かして見られます。")
OG_T = "子育てゲーム\n生まれてから、家を出る日まで"
OG_D = "この子は、なにを伝えたい？ 表情と仕草を見て、18年を10分で見守る。点数はなし。最後にのこるのは、思い出のアルバム。"
LEAD = "この子は、いま、なにを伝えたいのかな。顔と手足をよく見て、18年を見守りましょう。点数はありません。"
NOTE = ("身長・できるようになる時期・ねむりの時間は、公的な調査や資料の数字です。体力・時間のへり方、気質、声の高さは、このページで決めた設定（めやす）です。"
        "育児や医療の助言・診断をするページではありません。心配なことや困ったことがあるときは、健診のときや、お住まいの市区町村の相談窓口へ。")

# ---------- 調査の数字 ----------
# 令和5年 乳幼児身体発育調査（こども家庭庁） 表1・表2：3 10 25 50 75 90 97 パーセンタイル
MID = [0] + [m + .5 for m in range(1, 12)] + [15, 21, 27, 33, 39, 45, 51, 57, 63, 69, 75]   # か月（その月齢のはんいの真ん中）
HB = """45.2 46.7 48.1 49.4 50.7 51.7 52.7
51.3 52.7 54.1 55.5 56.8 57.9 58.9
54.9 56.4 57.7 59.2 60.5 61.7 62.7
58.0 59.4 60.8 62.3 63.6 64.8 65.9
60.2 61.7 63.1 64.6 66.0 67.2 68.3
61.9 63.3 64.7 66.2 67.7 68.9 70.1
63.2 64.7 66.1 67.6 69.1 70.3 71.6
64.4 65.9 67.3 68.8 70.3 71.6 72.8
65.5 66.9 68.4 70.0 71.5 72.8 74.0
66.5 68.0 69.4 71.0 72.6 73.9 75.2
67.4 69.0 70.5 72.1 73.6 75.0 76.3
68.4 69.9 71.4 73.1 74.7 76.1 77.4
71.6 73.2 74.8 76.5 78.2 79.7 81.1
76.7 78.5 80.2 82.1 84.0 85.6 87.2
80.5 82.3 84.2 86.3 88.3 90.1 91.9
84.3 86.3 88.3 90.5 92.7 94.6 96.6
87.8 89.9 92.0 94.3 96.6 98.7 100.8
91.0 93.2 95.4 97.8 100.3 102.5 104.7
94.2 96.4 98.7 101.3 103.9 106.2 108.6
97.3 99.6 102.0 104.7 107.4 109.9 112.3
100.3 102.8 105.2 108.0 110.9 113.5 116.0
103.3 105.8 108.4 111.3 114.3 117.0 119.7
106.3 108.8 111.5 114.5 117.6 120.4 123.2"""
HG = """44.5 46.0 47.4 48.8 50.0 51.1 52.0
50.5 51.9 53.1 54.5 55.8 56.9 57.9
53.9 55.2 56.5 57.9 59.2 60.4 61.5
56.5 57.9 59.2 60.6 62.0 63.2 64.3
58.6 60.0 61.4 62.8 64.2 65.5 66.6
60.4 61.8 63.2 64.7 66.1 67.4 68.6
61.9 63.3 64.7 66.3 67.8 69.0 70.3
63.2 64.6 66.1 67.6 69.1 70.5 71.7
64.3 65.8 67.2 68.8 70.4 71.7 73.0
65.3 66.8 68.3 69.9 71.5 72.8 74.2
66.2 67.7 69.3 70.9 72.5 73.9 75.2
67.1 68.7 70.2 71.9 73.5 74.9 76.3
70.3 72.0 73.6 75.3 77.0 78.5 80.0
75.6 77.4 79.1 81.0 82.9 84.6 86.2
79.5 81.3 83.2 85.2 87.2 89.1 90.8
83.4 85.4 87.4 89.6 91.7 93.7 95.6
86.8 88.8 90.9 93.2 95.6 97.6 99.7
89.9 92.1 94.3 96.7 99.2 101.4 103.6
93.2 95.5 97.8 100.4 103.0 105.4 107.7
96.5 98.8 101.3 104.0 106.8 109.3 111.8
99.6 102.1 104.6 107.5 110.4 113.1 115.7
102.5 105.1 107.8 110.8 113.9 116.7 119.5
105.4 108.1 110.9 114.1 117.3 120.2 123.2"""
WB = """2.32 2.58 2.80 3.06 3.32 3.56 3.82
3.76 4.09 4.43 4.80 5.16 5.49 5.80
4.59 4.98 5.37 5.80 6.23 6.60 6.97
5.22 5.65 6.08 6.55 7.02 7.43 7.84
5.71 6.16 6.62 7.12 7.62 8.06 8.50
6.09 6.56 7.04 7.56 8.08 8.55 9.01
6.40 6.88 7.37 7.91 8.45 8.93 9.41
6.64 7.14 7.63 8.19 8.74 9.24 9.73
6.85 7.35 7.86 8.42 8.99 9.49 10.00
7.03 7.54 8.05 8.63 9.20 9.72 10.23
7.20 7.71 8.24 8.82 9.40 9.93 10.45
7.37 7.88 8.41 9.00 9.59 10.13 10.66
7.94 8.48 9.04 9.66 10.29 10.86 11.43
8.93 9.53 10.15 10.84 11.55 12.19 12.84
9.85 10.50 11.18 11.95 12.75 13.48 14.22
10.66 11.36 12.09 12.94 13.83 14.65 15.50
11.38 12.12 12.91 13.83 14.81 15.74 16.70
12.10 12.87 13.72 14.72 15.80 16.84 17.94
12.84 13.66 14.56 15.64 16.83 18.01 19.27
13.64 14.50 15.45 16.62 17.94 19.27 20.74
14.49 15.38 16.39 17.66 19.12 20.63 22.35
15.37 16.30 17.37 18.74 20.36 22.08 24.12
16.28 17.25 18.37 19.85 21.64 23.62 26.04"""
WG = """2.22 2.46 2.70 2.95 3.21 3.44 3.66
3.51 3.81 4.11 4.44 4.77 5.07 5.36
4.27 4.61 4.95 5.33 5.71 6.06 6.39
4.90 5.27 5.64 6.06 6.48 6.86 7.24
5.40 5.79 6.19 6.64 7.10 7.51 7.92
5.79 6.20 6.63 7.10 7.59 8.03 8.46
6.10 6.53 6.97 7.47 7.97 8.44 8.90
6.34 6.78 7.24 7.75 8.28 8.76 9.25
6.54 6.99 7.46 7.99 8.53 9.03 9.54
6.70 7.16 7.64 8.19 8.75 9.26 9.79
6.85 7.32 7.80 8.36 8.94 9.47 10.01
6.99 7.46 7.96 8.53 9.12 9.66 10.22
7.49 7.98 8.51 9.12 9.76 10.36 10.97
8.50 9.04 9.62 10.30 11.03 11.71 12.43
9.52 10.11 10.74 11.50 12.31 13.10 13.92
10.46 11.09 11.77 12.60 13.50 14.39 15.33
11.19 11.85 12.59 13.48 14.46 15.43 16.49
11.82 12.53 13.31 14.28 15.37 16.46 17.65
12.51 13.28 14.14 15.21 16.44 17.69 19.10
13.24 14.07 15.01 16.21 17.60 19.05 20.71
13.98 14.88 15.91 17.24 18.80 20.48 22.45
14.75 15.72 16.85 18.34 20.13 22.10 24.49
15.52 16.58 17.85 19.53 21.63 24.00 27.01"""
grid = lambda s: [[float(v) for v in r.split()] for r in s.splitlines()]
# 令和6年度 学校保健統計（文部科学省）：5〜17歳の平均。年齢は4月1日現在の満年齢なので、グラフでは ＋0.5歳 の位置におく
SCH = dict(
    b=dict(h=[110.6, 116.7, 122.6, 128.5, 134.0, 139.7, 146.0, 154.0, 161.1, 166.1, 168.6, 169.9, 170.8],
           w=[19.0, 21.4, 24.2, 27.6, 31.2, 35.2, 39.6, 45.3, 50.5, 55.0, 59.0, 60.5, 62.2]),
    g=dict(h=[109.6, 115.8, 121.8, 127.7, 134.1, 141.1, 147.8, 152.3, 155.0, 156.4, 157.1, 157.7, 158.0],
           w=[18.7, 21.0, 23.7, 26.9, 30.5, 35.0, 40.1, 44.4, 47.5, 49.6, 51.1, 52.0, 52.5]))
INF = dict(b=dict(h=grid(HB), w=grid(WB)), g=dict(h=grid(HG), w=grid(WG)))
for s in INF.values():
    for t in s.values():
        assert len(t) == len(MID) and all(len(r) == 7 and r == sorted(r) for r in t)
# 表9・表10：できる子の割合（%）。はじめの数字は、その月齢（n〜n+1か月未満）
MILE = [
    dict(id="neck", nm="首のすわり", m0=2, v=[5.6, 53.7, 93.5, 100.0]),
    dict(id="roll", nm="ねがえり", m0=2, v=[1.6, 20.7, 56.9, 89.7, 97.6, 100.0]),
    dict(id="sit", nm="ひとりすわり", m0=5, v=[3.2, 30.1, 65.9, 84.4, 91.7, 98.5, 99.3, 100.0]),
    dict(id="crawl", nm="はいはい", m0=5, v=[6.3, 19.5, 47.6, 67.4, 76.9, 91.0, 99.3, 99.0, 98.7, 100.0]),
    dict(id="pull", nm="つかまり立ち", m0=5, v=[2.4, 7.3, 31.7, 61.2, 81.3, 88.1, 96.3, 99.0, 98.7, 100.0]),
    dict(id="walk", nm="ひとり歩き", m0=8, v=[2.3, 6.0, 9.0, 30.9, 47.9, 55.3, 83.0, 88.4, 96.9, 95.1, 97.5, 97.8, 98.6, 100.0]),
    dict(id="word", nm="言葉（単語）を話す", m0=8, v=[3.9, 3.0, 10.4, 21.3, 36.5, 51.3, 61.7, 69.6, 80.6, 86.9, 91.1, 92.4, 93.2, 97.1, 98.7]),
]


def at_age(sex, key, yr):
    """その誕生日ちょうどの中央値（となりあう月齢のあいだを直線でつないで読む）"""
    m = yr * 12; t = INF[sex][key]
    for i in range(1, len(MID)):
        if m <= MID[i]:
            f = (m - MID[i - 1]) / (MID[i] - MID[i - 1]); return t[i - 1][3] + (t[i][3] - t[i - 1][3]) * f


# 1年でのびる量：0〜6歳は乳幼児の調査の中央値の差、6歳から先は学校の調査の「となりの年齢の平均」との差
SPEED = {}
for s in "bg":
    SPEED[s] = {}
    for k in "hw":
        a = [at_age(s, k, y) for y in range(7)]; sc = SCH[s][k]
        SPEED[s][k] = [round(a[i + 1] - a[i], 2) for i in range(6)] + [round(sc[i + 1] - sc[i], 2) for i in range(1, 12)]
assert len(SPEED["b"]["h"]) == 17
SLEEP = [dict(nm="1〜2歳", lo=11, hi=14), dict(nm="3〜5歳", lo=10, hi=13), dict(nm="小学生", lo=9, hi=12), dict(nm="中学・高校生", lo=8, hi=10)]

# ---------- 遊びの設定（このページで決めた値） ----------
ACTS = ["sleep", "eat", "play", "talk", "space", "care"]
K = dict(DAY=9, COST=dict(sleep=2, eat=2, play=3, talk=2, space=2, care=1, rest=3), LOOK=.5,
         TIRE=dict(sleep=7, eat=10, play=18, talk=10, space=5, care=8), REST=42, NIGHT=10, NIGHTB=3, E0=80, LOW=25, BABY=1.25)
NEED0 = [[3, 3, 1.3, 2, 1, 2.2], [2, 2, 3, 2.2, 2.2, 1.5], [1.2, 1.5, 2.6, 2.5, 2.5, 1.3], [1.5, 1.5, 1.6, 3, 3.3, 1]]   # 年ごろ×（ねむい・おなか・あそびたい・聞いて・自分で・おせわ）の出やすさ
NEEDN = dict(sleep="ねむい", eat="おなかがすいた", play="あそびたい", talk="そばにいて・聞いて", space="自分でやりたい", care="体のおせわをして")
BANDN = ["赤ちゃん", "よちよち〜4歳", "小学生", "中高生"]

STAGES = [
    dict(age=.1, lb="1か月", t="はじめまして。この子の名前は、{n}。"),
    dict(age=.375, lb="4か月", t="声をかけると、こっちを見るようになった。"),
    dict(age=.7, lb="8か月", t="気になるものへ、手がのびるようになった。"),
    dict(age=1.2, lb="1歳2か月", t="目の高さが、少し高くなった。"),
    dict(age=2.4, lb="2歳", t="「じぶんで！」が、ふえてきた。"),
    dict(age=4.1, lb="4歳", t="「どうして？」が、1日に何回も。"),
    dict(age=7.2, lb="7歳", t="小学生になって、かばんが大きく見える。"),
    dict(age=9.1, lb="9歳", t="友だちの名前が、よく出てくる。"),
    dict(age=11.5, lb="11歳", t="ひとりで行ける所が、ふえた。"),
    dict(age=13.3, lb="13歳", t="中学生。部屋のドアを、しめる日もある。"),
    dict(age=15.7, lb="15歳", t="これからのことを、考えはじめた。"),
    dict(age=17.2, lb="17歳", t="ならぶと、目の高さが近い。"),
]
# 思い出の題（場面12 × ねがい6）。{p} には、いっしょにした遊びの名前が入る
MEM = [
    ["うでの中で、すうっとねむった", "んく、んく。小さな音がつづいた", "{p}。目だけが、ゆっくり追いかけた", "話しかけると、じっと顔を見ていた", "自分の手を、ふしぎそうに見ていた", "おむつをかえたら、足がぴーんとのびた"],
    ["トントンのリズムで、まぶたが落ちた", "ミルクのあと、口のはしが笑っていた", "{p}で、はじめて声を出して笑った", "「あー」に「あー」と返して、おしゃべり", "ひとりごとを、ずっと言っていた", "着がえのあいだ、天井を見てごきげん"],
    ["ねむくて泣いて、泣きながらねむった", "おかゆが、ほっぺにもついた", "{p}に、何度も手をのばした", "だっこすると、服をぎゅっとにぎった", "とどきそうで、とどかない。その顔", "おしりがさっぱりして、また動きだした"],
    ["絵本のとちゅうで、ねむっていた", "手づかみで、ぜんぶ自分の口へ", "{p}で、ぱちぱち手をたたいた", "うでをのばして「だっこ」の合図", "しりもちをついて、また立った", "くつをはかせたら、すぐ玄関へ"],
    ["「ねない！」と言って、3分でねた", "「おかわり」が、はっきり言えた", "{p}を「もういっかい」と10回", "いやいやのあと、ひざに乗ってきた", "ボタンひとつに、15分かけた", "ぬれた服をぬいで、すっきりの顔"],
    ["「あしたも、あそぶ」と言って、ねむった", "おにぎりを、自分でにぎった", "{p}。日がくれるまで、つづいた", "「どうして空は青いの？」に、いっしょになやんだ", "くつを左右ぎゃくに、ひとりではいた", "すりむいたひざに、ばんそうこう"],
    ["ランドセルを置いたまま、ねむっていた", "きゅう食の話で、ごはんがさめた", "{p}に、夢中だった", "「あのね」が、なかなか終わらなかった", "ひとりで宿題。見ないふりをした", "とれたボタンを、いっしょにつけた"],
    ["本をひらいたまま、ねむっていた", "味見係から、たまご係になった", "{p}。教える側と教わる側が、入れかわった", "けんかの話を、半分だけしてくれた", "ひとりでバスに乗って、帰ってきた", "ころんだ話を聞きながら、手あてをした"],
    ["電気をけしたあと、少しだけ話をした", "ごはんをよそうのが、この子の係に", "{p}のことなら、とまらない", "「べつに」のあとに、本当の話があった", "友だちとの約束に、手をふって送った", "つんつるてんのズボンに、ふたりで笑った"],
    ["部活のかばんをまくらに、ねていた", "無言で3ばい、おかわり", "{p}の話だけは、早口だった", "ごはんのあとも、席を立たなかった", "しまったドアの前に、おにぎりを置いた", "まがったえりを、直させてくれた"],
    ["つくえで、うとうと。毛布をかけた", "夜食のうどん。湯気のむこうの横顔", "{p}で、ひさしぶりに大笑い", "「どう思う？」と、はじめて聞かれた", "自分で決めてきたことを、うなずいて聞いた", "雨の日、タオルをわたした"],
    ["休みの日、昼まで気持ちよさそうにねていた", "この子が作った、みそしるを飲んだ", "{p}。もう、かなわなかった", "夜のベランダで、これからの話をした", "地図を見る横顔を、だまって見ていた", "新しいシャツのたけを、いっしょに見た"],
]
MISS = dict(sleep="ねむくは、なかったみたい。", eat="おなかは、すいていないみたい。", play="いまは、あそぶ気分じゃないみたい。", talk="話したいことは、べつにあるみたい。", space="見守っていたけれど、まだこまった顔。", care="さっぱりしたけれど、ほかに何かありそう。")
# 見つめたときの言葉（年ごろ4 × ねがい6 × 顔・手・体）
LOOKS = [
    [["まぶたが重そう。ときどき、あくび", "手で、目や顔をこすっている", "手足の力が、ぬけてきた"],
     ["口をもぐもぐ、チュッチュッとしている", "手を、口へ持っていく", "顔を左右にむけて、何かをさがす"],
     ["目がきらきら。まわりを見ている", "手をぱたぱた動かしている", "足も、はずむように動く"],
     ["こっちを見て、口がへの字", "両手を、こっちへのばしている", "体ごと、こっちへ来たそう"],
     ["しずかな顔で、手を見つめている", "手を、顔の前でゆっくり動かす", "ごきげん。泣いていない"],
     ["まゆをよせて、泣きそう", "手は、ぎゅっとにぎったまま", "足をばたばた。おしりをもぞもぞ"]],
    [["目がとろん。あくびが出た", "目をごしごし、こすっている", "頭が、こっくり、こっくり"],
     ["口をあけて、だいどころのほうを見る", "おなかを、ぽんぽんさわる", "うろうろして、落ち着かない"],
     ["目がきらきら。にこにこ", "両手をぶんぶん、ふっている", "ぴょんぴょん、はねている"],
     ["目に、なみだが少し", "こっちへ、手をのばしている", "はなれたがらない"],
     ["口をとがらせて、しんけん", "指先で、何かをやろうとしている", "体は、むこうを向いている"],
     ["もじもじして、こまった顔", "ズボンを、ぎゅっと引っぱる", "ひざとひざを、くっつけている"]],
    [["まばたきが、ゆっくり", "目をこすっている", "立ったまま、ゆらゆら"],
     ["くんくん、においをかいでいる", "おなかに手を当てている", "だいどころを、ちらちら見る"],
     ["口もとが、もう笑っている", "手が、うずうず動く", "足が、はずんでいる"],
     ["下を見て、ときどきこっちを見る", "指を、くるくるからませている", "そばに来て、はなれない"],
     ["じっと、手もとを見ている", "指先が、いそがしい", "せなかを、こっちに向けている"],
     ["いたいのを、がまんした顔", "ひざを、手でおさえている", "片足に、力を入れていない"]],
    [["目の下に、うっすらくま", "目を、手のこうでこすった", "かべに、もたれそう"],
     ["れいぞうこのほうを、見ている", "おなかを、そっとおさえた", "ぐう、と音がした"],
     ["目が、ちょっといたずらっぽい", "指で、リズムを取っている", "つま先が、動いている"],
     ["何か言いかけて、やめた", "首のうしろを、さわっている", "用もないのに、部屋を出ていかない"],
     ["まっすぐ、手もとを見ている", "手は、止まらない", "せなかが「いまは大丈夫」と言っている"],
     ["かがみを、ちらっと見た", "えりもとを、何度もいじる", "服のサイズが、合っていないみたい"]],
]
QUIRK = [dict(id="ear", t="耳たぶを、そっとさわっている", s="耳をさわる"), dict(id="hair", t="前がみを、指でいじっている", s="前がみをさわる"), dict(id="cheek", t="ほっぺに、手を当てている", s="ほっぺに手を当てる")]
ACTL = [   # 年ごろごとのボタンの名前
    dict(sleep="ねかしつける", eat="ミルク", play="あそぶ", talk="だっこで話す", space="見守る", care="おむつがえ"),
    dict(sleep="ねかしつける", eat="ごはん", play="あそぶ", talk="話を聞く", space="見守る", care="おせわする"),
    dict(sleep="早めにねる", eat="ごはん", play="あそぶ", talk="話を聞く", space="見守る", care="手あて・したく"),
    dict(sleep="ゆっくりねる", eat="ごはん", play="あそぶ", talk="話を聞く", space="見守る", care="したくを手伝う"),
]
LIKES = [
    dict(id="ball", nm="体を動かすこと", l=["ころころボール", "ボールなげ", "ボールけり", "バスケット"]),
    dict(id="draw", nm="絵をかくこと", l=["色のカード", "おえかき", "絵の具", "スケッチ"]),
    dict(id="build", nm="物を作ること", l=["やわらかつみ木", "つみ木", "工作", "もけい作り"]),
    dict(id="nature", nm="生きもの", l=["葉っぱのかげ", "ちょうちょ見つけ", "虫さがし", "生きものの観察"]),
    dict(id="music", nm="音楽", l=["ガラガラ", "たいこ", "けんばん", "ギター"]),
    dict(id="book", nm="物語", l=["布の絵本", "絵本", "ぼうけんの本", "本の話"]),
    dict(id="cook", nm="料理", l=["おさじトントン", "おままごと", "おにぎり作り", "ばんごはん作り"]),
    dict(id="star", nm="星と空", l=["モビール", "お月さま見つけ", "星さがし", "天体望遠鏡"]),
]
TRAITS = ["act", "cau", "soc", "sen", "foc"]
TRN = ["まず体が動く", "よく見てから動く", "人が好き", "小さなことに気づく", "じっくり取り組む"]
# その子らしさ（いちばん強い気質5 × いちばん多く受け止めたねがい6）。どれも「よしあし」ではない
WAYS = [
    ["思いきり動いて、思いきり休む。その切りかえが、この子の元気のもと。", "動いたあとは、よく食べる。食卓で、いちばんいい顔をする。", "思いついたら、もう走っている。まわりも、つられて走りだす。", "まず動いて、あとから気持ちを言葉にする。だから、話がいつもおもしろい。", "やってみて、転んで、自分で立つ。その回数が、この子の自信。", "いつもどろんこ。でも、だれかが転ぶと、まっさきに手を出す。"],
    ["あわてない。ひと晩ねてから決める、という考え方を持っている。", "知らない味は、ひと口だけ。それから、ゆっくり好きになる。", "はじめは見ているだけ。でも、入ると決めたら、だれより長く遊ぶ。", "すぐには答えない。考えてから出てくるひと言が、深い。", "自分のペースで、たしかめながら進む。その足あとは、しっかりしている。", "持ち物も気持ちも、ていねいにととのえてから出かける。"],
    ["家に帰ると、ことんとねむる。安心できる場所を、知っている。", "「いっしょに食べよう」と、だれかをよぶのがうまい。", "この子のいる所に、いつのまにか人が集まって、遊びが始まる。", "人の話を、うなずきながら聞く。自分がしてもらったように。", "人が好き。でも、ひとりの時間も大切にできる。", "こまっている人を見ると、だまって、となりにすわる。"],
    ["音や光に気づきやすい。だから、しずかな時間の作り方もうまい。", "だしのちがいに気づく。食べ物の話をさせたら、止まらない。", "だれも見ていない小さな楽しみを、見つけてくる。", "人の気持ちの、小さなゆれに気づく。それを、やさしい言葉にできる。", "自分の「すき」と「にがて」を、よく知っている。", "手ざわりや着ごこちに、こだわりがある。人にも、そっと気をくばる。"],
    ["夢中になる日と、ぐっすりねる日。どちらも本気。", "同じ料理を何度も作って、少しずつおいしくする。", "ひとつの遊びを、どこまでも深くほっていく。", "ぽつぽつ話す。でも、好きなことの話は、夜までつづく。", "だれも見ていなくても、つづける。それが、この子の力。", "道具を大事にする。直して、また使う。"],
]
NAMES = ["はる", "そら", "ひなた", "あおい", "みお", "りく", "つむぎ", "なぎ", "いと", "ゆう", "かえで", "れん", "すず", "こはる", "あき", "ひかり", "みなと", "さく"]
DATA = dict(K=K, stages=STAGES, mem=MEM, miss=MISS, looks=LOOKS, quirk=QUIRK, actl=ACTL, likes=LIKES, trn=TRN, ways=WAYS, names=NAMES, need0=NEED0, needn=NEEDN, bandn=BANDN,
            mid=MID, inf=INF, sch=SCH, mile=MILE, speed=SPEED, slp=SLEEP)
assert all(len(m) == 6 for m in MEM) and len(MEM) == len(STAGES) == 12


def tbl(head, rows, w=460):
    return (f'<div class="tbl-scroll"><table style="min-width:{w}px"><thead><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")


def med(s, k, y): return at_age(s, k, y)


sp = lambda s, i: f"+{SPEED[s]['h'][i]:.1f}cm"
B0, B1 = med("b", "h", 0), med("b", "h", 1)
G0, G1 = med("g", "h", 0), med("g", "h", 1)
PEAK_B = max(range(6, 17), key=lambda i: SPEED["b"]["h"][i]); PEAK_G = max(range(6, 17), key=lambda i: SPEED["g"]["h"][i])
assert (PEAK_B, PEAK_G) == (11, 9)
WX = med("b", "w", 1) / med("b", "w", 0)
SPEED_T = tbl(["1年間", "男子", "女子"], [[f"{i}歳 → {i + 1}歳", sp("b", i), sp("g", i)] for i in (0, 1, 2, 5, 7, 9, 11, 13, 16)], 320)


def rng_txt(m):
    """100人のうち90人をこえた、はじめの月齢のはんい"""
    i = next(i for i, v in enumerate(m["v"]) if v >= 90); a = m["m0"] + i
    f = lambda n: f"{n}か月" if n < 12 else (f"1歳{n - 12}か月" if n > 12 else "1歳0か月")
    return f"{f(a)}ごろ（{m['v'][i]}%）"


def half_txt(m):
    i = next(i for i, v in enumerate(m["v"]) if v >= 50); a = m["m0"] + i
    f = lambda n: f"{n}か月" if n < 12 else (f"1歳{n - 12}か月" if n > 12 else "1歳0か月")
    return f"{f(a)}ごろ（{m['v'][i]}%）"


MILE_T = tbl(["できるようになること", "半分をこえる", "9割をこえる"], [[m["nm"], half_txt(m), rng_txt(m)] for m in MILE], 440)
SLP_T = tbl(["年ごろ", "ねむりの時間のめやす（1日）"], [[s["nm"], f"{s['lo']}〜{s['hi']}時間"] for s in SLEEP], 320)

FAQ = [
    ("どんなゲームですか？",
     "生まれて1か月から18歳まで、12の「ある1日」を見守る子育てゲームです。表情と仕草から、その子のしてほしいことに気づき、時間と体力をやりくりして関わり方をえらびます。1回は10分ほど。とちゅうでやめても、つづきから遊べます（同じ端末のブラウザの中だけに記録します）。"),
    ("点数やランキングはありますか？",
     "ありません。親にも子にも、点数はつけません。最後は、その子らしさを表す言葉と、遊んだ場面を描き直した12まいのアルバムで終わります。"),
    ("家族の形で、有利・不利はありますか？",
     "ありません。ひとり親、共働き、祖父母といっしょ、お父さんふたり・お母さんふたりなど、おとなは6人から自由に3人までえらべます。体力や時間の条件は、どの形でも同じです。ひとりで育てる場合は、休むときに近所の友だちが助けてくれます。"),
    ("同じように育てても、同じ子になりますか？",
     "なりません。子どもには、生まれつきの気質（動きやすさ、慎重さ、人なつこさ、感じやすさ、集中のしかた）が、毎回ちがう強さで決まります。同じ関わり方でも、サインの出方と、最後の「その子らしさ」が変わります。気質の5つの分け方は、このページの設定です。"),
    ("赤ちゃんは、いつ歩きはじめますか？",
     f"こども家庭庁の令和5年の調査では、ひとりで歩ける子は、11〜12か月未満で{MILE[5]['v'][3]}%、1歳0〜1か月未満で{MILE[5]['v'][4]}%、1歳4〜5か月未満で{MILE[5]['v'][8]}%でした。はばが広く、個人差が大きいことが分かります。気になることがあるときは、健診のときや、お住まいの市区町村の窓口で相談できます。"),
    ("子どもの身長がいちばんのびるのは、いつですか？",
     f"生まれてからの1年です。令和5年の調査の中央値で見ると、男子はおよそ{B1 - B0:.0f}cm、女子はおよそ{G1 - G0:.0f}cmのびます。そのあとはゆっくりになり、小学生の終わりごろに、もう一度はやくなります。"),
    ("子育てで困ったときは、どこに相談できますか？",
     "お住まいの市区町村の、子育てや母子保健の窓口に相談できます。こども家庭庁は、こどもの福祉に関するいろいろな相談を受ける「児童相談所相談専用ダイヤル」（0120-189-783・無料）も案内しています。体のぐあいが心配なときは、医療機関へ。"),
]
REL = [("kosodate-hiyou", "💰", "子育て費用 総額シミュレーター"), ("hito-tanjou", "🤰", "人のたんじょうシミュレーター"), ("shinchou", "📏", "子どもの身長予測シミュレーター"),
       ("juui-san", "🐶", "獣医師シミュレーター"), ("gakkou-tsukuru", "🏫", "自分だけの学校を作るシミュレーター"), ("seimei-suimin", "🌙", "一生で寝てる時間シミュレーター")]


def speed_svg():
    W, HH, X0, Y0 = 640, 300, 46, 250; bw = 34; g = []
    for v in (0, 5, 10, 15, 20, 25):
        y = Y0 - v * 8.2; g.append(f'<line x1="{X0}" y1="{y:.0f}" x2="630" y2="{y:.0f}" stroke="#e6d6bb"/><text x="{X0 - 7}" y="{y + 4:.0f}" text-anchor="end" font-size="12" fill="#7a5f45">{v}</text>')
    for i in range(17):
        for s, c, d in (("b", "#2c6e8f", 0), ("g", "#c65f3f", 14)):
            v = max(0, SPEED[s]["h"][i]); x = X0 + 6 + i * bw + d; g.append(f'<rect x="{x}" y="{Y0 - v * 8.2:.1f}" width="13" height="{max(1, v * 8.2):.1f}" rx="2" fill="{c}"/>')
        g.append(f'<text x="{X0 + 19 + i * bw}" y="{Y0 + 17}" text-anchor="middle" font-size="12" fill="#7a5f45">{i}</text>')
    return (f'<figure style="margin:14px 0"><svg viewBox="0 0 {W} {HH}" role="img" aria-label="1年でのびる身長の棒グラフ。0歳がいちばん大きく、男子は11歳、女子は9歳のころに、もう一度小さな山がある" style="width:100%;height:auto;background:#fffaf0;border:1px solid #ecdcc0;border-radius:12px">'
            f'<text x="10" y="20" font-size="13" font-weight="700" fill="#4a3424">1年でのびる身長（cm）</text><rect x="470" y="10" width="12" height="12" fill="#2c6e8f"/><text x="487" y="21" font-size="13" fill="#4a3424">男子</text><rect x="540" y="10" width="12" height="12" fill="#c65f3f"/><text x="557" y="21" font-size="13" fill="#4a3424">女子</text>'
            + "".join(g) + f'<text x="{W / 2}" y="{HH - 10}" text-anchor="middle" font-size="12.5" fill="#4a3424">はじまりの年齢（0＝生まれてから1歳まで）</text></svg><figcaption style="font-size:13px;color:#6b5a48">調査の数字から、このページで計算。6歳からは「となりの年齢の平均」との差で、1人の子を追いかけた数字ではありません。</figcaption></figure>')


ARTICLE = f"""
<h2>答え：子育ての芯は「よく見て、気づいて、少し休む」</h2>
<p>このゲームは、点を取るゲームではありません。大切なのは、次の3つです。</p>
<ul>
<li><b>見る</b>：顔・手・体のサインから、いま何をしてほしいかに気づく。</li>
<li><b>わける</b>：1日の時間と、自分の体力を、どこに使うか決める。</li>
<li><b>休む</b>：おとなもつかれます。だれかにたのんで休むのも、大事な関わりです。</li>
</ul>
<p>正解は1つではありません。生まれつきの気質も、すきなことも、毎回ちがいます。だから、毎回ちがう子が、ちがう大人になって家を出ていきます。</p>

<h2>あそび方</h2>
<ol>
<li>いっしょにくらす人をえらんで、「この子に会う」をおします。</li>
<li>光る輪（顔・手・体）をタップすると、近くでよく見られます。見るのにも、少し時間がかかります。</li>
<li>「ねかしつける・ごはん・あそぶ・話す・見守る・おせわ」から、1つえらびます。ちがっていても大丈夫。サインが、少しはっきりします。</li>
<li>体力がへると、サインに気づきにくくなります。早めに「休む」をえらびましょう。</li>
<li>1日が終わるたびに、思い出が1まいのこります。12まいそろうと、18歳の春です。</li>
</ol>
<h3>もっと楽しむコツ</h3>
<ul>
<li>どの子にも、<b>くせ</b>が1つあります。ねむいときに耳をさわる、など。小さいうちに気づくと、大きくなっても手がかりになります。</li>
<li>「あそぶ」は、いろいろためすのがおすすめ。<b>目がかがやいた遊び</b>が、その子のすきなことです。</li>
<li>見つけたサインは「サイン帳」に残ります。赤ちゃんから中高生まで、ぜんぶで24。なれたら「かすか」にもちょうせん。</li>
</ul>

<h2>実験①：身長がのびる速さは、年齢で変わる</h2>
<p>「成長の実験」では、年齢を動かすと、1年前の姿とならんで、のびた分が見えます。生まれてからの1年で、男子はおよそ<b>{B0:.1f}cmから{B1:.1f}cm</b>へ。体重は<b>約{WX:.1f}倍</b>になります。</p>
{speed_svg()}
{SPEED_T}
<p>グラフには山が2つあります。1つ目は赤ちゃんのとき。2つ目は、女子が9〜11歳ごろ、男子が11〜13歳ごろです。2つ目の山が来る時期は、人によってちがいます。平均より早い・おそいだけで、よしあしは決まりません。</p>
<p>ゲームの中の身長も、この調査の数字です。部屋の<b>柱のきず</b>は、その子の身長と同じ高さにつきます。</p>

<h2>実験②：「できる時期」には、はばがある</h2>
<p>「首がすわる」「歩く」などは、ある日いっせいにできるようになるのではありません。令和5年の調査で、その月ごろの子のうち、何%ができたかを表にしました。「3か月ごろ」は、3か月から4か月になる前までの子です。</p>
{MILE_T}
<p>ひとり歩きは、9〜10か月未満で{MILE[5]['v'][1]}%、1歳4〜5か月未満で{MILE[5]['v'][8]}%。早い子とゆっくりな子で、半年よりも長い差があります。<b>個人差は、とても大きいのです。</b>この表は、発達を調べたり、診断したりするためのものではありません。</p>

<h2>実験③：ねむりの時間も、年齢で変わる</h2>
{SLP_T}
<p>厚生労働省の「健康づくりのための睡眠ガイド2023」が紹介している、米国睡眠医学会のめやすです。ガイドは、小学生は9〜12時間、中学・高校生は8〜10時間を参考に、ねむる時間を確保することをすすめています。ねむる時間は、起きる時刻から逆に数えると決めやすくなります。</p>

<h2>このゲームで決めた「設定」</h2>
{tbl(["設定", "このページで決めた値"], [["1日の時間", f"{K['DAY']}（あそぶ3・休む3・おせわ1・ほかは2）"], ["体力", f"あそぶ−{K['TIRE']['play']}、ごはん−{K['TIRE']['eat']}、見守る−{K['TIRE']['space']} など。休むと＋{K['REST']}"], ["赤ちゃんの時期", f"体力のへり方が{K['BABY']}倍。夜の回復も少なめ"], ["気質", "5つの強さを、毎回ちがう数で決める"], ["すきなこと", "8つのうち、とくに好きなものが2つ"], ["できるようになる月", "調査の割合に合わせて、毎回ちがう月に決める"]], 440)}
<p>本物の子育ては、もっとゆっくりで、もっとふくざつです。泣いている理由が、最後まで分からない日もあります。それは、だれかのせいではありません。</p>

<h2>困ったときは、ひとりでかかえない</h2>
<p>このページは、育児や医療の助言をするものではありません。気になることがあるときは、次のような所で相談できます。</p>
<ul>
<li><b>健診</b>：1歳6か月児と3歳児の健康診査は、母子保健法で市町村が行うと決められています。ほかの時期の健診は、お住まいの市区町村の案内で確かめてください。</li>
<li><b>市区町村の窓口</b>：子育てや母子保健の相談ができます。</li>
<li><b>児童相談所相談専用ダイヤル</b>：0120-189-783（無料）。こどもの福祉に関する、いろいろな相談を受け付けています。</li>
<li><b>24時間子供SOSダイヤル</b>：0120-0-78310。子ども本人も、保護者も相談できます（24時間・年中無休）。</li>
</ul>

<h2>お金と、生まれるまでのこと</h2>
<p>子育てにかかるお金は<a href="../kosodate-hiyou/">子育て費用 総額シミュレーター</a>、おなかの中で育つようすは<a href="../hito-tanjou/">人のたんじょうシミュレーター</a>で見られます。このページは、生まれてから家を出るまでを受け持ちます。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    f"こども家庭庁「令和5年 乳幼児身体発育調査 調査結果の概要」（令和6年12月公表。表1・表2＝体重と身長、表9＝運動機能、表10＝言語機能）　{a('https://www.cfa.go.jp/policies/boshihoken/r5-nyuuyoujityousa')}",
    f"文部科学省「令和6年度 学校保健統計（確定値）」（5〜17歳の身長・体重の平均値）　{a('https://www.mext.go.jp/content/20250213-mxt_chousa01-000040132_1.pdf')}",
    f"厚生労働省「健康づくりのための睡眠ガイド2023」（こどもの睡眠時間の目安）　{a('https://www.mhlw.go.jp/content/001305530.pdf')}",
    f"こども家庭庁「児童相談所虐待対応ダイヤル『189』について」（相談専用ダイヤル・その他の相談窓口）　{a('https://www.cfa.go.jp/policies/jidougyakutai/gyakutai-taiou-dial')}",
    f"母子保健法 第12条（1歳6か月児・3歳児の健康診査）　{a('https://laws.e-gov.go.jp/law/340AC0000000141')}",
]

STAGE = r"""
<style>
.panel h2.kg-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.kg-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fff4e6;border:1.5px solid #ffc078;border-radius:12px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.kg-req b{color:#c2410c;font-size:12.5px;white-space:nowrap}
.kg-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
.kg-note{font-size:13.5px;color:var(--ink);background:#f7f1e6;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7}
.kg-mode,.kg-seg{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:0 0 10px}
.kg-mode button,.kg-seg button,.kg-sn button{border:1.5px solid var(--line);background:#fff;border-radius:12px;padding:8px 6px;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:44px;line-height:1.3}
.kg-mode button.on{background:#7a4f2e;border-color:#7a4f2e;color:#fff}
.kg-seg button.on{background:#fff1dc;border-color:#d98a3f;color:#8a4a12}.kg-seg.t3{grid-template-columns:repeat(3,1fr)}.kg-seg.t4{grid-template-columns:repeat(4,1fr)}.kg-seg.t4 button{font-size:12.5px;padding:6px 2px}
#kgWrap{position:relative;border-radius:16px;overflow:hidden;border:1px solid #b9966c;background:#e6d3ab;scroll-margin-top:70px}
#kgMain{display:block;width:100%;aspect-ratio:16/9;cursor:pointer;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;touch-action:manipulation}
#labCv{display:block;width:100%;height:470px;border-radius:14px;border:1px solid #dcc7a3}
.kg-msg{font-size:14.5px;line-height:1.6;margin:9px 0;padding:8px 13px;border-radius:12px;background:#f8f1e4;border-left:5px solid #cda874;min-height:64px;display:flow-root}
.kg-msg small{font-size:13px;color:#7a5230;font-weight:700}.kg-msg.ok{background:#fff3da;border-color:#e6a23a}.kg-msg.day{background:#eef3ea;border-color:#7fa06a}.kg-msg.warn{background:#fbe9e0;border-color:#cf6a42}
.kg-big{display:block;width:100%;border:0;border-radius:16px;background:linear-gradient(#e8894f,#cd6630);color:#fff;font:inherit;font-weight:800;font-size:19px;min-height:60px;padding:10px;cursor:pointer;box-shadow:0 5px 0 #97431a,0 10px 18px rgba(120,60,20,.22);touch-action:manipulation;margin:0 0 14px}
.kg-big:active{transform:translateY(4px);box-shadow:0 1px 0 #97431a}.kg-big.kg-save{background:linear-gradient(#6f9079,#527260);box-shadow:0 5px 0 #37503f;font-size:16px;min-height:52px;margin-top:18px}
.kg-res{display:block;width:100%;margin:0 0 12px;border:1.5px solid #d98a3f;background:#fff8ec;border-radius:14px;min-height:48px;font:inherit;font-weight:800;font-size:15px;color:#8a4a12;cursor:pointer}
.kg-lb{font-size:13.5px;font-weight:800;margin:14px 0 6px;color:var(--ink)}.kg-lb small{font-weight:600;color:var(--ink-2);font-size:12.5px}
.kg-fam{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:7px}
.kg-fam button{border:2px solid #e4d5bb;background:#fff;border-radius:14px;padding:4px 2px 6px;cursor:pointer;font:inherit;touch-action:manipulation;opacity:.72}
.kg-fam button.on{border-color:#d9762f;background:#fff1dc;opacity:1;box-shadow:0 3px 0 #d9a15f}
.kg-fam canvas{display:block;width:66px;max-width:92%;margin:0 auto 3px;border-radius:50%}.kg-fam span{display:block;font-size:12px;font-weight:800;color:var(--ink);line-height:1.3;white-space:nowrap}
.kg-name{width:100%;box-sizing:border-box;border:1.5px solid #dcc7a3;border-radius:12px;font:inherit;font-size:16px;padding:10px 13px;background:#fffdf7;color:var(--ink)}
.kg-look{display:grid;grid-template-columns:auto 1fr 1fr 1fr;gap:7px;align-items:center;margin:0 0 8px}.kg-look span{font-size:13px;font-weight:800;color:#7a5230;padding-right:3px}
.kg-look button{border:1.5px solid #dcb673;background:#fffaf0;border-radius:22px;min-height:44px;font:inherit;font-size:15px;font-weight:800;color:#7a4a18;cursor:pointer;touch-action:manipulation}.kg-look button:disabled{opacity:.4;cursor:default}
.kg-act{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}
.kg-act button{border:1.5px solid #dcc3a0;border-bottom-width:4px;background:#fff;border-radius:14px;min-height:80px;padding:6px 1px 5px;font:inherit;cursor:pointer;color:#5a3a22;touch-action:manipulation;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px}
.kg-act button:active,.kg-opt button:active{transform:translateY(3px);border-bottom-width:1.5px}.kg-act svg,.kg-rest svg{width:26px;height:26px;fill:none;stroke:#c4672f;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.kg-act b{font-size:13px;line-height:1.35;white-space:nowrap;letter-spacing:-.02em}.kg-act small{font-size:11px;color:#7d6a56;font-weight:700;line-height:1.35}.kg-act button:disabled{opacity:.45;cursor:default}.kg-act button.hint{background:#fff1d2;border-color:#e6a23a}
.kg-rest{width:100%;margin-top:8px;border:1.5px solid #a9bfa5;border-bottom-width:4px;background:#f3f8ef;border-radius:14px;min-height:52px;font:inherit;color:#3f5a3c;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:9px;touch-action:manipulation;font-weight:800;font-size:14px;padding:4px 8px}
.kg-rest svg{stroke:#5f8757}.kg-rest b{font-size:16px;white-space:nowrap}.kg-rest small{font-size:12px;font-weight:700;text-align:left;line-height:1.45}.kg-rest:disabled{opacity:.45}.kg-rest.need{background:#5f8757;color:#fff;animation:kgP 1s infinite alternate}.kg-rest.need svg{stroke:#fff}
@keyframes kgP{to{box-shadow:0 0 0 5px rgba(95,135,87,.28)}}
.kg-opt{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}.kg-opt button{border:1.5px solid #dcc3a0;border-bottom-width:4px;background:#fffaf0;border-radius:14px;padding:6px 2px;font:inherit;cursor:pointer;color:#5a3a22;min-height:128px;touch-action:manipulation}
.kg-opt canvas{display:block;width:78px;margin:0 auto}.kg-opt b{display:block;font-size:13px;line-height:1.35}.kg-opt i{font-style:normal;font-size:11.5px;font-weight:800;color:#c4482f}.kg-opt i.d{color:#8a7763}
.kg-bye{display:grid;gap:9px}.kg-bye button{border:1.5px solid #dcb673;border-bottom-width:4px;border-radius:14px;background:#fffaf0;min-height:56px;font:inherit;font-weight:800;font-size:17px;color:#6b3f1c;cursor:pointer;touch-action:manipulation}
.kg-let{background:repeating-linear-gradient(#fffdf4 0 31px,#eadfc6 31px 32px);background-position:0 6px;border:1px solid #e2d3b3;border-radius:6px 16px 16px 6px;border-left:8px solid #c98a5a;padding:10px 16px 12px;margin:0 0 6px}
.kg-let p{margin:0;font-size:15px;line-height:32px;color:#4a3424}.kg-let .kg-from{font-weight:800;color:#b0603a}.kg-let .kg-sig{text-align:right}
.kg-h3{font-size:16px;margin:20px 0 8px}.kg-per{margin:0!important;padding:0 0 0 20px!important}.kg-per li{font-size:14.5px;line-height:1.75;margin:0 0 7px}
.kg-alb{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}.kg-alb button{border:0;background:#fffdf7;padding:5px 5px 8px;box-shadow:0 3px 9px rgba(80,50,20,.22);cursor:pointer;font:inherit;text-align:left;border-radius:2px;color:#4a3424}
.kg-alb button:nth-child(odd){transform:rotate(-.8deg)}.kg-alb button:nth-child(3n){transform:rotate(1deg)}.kg-alb canvas{display:block;width:100%}.kg-alb span{display:block;font-size:12px;line-height:1.45;margin-top:5px}.kg-alb b{display:block;color:#b0603a}
.kg-alt{font-size:13.5px;line-height:1.8;background:#eef3ea;border-radius:12px;padding:10px 13px;margin:0}
.kg-book{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}.kg-book>div{background:#f8f1e4;border-radius:12px;padding:9px}.kg-book h3{margin:0 0 6px!important;font-size:13.5px!important}
.kg-book span{display:block;font-size:12px;border-radius:8px;padding:4px 8px;margin:4px 0;background:#ece1cc;color:#8a7763;line-height:1.45}.kg-book span.got{background:#fff3da;color:#6b4522}.kg-book span b{display:block}
.kg-kids{font-size:13.5px;line-height:1.7}.kg-kids p{margin:12px 0 4px;font-weight:700}.kg-kids ul{margin:0!important;padding-left:20px!important}
.kg-sn{display:flex;gap:10px;align-items:center;margin:12px 0 0}.kg-sn button{padding:8px 14px;white-space:nowrap}.kg-sn small{font-size:12.5px;color:var(--ink-2);line-height:1.5}
.kg-sl label{display:flex;justify-content:space-between;font-weight:800;font-size:14.5px;margin:12px 0 2px}.kg-sl b{color:#b0522a;font-size:18px}.kg-sl input{width:100%;min-height:40px;accent-color:#cd6630;margin:0}
.article .seo-refs li{overflow-wrap:anywhere}.article .tbl-scroll{overflow-x:auto}.article h3{font-size:16px;margin:18px 0 6px}
[hidden]{display:none!important}
@media (max-width:640px){#kgMain{aspect-ratio:1/1}.kg-fam{grid-template-columns:repeat(3,minmax(0,1fr))}.kg-alb{grid-template-columns:1fr 1fr}.kg-book{grid-template-columns:1fr 1fr}}
@media (min-width:761px){.kg-act{grid-template-columns:repeat(6,minmax(0,1fr))}.kg-bye{grid-template-columns:repeat(3,1fr)}}
@media (prefers-reduced-motion:reduce){.kg-rest.need{animation:none}}
</style>
"""

BODY = r"""
  <section class="panel" id="kgPanel">
    <div class="kg-mode" role="group" aria-label="モードをえらぶ">
      <button type="button" id="mGame" class="on" aria-pressed="true">育てる</button>
      <button type="button" id="mLab" aria-pressed="false">成長の実験</button>
    </div>
    <div id="boxGame">
      <div id="kgWrap"><canvas id="kgMain" role="img" aria-label="子育ての場面の絵。はじめは、おとなと子どもが手をつないで歩き、子どもがだんだん大きくなっていきます"></canvas></div>
      <p class="kg-msg" id="kgMsg" aria-live="polite">この子は、いま、なにを伝えたい？ <b>顔と手足</b>を見て、18年を見守ろう。</p>
      <div id="kgStart">
        <button type="button" class="kg-big" id="kgGo">この子に会う</button>
        <button type="button" class="kg-res" id="kgResume" hidden></button>
        <p class="kg-lb">いっしょにくらす人　<small>1〜3人・だれでも、どの組み合わせでも</small></p>
        <div class="kg-fam" id="kgFam"></div>
        <p class="kg-lb">おとなの毎日</p>
        <div class="kg-seg"><button type="button" data-work="0">だれかが家にいる</button><button type="button" data-work="1">みんな外ではたらく</button></div>
        <p class="kg-lb">サインの見えやすさ</p>
        <div class="kg-seg t3"><button type="button" data-lv="0">はっきり</button><button type="button" data-lv="1">ふつう</button><button type="button" data-lv="2">かすか</button></div>
        <label class="kg-lb" for="kgName" style="display:block">子どもの名前　<small>からっぽなら、おまかせ（6文字まで）</small></label>
        <input class="kg-name" id="kgName" type="text" maxlength="6" autocomplete="off" placeholder="おまかせ">
      </div>
      <div id="kgCtl" hidden></div>
      <div id="kgEnd" hidden></div>
      <div class="kg-sn"><button type="button" id="kgSnd" aria-pressed="false">🔇 音なし</button><small>音を入れると、年齢で高さが変わる声が聞けます</small></div>
      <div id="kgBooks">
        <h2 class="kg-h">サイン帳（<span id="kgBookN"></span>）</h2>
        <div class="kg-book" id="kgBook"></div>
        <div class="kg-kids" id="kgKids"></div>
      </div>
    </div>
    <div id="boxLab" hidden>
      <div class="kg-seg t3"><button type="button" data-lab="grow">のびる速さ</button><button type="button" data-lab="mile">できる時期</button><button type="button" data-lab="slp">ねむり</button></div>
      <canvas id="labCv" role="img" aria-label="公的な調査の数字を使ったグラフと、その年齢の子どもの絵"></canvas>
      <p class="kg-note" id="labOut" aria-live="polite"></p>
      <div id="lgGrow">
        <div class="kg-sl"><label for="lbAge"><span>年齢</span><b id="lbAgeV"></b></label><input type="range" id="lbAge" min="0" max="17.4" step="0.1" value="1"></div>
        <div class="kg-seg t3"><button type="button" data-key="h">身長</button><button type="button" data-key="v">1年でのびた量</button><button type="button" data-key="w">体重</button></div>
        <div class="kg-seg"><button type="button" data-sex="b">男子の数字</button><button type="button" data-sex="g">女子の数字</button></div>
        <button type="button" class="kg-big" id="lbPlay">0歳から動かす</button>
        <p class="kg-note">うすい帯は、0〜6歳の3〜97パーセンタイル（100人のうち、まん中の94人が入るはば）。5歳から先は、学校の調査の平均です。</p>
      </div>
      <div id="lgMile" hidden>
        <div class="kg-sl"><label for="lbMo"><span>生まれてからの月</span><b id="lbMoV"></b></label><input type="range" id="lbMo" min="2" max="21" step="0.5" value="12"></div>
        <p class="kg-note">個人差が、とても大きいものです。発達の検査や診断には使えません。気になるときは、健診のときや市区町村の窓口へ。</p>
      </div>
      <div id="lgSlp" hidden>
        <div class="kg-seg t4"><button type="button" data-band="0">1〜2歳</button><button type="button" data-band="1">3〜5歳</button><button type="button" data-band="2">小学生</button><button type="button" data-band="3">中高生</button></div>
        <div class="kg-sl"><label for="lbWk"><span>起きる時刻</span><b id="lbWkV"></b></label><input type="range" id="lbWk" min="5" max="8" step="0.25" value="6.5"></div>
      </div>
    </div>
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
  const $ = id => document.getElementById(id), D = __DATA__, K = D.K, TAU = Math.PI * 2;
  const RM = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, ss = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const ip = (X, Y, v) => { if (v <= X[0]) return Y[0]; for (let i = 1; i < X.length; i++) if (v <= X[i]) return lerp(Y[i - 1], Y[i], (v - X[i - 1]) / (X[i] - X[i - 1])); return Y[Y.length - 1]; };
  const FONT = '"Hiragino Maru Gothic ProN","BIZ UDPGothic","Yu Gothic UI","Noto Sans JP",sans-serif';
  const NEEDS = ['sleep', 'eat', 'play', 'talk', 'space', 'care'];
  // =====================================================================
  // 1) 体の大きさ：調査の身長（cm）と、年齢ごとの体のわりあい（わりあいは、このページのめやす）
  // =====================================================================
  const P50 = (sex, key) => { const X = D.mid.map(m => m / 12), Y = D.inf[sex][key].map(r => r[3]); D.sch[sex][key].forEach((v, i) => { if (i >= 1) { X.push(5.5 + i); Y.push(v); } }); return [X, Y]; };
  const CUR = {}; for (const s of 'bg') { CUR[s] = { h: P50(s, 'h'), w: P50(s, 'w') }; }
  const med = (sex, key, age) => ip(CUR[sex][key][0], CUR[sex][key][1], age);
  // z=0 がまん中。0〜6歳は調査の10〜90パーセンタイルのはば、そのあとは設定（1段で3.8%）
  function heightOf(sex, age, z) { const m = med(sex, 'h', age), X = D.mid.map(v => v / 12), I = D.inf[sex].h; const sp = age <= 6.25 ? (ip(X, I.map(r => r[5]), age) - ip(X, I.map(r => r[1]), age)) / 2.563 : m * lerp(.04, .038, clamp(age - 6.25, 0, 1)); return m + sp * z; }
  const AK = [0, .3, .7, 1.2, 2.4, 4, 7, 9, 12, 15, 18];
  const TT = { hr: [.292, .288, .28, .268, .246, .224, .203, .190, .176, .167, .161], lg: [.335, .34, .35, .37, .395, .42, .448, .465, .482, .487, .487], sw: [.128, .13, .13, .125, .118, .112, .108, .107, .110, .115, .118], hw: [.105, .110, .112, .108, .100, .092, .086, .084, .084, .086, .086], lr: [.060, .066, .066, .062, .053, .046, .040, .038, .037, .037, .037], ar: [.36, .36, .36, .365, .37, .38, .39, .40, .41, .415, .415] };
  function dims(age, H, o) { const q = k => ip(AK, TT[k], age); const hh = H * q('hr'), leg = H * q('lg'), nk = H * lerp(.006, .03, clamp(age / 9, 0, 1)); const w = (o && o.wide) || 1; return { H, age, hh, leg, nk, tor: H - hh * .97 - leg - nk, arm: H * q('ar'), sw: H * q('sw') * w, hw: H * q('hw') * w, lr: H * q('lr') * w, ar: H * q('lr') * .74 * w, hand: H * lerp(.036, .027, clamp(age / 8, 0, 1)), foot: H * lerp(.062, .078, clamp(age / 6, 0, 1)) }; }
  // =====================================================================
  // 2) 姿勢：腰・背中・頭の向きと、両手両足の行き先。ひじとひざは、うでの長さから求める（2つの棒の逆運動学）
  // =====================================================================
  const base = d => ({ hx: 0, hy: -d.leg * .985, tor: 0, nk: 0, hd: 0, yaw: .4, rot: 0, gx: 0, gy: 0, eN: -1, eF: -1, kN: .6, kF: .6, af: 0, lf: 0, br: 0 });
  const shOf = (d, p) => [p.hx + Math.sin(p.tor) * d.tor * .93, p.hy - Math.cos(p.tor) * d.tor * .93];
  const hdOf = (d, p) => { const s = shOf(d, p), a = p.tor * .55 + p.nk; return [s[0] + Math.sin(a) * (d.nk + d.hh * .5), s[1] - Math.cos(a) * (d.nk + d.hh * .5)]; };
  function mk(d, o, f) { const p = Object.assign(base(d), o), s = shOf(d, p), h = hdOf(d, p), a = d.arm; const c = lerp(1, .3, Math.abs(p.yaw)); const Q = { s, h, sN: [s[0] - d.sw * c, s[1]], sF: [s[0] + d.sw * c * .9, s[1]], a, m: [h[0] + p.yaw * d.hh * .16, h[1] + d.hh * .30], e: [h[0] - d.hh * .16 + p.yaw * d.hh * .12, h[1] + d.hh * .05], b: [lerp(p.hx, s[0], .32) + d.hw * .7, lerp(p.hy, s[1], .32)] };
    const r = { hN: [Q.sN[0] - a * .05, s[1] + a * .97], hF: [Q.sF[0] + a * .05, s[1] + a * .97], fN: [p.hx - d.hw * .55, 0], fF: [p.hx + d.hw * .55, 0] }; Object.assign(r, f ? f(Q, r) : 0);
    for (const k of ['hN', 'hF', 'fN', 'fF']) { p[k + 'x'] = r[k][0]; p[k + 'y'] = r[k][1]; } return p; }
  // ひじの向き：手が下なら後ろへ、手が上なら外と下へ曲がる
  const elb = (ax, ay, bx, by, far, up) => { const dx = bx - ax, dy = by - ay, q = Math.hypot(dx, dy) || .01, px = dy / q, py = -dx / q, wx = up ? (far ? 1 : -1) : far ? -.45 * dy / q : -.45, wy = up ? .35 : 1; return clamp((px * wx + py * wy) * 3, -1, 1); };
  function ik(ax, ay, bx, by, l1, l2, s) { let dx = bx - ax, dy = by - ay, q = Math.hypot(dx, dy) || .01; const mx = (l1 + l2) * .995; if (q > mx) { dx *= mx / q; dy *= mx / q; q = mx; } const t = clamp((q * q + l1 * l1 - l2 * l2) / (2 * q), -l1, l1), h = Math.sqrt(Math.max(0, l1 * l1 - t * t)) * s; return [ax + dx / q * t + dy / q * h, ay + dy / q * t - dx / q * h, ax + dx, ay + dy]; }
  // =====================================================================
  // 3) 絵の道具
  // =====================================================================
  const CC = {}; function shade(c, k) { const id = c + k; if (CC[id]) return CC[id]; const n = parseInt(c.slice(1), 16), f = v => Math.round(k > 0 ? v + (255 - v) * k : v * (1 + k)); return CC[id] = `rgb(${f(n >> 16)},${f(n >> 8 & 255)},${f(n & 255)})`; }
  const ell = (x, X, Y, a, b, r) => { x.beginPath(); x.ellipse(X, Y, Math.max(.01, a), Math.max(.01, b), r || 0, 0, TAU); };
  function rr(x, X, Y, w, h, r) { r = Math.min(r, w / 2, h / 2); x.beginPath(); x.moveTo(X + r, Y); x.arcTo(X + w, Y, X + w, Y + h, r); x.arcTo(X + w, Y + h, X, Y + h, r); x.arcTo(X, Y + h, X, Y, r); x.arcTo(X, Y, X + w, Y, r); x.closePath(); }
  let softC = null; function soft(x, X, Y, a, b, al) { if (!softC) { softC = document.createElement('canvas'); softC.width = softC.height = 64; const g = softC.getContext('2d'), r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(52,28,14,1)'); r.addColorStop(.5, 'rgba(52,28,14,.55)'); r.addColorStop(1, 'rgba(52,28,14,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); } x.globalAlpha *= al; x.drawImage(softC, X - a, Y - b, a * 2, b * 2); x.globalAlpha /= al; }
  // 光は左上から。lx は、左右を反転して描くときの光の向き
  function cap(x, ax, ay, bx, by, r1, r2, col, lx) { col = toHex(col); const an = Math.atan2(by - ay, bx - ax), nx = Math.sin(an), ny = -Math.cos(an), sd = (nx * -lx * .6 + ny * -.8) > 0 ? 1 : -1, R = Math.max(r1, r2); const g = x.createLinearGradient(ax + nx * R * sd, ay + ny * R * sd, ax - nx * R * sd, ay - ny * R * sd); g.addColorStop(0, shade(col, .2)); g.addColorStop(.42, col); g.addColorStop(1, shade(col, -.24)); x.fillStyle = g; x.beginPath(); x.arc(ax, ay, r1, an + Math.PI / 2, an - Math.PI / 2); x.arc(bx, by, r2, an - Math.PI / 2, an + Math.PI / 2); x.closePath(); x.fill(); }
  // =====================================================================
  // 4) 顔と髪（頭の半分の高さ＝1 の座標）
  // =====================================================================
  const EX = {   // 目のひらき eo・笑い目 es・まゆの角度 bo・まゆの高さ by・口のひらき mo・口の曲がり mc・なみだ tr・ほお bl
    calm: { eo: 1, es: 0, bo: 0, by: 0, mo: 0, mc: .35, tr: 0, bl: .3 }, smile: { eo: .95, es: .25, bo: 0, by: .05, mo: .1, mc: .8, tr: 0, bl: .55 }, joy: { eo: 1, es: 1, bo: 0, by: .12, mo: .75, mc: 1, tr: 0, bl: .9 },
    cry: { eo: .12, es: -.6, bo: 1, by: 0, mo: .95, mc: -.8, tr: 1, bl: .9 }, sleepy: { eo: .34, es: 0, bo: .2, by: .06, mo: .05, mc: 0, tr: 0, bl: .45 }, sleep: { eo: 0, es: -.35, bo: 0, by: .02, mo: .06, mc: .3, tr: 0, bl: .55 }, hungry: { eo: .9, es: 0, bo: .45, by: .05, mo: .28, mc: -.1, tr: 0, bl: .3 },
    down: { eo: .62, es: 0, bo: .75, by: 0, mo: 0, mc: -.55, tr: .25, bl: .35 }, focus: { eo: .8, es: 0, bo: -.35, by: -.05, mo: 0, mc: -.08, tr: 0, bl: .3 }, uneasy: { eo: .8, es: 0, bo: .8, by: .04, mo: .12, mc: -.6, tr: 0, bl: .6 }, wist: { eo: .85, es: .1, bo: .25, by: .04, mo: 0, mc: .5, tr: .12, bl: .45 }, tired: { eo: .5, es: 0, bo: .3, by: 0, mo: 0, mc: -.1, tr: 0, bl: .1 }, wonder: { eo: 1.18, es: 0, bo: 0, by: .22, mo: .3, mc: .3, tr: 0, bl: .5 }
  };
  function headPath(x, w, b) { x.beginPath(); x.moveTo(-w, -.12); x.bezierCurveTo(-w, -1.32, w, -1.32, w, -.12); x.bezierCurveTo(w * lerp(1.0, 1.10, b), lerp(.42, .62, b), w * lerp(.52, .66, b), 1.0, 0, 1.0); x.bezierCurveTo(-w * lerp(.52, .66, b), 1.0, -w * lerp(1.0, 1.10, b), lerp(.42, .62, b), -w, -.12); x.closePath(); }
  function hairBack(x, o, w, y) { const s = o.hair, a = o.ha; if (a < .5) return; const g = x.createLinearGradient(0, -1, 0, 1.4); g.addColorStop(0, o.hc); g.addColorStop(1, shade(o.hc, -.35)); x.fillStyle = g; x.beginPath();
    if (s === 'bob') { x.moveTo(-w * 1.13, -.3); x.bezierCurveTo(-w * 1.35, .5, -w * 1.2, .95, -w * .8, 1.02); x.lineTo(w * .8, 1.02); x.bezierCurveTo(w * 1.2, .95, w * 1.35, .5, w * 1.13, -.3); x.fill(); }
    else if (s === 'long') { const L = lerp(.8, 2.0, clamp((a - .5) * 2, 0, 1)); x.moveTo(-w * 1.12, -.3); x.bezierCurveTo(-w * 1.45, .6, -w * 1.2, L * .9, -w * .95, L); x.quadraticCurveTo(0, L * 1.08, w * .95, L); x.bezierCurveTo(w * 1.2, L * .9, w * 1.45, .6, w * 1.12, -.3); x.fill(); }
    else if (s === 'tail') { const X = -w * (1.0 + .1 * y); ell(x, X, -.62, .2, .2); x.fill(); x.beginPath(); x.moveTo(X, -.8); x.bezierCurveTo(X - .75, -.75, X - .75, .5, X - .35, 1.1 * a); x.bezierCurveTo(X - .1, .7, X - .1, .1, X + .12, -.45); x.fill(); x.fillStyle = o.top; ell(x, X + .02, -.6, .13, .17, .3); x.fill(); }
    else if (s === 'bun') { ell(x, -w * .5 - y * .3, -1.16, .42, .38); x.fill(); } }
  function hairTop(x, o, w, y) {
    const s = o.hair, a = o.ha, c = o.hc; if (s === 'bald') { x.fillStyle = c; for (const q of [-1, 1]) { x.beginPath(); x.moveTo(q * w * 1.0, -.45); x.quadraticCurveTo(q * w * 1.22, -.05, q * w * 1.0, .28); x.quadraticCurveTo(q * w * .86, -.05, q * w * .84, -.42); x.fill(); } return; }
    const W = w + .07 + a * .03, T = -1.06 - a * .07; const g = x.createLinearGradient(-.7, -1.1, .7, .2); g.addColorStop(0, shade(c, .28)); g.addColorStop(.4, c); g.addColorStop(1, shade(c, -.32)); x.save(); if (a < .5) x.globalAlpha *= lerp(.35, 1, a * 2); x.fillStyle = g; const o1 = y * .42; x.beginPath();
    const side = lerp(-.28, s === 'spiky' || s === 'short' ? .16 : .30, clamp(a * 1.6, 0, 1)), f = lerp(-.68, -.20, clamp(a * 1.4, 0, 1));
    x.moveTo(-W, side); x.bezierCurveTo(-W * 1.05, -.62, -W * .82, T, 0, T); x.bezierCurveTo(W * .82, T, W * 1.05, -.62, W, side - Math.max(0, y) * .16); x.lineTo(W * .87 + o1 * .1, side - .06 - Math.max(0, y) * .14);
    const R = [W * .86 + o1 * .06, f - .08], L = [-W * .80 + o1 * .7, f - .02];
    x.quadraticCurveTo(W * .9, f + .1, R[0], R[1]);
    if (a < .35) { x.quadraticCurveTo(0, f - .34, L[0], L[1]); }
    else if (s === 'spiky' || s === 'short') { const n = 6; for (let i = 0; i < n; i++) { const u = (i + 1) / n, X = lerp(R[0], L[0], u), X0 = lerp(R[0], L[0], u - .5 / n); x.quadraticCurveTo(X0 + .09, f + .02, X0 - .04, f + (i % 2 ? .15 : .08)); x.lineTo(X, f - .10); } }
    else if (s === 'bob' || s === 'tail') { const n = 5; for (let i = 0; i < n; i++) { const u = (i + 1) / n, X = lerp(R[0], L[0], u), X0 = lerp(R[0], L[0], u - .5 / n); x.quadraticCurveTo(X0 + .13, f + .13, X0, f + .15); x.quadraticCurveTo(X + .03, f + .14, X, f + .02); } }
    else { const px = -.18 + y * .3; x.quadraticCurveTo(px + .5, f - .02, px, -.80); x.quadraticCurveTo(px - .22, f - .06, L[0], L[1]); }
    x.quadraticCurveTo(-W * .72 + o1 * .7, .02, -W * .84 + o1 * .5, side + .03); x.closePath(); x.fill();
    if (a > .35) { x.strokeStyle = shade(c, .34); x.lineCap = 'round'; x.lineWidth = .028; x.globalAlpha *= .55; for (let i = 0; i < 9; i++) { const u = i / 8 * 1.6 - .8; x.beginPath(); x.moveTo(u * W * .5, T + .09 + Math.abs(u) * .07); x.quadraticCurveTo(u * W * .95, -.80, u * W * 1.02, -.42); x.stroke(); } x.globalAlpha *= .75; x.strokeStyle = '#fff'; x.lineWidth = .075; x.globalAlpha *= .42; x.beginPath(); x.ellipse(-.10, -.40, W * .74, .42, 0, Math.PI * 1.17, Math.PI * 1.62); x.stroke(); }
    else { x.strokeStyle = c; x.globalAlpha *= .8; x.lineWidth = .03; for (let i = 0; i < 7; i++) { const u = i / 6 * 1.2 - .6; x.beginPath(); x.moveTo(u * .6, -.98); x.quadraticCurveTo(u * .8 + .06, -1.12 - a * .2, u + .10, -1.02); x.stroke(); } } x.restore();
  }
  function face(x, o, e, t, lx) {
    const A = o.age, b = 1 - clamp(A / 9, 0, 1), w = lerp(.76, .93, b), y = e.yaw, sk = o.skin; x.save(); x.rotate(e.hd); if (o.hb) { hairBack(x, o, w, y); x.restore(); return; }
    const ear = (X, k) => { const g = x.createRadialGradient(X - .04, .1, .02, X, .14, .24); g.addColorStop(0, shade(sk, -.10)); g.addColorStop(1, sk); x.fillStyle = g; ell(x, X, .14 + b * .1, .15, .21, k * .15); x.fill(); x.strokeStyle = shade(sk, -.24); x.lineWidth = .03; x.beginPath(); x.arc(X + k * .01, .14 + b * .1, .10, k > 0 ? -1.4 : 1.7, k > 0 ? 1.4 : 4.5); x.stroke(); };
    if (y < .55) ear(w * .99, 1); const nE = -w * .99 + Math.max(0, y) * .30; 
    headPath(x, w, b); const g = x.createRadialGradient(-.34 * lx, -.30, .12, 0, .05, 1.32); g.addColorStop(0, shade(sk, .28)); g.addColorStop(.5, sk); g.addColorStop(1, shade(sk, -.20)); x.fillStyle = g; x.fill(); if (y > -.6) ear(nE, -1);
    // ほお
    const fx = y * .30, ey = lerp(.06, .26, b), ex = lerp(.33, .40, b), sc = u => 1 - Math.max(0, u * y) * .28; for (const q of [-1, 1]) { const X = fx + q * (ex + .16) * sc(q); const r = x.createRadialGradient(X, ey + .30, .01, X, ey + .30, .30); r.addColorStop(0, `rgba(236,104,86,${.14 + .34 * e.bl})`); r.addColorStop(1, 'rgba(236,104,86,0)'); x.fillStyle = r; ell(x, X, ey + .30, .30, .25); x.fill(); }
    // 鼻
    x.strokeStyle = shade(sk, -.30); x.lineWidth = .035; x.lineCap = 'round'; x.beginPath(); const ny = ey + lerp(.32, .20, b); if (A < 6) { x.arc(fx * 1.35, ny - .03, .055, .5, 2.6); } else { x.moveTo(fx * 1.35 + .02 * y, ny - .16); x.quadraticCurveTo(fx * 1.35 + .06 + y * .05, ny - .01, fx * 1.35 - .03, ny); } x.stroke();
    // 目
    const bk = o.blink || 0, eo = Math.max(0, e.eo * (1 - bk)), er = lerp(.115, .185, b), eh = lerp(.155, .225, b); for (const q of [-1, 1]) { const X = fx + q * ex * sc(q), wq = sc(q); x.save(); x.translate(X, ey); x.scale(wq, 1);
      if (eo < .2 || e.es > .72) { const up = e.es > .3 ? -1 : 1; x.strokeStyle = '#3a2620'; x.lineWidth = .06; x.beginPath(); x.moveTo(-er * 1.15, up < 0 ? .06 : -.02); x.quadraticCurveTo(0, up * .17 + (up < 0 ? .02 : 0), er * 1.15, up < 0 ? .06 : -.02); x.stroke(); if (up > 0 && A < 3) { x.lineWidth = .03; x.beginPath(); x.moveTo(q * er * 1.1, .0); x.lineTo(q * (er * 1.1 + .07), .05); x.stroke(); } }
      else { const h = eh * clamp(eo, .2, 1.2); x.save(); ell(x, 0, 0, er * 1.06, h); x.clip(); x.fillStyle = '#fffdf8'; x.fillRect(-1, -1, 2, 2); const gx = e.gx * .05, gy = e.gy * .05; const ig = x.createRadialGradient(gx, gy + .07, .01, gx, gy, eh); ig.addColorStop(0, o.eye || '#7a4a2c'); ig.addColorStop(.75, '#38211a'); x.fillStyle = ig; ell(x, gx, gy, er * .90, eh * .96); x.fill(); x.fillStyle = '#1c100e'; ell(x, gx, gy, er * .42, eh * .48); x.fill(); x.fillStyle = '#fff'; ell(x, gx - .05, gy - .075, .050, .056); x.fill(); x.globalAlpha *= .7; ell(x, gx + .05, gy + .08, .024, .026); x.fill(); x.restore(); x.strokeStyle = '#2c1a16'; x.lineWidth = .055; x.beginPath(); x.moveTo(-er * 1.12, -h * .32); x.quadraticCurveTo(0, -h * 1.36, er * 1.12, -h * .32); x.stroke(); if (A > 8) { x.strokeStyle = shade(sk, -.25); x.lineWidth = .022; x.beginPath(); x.moveTo(-er, -h * .9 - .05); x.quadraticCurveTo(0, -h * 1.5 - .05, er, -h * .8 - .05); x.stroke(); } }
      x.restore();
      x.strokeStyle = shade(o.hc === '#dcd8d2' || o.hc === '#b9b4ae' ? '#8d8780' : o.hc, -.05); x.globalAlpha = (x.globalAlpha) * lerp(.95, .55, A < 1 ? 1 : 0); x.lineWidth = lerp(.055, .04, b); const by = ey - eh - .13 - e.by * .5; x.beginPath(); x.moveTo(X - q * er * 1.0 * wq, by - e.bo * .11); x.quadraticCurveTo(X, by - .05, X + q * er * 1.1 * wq, by + e.bo * .09 + .02); x.stroke(); x.globalAlpha = o.alpha || 1;
      if (e.tr > .05) { const T = (t * .8 + (q > 0 ? .4 : 0)) % 1; x.fillStyle = 'rgba(150,205,240,.85)'; ell(x, X + q * .05, ey + eh * .9, .07 * e.tr, .05 * e.tr); x.fill(); if (e.tr > .5) { ell(x, X + q * (.08 + T * .06), ey + eh + T * .55, .05, .075); x.fill(); } } }
    // 口
    const my = lerp(.60, .66, b), mw = lerp(.24, .20, b) * (e.mo > .5 ? 1.15 : 1), mx = fx * 1.12; if (e.mo > .07) { const o1 = e.mo * lerp(.30, .27, b), up = e.mc; x.fillStyle = '#8c2f33'; x.beginPath(); x.moveTo(mx - mw, my - up * .05); x.quadraticCurveTo(mx, my - (up > 0 ? .02 : .20 * e.mo), mx + mw, my - up * .05); x.bezierCurveTo(mx + mw * .95, my + o1 * .9, mx + mw * .45, my + o1 * 1.15, mx, my + o1 * 1.15); x.bezierCurveTo(mx - mw * .45, my + o1 * 1.15, mx - mw * .95, my + o1 * .9, mx - mw, my - up * .05); x.fill(); x.save(); x.clip(); x.fillStyle = '#e8848a'; ell(x, mx, my + o1 * 1.1, mw * .62, o1 * .5); x.fill(); if (A > .9 && up > 0) { x.fillStyle = '#fffaf2'; x.fillRect(mx - mw * .8, my - .08, mw * 1.6, .075 + o1 * .12); } x.restore(); }
    else { x.strokeStyle = '#9c4a40'; x.lineWidth = .05; x.beginPath(); x.moveTo(mx - mw * .8, my - e.mc * .035); x.quadraticCurveTo(mx, my + e.mc * .13, mx + mw * .8, my - e.mc * .035); x.stroke(); }
    if (o.wr) { x.strokeStyle = shade(sk, -.18); x.lineWidth = .025; for (const q of [-1, 1]) { x.beginPath(); x.moveTo(fx + q * .26, ny + .04); x.quadraticCurveTo(fx + q * .38, my - .08, fx + q * .33, my + .06); x.stroke(); x.beginPath(); x.moveTo(fx + q * (ex + .16), ey + .08); x.lineTo(fx + q * (ex + .27), ey + .12); x.stroke(); } }
    hairTop(x, o, w, y);
    if (o.beard) { x.fillStyle = o.hc; x.beginPath(); x.moveTo(mx - .24, my - .04); x.quadraticCurveTo(mx, my - .22, mx + .24, my - .04); x.quadraticCurveTo(mx, my - .08, mx - .24, my - .04); x.fill(); }
    if (o.glass) { x.strokeStyle = o.glass; x.lineWidth = .045; for (const q of [-1, 1]) { rr(x, fx + q * ex * sc(q) - .23, ey - .19, .46, .38, .16); x.stroke(); x.fillStyle = 'rgba(255,255,255,.13)'; x.fill(); } x.beginPath(); x.moveTo(fx - ex + .23, ey - .02); x.lineTo(fx + ex * sc(1) - .23, ey - .02); x.moveTo(fx - ex - .23, ey - .02); x.lineTo(nE + .04, ey + .02); x.stroke(); }
    x.restore();
  }
  // =====================================================================
  // 5) 体：関節をむすんで、服と肌を描く。part 1＝手前のうで以外 / 2＝手前のうで / 0＝ぜんぶ
  // =====================================================================
  function fig(x, X, Y, d, p, e, o, t, part) {
    const dir = o.dir || 1, sc = o.sc || 1; x.save(); x.translate(X, Y); x.scale(dir * sc, sc); x.translate(p.hx, p.hy); x.rotate(p.rot); x.translate(-p.hx, -p.hy); if (o.alpha) x.globalAlpha = o.alpha;
    const lx = dir * Math.cos(p.rot), s = shOf(d, p), h = hdOf(d, p), c = lerp(1, .32, Math.abs(p.yaw)), ct = Math.cos(p.tor), st = Math.sin(p.tor);
    const br = Math.sin(t * (d.age < 1 ? 3.2 : 1.9) + X) * .010 * d.tor, off = (dx, dy) => [s[0] + dx * ct - dy * st, s[1] + dx * st + dy * ct + br]; const sN = off(-d.sw * c, d.ar * .5), sF = off(d.sw * c * .92, d.ar * .5);
    const hw = d.hw * lerp(1, .55, Math.abs(p.yaw)) * .56, jN = [p.hx - hw, p.hy], jF = [p.hx + hw, p.hy]; const L = d.leg / 2, A = d.arm / 2; const lyg = p.kN < 0, aN = ik(sN[0], sN[1], p.hNx, p.hNy, A, A, elb(sN[0], sN[1], p.hNx, p.hNy, 0, lyg)), aF = ik(sF[0], sF[1], p.hFx, p.hFy, A, A, elb(sF[0], sF[1], p.hFx, p.hFy, 1, lyg)), lN = ik(jN[0], jN[1], p.fNx, p.fNy, L, L, p.kN), lF = ik(jF[0], jF[1], p.fFx, p.fFy, L, L, p.kF);
    const top = o.top, bot = o.bot, sk = o.skin, bb = d.age < 1.05;
    const leg = (j, k, far) => { const col = far ? shade2(bot, -.16) : bot, ft = [k[2], k[3]], an = Math.atan2(k[3] - k[1], k[2] - k[0]) - Math.PI / 2, fl = d.foot * lerp(.72, 1, Math.abs(p.yaw)); const sh = o.shorts, ex = sh ? .55 : 1, kx = [k[0], k[1]];
      // 足
      const fx = Math.cos(an), fy = Math.sin(an); const shoe = bb ? bot : (o.shoe || sk); cap(x, ft[0] - fx * fl * .15, ft[1] - fy * fl * .15 - d.lr * .35, ft[0] + fx * fl * .62, ft[1] + fy * fl * .62 - d.lr * .25, d.lr * (bb ? .85 : .74), d.lr * (bb ? .74 : .60), far ? shade2(shoe, -.14) : shoe, lx);
      if (sh) { cap(x, kx[0], kx[1], ft[0], ft[1] - d.lr * .3, d.lr * .86, d.lr * .66, far ? shade2(sk, -.12) : sk, lx); cap(x, j[0], j[1], kx[0], kx[1], d.lr * 1.30, d.lr * 1.16, col, lx); }
      else { cap(x, kx[0], kx[1], ft[0], ft[1] - d.lr * .4, d.lr * 1.0, d.lr * (bb ? .92 : .84), col, lx); cap(x, j[0], j[1], kx[0], kx[1], d.lr * 1.28, d.lr * 1.02, col, lx); } };
    const arm = (j, k, far) => { const col = far ? shade2(top, -.15) : top, skc = far ? shade2(sk, -.10) : sk, han = [k[2], k[3]], an = Math.atan2(k[3] - k[1], k[2] - k[0]); if (o.sleeve === 'short') { cap(x, k[0], k[1], han[0], han[1], d.ar * .80, d.ar * .62, skc, lx); cap(x, lerp(j[0], k[0], .6), lerp(j[1], k[1], .6), k[0], k[1], d.ar * .86, d.ar * .80, skc, lx); cap(x, j[0], j[1], lerp(j[0], k[0], .72), lerp(j[1], k[1], .72), d.ar * 1.18, d.ar * 1.16, col, lx); } else { cap(x, k[0], k[1], lerp(k[0], han[0], .90), lerp(k[1], han[1], .90), d.ar * 1.0, d.ar * .84, col, lx); cap(x, j[0], j[1], k[0], k[1], d.ar * 1.20, d.ar * 1.0, col, lx); }
      const R = d.hand, cx = han[0] + Math.cos(an) * R * .5, cy = han[1] + Math.sin(an) * R * .5; const g = x.createRadialGradient(cx - R * .3 * lx, cy - R * .4, R * .1, cx, cy, R * 1.2); g.addColorStop(0, shade2(skc, .2)); g.addColorStop(1, shade2(skc, -.12)); x.fillStyle = g; ell(x, cx, cy, R * 1.08, R * .84, an); x.fill(); ell(x, cx + Math.cos(an - 1.1) * R * .72, cy + Math.sin(an - 1.1) * R * .72, R * .50, R * .30, an - .5); x.fill(); if (d.age > 5) { x.strokeStyle = shade2(skc, -.24); x.lineWidth = R * .10; for (const q of [-.22, .16]) { x.beginPath(); x.moveTo(cx + Math.cos(an) * R * .45 - Math.sin(an) * R * q, cy + Math.sin(an) * R * .45 + Math.cos(an) * R * q); x.lineTo(cx + Math.cos(an) * R * .98 - Math.sin(an) * R * q, cy + Math.sin(an) * R * .98 + Math.cos(an) * R * q); x.stroke(); } } };
    if (part !== 2) {
      if (!p.af) arm(sF, aF, 1); leg(jF, lF, 1); if (!(p.lf > .5)) leg(jN, lN, 0);
      const head = hb => { x.save(); x.translate(h[0], h[1] + br); x.rotate(p.tor * .55 + p.nk); x.scale(d.hh / 2, d.hh / 2); o.hb = hb; face(x, o, Object.assign({ yaw: p.yaw, hd: p.hd, gx: p.gx, gy: p.gy }, e), t, lx); o.hb = 0; x.restore(); }; head(1);
      // 胴
      x.save(); x.translate(p.hx, p.hy); x.rotate(p.tor); const T = d.tor * .97 - br * 0, sw = d.sw * lerp(1, .78, Math.abs(p.yaw)), hb = d.hw * lerp(1, .84, Math.abs(p.yaw)), be = d.H * lerp(.022, 0, clamp(d.age / 5, 0, 1)) + br * .6;
      x.fillStyle = bot; ell(x, 0, d.lr * .1, hb * 1.0, d.lr * 1.35); x.fill(); const hem = d.age < 1.05 ? .06 : .10; x.beginPath(); x.moveTo(-hb * 1.05, T * hem); x.bezierCurveTo(-hb * 1.14 - be, -T * .40, -sw * .98, -T * .50, -sw * 1.02, -T * .82); x.quadraticCurveTo(-sw * .98, -T * .985, -sw * .42, -T * 1.03); x.lineTo(sw * .42, -T * 1.03); x.quadraticCurveTo(sw * .98, -T * .985, sw * 1.02, -T * .82); x.bezierCurveTo(sw * .98, -T * .50, hb * 1.14 + be * (1 + p.yaw), -T * .36, hb * 1.05, T * hem); x.quadraticCurveTo(0, T * (hem + .07), -hb * 1.05, T * hem); x.closePath(); const g = x.createLinearGradient(-sw * 1.1 * lx, -T, sw * 1.15 * lx, 0); g.addColorStop(0, shade2(top, .22)); g.addColorStop(.45, top); g.addColorStop(1, shade2(top, -.26)); x.fillStyle = g; x.fill();
      x.save(); x.clip(); if (o.pat === 'stripe') { x.strokeStyle = o.pc; x.lineWidth = T * .065; for (let i = 0; i < 6; i++) { x.beginPath(); x.moveTo(-sw * 1.6, -T * (.92 - i * .18)); x.quadraticCurveTo(0, -T * (.86 - i * .18), sw * 1.6, -T * (.92 - i * .18)); x.stroke(); } } if (o.pat === 'star') { x.fillStyle = o.pc; x.beginPath(); for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5 - Math.PI / 2, r = T * (i % 2 ? .08 : .18); x.lineTo(p.yaw * sw * .3 + Math.cos(a) * r, -T * .55 + Math.sin(a) * r); } x.fill(); } if (o.pat === 'uni') { x.fillStyle = '#fbfbf7'; x.beginPath(); x.moveTo(p.yaw * sw * .35 - sw * .34, -T * 1.05); x.lineTo(p.yaw * sw * .35 + sw * .34, -T * 1.05); x.lineTo(p.yaw * sw * .35, -T * .58); x.fill(); x.fillStyle = o.pc; x.beginPath(); x.moveTo(p.yaw * sw * .35 - sw * .07, -T * .98); x.lineTo(p.yaw * sw * .35 + sw * .07, -T * .98); x.lineTo(p.yaw * sw * .35 + sw * .09, -T * .66); x.lineTo(p.yaw * sw * .35, -T * .58); x.lineTo(p.yaw * sw * .35 - sw * .09, -T * .66); x.fill(); } if (o.pat === 'cardi') { const m = p.yaw * sw * .42; x.fillStyle = o.pc; x.beginPath(); x.moveTo(m - sw * .40, -T * 1.06); x.lineTo(m + sw * .42, -T * 1.06); x.quadraticCurveTo(m + sw * .30, -T * .5, m + sw * .34, T * .2); x.lineTo(m - sw * .26, T * .2); x.quadraticCurveTo(m - sw * .20, -T * .5, m - sw * .40, -T * 1.06); x.fill(); x.strokeStyle = shade2(top, .18); x.lineWidth = d.H * .011; x.beginPath(); x.moveTo(m - sw * .42, -T * 1.06); x.quadraticCurveTo(m - sw * .20, -T * .5, m - sw * .27, T * .2); x.moveTo(m + sw * .44, -T * 1.06); x.quadraticCurveTo(m + sw * .31, -T * .5, m + sw * .35, T * .2); x.stroke(); x.fillStyle = '#7a4a34'; for (let i = 0; i < 4; i++) { ell(x, m - sw * .27, -T * (.62 - i * .18), d.H * .005, d.H * .005); x.fill(); } } if (bb) { x.fillStyle = shade2(top, .5); for (let i = 0; i < 6; i++) for (let j = 0; j < 5; j++) { ell(x, -hb * 1.1 + j * hb * .55 + (i % 2) * hb * .27, -T * (.92 - i * .18), d.H * .011, d.H * .011); x.fill(); } }
      if (bb) { x.fillStyle = '#fffdf6'; for (let i = 0; i < 3; i++) { ell(x, p.yaw * sw * .4, -T * (.74 - i * .24), d.H * .008, d.H * .008); x.fill(); } } x.strokeStyle = shade2(top, -.34); x.globalAlpha *= .4; x.lineWidth = d.H * .006; x.lineCap = 'round'; x.beginPath(); x.moveTo(-hb * .7, -T * .06); x.quadraticCurveTo(-hb * .3, -T * .16, -hb * .1, -T * .10); x.moveTo(sw * .85, -T * .62); x.quadraticCurveTo(sw * .55, -T * .58, sw * .45, -T * .48); x.stroke(); x.restore();
      x.restore(); if (p.lf > .5) leg(jN, lN, 0);
      // 首と頭
      cap(x, s[0], s[1] - d.nk * .1, lerp(s[0], h[0], .7), lerp(s[1], h[1], .7), d.H * lerp(.040, .031, clamp(d.age / 5, 0, 1)), d.H * lerp(.038, .028, clamp(d.age / 5, 0, 1)), shade2(sk, -.12), lx); x.strokeStyle = o.pat === 'uni' ? '#fbfbf7' : shade2(top, .28); x.lineWidth = d.H * .013; x.lineCap = 'round'; x.beginPath(); x.ellipse(s[0] + Math.sin(p.tor) * d.tor * .06, s[1] - Math.cos(p.tor) * d.tor * .05 + br, d.sw * .46 * lerp(1, .8, Math.abs(p.yaw)), d.sw * .20, p.tor, .1, Math.PI - .1); x.stroke();
      head(0);
      if (p.af) arm(sF, aF, 0);
    }
    if (part !== 1) arm(sN, aN, 0);
    x.restore();
    const M = (q, w) => { let a = q[0] - p.hx, b = q[1] - p.hy; const cr = Math.cos(p.rot), sr = Math.sin(p.rot); const u = a * cr - b * sr + p.hx, v = a * sr + b * cr + p.hy; return [X + u * dir * sc, Y + v * sc]; }; return { head: M(h), hN: M([aN[2], aN[3]]), hF: M([aF[2], aF[3]]), foot: M([lN[2], lN[3]]), hip: M([p.hx, p.hy]), knee: M([lN[0], lN[1]]), sh: M(s) };
  }
  const HX = {}; function toHex(c) { if (c[0] === '#') return c; if (HX[c]) return HX[c]; const m = c.match(/\d+/g).map(Number); return HX[c] = '#' + m.slice(0, 3).map(v => v.toString(16).padStart(2, '0')).join(''); } const S2 = {}; function shade2(c, k) { const id = c + '|' + k; return S2[id] || (S2[id] = toHex(shade(toHex(c), k))); }
  // =====================================================================
  // 6) 部屋と庭（1＝1cm。床の手前の線が y=0。上がマイナス）
  // =====================================================================
  const cvs = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h)); return c; };
  const WALL = -44, RX0 = -230, RX1 = 330, RY0 = -262, RY1 = 40, WIN = [18, -206, 128, 162];   // かべと床のさかい・部屋のはんい・まど
  const SEA = [['#f7c6d4', '#efa9be', '#ffe6ee'], ['#5f9b4c', '#3f7a3c', '#93c46a'], ['#d9772f', '#b8482a', '#f0ad47'], ['#c9d3dc', '#a9b6c4', '#f6fafc']], GR = [['#a8c979', '#86ad5c'], ['#7cb255', '#5b9040'], ['#c2ab63', '#a48a4b'], ['#eef3f7', '#d3dde6']];
  const BUSH = ['#93b878', '#6f9f63', '#c79a55', '#d3dde5'], TREE = []; function tree(se) { if (TREE[se]) return TREE[se]; const c = cvs(420, 460), x = c.getContext('2d'), r = rng(77); x.lineCap = 'round'; const br = (X, Y, a, L, w, n) => { const X2 = X + Math.cos(a) * L, Y2 = Y + Math.sin(a) * L; const g = x.createLinearGradient(X - w, 0, X + w, 0); g.addColorStop(0, '#8b6b52'); g.addColorStop(1, '#4b352a'); x.strokeStyle = g; x.lineWidth = w; x.beginPath(); x.moveTo(X, Y); x.quadraticCurveTo(X + Math.cos(a + .2) * L * .5, Y + Math.sin(a + .2) * L * .5, X2, Y2); x.stroke(); if (n > 0) { br(X2, Y2, a - .35 - r() * .3, L * .74, w * .62, n - 1); br(X2, Y2, a + .32 + r() * .3, L * .72, w * .6, n - 1); if (n > 2) br(X2, Y2, a + (r() - .5) * .3, L * .6, w * .5, n - 2); } else tips.push([X2, Y2]); }; const tips = []; br(212, 455, -Math.PI / 2 + .04, 118, 30, 4);
    const C = SEA[se]; if (se !== 3) { for (let pass = 0; pass < 3; pass++) for (let i = 0; i < (se === 2 ? 210 : 300); i++) { const t = tips[Math.floor(r() * tips.length)], a = r() * TAU, q = Math.sqrt(r()) * (58 - pass * 8), X = t[0] + Math.cos(a) * q - pass * 7, Y = t[1] + Math.sin(a) * q * .8 - pass * 9; x.fillStyle = C[pass === 0 ? 1 : pass === 1 ? 0 : 2]; x.globalAlpha = .85; ell(x, X, Y, 6 + r() * 8, 5 + r() * 6, r() * 3); x.fill(); } } else { for (const t of tips) { x.strokeStyle = 'rgba(255,255,255,.85)'; x.lineWidth = 4; x.beginPath(); x.moveTo(t[0] - 9, t[1] + 2); x.lineTo(t[0] + 8, t[1] - 3); x.stroke(); } } return TREE[se] = c; }
  const GARD = {}; function garden(se) { if (GARD[se]) return GARD[se]; const c = cvs(WIN[2] * 3, WIN[3] * 3), x = c.getContext('2d'), r = rng(5 + se); x.scale(3, 3); const h = WIN[3], G = GR[se]; x.fillStyle = shade(BUSH[se], -.05); for (let i = 0; i < 9; i++) { ell(x, i * 17, h - 38, 15, 15 + r() * 8); x.fill(); } x.fillStyle = se === 3 ? '#cfd8df' : '#b99a72'; for (let i = 0; i < 16; i++) { rr(x, i * 8.4, h - 46, 7.2, 24, 1.4); x.fill(); } x.fillStyle = 'rgba(70,40,20,.18)'; x.fillRect(0, h - 40, 130, 2); const g = x.createLinearGradient(0, h - 26, 0, h); g.addColorStop(0, G[1]); g.addColorStop(1, G[0]); x.fillStyle = g; x.fillRect(0, h - 25, 130, 26); x.drawImage(tree(se), 26, h - 158, 124, 136); soft(x, 90, h - 22, 30, 5, .5); for (let i = 0; i < 46; i++) { x.strokeStyle = shade(G[1], r() * .3 - .15); x.lineWidth = .7; const X = r() * 130, Y = h - 20 + r() * 20; x.beginPath(); x.moveTo(X, Y); x.lineTo(X + r() * 2 - 1, Y - 3 - r() * 2); x.stroke(); } if (se < 3) for (let i = 0; i < 9; i++) { const X = 6 + r() * 46, Y = h - 16 + r() * 10; x.strokeStyle = '#5a8a3c'; x.lineWidth = .8; x.beginPath(); x.moveTo(X, Y); x.lineTo(X, Y - 8); x.stroke(); x.fillStyle = [['#ee6b86', '#f6c33f'], ['#f29b2e', '#f6d23a'], ['#b77ad0', '#e4dcf0']][se][i % 2]; ell(x, X, Y - 9, 2.6, 2.4); x.fill(); } return GARD[se] = c; }
  const SKY = [[0, '#1c2748', '#33436e'], [4.6, '#2c3a66', '#7a6f94'], [6, '#7da2cf', '#ffd2a3'], [8, '#77b8e6', '#e2f3fb'], [12, '#5fb0ea', '#d4effc'], [15.5, '#79bdf0', '#fff0d2'], [17.2, '#d3a6dc', '#ffc27a'], [18.5, '#7c6cc4', '#ff9f80'], [19.2, '#3c4478', '#8a6a9a'], [20, '#222c52', '#4a4a78'], [24, '#1c2748', '#33436e']];
  const mix = (a, b, t) => { const p = parseInt(a.slice(1), 16), q = parseInt(b.slice(1), 16), f = s => Math.round(lerp(p >> s & 255, q >> s & 255, t)); return `rgb(${f(16)},${f(8)},${f(0)})`; }; const grad = (T, h) => { h = (h % 24 + 24) % 24; for (let i = 1; i < T.length; i++) if (h <= T[i][0]) { const t = (h - T[i - 1][0]) / (T[i][0] - T[i - 1][0]); return T[i].slice(1).map((c, k) => typeof c === 'string' ? mix(T[i - 1][k + 1], c, t) : lerp(T[i - 1][k + 1], c, t)); } return T[0].slice(1); };
  const TINT = [[0, '#59608f'], [5, '#8c93bd'], [6.5, '#ffdcbc'], [8.5, '#fff8ec'], [12, '#ffffff'], [15.5, '#fff3dc'], [17.4, '#ffcf9c'], [18.8, '#dba98e'], [20, '#d0a890'], [22, '#a78d92'], [24, '#59608f']];
  const lampOn = h => { h = (h % 24 + 24) % 24; return ss((h - 17.6) / 1.4) * (1 - ss((h - 21.6) / 1)) ; }, nightOf = h => { h = (h % 24 + 24) % 24; return h < 12 ? 1 - ss((h - 4.6) / 1.6) : ss((h - 17.8) / 1.8); };
  function wood(x, X, Y, w, h, c, r, v) { const g = v ? x.createLinearGradient(X, 0, X + w, 0) : x.createLinearGradient(0, Y, 0, Y + h); g.addColorStop(0, shade(c, .16)); g.addColorStop(.5, c); g.addColorStop(1, shade(c, -.2)); x.fillStyle = g; x.fillRect(X, Y, w, h); x.save(); x.beginPath(); x.rect(X, Y, w, h); x.clip(); x.strokeStyle = shade(c, -.28); x.lineWidth = .35; x.globalAlpha *= .4; const n = Math.max(3, Math.round((v ? w : h) / 2.2)); for (let i = 0; i < n; i++) { x.beginPath(); if (v) { const q = X + r() * w; x.moveTo(q, Y); x.bezierCurveTo(q + 2 * r() - 1, Y + h * .3, q + 2 * r() - 1, Y + h * .6, q, Y + h); } else { const q = Y + r() * h; x.moveTo(X, q); x.bezierCurveTo(X + w * .3, q + 2 * r() - 1, X + w * .6, q + 2 * r() - 1, X + w, q); } x.stroke(); } x.restore(); }
  const WCOL = ['#ecdcc0', '#dfe2cf', '#ead3c4'], CUR2 = ['#d98f6a', '#7fa395', '#c9a24e'];
  function bakeRoom(sc, k, view) {   // view=[左,上,はば,高さ]（cm）、k＝1cmあたりの点の数
    const c = cvs(view[2] * k, view[3] * k), x = c.getContext('2d'), r = rng(31 + sc.th * 7), A = sc.age; x.scale(k, k); x.translate(-view[0], -view[1]); const wc = WCOL[sc.th], cc = CUR2[sc.th];
    let g = x.createLinearGradient(-60, RY0, 120, WALL); g.addColorStop(0, shade(wc, -.10)); g.addColorStop(.55, shade(wc, .16)); g.addColorStop(1, shade(wc, -.03)); x.fillStyle = g; x.fillRect(RX0, RY0, RX1 - RX0, WALL - RY0); x.fillStyle = shade(wc, -.35); x.globalAlpha = .07; for (let i = 0; i < 900; i++) x.fillRect(RX0 + r() * (RX1 - RX0), RY0 + r() * (WALL - RY0), 1 + r() * 2, .6); x.globalAlpha = 1;
    // 床
    g = x.createLinearGradient(0, WALL, 0, RY1); g.addColorStop(0, '#a8713f'); g.addColorStop(.35, '#c08a52'); g.addColorStop(1, '#d6a468'); x.fillStyle = g; x.fillRect(RX0, WALL, RX1 - RX0, RY1 - WALL); x.save(); x.beginPath(); x.rect(RX0, WALL, RX1 - RX0, RY1 - WALL); x.clip(); for (let i = -26; i < 34; i++) { const X = 40 + i * 21, X2 = 40 + i * 33; x.fillStyle = i % 3 ? 'rgba(90,48,16,.05)' : 'rgba(255,226,170,.10)'; x.beginPath(); x.moveTo(X, WALL); x.lineTo(X + 21, WALL); x.lineTo(X2 + 33, RY1); x.lineTo(X2, RY1); x.fill(); x.strokeStyle = 'rgba(82,44,18,.42)'; x.lineWidth = .7; x.beginPath(); x.moveTo(X, WALL); x.lineTo(X2, RY1); x.stroke(); for (let j = 0; j < 2; j++) { const v = r(), Y = lerp(WALL, RY1, v); x.lineWidth = .6; x.beginPath(); x.moveTo(lerp(X, X2, v), Y); x.lineTo(lerp(X + 21, X2 + 33, v), Y); x.stroke(); } } x.restore();
    g = x.createLinearGradient(0, WALL, 0, WALL + 16); g.addColorStop(0, 'rgba(60,28,10,.38)'); g.addColorStop(1, 'rgba(60,28,10,0)'); x.fillStyle = g; x.fillRect(RX0, WALL, RX1 - RX0, 16); wood(x, RX0, WALL - 8, RX1 - RX0, 8, '#8a5a34', r);
    // まど（穴をあけて、外を見せる）
    const [wx, wy, ww, wh] = WIN; x.fillStyle = 'rgba(60,32,14,.22)'; x.fillRect(wx - 9, wy - 6, ww + 24, wh + 10); wood(x, wx - 7, wy - 7, ww + 14, wh + 9, '#9a6a40', r, 1); x.clearRect(wx, wy, ww, wh); wood(x, wx + ww / 2 - 3.5, wy, 7, wh, '#8f5f38', r, 1); wood(x, wx, wy + wh * .60, ww, 3, '#a87848', r); x.fillStyle = 'rgba(255,255,255,.12)'; x.beginPath(); x.moveTo(wx + 8, wy + wh); x.lineTo(wx + 40, wy); x.lineTo(wx + 52, wy); x.lineTo(wx + 20, wy + wh); x.fill();
    // カーテン
    for (const q of [0, 1]) { const X = q ? wx + ww - 5 : wx - 17, w2 = 24; for (let i = 0; i < 5; i++) { const u = X + i * w2 / 5; const g2 = x.createLinearGradient(u, 0, u + w2 / 5, 0); g2.addColorStop(0, shade(cc, .22)); g2.addColorStop(.55, cc); g2.addColorStop(1, shade(cc, -.32)); x.fillStyle = g2; x.beginPath(); x.moveTo(u, wy - 12); x.lineTo(u + w2 / 5 + .3, wy - 12); x.bezierCurveTo(u + w2 / 5 + 1.4, wy + 60, u + w2 / 5 - .9, wy + 110, u + w2 / 5 + .4, WALL + 2); x.lineTo(u, WALL + 2); x.bezierCurveTo(u - 1, wy + 110, u + 1.4, wy + 60, u, wy - 12); x.fill(); } } wood(x, wx - 24, wy - 16, ww + 48, 4, '#7a4f2e', r);
    // 柱と、柱のきず
    x.fillStyle = 'rgba(50,26,10,.24)'; x.fillRect(-2, RY0, 6, WALL - RY0); wood(x, -16, RY0, 14, WALL - RY0 + 2, '#b58452', r, 1); (sc.marks || []).forEach((m, i) => { const y = WALL + 2 - m.h; x.strokeStyle = '#6b3a1c'; x.lineWidth = 1; x.beginPath(); x.moveTo(-14.5, y); x.lineTo(-6, y - .3); x.stroke(); x.fillStyle = '#5b2f14'; if (A > 1.5 && (i % 2 === 0 || i === sc.marks.length - 1)) { x.font = `700 4.6px ${FONT}`; x.fillText(m.t, -5.8 - (m.t.length > 1 ? 2.4 : 0), y - 1.2); } });
    furniture(x, sc, r); return c;
  }
  function frame(x, X, Y, w, h, f, r) { x.fillStyle = 'rgba(50,28,12,.25)'; x.fillRect(X + 1.5, Y + 2, w, h); x.fillStyle = '#fffaf0'; x.fillRect(X, Y, w, h); x.save(); x.beginPath(); x.rect(X + 1, Y + 1, w - 2, h - 2); x.clip(); x.translate(X, Y); f(x, w, h); x.restore(); x.fillStyle = 'rgba(240,120,90,.75)'; x.fillRect(X + w / 2 - 3, Y - 1.5, 6, 3); }
  const kidArt = [(x, w, h) => { x.lineWidth = 1.1; x.lineCap = 'round'; x.strokeStyle = '#e2603c'; x.beginPath(); for (let i = 0; i <= 26; i++) { const a = i / 24 * TAU; x.lineTo(w * .5 + Math.cos(a) * h * (.30 + .02 * Math.sin(a * 5)), h * .44 + Math.sin(a) * h * (.29 + .02 * Math.cos(a * 4))); } x.stroke(); x.fillStyle = '#3f79b5'; ell(x, w * .42, h * .38, 1, 1.2); x.fill(); ell(x, w * .57, h * .40, 1.1, 1); x.fill(); x.beginPath(); x.moveTo(w * .41, h * .52); x.quadraticCurveTo(w * .5, h * .64, w * .60, h * .50); x.stroke(); x.beginPath(); x.moveTo(w * .42, h * .72); x.lineTo(w * .36, h * .94); x.moveTo(w * .57, h * .72); x.lineTo(w * .62, h * .94); x.stroke(); x.strokeStyle = '#e3aa3c'; x.beginPath(); for (let i = 0; i < 16; i++) x.lineTo(w * .1 + i % 2 * 3 + i * .1, h * .2 + i * .7); x.stroke(); }, (x, w, h) => { x.fillStyle = '#ffcf4a'; ell(x, w * .78, h * .24, 4, 4); x.fill(); x.strokeStyle = '#3f79b5'; x.lineWidth = 1; for (const [X, s] of [[w * .28, 1], [w * .55, .66]]) { ell(x, X, h * .42, 3.4 * s, 3.4 * s); x.stroke(); x.beginPath(); x.moveTo(X, h * .42 + 3.4 * s); x.lineTo(X, h * .42 + 10 * s); x.lineTo(X - 3 * s, h * .42 + 15 * s); x.moveTo(X, h * .42 + 10 * s); x.lineTo(X + 3 * s, h * .42 + 15 * s); x.moveTo(X - 4 * s, h * .42 + 6 * s); x.lineTo(X + 4 * s, h * .42 + 6 * s); x.stroke(); } x.fillStyle = '#7fb75a'; x.fillRect(0, h * .86, w, 6); }, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#8cc4e4'); g.addColorStop(1, '#f9e2b4'); x.fillStyle = g; x.fillRect(0, 0, w, h); x.fillStyle = '#4f7f5c'; x.beginPath(); x.moveTo(0, h); x.lineTo(w * .3, h * .45); x.lineTo(w * .5, h * .7); x.lineTo(w * .74, h * .35); x.lineTo(w, h * .8); x.lineTo(w, h); x.fill(); }];
  function furniture(x, sc, r) {
    const A = sc.age, th = sc.th, L = sc.deco || [], sh = (X, w) => { x.fillStyle = 'rgba(50,24,8,.25)'; x.beginPath(); x.ellipse(X + w / 2 + 5, WALL + 6, w * .60, 7, 0, 0, TAU); x.fill(); };
    // 左のかべ：絵・写真
    if (A > 1) frame(x, -62, -152, 24, 18, kidArt[0]); if (A > 3.5) frame(x, -92, -160, 26, 20, kidArt[1]); if (A > 8) frame(x, -64, -184, 28, 20, kidArt[2]);
    { x.fillStyle = 'rgba(50,28,12,.25)'; ell(x, -40.5, -203.5, 11, 11); x.fill(); x.fillStyle = '#7a4f2e'; ell(x, -42, -205, 11, 11); x.fill(); x.fillStyle = '#fffaf0'; ell(x, -42, -205, 9, 9); x.fill(); x.strokeStyle = '#4a3020'; x.lineWidth = 1; x.beginPath(); x.moveTo(-42, -205); x.lineTo(-42, -211); x.moveTo(-42, -205); x.lineTo(-37.6, -203); x.stroke(); }
    if (A < 1.1) { // ベビーベッド
      sh(-100, 74); wood(x, -100, WALL - 74, 5, 80, '#d9b27c', r, 1); wood(x, -30, WALL - 74, 5, 80, '#d9b27c', r, 1); x.fillStyle = '#fff7ea'; rr(x, -96, WALL - 34, 68, 13, 4); x.fill(); x.fillStyle = CUR2[(th + 1) % 3]; rr(x, -96, WALL - 38, 44, 13, 5); x.fill(); wood(x, -98, WALL - 72, 72, 4.5, '#cfa468', r); wood(x, -98, WALL - 20, 72, 6, '#cfa468', r); for (let i = 0; i < 9; i++) wood(x, -91 + i * 7.2, WALL - 68, 2.2, 49, '#dcb884', r, 1);
      x.strokeStyle = '#8a6a48'; x.lineWidth = 1.4; x.beginPath(); x.moveTo(-97, WALL - 70); x.quadraticCurveTo(-98, -168, -64, -166); x.stroke(); x.lineWidth = .6; [['#e98b6c', -80, 18], ['#efc24f', -64, 25], ['#76a99a', -48, 17]].forEach(([c, X, l], i) => { x.strokeStyle = '#8a6a48'; x.beginPath(); x.moveTo(-64, -166); x.lineTo(X, -160); x.lineTo(X, -160 + l); x.stroke(); x.fillStyle = c; if (i === 1) { x.beginPath(); for (let j = 0; j < 10; j++) { const a = j * Math.PI / 5 - Math.PI / 2, q = j % 2 ? 2.6 : 6; x.lineTo(X + Math.cos(a) * q, -160 + l + 5 + Math.sin(a) * q); } x.fill(); } else { ell(x, X, -160 + l + 4, 5, 5); x.fill(); } });
    } else { // たな。年とともに、入っている物がかわる
      const X0 = -102, w = 70, top = A < 6 ? WALL - 66 : WALL - 98; sh(X0, w); wood(x, X0, top, w, WALL + 5 - top, '#a97a4a', r); const n = A < 6 ? 2 : 3, hh = (WALL + 1 - top - 5) / n; for (let i = 0; i < n; i++) { const y = top + 4 + i * hh; x.fillStyle = '#6b472b'; x.fillRect(X0 + 4, y, w - 8, hh - 4); let q = X0 + 6; const kind = (i + (A > 6 ? 1 : 0)) % 2; while (q < X0 + w - 12) { if (kind) { const bw = 3 + r() * 3.4, bh = (hh - 8) * (.65 + r() * .3), col = ['#c8553c', '#3f6f8f', '#e0ad49', '#6d9065', '#8d5f7d', '#e9dcc3'][Math.floor(r() * 6)]; x.fillStyle = col; x.fillRect(q, y + hh - 4 - bh, bw, bh); x.fillStyle = 'rgba(255,255,255,.3)'; x.fillRect(q + .5, y + hh - 4 - bh, .8, bh); x.fillStyle = 'rgba(0,0,0,.2)'; x.fillRect(q + bw - .7, y + hh - 4 - bh, .7, bh); q += bw + .3; if (r() < .1) q += 5; } else { const s = 6 + r() * 4, col = ['#e98b6c', '#76a99a', '#efc24f', '#7fa8cf'][Math.floor(r() * 4)]; x.fillStyle = shade(col, -.12); if (r() < .5) { rr(x, q, y + hh - 4 - s, s, s, 1.2); x.fill(); x.fillStyle = shade(col, .3); x.fillRect(q + 1, y + hh - 3 - s, s - 3, 1.4); } else { ell(x, q + s / 2, y + hh - 4 - s / 2, s / 2, s / 2); x.fill(); x.fillStyle = 'rgba(255,255,255,.4)'; ell(x, q + s * .36, y + hh - 4 - s * .7, s * .15, s * .12); x.fill(); } q += s + 2.4; } } }
      L.slice(0, 3).forEach((id, i) => { x.save(); x.translate(X0 + 13 + i * 22, top); prop(x, id, 1, Math.min(3, sc.band), 0, .62); x.restore(); });
      if (A > 6.5) { // つくえ（まどの右がわ）と、かばん
        const X = 166, y = WALL - 66; sh(X, 96); wood(x, X + 4, y, 6, 74, '#9a6b40', r, 1); wood(x, X + 84, y, 6, 74, '#9a6b40', r, 1); wood(x, X + 54, y + 4, 30, 34, '#b1804e', r); x.fillStyle = '#5f3e24'; ell(x, X + 69, y + 14, 2, 2); x.fill(); ell(x, X + 69, y + 30, 2, 2); x.fill(); wood(x, X, y - 5, 96, 6, '#c0905a', r); x.strokeStyle = '#4c6a75'; x.lineWidth = 2; x.beginPath(); x.moveTo(X + 80, y - 5); x.lineTo(X + 76, y - 34); x.lineTo(X + 60, y - 42); x.stroke(); x.fillStyle = '#4c6a75'; x.beginPath(); x.moveTo(X + 66, y - 48); x.lineTo(X + 50, y - 42); x.lineTo(X + 57, y - 32); x.fill(); ell(x, X + 80, y - 6, 8, 2); x.fill(); ['#c8553c', '#e9dcc3', '#3f6f8f', '#e0ad49'].forEach((q, i) => { x.fillStyle = q; x.fillRect(X + 8 + i * 5.2, y - 29 - i % 2 * 3, 4.8, 24 + i % 2 * 3); }); }
      if (A > 6.5 && A < 12.4) randoseru(x, -22 - 20, WALL + 4, .92); if (A >= 12.4) { x.save(); x.translate(-42, WALL + 5); x.fillStyle = '#2f4358'; rr(x, -15, -22, 32, 22, 5); x.fill(); x.fillStyle = '#e9dcc3'; x.fillRect(-15, -13, 32, 2.4); x.strokeStyle = '#22323f'; x.lineWidth = 2; x.beginPath(); x.arc(1, -22, 9, Math.PI, 0); x.stroke(); x.restore(); }
    }
    // つりランプ
    x.strokeStyle = '#4a3526'; x.lineWidth = 1; x.beginPath(); x.moveTo(4, RY0); x.lineTo(4, -236); x.stroke();
  }
  function randoseru(x, X, Y, s) { x.save(); x.translate(X, Y); x.scale(s, s); x.fillStyle = 'rgba(50,24,8,.25)'; ell(x, 4, 1, 20, 4); x.fill(); const g = x.createLinearGradient(-14, -34, 16, 0); g.addColorStop(0, '#c9694c'); g.addColorStop(.5, '#a3452f'); g.addColorStop(1, '#6f2a1c'); x.fillStyle = g; rr(x, -15, -33, 30, 33, 6); x.fill(); x.fillStyle = 'rgba(255,220,190,.25)'; rr(x, -13, -32, 26, 24, 6); x.fill(); x.strokeStyle = 'rgba(255,230,200,.6)'; x.lineWidth = .7; x.setLineDash([1.6, 1.2]); rr(x, -12.5, -31, 25, 22, 5); x.stroke(); x.setLineDash([]); x.fillStyle = '#e3c26a'; rr(x, -2.5, -11, 5, 5, 1.4); x.fill(); x.restore(); }
  // ---- あそび道具（足もとが 0,0。b＝年ごろ） ----
  function prop(x, id, big, b, t, s) {
    x.save(); s = s || 1; x.scale(s, s); const sph = (X, Y, r, c) => { const g = x.createRadialGradient(X - r * .35, Y - r * .4, r * .1, X, Y, r); g.addColorStop(0, shade(c, .55)); g.addColorStop(.5, c); g.addColorStop(1, shade(c, -.38)); x.fillStyle = g; ell(x, X, Y, r, r); x.fill(); };
    if (id === 'ball') { const r = [7, 9, 10, 12][b]; sph(0, -r, r, b === 3 ? '#d9742e' : '#e25a44'); x.strokeStyle = b === 3 ? '#4a2412' : '#fff3df'; x.lineWidth = r * .1; x.save(); ell(x, 0, -r, r, r); x.clip(); x.translate(0, -r); x.rotate(t * 3); x.beginPath(); x.moveTo(-r, 0); x.lineTo(r, 0); x.moveTo(0, -r); x.lineTo(0, r); x.moveTo(-r, -r); x.quadraticCurveTo(0, 0, -r, r); x.moveTo(r, -r); x.quadraticCurveTo(0, 0, r, r); x.stroke(); x.restore(); }
    if (id === 'draw') { x.save(); x.rotate(-.06); x.fillStyle = 'rgba(50,28,12,.25)'; x.fillRect(-13, -25, 30, 25); x.fillStyle = '#fffdf6'; x.fillRect(-15, -26, 30, 25); x.save(); x.beginPath(); x.rect(-15, -26, 30, 25); x.clip(); x.translate(-15, -26); (kidArt[Math.min(2, b)] || kidArt[2])(x, 30, 25); x.restore(); x.restore(); ['#e2603c', '#efc24f', '#3f79b5'].forEach((c, i) => { x.save(); x.translate(20 + i * 3.2, -1.4); x.rotate(-1.2 + i * .3); x.fillStyle = c; rr(x, 0, -1.3, 9, 2.6, 1); x.fill(); x.restore(); }); }
    if (id === 'build') { if (b < 2) { const C = ['#e98b6c', '#76a99a', '#efc24f', '#7fa8cf', '#c98bb0', '#e98b6c']; [[-15, 0], [-4, 0], [7, 0], [-10, 1], [1, 1], [-4, 2]].forEach(([X, l], i) => { const Y = -11 * (l + 1); x.fillStyle = C[i]; x.fillRect(X, Y, 10.4, 10.4); x.fillStyle = shade(C[i], .35); x.beginPath(); x.moveTo(X, Y); x.lineTo(X + 2.6, Y - 2.6); x.lineTo(X + 13, Y - 2.6); x.lineTo(X + 10.4, Y); x.fill(); x.fillStyle = shade(C[i], -.28); x.beginPath(); x.moveTo(X + 10.4, Y); x.lineTo(X + 13, Y - 2.6); x.lineTo(X + 13, Y + 7.8); x.lineTo(X + 10.4, Y + 10.4); x.fill(); }); } else { x.fillStyle = '#c69a5f'; x.beginPath(); x.moveTo(-18, 0); x.lineTo(18, 0); x.lineTo(14, -14); x.lineTo(-14, -14); x.fill(); x.fillStyle = '#8f6236'; x.fillRect(-18, -2, 36, 3); x.fillStyle = '#d8573f'; x.beginPath(); x.moveTo(-17, -14); x.lineTo(0, -28); x.lineTo(17, -14); x.fill(); x.fillStyle = shade('#d8573f', -.25); x.beginPath(); x.moveTo(0, -28); x.lineTo(17, -14); x.lineTo(6, -14); x.fill(); x.fillStyle = '#fff3d8'; x.fillRect(-10, -11, 6, 6); x.fillStyle = '#5b7f94'; rr(x, 3, -12, 7, 12, 1); x.fill(); } }
    if (id === 'nature') { x.fillStyle = '#a9643c'; x.beginPath(); x.moveTo(-9, -11); x.lineTo(9, -11); x.lineTo(6.5, 0); x.lineTo(-6.5, 0); x.fill(); x.fillStyle = '#c27a4c'; rr(x, -10, -14, 20, 4, 1.4); x.fill(); x.strokeStyle = '#4d7d3a'; x.lineWidth = 1.4; [[-9, -28, '#6ea653'], [0, -36, '#86bd62'], [9, -27, '#5c9447']].forEach(([X, Y, c]) => { x.beginPath(); x.moveTo(0, -13); x.quadraticCurveTo(X * .2, Y * .6, X, Y); x.stroke(); x.fillStyle = c; ell(x, X * 1.05, Y, 6, 3.4, X * .09 - .6); x.fill(); }); const f = Math.abs(Math.sin(t * 9)), X = 17 + Math.sin(t * 1.3) * 9, Y = -40 + Math.sin(t * 2.1) * 6; x.fillStyle = '#f0b43c'; for (const q of [-1, 1]) { ell(x, X + q * 3.4 * (.35 + f * .65), Y - 1.6, 3.8 * (.35 + f * .65), 4.6, q * .5); x.fill(); ell(x, X + q * 2.6 * (.35 + f * .65), Y + 3, 2.6 * (.35 + f * .65), 3, 0); x.fill(); } x.fillStyle = '#4a2c1c'; ell(x, X, Y, .8, 4); x.fill(); }
    if (id === 'music') { if (b === 0) { x.save(); x.translate(0, -8); x.rotate(Math.sin(t * 14) * .3); x.strokeStyle = '#efe0c4'; x.lineWidth = 2.6; x.beginPath(); x.moveTo(0, 6); x.lineTo(0, -8); x.stroke(); sph(0, -13, 6.5, '#e98b6c'); x.restore(); } else if (b === 1) { x.fillStyle = '#c8553c'; x.beginPath(); x.moveTo(-14, -15); x.lineTo(-12, 0); x.quadraticCurveTo(0, 5, 12, 0); x.lineTo(14, -15); x.fill(); x.strokeStyle = '#f3d48a'; x.lineWidth = 1; x.beginPath(); for (let i = 0; i < 8; i++) x.lineTo(-13 + i * 3.7, i % 2 ? -1 : -13); x.stroke(); x.fillStyle = '#fff5e2'; ell(x, 0, -15, 14, 4.6); x.fill(); x.strokeStyle = '#d9b27c'; x.lineWidth = 1.4; x.stroke(); } else if (b === 2) { x.fillStyle = '#44566c'; rr(x, -22, -10, 44, 10, 2); x.fill(); x.fillStyle = '#fffdf6'; x.fillRect(-20, -8, 40, 8); x.strokeStyle = '#a9a49a'; x.lineWidth = .4; x.fillStyle = '#22262e'; for (let i = 0; i < 12; i++) { x.beginPath(); x.moveTo(-20 + i * 3.35, -8); x.lineTo(-20 + i * 3.35, 0); x.stroke(); if (![2, 6, 9].includes(i)) x.fillRect(-17.6 + i * 3.35, -8, 1.8, 4.8); } } else { x.save(); x.rotate(.1); x.fillStyle = '#5b3420'; x.fillRect(-2, -72, 4, 46); x.fillStyle = '#3c2214'; x.fillRect(-3, -80, 6, 9); const g = x.createRadialGradient(-4, -20, 2, 0, -14, 20); g.addColorStop(0, '#f0b264'); g.addColorStop(1, '#a45a22'); x.fillStyle = g; ell(x, 0, -28, 10, 9); x.fill(); ell(x, 0, -13, 14, 13); x.fill(); x.fillStyle = '#4a2814'; ell(x, 0, -22, 4, 4); x.fill(); x.strokeStyle = '#f7ead0'; x.lineWidth = .4; for (let i = -1; i < 2; i++) { x.beginPath(); x.moveTo(i, -72); x.lineTo(i * 1.4, -8); x.stroke(); } x.restore(); } }
    if (id === 'book') { x.fillStyle = 'rgba(50,28,12,.25)'; ell(x, 0, 0, 17, 3); x.fill(); for (const q of [-1, 1]) { x.fillStyle = ['#e98b6c', '#e98b6c', '#3f6f8f', '#6d4a63'][b]; x.beginPath(); x.moveTo(0, -1); x.lineTo(q * 17, -6); x.lineTo(q * 17, -23); x.lineTo(0, -18); x.fill(); x.fillStyle = q < 0 ? '#fffaf0' : '#f2e8d4'; x.beginPath(); x.moveTo(0, -2.4); x.quadraticCurveTo(q * 8, -9, q * 15.6, -7); x.lineTo(q * 15.6, -23.4); x.quadraticCurveTo(q * 8, -25, 0, -19); x.fill(); } if (b < 2) { x.fillStyle = '#efc24f'; ell(x, -8, -16, 4, 4); x.fill(); x.fillStyle = '#76a99a'; x.beginPath(); x.moveTo(4, -9); x.lineTo(9, -20); x.lineTo(14, -9.6); x.fill(); } else { x.strokeStyle = '#a99c84'; x.lineWidth = .5; for (let i = 0; i < 5; i++) for (const q of [-1, 1]) { x.beginPath(); x.moveTo(q * 2.6, -16.4 + i * 2.7); x.quadraticCurveTo(q * 8, -21 + i * 2.7, q * 13.6, -20 + i * 2.7); x.stroke(); } } }
    if (id === 'cook') { const g = x.createLinearGradient(-14, 0, 14, 0); g.addColorStop(0, '#f2f4f2'); g.addColorStop(.5, '#b9c3c6'); g.addColorStop(1, '#7e8b91'); x.fillStyle = g; x.beginPath(); x.moveTo(-15, -13); x.quadraticCurveTo(-13, 0, 0, 0); x.quadraticCurveTo(13, 0, 15, -13); x.fill(); x.fillStyle = b > 1 ? '#fffdf6' : '#f3d48a'; ell(x, 0, -13, 15, 4.4); x.fill(); if (b === 2) for (const X of [-6, 6]) { x.fillStyle = '#fffdf8'; x.beginPath(); x.moveTo(X, -27); x.quadraticCurveTo(X + 9, -15, X + 6, -13); x.lineTo(X - 6, -13); x.quadraticCurveTo(X - 9, -15, X, -27); x.fill(); x.fillStyle = '#2f3b32'; x.fillRect(X - 3, -18, 6, 5); } if (b === 3) { ['#e2603c', '#6ea653', '#efc24f', '#e98b6c'].forEach((c, i) => { x.fillStyle = c; ell(x, -8 + i * 5.4, -14.6 - i % 2 * 2, 3.8, 2.8, i); x.fill(); }); steam(x, 0, -20, t, 1); } x.strokeStyle = '#8f6236'; x.lineWidth = 2.2; x.lineCap = 'round'; x.save(); x.translate(8, -14); x.rotate(Math.sin(t * 5) * .16); x.beginPath(); x.moveTo(0, 0); x.lineTo(9, -16); x.stroke(); x.restore(); }
    if (id === 'star') { if (b < 2) { for (let i = 0; i < 3; i++) { const X = -14 + i * 14, Y = -34 + (i % 2) * 8 + Math.sin(t * 1.6 + i) * 2.4; x.fillStyle = ['#efc24f', '#f7e3a0', '#e98b6c'][i]; if (i === 1) { x.beginPath(); x.arc(X, Y, 7, .6, 5.2); x.quadraticCurveTo(X - 1, Y, X + 5.8, Y + 4); x.fill(); } else { x.beginPath(); for (let j = 0; j < 10; j++) { const a = j * Math.PI / 5 - Math.PI / 2, q = j % 2 ? 2.4 : 5.6; x.lineTo(X + Math.cos(a) * q, Y + Math.sin(a) * q); } x.fill(); } } } else { x.strokeStyle = '#5b4030'; x.lineWidth = 2; for (const q of [-13, 0, 13]) { x.beginPath(); x.moveTo(0, -34); x.lineTo(q, 0); x.stroke(); } x.save(); x.translate(0, -37); x.rotate(-.5); const g = x.createLinearGradient(0, -6, 0, 6); g.addColorStop(0, '#f4f1ea'); g.addColorStop(1, '#8b9aa8'); x.fillStyle = g; rr(x, -18, -5, 40, 10, 2); x.fill(); x.fillStyle = '#33475c'; x.fillRect(18, -6, 5, 12); x.fillRect(-23, -2.4, 6, 4.8); x.restore(); } }
    x.restore();
  }
  function steam(x, X, Y, t, s) { x.save(); x.lineCap = 'round'; for (let i = 0; i < 3; i++) { const u = (t * .45 + i / 3) % 1; x.strokeStyle = `rgba(255,255,255,${Math.sin(u * Math.PI) * .55})`; x.lineWidth = 2.6 * s; x.beginPath(); const q = X + (i - 1) * 4 * s, y = Y - u * 16 * s; x.moveTo(q, y); x.bezierCurveTo(q + 3 * Math.sin(t * 2 + i), y - 4 * s, q - 3 * Math.sin(t * 2 + i), y - 8 * s, q + 1, y - 12 * s); x.stroke(); } x.restore(); }
  function table(x, X, Y, w, t, band) { soft(x, X, Y + 1, w * .62, 7, .5); x.fillStyle = '#6f4526'; for (const q of [-1, 1]) { x.fillRect(X + q * w * .40 - 2.6, Y - 24, 5.2, 24); } const g = x.createLinearGradient(X - w / 2, Y - 34, X + w / 2, Y - 20); g.addColorStop(0, '#dba56a'); g.addColorStop(.5, '#bd8148'); g.addColorStop(1, '#94602f'); x.fillStyle = '#7d4f2a'; ell(x, X, Y - 24, w / 2, 8.6); x.fill(); x.fillStyle = g; ell(x, X, Y - 27, w / 2, 8.4); x.fill(); x.strokeStyle = 'rgba(110,64,28,.35)'; x.lineWidth = .5; for (let i = 1; i < 4; i++) { ell(x, X - 4, Y - 27, w / 2 * i / 4, 8.4 * i / 4); x.stroke(); }
    const bowl = (bx, by, r, c, f) => { x.fillStyle = 'rgba(60,28,10,.3)'; ell(x, bx + 2, by + 1, r, r * .34); x.fill(); x.fillStyle = c; x.beginPath(); x.moveTo(bx - r, by - r * .85); x.quadraticCurveTo(bx - r * .7, by, bx, by); x.quadraticCurveTo(bx + r * .7, by, bx + r, by - r * .85); x.fill(); x.fillStyle = shade(c, .3); ell(x, bx, by - r * .85, r, r * .34); x.fill(); x.fillStyle = f; ell(x, bx, by - r * .92, r * .86, r * .28); x.fill(); }; bowl(X - w * .27, Y - 25, 6.4, '#46708a', '#fffdf6'); bowl(X + w * .26, Y - 25, band < 2 ? 5.6 : 6.4, '#d8674c', '#fffdf6'); bowl(X - w * .06, Y - 23.4, 5, '#4a2c1c', '#c98a4a'); bowl(X + w * .10, Y - 28.5, 7, '#f1e8d8', '#e79a4a'); x.fillStyle = '#6ea653'; ell(x, X + w * .08, Y - 35.6, 2.6, 1.4, .4); x.fill(); steam(x, X - w * .27, Y - 34, t, .7); steam(x, X + w * .26, Y - 34, t + .4, .7); }
  function futon(x, X, Y, w, dir, over, c, t) { // over: かけ布団のほう
    if (!over) { soft(x, X, Y + 6, w * .60, 15, .45); const hh = clamp(w * .30, 27, 40), q = 7; x.fillStyle = '#d9c8a8'; rr(x, X - w / 2 - 2, Y + 2 - hh * .3, w + 4, hh * .3 + 8, 6); x.fill(); const g = x.createLinearGradient(0, Y - hh, 0, Y + 5); g.addColorStop(0, '#f3e9d6'); g.addColorStop(.5, '#fffdf6'); g.addColorStop(1, '#efe3cc'); x.fillStyle = g; x.beginPath(); x.moveTo(X - w / 2 + q, Y - hh + 4); x.lineTo(X + w / 2 - q, Y - hh + 4); x.quadraticCurveTo(X + w / 2, Y - hh + 5, X + w / 2 + 1, Y - 2); x.quadraticCurveTo(X + w / 2 + 1, Y + 6, X + w / 2 - 5, Y + 6); x.lineTo(X - w / 2 + 5, Y + 6); x.quadraticCurveTo(X - w / 2 - 1, Y + 6, X - w / 2 - 1, Y - 2); x.quadraticCurveTo(X - w / 2, Y - hh + 5, X - w / 2 + q, Y - hh + 4); x.fill(); x.strokeStyle = 'rgba(150,120,80,.22)'; x.lineWidth = .7; x.beginPath(); x.moveTo(X - w / 2 + 6, Y - 1); x.quadraticCurveTo(X, Y + 1, X + w / 2 - 6, Y - 1); x.stroke(); }
    else { const w2 = w * .69, X0 = X + dir * (w * .5 - w2 * .5) , b = Math.sin(t * 1.7) * .8; const g = x.createLinearGradient(0, Y - 26, 0, Y + 8); g.addColorStop(0, shade(c, .3)); g.addColorStop(.6, c); g.addColorStop(1, shade(c, -.25)); x.fillStyle = g; x.beginPath(); x.moveTo(X0 - w2 / 2, Y + 7); x.bezierCurveTo(X0 - w2 / 2 - 4, Y - 8, X0 - w2 / 2, Y - 21 - b, X0 - w2 * .2, Y - 21 - b); x.bezierCurveTo(X0 + w2 * .1, Y - 23 - b, X0 + w2 * .3, Y - 18, X0 + w2 / 2 + 2, Y - 12); x.quadraticCurveTo(X0 + w2 / 2 + 5, Y - 2, X0 + w2 / 2, Y + 7); x.closePath(); x.fill(); x.save(); x.clip(); x.fillStyle = 'rgba(255,255,255,.30)'; for (let i = 0; i < 7; i++) for (let j = 0; j < 3; j++) { ell(x, X0 - w2 * .44 + i * w2 * .15 + (j % 2) * 4, Y - 15 + j * 8, 2, 1.7); x.fill(); } x.fillStyle = '#fff8ea'; const ex = X0 - dir * w2 / 2; x.beginPath(); x.moveTo(ex - dir * 5, Y - 30); x.lineTo(ex + dir * 9, Y - 30); x.quadraticCurveTo(ex + dir * 7, Y - 8, ex + dir * 10, Y + 9); x.lineTo(ex - dir * 5, Y + 9); x.fill(); x.restore(); } }
  // =====================================================================
  // 7) 外の道（はじまりの画面と、さいごの場面）
  // =====================================================================
  const HILLS = {}; function hill(se) { if (HILLS[se]) return HILLS[se]; const c = cvs(900, 300), x = c.getContext('2d'), r = rng(se + 9); const G = GR[se]; [['#8fb0b8', 70, 60], [shade(BUSH[se], .16), 130, 44], [shade(G[1], .1), 190, 26]].forEach(([q, y, a], i) => { x.fillStyle = q; x.beginPath(); x.moveTo(0, 300); for (let X = 0; X <= 900; X += 10) x.lineTo(X, y + Math.sin(X / 900 * TAU * (i + 1) + i * 2) * a * .55 + Math.sin(X / 900 * TAU * 3) * a * .22); x.lineTo(900, 300); x.fill(); }); for (let i = 0; i < 8; i++) { const X = 40 + i * 112 + r() * 30, Y = 206; x.fillStyle = '#f6ead6'; x.fillRect(X, Y - 20, 30, 20); x.fillStyle = ['#a8553c', '#5b7486', '#8d6a4c'][i % 3]; x.beginPath(); x.moveTo(X - 5, Y - 19); x.lineTo(X + 15, Y - 34); x.lineTo(X + 35, Y - 19); x.fill(); x.fillStyle = '#7d9fb0'; x.fillRect(X + 5, Y - 14, 7, 7); x.fillRect(X + 18, Y - 14, 7, 7); } return HILLS[se] = c; }
  function outdoor(x, view, hour, sea, scr, t) {
    const [vx, vy, vw, vh] = view, sk = grad(SKY, hour), g = x.createLinearGradient(0, vy, 0, -46); g.addColorStop(0, sk[0]); g.addColorStop(1, sk[1]); x.fillStyle = g; x.fillRect(vx, vy, vw, vh); sun(x, vx, vy, vw, -60, hour); cloud(x, vx, vy, vw, t, hour);
    const s0 = ((Math.floor(sea) % 4) + 4) % 4, s1 = (s0 + 1) % 4, f = ss((sea - Math.floor(sea) - .55) / .45); const each = fn => { fn(s0); if (f > .01) { x.globalAlpha = f; fn(s1); x.globalAlpha = 1; } };
    each(se => { const W0 = 520; let X = -((scr * .16) % W0) - W0; while (X < vx + vw) { if (X + W0 > vx) x.drawImage(hill(se), X, -128, W0, 172); X += W0; } });
    each(se => { const G = GR[se], q = x.createLinearGradient(0, -40, 0, 40); q.addColorStop(0, G[1]); q.addColorStop(1, G[0]); x.fillStyle = q; x.fillRect(vx, -36, vw, 80); }); each(se => { const st = 150; for (let i = Math.floor((vx + scr * .72) / st) - 1; i < (vx + vw + scr * .72) / st + 1; i++) { const X = i * st - scr * .72 + ((i * 53) % 40); soft(x, X + 14, -22, 46, 7, .42); x.drawImage(tree(se), X - 74, -190, 150, 168); } });
    // 道
    const p = x.createLinearGradient(0, -14, 0, 30); p.addColorStop(0, '#cdb48c'); p.addColorStop(1, '#e6d3ab'); x.fillStyle = p; x.beginPath(); x.moveTo(vx, -13); for (let X = vx; X <= vx + vw + 8; X += 8) x.lineTo(X, -13 + Math.sin((X + scr) * .05) * 1.2); x.lineTo(vx + vw + 8, 19); for (let X = vx + vw + 8; X >= vx; X -= 8) x.lineTo(X, 19 + Math.sin((X + scr) * .043) * 1.6); x.fill(); x.fillStyle = 'rgba(120,84,44,.28)'; for (let i = Math.floor((vx + scr) / 13); i < (vx + vw + scr) / 13; i++) { ell(x, i * 13 - scr, -9 + (i * 37 % 26), 1.6, .8); x.fill(); }
    each(se => { const G = GR[se]; x.strokeStyle = shade(G[1], -.12); x.lineWidth = 1.1; x.beginPath(); for (let i = Math.floor((vx + scr) / 4.2); i < (vx + vw + scr) / 4.2; i++) { const X = i * 4.2 - scr, h = 4 + (i * 71 % 7), Y = 20 + (i * 31 % 5); x.moveTo(X, Y); x.lineTo(X + Math.sin(t * 1.4 + i) * 1.4, Y - h * .7); } x.stroke(); });
    return { s0, f };
  }
  function sun(x, vx, vy, vw, hz, h) { h = (h % 24 + 24) % 24; const u = (h - 5.5) / 13; if (u > -.05 && u < 1.05) { const X = vx + vw * lerp(.06, .94, u), Y = hz - Math.sin(clamp(u, 0, 1) * Math.PI) * (hz - vy) * .78; const g = x.createRadialGradient(X, Y, 2, X, Y, 46); g.addColorStop(0, 'rgba(255,252,228,1)'); g.addColorStop(.16, 'rgba(255,240,180,.95)'); g.addColorStop(.24, 'rgba(255,226,150,.35)'); g.addColorStop(1, 'rgba(255,220,150,0)'); x.fillStyle = g; x.fillRect(X - 46, Y - 46, 92, 92); } const n = nightOf(h); if (n > .1) { const X = vx + vw * .74, Y = vy + 34; x.globalAlpha = n; x.fillStyle = '#fbf3d2'; ell(x, X, Y, 9, 9); x.fill(); x.fillStyle = 'rgba(214,200,160,.5)'; ell(x, X + 3, Y + 1, 2, 2.4); x.fill(); x.fillStyle = '#fff'; for (let i = 0; i < 26; i++) { ell(x, vx + (i * 67 % 100) / 100 * vw, vy + 6 + (i * 41 % 70), .5 + i % 3 * .25, .5 + i % 3 * .25); x.fill(); } x.globalAlpha = 1; } }
  function cloud(x, vx, vy, vw, t, h) { x.fillStyle = `rgba(255,255,255,${.75 * (1 - nightOf(h) * .85)})`; for (let i = 0; i < 4; i++) { const X = vx + ((i * 91 + t * 3) % (vw + 90)) - 45, Y = vy + 34 + (i * 29 % 46); x.beginPath(); x.ellipse(X, Y, 17, 6, 0, 0, TAU); x.ellipse(X - 8, Y - 4, 8, 7, 0, 0, TAU); x.ellipse(X + 5, Y - 6, 10, 9, 0, 0, TAU); x.fill(); } }
  function leaves(x, vx, vy, vw, vh, se, t, n, al) { const c = SEA[se]; x.save(); for (let i = 0; i < n; i++) { const sp = se === 3 ? 13 : 19, X = vx + (((i * 73.7 + t * (7 + i % 5) + Math.sin(t * 1.2 + i) * 9) % vw) + vw) % vw, Y = vy + ((i * 47.3 + t * (sp + i % 7)) % vh); x.globalAlpha = al * .9; if (se === 3) { x.fillStyle = '#fff'; ell(x, X, Y, 1.4 + i % 3 * .5, 1.4 + i % 3 * .5); x.fill(); } else if (se !== 1) { x.fillStyle = c[i % 3]; ell(x, X, Y, 2.6, 1.6 * Math.abs(Math.cos(t * 2 + i)) + .4, t * 1.4 + i); x.fill(); } } x.restore(); }
  // =====================================================================
  // 8) 人：いっしょにくらすおとなと、その子の見た目
  // =====================================================================
  const SK = ['#f6cfae', '#f2c49f', '#e8b48c'], HC = ['#33241f', '#4a3023', '#5e3d29', '#2a2326'];
  const AD = {
    ma: { nm: 'お母さん', H: 158, age: 33, hair: 'bob', hc: '#43302a', top: '#c97f5e', bot: '#5a6474', pat: 'cardi', pc: '#f7efdf' }, fa: { nm: 'お父さん', H: 171, age: 35, hair: 'short', hc: '#2f2522', top: '#5f8296', bot: '#6b5a48', wide: 1.12 },
    mb: { nm: 'お母さん', H: 161, age: 34, hair: 'tail', hc: '#6a452f', top: '#6f9079', bot: '#46505f' }, fb: { nm: 'お父さん', H: 174, age: 34, hair: 'spiky', hc: '#4a3528', top: '#c39a4c', bot: '#4b5a4c', wide: 1.08, glass: '#3a3030' },
    ba: { nm: 'おばあちゃん', H: 151, age: 66, hair: 'bun', hc: '#b9b4ae', top: '#9a7390', bot: '#5d5560', glass: '#7a5a3a', wr: 1 }, ji: { nm: 'おじいちゃん', H: 164, age: 69, hair: 'bald', hc: '#dcd8d2', top: '#7a8560', bot: '#6a5f52', wr: 1, beard: 1, wide: 1.06 },
    fr: { nm: '近所の友だち', H: 160, age: 36, hair: 'long', hc: '#523628', top: '#d2a04a', bot: '#5d6f7e' } };
  for (const k in AD) { const a = AD[k]; a.skin = k === 'fb' || k === 'ji' ? SK[1] : SK[0]; a.d = dims(18, a.H, a); a.ha = 1; a.sleeve = 'long'; a.shoe = '#e8ddcb'; }
  const PALT = ['#e07a52', '#4f8fa6', '#e3aa3c', '#6fa07a', '#b7718f', '#6b7fb5'];
  function outfit(k, age, sea, act) { const o = { age, skin: SK[k.sk], hc: HC[k.hc], hair: k.hair, eye: k.eye, ha: ip([0, .4, 1.2, 2.5, 5], [.05, .16, .45, .8, 1], age), top: PALT[k.pal], bot: '#5a6b80', pat: k.pat, pc: '#fff2d6', shoe: '#fdf6e6', sleeve: 'long' }; const su = Math.round(sea) % 4 === 1;
    if (age < 1.05) { const c = ['#8fbcd0', '#93c2a0', '#ecc25e', '#a99bd0'][k.pal % 4]; o.top = c; o.bot = c; o.pat = ''; } else if (age < 5) { o.shorts = su; o.sleeve = su ? 'short' : 'long'; o.bot = ['#6a7f96', '#8a7350', '#7a8f6c'][k.pal % 3]; } else if (age < 12.4) { o.shorts = su || k.pal % 2 === 0; o.sleeve = su ? 'short' : 'long'; o.top = PALT[(k.pal + 2 + Math.floor(age / 2)) % 6]; o.bot = ['#46566b', '#7a6244'][k.pal % 2]; }
    else if ((age < 15 || (age > 16.5 && age < 17.8)) && act !== 'sleep') { o.top = '#33445c'; o.bot = age > 16 ? '#6b7078' : '#33445c'; o.pat = 'uni'; o.pc = ['#a8413a', '#3f7a6a', '#7a5a94'][k.pal % 3]; } else { o.top = PALT[(k.pal + 4) % 6]; o.bot = '#414b5c'; o.pat = age > 17.8 ? '' : 'stripe'; o.pc = '#fff2d6'; o.shoe = '#f2eee4'; } if (act === 'sleep' && age >= 1.05) { o.top = '#a9bfd6'; o.bot = '#a9bfd6'; o.pat = 'stripe'; o.pc = '#dfe9f3'; o.sleeve = 'long'; o.shorts = 0; } return o; }
  // =====================================================================
  // 9) 場面：だれが、どこで、どんな姿勢でいるか
  // =====================================================================
  const lyO = (d, r) => ({ hx: 0, hy: 0, rot: r === undefined ? -1.42 : r, yaw: .12, kN: -1, kF: 1, eN: 1, eF: -1 });
  const wave = (t, f, a, p) => Math.sin(t * f + (p || 0)) * a, mE = (...a) => Object.assign({}, ...a);
  const eMix = (a, b, u) => { const r = {}; for (const k in EX.calm) r[k] = lerp(a[k], b[k], u); return r; };
  function kLie(d, t, f) { return mk(d, lyO(d), Q => { const r = { hN: [Q.s[0] - d.H * .20, Q.s[1] - d.H * .06 + wave(t, 1.3, .6)], hF: [Q.s[0] + d.H * .20, Q.s[1] - d.H * .05 + wave(t, 1.1, .6, 1)], fN: [-d.H * .15, d.leg * .72 + wave(t, 1.6, .8)], fF: [d.H * .15, d.leg * .74 + wave(t, 1.6, .8, 2)] }; if (f) f(Q, r); return r; }); }
  const sitO = d => ({ hy: -d.lr * 1.3, lf: 1, yaw: .5, kN: 1, kF: 1, tor: .04 });
  function kSit(d, t, o, f) { return mk(d, mE(sitO(d), o), (Q, r0) => { const r = { fN: [d.leg * .66, -d.lr * .8], fF: [d.leg * .74, -d.lr * .9], hN: [Q.s[0] + d.arm * .42, -d.lr * 2.2], hF: [Q.s[0] + d.arm * .56, -d.lr * 2.4] }; if (f) f(Q, r); return r; }); }
  function kStand(d, t, o, f) { return mk(d, mE({ yaw: .45, hy: -d.leg * .985 - d.lr * .5 }, o), (Q, r0) => { const r = { hN: [Q.sN[0] - d.arm * .06, Q.s[1] + d.arm * .92], hF: [Q.sF[0] + d.arm * .10, Q.s[1] + d.arm * .92], fN: [-d.hw * .6, -d.lr * .5], fF: [d.hw * .75, -d.lr * .5] }; if (f) f(Q, r); return r; }); }
  function aSeiza(d, t, o, f) { return mk(d, mE({ hy: -d.leg * .28, tor: .10, yaw: .5, kN: 1, kF: 1, lf: 1, nk: .16 }, o), (Q, r0) => { const r = { fN: [-d.leg * .10, -d.lr * .8], fF: [-d.leg * .02, -d.lr * 1.2], hN: [d.leg * .30, -d.leg * .24], hF: [d.leg * .36, -d.leg * .25] }; if (f) f(Q, r); return r; }); }
  function kWalk(d, ph, o, f) { const st = d.leg * .34, up = d.leg * .13; return mk(d, mE({ yaw: .72, hy: -d.leg * (.955 + .018 * Math.cos(ph * 2)) - d.lr * .5, tor: .04 }, o), (Q, r0) => { const L = q => { const a = ph + q, s = Math.sin(a), c = Math.cos(a); return [s * st, -d.lr * .5 - Math.max(0, c) * up]; }; const r = { fN: L(0), fF: L(Math.PI), hN: [Q.s[0] - Math.sin(ph) * d.arm * .5 + d.arm * .06, Q.s[1] + d.arm * .86], hF: [Q.s[0] + Math.sin(ph) * d.arm * .5 + d.arm * .12, Q.s[1] + d.arm * .86] }; if (f) f(Q, r); return r; }); }
  const posOf = sc => sc.age < 1 / 12 * sc.k.mm.sit ? 'lie' : sc.age < Math.max(.95, sc.k.mm.pull / 12) ? 'sit' : 'stand';
  const L2 = (a, b, u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u)];
  // その子のサイン（need＝いまのねがい）。sg＝サインの強さ 0〜1
  function kidSign(sc, d, t, pos, sg) {
    const n = sc.need, B = sc.band, am = lerp(.5, 1.1, sc.k.tr[0]) , yawn = n === 'sleep' ? ss(1 - Math.abs(((t % 4.6) - 3.6) / .8)) : 0; const q = sc.k.quirk, qk = q.need === n; const qp = (Q, r, far) => { if (!qk) return; const X = Q.h[0], hh = d.hh; r.hF = q.i === 0 ? [X + hh * .46, Q.h[1] + hh * .12 + wave(t, 5, hh * .02)] : q.i === 1 ? [X + hh * .20, Q.h[1] - hh * .26 + wave(t, 5, hh * .03)] : [X + hh * .36, Q.h[1] + hh * .24]; };
    const E = EX, cryB = B === 0 && n !== 'space' && n !== 'play' ? ss(((t + 1) % 5.4 - 3.2) / .5) * (1 - ss(((t + 1) % 5.4 - 5) / .4)) : 0; let e = E.calm, p, rub = wave(t, 7, d.hh * .035);
    const yw = { mo: yawn * .9, eo: lerp(.34, .05, yawn), bo: .3 + yawn * .4 };
    if (n === 'sleep') e = mE(E.sleepy, yw); if (n === 'eat') e = mE(E.hungry, { mo: .16 + .14 * Math.abs(Math.sin(t * 3.4)), gx: B ? 1.2 : 0 }); if (n === 'play') e = mE(E.joy, { es: B === 3 ? .2 : .5, mo: B === 3 ? .1 : .5 }); if (n === 'talk') e = B > 1 ? mE(E.down) : mE(E.down, { mo: .2, tr: .5 }); if (n === 'space') e = E.focus; if (n === 'care') e = E.uneasy; if (cryB > 0) e = eMix(mE(E.calm, e), E.cry, cryB);
    if (pos === 'lie') p = kLie(d, t, (Q, r) => { const hh = d.hh; if (n === 'sleep') { r.hN = [Q.h[0] - hh * .24 + rub, Q.h[1] + hh * .08 + rub * .6]; r.fN[1] -= 1; } if (n === 'eat') r.hN = [Q.m[0] - hh * .07 + wave(t, 3.4, .5), Q.m[1] + hh * .05]; if (n === 'play') { r.hN = [Q.s[0] - d.H * .19, Q.s[1] - d.H * (.10 + .13 * am * Math.sin(t * 7))]; r.hF = [Q.s[0] + d.H * .19, Q.s[1] - d.H * (.10 - .13 * am * Math.sin(t * 7))]; r.fN[1] += wave(t, 6, d.leg * .14); r.fF[1] -= wave(t, 6, d.leg * .14); } if (n === 'talk') { r.hN = [Q.s[0] - d.H * .10 + wave(t, 2, 1.4), Q.s[1] - d.H * .36]; r.hF = [Q.s[0] + d.H * .14 + wave(t, 2, 1.4, 1), Q.s[1] - d.H * .35]; } if (n === 'space') { r.hN = [Q.h[0] - hh * .42 + wave(t, 1.1, 1.6), Q.h[1] - hh * .52 + wave(t, 1.6, 1.2)]; } if (n === 'care') { const k = Math.sin(t * 9) * am; r.fN = [-d.H * .13, d.leg * (.66 + .24 * k)]; r.fF = [d.H * .13, d.leg * (.66 - .24 * k)]; r.hN = [Q.s[0] - d.H * .17, Q.s[1] + d.H * .06 + k]; r.hF = [Q.s[0] + d.H * .17, Q.s[1] + d.H * .06 - k]; } qp(Q, r); });
    if (pos === 'lie') { p.yaw = n === 'eat' ? wave(t, 2.2, .5) : n === 'space' ? -.5 : n === 'talk' ? -.35 : .1 + wave(t, .6, .1); p.gy = n === 'space' ? -1.2 : 0; if (n === 'care') p.hx = wave(t, 9, .7); p.gx = n === 'space' ? -1 : 0; if (qk) p.af = 1; }
    else { const sit = pos === 'sit', F = sit ? kSit : kStand, nod = n === 'sleep' ? .12 + .22 * Math.max(0, Math.sin(t * 1.5)) : 0; const hop = n === 'play' && !sit && B < 3 ? Math.abs(Math.sin(t * 5.2)) * d.H * .055 * am : n === 'play' ? Math.abs(Math.sin(t * 5)) * d.H * .008 : 0;
      const o = { nk: nod }; if (n === 'eat') { o.nk = -.06; o.hd = wave(t, 1.2, .05); } if (n === 'talk') { o.nk = B > 1 ? .22 : .02; o.hd = wave(t, .9, .05); } if (n === 'space') { o.nk = .30; o.tor = .16; } if (n === 'care') { o.tor = B > 1 && B < 3 ? .34 : .10; o.nk = .15; o.hx = wave(t, 5, B < 2 ? .9 : .2); } if (n === 'sleep') o.hx = wave(t, 1.5, d.H * .008);
      p = F(d, t, o, (Q, r) => { const hh = d.hh; if (n === 'sleep') r.hN = [Q.e[0] + rub * .8, Q.e[1] + hh * .06 + rub * .5]; if (n === 'eat') { r.hN = [Q.b[0], Q.b[1] + wave(t, 4, .8)]; if (B < 2) r.hF = [Q.s[0] - d.arm * .1, Q.s[1] + d.arm * .74]; } if (n === 'play') { const w = wave(t, 10, d.arm * .16 * am); if (B < 3) { r.hN = [Q.sN[0] - d.arm * .40, Q.s[1] - d.arm * .30 + w]; r.hF = [Q.sF[0] + d.arm * .44, Q.s[1] - d.arm * .30 - w]; } else { r.hN = [Q.b[0] + d.arm * .1, Q.b[1] - 2 + Math.abs(wave(t, 9, 3))]; r.fF[1] -= Math.abs(wave(t, 9, 2.4)); } }
        if (n === 'talk') { if (B < 2) { r.hN = [Q.s[0] + d.arm * .80, Q.s[1] - d.arm * .22 + wave(t, 3, 1.2)]; r.hF = [Q.s[0] + d.arm * .86, Q.s[1] - d.arm * .10 + wave(t, 3, 1.2, 1)]; } else if (B === 2) { r.hN = [Q.b[0] + d.H * .03 + wave(t, 4, .8), Q.b[1] + d.H * .02]; r.hF = [Q.b[0] + d.H * .05 - wave(t, 4, .8), Q.b[1] + d.H * .03]; } else { r.hF = [Q.h[0] + hh * .05, Q.h[1] + hh * .52 + wave(t, 3, 1)]; } }
        if (n === 'space') { r.hN = [Q.s[0] + d.arm * .50 + wave(t, 6, 1.2), Q.s[1] + d.arm * .52]; r.hF = [Q.s[0] + d.arm * .58 - wave(t, 5, 1.2), Q.s[1] + d.arm * .50]; } if (n === 'care') { if (B < 2) { r.hN = [p0x(d) - 0, -d.leg * .92]; r.hF = [d.hw * 1.0, -d.leg * .92]; r.fN = [-d.hw * .3, -d.lr * .5]; r.fF = [d.hw * .5, -d.lr * .5]; } else if (B === 2) { r.hN = [d.lr * 1.2, -d.leg * .56]; r.hF = [d.lr * 1.9, -d.leg * .54]; r.fN = [d.lr * .6, -d.lr * .5]; } else { r.hN = [Q.s[0] + d.H * .035 + wave(t, 5, .5), Q.s[1] + d.H * .015]; r.hF = [Q.s[0] + d.H * .055, Q.s[1] + d.H * .02]; } } if (n === 'play' && !sit) { r.fN[1] -= hop; r.fF[1] -= hop; } qp(Q, r); }); p.hy -= hop; if (hop) for (const k of ['hNy', 'hFy']) p[k] -= hop; p.gx = n === 'talk' ? (B > 1 ? (Math.sin(t * .9) > .4 ? 1.4 : -.6) : 1) : n === 'eat' ? -1.6 : 0; p.gy = n === 'talk' ? (B > 1 && Math.sin(t * .9) <= .4 ? 1.4 : -.6) : n === 'space' ? 1.3 : 0; if (qk || (n === 'talk' && B === 3)) p.af = 1; if (sit) p.kN = .7; }
    const nt = kidCalm(sc, d, t, pos); return { p: sg >= 1 ? p : lerpPose(nt.p, p, sg), e: eMix(nt.e, mE(E.calm, e), sg) };
  }
  const p0x = d => -d.hw * .7;
  function lerpPose(a, b, u) { const r = {}; for (const k in b) r[k] = lerp(a[k], b[k], u); r.af = b.af; r.lf = b.lf; return r; }
  function kidCalm(sc, d, t, pos) { const p = pos === 'lie' ? kLie(d, t) : pos === 'sit' ? kSit(d, t) : kStand(d, t); return { p, e: EX.calm }; }
  const KX = sc => sc.pos === 'lie' ? 50 : sc.pos === 'sit' ? 54 : lerp(56, 68, clamp((sc.age - 1) / 8, 0, 1));
  function viewOf(age, W, H) { const vh = ip([0, .7, 1.2, 2.4, 4.2, 9, 14, 18], [158, 162, 176, 194, 220, 226, 230, 232], age), vw = vh * W / H, cx = lerp(30, 38, clamp(age / 4, 0, 1)) + (W > H * 1.3 ? 14 : 0), bot = lerp(30, 27, clamp(age / 4, 0, 1)); return [cx - vw / 2, bot - vh, vw, vh]; }
  function compose(sc, t) {   // → [描く物のならび]
    const k = sc.k, age = sc.age, d = dims(age, heightOf(k.sex, age, k.z)), pos = sc.pos = posOf(sc), B = sc.band, a = AD[sc.A] || AD.ma, ad = a.d, ht = AD[sc.who] || AD.fr, out = [], o = outfit(k, age, sc.sea, sc.act), u = sc.u, act = sc.act, big = age > 6.2; const kid = (X, Y, dir, p, e, part) => out.push({ f: 'kid', X, Y, dir, p, e, o, d, part }), adu = (A2, X, Y, dir, p, e, part, key) => out.push({ f: key || 'a', X, Y, dir, p, e, o: A2, d: A2.d, part }), g = fn => out.push({ g: fn });
    const look = (X, dk) => { const dy = big ? .06 : .2; return dy; }, eA = sc.low ? EX.tired : EX.smile; const aIdle = (X, Y, e) => { const lk = age < 1 ? .30 : .16; adu(a, X, Y, 1, big ? kStand(ad, t, { yaw: .5, nk: age > 12 ? .02 : .14, gx: .8, gy: .5, hd: wave(t, .7, .02) }, (Q, r) => { r.hN = [Q.b[0] - 2, Q.b[1] + 4]; r.hF = [Q.b[0] + 5, Q.b[1] + 5]; }) : aSeiza(ad, t, { nk: lk, gx: .6, gy: .9, hd: wave(t, .7, .02) }), e || eA); };
    const shK = X => soft; const kx = KX(sc), ky = pos === 'lie' ? 4 : 6;
    const mat = (X, Y, w) => g(x => futon(x, X, Y, w, -1, 0)); const ground = (X, w, Y, al) => g(x => soft(x, X + 5, Y, w, w * .2, al || .5));
    const D2 = (X, Y, dir, lx, ly) => [(lx - X) * dir, ly - Y];
    if (act === 'idle' || act === 'grow' || act === 'miss' || act === 'done') {
      const S = act === 'idle' ? kidSign(sc, d, t, pos, sc.sg === undefined ? 1 : sc.sg) : act === 'miss' ? (() => { const s = kidSign(sc, d, t, pos, .35); s.p.yaw = Math.sin(t * 9) * .55; s.e = eMix(s.e, EX.uneasy, .6); return s; })() : (() => { const s = kidCalm(sc, d, t, pos); s.e = act === 'grow' ? EX.smile : EX.joy; if (act === 'grow') s.p.yaw = .1; return s; })(); const away = act === 'idle' && sc.need === 'space' && pos !== 'lie' && (sc.sg === undefined || sc.sg > .4);
      ground(big ? -2 : 6, 34, -8); aIdle(big ? -4 : pos === 'lie' ? 2 : 4, -10); if (pos === 'lie') mat(kx - 2, ky + 4, d.H * 1.5); else ground(kx, d.H * .22, ky, .55); if (away) g(x => { x.save(); x.translate(kx + d.H * .30, ky + 5); prop(x, B === 1 ? 'build' : B === 3 ? 'book' : 'build', 1, B, t, lerp(.7, 1, B / 3)); x.restore(); }); kid(kx, pos === 'lie' ? ky - 7 : ky, pos === 'lie' ? 1 : away ? 1 : -1, S.p, S.e); if (act === 'idle' && sc.need === 'care' && B === 2 && pos !== 'lie') out.push({ after: 'kid', g: (x, t2, f) => { x.fillStyle = '#d8574a'; ell(x, f.knee[0] - 1, f.knee[1], 1.7, 1.4); x.fill(); } });
      return out;
    }
    if (act === 'sleep') { const w = d.H * 1.34 + 6, X = 44, e = eMix(EX.sleepy, EX.sleep, ss(u * 2.4)), P = kLie(d, t, (Q, r) => { r.hN = [Q.s[0] - d.H * .05, Q.s[1] + d.arm * .95]; r.hF = [Q.s[0] + d.H * .05, Q.s[1] + d.arm * .95]; r.fN = [-d.hw * .5, d.leg * .94]; r.fF = [d.hw * .5, d.leg * .94]; }); P.yaw = -.25; P.kN = -.4; P.kF = .4; const teen = age > 12;
      ground(teen ? -34 : 22, 34, -14); if (teen) adu(a, -36, -14, 1, kStand(ad, t, { nk: .12, gy: 1 }, (Q, r) => { r.hN = [Q.b[0], Q.b[1]]; r.hF = [Q.b[0] + 6, Q.b[1] + 1]; }), EX.smile); else adu(a, 14, -15, 1, aSeiza(ad, t, { nk: .3, gx: .8, gy: 1, tor: .24 }, (Q, r) => { const pt = Math.abs(Math.sin(t * 2.4)) * 3; r.hN = D2(14, -15, 1, 44, -20 - pt); r.hF = D2(14, -15, 1, 54, -19); }), EX.smile);
      g(x => futon(x, X, 6, w, 1, 0)); g(x => { x.fillStyle = '#f7f1e4'; x.strokeStyle = 'rgba(120,96,60,.25)'; x.lineWidth = .6; ell(x, X - w * .36, -6, d.hh * .74, 5.4); x.fill(); x.stroke(); }); kid(X + d.H * .06, -8, 1, P, e); g(x => futon(x, X + 2, 6, w, 1, 1, PALT[(k.pal + 1) % 6], t)); if (u > .35) g(x => { for (let i = 0; i < 3; i++) { const v = (t * .35 + i / 3) % 1; x.globalAlpha = Math.sin(v * Math.PI) * .8; x.fillStyle = '#fff'; x.font = `800 ${5 + v * 7}px ${FONT}`; x.fillText('z', X - w * .30 + v * 16 + i * 2, -22 - d.hh * .3 - v * 26); } x.globalAlpha = 1; }); return out; }
    if (act === 'eat' || (act === 'talk' && age < 1)) { if (pos === 'lie' || act === 'talk') { const X = 26, Y = -2, up = act === 'talk', P = aSeiza(ad, t, { nk: .34, tor: .02 + wave(t, 1.4, .03), gx: .6, gy: 1.1 }, (Q, r) => { r.hN = [ad.H * .23, Q.s[1] + ad.H * (up ? .27 : .25)]; r.hF = up ? [ad.H * .24, Q.s[1] + ad.H * .12] : [ad.H * .145, Q.s[1] + ad.H * .15]; }); const s = shOf(ad, P), bx = X + ad.H * (up ? .215 : .19) + wave(t, 1.4, 1), by = Y + s[1] + ad.H * (up ? .235 : .23); ground(X + 14, 48, 0); adu(a, X, Y, 1, P, EX.smile, 1);
        const BP = mk(d, { hx: 0, hy: 0, rot: up ? -.16 : -1.0, yaw: up ? .5 : .55, kN: 1, kF: 1, lf: 1, gy: -.8, gx: .6, nk: up ? -.06 : 0 }, (Q, r) => ({ fN: [d.leg * .55, d.leg * .56 + wave(t, 2.4, .6)], fF: [d.leg * .66, d.leg * .44 + wave(t, 2.4, .6, 1)], hN: up ? [Q.s[0] + d.arm * .74, Q.s[1] - d.arm * .1 + wave(t, 2, 1)] : [Q.m[0] + d.hh * .30, Q.m[1] + d.hh * .10], hF: up ? [Q.s[0] + d.arm * .7, Q.s[1] - d.arm * .25] : [Q.m[0] + d.hh * .36, Q.m[1] + d.hh * .22] })); kid(bx, by, up ? -1 : 1, BP, up ? mE(EX.joy, { es: .4, mo: .2 + .4 * Math.max(0, Math.sin(t * 5)) }) : mE(EX.calm, { eo: lerp(.9, .35, u), mo: .14, bl: .6 }));
        if (!up) out.push({ after: 'kid', g: (x, t2, f) => { const an = -.62; x.save(); x.translate(f.head[0] + d.hh * .18, f.head[1] + d.hh * .16); x.rotate(an); const gg = x.createLinearGradient(0, -4, 0, 4); gg.addColorStop(0, '#fff'); gg.addColorStop(1, '#cfdde2'); x.fillStyle = '#e9b48e'; rr(x, 1, -1.6, 4, 3.2, 1.2); x.fill(); x.fillStyle = '#e98b6c'; rr(x, 4.4, -3.4, 3, 6.8, 1); x.fill(); x.fillStyle = gg; rr(x, 7, -3.6, 14, 7.2, 2.4); x.fill(); x.fillStyle = 'rgba(255,250,232,.95)'; rr(x, 7.6, -2.6, lerp(12, 4, u), 5.4, 1.6); x.fill(); x.restore(); } }); adu(a, X, Y, 1, P, EX.smile, 2); }
      else { const kx2 = lerp(66, 84, clamp(age / 9, 0, 1)), ax = lerp(6, -6, clamp(age / 9, 0, 1)), c = (Math.sin(t * 3.2) + 1) / 2, ks = age > 3 ? 1 : 0; ground(ax, 34, -6); ground(kx2, d.H * .3, -4); const ha = d.H < 95 ? 10 : 0; adu(a, ax, -8, 1, aSeiza(ad, t, { nk: .06, tor: .06, gx: 1, gy: .2 }, (Q, r) => { const c2 = (Math.sin(t * 2.3 + 2) + 1) / 2; r.hN = L2([30, -38], [Q.m[0] + 4, Q.m[1] + 2], ss(c2)); r.hF = [26, -36]; }), mE(EX.smile, { mo: .1 + .16 * Math.abs(Math.sin(t * 6)) }));
        if (ha) g(x => { x.fillStyle = CUR2[sc.th]; rr(x, kx2 - 15, -15, 30, 13, 5); x.fill(); }); const S = (age < 2 ? kSit : (dd, tt, oo, f) => mk(dd, mE({ hy: -dd.leg * .30, yaw: .5, kN: 1, kF: 1, lf: 1 }, oo), (Q, r0) => { const r = { fN: [-dd.leg * .06, -dd.lr * .8], fF: [0, -dd.lr], hN: [0, 0], hF: [0, 0] }; f(Q, r); return r; }))(d, t, { nk: .10 - c * .06, tor: .10 }, (Q, r) => { r.hN = L2([d.H * .24, -30 + 4 + ha], [Q.m[0] + d.hh * .10, Q.m[1] + d.hh * .06], ss(c)); r.hF = [d.H * .22, -28 + 4 + ha]; }); kid(kx2, -4 - ha, -1, S, mE(EX.joy, { mo: c > .8 ? .6 : .12 + .2 * Math.abs(Math.sin(t * 7)), es: .6 })); out.push({ after: 'kid', g: (x, t2, f) => { x.strokeStyle = '#c9cfd2'; x.lineWidth = 1.3; x.lineCap = 'round'; x.beginPath(); x.moveTo(f.hN[0] + 1, f.hN[1]); x.lineTo(f.hN[0] - d.hh * .16, f.hN[1] - d.hh * .10); x.stroke(); } }); g(x => table(x, 40, 15, 62, t, B)); }
      return out; }
    if (act === 'play') { const id = sc.opt || 'ball', love = sc.love === undefined ? .6 : sc.love, jy = love > .7 ? 1 : love > .4 ? .55 : .12, e = eMix(love < .4 ? EX.wonder : EX.smile, EX.joy, love > .7 ? 1 : .35), hop = love > .7 ? Math.abs(Math.sin(t * 5.6)) * d.H * .07 : Math.abs(Math.sin(t * 4)) * d.H * .02 * jy; const px = lerp(34, 40, clamp(age / 8, 0, 1));
      if (pos === 'lie') { ground(6, 34, -8); const hx = 38 + wave(t, 2.2, 5), hy = -36 + wave(t, 4.4, 2); adu(a, 0, -10, 1, aSeiza(ad, t, { nk: .24, tor: .2, gx: .6, gy: 1 }, (Q, r) => { r.hN = [ad.leg * .3, -ad.leg * .3]; r.hF = [hx - 0, hy + 12]; }), EX.joy); mat(kx - 2, ky + 4, d.H * 1.5); const P = kLie(d, t, (Q, r) => { const w = wave(t, 8, d.H * .10 * jy); r.hN = [Q.s[0] - d.H * .16, Q.s[1] - d.H * .22 + w]; r.hF = [Q.s[0] + d.H * .16, Q.s[1] - d.H * .22 - w]; r.fN[1] += w; r.fF[1] -= w; }); P.gy = -1.2; P.gx = Math.sin(t * 2.2); kid(kx, ky - 7, 1, P, e); g(x => { x.save(); x.translate(hx + 2, hy + 6); prop(x, id === 'ball' || id === 'nature' ? id : id, 1, 0, t, .85); x.restore(); }); return out; }
      const act2 = (id === 'ball' && !(pos === 'sit')), stand = act2 && big; const ax = stand ? -16 : 0; ground(ax, 34, -8); ground(kx, d.H * .22, 6, .5 - hop / 40); if (stand) adu(a, ax, -8, 1, kStand(ad, t, { tor: .1, gx: 1, gy: .4 }, (Q, r) => { const h = Math.sin(t * 3) > 0; r.hN = [Q.s[0] + 34, Q.s[1] + 20 - (h ? 12 : 0)]; r.hF = [Q.s[0] + 38, Q.s[1] + 18 - (h ? 12 : 0)]; }), EX.joy); else adu(a, ax, -8, 1, aSeiza(ad, t, { nk: .14, gx: 1, gy: .4 }, (Q, r) => { const c = Math.abs(Math.sin(t * 6)) * 7; r.hN = [Q.s[0] + 26 - c * .3, Q.s[1] + 26 + c * .4]; r.hF = [Q.s[0] + 29 + c * .3, Q.s[1] + 25 - c]; }), jy > .4 ? EX.joy : EX.smile);
      const seat = pos === 'sit' || (!act2 && ['draw', 'build', 'book', 'music', 'cook'].includes(id)); if (!act2) g(x => { x.save(); x.translate(px, 13); prop(x, id, 1, B, t, lerp(.85, 1.35, clamp(age / 10, 0, 1))); x.restore(); });
      const F = seat ? kSit : kStand, kx3 = seat ? kx + d.H * lerp(.10, .17, clamp(age / 9, 0, 1)) : kx; const P = F(d, t, { nk: seat ? .16 : -.02, tor: seat ? .14 : .02 }, (Q, r) => { const w = wave(t, 9, d.arm * .14); if (seat) { r.hN = [Q.s[0] + d.arm * .72, Q.s[1] + d.arm * .42 + w * .6]; r.hF = [Q.s[0] + d.arm * .80, Q.s[1] + d.arm * .34 - w * .6]; if (love > .7 && u > .55) { r.hN = [Q.sN[0] - d.arm * .3, Q.s[1] - d.arm * .7 + w]; r.hF = [Q.sF[0] + d.arm * .4, Q.s[1] - d.arm * .7 - w]; } } else if (id === 'star' || id === 'nature') { r.hF = [Q.s[0] + d.arm * .62, Q.s[1] - d.arm * .62 + w * .4]; } else { r.hN = [Q.s[0] + d.arm * .6, Q.s[1] + d.arm * .1 + w]; r.hF = [Q.s[0] + d.arm * .72, Q.s[1] + d.arm * .04 - w]; } if (!seat) { r.fN[1] -= hop; r.fF[1] -= hop; } }); if (!seat) { P.hy -= hop; for (const q of ['hNy', 'hFy']) P[q] -= hop; } else if (love > .7) { P.hx = wave(t, 7, .8); } P.gx = 1; P.gy = id === 'star' ? -1 : .6; kid(kx3, 6, -1, P, e);
      if (act2) g(x => { const c = (t * .72) % 2, v = c < 1 ? c : 2 - c, bx = lerp(ax + 38, kx - d.arm * .7, v), top = Math.sin((c % 1) * Math.PI) * (big ? 44 : 14), y0 = big ? lerp(-92, -d.H * .62, v) : 8; soft(x, bx, 9, 9, 2.4, .4); x.save(); x.translate(bx, y0 - top + (big ? 8 : 0)); prop(x, 'ball', 1, B, t, .95); x.restore(); }); if (love > .7) out.push({ after: 'kid', g: (x, t2, f) => sparkle(x, f.head[0], f.head[1] - d.hh * .3, d.hh * 1.1, t) }); return out; }
    if (act === 'talk') { const ax = lerp(8, -4, clamp((age - 4) / 9, 0, 1)), X = lerp(70, 90, clamp((age - 4) / 9, 0, 1)), yk = 6; ground(ax, 36, 0); ground(X, d.H * .3, yk); const nod = Math.max(0, Math.sin(t * 2.4)) * .10; adu(a, ax, 0, 1, aSeiza(ad, t, { nk: .06 + nod, yaw: .42, gx: 1, gy: .2, tor: .08 }), EX.smile); const P = (age < 4 ? kSit : (dd, tt, oo, f) => mk(dd, mE({ hy: -dd.lr * 1.4, yaw: .45, kN: 1, kF: 1, lf: 1, tor: -.02 }, oo), (Q, r0) => { const r = { fN: [dd.leg * .34, -dd.lr * .6], fF: [dd.leg * .44, -dd.lr * .8], hN: 0, hF: 0 }; f(Q, r); return r; }))(d, t, { nk: .02, hd: wave(t, 1.6, .05) }, (Q, r) => { r.hN = age < 4 ? [Q.s[0] + d.arm * .6, Q.s[1] + d.arm * .2 + wave(t, 5, d.arm * .16)] : [d.leg * .40, Q.s[1] + d.arm * .60 + wave(t, 3, 2)]; r.hF = [Q.s[0] + d.arm * .66, Q.s[1] + d.arm * (.26 + .24 * Math.sin(t * 2.7))]; }); P.gx = 1; kid(X, yk, -1, P, eMix(eMix(EX.down, EX.smile, ss(u * 1.6)), EX.joy, B < 2 ? .5 : .12)); const last = out[out.length - 1]; last.e.mo = .08 + .34 * Math.max(0, Math.sin(t * 7) * Math.sin(t * 2.3)); out.push({ after: 'kid', g: (x, t2, f) => bubble(x, f.head[0] - 12, f.head[1] - d.hh * .62, sc, t) }); return out; }
    if (act === 'space') { const sA = age > 2; ground(-14, 32, -12); const e = u > .66 ? EX.joy : EX.focus, up = u > .66 ? ss((u - .66) * 8) : 0; if (sA) adu(a, -14, -14, 1, kStand(ad, t, { nk: .16, gx: 1, gy: 1 }, (Q, r) => { r.hN = [Q.s[0] + 13, Q.s[1] + 22]; r.hF = [Q.s[0] + 17, Q.s[1] + 21]; }), EX.wist); else adu(a, -4, -14, 1, aSeiza(ad, t, { nk: .22, gx: .8, gy: 1 }, (Q, r) => { r.hN = [ad.H * .13, Q.s[1] + 24]; r.hF = [ad.H * .15, Q.s[1] + 23]; }), EX.wist);
      if (pos === 'lie') { mat(kx - 2, ky + 4, d.H * 1.5); const P = kLie(d, t, (Q, r) => { r.hN = [Q.h[0] - d.hh * .40 + wave(t, 1.3, 2), Q.h[1] - d.hh * .5 + wave(t, 1.9, 1.6)]; }); P.yaw = -.45; P.gy = -1; P.gx = -1; kid(kx, ky - 7, 1, P, eMix(EX.calm, EX.smile, u)); return out; }
      const X = lerp(48, 40, clamp(age / 9, 0, 1)); ground(X, d.H * .3, 6); const P = kSit(d, t, { nk: .26 * (1 - up), tor: .18 * (1 - up) }, (Q, r) => { r.hN = L2([Q.s[0] + d.arm * .66 + wave(t, 6, 1.4), Q.s[1] + d.arm * .56], [Q.sN[0] - d.arm * .32, Q.s[1] - d.arm * .74], up); r.hF = L2([Q.s[0] + d.arm * .74 - wave(t, 5, 1.4), Q.s[1] + d.arm * .52], [Q.sF[0] + d.arm * .42, Q.s[1] - d.arm * .74], up); }); P.gy = 1.2 * (1 - up); g(x => { x.save(); x.translate(X + d.leg * .9 + d.H * .10, 9); prop(x, B < 2 ? 'build' : B === 2 ? 'build' : 'book', 1, B, t, lerp(.8, 1.2, B / 3)); x.restore(); }); kid(X, 6, 1, P, e); if (up > .5) out.push({ after: 'kid', g: (x, t2, f) => sparkle(x, f.head[0], f.head[1] - d.hh * .3, d.hh, t) }); return out; }
    if (act === 'care') { const e = eMix(EX.uneasy, EX.smile, ss(u * 1.7 - .4)); if (pos === 'lie' || pos === 'sit') { const X = 34, d0 = d, P = kLie(d, t, (Q, r) => { const w = wave(t, 5, d.leg * .10 * (1 - u)); r.fN = [-d.H * .10, d.leg * .62 + w]; r.fF = [d.H * .10, d.leg * .62 - w]; }); ground(84, 36, -8); adu(a, 92, -10, -1, aSeiza(ad, t, { nk: .3, tor: .28, gx: .6, gy: 1 }, (Q, r) => { r.hN = D2(92, -10, -1, X + d.leg * .8, -17 + wave(t, 5, 2)); r.hF = D2(92, -10, -1, X + d.leg * .6, -20 - wave(t, 5, 2)); }), EX.smile); mat(X, 7, d.H * 1.45); kid(X + 4, -8, 1, P, e); g(x => { x.save(); x.translate(6, 16); for (let i = 0; i < 3; i++) { x.fillStyle = i % 2 ? '#e4eef0' : '#fbfdfd'; rr(x, -9, -4 - i * 3.4, 18, 4, 1.6); x.fill(); } x.restore(); }); return out; }
      const X = 62, ax = age > 12 ? 14 : 12, P0 = kStand(d, t, { yaw: .4, nk: .10 }, (Q, r) => { r.hN = [Q.sN[0] - d.arm * .05, Q.s[1] + d.arm * .9]; }); const tg = B === 2 ? [X - 4, 6 - d.leg * .5] : B === 3 ? [X - d.sw * .4, 6 + shOf(d, P0)[1] + d.H * .03] : [X - 5, 6 - d.leg * .95]; P0.gx = .8; P0.gy = 1; ground(ax, 34, -4); const AP = (age > 12 ? kStand : aSeiza)(ad, t, { nk: .16, tor: .2, gx: 1, gy: .4 }, (Q, r) => { r.hN = [tg[0] - ax - 3, tg[1] + 6 + wave(t, 5, 1.6)]; r.hF = [tg[0] - ax, tg[1] + 4 - wave(t, 5, 1.6)]; }); ground(X, d.H * .22, 6); kid(X, 6, -1, P0, e); if (B === 2) out.push({ after: 'kid', g: (x, t2, f) => { x.save(); x.translate(f.knee[0] - 1.4, f.knee[1]); x.rotate(.5); x.fillStyle = u > .45 ? '#e9bb8a' : '#d8574a'; if (u > .45) { rr(x, -3.6, -1.5, 7.2, 3, 1.4); x.fill(); x.fillStyle = '#f6dcb8'; x.fillRect(-1.2, -1.3, 2.4, 2.6); } else { ell(x, 0, 0, 1.7, 1.4); x.fill(); } x.restore(); } }); adu(a, ax, -4, 1, AP, EX.smile); return out; }
    if (act === 'rest') { const X = 100, seat2 = 1; ground(X, 30, -14); adu(a, X, -16, -1, aSeiza(ad, t, { nk: .02, tor: -.04, yaw: .45 }, (Q, r) => { const c = ss((Math.sin(t * 1.1) + .2) * 1.4); r.hN = L2([ad.H * .13, Q.s[1] + 30], [Q.m[0] + 4, Q.m[1] + 7], c); r.hF = L2([ad.H * .15, Q.s[1] + 31], [Q.m[0] + 6, Q.m[1] + 9], c); }), mE(EX.smile, { eo: .1, es: .9 })); out.push({ after: 'a', g: (x, t2, f) => { x.fillStyle = '#d8674c'; rr(x, f.hN[0] - 6, f.hN[1] - 8, 7.6, 8.4, 1.8); x.fill(); x.fillStyle = 'rgba(255,255,255,.35)'; x.fillRect(f.hN[0] - 5, f.hN[1] - 7, 1.4, 6); steam(x, f.hN[0] - 2, f.hN[1] - 9, t, .6); } });
      const X2 = pos === 'lie' ? 30 : 48; ground(-6, 34, -6); adu(ht, -8, -8, 1, aSeiza(ht.d, t, { nk: .2, gx: .7, gy: 1 }, (Q, r) => { r.hN = [ht.d.leg * .42, -ht.d.leg * .42 + wave(t, 3, 2)]; r.hF = [ht.d.leg * .52, -ht.d.leg * .42 - wave(t, 3, 2)]; }), EX.smile, 0, 'b'); if (pos === 'lie') { mat(X2, 9, d.H * 1.45); kid(X2 + 2, -6, 1, kLie(d, t), EX.smile); } else { ground(X2, d.H * .3, 8); kid(X2 + 4, 8, -1, kSit(d, t, { nk: .2 }), EX.smile); g(x => { x.save(); x.translate(24, 17); prop(x, 'book', 1, Math.min(2, B), t, 1); x.restore(); }); } return out; }
    return out;
  }
  function sparkle(x, X, Y, r, t) { for (let i = 0; i < 6; i++) { const v = (t * .9 + i / 6) % 1, a = i * 1.05 + .3, q = r * (.55 + v * .6), px = X + Math.cos(a) * q, py = Y - Math.abs(Math.sin(a)) * q, s = 2.6 * Math.sin(v * Math.PI); x.fillStyle = i % 2 ? '#ffd65c' : '#fff6d0'; x.beginPath(); for (let j = 0; j < 8; j++) { const b = j * Math.PI / 4, z = j % 2 ? s * .32 : s; x.lineTo(px + Math.cos(b) * z, py + Math.sin(b) * z); } x.fill(); } }
  function bubble(x, X, Y, sc, t) { const w = 40, h = 25, a = ss(sc.u * 5); x.save(); x.globalAlpha = a; x.translate(X - w * .3, Y - h - 5 + Math.sin(t * 2) * .7); x.fillStyle = 'rgba(80,44,20,.16)'; rr(x, -w / 2 + 1.4, 1.8, w, h, 11); x.fill(); x.fillStyle = '#fffdf6'; rr(x, -w / 2, 0, w, h, 11); x.fill(); x.beginPath(); x.moveTo(w * .10, h - 2); x.lineTo(w * .26, h + 7); x.lineTo(w * .28, h - 3); x.fill(); const n = Math.floor(t * .9) % 3; x.save(); x.beginPath(); x.rect(-w / 2 + 3, 2, w - 6, h - 4); x.clip(); x.translate(-13, 3.4); x.scale(.86, .86); if (sc.band < 2) kidArt[n](x, 30, 21); else { x.strokeStyle = '#8a6a50'; x.lineWidth = 1.5; x.lineCap = 'round'; for (let i = 0; i < 3; i++) { const L = 26 * clamp(sc.u * 4 - i * .7, 0, 1) * (i === 2 ? .6 : 1); if (L > 1) { x.beginPath(); x.moveTo(2, 5 + i * 6); for (let q = 0; q <= L; q += 2) x.lineTo(2 + q, 5 + i * 6 + Math.sin(q * .9 + i) * .7); x.stroke(); } } } x.restore(); x.restore(); }
  // =====================================================================
  // 10) 場面を描く
  // =====================================================================
  const newScene = (k, age, stage) => ({ k, age, stage, band: age < 1 ? 0 : age < 6 ? 1 : age < 12.4 ? 2 : 3, act: 'idle', u: 0, need: 'play', hour: 9, sea: 0, A: 'ma', who: 'fa', th: k.th, marks: [], deco: [], S: {}, dim: 0 });
  function put(x, sc, it, t, dt) { // なめらかに、つぎの姿勢へ
    const key = it.f; let s = sc.S[key]; const a = dt < 0 ? 1 : 1 - Math.exp(-dt * 11); if (!s || dt < 0 || Math.hypot(s.X - it.X, s.Y - it.Y) > 140) { s = sc.S[key] = { p: mE(it.p), e: mE(EX.calm, it.e), X: it.X, Y: it.Y, dir: it.dir, H: it.d.H }; } else if (s.fr !== sc.fr) { const jump = s.dir !== it.dir; for (const k in it.p) s.p[k] = lerp(s.p[k], it.p[k], jump && (k.length === 3 && /[NF]/.test(k)) ? 1 : a); s.p.af = it.p.af; s.p.lf = it.p.lf; for (const k in it.e) s.e[k] = lerp(s.e[k], it.e[k], a); s.X = lerp(s.X, it.X, a); s.Y = lerp(s.Y, it.Y, a); s.dir = it.dir; } s.fr = sc.fr; const bl = ((t + (key === 'kid' ? 0 : 1.7)) % 3.7) < .13 ? 1 : 0; return s.f = Object.assign(s.f || {}, fig(x, s.X, s.Y, it.d, s.p, s.e, mE(it.o, { dir: s.dir, blink: bl, age: it.d.age === 18 && it.f !== 'kid' ? it.o.age : it.o.age }), t, it.part || 0)); }
  function drawItems(x, sc, items, t, dt) { sc.fr = (sc.fr || 0) + 1; const F = {}; for (const it of items) { if (it.f) F[it.f] = put(x, sc, it, t, dt); else if (it.after) it.g(x, t, F[it.after]); else it.g(x, t); } sc.F = F; return F; }
  function lightRoom(x, sc, view, t) { const h = sc.hour, n = nightOf(h), lamp = lampOn(h) * (1 - sc.dim), [wx, wy, ww, wh] = WIN; const beam = clamp(1 - n * 1.6, 0, 1) * (h < 12 ? lerp(.55, .26, ss((h - 6) / 5)) : lerp(.26, .66, ss((h - 13) / 4.4)));
    x.save(); x.globalCompositeOperation = 'multiply'; x.fillStyle = grad(TINT, h)[0]; x.fillRect(...view); if (sc.dim > .01) { x.globalAlpha = sc.dim; x.fillStyle = '#6d78ad'; x.fillRect(...view); x.globalAlpha = 1; } x.restore();
    if (beam > .03 && sc.dim < .9) { const sl = lerp(-95, 70, clamp((h - 6) / 12, 0, 1)), c = h < 9 || h > 15 ? '255,206,130' : '255,240,205'; x.save(); x.globalCompositeOperation = 'lighter'; for (const q of [0, 1]) { const a = wx + q * (ww / 2 + 3) + 2, b = a + ww / 2 - 6, g = x.createLinearGradient(0, WALL, 0, 34); g.addColorStop(0, `rgba(${c},0)`); g.addColorStop(.3, `rgba(${c},${beam * .30 * (1 - sc.dim)})`); g.addColorStop(1, `rgba(${c},0)`); x.fillStyle = g; x.beginPath(); x.moveTo(a, WALL + 1); x.lineTo(b, WALL + 1); x.lineTo(b + sl, 36); x.lineTo(a + sl, 36); x.fill(); } if (!RM) for (let i = 0; i < 12; i++) { const X = wx + sl * .3 + (i * 37 % 100) + Math.sin(t * .3 + i) * 6, Y = -120 + ((i * 53 + t * 3) % 140); x.fillStyle = `rgba(${c},${beam * .5 * (.5 + .5 * Math.sin(t + i * 2))})`; ell(x, X, Y, .7, .7); x.fill(); } x.restore(); }
    const X = 4, Y = -222; x.fillStyle = '#e8d2a6'; x.beginPath(); x.moveTo(X - 7, Y - 15); x.lineTo(X + 7, Y - 15); x.lineTo(X + 17, Y); x.lineTo(X - 17, Y); x.fill(); if (lamp > .02) { x.save(); x.globalCompositeOperation = 'lighter'; const g = x.createRadialGradient(X, Y, 3, X, Y + 60, 210); g.addColorStop(0, `rgba(255,214,140,${.62 * lamp})`); g.addColorStop(.35, `rgba(255,184,100,${.20 * lamp})`); g.addColorStop(1, 'rgba(255,170,90,0)'); x.fillStyle = g; x.fillRect(...view); x.restore(); } }
  function drawRoom(x, sc, W, H, t, dt, z) { // x は、1点＝1px の状態で受け取る
    const v = viewOf(sc.age, W, H), k = H / v[3], zt = sc.age > 2 && ['eat', 'talk', 'sleep', 'play', 'space', 'care'].includes(sc.act) ? (sc.act === 'space' || (sc.act === 'play' && sc.opt === 'ball') ? 1.12 : sc.act === 'care' && sc.age > 12 ? 1.1 : sc.act === 'sleep' ? lerp(1.3, 1.08, clamp((sc.age - 4) / 11, 0, 1)) : 1.3) : 1; sc.zm = dt < 0 ? zt : lerp(sc.zm || 1, zt, 1 - Math.exp(-dt * 3.2)); if (!z) z = [(40 - v[0]) * k, H * .98, sc.zm]; x.save(); if (z && z[2] > 1) { x.translate(z[0], z[1]); x.scale(z[2], z[2]); x.translate(-z[0], -z[1]); } x.scale(k, k); x.translate(-v[0], -v[1]); const [wx, wy, ww, wh] = WIN; x.save(); x.beginPath(); x.rect(wx, wy, ww, wh); x.clip(); const sk = grad(SKY, sc.hour), g = x.createLinearGradient(0, wy, 0, wy + wh); g.addColorStop(0, sk[0]); g.addColorStop(1, sk[1]); x.fillStyle = g; x.fillRect(wx, wy, ww, wh); sun(x, wx, wy, ww, wy + wh * .72, sc.hour); cloud(x, wx, wy, ww, t, sc.hour); const s0 = ((Math.floor(sc.sea) % 4) + 4) % 4; x.drawImage(garden(s0), wx, wy, ww, wh); const n = nightOf(sc.hour); if (n > .02) { x.fillStyle = `rgba(24,30,66,${n * .58})`; x.fillRect(wx, wy + wh * .16, ww, wh); } leaves(x, wx, wy, ww, wh, s0, t, s0 === 3 ? 26 : 9, 1); x.restore();
    const R = sc.room; if (R) { if (sc.old && sc.fade < 1) x.drawImage(sc.old.c, ...sc.old.v); x.globalAlpha = sc.old ? sc.fade : 1; x.drawImage(R.c, ...R.v); x.globalAlpha = 1; } const F = drawItems(x, sc, compose(sc, t), t, dt); lightRoom(x, sc, v, t); x.restore(); sc.view = v; sc.kk = k; return F; }
  function prepRoom(sc, W, H, dp) { const v = viewOf(sc.age, W, H), m = v[3] * .03, vv = [v[0] - m, v[1] - m, v[2] + 2 * m, v[3] + 2 * m]; sc.room = { c: bakeRoom(sc, H / v[3] * dp, vv), v: vv }; }
  // =====================================================================
  // 11) きまり（絵から切りはなした計算。自動プレイの確認にも同じ物を使う）
  // =====================================================================
  const TRK = ['act', 'cau', 'soc', 'sen', 'foc'], ST = D.stages, NS = ST.length, LVN = ['はっきり', 'ふつう', 'かすか'];
  const pctAt = (m, mo) => { const q = m.v; let b = 0; const i = mo - m.m0 - .5; if (i < 0) return clamp(q[0] * (1 + i / 1.5), 0, 100); for (let j = 0; j <= Math.min(q.length - 1, Math.floor(i)); j++) b = Math.max(b, q[j]); const j = Math.floor(i); return j >= q.length - 1 ? 100 : Math.max(b, lerp(q[j], q[j + 1], i - j)); };
  const monthFor = (m, u) => { for (let mo = m.m0 - 1; mo < 24; mo += .1) if (pctAt(m, mo) >= u * 100) return mo; return 22; };
  function newKid(seed, name) { const r = rng(seed), g = () => (r() + r() + r() + r() - 2) * 1.0, sex = r() < .5 ? 'b' : 'g'; const tr = TRK.map(() => .12 + r() * .8), like = {}; const ids = D.likes.map(l => l.id); for (let i = ids.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [ids[i], ids[j]] = [ids[j], ids[i]]; } ids.forEach((id, i) => like[id] = i < 2 ? .95 : i < 4 ? .72 : i > 5 ? .25 : .5); const mm = {}, u0 = r(); D.mile.forEach(m => mm[m.id] = monthFor(m, clamp(u0 * .6 + r() * .4, .02, .97))); mm.roll = Math.max(mm.roll, mm.neck); mm.sit = Math.max(mm.sit, mm.neck + 1); mm.pull = Math.max(mm.pull, mm.sit * .9); mm.walk = Math.max(mm.walk, mm.pull + .6);
    return { seed, n: name || D.names[Math.floor(r() * D.names.length)], sex, z: clamp(g() * 1.1, -1.25, 1.25), tr, like, mm, bm: Math.floor(r() * 12), th: Math.floor(r() * 3), sk: Math.floor(r() * 2.6), hc: Math.floor(r() * 4), hair: ['bob', 'spiky', 'short', 'tail', 'long'][Math.floor(r() * 5)], eye: ['#7a4a2c', '#5e3b26', '#4b3a34'][Math.floor(r() * 3)], pal: Math.floor(r() * 6), pat: ['stripe', 'star', ''][Math.floor(r() * 3)], quirk: { need: ['sleep', 'eat', 'talk'][Math.floor(r() * 3)], i: Math.floor(r() * 3) } }; }
  const topTr = k => k.tr.map((v, i) => [v, i]).sort((a, b) => b[0] - a[0]).map(v => v[1]);
  const bandOf = age => age < 1 ? 0 : age < 6 ? 1 : age < 12.4 ? 2 : 3;
  const seaOf = (k, age) => { const m = (k.bm + age * 12) % 12; return ((m - 2 + 12) % 12) / 3; };  // 3月はじまり：0春 1夏 2秋 3冬（bm：0＝1月）
  function wants(k, age, frac, prev) { const w = D.need0[bandOf(age)].slice(), T = k.tr; w[2] *= .6 + .9 * T[0]; w[0] *= .8 + .5 * T[0] + .3 * T[3]; w[3] *= .5 + .7 * T[2] + .4 * T[1]; w[4] *= .5 + .8 * T[4] + .3 * T[1]; w[5] *= .7 + .6 * T[3]; if (frac > .72) w[0] *= 2.4; else if (age > 3) w[0] *= .35; if (Math.abs(frac - .42) < .12 || Math.abs(frac - .74) < .1) w[1] *= 1.8; if (prev) w[NEEDS.indexOf(prev)] = 0; return w; }
  const pickW = (w, r) => { let s = w.reduce((a, b) => a + b, 0) * r(); for (let i = 0; i < w.length; i++) if ((s -= w[i]) <= 0) return i; return w.length - 1; };
  function newRun(seed, o) { const k = newKid(seed, o.name); const g = { v: 1, seed, lv: o.lv, fam: o.fam, work: o.work, k, st: 0, T: K.DAY, E: K.E0, need: null, clr: 0, looks: [], met: {}, all: {}, likeN: {}, liked: [], quirk: 0, mems: [], best: null, n: 0, ok: 0, rests: 0, marks: [], turn: 0, rs: seed ^ 0x5bd1, ai: 0 }; startDay(g); return g; }
  const gr = g => { g.rs = (g.rs + 0x6D2B79F5) | 0; let t = Math.imul(g.rs ^ g.rs >>> 15, 1 | g.rs); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const tire = (g, id) => Math.round(K.TIRE[id] * (ST[g.st].age < 1 ? K.BABY : 1));
  function startDay(g) { g.T = K.DAY; g.best = null; g.last = null; if (g.st) g.E = Math.min(100, g.E + (ST[g.st].age < 1 ? K.NIGHTB : K.NIGHT)); g.marks.push({ h: heightOf(g.k.sex, ST[g.st].age, g.k.z), t: ST[g.st].age < 1.5 ? '' : String(Math.floor(ST[g.st].age)) }); nextNeed(g); }
  function nextNeed(g) { const f = 1 - g.T / K.DAY, i = pickW(wants(g.k, ST[g.st].age, f, g.need), () => gr(g)); g.need = NEEDS[i]; g.clr = 0; g.looks = []; g.turn++; g.optn = null; }
  function opts(g) { if (g.optn) return g.optn; const ids = D.likes.map(l => l.id), un = ids.filter(i => !g.likeN[i]), a = []; const add = i => { if (i && !a.includes(i)) a.push(i); }; if (g.liked.length) add(g.liked[Math.floor(gr(g) * g.liked.length)]); add(un[Math.floor(gr(g) * un.length)]); while (a.length < 3) add(ids[Math.floor(gr(g) * ids.length)]); return g.optn = a; }
  const canDo = (g, id) => id === 'rest' || g.E >= tire(g, id);
  function doAct(g, id, opt) {   // 1回の関わり。もどり値：どうなったか
    const st = ST[g.st], hour0 = hourOf(g), low = g.E < K.LOW; g.n++; if (id === 'rest') { g.E = Math.min(100, g.E + K.REST); g.T = Math.max(0, g.T - K.COST.rest); g.rests++; g.clr = Math.min(3, g.clr + 1); g.last = g.last || { act: 'rest', hour: hour0 }; return { id, ok: false, rest: true, end: g.T < .75 }; }
    g.E = Math.max(0, g.E - tire(g, id)); g.T = Math.max(0, g.T - K.COST[id]); const ok = id === g.need, love = id === 'play' ? g.k.like[opt] : 0; let nw = false, qk = false; if (id === 'play') { g.likeN[opt] = (g.likeN[opt] || 0) + 1; if (love > .7 && !g.liked.includes(opt)) { g.liked.push(opt); nw = true; } } g.all[id] = (g.all[id] || 0) + 1;
    const sc = (ok ? 2 : 0) + love * 1.2 + (low ? -.5 : 0) + gr(g) * .6, M = { st: g.st, act: id, opt: opt || null, hour: hour0, ok, love, s: sc }; if (ok) { g.ok++; g.met[id] = (g.met[id] || 0) + 1; if (g.k.quirk.need === id && g.st > 0) { g.quirk++; if (g.quirk === 1) qk = true; } } if (!g.best || sc > g.best.s) g.best = M; const need = g.need; if (ok) { if (g.T >= .75) nextNeed(g); } else g.clr = Math.min(3, g.clr + 1); return { id, opt, ok, love, nw, qk, need, end: g.T < .75, low };
  }
  function endDay(g) { let b = g.best; if (!b) b = { st: g.st, act: 'rest', opt: null, hour: g.last ? g.last.hour : 12, ok: true, love: 0 }; g.mems.push({ st: b.st, act: b.act, opt: b.opt, hour: b.hour, ok: b.ok, love: b.love, A: g.fam[(g.st) % g.fam.length] }); g.st++; if (g.st < NS) { g.need = null; startDay(g); return false; } return true; }
  const hourOf = g => { const f = 1 - g.T / K.DAY, a = ST[Math.min(NS - 1, g.st)].age; if (!g.work || a < .95) return 6.8 + f * 14; return f < .34 ? 6.4 + f * 5 : 16 + (f - .34) / .66 * 5; };
  const likeOf = id => D.likes.find(l => l.id === id), capOf = m => m.act === 'rest' ? '休む人のそばで、しずかな午後' : D.mem[m.st][NEEDS.indexOf(m.act)].replace('{p}', m.opt ? likeOf(m.opt).l[bandOf(ST[m.st].age)] : 'あそび');
  function wayOf(g) { const b = [0, 0, 0, 0, 0, 0]; ST.forEach(s => { const w = D.need0[bandOf(s.age)], t = w.reduce((a, c) => a + c, 0); w.forEach((v, i) => b[i] += v / t); }); let m = -1, r = 0; NEEDS.forEach((n, i) => { const v = (g.met[n] || 0) / Math.pow(b[i], .8) + i * 1e-6; if (v > m) { m = v; r = i; } }); return r; }
  function person(g) { const T = topTr(g.k), w = wayOf(g), n = g.k.n, out = []; out.push(`<b>${D.trn[T[0]]}子</b>で、${D.trn[T[1]]}ところもある。${D.ways[T[0]][w]}`); const lk = g.liked.slice().sort((a, b) => (g.likeN[b] || 0) - (g.likeN[a] || 0)); out.push(lk.length ? `すきなのは、<b>${lk.slice(0, 2).map(i => likeOf(i).nm).join('</b>と<b>')}</b>。いっしょに遊んだ時間が、部屋のたなに、のこっている。` : `すきなことは、まださがしているところ。これから見つける楽しみがある。`); if (g.quirk) out.push(`${D.needn[g.k.quirk.need]}ときに<b>${D.quirk[g.k.quirk.i].s}</b>くせは、18歳になっても、かわらない。`); return { T, w, out }; }
  // =====================================================================
  // 12) 記録（この端末の中だけ）
  // =====================================================================
  const LSK = 'simulab:kosodate-game'; let REC = { sg: {}, cap: {}, kids: [], n: 0 }; try { REC = Object.assign(REC, JSON.parse(localStorage.getItem(LSK) || '{}')); } catch (e) {} const save = () => { try { localStorage.setItem(LSK, JSON.stringify(REC)); } catch (e) {} };
  // =====================================================================
  // 13) 音：年齢で高さがかわる声と、小さな音
  // =====================================================================
  let AC = null, master = null, snd = false; function audio() { if (!snd) return; if (!AC) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return; AC = new C(); master = AC.createGain(); master.gain.value = .7; master.connect(AC.destination); } if (AC.state === 'suspended') AC.resume(); }
  function tone(f, at, len, v, type, f2) { if (!snd || !AC) return; const t = AC.currentTime + at, o = AC.createOscillator(), g = AC.createGain(); o.type = type || 'sine'; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + len); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .015); g.gain.exponentialRampToValueAtTime(.0008, t + len); o.connect(g); g.connect(master); o.start(t); o.stop(t + len + .02); }
  const f0of = (k, age) => ip([0, 1, 4, 8, 12, 15, 18], k.sex === 'b' ? [440, 380, 300, 265, 235, 145, 125] : [440, 385, 305, 275, 250, 225, 215], age);   // 声の高さ（Hz）は、このページのめやす
  function voice(k, age, kind) { if (!snd || !AC) return; const f = f0of(k, age), S = kind === 'cry' ? [[1, 1.32, .55], [1.05, 1.4, .6], [1, 1.25, .8]] : kind === 'joy' ? [[1.1, 1.5, .16], [1.2, 1.7, .16], [1.3, 1.9, .24]] : kind === 'ask' ? [[1, .95, .2], [1, 1.3, .3]] : [[1, .85, .4]]; let at = 0; for (const [a, b, l] of S) { const t = AC.currentTime + at, o = AC.createOscillator(), o2 = AC.createOscillator(), g = AC.createGain(), v = AC.createGain(); o.type = 'sawtooth'; o2.type = 'triangle'; for (const q of [o, o2]) { q.frequency.setValueAtTime(f * a * .92, t); q.frequency.linearRampToValueAtTime(f * b, t + l * .4); q.frequency.linearRampToValueAtTime(f * a * .84, t + l); } const vow = kind === 'cry' ? [900, 1500] : kind === 'joy' ? [850, 1300] : [500, 1000], s = lerp(1.35, 1, clamp(age / 14, 0, 1)); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.32, t + .05); g.gain.setValueAtTime(.32, t + l * .6); g.gain.linearRampToValueAtTime(0, t + l); vow.forEach((F, i) => { const b2 = AC.createBiquadFilter(); b2.type = 'bandpass'; b2.frequency.value = F * s; b2.Q.value = 5; o.connect(b2); b2.connect(g); }); v.gain.value = .25; o2.connect(v); v.connect(g); g.connect(master); o.start(t); o2.start(t); o.stop(t + l + .05); o2.stop(t + l + .05); at += l * (kind === 'joy' ? .85 : 1.12); } }
  const SE = { tap: () => tone(620, 0, .09, .12, 'triangle'), ok: () => [523, 659, 784].forEach((f, i) => tone(f, i * .09, .5, .13, 'sine')), ng: () => { tone(294, 0, .22, .09, 'sine', 262); }, new: () => [659, 784, 988, 1319].forEach((f, i) => tone(f, i * .08, .6, .12, 'sine')), mem: () => [392, 523, 494, 659, 587, 784].forEach((f, i) => tone(f, i * .22, 1.1, .10, 'sine')), rest: () => [440, 392, 330].forEach((f, i) => tone(f, i * .2, .7, .08, 'sine')), day: () => [523, 587, 659, 784, 880, 1047].forEach((f, i) => tone(f, i * .12, .5, .07, 'triangle')) };
  // =====================================================================
  // 14) 進行と、画面
  // =====================================================================
  const cv = $('kgMain'), cx = cv.getContext('2d'); let W = 343, HH = 343, DP = 1, vis = true, running = false, mode = 'game', T0 = 0;
  const U = { ph: 'title', t: 0, fam: ['ma', 'fa'], work: 0, lv: 0, sub: '', name: '' }; let G = null, sc = null, demo = null, CARD = null, LV2 = null;
  const helper = g => { const f = g.fam, a = f[g.ai % f.length]; return f.length > 1 ? f[(g.ai + 1) % f.length] : 'fr'; };
  function size() { DP = clamp(window.devicePixelRatio || 1, 1, 2); W = cv.clientWidth || 343; HH = cv.clientHeight || 343; cv.width = Math.round(W * DP); cv.height = Math.round(HH * DP); if (sc) { sc.old = null; prepRoom(sc, W, HH, DP); } }
  const msg = (h, c) => { $('kgMsg').innerHTML = h; $('kgMsg').className = 'kg-msg' + (c ? ' ' + c : ''); };
  const L = () => D.actl[bandOf(ST[G.st].age)];
  function syncScene() { sc.marks = G.marks.slice(0, G.st + 1); sc.deco = Object.keys(G.likeN).filter(i => G.likeN[i] >= 2 || G.liked.includes(i)).sort((a, b) => G.likeN[b] - G.likeN[a]); }
  function enterStage(first) { const st = ST[G.st]; const from = first ? st.age : sc.age; G.ai = G.st; if (first) { sc = newScene(G.k, st.age, G.st); sc.sea = seaOf(G.k, st.age); sc.hour = hourOf(G); } sc.A = G.fam[G.ai % G.fam.length]; sc.who = helper(G); sc.stage = G.st; syncScene(); if (!first) { sc.old = sc.room; } sc.act = 'grow'; const a0 = sc.age; sc.age = st.age; prepRoom(sc, W, HH, DP); sc.age = a0; sc.fade = 0; U.g0 = a0; U.s0 = sc.sea; U.s1 = seaOf(G.k, st.age); while (U.s1 < U.s0) U.s1 += 4; U.s1 += clamp(Math.floor(st.age - a0), 0, 2) * 4; U.h0 = sc.hour; const hn = hourOf(G), days = RM ? 1 : 4; U.h1 = hn + 24 * days - (Math.floor(sc.hour / 24)) * 0; U.ph = 'grow'; U.t = 0; U.len = first ? 1.6 : RM ? 1.8 : 3.0; if (!first) SE.day(); $('kgCtl').hidden = false; $('kgStart').hidden = true; $('kgEnd').hidden = true;
    let ex = ''; const mo = st.age * 12, prev = G.st ? ST[G.st - 1].age * 12 : 0; if (mo < 30) { const got = D.mile.filter(m => G.k.mm[m.id] <= mo && G.k.mm[m.id] > prev).map(m => `${m.nm}（${Math.floor(G.k.mm[m.id])}か月ごろ）`); if (got.length) ex = `<br><small>できるようになったこと：${got.slice(-3).join('・')}</small>`; } msg(`<b>${st.lb}</b>　${st.t.replace('{n}', G.k.n)}${ex}`, 'day'); panels(); }
  const signAmp = () => { const lv = G.lv, c = G.clr; if (lv === 0 || c >= 2) return 1; if (lv === 1) return c ? 1 : .88; return c ? .85 : ((T0 % 6.4) < 3.2 ? .72 : .12); };
  function toIdle(txt, cls) { U.ph = 'idle'; U.t = 0; sc.act = 'idle'; sc.need = G.need; sc.band = bandOf(ST[G.st].age); sc.u = 0; U.sub = ''; U.idleN = 0; msg(txt || (G.st === 0 && G.n === 0 ? `${G.k.n}が、何かを伝えています。<b>顔・手・体</b>をタップして、よく見よう。` : `どうしたのかな？ よく見て、関わり方をえらぼう。`), cls); const cryn = sc.band === 0 && !['space', 'play'].includes(G.need); voice(G.k, sc.age, cryn ? 'cry' : G.need === 'play' ? 'joy' : G.need === 'space' ? 'hum' : 'ask'); panels(); }
  const LK = ['顔', '手', '体'];
  function lookAt(i) { if (U.ph !== 'idle' || G.looks.includes(i)) return; audio(); SE.tap(); const c = G.lv === 2 ? K.LOOK * 2 : K.LOOK; G.T = Math.max(.8, G.T - c); G.looks.push(i); const b = bandOf(ST[G.st].age), q = G.k.quirk; let s = D.looks[b][NEEDS.indexOf(G.need)][i]; const qk = i === 1 && q.need === G.need; if (qk) s = D.quirk[q.i].t + (G.quirk ? `。<b>あ、いつものくせ</b>` : ''); if (G.E < K.LOW) s = 'つかれて、目がかすむ……。' + (i ? '少し休んでから、見よう' : s); U.look = { i, t: 0 }; let hint = ''; if (G.lv === 0 && G.looks.length >= 1) { const r = rng(G.seed + G.turn * 31), o = NEEDS.filter(n => n !== G.need); const w = o[Math.floor(r() * o.length)]; const pr = r() < .5 ? [G.need, w] : [w, G.need]; U.hint = pr; hint = `<br><small>もしかして：「${L()[pr[0]]}」か「${L()[pr[1]]}」？</small>`; } msg(`<b>${LK[i]}</b>　${s}。${hint}`); panels(); }
  function press(id) { if (U.ph !== 'idle') return; audio(); if (id === 'play' && !U.sub) { U.sub = 'play'; SE.tap(); msg('何をして遊ぶ？ 目がかがやくのは、どれだろう。'); panels(); return; } go(id); }
  function go(id, opt) { if (!canDo(G, id)) { msg('体力がたりません。<b>休む</b>のも、大事な関わりです。', 'warn'); return; } SE.tap(); const need = G.need, bn = bandOf(ST[G.st].age), txt = L()[id] || ''; U.h0 = sc.hour; const R = doAct(G, id, opt); U.R = R; U.h1 = hourOf(G); if (U.h1 < U.h0) U.h1 = U.h0 + .4; U.need = need; U.ph = 'act'; U.t = 0; U.len = RM ? 2.4 : 3.3; U.hint = null; sc.act = id; sc.opt = opt; sc.love = R.love; sc.u = 0; sc.need = need; if (id === 'rest') { SE.rest(); msg(`${helperName()}が見ていてくれるあいだ、お茶をひとくち。<b>体力 +${K.REST}</b>`, 'ok'); } else if (id === 'play') msg(`<b>${likeOf(opt).l[bn]}</b>で遊ぶ。`); else msg(`<b>${txt}</b>。`); if (R.ok) { const key = bn + need; if (!REC.sg[key]) { REC.sg[key] = 1; save(); } } panels(); }
  const helperName = () => { const w = AD[sc.who]; return w.nm; };
  function afterAct() { const R = U.R, bn = bandOf(ST[Math.min(NS - 1, sc.stage)].age); U.ph = 'react'; U.t = 0; U.len = R.rest ? .2 : 1.5; if (R.rest) return; let s = ''; if (R.ok) { sc.act = 'done'; SE.ok(); voice(G.k, sc.age, 'joy'); s = `<b>「${D.needn[R.need]}」だったんだね。</b>伝わって、ほっとした顔。`; if (R.qk) s += `<br><small>気づいたこと：${D.needn[R.need]}とき、${D.quirk[G.k.quirk.i].s}くせがある。</small>`; } else { sc.act = 'miss'; SE.ng(); s = `${D.miss[R.id]}`; if (R.id === 'play' && R.love > .7) s = 'でも、目がかがやいた！ ' + s; s += ' もう一度、よく見てみよう。'; } if (R.nw) { SE.new(); s += `<br><small>見つけた：<b>${likeOf(R.opt).nm}</b>がすきみたい。</small>`; } else if (R.id === 'play' && R.love < .4) s += `<br><small>${likeOf(R.opt).nm}には、あまりきょうみがないみたい。</small>`; if (R.low) s += '<br><small>あなたも、つかれています。休むのも大事。</small>'; msg(s, R.ok ? 'ok' : ''); }
  function dayEnd() { const last = endDay(G), m = G.mems[G.mems.length - 1]; REC.cap[m.st + '-' + m.act] = 1; save(); U.ph = 'memo'; U.t = 0; U.last = last; U.cap = capOf(m); CARD = memPic(m, 300, 240, 2); SE.mem(); msg(`<b>${ST[m.st].lb}の思い出</b><br>「${U.cap}」`, 'ok'); store(); panels(); }
  function store() { try { localStorage.setItem(LSK + ':run', G && G.st < NS ? JSON.stringify(G) : ''); } catch (e) {} }
  function memPic(m, w, h, q, sq) { const c = cvs(w * q, h * q), x = c.getContext('2d'); x.scale(q, q); const s = newScene(G.k, ST[m.st].age, m.st); s.sea = seaOf(G.k, s.age); s.hour = m.hour; s.A = m.A; s.who = G.fam.find(a => a !== m.A) || 'fr'; s.act = m.act; s.opt = m.opt; s.love = m.love; s.u = .8; s.dim = m.act === 'sleep' ? .5 : 0; s.marks = G.marks.slice(0, m.st + 1); s.deco = G.liked; prepRoom(s, w, h, q); drawRoom(x, s, w, h, 3.35 + m.st, -1); return c; }
  function start() { audio(); let nm = ($('kgName').value || '').trim().slice(0, 6); U.name = nm; const seed = (Date.now() ^ Math.floor(Math.random() * 1e9)) >>> 0; G = newRun(seed, { lv: U.lv, fam: U.fam.slice(), work: U.work, name: nm }); SE.tap(); enterStage(true); $('kgWrap').scrollIntoView({ block: 'nearest', behavior: RM ? 'auto' : 'smooth' }); }
  function next() { if (U.ph !== 'memo' || U.t < .5) return; if (U.last) leave(); else enterStage(false); }
  function leave() { U.ph = 'leave'; U.t = 0; sc.age = 18; msg(`<b>18歳の春</b>　荷物は、もう玄関に。${G.k.n}が、家を出る日。何て言おう？`, 'day'); store(); panels(); }
  const BYE = [['いってらっしゃい', '「いってきます」'], ['いつでも帰っておいで', '「うん。電話するね」'], ['だまって、手をふる', '「……ありがとう」']];
  function bye(i) { U.ph = 'bye'; U.t = 0; U.bye = i; msg(`${BYE[i][1]}<br>柱のきずは、${Math.round(G.marks[0].h)}cmから${Math.round(heightOf(G.k.sex, 17.5, G.k.z))}cmまで。`, 'ok'); voice(G.k, 18, 'ask'); SE.mem(); panels(); $('kgWrap').scrollIntoView({ block: 'nearest', behavior: RM ? 'auto' : 'smooth' }); }
  function finish() { U.ph = 'end'; U.t = 0; const p = person(G), ms = G.mems, big = ms.filter(m => m.st >= 5), pk = big.slice().sort((a, b) => (b.ok + b.love) - (a.ok + a.love))[0] || ms[ms.length - 1]; REC.n++; REC.kids.unshift({ n: G.k.n, t: `${D.trn[p.T[0]]}・${likeOf(G.liked[0] || 'book') && G.liked.length ? likeOf(G.liked[0]).nm : 'これから見つける'}` }); REC.kids = REC.kids.slice(0, 8); save(); msg(`いっしょにいた18年が、1さつのアルバムになりました。`, 'ok'); const alt = [0, 1, 2, 3, 4].filter(i => i !== p.T[0]); const a = alt[G.seed % 4];
    $('kgEnd').innerHTML = `<div class="kg-let"><p class="kg-from">${esc(G.k.n)}からの手紙</p><p>${ST[pk.st].lb}のころの、あの日のこと、おぼえてるよ。「${capOf(pk)}」。あのとき、うれしかった。</p><p class="kg-sig">${esc(G.k.n)}より</p></div><h3 class="kg-h3">${esc(G.k.n)}は、こんな子</h3><ul class="kg-per">${p.out.map(s => `<li>${s}</li>`).join('')}</ul><h3 class="kg-h3">思い出のアルバム（おすと大きく見られます）</h3><div class="kg-alb" id="kgAlb"></div><button type="button" class="kg-big kg-save" id="kgSave">アルバムを1まいの絵でほぞん</button><button type="button" class="kg-big" id="kgAgain">つぎの子に会う</button><p class="kg-alt"><b>もし、生まれつきの気質がちがったら？</b> 同じ関わり方でも、「${D.trn[a]}」子なら、こんなふうに育ったかもしれません。<br>「${D.ways[a][p.w]}」</p>`;
    let i = 0; const box = $('kgAlb'); (function add() { if (U.ph !== 'end' || i >= ms.length) return; const m = ms[i++], f = document.createElement('button'); f.type = 'button'; f.setAttribute('aria-label', `${ST[m.st].lb}：${capOf(m)}`); const c = memPic(m, 190, 152, 1.5); f.appendChild(c); const s = document.createElement('span'); s.innerHTML = `<b>${ST[m.st].lb}</b>${esc(capOf(m))}`; f.appendChild(s); f.addEventListener('click', () => { SE.tap(); CARD = memPic(m, 300, 240, 2); U.cap = capOf(m); U.show = m; msg(`<b>${ST[m.st].lb}</b>　「${U.cap}」`, 'ok'); $('kgWrap').scrollIntoView({ block: 'nearest', behavior: RM ? 'auto' : 'smooth' }); }); box.appendChild(f); setTimeout(add, 30); })();
    CARD = memPic(pk, 300, 240, 2); U.show = pk; U.cap = capOf(pk); $('kgAgain').addEventListener('click', title); $('kgSave').addEventListener('click', saveImg); store(); panels(); books(); }
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  function wrapT(x, s, X, Y, w, lh, mx) { let l = '', n = 0; for (const c of s) { if (x.measureText(l + c).width > w && !'、。」！？'.includes(c)) { x.fillText(l, X, Y + n * lh); n++; l = c; if (n >= mx) return n; } else l += c; } x.fillText(l, X, Y + n * lh); return n + 1; }
  function albumImg() { const c = cvs(1080, 1500), x = c.getContext('2d'); x.fillStyle = '#f3e7cf'; x.fillRect(0, 0, 1080, 1500); const r = rng(3); x.fillStyle = 'rgba(140,100,50,.06)'; for (let i = 0; i < 2600; i++) x.fillRect(r() * 1080, r() * 1500, 3, 1.4); x.fillStyle = '#5a3a22'; x.textAlign = 'center'; x.font = `800 52px ${FONT}`; x.fillText(`${G.k.n}の、18年`, 540, 88); const p = person(G); x.font = `600 25px ${FONT}`; x.fillStyle = '#7a5a3c'; x.fillText(`${D.trn[p.T[0]]}子。${G.liked.length ? 'すきなのは、' + likeOf(G.liked[0]).nm : 'すきなことは、これから見つける'}`, 540, 134); x.textAlign = 'left'; G.mems.forEach((m, i) => { const X = 40 + (i % 3) * 340, Y = 170 + Math.floor(i / 3) * 312; x.save(); x.translate(X + 160, Y + 145); x.rotate((i % 2 ? 1 : -1) * .012 * (1 + i % 3)); x.fillStyle = 'rgba(70,40,16,.22)'; x.fillRect(-152, -138, 314, 290); x.fillStyle = '#fffdf7'; x.fillRect(-158, -144, 314, 290); x.drawImage(memPic(m, 294, 206, 1), -148, -134); x.fillStyle = '#b0603a'; x.font = `800 17px ${FONT}`; x.fillText(ST[m.st].lb, -146, 94); x.fillStyle = '#4a3424'; x.font = `600 17px ${FONT}`; wrapT(x, capOf(m), -146, 116, 290, 22, 2); x.restore(); }); x.textAlign = 'center'; x.fillStyle = '#8a6a48'; x.font = `600 22px ${FONT}`; x.fillText('子育てゲーム｜シミュラボ  shimulabo.com', 540, 1466); return c; }
  function saveImg() { try { albumImg().toBlob(b => { const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'album.png'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); $('kgSave').textContent = 'ほぞんしました'; }); } catch (e) { $('kgSave').textContent = 'ほぞんできませんでした'; } }
  function title() { U.ph = 'title'; U.t = 0; U.show = null; G = null; sc = null; demo = newKid((Math.random() * 1e9) | 0); msg('この子は、いま、なにを伝えたい？ <b>顔と手足</b>を見て、18年を見守ろう。'); panels(); }
  // ---- 操作のボタン ----
  const IC = { sleep: '<path d="M19 14.5A8 8 0 0 1 9.5 5a8 8 0 1 0 9.5 9.5z"/>', eat: '<path d="M4 11h16a8 8 0 0 1-16 0zM8 20h8M9 7c0-1.500 1-1.500 1-3M14 7c0-1.500 1-1.500 1-3"/>', play: '<circle cx="12" cy="12" r="8.500"/><path d="M4 10c5 1 11 1 16 0M12 3.500c-3 5-3 12 0 17"/>', talk: '<path d="M4 5h16v11h-8l-4 4v-4H4z"/><path d="M8 9h8M8 12h5"/>', space: '<path d="M2.500 12S6 5.500 12 5.500 21.500 12 21.500 12 18 18.500 12 18.500 2.500 12 2.500 12z"/><circle cx="12" cy="12" r="3"/>', care: '<path d="M12 20S4 15 4 9.200A4.200 4.200 0 0 1 12 7a4.200 4.200 0 0 1 8 2.200C20 15 12 20 12 20z"/>', rest: '<path d="M5 9h11v6a4 4 0 0 1-4 4H9a4 4 0 0 1-4-4zM16 10.500h2a2 2 0 0 1 0 4.500h-2M9 6V4M12.500 6V4"/>' };
  const dots = n => { let s = ''; for (let i = 0; i < n; i++) s += '●'; return s; };
  function panels() {
    const p = U.ph, ti = p === 'title'; $('kgStart').hidden = !ti; $('kgCtl').hidden = ti || p === 'end'; $('kgEnd').hidden = p !== 'end'; $('kgBooks').hidden = !(ti || p === 'end'); if (ti) { let run = null; try { run = JSON.parse(localStorage.getItem(LSK + ':run') || 'null'); } catch (e) {} U.saved = run && run.v === 1 && run.st < NS ? run : null; $('kgResume').hidden = !U.saved; if (U.saved) $('kgResume').textContent = `${U.saved.k.n}（${ST[U.saved.st].lb}）のつづきから`; famUI(); books(); return; }
    if (p === 'end' || !G) return; const on = p === 'idle', C = $('kgCtl'); if (p === 'memo') { C.innerHTML = `<button type="button" class="kg-big" id="kgNext">${U.last ? '18歳の春へ' : 'つぎの日々へ'}</button>`; $('kgNext').addEventListener('click', next); return; } if (p === 'leave') { C.innerHTML = `<div class="kg-bye">${BYE.map((b, i) => `<button type="button" data-bye="${i}">${b[0]}</button>`).join('')}</div>`; return; } if (p === 'bye') { C.innerHTML = '<button type="button" class="kg-big" id="kgAlbGo">アルバムをひらく</button>'; $('kgAlbGo').addEventListener('click', finish); return; }
    const b = bandOf(ST[Math.min(NS - 1, G.st)].age), dis = on ? '' : ' disabled'; let h = `<div class="kg-look"><span>よく見る</span>${LK.map((n, i) => `<button type="button" data-look="${i}"${on && !G.looks.includes(i) ? '' : ' disabled'}>${n}</button>`).join('')}</div>`; if (U.sub === 'play' && on) { h += `<div class="kg-opt">${opts(G).map(id => `<button type="button" data-opt="${id}"><canvas width="120" height="108" data-prop="${id}"></canvas><b>${likeOf(id).l[b]}</b>${G.liked.includes(id) ? '<i>すき！</i>' : G.likeN[id] ? '<i class="d">やったことがある</i>' : '<i class="d">はじめて</i>'}</button>`).join('')}</div><button type="button" class="kg-rest" data-back="1">ほかの関わり方にする</button>`; }
    else { h += `<div class="kg-act">${NEEDS.map(id => { const c = canDo(G, id); return `<button type="button" data-act="${id}"${on && c ? '' : ' disabled'} class="${on && U.hint && U.hint.includes(id) ? 'hint' : ''}"><svg viewBox="0 0 24 24" aria-hidden="true">${IC[id]}</svg><b>${L0(b)[id]}</b><small>時間${dots(K.COST[id])}<br>体力−${tire({ st: Math.min(NS - 1, G.st) }, id)}</small></button>`; }).join('')}</div><button type="button" class="kg-rest${on && G.E < K.LOW ? ' need' : ''}" data-act="rest"${dis}><svg viewBox="0 0 24 24" aria-hidden="true">${IC.rest}</svg><b>休む</b><small>${sc ? AD[sc.who].nm : ''}にたのむ<br>時間${dots(3)} 体力＋${K.REST}</small></button>`; }
    C.innerHTML = h; C.querySelectorAll('[data-prop]').forEach(c => { const x = c.getContext('2d'); x.translate(60, 98); x.scale(2, 2); prop(x, c.dataset.prop, 1, b, .3, b === 3 && c.dataset.prop === 'music' ? .6 : 1); });
  } const L0 = b => D.actl[b];
  function famUI() { const box = $('kgFam'); if (!box.children.length) { for (const id of ['ma', 'fa', 'ba', 'ji', 'mb', 'fb']) { const b = document.createElement('button'); b.type = 'button'; b.dataset.fam = id; const c = cvs(132, 132), x = c.getContext('2d'), a = AD[id]; x.fillStyle = shade(a.top, .55); x.fillRect(0, 0, 132, 132); x.translate(66, 78); x.save(); x.scale(1.2, 1.2); x.fillStyle = a.top; ell(x, 0, 56, 44, 26); x.fill(); x.restore(); cap(x, 0, 20, 0, 52, 13, 14, shade2(a.skin, -.12), 1); x.scale(37, 37); face(x, a, mE(EX.smile, { yaw: .2, hd: 0, gx: 0, gy: 0 }), 0, 1); b.appendChild(c); const s = document.createElement('span'); s.textContent = a.nm; b.appendChild(s); box.appendChild(b); } } [...box.children].forEach(b => { const on = U.fam.includes(b.dataset.fam); b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); document.querySelectorAll('[data-lv]').forEach(b => { b.classList.toggle('on', +b.dataset.lv === U.lv); b.setAttribute('aria-pressed', +b.dataset.lv === U.lv); }); document.querySelectorAll('[data-work]').forEach(b => { b.classList.toggle('on', +b.dataset.work === U.work); b.setAttribute('aria-pressed', +b.dataset.work === U.work); }); }
  function books() { const n = Object.keys(REC.sg).length, c = Object.keys(REC.cap).length; $('kgBookN').textContent = `${n} / 24`; $('kgBook').innerHTML = D.bandn.map((bn, b) => `<div><h3>${bn}</h3>${NEEDS.map((nd, i) => REC.sg[b + nd] ? `<span class="got"><b>${D.needn[nd]}</b>${D.looks[b][i][1]}</span>` : '<span>？</span>').join('')}</div>`).join(''); $('kgKids').innerHTML = REC.kids.length ? `<p>見送った子：${REC.n}人　見つけた思い出の場面：${c} / 72</p><ul>${REC.kids.map(k => `<li><b>${esc(k.n)}</b>　${esc(k.t)}</li>`).join('')}</ul>` : ''; }
  $('kgPanel').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || b.disabled) return; const d = b.dataset; if (d.act) press(d.act); else if (d.look) lookAt(+d.look); else if (d.opt) go('play', d.opt); else if (d.back) { U.sub = ''; msg('どうしたのかな？ よく見て、関わり方をえらぼう。'); panels(); } else if (d.bye) bye(+d.bye); else if (d.fam) { const f = U.fam, i = f.indexOf(d.fam); if (i >= 0) { if (f.length > 1) f.splice(i, 1); } else { if (f.length >= 3) f.shift(); f.push(d.fam); } famUI(); } else if (d.lv) { U.lv = +d.lv; famUI(); } else if (d.work) { U.work = +d.work; famUI(); } else if (b.id === 'kgGo') start(); else if (b.id === 'kgResume' && U.saved) { audio(); G = U.saved; G.k.mm = G.k.mm || {}; enterStage(true); } });
  const sync = () => { for (const id of ['kgSnd', 'labSnd']) if ($(id)) { $(id).textContent = snd ? '🔊 音あり' : '🔇 音なし'; $(id).setAttribute('aria-pressed', snd); } }; $('kgSnd').addEventListener('click', () => { snd = !snd; audio(); sync(); if (snd) SE.ok(); });
  cv.addEventListener('click', e => { audio(); const r = cv.getBoundingClientRect(), X = (e.clientX - r.left) / r.width * W, Y = (e.clientY - r.top) / r.height * HH; if (U.ph === 'title') { start(); return; } if (U.ph === 'memo') { next(); return; } if (U.ph === 'act') { U.t = Math.max(U.t, U.len * .8); return; } if (U.ph === 'react') { U.t = U.len; return; } if (U.ph === 'idle') { let b = -1, bd = 46; spots().forEach((s, i) => { const d = Math.hypot(X - s[0], Y - s[1]); if (d < bd && !G.looks.includes(i)) { bd = d; b = i; } }); if (b >= 0) lookAt(b); } });
  const toPx = (s, p) => [(p[0] - s.view[0]) * s.kk, (p[1] - s.view[1]) * s.kk];
  function spots() { const f = sc.F && sc.F.kid; if (!f || !sc.view) return []; const a = toPx(sc, f.head), h = toPx(sc, f.hN), b = toPx(sc, sc.pos === 'lie' ? f.foot : f.knee); if (Math.hypot(a[0] - h[0], a[1] - h[1]) < 40) { h[0] = a[0] - 40; h[1] = a[1] + 18; } if (Math.hypot(b[0] - h[0], b[1] - h[1]) < 34) b[1] += 34; return [a, h, [b[0], Math.min(b[1], HH - 22)]]; }
  // ---- 時間を進める ----
  function step(dt) {
    T0 += dt; U.t += dt; if (U.look) { U.look.t += dt; if (U.look.t > 2) U.look = null; } if (U.ph === 'title' || !sc) return; const dimT = sc.act === 'sleep' && U.ph === 'act' ? ss(U.t / 1.6) * .8 : 0; sc.dim += (dimT - sc.dim) * Math.min(1, dt * 4); sc.low = G && G.E < K.LOW;
    if (U.ph === 'grow') { const u = clamp(U.t / U.len, 0, 1), e = ss(u); sc.age = lerp(U.g0, ST[G.st].age, e); sc.band = bandOf(sc.age); sc.sea = lerp(U.s0, U.s1, e); sc.hour = lerp(U.h0, U.h1, e); sc.fade = ss(u * 1.8); if (u >= 1) { sc.old = null; sc.sea = U.s1 % 4; sc.hour = hourOf(G); toIdle(); } }
    else if (U.ph === 'idle') { sc.sg = signAmp(); sc.hour += (hourOf(G) - sc.hour) * Math.min(1, dt * 2); if (U.t > 9 + U.idleN * 9) { U.idleN++; if (sc.band === 0 && !['play', 'space'].includes(G.need)) voice(G.k, sc.age, 'cry'); } }
    else if (U.ph === 'act') { const u = clamp(U.t / U.len, 0, 1); sc.u = u; sc.hour = lerp(U.h0, U.h1, ss(u)); if (u >= 1) afterAct(); }
    else if (U.ph === 'react' && U.t >= U.len) { if (U.R.end) dayEnd(); else { const jump = G.work && ST[G.st].age > .95 && U.h0 < 9 && U.h1 >= 15.9; toIdle(jump ? `${ST[G.st].age < 6 ? '園' : '学校'}から帰ってきた。おかえり。いまは、どんな気持ち？` : U.R.rest ? 'ひと休みして、もう一度。どうしたのかな？' : U.R.ok ? '' : 'さっきより、サインがはっきりしてきた。よく見てみよう。'); } }
  }
  // ---- 描く ----
  const pill = (x, X, Y, w, h) => { x.fillStyle = 'rgba(60,38,22,.74)'; rr(x, X, Y, w, h, h / 2); x.fill(); };
  function hud(x) { x.textBaseline = 'middle'; x.font = `800 13px ${FONT}`; const a = U.ph === 'grow' ? sc.age : ST[Math.min(NS - 1, sc.stage)].age, lb = U.ph === 'grow' ? (a < 1 ? `${Math.floor(a * 12)}か月` : `${Math.floor(a)}歳`) : ST[sc.stage].lb, s = `${G.k.n}　${lb}`; x.textAlign = 'left'; const w = x.measureText(s).width + 24; pill(x, 8, 8, w, 27); x.fillStyle = '#fff'; x.fillText(s, 20, 22); const w2 = 118, X = W - w2 - 8; pill(x, X, 8, w2, 27); x.fillStyle = '#fff'; x.font = `700 12px ${FONT}`; x.fillText('体力', X + 11, 22); x.fillStyle = 'rgba(255,255,255,.25)'; rr(x, X + 40, 17, 66, 9, 4.5); x.fill(); U.eS = U.eS === undefined ? G.E : lerp(U.eS, G.E, .12); const c = U.eS < K.LOW ? '#f08a5a' : '#8fd09a'; x.fillStyle = c; rr(x, X + 40, 17, Math.max(9, 66 * U.eS / 100), 9, 4.5); x.fill();
    // 1日の時間（太陽が動く）
    const bx = 8, bw = Math.min(210, W - 16), by = HH - 27; pill(x, bx, by, bw, 18); const f = U.ph === 'grow' ? (sc.hour % 24) / 24 : 1 - G.T / K.DAY; U.fS = U.fS === undefined || U.ph === 'grow' ? f : lerp(U.fS, U.ph === 'memo' ? 1 : f, .1); const tx = bx + 34, tw = bw - 68; x.font = `700 11px ${FONT}`; x.fillStyle = '#ffe6b0'; x.fillText('朝', bx + 12, by + 9.5); x.fillText('夜', bx + bw - 23, by + 9.5); const g = x.createLinearGradient(tx, 0, tx + tw, 0); g.addColorStop(0, '#ffd59a'); g.addColorStop(.45, '#bfe3f5'); g.addColorStop(.75, '#ffb27a'); g.addColorStop(1, '#4a4f86'); x.fillStyle = g; rr(x, tx, by + 7, tw, 4, 2); x.fill(); const sx = tx + tw * clamp(U.fS, 0, 1); x.fillStyle = '#ffca45'; ell(x, sx, by + 9, 6, 6); x.fill(); x.strokeStyle = '#fff3cf'; x.lineWidth = 1.6; x.stroke(); x.textBaseline = 'alphabetic'; }
  function draw() { const x = cx, dt = U.dt || .016; x.setTransform(DP, 0, 0, DP, 0, 0); if (U.ph === 'title') { drawWalk(x, dt); return; } if (U.ph === 'leave' || U.ph === 'bye') { drawLeave(x, dt); return; } if (U.ph === 'end') { drawBook(x); return; } let z = null; if (U.look && U.ph === 'idle') { const s = spots()[U.look.i]; if (s) { const q = ss(U.look.t / .35) * (1 - ss((U.look.t - 1.6) / .4)); z = [clamp(s[0], 60, W - 60), clamp(s[1], 60, HH - 60), 1 + q * (RM ? .25 : .75)]; } }
    drawRoom(x, sc, W, HH, T0, dt, z); if (U.ph === 'idle' && !U.look && !U.sub) spots().forEach((s, i) => { if (G.looks.includes(i)) return; const p = 1 + Math.sin(T0 * 4 + i) * .07; x.lineWidth = 3; x.strokeStyle = 'rgba(70,40,20,.35)'; ell(x, s[0], s[1] + 1, 15 * p, 15 * p); x.stroke(); x.strokeStyle = '#fff6d8'; x.lineWidth = 2.4; ell(x, s[0], s[1], 15 * p, 15 * p); x.stroke(); x.fillStyle = 'rgba(255,240,190,.22)'; x.fill(); }); hud(x); if (U.ph === 'memo') drawCard(x, ss(U.t / .5)); }
  function drawCard(x, u) { if (!CARD) return; x.fillStyle = `rgba(58,34,18,${.45 * u})`; x.fillRect(0, 0, W, HH); const w = Math.min(W * .84, HH * 1.0), h = w * .8, s = lerp(1.25, 1, u); x.save(); x.translate(W / 2, HH / 2 + 4); x.rotate(-.035 * u); x.scale(s, s); x.globalAlpha = u; x.fillStyle = 'rgba(0,0,0,.3)'; x.fillRect(-w / 2 + 5, -h / 2 - 8, w + 4, h + 50); x.fillStyle = '#fffdf7'; x.fillRect(-w / 2 - 2, -h / 2 - 14, w + 4, h + 50); x.drawImage(CARD, -w / 2 + 8, -h / 2 - 4, w - 16, h - 12); x.fillStyle = '#4a3424'; x.font = `700 13px ${FONT}`; x.textAlign = 'center'; let f = 14; do { x.font = `700 ${f}px ${FONT}`; f -= .5; } while (x.measureText(U.cap).width > w - 18 && f > 9); x.fillText(U.cap, 0, h / 2 + 14); x.restore(); }
  function drawBook(x) { const g = x.createLinearGradient(0, 0, W, HH); g.addColorStop(0, '#b98a57'); g.addColorStop(1, '#8c5f36'); x.fillStyle = g; x.fillRect(0, 0, W, HH); x.strokeStyle = 'rgba(70,36,14,.22)'; x.lineWidth = 1; for (let i = 0; i < 16; i++) { x.beginPath(); x.moveTo(0, i * HH / 15); x.bezierCurveTo(W * .3, i * HH / 15 + 6, W * .6, i * HH / 15 - 6, W, i * HH / 15 + 3); x.stroke(); } const s0 = seaOf(G.k, 18); leaves(x, 0, 0, W, HH, 0, T0, 14, .9); const c = U.cap; drawCard(x, 1); }
  // ---- はじまりの画面：手をつないで歩くうちに、大きくなる ----
  const outS = { S: {} };
  function drawWalk(x, dt) { const D1 = 15, c = (U.t % (D1 + 2.4)), u = clamp(c / D1, 0, 1), age = 18 * Math.pow(u, 1.45) + .05, k = demo, vh = 212, kk = HH / vh, vw = W / kk, v = [-vw / 2 + 24, 24 - vh, vw, vh], hour = 7.2 + u * 10.2, sea = u * 7.9; outS.k = k; x.save(); x.scale(kk, kk); x.translate(-v[0], -v[1]); const scr = U.t * 34; const O = outdoor(x, v, hour, sea, scr, T0); const a = AD[U.fam[0]], a2 = U.fam[1] && AD[U.fam[1]], d = dims(age, heightOf(k.sex, age, k.z)), ph = U.t * 5.2, o = outfit(k, age, sea, ''), items = []; const sh = (X, w) => items.push({ g: q => soft(q, X + 6, 5, w, w * .18, .5) }); const held = age < 1.15, ax = 0, kx = lerp(34, 48, clamp((age - 1) / 10, 0, 1)); if (a2) { sh(-46, 26); items.push({ f: 'b', X: -46, Y: 0, dir: 1, p: kWalk(a2.d, ph + 1.4, { nk: .04 }), e: EX.smile, o: a2, d: a2.d }); } sh(ax, 26);
    const ks = shOf(d, kWalk(d, ph * 1.0, {})), hand = !held && age < 9.5, KY = 4, hx = lerp(18, 25, clamp(age / 9, 0, 1)), hy = Math.max(-72, KY + ks[1] - d.arm * .55), ap = kWalk(a.d, ph, { nk: age < 9 ? .12 : .02, gx: 1, gy: age < 9 ? .8 : 0 }, (Q, r) => { if (held) { r.hN = [a.H * .20, Q.s[1] + a.H * .25]; r.hF = [a.H * .15, Q.s[1] + a.H * .13]; } else if (hand) r.hF = [hx, hy + 2]; });
    if (held) { items.push({ f: 'a', X: ax, Y: 0, dir: 1, p: ap, e: EX.smile, o: a, d: a.d, part: 1 }); const s = shOf(a.d, ap); items.push({ f: 'kid', X: ax + a.H * .175, Y: s[1] + a.H * .22, dir: 1, p: mk(d, { hx: 0, hy: 0, rot: -.95, yaw: .5, lf: 1, kN: 1, kF: 1 }, (Q, r) => ({ fN: [d.leg * .55, d.leg * .56], fF: [d.leg * .66, d.leg * .44], hN: [Q.s[0] + d.arm * .5, Q.s[1] + d.arm * .1], hF: [Q.s[0] + d.arm * .6, Q.s[1]] })), e: EX.smile, o, d }); items.push({ f: 'a', X: ax, Y: 0, dir: 1, p: ap, e: EX.smile, o: a, d: a.d, part: 2 }); }
    else { items.push({ f: 'a', X: ax, Y: 0, dir: 1, p: ap, e: EX.smile, o: a, d: a.d }); sh(kx, d.H * .16); const f = clamp(1.6 - age * .04, .95, 1.6); if (age > 6 && age < 12.4 || age >= 12.4) items.push({ g: q => { const Y = KY - d.H + d.hh + d.nk + d.tor * .1; q.save(); q.translate(kx - d.sw * .62, Y + d.tor * .95 + Math.cos(ph * f * 2) * .6); if (age < 12.4) { q.scale(.92, .92); randoseru(q, -7, 0, d.H / 135 * .95); } else { q.fillStyle = '#3a5068'; rr(q, -14, -d.tor * .86, 20, d.tor * .80, 7); q.fill(); q.fillStyle = 'rgba(255,255,255,.14)'; rr(q, -13, -d.tor * .82, 8, d.tor * .72, 5); q.fill(); } q.restore(); } }); items.push({ f: 'kid', X: kx, Y: KY, dir: 1, p: kWalk(d, ph * f, { tor: age < 2.4 ? .02 : .04, nk: hand ? -.06 : 0, hd: wave(T0, 3, age < 4 ? .06 : .02) }, (Q, r) => { if (hand) r.hN = [ax + hx - kx, hy - KY]; if (age < 2) r.hF = [Q.s[0] + d.arm * .5, Q.s[1] + d.arm * .1]; }), e: age < 9 ? EX.joy : EX.smile, o, d }); }
    drawItems(x, outS, items, T0, dt); x.save(); x.globalCompositeOperation = 'multiply'; x.fillStyle = grad(TINT, hour)[0]; x.fillRect(...v); x.restore(); leaves(x, ...v, O.s0, T0, 22, 1 - O.f); x.restore();
    x.textAlign = 'left'; x.textBaseline = 'middle'; x.font = `800 ${W > 600 ? 26 : 21}px ${FONT}`; const s = age < 1 ? `${Math.max(1, Math.floor(age * 12))}か月` : `${Math.floor(age)}歳`, w = x.measureText(s).width + 32; pill(x, W - w - 12, 12, w, W > 600 ? 44 : 38); x.fillStyle = '#fff'; x.fillText(s, W - w + 4, W > 600 ? 35 : 32); x.textBaseline = 'alphabetic'; }
  function drawLeave(x, dt) { const k = G.k, by = U.ph === 'bye', vh = 214, kk = HH / vh, vw = W / kk, v = [-vw / 2 + 30, 26 - vh, vw, vh], age = 18, d = dims(age, heightOf(k.sex, 17.5, k.z)), o = outfit(k, 17.9, 0, ''), items = [], t = U.t; outS.k = k; x.save(); x.scale(kk, kk); x.translate(-v[0], -v[1]); outdoor(x, v, 8.4 + Math.min(t, 8) * .05, .05, 40, T0); const go1 = by ? ss(t / 2.6) : 0, back = by && t > 2.7 && t < 6.6, go2 = by ? clamp((t - 6.8) / 5, 0, 1) : 0, X = 74 + go1 * Math.min(44, vw * .16) + go2 * 90, sc2 = 1 - go2 * .16, moving = by && ((t > .05 && t < 2.6) || (t > 6.8 && t < 11.8)); const fam = G.fam; const sh = (q, w) => items.push({ g: c => soft(c, q + 6, 5, w, w * .18, .5) }); fam.slice(0, 3).forEach((id, i) => { const a = AD[id], X2 = 14 - i * 36, wv = by && (U.bye === 2 ? t > .3 : t > 2.6); sh(X2, 24); items.push({ f: 'a' + i, X: X2, Y: -2 + (i % 2) * -4, dir: 1, p: kStand(a.d, T0 + i, { yaw: .55, nk: .02 }, (Q, r) => { if (wv && i % 2) r.hN = [Q.s[0] - a.d.arm * .40 + wave(T0 + i * .4, 6, 6), Q.s[1] - a.d.arm * .42]; else if (wv) r.hF = [Q.s[0] + a.d.arm * .42 + wave(T0 + i * .4, 6, 7), Q.s[1] - a.d.arm * .60]; else { r.hN = [Q.b[0], Q.b[1]]; r.hF = [Q.b[0] + 5, Q.b[1] + 1]; } }), e: i === 0 ? (by ? mE(EX.smile, { tr: .35 }) : EX.wist) : EX.smile, o: mE(a, { pat: '' }), d: a.d }); }); sh(X, 24 * sc2); const dir = moving ? 1 : -1; items.push({ g: c => { c.save(); c.translate(X - dir * d.sw * .55, 2 - d.leg * sc2); c.scale(sc2 * dir, sc2); c.fillStyle = '#3f6f8f'; rr(c, -17, -d.tor * .86, 24, d.tor * .88, 8); c.fill(); c.fillStyle = 'rgba(255,255,255,.16)'; rr(c, -15, -d.tor * .8, 9, d.tor * .74, 5); c.fill(); c.fillStyle = '#e3aa3c'; rr(c, -13, -d.tor * .42, 13, 3, 1); c.fill(); c.restore(); } }); const kp = moving ? kWalk(d, T0 * 5.4, {}) : kStand(d, T0, { yaw: .5, hd: wave(T0, .8, .02) }, (Q, r) => { if (back) r.hF = [Q.s[0] + d.arm * .40 + wave(T0, 7, 8), Q.s[1] - d.arm * .70]; }); items.push({ f: 'kid', X, Y: 2 - go2 * 6, dir, p: kp, e: back ? EX.joy : EX.smile, o: mE(o, { sc: sc2 }), d }); items.push({ g: c => { c.save(); c.translate(X + 27 * sc2, 6 - go2 * 6); c.scale(sc2, sc2); c.fillStyle = 'rgba(50,28,12,.28)'; ell(c, 4, 0, 15, 3); c.fill(); const gg = c.createLinearGradient(-10, -40, 12, 0); gg.addColorStop(0, '#e6b45a'); gg.addColorStop(1, '#a8742a'); c.fillStyle = gg; rr(c, -11, -38, 22, 36, 4); c.fill(); c.strokeStyle = 'rgba(110,70,20,.5)'; c.lineWidth = 1; for (const q of [-5, 0, 5]) { c.beginPath(); c.moveTo(q, -35); c.lineTo(q, -5); c.stroke(); } c.strokeStyle = '#5a4636'; c.lineWidth = 2; c.beginPath(); c.moveTo(-5, -38); c.lineTo(-5, -52); c.lineTo(5, -52); c.lineTo(5, -38); c.stroke(); c.restore(); } }); drawItems(x, outS, items, T0, dt); x.save(); x.globalCompositeOperation = 'multiply'; x.fillStyle = '#fff1dd'; x.fillRect(...v); x.restore(); leaves(x, ...v, 0, T0, by ? 60 : 30, 1); x.restore(); }
  // =====================================================================
  // 15) 実験：公的な調査の数字を、動かして見る
  // =====================================================================
  const lc = $('labCv'), lx = lc.getContext('2d'); let LW = 343, LH = 470; const LB = { tab: 'grow', key: 'h', sex: 'b', age: 1, mo: 12, band: 2, wake: 6.5, S: {}, aS: 1 }; const LK1 = { b: Object.assign(newKid(11), { sex: 'b', z: 0, hair: 'short', pal: 1, hc: 0, sk: 0 }), g: Object.assign(newKid(12), { sex: 'g', z: 0, hair: 'bob', pal: 0, hc: 1, sk: 0 }) };
  const CB = '#2c6e8f', CG = '#c65f3f', INK = '#4a3424'; function lsize() { const q = clamp(window.devicePixelRatio || 1, 1, 2); LW = lc.clientWidth || 343; LH = lc.clientHeight || 470; lc.width = LW * q; lc.height = LH * q; lx.setTransform(q, 0, 0, q, 0, 0); }
  const paper = x => { const g = x.createLinearGradient(0, 0, 0, LH); g.addColorStop(0, '#fffaf0'); g.addColorStop(1, '#f6e9d2'); x.fillStyle = g; x.fillRect(0, 0, LW, LH); };
  const txt = (x, s, X, Y, f, c, al) => { x.font = f + ' ' + FONT; x.fillStyle = c || INK; x.textAlign = al || 'left'; x.fillText(s, X, Y); };
  function floorL(x, y) { const g = x.createLinearGradient(0, y - 10, 0, LH); g.addColorStop(0, '#d8ab74'); g.addColorStop(1, '#c08a52'); x.fillStyle = g; x.fillRect(0, y - 8, LW, LH - y + 8); x.strokeStyle = 'rgba(90,50,20,.28)'; x.lineWidth = 1; for (let i = -8; i < 24; i++) { x.beginPath(); x.moveTo(LW / 2 + (i - 8) * 40, y - 8); x.lineTo(LW / 2 + (i - 8) * 66, LH); x.stroke(); } }
  const spd = (s, k, a) => D.speed[s][k][clamp(Math.floor(a), 0, 16)];
  function labGrow(x, dt) {
    const k = LB.key === 'w' ? 'w' : 'h', sp = LB.key === 'v', a = LB.age, X0 = 40, X1 = LW - 12, Y0 = 34, Y1 = 214, gx = v => lerp(X0, X1, v / 17.5), mx = sp ? 26 : k === 'h' ? 180 : 70, gy = v => lerp(Y1, Y0, v / mx); x.lineWidth = 1; for (let v = 0; v <= mx; v += sp ? 5 : k === 'h' ? 30 : 10) { x.strokeStyle = 'rgba(120,80,40,.16)'; x.beginPath(); x.moveTo(X0, gy(v)); x.lineTo(X1, gy(v)); x.stroke(); txt(x, v, X0 - 6, gy(v) + 4, '600 11px', '#7a5f45', 'right'); } for (let v = 0; v <= 17; v += v < 6 ? 2 : 3) txt(x, v + (v === 0 ? '歳' : ''), gx(v), Y1 + 16, '600 11px', '#7a5f45', 'center'); txt(x, sp ? '1年でのびた身長（cm）' : k === 'h' ? '身長（cm）' : '体重（kg）', 8, 20, '700 12px', INK);
    txt(x, '●男子', LW - 92, 20, '700 12px', CB); txt(x, '●女子', LW - 46, 20, '700 12px', CG);
    if (sp) { for (let i = 0; i < 17; i++) for (const s of ['b', 'g']) { const v = D.speed[s].h[i], on = Math.floor(a) === i, w = (gx(1) - gx(0)) * .40, X = gx(i + .5) + (s === 'b' ? -w : 0); x.globalAlpha = on ? 1 : s === LB.sex ? .62 : .32; x.fillStyle = s === 'b' ? CB : CG; const h = gy(0) - gy(Math.max(0, v)); rr(x, X, gy(Math.max(0, v)), w, Math.max(1, h), 2); x.fill(); x.globalAlpha = 1; } }
    else { const s = LB.sex, I = D.inf[s][k], M = D.mid.map(m => m / 12), c = s === 'b' ? CB : CG; x.globalAlpha = .20; x.fillStyle = c; x.beginPath(); M.forEach((m, i) => x.lineTo(gx(m), gy(I[i][6]))); for (let i = M.length - 1; i >= 0; i--) x.lineTo(gx(M[i]), gy(I[i][0])); x.fill(); x.globalAlpha = 1; for (const q of ['b', 'g']) { x.strokeStyle = q === 'b' ? CB : CG; x.globalAlpha = q === s ? 1 : .45; x.lineWidth = q === s ? 3 : 2; x.beginPath(); for (let v = 0; v <= 17.5; v += .1) x.lineTo(gx(v), gy(med(q, k, v))); x.stroke(); } x.globalAlpha = 1; const V = med(s, k, a); x.fillStyle = '#fff'; x.strokeStyle = c; x.lineWidth = 3; ell(x, gx(a), gy(V), 7, 7); x.fill(); x.stroke(); }
    x.strokeStyle = 'rgba(80,50,24,.4)'; x.setLineDash([4, 4]); x.lineWidth = 1; x.beginPath(); x.moveTo(gx(a), Y0 - 6); x.lineTo(gx(a), Y1); x.stroke(); x.setLineDash([]);
    // 下：実寸のわりあいで立つ
    const gy0 = LH - 26, s = (gy0 - 262) / 172, sx = LB.sex; floorL(x, gy0 - 10); x.strokeStyle = '#b58452'; x.lineWidth = 9; x.beginPath(); x.moveTo(24, gy0 - 2); x.lineTo(24, gy0 - 176 * s); x.stroke(); for (let v = 50; v <= 150; v += 50) { x.strokeStyle = 'rgba(90,50,20,.22)'; x.lineWidth = 1; x.beginPath(); x.moveTo(20, gy0 - v * s); x.lineTo(LW - 10, gy0 - v * s); x.stroke(); txt(x, v + 'cm', 32, gy0 - v * s - 3, '600 11px', '#7a5f45'); }
    LB.aS += (a - LB.aS) * Math.min(1, dt * 9); const one = (ag, X, al, key) => { const kd = LK1[sx], H1 = med(sx, 'h', ag), d = dims(ag, H1), o = outfit(kd, ag, 0, ''); soft(x, X + 5, gy0, d.H * s * .22, 6, .45 * al); x.save(); x.translate(X, gy0); x.scale(s, s); x.globalAlpha = al; const lie = ag < .95, P = lie ? (ag > .5 ? kSit(d, T0, { yaw: .3 }) : kLie(d, T0)) : kStand(d, T0, { yaw: .3 }); if (al < 1) { const c = cvs(1, 1); } fig(x, ag < .5 ? -d.H * .05 : 0, ag < .5 ? -7 : 0, d, P, al < 1 ? EX.calm : EX.smile, Object.assign(o, { dir: 1, alpha: al, blink: (T0 % 3.6) < .12 ? 1 : 0 }), T0, 0); x.restore(); return H1; };
    const xa = LW * .72, xb = LW * .40; if (LB.aS >= 1) { const h0 = one(LB.aS - 1, xb, .55), h1 = med(sx, 'h', LB.aS); txt(x, '1年前', xb, gy0 + 18, '700 12px', '#fff8ea', 'center'); x.strokeStyle = '#c65f3f'; x.lineWidth = 2; const X = (xa + xb) / 2 + 4; x.setLineDash([3, 3]); x.beginPath(); x.moveTo(xb, gy0 - h0 * s); x.lineTo(X + 8, gy0 - h0 * s); x.moveTo(xa, gy0 - h1 * s); x.lineTo(X - 8, gy0 - h1 * s); x.stroke(); x.setLineDash([]); x.beginPath(); x.moveTo(X, gy0 - h0 * s); x.lineTo(X, gy0 - h1 * s); x.stroke(); if ((h1 - h0) * s > 7) { x.fillStyle = '#c65f3f'; x.beginPath(); x.moveTo(X - 5, gy0 - h1 * s + 7); x.lineTo(X + 5, gy0 - h1 * s + 7); x.lineTo(X, gy0 - h1 * s - 1); x.fill(); } } one(LB.aS, xa, 1); txt(x, `${a.toFixed(a < 3 ? 1 : 0)}歳`, xa, gy0 + 18, '800 13px', '#fff', 'center');
  }
  const HC2 = ['#f1e4cc', '#e9b98a', '#d9824f', '#a8492f'];
  function heat(p) { const u = clamp(p / 100, 0, 1) * 3, i = Math.min(2, Math.floor(u)); return mix(HC2[i], HC2[i + 1], u - i); }
  function labMile(x, dt) {
    const m = LB.mo, X0 = 116, X1 = LW - 46, M0 = 2, M1 = 22, gx = v => lerp(X0, X1, (v - M0) / (M1 - M0)), rh = 25, y0 = 44; txt(x, '赤ちゃん100人のうち、できる人数（人）', 8, 18, '700 12px', INK); D.mile.forEach((q, i) => { const y = y0 + i * rh; txt(x, q.id === 'word' ? '言葉を話す' : q.nm, X0 - 8, y + 13, '700 12px', INK, 'right'); for (let v = M0; v < M1; v += .25) { x.fillStyle = heat(pctAt(q, v + .12)); x.fillRect(gx(v), y, (X1 - X0) / (M1 - M0) * .25 + .6, 17); } const a = gx(clamp(monthFor(q, .1), M0, M1)), b = gx(clamp(monthFor(q, .9), M0, M1)); x.strokeStyle = '#5b2f14'; x.lineWidth = 1.6; x.strokeRect(a, y - .5, b - a, 18); txt(x, Math.round(pctAt(q, m)), LW - 8, y + 14, '800 14px', '#8a3a20', 'right'); }); const yb = y0 + D.mile.length * rh; for (let v = 4; v <= 20; v += 4) txt(x, v === 20 ? '20か月' : String(v), gx(v), yb + 12, '600 11px', '#7a5f45', 'center'); x.strokeStyle = '#2c6e8f'; x.lineWidth = 2.4; x.beginPath(); x.moveTo(gx(m), y0 - 8); x.lineTo(gx(m), yb - 2); x.stroke(); x.fillStyle = '#2c6e8f'; ell(x, gx(m), y0 - 10, 5, 5); x.fill();
    const g0 = LH - 14, s = Math.min(.74, LW / 5 / 88); floorL(x, 266); txt(x, `${Math.floor(m)}か月の赤ちゃんが10人いたら（めやす）`, LW / 2, 252, '800 13px', INK, 'center'); const P = id => pctAt(D.mile.find(q => q.id === id), m) / 100; for (let i = 0; i < 10; i++) { const u = (i * 3 % 10 + .5) / 10, X = LW * ((i % 5) + .5) / 5, Y = 344 + Math.floor(i / 5) * 92, st = u < P('walk') ? 'walk' : u < P('pull') ? 'pull' : u < P('crawl') ? 'crawl' : u < P('sit') ? 'sit' : 'lie', kd = LB.kids[i], d = dims(m / 12, heightOf(kd.sex, m / 12, kd.z * .6)), o = Object.assign(outfit(kd, Math.min(.98, m / 12), 0, ''), { dir: i % 2 ? 1 : -1, blink: ((T0 + i) % 3.9) < .12 ? 1 : 0 }), t = T0 + i * .7; soft(x, X + 3, Y, d.H * s * (st === 'lie' ? .5 : .26), 5, .45); x.save(); x.translate(X, Y); x.scale(s, s); let p, e = EX.smile, ox = 0; if (st === 'walk') { p = kWalk(d, t * 4.6, { nk: -.04 }, (Q, r) => { r.hN = [Q.s[0] + d.arm * .5, Q.s[1] + d.arm * .1]; r.hF = [Q.s[0] + d.arm * .6, Q.s[1] - d.arm * .05]; }); e = EX.joy; } else if (st === 'pull') { p = kStand(d, t, { tor: .06, hx: Math.sin(t * 2) }, (Q, r) => { r.hN = [d.H * .26, -d.H * .46]; r.hF = [d.H * .30, -d.H * .46]; }); x.fillStyle = '#a97a4a'; const q = o.dir * d.H * .40; rr(x, q - 11, -d.H * .44, 22, d.H * .44, 3); x.fill(); x.fillStyle = '#c99a62'; rr(x, q - 13, -d.H * .46, 26, 4, 2); x.fill(); } else if (st === 'crawl') { const c = Math.sin(t * 5); p = mk(d, { hy: -d.leg * .56, tor: 1.22, nk: -.75, yaw: .7, kN: 1, kF: 1 }, (Q, r) => ({ hN: [Q.s[0] + c * 5, -2], hF: [Q.s[0] - c * 5 + 2, -3], fN: [-d.leg * .5 - c * 3, -d.lr], fF: [-d.leg * .5 + c * 3, -d.lr * 1.3] })); ox = -d.H * .16 * o.dir; } else if (st === 'sit') p = kSit(d, t, {}); else { p = kLie(d, t); o.dir = 1; e = EX.calm; } fig(x, ox, st === 'lie' ? -7 : 0, d, p, e, o, t, 0); x.restore(); }
  }
  LB.kids = Array.from({ length: 10 }, (_, i) => newKid(400 + i * 17));
  function labSleep(x, dt) {
    const X0 = 104, X1 = LW - 16, gx = v => lerp(X0, X1, v / 16); txt(x, 'ねむりの時間のめやす（1日）', 8, 18, '700 12px', INK); for (let v = 0; v <= 16; v += 4) { x.strokeStyle = 'rgba(120,80,40,.16)'; x.lineWidth = 1; x.beginPath(); x.moveTo(gx(v), 28); x.lineTo(gx(v), 176); x.stroke(); txt(x, v + '時間', Math.min(gx(v), LW - 20), 192, '600 11px', '#7a5f45', 'center'); } D.slp.forEach((q, i) => { const y = 36 + i * 36, on = LB.band === i; if (on) { x.fillStyle = 'rgba(85,95,150,.13)'; rr(x, 4, y - 5, LW - 8, 34, 10); x.fill(); } txt(x, q.nm, X0 - 10, y + 17, `${on ? 800 : 600} 12.5px`, INK, 'right'); x.fillStyle = '#dcd8e6'; rr(x, X0, y + 3, gx(q.lo) - X0 + 6, 18, 8); x.fill(); const g = x.createLinearGradient(gx(q.lo), 0, gx(q.hi), 0); g.addColorStop(0, on ? '#59619c' : '#9aa0c2'); g.addColorStop(1, on ? '#8088c4' : '#b9bed6'); x.fillStyle = g; rr(x, gx(q.lo), y, gx(q.hi) - gx(q.lo), 24, 8); x.fill(); txt(x, `${q.lo}〜${q.hi}`, gx(q.lo) - 6, y + 16, '800 12.5px', '#4a4f86', 'right'); });
    // 夜のへや
    const y0 = 206, g = x.createLinearGradient(0, y0, 0, LH); g.addColorStop(0, '#232d55'); g.addColorStop(1, '#4b4a78'); x.fillStyle = g; x.fillRect(0, y0, LW, LH - y0); x.fillStyle = '#fff'; for (let i = 0; i < 24; i++) { x.globalAlpha = .4 + .5 * Math.sin(T0 + i); ell(x, (i * 71 % 100) / 100 * LW, y0 + 8 + (i * 37 % 60), 1, 1); x.fill(); } x.globalAlpha = 1; x.fillStyle = '#fbf3d2'; ell(x, LW - 38, y0 + 30, 13, 13); x.fill();
    const q = D.slp[LB.band], ty = y0 + 92, hx = h => lerp(20, LW - 20, (h - 18) / 14.5), wk = LB.wake + 24; x.fillStyle = 'rgba(255,255,255,.16)'; rr(x, 14, ty - 11, LW - 28, 22, 11); x.fill(); for (let h = 18; h <= 32; h += 2) txt(x, h % 24 + '時', hx(h), ty + 28, '600 11px', '#dfe0f2', 'center'); if (LB.band >= 2) { const a = wk - q.hi, b = wk - q.lo; x.fillStyle = 'rgba(160,170,235,.9)'; rr(x, hx(b), ty - 9, hx(wk) - hx(b), 18, 9); x.fill(); x.fillStyle = '#ffcf6b'; rr(x, hx(a), ty - 9, hx(b) - hx(a), 18, 6); x.fill(); txt(x, 'このあいだに', (hx(a) + hx(b)) / 2, ty - 30, '700 12px', '#ffe3a3', 'center'); txt(x, 'ねる', (hx(a) + hx(b)) / 2, ty - 15, '700 12px', '#ffe3a3', 'center'); txt(x, '起きる', hx(wk), ty - 16, '700 12px', '#fff', 'center'); } else { txt(x, '小さい子は、昼のねむりもあります。', LW / 2, ty - 30, '700 12px', '#ffe3a3', 'center'); }
    const ag = [1.6, 4.2, 9, 15][LB.band], kd = LK1[LB.sex], d = dims(ag, med(LB.sex, 'h', ag)), s = .92, Y = LH - 26, w = d.H * 1.34 + 6; x.save(); x.translate(LW / 2, Y); x.scale(s, s); futon(x, 0, 6, w, 1, 0); const P = kLie(d, T0, (Q, r) => { r.hN = [Q.s[0] - d.H * .05, Q.s[1] + d.arm * .95]; r.hF = [Q.s[0] + d.H * .05, Q.s[1] + d.arm * .95]; r.fN = [-d.hw * .5, d.leg * .94]; r.fF = [d.hw * .5, d.leg * .94]; }); P.yaw = -.25; P.kN = -.4; P.kF = .4; fig(x, d.H * .02, -8, d, P, EX.sleep, Object.assign(outfit(kd, ag, 0, 'sleep'), { dir: 1 }), T0, 0); futon(x, -2, 6, w, 1, 1, '#6f7fb5', T0); x.restore();
  }
  function ldraw(dt) { const x = lx; paper(x); x.lineCap = 'butt'; ({ grow: labGrow, mile: labMile, slp: labSleep })[LB.tab](x, dt); }
  const hm = h => { h = (h + 48) % 24; const m = Math.round((h % 1) * 60); return `${Math.floor(h)}時${m ? m + '分' : ''}`; };
  function lsync() {
    document.querySelectorAll('[data-lab]').forEach(b => { b.classList.toggle('on', b.dataset.lab === LB.tab); b.setAttribute('aria-pressed', b.dataset.lab === LB.tab); }); $('lgGrow').hidden = LB.tab !== 'grow'; $('lgMile').hidden = LB.tab !== 'mile'; $('lgSlp').hidden = LB.tab !== 'slp'; document.querySelectorAll('[data-key]').forEach(b => b.classList.toggle('on', b.dataset.key === LB.key)); document.querySelectorAll('[data-sex]').forEach(b => b.classList.toggle('on', b.dataset.sex === LB.sex)); document.querySelectorAll('[data-band]').forEach(b => b.classList.toggle('on', +b.dataset.band === LB.band)); const nm = LB.sex === 'b' ? '男子' : '女子';
    if (LB.tab === 'grow') { const a = LB.age, i = clamp(Math.floor(a), 0, 16); $('lbAgeV').textContent = `${a.toFixed(1)}歳`; $('labOut').innerHTML = LB.key === 'w' ? `${nm}・${a.toFixed(1)}歳の体重は <b>約${med(LB.sex, 'w', a).toFixed(1)}kg</b>。生まれたときの <b>約${(med(LB.sex, 'w', a) / med(LB.sex, 'w', 0)).toFixed(1)}倍</b>。` : `${nm}・${a.toFixed(1)}歳の身長は <b>約${med(LB.sex, 'h', a).toFixed(0)}cm</b>。${i}歳から${i + 1}歳の1年では、およそ <b>+${spd(LB.sex, 'h', a).toFixed(1)}cm</b>。`; }
    if (LB.tab === 'mile') { $('lbMoV').textContent = `${LB.mo.toFixed(1)}か月`; const w = D.mile.find(q => q.id === 'walk'); $('labOut').innerHTML = `ひとりで歩くのは、100人のうち <b>約${Math.round(pctAt(w, LB.mo))}人</b>。わくの左はしは10人、右はしは90人ができる時期です。<b>はばが広い＝個人差が大きい</b>。`; }
    if (LB.tab === 'slp') { const q = D.slp[LB.band]; $('lbWk').disabled = LB.band < 2; $('lbWkV').textContent = hm(LB.wake); $('labOut').innerHTML = LB.band < 2 ? `${q.nm}のめやすは、<b>${q.lo}〜${q.hi}時間</b>。` : `${q.nm}のめやすは <b>${q.lo}〜${q.hi}時間</b>。${hm(LB.wake)}に起きるなら、<b>${hm(LB.wake - q.hi)}〜${hm(LB.wake - q.lo)}</b>にねると、その時間になります。`; } ldraw(0);
  }
  $('boxLab').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const d = b.dataset; if (d.lab) LB.tab = d.lab; if (d.key) LB.key = d.key; if (d.sex) LB.sex = d.sex; if (d.band) LB.band = +d.band; lsync(); }); $('lbAge').addEventListener('input', e => { LB.age = +e.target.value; lsync(); }); $('lbMo').addEventListener('input', e => { LB.mo = +e.target.value; lsync(); }); $('lbWk').addEventListener('input', e => { LB.wake = +e.target.value; lsync(); });
  $('lbPlay').addEventListener('click', () => { LB.play = LB.play ? 0 : 1; if (LB.play && LB.age > 16.8) LB.age = 0; $('lbPlay').textContent = LB.play ? '止める' : '0歳から動かす'; });
  function setMode(m) { mode = m; $('boxGame').hidden = m !== 'game'; $('boxLab').hidden = m !== 'lab'; for (const [id, k] of [['mGame', 'game'], ['mLab', 'lab']]) { $(id).classList.toggle('on', m === k); $(id).setAttribute('aria-pressed', m === k); } if (m === 'lab') { lsize(); lsync(); } else { size(); } }
  $('mGame').addEventListener('click', () => setMode('game')); $('mLab').addEventListener('click', () => setMode('lab'));
  // ---- くり返し ----
  let last = 0; const DT = []; function loop(t) { if (!vis || document.hidden) { running = false; return; } const dt = clamp((t - last) / 1000, 0, .05); last = t; U.dt = dt; const a = performance.now(); if (mode === 'game') { step(dt); draw(); } else { T0 += dt; if (LB.play && LB.tab === 'grow') { LB.age = Math.min(17.4, LB.age + dt * 1.5); $('lbAge').value = LB.age; if (LB.age >= 17.4) { LB.play = 0; $('lbPlay').textContent = '0歳から動かす'; } lsync(); } ldraw(dt); } DT.push(performance.now() - a); if (DT.length > 120) DT.shift(); requestAnimationFrame(loop); }
  const wake = () => { if (!running && vis && !document.hidden) { running = true; last = performance.now(); requestAnimationFrame(loop); } }; if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => { es.forEach(e => { e.target._v = e.isIntersecting; }); vis = [cv, lc].some(c => c._v); wake(); }, { rootMargin: '60px' }); io.observe(cv); io.observe(lc); } document.addEventListener('visibilitychange', wake); let rz = 0, lw0 = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { const c = mode === 'game' ? cv : lc; if (c.clientWidth === lw0) return; lw0 = c.clientWidth; mode === 'game' ? size() : (lsize(), ldraw(0)); }, 150); });
  const url = 'https://shimulabo.com/sims/kosodate-game/', shareText = () => (U.ph === 'end' ? `「${D.trn[topTr(G.k)[0]]}」子の18年を見守りました。思い出の1まいは「${U.cap}」。` : '赤ちゃんから家を出る日まで、表情を見て育てる子育てゲーム。') + ' #シミュラボ'; $('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText()) + '&url=' + encodeURIComponent(url), '_blank', 'noopener')); $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + ' ' + url); $('copyBtn').textContent = 'コピーしました'; } catch (e) { $('copyBtn').textContent = 'コピーできませんでした'; } setTimeout(() => $('copyBtn').textContent = '結果をコピー', 1800); });
  size(); lw0 = cv.clientWidth; title(); draw(); vis = true; wake();
  // ---- 確認用：自動で遊ぶ（who＝read:いつも当てる / first:見たままで6割 / none:毎回ちがう物をえらぶ / same:同じ関わりだけ） ----
  function auto(seed, who, lv, fam) { const g = newRun(seed, { lv: lv || 0, fam: fam || ['ma', 'fa'], work: 0, name: '' }), r = rng(seed * 7 + 3); let n = 0; for (;;) { let id = g.need, p = who === 'read' ? 1 : who === 'first' ? .6 : 0; if (r() > p) id = NEEDS[Math.floor(r() * 6)]; if (who === 'same') id = 'play'; if (who === 'same2') id = 'talk'; if (g.E < K.LOW || !canDo(g, id)) id = 'rest'; const R = doAct(g, id, id === 'play' ? opts(g)[Math.floor(r() * 3)] : null); n++; if (R.end && endDay(g)) break; if (n > 400) break; } const p = person(g); return { n, ok: g.ok, rests: g.rests, mems: g.mems.length, tr: p.T[0], way: p.w, liked: g.liked.length, quirk: g.quirk, E: g.E }; }
  window.__t = { D, K, U, LB, auto, newKid, newRun, person, heightOf, med, pctAt, monthFor, fig, dims, mk, EX, AD, outfit, kidSign, newScene, prepRoom, drawRoom, compose, step, enterStage, press, go, lookAt, finish, leave, albumImg, setMode, title, get ms() { return +(DT.reduce((a, b) => a + b, 0) / DT.length).toFixed(2); }, get mx() { return +Math.max(...DT).toFixed(1); },
    get s() { return { ph: U.ph, st: G && G.st, T: G && G.T, E: G && G.E, need: G && G.need, looks: G && G.looks, ok: G && G.ok, n: G && G.n, msg: $('kgMsg').textContent, age: sc && +sc.age.toFixed(2) }; }, get G() { return G; }, get sc() { return sc; }, spots,
    jump(st, need, seed) { U.lv = 0; G = newRun(seed || 5, { lv: 0, fam: U.fam.slice(), work: 0, name: '' }); while (G.st < st) { G.need = NEEDS[G.st % 6]; G.E = 90; doAct(G, G.need === 'eat' ? 'play' : NEEDS[G.st % 6], D.likes[G.st % 8].id); G.T = 0; endDay(G); } G.E = 90; enterStage(true); U.t = 9; step(.01); if (need) { G.need = need; toIdle(); } sc.age = ST[st].age; return G.need; },
    // 絵の見本：場面をならべて描く
    sheet(list, w, h, cols, seed) { const c = cvs(w * cols, h * Math.ceil(list.length / cols)), x = c.getContext('2d'); list.forEach((q, i) => { const k = newKid(q.seed || seed || 5), s = newScene(k, q.age, 0); s.sea = q.sea === undefined ? seaOf(k, q.age) : q.sea; s.hour = q.hour || 10; s.act = q.act; s.need = q.need || 'play'; s.opt = q.opt; s.love = q.love === undefined ? .95 : q.love; s.u = q.u === undefined ? .7 : q.u; s.A = q.A || 'ma'; s.who = 'fa'; s.dim = q.act === 'sleep' ? .5 : 0; s.sg = 1; s.marks = []; for (const a of [.1, .7, 2.4, 4.1, 7.2, 9.1, 11.5, 13.3, 15.7, 17.2]) if (a <= q.age) s.marks.push({ h: heightOf(k.sex, a, k.z), t: a > 1 ? String(Math.floor(a)) : '' }); s.deco = q.age > 1 ? ['music', 'ball', 'star'] : []; prepRoom(s, w, h, 1); const c2 = cvs(w, h), y = c2.getContext('2d'); drawRoom(y, s, w, h, q.t || 3.1, -1); x.drawImage(c2, (i % cols) * w, Math.floor(i / cols) * h); }); c.id = 'sheet'; c.style.cssText = 'position:absolute;left:0;top:0;z-index:9999;width:' + c.width + 'px;max-width:none'; const o = $('sheet'); if (o) o.remove(); document.body.appendChild(c); return [c.width, c.height]; } };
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
    for s, _, _ in REL:
        assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンクのページがありません: {s}"
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a_}</dd>" for q, a_ in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    js = JS.replace("__DATA__", json.dumps(DATA, ensure_ascii=False, separators=(",", ":")))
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
    <h1>{NAME}</h1>
    <p class="kg-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
  </div>
{body}
  <p class="kg-note" style="margin:0 0 20px">{esc(NOTE)}</p>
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
