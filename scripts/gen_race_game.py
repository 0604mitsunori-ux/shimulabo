# -*- coding: utf-8 -*-
"""ぬいばこレース（2026-12-22・リクエスト「みんなと対戦できるレースゲーム作って」）
   sims/race-game/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_race_game.py
   布・糸・ボタンでできた世界を走る、完全オリジナルの3Dレース（assets/three/three.module.js を使用）。
   CORE  = 走りの計算（グリップ・まさつ円・スリップストリーム・ぶつかり・CPU・あいことば・実験）。絵とは別で、node でも動く
   VIEW  = 3Dの世界（コース3つ・のりもの4台・人形・けしきを、ぜんぶコードで形にする）
   GAME  = 画面・そうさ（スマホの親指／キー）・音・対戦の流れ・実験の画面・テスト用 window.__t
   車の重さ・力・まさつ係数・スリップストリームの効き方・CPUの強さは、すべてこのページで決めた設定（めやす）。
   sims/drift-racing（上から見たドリフト）とは別のページ。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "race-game"
NAME = "みんなと対戦できるレースゲーム「ぬいばこレース」"
CAT = "あそぶ・実験"
REQ = "みんなと対戦できるレースゲーム作って"   # 原文にあった既存のゲーム名は出さない
TITLE = "みんなと対戦できるレースゲーム「ぬいばこレース」｜無料・ふたり対戦・友だちのゴーストと競走｜シミュラボ"
DESC = ("ブラウザですぐ遊べる無料の3Dレースゲーム。布と糸の世界を、ボタンのタイヤの車で走ります。CPU3段階、1台の画面でふたり対戦、"
        "自分の走りをリンクで友だちに送る「タイムのあいことば」対戦ができます。タイヤのグリップとスリップストリームは本物の式で計算。"
        "同じカーブを条件を変えて走りくらべる実験つき。スマホの親指だけで遊べます。")
OG_T = "みんなと対戦できる\nレースゲーム"
OG_D = "布と糸の世界を、ボタンのタイヤで走る3Dレース。自分の走りをリンクで送れば、友だちがあなたのゴーストと競走できます。"
H1 = "みんなと対戦できる<br>レースゲーム"
LEAD = "糸まきやアイロンの車で走る「ぬいばこレース」。あなたの走りは、リンクで友だちに送れます。"
NOTE = (f"「{REQ}」というリクエストにこたえて作りました。世界・コース・乗り物は、すべてこのページのオリジナルです。"
        "走りはグリップの式で計算しています。車の重さ・力・布のまさつ係数・CPUの強さは、このページで決めた設定（めやす）です。")
G = 9.8
LV = [dict(f=.78, sg=.03, day=.01, st=.015, ease=0), dict(f=.865, sg=.03, day=.075, st=.035, ease=.06), dict(f=.915, sg=.02, day=.02, st=.02, ease=0)]   # CPU：限界の何割で走るか・むら（設定）
# 絵なしの計算（window.__t.Core.profile）で出した、ボビン号の1周の理想タイム（秒）： まん中の線・外→内→外の線
LAPT = [("フェルトのはらっぱ", 574, 28.38, 24.15), ("デニムの谷", 779, 40.08, 35.13), ("サテンの夜", 704, 37.85, 31.63)]


def vlim(mu, r): return math.sqrt(mu * G * r)
def kmh(v): return round(v * 3.6)
def line_r(r, w):   # 90度のカーブを、はば w をぜんぶ使って外→内→外と回るときの半径
    c = math.sqrt(.5); return r + w / 2 * (1 + c) / (1 - c)
R0, W0 = 20, 7
RO = line_r(R0, W0)


def line_svg():
    return """<figure style="margin:14px 0"><svg viewBox="0 0 360 214" role="img" aria-label="同じカーブを、まん中のまま曲がる線と、外から内、外へと走る線をくらべた図。外→内→外の線のほうが、曲がり方がゆるい" style="width:100%;max-width:560px;height:auto;display:block;margin:0 auto;border-radius:12px;background:#7f9f5c">
<path d="M-10 62 H150 A100 100 0 0 1 250 162 V230" fill="none" stroke="rgba(30,20,10,.3)" stroke-width="66" transform="translate(3 6)"/><path d="M-10 62 H150 A100 100 0 0 1 250 162 V230" fill="none" stroke="#c4442b" stroke-width="66"/><path d="M-10 62 H150 A100 100 0 0 1 250 162 V230" fill="none" stroke="#efe2c6" stroke-width="58"/>
<path d="M-10 62 H150 A100 100 0 0 1 250 162 V230" fill="none" stroke="#1b4a63" stroke-width="3" stroke-dasharray="7 6"/><path d="M-10 41 H92 A179 179 0 0 1 271 220 V230" fill="none" stroke="#c4442b" stroke-width="4"/>
<circle cx="44" cy="41" r="10" fill="#c4442b"/><circle cx="219" cy="93" r="10" fill="#c4442b"/><circle cx="270" cy="196" r="10" fill="#c4442b"/><g fill="#fff" font-size="11.5" font-weight="800" text-anchor="middle"><text x="44" y="45">外</text><text x="219" y="97">内</text><text x="270" y="200">外</text></g>
<g font-size="12.5" font-weight="800" fill="#fff"><text x="20" y="150">赤：外→内→外</text><text x="20" y="168">（大きな円＝速い）</text><text x="20" y="190">青：まん中のまま</text><text x="20" y="207">（小さな円＝おそい）</text></g></svg>
<figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">図1：外→内→外と走ると、同じカーブでも、大きな円で曲がれます。</figcaption></figure>"""


def lap_table():
    b = "".join(f"<tr><td>{n}</td><td>およそ {l} m</td><td>{a:.2f} 秒</td><td>{c:.2f} 秒</td><td>{(1 - c / a) * 100:.0f}%</td></tr>" for n, l, a, c in LAPT)
    return f'<div class="tbl-scroll"><table><thead><tr><th>コース</th><th>1周の長さ</th><th>まん中の線</th><th>外→内→外の線</th><th>ちぢんだ割合</th></tr></thead><tbody>{b}</tbody></table></div>'


def r_table():
    b = "".join(f"<tr><td>{n}</td><td>{mu:.2f}</td><td>{kmh(vlim(mu, R0))} km/時</td><td>{kmh(vlim(mu, RO))} km/時</td></tr>" for n, mu in (("フェルト", 1.15), ("ベルベット", 1.10), ("デニム", 1.00), ("サテン", .75)))
    return f'<div class="tbl-scroll"><table><thead><tr><th>布</th><th>まさつ係数 μ（設定）</th><th>半径 {R0} m（まん中）</th><th>半径 {RO:.1f} m（外→内→外）</th></tr></thead><tbody>{b}</tbody></table></div>'


def const_table():
    rows = [("重力の大きさ g", "9.8 m/s²", "ふつうに使われる値"),
            ("布のまさつ係数 μ", "フェルト 1.15・デニム 1.00・ベルベット 1.10・サテン 0.75", "設定（めやす）"),
            ("コースの外", "グリップが 0.6 倍。さらに、進みにくくなる", "設定（めやす）"),
            ("車の重さ", "ボビン号 200 kg・ゆびぬき号 165 kg・はりやま号 220 kg・アイロン号 270 kg", "設定（めやす）"),
            ("エンジンの力", "ボビン号 15,000 W（ほかの車は 13,200〜21,000 W）", "設定（めやす）"),
            ("空気のていこう", "速さ × 速さ × 0.55 N（車ごとに 0.54〜0.57）", "設定（めやす）"),
            ("スリップストリーム", "まうしろで最大 45% へる。18 m はなれると なくなる", "設定（めやす）"),
            ("ブレーキ", "いちばん強くて 8.5 m/s²（グリップの 95% まで）", "設定（めやす）"),
            ("CPUの強さ", f"限界の {LV[0]['f']*100:.0f}%・{LV[1]['f']*100:.0f}%・{LV[2]['f']*100:.0f}% を中心に走る車が先頭（コースや車により調整し、レースごとに「調子」も変わる。あとの2台は、少しずつおそい）。「ふつう」だけ、あなたより8 m以上前にいるCPUは、少し（最大 6%）待つ", "設定（めやす）"),
            ("レースの長さ", "2周", "設定（めやす）")]
    return '<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>' + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table></div>"


FAQ = [
    ("友だちと対戦するには、どうすればいいですか？",
     "1回走り終わると、「この走りを 友だちに送る」というボタンが出ます。おすと、あなたの走りが入ったリンクができます。友だちがそのリンクを開くと、あなたのゴースト（半とうめいの車）と競走できます。会員登録も、アプリもいりません。"),
    ("同じ画面で、ふたりで遊べますか？",
     "はい。「ふたりで」をえらぶと、画面が2つに分かれます。スマホでは、テーブルに置いて向かい合わせで遊べます（同じ向きにも変えられます）。パソコンでは左右に分かれ、1人目は矢印キー、2人目は A・D キーで動かします。"),
    ("リンクには、何が入っていますか？",
     "コース・乗り物・そうさの種類・タイムと、0.5秒ごとの車の位置だけです。名前や場所は入りません。走りはリンクの「#」よりうしろに文字として入っていて、このゲームが走りの記録をサーバーに送ることはありません。"),
    ("どうしたら速く走れますか？",
     "カーブの前で外がわにより、まん中で内がわへ、出口でまた外がわへ走ります。円が大きくなるので、同じグリップでも速く曲がれます。画面の「グリップ」の輪が赤くなったら、タイヤの限界をこえています。ハンドルを少しもどしましょう。"),
    ("スリップストリームは、本当にあるのですか？",
     "はい。前を走る車のうしろでは、空気のていこうがへります。アメリカの国立研究所の試験でも、2台で走ったトラックの、うしろの車の燃料が最大 9.7% へった、と報告されています。ただし、公道で前の車に近づくのは、とてもきけんです。ゲームの中だけにしましょう。"),
    ("重い車は、曲がりにくいのですか？",
     "かんたんな計算では、曲がれる限界の速さは、重さで変わりません。重いと外へふくらもうとする力も、地面をおす力も、同じ割合で大きくなるからです。ただし、重い車はスピードを上げるのに時間がかかります。下の実験で、たしかめられます。"),
    ("CPUは、ずるをしていませんか？",
     "していません。CPUの車も、あなたの車と同じ式・同じ性能で走っています。ちがうのは「限界の何割で走るか」だけです。うしろにいるCPUが、急に速くなることもありません。"),
]
REL = [("drift-racing", "🏎️", "レーシングカー ドリフト シミュレーター"), ("kuruma-tomarenai", "🚗", "「車は急に止まれない」停止距離シミュレーター"),
       ("masatsu-zero", "🧊", "もしも摩擦がなかったら？"), ("coaster-energy", "🎢", "ジェットコースターとエネルギー"),
       ("minna-de-game", "🎲", "みんなでゲーム 1つの画面で2〜8人"), ("onigokko-game", "🏃", "おにごっこゲーム")]
QUIZ = [
    ("問1　カーブの半径が4倍になると、曲がれる限界の速さは何倍？", "<b>2倍</b>。v＝√(μgr) なので、r が4倍なら、√4＝2倍です。"),
    ("問2　外→内→外と走ると速いのは、どうして？", "<b>曲がる円が大きくなるから</b>。グリップは同じでも、r が大きいほど、速く曲がれます。"),
    ("問3　車の重さを2倍にすると、曲がれる限界の速さは？", "<b>変わらない</b>（かんたんな計算の場合）。重さは、式の両がわにあって、消えます。"),
    ("問4　スリップストリームが、まっすぐな道でよく効くのは、どうして？", "<b>空気のていこうは、速さ×速さで大きくなるから</b>。速いときほど、へる分も大きくなります。"),
]
ARTICLE = f"""
<h2>答え：速く走るコツは「グリップを使い切って、こえない」こと</h2>
<p>タイヤが地面をつかむ力を、グリップといいます。カーブで曲がれる速さは、グリップの大きさと、カーブの半径で決まります。</p>
<p style="text-align:center;font-weight:800;font-size:1.1em">曲がれる限界の速さ　v ＝ √( μ × g × r )</p>
<p>μ（ミュー）は地面とタイヤのまさつ係数、g は重力の大きさ（9.8 m/s²）、r は曲がる円の半径です。これより速いと、タイヤの力が足りません。車は、もっと大きな円でしか曲がれず、外へふくらみます。</p>

<h2>あそび方</h2>
<h3>① CPUと4台で</h3>
<ol><li>コースと強さをえらんで「スタート」をおします。いちばんうしろからのスタートです。</li><li>スマホは、ハンドルのボタンを親指で左右におします。遠くまでおすほど、大きく曲がります。パソコンは、矢印キーです。</li><li>道に青い糸が見えたらそのまま、オレンジの糸ならスピードを落とす合図です。</li><li>2周して1位になると、ボタンが1こ、ぬいつけられます。3コース×3段階で9こあります。</li></ol>
<h3>② 1台の画面でふたり</h3>
<p>「ふたりで」をえらぶと、画面が2つに分かれます。スマホは、間に置いて向かい合わせで遊べます。CPUの車も2台、いっしょに走ります。</p>
<h3>③ 友だちと「タイムのあいことば」対戦</h3>
<ol><li>1回走ります。</li><li>「この走りを 友だちに送る」をおして、リンクを送ります。</li><li>友だちがリンクを開くと、あなたのゴーストが、同じコースを同じ走り方で走ります。</li><li>友だちが勝ったら、こんどは友だちのリンクが送り返されてきます。</li></ol>
<p>あいことばには、0.5秒ごとの車の位置を、1回分2文字にちぢめて入れています。だから、1レース分の走りが、ふつうのリンクにおさまります。</p>

<h2>外→内→外が速いわけ</h2>
{line_svg()}
<p>半径 {R0} m・90度のカーブで、はば {W0} m を使えるとします。まん中のまま走ると、円の半径は {R0} m です。外→内→外と走ると、半径 {RO:.1f} m の円になります。曲がれる限界の速さは、√({RO:.1f}÷{R0})＝{math.sqrt(RO / R0):.2f}倍です。</p>
{r_table()}
<p>コース全体ではどうでしょう。ボビン号が、限界ちょうどの速さで1周した場合を計算すると、次のようになりました。</p>
{lap_table()}
<p>この「外→内→外の線」は、曲がりぐあいの合計がいちばん小さくなるように、コンピューターで少しずつ直して見つけた線です。自動運転のレースカーの研究でも、曲がりぐあいを小さくする線と、時間をいちばん短くする線の、両方が調べられています。時間がいちばん短い線は、ブレーキやアクセルのことも考えるので、少しちがう形になります。</p>

<h2>まさつ円：止まる・進む・曲がるは、1つのグリップを分け合う</h2>
<p>タイヤのグリップには、決まった大きさがあります。ブレーキに使った分だけ、曲がる力がへります。だから、カーブの中で強くブレーキをかけると、外へふくらみます。ブレーキは、カーブに入る前のまっすぐな所で終わらせるのが、きほんです。</p>
<p>ゲームの「グリップ」の輪は、進む・止まる・曲がる力を合わせて、グリップの何割を使っているかを表します。1.0 をこえると赤になり、タイヤがすべって、わたぼこりが出ます。</p>

<h2>スリップストリーム：前の車のうしろは、空気がうすい？</h2>
<p>空気の「こさ」が変わるのではありません。前の車が空気をおしのけて走るので、すぐうしろでは、空気が車についてくるように動いています。うしろの車に当たる風が弱くなって、ていこうがへります。</p>
<p>空気のていこうは、速さ×速さに比例します。速さが2倍なら、4倍です。だからスリップストリームは、まっすぐで速いときほど、よく効きます。ゲームでは、前の車のうしろに点線の帯が出ます。帯に入って速さをため、横に出てぬきましょう。</p>
<p>アメリカの国立再生可能エネルギー研究所（NREL）が、2台のトラックを近づけて走らせた試験では、うしろのトラックの燃料が最大 9.7%、前のトラックも最大 5.3% へったと報告されています。</p>
<p><b>公道では、ぜったいにまねをしないでください。</b>前の車に近づきすぎると、止まりきれずに、ぶつかります。</p>

<h2>重い車と軽い車</h2>
<p>重い車は、外へふくらもうとする力が大きくなります。でも、地面をおす力も同じだけ大きくなって、グリップもふえます。計算では、重さが打ち消し合って、限界の速さは変わりません。上の実験で重さだけを変えると、道すじがぴったり重なります。変わるのは、出口でスピードを上げるときの時間です。</p>
<p>ぶつかったときは、ちがいます。重い車は動きにくく、軽い車のほうが大きくはじかれます。ゲームでは、運動量の式で計算しています。</p>

<h2>使った数字</h2>
{const_table()}
<p>本物の数字も見てみましょう。大学の物理の教科書では、ゴムとかわいたコンクリートの静止まさつ係数は 1.0、ぬれたコンクリートでは 0.5〜0.7 です。雨の日にカーブで外へふくらみやすいのは、このためです。</p>

<h2>たしかめクイズ</h2>
<div class="rg-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>かんたんにしていること（めやす）</h2>
<ul>
<li>車を1つの点として計算しています。4つのタイヤのちがいや、前後の重さのうつりは、入れていません。</li>
<li>本物のタイヤは、重くなるほど、重さのわりにグリップがふえにくくなります。このページでは、比例するとしています。</li>
<li>車の大きさは、本物の小型車くらい（長さ およそ3 m）として計算し、見た目だけを、ぬいばこの世界にしています。</li>
<li>布のまさつ係数は、ゲーム用の設定です。本物の布を測った数字ではありません。</li>
<li>スリップストリームの帯の形と効き方は、かんたんな式にしています。</li>
<li>「左右だけ」と「左右＋ブレーキ」では、道なりに曲がるのを少し手伝っています（道なりアシスト）。</li>
<li>ゴーストの位置は、リンクを短くするために、少し丸めています。タイムは、1000分の1秒まで、そのまま入っています。</li>
</ul>

<h2>まとめ</h2>
<p>レースは、アクセルをふみ続けた人が勝つゲームではありません。グリップを使い切って、こえないこと。円を大きくして曲がること。前の車のうしろで、力をためること。この3つが、そのまま順位になります。まず「やさしい」で1位になって、その走りを友だちに送ってみましょう。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "OpenStax “University Physics Volume 1” 6.3 Centripetal Force " + a("https://openstax.org/books/university-physics-volume-1/pages/6-3-centripetal-force") + " （平らなカーブを曲がる車の例題。まさつの力で曲がること、質量が式から消えること）",
    "OpenStax “University Physics Volume 1” 6.2 Friction " + a("https://openstax.org/books/university-physics-volume-1/pages/6-2-friction") + " （表6.1：ゴムとかわいたコンクリートの静止まさつ係数 1.0・動まさつ係数 0.7、ぬれたコンクリートは 0.5〜0.7・0.3〜0.5）",
    "OpenStax “University Physics Volume 1” 6.4 Drag Force and Terminal Speed " + a("https://openstax.org/books/university-physics-volume-1/pages/6-4-drag-force-and-terminal-speed") + " （車などの空気のていこうは、速さの2乗に比例する）",
    "米国 国立再生可能エネルギー研究所（NREL）“Truck Platooning Testing”（2015年） " + a("https://www.osti.gov/biblio/1215230") + " （近づいて走る2台のトラックの試験。燃料の節約は、前の車で最大 5.3%、うしろの車で最大 9.7%）",
    "Betz ほか “Autonomous Vehicles on the Edge: A Survey on Autonomous Vehicle Racing”（2022年） " + a("https://arxiv.org/abs/2202.07008") + " （曲がりぐあいを最小にする線と、時間を最小にする線の研究のまとめ）",
    "車の重さ・力・布のまさつ係数・スリップストリームの効き方・CPUの強さ・コースの形は、このページで決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.rg-h{margin:22px 0 9px;padding:0;border:0;font-size:16.5px;letter-spacing:.02em;color:var(--ink);display:block}
.rg-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fbf0e4;border:1.5px dashed #c4442b;border-radius:8px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.rg-req b{color:#9d3320;font-size:12.5px;white-space:nowrap}.rg-req q{quotes:"「" "」";font-weight:800;font-size:15px;overflow-wrap:anywhere}
.sim-head{margin-bottom:12px}.sim-head .cat{display:none}.sim-head h1{margin:4px 0 10px;padding-bottom:10px}.sim-head .rg-req{margin:10px 0}
.rg-stage{position:relative;display:flex;flex-direction:column;border-radius:14px;overflow:hidden;background:#6b4028;box-shadow:0 0 0 1px #4d2d1a,0 12px 30px rgba(60,30,10,.25);-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
.rg-view{position:relative;height:560px;overflow:hidden;background:#eed9b6;flex:1 1 auto;min-height:0}
#rgCv{position:absolute;inset:0;width:100%;height:100%;display:block;touch-action:pan-y}
.rg-load{position:absolute;inset:0;display:grid;place-items:center;margin:0;font-weight:800;color:#6b4028;padding:20px;text-align:center}
.rg-stage.full{position:fixed;inset:0;z-index:9000;border-radius:0;height:100vh;height:100dvh}.rg-stage.full .rg-view{height:auto}.rg-stage.full #rgCv{touch-action:none}
html.rg-lock,html.rg-lock body{overflow:hidden;overscroll-behavior:none}
.rg-hud{position:absolute;color:#fff;pointer-events:none;font-weight:800;text-shadow:0 1px 3px rgba(40,20,10,.75);line-height:1.2;font-variant-numeric:tabular-nums}
.rg-hud.flip{transform:rotate(180deg)}
.hd-tape{position:absolute;left:10px;right:10px;top:10px;height:17px;background:#ffd84a repeating-linear-gradient(90deg,#3a2a10 0 1.5px,transparent 1.5px 2.5%) 0 0/100% 7px no-repeat;border-radius:3px;box-shadow:0 2px 5px rgba(40,20,10,.4)}
.hd-tape i{position:absolute;top:2px;width:18px;height:18px;margin-left:-9px;border-radius:50%;border:2px solid #fff;box-shadow:0 1px 3px rgba(0,0,0,.5);background-image:radial-gradient(circle at 35% 40%,rgba(0,0,0,.55) 0 1.6px,transparent 2px),radial-gradient(circle at 65% 40%,rgba(0,0,0,.55) 0 1.6px,transparent 2px),radial-gradient(circle at 35% 66%,rgba(0,0,0,.55) 0 1.6px,transparent 2px),radial-gradient(circle at 65% 66%,rgba(0,0,0,.55) 0 1.6px,transparent 2px)}
.hd-tape i.me{width:24px;height:24px;margin-left:-12px;top:-2px;z-index:2;border-color:#14181d}
.hd-rank{position:absolute;left:12px;top:36px;font-size:16px}.hd-rank b{font-size:42px;letter-spacing:-.02em;margin-right:1px}
.hd-time{position:absolute;right:12px;top:42px;text-align:right;font-size:20px}.hd-time small{display:block;font-size:12.5px;opacity:.95}
.hd-chip{position:absolute;left:50%;top:27%;transform:translate(-50%,0) scale(.7);opacity:0;background:#fffaf0;color:#14181d;border-radius:6px;padding:7px 14px;font-size:15px;white-space:nowrap;text-shadow:none;outline:1.5px dashed #c4442b;outline-offset:-5px;transition:opacity .15s,transform .2s cubic-bezier(.2,1.8,.5,1)}
.hd-chip.on{opacity:1;transform:translate(-50%,0) scale(1)}.hd-chip.good{background:#ffe07a}.hd-chip.bad{background:#dfe5ea}
.hd-g{position:absolute;right:10px;bottom:10px;width:104px;height:78px}.hd-v{position:absolute;right:10px;bottom:12px;width:104px;text-align:center;font-size:24px}.hd-v small{font-size:11px;display:block}
.hd-dr{position:absolute;left:10px;bottom:14px;font-size:13px;background:rgba(20,60,90,.86);border-radius:6px;padding:6px 10px;opacity:0;transition:opacity .15s;text-shadow:none}.hd-dr.on{opacity:1}.hd-dr b{font-size:18px}
.rg-count{position:absolute;inset:0;padding-top:min(34%,150px);display:flex;align-items:flex-start;justify-content:center;gap:16px;pointer-events:none}.rg-count[hidden]{display:none}
.rg-stage.two .rg-count{padding-top:0;align-items:center}
.rg-count i{width:58px;height:58px;border-radius:50%;background:radial-gradient(circle at 38% 32%,#8d929a,#565b63 60%,#3b3f46);box-shadow:inset 0 0 0 6px rgba(255,255,255,.16),0 5px 12px rgba(0,0,0,.4);transition:transform .12s}
.rg-count i.on{background:radial-gradient(circle at 38% 30%,#fff,#ffd05a 45%,#d9862a);transform:scale(1.12)}.rg-count.go i{display:none}.rg-count b{display:none;font-size:52px;color:#fff;text-shadow:0 3px 0 #9d3320,0 6px 18px rgba(60,20,10,.6);letter-spacing:.04em}.rg-count.go b{display:block}
.rg-menu{position:absolute;left:0;right:0;bottom:0;padding:70px 14px 16px;background:linear-gradient(transparent,rgba(50,26,14,.86) 45%);color:#fff;text-align:center}
.rg-title{margin:0 0 10px;line-height:1.4}.rg-title b{display:block;font-size:23px;font-family:var(--serif);letter-spacing:.03em}.rg-title span{font-size:12.5px;font-weight:700;opacity:.95}
.rg-quick{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px;max-width:520px;margin:0 auto 10px}.rg-quick button{font:inherit;font-weight:800;font-size:14.5px;line-height:1.3;color:#fff;background:rgba(255,255,255,.14);border:1.5px solid rgba(255,255,255,.45);border-radius:8px;min-height:52px;padding:6px 2px;cursor:pointer}.rg-quick small{display:block;font-size:11px;font-weight:700;opacity:.9}.rg-quick .on{background:#fffaf0;color:#6b2a18;border-color:#fffaf0}
.rg-go{display:block;width:100%;max-width:520px;margin:0 auto;border:0;border-radius:10px;font:inherit;font-weight:800;font-size:24px;letter-spacing:.12em;color:#fff;background:#c4442b;min-height:64px;cursor:pointer;box-shadow:0 5px 0 #7e2616;outline:2px dashed rgba(255,255,255,.75);outline-offset:-8px}.rg-go:active{transform:translateY(4px);box-shadow:0 1px 0 #7e2616}
.rg-tools{position:absolute;right:8px;top:96px;display:flex;flex-direction:column;gap:6px;align-items:flex-end}.rg-tools button{border:0;border-radius:7px;background:rgba(50,26,14,.6);color:#fff;font:inherit;font-weight:800;font-size:12px;min-height:36px;padding:6px 10px;cursor:pointer}.rg-stage.menu .rg-tools{top:10px;flex-direction:row}.rg-stage.two .rg-tools{top:50%;transform:translate(50%,-50%);right:50%;flex-direction:row}.rg-stage.two .rg-tools button{min-height:32px;padding:4px 14px;background:#6b4028}.rg-stage.two .hd-tape{top:24px}.rg-stage.two .hd-rank{top:44px;font-size:14px}.rg-stage.two .hd-rank b{font-size:32px}.rg-stage.two .hd-time{top:48px;font-size:17px}
@media (min-width:768px){.rg-stage.two .rg-tools{top:auto;bottom:4px;transform:translateX(50%)}}
.rg-over{position:absolute;inset:0;z-index:5;background:rgba(50,26,14,.55);display:flex;align-items:center;justify-content:center;padding:12px;overflow:hidden auto}.rg-over[hidden]{display:none}
.rg-card{background:#fffaf0;color:var(--ink);border-radius:12px;padding:18px 16px 16px;width:100%;max-width:430px;margin:auto;outline:1.5px dashed #c4442b;outline-offset:-7px;box-shadow:0 14px 40px rgba(0,0,0,.4);text-align:center;animation:rgIn .35s cubic-bezier(.2,1.5,.4,1)}@keyframes rgIn{from{transform:translateY(30px) scale(.94);opacity:0}}
.rg-card h3{margin:0;font-size:15px;color:var(--ink-2)}.rg-card .big{font-size:46px;font-weight:800;line-height:1.15;color:#c4442b;font-family:var(--serif)}.rg-card .t{font-size:25px;font-weight:800;font-variant-numeric:tabular-nums}.rg-card .t small{display:block;font-size:12.5px;color:var(--ink-2);font-weight:700}
.rg-card ul{list-style:none;margin:10px 0;padding:0;text-align:left;font-size:13px;line-height:1.55}.rg-card li{display:flex;justify-content:space-between;gap:10px;border-bottom:1px solid var(--line);padding:4px 2px}.rg-card li b{font-variant-numeric:tabular-nums;white-space:nowrap}
.rg-card .tip{font-size:13px;line-height:1.6;background:#f3e9d6;border-radius:8px;padding:8px 11px;margin:0 0 11px;text-align:left}.rg-card .btn{min-height:48px;margin:0 0 7px;width:100%;padding:11px}.rg-card .two{display:grid;grid-template-columns:1fr 1fr;gap:7px}.rg-card .new{display:inline-block;background:#ffe07a;border-radius:5px;padding:2px 10px;font-size:13px;font-weight:800;margin-top:3px}
.rg-fall{position:absolute;top:-40px;border-radius:50%;pointer-events:none;box-shadow:inset 0 0 0 3px rgba(0,0,0,.13),0 2px 4px rgba(0,0,0,.3);background-image:radial-gradient(circle at 37% 37%,rgba(0,0,0,.55) 0 9%,transparent 11%),radial-gradient(circle at 63% 37%,rgba(0,0,0,.55) 0 9%,transparent 11%),radial-gradient(circle at 37% 63%,rgba(0,0,0,.55) 0 9%,transparent 11%),radial-gradient(circle at 63% 63%,rgba(0,0,0,.55) 0 9%,transparent 11%);animation:rgFall 2s cubic-bezier(.4,.1,.9,.8) both}@keyframes rgFall{to{transform:translateY(110vh) rotate(540deg)}}
.rg-pad-row{display:flex;gap:10px;padding:10px 12px 14px;background:#7a4a2e;background-image:repeating-linear-gradient(90deg,rgba(0,0,0,.07) 0 2px,transparent 2px 9px);touch-action:none;flex:0 0 auto}.rg-pad-row[hidden]{display:none}.rg-pad-row.p0{padding-bottom:calc(16px + env(safe-area-inset-bottom))}.rg-pad-row.p1.flip{transform:rotate(180deg)}
.rg-pad{position:relative;flex:1 1 auto;height:104px;border-radius:14px;background:#f3e6cb;outline:2px dashed #c4442b;outline-offset:-7px;box-shadow:inset 0 3px 8px rgba(80,40,10,.35);touch-action:none;overflow:hidden}.rg-stage.two .rg-pad{height:74px}
.rg-pad::before,.rg-pad::after{content:"";position:absolute;top:50%;width:0;height:0;border:17px solid transparent;margin-top:-17px}.rg-pad::before{left:4px;border-right-color:#c4442b}.rg-pad::after{right:4px;border-left-color:#c4442b}
.rg-pad i{position:absolute;left:50%;top:50%;width:62px;height:62px;margin:-31px;border-radius:50%;background:radial-gradient(circle at 36% 38%,#4a2115 0 4px,transparent 5px),radial-gradient(circle at 64% 38%,#4a2115 0 4px,transparent 5px),radial-gradient(circle at 36% 64%,#4a2115 0 4px,transparent 5px),radial-gradient(circle at 64% 64%,#4a2115 0 4px,transparent 5px),radial-gradient(circle at 40% 30%,#f08c6e,#c4442b 70%);box-shadow:inset 0 0 0 6px rgba(0,0,0,.12),0 5px 9px rgba(80,30,10,.45);pointer-events:none}
.rg-pb{flex:0 0 84px;border:0;border-radius:14px;font:inherit;font-weight:800;font-size:14px;color:#fff;background:#2c6b86;box-shadow:0 5px 0 #174256;touch-action:none;padding:4px}.rg-pb.th{background:#4f7f4b;box-shadow:0 5px 0 #2e5230}.rg-pb.on{transform:translateY(4px);box-shadow:0 1px 0 #174256}
.rg-hint{font-size:13px;color:var(--ink-2);margin:8px 0;line-height:1.7}.rg-hint kbd{border:1px solid var(--line);border-bottom-width:2px;border-radius:4px;padding:0 6px;background:#fff;font:inherit;font-size:12px;font-weight:700;color:var(--ink)}
.rg-courses{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}.rg-courses button{position:relative;display:grid;gap:3px;text-align:left;border:1.5px solid var(--line);border-radius:10px;background:#fff;padding:9px;font:inherit;cursor:pointer;min-width:0;color:var(--ink)}.rg-courses svg{width:100%;height:auto;border-radius:6px;display:block}.rg-courses b{font-size:14px;line-height:1.4}.rg-courses small{font-size:11.5px;color:var(--ink-2);line-height:1.5}.rg-courses .on,.rg-cars .on{border-color:#c4442b;box-shadow:0 0 0 1.5px #c4442b}.rg-bts{display:flex;gap:4px}.rg-bts i{width:20px;height:20px;border-radius:50%;border:1.5px dashed #b9b2a2}.rg-bts i.on{border:0;box-shadow:inset 0 0 0 3px rgba(0,0,0,.13),0 1px 2px rgba(0,0,0,.3)}
.rg-seg{display:flex;gap:6px}.rg-seg button{flex:1 1 0;min-width:0;border:1.5px solid var(--line);background:#fff;border-radius:8px;padding:9px 4px;min-height:46px;font:inherit;font-weight:800;font-size:13px;line-height:1.35;cursor:pointer;color:var(--ink)}.rg-seg .on{background:#c4442b;border-color:#c4442b;color:#fff}
.rg-set{display:grid;grid-template-columns:1fr 1fr;gap:0 22px}
.rg-cars{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:9px}.rg-cars button{display:grid;gap:2px;border:1.5px solid var(--line);border-radius:10px;background:#fff;padding:8px 9px 10px;font:inherit;text-align:left;cursor:pointer;min-width:0;color:var(--ink);align-content:start}.rg-cars img{width:100%;aspect-ratio:3/2;object-fit:cover;border-radius:6px;background:#f3e6cb}.rg-cars b{font-size:13.5px}.rg-cars small{font-size:11.5px;line-height:1.45;color:var(--ink-2)}.rg-cars span{display:grid;grid-template-columns:5.2em 1fr;font-size:11px;align-items:center;color:var(--ink-2)}.rg-cars u{height:6px;background:#eee6d6;border-radius:3px;overflow:hidden;display:block}.rg-cars u::before{content:"";display:block;height:100%;width:var(--w);background:#2c6b86}
.rg-chk{display:grid;gap:4px;margin:12px 0 0;font-size:13px;font-weight:700}.rg-chk label{display:flex;gap:8px;align-items:center;min-height:34px}.rg-chk input{width:20px;height:20px;accent-color:#c4442b;flex:0 0 auto}
.rg-friend{background:#fbf5e8;border:1.5px dashed #c9a876;border-radius:12px;padding:14px}.rg-friend>p{margin:0 0 10px;font-size:14px;line-height:1.75}.rg-fr{margin-top:12px}.rg-fr label{display:block;font-weight:800;font-size:13.5px}.rg-fr label small{display:block;color:var(--ink-2);font-weight:700}.rg-friend textarea{width:100%;border:1.5px solid var(--line);border-radius:8px;background:#fff;padding:9px;font:12.5px/1.5 ui-monospace,Consolas,monospace;resize:vertical;word-break:break-all;margin-top:5px}
.rg-row{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}.rg-row .btn{width:auto;flex:1 1 130px;min-height:48px;padding:10px 12px;font-size:14px}.rg-row .btn:disabled{opacity:.45;cursor:default}
#labCv{display:block;width:100%;aspect-ratio:16/10;border-radius:12px;margin-bottom:10px;background:#7f9f5c}
.rg-sl{display:grid;grid-template-columns:repeat(3,1fr);gap:4px 18px;margin-top:12px}.rg-sl label{display:flex;justify-content:space-between;gap:8px;font-size:13px;font-weight:800}.rg-sl label b{color:#9d3320;white-space:nowrap}.rg-sl input{width:100%;height:34px;accent-color:#c4442b}
.rg-note{font-size:13.5px;background:#f3e9d6;border-radius:8px;padding:9px 12px;margin:8px 0;line-height:1.75}.rg-tbl{overflow-x:auto}.rg-tbl table{width:100%;min-width:440px;border-collapse:collapse;font-size:12.5px}.rg-tbl th,.rg-tbl td{border-bottom:1px solid var(--line);padding:7px 6px;text-align:left}.rg-tbl th{font-size:12px;color:var(--ink-2)}.rg-tbl td i{display:inline-block;width:22px;height:5px;border-radius:3px;vertical-align:middle}
.article .seo-refs li{overflow-wrap:anywhere}.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}.article h3{font-size:16px;margin:18px 0 6px}
.rg-quiz details{border:1px solid var(--line);border-radius:8px;padding:10px 14px;margin:8px 0;background:#fff}.rg-quiz summary{cursor:pointer;font-weight:700}.rg-quiz p{margin:8px 0 2px}
@media (min-width:768px){.sim-head h1 br{display:none}.rg-view{height:460px}.rg-card{max-width:640px;padding:14px 20px 12px;display:grid;grid-template-columns:1fr 1fr;column-gap:12px;justify-items:center}.rg-card>*{grid-column:1/-1}.rg-card .big{font-size:38px}.rg-card .t{font-size:22px}.rg-card ul{width:100%;display:grid;grid-template-columns:1fr 1fr;column-gap:22px;margin:8px 0}.rg-card .tip{width:100%}.rg-card>[data-a=re]{grid-column:1}.rg-card>[data-a=send]{grid-column:2}.rg-card .two{width:100%}.rg-card .btn{min-height:44px;padding:9px}}
[hidden]{display:none!important}
.rg-stage.side .hd-g{bottom:46px}.rg-stage.two .hd-rank{top:50px}.rg-stage.side .hd-v{bottom:48px}.rg-stage.side .hd-dr{bottom:50px}.hd-rank em{display:block;font-style:normal;font-size:12px;opacity:.95}#resultPanel{animation:none;transform:none;filter:none;backdrop-filter:none;opacity:1;contain:none;will-change:auto}
@media (max-width:760px){.rg-view{height:min(440px,60vh)}.rg-set{grid-template-columns:1fr}.rg-cars{grid-template-columns:1fr 1fr}.rg-sl{grid-template-columns:1fr}#labCv{aspect-ratio:1/1}.rg-courses{gap:7px}.rg-courses button{padding:6px}.rg-courses b{font-size:12.5px}.rg-courses small{font-size:11px}}
@media (max-width:760px){.wrap .panel#resultPanel{padding-left:12px;padding-right:12px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div id="rgStage" class="rg-stage">
      <div class="rg-pad-row p1" id="ctl1" hidden></div>
      <div class="rg-view" id="rgView">
        <canvas id="rgCv" aria-label="ぬのと糸でできた世界を、ボタンのタイヤの小さな車が走る3Dレース"></canvas>
        <p class="rg-load" id="rgLoad">ぬいばこを あけています…</p>
        <div class="rg-hud" id="hud0" hidden></div><div class="rg-hud" id="hud1" hidden></div>
        <div class="rg-count" id="rgCount" hidden aria-live="assertive"><i></i><i></i><i></i><b></b></div>
        <div class="rg-menu" id="rgMenu" hidden>
          <p class="rg-title"><b id="mTitle"></b><span id="mSub"></span></p>
          <div class="rg-quick" role="group" aria-label="対戦のしかた">
            <button type="button" data-m="cpu" class="on">CPUと<small>4台で</small></button>
            <button type="button" data-m="two">ふたりで<small>1台の画面</small></button>
            <button type="button" data-m="ghost">タイムで<small>自分・友だち</small></button>
          </div>
          <button type="button" class="rg-go" id="rgGo">スタート</button>
        </div>
        <div class="rg-over" id="rgOver" hidden></div>
        <div class="rg-tools"><button type="button" id="bSnd" aria-pressed="false" aria-label="音を出す">音 切</button><button type="button" id="bPause" hidden>とめる</button><button type="button" id="bFull" aria-label="大きな画面にする">大きく</button></div>
      </div>
      <div class="rg-pad-row p0" id="ctl0" hidden></div>
    </div>
    <p class="rg-hint" id="rgHint"></p>

    <h2 class="rg-h">コースをえらぶ</h2>
    <div class="rg-courses" id="rgCourses"></div>
    <p class="rg-hint">1位になると、その強さのボタンがぬいつけられます。3コース×3段階で、ぜんぶで9こ。<b id="btnCnt"></b></p>

    <div class="rg-set">
      <div><h2 class="rg-h">CPUの強さ</h2><div class="rg-seg" id="sLv"><button type="button" data-v="0">やさしい</button><button type="button" data-v="1">ふつう</button><button type="button" data-v="2">むずかしい</button></div></div>
      <div><h2 class="rg-h">そうさ</h2><div class="rg-seg" id="sMode"><button type="button" data-v="0">左右だけ</button><button type="button" data-v="1">左右＋ブレーキ</button><button type="button" data-v="2">ぜんぶ自分で</button></div><p class="rg-hint" id="modeHint"></p></div>
    </div>
    <h2 class="rg-h">のりもの</h2>
    <div class="rg-cars" id="rgCars"></div>
    <div class="rg-chk"><label><input type="checkbox" id="cLine" checked> 道すじの糸を出す（青＝そのまま、オレンジ＝スピードを落とす）</label><label id="lFlip"><input type="checkbox" id="cFlip" checked> ふたりのとき、向かい合わせにする</label></div>

    <h2 class="rg-h" id="friend">友だちと「タイムのあいことば」対戦</h2>
    <div class="rg-friend">
      <p>走り終わると、あなたの走りが短い文字になります。友だちに送ると、友だちの画面に<b>あなたのゴースト</b>が出てきて、いっしょに走れます。</p>
      <div class="rg-fr"><label for="codeOut">あなたの あいことば <small id="codeInfo">まだ ありません。まず1回、走ってみましょう。</small></label><textarea id="codeOut" readonly rows="3" placeholder="走り終わると、ここにリンクが出ます"></textarea>
        <div class="rg-row"><button type="button" class="btn btn-primary" id="bSend" disabled>友だちに送る</button><button type="button" class="btn btn-ghost" id="bCopy" disabled>リンクをコピー</button></div></div>
      <div class="rg-fr"><label for="codeIn">もらった あいことば（リンクでもOK）</label><textarea id="codeIn" rows="2" placeholder="ここに はりつけ" autocapitalize="off" spellcheck="false"></textarea>
        <div class="rg-row"><button type="button" class="btn btn-primary" id="bLoad">このゴーストと走る</button></div><p class="rg-hint" id="codeMsg" aria-live="polite"></p></div>
    </div>

    <h2 class="rg-h" id="lab">実験：同じカーブを、条件を変えて走る</h2>
    <p class="rg-hint">「走らせる」をおすたびに、道すじが1本ずつ重なります（4本まで）。1つだけ変えて、くらべてみましょう。</p>
    <canvas id="labCv" aria-label="上から見たカーブと、走った道すじ"></canvas>
    <div class="rg-seg" id="labLine" role="group" aria-label="ねらう道すじ"><button type="button" data-v="0">まん中</button><button type="button" data-v="1">外→内→外</button><button type="button" data-v="2">ずっと内がわ</button></div>
    <div class="rg-sl"><div><label for="lMu"><span>グリップ（まさつ係数 μ）</span><b id="vMu"></b></label><input type="range" id="lMu" min="0.3" max="1.5" step="0.05" value="1"></div>
      <div><label for="lV"><span>入るときのスピード</span><b id="vV"></b></label><input type="range" id="lV" min="20" max="100" step="1" value="48"></div>
      <div><label for="lM"><span>車の重さ</span><b id="vM"></b></label><input type="range" id="lM" min="100" max="600" step="10" value="200"></div></div>
    <p class="rg-note" id="labLim"></p>
    <div class="rg-row"><button type="button" class="btn btn-primary" id="labGo">走らせる</button><button type="button" class="btn btn-ghost" id="lab3">3つの道すじを くらべる</button><button type="button" class="btn btn-ghost" id="labClr">けす</button></div>
    <div class="rg-tbl"><table><thead><tr><th>線</th><th>条件</th><th>通過タイム</th><th>出口の速さ</th><th>けっか</th></tr></thead><tbody id="labT"><tr><td colspan="5">まだ走っていません。</td></tr></tbody></table></div>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row"><button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button><button class="btn btn-ghost" id="copyBtn">結果をコピー</button></div>
  </section>
"""

CORE = r"""
// ===== 計算の芯（絵とは別。同じ式を、プレイヤー・CPU・実験のぜんぶで使う） =====
const Core = (() => {
  const g = 9.8, DT = 1 / 120, TAU = Math.PI * 2;
  const clamp = (v, a, b) => v < a ? a : v > b ? b : v, wrapA = a => { a = (a + Math.PI) % TAU; return a < 0 ? a + Math.PI : a - Math.PI; };
  function rng(s) { return () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  // ---- コース：点をなめらかにつないで、およそ1mごとの点にする ----
  function buildTrack(def) {
    const P = def.p, m = P.length, d = [];
    for (let i = 0; i < m; i++) { const a = P[(i + m - 1) % m], b = P[i], c = P[(i + 1) % m], e = P[(i + 2) % m];
      for (let k = 0; k < 40; k++) { const t = k / 40, q = j => .5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * t * t * t); d.push([q(0), q(1), q(2)]); } }
    const res = (pts, n) => { const L = [0]; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; L.push(L[i] + Math.hypot(b[0] - a[0], b[1] - a[1])); }
      const T = L[pts.length], o = []; let j = 0; for (let i = 0; i < n; i++) { const s = T * i / n; while (L[j + 1] < s) j++; const f = (s - L[j]) / (L[j + 1] - L[j] || 1), a = pts[j], b = pts[(j + 1) % pts.length]; o.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f]); } return [o, T]; };
    let [pts, len] = res(d, 600);
    for (let r = 0; r < 6; r++) { const n = pts.length, w = 5; pts = pts.map((_, i) => { const s = [0, 0, 0]; for (let k = -w; k <= w; k++) for (let j = 0; j < 3; j++) s[j] += pts[(i + k + n) % n][j]; return s.map(v => v / (2 * w + 1)); }); }
    [, len] = res(pts, 10); const N = Math.round(len); [pts, len] = res(pts, N); const ds = len / N;
    const x = [], z = [], y = [], th = [], k = [], sl = [], mu = [];
    for (let i = 0; i < N; i++) { x.push(pts[i][0]); z.push(pts[i][1]); y.push(pts[i][2]); }
    for (let i = 0; i < N; i++) { const a = (i + N - 1) % N, b = (i + 1) % N; th.push(Math.atan2(z[b] - z[a], x[b] - x[a])); sl.push((y[b] - y[a]) / (2 * ds)); }
    for (let i = 0; i < N; i++) k.push(wrapA(th[(i + 2) % N] - th[(i + N - 2) % N]) / (4 * ds));
    for (let i = 0; i < N; i++) { let v = def.mu; for (const q of def.slick || []) if (i / N >= q[0] && i / N < q[1]) v = def.mu2; mu.push(v); }
    const T = { def, N, ds, L: len, W: def.w, x, z, y, th, k, sl, mu };
    T.line = raceLine(T, def.w / 2 - 1.3); T.zero = new Array(N).fill(0); T.corners = corners(T); return T;
  }
  // 位置 s（m）での まん中の点・向き
  function at(T, s, n = 0) { let u = s / T.ds % T.N; if (u < 0) u += T.N; const i = Math.floor(u) % T.N, j = (i + 1) % T.N, f = u - Math.floor(u), th = T.th[i] + wrapA(T.th[j] - T.th[i]) * f;
    return { i, th, x: T.x[i] + (T.x[j] - T.x[i]) * f - Math.sin(th) * n, z: T.z[i] + (T.z[j] - T.z[i]) * f + Math.cos(th) * n, y: T.y[i] + (T.y[j] - T.y[i]) * f, sl: T.sl[i] }; }
  // 外→内→外：曲がりぐあいの合計がいちばん小さくなる線を、少しずつ直して見つける
  function raceLine(T, h) {
    const st = 5, M = Math.floor(T.N / st), n = new Array(M).fill(0), I = i => ((i % M) + M) % M;
    const p = i => { i = I(i); const q = i * st, a = T.th[q]; return [T.x[q] - Math.sin(a) * n[i], T.z[q] + Math.cos(a) * n[i]]; };
    for (let it = 0; it < 900; it++) for (let i = 0; i < M; i++) { const a = p(i - 2), b = p(i - 1), c = p(i + 1), e = p(i + 2), o = p(i), q = i * st, t = T.th[q];
      const tx = (-a[0] + 4 * b[0] + 4 * c[0] - e[0]) / 6 - o[0], tz = (-a[1] + 4 * b[1] + 4 * c[1] - e[1]) / 6 - o[1]; n[i] = clamp(n[i] + 1.2 * (-Math.sin(t) * tx + Math.cos(t) * tz), -h, h); }
    const o = []; for (let i = 0; i < T.N; i++) { const u = i / st, a = Math.min(Math.floor(u), M - 1), f = (i - a * st) / (a === M - 1 ? T.N - a * st : st); o.push(n[a] + (n[I(a + 1)] - n[a]) * f); }
    for (let r = 0; r < 3; r++) { const c = o.slice(); for (let i = 0; i < T.N; i++) { let s = 0; for (let k = -3; k <= 3; k++) s += c[(i + k + T.N) % T.N]; o[i] = s / 7; } } return o;
  }
  function corners(T) { const C = []; let i0 = 0; while (Math.abs(T.k[i0]) > 1 / 70) i0++; let on = null;
    for (let q = 0; q <= T.N; q++) { const i = (i0 + q) % T.N, big = Math.abs(T.k[i]) > 1 / 70 && (!on || Math.sign(T.k[i]) === on.sg);
      if (big) { if (!on) on = { a: i, sg: Math.sign(T.k[i]), turn: 0, kmax: 0 }; on.turn += Math.abs(T.k[i]) * T.ds; on.kmax = Math.max(on.kmax, Math.abs(T.k[i])); on.b = i; }
      else if (on) { if (on.turn > .5) C.push(on); on = null; } }
    C.sort((a, b) => a.a - b.a); C.forEach((c, i) => c.id = i + 1); return C; }
  // その線を走るとき、どこで何m/秒まで出せるか（グリップ・ブレーキ・エンジンの式から前後に計算）
  function profile(T, n, car, f = 1) {
    const N = T.N, X = [], Z = [], D = [], K = [], V = []; for (let i = 0; i < N; i++) { const a = T.th[i]; X.push(T.x[i] - Math.sin(a) * n[i]); Z.push(T.z[i] + Math.cos(a) * n[i]); }
    for (let i = 0; i < N; i++) { const j = (i + 1) % N; D.push(Math.hypot(X[j] - X[i], Z[j] - Z[i])); }
    for (let i = 0; i < N; i++) { const a = (i + N - 3) % N, b = (i + 3) % N; const t1 = Math.atan2(Z[i] - Z[a], X[i] - X[a]), t2 = Math.atan2(Z[b] - Z[i], X[b] - X[i]); K.push(Math.abs(wrapA(t2 - t1)) / (3 * T.ds)); V.push(Math.min(45, Math.sqrt(T.mu[i] * car.mu * g / Math.max(K[i], 1e-4)))); }
    for (let r = 0; r < 2; r++) for (let i = N - 1; i >= 0; i--) { const j = (i + 1) % N, G = T.mu[i] * car.mu * g, l = V[j] * V[j] * K[j], b = Math.min(C.BR, .9 * Math.sqrt(Math.max(.05, G * G - l * l))); V[i] = Math.min(V[i], Math.sqrt(V[j] * V[j] + 2 * b * D[i])); }
    for (let r = 0; r < 2; r++) for (let i = 0; i < N; i++) { const j = (i + 1) % N, v = V[i], G = T.mu[i] * car.mu * g, l = v * v * K[i], a = Math.min(Math.min(C.FA * 200, car.P / Math.max(v, 1)) / car.m, Math.sqrt(Math.max(0, G * G - l * l))) - car.k * v * v / car.m - C.RR - g * T.sl[i]; V[j] = Math.min(V[j], Math.sqrt(Math.max(4, v * v + 2 * a * D[i]))); }
    const t = [0]; for (let i = 0; i < N; i++) t.push(t[i] + D[i] / (V[i] * f)); return { v: V, t, lap: t[N] };
  }
  // ---- 設定（めやす） ----
  const C = { FA: 6.5, BR: 8.5, RR: .15, OFFMU: .6, OFFRR: 3.2, SCRUB: 5, LOCK: 1.35, RMIN: 6.5, DRAFT: .45, DLEN: 18, DW: 1.9, R: 1.15, WALL: 4 };
  const CARS = [
    { id: 'bobbin', name: 'ボビン号', memo: 'くせのない、糸まきの車', m: 200, P: 15000, k: .55, mu: 1 },
    { id: 'thimble', name: 'ゆびぬき号', memo: '軽くて、出だしが速い', m: 165, P: 13200, k: .55, mu: 1 },
    { id: 'cushion', name: 'はりやま号', memo: 'グリップが強く、カーブが得意', m: 220, P: 14300, k: .57, mu: 1.07 },
    { id: 'iron', name: 'アイロン号', memo: '重くて、まっすぐが速い', m: 270, P: 21000, k: .54, mu: .95 },
  ];
  function newCar(T, type, s, n) { const p = at(T, s, n); return { type, c: CARS[type], x: p.x, z: p.z, th: p.th, v: 0, steer: 0, i: p.i, s, n, lat: 0, along: 0, use: 0, slide: 0, draft: 0, dr: 0, off: false, hit: 0, done: 0, st: { slide: 0, off: 0, draft: 0, hit: 0, vmax: 0, pass: 0 } }; }
  function locate(T, c) { let bi = c.i, bd = 1e9; for (let q = -8; q <= 8; q++) { const i = (c.i + q + T.N) % T.N, d = (c.x - T.x[i]) ** 2 + (c.z - T.z[i]) ** 2; if (d < bd) { bd = d; bi = i; } }
    const a = T.th[bi], dx = c.x - T.x[bi], dz = c.z - T.z[bi], f = dx * Math.cos(a) + dz * Math.sin(a); c.i = bi; c.n = -dx * Math.sin(a) + dz * Math.cos(a);
    let q = bi * T.ds + f - (c.s % T.L + T.L) % T.L; if (q > T.L / 2) q -= T.L; if (q < -T.L / 2) q += T.L; c.s += q; }
  // 前の車のうしろで、空気の抵抗が何割へるか
  function draftOf(T, c, all) { let b = 0; for (const o of all) if (o !== c && !o.ghost) { let d = (o.s - c.s) % T.L; if (d < 0) d += T.L; const w = Math.abs(o.n - c.n); if (d > 1.5 && d < C.DLEN && w < C.DW && o.v > 5) b = Math.max(b, C.DRAFT * (1 - (d - 1.5) / (C.DLEN - 1.5) * .8) * Math.sqrt(1 - w / C.DW)); } return b; }
  // 1コマ（1/120秒）。inp = {u:ハンドル -1〜1, thr:0〜1, br:0〜1, as:道なりアシスト 0〜1}
  function step(T, c, inp, all, dt = DT) {
    const mu = T.mu[c.i] * c.c.mu * (c.off ? C.OFFMU : 1), G = mu * g, v = Math.max(c.v, .5);
    c.steer += clamp(inp.u - c.steer, -dt * 7, dt * 7);
    const lock = Math.min(1 / C.RMIN, C.LOCK * G / (v * v)); let kap = c.steer * lock;
    if (inp.as) { const j = (c.i + Math.round((1 + .22 * v) / T.ds)) % T.N, e = wrapA(T.th[j] - c.th); kap += inp.as * (T.k[j] * .8 + e * .1 / Math.max(1, v * .06)); kap = clamp(kap, -lock * 1.1, lock * 1.1); }
    const eng = Math.min(C.FA * 200, c.c.P / Math.max(v, 1)) * inp.thr / c.c.m, br = inp.br * Math.min(C.BR, G * .95), along = Math.min(eng, G * .92) - br;
    // まさつ円：進む・止まる力に使ったのこりが、曲がる力になる
    const cap = Math.max(.35 * G, Math.sqrt(Math.max(0, G * G - along * along))), dem = Math.abs(kap) * v * v, lat = Math.min(dem, cap);
    c.lat = Math.sign(kap) * lat; c.along = along; c.use = Math.hypot(along, dem) / G; c.slide = c.v > 4 ? Math.max(0, dem / cap - 1) : 0;
    c.th += c.lat / v * dt * (c.v < 1 ? c.v : 1);
    c.dr += (draftOf(T, c, all) - c.dr) * Math.min(1, dt * 5); c.draft = c.dr;
    const a = along - c.c.k * c.v * c.v * (1 - c.dr) / c.c.m - (c.v > .1 ? C.RR : 0) - (c.off ? C.OFFRR * Math.min(1, c.v / 5) : 0) - C.SCRUB * Math.min(c.slide, .6) - g * T.sl[c.i] * Math.cos(c.th - T.th[c.i]);
    c.v = clamp(c.v + a * dt, 0, 60); c.x += Math.cos(c.th) * c.v * dt; c.z += Math.sin(c.th) * c.v * dt;
    locate(T, c); c.off = Math.abs(c.n) > T.W / 2 + .3; c.hit = Math.max(0, c.hit - dt * 3);
    const M = T.W / 2 + C.WALL, tt = T.th[c.i];
    if (Math.abs(c.n) > M) { const e = wrapA(c.th - tt), vn = c.v * Math.sin(e), vt = c.v * Math.cos(e), sg = Math.sign(c.n), o = Math.abs(c.n) - M; c.x += Math.sin(tt) * o * sg; c.z -= Math.cos(tt) * o * sg; c.n = M * sg;
      if (vn * sg > 0) { const nn = -vn * .3; const vt2 = Math.max(vt * (1 - Math.min(.35, Math.abs(vn) * .03)), 1); c.v = Math.hypot(vt2, nn); c.th = tt + Math.atan2(nn, vt2); if (Math.abs(vn) > 1.5) { c.hit = Math.min(1, Math.abs(vn) / 8); c.st.hit++; } } }
    if (Math.abs(wrapA(c.th - tt)) > 1.5) c.th += clamp(wrapA(tt - c.th), -dt * 3, dt * 3);   // 逆を向いたら、少しずつもどす
    if (c.slide > .05) c.st.slide += dt; if (c.off) c.st.off += dt; if (c.dr > .08) c.st.draft += dt; c.st.vmax = Math.max(c.st.vmax, c.v);
  }
  // 車どうしのぶつかり（運動量の式）
  function collide(all) { for (let a = 0; a < all.length; a++) for (let b = a + 1; b < all.length; b++) { const p = all[a], q = all[b]; if (p.ghost || q.ghost) continue; let dx = q.x - p.x, dz = q.z - p.z; const d = Math.hypot(dx, dz) || 1e-3, R = C.R * 2; if (d >= R) continue; dx /= d; dz /= d;
      const mp = p.c.m, mq = q.c.m, M = mp + mq, o = R - d; p.x -= dx * o * mq / M; p.z -= dz * o * mq / M; q.x += dx * o * mp / M; q.z += dz * o * mp / M;
      const pv = [Math.cos(p.th) * p.v, Math.sin(p.th) * p.v], qv = [Math.cos(q.th) * q.v, Math.sin(q.th) * q.v], rel = (pv[0] - qv[0]) * dx + (pv[1] - qv[1]) * dz; if (rel <= 0) continue;
      const J = 1.3 * rel * mp * mq / M; const set = (c, w, s) => { w[0] += s * J / c.c.m * dx; w[1] += s * J / c.c.m * dz; const e = wrapA(Math.atan2(w[1], w[0]) - c.th); c.v = Math.max(0, Math.hypot(w[0], w[1]) * Math.max(.3, Math.cos(e))); c.th += clamp(e, -.25, .25); if (rel > 1 && c.hit < .02) c.st.hit++; c.hit = Math.max(c.hit, Math.min(1, rel / 6)); }; set(p, pv, -1); set(q, qv, 1); } }
  // 運転する人（CPU）。f＝限界の何割で走るか、sg＝むらの大きさ、ease＝人より前にいるときだけ、少し待つ割合（おくれたCPUを速くすることはない）
  function driver(T, car, o) { const R = rng(o.seed || 1), pr = profile(T, o.line || T.line, car.c); let mul = 1, cor = -1, dodge = 0, dt0 = 0;
    return (all, t) => { const c = car, v = c.v, L = 4 + .5 * v, id = Math.floor((c.s + 25) / 45); if (id !== cor) { cor = id; mul = 1 + (R() + R() - 1) * o.sg; }
      let want = 0; if (o.pass !== false) for (const q of all) if (q !== c && !q.ghost) { let d = q.s - c.s; if (d > .3 && d < 8 + Math.max(0, v - q.v) * 1.6 && Math.abs(q.n - c.n) < 2.8) { const sd = q.n > 0 ? -1 : 1; want = q.n + sd * 3.1; dt0 = t; } }
      const li = o.line || T.line; const j = (c.i + Math.round(L / T.ds)) % T.N; const base = li[j]; if (t - dt0 > .5) dodge *= .985; else dodge += (want - base - dodge) * .06;
      const n = clamp(base + dodge, -T.W / 2 + 1, T.W / 2 - 1), p = at(T, c.s + L, n), al = wrapA(Math.atan2(p.z - c.z, p.x - c.x) - c.th), kap = 2 * Math.sin(al) / Math.max(3, Math.hypot(p.x - c.x, p.z - c.z)), mu = T.mu[c.i] * c.c.mu * (c.off ? C.OFFMU : 1), lock = Math.min(1 / C.RMIN, C.LOCK * mu * g / Math.max(v * v, .3));
      const me = o.ease ? Math.max(-1e9, ...all.filter(q => q.me).map(q => q.s)) : 0, ez = o.ease && me > -1e8 ? 1 - o.ease * clamp((c.s - me - 8) / 32, 0, 1) : 1;
      const vt = pr.v[(c.i + Math.round(.12 * v / T.ds)) % T.N] * o.f * ez * mul * (Math.abs(dodge) > 1 ? .97 : 1), cap = o.cap ? o.cap : 99;
      return { u: clamp(kap / lock, -1, 1), thr: v < Math.min(vt, cap) ? 1 : 0, br: v > vt + .4 ? clamp((v - vt) / 2, .2, 1) : 0, as: 0 }; }; }
  // らくらくの「おまかせブレーキ」：まん中を走るときの限界の、少し手前まで落とす
  function autoSpeed(T, pr, c, out) { const i = (c.i + Math.round(.15 * c.v / T.ds)) % T.N, w = clamp(1.25 - Math.abs(c.n - T.line[c.i]) / 4, 0, 1), vt = pr[0].v[i] * .93 * (1 - w) + pr[1].v[i] * .92 * w; out.thr = c.v < vt ? 1 : 0; out.br = c.v > vt + .4 ? clamp((c.v - vt) / 2.5, .15, 1) : 0; return out; }

  // ---- 「タイムのあいことば」：走りを短い文字にする ----
  const AB = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_', HS = .5, QS = .1, QN = .15, VER = 1;
  const hash = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } h ^= h >>> 15; return h >>> 0; };
  const w6 = (v, n) => { let o = ''; for (let i = n - 1; i >= 0; i--) o += AB[Math.floor(v / 64 ** i) % 64]; return o; };
  const r6 = s => { let v = 0; for (const c of s) { const i = AB.indexOf(c); if (i < 0) return -1; v = v * 64 + i; } return v; };
  // rec = {course, car, mode, t:秒, s:[], n:[]}（0.5秒ごと）
  function encode(r) { const m = r.s.length, s0 = clamp(Math.round(-r.s[0] / .5), 0, 63), n0 = clamp(Math.round(r.n[0] / .2) + 32, 0, 63);
    let o = AB[VER] + AB[r.course * 4 + r.car] + AB[r.mode] + w6(Math.round(r.t * 1000), 3) + w6(m, 2) + AB[s0] + AB[n0], S = -s0 * .5, Nn = (n0 - 32) * .2, ds = 0;
    for (let i = 1; i < m; i++) { const q = clamp(Math.round((r.s[i] - S - ds) / QS), -32, 31); ds += q * QS; S += ds; const w = clamp(Math.round((r.n[i] - Nn) / QN), -32, 31); Nn += w * QN; o += AB[q + 32] + AB[w + 32]; }
    return o + w6(hash(o) % 262144, 3); }
  // こわれた文字列でも、かならず null か、正しい形のデータを返す
  function decode(str, tracks, laps) { try { if (typeof str !== 'string') return null; str = str.trim(); const h = str.match(/#r=([\w-]+)/); if (h) str = h[1]; if (str.length < 40 || str.length > 700 || !/^[\w-]+$/.test(str)) return null;
      const b = str.slice(0, -3); if (r6(str.slice(-3)) !== hash(b) % 262144 || r6(b[0]) !== VER) return null; const cc = r6(b[1]), course = cc >> 2, car = cc & 3, mode = r6(b[2]), t = r6(b.slice(3, 6)) / 1000, m = r6(b.slice(6, 8));
      if (!tracks[course] || !CARS[car] || mode > 2 || m < 10 || b.length !== 10 + (m - 1) * 2 || Math.abs(t - (m - 1) * HS) > HS + .01) return null;
      const s = [-r6(b[8]) * .5], n = [(r6(b[9]) - 32) * .2]; let ds = 0; for (let i = 1; i < m; i++) { ds += (r6(b[8 + i * 2]) - 32) * QS; s.push(s[i - 1] + ds); n.push(n[i - 1] + (r6(b[9 + i * 2]) - 32) * QN); if (ds < -3 || ds > 31 || Math.abs(n[i]) > 14) return null; }
      const T = laps * tracks[course].L; if (Math.abs(s[m - 1] - T) > 32) return null; return { course, car, mode, t, s, n, end: T }; } catch (e) { return null; } }
  function play(r, t) { const m = r.s.length, X = i => i < m ? r.s[Math.max(0, i)] : r.s[m - 1] + (r.s[m - 1] - r.s[m - 2]) * (i - m + 1), Y = i => r.n[clamp(i, 0, m - 1)], u = clamp(t, 0, r.t + 3) / HS, i = Math.floor(u), f = u - i, h = (q, a = q(i - 1), b = q(i), c = q(i + 1), d = q(i + 2)) => b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a))); return { s: h(X), n: h(Y), v: (X(i + 1) - X(i)) / HS }; }
  function timeAt(r, s) { let a = 0, b = r.t + 2; for (let i = 0; i < 18; i++) { const m = (a + b) / 2; if (play(r, m).s < s) a = m; else b = m; } return (a + b) / 2; }

  // ---- 実験：同じカーブを、条件を変えて走る ----
  // r＝まん中の半径, w＝つかえるはば, th＝曲がる角度(90度)。line: 0 まん中 / 1 外→内→外 / 2 ずっと内がわ
  const LAB = { r: 20, w: 7, IN: 32, OUT: 60, F: 1300 };
  function labPath(line) { const { r, w } = LAB, h = w / 2, c = Math.SQRT1_2; if (line === 1) return { R: r + h * (1 + c) / (1 - c), n: -h }; if (line === 2) return { R: r - h, n: h }; return { R: r, n: 0 }; }
  function lab(o) { const p = labPath(o.line), G = o.mu * g, vlim = Math.sqrt(G * p.R), dt = 1 / 240; const { r, w } = LAB, R = p.R;
    // カーブの中心 (0,0)。まん中の線は z=-r を +x へ進み、(r,0) から +z へ。右まわり
    const rIn = p.n === -w / 2 && o.line === 1 ? r + w / 2 : r - p.n, zc = -rIn + R, xc = rIn - R; // 円の中心 (xc, zc)
    let x = -LAB.IN, z = -rIn, th = 0, v = o.v, t = 0, half = false, out = 0, tr = [[x, z]], q = 0, T0 = null, slid = 0; const zEnd = LAB.IN;
    while (z < zEnd && t < 30) { const tx = xc + R; let kap; if (x < xc) kap = 0; else { const dx = x - xc, dz = z - zc, turn = th; if (z < zc && turn < Math.PI / 2 + .3) { const e = Math.hypot(dx, dz) - R, want = Math.atan2(dz, dx) + Math.PI / 2, he = wrapA(want - th); kap = 1 / R + e * .05 + he * .45; } else kap = clamp((x - tx) * .02 + (Math.PI / 2 - th) * .3, -.2, .2); }
      const dem = Math.abs(kap) * v * v; let a = 0; const past = th > Math.PI / 4 * .98; const lat = Math.min(dem, G); if (dem > G * 1.001) slid += dt; if (past) a = Math.min(LAB.F / o.m, Math.sqrt(Math.max(0, G * G - lat * lat)));
      th += Math.sign(kap) * lat / v * dt; v += a * dt; x += Math.cos(th) * v * dt; z += Math.sin(th) * v * dt; t += dt;
      const rr = z < 0 && x > 0 ? Math.hypot(x, z) : x <= 0 ? -z : x; out = Math.max(out, rr - r - w / 2); if (q++ % 8 === 0) tr.push([x, z, v, t]); if (rr > r + w / 2 + 14) break; }
    return { R, vlim, t, out: Math.max(0, out), ok: out < 1.5, vOut: v, tr, slid, gone: z < zEnd }; }
  return { g, DT, C, CARS, clamp, wrapA, rng, buildTrack, at, profile, newCar, step, collide, driver, autoSpeed, encode, decode, play, timeAt, HS, lab, labPath, LAB };
})();
"""

COURSES = r"""
// [x, z, 高さ]
const COURSES = [
  { id: 'felt', adj: [-.01, 0, -.042], dw: 1.1, name: 'フェルトのはらっぱ', cloth: 'フェルト', w: 12, mu: 1.15, mu2: 1.15, p: [[-60,-70,0],[10,-72,0],[70,-66,1],[104,-30,3],[92,14,4],[50,26,3],[34,54,2],[2,74,1],[-50,70,0],[-78,40,0],[-62,8,1],[-84,-22,1],[-92,-52,0]] },
  { id: 'denim', adj: [-.03, 0, -.022], dw: 1.1, name: 'デニムの谷', cloth: 'デニム', w: 11.5, mu: 1, mu2: 1, p: [[-80,-80,0],[0,-84,-1],[72,-80,2],[100,-50,5],[76,-22,6],[36,-30,5],[8,-8,3],[34,22,2],[84,24,4],[104,58,6],[70,84,5],[0,80,2],[-48,66,0],[-56,26,-1],[-96,8,0],[-112,-44,0]] },
  { id: 'satin', adj: [-.083, -.03, -.034], dw: 1.45, cb: [0, 0, .045, 0], name: 'サテンの夜', cloth: 'ベルベット', w: 12, mu: 1.1, mu2: .75, slick: [[.12,.2],[.47,.56],[.78,.86]], p: [[-70,-80,0],[10,-84,1],[78,-74,3],[96,-36,4],[62,-8,3],[60,26,2],[88,56,3],[66,84,4],[14,72,2],[-14,34,0],[-52,30,0],[-74,62,1],[-108,48,2],[-100,4,2],[-112,-44,0]] },
];
"""

VIEW = r"""
// ===== 3Dの世界（ぬいばこの中。ぬの・糸・ボタン・まち針を、ぜんぶ形から作る） =====
function makeWorld(THREE, canvas, TR, RM) {
  const { at, wrapA, clamp, rng } = Core, V3 = THREE.Vector3, small = Math.min(innerWidth, innerHeight) < 700;
  const R = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  R.outputColorSpace = THREE.SRGBColorSpace; R.toneMapping = THREE.ACESFilmicToneMapping; R.shadowMap.type = THREE.PCFSoftShadowMap; R.autoClear = false;
  const scene = new THREE.Scene(), hemi = new THREE.HemisphereLight(0xffffff, 0x888888, 1), sun = new THREE.DirectionalLight(0xffffff, 2.2); sun.castShadow = true;
  sun.shadow.mapSize.set(small ? 1024 : 2048, small ? 1024 : 2048); const sc = sun.shadow.camera; sc.left = -34; sc.right = 34; sc.top = 34; sc.bottom = -34; sc.near = 1; sc.far = 160; sun.shadow.bias = -.0006; sun.shadow.normalBias = .06; scene.add(hemi, sun, sun.target);
  const pmrem = new THREE.PMREMGenerator(R), root = new THREE.Group(); scene.add(root);
  const hex = c => new THREE.Color(c);
  // ---- 布のもよう ----
  function tex(w, h, f, o = {}) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); if (!o.data) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = small ? 4 : 8; return t; }
  const cloth = {
    felt: (g, w, h) => { const r = rng(3); g.fillStyle = '#808080'; g.fillRect(0, 0, w, h); for (let i = 0; i < 5200; i++) { const x = r() * w, y = r() * h, a = r() * 7, l = 4 + r() * 12, v = r() > .5 ? 255 : 0; g.strokeStyle = `rgba(${v},${v},${v},${.05 + r() * .11})`; g.lineWidth = .6 + r(); for (const ox of [0, w, -w]) for (const oy of [0, h, -h]) { if (Math.abs(x + ox - w / 2) > w / 2 + 16 || Math.abs(y + oy - h / 2) > h / 2 + 16) continue; g.beginPath(); g.moveTo(x + ox, y + oy); g.quadraticCurveTo(x + ox + Math.cos(a) * l, y + oy + Math.sin(a) * l, x + ox + Math.cos(a + .8) * l * 1.4, y + oy + Math.sin(a + .8) * l * 1.4); g.stroke(); } } },
    denim: (g, w, h) => { const r = rng(5); g.fillStyle = '#767676'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 4) for (let x = 0; x < w; x += 8) { const s = ((y / 4) * 2) % 8, k = 120 + r() * 100 | 0; g.fillStyle = `rgba(${k + 35},${k + 35},${k + 35},.6)`; g.fillRect((x + s) % w, y, 4, 3); } for (let i = 0; i < 80; i++) { g.fillStyle = `rgba(255,255,255,${r() * .09})`; g.fillRect(0, r() * h, w, 1 + r() * 2); } },
    linen: (g, w, h) => { const r = rng(7); g.fillStyle = '#7c7c7c'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 8) for (let x = 0; x < w; x += 8) { const a = (x / 8 + y / 8) & 1, k = 128 + (a ? 34 : -10) + r() * 24 | 0; g.fillStyle = `rgb(${k},${k},${k})`; g.fillRect(x + .7, y + .7, 6.6, 6.6); } },
    velvet: (g, w, h) => { const r = rng(9); g.fillStyle = '#7a7a7a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) { const v = r() > .5 ? 255 : 0; g.fillStyle = `rgba(${v},${v},${v},${r() * .13})`; g.fillRect(r() * w, r() * h, 1.2, 4 + r() * 4); } },
  };
  const det = {}; const detail = k => det[k] || (det[k] = tex(256, 256, cloth[k], { data: 1 }));
  function clothMat(o, k, rep, amp = 1) { const m = new THREE.MeshStandardMaterial({ roughness: .95, envMapIntensity: .25, ...o }), d = detail(k); m.onBeforeCompile = s => { s.uniforms.dMap = { value: d }; s.uniforms.dRep = { value: rep }; s.uniforms.dAmp = { value: amp };
      s.vertexShader = 'varying vec2 vWp;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vWp=(modelMatrix*vec4(position,1.)).xz;');
      s.fragmentShader = 'uniform sampler2D dMap;uniform float dRep;uniform float dAmp;varying vec2 vWp;\n' + s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n float dd=mix(texture2D(dMap,vWp*dRep).r,texture2D(dMap,vWp*dRep*.27+.3).r,.4);diffuseColor.rgb*=mix(1.,dd*2.,dAmp);'); }; m.customProgramCacheKey = () => 'cloth'; return m; }
  // ---- 形をまとめる（色つき） ----
  const mx = (p = [0, 0, 0], r = [0, 0, 0], s = [1, 1, 1]) => new THREE.Matrix4().compose(new V3(...p), new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)), new V3(...(typeof s === 'number' ? [s, s, s] : s)));
  function mg(parts) { const P = [], N = [], C = [], U = []; for (const q of parts) { let g = q.g.index ? q.g.toNonIndexed() : q.g.clone(); if (q.m) g.applyMatrix4(q.m); const n = g.attributes.position.count, c = hex(q.c ?? 0xffffff), pa = g.attributes.position.array, na = g.attributes.normal.array, ua = g.attributes.uv && g.attributes.uv.array; for (let i = 0; i < n * 3; i++) { P.push(pa[i]); N.push(na[i]); } for (let i = 0; i < n; i++) { const y = q.c2 ? clamp(pa[i * 3 + 1] / (q.h || 1), 0, 1) : 0; const k = q.c2 ? c.clone().lerp(hex(q.c2), y) : c; C.push(k.r, k.g, k.b); U.push(ua ? ua[i * 2] : 0, ua ? ua[i * 2 + 1] : 0); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); return g; }
  const lathe = (p, n = 20) => new THREE.LatheGeometry(p.map(q => new THREE.Vector2(q[0], q[1])), n), cyl = (a, b, h, n = 14) => new THREE.CylinderGeometry(a, b, h, n), sph = (r, a = 16, b = 12) => new THREE.SphereGeometry(r, a, b), box = (a, b, c) => new THREE.BoxGeometry(a, b, c), tor = (r, t, a = 6, b = 18, k = Math.PI * 2) => new THREE.TorusGeometry(r, t, a, b, k), cap = (r, l) => new THREE.CapsuleGeometry(r, l, 3, 8);
  const M = { felt: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, map: null }), gloss: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .28 }), metal: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .26, metalness: .92 }), yarn: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9 }) };
  M.yarn.map = tex(64, 128, (g, w, h) => { for (let y = 0; y < h; y += 8) { const q = g.createLinearGradient(0, y, 0, y + 8); q.addColorStop(0, '#8d8d8d'); q.addColorStop(.4, '#fff'); q.addColorStop(1, '#777'); g.fillStyle = q; g.fillRect(0, y, w, 8); } }); M.felt.map = tex(128, 128, (g, w, h) => { cloth.felt(g, w, h); g.globalCompositeOperation = 'screen'; g.fillStyle = '#8a8a8a'; g.fillRect(0, 0, w, h); });
  // ボタン（直径1・厚み。まん中に4つの穴、×の糸）
  const buttonGeo = (c, th) => { const p = [{ g: lathe([[0, .06], [.3, .06], [.36, .11], [.44, .13], [.5, .08], [.5, -.06], [.44, -.1], [0, -.1]], 24), c }]; for (const a of [1, -1]) for (const b of [1, -1]) p.push({ g: cyl(.055, .055, .02, 10), m: mx([a * .13, .062, b * .13]), c: 0x2a2220 }); for (const s of [1, -1]) p.push({ g: cap(.032, .34), m: mx([0, .085, 0], [Math.PI / 2, 0, s * Math.PI / 4]), c: th }); return p; };
  const spoolWood = h => lathe([[0, 0], [1, 0], [1.02, .08], [1, .2], [.8, .3], [.6, .34], [.6, h - .34], [.8, h - .3], [1, h - .2], [1.02, h - .08], [1, h], [.24, h], [.2, h - .15], [0, h - .15]], 22), spoolThread = h => lathe([[.6, .33], [.86, .4], [.93, h * .3], [.95, h * .5], [.92, h * .7], [.86, h - .4], [.6, h - .33]], 22);
  // ---- 人形（フェルトの運転手） ----
  function doll(o) { const p = [], y = [], gl = []; const S = o.skin;
    p.push({ g: lathe([[.0, 0], [.33, .02], [.36, .2], [.28, .5], [.14, .66], [0, .68]], 14), c: o.cloth }); p.push({ g: sph(.43, 18, 14), m: mx([0, 1.0, 0], [0, 0, 0], [.96, .94, 1.04]), c: S });
    for (const s of [1, -1]) { p.push({ g: cap(.085, .42), m: mx([.26, .42, s * .3], [s * .35, 0, -1.05]), c: o.cloth }); p.push({ g: sph(.11, 8, 7), m: mx([.52, .54, s * .2]), c: S }); p.push({ g: sph(.09, 8, 7), m: mx([0, .97, s * .44]), c: S }); gl.push({ g: sph(.05, 8, 8), m: mx([.395, 1.02, s * .15]), c: 0x1a1512 }); p.push({ g: sph(.07, 8, 6), m: mx([.36, .9, s * .24], [0, 0, 0], [.4, .7, 1]), c: 0xe58a78 }); }
    p.push({ g: tor(.09, .016, 5, 10, Math.PI), m: mx([.405, .92, 0], [0, Math.PI / 2, Math.PI]), c: 0x9c3b2c });
    y.push({ g: new THREE.SphereGeometry(.475, 18, 12, 0, Math.PI * 2, 0, Math.PI * .62), m: mx([-.07, 1.03, 0], [0, 0, .42]), c: o.hair });
    if (o.st === 0) for (const s of [1, -1]) { for (let i = 0; i < 4; i++) y.push({ g: sph(.12 - i * .012, 9, 7), m: mx([-.16 - i * .05, .82 - i * .16, s * (.42 + i * .03)]), c: o.hair }); gl.push({ g: sph(.075, 8, 6), m: mx([-.34, .26, s * .52]), c: o.scarf }); }
    if (o.st === 1) { y.push({ g: sph(.22, 12, 9), m: mx([-.2, 1.52, 0]), c: o.hair }); y.push({ g: tor(.17, .05, 5, 12), m: mx([-.14, 1.4, 0], [1.4, 0, 0]), c: o.scarf }); }
    if (o.st === 2) { p.push({ g: lathe([[.5, 0], [.49, .1], [.44, .24], [.28, .38], [0, .43]], 18), m: mx([-.03, 1.1, 0], [0, 0, .16]), c: o.scarf }); p.push({ g: box(.34, .04, .5), m: mx([.52, 1.16, 0], [0, 0, -.1]), c: o.scarf }); gl.push({ g: sph(.07, 8, 6), m: mx([-.1, 1.54, 0]), c: 0xf4e7c8 }); }
    if (o.st === 3) for (let i = 0; i < 9; i++) { const a = i * .7; y.push({ g: sph(.17, 9, 7), m: mx([-.12 - Math.abs(Math.sin(a)) * .26, 1.12 + (i % 3) * .17, Math.cos(a) * .36]), c: o.hair }); }
    p.push({ g: tor(.45, .035, 5, 22), m: mx([0, 1.06, 0], [Math.PI / 2, .16, 0]), c: 0x5b3a29 }); for (const s of [1, -1]) gl.push({ g: cyl(.13, .13, .07, 14), m: mx([.36, 1.21, s * .16], [0, 0, 1.3]), c: 0xd9c08a });
    p.push({ g: tor(.2, .09, 7, 14), m: mx([0, .66, 0], [Math.PI / 2, 0, 0]), c: o.scarf }); return { p, y, gl }; }
  const DOLL = [{ skin: 0xf0c7a0, cloth: 0x2d5d7c, hair: 0x5a3220, scarf: 0xf0b62e, st: 0 }, { skin: 0xc98e64, cloth: 0xc4442b, hair: 0x241a18, scarf: 0xffffff, st: 1 }, { skin: 0xf5d4b4, cloth: 0x4f7f4b, hair: 0xb8662c, scarf: 0x7c3f8c, st: 2 }, { skin: 0xe2ab80, cloth: 0xe0a13a, hair: 0x9a4f3c, scarf: 0xe5563f, st: 3 }];
  function makeCar(type, ghost) {
    const G = new THREE.Group(), body = new THREE.Group(); G.add(body); const f = [], gl = [], me = [], ya = []; let seat = [0, 1.02, 0], wb = 1.05, tw = .78; const X = [0, 0, -Math.PI / 2];
    if (type === 0) { gl.push({ g: spoolWood(2.9), m: mx([-1.45, .82, 0], X, [.74, 1, .74]), c: 0xc58a4e }); ya.push({ g: spoolThread(2.9), m: mx([-1.45, .82, 0], X, [.76, 1, .76]), c: 0xc93a2c }); f.push({ g: cyl(.5, .5, .02, 20), m: mx([-1.48, .82, 0], X), c: 0xf2e6cb }); f.push({ g: cyl(.2, .2, .03, 14), m: mx([-1.49, .82, 0], X), c: 0x3a2416 }); f.push({ g: tor(.44, .025, 4, 24), m: mx([-1.5, .82, 0], [0, Math.PI / 2, 0]), c: 0xc93a2c }); gl.push({ g: tor(.4, .1, 7, 18), m: mx([-.12, 1.44, 0], [Math.PI / 2, 0, 0]), c: 0x7a4a26 }); seat = [-.12, 1.1, 0]; }
    if (type === 1) { me.push({ g: lathe([[.78, 0], [.84, .05], [.78, .14], [.76, .5], [.7, 1.2], [.6, 1.9], [.4, 2.3], [0, 2.45]], 26), m: mx([-1.15, .84, 0], X), c: 0xd3d8de }); for (let i = 0; i < 6; i++) for (let k = 0; k < 14; k++) { const a = k / 14 * 6.283 + i * .22, r = [.755, .735, .71, .675, .64, .58][i]; me.push({ g: sph(.055, 5, 4), m: mx([-.7 + i * .27, .84 + Math.cos(a) * r, Math.sin(a) * r]), c: 0x767d86 }); } gl.push({ g: tor(.79, .07, 7, 26), m: mx([-1.05, .84, 0], [0, Math.PI / 2, 0]), c: 0x2e78a8 }); f.push({ g: cyl(.7, .7, .04, 20), m: mx([-1.08, .84, 0], X), c: 0x24516c }); f.push({ g: tor(.4, .1, 7, 18), m: mx([-.35, 1.47, 0], [Math.PI / 2, 0, .06]), c: 0x2e78a8 }); seat = [-.35, 1.12, 0]; wb = .95; }
    if (type === 2) { for (let i = 0; i < 8; i++) { const a = i / 8 * 6.283; f.push({ g: sph(.62, 12, 10), m: mx([Math.cos(a) * .62, .84, Math.sin(a) * .45], [0, -a, 0], [1.05, .86, .74]), c: i % 2 ? 0xe2a52f : 0xd8952a }); } f.push({ g: sph(.8, 14, 10), m: mx([0, .8, 0], [0, 0, 0], [1.1, .72, .9]), c: 0xd8952a }); for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283; f.push({ g: new THREE.ConeGeometry(.17, .62, 5), m: mx([-.1 + Math.cos(a) * .52, 1.36, Math.sin(a) * .48], [Math.sin(a) * 1.45, 0, -Math.cos(a) * 1.45], [1, 1, .4]), c: 0x4f7f4b }); }
      [[-1.05, 1.15, .5, 0xd6352b], [-1.15, 1.1, -.35, 0x2c6b86], [-.8, 1.2, -.78, 0xffffff], [.95, 1.1, .5, 0x7c3f8c], [1.05, 1.08, -.4, 0xd6352b], [-.7, 1.2, .86, 0x3f8f7a]].forEach(q => { const d = new V3(q[0], .55, q[2]).normalize(), qn = new THREE.Quaternion().setFromUnitVectors(new V3(0, 1, 0), d); const m = new THREE.Matrix4().compose(new V3(q[0], q[1], q[2]).addScaledVector(d, .1), qn, new V3(1, 1, 1)); me.push({ g: cyl(.02, .02, .6, 5), m, c: 0xdfe4ea }); gl.push({ g: sph(.11, 10, 8), m: m.clone().multiply(mx([0, .32, 0])), c: q[3] }); }); seat = [-.1, 1.12, 0]; }
    if (type === 3) { const s = new THREE.Shape(); s.moveTo(1.75, 0); s.quadraticCurveTo(1.1, .85, 0, .86); s.lineTo(-1.2, .84); s.quadraticCurveTo(-1.35, 0, -1.2, -.84); s.lineTo(0, -.86); s.quadraticCurveTo(1.1, -.85, 1.75, 0); const e = (h, b) => new THREE.ExtrudeGeometry(s, { depth: h, bevelEnabled: true, bevelSize: b, bevelThickness: b, bevelSegments: 2, curveSegments: 10 }).rotateX(-Math.PI / 2);
      me.push({ g: e(.12, .03), m: mx([0, .46, 0]), c: 0xd5dade }); gl.push({ g: e(.42, .1), m: mx([-.05, .72, 0], [0, 0, 0], [.88, 1, .84]), c: 0x1f7a78 }); gl.push({ g: e(.05, .02), m: mx([-.05, .92, 0], [0, 0, 0], [.99, 1, .96]), c: 0xf0dfb4 });
      const hc = new THREE.CatmullRomCurve3([new V3(-1.1, 1.2, 0), new V3(-1.12, 1.7, 0), new V3(-.95, 1.95, 0)]); gl.push({ g: new THREE.TubeGeometry(hc, 10, .09, 7), c: 0x1f7a78 }); gl.push({ g: cap(.15, .75), m: mx([-.95, 2, 0], [Math.PI / 2, 0, 0]), c: 0x8b5a2b }); me.push({ g: cyl(.17, .2, .14, 14), m: mx([.95, 1.26, 0]), c: 0xd5dade }); f.push({ g: tor(.4, .1, 7, 18), m: mx([-.2, 1.3, 0], [Math.PI / 2, 0, 0]), c: 0x5b3a29 }); for (let i = 0; i < 5; i++) ya.push({ g: sph(.07, 7, 6), m: mx([-1.35 - i * .1, .8 - Math.sin(i * .8) * .1, .3]), c: 0x3a2416 }); seat = [-.2, .98, 0]; wb = 1; tw = .84; }
    const d = doll(DOLL[type]), sm = mx(seat); for (const [a, b] of [[f, d.p], [ya, d.y], [gl, d.gl]]) for (const q of b) a.push({ ...q, m: sm.clone().multiply(q.m || mx()) });
    gl.push({ g: tor(.2, .04, 6, 14), m: mx([seat[0] + .6, seat[1] + .54, 0], [0, Math.PI / 2, .3]), c: 0x3a2416 });
    const K = ghost ? [new THREE.MeshStandardMaterial({ vertexColors: true, transparent: true, opacity: .42, roughness: .8, emissive: 0x9fd8ff, emissiveIntensity: .45 })] : null;
    const add = (p, m, par) => { if (!p.length) return; const o = new THREE.Mesh(mg(p), K ? K[0] : m); o.castShadow = !ghost; o.receiveShadow = !ghost; par.add(o); return o; };
    add(f, M.felt, body); add(gl, M.gloss, body); add(me, M.metal, body); add(ya, M.yarn, body);
    const wc = [0xf4ead2, 0xf2c14e, 0x7b4b94, 0xe5563f][type], wt = [0xc93a2c, 0x24516c, 0xf4ead2, 0xffffff][type], wheels = []; for (const a of [1, -1]) for (const b of [1, -1]) { const h = new THREE.Group(), r = a < 0 ? .5 : .43; h.position.set(a * wb, r, b * tw); const w = add(buttonGeo(wc, wt).map(q => ({ ...q, m: mx([0, 0, 0], [b * Math.PI / 2, 0, 0], [r * 2, r * 2.3, r * 2]).multiply(q.m || mx()) })), M.gloss, h); G.add(h); wheels.push({ h, w, r, front: a > 0 }); }
    const sg = new THREE.PlaneGeometry(1, 1, 9, 1), scarf = new THREE.Mesh(sg, new THREE.MeshStandardMaterial({ color: DOLL[type].scarf, side: THREE.DoubleSide, roughness: .95, transparent: !!ghost, opacity: ghost ? .4 : 1 })); scarf.castShadow = !ghost; scarf.frustumCulled = false; body.add(scarf);
    // 空気のぬけみち（スリップストリームの帯）
    const wake = new THREE.Mesh(new THREE.PlaneGeometry(16, 3.4), new THREE.MeshBasicMaterial({ map: wakeTex, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide })); wake.rotation.x = -Math.PI / 2; wake.position.set(-9.6, .22, 0); wake.visible = false; G.add(wake);
    const blob = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 3), blobMat); blob.rotation.x = -Math.PI / 2; blob.position.y = .05; G.add(blob); blob.visible = false;
    return { G, body, wheels, scarf, seat, wake, blob, type, y: 0, roll: 0, pit: 0, sq: 0, yaw: 0, ghost, fade(o) { G.visible = o > .02; if (K) K[0].opacity = o; scarf.material.opacity = o; } };
  }
  const wakeTex = tex(256, 64, (g, w, h) => { g.lineCap = 'round'; for (let i = 0; i < 5; i++) { const y = 8 + i * 12; g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = 3; g.setLineDash([26, 20 + i * 3]); g.lineDashOffset = i * 17; g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } g.globalCompositeOperation = 'destination-in'; const q = g.createLinearGradient(0, 0, w, 0); q.addColorStop(0, 'rgba(0,0,0,0)'); q.addColorStop(1, 'rgba(0,0,0,1)'); g.fillStyle = q; g.fillRect(0, 0, w, h); });
  const blobMat = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: tex(64, 64, (g) => { const q = g.createRadialGradient(32, 32, 4, 32, 32, 31); q.addColorStop(0, 'rgba(0,0,0,.55)'); q.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); }) });
  // ---- コースごとの色 ----
  const TH = [
    { sky: ['#f7ead0', '#e9d3ae', '#cfae86'], fog: 0xeed9b6, sun: 0xffe8c0, si: 2.3, hemi: [0xfff4e0, 0x7d8a5c, .7], dir: [-38, 62, -30], ground: ['#5f8a45', '#789a48', '#4d7f55', '#8f9a42', '#6a955f', '#b08f3e'], gk: 'felt', road: '#dfc79c', rk: 'linen', stitch: '#c4442b', cord: ['#f6ecd6', '#c4442b'], roll: 0xfbf4e6, heads: [0xd6352b, 0xf0b62e, 0x2c6b86, 0xffffff, 0x7c3f8c], exp: .92 },
    { sky: ['#f6c79a', '#e69a72', '#a9604f'], fog: 0xe0a07c, sun: 0xffc890, si: 2.6, hemi: [0xffdcc0, 0x5a6a90, 1.05], dir: [40, 38, -44], ground: ['#3c5a86', '#34507a', '#45659a', '#2e466c', '#4a6b98', '#3a5580'], gk: 'denim', road: '#d3a673', rk: 'velvet', stitch: '#fff3d8', cord: ['#f0dcb4', '#e07a2a'], roll: 0xe9d9c4, heads: [0xe07a2a, 0xf4ead2, 0xb8452e, 0xd9a441], exp: .95 },
    { sky: ['#1b2145', '#2c2f60', '#4b3868'], fog: 0x25284f, sun: 0xb9c8ff, si: 1.5, hemi: [0x98a4e8, 0x3a2848, .9], dir: [-30, 60, 34], ground: ['#2d3568', '#363a72', '#2a3f6a', '#40366e', '#2f3060', '#34457a'], gk: 'velvet', road: '#a84a6c', rk: 'velvet', stitch: '#f0d08a', cord: ['#f2e2b8', '#d9a441'], roll: 0x8f8cc0, heads: [0xffd27a, 0xff9e8a, 0x9fd8ff, 0xffe9b0], exp: 1.18, night: true },
  ];
  // ---- へやの背景（ぼかした絵） ----
  function backdrop(q, i) { const w = 640, h = 160, r = rng(20 + i); return tex(w, h, g => { const s = g.createLinearGradient(0, 0, 0, h); q.sky.forEach((c, k) => s.addColorStop(k / 2, c)); g.fillStyle = s; g.fillRect(0, 0, w, h); const lit = q.night ? '#7886c8' : i ? '#ffe2ad' : '#fffaf0', dk = q.night ? 'rgba(14,16,40,.75)' : i ? 'rgba(110,48,40,.42)' : 'rgba(126,90,52,.34)';
      for (const x of [70, 390]) { g.fillStyle = lit; g.globalAlpha = .85; g.fillRect(x, 12, 92, 92); g.globalAlpha = 1; g.fillStyle = dk; g.fillRect(x + 43, 12, 5, 92); g.fillRect(x, 54, 92, 5); g.fillStyle = q.sky[2]; for (const c of [-14, 88]) { g.beginPath(); g.moveTo(x + c, 4); g.quadraticCurveTo(x + c + 22, 60, x + c - 2, 112); g.lineTo(x + c + 20, 112); g.quadraticCurveTo(x + c + 30, 50, x + c + 20, 4); g.fill(); } }
      if (q.night) { g.fillStyle = '#fff6d8'; g.beginPath(); g.arc(112, 40, 11, 0, 7); g.fill(); g.fillStyle = 'rgba(255,214,140,.5)'; g.beginPath(); g.arc(560, 86, 46, 0, 7); g.fill(); }
      g.fillStyle = dk; g.fillRect(180, 66, 180, 5); g.fillRect(500, 58, 130, 5); for (let k = 0; k < 14; k++) { const x = 186 + k * 12.4, hh = 12 + r() * 26; g.fillStyle = ['#b9543f', '#d8a040', '#4a7d78', '#e8dcc0', '#6d5a86'][k % 5]; g.globalAlpha = q.night ? .4 : .75; g.fillRect(x, 66 - hh, 10, hh); } for (let k = 0; k < 7; k++) { g.fillStyle = ['#c4442b', '#2c6b86', '#d9a441'][k % 3]; g.fillRect(508 + k * 17, 34, 11, 24); g.fillStyle = '#b98a5a'; g.fillRect(506 + k * 17, 32, 15, 4); g.fillRect(506 + k * 17, 55, 15, 4); } g.globalAlpha = 1;
      g.fillStyle = dk; g.beginPath(); g.moveTo(228, 128); g.lineTo(228, 92); g.lineTo(290, 92); g.lineTo(290, 82); g.lineTo(240, 82); g.quadraticCurveTo(224, 80, 226, 64); g.lineTo(306, 64); g.quadraticCurveTo(316, 66, 316, 128); g.fill(); g.beginPath(); g.arc(322, 78, 11, 0, 7); g.fill(); g.fillStyle = q.sky[2]; g.fillRect(0, 122, w, 40); }); }
  let W = null; const texCache = {};
  // ---- コースを組み立てる ----
  function load(ci) { if (W && W.ci === ci) return W; if (W) { root.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.isInstancedMesh) o.dispose(); }); root.clear(); }
    const T = TR[ci], q = TH[ci], N = T.N, rnd = rng(77 + ci), HW = T.W / 2; scene.fog = new THREE.Fog(q.fog, 60, q.night ? 250 : 300); hemi.color.set(q.hemi[0]); hemi.groundColor.set(q.hemi[1]); hemi.intensity = q.hemi[2]; sun.color.set(q.sun); sun.intensity = q.si; R.toneMappingExposure = q.exp;
    const bt = texCache['b' + ci] || (texCache['b' + ci] = backdrop(q, ci)); if (!texCache['e' + ci]) { const e = bt.clone(); e.mapping = THREE.EquirectangularReflectionMapping; e.needsUpdate = true; texCache['e' + ci] = pmrem.fromEquirectangular(e).texture; } scene.environment = texCache['e' + ci]; root.userData.env = 1; for (const k in M) M[k].envMapIntensity = k === 'metal' ? 1.3 : .3;
    const dome = new THREE.Mesh(new THREE.CylinderGeometry(330, 330, 230, 40, 1, true), new THREE.MeshBasicMaterial({ map: bt, side: THREE.BackSide, fog: false, toneMapped: false })); dome.position.y = 66; bt.repeat.set(2, 1); root.add(dome); const lid = new THREE.Mesh(new THREE.CircleGeometry(332, 32), new THREE.MeshBasicMaterial({ color: hex(q.sky[0]), fog: false, side: THREE.DoubleSide, toneMapped: false })); lid.rotation.x = Math.PI / 2; lid.position.y = 180; root.add(lid);
    const near = (x, z) => { let b = 1e9, bi = 0; for (let i = 0; i < N; i += 3) { const d = (T.x[i] - x) ** 2 + (T.z[i] - z) ** 2; if (d < b) { b = d; bi = i; } } return [Math.sqrt(b), bi]; };
    const hill = (x, z) => 3.2 * Math.sin(x * .041 + ci) * Math.cos(z * .037 + 1) + 1.6 * Math.sin(x * .083 + z * .06), GY = (x, z) => { let a = 0, b = 0, m = 1e9; for (let i = 0; i < N; i += 4) { const d = (T.x[i] - x) ** 2 + (T.z[i] - z) ** 2, w = 1 / (d * d + 60); a += w * T.y[i]; b += w; if (d < m) m = d; } const d = Math.sqrt(m), s = clamp((d - HW - 6) / 26, 0, 1); return a / b - .22 + (2.2 + hill(x, z)) * s * s * (3 - 2 * s); };
    // 地面＝パッチワーク
    { const st = small ? 5 : 4, x0 = -230, z0 = -210, nx = 460 / st, nz = 420 / st, g = new THREE.PlaneGeometry(460, 420, nx, nz).rotateX(-Math.PI / 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, GY(p.getX(i), p.getZ(i))); g.computeVertexNormals();
      const gt = texCache['g' + ci] || (texCache['g' + ci] = tex(1024, 1024, (c, w) => { const n = 4, s = w / n; for (let a = 0; a < n; a++) for (let b = 0; b < n; b++) { const k = (a * 5 + b * 3 + (a * b) % 3) % q.ground.length; c.fillStyle = q.ground[k]; c.fillRect(a * s, b * s, s, s); c.save(); c.beginPath(); c.rect(a * s, b * s, s, s); c.clip(); const pt = (a + b * 2) % 4; c.globalAlpha = q.night ? .16 : .2; c.fillStyle = c.strokeStyle = q.night ? '#cfd6ff' : '#fff8e0'; if (ci !== 1 && pt === 0) for (let u = 0; u < 7; u++) for (let v = 0; v < 7; v++) { c.beginPath(); c.arc(a * s + u * 40 + 14, b * s + v * 40 + 14 + (u % 2) * 18, 7, 0, 7); c.fill(); } if (pt === 1) { c.lineWidth = 8; for (let u = 0; u < 9; u++) { c.beginPath(); c.moveTo(a * s + u * 32, b * s); c.lineTo(a * s + u * 32, b * s + s); c.stroke(); } } if (ci !== 1 && pt === 2) { c.lineWidth = 12; for (let u = 0; u < 7; u++) { c.globalAlpha = .11; c.beginPath(); c.moveTo(a * s + u * 44, b * s); c.lineTo(a * s + u * 44, b * s + s); c.moveTo(a * s, b * s + u * 44); c.lineTo(a * s + s, b * s + u * 44); c.stroke(); } } c.restore(); }
        const sew = ci === 1 ? '#e8924a' : q.night ? '#c9b2f0' : '#fff6dc'; for (let a = 0; a <= n; a++) for (const v of [0, 1]) { const L = (o, st, lw, d) => { c.strokeStyle = st; c.lineWidth = lw; c.setLineDash(d); c.beginPath(); if (v) { c.moveTo(a * s + o, 0); c.lineTo(a * s + o, w); } else { c.moveTo(0, a * s + o); c.lineTo(w, a * s + o); } c.stroke(); }; L(0, 'rgba(0,0,0,.28)', 5, []); L(10, sew, 3.4, [15, 10]); if (ci === 1) L(-10, sew, 3.4, [15, 10]); } }));
      const uv = g.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / 72, p.getZ(i) / 72); const m = new THREE.Mesh(g, clothMat({ map: gt }, q.gk, .22, ci === 1 ? 1 : .9)); m.receiveShadow = true; root.add(m); }
    // 帯（コースにそった形）
    function strip(off, lift, i0, i1, vrep, skirt) { const cnt = i1 - i0, P = [], U = [], I = [], A = skirt ? [[off[0] - .12, -1.1, 0], ...off.map((o, k) => [o, lift, k / (off.length - 1)]), [off[off.length - 1] + .12, -1.1, 1]] : off.map((o, k) => [o, lift, k / (off.length - 1)]), k = A.length; for (let j = 0; j <= cnt; j++) { const i = (i0 + j) % N, a = T.th[i]; for (const o of A) { P.push(T.x[i] - Math.sin(a) * o[0], T.y[i] + o[1], T.z[i] + Math.cos(a) * o[0]); U.push(o[2], j / cnt * vrep); } if (j) for (let c = 0; c < k - 1; c++) { const b = (j - 1) * k + c; I.push(b, b + k, b + 1, b + 1, b + k, b + k + 1); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); return g; }
    const span = [-HW, -HW / 2, 0, HW / 2, HW];
    const rt = texCache['r' + ci] || (texCache['r' + ci] = tex(512, 512, (c, w, h) => { c.fillStyle = q.road; c.fillRect(0, 0, w, h); const e = c.createLinearGradient(0, 0, w, 0); e.addColorStop(0, 'rgba(60,30,20,.34)'); e.addColorStop(.1, 'rgba(60,30,20,0)'); e.addColorStop(.32, 'rgba(60,30,20,.07)'); e.addColorStop(.5, 'rgba(60,30,20,0)'); e.addColorStop(.68, 'rgba(60,30,20,.07)'); e.addColorStop(.9, 'rgba(60,30,20,0)'); e.addColorStop(1, 'rgba(60,30,20,.34)'); c.fillStyle = e; c.fillRect(0, 0, w, h); c.lineCap = 'round'; for (const x of [36, w - 36]) { for (let y = 16; y < h; y += 64) { c.strokeStyle = 'rgba(0,0,0,.3)'; c.lineWidth = 9; c.beginPath(); c.moveTo(x + 3, y + 3); c.lineTo(x + 3, y + 35); c.stroke(); c.strokeStyle = q.stitch; c.lineWidth = 8; c.beginPath(); c.moveTo(x, y); c.lineTo(x, y + 32); c.stroke(); } } c.globalAlpha = .4; c.strokeStyle = q.stitch; c.lineWidth = 5; for (let y = 20; y < h; y += 128) { c.beginPath(); c.moveTo(w / 2, y); c.lineTo(w / 2, y + 60); c.stroke(); } }));
    const road = new THREE.Mesh(strip(span, 0, 0, N, Math.round(T.L / T.W), true), clothMat({ map: rt, side: THREE.DoubleSide }, q.rk, .3, .8)); road.receiveShadow = true; root.add(road);
    if (T.def.slick) { const st = texCache.sat || (texCache.sat = tex(256, 256, (c, w, h) => { const e = c.createLinearGradient(0, 0, w, h); ['#d8c078', '#fff3c4', '#cba75c', '#f7e4a4', '#d8c078'].forEach((k, i) => e.addColorStop(i / 4, k)); c.fillStyle = e; c.fillRect(0, 0, w, h); c.strokeStyle = 'rgba(120,80,30,.35)'; c.lineWidth = 2; for (let i = -4; i < 8; i++) { c.beginPath(); c.moveTo(i * 64, 0); c.lineTo(i * 64 + 256, 256); c.moveTo(i * 64 + 256, 0); c.lineTo(i * 64, 256); c.stroke(); } }));
      for (const s of T.def.slick) { const a = Math.round(s[0] * N), b = Math.round(s[1] * N), m = new THREE.Mesh(strip([-HW + .9, 0, HW - .9], .035, a, b, Math.round((b - a) / 9)), new THREE.MeshStandardMaterial({ map: st, roughness: .24, metalness: .3, emissive: 0x6a4c14, emissiveIntensity: .55, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -1 })); m.receiveShadow = true; root.add(m); for (const i of [a, b]) { const z = new THREE.Mesh(strip([-HW + .8, HW - .8], .05, i, i + 1, 1), new THREE.MeshStandardMaterial({ color: 0x7a2f48, roughness: .9, side: THREE.DoubleSide })); root.add(z); } } }
    // スタートのギンガムチェック
    { const gg = tex(256, 128, (c, w, h) => { c.fillStyle = '#fffaf0'; c.fillRect(0, 0, w, h); c.globalAlpha = .55; c.fillStyle = q.night ? '#5c2f6b' : '#c4442b'; for (let i = 0; i < 8; i += 2) c.fillRect(i * 32, 0, 32, h); for (let i = 0; i < 4; i += 2) c.fillRect(0, i * 32, w, 32); }); const m = new THREE.Mesh(strip([-HW + .3, 0, HW - .3], .045, N - 2, N + 2, 1), new THREE.MeshStandardMaterial({ map: gg, roughness: .9, side: THREE.DoubleSide })); m.receiveShadow = true; root.add(m); }
    // ふちのひも（ねじりひも）
    { const ct = tex(64, 64, (c, w, h) => { c.fillStyle = q.cord[0]; c.fillRect(0, 0, w, h); c.fillStyle = q.cord[1]; for (const o of [-64, 0, 64]) { c.beginPath(); c.moveTo(o, 0); c.lineTo(o + 32, 0); c.lineTo(o + 96, 64); c.lineTo(o + 64, 64); c.fill(); } c.strokeStyle = 'rgba(0,0,0,.25)'; c.lineWidth = 3; for (const o of [-64, 0, 64]) for (const e of [0, 32]) { c.beginPath(); c.moveTo(o + e, 0); c.lineTo(o + e + 64, 64); c.stroke(); } }); for (const sd of [-1, 1]) { const P = [], U = [], I = [], K = 7; for (let j = 0; j <= N; j++) { const i = j % N, a = T.th[i]; for (let k = 0; k < K; k++) { const u = k / (K - 1) * Math.PI * 2, o = sd * (HW + .05) + Math.cos(u) * .27, y = .12 + Math.sin(u) * .27; P.push(T.x[i] - Math.sin(a) * o, T.y[i] + y, T.z[i] + Math.cos(a) * o); U.push(j / N * Math.round(T.L / 1.8), k / (K - 1)); } if (j) for (let k = 0; k < K - 1; k++) { const b = (j - 1) * K + k; I.push(b, b + 1, b + K, b + 1, b + K + 1, b + K); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: ct, roughness: .8, side: THREE.DoubleSide })); m.castShadow = m.receiveShadow = true; root.add(m); } }
    // たくさん置く物
    const inst = (g, mat, list, cast = true) => { if (!list.length) return; const m = new THREE.InstancedMesh(g, mat, list.length); list.forEach((l, i) => { m.setMatrixAt(i, l.m); if (l.c != null) m.setColorAt(i, hex(l.c)); }); m.castShadow = cast; m.receiveShadow = true; m.computeBoundingSphere(); root.add(m); return m; };
    const pos = (i, n, dy = 0) => { const p = at(T, i * T.ds, n); return [p.x, p.y + dy, p.z]; };
    // わたの土手（ここにぶつかる）
    { const L = [], g = new THREE.IcosahedronGeometry(1, small ? 1 : 2), pa = g.attributes.position; for (let i = 0; i < pa.count; i++) { const v = new V3().fromBufferAttribute(pa, i), k = 1 + .09 * Math.sin(v.x * 9) * Math.cos(v.z * 8 + v.y * 7); pa.setXYZ(i, v.x * k, v.y * k, v.z * k); g.attributes.normal.setXYZ(i, v.x, v.y, v.z); } for (let i = 0; i < N; i += 3) for (const s of [-1, 1]) L.push({ m: mx(pos(i, s * (HW + 5.7), .25), [rnd() * 3, rnd() * 3, 0], [1.5 + rnd() * .5, 1.05 + rnd() * .35, 1.5 + rnd() * .4]) }); inst(g, new THREE.MeshStandardMaterial({ color: q.roll, roughness: 1 }), L, false); }
    // 道ばたのまち針（スピードの目じるし）
    const heads = q.heads, pick = a => a[Math.floor(rnd() * a.length)]; { const A = [], B = []; for (let i = 6; i < N; i += 13) for (const s of [-1, 1]) { const p = pos(i, s * (HW + 2.2)), t = [(rnd() - .5) * .2, 0, (rnd() - .5) * .2], h = 2.1; A.push({ m: mx([p[0], p[1] + h / 2 - .2, p[2]], t) }); B.push({ m: mx([p[0] - Math.sin(t[2]) * h * .5, p[1] + h - .15, p[2] + Math.sin(t[0]) * h * .5]), c: heads[(i / 13 | 0) % heads.length] }); } inst(cyl(.05, .04, 2.1, 6), new THREE.MeshStandardMaterial({ color: 0xe3e7ec, roughness: .25, metalness: .9 }), A); inst(sph(.27, 12, 9), q.night ? new THREE.MeshStandardMaterial({ roughness: .3, emissive: 0xffffff, emissiveIntensity: .0 }) : new THREE.MeshStandardMaterial({ roughness: .2 }), B);
      if (q.night) { const g = root.children[root.children.length - 1]; g.material = new THREE.MeshBasicMaterial({ toneMapped: false }); g.material.color.set(0xffffff); const L = B.map(b => ({ m: new THREE.Matrix4().makeTranslation(b.m.elements[12], T.y[near(b.m.elements[12], b.m.elements[14])[1]] - .16, b.m.elements[14]).multiply(mx([0, 0, 0], [-Math.PI / 2, 0, 0])), c: b.c })); const gm = new THREE.MeshBasicMaterial({ map: tex(64, 64, c => { const e = c.createRadialGradient(32, 32, 1, 32, 32, 31); e.addColorStop(0, 'rgba(255,255,255,.55)'); e.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = e; c.fillRect(0, 0, 64, 64); }), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }); const im = inst(new THREE.PlaneGeometry(6, 6), gm, L, false); im.receiveShadow = false; im.position.y = .28; } }
    // けしき：糸まきの塔・まち針の木・フェルトの木・ゆびぬき・ボタン
    const spots = []; for (let t = 0; t < 900 && spots.length < (small ? 120 : 165); t++) { const i = Math.floor(rnd() * N), n = (rnd() < .5 ? -1 : 1) * (HW + 9 + rnd() * rnd() * 60), p = pos(i, n), d = near(p[0], p[2])[0]; if (d < HW + 8.5 || Math.abs(p[0]) > 215 || Math.abs(p[2]) > 195) continue; if (spots.some(s => (s.x - p[0]) ** 2 + (s.z - p[2]) ** 2 < 36)) continue; spots.push({ x: p[0], z: p[2], y: GY(p[0], p[2]), d }); }
    const K = { sw: [], st: [], pp: [], ph: [], tr: [], th: [], bt: [], rv: [] }, thr = [0xc4442b, 0x2c6b86, 0xd9a441, 0x4f7f4b, 0x7c3f8c, 0xe9dcc0, 0x3f8f7a]; for (const s of spots) { const u = rnd(), far = s.d > 28 ? 1.35 : 1, a = rnd() * 6.3; if (u < .2) { const k = (1.5 + rnd() * 1.4) * far, m = mx([s.x, s.y - .1, s.z], [0, a, 0], [k, k * (1 + rnd() * .5), k]); K.sw.push({ m }); K.st.push({ m, c: pick(thr) }); if (rnd() < .4) { const k2 = k * .8, m2 = mx([s.x, s.y - .1 + m.elements[5] * 3.2, s.z], [0, a, 0], k2); K.sw.push({ m: m2 }); K.st.push({ m: m2, c: pick(thr) }); } } else if (u < .42) { const h = (9 + rnd() * 7) * far, rx = (rnd() - .5) * .3, rz = (rnd() - .5) * .3, m = mx([s.x, s.y - 1, s.z], [rx, 0, rz], [1, h, 1]); K.pp.push({ m }); const v = new V3(0, 1, 0).applyMatrix4(m); K.ph.push({ m: mx([v.x, v.y, v.z], [0, 0, 0], (1 + rnd() * .5) * far), c: pick(heads) }); } else if (u < .68) { const k = (1 + rnd() * .8) * far; K.tr.push({ m: mx([s.x, s.y - .3, s.z], [(rnd() - .5) * .1, a, (rnd() - .5) * .1], [k, k * (1 + rnd() * .3), k]), c: ci === 0 ? pick([0x7fb56c, 0xa3c860, 0x58a585, 0xe0a24a]) : ci === 1 ? pick([0xb8683c, 0xcf8a4a, 0x8a4a3a, 0xe0b070]) : pick([0x3c5f8c, 0x5b4a94, 0x2f7480, 0x7a4a80]) }); } else if (u < .8) K.th.push({ m: mx([s.x, s.y - .1, s.z], [0, a, 0], 2.2 + rnd() * 1.6) }); else { const k = 4 + rnd() * 4, up = rnd() < .5; K.bt.push({ m: up ? mx([s.x, s.y + k * .3, s.z], [Math.PI / 2 - .25, 0, a], k) : mx([s.x, s.y + .25, s.z], [(rnd() - .5) * .2, a, (rnd() - .5) * .2], k), c: pick([0xf4ead2, 0xe5563f, 0xf2c14e, 0x5fa8a0, 0x8a6bb0]) }); } }
    inst(spoolWood(3.2), new THREE.MeshStandardMaterial({ color: 0xc9925a, roughness: .5 }), K.sw); { const g = spoolThread(3.2); inst(g, new THREE.MeshStandardMaterial({ map: M.yarn.map, roughness: .85 }), K.st); }
    inst(cyl(.16, .1, 1, 7).translate(0, .5, 0), new THREE.MeshStandardMaterial({ color: 0xdfe5ec, roughness: .22, metalness: .92 }), K.pp); inst(sph(1.15, 18, 13), new THREE.MeshStandardMaterial({ roughness: .16 }), K.ph);
    { const p = [{ g: cyl(.32, .42, 1.6, 8), m: mx([0, .8, 0]), c: 0xa07048 }]; for (let k = 0; k < 3; k++) { const r = 2.3 - k * .58, y = 1.3 + k * 1.35, n = 10, g = new THREE.ConeGeometry(r, 1.95, n * 2, 1); const a = g.attributes.position; for (let i = 0; i < a.count; i++) { const x = a.getX(i), z = a.getZ(i), u = Math.atan2(z, x); if (a.getY(i) < 0 && Math.hypot(x, z) > .1) { const w = 1 + .13 * Math.cos(u * n); a.setX(i, x * w); a.setZ(i, z * w); } } g.computeVertexNormals(); p.push({ g, m: mx([0, y + .9, 0], [0, k * .3, 0]), c: [0xcfcfcf, 0xe4e4e4, 0xffffff][k] }); } inst(mg(p), M.felt, K.tr); }
    inst(lathe([[.72, 0], [.78, .06], [.72, .13], [.69, .5], [.62, 1.1], [.5, 1.45], [.28, 1.62], [0, 1.68]], 20), new THREE.MeshStandardMaterial({ color: 0xd9c08a, roughness: .3, metalness: .9 }), K.th); inst(mg(buttonGeo(0xffffff, 0xfff0d0)), M.gloss, K.bt);
    // カーブの前の、やじるしの札
    { const at2 = tex(128, 128, c => { c.fillStyle = q.night ? '#f0d08a' : '#fff6e0'; c.fillRect(0, 0, 128, 128); c.strokeStyle = q.cord[1]; c.lineWidth = 4; c.setLineDash([10, 7]); c.strokeRect(8, 8, 112, 112); c.setLineDash([]); c.fillStyle = q.night ? '#7a2f48' : '#c4442b'; c.beginPath(); c.moveTo(34, 24); c.lineTo(66, 24); c.lineTo(100, 64); c.lineTo(66, 104); c.lineTo(34, 104); c.lineTo(66, 64); c.fill(); }), L = [], S = []; for (const c of T.corners) if (1 / c.kmax < 36) for (let k = 0; k < 4; k++) { const i = (c.a + 2 + k * 6) % N, sd = -c.sg, p = pos(i, sd * (HW + 4.1)); const a = T.th[i], ry = -a - Math.PI / 2; L.push({ m: mx([p[0], p[1] + 1.55, p[2]], [0, ry, 0], [c.sg > 0 ? 1 : -1, 1, 1]) }); S.push({ m: mx([p[0], p[1] + .5, p[2]]) }); } const m = new THREE.InstancedMesh(new THREE.PlaneGeometry(2.1, 1.9), new THREE.MeshStandardMaterial({ map: at2, roughness: .9, side: THREE.DoubleSide, emissive: q.night ? 0x554020 : 0 }), L.length); L.forEach((l, i) => m.setMatrixAt(i, l.m)); m.castShadow = true; m.computeBoundingSphere(); root.add(m); inst(cyl(.08, .08, 1.6, 6), new THREE.MeshStandardMaterial({ color: 0xa07048 }), S); }
    // スタートの門＝巻き尺のアーチ
    { const p = at(T, 0), g = new THREE.Group(); g.position.set(p.x, p.y, p.z); g.rotation.y = -p.th; const tt = tex(1024, 96, (c, w, h) => { c.fillStyle = '#ffd84a'; c.fillRect(0, 0, w, h); c.fillStyle = '#3a2a10'; for (let i = 0; i < 100; i++) { const x = i * w / 100; c.fillRect(x, 0, i % 5 ? 2 : 3, i % 10 === 0 ? 46 : i % 5 ? 20 : 32); } c.font = 'bold 34px sans-serif'; c.textAlign = 'center'; for (let i = 1; i < 10; i++) c.fillText(i * 10, i * w / 10, 84); }); const P = [], U = [], I = [], Q = 40; for (let j = 0; j <= Q; j++) { const a = Math.PI * j / Q, y = Math.sin(a) * 8.2, z = -Math.cos(a) * (HW + 3); P.push(-1.1, y, z, 1.1, y, z); U.push(j / Q, 0, j / Q, 1); if (j) { const b = j * 2 - 2; I.push(b, b + 1, b + 2, b + 1, b + 3, b + 2); } } const bg = new THREE.BufferGeometry(); bg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); bg.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); bg.setIndex(I); bg.computeVertexNormals(); const band = new THREE.Mesh(bg, new THREE.MeshStandardMaterial({ map: tt, side: THREE.DoubleSide, roughness: .5 })); band.castShadow = true; g.add(band); for (const s of [-1, 1]) { const w = new THREE.Mesh(spoolWood(3), new THREE.MeshStandardMaterial({ color: 0xc9925a, roughness: .5 })), t = new THREE.Mesh(spoolThread(3), new THREE.MeshStandardMaterial({ map: M.yarn.map, color: q.cord[1], roughness: .85 })); for (const o of [w, t]) { o.position.set(0, -.3, s * (HW + 3)); o.scale.setScalar(1.35); o.castShadow = true; g.add(o); } }
      // まんなかの糸に、三角の旗
      for (let k = -4; k <= 4; k++) { const f = new THREE.Mesh(new THREE.ConeGeometry(.5, .95, 3), new THREE.MeshStandardMaterial({ color: heads[(k + 8) % heads.length], roughness: .9 })); f.scale.z = .12; f.rotation.set(Math.PI, Math.PI / 2, 0); f.position.set(-1.2, 6 - Math.cos(k * .42) * .9, k * 1.05); f.castShadow = true; g.add(f); } root.add(g); }
    // 目じるし：1＝大きなはさみ 2＝安全ピン・ジッパー 3＝月のランプ
    const tube = (pts, r, col, metal, closed) => { const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => new V3(...p)), !!closed), 60, r, 9, !!closed), new THREE.MeshStandardMaterial({ color: col, roughness: .28, metalness: metal ? .92 : 0 })); m.castShadow = true; return m; };
    const mid = [T.x.reduce((a, b) => a + b) / N, T.z.reduce((a, b) => a + b) / N]; const hero = (k, s) => { const g = new THREE.Group(); let x = mid[0], z = mid[1], b = 0; for (let a = -60; a <= 60; a += 10) for (let c = -50; c <= 50; c += 10) { const d = near(mid[0] + a, mid[1] + c)[0]; if (d > b && d < 48) { b = d; x = mid[0] + a; z = mid[1] + c; } } g.position.set(x, GY(x, z), z); g.scale.setScalar(s); root.add(g); return g; };
    if (ci === 0) { const g = hero(0, 1.25); for (const s of [-1, 1]) { const h = new THREE.Group(); h.rotation.z = s * .3; g.add(h); h.position.y = 13; const b = new THREE.Shape(); b.moveTo(-1.1, 1.5); b.lineTo(1.1, 1.5); b.lineTo(.5, -12); b.lineTo(-.2, -13); const m = new THREE.Mesh(new THREE.ExtrudeGeometry(b, { depth: .35, bevelSize: .12, bevelThickness: .1, bevelSegments: 1 }), new THREE.MeshStandardMaterial({ color: 0xd3d9e0, metalness: .92, roughness: .24 })); m.position.z = s * .3; m.castShadow = true; h.add(m); const r = tube([[0, 0, 0], [2.6, 2.4, 0], [2.2, 6, 0], [-.6, 6.6, 0], [-1.9, 3.4, 0]], .62, 0xc4442b, false, true); r.position.set(s * .5, 1.6, s * .35); h.add(r); } }
    if (ci === 1) { const g = hero(0, 1.1); g.add(tube([[-9, 9, 0], [-10, 6, 0], [-8, 5, 0], [0, 5.4, 0], [9, 5, 0], [11.4, 7, 0], [9, 9.6, 0], [6, 9, 0], [-8.6, 9.2, 0]], .38, 0xe6d3a0, true)); const c = new THREE.Mesh(new THREE.CapsuleGeometry(1.9, 1.8, 6, 16), new THREE.MeshStandardMaterial({ color: 0xe0c37c, metalness: .9, roughness: .3 })); c.position.set(-9.2, 7.3, 0); c.scale.z = .5; c.castShadow = true; g.add(c); g.rotation.set(0, .7, .32);
      const Z = [], i0 = Math.round(.02 * N), i1 = Math.round(.17 * N); for (let i = i0; i < i1; i++) for (const s of [-1, 1]) { const p = pos(i, -(HW + 9.4) + s * .5, .5); Z.push({ m: mx(p, [0, -T.th[i], 0], [.5, .4, 1.1]) }); } inst(box(1, 1, 1), new THREE.MeshStandardMaterial({ color: 0xe6b85a, metalness: .9, roughness: .3 }), Z); const tp = new THREE.Mesh(strip([-(HW + 12), -(HW + 9.4), -(HW + 6.9)], .28, i0, i1, 1), clothMat({ color: 0x9a3b28, side: THREE.DoubleSide }, 'linen', .3)); tp.receiveShadow = true; root.add(tp);
      const rv = []; for (let i = 0; i < N; i += 24) for (const s of [-1, 1]) { const p = pos(i, s * (HW + 7.8), .3); if (near(p[0], p[2])[0] > HW + 7) rv.push({ m: mx(p, [0, 0, 0], [1.3, .6, 1.3]) }); } inst(lathe([[1, 0], [1, .3], [.8, .55], [.55, .5], [.42, .75], [0, .9]], 18), new THREE.MeshStandardMaterial({ color: 0xc97a48, metalness: .92, roughness: .3 }), rv); }
    if (ci === 2) { const g = hero(0, 1.2), s = new THREE.Shape(); s.absarc(0, 0, 8, -1.9, 1.9, false); s.absarc(5.2, 0, 7.4, 2.2, -2.2, true); const m = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 1.6, bevelSize: .6, bevelThickness: .6, bevelSegments: 3, curveSegments: 24 }), new THREE.MeshStandardMaterial({ color: 0xffe6a0, emissive: 0xffc860, emissiveIntensity: .75, roughness: .9 })); m.position.y = 15; m.rotation.z = Math.PI - .35; g.add(m); g.add(tube([[0, 24, .8], [2, 30, .8], [0, 70, .8]], .12, 0xf0d08a, false)); const L = []; for (let k = 0; k < 170; k++) { const x = mid[0] + (rnd() - .5) * 330, z = mid[1] + (rnd() - .5) * 280; if (near(x, z)[0] < HW + 7) continue; L.push({ m: mx([x, GY(x, z) + .2, z], [(rnd() - .5) * .9, rnd() * 3, (rnd() - .5) * .9], [.9, .12, .9]), c: pick([0xff9ec4, 0x9fe0ff, 0xffe08a, 0xc8a8ff]) }); } inst(cyl(1, 1, 1, 14), new THREE.MeshStandardMaterial({ metalness: .7, roughness: .18, emissive: 0x222244 }), L, false); }
    // 道すじの糸（青＝そのまま、オレンジ＝スピードを落とす）
    const pr = Core.profile(T, T.line, Core.CARS[0]), Gd = []; for (let i = 0; i < N - 2; i += 4) { const a = pr.v[i], b = pr.v[(i + 6) % N], p = pos(i, T.line[i], .06), p2 = pos((i + 2) % N, T.line[(i + 2) % N]); Gd.push({ m: mx(p, [0, -Math.atan2(p2[2] - p[2], p2[0] - p[0]), Math.PI / 2], [.13, 1.0, .16]), c: b < a - .6 ? 0xff6a10 : q.night ? 0x8fe3ff : 0x1c86b8 }); }
    const guide = inst(new THREE.CapsuleGeometry(1, 1, 3, 6).scale(1, .55, 1), new THREE.MeshStandardMaterial({ roughness: .7, emissive: 0x332a20 }), Gd, false); guide.receiveShadow = false;
    W = { ci, T, q, GY, guide }; marks.count = 0; mk = 0; return W; }

  // ---- 走っているときの効果 ----
  const LN = 90, lint = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshStandardMaterial({ roughness: 1, color: 0xffffff }), LN); lint.frustumCulled = false; scene.add(lint); const LP = Array.from({ length: LN }, () => ({ t: 0 })); let li = 0; const O = new THREE.Object3D();
  function puff(x, y, z, vx, vz, s, col) { const p = LP[li = (li + 1) % LN]; Object.assign(p, { t: .7, x, y, z, vx: vx + (Math.random() - .5) * 2, vy: 1 + Math.random() * 1.6, vz: vz + (Math.random() - .5) * 2, s: s * (.6 + Math.random() * .8) }); lint.setColorAt(li, hex(col)); lint.instanceColor.needsUpdate = true; }
  const MK = 420, marks = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, .2).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0x20140c, transparent: true, opacity: .13, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }), MK); marks.frustumCulled = false; marks.count = 0; scene.add(marks); let mk = 0;
  const WN = 46, wg = new THREE.BufferGeometry(); wg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(WN * 6), 3)); const wind = new THREE.LineSegments(wg, new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false })); wind.frustumCulled = false; scene.add(wind); const WP = Array.from({ length: WN }, () => ({ a: 1e9 }));
  const cars = [], ghosts = [];
  function setCars(types, ghostType) { for (const c of cars.concat(ghosts)) scene.remove(c.G); cars.length = ghosts.length = 0; types.forEach(t => { const c = makeCar(t); scene.add(c.G); cars.push(c); }); if (ghostType != null) { const c = makeCar(ghostType, true); scene.add(c.G); ghosts.push(c); } lod(); }
  function pose(m, c, dt, time) { const T = W.T, p = at(T, c.s, 0), off = Math.abs(c.n) > T.W / 2 + .2, gy = p.y + (off ? -.2 + Math.abs(Math.sin(c.s * 1.3)) * .1 : 0); if (Math.abs(m.y - gy) > 3) m.y = gy; m.y += (gy - m.y) * Math.min(1, dt * 14);
    m.G.position.set(c.x, m.y, c.z); const sl = Math.sign(c.lat) * Math.min(.42, (c.slide || 0) * 1.1); m.yaw += (sl - m.yaw) * Math.min(1, dt * 7); m.G.rotation.set(0, -(c.th + m.yaw), Math.atan(p.sl * Math.cos(c.th - p.th)), 'YZX');
    m.roll += (-c.lat * .016 - m.roll) * Math.min(1, dt * 8); m.pit += (c.along * .011 - m.pit) * Math.min(1, dt * 8); m.sq += ((c.hit || 0) * .22 - m.sq) * Math.min(1, dt * 16); const bob = Math.sin(time * 31 + m.type * 2) * Math.min(1, c.v / 14) * (off ? .06 : .016); m.body.rotation.set(m.roll, 0, m.pit); m.body.position.y = bob - Math.abs(m.roll) * .2; m.body.scale.set(1 + m.sq * .5, 1 - m.sq, 1 + m.sq * .5);
    for (const w of m.wheels) { w.w.rotation.z -= c.v * dt / w.r; if (w.front) w.h.rotation.y = -(c.steer || 0) * .4 + m.yaw * .7; }
    const a = m.scarf.geometry.attributes.position, k = Math.min(1, c.v / 16); for (let i = 0; i < 10; i++) { const u = i / 9, L = 1.9 * u, wv = Math.sin(time * (7 + k * 9) - u * 4.5 + m.type) * u; const x = m.seat[0] - .3 - L * (.25 + .75 * k), y = m.seat[1] + .68 - L * (1 - k) * .85 + wv * .13 * (.3 + k), z = wv * .2 + .1 * u - m.roll * L * 2; a.setXYZ(i, x, y + .02, z - .15 + u * .02); a.setXYZ(i + 10, x, y - .08, z + .17); } a.needsUpdate = true; m.scarf.geometry.computeVertexNormals();
    if (c.slide > .12 && c.v > 6 && !m.ghost) { const bx = c.x - Math.cos(c.th) * 1.1, bz = c.z - Math.sin(c.th) * 1.1; if (Math.random() < dt * 20) puff(bx, m.y + .3, bz, Math.cos(c.th) * c.v * .25, Math.sin(c.th) * c.v * .25, .09 + c.slide * .12, '#ffffff'); for (const s of [-1, 1]) { O.position.set(bx - Math.sin(c.th) * s * .8, m.y + .055, bz + Math.cos(c.th) * s * .8); O.rotation.set(0, -(c.th + m.yaw), 0); O.scale.set(clamp(c.v * dt * 1.15, .3, 1), 1, 1); O.updateMatrix(); if (!off) { marks.setMatrixAt(mk = (mk + 1) % MK, O.matrix); marks.count = Math.max(marks.count, mk + 1); marks.instanceMatrix.needsUpdate = true; } } }
    if (off && c.v > 5 && !m.ghost && Math.random() < dt * 26) puff(c.x - Math.cos(c.th), m.y + .3, c.z - Math.sin(c.th), Math.cos(c.th) * c.v * .3, Math.sin(c.th) * c.v * .3, .2, W.q.ground[Math.random() * 4 | 0]); }
  function fx(dt, time) { for (let i = 0; i < LN; i++) { const p = LP[i]; if (p.t > 0) { p.t -= dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.vy -= 2.4 * dt; const s = p.s * Math.max(0, Math.sin(Math.max(0, p.t) / .7 * Math.PI * .85)); O.position.set(p.x, p.y, p.z); O.rotation.set(p.t * 5, p.t * 3, 0); O.scale.setScalar(Math.max(1e-4, s)); } else O.scale.setScalar(1e-4); O.updateMatrix(); lint.setMatrixAt(i, O.matrix); } lint.instanceMatrix.needsUpdate = true; wakeTex.offset.x = (time * 1.6) % 1; }
  // ---- カメラ ----
  const cams = [0, 1].map(() => ({ c: new THREE.PerspectiveCamera(60, 1, .3, 700), th: null, d: 7, fov: 62, sh: 0, p: new V3() }));
  function chase(k, c, dt, asp, o = {}) { const q = cams[k], T = W.T, v = c.v; if (q.th == null || o.snap) { q.th = c.th; q.y = at(T, c.s).y; } q.th += wrapA(c.th - q.th) * Math.min(1, dt * 5.5); const gy = at(T, c.s).y; q.y += (gy - q.y) * Math.min(1, dt * 8);
    const sp = Math.min(1, v / 30), d = 6.9 - (RM ? 0 : sp * .9) + (asp > 1 ? .4 : 0), h = (asp < 1 ? 3.9 : 3.35) - sp * .35; const hf = RM ? 58 : 54 + sp * 15, vf = Math.min(84, 2 * Math.atan(Math.tan(hf * Math.PI / 360) / Math.max(asp, .72)) * 57.3 * (asp < 1 ? .98 : 1)); q.fov += (Math.max(vf, 46 + sp * 10) - q.fov) * (o.snap ? 1 : Math.min(1, dt * 4)); q.c.fov = q.fov; q.c.aspect = asp;
    q.sh = Math.max(q.sh * (1 - dt * 6), RM ? 0 : (c.hit || 0) * .3 + (c.off ? .05 : 0) * sp); const s = q.sh, cx = Math.cos(q.th), cz = Math.sin(q.th); q.c.position.set(c.x - cx * d + (Math.random() - .5) * s, q.y + h + (Math.random() - .5) * s, c.z - cz * d + (Math.random() - .5) * s); const la = at(T, c.s + 9), up = new V3(0, 1, 0); q.c.up.copy(up); q.c.lookAt(c.x + cx * 7, (q.y + la.y) / 2 + .75, c.z + cz * 7); if (o.flip) q.c.rotateZ(Math.PI); if (!RM && !o.flip) q.c.rotateZ(-(c.lat || 0) * .0025); q.c.updateProjectionMatrix(); return q.c; }
  let dem = { t: 0, k: 0, i: 0 }; function cine(c, dt, asp) { const q = cams[0], T = W.T; dem.t -= dt; if (dem.t <= 0) { dem.t = 6; dem.k = (dem.k + 1) % 3; dem.s = c.s + 26; dem.sd = -dem.sd || 1; dem.a = Math.random() * .6; } const y = at(T, c.s).y; let px, py, pz; if (dem.k === 1 && !RM) { const p = at(T, dem.s, dem.sd * (T.W / 2 + 2.6)); px = p.x; py = p.y + 1.5; pz = p.z; } else { const a = c.th + (dem.k ? Math.PI * .82 : Math.PI + .5) * dem.sd + (6 - dem.t) * .05, d = dem.k ? 6.6 : 8; px = c.x + Math.cos(a) * d; pz = c.z + Math.sin(a) * d; py = y + 2.1 + dem.a; } if (dem.t > 5.9 || dem.k === 1) q.p.set(px, py, pz); else q.p.lerp(new V3(px, py, pz), Math.min(1, dt * 6)); q.c.position.copy(q.p); q.c.up.set(0, 1, 0); q.c.lookAt(c.x, y + (asp < 1 ? .2 : .7), c.z); q.c.fov = asp < 1 ? 58 : 46; q.c.aspect = asp; q.c.updateProjectionMatrix(); q.th = null; return q.c; }
  // ---- 描く ----
  let q2 = 0, w0 = 0, h0 = 0; const Q = small ? [1.6, 1.25, 1, .8] : [1.6, 1.2, 1, .8]; function lod() { const sh = q2 < 3; if (R.shadowMap.enabled !== sh) { R.shadowMap.enabled = sh; scene.traverse(o => { if (o.material) o.material.needsUpdate = true; }); } for (const c of cars) c.blob.visible = !sh; } R.shadowMap.enabled = true;
  function size(w, h) { w0 = w; h0 = h; R.setPixelRatio(Math.min(devicePixelRatio || 1, 2) > 1 ? Math.min(devicePixelRatio, Q[q2]) : Math.min(1, Q[q2])); R.setSize(w, h, false); }
  const D = new V3(); function draw(views, dt, time) { R.setScissorTest(true); R.clear(); for (const v of views) { const [x, y, w, h] = v.r, c = v.c, f = v.focus, d = W.q.dir; sun.target.position.set(f.x + Math.cos(f.th) * 14, at(W.T, f.s).y, f.z + Math.sin(f.th) * 14); sun.position.set(sun.target.position.x + d[0], sun.target.position.y + d[1], sun.target.position.z + d[2]);
      const k = clamp((f.v - 15) / 16, 0, 1); wind.material.opacity = RM ? 0 : k * (f.draft > .1 ? .75 : .42); wind.visible = wind.material.opacity > .01; if (wind.visible) { const a = wg.attributes.position.array, cx = Math.cos(f.th), cz = Math.sin(f.th); for (let i = 0; i < WN; i++) { const p = WP[i]; const rel = p.x == null ? -99 : (p.x - f.x) * cx + (p.z - f.z) * cz; if (rel < -8 || rel > 60) { const s = 14 + Math.random() * 34, n = (Math.random() < .5 ? -1 : 1) * (2.6 + Math.random() * 7); p.x = f.x + cx * s - cz * n; p.z = f.z + cz * s + cx * n; p.y = at(W.T, f.s).y + .5 + Math.random() * 5; } const L = 1.2 + k * 2.4; a.set([p.x, p.y, p.z, p.x + cx * L, p.y, p.z + cz * L], i * 6); } wg.attributes.position.needsUpdate = true; }
      R.setViewport(x, y, w, h); R.setScissor(x, y, w, h); if (v.pre) v.pre(); R.render(scene, c); } }
  return { load, setCars, cars, ghosts, pose, fx, chase, cine, draw, size, R, scene, get W() { return W; }, slow() { if (q2 < 3) { q2++; lod(); size(w0, h0); } return q2; }, quality(n) { q2 = n; lod(); size(w0, h0); }, get q() { return q2; }, resetCam() { cams.forEach(c => c.th = null); }, puff, cams };
}
"""

GAME = r"""
// ===== 遊びの流れ・画面・音 =====
const $ = id => document.getElementById(id), { at, clamp, wrapA } = Core, LAPS = 2, KEY = 'simulab:race-game:v1', RM = matchMedia('(prefers-reduced-motion:reduce)').matches;
const TR = COURSES.map(Core.buildTrack), LV = __LV__, CF = (ci, lv, k, day, car) => ({ f: LV[lv].f + COURSES[ci].adj[lv] + LV[lv].day * COURSES[ci].dw * day - LV[lv].st * k + (!lv && COURSES[ci].cb ? COURSES[ci].cb[car] : 0), sg: LV[lv].sg, ease: LV[lv].ease }), LVN = ['やさしい', 'ふつう', 'むずかしい'], CC = ['#c93a2c', '#9fb4c8', '#e2a52f', '#1f8f8a'], fmt = t => { const m = Math.floor(t / 60), s = t - m * 60; return m + ':' + (s < 10 ? '0' : '') + s.toFixed(2); }, kmh = v => Math.round(v * 3.6);
let sv = { best: {}, btn: {}, set: {} }; try { const j = JSON.parse(localStorage.getItem(KEY) || '{}'); if (j && typeof j === 'object') for (const k of ['best', 'btn', 'set']) if (j[k] && typeof j[k] === 'object') sv[k] = j[k]; } catch (e) { }
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(sv)); } catch (e) { } };
const pick = (v, n, d) => Number.isInteger(v) && v >= 0 && v < n ? v : d;
const S = { mode: 'cpu', course: pick(sv.set.course, 3, 0), lv: pick(sv.set.lv, 3, 0), ctl: pick(sv.set.ctl, 3, 0), car: pick(sv.set.car, 4, 0), line: sv.set.line !== false, flip: sv.set.flip !== false, phase: 'menu', t: 0, seed: 1, friend: null, bot: 0, paused: false };
const keep = () => { sv.set = { course: S.course, lv: S.lv, ctl: S.ctl, car: S.car, line: S.line, flip: S.flip }; save(); };
const touchy = () => matchMedia('(pointer:coarse)').matches || innerWidth < 768;
let W3 = null, all = [], hum = [], drv = [], ghost = null, last = null, slowmo = 1;

// ---- 音（はじめは消してある） ----
const A = { on: false, c: null }; function audio() { if (A.c) return; const X = window.AudioContext || window.webkitAudioContext; if (!X) return; const c = A.c = new X(); A.g = c.createGain(); A.g.gain.value = .5; A.g.connect(c.destination); A.o = c.createOscillator(); A.o.type = 'sawtooth'; A.f = c.createBiquadFilter(); A.f.type = 'lowpass'; A.eg = c.createGain(); A.eg.gain.value = 0; A.l = c.createOscillator(); A.l.type = 'square'; A.lg = c.createGain(); A.lg.gain.value = 0; A.l.connect(A.lg); A.lg.connect(A.eg.gain); A.o.connect(A.f); A.f.connect(A.eg); A.eg.connect(A.g); A.o.start(); A.l.start();
  const b = c.createBuffer(1, c.sampleRate, c.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; A.nb = b; A.n = c.createBufferSource(); A.n.buffer = b; A.n.loop = true; A.nf = c.createBiquadFilter(); A.nf.type = 'bandpass'; A.nf.frequency.value = 900; A.nf.Q.value = 1.2; A.ng = c.createGain(); A.ng.gain.value = 0; A.n.connect(A.nf); A.nf.connect(A.ng); A.ng.connect(A.g); A.n.start(); }
const tone = (f, d = .12, ty = 'triangle', v = .3, w = 0, f2) => { if (!A.on || !A.c) return; const t = A.c.currentTime + w, o = A.c.createOscillator(), g = A.c.createGain(); o.type = ty; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + d); g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(.001, t + d); o.connect(g); g.connect(A.g); o.start(t); o.stop(t + d + .02); };
function hum2(c) { if (!A.c) return; const t = A.c.currentTime, live = A.on && !S.paused && c && (S.phase === 'race' || S.phase === 'count'); A.o.frequency.setTargetAtTime(live ? 46 + c.v * 5.2 : 40, t, .06); A.l.frequency.setTargetAtTime(live ? 7 + c.v * 1.1 : 6, t, .06); A.f.frequency.setTargetAtTime(live ? 320 + c.v * 34 : 200, t, .06); A.eg.gain.setTargetAtTime(live ? .05 : 0, t, .08); A.lg.gain.setTargetAtTime(live ? .035 : 0, t, .08); A.ng.gain.setTargetAtTime(live ? Math.min(.3, c.slide * .8 + (c.off ? .1 : 0) + c.draft * .16) : 0, t, .05); A.nf.frequency.setTargetAtTime(live && c.slide > .05 ? 1500 : 600, t, .05); }
$('bSnd').onclick = () => { audio(); A.on = !A.on; if (A.c && A.on) A.c.resume(); $('bSnd').textContent = A.on ? '音 入' : '音 切'; $('bSnd').setAttribute('aria-pressed', A.on); tone(660, .1); };

// ---- そうさ ----
const inp = [0, 1].map(() => ({ pad: 0, held: false, br: false, th: false, kl: 0, kr: 0, kb: 0, kt: 0 }));
function buildPads(k) { const el = $('ctl' + k); el.innerHTML = ''; const pad = document.createElement('div'); pad.className = 'rg-pad'; pad.setAttribute('role', 'slider'); pad.setAttribute('aria-label', (k ? '2人目の' : '') + 'ハンドル。左右におす'); pad.setAttribute('aria-valuenow', '0'); const kn = document.createElement('i'); pad.append(kn); const I = inp[k]; I.kn = kn; const set = e => { const r = pad.getBoundingClientRect(); let u = (e.clientX - r.left - r.width / 2) / (r.width * .34); if (k && S.flip) u = -u; u = clamp(u, -1, 1); I.pad = Math.abs(u) < .08 ? 0 : u; };
  pad.addEventListener('pointerdown', e => { e.preventDefault(); I.held = true; try { pad.setPointerCapture(e.pointerId); } catch (x) { } set(e); }); pad.addEventListener('pointermove', e => { if (I.held) set(e); }); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) pad.addEventListener(n, () => { I.held = false; I.pad = 0; });
  const mk = (cls, txt, key) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'rg-pb ' + cls; b.textContent = txt; b.addEventListener('pointerdown', e => { e.preventDefault(); I[key] = true; b.classList.add('on'); try { b.setPointerCapture(e.pointerId); } catch (x) { } }); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(n, () => { I[key] = false; b.classList.remove('on'); }); return b; };
  el.append(pad); if (S.ctl >= 1) el.append(mk('', 'ブレーキ', 'br')); if (S.ctl === 2) el.append(mk('th', 'アクセル', 'th')); el.classList.toggle('flip', !!k && S.flip); I.held = I.br = I.th = false; I.pad = 0; }
const KM = { ArrowLeft: [0, 'kl'], ArrowRight: [0, 'kr'], ArrowUp: [0, 'kt'], ArrowDown: [0, 'kb'], a: [1, 'kl'], d: [1, 'kr'], w: [1, 'kt'], s: [1, 'kb'] };
addEventListener('keydown', e => { if (/^(TEXTAREA|INPUT|SELECT)$/.test(document.activeElement.tagName) && document.activeElement.type !== 'checkbox') return; const m = KM[e.key.length === 1 ? e.key.toLowerCase() : e.key]; if (m && S.phase !== 'menu' && S.phase !== 'done') { inp[S.mode === 'two' ? m[0] : 0][m[1]] = 1; e.preventDefault(); } if (e.key === 'Escape' && (S.phase === 'race')) pause(!S.paused); });
addEventListener('keyup', e => { const m = KM[e.key.length === 1 ? e.key.toLowerCase() : e.key]; if (m) { inp[0][m[1]] = 0; inp[1][m[1]] = 0; if (inp[m[0]]) inp[m[0]][m[1]] = 0; } });
addEventListener('blur', () => inp.forEach(i => { i.kl = i.kr = i.kb = i.kt = 0; i.held = i.br = i.th = false; i.pad = 0; }));
const AS = [.55, .35, 0];
function control(h) { const I = inp[h.k], c = h.c, T = TR[S.course], o = h.o; o.u = I.held ? I.pad : (I.kr - I.kl) * .8; o.as = AS[S.ctl]; if (S.ctl === 0) Core.autoSpeed(T, h.pr, c, o); else { const b = I.br || I.kb; o.br = b ? 1 : 0; o.thr = b ? 0 : S.ctl === 1 ? 1 : I.th || I.kt ? 1 : 0; } if (I.kn) { const v = clamp(o.u, -1, 1); if (I.kv !== v) { I.kv = v; I.kn.style.transform = `translateX(${v * (I.kn.parentNode.clientWidth * .34)}px) rotate(${v * 70}deg)`; } } return o; }

// ---- 画面の数字 ----
function mkHud(k) { const e = $('hud' + k); e.innerHTML = '<div class="hd-tape"></div><div class="hd-rank"></div><div class="hd-time"></div><div class="hd-chip"></div><div class="hd-dr"></div><canvas class="hd-g" width="208" height="156"></canvas><div class="hd-v"></div>'; const q = s => e.querySelector(s), H = { e, tape: q('.hd-tape'), rank: q('.hd-rank'), time: q('.hd-time'), chip: q('.hd-chip'), dr: q('.hd-dr'), g: q('canvas').getContext('2d'), v: q('.hd-v'), t: 0, m: [] }; const list = all.concat(ghost ? [ghost.c] : []); for (const c of list) { const i = document.createElement('i'); i.style.backgroundColor = c === (ghost && ghost.c) ? '#bfe6ff' : CC[c.type]; if (hum[k] && c === hum[k].c) i.className = 'me'; H.tape.append(i); H.m.push([i, c]); } return H; }
const rankOf = c => 1 + all.filter(o => o !== c && (o.done && c.done ? o.done < c.done : o.done ? true : c.done ? false : o.s > c.s)).length;
function chip(H, txt, cls) { H.chip.textContent = txt; H.chip.className = 'hd-chip on ' + cls; clearTimeout(H.ct); H.ct = setTimeout(() => H.chip.className = 'hd-chip ' + cls, 1500); }
function hud(h, dt) { const H = h.H, c = h.c, T = TR[S.course], tot = T.L * LAPS; for (const [i, q] of H.m) i.style.left = (2.5 + clamp(q.s / tot, 0, 1) * 95) + '%'; H.t -= dt; if (H.t <= 0) { H.t = .08; const lap = clamp(Math.floor(c.s / T.L) + 1, 1, LAPS), r = rankOf(c); H.rank.innerHTML = (S.mode === 'two' ? `<em>${h.k + 1}人目</em>` : '') + (all.length > 1 ? `<b>${r}</b>位 / ${all.length}台` : `<b>${lap}</b>周目 / ${LAPS}周`); let s = all.length > 1 ? lap + '周目 / ' + LAPS + '周' : ''; if (ghost && S.phase === 'race' && c.s > 5) { const d = S.t - Core.timeAt(ghost.r, c.s); s = ghost.who + 'より ' + Math.abs(d).toFixed(2) + '秒 ' + (d < 0 ? 'まえ' : 'うしろ'); } H.time.innerHTML = fmt(c.done || S.t) + '<small>' + s + '</small>'; H.v.innerHTML = kmh(c.v) + '<small>km/時</small>'; const dr = c.draft > .08; H.dr.classList.toggle('on', dr); if (dr) H.dr.innerHTML = '空気のていこう <b>−' + Math.round(c.draft * 100) + '%</b>';
    const g = H.g, u = clamp(c.use, 0, 1.5); H.u = (H.u || 0) + (u - (H.u || 0)) * .6; g.clearRect(0, 0, 208, 156); g.lineCap = 'round'; const arc = (a, b, col, w) => { g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.arc(104, 100, 78, Math.PI * (.85 + a * 1.3 / 1.5), Math.PI * (.85 + b * 1.3 / 1.5)); g.stroke(); }; arc(0, 1.5, 'rgba(40,20,10,.55)', 22); arc(1, 1.5, 'rgba(230,80,50,.55)', 14); if (H.u > .02) arc(0, H.u, H.u > 1.02 ? '#ff5b3a' : H.u > .75 ? '#ffd24a' : '#9fe08a', 14); g.fillStyle = '#fff'; g.font = 'bold 21px sans-serif'; g.textAlign = 'center'; g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 4; g.fillText(H.u > 1.02 ? 'すべり中' : 'グリップ', 104, 52); g.shadowBlur = 0; } }

// ---- カーブごとの採点（理想のタイムとの差） ----
function cornerWatch(h) { const T = TR[S.course], c = h.c, s = ((c.s % T.L) + T.L) % T.L; if (h.cn) { const w = h.cn, d = ((s - w.e) % T.L + T.L) % T.L; if (d < 60) { const t = S.t - w.t, i = w.i0, j = Math.floor(s / T.ds) % T.N, tt = h.pr[1].t, ideal = (((tt[j] - tt[i]) + tt[T.N]) % tt[T.N]) / (S.ctl ? .97 : .9), df = t - ideal; h.cn = null; const sl = c.st.slide - w.sl, of = c.st.off - w.of; h.cs.push(df); if (of > .15) chip(h.H, '外へ ふくらんだ！ +' + df.toFixed(1) + '秒', 'bad'), tone(150, .2, 'sine', .3); else if (df < .12) { h.good++; chip(h.H, 'ぴったりの 道すじ！', 'good'); [784, 988, 1319].forEach((f, k) => tone(f, .13, 'triangle', .22, k * .06)); } else if (df < .4) { h.good++; chip(h.H, 'いい線！ +' + df.toFixed(2) + '秒', 'good'); tone(880, .12, 'triangle', .22); } else if (sl > .5) chip(h.H, '切りすぎて すべった +' + df.toFixed(1) + '秒', 'bad'); else if (df < .9) chip(h.H, 'おしい +' + df.toFixed(1) + '秒', ''); else chip(h.H, '外→内→外で 速くなる', ''); } }
  else for (const k of T.corners) { const a = (k.a - 14 + T.N) % T.N * T.ds, d = ((s - a) % T.L + T.L) % T.L; if (d < 4 && h.lc !== k.id + '/' + Math.floor(c.s / T.L)) { h.lc = k.id + '/' + Math.floor(c.s / T.L); h.cn = { t: S.t, i0: Math.floor(s / T.ds) % T.N, e: (k.b + 12) % T.N * T.ds, sl: c.st.slide, of: c.st.off }; break; } } }

// ---- レースの準備 ----
function human(k, type, s, n) { const T = TR[S.course], c = Core.newCar(T, type, s, n); return { k, c, o: { u: 0, thr: 1, br: 0, as: 0 }, pr: [Core.profile(T, T.zero, c.c), Core.profile(T, T.line, c.c)], rec: { s: [], n: [] }, cs: [], good: 0 }; }
function setup(mode) { const T = TR[S.course], R = Core.rng(S.seed = (Math.random() * 1e9) | 0); all = []; hum = []; drv = []; ghost = null; const slot = i => [-6 - 6 * i, i % 2 ? 2.5 : -2.5]; let oth = [0, 1, 2, 3].filter(x => x !== S.car || mode === 'demo'); oth.sort(() => R() - .5); const day = R() * 2 - 1; const cpu = (type, i, lv, rank) => { const c = Core.newCar(T, type, ...slot(i)); all.push(c); drv.push([c, Core.driver(T, c, { ...CF(S.course, lv, rank, day, S.car), seed: S.seed + i })]); };
  if (mode === 'demo') for (let i = 0; i < 4; i++) cpu(oth[i], i, 1, 3 - i); if (mode === 'cpu') { for (let i = 0; i < 3; i++) cpu(oth[i], i, S.lv, 2 - i); hum.push(human(0, S.car, ...slot(3))); }
  if (mode === 'two') { cpu(oth[1], 0, S.lv, 1); cpu(oth[2], 1, S.lv, 0); hum.push(human(0, S.car, ...slot(3)), human(1, oth[0], ...slot(2))); } if (mode === 'ghost') { hum.push(human(0, S.car, slot(3)[0], -2.5)); let r = S.friend && S.friend.course === S.course ? S.friend : null, who = '友だち'; if (!r) { const b = sv.best[S.course]; r = b && Core.decode(b.code, TR, LAPS); who = 'ベスト'; if (r && r.course !== S.course) r = null; } if (r) { const c = Core.newCar(T, r.car, r.s[0], r.n[0]); c.ghost = true; ghost = { r, c, who }; } }
  for (const h of hum) all.push(h.c); if (W3) { W3.load(S.course); W3.setCars(all.map(c => c.type), ghost ? ghost.c.type : null); W3.W.guide.visible = S.line && mode !== 'demo'; W3.resetCam(); } S.t = 0; acc = 0; }
function ghostPose(t) { if (!ghost) return; const T = TR[S.course], c = ghost.c, p = Core.play(ghost.r, t), q = Core.play(ghost.r, t + .12), a = at(T, p.s, p.n), b = at(T, q.s, q.n); c.x = a.x; c.z = a.z; c.s = p.s; c.n = p.n; c.v = Math.max(0, p.v); const d = Math.hypot(b.x - a.x, b.z - a.z); const th = d > .1 ? Math.atan2(b.z - a.z, b.x - a.x) : a.th; c.lat = clamp(wrapA(th - c.th) * 40, -9, 9); c.th = th; c.i = a.i; }
function start(mode = S.mode) { S.mode = mode; setup(mode); S.phase = 'count'; S.ct = 0; S.cn = 0; S.paused = false; $('rgMenu').hidden = true; $('rgOver').hidden = true; hum.forEach(h => h.c.me = 1); $('bPause').hidden = false; $('bPause').textContent = 'とめる'; $('bFull').hidden = touchy(); const st = $('rgStage'); st.classList.remove('menu'); st.classList.toggle('two', mode === 'two'); const cEl = $('rgCount'); cEl.className = 'rg-count'; cEl.querySelectorAll('i').forEach(i => i.className = ''); cEl.hidden = false; const two = mode === 'two', tp = touchy(); $('ctl0').hidden = !tp; $('ctl1').hidden = !(tp && two); inp.forEach((_, k) => buildPads(k)); if (tp) full(true); layout(); hum.forEach((h, k) => { h.H = mkHud(k); $('hud' + k).hidden = false; }); $('hud1').hidden = !two; hint(); if (!tp) $('rgStage').scrollIntoView({ block: 'center', behavior: RM ? 'auto' : 'smooth' }); }
function full(on) { $('rgStage').classList.toggle('full', on); document.documentElement.classList.toggle('rg-lock', on); $('bFull').textContent = on ? 'とじる' : '大きく'; layout(); }
$('bFull').onclick = () => { const on = !$('rgStage').classList.contains('full'); if (!on && (S.phase === 'race' || S.phase === 'count') && touchy()) menu(); full(on); };
function pause(v) { if (S.phase !== 'race' && v) return; S.paused = v; $('bPause').textContent = v ? 'つづける' : 'とめる'; const o = $('rgOver'); if (v) { o.innerHTML = '<div class="rg-card"><h3>ひとやすみ</h3><p class="t">' + fmt(S.t) + '</p><button type="button" class="btn btn-primary" data-a="go">つづける</button><div class="two"><button type="button" class="btn btn-ghost" data-a="re">はじめから</button><button type="button" class="btn btn-ghost" data-a="menu">やめる</button></div></div>'; o.hidden = false; } else o.hidden = true; }
$('bPause').onclick = () => pause(!S.paused);
function menu() { S.phase = 'menu'; S.paused = false; $('rgStage').classList.add('menu'); $('rgStage').classList.remove('two'); for (const k of ['ctl0', 'ctl1', 'hud0', 'hud1', 'rgCount', 'rgOver']) $(k).hidden = true; $('bPause').hidden = true; $('bFull').hidden = false; $('rgMenu').hidden = false; setup('demo'); for (let i = 0; i < 700; i++) sim(); paint(); layout(); }
const ACT = { go: () => pause(false), re: () => start(S.mode), menu: () => { full(false); menu(); }, send: () => send(), next: () => { S.lv = Math.min(2, S.lv + 1); keep(); paint(); start('cpu'); }, nextc: () => { S.course = (S.course + 1) % 3; S.friend = null; keep(); paint(); start(S.mode); } };
$('rgOver').addEventListener('click', e => { const b = e.target.closest('[data-a]'); if (b) ACT[b.dataset.a](); });

// ---- 1コマ進める ----
function sim() { const T = TR[S.course], D = Core.DT, tot = T.L * LAPS; for (const [c, d] of drv) { const i = d(all, S.t); if (c.done) { i.thr *= .6; if (c.v > 14) { i.thr = 0; i.br = .3; } } Core.step(T, c, i, all); }
  for (const h of hum) { const c = h.c; if (!c.done && Math.abs(S.t - h.rec.s.length * Core.HS) < D * .6) { h.rec.s.push(c.s); h.rec.n.push(c.n); } let o = S.bot || c.done ? (h.bd || (h.bd = Core.driver(T, c, { f: S.bot || .7, sg: .03, seed: S.seed + 50 + h.k })))(all, S.t) : control(h); if (c.done && c.v > 13) { o.thr = 0; o.br = .4; } const ps = c.s, pr = h.rk; Core.step(T, c, o, all); if (S.phase === 'race' && !c.done) { cornerWatch(h); if (Math.floor(c.s / T.L) === 1 && Math.floor(ps / T.L) === 0) { h.lap = S.t; chip(h.H, 'あと1周！ ' + fmt(S.t), ''); tone(988, .15); tone(1319, .2, 'triangle', .3, .12); } } }
  Core.collide(all); S.t += D; if (S.phase === 'menu') return; for (const c of all) if (!c.done && c.s >= tot) { c.done = S.t - (c.s - tot) / Math.max(c.v, 1); const h = hum.find(h => h.c === c); if (h) finish(h); } }
function finish(h) { const c = h.c; h.rank = rankOf(c); const m = Math.floor(c.done / Core.HS) + 1; while (h.rec.s.length > m) { h.rec.s.pop(); h.rec.n.pop(); } h.code = Core.encode({ course: S.course, car: c.type, mode: S.ctl, t: c.done, s: h.rec.s, n: h.rec.n }); [523, 659, 784, 1047].forEach((f, i) => tone(f, .22, 'triangle', .3, i * .11)); chip(h.H, 'ゴール！ ' + h.rank + '位', 'good'); if (hum.every(x => x.c.done)) { S.phase = 'end'; S.end = 1.5; } }
const url = code => 'https://shimulabo.com/sims/race-game/#r=' + code;
function result() { S.phase = 'done'; $('bPause').hidden = true; const h = hum[0], c = h.c, T = TR[S.course], o = $('rgOver'), b = sv.best[S.course], old = b && b.t; let isNew = false; const best = S.mode === 'two' ? null : h; if (best && !S.bot && (!old || c.done < old)) { sv.best[S.course] = { t: +c.done.toFixed(3), code: h.code, car: c.type }; isNew = true; } let won = false; if (S.mode === 'cpu' && h.rank === 1 && !S.bot) { const k = S.course + '-' + S.lv; won = !sv.btn[k]; sv.btn[k] = 1; } save(); last = { code: h.code, t: c.done, rank: h.rank, mode: S.mode, course: S.course, lv: S.lv };
  let top, li = '', tip; const row = (a, b) => li += `<li><span>${a}</span><b>${b}</b></li>`; if (S.mode === 'two') { const [a, d] = hum, w = a.c.done < d.c.done ? 1 : 2; top = `<h3>${COURSES[S.course].name}</h3><div class="big">${w}人目の 勝ち！</div>`; row('1人目（' + a.c.c.name + '）', fmt(a.c.done)); row('2人目（' + d.c.c.name + '）', fmt(d.c.done)); row('タイムの差', Math.abs(a.c.done - d.c.done).toFixed(2) + '秒'); row('いい線で曲がれた数', a.good + '回 と ' + d.good + '回'); }
  else { const gd = ghost ? c.done - ghost.r.t : 0; top = S.mode === 'ghost' ? `<h3>${COURSES[S.course].name}・タイム対戦</h3><div class="big">${!ghost ? 'ゴール！' : gd < 0 ? (ghost.who === '友だち' ? '友だちに 勝った！' : 'ベスト更新！') : 'あと ' + gd.toFixed(2) + '秒'}</div>` : `<h3>${COURSES[S.course].name}・${LVN[S.lv]}</h3><div class="big">${h.rank}位${h.rank === 1 ? '！' : ''}</div>`; if (S.mode === 'ghost' && ghost) row(ghost.who + 'の タイム', fmt(ghost.r.t)); if (S.mode === 'cpu') { const f = all.filter(x => x !== c && x.done).sort((a, b) => a.done - b.done)[0]; row(h.rank === 1 ? 'ボタン' : '1位との差', h.rank === 1 ? (won ? 'あたらしく ぬいつけた！' : 'もう持っている') : (c.done - f.done).toFixed(2) + '秒'); } row('いい線で曲がれたカーブ', h.good + ' / ' + h.cs.length); row('いちばん速いとき', kmh(c.st.vmax) + 'km/時'); row('すべっていた時間', c.st.slide.toFixed(1) + '秒'); if (S.mode === 'cpu') row('スリップストリーム', c.st.draft.toFixed(1) + '秒'); }
  const s = c.st; tip = s.off > 2 ? 'コースの外では、グリップがへって、おそくなります。カーブの前で、早めに外がわへよっておくと、ふくらみにくくなります。' : s.slide > 9 ? 'ハンドルを切りすぎると、タイヤがすべってスピードが落ちます。グリップの輪が赤になる手前が、いちばん速いところです。' : h.good / Math.max(1, h.cs.length) < .5 ? '青とオレンジの糸をなぞってみましょう。外→内→外と走ると、カーブがゆるくなって、速いまま曲がれます。' : S.ctl === 0 ? 'とてもいい線です。そうさを「左右＋ブレーキ」にすると、もっと限界の近くまで攻められます。' : S.mode === 'cpu' && s.draft < 3 ? '前の車の すぐうしろに出る点線の帯に入ると、空気のていこうがへります。まっすぐで入って、横から ぬきましょう。' : 'いい走りです。つぎは、ブレーキを1つ分だけおそくしてみましょう。';
  o.innerHTML = `<div class="rg-card">${top}${S.mode === 'two' ? '' : `<p class="t" style="margin:2px 0 0">${fmt(c.done)}<small>${old ? 'これまでのベスト ' + fmt(old) : 'はじめての記録'}</small></p>${isNew ? '<span class="new">自己ベスト！</span>' : ''}`}<ul>${li}</ul>${S.mode === 'two' ? '' : `<p class="tip">${tip}</p>`}<button type="button" class="btn btn-primary" data-a="re">もう1回</button>${S.mode === 'two' ? '' : `<button type="button" class="btn btn-ghost" data-a="send">この走りを 友だちに送る</button>`}<div class="two">${S.mode === 'cpu' && h.rank === 1 && S.lv < 2 ? '<button type="button" class="btn btn-ghost" data-a="next">つぎの強さへ</button>' : '<button type="button" class="btn btn-ghost" data-a="nextc">つぎのコース</button>'}<button type="button" class="btn btn-ghost" data-a="menu">メニュー</button></div></div>`; o.hidden = false; $('ctl0').hidden = $('ctl1').hidden = true; if (!RM && (S.mode === 'cpu' ? h.rank === 1 : S.mode === 'two' || isNew)) for (let i = 0; i < 22; i++) { const b = document.createElement('i'); b.className = 'rg-fall'; b.style.cssText = `left:${Math.random() * 100}%;background-color:${CC[i % 4]};animation-delay:${Math.random() * 1.1}s;animation-duration:${1.7 + Math.random() * 1.4}s;width:${16 + i % 4 * 5}px;height:${16 + i % 4 * 5}px`; o.append(b); } showCode(); paint(); }

// ---- あいことば ----
function showCode() { if (!last) return; const u = url(last.code); $('codeOut').value = u; $('codeInfo').textContent = COURSES[last.course].name + '・' + fmt(last.t) + '（リンクの長さ ' + u.length + '文字）'; $('bSend').disabled = $('bCopy').disabled = false; }
const inviteText = () => 'ぬいばこレース「' + COURSES[last.course].name + '」を ' + fmt(last.t) + ' で走ったよ。わたしのゴーストに勝てる？';
async function copy(t) { try { await navigator.clipboard.writeText(t); return true; } catch (e) { const x = document.createElement('textarea'); x.value = t; x.style.cssText = 'position:fixed;opacity:0'; document.body.append(x); x.select(); let ok = false; try { ok = document.execCommand('copy'); } catch (z) { } x.remove(); return ok; } }
async function send() { if (!last) return; const u = url(last.code), b = document.querySelector('.rg-card [data-a=send]'), say = s => { $('codeInfo').textContent = s; if (b) b.textContent = s; }; if (navigator.share && touchy()) { try { await navigator.share({ title: 'ぬいばこレース', text: inviteText(), url: u }); return; } catch (e) { if (e && e.name === 'AbortError') return; } } say(await copy(inviteText() + '\n' + u) ? 'リンクをコピーしました。はりつけて送ろう' : 'コピーできませんでした。下の文字を長おしでコピーしてください'); }
$('bSend').onclick = send; $('bCopy').onclick = async () => { const ok = await copy(url(last.code)); $('bCopy').textContent = ok ? 'コピーしました' : 'コピーできませんでした'; setTimeout(() => $('bCopy').textContent = 'リンクをコピー', 1600); };
function accept(str, quiet) { const r = Core.decode(str, TR, LAPS); if (!r) { if (!quiet) $('codeMsg').textContent = 'あいことばを読みとれませんでした。文字がぜんぶ入っているか、たしかめてください。'; return false; } S.friend = r; S.course = r.course; S.mode = 'ghost'; if (r.mode !== S.ctl) { /* そうさは自分でえらぶ */ } $('codeMsg').textContent = '友だちの記録：' + COURSES[r.course].name + '・' + fmt(r.t) + '（' + Core.CARS[r.car].name + '）'; if (S.phase === 'menu' || S.phase === 'done') { full(false); menu(); } else paint(); return true; }
$('bLoad').onclick = () => { if (accept($('codeIn').value)) start('ghost'); };
function readHash() { const m = location.hash.match(/^#r=(.*)$/); if (!m) return; if (!accept(m[1])) { $('codeMsg').textContent = 'リンクのあいことばが、こわれているようです。もう一度、送ってもらってください。'; if (S.phase === 'menu') $('mSub').textContent = '友だちのリンクが読めませんでした。ふつうのレースは遊べます。'; } }
addEventListener('hashchange', readHash);

// ---- えらぶ所 ----
function thumb(T, i) { const c = [['#7f9f5c', '#efe2c6', '#c4442b'], ['#3a5580', '#d3a673', '#fff3d8'], ['#33386c', '#8a3f5c', '#f0d08a']][i], p = T.x.filter((_, k) => k % 6 === 0).map((x, k) => x.toFixed(0) + ',' + T.z[k * 6].toFixed(0)).join(' '), sl = (T.def.slick || []).map(s => { let q = ''; for (let k = Math.round(s[0] * T.N); k < s[1] * T.N; k += 4) q += T.x[k].toFixed(0) + ',' + T.z[k].toFixed(0) + ' '; return `<polyline points="${q}" fill="none" stroke="#f3dc98" stroke-width="13"/>`; }).join(''); return `<svg viewBox="-150 -112 300 224" aria-hidden="true"><rect x="-150" y="-112" width="300" height="224" fill="${c[0]}"/><polygon points="${p}" transform="translate(3 5)" fill="none" stroke="rgba(0,0,0,.28)" stroke-width="20" stroke-linejoin="round"/><polygon points="${p}" fill="none" stroke="${c[1]}" stroke-width="19" stroke-linejoin="round"/>${sl}<polygon points="${p}" fill="none" stroke="${c[2]}" stroke-width="2" stroke-dasharray="7 6"/><path d="M${T.x[0]} ${T.z[0] - 11}v22" stroke="#fff" stroke-width="6"/></svg>`; }
const CD = ['グリップ強め。広くてはじめてに◎', 'ヘアピンと坂。ブレーキがだいじ', '金色のサテンは、すべりやすい'], MH = ['アクセルとブレーキは、おまかせ。いい線を走るほど、速く走れます。', 'アクセルは自動。カーブの前で、自分でブレーキ。', 'アシストなし。上手になると、いちばん速く走れます。'];
$('rgCourses').innerHTML = COURSES.map((c, i) => `<button type="button" data-v="${i}">${thumb(TR[i], i)}<b>${c.name}</b><small>${CD[i]}</small><small class="bst"></small><span class="rg-bts"><i></i><i></i><i></i></span></button>`).join('');
$('rgCars').innerHTML = Core.CARS.map((c, i) => `<button type="button" data-v="${i}"><img alt="" id="ci${i}"><b>${c.name}</b><small>${c.memo}</small><span>グリップ<u style="--w:${(c.mu - .85) / .25 * 100}%"></u></span><span>出だし<u style="--w:${(c.P / c.m - 55) / 28 * 100}%"></u></span><span>重さ<u style="--w:${(c.m - 110) / 1.8}%"></u></span></button>`).join('');
function paint() { const seg = (id, v) => $(id).querySelectorAll('button').forEach(b => { const on = +b.dataset.v === v; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); seg('rgCourses', S.course); seg('rgCars', S.car); seg('sLv', S.lv); seg('sMode', S.ctl); document.querySelectorAll('.rg-quick button').forEach(b => b.classList.toggle('on', b.dataset.m === S.mode)); $('modeHint').textContent = MH[S.ctl]; $('cLine').checked = S.line; $('cFlip').checked = S.flip; let n = 0; $('rgCourses').querySelectorAll('button').forEach((b, i) => { const t = sv.best[i]; b.querySelector('.bst').textContent = t && t.t > 0 ? 'ベスト ' + fmt(+t.t) : 'まだ記録なし'; b.querySelectorAll('i').forEach((e, k) => { const on = !!sv.btn[i + '-' + k]; n += on; e.className = on ? 'on' : ''; e.style.background = on ? ['#5fa8a0', '#c4442b', '#e2a52f'][k] : ''; e.title = LVN[k]; }); }); $('btnCnt').textContent = 'いま ' + n + 'こ。'; $('mTitle').textContent = COURSES[S.course].name; const f = S.friend && S.friend.course === S.course && S.mode === 'ghost', b = sv.best[S.course]; $('mSub').textContent = f ? '友だちからの ちょうせん！ ' + fmt(S.friend.t) + ' に勝てる？' : S.mode === 'cpu' ? 'CPU ' + LVN[S.lv] + '・4台・' + LAPS + '周' : S.mode === 'two' ? '1台の画面で ふたり＋CPU 2台・' + LAPS + '周' : b ? '自分のベスト ' + fmt(+b.t) + ' のゴーストと走る' : 'まず1回走ると、ゴーストが生まれます'; $('rgGo').textContent = f ? 'ちょうせんする' : 'スタート'; hint(); }
function hint() { $('rgHint').innerHTML = touchy() ? 'ハンドルのボタンを、親指で左右におすだけ。遠くまでおすほど、大きく曲がります。' : S.mode === 'two' ? '1人目 <kbd>←</kbd> <kbd>→</kbd>' + (S.ctl ? ' <kbd>↓</kbd>ブレーキ' : '') + '　2人目 <kbd>A</kbd> <kbd>D</kbd>' + (S.ctl ? ' <kbd>S</kbd>ブレーキ' : '') + (S.ctl === 2 ? '　アクセルは <kbd>↑</kbd> と <kbd>W</kbd>' : '') : '<kbd>←</kbd> <kbd>→</kbd> で曲がる' + (S.ctl ? '　<kbd>↓</kbd> ブレーキ' : '') + (S.ctl === 2 ? '　<kbd>↑</kbd> アクセル' : '') + '　<kbd>Esc</kbd> 一時停止'; }
const seg = (id, f) => $(id).addEventListener('click', e => { const b = e.target.closest('button'); if (b) f(+b.dataset.v); }); const re = () => { keep(); if (S.phase === 'menu' || S.phase === 'done') menu(); else paint(); };
seg('rgCourses', v => { S.course = v; if (S.friend && S.friend.course !== v) S.friend = null; re(); }); seg('rgCars', v => { S.car = v; keep(); paint(); }); seg('sLv', v => { S.lv = v; keep(); paint(); }); seg('sMode', v => { S.ctl = v; keep(); paint(); }); $('cLine').onchange = e => { S.line = e.target.checked; keep(); }; $('cFlip').onchange = e => { S.flip = e.target.checked; keep(); };
document.querySelector('.rg-quick').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { S.mode = b.dataset.m; paint(); } }); $('rgGo').onclick = () => start(S.mode); $('rgStage').addEventListener('click', e => { if (S.phase === 'menu' && !e.target.closest('button')) start(S.mode); });

// ---- 画面の大きさと、2画面 ----
let VW = 0, VH = 0, rects = []; function layout() { const v = $('rgView'), w = v.clientWidth, h = v.clientHeight; if (!w || !h) return; const two = S.mode === 'two' && S.phase !== 'menu'; if ((w !== VW || h !== VH) && W3) W3.size(w, h); VW = w; VH = h; const side = two && w > h * 1.15; rects = !two ? [[0, 0, w, h]] : side ? [[Math.ceil(w / 2) + 1, 0, Math.floor(w / 2) - 1, h], [0, 0, Math.floor(w / 2) - 1, h]] : [[0, 0, w, Math.floor(h / 2) - 1], [0, Math.ceil(h / 2) + 1, w, Math.floor(h / 2) - 1]]; S.side = side; $('rgStage').classList.toggle('side', side); rects.forEach((r, k) => { const e = $('hud' + k); e.style.cssText = `left:${r[0]}px;width:${r[2]}px;height:${r[3]}px;bottom:${r[1]}px`; e.classList.toggle('flip', k === 1 && S.flip && !side && touchy()); }); }
new ResizeObserver(layout).observe($('rgView'));
let seen = true; new IntersectionObserver(e => seen = e[0].isIntersecting).observe($('rgStage')); document.addEventListener('visibilitychange', () => { if (document.hidden && S.phase === 'race' && !S.paused) pause(true); });
let lt = 0, acc = 0, slowT = 0, slowN = 0, clock = 0;
function frame(now) { requestAnimationFrame(frame); let dt = Math.min(.1, (now - lt) / 1000 || 0); lt = now; if (!seen || !W3 || document.hidden) return; if (!S.lock) { slowT += dt; if (++slowN >= 50) { if (slowT / slowN > .027 && !S.paused) W3.slow(); slowT = slowN = 0; } } if (S.paused) return; tick(dt); }
function tick(dt) { clock += dt; if (S.phase === 'count') { S.ct += dt; const n = Math.floor(S.ct / .75), e = $('rgCount'); if (n > S.cn && n <= 3) { S.cn = n; e.children[n - 1].className = 'on'; tone(520, .09, 'square', .16); tone(2100, .03, 'square', .08); } if (S.ct > 3 * .75 + .6) { S.phase = 'race'; e.classList.add('go'); e.querySelector('b').textContent = 'スタート！'; tone(1040, .4, 'triangle', .35); setTimeout(() => e.hidden = true, 700); } } else if (S.phase !== 'count') { acc += dt; let n = 0; while (acc >= Core.DT && n++ < 14) { sim(); acc -= Core.DT; } if (n >= 14) acc = 0; }
  if (S.phase === 'end' && (S.end -= dt) <= 0) result(); if (S.nd) return; ghostPose(S.phase === 'count' ? 0 : S.t); all.forEach((c, i) => W3.pose(W3.cars[i], c, dt, clock)); if (ghost) { W3.pose(W3.ghosts[0], ghost.c, dt, clock); const d = ghost.c.s - hum[0].c.s; W3.ghosts[0].fade(S.phase === 'count' ? .4 : clamp((d + 1.2) / 5, 0, 1) * .5); } W3.fx(dt, clock); const views = S.phase === 'menu' ? [{ r: rects[0], c: W3.cine(all[3], dt, VW / VH), focus: all[3] }] : hum.map((h, k) => { const r = rects[k] || rects[0]; return { r, c: W3.chase(k, h.c, dt, r[2] / r[3], { flip: k === 1 && S.flip && !S.side && touchy(), snap: S.phase === 'count' && S.ct < .1 }), focus: h.c, pre: () => W3.cars.forEach((m, i) => { const o = all[i], d = o.s - h.c.s, on = o !== h.c && d > 0 && d < 34 && o.v > 9; m.wake.visible = on; if (on) m.wake.material.opacity = clamp(1.1 - d / 34, 0, .8) * clamp(o.v / 16, 0, 1); }) }; }); if (S.phase === 'menu') W3.cars.forEach(m => m.wake.visible = false); W3.draw(views, dt, clock); for (const h of hum) if (h.H) hud(h, dt); hum2(hum[0] && hum[0].c); }

// ---- 実験 ----
const lc = $('labCv'), lx = lc.getContext('2d'), LCOL = ['#c4442b', '#1b4a63', '#e2a52f', '#7c3f8c'], LN3 = ['まん中', '外→内→外', 'ずっと内がわ']; let runs = [], lab = { line: 0 }, la = 0;
const lget = () => ({ mu: +$('lMu').value, v: +$('lV').value / 3.6, m: +$('lM').value, line: lab.line });
function labDraw(t) { const r = lc.getBoundingClientRect(), d = Math.min(2, devicePixelRatio || 1), w = r.width, h = r.height; if (!w) return; if (lc.width !== Math.round(w * d)) { lc.width = Math.round(w * d); lc.height = Math.round(h * d); } const g = lx, L = Core.LAB; g.setTransform(d, 0, 0, d, 0, 0); g.fillStyle = '#7f9f5c'; g.fillRect(0, 0, w, h); g.save(); g.globalAlpha = .13; const rn = Core.rng(4); g.strokeStyle = '#fff'; for (let i = 0; i < 700; i++) { const x = rn() * w, y = rn() * h, a = rn() * 7; g.strokeStyle = rn() < .5 ? '#fff' : '#234'; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * 8, y + Math.sin(a) * 8); g.stroke(); } g.restore(); const k = Math.min(w / 72, h / 68), ox = w / 2 + 4 * k - (w > 500 ? 0 : 0), oy = h / 2 + 0 * k, X = x => ox + (x - 0) * k, Y = z => oy + (z + 0) * k; const RW = L.w + 5; const path = (R) => { g.beginPath(); g.moveTo(X(-60), Y(-R)); g.lineTo(X(0), Y(-R)); g.arc(X(0), Y(0), R * k, -Math.PI / 2, 0); g.lineTo(X(R), Y(60)); };
  g.lineCap = 'butt'; g.save(); g.translate(3, 6); path(L.r); g.strokeStyle = 'rgba(30,20,10,.32)'; g.lineWidth = RW * k + 5; g.stroke(); g.restore(); path(L.r); g.strokeStyle = '#c4442b'; g.lineWidth = RW * k + 5; g.stroke(); g.setLineDash([6, 6]); g.strokeStyle = '#f6ecd6'; g.stroke(); g.setLineDash([]); path(L.r); g.strokeStyle = '#efe2c6'; g.lineWidth = RW * k; g.stroke(); path(L.r); g.setLineDash([9, 8]); g.strokeStyle = 'rgba(196,68,43,.4)'; g.lineWidth = 1.5; g.stroke(); g.setLineDash([]);
  // ねらう線
  const p = Core.labPath(lab.line), rI = lab.line === 1 ? L.r + L.w / 2 : L.r - p.n, zc = -rI + p.R, xc = rI - p.R; g.beginPath(); g.moveTo(X(-60), Y(-rI)); g.lineTo(X(xc), Y(-rI)); g.arc(X(xc), Y(zc), p.R * k, -Math.PI / 2, 0); g.lineTo(X(rI), Y(60)); g.setLineDash([3, 6]); g.strokeStyle = 'rgba(20,24,29,.55)'; g.lineWidth = 2; g.stroke(); g.setLineDash([]);
  g.font = 'bold 13px sans-serif'; g.fillStyle = '#fff'; g.textAlign = 'left'; g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 3; g.fillText('まん中の線の半径 r = ' + L.r + ' m', 12, h - 30); g.fillText('ねらう線の半径 r = ' + p.R.toFixed(1) + ' m', 12, h - 12); g.shadowBlur = 0;
  runs.forEach((q, i) => { const T = q.r.tr, lim = t == null || i < runs.length - q0 ? 1e9 : t; g.strokeStyle = LCOL[q.c]; g.lineWidth = 4; g.lineJoin = 'round'; g.beginPath(); let e = T[0], pe = T[0]; for (const a of T) { if ((a[3] || 0) > lim) break; g.lineTo(X(a[0]), Y(a[1])); pe = e; e = a; } g.stroke(); const a = Math.atan2(e[1] - pe[1], e[0] - pe[0]); g.save(); g.translate(X(e[0]), Y(e[1])); g.rotate(a); g.fillStyle = 'rgba(0,0,0,.3)'; g.fillRect(-9, -3, 20, 13); g.fillStyle = LCOL[q.c]; g.beginPath(); g.roundRect(-11, -6.5, 22, 13, 4); g.fill(); g.fillStyle = '#c58a4e'; g.fillRect(-13, -7.5, 4, 15); g.fillRect(8, -7.5, 4, 15); g.fillStyle = '#f4ead2'; for (const s of [-1, 1]) for (const b of [-6, 5]) { g.beginPath(); g.arc(b, s * 8, 3, 0, 7); g.fill(); } g.restore(); }); }
let q0 = 1; function labAnim() { cancelAnimationFrame(la); const t0 = performance.now(), mx = Math.max(...runs.slice(-q0).map(q => q.r.t)); if (RM) { labDraw(null); return; } (function f() { const t = (performance.now() - t0) / 1000 * 1.6; labDraw(t); if (t < mx) la = requestAnimationFrame(f); else labDraw(null); })(); }
let lci = 0; function labRun(o) { const r = Core.lab(o); runs.push({ o, r, c: lci++ % 4 }); if (runs.length > 4) runs.shift(); labTbl(); return r; }
function labTbl() { $('labT').innerHTML = runs.length ? runs.map(q => `<tr><td><i style="background:${LCOL[q.c]}"></i></td><td>${LN3[q.o.line]}・μ${q.o.mu.toFixed(2)}・${kmh(q.o.v)}km/時・${q.o.m}kg</td><td><b>${q.r.gone ? '—' : q.r.t.toFixed(2) + '秒'}</b></td><td>${q.r.gone ? '—' : kmh(q.r.vOut) + 'km/時'}</td><td>${q.r.out > 2.5 || q.r.gone ? 'コースの外へ' : q.r.slid > .1 ? '外へ ' + 'ふくらんだ' : 'まがれた'}</td></tr>`).join('') : '<tr><td colspan="5">まだ走っていません。</td></tr>'; }
function labUi() { const o = lget(), p = Core.labPath(o.line), v = Math.sqrt(o.mu * Core.g * p.R); $('vMu').textContent = o.mu.toFixed(2) + (o.mu < .5 ? '（つるつる）' : o.mu > 1.15 ? '（とても強い）' : ''); $('vV').textContent = kmh(o.v) + ' km/時'; $('vM').textContent = o.m + ' kg'; $('labLine').querySelectorAll('button').forEach(b => b.classList.toggle('on', +b.dataset.v === lab.line)); $('labLim').innerHTML = `この条件で曲がれる限界は <b>v＝√(μ×g×r)＝√(${o.mu.toFixed(2)}×9.8×${p.R.toFixed(1)})＝${v.toFixed(1)}m/秒（${kmh(v)}km/時）</b>。いまの速さは${o.v > v * 1.005 ? '<b style="color:#c4442b">限界をこえています</b>' : '限界の' + Math.round(o.v / v * 100) + '%'}です。重さは、式に入っていません。`; labDraw(null); }
for (const i of ['lMu', 'lV', 'lM']) $(i).oninput = labUi; seg('labLine', v => { lab.line = v; labUi(); }); $('labGo').onclick = () => { labRun(lget()); q0 = 1; labAnim(); }; $('lab3').onclick = () => { runs = []; lci = 0; for (const line of [0, 1, 2]) labRun({ ...lget(), line }); q0 = 3; labAnim(); }; $('labClr').onclick = () => { runs = []; lci = 0; labTbl(); labUi(); };
let lrw = 0; new ResizeObserver(() => { if (lc.clientWidth !== lrw) { lrw = lc.clientWidth; labDraw(null); } }).observe(lc);

// ---- シェア ----
const shareText = () => last ? 'ぬいばこレース「' + COURSES[last.course].name + '」' + fmt(last.t) + (last.mode === 'cpu' ? '・CPU' + LVN[last.lv] + 'で' + last.rank + '位' : '') + '｜レースゲーム' : '布と糸の世界を走る、ぬいばこレース。友だちのゴーストとも対戦できます｜レースゲーム';
$('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(last ? url(last.code) : 'https://shimulabo.com/sims/race-game/') + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener')); $('copyBtn').addEventListener('click', async () => { const b = $('copyBtn'); b.textContent = await copy(shareText() + '\n' + (last ? url(last.code) : 'https://shimulabo.com/sims/race-game/')) ? 'コピーしました' : 'コピーできませんでした'; setTimeout(() => b.textContent = '結果をコピー', 1600); });

// ---- テスト用：絵なしでレースを最後まで回す ----
function autoRace(ci, lv, pol, seed = 1) { const T = TR[ci], R = Core.rng(seed), pt = Math.floor(R() * 4), oth = [0, 1, 2, 3].filter(x => x !== pt), cs = [0, 1, 2].map(i => Core.newCar(T, oth[i], -6 - 6 * i, i % 2 ? 2.5 : -2.5)), me = Core.newCar(T, pt, -24, 2.5); cs.push(me); me.me = 1; const day = Core.rng(seed * 101 + 7)() * 2 - 1, dr = cs.slice(0, 3).map((c, i) => Core.driver(T, c, { ...CF(ci, lv, 2 - i, day, pt), seed: seed * 7 + i })), pr = [Core.profile(T, T.zero, me.c), Core.profile(T, T.line, me.c)], bot = pol.f ? Core.driver(T, me, { f: pol.f, sg: pol.sg, seed: seed * 13 }) : null; let t = 0, q = [], u = 0, cl = 0; const o = {}, rec = { s: [], n: [] };
  while (!me.done && t < 200) { if (Math.abs(t - rec.s.length * .5) < Core.DT * .6) { rec.s.push(me.s); rec.n.push(me.n); } cs.forEach((c, i) => { if (c !== me) return Core.step(T, c, dr[i](cs, t), cs); if (bot) return Core.step(T, c, bot(cs, t), cs); q.push(c.n - (pol.line ? T.line[(c.i + 12) % T.N] : 0) + wrapA(c.th - T.th[c.i]) * c.v * .5); const e = q.length > pol.delay * 120 ? q.shift() : 0; u = Math.abs(e) > pol.dead ? -Math.sign(e) : 0; if (R() < pol.err / 120) cl = .5; if (cl > 0) { cl -= Core.DT; u = -u || 1; } Core.autoSpeed(T, pr, c, o); o.u = u * pol.amp; o.as = AS[0]; Core.step(T, c, o, cs); }); Core.collide(cs); t += Core.DT; for (const c of cs) if (!c.done && c.s >= LAPS * T.L) c.done = t - (c.s - LAPS * T.L) / Math.max(1, c.v); }
  const rank = 1 + cs.filter(c => c !== me && c.done && c.done < (me.done || 1e9)).length, T1 = me.done || t; rec.s.length = rec.n.length = Math.min(rec.s.length, Math.floor(T1 / .5) + 1); return { t: T1, rank, code: Core.encode({ course: ci, car: pt, mode: 0, t: T1, s: rec.s, n: rec.n }), rec }; }
window.__t = { Core, TR, S, autoRace, POL: { novice: { delay: .25, dead: 2.2, amp: .6, err: .1 }, hands: { delay: .1, dead: 99, amp: 0, err: 0 }, trace: { delay: .15, dead: .6, amp: .5, err: 0, line: 1 }, mid: { f: .9, sg: .05 }, good: { f: .96, sg: .03 } }, start, menu, tick, accept, labRun, labAnim, showCode, get W3() { return W3; }, get all() { return all; }, get hum() { return hum; }, get ghost() { return ghost; }, get last() { return last; }, get state() { const h = hum[0]; return { phase: S.phase, mode: S.mode, t: +S.t.toFixed(2), s: h && +h.c.s.toFixed(1), v: h && kmh(h.c.v), n: h && +h.c.n.toFixed(2), rank: h && rankOf(h.c), good: h && h.good, st: h && h.c.st, q: W3 && W3.q, calls: W3 && W3.R.info.render.calls, tris: W3 && W3.R.info.render.triangles }; } };

// ---- はじめる ----
paint(); labUi(); labRun({ mu: 1, v: 48 / 3.6, m: 200, line: 0 }); labRun({ mu: 1, v: 62 / 3.6, m: 200, line: 0 }); labDraw(null);
$('rgStage').classList.add('menu');
try { W3 = makeWorld(THREE, $('rgCv'), TR, RM); VW = 0; menu(); carPics(); layout(); tick(.016); $('rgLoad').remove(); readHash(); lt = performance.now(); requestAnimationFrame(frame); } catch (e) { console.warn(e); W3 = null; $('rgLoad').textContent = 'この端末では、3Dのレースを表示できませんでした。下の「実験」は使えます。'; $('rgMenu').hidden = true; }
// 乗り物の写真を、その場で撮る
function carPics() { const R = W3.R, w = 300, h = 200, sc = new THREE.Scene(); sc.background = new THREE.Color(0xeadcc0); sc.environment = W3.scene.environment; sc.add(new THREE.HemisphereLight(0xffffff, 0xb59a78, 1.4)); const d = new THREE.DirectionalLight(0xfff2dc, 2.4); d.position.set(4, 8, 5); sc.add(d); const cam = new THREE.PerspectiveCamera(30, 1.5, .1, 50); cam.position.set(6.4, 3.5, 6.6); cam.lookAt(0, 1.2, 0); const tg = $('rgCv'), pr = R.getPixelRatio(); R.setPixelRatio(1); R.setSize(w, h, false); R.setScissorTest(false); R.setViewport(0, 0, w, h); W3.cars.slice().forEach(c => { const p = c.G.parent, pos = c.G.position.clone(), rot = c.G.rotation.clone(); c.G.position.set(0, 0, 0); c.G.rotation.set(0, 0, 0); c.wake.visible = false; c.blob.visible = true; sc.add(c.G); R.clear(); R.render(sc, cam); $('ci' + c.type).src = tg.toDataURL('image/jpeg', .85); p.add(c.G); c.G.position.copy(pos); c.G.rotation.copy(rot); c.blob.visible = false; }); R.setPixelRatio(pr); W3.size(VW, VH); }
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
    js = CORE + COURSES + VIEW + GAME.replace("__LV__", json.dumps(LV))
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
    <link rel="modulepreload" href="../../assets/three/three.module.js">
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
    <p class="rg-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
  </div>
{BODY}
  <article class="article">
    <p class="rg-note" style="font-weight:400">{esc(NOTE)}</p>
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
import * as THREE from '../../assets/three/three.module.js';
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
