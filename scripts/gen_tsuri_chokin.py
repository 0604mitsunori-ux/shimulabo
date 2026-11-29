# -*- coding: utf-8 -*-
"""釣りをやめたらいくら貯まる？（2026-11-29・リクエスト「釣りをやめたら」）— sims/tsuri-chokin/index.html を書き出す（冪等）。
   使い方: python -X utf8 scripts/gen_tsuri_chokin.py   ※フッターリンク込みで書き出す。
   gen_gecen_chokin.py の釣り版。部品はこのファイルの中に持つ（gecen 側は import しない）。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "tsuri-chokin"
NAME = "釣りをやめたらいくら貯まる？シミュレーター"
TITLE = "釣りをやめたらいくら貯まる？｜えさ・乗船料・交通費・道具代から1年・10年の金額と時間をシミュレーション｜シミュラボ"
DESC = ("釣りの種類、1回にかかるお金（えさ・仕かけ、入場料や乗船料、交通費、飲食）、年間の道具代、行く回数を入れると、"
        "全部やめたとき・半分にしたとき・月◯回までにしたときに1年・10年で浮くお金と時間を計算。釣った魚の分も引けます。"
        "クーラーボックスにコインがたまっていくアニメ、積み立てに回した場合の目安つき。")
OG_T = "釣りをやめたらいくら貯まる？ 1年・10年の金額と時間シミュレーター"
OG_D = "1回の費用・道具代・回数から、釣りにかけているお金と、回数を減らしたときに浮くお金・時間を計算。釣った魚の分も引けます。"
LEAD = ("釣りの種類と1回にかかるお金、行く回数を入れると、1年・10年でいくら使っているか、回数を減らすといくら浮くかを計算します。"
        "釣った魚の分も引けるので、趣味にかけているお金と時間を落ち着いて知るための道具として使ってください。")
NOTE = "金額は入力した値からの計算です。プリセットの金額は一例で、地域や釣り方で大きく変わります。"

FAQ = [
    ("釣りをやめると、1年でどれくらい浮きますか？", "行く回数と1回の費用で大きく変わります。計算の例として、月2回・1回あたり4,000円・年間の道具代15,000円なら、4,000円×24回＋15,000円＝111,000円です。これはあくまで計算の例なので、自分の金額と回数を入れて確かめてください。"),
    ("全部やめるつもりはありません。減らすだけでも計算できますか？", "できます。「半分にする」「月◯回までにする」を選ぶと、減らした分だけが浮く計算になります。このページは「やめたほうがいい」と言うためのものではなく、趣味にいくら使っているかを知り、続けるなら回数や行き先を見直す目安にするためのものです。"),
    ("「釣った魚の分」には何を入れればいいですか？", "その日に持ち帰った魚を、お店で買ったらいくらになるかを、だいたいの金額で入れてください。その金額を1回の費用から引いて計算します。持ち帰らない釣り（キャッチ＆リリース）なら0円のままでかまいません。"),
    ("積み立てに回した場合の金額は本当にそうなりますか？", "浮いたお金を毎月同じ額ずつ積み立て、年利が一定のまま毎月複利で増えると仮定した計算です。実際の運用では値上がりも値下がりもあり、元本を下回ることもあります。将来の金額を約束するものではありません。"),
]
REL = [("gecen-chokin", "🕹️", "ゲーセンをやめたらいくら貯まる？シミュレーター"), ("subsc", "💳", "サブスク墓場シミュレーター"), ("kaigi-cost", "🪑", "会議コストシミュレーター")]

ARTICLE = """
<h2>計算のしかた</h2>
<p>1回の費用（えさ・仕かけ＋入場料や乗船料・遊漁券＋交通費＋飲食・氷）から「釣った魚の分」を引き、1年に行く回数をかけて、年間の道具代を足したものが<b>1年の費用</b>です。</p>
<p style="text-align:center;font-weight:800;">1年の費用 ＝（1回の費用 − 釣った魚の分）× 1年の回数 ＋ 年間の道具代</p>
<ul>
<li><b>全部やめる</b>：1年の費用がまるごと浮く</li>
<li><b>半分にする</b>：行く回数を半分にした分が浮く</li>
<li><b>月◯回までにする</b>：いまの回数から、その回数を引いた分が浮く</li>
</ul>
<p>回数を減らしたときは、道具代も同じ割合で減ると仮定しています（回数が半分なら道具代も半分）。道具は回数に関係なく買うという人は、道具代を0円にして、1回の費用の分だけで見てください。1年の回数は、月1回＝12回、週1回＝52回として数えています。</p>

<h2>釣りにかかるお金の内訳</h2>
<p>釣りのお金は、行くたびにかかるものと、年に何度かまとめてかかるものに分かれます。</p>
<ul>
<li><b>えさ・仕かけ</b>：えさ、針、糸、おもり、ルアーなど。なくしたり切れたりして、毎回少しずつ減っていきます。</li>
<li><b>入場料・乗船料・遊漁券</b>：海釣り公園や管理釣り場の入場料、船の乗船料、川や湖の遊漁券。釣り方によって金額の差がいちばん大きいところです。</li>
<li><b>交通費</b>：ガソリン代、高速料金、駐車場。釣り場が遠いほど増えます。</li>
<li><b>飲食・氷</b>：飲み物、弁当、魚を冷やす氷など。</li>
<li><b>道具代</b>：さお、リール、ウェア、クーラーボックスなどの買い足しや買い替え。1回ごとには見えにくいので、1年分をまとめて入れます。</li>
</ul>
<p>結果の下の「いま釣りにかけているお金」で、どの項目が大きいかを棒の長さで見られます。プリセットの金額は入力を始めやすくするための一例です。レシートや家計簿を見ながら、自分の数字に入れ替えてください。</p>

<h2>回数と1回の費用、どちらを見直すと効く？</h2>
<p>1年の費用は「1回の費用 × 回数」が中心なので、どちらを変えても同じ割合で変わります。ただし、動かしやすさはちがいます。</p>
<p>計算の例として、月2回・1回4,000円（うち交通費1,500円）の場合を考えます。回数を月1回にすると、4,000円×12回＝48,000円が浮きます。回数はそのままで、近い釣り場にしたり、だれかと車に乗り合わせたりして交通費を1,500円から1,000円にすると、500円×24回＝12,000円が浮きます。</p>
<p>回数を減らすと金額は大きく動きますが、楽しみの回数も減ります。1回の費用を見直す方法は、金額は小さくても、行く回数を守れます。このシミュレーターで内訳の金額を1つずつ変えて、どこを動かすと自分に合うかを試してみてください。</p>

<h2>積み立てると、の計算のしかた（複利の式）</h2>
<p>浮いたお金を12で割った額を毎月積み立て、年利が一定のまま毎月複利で増えると仮定しています。</p>
<p style="text-align:center;font-weight:800;">将来の金額 ＝ 毎月の積立額 ×（（1 ＋ 月利）<sup>月数</sup> − 1）÷ 月利</p>
<p>月利は「年利÷12」、月数は「年数×12」です。年利0%のときは、毎月の積立額×月数（ただ貯めた額）になります。計算の例として、毎月1万円を年利3%で10年積み立てると、月利は0.25%、月数は120で、およそ139万7,000円（積み立てた元本は120万円）です。実際の運用では値動きがあり、この金額を約束するものではありません。</p>

<h2>お金以外の価値も合わせて考えよう</h2>
<p>このページで出るのは、お金と時間だけです。釣りには、数字にしにくい価値もあります。</p>
<ul>
<li><b>楽しみ</b>：海や川で過ごす時間、当たりを待つ時間、釣れたときのうれしさ。</li>
<li><b>魚</b>：自分で釣った魚を食べる楽しみ。金額にできる分は「釣った魚の分」に入れられます。</li>
<li><b>人とのつながり</b>：家族や友だちと出かける時間、釣り場での会話。</li>
</ul>
<p>出てきた金額を見て「これだけの価値がある」と思えるなら、それも1つの答えです。「思ったより多い」と感じたら、回数や行き先、道具の買い方を見直す目安にしてください。</p>
"""

STAGE = r"""
<style>
.tc-seg{display:flex;flex-wrap:wrap;gap:6px;}
.tc-seg button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 14px;font:inherit;font-size:13px;font-weight:700;cursor:pointer;color:inherit;}
.tc-seg button.on{background:#0e7490;border-color:#0e7490;color:#fff;}
.tc-costs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 12px;margin:12px 0 4px;}
.tc-costs .field{margin:0;min-width:0;}
.tc-costs input{width:100%;min-width:0;box-sizing:border-box;}
.tc-per{margin:10px 0 0;padding:10px 12px;border-radius:12px;background:#ecfeff;font-size:13px;font-weight:700;color:#155e75;}
.tc-per b{font-size:17px;font-variant-numeric:tabular-nums;}
#tcStageWrap{position:relative;border-radius:16px;overflow:hidden;background:linear-gradient(180deg,#7dd3fc,#0284c7);}
#tcCv{display:block;width:100%;height:400px;touch-action:manipulation;cursor:pointer;}
.tc-playrow{text-align:center;margin-top:10px;}
.tc-play{border:0;border-radius:999px;background:#facc15;color:#422006;font:inherit;font-weight:900;font-size:14px;padding:11px 24px;cursor:pointer;box-shadow:0 4px 12px rgba(0,0,0,.15);}
.tc-tbl{width:100%;border-collapse:collapse;margin-top:14px;font-variant-numeric:tabular-nums;}
.tc-tbl th,.tc-tbl td{padding:9px 6px;text-align:right;border-bottom:1px solid var(--line);font-size:14px;}
.tc-tbl th{font-size:11.5px;color:var(--ink-2);font-weight:700;}
.tc-tbl th:first-child,.tc-tbl td:first-child{text-align:left;font-weight:800;white-space:nowrap;}
.tc-tbl td b{font-size:17px;color:#0e7490;}
.tc-tbl td.g b{color:#047857;}
.tc-time{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:10px;}
.tc-time div{background:#ecfeff;border-radius:12px;padding:10px 6px;text-align:center;min-width:0;}
.tc-time b{display:block;font-size:19px;color:#0e7490;font-variant-numeric:tabular-nums;}
.tc-time span{font-size:11.5px;color:var(--ink-2);font-weight:700;}
.tc-brk{margin-top:10px;}
.tc-brk .r{display:grid;grid-template-columns:8.5em 1fr 6.5em;gap:8px;align-items:center;font-size:12.5px;padding:4px 0;}
.tc-brk .r .n{font-weight:700;min-width:0;}
.tc-brk .r .bar{height:10px;border-radius:999px;background:#e2e8f0;overflow:hidden;min-width:0;}
.tc-brk .r .bar i{display:block;height:100%;border-radius:999px;background:#0e7490;}
.tc-brk .r.fish .bar i{background:#f59e0b;}
.tc-brk .r .v{text-align:right;font-weight:800;font-variant-numeric:tabular-nums;}
.tc-conv{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:8px;margin-top:10px;}
.tc-conv div{border:1px solid var(--line);border-radius:12px;padding:10px 6px;text-align:center;background:#fff;min-width:0;}
.tc-conv .e{font-size:26px;}
.tc-conv b{display:block;font-size:18px;color:#0f172a;}
.tc-conv small{color:var(--ink-2);font-size:11px;}
.tc-note{font-size:12px;color:var(--ink-2);margin-top:8px;}
@media (max-width:520px){#tcCv{height:350px;} .tc-seg button{padding:8px 11px;font-size:12.5px;} .tc-conv{grid-template-columns:repeat(2,minmax(0,1fr));} .tc-brk .r{grid-template-columns:7em 1fr 5.8em;font-size:12px;} .tc-tbl th,.tc-tbl td{font-size:13px;padding:8px 3px;} .tc-tbl td b{font-size:15px;}}
</style>
"""

BODY = r"""
  <section class="panel">
    <h2 style="margin:0 0 6px;font-size:18px;">① 釣りの種類と、1回にかかるお金</h2>
    <p class="tc-note" style="margin:0 0 10px;">種類を選ぶと、金額と時間に例の値が入ります。入った値は一例なので、自分の金額に書きかえてください。</p>
    <div class="field"><div class="tc-seg" id="tcPreset"></div></div>
    <div class="tc-costs">
      <div class="field"><label>えさ・仕かけ <span class="hint">（円）</span></label><input type="number" id="tcBait" value="0" min="0" step="100" inputmode="numeric"></div>
      <div class="field"><label>入場料・乗船料・遊漁券 <span class="hint">（円）</span></label><input type="number" id="tcFee" value="0" min="0" step="100" inputmode="numeric"></div>
      <div class="field"><label>交通費 <span class="hint">（ガソリン・高速・駐車場）</span></label><input type="number" id="tcTrans" value="0" min="0" step="100" inputmode="numeric"></div>
      <div class="field"><label>飲食・氷など <span class="hint">（円）</span></label><input type="number" id="tcFood" value="0" min="0" step="100" inputmode="numeric"></div>
    </div>
    <p class="tc-per">1回の費用：<b id="tcPerV">0</b> 円</p>
    <div class="field" style="margin-top:14px;"><label>年間の道具代 <span class="hint">（さお・リール・ウェア・クーラーなどの買い足し／円）</span></label><input type="number" id="tcGear" value="0" min="0" step="1000" inputmode="numeric"></div>
    <div class="field"><label>釣った魚の分 <span class="hint">（任意・1回あたり。買ったらいくら分か／円）</span></label><input type="number" id="tcFish" value="0" min="0" step="100" inputmode="numeric"></div>
    <h2 style="margin:10px 0 10px;font-size:18px;">② 行く回数と、1回にかかる時間</h2>
    <div class="field"><div class="tc-seg" id="tcFreq"></div></div>
    <div class="field"><label>1回にかかる時間 <span class="hint">（移動こみ・<b id="tcHourV">6</b> 時間）</span></label><input type="range" id="tcHour" min="1" max="16" step="0.5" value="6"></div>
    <h2 style="margin:10px 0 10px;font-size:18px;">③ どうしたときの金額を見る？</h2>
    <div class="field"><div class="tc-seg" id="tcMode"></div></div>
    <div class="field" id="tcCapF" style="display:none"><label>月に何回までにする？ <span class="hint">（<b id="tcCapV">1</b> 回）</span></label><input type="range" id="tcCap" min="0" max="8" step="1" value="1"></div>
    <div class="row">
      <div class="field"><label>積み立てに回したときの年利 <span class="hint">（<b id="tcRateV">0</b> %・目安）</span></label><input type="range" id="tcRate" min="0" max="5" step="0.5" value="0"></div>
      <div class="field"><label>年数 <span class="hint">（<b id="tcYearsV">10</b> 年）</span></label><input type="range" id="tcYears" min="1" max="30" step="1" value="10"></div>
    </div>
  </section>

  <section class="panel" id="resultPanel">
    <div id="tcStageWrap"><canvas id="tcCv" aria-label="堤防のクーラーボックスにコインがたまっていくアニメーション"></canvas></div>
    <div class="tc-playrow"><button class="tc-play" id="tcPlay" type="button">▶ 10年分ためてみる</button></div>
    <div class="result" style="margin-top:14px;">
      <div class="label" id="tcBigL">1年で浮くお金</div>
      <div class="big"><span id="tcBig">0</span><small> 円</small></div>
      <div class="sub" id="tcSub">—</div>
    </div>
    <table class="tc-tbl"><thead><tr><th>期間</th><th>ためるだけ</th><th id="tcTh">積み立てた場合</th></tr></thead><tbody id="tcTbl"></tbody></table>
    <p class="tc-note" id="tcInv"></p>
    <h3 style="margin:18px 0 0;font-size:16px;">浮く時間</h3>
    <div class="tc-time"><div><b id="tcT1">0</b><span>1年で</span></div><div><b id="tcTN">0</b><span id="tcTNL">10年で</span></div></div>
    <h3 style="margin:18px 0 0;font-size:16px;">いま釣りにかけているお金 <small style="font-weight:600;color:var(--ink-2);font-size:12px;">（1年・入力した値から）</small></h3>
    <div class="tc-brk" id="tcBrk"></div>
    <h3 style="margin:18px 0 0;font-size:16px;">1年で浮くお金は、何に使える？ <small style="font-weight:600;color:var(--ink-2);font-size:12px;">（金額は例）</small></h3>
    <div class="tc-conv" id="tcConv"></div>
    <p class="tc-note">※ __NOTE__</p>
    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
""".replace("__NOTE__", NOTE)

JS = r"""
(() => {
  const $ = id => document.getElementById(id);
  const yen = n => Math.round(n).toLocaleString();
  const man = n => n >= 10000 ? (n / 10000).toFixed(n >= 1e6 ? 0 : 1).replace(/\.0$/, '') + '万' : yen(n);
  // プリセットの金額は「一例」。[キー, 表示名, えさ・仕かけ, 入場料など, 交通費, 飲食・氷, 年間の道具代, 1回の時間]
  const PRESETS = [['teibo', '堤防・海釣り公園', 1200, 500, 1500, 800, 15000, 6], ['kanri', '管理釣り場（釣り堀）', 500, 4000, 1500, 800, 10000, 5],
                   ['fune', '船釣り', 2000, 10000, 3000, 1500, 30000, 10], ['keiryu', '渓流・川', 800, 1500, 3000, 800, 20000, 8], ['lure', '湖・池のルアー釣り', 1500, 0, 2000, 800, 30000, 6]];
  const FREQ = [['月1回', 12], ['月2回', 24], ['月3回', 36], ['週1回', 52], ['週2回', 104]];
  const MODES = [['all', '全部やめる'], ['half', '半分にする'], ['cap', '月◯回までにする']];
  const CONV = [['🚄', '国内1泊旅行', 30000, '回'], ['🍽️', '家族での外食', 5000, '回'], ['🎬', '映画', 2000, '回'], ['📚', '本', 1500, '冊'], ['🐟', 'お店の刺身', 1000, 'パック']];
  const COSTS = [['tcBait', 'えさ・仕かけ'], ['tcFee', '入場料・乗船料など'], ['tcTrans', '交通費'], ['tcFood', '飲食・氷など']];
  const st = { preset: 0, freq: 1, mode: 'all' };
  const num = id => Math.max(0, +$(id).value || 0);
  function seg(id, items, cur, cb) { const box = $(id); box.innerHTML = items.map((it, i) => `<button type="button" data-i="${i}" class="${i === cur ? 'on' : ''}">${it}</button>`).join('');
    const sel = (i, quiet) => { box.querySelectorAll('button').forEach((b, k) => b.classList.toggle('on', k === i)); cb(i); if (!quiet) calc(); };
    box.querySelectorAll('button').forEach(b => b.addEventListener('click', () => sel(+b.dataset.i))); return sel; }
  function applyPreset(i) { const p = PRESETS[i]; st.preset = i; $('tcBait').value = p[2]; $('tcFee').value = p[3]; $('tcTrans').value = p[4]; $('tcFood').value = p[5]; $('tcGear').value = p[6]; $('tcHour').value = p[7]; }
  const selPreset = seg('tcPreset', PRESETS.map(p => p[1]), 0, applyPreset);
  const selFreq = seg('tcFreq', FREQ.map(f => f[0]), st.freq, i => st.freq = i);
  const selMode = seg('tcMode', MODES.map(m => m[1]), 0, i => { st.mode = MODES[i][0]; $('tcCapF').style.display = st.mode === 'cap' ? '' : 'none'; });
  ['tcBait', 'tcFee', 'tcTrans', 'tcFood', 'tcGear', 'tcFish', 'tcHour', 'tcCap', 'tcRate', 'tcYears'].forEach(id => $(id).addEventListener('input', () => calc()));
  let R = null;
  function fv(m, months, r) { if (!r) return m * months; const i = r / 100 / 12; return m * ((Math.pow(1 + i, months) - 1) / i); }
  const hd = h => `${yen(h)}時間<small style="display:block;font-size:11.5px;font-weight:700;color:#155e75;">まる${(h / 24).toFixed(1)}日分</small>`;
  function calc() {
    const parts = COSTS.map(c => num(c[0])), per = parts.reduce((a, b) => a + b, 0), fish = num('tcFish'), gear = num('tcGear'), net = per - fish;
    const visitsY = FREQ[st.freq][1], hours = +$('tcHour').value, cap = +$('tcCap').value, rate = +$('tcRate').value, years = +$('tcYears').value;
    $('tcHourV').textContent = hours; $('tcCapV').textContent = cap; $('tcRateV').textContent = rate; $('tcYearsV').textContent = years; $('tcPerV').textContent = yen(per);
    const annual = net * visitsY + gear;
    const cutY = st.mode === 'all' ? visitsY : st.mode === 'half' ? visitsY / 2 : Math.max(0, visitsY - cap * 12);
    const ratio = cutY / visitsY, save = Math.max(0, annual * ratio), m = save / 12, hours1 = hours * cutY;
    R = { per, fish, net, gear, visitsY, cutY, ratio, annual, save, m, rate, years, hours, hours1, hoursN: hours1 * years,
          save10: save * 10, saveN: save * years, inv1: fv(m, 12, rate), inv10: fv(m, 120, rate), invN: fv(m, years * 12, rate) };
    M = years * 12; speed = M / Math.min(12, Math.max(3, M / 15));
    // 大きい数字
    $('tcBigL').textContent = '1年で浮くお金（' + (st.mode === 'all' ? '全部やめた場合' : st.mode === 'half' ? '半分にした場合' : '月' + cap + '回までにした場合') + '）';
    $('tcBig').textContent = yen(save);
    const base = `いまの1年の費用は ${yen(annual)}円（（1回 ${yen(per)}円${fish ? ' − 魚の分 ' + yen(fish) + '円' : ''}）× 年${visitsY}回 ＋ 道具代 ${yen(gear)}円）。`;
    $('tcSub').textContent = annual <= 0 ? (per + gear > 0 ? '釣った魚の分が費用を上回っているので、やめても浮くお金は0円の計算です。' : '金額を入れると、ここに結果が出ます。')
      : cutY === 0 ? base + 'いまの回数が上限以下なので、減らす回数は0回です。'
      : base + (st.mode === 'all' ? 'やめると、この金額がまるごと浮きます。' : `年${cutY}回 減らすと、その分（道具代も同じ割合）が浮きます。`);
    // 表
    const rows = [...new Set([1, 10, years])].sort((a, b) => a - b);
    $('tcTh').textContent = rate ? `年${rate}%で積み立てた場合` : '積み立てた場合';
    $('tcTbl').innerHTML = rows.map(y => `<tr><td>${y}年${y === years && y !== 1 && y !== 10 ? '（設定した年数）' : ''}</td><td><b>${yen(save * y)}</b>円</td><td class="g">${rate ? '<b>' + yen(fv(m, y * 12, rate)) + '</b>円' : '—'}</td></tr>`).join('');
    $('tcInv').innerHTML = rate ? `年${rate}%で積み立てに回すと、${years}年で <b>${yen(R.invN)}円</b>（うち増えた分 ${yen(R.invN - R.saveN)}円）。※一定の年利で毎月複利と仮定した目安で、実際の運用では元本を下回ることもあります。` : '「積み立てに回したときの年利」を動かすと、積み立てた場合の目安も出ます。';
    // 時間
    $('tcT1').innerHTML = hd(hours1); $('tcTN').innerHTML = hd(R.hoursN); $('tcTNL').textContent = years + '年で';
    // 内訳
    const items = COSTS.map((c, i) => [c[1], parts[i] * visitsY, '']).concat([['道具代（1年）', gear, '']]), mx = Math.max(1, ...items.map(a => a[1]), fish * visitsY);
    if (fish) items.push(['釣った魚の分', -fish * visitsY, ' fish']);
    $('tcBrk').innerHTML = items.map(a => `<div class="r${a[2]}"><span class="n">${a[0]}</span><span class="bar"><i style="width:${(Math.abs(a[1]) / mx * 100).toFixed(1)}%"></i></span><span class="v">${a[1] < 0 ? '−' : ''}${yen(Math.abs(a[1]))}円</span></div>`).join('')
      + `<div class="r" style="border-top:1px solid var(--line);margin-top:4px;padding-top:8px;"><span class="n">合計（1年）</span><span></span><span class="v">${annual < 0 ? '−' : ''}${yen(Math.abs(annual))}円</span></div>`;
    // 換算
    $('tcConv').innerHTML = CONV.map(c => `<div><div class="e">${c[0]}</div><b>${Math.floor(save / c[2]).toLocaleString()}${c[3]}</b><small>${c[1]}（例：${yen(c[2])}円として）</small></div>`).join('');
    if (!playing) { month = M; $('tcPlay').textContent = '▶ ' + years + '年分ためてみる'; } else month = Math.min(month, M);
  }
  // ───── アニメ：堤防のクーラーボックスにコインがたまる ─────
  const cv = $('tcCv'), x = cv.getContext('2d');
  let W = 0, Hh = 0, dpr = 1, T = 0, M = 120, speed = 15, month = 0, playing = false, lastM = 0, coins = [], pops = [], rip = [], bite = -9, biteAt = 2.5, dash = -9, lastNow = 0;
  const fishes = [{ u: .15, v: .3, d: 1, sp: .11, sz: 1, c: '#f59e0b' }, { u: .8, v: .72, d: -1, sp: .07, sz: 1.35, c: '#cbd5e1' }, { u: .5, v: .5, d: 1, sp: .15, sz: .75, c: '#fb7185' }, { u: .3, v: .9, d: -1, sp: .09, sz: .9, c: '#38bdf8' }];
  const F = '"Hiragino Sans","Noto Sans JP","Yu Gothic",Meiryo,sans-serif';
  function size() { dpr = Math.min(2, window.devicePixelRatio || 1); W = cv.clientWidth; Hh = cv.clientHeight; if (!W || !Hh) return; cv.width = Math.round(W * dpr); cv.height = Math.round(Hh * dpr); x.setTransform(dpr, 0, 0, dpr, 0, 0); }
  function rr(X, Y, w, h, r) { x.beginPath(); x.roundRect ? x.roundRect(X, Y, w, h, r) : x.rect(X, Y, w, h); }
  function txt(s, X, Y, sz, c, al, w) { x.font = (w || 800) + ' ' + sz + 'px ' + F; x.fillStyle = c; x.textAlign = al || 'left'; x.fillText(s, X, Y); x.textAlign = 'left'; }
  function circ(X, Y, r) { x.beginPath(); x.arc(X, Y, r, 0, 7); }
  function play() { if (!R || R.save <= 0) return; playing = true; month = 0; lastM = 0; coins = []; pops = []; $('tcPlay').textContent = '⏸ ためている…'; }
  function stop() { playing = false; $('tcPlay').textContent = '▶ もう一度ためる'; }
  $('tcPlay').addEventListener('click', () => { if (playing) stop(); else play(); });
  cv.addEventListener('pointerdown', () => { bite = T; dash = T; rip.push({ t: T }); });
  function tick(dt) {
    T += dt;
    if (playing && R) {
      month = Math.min(M, month + dt * speed); const fm = Math.floor(month);
      if (fm > lastM) { const n = Math.min(5, fm - lastM); for (let k = 0; k < n; k++) coins.push({ x: Math.random() - .5, y: -k * 14, vy: 0, r: 6.5 + Math.random() * 2.5 });
        const prev = R.m * lastM, cur = R.m * fm; CONV.forEach(c => { if (prev < c[2] && cur >= c[2]) pops = [{ s: c[0] + ' ' + c[1] + '（例）に届いた！', t: T }]; });
        lastM = fm; }
      if (month >= M) stop();
    }
    coins.forEach(c => { c.vy += 1300 * dt; c.y += c.vy * dt; }); if (coins.length > 160) coins.splice(0, coins.length - 160);
    const boost = T - dash < 1.2 ? 4 : 1;
    fishes.forEach(f => { f.u += f.d * f.sp * boost * dt; if (f.u > 1) { f.u = 1; f.d = -1; } if (f.u < 0) { f.u = 0; f.d = 1; } });
    if (T >= biteAt) { bite = T; biteAt = T + 5 + Math.random() * 4; rip.push({ t: T }); }
    rip = rip.filter(r => T - r.t < 1.6); pops = pops.filter(p => T - p.t < 2.2);
  }
  function fishDraw(px, py, dir, sz, col, wag) {
    x.save(); x.translate(px, py); x.scale(dir * sz, sz); const w = Math.sin(wag) * 3;
    x.fillStyle = col; x.beginPath(); x.moveTo(-10, 0); x.lineTo(-21, -7 + w); x.lineTo(-17, w * .5); x.lineTo(-21, 7 + w); x.closePath(); x.fill();
    x.beginPath(); x.moveTo(-3, -5); x.lineTo(3, -11); x.lineTo(6, -5); x.closePath(); x.fill();
    x.beginPath(); x.ellipse(0, 0, 13, 6.5, 0, 0, 7); x.fill();
    x.fillStyle = 'rgba(255,255,255,.4)'; x.beginPath(); x.ellipse(1, 2.6, 10, 2.8, 0, 0, 7); x.fill();
    x.strokeStyle = 'rgba(15,23,42,.25)'; x.lineWidth = 1; x.beginPath(); x.arc(4, 0, 5, -1, 1); x.stroke();
    x.fillStyle = '#fff'; circ(8.2, -1.6, 2.3); x.fill(); x.fillStyle = '#0f172a'; circ(8.7, -1.6, 1.2); x.fill();
    x.restore();
  }
  function draw() {
    if (!W || !Hh) { size(); if (!W || !Hh) return; }
    const t = T; x.clearRect(0, 0, W, Hh);
    const horizonY = Math.round(Hh * .5), pierY = Math.round(Hh * .7), seaY = Math.round(Hh * .755), pierW = Math.round(W * .6), wR = W - pierW;
    const waveY = xx => seaY + Math.sin(xx * .045 + t * 1.8) * 3 + Math.sin(xx * .11 - t * 1.2) * 1.5;
    // 空
    let g = x.createLinearGradient(0, 0, 0, horizonY); g.addColorStop(0, '#60a5fa'); g.addColorStop(.6, '#bae6fd'); g.addColorStop(1, '#fef3c7'); x.fillStyle = g; x.fillRect(0, 0, W, horizonY + 1);
    // 太陽
    const sx = W * .82, sy = Hh * .16; g = x.createRadialGradient(sx, sy, 4, sx, sy, 70); g.addColorStop(0, 'rgba(255,251,235,.95)'); g.addColorStop(.3, 'rgba(254,240,138,.55)'); g.addColorStop(1, 'rgba(254,240,138,0)');
    x.fillStyle = g; circ(sx, sy, 70); x.fill(); x.fillStyle = '#fffbeb'; circ(sx, sy, 17 + Math.sin(t * 1.5) * .6); x.fill();
    // 雲
    for (let i = 0; i < 3; i++) { const cx = ((i * W * .43 + 60 + t * (5 + i * 3)) % (W + 180)) - 90, cy = Hh * (.3 + .07 * i), s = .8 + i * .15; x.fillStyle = 'rgba(255,255,255,.88)';
      [[0, 0, 15], [17, -7, 19], [38, -1, 15], [19, 5, 17]].forEach(c => { circ(cx + c[0] * s, cy + c[1] * s, c[2] * s); x.fill(); }); }
    // かもめ
    for (let i = 0; i < 2; i++) { const gx = ((t * (22 + i * 9) + i * 260) % (W + 80)) - 40, gy = Hh * (.22 + .08 * i) + Math.sin(t * 1.4 + i) * 5, fl = Math.sin(t * 6 + i * 2) * 3.5;
      x.strokeStyle = 'rgba(30,41,59,.65)'; x.lineWidth = 1.6; x.lineCap = 'round'; x.beginPath(); x.moveTo(gx - 8, gy - fl); x.quadraticCurveTo(gx - 3, gy - 4, gx, gy); x.quadraticCurveTo(gx + 3, gy - 4, gx + 8, gy - fl); x.stroke(); }
    // 遠くの海
    g = x.createLinearGradient(0, horizonY, 0, Hh); g.addColorStop(0, '#7dd3fc'); g.addColorStop(.35, '#38bdf8'); g.addColorStop(1, '#0284c7'); x.fillStyle = g; x.fillRect(0, horizonY, W, Hh - horizonY);
    for (let i = 0; i < 16; i++) { const gx = (i * 71.3 + 20) % W, gy = horizonY + 5 + (i * 29.7 % Math.max(8, seaY - horizonY - 10)); x.fillStyle = `rgba(255,255,255,${.28 + .25 * Math.sin(t * 2.6 + i * 1.7)})`; x.fillRect(gx, gy, 9 + (i % 3) * 6, 1.5); }
    // 遠くの船
    { const bx = W * .72 + Math.sin(t * .15) * 10, by = horizonY + 2 + Math.sin(t * 1.3) * .8; x.fillStyle = '#f8fafc'; x.beginPath(); x.moveTo(bx - 12, by - 4); x.lineTo(bx + 13, by - 4); x.lineTo(bx + 9, by + 1); x.lineTo(bx - 9, by + 1); x.closePath(); x.fill();
      x.fillRect(bx - 4, by - 9, 8, 5); x.fillStyle = '#ef4444'; x.fillRect(bx - 9, by, 18, 1.5); }
    // 手前の海（断面）
    x.beginPath(); x.moveTo(pierW - 2, waveY(pierW)); for (let xx = pierW; xx <= W + 6; xx += 6) x.lineTo(xx, waveY(xx)); x.lineTo(W, Hh); x.lineTo(pierW - 2, Hh); x.closePath();
    g = x.createLinearGradient(0, seaY, 0, Hh); g.addColorStop(0, '#0891b2'); g.addColorStop(1, '#083f63'); x.fillStyle = g; x.fill();
    x.strokeStyle = 'rgba(255,255,255,.75)'; x.lineWidth = 2; x.beginPath(); for (let xx = pierW; xx <= W + 6; xx += 6) { const yy = waveY(xx); xx === pierW ? x.moveTo(xx, yy) : x.lineTo(xx, yy); } x.stroke();
    // 海の底・海そう・あわ
    x.fillStyle = '#d6b98a'; x.beginPath(); x.moveTo(pierW, Hh); x.lineTo(pierW, Hh - 7); x.quadraticCurveTo(pierW + wR * .5, Hh - 13, W, Hh - 6); x.lineTo(W, Hh); x.fill();
    for (let i = 0; i < 3; i++) { const wx = pierW + wR * (.2 + .3 * i), sw = Math.sin(t * 1.6 + i * 2) * 5; x.strokeStyle = i % 2 ? '#15803d' : '#16a34a'; x.lineWidth = 3; x.lineCap = 'round'; x.beginPath(); x.moveTo(wx, Hh - 8); x.quadraticCurveTo(wx + sw, Hh - 20, wx + sw * 1.4, Hh - 30 - i * 4); x.stroke(); }
    for (let i = 0; i < 5; i++) { const ph = (t * .35 + i * .23) % 1, bx = pierW + wR * (.12 + .19 * i) + Math.sin(t * 2 + i) * 3, by = Hh - 12 - ph * (Hh - seaY - 22); x.strokeStyle = `rgba(255,255,255,${.5 * (1 - ph)})`; x.lineWidth = 1; circ(bx, by, 1.5 + (i % 3)); x.stroke(); }
    // 魚
    const zx0 = pierW + 26, zx1 = W - 22, zy0 = seaY + 20, zy1 = Hh - 22;
    const fsc = Math.min(1.3, Math.max(.62, wR / 190)); fishes.forEach((f, i) => (i < 3 || wR > 190) && fishDraw(zx0 + (zx1 - zx0) * f.u, zy0 + (zy1 - zy0) * f.v + Math.sin(t * 1.3 + i * 2) * 4, f.d, f.sz * fsc, f.c, t * (7 + i * 2)));
    // うき・波紋
    const fx = pierW + wR * .62, ba = t - bite, dip = ba >= 0 && ba < .9 ? Math.sin(ba / .9 * Math.PI) * 10 : 0, fy = waveY(fx) + dip + Math.sin(t * 2.3) * 1.2;
    rip.forEach(r => { const a = t - r.t; x.strokeStyle = `rgba(255,255,255,${.75 * (1 - a / 1.6)})`; x.lineWidth = 1.5; x.beginPath(); x.ellipse(fx, waveY(fx) + 1, 8 + a * 24, 2 + a * 4.5, 0, 0, 7); x.stroke(); });
    // さお
    const nar = W < 420, rx0 = pierW - (nar ? 17 : 30), ry0 = pierY - 3, rcx = pierW + wR * .02, rcy = Hh * .34, rx1 = pierW + wR * .46, ry1 = Hh * .31 + dip * 1.1;
    const bz = u => [(1 - u) * (1 - u) * rx0 + 2 * u * (1 - u) * rcx + u * u * rx1, (1 - u) * (1 - u) * ry0 + 2 * u * (1 - u) * rcy + u * u * ry1];
    x.strokeStyle = 'rgba(248,250,252,.85)'; x.lineWidth = 1.2; x.beginPath(); x.moveTo(rx1, ry1); x.quadraticCurveTo((rx1 + fx) / 2 + 6, (ry1 + fy) / 2 + 16 - dip, fx, fy - 27); x.stroke();
    x.lineCap = 'round'; for (let k = 0; k < 14; k++) { const a = bz(k / 14), b = bz((k + 1) / 14); x.strokeStyle = k < 3 ? '#111827' : '#1f2937'; x.lineWidth = 4.6 - k * .26; x.beginPath(); x.moveTo(a[0], a[1]); x.lineTo(b[0], b[1]); x.stroke(); }
    [.35, .55, .75, .92].forEach(u => { const p = bz(u); x.fillStyle = '#f59e0b'; circ(p[0], p[1] + 2, 1.6); x.fill(); });
    { const p = bz(.14); x.fillStyle = '#475569'; circ(p[0] + 3, p[1] + 5, 6); x.fill(); x.fillStyle = '#e2e8f0'; circ(p[0] + 3, p[1] + 5, 2.4); x.fill(); const q = bz(.02); x.strokeStyle = '#64748b'; x.lineWidth = 2.5; x.beginPath(); x.moveTo(q[0] + 6, q[1] - 12); x.lineTo(q[0] + 12, pierY); x.moveTo(q[0] + 6, q[1] - 12); x.lineTo(q[0] - 2, pierY); x.stroke(); }
    // うき本体
    x.fillStyle = '#f8fafc'; x.beginPath(); x.ellipse(fx, fy - 3, 7.5, 12, 0, 0, 7); x.fill(); x.fillStyle = '#ef4444'; x.beginPath(); x.ellipse(fx, fy - 3, 7.5, 12, 0, Math.PI, Math.PI * 2); x.fill();
    x.strokeStyle = 'rgba(127,29,29,.5)'; x.lineWidth = 1; x.beginPath(); x.ellipse(fx, fy - 3, 7.5, 12, 0, 0, 7); x.stroke();
    x.strokeStyle = '#f97316'; x.lineWidth = 2.4; x.beginPath(); x.moveTo(fx, fy - 15); x.lineTo(fx, fy - 26); x.stroke(); x.fillStyle = '#ef4444'; circ(fx, fy - 27, 2.4); x.fill();
    x.fillStyle = 'rgba(8,145,178,.6)'; x.fillRect(fx - 9, Math.max(fy - 3, waveY(fx) + 1), 18, 14);
    // 堤防
    x.fillStyle = '#9ca3af'; x.fillRect(0, pierY, pierW, Hh - pierY); g = x.createLinearGradient(pierW - 14, 0, pierW, 0); g.addColorStop(0, 'rgba(71,85,105,0)'); g.addColorStop(1, 'rgba(71,85,105,.55)'); x.fillStyle = g; x.fillRect(pierW - 14, pierY, 14, Hh - pierY);
    x.fillStyle = '#e5e7eb'; x.fillRect(0, pierY, pierW, 7); x.fillStyle = 'rgba(71,85,105,.35)'; x.fillRect(0, pierY + 7, pierW, 1.5);
    { const bh = (Hh - pierY - 8) / 2, my = pierY + 8 + bh; x.fillStyle = 'rgba(255,255,255,.1)'; x.fillRect(0, pierY + 8, pierW, bh);
      x.strokeStyle = 'rgba(71,85,105,.38)'; x.lineWidth = 1; x.beginPath(); x.moveTo(0, my); x.lineTo(pierW, my);
      for (let jx = 52; jx < pierW - 12; jx += 92) { x.moveTo(jx, pierY + 9); x.lineTo(jx, my); } for (let jx = 98; jx < pierW - 12; jx += 92) { x.moveTo(jx, my); x.lineTo(jx, Hh); } x.stroke();
      for (let i = 0; i < 26; i++) { x.fillStyle = `rgba(71,85,105,${.12 + (i % 3) * .05})`; x.fillRect((i * 53.7 + 9) % Math.max(1, pierW - 16), pierY + 12 + (i * 31.3 % Math.max(1, Hh - pierY - 16)), 2 + (i % 2), 1.5); } }
    x.fillStyle = 'rgba(21,94,117,.35)'; x.fillRect(pierW - 9, seaY + 2, 9, Hh - seaY); x.fillStyle = '#1f2937'; circ(pierW, seaY - 1, 9); x.fill(); x.fillStyle = '#9ca3af'; circ(pierW, seaY - 1, 4); x.fill();
    // クーラーボックス
    const cw = Math.min(pierW * (nar ? .7 : .76), 240), ch = Math.round(Hh * (nar ? .31 : .33)), cx = pierW * (nar ? .43 : .46), x0 = cx - cw / 2, y0 = pierY - ch - 4, lh = Math.round(ch * .26);
    if (pierW - 34 - (x0 + cw) > 64) { const bx = (x0 + cw + pierW - 34) / 2 + 4; x.fillStyle = 'rgba(15,23,42,.18)'; x.beginPath(); x.ellipse(bx, pierY + 2, 15, 3.5, 0, 0, 7); x.fill();
      x.fillStyle = '#374151'; rr(bx - 8, pierY - 19, 16, 20, 3); x.fill(); rr(bx - 12, pierY - 25, 24, 9, 4.5); x.fill(); x.fillStyle = '#facc15'; x.fillRect(bx - 8, pierY - 12, 16, 4);
      x.strokeStyle = '#a16207'; x.lineWidth = 2.2; x.beginPath(); x.moveTo(bx + 9, pierY - 14); x.quadraticCurveTo(bx + 24, pierY - 6, bx + 30, pierY + 1); x.stroke(); }
    if (x0 > 78) { const kx = x0 / 2 + 2, kw = Math.min(40, x0 * .5), kh = kw * .9, ky = pierY - kh; x.fillStyle = 'rgba(15,23,42,.18)'; x.beginPath(); x.ellipse(kx, pierY + 2, kw * .55, 3.5, 0, 0, 7); x.fill();
      x.strokeStyle = '#64748b'; x.lineWidth = 2; x.beginPath(); x.ellipse(kx, ky + 2, kw * .5, kh * .55, 0, Math.PI, Math.PI * 2); x.stroke();
      x.fillStyle = '#f97316'; x.beginPath(); x.moveTo(kx - kw / 2, ky); x.lineTo(kx + kw / 2, ky); x.lineTo(kx + kw * .38, pierY); x.lineTo(kx - kw * .38, pierY); x.closePath(); x.fill();
      x.fillStyle = '#fdba74'; x.fillRect(kx - kw / 2 - 1.5, ky - 2, kw + 3, 5); x.fillStyle = '#38bdf8'; x.beginPath(); x.ellipse(kx, ky + .5, kw * .44, 2.2, 0, 0, 7); x.fill(); }
    x.fillStyle = 'rgba(15,23,42,.2)'; x.beginPath(); x.ellipse(cx, pierY + 3, cw * .56, 5, 0, 0, 7); x.fill();
    x.beginPath(); x.moveTo(x0 + 5, y0 + 6); x.lineTo(x0 + 14, y0 - lh); x.quadraticCurveTo(cx, y0 - lh - 5, x0 + cw - 14, y0 - lh); x.lineTo(x0 + cw - 5, y0 + 6); x.closePath(); g = x.createLinearGradient(0, y0 - lh, 0, y0 + 6); g.addColorStop(0, '#f8fafc'); g.addColorStop(1, '#cbd5e1'); x.fillStyle = g; x.fill(); x.strokeStyle = '#94a3b8'; x.lineWidth = 1.5; x.stroke();
    x.beginPath(); x.moveTo(x0 + 16, y0 + 2); x.lineTo(x0 + 22, y0 - lh + 7); x.lineTo(x0 + cw - 22, y0 - lh + 7); x.lineTo(x0 + cw - 16, y0 + 2); x.closePath(); x.fillStyle = '#e0f2fe'; x.fill();
    x.fillStyle = '#1e293b'; x.fillRect(x0 + 12, pierY - 5, 16, 5); x.fillRect(x0 + cw - 28, pierY - 5, 16, 5);
    x.fillStyle = '#475569'; rr(x0 - 6, y0 + ch * .3, 8, ch * .24, 3); x.fill(); rr(x0 + cw - 2, y0 + ch * .3, 8, ch * .24, 3); x.fill();
    g = x.createLinearGradient(0, y0, 0, y0 + ch); g.addColorStop(0, '#3b82f6'); g.addColorStop(1, '#1e40af'); rr(x0, y0, cw, ch, 12); x.fillStyle = g; x.fill(); x.strokeStyle = '#1e3a8a'; x.lineWidth = 2; x.stroke();
    rr(x0 - 3, y0 - 3, cw + 6, 12, 6); x.fillStyle = '#f1f5f9'; x.fill(); x.strokeStyle = '#94a3b8'; x.lineWidth = 1.2; x.stroke();
    const wx = x0 + 10, wy = y0 + 17, ww = cw - 20, wh = ch - 28; rr(wx, wy, ww, wh, 8); x.fillStyle = 'rgba(7,18,48,.9)'; x.fill();
    const s = R ? R.m : 0, total = s * month, inv = R && R.rate ? fv(s, month, R.rate) : total, max = Math.max(1, R ? (R.rate ? R.invN : R.saveN) : 1);
    const fh = wh * Math.min(1, total / max), fh2 = wh * Math.min(1, inv / max);
    x.save(); rr(wx, wy, ww, wh, 8); x.clip();
    if (fh2 > fh) { x.fillStyle = 'rgba(52,211,153,.55)'; x.fillRect(wx, wy + wh - fh2, ww, fh2); }
    if (fh > 0) { g = x.createLinearGradient(0, wy + wh - fh, 0, wy + wh); g.addColorStop(0, '#fde047'); g.addColorStop(1, '#ca8a04'); x.fillStyle = g; x.fillRect(wx, wy + wh - fh, ww, fh);
      for (let i = 0, nc = Math.min(80, Math.round(ww * fh / 330)); i < nc && fh > 8; i++) { const ex = wx + 9 + ((i * 97.3 + i * i * 13.7) % Math.max(10, ww - 18)), ey = wy + wh - fh + 5 + ((i * 57.9 + i * i * 7.31) % Math.max(6, fh - 6)); x.fillStyle = 'rgba(254,240,138,.8)'; x.beginPath(); x.ellipse(ex, ey, 8, 3.4, 0, 0, 7); x.fill(); x.strokeStyle = 'rgba(161,98,7,.45)'; x.lineWidth = .8; x.stroke(); } }
    x.restore();
    x.strokeStyle = 'rgba(255,255,255,.3)'; x.lineWidth = 1.2; rr(wx, wy, ww, wh, 8); x.stroke();
    x.fillStyle = 'rgba(255,255,255,.14)'; rr(wx + 5, wy + 5, 5, wh - 10, 3); x.fill();
    // 落ちてくるコイン
    const land = wy + wh - Math.max(fh2, 3) - 5, cy0 = Math.max(4, y0 - lh - 44);
    coins = coins.filter(c => cy0 + c.y < land);
    coins.forEach(c => { if (c.y < 0) return; const px = cx + c.x * ww * .7, py = cy0 + c.y; x.fillStyle = '#facc15'; circ(px, py, c.r); x.fill(); x.strokeStyle = '#a16207'; x.lineWidth = 1.5; x.stroke(); txt('¥', px, py + c.r * .42, c.r * 1.2, '#a16207', 'center', 900); });
    // 数字（左上）
    const yrs = Math.floor(month / 12 + 1e-9), mo = Math.floor(month % 12 + 1e-9), lab = month >= M ? (M / 12) + '年' : (yrs ? yrs + '年' : '') + mo + 'か月', big = yen(total) + '円', fs = Math.min(27, W / 12.5);
    const sub = R && R.rate && inv > total ? '積み立てなら ' + yen(inv) + '円' : '';
    x.font = '900 ' + fs + 'px ' + F; let pw = x.measureText(big).width; if (sub) { x.font = '800 12.5px ' + F; pw = Math.max(pw, x.measureText(sub).width); }
    rr(10, 10, Math.max(pw, 96) + 24, sub ? 82 : 64, 14); x.fillStyle = 'rgba(255,255,255,.86)'; x.fill();
    txt('🎣 ' + lab + 'で浮くお金', 22, 30, 12.5, '#0e7490', 'left', 800); txt(big, 22, 30 + fs + 1, fs, '#0c4a6e', 'left', 900);
    if (sub) txt(sub, 22, 80, 12.5, '#047857', 'left', 800);
    if (!R || s <= 0) { const ms = '金額を入れると、ここにたまります'; x.font = '700 12.5px ' + F; const mw = Math.min(ww - 8, x.measureText(ms).width); x.fillStyle = '#e0f2fe'; x.textAlign = 'center'; x.fillText(ms, cx, wy + wh / 2 + 4, mw); x.textAlign = 'left'; }
    // 到達ポップ
    pops.forEach(p => { const a = Math.max(0, 1 - (t - p.t) / 2.2); x.globalAlpha = a; x.font = '800 12px ' + F; const w2 = Math.min(W - 16, x.measureText(p.s).width + 24), px = Math.min(Math.max(cx, w2 / 2 + 8), W - w2 / 2 - 8), py = wy + wh * .3 - (1 - a) * 8; rr(px - w2 / 2, py, w2, 24, 12); x.fillStyle = 'rgba(250,204,21,.96)'; x.fill(); txt(p.s, px, py + 16.5, 12, '#422006', 'center', 800); x.globalAlpha = 1; });
  }
  function frame(now) { const dt = lastNow ? Math.min(.05, (now - lastNow) / 1000) : 0; lastNow = now; tick(dt); draw(); requestAnimationFrame(frame); }
  window.addEventListener('resize', size); if (window.ResizeObserver) new ResizeObserver(size).observe(cv);
  applyPreset(0); size(); calc(); play(); requestAnimationFrame(frame);
  const modeWord = () => st.mode === 'all' ? '全部やめた場合' : st.mode === 'half' ? '回数を半分にした場合' : '月' + $('tcCap').value + '回までにした場合';
  function shareText() { return R && R.save > 0 ? `釣りにかけているお金を計算したら、1年で${yen(R.annual)}円でした🎣 ${modeWord()}は、1年で${yen(R.save)}円・${R.years}年で${man(R.saveN)}円が浮く計算。浮く時間は1年で約${Math.round(R.hours1)}時間。` : '釣りをやめたらいくら貯まる？シミュレーター'; }
  $('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText()) + '&url=' + encodeURIComponent(location.href) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'));
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.href); $('copyBtn').textContent = 'コピーしました ✓'; setTimeout(() => $('copyBtn').textContent = '結果をコピー', 1600); } catch { alert(shareText()); } });
  // テスト用（裏のタブでは requestAnimationFrame が止まるため）
  const IDS = { bait: 'tcBait', fee: 'tcFee', trans: 'tcTrans', food: 'tcFood', gear: 'tcGear', fish: 'tcFish', hours: 'tcHour', cap: 'tcCap', rate: 'tcRate', years: 'tcYears' };
  window.__t = {
    step(sec) { const n = Math.max(1, Math.round(sec * 60)); for (let i = 0; i < n; i++) tick(1 / 60); draw(); return month; },
    set(o) { if ('preset' in o) selPreset(Math.max(0, PRESETS.findIndex(p => p[0] === o.preset || p[1] === o.preset || PRESETS.indexOf(p) === o.preset)), true);
      Object.keys(IDS).forEach(k => { if (k in o) $(IDS[k]).value = o[k]; });
      if ('freq' in o) selFreq(typeof o.freq === 'number' ? o.freq : FREQ.findIndex(f => f[0] === o.freq), true);
      if ('mode' in o) selMode(MODES.findIndex(m => m[0] === o.mode), true);
      calc(); if (o.play) play(); draw(); return this.s; },
    play, fv, shareText,
    get s() { const r = R || {}, o = { per: r.per, fish: r.fish, net: r.net, gear: r.gear, visitsY: r.visitsY, cutY: r.cutY, annual: r.annual, save1: r.save, save10: r.save10, saveN: r.saveN, inv1: r.inv1, inv10: r.inv10, invN: r.invN,
        rate: r.rate, years: r.years, hours1: r.hours1, hoursN: r.hoursN, days1: r.hours1 / 24, daysN: r.hoursN / 24, month, months: M, playing, coins: coins.length, mode: st.mode, W, H: Hh, dpr };
      o.nan = Object.keys(o).some(k => typeof o[k] === 'number' && !isFinite(o[k])) || /NaN|undefined|Infinity/.test($('resultPanel').textContent); return o; }
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    ld_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": url, "description": DESC,
              "applicationCategory": "FinanceApplication", "operatingSystem": "Any", "inLanguage": "ja", "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}}
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "ホーム", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": NAME, "item": url}]}
    ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a}</dd>" for q, a in FAQ)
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

  <nav class="breadcrumb" aria-label="breadcrumb"><a href="../../">ホーム</a><span>›</span>お金・時間<span>›</span><span class="cur">{esc(NAME)}</span></nav>

  <div class="sim-head">
    <div class="cat">お金・時間</div>
    <h1>{esc(NAME)}</h1>
    <p class="lead">{esc(LEAD)}</p>
    <p class="tc-note">※ {esc(NOTE)}</p>
    <p class="tc-note">💌 このシミュレーターは、利用者のリクエスト「釣りをやめたら」から作りました。</p>
  </div>
{BODY}
  <article class="article">
{ARTICLE}
    <h2>よくある質問</h2>
    <dl class="faq">{faq}</dl>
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
