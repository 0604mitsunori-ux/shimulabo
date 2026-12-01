# -*- coding: utf-8 -*-
"""もしも空気の成分が変わったら？（2026-12-02・リクエスト「空気の元素の濃度が○○倍になるとどうなる?」）
   sims/kuuki-seibun/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_kuuki_seibun.py

   事実の出どころ（2026-12-02 に本文を確認）
   - 酸素18%未満＝酸素欠乏: 酸素欠乏症等防止規則 第2条
   - 酸素 16% / 12% / 8% / 6% の症状: 厚生労働省リーフレット（H14.8）の図
   - 二酸化炭素 2〜3% / 3〜4% / 4〜6% / 6〜8% / 10%超 の症状: 消防庁 通知（平成8年 消防予第193号）表1
   - 二酸化炭素 1,000ppm 以下: 建築物環境衛生管理基準（厚生労働省）
   - 二酸化炭素2倍で約3℃（可能性が高い範囲 2.5〜4℃）: IPCC AR6 WG1 SPM A.4.4（気象庁 暫定訳）
   それ以外の倍率の気温は数値を出さない（矢印の数だけ）。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "kuuki-seibun"
NAME = "もしも空気の成分が変わったら？"
CAT = "ふしぎ・現象"
TITLE = "もしも空気の成分が変わったら？｜酸素・二酸化炭素・ちっ素を◯倍にするシミュレーター｜シミュラボ"
DESC = ("空気にふくまれる酸素・二酸化炭素・ちっ素の割合を「◯倍」に変えると、ろうそくの火、人の息、気温、植物はどうなる？"
        "スライダーを動かすと、空気の粒の数・炎の大きさ・人のようす・温室効果がその場で変わるシミュレーター。酸素18%未満は酸素欠乏、二酸化炭素1,000ppmは換気の目安など、公的な基準もいっしょに確かめられます。")
OG_T = "もしも空気の成分が変わったら？ 酸素・二酸化炭素・ちっ素を◯倍にするシミュレーター"
OG_D = "酸素を2倍にすると火は？ 半分にすると人は？ 二酸化炭素を100倍にすると？ スライダーで空気の成分を変えて、小さな世界の変化を見てみよう。"
H1 = "もしも空気の成分が変わったら？<br>酸素・二酸化炭素・ちっ素を◯倍にするシミュレーター"
LEAD = ("空気にふくまれる酸素・二酸化炭素・ちっ素の割合を「◯倍」に変えて、ろうそくの火・人の息・気温・植物がどう変わるかを見てみましょう。"
        "スライダーを動かすと、空気の粒の数や炎の大きさが、その場で変わります。")
REQ = "💌 このシミュレーターは、リクエスト「空気の元素の濃度が○○倍になるとどうなる?」から作りました。"
NOTE = "これは仕組みを見るための簡単なモデルです。実際の体への影響は、濃度・時間・体調で変わります。危険なので、気体を吸って試すことは絶対にしないでください。"

FAQ = [
    ("酸素が2倍になったら、人は元気になりますか？",
     "このシミュレーターでは、酸素が多いときの体への影響はあつかっていません。はっきり言えるのは、酸素の割合が高いほど、ものが激しく燃えるということです。病院などで使う酸素は、医師の指示のもとで量を決めて使われています。"),
    ("酸素は何%より少なくなると危険ですか？",
     "日本の決まり（酸素欠乏症等防止規則）では、空気中の酸素が18%未満の状態を「酸素欠乏」としています。厚生労働省の資料では、16%で頭痛・はき気、12%でめまい・筋力の低下、8%で気を失ってたおれる、6%ですぐにたおれて息が止まる、と説明されています。低いほど危険です。"),
    ("二酸化炭素は、どのくらいから体に悪いのですか？",
     "建物の中の空気は、二酸化炭素が1,000ppm（0.1%）以下になるように換気することが基準になっています。これは「換気が足りているか」の目安です。消防庁の資料では、2%未満でははっきりした影響はみとめられず、2〜3%で息が深く速くなり、3〜4%で頭痛・めまい・はき気、6〜8%で意識がぼんやりして気を失う、10%をこえると数分で気を失う、とされています。"),
    ("「元素」と「成分」はちがうのですか？",
     "ちがいます。元素は、酸素（O）・ちっ素（N）・炭素（C）のような「原子の種類」のことです。空気の成分は、酸素の原子が2つくっついた酸素（O₂）、ちっ素の原子が2つくっついたちっ素（N₂）、炭素1つと酸素2つでできた二酸化炭素（CO₂）のような「気体の種類」です。空気は、いろいろな気体がまざった混合物です。"),
]
REL = [("takibi-honoo", "🔥", "たき火シミュレーター"),
       ("kougousei", "🍃", "光合成と呼吸のシミュレーター（気体の出入り・BTB溶液・ヨウ素液・蒸散）"),
       ("kuuki-mizu", "💉", "とじこめた空気と水のシミュレーター（注射器をおすと）")]

ARTICLE = """
<h2>空気は何でできている？</h2>
<p>かわいた空気は、<b>ちっ素が約78%・酸素が約21%・アルゴンが約0.9%・二酸化炭素が約0.04%</b>でできています。二酸化炭素の0.04%は、400ppm（100万個の粒のうち400個）と書くこともあります。</p>
<p>リクエストは「空気の<b>元素</b>の濃度」でしたが、空気にまざっているのは、酸素（O₂）・ちっ素（N₂）・二酸化炭素（CO₂）のような<b>気体の種類（成分）</b>です。元素は、酸素（O）・ちっ素（N）・炭素（C）のような「原子の種類」のことです。たとえば二酸化炭素は、炭素1つと酸素2つがくっついてできています。そこでこのシミュレーターでは、成分ごとの割合を変えられるようにしました。</p>
<p>シミュレーターの箱には、250個の粒が入っています。ふだんの空気では、ちっ素が195個、酸素が52〜53個、アルゴンが2個ほどです。二酸化炭素は2,500個に1個くらいなので、この箱にはほとんど出てきません。</p>

<h2>酸素が増えたら／減ったら（火・人）</h2>
<p><b>火</b>：ものが燃えるには酸素が必要で、酸素の割合が高いほど激しく燃えます。反対に、酸素がある割合より少なくなると、火は消えてしまいます。ろうそくの火は、酸素がおよそ16〜17%前後より少なくなると消えると言われています（ろうそくの種類やまわりの条件で変わります）。このシミュレーターでは、16%で消えることにしています。</p>
<p><b>人</b>：日本の決まり（酸素欠乏症等防止規則）では、空気中の酸素が<b>18%未満</b>の状態を「酸素欠乏」としています。厚生労働省の資料には、次のように書かれています。</p>
<ul>
<li>18%：安全の限界（続けて換気することが必要）</li>
<li>16%：頭痛、はき気</li>
<li>12%：めまい、筋力の低下</li>
<li>8%：気を失ってたおれる。7〜8分以内に命を落とす</li>
<li>6%：すぐにたおれ、息が止まり、命を落とす</li>
</ul>
<p>酸素が少ない空気は、色もにおいもなく、気づかないうちに吸ってしまうところがこわい点です。シミュレーターの人は、酸素が減ると顔色が変わり、息が速くなります（息の速さは、わかりやすくするための表現です）。</p>

<h2>二酸化炭素が増えたら（人・気温・植物）</h2>
<p><b>人</b>：建物の中の空気は、二酸化炭素が<b>1,000ppm（0.1%）以下</b>になるように換気することが基準になっています（建築物環境衛生管理基準）。これは、換気が足りているかを見る目安です。もっと高い濃度については、消防庁の資料に次のように書かれています。</p>
<ul>
<li>2%未満：はっきりした影響はみとめられない</li>
<li>2〜3%：息が深くなり、息の回数が増える</li>
<li>3〜4%：頭痛、めまい、はき気</li>
<li>4〜6%：上の症状に加えて、息が苦しくなる</li>
<li>6〜8%：意識がぼんやりし、そのあと気を失う</li>
<li>10%より多い：数分で気を失い、命にかかわる</li>
</ul>
<p><b>気温</b>：二酸化炭素には、地面から宇宙へにげていく熱を、空気の中にとどめるはたらきがあります（温室効果）。そのため、二酸化炭素が増えると、気温は上がる方向に動きます。IPCC（気候変動に関する政府間パネル）の第6次評価報告書は、二酸化炭素の濃度が2倍になって長い時間がたったとき、世界の平均気温は<b>約3℃</b>（可能性が高い範囲は2.5〜4℃）上がると評価しています。このシミュレーターでは、2倍のときだけこの数字を出し、ほかの倍率は矢印の数で「上がる方向」だけを見せています。</p>
<p><b>植物</b>：植物は、光を受けて、二酸化炭素と水からでんぷんなどの養分を作り、酸素を出します（光合成）。二酸化炭素は光合成の材料なので、増えると材料が増える方向です。ただし、実際の育ち方は、光・水・養分・気温でも変わります。</p>

<h2>ちっ素の役わり（うすめる役・ほとんど反応しない）</h2>
<p>空気の約8割をしめるちっ素は、ものを燃やすはたらきがなく、ふだんの温度ではほかのものとほとんど反応しません。空気の中で、酸素を<b>うすめる役</b>をしています。もしちっ素がなくて酸素ばかりだったら、火はとても激しく燃えてしまいます。</p>
<p>シミュレーターで「ちっ素」を増やすと、そのぶん酸素の割合が下がって、火が小さくなり、人の具合も悪くなります。ちっ素そのものに毒はありませんが、ちっ素ばかりで酸素が足りない空気は「酸素欠乏」になり、とても危険です。</p>

<h2>身のまわりの例（換気・山の上・消火）</h2>
<ul>
<li><b>換気</b>：人がたくさんいる部屋をしめきると、はく息で二酸化炭素が増えていきます。1,000ppmをこえたら、まどを開けたり換気せんを回したりして、空気を入れかえる合図です。</li>
<li><b>山の上</b>：高い山の上でも、酸素の割合は地上とほぼ同じ約21%です。けれども空気そのものがうすい（気圧が低い）ので、1回の息で吸える酸素の量が減ります。「割合」と「量」はちがう、という例です。</li>
<li><b>消火</b>：二酸化炭素を使う消火設備は、火のまわりの酸素をうすめ、熱をうばって火を消します。火は消えますが、人にとっても危険な空気になるため、人がいないことを確かめて使う決まりになっています。</li>
</ul>

<h2>このシミュレーターのしくみ</h2>
<p>スライダーで酸素か二酸化炭素を変えると、合計が100%になるように、ちっ素の割合を自動で調整します。ちっ素を変えたときは、酸素の割合を調整します。アルゴンは約0.93%のまま変えていません。火の大きさ・人の顔色・温度計の高さは、ちがいがわかるように絵にしたもので、実際の大きさや温度をそのまま表したものではありません。また、酸素がもどると、ろうそくにはまた火がつくことにしています。</p>
"""

REFS = [
    '文部科学省「小学校学習指導要領（平成29年告示）解説 理科編」第6学年 A(1) 燃焼の仕組み（空気には主に、ちっ素・酸素・二酸化炭素がふくまれること、酸素にはものを燃やすはたらきがあること） <a href="https://www.mext.go.jp/component/a_menu/education/micro_detail/__icsFiles/afieldfile/2019/03/18/1387017_005_1.pdf" target="_blank" rel="noopener">PDF</a>',
    '厚生労働省「酸素欠乏症等防止規則」（昭和47年労働省令第42号）第2条（酸素欠乏＝空気中の酸素の濃度が18%未満である状態） <a href="https://www.mhlw.go.jp/web/t_doc?dataId=74105000" target="_blank" rel="noopener">法令ページ</a>',
    '厚生労働省 リーフレット「酸素欠乏症・硫化水素中毒は、致死率が高く非常に危険ですが…」（酸素濃度と症状の図・平成14年8月） <a href="https://www.mhlw.go.jp/new-info/kobetu/roudou/gyousei/anzen/dl/040325-3a.pdf" target="_blank" rel="noopener">PDF</a>',
    '消防庁「二酸化炭素消火設備の安全対策について（通知）」（平成8年9月20日 消防予第193号・消防危第117号）表1 二酸化炭素の濃度と人体への影響 <a href="https://www.fdma.go.jp/laws/tutatsu/assets/080920yo193.pdf" target="_blank" rel="noopener">PDF</a>',
    '厚生労働省「建築物環境衛生管理基準について」（二酸化炭素の含有率 100万分の1,000以下） <a href="https://www.mhlw.go.jp/bunya/kenkou/seikatsu-eisei10/" target="_blank" rel="noopener">ページ</a>',
    'IPCC 第6次評価報告書 第1作業部会報告書 政策決定者向け要約（気象庁 暫定訳・2022年5月12日版）A.4.4（平衡気候感度の最良推定値3℃、可能性が高い範囲2.5〜4℃） <a href="https://www.data.jma.go.jp/cpdinfo/ipcc/ar6/IPCC_AR6_WG1_SPM_JP_20220512.pdf" target="_blank" rel="noopener">PDF</a>',
]

STAGE = r"""
<style>
.ks-note{font-size:13.5px;color:var(--ink);background:#fff7ed;border:1px solid #fed7aa;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7}
.ks-req{font-size:13px;color:var(--ink-2);margin:8px 0 0}
.ks-presets{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}
.ks-presets button,.ks-demo{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;color:var(--ink)}
.ks-presets button.on{background:#0f766e;border-color:#0f766e;color:#fff}
.ks-ctrl{background:#fff;padding:6px 0 8px;z-index:5}
.ks-bar{display:flex;height:26px;border-radius:8px;overflow:hidden;border:1px solid var(--line);background:#f1f5f9}
.ks-bar i{display:block;height:100%;font-style:normal;color:#fff;font-size:11.5px;font-weight:800;line-height:26px;text-align:center;white-space:nowrap;overflow:hidden;transition:width .15s linear}
.ks-bar .n2{background:#3b82f6}.ks-bar .o2{background:#ef4444}.ks-bar .ar{background:#a855f7}.ks-bar .co2{background:#475569}
.ks-legend{display:flex;flex-wrap:wrap;gap:3px 12px;font-size:12px;color:var(--ink-2);margin:5px 0 8px;font-variant-numeric:tabular-nums}
.ks-legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:4px;vertical-align:-1px}
.ks-sl{display:grid;grid-template-columns:1fr 1fr 1fr;gap:4px 18px}
.ks-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:6px;font-size:13.5px;font-weight:800;margin:0}
.ks-sl label b{font-variant-numeric:tabular-nums;font-size:13px;color:#0f766e;white-space:nowrap}
.ks-sl input[type=range]{width:100%;height:26px;margin:0;touch-action:pan-y}
#kO2{accent-color:#ef4444}#kCO2{accent-color:#475569}#kN2{accent-color:#3b82f6}
#ksWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid var(--line);background:#eef2f7;margin-top:4px}
#ksCv{display:block;width:100%;height:420px;touch-action:pan-y}
.ks-demorow{display:flex;justify-content:flex-end;margin:0 0 6px}
.ks-demo{padding:6px 12px;font-size:12.5px;background:#0f172a;color:#fff;border:0}
.ks-demo.on{background:#f59e0b;color:#111}
.ks-cards{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:12px}
.ks-cards div{background:#f0fdfa;border-radius:12px;padding:10px 10px}
.ks-cards span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.ks-cards b{display:block;font-size:16px;color:#0f766e;margin:2px 0}
.ks-cards p{margin:0;font-size:12.5px;line-height:1.55;color:var(--ink)}
.ks-cards div.w1{background:#fefce8}.ks-cards div.w1 b{color:#a16207}
.ks-cards div.w2{background:#fff7ed}.ks-cards div.w2 b{color:#c2410c}
.ks-cards div.w3{background:#fef2f2}.ks-cards div.w3 b{color:#b91c1c}
.ks-table{width:100%;border-collapse:collapse;margin-top:12px;font-size:13.5px;font-variant-numeric:tabular-nums}
.ks-table th,.ks-table td{border-bottom:1px solid var(--line);padding:7px 6px;text-align:right}
.ks-table th:first-child,.ks-table td:first-child{text-align:left}
.ks-table th{font-size:12px;color:var(--ink-2)}
.ks-hint{font-size:12.5px;color:var(--ink-2);margin:8px 0 0}
@media (max-width:640px){
  .ks-ctrl{position:sticky;top:var(--ks-top,56px);margin:0 -8px;padding:6px 8px 8px;box-shadow:0 6px 10px -8px rgba(15,23,42,.35)}
  .ks-sl{grid-template-columns:1fr;gap:0}
  .ks-sl label{font-size:12.5px;line-height:1.25}
  .ks-sl input[type=range]{height:22px;display:block}
  .ks-sl>div{margin:0;padding:0}
  .ks-bar{height:20px}.ks-bar i{line-height:20px;font-size:10.5px}
  .ks-legend{display:none}
  .ks-bar{margin-bottom:6px}
  #ksWrap{margin:4px -8px 0}
  .ks-cards{grid-template-columns:1fr 1fr}
  .ks-presets button{padding:7px 10px;font-size:12.5px}
}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 style="margin:0 0 8px;font-size:18px;">① 空気をえらぶ（おすと、その空気になります）</h2>
    <div class="ks-presets" id="ksPresets"></div>

    <div class="ks-demorow"><button type="button" class="ks-demo on" id="ksDemo">▶ 自動デモ中（さわると止まります）</button></div>

    <div class="ks-ctrl" id="ksCtrl">
      <div class="ks-bar" id="ksBar" role="img" aria-label="空気の成分の割合の帯グラフ"><i class="n2"></i><i class="o2"></i><i class="ar"></i><i class="co2"></i></div>
      <div class="ks-legend" id="ksLegend"></div>
      <div class="ks-sl">
        <div><label for="kO2">酸素 <b id="vO2"></b></label><input type="range" id="kO2" min="20" max="300" step="1" value="100" aria-label="酸素を何倍にするか"></div>
        <div><label for="kCO2">二酸化炭素 <b id="vCO2"></b></label><input type="range" id="kCO2" min="0" max="100" step="0.5" value="0" aria-label="二酸化炭素を何倍にするか"></div>
        <div><label for="kN2">ちっ素 <b id="vN2"></b></label><input type="range" id="kN2" min="30" max="122" step="0.5" value="100" aria-label="ちっ素を何倍にするか"></div>
      </div>
    </div>

    <div id="ksWrap">
      <canvas id="ksCv" aria-label="空気の粒の箱、ろうそくの火、人、植物、地球の気温がならんだ絵。空気の成分を変えると、それぞれのようすが変わる"></canvas>
    </div>
    <p class="ks-hint">② スライダーで「◯倍」を変えると、合計が100%になるように、のこり（ちっ素か酸素）を自動で調整します。粒の箱は、さわると粒がはじけます。</p>

    <div class="ks-cards">
      <div id="cFire"><span>ろうそくの火</span><b></b><p></p></div>
      <div id="cPer"><span>人（息のようす）</span><b></b><p></p></div>
      <div id="cTemp"><span>気温（温室効果）</span><b></b><p></p></div>
      <div id="cPlant"><span>植物（光合成）</span><b></b><p></p></div>
    </div>

    <table class="ks-table" aria-label="空気の成分の割合">
      <thead><tr><th>成分</th><th>いまの割合</th><th>ふだんの割合</th><th>ふだんの何倍</th></tr></thead>
      <tbody id="ksTable"></tbody>
    </table>
    <p class="ks-hint">ふだんの割合は、かわいた空気のおよその値です。二酸化炭素は ppm（100万分のいくつか）でも表しています。1% ＝ 10,000ppm です。</p>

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
  const cv = $('ksCv'), c = cv.getContext('2d');
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const rgb = (a, b, t) => { t = clamp(t, 0, 1); return [0, 1, 2].map(i => Math.round(a[i] + (b[i] - a[i]) * t)); };
  const css = (a, al) => al == null ? `rgb(${a[0]},${a[1]},${a[2]})` : `rgba(${a[0]},${a[1]},${a[2]},${al})`;
  const TAU = Math.PI * 2, R = Math.random;
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';

  // ---------- 空気の成分（かわいた空気のおよその割合・%） ----------
  const BASE = { n2: 78.08, o2: 20.95, ar: 0.93, co2: 0.04 };
  const KEYS = ['n2', 'o2', 'ar', 'co2'];
  const JP = { n2: 'ちっ素', o2: '酸素', ar: 'アルゴン', co2: '二酸化炭素' };
  const COL = { n2: '#3b82f6', o2: '#ef4444', ar: '#a855f7', co2: '#475569' };
  const O2MIN = BASE.o2 * 0.2, O2MAX = BASE.o2 * 3, CO2MAX = 250;
  const mix = Object.assign({}, BASE);   // ねらいの割合
  const vis = Object.assign({}, BASE);   // 絵がなめらかに追いかける割合
  let T = 0, demo = true, demoT = 0, curPreset = 'now';

  const fillN2 = () => { mix.n2 = 100 - mix.ar - mix.co2 - mix.o2; };
  function setO2(m) { mix.o2 = BASE.o2 * clamp(m, 0.2, 3); fillN2(); }
  function setCO2(m) { mix.co2 = BASE.co2 * clamp(m, 1, CO2MAX); fillN2(); }
  function setN2(m) { const n = BASE.n2 * clamp(m, 0.3, 1.22); mix.o2 = clamp(100 - mix.ar - mix.co2 - n, O2MIN, O2MAX); fillN2(); }
  const mult = k => mix[k] / BASE[k];

  // ---------- 状態の段階（公的な資料にある範囲だけ） ----------
  function fireState(o2) {
    const I = (o2 - 16) / (BASE.o2 - 16);
    if (o2 < 16) return { lv: 0, name: '消える', I: 0, msg: '酸素が足りず、火は消えてしまいます。' };
    if (I < 0.35) return { lv: 1, name: '小さく青っぽい', I, msg: '火は小さく、青っぽく弱くなります。' };
    if (I < 0.85) return { lv: 2, name: '小さい', I, msg: '火はふだんより小さくなります。' };
    if (I <= 1.15) return { lv: 3, name: 'ふだんどおり', I, msg: '火はふだんどおりに燃えます。' };
    if (I <= 2.5) return { lv: 4, name: '激しい', I, msg: '火はふだんより激しく燃えます。' };
    return { lv: 5, name: 'とても激しい', I, msg: '火はとても激しく、大きく燃えます。' };
  }
  const P_O2 = [null,
    ['酸素欠乏', '酸素18%未満の「酸素欠乏」。安全の限界より下です。', '少し速い'],
    ['体調が悪くなる', '頭がいたくなり、はき気がします。', '速い'],
    ['危険', 'めまいがして、体に力が入りません。', 'とても速い'],
    ['たおれる危険', '気を失ってたおれ、命にかかわります。', '弱い'],
    ['命の危険', 'すぐにたおれ、息が止まるほど危険です。', 'とても弱い']];
  const P_CO2 = [null,
    ['息が速くなる', '息が深く、速くなります。', '深く速い'],
    ['体調が悪くなる', '頭痛・めまい・はき気がおきます。', '速い'],
    ['危険', '頭痛やめまいに加え、息が苦しくなります。', 'とても速い'],
    ['たおれる危険', '意識がぼんやりし、たおれる危険があります。', '弱い'],
    ['命の危険', '数分で気を失い、命にかかわります。', 'とても弱い']];
  function personState(o2, co2) {
    const lo = o2 <= 6 ? 5 : o2 <= 8 ? 4 : o2 <= 12 ? 3 : o2 <= 16 ? 2 : o2 < 18 ? 1 : 0;
    const lc = co2 >= 10 ? 5 : co2 >= 6 ? 4 : co2 >= 4 ? 3 : co2 >= 3 ? 2 : co2 >= 2 ? 1 : 0;
    if (lo === 0 && lc === 0) {
      if (co2 >= 0.1) return { lv: 0.5, cause: 'co2', name: '換気が必要', msg: '換気の目安1,000ppmをこえました。換気が必要です。', breath: 'ふつう' };
      return { lv: 0, cause: '', name: 'ふだんどおり', msg: '息も顔色も、ふだんどおりです。', breath: 'ふつう' };
    }
    const byO2 = lo >= lc, a = byO2 ? P_O2[lo] : P_CO2[lc];
    return { lv: Math.max(lo, lc), cause: byO2 ? 'o2' : 'co2', name: a[0], msg: a[1], breath: a[2] };
  }
  function tempState(m) {   // m = 二酸化炭素がふだんの何倍か
    if (m < 1.1) return { lv: 0, name: 'ふだんどおり', msg: '気温はふだんどおりです。' };
    if (m < 1.9) return { lv: 1, name: '少し上がる方向', msg: '熱がにげにくくなり、気温は上がる方向です。' };
    if (m <= 2.1) return { lv: 2, name: '上がる方向（2倍で約3℃）', msg: '2倍が続くと、やがて約3℃上がると評価されています。' };
    if (m < 8) return { lv: 3, name: 'さらに上がる方向', msg: '熱がこもり、気温はさらに上がる方向です。' };
    return { lv: 4, name: '大きく上がる方向', msg: '熱が強くこもり、気温は大きく上がる方向です。' };
  }
  function plantState(m) {
    if (m < 1.15) return { lv: 0, name: 'ふだんどおり', msg: '光合成の材料は、ふだんどおりです。' };
    return { lv: m < 4 ? 1 : m < 30 ? 2 : 3, name: '材料が増える方向', msg: '光合成の材料（二酸化炭素）がふえる方向です。' };
  }
  const gCO2 = v => clamp(Math.log2(Math.max(1, v / BASE.co2)) / Math.log2(CO2MAX), 0, 1);
  const thermoL = g => 0.3 + 0.6 * Math.pow(g, 0.6);

  // ---------- 大きさと配置 ----------
  let dpr = 1, W = 0, Hc = 0, mobile = false; const RC = {};
  function size() {
    const w = cv.clientWidth; if (!w || w < 150) return false;
    dpr = Math.min(2, window.devicePixelRatio || 1);
    mobile = w < 600; W = w; const p = 8, g = 8;
    if (!mobile) {
      Hc = Math.round(w * 0.72); const topH = Math.round((Hc - 2 * p - g) * 0.58), botH = Hc - 2 * p - g - topH, iw = w - 2 * p - 2 * g;
      const wB = Math.round(iw * 0.36), wF = Math.round(iw * 0.27), wP = iw - wB - wF;
      RC.box = { x: p, y: p, w: wB, h: topH }; RC.fire = { x: p + wB + g, y: p, w: wF, h: topH }; RC.person = { x: p + wB + wF + 2 * g, y: p, w: wP, h: topH };
      const hw = (w - 2 * p - g) / 2; RC.plant = { x: p, y: p + topH + g, w: hw, h: botH }; RC.earth = { x: p + hw + g, y: p + topH + g, w: hw, h: botH };
    } else {
      const hB = Math.round(w * 0.88), hM = Math.round(w * 0.84), hL = Math.round(w * 0.56), hw = (w - 2 * p - g) / 2;
      RC.box = { x: p, y: p, w: w - 2 * p, h: hB }; RC.fire = { x: p, y: p + hB + g, w: hw, h: hM }; RC.person = { x: p + hw + g, y: p + hB + g, w: hw, h: hM };
      RC.plant = { x: p, y: p + hB + hM + 2 * g, w: w - 2 * p, h: hL }; RC.earth = { x: p, y: p + hB + hM + hL + 3 * g, w: w - 2 * p, h: hL };
      Hc = 2 * p + 3 * g + hB + hM + 2 * hL;
    }
    if (cv.style.height !== Hc + 'px') cv.style.height = Hc + 'px';
    const pw = Math.round(w * dpr), ph = Math.round(Hc * dpr);
    if (cv.width !== pw || cv.height !== ph) { cv.width = pw; cv.height = ph; }
    return true;
  }

  // ---------- 文字と小道具 ----------
  function font(sz, bold) { c.font = `${bold === false ? 500 : 800} ${sz}px ${FONT}`; }
  function txt(s, x, y, sz, col, al, bold) { font(sz, bold); c.fillStyle = col; c.textAlign = al || 'left'; c.textBaseline = 'middle'; c.fillText(s, x, y); }
  function wrap(s, maxW) {
    const out = []; let cur = '';
    for (const ch of s) { if (cur && c.measureText(cur + ch).width > maxW && !'。、）」'.includes(ch)) { out.push(cur); cur = ch; } else cur += ch; }
    if (cur) out.push(cur); return out;
  }
  function rr(x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  // パネル：角丸の地・題・右上の段階・下のひとこと。 中の絵をかく範囲を返す
  function panel(r, title, bg, dark, chip, chipLv, msg) {
    c.save(); rr(r.x, r.y, r.w, r.h, 12);
    if (Array.isArray(bg)) { const gr = c.createLinearGradient(0, r.y, 0, r.y + r.h); gr.addColorStop(0, bg[0]); gr.addColorStop(1, bg[1]); c.fillStyle = gr; } else c.fillStyle = bg;
    c.fill(); c.restore();
    const lines = r.w < 215 ? 3 : 2; let fs = mobile ? 11.5 : 12.5, ls;
    font(fs); ls = wrap(msg, r.w - 18);
    while (ls.length > lines && fs > 9.5) { fs -= 0.5; font(fs); ls = wrap(msg, r.w - 18); }
    const lh = fs * 1.42, capH = Math.max(lines * (mobile ? 16 : 17.5), ls.length * lh) + 10, cy = r.y + r.h - capH;
    return { x: r.x, y: r.y + 24, w: r.w, h: r.h - 24 - capH, after() {
      c.save(); rr(r.x, r.y, r.w, r.h, 12); c.clip();
      c.fillStyle = dark ? 'rgba(2,6,23,.62)' : 'rgba(255,255,255,.86)'; c.fillRect(r.x, cy, r.w, capH);
      ls.forEach((l, i) => txt(l, r.x + 9, cy + 5 + lh * (i + 0.5) + (capH - 10 - ls.length * lh) / 2, fs, dark ? '#f8fafc' : '#0f172a'));
      c.restore();
      const ts = mobile ? 11.5 : 12.5; font(ts); let tw = c.measureText(title).width;
      if (chip) {
        const cs = mobile ? 10.5 : 11.5; font(cs); const cw = c.measureText(chip).width + 14, room = r.w - 16 - cw - 6;
        const colr = [['#e2e8f0', '#0f172a'], ['#fde68a', '#713f12'], ['#fdba74', '#7c2d12'], ['#ef4444', '#fff']][chipLv];
        const pulse = chipLv === 3 ? 1 + 0.05 * Math.sin(T * 6) : 1;
        c.save(); c.translate(r.x + r.w - 8 - cw / 2, r.y + 13); c.scale(pulse, pulse); rr(-cw / 2, -9, cw, 18, 9); c.fillStyle = colr[0]; c.fill(); txt(chip, 0, 0.5, cs, colr[1], 'center'); c.restore();
        if (tw > room) { const k = Math.max(0.6, room / tw); font(ts * k); txt(title, r.x + 9, r.y + 13, ts * k, dark ? '#e2e8f0' : '#334155'); return; }
      }
      txt(title, r.x + 9, r.y + 13, ts, dark ? '#e2e8f0' : '#334155');
    } };
  }
  function mol(x, y, t, rot, r, al) {
    c.save(); c.translate(x, y); c.rotate(rot); c.globalAlpha = al == null ? 1 : al;
    const dot = (dx, rad, col) => { c.fillStyle = col; c.beginPath(); c.arc(dx, 0, rad, 0, TAU); c.fill(); };
    if (t === 'n2') { dot(-r * 0.6, r * 0.78, '#2563eb'); dot(r * 0.6, r * 0.78, '#60a5fa'); }
    else if (t === 'o2') { dot(-r * 0.6, r * 0.78, '#dc2626'); dot(r * 0.6, r * 0.78, '#f87171'); }
    else if (t === 'ar') { dot(0, r * 0.95, '#a855f7'); c.fillStyle = 'rgba(255,255,255,.5)'; c.beginPath(); c.arc(-r * 0.3, -r * 0.3, r * 0.3, 0, TAU); c.fill(); }
    else { dot(-r * 1.15, r * 0.62, '#ef4444'); dot(r * 1.15, r * 0.62, '#ef4444'); dot(0, r * 0.74, '#334155'); }
    c.restore();
  }
  function arrowUp(x, y, s, col) { c.fillStyle = col; c.beginPath(); c.moveTo(x, y - s); c.lineTo(x + s * 0.9, y + s * 0.2); c.lineTo(x + s * 0.35, y + s * 0.2); c.lineTo(x + s * 0.35, y + s); c.lineTo(x - s * 0.35, y + s); c.lineTo(x - s * 0.35, y + s * 0.2); c.lineTo(x - s * 0.9, y + s * 0.2); c.closePath(); c.fill(); }

  // ---------- ① 空気の粒の箱 ----------
  const NP = 250, parts = []; let retype = 0, boxIn = null;
  function alloc(m) {
    const raw = KEYS.map(k => m[k] / 100 * NP), fl = raw.map(Math.floor); let rem = NP - fl.reduce((a, b) => a + b, 0);
    raw.map((v, i) => [v - fl[i], i]).sort((a, b) => b[0] - a[0]).forEach(q => { if (rem > 0) { fl[q[1]]++; rem--; } });
    return fl;
  }
  function counts() { const n = { n2: 0, o2: 0, ar: 0, co2: 0 }; parts.forEach(p => n[p.t]++); return n; }
  (function initParts() {
    const a = alloc(BASE), ts = []; KEYS.forEach((k, i) => { for (let j = 0; j < a[i]; j++) ts.push(k); });
    for (let i = 0; i < NP; i++) { const ang = R() * TAU, sp = 0.1 + R() * 0.14; parts.push({ x: R(), y: R(), vx: Math.cos(ang) * sp, vy: Math.sin(ang) * sp, t: ts[i], rot: R() * TAU, vr: (R() - 0.5) * 5, pop: 0 }); }
  })();
  function stepBox(dt) {
    const want = alloc(vis), have = counts(); retype += dt * 170;
    while (retype >= 1) {
      retype -= 1;
      const over = KEYS.filter((k, i) => have[k] > want[i]), under = KEYS.filter((k, i) => have[k] < want[i]);
      if (!over.length || !under.length) { retype = 0; break; }
      const from = over[Math.floor(R() * over.length)], to = under[Math.floor(R() * under.length)];
      const cand = parts.filter(p => p.t === from), p = cand[Math.floor(R() * cand.length)];
      p.t = to; p.pop = 1; have[from]--; have[to]++;
    }
    const asp = boxIn ? boxIn.h / boxIn.w : 0.8;
    for (const p of parts) {
      p.x += p.vx * dt * asp; p.y += p.vy * dt; p.rot += p.vr * dt; p.pop = Math.max(0, p.pop - dt * 2.2);
      const sp = Math.hypot(p.vx, p.vy); if (sp > 0.26) { p.vx *= 1 - dt * 1.5; p.vy *= 1 - dt * 1.5; }
      if (p.x < 0) { p.x = 0; p.vx = Math.abs(p.vx); } if (p.x > 1) { p.x = 1; p.vx = -Math.abs(p.vx); }
      if (p.y < 0) { p.y = 0; p.vy = Math.abs(p.vy); } if (p.y > 1) { p.y = 1; p.vy = -Math.abs(p.vy); }
    }
  }
  function drawBox(r) {
    const n = counts(), b0 = mix.o2 === BASE.o2 && mix.co2 === BASE.co2;
    const msg = b0 ? '二酸化炭素は約2,500個に1個。この箱ではほぼ見えません。' : `250個のうち、酸素${n.o2}個・二酸化炭素${n.co2}個・ちっ素${n.n2}個です。`;
    const a = panel(r, '空気の粒（250個であらわす）', ['#f8fafc', '#e2e8f0'], false, null, 0, msg);
    const legH = mobile ? 34 : 36, bx = a.x + 9, by = a.y + 2, bw = a.w - 18, bh = a.h - legH - 6, m = 7;
    rr(bx, by, bw, bh, 8); c.fillStyle = '#ffffff'; c.fill(); c.strokeStyle = '#94a3b8'; c.lineWidth = 1.5; c.stroke();
    boxIn = { x: bx + m, y: by + m, w: bw - 2 * m, h: bh - 2 * m };
    const pr = clamp(bw / 62, 2.6, 4.6);
    for (const p of parts) {
      const x = boxIn.x + p.x * boxIn.w, y = boxIn.y + p.y * boxIn.h;
      if (p.pop > 0) { c.strokeStyle = COL[p.t]; c.globalAlpha = p.pop; c.lineWidth = 1.5; c.beginPath(); c.arc(x, y, pr * (1.4 + (1 - p.pop) * 3), 0, TAU); c.stroke(); c.globalAlpha = 1; }
      if (p.t === 'co2') { c.fillStyle = 'rgba(250,204,21,.38)'; c.beginPath(); c.arc(x, y, pr * 2.7, 0, TAU); c.fill(); }
      mol(x, y, p.t, p.rot, pr * (1 + p.pop * 0.5));
    }
    // 凡例（2×2）
    const ly = by + bh + 6, cw = bw / 2, fs = mobile ? 11 : 11.5;
    KEYS.forEach((k, i) => { const x = bx + (i % 2) * cw + 9, y = ly + Math.floor(i / 2) * (legH / 2) + legH / 4; mol(x, y, k, 0, 3.6); txt(`${JP[k]} ${n[k]}個`, x + 11, y + 0.5, fs, '#0f172a'); });
    a.after();
  }

  // ---------- ② ろうそくの火 ----------
  const fv = { I: 1, amt: 1, lit: true, outT: 99, sparks: [], smoke: [], sp: 0, sm: 0 };
  function stepFire(dt) {
    const tI = Math.max(0, (vis.o2 - 16) / (BASE.o2 - 16));
    if (fv.lit && vis.o2 < 16) { fv.lit = false; fv.outT = 0; }
    if (!fv.lit && vis.o2 >= 16.3) fv.lit = true;
    fv.outT += dt; fv.I += (tI - fv.I) * Math.min(1, dt * 6);
    fv.amt += ((fv.lit ? 1 : 0) - fv.amt) * Math.min(1, dt * (fv.lit ? 5 : 9));
    fv.sp += dt * clamp((fv.I - 1.25) * 7, 0, 34) * fv.amt;
    while (fv.sp >= 1) { fv.sp--; fv.sparks.push({ x: (R() - 0.5) * 0.5, y: 0.3 + R() * 0.5, vx: (R() - 0.5) * 0.9, vy: 0.9 + R() * 1.3, life: 1, k: 0.7 + R() * 0.9 }); }
    for (const s of fv.sparks) { s.x += s.vx * dt; s.y += s.vy * dt; s.vx += (R() - 0.5) * dt * 3; s.life -= dt * s.k; }
    fv.sparks = fv.sparks.filter(s => s.life > 0);
    if (!fv.lit) { fv.sm += dt * (fv.outT < 2.5 ? 16 : 3); while (fv.sm >= 1) { fv.sm--; fv.smoke.push({ x: 0, y: 0, vx: (R() - 0.5) * 0.25, vy: 0.5 + R() * 0.3, life: 1, ph: R() * TAU }); } }
    for (const s of fv.smoke) { s.y += s.vy * dt; s.x += (s.vx + Math.sin(T * 2 + s.ph) * 0.18) * dt; s.life -= dt * 0.42; }
    fv.smoke = fv.smoke.filter(s => s.life > 0);
  }
  function flamePath(cx, by, w, h, lean) {
    c.beginPath(); c.moveTo(cx, by + w * 0.14);
    c.bezierCurveTo(cx - w * 0.78, by + w * 0.1, cx - w * 0.6, by - h * 0.42, cx + lean * h, by - h);
    c.bezierCurveTo(cx + w * 0.6, by - h * 0.42, cx + w * 0.78, by + w * 0.1, cx, by + w * 0.14); c.closePath();
  }
  function drawFire(r) {
    const st = fireState(mix.o2);
    const a = panel(r, 'ろうそくの火', ['#0b1226', '#1e293b'], true, st.name, st.lv === 0 ? 3 : st.lv === 5 ? 2 : st.lv === 3 ? 0 : 1, st.msg);
    const cx = a.x + a.w / 2, ground = a.y + a.h - 8, cw = clamp(a.w * 0.15, 16, 30), ch = a.h * 0.25, wy = ground - ch - 6;
    const I = fv.I, amt = fv.amt, hb = Math.max(3, (a.h - ch - 30) / 3.25);
    const blueT = clamp(1 - (I - 0.12) / 0.8, 0, 1), hot = clamp((I - 1.2) / 3.2, 0, 1);
    const fl = Math.sin(T * 9.1) * 0.5 + Math.sin(T * 14.7 + 1) * 0.3 + Math.sin(T * 23.3 + 2) * 0.2;
    const sz = (0.28 + 0.72 * Math.pow(Math.max(I, 0.02), 0.6)) * amt, h = hb * sz * (1 + fl * (0.04 + 0.035 * Math.min(I, 5)));
    const w = h * (0.44 - 0.06 * hot), lean = (Math.sin(T * 3.1) + Math.sin(T * 5.7 + 1) * 0.6) * (0.035 + 0.03 * Math.min(I, 4));
    // あかり
    if (amt > 0.02) {
      const gr = c.createRadialGradient(cx, wy - h * 0.45, 2, cx, wy - h * 0.45, Math.max(4, h * (1.6 + hot) + 40));
      const gc = rgb([255, 170, 60], [90, 150, 255], blueT), al = (0.3 + 0.4 * Math.min(I, 3) / 3) * amt;
      gr.addColorStop(0, css(gc, al)); gr.addColorStop(1, css(gc, 0));
      c.save(); rr(r.x, r.y, r.w, r.h, 12); c.clip(); c.fillStyle = gr; c.fillRect(r.x, r.y, r.w, r.h); c.restore();
    }
    // 台とろうそく
    c.fillStyle = '#475569'; c.beginPath(); c.ellipse(cx, ground, cw * 1.7, 5, 0, 0, TAU); c.fill();
    const body = c.createLinearGradient(cx - cw / 2, 0, cx + cw / 2, 0); const lit = 0.55 + 0.45 * Math.min(1, amt * (0.5 + I * 0.5));
    body.addColorStop(0, css(rgb([120, 110, 90], [253, 230, 170], lit))); body.addColorStop(0.5, css(rgb([150, 140, 115], [255, 247, 220], lit))); body.addColorStop(1, css(rgb([90, 82, 70], [217, 180, 110], lit)));
    c.fillStyle = body; rr(cx - cw / 2, ground - ch, cw, ch, 4); c.fill();
    c.fillStyle = css(rgb([150, 140, 120], [255, 236, 179], lit)); c.beginPath(); c.ellipse(cx, ground - ch, cw / 2, 3.2, 0, 0, TAU); c.fill();
    c.strokeStyle = '#1f2937'; c.lineWidth = 2; c.lineCap = 'round'; c.beginPath(); c.moveTo(cx, ground - ch); c.quadraticCurveTo(cx + 1.5, wy + 3, cx + 0.5, wy); c.stroke();
    // けむり（消えたとき）
    for (const s of fv.smoke) { const k = 1 - s.life; c.fillStyle = `rgba(203,213,225,${0.3 * s.life})`; c.beginPath(); c.arc(cx + s.x * a.w * 0.5, wy - s.y * a.h * 0.55, 3 + k * 11, 0, TAU); c.fill(); }
    if (!fv.lit && fv.outT < 2.2) { c.fillStyle = `rgba(248,113,113,${1 - fv.outT / 2.2})`; c.beginPath(); c.arc(cx + 0.5, wy, 2, 0, TAU); c.fill(); }
    // 炎
    if (amt > 0.02 && h > 1) {
      const outer = rgb(rgb([249, 115, 22], [59, 130, 246], blueT), [251, 191, 36], hot * 0.8);
      const mid = rgb(rgb([251, 191, 36], [96, 165, 250], blueT), [254, 240, 138], hot);
      const core = rgb(rgb([254, 249, 195], [219, 234, 254], blueT), [255, 255, 255], hot);
      if (I > 1.2) { c.fillStyle = css([234, 88, 12], 0.5 * clamp((I - 1.2) / 0.8, 0, 1)); flamePath(cx, wy + 3, w * 1.16, h * 1.07, lean * 1.1); c.fill(); }
      if (I > 1.5) { const nT = I > 3 ? 4 : 2; for (let i = 0; i < nT; i++) { const sd = i % 2 ? 1 : -1, k = 0.56 + 0.2 * Math.sin(T * (6 + i * 1.7) + i * 2), off = sd * w * (0.27 + 0.2 * Math.floor(i / 2)); c.fillStyle = css(outer, 0.82); flamePath(cx + off, wy + 3, w * 0.64, h * k * clamp((I - 1.2) / 1.5, 0.3, 1) * (i < 2 ? 1 : 0.72), lean * 1.4 + sd * 0.1); c.fill(); } }
      c.fillStyle = css(outer, 0.92); flamePath(cx, wy + 2, w, h, lean); c.fill();
      c.fillStyle = css(mid, 0.95); flamePath(cx, wy + 2, w * 0.66, h * 0.72, lean * 0.8); c.fill();
      c.fillStyle = css(core, 0.95); flamePath(cx, wy + 1, w * 0.34, h * 0.42, lean * 0.6); c.fill();
      c.fillStyle = `rgba(59,130,246,${0.5 * amt})`; c.beginPath(); c.ellipse(cx, wy + 1, w * 0.3, Math.min(5, h * 0.12), 0, 0, TAU); c.fill();
    }
    // 火の粉
    for (const s of fv.sparks) { c.fillStyle = `rgba(253,224,71,${s.life})`; c.beginPath(); c.arc(cx + s.x * w * 1.4, wy - s.y * h * 1.05, 1.4 + s.life, 0, TAU); c.fill(); }
    txt(`酸素 ${mix.o2.toFixed(1)}%`, a.x + 9, a.y + 8, mobile ? 10.5 : 11, '#94a3b8', 'left', false);
    a.after();
  }

  // ---------- ③ 人（息のようす） ----------
  const pv = { sev: 0, lie: 0, ph: 0, puffs: [], blink: 0 };
  const PERIOD = [4, 3, 2.2, 1.6, 3.4, 4.6];
  function stepPerson(dt) {
    const st = personState(vis.o2, vis.co2), lv = st.lv === 0.5 ? 0.3 : st.lv;
    pv.sev += (lv - pv.sev) * Math.min(1, dt * 3.5); pv.lie += ((lv >= 4 ? 1 : 0) - pv.lie) * Math.min(1, dt * 2.6);
    const i0 = Math.floor(clamp(pv.sev, 0, 4.999)), per = lerp(PERIOD[i0], PERIOD[i0 + 1], pv.sev - i0), p0 = pv.ph;
    pv.ph = (pv.ph + dt / per) % 1;
    if (p0 < 0.5 && pv.ph >= 0.5) { const n = pv.sev > 3.5 ? 1 : 3 + Math.round(Math.min(pv.sev, 3)); for (let i = 0; i < n; i++) pv.puffs.push({ d: 0, a: (R() - 0.5) * 0.7, v: 0.6 + R() * 0.5, life: 1, s: pv.sev > 3.5 ? 0.6 : 1 }); }
    for (const q of pv.puffs) { q.d += q.v * dt; q.v *= 1 - dt * 0.9; q.life -= dt * 0.75; }
    pv.puffs = pv.puffs.filter(q => q.life > 0);
    pv.blink = (pv.blink + dt) % 3.4;
  }
  function drawPerson(r) {
    const st = personState(mix.o2, mix.co2);
    const a = panel(r, mobile ? '人（息）' : '人（息のようす）', ['#e0f2fe', '#f0f9ff'], false, st.name, st.lv >= 4 ? 3 : st.lv >= 2 ? 2 : st.lv > 0 ? 1 : 0, st.msg);
    const sev = pv.sev, lie = pv.lie, u = Math.min(a.w * 0.98, (a.h - 16) * 1.0) / 10.2, gy = a.y + a.h - 7;
    c.fillStyle = '#bae6fd'; c.fillRect(a.x, gy, a.w, a.y + a.h - gy + 60 > 0 ? 3 : 3);
    const fx = lerp(a.x + a.w * 0.4, a.x + a.w / 2 - 4.5 * u, lie), fy = gy - lie * 1.6 * u;
    const th = lie * Math.PI / 2 + (sev > 2.4 && lie < 0.2 ? Math.sin(T * 2.2) * 0.07 * Math.min(1, sev - 2.4) : 0);
    const breath = Math.sin(pv.ph * TAU - Math.PI / 2) * 0.5 + 0.5, amp = sev > 3.5 ? 0.4 : 1 + Math.min(sev, 3) * 0.35;
    const pale = clamp(sev / 3.2, 0, 1), skin = rgb([253, 221, 190], [200, 212, 236], pale);
    c.save(); c.translate(fx, fy); c.rotate(th); c.lineCap = 'round'; c.lineJoin = 'round';
    // 足
    c.strokeStyle = '#334155'; c.lineWidth = u * 1.05; c.beginPath(); c.moveTo(-0.75 * u, -2.7 * u); c.lineTo(-0.8 * u, -0.5 * u); c.moveTo(0.75 * u, -2.7 * u); c.lineTo(0.8 * u, -0.5 * u); c.stroke();
    c.fillStyle = '#1e293b'; rr(-1.55 * u, -0.6 * u, 1.5 * u, 0.6 * u, 0.25 * u); c.fill(); rr(0.1 * u, -0.6 * u, 1.5 * u, 0.6 * u, 0.25 * u); c.fill();
    // 体（息でふくらむ）
    const bw = 3.1 * u * (1 + 0.055 * amp * breath), bt = -6.15 * u - 0.07 * u * amp * breath;
    c.fillStyle = '#14b8a6'; rr(-bw / 2, bt, bw, -2.5 * u - bt, 0.9 * u); c.fill();
    c.fillStyle = 'rgba(255,255,255,.22)'; rr(-bw / 2 + 0.3 * u, bt + 0.5 * u, bw * 0.3, 1.6 * u, 0.4 * u); c.fill();
    // うで（具合が悪いと、手を頭に）
    const hold = clamp((sev - 1.5) * 2, 0, 1) * (1 - lie);
    c.strokeStyle = '#0d9488'; c.lineWidth = u * 0.8; c.beginPath(); c.moveTo(-bw / 2 + 0.1 * u, -5.5 * u); c.lineTo(-bw / 2 - 0.45 * u, -3.5 * u); c.stroke();
    c.beginPath(); c.moveTo(bw / 2 - 0.1 * u, -5.5 * u); c.quadraticCurveTo(bw / 2 + lerp(0.5, 1.1, hold) * u, lerp(-4.4, -5.6, hold) * u, lerp(bw / 2 + 0.45 * u, 1.35 * u, hold), lerp(-3.5, -7.5, hold) * u); c.stroke();
    c.fillStyle = css(skin); c.beginPath(); c.arc(-bw / 2 - 0.45 * u, -3.4 * u, 0.42 * u, 0, TAU); c.fill(); c.beginPath(); c.arc(lerp(bw / 2 + 0.45 * u, 1.35 * u, hold), lerp(-3.4, -7.5, hold) * u, 0.42 * u, 0, TAU); c.fill();
    // 頭
    const hy = -7.75 * u, hr = 1.62 * u;
    c.fillStyle = css(skin); c.beginPath(); c.arc(0, hy, hr, 0, TAU); c.fill();
    c.fillStyle = '#7c4a21'; c.beginPath(); c.arc(0, hy, hr * 1.02, Math.PI * 1.08, Math.PI * 1.92); c.quadraticCurveTo(0, hy - hr * 0.45, -hr * 0.97, hy - hr * 0.26); c.fill();
    c.fillStyle = `rgba(251,113,133,${0.5 * (1 - pale)})`; c.beginPath(); c.arc(-0.92 * u, hy + 0.45 * u, 0.3 * u, 0, TAU); c.fill(); c.beginPath(); c.arc(0.92 * u, hy + 0.45 * u, 0.3 * u, 0, TAU); c.fill();
    // 目
    c.strokeStyle = '#1e293b'; c.fillStyle = '#1e293b'; c.lineWidth = Math.max(1.2, u * 0.16);
    const ey = hy + 0.05 * u, ex = 0.6 * u;
    if (sev >= 3.5) { [-1, 1].forEach(s => { c.beginPath(); c.moveTo(s * ex - 0.28 * u, ey); c.lineTo(s * ex + 0.28 * u, ey); c.stroke(); }); }
    else if (sev >= 2.5) { [-1, 1].forEach(s => { c.beginPath(); for (let k = 0; k <= 26; k++) { const an = k / 26 * TAU * 1.7 + T * 5 * s, rad = k / 26 * 0.34 * u; const px = s * ex + Math.cos(an) * rad, py = ey + Math.sin(an) * rad; k ? c.lineTo(px, py) : c.moveTo(px, py); } c.stroke(); }); }
    else if (pv.blink > 3.25) { [-1, 1].forEach(s => { c.beginPath(); c.moveTo(s * ex - 0.2 * u, ey); c.lineTo(s * ex + 0.2 * u, ey); c.stroke(); }); }
    else { [-1, 1].forEach(s => { c.beginPath(); c.arc(s * ex, ey, 0.19 * u, 0, TAU); c.fill(); }); }
    if (sev >= 0.8 && sev < 3.5) { const k = Math.min(1, sev - 0.6) * 0.22 * u; [-1, 1].forEach(s => { c.beginPath(); c.moveTo(s * ex - s * 0.32 * u, ey - 0.5 * u - k); c.lineTo(s * ex + s * 0.28 * u, ey - 0.5 * u + k * 0.4); c.stroke(); }); }
    // 口
    const my = hy + 0.78 * u, open = (pv.ph >= 0.5 ? Math.sin((pv.ph - 0.5) * TAU) : 0) * clamp(sev, 0, 1);
    c.beginPath();
    if (sev < 0.6) { c.arc(0, my - 0.22 * u, 0.5 * u, Math.PI * 0.18, Math.PI * 0.82); c.stroke(); }
    else if (sev >= 3.5) { c.moveTo(-0.22 * u, my); c.lineTo(0.22 * u, my); c.stroke(); }
    else if (open > 0.12 || sev >= 2.5) { c.fillStyle = '#7f1d1d'; c.ellipse(0, my + 0.02 * u, 0.26 * u, 0.16 * u + 0.2 * u * Math.max(open, sev >= 2.5 ? 0.5 : 0), 0, 0, TAU); c.fill(); }
    else if (sev < 1.6) { c.moveTo(-0.3 * u, my); c.lineTo(0.3 * u, my); c.stroke(); }
    else { c.moveTo(-0.38 * u, my); c.quadraticCurveTo(-0.19 * u, my - 0.2 * u, 0, my); c.quadraticCurveTo(0.19 * u, my + 0.2 * u, 0.38 * u, my); c.stroke(); }
    // あせ
    if (sev >= 0.9 && sev < 3.6) { const k = (T * 0.7) % 1, sx = -1.25 * u, sy = hy - 0.5 * u + k * 1.3 * u; c.fillStyle = `rgba(56,189,248,${0.9 * (1 - k)})`; c.beginPath(); c.moveTo(sx, sy - 0.32 * u); c.quadraticCurveTo(sx + 0.3 * u, sy + 0.12 * u, sx, sy + 0.22 * u); c.quadraticCurveTo(sx - 0.3 * u, sy + 0.12 * u, sx, sy - 0.32 * u); c.fill(); }
    // めまいの星
    if (sev >= 2.5 && sev < 3.6) for (let i = 0; i < 3; i++) { const an = T * 2.6 + i * TAU / 3, sx = Math.cos(an) * 1.7 * u, sy = hy - 1.75 * u + Math.sin(an) * 0.35 * u; c.fillStyle = '#f59e0b'; c.beginPath(); for (let k = 0; k < 10; k++) { const rad = (k % 2 ? 0.13 : 0.3) * u, aa = k / 10 * TAU - Math.PI / 2; k ? c.lineTo(sx + Math.cos(aa) * rad, sy + Math.sin(aa) * rad) : c.moveTo(sx + Math.cos(aa) * rad, sy + Math.sin(aa) * rad); } c.closePath(); c.fill(); }
    c.restore();
    // はく息（口の位置を、体のかたむきに合わせて計算）
    const lx = 0.55 * u, ly = hy + 0.8 * u, mx = fx + lx * Math.cos(th) - ly * Math.sin(th), myw = fy + lx * Math.sin(th) + ly * Math.cos(th);
    const dirA = th - 0.12;
    for (const q of pv.puffs) {
      const d = (0.7 + q.d * 2.6) * u * q.s, an = dirA + q.a * (0.4 + q.d), x = mx + Math.cos(an) * d, y = myw + Math.sin(an) * d - q.d * 0.5 * u, rad = (0.22 + q.d * 0.5) * u * q.s;
      c.fillStyle = `rgba(255,255,255,${0.9 * q.life})`; c.strokeStyle = `rgba(100,116,139,${0.45 * q.life})`; c.lineWidth = 1; c.beginPath(); c.arc(x, y, rad, 0, TAU); c.fill(); c.stroke();
    }
    if (sev >= 1.4 && sev < 3.6 && pv.ph >= 0.5 && pv.ph < 0.85) txt('ハァ', Math.min(mx + 2.1 * u, a.x + a.w - 16), myw - 1.5 * u, Math.max(10, u * 0.95), `rgba(71,85,105,${1 - (pv.ph - 0.5) / 0.35})`, 'center');
    txt(`息：${st.breath}`, a.x + 9, a.y + 8, mobile ? 10.5 : 11, '#475569', 'left', false);
    a.after();
  }

  // ---------- ④ 植物（光合成） ----------
  const pm = { inn: [], out: [], sp: 0, glow: 0 }; let leafPts = [];
  function stepPlant(dt) {
    const m = vis.co2 / BASE.co2, rate = Math.min(11, 1.2 * (1 + 1.1 * Math.log2(Math.max(1, m))));
    pm.sp += dt * rate;
    while (pm.sp >= 1) { pm.sp--; pm.inn.push({ sx: 0.62 + R() * 0.36, sy: 0.05 + R() * 0.7, leaf: Math.floor(R() * 6), t: 0, rot: R() * TAU, bend: (R() - 0.5) * 0.3 }); }
    for (const q of pm.inn) { q.t += dt / 1.7; q.rot += dt * 2; if (q.t >= 1 && !q.done) { q.done = true; pm.glow = Math.min(1, pm.glow + 0.12); pm.out.push({ leaf: q.leaf, t: 0, dx: -0.1 - R() * 0.25, rot: R() * TAU }); } }
    pm.inn = pm.inn.filter(q => !q.done);
    for (const q of pm.out) { q.t += dt / 2.3; q.rot += dt * 1.5; }
    pm.out = pm.out.filter(q => q.t < 1); pm.glow = Math.max(0, pm.glow - dt * 0.8);
  }
  function drawPlant(r) {
    const m = mix.co2 / BASE.co2, st = plantState(m);
    const a = panel(r, '植物（光合成）', ['#dbeafe', '#ecfccb'], false, st.name, st.lv ? 1 : 0, st.msg);
    const gy = a.y + a.h - 6, px = a.x + a.w * 0.36, ph = a.h - 14, sway = Math.sin(T * 1.3) * 0.05;
    // 太陽
    const sx = a.x + 26, sy = a.y + 14; c.fillStyle = '#fde047'; c.beginPath(); c.arc(sx, sy, 9, 0, TAU); c.fill();
    c.strokeStyle = 'rgba(250,204,21,.8)'; c.lineWidth = 2; for (let k = 0; k < 8; k++) { const an = k / 8 * TAU + T * 0.3; c.beginPath(); c.moveTo(sx + Math.cos(an) * 12, sy + Math.sin(an) * 12); c.lineTo(sx + Math.cos(an) * 16, sy + Math.sin(an) * 16); c.stroke(); }
    c.strokeStyle = 'rgba(250,204,21,.35)'; c.lineWidth = 2; c.setLineDash([5, 6]); c.lineDashOffset = -T * 18; for (let k = 0; k < 3; k++) { c.beginPath(); c.moveTo(sx + 12 + k * 4, sy + 10 + k * 3); c.lineTo(px - 14 + k * 10, gy - ph * (0.55 - k * 0.12)); c.stroke(); } c.setLineDash([]);
    // 土と鉢
    c.fillStyle = '#a3e635'; c.fillRect(a.x, gy, a.w, 6);
    const pw = clamp(a.w * 0.1, 22, 36), pH = ph * 0.2; c.fillStyle = '#c2410c'; c.beginPath(); c.moveTo(px - pw / 2, gy - pH); c.lineTo(px + pw / 2, gy - pH); c.lineTo(px + pw * 0.36, gy); c.lineTo(px - pw * 0.36, gy); c.closePath(); c.fill();
    c.fillStyle = '#9a3412'; rr(px - pw * 0.56, gy - pH - 3, pw * 1.12, 6, 2); c.fill();
    // 茎と葉（ゆれる）
    const baseY = gy - pH - 2, sh = ph * 0.72, L = clamp(ph * 0.23, 12, 24) * (1 + 0.1 * pm.glow); leafPts = [];
    c.strokeStyle = '#15803d'; c.lineWidth = 3; c.lineCap = 'round'; c.beginPath(); c.moveTo(px, baseY);
    const tipX = px + sway * sh, tipY = baseY - sh; c.quadraticCurveTo(px, baseY - sh * 0.5, tipX, tipY); c.stroke();
    for (let i = 0; i < 6; i++) {
      const t = 0.22 + i * 0.145, sd = i % 2 ? 1 : -1, x = px + sway * sh * t * t, y = baseY - sh * t, an = (sd > 0 ? -0.5 : Math.PI + 0.5) + sway * 2 * sd + Math.sin(T * 1.9 + i) * 0.06;
      c.save(); c.translate(x, y); c.rotate(an);
      c.fillStyle = css(rgb([34, 150, 70], [132, 220, 80], pm.glow * 0.7)); c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(L * 0.25, -L * 0.5, L * 0.8, -L * 0.42, L, 0); c.bezierCurveTo(L * 0.8, L * 0.42, L * 0.25, L * 0.5, 0, 0); c.fill();
      c.strokeStyle = 'rgba(255,255,255,.4)'; c.lineWidth = 1; c.beginPath(); c.moveTo(L * 0.1, 0); c.lineTo(L * 0.85, 0); c.stroke(); c.restore();
      leafPts.push([x + Math.cos(an) * L * 0.6, y + Math.sin(an) * L * 0.6]);
    }
    c.fillStyle = '#16a34a'; c.beginPath(); c.ellipse(tipX, tipY - 3, 4, 7, sway, 0, TAU); c.fill();
    // 二酸化炭素が入り、酸素が出ていく
    for (const q of pm.inn) { const lp = leafPts[q.leaf], e = q.t * q.t * (3 - 2 * q.t), x0 = a.x + a.w * q.sx, y0 = a.y + a.h * q.sy; mol(lerp(x0, lp[0], e), lerp(y0, lp[1], e) + Math.sin(e * Math.PI) * q.bend * a.h, 'co2', q.rot, 2.8, Math.min(1, q.t * 5) * (q.t > 0.88 ? (1 - q.t) / 0.12 : 1)); }
    for (const q of pm.out) { const lp = leafPts[q.leaf]; mol(lp[0] + q.dx * a.w * q.t, lp[1] - q.t * ph * 0.55, 'o2', q.rot, 2.8, 1 - q.t); }
    const fs = mobile ? 10 : 10.5;
    txt('二酸化炭素をとり入れる', a.x + a.w - 8, a.y + 9, fs, '#334155', 'right', false); txt('酸素を出す', a.x + 44, a.y + 30, fs, '#b91c1c', 'left', false);
    // 材料の矢印
    const ax = a.x + a.w - 22; txt('材料', ax, gy - 12, fs, '#475569', 'center');
    for (let i = 0; i < 3; i++) arrowUp(ax, gy - 34 - i * 19 - (i < st.lv ? Math.sin(T * 4 - i) * 2 : 0), 7, i < st.lv ? '#16a34a' : 'rgba(100,116,139,.22)');
    a.after();
  }

  // ---------- ⑤ 地球の気温（温室効果） ----------
  const ev = { heat: [], sp: 0, warm: 0, L: 0.3 }; const LAY = 0.6;
  function stepEarth(dt) {
    const g = gCO2(vis.co2), pB = 0.2 + 0.72 * Math.pow(g, 0.7);
    ev.sp += dt * 3.4; while (ev.sp >= 1) { ev.sp--; ev.heat.push({ x: 0.06 + R() * 0.56, y: 0, dir: 1, ph: R() * TAU, b: 0 }); }
    for (const q of ev.heat) { const y0 = q.y; q.y += q.dir * dt * 0.4; if (q.dir > 0 && !q.b && y0 < LAY && q.y >= LAY) { if (R() < pB) { q.dir = -1; q.b = 1; } else q.b = 2; } if (q.dir < 0 && q.y <= 0) { q.dead = true; ev.warm = Math.min(1, ev.warm + 0.2); } }
    ev.heat = ev.heat.filter(q => !q.dead && q.y < 1.08); ev.warm = Math.max(0, ev.warm - dt * 0.7);
    ev.L += (thermoL(g) - ev.L) * Math.min(1, dt * 4);
  }
  function drawEarth(r) {
    const m = mix.co2 / BASE.co2, st = tempState(m), g = gCO2(vis.co2);
    const a = panel(r, '地球の気温（温室効果）', ['#1e3a8a', '#7dd3fc'], true, st.name, st.lv >= 3 ? 2 : st.lv ? 1 : 0, st.msg);
    const gy = a.y + a.h - 10, top = a.y + 4, sh = gy - top, zx = a.x + 8, zw = a.w * 0.62, Y = v => gy - v * sh;
    // 地面
    c.fillStyle = '#22c55e'; c.beginPath(); c.moveTo(a.x, gy + 16); c.lineTo(a.x, gy); c.quadraticCurveTo(a.x + a.w * 0.35, gy - 9, a.x + a.w * 0.72, gy); c.lineTo(a.x + a.w, gy + 4); c.lineTo(a.x + a.w, gy + 16); c.closePath(); c.fill();
    c.fillStyle = `rgba(239,68,68,${0.08 + 0.3 * g + 0.15 * ev.warm})`; c.fill();
    c.fillStyle = '#f8fafc'; c.fillRect(zx + zw * 0.2, gy - 15, 12, 10); c.fillStyle = '#b91c1c'; c.beginPath(); c.moveTo(zx + zw * 0.2 - 2, gy - 15); c.lineTo(zx + zw * 0.2 + 6, gy - 22); c.lineTo(zx + zw * 0.2 + 14, gy - 15); c.fill();
    c.fillStyle = '#166534'; [0.55, 0.64].forEach(k => { c.beginPath(); c.moveTo(zx + zw * k - 6, gy - 5); c.lineTo(zx + zw * k, gy - 20); c.lineTo(zx + zw * k + 6, gy - 5); c.fill(); });
    // 二酸化炭素の層（増えると厚くなる）
    const ly = Y(LAY), th = 5 + 22 * g;
    c.fillStyle = `rgba(251,146,60,${0.22 + 0.5 * g})`; c.beginPath(); c.moveTo(zx, ly + th / 2);
    for (let k = 0; k <= 20; k++) c.lineTo(zx + zw * k / 20, ly - th / 2 + Math.sin(k * 0.9 + T * 0.8) * 2);
    for (let k = 20; k >= 0; k--) c.lineTo(zx + zw * k / 20, ly + th / 2 + Math.sin(k * 0.7 - T * 0.6) * 2); c.closePath(); c.fill();
    const nm = 2 + Math.round(13 * g); for (let i = 0; i < nm; i++) { const xx = zx + ((i * 0.173 + T * 0.012 * (1 + (i % 3))) % 1) * zw; mol(xx, ly + Math.sin(i * 2.4 + T) * th * 0.3, 'co2', i + T * 0.5, 2.3, 0.95); }
    // 日光
    c.strokeStyle = 'rgba(253,224,71,.85)'; c.lineWidth = 2; c.setLineDash([6, 6]); c.lineDashOffset = -T * 26;
    [0.1, 0.24].forEach(k => { c.beginPath(); c.moveTo(zx + zw * k - 14, top); c.lineTo(zx + zw * k + 8, gy - 4); c.stroke(); }); c.setLineDash([]);
    // 熱（地面から上へ。層ではね返ると赤く）
    for (const q of ev.heat) {
      const x = zx + q.x * zw + Math.sin(q.y * 14 + q.ph) * 3, y = Y(q.y), col = q.b === 1 ? '#dc2626' : '#fb923c', al = q.y > 0.9 ? Math.max(0, (1.08 - q.y) / 0.18) : 1;
      c.globalAlpha = al; c.strokeStyle = col; c.fillStyle = col; c.lineWidth = 2; c.beginPath();
      for (let k = 0; k <= 6; k++) { const yy = y + q.dir * k * 2.4, xx = zx + q.x * zw + Math.sin((q.y - q.dir * k * 2.4 / sh) * 14 + q.ph) * 3; k ? c.lineTo(xx, yy) : c.moveTo(xx, yy); } c.stroke();
      c.beginPath(); c.moveTo(x, y - q.dir * 5); c.lineTo(x - 3.5, y + q.dir * 1); c.lineTo(x + 3.5, y + q.dir * 1); c.closePath(); c.fill(); c.globalAlpha = 1;
    }
    const fs = mobile ? 10 : 10.5;
    txt('日光', zx + 2, top + 22, fs, '#fef08a', 'left'); txt('にげる熱', zx + zw * 0.5, top + 8, fs, '#fed7aa', 'left'); txt('はね返る熱', zx + zw * 0.5, ly + th / 2 + 12, fs, '#fecaca', 'left');
    // 温度計（数字は「2倍」のときだけ）
    const tx = a.x + a.w - 34, tb = gy - 12, tt = top + 22, tl = tb - tt, lv = tb - tl * ev.L;
    c.fillStyle = 'rgba(255,255,255,.92)'; rr(tx - 5, tt - 6, 10, tl + 8, 5); c.fill(); c.beginPath(); c.arc(tx, tb + 5, 10, 0, TAU); c.fill();
    c.fillStyle = '#ef4444'; c.beginPath(); c.arc(tx, tb + 5, 7, 0, TAU); c.fill(); rr(tx - 2.5, lv, 5, tb - lv + 4, 2.5); c.fill();
    const y0 = tb - tl * 0.3, y2 = tb - tl * thermoL(gCO2(BASE.co2 * 2)), near = st.lv === 2;
    c.strokeStyle = '#fff'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(tx - 13, y0); c.lineTo(tx - 6, y0); c.moveTo(tx - 13, y2); c.lineTo(tx - 6, y2); c.stroke();
    txt('ふだん', tx - 16, y0, fs, '#fff', 'right'); txt('2倍：約＋3℃', tx - 16, y2, near ? fs + 1 : fs, near ? '#fde047' : '#e2e8f0', 'right');
    txt('（IPCC）', tx - 16, y2 - (fs + 2), fs - 1, near ? '#fde047' : '#cbd5e1', 'right', false);
    for (let i = 0; i < Math.min(3, st.lv >= 4 ? 3 : st.lv >= 3 ? 2 : st.lv >= 1 ? 1 : 0); i++) arrowUp(tx + 17, tb - 22 - i * 19 - Math.sin(T * 4 - i) * 2, 6.5, '#fde047');
    a.after();
  }

  // ---------- 全体をかく ----------
  function draw() {
    if (!size()) return;
    c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, W, Hc);
    c.fillStyle = '#eef2f7'; c.fillRect(0, 0, W, Hc);
    drawBox(RC.box); drawFire(RC.fire); drawPerson(RC.person); drawPlant(RC.plant); drawEarth(RC.earth);
    c.globalAlpha = 1;
  }

  // ---------- 数字とカード ----------
  const fmtX = m => '×' + (m >= 100 ? m.toFixed(0) : m >= 10 ? m.toFixed(1) : m.toFixed(2));
  const fmtP = v => v >= 10 ? v.toFixed(1) + '%' : v >= 1 ? v.toFixed(2) + '%' : v.toFixed(3).replace(/0$/, '') + '%';
  const ppm = v => Math.round(v * 10000).toLocaleString('ja-JP') + 'ppm';
  const co2Txt = v => v < 1 ? `${ppm(v)}（${fmtP(v)}）` : `${fmtP(v)}（${ppm(v)}）`;
  let lastUI = 0;
  function ui(force) {
    const now = performance.now(); if (!force && now - lastUI < 90) return; lastUI = now;
    const bar = $('ksBar').children;
    KEYS.forEach((k, i) => { bar[i].style.width = mix[k] + '%'; bar[i].textContent = mix[k] >= 12 ? `${JP[k]} ${mix[k].toFixed(1)}%` : ''; });
    $('ksLegend').innerHTML = KEYS.map(k => `<span><i style="background:${COL[k]}"></i>${JP[k]} ${k === 'co2' ? co2Txt(mix.co2) : fmtP(mix[k])}</span>`).join('');
    $('vO2').textContent = `${fmtX(mult('o2'))}（${mix.o2.toFixed(1)}%）`;
    $('vCO2').textContent = `${fmtX(mult('co2'))}（${mix.co2 < 1 ? ppm(mix.co2) : fmtP(mix.co2)}）`;
    $('vN2').textContent = `${fmtX(mult('n2'))}（${mix.n2.toFixed(1)}%）`;
    const f = fireState(mix.o2), p = personState(mix.o2, mix.co2), t = tempState(mult('co2')), pl = plantState(mult('co2'));
    const card = (id, name, msg, w) => { const el = $(id); el.className = w ? 'w' + w : ''; el.children[1].textContent = name; el.children[2].textContent = msg; };
    card('cFire', f.name, f.msg + `（酸素 ${mix.o2.toFixed(1)}%）`, f.lv === 0 ? 3 : f.lv === 5 ? 2 : f.lv === 3 ? 0 : 1);
    card('cPer', p.name, p.msg + (p.cause === 'o2' ? `（酸素 ${mix.o2.toFixed(1)}%）` : p.cause === 'co2' ? `（二酸化炭素 ${mix.co2 < 1 ? ppm(mix.co2) : fmtP(mix.co2)}）` : ''), p.lv >= 4 ? 3 : p.lv >= 2 ? 2 : p.lv > 0 ? 1 : 0);
    card('cTemp', t.name, t.lv === 2 ? '二酸化炭素が2倍になって長い時間がたつと、世界の平均気温は約3℃（2.5〜4℃）上がると評価されています（IPCC）。' : t.msg + (t.lv ? '地球全体の空気がこの濃度になったときの向きです' + (t.lv > 2 ? '（数値は出していません）。' : '。') : ''), t.lv >= 3 ? 2 : t.lv ? 1 : 0);
    card('cPlant', pl.name, pl.msg + (pl.lv ? '実際の育ち方は、光・水・養分でも変わります。' : ''), 0);
    $('ksTable').innerHTML = KEYS.map(k => `<tr><td><i style="display:inline-block;width:10px;height:10px;border-radius:3px;background:${COL[k]};margin-right:6px"></i>${JP[k]}</td><td>${k === 'co2' ? co2Txt(mix.co2) : fmtP(mix[k])}</td><td>${k === 'co2' ? '400ppm（0.04%）' : '約' + BASE[k] + '%'}</td><td>${k === 'ar' ? '×1.00（変えていません）' : fmtX(mult(k))}</td></tr>`).join('')
      + `<tr><td><b>合計</b></td><td><b>${(mix.n2 + mix.o2 + mix.ar + mix.co2).toFixed(2)}%</b></td><td>100%</td><td></td></tr>`;
    document.querySelectorAll('#ksPresets button').forEach(b => b.classList.toggle('on', b.dataset.k === curPreset));
  }
  function syncSliders() {
    $('kO2').value = Math.round(mult('o2') * 100); $('kCO2').value = (100 * Math.log(mult('co2')) / Math.log(CO2MAX)).toFixed(1); $('kN2').value = (mult('n2') * 100).toFixed(1);
  }

  // ---------- 操作 ----------
  const PRE = {
    now: ['🌍 いまの空気', { co2: 1, o2: 1 }],
    o2x2: ['🔥 酸素2倍', { co2: 1, o2: 2 }],
    o2half: ['😵 酸素半分', { co2: 1, o2: 0.5 }],
    shouka: ['🕯 火が消える空気（酸素15%）', { co2: 1, o2: 15 / BASE.o2 }],
    kanki: ['🪟 換気の目安（1,000ppm）', { co2: 2.5, o2: 1 }],
    co2x2: ['🌡 二酸化炭素2倍', { co2: 2, o2: 1 }],
    co2x100: ['🏭 二酸化炭素100倍', { co2: 100, o2: 1 }],
  };
  function stopDemo(keep) { if (!demo) return; demo = false; if (!keep) { setO2(1); syncSliders(); ui(true); } const b = $('ksDemo'); b.classList.remove('on'); b.textContent = '▶ 自動デモ'; }
  function startDemo() { demo = true; demoT = 0; curPreset = ''; setCO2(1); const b = $('ksDemo'); b.classList.add('on'); b.textContent = '▶ 自動デモ中（さわると止まります）'; }
  function applySet(o) { if (o.co2 != null) setCO2(o.co2); if (o.o2 != null) setO2(o.o2); if (o.n2 != null) setN2(o.n2); syncSliders(); ui(true); }
  function preset(k) { if (!PRE[k]) return; stopDemo(true); curPreset = k; applySet(PRE[k][1]); }
  $('ksPresets').innerHTML = Object.keys(PRE).map(k => `<button type="button" data-k="${k}">${PRE[k][0]}</button>`).join('');
  $('ksPresets').addEventListener('click', e => { const b = e.target.closest('button'); if (b) preset(b.dataset.k); });
  const onSl = (id, fn) => { const el = $(id); el.addEventListener('input', () => { const v = el.value; stopDemo(id === 'kO2'); el.value = v; curPreset = ''; fn(+el.value); const keep = el.value; syncSliders(); el.value = keep; ui(true); }); el.addEventListener('change', syncSliders); };
  onSl('kO2', v => setO2(v / 100)); onSl('kCO2', v => setCO2(Math.pow(CO2MAX, v / 100))); onSl('kN2', v => setN2(v / 100));
  $('ksDemo').addEventListener('click', e => { e.stopPropagation(); demo ? stopDemo() : startDemo(); });
  cv.addEventListener('pointerdown', e => {
    stopDemo(); if (!boxIn) return;
    const rc = cv.getBoundingClientRect(), x = e.clientX - rc.left, y = e.clientY - rc.top, nx = (x - boxIn.x) / boxIn.w, ny = (y - boxIn.y) / boxIn.h;
    if (nx < -0.05 || nx > 1.05 || ny < -0.05 || ny > 1.05) return;
    for (const p of parts) { const dx = p.x - nx, dy = p.y - ny, d = Math.hypot(dx, dy); if (d < 0.3) { const k = (0.3 - d) * 4 / (d + 0.02); p.vx += dx * k; p.vy += dy * k; p.pop = Math.max(p.pop, 0.6); } }
  });

  // ---------- シェア ----------
  function shareText() { const f = fireState(mix.o2), p = personState(mix.o2, mix.co2); return `空気の成分を変えてみたら…酸素${mix.o2.toFixed(1)}%（${fmtX(mult('o2'))}）・二酸化炭素${mix.co2 < 1 ? ppm(mix.co2) : fmtP(mix.co2)}（${fmtX(mult('co2'))}）で、ろうそくの火は「${f.name}」、人は「${p.name}」になりました。`; }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { const b = $('copyBtn'); try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); b.textContent = 'コピーしました'; } catch (e) { b.textContent = 'コピーできませんでした'; } setTimeout(() => { b.textContent = '結果をコピー'; }, 1800); });

  // ---------- 動かす ----------
  function step(dt) {
    T += dt;
    if (demo) { demoT += dt; const s = Math.sin(demoT * 0.42); setO2(s >= 0 ? 1 + 0.9 * s : 1 + 0.42 * s); }
    const k = Math.min(1, dt * 6); KEYS.forEach(q => { vis[q] += (mix[q] - vis[q]) * k; });
    stepBox(dt); stepFire(dt); stepPerson(dt); stepPlant(dt); stepEarth(dt);
  }
  let tPrev = performance.now();
  function loop(now) {
    const dt = Math.min(0.05, (now - tPrev) / 1000); tPrev = now;
    step(dt); if (demo) { syncSliders(); ui(false); }
    draw(); requestAnimationFrame(loop);
  }
  function fitTop() { const h = document.querySelector('.site-header'); if (h) document.documentElement.style.setProperty('--ks-top', h.offsetHeight + 'px'); }
  fitTop(); window.addEventListener('resize', fitTop);
  syncSliders(); ui(true);
  requestAnimationFrame(loop);

  // ---------- テスト用（裏のタブでは requestAnimationFrame が止まるため） ----------
  window.__t = {
    step(sec) { let left = Math.max(0, +sec || 0), n = 0; while (left > 1e-9 && n < 6000) { const d = Math.min(1 / 60, left); step(d); left -= d; n++; } syncSliders(); ui(true); draw(); return this.s; },
    set(o) { stopDemo(true); curPreset = ''; applySet(o || {}); draw(); return this.s; },
    preset(k) { preset(k); draw(); return this.s; },
    demo(on) { on ? startDemo() : stopDemo(); },
    get s() {
      const f = fireState(mix.o2), p = personState(mix.o2, mix.co2), t = tempState(mult('co2')), pl = plantState(mult('co2')), n = counts();
      const nums = [mix.n2, mix.o2, mix.ar, mix.co2, vis.n2, vis.o2, vis.co2, fv.I, fv.amt, pv.sev, pv.lie, pv.ph, ev.L, T];
      return { n2: mix.n2, o2: mix.o2, ar: mix.ar, co2: mix.co2, co2ppm: Math.round(mix.co2 * 10000), sum: +(mix.n2 + mix.o2 + mix.ar + mix.co2).toFixed(9),
        mult: { n2: mult('n2'), o2: mult('o2'), co2: mult('co2') }, particles: n,
        fire: { lv: f.lv, name: f.name, lit: fv.lit, size: +fv.I.toFixed(3) }, person: { lv: p.lv, name: p.name, cause: p.cause, breath: p.breath, lying: pv.lie > 0.5 },
        temp: { lv: t.lv, name: t.name }, plant: { lv: pl.lv, name: pl.name }, demo, mobile, W, H: Hc,
        nan: nums.some(v => !Number.isFinite(v)) || parts.some(q => !Number.isFinite(q.x + q.y)) };
    }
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
    <p class="ks-note">⚠️ {esc(NOTE)}</p>
    <p class="ks-req">{esc(REQ)}</p>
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
