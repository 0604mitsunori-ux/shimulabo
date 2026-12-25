# -*- coding: utf-8 -*-
"""「日本の全員で増え鬼したら 3D」（リクエスト）のページを書き出す。
   python -X utf8 scripts/gen_zenin_fueoni.py  →  python -X utf8 scripts/_patch_fig3d.py zenin-fueoni
   計算 = sims/zenin-fueoni/calc.js（本文の表も、同じ計算を node で動かして作る）
   画面の数字 = ui.js ／ 3D = view3d.js（jpmap.js・world.js・town.js） ／ 解説の図 = figs.js"""
import hashlib, html as H, io, json, os, subprocess
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "zenin-fueoni"
D = os.path.join(ROOT, "sims", SLUG)
NAME = "日本の全員で増え鬼したら 3D"
CAT = "ふしぎ・現象"
REQ = ["日本人口全員で増え鬼してその中のひとりとして逃げるゲーム", "世界人口全員で増え鬼してその中のひとりとして逃げるゲーム"]   # 読者のリクエスト（原文のまま）


# ───── 表の数字は、ページと同じ計算から ─────
def numbers():
    t = os.path.join(ROOT, "_analysis", "simcheck", SLUG, "gen"); os.makedirs(t, exist_ok=True)
    for n in ("grid", "wgrid"):
        open(os.path.join(t, n + ".bin"), "wb").write(Image.open(os.path.join(D, n + ".webp")).convert("RGBA").tobytes())
    js = r"""
import fs from 'fs'; import { pathToFileURL as U } from 'url'; const [,, D, T] = process.argv, I = f => import(U(D + '/' + f));
const C = await I('calc.js'), { JP } = await I('data.js'), { WD } = await I('wdata.js'), px = f => fs.readFileSync(T + '/' + f), J = new C.Japan(JP, px('grid.bin')), W = new C.World(WD, px('wgrid.bin')), out = { jt: J.total, wt: W.total, set: C.SET, way: C.WAYS, jp: {}, wd: {}, pref: {}, hide: {}, nat: {}, rate: {}, dj: C.dbl(J.total), dw: C.dbl(W.total) };
const one = R => ({ t1: C.fmtT(R.t1), half: C.fmtT(R.half), t99: C.fmtT(R.t99), last: C.fmtT(R.last), h1: C.fmtN(R.caught(1)), lastH: R.last, halfH: R.half, t99H: R.t99 });
for (const w of ['walk', 'run', 'bike', 'train']) { const R = await J.run({ from: 13, me: 27, way: w, T: 1, hide: 'town' }, 1); out.jp[w] = one(R); out.pref[w] = Object.fromEntries(J.P.map(p => [p.name, C.fmtT(J.mine(R, { me: p.i, way: w, T: 1, hide: 'town' }).t)])); out.hide[w] = [13, 27, 20, 1, 47].map(i => [J.P[i - 1].name, ...['town', 'mount', 'isle'].map(h => { const m = J.mine(R, { me: i, way: w, T: 1, hide: h }); return [m.place, C.fmtT(m.t)]; })]);
  const Q = await W.run({ from: 2, me: 1, way: w, T: 1, hide: 'town' }, 1); out.wd[w] = one(Q); out.nat[w] = Object.fromEntries(W.P.filter(p => p.land).map(p => [p.name, C.fmtT(W.mine(Q, { me: p.i, way: w, T: 1, hide: 'town' }).t)])); }
for (const p of J.P) out.rate[p.name] = [p.rho, C.rate(p.rho, 8, 1)]; out.rate['山のおく'] = [C.SET.mt, C.rate(C.SET.mt, 4, 1)]; console.log(JSON.stringify(out));
"""
    f = os.path.join(t, "n.mjs"); io.open(f, "w", encoding="utf-8").write(js)
    r = subprocess.run(["node", f, D.replace("\\", "/"), t.replace("\\", "/")], capture_output=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


N = numbers(); W_ = N["way"]; S_ = N["set"]
assert N["jt"] == 122973000 and N["dj"] == [27, 134217728] and N["dw"] == [33, 8589934592]
def a(url, t=None): return f'<a href="{url}" target="_blank" rel="noopener">{t or url}</a>'
def esc(s): return H.escape(s, quote=True)
def g(n): return f"{N['rate'][n][1]:.1f}".rstrip("0").rstrip(".") + "人"
def rho(n): return f"約{N['rate'][n][0]:,.0f}人"


TITLE = "日本の全員で増え鬼したら 3D｜鬼が自分の所に来るのは何時間後？世界83億人版も｜シミュラボ"
DESC = ("日本の約1億2297万人が全員で増え鬼をしたら？1人の鬼から始まって、赤い光が夜の日本列島に広がるようすを3Dで見られる無料シミュレーター。"
        "鬼が始まる県・自分のいる県・走る速さを選ぶと、自分がつかまる時間、最後の1人までの時間、鬼の数のグラフを計算します。世界の約83億人版もあります。")
OG_T = "日本の全員で増え鬼したら\nあなたの番は何時間後？"
OG_D = "1人の鬼から始まって、赤い光が日本じゅうに広がる3D。自分がつかまる時間を計算できます。世界の約83億人版も。"
LEAD = "鬼は、東京の1人だけ。タッチされた人も鬼になります。<b>あなたの所に来るのは、何時間後でしょう？</b>「スタート」を押すと、赤い光が日本じゅうに広がっていきます。"
NOTE = "人口は公式の統計です。鬼の速さ・つかまえる時間・見つけやすさ・電車や船の速さは、本物を測った値ではなく<b>「設定（めやす）」</b>です。計算のしかたは下の解説にぜんぶ書きました。"
U = dict(
    pop="https://www.e-stat.go.jp/stat-search/files?page=1&layout=datalist&lid=000001495006",
    new="https://www.stat.go.jp/data/jinsui/new.html",
    men="https://www.gsi.go.jp/KOKUJYOHO/MENCHO/backnumber/GSI-menseki20261001.pdf",
    wpp="https://population.un.org/wpp/", dp="https://population.un.org/dataportal/",
    ter="https://registry.opendata.aws/terrain-tiles/",
)
J_, WD_ = N["jp"], N["wd"]
FAQ = [
    ("日本の全員で増え鬼をしたら、何時間で終わりますか？", f"鬼が東京の1人から始まり、休まず走り続ける設定では、全体の半分が鬼になるまで約{J_['run']['half']}、最後の1人まで約{J_['run']['last']}です。電車や飛行機も使うと、半分まで約{J_['train']['half']}、最後の1人まで約{J_['train']['last']}になります。"),
    ("鬼は何回「倍」になると、日本の人口をこえますか？", "27回です。1人から始めて2倍を27回くり返すと134,217,728人になり、日本の約1億2297万人をこえます。世界の約83億人は、33回でこえます（8,589,934,592人）。"),
    ("最初の1時間で、鬼は何人になりますか？", f"東京の町で走る設定なら、約{J_['run']['h1']}です。鬼1人が1時間に約{g('東京都')}つかまえる計算で、はじめは40秒あまりで2倍になります。まわりの人をほとんどつかまえると、となりの町まで走る時間がかかるので、倍々より少しゆっくりになります。"),
    ("いちばん長く逃げられるのは、どこですか？", "鬼が始まった県から遠く、人がまばらな所です。同じ県なら、町にいるより、山のおくへ行くほうが長く逃げられます。ページの「長く逃げられる県」の表は、設定に合わせて変わります。小さな島は、鬼が電車や飛行機を使うなら有利ですが、走る鬼には船のほうが速いので、先に着かれることもあります。"),
    ("どうして最後の数人が、いちばん長くかかるのですか？", "鬼がどれだけ多くても、のこった人のいる所まで行く時間はちぢまないからです。それに、人がまばらになるほど、次の1人を見つけるのに時間がかかります。"),
    ("この計算は、本当に起こることを表していますか？", "いいえ。寝る・食べる・信号を待つ・家にかくれる、といったことは入れていません。県の中の混みぐあいも平均でまとめています。「ふえ方の形」と「移動の時間」を楽しく調べるための計算です。"),
]
for q, t in FAQ: assert "<" not in t
REL = [("onigokko-game", "👹", "おにごっこゲーム"), ("uwasa-kakusan", "🗣️", "噂が全員に届くまでシミュレーター"), ("zenin-namae-shiru", "🧑‍🤝‍🧑", "日本の全員が全員の名前を知るには？"), ("jinko-pyramid", "👥", "日本の人口ピラミッド 動く年表"), ("densha-komiguai", "🚃", "電車の混み具合シミュレーター"), ("sekai-isshu", "🗺️", "世界一周シミュレーター")]

wn = {"walk": f"歩く（時速{W_['walk']['v']}km）", "run": f"走る（時速{W_['run']['v']}km）", "bike": f"自転車（時速{W_['bike']['v']}km）", "train": "走る＋電車・飛行機"}
tb = lambda X: "".join(f"<tr><td>{wn[w]}</td><td>約{X[w]['half']}</td><td>約{X[w]['t99']}</td><td><b>約{X[w]['last']}</b></td></tr>" for w in wn)
PF = ["神奈川県", "愛知県", "大阪府", "広島県", "福岡県", "宮城県", "北海道", "新潟県", "高知県", "沖縄県"]
tp = "".join(f"<tr><td>{p}の町</td><td>約{N['pref']['run'][p]}</td><td>約{N['pref']['bike'][p]}</td><td><b>約{N['pref']['train'][p]}</b></td></tr>" for p in PF)
RT = ["東京都", "大阪府", "福岡県", "長野県", "北海道", "山のおく"]
tr = "".join(f"<tr><td>{p}{'（設定・走りにくい）' if p == '山のおく' else '（平均）'}</td><td>{rho(p)}</td><td><b>約{g(p)}</b></td></tr>" for p in RT)
NT = ["韓国", "中国", "インド", "アメリカ", "イギリス", "ブラジル", "オーストラリア", "ケニア"]
tn = "".join(f"<tr><td>{p}の町</td><td>約{N['nat']['run'][p]}</td><td><b>約{N['nat']['train'][p]}</b></td></tr>" for p in NT)
tw = lambda h, rows: f'<div class="tbl-scroll"><table class="seo-table"><thead><tr>{"".join(f"<th>{x}</th>" for x in h)}</tr></thead><tbody>{rows}</tbody></table></div>'

ARTICLE = f"""
    <h2>日本の全員で増え鬼をしたら、終わるのは何日後？</h2>
    <p>日本の人口は<b>1億2297万3千人</b>（総務省統計局の人口推計、2025年10月1日）。この全員で増え鬼をして、鬼が<b>東京の1人</b>から始まるとします。だれも休まずに動き続けると、時間はこうなります。</p>
    {tw(["鬼の動き方", "半分が鬼", "99%が鬼", "最後の1人"], tb(J_))}
    <p>走るだけの鬼なら、最後の1人まで約{J_['run']['last']}。電車と飛行機を使ってよいことにすると、約{J_['train']['last']}で終わります。面白いのは、どの動き方でも<b>最後の1%に、とても長い時間がかかる</b>ことです。</p>
    <h3>東京から始まった鬼が、あなたの町に来るまで</h3>
    {tw(["あなたのいる所", "走る", "自転車", "電車・飛行機も"], tp)}

    <h2>鬼は倍々でふえる。たった27回で、日本の人口をこえる</h2>
    <p>増え鬼では、つかまえた人も次の鬼になります。1人が2人、2人が4人、4人が8人。この「倍」を10回くり返すと1,024人、20回で約105万人、<b>27回で134,217,728人</b>になり、日本の全員をこえます。世界の約83億人でも、<b>33回</b>（8,589,934,592人）で足ります。</p>
    <p>27回目の1回だけで、およそ6,700万人もふえる計算です。はじめの10回と、さいごの1回は、同じ「倍」でも、ふえる人数がまるでちがいます。</p>
    <p>東京の町で走る設定なら、鬼1人は1時間に約{g('東京都')}つかまえます。これは<b>40秒あまりで2倍</b>になる速さです。もし日本の全員が1つの場所にぎゅっと集まっていたら、20分ほどで終わってしまいます。本当に時間がかかるのは、つかまえることよりも<b>遠くの町まで行くこと</b>なのです。</p>

    <h2>はじめはゆっくり、中ほどで一気、最後はまたゆっくり</h2>
    <p>1つの広場や町の中だけで数えると、鬼の数のグラフは、ローマ字の「S」を引きのばしたような形になります。はじめは鬼が少ないので、ふえる人数も少ない。中ほどは、<b>鬼も、逃げている人も多い</b>ので、一気にふえます。最後は鬼だらけでも、<b>つかまえる相手がもういない</b>ので、ふえ方がゆっくりにもどります。</p>
    <p>「街のひろば」では、150人を1人ずつ本当に走らせています。くじ引きや、できあがった曲線は使っていません。それでも、鬼の数のグラフは同じようなSの形になります。何回か見くらべてみてください。</p>
    <p>では日本全体のグラフは？ 町ごとに始まる時間がちがうので、<b>小さなSが、町から町へ順番に重なった形</b>になります。上のグラフがきれいなSではなく、だんだんになっているのは、鬼が次の大きな町に着くたびに、そこでまた一気にふえるからです。

    <h2>混んだ街と、山のおく。つかまりやすさはどれくらいちがう？</h2>
    <p>まわりに人が多いほど、鬼は次の1人をすぐに見つけられます。鬼1人が1時間につかまえる人数を、走る設定で比べました。</p>
    {tw(["場所", "1km²の人数", "鬼1人が1時間に"], tr)}
    <p>東京で約{g('東京都')}つかまえるあいだに、山のおくでは約{g('山のおく')}です。だから山へ逃げると、鬼が来てからも長く逃げられます。ただし鬼が<b>来るまで</b>の時間は、まわりの町とそれほど変わりません。</p>
    <p>小さな島は、鬼の動き方しだいです。電車や飛行機を使う鬼なら、<b>船を待つ時間が味方になります</b>。でも走るだけの鬼には、時速25kmの船のほうが速いので、陸の遠い町より先に、島へ着いてしまうことがあります。</p>

    <h2>世界の約83億人なら？ むずかしいのは海</h2>
    <p>世界の人口は<b>83億67万8,396人</b>（国連の推計、2026年7月1日）。日本の1人から始めると、こうなります。</p>
    {tw(["鬼の動き方", "半分が鬼", "99%が鬼", "最後の1人"], tb(WD_))}
    {tw(["あなたのいる所", "走る（海は船）", "電車・飛行機も"], tn)}
    <p>走る鬼は、海をわたる船を待ち、大陸のはしからはしまで走ることになります。飛行機が使えると、鬼は大きな空港のある街へ先に飛び、そこからまた広がります。3Dの地球で、はなれた街がぽつぽつ赤くなるのは、そのためです。</p>

    <h2>計算のしくみ：使っている式</h2>
    <p>日本は約3.1kmから4.4km四方、世界は緯度・経度1度の小さなますに分け、ますごとに次の3つを計算しています。</p>
    <h3>① 鬼1人が1時間につかまえる人数</h3>
    <p class="zf-eq">1時間につかまえる人数 ＝ 1 ÷（つかまえる時間 ＋ 次の人を見つける時間）<br>次の人を見つける時間 ＝ 1 ÷（見つけられるはば {S_['see20m'] if 'see20m' in S_ else S_['see']}m × 鬼の速さ × 1km²の人数）</p>
    <p>東京で走る場合は、つかまえる時間1分と、見つける時間 約3.5秒で、1時間に約{g('東京都')}です。混んだ街では「つかまえる時間」が、人のまばらな所では「見つける時間」が、ほとんどを決めます。</p>
    <h3>② 鬼がふえるようす</h3>
    <p class="zf-eq">1時間にふえる鬼 ＝ 鬼の数 × ①の人数 ×（まだ逃げている人 ÷ ますの全員）</p>
    <p>逃げている人の割合が減ると、ふえ方も減ります。人数がふえて頭打ちになるようすを表す、「ロジスティック式」と同じ形です。</p>
    <h3>③ 鬼がそのますに着く時間</h3>
    <p>始まりの町から、歩ける道・線路・船・飛行機をつないで、いちばん早く着く道をさがします。着いた1人から、②の計算が始まります。海は、船でわたります（関門トンネルの人の道と、しまなみ海道は、自分の足でわたれます）。</p>
    {tw(["設定（めやす）", "日本", "世界"], f"<tr><td>まっすぐ進めない分</td><td>道の速さは半分</td><td>道の速さは半分</td></tr><tr><td>船</td><td>時速{S_['ship']}km・待ち{S_['shipWait']}時間</td><td>時速{S_['wShip']}km・待ち{S_['wShipWait']}時間</td></tr><tr><td>電車・新幹線</td><td>時速{S_['train']}km・{S_['shin']}km</td><td>陸の移動 時速{S_['wLand']}km</td></tr><tr><td>飛行機</td><td>時速{S_['air']}km・待ち{S_['airWait']}時間</td><td>時速{S_['wAir']}km・待ち{S_['wAirWait']}時間</td></tr><tr><td>山のおく</td><td>1km²に{S_['mt']}人・速さ半分</td><td>同じ</td></tr><tr><td>小さな島</td><td>1,000人・1km²に{S_['isRho']}人</td><td>同じ</td></tr>")}
    <h3>この計算に入れていないこと</h3>
    <ul>
      <li>寝る・食べる・つかれる。そのため「1日8時間だけ遊ぶなら」の日数も、いっしょに出しています</li>
      <li>家や建物にかくれること、鬼から遠くへ逃げ続けること</li>
      <li>同じ県の中での、混みぐあいのちがい（県の平均を使っています。光の粒の場所は、大きな町と地形から作っためやすです）</li>
    </ul>

    <h2>本当に増え鬼で遊ぶときは</h2>
    <p>車の来ない広い場所を選び、遊ぶはんいを先に決めておきます。タッチは、手のひらで肩や背中に軽く。このひろばのように、<b>ぼうしの色を変える</b>と、だれが鬼かひと目で分かります。</p>
"""

REFS = [
    f"総務省統計局「人口推計」第2表 都道府県別人口（2025年10月1日現在、2026年11月20日公表。全国1億2297万3千人）{a(U['pop'])}",
    f"総務省統計局「人口推計（月ごとの概算値）」（2026年12月1日現在、1億2239万人）{a(U['new'])}",
    f"国土地理院「令和8年全国都道府県市区町村別面積調（10月1日時点）」（全国377,973.44km²。東京都2,199.94km²）{a(U['men'])}",
    f"United Nations, World Population Prospects 2024（2026年7月1日の推計、中位。世界8,300,678,396人）{a(U['wpp'])} ／ 国ごとの人口と人口密度 {a(U['dp'])}",
    f"日本の地形：Terrain Tiles（AWS Open Data。もとのデータは ETOPO1・SRTM・GMTED2010 ほか）{a(U['ter'])}。世界の地図は、海岸線をかんたんにした自作の略図です",
]

STYLE = r"""
<style>
.uc-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#eaf6f3;border:1.5px solid #9fd0c4;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}.uc-req b{color:#0b5a4c;font-size:12.5px;white-space:nowrap}.uc-req q{quotes:"「" "」";font-weight:700;color:var(--ink);font-size:14px}
[hidden]{display:none!important}
.zf{--r:#d2261c;--b:#1268b3;--n:#12203c;width:min(1240px,96vw);margin:0 0 0 calc(50% - min(620px,48vw))}
.zf button,.zf select{font:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}
.zf-tabs{scroll-margin-top:72px;display:grid;grid-template-columns:repeat(3,1fr);gap:7px;margin-bottom:9px}.zf-tabs button{border:1.5px solid var(--line);border-radius:14px;background:#fff;color:var(--ink);font-weight:800;font-size:15px;min-height:52px;line-height:1.3;padding:5px 6px}.zf-tabs small{display:block;font-size:12px;font-weight:700;color:var(--ink-2)}.zf-tabs button[aria-pressed=true]{background:var(--n);border-color:var(--n);color:#fff}.zf-tabs button[aria-pressed=true] small{color:#c9d4ea}
.zf-st{position:relative}#view3d{height:min(76vh,690px);background:#050a18;scroll-margin-top:72px}
.zf-hud{position:absolute;left:14px;top:14px;z-index:3;pointer-events:none;color:#fff;background:rgba(6,11,26,.62);border-radius:16px;padding:10px 15px 12px;width:252px;-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px)}.zf-hud .t{display:block;font-size:15px;font-weight:800;line-height:1.3;color:#cfdcf6;font-variant-numeric:tabular-nums}.zf-hud .n{display:flex;align-items:baseline;gap:7px;margin-top:2px;white-space:nowrap}.zf-hud .n i{flex:none;width:11px;height:11px;border-radius:50%;background:#ff4a38;box-shadow:0 0 10px #ff4a38}.zf-hud .n span{font-size:13px;font-weight:800}.zf-hud .n b{font-size:25px;line-height:1.2;font-variant-numeric:tabular-nums;letter-spacing:-.01em}.zf-hud .bar{height:7px;border-radius:9px;background:rgba(255,226,170,.38);overflow:hidden;margin:6px 0 5px}.zf-hud .bar i{display:block;height:100%;background:#ff4a38;border-radius:9px;min-width:2px}.zf-hud .l{display:flex;justify-content:space-between;gap:8px;font-size:12px;font-weight:700;color:#dbe4f6;font-variant-numeric:tabular-nums;white-space:nowrap}
.zf-msg{position:absolute;left:50%;bottom:92px;transform:translate(-50%,8px);z-index:4;width:max-content;max-width:calc(100% - 28px);background:rgba(255,255,255,.96);color:#1c2430;border-radius:99px;padding:10px 20px;font-size:15px;font-weight:800;line-height:1.5;opacity:0;pointer-events:none;transition:.3s;text-align:center;box-shadow:0 10px 26px rgba(4,8,20,.4)}.zf-msg.on{opacity:1;transform:translate(-50%,0)}
.zf-wait{position:absolute;inset:0;z-index:2;display:grid;place-items:center;color:#fff;font-weight:700;font-size:15px;pointer-events:none}
.zf-ctl{position:absolute;left:12px;right:12px;bottom:12px;z-index:4;display:flex;align-items:center;gap:10px}.zf-g{border:0;border-radius:99px;background:rgba(8,14,30,.66);color:#fff;font-weight:800;font-size:13.5px;min-height:46px;padding:0 16px;white-space:nowrap;-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px)}.zf-g:hover{background:rgba(8,14,30,.86)}.zf-g[aria-pressed=true]{background:#fff;color:var(--n)}
#zfPl{flex:none;border:0;border-radius:99px;background:var(--r);color:#fff;font-weight:800;font-size:16px;min-height:54px;min-width:128px;padding:0 22px 0 18px;box-shadow:0 6px 22px rgba(210,38,28,.45)}#zfPl::before{content:"";display:inline-block;border:7px solid transparent;border-left:12px solid #fff;border-right:0;margin-right:9px;vertical-align:-1px}#zfPl.pl::before{border:0;border-left:4px solid #fff;border-right:4px solid #fff;width:4px;height:14px;vertical-align:-2px}#zfPl:hover{background:#e23427}
.zf-sl{flex:1;min-width:60px;background:rgba(8,14,30,.6);border-radius:99px;padding:0 15px;height:46px;display:flex;align-items:center}.zf-sl input{width:100%;margin:0;accent-color:#ff4a38;height:40px;touch-action:pan-y}.zf-cam{display:flex;gap:6px}
.zf:not([data-mode=tw]) .o-tw,.zf[data-mode=tw] .o-mp{display:none!important}.zf[data-mode=tw] .zf-ctl{justify-content:flex-start}
.cine-l.me span{background:#0f6fc0;font-size:14px}.cine-l.me.red span{background:#d2261c}.cine-l.hot span{background:rgba(190,30,20,.85)}.cine-l.bare span{font-size:12.5px;opacity:.88}
.zf-set{display:grid;grid-template-columns:repeat(2,minmax(0,1fr)) minmax(0,1.5fr);gap:12px 16px;margin-top:12px;background:#fff;border:1.5px solid var(--line);border-radius:16px;padding:14px 16px 16px}.zf-set h2{grid-column:1/-1;font-size:16px;margin:0;display:flex;justify-content:space-between;align-items:center;gap:10px}.zf-set h2 button{border:1.5px solid var(--line);background:#fff;border-radius:99px;font-size:13px;font-weight:800;min-height:44px;padding:0 15px;color:var(--ink)}
.zf-f{min-width:0;border:0;padding:0;margin:0}.zf-f>label,.zf-f>legend{display:block;font-size:13.5px;font-weight:800;margin:0 0 5px;padding:0}.zf-f select{width:100%;min-height:48px;border:1.5px solid var(--line);border-radius:12px;background:#fff;color:var(--ink);font-size:16px;font-weight:700;padding:0 10px}.zf-sg{display:flex;gap:6px;flex-wrap:wrap}.zf-sg button{flex:1 1 auto;border:1.5px solid var(--line);border-radius:12px;background:#fff;color:var(--ink);font-weight:800;font-size:14px;min-height:48px;padding:4px 10px;line-height:1.25}.zf-sg button[aria-pressed=true]{background:var(--n);border-color:var(--n);color:#fff}.zf-w2{grid-column:span 2}.zf-tap{grid-column:1/-1;margin:0;font-size:13px;color:var(--ink-2);line-height:1.6}
#zfRes{margin-top:14px;transition:opacity .2s}#zfRes.busy{opacity:.45}
.zf-k{display:grid;grid-template-columns:1.35fr 1fr 1fr 1fr;gap:9px}.zf-k>div{background:#fff;border:1.5px solid var(--line);border-radius:14px;padding:11px 14px 12px;min-width:0}.zf-k span{display:block;font-size:13px;font-weight:700;color:var(--ink-2)}.zf-k b{display:block;font-size:23px;line-height:1.35;color:var(--n);font-variant-numeric:tabular-nums;letter-spacing:-.02em}.zf-k small{display:block;font-size:12.5px;font-weight:700;color:var(--ink-2);line-height:1.5}.zf-k .m{background:#0f3f73;border-color:#0f3f73}.zf-k .m span,.zf-k .m small{color:#d5e5f8}.zf-k .m b{color:#fff;font-size:31px;line-height:1.25}
.zf-why{margin-top:14px;background:#fff;border:1.5px solid var(--line);border-radius:14px;padding:13px 16px}.zf-why .bar{display:flex;height:16px;border-radius:8px;overflow:hidden;gap:2px;margin-bottom:8px}.zf-why .bar i{display:block;height:100%}.zf-why i.a{background:#2a78d6}.zf-why i.b{background:#e0713a}.zf-why p{margin:0;font-size:14.5px;line-height:1.85}.zf-why p i{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:3px;vertical-align:-1px}
.zf-two{display:grid;grid-template-columns:1.45fr 1fr;gap:22px;margin-top:18px}.zf h3{font-size:15.5px;margin:0 0 8px}.zf-c{width:100%;height:auto;display:block;touch-action:pan-y;cursor:pointer}.zf-c text{font-size:12.5px;fill:#5a6675;font-weight:700}.zf-c .g{stroke:#e3e8ee}.zf-c .ln{fill:none;stroke:#d2261c;stroke-width:3;stroke-linejoin:round}.zf-c .ar{fill:#d2261c;opacity:.10}.zf-c .v{font-size:13.5px;font-weight:800}.zf-c circle{stroke:#fff;stroke-width:2}.zf-c .me{fill:#1268b3}.zf-c .met{fill:#1268b3}.zf-c .hf,.zf-c .la{fill:#1c2430}.zf-c .hft,.zf-c .lat{fill:#1c2430}.zf-c .cu{stroke:#8a96a5;stroke-dasharray:3 4}.zf-c .cd{fill:#d2261c}
.zf-y{display:flex;gap:6px;margin:0 0 6px}.zf-y button{border:1.5px solid var(--line);background:#fff;border-radius:99px;font-size:13px;font-weight:800;min-height:44px;padding:0 14px;color:var(--ink)}.zf-y button[aria-pressed=true]{background:#e9eef6;border-color:#9fb2cf}
.zf-h{display:grid;gap:7px;margin:0}.zf-h button{display:grid;grid-template-columns:104px 1fr auto;align-items:center;gap:9px;width:100%;border:1.5px solid var(--line);border-radius:12px;background:#fff;color:var(--ink);min-height:50px;padding:5px 12px;text-align:left}.zf-h button.on{border-color:#1268b3;background:#eef5fc}.zf-h dt{font-weight:800;font-size:14px;line-height:1.3}.zf-h dt small{display:block;font-size:12px;color:var(--ink-2);font-weight:700}.zf-h dd{margin:0}.zf-h i{display:block;height:13px;border-radius:0 4px 4px 0;background:#2a78d6;transition:width .35s}.zf-h b{font-size:14px;font-variant-numeric:tabular-nums;white-space:nowrap}
.zf-rk{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:16px}.zf-rk h3{font-size:14px}.zf-rk ol{list-style:none;margin:0;padding:0;display:grid;gap:4px}.zf-rk li{display:flex;justify-content:space-between;align-items:center;gap:6px;font-size:13.5px;border-bottom:1px solid var(--line)}.zf-rk li button{border:0;background:none;color:#1257a0;font-weight:800;min-height:44px;padding:0;text-align:left}.zf-rk li.me{background:#eef5fc}.zf-rk b{font-variant-numeric:tabular-nums;white-space:nowrap}.zf-n{font-size:13.5px;line-height:1.7;color:var(--ink-2);margin:9px 0 0}
.zf-tw{margin-top:14px;background:#fff;border:1.5px solid var(--line);border-radius:16px;padding:15px 18px}.zf-tw p{margin:8px 0 0;font-size:14.5px;line-height:1.85}
.zf-eq{background:#eef3f8;border-radius:10px;padding:11px 14px;font-weight:700;text-align:center;line-height:1.95}.article h3{margin-top:1.4em}.article .seo-refs li{overflow-wrap:anywhere}
body.og{overflow:hidden}body.og #view3d{position:fixed!important;inset:0;z-index:99999;width:100vw!important;height:100vh!important;max-height:none!important;border-radius:0}body.og .zf-st{position:static}body.og .zf-st>:not(#view3d),body.og .cine-zoom,body.og .cine-l{display:none!important}
@media (max-width:900px){.zf-set{grid-template-columns:1fr 1fr}.zf-set .zf-w2{grid-column:1/-1}.zf-k{grid-template-columns:1fr 1fr 1fr}.zf-k .m{grid-column:1/-1}.zf-two{grid-template-columns:1fr}}
@media (max-width:640px){.zf-set fieldset.zf-f{grid-column:1/-1}#view3d{height:min(80vh,640px)}.zf-tabs button{font-size:14px;padding:5px 2px}.zf-hud{left:9px;top:9px;width:224px;padding:8px 12px 10px}.zf-hud .n b{font-size:21px}.zf-hud .l{font-size:12px;letter-spacing:-.03em}.zf-ctl{left:9px;right:9px;gap:7px;flex-wrap:wrap}.zf-cam{order:-1;flex:1 0 100%}.zf-g{padding:0 13px;font-size:13px}#zfPl{min-width:112px;font-size:15px;padding:0 16px 0 13px}.zf-msg{bottom:132px;font-size:14px;border-radius:18px}.zf-k{grid-template-columns:1fr 1fr}.zf-k>div:last-child{grid-column:1/-1}.zf-k b{font-size:20px}.zf-k .m b{font-size:28px}.zf-h button{grid-template-columns:88px 1fr auto}.zf-c text{font-size:16px}.zf-c .v{font-size:17px}.zf-tw{padding:13px 13px}}
@media (prefers-reduced-motion:reduce){.zf-msg,.zf-h i{transition:none}}
</style>
"""

BODY = """
  <section class="zf" id="zf" data-mode="jp" aria-label="全員で増え鬼のシミュレーター">
    <div class="zf-tabs"><button type="button" data-m="jp" aria-pressed="true">日本の全員<small>約1億2297万人</small></button><button type="button" data-m="wd" aria-pressed="false">世界の全員<small>約83億人</small></button><button type="button" data-m="tw" aria-pressed="false">街のひろば<small>150人を1人ずつ</small></button></div>
    <div class="zf-st">
      <div id="view3d" class="cine" role="img" aria-label="夜の日本列島の立体地図。人の数だけの光がともり、鬼になった人の光が赤く変わって広がっていく"><div class="load"><span id="zfLoad">夜の日本列島を用意しています…</span></div></div>
      <div class="zf-wait" id="zfWait" hidden></div>
      <div class="zf-hud"><span class="t" id="hT">スタート前</span><div class="n"><i></i><span>鬼</span><b id="hN">1人</b></div><div class="bar"><i id="hB"></i></div><div class="l"><span id="hL">まだ逃げている人</span><span id="hP"></span></div></div>
      <div class="zf-msg" id="zfMsg" role="status"></div>
      <div class="zf-ctl"><button type="button" id="zfPl">スタート</button><div class="zf-sl o-mp"><input type="range" id="zfS" min="0" max="1000" value="0" aria-label="時間を動かす"></div><div class="zf-cam"><button type="button" class="zf-g o-mp" data-cam="all">全体</button><button type="button" class="zf-g o-mp" data-cam="me">あなた</button><button type="button" class="zf-g o-tw" id="twF" aria-pressed="false">あなたを追う</button><button type="button" class="zf-g o-tw" id="twR">はじめから</button><button type="button" class="zf-g" id="zfSnd" aria-pressed="false">音</button></div></div>
    </div>
    <div class="zf-set o-mp">
      <h2>ルールをえらぶ<button type="button" id="zfRnd">おまかせ</button></h2>
      <div class="zf-f"><label for="zfFrom">鬼が始まる所</label><select id="zfFrom"></select></div>
      <div class="zf-f"><label for="zfMe">あなたのいる所</label><select id="zfMe"></select></div>
      <fieldset class="zf-f"><legend>あなたの逃げ方</legend><div class="zf-sg"><button type="button" data-hide="town" aria-pressed="true">町にいる</button><button type="button" data-hide="mount" aria-pressed="false">山のおくへ</button><button type="button" data-hide="isle" aria-pressed="false">小さな島へ</button></div></fieldset>
      <fieldset class="zf-f zf-w2"><legend>鬼の動き方</legend><div class="zf-sg"><button type="button" data-way="walk" aria-pressed="false">歩く</button><button type="button" data-way="run" aria-pressed="true">走る</button><button type="button" data-way="bike" aria-pressed="false">自転車</button><button type="button" data-way="train" aria-pressed="false">電車・飛行機も</button></div></fieldset>
      <fieldset class="zf-f"><legend>1人つかまえるのに</legend><div class="zf-sg"><button type="button" data-t="0.5" aria-pressed="false">30秒</button><button type="button" data-t="1" aria-pressed="true">1分</button><button type="button" data-t="5" aria-pressed="false">5分</button><button type="button" data-t="30" aria-pressed="false">30分</button></div></fieldset>
      <p class="zf-tap">3Dの地図をタップしても、あなたのいる<span class="w-jp">県</span><span class="w-wd" hidden>国</span>を変えられます。ドラッグで回転、右上の＋−で近づけます。</p>
    </div>
    <div id="zfRes" class="o-mp">
      <div class="zf-k"><div class="m"><span>あなたがつかまるまで</span><b id="rMe">−</b><small id="rMeS"></small></div><div><span>半分が鬼になる</span><b id="rHf">−</b><small id="rHfS"></small></div><div><span>99%が鬼になる</span><b id="r99">−</b><small id="r99S"></small></div><div><span>最後の1人まで</span><b id="rLa">−</b><small id="rLaS"></small></div></div>
      <div class="zf-why"><div class="bar" aria-hidden="true"><i class="a" id="wA"></i><i class="b" id="wB"></i></div><p id="wT"></p></div>
      <div class="zf-two">
        <div><h3>時間ごとの、鬼の数</h3><div class="zf-y"><button type="button" data-y="0" aria-pressed="true">ふつうの目もり</button><button type="button" data-y="1" aria-pressed="false">倍々が見える目もり</button></div><svg class="zf-c" id="zfG" viewBox="0 0 640 280" role="img" aria-label="よこが時間、たてが鬼の数の線のグラフ"></svg></div>
        <div><h3>逃げ方を変えると、つかまる時間は？</h3><dl class="zf-h" id="rH"></dl>
          <div class="zf-rk"><div><h3>長く逃げられる<span class="w-jp">県</span><span class="w-wd" hidden>国</span></h3><ol id="rL"></ol></div><div><h3>すぐにつかまる<span class="w-jp">県</span><span class="w-wd" hidden>国</span></h3><ol id="rS"></ol></div></div><p class="zf-n" id="rR"></p></div>
      </div>
    </div>
    <div class="zf-tw o-tw">
      <h3>ひろばの鬼の数（いま動いている150人を、そのまま数えたグラフ）</h3>
      <svg class="zf-c" id="twG" viewBox="0 0 640 204" role="img" aria-label="よこが秒、たてが鬼の数の線のグラフ"></svg>
      <p id="twT">「スタート」を押すと、1人の鬼から始まります。</p>
      <p>このひろばは42m×29m。150人がいると、<b>東京の平均の約19倍</b>の混みぐあいです。だから、あっという間に全員が鬼になります。</p>
    </div>
    <div class="share-row" style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:16px"><button type="button" class="btn btn-primary" id="shareBtn" style="width:auto">結果をシェアする</button><button type="button" class="btn" id="copyBtn" style="width:auto">文をコピー</button><span id="shareCount"></span></div>
  </section>
"""


def build():
    url = f"{BASE}/sims/{SLUG}/"
    og_t = OG_T.replace("\n", "")
    ld_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": url, "description": DESC, "applicationCategory": "EducationalApplication", "operatingSystem": "Any", "inLanguage": "ja", "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}}
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "ホーム", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": NAME, "item": url}]}
    ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": t}} for q, t in FAQ]}
    for s, _, _ in REL:
        assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンクのページがありません: {s}"
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{t}</dd>" for q, t in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    h = hashlib.md5()
    for f in ("ui.js", "view3d.js", "calc.js", "data.js", "jpmap.js", "town.js", "world.js", "wdata.js"):
        h.update(open(os.path.join(D, f), "rb").read())
    ver = h.hexdigest()[:8]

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
<link rel="stylesheet" href="../../assets/cine/cine.css">
<link rel="modulepreload" href="../../assets/three/three.module.js">
<link rel="preload" as="image" href="near.webp">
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
{STYLE}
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
    <h1>{esc(NAME)}</h1>
    <p class="uc-req"><b>💌 リクエストから生まれました</b>{"".join(f"<q>{esc(q)}</q>" for q in REQ)}</p>
    <p class="lead uc-lead">{LEAD}</p>
  </div>
{BODY}
  <p class="uc-note">{NOTE}</p>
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

<script type="module" src="ui.js?v={ver}"></script>
<script type="module" src="view3d.js?v={ver}"></script>
<script src="../../assets/share-counter.js?v=4"></script>
<script>ShareCounter.initSim({{ simId:'{SLUG}', badgeEl:document.getElementById('shareCount'), shareBtnIds:['shareBtn'] }});</script>
<script src="../../assets/lang-toggle.js?v=4"></script>
</body>
</html>
"""


if __name__ == "__main__":
    out = os.path.join(D, "index.html")
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out)
    if os.environ.get("ZF_SHOW"): print(json.dumps({k: N[k] for k in ("jp", "wd", "pref", "nat", "hide")}, ensure_ascii=False, indent=0))
