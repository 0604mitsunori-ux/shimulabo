# -*- coding: utf-8 -*-
"""リズムでおどろう！ダンスゲーム（2026-12-17・リクエスト「だんすたのしいげーむ」）
   sims/dance-rhythm-game/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_dance_rhythm_game.py
   音楽の拍に合わせて丸や矢印をタップすると、Canvas のオリジナルのキャラクターがおどる。曲は Web Audio API でその場で作る短いループ。
   判定のはば・点数・のりメーター・曲の速さ（3つのBPM）は、このページで決めた設定（めやす）。研究の数字は REFS の出どころのもの。
   数字はこのファイルの定数 K・SRC から計算して、本文と JS の両方に入れる。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "dance-rhythm-game"
NAME = "リズムでおどろう！ダンスゲーム"
CAT = "あそぶ・実験"
REQ = "だんすたのしいげーむ"
TITLE = "リズムでおどろう！ダンスゲーム｜タップでキャラがおどる・BPMと自分のずれが図で見える｜シミュラボ"
DESC = ("音楽のリズムに合わせて丸や矢印をタップすると、キャラクターが手を上げたり、ジャンプしたり、くるりと回ったりする無料のダンスゲーム。"
        "ゲームオーバーなしで、小さい子も遊べます。速さは3つのBPMから選べ、音なしでも見た目の合図で遊べます。"
        "実験モードでは、自分のタップのずれ（ミリ秒）の分布を図で見られます。BPMと1拍の秒数の関係を、出典つきでやさしく解説。")
OG_T = "リズムでおどろう！\nダンスゲーム"
OG_D = "リズムに合わせてタップすると、キャラがおどる。ゲームオーバーなし。自分のタップのずれ（ミリ秒）も図で見られます。"
H1 = "リズムでおどろう！<br>ダンスゲーム"
LEAD = ("おんがくの リズムに あわせて、まるや やじるしを タップしてね。ぴったり あうほど、キャラクターが おおきく おどって、かみふぶきと ライトが ふえます。"
        "まちがえても だいじょうぶ。ゲームオーバーは ありません。")
NOTE = (f"💌 リクエストから生まれました：「{REQ}」。"
        "曲は、このページがその場で作るオリジナルの短いループです（音は「おと：オン」をおしてから鳴ります）。"
        "判定のはば・点数・のりメーターは、ゲーム用に決めた設定（めやす）です。研究の数字は、下の参考資料で確かめたものだけを書いています。")

# ---------- 定数（すべて、このページで決めた設定） ----------
K = dict(
    BPM=[80, 100, 120],          # 設定：えらべる速さ（ゆっくり・ふつう・はやい）
    W=[60, 120, 200],            # 設定：判定のはば（ミリ秒）。ぴったり／いいね／おしい。これより外は数えない
    P=[3, 2, 1],                 # 設定：点数（ダンスポイント）
    NORI=[7, 5, 2, 4],           # 設定：のりメーター。ぴったり＋7／いいね＋5／おしい＋2／みのがし−4（0〜100）
    CIN=4,                       # 設定：はじまる前のかぞえ（拍）
    NB=64,                       # 設定：1曲の長さ（拍）＝16小節
    LAB=24,                      # 設定：じっけんモードの拍の数
    TRAVEL=2,                    # 設定：しるしが出てから、わくにとどくまで（拍）
    BIN=25,                      # 設定：ずれの図の1本のはば（ミリ秒）
    # 設定：小節ごとの「どの拍で・どのわくを」の型（[拍, わく]）
    PAT2=[[[0, 0], [1, 0], [2, 1]], [[0, 1], [1, 1], [2, 0]], [[0, 0], [1, 1], [2, 0], [3, 1]], [[0, 0], [2, 1], [3, 1]]],
    SEQ2=[0, 1, 0, 2, 1, 0, 3, 2, 0, 1, 2, 3, 1, 2, 0, 0],
    PAT3=[[[0, 0], [1, 1], [2, 2], [3, 1]], [[0, 0], [0.5, 0], [1, 1], [2, 2], [3, 1]], [[0, 2], [1, 1], [1.5, 1], [2, 0], [3, 2]],
          [[0, 1], [1, 0], [2, 1], [2.5, 1], [3, 2]], [[0, 0], [1, 2], [2, 1]]],
    SEQ3=[0, 1, 0, 2, 3, 1, 2, 4, 0, 2, 3, 1, 2, 3, 1, 4],
)
# 出どころのある数字（REFS を見て確かめたもの）
SRC = dict(
    NMA=10,                 # おとなは、メトロノームの音より約10ミリ秒早くタップする（Bobin-Bègue ほか 2014 が Miyake ほか 2004 を引いて書いている）
    KID_LO=400, KID_HI=500, # 2〜7歳の子どもが、自分の好きな速さでタップするときの間かく（ミリ秒）
    ADULT=600,              # おとなになるころの間かく（約・ミリ秒）
    FLASH=3,                # WCAG 2.3.1：1秒間に3回をこえて光らせない
)


def beat_sec(bpm): return 60 / bpm
def bpm_of(ms): return 60000 / ms


def notes_of(level):
    if level == 1:
        return [[bar * 4 + b, 0] for bar in range(K["NB"] // 4) for b in (0, 2)]
    pat, seq = (K["PAT2"], K["SEQ2"]) if level == 2 else (K["PAT3"], K["SEQ3"])
    return [[bar * 4 + b, ln] for bar, pi in enumerate(seq) for b, ln in pat[pi]]


N_NOTES = {lv: len(notes_of(lv)) for lv in (1, 2, 3)}
SONG_SEC = {b: (K["NB"] + K["CIN"]) * beat_sec(b) for b in K["BPM"]}
LIGHT_HZ = max(K["BPM"]) / 60          # 拍のあいず：1拍に1回。いちばん速い曲で1秒に何回か
HALF_MS = beat_sec(max(K["BPM"])) * 500  # いちばん速い曲の、半拍の長さ（ミリ秒）


def f3(v): return f"{v:.3f}".rstrip("0").rstrip(".")


def bpm_table():
    rows = ""
    for b in (60, 80, 100, 120, 150, 200):
        s = beat_sec(b)
        tag = {80: "（ゆっくり）", 100: "（ふつう）", 120: "（はやい）"}.get(b, "")
        rows += f"<tr><td>{b}{tag}</td><td>60÷{b}</td><td>{f3(s)}秒</td><td>{s * 1000:.0f}ミリ秒</td><td>{b / 6:.1f}拍</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>BPM</th><th>計算</th><th>1拍の長さ</th><th>ミリ秒で言うと</th><th>10秒間の拍の数</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def judge_table():
    w, p, n = K["W"], K["P"], K["NORI"]
    rows = [("ぴったり！", f"{w[0]}ミリ秒まで", f"{p[0]}点", f"＋{n[0]}"), ("いいね！", f"{w[0] + 1}〜{w[1]}ミリ秒", f"{p[1]}点", f"＋{n[1]}"),
            ("おしい！", f"{w[1] + 1}〜{w[2]}ミリ秒", f"{p[2]}点", f"＋{n[2]}"), ("みのがし", f"{w[2]}ミリ秒より外・タップなし", "0点（へりません）", f"−{n[3]}")]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>判定</th><th>拍からのずれ（早くても遅くても）</th><th>ダンスポイント</th><th>のりメーター</th></tr></thead>'
            f"<tbody>{body}</tbody></table></div>")


def level_table():
    rows = [("やさしい", "1つ（どこをタップしてもよい）", "2拍に1回", N_NOTES[1]), ("ふつう", "2つ（て・ジャンプ）", "1拍に1回くらい", N_NOTES[2]),
            ("むずかしい", "3つ（て・ジャンプ・くるり）", "1拍に1回＋ときどき半拍", N_NOTES[3])]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}こ</td></tr>" for a, b, c, d in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>むずかしさ</th><th>タップするわく</th><th>しるしが来る間かく</th><th>1曲のしるしの数</th></tr></thead>'
            f"<tbody>{body}</tbody></table></div>")


def const_table():
    rows = [
        ("1拍の長さ", "60÷BPM（秒）", "BPMの意味（1分＝60秒あたりの拍の数）からの計算"),
        ("おとながメトロノームに合わせるときのずれ", f"音より約{SRC['NMA']}ミリ秒早い", "研究論文（参考資料3）"),
        ("2〜7歳の子が好きな速さでタップするときの間かく", f"{SRC['KID_LO']}〜{SRC['KID_HI']}ミリ秒", "研究論文（参考資料3）"),
        ("おとなになるころの間かく", f"約{SRC['ADULT']}ミリ秒", "研究論文（参考資料3）"),
        ("光の点めつの上限", f"1秒間に{SRC['FLASH']}回をこえない", "W3C のガイドライン（参考資料4）"),
        ("えらべる速さ", "・".join(str(b) for b in K["BPM"]) + " BPM", "設定（めやす）"),
        ("判定のはば", f"ぴったり{K['W'][0]}／いいね{K['W'][1]}／おしい{K['W'][2]}ミリ秒まで", "設定（めやす）"),
        ("点数（ダンスポイント）", f"{K['P'][0]}点／{K['P'][1]}点／{K['P'][2]}点", "設定（めやす）"),
        ("のりメーター", f"＋{K['NORI'][0]}／＋{K['NORI'][1]}／＋{K['NORI'][2]}／みのがし−{K['NORI'][3]}（0〜100）", "設定（めやす）"),
        ("1曲の長さ", f"{K['NB']}拍（＋はじめのかぞえ{K['CIN']}拍）", "設定（めやす）"),
        ("じっけんモード", f"{K['LAB']}拍・図の1本のはば{K['BIN']}ミリ秒", "設定（めやす）"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>{body}</tbody></table></div>'


def beat_svg():
    out = ""
    for row, (b, col) in enumerate(((80, "#5ad1e6"), (100, "#ffb347"), (120, "#ff7eb6"))):
        y = 34 + row * 34
        s = beat_sec(b)
        dots = "".join(f'<circle cx="{70 + t * s * 68:.1f}" cy="{y}" r="6" fill="{col}" stroke="#3b2f7a" stroke-width="1.5"/>' for t in range(int(4 / s + 1e-9) + 1))
        out += f'<text x="8" y="{y + 4}" font-size="11.5" font-weight="700" fill="#3b2f7a">{b} BPM</text><line x1="70" y1="{y}" x2="342" y2="{y}" stroke="#d9d3f5" stroke-width="2"/>{dots}'
    ticks = "".join(f'<text x="{70 + i * 68}" y="140" font-size="11" text-anchor="middle" fill="#5b5687">{i}秒</text><line x1="{70 + i * 68}" y1="18" x2="{70 + i * 68}" y2="126" stroke="#e7e2fb" stroke-width="1"/>' for i in range(5))
    return ('<figure style="margin:14px 0"><svg viewBox="0 0 360 148" role="img" aria-label="80・100・120 BPM で、4秒のあいだに拍がいくつ入るかをくらべた図" '
            'style="width:100%;max-width:520px;height:auto;display:block;margin:0 auto;background:#f7f5ff;border-radius:12px">'
            f"{ticks}{out}</svg>"
            '<figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">図：4秒のあいだの拍（まる1つが1拍）。BPMが大きいほど、まるの間がせまくなります。</figcaption></figure>')


FAQ = [
    ("BPMとは何ですか？",
     "BPMは「1分あたりの拍（はく）の数」です。英語の Beats Per Minute の頭文字です。たとえば100 BPMは、1分間に100回、拍があるという意味です。数字が大きいほど、速い曲です。"),
    ("BPMから、1拍の長さはどう計算しますか？",
     f"60秒をBPMでわります。100 BPMなら 60÷100＝{f3(beat_sec(100))}秒、120 BPMなら 60÷120＝{f3(beat_sec(120))}秒、80 BPMなら 60÷80＝{f3(beat_sec(80))}秒です。"
     "ミリ秒（1秒の1000分の1）で言うと、60000÷BPM です。"),
    ("リズムに合わせてタップすると、人はどのくらいずれますか？",
     f"メトロノームに合わせて指でタップする実験では、おとなは音より少し早くタップしやすいことが知られています。ある研究論文には、その早さは約{SRC['NMA']}ミリ秒と書かれています。"
     "ただし、ずれの大きさは、人・速さ・使う機械で変わります。このページの実験モードで出る数字は、機械のおくれもふくんだ、めやすです。"),
    ("小さい子でも遊べますか？",
     "遊べます。ゲームオーバーはなく、まちがえても点はへりません。「やさしい」は、画面のどこをタップしてもよく、2拍に1回だけです。"
     f"研究論文には、2〜7歳の子が好きな速さでタップするときの間かくは{SRC['KID_LO']}〜{SRC['KID_HI']}ミリ秒と書かれています。「ゆっくり」が合わせにくいときは、「はやい」もためしてみてください。"),
    ("音を出さなくても遊べますか？",
     "遊べます。上から下りてくる「しるし」が、下のわくに重なった時が、拍です。わくの上にある4つの点も、拍に合わせて順番に色が変わります。音は、「おと：オン」のボタンをおすまで鳴りません。"),
    ("画面の光で、気分が悪くなりませんか？",
     f"強い点めつは使っていません。ぶたいのライトは、ゆっくり明るさが変わるだけです。拍のあいずは1拍に1回で、いちばん速い{max(K['BPM'])} BPMでも1秒に{LIGHT_HZ:.0f}回です。"
     f"これは、W3Cのガイドラインにある「1秒間に{SRC['FLASH']}回をこえて光らせない」の内がわです。それでも、つかれたら休んでください。"),
    ("タップの記録は、どこかに送られますか？",
     "送られません。タップの記録は、この画面の中だけで使います。むずかしさごとのベスト記録だけ、あなたの機械の中（ブラウザ）にのこします。"),
]
REL = [("rhythm-test", "🥁", "リズム感テスト（拍にぴったり合わせられる？）"), ("reaction-test", "⚡", "反応速度テスト"),
       ("oto-gassei", "🎛️", "音をつくるシミュレーター"), ("onkan-test", "🎹", "絶対音感・相対音感テスト"),
       ("click-cps", "🖱️", "クリック連打速度テスト（CPS）"), ("hikari-oto", "🔦", "光と音の性質シミュレーター")]

QUIZ = [
    ("問1　BPMは、何の数？", "<b>1分あたりの拍の数</b>。数字が大きいほど、速い曲です。"),
    ("問2　120 BPMの曲で、1拍は何秒？", f"<b>{f3(beat_sec(120))}秒</b>。60÷120 で計算します。"),
    ("問3　1拍が0.75秒の曲は、何BPM？", f"<b>{60 / 0.75:.0f} BPM</b>。60÷0.75 で計算します。このゲームの「ゆっくり」です。"),
    ("問4　ずれの図で、山が左（マイナス）によっている人は、どんなくせ？", "<b>拍より早めにタップするくせ</b>。おとなによく見られる、ふつうのことです。"),
    ("問5　「平均のずれ」は小さいのに、「ばらつき」が大きい。どういうこと？", "<b>早い時と遅い時がまざっていて、ならすと0に近くなっている</b>ということ。図の山が、横に広くなります。"),
]

ARTICLE = f"""
<h2>このゲームのしくみ・あそび方</h2>
<ol>
<li><b>はやさをえらぶ</b>：ゆっくり（{K['BPM'][0]} BPM）・ふつう（{K['BPM'][1]} BPM）・はやい（{K['BPM'][2]} BPM）から、えらびます。</li>
<li><b>むずかしさをえらぶ</b>：やさしい・ふつう・むずかしい の3つです。</li>
<li><b>スタートをおす</b>：「4・3・2・1」のあと、しるしが上から下りてきます。しるしが下のわくに重なった時に、タップします。</li>
<li><b>キャラクターがおどる</b>：まるは「手を上げる」、上むきのやじるしは「ジャンプ」、まわるやじるしは「くるり」です。ぴったり合うほど、動きが大きくなります。</li>
<li><b>のりメーターを上げる</b>：合うたびにメーターが上がり、ライトと紙ふぶきがふえます。みのがしても、少し下がるだけで、ゲームは続きます。</li>
</ol>
<p>キーボードでも遊べます。左のわくは「←」か「F」、まん中は「↓」か「スペース」、右は「→」か「J」です（わくが1つの時は、どのキーでもかまいません）。音を出したい時は、絵の右上の「おと：オン」をおしてください。</p>
{level_table()}
<p>1曲は{K['NB']}拍です。はじめのかぞえ{K['CIN']}拍をふくめて、ゆっくりは約{SONG_SEC[80]:.0f}秒、ふつうは約{SONG_SEC[100]:.0f}秒、はやいは約{SONG_SEC[120]:.0f}秒で終わります。</p>

<h2>BPMは「1分あたりの拍の数」</h2>
<p>結論から言うと、<b>1拍の長さ（秒）＝60÷BPM</b> です。</p>
<p>音楽に合わせて、手をたたいたり、足ぶみをしたりする時の「トン・トン・トン」の1回1回を、<b>拍（はく）</b>と言います。BPMは、この拍が1分間（60秒）にいくつあるかを表す数字です。英語の Beats Per Minute の頭文字です。</p>
<p>1分は60秒なので、60秒をBPMでわると、1拍の長さが出ます。BPMが2倍になると、1拍の長さは半分になります。</p>
{bpm_table()}
{beat_svg()}
<p>ぎゃくに、1拍の長さからBPMを出すこともできます。<b>BPM＝60÷1拍の秒数</b>です。たとえば1拍が0.5秒なら、60÷0.5＝120 BPMです。上のゲームの下にある「④ BPMと 1拍の長さ」で、スライダーを動かしてたしかめてみましょう。</p>

<h2>人のタップは、ぴったりにはならない</h2>
<p>メトロノームの音に合わせて、指でタップする。かんたんそうですが、人のタップは、音とぴったり同じ時にはなりません。この「合わせてタップする」実験は、長いあいだ、たくさん行われてきました。研究をまとめた論文（Repp 2005）は、ずれの平均がマイナスになること（負の平均非同期）と、ずれのばらつきを、大きなテーマとして取り上げています。</p>
<p>数字が書かれている論文を1つ読みました（Bobin-Bègue ほか 2014）。そこには、次のように書かれています。</p>
<ul>
<li>おとなは、メトロノームの音を先回りして、音より<b>約{SRC['NMA']}ミリ秒早く</b>タップする。この「早め」は、小さい子どもにはあまり見られない。</li>
<li>2〜7歳の子どもが、自分の好きな速さでタップすると、タップの間かくは<b>{SRC['KID_LO']}〜{SRC['KID_HI']}ミリ秒</b>になる。おとなになるころには、約{SRC['ADULT']}ミリ秒まで、ゆっくりになる。</li>
<li>音に合わせてタップする時の間かくのばらつきは、子どものほうが、おとなより大きい。</li>
<li>1〜3歳の小さな子も、音に合わせてタップできる。ただし、その子の好きな速さに近い時だけ。</li>
</ul>
<p>この間かくを、上の式でBPMに直してみます。{SRC['KID_LO']}ミリ秒は 60000÷{SRC['KID_LO']}＝{bpm_of(SRC['KID_LO']):.0f} BPM、{SRC['KID_HI']}ミリ秒は{bpm_of(SRC['KID_HI']):.0f} BPM、{SRC['ADULT']}ミリ秒は{bpm_of(SRC['ADULT']):.0f} BPMです。つまり、このゲームの「はやい（{K['BPM'][2]} BPM）」は小さい子の好きな速さに近く、「ふつう（{K['BPM'][1]} BPM）」はおとなの好きな速さに近い、ということになります（BPMへの計算は、このページで行いました）。小さい子が「ゆっくり」でうまく合わない時は、速くしたほうが合わせやすいかもしれません。</p>
<p>なお、約{SRC['NMA']}ミリ秒という数字は、この論文が別の研究を引いて書いているものです。ずれの大きさは、人・速さ・音の種類で変わります。</p>

<h2>じっけんモード：自分のずれを図で見る</h2>
<p>「じっけんモード」は、曲のかわりに「ピッ・ピッ」という音と、下りてくるしるしだけが出ます。{K['LAB']}拍ぶんタップすると、1回ごとのずれ（ミリ秒）を、{K['BIN']}ミリ秒きざみの棒の図にします。</p>
<ul>
<li><b>図の見方</b>：まん中の0が、拍とぴったり。左（マイナス）は早い、右（プラス）は遅い、です。</li>
<li><b>平均のずれ</b>：全部のずれをならした数字。マイナスなら「早め」、プラスなら「遅め」のくせです。</li>
<li><b>ばらつき</b>：毎回のずれが、どれだけそろっているか（標準偏差）。小さいほど、山が細くなります。</li>
</ul>
<p>気をつけることが1つあります。画面がタップを受け取るまでや、音が出るまでには、機械ごとに少し時間がかかります（ワイヤレスのイヤホンでは、音が遅れて聞こえることがあります）。その分も、ずれの数字に入ります。だから、<b>平均のずれは、機械の分をふくんだめやす</b>です。同じ機械で、速さを変えたり、音ありと音なしでくらべたり、家族とくらべたりするのが、おすすめの使い方です。</p>
<p>ためしてみたい実験の例です。①同じ人が、80 BPMと120 BPMで、ばらつきはどう変わる？ ②音を消して、見た目の合図だけにすると、ずれはどうなる？ ③おとなと子どもで、山の形はちがう？</p>
<p>拍に合わせたずれのタイプをくわしく知りたい人は、<a href="../rhythm-test/">リズム感テスト</a>もどうぞ。そちらは、音が消えたあとも同じ速さでたたき続けられるかを調べるテストです。</p>

<h2>判定と点数（このページの設定）</h2>
<p>判定のはばと点数は、小さい子も楽しめるように、このページで決めた<b>設定（めやす）</b>です。研究や、ほかのゲームの数字ではありません。</p>
{judge_table()}
<p>のりメーターは0〜100です。メーターが高いほど、キャラクターの動きが大きくなり、ぶたいのライトが1本から6本までふえ、紙ふぶきが多くなります。点数はへらないので、最後までおどり切れます。</p>

<h2>光と音について</h2>
<p>W3C（ウェブの決まりを作る団体）のガイドラインには、「1秒間に{SRC['FLASH']}回をこえて光るものを、ページに入れない」という決まりがあります。強い点めつで、ぐあいが悪くなる人がいるからです。</p>
<p>このゲームでは、ぶたいのライトは2拍かけて、ゆっくり明るさが変わります。拍のあいずは1拍に1回で、いちばん速い{max(K['BPM'])} BPMでも1秒に{LIGHT_HZ:.0f}回です。画面全体がぱっと光る演出は、入れていません。機械の「動きをへらす」設定がオンの時は、紙ふぶきをへらし、回る動きを小さくします。</p>
<p>曲は、このページが Web Audio API という仕組みで、その場で音を組み立てて鳴らしています。ド・レ・ミ・ソ・ラの5つの音で作った、このページだけの短いメロディーです。録音した曲や、ほかの人の曲は使っていません。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="dr-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このゲームで単純にしていること（めやす）</h2>
<ul>
<li>ずれは、タップを受け取った時こくと、計算上の拍の時こくの差です。機械のおくれ（画面・音）は、直していません。</li>
<li>判定のはば・点数・のりメーターのふえ方は、ゲーム用の設定です。リズム感や音楽の力を決めるものではありません。</li>
<li>曲の速さは、とちゅうで変わりません。本物の音楽は、速くなったり遅くなったりすることがあります。</li>
<li>「むずかしい」の半拍は、いちばん速い曲で{HALF_MS:.0f}ミリ秒おきです。近いしるしが2つある時は、タップに近いほうで判定します。</li>
<li>キャラクターの動きは絵です。本物のダンスの動きを計算したものではありません。</li>
</ul>

<h2>まとめ：BPMがわかると、リズムが数字で見える</h2>
<p>BPMは1分あたりの拍の数で、1拍の長さは 60÷BPM 秒です。人のタップは拍とぴったりにはならず、少し早かったり、ばらついたりします。上のゲームでたくさんおどったら、じっけんモードで、自分のずれの山がどんな形かを見てみましょう。速さを変えると、山の形も変わるかもしれません。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "Repp BH (2005). Sensorimotor synchronization: A review of the tapping literature. <i>Psychonomic Bulletin &amp; Review</i>, 12(6), 969–992. " + a("https://pubmed.ncbi.nlm.nih.gov/16615317/") +
    " （音に合わせてタップする研究をまとめた論文。要旨で、あつかう内容に「速さの限界」「負の平均非同期」「ばらつき」があることを確かめました）",
    "Repp BH, Su YH (2013). Sensorimotor synchronization: A review of recent research (2006–2012). <i>Psychonomic Bulletin &amp; Review</i>, 20(3), 403–452. " + a("https://pubmed.ncbi.nlm.nih.gov/23397235/") +
    " （2006〜2012年の研究をまとめた続きの論文。要旨で、ダンスなど、タップ以外の動きもあつかっていることを確かめました）",
    "Bobin-Bègue A, Droit-Volet S, Provasi J (2014). Young children's difficulties in switching from rhythm production to temporal interval production (&gt;1 s). <i>Frontiers in Psychology</i>, 5, 1346. " + a("https://doi.org/10.3389/fpsyg.2014.01346") +
    f" （だれでも読める論文。まえがきに、おとなは音より約{SRC['NMA']}ミリ秒早くタップすること、2〜7歳の子が好きな速さでタップする間かくは{SRC['KID_LO']}〜{SRC['KID_HI']}ミリ秒で、おとなになるころ約{SRC['ADULT']}ミリ秒になること、"
    "ばらつきは子どものほうが大きいこと、1〜3歳でも好きな速さに近ければ合わせられることが、ほかの研究を引いて書かれています）",
    "W3C「Understanding Success Criterion 2.3.1: Three Flashes or Below Threshold」（WCAG 2.2 の解説） " + a("https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html") +
    f" （1秒間に{SRC['FLASH']}回をこえて光るものをページに入れない、という決まり）",
    "1拍の長さ＝60÷BPM は、BPM（1分あたりの拍の数）の意味からの計算です。ミリ秒からBPMへの計算（60000÷ミリ秒）も、このページで行いました。",
    f"えらべる速さ（{'・'.join(str(b) for b in K['BPM'])} BPM）、判定のはば（{K['W'][0]}・{K['W'][1]}・{K['W'][2]}ミリ秒）、点数（{K['P'][0]}・{K['P'][1]}・{K['P'][2]}点）、"
    f"のりメーターのふえ方、1曲の長さ（{K['NB']}拍）、しるしのならび、じっけんモードの拍の数（{K['LAB']}拍）、曲のメロディーは、このページでゲーム用に決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.dr-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.dr-h:first-child{margin-top:0}
#drWrap{position:relative;border-radius:16px;overflow:hidden;border:1px solid #3b2f7a;background:#2b2a5c;max-width:560px;margin:0 auto}
#drMain{display:block;width:100%;aspect-ratio:4/5;touch-action:manipulation;cursor:pointer;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent;outline-offset:-3px}
.dr-hud{position:absolute;left:8px;top:8px;font-weight:800;color:#fff;background:rgba(24,20,66,.78);border-radius:12px;padding:6px 11px 8px;line-height:1.25;pointer-events:none;min-width:104px}
.dr-hud small{display:block;font-size:11px;font-weight:700;opacity:.92}
.dr-hud b{font-size:26px;font-variant-numeric:tabular-nums}
.dr-hud span.u{font-size:12px;margin-left:2px}
.dr-hud i{display:block;font-style:normal;font-size:11.5px;color:#ffe08a;min-height:1.2em}
.dr-meter{display:block;height:8px;border-radius:99px;background:rgba(255,255,255,.22);overflow:hidden;margin-top:3px}
.dr-meter em{display:block;height:100%;width:0;border-radius:99px;background:linear-gradient(90deg,#5ad1e6,#ffd166,#ff7eb6)}
.dr-ov{position:absolute;right:8px;top:8px;display:flex;gap:6px}
.dr-ov button{border:0;border-radius:999px;background:rgba(24,20,66,.78);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;cursor:pointer;min-height:38px}
.dr-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.dr-stat{font-size:13.5px;font-weight:800;color:#3b2f7a;background:#f1eeff;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7;overflow-wrap:anywhere}
.dr-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.dr-ctrl .btn{width:auto;padding:11px 16px;min-height:48px}
.dr-ctrl .btn:disabled{opacity:.45;cursor:default}
.dr-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px;align-items:center}
.dr-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:42px}
.dr-chips button.on{background:#f1eeff;border-color:#6d5bd0;color:#3b2f7a}
.dr-chips button:disabled{opacity:.5;cursor:default}
.dr-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;min-width:5.2em}
.dr-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:4px}
.dr-sum div{background:#f1eeff;border-radius:12px;padding:10px 6px;text-align:center;min-width:0}
.dr-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.dr-sum b{display:block;font-size:20px;color:#3b2f7a;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.dr-sum small{display:block;font-size:11px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.dr-note{font-size:13.5px;color:var(--ink);background:#f1eeff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
#drHist{display:block;width:100%;aspect-ratio:16/8;border-radius:14px;background:#fbfaff;border:1px solid var(--line)}
#drBpm{display:block;width:100%;height:92px;border-radius:14px;background:#fbfaff;border:1px solid var(--line)}
.dr-sl{margin-top:10px}
.dr-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.dr-sl label b{font-size:14px;color:#4b3fb0;font-variant-numeric:tabular-nums;text-align:right}
.dr-sl input[type=range]{width:100%;height:32px;accent-color:#6d5bd0}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}
.dr-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.dr-quiz summary{cursor:pointer;font-weight:700}
.dr-quiz p{margin:8px 0 2px}
@media (max-width:640px){#drHist{aspect-ratio:4/3}.dr-ctrl .btn{padding:11px 13px}.dr-sum{grid-template-columns:repeat(2,minmax(0,1fr))}.dr-hud b{font-size:22px}.dr-ov button{font-size:12px;padding:8px 10px}.dr-lab{min-width:100%}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="dr-h">① リズムに あわせて タップ！</h2>
    <div id="drWrap">
      <canvas id="drMain" tabindex="0" aria-label="ぶたいの上でキャラクターがおどる絵。下りてくるしるしが、下のわくに重なった時にタップします"></canvas>
      <div class="dr-hud" id="drHud"><small>ダンスポイント</small><b id="drPts">0</b><span class="u">てん</span><i id="drCombo"></i><small>のりメーター</small><span class="dr-meter"><em id="drNori"></em></span></div>
      <div class="dr-ov"><button type="button" id="drSnd" aria-pressed="false">🔇 おと：オフ</button></div>
    </div>
    <p class="dr-hint">👆 しるしが <b>下の わくに かさなったら タップ</b>。おとを ださなくても、しるしと、わくの上の 4つの てんで リズムが わかります。おとは「おと：オン」を おすまで なりません。</p>
    <p class="dr-stat" id="drStat" aria-live="polite"></p>
    <div class="dr-chips" id="drBpmChips" role="group" aria-label="はやさ">
      <span class="dr-lab">はやさ</span>
      <button type="button" data-bpm="80">🐢 ゆっくり</button>
      <button type="button" data-bpm="100">🚶 ふつう</button>
      <button type="button" data-bpm="120">🐇 はやい</button>
    </div>
    <div class="dr-chips" id="drLvChips" role="group" aria-label="むずかしさ">
      <span class="dr-lab">むずかしさ</span>
      <button type="button" data-lv="1">⭐ やさしい</button>
      <button type="button" data-lv="2">⭐⭐ ふつう</button>
      <button type="button" data-lv="3">⭐⭐⭐ むずかしい</button>
    </div>
    <div class="dr-ctrl">
      <button class="btn btn-primary" id="drStart" type="button">▶ ダンス スタート</button>
      <button class="btn btn-ghost" id="drLab" type="button">🔬 じっけんモード</button>
      <button class="btn btn-ghost" id="drStop" type="button" disabled>⏹ やめる</button>
    </div>

    <h2 class="dr-h">② けっか</h2>
    <div class="dr-sum">
      <div><span>ぴったり！</span><b id="rP">0</b><small id="rPS"></small></div>
      <div><span>いいね！</span><b id="rG">0</b><small id="rGS"></small></div>
      <div><span>おしい！</span><b id="rO">0</b><small id="rOS"></small></div>
      <div><span>みのがし</span><b id="rM">0</b><small>てんは へりません</small></div>
    </div>
    <p class="dr-note" id="drNote">まだ おどっていません。「ダンス スタート」を おしてみましょう。</p>

    <h2 class="dr-h">③ じぶんの ずれを 図で見る（ミリ秒）</h2>
    <canvas id="drHist" aria-label="タップのずれの分布の図。まん中が拍とぴったり、左が早い、右が遅い"></canvas>
    <p class="dr-note" id="drHistNote">「じっけんモード」か ゲームを 1回 あそぶと、ここに ずれの 図が 出ます。</p>
    <p class="dr-hint">※ 1ミリ秒は、1秒の1000分の1です。ずれの数字には、画面や音の機械のおくれも入ります。同じ機械で、速さを変えたり、家族とくらべたりするための<b>めやす</b>です。</p>

    <h2 class="dr-h">④ BPMと 1拍の長さ</h2>
    <canvas id="drBpm" aria-label="えらんだBPMで、4秒のあいだに拍がいくつ入るかを表す図"></canvas>
    <div class="dr-sl"><label for="bS"><span>🎵 BPM（1分あたりの拍の数）</span><b id="bST"></b></label><input type="range" id="bS" min="40" max="200" step="1" value="100"></div>
    <p class="dr-note" id="bNote"></p>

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
  const TAU = Math.PI * 2;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches); if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  let fake = null; const now = () => fake !== null ? fake : performance.now();
  let sd = 20261217; const rnd = () => { sd = (sd * 1664525 + 1013904223) >>> 0; return sd / 4294967296; };
  const cv = $('drMain');
  const COL = { dot: '#ff7eb6', up: '#ffd166', spin: '#5ad1e6' };
  const KIND = { 1: ['dot'], 2: ['dot', 'up'], 3: ['dot', 'up', 'spin'] };
  const LABEL = { dot: 'て', up: 'ジャンプ', spin: 'くるり' };
  const MOVE = { dot: 'hands', up: 'jump', spin: 'spin' };
  const CYCLE = ['hands', 'jump', 'spin'];
  const LVN = { 1: 'やさしい', 2: 'ふつう', 3: 'むずかしい' };
  const JL = { perfect: 'ぴったり！', good: 'いいね！', ok: 'おしい！', miss: 'みのがし' };
  const JC = { perfect: '#ffe08a', good: '#9be7f5', ok: '#ffc0dc', miss: '#d9d3f5' };
  const DON = ['どんまい！', 'つぎ いこう！', 'だいじょうぶ！'];

  // ---------- 計算 ----------
  const beatSec = bpm => 60 / bpm;
  function judge(ms) { const a = Math.abs(ms); const k = a <= K.W[0] ? 'perfect' : a <= K.W[1] ? 'good' : a <= K.W[2] ? 'ok' : 'miss'; const i = ['perfect', 'good', 'ok'].indexOf(k); return { k, label: JL[k], pts: i < 0 ? 0 : K.P[i], nori: i < 0 ? -K.NORI[3] : K.NORI[i] }; }
  function stats(arr) { const n = arr.length; if (!n) return { n: 0, mean: 0, sd: 0 }; const m = arr.reduce((s, v) => s + v, 0) / n; const v = n > 1 ? arr.reduce((s, x) => s + (x - m) * (x - m), 0) / (n - 1) : 0; return { n, mean: m, sd: Math.sqrt(v) }; }
  function build(mode, level) {
    if (mode === 'lab') { const a = []; for (let b = 0; b < K.LAB; b++) a.push([b, 0]); return { notes: a, L: 1, NB: K.LAB }; }
    const a = [], bars = K.NB / 4;
    if (level === 1) { for (let bar = 0; bar < bars; bar++) { a.push([bar * 4, 0]); a.push([bar * 4 + 2, 0]); } return { notes: a, L: 1, NB: K.NB }; }
    const pat = level === 2 ? K.PAT2 : K.PAT3, seq = level === 2 ? K.SEQ2 : K.SEQ3;
    for (let bar = 0; bar < bars; bar++) for (const p of pat[seq[bar % seq.length]]) a.push([bar * 4 + p[0], p[1]]);
    return { notes: a, L: level, NB: K.NB };
  }

  // ---------- 状態 ----------
  const st = { bpm: K.BPM[1], level: 1, snd: false, run: null, last: null, nori: 0, combo: 0, pose: null, pop: null, fx: [], press: [0, 0, 0], best: {}, msg: '', happy: 0 };
  try { st.best = JSON.parse(localStorage.getItem('dr_best') || '{}') || {}; } catch (_) { st.best = {}; }

  // ---------- 音（ボタンをおしてから作る） ----------
  let AC = null, master = null, nbuf = null;
  const SC = [261.63, 293.66, 329.63, 392.0, 440.0, 523.25, 587.33, 659.25];   // ド レ ミ ソ ラ ド レ ミ
  const BASS = [130.81, 110.0, 87.31, 98.0];
  const MEL = [[2, -1, 2, 3, 4, -1, 3, -1], [4, -1, 5, 4, 3, -1, 2, -1], [0, -1, 2, 3, 5, -1, 4, -1], [3, 3, -1, 1, 3, -1, -1, -1],
               [2, -1, 2, 3, 4, -1, 5, -1], [6, -1, 5, 4, 5, -1, 3, -1], [4, -1, 3, 2, 0, -1, 1, -1], [3, 1, -1, 3, 5, -1, -1, -1]];
  function audioOn() {
    try {
      if (!AC) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return false; AC = new C(); master = AC.createGain(); master.gain.value = 0.5; master.connect(AC.destination);
        const n = Math.floor(AC.sampleRate * 0.3); nbuf = AC.createBuffer(1, n, AC.sampleRate); const d = nbuf.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1; }
      if (AC.state === 'suspended') AC.resume();
      return true;
    } catch (e) { return false; }
  }
  function tone(at, f, dur, type, vol, f2) { const o = AC.createOscillator(), g = AC.createGain(); o.type = type; o.frequency.setValueAtTime(f, at); if (f2) o.frequency.exponentialRampToValueAtTime(f2, at + dur);
    g.gain.setValueAtTime(0.0001, at); g.gain.exponentialRampToValueAtTime(vol, at + 0.008); g.gain.exponentialRampToValueAtTime(0.0001, at + dur); o.connect(g); g.connect(master); o.start(at); o.stop(at + dur + 0.03); }
  function noise(at, dur, vol, type, freq) { const s = AC.createBufferSource(), f = AC.createBiquadFilter(), g = AC.createGain(); s.buffer = nbuf; f.type = type; f.frequency.value = freq;
    g.gain.setValueAtTime(vol, at); g.gain.exponentialRampToValueAtTime(0.0001, at + dur); s.connect(f); f.connect(g); g.connect(master); s.start(at); s.stop(at + dur + 0.03); }
  function playStep(r, i, at) {
    if (i < 0) { if (i % 2 === 0) tone(at, 880, 0.07, 'square', 0.1); return; }
    if (r.mode === 'lab') { if (i % 2 === 0) tone(at, 660, 0.06, 'square', 0.12); return; }
    const bar = Math.floor(i / 8) % 8, e = i % 8, bt = r.bs / 1000;
    if (e % 4 === 0) tone(at, 130, 0.16, 'sine', 0.7, 45);
    if (e % 4 === 2) noise(at, 0.09, 0.2, 'bandpass', 1800);
    if (e % 2 === 1) noise(at, 0.03, 0.06, 'highpass', 7000);
    if (e === 0 || e === 4) tone(at, BASS[bar % 4], bt * 0.9, 'triangle', 0.26);
    const m = MEL[bar][e]; if (m >= 0) tone(at, SC[m], bt * 0.45, 'triangle', 0.2);
  }
  function audio(r, tr) {
    if (!st.snd || !AC || fake !== null) return;
    const half = r.bs / 2;
    while (r.aud * half < tr + 260 && r.aud < r.NB * 2) { const i = r.aud++, at = AC.currentTime + (r.t0 + i * half - now()) / 1000; if (at < AC.currentTime - 0.02) continue; playStep(r, i, Math.max(at, AC.currentTime)); }
  }
  function blip(k) { if (!st.snd || !AC || fake !== null) return; tone(AC.currentTime, k === 'perfect' ? 1318 : k === 'good' ? 1046 : 784, 0.06, 'sine', 0.1); }

  // ---------- ゲームの流れ ----------
  function start(mode) {
    if (st.run) stop(true);
    const pat = build(mode, st.level), bs = beatSec(st.bpm) * 1000;
    st.run = { mode, bpm: st.bpm, level: st.level, bs, L: pat.L, NB: pat.NB, t0: now() + K.CIN * bs + 150, notes: pat.notes.map(n => ({ b: n[0], lane: n[1], t: n[0] * bs, s: 0, off: null })),
      cnt: { perfect: 0, good: 0, ok: 0, miss: 0 }, pts: 0, offs: [], maxCombo: 0, noriMax: 0, aud: -K.CIN * 2, empty: 0 };
    st.nori = 0; st.combo = 0; st.fx.length = 0; st.pose = null; st.pop = null;
    st.msg = mode === 'lab' ? '🔬 じっけんモード：' + st.bpm + ' BPM で ' + K.LAB + '拍。しるしが わくに かさなったら タップ。' : '🎵 ' + st.bpm + ' BPM・' + LVN[st.level] + '。4・3・2・1 のあとに はじまります。';
    ui(); kick();
  }
  function stop(silent) { if (!st.run) return; st.run = null; st.nori = 0; st.combo = 0; if (!silent) st.msg = 'とちゅうで やめました。もう1回 あそぶときは「ダンス スタート」を おしてね。'; ui(); draw(); }
  function finish() {
    const r = st.run; if (!r) return;
    const s = stats(r.offs), max = r.notes.length * K.P[0], ratio = max ? r.pts / max : 0;
    const stars = ratio >= 0.8 ? 3 : ratio >= 0.45 ? 2 : 1;
    const res = { mode: r.mode, bpm: r.bpm, level: r.level, cnt: Object.assign({}, r.cnt), pts: r.pts, max, n: r.notes.length, offs: r.offs.slice(), mean: s.mean, sd: s.sd, hits: s.n, stars, maxCombo: r.maxCombo, noriMax: r.noriMax, empty: r.empty, best: false };
    if (r.mode === 'game') { const key = 'L' + r.level; if (!(st.best[key] >= r.pts)) { st.best[key] = r.pts; res.best = r.pts > 0; try { localStorage.setItem('dr_best', JSON.stringify(st.best)); } catch (_) {} } }
    st.last = res; st.run = null;
    st.msg = r.mode === 'lab' ? '🔬 じっけん おわり！ 下の ③ の 図を 見てね。' : '🎉 おつかれさま！ さいごまで おどれたね。';
    setPose('hands', 1, 1400); st.happy = now() + 1600; confetti(0.5, 0.3, RM ? 14 : 60);
    ui(); drawHist(); kick();
  }
  function setPose(type, amp, dur) { st.pose = { type, amp: clamp(amp, 0.2, 1), t0: now(), dur: dur || 520 }; }
  function pop(text, k) { st.pop = { text, k, t0: now() }; }
  function moveOf(r, n, lane) { if (!r || r.L === 1) return CYCLE[n ? Math.floor(n.b / 4) % 3 : (lane || 0) % 3]; return MOVE[KIND[r.L][n ? n.lane : lane]]; }
  function confetti(x, y, n) { const cols = ['#ff7eb6', '#ffd166', '#5ad1e6', '#b6f09c', '#ffffff', '#c9b8ff']; for (let i = 0; i < n && st.fx.length < 240; i++) { const a = -Math.PI / 2 + (rnd() - 0.5) * 2.4, v = 0.35 + rnd() * 0.75; st.fx.push({ k: 'c', x: x + (rnd() - 0.5) * 0.3, y, vx: Math.cos(a) * v * 0.5, vy: Math.sin(a) * v, r: rnd() * TAU, vr: (rnd() - 0.5) * 9, col: cols[Math.floor(rnd() * cols.length)], life: 0, max: 1.3 + rnd() * 0.9, sz: 0.012 + rnd() * 0.012 }); } }
  function tap(lane, tms) {
    const r = st.run; st.press[lane] = 1;
    if (!r) { setPose(CYCLE[lane % 3], 0.45); return null; }
    const tr = tms - r.t0; let best = null, bd = 1e9;
    for (const n of r.notes) { if (n.t - tr > K.W[2]) break; if (n.s !== 0) continue; if (r.L > 1 && n.lane !== lane) continue; const d = Math.abs(tr - n.t); if (d < bd) { bd = d; best = n; } }
    if (!best || bd > K.W[2]) { r.empty++; setPose(moveOf(r, null, lane), 0.3); return null; }
    const d = tr - best.t, j = judge(d);
    best.s = 1; best.off = d; r.offs.push(d); r.cnt[j.k]++; r.pts += j.pts; st.combo++; r.maxCombo = Math.max(r.maxCombo, st.combo);
    st.nori = clamp(st.nori + j.nori, 0, 100); r.noriMax = Math.max(r.noriMax, st.nori);
    const base = j.k === 'perfect' ? 1 : j.k === 'good' ? 0.72 : 0.45;
    let mv = moveOf(r, best, lane); if (r.L === 2 && st.combo > 0 && st.combo % 8 === 0) mv = 'spin';
    setPose(mv, base * (0.45 + 0.55 * st.nori / 100), Math.min(620, r.bs * 0.85));
    if (j.k === 'perfect') st.happy = now() + 500;
    const cn = (j.k === 'perfect' ? 9 : j.k === 'good' ? 5 : 2) * (0.4 + 1.6 * st.nori / 100);
    confetti(0.5, 0.2, Math.round(RM ? cn / 3 : cn));
    st.fx.push({ k: 'r', lane: r.L > 1 ? best.lane : 0, L: r.L, life: 0, max: 0.35, col: JC[j.k] });
    pop(r.mode === 'lab' ? (d < 0 ? Math.round(-d) + 'ミリ秒 はやい' : Math.round(d) + 'ミリ秒 おそい') : j.label, j.k);
    blip(j.k);
    return Object.assign({ off: d }, j);
  }
  function update(dt) {
    const r = st.run;
    if (r) {
      const tr = now() - r.t0;
      for (const n of r.notes) { if (n.t > tr) break; if (n.s === 0 && tr > n.t + K.W[2]) { n.s = 2; r.cnt.miss++; st.combo = 0; st.nori = clamp(st.nori - K.NORI[3], 0, 100); if (r.mode !== 'lab') pop(DON[r.cnt.miss % DON.length], 'miss'); } }
      audio(r, tr);
      if (tr > r.NB * r.bs + 500) finish();
    }
    for (let i = st.fx.length - 1; i >= 0; i--) { const p = st.fx[i]; p.life += dt; if (p.k === 'c') { p.vy += 1.5 * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.r += p.vr * dt; } if (p.life > p.max) st.fx.splice(i, 1); }
    for (let i = 0; i < 3; i++) st.press[i] = Math.max(0, st.press[i] - dt * 5);
    if (st.pose && now() - st.pose.t0 > st.pose.dur) st.pose = null;
    if (st.pop && now() - st.pop.t0 > 700) st.pop = null;
  }

  // ---------- 絵 ----------
  function fit(c) { const r = c.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1), w = Math.max(10, Math.round(r.width)), h = Math.max(10, Math.round(r.height));
    if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [w, h, g]; }
  function shape(g, kind, x, y, r, fill, stroke, lw) {
    g.beginPath();
    if (kind === 'up') { g.moveTo(x, y - r); g.lineTo(x + r * 0.95, y + r * 0.05); g.lineTo(x + r * 0.42, y + r * 0.05); g.lineTo(x + r * 0.42, y + r * 0.92); g.lineTo(x - r * 0.42, y + r * 0.92); g.lineTo(x - r * 0.42, y + r * 0.05); g.lineTo(x - r * 0.95, y + r * 0.05); g.closePath(); }
    else g.arc(x, y, r * (kind === 'spin' ? 0.92 : 0.86), 0, TAU);
    if (fill) { g.fillStyle = fill; g.fill(); }
    if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw || 2; g.lineJoin = 'round'; g.stroke(); }
    if (kind === 'spin') { g.strokeStyle = stroke || '#1f1d47'; g.lineWidth = Math.max(2, r * 0.16); g.lineCap = 'round'; g.beginPath(); g.arc(x, y, r * 0.48, -Math.PI * 0.15, Math.PI * 1.25); g.stroke();
      const ax = x + r * 0.48 * Math.cos(-Math.PI * 0.15), ay = y + r * 0.48 * Math.sin(-Math.PI * 0.15); g.beginPath(); g.moveTo(ax - r * 0.26, ay - r * 0.08); g.lineTo(ax + r * 0.02, ay + r * 0.02); g.lineTo(ax + r * 0.1, ay - r * 0.3); g.stroke(); }
  }
  function drawChar(g, cx, fy, S, bph, running) {
    const ps = st.pose, p = ps ? clamp((now() - ps.t0) / ps.dur, 0, 1) : 0, amp = ps ? ps.amp : 0, type = ps ? ps.type : '';
    const bob = running ? Math.sin(bph * TAU) : 0, sw = Math.sin(Math.PI * p);
    const jy = type === 'jump' ? -S * 1.25 * amp * sw : 0;
    const arm = type === 'hands' ? amp * sw : type === 'jump' ? 0.55 * amp * sw : type === 'spin' ? 0.35 * amp * sw : 0.1 + 0.08 * bob;
    let sx = 1, tilt = 0;
    if (type === 'spin') { if (RM) tilt = 0.18 * amp * Math.sin(TAU * p); else sx = Math.cos(TAU * p * (amp > 0.75 ? 2 : 1)); }
    if (Math.abs(sx) < 0.1) sx = sx < 0 ? -0.1 : 0.1;
    const sq = 1 + 0.035 * bob - (type === 'jump' ? 0.06 * amp * Math.cos(TAU * p) : 0);
    const happy = now() < st.happy;
    g.fillStyle = 'rgba(15,10,50,' + (0.35 * (1 + jy / (S * 3))).toFixed(3) + ')'; g.beginPath(); g.ellipse(cx, fy + S * 0.04, S * 0.74 * (1 + jy / (S * 4)), S * 0.14, 0, 0, TAU); g.fill();
    g.save(); g.translate(cx, fy + jy);
    g.lineCap = 'round'; g.strokeStyle = '#3b2f7a'; g.lineWidth = S * 0.17;
    for (const s of [-1, 1]) { const lift = type === 'jump' ? S * 0.14 * amp * sw : 0; g.beginPath(); g.moveTo(s * S * 0.26, -S * 0.4); g.lineTo(s * S * (0.3 + 0.06 * amp * sw), -S * 0.06 - lift); g.stroke();
      g.fillStyle = '#ffd166'; g.beginPath(); g.ellipse(s * S * (0.36 + 0.06 * amp * sw), -S * 0.03 - lift, S * 0.2, S * 0.1, 0, 0, TAU); g.fill(); }
    g.translate(0, -S * 0.3); g.rotate(tilt); g.scale(sx, sq);
    const by = -S * 0.62, rx = S * 0.72, ry = S * 0.78;
    g.strokeStyle = '#ff8f6b'; g.lineWidth = S * 0.17;
    for (const s of [-1, 1]) { const th = (50 - 125 * clamp(arm, 0, 1)) * Math.PI / 180, x0 = s * rx * 0.86, y0 = by - S * 0.08, x1 = x0 + s * Math.cos(th) * S * 0.6, y1 = y0 + Math.sin(th) * S * 0.6;
      g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); g.fillStyle = '#ffe3d1'; g.beginPath(); g.arc(x1, y1, S * 0.12, 0, TAU); g.fill(); }
    const gr = g.createLinearGradient(0, by - ry, 0, by + ry); gr.addColorStop(0, '#ffa07a'); gr.addColorStop(1, '#ff6f61');
    g.fillStyle = gr; g.beginPath(); g.ellipse(0, by, rx, ry, 0, 0, TAU); g.fill();
    if (sx > 0) {
      g.fillStyle = '#ffe9dc'; g.beginPath(); g.ellipse(0, by + ry * 0.38, rx * 0.56, ry * 0.42, 0, 0, TAU); g.fill();
      g.fillStyle = 'rgba(255,120,150,.55)'; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(s * S * 0.4, by - S * 0.02, S * 0.1, S * 0.065, 0, 0, TAU); g.fill(); }
      g.strokeStyle = '#2a1f4f'; g.fillStyle = '#2a1f4f'; g.lineWidth = S * 0.055;
      for (const s of [-1, 1]) { const ex = s * S * 0.24, ey = by - S * 0.2; g.beginPath(); if (happy) { g.arc(ex, ey + S * 0.03, S * 0.09, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); } else { g.arc(ex, ey, S * 0.085, 0, TAU); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(ex + S * 0.025, ey - S * 0.03, S * 0.028, 0, TAU); g.fill(); g.fillStyle = '#2a1f4f'; } }
      g.beginPath(); if (happy) { g.arc(0, by + S * 0.0, S * 0.15, 0, Math.PI); g.closePath(); g.fillStyle = '#7a1f3d'; g.fill(); } else { g.arc(0, by - S * 0.02, S * 0.15, Math.PI * 0.15, Math.PI * 0.85); g.stroke(); }
    }
    const lv = 0.12 * bob + (type ? 0.3 * amp * Math.sin(TAU * p) : 0);
    g.strokeStyle = '#3f9d5a'; g.lineWidth = S * 0.06; g.beginPath(); g.moveTo(0, by - ry + S * 0.03); g.quadraticCurveTo(S * 0.05 * lv * 6, by - ry - S * 0.14, S * 0.12 * lv * 3, by - ry - S * 0.26); g.stroke();
    g.fillStyle = '#6fd08c'; for (const s of [-1, 1]) { g.save(); g.translate(S * 0.12 * lv * 3, by - ry - S * 0.26); g.rotate(s * (0.7 + lv)); g.beginPath(); g.ellipse(S * 0.16, 0, S * 0.17, S * 0.085, 0, 0, TAU); g.fill(); g.restore(); }
    g.restore();
  }
  function draw() {
    const [w, h, g] = fit(cv), sh = h * 0.56, r = st.run, tr = r ? now() - r.t0 : 0, bs = r ? r.bs : beatSec(st.bpm) * 1000, bph = r ? tr / bs : 0;
    const L = r ? r.L : (st.level === 1 ? 1 : st.level), kinds = KIND[L], fy = sh * 0.86;
    let gr = g.createLinearGradient(0, 0, 0, sh); gr.addColorStop(0, '#231f5a'); gr.addColorStop(1, '#4a3f9a'); g.fillStyle = gr; g.fillRect(0, 0, w, sh);
    g.fillStyle = '#5c4fc4'; g.beginPath(); g.ellipse(w / 2, fy, w * 0.47, sh * 0.13, 0, 0, TAU); g.fill();
    g.fillStyle = '#7566de'; g.beginPath(); g.ellipse(w / 2, fy - sh * 0.012, w * 0.4, sh * 0.095, 0, 0, TAU); g.fill();
    // ライト：のりメーターで 1〜6本。明るさは2拍かけてゆっくり変わる（点めつはしない）
    const nL = 1 + Math.min(5, Math.floor(st.nori / 20)), LX = [0.5, 0.2, 0.8, 0.35, 0.65, 0.07], LC = ['255,224,138', '255,126,182', '90,209,230', '182,240,156', '201,184,255', '255,255,255'];
    for (let i = 0; i < nL; i++) { const x0 = w * LX[i], swy = Math.sin(now() / 1000 * 0.5 + i * 1.7) * w * 0.05, al = 0.13 + (r ? 0.04 * Math.sin(Math.PI * bph + i) : 0);
      const lg = g.createLinearGradient(0, 0, 0, fy); lg.addColorStop(0, 'rgba(' + LC[i] + ',' + (al + 0.05).toFixed(3) + ')'); lg.addColorStop(1, 'rgba(' + LC[i] + ',0.02)');
      g.fillStyle = lg; g.beginPath(); g.moveTo(x0 - w * 0.015, 0); g.lineTo(x0 + w * 0.015, 0); g.lineTo(x0 + swy + w * 0.11, fy); g.lineTo(x0 + swy - w * 0.11, fy); g.closePath(); g.fill(); }
    // かざりの電球：のりメーターのぶんだけ、ともる
    const NBU = 12, lit = Math.round(st.nori / 100 * NBU);
    g.strokeStyle = 'rgba(255,255,255,.25)'; g.lineWidth = 1.2; g.beginPath(); for (let i = 0; i <= 24; i++) { const u = i / 24, x = w * (0.02 + 0.96 * u), y = sh * (0.035 + 0.05 * Math.sin(Math.PI * u)); i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke();
    for (let i = 0; i < NBU; i++) { const u = (i + 0.5) / NBU, x = w * (0.02 + 0.96 * u), y = sh * (0.045 + 0.05 * Math.sin(Math.PI * u)); g.fillStyle = i < lit ? 'rgb(' + LC[i % 5] + ')' : 'rgba(255,255,255,.22)'; g.beginPath(); g.arc(x, y, Math.max(2.5, w * 0.009), 0, TAU); g.fill(); }
    // 拍の輪（1拍に1回・うすい色）
    if (r && tr > -K.CIN * bs) { const f = bph - Math.floor(bph); g.strokeStyle = 'rgba(255,255,255,' + (0.22 * (1 - f)).toFixed(3) + ')'; g.lineWidth = 2; g.beginPath(); g.ellipse(w / 2, fy, w * (0.2 + 0.22 * f), sh * (0.05 + 0.06 * f), 0, 0, TAU); g.stroke(); }
    if (st.nori >= 80) { g.fillStyle = 'rgba(255,224,138,.95)'; g.font = '800 ' + Math.max(13, w * 0.04) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('★ ノリノリ！ ★', w / 2, sh * 0.955); }
    drawChar(g, w / 2, fy, Math.min(w * 0.17, sh * 0.26), bph, !!r && tr > -K.CIN * bs);
    // 紙ふぶき
    for (const p of st.fx) { if (p.k !== 'c') continue; const a = clamp(1 - p.life / p.max, 0, 1); g.save(); g.globalAlpha = a; g.translate(p.x * w, p.y * sh + p.life * 0); g.rotate(p.r); g.fillStyle = p.col; g.fillRect(-p.sz * w, -p.sz * w * 0.5, p.sz * w * 2, p.sz * w); g.restore(); }
    // 判定のことば
    if (st.pop) { const q = clamp((now() - st.pop.t0) / 700, 0, 1); g.globalAlpha = 1 - q * q; g.font = '800 ' + Math.max(16, w * 0.058) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 4; g.strokeStyle = 'rgba(24,20,66,.85)'; g.lineJoin = 'round';
      const y = sh * 0.33 - q * sh * 0.05; g.strokeText(st.pop.text, w / 2, y); g.fillStyle = JC[st.pop.k] || '#fff'; g.fillText(st.pop.text, w / 2, y); g.globalAlpha = 1; }
    // かぞえ
    if (r && tr < 0) { const n = Math.min(K.CIN, Math.ceil(-tr / bs)); g.font = '800 ' + Math.max(40, w * 0.17) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 6; g.strokeStyle = 'rgba(24,20,66,.85)'; g.strokeText(String(n), w / 2, sh * 0.36); g.fillStyle = '#fff'; g.fillText(String(n), w / 2, sh * 0.36); }
    // 下：しるしの通り道
    g.fillStyle = '#1b1942'; g.fillRect(0, sh, w, h - sh);
    const yT = sh + (h - sh) * 0.66, y0 = sh + (h - sh) * 0.1, lw = w / L, R = Math.min(lw * 0.3, (h - sh) * 0.17), bf = r ? bph - Math.floor(bph) : 1;
    for (let i = 0; i < 4; i++) { const on = r && tr > -K.CIN * bs && (((Math.floor(bph) % 4) + 4) % 4) === i; g.fillStyle = on ? '#ffe08a' : 'rgba(255,255,255,.22)'; g.beginPath(); g.arc(w / 2 + (i - 1.5) * 22, sh + 12, on ? 6 : 4.5, 0, TAU); g.fill(); }
    for (let i = 0; i < L; i++) { const x = lw * (i + 0.5), kd = kinds[i];
      g.strokeStyle = 'rgba(255,255,255,.1)'; g.lineWidth = R * 1.9; g.lineCap = 'round'; g.beginPath(); g.moveTo(x, y0 + R); g.lineTo(x, yT); g.stroke();
      const pr = st.press[i], rr = R * (1.12 + 0.05 * (1 - bf) - 0.06 * pr);
      g.fillStyle = 'rgba(255,255,255,' + (0.08 + 0.16 * pr).toFixed(3) + ')'; g.beginPath(); g.arc(x, yT, rr, 0, TAU); g.fill(); g.strokeStyle = COL[kd]; g.lineWidth = 3.5; g.stroke();
      g.fillStyle = '#e9e5ff'; g.font = '800 ' + Math.max(12, Math.min(15, w * 0.036)) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(L === 1 ? 'ここで タップ！' : LABEL[kd], x, yT + rr + (h - yT - rr) * 0.5); }
    if (r) for (const n of r.notes) { const p = 1 - (n.t - tr) / (K.TRAVEL * bs); if (p < 0) break; if (n.s === 1 || p > 1.4) continue; const x = lw * ((r.L > 1 ? n.lane : 0) + 0.5), y = y0 + (yT - y0) * p; g.globalAlpha = n.s === 2 ? 0.3 : clamp(p * 4, 0, 1);
      shape(g, r.L === 1 ? ['dot', 'up', 'spin'][Math.floor(n.b / 4) % 3] : kinds[n.lane], x, y, R * 0.92, r.L === 1 ? COL[['dot', 'up', 'spin'][Math.floor(n.b / 4) % 3]] : COL[kinds[n.lane]], '#1b1942', 2.5); g.globalAlpha = 1; }
    for (const p of st.fx) { if (p.k !== 'r') continue; const q = p.life / p.max, x = w / p.L * (p.lane + 0.5); g.strokeStyle = p.col; g.globalAlpha = 1 - q; g.lineWidth = 3; g.beginPath(); g.arc(x, yT, R * (1.1 + 0.7 * q), 0, TAU); g.stroke(); g.globalAlpha = 1; }
    if (!r) { g.fillStyle = '#fff'; g.font = '800 ' + Math.max(13, Math.min(17, w * 0.042)) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(st.last ? 'もう1回 あそぶ？ ▶ スタートを おしてね' : '▶「ダンス スタート」を おしてね', w / 2, y0 + (yT - R - y0) * 0.45); }
  }
  function drawHist() {
    const c = $('drHist'), [w, h, g] = fit(c), res = st.last; g.clearRect(0, 0, w, h);
    const Lm = 30, Rm = 12, Tp = 20, B = 40, pw = w - Lm - Rm, ph = h - Tp - B, W = K.W[2], nb = Math.round(2 * W / K.BIN), X = ms => Lm + (ms + W) / (2 * W) * pw;
    g.font = '700 11px ' + FONT; g.textBaseline = 'middle';
    const bands = [[K.W[2], '#fde9f2'], [K.W[1], '#e3f6fa'], [K.W[0], '#fff3c9']];
    for (const [bw, col] of bands) { g.fillStyle = col; g.fillRect(X(-bw), Tp, X(bw) - X(-bw), ph); }
    const bins = new Array(nb).fill(0); if (res) for (const o of res.offs) { const i = clamp(Math.floor((o + W) / K.BIN), 0, nb - 1); bins[i]++; }
    const mx = Math.max(4, ...bins);
    for (let i = 0; i <= 2; i++) { const v = Math.round(mx * i / 2), y = Tp + ph - ph * (v / mx); g.strokeStyle = '#dcd7f3'; g.lineWidth = 1; g.beginPath(); g.moveTo(Lm, y); g.lineTo(w - Rm, y); g.stroke(); g.fillStyle = '#5b5687'; g.textAlign = 'right'; g.fillText(v + '回', Lm - 4, y); }
    for (let i = 0; i < nb; i++) { if (!bins[i]) continue; const x = X(-W + i * K.BIN), bw = pw / nb, bh = ph * bins[i] / mx; g.fillStyle = '#6d5bd0'; g.fillRect(x + 1, Tp + ph - bh, bw - 2, bh); }
    g.strokeStyle = '#3b2f7a'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(X(0), Tp - 4); g.lineTo(X(0), Tp + ph); g.stroke();
    g.fillStyle = '#3b2f7a'; g.textAlign = 'center'; g.textBaseline = 'top';
    for (const v of [-200, -100, 0, 100, 200]) g.fillText((v > 0 ? '+' : '') + v, X(v), Tp + ph + 5);
    g.textAlign = 'left'; g.fillText('← はやい', Lm, Tp + ph + 22); g.textAlign = 'right'; g.fillText('おそい →', w - Rm, Tp + ph + 22); g.textAlign = 'center'; g.fillText('ずれ（ミリ秒）', X(0), Tp + ph + 22);
    if (res && res.hits) { const xm = X(clamp(res.mean, -W, W)); g.fillStyle = '#e0457b'; g.beginPath(); g.moveTo(xm, Tp + 2); g.lineTo(xm - 6, Tp - 9); g.lineTo(xm + 6, Tp - 9); g.closePath(); g.fill(); g.textBaseline = 'middle'; g.textAlign = xm > w * 0.7 ? 'right' : 'left'; g.fillText('平均', xm + (xm > w * 0.7 ? -9 : 9), Tp - 5); }
    else { g.fillStyle = '#5b5687'; g.textBaseline = 'middle'; g.textAlign = 'center'; g.font = '700 13px ' + FONT; g.fillText('まだ きろくが ありません', Lm + pw / 2, Tp + ph / 2); }
    const el = $('drHistNote');
    if (!res) el.textContent = '「じっけんモード」か ゲームを 1回 あそぶと、ここに ずれの 図が 出ます。';
    else if (!res.hits) el.textContent = 'タップが 1回も 合いませんでした（わくから ' + W + 'ミリ秒より はなれた タップは 数えません）。もう1回 ためしてみましょう。';
    else { const m = Math.round(res.mean), s = Math.round(res.sd); el.textContent = (res.mode === 'lab' ? '🔬 じっけん' : '🎵 ゲーム') + '（' + res.bpm + ' BPM＝1拍 ' + Math.round(beatSec(res.bpm) * 1000) + 'ミリ秒）：合ったタップ ' + res.hits + '回。平均のずれ ' + (m > 0 ? '+' : '') + m + 'ミリ秒（' + (m < -5 ? '早め' : m > 5 ? '遅め' : 'ほぼまん中') + '）、ばらつき（標準偏差）' + s + 'ミリ秒。色のおびは、内がわから「ぴったり・いいね・おしい」のはば（設定）です。'; }
  }
  function drawBpm() {
    const c = $('drBpm'), [w, h, g] = fit(c), b = +$('bS').value, s = beatSec(b), Lm = 16, Rm = 16, pw = w - Lm - Rm, y = h * 0.42, T = 4;
    g.clearRect(0, 0, w, h); g.strokeStyle = '#d9d3f5'; g.lineWidth = 2; g.beginPath(); g.moveTo(Lm, y); g.lineTo(w - Rm, y); g.stroke();
    g.font = '700 11px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'top'; g.fillStyle = '#5b5687';
    for (let i = 0; i <= T; i++) { const x = Lm + pw * i / T; g.strokeStyle = '#e7e2fb'; g.lineWidth = 1; g.beginPath(); g.moveTo(x, 8); g.lineTo(x, h - 22); g.stroke(); g.fillText(i + '秒', x, h - 18); }
    const n = Math.floor(T / s + 1e-9), rr = clamp(pw / (T / s) * 0.36, 2.5, 8);
    for (let i = 0; i <= n; i++) { g.fillStyle = i % 4 === 0 ? '#ff7eb6' : '#6d5bd0'; g.beginPath(); g.arc(Lm + pw * (i * s) / T, y, rr, 0, TAU); g.fill(); }
    $('bST').textContent = b + ' BPM';
    $('bNote').textContent = '60 ÷ ' + b + ' ＝ 1拍 ' + s.toFixed(3) + '秒（' + Math.round(s * 1000) + 'ミリ秒）。10秒間に ' + (b / 6).toFixed(1) + '拍。図は 4秒間の拍です（まる1つが1拍）。';
  }

  // ---------- 表示 ----------
  function ui() {
    const r = st.run, res = st.last, c = r ? r.cnt : res ? res.cnt : { perfect: 0, good: 0, ok: 0, miss: 0 }, pts = r ? r.pts : res ? res.pts : 0;
    $('drPts').textContent = pts; $('drCombo').textContent = r && st.combo >= 2 ? st.combo + 'れんぞく！' : ''; $('drNori').style.width = st.nori + '%';
    $('rP').textContent = c.perfect; $('rG').textContent = c.good; $('rO').textContent = c.ok; $('rM').textContent = c.miss;
    $('rPS').textContent = K.P[0] + 'てん（' + K.W[0] + 'ミリ秒まで）'; $('rGS').textContent = K.P[1] + 'てん（' + K.W[1] + 'ミリ秒まで）'; $('rOS').textContent = K.P[2] + 'てん（' + K.W[2] + 'ミリ秒まで）';
    for (const b of $('drBpmChips').querySelectorAll('button')) { const on = +b.dataset.bpm === st.bpm; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); b.disabled = !!r; }
    for (const b of $('drLvChips').querySelectorAll('button')) { const on = +b.dataset.lv === st.level; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); b.disabled = !!r; }
    $('drStart').disabled = !!r; $('drLab').disabled = !!r; $('drStop').disabled = !r;
    $('drStat').textContent = st.msg || 'はやさ：' + st.bpm + ' BPM（1拍 ' + beatSec(st.bpm).toFixed(2) + '秒）・むずかしさ：' + LVN[st.level] + '。じゅんびが できたら スタート！';
    const nt = $('drNote');
    if (r) nt.textContent = r.mode === 'lab' ? '🔬 じっけん中… おわると、③ に ずれの 図が 出ます。' : '🎵 おどっています… まちがえても、てんは へりません。';
    else if (!res) nt.textContent = 'まだ おどっていません。「ダンス スタート」を おしてみましょう。';
    else if (res.mode === 'lab') nt.textContent = '🔬 じっけんの けっか：' + res.n + '拍のうち ' + res.hits + '回 合いました。くわしくは ③ の 図へ。';
    else nt.textContent = '⭐'.repeat(res.stars) + ' ダンスポイント ' + res.pts + 'てん（' + res.max + 'てん中・設定のめやす）。いちばん つづいたのは ' + res.maxCombo + 'れんぞく。' + (res.best ? '🏅 ベストきろく！ ' : (st.best['L' + res.level] ? 'ベストは ' + st.best['L' + res.level] + 'てん。' : '')) + (res.stars === 3 ? 'ノリノリの ダンスでした！' : res.stars === 2 ? 'いい リズム！ つぎは もっと あうかも。' : 'さいごまで おどれたね！ もう1回 やってみよう。');
  }
  let lastPts = -1, lastCombo = -1, lastNori = -1, lastCnt = '';
  function hud() { const r = st.run; if (!r) return; const cs = r.cnt.perfect + ',' + r.cnt.good + ',' + r.cnt.ok + ',' + r.cnt.miss; if (r.pts !== lastPts || st.combo !== lastCombo || st.nori !== lastNori || cs !== lastCnt) { lastPts = r.pts; lastCombo = st.combo; lastNori = st.nori; lastCnt = cs; $('drPts').textContent = r.pts; $('drCombo').textContent = st.combo >= 2 ? st.combo + 'れんぞく！' : ''; $('drNori').style.width = st.nori + '%'; $('rP').textContent = r.cnt.perfect; $('rG').textContent = r.cnt.good; $('rO').textContent = r.cnt.ok; $('rM').textContent = r.cnt.miss; } }

  // ---------- ループ ----------
  let raf = 0, lt = 0;
  function frame(t) { raf = 0; const dt = Math.min(0.05, lt ? (t - lt) / 1000 : 0.016); lt = t; update(dt); hud(); draw(); if (st.run || st.fx.length || st.pose || st.pop || st.press.some(v => v > 0) || now() < st.happy) raf = requestAnimationFrame(frame); else lt = 0; }
  function kick() { if (!raf && fake === null) raf = requestAnimationFrame(frame); }

  // ---------- 入力 ----------
  const lanesNow = () => st.run ? st.run.L : (st.level === 1 ? 1 : st.level);
  cv.addEventListener('pointerdown', e => { const b = cv.getBoundingClientRect(), L = lanesNow(), lane = clamp(Math.floor((e.clientX - b.left) / b.width * L), 0, L - 1);
    const pn = performance.now(), ts = (e.timeStamp > 0 && Math.abs(pn - e.timeStamp) < 250) ? e.timeStamp : pn; tap(lane, ts); kick(); });
  cv.addEventListener('contextmenu', e => e.preventDefault());
  document.addEventListener('keydown', e => {
    if (e.repeat || e.ctrlKey || e.metaKey || e.altKey) return; const tg = e.target, tn = tg && tg.tagName; if (tn === 'INPUT' || tn === 'TEXTAREA' || tn === 'SELECT') return;
    if (!st.run && document.activeElement !== cv) return;
    const k = e.key, L = lanesNow(); let lane = -1;
    if (k === 'ArrowLeft' || k === 'f' || k === 'F') lane = 0; else if (k === 'ArrowDown' || k === 'ArrowUp' || k === ' ') lane = L === 3 ? 1 : 0; else if (k === 'ArrowRight' || k === 'j' || k === 'J') lane = L - 1;
    if (lane < 0) return; if (L === 1) lane = 0; e.preventDefault();
    const pn = performance.now(), ts = (e.timeStamp > 0 && Math.abs(pn - e.timeStamp) < 250) ? e.timeStamp : pn; tap(lane, ts); kick();
  });
  $('drBpmChips').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || st.run) return; st.bpm = +b.dataset.bpm; st.msg = ''; $('bS').value = st.bpm; ui(); draw(); drawBpm(); });
  $('drLvChips').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || st.run) return; st.level = +b.dataset.lv; st.msg = ''; ui(); draw(); });
  $('drStart').addEventListener('click', () => { start('game'); try { cv.focus({ preventScroll: true }); } catch (_) {} });
  $('drLab').addEventListener('click', () => { start('lab'); try { cv.focus({ preventScroll: true }); } catch (_) {} });
  $('drStop').addEventListener('click', () => stop(false));
  $('drSnd').addEventListener('click', () => { const b = $('drSnd'); if (!st.snd) { if (!audioOn()) { b.textContent = '🔇 おとは つかえません'; return; } st.snd = true; master.gain.value = 0.5; tone(AC.currentTime + 0.01, 660, 0.08, 'sine', 0.12); } else { st.snd = false; if (master) master.gain.value = 0; }
    b.textContent = st.snd ? '🔊 おと：オン' : '🔇 おと：オフ'; b.setAttribute('aria-pressed', st.snd); });
  document.addEventListener('visibilitychange', () => { if (document.hidden && st.run) { stop(true); st.msg = 'べつの 画面に うつったので、とめました。もう1回「ダンス スタート」を おしてね。'; ui(); } });
  $('bS').addEventListener('input', drawBpm);

  // ---------- シェア ----------
  const shareText = () => { const r = st.last; if (!r) return 'リズムに合わせてタップすると、キャラがおどるダンスゲーム。自分のタップのずれ（ミリ秒）も図で見られます｜リズムでおどろう！ダンスゲーム';
    if (r.mode === 'lab') return r.bpm + ' BPM でタップのずれをはかりました。平均 ' + (r.mean > 0 ? '+' : '') + Math.round(r.mean) + 'ミリ秒・ばらつき ' + Math.round(r.sd) + 'ミリ秒（機械のおくれもふくむ、めやす）｜リズムでおどろう！ダンスゲーム';
    return '⭐'.repeat(r.stars) + ' ' + r.bpm + ' BPM・' + LVN[r.level] + 'で、ダンスポイント ' + r.pts + '点（' + r.max + '点中）！ ぴったり ' + r.cnt.perfect + '回｜リズムでおどろう！ダンスゲーム'; };
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { draw(); drawHist(); drawBpm(); }, 120); });
  ui(); draw(); drawHist(); drawBpm();

  // ---------- テスト用 ----------
  window.__t = {
    K, judge, beatSec, stats,
    build(mode, level) { const p = build(mode || 'game', level || 1); return { n: p.notes.length, L: p.L, NB: p.NB, notes: p.notes }; },
    // 1曲ぶんを、にせの時計で一気に進める。err＝ずれ（ミリ秒）の数・配列・関数、skip＝タップしないしるしの番号
    sim(o) { o = o || {}; if (raf) { cancelAnimationFrame(raf); raf = 0; lt = 0; } st.bpm = o.bpm || 100; st.level = o.level || 1; fake = 1000; start(o.mode || 'game'); const r = st.run, ns = r.notes.slice(), skip = o.skip || [];
      const E = i => typeof o.err === 'function' ? o.err(i) : Array.isArray(o.err) ? (o.err[i % o.err.length] || 0) : (o.err || 0);
      ns.forEach((n, i) => { if (skip.indexOf(i) >= 0) return; fake = r.t0 + n.t + E(i); update(0); tap(n.lane, fake); });
      fake = r.t0 + r.NB * r.bs + 501; update(0); fake = null; st.fx.length = 0; st.pose = null; st.pop = null; ui(); draw(); drawHist(); return st.last; },
    begin(mode, t) { fake = t === undefined ? 1000 : t; start(mode || 'game'); return this.s; },
    at(ms) { fake = st.run.t0 + ms; update(0); draw(); return this.s; },
    tap(lane, ms) { if (ms !== undefined && st.run) fake = st.run.t0 + ms; const j = tap(lane || 0, now()); draw(); return j; },
    end() { fake = null; stop(true); st.fx.length = 0; st.pose = null; st.pop = null; draw(); return this.s; },
    set(o) { if (o.bpm) st.bpm = o.bpm; if (o.level) st.level = o.level; if (o.nori !== undefined) st.nori = o.nori; st.msg = ''; ui(); draw(); return this.s; },
    lightsPerSec(bpm) { return { beatCue: bpm / 60, stageLight: bpm / 120 }; },
    get s() { const r = st.run; return { bpm: st.bpm, level: st.level, running: !!r, mode: r ? r.mode : null, L: lanesNow(), notes: r ? r.notes.length : 0, cnt: r ? Object.assign({}, r.cnt) : null, pts: r ? r.pts : null, nori: st.nori, combo: st.combo, lights: 1 + Math.min(5, Math.floor(st.nori / 20)), fx: st.fx.length, pose: st.pose ? st.pose.type : null, snd: st.snd, audio: !!AC, last: st.last, best: st.best, reducedMotion: RM, raf: !!raf, share: shareText(), stat: $('drStat').textContent, note: $('drNote').textContent, hist: $('drHistNote').textContent, bpmNote: $('bNote').textContent }; },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    og_t = OG_T.replace("\n", "")
    ld_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": url, "description": DESC,
              "applicationCategory": "GameApplication", "operatingSystem": "Any", "inLanguage": "ja", "isAccessibleForFree": True,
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
    <p class="dr-note" style="font-weight:400">{esc(NOTE)}</p>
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
    for b in K["BPM"]:
        print(f"  {b} BPM: 1拍 {beat_sec(b):.3f}秒  1曲 約{SONG_SEC[b]:.1f}秒")
    print("  しるしの数:", N_NOTES, " 拍のあいず 最大", LIGHT_HZ, "回/秒")
