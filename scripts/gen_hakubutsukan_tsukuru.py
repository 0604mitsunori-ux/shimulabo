# -*- coding: utf-8 -*-
"""博物館を作るシミュレーター（2026-12-17・リクエスト「博物館を作るシュミュレーター　人気度も表示して」）
   sims/hakubutsukan-tsukuru/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_hakubutsukan_tsukuru.py
   ① 上から見た館内のマス目に、展示14種類＋通路・休けい所・売店・トイレを置く（タップで置く・消す。配置は localStorage に保存）
   ② 来館者（つぶの人）が入口から歩き回り、展示の前で立ち止まる。混んだマスは色が変わる。1日〜30日を早送り
   ③ 人気度メーター（100点満点・6項目のうちわけ）  ④ 展示の人気ランキング  ⑤ 来館者数と人気度の記録
   ※ 博物館の数・学芸員の数・利用者数は 文部科学省「令和6年度社会教育統計（社会教育調査の結果）」の数字（STAT）。
   ※ 展示の費用・維持費・人気の点、来館者の動き方、人気度の式（CFG）は、このページで決めた設定（めやす）。実在の博物館・展示物は出さない。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "hakubutsukan-tsukuru"
NAME = "博物館を作るシミュレーター"
CAT = "あそぶ・実験"
REQ = "博物館を作るシュミュレーター　人気度も表示して"   # 読者のリクエスト（原文のまま）
TITLE = "博物館を作るシミュレーター｜展示をならべて人気度★・来館者数・満足度・混み具合を見る｜シミュラボ"
DESC = ("上から見た館内のマス目に、恐竜の骨格・化石・鉱物・昆虫の標本・土器・よろい・隕石・体験コーナーなど14種類の展示と、通路・休けい所・売店・トイレを置いて、自分だけの博物館を作るシミュレーター。"
        "来館者が歩き回り、人気度（★と点数）・1日の来館者数・満足度・混み具合・展示の人気ランキングが出ます。人気度の計算式も全部のせています。")
OG_T = "博物館を作るシミュレーター"
OG_D = "展示をならべて、通路をつないで開館！ 来館者が歩き回り、人気度★・来館者数・満足度・混み具合が変わる。混みすぎると満足度が下がるよ。"
H1 = "博物館を作る<br>シミュレーター"
LEAD = ("マス目に展示と通路を置いて、自分だけの博物館を作りましょう。開館すると、来館者が入口から歩き回って展示を見ていきます。"
        "人気度・来館者数・満足度・混み具合を見ながら、ならべ方をくふうしてみてください。")
NOTE = (f"💌 このシミュレーターは、「{REQ}」というリクエストにこたえて作りました。"
        "日本の博物館の数・学芸員の数・利用者数は、文部科学省「令和6年度社会教育統計（社会教育調査の結果）」の数字です。"
        "展示の費用や人気の点、人気度の計算式は、このページで決めた設定（めやす）で、本当の博物館の数字ではありません（式は下の解説に全部のせています）。")

# ---------- 設定（めやす）。JS にそのまま渡す。本文の表もここから作る ----------
# a: 人気の点（目玉の強さ。最大15）／cost: 置く費用 万円／up: 1日の維持費 万円／dw: 立ち止まる時間に足す分／bg: 展示台の色
EX = [
    dict(id="dino", n="恐竜の骨格", e="🦖", cat="自然", a=15, cost=236, up=.9, dw=2, bg="#3f3a2d"),
    dict(id="fossil", n="化石", e="🦴", cat="自然", a=8, cost=62, up=.2, dw=0, bg="#57534e"),
    dict(id="mineral", n="鉱物", e="💎", cat="自然", a=7, cost=54, up=.2, dw=0, bg="#312e81"),
    dict(id="insect", n="昆虫の標本", e="🦋", cat="自然", a=7, cost=46, up=.2, dw=0, bg="#fef9c3"),
    dict(id="stuffed", n="動物のはく製", e="🦌", cat="自然", a=9, cost=88, up=.3, dw=0, bg="#d9f99d"),
    dict(id="shell", n="貝がら", e="🐚", cat="自然", a=5, cost=28, up=.1, dw=0, bg="#cffafe"),
    dict(id="pottery", n="土器", e="🏺", cat="歴史", a=6, cost=42, up=.2, dw=0, bg="#fef3c7"),
    dict(id="armor", n="よろい", e="🛡️", cat="歴史", a=10, cost=118, up=.4, dw=0, bg="#1f2937"),
    dict(id="tools", n="古い道具", e="🔨", cat="歴史", a=5, cost=31, up=.1, dw=0, bg="#e7e5e4"),
    dict(id="paint", n="絵", e="🖼️", cat="美術", a=8, cost=96, up=.4, dw=0, bg="#fce7f3"),
    dict(id="meteor", n="隕石", e="☄️", cat="宇宙", a=10, cost=124, up=.3, dw=0, bg="#0f172a"),
    dict(id="space", n="宇宙（星と惑星の模型）", e="🪐", cat="宇宙", a=12, cost=168, up=.6, dw=1, bg="#0b1026"),
    dict(id="train", n="古い乗り物", e="🚂", cat="くらし", a=9, cost=102, up=.4, dw=0, bg="#e0f2fe"),
    dict(id="hands", n="体験コーナー", e="🖐️", cat="体験", a=13, cost=142, up=1.1, dw=3, bg="#fef08a"),
]
FAC = [
    dict(id="path", n="通路", e="🟫", cost=3, up=.01, bg="#ead9b5"),
    dict(id="rest", n="休けい所", e="🪑", cost=26, up=.15, bg="#ecfccb"),
    dict(id="shop", n="売店", e="🛍️", cost=58, up=.5, bg="#fff7ed"),
    dict(id="wc", n="トイレ", e="🚻", cost=34, up=.3, bg="#e0e7ff"),
]
COLS, ROWS = 10, 9
K = dict(
    COLS=COLS, ROWS=ROWS, ENT=(ROWS - 1) * COLS + 4,       # 入口のマス（いちばん下の列・左から5番目）
    DAY=480, LAST_IN=420, OPEN_H=9.5,                      # 1日＝480分（9:30〜17:30）。入館は閉館の60分前まで
    CAP_OK=4, CAP_MAX=8, PATIENCE=8, AVOID=2, PICK_R=3,    # 1マスに5人以上で「混んでいる」。8人いるマスには入れない（8分待ったら、すき間から進む）
    STAM0=26, STAM_R=20, REST_GAIN=30, REST_DW=5, REST_MAX=2,   # 体力（歩く1マスで−1、見る1分で−0.5）
    WC_P=.24, WC_DW=3, SHOP_P=.36, SHOP_DW=3, SHOP_YEN=640,
    WANT_P0=.30, WANT_PA=.04, Q_CROWD=.4, DW0=1, DW_A=5,   # 「見たい」と思う確率＝0.30＋0.04×人気の点／混んだ中で見たときは0.4回分
    MONEY0=620, BASE_RUN=2.8, REFUND=.5, FEE0=400,
    FAIR0=260, FAIR_A=11.5, PRICE_OK0=1.5,                  # ちょうどいい料金（円）＝260＋11.5×人気の点の合計／なっとく度＝1.5−料金÷ちょうどいい料金
    N0=10, N_POP=2.2, WKND=1.45, PF0=1.35, PF1=.5, PFMIN=.25, N_R0=.92, N_R1=.16,
    V_PT=2, V_MAX=24, M_MAX=15, F_MAX=12, C_MAX=20, R_REST=8, R_WC=4, R_SHOP=3, P_MAX=14,   # 人気度100点のうちわけ
    S_SEE=.45, S_CROWD=.25, S_REST=.10, S_WC=.08, S_PRICE=.12,                               # 満足度のうちわけ
)
assert K["V_MAX"] + K["M_MAX"] + K["F_MAX"] + K["C_MAX"] + K["R_REST"] + K["R_WC"] + K["R_SHOP"] + K["P_MAX"] == 100
assert abs(K["S_SEE"] + K["S_CROWD"] + K["S_REST"] + K["S_WC"] + K["S_PRICE"] - 1) < 1e-9
assert max(e["a"] for e in EX) == K["M_MAX"] and len(EX) >= 12
START = [(4, 7, "path"), (4, 6, "path"), (4, 5, "path")] + [(x, 4, "path") for x in range(1, 8)] + [(1, 3, "path"), (1, 2, "path")] \
    + [(x, 1, "path") for x in range(1, 8)] + [(7, 2, "path"), (7, 3, "path"), (4, 2, "path"), (4, 3, "path")] \
    + [(2, 2, "fossil"), (6, 2, "mineral"), (1, 5, "insect"), (7, 5, "pottery"), (3, 6, "rest")]
CFG = dict(ex=EX, fac=FAC, k=K, start=START)

# ---------- 公的な統計（文部科学省「令和6年度社会教育統計（社会教育調査の結果）」確定値・令和8年3月27日公表） ----------
U = dict(
    stat="https://www.mext.go.jp/content/20260511-mxt_chousa01-000049678_11.pdf",
    estat="https://www.e-stat.go.jp/stat-search/files?page=1&toukei=00400004&tstat=000001017254",
    chousa="https://www.mext.go.jp/b_menu/toukei/chousa02/shakai/index.htm",
    gaiyo="https://www.bunka.go.jp/seisaku/bijutsukan_hakubutsukan/shinko/gaiyo/",
    gakugei="https://www.bunka.go.jp/seisaku/bijutsukan_hakubutsukan/shinko/about/gakugeiin/",
)
# 年度, 博物館, 博物館類似施設, 学芸員（博物館）, 学芸員（博物館類似施設） ／ 表1 施設数の推移・表3 指導系職員の状況
TREND = [("平成17年度", 1196, 4418, 3827, 2397), ("平成20年度", 1248, 4527, 3990, 2796), ("平成23年度", 1262, 4485, 4396, 2897),
         ("平成27年度", 1256, 4434, 4738, 3083), ("平成30年度", 1286, 4452, 5025, 3378), ("令和3年度", 1305, 4466, 5350, 3686),
         ("令和6年度", 1346, 4426, 5618, 3824)]
# 年度間, 博物館, 博物館類似施設 ／ 表4 1施設当たりの利用者数（人）
USERS = [("平成16年度間", 101721, 36401), ("平成19年度間", 102799, 36213), ("平成22年度間", 101711, 36761), ("平成26年度間", 107437, 36051),
         ("平成29年度間", 116131, 38408), ("令和2年度間", 52611, 17918), ("令和5年度間", 102384, 30074)]
M_N, R_N, CU_M, CU_R = TREND[-1][1], TREND[-1][2], TREND[-1][3], TREND[-1][4]
U_M, U_R = USERS[-1][1], USERS[-1][2]
ALL_N = M_N + R_N                      # 博物館＋博物館類似施設（このページで足し算）
TOT_M, TOT_R = U_M * M_N, U_R * R_N    # 1施設当たり×施設数（このページでかけ算しためやす）
PER_DAY = U_M / 365                    # 1施設・1日あたり（365日でわっためやす）
R3 = dict(touroku=911, shitei=394, ruiji=4466, total=5771)   # 文化庁「博物館の概要」令和3年10月現在
assert R3["touroku"] + R3["shitei"] == TREND[-2][1] and R3["touroku"] + R3["shitei"] + R3["ruiji"] == R3["total"]


def man(n): return f"{n / 10000:,.0f}万"
def oku(n): return f"{n // 100000000}億{(n % 100000000) / 10000:,.0f}万"


def ex_table():
    rows = "".join(f'<tr><td>{e["e"]} <b>{e["n"]}</b></td><td>{e["cat"]}</td><td>{e["a"]}点</td><td>{e["cost"]}万円</td><td>{e["up"]:g}万円</td>'
                   f'<td>{K["DW0"] + round(e["a"] / K["DW_A"]) + e["dw"]}分</td><td>{(K["WANT_P0"] + K["WANT_PA"] * e["a"]) * 100:.0f}%</td></tr>' for e in EX)
    rows += "".join(f'<tr><td>{f["e"]} <b>{f["n"]}</b></td><td>しせつ</td><td>―</td><td>{f["cost"]}万円</td><td>{f["up"]:g}万円</td><td>―</td><td>―</td></tr>' for f in FAC)
    return ('<div class="tbl-scroll"><table><thead><tr><th>置くもの</th><th>なかま</th><th>人気の点</th><th>置く費用</th><th>1日の維持費</th><th>立ち止まる時間</th><th>「見たい」と思う人</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def score_table():
    k = K
    rows = [
        ("① 展示の種類の多さ", f'{k["V_MAX"]}点', f'入口からたどりつける展示の種類 × {k["V_PT"]}点（{k["V_MAX"] // k["V_PT"]}種類で満点）'),
        ("② 目玉展示", f'{k["M_MAX"]}点', "たどりつける展示のうち、いちばん高い「人気の点」（恐竜の骨格なら15点）"),
        ("③ 動線（回りやすさ）", f'{k["F_MAX"]}点', f'{k["F_MAX"]}点 ×（来館者が「見たい」と思った展示のうち、じっさいに見られた割合）'),
        ("④ 混雑の少なさ", f'{k["C_MAX"]}点', f'{k["C_MAX"]}点 ×（1 − 混んだマスにいた時間の割合）。1マスに{k["CAP_OK"] + 1}人以上で「混んでいる」'),
        ("⑤ 休けい所・トイレ・売店", f'{k["R_REST"] + k["R_WC"] + k["R_SHOP"]}点',
         f'休けい所：{k["R_REST"]}点 ×（つかれた人のうち休めた割合）／トイレがある：{k["R_WC"]}点／売店がある：{k["R_SHOP"]}点'),
        ("⑥ 料金のなっとく度", f'{k["P_MAX"]}点', f'{k["P_MAX"]}点 × なっとく度。なっとく度 ＝ {k["PRICE_OK0"]:g} − 入館料 ÷ ちょうどいい料金（0〜1の間）'),
    ]
    body = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>満点</th><th>計算のしかた</th></tr></thead>'
            f'<tbody>{body}<tr><td><b>合計</b></td><td>100点</td><td>★は20点で1つ（★5つで満点）</td></tr></tbody></table></div>')


def trend_table():
    rows = "".join(f"<tr><td>{y}</td><td>{a:,}</td><td>{b:,}</td><td>{a + b:,}</td><td>{c:,}</td><td>{d:,}</td></tr>" for y, a, b, c, d in TREND)
    return ('<div class="tbl-scroll"><table><thead><tr><th>調査年度<br>（10月1日現在）</th><th>博物館<br>（館）</th><th>博物館類似施設<br>（館）</th><th>合わせた数<br>（このページで足し算）</th>'
            '<th>博物館の<br>学芸員（人）</th><th>類似施設の<br>学芸員（人）</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def users_table():
    rows = "".join(f"<tr><td>{y}</td><td>{a:,}</td><td>{b:,}</td></tr>" for y, a, b in USERS)
    return ('<div class="tbl-scroll"><table><thead><tr><th>年度（1年間）</th><th>博物館 1館あたりの利用者数（人）</th><th>博物館類似施設 1館あたりの利用者数（人）</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


FAQ = [
    ("人気度は、どうやって決まるのですか？",
     f'100点満点で、①展示の種類の多さ（{K["V_MAX"]}点）②目玉展示（{K["M_MAX"]}点）③動線（{K["F_MAX"]}点）④混雑の少なさ（{K["C_MAX"]}点）'
     f'⑤休けい所・トイレ・売店（{K["R_REST"] + K["R_WC"] + K["R_SHOP"]}点）⑥料金のなっとく度（{K["P_MAX"]}点）を足したものです。'
     "★は20点で1つです。計算式は、このページの「人気度の計算式」に全部のせています。この式と点数は、このページで決めた設定（めやす）です。"),
    ("展示を置いたのに、だれも見に来ません。",
     "展示は、となり（上下左右）に通路がないと見られません。その通路が、入口からつながっていることも必要です。"
     "たどりつけない展示には、赤い「！」のマークが出ます。通路を置いて、入口までつなげてください。"),
    ("人気が出たのに、満足度が下がりました。なぜですか？",
     f'人気度が上がると来館者がふえ、通路が混みます。1マスに{K["CAP_OK"] + 1}人以上いると「混んでいる」になり、展示がよく見えなくなって満足度が下がります。'
     "通路を2列にする、人気の展示をはなして置く、同じ種類の展示をもう1つ置く、回り道ができる輪の形にする、などで混雑をへらせます。"),
    ("入館料は、高いほうがもうかりますか？",
     "高くすると1人あたりの収入はふえますが、来る人がへり、料金のなっとく度も下がります。「ちょうどいい料金」は、たどりつける展示の人気の点の合計で決まります（設定）。"
     "展示がふえるほど、高めの料金でもなっとくしてもらえます。"),
    ("日本に博物館は、いくつありますか？",
     f"文部科学省の令和6年度社会教育統計（令和6年10月1日現在）では、博物館が{M_N:,}館、博物館類似施設が{R_N:,}館です。合わせると{ALL_N:,}館になります（足し算はこのページで行いました）。"
     "博物館の数は、調査が始まってからいちばん多くなりました。"),
    ("学芸員とは、どんな仕事ですか？",
     "博物館で、資料を集める・整理する、保管する、展示する、調べて研究する、教える活動をする、といった仕事をする専門の職員です（文化庁「学芸員になるには」）。"
     f"令和6年10月1日現在、博物館の学芸員は{CU_M:,}人、博物館類似施設の学芸員は{CU_R:,}人です（文部科学省 令和6年度社会教育統計）。"),
    ("このシミュレーターは、本当の博物館と同じですか？",
     "いいえ。展示の費用や人気の点、来館者の歩き方、人気度の式は、このページで決めた設定（めやす）です。"
     "本当の博物館は、もうけるためではなく、大切な資料を集めて守り、調べて、みんなに見せるための場所です。入館料だけでなく、国や市などのお金、寄付などでも支えられています。"),
]
REL = [("chisou", "🪨", "地層のでき方と柱状図シミュレーター（鍵層・化石・断層・しゅう曲）"), ("kofun-ookisa-3d", "🗝️", "古墳の大きさ 3D"),
       ("taiyoukei-tsukuru", "🪐", "自分だけの太陽系を作ろう"), ("ginga-tsukuru", "🌌", "銀河を作ろう"),
       ("queue-docchi", "🧍", "行列、1列並び vs レジ別 どっちが速い？"), ("hinan-crowd", "🚪", "群衆避難シミュレーター")]
QUIZ = [
    ("問1　博物館の4つの大切な仕事は？", "<b>集める・保管する・調べる・見せる</b>。文化庁は、博物館を「資料収集・保存、調査研究、展示、教育普及」の活動をまとめて行う施設と説明しています。"),
    ("問2　博物館で資料を集めたり、調べたり、展示を作ったりする専門の職員を何という？", "<b>学芸員（がくげいいん）</b>。"),
    (f"問3　日本の博物館は、令和6年10月1日現在で何館？（博物館類似施設はのぞく）", f"<b>{M_N:,}館</b>（文部科学省 令和6年度社会教育統計）。博物館類似施設の{R_N:,}館を合わせると{ALL_N:,}館です。"),
    ("問4　このシミュレーターで、来館者がふえすぎると何が起こる？", "<b>通路や展示の前が混んで、満足度が下がる</b>。通路を広くしたり、人気の展示をはなして置いたりすると、混雑をへらせます。"),
    ("問5　展示を置くとき、わすれてはいけないことは？", "<b>となりに通路を置き、入口までつなげる</b>こと。つながっていない展示は、だれも見られません。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ</h2>
<ul>
<li><b>置く</b>：下のパレットから置くものをえらび、マス目をタップ（クリック）します。同じものをもう一度タップすると消せます。「けす」をえらんでタップしても消せます。</li>
<li><b>通路でつなぐ</b>：来館者は通路の上だけを歩きます。展示・休けい所・売店・トイレは、となり（上下左右）の通路から使います。入口（下のとびら）から通路がつながっていないと、たどりつけません。</li>
<li><b>開館する</b>：「▶ 開館する」をおすと、来館者（つぶの人）が入口から入って、見たい展示を近い順に回り、出口（入口と同じとびら）から帰ります。1日は9時30分から17時30分までです。</li>
<li><b>混雑</b>：通路のマスは、人が多いほど黄色から赤に変わります。混んだマスでは展示がよく見えず、満足度が下がります。</li>
<li><b>早送り</b>：速さを変えたり、「＋1日」「＋7日」「＋30日」でまとめて進めたりできます。</li>
<li><b>お金</b>：入館料と売店の売り上げが収入、展示やしせつの維持費と運営費が支出です。予算で新しい展示を買います。</li>
<li><b>保存</b>：配置・予算・日にちは、このブラウザに自動で保存されます（「はじめから」で消せます）。</li>
</ul>

<h2>人気度の計算式（設定・めやす）</h2>
<p>人気度は100点満点です。計算式はかくさず、全部ここにのせます。<b>この式と点数は、このページで決めた設定（めやす）</b>で、本当の博物館の人気を表す決まった式があるわけではありません。</p>
{score_table()}
<h3>「ちょうどいい料金」と、なっとく度</h3>
<p>ちょうどいい料金（円）＝ {K['FAIR0']} ＋ {K['FAIR_A']:g} ×（たどりつける展示の種類の、人気の点の合計）。入館料がちょうどいい料金の半分より安ければ、なっとく度は1（満点）、同じなら0.5、1.5倍より高いと0になります。</p>
<h3>1日の来館者数</h3>
<p>来館者数 ＝（{K['N0']} ＋ {K['N_POP']:g} × 直前3日間の人気度の平均）× 料金の係数 × 曜日の係数 × 日ごとのゆらぎ。</p>
<ul>
<li><b>料金の係数</b> ＝ {K['PF0']:g} − {K['PF1']:g} ×（入館料 ÷ ちょうどいい料金）。{K['PFMIN']:g}より小さくはなりません。無料なら{K['PF0']:g}です。</li>
<li><b>曜日の係数</b>：土曜と日曜は{K['WKND']:g}、月曜から金曜は1。</li>
<li><b>日ごとのゆらぎ</b>：{K['N_R0']:g}〜{K['N_R0'] + K['N_R1']:g}の間で毎日変わります。</li>
<li>入館は、閉館の60分前までです。お昼ごろに少し多くなるようにしています。</li>
</ul>
<h3>来館者の動き方</h3>
<ul>
<li>入るときに、展示の種類ごとに「見たい」かどうかを決めます。確率は {K['WANT_P0']:g} ＋ {K['WANT_PA']:g} × 人気の点 です（下の表）。</li>
<li>見たい展示を、今いる所から近い順に回ります（人がたくさん見ている展示は、少しあと回しにします）。1分で1マス歩き、展示の前では「立ち止まる時間」だけ見ます。</li>
<li>1マスに{K['CAP_OK'] + 1}人以上いると「混んでいる」。混んだ中で見た展示は、{K['Q_CROWD']:g}回分にしか数えません。{K['CAP_MAX']}人いるマスには入れず、手前で待ちます（{K['PATIENCE']}分待ったら、すき間から進みます）。</li>
<li>体力は{K['STAM0']}〜{K['STAM0'] + K['STAM_R']}。1マス歩くと1、1分見ると0.5へります。なくなると、休けい所があれば休んで{K['REST_GAIN']}回復し（{K['REST_MAX']}回まで）、なければ見るのをやめて帰ります。</li>
<li>{K['WC_P'] * 100:.0f}%の人は、とちゅうでトイレに行きたくなります。{K['SHOP_P'] * 100:.0f}%の人は、帰りに売店によって、1人{K['SHOP_YEN']}円の買い物をします。</li>
</ul>
<h3>満足度</h3>
<p>来館者1人の満足度（100点満点）＝ 100 ×（{K['S_SEE']:g} × 見たい展示をゆっくり見られた割合 ＋ {K['S_CROWD']:g} ×（1 − 混んだマスにいた時間の割合）＋ {K['S_REST']:g} × つかれたとき休めたか ＋ {K['S_WC']:g} × トイレに行けたか ＋ {K['S_PRICE']:g} × 料金のなっとく度）。画面の「満足度」は、その日の全員の平均です。</p>
<h3>展示としせつの設定</h3>
{ex_table()}
<p>はじめの予算は{K['MONEY0']}万円、運営費は1日{K['BASE_RUN']:g}万円です。置いたものを消すと、費用の{K['REFUND'] * 100:.0f}%がもどります。これらも設定（めやす）です。</p>

<h2>博物館の仕事：集める・保管する・調べる・見せる</h2>
<p>博物館は、めずらしい物をならべて見せるだけの場所ではありません。文化庁は、博物館を「資料収集・保存、調査研究、展示、教育普及といった活動を一体的に行う施設」と説明しています。やさしく言うと、次の4つです。</p>
<ul>
<li><b>集める（収集）</b>：化石、昆虫、昔の道具、絵など、のこしておきたい資料を集めます。</li>
<li><b>保管する（保存）</b>：資料がいたまないように、温度やしつ度、光、虫に気をつけて、収蔵庫（しゅうぞうこ）で守ります。展示室に出ているのは、持っている資料の一部です。</li>
<li><b>調べる（調査研究）</b>：その資料が、いつ・どこの・何なのかを調べ、新しく分かったことを発表します。</li>
<li><b>見せる（展示・教育普及）</b>：分かったことを、展示や解説、体験教室などで、みんなに伝えます。</li>
</ul>
<p>このシミュレーターで作れるのは、4つのうちの「見せる」の部分だけです。本当の博物館では、見えない所で「集める・保管する・調べる」仕事がずっと続いています。</p>

<h2>学芸員（がくげいいん）とは</h2>
<p>学芸員は、博物館ではたらく専門の職員です。文化庁の「学芸員になるには」では、おもな仕事として、博物館資料の収集・整理、保管・保存、展示・活用、調査研究、教育普及活動などがあげられています。大学で決められた科目を学ぶなどして資格を取り、博物館にやとわれて、はじめて学芸員としてはたらけます。</p>
<p>文部科学省の令和6年度社会教育統計（令和6年10月1日現在）によると、<b>博物館の学芸員は{CU_M:,}人、博物館類似施設の学芸員は{CU_R:,}人</b>で、どちらも調査が始まってからいちばん多くなりました。博物館1館あたりにすると約{CU_M / M_N:.1f}人です（わり算はこのページで行いました）。</p>

<h2>日本に博物館はいくつある？</h2>
<p>文部科学省は、およそ3年ごとに「社会教育調査」を行い、博物館や図書館などの数を調べています。令和6年度の調査（令和6年10月1日現在）では、<b>博物館が{M_N:,}館、博物館類似施設が{R_N:,}館</b>でした。合わせると{ALL_N:,}館です。</p>
<p>「博物館」は、法律にもとづいて登録された登録博物館と、それに近いものとして指定された指定施設のことです。「博物館類似施設」は、登録や指定はされていないけれど、博物館と同じような活動をしている施設です。一つ前の令和3年度の調査では、登録博物館{R3['touroku']}館、指定施設（当時は博物館相当施設）{R3['shitei']}館、博物館類似施設{R3['ruiji']:,}館、合わせて{R3['total']:,}館でした（文化庁「博物館の概要」）。この統計の「博物館」には、歴史や科学の博物館のほか、美術館、動物園、植物園、水族館などもふくまれます。</p>
{trend_table()}
<p>博物館の数は、この約20年、少しずつふえています。学芸員の数も、ふえ続けています。</p>

<h2>1年間に、どのくらいの人が来る？</h2>
<p>同じ統計によると、令和5年度（令和5年4月〜令和6年3月）の1年間の利用者数は、<b>博物館1館あたり{U_M:,}人、博物館類似施設1館あたり{U_R:,}人</b>でした。ここでいう利用者数は、入館者数に、講座を受けた人や集まりに参加した人を足した数です。</p>
{users_table()}
<ul>
<li>博物館1館あたり{U_M:,}人を365日でわると、1日あたり約{PER_DAY:.0f}人です（このページで計算しためやす。休館日があるので、開いている日の人数はもう少し多くなります）。もちろん、大きな館と小さな館では大きくちがいます。</li>
<li>1館あたりの数に館の数をかけると、博物館が約{oku(TOT_M)}人、博物館類似施設が約{oku(TOT_R)}人になります（このページでかけ算しためやす。正確な合計は、参考資料の e-Stat の統計表にあります）。</li>
<li>令和2年度（2020年度）は、1館あたり{USERS[-2][1]:,}人と、その前の平成29年度の半分より少なくなりました。新型コロナウイルス感染症が広がった時期と重なっています。令和5年度は、令和2年度の約{U_M / USERS[-2][1]:.2f}倍までもどりました。</li>
</ul>

<h2>博物館に行くときに見てみよう</h2>
<ul>
<li><b>順路（じゅんろ）</b>：どんな順番で見るように作られているか。行き止まりや、人がたまりやすい所はあるか。</li>
<li><b>目玉展示の場所</b>：入口の近くにあるか、おくにあるか。おくにあると、とちゅうの展示も見てもらえます。</li>
<li><b>休けい所・トイレ・売店の場所</b>：つかれるころに休めるようになっているか。</li>
<li><b>解説の文字</b>：だれが調べて、だれが書いたのか。学芸員の仕事が見えてきます。</li>
</ul>
<p>学校の社会科や理科、総合的な学習の時間の見学で博物館に行くときにも、作る人の目で見ると、新しい発見があります。</p>

<h2>たしかめクイズ</h2>
<div class="hk-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>展示は全部1マスの大きさで、費用・維持費・人気の点は、このページで決めた設定（めやす）です。本当の資料のねだんや人気とは関係ありません。</li>
<li>「集める・保管する・調べる」仕事、収蔵庫、学芸員やスタッフの人数、特別展、季節や天気、団体の見学は入れていません。</li>
<li>来館者は、見たい展示のうち近くてすいているものへまっすぐ向かいます。本当の人は、順路の矢印にしたがったり、気になった所で立ち止まったりします。</li>
<li>入口と出口は同じ1つのとびらです。</li>
<li>本当の博物館は、利益（もうけ）のためだけの施設ではありません。国や都道府県、市町村のお金、寄付などでも支えられています。このページの「予算」は、ゲームとして分かりやすくするためのものです。</li>
<li>実在の博物館や展示物をまねたものではありません。絵は、ふんいきを伝えるための表現です。</li>
</ul>

<h2>まとめ：人気の博物館は「見やすい・回りやすい・休める」</h2>
<p>展示の種類をふやし、目玉を作ると人が集まります。でも、人が集まるほど混むので、通路を広くしたり、休けい所を置いたりして、気持ちよく回れるようにすることが大切です。日本には{ALL_N:,}の博物館と博物館類似施設があります。近くの博物館で、展示のならべ方や通路の作り方を、ぜひ見てみてください。</p>
"""

REFS = [
    f'文部科学省「令和6年度社会教育統計（社会教育調査の結果）の確定値を公表します」（令和8年3月27日。調査期日：施設数・職員数は令和6年10月1日現在、利用者数は令和5年度間） <a href="{U["stat"]}" target="_blank" rel="noopener">{U["stat"]}</a> '
    f'（表1 施設数の推移：博物館{M_N:,}・博物館類似施設{R_N:,}／表3 指導系職員の状況：学芸員 博物館{CU_M:,}人・博物館類似施設{CU_R:,}人／表4 1施設当たりの利用者数：博物館{U_M:,}人・博物館類似施設{U_R:,}人。過去の年度の数字も同じ表から）',
    f'政府統計の総合窓口 e-Stat「社会教育調査」統計表 <a href="{H.escape(U["estat"])}" target="_blank" rel="noopener">{H.escape(U["estat"])}</a> （くわしい集計表。種類別の館数や入館者数の合計など）',
    f'文部科学省「社会教育調査」 <a href="{U["chousa"]}" target="_blank" rel="noopener">{U["chousa"]}</a> （調査の概要・結果の一覧）',
    f'文化庁「1. 博物館の概要」 <a href="{U["gaiyo"]}" target="_blank" rel="noopener">{U["gaiyo"]}</a> （博物館は資料収集・保存、調査研究、展示、教育普及の活動を一体的に行う施設。令和3年10月現在：登録博物館{R3["touroku"]}館・指定施設{R3["shitei"]}館・博物館類似施設{R3["ruiji"]:,}館・計{R3["total"]:,}館）',
    f'文化庁「学芸員になるには」 <a href="{U["gakugei"]}" target="_blank" rel="noopener">{U["gakugei"]}</a> （学芸員のおもな仕事：博物館資料の収集・整理、保管・保存、展示・活用、調査研究、教育普及活動など。資格の取り方）',
    f"博物館と博物館類似施設を合わせた数（{ALL_N:,}館）、1館あたりの学芸員の数、1日あたりの利用者数（約{PER_DAY:.0f}人）、利用者数の合計のめやす（約{oku(TOT_M)}人・約{oku(TOT_R)}人）は、上の統計の数字から、このページで計算したものです。",
    "展示・しせつの費用、維持費、人気の点、来館者の動き方、来館者数・満足度・人気度の式、はじめの予算は、このページで決めた設定（めやす）です。実在の博物館の数字ではありません。",
]

STAGE = r"""
<style>
.panel h2.hk-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.hk-h:first-child{margin-top:0}
.hk-cv{display:block;width:100%;border-radius:14px;border:1px solid #e7d8b8;background:#f6f1e7}
#hkCv{touch-action:manipulation;cursor:pointer;aspect-ratio:10/10.4}
#hkMeter{aspect-ratio:16/7}
#hkHist{aspect-ratio:16/6}
.hk-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.hk-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.hk-ctrl .btn{width:auto;padding:11px 16px;min-height:44px}
.hk-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.hk-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 12px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px}
.hk-chips button.on{background:#fef3c7;border-color:#b45309;color:#78350f}
.hk-chips button small{font-weight:700;color:var(--ink-2);margin-left:3px;font-size:11px}
.hk-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center;flex:0 0 100%}
.hk-slider{margin-top:12px}
.hk-slider label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:14px;margin-bottom:4px}
.hk-slider label b{font-size:20px;color:#b45309;font-variant-numeric:tabular-nums;text-align:right}
.hk-slider input[type=range]{width:100%;height:34px;accent-color:#b45309}
.hk-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:0 0 12px}
.hk-sum div{background:#fef3c7;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.hk-sum.hk-money div{background:#f1f5f9}
.hk-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.hk-sum b{display:block;font-size:17px;color:#78350f;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.hk-sum.hk-money b{color:#0f172a}
.hk-sum b.hk-star{color:#d97706;letter-spacing:.02em}
.hk-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.hk-note{font-size:13.5px;color:var(--ink);background:#fef3c7;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700}
.hk-box{border:1px solid var(--line);border-radius:14px;padding:10px 12px 12px;margin-top:12px;background:#fff}
.hk-box>b{font-size:13.5px}
.hk-tool{font-size:13px;line-height:1.6;margin:8px 0 0;color:var(--ink)}
.hk-rank{list-style:none;margin:10px 0 0;padding:0}
.hk-rank li{display:grid;grid-template-columns:34px minmax(0,1fr);gap:4px 8px;align-items:center;padding:7px 0;border-bottom:1px solid var(--line);font-size:13.5px}
.hk-rank li>i{font-style:normal;font-weight:800;color:#b45309;text-align:center}
.hk-rank li b{font-weight:800}
.hk-rank li em{font-style:normal;color:var(--ink-2);font-size:12px;margin-left:6px}
.hk-rank .bar{grid-column:2;height:8px;border-radius:5px;background:#f1f5f9;overflow:hidden}
.hk-rank .bar u{display:block;height:100%;background:linear-gradient(90deg,#f59e0b,#d97706);border-radius:5px;text-decoration:none}
.hk-empty{font-size:13px;color:var(--ink-2);background:#f8fafc;border:1px dashed var(--line);border-radius:12px;padding:14px;text-align:center;margin-top:10px}
.hk-tbl{overflow-x:auto;margin-top:10px}
.hk-tbl table{width:100%;border-collapse:collapse;font-size:12.5px;min-width:300px}
.hk-tbl th,.hk-tbl td{border:1px solid var(--line);padding:6px 8px;text-align:center}
.hk-tbl th{background:#fffbeb}
.hk-tbl td:first-child{text-align:left}
.hk-end{background:linear-gradient(135deg,#fef3c7,#ffedd5);border:1px solid #fde68a;border-radius:14px;padding:14px 16px;margin-top:12px;font-size:14px;line-height:1.8}
.hk-end b{color:#b45309}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:560px}
.hk-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.hk-quiz summary{cursor:pointer;font-weight:700}
.hk-quiz p{margin:8px 0 2px}
@media (max-width:760px){.hk-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#hkMeter{aspect-ratio:1/1.12}#hkHist{aspect-ratio:16/10}.hk-sum b{font-size:15.5px}.hk-ctrl .btn{padding:11px 13px}.hk-slider label b{font-size:17px}.hk-chips button{padding:8px 10px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="hk-h">① 博物館を作って、開館する</h2>
    <div class="hk-sum">
      <div><span>人気度</span><b class="hk-star" id="sPop"></b><small id="sPopS"></small></div>
      <div><span>1日の来館者数</span><b id="sVis"></b><small id="sVisS"></small></div>
      <div><span>満足度</span><b id="sSat"></b><small id="sSatS"></small></div>
      <div><span>混み具合</span><b id="sCrowd"></b><small id="sCrowdS"></small></div>
    </div>
    <canvas class="hk-cv" id="hkCv" aria-label="上から見た博物館の中。マス目に展示と通路がならび、来館者が歩き回っています。混んだ通路は黄色や赤になります"></canvas>
    <p class="hk-hint">下のパレットで置くものをえらんで、<b>マス目をタップ</b>すると置けます。同じものをもう一度タップすると消えます。来館者は<b>通路</b>の上だけを歩くので、展示のとなりに通路を置き、<b>入口（下のとびら）までつなげて</b>ください。通路の色は、すいていると砂色、混むと<b>黄色→赤</b>になります。</p>
    <div class="hk-chips" id="hkTools" role="group" aria-label="置くものをえらぶ"></div>
    <p class="hk-tool" id="hkToolInfo"></p>
    <p class="hk-note" id="hkNote" aria-live="polite"></p>

    <div class="hk-ctrl">
      <button class="btn btn-primary" id="hkPlay" type="button">▶ 開館する</button>
      <button class="btn btn-ghost" id="hkD1" type="button">＋1日</button>
      <button class="btn btn-ghost" id="hkD7" type="button">＋7日</button>
      <button class="btn btn-ghost" id="hkD30" type="button">＋30日</button>
    </div>
    <div class="hk-chips" id="hkSpeed"><button type="button" data-v="8">ゆっくり</button><button type="button" data-v="30">ふつう</button><button type="button" data-v="120">はやい</button><button type="button" data-v="480">とてもはやい</button></div>
    <div class="hk-slider">
      <label for="hkFee"><span>🎫 入館料（1人）</span><b id="hkFeeV"></b></label>
      <input type="range" id="hkFee" min="0" max="2000" step="10" value="400" aria-label="入館料">
      <p class="hk-hint" id="hkFeeS" style="margin:2px 0 0"></p>
    </div>
    <div class="hk-sum hk-money" style="margin-top:12px">
      <div><span>予算（のこり）</span><b id="mMoney"></b><small>展示を買うお金</small></div>
      <div><span>前の日の収入</span><b id="mIn"></b><small id="mInS"></small></div>
      <div><span>前の日の支出</span><b id="mOut"></b><small id="mOutS"></small></div>
      <div><span>前の日の収支</span><b id="mNet"></b><small id="mNetS"></small></div>
    </div>
    <div class="hk-ctrl">
      <button class="btn btn-ghost" id="hkSnd" type="button" aria-pressed="false">🔇 音：オフ</button>
      <button class="btn btn-ghost" id="hkClear" type="button">🧹 ぜんぶ消す（通路も）</button>
      <button class="btn btn-ghost" id="hkRe" type="button">↩ はじめから</button>
    </div>

    <h2 class="hk-h">② 人気度メーター（点数のうちわけ）</h2>
    <canvas class="hk-cv" id="hkMeter" aria-label="人気度のメーターと、6つの項目の点数のぼうグラフ"></canvas>
    <div class="hk-tbl" id="hkBreak"></div>
    <p class="hk-hint">人気度は100点満点。★は20点で1つです。式は下の「人気度の計算式」に全部のせています（このページで決めた設定・めやす）。</p>

    <h2 class="hk-h">③ 展示の人気ランキング</h2>
    <p class="hk-hint">見た人の数が多い順です。「ゆっくり見られた」は、混んでいない時に見られた割合です。</p>
    <div id="hkRank"></div>

    <h2 class="hk-h">④ これまでの記録（来館者数と人気度）</h2>
    <canvas class="hk-cv" id="hkHist" aria-label="日ごとの来館者数のぼうグラフと、人気度の折れ線グラフ"></canvas>

    <div class="hk-end" id="hkEnd"></div>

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
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);   // 動きを減らす設定
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';

  // ---------- 設定（めやす）。Python 側の CFG と同じもの ----------
  const CFG = /*CFG*/;
  const K = CFG.k, EX = CFG.ex, FAC = CFG.fac, COLS = K.COLS, ROWS = K.ROWS, NC = COLS * ROWS, ENT = K.ENT;
  const TY = {}; EX.forEach(e => { e.ex = true; TY[e.id] = e; }); FAC.forEach(f => { TY[f.id] = f; });
  const KEY = 'shimulabo-hakubutsukan-tsukuru-v1';
  const WD = ['月', '火', '水', '木', '金', '土', '日'];
  const NB = []; for (let c = 0; c < NC; c++) { const x = c % COLS, y = (c / COLS) | 0, a = []; if (y > 0) a.push(c - COLS); if (x < COLS - 1) a.push(c + 1); if (y < ROWS - 1) a.push(c + COLS); if (x > 0) a.push(c - 1); NB.push(a); }

  // ---------- 状態 ----------
  const st = { g: [], money: K.MONEY0, dayNo: 0, fee: K.FEE0, hist: [], tot: {}, seed: 2611, tool: 'path', play: false, speed: 30, snd: false, lastS: null, lastDay: null };
  let A = null, D = null, occ = new Int16Array(NC), heat = new Float32Array(NC), fx = [], dirty = true, acc = 0, TT = 0, domKey = '', hover = -1, msgT = 0;
  const disp = { pop: 0, parts: [0, 0, 0, 0, 0, 0], spark: 0 };
  function startGrid() { const g = new Array(NC).fill(''); CFG.start.forEach(([x, y, t]) => { g[y * COLS + x] = t; }); g[ENT] = 'path'; return g; }
  function save() { try { localStorage.setItem(KEY, JSON.stringify({ v: 1, g: st.g, money: st.money, dayNo: st.dayNo, fee: st.fee, hist: st.hist.slice(-60), tot: st.tot, seed: st.seed, lastS: st.lastS, lastDay: st.lastDay })); } catch (_) { } }
  function load() {
    try {
      const o = JSON.parse(localStorage.getItem(KEY) || 'null'); if (!o || o.v !== 1 || !Array.isArray(o.g) || o.g.length !== NC) return false;
      st.g = o.g.map(t => (t && TY[t]) ? t : ''); st.g[ENT] = 'path';
      st.money = isFinite(+o.money) ? +o.money : K.MONEY0; st.dayNo = Math.max(0, o.dayNo | 0); st.fee = clamp(+o.fee || 0, 0, 2000);
      st.hist = Array.isArray(o.hist) ? o.hist.filter(h => h && isFinite(h.n) && isFinite(h.pop)).slice(-60) : []; st.tot = (o.tot && typeof o.tot === 'object') ? o.tot : {};
      st.seed = (o.seed | 0) || 2611; st.lastS = o.lastS || null; st.lastDay = o.lastDay || null; return true;
    } catch (_) { return false; }
  }

  // ---------- 館内のつながりを調べる ----------
  function bfs(src) { const d = new Int16Array(NC).fill(-1), q = []; src.forEach(c => { if (d[c] < 0) { d[c] = 0; q.push(c); } }); for (let i = 0; i < q.length; i++) { const c = q[i]; for (const n of NB[c]) if (d[n] < 0 && st.g[n] === 'path') { d[n] = d[c] + 1; q.push(n); } } return d; }
  function analyze() {
    const reach = bfs([ENT]), spots = {}, ok = new Uint8Array(NC); let up = 0, nEx = 0, nUn = 0;
    for (let c = 0; c < NC; c++) {
      const t = st.g[c]; if (!t) continue; up += TY[t].up; if (t === 'path') continue;
      let r = false; for (const n of NB[c]) if (st.g[n] === 'path' && reach[n] >= 0) { (spots[t] = spots[t] || []).push(n); r = true; }
      ok[c] = r ? 1 : 0; if (TY[t].ex) { nEx++; if (!r) nUn++; }
    }
    const fields = { exit: reach }; Object.keys(spots).forEach(k => { fields[k] = bfs(spots[k]); });
    const types = EX.filter(e => spots[e.id]).map(e => e.id);
    let best = 0, sumA = 0, bestId = ''; types.forEach(id => { sumA += TY[id].a; if (TY[id].a > best) { best = TY[id].a; bestId = id; } });
    const nspot = {}; Object.keys(spots).forEach(k => { nspot[k] = new Set(spots[k]).size; });
    A = { reach, fields, types, nspot, ok, up, nEx, nUn, best, bestId, sumA, fair: K.FAIR0 + K.FAIR_A * sumA, has: { rest: !!spots.rest, wc: !!spots.wc, shop: !!spots.shop } };
  }
  const priceOK = () => clamp(K.PRICE_OK0 - st.fee / A.fair, 0, 1);
  const priceF = () => clamp(K.PF0 - K.PF1 * st.fee / A.fair, K.PFMIN, K.PF0);
  const dwellOf = id => K.DW0 + Math.round(TY[id].a / K.DW_A) + TY[id].dw;

  // ---------- 人気度（100点） ----------
  function rates(S) { return S && S.n ? { see: S.want ? S.seen / S.want : 1, crowd: S.T ? S.crowdT / S.T : 0, rest: S.tired ? S.restOK / S.tired : 1 } : { see: 1, crowd: 0, rest: 1 }; }
  function score(S) {
    if (!A.types.length) return { V: 0, M: 0, F: 0, C: 0, R: 0, P: 0, total: 0, stars: 0, r: rates(null) };
    const r = rates(S), V = Math.min(K.V_MAX, K.V_PT * A.types.length), M = A.best, F = K.F_MAX * clamp(r.see, 0, 1), C = K.C_MAX * (1 - clamp(r.crowd, 0, 1));
    const R = (A.has.rest ? K.R_REST * clamp(r.rest, 0, 1) : 0) + (A.has.wc ? K.R_WC : 0) + (A.has.shop ? K.R_SHOP : 0), P = K.P_MAX * priceOK();
    const total = V + M + F + C + R + P; return { V, M, F, C, R, P, total, stars: total / 20, r };
  }
  const curS = () => (D && D.S.n >= 5) ? D.S : st.lastS;
  function demand(r) {
    if (!A.types.length) return 0; const h = st.hist.slice(-3), pop = h.length ? h.reduce((a, b) => a + b.pop, 0) / h.length : score(st.lastS).total;
    return Math.round((K.N0 + K.N_POP * pop) * priceF() * ((st.dayNo % 7 >= 5) ? K.WKND : 1) * (K.N_R0 + K.N_R1 * r()));
  }

  // ---------- 1日のシミュレーション（1ティック＝1分） ----------
  const newS = () => ({ n: 0, sat: 0, T: 0, crowdT: 0, want: 0, seen: 0, good: 0, tired: 0, restOK: 0, wcNeed: 0, wcOK: 0, shop: 0, peak: 0 });
  function startDay(nFix) {
    const r = rng(st.seed + st.dayNo * 7919 + 13), N = nFix != null ? Math.max(0, nFix | 0) : demand(r), arr = [];
    for (let i = 0; i < N; i++) arr.push(Math.floor(K.LAST_IN * (i % 2 ? (r() + r()) / 2 : r()))); arr.sort((a, b) => a - b);
    occ.fill(0); D = { t: 0, r, arr, ai: 0, vs: [], S: newS(), per: {}, view: {}, N, nid: 0, done: false };
  }
  function spawn() {
    const r = D.r; let want = A.types.filter(id => r() < K.WANT_P0 + K.WANT_PA * TY[id].a); if (!want.length && A.bestId) want = [A.bestId];
    D.vs.push({ id: D.nid++, c: ENT, p: ENT, want, want0: want.length, seen: 0, good: 0, st: K.STAM0 + r() * K.STAM_R, T: 0, cr: 0, dw: 0, tg: null, in: -1, face: -1,
      wc: r() < K.WC_P ? 1 : 0, wcAt: 20 + Math.floor(r() * 40), shop: r() < K.SHOP_P ? 1 : 0, tired: 0, rested: 0, wait: 0, kid: r() < .35, hue: Math.floor(r() * 360), ox: (r() - .5) * .52, oy: (r() - .5) * .52, mv: 0, busy: 0 });
    occ[ENT]++;
  }
  const can = (k, c) => A.fields[k] && A.fields[k][c] >= 0;
  function pick(v) {
    if (D.t >= K.DAY) { v.want.length = 0; return 'exit'; }
    if (v.wc === 1 && v.T >= v.wcAt) { if (can('wc', v.c)) return 'wc'; v.wc = 3; }
    if (v.st <= 0 && v.want.length) { v.tired = 1; if (v.rested < K.REST_MAX && can('rest', v.c)) return 'rest'; v.want.length = 0; }
    if (v.want.length) {
      let b = null, bd = 1e9; for (const id of v.want) { if (!can(id, v.c)) continue; const d = A.fields[id][v.c] + D.r() * K.PICK_R + K.AVOID * (D.view[id] || 0) / A.nspot[id]; if (d < bd) { bd = d; b = id; } }
      if (b) return b; v.want.length = 0;
    }
    if (v.shop === 1) { if (can('shop', v.c)) return 'shop'; v.shop = 0; }
    return 'exit';
  }
  function facing(c, k) { for (const n of NB[c]) if (st.g[n] === k) return n; return -1; }
  function finish(v) {
    const S = D.S, see = v.want0 ? Math.min(1, v.good / v.want0) : 0, crowd = v.T ? v.cr / v.T : 0, restOK = v.tired ? (v.rested ? 1 : 0) : 1, wcOK = v.wc === 3 ? 0 : 1;
    const sat = 100 * (K.S_SEE * see + K.S_CROWD * (1 - crowd) + K.S_REST * restOK + K.S_WC * wcOK + K.S_PRICE * priceOK());
    S.n++; S.sat += sat; S.T += v.T; S.crowdT += v.cr; S.want += v.want0; S.seen += v.seen; S.good += v.good;
    if (v.tired) { S.tired++; if (v.rested) S.restOK++; } if (v.wc) { S.wcNeed++; if (v.wc === 2) S.wcOK++; } if (v.shop === 2) S.shop++;
    if (v.in < 0) occ[v.c]--; v.done = true; v.sat = sat;
  }
  function stepV(v) {
    v.T++; v.p = v.c; v.mv = 0;
    if (v.in >= 0) { if (--v.dw <= 0) { v.in = -1; occ[v.c]++; v.tg = null; } return; }
    const cr = occ[v.c] > K.CAP_OK; if (cr) v.cr++;
    if (v.dw > 0) { v.dw--; if (v.dw === 0) { v.busy = 0; if (v.at) { D.view[v.at]--; v.at = null; } } return; }
    if (!v.tg) v.tg = pick(v);
    const f = A.fields[v.tg]; if (!f || f[v.c] < 0) { v.want = v.want.filter(x => x !== v.tg); v.tg = null; if (!A || A.reach[v.c] < 0) finish(v); return; }
    if (f[v.c] === 0) {
      const k = v.tg; v.tg = null;
      if (k === 'exit') { finish(v); return; }
      const fc = facing(v.c, k); v.face = fc;
      if (k === 'rest') { v.in = fc; occ[v.c]--; v.dw = K.REST_DW; v.st += K.REST_GAIN; v.rested++; return; }
      if (k === 'wc') { v.in = fc; occ[v.c]--; v.dw = K.WC_DW; v.wc = 2; return; }
      if (k === 'shop') { v.in = fc; occ[v.c]--; v.dw = K.SHOP_DW; v.shop = 2; return; }
      const q = cr ? K.Q_CROWD : 1, pe = D.per[k] || (D.per[k] = { v: 0, g: 0 });
      v.seen++; v.good += q; pe.v++; pe.g += q; v.dw = dwellOf(k); v.st -= v.dw * .5; v.busy = cr ? 2 : 1; v.at = k; D.view[k] = (D.view[k] || 0) + 1; v.want = v.want.filter(x => x !== k); return;
    }
    let nb = -1, bo = 1e9; for (const n of NB[v.c]) if (f[n] === f[v.c] - 1) { const o = occ[n] + D.r() * .9; if (o < bo) { bo = o; nb = n; } }
    if (nb < 0) return;
    if (occ[nb] >= K.CAP_MAX && v.wait < K.PATIENCE) { v.wait++; if (!cr) v.cr++; return; }
    v.wait = 0; occ[v.c]--; v.c = nb; occ[nb]++; v.st--; v.mv = 1;
  }
  function tick(anim) {
    while (D.ai < D.arr.length && D.arr[D.ai] <= D.t) { spawn(); D.ai++; }
    const vs = D.vs; for (let i = 0; i < vs.length; i++) if (!vs[i].done) stepV(vs[i]);
    let w = 0; for (let i = 0; i < vs.length; i++) { const v = vs[i]; if (!v.done) vs[w++] = v; else if (anim && !RM && fx.length < 50) fx.push({ c: v.c, ch: v.sat >= 70 ? '♥' : v.sat >= 50 ? '♪' : '…', col: v.sat >= 70 ? '#e11d48' : v.sat >= 50 ? '#d97706' : '#64748b', life: 1, ox: v.ox }); }
    vs.length = w; if (w > D.S.peak) D.S.peak = w;
    D.t++;
    if (D.t >= K.DAY + 60) { for (const v of vs) finish(v); vs.length = 0; }
    if (D.t >= K.DAY && !vs.length) endDay();
  }
  function endDay() {
    const S = D.S, sc = score(S.n ? S : null), inc = (S.n * st.fee + S.shop * K.SHOP_YEN) / 10000, exp = K.BASE_RUN + A.up;
    Object.keys(D.per).forEach(k => { const t = st.tot[k] || (st.tot[k] = { v: 0, g: 0 }); t.v += D.per[k].v; t.g += D.per[k].g; });
    const rec = { d: st.dayNo + 1, n: S.n, pop: +sc.total.toFixed(1), sat: S.n ? +(S.sat / S.n).toFixed(1) : 0, crowd: S.T ? +(100 * S.crowdT / S.T).toFixed(1) : 0, inc: +inc.toFixed(2), exp: +exp.toFixed(2), shop: S.shop, peak: S.peak };
    st.money = +(st.money + inc - exp).toFixed(2); st.hist.push(rec); if (st.hist.length > 60) st.hist.shift();
    if (S.n) st.lastS = S; st.lastDay = rec; st.dayNo++; D.done = true; D = null; occ.fill(0); save(); domKey = ''; dirty = true;
    return rec;
  }
  function runDay(nFix) { if (!D) startDay(nFix); let g = 0; const d = st.dayNo; while (st.dayNo === d && g++ < K.DAY + 80) tick(false); return st.lastDay; }
  function relayout() {
    analyze();
    if (D) { occ.fill(0); D.vs = D.vs.filter(v => st.g[v.c] === 'path' && A.reach[v.c] >= 0); D.view = {}; D.vs.forEach(v => { v.at = null; v.tg = null; v.dw = 0; v.in = -1; v.busy = 0; v.p = v.c; v.want = v.want.filter(x => A.types.indexOf(x) >= 0); occ[v.c]++; }); }
    dirty = true; domKey = '';
  }

  // ---------- 置く・消す ----------
  function say(s) { $('hkNote').textContent = s; msgT = TT; }
  function placeAt(c, tool, quiet) {
    if (c < 0 || c >= NC) return false;
    if (c === ENT) { if (!quiet) say('入口は動かせません。入口から通路をつなげていきましょう。'); return false; }
    const cur = st.g[c];
    if (tool === 'erase' || cur === tool) { if (!cur) return false; st.money = +(st.money + TY[cur].cost * K.REFUND).toFixed(2); st.g[c] = ''; if (!quiet) { say(`${TY[cur].n}を消しました（${fmtMan(TY[cur].cost * K.REFUND)}もどりました）。`); beep(300, .05); } }
    else {
      const T = TY[tool]; if (!T) return false; const back = cur ? TY[cur].cost * K.REFUND : 0;
      if (st.money + back < T.cost) { if (!quiet) { say(`予算が足りません。${T.n}は${fmtMan(T.cost)}、今の予算は${fmtMan(st.money)}です。開館して入館料をためましょう。`); beep(160, .08); } return false; }
      st.money = +(st.money + back - T.cost).toFixed(2); st.g[c] = tool; if (!quiet) beep(T.ex ? 660 : 520, .05);
    }
    relayout(); save();
    if (!quiet && tool !== 'erase' && st.g[c] && st.g[c] !== 'path' && !A.ok[c]) say(`${TY[st.g[c]].n}を置きました。でも、まだ通路がつながっていません。となりに通路を置いて、入口までつなげましょう。`);
    else if (!quiet && st.g[c]) say(`${TY[st.g[c]].n}を置きました（${fmtMan(TY[st.g[c]].cost)}）。`);
    return true;
  }
  function resetAll(keepGrid) { st.g = keepGrid ? st.g : startGrid(); st.fee = K.FEE0; st.money = K.MONEY0; st.dayNo = 0; st.hist = []; st.tot = {}; st.lastS = null; st.lastDay = null; D = null; occ.fill(0); heat.fill(0); fx = []; st.play = false; relayout(); save(); }

  // ---------- 音（はじめはオフ） ----------
  let AC = null;
  function beep(f, d) { if (!st.snd) return; try { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); if (AC.state === 'suspended') AC.resume(); const o = AC.createOscillator(), g = AC.createGain(); o.type = 'triangle'; o.frequency.value = f; g.gain.setValueAtTime(.07, AC.currentTime); g.gain.exponentialRampToValueAtTime(.001, AC.currentTime + d + .08); o.connect(g); g.connect(AC.destination); o.start(); o.stop(AC.currentTime + d + .1); } catch (_) { } }

  // ---------- 絵 ----------
  function fit(c, h) { const w = c.clientWidth || 600; if (h) { const hs = Math.round(h) + 'px'; if (c.style.height !== hs) { c.style.height = hs; c.style.aspectRatio = 'auto'; } } const hh = h || c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1); if (c.width !== Math.round(w * d) || c.height !== Math.round(hh * d)) { c.width = Math.round(w * d); c.height = Math.round(hh * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [w, hh, g]; }
  function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function poly(g, p, fill, stroke, lw) { g.beginPath(); for (let i = 0; i < p.length; i += 2) i ? g.lineTo(p[i], p[i + 1]) : g.moveTo(p[i], p[i + 1]); g.closePath(); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw || 1; g.stroke(); } }
  function line(g, p, col, lw) { g.beginPath(); for (let i = 0; i < p.length; i += 2) i ? g.lineTo(p[i], p[i + 1]) : g.moveTo(p[i], p[i + 1]); g.strokeStyle = col; g.lineWidth = lw || 1; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); }
  function circ(g, x, y, r, fill, stroke, lw) { g.beginPath(); g.arc(x, y, r, 0, TAU); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw || 1; g.stroke(); } }
  function ell(g, x, y, a, b, rot, fill) { g.beginPath(); g.ellipse(x, y, a, b, rot || 0, 0, TAU); g.fillStyle = fill; g.fill(); }
  function star(g, x, y, r, col) { g.beginPath(); for (let i = 0; i < 10; i++) { const a = -PI / 2 + i * PI / 5, q = i % 2 ? r * .45 : r; g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } g.closePath(); g.fillStyle = col; g.fill(); }
  function twinkle(g, x, y, r, a) { g.globalAlpha = clamp(a, 0, 1); line(g, [x - r, y, x + r, y], '#fff', 1); line(g, [x, y - r, x, y + r], '#fff', 1); g.globalAlpha = 1; }
  const ICON = {
    dino(g, t) {
      const B = '#fef3c7', hb = RM ? 0 : Math.sin(t * 1.6) * .6;
      g.beginPath(); g.moveTo(-16, 7); g.quadraticCurveTo(-8, -9, 2, -5); g.quadraticCurveTo(8, -4, 11, -11 + hb); g.strokeStyle = B; g.lineWidth = 2.4; g.lineCap = 'round'; g.stroke();
      poly(g, [9, -15 + hb, 17, -14 + hb, 17, -10.5 + hb, 10, -9.5 + hb], B); line(g, [11, -8 + hb, 16, -8.4 + hb], B, 1.4); circ(g, 12.3, -12.6 + hb, .9, '#3f3a2d');
      for (let i = 0; i < 4; i++) { const x = -7 + i * 3; line(g, [x, -5.5 + Math.abs(i - 1.5) * .8, x - 1, 2], B, 1.2); }
      line(g, [-3, -3, -4.5, 5, -1, 12, 2, 12], B, 1.8); line(g, [-1, -3, 3, 5, 1.5, 12, 4.5, 12], B, 1.8); line(g, [5, -4, 8, -.5, 7, 1.5], B, 1.3);
      line(g, [-15, 13, 15, 13], 'rgba(254,243,199,.45)', 1.4);
    },
    fossil(g) {
      poly(g, [-13, -9, 10, -12, 14, 7, 3, 13, -12, 9], '#d6d3d1', '#a8a29e', 1);
      g.beginPath(); for (let a = 0; a <= PI * 5.2; a += .2) { const r = 1 + a * .6; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.strokeStyle = '#78716c'; g.lineWidth = 1.8; g.lineCap = 'round'; g.stroke();
      for (let a = PI * 3.2; a <= PI * 5.2; a += .42) { const r0 = 1 + (a - TAU) * .6, r1 = 1 + a * .6; line(g, [Math.cos(a) * r0, Math.sin(a) * r0, Math.cos(a) * r1, Math.sin(a) * r1], '#78716c', .9); }
    },
    mineral(g, t) {
      poly(g, [-11, 11, -12, 4, -9, -1, -6, 4, -7, 11], '#f0abfc'); poly(g, [-3, 11, -7, -2, -3, -13, 1, -2], '#a78bfa'); poly(g, [3, 11, 1, 0, 6, -8, 10, 1, 8, 11], '#67e8f9');
      line(g, [-3, -13, -3, 11], 'rgba(255,255,255,.55)', 1); line(g, [6, -8, 5, 11], 'rgba(255,255,255,.55)', 1); line(g, [-13, 11, 12, 11], '#6366f1', 2);
      if (!RM) { twinkle(g, -1, -9, 3, Math.sin(t * 3) * .5 + .5); twinkle(g, 9, -3, 2.4, Math.sin(t * 3 + 2) * .5 + .5); } else twinkle(g, -1, -9, 3, .8);
    },
    insect(g, t) {
      g.fillStyle = '#fffbeb'; g.fillRect(-13, -13, 26, 26); g.strokeStyle = '#92400e'; g.lineWidth = 2; g.strokeRect(-13, -13, 26, 26);
      const s = RM ? 1 : .86 + Math.sin(t * 4) * .14; g.save(); g.translate(0, -2); g.scale(s, 1);
      ell(g, -5.5, -2, 5, 6, -.4, '#38bdf8'); ell(g, 5.5, -2, 5, 6, .4, '#38bdf8'); ell(g, -4, 5, 3.4, 4, .3, '#f472b6'); ell(g, 4, 5, 3.4, 4, -.3, '#f472b6'); g.restore();
      line(g, [0, -8, 0, 6], '#1f2937', 1.8); line(g, [0, -8, -2.5, -11], '#1f2937', .8); line(g, [0, -8, 2.5, -11], '#1f2937', .8);
      ell(g, -8, 10, 2.2, 1.6, 0, '#166534'); ell(g, 8, 10, 2.2, 1.6, 0, '#b91c1c');
    },
    stuffed(g) {
      line(g, [-14, 13, 14, 13], '#65a30d', 2);
      line(g, [-8, 5, -8.5, 13], '#854d0e', 2); line(g, [-4, 6, -4, 13], '#854d0e', 2); line(g, [3, 6, 3, 13], '#854d0e', 2); line(g, [6, 5, 7, 13], '#854d0e', 2);
      ell(g, -1, 3, 9.5, 5, 0, '#a16207'); poly(g, [5, 1, 8, -6, 11, -4, 9, 3], '#a16207'); ell(g, 10.5, -6.5, 3.8, 2.8, .2, '#a16207'); circ(g, 11.6, -7, .7, '#1c1917');
      line(g, [8.5, -9, 7, -14, 4.5, -15], '#78350f', 1.2); line(g, [7, -14, 8.5, -16.5], '#78350f', 1.2); line(g, [10, -9.5, 11.5, -14, 14, -15], '#78350f', 1.2); line(g, [11.5, -14, 10.5, -16.5], '#78350f', 1.2);
      ell(g, -10.5, 1, 1.6, 1.2, 0, '#fef3c7');
    },
    shell(g) {
      g.beginPath(); g.moveTo(-3, 11); g.lineTo(-13, -2); g.quadraticCurveTo(0, -19, 13, -2); g.lineTo(3, 11); g.closePath(); g.fillStyle = '#fda4af'; g.fill(); g.strokeStyle = '#e11d48'; g.lineWidth = 1.2; g.stroke();
      for (let i = -3; i <= 3; i++) line(g, [i * .6, 10, i * 3.6, -4 - (3 - Math.abs(i)) * 2.2], '#e11d48', .8);
      poly(g, [-5, 11, 5, 11, 4, 14, -4, 14], '#fb7185');
    },
    pottery(g) {
      g.beginPath(); g.moveTo(-6, -11); g.lineTo(6, -11); g.quadraticCurveTo(4, -6, 9, -1); g.quadraticCurveTo(10, 8, 4, 13); g.lineTo(-4, 13); g.quadraticCurveTo(-10, 8, -9, -1); g.quadraticCurveTo(-4, -6, -6, -11); g.closePath();
      g.fillStyle = '#c2713a'; g.fill(); g.strokeStyle = '#7c3f12'; g.lineWidth = 1.2; g.stroke();
      for (let i = -2; i <= 2; i++) poly(g, [i * 2.8 - 1.4, -11, i * 2.8, -15, i * 2.8 + 1.4, -11], '#c2713a', '#7c3f12', .8);
      g.beginPath(); for (let x = -8; x <= 8; x += 2) g.lineTo(x, -1 + ((x / 2) % 2 ? 1.4 : -1.4)); g.strokeStyle = '#7c3f12'; g.lineWidth = 1; g.stroke();
      line(g, [-8.5, 5, 8.5, 5], '#7c3f12', 1); line(g, [-6, -7.5, 6, -7.5], '#7c3f12', .9);
    },
    armor(g) {
      g.beginPath(); g.moveTo(-9, -17); g.quadraticCurveTo(0, -7, 9, -17); g.strokeStyle = '#fbbf24'; g.lineWidth = 2; g.lineCap = 'round'; g.stroke();
      g.beginPath(); g.arc(0, -6, 7, PI, TAU); g.closePath(); g.fillStyle = '#374151'; g.fill(); g.strokeStyle = '#fbbf24'; g.lineWidth = 1; g.stroke();
      poly(g, [-9, -6, 9, -6, 11, -2, -11, -2], '#dc2626', '#fbbf24', .7); g.fillStyle = '#111827'; g.fillRect(-4, -5.5, 8, 4.5);
      g.fillStyle = '#b91c1c'; rr(g, -7.5, 0, 15, 9, 2); g.fill(); for (let y = 2.5; y < 9; y += 2.4) line(g, [-7, y, 7, y], '#fbbf24', .8);
      for (let i = -1; i <= 1; i++) { g.fillStyle = '#7f1d1d'; g.fillRect(i * 5.2 - 2.2, 10, 4.4, 5); g.strokeStyle = '#fbbf24'; g.lineWidth = .6; g.strokeRect(i * 5.2 - 2.2, 10, 4.4, 5); }
    },
    tools(g) {
      line(g, [-11, 11, 1, -3], '#a16207', 3); g.save(); g.translate(3, -6); g.rotate(-.86); g.fillStyle = '#854d0e'; rr(g, -6, -4, 12, 8, 1.5); g.fill(); g.strokeStyle = '#451a03'; g.lineWidth = .8; g.stroke(); g.restore();
      line(g, [5, 13, 9, 5], '#a16207', 2.6); g.beginPath(); g.arc(5, 1, 6.5, -.1 * PI, 1.05 * PI, true); g.strokeStyle = '#64748b'; g.lineWidth = 2.2; g.lineCap = 'round'; g.stroke();
    },
    paint(g) {
      g.fillStyle = '#b45309'; rr(g, -14, -11, 28, 22, 2); g.fill(); g.strokeStyle = '#fcd34d'; g.lineWidth = 1; g.stroke();
      g.fillStyle = '#bae6fd'; g.fillRect(-11, -8, 22, 16); circ(g, 6, -3.5, 2.6, '#f97316'); poly(g, [-11, 8, -4, -3, 2, 8], '#16a34a'); poly(g, [-2, 8, 5, 0, 11, 8], '#15803d'); g.fillStyle = '#38bdf8'; g.fillRect(-11, 6, 22, 2);
    },
    meteor(g, t) {
      const fl = RM ? .7 : .55 + Math.sin(t * 5) * .2; const gr = g.createRadialGradient(4, -4, 2, 4, -4, 17); gr.addColorStop(0, `rgba(251,146,60,${fl})`); gr.addColorStop(1, 'rgba(251,146,60,0)'); g.fillStyle = gr; g.fillRect(-17, -17, 34, 34);
      line(g, [8, -9, 15, -16], '#fdba74', 1.6); line(g, [11, -4, 16, -9], '#fdba74', 1.2); line(g, [3, -11, 8, -16], '#fdba74', 1.2);
      poly(g, [-10, 2, -7, -6, 0, -9, 7, -6, 10, 1, 7, 9, -1, 11, -8, 8], '#57534e', '#a8a29e', 1); circ(g, -3, -2, 2.2, '#292524'); circ(g, 4, 3, 1.7, '#292524'); circ(g, -2, 6, 1.2, '#292524'); circ(g, 4, -4, 1, '#292524');
    },
    space(g, t) {
      const S = [[-13, -12], [11, -13], [-12, 9], [13, 8], [-4, -15], [3, 13], [-15, -2]]; S.forEach((p, i) => { g.globalAlpha = RM ? .8 : .45 + .5 * Math.abs(Math.sin(t * 2 + i * 1.7)); circ(g, p[0], p[1], .9, '#fff'); }); g.globalAlpha = 1;
      g.save(); g.rotate(-.35); g.beginPath(); g.ellipse(0, 0, 14, 4, 0, PI, TAU); g.strokeStyle = '#fde68a'; g.lineWidth = 1.8; g.stroke(); g.restore();
      const gr = g.createRadialGradient(-3, -3, 1, 0, 0, 8); gr.addColorStop(0, '#fcd34d'); gr.addColorStop(1, '#d97706'); circ(g, 0, 0, 7.5, gr); line(g, [-6.5, -1.5, 6.5, -3.5], 'rgba(146,64,14,.45)', 1.2); line(g, [-6, 3, 6.5, 1], 'rgba(146,64,14,.35)', 1);
      g.save(); g.rotate(-.35); g.beginPath(); g.ellipse(0, 0, 14, 4, 0, 0, PI); g.strokeStyle = '#fde68a'; g.lineWidth = 1.8; g.stroke(); g.restore();
      const a = RM ? .8 : t * .9; circ(g, Math.cos(a) * 13, Math.sin(a) * 11, 1.8, '#e5e7eb');
    },
    train(g, t) {
      line(g, [-15, 12, 15, 12], '#64748b', 1.6);
      if (!RM) for (let i = 0; i < 3; i++) { const p = (t * .6 + i / 3) % 1; g.globalAlpha = (1 - p) * .8; circ(g, -7 - p * 4, -10 - p * 8, 1.6 + p * 2.4, '#94a3b8'); } else circ(g, -8, -13, 2.4, '#94a3b8'); g.globalAlpha = 1;
      g.fillStyle = '#1f2937'; rr(g, -12, -3, 17, 10, 3); g.fill(); g.fillRect(-9, -9, 4, 7); g.fillStyle = '#7f1d1d'; rr(g, 4, -10, 9, 17, 1.5); g.fill(); g.fillStyle = '#bae6fd'; g.fillRect(6, -7.5, 5, 4.5);
      poly(g, [-12, 7, -16, 10.5, -12, 10.5], '#b91c1c');
      [-8, -1.5, 8].forEach((x, i) => { const r = i === 2 ? 3.4 : 2.9; circ(g, x, 9, r, '#475569', '#0f172a', 1); const a = RM ? .5 : t * 3; line(g, [x - Math.cos(a) * r, 9 - Math.sin(a) * r, x + Math.cos(a) * r, 9 + Math.sin(a) * r], '#cbd5e1', .8); });
      line(g, [-8, 9, 8, 9], '#f59e0b', 1.2);
    },
    hands(g, t) {
      g.fillStyle = '#a16207'; rr(g, -14, 3, 28, 4, 1.5); g.fill(); g.fillRect(-12, 7, 2.5, 7); g.fillRect(9.5, 7, 2.5, 7);
      g.fillStyle = '#ef4444'; g.fillRect(-12, -3, 6, 6); g.fillStyle = '#3b82f6'; g.fillRect(-6, -3, 6, 6); g.fillStyle = '#22c55e'; g.fillRect(-9, -9, 6, 6);
      circ(g, 6, -4, 4.6, 'rgba(186,230,253,.8)', '#0f172a', 1.6); line(g, [9.3, -.7, 13, 3], '#0f172a', 2.2);
      const b = RM ? 0 : Math.abs(Math.sin(t * 3)) * 3; star(g, 6, -13 - b, 3.2, '#f97316');
    },
    rest(g) {
      g.fillStyle = '#854d0e'; g.fillRect(-10, 6, 2.2, 7); g.fillRect(7.8, 6, 2.2, 7); g.fillStyle = '#b45309'; rr(g, -12, 2, 24, 4.5, 1.5); g.fill(); rr(g, -12, -6, 24, 4.5, 1.5); g.fill(); g.fillStyle = '#854d0e'; g.fillRect(-10, -2, 2, 4.5); g.fillRect(8, -2, 2, 4.5);
      circ(g, 12, -12, 3.2, '#16a34a'); circ(g, 8.5, -13.5, 2.6, '#22c55e'); circ(g, 14, -15, 2.2, '#22c55e'); poly(g, [9, -10, 15, -10, 14, -6.5, 10, -6.5], '#9a3412');
      g.fillStyle = '#0f766e'; g.font = '700 7px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('休', -10, -12);
    },
    shop(g) {
      for (let i = 0; i < 6; i++) { g.fillStyle = i % 2 ? '#fff' : '#ef4444'; g.fillRect(-15 + i * 5, -15, 5, 7); g.beginPath(); g.arc(-12.5 + i * 5, -8, 2.5, 0, PI); g.fill(); }
      g.fillStyle = '#fdba74'; rr(g, -13, 3, 26, 10, 2); g.fill(); g.strokeStyle = '#c2410c'; g.lineWidth = .8; g.stroke();
      g.fillStyle = '#ec4899'; g.fillRect(-9, -2, 7, 8); g.beginPath(); g.arc(-5.5, -2, 2.2, PI, TAU); g.strokeStyle = '#9d174d'; g.lineWidth = 1; g.stroke();
      g.fillStyle = '#3b82f6'; g.fillRect(1, 0, 5, 6); g.fillStyle = '#facc15'; g.fillRect(7, -1, 4, 7); circ(g, 9, -3, 1.6, '#f59e0b');
    },
    wc(g) {
      line(g, [0, -12, 0, 12], '#94a3b8', 1);
      circ(g, -7, -8, 3, '#2563eb'); g.fillStyle = '#2563eb'; rr(g, -10, -4, 6, 10, 1.5); g.fill(); g.fillRect(-9.6, 6, 2.2, 6); g.fillRect(-6.6, 6, 2.2, 6);
      circ(g, 7, -8, 3, '#e11d48'); poly(g, [7, -4.5, 12, 7, 2, 7], '#e11d48'); g.fillStyle = '#e11d48'; g.fillRect(4.6, 7, 2, 5); g.fillRect(7.4, 7, 2, 5);
    },
  };
  function drawItem(g, id, cx, cy, cs, t, ok) {
    const T = TY[id], s = cs / 40; g.save(); g.translate(cx, cy); g.scale(s, s);
    g.fillStyle = 'rgba(60,40,20,.22)'; rr(g, -17, -15, 34, 34, 5); g.fill(); g.fillStyle = T.bg; rr(g, -17.5, -18, 35, 35, 5); g.fill(); g.strokeStyle = T.ex ? '#b08a4a' : 'rgba(0,0,0,.22)'; g.lineWidth = T.ex ? 1.6 : 1; g.stroke();
    ICON[id](g, t);
    if (!ok) { circ(g, 13, -13, 6, '#dc2626', '#fff', 1.2); g.fillStyle = '#fff'; g.font = '900 9px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('!', 13, -12.6); }
    g.restore();
  }
  function heatCol(h) { if (h <= 1.2) return null; const a = clamp((h - 1.2) / (K.CAP_MAX - 1.2), 0, 1); return h > K.CAP_OK ? `rgba(239,68,68,${.3 + a * .45})` : `rgba(250,204,21,${.2 + a * .5})`; }
  const HUD = 32;
  function clock() { const m = Math.round(K.OPEN_H * 60 + (D ? Math.min(D.t, K.DAY) : 0)); return Math.floor(m / 60) + ':' + String(m % 60).padStart(2, '0'); }
  function drawMain(dt) {
    const c = $('hkCv'), w0 = c.clientWidth || 600, cs = w0 / COLS, [W, Hh, g] = fit(c, HUD + cs * ROWS + cs * .42), t = TT;
    g.clearRect(0, 0, W, Hh); g.fillStyle = '#8a6d46'; g.fillRect(0, 0, W, Hh);
    g.save(); g.translate(0, HUD);
    g.fillStyle = '#f6f1e7'; g.fillRect(3, 3, W - 6, cs * ROWS - 3);
    for (let c2 = 0; c2 < NC; c2++) { const x = (c2 % COLS) * cs, y = ((c2 / COLS) | 0) * cs; if (((c2 % COLS) + ((c2 / COLS) | 0)) % 2) { g.fillStyle = 'rgba(180,150,100,.09)'; g.fillRect(x, y, cs, cs); } }
    for (let c2 = 0; c2 < NC; c2++) {
      const x = (c2 % COLS) * cs, y = ((c2 / COLS) | 0) * cs, ty = st.g[c2];
      if (ty === 'path') {
        g.fillStyle = A.reach[c2] >= 0 ? '#ead9b5' : '#d6d3d1'; g.fillRect(x + .5, y + .5, cs - 1, cs - 1);
        g.strokeStyle = 'rgba(146,104,48,.28)'; g.lineWidth = 1; g.strokeRect(x + 2.5, y + 2.5, cs - 5, cs - 5);
        const hc = heatCol(heat[c2]); if (hc) { g.fillStyle = hc; g.fillRect(x + .5, y + .5, cs - 1, cs - 1); }
      } else if (!ty) { g.strokeStyle = 'rgba(120,90,50,.16)'; g.lineWidth = 1; g.setLineDash([2, 3]); g.strokeRect(x + 1.5, y + 1.5, cs - 3, cs - 3); g.setLineDash([]); }
    }
    // 入口
    const ex = (ENT % COLS) * cs, ey = ((ENT / COLS) | 0) * cs;
    g.fillStyle = '#b91c1c'; g.fillRect(ex + cs * .12, ey + cs * .1, cs * .76, cs * .8); g.fillStyle = 'rgba(255,255,255,.25)'; for (let i = 0; i < 3; i++) g.fillRect(ex + cs * .12, ey + cs * (.2 + i * .26), cs * .76, 1.2);
    g.fillStyle = '#5b4526'; g.fillRect(ex + cs * .04, ey + cs - 2, cs * .92, cs * .42 + 2); g.fillStyle = '#fde68a'; g.fillRect(ex + cs * .12, ey + cs + 1, cs * .36, cs * .34); g.fillRect(ex + cs * .52, ey + cs + 1, cs * .36, cs * .34);
    g.fillStyle = '#fff'; g.font = `800 ${Math.max(9, cs * .24)}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('入口', ex + cs / 2, ey + cs * .5);
    for (let c2 = 0; c2 < NC; c2++) { const ty = st.g[c2]; if (ty && ty !== 'path') drawItem(g, ty, (c2 % COLS + .5) * cs, (((c2 / COLS) | 0) + .5) * cs, cs, t + c2, !!A.ok[c2]); }
    if (hover >= 0 && hover !== ENT) { const x = (hover % COLS) * cs, y = ((hover / COLS) | 0) * cs; g.strokeStyle = '#b45309'; g.lineWidth = 2; g.strokeRect(x + 1, y + 1, cs - 2, cs - 2); }
    // 来館者
    if (D) {
      const fr = st.play ? clamp(acc, 0, 1) : 1, vs = D.vs.slice().sort((a, b) => (a.c - b.c) || (a.oy - b.oy));
      for (const v of vs) {
        let px, py; const inF = v.in >= 0;
        if (inF) { px = (v.in % COLS + .5 + v.ox * .6) * cs; py = (((v.in / COLS) | 0) + .62 + v.oy * .3) * cs; }
        else { const ax = v.p % COLS, ay = (v.p / COLS) | 0, bx = v.c % COLS, by = (v.c / COLS) | 0, f2 = v.mv ? fr : 1; px = (lerp(ax, bx, f2) + .5 + v.ox) * cs; py = (lerp(ay, by, f2) + .5 + v.oy) * cs;
          if (v.busy && v.face >= 0) { px += ((v.face % COLS) - bx) * cs * .13; py += (((v.face / COLS) | 0) - by) * cs * .13; } }
        const s = cs * (v.kid ? .1 : .13), bob = (v.mv && !RM) ? Math.abs(Math.sin(t * 9 + v.id)) * s * .35 : 0;
        ell(g, px, py + s * 1.25, s * .8, s * .3, 0, 'rgba(0,0,0,.18)');
        ell(g, px, py + s * .35 - bob, s * .82, s * 1.02, 0, `hsl(${v.hue},62%,${inF ? 62 : 48}%)`); circ(g, px, py - s * .95 - bob, s * .62, '#fde2c4', 'rgba(0,0,0,.25)', .6);
        if (v.busy === 1) { g.fillStyle = '#f59e0b'; g.font = `900 ${s * 1.5}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('!', px + s * 1.1, py - s * 1.6); }
        else if (v.busy === 2 || v.wait > 1) { circ(g, px + s * 1.05, py - s * 1.5, s * .32, '#38bdf8'); circ(g, px + s * 1.5, py - s * .9, s * .24, '#38bdf8'); }
        else if (v.st <= 4 && !inF) { g.fillStyle = '#6366f1'; g.font = `800 ${s * 1.3}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('…', px + s * 1.2, py - s * 1.6); }
      }
    }
    for (const f of fx) { const x = (f.c % COLS + .5 + f.ox) * cs, y = (((f.c / COLS) | 0) + .3 - (1 - f.life) * .8) * cs; g.globalAlpha = clamp(f.life * 1.4, 0, 1); g.fillStyle = f.col; g.font = `900 ${cs * .34}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(f.ch, x, y); }
    g.globalAlpha = 1;
    if (!D) { g.fillStyle = 'rgba(30,27,75,.16)'; g.fillRect(3, 3, W - 6, cs * ROWS - 3); }
    g.restore();
    // 上の帯
    g.fillStyle = '#3b2a1a'; g.fillRect(0, 0, W, HUD); g.fillStyle = '#fde68a'; const nar = W < 300; g.font = `800 ${nar ? 10 : W < 420 ? 12 : 14}px ${FONT}`; g.textBaseline = 'middle'; g.textAlign = 'left';
    const dn = st.dayNo + 1; g.fillText(`${dn}日目（${WD[st.dayNo % 7]}）`, nar ? 6 : 10, HUD / 2 + 1);
    g.textAlign = 'center'; g.fillStyle = '#fff'; g.fillText(D ? (nar ? clock() : `🕘 ${clock()}  ${D.t < K.DAY ? '開館中' : 'まもなく閉館'}`) : '開館前', W / 2 + (nar ? 8 : 0), HUD / 2 + 1);
    g.textAlign = 'right'; g.fillStyle = '#fde68a'; g.fillText(D ? `${nar ? '' : '館内 '}${D.vs.length}人` : (nar ? '0人' : '館内 0人'), W - (nar ? 6 : 10), HUD / 2 + 1);
  }
  const PARTS = [['V', '種類の多さ', 'V_MAX', '#f59e0b'], ['M', '目玉展示', 'M_MAX', '#ef4444'], ['F', '動線', 'F_MAX', '#10b981'], ['C', '混雑の少なさ', 'C_MAX', '#3b82f6'], ['R', '休けい所など', null, '#8b5cf6'], ['P', '料金', 'P_MAX', '#ec4899']];
  const pmax = p => p[2] ? K[p[2]] : K.R_REST + K.R_WC + K.R_SHOP;
  function drawMeter(dt) {
    const [W, Hh, g] = fit($('hkMeter')), sc = score(curS()), tall = W < 520, k = RM ? 1 : clamp(dt * 5, 0, 1);
    if (sc.total > disp.pop + .4 && !RM) disp.spark = 1; disp.pop = lerp(disp.pop, sc.total, k); PARTS.forEach((p, i) => { disp.parts[i] = lerp(disp.parts[i], sc[p[0]], k); }); disp.spark = Math.max(0, disp.spark - dt * .8);
    g.clearRect(0, 0, W, Hh); g.fillStyle = '#fffbeb'; g.fillRect(0, 0, W, Hh);
    const gw = tall ? W : W * .44, gh = tall ? Hh * .5 : Hh, cx = gw / 2, R = Math.min(gw * .4, gh * .62), cy = gh * .5 + R * .52;
    [[0, 40, '#fca5a5'], [40, 70, '#fde68a'], [70, 100, '#86efac']].forEach(([a, b, col]) => { g.beginPath(); g.arc(cx, cy, R, PI + PI * a / 100, PI + PI * b / 100); g.strokeStyle = col; g.lineWidth = R * .2; g.lineCap = 'butt'; g.stroke(); });
    for (let i = 0; i <= 10; i++) { const a = PI + PI * i / 10; line(g, [cx + Math.cos(a) * R * .86, cy + Math.sin(a) * R * .86, cx + Math.cos(a) * R * .78, cy + Math.sin(a) * R * .78], '#78350f', i % 5 ? 1 : 2); }
    g.fillStyle = '#78350f'; g.font = `700 ${Math.max(9, R * .1)}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; [0, 50, 100].forEach(v => { const a = PI + PI * v / 100; g.fillText(v, cx + Math.cos(a) * R * .66, cy + Math.sin(a) * R * .66); });
    const na = PI + PI * clamp(disp.pop, 0, 100) / 100; line(g, [cx - Math.cos(na) * R * .08, cy - Math.sin(na) * R * .08, cx + Math.cos(na) * R * .84, cy + Math.sin(na) * R * .84], '#b91c1c', Math.max(2.5, R * .035)); circ(g, cx, cy, R * .08, '#3b2a1a');
    if (disp.spark > 0) for (let i = 0; i < 6; i++) { const a = na + (i - 2.5) * .22, rr2 = R * (1.02 + (1 - disp.spark) * .25); g.globalAlpha = disp.spark; star(g, cx + Math.cos(a) * rr2, cy + Math.sin(a) * rr2, R * .05, '#f59e0b'); } g.globalAlpha = 1;
    const sy = cy + R * .26, sr = Math.min(R * .13, gw * .05), st5 = disp.pop / 20;
    for (let i = 0; i < 5; i++) { const x = cx + (i - 2) * sr * 2.3; star(g, x, sy, sr, '#e5e7eb'); const f = clamp(st5 - i, 0, 1); if (f > 0) { g.save(); g.beginPath(); g.rect(x - sr, sy - sr, sr * 2 * f, sr * 2); g.clip(); star(g, x, sy, sr, '#f59e0b'); g.restore(); } }
    g.fillStyle = '#78350f'; g.font = `900 ${R * .3}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(Math.round(disp.pop) + '点', cx, cy - R * .3);
    g.font = `700 ${Math.max(10, R * .11)}px ${FONT}`; g.fillText('人気度', cx, cy - R * .54);
    const bx = tall ? 14 : gw + 6, bw = (tall ? W : W - gw) - 28, by0 = tall ? gh + 4 : Hh * .08, bh = ((tall ? Hh - gh : Hh * .86) - 6) / 6, fs = clamp(bh * .36, 10, 13.5);
    PARTS.forEach((p, i) => {
      const y = by0 + i * bh, mx = pmax(p), v = disp.parts[i]; g.fillStyle = '#44403c'; g.font = `800 ${fs}px ${FONT}`; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(p[1], bx, y + bh * .28);
      g.textAlign = 'right'; g.fillText(`${v.toFixed(1)} / ${mx}`, bx + bw, y + bh * .28);
      g.fillStyle = '#f1f5f9'; rr(g, bx, y + bh * .52, bw, bh * .3, bh * .15); g.fill(); const fw = bw * clamp(v / mx, 0, 1); if (fw > 1) { g.fillStyle = p[3]; rr(g, bx, y + bh * .52, Math.max(fw, bh * .3), bh * .3, bh * .15); g.fill(); }
    });
  }
  function drawHist() {
    const [W, Hh, g] = fit($('hkHist')), h = st.hist.slice(-30); g.clearRect(0, 0, W, Hh); g.fillStyle = '#fff'; g.fillRect(0, 0, W, Hh);
    if (!h.length) { g.fillStyle = '#64748b'; g.font = `700 13px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('開館すると、ここに毎日の記録が出ます', W / 2, Hh / 2); return; }
    const L = 36, Rr = 34, T = 22, B = 22, pw = W - L - Rr, ph = Hh - T - B, mx = Math.max(50, ...h.map(d => d.n)), nice = Math.ceil(mx / 50) * 50, bw = pw / Math.max(h.length, 10);
    g.strokeStyle = '#e2e8f0'; g.lineWidth = 1; g.font = `700 10px ${FONT}`; g.textBaseline = 'middle';
    for (let i = 0; i <= 4; i++) { const y = T + ph * (1 - i / 4); g.beginPath(); g.moveTo(L, y); g.lineTo(L + pw, y); g.stroke(); g.fillStyle = '#b45309'; g.textAlign = 'right'; g.fillText(Math.round(nice * i / 4), L - 4, y); g.fillStyle = '#1d4ed8'; g.textAlign = 'left'; g.fillText(25 * i, L + pw + 4, y); }
    h.forEach((d, i) => { const x = L + i * bw, bh2 = ph * d.n / nice; g.fillStyle = ((d.d - 1) % 7 >= 5) ? '#f59e0b' : '#fcd34d'; g.fillRect(x + bw * .15, T + ph - bh2, bw * .7, bh2); });
    g.beginPath(); h.forEach((d, i) => { const x = L + (i + .5) * bw, y = T + ph * (1 - d.pop / 100); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.strokeStyle = '#1d4ed8'; g.lineWidth = 2; g.lineJoin = 'round'; g.stroke();
    h.forEach((d, i) => { circ(g, L + (i + .5) * bw, T + ph * (1 - d.pop / 100), 2.4, '#1d4ed8'); });
    g.fillStyle = '#44403c'; g.textAlign = 'center'; g.textBaseline = 'top'; const stp = Math.ceil(h.length / 8); h.forEach((d, i) => { if (i % stp === 0 || i === h.length - 1) g.fillText(d.d + '日', L + (i + .5) * bw, T + ph + 5); });
    g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillStyle = '#b45309'; g.fillText('■ 来館者数（人）こい色は土日', L, 10); g.textAlign = 'right'; g.fillStyle = '#1d4ed8'; g.fillText('● 人気度（点）', W - 6, 10);
  }

  // ---------- 文字の表示 ----------
  const fmtMan = v => (Math.round(v * 10) / 10).toLocaleString('ja-JP', { maximumFractionDigits: 1 }) + '万円';
  const starTxt = p => { const n = clamp(Math.round(p / 20), 0, 5); return '★'.repeat(n) + '☆'.repeat(5 - n); };
  function crowdNow() { if (!D || !D.vs.length) return null; let n = 0, m = 0; for (const v of D.vs) { if (v.in >= 0) continue; m++; if (occ[v.c] > K.CAP_OK) n++; } return m ? 100 * n / m : 0; }
  const crowdLab = p => p < 8 ? 'すいている' : p < 22 ? 'ふつう' : p < 40 ? '混んでいる' : '大こんざつ';
  function rankRows() {
    const m = {}; Object.keys(st.tot).forEach(k => { if (TY[k]) m[k] = { v: st.tot[k].v, g: st.tot[k].g }; }); if (D) Object.keys(D.per).forEach(k => { const o = m[k] || (m[k] = { v: 0, g: 0 }); o.v += D.per[k].v; o.g += D.per[k].g; });
    return Object.keys(m).filter(k => m[k].v > 0).map(k => ({ id: k, n: TY[k].n, e: TY[k].e, v: m[k].v, good: Math.round(100 * m[k].g / m[k].v) })).sort((a, b) => b.v - a.v);
  }
  function advice(sc) {
    if (!A.nEx) return '展示がまだありません。パレットから展示をえらんで置きましょう。';
    if (!A.types.length) return '展示に通路がつながっていません。展示のとなりに通路を置いて、入口までつなげましょう。';
    if (A.nUn) return `通路がつながっていない展示が${A.nUn}こあります（赤い「！」）。となりに通路を置きましょう。`;
    const lack = PARTS.map(p => ({ p, r: sc[p[0]] / pmax(p) })).sort((a, b) => a.r - b.r)[0];
    const tip = { V: '展示の種類をふやすと、点が上がります。', M: '目玉になる展示（恐竜の骨格・体験コーナー・宇宙など）を置くと、点が上がります。', F: '見たい展示を回りきれていません。休けい所を置くか、展示を入口の近くにまとめましょう。',
      C: '通路が混んでいます。通路を2列にする、人気の展示をはなす、同じ種類をもう1つ置く、などをためしましょう。', R: !A.has.rest ? '休けい所がありません。つかれた人が帰ってしまいます。' : !A.has.wc ? 'トイレを置くと、点が上がります。' : !A.has.shop ? '売店を置くと、点と収入がふえます。' : '休けい所が遠いようです。まん中あたりにも置いてみましょう。',
      P: '入館料が、今の展示にくらべて高いようです。下げるか、展示をふやしましょう。' }[lack.p[0]];
    return `いちばんのばせるのは「${lack.p[1]}」。${tip}`;
  }
  function renderDom() {
    const S = curS(), sc = score(S), ld = st.lastDay, cn = crowdNow(), liveN = D ? D.S.n + D.vs.length : null;
    const key = [sc.total.toFixed(1), st.money, st.dayNo, st.fee, D ? D.S.n : -1, D ? D.vs.length : -1, cn == null ? -1 : Math.round(cn), st.tool, st.play, st.speed, st.snd, A.nUn, A.types.length].join('|');
    if (key === domKey) return; domKey = key;
    $('sPop').textContent = starTxt(sc.total); $('sPopS').textContent = `${sc.total.toFixed(1)}点（100点満点）`;
    $('sVis').textContent = D ? `${liveN}人` : ld ? `${ld.n}人` : '―'; $('sVisS').textContent = D ? `今日これまで（予想 ${D.N}人）` : ld ? `${ld.d}日目の合計` : '開館すると出ます';
    const satV = (D && D.S.n) ? D.S.sat / D.S.n : ld ? ld.sat : null; $('sSat').textContent = satV == null ? '―' : `${satV.toFixed(0)}%`; $('sSatS').textContent = satV == null ? '帰る人の気持ち' : satV >= 75 ? 'とても満足' : satV >= 60 ? 'まあ満足' : satV >= 45 ? 'ふつう' : 'ざんねん…';
    const cv = cn != null ? cn : ld ? ld.crowd : null; $('sCrowd').textContent = cv == null ? '―' : crowdLab(cv); $('sCrowdS').textContent = cv == null ? '混んだ所にいる人の割合' : `${cn != null ? '今、混んだマスにいる人' : '混んだ時間の割合'} ${cv.toFixed(0)}%`;
    $('mMoney').textContent = fmtMan(st.money); $('mMoney').style.color = st.money < 0 ? '#dc2626' : '';
    $('mIn').textContent = ld ? fmtMan(ld.inc) : '―'; $('mInS').textContent = ld ? `入館料＋売店（${ld.shop}人）` : '入館料＋売店';
    $('mOut').textContent = ld ? fmtMan(ld.exp) : fmtMan(K.BASE_RUN + A.up); $('mOutS').textContent = `運営費${K.BASE_RUN}万＋維持費${(Math.round(A.up * 100) / 100)}万`;
    const net = ld ? ld.inc - ld.exp : null; $('mNet').textContent = net == null ? '―' : (net >= 0 ? '＋' : '−') + fmtMan(Math.abs(net)); $('mNet').style.color = net != null && net < 0 ? '#dc2626' : ''; $('mNetS').textContent = net == null ? '収入−支出' : net >= 0 ? '黒字' : '赤字';
    $('hkFeeV').textContent = st.fee === 0 ? '無料' : st.fee.toLocaleString('ja-JP') + '円';
    $('hkFeeS').textContent = A.types.length ? `今の展示だと、ちょうどいい料金のめやすは ${Math.round(A.fair).toLocaleString('ja-JP')}円。なっとく度 ${(priceOK() * 100).toFixed(0)}%（設定・めやす）` : '展示を置くと、ちょうどいい料金のめやすが出ます。';
    $('hkPlay').textContent = st.play ? '⏸ 止める' : (D ? '▶ つづきを見る' : '▶ 開館する');
    $('hkSnd').textContent = st.snd ? '🔊 音：オン' : '🔇 音：オフ'; $('hkSnd').setAttribute('aria-pressed', st.snd ? 'true' : 'false');
    document.querySelectorAll('#hkTools button').forEach(b => { const on = b.dataset.v === st.tool; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    document.querySelectorAll('#hkSpeed button').forEach(b => b.classList.toggle('on', +b.dataset.v === st.speed));
    const T = TY[st.tool]; $('hkToolInfo').innerHTML = st.tool === 'erase' ? '<b>🧹 けす</b>：タップした所のものを消します（費用の半分がもどります）。' : `<b>${T.e} ${T.n}</b>：置く費用 ${T.cost}万円・1日の維持費 ${T.up}万円${T.ex ? `・人気の点 ${T.a}点（${T.cat}）` : T.id === 'path' ? '・来館者が歩く所' : T.id === 'rest' ? '・つかれた人が休める' : T.id === 'shop' ? `・帰りに買い物（1人${K.SHOP_YEN}円）` : '・行きたい人が使える'}`;
    if (TT - msgT > 6 || !$('hkNote').textContent) $('hkNote').textContent = advice(sc);
    $('hkBreak').innerHTML = '<table><thead><tr><th>項目</th><th>点</th><th>満点</th></tr></thead><tbody>' + PARTS.map(p => `<tr><td>${p[1]}</td><td>${sc[p[0]].toFixed(1)}</td><td>${pmax(p)}</td></tr>`).join('') + `<tr><td><b>合計（人気度）</b></td><td><b>${sc.total.toFixed(1)}</b></td><td>100</td></tr></tbody></table>`;
    const rk = rankRows(); $('hkRank').innerHTML = rk.length ? '<ol class="hk-rank">' + rk.map((r, i) => `<li><i>${i + 1}位</i><span><b>${r.e} ${r.n}</b><em>${r.v.toLocaleString('ja-JP')}人が見た・ゆっくり見られた ${r.good}%</em></span><span class="bar"><u style="width:${Math.max(3, 100 * r.v / rk[0].v).toFixed(1)}%"></u></span></li>`).join('') + '</ol>' : '<div class="hk-empty">開館すると、展示ごとの人気ランキングが出ます。</div>';
    const tv = st.hist.reduce((a, b) => a + b.n, 0); $('hkEnd').innerHTML = st.hist.length ? `<b>${st.dayNo}日間</b>で、のべ <b>${tv.toLocaleString('ja-JP')}人</b> が来館しました。今の人気度は <b>${starTxt(sc.total)} ${sc.total.toFixed(1)}点</b>、展示は <b>${A.types.length}種類</b>、予算は <b>${fmtMan(st.money)}</b> です。${advice(sc)}` : `まだ開館していません。「▶ 開館する」をおすと、来館者がやって来ます。${advice(sc)}`;
    drawHist();
  }

  // ---------- 動かす ----------
  let last = 0;
  function loop(ts) {
    const dt = Math.min(.1, (ts - last) / 1000 || .016); last = ts; TT += dt;
    if (st.play) {
      if (!D) startDay(); acc += dt * st.speed; let n = 0;
      while (acc >= 1 && n++ < 240) { acc -= 1; if (!D) startDay(); const d0 = st.dayNo; tick(true); if (st.dayNo !== d0) { const r = st.lastDay; say(`${r.d}日目がおわりました：来館者 ${r.n}人・人気度 ${r.pop}点・満足度 ${r.sat.toFixed(0)}%・収支 ${(r.inc - r.exp) >= 0 ? '＋' : '−'}${fmtMan(Math.abs(r.inc - r.exp))}`); beep(880, .12); } }
      if (acc > 1) acc = 1; if (!D) startDay();
    }
    const hk = RM ? 1 : clamp(dt * 4, 0, 1); for (let c = 0; c < NC; c++) heat[c] = lerp(heat[c], D ? occ[c] : 0, hk);
    for (const f of fx) f.life -= dt * 1.1; fx = fx.filter(f => f.life > 0);
    drawMain(dt); drawMeter(dt); renderDom();
    requestAnimationFrame(loop);
  }

  // ---------- そうさ ----------
  const tb = $('hkTools'), mk = (v, label, cost) => `<button type="button" data-v="${v}" aria-pressed="false">${label}${cost != null ? `<small>${cost}万</small>` : ''}</button>`;
  tb.innerHTML = '<span class="hk-lab">通路・しせつ</span>' + FAC.map(f => mk(f.id, `${f.e} ${f.n}`, f.cost)).join('') + mk('erase', '🧹 けす') + '<span class="hk-lab">展示（14種類）</span>' + EX.map(e => mk(e.id, `${e.e} ${e.n}`, e.cost)).join('');
  tb.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.tool = b.dataset.v; domKey = ''; msgT = -99; });
  $('hkSpeed').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.speed = +b.dataset.v; domKey = ''; });
  const cellAt = e => { const c = $('hkCv'), r = c.getBoundingClientRect(), cs = r.width / COLS, x = Math.floor((e.clientX - r.left) / cs), y = Math.floor((e.clientY - r.top - HUD) / cs); return (x < 0 || x >= COLS || y < 0 || y >= ROWS) ? -1 : y * COLS + x; };
  let drag = false, dragSeen = -1;
  $('hkCv').addEventListener('click', e => { if (dragSeen >= 0) { dragSeen = -1; return; } const c = cellAt(e); if (c >= 0) placeAt(c, st.tool); });
  $('hkCv').addEventListener('pointerdown', e => { if (e.pointerType === 'mouse' && e.button === 0 && (st.tool === 'path' || st.tool === 'erase')) { drag = true; dragSeen = -1; } });
  $('hkCv').addEventListener('pointermove', e => { if (e.pointerType !== 'mouse') return; const c = cellAt(e); hover = c; if (drag && c >= 0 && c !== dragSeen) { if (dragSeen < 0) { const c0 = c; if (st.tool === 'erase' ? !!st.g[c0] : !st.g[c0]) placeAt(c0, st.tool); } else if (st.tool === 'erase' ? !!st.g[c] : !st.g[c]) placeAt(c, st.tool); dragSeen = c; } });
  window.addEventListener('pointerup', () => { drag = false; setTimeout(() => { dragSeen = -1; }, 0); });
  $('hkCv').addEventListener('pointerleave', () => { hover = -1; });
  $('hkFee').addEventListener('input', e => { st.fee = +e.target.value; domKey = ''; save(); });
  $('hkPlay').addEventListener('click', () => { st.play = !st.play; domKey = ''; beep(600, .06); });
  function skip(n) { st.play = false; let v = 0, r = null; for (let i = 0; i < n; i++) { r = runDay(); v += r.n; } say(n === 1 ? `${r.d}日目がおわりました：来館者 ${r.n}人・人気度 ${r.pop}点・満足度 ${r.sat.toFixed(0)}%` : `${n}日進めました：のべ ${v.toLocaleString('ja-JP')}人が来館。さいごの日は 来館者 ${r.n}人・人気度 ${r.pop}点・満足度 ${r.sat.toFixed(0)}%`); beep(880, .12); domKey = ''; }
  $('hkD1').addEventListener('click', () => skip(1)); $('hkD7').addEventListener('click', () => skip(7)); $('hkD30').addEventListener('click', () => skip(30));
  $('hkSnd').addEventListener('click', () => { st.snd = !st.snd; domKey = ''; beep(700, .08); });
  function twice(id, label, fn) { let armed = 0; $(id).addEventListener('click', () => { const b = $(id); if (Date.now() - armed < 3500) { armed = 0; b.textContent = label; fn(); } else { armed = Date.now(); b.textContent = 'もう一度おすと実行します'; setTimeout(() => { if (armed && Date.now() - armed >= 3400) { armed = 0; b.textContent = label; } }, 3500); } }); }
  twice('hkClear', '🧹 ぜんぶ消す（通路も）', () => { for (let c = 0; c < NC; c++) if (c !== ENT && st.g[c]) { st.money += TY[st.g[c]].cost * K.REFUND; st.g[c] = ''; } st.money = +st.money.toFixed(2); relayout(); save(); say('ぜんぶ消しました（費用の半分がもどりました）。入口から通路を置いていきましょう。'); });
  twice('hkRe', '↩ はじめから', () => { resetAll(false); $('hkFee').value = st.fee; say('はじめの博物館にもどしました。'); });
  window.addEventListener('resize', () => { dirty = true; domKey = ''; });

  // ---------- シェア ----------
  function shareText() { const sc = score(curS()), ld = st.lastDay; return `🏛 わたしの博物館：人気度${starTxt(sc.total)} ${sc.total.toFixed(0)}点${ld ? `・1日の来館者 ${ld.n}人・満足度 ${ld.sat.toFixed(0)}%` : ''}（展示${A.types.length}種類）。展示と通路をならべて、人気の博物館を作ろう！`; }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  if (!load()) st.g = startGrid();
  analyze(); $('hkFee').value = st.fee; st.play = !RM; disp.pop = score(curS()).total;
  requestAnimationFrame(loop);
  const brk = () => { const s = score(curS()); return { total: +s.total.toFixed(2), stars: +s.stars.toFixed(2), variety: +s.V.toFixed(2), star: +s.M.toFixed(2), flow: +s.F.toFixed(2), crowd: +s.C.toFixed(2), rest: +s.R.toFixed(2), price: +s.P.toFixed(2), rates: s.r }; };
  window.__t = {
    CFG,
    // place(x, y, type)：type は 'path' 'rest' 'shop' 'wc' か展示のid（'dino' など）。'erase' で消す。予算が足りないと false
    place(x, y, type) { const c = y * COLS + x; if (type !== 'erase' && st.g[c] === type) return true; return placeAt(c, type, true); },   // 画面のタップとちがい、同じものを重ねても消えない
    remove(x, y) { return placeAt(y * COLS + x, 'erase', true); },
    clear() { for (let c = 0; c < NC; c++) if (c !== ENT) st.g[c] = ''; relayout(); save(); return this.s; },
    // set({money, fee, seed, speed, play, tool, sound})
    set(o) { o = o || {}; if (o.money != null) st.money = +o.money; if (o.fee != null) { st.fee = clamp(+o.fee, 0, 2000); $('hkFee').value = st.fee; } if (o.seed != null) st.seed = o.seed | 0; if (o.speed != null) st.speed = +o.speed; if (o.play != null) st.play = !!o.play; if (o.tool && (TY[o.tool] || o.tool === 'erase')) st.tool = o.tool; if (o.sound != null) st.snd = !!o.sound; domKey = ''; save(); return this.s; },
    // run(days, {visitors})：早送り。visitors を入れると、1日の来館者数をその数に固定（くらべる実験用）
    run(days, o) { st.play = false; const out = []; for (let i = 0; i < Math.max(1, days | 0); i++) out.push(runDay(o && o.visitors != null ? o.visitors : null)); const r = out[out.length - 1], b = brk(); domKey = ''; return { popularity: b.total, stars: b.stars, visitors: r.n, satisfaction: r.sat, crowd: r.crowd, money: st.money, breakdown: b, days: out }; },
    score() { return brk(); },
    reset(keepGrid) { resetAll(!!keepGrid); $('hkFee').value = st.fee; return this.s; },
    get s() { return { day: st.dayNo + 1, money: st.money, fee: st.fee, fair: Math.round(A.fair), tool: st.tool, play: st.play, speed: st.speed, sound: st.snd, reducedMotion: RM, grid: st.g.slice(), cols: COLS, rows: ROWS, entrance: [ENT % COLS, (ENT / COLS) | 0],
      types: A.types.slice(), exhibits: A.nEx, unreachable: A.nUn, has: Object.assign({}, A.has), upkeep: +A.up.toFixed(2), inside: D ? D.vs.length : 0, clock: clock(), lastDay: st.lastDay, hist: st.hist.slice(), ranking: rankRows(), score: brk(), share: shareText() }; },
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
    <p class="lead">{esc(LEAD)}</p>
    <p class="hk-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  博物館 {M_N:,} + 類似 {R_N:,} = {ALL_N:,} / 学芸員 {CU_M:,}・{CU_R:,} / 1館あたり {U_M:,}人（1日 約{PER_DAY:.1f}人） / 合計めやす {oku(TOT_M)}・{oku(TOT_R)}")
