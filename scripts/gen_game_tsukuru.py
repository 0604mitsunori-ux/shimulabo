# -*- coding: utf-8 -*-
"""ゲームを作るページ「とびら工房」（2026-12-22・リクエスト「ゲームを作る」「ゲーム」）
   sims/game-tsukuru/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_game_tsukuru.py
   横に走ってジャンプするゲームを、部品を置いて自分で作り、URLの # のうしろに入れて友だちに送れる。通信・サーバーなし。
   CORE = 動きの計算（1秒60コマ）・見本10面・CPUの試し遊び（道さがし＋押すタイミングのずれ）・あいことば。node でも動く
   ART  = 3つの世界の絵（切り紙の森・おかしの台所・よるの海）と主人公。すべてコードでかいたオリジナル
   GAME = 画面・そうさ・音・つくる／しらべる／送る・実験2つ・テスト用 window.__t
   重力・ジャンプの高さ・速さ・CPUのずれの大きさは、このページで決めた設定（めやす）。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "game-tsukuru"
NAME = "ゲームを作ろう！ジャンプゲーム工作室"
CAT = "あそぶ・実験"
REQS = ["ゲームを作る", "ゲーム"]   # 読者のリクエスト（原文のまま）
TITLE = "ゲームを作ろう！自分で作ったジャンプゲームを友だちに送れる無料ページ｜シミュラボ"
DESC = ("床・穴・ばね・動く床・てきを指で置くだけで、走ってジャンプするゲームが作れる無料ページ。登録もアプリもいりません。"
        "クリアできるかどうかは、CPUが本物の動きの計算で試し遊び。できたゲームはリンクで友だちに送れます。"
        "とべる穴の幅が決まる放物線の実験と、「おもしろい難しさ」の実験つき。")
OG_T = "ゲームを作って\n友だちに送ろう"
OG_D = "指で部品を置くだけで、ジャンプゲームができる。クリアできるかはCPUが100人で試し遊び。リンクで友だちに送れます。"
H1 = "ゲームを作ろう！<br>ジャンプゲーム工作室"
LEAD = "部品を指で置けば、もう遊べる。できたゲームは、リンクで友だちに送れます。"
NOTE = ("「ゲームを作る」「ゲーム」という2つのリクエストにこたえて作りました。世界・キャラクター・部品・音は、すべてこのページのオリジナルです。"
        "重力・速さ・CPUの上手さなどの数字は、このページで決めた設定（めやす）です。")
PW = .6


def air(g, h): return 2 * math.sqrt(2 * h / g)
def reach(g, h, v): return v * air(g, h) + PW


def para_svg():   # 重力をかえた3本の放物線（ジャンプの高さと速さは同じ）
    s, x0, y0 = 62, 40, 232
    o = ['<svg viewBox="0 0 640 290" role="img" aria-label="重力が30・15・60のときの、ジャンプの放物線のちがい" style="width:100%;height:auto;background:#fffdf8;border:1px solid #e2ded4;border-radius:8px">']
    o.append(f'<rect x="0" y="{y0}" width="640" height="58" fill="#b27440"/><rect x="0" y="{y0}" width="640" height="7" fill="#4f9358"/>')
    for g, c, dy in ((15, "#2c6b86", 0), (30, "#c4442b", 0), (60, "#a97a24", 0)):
        T, h, v = air(g, 2.6), 2.6, 5.2
        v0 = math.sqrt(2 * g * h)
        P = " ".join(f"{x0 + v * T * i / 40 * s:.1f},{y0 - (v0 * T * i / 40 - g * (T * i / 40) ** 2 / 2) * s:.1f}" for i in range(41))
        o.append(f'<polyline points="{P}" fill="none" stroke="{c}" stroke-width="4"/><text x="{x0 + v * T * s - 4:.0f}" y="{y0 + 36}" font-size="21" font-weight="700" fill="#fff" text-anchor="end">{v * T:.1f}</text>')
    o.append('<text x="330" y="34" font-size="21" font-weight="700" fill="#a97a24">重力60</text><text x="430" y="34" font-size="21" font-weight="700" fill="#c4442b">重力30</text><text x="530" y="34" font-size="21" font-weight="700" fill="#2c6b86">重力15</text><text x="622" y="268" font-size="19" fill="#fff" text-anchor="end">とんだ距離（マス）</text></svg>')
    return "".join(o)


def reach_table():
    rows = [("ふつう", 30, 2.6, 5.2), ("ジャンプの高さを 2倍", 30, 5.2, 5.2), ("重力を 半分", 15, 2.6, 5.2), ("重力を 4分の1", 7.5, 2.6, 5.2), ("走る速さを 2倍", 30, 2.6, 10.4)]
    b = "".join(f"<tr><td>{n}</td><td>{air(g, h):.2f}秒</td><td><b>{reach(g, h, v):.1f}マス</b></td></tr>" for n, g, h, v in rows)
    return f'<div class="tbl-scroll gt-tb"><table><thead><tr><th>変えたもの</th><th>空中の時間</th><th>とべる穴</th></tr></thead><tbody>{b}</tbody></table></div><p>「ふつう」は、ジャンプの高さ 2.6マス、重力 30マス/秒²、走る速さ 5.2マス/秒です。</p>'


def lab_table():   # node で計算した値（CORE の lab・各60回・ふつうの設定）
    rows = [(2.0, 100, 100, 100), (3.0, 100, 100, 100), (3.5, 97, 100, 87), (4.0, 70, 100, 42), (4.25, 47, 100, 23), (4.5, 27, 98, 3), (4.75, 8, 88, 0)]
    b = "".join(f"<tr><td>{a} マス</td><td>{x}%</td><td>{y}%</td><td>{z}%</td></tr>" for a, x, y, z in rows)
    return f'<div class="tbl-scroll gt-tb"><table><thead><tr><th>穴の幅</th><th>はじめて</th><th>なれた人</th><th>はじめて・<br>手助けなし</th></tr></thead><tbody>{b}</tbody></table></div>'


def const_table():
    rows = [("重力", "30 マス/秒²（10〜56の7段階）"), ("ジャンプの高さ", "2.6 マス（1.3〜4.7の7段階）"), ("走る速さ", "5.2 マス/秒（3〜8.8の7段階）"),
            ("体の大きさ", "幅 0.6 マス・高さ 0.86 マス"), ("落ちた直後の ゆうよ", "5コマ（およそ0.08秒）"), ("早押しの受け付け", "7コマ（およそ0.12秒）"),
            ("短く押したとき", "はなした瞬間に、上へ進む速さを 0.45倍にする"), ("動く床・てきの くり返し", "4秒で1回"),
            ("CPUの押すタイミングのずれ", "はじめての人役 0.07秒・なれた人役 0.03秒（ばらつきの大きさ＝標準偏差）")]
    return '<div class="tbl-scroll gt-tb w"><table><thead><tr><th>項目</th><th>設定（めやす）</th></tr></thead><tbody>' + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in rows) + "</tbody></table></div>"


FAQ = [
    ("作ったゲームは、どうやって友だちに送りますか？",
     "ステージがクリアできると分かったら、「友だちに送る」のボタンが使えます。おすと、ゲームの入ったリンクを送れます。友だちは、リンクを開くだけで遊べます。会員登録も、アプリもいりません。"),
    ("リンクには、何が入っていますか？",
     "床や てきの場所、重力などのきまり、えらんだ名前の言葉、記録のタイムだけです。リンクの「#」よりうしろに、短い文字にして入れています。あなたの本名や場所は入りません。ステージをサーバーに保存することもありません。"),
    ("自分で考えた名前を付けられますか？",
     "3つの言葉をえらんで組み合わせます。全部で 4,096 とおりです。自由に書けるようにすると、いやな言葉が送られてしまうかもしれないので、えらぶ形にしました。"),
    ("CPUが「ゴールできなかった」と言ったら、ぜったいにクリアできないのですか？",
     "そうとはかぎりません。CPUは、0.08秒ごとにそうさを変えながら、行ける所をさがしています。調べる数にも上限があります。とても細かいタイミングの道は、見落とすことがあります。自分でクリアできれば、そのステージも送れます。"),
    ("作った作品は、消えることがありますか？",
     "作品だなは、この端末のブラウザの中だけにあります。ブラウザのデータを消すと、いっしょに消えます。大事な作品は、リンクをコピーして、とっておきましょう。"),
    ("片手でも遊べますか？",
     "はい。「1本指モード」にすると、自動で右へ走ります。ジャンプは、画面のどこをおしてもできます。動く床を待つときは、左のボタンをおしている間、止まれます。"),
    ("プログラミングができなくても、作れますか？",
     "作れます。部品を置くだけです。「ゲームの中をのぞく」を見ると、ゲームが「くり返し」と「もし〜なら」でできていることも分かります。"),
]
REL = [("houbutsu-undou", "🏀", "放物運動 シミュレーター"), ("minna-de-game", "🎲", "みんなでゲーム 1つの画面で2〜8人"), ("race-game", "🏁", "みんなと対戦できるレースゲーム"),
       ("maze-ai", "🧭", "迷路をとくAI"), ("gakkou-tsukuru", "🏫", "学校をつくろう"), ("trampoline-jump", "🤸", "トランポリン シミュレーター")]
QUIZ = [
    ("問1　重力を4分の1にすると、空中にいる時間は何倍？（ジャンプの高さは同じ）", "<b>2倍</b>。時間は √(1÷重力) に比例します。4分の1なら、√4＝2倍です。"),
    ("問2　走る速さを2倍にすると、とべる穴の幅は？", "<b>ほぼ2倍</b>。空中の時間は変わらず、その間に進む距離が2倍になります。体の幅の分だけは、変わりません。"),
    ("問3　「足が床についているなら」という条件をはずすと、どうなる？", "<b>空中でも、何度でもとべる</b>。条件が1つないだけで、別のゲームになります。"),
    ("問4　全員が1回でクリアできるゲームと、だれもクリアできないゲーム。どちらがおもしろい？", "研究では、<b>その間くらい</b>が好まれる、という結果が出ています。ただし、人によってちがいます。"),
]
ARTICLE = f"""
<h2>答え：おもしろいゲームは「とべる幅」を知ると作れる</h2>
<p>ジャンプでとべる穴の幅は、計算で分かります。その幅より少しせまい穴を置くと、ドキドキするのに、がんばればクリアできるステージになります。</p>
<p style="text-align:center;font-weight:800;font-size:1.06em">とべる穴の幅 ＝ 走る速さ × 空中の時間 ＋ 体の幅</p>
<p>ふつうの設定では、{reach(30, 2.6, 5.2):.1f}マスです。だから、4マスの穴はとべます。5マスの穴は、とべません。</p>

<h2>作り方</h2>
<ol><li>「作りかえる」か「つくる」をおします。</li><li>部品をえらんで、画面をなぞります。同じ部品をもう一度さわると、消えます。</li><li>「あそぶ」をおすと、すぐに遊べます。「つくる」で、すぐにもどれます。黄色い線は、さっき自分が通った道です。✕は、ミスした所です。</li><li>「しらべる」をおすと、クリアできるかを調べます。</li><li>クリアできたら、友だちに送れます。</li></ol>

<h2>とべる幅を決める「放物線」</h2>
<p>ジャンプした体は、横にはずっと同じ速さで進みます。たてには、重力でだんだんおそくなり、いちばん上で止まって、落ちてきます。横とたての動きは、べつべつに考えられます。この2つを合わせた道すじが、放物線です。</p>
{para_svg()}
<p>空中の時間は、次の式で決まります。</p>
<p style="text-align:center;font-weight:800;font-size:1.06em">空中の時間 ＝ 2 × √( 2 × ジャンプの高さ ÷ 重力 )</p>
{reach_table()}
<p>高さを2倍にしても、とべる幅は2倍になりません。√（ルート）が付いているからです。いちばん効くのは、走る速さです。</p>
<p>ゲームは1秒を60コマに分けて計算するので、式の答えより、0.1マスほど短くなります。実験1の「とばせてみる」で、たしかめられます。</p>

<h2>CPUは、どうやって「クリアできる」と分かるの？</h2>
<ol><li><b>道をさがす</b>：あなたと同じ動きの計算で、「右」「ジャンプ」などを0.08秒ごとに選び、行ける所をぜんぶ点にしていきます。ゴールに近い点から先に調べます。</li><li><b>100人で遊ぶ</b>：見つけた道を、100人のCPUが走ります。1人ずつ、ジャンプをおすタイミングが少しずれます。人のまねをするためです。</li><li><b>きびしい所をはかる</b>：ジャンプごとに、早くおしても、おそくおしてもクリアできる時間のはばを調べます。はばがせまいジャンプほど、むずかしい所です。</li></ol>
<p>行けなかったときは、止まった場所に✕を付けて、行けない床に赤い線を引きます。</p>

<h2>「おもしろい難しさ」は、どこにある？</h2>
<p>穴が5つならんだコースを、CPUが60回ずつ遊ぶと、次のようになりました（ふつうの設定）。</p>
{lab_table()}
<p>穴を広げても、はじめは成功率がほとんど変わりません。限界に近づくと、急に落ちます。作る人が「あと1マスだけ」と広げたとき、遊ぶ人には、ずっとむずかしくなるのです。</p>
<p>では、どのくらいがおもしろいのでしょう。2025年に発表された研究は、ジャンプで進むゲームの 115,032 ステージに付いた 795,313 の投票を調べました。かんたんすぎず、むずかしすぎないステージが、いちばん好かれていました。</p>
<p>けれども、いつもそうなるとはかぎりません。311人が参加した2023年の論文の実験では、CPUの強さを変えても、楽しさに、はっきりしたちがいは出ませんでした。だから、友だちに遊んでもらって、感想を聞くのがいちばんです。</p>

<h2>ジャンプの「手ざわり」のひみつ</h2>
<ul><li><b>落ちた直後のゆうよ</b>：床のはしから落ちても、およそ0.08秒の間はジャンプできます。</li><li><b>早押しの受け付け</b>：床に着く少し前におしても、およそ0.12秒おぼえておいて、着いたらとびます。</li><li><b>長くおすと高く</b>：早くはなすと、低いジャンプになります。</li><li><b>空中での調整</b>：空中でも、左右に向きを変えられます。床の上より、少しゆっくりです。</li></ul>
<p>上の表の「手助けなし」は、はじめの2つを切ったときの結果です。幅4マスの穴では、成功率が 70% から 42% に下がりました。遊ぶ人が気づかない所で、ゲームは手を貸しているのです。</p>

<h2>ゲームは「順番・もし・くり返し」でできている</h2>
<p>文部科学省の手引では、命令を順序立てること、条件で分けること、くり返すことを、プログラミングを支える基本的な要素としています。このゲームも同じです。「もし スイッチをふんだなら、とびらを開ける」「4秒ごとに、床が行って帰るのを くり返す」。スイッチと とびらを置くとき、あなたは「もし〜なら」を作っています。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="gt-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>かんたんにしていること（めやす）</h2>
<ul><li>空気のていこうは、入れていません。落ちる速さには、上限があります。</li><li>「はじめての人役」のCPUは、押すタイミングのずれだけをまねしています。まよったり、あわてたりはしません。本当の人の成功率とは、ちがいます。</li><li>CPUは、自分が見つけた1本の道で試します。もっとやさしい道があるときは、じっさいより、むずかしいと出ることがあります。</li><li>「かんたん」「ちょうどいい」「むずかしい」の境目は、このページで決めたものです。</li></ul>

<h2>まとめ</h2>
<p>とべる幅を計算して、少しせまい穴を置く。遊んで、直して、友だちに遊んでもらう。本物のゲームを作る人も、この「作る・遊ぶ・直す」をくり返しています。まずは見本を1つ、作りかえてみましょう。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "OpenStax “University Physics Volume 1” 4.3 Projectile Motion " + a("https://openstax.org/books/university-physics-volume-1/pages/4-3-projectile-motion") + " （横とたての動きを分けて考えられること、空中の時間・高さの式）",
    "Brändle F, Wu CM, Schulz E (2025) “Leveling up fun: learning progress, expectations, and success influence enjoyment in video games” Scientific Reports 15:34153 " + a("https://doi.org/10.1038/s41598-025-14628-2") + " （ジャンプで進むゲームの 115,032 ステージ・795,313 票など3つのデータで、中くらいの難しさが好まれた）",
    "Cutting J, Deterding S, Demediuk S, Sephton N (2023) “Difficulty-skill balance does not affect engagement and enjoyment” Royal Society Open Science 10:220274 " + a("https://doi.org/10.1098/rsos.220274") + " （CPUで難しさを変えても、楽しさに有意な差が出なかった実験。参加者311人）",
    "文部科学省「小学校プログラミング教育の手引（第三版）」（令和2年2月） " + a("https://www.mext.go.jp/content/20200218-mxt_jogai02-100003171_002.pdf") + " （命令を順序立てる・条件で分岐させる・繰り返す、が基本的な要素とされていること）",
    "重力・ジャンプの高さ・速さ・手助けの長さ・CPUのずれの大きさ・難しさの境目は、このページで決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.gt-h{margin:26px 0 9px;padding:0;border:0;font-size:17px;letter-spacing:.02em;color:var(--ink);display:block}
.gt-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#eef5ef;border:1.5px dashed #2f6b57;border-radius:8px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.gt-req b{color:#245343;font-size:12.5px;white-space:nowrap}.gt-req q{quotes:"「" "」";font-weight:800;font-size:15px;overflow-wrap:anywhere}
.sim-head{margin-bottom:12px}.sim-head .cat{display:none}.sim-head h1{margin:4px 0 10px;padding-bottom:10px}.sim-head .gt-req{margin:10px 0}
.gt-stage{--ui:#a8432c;scroll-margin-top:66px;position:relative;display:flex;flex-direction:column;border-radius:14px;overflow:hidden;background:#2f6b57;background-image:linear-gradient(rgba(255,255,255,.1) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.1) 1px,transparent 1px);background-size:19px 19px;box-shadow:0 0 0 1px #1f4d3d,0 14px 32px rgba(20,50,40,.28);-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
.gt-view{position:relative;height:332px;overflow:hidden;background:#f3dcae;flex:1 1 auto;min-height:0}
#gtCv{position:absolute;inset:0;width:100%;height:100%;display:block;touch-action:pan-y}.gt-stage.edit #gtCv,.gt-stage.play #gtCv{touch-action:none}
@media (min-width:768px){.gt-view{height:470px}}
.gt-stage.full{position:fixed;inset:0;z-index:9000;border-radius:0;height:100vh;height:100dvh}.gt-stage.full .gt-view{height:auto}
html.gt-lock,html.gt-lock body{overflow:hidden;overscroll-behavior:none}
.gt-top{position:absolute;left:8px;right:8px;top:8px;display:flex;align-items:flex-start;justify-content:space-between;gap:8px;pointer-events:none}
.gt-tag{background:#fffaf0;color:#2b1d12;border-radius:5px;padding:5px 10px 5px 9px;font-weight:800;font-size:13px;line-height:1.35;box-shadow:0 2px 5px rgba(20,10,0,.35);border-left:5px solid var(--ui);min-width:0}.gt-tag span{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;letter-spacing:-.01em}@media (max-width:430px){.gt-tag{padding:5px 7px 5px 6px;font-size:12px}.gt-tag.lg{font-size:10.5px}}.gt-tag small{display:block;white-space:nowrap;font-size:11px;font-weight:700;color:#6d5a48;font-variant-numeric:tabular-nums}
.gt-tools{display:flex;gap:5px;pointer-events:auto}.gt-tools{flex:0 0 auto}.gt-tools button{white-space:nowrap;border:0;border-radius:6px;background:rgba(30,20,12,.62);color:#fff;font:inherit;font-weight:800;font-size:12px;min-height:36px;padding:6px 10px;cursor:pointer}
.gt-say{position:absolute;left:50%;top:56px;transform:translate(-50%,-6px);opacity:0;background:#fffaf0;color:#2b1d12;border-radius:6px;padding:7px 14px;font-size:14px;font-weight:800;line-height:1.5;box-shadow:0 3px 9px rgba(20,10,0,.4);pointer-events:none;transition:opacity .15s,transform .18s;text-align:center;width:max-content;max-width:88%}.gt-say.on{opacity:1;transform:translate(-50%,0)}.gt-say.good{background:#ffe18a}.gt-say.bad{background:#e2e7ec}
.gt-demo{display:grid;gap:12px;max-width:520px;margin:0 auto;padding:4px 0}.gt-demo[hidden]{display:none}.gt-demo p{margin:4px 0 0;color:#fff;font-weight:800;font-size:16.5px;line-height:1.5;text-align:center}.gt-demo .a{min-height:78px;font-size:21px}.gt-b small{display:block;font-size:12px;opacity:.85}.gt-stage.demo .gt-mode{display:none}.gt-stage.demo .gt-low{padding-top:9px}
.gt-b{border:0;border-radius:9px;font:inherit;font-weight:800;font-size:17px;color:#fff;min-height:58px;padding:8px 6px;cursor:pointer;line-height:1.3}.gt-b:active{transform:translateY(3px)}.gt-b.a{background:#c4442b;box-shadow:0 5px 0 #7e2616}.gt-b.b{background:#fffaf0;color:#2b1d12;box-shadow:0 5px 0 #cbb78f}.gt-b.a:active{box-shadow:0 2px 0 #7e2616}.gt-b.b:active{box-shadow:0 2px 0 #cbb78f}
.gt-mode{display:grid;grid-template-columns:1fr 1fr 1fr;gap:7px;padding:9px 9px 8px}.gt-mode button{border:0;border-radius:8px;font:inherit;font-weight:800;font-size:14.5px;line-height:1.25;min-height:50px;padding:5px 3px;cursor:pointer;background:rgba(255,250,240,.9);color:#23382f;box-shadow:0 3px 0 rgba(10,40,30,.55)}.gt-mode button:active{transform:translateY(2px);box-shadow:0 1px 0 rgba(10,40,30,.55)}.gt-mode button.on{background:#ffd45e;color:#3a2505}.gt-mode small{display:block;font-size:11px;font-weight:700;opacity:.85}
.gt-low{padding:0 9px 11px;min-height:252px}.gt-stage.full .gt-low{padding-bottom:calc(11px + env(safe-area-inset-bottom))}
#gtMap{display:block;width:100%;height:36px;border-radius:5px;background:#173c30;touch-action:none;cursor:ew-resize}
.gt-pal{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:5px;margin:7px 0}.gt-pal button{position:relative;border:0;border-radius:7px;background:#fffaf0;padding:2px 0 3px;cursor:pointer;font:inherit;color:#2b1d12;min-width:0;height:51px;overflow:hidden;box-shadow:0 2px 0 rgba(10,40,30,.5)}.gt-pal canvas{display:block;width:33px;height:33px;margin:0 auto}.gt-pal span{display:block;font-size:10.5px;font-weight:800;line-height:1.35;white-space:nowrap;letter-spacing:-.05em}.gt-pal .on{background:#ffd45e;box-shadow:0 0 0 3px #fff,0 3px 9px rgba(0,0,0,.4)}
@media (min-width:768px){.gt-pal{grid-template-columns:repeat(9,minmax(0,1fr))}.gt-pal button{height:66px}.gt-pal canvas{width:44px;height:44px}.gt-pal span{font-size:12px}}
.gt-row{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}.gt-row button{border:1px solid rgba(255,255,255,.45);border-radius:7px;background:rgba(10,40,30,.35);color:#fff;font:inherit;font-size:12.5px;white-space:nowrap;font-weight:800;min-height:40px;padding:4px 2px;cursor:pointer;line-height:1.25}.gt-row button:disabled{opacity:.4}
.gt-tip{color:#eaf6ee;font-size:12.5px;font-weight:700;line-height:1.5;margin:7px 2px 0;min-height:38px}
.gt-pads{display:flex;gap:10px;touch-action:none;padding-top:3px}.gt-lr{flex:1.25 1 0;display:grid;grid-template-columns:1fr 1fr;border-radius:14px;overflow:hidden;box-shadow:0 5px 0 #b7a67f;background:#fffaf0;touch-action:none}.gt-lr i{display:grid;place-items:center;height:132px;color:#2f6b57;font-style:normal;font-weight:800;font-size:13px;pointer-events:none}.gt-lr i+i{border-left:2px dashed #d8c8a4}.gt-lr svg{width:44px;height:44px;display:block;margin:auto}.gt-lr i.on{background:#ffe7a6}.gt-jp{flex:1 1 0;border-radius:14px;background:#c4442b;box-shadow:0 5px 0 #7e2616;color:#fff;display:grid;place-items:center;font-weight:800;font-size:21px;height:132px;touch-action:none;text-align:center;line-height:1.3}.gt-jp small{display:block;font-size:11.5px;opacity:.95}.gt-jp.on{transform:translateY(4px);box-shadow:0 1px 0 #7e2616;background:#d9573c}
.gt-under{display:flex;flex-wrap:wrap;gap:4px 14px;align-items:center;justify-content:space-between;color:#eaf6ee;font-size:12.5px;font-weight:700;line-height:1.6;margin-top:14px}.gt-under label{display:flex;gap:7px;align-items:center;min-height:38px}.gt-under input{width:20px;height:20px;accent-color:#ffd45e}.gt-under kbd{background:rgba(255,255,255,.92);color:#23382f;border-radius:4px;padding:0 6px;font:inherit;font-size:12px}
@media (pointer:coarse){#gtKeys{display:none}}
@media (pointer:fine) and (min-width:768px){.gt-lr i,.gt-jp{height:82px}.gt-low{min-height:0}}
.gt-over{position:absolute;inset:0;z-index:5;background:rgba(24,14,8,.5);display:flex;align-items:center;justify-content:center;padding:8px;overflow:hidden auto}.gt-over[hidden]{display:none}
.gt-card{background:#fffaf0;color:#2b1d12;border-radius:10px;padding:14px 14px 13px;width:100%;max-width:410px;margin:auto;box-shadow:0 14px 40px rgba(0,0,0,.45);text-align:center;border-top:7px solid var(--ui);animation:gtIn .3s cubic-bezier(.2,1.5,.4,1)}@keyframes gtIn{from{transform:translateY(26px) rotate(-1.5deg);opacity:0}}
.gt-card h3{margin:0;font-size:21px;font-family:var(--serif);line-height:1.4}.gt-card .t{font-size:33px;font-weight:800;line-height:1.25;color:#c4442b;font-variant-numeric:tabular-nums}.gt-card .t small{font-size:13px;color:#6d5a48;margin-left:5px}.gt-card p{margin:5px 0 9px;font-size:13.5px;line-height:1.65}.gt-card .new{background:#ffe18a;border-radius:4px;padding:1px 9px;font-weight:800;font-size:12.5px}
.gt-card .two{display:grid;grid-template-columns:1fr 1fr;gap:8px}.gt-card .btn{min-height:47px;padding:9px 6px;margin:0;width:100%;font-size:14.5px}.gt-card .btn+.btn,.gt-card .two+.btn{margin-top:0}.gt-card .two+.btn{margin-top:8px}
.gt-marks{display:flex;justify-content:center;gap:8px;margin:5px 0}.gt-marks span{font-size:11.5px;font-weight:800;color:#9a8b78;line-height:1.3;width:84px}.gt-marks i{display:block;width:30px;height:30px;margin:0 auto 2px;background:#e4dac5;clip-path:path("M15 1 Q26 9 23 19 Q20 28 15 29 Q10 28 7 19 Q4 9 15 1Z")}.gt-marks .on{color:#8a4a10}.gt-marks .on i{background:linear-gradient(135deg,#ffe488,#f08a3a)}
.gt-meter{height:18px;border-radius:9px;background:#e8dfcb;overflow:hidden;position:relative;margin:4px 0 2px}.gt-meter i{position:absolute;inset:0 auto 0 0;background:#2f8f74;border-radius:9px 0 0 9px}
.gt-samples{display:grid;grid-template-columns:repeat(auto-fill,minmax(132px,1fr));gap:10px}.gt-samples button{position:relative;display:flex;flex-direction:column;align-items:stretch;justify-content:flex-start;text-align:left;border:1.5px solid var(--line);border-radius:9px;background:#fff;padding:0;overflow:hidden;font:inherit;color:var(--ink);cursor:pointer;min-width:0}.gt-samples button:hover{border-color:#2f6b57}.gt-samples canvas{display:block;width:100%;aspect-ratio:16/9;background:#e9e2d2}.gt-samples div{padding:7px 9px 9px;min-width:0}.gt-samples b{display:block;font-size:13px;line-height:1.4}.gt-samples small{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:11.5px;color:var(--ink-2);line-height:1.5}.gt-samples .m{position:absolute;right:6px;top:6px;display:flex;gap:2px}.gt-samples .m i{width:15px;height:15px;background:rgba(255,255,255,.72);clip-path:path("M7.5 .5 Q13 4.500 11.500 9.500 Q10 14 7.500 14.500 Q5 14 3.500 9.500 Q2 4.500 7.500 .5Z")}.gt-samples .m i.on{background:#ffb42e}
.gt-two{display:grid;grid-template-columns:1fr;gap:0 24px}@media (min-width:768px){.gt-two{grid-template-columns:1fr 1fr}}
.gt-seg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}.gt-seg.k{grid-template-columns:repeat(4,minmax(0,1fr))}.gt-seg.c{grid-template-columns:repeat(6,minmax(0,1fr));margin:7px 0 18px}.gt-seg button{border:1.5px solid var(--line);background:#fff;border-radius:8px;padding:5px 3px 7px;font:inherit;font-weight:800;font-size:12.5px;line-height:1.35;cursor:pointer;color:var(--ink);min-width:0;overflow:hidden}.gt-seg canvas{display:block;margin:0 auto 3px;max-width:100%;border-radius:5px}.gt-seg.c button{height:44px;padding:0}.gt-seg .on{border-color:#2f6b57;box-shadow:0 0 0 2px #2f6b57}
.gt-sl{display:grid;gap:9px}.gt-sl label{display:flex;justify-content:space-between;font-weight:800;font-size:13.5px}.gt-sl label b{color:#c4442b;font-variant-numeric:tabular-nums}.gt-sl input{width:100%;accent-color:#2f6b57;height:30px;margin:0}
.gt-hint{font-size:13px;color:var(--ink-2);margin:8px 0;line-height:1.7}
.gt-box{background:#f3f8f4;border:1.5px solid #c9ddd1;border-radius:11px;padding:14px}.gt-box p{margin:0 0 10px;font-size:14px;line-height:1.75}.gt-names{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;margin-bottom:10px}.gt-names select{font:inherit;font-size:14px;font-weight:700;border:1.5px solid var(--line);border-radius:7px;background:#fff;padding:9px 4px;min-width:0;width:100%;color:var(--ink)}
.gt-box textarea{width:100%;border:1.5px solid var(--line);border-radius:7px;background:#fff;padding:9px;font:12.5px/1.5 ui-monospace,Consolas,monospace;resize:none;color:var(--ink-2)}.gt-2b{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px}.gt-2b .btn{width:100%;padding:12px 6px;min-height:48px;font-size:14.5px;line-height:1.4;word-break:keep-all;overflow-wrap:anywhere}
.gt-works{display:grid;grid-template-columns:repeat(auto-fill,minmax(132px,1fr));gap:10px}.gt-work{border:1.5px solid var(--line);border-radius:9px;background:#fff;overflow:hidden}.gt-work canvas{display:block;width:100%;aspect-ratio:16/9}.gt-work b{display:block;padding:7px 9px 0;font-size:13px;line-height:1.45}.gt-work small{display:block;padding:0 9px;font-size:11.5px;color:var(--ink-2)}.gt-work div{display:flex;gap:5px;padding:7px 8px 9px}.gt-work button{flex:1;border:1px solid var(--line);background:#fff;border-radius:6px;font:inherit;font-size:12.5px;font-weight:800;min-height:38px;cursor:pointer;color:var(--ink)}
.gt-code{display:grid;gap:7px;background:#20352d;border-radius:11px;padding:12px;color:#eaf6ee;font-weight:800;font-size:13.5px;line-height:1.6}.gt-code .loop{background:#e29b2f;color:#2c1b02;border-radius:7px 7px 7px 0;padding:7px 11px;display:flex;justify-content:space-between;gap:8px;font-variant-numeric:tabular-nums}.gt-code ul{list-style:none;margin:0;padding:0 0 0 12px;border-left:9px solid #e29b2f;display:grid;gap:6px}.gt-code li{background:#31564a;border-radius:7px;padding:7px 10px;transition:background .5s;display:flex;flex-wrap:wrap;gap:2px 8px;align-items:center}.gt-code li.hit{background:#c4442b;transition:none}.gt-code li em{font-style:normal;background:rgba(255,255,255,.16);border-radius:5px;padding:0 7px}.gt-code li span{margin-left:auto;font-size:12px;opacity:.85;font-variant-numeric:tabular-nums}
.gt-chk{margin-top:12px;display:flex;gap:9px;align-items:center;font-size:13.5px;font-weight:700;min-height:44px;line-height:1.5}.gt-chk input{width:21px;height:21px;accent-color:#c4442b;flex:0 0 auto}
.gt-lab{display:block;width:100%;height:270px;border-radius:9px;border:1px solid var(--line);background:#fffdf8}.gt-out{background:#f3f8f4;border-left:4px solid #2f6b57;padding:9px 13px;font-size:14px;line-height:1.75;margin:9px 0;border-radius:0 7px 7px 0}.gt-out b{font-variant-numeric:tabular-nums}
.gt-quiz details{border:1px solid var(--line);border-radius:8px;padding:9px 13px;margin:0 0 8px;background:#fff}.gt-quiz summary{font-weight:700;cursor:pointer}.article svg{max-width:100%;height:auto}.gt-note{font-size:13.5px;color:var(--ink-2)}
.gt-say,.gt-over p{text-wrap:balance;word-break:keep-all;overflow-wrap:anywhere}
.gt-tb table{width:100%}.gt-tb.gt-tb th,.gt-tb.gt-tb td{padding:9px 6px!important;line-height:1.55;word-break:keep-all;overflow-wrap:anywhere}.gt-tb:not(.w) td{white-space:nowrap}.gt-tb.w td:first-child{width:38%}@media (max-width:430px){.gt-tb th,.gt-tb td{font-size:13.5px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div id="gtStage" class="gt-stage demo">
      <div class="gt-view" id="gtView">
        <canvas id="gtCv" aria-label="横に走ってジャンプするゲームの画面。つくるモードでは、マスにさわって部品を置けます"></canvas>
        <div class="gt-top"><div class="gt-tag" id="gtTag"><span id="tgName"></span><small id="tgSub"></small></div><div class="gt-tools"><button type="button" id="bSnd" aria-pressed="false">音 切</button><button type="button" id="bFull">大きく</button></div></div>
        <div class="gt-say" id="gtSay" aria-live="polite"></div>
        <div class="gt-over" id="gtOver" hidden></div>
      </div>
      <div class="gt-mode"><button type="button" id="mPlay">▶ あそぶ<small>はじめから</small></button><button type="button" id="mEdit">✎ つくる<small>部品を置く</small></button><button type="button" id="mChk">しらべる<small>クリアできる？</small></button></div>
      <div class="gt-low">
        <div class="gt-demo" id="gtDemo"><p>床も てきも、ぜんぶ 自分で置けるよ</p><button type="button" class="gt-b a" id="dEdit">このゲームを 作りかえる</button><button type="button" class="gt-b b" id="dPlay">まず 遊んでみる<small>見本は10面</small></button></div>
        <div id="gtEdit" hidden>
          <canvas id="gtMap" aria-label="ステージ全体の地図。なぞると、見る場所が動きます"></canvas>
          <div class="gt-pal" id="gtPal" role="group" aria-label="置く部品"></div>
          <div class="gt-row"><button type="button" id="eUndo" disabled>もどす</button><button type="button" id="eHere">ここから</button><button type="button" id="eLess">短く</button><button type="button" id="eMore">長く</button></div>
          <p class="gt-tip" id="gtTip"></p>
        </div>
        <div id="gtPlay" hidden>
          <div class="gt-pads"><div class="gt-lr" id="pLR"><i><svg viewBox="0 0 40 40"><path d="M25 8 12 20l13 12" fill="none" stroke="currentColor" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg></i><i><svg viewBox="0 0 40 40"><path d="M15 8l13 12-13 12" fill="none" stroke="currentColor" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg></i></div><div class="gt-jp" id="pJ"><span>ジャンプ<small>長くおすと 高く</small></span></div></div>
          <div class="gt-under"><label><input type="checkbox" id="cAuto"> 1本指モード（自動で右へ走る）</label><span id="gtKeys"><kbd>←</kbd> <kbd>→</kbd> 走る　<kbd>スペース</kbd> ジャンプ</span></div>
        </div>
      </div>
    </div>

    <h2 class="gt-h" id="samples">見本の10面</h2>
    <p class="gt-hint">1面に1つずつ、部品をおぼえられます。どの面も「作りかえる」で自分のものにできます。<b id="mkCnt"></b></p>
    <div class="gt-samples" id="gtSamples"></div>

    <h2 class="gt-h" id="rules">ステージのきまり</h2>
    <p class="gt-hint" id="rulesFor"></p>
    <div class="gt-two">
      <div><div class="gt-seg" id="sTh" role="group" aria-label="世界"></div><h2 class="gt-h" style="font-size:15px;margin-top:16px">主人公</h2><div class="gt-seg k" id="sHs" role="group" aria-label="主人公の形"></div><div class="gt-seg c" id="sHc" role="group" aria-label="主人公の色"></div></div>
      <div class="gt-sl"><div><label for="rJ"><span>ジャンプの高さ</span><b id="vJ"></b></label><input type="range" id="rJ" min="0" max="6" step="1"></div><div><label for="rG"><span>重力</span><b id="vG"></b></label><input type="range" id="rG" min="0" max="6" step="1"></div><div><label for="rV"><span>走る速さ</span><b id="vV"></b></label><input type="range" id="rV" min="0" max="6" step="1"></div><p class="gt-out" id="rOut" style="margin:0"></p></div>
    </div>

    <h2 class="gt-h" id="send">友だちに送る</h2>
    <div class="gt-box">
      <p id="sendMsg"></p>
      <div class="gt-names"><select id="n0" aria-label="名前の1つめのことば"></select><select id="n1" aria-label="名前の2つめのことば"></select><select id="n2" aria-label="名前の3つめのことば"></select></div>
      <textarea id="codeOut" readonly rows="2" aria-label="送るリンク" placeholder="クリアできると分かったら、ここにリンクが出ます"></textarea>
      <p class="gt-hint" id="codeInfo" style="margin:4px 0 0"></p>
      <div class="gt-2b"><button type="button" class="btn btn-primary" id="bSend">CPUに調べてもらう</button><button type="button" class="btn btn-ghost" id="bCopy" disabled>リンクをコピー</button></div>
    </div>

    <h2 class="gt-h" id="works">作品だな</h2>
    <p class="gt-hint">作品は、この端末の中にだけしまわれます（24こまで）。サーバーには送りません。</p>
    <div class="gt-2b" style="margin:0 0 11px"><button type="button" class="btn btn-primary" id="wSave">いまのステージを しまう</button><button type="button" class="btn btn-ghost" id="wNew">まっさらから 作る</button></div>
    <div class="gt-works" id="gtWorks"></div>

    <h2 class="gt-h" id="code">ゲームの中をのぞく：「くり返し」と「もし〜なら」</h2>
    <p class="gt-hint">ゲームは、1秒に60回、同じことをくり返しています。上のゲームが動くと、いま当てはまった「もし」が光ります。</p>
    <div class="gt-code"><div class="loop"><span>ずっと くり返す（1秒に60回）</span><span id="cLoop">0回</span></div><ul id="gtCode"></ul></div>
    <label class="gt-chk"><input type="checkbox" id="cAir"> ためしに「足が床についている」の条件を はずしてみる（空中でも何度でもとべる。このときのクリアは、記録になりません）</label>

    <h2 class="gt-h" id="lab1">実験1：とべる穴の幅は、どう決まる？</h2>
    <p class="gt-hint">3つの数字を変えると、放物線が変わります。式の予想と、ゲームの中の本物の動きを、くらべてみましょう。</p>
    <canvas class="gt-lab" id="lab1Cv" aria-label="ジャンプの放物線と、とべる穴の幅"></canvas>
    <div class="gt-sl" style="margin-top:10px"><div><label for="lH"><span>ジャンプの高さ</span><b id="lvH"></b></label><input type="range" id="lH" min="1" max="5" step="0.1" value="2.6"></div><div><label for="lG"><span>重力</span><b id="lvG"></b></label><input type="range" id="lG" min="8" max="60" step="1" value="30"></div><div><label for="lV"><span>走る速さ</span><b id="lvV"></b></label><input type="range" id="lV" min="2" max="9" step="0.1" value="5.2"></div></div>
    <p class="gt-out" id="lab1Out" aria-live="polite"></p>
    <div class="gt-2b"><button type="button" class="btn btn-primary" id="lab1Go">この設定で とばせてみる</button><button type="button" class="btn btn-ghost" id="lab1Set">重力だけ 半分にする</button></div>

    <h2 class="gt-h" id="lab2">実験2：「おもしろい難しさ」は、どこ？</h2>
    <p class="gt-hint">同じ幅の穴が5つならんだコースを、CPUが1点につき60回ずつ試します。CPUは、押すタイミングが少しずれます（人のまね・設定）。実験1の数字を使います。</p>
    <canvas class="gt-lab" id="lab2Cv" aria-label="穴の幅と、クリアできた割合のグラフ"></canvas>
    <p class="gt-out" id="lab2Out" aria-live="polite">「試す」をおすと、線が少しずつ伸びていきます。</p>
    <div class="gt-2b"><button type="button" class="btn btn-primary" id="lab2Go">CPUに 試してもらう</button><button type="button" class="btn btn-ghost" id="lab2To">この穴で ステージを作る</button></div>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row"><button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button><button class="btn btn-ghost" id="copyBtn">結果をコピー</button></div>
  </section>
"""

CORE = r"""
// ================= CORE：うごきの計算・あいことば・CPUの試し遊び（絵とは別。node でも動く） =================
const Core = (() => {
  const R = 9, DT = 1 / 60, P = 240;                       // たて9マス・1秒60コマ・くり返しは4秒
  const G = [10, 16, 22, 30, 38, 46, 56], JH = [1.3, 1.8, 2.2, 2.6, 3.2, 3.9, 4.7], SP = [3, 3.8, 4.5, 5.2, 6.2, 7.4, 8.8];
  const PW = .6, PH = .86, COY = 5, BUF = 7, VMAX = 19, W0 = 20, W1 = 60;
  const F = 1, ONE = 2, CRB = 3, ICE = 4, SPR = 5, MH = 6, MV = 7, SPK = 8, WLK = 9, FLY = 10, WND = 11, SW = 12, DOOR = 13, SEED = 14, CP = 15;
  const CH = '.#=%~BHV^wf|SD*C';
  const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
  function rng(s) { s = (s >>> 0) || 1; return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function gauss(r) { return Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(6.283185307 * r()); }

  function blank(w = 30) { const s = { w, c: new Uint8Array(w * R), sx: 2, sy: 6, gx: w - 3, gy: 6, th: 0, hs: 0, hc: 0, g: 3, j: 3, v: 3, n: [0, 0, 0], t: 0 }; for (let x = 0; x < w; x++) s.c[x * R + 7] = s.c[x * R + 8] = F; return s; }
  const copy = s => ({ ...s, c: s.c.slice(), n: s.n.slice() });
  // 見本を書くための、かんたんな書き方
  function make(d) {
    const s = blank(d.w); s.c.fill(0); Object.assign(s, { sx: d.s[0], sy: d.s[1], gx: d.e[0], gy: d.e[1], th: d.th || 0, hs: d.hs || 0, hc: d.hc || 0, g: d.g ?? 3, j: d.j ?? 3, v: d.v ?? 3, n: d.n });
    for (const [a, b, y, y2] of d.gr) for (let x = a; x <= b; x++) for (let r = y; r <= (y2 ?? 8); r++) s.c[x * R + r] = F;
    for (const m of (d.p || '').matchAll(/(\S)(\d+)(?:-(\d+))?,(\d+)(?:-(\d+))?/g)) { const k = CH.indexOf(m[1]); for (let x = +m[2]; x <= +(m[3] ?? m[2]); x++) for (let r = +m[4]; r <= +(m[5] ?? m[4]); r++) s.c[x * R + r] = k; }
    return s;
  }

  // ---- 時計だけで決まる動き（三角波） ----
  const tri = t => { const p = (((t % P) + P) % P) / P; return p < .5 ? 2 * p : 2 - 2 * p; };
  const soft = t => { const u = tri(t); return u * u * (3 - 2 * u); };

  function compile(s, o = {}) {
    const w = s.w, c = s.c, at = (x, y) => x < 0 || x >= w ? F : y < 0 || y >= R ? 0 : c[x * R + y], sol = k => k === F || k === CRB || k === ICE || k === DOOR, free = k => !sol(k) && k !== MH && k !== MV;
    const L = { w, c, at, g: o.g ?? G[s.g], h: o.h ?? JH[s.j], v: o.v ?? SP[s.v], sx: s.sx, sy: s.sy, gx: s.gx, gy: s.gy, mov: [], wk: [], fl: [], cr: [], ci: new Int16Array(w * R).fill(-1), sws: [], pad: 0, coy: o.coy ?? COY, buf: o.buf ?? BUF };
    L.v0 = Math.sqrt(2 * L.g * L.h); L.vs = Math.sqrt(2 * L.g * Math.min(7, L.h * 2));
    for (let x = 0; x < w; x++) for (let y = 0; y < R; y++) {
      const k = c[x * R + y];
      if (k === MH) { let n = 0; while (n < 3 && x + 2 + n < w && free(at(x + 2 + n, y)) && free(at(x + 2 + n, y - 1))) n++; L.mov.push({ x, y, k, n }); }
      if (k === MV) { let n = 0; while (n < 3 && y - n - 1 >= 1 && free(at(x, y - n - 1)) && free(at(x + 1, y - n - 1))) n++; L.mov.push({ x, y, k, n }); }
      if (k === WLK) { let a = x, b = x; const ok = q => q >= 0 && q < w && free(at(q, y)) && at(q, y) !== SPK && (sol(at(q, y + 1)) || at(q, y + 1) === ONE); while (x - a < 3 && ok(a - 1)) a--; while (b - x < 3 && b - a < 5 && ok(b + 1)) b++; L.wk.push({ y, a, b, o: b > a ? (x - a) / (b - a) * P / 2 : 0 }); }
      if (k === FLY) { let n = 0; while (n < 3 && y - n - 1 >= 0 && free(at(x, y - n - 1))) n++; L.fl.push({ x, y, n, o: (x % 3) * 40 }); }
      if (k === CRB) { L.ci[x * R + y] = L.cr.length; L.cr.push(x * R + y); }
      if (k === SW) L.sws.push([x, y]);
    }
    L.dyn = L.mov.length + L.wk.length + L.fl.length > 0;
    return L;
  }
  const movX = (m, t) => m.k === MH ? m.x + m.n * soft(t) : m.x, movY = (m, t) => m.k === MV ? m.y - m.n * soft(t) : m.y;
  const wkX = (e, t) => e.a + (e.b - e.a) * tri(t + e.o) + .5, flY = (e, t) => e.y - e.n * soft(t + e.o) + .5;

  function init(L, x = L.sx, y = L.sy) { return { x: x + .5, y: y + 1, vx: 0, vy: 0, on: 0, m: -1, ice: 0, coy: 0, buf: 0, hold: 0, pj: 0, t: 0, sw: 0, cr: new Int32Array(L.cr.length), dead: 0, won: 0, jumped: 0, land: 0, spr: 0, wind: 0 }; }
  const clone = s => ({ ...s, cr: s.cr.slice() });
  // くずれる床：ふんで0.45秒で消え、3秒でもどる
  const gone = (L, s, i) => { const a = s.cr[L.ci[i]]; return a > 0 && s.t - a >= 27; };
  function solid(L, s, x, y) { if (x < 0 || x >= L.w) return true; if (y < 0 || y >= R) return false; const i = x * R + y, k = L.c[i]; return k === F || k === ICE || (k === DOOR && !s.sw) || (k === CRB && !gone(L, s, i)); }

  function step(L, s, dir, J, air) {                        // 1コマ（1/60秒）すすめる
    if (s.dead || s.won) return s; s.t++; s.jumped = s.land = s.spr = 0;
    for (let i = 0; i < s.cr.length; i++) if (s.cr[i] && s.t - s.cr[i] > 207) { const q = L.cr[i], cx = (q / R) | 0, cy = q % R; if (!(s.x + PW / 2 > cx && s.x - PW / 2 < cx + 1 && s.y > cy && s.y - PH < cy + 1)) s.cr[i] = 0; }
    let ddx = 0;
    if (s.m >= 0) { const m = L.mov[s.m]; ddx = movX(m, s.t) - movX(m, s.t - 1); s.y += movY(m, s.t) - movY(m, s.t - 1); }
    // よこ：地面ではすぐ、空中では少しゆっくり向きを変えられる
    const tv = dir * L.v, a = (s.on ? (s.ice ? L.v / .95 : L.v / .09) : L.v / .16) * DT; s.vx = s.vx < tv ? Math.min(tv, s.vx + a) : Math.max(tv, s.vx - a);
    let nx = s.x + s.vx * DT + ddx; const y0 = Math.floor(s.y - PH + 1e-6), y1 = Math.floor(s.y - 1e-6);
    if (nx > s.x) { const cx = Math.floor(nx + PW / 2 - 1e-9); for (let y = y0; y <= y1; y++) if (solid(L, s, cx, y)) { nx = Math.min(nx, Math.max(s.x, cx - PW / 2)); s.vx = 0; break; } }
    else if (nx < s.x) { const cx = Math.floor(nx - PW / 2 + 1e-9); for (let y = y0; y <= y1; y++) if (solid(L, s, cx, y)) { nx = Math.max(nx, Math.min(s.x, cx + 1 + PW / 2)); s.vx = 0; break; } }
    s.x = clamp(nx, PW / 2, L.w - PW / 2);
    // ジャンプ：早押しの受け付け（BUF）と、落ちた直後のゆうよ（COY）
    if (J && !s.pj) s.buf = L.buf; else if (s.buf > 0) s.buf--;
    s.coy = s.on ? L.coy : Math.max(0, s.coy - 1);
    if (s.buf > 0 && (s.coy > 0 || (air && J && !s.pj))) { s.vy = -L.v0; s.hold = 1; s.on = 0; s.buf = 0; s.coy = 0; s.m = -1; s.jumped = 1; }
    if (!J && s.hold) { if (s.vy < 0) s.vy *= .45; s.hold = 0; } if (s.vy >= 0) s.hold = 0;
    s.pj = J ? 1 : 0;
    // たて：重力は一定。だから、軌道はきれいな放物線
    const cxm = Math.floor(s.x), cym = Math.floor(s.y - PH / 2), w = cym >= 0 && cym < R && L.c[cxm * R + cym] === WND; s.wind = w ? 1 : 0;
    const g = w ? (s.vy > -6.5 ? -L.g * .9 - 12 : 0) : L.g; const dy = s.vy * DT + g * DT * DT / 2; s.vy = Math.min(VMAX, s.vy + g * DT);
    const was = s.on, xa = Math.floor(s.x - PW / 2 + 1e-6), xb = Math.floor(s.x + PW / 2 - 1e-6); s.on = 0; const om = s.m; s.m = -1; s.ice = 0;
    if (dy >= 0) {
      let ny = s.y + dy, hit = 0;
      const k = Math.ceil(s.y - 1e-6); if (ny >= k && k < R) for (let x = xa; x <= xb; x++) if (solid(L, s, x, k) || (k >= 0 && L.c[x * R + k] === ONE)) hit = 1;
      if (hit) { ny = k; const kc = L.c[clamp(cxm, 0, L.w - 1) * R + k]; if (kc === ICE || (kc !== F && kc !== ONE && kc !== CRB && (L.at(xa, k) === ICE || L.at(xb, k) === ICE))) s.ice = 1; for (let x = xa; x <= xb; x++) { const j = L.ci[x * R + k]; if (j >= 0 && !s.cr[j]) s.cr[j] = s.t; } }
      for (let i = 0; i < L.mov.length; i++) { const m = L.mov[i], my = movY(m, s.t), mx = movX(m, s.t); if (s.x + PW / 2 > mx && s.x - PW / 2 < mx + (m.w || 2) && s.y <= Math.max(my, movY(m, s.t - 1)) + .03 && ny >= my - 1e-6 && (!hit || my <= ny)) { ny = my; hit = 1; s.m = i; s.ice = 0; } }
      s.y = ny; if (hit) { s.land = was ? 0 : s.vy; s.on = 1; s.vy = 0; }
    } else {
      let ny = s.y + dy; const ty = Math.floor(ny - PH + 1e-9), hl = solid(L, s, xa, ty), hr = solid(L, s, xb, ty);
      if (ty >= 0 && (hl || hr) && s.y - PH >= ty + 1 - 1e-6) {
        const nl = xa + 1 + PW / 2, nr = xb - PW / 2;      // 天井のかどに少しだけ当たったら、よける
        if (hl && !hr && xa !== xb && nl - s.x < .24) s.x = nl; else if (hr && !hl && xa !== xb && s.x - nr < .24) s.x = nr; else { ny = ty + 1 + PH; s.vy = 0; s.hold = 0; }
      } s.y = ny;
    }
    // ふれたもの
    const l = s.x - PW / 2 + .07, r = s.x + PW / 2 - .07, t = s.y - PH + .1, b = s.y - .02;
    for (let x = Math.floor(l); x <= Math.floor(r); x++) for (let y = Math.max(0, Math.floor(t)); y <= Math.min(R - 1, Math.floor(b)); y++) {
      if (x < 0 || x >= L.w) continue; const k = L.c[x * R + y];
      if (k === SPK) { const up = !(solid(L, s, x, y - 1) && !solid(L, s, x, y + 1) && L.at(x, y + 1) !== ONE); if (r > x + .16 - L.pad && l < x + .84 + L.pad && (up ? b > y + .45 - L.pad : t < y + .55 + L.pad)) { s.dead = 1; s.why = 'spk'; } }
      else if (k === SPR) { if (s.vy >= 0 && s.y > y + .5 && Math.abs(s.x - x - .5) < .56) { s.vy = -L.vs; s.on = 0; s.coy = 0; s.hold = 0; s.m = -1; s.spr = 1; s.sx_ = x; s.sy_ = y; } }
      else if (k === SW) { if (b > y + .45) s.sw = 1; }
    }
    for (const e of L.wk) if (Math.abs(wkX(e, s.t) - s.x) < .54 + L.pad * 1.6 && s.y - PH < e.y + .9 && s.y > e.y + .38) { s.dead = 1; s.why = 'wk'; }
    for (const e of L.fl) if (Math.abs(e.x + .5 - s.x) < .54 + L.pad) { const q = flY(e, s.t); if (s.y - PH < q + .28 && s.y > q - .26) { s.dead = 1; s.why = 'fl'; } }
    if (!s.dead && Math.abs(s.x - L.gx - .5) < .6 && s.y > L.gy - .4 && s.y - PH < L.gy + 1) s.won = 1;
    if (s.y > R + 1.6) { s.dead = 1; s.why = 'pit'; }
    return s;
  }

  // ---- 式：平らな所でとべる穴の幅 ----
  const airT = (g, h) => 2 * Math.sqrt(2 * h / g), reach = (g, h, v) => v * airT(g, h) + PW;

  // ---- 係のCPU：実際の動きの計算で、道を探す ----
  const ACT = [[1, 0], [1, 1], [0, 0], [-1, 0], [-1, 1], [0, 1]], HOLD = 5;
  function field(L, goals, doors) {                        // ゴールまでの近さ（重力は考えない。探す順番を決めるだけ）
    const d = new Float32Array(L.w * R).fill(999), q = []; for (const [x, y] of goals) { d[x * R + y] = 0; q.push(x * R + y); }
    const sol = k => k === F || k === ICE || k === CRB || (k === DOOR && !doors);
    for (let h = 0; h < q.length; h++) { const i = q[h], x = (i / R) | 0, y = i % R; for (let dx = -1; dx < 2; dx++) for (let dy = -1; dy < 2; dy++) { const a = x + dx, b = y + dy; if (a < 0 || b < 0 || a >= L.w || b >= R) continue; const j = a * R + b; if (d[j] < 999 || sol(L.c[j])) continue; if (dx && dy && sol(L.c[a * R + y]) && sol(L.c[x * R + b])) continue; d[j] = d[i] + 1; q.push(j); } }
    return d;
  }
  function solver(L, max = 60000, tw = .4) {
    const ob = [...L.mov.map(m => [m.x + 1, m.n + 6]), ...L.wk.map(e => [(e.a + e.b) / 2, (e.b - e.a) / 2 + 4]), ...L.fl.map(e => [e.x, 5])], nr = Uint8Array.from({ length: L.w }, (_, x) => ob.some(([c, d]) => Math.abs(c - x) <= d) ? 1 : 0);
    const f1 = field(L, [[L.gx, L.gy]], true), f0 = field(L, [[L.gx, L.gy]], false), fs = L.sws.length ? field(L, L.sws, false) : null;
    let D = 0; if (fs) D = Math.min(...L.sws.map(([x, y]) => f1[x * R + y]));
    const near = (f, x, y) => { let b = 999; for (let k = 0; k < 3; k++) { const yy = clamp(y - k, 0, R - 1); b = Math.min(b, f[x * R + yy] + k); } return b; };
    const H = s => { const x = clamp(Math.floor(s.x), 0, L.w - 1), y = clamp(Math.floor(s.y - .4), 0, R - 1); if (s.sw) return near(f1, x, y); let h = near(f0, x, y); if (fs) h = Math.min(h, near(fs, x, y) + D + 1); return h; };
    const st = [], par = [], act = [], hp = [], hk = [], seen = new Set(), reached = new Uint8Array(L.w * R), stand = new Uint8Array(L.w * R);
    const push = (f, i) => { let n = hp.length; hp.push(i); hk.push(f); while (n) { const p = (n - 1) >> 1; if (hk[p] <= f) break; hp[n] = hp[p]; hk[n] = hk[p]; n = p; } hp[n] = i; hk[n] = f; };
    const pop = () => { const r = hp[0], i = hp.pop(), f = hk.pop(), n = hp.length; if (n) { let p = 0; for (;;) { let c = 2 * p + 1; if (c >= n) break; if (c + 1 < n && hk[c + 1] < hk[c]) c++; if (hk[c] >= f) break; hp[p] = hp[c]; hk[p] = hk[c]; p = c; } hp[p] = i; hk[p] = f; } return r; };
    const key = s => { let h = 0; for (let i = 0; i < s.cr.length; i++) h = (h * 31 + (s.cr[i] ? 1 + ((s.t - s.cr[i]) >> 4) : 0)) % 9973; return ((Math.round(s.x * 4) * 64 + Math.round((s.y + 3) * 3)) * 128 + (Math.round(s.vx / L.v * 2) + 2) * 25 + Math.round(clamp(s.vy, -18, 19) / 2.6 + 8)) * 4 + (s.on ? 2 : 0) + s.pj + (nr[Math.min(L.w - 1, s.x | 0)] ? ((s.t % P) / 24 | 0) + 1 : 0) * 1e8 + s.sw * 2e9 + h * 5e9; };
    const s0 = init(L); st.push(s0); par.push(-1); act.push(0); push(0, 0); const S = { n: 0, done: 0, ok: 0, dots: [], reached, stand, best: null, bh: 999 };
    S.run = N => {
      while (!S.done && N-- > 0) {
        if (!hp.length || S.n >= max) { S.done = 1; S.full = !hp.length; break; }
        const i = pop(), s = st[i]; S.n++;
        for (let a = 0; a < 6; a++) {
          const q = clone(s); for (let k = 0; k < HOLD && !q.dead && !q.won; k++) { step(L, q, ACT[a][0], ACT[a][1]); const cx = clamp(Math.floor(q.x), 0, L.w - 1), cy = Math.floor(q.y - .4); if (cy >= 0 && cy < R && !q.dead) { reached[cx * R + cy] = 1; if (q.on) stand[cx * R + cy] = 1; } }
          if (q.dead) continue;
          const h = H(q); if (q.on && h < S.bh) { S.bh = h; S.best = [q.x, q.y]; }
          if (!q.won) { const kk = key(q); if (seen.has(kk)) continue; seen.add(kk); }
          const id = st.length; q.c_ = (s.c_ || 0) + (a === 2 || a === 5 ? .5 : 0) + (ACT[a][1] && !s.pj ? 1.1 : 0); st.push(q); par.push(i); act.push(a); S.dots.push(q.x, q.y);
          if (q.won) { S.done = S.ok = 1; const A = []; for (let k = id; k > 0; k = par[k]) A.push(act[k]); A.reverse(); S.inp = []; for (const z of A) for (let k = 0; k < HOLD; k++) S.inp.push(ACT[z]); S.inp.length = q.t; S.t = q.t; break; }
          push(q.t * DT * L.v * tw + h + q.c_, id);
        } st[i] = null;
      } return S.done;
    };
    return S;
  }
  function replay(L, inp) { const s = init(L), T = { x: [], y: [], vx: [], on: [], j: [], d: [] }; for (const [d, j] of inp) { T.x.push(s.x); T.y.push(s.y); T.vx.push(s.vx); T.on.push(s.on); T.j.push(j); T.d.push(d); step(L, s, d, j); } T.K = inp.length; T.won = s.won; return T; }

  // ---- 100人の試し遊び：見つけた道を、押すタイミングのずれ（人らしさ）つきで走る ----
  function presses(T) { const a = []; for (let k = 0; k < T.K; k++) if (T.j[k] && !(k && T.j[k - 1])) { let e = k; while (e < T.K && T.j[e]) e++; a.push([k, e]); } return a; }
  function jmap(T, pr, off, rel) { const J = new Uint8Array(T.K + 90); pr.forEach(([a, b], i) => { const p = Math.max(1, Math.round(a + (off ? off[i] : 0))), e = Math.max(p + 2, Math.round(b + (off ? off[i] : 0) + (rel ? rel[i] : 0))); J[p - 1] = 0; for (let k = p; k < e && k < J.length; k++) J[k] = 1; }); return J; }
  function follow(L, T, s, k, J, ex) { if (k >= T.K) { const e = L.gx + .5 - s.x; return step(L, s, Math.abs(e) < .1 ? 0 : Math.sign(e), J[k] || 0); } const e = T.x[k] - s.x + (T.vx[k] - s.vx) * .06 + ex; return step(L, s, Math.abs(e) < .07 ? T.d[k] : Math.sign(e), J[k]); }
  const drain = g => { let q; while (!(q = g.next()).done); return q.value; }, tune = (L, T) => drain(tuneG(L, T)), best = (L, S) => drain(bestG(L, S));
  function* tuneG(L, T) {                                  // ジャンプごとに「押しても大丈夫な時間のはば」をはかって、まん中で押す
    const pr = presses(T), off = pr.map(() => 0), win = [], M = 16; if (!T.won) return { pr, off, win };
    for (let j = 0; j < pr.length; j++) { const [a, b] = pr[j];
      let e = b; while (e < T.K - 1 && !T.on[e]) e++; const nx = j + 1 < pr.length ? pr[j + 1][0] : T.K; const chk = Math.min(e + 10, Math.max(e, nx - 1), T.K - 1);
      const s0 = init(L), J0 = jmap(T, pr, off), k0 = Math.max(0, a - M - 2); for (let k = 0; k < k0; k++) follow(L, T, s0, k, J0, 0);
      const ok = d => { const o = off.slice(); o[j] = d; const J = jmap(T, pr, o), s = clone(s0); for (let k = k0; k <= chk; k++) follow(L, T, s, k, J, 0); return !s.dead && (s.won || (Math.abs(s.x - T.x[chk]) < .8 && Math.abs(s.y - T.y[chk]) < .5)); };
      let lo = 0, hi = 0; if (ok(0)) { while (lo > -M && a + lo > 1 && ok(lo - 1)) lo--; while (hi < M && ok(hi + 1)) hi++; }
      win.push({ x: T.x[a], y: T.y[a], f: hi - lo + 1, max: hi === M && lo === -M }); const mid = Math.round((lo + hi) / 2); off[j] = mid;
      const s = init(L), J = jmap(T, pr, off); for (let k = 0; k < T.K + 80 && !s.dead && !s.won; k++) follow(L, T, s, k, J, 0); if (!s.won) off[j] = 0; yield;
    } return { pr, off, win };
  }
  // 押すタイミングのずれの大きさ（秒・設定）
  const SKILL = { first: .07, used: .03 };
  function runner(L, T, tn, sg, seed) { const r = rng(seed * 7919 + 13), g = tn.pr.map(() => clamp(gauss(r), -2.6, 2.6) * sg / DT), J = jmap(T, tn.pr, tn.off.map((o, i) => o + g[i]), tn.pr.map(() => gauss(r) * sg / DT * .5)), s = init(L), am = sg * L.v * .35, q = [gauss(r) * am, gauss(r) * am, gauss(r) * am]; let k = 0; return { s, get k() { return k; }, tick() { if (s.dead || s.won) return true; follow(L, T, s, k, J, q[(k / 80 | 0) % 3]); if (++k > T.K + 85 && !s.won) { s.dead = 1; s.why = 'late'; } return !!(s.dead || s.won); } }; }
  function rate(L, T, tn, sg, n, seed = 1) { let c = 0; const D = []; for (let i = 0; i < n; i++) { const r = runner(L, T, tn, sg, seed + i); while (!r.tick()); if (r.s.won) c++; else D.push([r.s.x, r.s.y]); } return { p: c / n, D }; }
  function check(stage, o) { const L = compile(stage, o), S = solver(L); S.run(1e9); if (!S.ok) return { ok: 0, S, L }; return best(L, S); }
  // 1本目の道がきわどいときは、てきやとげから少しはなれた道もさがして、よゆうのあるほうをえらぶ
  function* bestG(L, S) {
    const go = function* (q) { const T = replay(L, q.inp), tn = yield* tuneG(L, T); return { ok: T.won, S, L, T, tn, t: q.t, m: rate(L, T, tn, SKILL.first, 24, 5).p }; }; let b = yield* go(S);
    for (const [p, tw] of [[.12, .4], [.24, .15], [.2, .9]]) { if (b.m > .8 || S.n > 12000) break; L.pad = p; const q = solver(L, Math.min(12000, S.n * 3 + 3000), tw); while (!q.done) { L.pad = p; q.run(120); L.pad = 0; yield; } if (q.ok) { L.pad = 0; const z = yield* go(q); if (z.ok && z.m > b.m) b = z; } } return b;
  }
  // 実験用：幅 gap の穴が n こ ならぶコース。押す場所は「よゆう」のまん中
  function lab(gap, g, h, v, n = 5, o = {}) {
    const len = Math.max(4, v * .8), W = Math.ceil(7 + n * (gap + len) + 3), L = compile({ ...blank(20), w: W, c: new Uint8Array(W * R), sx: 1, sy: 6, gx: W - 4, gy: 6 }, { g, h, v, ...o }); let x = 0; L.mov = [];
    for (let i = 0; i <= n; i++) { const w = i ? len + (i === n ? 4 : 0) : 6; L.mov.push({ x, y: 7, k: MH, n: 0, w }); x += w + gap; } const z = L.mov[n]; L.gx = z.x + Math.min(z.w - 1, len * .7); L.dyn = false;
    const slack = reach(g, h, v) - gap; if (slack < 0) return { L, slack, T: null }; const s = init(L), I = []; let i = 0, hold = 0;
    while (!s.dead && !s.won && I.length < 3000) { const e = L.mov[i], cut = e.x + e.w + PW / 2 - Math.max(v * DT * 1.2, slack / 2); let J = 0; if (hold) { J = s.on ? 0 : 1; if (!J) { hold = 0; i++; } } else if (i < n && s.on && s.x + v * DT >= cut) { J = 1; hold = 1; } I.push([1, J]); step(L, s, 1, J); }
    return { L, slack, T: replay(L, I), won: s.won };
  }
  // 行けなかったとき：どこで止まったか・なぜか
  function why(L, S) {
    if (!S.best) return { x: L.sx + .5, y: L.sy + 1, kind: 'start' }; const bx = Math.floor(S.best[0]), by = Math.round(S.best[1]), surf = (x, y) => y >= 0 && y < R && (L.at(x, y) === F || L.at(x, y) === ICE || L.at(x, y) === ONE || L.at(x, y) === CRB) && (y === 0 || ![F, ICE, CRB, DOOR].includes(L.at(x, y - 1)));
    const o = { x: S.best[0], y: S.best[1], kind: 'other' }, dir = L.gx >= bx ? 1 : -1; let e = bx; while (surf(e + dir, by)) e += dir;
    for (let k = 1; k <= 24; k++) { const x = e + dir * k; if (x < 0 || x >= L.w) break; for (let y = 0; y < R; y++) if (surf(x, y) && !(y > 0 && S.stand[x * R + y - 1])) { const up = by - y; if (k - 1 > 0 && up <= L.h) { o.kind = 'gap'; o.gap = k - 1; o.up = up; o.x2 = x; o.y2 = y; return o; } if (up > 0) { o.kind = 'high'; o.up = up; o.x2 = x; o.y2 = y; return o; } } }
    if (L.sws.length === 0 && L.c.includes(DOOR)) o.kind = 'door'; return o;
  }

  // ---- あいことば（URLの # のうしろ）：ステージを、64種類の文字にちぢめる ----
  const A64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
  function sum(b, n) { let h = 0x5a3; for (let i = 0; i < n; i++) h = ((h * 33) ^ b[i] ^ (h >> 7)) & 0xfff; return h; }
  function encode(s) {
    const b = [], put = (v, n) => { for (let i = n - 1; i >= 0; i--) b.push(v >> i & 1); }, gam = v => { const n = 31 - Math.clz32(v); put(0, n); put(v, n + 1); };
    put(1, 3); put(s.w - W0, 6); put(s.th, 3); put(s.hs, 3); put(s.hc, 3); put(s.g, 3); put(s.j, 3); put(s.v, 3); s.n.forEach(v => put(v, 4)); put(s.sx, 6); put(s.sy, 4); put(s.gx, 6); put(s.gy, 4); put(clamp(s.t | 0, 0, 16383), 14);
    const n = s.w * R; let i = 0;                          // 「左どなりと同じ」が続く長さ → ちがうマスだけ書く
    while (i < n) { let r = 0; while (i + r < n && s.c[i + r] === (i + r >= R ? s.c[i + r - R] : 0)) r++; gam(r + 1); i += r; if (i < n) { put(s.c[i], 4); i++; } }
    const h = sum(b, b.length); put(h, 12); while (b.length % 6) b.push(0); let o = ''; for (let k = 0; k < b.length; k += 6) o += A64[b[k] << 5 | b[k + 1] << 4 | b[k + 2] << 3 | b[k + 3] << 2 | b[k + 4] << 1 | b[k + 5]]; return o;
  }
  function decode(t) {
    try {
      if (typeof t !== 'string' || t.length < 16 || t.length > 900) return null; const b = []; for (const c of t) { const v = A64.indexOf(c); if (v < 0) return null; for (let i = 5; i >= 0; i--) b.push(v >> i & 1); }
      let p = 0; const get = n => { if (p + n > b.length) throw 0; let v = 0; while (n--) v = v << 1 | b[p++]; return v; }, gam = () => { let n = 0; while (!get(1)) if (++n > 10) throw 0; let v = 1; while (n--) v = v << 1 | get(1); return v; };
      if (get(3) !== 1) return null; const w = get(6) + W0; if (w > W1) return null; const s = blank(w); s.th = get(3); s.hs = get(3); s.hc = get(3); s.g = get(3); s.j = get(3); s.v = get(3); s.n = [get(4), get(4), get(4)]; s.sx = get(6); s.sy = get(4); s.gx = get(6); s.gy = get(4); s.t = get(14);
      if (s.th > 2 || s.hs > 3 || s.hc > 5 || s.g > 6 || s.j > 6 || s.v > 6 || s.sx >= w || s.gx >= w || s.sy >= R || s.gy >= R) return null;
      const n = w * R; s.c.fill(0); let i = 0; while (i < n) { let r = gam() - 1; if (i + r > n) return null; while (r--) { s.c[i] = i >= R ? s.c[i - R] : 0; i++; } if (i < n) s.c[i++] = get(4); }
      const q = p; if (get(12) !== sum(b, q)) return null; if (b.length - p > 5) return null; clean(s); return s;
    } catch (e) { return null; }
  }
  function clean(s) { s.c[s.sx * R + s.sy] = 0; s.c[s.gx * R + s.gy] = 0; if (s.sx === s.gx && s.sy === s.gy) s.gx = s.sx > 5 ? 0 : s.w - 1; return s; }

  return { R, DT, P, G, JH, SP, PW, PH, COY, BUF, W0, W1, CH, SKILL, F, ONE, CRB, ICE, SPR, MH, MV, SPK, WLK, FLY, WND, SW, DOOR, SEED, CP, clamp, rng, gauss, tri, soft, blank, copy, make, compile, init, clone, step, solid, gone, movX, movY, wkX, flY, airT, reach, solver, replay, tune, runner, rate, check, best, bestG, why, field, lab, tuneG, encode, decode, clean, presses };
})();
// ================= 見本の10面（だんだん部品をおぼえる順） =================
const SAMPLES = [
  { t: '床と穴', w: 34, s: [2, 6], e: [31, 6], th: 0, n: [7, 0, 1], gr: [[0, 9, 7], [12, 18, 7], [21, 25, 7], [28, 33, 7]], p: '*5,5 *10,4 *11,4 *15,5 *19,4 *20,4 *23,4 *26,4 *27,4' },
  { t: 'うすい床', w: 36, s: [2, 6], e: [33, 4], th: 1, hc: 1, hs: 1, n: [0, 1, 4], gr: [[0, 8, 7], [15, 20, 7], [29, 35, 5]], p: '=10-12,5 =17-19,5 =22-23,4 =26-27,5 *9,4 *11,3 *14,4 *18,3 *21,2 *22,2 *25,3 *31,3' },
  { t: 'とげ', w: 38, s: [2, 6], e: [35, 6], th: 0, hc: 2, n: [2, 0, 2], gr: [[0, 12, 7], [15, 23, 7], [26, 37, 7]], p: '^8,6 ^19,6 ^30-31,6 *8,3 *12,5 *13,4 *19,3 *22,5 *24,4 *30,3 *31,3 C15,6 C26,6' },
  { t: 'ばね', w: 40, s: [2, 6], e: [37, 2], th: 1, hc: 3, hs: 2, n: [1, 1, 2], gr: [[0, 8, 7], [9, 14, 4], [17, 24, 7], [27, 31, 5], [34, 39, 3]], p: 'B8,6 B24,6 B31,4 *8,3 *8,2 *12,2 *19,5 *24,2 *26,1 *31,1 ^20,6 C17,6 C27,4' },
  { t: '動く床', w: 42, s: [2, 6], e: [39, 6], th: 2, hc: 4, n: [15, 5, 9], gr: [[0, 7, 7], [13, 19, 7], [24, 28, 6], [34, 41, 7]], p: 'H8,7 V20,7 H29,6 *10,5 *12,5 *17,5 *21,3 *22,3 *26,4 *30,4 *33,4 C16,6 C25,5' },
  { t: '歩くてき', w: 42, s: [2, 6], e: [39, 6], th: 0, hc: 5, hs: 3, n: [9, 2, 0], gr: [[0, 15, 7], [18, 28, 7], [31, 41, 7]], p: 'w10,6 w24,6 w34,6 =22-25,4 =8-11,4 *9,2 *10,2 *16,5 *17,5 *23,2 *25,2 *29,4 *34,3 C18,6 C31,6' },
  { t: 'くずれる床とすべる床', w: 44, s: [2, 6], e: [41, 6], th: 1, hc: 0, hs: 1, n: [3, 6, 3], gr: [[0, 5, 7], [16, 17, 7], [27, 30, 7], [36, 43, 7]], p: '%7-9,7 %11-14,6 ~18-26,7 ^23,6 %32-34,6 *8,5 *12,4 *13,4 *20,5 *23,3 *26,5 *33,4 *34,4 C16,6 C28,6' },
  { t: 'ふき上げる風', w: 42, s: [2, 6], e: [39, 6], th: 2, hc: 2, hs: 2, n: [12, 13, 7], gr: [[0, 6, 7], [12, 16, 4], [23, 26, 7], [33, 41, 7]], p: '|8-10,3-8 |18-20,4-8 f29,5 f31,5 =28-31,7 ^36,6 w35,6 *9,3 *9,1 *14,2 *19,3 *24,5 *30,3 C13,3 C24,6' },
  { t: 'スイッチととびら', w: 44, s: [2, 6], e: [41, 6], th: 1, hc: 5, hs: 3, n: [8, 6, 10], gr: [[0, 14, 7], [17, 25, 7], [29, 43, 7], [22, 22, 0, 3], [35, 35, 0, 3]], p: 'D22,4-6 =16-19,5 =11-15,4 S11,3 *12,2 *18,3 *8,4 w10,6 %26-28,7 ^33-34,6 w39,6 *27,5 *33,3 *37,5 C24,6 *20,5' },
  { t: 'ぜんぶの まとめ', w: 58, s: [2, 6], e: [55, 3], th: 2, hc: 1, hs: 0, n: [6, 5, 9], gr: [[0, 6, 7], [14, 18, 7], [25, 31, 7], [40, 43, 7], [50, 57, 4]], p: 'H8,7 ^17,6 %20-23,6 w28,6 B31,6 =34-37,3 f39,5 S36,2 C14,6 C25,6 C41,6 D50,1-3 |46-48,3-8 *10,5 *12,5 *21,4 *23,4 *28,4 *32,2 *38,2 *42,5 *47,1 *53,2' },
].map(d => ({ name: d.t, s: Core.make(d) }));
"""

ART = r"""
// ================= ART：3つの世界の絵。1マス＝100 の大きさでかいて、必要な大きさに焼いておく =================
const Art = (() => {
  const { R, F, ONE, CRB, ICE, SPR, MH, MV, SPK, WLK, FLY, WND, SW, DOOR, SEED, CP } = Core, TAU = 6.283185307;
  const mk = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.ceil(w)); c.height = Math.max(1, Math.ceil(h)); return c; };
  let S = 1;                                               // いま焼いている倍率（影の大きさに使う）
  const sh = (g, b, x, y, c) => { g.shadowBlur = b * S; g.shadowOffsetX = x * S; g.shadowOffsetY = y * S; g.shadowColor = c; }, ns = g => { g.shadowColor = 'transparent'; };
  const LG = (g, x0, y0, x1, y1, ...c) => { const q = g.createLinearGradient(x0, y0, x1, y1); c.forEach((v, i) => q.addColorStop(i / (c.length - 1), v)); return q; };
  const RG = (g, x, y, r, ...c) => { const q = g.createRadialGradient(x, y, 0, x, y, r); c.forEach((v, i) => q.addColorStop(i / (c.length - 1), v)); return q; };
  const pa = (g, d, c) => { g.fillStyle = c; g.fill(typeof d === 'string' ? new Path2D(d) : d); };
  const el = (g, x, y, a, b, c, r = 0) => { g.fillStyle = c; g.beginPath(); g.ellipse(x, y, a, b, r, 0, TAU); g.fill(); };
  const ln = (g, d, c, w) => { g.strokeStyle = c; g.lineWidth = w; g.lineCap = g.lineJoin = 'round'; g.stroke(typeof d === 'string' ? new Path2D(d) : d); };
  const rr = (x, y, w, h, r) => { const p = new Path2D(); p.roundRect(x, y, w, h, r); return p; };
  const PS = 'rgba(52,28,10,.42)';
  // 切り紙：影・紙の面・上のふちの光
  function pap(g, d, c, up = 5) { const p = typeof d === 'string' ? new Path2D(d) : d; g.save(); sh(g, up * 1.3, up * .5, up, PS); g.fillStyle = c; g.fill(p); ns(g); g.clip(p); g.strokeStyle = 'rgba(255,255,255,.42)'; g.lineWidth = 3; g.stroke(p); g.translate(-2, -3); g.strokeStyle = 'rgba(40,20,0,.13)'; g.lineWidth = 4; g.stroke(p); g.restore(); }
  function glow(g, x, y, r, c) { g.save(); g.globalCompositeOperation = 'lighter'; el(g, x, y, r, r, RG(g, x, y, r, c, c.replace(/[\d.]+\)$/, '0)'))); g.restore(); }

  const TH = [
    { name: 'きりがみの森', sub: '重ねた紙と、夕あかり', ui: '#a8432c', ink: '#3b2413', sky: '#f3dcae', light: '#fff3d0', dust: '#e9cfa0' },
    { name: 'おかしの台所', sub: 'カステラの床、クリームの山', ui: '#b2475e', ink: '#4a2418', sky: '#d5e9dc', light: '#fffdf2', dust: '#fff2dc' },
    { name: 'よるの海', sub: '光るサンゴと、海の生きもの', ui: '#147a86', ink: '#04202f', sky: '#0b3a57', light: '#b9fff0', dust: '#9fd8d8' }];

  // ---------- 部品の絵 ----------  f＝動きの番号（0〜1）
  const SPRITE = [{ // 0：きりがみの森
    [ONE](g) { pap(g, 'M-3 6 Q20 0 50 3 T103 5 Q106 18 96 22 Q60 30 30 25 Q4 27 -3 18Z', LG(g, 0, 0, 0, 28, '#b5793f', '#8a5528')); ln(g, 'M8 12 Q40 7 90 13 M20 19 Q50 15 74 19', 'rgba(70,35,10,.35)', 2.5); pap(g, 'M62 22 Q74 26 72 42 Q58 38 62 22Z', '#5d9a63', 3); pap(g, 'M70 22 Q86 24 90 36 Q74 38 70 22Z', '#87b562', 3); pap(g, 'M14 22 Q8 34 16 44 Q28 34 14 22Z', '#5d9a63', 3); },
    [CRB](g) { pap(g, 'M2 3 L30 0 L52 4 L78 1 L98 3 L95 40 L70 52 L50 45 L26 54 L5 42Z', LG(g, 0, 0, 0, 54, '#e8a552', '#c4702e')); ln(g, 'M22 2 L30 24 L18 48 M30 24 L52 30 L48 45 M52 30 L70 14 L66 3 M70 14 L95 26', 'rgba(110,50,12,.6)', 3); g.setLineDash([5, 6]); ln(g, 'M8 9 L92 9', 'rgba(255,245,215,.8)', 2.5); g.setLineDash([]); },
    [ICE](g) { const p = rr(-1, 0, 102, 101, 3); g.fillStyle = LG(g, 0, 0, 100, 100, '#dfe6ec', '#9fb0c0', '#f4f8fb', '#8ea2b4'); g.fill(p); g.save(); g.clip(p); pa(g, 'M0 0 L34 0 L10 100 L0 100Z M60 0 L76 0 L50 100 L36 100Z', 'rgba(255,255,255,.42)'); ln(g, 'M0 38 L100 22 M0 74 L100 60', 'rgba(70,95,120,.25)', 2); g.restore(); pa(g, rr(-1, 0, 102, 9, 3), 'rgba(255,255,255,.9)'); },
    [SPR](g, f) { const t = 48 + f * 34; for (let i = 3; i >= 0; i--) { const y = 98 - (i + 1) * (98 - t) / 4, h = (98 - t) / 4; pap(g, `M14 ${y + h} L86 ${y + h} L${78} ${y + h / 2} L86 ${y} L14 ${y} L22 ${y + h / 2}Z`, i % 2 ? '#e2573d' : '#f7e3c0', 2); } pap(g, rr(6, t - 9, 88, 13, 5), LG(g, 0, t - 9, 0, t + 5, '#f06a4c', '#b93b28')); ln(g, `M42 ${t - 3} L50 ${t - 7} L58 ${t - 3}`, '#fff3d6', 3); },
    [MH](g) { ln(g, 'M22 -26 L22 6 M178 -26 L178 6', 'rgba(90,55,25,.0)', 2); pap(g, 'M-2 8 Q30 -6 100 0 Q176 -6 202 6 Q196 34 160 40 Q100 50 44 41 Q6 34 -2 8Z', LG(g, 0, 0, 0, 44, '#7fb069', '#3f7a55'), 7); ln(g, 'M6 11 Q100 24 194 9 M40 14 L54 35 M80 17 L88 40 M120 17 L116 40 M158 14 L146 36', 'rgba(20,60,40,.4)', 3); ln(g, 'M10 5 Q100 -5 190 4', 'rgba(255,255,230,.6)', 3); },
    [SPK](g) { for (const [x, h, w, c] of [[26, 46, 15, '#5b3a55'], [74, 48, 15, '#5b3a55'], [50, 62, 17, '#8c3f5a'], [12, 28, 11, '#a34d62'], [90, 28, 11, '#a34d62']]) pap(g, `M${x - w} 100 Q${x - w * .3} ${100 - h * .5} ${x} ${100 - h} Q${x + w * .3} ${100 - h * .5} ${x + w} 100Z`, c, 4); pap(g, 'M-2 100 Q8 80 22 90 Q36 78 50 90 Q64 78 78 90 Q92 80 102 100Z', '#3f2a44', 4); },
    [WLK](g, f) { const b = Math.sin(f * TAU) * 3, k = Math.cos(f * TAU) * 9; for (const [x, s] of [[30, 1], [44, -1], [58, 1], [70, -1]]) pap(g, `M${x - 5} 84 L${x + 6} 84 L${x + 5 + k * s} 100 L${x - 5 + k * s} 100Z`, '#4b3428', 2); g.translate(0, b); for (let i = 0; i < 7; i++) { const a = -2.75 + i * .37, c = Math.cos(a), s = Math.sin(a); pap(g, `M${48 + c * 20 - s * 9} ${78 + s * 18 + c * 9} L${48 + c * 54} ${78 + s * 52} L${48 + c * 20 + s * 9} ${78 + s * 18 - c * 9}Z`, i % 2 ? '#6b4a86' : '#8860a0', 3); } pap(g, 'M12 84 Q12 48 46 44 Q74 46 80 68 L97 78 L80 87Z', LG(g, 20, 40, 70, 90, '#a679ba', '#694785')); pap(g, 'M66 66 L97 78 L70 87 Q60 76 66 66Z', '#f0d2a8', 2); el(g, 97, 78, 4.5, 4, '#33202e'); el(g, 74, 72, 4.5, 5.5, '#33202e'); el(g, 75.5, 70, 1.6, 1.8, '#fff'); ln(g, 'M66 63 L78 66', '#33202e', 3); },
    [FLY](g, f) { const w = Math.sin(f * TAU) * .75; g.translate(50, 50); for (const s of [-1, 1]) { g.save(); g.scale(s, 1); g.rotate(-w * .5); pap(g, 'M4 -4 L48 -34 L52 -2 L30 8Z', '#e08b3c', 4); pap(g, 'M4 2 L38 8 L30 34 L8 14Z', '#c05a34', 3); pa(g, 'M22 -12 L42 -24 L44 -8Z', 'rgba(255,240,200,.65)'); g.restore(); } pap(g, 'M-9 -16 L0 -26 L9 -16 L7 18 L0 32 L-7 18Z', '#54304a', 3); el(g, -4, -14, 3.4, 4, '#ffe9a8'); el(g, 4, -14, 3.4, 4, '#ffe9a8'); el(g, -4, -13, 1.6, 2, '#2a1420'); el(g, 4, -13, 1.6, 2, '#2a1420'); ln(g, 'M-4 -24 L-12 -36 M4 -24 L12 -36', '#54304a', 3); },
    [WND](g, f) { g.globalAlpha = .8; for (let i = 0; i < 3; i++) { const y = ((i / 3 + 1 - f) % 1) * 100, x = 22 + i * 28; g.globalAlpha = .75 * Math.sin(y / 100 * 3.14); pap(g, `M${x - 7} ${y + 5} Q${x} ${y - 12} ${x + 9} ${y - 5} Q${x + 4} ${y + 9} ${x - 7} ${y + 5}Z`, ['#f3b65a', '#7fb069', '#e2573d'][i], 2); } g.globalAlpha = .5; ln(g, `M14 ${92 - f * 30} q6 -16 0 -34 M84 ${98 - f * 40} q-6 -16 0 -30`, '#fffbe8', 4); g.globalAlpha = 1; },
    [SW](g, f) { pap(g, 'M12 100 L18 84 L82 84 L88 100Z', '#6b4327'); const y = f ? 80 : 62; pap(g, `M24 88 L24 ${y + 6} Q50 ${y - 16} 76 ${y + 6} L76 88Z`, LG(g, 0, y - 10, 0, 90, f ? '#a9b48a' : '#ffd060', f ? '#6e7d57' : '#d98a22')); if (!f) glow(g, 50, y, 44, 'rgba(255,200,80,.4)'); },
    [DOOR](g) { pap(g, rr(14, -1, 72, 102, 2), LG(g, 14, 0, 86, 0, '#8f3a2a', '#c4573b', '#8f3a2a')); for (const x of [24, 54]) pa(g, rr(x, 7, 22, 86, 2), '#f6e2ba'); ln(g, 'M35 7 V93 M65 7 V93 M24 36 H46 M24 66 H46 M54 36 H76 M54 66 H76', '#a8482f', 3); },
    [SEED](g, f) { const b = Math.sin(f * TAU) * 4; g.translate(0, b); glow(g, 50, 50, 46, 'rgba(255,205,90,.6)'); ln(g, 'M50 22 Q54 12 62 10', '#5b7a45', 4); pap(g, 'M50 20 Q78 34 70 60 Q62 78 50 82 Q38 78 30 60 Q22 34 50 20Z', LG(g, 30, 25, 65, 80, '#ffe488', '#f0953a'), 4); pa(g, 'M50 32 Q62 44 57 62 Q50 70 44 62 Q38 44 50 32Z', '#fff6cf'); },
    [CP](g, f) { ln(g, 'M34 100 L34 18', '#7a4d2a', 7); const w = Math.sin(f * TAU) * 5; pap(g, `M36 14 Q62 ${6 + w} 88 ${22 + w} L74 ${34 + w} L88 ${50 + w} Q60 ${40 + w} 36 52Z`, f < 0 ? '#c9b48c' : '#e2573d', 4); el(g, 34, 14, 7, 7, '#f3b65a'); },
    goal(g, f) { glow(g, 50, 30, 150, 'rgba(255,200,90,.42)'); pap(g, 'M-16 100 Q-6 60 -14 20 Q-4 -26 50 -46 Q104 -26 114 20 Q106 60 116 100Z', '#5b3a22', 8); pap(g, 'M-4 100 Q4 56 0 24 Q10 -14 50 -30 Q90 -14 100 24 Q96 56 104 100Z', '#8a5a30', 5); pap(g, 'M12 100 L12 32 Q50 -14 88 32 L88 100Z', RG(g, 50, 56, 70, '#fffbe0', '#ffd873', '#ee9a3c'), 3); ln(g, 'M50 14 V100 M12 58 H88', 'rgba(150,75,20,.55)', 4); pap(g, 'M-34 -20 Q-20 -64 20 -56 Q50 -92 84 -58 Q124 -62 134 -18 Q96 -36 72 -26 Q46 -42 22 -24 Q-6 -34 -34 -20Z', '#4f8f63', 7); pap(g, 'M-14 -32 Q10 -56 34 -38 Q58 -62 88 -40 Q104 -46 114 -30 Q86 -30 60 -30 Q20 -34 -14 -32Z', '#86b867', 4); }
  }, { // 1：おかしの台所
    [ONE](g) { sh(g, 6, 2, 5, 'rgba(90,40,20,.4)'); pa(g, rr(-2, 1, 104, 24, 4), LG(g, 0, 0, 0, 26, '#f3cf8d', '#cf9449')); ns(g); pa(g, rr(-1, 10, 102, 6, 1), '#fff4df'); g.globalAlpha = .5; for (let x = 6; x < 100; x += 16) ln(g, `M${x} 3 l8 6 M${x + 8} 3 l-8 6 M${x} 18 l8 5 M${x + 8} 18 l-8 5`, '#a96a2b', 2); g.globalAlpha = 1; ln(g, 'M2 3 H98', 'rgba(255,255,255,.7)', 2.5); },
    [CRB](g) { sh(g, 6, 2, 5, 'rgba(90,40,20,.4)'); pa(g, 'M4 2 Q50 -3 97 2 Q104 22 96 42 Q50 52 6 43 Q-3 22 4 2Z', LG(g, 0, 0, 0, 48, '#d99a52', '#9d5a26')); ns(g); for (const [x, y, r] of [[22, 16, 7], [58, 12, 6], [80, 26, 7], [40, 32, 6], [14, 32, 4], [66, 36, 4]]) { el(g, x, y, r, r * .8, '#4a2412'); el(g, x - 1.5, y - 2, r * .4, r * .3, 'rgba(255,220,190,.6)'); } ln(g, 'M34 2 L42 18 L33 30 L38 46 M42 18 L66 24 L74 45 M66 24 L72 3', 'rgba(70,30,8,.7)', 3); ln(g, 'M8 4 Q50 0 92 4', 'rgba(255,235,200,.75)', 3); },
    [ICE](g) { const p = rr(-1, 0, 102, 101, 3); g.fillStyle = LG(g, 0, 0, 0, 100, '#f7b3c6', '#e0688c', '#b83f68'); g.fill(p); g.save(); g.clip(p); g.globalAlpha = .55; el(g, 28, 58, 12, 16, '#f9d2dd', .4); el(g, 72, 44, 9, 12, '#f9d2dd', -.3); el(g, 62, 82, 14, 9, '#f9d2dd'); g.globalAlpha = 1; pa(g, 'M10 16 L26 16 L14 60 L6 60Z', 'rgba(255,255,255,.4)'); g.restore(); pa(g, rr(-1, 0, 102, 12, 4), 'rgba(255,240,246,.92)'); },
    [SPR](g, f) { const t = 42 + f * 34, h = 97 - t; sh(g, 6, 2, 4, 'rgba(90,40,20,.35)'); el(g, 50, 97, 46, 6, '#eef3f2'); ns(g); pa(g, `M20 ${t + 4} Q50 ${t - 5} 80 ${t + 4} Q${88 + f * 10} ${t + h * .6} ${86 + f * 8} 96 Q50 104 ${14 - f * 8} 96 Q${12 - f * 10} ${t + h * .6} 20 ${t + 4}Z`, LG(g, 14, 0, 88, 0, '#ffe08a', '#ffd25c', '#eba53a')); pa(g, `M19 ${t + 5} Q50 ${t - 7} 81 ${t + 5} Q84 ${t + h * .32} 78 ${t + h * .3} Q70 ${t + h * .2} 64 ${t + h * .4} Q56 ${t + h * .55} 50 ${t + h * .3} Q40 ${t + h * .22} 34 ${t + h * .42} Q24 ${t + h * .5} 19 ${t + 5}Z`, LG(g, 0, t, 0, t + h * .5, '#8c4a1c', '#5f2c0d')); el(g, 40, t + 3, 14, 2.6, 'rgba(255,235,200,.65)', -.08); el(g, 26, t + h * .66, 4, h * .16, 'rgba(255,255,255,.55)', .1); },
    [MH](g) { sh(g, 8, 2, 7, 'rgba(90,40,20,.4)'); pa(g, 'M0 8 Q100 -4 200 8 L196 20 Q100 34 4 20Z', LG(g, 0, 0, 0, 32, '#fbfdfd', '#b8cdd0', '#eef6f6')); ns(g); pa(g, 'M190 6 Q236 -4 246 6 Q250 14 238 17 Q212 14 192 20Z', LG(g, 0, 0, 0, 20, '#f4fafa', '#a3babd')); pa(g, 'M8 7 Q100 -5 192 7 Q180 12 160 9 Q150 20 140 9 Q100 5 62 9 Q50 24 40 10 Q20 10 8 7Z', '#fff9ec'); ln(g, 'M14 5 Q100 -6 186 5', '#fff', 3); ln(g, 'M10 21 Q100 32 190 21', 'rgba(60,100,110,.35)', 2); },
    [SPK](g) { sh(g, 4, 2, 3, 'rgba(60,40,40,.4)'); for (const x of [16, 39, 62, 85]) pa(g, `M${x - 6} 92 L${x - 4.5} 50 Q${x} 32 ${x + 4.5} 50 L${x + 6} 92Z`, LG(g, x - 6, 0, x + 6, 0, '#f7fbfb', '#c3d0d3', '#7f9297')); pa(g, 'M4 86 Q50 98 97 86 L96 101 L5 101Z', LG(g, 0, 84, 0, 101, '#dfe8ea', '#8ea1a6')); ns(g); ln(g, 'M7 90 Q50 100 94 90', 'rgba(255,255,255,.9)', 2.5); },
    [WLK](g, f) { const b = Math.abs(Math.sin(f * TAU)) * 4, k = Math.cos(f * TAU) * 9; for (const [x, s] of [[36, 1], [62, -1]]) { ln(g, `M${x} 78 L${x + k * s} 93`, '#7a4120', 6); el(g, x + 4 + k * s, 95.5, 10, 5, '#4a1f10'); }
      g.translate(0, -b); const D = new Path2D(), I = new Path2D(); D.arc(50, 46, 42, 0, TAU); D.closePath(); D.moveTo(53, 40); D.arc(42, 40, 11, 0, TAU); for (let i = 0; i <= 60; i++) { const a = i / 60 * TAU, r = 36 + 2.6 * Math.sin(a * 7 + .6); I.lineTo(50 + Math.cos(a) * r, 44 + Math.sin(a) * r); } I.closePath(); I.moveTo(56.5, 40); I.arc(42, 40, 14.5, 0, TAU);
      g.save(); sh(g, 6, 2, 5, 'rgba(90,40,20,.38)'); g.fillStyle = LG(g, 20, 4, 70, 90, '#f3c77f', '#d99a4e', '#a9662c'); g.fill(D, 'evenodd'); ns(g); g.fillStyle = LG(g, 24, 8, 70, 84, '#b99af0', '#8760cf', '#6541a8'); g.fill(I, 'evenodd'); g.restore(); ln(g, 'M22 30 Q31 14 48 12', 'rgba(255,255,255,.75)', 5); ln(g, 'M33 50 Q41 56 51 51', 'rgba(60,25,90,.35)', 4);
      for (const [x, y, a, c] of [[22, 46, .8, '#ffe08a'], [31, 64, 2.2, '#fff'], [48, 70, .3, '#8fe3d0'], [60, 20, 1.2, '#ffe08a'], [74, 30, 2.4, '#fff'], [35, 23, 2.6, '#8fe3d0'], [64, 34, .2, '#ff9ab5']]) ln(g, `M${x - Math.cos(a) * 3.6} ${y - Math.sin(a) * 3.6} L${x + Math.cos(a) * 3.6} ${y + Math.sin(a) * 3.6}`, c, 4);
      el(g, 64, 51, 7, 8, '#fff'); el(g, 80, 48, 6, 7.5, '#fff'); el(g, 66.5, 52.5, 3.4, 4.4, '#2b1440'); el(g, 82, 49.5, 3, 4.2, '#2b1440'); el(g, 65.4, 50.8, 1.2, 1.4, '#fff'); el(g, 81, 47.8, 1.1, 1.3, '#fff'); ln(g, 'M55 40 L69 44 M87 38 L76 42', '#3d2168', 3.8); ln(g, 'M67 67 Q74 62 81 65', '#3d2168', 3.4); },
    [FLY](g, f) { const w = Math.abs(Math.sin(f * TAU)); g.translate(50, 50); g.globalAlpha = .75; for (const s of [-1, 1]) { g.save(); g.translate(-2, -14); g.rotate(s * .5 - .3); g.scale(1, .45 + w * .6); el(g, 0, -20, 13, 24, LG(g, 0, -44, 0, 0, '#ffffff', '#cfe9ec')); g.restore(); } g.globalAlpha = 1; sh(g, 4, 2, 4, 'rgba(90,40,20,.35)'); pa(g, 'M-38 4 L-28 -10 Q0 -26 28 -10 Q38 2 28 14 Q0 28 -28 14Z', LG(g, 0, -20, 0, 24, '#ffd45e', '#e0932a')); ns(g); g.save(); g.clip(new Path2D('M-38 4 L-28 -10 Q0 -26 28 -10 Q38 2 28 14 Q0 28 -28 14Z')); for (const x of [-20, -4]) pa(g, `M${x} -26 Q${x + 7} 0 ${x} 28 L${x + 9} 28 Q${x + 16} 0 ${x + 9} -26Z`, '#4a2412'); g.restore(); el(g, 20, -4, 5.5, 6.5, '#fff'); el(g, 22, -3, 3, 4, '#2c1208'); ln(g, 'M13 -13 L25 -10', '#2c1208', 3); ln(g, 'M18 -17 Q22 -30 32 -30 M10 -19 Q10 -32 20 -34', '#4a2412', 3); },
    [WND](g, f) { for (let i = 0; i < 3; i++) { const u = (i / 3 + f) % 1, y = 104 - u * 108, x = 26 + i * 24 + Math.sin(u * 6 + i * 2) * 9; g.globalAlpha = .55 * Math.sin(u * 3.14); el(g, x, y, 15 + u * 9, 13 + u * 8, RG(g, x, y, 24, '#ffffff', 'rgba(255,255,255,0)')); } g.globalAlpha = .55; ln(g, `M20 ${96 - f * 30} q8 -14 0 -28 q-7 -10 0 -18 M80 ${100 - f * 30} q-8 -14 0 -28`, '#ffffff', 5); g.globalAlpha = 1; },
    [SW](g, f) { sh(g, 5, 2, 4, 'rgba(90,40,20,.35)'); pa(g, 'M10 100 Q12 84 30 84 L70 84 Q88 84 90 100Z', '#e8eeee'); const y = f ? 80 : 58; pa(g, `M24 88 Q20 ${y} 50 ${y - 4} Q80 ${y} 76 88Z`, RG(g, 42, y + 6, 44, f ? '#d8e6c8' : '#ff9aa8', f ? '#8ba37a' : '#d3324e')); ns(g); if (!f) el(g, 40, y + 6, 8, 4, 'rgba(255,255,255,.8)', -.4); },
    [DOOR](g) { sh(g, 5, 2, 4, 'rgba(60,20,10,.4)'); pa(g, rr(10, -1, 80, 102, 3), LG(g, 10, 0, 90, 0, '#6b3416', '#8c4a22', '#532509')); ns(g); for (const [x, y] of [[16, 5], [52, 5], [16, 53], [52, 53]]) { pa(g, rr(x, y, 32, 42, 4), LG(g, x, y, x + 32, y + 42, '#a86232', '#5d2a0e')); ln(g, `M${x + 3} ${y + 39} V${y + 3} H${x + 29}`, 'rgba(255,215,170,.5)', 2.5); } },
    [SEED](g, f) { g.translate(50, 50 + Math.sin(f * TAU) * 4); glow(g, 0, 0, 46, 'rgba(255,240,190,.55)'); g.rotate(Math.sin(f * TAU) * .12); sh(g, 4, 2, 3, 'rgba(120,50,40,.35)'); for (const [x, y, c] of [[-14, 12, '#d32f48'], [14, 10, '#e2435a']]) { ln(g, `M${x} ${y - 10} Q${x * .4} -22 6 -34`, '#6a8f3e', 4); el(g, x, y, 17, 17, RG(g, x - 6, y - 7, 25, '#ff9aa2', c, '#97132e')); el(g, x - 6, y - 7, 4.5, 3, 'rgba(255,255,255,.9)', -.5); } ns(g); pa(g, 'M6 -34 Q22 -46 34 -34 Q22 -24 6 -34Z', '#83b04a'); },
    [CP](g, f) { sh(g, 4, 2, 3, 'rgba(90,40,20,.35)'); pa(g, rr(28, 34, 22, 66, 4), '#fff6ee'); g.save(); g.clip(rr(28, 34, 22, 66, 4)); for (let i = 0; i < 5; i++) ln(g, `M20 ${48 + i * 16} L58 ${34 + i * 16}`, f < 0 ? '#c5c0b8' : '#e2607c', 6); g.restore(); ns(g); ln(g, 'M39 34 V26', '#4a2412', 3); if (f >= 0) { const w = Math.sin(f * TAU) * 3; glow(g, 39, 14, 40, 'rgba(255,180,60,.6)'); pa(g, `M39 28 Q26 18 ${39 + w} -4 Q52 18 39 28Z`, LG(g, 0, -4, 0, 28, '#ffef9a', '#ff8a2e')); } },
    goal(g, f) { glow(g, 50, 30, 150, 'rgba(255,240,190,.5)'); sh(g, 8, 3, 6, 'rgba(90,40,20,.4)'); el(g, 50, 98, 82, 9, '#f3f7f6'); pa(g, 'M-20 96 L-20 52 Q50 40 120 52 L120 96 Q50 108 -20 96Z', LG(g, -20, 0, 120, 0, '#fff3da', '#f6d9a8', '#d8a765')); ns(g); pa(g, 'M-20 70 Q50 82 120 70 L120 80 Q50 92 -20 80Z', '#d64a63'); sh(g, 5, 2, 4, 'rgba(90,40,20,.3)'); pa(g, 'M-24 54 Q50 36 124 54 Q124 68 112 68 Q104 58 94 66 Q82 78 70 66 Q58 60 48 70 Q36 80 26 67 Q14 60 4 70 Q-8 76 -12 64 Q-24 66 -24 54Z', '#fffdf8'); pa(g, 'M8 50 L8 8 Q50 0 92 8 L92 50 Q50 60 8 50Z', LG(g, 8, 0, 92, 0, '#ffe3ea', '#f3a9bb', '#cf7189')); pa(g, 'M4 10 Q50 -8 96 10 Q96 24 86 22 Q76 14 68 22 Q58 30 48 22 Q36 16 28 24 Q16 30 12 20 Q4 20 4 10Z', '#fffdf8'); ns(g); for (const x of [22, 50, 78]) { el(g, x, -6, 11, 12, RG(g, x - 4, -10, 16, '#ff8a8f', '#d11f3a')); pa(g, `M${x - 7} -16 L${x} -11 L${x + 7} -16 L${x} -20Z`, '#5f9a3c'); } ln(g, 'M36 0 V-38 M64 0 V-38', '#8fd0d6', 5); for (const x of [36, 64]) { const w = Math.sin(f * TAU + x) * 2; glow(g, x, -50, 34, 'rgba(255,190,70,.7)'); pa(g, `M${x} -38 Q${x - 9} -46 ${x + w} -62 Q${x + 9} -46 ${x} -38Z`, LG(g, 0, -62, 0, -38, '#fff3a8', '#ff8a2e')); } }
  }, { // 2：よるの海
    [ONE](g) { sh(g, 7, 0, 5, 'rgba(0,8,20,.55)'); pa(g, 'M-3 5 Q24 -3 50 3 T103 4 Q108 14 94 20 Q74 32 50 25 Q26 32 8 21 Q-8 16 -3 5Z', LG(g, 0, 0, 0, 30, '#ff9e8a', '#b9456b')); ns(g); ln(g, 'M2 6 Q26 0 50 5 T98 6', 'rgba(255,230,215,.85)', 3); for (const x of [18, 44, 72]) el(g, x, 15, 4, 2.6, 'rgba(90,20,60,.45)'); },
    [CRB](g) { sh(g, 6, 0, 5, 'rgba(0,8,20,.5)'); pa(g, 'M3 10 Q14 -4 32 3 Q50 -6 68 3 Q88 -4 98 10 Q100 30 84 42 Q50 54 16 42 Q0 30 3 10Z', LG(g, 0, 0, 0, 48, '#f3e6d6', '#b58fa0')); ns(g); ln(g, 'M50 46 L50 2 M50 46 L28 5 M50 46 L72 5 M50 46 L10 14 M50 46 L90 14', 'rgba(120,70,100,.55)', 3); ln(g, 'M32 4 L40 18 L30 28 M70 6 L62 20 L74 30', 'rgba(60,20,50,.8)', 3); },
    [ICE](g) { const p = rr(-1, 0, 102, 101, 3); g.fillStyle = LG(g, 0, 0, 0, 100, '#3fae84', '#1c7566', '#0e4a50'); g.fill(p); g.save(); g.clip(p); for (let i = 0; i < 5; i++) { const x = 8 + i * 22; pa(g, `M${x} 0 Q${x + 14} 30 ${x} 60 Q${x - 8} 84 ${x + 4} 104 L${x + 14} 104 Q${x + 6} 84 ${x + 14} 60 Q${x + 24} 30 ${x + 12} 0Z`, i % 2 ? 'rgba(130,230,170,.35)' : 'rgba(6,50,50,.35)'); } g.restore(); pa(g, 'M-1 0 H101 V10 Q88 18 76 11 Q60 20 48 11 Q34 19 22 11 Q10 18 -1 10Z', LG(g, 0, 0, 0, 16, '#d6ffe4', '#69d6a2')); },
    [SPR](g, f) { const t = 44 + f * 32; for (let i = 0; i < 7; i++) { const x = 18 + i * 10.6; ln(g, `M${x} 96 Q${x + (i - 3) * (2 + f * 5)} ${t + 26} ${50 + (i - 3) * (12 + f * 3)} ${t + 12}`, i % 2 ? '#ff7fb0' : '#ffb3cf', 9); } sh(g, 6, 0, 0, 'rgba(255,120,190,.7)'); pa(g, `M4 ${t + 9} Q10 ${t - 12} 50 ${t - 13} Q90 ${t - 12} 96 ${t + 9} Q84 ${t + 18} 72 ${t + 10} Q60 ${t + 19} 50 ${t + 11} Q38 ${t + 19} 28 ${t + 10} Q16 ${t + 18} 4 ${t + 9}Z`, LG(g, 0, t - 12, 0, t + 16, '#ffd9ea', '#f0559a')); ns(g); el(g, 38, t - 5, 14, 3, 'rgba(255,255,255,.8)', -.12); pa(g, 'M14 100 Q16 90 50 90 Q84 90 86 100Z', '#7a2a5c'); },
    [MH](g, f) { const w = Math.sin(f * TAU) * 12; pa(g, `M150 22 Q176 ${44 + w} 158 ${58 + w} Q138 ${44 + w * .5} 134 26Z`, '#2f8f74'); pa(g, `M46 22 Q20 ${40 - w * .6} 34 ${52 - w * .6} Q58 40 62 26Z`, '#2f8f74'); sh(g, 8, 0, 6, 'rgba(0,8,20,.55)'); pa(g, 'M186 14 Q200 -4 220 2 Q234 10 228 20 Q212 30 188 26Z', LG(g, 0, 0, 0, 28, '#8fdc9e', '#3d9c74')); pa(g, 'M-4 10 Q50 -5 100 0 Q160 -5 200 8 Q204 26 176 32 Q100 44 26 32 Q-2 26 -4 10Z', LG(g, 0, 0, 0, 40, '#d9b060', '#8d5a2c', '#5d3a24')); ns(g); g.globalAlpha = .55; ln(g, 'M34 4 L48 30 M72 1 L80 34 M112 1 L110 34 M150 3 L140 31 M14 15 Q100 24 190 14', '#4a2c1a', 3.5); g.globalAlpha = 1; ln(g, 'M4 8 Q100 -4 194 7', 'rgba(255,245,200,.8)', 3); el(g, 217, 9, 3.6, 4.4, '#0b2a2e'); el(g, 218.4, 7.4, 1.3, 1.5, '#fff'); },
    [SPK](g) { sh(g, 6, 0, 0, 'rgba(180,120,255,.65)'); for (let i = 0; i < 11; i++) { const a = -3.02 + i * .29, c = Math.cos(a), s = Math.sin(a), l = i % 2 ? 60 : 50; pa(g, `M${50 - s * 5} ${100 + c * 5} L${50 + c * l * .92} ${100 + s * l} L${50 + s * 5} ${100 - c * 5}Z`, i % 2 ? '#7b57c9' : '#4a2f8f'); } ns(g); pa(g, 'M14 100 Q16 70 50 68 Q84 70 86 100Z', RG(g, 40, 80, 44, '#6b4ab8', '#25174f')); for (const [x, y] of [[36, 84], [54, 78], [68, 90], [48, 93]]) el(g, x, y, 2.6, 2.6, '#c9b2ff'); },
    [WLK](g, f) { const k = Math.sin(f * TAU) * 7; for (const [x, s] of [[24, 1], [36, -1], [64, 1], [76, -1]]) ln(g, `M${50 + (x - 50) * .7} 78 L${x + (x - 50) * .25} ${80 - k * s * .4} L${x + (x - 50) * .1 + k * s * .5} 98`, '#a63826', 6); sh(g, 6, 0, 4, 'rgba(0,8,20,.5)'); for (const s of [-1, 1]) { g.save(); g.translate(50 + s * 38, 58 - k * s * .5); g.scale(s, 1); pa(g, 'M-6 10 Q-8 -18 12 -26 Q8 -12 14 -10 Q22 -16 22 -24 Q32 -4 14 12Z', LG(g, 0, -24, 0, 12, '#ff8c5c', '#c03c2a')); g.restore(); } pa(g, 'M10 74 Q14 48 50 46 Q86 48 90 74 Q76 92 50 92 Q24 92 10 74Z', LG(g, 0, 46, 0, 92, '#ff9a66', '#d64a32', '#8f2424')); ns(g); el(g, 36, 56, 16, 5, 'rgba(255,240,210,.5)', -.2); for (const x of [38, 62]) { ln(g, `M${x} 52 V40`, '#d64a32', 5); el(g, x, 36, 8, 8, '#fff'); el(g, x + 1.5, 37, 4, 5, '#0d1c2a'); } ln(g, 'M29 28 L45 32 M71 28 L56 32', '#8f2424', 4); ln(g, 'M42 78 Q50 73 58 78', '#6e1717', 3.5); },
    [FLY](g, f) { const w = Math.sin(f * TAU) * 8; g.translate(50, 50); pa(g, `M-26 0 Q-44 ${-18 + w} -50 ${-10 + w} Q-44 2 -48 ${12 + w} Q-38 ${14 + w * .5} -26 6Z`, '#d99a2e'); sh(g, 6, 0, 4, 'rgba(0,8,20,.45)'); for (let i = 0; i < 14; i++) { const a = i / 14 * TAU, c = Math.cos(a), s = Math.sin(a); pa(g, `M${c * 26 - s * 4} ${s * 24 + c * 4} L${c * 41} ${s * 38} L${c * 26 + s * 4} ${s * 24 - c * 4}Z`, '#c9762a'); } el(g, 0, 0, 31, 28, LG(g, 0, -28, 0, 28, '#f0b13e', '#f7cf72', '#fff0cc')); ns(g); el(g, -6, -14, 14, 6, 'rgba(255,250,220,.55)', -.2); el(g, 13, -6, 8, 9, '#fff'); el(g, 15.5, -5, 4.4, 5.5, '#122'); ln(g, 'M4 -18 L22 -13', '#8a4a16', 4); ln(g, 'M20 10 Q26 6 29 9', '#8a4a16', 3.5); pa(g, `M-6 6 Q-18 ${12 + w} -20 ${4 + w} Q-14 0 -6 2Z`, '#d99a2e'); },
    [WND](g, f) { for (let i = 0; i < 5; i++) { const u = (i * .23 + f) % 1, y = 106 - u * 112, x = 16 + i * 17 + Math.sin(u * 7 + i) * 6, r = 5 + (i % 3) * 4 + u * 4; g.globalAlpha = Math.sin(u * 3.14); el(g, x, y, r, r, 'rgba(150,235,255,.22)'); g.strokeStyle = 'rgba(205,250,255,.9)'; g.lineWidth = 2.5; g.beginPath(); g.arc(x, y, r, 0, TAU); g.stroke(); el(g, x - r * .35, y - r * .4, r * .25, r * .2, '#fff'); } g.globalAlpha = 1; },
    [SW](g, f) { pa(g, 'M4 98 Q4 82 50 80 Q96 82 96 98 Q50 106 4 98Z', LG(g, 0, 80, 0, 102, '#f7d7e4', '#9d6a94')); if (!f) { sh(g, 14, 0, 0, 'rgba(150,255,235,1)'); el(g, 50, 72, 17, 17, RG(g, 44, 64, 26, '#ffffff', '#bff5ec', '#6fb8c4')); ns(g); } else el(g, 50, 82, 14, 8, '#7f9aa3'); pa(g, f ? 'M6 88 Q10 74 50 72 Q90 74 94 88 Q50 80 6 88Z' : 'M6 84 Q2 44 40 34 Q26 58 24 82Z', LG(g, 0, 34, 0, 90, '#ffe9f1', '#b27aa4')); },
    [DOOR](g) { sh(g, 8, 0, 0, 'rgba(255,110,160,.5)'); for (const [x, c] of [[20, '#e8567f'], [50, '#ff8a9c'], [80, '#e8567f']]) { ln(g, `M${x} -4 Q${x + 9} 25 ${x} 50 T${x} 104`, c, 15); } ns(g); for (const [x, y] of [[20, 22], [50, 36], [80, 22], [20, 72], [50, 84], [80, 72]]) ln(g, `M${x} ${y} l14 -11 M${x} ${y + 6} l-13 -9`, '#ff9fb2', 7); for (const x of [18, 48, 78]) ln(g, `M${x} 0 Q${x + 9} 25 ${x} 50 T${x} 100`, 'rgba(255,235,240,.5)', 3); },
    [SEED](g, f) { g.translate(50, 50 + Math.sin(f * TAU) * 5); glow(g, 0, 0, 50, 'rgba(120,255,230,.6)'); el(g, 0, 0, 27, 27, 'rgba(160,240,255,.16)'); g.strokeStyle = 'rgba(210,255,255,.85)'; g.lineWidth = 3; g.beginPath(); g.arc(0, 0, 27, 0, TAU); g.stroke(); el(g, 0, 2, 14, 14, RG(g, -5, -4, 20, '#ffffff', '#ffe9f4', '#e2a8cf')); el(g, -11, -14, 6, 4, 'rgba(255,255,255,.9)', -.7); },
    [CP](g, f) { ln(g, 'M34 100 Q22 60 42 22 Q50 8 62 16', '#3f9c74', 7); if (f >= 0) { glow(g, 64, 32, 56, 'rgba(255,225,120,.75)'); el(g, 64, 32 + Math.sin(f * TAU) * 2, 16, 18, RG(g, 60, 26, 22, '#fffce0', '#ffd45e', '#e08a2a')); } else el(g, 64, 32, 14, 16, '#5b7f8a'); pa(g, 'M22 100 Q30 88 48 100Z', '#2a6a5a'); },
    goal(g, f) { glow(g, 50, 26, 170, 'rgba(130,255,225,.42)'); sh(g, 10, 0, 6, 'rgba(0,8,20,.6)'); pa(g, 'M-26 100 Q-34 30 2 -20 Q30 -70 78 -56 Q58 -44 72 -26 Q124 14 126 100Z', LG(g, -30, 0, 126, 0, '#ffe2cf', '#ff9fa8', '#a4498c')); ns(g); ln(g, 'M-20 62 Q50 40 122 66 M-10 22 Q40 2 104 30 M8 -14 Q36 -28 80 -8', 'rgba(130,40,110,.45)', 5); ln(g, 'M-18 56 Q40 34 100 48 M-4 16 Q36 -2 84 14', 'rgba(255,255,255,.55)', 4); pa(g, 'M12 100 Q8 46 48 42 Q88 46 86 100Z', RG(g, 50, 74, 60, '#ffffff', '#b8fff0', '#2fa9b0')); for (const [x, y, r] of [[-18, 92, 9], [112, 88, 11], [100, 98, 7]]) el(g, x, y, r, r * .8, '#ffd98a'); }
  }];

  // ---------- 主人公 ----------  足もとが (0,0)、右むき
  const COL = [['#f4a53c', '#ffd58a', '#b9641c', '#2f7f8f'], ['#5fae6a', '#b5dd97', '#2f6e4d', '#e2573d'], ['#5d92d6', '#b4d4f4', '#2f5a9e', '#f2b63c'], ['#ec8aa4', '#ffd0d8', '#b04c70', '#5a5fae'], ['#f3ead9', '#ffffff', '#b8a58c', '#c4442b'], ['#6d5a86', '#ab97c6', '#40335a', '#8fd0b0']];
  const COLN = ['みかん', 'はっぱ', 'そら', 'もも', 'しろ', 'よる'], KIND = ['はっぱみみ', 'ことり', 'もこもこ', 'つの'];
  function limb(g, x0, y0, x1, y1, bend, c, w) { const mx = (x0 + x1) / 2 + bend, my = (y0 + y1) / 2; g.strokeStyle = c; g.lineWidth = w; g.lineCap = 'round'; g.beginPath(); g.moveTo(x0, y0); g.quadraticCurveTo(mx, my, x1, y1); g.stroke(); }
  function hero(g, k, c, p) {                              // p: {ph, vx(0-1), vy, on, sq, t, blink}
    const [m, li, dk, ac] = COL[c], run = p.on ? Math.min(1, Math.abs(p.vx)) : 0, a = p.ph * TAU, up = !p.on && p.vy < 0, bob = run ? Math.abs(Math.sin(a)) * 5 : Math.sin((p.t || 0) * 3) * 1.2;
    g.save(); const q = p.sq || 0; g.scale(1 + q * .3, 1 - q * .34); if (!p.on) g.rotate(up ? -.07 : .09); else g.rotate(run * .1);
    const foot = o => { if (!p.on) return up ? (o ? [16, -13] : [-17, -4]) : (o ? [15, -7] : [-13, -10]); if (!run) return [o ? 8 : -9, -3]; const b = a + (o ? 3.1416 : 0); return [Math.cos(b) * 19, -3 - Math.max(0, -Math.sin(b)) * 15]; };
    const leg = (o, cc) => { const [x, y] = foot(o); limb(g, o ? 5 : -5, -26 - bob * .5, x, y - 2, 7, cc, 10); g.fillStyle = cc; g.beginPath(); g.ellipse(x + 4, y - 1.5, 10, 5.5, run ? -.15 : 0, 0, TAU); g.fill(); };
    const hand = o => !p.on ? (up ? (o ? [20, -34] : [-20, -30]) : (o ? [24, -62] : [-23, -60])) : run ? [Math.cos(a + (o ? 0 : 3.1416)) * 18, -31 - bob + Math.sin(a + (o ? 0 : 3.1416)) * 3] : [o ? 14 : -15, -22 - bob * .4];
    // しっぽ
    const w = Math.sin(a * (run ? 1 : 0) + (p.t || 0) * 3) * 5, ty = !p.on ? (up ? 16 : -18) : 0;
    if (k === 0) { g.fillStyle = LG(g, -50, -40, -10, -20, m, dk); g.beginPath(); g.moveTo(-10, -22 - bob); g.bezierCurveTo(-30, -14 + ty * .4, -52, -30 + ty + w, -44, -54 + ty + w); g.bezierCurveTo(-34, -48 + ty * .8, -22, -44, -8, -36 - bob); g.fill(); ln(g, `M-12 ${-28 - bob} Q-30 ${-28 + ty * .5} -41 ${-48 + ty + w}`, li, 2.5); }
    else if (k === 1) { g.fillStyle = dk; for (let i = 0; i < 3; i++) { g.beginPath(); g.ellipse(-24 - i * 3, -30 - bob + i * 6 + ty * .4, 15, 5, .5 - i * .28 + w * .02, 0, TAU); g.fill(); } }
    else if (k === 2) el(g, -22, -30 - bob, 9, 9, li);
    else { ln(g, `M-12 ${-26 - bob} Q-34 ${-16 + ty * .4} -40 ${-38 + ty + w}`, m, 6); el(g, -40, -40 + ty + w, 6, 8, dk, .4); }
    const h1 = hand(0); limb(g, -5, -38 - bob, h1[0], h1[1], -5, dk, 8); leg(0, dk);
    // からだ
    g.fillStyle = LG(g, -18, -50, 18, -14, m, dk); g.beginPath(); g.moveTo(-9, -50 - bob); g.bezierCurveTo(-24, -40 - bob, -21, -15 - bob * .5, 0, -15 - bob * .5); g.bezierCurveTo(21, -15 - bob * .5, 22, -40 - bob, 10, -50 - bob); g.fill(); el(g, 5, -28 - bob, 10, 11, li);
    leg(1, k === 1 ? '#e0882e' : dk === '#b8a58c' ? '#a08a70' : m);
    // あたま
    g.translate(3, -65 - bob); g.rotate(p.on ? Math.sin(a * 2) * .03 * run : up ? -.1 : .1);
    const ear = up ? 12 : !p.on ? -10 : run * 6 + w * .5;
    if (k === 0) for (const [x, r, cc] of [[-13, -.55, dk], [2, -.12, m]]) { g.save(); g.translate(x, -17); g.rotate(r - ear * .045); g.fillStyle = cc; g.beginPath(); g.moveTo(-5, 4); g.quadraticCurveTo(-13, -20, 0, -36); g.quadraticCurveTo(13, -18, 6, 4); g.fill(); ln(g, 'M0 0 Q-1 -16 0 -28', li, 2.5); g.restore(); }
    if (k === 3) for (const [x, r] of [[-12, -.35], [7, .12]]) { g.save(); g.translate(x, -18); g.rotate(r); ln(g, 'M0 4 Q-3 -10 1 -26 M-1 -9 L-10 -18 M0 -14 L9 -21', '#8a5a34', 5); ln(g, 'M-1 2 Q-4 -10 0 -24', '#c99763', 2); g.restore(); }
    if (k === 2) { g.fillStyle = li; g.beginPath(); for (let i = 0; i < 9; i++) { const b = 2.5 + i * .5; g.moveTo(Math.cos(b) * 21 + 10, Math.sin(b) * 19); g.arc(Math.cos(b) * 21, Math.sin(b) * 19 - 1, 10, 0, TAU); } g.fill(); el(g, -20, 2, 6, 11, dk, .5); }
    g.fillStyle = RG(g, -7, -11, 42, li, m, dk); g.beginPath(); g.moveTo(-23, 1); g.bezierCurveTo(-25, -27, 20, -29, 25, -3); g.bezierCurveTo(27, 14, 12, 20, -1, 19); g.bezierCurveTo(-14, 19, -22, 13, -23, 1); g.fill();
    if (k === 1) { ln(g, `M-4 -20 Q-14 -34 -8 -40 M0 -21 Q2 -36 10 -38`, ac, 6); pa(g, 'M20 -4 Q42 0 40 6 Q30 14 19 10Z', LG(g, 0, -4, 0, 13, '#ffc65a', '#e0782a')); ln(g, 'M22 5 L38 6', '#a34e18', 2); }
    else { el(g, 17, 8, 11, 8, li); el(g, 24.5, 4, 3.8, 2.9, '#3a2018'); ln(g, 'M22 11 Q17 14 13 11', '#3a2018', 2.2); }
    if (k === 2) { g.fillStyle = li; g.beginPath(); for (const x of [-10, 0, 10]) { g.moveTo(x + 9, -19); g.arc(x, -19, 9, 0, TAU); } g.fill(); }
    if (p.blink) ln(g, 'M3 -4 Q8 -1 12 -4', '#2a1712', 3); else { el(g, 7.5, -4.5, 5.6, 7.4, '#2a1712'); el(g, 9.6, -7.6, 2.2, 2.7, '#fff'); el(g, 6, -1.6, 1.3, 1.4, 'rgba(255,255,255,.7)'); }
    el(g, 0, 7, 5.4, 3.4, 'rgba(225,80,70,.35)');
    g.rotate(p.on ? 0 : up ? .1 : -.1); g.translate(-3, 65 + bob);
    const h2 = hand(1); limb(g, 7, -39 - bob, h2[0], h2[1], 6, m, 8); el(g, h2[0], h2[1], 5, 5, li);
    pa(g, `M-13 ${-49 - bob} Q2 ${-39 - bob} 18 ${-47 - bob} L17 ${-39 - bob} Q2 ${-31 - bob} -14 ${-41 - bob}Z`, ac); g.restore();
  }

  // ---------- 背景 ----------
  function noise(w, h, a, r0 = 5) { const c = mk(w, h), g = c.getContext('2d'), d = g.createImageData(c.width, c.height), r = Core.rng(r0); for (let i = 0; i < d.data.length; i += 4) { const v = r() * 255 | 0; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = r() * a; } g.putImageData(d, 0, 0); return c; }
  function backdrop(th, H, px) {                           // H＝高さ(px)、1つの層は横にくり返せる
    const u = H / 1000, W = 2200, L = [], r = Core.rng(77 + th), lay = (k, f, w = W) => { const c = mk(Math.round(w * u), H), g = c.getContext('2d'); S = u; g.scale(c.width / w, u); f(g, w); L.push({ c, k }); }, wrap = (g, w, f) => { for (const o of [-w, 0, w]) { g.save(); g.translate(o, 0); f(g); g.restore(); } };
    const grain = (g, w, a) => { g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-atop'; g.fillStyle = g.createPattern(noise(180, 180, a), 'repeat'); g.fillRect(0, 0, w * u, H); g.restore(); };
    if (th === 0) {
      lay(0, (g, w) => { g.fillStyle = LG(g, 0, 0, 0, 1000, '#f2b877', '#f8d79a', '#fdf0cd'); g.fillRect(0, 0, w, 1000); }, 400);
      lay(.06, (g, w) => { for (const [q, c] of [[300, 'rgba(255,240,200,.35)'], [230, 'rgba(255,244,214,.5)']]) el(g, 620, 380, q, q, c); g.save(); sh(g, 16, 0, 8, 'rgba(150,70,20,.35)'); el(g, 620, 380, 165, 165, RG(g, 620, 380, 165, '#fffbe6', '#fff0b8', '#ffd98a')); g.restore(); for (const [x, y, s] of [[180, 220, 1], [1180, 170, 1.3], [1720, 330, 1]]) { g.save(); g.translate(x, y); g.scale(s, s); pap(g, 'M-110 30 Q-100 -14 -54 -8 Q-30 -56 24 -34 Q60 -50 78 -10 Q120 -10 116 30Z', '#fff4d8', 9); g.restore(); } });
      const ridge = (g, w, y, a, n, c, up) => { const ph = r() * 6, P2 = []; for (let i = 0; i <= n; i++) P2.push([i / n * w, y + Math.sin(i / n * TAU * 2 + ph) * a + Math.sin(i / n * TAU * 5 + ph * 2) * a * .4]); let d = `M-60 1100 L-60 ${P2[0][1]}`; for (let i = 0; i < n; i++) { const [x0, y0] = P2[i], [x1, y1] = P2[i + 1]; d += ` Q${x0} ${y0} ${(x0 + x1) / 2} ${(y0 + y1) / 2}`; } d += ` L${w + 60} ${P2[n][1]} L${w + 60} 1100Z`; pap(g, d, c, up); };
      lay(.14, (g, w) => { ridge(g, w, 560, 70, 24, '#d9c79a', 12); ridge(g, w, 660, 46, 24, '#b9bd8c', 12); grain(g, w, 26); });
      lay(.28, (g, w) => { const T = []; for (let i = 0; i < 15; i++) T.push([i / 15 * w + r() * 60, 560 + r() * 130, .8 + r() * .6, i % 3]); wrap(g, w, g => { for (const [x, y, s, k] of T) { g.save(); g.translate(x, y); g.scale(s, s); pap(g, 'M-9 0 L9 0 L13 420 L-13 420Z', '#8d6a45', 6); if (k === 0) pap(g, 'M0 -210 Q92 -150 84 -40 Q70 50 0 52 Q-70 50 -84 -40 Q-92 -150 0 -210Z', '#7fa87a', 10); else if (k === 1) for (const j of [0, 1, 2]) pap(g, `M0 ${-230 + j * 72} L${62 + j * 18} ${-96 + j * 72} L${-62 - j * 18} ${-96 + j * 72}Z`, ['#6f9d80', '#5f9075', '#50826a'][j], 8); else { pap(g, 'M-86 10 Q-120 -70 -50 -90 Q-40 -170 30 -150 Q100 -140 92 -62 Q120 10 40 24 Q-20 44 -86 10Z', '#a4b56c', 9); pap(g, 'M-50 -10 Q-60 -60 0 -72 Q50 -70 44 -20 Q10 10 -50 -10Z', '#b9c67c', 5); } g.restore(); } }); ridge(g, w, 780, 26, 30, '#6d9a72', 12); grain(g, w, 30); });
      lay(.5, (g, w) => { const T = [[260, 1], [980, 1.25], [1640, .95]]; wrap(g, w, g => { for (const [x, s] of T) { g.save(); g.translate(x, 0); g.scale(s, 1); pap(g, 'M-46 1000 Q-24 600 -34 -30 L40 -30 Q28 600 60 1000Z', '#4d5a3f', 14); pap(g, 'M20 420 Q120 380 170 270 L186 282 Q140 420 24 470Z', '#4d5a3f', 8); for (const [a, b, q] of [[172, 250, 1], [120, 300, .8], [210, 310, .8]]) pap(g, `M${a} ${b} q${50 * q} ${-60 * q} ${96 * q} ${-14 * q} q${-30 * q} ${54 * q} ${-96 * q} ${14 * q}Z`, '#6f8a4e', 6); ln(g, 'M-14 940 Q-2 600 -8 60 M14 900 Q16 640 12 300', 'rgba(20,20,5,.22)', 7); g.restore(); } }); ridge(g, w, 880, 22, 34, '#3f7355', 14); grain(g, w, 34); });
    } else if (th === 1) {
      lay(0, (g, w) => { g.fillStyle = LG(g, 0, 0, 0, 1000, '#e9f4e6', '#cfe6d8', '#a9cfc4'); g.fillRect(0, 0, w, 1000); g.strokeStyle = 'rgba(255,255,255,.75)'; g.lineWidth = 7; for (let y = 60; y < 1000; y += 118) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } for (let x = 0; x <= w; x += 118) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 1000); g.stroke(); } g.strokeStyle = 'rgba(70,120,110,.16)'; g.lineWidth = 3; for (let y = 65; y < 1000; y += 118) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } }, 472);
      lay(.1, (g, w) => { g.save(); sh(g, 20, 0, 12, 'rgba(60,90,80,.35)'); pa(g, rr(420, 90, 420, 420, 26), '#fffaf0'); ns(g); pa(g, rr(446, 116, 368, 368, 12), LG(g, 446, 116, 814, 484, '#fffbe2', '#bfe3ef', '#8cc9e2')); el(g, 520, 420, 160, 90, '#a5cf9a'); el(g, 760, 440, 150, 90, '#8fbf88'); g.restore(); pa(g, 'M446 116 H814 V484 H446Z M0 0', 'rgba(255,255,255,0)'); ln(g, 'M630 116 V484 M446 300 H814', '#fffaf0', 18); pa(g, 'M400 500 H860 V530 H400Z', '#f4e6cc'); pa(g, 'M430 80 Q520 260 420 420 L400 90Z M830 80 Q740 260 840 420 L862 90Z', 'rgba(240,150,160,.85)'); g.globalAlpha = .22; pa(g, 'M446 530 L814 530 L1160 1000 L620 1000Z', '#fffbe0'); g.globalAlpha = 1; });
      lay(.2, (g, w) => { const jar = (x, y, h, c, l) => { g.save(); g.translate(x, y); sh(g, 12, 5, 8, 'rgba(70,40,20,.28)'); pa(g, rr(-46, -h, 92, h, 16), 'rgba(255,255,255,.72)'); ns(g); pa(g, rr(-39, -h * .72, 78, h * .69, 12), c); pa(g, rr(-50, -h - 20, 100, 30, 8), l); pa(g, rr(-36, -h + 16, 12, h - 40, 6), 'rgba(255,255,255,.6)'); g.restore(); }; for (const [x, y] of [[60, 330], [1180, 250], [1180, 560]]) { sh(g, 14, 0, 12, 'rgba(80,50,30,.4)'); pa(g, rr(x, y, 760, 28, 6), LG(g, 0, y, 0, y + 28, '#d9a86a', '#a8733c')); ns(g); } const C = ['#e8839a', '#8c4a22', '#f3c14e', '#c9dc8e', '#f6efe0', '#d64a63']; [110, 240, 370].forEach((x, i) => jar(x, 330, 130 + i % 2 * 40, C[i], '#c4573b')); [1250, 1390, 1530, 1700, 1850].forEach((x, i) => jar(x, 250, 120 + i % 3 * 26, C[(i + 2) % 6], '#e8c27a')); for (const [x, c] of [[1270, '#f2a7b5'], [1420, '#9ccfd0'], [1570, '#f4d58a']]) { sh(g, 10, 4, 7, 'rgba(70,40,20,.3)'); pa(g, `M${x - 52} 470 H${x + 52} L${x + 40} 560 H${x - 40}Z`, c); ns(g); g.strokeStyle = c; g.lineWidth = 13; g.beginPath(); g.arc(x + 58, 508, 24, -1.5, 1.6); g.stroke(); pa(g, `M${x - 40} 474 H${x - 24} L${x - 22} 552 H${x - 32}Z`, 'rgba(255,255,255,.5)'); } });
      const cream = (g, w, y, a, n, c1, c2) => { const X = []; for (let i = 0; i < n; i++) X.push([i / n * w + r() * 40, y - r() * a, w / n * .78]); wrap(g, w, g => { for (const [x, yy, q] of X) { g.save(); sh(g, 18, 4, 8, 'rgba(120,60,50,.25)'); el(g, x, yy + q, q, q, RG(g, x - q * .35, yy + q * .3, q * 1.7, c1, c1, c2)); g.restore(); ln(g, `M${x - q * .5} ${yy + q * .55} Q${x} ${yy + q * .1} ${x + q * .5} ${yy + q * .5}`, 'rgba(255,255,255,.65)', 9); } }); pa(g, `M0 ${y + 130} H${w} V1010 H0Z`, c2); };
      lay(.34, (g, w) => { cream(g, w, 640, 90, 11, '#fbd3da', '#eea4b4'); });
      lay(.52, (g, w) => { const T = [[180, 0], [560, 1], [1000, 2], [1420, 0], [1830, 1]]; wrap(g, w, g => { for (const [x, k] of T) { g.save(); g.translate(x, 0); if (k === 0) { ln(g, 'M0 640 V960', '#fff6ea', 20); g.save(); sh(g, 14, 5, 8, 'rgba(120,50,50,.35)'); el(g, 0, 560, 112, 112, '#fff4ee'); g.restore(); g.save(); g.beginPath(); g.arc(0, 560, 110, 0, TAU); g.clip(); for (let i = 0; i < 6; i++) { g.save(); g.translate(0, 560); g.rotate(i * TAU / 6); pa(g, 'M0 0 Q70 -20 120 -70 L150 0 Q80 10 0 0Z', '#e2607c'); g.restore(); } g.restore(); el(g, -40, 505, 34, 16, 'rgba(255,255,255,.65)', -.6); } else if (k === 1) { g.save(); sh(g, 14, 5, 8, 'rgba(100,50,30,.35)'); pa(g, 'M-100 960 Q-120 700 -40 600 Q-20 560 0 520 Q20 560 40 600 Q120 700 100 960Z', LG(g, -100, 0, 100, 0, '#fff8ea', '#f3dcb8', '#d9b07c')); g.restore(); ln(g, 'M-92 800 Q0 850 96 790 M-80 710 Q0 760 84 700 M-50 630 Q0 660 52 624', 'rgba(170,110,60,.35)', 9); el(g, 0, 512, 34, 34, RG(g, -10, 500, 46, '#ff9aa2', '#c8203c')); } else { g.save(); sh(g, 14, 5, 8, 'rgba(100,50,30,.35)'); pa(g, 'M-120 780 Q0 740 120 780 L96 960 H-96Z', LG(g, -120, 0, 120, 0, '#7cc4c4', '#9fdcd8', '#4e9a9e')); g.restore(); pa(g, 'M-116 782 Q0 700 116 782 Q0 812 -116 782Z', '#fffaf0'); ln(g, 'M60 760 L150 520', '#c99763', 16); } g.restore(); } }); cream(g, w, 868, 30, 13, '#fffdf6', '#f0dcc0'); });
    } else {
      lay(0, (g, w) => { g.fillStyle = LG(g, 0, 0, 0, 1000, '#1c7f95', '#0f4f74', '#0a2b52', '#081b3b'); g.fillRect(0, 0, w, 1000); }, 400);
      lay(.05, (g, w) => { g.globalCompositeOperation = 'lighter'; el(g, 700, -40, 620, 330, RG(g, 700, -40, 620, 'rgba(140,235,235,.55)', 'rgba(60,170,190,.18)', 'rgba(60,170,190,0)')); for (const [x, a, b] of [[420, 90, 190], [640, 60, 150], [820, 80, 210], [1060, 50, 130], [1700, 70, 170]]) pa(g, `M${x} -20 L${x + a} -20 L${x + a - 120 + b} 900 L${x - 220} 900Z`, LG(g, 0, 0, 0, 900, 'rgba(150,240,240,.17)', 'rgba(80,190,210,0)')); });
      const rock = (g, w, y, a, n, c, c2) => { const X = []; for (let i = 0; i < n; i++) X.push([i / n * w + r() * 60, y - r() * a, 60 + r() * 90]); wrap(g, w, g => { for (const [x, yy, q] of X) pa(g, `M${x - q * 1.5} 1010 Q${x - q} ${yy + 160} ${x - q * .4} ${yy + 40} Q${x} ${yy - 40} ${x + q * .5} ${yy + 50} Q${x + q} ${yy + 200} ${x + q * 1.7} 1010Z`, LG(g, 0, yy, 0, 1000, c, c2)); }); };
      lay(.13, (g, w) => rock(g, w, 560, 210, 12, '#1a6480', '#0d3a5c'));
      lay(.26, (g, w) => { const K = []; for (let i = 0; i < 20; i++) K.push([i / 20 * w + r() * 50, 300 + r() * 340, r() * 6]); wrap(g, w, g => { for (const [x, y, q] of K) { let d = `M${x} 1010`; for (let k = 0; k < 6; k++) d += ` Q${x + (k % 2 ? 34 : -34)} ${1000 - (k + .5) * (1000 - y) / 6} ${x} ${1000 - (k + 1) * (1000 - y) / 6}`; ln(g, d, '#1b7a72', 11); for (let k = 1; k < 9; k++) { const yy = y + k * (960 - y) / 9; pa(g, `M${x} ${yy} q${k % 2 ? 60 : -60} -36 ${k % 2 ? 84 : -84} -66 q${k % 2 ? -18 : 18} 52 ${k % 2 ? -84 : 84} 66Z`, k % 3 ? '#1f8a78' : '#2a9f82'); } } }); rock(g, w, 800, 80, 13, '#124f68', '#0a2f4c'); });
      lay(.48, (g, w) => { const C = []; for (let i = 0; i < 11; i++) C.push([i / 11 * w + r() * 90, 780 + r() * 70, i % 3, .8 + r() * .5]); wrap(g, w, g => { for (const [x, y, k, s] of C) { g.save(); g.translate(x, y); g.scale(s, s); if (k === 0) for (const [a, l] of [[-.5, 130], [-.18, 190], [.15, 160], [.48, 120]]) { ln(g, `M0 220 Q${Math.sin(a) * l * .5} ${100} ${Math.sin(a) * l} ${200 - l * 1.4}`, '#8c3f86', 26); el(g, Math.sin(a) * l, 200 - l * 1.4, 17, 17, '#c25fa6'); } else if (k === 1) { pa(g, 'M-90 220 Q-130 60 -30 40 Q20 -20 80 50 Q140 90 90 220Z', '#234f86'); g.globalAlpha = .6; for (let j = 0; j < 12; j++) el(g, -70 + j % 4 * 46, 80 + (j / 4 | 0) * 40, 9, 9, '#62c7d8'); g.globalAlpha = 1; } else { for (let j = -3; j < 4; j++) ln(g, `M0 220 Q${j * 18} 120 ${j * 34} ${30 + Math.abs(j) * 18}`, '#a8574a', 14); } g.restore(); } }); rock(g, w, 930, 40, 16, '#0c3a58', '#06223c'); g.globalCompositeOperation = 'lighter'; for (let i = 0; i < 24; i++) { const x = r() * w, y = 720 + r() * 230; el(g, x, y, 16, 16, RG(g, x, y, 16, 'rgba(130,255,230,.75)', 'rgba(130,255,230,0)')); } });
    }
    return L;
  }

  // ---------- 床（つながった1まいの地面として かく） ----------
  const BODY = [
    (g) => { g.fillStyle = '#a8693a'; g.fillRect(0, 0, 400, 400); for (let i = 0; i < 9; i++) { const y = i * 46 - 10; g.save(); sh(g, 5, 0, 4, 'rgba(50,24,6,.4)'); let d = `M-20 ${y + 400}`; for (let x = -20; x <= 420; x += 40) d += ` L${x} ${y + Math.sin(x / 400 * TAU * 2 + i * 1.7) * 9}`; pa(g, d + ` L420 ${y + 400}Z`, ['#b27440', '#9a5c31', '#8a4f2b', '#a3653a'][i % 4]); g.restore(); } },
    (g) => { g.fillStyle = '#f4cf74'; g.fillRect(0, 0, 400, 400); const r = Core.rng(9); for (let i = 0; i < 620; i++) { const x = r() * 400, y = r() * 400, q = 1.5 + r() * 4.5; for (const [a, b] of [[0, 0], [400, 0], [-400, 0], [0, 400], [0, -400]]) { el(g, x + a, y + b, q * 1.3, q, 'rgba(202,140,48,.55)'); el(g, x + a - .8, y + b - 1, q * .8, q * .6, 'rgba(255,236,170,.6)'); } } },
    (g) => { g.fillStyle = '#28506f'; g.fillRect(0, 0, 400, 400); const r = Core.rng(4); for (let i = 0; i < 60; i++) { const x = r() * 400, y = r() * 400, q = 20 + r() * 46, c = ['#2f5f7f', '#21465f', '#365f7c', '#1c3e58'][i % 4]; for (const a of [-400, 0, 400]) for (const b of [-400, 0, 400]) pa(g, `M${x + a - q} ${y + b} Q${x + a - q * .6} ${y + b - q * .7} ${x + a + q * .2} ${y + b - q * .6} Q${x + a + q} ${y + b - q * .3} ${x + a + q * .8} ${y + b + q * .4} Q${x + a} ${y + b + q * .7} ${x + a - q} ${y + b}Z`, c); } g.globalAlpha = .5; for (let i = 0; i < 50; i++) el(g, r() * 400, r() * 400, 2.2, 2.2, '#7fd8d0'); g.globalAlpha = 1; }];
  const RIM = [['rgba(255,228,178,.75)', 'rgba(60,25,5,.45)'], ['rgba(255,246,205,.85)', 'rgba(150,80,20,.5)'], ['rgba(140,220,230,.55)', 'rgba(3,14,34,.6)']];
  function topDeco(g, th, x, l, r, hs) {                   // x マス目の上のかざり。l/r＝となりに続くか
    const a = l ? -2 : -7, b = r ? 102 : 107, q = i => (Math.sin(x * 12.9 + i * 78.2) * 43758.5) % 1;
    if (th === 0) { for (const [y, c, h, n] of [[0, '#2f6b4a', 30, 6], [0, '#4f9358', 20, 7]]) { let d = `M${a} ${y - 6} L${b} ${y - 6}`; const w = (b - a) / n; for (let i = n; i > 0; i--) d += ` L${a + i * w} ${y + 9} L${a + (i - .5) * w} ${y + h - Math.abs(q(i)) * 7}`; pap(g, d + ` L${a} ${y + 9}Z`, c, 5); } pa(g, `M${a} -7 H${b} V-1 H${a}Z`, '#8cc474'); if (Math.abs(q(3)) > .62) { ln(g, 'M30 -4 Q28 -14 24 -20 M34 -4 Q36 -12 42 -17', '#4f9358', 4); if (Math.abs(q(4)) > .5) { pap(g, 'M24 -20 m-8 0 a8 8 0 1 0 16 0 a8 8 0 1 0 -16 0', ['#e2573d', '#f3b65a'][Math.abs(q(5) * 2) | 0], 2); el(g, 24, -20, 3, 3, '#fff3d0'); } } }
    else if (th === 1) { pa(g, `M${a} -3 H${b} V15 H${a}Z`, LG(g, 0, -3, 0, 15, '#a55a24', '#7a3b12')); g.save(); sh(g, 4, 0, 3, 'rgba(110,55,20,.45)'); let d = `M${a} 0 Q${a} -11 ${a + 10} -11 H${b - 10} Q${b} -11 ${b} 0`; const n = 4, w = (b - a) / n; for (let i = n; i > 0; i--) { const h = 12 + Math.abs(q(i)) * 24, x1 = a + i * w, x0 = x1 - w; d += ` Q${x1 - w * .05} ${h} ${x1 - w * .5} ${h} Q${x0 + w * .15} ${h} ${x0 + w * .1} 5 L${x0} 3`; } pa(g, d + 'Z', LG(g, 0, -11, 0, 34, '#fffef9', '#f6e4cc')); g.restore(); ln(g, `M${a + 7} -6 H${b - 7}`, '#fff', 3.5); for (let i = 0; i < 3; i++) { g.save(); g.translate(14 + i * 34 + q(i + 6) * 10, -5 + Math.abs(q(i)) * 7); g.rotate(q(i + 1) * 3); pa(g, rr(-6, -2, 12, 4, 2), ['#e2607c', '#6cb8c0', '#f2b63c', '#8a6cc0'][Math.abs(q(i + 2) * 4) | 0]); g.restore(); } }
    else { g.save(); sh(g, 6, 0, 4, 'rgba(2,12,28,.5)'); pa(g, `M${a} 2 Q${a + 2} -8 ${a + 14} -7 Q40 -11 60 -7 Q80 -10 ${b - 12} -7 Q${b} -8 ${b} 3 Q${b - 10} 17 84 12 Q66 22 50 14 Q30 22 16 13 Q4 18 ${a} 2Z`, LG(g, 0, -8, 0, 20, '#fbeec4', '#d9b98a', '#9a8a86')); g.restore(); for (let i = 0; i < 4; i++) el(g, 12 + i * 25, 1 + q(i) * 3, 2, 1.5, '#b08c66'); if (Math.abs(q(3)) > .55) { const c = ['#ff7f9c', '#ffb35c', '#7fe0b8'][Math.abs(q(7) * 3) | 0]; for (const j of [-1, 0, 1]) ln(g, `M${62} -4 Q${62 + j * 8} -16 ${62 + j * 15} ${-24 - (j ? 0 : 8)}`, c, 6); } }
  }
  function theme(th, px) {                                 // px＝1マスの大きさ（画面の点の数）
    const K = px / 100, cache = new Map(); S = K;
    const pat = mk(4 * px, 4 * px); { const g = pat.getContext('2d'); g.scale(pat.width / 400, pat.height / 400); BODY[th](g); }
    const T = { th, px, info: TH[th] };
    T.get = (k, f = 0, n = 8) => { const i = f < 0 ? -1 : Math.floor(f * n) % n, id = k + '|' + i + '|' + n; let c = cache.get(id); if (!c) { const w = k === MH || k === MV ? 2.6 : k === 'goal' ? 1 : 1, m = k === 'goal' ? 1 : .32; c = mk((w + 2 * m) * px, (1 + 2 * m) * px); c.m = m; const g = c.getContext('2d'); S = K; g.scale(K, K); g.translate(m * 100, m * 100); SPRITE[th][k === MV ? MH : k](g, i < 0 ? -1 : i / n); cache.set(id, c); } return c; };
    T.draw = (g, k, x, y, f, n) => { const c = T.get(k, f, n); g.drawImage(c, Math.round(x - c.m * px), Math.round(y - c.m * px)); };
    // 地面を [a,b] 列だけ焼き直す
    T.land = s => { const c = mk(s.w * px, (R + 1) * px); c.g = c.getContext('2d'); return c; };
    T.bake = (cv, s, a, b) => {
      a = Math.max(0, a); b = Math.min(s.w - 1, b); const o = a - 2, n = b - a + 5, W = Math.round(n * px), H = Math.round((R + 1) * px), at = (x, y) => y < 0 ? 0 : x < 0 || x >= s.w ? (y >= R || s.c[(x < 0 ? 0 : s.w - 1) * R + y] === F ? F : 0) : y >= R ? (s.c[x * R + R - 1] === F ? F : 0) : s.c[x * R + y], is = (x, y) => at(x, y) === F;
      const m = mk(W, H), g = m.getContext('2d'); g.fillStyle = '#000'; S = K;
      for (let x = o - 1; x <= o + n; x++) for (let y = 0; y <= R; y++) if (is(x, y)) { const X = (x - o) * px, Y = (y) * px, u = !is(x, y - 1), d = !is(x, y + 1), l = !is(x - 1, y), r = !is(x + 1, y), q = px * .2; g.beginPath(); g.roundRect(X - .6, Y - .6, px + 1.2, px + 1.2, [u && l ? q : 0, u && r ? q : 0, d && r ? q * 1.5 : 0, d && l ? q * 1.5 : 0]); g.fill(); }
      const t = mk(W, H), q = t.getContext('2d'), tint = (c, dx, dy, bl) => { q.globalCompositeOperation = 'source-over'; q.clearRect(0, 0, W, H); q.drawImage(m, 0, 0); q.globalCompositeOperation = 'destination-out'; if (bl) q.filter = `blur(${bl}px)`; q.drawImage(m, dx, dy); q.filter = 'none'; q.globalCompositeOperation = 'source-in'; q.fillStyle = c; q.fillRect(0, 0, W, H); };
      const out = mk(W, H), z = out.getContext('2d'); z.save(); z.shadowColor = th === 2 ? 'rgba(0,8,22,.6)' : 'rgba(50,24,8,.42)'; z.shadowBlur = px * .16; z.shadowOffsetX = px * .06; z.shadowOffsetY = px * .1; z.drawImage(m, 0, 0); z.restore();
      q.drawImage(m, 0, 0); q.globalCompositeOperation = 'source-in'; q.fillStyle = q.createPattern(pat, 'repeat'); q.save(); q.translate(-((o % 4 + 4) % 4) * px, 0); q.fillRect(0, 0, W + 4 * px, H); q.restore(); z.drawImage(t, 0, 0);
      tint(RIM[th][1], -px * .1, -px * .13, 0); z.globalAlpha = .75; z.drawImage(t, 0, 0); tint(RIM[th][0], px * .05, px * .07, 0); z.globalAlpha = .85; z.drawImage(t, 0, 0); z.globalAlpha = 1;
      { q.globalCompositeOperation = 'source-over'; q.clearRect(0, 0, W, H); q.drawImage(m, 0, 0); q.globalCompositeOperation = 'source-in'; q.fillStyle = LG(q, 0, px * 4, 0, H, 'rgba(0,0,0,0)', th === 1 ? 'rgba(150,80,20,.4)' : 'rgba(20,10,20,.45)'); q.fillRect(0, 0, W, H); z.drawImage(t, 0, 0); }
      z.save(); z.scale(K, K); for (let x = o; x < o + n; x++) for (let y = 0; y < R; y++) if (is(x, y) && !is(x, y - 1)) { z.save(); z.translate((x - o) * 100, y * 100); topDeco(z, th, x * 7 + y, is(x - 1, y) && !is(x - 1, y - 1), is(x + 1, y) && !is(x + 1, y - 1)); z.restore(); } z.restore();
      const x0 = Math.round(a * px), x1 = Math.round((b + 1) * px); cv.g.clearRect(x0, 0, x1 - x0, H); cv.g.drawImage(out, x0 - Math.round(o * px), 0, x1 - x0, H, x0, 0, x1 - x0, H);
    };
    return T;
  }
  const heroPic = (k, c, px) => { const v = mk(px, px), g = v.getContext('2d'); g.scale(px / 124, px / 124); g.translate(58, 112); hero(g, k, c, { ph: .1, vx: .0, on: 1, vy: 0, t: 0 }); return v; };
  return { TH, COL, COLN, KIND, theme, backdrop, hero, heroPic, mk, el, glow, RG, LG, rr, pa, ln };
})();
"""

GAME = r"""
// ================= GAME：画面・そうさ・音・つくる・しらべる・送る =================
const $ = i => document.getElementById(i), { R, clamp } = Core, RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const PART = [['@', 'スタート', '主人公が はじめに立つ所。1つだけ。'], ['G', 'ゴール', 'ここにふれたら クリア。1つだけ。'],
  [Core.F, 'ゆか', 'なぞると つながる。けすと「穴」になる。'], [0, '穴・けす', 'なぞった所を けす。床をけせば、穴のできあがり。'], [Core.ONE, 'うすい床', '下から とびぬけて、上に乗れる。'], [Core.CRB, 'くずれ床', 'ふむと 0.45秒で消える。3秒で もどる。'], [Core.ICE, 'すべる床', '急に止まれない。早めに力をぬこう。'],
  [Core.SPR, 'ばね', 'ふむと、ジャンプの2倍の高さまで とぶ。'], [Core.MH, 'よこ床', '右へ 3マスまで行って、もどる。4秒で1回。'], [Core.MV, 'たて床', '上へ 3マスまで上がって、もどる。4秒で1回。'], [Core.SPK, 'とげ', 'ふれたら やりなおし。'],
  [Core.WLK, '歩くてき', '床の上を 行ったり来たり。とびこえよう。'], [Core.FLY, 'とぶてき', '上へ 3マスまで上がって、もどる。'], [Core.WND, '風', '中に入ると ふわっと上がる。たてに なぞって置こう。'], [Core.SW, 'スイッチ', 'ふむと、とびらが ぜんぶ開く。'], [Core.DOOR, 'とびら', 'スイッチを ふむまで 通れない。'], [Core.SEED, 'たね', '集めるもの。ぜんぶ取ると しるしが1つ。'], [Core.CP, '旗', 'ふれておくと、ミスしても ここから。']];
const N = [['ふわふわ', 'ぴょんぴょん', 'ドキドキ', 'のんびり', 'キラキラ', 'ぐるぐる', 'まよなかの', 'はじめての', 'ひみつの', 'びっくり', 'ゆっくり', 'いそげ！', 'そよかぜの', 'あさやけの', 'にじいろの', 'ゆらゆら'],
  ['森の', 'おかしの', '山の', '空の', '島の', '海の', '台所の', 'お城の', '庭の', '橋の', '洞くつの', '星の', '雪の', '灯台の', 'トンネルの', '雲の'],
  ['さんぽ', 'ジャンプ', 'ぼうけん', 'たんけん', 'おつかい', 'チャレンジ', 'かけっこ', 'れんしゅう', 'おまつり', '大さくせん', 'ものがたり', 'パレード', 'ひとやすみ', 'ゆめ', 'ちかみち', 'おくりもの']];
const nameOf = s => s.n.map((v, i) => N[i][v]).join(''), sec = f => (f / 60).toFixed(2), PAGE = 'https://shimulabo.com/sims/game-tsukuru/';
const LS = { get(k, d) { try { const v = JSON.parse(localStorage.getItem('gt:' + k)); return v ?? d; } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem('gt:' + k, JSON.stringify(v)); return true; } catch (e) { return false; } } };
const obj = v => v && typeof v === 'object' && !Array.isArray(v) ? v : {};
const prog = obj(LS.get('prog', {})), bests = obj(LS.get('best', {}));
const keyOf = s => Core.encode({ ...s, t: 0, n: [0, 0, 0], th: 0, hs: 0, hc: 0 });

// ---------- 音 ----------
const Snd = { on: false, ctx: null, nx: 0, i: 0,
  toggle() { this.on = !this.on; if (this.on && !this.ctx) { const A = window.AudioContext || window.webkitAudioContext; if (A) { this.ctx = new A(); this.m = this.ctx.createGain(); this.m.gain.value = .5; this.m.connect(this.ctx.destination); } } if (this.ctx) this.on ? this.ctx.resume() : this.ctx.suspend(); if (this.on) { this.nx = 0; this.fx('seed', 2); } $('bSnd').textContent = this.on ? '音 入' : '音 切'; $('bSnd').setAttribute('aria-pressed', this.on); },
  tone(f, f2, d, type, v, t0 = 0) { if (!this.on || !this.ctx) return; const c = this.ctx, t = c.currentTime + t0, o = c.createOscillator(), g = c.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (f2 !== f) o.frequency.exponentialRampToValueAtTime(f2, t + d); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + .008); g.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(g).connect(this.m); o.start(t); o.stop(t + d + .03); },
  hiss(d, f, v) { if (!this.on || !this.ctx) return; const c = this.ctx; if (!this.nb) { this.nb = c.createBuffer(1, 12000, c.sampleRate); const q = this.nb.getChannelData(0); for (let i = 0; i < 12000; i++) q[i] = Math.random() * 2 - 1; } const s = c.createBufferSource(), b = c.createBiquadFilter(), g = c.createGain(), t = c.currentTime; s.buffer = this.nb; b.type = 'bandpass'; b.frequency.value = f; g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(.0001, t + d); s.connect(b).connect(g).connect(this.m); s.start(t); s.stop(t + d); },
  fx(k, a = 0) { const S = [523, 587, 659, 784, 880, 1047, 1175, 1319, 1568]; if (k === 'jump') this.tone(260, 560, .16, 'triangle', .3); else if (k === 'land') this.hiss(.09, 320, .35); else if (k === 'spring') { this.tone(180, 900, .28, 'sine', .4); this.tone(360, 1500, .2, 'triangle', .14, .03); } else if (k === 'seed') { this.tone(S[a % 9], S[a % 9], .22, 'sine', .3); this.tone(S[a % 9] * 2, S[a % 9] * 2, .3, 'sine', .12, .05); } else if (k === 'miss') { this.tone(330, 90, .38, 'triangle', .35); this.hiss(.2, 500, .25); } else if (k === 'sw') { this.tone(400, 400, .06, 'square', .1); this.tone(700, 700, .2, 'sine', .28, .07); } else if (k === 'put') { this.tone(300 + a * 20, 200 + a * 20, .07, 'triangle', .28); this.hiss(.04, 1500, .2); } else if (k === 'cut') this.hiss(.07, 2600, .3); else if (k === 'cp') { this.tone(659, 659, .12, 'sine', .28); this.tone(988, 988, .25, 'sine', .28, .1); } else if (k === 'clear') [523, 659, 784, 1047, 1319].forEach((f, i) => { this.tone(f, f, .4, 'triangle', .26, i * .1); this.tone(f / 2, f / 2, .4, 'sine', .2, i * .1); }); else if (k === 'no') { this.tone(240, 200, .14, 'triangle', .25); this.tone(200, 160, .22, 'triangle', .25, .14); } },
  bgm(th) { if (!this.on || !this.ctx || !(mode === 'play' || mode === 'demo')) return; const c = this.ctx; if (this.nx < c.currentTime - .5) this.nx = c.currentTime + .05; while (this.nx < c.currentTime + .15) { const B = [[196, 220, 262, 294, 330, 392, 440, 523], [262, 294, 330, 392, 440, 523, 587, 659], [147, 175, 196, 220, 262, 294, 349, 392]][th], st = [.24, .19, .33][th], i = this.i++, bar = (i >> 3) % 4, M = [[0, 3, 4, 3, 5, 4, 3, 1], [2, 0, 4, 2, 5, 0, 4, 3], [0, 4, 2, 5, 3, 0, 6, 4]][th], n = B[(M[i % 8] + [0, 1, 3, 1][bar]) % 8], t0 = this.nx - c.currentTime; if (i % 8 !== 7 || bar % 2) this.tone(n, n, st * 1.7, th === 1 ? 'triangle' : 'sine', .075, t0); if (i % 4 === 0) this.tone(B[[0, 3, 1, 2][bar]] / 2, B[[0, 3, 1, 2][bar]] / 2, st * 3.4, 'sine', .1, t0); this.nx += st; } } };

// ---------- 画面 ----------
const cv = $('gtCv'), g = cv.getContext('2d'), stage = $('gtStage'); let CW = 0, CHh = 0, dpr = 1, px = 36, oy = 0, vis = true;
let st, L, T, land, BG, cam = 0, mode = 'demo', src = null, proof = null, now = 0, pops = [], FX = [], shake = 0, zoom = 1, wipe = 1, trail = [], miss = [], marks = null, tool = 2, cur = null, undo = [], arcT = 0, unsaved = false;
const themes = new Map(), bgs = new Map();
function themeAt(th, p) { const k = th + '|' + p; if (!themes.has(k)) { if (themes.size > 8) themes.delete(themes.keys().next().value); themes.set(k, Art.theme(th, p)); } return themes.get(k); }
function layout() {
  const r = $('gtView').getBoundingClientRect(); dpr = Math.min(2, devicePixelRatio || 1); CW = Math.round(r.width * dpr); CHh = Math.round(r.height * dpr); if (!CW || !CHh) return; cv.width = CW; cv.height = CHh;
  px = Math.max(20, Math.round(Math.min(CHh / 9.75, CW / 9))); oy = Math.round(CHh - (R + .4) * px); dress(); const m = $('gtMap'); if (m.clientWidth) { m.width = m.clientWidth * dpr; m.height = 36 * dpr; }
}
function dress() { if (!CW) return; T = themeAt(st.th, px); land = T.land(st); T.bake(land, st, 0, st.w - 1); const k = st.th + '|' + CHh; if (!bgs.has(k)) { if (bgs.size > 3) bgs.delete(bgs.keys().next().value); bgs.set(k, Art.backdrop(st.th, CHh)); } BG = bgs.get(k); stage.style.setProperty('--ui', T.info.ui); }
function setStage(s, o = {}) { st = s; L = Core.compile(s); src = o.src ?? null; proof = o.proof ?? null; marks = null; trail = []; miss = []; undo = []; $('eUndo').disabled = true; if (CW) dress(); cam = clamp(s.sx - 2, 0, Math.max(0, s.w - CW / px)); $('n0').value = s.n[0]; $('n1').value = s.n[1]; $('n2').value = s.n[2]; ruleUi(); sendUi(); tag(); }
let sayT = 0; function say(t, c = '', d = 1.5) { const e = $('gtSay'); e.textContent = t; e.className = 'gt-say on ' + c; sayT = d; }
function tag() { $('tgName').textContent = nameOf(st); $('gtTag').classList.toggle('lg', nameOf(st).length > 11); let s = ''; if (mode === 'play') s = `${sec(run.f)}秒　たね ${run.seeds.size}/${seedN}　ミス ${run.miss}`; else if (mode === 'demo') s = src && src.i >= 0 ? `見本${src.i + 1}面・自動で遊び中` : src && src.from ? 'とどいたゲーム・自動で遊び中' : '自動で遊び中'; else if (mode === 'edit') s = proofOk() ? 'つくる（クリアできる）' : 'つくっています'; else if (mode === 'crowd') s = `クリア ${CK.c}　ミス ${CK.d}　／100人`; else if (mode === 'check') s = `CPUが さがしています… ${CK.S.n.toLocaleString()}とおり`; if ($('tgSub').textContent !== s) $('tgSub').textContent = s; }

// ---------- モード ----------
let run = null, seedN = 0, CK = null;
function setMode(m) {
  mode = m; stage.className = `gt-stage ${m === 'crowd' || m === 'check' ? 'chk' : m}${stage.classList.contains('full') ? ' full' : ''}`; $('gtDemo').hidden = m !== 'demo'; if (m === 'demo') $('dPlay').innerHTML = src && src.from ? 'このゲームで 遊ぶ<small>とどいたゲーム</small>' : 'まず 遊んでみる<small>見本は10面</small>'; const ed = m === 'edit' || m === 'check' || m === 'crowd'; $('gtEdit').hidden = !ed; $('gtPlay').hidden = ed || m === 'demo'; $('mPlay').classList.toggle('on', m === 'play'); $('mEdit').classList.toggle('on', m === 'edit'); $('mChk').classList.toggle('on', m === 'check' || m === 'crowd'); $('mChk').innerHTML = m === 'crowd' || m === 'check' ? 'とばす<small>すぐ けっかへ</small>' : 'しらべる<small>クリアできる？</small>'; $('gtOver').hidden = true; cur = null; if (ed && $('gtPal').children.length && icK !== st.th + '|' + st.hs + '|' + st.hc) icons(); keys.l = keys.r = keys.j = 0; for (const e of [$('pJ'), ...$('pLR').children]) e.classList.remove('on'); zoom = 1; stage.style.setProperty('--ui', T ? T.info.ui : '#a8432c'); if (ed && $('gtMap').clientWidth) { $('gtMap').width = $('gtMap').clientWidth * dpr; $('gtMap').height = 36 * dpr; } tag();
}
function newRun(x, y, o = {}) { seedN = st.c.reduce((a, k) => a + (k === Core.SEED), 0); run = { s: Core.init(L, x ?? st.sx, y ?? st.sy), p: null, f: 0, miss: 0, seeds: new Set(), cp: null, dead: 0, over: 0, full: x === undefined, air: $('cAir').checked, ...o }; body.reset(run.s); trail = []; }
function play(x, y) { setMode('play'); newRun(x, y); miss = []; camTo(true); say(src && src.from && st.t ? `作った人は ${sec(st.t)}秒` : seedN ? 'ゴールを めざそう' : 'スタート！', 'good', 1.3); }
function edit() { if (src && src.i >= 0 || src && src.from) { /* 見本や とどいたゲームは、写しを作りかえる */ } if (mode === 'play' && run) cam = clamp(run.s.x - CW / px * .45, 0, Math.max(0, st.w - CW / px)); setMode('edit'); tip(); }
let demoQ = [5, 9, 3, 0, 6, 4, 8, 2], demoI = 0;
function demo(i) { const n = i ?? demoQ[demoI++ % demoQ.length]; setStage(Core.copy(SAMPLES[n].s), { src: { i: n } }); const S = Core.solver(L); S.run(60000); newRun(); run.inp = S.inp || []; setMode('demo'); wipe = 0; camTo(true); }

// ---------- 主人公の体（見た目の動き） ----------
const body = { ph: 0, sq: 0, sv: 0, face: 1, sc: [], reset(s) { this.sq = this.sv = 0; this.face = 1; this.sc = Array.from({ length: 6 }, (_, i) => ({ x: s.x - i * .1, y: s.y - .45, a: s.x - i * .1, b: s.y - .45 })); },
  tick(s) { if (s.on) this.ph += Math.abs(s.vx) / 60 / 1.5; if (s.vx > .3) this.face = 1; else if (s.vx < -.3) this.face = -1; if (s.land > 3) { this.sv = Math.min(.24, s.land * .012); } if (s.jumped) this.sv = -.16; if (s.spr) this.sv = -.26; this.sv += -this.sq * .16; this.sv *= .78; this.sq = clamp(this.sq + this.sv, -.5, .6);
    const ax = s.x - this.face * .1, ay = s.y - .43; this.sc[0].x = ax; this.sc[0].y = ay; for (let i = 1; i < 6; i++) { const q = this.sc[i], vx = (q.x - q.a) * .9, vy = (q.y - q.b) * .9; q.a = q.x; q.b = q.y; q.x += vx - this.face * .004 + Math.sin(now * 9 + i) * .0025; q.y += vy + .0055; const p = this.sc[i - 1], dx = q.x - p.x, dy = q.y - p.y, d = Math.hypot(dx, dy) || 1; q.x = p.x + dx / d * .12; q.y = p.y + dy / d * .12; } } };
const lp = (a, b, u) => a + (b - a) * u, X = x => (x - cam) * px, Y = y => oy + y * px;
function drawHero(s, p, al, k, c, mini) {
  const x = p ? lp(p.x, s.x, al) : s.x, y = p ? lp(p.y, s.y, al) : s.y, K = px / 100 * 1.02;
  if (!mini) { let gy = Math.ceil(y - .01); while (gy < R && !Core.solid(L, s, clamp(Math.floor(x), 0, st.w - 1), gy) && st.c[clamp(Math.floor(x), 0, st.w - 1) * R + gy] !== Core.ONE) gy++; if (gy < R) { const h = gy - y; g.globalAlpha = clamp(.34 - h * .06, .06, .34); Art.el(g, X(x + h * .05), Y(gy) - px * .01, px * (.34 - h * .02), px * .075, '#150a05'); g.globalAlpha = 1; }
    const sc = body.sc, C = Art.COL[c][3]; if (sc.length && !s.dead) { g.save(); for (const [w, a] of [[.17, 1], [.06, .35]]) { g.strokeStyle = a === 1 ? C : '#fff'; g.globalAlpha = a; g.lineWidth = px * w; g.lineCap = g.lineJoin = 'round'; g.beginPath(); g.moveTo(X(x - body.face * .1), Y(y - .43)); for (let i = 1; i < 5; i++) g.quadraticCurveTo(X(sc[i].x), Y(sc[i].y), X((sc[i].x + sc[i + 1].x) / 2), Y((sc[i].y + sc[i + 1].y) / 2)); g.stroke(); } g.restore(); } }
  g.save(); g.translate(X(x), Y(y) + 1); if (s.dead && !mini) { const u = run.dead / 34; g.translate(0, -px * (3.1 * u - 4.2 * u * u) * 1.2); g.rotate(u * 5 * body.face); g.translate(0, px * .1); } g.scale(K * body.face, K); Art.hero(g, k, c, { ph: body.ph, vx: s.vx / L.v, vy: s.vy, on: s.on, sq: body.sq, t: now, blink: (now % 3.1) < .12 || s.dead }); g.restore();
}
// ---------- つぶ ----------
function burst(x, y, n, k, c) { if (RM) n = Math.ceil(n / 3); if (FX.length > 260) return; for (let i = 0; i < n; i++) { const a = Math.random() * 6.28, v = (.6 + Math.random()) * (k === 'paper' ? 5 : 2.4); FX.push({ x, y, vx: Math.cos(a) * v * (k === 'dust' ? 1 : .8), vy: k === 'dust' ? -Math.random() * 1.6 : k === 'paper' ? -Math.abs(Math.sin(a)) * v * 1.5 - 2 : Math.sin(a) * v, t: 0, d: (k === 'paper' ? 1.7 : .5) * (.7 + Math.random() * .6), k, c: Array.isArray(c) ? c[Math.random() * c.length | 0] : c, r: Math.random() * 6 }); } }
const CONF = [['#e2573d', '#f3b65a', '#7fb069', '#fff3d6', '#5d9a63'], ['#e2607c', '#6cb8c0', '#f2b63c', '#fffdf6', '#8a6cc0'], ['#7ff5dc', '#ff9ec0', '#ffe08a', '#ffffff', '#6fc4ff']];
function drawFX(dt) { for (let i = FX.length - 1; i >= 0; i--) { const p = FX[i]; p.t += dt; if (p.t > p.d) { FX.splice(i, 1); continue; } const u = p.t / p.d; p.x += p.vx * dt; p.y += p.vy * dt; if (p.k === 'paper') { p.vy += 7 * dt; p.vx *= .985; p.vy = Math.min(p.vy, 2.2); } else { p.vx *= .93; p.vy *= .93; } g.globalAlpha = (1 - u) * (p.k === 'dust' ? .7 : 1); if (p.k === 'paper') { g.save(); g.translate(X(p.x), Y(p.y)); g.rotate(p.r + p.t * 5); g.scale(1, Math.cos(p.t * 9 + p.r)); g.fillStyle = p.c; if (st.th === 2) { g.beginPath(); g.arc(0, 0, px * .09, 0, 7); g.fill(); } else g.fillRect(-px * .1, -px * .055, px * .2, px * .11); g.restore(); } else { g.fillStyle = p.c; g.beginPath(); g.arc(X(p.x), Y(p.y), px * (p.k === 'dust' ? .05 + u * .13 : .07 * (1 - u) + .02), 0, 7); g.fill(); } } g.globalAlpha = 1; }

// ---------- 1まいの絵 ----------
function pathDots(a, b, c, d) { g.save(); g.setLineDash([px * .1, px * .14]); g.lineWidth = Math.max(2, px * .06); g.strokeStyle = 'rgba(255,255,255,.95)'; g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 3; g.beginPath(); g.moveTo(X(a), Y(b)); g.lineTo(X(c), Y(d)); g.stroke(); g.restore(); }
function arc(x, y, dir, col, lab) { const Tt = Core.airT(L.g, L.h), n = 26; g.save(); g.strokeStyle = col; g.lineWidth = px * .09; g.lineCap = 'round'; g.setLineDash([px * .04, px * .2]); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 3; g.beginPath(); for (let i = 0; i <= n; i++) { const t = Tt * i / n; g.lineTo(X(x + dir * L.v * t), Y(y - L.v0 * t + L.g * t * t / 2)); } g.stroke(); g.restore(); if (lab) label(x + dir * L.v * Tt / 2, y - L.h - .55, lab); }
function label(x, y, t, c = '#fffaf0', f = '#2b1d12') { g.save(); g.font = `800 ${Math.round(px * .31)}px "Hiragino Kaku Gothic ProN","Yu Gothic",Meiryo,sans-serif`; const w = g.measureText(t).width + px * .35, h = px * .54, a = clamp(X(x) - w / 2, 4, CW - w - 4), b = Math.max(4, Y(y) - h / 2); g.shadowColor = 'rgba(0,0,0,.4)'; g.shadowBlur = 5; g.fillStyle = c; g.beginPath(); g.roundRect(a, b, w, h, h * .22); g.fill(); g.shadowColor = 'transparent'; g.fillStyle = f; g.textBaseline = 'middle'; g.fillText(t, a + px * .175, b + h * .54); g.restore(); }
function draw(al, dt) {
  const s = run && (mode === 'play' || mode === 'demo') ? run.s : null, tw = mode === 'crowd' ? CK.t : s ? Math.max(0, s.t - 1 + al) : now * 60, W = CW / px;
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; if (zoom > 1.001 && s) { const zx = X(s.x), zy = Y(s.y - .6); g.translate(zx, zy); g.scale(zoom, zoom); g.translate(-zx, -zy); } if (shake > 0 && !RM) { g.translate((Math.random() - .5) * shake * px * .16, (Math.random() - .5) * shake * px * .16); shake = Math.max(0, shake - dt * 4); }
  for (const l of BG) { const w = l.c.width; let x = -((cam * px * l.k + (l.k > .04 && l.k < .11 ? now * 5 * dpr : 0)) % w); for (; x < CW; x += w) g.drawImage(l.c, Math.round(x), 0); }
  const a = Math.max(0, Math.floor(cam) - 1), b = Math.min(st.w - 1, Math.ceil(cam + W) + 1), wt = now * .55;
  T.draw(g, 'goal', X(st.gx), Y(st.gy), now * .4, 12);
  for (let x = a; x <= b; x++) for (let y = 0; y < R; y++) { const k = st.c[x * R + y]; if (k === Core.WND) T.draw(g, k, X(x), Y(y), now * .9 + x * .3, 12); }
  const lx = Math.round(cam * px), sw = Math.min(CW, land.width - lx); if (sw > 0) g.drawImage(land, lx, 0, sw, land.height, 0, oy, sw, land.height);
  if (oy + (R + 1) * px < CHh) { g.fillStyle = '#000'; }
  const S0 = mode === 'crowd' ? CK.lead : s;
  for (let x = a; x <= b; x++) for (let y = 0; y < R; y++) {
    const i = x * R + y, k = st.c[i]; if (!k || k === Core.F || k === Core.WND || k === Core.WLK || k === Core.FLY || k === Core.MH || k === Core.MV) continue; let sx = X(x), sy = Y(y);
    if (k === Core.CRB && S0 && L.ci[i] >= 0) { const c0 = S0.cr[L.ci[i]]; if (c0) { const e = S0.t - c0; if (e >= 27) { if (e < 45) { g.globalAlpha = 1 - (e - 27) / 18; T.draw(g, k, sx, sy + (e - 27) ** 2 * px * .004); g.globalAlpha = 1; } else if (e > 180) { g.globalAlpha = (e - 180) / 60; T.draw(g, k, sx, sy); g.globalAlpha = 1; } continue; } sx += Math.sin(e * 2.2) * px * .035; } }
    if (k === Core.DOOR) { const o = S0 && S0.sw ? Math.min(1, (S0.t - (S0.st || 0)) / 24) : 0; if (o >= 1) continue; if (o > 0) { g.globalAlpha = 1 - o; T.draw(g, k, sx, sy - o * px * .9); g.globalAlpha = 1; } else T.draw(g, k, sx, sy); continue; }
    if (k === Core.SEED) { if (s && run.seeds.has(i)) continue; T.draw(g, k, sx, sy, now * .6 + x * .17, 12); continue; }
    if (k === Core.SPR) { const p = s && run.spr && run.spr[0] === x && run.spr[1] === y ? clamp((s.t - run.spr[2]) / 26, 0, 1) : 1; T.draw(g, k, sx, sy, p < 1 ? Math.abs(Math.cos(p * 9)) * (1 - p) * .99 : .0, 10); continue; }
    if (k === Core.SW) { T.draw(g, k, sx, sy, S0 && S0.sw ? .5 : 0, 2); continue; }
    if (k === Core.CP) { T.draw(g, k, sx, sy, s && !run.dm && !(run.cp && run.cp[0] === x && run.cp[1] === y) ? -1 : now * .7, 10); continue; }
    if (k === Core.SPK && y > 0 && Core.solid(L, s || L.s0 || (L.s0 = Core.init(L)), x, y - 1) && !Core.solid(L, s || L.s0, x, y + 1) && L.at(x, y + 1) !== Core.ONE) { g.save(); g.translate(sx + px / 2, sy + px / 2); g.rotate(Math.PI); T.draw(g, k, -px / 2, -px / 2); g.restore(); continue; }
    T.draw(g, k, sx, sy);
  }
  for (const m of L.mov) { const x = Core.movX(m, tw), y = Core.movY(m, tw); if (mode === 'edit' && m.n) m.k === Core.MH ? pathDots(m.x + 1, m.y + .2, m.x + 1 + m.n, m.y + .2) : pathDots(m.x + 1, m.y + .2, m.x + 1, m.y + .2 - m.n); if (x + 3 > a && x < b + 1) T.draw(g, m.k, X(x), Y(y), now * .7, 10); }
  for (const e of L.wk) { const x = Core.wkX(e, tw); if (x < a - 1 || x > b + 1) continue; const mv = Core.wkX(e, tw + 1) >= x; g.globalAlpha = .28; Art.el(g, X(x), Y(e.y + 1), px * .4, px * .07, '#150a05'); g.globalAlpha = 1; g.save(); g.translate(X(x), 0); g.scale(mv ? 1 : -1, 1); T.draw(g, Core.WLK, -px / 2, Y(e.y), now * 1.4, 10); g.restore(); }
  for (const e of L.fl) { if (e.x < a - 1 || e.x > b + 1) continue; if (mode === 'edit' && e.n) pathDots(e.x + .5, e.y + .5, e.x + .5, e.y + .5 - e.n); T.draw(g, Core.FLY, X(e.x), Y(Core.flY(e, tw) - .5), now * 2.2, 10); }
  for (let i = pops.length - 1; i >= 0; i--) { const p = pops[i]; p.t += dt * 5; if (p.t >= 1) { pops.splice(i, 1); continue; } g.strokeStyle = p.c; g.globalAlpha = 1 - p.t; g.lineWidth = px * .09 * (1 - p.t) + 1; const q = p.t * .28; g.beginPath(); g.roundRect(X(p.x - q), Y(p.y - q), px * (1 + 2 * q), px * (1 + 2 * q), px * .2); g.stroke(); g.globalAlpha = 1; }
  if (mode === 'edit') drawEdit(a, b);
  if (mode === 'check') { g.globalAlpha = .9; g.drawImage(CK.dots, cam * 26, 0, W * 26, (R + 1) * 26, 0, oy, CW, (R + 1) * px); g.globalAlpha = 1; const q = CK.S.best; if (q) label(q[0], q[1] - 1.5, 'ここまで 行けた'); }
  if (mode === 'crowd') drawCrowd();
  if (s) { drawHero(s, run.p, al, st.hs, st.hc); if (mode === 'play') for (const m of miss) mark(m[0], m[1], .55); }
  else if (mode === 'edit') { const p = { x: st.sx + .5, y: st.sy + 1, vx: 0, vy: 0, on: 1, dead: 0, cr: [], sw: 0, t: 0 }, o = [body.sq, body.face]; body.sq = 0; body.face = 1; const sc = body.sc; body.sc = []; drawHero(p, null, 0, st.hs, st.hc); body.sc = sc; [body.sq, body.face] = o; }
  if (mode === 'edit' && cur) { g.fillStyle = 'rgba(255,255,255,.3)'; g.strokeStyle = '#fff'; g.lineWidth = 2 * dpr; g.fillRect(X(cur[0]), Y(cur[1]), px, px); g.strokeRect(X(cur[0]), Y(cur[1]), px, px); g.fillStyle = 'rgba(255,255,255,.16)'; g.fillRect(X(cur[0]), 0, px, CHh); g.fillRect(0, Y(cur[1]), CW, px); }
  drawFX(dt); g.setTransform(1, 0, 0, 1, 0, 0);
  if (wipe < 1) { const r = Math.hypot(CW, CHh) * .62 * wipe * wipe; g.fillStyle = T.info.ink; g.beginPath(); g.rect(0, 0, CW, CHh); g.moveTo(CW / 2 + Math.max(.1, r), CHh / 2); g.arc(CW / 2, CHh / 2, Math.max(.1, r), 0, 6.283186, true); g.closePath(); g.fill(); }
}
function mark(x, y, al = 1) { g.save(); g.globalAlpha = al; g.translate(X(x), Math.min(Y(y - .45), CHh - px * .4)); for (const [c, w] of [['#fff', .2], ['#c4442b', .11]]) { g.strokeStyle = c; g.lineWidth = px * w; g.lineCap = 'round'; g.beginPath(); const q = px * .17; g.moveTo(-q, -q); g.lineTo(q, q); g.moveTo(q, -q); g.lineTo(-q, q); g.stroke(); } g.restore(); }
function line(P, c, w) { if (P.length < 4) return; g.save(); g.lineJoin = g.lineCap = 'round'; g.strokeStyle = c; g.lineWidth = w; g.beginPath(); for (let i = 0; i < P.length; i += 2) P[i] === null ? 0 : (i === 0 || P[i - 2] === null) ? g.moveTo(X(P[i]), Y(P[i + 1] - .4)) : g.lineTo(X(P[i]), Y(P[i + 1] - .4)); g.stroke(); g.restore(); }
function drawEdit(a, b) {
  g.fillStyle = st.th === 2 ? 'rgba(190,240,255,.2)' : 'rgba(70,40,20,.17)'; for (let x = a; x <= b + 1; x++) g.fillRect(Math.round(X(x)), oy, 1, R * px); for (let y = 0; y <= R; y++) g.fillRect(Math.max(0, X(0)), oy + y * px, CW, 1);
  if (trail.length) { line(trail, 'rgba(0,0,0,.35)', px * .16); line(trail, '#ffe27a', px * .08); }
  for (const m of miss) mark(m[0], m[1], .9);
  if (marks) { if (marks.ok) { line(marks.path, 'rgba(0,0,0,.4)', px * .17); line(marks.path, '#7ff0b8', px * .09); marks.win.forEach((w, i) => { const c = w.f < 8 ? '#ff7a5c' : w.f < 14 ? '#ffd45e' : '#b9f2cf'; label(w.x, w.y - 1.35, w.max ? 'よゆう' : `${(w.f / 60).toFixed(2)}秒`, c); }); }
    else { g.save(); g.lineWidth = px * .1; g.strokeStyle = 'rgba(220,40,40,.75)'; for (const [x, y] of marks.no) { if (x < a || x > b) continue; g.save(); g.beginPath(); g.rect(X(x), Y(y), px, px * .5); g.clip(); g.beginPath(); for (let i = -1; i < 5; i++) { g.moveTo(X(x) + i * px * .26, Y(y) + px * .5); g.lineTo(X(x) + (i + 1.4) * px * .26, Y(y)); } g.stroke(); g.restore(); } g.restore(); const w = marks.why; if (w.kind === 'gap' || w.kind === 'high') arc(marks.ex, w.y, marks.dir, '#ffe27a'); g.save(); const bo = Math.abs(Math.sin(now * 4)) * .15; mark(w.x, w.y - bo); g.restore(); label(w.x, w.y - 2.6 - bo, 'ここで 止まった', '#ffe1d6', '#8a1f10'); } }
  if (arcT > 0) { arc(st.sx + .8, st.sy + 1, 1, '#fff', `とべる幅 およそ${Core.reach(L.g, L.h, L.v).toFixed(1)}マス`); }
}
function camTo(snap) { if (!run) return; const W = CW / px, s = run.s, want = clamp(s.x - W * (body.face > 0 ? .36 : .56) + (s.vx / L.v) * .5, 0, Math.max(0, st.w - W)); cam = snap ? want : cam + (want - cam) * .085; }

// ---------- 1コマの進行 ----------
const keys = { l: 0, r: 0, j: 0 }, cnt = { loop: 0, jump: 0, miss: 0, spring: 0, sw: 0, goal: 0 }; let auto = false;
const hitCard = k => { cnt[k]++; const e = document.querySelector(`#gtCode [data-k="${k}"]`); if (e) { e.classList.add('hit'); e.querySelector('span').textContent = cnt[k] + '回'; clearTimeout(e.tm); e.tm = setTimeout(() => e.classList.remove('hit'), 240); } };
function tick() {
  cnt.loop++; const r = run, s = r.s; r.p = { x: s.x, y: s.y };
  if (s.dead) { if (++r.dead > 34) { const t = s.t, sw = r.sw; r.s = Core.init(L, ...(r.cp || r.at || [st.sx, st.sy])); r.s.t = t; r.s.sw = sw || 0; r.dead = 0; r.p = null; body.reset(r.s); trail.push(null, null); if (r.inp) { demo(); } } else if (!s.won) r.f++; return; }
  if (s.won) { if (mode === 'demo' && ++r.over > 95) demo(); if (mode === 'play') { r.over++; zoom += ((RM ? 1 : 1.35) - zoom) * .07; if (r.over === 48) cleared(); } body.tick({ ...s, vx: 0, on: 1, land: r.over % 26 === 1 ? 9 : 0, jumped: 0, spr: 0 }); s.on = 1; s.vx = 0; return; }
  let d = keys.r - keys.l, j = keys.j; if (mode === 'demo') { const q = r.inp[r.f] || [0, 0]; d = q[0]; j = q[1]; } else if (auto) d = keys.l ? 0 : 1;
  const wl = s.sw; r.f++; Core.step(L, s, d, j, r.air && mode === 'play'); body.tick(s);
  if (r.f % 3 === 0 && trail.length < 9000) trail.push(s.x, s.y);
  if (s.jumped) { Snd.fx('jump'); hitCard('jump'); burst(s.x, s.y, 5, 'dust', T.info.dust); } if (s.land > 6) { Snd.fx('land'); burst(s.x, s.y, 7, 'dust', T.info.dust); } if (s.spr) { r.spr = [s.sx_, s.sy_, s.t]; Snd.fx('spring'); hitCard('spring'); burst(s.x, s.y, 9, 'dust', T.info.light); } if (s.sw && !wl) { s.st = s.t; r.sw = 1; Snd.fx('sw'); hitCard('sw'); if (mode === 'play') say('とびらが 開いた！', 'good'); }
  const x0 = Math.floor(s.x - .3), x1 = Math.floor(s.x + .3), y0 = Math.floor(s.y - .85), y1 = Math.floor(s.y - .05); for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) { if (x < 0 || y < 0 || x >= st.w || y >= R) continue; const i = x * R + y, k = st.c[i]; if (k === Core.SEED && !r.seeds.has(i)) { r.seeds.add(i); Snd.fx('seed', r.seeds.size - 1); burst(x + .5, y + .5, 12, 'spark', T.info.light); } if (k === Core.CP && !(r.cp && r.cp[0] === x && r.cp[1] === y)) { r.cp = [x, y]; r.cs = 1; Snd.fx('cp'); burst(x + .4, y + .3, 10, 'spark', T.info.light); if (mode === 'play') say('ここから やりなおせる', 'good', 1); } }
  if (s.dead) { r.miss++; miss.push([s.x, Math.min(s.y, R + .1)]); if (miss.length > 30) miss.shift(); Snd.fx('miss'); hitCard('miss'); shake = 1; burst(s.x, Math.min(s.y, R) - .5, 14, 'spark', Art.COL[st.hc][1]); if (mode === 'play') { say({ pit: 'おちた！', spk: 'とげに あたった', wk: 'てきに ぶつかった', fl: 'てきに ぶつかった' }[s.why], 'bad', .7); if (navigator.vibrate && !RM) try { navigator.vibrate(30); } catch (e) { } } }
  if (s.won) { r.over = 0; Snd.fx('clear'); hitCard('goal'); burst(st.gx + .5, st.gy + .2, 60, 'paper', CONF[st.th]); }
}

// ---------- クリア ----------
function cleared() {
  const r = run, all = r.seeds.size === seedN; let h = '', best = false, k = keyOf(st); const real = !r.air && r.full;
  if (real) { if (!bests[k] || r.f < bests[k]) { best = !!bests[k]; bests[k] = r.f; const q = Object.keys(bests); if (q.length > 80) delete bests[q[0]]; LS.set('best', bests); } proof = { k, t: Math.min(r.f, proofOk() ? proof.t : 1e9) }; if (src && src.i >= 0) { const p = prog[src.i] = obj(prog[src.i]); p.c = 1; if (all) p.s = 1; if (!r.miss) p.m = 1; p.n = (p.n || 0) + 1; LS.set('prog', prog); sampleUi(); } sendUi(); }
  h = `<h3>${r.air ? '空中ジャンプで ゴール' : 'クリア！'}</h3><div class="t">${sec(r.f)}<small>秒</small></div>`; if (best) h += '<span class="new">自己ベスト！</span>'; else if (real) h += `<p style="margin:0">自己ベスト ${sec(bests[k])}秒</p>`;
  if (src && src.from && st.t && real) h += `<p>${r.f <= st.t ? `作った人（${sec(st.t)}秒）に <b>勝った！</b>` : `作った人まで あと <b>${sec(r.f - st.t)}秒</b>`}</p>`;
  h += `<div class="gt-marks"><span class="on"><i></i>ゴール</span>${seedN ? `<span class="${all ? 'on' : ''}"><i></i>たね ${r.seeds.size}/${seedN}</span>` : ''}<span class="${r.miss ? '' : 'on'}"><i></i>${r.miss ? 'ミス ' + r.miss + '回' : 'ミスなし'}</span></div>`;
  const nx = src && src.i >= 0 && src.i < 9; h += `<div class="two">${nx ? '<button class="btn btn-primary" data-a="next">つぎの面へ</button><button class="btn btn-ghost" data-a="edit">作りかえる</button>' : src && src.from ? '<button class="btn btn-primary" data-a="edit">作りかえて 送り返す</button><button class="btn btn-ghost" data-a="sample">見本で遊ぶ</button>' : '<button class="btn btn-primary" data-a="send">友だちに送る</button><button class="btn btn-ghost" data-a="edit">つづきを作る</button>'}</div><button class="btn btn-ghost" data-a="again">もう1回 走る</button>`; card(h); lastR = `「${nameOf(st)}」を ${sec(r.f)}秒で クリア（ミス${r.miss}回）`;
}
let lastR = ''; const card = h => { $('gtOver').innerHTML = `<div class="gt-card">${h}</div>`; $('gtOver').hidden = false; };
$('gtOver').addEventListener('click', e => { const b = e.target.closest('[data-a]'); if (!b) return; const a = b.dataset.a; $('gtOver').hidden = true; if (a === 'next') openSample(src.i + 1); else if (a === 'again' || a === 'play') play(); else if (a === 'edit') edit(); else if (a === 'send') { edit(); stage.classList.contains('full') && full(false); $('send').scrollIntoView({ block: 'start' }); } else if (a === 'sample') openSample(nextSample()); else if (a === 'hard') { edit(); if (marks && marks.hx) cam = clamp(marks.hx - CW / px / 2, 0, Math.max(0, st.w - CW / px)); } });
const nextSample = () => { for (let i = 0; i < 10; i++) if (!(prog[i] && prog[i].c)) return i; return 0; };
function openSample(i, m = 'play') { setStage(Core.copy(SAMPLES[i].s), { src: { i } }); wipe = 0; if (m === 'play') { play(); say(`${i + 1}面　${SAMPLES[i].name}`, 'good', 1.6); } else edit(); view(); }
const view = () => { if (!stage.classList.contains('full')) { const r = stage.getBoundingClientRect(); if (r.top < 58 || r.top > innerHeight * .4) stage.scrollIntoView({ block: 'start' }); } };

// ---------- つくる ----------
const snap = () => { undo.push([Core.copy(st), proof]); if (undo.length > 60) undo.shift(); $('eUndo').disabled = false; };
function touched(a, b) { $('gtOver').hidden = true; L = Core.compile(st); T.bake(land, st, a - 1, b + 1); marks = null; if (src) src = src.i >= 0 || src.from ? null : src; st.t = 0; sendUi(); tag(); tip(); unsaved = true; }
function put(x, y, k) {
  if (x < 0 || x >= st.w || y < 0 || y >= R) return; const i = x * R + y;
  if (k === '@' || k === 'G') { if (st.c[i] === Core.F || (k === '@' ? st.gx === x && st.gy === y : st.sx === x && st.sy === y)) return; if (k === '@') { if (st.sx === x && st.sy === y) return; st.sx = x; st.sy = y; } else { if (st.gx === x && st.gy === y) return; st.gx = x; st.gy = y; } st.c[i] = 0; Snd.fx('put', 6); touched(x, x); return; }
  if ((x === st.sx && y === st.sy) || (x === st.gx && y === st.gy) || st.c[i] === k) return; const old = st.c[i]; st.c[i] = k; if ((k === Core.MH || k === Core.MV) && x + 1 < st.w && st.c[i + R] !== 0 && st.c[i + R] !== Core.F) st.c[i + R] = 0; pops.push({ x, y, t: 0, c: k ? '#fff' : '#ffb09a' }); Snd.fx(k ? 'put' : 'cut', R - y); burst(x + .5, y + .8, k ? 3 : 4, 'dust', k ? T.info.dust : '#c9b79a'); touched(x, x);
}
let pt = null;
const cell = e => { const r = cv.getBoundingClientRect(); return [Math.floor(((e.clientX - r.left) * dpr) / px + cam), Math.floor(((e.clientY - r.top) * dpr - oy) / px), e.clientX - r.left, r.width]; };
cv.addEventListener('pointerdown', e => {
  if (mode === 'play') { keys.j = 1; pt = { id: e.pointerId, j: 1 }; $('pJ').classList.add('on'); return; } if (mode !== 'edit' || pt) return; e.preventDefault(); try { cv.setPointerCapture(e.pointerId); } catch (_) { } const [x, y, cx, w] = cell(e); let k = PART[tool][0]; snap(); const u = undo.length; if (typeof k === 'number' && k && x >= 0 && x < st.w && y >= 0 && y < R && st.c[x * R + y] === k) k = 0; pt = { id: e.pointerId, x, y, k, cx, w, e, u }; cur = [x, y]; put(x, y, k);
});
function paint(e) { const [x, y, cx] = cell(e); pt.cx = cx; pt.e = e; if (x === pt.x && y === pt.y) return; const n = Math.max(Math.abs(x - pt.x), Math.abs(y - pt.y)), solo = [Core.MH, Core.MV, Core.WLK, Core.FLY, Core.CP, Core.SW, Core.SPR].includes(pt.k); if (!solo) for (let i = 1; i <= n; i++) put(Math.round(pt.x + (x - pt.x) * i / n), Math.round(pt.y + (y - pt.y) * i / n), pt.k); pt.x = x; pt.y = y; cur = [x, y]; }
cv.addEventListener('pointermove', e => { if (pt && pt.id === e.pointerId && !pt.j) paint(e); });
const pend = e => { if (!pt || pt.id !== e.pointerId) return; if (pt.j) { keys.j = 0; $('pJ').classList.remove('on'); } else { const q = undo[undo.length - 1]; if (q && Core.encode(q[0]) === Core.encode(st)) { undo.pop(); $('eUndo').disabled = !undo.length; } } pt = null; cur = null; }; addEventListener('pointerup', pend); addEventListener('pointercancel', pend);
$('eUndo').addEventListener('click', () => { const q = undo.pop(); if (!q) return; const u = undo, c = cam; setStage(q[0], { proof: q[1] }); undo = u; cam = Math.min(c, Math.max(0, st.w - CW / px)); $('eUndo').disabled = !undo.length; Snd.fx('cut'); tip(); });
function resize(d) { const w = clamp(st.w + d, Core.W0, Core.W1); if (w === st.w) return; snap(); const s = Core.copy(st), c = new Uint8Array(w * R); c.set(st.c.subarray(0, Math.min(w, st.w) * R)); if (w > st.w) for (let x = st.w; x < w; x++) for (let y = 0; y < R; y++) if (st.c[(st.w - 1) * R + y] === Core.F) c[x * R + y] = Core.F; s.w = w; s.c = c; if (d > 0 && s.gx > w - d - 8) s.gx += d; s.gx = Math.min(s.gx, w - 2); s.sx = Math.min(s.sx, w - 3); let y = s.gy; while (y > 0 && c[s.gx * R + y] === Core.F) y--; s.gy = y; Core.clean(s); s.t = 0; const u = undo, k = cam; setStage(s); undo = u; $('eUndo').disabled = false; cam = clamp(k + d, 0, Math.max(0, st.w - CW / px)); tip(); }
$('eLess').addEventListener('click', () => resize(-6)); $('eMore').addEventListener('click', () => resize(6));
$('eHere').addEventListener('click', () => { const W = CW / px; for (let k = 0; k < W; k++) for (const d of [1, -1]) { const x = Math.floor(cam + W * .3 + k * d); if (x < 0 || x >= st.w || x < cam || x > cam + W) continue; for (let y = R - 1; y > 0; y--) if ([Core.F, Core.ONE, Core.ICE, Core.CRB].includes(st.c[x * R + y]) && [0, Core.SEED, Core.CP].includes(st.c[x * R + y - 1])) { setMode('play'); newRun(x, y - 1, { full: false, at: [x, y - 1] }); miss = []; camTo(true); say('ここから 試すよ', 'good'); return; } } say('立てる床が ありません', 'bad'); });
function tip(t) { $('gtTip').textContent = t || (marks && marks.text) || PART[tool][2]; }
function palUi() { const P = $('gtPal'); P.innerHTML = ''; PART.forEach(([k, n, d], i) => { const b = document.createElement('button'); b.type = 'button'; b.title = d; b.className = i === tool ? 'on' : ''; b.setAttribute('aria-pressed', i === tool); const c = document.createElement('canvas'); c.width = c.height = 88; b.append(c); const s = document.createElement('span'); s.textContent = n; b.append(s); b.addEventListener('click', () => { tool = i; marks = marks && marks.ok ? marks : null; [...P.children].forEach((e, q) => { e.classList.toggle('on', q === i); e.setAttribute('aria-pressed', q === i); }); if (mode !== 'edit') edit(); tip(d); Snd.fx('put', 3); }); P.append(b); }); icons(); }
let icK = ''; function icons() { icK = st.th + '|' + st.hs + '|' + st.hc; const P = $('gtPal').children, A = themeAt(st.th, 60); PART.forEach(([k], i) => { const q = P[i].firstChild.getContext('2d'); q.setTransform(1, 0, 0, 1, 0, 0); q.clearRect(0, 0, 88, 88); if (k === '@') q.drawImage(Art.heroPic(st.hs, st.hc, 88), 0, 0); else if (k === 0) { q.strokeStyle = '#c4442b'; q.lineWidth = 7; q.lineCap = 'round'; q.setLineDash([1, 13]); q.strokeRect(16, 16, 56, 56); q.setLineDash([]); q.beginPath(); q.moveTo(32, 32); q.lineTo(56, 56); q.moveTo(56, 32); q.lineTo(32, 56); q.stroke(); } else if (k === Core.F) { const s = { w: 3, c: new Uint8Array(27) }; for (let y = 1; y < 9; y++) s.c[9 + y] = s.c[y] = s.c[18 + y] = 1; const l = A.land(s); A.bake(l, s, 0, 2); q.drawImage(l, 46, 42, 88, 88, 0, 0, 88, 88); } else if (k === Core.MH || k === Core.MV) { q.save(); q.scale(.62, .62); A.draw(q, k, 11, k === Core.MH ? 56 : 82, .1); q.restore(); q.strokeStyle = '#2f6b57'; q.lineWidth = 5; q.lineCap = 'round'; q.lineJoin = 'round'; q.beginPath(); if (k === Core.MH) { q.moveTo(22, 74); q.lineTo(66, 74); q.moveTo(56, 65); q.lineTo(67, 74); q.lineTo(56, 83); } else { q.moveTo(44, 46); q.lineTo(44, 10); q.moveTo(34, 20); q.lineTo(44, 9); q.lineTo(54, 20); } q.stroke(); } else if (k === 'G') { q.save(); q.scale(.62, .62); A.draw(q, 'goal', 41, 72, .1, 12); q.restore(); } else { if (k === Core.WND && st.th) { q.fillStyle = st.th === 1 ? '#6d9aa0' : '#17566f'; q.beginPath(); q.roundRect(8, 6, 72, 76, 12); q.fill(); } A.draw(q, k, 14, k === Core.ONE || k === Core.CRB ? 30 : 14, k === Core.WND ? .35 : .1); } }); }

// 地図
const map = $('gtMap'), mg = map.getContext('2d'); let mpt = null;
function drawMap() { const w = map.width, h = map.height; if (!w || $('gtEdit').hidden) return; const q = w / st.w, r = h / R, C = [['#f2d9a4', '#8a4f2b'], ['#d6eadd', '#e3a63f'], ['#0f4a69', '#7fb8c4']][st.th]; mg.fillStyle = C[0]; mg.fillRect(0, 0, w, h); const K = { [Core.F]: C[1], [Core.ONE]: '#b5793f', [Core.CRB]: '#d98a3c', [Core.ICE]: '#9fc4d8', [Core.SPR]: '#ff5f8f', [Core.MH]: '#3f9c5a', [Core.MV]: '#3f9c5a', [Core.SPK]: '#7a2c62', [Core.WLK]: '#c4442b', [Core.FLY]: '#c4442b', [Core.WND]: 'rgba(255,255,255,.45)', [Core.SW]: '#ffcf3c', [Core.DOOR]: '#a02c3c', [Core.SEED]: '#ffb42e', [Core.CP]: '#e2573d' }; for (let x = 0; x < st.w; x++) for (let y = 0; y < R; y++) { const k = st.c[x * R + y]; if (k) { mg.fillStyle = K[k]; if (k === Core.SEED) mg.fillRect((x + .3) * q, (y + .3) * r, q * .45, r * .5); else mg.fillRect(x * q, y * r, q + .6, r + .6); } } mg.fillStyle = '#fff'; mg.strokeStyle = '#000'; mg.lineWidth = 1; for (const [x, y, c] of [[st.sx, st.sy, '#fff'], [st.gx, st.gy, '#ffe13c']]) { mg.fillStyle = c; mg.beginPath(); mg.arc((x + .5) * q, (y + .4) * r, r * .85, 0, 7); mg.fill(); mg.stroke(); } mg.fillStyle = '#d1200f'; for (const m of miss) mg.fillRect(m[0] * q - 2, Math.min(h - 5, m[1] * r - 5), 5, 5); if (marks && !marks.ok) for (const [x, y] of marks.no) mg.fillRect(x * q, y * r, q, r * .5); if (mode === 'crowd') { mg.fillStyle = '#fff'; for (const r0 of CK.R) mg.fillRect(r0.s.x * q - 1.5, Math.min(R, r0.s.y) * r - 5, 3, 5); } const W = CW / px; mg.strokeStyle = '#fff'; mg.lineWidth = 3 * dpr; mg.strokeRect(cam * q, 1.5 * dpr, Math.min(w, W * q), h - 3 * dpr); mg.strokeStyle = '#16302a'; mg.lineWidth = 1 * dpr; mg.strokeRect(cam * q, 1.5 * dpr, Math.min(w, W * q), h - 3 * dpr); }
const mm = e => { const r = map.getBoundingClientRect(); cam = clamp((e.clientX - r.left) / r.width * st.w - CW / px / 2, 0, Math.max(0, st.w - CW / px)); }; map.addEventListener('pointerdown', e => { mpt = e.pointerId; try { map.setPointerCapture(mpt); } catch (_) { } mm(e); }); map.addEventListener('pointermove', e => { if (mpt === e.pointerId) mm(e); }); for (const n of ['pointerup', 'pointercancel']) map.addEventListener(n, () => mpt = null);

// ---------- しらべる係のCPU ----------
const proofOk = () => !!(proof && proof.k === keyOf(st));
function check() { if (mode === 'check' || mode === 'crowd') { CK.skip = 1; return; } const c = document.createElement('canvas'); c.width = st.w * 26; c.height = (R + 1) * 26; CK = { S: Core.solver(L), dots: c, dg: c.getContext('2d'), n: 0, t: 0, c: 0, d: 0, R: [], col: ['#fff3a8', '#8ef0ff', '#ffb0d0'][st.th], t0: performance.now() }; setMode('check'); marks = null; miss = []; cam = clamp(st.sx - 2, 0, Math.max(0, st.w - CW / px)); Snd.fx('sw'); view(); }
function checkTick(dt) {
  const C = CK, S = C.S;
  if (mode === 'check') {
    if (!S.done) { const t = performance.now(), quota = C.skip ? 1e9 : Math.min(400, 3 + C.n * C.n * .02); let k = 0; C.n++; while (!S.done && k < quota && performance.now() - t < (C.skip ? 30 : 7)) { S.run(4); k += 4; }
      C.dg.fillStyle = C.col; C.dg.globalAlpha = .8; for (let i = 0; i < S.dots.length; i += 2) { C.dg.beginPath(); C.dg.arc(S.dots[i] * 26, (S.dots[i + 1] - .4) * 26, 2.3, 0, 7); C.dg.fill(); } S.dots.length = 0; if (S.best) cam += (clamp(S.best[0] - CW / px * .5, 0, Math.max(0, st.w - CW / px)) - cam) * .08; if (S.done) C.w = 0; }
    else if (!S.ok) { if ((C.w += dt) > .6 || C.skip) failed(); }
    else { C.w += dt; if (!C.G) C.G = Core.bestG(L, S); const t = performance.now(); while (!C.B && performance.now() - t < 9) { const q = C.G.next(); if (q.done) C.B = q.value; } if (C.B && (C.w > .5 || C.skip)) { C.R = Array.from({ length: 100 }, (_, i) => Core.runner(L, C.B.T, C.B.tn, Core.SKILL.first, i + 1)); C.lead = C.R[0].s; C.U = 0; C.uc = 0; setMode('crowd'); say('100人の CPUが 試し遊び！', 'good', 1.6); const f = ['a']; C.pic = [0, 1, 2, 3, 4, 5].map(c => { const mk = p => { const v = Art.mk(px * 1.3, px * 1.5), q = v.getContext('2d'); q.scale(px / 100 * .62, px / 100 * .62); q.translate(90, 175); Art.hero(q, st.hs, c, p); return v; }; return [0, 1, 2, 3, 4, 5].map(i => mk({ ph: i / 6, vx: 1, on: 1, vy: 0, t: 0 })).concat([mk({ ph: 0, vx: 1, on: 0, vy: -1, t: 0 }), mk({ ph: 0, vx: 1, on: 0, vy: 1, t: 0 })]); }); } }
  } else {
    for (let k = 0; k < (C.skip ? 1e6 : 2); k++) { C.t++; let live = 0; for (let i = 0; i < 100; i++) { const r = C.R[i]; if (r.fin) continue; if (C.t <= (L.dyn ? (i % 3) * 240 : (i % 25) * 7)) { live++; continue; } if (r.tick()) { r.fin = r.s.won ? 1 : 2; r.ft = C.t; r.s.won ? C.c++ : C.d++; if (!r.s.won) miss.push([r.s.x, Math.min(r.s.y, R + .1)]); } else live++; } if (!live) { C.end = (C.end || 0) + 1; if (C.skip || C.end > 40) break; } }
    let mx = 0, ld = null; for (const r of C.R) if (!r.fin && r.s.x > mx) { mx = r.s.x; ld = r.s; } if (ld) { C.lead = L.dyn ? { ...ld, t: C.t } : ld; cam += (clamp(mx - CW / px * .55, 0, Math.max(0, st.w - CW / px)) - cam) * .07; }
    if (C.R.every(r => r.fin) && (C.skip || C.end > 40)) passed();
  }
}
function drawCrowd() { for (let i = 0; i < 100; i++) { const r = CK.R[i], s = r.s; if (r.fin) { const u = (CK.t - r.ft) / 50; if (u > 1 || r.fin === 1) continue; g.globalAlpha = 1 - u; } const x = X(s.x + ((i * 37 % 100) / 100 - .5) * .16), y = Y(s.y) - (r.fin ? (CK.t - r.ft) * px * .02 : 0); if (x < -px || x > CW + px) { g.globalAlpha = 1; continue; } const P = CK.pic[i % 6], q = P[s.on ? ((s.x * 1.4 + i * .1) * 4 | 0) % 6 : s.vy < 0 ? 6 : 7]; g.save(); g.translate(x, y); if (s.vx < -.5) g.scale(-1, 1); g.drawImage(q, -90 * px / 100 * .62, -175 * px / 100 * .62); g.restore(); g.globalAlpha = 1; } for (const m of miss) mark(m[0], m[1], .35); }
const LV = p => p >= .8 ? ['かんたん', 'はじめての人でも、すいすい進めそう。'] : p >= .35 ? ['ちょうどいい', '何回か失敗して、クリアできそう。'] : p >= .1 ? ['むずかしい', '何度も練習して、クリアできそう。'] : ['とても むずかしい', 'とちゅうの旗を置くか、きびしいジャンプを直すと、遊びやすくなる。'];
function passed() {
  const C = CK, B = C.B, p = C.c / 100, u = Core.rate(L, B.T, B.tn, Core.SKILL.used, 40).p, W = B.tn.win.filter(w => !w.max).sort((a, b) => a.f - b.f)[0], path = []; for (let i = 0; i < B.T.K; i += 2) path.push(B.T.x[i], B.T.y[i]); marks = { ok: 1, path, win: B.tn.win, hx: W && W.x, p, u }; proof = { k: keyOf(st), t: Math.min(B.t, proofOk() ? proof.t : 1e9), p }; const keep = marks, [n, d] = LV(p); setMode('edit'); marks = keep; miss = miss.slice(-30); marks.text = `クリアできます。${W ? `いちばん きびしいジャンプは、押せる時間が ${(W.f / 60).toFixed(2)}秒。` : ''}緑の線が、CPUの道です。`; tip(); sendUi(); Snd.fx('cp'); view();
  card(`<h3>クリアできる！</h3><p style="margin:2px 0">CPUの記録 <b>${sec(B.t)}秒</b></p><div class="gt-meter"><i style="width:${C.c}%"></i></div><p>はじめての人役のCPUは、1回目で <b>100人中 ${C.c}人</b>がクリア。<br>むずかしさ：<b>${n}</b>。${d}</p>${W ? `<p>いちばん きびしいジャンプ：押せる時間 <b>${(W.f / 60).toFixed(2)}秒</b></p>` : ''}<div class="two"><button class="btn btn-primary" data-a="send">友だちに送る</button><button class="btn btn-ghost" data-a="${W ? 'hard' : 'edit'}">${W ? 'そのジャンプを見る' : 'つづきを作る'}</button></div>`);
}
function failed() {
  const S = CK.S, w = Core.why(L, S), no = [], f = k => [Core.F, Core.ONE, Core.CRB, Core.ICE].includes(k); for (let x = 0; x < st.w; x++) for (let y = 1; y < R; y++) if (f(st.c[x * R + y]) && !f(st.c[x * R + y - 1]) && !S.stand[x * R + y - 1] && !(S.stand[Math.max(0, x - 1) * R + y - 1] && S.stand[Math.min(st.w - 1, x + 1) * R + y - 1])) no.push([x, y]);
  const rc = Core.reach(L.g, L.h, L.v), dir = st.gx + .5 >= w.x ? 1 : -1; let ex = w.x, t; if (w.x2 !== undefined) { ex = w.kind === 'gap' ? (dir > 0 ? w.x2 - w.gap + .3 : w.x2 + 1 + w.gap - .3) : w.x; }
  if (w.kind === 'gap') t = `穴の幅が ${w.gap}マス${w.up > 0 ? `・高さが ${w.up}マス上` : ''}。平らな所で とべるのは、およそ${rc.toFixed(1)}マスまで。${w.gap > rc - .1 ? '穴をせまくするか、ばね・動く床を置いてみよう。' : 'とげや てきを どけるか、足場を ふやしてみよう。'}`; else if (w.kind === 'high') t = `${w.up}マス 上の床に とどかない。ジャンプの高さは ${L.h}マス。うすい床や ばねを 置いてみよう。`; else if (w.kind === 'door') t = 'とびらを開ける スイッチが ありません。'; else t = 'この先へ 行ける道が 見つかりませんでした。通り道が ふさがっていないか、見てみよう。';
  if (!S.full) t += '（全部は 調べきれていません。自分で クリアできれば、送れます）'; setMode('edit'); marks = { ok: 0, why: w, no, ex, dir, text: 'CPUは ゴールできませんでした。' + t }; tip(); cam = clamp(w.x - CW / px * .4, 0, Math.max(0, st.w - CW / px)); say('CPUは ゴールできなかった', 'bad', 2.4); Snd.fx('no'); sendUi();
}

// ---------- 送る ----------
const url = () => PAGE + '#g=' + Core.encode({ ...st, t: proof ? proof.t : 0 });
function sendUi() { const ok = proofOk(); $('sendMsg').innerHTML = ok ? '<b>クリアできることが 分かっています。</b> リンクを送ると、友だちの画面で このゲームが始まります。あなたの側の一番いいタイムも いっしょに届きます。' : 'クリアできると分かったステージだけ 送れます。自分でクリアするか、CPUに調べてもらいましょう。'; $('bSend').textContent = ok ? '友だちに送る' : 'CPUに調べてもらう'; $('bCopy').disabled = !ok; $('codeOut').value = ok ? url() : ''; $('codeInfo').textContent = ok ? `ステージの文字は ${Core.encode({ ...st, t: proof.t }).length}文字。床も てきも きまりも、この中に入っています。名前は、えらんだ言葉だけです。` : '名前は、言葉をえらんで組み合わせます。'; }
async function copy(t) { try { await navigator.clipboard.writeText(t); return true; } catch (e) { const a = document.createElement('textarea'); a.value = t; a.style.cssText = 'position:fixed;opacity:0'; document.body.append(a); a.select(); let ok = false; try { ok = document.execCommand('copy'); } catch (_) { } a.remove(); return ok; } }
$('bCopy').addEventListener('click', async () => { $('bCopy').textContent = await copy(url()) ? 'コピーしました' : 'コピーできませんでした'; setTimeout(() => $('bCopy').textContent = 'リンクをコピー', 1700); });
$('bSend').addEventListener('click', async () => { if (!proofOk()) { if (mode !== 'check' && mode !== 'crowd') check(); view(); return; } const d = { title: nameOf(st), text: `ゲームを作ったよ！「${nameOf(st)}」クリアできるかな？ 記録は ${sec(proof.t)}秒`, url: url() }; if (navigator.share) { try { await navigator.share(d); return; } catch (e) { if (e.name === 'AbortError') return; } } $('bSend').textContent = await copy(d.text + '\n' + d.url) ? 'コピーしました。はりつけて送ろう' : 'コピーできませんでした'; setTimeout(sendUi, 2200); });
N.forEach((a, i) => { const s = $('n' + i); a.forEach((t, k) => s.add(new Option(t, k))); s.addEventListener('change', () => { st.n[i] = +s.value; sendUi(); tag(); unsaved = true; }); });
function receive() { const m = location.hash.match(/^#g=(.*)$/); if (!m) return false; let s = null; try { s = Core.decode(decodeURIComponent(m[1])); } catch (e) { } if (!s) { demo(); say('リンクの文字が こわれているようです。見本を どうぞ', 'bad', 5); return true; } setStage(s, { src: { from: 1 } }); newRun(); run.inp = []; setMode('demo'); wipe = 0; const n = s.c.reduce((a, k) => a + (k > 0 && k !== 1), 0); card(`<h3>ゲームが とどいたよ</h3><div class="t" style="font-size:23px;line-height:1.45">${nameOf(s)}</div><p>${s.t ? `作った側の記録は <b>${sec(s.t)}秒</b>。こえられるかな？` : 'クリアを めざそう。'}<br>長さ ${s.w}マス・部品 ${n}こ</p><div class="two"><button class="btn btn-primary" data-a="play">▶ あそぶ</button><button class="btn btn-ghost" data-a="edit">中を見る</button></div>`); return true; }
addEventListener('hashchange', receive);

// ---------- 作品だな ----------
let works = LS.get('works', []); if (!Array.isArray(works)) works = [];
works = works.filter(w => w && typeof w.c === 'string' && Core.decode(w.c)).slice(0, 24);
const tbg = {}; function thumb(c, s, ox) { const q = c.getContext('2d'), w = c.width, h = c.height, p = 24, A = themeAt(s.th, p), c0 = A.info; q.fillStyle = Art.LG(q, 0, 0, 0, h, ...[['#f6d093', '#fdf0cd'], ['#e9f4e6', '#b9dccf'], ['#1a7088', '#0a2b52']][s.th]); q.fillRect(0, 0, w, h); for (const l of tbg[s.th] ||= Art.backdrop(s.th, 180)) { const z = h / 180, W2 = l.c.width * z; for (let x = -(((ox ?? 0) * h / 9.3 * l.k + 40 * l.k) % W2); x < w; x += W2) q.drawImage(l.c, x, 0, W2, h); } q.save(); q.scale(h / (9.3 * p), h / (9.3 * p)); const N0 = Math.ceil(w / h * 9.3), x0 = clamp(ox ?? 0, 0, Math.max(0, s.w - N0)); q.translate(-x0 * p, 0); A.draw(q, 'goal', s.gx * p, s.gy * p, 0, 12); const l = A.land(s); A.bake(l, s, x0, x0 + N0 + 1); q.drawImage(l, 0, 0); for (let x = Math.floor(x0); x < Math.min(s.w, x0 + N0 + 2); x++) for (let y = 0; y < R; y++) { const k = s.c[x * R + y]; if (k > 1) A.draw(q, k, x * p, y * p, k === Core.SPR || k === Core.SW ? 0 : .1); } const H = Art.heroPic(s.hs, s.hc, Math.round(p * 1.7)); q.drawImage(H, s.sx * p - p * .3, s.sy * p - p * .55); q.restore(); }
function worksUi() { const P = $('gtWorks'); P.innerHTML = works.length ? '' : '<p class="gt-hint" style="grid-column:1/-1;margin:0">まだ ありません。最初の1こを しまってみましょう。</p>'; works.forEach((w, i) => { const s = Core.decode(w.c), e = document.createElement('div'); e.className = 'gt-work'; e.innerHTML = `<canvas width="320" height="180"></canvas><b>${nameOf(s)}</b><small>${w.p ? 'クリアできる' : 'まだ 調べていない'}</small><div><button type="button" data-w="o">ひらく</button><button type="button" data-w="d">けす</button></div>`; thumb(e.firstChild, s); let sure = 0; e.addEventListener('click', q => { const a = q.target.dataset.w; if (a === 'o') { setStage(Core.decode(w.c), { proof: w.p ? { k: keyOf(s), t: s.t } : null }); wipe = 0; edit(); view(); } if (a === 'd') { if (!sure) { sure = 1; q.target.textContent = '本当に？'; setTimeout(() => { sure = 0; q.target.textContent = 'けす'; }, 2500); return; } works.splice(i, 1); LS.set('works', works); worksUi(); } }); P.append(e); }); }
$('wSave').addEventListener('click', () => { const b = $('wSave'), c = Core.encode({ ...st, t: proofOk() ? proof.t : 0 }), same = works.findIndex(w => { const d = Core.decode(w.c); return d && nameOf(d) === nameOf(st); }); let t = 'しまいました'; if (same >= 0) { works[same] = { c, p: proofOk() ? 1 : 0 }; t = '同じ名前の作品を 新しくしました'; } else if (works.length >= 24) t = 'たなが いっぱいです'; else works.unshift({ c, p: proofOk() ? 1 : 0 }); if (t !== 'たなが いっぱいです' && !LS.set('works', works)) t = 'この端末では しまえませんでした'; unsaved = false; worksUi(); b.textContent = t; setTimeout(() => b.textContent = 'いまのステージを しまう', 1900); });
$('wNew').addEventListener('click', () => { const s = Core.blank(30); s.th = st.th; s.hs = st.hs; s.hc = st.hc; s.n = [Math.random() * 16 | 0, Math.random() * 16 | 0, Math.random() * 16 | 0]; setStage(s); wipe = 0; edit(); view(); });

// ---------- 見本・きまり ----------
function sampleUi() { const P = $('gtSamples'); let n = 0; if (!P.children.length) SAMPLES.forEach((q, i) => { const b = document.createElement('button'); b.type = 'button'; b.innerHTML = `<canvas width="320" height="180"></canvas><div><b>${i + 1}　${q.name}</b><small>${nameOf(q.s)}</small></div><span class="m"><i></i><i></i><i></i></span>`; b.addEventListener('click', () => openSample(i)); P.append(b); }); [...P.children].forEach((b, i) => { const p = obj(prog[i]), m = b.querySelectorAll('.m i'); [p.c, p.s, p.m].forEach((v, k) => { m[k].classList.toggle('on', !!v); n += v ? 1 : 0; }); b.setAttribute('aria-label', `${i + 1}面 ${SAMPLES[i].name}。しるし ${[p.c, p.s, p.m].filter(Boolean).length}こ`); }); $('mkCnt').textContent = `しるし ${n} / 30（ゴール・たね全部・ミスなし）`; }
function ruleUi() { $('rulesFor').textContent = `いまのステージ「${nameOf(st)}」のきまりです。変えると、すぐに上のゲームが変わります。`; [['rJ', st.j], ['rG', st.g], ['rV', st.v]].forEach(([i, v]) => $(i).value = v); $('vJ').textContent = Core.JH[st.j] + 'マス'; $('vG').textContent = Core.G[st.g] + ' マス/秒²' + (st.g === 3 ? '（ふつう）' : st.g < 3 ? '（ふわふわ）' : '（おもい）'); $('vV').textContent = Core.SP[st.v] + ' マス/秒'; $('rOut').innerHTML = `平らな所で とべる穴は、およそ <b>${Core.reach(L.g, L.h, L.v).toFixed(1)}マス</b>まで。空中の時間は <b>${Core.airT(L.g, L.h).toFixed(2)}秒</b>。`; for (const [id, v] of [['sTh', st.th], ['sHs', st.hs], ['sHc', st.hc]]) [...$(id).children].forEach((b, i) => { b.classList.toggle('on', i === v); b.setAttribute('aria-pressed', i === v); }); if (hcK >= 0 && hcK !== st.hc) heroUi(); }
function rule(k, v) { if (st[k] === v) return; if (mode !== 'edit') edit(); $('gtOver').hidden = true; snap(); st[k] = v; if (k === 'th') { wipe = 0; dress(); icons(); } if (k === 'hs' || k === 'hc') { icons(); heroUi(); } L = Core.compile(st); marks = null; if ('gjv'.includes(k)) { arcT = 3.2; cam = clamp(st.sx - 2, 0, Math.max(0, st.w - CW / px)); st.t = 0; if (src) src = null; } ruleUi(); sendUi(); tag(); tip(); unsaved = true; }
[['rJ', 'j'], ['rG', 'g'], ['rV', 'v']].forEach(([i, k]) => $(i).addEventListener('input', () => rule(k, +$(i).value)));
let hcK = -1; function heroUi() { if (!$('sHs').children.length) return; hcK = st.hc; [...$('sHs').children].forEach((b, i) => { const q = b.firstChild.getContext('2d'); q.clearRect(0, 0, 120, 120); q.drawImage(Art.heroPic(i, st.hc, 120), 0, 0); }); }
function segs() { Art.TH.forEach((t, i) => { const b = document.createElement('button'); b.type = 'button'; b.innerHTML = `<canvas width="200" height="112" style="width:100%"></canvas>${t.name}`; const s = Core.make({ w: 20, s: [3, 5], e: [9, 4], th: i, hs: [0, 1, 3][i], hc: [0, 3, 2][i], n: [0, 0, 0], gr: [[0, 6, 6], [9, 19, 5]], p: '^5,5 *7,3' }); setTimeout(() => thumb(b.firstChild, s, 1), 30 + i * 60); b.addEventListener('click', () => rule('th', i)); $('sTh').append(b); }); Art.KIND.forEach((n, i) => { const b = document.createElement('button'); b.type = 'button'; b.innerHTML = `<canvas width="120" height="120" style="width:60px"></canvas>${n}`; b.addEventListener('click', () => rule('hs', i)); $('sHs').append(b); }); Art.COL.forEach((c, i) => { const b = document.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', Art.COLN[i]); b.style.background = `linear-gradient(135deg,${c[1]} 0 34%,${c[0]} 34% 72%,${c[3]} 72%)`; b.addEventListener('click', () => rule('hc', i)); $('sHc').append(b); }); }

// ---------- 中をのぞく ----------
$('gtCode').innerHTML = [['jump', '<em>ジャンプをおした</em>', 'そして', '<em>足が床についている</em>', '上へ とばす'], ['spring', '<em>ばねに のった</em>', '', '', 'もっと高く とばす'], ['sw', '<em>スイッチを ふんだ</em>', '', '', 'とびらを ぜんぶ開ける'], ['miss', '<em>とげ・てきに ふれた</em>', 'または', '<em>下に おちた</em>', 'やりなおし'], ['goal', '<em>ゴールに ふれた</em>', '', '', 'クリア！']].map(([k, a, m, b, d]) => `<li data-k="${k}">もし ${a}${m ? ' ' + m + ' ' + b : ''} なら → ${d}<span>0回</span></li>`).join('');
$('cAir').addEventListener('change', () => { const e = document.querySelectorAll('#gtCode [data-k="jump"] em')[1]; e.style.textDecoration = $('cAir').checked ? 'line-through' : ''; e.style.opacity = $('cAir').checked ? .5 : 1; if (run) run.air = $('cAir').checked; });

// ---------- 実験 ----------
const lab = { h: 2.6, g: 30, v: 5.2, an: null, C: null, busy: null }, lc1 = $('lab1Cv'), lc2 = $('lab2Cv');
function fit(c) { const w = Math.round(c.clientWidth * dpr), h = Math.round(c.clientHeight * dpr); if (c.width !== w || c.height !== h) { c.width = w; c.height = h; } const q = c.getContext('2d'); q.setTransform(1, 0, 0, 1, 0, 0); q.clearRect(0, 0, w, h); return [q, w, h]; }
const FT = (q, s, b = 700) => q.font = `${b} ${Math.round(s * dpr)}px "Hiragino Kaku Gothic ProN","Yu Gothic",Meiryo,sans-serif`;
function lab1() {
  if (!lc1.clientWidth) return; const [q, w, h] = fit(lc1), T0 = Core.airT(lab.g, lab.h), D = lab.v * T0, rc = D + Core.PW, sc = Math.min(w / (rc + 4.6), (h - 74 * dpr) / (lab.h + 1.3)), gy = h - 46 * dpr, A = lab.an, gap = A ? A.gap : rc, x0 = (w - (gap + 3.4) * sc) / 2 + 1.7 * sc, XX = x => x0 + x * sc, YY = y => gy - y * sc;
  q.strokeStyle = '#e8e2d2'; q.lineWidth = 1; for (let y = 0; y * sc < gy; y++) { q.beginPath(); q.moveTo(0, YY(y)); q.lineTo(w, YY(y)); q.stroke(); } for (let x = Math.ceil(-x0 / sc); XX(x) < w; x++) { q.beginPath(); q.moveTo(XX(x), 0); q.lineTo(XX(x), gy); q.stroke(); }
  for (const [a, b] of [[-30, 0], [gap, gap + 30]]) { q.fillStyle = Art.LG(q, 0, gy, 0, h, '#b27440', '#7d4526'); q.fillRect(XX(a), gy, (b - a) * sc, h); q.fillStyle = '#4f9358'; q.fillRect(XX(a), gy, (b - a) * sc, 7 * dpr); }
  const v0 = Math.sqrt(2 * lab.g * lab.h), P = t => [Core.PW / 2 + lab.v * t, v0 * t - lab.g * t * t / 2]; for (let i = 0; i <= 14; i++) { const [x, y] = P(T0 * i / 14); q.fillStyle = 'rgba(196,68,43,.13)'; q.fillRect(XX(x - .3), YY(y + Core.PH), .6 * sc, Core.PH * sc); } q.strokeStyle = '#c4442b'; q.lineWidth = 3 * dpr; q.beginPath(); for (let i = 0; i <= 50; i++) { const [x, y] = P(T0 * i / 50); q.lineTo(XX(x), YY(y)); } q.stroke();
  const ar = (a, b, c, d, t, tx, ty) => { q.strokeStyle = q.fillStyle = '#14181d'; q.lineWidth = 1.5 * dpr; q.beginPath(); q.moveTo(a, b); q.lineTo(c, d); q.stroke(); const an = Math.atan2(d - b, c - a); for (const [x, y, s] of [[a, b, an], [c, d, an + Math.PI]]) { q.beginPath(); q.moveTo(x + Math.cos(s + .4) * 8 * dpr, y + Math.sin(s + .4) * 8 * dpr); q.lineTo(x, y); q.lineTo(x + Math.cos(s - .4) * 8 * dpr, y + Math.sin(s - .4) * 8 * dpr); q.stroke(); } FT(q, 12.5, 800); q.textAlign = 'center'; const m = q.measureText(t).width; q.fillStyle = 'rgba(255,253,248,.92)'; q.fillRect(tx - m / 2 - 3 * dpr, ty - 12 * dpr, m + 6 * dpr, 16 * dpr); q.fillStyle = '#14181d'; q.fillText(t, tx, ty); q.textAlign = 'left'; };
  ar(XX(0), gy + 22 * dpr, XX(gap), gy + 22 * dpr, `穴 ${gap.toFixed(1)}マス`, XX(gap / 2), gy + 38 * dpr); const ax = Core.PW / 2 + D / 2; ar(XX(ax), YY(0), XX(ax), YY(lab.h), `高さ ${lab.h.toFixed(1)}`, XX(ax), YY(lab.h / 2)); FT(q, 12); q.fillStyle = '#59616c'; q.fillText(`空中の時間 ${T0.toFixed(2)}秒`, 10 * dpr, 20 * dpr);
  if (A) { const s = A.s; q.save(); q.translate(XX(s.x - A.e0), YY(7 - s.y)); q.scale(sc / 100 * .94, sc / 100 * .94); Art.hero(q, 0, 0, { ph: s.x / 1.5, vx: 1, vy: s.vy, on: s.on, sq: 0, t: now }); q.restore(); if (A.msg) { FT(q, 17, 800); q.fillStyle = A.msg[1]; q.textAlign = 'center'; q.fillText(A.msg[0], w / 2, 44 * dpr); q.textAlign = 'left'; } }
}
function lab1Ui() { $('lvH').textContent = lab.h.toFixed(1) + 'マス'; $('lvG').textContent = lab.g + ' マス/秒²'; $('lvV').textContent = lab.v.toFixed(1) + ' マス/秒'; const t = Core.airT(lab.g, lab.h), r = Core.reach(lab.g, lab.h, lab.v); $('lab1Out').innerHTML = `とべる穴の幅 ＝ 走る速さ × 空中の時間 ＋ 体の幅<br>＝ ${lab.v.toFixed(1)} × ${t.toFixed(2)} ＋ ${Core.PW} ＝ <b>${r.toFixed(1)}マス</b>`; lab.C = null; lab1(); lab2(); }
[['lH', 'h'], ['lG', 'g'], ['lV', 'v']].forEach(([i, k]) => $(i).addEventListener('input', () => { lab[k] = +$(i).value; lab.an = null; lab.busy = null; lab1Ui(); }));
$('lab1Set').addEventListener('click', () => { const b = lab.half; lab.half = !b; lab.g = b ? lab.g * 2 : Math.max(8, lab.g / 2); $('lG').value = lab.g; lab.g = +$('lG').value; $('lab1Set').textContent = b ? '重力だけ 半分にする' : '重力を 2倍にもどす'; lab.an = null; lab.busy = null; lab1Ui(); });
function labJump(gap, nx) { const q = Core.lab(Math.max(.3, gap), lab.g, lab.h, lab.v, 1, { coy: 1 }), s = Core.init(q.L), r = Core.reach(lab.g, lab.h, lab.v); let T1 = q.T; lab.an = { L: q.L, s, gap: Math.max(.3, gap), e0: 6, k: 0, T: T1, nx, w: 0, r }; s.x = Math.max(1.5, 6 - lab.v * .5); if (T1) { let k = 0; while (k < T1.K && T1.x[k] < s.x) k++; Object.assign(s, { x: T1.x[k], vx: lab.v, on: 1, y: 7 }); lab.an.k = k; } }
$('lab1Go').addEventListener('click', () => { const r = Core.reach(lab.g, lab.h, lab.v); labJump(r - .25, r + .25); });
function lab1Tick() { const A = lab.an; if (!A) return; const s = A.s; if (A.msg) { A.w++; if (A.w > 75) { if (A.nx) labJump(A.nx); else lab.an = null; } lab1(); return; } let j = 0; if (A.T) j = A.T.j[A.k] || 0; else { if (s.on && s.x + lab.v / 60 >= 6 + Core.PW / 2 - lab.v / 60 * .3) A.h = 1; j = A.h && s.x > 5.5 ? 1 : 0; } A.k++; const air = !s.on; Core.step(A.L, s, 1, j); if (s.on && s.x > 6 + A.gap - .3) A.msg = [`${A.gap.toFixed(1)}マス：とべた！`, '#2f6b57']; if (s.dead || s.y > 9.5) A.msg = [`${A.gap.toFixed(1)}マス：とどかない`, '#c4442b']; lab1(); }
// 実験2
const LINE = [['はじめての人役', Core.SKILL.first, {}, '#c4442b'], ['なれた人役', Core.SKILL.used, {}, '#2c6b86'], ['はじめての人役・手助けなし', Core.SKILL.first, { coy: 1, buf: 1 }, '#a97a24']];
function* lab2G() { const r = Core.reach(lab.g, lab.h, lab.v), n = 18, C = lab.C = { r, x: [], y: LINE.map(() => []), done: 0 }; for (let i = 0; i <= n; i++) { const gap = .5 + (r - .55) * i / n; C.x.push(gap); for (let k = 0; k < 3; k++) { const q = Core.lab(gap, lab.g, lab.h, lab.v, 5, LINE[k][2]); let p = 0; if (q.T && q.won) { const tn = yield* Core.tuneG(q.L, q.T); let c = 0; for (let m = 0; m < 60; m++) { const z = Core.runner(q.L, q.T, tn, LINE[k][1], m + 1); while (!z.tick()); if (z.s.won) c++; if (m % 6 === 5) yield; } p = c / 60; } C.y[k].push(p); } } C.done = 1; }
const cross = (C, k, p) => { for (let i = 1; i < C.y[k].length; i++) if (C.y[k][i - 1] >= p && C.y[k][i] < p) { const a = C.y[k][i - 1], b = C.y[k][i]; return C.x[i - 1] + (C.x[i] - C.x[i - 1]) * (a - p) / (a - b); } return null; };
function lab2() { if (!lc2.clientWidth) return; const [q, w, h] = fit(lc2), a = 44 * dpr, b = h - 40 * dpr, tp = 80 * dpr, r = Core.reach(lab.g, lab.h, lab.v), XX = x => a + x / (r * 1.08) * (w - a - 12 * dpr), YY = p => b - p * (b - tp), C = lab.C; q.fillStyle = 'rgba(255,212,94,.3)'; q.fillRect(a, YY(.8), w - a - 12 * dpr, YY(.35) - YY(.8)); FT(q, 11.5, 800); q.fillStyle = '#7a5600'; q.fillText('ちょうどいい（めやす）', a + 6 * dpr, YY(.35) - 6 * dpr); FT(q, 11.5); for (let p = 0; p <= 1.001; p += .25) { q.fillStyle = '#e2ded4'; q.fillRect(a, YY(p), w - a - 12 * dpr, 1); q.fillStyle = '#59616c'; q.textAlign = 'right'; q.fillText(Math.round(p * 100) + '%', a - 6 * dpr, YY(p) + 4 * dpr); } q.textAlign = 'center'; for (let x = 1; x < r * 1.08; x += r > 9 ? 2 : 1) q.fillText(x, XX(x), b + 16 * dpr); q.fillText('穴の幅（マス）', (a + w) / 2, b + 33 * dpr); q.strokeStyle = '#14181d'; q.setLineDash([4 * dpr, 4 * dpr]); q.lineWidth = dpr; q.beginPath(); q.moveTo(XX(r), tp); q.lineTo(XX(r), b); q.stroke(); q.setLineDash([]); q.textAlign = 'left'; LINE.forEach(([n, , , c], i) => { const y = (15 + i * 17) * dpr; q.fillStyle = c; q.fillRect(a, y - 5 * dpr, 20 * dpr, 4 * dpr); q.fillStyle = '#14181d'; q.fillText(n, a + 27 * dpr, y + 1 * dpr); }); q.textAlign = 'right'; q.fillText('とべる限界 →', XX(r) - 0, tp - 5 * dpr > 0 ? tp - 4 * dpr : 12); q.textAlign = 'left'; if (!C) return; LINE.forEach(([, , , c], k) => { q.strokeStyle = q.fillStyle = c; q.lineWidth = 2.5 * dpr; q.lineJoin = 'round'; if (k === 2) q.setLineDash([6 * dpr, 4 * dpr]); q.beginPath(); C.y[k].forEach((p, i) => q.lineTo(XX(C.x[i]), YY(p))); q.stroke(); q.setLineDash([]); C.y[k].forEach((p, i) => { q.beginPath(); q.arc(XX(C.x[i]), YY(p), 3 * dpr, 0, 7); q.fill(); }); }); }
$('lab2Go').addEventListener('click', () => { lab.busy = lab2G(); $('lab2Out').textContent = 'CPUが 試しています…'; });
function lab2Tick() { if (!lab.busy) return; const t = performance.now(); let d = 0; while (!d && performance.now() - t < 8) d = lab.busy.next().done; lab2(); if (d) { lab.busy = null; const C = lab.C, a = cross(C, 0, .8), b = cross(C, 0, .35), c = cross(C, 2, .5), e = cross(C, 0, .5); $('lab2Out').innerHTML = a && b ? `とべる限界は ${C.r.toFixed(1)}マス。はじめての人役の成功率が 80%から 35%に落ちるのは、穴の幅が <b>${a.toFixed(1)}〜${b.toFixed(1)}マス</b>の間です。限界の ${Math.round(a / C.r * 100)}〜${Math.round(b / C.r * 100)}% にあたります。${c && e ? `手助け（落ちた直後の ゆうよ・早押しの受け付け）がないと、半分の人がクリアできる幅は ${e.toFixed(1)}マスから ${c.toFixed(1)}マスに せまくなります。` : ''}` : 'この設定では、線がなだらかに落ちませんでした。数字を変えて、もう一度 試してみましょう。'; } }
$('lab2To').addEventListener('click', () => { const nr = (A, v) => A.reduce((b, x, i) => Math.abs(x - v) < Math.abs(A[b] - v) ? i : b, 0), j = nr(Core.JH, lab.h), G1 = nr(Core.G, lab.g), v = nr(Core.SP, lab.v), C = lab.C, e = (C && C.done && cross(C, 0, .5)) || Core.reach(lab.g, lab.h, lab.v) * .85, gp = clamp(Math.floor(Math.min(e, Core.reach(Core.G[G1], Core.JH[j], Core.SP[v]) - .3)), 1, 8), len = 5, n = Math.min(5, Math.floor((58 - 12) / (gp + len))), w = clamp(7 + n * (gp + len) + 2, 20, 60), gr = []; let x = 0; for (let i = 0; i <= n; i++) { const q = i ? len : 7; gr.push([x, i === n ? w - 1 : x + q - 1, 7]); x += q + gp; } setStage(Core.make({ w, s: [2, 6], e: [w - 3, 6], th: st.th, hs: st.hs, hc: st.hc, g: G1, j, v, n: [2, 9, 5], gr })); wipe = 0; edit(); view(); say(`幅${gp}マスの穴が ${n}つ。遊んでみよう`, 'good', 2.4); });

// ---------- そうさ ----------
const LR = $('pLR'), lrs = new Map(); const lrSet = () => { let l = 0, r = 0; for (const v of lrs.values()) v < 0 ? l = 1 : r = 1; keys.l = l; keys.r = r; LR.children[0].classList.toggle('on', !!l); LR.children[1].classList.toggle('on', !!r); };
const go = () => { if (mode === 'demo') { if (src && src.from) play(); else openSample(nextSample()); return true; } return false; };
LR.addEventListener('pointerdown', e => { e.preventDefault(); if (go()) return; try { LR.setPointerCapture(e.pointerId); } catch (_) { } const f = q => { const r = LR.getBoundingClientRect(); lrs.set(e.pointerId, q.clientX < r.left + r.width / 2 ? -1 : 1); lrSet(); }; f(e); }); LR.addEventListener('pointermove', e => { if (!lrs.has(e.pointerId)) return; const r = LR.getBoundingClientRect(); lrs.set(e.pointerId, e.clientX < r.left + r.width / 2 ? -1 : 1); lrSet(); }); for (const n of ['pointerup', 'pointercancel']) LR.addEventListener(n, e => { lrs.delete(e.pointerId); lrSet(); });
$('pJ').addEventListener('pointerdown', e => { e.preventDefault(); if (go()) return; try { $('pJ').setPointerCapture(e.pointerId); } catch (_) { } keys.j = 1; $('pJ').classList.add('on'); }); for (const n of ['pointerup', 'pointercancel']) $('pJ').addEventListener(n, () => { keys.j = 0; $('pJ').classList.remove('on'); });
addEventListener('keydown', e => { if (/INPUT|SELECT|TEXTAREA/.test(e.target.tagName) && e.target.type !== 'checkbox') return; const k = e.key; if (mode === 'play') { if (k === 'ArrowLeft' || k === 'a') keys.l = 1; else if (k === 'ArrowRight' || k === 'd') keys.r = 1; else if (k === ' ' || k === 'ArrowUp' || k === 'w' || k === 'z') { if (e.target.tagName === 'BUTTON' && !$('gtOver').hidden) return; keys.j = 1; } else return; e.preventDefault(); } else if (mode === 'edit' && vis && (k === 'ArrowLeft' || k === 'ArrowRight')) { cam = clamp(cam + (k === 'ArrowLeft' ? -2 : 2), 0, Math.max(0, st.w - CW / px)); e.preventDefault(); } else if (mode === 'edit' && k === 'z' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); $('eUndo').click(); } });
addEventListener('keyup', e => { const k = e.key; if (k === 'ArrowLeft' || k === 'a') keys.l = 0; if (k === 'ArrowRight' || k === 'd') keys.r = 0; if (k === ' ' || k === 'ArrowUp' || k === 'w' || k === 'z') keys.j = 0; }); addEventListener('blur', () => { keys.l = keys.r = keys.j = 0; });
$('mPlay').addEventListener('click', e => { e.currentTarget.blur(); play(); }); $('mEdit').addEventListener('click', edit); $('mChk').addEventListener('click', check); $('dPlay').addEventListener('click', e => { e.currentTarget.blur(); if (src && src.from) play(); else openSample(nextSample()); }); $('dEdit').addEventListener('click', () => { edit(); say('部品をえらんで、画面を なぞろう', 'good', 3); });
$('cAuto').addEventListener('change', () => { auto = $('cAuto').checked; LR.children[0].innerHTML = auto ? '<span>おす間<br>止まる</span>' : LR.dataset.l; LR.children[1].style.opacity = auto ? .35 : 1; LS.set('auto', auto); }); LR.dataset.l = LR.children[0].innerHTML; if (LS.get('auto', false) === true) { $('cAuto').checked = true; $('cAuto').dispatchEvent(new Event('change')); }
$('bSnd').addEventListener('click', () => Snd.toggle()); const ph = document.createComment('gt'); function full(v) { if (v === stage.classList.contains('full')) return; if (v) { stage.before(ph); document.body.append(stage); } else ph.replaceWith(stage); stage.classList.toggle('full', v); document.documentElement.classList.toggle('gt-lock', v); $('bFull').textContent = v ? 'もどす' : '大きく'; layout(); if (run && mode !== 'edit') camTo(true); if (!v) view(); } $('bFull').addEventListener('click', () => full(!stage.classList.contains('full')));
const shareText = () => lastR ? lastR + '。きみも作れるゲーム工作ページ' : 'ゲームを作って、友だちに送れるページで遊んだよ'; $('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(proofOk() ? url() : PAGE) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener')); $('copyBtn').addEventListener('click', async () => { $('copyBtn').textContent = await copy(shareText() + '\n' + (proofOk() ? url() : PAGE)) ? 'コピーしました' : 'コピーできませんでした'; setTimeout(() => $('copyBtn').textContent = '結果をコピー', 1600); });

// ---------- まわす ----------
let lt = 0, acc = 0, dms = 0, mapT = 0; new IntersectionObserver(e => { vis = e[0].isIntersecting; }, { threshold: .02 }).observe($('gtView'));
function frame(t) {
  requestAnimationFrame(frame); const dt = Math.min(.05, (t - lt) / 1000 || 0); lt = t; if (document.hidden) return; now += dt; acc += dt; let n = 0; while (acc >= 1 / 60 && n < 3) { acc -= 1 / 60; n++; if (vis && (mode === 'demo' || mode === 'play') && run && $('gtOver').hidden) { tick(); camTo(); } lab1Tick(); } if (acc > .05) acc = 0; lab2Tick();
  if (sayT > 0 && (sayT -= dt) <= 0) $('gtSay').className = 'gt-say'; if (!vis && !(mode === 'check' || mode === 'crowd')) return; const t0 = performance.now(); if (mode === 'check' || mode === 'crowd') checkTick(dt); if (arcT > 0) arcT -= dt; if (wipe < 1) wipe = Math.min(1, wipe + dt * 2.6);
  if (mode === 'edit' && pt && !pt.j) { const W = CW / px, q = pt.cx < 26 ? -1 : pt.cx > pt.w - 26 ? 1 : 0; if (q) { const c = clamp(cam + q * dt * 6, 0, Math.max(0, st.w - W)); if (c !== cam) { cam = c; paint(pt.e); } } }
  if (vis) draw(clamp(acc * 60, 0, 1), dt); dms = dms * .95 + (performance.now() - t0) * .05; Snd.bgm(st.th); if ((mapT += dt) > .06) { mapT = 0; drawMap(); tag(); $('cLoop').textContent = cnt.loop.toLocaleString() + '回'; }
}
let rz = 0; addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { const c = cam; layout(); cam = clamp(c, 0, Math.max(0, st.w - CW / px)); lab1(); lab2(); }, 120); });

st = Core.copy(SAMPLES[5].s); L = Core.compile(st); segs(); layout(); palUi(); heroUi(); if (!receive()) demo(); requestAnimationFrame(frame); lab1Ui(); worksUi(); sampleUi();
{ const q = [...$('gtSamples').children]; const io = new IntersectionObserver((e, o) => { for (const v of e) if (v.isIntersecting) { o.unobserve(v.target); const i = q.indexOf(v.target); setTimeout(() => thumb(v.target.firstChild, SAMPLES[i].s, [6, 6, 3, 5, 6, 7, 6, 5, 8, 26][i]), i * 40); } }, { rootMargin: '200px' }); q.forEach(b => io.observe(b)); }
{ const q = [0, 1, 2], f = () => { const t = q.shift(); if (t === undefined) return; const k = t + '|' + CHh; if (!bgs.has(k)) bgs.set(k, Art.backdrop(t, CHh)); setTimeout(f, 700); }; setTimeout(f, 1200); }   // ほかの世界の背景も、あいている時間に かいておく
window.__t = { Core, SAMPLES, Art, lab, keys, play, edit, check, openSample, setStage, demo, encode: () => Core.encode(st), url, proofOk, get st() { return st; }, get L() { return L; }, get run() { return run; }, get mode() { return mode; }, get marks() { return marks; }, get cam() { return cam; }, set cam(v) { cam = v; }, get CK() { return CK; }, get ms() { return +dms.toFixed(2); }, get px() { return px / dpr; }, get oy() { return oy / dpr; }, reach: (g, h, v) => Core.reach(g, h, v), get prog() { return prog; } };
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
    js = CORE + ART + GAME
    req = "".join(f"<q>{esc(q)}</q>" for q in REQS)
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
    <p class="gt-req"><b>💌 リクエストから生まれました</b>{req}</p>
    <p class="lead">{esc(LEAD)}</p>
  </div>
{BODY}
  <article class="article">
    <p class="gt-note">{esc(NOTE)}</p>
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

<script type="module">
{js}</script>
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
