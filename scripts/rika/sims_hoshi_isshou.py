# -*- coding: utf-8 -*-
"""理科の授業向けシミュ：星（恒星）の一生とHR図（2026-12-03）
   hoshi-isshou … 高校「地学」（4）宇宙の構造 ア（ｲ）㋐ 恒星の性質と進化／「地学基礎」（2）ア（ｱ）㋐（太陽の誕生とエネルギー源）／中3「惑星と恒星」の発展
   ① 一生を進める（星間雲→原始星→主系列星→赤色巨星→惑星状星雲＋白色矮星／超新星爆発→中性子星・ブラックホール。星の絵＋断面＋HR図の上の道すじ）
   ② HR図を読む（実在の星・好きな点を押すと、温度・光度・半径・質量。同じ縮尺の大きさくらべ）
   ③ 質量をくらべる（3つの星を同じ時計で進めて、寿命と最期をくらべる）
   数値の出どころ：
     主系列星の表面温度・光度・質量 … Pecaut & Mamajek (2013) の主系列星の平均値の表（E. Mamajek 公開版 2022.04.16）
     実在の星 … 各恒星の観測研究で公表されている値を丸めたもの（英語版ウィキペディアの各恒星の項目が引用する値で 2026-12-03 に確認）
     寿命 … 100億年×（質量÷光度）の近似。巨星の期間＝主系列の約1割、原始星の期間＝主系列の約200分の1 はめやす。
     最期の分かれ目 … 太陽の約8倍（国立天文台 2021-06-29）、太陽の半分より軽い星は赤色巨星にならない（JAXA 宇宙科学研究所キッズサイト）、
                      ブラックホールは「太陽の数十倍以上」（同）→ 図では30倍を境にした。
   進化の道すじ（HR図の線）は、節目の点をなめらかにつないだ模式図。"""
import json, math
from common import T, N, P, slider, select, btn, stats

MEXT_KOU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1407074.htm"
MEXT_CHU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1387016.htm"
def A(url, label): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)

SIMS = []

# ---------- データ（記事の表と JS の両方で同じものを使う） ----------
# 主系列星の平均的な値：[質量(太陽=1), 表面温度K, log10(光度/太陽)]（Pecaut & Mamajek 2013 の表。太陽の行だけ 5772 K・光度1 に置きかえ）
MSD = [[0.090, 2680, -3.19], [0.102, 2810, -2.98], [0.162, 3060, -2.52], [0.23, 3210, -2.14], [0.37, 3430, -1.79],
       [0.44, 3560, -1.54], [0.50, 3660, -1.39], [0.57, 3850, -1.16], [0.70, 4440, -0.76], [0.88, 5270, -0.34],
       [1.00, 5772, 0.0], [1.06, 5930, 0.13], [1.33, 6550, 0.56], [1.61, 7220, 0.86], [2.18, 9700, 1.58],
       [3.38, 12300, 2.19], [5.4, 17000, 2.99], [7.3, 20600, 3.43], [11.8, 26000, 4.13], [17.7, 31400, 4.65],
       [23.6, 35100, 4.99], [35, 39500, 5.36], [43, 41400, 5.54], [59, 44900, 5.82]]
MASSES = [0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40]
# 実在の星：n名前 / sp スペクトル型 / T 表面温度K / L 光度(太陽=1) / M 質量(太陽=1・文字) / kind / lb ラベルの位置 [dx,dy,そろえ] / note
STARS = [
    dict(n="太陽", few=1, sp="G2", T=5772, L=1, M="1", kind="主系列星", lb=[8, 4, "left"], note="地球にいちばん近い恒星。誕生から約46億年の主系列星です。"),
    dict(n="シリウス", few=1, sp="A1", T=9845, L=24.7, M="2.1", kind="主系列星", lb=[-8, 12, "right"], note="おおいぬ座。太陽をのぞくと、全天でいちばん明るく見える恒星です。"),
    dict(n="ベガ", sp="A0", T=9600, L=47, M="2.1", kind="主系列星", lb=[-8, -4, "right"], note="こと座。夏の大三角の1つ（おりひめ星）。速く自転していて、極と赤道で表面温度がちがいます（平均の値）。"),
    dict(n="アルタイル", sp="A7", T=7700, L=10.6, M="1.9", kind="主系列星", lb=[-2, 20, "center"], note="わし座。夏の大三角の1つ（ひこ星）。速く自転しています（表面温度は平均の値）。"),
    dict(n="プロキオン", sp="F5", T=6582, L=7.0, M="1.5", kind="主系列星", lb=[8, -3, "left"], note="こいぬ座。冬の大三角の1つ。主系列星から巨星へ移りはじめている星です。"),
    dict(n="スピカ", few=1, sp="B1", T=25300, L=20500, M="10", kind="主系列星", lb=[8, 4, "left"], note="おとめ座。高温で青白い星。2つの星が回り合う連星で、明るいほうの星の値です。主系列星から巨星へ移りはじめています。"),
    dict(n="バーナード星", few=1, sp="M4", T=3300, L=0.0034, M="0.16", kind="主系列星", lb=[-8, 2, "right"], note="へびつかい座。太陽系から約6光年にある、暗く赤い主系列星（赤色矮星）です。"),
    dict(n="プロキシマ・ケンタウリ", short="プロキシマ", sp="M5.5", T=2900, L=0.0016, M="0.12", kind="主系列星", lb=[-8, 13, "right"], note="ケンタウルス座。太陽系にいちばん近い恒星（約4.2光年）。赤色矮星です。"),
    dict(n="アルデバラン", few=1, sp="K5", T=3900, L=439, M="1.0", kind="巨星", lb=[-9, -2, "right"], note="おうし座。オレンジ色の巨星（赤色巨星）です。"),
    dict(n="アークトゥルス", sp="K1.5", T=4290, L=170, M="1.1", kind="巨星", lb=[-9, 12, "right"], note="うしかい座。春の大曲線にあるオレンジ色の巨星です。"),
    dict(n="ベテルギウス", few=1, sp="M1〜M2", T=3600, L=87000, M="14〜19", kind="超巨星", lb=[-10, -5, "right"], note="オリオン座。冬の大三角の1つ。明るさが変わる赤色超巨星で、値は研究によって幅があります。"),
    dict(n="アンタレス", sp="M1.5", T=3660, L=75900, M="13〜16", kind="超巨星", lb=[-10, 14, "right"], note="さそり座。赤色超巨星。値は研究によって幅があります。"),
    dict(n="リゲル", few=1, sp="B8", T=12100, L=120000, M="21", kind="超巨星", lb=[9, -3, "left"], note="オリオン座。高温で青白い超巨星です。"),
    dict(n="シリウスB", few=1, sp="DA（白色矮星）", T=25400, L=0.0245, M="1.0", kind="白色矮星", lb=[8, 4, "left"], note="シリウスのまわりを回る伴星。地球より少し小さいのに、質量は太陽とほぼ同じです。"),
    dict(n="プロキオンB", sp="DQ（白色矮星）", T=7740, L=0.00049, M="0.6", kind="白色矮星", lb=[8, 4, "left"], note="プロキオンの伴星。冷えて暗くなった白色矮星です。"),
]

def ms_of(M):
    x = math.log10(M); rows = [(math.log10(m), math.log10(t), l) for m, t, l in MSD]
    if x <= rows[0][0]: return rows[0][1], rows[0][2]
    for a, b in zip(rows, rows[1:]):
        if x <= b[0]:
            f = (x - a[0]) / (b[0] - a[0]); return a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f
    return rows[-1][1], rows[-1][2]
def t_ms(M): return 1e10 * M / 10 ** ms_of(M)[1]
def sig2(v):
    e = math.floor(math.log10(v)); f = 10.0 ** (e - 1); return math.floor(v / f + 0.5) * f
def nstr(v):
    v = sig2(v)
    if v >= 100: return "{:,}".format(int(round(v)))
    if v >= 10: return str(int(round(v)))
    return ("%.2g" % v)
def fmt_y(y):
    if y < 1e4: return "約" + nstr(y) + "年"
    if y < 1e8: return "約" + nstr(y / 1e4) + "万年"
    if y < 1e12: return "約" + nstr(y / 1e8) + "億年"
    return "約" + nstr(y / 1e12) + "兆年"
def fmt_x(v):
    if v >= 1e8: return nstr(v / 1e8) + "億"
    if v >= 1e4: return nstr(v / 1e4) + "万"
    return nstr(v)
def fmt_t(t): return "{:,}".format(int(sig2(t) if t >= 10000 else round(t / 100.0) * 100))
def spec(t):
    for c, lo, col in [("O", 30000, "青"), ("B", 10000, "青白"), ("A", 7500, "白"), ("F", 6000, "うすい黄"), ("G", 5300, "黄"), ("K", 3900, "だいだい"), ("M", 0, "赤")]:
        if t >= lo: return c, col
def fate(M):
    if M < 0.46: return "赤色巨星にならず、ヘリウムの白色矮星へ（計算による予想）"
    if M < 8: return "赤色巨星 → 惑星状星雲 → 白色矮星"
    return ("超巨星" if M >= 30 else "赤色超巨星") + " → 超新星爆発 → " + ("ブラックホール" if M >= 30 else "中性子星")
def r_of(t, l): return math.sqrt(l) / (t / 5772.0) ** 2

LIFE_ROWS = []
for m in [0.1, 0.5, 1, 2, 5, 8, 10, 20, 40]:
    lt, ll = ms_of(m); t = 10 ** lt
    LIFE_ROWS.append(["%s倍" % m, "約%s K（%s型・%s）" % (fmt_t(t), spec(t)[0], spec(t)[1]), "%s倍" % fmt_x(10 ** ll), fmt_y(t_ms(m)), fate(m)])
STAR_ROWS = [[s["n"], s["kind"], s["sp"], "約%s K" % fmt_t(s["T"]), "%s倍" % fmt_x(s["L"]), "%s倍" % fmt_x(r_of(s["T"], s["L"])), "%s倍" % s["M"]] for s in STARS]

STAGE = r'''
<style>
.hs-tabs{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;width:100%;max-width:640px;}
.hs-tabs button{flex:1 1 150px;border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:9px 8px;font:inherit;font-size:13.5px;font-weight:800;color:var(--ink-2);cursor:pointer;}
.hs-tabs button.on{background:#0e7490;border-color:#0e7490;color:#fff;}
.hs-wrap{display:flex;flex-direction:column;align-items:center;gap:10px;width:100%;}
.hs-wrap canvas{display:block;}
.hs-wrap.hr #gr{order:1;cursor:pointer;}
.hs-wrap.hr #cv{order:2;}
</style>
<div class="hs-tabs" role="tablist">
  <button type="button" data-m="life" class="on">① 一生を進める</button>
  <button type="button" data-m="hr">② HR図を読む</button>
  <button type="button" data-m="cmp">③ 質量をくらべる</button>
</div>
<div class="hs-wrap" id="hsw">
<canvas id="cv" class="lab" width="640" height="380" aria-label="星の一生のようす。星間雲から原始星、主系列星、赤色巨星をへて、白色矮星や超新星爆発にいたる変化を、星の絵と断面の図で見られます（下の帯を指でなぞると、段階を動かせます）"></canvas>
<canvas id="gr" class="lab" width="640" height="350" aria-label="HR図。横軸は表面温度とスペクトル型（左が高温）、縦軸は光度（太陽＝1）。主系列星・巨星・超巨星・白色矮星の領域と、実在の星の位置、進化の道すじを表示します（②では星や好きな場所を押せます）"></canvas>
</div>
'''

ARTICLE = '''
<h2>このシミュレーションでわかること</h2>
<p>恒星は、うすいガスとちりの雲（星間雲）が重力で集まって生まれ、<b>原始星</b>をへて、中心部で水素がヘリウムに変わる核融合が続く<b>主系列星</b>になります。主系列星としてすごす時間は一生の大部分をしめ、<b>質量が大きく明るい星ほど寿命が短く</b>なります。そのあとの進み方と最期は質量で決まり、太陽くらいの星は<b>赤色巨星 → 惑星状星雲 → 白色矮星</b>、太陽の約8倍より重い星は<b>赤色超巨星 → 超新星爆発 → 中性子星またはブラックホール</b>になります。</p>
<p><b>HR図</b>（ヘルツシュプルング・ラッセル図）は、横軸に表面温度（スペクトル型）、縦軸に光度（絶対等級）をとって恒星をならべた図です。恒星は、主系列星・巨星（赤色巨星）・超巨星・白色矮星のグループに分かれてならび、1つの星は一生のあいだに図の上を移動していきます。</p>
<p>単元：高等学校「地学」（4）宇宙の構造 ア（ｲ）恒星と銀河系 ㋐ 恒星の性質と進化（HR図、質量による進化の速さ・終末・生成元素のちがい）／「地学基礎」（2）変動する地球 ア（ｱ）㋐ 宇宙，太陽系と地球の誕生（太陽の誕生と太陽のエネルギー源）。中学校 第2分野（6）地球と宇宙「惑星と恒星」（中学3年）の発展としても使えます。</p>

<h2>授業での使い方</h2>
<ul>
<li><b>導入</b>：「① 一生を進める」を電子黒板にうつし、太陽（質量1倍）の一生を通して見せます。「太陽はこのあとどうなるだろう」「いまの太陽は一生のどのあたりだろう」と問いかけてから進めると、予想と結果をくらべられます。下の帯を指でなぞると、好きな段階で止められます。</li>
<li><b>展開</b>：質量のスライダーを 0.5倍・1倍・10倍・30倍 などに変え、HR図の上の道すじと「星の中のようす（断面）」を見くらべます。「② HR図を読む」では、実在の星を押して、表面温度・光度から半径を考えさせます（同じ温度で光度が100倍なら、半径は10倍）。</li>
<li><b>まとめ</b>：「③ 質量をくらべる」で3つの星を同じ時計で進め、「質量が大きい星ほど寿命が短い」「質量で最期と、つくられる元素がちがう」ことを確かめます。からだをつくる炭素や酸素、鉄がどこでできたかを話し合う発展にもつながります。</li>
</ul>
<p>問いの例：</p>
<ol>
<li>質量が太陽の10倍の主系列星は、光度がおよそ何倍でしょう。燃料（質量）が10倍あるのに、寿命が太陽よりずっと短いのはなぜでしょう。</li>
<li>ベテルギウスとバーナード星は、どちらも表面温度が3000〜4000 Kの赤い星です。光度が大きくちがうのはなぜでしょう。HR図の位置から半径をくらべてみよう。</li>
<li>太陽は超新星爆発を起こすでしょうか。HR図の上で、太陽はこのあとどのグループへ移っていくでしょう。</li>
</ol>

<h2>しくみ・解説</h2>
<h3>HR図の読み方</h3>
<p>横軸は表面温度で、<b>左ほど高温</b>です。表面温度のちがいは、星の色とスペクトル型（O・B・A・F・G・K・M）のちがいとして現れます。縦軸は光度（太陽を1とした明るさ）で、上ほど明るい星です。</p>
''' + T([["O", "約30,000 K以上", "青"], ["B", "約10,000〜30,000 K", "青白"], ["A", "約7,500〜10,000 K", "白"], ["F", "約6,000〜7,500 K", "うすい黄（黄白）"],
         ["G", "約5,300〜6,000 K", "黄（太陽はG型）"], ["K", "約3,900〜5,300 K", "だいだい"], ["M", "約3,900 K以下", "赤"]],
        ["スペクトル型", "表面温度（境目はおよその値）", "色"]) + '''
<p>星の光度は、表面積（半径の2乗）と、表面温度の4乗に比例します（シュテファン・ボルツマンの法則）。太陽を1とすると、</p>
<p style="text-align:center"><b>光度 ＝ 半径<sup>2</sup> ×（表面温度 ÷ 5772 K）<sup>4</sup></b></p>
<p>となるので、HR図の位置（表面温度と光度）がわかれば半径を計算できます。<b>右上の星は低温なのに明るい＝とても大きい星（巨星・超巨星）</b>、<b>左下の星は高温なのに暗い＝とても小さい星（白色矮星）</b>です。「② HR図を読む」で表示する半径は、この式で計算した値です。</p>
<p>図の右の目もりは絶対等級です。等級は5等級小さくなると明るさが100倍になるので、太陽の絶対等級を4.74等（全波長の光で見たとき）として、光度から 絶対等級＝4.74−2.5×log<sub>10</sub>（光度）で計算しています。目で見える光だけではかった絶対等級（太陽は約4.8等）とは、高温の星や低温の星で1〜2等ほどちがいます。</p>
<h3>実在の星（「② HR図を読む」にのせている星）</h3>
''' + T(STAR_ROWS, ["星", "グループ", "スペクトル型", "表面温度", "光度", "半径（計算）", "質量"]) + '''
<p>光度・半径・質量は、太陽を1としたときの倍率です。変光星や連星は、研究によって値に幅があります。</p>
<h3>主系列星：質量と光度、寿命</h3>
<p>主系列星は、質量が大きいほど表面温度が高く、光度が大きくなります。光度は、おおよそ質量の3〜4乗に比例します（質量−光度関係）。核融合の燃料の量は質量に比例し、燃料を使う速さは光度に比例するので、主系列星としての寿命は</p>
<p style="text-align:center"><b>寿命のめやす ＝ 約100億年 × 質量 ÷ 光度</b>（質量・光度は太陽を1とする）</p>
<p>で見積もることができます。光度が質量の3.5乗に比例するとすれば、寿命は質量の2.5乗に反比例します。質量が10倍の星は、燃料が10倍あっても数千倍の速さで使うので、寿命は太陽の数百分の1になります。</p>
''' + T(LIFE_ROWS, ["質量（太陽＝1）", "主系列星の表面温度", "光度", "主系列の寿命のめやす", "そのあと"]) + '''
''' + N("この表とシミュレーションの寿命は、上の式で計算した<b>近似</b>です。実際には、星の中で核融合に使える水素の割合が質量によってちがうため、くわしい計算とは数倍ずれることがあります（とくに、太陽の0.3倍より軽い星は全体がかきまざって水素のほとんどを使えるので、もっと長くなります）。表面温度と光度は、主系列星の平均的な値の表（Pecaut &amp; Mamajek 2013）から、質量でなめらかにつないで求めています。") + '''
<h3>星の一生の進み方</h3>
<ol>
<li><b>星間雲 → 原始星</b>：星間雲の中の、ガスの濃い部分が自分の重力で縮み、中心の温度が上がって原始星になります。原始星は、まだ核融合をしていません。重力で縮むときに出るエネルギーで光っています。</li>
<li><b>主系列星</b>：中心の温度が約1000万Kになると、水素がヘリウムに変わる核融合が始まります。ガスの圧力と重力がつり合って安定し、星は一生の大部分をこの姿ですごします。太陽は誕生から約46億年で、主系列星としての寿命（約100億年）の半ばにいます。</li>
<li><b>赤色巨星（重い星は赤色超巨星）</b>：中心部の水素を使いきると、ヘリウムの中心核は縮んで高温になり、そのまわりの殻で水素の核融合が進みます。外層は大きくふくらんで表面温度が下がり、HR図の右上へ移ります。中心が約1億Kになると、ヘリウムが炭素や酸素に変わる核融合が始まります。</li>
<li><b>最期</b>：太陽の約8倍より軽い星は、外層のガスがはなれて<b>惑星状星雲</b>になり、中心部は<b>白色矮星</b>として残ります。白色矮星は核融合をせず、余熱で光りながら冷えていきます。太陽の約8倍より重い星は、中心部でさらに重い元素の核融合が進み、最後に中心核がつぶれて<b>超新星爆発</b>を起こします。あとには<b>中性子星</b>か、とくに重い星では<b>ブラックホール</b>が残ります。</li>
</ol>
<h3>元素はどこでつくられるか</h3>
<p>星の中の核融合では、水素からヘリウム、ヘリウムから炭素・酸素がつくられます。太陽の約8倍より重い星では、さらにネオン・マグネシウム・ケイ素などをへて、鉄までの元素がつくられ、重い元素ほど内側にある「たまねぎ」のような層ができます。鉄は、核融合をしてもエネルギーを取り出せない元素です。鉄より重い元素（金やウランなど）は、超新星爆発や、中性子星どうしの合体のときにつくられると考えられています。こうしてできた元素は、惑星状星雲や超新星爆発で宇宙にまき散らされ、次の世代の星や惑星の材料になります。</p>
''' + P("質量が大きい星ほど明るくかがやき、短い時間で一生を終えます。太陽のような星は静かに白色矮星になり、太陽の約8倍より重い星は超新星爆発を起こします。HR図では、主系列星（左上から右下への帯）→ 右上の巨星・超巨星 → （軽い星は）左下の白色矮星、と移っていきます。") + '''
''' + N("この図で単純化している点：①HR図の上の<b>進化の道すじは模式図</b>です。主系列星の位置、赤色巨星のいちばん明るい所などの節目の点を決め、そのあいだをなめらかな線でつないでいます。実際の道すじは、もっと細かく折れ曲がり、星の成分などでも変わります。②時間の進み方は、<b>段階ごとに縮め方を変えて</b>います（主系列星の約100億年も、惑星状星雲の数万年も、数秒で見せています）。実際の年数は、下の帯と画面の数字で確かめてください。赤色巨星の期間（主系列の寿命の約1割）、原始星の期間（主系列の寿命の約200分の1）、星間雲が縮む期間（数十万年）は、めやすの値です。③星の絵の大きさは、半径の0.27乗に比例させて縮めています（実際の倍率は数字で表示）。色は、ちがいがわかりやすいように強調しています。④最期が分かれる質量の境目（太陽の約0.5倍・約8倍・約30倍）は、およその値で、はっきり決まっているわけではありません。ブラックホールになる境目は「太陽の数十倍以上」とされ、このシミュレーションでは30倍にしています。とくに重い星は、外層を吹き飛ばして赤くなりきらないことがあります。⑤太陽の約半分より軽い星の最期は、宇宙の年齢（約138億年）より先のことなので、計算による予想です。⑥断面の図は、層の厚さを見やすく変えた模式図です。") + '''
<h2>参考</h2>
<ul class="seo-refs">
<li>文部科学省「高等学校学習指導要領（平成30年告示）解説 理科編 理数編」（''' + A(MEXT_KOU, "文部科学省のページ") + '''）地学（4）宇宙の構造 ア（ｲ）㋐ 恒星の性質と進化（p.177〜178）、地学基礎（2）変動する地球 ア（ｱ）㋐（p.156）／「中学校学習指導要領（平成29年告示）解説 理科編」（''' + A(MEXT_CHU, "文部科学省のページ") + '''）第2分野（6）地球と宇宙「惑星と恒星」</li>
<li>''' + A("https://www.nao.ac.jp/news/science/2021/20210629-dos.html", "国立天文台「ついに発見された理論上の超新星—明らかになった恒星進化の分岐点—」（2021年6月29日）") + '''（白色矮星になるか超新星爆発を起こすかの分かれ目は太陽のおよそ8倍。分かれ目の質量の星は、酸素・ネオン・マグネシウムの中心核をつくる）</li>
<li>''' + A("https://www.nao.ac.jp/study/uchuzu/humn02.html", "国立天文台「宇宙図」人間の材料はどこから来たのか？") + '''（太陽くらいの星の寿命は約100億年、赤色巨星・惑星状星雲・白色矮星、重い星の超新星爆発と元素）</li>
<li>''' + A("https://www.kids.isas.jaxa.jp/faq/star/st03/000161.html", "JAXA宇宙科学研究所キッズサイト「ウチューンズ」星の一生") + '''（太陽の半分より軽い星は赤色巨星にならないこと、重い星の最期に中性子星かブラックホールが残ること）</li>
<li>M. J. Pecaut &amp; E. E. Mamajek (2013) Astrophysical Journal Supplement Series 208, 9 の主系列星の平均値の表（''' + A("https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt", "E. Mamajek による公開版 2022.04.16") + '''）：主系列星の質量・表面温度・光度</li>
<li>実在の星の表面温度・光度・質量：各恒星の観測研究で公表されている値を、2けたほどに丸めたものです（2026年12月に、英語版ウィキペディアの各恒星の項目が引用している値で確かめました）。教科書や理科年表の値と少しちがうことがあります。太陽の表面温度 5772 K は、国際天文学連合（IAU）が2015年に決めた基準の値です。</li>
<li>高等学校「地学」「地学基礎」の教科書（恒星の性質と進化、HR図、太陽の誕生とエネルギー源の章）</li>
</ul>
'''

FAQS = [
    ("HR図とは何ですか？縦軸と横軸は何を表していますか？", "HR図（ヘルツシュプルング・ラッセル図）は、恒星を、横軸に表面温度（スペクトル型）、縦軸に光度（絶対等級）をとってならべた図です。横軸は左ほど高温、縦軸は上ほど明るい星です。恒星は、左上から右下へのびる主系列星の帯、右上の巨星・超巨星、左下の白色矮星のグループに分かれます。"),
    ("主系列星とは何ですか？太陽は主系列星ですか？", "中心部で水素がヘリウムに変わる核融合が安定して続いている恒星を、主系列星といいます。恒星は一生の大部分を主系列星としてすごします。太陽も主系列星で、誕生から約46億年がたち、主系列星としての寿命（約100億年）の半ばにいます。"),
    ("質量が大きい星ほど寿命が短いのはなぜですか？", "質量が大きい主系列星は、中心の温度が高く、核融合がはげしく進むので、光度がとても大きくなります。光度はおおよそ質量の3〜4乗に比例します。燃料（質量）がふえる割合よりも、燃料を使う速さ（光度）がふえる割合のほうがずっと大きいので、寿命は短くなります。太陽の10倍の質量の星の寿命は、太陽の数百分の1（1000万年あまり）です。"),
    ("太陽は最後にどうなりますか？超新星爆発を起こしますか？", "太陽は超新星爆発を起こしません。約50億年後に中心部の水素を使いきると、外層が大きくふくらんで赤色巨星になります。そのあと、外層のガスがはなれて惑星状星雲になり、中心部は地球くらいの大きさの白色矮星として残ります。超新星爆発を起こすのは、太陽の約8倍より重い星です。"),
    ("赤色巨星は表面温度が低いのに、なぜ明るいのですか？", "星の光度は、表面積（半径の2乗）と表面温度の4乗に比例します。赤色巨星は表面温度が3000〜4000 Kほどと低いのですが、半径が太陽の数十倍から数百倍もあるので、表面積がとても大きく、全体としては太陽の数百倍から数千倍の明るさになります。HR図の右上にあるのは、このためです。"),
    ("白色矮星・中性子星・ブラックホールのちがいは何ですか？", "どれも恒星が一生を終えたあとに残る天体です。白色矮星は、太陽の約8倍より軽い星の中心部が残ったもので、大きさは地球くらいです。中性子星は、重い星が超新星爆発を起こしたあとに残る、半径10 kmほどの天体です。もとの星がとくに重いと、中心核がつぶれつづけて、光も出られないブラックホールになります。"),
    ("わたしたちのからだをつくる元素は、どこでできたのですか？", "水素とヘリウムのほとんどは、宇宙のはじまり（ビッグバン）のときにできました。炭素・酸素などは恒星の中の核融合でつくられ、重い星の中では鉄までの元素がつくられます。鉄より重い元素は、超新星爆発や中性子星どうしの合体のときにできると考えられています。これらが宇宙にまき散らされ、太陽系や地球、生物の材料になりました。"),
]

JS = r'''
const cv=$('cv'), gr=$('gr'), wrapEl=$('hsw');
function setup(c){ const dpr=Math.min(2,window.devicePixelRatio||1); const W=c.width,H=c.height; c.width=W*dpr; c.height=H*dpr; const x=c.getContext('2d'); x.setTransform(dpr,0,0,dpr,0,0); return {x:x,W:W,H:H,dpr:dpr}; }
const A1=setup(cv), A2=setup(gr), ctx=A1.x, W=A1.W, H=A1.H, g=A2.x, GW=A2.W, GH=A2.H, dpr=A1.dpr;
const TAU=Math.PI*2, lg=Math.log10, LTS=lg(5772);
const FONT='"Hiragino Sans","Noto Sans JP","Yu Gothic",Meiryo,sans-serif';
function p10(v){ return Math.pow(10,v); }
function txt(c,s,x,y,sz,col,al,w){ c.font=(w||700)+' '+sz+'px '+FONT; c.fillStyle=col; c.textAlign=al||'left'; c.fillText(s,x,y); c.textAlign='left'; }
function tw(c,s,sz,w){ c.font=(w||700)+' '+sz+'px '+FONT; return c.measureText(s).width; }
function fit(c,s,x,y,sz,col,al,w,maxW){ let z=sz; while(z>8.6&&tw(c,s,z,w)>maxW) z-=0.3; txt(c,s,x,y,z,col,al,w); }
function rr(c,x,y,w,h,r){ c.beginPath(); if(c.roundRect) c.roundRect(x,y,w,h,r); else c.rect(x,y,w,h); }
function pane(c,x,y,w,h,col,r){ c.fillStyle=col||'rgba(6,10,26,.72)'; rr(c,x,y,w,h,r===undefined?8:r); c.fill(); }
function wrapT(c,s,x,y,maxW,lh,sz,col,w,maxL){ const NG='、。）」・'; let line='', n=0; c.font=(w||600)+' '+sz+'px '+FONT;
  for(let i=0;i<s.length;i++){ const ch=s[i]; c.font=(w||600)+' '+sz+'px '+FONT;
    if(line&&c.measureText(line+ch).width>maxW&&NG.indexOf(ch)<0){ txt(c,line,x,y+n*lh,sz,col,'left',w||600); n++; line=ch; if(maxL&&n>=maxL) return n; } else line+=ch; }
  if(line){ txt(c,line,x,y+n*lh,sz,col,'left',w||600); n++; } return n; }
function prn(i,k){ const v=Math.sin(i*12.9898+k*78.233)*43758.5453; return v-Math.floor(v); }
function mkSprite(r,gc,b){ const c=document.createElement('canvas'); c.width=c.height=64; const x=c.getContext('2d'); const gg=x.createRadialGradient(32,32,1,32,32,32); gg.addColorStop(0,'rgba('+r+','+gc+','+b+',.95)'); gg.addColorStop(.5,'rgba('+r+','+gc+','+b+',.45)'); gg.addColorStop(1,'rgba('+r+','+gc+','+b+',0)'); x.fillStyle=gg; x.fillRect(0,0,64,64); return c; }
const SPW=mkSprite(255,255,255), SPB=mkSprite(120,170,255), SPP=mkSprite(255,120,170), SPV=mkSprite(170,130,255), SPO=mkSprite(255,150,80), SPY=mkSprite(255,235,160), SPT=mkSprite(90,230,200);
function rgb(c){ return 'rgb('+c[0]+','+c[1]+','+c[2]+')'; }
function rgba(c,a){ return 'rgba('+c[0]+','+c[1]+','+c[2]+','+clamp(a,0,1).toFixed(3)+')'; }
function mixc(a,b,t){ t=clamp(t,0,1); return [0,1,2].map(function(k){ return Math.round(a[k]+(b[k]-a[k])*t); }); }

// ---------- 色・スペクトル型・数字の書き方 ----------
// 表面温度→色（ちがいがわかるように強調した色）
const TC=[[2300,[255,84,48]],[3000,[255,104,56]],[3700,[255,138,66]],[4500,[255,176,84]],[5300,[255,212,104]],[5800,[255,234,140]],[6600,[255,246,200]],[7500,[255,255,255]],[10000,[212,226,255]],[20000,[166,194,255]],[35000,[138,170,255]],[200000,[150,176,255]]];
function tcol(T){ if(T<=TC[0][0]) return TC[0][1]; for(let i=1;i<TC.length;i++){ if(T<=TC[i][0]){ const a=TC[i-1], b=TC[i]; return mixc(a[1],b[1],(lg(T)-lg(a[0]))/(lg(b[0])-lg(a[0]))); } } return TC[TC.length-1][1]; }
const SPEC=[['O',30000,'青'],['B',10000,'青白'],['A',7500,'白'],['F',6000,'うすい黄'],['G',5300,'黄'],['K',3900,'だいだい'],['M',0,'赤']];
function specOf(T){ for(let i=0;i<SPEC.length;i++){ if(T>=SPEC[i][1]) return SPEC[i]; } return SPEC[6]; }
function sig2(v){ if(!(v>0)) return 0; const e=Math.floor(lg(v)), f=Math.pow(10,e-1); return Math.round(v/f)*f; }
function nstr(v){ v=sig2(v); if(v>=100) return num(v); if(v>=10) return String(Math.round(v)); return String(Number(v.toPrecision(2))); }
function fmtY(y){ if(y<1e4) return '約'+nstr(y)+'年'; if(y<1e8) return '約'+nstr(y/1e4)+'万年'; if(y<1e12) return '約'+nstr(y/1e8)+'億年'; return '約'+nstr(y/1e12)+'兆年'; }
function fmtX(v){ if(v>=1e8) return nstr(v/1e8)+'億'; if(v>=1e4) return nstr(v/1e4)+'万'; return nstr(v); }
function fmtT(T){ return num(T>=10000?sig2(T):Math.round(T/100)*100)+' K'; }
function rOf(lt,ll){ return p10(0.5*ll-2*(lt-LTS)); }      // 半径（太陽＝1）＝√光度 ÷（温度/5772）²
function rpx(R){ return Math.min(142,20*Math.pow(R,0.27)); }   // 絵の大きさ（半径の0.27乗で縮める）

// ---------- 主系列星の表（質量・表面温度・光度）と寿命のめやす ----------
const MSD=@@MSD@@;
const MSL=MSD.map(function(r){ return [lg(r[0]),lg(r[1]),r[2]]; });
function msOf(M){ const x=lg(M); if(x<=MSL[0][0]) return {lt:MSL[0][1],ll:MSL[0][2]};
  for(let i=1;i<MSL.length;i++){ if(x<=MSL[i][0]){ const a=MSL[i-1], b=MSL[i], f=(x-a[0])/(b[0]-a[0]); return {lt:a[1]+(b[1]-a[1])*f, ll:a[2]+(b[2]-a[2])*f}; } }
  const z=MSL[MSL.length-1]; return {lt:z[1],ll:z[2]}; }
function msLL(lt){ if(lt<=MSL[0][1]) return MSL[0][2]; for(let i=1;i<MSL.length;i++){ if(lt<=MSL[i][1]){ const a=MSL[i-1], b=MSL[i]; return a[2]+(b[2]-a[2])*(lt-a[1])/(b[1]-a[1]); } } return MSL[MSL.length-1][2]; }
function tMS(M){ return 1e10*M/p10(msOf(M).ll); }       // 100億年×質量÷光度（近似）
const MASSES=@@MASSES@@;
const UNIV=1.38e10;

// ---------- HR図の座標 ----------
const HX0=60, HX1=GW-52, HY0=44, HY1=GH-44, HLT0=4.74, HLT1=3.36, HLL0=-4.7, HLL1=6.5;
function HX(lt){ return HX0+(HLT0-lt)/(HLT0-HLT1)*(HX1-HX0); }
function HY(ll){ return HY1-(ll-HLL0)/(HLL1-HLL0)*(HY1-HY0); }

// ---------- 進化のモデル（節目の点をなめらかにつないだ模式） ----------
function cr(p0,p1,p2,p3,t){ const t2=t*t, t3=t2*t; return 0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t2+(-p0+3*p1-3*p2+p3)*t3); }
function along(P,F,u){ u=clamp(u,0,1); let i=0; while(i<F.length-2&&u>F[i+1]) i++;
  const t=clamp((u-F[i])/Math.max(1e-9,F[i+1]-F[i]),0,1), a=P[Math.max(0,i-1)], b=P[i], c=P[i+1], d=P[Math.min(P.length-1,i+2)];
  return [cr(a[0],b[0],c[0],d[0],t), cr(a[1],b[1],c[1],d[1],t)]; }
function wdl(lt,Rw){ return 2*lg(Rw)+4*(lt-LTS); }      // 半径がRwの星の光度（白色矮星が冷えていく線）
const MC={};
function model(M){ if(MC[M]) return MC[M];
  const ms=msOf(M), tms=tMS(M), cl=M<0.46?'A':M<8?'B':'C', rem=cl==='C'?(M>=30?'bh':'ns'):'wd', hot=clamp(lg(M/1.5),0,1);
  const z=[ms.lt-0.013, ms.ll-0.152], ta=[ms.lt-0.013-0.06*hot, ms.ll+0.183];
  const mid=function(u){ return [ms.lt-0.013+0.013*Math.sin(Math.PI*Math.min(u/0.92,1))-0.06*u*hot, ms.ll-0.152+0.335*u]; };
  const exc=clamp(1.4-lg(M),0.05,1.6), s0=clamp(z[0]+0.03,3.47,3.60); let PP, PF;
  if(z[0]<3.66){ PP=[[s0,z[1]+exc],[(s0+z[0])/2,z[1]+exc*0.32],z]; PF=[0,0.55,1]; }
  else { const be=-0.12*clamp((z[0]-3.68)/0.06,0,1)*clamp(1-lg(M),0,1); PP=[[s0,z[1]+exc],[3.67,z[1]+be],z]; PF=[0,0.5,1]; }
  const st=[];
  st.push({k:'cloud',name:'星間雲',scr:6,yrs:3e5,ytxt:'数十万年'});
  st.push({k:'proto',name:'原始星',scr:6,yrs:0.005*tms,P:PP,F:PF});
  st.push({k:'ms',name:'主系列星',scr:9,yrs:tms,fn:mid});
  if(cl==='A'){ const Rw=0.02;
    st.push({k:'wd',name:'白色矮星',scr:9,yrs:1e10,ytxt:'とても長い時間',P:[ta,[ta[0]+0.1,ta[1]+0.45],[3.93,wdl(3.93,Rw)+0.25],[3.8,wdl(3.8,Rw)],[3.66,wdl(3.66,Rw)]],F:[0,0.25,0.5,0.75,1]}); }
  else if(cl==='B'){ const s=clamp((M-1.8)/0.7,0,1), L2=3.35+(ta[1]+0.6-3.35)*s, L3=1.7+(ta[1]+0.45-1.7)*s, L4=3.55+0.75*lg(M), Rw=0.012;
    const W1=[Math.min(3.70,ta[0]-0.02),ta[1]+0.25], W2=[3.52+0.06*s,L2], W3=[3.68,L3], W3b=[3.665,L3+0.1], W4=[3.49,L4], W6=[4.95,wdl(4.95,Rw)+0.5];
    st.push({k:'giant',name:'赤色巨星',scr:10,yrs:0.1*tms,P:[ta,W1,W2,W3,W3b,W4],F:[0,0.14,0.45,0.56,0.78,1]});
    st.push({k:'pn',name:'惑星状星雲',scr:7,yrs:3e4,ytxt:'数万年',P:[W4,[4.2,L4-0.03],[5.05,L4-0.2],W6],F:[0,0.3,0.62,1],r0:rOf(W4[0],W4[1])});
    st.push({k:'wd',name:'白色矮星',scr:7,yrs:1e10,ytxt:'数十億年〜',P:[W6,[4.75,wdl(4.75,Rw)],[4.4,wdl(4.4,Rw)],[4.05,wdl(4.05,Rw)],[3.74,wdl(3.74,Rw)]],F:[0,0.12,0.4,0.72,1]}); }
  else { const lsg=3.56+0.22*clamp((M-22)/18,0,1), W1=[lsg,ta[1]+0.25], W2=[lsg-0.012,ta[1]+0.33];
    st.push({k:'sg',name:M>=30?'超巨星':'赤色超巨星',scr:9,yrs:0.1*tms,P:[ta,[(ta[0]+lsg)/2,ta[1]+0.14],W1,W2],F:[0,0.13,0.26,1]});
    st.push({k:'sn',name:'超新星爆発',scr:8,yrs:0,ytxt:'爆発は数秒',from:W2});
    st.push({k:'rem',name:rem==='bh'?'ブラックホール':'中性子星',scr:7,yrs:0,ytxt:'その後ずっと'}); }
  const md={M:M,cl:cl,rem:rem,tms:tms,ms:ms,st:st}; MC[M]=md; return md; }
function stateAt(md,i,u){ const s=md.st[i], S={i:i,u:u,k:s.k,name:s.name,T:0,L:0,R:0,lt:null,ll:null,off:null,hr:false};
  let q=null; if(s.fn) q=s.fn(u); else if(s.P) q=along(s.P,s.F,u);
  if(q){ S.lt=q[0]; S.ll=q[1]; S.T=p10(q[0]); S.L=p10(q[1]); S.R=rOf(q[0],q[1]); S.hr=true; if(q[0]>HLT0) S.off='left'; }
  if(s.k==='sn'){ S.lt=s.from[0]; S.ll=s.from[1]; S.T0=p10(s.from[0]); S.R0=rOf(s.from[0],s.from[1]); S.off='top'; S.hr=true; }
  if(s.k==='pn') S.r0=s.r0;
  if(s.k==='wd'&&md.cl==='A'&&u<0.5) S.name='縮んでいく星';
  return S; }
function ageAt(md,i,u){ if(i<1) return null; let a=0; for(let j=1;j<i;j++) a+=md.st[j].yrs; return a+u*md.st[i].yrs; }
function fateOf(md){ return md.cl==='A'?'ヘリウムの白色矮星':md.cl==='B'?'惑星状星雲→白色矮星':'超新星爆発→'+(md.rem==='bh'?'ブラックホール':'中性子星'); }
function capOf(md,S){ const M=md.M, u=S.u;
  switch(S.k){
  case 'cloud': return 'うすいガスとちり（おもに水素）の雲が、自分の重力で集まっていきます。縮むほど、中心の温度が上がります。';
  case 'proto': return 'まだ核融合は起きていません。重力で縮むときに出るエネルギーで光っています。中心が約1000万Kになると、水素の核融合が始まります。';
  case 'ms': return (md.cl==='A'?'暗く赤い主系列星（赤色矮星）です。':'')+'中心部で水素がヘリウムに変わる核融合が続き、ガスの圧力と重力がつり合って安定しています。'+(M===1?'いまの太陽は誕生から約46億年（黄色の▲）。':md.tms>UNIV?'寿命は、宇宙の年齢（約138億年）より長くなります。':'一生の大部分をこの姿ですごします。');
  case 'giant': return u<0.45?'中心の水素を使いきると、ヘリウムの中心核が縮み、そのまわりで水素の核融合が進みます。外層は大きくふくらみ、表面温度が下がって赤く見えます。':u<0.78?'中心が約1億Kになると、ヘリウムが炭素や酸素に変わる核融合が始まります。星は少し縮んで、しばらく安定します。':'中心に炭素と酸素がたまると、星はふたたび大きくふくらみます。外層のガスが、宇宙へ流れ出していきます。';
  case 'sg': return u<0.26?'中心の水素を使いきると、外層が大きくふくらんで表面温度が下がり、'+(M>=30?'超巨星':'赤色超巨星')+'になります。中心では、ヘリウムの核融合が始まります。':u<0.7?'中心では、ヘリウムから炭素・酸素、さらに重い元素へと、核融合が次々に進みます。あとの段階ほど、短い時間で終わります。':M>=10?'中心に鉄がたまります。鉄は核融合をしてもエネルギーを取り出せないので、中心核は自分の重さを支えられなくなっていきます。':'太陽の8〜10倍ほどの星では、酸素・ネオン・マグネシウムの中心核ができたところで、自分の重さを支えられなくなると考えられています。';
  case 'pn': return '外層のガスがはなれて広がり、高温の中心核からの光に照らされてかがやきます（惑星状星雲）。ガスは、次の世代の星の材料になります。';
  case 'wd': return md.cl==='A'?(u<0.5?'ヘリウムの核融合は起こらず、水素を使いきると少しずつ縮んでいきます（計算による予想。宇宙の年齢より長くかかるので、こうなった星はまだありません）。':'ヘリウムでできた白色矮星になり、余熱で光りながら冷えていくと考えられています。'):'核融合は止まり、余熱で光りながら、冷えて暗くなっていきます。地球くらいの大きさに、太陽の半分以上の質量がつまった天体です。';
  case 'sn': return '支えを失った中心核が一気につぶれ、外層が吹き飛びます。太陽の数億倍以上の明るさでかがやき、星の中でできた元素を宇宙にまき散らします。';
  default: return md.rem==='bh'?'重力がとても強く、光も出られない天体です。それ自体は見えませんが、まわりのガスが落ちこむときに出るX線などで見つかります。':'半径10 kmほどに、太陽より大きい質量がつまった天体です。速く自転し、灯台のように規則正しく電波などがとどくものは、パルサーとよばれます。'; } }
function readout(md,S){
  if(S.k==='cloud') return {t:'約10 K（約−263℃）',l:'まだ光っていない',r:'星よりずっと大きい'};
  if(S.k==='sn') return {t:'爆発中',l:'太陽の数億倍以上',r:'飛び散って広がる'};
  if(S.k==='rem') return md.rem==='bh'?{t:'光が出てこない',l:'光らない',r:'表面がない'}:{t:'とても高温',l:'見える光はわずか',r:'約10 km'};
  const sp=specOf(S.T); return {t:'約'+fmtT(S.T)+'（'+((S.k==='wd'||S.k==='pn')?'':sp[0]+'型・')+sp[2]+'）',l:'太陽の'+fmtX(S.L)+'倍',r:'太陽の'+fmtX(S.R)+'倍'}; }

// ---------- 星の中のようす（断面の層） ----------
const CH=[96,165,250], CHE=[253,224,71], CCO=[251,146,60], CONE=[244,114,182], CSI=[167,139,250], CFE=[148,163,184], CN=[226,232,240], CHB=[176,208,255];
function LY(n,t,c,w,b){ return {n:n,t:t,c:c,w:w,b:!!b}; }
function layersOf(md,S){ const M=md.M, u=S.u, shH=LY('殻','水素→ヘリウム',CHB,0.07,1);
  switch(S.k){
  case 'cloud': return {pic:'cloud',L:[LY('雲','水素・ヘリウムのガスとちり',CH,1)],note:'温度は約10 K（約−263℃）。おもに水素の分子でできた、冷たくて暗い雲です。'};
  case 'proto': return {L:[LY('全体','水素とヘリウム（核融合はまだ）',mixc(CH,[255,170,110],0.2+0.35*u),1)],note:'縮むにつれて、中心の温度が上がっていきます。約1000万Kで、水素の核融合が始まります。'};
  case 'ms': return {L:[LY('中心部','水素→ヘリウム',mixc(CHB,CHE,0.15+0.6*u),0.3,1),LY('外側','水素とヘリウム',CH,0.7)],note:'中心は1000万K以上（太陽は約1600万K）。水素の原子核4個から、ヘリウムの原子核1個ができます。'};
  case 'giant':
    if(u<0.45) return {L:[LY('中心核','ヘリウム（縮んで熱くなる）',CHE,0.18),shH,LY('外層','水素（大きくふくらむ）',CH,0.75)],note:'核融合の場所が、中心から、中心核をつつむ殻へうつります。'};
    if(u<0.78) return {L:[LY('中心','ヘリウム→炭素・酸素',mixc(CHE,CCO,(u-0.45)/0.33*0.6),0.17,1),shH,LY('外層','水素',CH,0.76)],note:'中心は約1億K。ヘリウムの原子核3個から炭素ができ、さらに酸素もできます。'};
    return {L:[LY('中心核','炭素・酸素',CCO,0.14),LY('殻','ヘリウム→炭素・酸素',CHE,0.06,1),shH,LY('外層','水素（宇宙へ流れ出す）',CH,0.73)],note:'太陽の約8倍より軽い星では、中心の温度が足りず、炭素より先の核融合は進みません。'};
  case 'sg':
    if(u<0.26) return {L:[LY('中心核','ヘリウム',CHE,0.2),shH,LY('外層','水素（大きくふくらむ）',CH,0.73)],note:'重い星は中心の温度が高く、核融合が速く進みます。'};
    if(u<0.5) return {L:[LY('中心','ヘリウム→炭素・酸素',mixc(CHE,CCO,0.4),0.2,1),shH,LY('外層','水素',CH,0.73)],note:'中心は約1億K以上。ヘリウムから炭素・酸素ができます。'};
    if(u<0.7) return {L:[LY('中心','炭素→ネオン・マグネシウム',mixc(CCO,CONE,0.6),0.15,1),LY('殻','ヘリウム→炭素・酸素',CHE,0.08,1),shH,LY('外層','水素',CH,0.7)],note:'中心の温度がさらに上がり、炭素より重い元素の核融合が始まります。'};
    if(M<10) return {L:[LY('中心核','酸素・ネオン・マグネシウム',CONE,0.15),LY('層','炭素・酸素',CCO,0.08),LY('層','ヘリウム',CHE,0.09),LY('外層','水素',CH,0.68)],head:'中心核の核融合は、ここまで',note:'太陽の8〜10倍ほどの星は、鉄の中心核まで進まずに、この中心核がつぶれて爆発すると考えられています。'};
    if(u<0.85) return {L:[LY('中心','酸素など→ケイ素・硫黄',CSI,0.13,1),LY('層','酸素・ネオン・マグネシウム',CONE,0.07),LY('層','炭素・酸素',CCO,0.08),LY('層','ヘリウム',CHE,0.09),LY('外層','水素',CH,0.63)],note:'内側ほど重い元素がたまっていきます。'};
    return {L:[LY('中心核','鉄',CFE,0.11),LY('層','ケイ素・硫黄',CSI,0.07),LY('層','酸素・ネオン・マグネシウム',CONE,0.08),LY('層','炭素・酸素',CCO,0.08),LY('層','ヘリウム',CHE,0.09),LY('外層','水素',CH,0.57)],head:'鉄の中心核は、もう核融合しない',note:'重い元素ほど内側にある、たまねぎのような層です。鉄は核融合の燃料になりません。'};
  case 'pn': return {shell:u,small:0.3,L:[LY('中心核','炭素・酸素（白色矮星になる）',CCO,0.24)],note:'はなれた外層は、水素・ヘリウムと、星の中でできた炭素などをふくんでいます。'};
  case 'wd': if(md.cl==='A') return u<0.5?{L:[LY('全体','ヘリウム（核融合は止まった）',mixc(CH,CHE,0.5+u),1)],small:0.8-0.6*u,note:'太陽の半分より軽い星は、中心が約1億Kにならないので、ヘリウムの核融合が始まりません。'}
      :{L:[LY('全体','ヘリウム（核融合なし）',CHE,1)],small:0.4,note:'ヘリウムでできた、小さくて密度の高い天体になると考えられています。'};
    return {L:[LY('全体','炭素・酸素（核融合なし）',CCO,1)],small:0.4,note:'大きさは地球くらい。密度がとても高く、1 cm³あたり1トンほどにもなります。'};
  case 'sn': return {pic:'sn',head:'中心核がつぶれ、外層が吹き飛ぶ',L:[LY('中心核',md.rem==='bh'?'つぶれてブラックホールに':'つぶれて中性子星に',CN,0.22),LY('外層','吹き飛んで、元素を宇宙へ',CCO,0.78)],note:'金やウランなど鉄より重い元素は、超新星爆発や、中性子星どうしの合体でできると考えられています。'};
  default: return md.rem==='bh'?{L:[LY('ブラックホール','光も出られない',[14,14,22],1)],small:0.3,note:'中心核が、中性子星として支えられないほど重いと、つぶれつづけてブラックホールになります。'}
    :{L:[LY('中性子星','中性子がぎっしりつまっている',CN,1)],small:0.3,note:'半径は約10 km、質量は太陽の1.4倍ほど。1 cm³あたり数億トンにもなります。'}; } }

// ---------- 状態 ----------
let mode='life', tt=0, last=0, playing=true, SPEED=1, MASS=1, prog=0, SEL=0, PROBE=null, LINES=true, TRIO=0, tau=0, CW=null, scrub=false, statT=-9;
const STARS=@@STARS@@;
const TRIOS=[[0.3,1,20],[0.1,1,40],[0.5,2,8],[1,10,30]];
const LCOL=['#fb7185','#fde047','#7dd3fc'], LNAME=['軽い星','中くらいの星','重い星'], NUMS='①②③④⑤⑥';
const SCX=197, SCY=157, SVW=394, SVH=314;

// ---------- 星の絵 ----------
function bgSky(){ const gg=ctx.createLinearGradient(0,0,0,H); gg.addColorStop(0,'#04060f'); gg.addColorStop(1,'#0a1030'); ctx.fillStyle=gg; ctx.fillRect(0,0,W,H);
  for(let i=0;i<120;i++){ const x=prn(i,31)*W, y=prn(i,32)*SVH, s=0.6+1.1*prn(i,33); ctx.globalAlpha=0.2+0.6*Math.abs(Math.sin(tt*(0.4+prn(i,34))+i)); ctx.fillStyle=prn(i,35)<0.2?'#ffd9b0':prn(i,35)<0.4?'#bcd4ff':'#fff'; ctx.fillRect(x,y,s,s); } ctx.globalAlpha=1; }
function drawStar(r,T,pul,dim){ const c=tcol(T), R=Math.max(1.2,r*(1+(pul||0))), d=dim===undefined?1:dim, gr2=R*2.2+Math.min(16,R*1.6);
  ctx.save(); ctx.globalCompositeOperation='lighter'; let gg=ctx.createRadialGradient(0,0,R*0.7,0,0,gr2); gg.addColorStop(0,rgba(c,0.55*d)); gg.addColorStop(0.4,rgba(c,0.17*d)); gg.addColorStop(1,rgba(c,0)); ctx.fillStyle=gg; ctx.beginPath(); ctx.arc(0,0,gr2,0,TAU); ctx.fill(); ctx.restore();
  ctx.save(); ctx.globalAlpha=0.35+0.65*d; gg=ctx.createRadialGradient(-R*0.28,-R*0.3,R*0.05,0,0,R); gg.addColorStop(0,rgb(mixc(c,[255,255,255],0.75))); gg.addColorStop(0.55,rgb(c)); gg.addColorStop(1,rgb(mixc(c,[60,14,0],0.42))); ctx.fillStyle=gg; ctx.beginPath(); ctx.arc(0,0,R,0,TAU); ctx.fill(); ctx.restore();
  if(R>9){ ctx.save(); ctx.beginPath(); ctx.arc(0,0,R,0,TAU); ctx.clip(); ctx.globalCompositeOperation='lighter'; const n=Math.round(clamp(R*0.45,8,30));
    for(let i=0;i<n;i++){ const a=prn(i,1)*TAU+tt*(0.05+0.1*prn(i,2))*(prn(i,3)>0.5?1:-1), q=Math.sqrt(prn(i,4))*R*0.9, s=R*(0.16+0.22*prn(i,5))*(0.85+0.15*Math.sin(tt*1.3+i)); ctx.globalAlpha=0.07+0.11*Math.pow(Math.sin(tt*0.9+i*2.1),2); ctx.drawImage(SPW,Math.cos(a)*q-s,Math.sin(a)*q-s,s*2,s*2); }
    ctx.restore(); ctx.globalAlpha=1; } }
function drawCloud(u){ const e=u*u*(3-2*u); ctx.save(); ctx.globalCompositeOperation='lighter';
  for(let i=0;i<230;i++){ const r0=28+150*Math.sqrt(prn(i,1)), k=prn(i,3), r=r0*(1-0.88*e*(0.6+0.4*k))+3, a=prn(i,2)*TAU+tt*(0.05+0.45*e)*(26/(r+14))+e*2.4*(1-r0/190), s=(10+26*prn(i,4))*(1-0.55*e)+3;
    ctx.globalAlpha=(0.05+0.09*prn(i,5))*(0.75+0.25*Math.sin(tt*0.7+i)); ctx.drawImage(prn(i,6)<0.4?SPB:prn(i,6)<0.75?SPP:SPV,Math.cos(a)*r-s,Math.sin(a)*r*(1-0.5*e)-s,s*2,s*2); }
  const cg=5+24*e; ctx.globalAlpha=0.2+0.8*e; ctx.drawImage(SPO,-cg*1.9,-cg*1.9,cg*3.8,cg*3.8); ctx.globalAlpha=e; ctx.drawImage(SPY,-cg*0.7,-cg*0.7,cg*1.4,cg*1.4); ctx.restore(); ctx.globalAlpha=1; }
function drawDisk(front,u){ ctx.save(); ctx.globalCompositeOperation='lighter';
  for(let i=0;i<120;i++){ const r=44+84*prn(i,7), a=prn(i,8)*TAU+tt*(26/r)*1.5, s=Math.sin(a); if((s>0)!==front) continue; const sz=6+13*prn(i,9); ctx.globalAlpha=(0.10+0.13*prn(i,10))*(1-0.92*u); ctx.drawImage(prn(i,11)<0.5?SPO:SPP,Math.cos(a)*r-sz,s*r*0.27-sz,sz*2,sz*2); }
  ctx.restore(); ctx.globalAlpha=1; }
function drawJets(u){ const al=(1-u)*0.9; if(al<=0.02) return; ctx.save(); ctx.globalCompositeOperation='lighter';
  [-1,1].forEach(function(sg){ const gg=ctx.createLinearGradient(0,0,0,sg*150); gg.addColorStop(0,'rgba(160,200,255,'+(0.5*al).toFixed(3)+')'); gg.addColorStop(1,'rgba(160,200,255,0)'); ctx.fillStyle=gg; ctx.globalAlpha=1; ctx.beginPath(); ctx.moveTo(-3,sg*8); ctx.lineTo(-11,sg*150); ctx.lineTo(11,sg*150); ctx.lineTo(3,sg*8); ctx.closePath(); ctx.fill();
    for(let k=0;k<4;k++){ const q=(tt*0.45+k/4)%1, y=sg*(14+q*130), s=5+8*q; ctx.globalAlpha=al*(1-q)*0.8; ctx.drawImage(SPB,-s,y-s,s*2,s*2); } });
  ctx.restore(); ctx.globalAlpha=1; }
function drawWind(R,strength){ ctx.save(); ctx.globalCompositeOperation='lighter'; const n=Math.round(36*strength);
  for(let i=0;i<n;i++){ const q=(tt*(0.10+0.08*prn(i,12))+prn(i,13))%1, a=prn(i,14)*TAU+q*0.4, r=R*(1.0+q*0.8)+q*36, s=5+10*q; ctx.globalAlpha=0.15*(1-q)*Math.min(1.4,strength); ctx.drawImage(SPO,Math.cos(a)*r-s,Math.sin(a)*r-s,s*2,s*2); }
  ctx.restore(); ctx.globalAlpha=1; }
function drawPN(u,r0,fade){ const al=fade===undefined?1:fade; if(al<=0.01) return; ctx.save(); ctx.globalCompositeOperation='lighter';
  [[1.0,'255,120,140',0.86],[0.72,'120,230,190',0.92],[0.48,'130,190,255',0.98]].forEach(function(q){ const R=(r0*0.85+125*u)*q[0], w=9+13*u, a=(0.5-0.22*Math.min(1,u))*al;
    ctx.save(); ctx.rotate(0.5); ctx.scale(1,q[2]); const gg=ctx.createRadialGradient(0,0,Math.max(1,R-w),0,0,R+w); gg.addColorStop(0,'rgba('+q[1]+',0)'); gg.addColorStop(0.5,'rgba('+q[1]+','+a.toFixed(3)+')'); gg.addColorStop(1,'rgba('+q[1]+',0)'); ctx.fillStyle=gg; ctx.beginPath(); ctx.arc(0,0,R+w,0,TAU); ctx.fill(); ctx.restore(); });
  for(let i=0;i<70;i++){ const a=prn(i,15)*TAU+tt*0.02, r=(r0*0.6+125*u)*(0.3+0.7*prn(i,16)), s=6+11*prn(i,17); ctx.globalAlpha=0.09*al*(0.6+0.4*Math.sin(tt+i)); ctx.drawImage(prn(i,18)<0.5?SPT:SPP,Math.cos(a)*r-s,Math.sin(a)*r*0.9-s,s*2,s*2); }
  ctx.restore(); ctx.globalAlpha=1; }
function drawSN(u,R0,T0){
  if(u<0.1){ const k=u/0.1; drawStar(R0*(1-0.3*k*k),T0,0.012*Math.sin(tt*40),1); ctx.save(); ctx.globalCompositeOperation='lighter'; const s=10+34*k; ctx.globalAlpha=k; ctx.drawImage(SPW,-s,-s,2*s,2*s); ctx.restore(); ctx.globalAlpha=1; return; }
  const v=(u-0.1)/0.9, e=1-Math.pow(1-v,2.2); ctx.save(); ctx.globalCompositeOperation='lighter';
  const fr=R0*0.6+e*170, fa=Math.max(0,1-v*1.25); let gg=ctx.createRadialGradient(0,0,0,0,0,fr); gg.addColorStop(0,'rgba(255,255,255,'+fa.toFixed(3)+')'); gg.addColorStop(0.35,'rgba(255,230,160,'+(fa*0.8).toFixed(3)+')'); gg.addColorStop(0.75,'rgba(255,120,60,'+(fa*0.45).toFixed(3)+')'); gg.addColorStop(1,'rgba(255,60,40,0)'); ctx.fillStyle=gg; ctx.beginPath(); ctx.arc(0,0,fr,0,TAU); ctx.fill();
  const sr=20+e*215; ctx.strokeStyle='rgba(190,220,255,'+(0.9*(1-v)).toFixed(3)+')'; ctx.lineWidth=2+5*(1-v); ctx.beginPath(); ctx.arc(0,0,sr,0,TAU); ctx.stroke();
  for(let i=0;i<260;i++){ const a=prn(i,20)*TAU, sp=0.25+0.75*prn(i,21), r=e*sp*215+R0*0.3*(1-e), x=Math.cos(a)*r, y=Math.sin(a)*r, tl=(10+26*sp)*(1-v)+2; ctx.globalAlpha=(0.25+0.6*prn(i,22))*(1-0.75*v); ctx.strokeStyle=prn(i,23)<0.35?'#ffd9a0':prn(i,23)<0.7?'#ff8a5c':'#9fd0ff'; ctx.lineWidth=1+1.6*prn(i,24); ctx.beginPath(); ctx.moveTo(x,y); ctx.lineTo(x-Math.cos(a)*tl,y-Math.sin(a)*tl); ctx.stroke(); }
  if(v>0.4){ const al=(v-0.4)/0.6; for(let i=0;i<64;i++){ const a=prn(i,25)*TAU, r=e*(110+90*prn(i,26)), s=8+17*prn(i,27); ctx.globalAlpha=0.15*al; ctx.drawImage(prn(i,28)<0.5?SPP:SPT,Math.cos(a)*r-s,Math.sin(a)*r-s,2*s,2*s); } }
  ctx.restore(); ctx.globalAlpha=1; }
function drawRemNeb(al){ ctx.save(); ctx.globalCompositeOperation='lighter'; for(let i=0;i<64;i++){ const a=prn(i,25)*TAU+tt*0.01, r=120+95*prn(i,26), s=9+18*prn(i,27); ctx.globalAlpha=0.2*al*(0.7+0.3*Math.sin(tt*0.6+i)); ctx.drawImage(prn(i,28)<0.5?SPP:SPT,Math.cos(a)*r-s,Math.sin(a)*r-s,2*s,2*s); } ctx.restore(); ctx.globalAlpha=1; }
function drawNS(){ const ph=tt*5.2, th=0.95; ctx.save(); ctx.globalCompositeOperation='lighter';
  [-1,1].forEach(function(sg){ const dx=sg*Math.sin(th)*Math.cos(ph), dy=sg*Math.cos(th), dz=sg*Math.sin(th)*Math.sin(ph), L=126, ex=dx*L, ey=-dy*L*0.9, nx=-ey, ny=ex, nl=Math.hypot(nx,ny)||1, wv=9+5*Math.max(0,dz);
    const gg=ctx.createLinearGradient(0,0,ex,ey), a=0.28+0.5*Math.max(0,dz); gg.addColorStop(0,'rgba(170,215,255,'+a.toFixed(3)+')'); gg.addColorStop(1,'rgba(170,215,255,0)'); ctx.fillStyle=gg; ctx.beginPath(); ctx.moveTo(0,0); ctx.lineTo(ex+nx/nl*wv,ey+ny/nl*wv); ctx.lineTo(ex-nx/nl*wv,ey-ny/nl*wv); ctx.closePath(); ctx.fill(); });
  const fl=Math.pow(Math.max(0,Math.sin(ph)),10), s=10+16*fl; ctx.globalAlpha=0.9; ctx.drawImage(SPB,-s,-s,2*s,2*s); ctx.globalAlpha=1; ctx.drawImage(SPW,-6,-6,12,12); ctx.restore(); ctx.fillStyle='#fff'; ctx.beginPath(); ctx.arc(0,0,3,0,TAU); ctx.fill(); }
function drawBH(){ const half=function(front){ ctx.save(); ctx.globalCompositeOperation='lighter';
    for(let k=0;k<8;k++){ const r=24+k*10.5; ctx.strokeStyle='rgba(255,'+(214-k*16)+','+(140-k*13)+','+(0.5-0.052*k).toFixed(3)+')'; ctx.lineWidth=8; ctx.beginPath(); ctx.ellipse(0,0,r,r*0.3,0,front?0:Math.PI,front?Math.PI:TAU); ctx.stroke(); }
    for(let i=0;i<70;i++){ const q=(tt*(0.08+0.07*prn(i,41))+prn(i,42))%1, r=98*(1-q)+18, a=prn(i,43)*TAU+tt*0.4+q*9, s=3+6*(1-q); if((Math.sin(a)>0)!==front) continue; ctx.globalAlpha=0.3+0.5*q; ctx.drawImage(q>0.6?SPY:SPO,Math.cos(a)*r-s,Math.sin(a)*r*0.3-s,2*s,2*s); }
    ctx.restore(); ctx.globalAlpha=1; };
  ctx.save(); ctx.rotate(-0.3); half(false);
  ctx.save(); ctx.globalCompositeOperation='lighter'; const gg=ctx.createRadialGradient(0,0,15,0,0,30); gg.addColorStop(0,'rgba(255,214,150,.55)'); gg.addColorStop(1,'rgba(255,214,150,0)'); ctx.fillStyle=gg; ctx.beginPath(); ctx.arc(0,0,30,Math.PI,TAU); ctx.fill(); ctx.restore();
  ctx.fillStyle='#000'; ctx.beginPath(); ctx.arc(0,0,16,0,TAU); ctx.fill(); ctx.strokeStyle='rgba(255,224,170,.9)'; ctx.lineWidth=1.8; ctx.beginPath(); ctx.arc(0,0,17.2,0,TAU); ctx.stroke();
  half(true); ctx.restore(); }
function orbitRings(R,mini){ if(R<25) return; const al=clamp((R-25)/40,0,1), sr=rpx(R);
  [[215,'地球の軌道の大きさ'],[1118,'木星の軌道の大きさ']].forEach(function(q){ if(q[0]>300&&R<250) return; const r=rpx(q[0]); ctx.save(); if(r<sr){ ctx.strokeStyle='rgba(6,10,26,'+(0.55*al).toFixed(3)+')'; ctx.lineWidth=3.2; ctx.beginPath(); ctx.arc(0,0,r,0,TAU); ctx.stroke(); } ctx.setLineDash([4,5]); ctx.strokeStyle=r<sr?'rgba(226,238,255,'+(0.9*al).toFixed(3)+')':'rgba(148,197,255,'+(0.6*al).toFixed(3)+')'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.arc(0,0,r,0,TAU); ctx.stroke(); ctx.restore();
    if(!mini){ const s=q[1], w=tw(ctx,s,10.5,700), x=Math.min(r*0.707+4,SVW-SCX-w-8), y=-r*0.707-3; ctx.globalAlpha=al; pane(ctx,x-5,y-11,w+10,15,'rgba(6,10,26,.66)',4); txt(ctx,s,x,y,10.5,'#bfdbfe','left',700); ctx.globalAlpha=1; } }); }
function drawScene(md,S,mini){ const r=S.R?rpx(S.R):0, u=S.u;
  switch(S.k){
  case 'cloud': drawCloud(u); break;
  case 'proto': drawDisk(false,u); drawJets(u); drawStar(r,S.T,0.02*Math.sin(tt*2.2),1); drawDisk(true,u); break;
  case 'ms': drawStar(r,S.T,0.006*Math.sin(tt*2.3),1); break;
  case 'giant': drawWind(r,u>0.78?1.5:0.6); drawStar(r,S.T,0.018*Math.sin(tt*1.4),1); orbitRings(S.R,mini); break;
  case 'sg': drawWind(r,1+u*0.8); drawStar(r,S.T,0.022*Math.sin(tt*1.2),1); orbitRings(S.R,mini); break;
  case 'pn': drawPN(u,rpx(S.r0)); drawStar(Math.max(r,3.2),S.T,0,1); break;
  case 'wd': if(md.cl==='B') drawPN(1+u*0.6,rpx(md.st[4].r0),1-u/0.3); drawStar(Math.max(r,3.2),S.T,0,md.cl==='B'?1-0.55*u:1-0.4*Math.max(0,u-0.5)); break;
  case 'sn': drawSN(u,rpx(S.R0),S.T0); break;
  default: drawRemNeb(0.9-0.4*u); if(md.rem==='bh') drawBH(); else drawNS(); } }

// ---------- ① 一生を進める ----------
function lifeNow(){ const md=model(MASS), N=md.st.length, i=Math.min(N-1,Math.floor(prog)), u=prog>=N?1:prog-i; return {md:md,N:N,i:i,u:u,S:stateAt(md,i,u),done:prog>=N}; }
function drawInset(md,S){ const x0=400, y0=8, w=232, h=302, cx=x0+w/2, cy=y0+82, RR=52, Q=layersOf(md,S);
  pane(ctx,x0,y0,w,h,'rgba(10,16,40,.86)'); ctx.strokeStyle='rgba(148,163,184,.35)'; ctx.lineWidth=1; rr(ctx,x0+0.5,y0+0.5,w-1,h-1,8); ctx.stroke();
  txt(ctx,'星の中のようす（断面の模式図）',x0+10,y0+19,12,'#e2e8f0','left',800);
  ctx.save(); ctx.translate(cx,cy);
  if(Q.pic==='cloud'){ ctx.globalCompositeOperation='lighter'; for(let i=0;i<46;i++){ const a=prn(i,51)*TAU+tt*0.05, r=RR*Math.sqrt(prn(i,52))*(1-0.5*S.u), s=9+12*prn(i,53); ctx.globalAlpha=0.16; ctx.drawImage(prn(i,54)<0.5?SPB:SPV,Math.cos(a)*r-s,Math.sin(a)*r-s,2*s,2*s); } ctx.globalAlpha=1; ctx.globalCompositeOperation='source-over';
    for(let k=0;k<6;k++){ const a=k*TAU/6+0.4, q=(tt*0.5+k*0.17)%1, r1=RR*(1.02-0.25*q), r2=r1-13; ctx.strokeStyle='rgba(226,232,240,'+(0.9*(1-q)).toFixed(2)+')'; ctx.fillStyle=ctx.strokeStyle; ctx.lineWidth=1.8; ctx.beginPath(); ctx.moveTo(Math.cos(a)*r1,Math.sin(a)*r1); ctx.lineTo(Math.cos(a)*r2,Math.sin(a)*r2); ctx.stroke(); ctx.beginPath(); ctx.arc(Math.cos(a)*r2,Math.sin(a)*r2,2.6,0,TAU); ctx.fill(); } }
  else { const sc=Q.small||1; let tot=0; Q.L.forEach(function(l){ tot+=l.w; }); const rad=[]; let acc=0; Q.L.forEach(function(l){ acc+=l.w; rad.push(RR*sc*acc/tot); });
    if(Q.shell!==undefined){ const rs=RR*(0.55+0.45*Q.shell); ctx.save(); ctx.setLineDash([5,4]); ctx.strokeStyle=rgba(CH,0.9); ctx.lineWidth=5; ctx.globalAlpha=1-0.5*Q.shell; ctx.beginPath(); ctx.arc(0,0,rs,0,TAU); ctx.stroke(); ctx.restore(); }
    for(let j=Q.L.length-1;j>=0;j--){ const l=Q.L[j], r=rad[j], gg=ctx.createRadialGradient(-r*0.25,-r*0.25,r*0.05,0,0,r); gg.addColorStop(0,rgb(mixc(l.c,[255,255,255],0.3))); gg.addColorStop(1,rgb(mixc(l.c,[0,0,0],0.22))); ctx.fillStyle=gg; ctx.beginPath(); ctx.arc(0,0,r,0,TAU); ctx.fill(); ctx.strokeStyle='rgba(8,12,30,.55)'; ctx.lineWidth=1; ctx.stroke(); }
    Q.L.forEach(function(l,j){ if(!l.b) return; const r1=j?rad[j-1]:0, r2=rad[j]; ctx.save(); ctx.globalCompositeOperation='lighter';
      for(let i=0;i<9;i++){ const a=prn(i+j*20,55)*TAU+tt*0.3, r=r1+(r2-r1)*Math.sqrt(prn(i+j*20,56)), s=2.2+2.6*Math.abs(Math.sin(tt*3+i*1.7+j)); ctx.globalAlpha=0.35+0.55*Math.abs(Math.sin(tt*2.4+i*2.3)); ctx.drawImage(SPW,Math.cos(a)*r-s,Math.sin(a)*r-s,2*s,2*s); } ctx.restore(); ctx.globalAlpha=1; });
    if(Q.pic==='sn'){ for(let k=0;k<8;k++){ const a=k*TAU/8, q=(tt*0.9+k*0.13)%1, r1=rad[0]+8+q*(RR-rad[0]), r2=r1+11; ctx.strokeStyle='rgba(254,215,170,'+(1-q).toFixed(2)+')'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(Math.cos(a)*r1,Math.sin(a)*r1); ctx.lineTo(Math.cos(a)*r2,Math.sin(a)*r2); ctx.stroke(); } } }
  ctx.restore();
  let y=y0+156; const any=Q.L.some(function(l){ return l.b; });
  fit(ctx,Q.head||(any?'★＝いま核融合が起きている所':'（核融合は起きていない）'),x0+10,y,10.5,any||Q.head?'#fde68a':'#94a3b8','left',700,w-20); y+=17;
  const rows=Q.L.slice(); if(Q.shell!==undefined) rows.push(LY('はなれた外層','水素・ヘリウムなどのガス',CH,0));
  rows.forEach(function(l){ ctx.fillStyle=rgb(l.c); rr(ctx,x0+10,y-9,10,10,2); ctx.fill(); ctx.strokeStyle='rgba(226,232,240,.5)'; ctx.lineWidth=0.8; ctx.stroke(); fit(ctx,(l.b?'★':'')+l.n+'：'+l.t,x0+25,y,11,l.b?'#fde68a':'#e2e8f0','left',l.b?800:600,w-34); y+=15.5; });
  wrapT(ctx,Q.note,x0+10,Math.max(y+2,y0+h-46),w-20,14,10.6,'#cbd5e1',600,3); }
function drawTimeline(md,i,u,done){ const N=md.st.length, x0=12, x1=W-12, y=347, sw=(x1-x0)/N, s=md.st[i];
  pane(ctx,0,SVH,W,H-SVH,'rgba(3,6,16,.94)',0);
  const rate=s.yrs>0?'時間の縮め方：この段階は実際には'+(s.ytxt||fmtY(s.yrs))+' → 画面では約'+Math.round(s.scr/SPEED)+'秒':s.k==='sn'?'時間の縮め方：爆発そのものは数秒、明るくかがやくのは数か月（ゆっくり見せています）':'爆発のあとに残った天体';
  txt(ctx,done?'一生の終わりまで進みました（帯をなぞると、もどせます）':rate,x0,SVH+13,10.8,'#cbd5e1','left',600);
  for(let j=0;j<N;j++){ const q=md.st[j], xa=x0+j*sw, dn=j<i||done, cur=j===i&&!done;
    ctx.fillStyle='rgba(148,163,184,.3)'; rr(ctx,xa+2,y,sw-4,9,4); ctx.fill(); if(dn||cur){ ctx.fillStyle='#22d3ee'; rr(ctx,xa+2,y,(sw-4)*(dn?1:Math.max(0.03,u)),9,4); ctx.fill(); }
    fit(ctx,NUMS[j]+q.name,xa+sw/2,y-6,11.5,cur?'#fff':dn?'#a5f3fc':'#94a3b8','center',cur?900:700,sw-6);
    fit(ctx,q.ytxt||fmtY(q.yrs),xa+sw/2,y+23,10.5,cur?'#fde68a':'#94a3b8','center',700,sw-6); }
  if(md.M===1){ const xs=x0+(2+0.455)*sw+2; ctx.fillStyle='#fde047'; ctx.beginPath(); ctx.moveTo(xs,y-1); ctx.lineTo(xs-5,y-8); ctx.lineTo(xs+5,y-8); ctx.closePath(); ctx.fill(); }
  const kx=x0+Math.min(prog,N)*sw; ctx.fillStyle='#fff'; ctx.strokeStyle='#0e7490'; ctx.lineWidth=2.5; ctx.beginPath(); ctx.arc(clamp(kx,x0+3,x1-3),y+4.5,6.5,0,TAU); ctx.fill(); ctx.stroke(); }
function drawLife(){ const q=lifeNow(), md=q.md, S=q.S; bgSky();
  ctx.save(); ctx.beginPath(); ctx.rect(0,0,SVW,SVH); ctx.clip(); ctx.translate(SCX,SCY); drawScene(md,S,false); ctx.restore();
  if(S.k==='sn'){ const v=(S.u-0.1)/0.9, fa=clamp(1-Math.abs(v-0.02)/0.1,0,1); if(fa>0){ ctx.fillStyle='rgba(255,255,255,'+(0.9*fa).toFixed(3)+')'; ctx.fillRect(0,0,SVW,SVH); } }
  const age=ageAt(md,q.i,q.u), ro=readout(md,S), over=age!==null&&age>UNIV&&md.tms>UNIV;
  const l1=NUMS[q.i]+' '+S.name, l2='太陽の'+md.M+'倍の星｜'+(age===null?'星が生まれる前':S.k==='rem'||S.k==='sn'?'誕生から'+fmtY(age).replace('約','約 '):'誕生から'+fmtY(age).replace('約','約 '));
  const w1=Math.max(tw(ctx,l1,17,900),tw(ctx,l2,11.5,700))+18; pane(ctx,8,8,Math.min(w1,236),over?62:46,'rgba(6,10,26,.66)');
  txt(ctx,l1,17,29,17,'#fff','left',900); fit(ctx,l2,17,46,11.5,'#cbd5e1','left',700,220); if(over) txt(ctx,'※宇宙の年齢（約138億年）より先の予想',17,62,10.5,'#fbbf24','left',700);
  const rl=['表面 '+ro.t,'光度 '+ro.l,'半径 '+ro.r], rw=Math.max(tw(ctx,rl[0],11.5,700),tw(ctx,rl[1],11.5,700),tw(ctx,rl[2],11.5,700))+16, ry=over?76:60;
  pane(ctx,8,ry,rw,54,'rgba(6,10,26,.66)'); rl.forEach(function(s,k){ txt(ctx,s,16,ry+16+k*16,11.5,k===0?rgb(mixc(tcol(S.T||5772),[255,255,255],0.35)):'#e2e8f0','left',700); });
  pane(ctx,8,248,SVW-16,60,'rgba(6,10,26,.74)');
  const cap=q.done?'この星の一生：'+md.st.map(function(s){ return s.name; }).join(' → ')+'。主系列星としての寿命は'+fmtY(md.tms)+'（めやす）。':capOf(md,S);
  wrapT(ctx,cap,16,265,SVW-32,16.5,11.8,'#f1f5f9',600,3);
  drawInset(md,S); drawTimeline(md,q.i,q.u,q.done); }

// ---------- HR図 ----------
function hrBase(title,hint){ g.fillStyle='#060a1a'; g.fillRect(0,0,GW,GH); g.fillStyle='#0a1026'; g.fillRect(HX0,HY0,HX1-HX0,HY1-HY0);
  const gg=g.createLinearGradient(HX0,0,HX1,0); gg.addColorStop(0,'rgba(110,145,255,.17)'); gg.addColorStop(0.5,'rgba(255,255,255,.08)'); gg.addColorStop(0.66,'rgba(255,225,130,.10)'); gg.addColorStop(1,'rgba(255,95,55,.17)'); g.fillStyle=gg; g.fillRect(HX0,HY0,HX1-HX0,HY1-HY0);
  txt(g,title,10,17,12.5,'#f1f5f9','left',800); if(hint) txt(g,hint,GW-10,17,11,'#a5f3fc','right',700);
  // スペクトル型の帯
  const B=[HLT0,lg(30000),lg(10000),lg(7500),lg(6000),lg(5300),lg(3900),HLT1];
  for(let i=0;i<7;i++){ const xa=HX(B[i]), xb=HX(B[i+1]), c=tcol(p10((B[i]+B[i+1])/2)); g.fillStyle=rgba(c,0.9); g.fillRect(xa,26,xb-xa-1,15); txt(g,SPEC[i][0],(xa+xb)/2,38,11.5,'#0f172a','center',900); }
  g.strokeStyle='rgba(148,163,184,.16)'; g.lineWidth=1;
  [[40000,'4万'],[20000,'2万'],[10000,'1万'],[6000,'6000'],[4000,'4000'],[3000,'3000']].forEach(function(q){ const x=HX(lg(q[0])); g.beginPath(); g.moveTo(x,HY0); g.lineTo(x,HY1); g.stroke(); txt(g,q[1],x,HY1+14,10.5,'#cbd5e1','center',600); });
  [[6,'100万'],[4,'1万'],[2,'100'],[0,'1'],[-2,'0.01'],[-4,'0.0001']].forEach(function(q){ const y=HY(q[0]); g.beginPath(); g.moveTo(HX0,y); g.lineTo(HX1,y); g.stroke(); txt(g,q[1],HX0-5,y+4,10.5,'#cbd5e1','right',600); });
  [-10,-5,0,5,10,15].forEach(function(m){ const y=HY((4.74-m)/2.5); g.strokeStyle='rgba(203,213,225,.6)'; g.beginPath(); g.moveTo(HX1,y); g.lineTo(HX1+4,y); g.stroke(); txt(g,(m>0?'+':'')+m,HX1+7,y+4,10.5,'#cbd5e1','left',600); g.strokeStyle='rgba(148,163,184,.16)'; });
  g.strokeStyle='rgba(203,213,225,.55)'; g.strokeRect(HX0+0.5,HY0+0.5,HX1-HX0-1,HY1-HY0-1);
  txt(g,'表面温度（K）　◀ 高温　｜　低温 ▶　　上の帯＝スペクトル型',(HX0+HX1)/2,GH-9,11,'#e2e8f0','center',700);
  g.save(); g.translate(13,(HY0+HY1)/2); g.rotate(-Math.PI/2); txt(g,'光度（太陽＝1）',0,0,11,'#e2e8f0','center',700); g.restore();
  g.save(); g.translate(GW-7,(HY0+HY1)/2); g.rotate(-Math.PI/2); txt(g,'絶対等級（光度から計算）',0,0,10.5,'#e2e8f0','center',700); g.restore(); }
function hrClip(){ g.save(); g.beginPath(); g.rect(HX0,HY0,HX1-HX0,HY1-HY0); g.clip(); }
function hrRegions(){ hrClip();
  g.beginPath(); MSL.forEach(function(r,i){ const x=HX(r[1]), y=HY(r[2]+0.5); if(i) g.lineTo(x,y); else g.moveTo(x,y); }); for(let i=MSL.length-1;i>=0;i--) g.lineTo(HX(MSL[i][1]),HY(MSL[i][2]-0.42)); g.closePath(); g.fillStyle='rgba(125,170,255,.17)'; g.fill(); g.strokeStyle='rgba(165,195,255,.4)'; g.lineWidth=1; g.stroke();
  g.save(); g.translate(HX(3.63),HY(2.3)); g.rotate(-0.45); g.beginPath(); g.ellipse(0,0,44,22,0,0,TAU); g.fillStyle='rgba(255,150,80,.17)'; g.fill(); g.strokeStyle='rgba(255,180,120,.42)'; g.stroke(); g.restore();
  rr(g,HX(4.5),HY(5.95),HX(3.5)-HX(4.5),HY(3.95)-HY(5.95),14); g.fillStyle='rgba(255,220,120,.11)'; g.fill(); g.strokeStyle='rgba(255,225,150,.38)'; g.stroke();
  g.beginPath(); g.moveTo(HX(4.62),HY(wdl(4.62,0.012)+0.55)); g.lineTo(HX(3.70),HY(wdl(3.70,0.012)+0.55)); g.lineTo(HX(3.70),HY(wdl(3.70,0.012)-0.55)); g.lineTo(HX(4.62),HY(wdl(4.62,0.012)-0.55)); g.closePath(); g.fillStyle='rgba(190,210,255,.15)'; g.fill(); g.strokeStyle='rgba(200,215,255,.4)'; g.stroke();
  g.restore();
  txt(g,'主系列星',HX(4.27),HY(1.35),12,'#c7d7ff','center',800); txt(g,'巨星',HX(3.50),HY(1.05),12,'#fdba74','center',800); txt(g,'超巨星',HX(4.46),HY(5.5),12,'#fde68a','left',800); txt(g,'白色矮星',HX(4.33),HY(-3.2),12,'#dbeafe','center',800); }
function hrLines(){ hrClip(); g.setLineDash([3,5]); g.strokeStyle='rgba(148,163,184,.5)'; g.lineWidth=1;
  [0.01,0.1,1,10,100,1000].forEach(function(R){ g.beginPath(); g.moveTo(HX(HLT0),HY(wdl(HLT0,R))); g.lineTo(HX(HLT1),HY(wdl(HLT1,R))); g.stroke(); }); g.setLineDash([]);
  [[1000,3.368],[100,3.368],[10,4.70],[1,4.70],[0.1,4.70],[0.01,4.70]].forEach(function(q){ const left=q[1]>4, x=HX(q[1]), y=HY(wdl(q[1],q[0]))-4; txt(g,'半径'+q[0]+'倍',x,y,10,'#94a3b8',left?'left':'right',700); });
  g.restore(); }
function starDot(s,k,al,label){ const x=HX(lg(s.T)), y=HY(lg(s.L)), c=tcol(s.T), r=s.kind==='超巨星'?6:s.kind==='巨星'?5:s.kind==='白色矮星'?3.2:4;
  g.globalAlpha=al; g.fillStyle=rgba(c,0.3); g.beginPath(); g.arc(x,y,r+4,0,TAU); g.fill(); g.fillStyle=rgb(c); g.beginPath(); g.arc(x,y,r,0,TAU); g.fill(); g.strokeStyle='rgba(2,6,23,.7)'; g.lineWidth=1; g.stroke();
  if(label===true||(label==='few'&&s.few)){ txt(g,s.short||s.n,x+s.lb[0],y+s.lb[1],10.8,k===0?'#fde047':'#f1f5f9',s.lb[2],700); } g.globalAlpha=1; }
function hrStars(al,label){ STARS.forEach(function(s,k){ starDot(s,k,al,label); }); }
function trackPts(md,j,u1){ const pts=[], s=md.st[j]; if(!s.P&&!s.fn) return pts; const n=44; for(let k=0;k<=n;k++){ const u=k/n*u1, q=s.fn?s.fn(u):along(s.P,s.F,u); pts.push(q); } return pts; }
const SCOL={proto:'#fb923c',ms:'#ffffff',giant:'#f87171',sg:'#f87171',pn:'#5eead4',wd:'#93c5fd'};
function drawTrack(md,i,u,col,num){ hrClip();
  for(let j=1;j<=i;j++){ const s=md.st[j], pts=trackPts(md,j,j<i?1:u); if(!pts.length) continue; g.strokeStyle=col||SCOL[s.k]||'#fff'; g.lineWidth=s.k==='ms'?4:2.4; g.lineJoin='round'; g.lineCap='round'; if(s.k==='proto') g.setLineDash([5,4]); g.beginPath(); pts.forEach(function(q,k){ if(k) g.lineTo(HX(q[0]),HY(q[1])); else g.moveTo(HX(q[0]),HY(q[1])); }); g.stroke(); g.setLineDash([]); }
  g.restore();
  if(num){ for(let j=1;j<=i;j++){ const s=md.st[j]; if(!s.P&&!s.fn) continue; const q=s.fn?s.fn(0):s.P[0]; if(q[0]>HLT0) continue; const x=HX(q[0]), y=HY(q[1]); g.fillStyle='#0f172a'; g.strokeStyle=SCOL[s.k]||'#fff'; g.lineWidth=1.5; g.beginPath(); g.arc(x,y,7.5,0,TAU); g.fill(); g.stroke(); txt(g,String(j+1),x,y+3.8,10.5,'#fff','center',900); } } }
function drawMarker(S,col,label,dy){ if(!S.hr) return; let x=HX(S.lt), y=HY(S.ll), c=tcol(S.T||S.T0||6000);
  if(S.off==='top'){ y=HY0+10-6*Math.abs(Math.sin(tt*4)); const s='▲ 図の外（太陽の数億倍以上の明るさ）', w=tw(g,s,11,800), tx=clamp(x-w/2,HX0+4,HX1-w-4); pane(g,tx-5,HY0+18,w+10,17,'rgba(6,10,26,.82)',4); txt(g,s,tx,HY0+30.5,11,'#fde68a','left',800); c=[255,255,255]; }
  else if(S.off==='left'){ x=HX0+8; const s='◀ 図の外（約'+nstr(S.T/1e4)+'万K）'; pane(g,x+10,y-10,tw(g,s,11,800)+10,17,'rgba(6,10,26,.82)',4); txt(g,s,x+15,y+2.5,11,'#fde68a','left',800); }
  y=clamp(y,HY0+4,HY1-4);
  g.save(); g.globalCompositeOperation='lighter'; const s=13+3*Math.sin(tt*5); g.globalAlpha=0.9; g.drawImage(SPW,x-s,y-s,2*s,2*s); g.restore();
  g.fillStyle=rgb(c); g.strokeStyle=col||'#fff'; g.lineWidth=2.2; g.beginPath(); g.arc(x,y,6,0,TAU); g.fill(); g.stroke();
  if(label&&!S.off){ const w=tw(g,label,11,800), right=x+12+w<HX1-4, tx=right?x+11:x-11-w, ty=clamp(y-9+(dy||0),HY0+14,HY1-6); pane(g,tx-4,ty-12,w+8,16,'rgba(6,10,26,.8)',4); txt(g,label,tx,ty,11,col||'#fff','left',800); } }
function hrMsg(s){ const w=tw(g,s,11.5,700)+18; pane(g,(HX0+HX1)/2-w/2,HY1-30,w,22,'rgba(6,10,26,.85)',6); txt(g,s,(HX0+HX1)/2,HY1-15,11.5,'#fde68a','center',700); }
function drawHRLife(){ const q=lifeNow(), md=q.md, S=q.S;
  hrBase('HR図：太陽の'+md.M+'倍の星の道すじ（模式図）','光る点＝この星のいまの位置'); hrRegions(); hrStars(0.55,'few');
  drawTrack(md,q.i,q.u,null,true);
  if(S.k==='cloud') hrMsg('星間雲は、まだ恒星ではないので、HR図に点はありません');
  else if(S.k==='rem') hrMsg(md.rem==='bh'?'ブラックホールは光を出さないので、HR図には表せません':'中性子星は、ふつうHR図には表しません');
  else if(S.k==='sn'&&S.u>0.85) hrMsg('爆発のあと、星はHR図から消えます');
  else drawMarker(S,'#fff',S.k==='sn'?'':S.name); }
function regionOf(lt,ll){ if(Math.abs(ll-msLL(lt))<0.6&&lt<=MSL[MSL.length-1][1]+0.03) return '主系列星のあたり'; if(lt>3.68&&ll<wdl(lt,0.012)+0.8) return '白色矮星のあたり'; if(ll>3.9) return '超巨星のあたり'; if(lt<3.76&&ll>0.9) return '巨星のあたり'; return 'グループの外（星が少ない所）'; }
function selNow(){ if(SEL>=0){ const s=STARS[SEL]; return {star:s,name:s.n,kind:s.kind,T:s.T,L:s.L,lt:lg(s.T),ll:lg(s.L)}; } return {star:null,name:'えらんだ点',kind:regionOf(PROBE[0],PROBE[1]),T:p10(PROBE[0]),L:p10(PROBE[1]),lt:PROBE[0],ll:PROBE[1]}; }
function drawHRRead(){ hrBase('HR図（縦：光度　横：表面温度）','星や、好きな場所を押してみよう'); hrRegions(); if(LINES) hrLines(); hrStars(1,true);
  const q=selNow(), x=HX(q.lt), y=HY(q.ll);
  g.save(); g.setLineDash([4,4]); g.strokeStyle='rgba(253,224,71,.75)'; g.lineWidth=1.2; g.beginPath(); g.moveTo(HX0,y); g.lineTo(x,y); g.lineTo(x,HY1); g.stroke(); g.restore();
  g.strokeStyle='#fde047'; g.lineWidth=2.2; g.beginPath(); g.arc(x,y,10+1.5*Math.sin(tt*4),0,TAU); g.stroke();
  if(!q.star){ g.fillStyle=rgb(tcol(q.T)); g.beginPath(); g.arc(x,y,4.5,0,TAU); g.fill(); }
  const s1=fmtT(q.T), w1=tw(g,s1,10.5,800)+8, bx=clamp(x-w1/2,HX0+2,HX1-w1-2); pane(g,bx,HY1-17,w1,15,'#fde047',3); txt(g,s1,bx+4,HY1-5.5,10.5,'#0f172a','left',800);
  const s2=fmtX(q.L)+'倍', w2=tw(g,s2,10.5,800)+8, by=clamp(y-7.5,HY0+2,HY1-17), bx2=Math.max(1,HX0-2-w2); pane(g,bx2,by,w2,15,'#fde047',3); txt(g,s2,bx2+4,by+11.5,10.5,'#0f172a','left',800); }
function drawCard(){ bgSky(); const q=selNow(), R=rOf(q.lt,q.ll), sp=specOf(q.T), mag=4.74-2.5*q.ll;
  pane(ctx,8,8,322,302,'rgba(6,10,26,.5)'); txt(ctx,'大きさくらべ（太陽と同じ縮尺）',18,28,12.5,'#e2e8f0','left',800);
  const big=Math.max(R,1), small=Math.min(R,1), ratio=small/big, rb=Math.min(96,262/(2*(1+ratio))), rs=rb*ratio, x1=24+rb, x2=24+2*rb+28+Math.max(rs,2), cy=160, starBig=R>=1;
  const body=function(x,r,T,nm,sub,col){ ctx.save(); ctx.translate(x,cy); if(r>=2.5) drawStar(r,T,0,1); else { ctx.fillStyle=rgb(tcol(T)); ctx.beginPath(); ctx.arc(0,0,Math.max(1.3,r),0,TAU); ctx.fill(); ctx.strokeStyle='rgba(253,224,71,.9)'; ctx.lineWidth=1.3; ctx.beginPath(); ctx.arc(0,0,8,0,TAU); ctx.stroke(); } ctx.restore();
    const ly=Math.min(cy+Math.max(r,8)+20,278), bw=Math.min(164,Math.max(tw(ctx,nm,12,800),tw(ctx,sub,10.8,600))+12), lx=clamp(x,14+bw/2,324-bw/2); pane(ctx,lx-bw/2,ly-13,bw,33,'rgba(6,10,26,.62)',5);
    fit(ctx,nm,lx,ly,12,col,'center',800,bw-8); fit(ctx,sub,lx,ly+15,10.8,'#cbd5e1','center',600,bw-8); };
  body(x1,rb,starBig?q.T:5772,starBig?q.name:'太陽',starBig?'半径 太陽の'+fmtX(R)+'倍':'半径 1倍',starBig?'#fff':'#fde047');
  body(x2,rs,starBig?5772:q.T,starBig?'太陽':q.name,starBig?(rs<2.5?'（黄色い丸の中の点）':'半径 1倍'):'半径 太陽の'+fmtX(R)+'倍'+(rs<2.5?'（丸の中の点）':''),starBig?'#fde047':'#fff');
  if(R>100&&rb*215/R<rb*1.4){ const ro=rb*215/R, oy=Math.max(48,cy-ro-12); ctx.save(); ctx.strokeStyle='rgba(6,10,26,.75)'; ctx.lineWidth=3.4; ctx.beginPath(); ctx.arc(x1,cy,ro,0,TAU); ctx.stroke(); ctx.setLineDash([4,4]); ctx.strokeStyle='#dbeafe'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.arc(x1,cy,ro,0,TAU); ctx.stroke(); ctx.restore();
    pane(ctx,x1-60,oy-12,120,17,'rgba(6,10,26,.7)',4); txt(ctx,'点線＝地球の軌道の大きさ',x1,oy,9.8,'#dbeafe','center',700); }
  // カード
  const cx0=338, cw=294; pane(ctx,cx0,8,cw,302,'rgba(10,16,40,.86)'); ctx.strokeStyle='rgba(148,163,184,.35)'; ctx.lineWidth=1; rr(ctx,cx0+0.5,8.5,cw-1,301,8); ctx.stroke();
  fit(ctx,q.name,cx0+14,36,17,'#fff','left',900,cw-28); txt(ctx,q.kind,cx0+14,56,12,'#fde68a','left',800);
  const rows=[]; if(q.star) rows.push(['スペクトル型',q.star.sp]);
  rows.push(['表面温度','約'+fmtT(q.T)+'（'+sp[0]+'型・'+sp[2]+'）'],['光度','太陽の'+fmtX(q.L)+'倍'],['絶対等級（計算）',(mag>0?'+':'')+mag.toFixed(1)+' 等'],['半径（計算）','太陽の'+fmtX(R)+'倍']);
  if(q.star) rows.push(['質量','太陽の'+q.star.M+'倍']);
  let y=82; rows.forEach(function(r){ txt(ctx,r[0],cx0+14,y,11.3,'#94a3b8','left',700); fit(ctx,r[1],cx0+116,y,12.5,'#fff','left',800,cw-128); ctx.strokeStyle='rgba(148,163,184,.18)'; ctx.beginPath(); ctx.moveTo(cx0+12,y+8); ctx.lineTo(cx0+cw-12,y+8); ctx.stroke(); y+=24; });
  wrapT(ctx,q.star?q.star.note:'星のないところを押すと、その位置にある星の温度・光度から、半径を計算します。同じ温度なら、上にあるほど大きい星です。',cx0+14,y+8,cw-28,16,11.3,'#e2e8f0',600,4);
  pane(ctx,0,SVH,W,H-SVH,'rgba(3,6,16,.94)',0);
  wrapT(ctx,'半径は、表面温度と光度から計算した値です（光度 ＝ 半径² ×（表面温度÷5772 K）⁴）。HR図の右上ほど大きい星、左下ほど小さい星です。「半径が同じ線」は右下がりの点線です。',12,SVH+20,W-24,17,11.5,'#cbd5e1',600,3); }

// ---------- ③ 質量をくらべる ----------
function buildWarp(ms3){ const lanes=ms3.map(function(M,j){ return {M:M,md:model(M),j:j}; }), T0=1e4, TM=3e12, K=2.6, segs=[]; let cur=T0, t0=0;
  const add=function(type,a,b,d,lane){ segs.push({type:type,a:a,b:b,d:d,t0:t0,lane:lane}); t0+=d; };
  lanes.slice().sort(function(p,q){ return p.md.tms-q.md.tms; }).forEach(function(L){ const md=L.md, tA=1.005*md.tms, tE=md.cl==='A'?tA:tA+0.1*md.tms; L.dH=md.cl==='A'?3:3.6;
    if(tA>TM){ L.tauA=L.tauG=L.tauE=1e9; return; }
    if(tA>cur){ add('log',cur,tA,Math.max(0.6,K*(lg(tA)-lg(cur))),null); cur=tA; }
    L.tauA=t0; if(md.cl!=='A'){ add('lin',cur,Math.max(cur,tE),4,L); cur=Math.max(cur,tE); } L.tauG=t0; add('hold',cur,cur,L.dH,L); L.tauE=t0; });
  if(TM>cur) add('log',cur,TM,K*(lg(TM)-lg(cur)),null);
  return {lanes:lanes,segs:segs,total:t0,T0:T0,TM:TM,
    tOf:function(ta){ ta=clamp(ta,0,t0); for(let k=0;k<segs.length;k++){ const s=segs[k]; if(ta<=s.t0+s.d||k===segs.length-1){ const f=clamp((ta-s.t0)/s.d,0,1); return s.type==='log'?p10(lg(s.a)+(lg(s.b)-lg(s.a))*f):s.a+(s.b-s.a)*f; } } return TM; },
    tauOf:function(t){ for(let k=0;k<segs.length;k++){ const s=segs[k]; if(s.type==='hold') continue; if(t<=s.b){ const f=s.type==='log'?(lg(t)-lg(s.a))/(lg(s.b)-lg(s.a)):(t-s.a)/Math.max(1e-9,s.b-s.a); return s.t0+clamp(f,0,1)*s.d; } } return t0; },
    slow:function(ta){ for(let k=0;k<segs.length;k++){ const s=segs[k]; if(ta>=s.t0&&ta<s.t0+s.d) return s.type==='log'?null:s.lane; } return null; } }; }
function laneState(L,t,ta){ const md=L.md, tp=0.005*md.tms; let i, u;
  if(t<tp&&ta<L.tauA){ i=1; u=t/tp; }
  else if(ta<L.tauA){ i=2; u=(t-tp)/md.tms; }
  else if(md.cl==='A'){ i=3; u=ta<L.tauE?0.6*(1-(L.tauE-ta)/L.dH):0.6+0.4*clamp((ta-L.tauE)/6,0,1); }
  else if(ta<L.tauG){ i=3; u=(t-1.005*md.tms)/(0.1*md.tms); }
  else if(ta<L.tauE){ i=4; u=1-(L.tauE-ta)/L.dH; }
  else { i=5; u=clamp((ta-L.tauE)/(md.cl==='B'?10:5),0,1); }
  return stateAt(md,i,clamp(u,0,1)); }
function cmpNow(){ if(!CW) CW=buildWarp(TRIOS[TRIO]); const t=CW.tOf(tau); return {t:t,S:CW.lanes.map(function(L){ return laneState(L,t,tau); }),slow:CW.slow(tau),done:tau>=CW.total}; }
function drawCmp(){ const q=cmpNow(), cw=W/3; bgSky();
  CW.lanes.forEach(function(L,j){ const S=q.S[j], cx=cw*j+cw/2, md=L.md;
    ctx.save(); ctx.beginPath(); ctx.rect(cw*j+1,34,cw-2,214); ctx.clip(); ctx.translate(cx,142); ctx.scale(0.6,0.6); drawScene(md,S,true); ctx.restore();
    if(S.k==='sn'){ const v=(S.u-0.1)/0.9, fa=clamp(1-Math.abs(v-0.02)/0.1,0,1); if(fa>0){ ctx.fillStyle='rgba(255,255,255,'+(0.85*fa).toFixed(3)+')'; ctx.fillRect(cw*j+1,34,cw-2,214); } }
    if(j){ ctx.strokeStyle='rgba(148,163,184,.3)'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(cw*j,8); ctx.lineTo(cw*j,SVH-6); ctx.stroke(); }
    fit(ctx,LNAME[j]+'（太陽の'+L.M+'倍）',cx,24,12.5,LCOL[j],'center',900,cw-12);
    const act=q.slow===L; fit(ctx,S.name,cx,266,14,act?'#fde047':'#fff','center',900,cw-12);
    fit(ctx,'主系列の寿命 '+fmtY(md.tms),cx,284,11,'#cbd5e1','center',600,cw-10);
    fit(ctx,'最期：'+(tau>=L.tauG?fateOf(md):'？'),cx,301,11,'#fde68a','center',700,cw-10); });
  // 時間の帯（目もりは対数）
  pane(ctx,0,SVH,W,H-SVH,'rgba(3,6,16,.94)',0); const x0=44, x1=W-44, y=350, X=function(t){ return x0+(lg(t)-lg(CW.T0))/(lg(CW.TM)-lg(CW.T0))*(x1-x0); };
  txt(ctx,'時間：星が生まれてから '+fmtY(q.t)+(q.slow?'　※いまは、ゆっくり再生':''),12,SVH+14,11.5,'#f1f5f9','left',800);
  txt(ctx,'▼＝宇宙の年齢（約138億年）',W-12,SVH+14,10.8,'#fbbf24','right',700);
  ctx.fillStyle='rgba(148,163,184,.3)'; rr(ctx,x0,y,x1-x0,8,4); ctx.fill(); ctx.fillStyle='#22d3ee'; rr(ctx,x0,y,Math.max(4,X(q.t)-x0),8,4); ctx.fill();
  [[1e4,'1万年'],[1e5,'10万年'],[1e6,'100万年'],[1e7,'1000万年'],[1e8,'1億年'],[1e9,'10億年'],[1e10,'100億年'],[1e11,'1000億年'],[1e12,'1兆年']].forEach(function(k){ const x=X(k[0]); ctx.strokeStyle='rgba(203,213,225,.6)'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(x,y+9); ctx.lineTo(x,y+13); ctx.stroke(); txt(ctx,k[1],x,y+25,10,'#94a3b8','center',600); });
  const xu=X(UNIV); ctx.fillStyle='#fbbf24'; ctx.beginPath(); ctx.moveTo(xu,y-1); ctx.lineTo(xu-5,y-9); ctx.lineTo(xu+5,y-9); ctx.closePath(); ctx.fill();
  CW.lanes.forEach(function(L,j){ const tA=1.105*L.md.tms; if(L.md.cl==='A') return; if(tA<CW.TM){ ctx.fillStyle=LCOL[j]; ctx.fillRect(X(tA)-1.2,y-3,2.4,14); } });
  ctx.fillStyle='#fff'; ctx.strokeStyle='#0e7490'; ctx.lineWidth=2.5; ctx.beginPath(); ctx.arc(X(q.t),y+4,6.5,0,TAU); ctx.fill(); ctx.stroke(); }
function drawHRCmp(){ const q=cmpNow(); hrBase('HR図：3つの星の道すじ（模式図）','色の点＝それぞれの星のいまの位置'); hrRegions(); hrStars(0.4,false);
  CW.lanes.forEach(function(L,j){ const S=q.S[j]; drawTrack(L.md,S.i,S.u,LCOL[j],false); });
  const put=[]; CW.lanes.forEach(function(L,j){ const S=q.S[j]; if(S.k==='rem'||(S.k==='sn'&&S.u>0.85)||!S.hr) return; const x=HX(S.lt), y=HY(S.ll); let n=0; put.forEach(function(p){ if(Math.abs(p[0]-x)<46&&Math.abs(p[1]-y)<15) n++; }); put.push([x,y]); drawMarker(S,LCOL[j],L.M+'倍',n*17); }); }

// ---------- 統計・シェア ----------
function setK(id,k){ const el=$(id); if(el&&el.parentNode){ const kk=el.parentNode.querySelector('.k'); if(kk) kk.textContent=k; } }
function setV(id,s){ const el=$(id); if(!el) return; el.textContent=s; el.style.fontSize=s.length<=7?'20px':s.length<=11?'15px':'12.5px'; el.style.lineHeight='1.35'; }
function updStats(){
  if(mode==='life'){ const q=lifeNow(), md=q.md, S=q.S, ro=readout(md,S), age=ageAt(md,q.i,q.u);
    ['いまの段階','誕生からの時間','表面温度・色','光度（太陽＝1）','半径（太陽＝1）','主系列の寿命のめやす'].forEach(function(k,i){ setK('s'+(i+1),k); });
    setV('s1',S.name); setV('s2',age===null?'星が生まれる前':fmtY(age)); setV('s3',ro.t); setV('s4',ro.l); setV('s5',ro.r); setV('s6',fmtY(md.tms)); }
  else if(mode==='hr'){ const q=selNow(), R=rOf(q.lt,q.ll), sp=specOf(q.T);
    ['えらんだ星','グループ','表面温度・スペクトル型','光度（太陽＝1）','半径（計算）','質量（太陽＝1）'].forEach(function(k,i){ setK('s'+(i+1),k); });
    setV('s1',q.name); setV('s2',q.kind); setV('s3','約'+fmtT(q.T)+'・'+(q.star?q.star.sp.split('（')[0]:sp[0])+'型'); setV('s4',fmtX(q.L)+'倍'); setV('s5',fmtX(R)+'倍'); setV('s6',q.star?q.star.M+'倍':'（星ではない点）'); }
  else { const q=cmpNow(), L=CW.lanes;
    ['星が生まれてからの時間','軽い星（'+L[0].M+'倍）','中くらいの星（'+L[1].M+'倍）','重い星（'+L[2].M+'倍）','主系列の寿命（軽い／中／重い）','最期（重い星）'].forEach(function(k,i){ setK('s'+(i+1),k); });
    setV('s1',fmtY(q.t)); setV('s2',q.S[0].name); setV('s3',q.S[1].name); setV('s4',q.S[2].name); setV('s5',L.map(function(l){ return fmtY(l.md.tms).replace('約',''); }).join('／')); setV('s6',fateOf(L[2].md)); } }
function share(){
  if(mode==='life'){ const md=model(MASS); setShare('【星の一生】質量が太陽の'+md.M+'倍の星：主系列星としての寿命は'+fmtY(md.tms)+'。'+md.st.slice(2).map(function(s){ return s.name; }).join('→')+'｜シミュラボ'); }
  else if(mode==='hr'){ const q=selNow(), R=rOf(q.lt,q.ll); setShare('【HR図】'+(q.star?q.name:'表面温度'+fmtT(q.T)+'の点')+'：表面温度 約'+fmtT(q.T)+'・光度は太陽の'+fmtX(q.L)+'倍 → 半径は太陽の'+fmtX(R)+'倍（'+q.kind+'）｜シミュラボ'); }
  else { if(!CW) CW=buildWarp(TRIOS[TRIO]); setShare('【星の質量と寿命】'+CW.lanes.map(function(l){ return '太陽の'+l.M+'倍の星は'+fmtY(l.md.tms)+'で'+fateOf(l.md); }).join('、')+'｜シミュラボ'); } }

// ---------- 進行・描画・操作 ----------
function setB1(){ const end=mode==='life'?prog>=model(MASS).st.length:mode==='cmp'?(CW&&tau>=CW.total):false; $('b1').textContent=end?'▶ もう一度':playing?'■ 止める':(mode==='cmp'?'▶ 時間を進める':'▶ 一生を進める'); }
function advance(dt,force){ tt+=dt; const run=playing||force;
  if(mode==='life'&&run){ const md=model(MASS), N=md.st.length; if(prog<N){ const i=Math.floor(prog); prog=Math.min(N,prog+dt*SPEED/md.st[i].scr); if(prog>=N){ playing=false; setB1(); } } }
  else if(mode==='cmp'&&run){ if(!CW) CW=buildWarp(TRIOS[TRIO]); if(tau<CW.total){ tau=Math.min(CW.total,tau+dt*SPEED); if(tau>=CW.total){ playing=false; setB1(); } } } }
function render(){
  if(mode==='life'){ drawLife(); drawHRLife(); } else if(mode==='hr'){ drawHRRead(); drawCard(); } else { drawCmp(); drawHRCmp(); }
  if(Math.abs(tt-statT)>0.2){ statT=tt; updStats(); } }
function refresh(){ updStats(); share(); setB1(); statT=tt; }
function massLabel(){ $('msL').textContent='太陽の'+MASS+'倍'; }
function readUI(){ MASS=MASSES[clamp(+$('ms').value,0,MASSES.length-1)]; SPEED=+$('spd').value; LINES=$('ln').value==='on'; const t=+$('tri').value; if(t!==TRIO){ TRIO=t; CW=null; tau=0; } massLabel(); }
function setMode(m){ mode=m; playing=m!=='hr';
  document.querySelectorAll('.hs-tabs button').forEach(function(b){ b.classList.toggle('on',b.dataset.m===m); });
  wrapEl.classList.toggle('hr',m==='hr');
  const show=function(id,on){ const el=$(id).closest('.field'); if(el) el.style.display=on?'':'none'; };
  show('ms',m==='life'); show('spd',m!=='hr'); show('ln',m==='hr'); show('tri',m==='cmp');
  $('b1').style.display=m==='hr'?'none':''; $('b3').style.display=m==='cmp'?'none':'';
  $('b2').textContent=m==='hr'?'⟲ 太陽をえらぶ':'⟲ はじめから'; $('b3').textContent=m==='hr'?'次の星 ▶':'次の段階へ ⏭';
  if(m==='life') prog=0; if(m==='cmp'){ tau=0; if(!CW) CW=buildWarp(TRIOS[TRIO]); } if(m==='hr'&&SEL<0&&!PROBE) SEL=0;
  refresh(); }
document.querySelectorAll('.hs-tabs button').forEach(function(b){ b.addEventListener('click',function(){ setMode(b.dataset.m); }); });
['ms','spd','ln','tri'].forEach(function(id){ const f=function(){ const m0=MASS; readUI(); if(id==='ms'&&MASS!==m0){ prog=0; playing=true; } if(id==='tri'){ playing=true; } refresh(); }; $(id).addEventListener('input',f); $(id).addEventListener('change',f); });
$('b1').addEventListener('click',function(){ if(mode==='life'){ if(prog>=model(MASS).st.length){ prog=0; playing=true; } else playing=!playing; } else if(mode==='cmp'){ if(tau>=CW.total){ tau=0; playing=true; } else playing=!playing; } setB1(); });
$('b2').addEventListener('click',function(){ if(mode==='life'){ prog=0; playing=true; } else if(mode==='cmp'){ tau=0; playing=true; } else { SEL=0; PROBE=null; } refresh(); });
$('b3').addEventListener('click',function(){ if(mode==='life'){ const N=model(MASS).st.length; prog=prog>=N?0:Math.min(N,Math.floor(prog+1e-6)+1); if(prog>=N) playing=false; } else if(mode==='hr'){ SEL=(SEL+1)%STARS.length; PROBE=null; } refresh(); });
function scrubCv(e){ const p=cpos(cv,e), x=p[0]/dpr;
  if(mode==='life'){ const N=model(MASS).st.length; prog=clamp((x-12)/(W-24),0,1)*N; playing=false; }
  else if(mode==='cmp'){ const f=clamp((x-44)/(W-88),0,1), t=p10(lg(CW.T0)+f*(lg(CW.TM)-lg(CW.T0))); tau=CW.tauOf(t); playing=false; }
  refresh(); }
cv.addEventListener('pointerdown',function(e){ if(mode==='hr') return; const p=cpos(cv,e); if(p[1]/dpr<SVH-6) return; scrub=true; scrubCv(e); try{ cv.setPointerCapture(e.pointerId); }catch(_){} });
cv.addEventListener('pointermove',function(e){ if(scrub) scrubCv(e); });
cv.addEventListener('pointerup',function(){ scrub=false; }); cv.addEventListener('pointercancel',function(){ scrub=false; });
let pick=false;
function hrPick(e){ const p=cpos(gr,e), x=p[0]/dpr, y=p[1]/dpr; let best=-1, bd=17;
  STARS.forEach(function(s,k){ const d=Math.hypot(HX(lg(s.T))-x,HY(lg(s.L))-y); if(d<bd){ bd=d; best=k; } });
  if(best>=0){ SEL=best; PROBE=null; }
  else if(x>=HX0&&x<=HX1&&y>=HY0&&y<=HY1){ PROBE=[HLT0-(x-HX0)/(HX1-HX0)*(HLT0-HLT1), HLL0+(HY1-y)/(HY1-HY0)*(HLL1-HLL0)]; SEL=-1; }
  refresh(); }
gr.addEventListener('pointerdown',function(e){ if(mode!=='hr') return; pick=true; hrPick(e); try{ gr.setPointerCapture(e.pointerId); }catch(_){} });
gr.addEventListener('pointermove',function(e){ if(pick) hrPick(e); });
gr.addEventListener('pointerup',function(){ pick=false; }); gr.addEventListener('pointercancel',function(){ pick=false; });
function loop(now){ const dt=Math.min(0.05,(now-last)/1000||0); last=now; advance(dt,false); render(); requestAnimationFrame(loop); }
readUI(); setMode('life'); render(); requestAnimationFrame(loop);
// 確認用：s＝いまの状態／set＝状態を上書きして描き直す（知らないキーは無視）／step＝内部時間を sec 秒進めて描き直す
window.__t={
  step:function(sec){ let rem=+sec||0; while(rem>1e-9){ const d=Math.min(1/30,rem); advance(d,true); rem-=d; } refresh(); render(); },
  set:function(o){ o=o||{};
    if(o.mode&&['life','hr','cmp'].indexOf(o.mode)>=0) setMode(o.mode);
    if(o.mass!==undefined){ let bi=0; MASSES.forEach(function(m,i){ if(Math.abs(lg(m)-lg(+o.mass))<Math.abs(lg(MASSES[bi])-lg(+o.mass))) bi=i; }); $('ms').value=bi; }
    if(o.speed!==undefined&&['0.5','1','2'].indexOf(String(o.speed))>=0) $('spd').value=String(o.speed);
    if(o.lines!==undefined) $('ln').value=o.lines?'on':'off';
    if(o.trio!==undefined&&TRIOS[+o.trio]) $('tri').value=String(+o.trio);
    const m0=MASS; readUI(); if(MASS!==m0) prog=0;
    const md=model(MASS), N=md.st.length;
    if(o.stage!==undefined){ let i=typeof o.stage==='number'?o.stage:md.st.map(function(s){ return s.k; }).indexOf(o.stage); if(i>=0&&i<N) prog=i+clamp(o.u===undefined?0:+o.u,0,0.9999); }
    else if(o.u!==undefined&&prog<N) prog=Math.floor(prog)+clamp(+o.u,0,0.9999);
    if(o.p!==undefined) prog=clamp(+o.p,0,N);
    if(o.star!==undefined){ const k=typeof o.star==='number'?o.star:STARS.map(function(s){ return s.n; }).indexOf(o.star); if(k>=0&&k<STARS.length){ SEL=k; PROBE=null; } }
    if(o.probe&&o.probe.length===2){ PROBE=[clamp(lg(+o.probe[0]),HLT1,HLT0),clamp(lg(+o.probe[1]),HLL0,HLL1)]; SEL=-1; }
    if(!CW) CW=buildWarp(TRIOS[TRIO]);
    if(o.tau!==undefined) tau=clamp(+o.tau,0,CW.total); if(o.t!==undefined) tau=CW.tauOf(clamp(+o.t,CW.T0,CW.TM));
    if(o.tt!==undefined) tt=+o.tt;
    if(o.playing!==undefined) playing=!!o.playing;
    document.querySelectorAll('input[type=range]').forEach(function(el){ el.dispatchEvent(new Event('input')); }); massLabel(); refresh(); render(); },
  get s(){ const q=lifeNow(), md=q.md, S=q.S, h=selNow(), c=cmpNow();
    return {mode:mode,playing:playing,speed:SPEED,mass:MASS,cls:md.cl,remnant:md.rem,tms:md.tms,msT:p10(md.ms.lt),msL:p10(md.ms.ll),stages:md.st.map(function(s){ return {k:s.k,name:s.name,yrs:s.yrs}; }),
      p:prog,stage:q.i,u:q.u,key:S.k,name:S.name,T:S.T,L:S.L,R:S.R,off:S.off,age:ageAt(md,q.i,q.u),done:q.done,
      star:SEL,sel:{name:h.name,kind:h.kind,T:h.T,L:h.L,R:rOf(h.lt,h.ll)},lines:LINES,
      trio:TRIO,tau:tau,total:CW.total,t:c.t,lanes:CW.lanes.map(function(L,j){ return {M:L.M,tms:L.md.tms,key:c.S[j].k,name:c.S[j].name,fate:fateOf(L.md)}; })}; },
  model:model, msOf:msOf, tMS:tMS, rOf:rOf, stateAt:stateAt };
'''
JS = JS.replace("@@MSD@@", json.dumps(MSD)).replace("@@MASSES@@", json.dumps(MASSES)).replace("@@STARS@@", json.dumps(STARS, ensure_ascii=False))

SIMS.append(dict(
    slug="hoshi-isshou", cat="rika", emoji="💫", score=84,
    title="星の一生とHR図シミュレーター（主系列星・赤色巨星・白色矮星・超新星爆発）",
    title_tag="HR図と恒星の進化シミュレーター｜星の一生（主系列星→赤色巨星→白色矮星・超新星爆発）を質量を変えて見る（高校地学）",
    meta_desc="質量を太陽の0.1〜40倍に変えて、星間雲→原始星→主系列星→赤色巨星→惑星状星雲・白色矮星／超新星爆発→中性子星・ブラックホールという恒星の一生を、星の絵・断面・HR図の上の道すじで見られるシミュレーター。実在の星の温度・光度・半径、質量と寿命の関係も確かめられる。高校地学「恒星の性質と進化」向け。",
    og_title="星の一生とHR図シミュレーター｜質量で変わる恒星の進化と最期",
    og_desc="太陽は赤色巨星をへて白色矮星に、太陽の約8倍より重い星は超新星爆発を起こす。質量を変えて、星の一生とHR図の上の動き、星の中の核融合、寿命のちがいをアニメーションで確かめられる。",
    card_desc="質量を変えて、星の誕生から白色矮星・超新星爆発までと、HR図の上の動きをアニメで見られる。",
    lead="「① 一生を進める」では、質量を太陽の0.1〜40倍に変えて、星間雲から原始星、主系列星、赤色巨星をへて、白色矮星や超新星爆発にいたる一生を、星の絵と断面、HR図の上の道すじで見られます。「② HR図を読む」では、シリウスやベテルギウスなど実在の星を押して、表面温度・光度・半径をくらべられます。「③ 質量をくらべる」では、3つの星を同じ時計で進めて、寿命と最期のちがいを確かめられます。",
    model="高校地学 恒星の性質と進化（HR図）／地学基礎 太陽の誕生とエネルギー源",
    level="高校（地学・地学基礎）、中学3年（発展）",
    unit="高等学校 地学（4）宇宙の構造 ア（ｲ）恒星と銀河系 ㋐恒星の性質と進化／地学基礎（2）変動する地球 ア（ｱ）地球の変遷 ㋐宇宙，太陽系と地球の誕生（太陽の誕生と太陽のエネルギー源）／中学校 第2分野（6）地球と宇宙 ア（ｲ）太陽系と恒星 ㋑惑星と恒星（発展）",
    canvas=STAGE,
    controls=slider("ms", "星の質量（太陽＝1）", 0, len(MASSES) - 1, MASSES.index(1), 1)
             + select("spd", "アニメの速さ", [("1", "ふつう"), ("0.5", "ゆっくり"), ("2", "はやい")])
             + select("ln", "補助の線", [("on", "半径が同じ線を表示する"), ("off", "表示しない")])
             + select("tri", "くらべる3つの星", [("0", "太陽の0.3倍・1倍・20倍"), ("1", "太陽の0.1倍・1倍・40倍"), ("2", "太陽の0.5倍・2倍・8倍"), ("3", "太陽の1倍・10倍・30倍")]),
    buttons=btn("b1", "■ 止める", True) + btn("b2", "⟲ はじめから") + btn("b3", "次の段階へ ⏭"),
    stats=stats([("s1", "いまの段階", True), ("s2", "誕生からの時間", False), ("s3", "表面温度・色", False),
                 ("s4", "光度（太陽＝1）", False), ("s5", "半径（太陽＝1）", False), ("s6", "主系列の寿命のめやす", False)]),
    legend="HR図の上の道すじは、節目の点をなめらかにつないだ模式図です。時間は段階ごとに縮め方を変えています（実際の年数は帯の下の数字）。寿命は「約100億年×質量÷光度」の近似。星の絵の大きさは縮めて、色は強調してかいています。①③は下の帯を、②はHR図を、指でなぞれます。",
    article=ARTICLE, faqs=FAQS,
    rel=[("hoshi-ugoki", "⭐", "星の1日・1年の動き（日周運動・年周運動・季節の星座）"), ("shuukihyou", "🧪", "さわれる周期表"),
         ("solar-system", "🪐", "太陽系シミュレーター"), ("black-hole", "🕳️", "ブラックホール 光の曲がり"),
         ("black-hole-ochiru", "🧑‍🚀", "ブラックホールに落ちたら")],
    js=JS))
