# -*- coding: utf-8 -*-
"""自分だけの自習室を作るシミュレーター（2026-12-02・リクエスト「自分だけの自習室を作る」）
   sims/jibun-jishushitsu/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_jibun_jishushitsu.py"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "jibun-jishushitsu"
NAME = "自分だけの自習室を作るシミュレーター"
CAT = "学生・勉強"
TITLE = "自分だけの自習室を作る｜集中しやすい部屋づくりシミュレーター（勉強タイマーつき）｜シミュラボ"
DESC = ("つくえ・いす・スタンドライト・本だな・窓・ねこなどを置いて、ななめ上から見た「自分だけの自習室」を作るシミュレーター。"
        "かべの色、明かりの色と明るさ、室温、音、ちらかり具合、スマホの置き場所を変えると「集中しやすさ」のめやすが変わります。作った部屋は25分＋5分の勉強タイマーとしてそのまま使えます。")
OG_T = "自分だけの自習室を作る 集中しやすい部屋づくりシミュレーター"
OG_D = "家具と明かりを選んで自習室をデザイン。集中しやすさのめやすが見られて、そのまま勉強タイマーになる。"
H1 = "自分だけの自習室を作る<br>集中しやすい部屋づくりシミュレーター"
LEAD = ("つくえ・ライト・本だな・窓・ねこなどを置いて、ななめ上から見た「自分だけの自習室」を作りましょう。"
        "できた部屋はそのまま勉強タイマーになり、明るさ・温度・音・ちらかり・スマホの場所から「集中しやすさ」のめやすも見られます。")
NOTE = "💌 このシミュレーターは、リクエスト「自分だけの自習室を作る」から作りました。集中しやすさは目安です。自分に合う環境は人それぞれなので、いろいろ試してみてください。"

FAQ = [
    ("どうやって遊びますか？", "まず「図書館風」「カフェ風」などのテーマをえらぶか、「おまかせ」をおします。次に「置くもの」のボタンで家具を置いたり外したりして、「部屋の設定」でかべの色や明かり、室温などを変えます。部屋の中の家具をタップすると、種類が変わったり、ライトがついたり消えたりします。"),
    ("「集中しやすさ」の点数は、どうやって決めていますか？", "明るさ・温度・音・ちらかり・スマホの場所・姿勢の6つに点数をつけて、合計しています。明るさと温度は、学校の教室の基準（文部科学省）と、家での勉強・読書の明るさのめやす（JIS）をもとにしています。音・ちらかり・スマホ・姿勢は、決まった基準がないので、このシミュレーターの中だけの点数です。人によって合う環境はちがうので、点数はめやすとして見てください。"),
    ("タイマーは、画面を閉じても動きますか？", "ページを開いたままなら、ほかのタブを見ていても時間は進みます。ページを閉じたり、読みこみ直したりすると、タイマーは止まります。「今日の合計」はこのブラウザの中に保存されるので、読みこみ直しても残ります。"),
    ("作った部屋は、どこに保存されますか？", "このブラウザの中（ローカルストレージ）だけに保存されます。サーバーには送られません。保存できるのは6部屋までです。ブラウザの記録を消したり、別の端末で開いたりすると、保存した部屋は見えなくなります。"),
]
REL = [("benkyo-time", "⏰", "勉強時間シミュレーター"), ("jibun-shokubutsu", "🌱", "自分だけの植物を作って育てる"), ("heya-chirakaru", "🧦", "部屋はなぜ勝手に散らかる？ エントロピーシミュレーター")]

ARTICLE = """
<h2>集中しやすい部屋のポイント（明るさ・温度・音・ちらかり・スマホ）</h2>
<p>「この部屋なら必ず集中できる」という正解はありません。ただ、明るさや温度には、国や規格が出している「めやす」があります。このシミュレーターのメーターは、そのめやすを使っています。</p>
<ul>
<li><b>明るさ</b>：家で勉強や読書をするときの手元の明るさは、750ルクスがめやすとされています（JISの照明の基準）。学校の教室は、300ルクスが下限で、500ルクス以上が望ましいとされています（文部科学省「学校環境衛生基準」）。部屋の明かりだけで足りないときは、スタンドライトを足すと手元が明るくなります。</li>
<li><b>温度</b>：学校の教室は、18℃以上・28℃以下が望ましいとされています（同じく学校環境衛生基準）。湿度は30％以上・80％以下が望ましいとされています。暑すぎず寒すぎず、がめやすです。</li>
<li><b>音</b>：学校の教室は、窓を閉めているときに50デシベル以下が望ましいとされています（同じ基準）。このシミュレーターでは、しずかなほど高い点にしています。ただ、雨の音やカフェのような音があるほうが落ち着く、という人もいます。</li>
<li><b>ちらかり</b>：つくえの上に物が多いと、目に入って気が散りやすいと言われています。今使うものだけを出しておくと、始めやすくなります。</li>
<li><b>スマホ</b>：スマホは、見えない所に置くと気が散りにくいと言われています。通知の音や光で、ついさわりたくなるからです。</li>
</ul>
<p>明かりの色（白っぽい色〜オレンジっぽい色）は、点数には入れていません。好みの色をえらんでください。</p>

<h2>メーターの点数のつけ方</h2>
<ul>
<li><b>明るさ（22点分）</b>：部屋の明かり・スタンドライト・窓からの光を足して、手元の明るさをおおよそのルクスで出しています。750ルクス以上で満点、300ルクスより暗いと大きく下がります。ルクスの数字は、このシミュレーターの中での計算で、本物の部屋をはかったものではありません。</li>
<li><b>温度（16点分）</b>：18〜28℃で満点。そこから外れるほど下がります。</li>
<li><b>音（16点分）</b>：しずか＞時計の音＞雨の音＞カフェ の順です。</li>
<li><b>ちらかり（14点分）</b>：すっきりしているほど高い点です。</li>
<li><b>スマホ（18点分）</b>：別の部屋＞引き出しの中＞つくえの上 の順です。</li>
<li><b>姿勢（14点分）</b>：つくえといすの両方があると満点です。</li>
</ul>

<h2>時間を区切って勉強する方法</h2>
<p>「25分勉強して、5分休む」をくり返すやり方は、<b>ポモドーロ・テクニック</b>と呼ばれています。イタリアのフランチェスコ・シリロさんが、1980年代、大学生のときに考えはじめた方法です。トマトの形をしたキッチンタイマーを使っていたので、イタリア語でトマトを意味する「ポモドーロ」という名前がつきました。</p>
<p>時間を区切ると、「とりあえず25分だけ」と始めやすくなります。ただし、ちょうどよい長さは人や教科によってちがいます。このシミュレーターのタイマーは時間を変えられるので、15分や40分などもためして、自分に合う長さをさがしてみてください。</p>

<h2>自分の部屋で今日からできること</h2>
<ul>
<li><b>つくえの上を、今使うものだけにする</b>：教科書・ノート・筆記用具だけを残して、ほかは引き出しや本だなへ。</li>
<li><b>手元を明るくする</b>：暗いと感じたら、スタンドライトを足すか、昼は窓の近くで勉強してみましょう。</li>
<li><b>スマホを置く場所を決める</b>：勉強のあいだは、引き出しの中や別の部屋に置いてみましょう。</li>
<li><b>暑い・寒いをがまんしない</b>：エアコンや上着で、すごしやすい温度にしましょう。</li>
<li><b>タイマーをかけて始める</b>：「25分だけ」と決めてスタート。終わったら5分、立って体をのばしましょう。</li>
</ul>
<p>このシミュレーターで作った部屋と、自分の本物の部屋をくらべて、まねできそうな所を1つだけ変えてみるのがおすすめです。</p>
"""

REFS = [
    '文部科学省「学校環境衛生基準」（平成21年文部科学省告示第60号・令和8年2月27日の一部改正を反映した版）第1 教室等の環境に係る学校環境衛生基準：温度18℃以上28℃以下、相対湿度30％以上80％以下、照度の下限300ルクス・500ルクス以上が望ましい、騒音レベルは窓を閉じているときLAeq50デシベル以下が望ましい <a href="https://www.mext.go.jp/content/20260324-mxt_kenshoku-100000613_03.pdf" target="_blank" rel="noopener">https://www.mext.go.jp/content/20260324-mxt_kenshoku-100000613_03.pdf</a>',
    'パナソニック「住宅の照明計画」に掲載の推奨照度の表（JIS Z 9125:2023）：書斎・子供部屋の「勉強、読書」は750ルクス <a href="https://www2.panasonic.biz/jp/lighting/plam/manual/plan/home/" target="_blank" rel="noopener">https://www2.panasonic.biz/jp/lighting/plam/manual/plan/home/</a>',
    'The Pomodoro® Technique 公式サイト（Francesco Cirillo） <a href="https://www.pomodorotechnique.com/" target="_blank" rel="noopener">https://www.pomodorotechnique.com/</a>',
    'Francesco Cirillo "The Pomodoro Technique"（Crown Currency, 2018）出版社の紹介ページ <a href="https://www.penguinrandomhouse.com/books/555557/the-pomodoro-technique-by-francesco-cirillo/" target="_blank" rel="noopener">https://www.penguinrandomhouse.com/books/555557/the-pomodoro-technique-by-francesco-cirillo/</a>',
]

STAGE = r"""
<style>
.jr-seg{display:flex;flex-wrap:wrap;gap:6px}
.seo-refs a{word-break:break-all;overflow-wrap:anywhere}
.jr-seg button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;color:var(--ink)}
.jr-seg button.on{background:#4f46e5;border-color:#4f46e5;color:#fff}
#jrWrap{position:relative;border-radius:16px;overflow:hidden;border:1px solid var(--line);background:#dfe6ef;margin-top:12px}
#jr{display:block;width:100%;aspect-ratio:680/580;cursor:pointer;touch-action:manipulation}
.jr-top{display:flex;justify-content:space-between;align-items:center;gap:8px;background:#1e293b;color:#fff;padding:7px 12px;font-size:12px;font-weight:700}
.jr-env{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.jr-badge{white-space:nowrap;flex:0 0 auto}
.jr-badge span{font-size:11px;font-weight:800;color:#c7d2fe;margin-right:5px}
.jr-badge b{font-size:19px;color:#fde68a;font-variant-numeric:tabular-nums;line-height:1}
.jr-tbar{background:#1e293b;padding:7px 12px 10px;color:#fff}
.jr-tbar div.r{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-size:12px;font-weight:800}
.jr-tbar div.r span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.jr-tbar div.r b{font-size:17px;font-variant-numeric:tabular-nums;letter-spacing:.03em}
.jr-tbar i{display:block;height:6px;border-radius:99px;background:rgba(255,255,255,.22);margin-top:5px;overflow:hidden}
.jr-tbar i u{display:block;height:100%;width:0;border-radius:99px;background:#fbbf24;text-decoration:none}
.jr-tbar.brk i u{background:#34d399}
.jr-msg{position:absolute;left:50%;bottom:54px;transform:translateX(-50%);background:rgba(15,23,42,.88);color:#fff;font-size:12.5px;font-weight:700;border-radius:12px;padding:6px 14px;max-width:92%;text-align:center;pointer-events:none;opacity:0;transition:opacity .3s;white-space:nowrap}
.jr-msg.show{opacity:1}
.jr-note{font-size:13.5px;color:var(--ink);background:#eef2ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700}
.jr-hint{font-size:13px;color:var(--ink-2);margin:0 0 8px}
.jr-timer{display:grid;grid-template-columns:auto 1fr;gap:10px 18px;align-items:center;margin-top:14px;background:#f8fafc;border:1px solid var(--line);border-radius:14px;padding:14px}
.jr-clock{text-align:center;min-width:132px}
.jr-clock b{display:block;font-size:40px;line-height:1;font-variant-numeric:tabular-nums;color:#1e293b;letter-spacing:.02em}
.jr-clock span{display:inline-block;margin-top:6px;font-size:12px;font-weight:800;color:#fff;background:#64748b;border-radius:999px;padding:3px 11px}
.jr-clock span.f{background:#d97706}.jr-clock span.b{background:#059669}
.jr-tbtn{display:flex;gap:8px;flex-wrap:wrap}
.jr-tbtn button{flex:1;min-width:92px;border:0;border-radius:12px;padding:12px 8px;font:inherit;font-size:14.5px;font-weight:800;cursor:pointer;background:#e2e8f0;color:#1e293b}
.jr-tbtn button.go{background:#4f46e5;color:#fff}
.jr-tset{grid-column:1/-1;display:grid;grid-template-columns:1fr 1fr;gap:6px 18px}
.jr-today{grid-column:1/-1;font-size:13px;font-weight:700;color:var(--ink-2);margin:0}
.jr-today b{color:#4f46e5;font-size:15px}
.jr-chips{display:grid;grid-template-columns:repeat(auto-fill,minmax(158px,1fr));gap:8px}
.jr-chip{display:flex;border:1.5px solid var(--line);border-radius:12px;overflow:hidden;background:#fff}
.jr-chip button{border:0;background:none;font:inherit;font-weight:800;cursor:pointer;color:var(--ink);padding:9px 8px;font-size:13px}
.jr-chip .tg{flex:1;text-align:left;white-space:nowrap}
.jr-chip .kd{border-left:1.5px solid var(--line);font-size:11.5px;color:#4338ca;background:#eef2ff;white-space:nowrap;max-width:96px;overflow:hidden;text-overflow:ellipsis}
.jr-chip.on{border-color:#4f46e5;box-shadow:0 0 0 2px #e0e7ff}
.jr-chip.on .tg{background:#4f46e5;color:#fff}
.jr-chip:not(.on) .tg{color:#64748b}
.jr-cols{display:grid;grid-template-columns:1fr 1fr;gap:6px 22px}
.jr-sw{display:flex;flex-wrap:wrap;gap:7px}
.jr-sw button{width:34px;height:34px;border-radius:50%;border:2px solid #fff;box-shadow:0 0 0 1.5px var(--line);cursor:pointer;padding:0}
.jr-sw button.on{box-shadow:0 0 0 3px #4f46e5}
#kTone{background:linear-gradient(90deg,#e8f2ff,#fff7e6,#ffbe70);border-radius:999px;height:10px}
.jr-meter{display:grid;grid-template-columns:auto 1fr;gap:6px 16px;align-items:center}
.jr-total{text-align:center;background:#eef2ff;border-radius:14px;padding:12px 18px}
.jr-total b{display:block;font-size:44px;line-height:1;color:#4f46e5;font-variant-numeric:tabular-nums}
.jr-total span{font-size:12px;font-weight:800;color:#475569}
.jr-big{height:14px;border-radius:99px;background:#e2e8f0;overflow:hidden}
.jr-big u{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#f97316,#facc15,#22c55e);text-decoration:none;transition:width .4s}
.jr-rows{grid-column:1/-1;display:grid;gap:8px;margin-top:6px}
.jr-row{display:grid;grid-template-columns:86px 1fr 34px;gap:4px 10px;align-items:center;font-size:13px}
.jr-row b{font-weight:800}
.jr-row i{display:block;height:8px;border-radius:99px;background:#e2e8f0;overflow:hidden}
.jr-row i u{display:block;height:100%;border-radius:99px;background:#6366f1;text-decoration:none;transition:width .4s}
.jr-row i u.lo{background:#f97316}.jr-row i u.mid{background:#eab308}
.jr-row em{font-style:normal;font-weight:800;text-align:right;font-variant-numeric:tabular-nums}
.jr-row p{grid-column:1/-1;margin:0;font-size:12.5px;color:var(--ink-2)}
.jr-name{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.jr-name input{flex:1;min-width:170px;border:1.5px solid var(--line);border-radius:10px;padding:9px 12px;font:inherit;font-size:15px;font-weight:800}
.jr-book{display:grid;grid-template-columns:repeat(auto-fill,minmax(132px,1fr));gap:10px;margin-top:10px}
.jr-card{border:1.5px solid var(--line);border-radius:12px;padding:6px;background:#fff;text-align:center}
.jr-card img{width:100%;height:auto;border-radius:8px;display:block}
.jr-card b{display:block;font-size:13.5px;margin-top:4px;word-break:break-all}
.jr-card span{display:block;font-size:11.5px;color:var(--ink-2)}
.jr-cbtn{display:flex;gap:4px;margin-top:6px}
.jr-cbtn button{flex:1;border:1px solid var(--line);background:#f8fafc;border-radius:8px;padding:6px 1px;font:inherit;font-size:12px;font-weight:800;cursor:pointer}
.jr-cbtn button[data-a=del]{flex:0 0 32px}
@media (max-width:640px){.jr-cols,.jr-tset{grid-template-columns:1fr}.jr-timer{grid-template-columns:1fr}.jr-clock b{font-size:44px}#jrWrap{margin-left:-16px;margin-right:-16px;border-radius:0;border-left:0;border-right:0}.jr-chips{grid-template-columns:1fr 1fr}.jr-chip{flex-direction:column}.jr-chip button{padding:9px 8px;font-size:12.5px}.jr-chip .kd{max-width:none;border-left:0;border-top:1.5px solid var(--line);text-align:left;padding:6px 8px}.jr-top{font-size:11px;padding:6px 9px}.jr-badge span{font-size:10px}.jr-meter{grid-template-columns:1fr}.jr-seg button{padding:8px 11px;font-size:13px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 style="margin:0 0 8px;font-size:18px;">① テーマをえらぶ</h2>
    <div class="jr-seg" id="jrPre">
      <button type="button" data-p="library">📚 図書館風</button><button type="button" data-p="cafe">☕ カフェ風</button><button type="button" data-p="base">🏕 ひみつ基地風</button><button type="button" data-p="minimal">◻ ミニマル</button><button type="button" data-p="random">🎲 おまかせ</button>
    </div>

    <div id="jrWrap">
      <div class="jr-top"><div class="jr-env" id="jrEnv"></div><div class="jr-badge"><span>集中しやすさ</span><b id="jrScore">0</b></div></div>
      <canvas id="jr" aria-label="ななめ上から見た自習室の絵。家具をタップすると種類が変わります"></canvas>
      <div class="jr-msg" id="jrMsg"></div>
      <div class="jr-tbar" id="jrBar"><div class="r"><span id="jrBarL">タイマー</span><b id="jrBarT">25:00</b></div><i><u id="jrBarF"></u></i></div>
    </div>
    <p class="jr-hint" style="margin-top:8px">部屋の中の家具をタップすると、種類が変わります。ライトはついたり消えたり、カーテンは開いたり閉じたりします。</p>

    <div class="jr-timer">
      <div class="jr-clock"><b id="tmT">25:00</b><span id="tmM">じゅんび中</span></div>
      <div class="jr-tbtn"><button type="button" class="go" id="tmGo">▶ スタート</button><button type="button" id="tmPause">⏸ 一時停止</button><button type="button" id="tmReset">↺ リセット</button></div>
      <div class="jr-tset">
        <div class="field"><label>集中する時間 <span class="hint">（<b id="vFocus"></b>）</span></label><input type="range" id="kFocus" min="5" max="60" step="5" value="25"></div>
        <div class="field"><label>休けいの時間 <span class="hint">（<b id="vBreak"></b>）</span></label><input type="range" id="kBreak" min="1" max="15" step="1" value="5"></div>
      </div>
      <p class="jr-today">今日の合計：<b id="tmToday">0分</b>　／　終わった回数：<b id="tmDone">0</b>回</p>
    </div>

    <h2 style="margin:20px 0 6px;font-size:18px;">② 置くもの</h2>
    <p class="jr-hint">左のボタンで置く・外す、右の小さなボタンで種類を切りかえます。</p>
    <div class="jr-chips" id="jrChips"></div>
    <div class="field" style="margin-top:12px"><label>📱 スマホの置き場所</label><div class="jr-seg" id="jrPhone"></div></div>

    <h2 style="margin:20px 0 10px;font-size:18px;">③ 部屋の設定</h2>
    <div class="jr-cols">
      <div class="field"><label>かべの色</label><div class="jr-sw" id="jrWall"></div></div>
      <div class="field"><label>ゆかの種類</label><div class="jr-seg" id="jrFloor"></div></div>
      <div class="field"><label>窓の外</label><div class="jr-seg" id="jrTod"></div></div>
      <div class="field"><label>音 <span class="hint">（絵と表示だけで、実際の音は出ません）</span></label><div class="jr-seg" id="jrSound"></div></div>
      <div class="field"><label>💡 部屋の明るさ <span class="hint">（<b id="vBright"></b>）</span></label><input type="range" id="kBright" min="0" max="100" step="5"></div>
      <div class="field"><label>明かりの色 <span class="hint">（<b id="vTone"></b>）</span></label><input type="range" id="kTone" min="0" max="100" step="5"></div>
      <div class="field"><label>🌡 室温 <span class="hint">（<b id="vTemp"></b>）</span></label><input type="range" id="kTemp" min="10" max="34" step="1"></div>
      <div class="field"><label>つくえの上のちらかり <span class="hint">（<b id="vMess"></b>）</span></label><input type="range" id="kMess" min="0" max="3" step="1"></div>
    </div>

    <h2 style="margin:20px 0 10px;font-size:18px;">④ 集中しやすさメーター（めやす）</h2>
    <div class="jr-meter">
      <div class="jr-total"><b id="mTotal">0</b><span>100点中</span></div>
      <div><div class="jr-big"><u id="mBig"></u></div><p class="jr-hint" style="margin:8px 0 0" id="mLux"></p></div>
      <div class="jr-rows" id="mRows"></div>
    </div>
    <p class="jr-note" style="font-weight:400">このメーターは、学校の教室の基準や照明の規格など、一般に言われる目安にもとづく「めやす」です。人によって合う環境はちがいます。点数が低くても、自分が集中できるなら、それがあなたに合った部屋です。</p>

    <h2 style="margin:20px 0 6px;font-size:18px;">⑤ 部屋を保存する</h2>
    <p class="jr-hint">名前をつけて6部屋まで保存できます（このブラウザの中だけ）。</p>
    <div class="jr-name">
      <input id="jrName" type="text" maxlength="16" aria-label="部屋の名前" placeholder="部屋の名前">
      <button class="btn btn-primary" id="jrSave" type="button" style="width:auto;padding:10px 16px;">💾 この部屋を保存</button>
    </div>
    <p class="jr-hint" id="jrBookEmpty" style="margin-top:10px">まだ何も保存されていません。</p>
    <div class="jr-book" id="jrBook"></div>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で自習室をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  const $ = id => document.getElementById(id);
  const cv = $('jr'), ctx = cv.getContext('2d'), dk = document.createElement('canvas'), dx = dk.getContext('2d');
  const W = 680, HH = 580, OX = 340, OY = 226, TW = 64, TH = 32, ZH = 64, RW = 5, RD = 5, RH = 3.2, TAU = Math.PI * 2;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, k) => a + (b - a) * k;
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  let sc = 1, T = 0;

  // ---------- 置けるもの・設定 ----------
  const ITEMS = [
    ['desk', '📝', 'つくえ', ['まっすぐ', 'L字', 'ひきだしつき']],
    ['chair', '🪑', 'いす', ['木のいす', 'キャスターつき']],
    ['lamp', '💡', 'スタンドライト', ['赤', '黄', '青緑']],
    ['shelf', '📚', '本だな', ['高い', '低い']],
    ['clock', '🕒', '時計', ['まる', 'しかく']],
    ['plant', '🪴', '観葉植物', ['大きな葉', 'サボテン']],
    ['window', '🪟', '窓とカーテン', ['開ける', '閉める']],
    ['rug', '🧶', 'ラグ', ['まる', 'しましま', 'チェック']],
    ['board', '🖼', 'かべのかざり', ['ポスター', 'ホワイトボード', '世界地図']],
    ['mug', '☕', 'マグカップ', ['コーヒー', 'お茶']],
    ['pet', '🐾', 'ペット', ['ねこ', 'いぬ']],
    ['trash', '🗑', 'ゴミ箱', []],
    ['humid', '💨', '加湿器', []],
  ];
  const IDX = {}; ITEMS.forEach(a => IDX[a[0]] = a);
  const WALLS = [['クリーム', '#f1e4c8'], ['ミント', '#cfe5d6'], ['そら色', '#cddff0'], ['さくら', '#f3d5d8'], ['白', '#f2f1ec'], ['グレー', '#bcc2cb'], ['レンガ', '#d39a7a'], ['こん', '#46547d']];
  const CURT = ['#e58f6e', '#5fa58a', '#5b86c4', '#d86f8c', '#8aa0b8', '#e9c46a', '#f3ead7', '#e9b949'];
  const FLOORS = ['フローリング', 'たたみ', 'カーペット', 'タイル'], TODS = ['朝', '昼', '夕', '夜', '雨'];
  const SOUNDS = ['しずか', '雨の音', 'カフェ', '時計の音'], MESS = ['すっきり', '少しだけ', 'ちらかり気味', 'ごちゃごちゃ'], PHONES = ['つくえの上', '引き出しの中', '別の部屋'];
  const PRE = {
    library: { n: '図書館風', it: { desk: 3, chair: 1, lamp: 3, shelf: 1, clock: 1, plant: 1, window: 1, rug: 0, board: 3, mug: 0, pet: 0, trash: 1, humid: 0 }, phone: 2, wall: 1, floor: 0, tone: 25, bright: 75, temp: 22, sound: 0, mess: 0, tod: 1, lampOn: true },
    cafe: { n: 'カフェ風', it: { desk: 1, chair: 1, lamp: 2, shelf: 2, clock: 1, plant: 1, window: 1, rug: 1, board: 1, mug: 1, pet: 1, trash: 0, humid: 0 }, phone: 1, wall: 6, floor: 0, tone: 85, bright: 55, temp: 23, sound: 2, mess: 1, tod: 2, lampOn: true },
    base: { n: 'ひみつ基地風', it: { desk: 2, chair: 2, lamp: 1, shelf: 2, clock: 2, plant: 2, window: 1, rug: 3, board: 2, mug: 2, pet: 2, trash: 1, humid: 1 }, phone: 0, wall: 7, floor: 2, tone: 60, bright: 30, temp: 21, sound: 1, mess: 2, tod: 3, lampOn: true },
    minimal: { n: 'ミニマル', it: { desk: 1, chair: 1, lamp: 0, shelf: 0, clock: 1, plant: 2, window: 1, rug: 0, board: 0, mug: 0, pet: 0, trash: 0, humid: 0 }, phone: 2, wall: 4, floor: 3, tone: 10, bright: 85, temp: 22, sound: 0, mess: 0, tod: 0, lampOn: true },
  };
  const clone = o => JSON.parse(JSON.stringify(o));
  let S = clone(PRE.cafe), preName = 'cafe';
  const anim = {}, parts = [], conf = [];
  let curt = 0, wr = .2, flip = 0, celeb = 0, petSay = 0, petWake = 0, hits = [], nameEdited = false;
  const tm = { mode: 'idle', run: false, left: 25 * 60, focusMin: 25, breakMin: 5, done: 0 };

  // ---------- 図形の道具 ----------
  const P = (x, y, z) => [OX + (x - y) * TW, OY + (x + y) * TH - (z || 0) * ZH];
  const _cc = {};
  function rgb(h) { return _cc[h] || (_cc[h] = h[0] === '#' ? [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)] : h.match(/[\d.]+/g).slice(0, 3).map(Number)); }
  function sh(h, f) { const c = rgb(h), m = v => Math.round(f <= 1 ? v * f : v + (255 - v) * (f - 1)); return `rgb(${m(c[0])},${m(c[1])},${m(c[2])})`; }
  function poly(pts, fill, stroke, lw) { ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]); ctx.closePath(); if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw || 1; ctx.lineJoin = 'round'; ctx.stroke(); } }
  function rr(x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
  function ell(x, y, rx, ry, fill, stroke, lw) { ctx.beginPath(); ctx.ellipse(x, y, Math.max(.1, rx), Math.max(.1, ry), 0, 0, TAU); if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw || 1; ctx.stroke(); } }
  function box(x, y, z, w, d, h, col, top) {
    const a = P(x, y, z + h), b = P(x + w, y, z + h), c = P(x + w, y + d, z + h), e = P(x, y + d, z + h), b0 = P(x + w, y, z), c0 = P(x + w, y + d, z), e0 = P(x, y + d, z), ol = sh(col, .6);
    poly([e, c, c0, e0], sh(col, .88), ol, .8); poly([c, b, b0, c0], sh(col, .72), ol, .8); poly([a, b, c, e], top || sh(col, 1.14), ol, .8);
  }
  function cyl(x, y, z, r0, r1, h, col, topCol) {
    const b = P(x, y, z), t = P(x, y, z + h), ax = r0 * 90.5, ay = r0 * 45.25, bx = r1 * 90.5, by = r1 * 45.25;
    const g = ctx.createLinearGradient(b[0] - Math.max(ax, bx), 0, b[0] + Math.max(ax, bx), 0); g.addColorStop(0, sh(col, .92)); g.addColorStop(.4, sh(col, 1.15)); g.addColorStop(1, sh(col, .66));
    ctx.beginPath(); ctx.moveTo(t[0] - bx, t[1]); ctx.lineTo(b[0] - ax, b[1]); ctx.ellipse(b[0], b[1], ax, ay, 0, Math.PI, 0, true); ctx.lineTo(t[0] + bx, t[1]); ctx.closePath(); ctx.fillStyle = g; ctx.fill(); ctx.strokeStyle = sh(col, .58); ctx.lineWidth = .8; ctx.stroke();
    ell(t[0], t[1], bx, by, topCol || sh(col, 1.2), sh(col, .58), .8);
  }
  function onFloor(z, fn) { const o = P(0, 0, z); ctx.save(); ctx.transform(1, .5, -1, .5, o[0], o[1]); fn(); ctx.restore(); }      // u = x*64, v = y*64
  function planeY(y0, fn) { const o = P(0, y0, 0); ctx.save(); ctx.transform(1, .5, 0, 1, o[0], o[1]); fn(); ctx.restore(); }        // 右のかべと平行：u = x*64, v = -z*64
  function planeX(x0, fn) { const o = P(x0, RD, 0); ctx.save(); ctx.transform(1, -.5, 0, 1, o[0], o[1]); fn(); ctx.restore(); }      // 左のかべと平行：u = (RD-y)*64, v = -z*64
  function shadow(x, y, r, a) { const p = P(x, y, 0); ell(p[0], p[1], r * 90.5, r * 45.25, `rgba(40,30,50,${a || .14})`); }
  function bb3(x0, y0, z0, x1, y1, z1) { let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (const x of [x0, x1]) for (const y of [y0, y1]) for (const z of [z0, z1]) { const p = P(x, y, z); a = Math.min(a, p[0]); b = Math.min(b, p[1]); c = Math.max(c, p[0]); d = Math.max(d, p[1]); } return [a, b, c, d]; }
  function lightRGB() { const a = [228, 240, 255], b = [255, 188, 108], u = S.tone / 100; return [0, 1, 2].map(i => Math.round(lerp(a[i], b[i], u))); }

  // 置いたときの「ぽん」、タップしたときの「ぷるん」
  function scaleOf(id) {
    const a = anim[id]; if (!a) return null; const u = (T - a.t) / (a.k === 'pop' ? .62 : .5);
    if (u < 0) return 0; if (u >= 1) { delete anim[id]; return null; }
    if (a.k === 'pop') { const sy = 1 + .34 * Math.exp(-5 * u) * Math.cos(15 * u) - Math.exp(-11 * u); return [1 + (1 - sy) * .4, Math.max(.05, sy)]; }
    const sy = 1 + .13 * Math.exp(-5 * u) * Math.sin(20 * u); return [1 - (sy - 1) * .7, sy];
  }
  function item(id, base, bbox, fn) {
    if (!S.it[id]) return; const s = scaleOf(id); if (s === 0) return;
    ctx.save(); if (s) { ctx.translate(base[0], base[1]); ctx.scale(s[0], s[1]); ctx.translate(-base[0], -base[1]); }
    fn(S.it[id] - 1); ctx.restore(); hits.push([id, bbox[0], bbox[1], bbox[2], bbox[3]]);
  }
  const BASE = { desk: [2.85, .7, 0], chair: [2.92, 1.8, 0], lamp: [1.85, .45, 1], shelf: [.35, 2.5, 0], clock: [0, .9, 2.45], plant: [.72, .62, 0], window: [3.15, 0, 2], rug: [2.8, 3, 0], board: [0, 4.15, 1.95], mug: [3.9, .5, 1], pet: [3.3, 3.5, 0], trash: [4.6, .5, 0], humid: [.55, 4.2, 0] };
  const basePt = id => { const b = BASE[id], dz = (id === 'lamp' || id === 'mug') && !S.it.desk ? -1 : 0; return P(b[0], b[1], b[2] + dz); };
  function puff(id, col) { const p = basePt(id); for (let i = 0; i < 9; i++) { const a = i / 9 * TAU + Math.random(); parts.push({ x: p[0], y: p[1] - 12, vx: Math.cos(a) * (40 + Math.random() * 50), vy: Math.sin(a) * (30 + Math.random() * 40) - 30, life: .6, t: 0, col: col || '#fff', r: 3 + Math.random() * 3 }); } }

  // ---------- ゆか・かべ ----------
  function drawFloor() {
    const A = P(0, 0), B = P(RW, 0), C = P(RW, RD), D = P(0, RD), L = RW * 64, f = S.floor;
    poly([D, C, [C[0], C[1] + 14], [D[0], D[1] + 14]], '#9a8672'); poly([C, B, [B[0], B[1] + 14], [C[0], C[1] + 14]], '#7f6e5e');
    ctx.save(); ctx.beginPath(); ctx.moveTo(A[0], A[1]); ctx.lineTo(B[0], B[1]); ctx.lineTo(C[0], C[1]); ctx.lineTo(D[0], D[1]); ctx.closePath(); ctx.clip();
    onFloor(0, () => {
      if (f === 0) {
        ctx.fillStyle = '#ddb685'; ctx.fillRect(0, 0, L, L);
        for (let i = 0; i < 10; i++) { ctx.fillStyle = ['rgba(140,85,30,.10)', 'rgba(255,255,255,.08)', 'rgba(140,85,30,.03)'][i % 3]; ctx.fillRect(0, i * 32, L, 32); ctx.strokeStyle = 'rgba(120,75,35,.3)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(0, i * 32); ctx.lineTo(L, i * 32); for (let u = (i * 57) % 110; u < L; u += 110) { ctx.moveTo(u, i * 32); ctx.lineTo(u, i * 32 + 32); } ctx.stroke(); }
      } else if (f === 1) {
        ctx.fillStyle = '#cfcf93'; ctx.fillRect(0, 0, L, L);
        const mats = [[0, 0, 2, 1], [2, 0, 1, 2], [3, 0, 2, 1], [0, 1, 1, 2], [1, 1, 1, 2], [3, 1, 2, 1], [2, 2, 2, 1], [4, 2, 1, 2], [0, 3, 2, 1], [2, 3, 2, 1], [0, 4, 2, 1], [2, 4, 2, 1], [4, 4, 1, 1]];
        mats.forEach((m, i) => { const x = m[0] * 64, y = m[1] * 64, w = m[2] * 64, h = m[3] * 64; ctx.fillStyle = i % 2 ? 'rgba(120,130,60,.10)' : 'rgba(255,255,220,.10)'; ctx.fillRect(x, y, w, h); ctx.strokeStyle = 'rgba(110,120,50,.16)'; ctx.lineWidth = .6; ctx.beginPath(); if (w > h) for (let k = 4; k < h; k += 4) { ctx.moveTo(x, y + k); ctx.lineTo(x + w, y + k); } else for (let k = 4; k < w; k += 4) { ctx.moveTo(x + k, y); ctx.lineTo(x + k, y + h); } ctx.stroke(); ctx.strokeStyle = '#55633a'; ctx.lineWidth = 3; ctx.strokeRect(x + 1.5, y + 1.5, w - 3, h - 3); });
      } else if (f === 2) {
        ctx.fillStyle = '#a9b9cc'; ctx.fillRect(0, 0, L, L); const R = rng(7); ctx.fillStyle = 'rgba(255,255,255,.2)'; for (let i = 0; i < 420; i++) ctx.fillRect(R() * L, R() * L, 2, 2); ctx.fillStyle = 'rgba(40,60,90,.14)'; for (let i = 0; i < 420; i++) ctx.fillRect(R() * L, R() * L, 2, 2);
      } else {
        for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) { ctx.fillStyle = (i + j) % 2 ? '#e9e6df' : '#cfd6dc'; ctx.fillRect(i * 64, j * 64, 64, 64); } ctx.strokeStyle = 'rgba(255,255,255,.7)'; ctx.lineWidth = 1.5; ctx.beginPath(); for (let i = 1; i < 5; i++) { ctx.moveTo(i * 64, 0); ctx.lineTo(i * 64, L); ctx.moveTo(0, i * 64); ctx.lineTo(L, i * 64); } ctx.stroke();
      }
      let g = ctx.createLinearGradient(0, 0, 60, 0); g.addColorStop(0, 'rgba(30,20,30,.2)'); g.addColorStop(1, 'rgba(30,20,30,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, 60, L);
      g = ctx.createLinearGradient(0, 0, 0, 60); g.addColorStop(0, 'rgba(30,20,30,.2)'); g.addColorStop(1, 'rgba(30,20,30,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, L, 60);
    });
    ctx.restore();
  }
  function drawWalls() {
    const c = WALLS[S.wall][1], t = .14, lo = -.22, cap = sh(c, 1.25), dark = S.wall === 7;
    poly([P(0, 0, 0), P(0, RD, 0), P(0, RD, RH), P(0, 0, RH)], sh(c, .9)); poly([P(0, 0, 0), P(RW, 0, 0), P(RW, 0, RH), P(0, 0, RH)], c);
    planeX(0, () => { const g = ctx.createLinearGradient(RD * 64 - 90, 0, RD * 64, 0); g.addColorStop(0, 'rgba(20,20,40,0)'); g.addColorStop(1, 'rgba(20,20,40,.16)'); ctx.fillStyle = g; ctx.fillRect(0, -RH * 64, RD * 64, RH * 64); ctx.fillStyle = dark ? '#d9d2c4' : '#fbf8f1'; ctx.fillRect(0, -9, RD * 64, 9); ctx.fillStyle = 'rgba(0,0,0,.12)'; ctx.fillRect(0, -10, RD * 64, 1.2); });
    planeY(0, () => { const g = ctx.createLinearGradient(0, 0, 90, 0); g.addColorStop(0, 'rgba(20,20,40,.14)'); g.addColorStop(1, 'rgba(20,20,40,0)'); ctx.fillStyle = g; ctx.fillRect(0, -RH * 64, RW * 64, RH * 64); ctx.fillStyle = dark ? '#e6dfd0' : '#ffffff'; ctx.fillRect(0, -9, RW * 64, 9); ctx.fillStyle = 'rgba(0,0,0,.12)'; ctx.fillRect(0, -10, RW * 64, 1.2); });
    poly([P(0, 0, RH), P(0, RD, RH), P(-t, RD, RH), P(-t, -t, RH)], cap, sh(c, .7), .8); poly([P(0, 0, RH), P(RW, 0, RH), P(RW, -t, RH), P(-t, -t, RH)], cap, sh(c, .7), .8);
    poly([P(0, RD, lo), P(-t, RD, lo), P(-t, RD, RH), P(0, RD, RH)], sh(c, .78), sh(c, .6), .8); poly([P(RW, 0, lo), P(RW, -t, lo), P(RW, -t, RH), P(RW, 0, RH)], sh(c, .66), sh(c, .55), .8);
    // 温度計と小さなスピーカー（右のかべ）
    planeY(0, () => {
      const u = 76, v = -150, fr = clamp((S.temp - 10) / 24, 0, 1), hot = S.temp > 28, cold = S.temp < 18;
      ctx.fillStyle = '#fff'; rr(u - 7, v - 24, 14, 50, 6); ctx.fill(); ctx.strokeStyle = 'rgba(0,0,0,.25)'; ctx.lineWidth = 1; ctx.stroke();
      ctx.fillStyle = '#e5e7eb'; rr(u - 2, v - 19, 4, 34, 2); ctx.fill(); ctx.fillStyle = hot ? '#ef4444' : cold ? '#3b82f6' : '#f97316'; rr(u - 2, v + 15 - 34 * fr, 4, 34 * fr + 1, 2); ctx.fill(); ell(u, v + 19, 4.5, 4.5, ctx.fillStyle);
      const su = 292, sv = -150, on = S.sound === 1 || S.sound === 2, pu = on ? 1 + .12 * Math.sin(T * 14) : 1;
      ctx.fillStyle = '#374151'; rr(su - 12, sv - 17, 24, 34, 4); ctx.fill(); ell(su, sv - 7, 4, 4, '#9ca3af'); ell(su, sv + 6, 7 * pu, 7 * pu, '#6b7280', '#d1d5db', 1.2); ell(su, sv + 6, 2.5, 2.5, '#111827');
    });
  }
  const WIN = [2.3, 4.0, 1.25, 2.75];
  const SKY = [['#9fd4ff', '#ffeccb'], ['#4fa8ee', '#cdeaff'], ['#5d4f9c', '#ff9f5e'], ['#0b1233', '#27376e'], ['#74818f', '#aeb8c2']];
  function drawWindow() {
    const u0 = WIN[0] * 64, u1 = WIN[1] * 64, v0 = -WIN[3] * 64, v1 = -WIN[2] * 64, w = u1 - u0, h = v1 - v0, tod = S.tod;
    planeY(0, () => {
      ctx.fillStyle = '#fbfaf5'; rr(u0 - 6, v0 - 6, w + 12, h + 12, 3); ctx.fill(); ctx.strokeStyle = 'rgba(0,0,0,.22)'; ctx.lineWidth = 1; ctx.stroke();
      ctx.save(); ctx.beginPath(); ctx.rect(u0, v0, w, h); ctx.clip();
      const g = ctx.createLinearGradient(0, v0, 0, v1); g.addColorStop(0, SKY[tod][0]); g.addColorStop(1, SKY[tod][1]); ctx.fillStyle = g; ctx.fillRect(u0, v0, w, h);
      if (tod === 3) {
        const R = rng(11); for (let i = 0; i < 26; i++) { const x = u0 + R() * w, y = v0 + R() * h * .75, tw = .5 + .5 * Math.sin(T * (1.5 + R() * 3) + i); ctx.fillStyle = `rgba(255,255,230,${.35 + .6 * tw})`; ctx.fillRect(x, y, 1.6, 1.6); }
        ell(u0 + w * .72, v0 + h * .28, 11, 11, '#fff6c9'); ell(u0 + w * .72 + 5, v0 + h * .28 - 3, 9, 9, SKY[3][0]);
      } else if (tod === 4) {
        for (let i = 0; i < 4; i++) { const x = u0 + ((T * 5 + i * 45) % (w + 70)) - 35, y = v0 + 14 + (i % 2) * 16; ell(x, y, 26, 10, 'rgba(90,100,112,.7)'); ell(x + 16, y + 5, 20, 9, 'rgba(90,100,112,.7)'); }
      } else {
        const sp = [[.24, .62, 12, '#fff3b0'], [.7, .2, 9, '#fffbe0'], [.3, .78, 15, '#ffd27a']][tod]; const sx = u0 + w * sp[0], sy = v0 + h * sp[1];
        const gg = ctx.createRadialGradient(sx, sy, 2, sx, sy, sp[2] * 3.2); gg.addColorStop(0, 'rgba(255,250,210,.9)'); gg.addColorStop(1, 'rgba(255,250,210,0)'); ctx.fillStyle = gg; ctx.fillRect(u0, v0, w, h); ell(sx, sy, sp[2], sp[2], sp[3]);
        for (let i = 0; i < 3; i++) { const x = u0 + ((T * 3.5 + i * 62) % (w + 80)) - 40, y = v0 + 16 + i * 15; const cc = tod === 2 ? 'rgba(255,200,170,.85)' : 'rgba(255,255,255,.9)'; ell(x, y, 17, 7, cc); ell(x + 12, y + 3, 13, 6, cc); ell(x - 9, y + 3, 10, 5, cc); }
      }
      // 遠くの町なみ
      const R2 = rng(5), night = tod === 3; let bx = u0 - 4;
      while (bx < u1) { const bw = 10 + R2() * 12, bh = 10 + R2() * 20; ctx.fillStyle = ['#7fb2c9', '#6e9fc2', '#5a4a7d', '#141a3c', '#6b7682'][tod]; ctx.fillRect(bx, v1 - bh, bw, bh); if (night || tod === 2) { ctx.fillStyle = `rgba(255,220,120,${night ? .9 : .5})`; for (let k = 0; k < 3; k++) if (R2() < .6 || Math.sin(T * .3 + bx + k) > .97) ctx.fillRect(bx + 2 + (k % 2) * 5, v1 - bh + 3 + k * 5, 2.4, 2.6); } else R2(), R2(), R2(); bx += bw + 1; }
      ctx.fillStyle = ['#8cc084', '#7db87a', '#4a3f66', '#0c1026', '#5d6a66'][tod]; ctx.fillRect(u0, v1 - 6, w, 6);
      if (tod === 4) {
        ctx.strokeStyle = 'rgba(225,238,255,.75)'; ctx.lineWidth = 1.1; ctx.beginPath(); for (let i = 0; i < 26; i++) { const x = u0 + ((i * 37.3 + T * 34) % (w + 10)), y = v0 + ((i * 53.7 + T * 250) % (h + 12)) - 6; ctx.moveTo(x, y); ctx.lineTo(x - 2.5, y + 9); } ctx.stroke();
        for (let i = 0; i < 6; i++) { const x = u0 + 8 + ((i * 41) % (w - 16)), ph = (T * (.09 + i * .017) + i * .31) % 1, y = v0 + ph * ph * (h + 6); ctx.strokeStyle = 'rgba(235,245,255,.35)'; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(x, y - 14 * ph); ctx.lineTo(x, y); ctx.stroke(); ell(x, y, 1.9, 2.6, 'rgba(240,248,255,.85)'); }
      }
      ctx.fillStyle = 'rgba(255,255,255,.16)'; ctx.beginPath(); ctx.moveTo(u0 + w * .1, v1); ctx.lineTo(u0 + w * .42, v0); ctx.lineTo(u0 + w * .56, v0); ctx.lineTo(u0 + w * .24, v1); ctx.fill();
      ctx.restore();
      ctx.fillStyle = '#fbfaf5'; ctx.fillRect(u0 + w / 2 - 2, v0, 4, h); ctx.fillRect(u0, v0 + h / 2 - 2, w, 4); ctx.strokeStyle = 'rgba(0,0,0,.12)'; ctx.lineWidth = .8; ctx.strokeRect(u0, v0, w, h);
      ctx.fillStyle = '#ece5d6'; ctx.fillRect(u0 - 11, v1 + 6, w + 22, 6); ctx.fillStyle = 'rgba(0,0,0,.12)'; ctx.fillRect(u0 - 11, v1 + 12, w + 22, 1.5);
      // カーテン
      const cc = CURT[S.wall], cw = lerp(22, w / 2 + 11, curt), top = v0 - 13, bot = v1 + 18, wind = tod === 4 ? 1.7 : 1;
      for (const sd of [-1, 1]) {
        const left = sd < 0 ? u0 - 11 : u1 + 11 - cw, n = Math.max(3, Math.round(cw / 8)), fw = cw / n;
        for (let i = 0; i < n; i++) { const k0 = sd < 0 ? i / n : 1 - i / n, k1 = sd < 0 ? (i + 1) / n : 1 - (i + 1) / n, s0 = Math.sin(T * 1.25 + i * .9 + sd) * 3 * wind * (.3 + k0), s1 = Math.sin(T * 1.25 + (i + 1) * .9 + sd) * 3 * wind * (.3 + k1);
          ctx.fillStyle = i % 2 ? sh(cc, .84) : sh(cc, 1.08); ctx.beginPath(); ctx.moveTo(left + i * fw, top); ctx.lineTo(left + (i + 1) * fw + .6, top); ctx.lineTo(left + (i + 1) * fw + s1 + .6, bot + (i % 2 ? 3 : 0)); ctx.lineTo(left + i * fw + s0, bot + (i % 2 ? 0 : 3)); ctx.closePath(); ctx.fill(); }
      }
      ctx.strokeStyle = '#5b4636'; ctx.lineWidth = 3.4; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(u0 - 17, top); ctx.lineTo(u1 + 17, top); ctx.stroke(); ell(u0 - 18, top, 3.4, 3.4, '#5b4636'); ell(u1 + 18, top, 3.4, 3.4, '#5b4636');
    });
  }
  // 窓から入る光（ゆかに落ちる四角）
  const SHAFT = [[1.45, .4, [255, 226, 160], .42], [.82, .05, [255, 244, 200], .45], [1.8, -.35, [255, 150, 80], .42], [1.25, .2, [150, 180, 255], .12], null];
  function shaftPolys() {
    const s = SHAFT[S.tod]; if (!s || !S.it.window || scaleOf('window') === 0) return null; const [x0, x1, z0, z1] = WIN, xm = (x0 + x1) / 2, zm = (z0 + z1) / 2, g = .035, out = [];
    for (const [a, b] of [[x0, xm - g], [xm + g, x1]]) for (const [c, d] of [[z0, zm - g], [zm + g, z1]]) out.push([P(a + c * s[1], c * s[0]), P(b + c * s[1], c * s[0]), P(b + d * s[1], d * s[0]), P(a + d * s[1], d * s[0])]);
    return { polys: out, col: s[2], a: s[3] * (1 - curt * .88) };
  }
  function floorClip(c) { const A = P(0, 0), B = P(RW, 0), C = P(RW, RD), D = P(0, RD); c.beginPath(); c.moveTo(A[0], A[1]); c.lineTo(B[0], B[1]); c.lineTo(C[0], C[1]); c.lineTo(D[0], D[1]); c.closePath(); c.clip(); }
  function drawShaft() {
    const sp = shaftPolys(); if (!sp || sp.a < .01) return;
    ctx.save(); floorClip(ctx);
    sp.polys.forEach(p => { poly(p, `rgba(${sp.col},${sp.a * .3})`); });
    ctx.globalCompositeOperation = 'screen';
    sp.polys.forEach(p => { const g = ctx.createLinearGradient(p[0][0], p[0][1], p[3][0], p[3][1]); g.addColorStop(0, `rgba(${sp.col},${sp.a})`); g.addColorStop(1, `rgba(${sp.col},${sp.a * .55})`); poly(p, g); });
    ctx.restore();
  }
  function drawBeam() {     // 空気の中の光のすじと、ほこりのきらきら
    const sp = shaftPolys(); if (!sp || sp.a < .03) return; const [x0, x1, z0, z1] = WIN, s = SHAFT[S.tod];
    const a = P(x0, 0, z1), b = P(x1, 0, z1), c = P(x1 + z0 * s[1], z0 * s[0]), d = P(x0 + z1 * s[1], z1 * s[0]);
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; const g = ctx.createLinearGradient(a[0], a[1], d[0], d[1]); g.addColorStop(0, `rgba(${sp.col},${sp.a * .16})`); g.addColorStop(1, `rgba(${sp.col},0)`); poly([a, b, c, d], g);
    const R = rng(21); for (let i = 0; i < 16; i++) { const k = (R() + T * (.012 + R() * .02)) % 1, x = lerp(x0, x1, R()) + s[1] * k * 2, y = k * s[0] * 2.2, z = lerp(z1, .2, k) + Math.sin(T * .7 + i) * .08, p = P(x, y, z), tw = .5 + .5 * Math.sin(T * 2 + i * 1.7); ell(p[0], p[1], 1.3, 1.3, `rgba(${sp.col},${sp.a * 1.4 * tw})`); }
    ctx.restore();
  }

  // ---------- 家具 ----------
  function drawRug(k) {
    onFloor(0, () => {
      const cx = 2.8 * 64, cy = 3.0 * 64;
      if (k === 0) { ell(cx, cy, 90, 90, '#e9a15c'); ell(cx, cy, 78, 78, null, '#fff3dc', 4); ell(cx, cy, 60, 60, '#f3c57e'); ell(cx, cy, 40, 40, null, '#fff3dc', 3); ell(cx, cy, 22, 22, '#e9a15c'); }
      else if (k === 1) { const x = 1.35 * 64, y = 1.95 * 64, w = 2.9 * 64, h = 2.1 * 64, cols = ['#5b86c4', '#f4efe2', '#e58f6e', '#f4efe2']; for (let i = 0; i < 12; i++) { ctx.fillStyle = cols[i % 4]; ctx.fillRect(x + i * w / 12, y, w / 12 + .5, h); } ctx.strokeStyle = '#f4efe2'; ctx.lineWidth = 1.4; ctx.beginPath(); for (let i = 0; i <= 24; i++) { ctx.moveTo(x - 6, y + i * h / 24); ctx.lineTo(x, y + i * h / 24); ctx.moveTo(x + w, y + i * h / 24); ctx.lineTo(x + w + 6, y + i * h / 24); } ctx.stroke(); }
      else { const x = 1.5 * 64, y = 1.9 * 64, n = 6, c = 28; ctx.fillStyle = '#2f3b63'; ctx.fillRect(x - 5, y - 5, n * c + 10, n * c + 10); for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { ctx.fillStyle = (i + j) % 2 ? '#f2d16b' : '#3f8f8a'; ctx.fillRect(x + i * c, y + j * c, c, c); } }
      ctx.strokeStyle = 'rgba(0,0,0,.14)'; ctx.lineWidth = 1; if (k === 0) ell(cx, cy, 90, 90, null, 'rgba(0,0,0,.18)', 1);
    });
  }
  function drawPlant(k) {
    shadow(.72, .62, .3);
    if (k === 0) {
      cyl(.72, .62, 0, .17, .24, .42, '#c9744d', '#5a3d2b'); const c = P(.72, .62, .42), cols = ['#2f8f5b', '#3fae70', '#267a4c', '#49b97c'];
      const lv = [[-1.25, 58, 0], [-.75, 84, 1], [-.3, 104, 2], [.15, 96, 3], [.6, 80, 0], [1.1, 60, 1], [-.02, 66, 3]];
      lv.forEach((l, i) => { const a = l[0] + Math.sin(T * .9 + i * 1.3) * .045 + Math.sin(T * .37 + i) * .03, L = l[1], tx = c[0] + Math.sin(a) * L, ty = c[1] - Math.cos(a) * L * .95, mx = c[0] + Math.sin(a) * L * .35, my = c[1] - L * .62;
        ctx.strokeStyle = '#2c6e49'; ctx.lineWidth = 2.2; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(c[0] + (i - 3) * 1.5, c[1]); ctx.quadraticCurveTo(mx, my, tx, ty); ctx.stroke();
        const dir = Math.atan2(ty - my, tx - mx), sz = 15 + (i % 3) * 3; ctx.save(); ctx.translate(tx, ty); ctx.rotate(dir); ctx.fillStyle = cols[l[2]]; ctx.beginPath(); ctx.moveTo(-sz * .5, 0); ctx.bezierCurveTo(-sz * .3, -sz * .95, sz * .9, -sz * .8, sz * 1.25, 0); ctx.bezierCurveTo(sz * .9, sz * .8, -sz * .3, sz * .95, -sz * .5, 0); ctx.fill(); ctx.strokeStyle = 'rgba(15,60,35,.45)'; ctx.lineWidth = 1; ctx.stroke();
        ctx.strokeStyle = 'rgba(220,255,225,.45)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(-sz * .4, 0); ctx.lineTo(sz * 1.1, 0); for (const q of [.1, .45, .8]) { ctx.moveTo(sz * q, 0); ctx.lineTo(sz * (q + .25), -sz * .5); ctx.moveTo(sz * q, 0); ctx.lineTo(sz * (q + .25), sz * .5); } ctx.stroke(); ctx.restore(); });
    } else {
      cyl(.72, .62, 0, .15, .2, .32, '#e8e2d2', '#6b4b34'); const c = P(.72, .62, .32), sw = Math.sin(T * 1.1) * .025;
      ctx.save(); ctx.translate(c[0], c[1]); ctx.rotate(sw); const arm = (x, y, w, h, col) => { ctx.fillStyle = col; rr(x - w / 2, y - h, w, h, w / 2); ctx.fill(); ctx.strokeStyle = '#1f6b46'; ctx.lineWidth = 1; ctx.stroke(); ctx.strokeStyle = 'rgba(210,255,220,.4)'; ctx.beginPath(); ctx.moveTo(x - w * .18, y - h + 6); ctx.lineTo(x - w * .18, y - 3); ctx.moveTo(x + w * .18, y - h + 6); ctx.lineTo(x + w * .18, y - 3); ctx.stroke(); };
      ctx.strokeStyle = '#2f9d68'; ctx.lineWidth = 9; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-9, -30); ctx.lineTo(-20, -30); ctx.lineTo(-20, -44); ctx.moveTo(9, -42); ctx.lineTo(21, -42); ctx.lineTo(21, -58); ctx.stroke();
      arm(0, 2, 22, 76, '#36a870'); ctx.fillStyle = '#fff'; const R = rng(3); for (let i = 0; i < 14; i++) ctx.fillRect(-8 + R() * 16, -70 + R() * 64, 1.4, 1.4);
      const fy = -76 + Math.sin(T * 2.2) * .8; for (let i = 0; i < 5; i++) { const a = i / 5 * TAU + T * .2; ell(Math.cos(a) * 5, fy + Math.sin(a) * 4, 4, 3.4, '#ff8fb3'); } ell(0, fy, 2.6, 2.4, '#ffd34d'); ctx.restore();
    }
  }
  function deskCols(k) { return [['#c9935a', '#dcab70'], ['#8f5f3f', '#a67450'], ['#b98a5e', '#f4f0e7']][k]; }
  function drawDesk(k) {
    const [wood, top] = deskCols(k), x0 = 1.5, x1 = 4.2, y0 = .12, y1 = 1.2, zt = .92, leg = (x, y) => box(x, y, 0, .1, .1, zt, wood);
    const sp = P(2.85, .75, 0); ell(sp[0], sp[1] + 8, 132, 40, 'rgba(40,30,50,.12)');
    leg(x0 + .05, y0 + .05); leg(x1 - .15, y0 + .05);
    if (k === 2) { box(3.5, .22, 0, .62, .93, zt, '#ece7dc'); planeY(1.15, () => { for (let i = 0; i < 3; i++) { ctx.strokeStyle = 'rgba(0,0,0,.25)'; ctx.lineWidth = 1; ctx.strokeRect(3.5 * 64 + 4, -zt * 64 + 5 + i * 18, .62 * 64 - 8, 15); ctx.fillStyle = '#b98a5e'; ctx.fillRect(3.5 * 64 + 14, -zt * 64 + 11 + i * 18, 12, 3); } }); }
    leg(x0 + .05, y1 - .15); if (k !== 2) leg(x1 - .15, y1 - .15);
    const open = S.phone === 1 ? .16 : 0; box(2.3, .3, zt - .15, 1.0, .88 + open, .15, sh(wood, .97), open ? '#3b2a20' : null);
    if (open) { const a = P(2.62, 1.22, zt + .005), b = P(2.82, 1.22, zt + .005), c = P(2.82, 1.33, zt + .005), d = P(2.62, 1.33, zt + .005); poly([a, b, c, d], '#1f2937', '#0b1220', .8); }
    planeY(1.18 + open, () => { ctx.fillStyle = sh(wood, .6); rr(2.3 * 64 + 24, -zt * 64 + 3.5, 16, 3.2, 1.5); ctx.fill(); });
    box(x0, y0, zt, x1 - x0, y1 - y0, .08, top);
  }
  function drawWing() { const [wood, top] = deskCols(1), zt = .92; box(3.4, 2.2, 0, .1, .1, zt, wood); box(4.05, 2.2, 0, .1, .1, zt, wood); box(3.35, 1.2, zt, .85, 1.15, .08, top);
    cyl(3.85, 1.95, 1, .07, .08, .16, '#4b5563', '#1f2937'); const p = P(3.85, 1.95, 1.16); ctx.lineCap = 'round'; [['#ef4444', -5, -17], ['#3b82f6', 0, -20], ['#f59e0b', 5, -16]].forEach(a => { ctx.strokeStyle = a[0]; ctx.lineWidth = 2.6; ctx.beginPath(); ctx.moveTo(p[0] + a[1] * .4, p[1] + 1); ctx.lineTo(p[0] + a[1], p[1] + a[2]); ctx.stroke(); });
    box(3.5, 1.5, 1, .42, .3, .05, '#3f8f8a'); box(3.53, 1.52, 1.05, .38, .27, .04, '#e58f6e'); }
  function drawStudy(dz) {
    const focusing = tm.mode === 'focus' && tm.run, o = P(0, 0, dz + .005);
    onFloor(dz + .005, () => {
      ctx.fillStyle = 'rgba(0,0,0,.14)'; ctx.fillRect(165, 28, 54, 38); ctx.fillStyle = '#3b6fb5'; rr(163, 25, 54, 38, 2); ctx.fill();
      ctx.fillStyle = '#fffdf6'; ctx.fillRect(165, 27, 25, 34); ctx.fillStyle = '#fffef9'; ctx.fillRect(190, 27, 25, 34); ctx.strokeStyle = 'rgba(0,0,0,.25)'; ctx.lineWidth = .8; ctx.beginPath(); ctx.moveTo(190, 27); ctx.lineTo(190, 61); ctx.stroke();
      ctx.strokeStyle = '#7f8fb5'; ctx.lineWidth = 1.1; ctx.beginPath();
      for (let i = 0; i < 5; i++) { const v = 32 + i * 6; ctx.moveTo(168, v); ctx.lineTo(187 - (i * 7) % 6, v); const f = clamp(wr * 5 - i, 0, 1); if (f > 0) { ctx.moveTo(193, v); ctx.lineTo(193 + 19 * f, v); } }
      ctx.stroke();
      if (!focusing) { ctx.fillStyle = '#f2c230'; ctx.fillRect(222, 46, 26, 3.2); ctx.fillStyle = '#f29db0'; ctx.fillRect(246, 46, 4, 3.2); ctx.fillStyle = '#4b3a2a'; ctx.fillRect(219, 46.6, 3, 2); }
    });
    if (flip > 0) { const f = flip, c = Math.cos(Math.PI * f), s = Math.sin(Math.PI * f), xm = 190 / 64, w = 25 / 64; poly([P(xm, 27 / 64, dz + .01), P(xm, 61 / 64, dz + .01), P(xm + w * c, 61 / 64, dz + .01 + w * s), P(xm + w * c, 27 / 64, dz + .01 + w * s)], '#fffef9', 'rgba(0,0,0,.3)', .8); }
    if (focusing) {
      const i = Math.min(4, Math.floor(wr * 5)), f = clamp(wr * 5 - i, 0, 1), u = 193 + 19 * f, v = 32 + i * 6, tx = o[0] + u - v, ty = o[1] + .5 * u + .5 * v, wig = Math.sin(T * 26) * .12, a = -1.05 + wig, L = 30;
      ctx.save(); ctx.translate(tx + Math.sin(T * 31) * .8, ty + Math.cos(T * 23) * .5); ctx.rotate(a); ctx.fillStyle = '#4b3a2a'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(5, -2); ctx.lineTo(5, 2); ctx.fill(); ctx.fillStyle = '#f0d9a8'; ctx.fillRect(5, -2, 3, 4); ctx.fillStyle = '#f2c230'; ctx.fillRect(8, -2, L - 12, 4); ctx.fillStyle = '#c9cdd3'; ctx.fillRect(L - 4, -2, 2, 4); ctx.fillStyle = '#f29db0'; ctx.fillRect(L - 2, -2, 4, 4); ctx.strokeStyle = 'rgba(0,0,0,.35)'; ctx.lineWidth = .7; ctx.strokeRect(5, -2, L - 3, 4); ctx.restore();
    }
  }
  function drawMessDesk(dz) {
    const m = S.mess; if (!m) return;
    onFloor(dz + .004, () => {
      const pap = (u, v, r, c) => { ctx.save(); ctx.translate(u, v); ctx.rotate(r); ctx.fillStyle = 'rgba(0,0,0,.12)'; ctx.fillRect(-9, -11, 20, 26); ctx.fillStyle = c || '#fff'; ctx.fillRect(-10, -13, 20, 26); ctx.strokeStyle = 'rgba(0,0,0,.25)'; ctx.lineWidth = .6; ctx.strokeRect(-10, -13, 20, 26); ctx.strokeStyle = 'rgba(60,80,140,.45)'; ctx.beginPath(); for (let i = 0; i < 4; i++) { ctx.moveTo(-7, -8 + i * 5); ctx.lineTo(6 - i, -8 + i * 5); } ctx.stroke(); ctx.restore(); };
      pap(146, 52, .5); pap(232, 26, -.35, '#fff8d6'); if (m >= 2) { pap(128, 30, -.8); pap(248, 58, 1.1, '#e6f4ff'); } if (m >= 3) { pap(205, 14, .2); pap(150, 22, 1.4, '#ffe8ee'); pap(262, 34, .7); }
    });
    if (m >= 2) { box(2.02, .82, dz, .3, .22, .05, '#e25555'); box(2.04, .84, dz + .05, .28, .2, .05, '#3d7ad6'); box(2.0, .8, dz + .1, .3, .22, .05, '#f0b429'); const p = P(4.0, .95, dz); ell(p[0], p[1] - 4, 6, 5, '#f4f4f0', '#b8b8b0', 1); }
    if (m >= 3) { cyl(3.25, .3, dz, .05, .05, .16, '#e23d3d', '#c9c9c9'); box(3.5, .22, dz, .26, .16, .14, '#f08a24'); const p = P(2.45, 1.0, dz); ell(p[0], p[1] - 4, 6, 5, '#f4f4f0', '#b8b8b0', 1); const q = P(3.05, .2, dz); ell(q[0], q[1] - 4, 5, 4.5, '#f4f4f0', '#b8b8b0', 1); }
  }
  function drawMessFloor(front) {
    const m = S.mess; if (m < 2) return; const ball = (x, y) => { const p = P(x, y, 0); ell(p[0], p[1] + 1, 7, 3, 'rgba(0,0,0,.14)'); ell(p[0], p[1] - 4, 6, 5.4, '#f6f5f0', '#b9b8b0', 1); ctx.strokeStyle = '#c9c8c0'; ctx.beginPath(); ctx.moveTo(p[0] - 3, p[1] - 5); ctx.lineTo(p[0] + 1, p[1] - 2); ctx.lineTo(p[0] + 3, p[1] - 6); ctx.stroke(); };
    if (!front) { ball(4.25, 1.05); if (m >= 3) { ball(4.75, 1.15); ball(4.05, .75); } return; }
    if (m >= 3) { const p = P(1.25, 4.1, 0); ell(p[0], p[1] + 2, 34, 12, 'rgba(0,0,0,.14)'); ctx.fillStyle = '#6fa8dc'; ctx.beginPath(); ctx.moveTo(p[0] - 30, p[1]); ctx.bezierCurveTo(p[0] - 26, p[1] - 24, p[0] - 4, p[1] - 30, p[0] + 6, p[1] - 14); ctx.bezierCurveTo(p[0] + 22, p[1] - 22, p[0] + 34, p[1] - 6, p[0] + 28, p[1] + 4); ctx.bezierCurveTo(p[0] + 8, p[1] + 10, p[0] - 18, p[1] + 9, p[0] - 30, p[1]); ctx.fill(); ctx.strokeStyle = '#4a7fb0'; ctx.lineWidth = 1; ctx.stroke(); ctx.fillStyle = '#f2a65a'; ctx.beginPath(); ctx.ellipse(p[0] + 12, p[1] - 4, 14, 7, .3, 0, TAU); ctx.fill(); ctx.strokeStyle = '#c9803c'; ctx.stroke();
      box(1.9, 4.2, 0, .34, .26, .06, '#7c5cc4'); box(1.93, 4.18, .06, .32, .26, .06, '#e25555'); ball(2.7, 4.5); ball(4.2, 3.9); }
    else ball(2.2, 4.3);
  }
  const LAMPC = ['#e5484d', '#f2b01e', '#2aa79b'];
  function lampGeo(dz) { return { base: P(1.85, .45, dz), joint: P(1.78, .45, dz + .78), head: P(2.28, .6, dz + .74), pool: P(2.62, .72, dz) }; }
  function drawLamp(k, dz) {
    const g = lampGeo(dz), col = LAMPC[k], on = S.lampOn;
    cyl(1.85, .45, dz, .13, .12, .035, sh(col, .8)); ctx.strokeStyle = '#3a3a44'; ctx.lineWidth = 3.4; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.beginPath(); ctx.moveTo(g.base[0], g.base[1] - 3); ctx.lineTo(g.joint[0], g.joint[1]); ctx.lineTo(g.head[0] - 6, g.head[1] - 6); ctx.stroke(); ell(g.joint[0], g.joint[1], 3.2, 3.2, '#55555f');
    ctx.save(); ctx.translate(g.head[0], g.head[1]); ctx.rotate(.38);
    if (on) { const c = lightRGB(); ell(0, 9, 13, 5, `rgb(${c})`); }
    ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-7, -9); ctx.lineTo(7, -9); ctx.lineTo(17, 8); ctx.quadraticCurveTo(0, 13, -17, 8); ctx.closePath(); ctx.fill(); ctx.strokeStyle = sh(col, .6); ctx.lineWidth = 1; ctx.stroke(); ctx.fillStyle = 'rgba(255,255,255,.3)'; ctx.beginPath(); ctx.moveTo(-5, -7); ctx.lineTo(-1, -7); ctx.lineTo(-7, 6); ctx.lineTo(-13, 6); ctx.fill(); ctx.restore();
  }
  function drawMug(k, dz) {
    const p = P(3.9, .5, dz + .17), col = k ? '#7fb7a4' : '#f6f2ea';
    ctx.strokeStyle = sh(col, .8); ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(p[0] + 9, p[1] + 6, 5, -1.3, 1.5); ctx.stroke();
    cyl(3.9, .5, dz, .075, .088, .17, col, sh(col, 1.1)); ell(p[0], p[1], 6, 3, k ? '#b9c66a' : '#5a3a26');
    ctx.save(); ctx.lineCap = 'round';
    for (let i = 0; i < 3; i++) { const ph = (T * .32 + i / 3) % 1, x = p[0] + (i - 1) * 4, y = p[1] - 3 - ph * 34, a = Math.sin(ph * Math.PI) * .55; ctx.strokeStyle = `rgba(255,255,255,${a})`; ctx.lineWidth = 2.4 + ph * 2.5; ctx.beginPath(); ctx.moveTo(x + Math.sin(T * 1.6 + i * 2 + ph * 5) * 3, y + 9); ctx.quadraticCurveTo(x + Math.sin(T * 1.6 + i * 2 + ph * 5 + 1.2) * 6, y + 4, x + Math.sin(T * 1.6 + i * 2 + ph * 5 + 2.4) * 4, y); ctx.stroke(); }
    ctx.restore();
  }
  function phoneLit() { return S.phone === 0 && (T % 7.5) < 2.2; }
  function drawPhone(dz) {
    const lit = phoneLit();
    onFloor(dz + .006, () => { ctx.save(); ctx.translate(3.52 * 64, .93 * 64); ctx.rotate(-.25); ctx.fillStyle = 'rgba(0,0,0,.2)'; rr(-5, -9, 13, 22, 3); ctx.fill(); ctx.fillStyle = '#111827'; rr(-6.5, -11, 13, 22, 3); ctx.fill(); ctx.fillStyle = lit ? '#bfe3ff' : '#374151'; rr(-5, -9, 10, 18, 2); ctx.fill(); if (lit) { ctx.fillStyle = '#22c55e'; ctx.fillRect(-3.5, -6, 7, 3); ctx.fillStyle = '#fff'; ctx.fillRect(-3.5, -1.5, 7, 1.5); ctx.fillRect(-3.5, 1.5, 5, 1.5); } ctx.restore(); });
    if (lit) { const p = P(3.52, .93, dz), u = (T % 7.5) / 2.2, by = p[1] - 16 - Math.min(1, u * 4) * 10 + Math.sin(T * 9) * 1.2, a = u > .8 ? (1 - u) * 5 : 1; ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = '#ef4444'; rr(p[0] - 13, by - 10, 26, 16, 7); ctx.fill(); ctx.beginPath(); ctx.moveTo(p[0] - 3, by + 5); ctx.lineTo(p[0], by + 10); ctx.lineTo(p[0] + 3, by + 5); ctx.fill(); ctx.fillStyle = '#fff'; ell(p[0] - 5, by - 2, 1.7, 1.7, '#fff'); ell(p[0], by - 2, 1.7, 1.7, '#fff'); ell(p[0] + 5, by - 2, 1.7, 1.7, '#fff'); ctx.restore(); }
  }
  function drawTrash() {
    shadow(4.6, .5, .24); cyl(4.6, .5, 0, .15, .2, .5, '#8d99ae', '#3d4657'); const p = P(4.6, .5, 0);
    ctx.strokeStyle = 'rgba(255,255,255,.3)'; ctx.lineWidth = 1; ctx.beginPath(); for (let i = -2; i <= 2; i++) { ctx.moveTo(p[0] + i * 5, p[1] + 5 - Math.abs(i)); ctx.lineTo(p[0] + i * 6.6, p[1] - 30 - Math.abs(i) * .5); } ctx.stroke();
    if (S.mess >= 2) { const q = P(4.6, .5, .5); ell(q[0] - 5, q[1] - 3, 6, 5, '#f6f5f0', '#b9b8b0', 1); ell(q[0] + 5, q[1] - 1, 6, 5, '#f6f5f0', '#b9b8b0', 1); if (S.mess >= 3) ell(q[0], q[1] - 8, 6, 5, '#fff8d6', '#b9b8b0', 1); }
  }
  const BOOKC = ['#e25555', '#3d7ad6', '#f0b429', '#3f8f8a', '#7c5cc4', '#e58f6e', '#f4efe2', '#5a9e6f', '#d86f8c', '#44517a'];
  function drawShelf(k) {
    const h = k ? 1.2 : 2.4, wood = '#b98656'; shadow(.5, 2.5, .55, .1); box(.05, 1.7, 0, .55, 1.6, h, wood);
    planeX(.6, () => {
      const u0 = (RD - 3.3) * 64 + 5, w = 1.6 * 64 - 10, n = k ? 2 : 4, H = h * 64 - 8, rh = (H - (n - 1) * 4) / n; ctx.fillStyle = '#5f4029'; ctx.fillRect(u0, -h * 64 + 4, w, H);
      for (let r = 0; r < n; r++) {
        const vb = -h * 64 + 4 + (r + 1) * rh + r * 4, R = rng(100 + r * 17 + k * 5); let x = u0 + 2; const gapAt = 2 + Math.floor(R() * 5); let i = 0;
        while (x < u0 + w - 9) {
          if (i === gapAt) { const gx = x + 9; if (r % 2) { ell(gx, vb - 9, 7, 7, '#5ba3d9', '#2c6ea8', 1); ell(gx - 2, vb - 10, 3, 2.4, '#7bc47f'); ctx.fillStyle = '#6b4b34'; ctx.fillRect(gx - 4, vb - 2, 8, 2); } else { ctx.fillStyle = '#e8e2d2'; ctx.fillRect(gx - 5, vb - 8, 10, 8); ell(gx - 3, vb - 12, 4, 5, '#3fae70'); ell(gx + 3, vb - 13, 4, 6, '#2f8f5b'); } x += 20; i++; continue; }
          const bw = 6 + R() * 5.5, bh = rh * (.62 + R() * .32), c = BOOKC[Math.floor(R() * BOOKC.length)], lean = R() < .12 && x > u0 + 14;
          ctx.save(); if (lean) { ctx.translate(x + bw, vb); ctx.rotate(.22); ctx.translate(-(x + bw), -vb); }
          ctx.fillStyle = c; ctx.fillRect(x, vb - bh, bw, bh); ctx.fillStyle = 'rgba(255,255,255,.35)'; ctx.fillRect(x + 1, vb - bh + 4, bw - 2, 2); ctx.fillStyle = 'rgba(0,0,0,.18)'; ctx.fillRect(x + bw - 1.2, vb - bh, 1.2, bh); ctx.restore();
          x += bw + (lean ? 5 : .8); i++;
        }
        ctx.fillStyle = '#d2a068'; ctx.fillRect(u0 - 1, vb, w + 2, 4);
      }
    });
    if (k) { const p = P(.33, 2.1, h); ctx.fillStyle = '#6b4b34'; ctx.fillRect(p[0] - 7, p[1] - 3, 14, 3); ctx.fillRect(p[0] - 1.2, p[1] - 9, 2.4, 7); ell(p[0], p[1] - 19, 11, 11, '#5ba3d9', '#2c6ea8', 1.2); ell(p[0] - 3, p[1] - 22, 5, 3.6, '#7bc47f'); ell(p[0] + 4, p[1] - 15, 4, 3, '#7bc47f'); box(.16, 2.6, h, .3, .5, .07, '#e25555'); box(.18, 2.63, h + .07, .27, .44, .06, '#f0b429'); }
    else { box(.14, 2.0, h, .36, .5, .22, '#d9c7a3'); box(.12, 2.75, h, .3, .4, .07, '#3d7ad6'); }
  }
  function drawChair(k) {
    shadow(2.92, 1.82, .44);
    if (k === 0) {
      const c = '#b77b47', leg = (x, y) => box(x, y, 0, .07, .07, .5, c); leg(2.62, 1.5); leg(3.15, 1.5); leg(2.62, 2.03); leg(3.15, 2.03);
      box(2.6, 1.48, .5, .64, .64, .07, c, '#e9c9a0'); box(2.62, 2.05, .57, .07, .06, .66, c); box(3.15, 2.05, .57, .07, .06, .66, c); box(2.62, 2.055, .78, .6, .045, .09, c); box(2.6, 2.05, 1.03, .64, .055, .2, c);
    } else {
      const c = P(2.92, 1.82, 0), col = '#3b4a6b'; ctx.strokeStyle = '#2b2b33'; ctx.lineWidth = 4; ctx.lineCap = 'round'; ctx.beginPath(); for (let i = 0; i < 5; i++) { const a = i / 5 * TAU + .3, e = P(2.92 + Math.cos(a) * .32, 1.82 + Math.sin(a) * .32, .03); ctx.moveTo(c[0], c[1] - 6); ctx.lineTo(e[0], e[1]); } ctx.stroke();
      for (let i = 0; i < 5; i++) { const a = i / 5 * TAU + .3, e = P(2.92 + Math.cos(a) * .32, 1.82 + Math.sin(a) * .32, 0); ell(e[0], e[1] - 1, 4, 3.4, '#15151b'); }
      ctx.strokeStyle = '#8b8f99'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(c[0], c[1] - 6); ctx.lineTo(c[0], c[1] - 30); ctx.stroke();
      box(2.6, 1.5, .46, .64, .64, .13, col, '#5568a0'); box(2.52, 1.62, .59, .08, .4, .2, '#2b2b33'); box(3.24, 1.62, .59, .08, .4, .2, '#2b2b33'); box(2.64, 2.1, .62, .56, .09, .78, col);
      planeY(2.19, () => { ctx.fillStyle = 'rgba(255,255,255,.14)'; rr(2.64 * 64 + 6, -1.4 * 64 + 6, .56 * 64 - 12, 36, 6); ctx.fill(); });
    }
  }
  function drawClock(k) {
    planeX(0, () => {
      const cu = (RD - .9) * 64, cy = -2.45 * 64, r = 23, d = new Date(), s = d.getSeconds(), m = d.getMinutes() + s / 60, h = (d.getHours() % 12) + m / 60;
      ctx.fillStyle = 'rgba(0,0,0,.18)'; if (k) { rr(cu - r + 3, cy - r + 3, r * 2, r * 2, 7); ctx.fill(); } else ell(cu + 3, cy + 3, r, r, 'rgba(0,0,0,.18)');
      ctx.fillStyle = k ? '#2f3b63' : '#e5484d'; if (k) { rr(cu - r, cy - r, r * 2, r * 2, 7); ctx.fill(); } else ell(cu, cy, r, r, ctx.fillStyle);
      ell(cu, cy, r - 4, r - 4, '#fffdf7');
      if (tm.mode !== 'idle') { const tot = (tm.mode === 'focus' ? tm.focusMin : tm.breakMin) * 60, fr = clamp(tm.left / tot, 0, 1); ctx.fillStyle = tm.mode === 'focus' ? 'rgba(249,115,22,.5)' : 'rgba(16,185,129,.5)'; ctx.beginPath(); ctx.moveTo(cu, cy); ctx.arc(cu, cy, r - 5, -Math.PI / 2, -Math.PI / 2 + fr * TAU); ctx.closePath(); ctx.fill(); }
      ctx.strokeStyle = '#334155'; ctx.lineCap = 'round'; ctx.beginPath(); for (let i = 0; i < 12; i++) { const a = i / 12 * TAU, r0 = i % 3 ? r - 7 : r - 9; ctx.moveTo(cu + Math.cos(a) * r0, cy + Math.sin(a) * r0); ctx.lineTo(cu + Math.cos(a) * (r - 5.5), cy + Math.sin(a) * (r - 5.5)); } ctx.lineWidth = 1.2; ctx.stroke();
      const hand = (a, L, lw, c) => { ctx.strokeStyle = c; ctx.lineWidth = lw; ctx.beginPath(); ctx.moveTo(cu, cy); ctx.lineTo(cu + Math.sin(a) * L, cy - Math.cos(a) * L); ctx.stroke(); };
      hand(h / 12 * TAU, r - 13, 2.6, '#1e293b'); hand(m / 60 * TAU, r - 8, 1.8, '#1e293b'); hand(s / 60 * TAU, r - 7, 1, '#ef4444'); ell(cu, cy, 2, 2, '#ef4444');
      if (S.sound === 3) { const ph = (T * 1.0) % 2, w = ph < 1 ? 'カチ' : 'コチ', a = 1 - (ph % 1); ctx.font = '800 12px sans-serif'; ctx.textAlign = 'center'; ctx.fillStyle = `rgba(30,41,59,${a * .85})`; ctx.fillText(w, cu + (ph < 1 ? -36 : 36), cy - 12 - (ph % 1) * 8); }
    });
  }
  function drawBoard(k) {
    planeX(0, () => {
      const u = (RD - 4.75) * 64, v = -2.55 * 64, w = 1.2 * 64, h = 1.2 * 64;
      ctx.fillStyle = 'rgba(0,0,0,.16)'; ctx.fillRect(u + 3, v + 3, w, h);
      if (k === 0) {
        ctx.fillStyle = '#fef6e4'; ctx.fillRect(u, v, w, h); ctx.save(); ctx.beginPath(); ctx.rect(u + 5, v + 5, w - 10, h - 10); ctx.clip(); const g = ctx.createLinearGradient(0, v, 0, v + h); g.addColorStop(0, '#ffb86b'); g.addColorStop(1, '#ffe2a8'); ctx.fillStyle = g; ctx.fillRect(u, v, w, h); ell(u + w * .62, v + h * .4, 12, 12, '#fff3c4');
        ctx.fillStyle = '#5b7db1'; ctx.beginPath(); ctx.moveTo(u, v + h); ctx.lineTo(u + w * .3, v + h * .42); ctx.lineTo(u + w * .52, v + h * .78); ctx.lineTo(u + w * .72, v + h * .52); ctx.lineTo(u + w, v + h); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.moveTo(u + w * .3, v + h * .42); ctx.lineTo(u + w * .23, v + h * .56); ctx.lineTo(u + w * .31, v + h * .52); ctx.lineTo(u + w * .37, v + h * .55); ctx.fill(); ctx.fillStyle = '#3f8f8a'; ctx.fillRect(u, v + h * .84, w, h); ctx.restore(); ctx.strokeStyle = '#8a6a4a'; ctx.lineWidth = 3; ctx.strokeRect(u, v, w, h);
      } else if (k === 1) {
        ctx.fillStyle = '#fdfdfd'; ctx.fillRect(u, v, w, h); ctx.strokeStyle = '#9aa3ad'; ctx.lineWidth = 3; ctx.strokeRect(u, v, w, h); ctx.fillStyle = '#9aa3ad'; ctx.fillRect(u + 6, v + h, w - 12, 4);
        const done = Math.min(3, tm.done + (tm.mode === 'break' ? 0 : 0)); for (let i = 0; i < 4; i++) { const y = v + 14 + i * 14; ctx.strokeStyle = '#334155'; ctx.lineWidth = 1.2; ctx.strokeRect(u + 9, y - 4, 7, 7); if (i < done + 1) { ctx.strokeStyle = '#16a34a'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(u + 10, y); ctx.lineTo(u + 12.5, y + 3); ctx.lineTo(u + 17.5, y - 5); ctx.stroke(); } ctx.strokeStyle = ['#2563eb', '#dc2626', '#16a34a', '#7c3aed'][i]; ctx.lineWidth = 1.8; ctx.beginPath(); ctx.moveTo(u + 22, y); for (let x = 0; x < 34 + (i * 9) % 14; x += 4) ctx.lineTo(u + 24 + x, y + (x % 8 ? -1.6 : 1.6)); ctx.stroke(); }
        ell(u + w - 10, v + 9, 3.4, 3.4, '#ef4444'); ell(u + w - 20, v + 9, 3.4, 3.4, '#3b82f6'); ctx.fillStyle = '#fde68a'; ctx.fillRect(u + w - 26, v + h - 26, 18, 18);
      } else {
        ctx.fillStyle = '#bfe3f5'; ctx.fillRect(u, v, w, h * .78); ctx.fillStyle = '#7bc47f'; const blob = (x, y, a, b) => ell(u + x * w, v + y * h * .78, a, b, '#7bc47f'); blob(.2, .32, 9, 7); blob(.25, .62, 5, 9); blob(.52, .3, 7, 6); blob(.55, .58, 6, 9); blob(.74, .34, 12, 8); blob(.84, .7, 6, 4);
        ctx.strokeStyle = 'rgba(255,255,255,.6)'; ctx.lineWidth = .7; ctx.beginPath(); for (let i = 1; i < 4; i++) { ctx.moveTo(u, v + i * h * .78 / 4); ctx.lineTo(u + w, v + i * h * .78 / 4); ctx.moveTo(u + i * w / 4, v); ctx.lineTo(u + i * w / 4, v + h * .78); } ctx.stroke(); ctx.strokeStyle = '#6b4b34'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(u - 3, v); ctx.lineTo(u + w + 3, v); ctx.moveTo(u - 3, v + h * .78); ctx.lineTo(u + w + 3, v + h * .78); ctx.stroke(); ctx.strokeStyle = 'rgba(0,0,0,.2)'; ctx.lineWidth = 1; ctx.strokeRect(u, v, w, h * .78);
      }
    });
  }
  function drawHumid() {
    shadow(.55, 4.2, .2); cyl(.55, 4.2, 0, .17, .13, .48, '#eef2f5', '#dfe6ea'); const p = P(.55, 4.2, .48), b = P(.55, 4.2, 0);
    ctx.fillStyle = 'rgba(96,165,250,.75)'; rr(b[0] - 3.5, b[1] - 26, 7, 17, 3); ctx.fill(); ell(b[0], b[1] - 2, 2, 2, `rgba(52,211,153,${.6 + .4 * Math.sin(T * 3)})`); ell(p[0], p[1], 4, 2, '#94a3b8');
    for (let i = 0; i < 7; i++) { const ph = (T * .3 + i / 7) % 1, x = p[0] + Math.sin(ph * 5 + i * 2.1 + T * .5) * (4 + ph * 12), y = p[1] - 3 - ph * 70; ell(x, y, 4 + ph * 13, 3.5 + ph * 10, `rgba(255,255,255,${(1 - ph) * .42 * Math.min(1, ph * 6)})`); }
  }
  function drawPet(kind) {
    const b = P(3.3, 3.5, 0), cel = celeb > 0, sleep = S.tod === 3 && !cel && petWake <= 0 && petSay <= 0, jump = cel ? Math.abs(Math.sin(T * 7)) * 18 : 0;
    const body = kind ? '#c8935f' : '#f2a65a', dark = kind ? '#8b5a34' : '#d27f30', lite = '#fff4e2', ol = kind ? '#6e4526' : '#a45f1f';
    ell(b[0], b[1] + 1, 27 - jump * .4, 9 - jump * .15, 'rgba(40,30,50,.18)');
    ctx.save(); ctx.translate(b[0], b[1] - jump); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    if (sleep) {
      const br = 1 + .04 * Math.sin(T * 1.7), fl = Math.sin(T * .9) * 2.5;
      ctx.save(); ctx.scale(1, br); ell(5, -13, 30, 15.5, body, ol, 1.2); ell(-4, -7, 14, 7, lite); if (!kind) { ctx.strokeStyle = dark; ctx.lineWidth = 2.2; ctx.beginPath(); for (const x of [6, 15, 24]) { ctx.moveTo(x, -27 + (x - 15) * (x - 15) * .03); ctx.quadraticCurveTo(x + 4, -20, x + 2, -15); } ctx.stroke(); } ctx.restore();
      ctx.strokeStyle = ol; ctx.lineWidth = 8.6; ctx.beginPath(); ctx.moveTo(32, -9); ctx.quadraticCurveTo(33, 5, 8, 3.5); ctx.quadraticCurveTo(-2, 3, -8 + fl, .5); ctx.stroke(); ctx.strokeStyle = kind ? body : dark; ctx.lineWidth = 6.2; ctx.stroke();
      if (kind) { ell(-21, -10, 13.5, 12, body, ol, 1.2); ell(-30, -6, 5.5, 9, dark, ol, 1); ell(-12, -15, 5, 8, dark, ol, 1); ell(-24, -3.5, 8, 5.5, lite); ell(-27, -5, 2.4, 1.9, '#2b1d14'); }
      else { poly([[-31, -14], [-34, -27], [-23, -20]], body, ol, 1.1); poly([[-17, -21], [-11, -30], [-9, -17]], body, ol, 1.1); poly([[-30.5, -17], [-32, -24], [-26, -20]], '#f6b3bd'); ell(-21, -10, 13.5, 12, body, ol, 1.2); ell(-22, -5, 8, 5, lite); poly([[-23.4, -6.5], [-20.6, -6.5], [-22, -4.8]], '#e88a9a'); ctx.strokeStyle = dark; ctx.lineWidth = 1.8; ctx.beginPath(); ctx.moveTo(-23, -21); ctx.lineTo(-23, -17); ctx.moveTo(-20, -21.5); ctx.lineTo(-20, -17.5); ctx.stroke(); }
      ctx.strokeStyle = '#2b1d14'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.arc(-26.5, -10, 2.6, .25, Math.PI - .25); ctx.moveTo(-14.6, -10); ctx.arc(-17, -10, 2.6, .25, Math.PI - .25); ctx.stroke();
      ctx.font = '800 11px sans-serif'; ctx.textAlign = 'center'; for (let i = 0; i < 3; i++) { const ph = (T * .35 + i / 3) % 1; ctx.fillStyle = `rgba(210,225,255,${(1 - ph) * .95})`; ctx.font = `800 ${9 + ph * 7}px sans-serif`; ctx.fillText('z', -30 - ph * 14 + Math.sin(ph * 6) * 3, -30 - ph * 26); }
    } else {
      const cyc = (T + 4) % 13, st = cyc < 2.4 && !cel ? Math.sin(cyc / 2.4 * Math.PI) : 0, wag = Math.sin(T * (kind ? 11 : 2.7)) * (kind || cel ? 1 : .7), bre = Math.sin(T * 2) * .6;
      ctx.strokeStyle = ol; ctx.lineWidth = kind ? 9 : 8.4; ctx.beginPath();
      if (kind) { ctx.moveTo(17, -14); ctx.quadraticCurveTo(27 + wag * 4, -22, 26 + wag * 9, -35); } else { ctx.moveTo(15 + st * 8, -7); ctx.bezierCurveTo(40 + st * 8, -4, 44 + wag * 7, -26, 33 + wag * 13, -43 - st * 4); }
      ctx.stroke(); ctx.strokeStyle = body; ctx.lineWidth -= 2.4; ctx.stroke();
      ctx.save(); ctx.scale(1 + .34 * st, 1 - .2 * st); ell(2, -18, 19, 19 + bre * .3, body, ol, 1.2); ell(-6, -13, 9, 12, lite);
      if (!kind) { ctx.strokeStyle = dark; ctx.lineWidth = 2.2; ctx.beginPath(); for (const y of [-29, -22, -15]) { ctx.moveTo(18, y + 2); ctx.quadraticCurveTo(13, y, 9, y + 3); } ctx.stroke(); }
      ctx.restore();
      ell(-11 - st * 13, -2, 5.5, 3.6, lite, ol, 1); ell(-1 - st * 10, -1.5, 5.5, 3.6, lite, ol, 1);
      const hx = -8 - st * 15, hy = -44 + st * 17 + bre * .5; ctx.save(); ctx.translate(hx, hy); ctx.rotate(-.06 + st * .12 + (petSay > 0 ? Math.sin(T * 12) * .06 : 0));
      if (kind) { ell(-13, -1, 5.5, 10, dark, ol, 1); ell(13, -1, 5.5, 10, dark, ol, 1); }
      else { const tw = (T % 5.3) < .18 ? 2 : 0; poly([[-13, -6], [-14, -21 + tw], [-3, -12]], body, ol, 1.1); poly([[3, -12], [12, -22], [13, -6]], body, ol, 1.1); poly([[-11.5, -9], [-12.4, -17 + tw], [-6, -12]], '#f6b3bd'); poly([[5.5, -12], [10.8, -18], [11.5, -9]], '#f6b3bd'); }
      ell(0, 0, 14.5, 13, body, ol, 1.2); ell(0, 5, 9, 6.6, lite);
      if (!kind) { ctx.strokeStyle = dark; ctx.lineWidth = 1.8; ctx.beginPath(); ctx.moveTo(-3, -12); ctx.lineTo(-3, -8); ctx.moveTo(0, -12.5); ctx.lineTo(0, -8); ctx.moveTo(3, -12); ctx.lineTo(3, -8); ctx.stroke(); }
      const blink = (T % 4.3) < .15 || cel || st > .5; ctx.fillStyle = '#2b1d14'; ctx.strokeStyle = '#2b1d14'; ctx.lineWidth = 1.5;
      if (blink) { ctx.beginPath(); ctx.arc(-5.5, -.5, 2.3, Math.PI + .3, -.3); ctx.moveTo(7.6, -1.2); ctx.arc(5.5, -.5, 2.3, Math.PI + .3, -.3); ctx.stroke(); } else { ell(-5.5, -1, 2.1, 2.7, '#2b1d14'); ell(5.5, -1, 2.1, 2.7, '#2b1d14'); ell(-4.9, -1.9, .8, .8, '#fff'); ell(6.1, -1.9, .8, .8, '#fff'); }
      if (kind) { ell(0, 3.4, 2.6, 2, '#2b1d14'); ctx.strokeStyle = '#2b1d14'; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(0, 5); ctx.lineTo(0, 7); ctx.moveTo(-3.5, 7.5); ctx.quadraticCurveTo(0, 9.5, 3.5, 7.5); ctx.stroke(); ctx.fillStyle = '#f2788f'; rr(-2, 8, 4, 4.5 + Math.abs(Math.sin(T * 6)) * 1.5, 2); ctx.fill(); }
      else { poly([[-1.6, 2.6], [1.6, 2.6], [0, 4.4]], '#e88a9a'); ctx.strokeStyle = '#2b1d14'; ctx.lineWidth = 1.1; ctx.beginPath(); ctx.moveTo(0, 4.4); ctx.quadraticCurveTo(-2, 7.4, -4.4, 5.6); ctx.moveTo(0, 4.4); ctx.quadraticCurveTo(2, 7.4, 4.4, 5.6); ctx.stroke(); ctx.strokeStyle = 'rgba(60,40,30,.55)'; ctx.lineWidth = .8; ctx.beginPath(); for (const s of [-1, 1]) { ctx.moveTo(s * 8, 4); ctx.lineTo(s * 19, 2); ctx.moveTo(s * 8, 5.6); ctx.lineTo(s * 19, 6.6); } ctx.stroke(); }
      ctx.restore();
    }
    if (petSay > 0) { const a = Math.min(1, petSay * 3), w = kind ? 'わん！' : 'にゃー'; ctx.globalAlpha = a; ctx.fillStyle = '#fff'; rr(-58, -86, 54, 24, 11); ctx.fill(); ctx.beginPath(); ctx.moveTo(-22, -63); ctx.lineTo(-16, -55); ctx.lineTo(-14, -64); ctx.fill(); ctx.fillStyle = '#334155'; ctx.font = '800 13px sans-serif'; ctx.textAlign = 'center'; ctx.fillText(w, -31, -69);
      const hy = -74 - (1.6 - petSay) * 16; ctx.fillStyle = '#f472b6'; ctx.beginPath(); ctx.moveTo(14, hy + 4); ctx.bezierCurveTo(4, hy - 4, 9, hy - 10, 14, hy - 4); ctx.bezierCurveTo(19, hy - 10, 24, hy - 4, 14, hy + 4); ctx.fill(); ctx.globalAlpha = 1; }
    ctx.restore();
  }

  // ---------- 明かりと暗さ ----------
  function ambient() { const dayl = [.7, 1, .45, .03, .3][S.tod], win = S.it.window ? lerp(1, .22, curt) : 0; return clamp(.1 + S.bright / 100 * .8 + dayl * win * .42, 0, 1); }
  function drawDark(amb) {
    const a = Math.pow(1 - amb, 1.2) * .8; if (a < .015) return 0;
    dx.setTransform(1, 0, 0, 1, 0, 0); dx.globalCompositeOperation = 'source-over'; dx.clearRect(0, 0, dk.width, dk.height); dx.setTransform(sc, 0, 0, sc, 0, 0);
    const t = .14, C = P(RW, RD), D = P(0, RD), sil = [P(-t, RD, RH), P(-t, -t, RH), P(RW, -t, RH), P(RW, -t, -.22), [C[0], C[1] + 14], [D[0], D[1] + 14], P(-t, RD, -.22)]; dx.beginPath(); sil.forEach((q, i) => i ? dx.lineTo(q[0], q[1]) : dx.moveTo(q[0], q[1])); dx.closePath();
    dx.fillStyle = `rgba(${S.tod === 2 ? '46,22,40' : S.tod === 3 ? '10,14,44' : '22,24,44'},${a})`; dx.fill(); dx.globalCompositeOperation = 'destination-out';
    const dz = S.it.desk ? 1 : 0;
    if (S.it.lamp && S.lampOn && scaleOf('lamp') !== 0) { const g = lampGeo(dz), fl = 1 + .03 * Math.sin(T * 7.3) + .02 * Math.sin(T * 13.1); dx.save(); dx.translate(g.pool[0], g.pool[1] - 8); dx.scale(1, .62); const gr = dx.createRadialGradient(0, 0, 8, 0, 0, 215 * fl); gr.addColorStop(0, 'rgba(0,0,0,.96)'); gr.addColorStop(.35, 'rgba(0,0,0,.7)'); gr.addColorStop(.7, 'rgba(0,0,0,.25)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); dx.fillStyle = gr; dx.beginPath(); dx.arc(0, 0, 215 * fl, 0, TAU); dx.fill(); dx.restore(); }
    if (S.it.window && scaleOf('window') !== 0) { const dayl = [.8, .95, .7, .35, .45][S.tod] * (1 - curt * .7), [x0, x1, z0, z1] = WIN; dx.fillStyle = `rgba(0,0,0,${dayl})`; const q = [P(x0, 0, z0), P(x1, 0, z0), P(x1, 0, z1), P(x0, 0, z1)]; dx.beginPath(); dx.moveTo(q[0][0], q[0][1]); for (let i = 1; i < 4; i++) dx.lineTo(q[i][0], q[i][1]); dx.fill();
      const sp = shaftPolys(); if (sp) { dx.save(); floorClip(dx); dx.fillStyle = `rgba(0,0,0,${Math.min(.8, sp.a * 1.3)})`; sp.polys.forEach(p => { dx.beginPath(); dx.moveTo(p[0][0], p[0][1]); for (let i = 1; i < 4; i++) dx.lineTo(p[i][0], p[i][1]); dx.fill(); }); dx.restore(); } }
    if (S.it.desk && phoneLit()) { const p = P(3.52, .93, dz); const gr = dx.createRadialGradient(p[0], p[1] - 6, 2, p[0], p[1] - 6, 46); gr.addColorStop(0, 'rgba(0,0,0,.8)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); dx.fillStyle = gr; dx.beginPath(); dx.arc(p[0], p[1] - 6, 46, 0, TAU); dx.fill(); }
    if (S.it.humid) { const b = P(.55, 4.2, 0); const gr = dx.createRadialGradient(b[0], b[1] - 12, 1, b[0], b[1] - 12, 22); gr.addColorStop(0, 'rgba(0,0,0,.6)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); dx.fillStyle = gr; dx.beginPath(); dx.arc(b[0], b[1] - 12, 22, 0, TAU); dx.fill(); }
    dx.globalCompositeOperation = 'source-over';
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(dk, 0, 0); ctx.restore(); return a;
  }
  function drawGlow(amb) {
    const c = lightRGB(), dz = S.it.desk ? 1 : 0; ctx.save(); ctx.globalCompositeOperation = 'lighter';
    if (S.bright > 0) { const g = ctx.createRadialGradient(OX, 30, 10, OX, 30, 420); g.addColorStop(0, `rgba(${c},${S.bright / 100 * .16})`); g.addColorStop(1, `rgba(${c},0)`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, HH); }
    if (S.it.lamp && S.lampOn && scaleOf('lamp') !== 0) {
      const g = lampGeo(dz), fl = 1 + .03 * Math.sin(T * 7.3) + .02 * Math.sin(T * 13.1), k = (.42 + .58 * (1 - amb)) * fl, hx = g.head[0] + 3, hy = g.head[1] + 9;
      const cg = ctx.createLinearGradient(hx, hy, g.pool[0], g.pool[1]); cg.addColorStop(0, `rgba(${c},${.2 * k})`); cg.addColorStop(1, `rgba(${c},0)`); ctx.fillStyle = cg; ctx.beginPath(); ctx.moveTo(hx - 12, hy - 3); ctx.lineTo(hx + 12, hy + 4); ctx.lineTo(g.pool[0] + 52, g.pool[1] + 4); ctx.lineTo(g.pool[0] - 48, g.pool[1] - 6); ctx.closePath(); ctx.fill();
      ctx.save(); ctx.translate(g.pool[0], g.pool[1] - 2); ctx.scale(1, .5); const pg = ctx.createRadialGradient(0, 0, 4, 0, 0, 105); pg.addColorStop(0, `rgba(${c},${.42 * k})`); pg.addColorStop(.6, `rgba(${c},${.16 * k})`); pg.addColorStop(1, `rgba(${c},0)`); ctx.fillStyle = pg; ctx.beginPath(); ctx.arc(0, 0, 105, 0, TAU); ctx.fill(); ctx.restore();
      const hg = ctx.createRadialGradient(hx, hy, 1, hx, hy, 34); hg.addColorStop(0, `rgba(${c},${.6 * k})`); hg.addColorStop(1, `rgba(${c},0)`); ctx.fillStyle = hg; ctx.beginPath(); ctx.arc(hx, hy, 34, 0, TAU); ctx.fill();
    }
    ctx.restore();
  }
  function drawAir() {
    if (S.temp > 28) { ctx.save(); ctx.strokeStyle = `rgba(239,90,60,${Math.min(.5, (S.temp - 28) * .09)})`; ctx.lineWidth = 2; ctx.lineCap = 'round'; for (let i = 0; i < 7; i++) { const ph = (T * .25 + i / 7) % 1, x = 90 + i * 84 + Math.sin(i * 3) * 20, y = 520 - ph * 300; ctx.globalAlpha = Math.sin(ph * Math.PI); ctx.beginPath(); for (let k = 0; k <= 4; k++) { const yy = y - k * 9, xx = x + Math.sin(k * 1.6 + T * 3 + i) * 5; k ? ctx.lineTo(xx, yy) : ctx.moveTo(xx, yy); } ctx.stroke(); } ctx.restore(); }
    if (S.temp < 18) { ctx.save(); const R = rng(9), a = Math.min(.9, (18 - S.temp) * .14); for (let i = 0; i < 22; i++) { const x = R() * W, sp = .03 + R() * .04, ph = (R() + T * sp) % 1, y = 40 + ph * 500, tw = .5 + .5 * Math.sin(T * 3 + i); ctx.strokeStyle = `rgba(190,225,255,${a * tw})`; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(x - 3, y); ctx.lineTo(x + 3, y); ctx.moveTo(x, y - 3); ctx.lineTo(x, y + 3); ctx.stroke(); } ctx.restore(); }
    if (S.sound === 1 || S.sound === 2) { const p = P(292 / 64, 0, 150 / 64); ctx.save(); ctx.textAlign = 'center'; for (let i = 0; i < 4; i++) { const ph = (T * .28 + i / 4) % 1, x = p[0] + 14 + ph * 44 + Math.sin(ph * 7 + i) * 6, y = p[1] - 6 - ph * 46, a = Math.sin(ph * Math.PI) * .9; if (S.sound === 2) { ctx.fillStyle = `rgba(${S.wall === 7 ? '255,236,180' : '120,72,40'},${a})`; ctx.font = `800 ${13 + (i % 2) * 4}px sans-serif`; ctx.fillText(i % 2 ? '♪' : '♫', x, y); } else { ctx.fillStyle = `rgba(96,165,250,${a})`; ctx.beginPath(); ctx.moveTo(x, y - 6); ctx.bezierCurveTo(x + 5, y, x + 4, y + 5, x, y + 5); ctx.bezierCurveTo(x - 4, y + 5, x - 5, y, x, y - 6); ctx.fill(); } } ctx.restore(); }
  }
  function drawParts() {
    parts.forEach(p => { const u = p.t / p.life, a = 1 - u; ctx.fillStyle = p.col; ctx.globalAlpha = a; const r = p.r * (1 - u * .5); ctx.beginPath(); for (let i = 0; i < 8; i++) { const an = i / 8 * TAU + p.t * 4, rr2 = i % 2 ? r * .45 : r; ctx.lineTo(p.x + Math.cos(an) * rr2, p.y + Math.sin(an) * rr2); } ctx.fill(); }); ctx.globalAlpha = 1;
  }
  function drawConf() {
    conf.forEach(c => { ctx.save(); ctx.translate(c.x, c.y); ctx.rotate(c.r); ctx.globalAlpha = Math.min(1, c.life); ctx.fillStyle = c.col; ctx.fillRect(-c.w / 2, -c.h / 2 * Math.cos(c.r * 2.3), c.w, c.h * Math.cos(c.r * 2.3)); ctx.restore(); });
    if (celeb > 0) { ctx.save(); const a = Math.min(1, celeb), bob = Math.sin(T * 5) * 3; ctx.globalAlpha = a; ctx.textAlign = 'center'; ctx.font = '900 30px sans-serif'; ctx.lineWidth = 6; ctx.strokeStyle = '#fff'; ctx.lineJoin = 'round'; ctx.strokeText('おつかれさま！', OX, 96 + bob); ctx.fillStyle = '#f59e0b'; ctx.fillText('おつかれさま！', OX, 96 + bob); ctx.restore(); }
  }

  // ---------- 全体をえがく ----------
  function resize() { const r = cv.getBoundingClientRect(); if (!r.width) return; const dpr = Math.min(2, window.devicePixelRatio || 1), w = Math.round(r.width * dpr), h = Math.round(r.width * HH / W * dpr); if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; dk.width = w; dk.height = h; } sc = w / W; }
  function draw() {
    resize(); if (!cv.width) return; hits = [];
    ctx.setTransform(sc, 0, 0, sc, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
    const bc = [['#fdf4e6', '#f3dcc6'], ['#eef5fc', '#d5e4f3'], ['#fbdcc6', '#d8b4cc'], ['#1a2147', '#2f3a6e'], ['#cdd5de', '#a9b5c3']][S.tod], bg = ctx.createLinearGradient(0, 0, 0, HH); bg.addColorStop(0, bc[0]); bg.addColorStop(1, bc[1]); ctx.fillStyle = bg; ctx.fillRect(0, 0, W, HH);
    ctx.save(); ctx.translate(OX, OY + RD * 32 + 30); ctx.scale(1, .5); const gs = ctx.createRadialGradient(0, 0, 150, 0, 0, 345); gs.addColorStop(0, 'rgba(30,35,70,.3)'); gs.addColorStop(1, 'rgba(30,35,70,0)'); ctx.fillStyle = gs; ctx.beginPath(); ctx.arc(0, 0, 345, 0, TAU); ctx.fill(); ctx.restore();
    const it = S.it, dz = it.desk ? 1 : 0, dk0 = it.desk - 1;
    drawFloor();
    item('rug', P(2.8, 3, 0), bb3(1.4, 1.8, 0, 4.3, 4.2, 0), drawRug);
    drawWalls();
    item('window', P(3.15, 0, 2), bb3(2.1, 0, 1.1, 4.2, 0, 3), drawWindow);
    item('clock', P(0, .9, 2.45), bb3(0, .5, 2.05, 0, 1.3, 2.85), drawClock);
    item('board', P(0, 4.15, 1.95), bb3(0, 3.5, 1.3, 0, 4.8, 2.6), drawBoard);
    drawShaft();
    item('plant', P(.72, .62, 0), [P(.72, .62)[0] - 62, P(.72, .62, 1.9)[1], P(.72, .62)[0] + 62, P(.72, .62)[1] + 10], drawPlant);
    item('desk', P(2.85, .7, 0), bb3(1.5, .12, 0, 4.2, 1.2, 1), drawDesk);
    if (!it.desk || scaleOf('desk') !== 0) {
      if (it.desk) drawMessDesk(dz);
      item('lamp', P(1.85, .45, dz), [P(1.85, .45, dz)[0] - 16, P(1.85, .45, dz + .95)[1], P(2.28, .6, dz)[0] + 22, P(1.85, .45, dz)[1] + 8], k => drawLamp(k, dz));
      if (it.desk) drawStudy(dz);
      item('mug', P(3.9, .5, dz), [P(3.9, .5, dz)[0] - 12, P(3.9, .5, dz + .45)[1], P(3.9, .5, dz)[0] + 16, P(3.9, .5, dz)[1] + 8], k => drawMug(k, dz));
      if (it.desk && S.phone === 0) drawPhone(dz);
    }
    drawMessFloor(false);
    item('trash', P(4.6, .5, 0), bb3(4.4, .3, 0, 4.8, .7, .6), drawTrash);
    item('shelf', P(.35, 2.5, 0), bb3(.05, 1.7, 0, .6, 3.3, it.shelf === 2 ? 1.7 : 2.6), drawShelf);
    item('chair', P(2.92, 1.8, 0), bb3(2.55, 1.45, 0, 3.3, 2.2, 1.3), drawChair);
    if (it.desk === 2 && scaleOf('desk') !== 0) drawWing();
    item('humid', P(.55, 4.2, 0), [P(.55, 4.2)[0] - 18, P(.55, 4.2, .6)[1], P(.55, 4.2)[0] + 18, P(.55, 4.2)[1] + 10], drawHumid);
    item('pet', P(3.3, 3.5, 0), [P(3.3, 3.5)[0] - 34, P(3.3, 3.5)[1] - 66, P(3.3, 3.5)[0] + 50, P(3.3, 3.5)[1] + 8], drawPet);
    drawMessFloor(true);
    drawBeam();
    const amb = ambient(); drawDark(amb); drawGlow(amb); drawAir(); drawParts(); drawConf();
  }

  // ---------- 集中しやすさ ----------
  const pw = (x, pts) => { for (let i = 1; i < pts.length; i++) if (x <= pts[i][0]) { const [x0, y0] = pts[i - 1], [x1, y1] = pts[i]; return y0 + (y1 - y0) * (x - x0) / (x1 - x0); } return pts[pts.length - 1][1]; };
  function calc() {
    const it = S.it, win = it.window ? (it.window === 1 ? 1 : .2) : 0, dayl = [.7, 1, .45, .03, .3][S.tod];
    const lux = Math.round((S.bright / 100 * 500 + (it.lamp && S.lampOn ? 400 : 0) + dayl * win * 300) / 10) * 10;
    const light = Math.round(pw(lux, [[0, 5], [150, 30], [300, 60], [500, 85], [750, 100], [5000, 100]]));
    const t = S.temp, temp = t >= 18 && t <= 28 ? 100 : Math.max(0, 100 - (t < 18 ? 18 - t : t - 28) * 14);
    const sound = [100, 80, 60, 90][S.sound], mess = [100, 80, 50, 25][S.mess], phone = [40, 85, 100][S.phone], pose = it.desk && it.chair ? 100 : it.desk ? 55 : it.chair ? 45 : 30;
    const total = Math.round(light * .22 + temp * .16 + sound * .16 + mess * .14 + phone * .18 + pose * .14);
    return { total, light, temp, sound, mess, phone, pose, lux };
  }
  function advice(f) {
    const it = S.it;
    return [
      ['💡 明るさ', f.light, f.lux < 300 ? '手元が暗めです。部屋の明かりを上げるか、スタンドライトをつけてみましょう。' : f.lux < 500 ? '教室の下限（300ルクス）はこえています。もう少し明るくすると、文字が読みやすくなります。' : f.lux < 750 ? '教室で望ましいとされる明るさ（500ルクス以上）です。スタンドライトを足すと、家での勉強のめやす（750ルクス）に近づきます。' : '家での勉強・読書のめやす（750ルクス）に届いています。'],
      ['🌡 温度', f.temp, S.temp < 18 ? '少し寒そうです。教室では18℃以上が望ましいとされています。' : S.temp > 28 ? '少し暑そうです。教室では28℃以下が望ましいとされています。' : '教室で望ましいとされる18〜28℃の中です。'],
      ['🔈 音', f.sound, ['しずかな部屋です。', '雨の音が流れています。落ち着く人もいれば、気になる人もいます。', 'カフェのような音がしています。にぎやかな音が合う人もいますが、気が散るときはしずかにしてみましょう。', '時計の音だけがしています。気になるときは、時計を外してみましょう。'][S.sound]],
      ['🧹 ちらかり', f.mess, ['つくえの上がすっきりしています。', '少し物が出ています。今使うものだけにすると、始めやすくなります。', '物が多めです。目に入ると気が散りやすいと言われています。', 'かなりちらかっています。まずは、つくえの上だけ片づけてみましょう。'][S.mess]],
      ['📱 スマホ', f.phone, ['つくえの上にあります。通知が光ると、ついさわりたくなります。見えない所に置くと気が散りにくいと言われています。', '引き出しの中にしまってあります。見えないので、気が散りにくくなります。', '別の部屋に置いてあります。取りに行くのが少しめんどうなくらいが、ちょうどよいと言われています。'][S.phone]],
      ['🪑 姿勢', f.pose, it.desk && it.chair ? 'つくえといすがそろっています。' : it.desk ? 'いすがありません。座って書けるいすを置いてみましょう。' : it.chair ? 'つくえがありません。ノートを広げられるつくえを置いてみましょう。' : 'つくえもいすもありません。まず、つくえといすを置いてみましょう。'],
    ];
  }

  // ---------- タイマー ----------
  const KEY = 'shimulabo_jishushitsu_v1';
  const today = () => { const d = new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };
  function loadStore() { let o = null; try { o = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) { } if (!o || typeof o !== 'object') o = {}; if (!Array.isArray(o.rooms)) o.rooms = []; if (!o.today || o.today.d !== today() || !isFinite(o.today.sec)) o.today = { d: today(), sec: 0 }; return o; }
  let store = loadStore(), unsaved = 0;
  function saveStore(quiet) { try { localStorage.setItem(KEY, JSON.stringify(store)); return true; } catch (e) { if (!quiet) flash('保存できませんでした（ブラウザの設定を確認してください）'); return false; } }
  function addToday(sec) { if (store.today.d !== today()) store.today = { d: today(), sec: 0 }; store.today.sec += sec; unsaved += sec; if (unsaved >= 15) { unsaved = 0; saveStore(true); } }
  function celebrate() {
    celeb = 4.5; petWake = 8; const cols = ['#f43f5e', '#f59e0b', '#22c55e', '#3b82f6', '#a855f7', '#fde047'];
    for (let i = 0; i < 90; i++) conf.push({ x: Math.random() * W, y: -20 - Math.random() * 220, vx: (Math.random() - .5) * 40, vy: 90 + Math.random() * 120, r: Math.random() * 6, vr: (Math.random() - .5) * 8, w: 5 + Math.random() * 5, h: 8 + Math.random() * 6, col: cols[i % 6], life: 4 + Math.random() * 1.5 });
    ['lamp', 'pet', 'plant', 'mug', 'clock'].forEach((id, i) => { if (S.it[id]) anim[id] = { t: T + i * .12, k: 'tap' }; });
  }
  function tickTimer(dt) {
    let d = dt, guard = 0;
    while (d > 0 && tm.run && guard++ < 50) {
      const use = Math.min(d, tm.left); tm.left -= use; d -= use; if (tm.mode === 'focus') addToday(use);
      if (tm.left <= 1e-6) {
        if (tm.mode === 'focus') { tm.done++; tm.mode = 'break'; tm.left = tm.breakMin * 60; celebrate(); unsaved = 0; saveStore(true); flash(`🎉 ${tm.focusMin}分おつかれさま！ ${tm.breakMin}分休けいしましょう`, 4000); }
        else { tm.mode = 'idle'; tm.run = false; tm.left = tm.focusMin * 60; flash('休けいおわり。もう1回やるときは「スタート」をおしてください', 4000); }
      }
    }
  }
  function timer(cmd) {
    if (cmd === 'start') { if (tm.mode === 'idle') { tm.mode = 'focus'; tm.left = tm.focusMin * 60; wr = 0; } tm.run = true; flash(tm.mode === 'focus' ? '集中タイム、スタート！' : '休けい中です'); }
    else if (cmd === 'pause') { if (tm.mode !== 'idle') { tm.run = false; unsaved = 0; saveStore(true); flash('一時停止しました'); } }
    else if (cmd === 'reset') { tm.mode = 'idle'; tm.run = false; tm.left = tm.focusMin * 60; unsaved = 0; saveStore(true); }
    uiTimer(true);
  }
  const mmss = s => { s = Math.max(0, Math.ceil(s - 1e-6)); return String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0'); };
  let lastTU = '';
  function uiTimer(force) {
    const t = mmss(tm.left), key = t + tm.mode + tm.run + Math.floor(store.today.sec / 60) + tm.done; if (!force && key === lastTU) return; lastTU = key;
    const lab = tm.mode === 'focus' ? (tm.run ? '集中タイム' : '集中タイム（一時停止中）') : tm.mode === 'break' ? (tm.run ? '休けい' : '休けい（一時停止中）') : 'じゅんび中';
    $('tmT').textContent = t; $('jrBarT').textContent = t; $('tmM').textContent = lab; $('tmM').className = tm.mode === 'focus' ? 'f' : tm.mode === 'break' ? 'b' : ''; $('jrBarL').textContent = tm.mode === 'idle' ? '⏱ タイマー' : (tm.mode === 'focus' ? '✏️ ' : '☕ ') + lab;
    const tot = (tm.mode === 'break' ? tm.breakMin : tm.focusMin) * 60; $('jrBarF').style.width = (tm.mode === 'idle' ? 0 : clamp(1 - tm.left / tot, 0, 1) * 100).toFixed(1) + '%'; $('jrBar').classList.toggle('brk', tm.mode === 'break');
    $('tmGo').textContent = tm.mode === 'idle' ? '▶ スタート' : tm.run ? '▶ 動いています' : '▶ つづける'; $('tmGo').disabled = tm.run; $('tmGo').style.opacity = tm.run ? .55 : 1;
    const m = Math.floor(store.today.sec / 60); $('tmToday').textContent = m >= 60 ? Math.floor(m / 60) + '時間' + (m % 60) + '分' : m + '分'; $('tmDone').textContent = tm.done;
  }

  // ---------- 画面の部品 ----------
  let msgT = 0;
  function flash(s, ms) { const el = $('jrMsg'); el.textContent = s; el.classList.add('show'); clearTimeout(msgT); msgT = setTimeout(() => el.classList.remove('show'), ms || 2200); }
  function renderChips() {
    $('jrChips').innerHTML = ITEMS.map(([id, e, n, ks]) => { const v = S.it[id]; return `<div class="jr-chip${v ? ' on' : ''}"><button type="button" class="tg" data-id="${id}" aria-pressed="${v ? 'true' : 'false'}">${e} ${n}</button>${v && ks.length > 1 ? `<button type="button" class="kd" data-k="${id}" aria-label="${n}の種類を変える">${ks[v - 1]} ↻</button>` : ''}</div>`; }).join('');
    document.querySelectorAll('#jrPhone button').forEach((b, i) => b.classList.toggle('on', i === S.phone));
  }
  function seg(id, arr, key) { const el = $(id); el.innerHTML = arr.map((n, i) => `<button type="button" data-v="${i}">${n}</button>`).join(''); el.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; S[key] = +b.dataset.v; changed(); }); }
  function syncUI() {
    renderChips();
    [['jrFloor', 'floor'], ['jrTod', 'tod'], ['jrSound', 'sound']].forEach(([id, k]) => document.querySelectorAll('#' + id + ' button').forEach((b, i) => b.classList.toggle('on', i === S[k])));
    document.querySelectorAll('#jrWall button').forEach((b, i) => b.classList.toggle('on', i === S.wall));
    $('kBright').value = S.bright; $('kTone').value = S.tone; $('kTemp').value = S.temp; $('kMess').value = S.mess;
    $('vBright').textContent = S.bright === 0 ? '消す' : S.bright < 35 ? '暗め' : S.bright < 70 ? 'ふつう' : '明るい'; $('vTone').textContent = S.tone < 30 ? '昼白色（白っぽい）' : S.tone < 70 ? '温白色（中間）' : '電球色（オレンジっぽい）'; $('vTemp').textContent = S.temp + '℃'; $('vMess').textContent = MESS[S.mess];
    document.querySelectorAll('#jrPre button').forEach(b => b.classList.toggle('on', b.dataset.p === preName));
    const f = calc(); $('jrScore').textContent = f.total; $('mTotal').textContent = f.total; $('mBig').style.width = f.total + '%';
    $('mLux').textContent = `手元の明るさ（めやす）：およそ ${f.lux} ルクス　／　室温 ${S.temp}℃`;
    $('mRows').innerHTML = advice(f).map(([n, v, a]) => `<div class="jr-row"><b>${n}</b><i><u class="${v < 50 ? 'lo' : v < 80 ? 'mid' : ''}" style="width:${v}%"></u></i><em>${v}</em><p>${a}</p></div>`).join('');
    $('jrEnv').textContent = `${['🌅', '☀️', '🌇', '🌙', '🌧'][S.tod]} ${TODS[S.tod]}・${S.temp}℃・${['🔇', '🌧', '☕', '🕒'][S.sound]} ${SOUNDS[S.sound]}`;
    if (!nameEdited) $('jrName').value = autoName();
  }
  function autoName() { return preName && PRE[preName] ? PRE[preName].n + 'の自習室' : 'わたしの自習室'; }
  function changed(keepPre) { if (!keepPre) preName = ''; syncUI(); }
  function setItem(id, v, quiet) {
    const was = S.it[id]; if (was && !v) puff(id, '#cbd5e1'); S.it[id] = v; if (v) { anim[id] = { t: T, k: 'pop' }; if (!was) puff(id, '#fde68a'); }
    if (id === 'desk' && v && !was) ['lamp', 'mug'].forEach(k => { if (S.it[k]) anim[k] = { t: T + .12, k: 'pop' }; });
    changed(); if (!quiet) flash(v ? `${IDX[id][2]}を置きました${IDX[id][3].length > 1 ? '（' + IDX[id][3][v - 1] + '）' : ''}` : `${IDX[id][2]}を外しました`);
  }
  function cycle(id) { const n = IDX[id][3].length; if (n < 2 || !S.it[id]) return; S.it[id] = S.it[id] % n + 1; anim[id] = { t: T, k: 'pop' }; changed(); flash(`${IDX[id][2]}：${IDX[id][3][S.it[id] - 1]}`); }
  function applyRoom(o, name) {
    S = clone(o); delete S.n; ITEMS.forEach(([id]) => { if (!(S.it[id] >= 0)) S.it[id] = 0; }); preName = name || '';
    curt = S.it.window === 2 ? 1 : 0; let i = 0; ['rug', 'window', 'clock', 'board', 'plant', 'desk', 'lamp', 'mug', 'trash', 'shelf', 'chair', 'humid', 'pet'].forEach(id => { if (S.it[id]) anim[id] = { t: T + .08 + (i++) * .07, k: 'pop' }; });
    syncUI();
  }
  function randomRoom() {
    const r = n => Math.floor(Math.random() * n), o = { it: {}, phone: r(3), wall: r(WALLS.length), floor: r(4), tone: r(21) * 5, bright: 20 + r(17) * 5, temp: 16 + r(15), sound: r(4), mess: r(4), tod: r(5), lampOn: true };
    ITEMS.forEach(([id, , , ks]) => { const p = id === 'desk' || id === 'chair' ? .92 : id === 'window' ? .9 : .7; o.it[id] = Math.random() < p ? 1 + r(Math.max(1, ks.length)) : 0; }); if (o.it.window === 2 && Math.random() < .7) o.it.window = 1;
    return o;
  }

  // ---------- 操作 ----------
  $('jrPre').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; nameEdited = false; if (b.dataset.p === 'random') { applyRoom(randomRoom(), ''); flash('🎲 おまかせで作りました'); } else { applyRoom(PRE[b.dataset.p], b.dataset.p); flash(PRE[b.dataset.p].n + 'の部屋にしました'); } });
  $('jrChips').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.id) setItem(b.dataset.id, S.it[b.dataset.id] ? 0 : 1); else if (b.dataset.k) cycle(b.dataset.k); });
  $('jrPhone').innerHTML = PHONES.map((n, i) => `<button type="button" data-v="${i}">${n}</button>`).join('');
  $('jrPhone').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; S.phone = +b.dataset.v; if (S.it.desk) anim.desk = { t: T, k: 'tap' }; changed(); flash('スマホ：' + PHONES[S.phone] + (S.phone === 0 && !S.it.desk ? '（つくえがないので見えません）' : '')); });
  $('jrWall').innerHTML = WALLS.map(([n, c], i) => `<button type="button" data-v="${i}" style="background:${c}" aria-label="${n}" title="${n}"></button>`).join('');
  $('jrWall').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; S.wall = +b.dataset.v; changed(); });
  seg('jrFloor', FLOORS, 'floor'); seg('jrTod', TODS, 'tod'); seg('jrSound', SOUNDS, 'sound');
  [['kBright', 'bright'], ['kTone', 'tone'], ['kTemp', 'temp'], ['kMess', 'mess']].forEach(([id, k]) => $(id).addEventListener('input', () => { S[k] = +$(id).value; changed(); }));
  $('kFocus').addEventListener('input', () => { tm.focusMin = +$('kFocus').value; $('vFocus').textContent = tm.focusMin + '分'; if (tm.mode === 'idle') tm.left = tm.focusMin * 60; uiTimer(true); });
  $('kBreak').addEventListener('input', () => { tm.breakMin = +$('kBreak').value; $('vBreak').textContent = tm.breakMin + '分'; });
  $('tmGo').addEventListener('click', () => timer('start')); $('tmPause').addEventListener('click', () => timer('pause')); $('tmReset').addEventListener('click', () => { timer('reset'); flash('タイマーをリセットしました'); });
  $('jrName').addEventListener('input', () => { nameEdited = $('jrName').value.trim() !== ''; });
  cv.addEventListener('click', e => {
    const r = cv.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * W, y = (e.clientY - r.top) / r.width * W;
    for (let i = hits.length - 1; i >= 0; i--) { const h = hits[i]; if (x >= h[1] && x <= h[3] && y >= h[2] && y <= h[4]) { tap(h[0]); return; } }
  });
  function tap(id) {
    if (id === 'lamp') { S.lampOn = !S.lampOn; anim.lamp = { t: T, k: 'tap' }; changed(true); flash(S.lampOn ? '💡 ライトをつけました' : 'ライトを消しました'); }
    else if (id === 'window') { S.it.window = S.it.window === 1 ? 2 : 1; changed(true); flash(S.it.window === 1 ? 'カーテンを開けました' : 'カーテンを閉めました'); }
    else if (id === 'pet') { petSay = 1.6; petWake = 6; anim.pet = { t: T, k: 'tap' }; }
    else if (IDX[id][3].length > 1) cycle(id);
    else { anim[id] = { t: T, k: 'tap' }; flash(IDX[id][2]); }
  }

  // ---------- 保存 ----------
  function esc(s) { return String(s).replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch])); }
  function thumb() { const t = document.createElement('canvas'); t.width = 170; t.height = 145; t.getContext('2d').drawImage(cv, 0, 0, 170, 145); return t.toDataURL('image/jpeg', .7); }
  function renderBook() {
    const b = store.rooms; $('jrBookEmpty').style.display = b.length ? 'none' : '';
    $('jrBook').innerHTML = b.map((p, i) => `<div class="jr-card" data-i="${i}"><img src="${p.img}" alt="${esc(p.name)}" width="170" height="145"><b>${esc(p.name)}</b><span>集中しやすさ ${p.score}</span><div class="jr-cbtn"><button type="button" data-a="open">開く</button><button type="button" data-a="del" aria-label="消す">🗑</button></div></div>`).join('');
  }
  $('jrSave').addEventListener('click', () => {
    if (store.rooms.length >= 6) { flash('保存は6部屋までです。どれかを消してください'); return; }
    draw(); store.rooms.unshift({ name: $('jrName').value.trim() || autoName(), s: clone(S), score: calc().total, img: thumb() });
    if (saveStore()) { renderBook(); flash('💾 部屋を保存しました'); } else store.rooms.shift();
  });
  $('jrBook').addEventListener('click', e => {
    const btn = e.target.closest('button'), card = e.target.closest('.jr-card'); if (!btn || !card) return; const i = +card.dataset.i, p = store.rooms[i]; if (!p) return;
    if (btn.dataset.a === 'open') { nameEdited = true; $('jrName').value = p.name; applyRoom(p.s, ''); flash(`「${p.name}」を開きました`); $('jrWrap').scrollIntoView({ behavior: 'smooth', block: 'center' }); }
    if (btn.dataset.a === 'del') { if (!confirm(`「${p.name}」を消しますか？`)) return; store.rooms.splice(i, 1); saveStore(); renderBook(); }
  });

  // ---------- シェア ----------
  function shareText() { const f = calc(), n = ITEMS.filter(a => S.it[a[0]]).length; return `自分だけの自習室「${$('jrName').value.trim() || autoName()}」を作りました。置いたもの${n}こ・集中しやすさ${f.total}点（めやす）📚`; }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flash('コピーしました'); } catch (e) { flash('コピーできませんでした'); } });

  // ---------- 動かす ----------
  function animTick(dt) {
    T += dt; const ct = S.it.window === 2 ? 1 : 0; curt += (ct - curt) * Math.min(1, dt * 4);
    if (tm.mode === 'focus' && tm.run) { if (flip > 0) { flip += dt / .7; if (flip >= 1) { flip = 0; wr = 0; } } else { wr += dt / 9; if (wr >= 1) { wr = 1; flip = .001; } } }
    if (celeb > 0) celeb -= dt; if (petSay > 0) petSay -= dt; if (petWake > 0) petWake -= dt;
    for (let i = parts.length - 1; i >= 0; i--) { const p = parts[i]; p.t += dt; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 120 * dt; if (p.t >= p.life) parts.splice(i, 1); }
    for (let i = conf.length - 1; i >= 0; i--) { const c = conf[i]; c.x += (c.vx + Math.sin(T * 3 + i) * 20) * dt; c.y += c.vy * dt; c.r += c.vr * dt; c.life -= dt; if (c.life <= 0 || c.y > HH + 20) conf.splice(i, 1); }
  }
  let lastReal = performance.now(), tPrev = performance.now();
  function realTick() { const now = performance.now(), dt = Math.max(0, (now - lastReal) / 1000); lastReal = now; if (tm.run) { tickTimer(dt); } uiTimer(); }
  function loop(now) { const dt = Math.min(.1, Math.max(0, (now - tPrev) / 1000)); tPrev = now; realTick(); animTick(dt); draw(); requestAnimationFrame(loop); }
  setInterval(realTick, 1000);
  document.addEventListener('visibilitychange', () => { if (unsaved > 0) { unsaved = 0; saveStore(true); } });
  window.addEventListener('pagehide', () => { if (unsaved > 0) saveStore(true); });
  $('vFocus').textContent = tm.focusMin + '分'; $('vBreak').textContent = tm.breakMin + '分';
  applyRoom(PRE.cafe, 'cafe'); renderBook(); uiTimer(true);
  requestAnimationFrame(loop);

  // ---------- テスト用 ----------
  window.__t = {
    step(sec) { sec = Math.max(0, +sec || 0); lastReal = performance.now(); if (tm.run) tickTimer(sec); let a = Math.min(sec, 6); while (a > 1e-9) { const d = Math.min(1 / 30, a); animTick(d); a -= d; } if (sec > 6) T += sec - 6; draw(); uiTimer(true); return this.s; },
    set(o) { o = o || {}; for (const k in o) { if (k === 'it') Object.keys(o.it).forEach(id => { if (id in S.it) { const was = S.it[id]; S.it[id] = o.it[id]; if (o.it[id] && !was) anim[id] = { t: T, k: 'pop' }; } }); else if (k === 'focusMin') { tm.focusMin = +o[k]; if (tm.mode === 'idle') tm.left = tm.focusMin * 60; } else if (k === 'breakMin') tm.breakMin = +o[k]; else if (k in S) S[k] = o[k]; } curt = S.it.window === 2 ? 1 : 0; changed(); draw(); uiTimer(true); return this.s; },
    preset(name) { nameEdited = false; applyRoom(PRE[name] || PRE.cafe, PRE[name] ? name : 'cafe'); return this.s; },
    random() { nameEdited = false; applyRoom(randomRoom(), ''); return this.s; },
    timer(cmd) { timer(cmd); return this.s; },
    tap(id) { tap(id); return this.s; },
    get hits() { return hits.map(h => h.slice()); },
    get s() {
      const f = calc(), nums = [f.total, f.light, f.temp, f.sound, f.mess, f.phone, f.pose, f.lux, tm.left, T, curt, wr, store.today.sec, sc];
      return { items: Object.assign({}, S.it), placed: ITEMS.filter(a => S.it[a[0]]).map(a => a[0]), phone: S.phone, set: { wall: S.wall, floor: S.floor, tone: S.tone, bright: S.bright, temp: S.temp, sound: S.sound, mess: S.mess, tod: S.tod, lampOn: S.lampOn }, focus: f, timer: { mode: tm.mode, run: tm.run, left: tm.left, focusMin: tm.focusMin, breakMin: tm.breakMin, done: tm.done, todaySec: store.today.sec }, rooms: store.rooms.length, preset: preName, time: T, canvas: [cv.width, cv.height], nan: nums.some(v => typeof v !== 'number' || !isFinite(v)) };
    },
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
    <p class="jr-note" style="font-weight:400">{esc(NOTE)}</p>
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
