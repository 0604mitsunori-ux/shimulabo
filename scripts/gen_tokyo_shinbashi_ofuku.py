# -*- coding: utf-8 -*-
"""東京〜新橋を歩いて何往復？シミュレーター（2026-12-03・リクエスト「一日に何KM歩くと何日で東京と新橋を何往復できる？」）
   sims/tokyo-shinbashi-ofuku/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_tokyo_shinbashi_ofuku.py

   数字の出どころ（2026-12-03 に確認）
   - 東京〜有楽町 0.8km／有楽町〜新橋 1.1km（JR営業キロ・東京起点）… ウィキペディア日本語版「有楽町駅」
   - 東京〜品川 6.8km／山手線1周 34.5km … 同「山手線」
   - 東京〜新横浜 28.8km／名古屋 366.0km／京都 513.6km／新大阪 552.6km（東海道新幹線の営業キロ。実キロは515.4km）… 同「東海道新幹線」
   - 歩数の平均 7,071歩（男性7,763歩・女性6,495歩・20歳以上）… 厚生労働省「令和6年 国民健康・栄養調査結果の概要」
     （令和7年12月2日公表・PDFを手元で文字にして確認 2026-12-03） https://www.mhlw.go.jp/content/10900000/001603146.pdf
   - 令和5年は男性6,628歩・女性5,659歩 … 厚生労働省「令和5年 国民健康・栄養調査結果の概要」18ページ https://www.mhlw.go.jp/content/10900000/001338334.pdf
"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "tokyo-shinbashi-ofuku"
NAME = "東京〜新橋 歩いて何往復シミュレーター"
CAT = "あそぶ・実験"
TITLE = "東京〜新橋を歩いて何往復？｜1日の歩く距離と日数で往復数を計算するシミュレーター｜シミュラボ"
DESC = ("1日に歩く距離（kmまたは歩数）と日数を入れると、東京駅〜新橋駅（JRの営業キロで片道1.9km）を何往復できるかがわかるシミュレーター。"
        "街の絵の中を人が歩いて往復し、朝・昼・夕方・夜と空が変わります。◯往復するには何日かかるかの逆算や、山手線1周・東京〜新大阪とのくらべっこもできます。")
OG_T = "東京〜新橋を歩いて何往復？シミュレーター"
OG_D = "1日の歩く距離と日数を入れると、東京駅〜新橋駅（片道1.9km）を何往復できるかがわかる。街を歩くアニメつき。"
H1 = "東京〜新橋を歩いて何往復？<br>1日の歩く距離と日数でシミュレーション"
LEAD = ("東京駅と新橋駅は、JR山手線で2駅先。とても近いので、歩いて何度も行ったり来たりしてみましょう。"
        "1日に歩く距離と日数を入れると、何往復できるかと、最後にどこにいるかがわかります。街の絵の中を、人がひたすら往復します。")
NOTE = ("💌 このシミュレーターは、リクエスト「一日に何KM歩くと何日で東京と新橋を何往復できる？」（理由：めっちゃ近いから）から作りました。"
        "距離はJRの営業キロ（東京〜新橋 1.9km）をもとにしています。実際に道を歩く距離とは少しちがうので、片道の距離は変えられます。")

FAQ = [
    ("東京駅から新橋駅までは何kmですか？", "JRの営業キロでは1.9kmです（東京〜有楽町が0.8km、有楽町〜新橋が1.1km）。往復すると3.8kmになります。営業キロは線路にそってはかった距離で、道を歩く距離とは少しちがいます。"),
    ("1日5kmを7日歩くと、何往復できますか？", "合計は35kmです。1往復は3.8kmなので、35÷3.8＝9.21…で、9往復できます。残りは0.8kmなので、10往復目の行きの途中、東京駅から0.8km（有楽町駅のあたり）にいることになります。"),
    ("日本の人は、1日に何歩くらい歩いていますか？", "厚生労働省の「令和6年 国民健康・栄養調査」では、20歳以上の歩数の平均は1日7,071歩（男性7,763歩、女性6,495歩）です。1つ前の令和5年の調査では、男性6,628歩、女性5,659歩でした。令和6年は三次元加速度センサー式の歩数計で測った値です。このシミュレーターの「平均的な歩数」ボタンは、令和6年の7,071歩を使っています。"),
    ("歩数から距離は、どうやって計算していますか？", "「歩数 × 歩幅」で計算しています。たとえば7,071歩で歩幅が70cmなら、7,071×0.7m＝約4.95kmです。歩幅は人によってちがいます。10歩歩いた長さをはかって10で割ると、自分の歩幅がわかります。"),
    ("実際に歩くと、距離はちがいますか？", "ちがいます。営業キロは線路の長さをもとにした数字で、歩くときは道が曲がっていたり、駅の出入口の場所がちがったりします。地図アプリではかった距離を「片道の距離」に入れると、より近い結果になります。"),
    ("アニメの時間や、疲れた様子は本物ですか？", "いいえ、見て楽しむための演出です。アニメでは朝6時から夜9時までのあいだに1日ぶんを歩き、夜はその場で寝ることにしています。1日に歩ける距離の限界や、信号で待つ時間は計算に入れていません。"),
]
REL = [("sanpo", "🦮", "犬の散歩 生涯距離シミュレーター"), ("hokousha-shingo", "🚦", "信号を好きな場所に置いて、人を歩かせる"),
       ("manin-densha", "🚃", "満員電車 混雑率シミュレーター"), ("souko-kyori", "🌍", "生涯走行距離シミュレーター"),
       ("tsuki-kyori-3d", "🌕", "地球と月の本当の距離 3D")]

ARTICLE = """
<h2>このシミュレーターのしくみ</h2>
<p>計算は、とても単純です。</p>
<ul>
<li><b>合計の距離</b> ＝ 1日に歩く距離 × 日数</li>
<li><b>往復の数</b> ＝ 合計の距離 ÷（片道の距離 × 2）</li>
<li><b>最後にいる場所</b>：割り切れなかった残りの距離が片道より短ければ「行き」の途中、長ければ「帰り」の途中です。</li>
</ul>
<p>片道の距離は、JRの営業キロの<b>1.9km</b>（東京〜有楽町 0.8km ＋ 有楽町〜新橋 1.1km）を最初の値にしています。歩数で入れたときは「歩数 × 歩幅」で距離になおします。</p>

<h2>くらべている区間の距離</h2>
<p>「同じ距離で、ほかの区間なら」で使っている距離は、次のとおりです。どれもJRの営業キロです。</p>
<div class="tbl-scroll"><table>
<thead><tr><th>区間</th><th>距離</th><th>もとにした数字</th></tr></thead>
<tbody>
<tr><td>東京〜有楽町</td><td>0.8km</td><td>JRの営業キロ（東京起点）</td></tr>
<tr><td>東京〜新橋</td><td>1.9km</td><td>JRの営業キロ（東京起点）</td></tr>
<tr><td>東京〜品川</td><td>6.8km</td><td>JRの営業キロ</td></tr>
<tr><td>東京〜新横浜</td><td>28.8km</td><td>東海道新幹線の営業キロ</td></tr>
<tr><td>山手線 1周</td><td>34.5km</td><td>JRの営業キロ</td></tr>
<tr><td>東京〜名古屋</td><td>366.0km</td><td>東海道新幹線の営業キロ</td></tr>
<tr><td>東京〜京都</td><td>513.6km</td><td>東海道新幹線の営業キロ</td></tr>
<tr><td>東京〜新大阪</td><td>552.6km</td><td>東海道新幹線の営業キロ（実際の線路の長さは515.4km）</td></tr>
</tbody></table></div>
<p>新幹線の営業キロは、ならんで走る在来線（東海道本線）の距離をもとに決められているため、実際の線路の長さより少し長くなっています。</p>

<h2>ためしてみたいこと</h2>
<ul>
<li><b>「平均的な歩数（7,071歩）」をおす</b>：ふだんの1日ぶんの歩数で、東京〜新橋を何往復できるかがわかります。</li>
<li><b>日数を365日にする</b>：1年つづけると、東京〜新大阪の何回ぶんになるかを、下の「同じ距離で、ほかの区間なら」で見てみましょう。</li>
<li><b>速さを×16や×64にする</b>：朝・昼・夕方・夜がどんどん変わり、往復の数が増えていきます。</li>
<li><b>「◯往復するには」に100を入れる</b>：100往復に何日かかるかがわかります。</li>
<li><b>絵をタップする</b>：歩いている人がジャンプします。計算には関係ありません。</li>
</ul>

<h2>気をつけること</h2>
<p>このシミュレーターは、距離をわり算しているだけのものです。信号で待つ時間、休けい、天気、体力は考えていません。実際に長い距離を歩くときは、水分をとり、無理をしないでください。</p>
"""

REFS = [
    "JRの営業キロ（東京〜有楽町 0.8km、有楽町〜新橋 1.1km、東京〜品川 6.8km、山手線1周 34.5km）：ウィキペディア日本語版「有楽町駅」「山手線」（2026年12月3日に確認）",
    "東海道新幹線の営業キロ（東京〜新横浜 28.8km、名古屋 366.0km、京都 513.6km、新大阪 552.6km。実キロは515.4km）：ウィキペディア日本語版「東海道新幹線」（2026年12月3日に確認）",
    '厚生労働省「令和6年 国民健康・栄養調査結果の概要」（令和7年12月2日公表）：20歳以上の歩数の平均値 7,071歩（男性7,763歩、女性6,495歩。三次元加速度センサー式歩数計で測定） <a href="https://www.mhlw.go.jp/content/10900000/001603146.pdf" rel="noopener" target="_blank">PDF</a>',
    '厚生労働省「令和5年 国民健康・栄養調査結果の概要」：歩数の平均値 男性6,628歩、女性5,659歩 <a href="https://www.mhlw.go.jp/content/10900000/001338334.pdf" rel="noopener" target="_blank">PDF</a>',
]

STAGE = r"""
<style>
.ts-head{font-size:16px;font-weight:700;line-height:1.75;margin:0 0 12px}
.ts-head b{color:#b4321c}
.ts-head .big{font-size:30px;font-variant-numeric:tabular-nums;white-space:nowrap}
#tsWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid var(--line);background:#cdeaff;touch-action:manipulation}
#ts{display:block;width:100%;aspect-ratio:5/3;cursor:pointer;-webkit-tap-highlight-color:transparent}
.ts-play{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.ts-play button,.ts-seg button,.ts-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;color:var(--ink)}
.ts-play button.on,.ts-seg button.on{background:#0f766e;border-color:#0f766e;color:#fff}
.ts-seg,.ts-chips{display:flex;flex-wrap:wrap;gap:6px}
.ts-chips button{background:#fff7ed;border-color:#fed7aa}
.ts-sum{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:12px}
.ts-sum div{background:#f0fdfa;border-radius:12px;padding:10px 4px;text-align:center;min-width:0}
.ts-sum b{display:block;font-size:20px;color:#0f766e;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.ts-sum b small{font-size:11.5px}
.ts-sum span{font-size:11.5px;color:var(--ink-2);font-weight:700}
.ts-note{font-size:13.5px;color:var(--ink);background:#f0fdfa;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700}
.ts-cols{display:grid;grid-template-columns:1fr 1fr;gap:6px 22px}
.ts-pair{display:flex;gap:10px;align-items:center}
.ts-pair input[type=range]{flex:1;min-width:0}
.ts-pair input[type=number]{flex:0 0 96px;width:96px}
.ts-pair .u{flex:0 0 auto;font-size:13px;font-weight:700;color:var(--ink-2)}
.ts-hint{font-size:13px;color:var(--ink-2);margin:0 0 8px}
.ts-rev{font-size:14.5px;line-height:1.8;margin:8px 0 0}
.ts-rev b{color:#b4321c;font-size:18px}
.ts-cmp{display:grid;gap:8px;margin-top:8px}
.ts-row{display:grid;grid-template-columns:128px 1fr 122px;gap:10px;align-items:center;font-size:13.5px}
.ts-row .n{font-weight:800}
.ts-row .n small{display:block;font-weight:500;color:var(--ink-2);font-size:11.5px}
.ts-row .bar{height:12px;background:#f1f5f9;border-radius:999px;overflow:hidden}
.ts-row .bar i{display:block;height:100%;background:#14b8a6;border-radius:999px}
.ts-row .bar i.full{background:#f59e0b}
.ts-row b{text-align:right;font-variant-numeric:tabular-nums}
@media (max-width:640px){#ts{aspect-ratio:100/86}.ts-sum{grid-template-columns:repeat(2,1fr)}.ts-cols{grid-template-columns:1fr}.ts-head .big{font-size:26px}
.ts-play button{padding:7px 11px;font-size:12.5px}.ts-row{grid-template-columns:96px 1fr 100px;font-size:12.5px;gap:6px}.ts-pair input[type=number]{flex-basis:84px;width:84px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <p class="ts-head" id="tsHead"></p>

    <div id="tsWrap">
      <canvas id="ts" aria-label="東京駅から有楽町をとおって新橋駅まで、人が歩いて往復する街の絵"></canvas>
    </div>
    <div class="ts-play">
      <button type="button" id="tsPlay">⏸ 止める</button>
      <button type="button" data-sp="1">×1</button><button type="button" data-sp="4" class="on">×4</button><button type="button" data-sp="16">×16</button><button type="button" data-sp="64">×64</button>
      <button type="button" id="tsSkip">⏭ 結果まで</button>
      <button type="button" id="tsAgain">↺ 最初から</button>
    </div>

    <div class="ts-sum">
      <div><b id="mTrip">0</b><span>往復の数</span></div>
      <div><b id="mTotal">0</b><span>合計の距離</span></div>
      <div><b id="mSteps">0</b><span id="mStepsL">合計の歩数</span></div>
      <div><b id="mPos">0</b><span>最後の場所（東京駅から）</span></div>
    </div>
    <p class="ts-note" id="tsNote"></p>

    <h2 style="margin:20px 0 10px;font-size:18px;">① 1日に歩く距離と日数</h2>
    <div class="field"><div class="ts-seg" id="tsMode"><button type="button" data-v="km" class="on">kmで入れる</button><button type="button" data-v="steps">歩数で入れる</button></div></div>
    <div class="ts-cols">
      <div class="field" id="fKm"><label for="nDay">1日に歩く距離</label><div class="ts-pair"><input type="range" id="kDay" min="0.5" max="40" step="0.5" value="5" aria-label="1日に歩く距離（スライダー）"><input type="number" id="nDay" min="0.1" max="100" step="0.1" value="5" inputmode="decimal"><span class="u">km</span></div></div>
      <div class="field" id="fSteps" style="display:none"><label for="nSteps">1日の歩数 <span class="hint" id="vStepsKm"></span></label><div class="ts-pair"><input type="range" id="kSteps" min="1000" max="40000" step="100" value="7071" aria-label="1日の歩数（スライダー）"><input type="number" id="nSteps" min="100" max="150000" step="1" value="7071" inputmode="numeric"><span class="u">歩</span></div></div>
      <div class="field"><label for="nDays">歩く日数</label><div class="ts-pair"><input type="range" id="kDays" min="1" max="365" step="1" value="7" aria-label="歩く日数（スライダー）"><input type="number" id="nDays" min="1" max="3650" step="1" value="7" inputmode="numeric"><span class="u">日</span></div></div>
      <div class="field"><label for="nStride">歩幅 <span class="hint">（歩数と距離の計算に使います）</span></label><div class="ts-pair"><input type="range" id="kStride" min="30" max="120" step="1" value="70" aria-label="歩幅（スライダー）"><input type="number" id="nStride" min="30" max="120" step="1" value="70" inputmode="numeric"><span class="u">cm</span></div></div>
      <div class="field"><label for="nOne">片道の距離 <span class="hint">（JRの営業キロは1.9km）</span></label><div class="ts-pair"><input type="range" id="kOne" min="0.5" max="5" step="0.1" value="1.9" aria-label="片道の距離（スライダー）"><input type="number" id="nOne" min="0.1" max="50" step="0.1" value="1.9" inputmode="decimal"><span class="u">km</span></div></div>
    </div>
    <div class="ts-chips" style="margin-top:4px">
      <button type="button" id="tsAvg">🚶 平均的な歩数（7,071歩）</button>
      <button type="button" data-d="1">1日だけ</button><button type="button" data-d="7">1週間</button><button type="button" data-d="30">30日</button><button type="button" data-d="365">365日</button>
    </div>
    <p class="ts-hint" style="margin-top:8px">「平均的な歩数」は、厚生労働省「令和6年 国民健康・栄養調査」の20歳以上の平均（1日7,071歩）です。</p>

    <h2 style="margin:20px 0 6px;font-size:18px;">② 逆算：◯往復するには？</h2>
    <div class="field" style="max-width:340px"><label for="nGoal">めざす往復の数</label><div class="ts-pair"><input type="number" id="nGoal" min="1" max="100000" step="1" value="10" inputmode="numeric"><span class="u">往復</span></div></div>
    <p class="ts-rev" id="tsRev1"></p>
    <p class="ts-rev" id="tsRev2"></p>
    <div class="ts-chips" style="margin-top:8px"><button type="button" id="tsUse">この日数でアニメを見る</button></div>

    <h2 style="margin:20px 0 6px;font-size:18px;">③ 同じ距離で、ほかの区間なら</h2>
    <p class="ts-hint" id="tsCmpLead"></p>
    <div class="ts-cmp" id="tsCmp"></div>
    <p class="ts-hint" style="margin-top:10px">区間の距離はJRの営業キロです（新幹線の区間は東海道新幹線の営業キロ）。くわしくは下の「くらべている区間の距離」をごらんください。</p>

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
  const cv = $('ts'), mc = cv.getContext('2d'), fcv = document.createElement('canvas'), fc = fcv.getContext('2d');
  let c = mc;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), TAU = Math.PI * 2;
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const h2 = (a, b) => { let t = (Math.imul(a | 0, 374761393) + Math.imul(b | 0, 668265263)) >>> 0; t = Math.imul(t ^ (t >>> 13), 1274126177); return ((t ^ (t >>> 16)) >>> 0) / 4294967296; };
  const rgb = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
  const mix = (a, b, t) => 'rgb(' + a.map((v, i) => Math.round(v + (b[i] - v) * t)).join(',') + ')';
  const rnd = (a, b) => a + Math.random() * (b - a);

  // ---------- 数字（出どころはページ下の「参考にした資料」） ----------
  const AVG_STEPS = 7071;            // 厚生労働省 令和6年 国民健康・栄養調査（20歳以上の平均）
  const YU = 0.8 / 1.9;              // 東京〜有楽町 0.8km ÷ 東京〜新橋 1.9km
  const SEGS = [                     // [名前, km, r=往復 l=周 o=片道]
    ['東京〜有楽町', 0.8, 'r'], ['東京〜品川', 6.8, 'r'], ['東京〜新横浜', 28.8, 'r'], ['山手線', 34.5, 'l'],
    ['東京〜名古屋', 366.0, 'o'], ['東京〜京都', 513.6, 'o'], ['東京〜新大阪', 552.6, 'o'],
  ];
  const st = { mode: 'km', dayKm: 5, steps: AVG_STEPS, stride: 70, days: 7, oneWay: 1.9, goal: 10 };

  // ---------- 計算 ----------
  const dayM = () => Math.max(1, st.mode === 'km' ? st.dayKm * 1000 : st.steps * st.stride / 100);
  function calc() {
    const dM = dayM(), one = Math.max(10, Math.round(st.oneWay * 1000)), loop = one * 2, total = Math.round(dM * st.days);
    const full = Math.floor(total / loop), rem = total - full * loop, out = rem <= one, pos = out ? rem : loop - rem;
    return { dM, one, loop, total, full, rem, out, pos, ratio: total / loop, frac: pos / one, days: st.days };
  }
  const fk = m => { const k = m / 1000; return k.toLocaleString('ja-JP', { maximumFractionDigits: k < 100 ? 2 : k < 1000 ? 1 : 0 }); };
  const fn = (v, d) => v.toLocaleString('ja-JP', { maximumFractionDigits: d });
  const fx = (v, d) => v.toLocaleString('ja-JP', { minimumFractionDigits: d, maximumFractionDigits: d });
  function spot(f) { return f < .04 ? '東京駅のすぐ近く' : f > .96 ? '新橋駅のすぐ近く' : Math.abs(f - YU) < .04 ? '有楽町駅のあたり' : f < YU ? '東京駅と有楽町駅のあいだ' : '有楽町駅と新橋駅のあいだ'; }
  function where(r) {
    if (r.rem === 0) return r.full ? 'ちょうど東京駅に戻ったところ' : 'まだ東京駅';
    if (r.rem === r.one) return `${r.full + 1}往復目で、ちょうど新橋駅についたところ`;
    return `${r.full + 1}往復目の${r.out ? '行き' : '帰り'}の途中（${spot(r.frac)}）`;
  }
  const dayLabel = r => st.mode === 'km' ? `${fk(r.dM)}km` : `${fn(st.steps, 0)}歩（${fk(r.dM)}km）`;
  function resultText(r) { return `1日${dayLabel(r)}を${st.days}日歩くと、東京〜新橋を${fn(r.full, 0)}往復${r.rem ? `と${fk(r.rem)}km` : 'ちょうど'}（合計${fk(r.total)}km）`; }
  function reverse(r) {
    const need = st.goal * r.loop, d = Math.max(1, Math.ceil(need / r.dM - 1e-9)), per = Math.ceil(need / st.days / 10 - 1e-9) / 100;
    return { need, days: d, perDayKm: per, perDaySteps: Math.ceil(per * 100000 / st.stride - 1e-9) };
  }
  function render() {
    const r = calc();
    $('tsHead').innerHTML = `1日 <b>${dayLabel(r)}</b> を <b>${fn(st.days, 0)}日</b> 歩くと、東京〜新橋を <b class="big">${fn(r.full, 0)}往復</b>${r.rem ? ` と ${fk(r.rem)}km` : ' ちょうど'}`;
    $('mTrip').innerHTML = fn(r.ratio, r.ratio < 100 ? 2 : 1) + '<small>往復</small>';
    $('mTotal').innerHTML = fk(r.total) + '<small>km</small>';
    $('mSteps').innerHTML = fn(Math.round(r.total * 100 / st.stride), 0) + '<small>歩</small>';
    $('mStepsL').textContent = `合計の歩数（歩幅${st.stride}cm）`;
    $('mPos').innerHTML = fk(r.pos) + '<small>km</small>';
    $('tsNote').textContent = `🚶 最後は、${where(r)}にいます。片道${fk(r.one)}km・1往復${fk(r.loop)}kmで計算しています。`;
    $('vStepsKm').textContent = `（歩幅${st.stride}cmで ${fk(st.steps * st.stride / 100)}km）`;
    const v = reverse(r);
    $('tsRev1').innerHTML = `${fn(st.goal, 0)}往復（${fk(v.need)}km）するには、1日${dayLabel(r)}のペースで <b>${fn(v.days, 0)}日</b> かかります（${v.days > 1 ? `${fn(v.days - 1, 0)}日目までで${fk(Math.round(r.dM * (v.days - 1)))}km、` : ''}${fn(v.days, 0)}日目に届きます）。`;
    $('tsRev2').innerHTML = `いまの日数（${fn(st.days, 0)}日）で${fn(st.goal, 0)}往復したいときは、1日 <b>${fn(v.perDayKm, 2)}km</b>（歩幅${st.stride}cmで${fn(v.perDaySteps, 0)}歩）歩けば届きます。`;
    $('tsCmpLead').textContent = `合計${fk(r.total)}kmを、ほかの区間におきかえると、こうなります。`;
    $('tsCmp').innerHTML = SEGS.map(([n, km, k]) => {
      const x = r.total / (km * 1000 * (k === 'r' ? 2 : 1));
      const txt = k === 'r' ? `${fx(x, x < 10 ? 2 : 1)}往復` : k === 'l' ? `${fx(x, x < 10 ? 2 : 1)}周` : x < 1 ? `片道の${fx(x * 100, x < .1 ? 2 : 1)}%` : `片道${fx(x, 2)}回ぶん`;
      return `<div class="ts-row"><span class="n">${n}<small>${k === 'l' ? '1周' : '片道'}${km.toFixed(1)}km</small></span><span class="bar"><i class="${x >= 1 ? 'full' : ''}" style="width:${Math.min(100, x * 100).toFixed(1)}%"></i></span><b>${txt}</b></div>`;
    }).join('');
  }

  // ---------- アニメの状態 ----------
  const RH = 340, XT = 300, XS = 1900, WW = 2200, XY = XT + (XS - XT) * YU, FY = 244, ONE_SEC = 20, SLEEP = 2.4, CX = [760, 1420];
  let R = calc(), walked = 0, day = 0, phase = 'walk', sleepLeft = 0, playing = true, speed = 4, amb = 0, wph = 0, cam = 0, camInit = false;
  let jump = 0, banner = null, bub = [], parts = [], talkT = 3, arrS = -9, arrT = -9, fwT = 0, zT = 0, swT = 0, smT = 0, lfT = 2;
  let trains = [{ type: 'ya', dir: 1, n: 6, v: 280, x: 520 }], trT = 2, shT = 4, cars = [], carT = [0, .6], cross = [], pedPrev = ['r', 'r'];
  const LR = [], LG = [], LS = [];

  function wstate() {
    const m = walked % R.loop, out = m <= R.one, pos = out ? m : R.loop - m;
    return { pos, dir: out ? 1 : -1, x: XT + pos / R.one * (XS - XT), trips: Math.floor(walked / R.loop + 1e-9), today: clamp(walked - day * R.dM, 0, R.dM) };
  }
  const fastSky = () => R.dM / R.one * ONE_SEC / speed < 1.5;
  function simHour() { return phase === 'done' ? 21 : phase === 'sleep' ? (21 + 9 * (1 - sleepLeft / SLEEP)) % 24 : 6 + 15 * clamp((walked - day * R.dM) / R.dM, 0, 1); }
  function skyHour() { return phase !== 'done' && fastSky() ? (6 + amb * 3) % 24 : simHour(); }
  function fatigue(w) { return phase === 'sleep' ? 0 : clamp(w.today / 25000 + .3 * w.today / R.dM, 0, 1); }

  function say(who, text, dur) { bub = bub.filter(b => b.who !== who); bub.push({ who, text, t: amb + (dur || 2.6) }); }
  function setBanner(text, sub, dur, hold) { banner = { text, sub, t0: amb, t: amb + dur, hold: !!hold }; }
  function burst(x, y, n) { const cols = ['#ef4444', '#f59e0b', '#22c55e', '#3b82f6', '#ec4899', '#fde047']; for (let i = 0; i < n; i++) parts.push({ k: 'conf', x: x + rnd(-30, 30), y: y + rnd(-10, 10), vx: rnd(-70, 70), vy: rnd(-120, -30), g: 170, t: 0, life: rnd(1.4, 2.4), col: cols[i % cols.length], sz: rnd(2, 4), rot: rnd(0, 6), vr: rnd(-9, 9) }); }
  function steam(x, y, n) { for (let i = 0; i < n; i++) parts.push({ k: 'steam', x: x + rnd(-3, 3), y: y - i * 2, vx: rnd(-6, 10), vy: rnd(-34, -18), g: 0, t: -i * .08, life: rnd(1.2, 2), sz: rnd(4, 7) }); }
  function arrive(k) {
    const slow = speed <= 4;
    if (k % 2) {
      arrS = amb; steam(1974, 156, slow ? 10 : 3);
      setBanner('新橋で折り返し', `${fn((k + 1) / 2, 0)}往復目の半分まで来ました`, 1.4);
      if (slow) { say('w', '新橋についた。…帰るか。'); say('rep', `「${fn((k + 1) / 2, 0)}回目ですよね？」`, 3); parts.push({ k: 'txt', x: 1974, y: 140, vx: 0, vy: -14, g: 0, t: 0, life: 1.8, txt: 'ポーッ', col: '#111827' }); }
    } else {
      arrT = amb; burst(XT, 170, slow ? 46 : 14);
      setBanner(`🎉 ${fn(k / 2, 0)}往復 達成！`, '東京駅に戻りました', 1.8);
      if (slow) { say('w', '東京駅だ。…また行くか。'); say('staff', `おかえりなさい（${fn(k / 2, 0)}往復）`, 3); }
    }
  }
  function finish() {
    phase = 'done'; const r = R;
    setBanner(`${fn(r.days, 0)}日で ${fn(r.full, 0)}往復${r.rem ? ` と ${fk(r.rem)}km` : ' ちょうど'}`, `合計${fk(r.total)}km ・ ${where(r)}`, 1e9, true);
    burst(wstate().x, 170, 60); say('w', r.full ? 'おつかれさまでした。' : '1往復もできなかった…。', 5);
  }
  function simAdvance(t) {
    const v = R.one / ONE_SEC; let guard = 0;
    while (t > 1e-9 && phase !== 'done' && guard++ < 20000) {
      if (phase === 'sleep') {
        const d = Math.min(t, sleepLeft); sleepLeft -= d; t -= d;
        if (sleepLeft <= 1e-9) { day++; phase = 'walk'; if (speed <= 4) say('w', `${day + 1}日目の朝。今日も歩きます。`); }
      } else {
        const end = day + 1 >= R.days ? R.total : Math.min(R.total, (day + 1) * R.dM);
        const d = Math.min(t * v, end - walked), k0 = Math.floor(walked / R.one + 1e-9);
        walked += d; t -= d / v;
        if (walked >= end - 1e-6) walked = end;
        const k1 = Math.floor(walked / R.one + 1e-9); if (k1 > k0) arrive(k1);
        if (walked >= end) { if (day + 1 >= R.days) finish(); else { phase = 'sleep'; sleepLeft = SLEEP; if (speed <= 4) say('w', '今日はここまで。ここで寝ます。', 2); } }
      }
    }
  }

  // ---------- まわりの動き ----------
  const R0 = rng(20261203);
  const SKY = []; { let x = -80; while (x < 1300) { const w = 26 + R0() * 46, h = 46 + R0() * 100; SKY.push({ x, w, h, tone: R0(), id: Math.floor(R0() * 9999), ant: R0() < .28 }); x += w + 1 + R0() * 9; } }
  const CLOUDS = Array.from({ length: 6 }, () => ({ x: R0() * 1.4, y: 14 + R0() * 70, s: .6 + R0() * .8, v: .006 + R0() * .01 }));
  const STARS = Array.from({ length: 70 }, () => ({ x: R0(), y: R0() * 130, p: R0() * 6, s: .5 + R0() }));
  const TREES = []; for (let x = 560; x < 1800; x += 118) { if (Math.abs(x - XY) < 70 || CX.some(q => Math.abs(q - x) < 44)) continue; TREES.push(x + (R0() - .5) * 20); }
  const LAMPS = []; for (let x = 60; x < WW; x += 205) LAMPS.push(x);
  const SKIN = '#f1c9a5';
  const LOOKS = {
    sal: { shirt: '#334155', pants: '#1e293b', pants2: '#0f172a', skin: SKIN, hair: '#111827', brief: '#3f2d20' },
    sal2: { shirt: '#64748b', pants: '#475569', pants2: '#334155', skin: '#e9bd96', hair: '#374151', brief: '#111827' },
    lady: { shirt: '#e879a6', pants: '#57534e', pants2: '#44403c', skin: '#f6d5b8', hair: '#5b3a1e', long: 1, brief: '#b45309' },
    stu: { shirt: '#f8fafc', pants: '#1e3a8a', pants2: '#172554', skin: SKIN, hair: '#111827', pack: '#0ea5e9' },
    jog: { shirt: '#f97316', pants: '#111827', pants2: '#030712', skin: '#e9bd96', hair: '#1f2937', shoe: '#22d3ee' },
    dogw: { shirt: '#84cc16', pants: '#6b7280', pants2: '#4b5563', skin: SKIN, hair: '#9ca3af' },
    old: { shirt: '#a78bfa', pants: '#78716c', pants2: '#57534e', skin: SKIN, hair: '#e5e7eb' },
  };
  const ME = { shirt: '#0ea5a4', shirt2: '#0b8584', pants: '#3b4656', pants2: '#252e3a', skin: '#f3cfab', cap: '#ef4444', pack: '#fbbf24', shoe: '#f8fafc' };
  const STAFF = { shirt: '#1e3a8a', pants: '#1e293b', pants2: '#0f172a', skin: SKIN, cap: '#172554' };
  const REP = { shirt: '#dc2626', pants: '#1f2937', pants2: '#111827', skin: '#f6d5b8', hair: '#3f2a1a', long: 1 };
  const CAM = { shirt: '#525252', pants: '#262626', pants2: '#171717', skin: SKIN, cap: '#404040' };
  const DRUNK = { shirt: '#f1f5f9', pants: '#334155', pants2: '#1e293b', skin: '#f3b9a0', hair: '#111827', tie: 1, red: .55, brief: '#eab308' };
  const NP = ['sal', 'lady', 'stu', 'sal2', 'jog', 'dogw', 'sal', 'old', 'lady', 'sal2', 'stu'].map((k, i) => ({ kind: k, look: LOOKS[k], x: 80 + R0() * (WW - 160), y: i % 2 ? 252 : 232, dir: R0() < .5 ? 1 : -1, v: k === 'jog' ? 74 : k === 'old' ? 16 : 24 + R0() * 14, ph: R0() * 6 }));
  const DR = [{ x: XS - 150, dir: 1, ph: 0, y: 232 }, { x: XS - 60, dir: -1, ph: 2, y: 252 }];
  const PIG = Array.from({ length: 6 }, (_, i) => ({ bx: XT + 96 + i * 11 + R0() * 5, by: 246 + R0() * 8, p: R0() * 6, vx: (R0() - .3) * 70, vy: 60 + R0() * 40 }));
  let pigS = 'g', pigT = 0;

  function sig(i) { const t = (amb + i * 5.5) % 13; return t < 6 ? ['g', 'r'] : t < 7.2 ? ['y', 'r'] : t < 7.7 ? ['r', 'r'] : t < 11.1 ? ['r', 'g'] : t < 12.4 ? ['r', Math.floor(amb * 5) % 2 ? 'g' : 'o'] : ['r', 'r']; }
  function spawnCar(lane) {
    const dir = lane ? -1 : 1, x = dir > 0 ? -90 : WW + 90; if (cars.some(q => q.lane === lane && Math.abs(q.x - x) < 130)) return;
    const u = Math.random(), kind = u < .16 ? 'bus' : u < .4 ? 'taxi' : u < .52 ? 'truck' : 'car';
    const col = kind === 'taxi' ? ['#1e293b', '#facc15', '#15803d'][Math.floor(Math.random() * 3)] : ['#e2e8f0', '#94a3b8', '#b91c1c', '#1d4ed8', '#f8fafc', '#0f766e'][Math.floor(Math.random() * 6)];
    cars.push({ lane, x, v: 150, v0: rnd(140, 200), kind, col, len: kind === 'bus' ? 88 : kind === 'truck' ? 50 : 44, rot: 0 });
  }
  function updCars(dt) {
    for (const lane of [0, 1]) {
      carT[lane] -= dt; if (carT[lane] <= 0) { carT[lane] = rnd(1.4, 4.2); spawnCar(lane); }
      const dir = lane ? -1 : 1, arr = cars.filter(q => q.lane === lane).sort((a, b) => dir * (b.x - a.x)); let ahead = null;
      for (const q of arr) {
        let lim = q.v0;
        CX.forEach((sx, i) => { const d = dir * (sx - dir * 31 - q.x) - q.len / 2; if (sig(i)[0] !== 'g' && d > -6 && d < 120) lim = Math.min(lim, Math.max(0, d * 2.4)); });
        if (ahead) lim = Math.min(lim, Math.max(0, (dir * (ahead.x - q.x) - (ahead.len + q.len) / 2 - 9) * 2.6));
        q.v += clamp(lim - q.v, -460 * dt, 150 * dt); q.x += dir * q.v * dt; q.rot += q.v * dt / 3.4; ahead = q;
      }
    }
    cars = cars.filter(q => q.x > -160 && q.x < WW + 160);
  }
  function updTrains(dt) {
    trT -= dt; if (trT <= 0) { trT = rnd(2.4, 6); const dir = Math.random() < .5 ? 1 : -1, ty = ['ya', 'ke', 'to'][Math.floor(Math.random() * 3)]; if (!trains.some(t => t.type !== 'sh' && t.dir === dir)) trains.push({ type: ty, dir, n: ty === 'to' ? 7 : 6, v: rnd(240, 320), x: dir > 0 ? cam - 60 : cam + vw + 60 }); }
    shT -= dt; if (shT <= 0) { shT = rnd(7, 14); const dir = Math.random() < .5 ? 1 : -1; if (!trains.some(t => t.type === 'sh')) trains.push({ type: 'sh', dir, n: 6, v: 410, x: dir > 0 ? cam - 60 : cam + vw + 60 }); }
    for (const t of trains) t.x += t.dir * t.v * dt;
    trains = trains.filter(t => { const len = t.n * (t.type === 'sh' ? 86 : 70); return t.dir > 0 ? t.x - len < cam + vw + 500 : t.x + len > cam - 500; });
  }
  function updPeople(dt, w, nt) {
    for (const p of NP) { p.x += p.dir * p.v * dt; p.ph += dt * (p.kind === 'jog' ? 12 : 5 + p.v * .08); if (p.x < -50) { p.x = WW + 40; } if (p.x > WW + 50) { p.x = -40; } }
    for (let i = NP.length - 1; i >= 0; i--) if (NP[i].temp && (NP[i].x < -30 || NP[i].x > WW + 30)) NP.splice(i, 1);
    for (const d of DR) { d.ph += dt * 2.6; d.x += d.dir * 9 * dt; if (d.x < XS - 300) d.dir = 1; if (d.x > XS + 40) d.dir = -1; }
    CX.forEach((sx, i) => {
      const p = sig(i)[1];
      if (p === 'g' && pedPrev[i] === 'r') { const n = 1 + Math.floor(Math.random() * 3), keys = Object.keys(LOOKS); for (let j = 0; j < n; j++) { const up = Math.random() < .4; cross.push({ x: sx + rnd(-14, 14), y: up ? 318 : 254, vy: (up ? -1 : 1) * rnd(22, 30), ph: rnd(0, 6), kind: keys[Math.floor(Math.random() * 4)], dir: Math.random() < .5 ? 1 : -1, i }); } }
      pedPrev[i] = p === 'o' ? 'g' : p;
    });
    for (let i = cross.length - 1; i >= 0; i--) {
      const q = cross[i], hurry = sig(q.i)[1] !== 'g' ? 1.8 : 1; q.y += q.vy * hurry * dt; q.ph += dt * 8 * hurry;
      if (q.y > 330) cross.splice(i, 1);
      else if (q.y < 252) { NP.push({ kind: q.kind, look: LOOKS[q.kind], x: q.x, y: 252, dir: q.dir, v: 28, ph: q.ph, temp: 1 }); cross.splice(i, 1); }
    }
    // ハト
    pigT += dt; const cxp = XT + 125;
    if (pigS === 'g' && phase === 'walk' && Math.abs(w.x - cxp) < 34) { pigS = 'f'; pigT = 0; }
    else if (pigS === 'f' && pigT > 1.8) { pigS = 'a'; pigT = 0; } else if (pigS === 'a' && pigT > 4 && Math.abs(w.x - cxp) > 90) { pigS = 'r'; pigT = 0; } else if (pigS === 'r' && pigT > 1.4) { pigS = 'g'; pigT = 0; }
  }
  const LINES = ['めっちゃ近い。', 'さっきも見たな、このビル。', 'なぜ歩いているんだろう。', '電車は速いなあ…。', 'ハトに顔をおぼえられた気がする。', '信号の変わるタイミングがわかってきた。', 'また有楽町だ。'];
  const TIRED = ['足が棒のようだ…。', 'そろそろ電車に乗りたい。', 'くつのかかとがへってきた。'];
  const NIGHT = ['夜の新橋はにぎやかだ。', 'ちょうちんの明かりにさそわれる…。'];
  function updFx(dt, w, nt) {
    const f = fatigue(w), hr = skyHour();
    if (phase === 'walk' && playing) {
      wph += dt * 7.6 * Math.min(2.6, Math.pow(speed, .5)) * (1 - .3 * f);
      talkT -= dt; if (talkT <= 0 && speed <= 4) { talkT = rnd(6, 10); const pool = f > .6 ? TIRED : nt > .7 && w.pos / R.one > .7 ? NIGHT : LINES; if (!bub.some(b => b.who === 'w')) say('w', pool[Math.floor(Math.random() * pool.length)]); }
      swT -= dt; if (f > .35 && swT <= 0) { swT = .5 - .3 * f; parts.push({ k: 'sweat', x: w.x - w.dir * 3, y: FY - 50, vx: -w.dir * rnd(8, 26), vy: rnd(-30, -12), g: 150, t: 0, life: .7 }); }
      if (speed >= 16) parts.push({ k: 'dust', x: w.x - w.dir * 8, y: FY - 1, vx: -w.dir * rnd(20, 60), vy: rnd(-14, -4), g: 0, t: 0, life: .5, sz: rnd(2, 4) });
    }
    if (phase === 'sleep') { zT -= dt; if (zT <= 0) { zT = .45; parts.push({ k: 'txt', x: w.x + 14, y: FY - 16, vx: rnd(4, 9), vy: -20, g: 0, t: 0, life: 1.5, txt: 'Z', col: '#e0e7ff' }); } }
    if (phase === 'done') { fwT -= dt; if (fwT <= 0) { fwT = rnd(.5, 1.1); const x = cam + rnd(.1, .9) * vw, y = rnd(24, 86), col = ['255,120,120', '255,220,120', '140,220,255', '190,255,170', '255,160,240'][Math.floor(Math.random() * 5)]; for (let i = 0; i < 30; i++) { const a = i / 30 * TAU, s = rnd(26, 60); parts.push({ k: 'fw', x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s, g: 26, t: 0, life: rnd(.9, 1.5), col }); } } }
    smT -= dt; if (smT <= 0 && hr > 15.5 && hr < 22) { smT = .35; parts.push({ k: 'steam', x: XY - 44 + rnd(-2, 2), y: 196, vx: rnd(-4, 6), vy: rnd(-16, -9), g: 0, t: 0, life: rnd(1.6, 2.4), sz: rnd(2.5, 4) }); }
    lfT -= dt; if (lfT <= 0 && TREES.length) { lfT = rnd(1.2, 3); const x = TREES[Math.floor(Math.random() * TREES.length)]; if (x > cam - 20 && x < cam + vw + 20) parts.push({ k: 'leaf', x: x + rnd(-12, 12), y: 186, vx: rnd(-12, 4), vy: rnd(10, 18), g: 4, t: 0, life: 3, rot: rnd(0, 6), vr: rnd(-4, 4), col: Math.random() < .5 ? '#65a30d' : '#ca8a04' }); }
    for (let i = parts.length - 1; i >= 0; i--) { const p = parts[i]; p.t += dt; if (p.t < 0) continue; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += (p.g || 0) * dt; if (p.rot != null) p.rot += (p.vr || 0) * dt; if (p.k === 'leaf') { p.vx += Math.sin(p.t * 5) * 30 * dt; if (p.y > 250) { p.vy = 0; p.vx *= .9; p.vr = 0; } } if (p.t > p.life) parts.splice(i, 1); }
    if (parts.length > 700) parts.splice(0, parts.length - 700);
    if (jump > 0) jump = Math.max(0, jump - dt * 2.2);
    bub = bub.filter(b => b.t > amb);
    if (banner && !banner.hold && banner.t < amb) banner = null;
  }
  function camTarget(w) {   // 新橋の近くでは、SLが見えるように少し右を映す
    const f = w.pos / R.one; let cx = w.x + w.dir * vw * .1;
    if (f > .86) { const g = (f - .86) / .14; cx += (w.x + Math.min(vw * .3, 120) - cx) * g * g * (3 - 2 * g); }
    return clamp(cx - vw / 2, 0, Math.max(0, WW - vw));
  }
  function tick(dt) {
    amb += dt;
    if (playing) simAdvance(dt * speed);
    const w = wstate(), nt = nightAt(skyHour());
    updTrains(dt); updCars(dt); updPeople(dt, w, nt); updFx(dt, w, nt);
    const tgt = camTarget(w);
    if (!camInit) { cam = tgt; camInit = true; } else cam += (tgt - cam) * Math.min(1, dt * (2.5 + speed * .5));
  }

  // ---------- 空の色 ----------
  const SKYK = [[0, '#0a0f2e', '#18214d'], [4.6, '#0a0f2e', '#232c5c'], [5.6, '#3d4d8f', '#f2a488'], [6.6, '#69b0ea', '#fde3c2'], [9, '#3f9ee8', '#cdeaff'], [15, '#3f9ee8', '#cdeaff'], [16.6, '#5a8fd8', '#ffdba6'], [17.8, '#6658a6', '#ff9a64'], [18.7, '#2a2e6a', '#c4607a'], [19.6, '#0d1338', '#2a2f66'], [24, '#0a0f2e', '#18214d']].map(k => [k[0], rgb(k[1]), rgb(k[2])]);
  function skyAt(h) { let i = 0; while (i < SKYK.length - 2 && h >= SKYK[i + 1][0]) i++; const a = SKYK[i], b = SKYK[i + 1], t = clamp((h - a[0]) / (b[0] - a[0]), 0, 1); return [mix(a[1], b[1], t), mix(a[2], b[2], t)]; }
  function nightAt(h) { return h < 4.8 ? 1 : h < 6.6 ? 1 - (h - 4.8) / 1.8 : h < 16.8 ? 0 : h < 19.4 ? (h - 16.8) / 2.6 : 1; }

  // ---------- 描く：部品 ----------
  let dpr = 1, S = 1, vw = 560, vx0 = 0, vx1 = 560;
  function size() { const w = cv.clientWidth || 600, h = cv.clientHeight || 360; dpr = Math.min(2, window.devicePixelRatio || 1); const W = Math.round(w * dpr), Hh = Math.round(h * dpr); if (cv.width !== W || cv.height !== Hh) { cv.width = W; cv.height = Hh; } S = h / RH; vw = w / S; }
  function rr(x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.lineTo(x + w - r, y); c.quadraticCurveTo(x + w, y, x + w, y + r); c.lineTo(x + w, y + h - r); c.quadraticCurveTo(x + w, y + h, x + w - r, y + h); c.lineTo(x + r, y + h); c.quadraticCurveTo(x, y + h, x, y + h - r); c.lineTo(x, y + r); c.quadraticCurveTo(x, y, x + r, y); c.closePath(); }
  function glow(x, y, r, col, a) { const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(${col},${a})`); g.addColorStop(1, `rgba(${col},0)`); c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2); }
  const GSP = {};   // 明かりのにじみは、色ごとに小さな絵を作って使い回す（速くするため）
  function glowImg(col) { let g = GSP[col]; if (!g) { g = GSP[col] = document.createElement('canvas'); g.width = g.height = 64; const x = g.getContext('2d'), gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, `rgba(${col},1)`); gr.addColorStop(1, `rgba(${col},0)`); x.fillStyle = gr; x.fillRect(0, 0, 64, 64); } return g; }
  function brick(x, y, w, h, col) { c.fillStyle = col; c.fillRect(x, y, w, h); c.fillStyle = 'rgba(0,0,0,.08)'; for (let yy = y + 3; yy < y + h; yy += 4) c.fillRect(x, yy, w, .6); }
  function archWin(x, y, w, h, lit) { c.fillStyle = '#efe5d2'; c.fillRect(x - .8, y - .5, w + 1.6, h + .5); c.beginPath(); c.arc(x + w / 2, y, w / 2 + .8, Math.PI, TAU); c.fill(); c.fillStyle = '#31465a'; c.fillRect(x, y, w, h - .8); c.beginPath(); c.arc(x + w / 2, y, w / 2, Math.PI, TAU); c.fill(); if (lit) LR.push([x, y - w / 2 + .6, w, h + w / 2 - 1.4, '#fcd34d']); }

  function person(x, y, sc, dir, ph, o) {
    const amp = o.amp == null ? 1 : o.amp, sw = Math.sin(ph), bob = -Math.abs(Math.cos(ph)) * 1.5 * amp, hy = -21 + bob;
    c.save(); c.translate(x, y - (o.up || 0)); c.scale(sc * dir, sc); if (o.sway) c.rotate(o.sway);
    c.lineCap = 'round'; c.lineJoin = 'round';
    const leg = (s, col) => {
      const a = s * sw * .6 * amp, bend = Math.max(0, s * Math.cos(ph)) * .9 * amp;
      const kx = Math.sin(a) * 10.5, ky = hy + Math.cos(a) * 10.5, fx = kx + Math.sin(a - bend) * 10.5, fy = Math.min(-1.4, ky + Math.cos(a - bend) * 10.5);
      c.strokeStyle = col; c.lineWidth = 4.8; c.beginPath(); c.moveTo(0, hy); c.lineTo(kx, ky); c.lineTo(fx, fy); c.stroke();
      c.fillStyle = o.shoe || '#1f2937'; c.beginPath(); c.ellipse(fx + 1.6, fy + .2, 3.7, 2, 0, 0, TAU); c.fill();
    };
    leg(-1, o.pants2 || o.pants); leg(1, o.pants);
    c.translate(0, hy); c.rotate(o.lean || 0);
    const arm = (s, col) => {
      const a = o.armUp ? -2.7 + s * .3 + Math.sin(amb * 9 + s) * .18 : o.point && s > 0 ? 1.35 : -s * sw * .65 * amp * (o.armAmp == null ? 1 : o.armAmp);
      const el = o.armUp ? -.25 : o.point && s > 0 ? .1 : .3 + Math.max(0, -s * sw) * .5;
      const ex = Math.sin(a) * 7.5, ey = -15.5 + Math.cos(a) * 7.5, hx = ex + Math.sin(a + el) * 7, hy2 = ey + Math.cos(a + el) * 7;
      c.strokeStyle = col; c.lineWidth = 3.6; c.beginPath(); c.moveTo(0, -15.5); c.lineTo(ex, ey); c.lineTo(hx, hy2); c.stroke();
      c.fillStyle = o.skin; c.beginPath(); c.arc(hx, hy2, 2.1, 0, TAU); c.fill(); return [hx, hy2];
    };
    arm(-1, o.shirt2 || o.shirt);
    if (o.pack) { c.fillStyle = o.pack; rr(-10.8, -17.5, 7.4, 14, 3); c.fill(); c.fillStyle = 'rgba(0,0,0,.15)'; c.fillRect(-10.2, -9, 6, 1.2); }
    c.fillStyle = o.shirt; rr(-5.6, -18.5, 11.2, 20.5, 4.5); c.fill();
    c.save(); c.translate(0, -19); c.rotate(o.headDown || 0);
    c.fillStyle = o.skin; c.beginPath(); c.arc(.8, -6.2, 6.2, 0, TAU); c.fill();
    if (o.cap) { c.fillStyle = o.cap; c.beginPath(); c.arc(.8, -7.3, 6.5, Math.PI, TAU); c.fill(); rr(.8, -8.4, 9.6, 2.3, 1); c.fill(); }
    else { c.fillStyle = o.hair || '#1f2937'; c.beginPath(); c.arc(.4, -7.6, 6.4, Math.PI * .92, TAU * 1.03); c.fill(); if (o.long) c.fillRect(-5.9, -8, 3.6, 9.5); }
    c.fillStyle = '#1f2937'; c.strokeStyle = '#1f2937';
    if (o.tired > .6) { c.lineWidth = .9; c.beginPath(); c.moveTo(2.2, -6.9); c.lineTo(4.9, -6); c.stroke(); c.beginPath(); c.ellipse(4.4, -2.8, 1.2, 1.7, 0, 0, TAU); c.fill(); }
    else { c.beginPath(); c.arc(3.7, -6.5, .95, 0, TAU); c.fill(); c.lineWidth = .8; c.beginPath(); c.arc(3.7, -4, 1.7, .2, 1.5); c.stroke(); }
    if (o.red) { c.fillStyle = `rgba(239,68,68,${o.red})`; c.beginPath(); c.ellipse(1.8, -4.1, 2.6, 1.8, 0, 0, TAU); c.fill(); }
    if (o.tie) { const fl = Math.sin(amb * 5) * 1.5; c.fillStyle = '#dc2626'; c.fillRect(-5.6, -10.6, 12.8, 2.2); c.beginPath(); c.moveTo(-5.2, -9.6); c.lineTo(-10.6, -6 + fl); c.lineTo(-9.6, -3.4 + fl); c.lineTo(-4.6, -8.4); c.fill(); }
    c.restore();
    const hand = arm(1, o.shirt);
    if (o.brief) { c.fillStyle = o.brief; rr(hand[0] - 5, hand[1] + 1, 10, 7.5, 1.2); c.fill(); }
    if (o.mic) { c.strokeStyle = '#111827'; c.lineWidth = 1.4; c.beginPath(); c.moveTo(hand[0], hand[1]); c.lineTo(hand[0] + 5, hand[1] - 3); c.stroke(); c.fillStyle = '#374151'; c.beginPath(); c.arc(hand[0] + 6, hand[1] - 3.6, 2, 0, TAU); c.fill(); }
    if (o.tvcam) { c.fillStyle = '#1f2937'; rr(0, -22, 13, 7, 1.5); c.fill(); c.fillStyle = '#60a5fa'; c.fillRect(12, -20.5, 2.6, 4); c.fillStyle = '#ef4444'; c.beginPath(); c.arc(3, -23, 1, 0, TAU); c.fill(); }
    c.restore();
  }
  function dog(x, y, dir, ph) {
    c.save(); c.translate(x, y); c.scale(dir, 1); c.strokeStyle = '#b45309'; c.lineWidth = 2.2; c.lineCap = 'round';
    for (const [lx, s] of [[-5, 1], [-3.4, -1], [4, -1], [5.6, 1]]) { const a = Math.sin(ph * 1.6) * .6 * s; c.beginPath(); c.moveTo(lx, -6); c.lineTo(lx + Math.sin(a) * 5.5, -6 + Math.cos(a) * 5.5); c.stroke(); }
    c.fillStyle = '#d97706'; c.beginPath(); c.ellipse(0, -8, 8, 4.2, 0, 0, TAU); c.fill(); c.beginPath(); c.arc(8.5, -12, 4, 0, TAU); c.fill();
    c.beginPath(); c.moveTo(6, -15); c.lineTo(7, -18.5); c.lineTo(9.4, -15.2); c.fill();
    c.fillStyle = '#fef3c7'; c.beginPath(); c.ellipse(11.4, -11, 2.2, 1.6, 0, 0, TAU); c.fill();
    c.fillStyle = '#111'; c.beginPath(); c.arc(13, -11.6, .8, 0, TAU); c.fill(); c.beginPath(); c.arc(9.6, -13, .7, 0, TAU); c.fill();
    c.strokeStyle = '#d97706'; c.lineWidth = 2.4; c.beginPath(); c.arc(-9, -12.5, 3.2, .6, 4.4 + Math.sin(ph * 2) * .5); c.stroke(); c.restore();
  }
  function shadow(x, y, rx, a) { c.fillStyle = `rgba(0,0,0,${a})`; c.beginPath(); c.ellipse(x, y, rx, 2.4, 0, 0, TAU); c.fill(); }

  const TCOL = { ya: ['#9acd32', '#9acd32'], ke: ['#00a7e3', '#00a7e3'], to: ['#f08a1c', '#2e8b3c'] };
  function train(t, nt) {
    const sh = t.type === 'sh', y = sh ? 74 : 101 + (t.dir < 0 ? 1.5 : 0), h = sh ? 20 : 27, cl = sh ? 86 : 70, L = cl - 2;
    for (let i = 0; i < t.n; i++) {
      const xa = t.x - t.dir * i * cl, lo = Math.min(xa, xa - t.dir * L); if (lo + L < vx0 - 10 || lo > vx1 + 10) continue;
      const mir = i === t.n - 1 && i > 0, nose = i === 0 || mir, xb = xa - t.dir * L;
      const X = lx => mir ? xb + t.dir * lx : xa - t.dir * lx, RX = (lx, w) => Math.min(X(lx), X(lx + w));
      if (sh) {
        c.fillStyle = '#f8fafc'; c.beginPath();
        if (nose) { c.moveTo(X(0), y + h - 3); c.bezierCurveTo(X(5), y + h - 10, X(15), y + 3, X(32), y); } else c.moveTo(X(0), y);
        c.lineTo(X(L), y); c.lineTo(X(L), y + h); c.lineTo(X(nose ? 2 : 0), y + h); c.closePath(); c.fill();
        c.fillStyle = '#1d4ed8'; c.fillRect(RX(nose ? 12 : 0, L - (nose ? 12 : 0)), y + h * .58, L - (nose ? 12 : 0), 2.2);
        c.fillStyle = '#334155'; for (let lx = nose ? 38 : 6; lx < L - 5; lx += 7) { c.fillRect(RX(lx, 4.4), y + 5.5, 4.4, 4); if (nt > .05) LR.push([RX(lx, 4.4), y + 5.5, 4.4, 4, '#fff3c4']); }
        if (nose) { c.beginPath(); c.moveTo(X(20), y + 6.5); c.lineTo(X(29), y + 2.6); c.lineTo(X(31), y + 6.5); c.closePath(); c.fill(); if (i === 0 && nt > .05) LG.push([X(3), y + h - 5, 12, '255,250,220', .9]); }
      } else {
        const col = TCOL[t.type];
        c.fillStyle = '#d5dbe1'; rr(lo, y, L, h, 2.2); c.fill();
        c.fillStyle = '#b9c1c9'; c.fillRect(lo, y - 2, L, 2.4);
        c.fillStyle = col[0]; c.fillRect(lo, y + 2.6, L, 2.6); c.fillStyle = col[1]; c.fillRect(lo, y + h - 8.6, L, 2.6);
        for (let d = 0; d < 4; d++) {
          const lx = 6 + d * 16.4; c.fillStyle = '#c3cad1'; c.fillRect(RX(lx, 6.4), y + 6, 6.4, h - 8);
          c.fillStyle = '#31465a'; c.fillRect(RX(lx + 1, 4.4), y + 7.5, 4.4, 7); if (nt > .05) LR.push([RX(lx + 1, 4.4), y + 7.5, 4.4, 7, '#fff3c4']);
          if (d < 3) { c.fillRect(RX(lx + 8, 7), y + 7.5, 7, 7); if (nt > .05) LR.push([RX(lx + 8, 7), y + 7.5, 7, 7, '#fff3c4']); }
        }
        if (nose) { c.fillStyle = '#111827'; c.fillRect(RX(0, 4), y + 3, 4, h - 9); c.fillStyle = col[0]; c.fillRect(RX(0, 4), y + h - 6, 4, 3); if (i === 0 && nt > .05) LG.push([X(0), y + h - 5, 10, '255,250,220', .9]); if (mir && nt > .05) LG.push([X(0), y + h - 5, 6, '255,40,40', .8]); }
        if (i % 3 === 1) { const px = lo + L / 2; c.strokeStyle = '#475569'; c.lineWidth = 1; c.beginPath(); c.moveTo(px - 6, y - 2); c.lineTo(px, y - 13); c.lineTo(px + 6, y - 2); c.moveTo(px - 5, y - 13.5); c.lineTo(px + 5, y - 13.5); c.stroke(); }
      }
    }
  }
  function skyline(nt) {
    const px = cam * .7, a0 = vx0 - px, a1 = vx1 - px, blink = Math.floor(amb * 1.2) % 2;
    for (const b of SKY) {
      if (b.x + b.w < a0 || b.x > a1) continue; const top = 152 - b.h, x = b.x + px;
      c.fillStyle = mix([165, 178, 196], [112, 128, 150], b.tone); c.fillRect(x, top, b.w, b.h);
      c.fillStyle = 'rgba(255,255,255,.14)'; c.fillRect(x + 1.5, top + 1.5, b.w * .28, b.h);
      if (b.ant) { c.fillStyle = '#7b8798'; c.fillRect(x + b.w / 2 - .6, top - 12, 1.2, 12); if (blink) LG.push([x + b.w / 2, top - 12, 5, '255,60,60', .95]); }
      for (let wx = 3; wx < b.w - 4; wx += 6) for (let wy = top + 5; wy < 148; wy += 8) {
        if (nt < .98) { c.fillStyle = 'rgba(30,41,59,.2)'; c.fillRect(x + wx, wy, 3.4, 4.6); }
        if (nt > .05 && h2(b.id * 97 + wx, wy) < .46) LR.push([x + wx, wy, 3.4, 4.6, h2(b.id + wx, wy * 3) < .3 ? '#dbeafe' : '#fde68a']);
      }
    }
  }
  function rails(nt) {
    // 新幹線の高架（奥）
    c.fillStyle = '#8a939b'; for (let x = Math.floor(vx0 / 200) * 200; x < vx1 + 20; x += 200) { c.fillRect(x, 56, 2, 38); c.fillRect(x - 8, 59, 18, 1.3); }
    c.strokeStyle = 'rgba(71,85,105,.7)'; c.lineWidth = .7; c.beginPath(); c.moveTo(vx0, 60.5); c.lineTo(vx1, 60.5); c.stroke();
    trains.forEach(t => { if (t.type === 'sh') train(t, nt); });
    c.fillStyle = '#c3c9cf'; c.fillRect(vx0, 91, vw, 6); c.fillStyle = '#a7afb6'; c.fillRect(vx0, 97, vw, 5);
    // 在来線の架線柱
    c.fillStyle = '#5f6b66'; for (let x = Math.floor(vx0 / 160) * 160; x < vx1 + 20; x += 160) { c.fillRect(x, 78, 2.6, 52); c.fillRect(x - 12, 81, 27, 1.6); }
    c.strokeStyle = 'rgba(51,65,85,.75)'; c.lineWidth = .7; c.beginPath(); for (let x = Math.floor(vx0 / 160) * 160; x < vx1 + 20; x += 160) { c.moveTo(x, 84); c.quadraticCurveTo(x + 80, 88.5, x + 160, 84); } c.stroke();
    trains.forEach(t => { if (t.type !== 'sh' && t.dir > 0) train(t, nt); });
    trains.forEach(t => { if (t.type !== 'sh' && t.dir < 0) train(t, nt); });
  }
  function viaduct(nt, hr) {
    c.fillStyle = '#56695f'; c.fillRect(vx0, 127, vw, 14); c.fillStyle = '#465850'; c.fillRect(vx0, 127, vw, 2); c.fillRect(vx0, 139, vw, 2);
    c.fillStyle = 'rgba(0,0,0,.14)'; for (let x = Math.floor(vx0 / 16) * 16; x < vx1; x += 16) c.fillRect(x, 129, 1, 10);
    brick(vx0, 141, vw, 77, '#9a5a3e');
    c.fillStyle = '#7d4630'; c.fillRect(vx0, 141, vw, 3);
    const open = hr > 15.5 || hr < 1;
    for (let i = Math.floor(vx0 / 64) - 1; i * 64 < vx1 + 64; i++) {
      const x = i * 64 + 32, near = Math.abs(x - XY) < 150, u = h2(i, 7), kind = x > 1810 ? 0 : near ? 1 : u < .3 ? 1 : u < .55 ? 2 : u < .8 ? 3 : 0;
      c.fillStyle = '#c9b79c'; c.beginPath(); c.moveTo(x - 24, 218); c.lineTo(x - 24, 190); c.arc(x, 190, 24, Math.PI, TAU); c.lineTo(x + 24, 218); c.closePath(); c.fill();
      c.fillStyle = kind === 0 ? '#2a2f3a' : '#3a2a1f'; c.beginPath(); c.moveTo(x - 21, 218); c.lineTo(x - 21, 190); c.arc(x, 190, 21, Math.PI, TAU); c.lineTo(x + 21, 218); c.closePath(); c.fill();
      if (kind === 1) {       // 赤ちょうちんの店
        c.fillStyle = '#6b4a2f'; c.fillRect(x - 20, 199, 40, 19); c.fillStyle = '#2b1d14'; c.fillRect(x - 7, 201, 14, 17);
        const nc = ['#1e3a8a', '#7f1d1d', '#14532d'][Math.floor(u * 97) % 3]; c.fillStyle = nc; for (let j = 0; j < 4; j++) c.fillRect(x - 8 + j * 4.1, 200, 3.6, 7 + Math.sin(amb * 2 + j + i) * .6);
        c.fillStyle = '#f5f0e1'; rr(x - 17, 183, 34, 9, 1.5); c.fill(); c.fillStyle = '#7f1d1d'; c.font = 'bold 6.5px system-ui,sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(['やきとり', 'おでん', '立ち飲み', 'もつ焼き'][Math.floor(u * 53) % 4], x, 187.8);
        for (const s of [-1, 1]) { const lx = x + s * 14.5, sway = Math.sin(amb * 1.7 + i + s) * .8; c.strokeStyle = '#1f2937'; c.lineWidth = .6; c.beginPath(); c.moveTo(lx, 194); c.lineTo(lx + sway, 198); c.stroke(); c.fillStyle = '#dc2626'; c.beginPath(); c.ellipse(lx + sway, 203, 3.4, 4.6, 0, 0, TAU); c.fill(); c.fillStyle = '#111827'; c.fillRect(lx + sway - 2, 197.8, 4, 1.2); c.fillRect(lx + sway - 2, 207, 4, 1.2); if (open) { LG.push([lx + sway, 203, 13, '255,90,60', .85]); } }
        if (open) LR.push([x - 7, 201, 14, 17, 'rgba(255,196,110,.9)']);
      } else if (kind === 2) { // シャッター
        c.fillStyle = '#9ca3af'; c.fillRect(x - 19, 190, 38, 28); c.fillStyle = 'rgba(0,0,0,.14)'; for (let yy = 192; yy < 218; yy += 3) c.fillRect(x - 19, yy, 38, .7);
      } else if (kind === 3) { // ガラスの店
        c.fillStyle = '#5b7f99'; c.fillRect(x - 19, 194, 38, 24); c.fillStyle = '#e2e8f0'; c.fillRect(x - 1, 194, 2, 24); c.fillStyle = ['#0f766e', '#b45309', '#7c3aed'][((i % 3) + 3) % 3]; c.fillRect(x - 19, 188, 38, 6);
        LR.push([x - 19, 194, 38, 24, 'rgba(255,240,200,.75)']);
      } else { c.fillStyle = 'rgba(255,255,255,.06)'; c.fillRect(x - 21, 212, 42, 6); }
    }
    // 駅の名前のかんばん（けた）
    plate(XY, 128, 52, 12, '有楽町駅', 8.5); plate(XS - 20, 128, 52, 12, '新橋駅', 8.5);
  }
  function tokyo(nt, hr) {
    const x0 = 90, x1 = 510; if (vx1 < x0 - 10 || vx0 > x1 + 10) return;
    c.fillStyle = '#48525e'; c.fillRect(x0, 150, x1 - x0, 12);
    c.fillStyle = '#5b6673'; for (let x = x0 + 20; x < x1 - 10; x += 42) { c.beginPath(); c.moveTo(x - 5, 152); c.lineTo(x, 146); c.lineTo(x + 5, 152); c.fill(); }
    brick(x0, 160, x1 - x0, 58, '#b24a33');
    c.fillStyle = '#efe5d2'; c.fillRect(x0, 160, x1 - x0, 2); c.fillRect(x0, 177, x1 - x0, 2); c.fillRect(x0, 196, x1 - x0, 2); c.fillStyle = '#a8a29e'; c.fillRect(x0, 213, x1 - x0, 5);
    for (let x = x0 + 9, i = 0; x < x1 - 8; x += 12.5, i++) { archWin(x, 167, 5, 8, nt > .05 && h2(i, 51) < .6); archWin(x, 184, 5, 10, nt > .05 && h2(i, 52) < .7); archWin(x, 202, 5, 10, nt > .05 && h2(i, 53) < .8); }
    for (const cx of [150, 450]) {   // ドームのある建物
      brick(cx - 34, 140, 68, 78, '#b24a33'); c.fillStyle = '#efe5d2'; for (const y of [140, 158, 177, 196]) c.fillRect(cx - 34, y, 68, 2); c.fillRect(cx - 34, 140, 3, 78); c.fillRect(cx + 31, 140, 3, 78);
      c.fillStyle = '#3d4856'; c.beginPath(); c.moveTo(cx - 36, 141); c.bezierCurveTo(cx - 34, 120, cx - 18, 108, cx, 106); c.bezierCurveTo(cx + 18, 108, cx + 34, 120, cx + 36, 141); c.closePath(); c.fill();
      c.strokeStyle = 'rgba(255,255,255,.2)'; c.lineWidth = .8; for (const d of [-22, -8, 8, 22]) { c.beginPath(); c.moveTo(cx + d * .2, 107); c.quadraticCurveTo(cx + d * .9, 118, cx + d, 141); c.stroke(); }
      c.fillStyle = '#3d4856'; c.fillRect(cx - .8, 97, 1.6, 10); c.beginPath(); c.arc(cx, 97, 1.6, 0, TAU); c.fill();
      for (const d of [-16, 0, 16]) { const y = d ? 129 : 125; c.fillStyle = '#efe5d2'; c.beginPath(); c.arc(cx + d, y, 3.6, 0, TAU); c.fill(); c.fillStyle = '#31465a'; c.beginPath(); c.arc(cx + d, y, 2.5, 0, TAU); c.fill(); if (nt > .05) LG.push([cx + d, y, 5, '255,220,130', .8]); }
      for (const d of [-25, -11, 5, 19]) { archWin(cx + d, 147, 6, 8, nt > .05); archWin(cx + d, 165, 6, 9, nt > .05 && h2(cx, d) < .7); if (Math.abs(d + 3) > 12) archWin(cx + d, 184, 6, 9, nt > .05); }
      c.fillStyle = '#2b2320'; c.beginPath(); c.moveTo(cx - 10, 218); c.lineTo(cx - 10, 202); c.arc(cx, 202, 10, Math.PI, TAU); c.lineTo(cx + 10, 218); c.closePath(); c.fill(); LR.push([cx - 8, 202, 16, 16, 'rgba(255,214,140,.85)']);
      c.fillStyle = '#5b6673'; c.fillRect(cx - 16, 198, 32, 2.4);
    }
    const cx = XT;                   // まん中の建物（時計つき）
    brick(cx - 30, 146, 60, 72, '#b24a33'); c.fillStyle = '#efe5d2'; for (const y of [146, 160, 177, 196]) c.fillRect(cx - 30, y, 60, 2); c.fillRect(cx - 30, 146, 3, 72); c.fillRect(cx + 27, 146, 3, 72);
    c.fillStyle = '#3d4856'; c.beginPath(); c.moveTo(cx - 33, 147); c.lineTo(cx - 22, 133); c.quadraticCurveTo(cx, 119, cx + 22, 133); c.lineTo(cx + 33, 147); c.closePath(); c.fill();
    c.fillStyle = '#fefce8'; c.beginPath(); c.arc(cx, 138, 5.6, 0, TAU); c.fill(); c.strokeStyle = '#1f2937'; c.lineWidth = .9; c.lineCap = 'round';
    const sh = simHour(), am = (sh % 1) * TAU - Math.PI / 2, ah = (sh % 12) / 12 * TAU - Math.PI / 2; c.beginPath(); c.moveTo(cx, 138); c.lineTo(cx + Math.cos(am) * 4.4, 138 + Math.sin(am) * 4.4); c.moveTo(cx, 138); c.lineTo(cx + Math.cos(ah) * 3, 138 + Math.sin(ah) * 3); c.stroke(); if (nt > .05) LG.push([cx, 138, 9, '255,250,210', .7]);
    for (const d of [-21, -8, 5, 18]) { archWin(cx + d - 1.5, 152, 6, 6, nt > .05); archWin(cx + d - 1.5, 166, 6, 8, nt > .05 && h2(d, 9) < .7); }
    plate(cx, 175.5, 40, 10, '東 京 駅', 7.5);
    c.fillStyle = '#2b2320'; c.beginPath(); c.moveTo(cx - 12, 218); c.lineTo(cx - 12, 204); c.arc(cx, 204, 12, Math.PI, TAU); c.lineTo(cx + 12, 218); c.closePath(); c.fill(); LR.push([cx - 10, 204, 20, 14, 'rgba(255,214,140,.85)']);
    c.fillStyle = '#5b6673'; c.fillRect(cx - 19, 197, 38, 2.6);
  }
  function shimbashiBack(nt) {
    const x0 = 2040, x1 = 2190; if (vx1 < x0 - 10) return;    // 格子もようのビル
    c.fillStyle = '#e9e3d3'; c.fillRect(x0, 104, x1 - x0, 114); c.fillStyle = '#cfc7b3'; c.fillRect(x0, 104, x1 - x0, 4);
    for (let x = x0 + 7; x < x1 - 4; x += 9) for (let y = 114; y < 196; y += 9) { c.fillStyle = '#5a6672'; c.beginPath(); c.moveTo(x, y - 3); c.lineTo(x + 3, y); c.lineTo(x, y + 3); c.lineTo(x - 3, y); c.closePath(); c.fill(); if (nt > .05 && h2(x, y) < .4) LG.push([x, y, 4.5, '255,225,150', .8]); }
    const signs = [['#dc2626', '居酒屋'], ['#1d4ed8', 'そば'], ['#ca8a04', '金券']]; signs.forEach((s, j) => { const x = x0 + 8 + j * 47; c.fillStyle = s[0]; rr(x, 198, 42, 10, 1.5); c.fill(); c.fillStyle = '#fff'; c.font = 'bold 6.5px system-ui,sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(s[1], x + 21, 203.3); LR.push([x, 198, 42, 10, 'rgba(255,255,255,.22)']); LG.push([x + 21, 203, 20, s[0] === '#dc2626' ? '255,80,80' : s[0] === '#1d4ed8' ? '90,140,255' : '255,210,90', .45]); });
    c.fillStyle = '#3f3f46'; c.fillRect(x0, 209, x1 - x0, 9);
  }
  function ground() {
    c.fillStyle = '#d9d5cc'; c.fillRect(vx0, 218, vw, 39);
    c.fillStyle = '#e9e1d1'; c.fillRect(90, 218, 420, 39); c.fillStyle = '#e2d8c6'; c.fillRect(1810, 218, 340, 39);
    c.fillStyle = 'rgba(0,0,0,.06)'; for (let x = Math.floor(vx0 / 18) * 18; x < vx1; x += 18) c.fillRect(x, 218, .7, 39); c.fillRect(vx0, 231, vw, .7); c.fillRect(vx0, 243, vw, .7);
    c.fillStyle = '#facc15'; c.fillRect(vx0, 252.6, vw, 2.4); c.fillStyle = 'rgba(0,0,0,.12)'; for (let x = Math.floor(vx0 / 6) * 6; x < vx1; x += 6) c.fillRect(x, 252.6, .6, 2.4);
    c.fillStyle = '#a8a29e'; c.fillRect(vx0, 256, vw, 2.6);
    c.fillStyle = '#4a5058'; c.fillRect(vx0, 258.6, vw, 42);
    c.fillStyle = '#e5e7eb'; for (let x = Math.floor(vx0 / 40) * 40; x < vx1; x += 40) { if (CX.some(q => Math.abs(q - x - 10) < 40)) continue; c.fillRect(x, 279.6, 20, 1.5); }
    for (const sx of CX) { for (let yy = 261; yy < 300; yy += 7) c.fillRect(sx - 19, yy, 38, 3.6); c.fillRect(sx - 31, 259.5, 2, 19.5); c.fillRect(sx + 29, 281.5, 2, 18.5); }
  }
  function sign(x, name, kana, l, r, lit) {
    if (x < vx0 - 40 || x > vx1 + 40) return;
    if (!lit) { LS.push(() => sign(x, name, kana, l, r, true)); c.fillStyle = '#6b7280'; c.fillRect(x - 24, 182, 2, 40); c.fillRect(x + 22, 182, 2, 40); }
    c.fillStyle = '#fff'; rr(x - 31, 158, 62, 25, 2); c.fill(); c.strokeStyle = '#9ca3af'; c.lineWidth = .6; c.stroke();
    c.fillStyle = '#15803d'; c.fillRect(x - 31, 175, 62, 2.6);
    c.fillStyle = '#111827'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = 'bold 9.5px system-ui,sans-serif'; c.fillText(name, x, 165.4); c.font = '4.6px system-ui,sans-serif'; c.fillStyle = '#374151'; c.fillText(kana, x, 172.4);
    c.font = '4.4px system-ui,sans-serif'; if (l) { c.textAlign = 'left'; c.fillText('◀ ' + l, x - 29, 180); } if (r) { c.textAlign = 'right'; c.fillText(r + ' ▶', x + 29, 180); }
  }
  function plate(x, y, w, h, text, fs, lit) {
    if (x + w / 2 < vx0 - 10 || x - w / 2 > vx1 + 10) return;
    if (!lit) LS.push(() => plate(x, y, w, h, text, fs, true));
    c.fillStyle = lit ? '#166534' : '#14532d'; rr(x - w / 2, y, w, h, 1.5); c.fill(); c.fillStyle = '#fff'; c.font = `bold ${fs}px system-ui,sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, x, y + h / 2 + .4);
  }
  function street(nt, hr) {
    for (const x of TREES) { if (x < vx0 - 30 || x > vx1 + 30) continue; const s = Math.sin(amb * 1.3 + x) * 1.3;
      c.fillStyle = '#8a8478'; c.fillRect(x - 6, 221, 12, 2); c.fillStyle = '#6b4a2f'; c.fillRect(x - 1.6, 194, 3.2, 28);
      c.fillStyle = '#3f9b4b'; c.beginPath(); c.arc(x + s, 184, 15, 0, TAU); c.fill(); c.beginPath(); c.arc(x - 9 + s * .6, 191, 10, 0, TAU); c.fill(); c.beginPath(); c.arc(x + 9 + s * .6, 191, 10, 0, TAU); c.fill();
      c.fillStyle = '#5cb866'; c.beginPath(); c.arc(x - 4 + s, 179, 8, 0, TAU); c.fill(); c.beginPath(); c.arc(x + 7 + s, 186, 5, 0, TAU); c.fill(); }
    for (const x of LAMPS) { if (x < vx0 - 40 || x > vx1 + 40) continue; c.fillStyle = '#374151'; c.fillRect(x - 1, 166, 2, 56); c.fillRect(x - 1, 166, 10, 1.8); c.fillStyle = '#e5e7eb'; rr(x + 5, 167, 7, 3, 1.2); c.fill(); LG.push([x + 8.5, 170, 30, '255,232,160', .7]); LG.push([x + 8.5, 236, 34, '255,232,160', .22]); }
    // 自動販売機・ポスト・ベンチ
    { const x = 1180; c.fillStyle = '#f8fafc'; rr(x, 195, 15, 27, 1.5); c.fill(); c.fillStyle = '#dc2626'; c.fillRect(x, 195, 15, 4); for (let j = 0; j < 3; j++) for (let i = 0; i < 4; i++) { c.fillStyle = ['#ef4444', '#3b82f6', '#22c55e', '#f59e0b'][(i + j) % 4]; c.fillRect(x + 1.8 + i * 3.1, 200.5 + j * 5, 2.2, 3.6); } c.fillStyle = '#1f2937'; c.fillRect(x + 3, 217, 9, 2.4); LR.push([x + 1, 199, 13, 16, 'rgba(255,255,255,.3)']); LG.push([x + 7, 208, 20, '220,235,255', .4]); }
    { const x = 640; c.fillStyle = '#dc2626'; rr(x, 203, 11, 15, 2); c.fill(); c.fillRect(x + 4, 218, 3, 4); c.fillStyle = '#111827'; c.fillRect(x + 2, 207, 7, 1.4); }
    for (const x of [1060, 1640]) { c.fillStyle = '#8b5e3c'; c.fillRect(x, 213, 30, 2.6); c.fillRect(x, 206, 30, 2); c.fillStyle = '#4b5563'; c.fillRect(x + 2, 213, 1.6, 9); c.fillRect(x + 26, 213, 1.6, 9); c.fillRect(x + 1, 206, 1.4, 8); c.fillRect(x + 27.6, 206, 1.4, 8); }
    sign(XT - 92, '東 京', 'Tōkyō', '', '有楽町'); sign(XY + 2, '有楽町', 'Yūrakuchō', '東京', '新橋'); sign(XS - 120, '新 橋', 'Shimbashi', '有楽町', '');
    // ネコ（有楽町のガード下）
    { const x = XY + 92, y = 222, look = clamp((wstate().x - x) / 60, -1, 1); c.fillStyle = '#b45309'; c.fillRect(x - 9, y - 8, 18, 8); c.fillStyle = 'rgba(0,0,0,.2)'; c.fillRect(x - 9, y - 4.4, 18, .8);
      c.fillStyle = '#1f2937'; c.beginPath(); c.ellipse(x, y - 13, 6, 5.4, 0, 0, TAU); c.fill(); c.beginPath(); c.arc(x + look * 1.5, y - 20.5, 4.2, 0, TAU); c.fill();
      c.beginPath(); c.moveTo(x + look * 1.5 - 4, y - 22); c.lineTo(x + look * 1.5 - 3.2, y - 27); c.lineTo(x + look * 1.5 - .6, y - 23.6); c.fill(); c.beginPath(); c.moveTo(x + look * 1.5 + 4, y - 22); c.lineTo(x + look * 1.5 + 3.2, y - 27); c.lineTo(x + look * 1.5 + .6, y - 23.6); c.fill();
      c.strokeStyle = '#1f2937'; c.lineWidth = 1.8; c.lineCap = 'round'; c.beginPath(); c.moveTo(x - 5, y - 9.5); c.quadraticCurveTo(x - 13, y - 10, x - 12 + Math.sin(amb * 2.2) * 2.4, y - 17); c.stroke();
      c.fillStyle = '#fde047'; c.beginPath(); c.arc(x + look * 2.6 - 1.5, y - 21, .8, 0, TAU); c.arc(x + look * 2.6 + 1.6, y - 21, .8, 0, TAU); c.fill(); LG.push([x + look * 2.6, y - 21, 4, '253,224,71', .9]); }
  }
  function sl(nt) {
    const X0 = 2034, Y0 = 227, K = 1.42; if (vx1 < X0 - 110) return;
    c.save(); c.translate(X0, Y0); c.scale(K, K); const x = 0, y = 0;
    c.fillStyle = '#b8b2a6'; rr(x - 66, y, 132, 9, 1.5); c.fill(); c.fillStyle = '#8f897e'; c.fillRect(x - 66, y + 6.5, 132, 2.5); c.fillStyle = '#a16207'; c.fillRect(x - 10, y + 2, 20, 4);
    c.fillStyle = '#57534e'; c.fillRect(x - 62, y - 1.2, 124, 1.4);
    const wheel = (wx, r) => { c.fillStyle = '#111827'; c.beginPath(); c.arc(wx, y - 1.2 - r, r, 0, TAU); c.fill(); c.strokeStyle = '#d1d5db'; c.lineWidth = .7; c.beginPath(); c.arc(wx, y - 1.2 - r, r - .9, 0, TAU); c.stroke(); c.strokeStyle = '#6b7280'; c.lineWidth = .6; for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI; c.beginPath(); c.moveTo(wx - Math.cos(a) * (r - 1), y - 1.2 - r - Math.sin(a) * (r - 1)); c.lineTo(wx + Math.cos(a) * (r - 1), y - 1.2 - r + Math.sin(a) * (r - 1)); c.stroke(); } };
    wheel(x - 44, 4.2); wheel(x - 24, 8.6); wheel(x - 5, 8.6); wheel(x + 14, 8.6); wheel(x + 34, 4.6); wheel(x + 46, 4.6);
    c.strokeStyle = '#b91c1c'; c.lineWidth = 1.8; c.lineCap = 'round'; c.beginPath(); c.moveTo(x - 24, y - 7); c.lineTo(x + 14, y - 7); c.moveTo(x - 24, y - 7); c.lineTo(x - 46, y - 10); c.stroke();
    c.fillStyle = '#111827'; c.fillRect(x - 56, y - 19.5, 110, 3);
    c.fillStyle = '#1f2937'; rr(x - 52, y - 40, 72, 21, 4); c.fill(); c.fillStyle = 'rgba(255,255,255,.12)'; c.fillRect(x - 48, y - 38.5, 64, 2.4); c.fillStyle = 'rgba(255,255,255,.1)'; for (const d of [-36, -22]) c.fillRect(x + d, y - 40, 1, 21);
    c.fillStyle = '#111827'; c.fillRect(x - 46, y - 49, 7, 10); c.fillRect(x - 47.2, y - 50.5, 9.4, 2.2); c.beginPath(); c.ellipse(x - 27, y - 40, 5, 4.6, 0, Math.PI, TAU); c.fill(); c.beginPath(); c.ellipse(x - 12, y - 40, 4.4, 3.8, 0, Math.PI, TAU); c.fill();
    c.fillStyle = '#273244'; c.fillRect(x - 22, y - 34, 42, 15); c.fillStyle = '#d4a017'; rr(x - 9, y - 30, 16, 6, 1); c.fill(); c.fillStyle = '#111827'; c.font = 'bold 4.6px system-ui,sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('C11', x - 1, y - 26.8);
    c.fillStyle = '#1f2937'; c.fillRect(x + 20, y - 44, 22, 25); c.fillStyle = '#111827'; c.fillRect(x + 17, y - 46, 28, 2.4); c.fillStyle = '#93c5fd'; c.fillRect(x + 24, y - 40, 10, 8); if (nt > .05) LR.push([X0 + 24 * K, Y0 - 40 * K, 10 * K, 8 * K, '#fcd34d']);
    c.fillStyle = '#1f2937'; c.fillRect(x + 42, y - 36, 13, 17);
    c.fillStyle = '#111827'; c.fillRect(x - 60, y - 22, 6, 9); c.fillStyle = '#b91c1c'; c.fillRect(x - 61, y - 17, 2, 3.5);
    c.fillStyle = '#e5e7eb'; c.beginPath(); c.arc(x - 52, y - 43, 2.4, 0, TAU); c.fill(); LG.push([X0 - 54 * K, Y0 - 43 * K, 20, '255,244,200', .8]);
    c.strokeStyle = '#78716c'; c.lineWidth = .8; for (let fx = x - 70; fx <= x + 70; fx += 20) { c.beginPath(); c.moveTo(fx, y + 14); c.lineTo(fx, y + 6); c.stroke(); } c.beginPath(); for (let fx = x - 70; fx < x + 70; fx += 20) { c.moveTo(fx, y + 7); c.quadraticCurveTo(fx + 10, y + 11, fx + 20, y + 7); } c.stroke();
    c.restore();
    c.fillStyle = '#374151'; c.fillRect(X0 + 108, 184, 1.6, 38); plate(X0 + 109, 172, 32, 13, 'SL広場', 8);
  }
  function car(q, nt) {
    if (q.x < vx0 - 80 || q.x > vx1 + 80) return;
    const y = q.lane ? 297 : 277, sc = q.lane ? 1.14 : 1, dir = q.lane ? -1 : 1, L = q.len, hL = L / 2;
    c.save(); c.translate(q.x, y); c.scale(sc * dir, sc);
    c.fillStyle = 'rgba(0,0,0,.25)'; c.beginPath(); c.ellipse(0, 0, hL, 2.2, 0, 0, TAU); c.fill();
    if (q.kind === 'bus') {
      c.fillStyle = '#f5f1e3'; rr(-hL, -25, L, 22, 3); c.fill(); c.fillStyle = '#2f9e5b'; c.fillRect(-hL, -11, L, 3); c.fillRect(-hL, -25, L, 2.4); c.fillStyle = '#86c99f'; c.fillRect(-hL, -7.4, L, 1.4);
      c.fillStyle = '#5f86a8'; for (let x = -hL + 5; x < hL - 14; x += 11) c.fillRect(x, -21, 8.6, 7.6); c.fillRect(hL - 9.5, -21, 7.5, 10);
      c.fillStyle = '#d6d1c0'; c.fillRect(hL - 22, -12, 9, 9);
    } else if (q.kind === 'truck') {
      c.fillStyle = '#cbd5e1'; c.fillRect(-hL, -10.5, L - 15, 7.5); c.fillStyle = '#a16207'; c.fillRect(-hL + 3, -17, 12, 7); c.fillStyle = '#ca8a04'; c.fillRect(-hL + 16, -15.5, 10, 5.5);
      c.fillStyle = '#f1f5f9'; rr(hL - 15, -18, 15, 15, 2.5); c.fill(); c.fillStyle = '#5f86a8'; c.fillRect(hL - 9, -16, 7.5, 6);
    } else {
      c.fillStyle = q.col; rr(-hL, -11.5, L, 9, 3); c.fill(); c.beginPath(); c.moveTo(-hL + 6, -11); c.lineTo(-hL + 11.5, -18.4); c.lineTo(hL - 15, -18.4); c.lineTo(hL - 7.5, -11); c.closePath(); c.fill();
      c.fillStyle = '#a9c7dd'; c.beginPath(); c.moveTo(-hL + 9, -11.4); c.lineTo(-hL + 12.6, -16.9); c.lineTo(-1.5, -16.9); c.lineTo(-1.5, -11.4); c.closePath(); c.fill(); c.beginPath(); c.moveTo(.8, -11.4); c.lineTo(.8, -16.9); c.lineTo(hL - 15.6, -16.9); c.lineTo(hL - 10.4, -11.4); c.closePath(); c.fill();
      if (q.kind === 'taxi') { c.fillStyle = '#fde047'; rr(-4, -21.4, 8, 3.2, 1); c.fill(); }
    }
    for (const wx of [-hL + 8.5, hL - 9.5]) { c.fillStyle = '#111827'; c.beginPath(); c.arc(wx, -3.4, 3.5, 0, TAU); c.fill(); c.fillStyle = '#9ca3af'; c.beginPath(); c.arc(wx, -3.4, 1.6, 0, TAU); c.fill(); c.strokeStyle = '#111827'; c.lineWidth = .6; c.beginPath(); c.moveTo(wx - Math.cos(q.rot) * 1.6, -3.4 - Math.sin(q.rot) * 1.6); c.lineTo(wx + Math.cos(q.rot) * 1.6, -3.4 + Math.sin(q.rot) * 1.6); c.stroke(); }
    c.fillStyle = '#fef9c3'; c.fillRect(hL - 2, -9, 2, 2.6); c.fillStyle = '#ef4444'; c.fillRect(-hL, -9, 1.8, 2.6);
    c.restore();
    LG.push([q.x + dir * (hL + 4) * sc, y - 7.6 * sc, 15, '255,244,200', .85]); LG.push([q.x - dir * hL * sc, y - 7.6 * sc, 6, '255,40,40', .8]);
    if (q.kind === 'taxi') LG.push([q.x, y - 20 * sc, 5, '255,230,80', .8]);
  }
  function signals(nt) {
    CX.forEach((sx, i) => { const [cs, ps] = sig(i), x = sx + 27;
      c.fillStyle = '#4b5563'; c.fillRect(x - 1, 196, 2.2, 60);
      c.fillStyle = '#1f2937'; rr(x - 12, 196, 22, 7.4, 2); c.fill();
      const lamp = (lx, on, col, g) => { c.fillStyle = on ? col : '#374151'; c.beginPath(); c.arc(lx, 199.7, 2.3, 0, TAU); c.fill(); if (on) LG.push([lx, 199.7, 8, g, .9]); };
      lamp(x - 7.4, cs === 'g', '#34d399', '52,211,153'); lamp(x - 1, cs === 'y', '#fbbf24', '251,191,36'); lamp(x + 5.4, cs === 'r', '#ef4444', '239,68,68');
      c.fillStyle = '#1f2937'; rr(x - 4.4, 220, 8.8, 15, 1.5); c.fill();
      c.fillStyle = ps === 'r' ? '#ef4444' : '#4b1d1d'; c.fillRect(x - 3, 221.5, 6, 5.6); c.fillStyle = ps === 'g' ? '#34d399' : '#123b2c'; c.fillRect(x - 3, 228, 6, 5.6);
      if (ps === 'r') LG.push([x, 224.3, 7, '239,68,68', .8]); if (ps === 'g') LG.push([x, 230.8, 7, '52,211,153', .8]);
    });
  }
  function pigeons(w) {
    PIG.forEach((p, i) => {
      let x = p.bx, y = p.by, fly = false;
      if (pigS === 'f') { const t = Math.min(pigT, 1.8); x += p.vx * t; y -= p.vy * t + 20 * t * t; fly = true; }
      else if (pigS === 'a') return;
      else if (pigS === 'r') { const t = Math.max(0, 1.4 - pigT); x += p.vx * t * .6; y -= p.vy * t * 1.2; fly = t > .05; }
      const peck = !fly && Math.sin(amb * 3 + p.p) > .6 ? 1 : 0, d = i % 2 ? 1 : -1;
      c.save(); c.translate(x, y); c.scale(d, 1);
      c.fillStyle = '#8b95a5'; c.beginPath(); c.ellipse(0, -3, 4.2, 2.7, -.2, 0, TAU); c.fill();
      c.fillStyle = '#6b7686'; c.beginPath(); c.arc(3.6, -5.4 + peck * 3.2, 2, 0, TAU); c.fill(); c.fillStyle = '#f59e0b'; c.fillRect(5.2, -5.4 + peck * 3.2, 1.6, .8);
      c.fillStyle = '#a5b4c5'; if (fly) { const f = Math.sin(amb * 26 + p.p) * 4.5; c.beginPath(); c.moveTo(-2, -4); c.lineTo(0, -4 - 4 - f); c.lineTo(3, -4); c.fill(); c.beginPath(); c.moveTo(-2, -3); c.lineTo(-1, -3 + f * .6); c.lineTo(2, -3); c.fill(); } else { c.beginPath(); c.ellipse(-.6, -3.2, 2.8, 1.5, -.3, 0, TAU); c.fill(); c.strokeStyle = '#ef4444'; c.lineWidth = .6; c.beginPath(); c.moveTo(-.4, -.6); c.lineTo(-.4, 0); c.moveTo(1, -.6); c.lineTo(1, 0); c.stroke(); }
      c.restore();
    });
  }
  function walker(w, nt, hr) {
    const f = fatigue(w), x = w.x, jy = Math.sin(Math.min(1, jump) * Math.PI) * 16 * (jump > 0 ? 1 : 0);
    // かげ（昼は太陽の向き、夜は街灯）
    const a = clamp((hr - 6) / 12, 0, 1) * Math.PI, len = 16 * (1 - Math.sin(a)), sx = Math.cos(a);
    if (nt < .9) { c.fillStyle = `rgba(0,0,0,${(.24 * (1 - nt)).toFixed(3)})`; c.beginPath(); c.ellipse(x + sx * len * .7, FY + 1, 10 + len, 2.7, 0, 0, TAU); c.fill(); } else shadow(x, FY + 1, 10, .25);
    if (phase === 'sleep') {        // 寝ぶくろ
      c.fillStyle = '#2563eb'; rr(x - 20, FY - 11, 34, 11, 5); c.fill(); c.fillStyle = '#1d4ed8'; c.fillRect(x - 6, FY - 11, 2, 11);
      c.fillStyle = ME.skin; c.beginPath(); c.arc(x + 16, FY - 6.4, 5.6, 0, TAU); c.fill(); c.strokeStyle = '#1f2937'; c.lineWidth = .9; c.beginPath(); c.moveTo(x + 16, FY - 7.4); c.lineTo(x + 19, FY - 7.4); c.stroke();
      c.fillStyle = ME.cap; c.beginPath(); c.arc(x + 28, FY - 3, 4.6, Math.PI, TAU); c.fill(); c.fillRect(x + 27, FY - 3.6, 8, 1.6); c.fillStyle = ME.pack; rr(x - 34, FY - 13, 10, 13, 3); c.fill(); return;
    }
    if (phase === 'done') {
      if (f > .8) { c.save(); c.translate(x, FY - 4); c.rotate(-Math.PI / 2); person(0, 14, 1.15, 1, .9, Object.assign({}, ME, { amp: .9, tired: 1, armUp: 1 })); c.restore(); }
      else person(x, FY, 1.15, w.dir, amb * 4, Object.assign({}, ME, { amp: .25, armUp: 1, up: Math.abs(Math.sin(amb * 5.5)) * 9 }));
      return;
    }
    if (speed >= 16 && playing) { c.strokeStyle = 'rgba(255,255,255,.75)'; c.lineWidth = 1.3; for (let i = 0; i < 5; i++) { const yy = FY - 8 - i * 9 + Math.sin(amb * 30 + i) * 2, l = 14 + (i * 7 + Math.floor(amb * 20) * 3) % 16; c.beginPath(); c.moveTo(x - w.dir * 14, yy); c.lineTo(x - w.dir * (14 + l), yy); c.stroke(); } }
    person(x, FY, 1.15, w.dir, wph, Object.assign({}, ME, { up: jy, lean: .04 + .3 * f + (speed >= 16 ? .22 : 0), headDown: .25 * f, amp: 1 - .32 * f, armAmp: 1 - .6 * f, tired: f, red: f > .5 ? (f - .5) * .9 : 0, sway: f > .85 ? Math.sin(amb * 3) * .06 : 0 }));
  }
  function people(w, nt, hr) {
    const isDay = nt < .5, near = (a, b, d) => Math.abs(a - b) < d;
    const drawNp = p => { if (p.x < vx0 - 40 || p.x > vx1 + 40) return; shadow(p.x, p.y + 1, 8, .16); if (p.kind === 'dogw') { const dx = p.x + p.dir * 22; shadow(dx, p.y + 1, 7, .14); c.strokeStyle = '#ef4444'; c.lineWidth = .7; c.beginPath(); c.moveTo(p.x + p.dir * 5, p.y - 22); c.lineTo(dx + p.dir * 4, p.y - 13); c.stroke(); dog(dx, p.y, p.dir, p.ph); } person(p.x, p.y, p.y > 240 ? 1.08 : .98, p.dir, p.ph, Object.assign({ amp: p.kind === 'jog' ? 1.25 : p.kind === 'old' ? .6 : .9, lean: p.kind === 'jog' ? .16 : p.kind === 'old' ? .14 : 0 }, p.look)); };
    const drawDr = d => { if (nt < .45 || d.x < vx0 - 40 || d.x > vx1 + 40) return; shadow(d.x, d.y + 1, 8, .16); person(d.x, d.y, 1.02, d.dir, d.ph, Object.assign({ amp: .55, sway: Math.sin(amb * 2.6 + d.ph) * .2 }, DRUNK)); };
    NP.forEach(p => { if (p.y < 240) drawNp(p); }); drawDr(DR[0]);
    // 駅員さん（東京駅）
    if (near(XT + 30, cam + vw / 2, vw)) { shadow(XT + 30, 231, 8, .16); person(XT + 30, 230, 1, w.x < XT + 30 ? -1 : 1, 0, Object.assign({ amp: 0, armUp: amb - arrT < 2.4 }, STAFF)); }
    walker(w, nt, hr);
    // 取材の人たち（新橋・昼だけ）
    if (isDay && near(XS - 50, cam + vw / 2, vw)) { const pt = near(w.x, XS, 70) && phase === 'walk'; shadow(XS - 40, 254, 8, .16); shadow(XS - 60, 254, 8, .16); person(XS - 60, 253, 1.06, 1, 0, Object.assign({ amp: 0, tvcam: 1 }, CAM)); person(XS - 40, 253, 1.04, 1, 0, Object.assign({ amp: 0, point: pt, mic: 1 }, REP)); }
    pigeons(w);
    NP.forEach(p => { if (p.y >= 240) drawNp(p); }); drawDr(DR[1]);
  }
  function particles() {
    for (const p of parts) {
      if (p.t < 0 || p.k === 'fw') continue; const u = p.t / p.life;
      if (p.k === 'conf' || p.k === 'leaf') { c.save(); c.translate(p.x, p.y); c.rotate(p.rot); c.globalAlpha = 1 - u * u; c.fillStyle = p.col; if (p.k === 'leaf') { c.beginPath(); c.ellipse(0, 0, 2.6, 1.3, 0, 0, TAU); c.fill(); } else c.fillRect(-p.sz / 2, -p.sz / 3, p.sz, p.sz * .66); c.restore(); }
      else if (p.k === 'steam') { c.fillStyle = `rgba(245,245,245,${(.55 * (1 - u)).toFixed(3)})`; c.beginPath(); c.arc(p.x, p.y, p.sz * (1 + u * 2.2), 0, TAU); c.fill(); }
      else if (p.k === 'dust') { c.fillStyle = `rgba(214,206,190,${(.7 * (1 - u)).toFixed(3)})`; c.beginPath(); c.arc(p.x, p.y, p.sz * (1 + u * 1.5), 0, TAU); c.fill(); }
      else if (p.k === 'sweat') { c.fillStyle = `rgba(96,165,250,${(1 - u).toFixed(3)})`; c.beginPath(); c.moveTo(p.x, p.y - 2.2); c.quadraticCurveTo(p.x + 1.8, p.y + .6, p.x, p.y + 1.6); c.quadraticCurveTo(p.x - 1.8, p.y + .6, p.x, p.y - 2.2); c.fill(); }
      else if (p.k === 'txt') { c.globalAlpha = 1 - u; c.fillStyle = p.col; c.font = `bold ${8 + u * 5}px system-ui,sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(p.txt, p.x, p.y); c.globalAlpha = 1; }
    }
    c.globalAlpha = 1;
  }
  function sky(hr, nt) {   // うしろ側にかく（destination-over）ので、手前のものから
    for (const cl of CLOUDS) {
      const x = (((cl.x + amb * cl.v) % 1.4) - .2) * vw, a = .9 - nt * .55, col = hr > 16.4 && hr < 19 ? '255,214,190' : nt > .5 ? '150,160,200' : '255,255,255';
      c.fillStyle = `rgba(${col},${a.toFixed(2)})`; c.beginPath(); c.ellipse(x, cl.y, 22 * cl.s, 7 * cl.s, 0, 0, TAU); c.ellipse(x - 12 * cl.s, cl.y + 3 * cl.s, 13 * cl.s, 5.5 * cl.s, 0, 0, TAU); c.ellipse(x + 13 * cl.s, cl.y + 2.5 * cl.s, 15 * cl.s, 6 * cl.s, 0, 0, TAU); c.fill();
    }
    if (hr > 5.4 && hr < 18.8) { const a = (hr - 6) / 12 * Math.PI, x = vw / 2 - Math.cos(a) * vw * .44, y = 150 - Math.sin(a) * 128, low = 1 - clamp(Math.sin(a), 0, 1); c.fillStyle = mix([255, 244, 170], [255, 150, 80], low); c.beginPath(); c.arc(x, y, 11, 0, TAU); c.fill(); glow(x, y, 46, low > .6 ? '255,170,100' : '255,240,180', .5); }
    if (hr > 17.6 || hr < 6.4) { const hh = hr < 12 ? hr + 24 : hr, a = (hh - 18) / 12 * Math.PI, x = vw / 2 - Math.cos(a) * vw * .42, y = 150 - Math.sin(a) * 122; c.fillStyle = '#fef9c3'; c.beginPath(); c.arc(x, y, 9, -Math.PI * .5, Math.PI * .5); c.bezierCurveTo(x + 5, y + 5, x + 5, y - 5, x, y - 9); c.fill(); glow(x, y, 30, '254,249,195', .25 * nt); }
    if (nt > .05) for (const s of STARS) { c.fillStyle = `rgba(255,255,255,${(nt * (.45 + .45 * Math.sin(amb * 2 + s.p))).toFixed(2)})`; c.fillRect(s.x * vw, s.y, s.s, s.s); }
    const [top, bot] = skyAt(hr), g = c.createLinearGradient(0, 0, 0, 220); g.addColorStop(0, top); g.addColorStop(1, bot); c.fillStyle = g; c.fillRect(0, 0, vw, 300);
  }
  function chip(x, y, lines, align, big) {
    c.textBaseline = 'middle'; c.textAlign = 'left'; let wmax = 0; const fs = lines.map((s, i) => `${i === 0 && big ? 'bold 14' : i === 0 ? 'bold 10.5' : '9.5'}px system-ui,sans-serif`);
    lines.forEach((s, i) => { c.font = fs[i]; wmax = Math.max(wmax, c.measureText(s).width); });
    const h = (big ? 19 : 15) + (lines.length - 1) * 13 + 7, w = wmax + 14, x0 = align === 'r' ? x - w : x;
    c.fillStyle = 'rgba(15,23,42,.78)'; rr(x0, y, w, h, 6); c.fill(); c.fillStyle = '#fff';
    lines.forEach((s, i) => { c.font = fs[i]; c.fillStyle = i ? '#cbd5e1' : '#fff'; c.fillText(s, x0 + 7, y + (i === 0 ? (big ? 13 : 11) : (big ? 15 : 11) + i * 13)); });
  }
  function hud(w) {
    const sh = simHour(), hh = Math.floor(sh), mm = Math.floor((sh - hh) * 60), tt = `${hh}:${String(mm).padStart(2, '0')}`;
    const d = Math.min(day + 1, R.days);
    chip(6, 6, [`${fn(d, 0)}日目／全${fn(R.days, 0)}日　${tt}`, `今日 ${fk(w.today)}／${fk(R.dM)}km`, `合計 ${fk(walked)}／${fk(R.total)}km`], 'l');
    const cur = phase === 'done' ? (R.rem ? `${fn(R.full + 1, 0)}往復目の${R.out ? '行き' : '帰り'}で終わり` : 'ぴったり終わり') : `${fn(w.trips + 1, 0)}往復目・${w.dir > 0 ? '行き ▶' : '◀ 帰り'}`;
    chip(vw - 6, 6, [`🔁 ${fn(w.trips, 0)}往復`, cur], 'r', true);
    if (phase !== 'done' && fastSky()) { c.font = 'bold 9px system-ui,sans-serif'; c.textAlign = 'center'; c.fillStyle = 'rgba(255,255,255,.9)'; c.fillText('⏩ 早送り中（空はゆっくり変えています）', vw / 2, 292); }
    if (!playing && phase !== 'done') { c.fillStyle = 'rgba(15,23,42,.6)'; rr(vw / 2 - 44, 132, 88, 26, 8); c.fill(); c.fillStyle = '#fff'; c.font = 'bold 12px system-ui,sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('⏸ 止めています', vw / 2, 145.5); }
  }
  function bubbles(w) {
    for (const b of bub) {
      const p = b.who === 'w' ? [w.x - cam, FY - 62 - (phase === 'sleep' ? -30 : 0)] : b.who === 'rep' ? [XS - 40 - cam, 200] : [XT + 30 - cam, 176];
      c.font = 'bold 9.5px system-ui,sans-serif'; const tw = c.measureText(b.text).width + 14, x0 = clamp(p[0] - tw / 2, 4, vw - tw - 4), y0 = Math.max(52, p[1] - 18);
      c.fillStyle = 'rgba(255,255,255,.96)'; c.strokeStyle = 'rgba(15,23,42,.55)'; c.lineWidth = .8; rr(x0, y0, tw, 18, 7); c.fill(); c.stroke();
      const tx = clamp(p[0], x0 + 8, x0 + tw - 8); c.beginPath(); c.moveTo(tx - 4, y0 + 17.6); c.lineTo(tx, y0 + 24); c.lineTo(tx + 4, y0 + 17.6); c.closePath(); c.fill();
      c.fillStyle = '#0f172a'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(b.text, x0 + tw / 2, y0 + 9.4);
    }
  }
  function drawBanner() {
    if (!banner) return; const u = clamp((amb - banner.t0) / .25, 0, 1), sc = 1 + (1 - u) * .35 + (banner.hold ? Math.sin(amb * 3) * .012 : 0);
    c.save(); c.translate(vw / 2, banner.hold ? 96 : 84); c.scale(sc, sc);
    let fs = 17; c.font = `bold ${fs}px system-ui,sans-serif`; let w1 = c.measureText(banner.text).width; if (w1 > vw - 40) { fs *= (vw - 40) / w1; c.font = `bold ${fs}px system-ui,sans-serif`; w1 = vw - 40; }
    let fs2 = 10; c.font = `${fs2}px system-ui,sans-serif`; let w2 = c.measureText(banner.sub).width; if (w2 > vw - 40) { fs2 *= (vw - 40) / w2; w2 = vw - 40; }
    const w = Math.max(w1, w2) + 26;
    c.fillStyle = banner.hold ? 'rgba(180,50,28,.94)' : 'rgba(15,118,110,.94)'; rr(-w / 2, -22, w, 44, 10); c.fill(); c.strokeStyle = 'rgba(255,255,255,.85)'; c.lineWidth = 1.2; c.stroke();
    c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = `bold ${fs}px system-ui,sans-serif`; c.fillText(banner.text, 0, -6); c.font = `${fs2}px system-ui,sans-serif`; c.fillStyle = '#fef3c7'; c.fillText(banner.sub, 0, 12);
    c.restore();
  }
  function minimap(w) {
    c.fillStyle = '#fffdf7'; c.fillRect(0, 300, vw, 40); c.fillStyle = '#e2ded4'; c.fillRect(0, 300, vw, 1);
    const x0 = 34, x1 = vw - 34, y = 316, X = f => x0 + (x1 - x0) * f, f = w.pos / R.one;
    c.strokeStyle = '#cbd5e1'; c.lineWidth = 4; c.lineCap = 'round'; c.beginPath(); c.moveTo(x0, y); c.lineTo(x1, y); c.stroke();
    c.strokeStyle = '#14b8a6'; c.beginPath(); if (w.dir > 0) { c.moveTo(x0, y); c.lineTo(X(f), y); } else { c.moveTo(x1, y); c.lineTo(X(f), y); } c.stroke();
    c.textAlign = 'center'; c.textBaseline = 'middle';
    for (const [ff, n] of [[0, '東京'], [YU, '有楽町'], [1, '新橋']]) { c.fillStyle = '#fff'; c.strokeStyle = '#334155'; c.lineWidth = 1.6; c.beginPath(); c.arc(X(ff), y, 4.2, 0, TAU); c.fill(); c.stroke(); c.fillStyle = '#0f172a'; c.font = 'bold 9.5px system-ui,sans-serif'; c.fillText(n, X(ff), y + 14); }
    c.fillStyle = '#64748b'; c.font = '8px system-ui,sans-serif'; c.fillText(fk(R.one * YU) + 'km', X(YU / 2), y - 9); c.fillText(fk(R.one * (1 - YU)) + 'km', X((1 + YU) / 2), y - 9);
    const mx = X(f); c.fillStyle = '#dc2626'; c.beginPath(); c.arc(mx, y, 5, 0, TAU); c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 1.4; c.stroke();
    if (phase !== 'done') { c.fillStyle = '#fff'; c.beginPath(); c.moveTo(mx + w.dir * 3, y); c.lineTo(mx - w.dir * 1.6, y - 2.6); c.lineTo(mx - w.dir * 1.6, y + 2.6); c.closePath(); c.fill(); }
  }
  function draw() {
    size();
    const w = wstate(), hr = skyHour(), nt = nightAt(hr), k = S * dpr;
    if (!camInit) { cam = camTarget(w); camInit = true; }
    cam = clamp(cam, 0, Math.max(0, WW - vw)); vx0 = cam; vx1 = cam + vw; LR.length = 0; LG.length = 0; LS.length = 0;
    c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.clearRect(0, 0, cv.width, cv.height);
    c.save(); c.beginPath(); c.rect(0, 0, cv.width, 300 * k); c.clip();
    c.setTransform(k, 0, 0, k, -cam * k, 0);
    // ① 街（うしろ）。夜は暗くして、窓や看板の明かりをのせる
    skyline(nt); rails(nt); viaduct(nt, hr); tokyo(nt, hr); shimbashiBack(nt); ground(); street(nt, hr); sl(nt);
    const dark = nt > .03;
    if (dark) {
      c.setTransform(k, 0, 0, k, 0, 0); c.globalCompositeOperation = 'source-atop'; c.fillStyle = `rgba(8,12,42,${(.6 * nt).toFixed(3)})`; c.fillRect(0, 0, vw, 300);
      c.setTransform(k, 0, 0, k, -cam * k, 0); c.globalCompositeOperation = 'source-over'; c.globalAlpha = nt;
      const grp = {}; for (const q of LR) (grp[q[4]] || (grp[q[4]] = [])).push(q);
      for (const col in grp) { c.fillStyle = col; c.beginPath(); for (const q of grp[col]) c.rect(q[0], q[1], q[2], q[3]); c.fill(); }
      for (const f of LS) f(); c.globalAlpha = 1;
      // ② 人と車は別の紙にかいて暗くしてから重ねる（明かりの手前を歩けるように）
      if (fcv.width !== cv.width || fcv.height !== cv.height) { fcv.width = cv.width; fcv.height = cv.height; }
      c = fc; c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.clearRect(0, 0, fcv.width, fcv.height); c.setTransform(k, 0, 0, k, -cam * k, 0);
    }
    cars.forEach(q => { if (!q.lane) car(q, nt); });
    people(w, nt, hr); signals(nt);
    cars.forEach(q => { if (q.lane) car(q, nt); });
    cross.forEach(q => { const sc = .98 + (q.y - 250) / 60 * .22; shadow(q.x, q.y + 1, 8, .18); person(q.x, q.y, sc, q.dir, q.ph, Object.assign({ amp: .8 }, LOOKS[q.kind])); });
    particles();
    if (dark) {
      c.setTransform(k, 0, 0, k, 0, 0); c.globalCompositeOperation = 'source-atop'; c.fillStyle = `rgba(8,12,42,${(.5 * nt).toFixed(3)})`; c.fillRect(0, 0, vw, 300); c.globalCompositeOperation = 'source-over';
      c = mc; c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(fcv, 0, 0);
      c.setTransform(k, 0, 0, k, -cam * k, 0); c.globalCompositeOperation = 'lighter'; for (const q of LG) { if (q[0] + q[2] < vx0 || q[0] - q[2] > vx1) continue; c.globalAlpha = nt * q[4]; c.drawImage(glowImg(q[3]), q[0] - q[2], q[1] - q[2], q[2] * 2, q[2] * 2); }
    }
    c.setTransform(k, 0, 0, k, -cam * k, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'lighter';
    for (const p of parts) if (p.k === 'fw' && p.t >= 0) { const u = p.t / p.life; c.fillStyle = `rgba(${p.col},${(1 - u).toFixed(3)})`; c.beginPath(); c.arc(p.x, p.y, 1.5, 0, TAU); c.fill(); c.fillStyle = `rgba(${p.col},${(.35 * (1 - u)).toFixed(3)})`; c.beginPath(); c.arc(p.x - p.vx * .04, p.y - p.vy * .04, 1.1, 0, TAU); c.fill(); }
    c.globalCompositeOperation = 'destination-over'; c.setTransform(k, 0, 0, k, 0, 0); sky(hr, nt);
    c.restore(); c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.setTransform(k, 0, 0, k, 0, 0);
    hud(w); bubbles(w); drawBanner(); minimap(w);
  }

  // ---------- 操作 ----------
  function updPlay() { $('tsPlay').textContent = phase === 'done' ? '▶ もう一度' : playing ? '⏸ 止める' : '▶ 歩く'; document.querySelectorAll('[data-sp]').forEach(b => b.classList.toggle('on', +b.dataset.sp === speed)); }
  function restart() {
    R = calc(); walked = 0; day = 0; phase = 'walk'; sleepLeft = 0; playing = true; parts = []; bub = []; banner = null; camInit = false; talkT = 3; arrS = arrT = -9; pigS = 'g';
    say('w', 'よし、新橋まで歩こう。', 2.4); updPlay(); render();
  }
  const num = (el, lo, hi, def) => { const v = parseFloat(el.value); return isFinite(v) ? clamp(v, lo, hi) : def; };
  function pair(kId, nId, key, lo, hi, intg) {
    const k = $(kId), n = $(nId);
    const set = (v, from) => { v = intg ? Math.round(v) : Math.round(v * 100) / 100; st[key] = v; if (from !== k) k.value = v; if (from !== n) n.value = v; };
    k.addEventListener('input', () => { set(num(k, lo, hi, st[key]), k); restart(); });
    n.addEventListener('input', () => { if (n.value === '') return; set(num(n, lo, hi, st[key]), n); restart(); });
    n.addEventListener('blur', () => { n.value = st[key]; });
    return v => set(clamp(v, lo, hi), null);
  }
  const setDayKm = pair('kDay', 'nDay', 'dayKm', .1, 100), setSteps = pair('kSteps', 'nSteps', 'steps', 100, 150000, true), setDays = pair('kDays', 'nDays', 'days', 1, 3650, true), setStride = pair('kStride', 'nStride', 'stride', 30, 120, true), setOne = pair('kOne', 'nOne', 'oneWay', .1, 50);
  function setMode(m) { st.mode = m; document.querySelectorAll('#tsMode button').forEach(b => b.classList.toggle('on', b.dataset.v === m)); $('fKm').style.display = m === 'km' ? '' : 'none'; $('fSteps').style.display = m === 'steps' ? '' : 'none'; }
  $('tsMode').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; setMode(b.dataset.v); restart(); });
  $('tsAvg').addEventListener('click', () => { setMode('steps'); setSteps(AVG_STEPS); restart(); });
  document.querySelectorAll('[data-d]').forEach(b => b.addEventListener('click', () => { setDays(+b.dataset.d); restart(); }));
  $('nGoal').addEventListener('input', () => { const v = parseInt($('nGoal').value, 10); if (isFinite(v)) { st.goal = clamp(v, 1, 100000); render(); } });
  $('tsUse').addEventListener('click', () => { setDays(reverse(calc()).days); restart(); $('tsWrap').scrollIntoView({ behavior: 'smooth', block: 'center' }); });
  $('tsPlay').addEventListener('click', () => { if (phase === 'done') { restart(); return; } playing = !playing; updPlay(); });
  document.querySelectorAll('[data-sp]').forEach(b => b.addEventListener('click', () => { speed = +b.dataset.sp; if (phase !== 'done') playing = true; updPlay(); }));
  $('tsSkip').addEventListener('click', () => { if (phase === 'done') return; walked = R.total; day = R.days - 1; playing = true; finish(); updPlay(); });
  $('tsAgain').addEventListener('click', restart);
  cv.addEventListener('pointerdown', () => { if (phase === 'walk' && jump <= 0) { jump = 1; if (pigS === 'g') { pigS = 'f'; pigT = 0; } if (speed <= 4) say('w', ['ぴょん。', 'ジャンプしても距離は同じ。', 'よいしょ。'][Math.floor(Math.random() * 3)], 1.6); } });

  // ---------- シェア ----------
  function flash(s) { setBanner(s, '', 1.4); if (phase === 'done') setTimeout(() => { if (phase === 'done') finishBanner(); }, 1500); }
  function finishBanner() { const r = R; setBanner(`${fn(r.days, 0)}日で ${fn(r.full, 0)}往復${r.rem ? ` と ${fk(r.rem)}km` : ' ちょうど'}`, `合計${fk(r.total)}km ・ ${where(r)}`, 1e9, true); }
  const shareText = () => resultText(calc()) + 'でした🚶';
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flash('コピーしました'); } catch (e) { flash('コピーできませんでした'); } });

  // ---------- 動かす ----------
  let tPrev = performance.now(), lastDone = false;
  function loop(now) {
    const dt = Math.min(.1, (now - tPrev) / 1000); tPrev = now;
    tick(dt); if ((phase === 'done') !== lastDone) { lastDone = phase === 'done'; updPlay(); }
    draw(); requestAnimationFrame(loop);
  }
  size(); restart();
  for (let i = 0; i < 90; i++) { updCars(.1); }   // 最初から車がいるように
  window.addEventListener('resize', () => { camInit = false; });
  requestAnimationFrame(loop);
  window.__t = {
    step(sec) { let left = Math.max(0, +sec || 0); const h = left > 600 ? left / 6000 : 1 / 30; let n = 0; while (left > 1e-9 && n++ < 20000) { const d = Math.min(h, left); tick(d); left -= d; } lastDone = phase === 'done'; updPlay(); draw(); },
    set(o) {
      o = o || {}; let re = false;
      if (o.mode) { setMode(o.mode === 'steps' ? 'steps' : 'km'); re = true; }
      if (o.dayKm != null) { setMode('km'); setDayKm(+o.dayKm); re = true; }
      if (o.steps != null) { setMode('steps'); setSteps(+o.steps); re = true; }
      if (o.stride != null) { setStride(+o.stride); re = true; }
      if (o.days != null) { setDays(+o.days); re = true; }
      if (o.oneWay != null) { setOne(+o.oneWay); re = true; }
      if (o.goal != null) { st.goal = clamp(Math.round(+o.goal), 1, 100000); $('nGoal').value = st.goal; render(); }
      if (re) restart();
      if (o.speed != null) { speed = clamp(+o.speed, .25, 512); updPlay(); }
      if (o.playing != null) { playing = !!o.playing; updPlay(); }
      draw();
    },
    get s() {
      const w = wstate(), r = calc(), v = reverse(r);
      return { day: Math.min(day + 1, R.days), days: R.days, hour: +simHour().toFixed(2), skyHour: +skyHour().toFixed(2), night: +nightAt(skyHour()).toFixed(2), phase, playing, speed,
        walkedKm: +(walked / 1000).toFixed(4), totalKm: r.total / 1000, trips: w.trips, posKm: +(w.pos / 1000).toFixed(4), dir: w.dir, x: +w.x.toFixed(1), cam: +cam.toFixed(1), finished: phase === 'done',
        dayKm: r.dM / 1000, oneWayKm: r.one / 1000, full: r.full, remKm: r.rem / 1000, ratio: r.ratio, lastOut: r.out, lastPosKm: r.pos / 1000, where: where(r),
        goal: st.goal, goalDays: v.days, goalPerDayKm: v.perDayKm, share: shareText(), trains: trains.length, cars: cars.length, parts: parts.length, banner: banner ? banner.text : null };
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
    <p class="ts-note" style="font-weight:400">{esc(NOTE)}</p>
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
