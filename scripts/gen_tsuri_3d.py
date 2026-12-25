# -*- coding: utf-8 -*-
"""「釣りシミュレーター 3D」（リクエスト）のページを書き出す。
   python -X utf8 scripts/gen_tsuri_3d.py  →  python -X utf8 scripts/_patch_fig3d.py tsuri-3d
   主役の3D = sims/tsuri-3d/view3d.js ほか。魚の来やすさ・引く力・道具の設定 = sims/tsuri-3d/data.js（本文の表もここから作る）
   解説の図 = sims/tsuri-3d/figs.js"""
import html as H, io, json, math, os, hashlib, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "tsuri-3d"
NAME = "釣りシミュレーター 3D"
CAT = "ふしぎ・現象"
REQ = "釣りシミュレーター"   # 読者のリクエスト（原文のまま）
TITLE = "釣りシミュレーター 3D｜ウキ釣りのやり方が、朝の湖でまるごと分かる。湖の主も｜シミュラボ"
DESC = ("朝もやの湖のさんばしで、えさを付ける・投げる・待つ・あわせる・やりとり・逃がすまで、本当の釣りの順番を体験できる無料の3Dシミュレーター。"
        "水の上と水の中を同時に見ながら、オイカワやコイなど6種類と、湖の主に会えます。糸の張りとさおの曲がりも計算しています。")
OG_T = "釣りって、どうやるの？ 3D\n水の中で、主が近づいてくる"
OG_D = "ウキがぴくぴく、まだ早い。朝の湖で、えさ付けから逃がすまで。水の上と水の中を、同時に見られます。"
LEAD = "朝の湖で、ウキ釣りを1匹ぶん体験できます。<b>ボタンは1つだけ</b>。ウキがぴくぴくしても、まだ待って。<b>しずんだら「あわせる」</b>です。"
NOTE = "魚の来やすさ・引く力・糸の強さなどは、本当の値ではなく<b>「設定（めやす）」</b>です。計算のしかたは、下の解説にぜんぶ書きました。"


def a(url, t=None): return f'<a href="{url}" target="_blank" rel="noopener">{t or url}</a>'
def esc(s): return H.escape(s, quote=True)


def js_obj(name):
    """data.js の「export const 名前 = {...};」を読む（書き方は JSON に近いので、少し直せば読める）"""
    s = io.open(os.path.join(ROOT, "sims", SLUG, "data.js"), encoding="utf-8").read()
    m = re.search(r"export const " + name + r" = (\{.*?\n?\});(?:\s|$)", s, re.S).group(1)
    m = m.replace("'", '"'); m = re.sub(r"([{,]\s*)(\w+):", r'\1"\2":', m); m = re.sub(r"([:\[,]\s*)(-?)\.(\d)", r"\1\g<2>0.\3", m); m = re.sub(r",(\s*[}\]])", r"\1", m)
    return json.loads(m)


BAIT, TANA, WHEN, PLACE, FISH, GEAR = (js_obj(k) for k in ("BAIT", "TANA", "WHEN", "PLACE", "FISH", "GEAR"))
FN = dict(oikawa="オイカワ", funa="ギンブナ", ugui="ウグイ", niji="ニジマス", koi="コイ", namazu="ナマズ", nushi="湖の主")

SAN = dict(neri="ねりえ", mimi="ミミズ", mushi="小さな虫")
best = lambda d, names, n=0.75: "・".join(names[k]["n"] if isinstance(names[k], dict) else names[k] for k, v in d.items() if v >= n * max(d.values()))

U = dict(
    koi="https://www.pref.kanagawa.jp/docs/a4y/images/koi.html", funa="https://www.pref.kanagawa.jp/docs/a4y/images/ginbuna.html", ugui="https://www.pref.kanagawa.jp/docs/a4y/images/ugui.html",
    oikawa="https://www.pref.kanagawa.jp/docs/a4y/images/oikawa.html", niji="https://www.pref.kanagawa.jp/docs/a4y/images/nijimasu.html", namazu="https://www.pref.ibaraki.jp/nourinsuisan/naisuishi/gyogancho/documents/059_namazu.pdf",
    koi2="https://www.pref.nagano.lg.jp/suisan/joho/sakanatachi/koi.html", fb="https://fishbase.se/summary/1450", arch="https://openstax.org/books/college-physics-2e/pages/11-7-archimedes-principle",
    canal="https://par.nsf.gov/servlets/purl/10077596", sao="https://www.jstage.jst.go.jp/article/jjspe1933/49/9/49_9_1195/_article/-char/ja", sokusen="https://utmsi.utexas.edu/science-and-the-sea/radio-program/fish-sense/", nioi="https://kaken.nii.ac.jp/ja/grant/KAKENHI-PROJECT-09771960/",
    yu="https://www.pref.hiroshima.lg.jp/soshiki/88/naisuimen-yugyo.html", yama="https://www.pref.yamanashi.jp/shokusui/07614155295.html", caa="https://www.caa.go.jp/policies/policy/consumer_safety/caution/caution_051",
    khv="https://www.pref.saitama.lg.jp/a0904/khv.html", gai="https://www.env.go.jp/nature/intro/2outline/iaslist.html",
)
FAQ = [
    ("ウキ釣りは、どうやって釣るのですか？", "えさを針に付けて投げ、ウキが動くのを待ちます。ウキがぴくぴくする間は、魚がつついているだけです。ウキが水にしずんだら竿を上げて、口に針をかけます。これを「あわせ」といいます。あとは糸を張ったまま、弱るまでゆっくり寄せます。"),
    ("ウキがぴくぴく動いたら、すぐ引いていいですか？", "このページのウキ釣りでは、まだ待ちます。小さなゆれは、えさをつついている合図です。早く引くと針が口に入っておらず、魚が逃げます。ウキがはっきりしずんだときが、あわせるときです。"),
    ("大きな魚がかかると、なぜ糸が切れるのですか？", f"魚の引く力が、糸の強さをこえるからです。このページでは、糸は約{GEAR['brk'] / 9.8:.1f}kgの重さをぶら下げた力で切れる設定です。強く引かれたら、ボタンをはなして糸を出し、さおの曲がりで力を受けます。"),
    ("湖の主は、どうすれば会えますか？", "「深い所」「底の近く」で、「ねりえ」か「ミミズ」を使うと来やすくなります。時間は朝か夕方です。3回つづけて同じ支度をすると、必ず来ます。「主をねらう」ボタンなら、いちどで支度ができます。"),
    ("子どもだけで釣りに行ってもいいですか？", "大人といっしょに行ってください。水辺ではライフジャケットを必ず着て、立ち入り禁止の場所やため池には入りません。川や湖によっては、遊漁券（釣りの券）も必要です。"),
    ("釣った魚を、別の川や湖に放してもいいですか？", "放してはいけません。もともといない魚がふえたり、病気が広がったりするからです。コイは、生きたままの持ち出しが禁止されている場所もあります。帰すなら、釣ったその場所で帰します。"),
]
REL = [("tsuri-chokin", "💰", "釣りをやめたらいくら貯まる？"), ("sakana-mure", "🐟", "魚の群れ"), ("bane-nobi", "🌀", "ばねののびと力"), ("teko-tsuriai", "⚖️", "てこのつり合い"), ("mizukiri-ishi", "🪨", "水切り 石は何回はねる？"), ("umi-mizuon", "🌊", "いま海、冷たい？水温チェッカー")]

ft = "".join(f"<tr><td>{FN[k]}</td><td>{best(f['bait'], BAIT)}</td><td>{best(f['tana'], TANA)}</td><td>{best(f['when'], WHEN)}</td><td>{best(f['place'], PLACE)}</td><td>約{f['F'] / 9.8:.1f}kg</td></tr>" for k, f in FISH.items())
kx = lambda x: GEAR["k"] * x + 6 * x * x

ARTICLE = f"""
    <h2>釣りは、どうやって釣る？（結論）</h2>
    <p>ウキ釣りは、この順番です。いちばん大事なのは、<b>ウキがしずむまで待つこと</b>と、<b>糸をずっと張っておくこと</b>です。</p>
    <ol>
      <li><b>えさを付ける</b>：針の先が、少し出るように付けます。</li>
      <li><b>投げる</b>：竿をふって、ウキを遠くへ飛ばします。おもりで、えさがしずみます。</li>
      <li><b>待つ</b>：ウキだけを見ます。</li>
      <li><b>つつく</b>：ウキがぴくぴくします。まだ引きません。</li>
      <li><b>あわせる</b>：ウキがしずんだら竿を上げて、口に針をかけます。</li>
      <li><b>やりとり</b>：走ったら糸を出し、休んだら巻きます。</li>
      <li><b>すくう</b>：弱ったら、あみですくいます。</li>
      <li><b>帰す</b>：大きさを見て、水の中でそっと放します。</li>
    </ol>

    <h2>ウキがぴくぴくしても、なぜ待つの？</h2>
    <p>魚は、えさをいきなり飲みこむとはかぎりません。口先でつついて、確かめることがあります。このとき引くと、針はまだ口の外です。</p>
    <p>えさを吸いこんで泳ぎだすと、糸が引かれて、ウキがすっとしずみます。<b>そのときが、あわせどきです</b>。おそすぎると、えさだけ取られます。このページでは、しずんでから約{GEAR['hook']:g}秒のあいだに引けば、針がかかる設定です。</p>

    <h2>ウキは、なぜ立って、なぜしずむ？</h2>
    <p>ウキが浮くのは、<b>押しのけた水の重さと同じ力で、水が押し上げる</b>からです。アルキメデスの原理といいます。</p>
    <p>体積10cm³、重さ3gのウキで計算してみます。全部しずめると、水10g分の力で押し上げられます。おもりと針とえさを6g付けると、全部で9g。つまり9cm³だけ水に入り、残りの1cm³が水の上に出ます。</p>
    <p>出ている所が少ないほど、小さな力でもしずみます。だから、細い先だけが出るようにおもりを合わせると、魚の小さな動きまで分かります。</p>

    <h2>さおが曲がると、なぜ糸が切れにくい？</h2>
    <p>さおは、大きなばねの役をしています。魚が急に走ると、さおが曲がって、その分だけ糸がのびたのと同じになります。</p>
    <p>このページの設定では、魚が50cm走ったとき、さおが曲がれば糸の張りは約{kx(.5) / 9.8 * 1000:.0f}g分です。曲がらない棒だったら、糸だけののび（設定：さおの10分の1ののびやすさ）で受けるので、約{150 * .5 / 9.8:.1f}kg分になり、糸は切れてしまいます。</p>
    <p>もう1つの守りが、リールの「ドラグ」です。引かれる力が決めた強さをこえると、糸がすべって出ていきます。ボタンをはなすのは、このドラグに任せることです。</p>

    <h2>魚は、どうやってえさを見つける？</h2>
    <p>魚には、<b>側線（そくせん）</b>という感覚があります。頭のまわりと、体の両横に線のようにならんだ、水の動きを感じる小さな器官です。中の細い毛が水の動きでゆれると、信号が体に伝わります。えさの動きも、人が岸を歩くゆれも、手がかりになります。</p>
    <p>においもよく分かります。ニジマスとサクラマスの研究では、アミノ酸のにおいに、鼻の神経が反応することが調べられています。コイは、口のわきのひげで、さわった感じと味を確かめます。泥ごと吸いこんで、食べられる物だけを分けて食べます。</p>

    <h2>このページで会える魚と、来やすい支度</h2>
    <p>来やすさは、えさ・たな（ウキからえさまでの深さ）・時間・場所のかけ算で決めています。表は、それぞれでとくに来やすいものです。</p>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>魚</th><th>えさ</th><th>たな</th><th>時間</th><th>場所</th><th>引く力（最大）</th></tr></thead><tbody>{ft}</tbody></table></div>
    <p>来やすさと引く力は、このページの設定（めやす）です。ナマズが夜に来やすいのは、本当に夜に動く魚だからです。オイカワは水面近くの虫も食べ、コイは底の近くでえさをさがします。</p>

    <h2>湖の主は、本当にいるの？</h2>
    <p>「主」は、その湖や池でいちばん大きく、長く生きた魚をそう呼んだものです。このページの主は、年をとったコイにしました。</p>
    <p>コイの記録は、最大で<b>全長129cm、重さ40.1kg、年れい38さい</b>です。寿命は20年くらいですが、70〜80年生きるものもいるといわれます。このページの主は106〜121cmで、記録をこえない大きさにしています。</p>

    <h2>計算のしかた（設定）</h2>
    <div class="tbl-scroll"><table class="seo-table"><tbody>
      <tr><th>糸の張り</th><td>さおと糸を1本のばねと考える。張り（N）＝{GEAR['k']:g}×のび（m）＋6×のび²</td></tr>
      <tr><th>糸が切れる力</th><td>{GEAR['brk']}N（約{GEAR['brk'] / 9.8:.1f}kg分）</td></tr>
      <tr><th>ドラグ（糸が出はじめる力）</th><td>{GEAR['drag']}N（約{GEAR['drag'] / 9.8:.1f}kg分）。ボタンをはなしている間だけはたらく</td></tr>
      <tr><th>巻く速さ</th><td>最大で1秒に{GEAR['reel'] * 100:.0f}cm。強く引かれるほどおそくなり、{GEAR['stall']}Nで巻けなくなる</td></tr>
      <tr><th>針が外れるとき</th><td>糸のゆるみが、合計で約{GEAR['slack']:g}秒つづいたとき</td></tr>
      <tr><th>さおの曲がり</th><td>長さ3m。先が細くてやわらかい棒を40に分け、「曲がりぐあい＝力のモーメント÷曲がりにくさ」を根もとから足して形を出す</td></tr>
      <tr><th>魚のつかれ</th><td>時間と、糸の張りの強さでへる。大きい魚ほど、つかれるまで長い</td></tr>
    </tbody></table></div>
    <p>本当の釣りの待ち時間は、もっと長いのがふつうです。ここでは数秒〜十数秒に縮めました。針を外す作業は、絵では省いています。</p>

    <h2>本当に釣りに行く前に</h2>
    <ul>
      <li><b>大人といっしょに</b>。子どもから目をはなさず、手の届く所にいます。</li>
      <li><b>ライフジャケットを必ず着る</b>。すべりにくい、かかとのある履物をはきます。</li>
      <li><b>立ち入り禁止の場所や、ため池に入らない</b>。釣りでため池に落ちて、亡くなった事故があります。</li>
      <li><b>遊漁券と期間を確かめる</b>。川や湖では、漁協が遊漁料や期間のきまりを作っている所があります。山梨県では「コイは17cm以下をとってはいけない」のように、大きさや期間のきまりもあります。</li>
      <li><b>釣った魚を、よその水に放さない</b>。ニジマスは北アメリカなどから来た魚で、国のリストでは「逸出に注意し、放流しないこと」とされています。コイは病気を広げないため、生きたままの持ち出しが禁止の場所もあります。</li>
    </ul>
"""
REFS = [
    f"神奈川県「魚の図鑑」コイ {a(U['koi'])} ／ ギンブナ {a(U['funa'])} ／ ウグイ {a(U['ugui'])} ／ オイカワ {a(U['oikawa'])} ／ ニジマス（1877年に卵が来たこと・大きさ）{a(U['niji'])}",
    f"茨城県水産試験場内水面支場「いばらき魚顔帳」ナマズ（夜行性・水草の多い所・全長60cm）{a(U['namazu'])}",
    f"長野県水産試験場「コイ」（ひげの味覚・えさの食べ方・寿命）{a(U['koi2'])}",
    f"FishBase, Cyprinus carpio（最大全長129cm・40.1kg・38歳）{a(U['fb'])}",
    f"OpenStax, College Physics 2e, 11.7 Archimedes' Principle（浮く力）{a(U['arch'])}",
    f"松村志真秀・神保泰雄「釣りざおの力学的特性と機能に関する研究」精密機械 49巻9号（1983）（先に力がかかった、さおの大きな曲がりの計算）{a(U['sao'])}",
    f"テキサス大学 海洋科学研究所「Fish Sense」（側線のしくみ）{a(U['sokusen'])}",
    f"Haehnel-Taguchi, Akanyeti & Liao (2018), Integrative and Comparative Biology（側線のくだ・あな・ゼリー・毛のしくみ）{a(U['canal'])}",
    f"科研費 09771960（ニジマス・サクラマスの、アミノ酸のにおいへの反応）{a(U['nioi'])}",
    f"消費者庁「外出先での子どもの水の事故に御注意ください！」（ライフジャケット・ため池・履物）{a(U['caa'])}",
    f"広島県「漁業権内での遊漁について」（遊漁規則・遊漁料・承認証・期間）{a(U['yu'])} ／ 山梨県「禁止期間・全長制限」{a(U['yama'])}",
    f"環境省・農林水産省「生態系被害防止外来種リスト」魚類（ニジマスは産業管理外来種。逸出に注意し、放流しないこと）{a(U['gai'])}",
    f"埼玉県「コイヘルペスウイルス病」（生きたコイの持ち出し禁止）{a(U['khv'])}",
]

STYLE = r"""
<style>
.uc-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#eaf6f3;border:1.5px solid #9fd0c4;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}.uc-req b{color:#0b5a4c;font-size:12.5px;white-space:nowrap}.uc-req q{quotes:"「" "」";font-weight:700;color:var(--ink);font-size:14px}
[hidden]{display:none!important}
.ts{--g:#0f3b36;--r:#e2401f;width:min(1240px,96vw);margin:0 0 0 calc(50% - min(620px,48vw));display:grid;grid-template-columns:minmax(0,1fr) 288px;gap:14px;align-items:start}
.ts button{font:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}
.ts-st{position:relative;min-width:0}#view3d{height:min(80vh,720px);scroll-margin-top:66px}
.ts-steps{position:absolute;left:12px;right:12px;top:12px;z-index:3;display:grid;grid-template-columns:repeat(8,1fr);gap:4px;margin:0;padding:0;list-style:none;pointer-events:none}.ts-steps li{font-size:11.5px;font-weight:800;color:rgba(255,255,255,.72);text-align:center;padding-top:8px;position:relative;white-space:nowrap;text-shadow:0 1px 4px rgba(0,0,0,.75)}.ts-steps li::before{content:"";position:absolute;left:0;right:0;top:0;height:4px;border-radius:9px;background:rgba(255,255,255,.3)}.ts-steps li.done::before{background:#bfe9d6}.ts-steps li.on{color:#fff}.ts-steps li.on::before{background:#ffcf4a}
.ts-say{position:absolute;left:50%;top:50px;transform:translate(-50%,-6px);z-index:5;width:max-content;max-width:calc(100% - 28px);background:rgba(8,24,24,.74);color:#fff;border-radius:16px;padding:9px 18px;font-size:16px;font-weight:700;line-height:1.5;text-align:center;opacity:0;pointer-events:none;transition:opacity .25s;-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}.ts-say.lf{left:12px;transform:translate(0,-6px);text-align:left;max-width:42%}.ts-say.lf.on{transform:translate(0,0)}.cine-l.es span{font-size:12px;opacity:.9}.ts-say.on{opacity:1;transform:translate(-50%,0)}.ts-say b{color:#ffd977}.ts-say.hot{background:var(--r);font-size:21px}.ts-say.hot b{color:#fff}.ts-say.bad{background:#7c1d0e}.ts-say.boss{background:rgba(4,12,16,.82);font-size:18px;letter-spacing:.06em}
.ts-bt{position:absolute;left:12px;right:12px;bottom:14px;z-index:4;display:grid;grid-template-columns:1fr auto 1fr;align-items:end;gap:10px;pointer-events:none}.ts-bt>*{pointer-events:auto}.ts-mid{display:grid;justify-items:center;gap:9px}
.ts-btn{border:0;border-radius:99px;min-width:250px;min-height:68px;padding:8px 34px;background:#fff;color:#0f3b36!important;font-weight:900!important;font-size:21px!important;line-height:1.25;box-shadow:0 10px 30px rgba(0,20,20,.38);touch-action:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;transition:transform .08s,background .2s}.ts-btn small{display:block;font-size:12.5px;font-weight:700;opacity:.75}.ts-btn.dn{transform:scale(.96);background:#ffe9a8}.ts-btn.dim{background:rgba(255,255,255,.78)}.ts-btn.hot{background:var(--r);color:#fff!important;font-size:25px!important;animation:tsp .42s infinite alternate}.ts-btn:disabled{background:rgba(255,255,255,.4);cursor:default;box-shadow:none}@keyframes tsp{to{transform:scale(1.06)}}
.ts-l{justify-self:start;display:grid;gap:7px;justify-items:start}.ts-rr{justify-self:end}.ts-s{border:0;border-radius:99px;background:rgba(8,24,24,.62);color:#fff;font-weight:800!important;font-size:13px!important;min-height:44px;padding:0 15px;-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);white-space:nowrap}.ts-s:hover{background:rgba(8,24,24,.84)}.ts-s[aria-pressed=true]{background:#ffcf4a;color:#3a2400}.ts-s b{color:#ffd977;margin-left:4px}
.ts-g{width:min(390px,calc(100vw - 40px));background:rgba(8,24,24,.74);color:#fff;border-radius:16px;padding:8px 14px 10px;-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}.ts-g p{margin:0 0 5px;display:flex;justify-content:space-between;align-items:baseline;font-size:12.5px;font-weight:700}.ts-g p b{font-size:19px;font-variant-numeric:tabular-nums}.ts-g.red p b{color:#ff9a80}.ts-gb{position:relative;height:16px;border-radius:9px;background:linear-gradient(90deg,#5c7f94 0 3%,#3fb58a 9% 52%,#e8c23c 62%,#e2401f 76% 100%)}.ts-gb i{position:absolute;top:-5px;width:6px;height:26px;margin-left:-3px;border-radius:4px;background:#fff;box-shadow:0 0 0 2px #0a2220}.ts-gt{display:flex;justify-content:space-between;font-size:11.5px;font-weight:700;margin:5px 0 0;opacity:.92}.ts-gs{display:grid;grid-template-columns:auto 1fr auto;gap:8px;align-items:center;font-size:12px;font-weight:700;margin-top:6px}.ts-gs span{height:7px;border-radius:9px;background:rgba(255,255,255,.2);overflow:hidden}.ts-gs span i{display:block;height:100%;background:#9ad8ff;border-radius:9px}.ts-gs em{font-style:normal;font-variant-numeric:tabular-nums}
.ts-card{position:absolute;left:14px;top:58px;z-index:5;width:min(300px,calc(100% - 28px));background:rgba(255,255,255,.96);color:#17302d;border-radius:18px;padding:12px 16px 13px;box-shadow:0 14px 40px rgba(0,20,20,.35)}.ts-card p{margin:0;font-weight:900;font-size:17px;display:flex;align-items:baseline;flex-wrap:wrap;gap:8px}.ts-card p b{font-size:33px;line-height:1.1;color:var(--g);font-variant-numeric:tabular-nums;margin-left:auto}.ts-card small{font-size:15px;margin-left:2px}.ts-card em{font-style:normal;background:#ffcf4a;color:#3a2400;border-radius:9px;font-size:11.5px;padding:2px 8px}.ts-card span{display:block;font-size:13px;line-height:1.6;margin-top:5px}
.ts-side{display:flex;flex-direction:column;gap:11px;min-width:0}.ts-op h2{font-size:13.5px;margin:0 0 5px;color:var(--ink)}.ts-op div{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}.ts-op .w4{grid-template-columns:repeat(4,1fr)}.ts-op button{border:1.5px solid var(--line);border-radius:12px;background:#fff;color:var(--ink);font-weight:800;font-size:13px;min-height:46px;padding:4px 3px;line-height:1.3}.ts-op button[aria-pressed=true]{background:var(--g);border-color:var(--g);color:#fff}.ts-op button:disabled{opacity:.5;cursor:default}
.ts-od{background:#fff;border:1.5px solid var(--line);border-radius:14px;padding:10px 13px}.ts-od h2{font-size:13.5px;margin:0 0 6px}.ts-od dl{margin:0;display:grid;gap:5px}.ts-od dl div{display:grid;grid-template-columns:76px 1fr 46px;gap:7px;align-items:center;font-size:12.5px}.ts-od dt{font-weight:700}.ts-od dd{margin:0}.ts-od i{display:block;height:12px;border-radius:0 4px 4px 0;background:#2f8f7a;transition:width .35s}.ts-od .b i{background:#c9821a}.ts-od dl b{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.ts-tw{display:grid;grid-template-columns:1fr 1fr;gap:7px}.ts-tw button{border:0;word-break:keep-all;border-radius:14px;min-height:54px;font-weight:900;font-size:14.5px;background:#0f3b36;color:#fff;line-height:1.3}.ts-tw button#tsNushi{background:linear-gradient(130deg,#6d4a12,#b3801f)}.ts-tw button[aria-pressed=true]{background:#ffcf4a;color:#3a2400}
.ts-z{margin-top:16px}.ts-z h2{display:flex;justify-content:space-between;align-items:baseline;font-size:17px;margin:0 0 10px}.ts-z h2 small{font-size:14px;color:var(--ink-2)}.ts-zk{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,1fr);gap:10px}.ts-zk li{background:linear-gradient(#17484a,#0c2b2e);color:#fff;border-radius:16px;padding:10px 12px 11px;min-width:0}.ts-zk li i{display:block;width:100%;aspect-ratio:16/8;background:url(fish.webp?v=__FV__) 0 calc(var(--n)*100%/6)/100% 700%;filter:brightness(0) opacity(.45);margin-bottom:4px}.ts-zk li.got i{filter:none}.ts-zk b{display:block;font-size:14.5px}.ts-zk span{font-size:12.5px;opacity:.85}.ts-zk .boss{grid-column:span 2;background:linear-gradient(#4a3a18,#1d1608)}.ts-zk .boss i{aspect-ratio:32/8;background-size:auto 700%;background-position:50% 100%;background-repeat:no-repeat}.ts-zk .hot{outline:3px solid #ffcf4a}
.watch .ts-steps,.watch .ts-say:not(.boss),.watch .ts-l,.watch #tsBtn{display:none!important}
.article .seo-refs li{overflow-wrap:anywhere}.article ol li{margin:.3em 0}
body.og{overflow:hidden}body.og #view3d{position:fixed!important;inset:0;z-index:99999;width:100vw!important;height:100vh!important;max-height:none!important;border-radius:0}body.og .ts-st{position:static}body.og .ts-st>:not(#view3d),body.og .cine-l{display:none!important}
@media (max-width:900px){.ts{grid-template-columns:minmax(0,1fr)}#view3d{height:min(78vh,620px)}.ts-zk{grid-template-columns:1fr 1fr}}
@media (max-width:640px){.ts-say.lf{left:50%;transform:translate(-50%,0)!important;max-width:calc(100% - 28px);text-align:center}.ts-steps{left:9px;right:9px;gap:3px}.ts-steps li{font-size:0;padding-top:7px}.ts-steps li.on{font-size:12px;overflow:visible}.ts-say{font-size:14.5px;top:42px;padding:8px 14px}.ts-say.hot{font-size:18px}.ts-say.boss{font-size:16px}.ts-bt{grid-template-columns:1fr 1fr;left:10px;right:10px;bottom:10px;gap:8px}.ts-mid{grid-column:1/3;grid-row:2;width:100%}.ts-btn{width:100%;min-height:66px}.ts-g{width:100%;box-sizing:border-box;padding:7px 12px 8px}.ts-l{grid-auto-flow:column}.ts-op button{font-size:13px}.ts-card{top:46px;left:10px;width:calc(100% - 20px);padding:9px 13px}.ts-card p b{font-size:27px}}
@media (prefers-reduced-motion:reduce){.ts-btn.hot{animation:none}.ts-say,.ts-od i{transition:none}}
</style>
"""

BODY = r"""
  <section class="ts" aria-label="釣りをする">
    <div class="ts-st">
      <div id="view3d" class="cine" role="img" aria-label="朝もやの湖のさんばしで、ウキ釣りをする3D。水の上と水の中の両方が見える"><div class="load"><span id="tsLoad">湖を用意しています…</span></div></div>
      <ol class="ts-steps" id="tsSteps"><li>えさ</li><li>投げる</li><li>待つ</li><li>つつく</li><li>あわせ</li><li>やりとり</li><li>すくう</li><li>帰す</li></ol>
      <div class="ts-say" id="tsSay" role="status"></div>
      <div class="ts-card" id="tsCard" hidden></div>
      <div class="ts-bt">
        <div class="ts-l"><button type="button" class="ts-s" id="tsCam">見る所<b>自動</b></button><button type="button" class="ts-s" id="tsSnd">音</button></div>
        <div class="ts-mid">
          <div class="ts-g" id="tsG" hidden><p>糸の張り<b id="tsT">0kg</b></p><div class="ts-gb"><i id="tsNd"></i></div><div class="ts-gt"><span>ゆるい</span><span>ちょうどいい</span><span>切れそう</span></div><div class="ts-gs">魚の元気<span><i id="tsSt"></i></span><em id="tsD"></em></div></div>
          <button type="button" class="ts-btn" id="tsBtn" disabled>・・・</button><button type="button" class="ts-s" id="tsStop" hidden>眺めるのをやめる</button>
        </div>
        <div class="ts-rr"><button type="button" class="ts-s" id="tsFF" aria-pressed="false" hidden>早送り</button></div>
      </div>
    </div>
    <div class="ts-side">
      <div class="ts-tw"><button type="button" id="tsNushi">主をねらう</button><button type="button" id="tsAuto" aria-pressed="false">じっくり眺める</button></div>
      __OPS__
      <div class="ts-od"><h2>この支度で、来やすい魚</h2><dl id="tsOd"></dl></div>
    </div>
  </section>

  <section class="panel ts-z">
    <h2>会えた魚の図鑑<small id="tsZn"></small></h2>
    <ul class="ts-zk" id="tsZk"></ul>
    <p class="uc-note" style="margin:10px 0 0">記録は、この端末のブラウザの中だけに残ります。</p>
    <div class="share-row" style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:12px"><button type="button" class="btn btn-primary" id="shareBtn" style="width:auto">釣れた魚をシェアする</button><button type="button" class="btn" id="copyBtn" style="width:auto">文をコピー</button><span id="shareCount"></span></div>
  </section>
"""

JS = r"""
window.__err=null;addEventListener('error',e=>{window.__err=(window.__err||'')+(e.message||e)+' '});addEventListener('unhandledrejection',e=>{window.__err=(window.__err||'')+(e.reason&&(e.reason.stack||e.reason))+' '});
const $=i=>document.getElementById(i),N=__FN__,U='https://shimulabo.com/sims/tsuri-3d/';
const txt=()=>{let r={};try{r=JSON.parse(localStorage.getItem('tsuri-3d-1')||'{}')}catch(e){}const k=Object.keys(N).filter(k=>r[k]&&r[k].n);if(!k.length)return '朝もやの湖で、ウキ釣りを体験中。水の上と水の中が同時に見える釣りの3D #シミュラボ';const b=k.reduce((a,x)=>r[x].max>r[a].max?x:a);return `湖で${k.length}種類の魚に会えた！ いちばん大きいのは、${N[b]} ${r[b].max}cm #シミュラボ`};
$('copyBtn').onclick=async()=>{try{await navigator.clipboard.writeText(txt()+' '+U);$('copyBtn').textContent='コピーしました'}catch(e){$('copyBtn').textContent='コピーできませんでした'}setTimeout(()=>$('copyBtn').textContent='文をコピー',1800)};
$('shareBtn').addEventListener('click',()=>{if(navigator.share)navigator.share({text:txt(),url:U}).catch(()=>{});else window.open('https://twitter.com/intent/tweet?text='+encodeURIComponent(txt())+'&url='+encodeURIComponent(U),'_blank','noopener')});
"""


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
    op = lambda t, k, d, w="": f'<div class="ts-op"><h2>{t}</h2><div class="{w}">' + "".join(f'<button type="button" data-k="{k}" data-v="{i}" aria-pressed="false">{v["n"] if isinstance(v, dict) else v}</button>' for i, v in d.items()) + "</div></div>"
    body = BODY.replace("__OPS__", op("えさ", "bait", BAIT) + op("たな（えさの深さ）", "tana", TANA) + op("場所", "place", PLACE) + op("時間", "when", WHEN, "w4"))
    js = JS.replace("__FN__", json.dumps(FN, ensure_ascii=False, separators=(",", ":")))
    fv = os.path.join(ROOT, "sims", SLUG, "fish.webp"); fv = hashlib.md5(open(fv, "rb").read()).hexdigest()[:6] if os.path.isfile(fv) else "0"
    style = STYLE.replace("__FV__", fv)
    D = os.path.join(ROOT, "sims", SLUG)
    ver = hashlib.md5(b"".join(open(os.path.join(D, f), "rb").read() for f in sorted(os.listdir(D)) if f.endswith(".js"))).hexdigest()[:8]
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
{style}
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
    <p class="uc-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead uc-lead">{LEAD}</p>
  </div>
{body}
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

<script>
(() => {{
"use strict";
{js}
}})();
</script>
<script type="module" src="view3d.js?v={ver}"></script>
<script src="../../assets/share-counter.js?v=4"></script>
<script>ShareCounter.initSim({{ simId:'{SLUG}', badgeEl:document.getElementById('shareCount'), shareBtnIds:['shareBtn'] }});</script>
<script src="../../assets/lang-toggle.js?v=4"></script>
</body>
</html>
"""


if __name__ == "__main__":
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out)
