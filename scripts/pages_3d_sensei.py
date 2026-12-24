# -*- coding: utf-8 -*-
"""先生の道具（教員向け3D）のページの中身（gen_sims_3d_sensei.py が読む）2026-12-24
   数字の出典：文部科学省「学校施設の現状に関する資料」（普通教室の平均面積64㎡）、武蔵野市「普通教室の面積」（新JIS机・通路500mm）、
   文部科学省「令和6年度学校保健統計（確定値）」（平均身長・裸眼視力1.0未満の割合）、佐川賢・倉片憲治ほか（産総研, Synthesiology 6巻1号, 2013）表1（最小可読文字サイズの式）、
   日本学校保健会「学校における色覚に関する資料」（平成28年）（白と黄のチョークを主体に）。"""
from pages_3d_jugyou import rng
from pages_3d_jugyou_e import BTN, GRID

SENSEI = "先生の道具"
P = '<div class="field"><label>%s</label><div class="pick-row" id="%s"></div></div>'
SPOT = '<div class="field"><label>座る席（3Dの机をタップしても選べます）</label><div class="pick-row" id="spot"><button type="button" data-k="fw">前・窓側</button><button type="button" data-k="mid">まん中</button><button type="button" data-k="bw">後ろ・窓側</button><button type="button" data-k="bc">後ろ・廊下側</button></div></div>'
CVD = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><filter id="cvd-p" color-interpolation-filters="linearRGB"><feColorMatrix values="0.152286 1.052583 -0.204868 0 0  0.114503 0.786281 0.099216 0 0  -0.003882 -0.048116 1.051998 0 0  0 0 0 1 0"/></filter>'
       '<filter id="cvd-d" color-interpolation-filters="linearRGB"><feColorMatrix values="0.367322 0.860646 -0.227968 0 0  0.280085 0.672501 0.047413 0 0  -0.011820 0.042940 0.968881 0 0  0 0 0 1 0"/></filter></svg>')
HUD = '<div class="ins" id="ins"><div class="insw" id="insW"><canvas id="insCv" width="480" height="150"></canvas></div><div class="inst" id="insT"></div></div>' + CVD

CTL = ('<div class="pick-row mode-row" id="mode"></div>'
       '<div id="mSeat">' + SPOT + '<div style="margin:0 0 12px">' + BTN % ("btn-primary", "sitBtn", "🪑 この席に座って黒板を見る") + "</div>"
       + GRID % (rng("size", "黒板の文字の大きさ", 3, 16, 1, 8) + rng("vis", "その子の視力", 0.2, 1.2, 0.1, 0.7))
       + P % ("大事なところのチョークの色", "chalk") + P % ("色の見え方", "cvd") + P % ("先生の立つ位置", "stand") + P % ("机のぬり分け", "paint") + "</div>"
       '<div id="mWalk" style="display:none">' + P % ("回り方", "route") + P % ("見る場所", "eye") + '<div style="margin:0 0 12px">' + BTN % ("btn-primary", "playBtn", "🚶 歩いて回る") + "</div>"
       + GRID % (rng("reach", "手元が見えるきょり（机まで）", 0.8, 1.8, 0.1, 1.2) + rng("sec", "1人に声をかける時間", 0, 40, 5, 10)) + "</div>"
       '<div id="mLay" style="display:none"><p class="hint" style="margin:0 0 10px">下の「机のならべ方」と「人数」を変えると、机が動きます。</p></div>'
       '<div class="setbox">' + P % ("机のならべ方", "lay") + P % ("人数", "num") + '<details><summary>教室の広さ・学年・机の大きさ</summary>' + P % ("教室の広さ", "room") + P % ("学年（体の大きさ）", "grade") + P % ("机の大きさ", "desk") + "</details></div>")

# 記事にはめこむ用：操作を1つずつの部品にして、出すもの・折りたたむものを ?show= で選ぶ
EMB_BLOCKS = dict(spot=SPOT, sit=BTN % ("btn-primary", "sitBtn", "🪑 この席に座って黒板を見る"), play=BTN % ("btn-primary", "playBtn", "🚶 歩いて回る"),
                  size=rng("size", "黒板の文字の大きさ", 3, 16, 1, 8), vis=rng("vis", "その子の視力", 0.2, 1.2, 0.1, 0.7),
                  reach=rng("reach", "手元が見えるきょり（机まで）", 0.8, 1.8, 0.1, 1.2), sec=rng("sec", "1人に声をかける時間", 0, 40, 5, 10),
                  **{k: P % (t, k) for k, t in [("chalk", "大事なところのチョークの色"), ("cvd", "色の見え方"), ("stand", "先生の立つ位置"), ("paint", "机のぬり分け"), ("route", "回り方"), ("eye", "見る場所"),
                                                ("lay", "机のならべ方"), ("num", "人数"), ("room", "教室の広さ"), ("grade", "学年（体の大きさ）"), ("desk", "机の大きさ")]})

CSS = ("#big{font-size:clamp(22px,5.2vw,38px);line-height:1.3}"
       ".pick-row.mode-row{display:grid;grid-template-columns:repeat(3,1fr)}.mode-row button{font-size:clamp(12.5px,3.4vw,15px);padding:11px 4px}.cam-row button.dim{opacity:.55}"
       ".ins{position:absolute;left:10px;bottom:10px;width:min(41%,270px);border:2px solid #fff;border-radius:8px;overflow:hidden;box-shadow:0 3px 12px rgba(0,0,0,.25);background:#22503f;pointer-events:none}"
       ".insw{overflow:hidden}.ins canvas{display:block;width:100%!important;height:auto!important}.inst{background:#fff;font-size:11.5px;font-weight:800;padding:3px 7px;color:var(--ink);line-height:1.4}"
       ".legend{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:12px;color:var(--ink-2);margin-top:9px;min-height:18px}.legend i{display:inline-block;width:12px;height:12px;border-radius:3px;border:1px solid rgba(0,0,0,.18);vertical-align:-2px;margin:0 5px 0 0}.legend span{white-space:nowrap}"
       ".setbox{border-top:1px solid var(--line);padding-top:12px;margin-top:4px}.setbox details summary{cursor:pointer;font-weight:800;font-size:14px;padding:6px 0 10px}"
       "@media (max-width:640px){#view{aspect-ratio:1/1}.inst{font-size:10px;padding:2px 5px}}")

PAGES = [dict(
    slug="kyoushitsu-3d", ogp_title="教室まるごと3D 後ろの席から板書を見てみよう", name="教室まるごと3D（板書の見え方・机間指導・机のならべ方）", catname=SENSEI, emoji="🏫",
    card="後ろの席に座って板書を見る。机の間を歩いて回る。先生のための教室3D。",
    title="教室まるごと3D｜後ろの席から見た板書・机間指導の回り方・机のならべ方をためせる（教員向け）",
    desc="教室を3Dで再現し、いちばん後ろの席に座って板書の見え方を確かめたり、机間指導の回り方をためしたり、机のならべ方（1人ずつ・2人組・4人班・コの字）で通路の幅がどう変わるかをくらべられる無料の教員向け3D。文字の大きさ、視力、チョークの色、色の見え方も変えられます。",
    ogd="いちばん後ろの席から、板書はどう見える？ 席に座る・歩いて回る・ならべかえる。先生のための教室3D。",
    lead="教室のいちばん後ろの席に、座ったことはありますか。3Dの教室で、子どもの席から黒板を見る、机の間を歩いて回る、机をならべかえる、の3つをためせます。",
    viewh="3Dの教室（ドラッグで回転・机をタップで席をえらぶ）",
    cams=[("persp", "ななめから"), ("top", "真上から"), ("front", "黒板の側から")],
    css=CSS, hud=HUD, below='<div class="legend" id="legend"></div>',
    ctlh="🏫 ためすこと", ctl=CTL, reslabel="この席から見た文字は", unit="",
    stats=[("s1", "—"), ("s2", "—"), ("s3", "—")],
    article="""    <h2>後ろの席の子が読める、板書の文字の大きさ</h2>
    <p>読める文字の大きさは、<b>黒板までのきょり</b>と<b>視力</b>で決まります。産業技術総合研究所の研究者がまとめた「最小可読文字サイズ」の式を使うと、黒板の字の大きさのめやすを計算できます。</p>
    <div class="tbl-scroll"><table class="seo-table"><tr><th>黒板までのきょり</th><th>視力1.0の子</th><th>視力0.7の子</th><th>視力0.5の子</th><th>視力0.3の子</th></tr>
    %s</table></div>
    <p>表は「普通に読める」とされる大きさ（読める最小の大きさの1.2倍）を、cm単位で切り上げた数字です。式は、印刷したゴシック体（白地に黒）の漢字11〜15画のものです。手書きのチョークの文字は、これより読みにくいことがあるので、余裕をもたせて考えてください。</p>
    <p>文部科学省の令和6年度の調査では、裸眼視力が1.0未満の子は、小学校で3割をこえ、中学校で6割程度、高等学校で7割程度です。めがねなどを使っている子もいますが、「みんな見えているはず」とは考えにくい数字です。</p>
    <h2>チョークの色は、白と黄を中心に</h2>
    <p>日本学校保健会の資料「学校における色覚に関する資料」は、板書について、白と黄のチョークを主体に使うこと、赤・緑・青・茶色などの色チョークは、暗くて見えにくいのでできるだけ避けることをすすめています。このページの「色の見え方」を切りかえると、赤いチョークの文字がどれだけ黒板にとけこむかを確かめられます。色だけで区別せず、<b>下線・囲み・記号</b>を合わせて使います。</p>
    <h2>机間指導は、回り方と時間を先に決める</h2>
    <p>35人に10秒ずつ声をかけるだけで、約6分かかります。歩く時間を足すと、さらに長くなります。「1周目は全員の手元を見るだけ」「2周目に、気になった子へ声をかける」のように、回る目的を分けると、時間の見通しが立ちます。</p>
    <h2>この3Dの決めごと（めやす）</h2>
    <ul><li>教室の広さ：文部科学省の資料で、公立小・中学校の普通教室の平均面積は64㎡です。ここでは8m×8mの正方形にしています。</li>
    <li>机：新JIS規格の65×45cmと、これまで多く使われてきた60×40cmから選べます。</li>
    <li>子どもの体：令和6年度の学校保健統計の平均身長をもとに、1人ずつ少し差をつけています。目の高さは、身長の約0.7倍（いすに座ったとき）として計算しています。</li>
    <li>黒板：幅3.6m・高さ1.2m、下のはしは床から80cmとしています。</li>
    <li>「見える広さ」は、目と黒板の156か所を結び、間に頭や肩があるかどうかで数えています。じっとしたままのときと、体を左右に12cmずらしたときの両方を出しています。</li></ul>
    <h2>研修・学級づくりでの使い方（例）</h2>
    <div class="tbl-scroll"><table class="seo-table"><tr><th>場面</th><th>使い方</th></tr>
    <tr><td>初任者研修・教育実習</td><td>いちばん後ろの席に座り、自分がふだん書く文字の大きさ（黒板で測っておく）にして、見え方を話し合う。</td></tr>
    <tr><td>席がえの前</td><td>「黒板の見える広さ」でぬり分け、見えにくい席を確かめてから、配慮のいる子の席を決める。</td></tr>
    <tr><td>校内研修</td><td>「歩いて回る」で、ふだんの自分の回り方に近いものを選び、手元を見ていない机がどこに残るかを見る。</td></tr>
    <tr><td>話し合いの授業の前</td><td>4人班やコの字に変え、通路の幅と、黒板を見るのに首を大きく回す席を確かめる。</td></tr></table></div>
""",
    src="文部科学省「学校施設の現状に関する資料」「令和6年度学校保健統計（確定値）」／武蔵野市「普通教室の面積」／佐川賢ほか「高齢者でも読める文字サイズはどのように決定できるか」Synthesiology 6巻1号（2013）／日本学校保健会「学校における色覚に関する資料」（平成28年）",
    faq=[("板書の文字は何cmくらいで書けばよいですか？", "いちばん後ろの席が黒板から約7mの教室で、視力0.7の子が普通に読める大きさは、約4cmと計算できます。視力0.3の子なら約9cmです。手書きの文字は印刷より読みにくいので、これより大きめに書くと安心です。"),
         ("黒板の下の方が見えにくいのはなぜですか？", "前の席の人の頭や肩が、目と黒板の間に入るからです。このページでは、黒板の上半分と下半分で、かくれる割合がどれだけちがうかを数字で出しています。大事なことは上のほうに書き、下のほうに書いたときは、少し待つか、体をずらして見てよいと声をかけます。"),
         ("無料で使えますか？ 研修で使ってもよいですか？", "無料で、ログインもいりません。校内研修や教員養成の授業で、そのまま使えます。画面を資料にのせるときは、出典にシミュラボとURLを書いてください。"),
         ("うちの教室と広さがちがいます。", "教室の広さは、8m×8mと7m×9mから選べます。机の大きさ・人数・ならべ方も変えられるので、近いものを選んでください。細かい寸法の入力には、まだ対応していません。")],
    related=[("gakkyu-hensei", "🏫", "学級編制"), ("sekigae-pattern", "🪑", "席がえのパターン"), ("heya-hiatari-3d", "☀️", "部屋の日当たり 3D"), ("hinan-crowd", "🏃", "避難の人の流れ")],
)]


def _tbl():
    import math
    rows = []
    for d in (3, 5, 7, 8):
        rows.append("<tr><td>%dm</td>%s</tr>" % (d, "".join("<td>%dcm</td>" % math.ceil(0.3528 * (8.6 * d / v + 4.1) * 1.2 / 10) for v in (1.0, 0.7, 0.5, 0.3))))
    return "\n    ".join(rows)


PAGES[0]["article"] = PAGES[0]["article"].replace("%s", _tbl(), 1)
PAGES[0]["emb"] = dict(short="教室まるごと3D", blocks=EMB_BLOCKS, hidden='<div id="mode"></div><div id="mSeat"></div><div id="mWalk"></div><div id="mLay"></div>',
                       show=dict(seat=["spot", "sit", "size", "vis"], walk=["route", "play", "eye"], layout=["lay", "num"]),
                       more=dict(seat=["paint", "chalk", "cvd", "stand", "lay", "num", "room", "grade"], walk=["reach", "sec", "lay", "num", "room"], layout=["room", "grade", "desk"]))
import pages_3d_sensei_b as _b  # noqa: E402
PAGES += _b.PAGES_B
