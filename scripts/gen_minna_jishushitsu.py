# -*- coding: utf-8 -*-
"""みんなの自習室シミュレーター（2026-12-03・リクエスト「タイマーつきで、人が出入りする塾のような自習室」）
   sims/minna-jishushitsu/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_minna_jishushitsu.py"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "minna-jishushitsu"
NAME = "みんなの自習室シミュレーター"
CAT = "学生・勉強"
TITLE = "みんなの自習室｜仲間が出入りする塾の自習室で勉強タイマー（25分＋5分）｜シミュラボ"
DESC = ("塾の自習室を、ななめ上からのぞくシミュレーター。画面の中の仲間がドアから入ってきて席に着き、書く・ページをめくる・考える・のびをするなどしながら勉強し、時間がたつと帰っていきます。"
        "空いている席をタップして座り、25分＋5分の勉強タイマーをスタート。今日の勉強時間・スタンプ・連続日数も記録できます（仲間は実際の人ではありません）。")
OG_T = "みんなの自習室 仲間が出入りする塾の自習室で勉強タイマー"
OG_D = "画面の中の仲間が出入りする自習室に、自分の席を取って勉強タイマーをスタート。今日の勉強時間とスタンプも残せる。"
H1 = "みんなの自習室<br>仲間と勉強するタイマーシミュレーター"
LEAD = ("塾の自習室を、ななめ上からのぞいてみましょう。仲間がドアから入ってきて席に着き、書いたり、考えたり、のびをしたりしながら勉強して、時間がたつと帰っていきます。"
        "空いている席をタップして座り、タイマーをスタートすると、あなたもいっしょに勉強を始めます。")
NOTE = ("💌 このシミュレーターは、リクエスト「タイマーをつけて、塾のような自習室で人が出入りする自習室」から作りました。"
        "画面の中の仲間は、実際の人ではありません。このページの中だけで動くキャラクター（シミュレーション）で、ほかの人との通信はしていません。")

FAQ = [
    ("どうやって使いますか？", "まず、自習室の中の空いている席（点線のまるが出ている席）をタップします。あなたのキャラクターがドアから入ってきて、その席に座ります。次に「▶ スタート」をおすと集中タイムが始まり、あなたのキャラクターも勉強を始めます。時間になると休けいに切りかわり、スタンプが1つつきます。"),
    ("画面の中の仲間は、本物の人ですか？", "いいえ。仲間は、このページの中だけで動くキャラクターです。ほかの人のスマホやパソコンとはつながっていません。入ってくる時間や帰る時間、勉強のしぐさは、このシミュレーターが決めています。"),
    ("タブをかくしたり、画面を消したりしても、タイマーは合っていますか？", "はい。時間は「終わりの時刻」と「今の時刻」の差で計っているので、ほかのタブを見ていても、スマホの画面を消していても、ずれません。ページを閉じてしまったときも、もう一度開けば、進めていた集中タイムの続きから（終わっていたら最後まで数えて）もどります。ただし、ページを閉じているあいだは、合図の音は鳴りません。"),
    ("自習室の人数は、何で決まっていますか？", "今の時刻と、「人数」の設定で決まります。朝は少なく、夕方から夜にかけて多くなるようにしています。実際の塾の利用者数を調べたものではありません。"),
    ("連続日数は、どう数えていますか？", "集中タイムを1セット終えた日、または合計10分以上勉強した日を「勉強した日」として、今日（今日がまだなら昨日）から前へ、とぎれずに続いている日数を数えています。"),
    ("記録は、どこに保存されますか？", "このブラウザの中（ローカルストレージ）だけに保存されます。サーバーには送られません。ブラウザの記録を消したり、別の端末で開いたりすると、記録は見えなくなります。"),
]
REL = [("jibun-jishushitsu", "🪑", "自分だけの自習室を作る 集中しやすい部屋づくりシミュレーター"), ("pomodoro", "🍅", "勉強計画ポモドーロシミュレーター"),
       ("benkyo-target", "🎯", "目標点までの勉強量シミュレーター"), ("benkyo-time", "📚", "勉強時間シミュレーター"), ("juken-jikan", "⏰", "受験までの勉強時間シミュレーター")]

ARTICLE = """
<h2>使い方</h2>
<ol>
<li><b>席をえらぶ</b>：空いている席をタップすると、あなたのキャラクターがドアから入ってきて座ります。座ったあとでも、別の空いている席をタップすれば移動できます。</li>
<li><b>タイマーをスタートする</b>：はじめは「集中25分＋休けい5分」です。時間は自由に変えられます。スタートすると、あなたのキャラクターも勉強を始めます。</li>
<li><b>休けいする</b>：集中タイムが終わると、スタンプが1つついて休けいに入ります。休けいのあいだは、仲間の何人かも立ち上がってのびをしたり、水を飲みに行ったりします。</li>
<li><b>記録を見る</b>：今日の勉強時間、今日の目標までのバー、終えたセットのスタンプ、連続日数が、このブラウザの中に残ります。</li>
</ol>
<p>画面は開いたままにしておけます。ほかのタブを見ていても、タイマーはずれません。「🔍 自分の席を大きく」をおすと、自分の席のまわりが大きく見えます。</p>

<h2>自習室の中で起きること</h2>
<ul>
<li><b>仲間の出入り</b>：仲間はドアから入ってきて、通路を歩いて席に着き、かばんを置いて本を出します。それぞれ決まった時間がたつと、片づけて帰ります。帰った席には、しばらくすると別の仲間が来ます。</li>
<li><b>勉強のしぐさ</b>：書く、読む、ページをめくる、考える、消しゴムで消す、飲み物を飲む、のびをする、時計を見る、などをくり返します。髪型・服の色・かばん・飲み物・教科は、一人ひとりちがいます。</li>
<li><b>時間帯</b>：窓の外の明るさと、かべの時計は、今の時刻に合わせています。自習室の人数は、朝は少なく、夕方から夜にかけて多くなります。</li>
<li><b>合図</b>：集中タイムのあいだ、近くの席の仲間が、ときどきうなずいたり、小さくガッツポーズをしたりします。</li>
<li><b>先生の見回り</b>：ときどき先生が入ってきて、通路をひと回りして出ていきます。</li>
</ul>
<p>「ふんいき」を「しずかな塾」にすると動きやふきだしが少なくなり、「にぎやかな塾」にすると多くなります。自分が落ち着くほうをえらんでください。</p>

<h2>だれかと一緒だと、がんばりやすいのはなぜ？</h2>
<p>「一人だとだらけてしまうけれど、図書館や自習室だと勉強できる」という人は少なくありません。心理学では、ほかの人がそばにいることで作業のでき方が変わることを<b>社会的促進（しゃかいてきそくしん）</b>と呼んで、長いあいだ調べてきました。</p>
<ul>
<li><b>はじまり</b>：1898年に、アメリカのノーマン・トリプレットが、自転車競技の記録と、子どもに釣りのリールをできるだけ速く回してもらう実験をまとめました。一人のときより、だれかと並んで競うときのほうが速くなる子がいた一方で、かえって遅くなる子や、あまり変わらない子もいたと報告しています。</li>
<li><b>整理</b>：1965年に、ロバート・ザイアンスが、それまでの研究を整理しました。人がそばにいると、<b>やり慣れたこと・かんたんなこと</b>ははかどりやすく、<b>まだ慣れていないこと・むずかしいこと</b>は、かえってうまくいきにくくなる、という考え方です。</li>
<li><b>注意</b>：トリプレットのデータをあとから分析し直した研究（2005年）では、「人がいると速くなる」というはっきりした差は、ほとんど確かめられなかったとされています。人がいることの効果は、いつでも、だれにでも出るものではありません。</li>
</ul>
<p>この考え方にそうと、計算練習や漢字・英単語の書き取り、解き方がわかっている問題のくり返しなどは、だれかがいる場所のほうが進めやすいかもしれません。はじめて習うむずかしい単元は、一人で静かに取り組むほうが合う人もいます。</p>
<p>このシミュレーターの仲間は、画面の中のキャラクターです。本物の人がそばにいるときと同じようなちがいが出るかどうかは、確かめていません。「自習室にいる気分になって、とりあえず始められる」ためのきっかけとして使ってください。</p>

<h2>時間を区切って勉強する</h2>
<p>「25分勉強して、5分休む」をくり返すやり方は、<b>ポモドーロ・テクニック</b>と呼ばれています。フランチェスコ・シリロさんが考えた方法です。時間を区切ると、「とりあえず25分だけ」と始めやすくなります。ちょうどよい長さは人や教科によってちがうので、15分や40分などもためして、自分に合う長さをさがしてみてください。</p>

<h2>続けるためのヒント</h2>
<ul>
<li><b>今日の目標は小さめに</b>：はじめは30分や60分など、とどきそうな時間にしておくと、バーがいっぱいになりやすくなります。</li>
<li><b>休けいでは席を立つ</b>：5分の休けいでは、画面の中の仲間と同じように、立ってのびをしたり、水を飲んだりしてみましょう。</li>
<li><b>スマホは見えない所へ</b>：パソコンでこのページを開き、スマホは引き出しの中や別の部屋に置く使い方もできます。</li>
<li><b>1セットだけでもよい</b>：1セット終えた日は、連続日数に数えます。いそがしい日は、1セットだけにしてもかまいません。</li>
</ul>
"""

REFS = [
    'Triplett, N. (1898). The dynamogenic factors in pacemaking and competition. American Journal of Psychology, 9, 507–533.（全文：Classics in the History of Psychology） <a href="https://psychclassics.yorku.ca/Triplett/" target="_blank" rel="noopener">https://psychclassics.yorku.ca/Triplett/</a>',
    'Zajonc, R. B. (1965). Social facilitation. Science, 149(3681), 269–274. <a href="https://doi.org/10.1126/science.149.3681.269" target="_blank" rel="noopener">https://doi.org/10.1126/science.149.3681.269</a>',
    'Strube, M. J. (2005). What did Triplett really find? A contemporary analysis of the first experiment in social psychology. The American Journal of Psychology, 118(2), 271–286. <a href="https://doi.org/10.2307/30039059" target="_blank" rel="noopener">https://doi.org/10.2307/30039059</a>',
    'The Pomodoro® Technique 公式サイト（Francesco Cirillo） <a href="https://www.pomodorotechnique.com/" target="_blank" rel="noopener">https://www.pomodorotechnique.com/</a>',
]

STAGE = r"""
<style>
.seo-refs a{word-break:break-all;overflow-wrap:anywhere}
.mj-seg{display:flex;flex-wrap:wrap;gap:6px}
.mj-seg button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;color:var(--ink)}
.mj-seg button.on{background:#4f46e5;border-color:#4f46e5;color:#fff}
#mjWrap{position:relative;border-radius:16px;overflow:hidden;border:1px solid var(--line);background:#dfe6ef}
#mj{display:block;width:100%;aspect-ratio:660/480;cursor:pointer;touch-action:manipulation}
.mj-top{display:flex;justify-content:space-between;align-items:center;gap:8px;background:#1e293b;color:#fff;padding:7px 12px;font-size:12.5px;font-weight:700}
.mj-top b{font-size:18px;color:#fde68a;font-variant-numeric:tabular-nums;margin:0 2px}
.mj-top span{white-space:nowrap;font-variant-numeric:tabular-nums}
.mj-zoom{position:absolute;right:8px;top:44px;border:0;border-radius:999px;background:rgba(15,23,42,.78);color:#fff;font:inherit;font-weight:800;font-size:12px;padding:7px 12px;cursor:pointer}
.mj-tbar{background:#1e293b;padding:7px 12px 10px;color:#fff}
.mj-tbar div.r{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-size:12px;font-weight:800}
.mj-tbar div.r span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.mj-tbar div.r b{font-size:17px;font-variant-numeric:tabular-nums;letter-spacing:.03em}
.mj-tbar i{display:block;height:6px;border-radius:99px;background:rgba(255,255,255,.22);margin-top:5px;overflow:hidden}
.mj-tbar i u{display:block;height:100%;width:0;border-radius:99px;background:#fbbf24;text-decoration:none}
.mj-tbar.brk i u{background:#34d399}
.mj-msg{position:absolute;left:50%;bottom:54px;transform:translateX(-50%);background:rgba(15,23,42,.88);color:#fff;font-size:12.5px;font-weight:700;border-radius:12px;padding:6px 14px;max-width:92%;text-align:center;pointer-events:none;opacity:0;transition:opacity .3s}
.mj-msg.show{opacity:1}
.mj-note{font-size:13.5px;color:var(--ink);background:#eef2ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700}
.mj-hint{font-size:13px;color:var(--ink-2);margin:0 0 8px}
.mj-timer{display:grid;grid-template-columns:auto 1fr;gap:10px 18px;align-items:center;margin-top:14px;background:#f8fafc;border:1px solid var(--line);border-radius:14px;padding:14px}
.mj-clock{text-align:center;min-width:132px}
.mj-clock b{display:block;font-size:40px;line-height:1;font-variant-numeric:tabular-nums;color:#1e293b;letter-spacing:.02em}
.mj-clock span{display:inline-block;margin-top:6px;font-size:12px;font-weight:800;color:#fff;background:#64748b;border-radius:999px;padding:3px 11px}
.mj-clock span.f{background:#d97706}.mj-clock span.b{background:#059669}
.mj-tbtn{display:flex;gap:8px;flex-wrap:wrap}
.mj-tbtn button{flex:1;min-width:92px;border:0;border-radius:12px;padding:12px 8px;font:inherit;font-size:14.5px;font-weight:800;cursor:pointer;background:#e2e8f0;color:#1e293b}
.mj-tbtn button.go{background:#4f46e5;color:#fff}
.mj-tset{grid-column:1/-1;display:grid;grid-template-columns:1fr 1fr;gap:6px 18px}
.mj-opt{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;font-size:13px;font-weight:700;color:var(--ink)}
.mj-opt label{display:flex;align-items:center;gap:6px;cursor:pointer}
.mj-opt input{width:18px;height:18px}
.mj-opt button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:7px 13px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink)}
.mj-opt button.on{background:#4f46e5;border-color:#4f46e5;color:#fff}
.mj-rec{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:4px}
.mj-rec div{background:#eef2ff;border-radius:12px;padding:10px 4px;text-align:center}
.mj-rec b{display:block;font-size:22px;color:#4f46e5;font-variant-numeric:tabular-nums;line-height:1.2}
.mj-rec b small{font-size:12px}
.mj-rec span{font-size:11.5px;color:var(--ink-2);font-weight:700}
.mj-goal{height:16px;border-radius:99px;background:#e2e8f0;overflow:hidden;margin-top:10px}
.mj-goal u{display:block;height:100%;width:0;border-radius:99px;background:linear-gradient(90deg,#818cf8,#4f46e5);text-decoration:none;transition:width .5s}
.mj-goal.full u{background:linear-gradient(90deg,#34d399,#059669)}
.mj-goaltx{display:flex;justify-content:space-between;font-size:12.5px;font-weight:700;color:var(--ink-2);margin-top:4px}
.mj-stamps{display:flex;flex-wrap:wrap;gap:6px;min-height:46px;align-items:center;margin-top:8px}
.mj-stamp{width:44px;height:44px;border-radius:50%;border:2.5px solid #e11d48;color:#e11d48;display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:900;line-height:1;transform:rotate(-9deg);background:#fff5f7;box-shadow:inset 0 0 0 2px #fff,inset 0 0 0 3px #fda4af}
.mj-stamp b{font-size:16px}.mj-stamp small{font-size:8.5px;margin-top:1px}
.mj-stamp.new{animation:mjPop .5s cubic-bezier(.3,1.6,.5,1)}
@keyframes mjPop{0%{transform:rotate(-9deg) scale(2.2);opacity:0}100%{transform:rotate(-9deg) scale(1);opacity:1}}
.mj-week{display:grid;grid-template-columns:repeat(7,1fr);gap:5px;margin-top:8px}
.mj-week div{border:1.5px dashed #cbd5e1;border-radius:10px;text-align:center;padding:5px 0 6px;font-size:11px;font-weight:700;color:var(--ink-2);background:#fff}
.mj-week div i{display:block;font-style:normal;font-size:20px;line-height:1.25;height:25px}
.mj-week div.on{border:1.5px solid #fda4af;background:#fff5f7;color:#be123c}
.mj-week div.td{box-shadow:0 0 0 2px #c7d2fe}
.mj-cols{display:grid;grid-template-columns:1fr 1fr;gap:6px 22px}
.mj-sw{display:flex;flex-wrap:wrap;gap:7px}
.mj-sw button{width:34px;height:34px;border-radius:50%;border:2px solid #fff;box-shadow:0 0 0 1.5px var(--line);cursor:pointer;padding:0}
.mj-sw button.on{box-shadow:0 0 0 3px #4f46e5}
@media (max-width:640px){.mj-cols,.mj-tset{grid-template-columns:1fr}.mj-timer{grid-template-columns:1fr}.mj-clock b{font-size:44px}#mjWrap{margin-left:-16px;margin-right:-16px;border-radius:0;border-left:0;border-right:0}.mj-top{font-size:11.5px;padding:6px 9px}.mj-seg button{padding:8px 11px;font-size:13px}.mj-zoom{top:40px;font-size:11.5px;padding:6px 10px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 style="margin:0 0 8px;font-size:18px;">① 席をえらんで、タイマーをスタート</h2>
    <p class="mj-hint" id="mjHint">空いている席（点線のまる）をタップすると、あなたのキャラクターがドアから入ってきて座ります。</p>

    <div id="mjWrap">
      <div class="mj-top"><div id="mjNow">いま<b>0</b>人が勉強中</div><span id="mjClk">--:--</span></div>
      <canvas id="mj" aria-label="ななめ上から見た塾の自習室の絵。仲間のキャラクターが出入りして勉強しています。空いている席をタップすると座れます"></canvas>
      <button type="button" class="mj-zoom" id="mjZoom">🔍 自分の席を大きく</button>
      <div class="mj-msg" id="mjMsg"></div>
      <div class="mj-tbar" id="mjBar"><div class="r"><span id="mjBarL">⏱ タイマー</span><b id="mjBarT">25:00</b></div><i><u id="mjBarF"></u></i></div>
    </div>
    <p class="mj-note" id="mjNote" style="font-weight:400">仲間は、画面の中のキャラクターです（実際の人ではありません）。</p>

    <div class="mj-timer">
      <div class="mj-clock"><b id="tmT">25:00</b><span id="tmM">じゅんび中</span></div>
      <div class="mj-tbtn"><button type="button" class="go" id="tmGo">▶ スタート</button><button type="button" id="tmPause">⏸ 一時停止</button><button type="button" id="tmReset">↺ リセット</button></div>
      <div class="mj-tset">
        <div class="field"><label>集中する時間 <span class="hint">（<b id="vFocus"></b>）</span></label><input type="range" id="kFocus" min="5" max="60" step="5" value="25"></div>
        <div class="field"><label>休けいの時間 <span class="hint">（<b id="vBreak"></b>）</span></label><input type="range" id="kBreak" min="1" max="15" step="1" value="5"></div>
      </div>
      <div class="mj-opt">
        <label><input type="checkbox" id="mjAuto" checked>休けいが終わったら、次の集中を自動で始める</label>
        <button type="button" id="mjSound">🔕 合図の音：オフ</button>
      </div>
    </div>

    <h2 style="margin:20px 0 6px;font-size:18px;">② 今日のきろく</h2>
    <div class="mj-rec">
      <div><b id="rToday">0<small>分</small></b><span>今日の勉強時間</span></div>
      <div><b id="rSets">0<small>セット</small></b><span>終えたセット</span></div>
      <div><b id="rStreak">0<small>日</small></b><span>連続日数</span></div>
    </div>
    <div class="mj-goal" id="mjGoal"><u id="mjGoalF"></u></div>
    <div class="mj-goaltx"><span id="mjGoalL">今日の目標まで あと60分</span><span id="mjGoalR">0%</span></div>
    <div class="field" style="margin-top:8px"><label>今日の目標時間 <span class="hint">（<b id="vGoal"></b>）</span></label><input type="range" id="kGoal" min="15" max="300" step="15" value="60"></div>
    <p class="mj-hint" style="margin:10px 0 0">今日のスタンプ（1セット終えるごとに1つ）</p>
    <div class="mj-stamps" id="mjStamps"></div>
    <p class="mj-hint" style="margin:12px 0 0">この7日間のスタンプカード</p>
    <div class="mj-week" id="mjWeek"></div>

    <h2 style="margin:20px 0 10px;font-size:18px;">③ 自分のキャラクター</h2>
    <div class="mj-cols">
      <div class="field"><label>髪型</label><div class="mj-seg" id="mjHair"></div></div>
      <div class="field"><label>髪の色</label><div class="mj-sw" id="mjHc"></div></div>
      <div class="field"><label>服の色</label><div class="mj-sw" id="mjTopc"></div></div>
    </div>

    <h2 style="margin:20px 0 10px;font-size:18px;">④ 自習室のようす</h2>
    <div class="mj-cols">
      <div class="field"><label>人数 <span class="hint">（時間帯でも変わります）</span></label><div class="mj-seg" id="mjCrowd"></div></div>
      <div class="field"><label>ふんいき</label><div class="mj-seg" id="mjMood"></div></div>
    </div>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で今日の勉強をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  const $ = id => document.getElementById(id);
  const cv = $('mj'), ctx = cv.getContext('2d');
  const W = 660, HH = 480, OX = 313, OY = 146, TW = 48, TH = 24, ZH = 48, RX = 6.6, RY = 6.1, RH = 2.6, TAU = Math.PI * 2;
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, k) => a + (b - a) * k, ease = u => u * u * (3 - 2 * u);
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const rnd = Math.random, pick = a => a[Math.floor(rnd() * a.length)];
  const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  let sc = 1, cssK = 1, T = 0, simT = 0;

  // ---------- 時刻（Date.now() の差で計る） ----------
  let tOff = 0, hShift = 0, frz = null, noSave = false;
  const now = () => (frz === null ? Date.now() : frz) + tOff;
  const dayStr = ms => { const d = new Date(ms); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };
  function hourF() { const d = new Date(now()); return ((d.getHours() + d.getMinutes() / 60 + d.getSeconds() / 3600 + hShift) % 24 + 24) % 24; }

  // ---------- 保存 ----------
  const KEY = 'shimulabo_minna_jishushitsu_v1';
  const DEF = { focusMin: 25, breakMin: 5, auto: 1, sound: 0, crowd: 1, mood: 1, goalMin: 60, hair: 0, hc: 0, top: 0, seat: -1, zoom: 0 };
  const LIM = { focusMin: [5, 60], breakMin: [1, 15], auto: [0, 1], sound: [0, 1], crowd: [0, 2], mood: [0, 2], goalMin: [15, 300], hair: [0, 4], hc: [0, 5], top: [0, 5], seat: [-1, 10], zoom: [0, 1] };
  function loadStore() {
    let o = null; try { o = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) { }
    if (!o || typeof o !== 'object') o = {};
    const S = Object.assign({}, DEF); if (o.S && typeof o.S === 'object') for (const k in DEF) { const v = Math.round(+o.S[k]); if (isFinite(v)) S[k] = clamp(v, LIM[k][0], LIM[k][1]); }
    const days = {}; if (o.days && typeof o.days === 'object') for (const d in o.days) { const v = o.days[d]; if (/^\d{4}-\d\d-\d\d$/.test(d) && v && isFinite(+v.sec)) days[d] = { sec: Math.max(0, +v.sec), sets: Math.max(0, Math.round(+v.sets) || 0), met: Array.isArray(v.met) ? v.met.filter(x => Number.isInteger(x)).slice(0, 60) : [] }; }
    return { S, days, tm: o.tm && typeof o.tm === 'object' ? o.tm : null };
  }
  const store = loadStore(), S = store.S, days = store.days;
  let saveOK = true, lastSave = 0, newStamp = false, restoreMsg = '';
  function save() {
    const ks = Object.keys(days).sort(); while (ks.length > 60) delete days[ks.shift()];
    lastSave = now(); if (noSave) return;
    try { localStorage.setItem(KEY, JSON.stringify({ v: 1, S, days, tm: { mode: tm.mode, run: tm.run, endAt: tm.endAt, left: tm.left, credAt: tm.credAt } })); saveOK = true; } catch (e) { if (saveOK) flash('保存できませんでした（ブラウザの設定を確認してください）'); saveOK = false; }
  }
  const dayOf = ms => { const d = dayStr(ms); return days[d] || (days[d] = { sec: 0, sets: 0, met: [] }); };
  const studied = v => !!v && (v.sets >= 1 || v.sec >= 599.9);
  function streak() { const t = now(); let n = 0, i = studied(days[dayStr(t)]) ? 0 : 1; for (; i < 400; i++) { if (studied(days[dayStr(t - i * 86400000)])) n++; else break; } return n; }

  // ---------- 図形の道具 ----------
  const P = (x, y, z) => [OX + (x - y) * TW, OY + (x + y) * TH - (z || 0) * ZH];
  const _cc = {};
  function rgb(h) { return _cc[h] || (_cc[h] = h[0] === '#' ? [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)] : h.match(/[\d.]+/g).slice(0, 3).map(Number)); }
  function sh(h, f) { const c = rgb(h), m = v => Math.round(f <= 1 ? v * f : v + (255 - v) * (f - 1)); return `rgb(${m(c[0])},${m(c[1])},${m(c[2])})`; }
  const rgbs = c => `rgb(${c[0]},${c[1]},${c[2]})`;
  function poly(pts, fill, stroke, lw) { ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]); ctx.closePath(); if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw || 1; ctx.lineJoin = 'round'; ctx.stroke(); } }
  function rr(x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
  function ell(x, y, rx, ry, fill, stroke, lw) { ctx.beginPath(); ctx.ellipse(x, y, Math.max(.1, rx), Math.max(.1, ry), 0, 0, TAU); if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw || 1; ctx.stroke(); } }
  function seg(pts, lw, col) { ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]); ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.lineWidth = lw; ctx.strokeStyle = col; ctx.stroke(); }
  function box(x, y, z, w, d, h, col, top) {
    const a = P(x, y, z + h), b = P(x + w, y, z + h), c = P(x + w, y + d, z + h), e = P(x, y + d, z + h), b0 = P(x + w, y, z), c0 = P(x + w, y + d, z), e0 = P(x, y + d, z), ol = sh(col, .62);
    poly([e, c, c0, e0], sh(col, .9), ol, .7); poly([c, b, b0, c0], sh(col, .76), ol, .7); poly([a, b, c, e], top || sh(col, 1.12), ol, .7);
  }
  function cyl(x, y, z, r0, r1, h, col, topCol) {
    const b = P(x, y, z), t = P(x, y, z + h), K = TW * Math.SQRT2, ax = r0 * K, ay = ax / 2, bx = r1 * K, by = bx / 2;
    const g = ctx.createLinearGradient(b[0] - Math.max(ax, bx), 0, b[0] + Math.max(ax, bx), 0); g.addColorStop(0, sh(col, .92)); g.addColorStop(.4, sh(col, 1.15)); g.addColorStop(1, sh(col, .68));
    ctx.beginPath(); ctx.moveTo(t[0] - bx, t[1]); ctx.lineTo(b[0] - ax, b[1]); ctx.ellipse(b[0], b[1], ax, ay, 0, Math.PI, 0, true); ctx.lineTo(t[0] + bx, t[1]); ctx.closePath(); ctx.fillStyle = g; ctx.fill(); ctx.strokeStyle = sh(col, .6); ctx.lineWidth = .7; ctx.stroke();
    ell(t[0], t[1], bx, by, topCol || sh(col, 1.2), sh(col, .6), .7);
  }
  function onFloor(z, fn) { const o = P(0, 0, z); ctx.save(); ctx.transform(1, .5, -1, .5, o[0], o[1]); fn(); ctx.restore(); }      // u = x*TW, v = y*TW
  function planeY(y0, fn) { const o = P(0, y0, 0); ctx.save(); ctx.transform(1, .5, 0, 1, o[0], o[1]); fn(); ctx.restore(); }        // 右のかべと平行：u = x*TW, v = -z*ZH
  function planeX(x0, fn) { const o = P(x0, RY, 0); ctx.save(); ctx.transform(1, -.5, 0, 1, o[0], o[1]); fn(); ctx.restore(); }      // 左のかべと平行：u = (RY-y)*TW, v = -z*ZH

  // ---------- 部屋のつくり ----------
  const MOOD = [
    { n: 'しずかな塾', wl: '#c9d4de', wr: '#d6e0e9', fa: '#93a6b6', fb: '#899dae', panel: '#eef2f6', desk: '#d2b48a', bg: ['#dbe4ee', '#c5cfdd'], dim: .1 },
    { n: 'ふつうの塾', wl: '#e9decb', wr: '#f3ebdc', fa: '#bcc6c8', fb: '#b1bcbf', panel: '#f7f9fb', desk: '#dcb47c', bg: ['#f3ece1', '#e2d8e6'], dim: 0 },
    { n: 'にぎやかな塾', wl: '#f5dcae', wr: '#fbe9c6', fa: '#dcc7a2', fb: '#d3bc93', panel: '#fffdf6', desk: '#e2ae6a', bg: ['#fdf0d8', '#f3d9cf'], dim: 0 },
  ];
  const DX0 = 5.65, DX1 = 6.31, DH = 1.96, DOOR_OUT = [5.98, -.75];
  const SEATS = [];
  function mkSeat(row, c, o) {
    const m = row === 'L' ? (a, b) => [b, a] : (a, b) => [a, b];
    SEATS.push({ id: SEATS.length, row, c, o, m, f: row === 'L' ? [-1, 0] : [0, -1], pos: m(c, o + 1.02), stand: m(c, o + 1.6), who: null });
  }
  for (let i = 0; i < 5; i++) mkSeat('R', .95 + i, 0);
  for (let i = 0; i < 3; i++) mkSeat('L', 2.75 + i, 0);
  for (let i = 0; i < 3; i++) mkSeat('M', 2.95 + i, 3.01);
  const DIVS = [];
  for (const row of ['R', 'L', 'M']) { const ss = SEATS.filter(s => s.row === row); for (let i = 0; i <= ss.length; i++) { const s = ss[Math.min(i, ss.length - 1)], a = ss[0].c - .5 + i, w = s.m(a, s.o + .4); DIVS.push({ s, a, k: w[0] + w[1] }); } }
  const chairOut = SEATS.map(() => 0);
  function sbox(s, a0, b0, z, wa, wb, h, col, top) { if (s.row === 'L') box(s.o + b0, a0, z, wb, wa, h, col, top); else box(a0, s.o + b0, z, wa, wb, h, col, top); }

  // ---------- 道すじ（通路の上だけを歩く） ----------
  const AISLE = [['h', 1.95, .95, 5.98], ['v', 5.98, -.75, 5.2], ['h', 5.2, 1.8, 5.98], ['v', 1.8, 1.95, 5.2]];
  const WATER = [[1.02, 5.62], [1.2, 5.25]];
  function attach(pt) { let best = null; for (const [k, c, a, b] of AISLE) { const q = k === 'h' ? [clamp(pt[0], a, b), c] : [c, clamp(pt[1], a, b)], d = Math.hypot(q[0] - pt[0], q[1] - pt[1]); if (!best || d < best.d) best = { q, d }; } return best.q; }
  const onLine = (q, L) => L[0] === 'h' ? Math.abs(q[1] - L[1]) < 1e-6 && q[0] >= L[2] - 1e-6 && q[0] <= L[3] + 1e-6 : Math.abs(q[0] - L[1]) < 1e-6 && q[1] >= L[2] - 1e-6 && q[1] <= L[3] + 1e-6;
  function route(from, to, lane) {
    const nodes = [attach(from), attach(to)];
    const add = q => { if (!nodes.some(n => Math.hypot(n[0] - q[0], n[1] - q[1]) < 1e-6)) nodes.push(q); };
    for (const L of AISLE) { add(L[0] === 'h' ? [L[2], L[1]] : [L[1], L[2]]); add(L[0] === 'h' ? [L[3], L[1]] : [L[1], L[3]]); }
    const n = nodes.length, adj = nodes.map(() => []);
    for (const L of AISLE) {
      const on = []; nodes.forEach((q, i) => { if (onLine(q, L)) on.push(i); });
      on.sort((i, j) => L[0] === 'h' ? nodes[i][0] - nodes[j][0] : nodes[i][1] - nodes[j][1]);
      for (let i = 1; i < on.length; i++) { const d = Math.hypot(nodes[on[i]][0] - nodes[on[i - 1]][0], nodes[on[i]][1] - nodes[on[i - 1]][1]); adj[on[i]].push([on[i - 1], d]); adj[on[i - 1]].push([on[i], d]); }
    }
    const dist = nodes.map(() => 1e9), prev = nodes.map(() => -1), done = nodes.map(() => false); dist[0] = 0;
    for (let it = 0; it < n; it++) { let u = -1; for (let i = 0; i < n; i++) if (!done[i] && (u < 0 || dist[i] < dist[u])) u = i; if (u < 0 || dist[u] >= 1e9) break; done[u] = true; for (const [v, d] of adj[u]) if (dist[u] + d < dist[v]) { dist[v] = dist[u] + d; prev[v] = u; } }
    const path = []; for (let u = 1, g = 0; u >= 0 && g < 30; u = prev[u], g++) path.unshift(u);
    const off = q => { let x = q[0], y = q[1]; for (const L of AISLE) if (onLine(q, L)) { if (L[0] === 'h') y += lane; else x += lane; } return [x, y]; };
    const out = path.map(i => off(nodes[i])); out.push(to.slice()); return out;
  }

  // ---------- 人 ----------
  const SKIN = ['#fde0c4', '#f8d3b0', '#f2c6a0', '#eab98f'];
  const HAIRC = ['#2b2320', '#4a3426', '#6f4a2e', '#1f2a44', '#96603c', '#5a5560'];
  const TOPC = ['#4f6fd8', '#e25d6c', '#3fa37a', '#f2b33d', '#8a63d2', '#f08a4b', '#3aa7c2', '#f4f1ea', '#5b6577', '#e58ab5', '#7ab648', '#c94f7c'];
  const METOP = ['#4f46e5', '#e25d6c', '#3fa37a', '#f2b33d', '#3aa7c2', '#f4f1ea'];
  const PANTC = ['#39435a', '#4b5568', '#2f3b52', '#6b5b4b', '#3d4a3f', '#55506b'];
  const BAGC = ['#1f2937', '#b45309', '#0f766e', '#7c3aed', '#be123c', '#475569', '#2563eb'];
  const HAIRN = ['ショート', 'ボブ', 'ポニーテール', 'おだんご', 'つんつん'];
  const SUBJ = [['数学', '#3b82f6'], ['英語', '#ef4444'], ['国語', '#f59e0b'], ['理科', '#10b981'], ['社会', '#8b5cf6'], ['古文', '#b45309'], ['物理', '#0ea5e9'], ['化学', '#14b8a6'], ['世界史', '#a855f7'], ['英単語', '#f43f5e'], ['漢字', '#d97706'], ['日本史', '#7c3aed']];
  function hashStr(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  let rosterDay = '', roster = [];
  function getRoster() {
    const d = dayStr(now()); if (d === rosterDay) return roster; rosterDay = d; roster = []; const R = rng(hashStr('mj' + d)), pk = a => a[Math.floor(R() * a.length)];
    for (let i = 0; i < 36; i++) roster.push({ idx: i, hair: Math.floor(R() * 5), hc: pk(HAIRC), skin: pk(SKIN), top: pk(TOPC), pant: pk(PANTC), bagc: pk(BAGC), hp: R() < .2, drink: Math.floor(R() * 3), subj: Math.floor(R() * SUBJ.length), lane: (R() - .5) * .22, note: Math.floor(R() * 4) });
    return roster;
  }
  let pid = 0, persons = [], waterUse = 0;
  function mkPerson(look) {
    return { id: ++pid, me: false, staff: false, look, x: DOOR_OUT[0], y: DOOR_OUT[1], fx: 0, fy: 1, state: 'walk', q: [], seat: null, sit: 0, ph: rnd() * 6, moving: false, sp: 1.1 + rnd() * .15, sc: 1, lane: look.lane || 0,
      act: 'rest', at: 0, ad: 1, onAct: null, pose: 'stand', lean: 0, pitch: 0, yaw: 0, bend: 0, zo: 0, hl: [0, -.2, .5], hr: [0, .2, .5], hold: null, lookAt: null,
      unpack: 0, unpackT: 0, bagOn: true, wr: rnd() * .6, flip: 0, restT: 0, leaveAt: 1e15, since: simT, leaving: false, say: null, hs: [0, 0], dead: false, blink: rnd() * 4 };
  }
  const me = mkPerson({ idx: -1, hair: 0, hc: HAIRC[0], skin: SKIN[0], top: METOP[0], pant: '#39435a', bagc: '#4338ca', hp: false, drink: 0, subj: -1, lane: 0, note: 0 });
  me.me = true; me.in = false; me.sp = 1.5;
  function meLook() { me.look.hair = S.hair; me.look.hc = HAIRC[S.hc]; me.look.top = METOP[S.top]; }
  const STAFF = { idx: -2, hair: 0, hc: '#3a3340', skin: SKIN[1], top: '#f1f5f9', pant: '#334155', bagc: '#000', hp: false, drink: 0, subj: -1, lane: .02, note: 0 };

  function say(p, txt, d) { p.say = { txt, t: T, d: d || 2.6 }; }
  function setAct(p, act, dur, cb) { p.act = act; p.at = 0; p.ad = dur; p.onAct = cb || null; if (act === 'pack') p.unpackT = 0; if (act === 'unpack') p.unpackT = 1; }
  function studyAct(p) {
    if (p.wr >= 1) { setAct(p, 'flip', 1.1); return; }
    const r = rnd(), late = hourF() >= 22 || hourF() < 5, sl = !p.me && (S.mood === 2 || late) ? .03 : 0;
    if (r < .42) setAct(p, 'write', 6 + rnd() * 10); else if (r < .6) setAct(p, 'read', 5 + rnd() * 9); else if (r < .69) setAct(p, 'flip', 1.1); else if (r < .81) setAct(p, 'think', 3 + rnd() * 4);
    else if (r < .87) setAct(p, 'erase', 1.5 + rnd()); else if (r < .92) setAct(p, p.me ? 'think' : 'drink', 3); else if (r < .955) setAct(p, 'stretch', 3.4); else if (r < .955 + sl) setAct(p, 'sleepy', 7); else setAct(p, 'clock', 2.4);
  }
  function nextAct(p) {
    if (p.me) { const m = tm.run ? tm.mode : 'idle'; if (m === 'focus') studyAct(p); else if (m === 'break') setAct(p, pick(['rest', 'drink', 'rest', 'stretch']), 3.2 + rnd() * 2); else setAct(p, 'rest', 4 + rnd() * 4); return; }
    if (p.restT > 0) { setAct(p, rnd() < .25 ? 'drink' : 'rest', 3 + rnd() * 4); return; }
    studyAct(p);
  }
  function seatDirect(p, s) { p.x = s.pos[0]; p.y = s.pos[1]; p.fx = s.f[0]; p.fy = s.f[1]; p.sit = 1; p.state = 'sit'; p.q = []; p.moving = false; p.unpack = p.unpackT = 1; p.bagOn = false; p.seat = s; s.who = p; nextAct(p); p.at = rnd() * p.ad * .6; }
  const stayDur = () => 600 + Math.pow(rnd(), 1.6) * 3600;
  function freeSeats() { return SEATS.filter(s => !s.who); }
  function spawn(seat) {
    const R = getRoster(), here = new Set(persons.map(p => p.look.idx)), cand = R.filter(l => !here.has(l.idx)); if (!cand.length) return null;
    const fs = freeSeats(); if (!seat && fs.length < 2) return null; const s = seat || pick(fs); if (s.who) return null;
    const p = mkPerson(pick(cand)); s.who = p; p.leaveAt = simT + 40 + stayDur();
    p.q.push({ t: 'go', to: s.stand }, { t: 'sit', seat: s }); persons.push(p); return p;
  }
  function startLeave(p) {
    p.leaving = true;
    setAct(p, 'pack', 2.2, () => {
      p.q.push({ t: 'stand', bag: true, rel: true });
      if (me.seat && me.state === 'sit' && S.mood > 0 && rnd() < .5 && Math.hypot(p.x - me.x, p.y - me.y) < 2.3) p.q.push({ t: 'wait', d: 1.3, pose: 'wave', say: pick(['おさきに', 'またね', 'がんばってね']) });
      p.q.push({ t: 'go', to: DOOR_OUT }, { t: 'fn', f: () => { p.dead = true; } });
    });
  }
  function takeBreak(p, kind) {
    if (p.state !== 'sit' || p.leaving || p.q.length || p.act === 'pack' || p.act === 'unpack') return;
    if (kind === 0) { setAct(p, 'stretch', 3.6); p.restT = 12 + rnd() * 25; }
    else if (kind === 1) { p.q.push({ t: 'stand' }, { t: 'wait', d: 5 + rnd() * 4, pose: 'stretchs', face: p.seat.f }, { t: 'sit', seat: p.seat }); p.restT = 14 + rnd() * 14; }
    else { const w = WATER[waterUse++ % 2]; p.q.push({ t: 'stand' }, { t: 'go', to: w }, { t: 'wait', d: 4.5 + rnd() * 4, pose: 'drinks', face: [-1, 0], say: S.mood === 2 && rnd() < .6 ? pick(['ふう', 'つかれた〜', 'あと少し']) : null }, { t: 'go', to: p.seat.stand }, { t: 'sit', seat: p.seat }); p.restT = 10 + rnd() * 10; }
  }
  function spawnStaff() {
    if (persons.some(p => p.staff)) return; const p = mkPerson(STAFF); p.staff = true; p.sc = 1.1; p.bagOn = false; p.sp = .82;
    const occ = shuffle(SEATS.filter(s => s.who && s.who.seat === s && s.who.state === 'sit' && !s.who.leaving)), stops = occ.slice(0, rnd() < .55 ? 2 : 1);
    if (!stops.some(s => s.row !== 'R')) p.q.push({ t: 'go', to: [1.8, 3.4] }, { t: 'wait', d: 1.2, pose: 'stand', face: [0, 1] });
    for (const s of stops) p.q.push({ t: 'go', to: attach(s.stand) }, { t: 'wait', d: 2.6, pose: 'nods', face: s.f, say: S.mood > 0 && rnd() < .7 ? pick(['その調子', 'いいね', 'がんばってるね']) : null, fn: () => { const o = s.who; if (o && o.state === 'sit' && !o.q.length && !o.leaving && o.act !== 'pack' && o.act !== 'unpack') { o.lookAt = [p.x, p.y]; setAct(o, 'nod', 1.7); } } });
    p.q.push({ t: 'go', to: DOOR_OUT }, { t: 'fn', f: () => { p.dead = true; } }); persons.push(p);
  }

  // ---------- 人数（時間帯で変わる） ----------
  const HOURP = [.12, .1, .08, .08, .08, .12, .2, .28, .36, .42, .46, .46, .42, .46, .52, .62, .74, .86, .94, .96, .9, .76, .52, .28];
  function target() { const h = hourF(), i = Math.floor(h) % 24, f = lerp(HOURP[i], HOURP[(i + 1) % 24], h - Math.floor(h)); return clamp(Math.round(10 * f * [.6, 1, 1.3][S.crowd]), 1, 10); }
  const mates = () => persons.filter(p => !p.me && !p.staff);
  let nextArr = 8, nextCut = 20, nextStaff = 75 + rnd() * 40, nextSolo = 50 + rnd() * 40;
  function resetPop() {
    persons = me.in ? [me] : []; SEATS.forEach(s => { if (s.who !== me) s.who = null; });
    const n = target(), fs = shuffle(freeSeats()), m = Math.max(1, n - (n >= 3 ? 1 : 0));
    for (let i = 0; i < m && fs.length > 1; i++) { const R = getRoster(), here = new Set(persons.map(p => p.look.idx)), p = mkPerson(pick(R.filter(l => !here.has(l.idx)))); seatDirect(p, fs.pop()); p.since = simT - rnd() * 1500; p.leaveAt = simT + (i === 0 ? 28 + rnd() * 22 : 100 + rnd() * stayDur()); persons.push(p); }
    nextArr = 6 + rnd() * 7;
  }
  function popTick(dt) {
    const ms = mates(), cur = ms.filter(p => !p.leaving).length, tg = target();
    if (cur < tg) { nextArr -= dt; if (nextArr <= 0) { spawn(); nextArr = (tg - cur >= 3 ? 4 + rnd() * 9 : 9 + rnd() * 34) * (S.mood === 2 ? .7 : 1); } }
    else if (cur > tg) { nextCut -= dt; if (nextCut <= 0) { const c = ms.filter(p => !p.leaving && p.state === 'sit').sort((a, b) => a.leaveAt - b.leaveAt)[0]; if (c) c.leaveAt = simT; nextCut = 6 + rnd() * 12; } }
    nextStaff -= dt; if (nextStaff <= 0) { spawnStaff(); nextStaff = [420, 300, 170][S.mood] * (.75 + rnd() * .5); }
    nextSolo -= dt; if (nextSolo <= 0) { const c = ms.filter(p => p.state === 'sit' && !p.leaving && !p.q.length && p.restT <= 0); if (c.length) takeBreak(pick(c), rnd() < .45 ? 2 : rnd() < .6 ? 1 : 0); nextSolo = [130, 80, 42][S.mood] * (.7 + rnd() * .6); }
  }

  // ---------- 動きを進める ----------
  function stepGo(p, q, dt) {
    if (!q.path) { q.path = route([p.x, p.y], q.to, p.lane); p.moving = true; p.state = 'walk'; }
    let rem = p.sp * dt, g = 0;
    while (rem > 1e-9 && q.path.length && g++ < 40) {
      const n = q.path[0], dx = n[0] - p.x, dy = n[1] - p.y, d = Math.hypot(dx, dy); if (d < 1e-4) { q.path.shift(); continue; }
      if (d > .06) { if (Math.abs(dx) > Math.abs(dy)) { p.fx = Math.sign(dx); p.fy = 0; } else { p.fx = 0; p.fy = Math.sign(dy); } }
      const m = Math.min(d, rem); p.x += dx / d * m; p.y += dy / d * m; rem -= m; if (m >= d - 1e-9) q.path.shift();
    }
    p.ph += dt * 8.5 * p.sp;
    if (!q.path.length) { p.moving = false; p.pose = 'stand'; p.q.shift(); }
  }
  function stepSit(p, q, dt) {
    const s = q.seat; if (q.e === undefined) { q.e = 0; q.x0 = p.x; q.y0 = p.y; p.fx = s.f[0]; p.fy = s.f[1]; p.seat = s; p.moving = false; }
    q.e += dt / .55; const u = ease(clamp(q.e, 0, 1)); p.x = lerp(q.x0, s.pos[0], u); p.y = lerp(q.y0, s.pos[1], u); p.sit = u; p.zo = .05 * Math.sin(Math.PI * u);
    if (q.e >= 1) { p.sit = 1; p.zo = 0; p.state = 'sit'; p.q.shift(); if (p.bagOn) { p.bagOn = false; setAct(p, 'unpack', 1.6); } else nextAct(p); if (p.me) onMeSit(); }
  }
  function stepStand(p, q, dt) {
    const s = p.seat; if (q.e === undefined) { q.e = 0; p.state = 'up'; }
    q.e += dt / .5; const u = ease(clamp(q.e, 0, 1)); p.x = lerp(s.pos[0], s.stand[0], u); p.y = lerp(s.pos[1], s.stand[1], u); p.sit = 1 - u;
    if (q.e >= 1) { p.sit = 0; p.pose = 'stand'; p.q.shift(); if (q.bag) p.bagOn = true; if (q.rel) { if (s.who === p) s.who = null; p.seat = null; } }
  }
  function updPerson(p, dt) {
    const q = p.q[0];
    if (q) {
      if (q.t === 'go') stepGo(p, q, dt);
      else if (q.t === 'sit') stepSit(p, q, dt);
      else if (q.t === 'stand') stepStand(p, q, dt);
      else if (q.t === 'wait') { if (q.e === undefined) { q.e = 0; p.at = 0; p.pose = q.pose || 'stand'; if (q.face) { p.fx = q.face[0]; p.fy = q.face[1]; } if (q.say) say(p, q.say); if (q.fn) q.fn(); } q.e += dt; p.at += dt; if (q.e >= q.d) { p.pose = 'stand'; p.q.shift(); } }
      else if (q.t === 'fn') { p.q.shift(); q.f(p); }
    } else if (p.state === 'sit') {
      if (p.restT > 0) p.restT -= dt;
      if (!p.me && !p.leaving && simT >= p.leaveAt && p.act !== 'unpack') startLeave(p);
      p.at += dt;
      if (p.act === 'write') p.wr = Math.min(1, p.wr + dt / 14);
      if (p.act === 'flip') p.flip = clamp(p.at / p.ad, 0, 1);
      if (p.act === 'erase' && rnd() < dt * 9) { const e = P(p.x + p.fx * .4, p.y + p.fy * .4, .66); parts.push({ x: e[0] + (rnd() - .5) * 8, y: e[1], vx: (rnd() - .5) * 26, vy: -8 - rnd() * 14, life: .6, t: 0, col: '#fff', r: 1.1 }); }
      if (p.at >= p.ad) { const cb = p.onAct; p.onAct = null; if (p.act === 'flip') { p.flip = 0; p.wr = 0; } p.lookAt = null; if (cb) cb(); else nextAct(p); }
    }
    p.unpack += (p.unpackT - p.unpack) * Math.min(1, dt * 5);
    p.blink -= dt; if (p.blink < -.14) p.blink = 2 + rnd() * 4;
    // しぐさを、なめらかに近づける
    const o = poseOf(p), k = Math.min(1, dt * 9);
    p.lean += (o.lean - p.lean) * k; p.pitch += (o.pitch - p.pitch) * k; p.yaw += (o.yaw - p.yaw) * k; p.bend += (o.bend - p.bend) * k; p.hold = o.hold;
    for (let i = 0; i < 3; i++) { p.hl[i] += (o.hl[i] - p.hl[i]) * k; p.hr[i] += (o.hr[i] - p.hr[i]) * k; }
  }
  const CLOCK = [5.04, 0];
  function yawTo(p, pt) { const vx = pt[0] - p.x, vy = pt[1] - p.y; return clamp(Math.atan2(p.fx * vy - p.fy * vx, p.fx * vx + p.fy * vy), -1.25, 1.25); }
  const mix3 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
  function poseOf(p) {
    const t = p.at, o = { lean: 0, pitch: 0, yaw: 0, bend: 0, hl: [0, -.2, .5], hr: [0, .2, .5], hold: null };
    if (p.moving) { const s = Math.sin(p.ph); o.hl = [.13 * s, -.21, .52]; o.hr = [-.13 * s, .21, .52]; if (p.staff) { o.hl = [.14, -.14, .74]; o.hold = 'clip'; } return o; }
    const DL = [.42, -.15, .66], DR = [.4, .1, .665];
    if (p.sit > .5) {
      const u = clamp(t / p.ad, 0, 1);
      switch (p.act) {
        case 'write': { const pause = Math.sin(t * .9 + p.id) > .8; o.lean = .24; o.pitch = .55; o.hl = DL; o.hr = [.4 + (pause ? 0 : .012 * Math.sin(t * 14)), .05 + .11 * ((t * .32 + p.id * .37) % 1) + (pause ? 0 : .012 * Math.sin(t * 19)), .665]; o.hold = 'pen'; break; }
        case 'read': o.lean = .16; o.pitch = .45; o.yaw = .13 * Math.sin(t * .7 + p.id); o.hl = [.42, -.2, .66]; o.hr = [.42, .2, .66]; break;
        case 'flip': o.lean = .18; o.pitch = .45; o.hl = DL; o.hr = [.46, lerp(.19, -.04, ease(u)), .67 + .1 * Math.sin(Math.PI * u)]; break;
        case 'think': o.lean = .02; o.pitch = -.28; o.yaw = .3 + .08 * Math.sin(t * 1.3); o.hl = DL; o.hr = [.14, .19, .93 + .012 * Math.sin(t * 7)]; o.hold = 'pen'; break;
        case 'erase': o.lean = .27; o.pitch = .55; o.hl = [.43, -.17, .66]; o.hr = [.41, .08 + .07 * Math.sin(t * 24), .665]; o.hold = 'eraser'; break;
        case 'drink': { const k = Math.pow(Math.sin(Math.PI * clamp(u * 1.1, 0, 1)), .6); o.lean = .05; o.pitch = -.42 * k; o.hl = DL; o.hr = mix3([.66, .3, .7], [.13, .1, .98], k); o.hold = 'cup'; break; }
        case 'stretch': { const k = ease(clamp(Math.min(u, 1 - u) * 5, 0, 1)), w = .02 * Math.sin(t * 5); o.lean = -.2 * k; o.pitch = -.35 * k; o.hl = mix3(DL, [-.04, -.22, 1.43 + w], k); o.hr = mix3(DR, [-.04, .22, 1.43 - w], k); break; }
        case 'clock': o.pitch = -.2; o.yaw = yawTo(p, CLOCK); o.hl = [.42, -.2, .66]; o.hr = [.42, .2, .66]; break;
        case 'sleepy': { const ph = (t * .42) % 1, last = u > .9; o.pitch = last ? -.1 : .4 + .6 * ph * ph; o.lean = last ? 0 : .2 + .12 * ph; o.hl = [.42, -.2, .66]; o.hr = [.42, .2, .66]; break; }
        case 'nod': o.pitch = .15 + .32 * Math.max(0, Math.sin(t * 10)); o.yaw = p.lookAt ? yawTo(p, p.lookAt) : 0; o.hl = DL; o.hr = DR; break;
        case 'guts': o.yaw = p.lookAt ? yawTo(p, p.lookAt) : 0; o.pitch = -.1; o.hl = DL; o.hr = [.02, .25, 1.18 + .07 * Math.abs(Math.sin(t * 9))]; o.hold = 'fist'; break;
        case 'wave': o.yaw = p.lookAt ? yawTo(p, p.lookAt) : 0; o.hl = DL; o.hr = [0, .27 + .07 * Math.sin(t * 12), 1.24]; break;
        case 'pack': case 'unpack': o.lean = .2; o.pitch = .4; o.hl = [.4 + .08 * Math.sin(t * 8), -.15, .69]; o.hr = [.4 - .08 * Math.sin(t * 8), .15, .69]; break;
        default: o.lean = -.06; o.pitch = .05; o.yaw = .28 * Math.sin(t * .5 + p.id); o.hl = [.2, -.11, .52]; o.hr = [.2, .11, .52];
      }
      return o;
    }
    switch (p.pose) {
      case 'stretchs': { const w = Math.sin(t * 1.5); o.bend = .55 * w; o.pitch = -.2; o.hl = [0, -.18 + .1 * w, 1.5]; o.hr = [0, .18 + .1 * w, 1.5]; break; }
      case 'drinks': { const k = Math.max(0, Math.sin(t * 1.3)); o.pitch = -.3 * k; o.hr = mix3([.16, .12, .82], [.14, .08, 1.02], k); o.hold = 'pcup'; break; }
      case 'nods': o.pitch = .1 + .3 * Math.max(0, Math.sin(t * 8)); o.hl = [.14, -.14, .74]; o.hold = 'clip'; break;
      case 'wave': o.yaw = yawTo(p, [me.x, me.y]); o.hr = [0, .27 + .07 * Math.sin(t * 12), 1.26]; break;
      default: if (p.staff) { o.hl = [.14, -.14, .74]; o.hold = 'clip'; }
    }
    return o;
  }

  // ---------- 人をえがく ----------
  function drawPerson(p) {
    const L = p.look, k = p.sc, fx = p.fx, fy = p.fy, rx = -fy, ry = fx;
    const A = (a, b, z) => P(p.x + (fx * a + rx * b) * k, p.y + (fy * a + ry * b) * k, z * k + p.zo);
    const back = fx + fy < 0, sit = p.sit, hipZ = lerp(.4, .37, sit), bob = p.moving ? Math.abs(Math.sin(p.ph)) * .028 : 0;
    if (sit < .6) { const s0 = P(p.x, p.y, 0); ell(s0[0], s0[1], 12 * k, 6 * k, 'rgba(40,30,60,.16)'); }
    if (p.me && sit < .6) { const s0 = P(p.x, p.y, 0); ell(s0[0], s0[1], 15, 7.5, null, 'rgba(79,70,229,.7)', 1.6); }
    const hip = A(0, 0, hipZ + .06 + bob), neck = A(p.lean * .17, p.bend * .1, hipZ + .42 + bob);
    const arm = (side, h) => {
      const s = A(p.lean * .15, side * .17 + p.bend * .09, hipZ + .39 + bob), e = A(h[0], h[1], h[2] + bob * .5);
      seg([s, e], 6.6 * k, sh(L.top, .62)); seg([s, e], 5.2 * k, sh(L.top, .92));
      if (side === 1 && p.hold) drawHeld(p, e, k);
      if (side === -1 && p.hold === 'clip') { ctx.fillStyle = '#8b5e34'; ctx.fillRect(e[0] - 5, e[1] - 12, 10, 13); ctx.fillStyle = '#fff'; ctx.fillRect(e[0] - 3.8, e[1] - 10, 7.6, 10); }
      ell(e[0], e[1], 3.1 * k, 3.1 * k, L.skin, sh(L.skin, .72), .6);
    };
    const dep = h => (fx + fy) * h[0] + (rx + ry) * h[1];
    const arms = [[-1, p.hl], [1, p.hr]];
    for (const [sd, h] of arms) if (dep(h) < -.02) arm(sd, h);
    const bag = () => { if (!p.bagOn) return; const c = A(-.2, 0, hipZ + .26 + bob); rr(c[0] - 8, c[1] - 11, 16, 21, 5); ctx.fillStyle = L.bagc; ctx.fill(); ctx.strokeStyle = sh(L.bagc, .6); ctx.lineWidth = .8; ctx.stroke(); rr(c[0] - 5, c[1] - 1, 10, 7, 2); ctx.fillStyle = sh(L.bagc, 1.25); ctx.fill(); };
    if (!back) bag();
    for (const side of [-1, 1]) {
      const st = p.moving ? Math.sin(p.ph) * side * .12 : 0, lift = p.moving ? Math.max(0, Math.cos(p.ph) * side) * .05 : 0;
      const h0 = A(0, side * .085, hipZ + .03), kn = A(.25 * sit + st * .5, side * .085, lerp(hipZ * .5, hipZ, sit) + lift * .5), ft = A(.27 * sit + st, side * .085, .03 + lift);
      seg([h0, kn, ft], 6.8 * k, sh(L.pant, .62)); seg([h0, kn, ft], 5.4 * k, L.pant); ell(ft[0] + (fx - fy) * 1.6, ft[1] + (fx + fy) * .8 + 1, 4 * k, 2.5 * k, '#2b2f3a');
    }
    seg([hip, neck], 18.5 * k, sh(L.top, .62)); seg([hip, neck], 17 * k, L.top);
    if (p.staff && !back) { seg([[neck[0] - 4, neck[1] - 2], [neck[0], neck[1] + 9], [neck[0] + 4, neck[1] - 2]], 1.2, '#2563eb'); ctx.fillStyle = '#fff'; ctx.fillRect(neck[0] - 3, neck[1] + 8, 6, 7); }
    if (back) bag();
    for (const [sd, h] of arms) if (dep(h) >= -.02) arm(sd, h);
    // 頭
    const hc = A(p.lean * .2 + p.pitch * .06, p.bend * .13, hipZ + .42 + .225 - p.pitch * .03 + bob), R = 11.4 * k;
    const cy = Math.cos(p.yaw), sy = Math.sin(p.yaw), hx = fx * cy + rx * sy, hy = fy * cy + ry * sy, hv = (hx + hy) * Math.SQRT1_2;
    let nx = hx - hy, ny = (hx + hy) * .5; const nl = Math.hypot(nx, ny) || 1; nx /= nl; ny /= nl;
    let qx = -hy - hx, qy = (hx - hy) * .5; const ql = Math.hypot(qx, qy) || 1; qx /= ql; qy /= ql;
    const hcol = L.hc, front = hv > 0;
    const longHair = () => ell(hc[0] - nx * R * (front ? .35 : .2), hc[1] + R * (front ? .45 : .42), R * 1.02, R * .92, hcol);
    const pony = () => { const sw = p.moving ? Math.sin(p.ph) * 1.6 : 0; ell(hc[0] - nx * R * 1.02 + sw, hc[1] - ny * R * 1.0 + R * .28, R * .4, R * .52, hcol, sh(hcol, .7), .5); };
    if (L.hair === 1 && front) longHair();
    if (L.hair === 2 && front) pony();
    if (L.hair === 3) ell(hc[0] - nx * R * .25, hc[1] - R * 1.02, R * .42, R * .4, hcol, sh(hcol, .7), .5);
    if (L.hair === 4) { ctx.fillStyle = hcol; for (let i = 0; i < 5; i++) { const a = -Math.PI * (.2 + i * .15), a1 = a - .2, a2 = a + .2; ctx.beginPath(); ctx.moveTo(hc[0] + Math.cos(a1) * R * .9, hc[1] + Math.sin(a1) * R * .9); ctx.lineTo(hc[0] + Math.cos(a) * R * 1.32, hc[1] + Math.sin(a) * R * 1.32); ctx.lineTo(hc[0] + Math.cos(a2) * R * .9, hc[1] + Math.sin(a2) * R * .9); ctx.fill(); } }
    ell(hc[0], hc[1], R, R, L.skin, sh(L.skin, .7), .7);
    ctx.save(); ctx.beginPath(); ctx.arc(hc[0], hc[1], R + .5, 0, TAU); ctx.clip();
    const kk = lerp(.4, .78, clamp(hv * 1.6 + .5, 0, 1));
    ell(hc[0] - nx * R * kk, hc[1] - ny * R * kk - R * .3, R * 1.07, R * 1.07, hcol);
    ctx.fillStyle = hcol; ctx.fillRect(hc[0] - R - 1, hc[1] - R - 1, 2 * R + 2, R * .64);
    ctx.restore();
    if (hv > -.1) {
      const ex = hc[0] + nx * R * .4, ey = hc[1] + ny * R * .4 + R * (.1 + p.pitch * .18), shut = p.blink < 0 || p.act === 'sleepy';
      for (const sgn of [-1, 1]) { const x = ex + qx * R * .36 * sgn, y = ey + qy * R * .36 * sgn; if (Math.hypot(x - hc[0], y - hc[1]) > R * .92) continue; if (shut) seg([[x - 1.6, y], [x + 1.6, y]], 1, '#3b2f2f'); else ell(x, y, 1.35 * k, 1.8 * k, '#3b2f2f'); }
      if (hv > .2) { ctx.beginPath(); ctx.arc(hc[0] + nx * R * .5, hc[1] + ny * R * .5 + R * .36, 1.9, .15 * Math.PI, .85 * Math.PI); ctx.strokeStyle = '#b4534a'; ctx.lineWidth = 1; ctx.stroke(); }
    }
    if (L.hair === 1 && !front) longHair();
    if (L.hair === 2 && !front) pony();
    if (L.hp) { ctx.beginPath(); ctx.moveTo(hc[0] - qx * R, hc[1] - qy * R); ctx.quadraticCurveTo(hc[0], hc[1] - R * 1.95, hc[0] + qx * R, hc[1] + qy * R); ctx.strokeStyle = '#374151'; ctx.lineWidth = 2.2; ctx.stroke(); ell(hc[0] - qx * R * .98, hc[1] - qy * R * .98 + 1.5, R * .3, R * .36, '#374151'); ell(hc[0] + qx * R * .98, hc[1] + qy * R * .98 + 1.5, R * .3, R * .36, '#374151'); }
    p.hs[0] = hc[0]; p.hs[1] = hc[1] - R;
    if (p.sit > .5 && p.act === 'think') { const b = (T * 1.4) % 1; for (let i = 0; i < 3; i++) ell(hc[0] + 9 + i * 5, hc[1] - R - 3 - i * 4 - b * 2, 1.4 + i * .5, 1.4 + i * .5, 'rgba(255,255,255,.92)', 'rgba(100,116,139,.6)', .5); }
    if (p.sit > .5 && p.act === 'sleepy' && p.at / p.ad < .9) { ctx.fillStyle = 'rgba(71,85,105,.85)'; ctx.textAlign = 'left'; for (let i = 0; i < 2; i++) { const b = (T * .6 + i * .5) % 1; ctx.font = `800 ${7 + b * 5}px ${FONT}`; ctx.globalAlpha = 1 - b; ctx.fillText('z', hc[0] + 9 + b * 8, hc[1] - R - 2 - b * 14); } ctx.globalAlpha = 1; }
  }
  function drawCup(x, y, kind, k) {
    k = k || 1;
    if (kind === 0) { rr(x - 2.6 * k, y - 11 * k, 5.2 * k, 11 * k, 1.5); ctx.fillStyle = '#5ec4d6'; ctx.fill(); ctx.strokeStyle = '#2f8ea1'; ctx.lineWidth = .6; ctx.stroke(); ctx.fillStyle = '#f8fafc'; ctx.fillRect(x - 1.6 * k, y - 13 * k, 3.2 * k, 2.4 * k); }
    else if (kind === 1) { rr(x - 3.2 * k, y - 8.5 * k, 6.4 * k, 8.5 * k, 1.5); ctx.fillStyle = '#475569'; ctx.fill(); ctx.fillStyle = '#94a3b8'; ctx.fillRect(x - 3.2 * k, y - 9.3 * k, 6.4 * k, 1.8 * k); }
    else { ctx.beginPath(); ctx.moveTo(x - 3.3 * k, y - 8 * k); ctx.lineTo(x + 3.3 * k, y - 8 * k); ctx.lineTo(x + 2.4 * k, y); ctx.lineTo(x - 2.4 * k, y); ctx.closePath(); ctx.fillStyle = '#fff'; ctx.fill(); ctx.strokeStyle = '#b9a58c'; ctx.lineWidth = .6; ctx.stroke(); ctx.fillStyle = '#b08968'; ctx.fillRect(x - 3 * k, y - 5.6 * k, 6 * k, 2.4 * k); }
  }
  function drawHeld(p, e, k) {
    const h = p.hold;
    if (h === 'pen') seg([[e[0] + 1, e[1] + 1], [e[0] + 4.5, e[1] - 8]], 1.7, '#f59e0b');
    else if (h === 'cup') drawCup(e[0], e[1] + 3, p.look.drink, 1);
    else if (h === 'pcup') drawCup(e[0], e[1] + 2, 2, 1);
    else if (h === 'eraser') { ctx.fillStyle = '#f8fafc'; ctx.fillRect(e[0] - 2.5, e[1] - 1, 5, 4); ctx.fillStyle = '#60a5fa'; ctx.fillRect(e[0] - 2.5, e[1] - 3, 5, 2.4); }
    else if (h === 'fist') star(e[0] + 8, e[1] - 9, 4 + 1.5 * Math.sin(T * 12), '#fbbf24');
  }
  function star(x, y, r, col) { ctx.beginPath(); for (let i = 0; i < 8; i++) { const a = i / 8 * TAU - Math.PI / 2, q = i % 2 ? r * .38 : r; ctx.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } ctx.closePath(); ctx.fillStyle = col; ctx.fill(); }

  // ---------- ブース席 ----------
  function occ(s) { return s.who && s.who.seat === s ? s.who : null; }
  function drawPanel(s) {
    const M = MOOD[S.mood], p = occ(s), q = (a, z) => { const w = s.m(a, s.o + .101); return P(w[0], w[1], z); };
    sbox(s, s.c - .5, .04, 0, 1, .06, 1.12, M.panel);
    poly([q(s.c - .4, 1.06), q(s.c + .4, 1.06), q(s.c + .4, 1.015), q(s.c - .4, 1.015)], p ? '#fff3c4' : '#d5dbe3', p ? '#f2cf6b' : '#b8c0cc', .6);
    if (p && p.unpack > .5) { const n = p.look.note, cs = ['#fde68a', '#fbcfe8', '#bbf7d0', '#bfdbfe']; for (let i = 0; i < 1 + n % 3; i++) { const a = s.c - .34 + ((n + i * 2) % 5) * .15, z = .8 + ((i + n) % 2) * .06; poly([q(a, z + .1), q(a + .1, z + .1), q(a + .1, z), q(a, z)], cs[(n + i) % 4], 'rgba(0,0,0,.15)', .4); } }
  }
  function drawDesk(s) {
    const M = MOOD[S.mood], p = occ(s);
    sbox(s, s.c - .48, .1, .58, .96, .6, .045, M.desk, sh(M.desk, 1.12));
    if (!p || p.unpack < .02) return;
    const u = p.unpack, f = s.f, r = [-f[1], f[0]], z0 = .628, col = p.look.subj >= 0 ? SUBJ[p.look.subj][1] : '#4f46e5';
    const SP = (a, b, z) => P(s.pos[0] + f[0] * a + r[0] * b, s.pos[1] + f[1] * a + r[1] * b, z === undefined ? z0 : z);
    const lb = (a, b, la, lw, h, c) => { const cx = s.pos[0] + f[0] * a + r[0] * b, cy = s.pos[1] + f[1] * a + r[1] * b, ex = f[0] ? la : lw, ey = f[0] ? lw : la; box(cx - ex / 2, cy - ey / 2, z0, ex, ey, h, c); };
    lb(.76, -.36, .16, .22, .05 * u, sh(col, .85)); lb(.5, -.4, .2, .07, .035 * u, pick2(p, ['#f472b6', '#38bdf8', '#a3e635', '#fb923c']));
    const hw = .2 * u, hd = .135 * u, a0 = .5;
    poly([SP(a0 - hd - .012, -hw - .012), SP(a0 + hd + .012, -hw - .012), SP(a0 + hd + .012, hw + .012), SP(a0 - hd - .012, hw + .012)], col, sh(col, .6), .6);
    poly([SP(a0 - hd, -hw), SP(a0 + hd, -hw), SP(a0 + hd, hw), SP(a0 - hd, hw)], '#fffefa', '#cbd5e1', .5);
    seg([SP(a0 - hd, 0), SP(a0 + hd, 0)], .8, '#cbd5e1');
    if (u > .8) {
      ctx.lineCap = 'butt';
      for (let i = 0; i < 4; i++) seg([SP(a0 + hd - .04 - i * .06, -hw + .03), SP(a0 + hd - .04 - i * .06, -.03 - (i % 2) * .04)], .7, '#a8b3c2');
      const n = p.wr * 4; for (let i = 0; i < n; i++) { const e = Math.min(1, n - i); seg([SP(a0 + hd - .04 - i * .06, .03), SP(a0 + hd - .04 - i * .06, .03 + (hw - .06) * e)], .7, '#7c8aa0'); }
      if (p.flip > 0) { const th = Math.PI * p.flip, b = hw * Math.cos(th), z = z0 + hw * Math.sin(th) * .9; poly([SP(a0 - hd, 0), SP(a0 + hd, 0), SP(a0 + hd, b, z), SP(a0 - hd, b, z)], '#ffffff', '#b6c2d1', .6); }
    }
    if (p.hold !== 'cup') { const c = SP(.72, .34); drawCup(c[0], c[1] + 1, p.look.drink, u); }
  }
  const pick2 = (p, a) => a[(p.look.idx + 40) % a.length];
  function drawDiv(d) {
    const s = d.s, M = MOOD[S.mood], q = (b, z) => { const w = s.m(d.a, s.o + b); return P(w[0], w[1], z); };
    sbox(s, d.a - .02, .1, 0, .04, .6, .6, sh(M.panel, .95));
    poly([q(.1, .6), q(.7, .6), q(.7, .9), q(.1, 1.1)], 'rgba(222,236,250,.4)', 'rgba(255,255,255,.95)', 1);
    seg([q(.16, .98), q(.6, .76)], .8, 'rgba(255,255,255,.55)');
  }
  function drawChair(s, cx, cy, part) {
    const mine = s.who === me, c = mine ? '#6366f1' : '#6b7a90';
    if (part === 0) { const a = P(cx, cy, .3), b = P(cx, cy, .04); ell(b[0], b[1], 10, 5, 'rgba(40,30,60,.14)'); seg([a, b], 2.6, '#4b5563'); seg([P(cx - .13, cy, .03), P(cx + .13, cy, .03)], 2, '#4b5563'); seg([P(cx, cy - .13, .03), P(cx, cy + .13, .03)], 2, '#4b5563'); box(cx - .16, cy - .16, .3, .32, .32, .05, c); }
    else if (s.f[1]) box(cx - .16, cy + .14, .38, .32, .04, .36, sh(c, .88)); else box(cx + .14, cy - .16, .38, .04, .32, .36, sh(c, .88));
  }
  function drawBag(x, y, col) { const b = P(x, y, 0); ell(b[0], b[1] + 1, 9, 4.5, 'rgba(40,30,60,.14)'); box(x - .1, y - .08, 0, .2, .16, .28, col); const t = P(x, y, .3); ctx.beginPath(); ctx.arc(t[0], t[1] + 1, 4, Math.PI, 0); ctx.strokeStyle = sh(col, .7); ctx.lineWidth = 1.4; ctx.stroke(); }
  function drawServer() {
    const b = P(.36, 5.65, 0); ell(b[0], b[1] + 3, 16, 8, 'rgba(40,30,60,.14)');
    box(.2, 5.48, 0, .32, .34, .92, '#e8eef4'); cyl(.36, 5.65, .92, .12, .12, .32, '#a7d8f5', '#c9e9fb');
    const t = (T * .5) % 3; if (t < 1) { const c = P(.36, 5.65, .96 + t * .24); ell(c[0] + Math.sin(T * 6) * 1.5, c[1], 1.6, 1.6, 'rgba(255,255,255,.8)'); }
    const f1 = P(.521, 5.58, .66), f2 = P(.521, 5.72, .66); ell(f1[0], f1[1], 1.8, 1.8, '#ef4444'); ell(f2[0], f2[1], 1.8, 1.8, '#3b82f6');
    poly([P(.521, 5.52, .6), P(.521, 5.78, .6), P(.521, 5.78, .44), P(.521, 5.52, .44)], '#cbd5e1', '#94a3b8', .5);
  }
  function drawPlant() {
    const x = 6.44, y = .26; const b = P(x, y, 0); ell(b[0], b[1] + 2, 12, 6, 'rgba(40,30,60,.14)'); cyl(x, y, 0, .09, .12, .26, '#c2703d', '#5b3b24');
    const t = P(x, y, .26);
    for (let i = 0; i < 7; i++) { const a = -Math.PI / 2 + (i - 3) * .36 + Math.sin(T * .8 + i) * .03, l = 22 + (i % 3) * 7; ctx.save(); ctx.translate(t[0], t[1]); ctx.rotate(a); ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(l * .5, -6, l, 0); ctx.quadraticCurveTo(l * .5, 6, 0, 0); ctx.fillStyle = i % 2 ? '#3f9b62' : '#2f8552'; ctx.fill(); ctx.restore(); }
  }

  // ---------- ゆか・かべ・窓・ドア ----------
  const SKY = [[0, [10, 14, 40], [28, 36, 84], 0], [4.5, [16, 20, 56], [46, 50, 104], 0], [5.6, [70, 74, 140], [246, 170, 128], .25], [7, [126, 196, 250], [222, 240, 255], .8], [12, [92, 176, 246], [206, 232, 255], 1], [15.5, [110, 186, 244], [255, 236, 200], .85], [17, [98, 110, 190], [255, 160, 96], .45], [18.2, [44, 48, 110], [214, 112, 110], .15], [19.3, [16, 22, 62], [60, 58, 112], 0], [24, [10, 14, 40], [28, 36, 84], 0]];
  let SK = { top: [0, 0, 0], bot: [0, 0, 0], dl: 1, h: 12 };
  function sky() { const h = hourF(); let i = 0; while (i < SKY.length - 2 && h >= SKY[i + 1][0]) i++; const a = SKY[i], b = SKY[i + 1], u = clamp((h - a[0]) / (b[0] - a[0]), 0, 1), mx = (p, q) => p.map((v, j) => Math.round(lerp(v, q[j], u))); SK = { top: mx(a[1], b[1]), bot: mx(a[2], b[2]), dl: lerp(a[3], b[3], u), h }; }
  function drawFloor() {
    const M = MOOD[S.mood];
    poly([P(0, RY, 0), P(RX, RY, 0), P(RX, RY, -.22), P(0, RY, -.22)], sh(M.fb, .74)); poly([P(RX, 0, 0), P(RX, RY, 0), P(RX, RY, -.22), P(RX, 0, -.22)], sh(M.fb, .62));
    poly([P(0, 0), P(RX, 0), P(RX, RY), P(0, RY)], M.fa);
    onFloor(0, () => { ctx.fillStyle = M.fb; for (let i = 0; i < 7; i++) for (let j = 0; j < 7; j++) if ((i + j) % 2) ctx.fillRect(i * TW, j * TW, Math.min(1, RX - i) * TW, Math.min(1, RY - j) * TW); ctx.strokeStyle = 'rgba(255,255,255,.14)'; ctx.lineWidth = 1; for (let i = 1; i < 7; i++) { ctx.beginPath(); ctx.moveTo(i * TW, 0); ctx.lineTo(i * TW, RY * TW); ctx.moveTo(0, i * TW); ctx.lineTo(RX * TW, i * TW); ctx.stroke(); } });
    if (SK.dl > .25) { const a = (SK.dl - .25) * .26; for (const [x0, x1] of WINS) poly([P(x0 + .25, 1.35), P(x1 + .25, 1.35), P(x1 + 1.0, 2.95), P(x0 + 1.0, 2.95)], `rgba(255,246,206,${a})`); }
    // 入口のマット
    poly([P(5.66, .12), P(6.3, .12), P(6.3, .62), P(5.66, .62)], '#7c8698', '#5f6878', .8);
  }
  const WINS = [[.75, 2.3], [2.9, 4.45]];
  function drawWindow(x0, x1, idx) {
    const u0 = x0 * TW, u1 = x1 * TW, v0 = -2.32 * ZH, v1 = -1.34 * ZH, w = u1 - u0, h = v1 - v0, night = 1 - clamp(SK.dl * 3, 0, 1);
    ctx.fillStyle = '#fdfdfb'; ctx.fillRect(u0 - 3, v0 - 3, w + 6, h + 6);
    ctx.save(); ctx.beginPath(); ctx.rect(u0, v0, w, h); ctx.clip();
    const g = ctx.createLinearGradient(0, v0, 0, v1); g.addColorStop(0, rgbs(SK.top)); g.addColorStop(1, rgbs(SK.bot)); ctx.fillStyle = g; ctx.fillRect(u0, v0, w, h);
    const R = rng(77 + idx * 13);
    if (night > .05) { for (let i = 0; i < 14; i++) { const x = u0 + R() * w, y = v0 + R() * h * .6, tw = .5 + .5 * Math.sin(T * (1 + R() * 2) + i); ctx.fillStyle = `rgba(255,255,240,${night * (.35 + .6 * tw)})`; ctx.fillRect(x, y, 1.3, 1.3); } if (idx === 1) { ell(u0 + w * .7, v0 + h * .28, 6, 6, `rgba(255,248,214,${night})`); ell(u0 + w * .7 + 2.5, v0 + h * .28 - 1.5, 5, 5, rgbs(SK.top)); } }
    else { for (let i = 0; i < 14; i++) R(); }
    if (SK.dl > .2) { for (let i = 0; i < 2; i++) { const x = u0 + ((T * (1.2 + i * .5) + i * 47 + idx * 23) % (w + 50)) - 25, y = v0 + h * (.22 + i * .2); ctx.fillStyle = `rgba(255,255,255,${.75 * SK.dl})`; ctx.beginPath(); ctx.ellipse(x, y, 13, 4.5, 0, 0, TAU); ctx.ellipse(x + 8, y - 3, 8, 4, 0, 0, TAU); ctx.fill(); } }
    const bc = SK.dl > .5 ? '#9db3c8' : SK.dl > .1 ? '#5b5f8a' : '#1b2148';
    for (let x = u0 - 2; x < u1;) { const bw = 7 + R() * 9, bh = 8 + R() * 20; ctx.fillStyle = bc; ctx.fillRect(x, v1 - bh, bw, bh); if (night > .3) { ctx.fillStyle = `rgba(255,222,130,${night * .9})`; for (let yy = v1 - bh + 3; yy < v1 - 3; yy += 5) for (let xx = x + 2; xx < x + bw - 2; xx += 4) if (R() < .45) ctx.fillRect(xx, yy, 1.6, 2.2); } else { for (let yy = v1 - bh + 3; yy < v1 - 3; yy += 5) for (let xx = x + 2; xx < x + bw - 2; xx += 4) R(); } x += bw + 1; }
    ctx.restore();
    ctx.strokeStyle = '#fdfdfb'; ctx.lineWidth = 2.2; ctx.beginPath(); ctx.moveTo(u0 + w / 2, v0); ctx.lineTo(u0 + w / 2, v1); ctx.moveTo(u0, v0 + h * .45); ctx.lineTo(u1, v0 + h * .45); ctx.stroke();
    ctx.strokeStyle = 'rgba(90,80,70,.35)'; ctx.lineWidth = .8; ctx.strokeRect(u0 - 3, v0 - 3, w + 6, h + 6); ctx.fillStyle = '#efe9dc'; ctx.fillRect(u0 - 5, v1 + 3, w + 10, 3.5);
  }
  function drawWalls() {
    const M = MOOD[S.mood];
    poly([P(0, 0, 0), P(0, RY, 0), P(0, RY, RH), P(0, 0, RH)], M.wl); poly([P(0, 0, 0), P(RX, 0, 0), P(RX, 0, RH), P(0, 0, RH)], M.wr);
    poly([P(0, 0, RH), P(0, RY, RH), P(-.12, RY, RH), P(-.12, -.12, RH)], sh(M.wl, .8)); poly([P(0, 0, RH), P(RX, 0, RH), P(RX, -.12, RH), P(-.12, -.12, RH)], sh(M.wr, .86));
    poly([P(0, RY, 0), P(-.12, RY, 0), P(-.12, RY, RH), P(0, RY, RH)], sh(M.wl, .7)); poly([P(RX, 0, 0), P(RX, -.12, 0), P(RX, -.12, RH), P(RX, 0, RH)], sh(M.wr, .7));
    poly([P(0, 0, 0), P(0, RY, 0), P(0, RY, .12), P(0, 0, .12)], sh(M.wl, .82)); poly([P(0, 0, 0), P(DX0, 0, 0), P(DX0, 0, .12), P(0, 0, .12)], sh(M.wr, .84)); poly([P(DX1, 0, 0), P(RX, 0, 0), P(RX, 0, .12), P(DX1, 0, .12)], sh(M.wr, .84));
    const hm = hourF();
    planeY(0, () => {
      WINS.forEach((w, i) => drawWindow(w[0], w[1], i));
      // 時計（今の時刻）
      const cx = CLOCK[0] * TW, cy = -2.12 * ZH, r = 12.5; ell(cx, cy, r + 2, r + 2, '#334155'); ell(cx, cy, r, r, '#fffdf7');
      ctx.strokeStyle = '#64748b'; ctx.lineWidth = 1; for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; ctx.beginPath(); ctx.moveTo(cx + Math.cos(a) * (r - 2.2), cy + Math.sin(a) * (r - 2.2)); ctx.lineTo(cx + Math.cos(a) * (r - .6), cy + Math.sin(a) * (r - .6)); ctx.stroke(); }
      const mn = (hm % 1) * 60, se = Math.floor((mn % 1) * 60), hand = (a, l, lw, c) => { ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.sin(a) * l, cy - Math.cos(a) * l); ctx.strokeStyle = c; ctx.lineWidth = lw; ctx.lineCap = 'round'; ctx.stroke(); };
      hand((hm % 12) / 12 * TAU, r * .5, 2, '#1e293b'); hand(mn / 60 * TAU, r * .78, 1.4, '#1e293b'); hand(se / 60 * TAU, r * .82, .7, '#ef4444'); ell(cx, cy, 1.3, 1.3, '#1e293b');
      // 入口の表示
      ctx.fillStyle = '#4f46e5'; rr(DX0 * TW + 3, -2.36 * ZH, (DX1 - DX0) * TW - 6, 13, 3); ctx.fill(); ctx.fillStyle = '#fff'; ctx.font = `800 9px ${FONT}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('自習室', (DX0 + DX1) / 2 * TW, -2.36 * ZH + 7);
      if (S.mood === 2) { const cs = ['#f87171', '#fbbf24', '#34d399', '#60a5fa', '#c084fc']; ctx.strokeStyle = '#a8a29e'; ctx.lineWidth = .8; ctx.beginPath(); ctx.moveTo(.2 * TW, -2.52 * ZH); ctx.lineTo(4.7 * TW, -2.52 * ZH); ctx.stroke(); for (let i = 0; i < 17; i++) { const x = (.3 + i * .26) * TW, y = -2.52 * ZH; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 9, y); ctx.lineTo(x + 4.5, y + 9 + Math.sin(T * 2 + i) * .8); ctx.closePath(); ctx.fillStyle = cs[i % 5]; ctx.fill(); } }
    });
    planeX(0, () => {
      // ホワイトボード（今日の目標）
      const u0 = (RY - 4.95) * TW, u1 = (RY - 2.55) * TW, v0 = -2.32 * ZH, v1 = -1.42 * ZH, w = u1 - u0, h = v1 - v0;
      ctx.fillStyle = '#94a3b8'; ctx.fillRect(u0 - 2.5, v0 - 2.5, w + 5, h + 5); ctx.fillStyle = '#fdfefe'; ctx.fillRect(u0, v0, w, h); ctx.fillStyle = '#cbd5e1'; ctx.fillRect(u0 + 6, v1 + 2.5, w - 12, 3);
      const d = days[dayStr(now())], min = d ? Math.floor((d.sec + .05) / 60) : 0, pr = clamp(min / S.goalMin, 0, 1);
      ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic'; ctx.fillStyle = '#1e3a8a'; ctx.font = `800 9.5px ${FONT}`; ctx.fillText('きょうの目標', u0 + 7, v0 + 13);
      ctx.fillStyle = '#e11d48'; ctx.font = `900 15px ${FONT}`; ctx.fillText(S.goalMin + '分', u0 + 7, v0 + 30);
      ctx.fillStyle = '#475569'; ctx.font = `700 8px ${FONT}`; ctx.fillText('いま ' + min + '分', u0 + 58, v0 + 29);
      ctx.strokeStyle = '#1e3a8a'; ctx.lineWidth = 1; ctx.strokeRect(u0 + 7, v0 + 34, w - 14, 5.5); ctx.fillStyle = pr >= 1 ? '#059669' : '#4f46e5'; ctx.fillRect(u0 + 7, v0 + 34, (w - 14) * pr, 5.5);
      ell(u1 - 9, v0 + 8, 2.6, 2.6, '#ef4444'); ell(u1 - 17, v0 + 8, 2.6, 2.6, '#3b82f6');
      // はり紙
      const p0 = (RY - 1.36) * TW, p1 = (RY - .5) * TW, q0 = -2.4 * ZH, q1 = -1.74 * ZH; ctx.fillStyle = '#fffaf0'; ctx.fillRect(p0, q0, p1 - p0, q1 - q0); ctx.strokeStyle = 'rgba(0,0,0,.18)'; ctx.lineWidth = .7; ctx.strokeRect(p0, q0, p1 - p0, q1 - q0);
      ctx.fillStyle = '#818cf8'; ctx.beginPath(); ctx.moveTo(p0 + 5, q1 - 5); ctx.lineTo(p0 + 18, q0 + 14); ctx.lineTo(p0 + 26, q1 - 12); ctx.lineTo(p0 + 31, q0 + 19); ctx.lineTo(p1 - 4, q1 - 5); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = '#475569'; ctx.lineWidth = .8; ctx.beginPath(); ctx.moveTo(p0 + 18, q0 + 14); ctx.lineTo(p0 + 18, q0 + 6); ctx.stroke(); ctx.fillStyle = '#ef4444'; ctx.beginPath(); ctx.moveTo(p0 + 18, q0 + 6); ctx.lineTo(p0 + 25, q0 + 8); ctx.lineTo(p0 + 18, q0 + 10.5); ctx.fill();
      ell((p0 + p1) / 2, q0 + 1, 2, 2, '#f59e0b');
    });
  }
  let doorOpen = 0;
  function drawDoor(outs) {
    const a = P(DX0, 0, 0), b = P(DX1, 0, 0), c = P(DX1, 0, DH), d = P(DX0, 0, DH);
    ctx.save(); ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.lineTo(c[0], c[1]); ctx.lineTo(d[0], d[1]); ctx.closePath(); ctx.clip();
    const g = ctx.createLinearGradient(0, d[1], 0, b[1]); g.addColorStop(0, '#f7efdd'); g.addColorStop(1, '#e9dcc3'); ctx.fillStyle = g; ctx.fillRect(a[0] - 4, d[1] - 20, b[0] - a[0] + 8, b[1] - d[1] + 40);
    poly([P(DX0, 0), P(DX1, 0), P(DX1, -1.1), P(DX0, -1.1)], '#c9b99c'); seg([P(DX0, -1.1, 0), P(DX1, -1.1, 0)], 2.5, '#b7a585');
    for (const p of outs) drawPerson(p);
    const th = doorOpen * 1.36, tx = DX1 - (DX1 - DX0) * Math.cos(th), ty = -(DX1 - DX0) * Math.sin(th), Lf = (u, z) => P(lerp(DX1, tx, u), lerp(0, ty, u), z);
    poly([Lf(0, 0), Lf(1, 0), Lf(1, DH - .03), Lf(0, DH - .03)], doorOpen > .5 ? '#a9794a' : '#b98755', '#7a5633', 1);
    poly([Lf(.2, 1.08), Lf(.8, 1.08), Lf(.8, 1.66), Lf(.2, 1.66)], 'rgba(214,236,250,.9)', '#7a5633', .8);
    const hd = Lf(.86, .95); ell(hd[0], hd[1], 2.2, 2.2, '#e5e7eb', '#6b7280', .6);
    ctx.restore();
    seg([a, d, c, b], 3.2, '#8a6642');
  }
  function drawShelf() {
    box(.03, .32, 0, .36, 1.2, 1.5, '#b88452');
    planeX(.392, () => {
      const u0 = (RY - 1.5) * TW, w = 1.16 * TW, R = rng(5), cs = ['#dc2626', '#dc2626', '#b91c1c', '#2563eb', '#f59e0b', '#16a34a', '#7c3aed', '#f8fafc', '#dc2626'];
      for (let k = 0; k < 4; k++) { const vb = -(.08 + k * .36) * ZH, hh = .3 * ZH; ctx.fillStyle = '#6b4a2b'; ctx.fillRect(u0, vb - hh, w, hh); let x = u0 + 1.5; while (x < u0 + w - 5) { const bw = 3 + R() * 3.2, bh = hh * (.62 + R() * .32); ctx.fillStyle = cs[Math.floor(R() * cs.length)]; ctx.fillRect(x, vb - bh, bw, bh); x += bw + .6; if (R() < .12) x += 4; } }
    });
  }

  // ---------- 全体をえがく ----------
  const parts = [], conf = [];
  let stampT = 0, stampN = 0, hits = [];
  const cam = { s: 1, x: W / 2, y: HH / 2 };
  function resize() { const r = cv.getBoundingClientRect(); if (!r.width) return; const dpr = Math.min(2, window.devicePixelRatio || 1), w = Math.round(r.width * dpr), h = Math.round(r.width * HH / W * dpr); if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; } sc = w / W; cssK = r.width / W; }
  function scene() {
    const L = [];
    for (const s of SEATS) {
      const pc = s.m(s.c, s.o + .07), dc = s.m(s.c, s.o + .4), co = chairOut[s.id], cx = s.pos[0] + s.f[0] * .22 * (1 - co), cy = s.pos[1] + s.f[1] * .22 * (1 - co);
      L.push([pc[0] + pc[1], () => drawPanel(s)], [dc[0] + dc[1], () => drawDesk(s)], [cx + cy - .03, () => drawChair(s, cx, cy, 0)], [cx + cy + .17, () => drawChair(s, cx, cy, 1)]);
      const p = occ(s); if (p && !p.bagOn) { const bx = s.pos[0] - s.f[1] * .38 - s.f[0] * .02, by = s.pos[1] + s.f[0] * .38 - s.f[1] * .02; L.push([bx + by, () => drawBag(bx, by, p.look.bagc)]); }
    }
    for (const d of DIVS) L.push([d.k, () => drawDiv(d)]);
    for (const p of persons) if (p.y >= .02) L.push([p.x + p.y + p.id * 1e-4, () => drawPerson(p)]);
    L.push([6.01, drawServer], [6.7, drawPlant]);
    L.sort((a, b) => a[0] - b[0]); for (const it of L) it[1]();
  }
  function drawLight() {
    const nf = 1 - SK.dl, dim = clamp(nf * .17 + MOOD[S.mood].dim * (.4 + .6 * nf), 0, .45);
    if (dim > .01) { ctx.globalCompositeOperation = 'multiply'; const k = dim * 2; ctx.fillStyle = `rgb(${Math.round(lerp(255, 168, k))},${Math.round(lerp(255, 160, k))},${Math.round(lerp(255, 200, k))})`; ctx.fillRect(-W, -HH, W * 3, HH * 3); }
    ctx.globalCompositeOperation = 'lighter';
    for (const s of SEATS) { if (!occ(s)) continue; const c = P(s.pos[0] + s.f[0] * .58, s.pos[1] + s.f[1] * .58, .7), g = ctx.createRadialGradient(c[0], c[1], 2, c[0], c[1], 46), a = .08 + dim * .95; g.addColorStop(0, `rgba(255,220,150,${a})`); g.addColorStop(1, 'rgba(255,220,150,0)'); ctx.fillStyle = g; ctx.fillRect(c[0] - 46, c[1] - 46, 92, 92); }
    ctx.globalCompositeOperation = 'source-over';
  }
  function bubble(x, y, txt, uk, a) {
    ctx.font = `800 ${11 * uk}px ${FONT}`; const tw = ctx.measureText(txt).width, w = tw + 12 * uk, h = 18 * uk; x = clamp(x, w / 2 + 3, W - w / 2 - 3); y = Math.max(h + 8, y);
    ctx.globalAlpha = a; rr(x - w / 2, y - h - 6 * uk, w, h, 7 * uk); ctx.fillStyle = '#fff'; ctx.fill(); ctx.strokeStyle = '#475569'; ctx.lineWidth = 1 * uk; ctx.stroke();
    ctx.beginPath(); ctx.moveTo(x - 4 * uk, y - 6.5 * uk); ctx.lineTo(x, y - 1); ctx.lineTo(x + 4 * uk, y - 6.5 * uk); ctx.fillStyle = '#fff'; ctx.fill(); ctx.stroke(); ctx.fillRect(x - 4 * uk, y - 8 * uk, 8 * uk, 2.2 * uk);
    ctx.fillStyle = '#1e293b'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(txt, x, y - 6 * uk - h / 2 + .5); ctx.globalAlpha = 1;
  }
  function drawOver() {
    const uk = clamp(1 / (cssK * cam.s), 1, 1.9);
    for (const p of parts) { ctx.globalAlpha = clamp(1 - p.t / p.life, 0, 1); ell(p.x, p.y, p.r, p.r, p.col); } ctx.globalAlpha = 1;
    if (me.in && me.y >= .02) { const b = Math.sin(T * 4) * 2, x = me.hs[0], y = me.hs[1] - 9 * uk + b; ctx.beginPath(); ctx.moveTo(x - 6 * uk, y - 8 * uk); ctx.lineTo(x + 6 * uk, y - 8 * uk); ctx.lineTo(x, y); ctx.closePath(); ctx.fillStyle = '#4f46e5'; ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 1.4; ctx.stroke(); }
    for (const p of persons) { if (!p.say) continue; const u = (T - p.say.t) / p.say.d; if (u >= 1) { p.say = null; continue; } if (p.y < .02) continue; bubble(p.hs[0], p.hs[1] - (p.me ? 20 * uk : 3), p.say.txt, uk, u < .1 ? u / .1 : u > .85 ? (1 - u) / .15 : 1); }
  }
  function drawFixed() {       // カメラに関係なく、画面に固定でえがくもの
    ctx.setTransform(sc, 0, 0, sc, 0, 0);
    for (const c of conf) { ctx.save(); ctx.translate(c.x, c.y); ctx.rotate(c.r); ctx.fillStyle = c.col; ctx.fillRect(-c.w / 2, -c.h / 2, c.w, c.h); ctx.restore(); }
    if (stampT > 0) {
      const u = 1 - stampT / 3.6, a = u < .06 ? u / .06 : u > .82 ? (1 - u) / .18 : 1, s = (u < .1 ? lerp(2.4, 1, ease(u / .1)) : 1) * clamp(1 / cssK, 1, 1.5);
      ctx.save(); ctx.translate(W * .8, HH * .72); ctx.rotate(-.17); ctx.scale(s * .8, s * .8); ctx.globalAlpha = a * .95;
      ell(0, 0, 60, 60, 'rgba(255,245,247,.92)', '#e11d48', 5); ell(0, 0, 51, 51, null, '#e11d48', 1.4);
      ctx.fillStyle = '#e11d48'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.font = `900 21px ${FONT}`; ctx.fillText('よく', 0, -22); ctx.font = `900 18px ${FONT}`; ctx.fillText('できました', 0, 0); ctx.font = `800 11.5px ${FONT}`; ctx.fillText(stampN + 'セットめ', 0, 23);
      ctx.restore(); ctx.globalAlpha = 1;
    }
  }
  function draw() {
    resize(); sky();
    const M = MOOD[S.mood], zs = S.zoom ? 1.75 : 1, fo = me.in ? P(me.x, Math.max(0, me.y), .5) : P(5.4, 1.2, .5), tx = S.zoom ? clamp(fo[0], W / 2 / zs, W - W / 2 / zs) : W / 2, ty = S.zoom ? clamp(fo[1], HH / 2 / zs, HH - HH / 2 / zs) : HH / 2;
    cam.s += (zs - cam.s) * .14; cam.x += (tx - cam.x) * .14; cam.y += (ty - cam.y) * .14; if (Math.abs(cam.s - zs) < .002) cam.s = zs;
    ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createLinearGradient(0, 0, 0, cv.height); g.addColorStop(0, M.bg[0]); g.addColorStop(1, M.bg[1]); ctx.fillStyle = g; ctx.fillRect(0, 0, cv.width, cv.height);
    const k = sc * cam.s; ctx.setTransform(k, 0, 0, k, cv.width / 2 - cam.x * k, cv.height / 2 - cam.y * k);
    drawFloor(); drawWalls(); drawDoor(persons.filter(p => p.y < .02)); drawShelf();
    // 席の目じるし
    const pulse = .5 + .5 * Math.sin(T * 3);
    hits = [];
    for (const s of SEATS) {
      const c = P(s.pos[0] + s.f[0] * .2, s.pos[1] + s.f[1] * .2, .55); hits.push([s.id, c[0], c[1]]);
      if (!s.who && !me.seat && !(me.q.length)) { const e = P(lerp(s.pos[0], s.stand[0], .8), lerp(s.pos[1], s.stand[1], .8), 0); ctx.setLineDash([4, 3]); ell(e[0], e[1], 13 + pulse * 2, 6.5 + pulse, `rgba(79,70,229,${.12 + .1 * pulse})`, `rgba(79,70,229,${.55 + .4 * pulse})`, 1.5); ctx.setLineDash([]); }
      if (s.who === me) { const e = P(s.pos[0], s.pos[1], 0); ell(e[0], e[1], 21, 10.5, `rgba(99,102,241,${.16 + .08 * pulse})`, `rgba(79,70,229,.75)`, 1.6); }
    }
    scene(); drawLight(); drawOver(); drawFixed();
  }

  // ---------- タイマー ----------
  const tm = { mode: 'idle', run: false, endAt: 0, left: S.focusMin * 60, credAt: 0, lastTick: now() };
  let celebLater = false, soonSaid = false, cheerT = 30, ac = null;
  const leftSec = () => tm.run ? Math.max(0, (tm.endAt - now()) / 1000) : tm.left;
  function credit(sec, at) { if (!(sec > 0)) return; const d = dayOf(at); d.sec = Math.round((d.sec + Math.min(sec, 3600)) * 1000) / 1000; }
  function chime(kind) {
    if (!S.sound) return;
    try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); const t0 = ac.currentTime + .02, ns = kind === 'done' ? [523.25, 659.25, 783.99] : [783.99, 587.33];
      ns.forEach((f, i) => { const o = ac.createOscillator(), g = ac.createGain(); o.type = 'sine'; o.frequency.value = f; g.gain.setValueAtTime(.0001, t0 + i * .17); g.gain.linearRampToValueAtTime(.16, t0 + i * .17 + .02); g.gain.exponentialRampToValueAtTime(.0008, t0 + i * .17 + .55); o.connect(g); g.connect(ac.destination); o.start(t0 + i * .17); o.stop(t0 + i * .17 + .6); }); } catch (e) { }
  }
  function near(max) { const s = me.seat; if (!s || me.state !== 'sit') return []; return mates().filter(p => p.state === 'sit' && !p.leaving && !p.q.length && p.seat && p.act !== 'pack' && p.act !== 'unpack').map(p => [Math.hypot(p.seat.pos[0] - s.pos[0], p.seat.pos[1] - s.pos[1]), p]).filter(a => a[0] < max).sort((a, b) => a[0] - b[0]).map(a => a[1]); }
  function cheer(txts, act, n) { let ns = near(2.2); if (!ns.length) ns = near(3.4); ns = ns.slice(0, n || 1); ns.forEach((p, i) => { p.lookAt = [me.x, me.y]; setAct(p, act || pick(['nod', 'guts', 'guts']), 1.9); if (txts && !i) say(p, pick(txts)); }); return ns.length; }
  function celebrate() {
    stampT = 3.6; const cols = ['#f43f5e', '#f59e0b', '#22c55e', '#3b82f6', '#a855f7', '#fde047'];
    for (let i = 0; i < 80; i++) conf.push({ x: rnd() * W, y: -20 - rnd() * 200, vx: (rnd() - .5) * 40, vy: 90 + rnd() * 120, r: rnd() * 6, vr: (rnd() - .5) * 8, w: 5 + rnd() * 5, h: 8 + rnd() * 6, col: cols[i % 6], life: 4 + rnd() * 1.5 });
    if (me.state === 'sit' && !me.q.length) setAct(me, 'guts', 2.2);
    cheer(['おつかれ！', 'ナイス！', 'やったね'], 'guts', 2);
  }
  function onSetDone(at, live) {
    const d = dayOf(at); d.sets++; stampN = d.sets; newStamp = true;
    if (live) { celebrate(); chime('done'); flash(`🎉 ${S.focusMin}分おつかれさま！`, 4200); } else celebLater = true;
  }
  function onFocusStart(live) { soonSaid = false; cheerT = 18 + rnd() * 20; if (!me.seat && !me.q.length) { const fs = freeSeats(); if (fs.length) meGo(pick(fs), true); } meRefresh(); if (live) for (const p of mates()) p.restT = Math.min(p.restT, 3); }
  function onBreakStart(live) {
    if (!live) return;
    if (me.state === 'sit' && !me.q.length) setTimeoutSim(2.4, () => { if (tm.mode === 'break' && tm.run && me.state === 'sit' && !me.q.length) { me.q.push({ t: 'stand' }, { t: 'wait', d: 6, pose: 'stretchs', face: me.seat.f }, { t: 'sit', seat: me.seat }); } });
    const c = shuffle(mates().filter(p => p.state === 'sit' && !p.leaving && !p.q.length)), n = Math.round(c.length * (.35 + rnd() * .2));
    c.slice(0, n).forEach((p, i) => setTimeoutSim(1 + rnd() * 9, () => { takeBreak(p, i % 3 === 0 ? 2 : i % 3 === 1 ? 1 : 0); p.restT = Math.max(p.restT, Math.min(240, S.breakMin * 60 * (.5 + rnd() * .4))); }));
  }
  const timers = [];
  function setTimeoutSim(sec, f) { timers.push({ at: simT + sec, f }); }
  function meRefresh() { if (me.state === 'sit' && !me.q.length && me.act !== 'unpack') nextAct(me); }
  function tickTimer() {
    const t = now(), gap = t - tm.lastTick; tm.lastTick = t; if (!tm.run) return;
    let g = 0, changed = false;
    while (tm.run && g++ < 400) {
      const upto = Math.min(t, tm.endAt);
      if (tm.mode === 'focus') credit((upto - tm.credAt) / 1000, upto);
      tm.credAt = upto; if (t < tm.endAt) break;
      const live = t - tm.endAt < 4000; changed = true;
      if (tm.mode === 'focus') { onSetDone(tm.endAt, live && !document.hidden); tm.mode = 'break'; tm.endAt += S.breakMin * 60000; onBreakStart(live); }
      else if (S.auto && gap < 3 * 3600000) { tm.mode = 'focus'; tm.endAt += S.focusMin * 60000; onFocusStart(live); if (live) { chime('go'); flash('休けいおわり。次の集中タイム、スタート！', 3200); } }
      else { tm.mode = 'idle'; tm.run = false; tm.left = S.focusMin * 60; if (live) { chime('go'); flash('休けいおわり。もう1セットやるときは「スタート」をおしてください', 4200); } }
    }
    if (changed) { meRefresh(); save(); uiStats(); } else if (tm.mode === 'focus' && t - lastSave > 15000) save();
  }
  function timer(cmd) {
    const t = now();
    if (cmd === 'start') { if (tm.run) return; if (tm.mode === 'idle') { tm.mode = 'focus'; tm.left = S.focusMin * 60; } tm.run = true; tm.endAt = t + tm.left * 1000; tm.credAt = t; tm.lastTick = t; if (tm.mode === 'focus') onFocusStart(true); flash(tm.mode === 'focus' ? '集中タイム、スタート！' : '休けい中です'); if (S.sound) chime('go'); }
    else if (cmd === 'pause') { if (!tm.run) return; tickTimer(); if (!tm.run) return; tm.left = Math.max(0, (tm.endAt - t) / 1000); tm.run = false; flash('一時停止しました'); meRefresh(); }
    else if (cmd === 'reset') { tickTimer(); tm.mode = 'idle'; tm.run = false; tm.left = S.focusMin * 60; meRefresh(); }
    save(); uiTimer(true); uiStats();
  }
  function restoreTimer(o) {
    if (!o || (o.mode !== 'focus' && o.mode !== 'break')) return; const t = now();
    tm.mode = o.mode; tm.left = clamp(+o.left || 0, 0, 3600); tm.run = !!o.run; tm.endAt = +o.endAt || 0; tm.credAt = clamp(+o.credAt || t, tm.endAt - 3600000, Math.min(t, tm.endAt)); tm.lastTick = t;
    if (!tm.run) return;
    if (!isFinite(tm.endAt) || tm.endAt <= 0 || tm.endAt - t > 3600000) { tm.mode = 'idle'; tm.run = false; tm.left = S.focusMin * 60; return; }
    if (t < tm.endAt) { if (tm.mode === 'focus') { credit((t - tm.credAt) / 1000, t); } tm.credAt = t; restoreMsg = tm.mode === 'focus' ? '集中タイムのつづきから始めます' : '休けいのつづきです'; return; }
    if (tm.mode === 'focus') {
      credit((tm.endAt - tm.credAt) / 1000, tm.endAt); const d = dayOf(tm.endAt); d.sets++; const bEnd = tm.endAt + S.breakMin * 60000;
      if (t < bEnd) { tm.mode = 'break'; tm.endAt = bEnd; tm.credAt = t; restoreMsg = '集中タイムは最後まで数えました。いまは休けい中です'; return; }
      restoreMsg = '前の集中タイムは、最後まで数えました';
    }
    tm.mode = 'idle'; tm.run = false; tm.left = S.focusMin * 60;
  }
  const mmss = s => { s = Math.max(0, Math.ceil(s - 1e-6)); return String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0'); };
  const TITLE0 = document.title;
  let lastTU = '';
  function uiTimer(force) {
    const l = leftSec(), t = mmss(l), key = t + tm.mode + tm.run; if (!force && key === lastTU) return; lastTU = key;
    const lab = tm.mode === 'focus' ? (tm.run ? '集中タイム' : '集中タイム（一時停止中）') : tm.mode === 'break' ? (tm.run ? '休けい' : '休けい（一時停止中）') : 'じゅんび中';
    $('tmT').textContent = t; $('mjBarT').textContent = t; $('tmM').textContent = lab; $('tmM').className = tm.mode === 'focus' ? 'f' : tm.mode === 'break' ? 'b' : ''; $('mjBarL').textContent = tm.mode === 'idle' ? '⏱ タイマー' : (tm.mode === 'focus' ? '✏️ ' : '☕ ') + lab;
    const tot = (tm.mode === 'break' ? S.breakMin : S.focusMin) * 60; $('mjBarF').style.width = (tm.mode === 'idle' ? 0 : clamp(1 - l / tot, 0, 1) * 100).toFixed(1) + '%'; $('mjBar').classList.toggle('brk', tm.mode === 'break');
    $('tmGo').textContent = tm.mode === 'idle' ? '▶ スタート' : tm.run ? '▶ 動いています' : '▶ つづける'; $('tmGo').disabled = tm.run; $('tmGo').style.opacity = tm.run ? .55 : 1;
    document.title = tm.mode === 'idle' ? TITLE0 : (tm.mode === 'focus' ? '✏️ ' : '☕ ') + t + '｜みんなの自習室';
  }

  // ---------- きろくの表示 ----------
  const fmtMin = m => m >= 60 ? Math.floor(m / 60) + '時間' + (m % 60) + '分' : m + '分';
  let lastSU = '';
  function uiStats(force) {
    const t = now(), d = days[dayStr(t)] || { sec: 0, sets: 0, met: [] }, min = Math.floor((d.sec + .05) / 60), st = streak(), key = [dayStr(t), min, d.sets, st, S.goalMin].join('|'); if (!force && key === lastSU) return; lastSU = key;
    $('rToday').innerHTML = min >= 60 ? `${Math.floor(min / 60)}<small>時間</small>${min % 60}<small>分</small>` : `${min}<small>分</small>`; $('rSets').innerHTML = `${d.sets}<small>セット</small>`; $('rStreak').innerHTML = `${st}<small>日</small>`;
    const pr = clamp(min / S.goalMin, 0, 1); $('mjGoalF').style.width = (pr * 100).toFixed(1) + '%'; $('mjGoal').classList.toggle('full', pr >= 1);
    $('mjGoalL').textContent = pr >= 1 ? '今日の目標をたっせいしました' : `今日の目標まで あと${fmtMin(S.goalMin - min)}`; $('mjGoalR').textContent = Math.round(pr * 100) + '%';
    const n = Math.min(d.sets, 24); $('mjStamps').innerHTML = n ? Array.from({ length: n }, (_, i) => `<span class="mj-stamp${newStamp && i === n - 1 ? ' new' : ''}"><b>${i + 1}</b><small>セット</small></span>`).join('') + (d.sets > 24 ? `<span class="mj-hint" style="margin:0">ほか${d.sets - 24}こ</span>` : '') : '<span class="mj-hint" style="margin:0">まだスタンプはありません。1セット終えると、ここにスタンプがつきます。</span>'; newStamp = false;
    const wd = ['日', '月', '火', '水', '木', '金', '土']; let h = '';
    for (let i = 6; i >= 0; i--) { const ms = t - i * 86400000, dd = new Date(ms), v = days[dayStr(ms)], on = studied(v); h += `<div class="${on ? 'on' : ''}${i === 0 ? ' td' : ''}"><i>${on ? '💮' : ''}</i>${dd.getMonth() + 1}/${dd.getDate()}（${wd[dd.getDay()]}）</div>`; }
    $('mjWeek').innerHTML = h;
  }
  let lastTop = '';
  function uiTop() {
    const n = mates().filter(p => p.seat && !p.leaving).length + (me.state === 'sit' && tm.mode === 'focus' && tm.run ? 1 : 0), h = hourF(), hh = Math.floor(h), mm = Math.floor((h % 1) * 60);
    const ns = near(1.3).map(p => SUBJ[p.look.subj][0]);
    const note = !me.seat ? '仲間は、画面の中のキャラクターです（実際の人ではありません）。空いている席をタップして、座ってみましょう。' : me.state !== 'sit' ? '席に向かっています。' : ns.length ? `となりの仲間は「${ns.slice(0, 2).join('」と「')}」を勉強中です（画面の中のキャラクターです）。` : 'となりの席は、いま空いています。だれかが来るかもしれません。';
    const key = n + '|' + hh + ':' + mm + '|' + note; if (key === lastTop) return; lastTop = key;
    $('mjNow').innerHTML = `いま<b>${n}</b>人が勉強中`; $('mjClk').textContent = '🕒 ' + String(hh).padStart(2, '0') + ':' + String(mm).padStart(2, '0') + '・' + MOOD[S.mood].n; $('mjNote').textContent = note;
  }

  // ---------- 自分の席 ----------
  let lastMeSeat = -1;
  function onMeSit() { if (me.seat.id === lastMeSeat) return; lastMeSeat = S.seat = me.seat.id; save(); if (S.mood > 0 && rnd() < .7) setTimeoutSim(1.2, () => cheer(['よろしく', 'いっしょにがんばろ'], 'nod', 1)); else setTimeoutSim(1.2, () => cheer(null, 'nod', 1)); }
  function meGo(s, quiet) {
    if (s.who && s.who !== me) return;
    const q0 = me.q[0];
    if (q0 && (q0.t === 'sit' || q0.t === 'stand')) { flash('いま動いているところです。少し待ってから、もう一度タップしてください'); return; }
    if (me.seat === s && me.state === 'sit') { if (!me.q.length) setAct(me, 'guts', 1.6); flash('ここがあなたの席です'); return; }
    const pend = me.q.find(x => x.t === 'sit');
    if (!me.in) { me.in = true; me.x = DOOR_OUT[0]; me.y = DOOR_OUT[1]; me.fx = 0; me.fy = 1; me.sit = 0; me.state = 'walk'; me.bagOn = true; me.unpack = me.unpackT = 0; me.q = []; persons.push(me); }
    else if (me.state === 'sit') { me.q = [{ t: 'stand', bag: true, rel: true }]; me.unpackT = 0; }
    else { if (pend && pend.seat.who === me) pend.seat.who = null; if (me.seat && me.seat.who === me) me.seat.who = null; me.seat = null; me.q = []; me.moving = false; me.bagOn = true; me.unpackT = 0; me.unpack = 0; }
    s.who = me; me.q.push({ t: 'go', to: s.stand }, { t: 'sit', seat: s });
    if (!quiet) flash('席に向かいます');
  }
  function tapAt(x, y) {
    let best = null; for (const h of hits) { const d = Math.hypot(h[1] - x, h[2] - y); if (d < 44 && (!best || d < best[0])) best = [d, SEATS[h[0]]]; }
    if (!best) return; const s = best[1];
    if (!s.who || s.who === me) { meGo(s); return; }
    const p = s.who;
    if (p.seat === s && p.state === 'sit') { const m = Math.max(1, Math.round((simT - p.since) / 60)); flash(`この仲間は「${SUBJ[p.look.subj][0]}」を勉強中（${m}分め）。画面の中のキャラクターです`, 3200); if (!p.q.length && !p.leaving && p.act !== 'pack' && p.act !== 'unpack') { p.lookAt = [me.in ? me.x : 6, me.in ? me.y : 6]; setAct(p, 'nod', 1.4); } }
    else flash('この席は、ほかの仲間が使っています');
  }
  cv.addEventListener('click', e => { const r = cv.getBoundingClientRect(); if (!r.width) return; const px = (e.clientX - r.left) / r.width * cv.width, py = (e.clientY - r.top) / r.height * cv.height, k = sc * cam.s; tapAt((px - cv.width / 2) / k + cam.x, (py - cv.height / 2) / k + cam.y); });

  // ---------- 全体を進める ----------
  function update(dt) {
    T += dt; simT += dt;
    for (let i = timers.length - 1; i >= 0; i--) if (simT >= timers[i].at) { const f = timers[i].f; timers.splice(i, 1); f(); }
    popTick(dt);
    for (const p of persons) updPerson(p, dt);
    if (persons.some(p => p.dead)) { persons = persons.filter(p => !p.dead); }
    let want = 0; for (const p of persons) if (Math.abs(p.x - 5.98) < .5 && p.y < 1.05 && p.y > -.74) want = 1;
    doorOpen += (want - doorOpen) * Math.min(1, dt * 7);
    SEATS.forEach((s, i) => { chairOut[i] += ((occ(s) ? 1 : 0) - chairOut[i]) * Math.min(1, dt * 8); });
    // となりの人の合図・いっしょに勉強した人数
    if (tm.run && tm.mode === 'focus' && me.state === 'sit') {
      const d = dayOf(now()); for (const p of mates()) if (p.state === 'sit' && d.met.indexOf(p.look.idx) < 0 && d.met.length < 60) d.met.push(p.look.idx);
      cheerT -= dt;
      const l = leftSec();
      if (!soonSaid && l < 300 && l > 20 && S.focusMin >= 10) { soonSaid = true; if (cheer(['あと少し！', 'あと5分'], 'guts', 1)) cheerT = 30; }
      else if (cheerT <= 0) { cheer(S.mood === 0 && rnd() < .6 ? null : ['ファイト', 'その調子', 'いい感じ', 'いっしょにがんばろ'], null, 1); cheerT = [70, 45, 28][S.mood] * (.8 + rnd() * .9); }
    }
    for (let i = parts.length - 1; i >= 0; i--) { const p = parts[i]; p.t += dt; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 90 * dt; if (p.t >= p.life) parts.splice(i, 1); }
    for (let i = conf.length - 1; i >= 0; i--) { const c = conf[i]; c.x += (c.vx + Math.sin(T * 3 + i) * 20) * dt; c.y += c.vy * dt; c.r += c.vr * dt; c.life -= dt; if (c.life <= 0 || c.y > HH + 20) conf.splice(i, 1); }
    if (stampT > 0) stampT -= dt;
  }
  let simLast = now();
  function advance() {
    const t = now(); const dt = (t - simLast) / 1000; simLast = t; if (!(dt > 0)) return;
    if (dt > 3 * 3600) { simT += dt; T += dt % 60; timers.length = 0; if (me.in && me.state !== 'sit') { const pd = me.q.find(x => x.t === 'sit'), ms = me.seat || (pd && pd.seat); if (ms) seatDirect(me, ms); else { me.in = false; me.q = []; } } resetPop(); return; }
    const h = dt > 2 ? .2 : 1 / 30; let n = Math.ceil(dt / h); const d = dt / n; while (n-- > 0) update(d);
  }
  let uiAt = 0;
  function frame(force) { advance(); tickTimer(); draw(); const t = performance.now(); if (force || t - uiAt > 240) { uiAt = t; uiTimer(force); uiStats(force); uiTop(); } }
  let fPrev = 0;
  function loop(ts) { requestAnimationFrame(loop); if (ts - fPrev < 15) return; fPrev = ts; frame(false); }
  setInterval(() => { tickTimer(); uiTimer(); }, 1000);
  document.addEventListener('visibilitychange', () => { if (document.hidden) { save(); return; } tickTimer(); if (celebLater) { celebLater = false; celebrate(); flash('🎉 おつかれさま！ スタンプがふえています', 4000); } uiStats(true); });
  window.addEventListener('pagehide', () => { tickTimer(); save(); });

  // ---------- 画面の部品 ----------
  let msgT = 0;
  function flash(s, ms) { const el = $('mjMsg'); el.textContent = s; el.classList.add('show'); clearTimeout(msgT); msgT = setTimeout(() => el.classList.remove('show'), ms || 2400); }
  function segUI(id, arr, key, cb) { const el = $(id); el.innerHTML = arr.map((n, i) => `<button type="button" data-v="${i}">${n}</button>`).join(''); el.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; S[key] = +b.dataset.v; if (cb) cb(); syncUI(); save(); }); }
  function swUI(id, arr, key, names, cb) { const el = $(id); el.innerHTML = arr.map((c, i) => `<button type="button" data-v="${i}" style="background:${c}" aria-label="${names[i]}" title="${names[i]}"></button>`).join(''); el.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; S[key] = +b.dataset.v; if (cb) cb(); syncUI(); save(); }); }
  function syncUI() {
    const on = (id, v) => document.querySelectorAll('#' + id + ' button').forEach(b => b.classList.toggle('on', +b.dataset.v === v));
    on('mjHair', S.hair); on('mjHc', S.hc); on('mjTopc', S.top); on('mjCrowd', S.crowd); on('mjMood', S.mood);
    $('kFocus').value = S.focusMin; $('kBreak').value = S.breakMin; $('kGoal').value = S.goalMin; $('vFocus').textContent = S.focusMin + '分'; $('vBreak').textContent = S.breakMin + '分'; $('vGoal').textContent = fmtMin(S.goalMin);
    $('mjAuto').checked = !!S.auto; $('mjSound').textContent = S.sound ? '🔔 合図の音：オン' : '🔕 合図の音：オフ'; $('mjSound').classList.toggle('on', !!S.sound);
    $('mjZoom').textContent = S.zoom ? '🏫 部屋ぜんたい' : '🔍 自分の席を大きく';
    meLook();
  }
  segUI('mjHair', HAIRN, 'hair'); swUI('mjHc', HAIRC, 'hc', ['黒', 'こげ茶', '茶色', 'こん', '明るい茶色', 'グレー']); swUI('mjTopc', METOP, 'top', ['青むらさき', '赤', '緑', '黄色', '水色', '白']);
  segUI('mjCrowd', ['少なめ', 'ふつう', '多め'], 'crowd', () => { nextArr = Math.min(nextArr, 3); nextCut = Math.min(nextCut, 3); });
  segUI('mjMood', MOOD.map(m => m.n), 'mood', () => { nextStaff = Math.min(nextStaff, [240, 120, 25][S.mood]); nextSolo = Math.min(nextSolo, 15); });
  $('kFocus').addEventListener('input', e => { S.focusMin = +e.target.value; if (tm.mode === 'idle') tm.left = S.focusMin * 60; else flash('集中する時間は、次のセットから変わります'); syncUI(); save(); uiTimer(true); });
  $('kBreak').addEventListener('input', e => { S.breakMin = +e.target.value; if (tm.mode !== 'idle') flash('休けいの時間は、次の休けいから変わります'); syncUI(); save(); uiTimer(true); });
  $('kGoal').addEventListener('input', e => { S.goalMin = +e.target.value; syncUI(); save(); uiStats(true); });
  $('mjAuto').addEventListener('change', e => { S.auto = e.target.checked ? 1 : 0; save(); });
  $('mjSound').addEventListener('click', () => { S.sound = S.sound ? 0 : 1; syncUI(); save(); if (S.sound) { chime('done'); flash('合図の音をオンにしました'); } else flash('合図の音をオフにしました'); });
  $('mjZoom').addEventListener('click', () => { S.zoom = S.zoom ? 0 : 1; syncUI(); save(); });
  $('tmGo').addEventListener('click', () => timer('start')); $('tmPause').addEventListener('click', () => timer('pause')); $('tmReset').addEventListener('click', () => timer('reset'));

  // ---------- シェア ----------
  function shareText() {
    const d = days[dayStr(now())] || { sec: 0, sets: 0, met: [] }, min = Math.floor((d.sec + .05) / 60), st = streak();
    if (min < 1) return `みんなの自習室をのぞいています。いま${mates().length}人の仲間（画面の中のキャラクター）が勉強中📚`;
    return `みんなの自習室で、今日は${fmtMin(min)}（${d.sets}セット）、${d.met.length}人の仲間といっしょに勉強しました${st >= 2 ? `。${st}日れんぞくです` : ''}📚✏️`;
  }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flash('コピーしました'); } catch (e) { flash('コピーできませんでした'); } });

  // ---------- はじめる ----------
  meLook(); restoreTimer(store.tm);
  if (S.seat >= 0 && SEATS[S.seat]) { me.in = true; seatDirect(me, SEATS[S.seat]); persons.push(me); }
  resetPop(); syncUI(); uiTimer(true); uiStats(true); uiTop();
  if (restoreMsg) setTimeout(() => flash(restoreMsg, 3600), 400);
  if (tm.run || restoreMsg) save();
  requestAnimationFrame(loop);

  // ---------- テスト用 ----------
  window.__t = {
    sync() { advance(); tickTimer(); },
    freeze(on) { this.sync(); if (on && frz === null) frz = Date.now(); else if (!on && frz !== null) { tOff += frz - Date.now(); frz = null; } return frz !== null; },
    wipe() { noSave = true; try { localStorage.removeItem(KEY); } catch (e) { } return true; },
    step(sec) { this.sync(); tOff += Math.max(0, +sec || 0) * 1000; frame(true); return this.s; },
    set(o) {
      o = o || {}; this.sync();
      for (const k in o) {
        if (k === 'hour') { hShift += +o.hour - hourF(); resetPop(); }
        else if (k === 'seat') { const s = SEATS[o.seat]; if (s && (!s.who || s.who === me)) { if (me.seat && me.seat.who === me) me.seat.who = null; me.q = []; if (!me.in) { me.in = true; persons.push(me); } seatDirect(me, s); S.seat = s.id; } }
        else if (k in DEF) S[k] = clamp(Math.round(+o[k]), LIM[k][0], LIM[k][1]);
      }
      if (tm.mode === 'idle') tm.left = S.focusMin * 60; syncUI(); save(); frame(true); return this.s;
    },
    timer(cmd) { this.sync(); timer(cmd); return this.s; },
    tapSeat(id) { this.sync(); const h = hits.find(a => a[0] === id); if (h) tapAt(h[1], h[2]); return this.s; },
    spawn(seat) { this.sync(); const p = spawn(seat == null ? null : SEATS[seat]); return p ? p.id : null; },
    leave(id) { this.sync(); const p = persons.find(a => a.id === id) || mates().find(a => a.state === 'sit' && !a.leaving); if (p) p.leaveAt = simT; return p ? p.id : null; },
    staff() { this.sync(); spawnStaff(); return this.s; },
    cheer() { return cheer(['ファイト'], 'guts', 1); },
    get hits() { return hits.map(h => h.slice()); },
    get s() {
      const d = days[dayStr(now())] || { sec: 0, sets: 0, met: [] }, ms = mates();
      const nums = [leftSec(), simT, T, d.sec, cam.s, cam.x, cam.y, doorOpen, sc].concat(...persons.map(p => [p.x, p.y, p.sit, p.lean, p.pitch, p.yaw, p.hl[0], p.hl[1], p.hl[2], p.hr[0], p.hr[1], p.hr[2], p.unpack]));
      return { phase: tm.mode, running: tm.run, left: leftSec(), focusMin: S.focusMin, breakMin: S.breakMin, sets: d.sets, todaySec: d.sec, met: d.met.length, streak: streak(), goalMin: S.goalMin,
        inRoom: persons.filter(p => !p.staff && p.y > 0).length, mates: ms.length, target: target(), seated: persons.filter(p => p.state === 'sit').length, hour: hourF(), mood: S.mood, crowd: S.crowd, doorOpen,
        me: { in: me.in, seat: me.seat ? me.seat.id : null, state: me.in ? me.state : 'out', act: me.act, x: me.x, y: me.y },
        people: persons.map(p => ({ id: p.id, who: p.me ? 'me' : p.staff ? 'staff' : 'mate', state: p.state, act: p.state === 'sit' ? p.act : p.pose, q: p.q.map(x => x.t).join('>'), seat: p.seat ? p.seat.id : null, x: +p.x.toFixed(2), y: +p.y.toFixed(2), subj: p.look.subj >= 0 ? SUBJ[p.look.subj][0] : '', leaveIn: p.leaveAt < 1e14 ? Math.round(p.leaveAt - simT) : null })),
        freeSeats: freeSeats().map(s => s.id), canvas: [cv.width, cv.height], zoom: S.zoom, nan: nums.some(v => typeof v !== 'number' || !isFinite(v)) };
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
    <p class="mj-note" style="font-weight:400">{esc(NOTE)}</p>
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
