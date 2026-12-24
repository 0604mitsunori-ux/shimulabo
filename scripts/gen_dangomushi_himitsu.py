# -*- coding: utf-8 -*-
"""ダンゴムシのひみつ（リクエスト）: sims/dangomushi-himitsu/index.html を書き出す。
   主役の3D: sims/dangomushi-himitsu/view3d.js（模型 mushi.js・好きな場所の決まり place.js）／図解: figs.js
   使い方: python -X utf8 scripts/gen_dangomushi_himitsu.py  →  python -X utf8 scripts/_patch_fig3d.py dangomushi-himitsu（毎回）
   ・曲がる割合の線 p(d)=0.5+0.495*exp(-d/23) は、論文と高校の研究の点に合わせて このページで決めた式（設定・めやす）
   ・WebGL が使えない端末でも、「100匹で ためす」の計算・グラフ・解説は動く"""
import html as H, io, json, os, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "dangomushi-himitsu"
NAME = "ダンゴムシのひみつ"
CAT = "ふしぎ・現象"
TITLE = "ダンゴムシのひみつ 3Dシミュレーター｜迷路でなぜ右・左と曲がる？（交替性転向反応）丸くなるしくみ・好きな場所｜シミュラボ"
DESC = ("ダンゴムシを迷路に入れると、右・左・右・左と曲がることが多いのはなぜ？ 立体のダンゴムシを追いかけたり、100匹いっぺんに走らせたりして割合をたしかめる無料の3Dシミュレーター。"
        "つつくと丸くなるしくみ、しめった所に集まるようす、エビ・カニのなかまであることも、論文と博物館の資料をもとにやさしく解説。自由研究にも。")
OG_T = "ダンゴムシのひみつ\n右の次は、左へ？"
OG_D = "迷路に入れると、右・左・右・左。100匹で本当かためせます。つついて丸くしたり、好きな場所もさがしたり。立体のダンゴムシを追いかけよう。"
H1 = "ダンゴムシのひみつ"
REQ = "ダンゴムシのひみつ"
LEAD = "ダンゴムシは、右に曲がると、次は左に曲がることが多い。本当かな？ 1匹を追いかけて、100匹でもたしかめよう。つついて丸くしたり、好きな場所をさがしたりもできます。"
NOTE = "ダンゴムシは、体の長さ約1.2cmの立体模型です。迷路の道は、見やすいように実際の実験より少し広く、かべは低くしています。曲がる割合は、論文などの結果に合わせてこのページで決めた式で計算しています。"

FAQ = [
    ("ダンゴムシは昆虫ですか？", "昆虫ではありません。エビやカニと同じ「甲かく類」のなかまです。昆虫のあしは6本ですが、ダンゴムシのあしは14本（7対）あります。"),
    ("ダンゴムシは、かならず右・左と交互に曲がりますか？", "かならずではありません。曲がり角から3cmの分かれ道では、オスの95%・メスの90%が前と逆に曲がったという報告があります。でも、道が長くなるほど、右か左かは半分ずつに近づきます。1匹ごとのちがいも大きいです。"),
    ("どうして前と逆に曲がるのですか？", "くわしいしくみは、まだ研究の途中です。「曲がると外がわのあしがたくさん歩くので、左右の仕事をそろえようとして次は逆に曲がる」という考えがよく知られています。じぐざぐに進むと、もとの場所からはなれやすいので、敵からにげるのに役立つとも考えられています。"),
    ("ダンゴムシは、なぜ丸くなるのですか？", "かたい背中の板で、やわらかいおなかがわ・あし・触角を守るためです。体の水分をのがしにくくする働きもあり、丸くなると水のへり方が平均で約35%少なくなったという実験があります。"),
    ("ワラジムシとは、どうちがいますか？", "ダンゴムシは丸くなれますが、ワラジムシは丸くなれません。おしりの形もちがい、ダンゴムシは丸く、ワラジムシはギザギザに見えます。"),
    ("ダンゴムシは、どんな所をさがすと見つかりますか？", "石や植木ばちの下、落ち葉の下など、しめっていて光が少ない所です。落ち葉などを食べて、土にもどす手伝いをしています。"),
    ("家でも迷路の実験はできますか？", "できます。工作用紙などで、道のはば約1cm・かべの高さ約1.5cmの迷路を作ります。はじめに1回かならず曲がる角を作り、その先をT字の分かれ道にします。10匹以上で調べて、終わったら、つかまえた場所にそっと返しましょう。"),
]
REL = [("ari-pheromone", "🐜", "アリの行列はなぜできる？"), ("chichuu-kurashi", "🕳️", "地中のくらし"), ("konchu-sodachi", "🦋", "こん虫の育ち方と体のつくり"),
       ("shokumotsu-rensa", "🍂", "食物連鎖ピラミッド"), ("kisetsu-seibutsu", "🌱", "季節と生き物"), ("maze-ai", "🧭", "迷路をAIが解く")]


def a(url, text): return f'<a href="{url}" target="_blank" rel="noopener">{text}</a>'


REFS = [
    a("https://www.jstage.jst.go.jp/article/jjaez/50/4/50_4_325/_article/-char/ja", "小野知洋・高木百合香（2006）「オカダンゴムシの交替性転向反応とその逃避行動としての意味」日本応用動物昆虫学会誌 50巻4号") + "（曲がる割合・歩く速さ・迷路の大きさ・にげるのに役立つという考え）",
    a("https://katosei.jsbba.or.jp/download_pdf.php?aid=336", "福島県立磐城高等学校「オカダンゴムシの交替性転向の仕組みを探る」化学と生物 53巻2号（2015）") + "（道の長さ16〜44cmでの割合。点の値はグラフから読み取ったおよその値）",
    a("https://escholarship.org/uc/item/7rs2m7jx", "Hughes, R. N.（1989）International Journal of Comparative Psychology 2巻4号") + "（左右のあしの仕事をそろえるという考え）",
    a("https://escholarship.org/uc/item/1wn9s57r", "Moriyama, T.（1999）International Journal of Comparative Psychology 12巻") + "（1匹ごとのちがい）",
    a("https://escholarship.org/uc/item/7ph368t6", "Bonuti, R. ほか（2022）International Journal of Comparative Psychology 34巻") + "（しめった側とかわいた側にいた時間。グラフから読み取ったおよその値／明るい・暗いのためし実験）",
    a("https://academic.oup.com/jinsectscience/article/8/1/44/899593", "Smigel, J. T. &amp; Gibbs, A. G.（2008）Journal of Insect Science 8巻") + "（丸くなると水のへり方が平均34.8%少ない）",
    a("https://animaldiversity.org/accounts/Armadillidium_vulgare/", "ミシガン大学 Animal Diversity Web「Armadillidium vulgare」") + "（あしの数・呼吸するところ・保育のう・子の数・体の大きさ・すむ場所）",
    a("https://www.nat.museum.ibk.ed.jp/wp-content/uploads/2024/08/01.pdf", "茨城県自然博物館「ダンゴムシの模型（体節は14節）」") + "（エビ・カニと節の数が同じこと）",
    a("https://www.city.abiko.chiba.jp/bird-mus/info2/tegatan/tegatan2017_.files/tega201809.pdf", "我孫子市鳥の博物館「てがたん」2018年9月") + "（ワラジムシとの見分け方）",
    a("https://www.pref.saitama.lg.jp/documents/49600/20-21.pdf", "埼玉県 環境学習の資料（ダンゴムシ）") + "（脱皮・子育て・敵になる生き物）",
    a("https://research.nhm.org/glossary/define.html?term=Manca", "ロサンゼルス郡自然史博物館 用語集「Manca」") + "（生まれたばかりの子は、最後の1対のあしがまだないこと）",
    a("https://www.asnailsodyssey.com/index.php?x=606", "A Snail's Odyssey（等脚目の脱皮）") + "（体の後ろ半分を先にぬぎ、あとから前半分をぬぐこと）",
    a("https://nazology.kusuguru.co.jp/zukan/ikimono/ebi", "ナゾロジー図鑑「エビ」") + "（歩くあしが10本であること）",
]

STYLE = r"""
<link rel="stylesheet" href="../../assets/three/sim3d.css?v=1">
<style>
.dg-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#eef9f8;border:1.5px solid #8fd0cb;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}
.dg-req b{color:#0b5d64;font-size:12.5px;white-space:nowrap}.dg-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px}
.sim-head .dg-note{font-size:12.5px;line-height:1.7;color:var(--ink-2);margin:6px 0 12px;font-weight:400}
.panel.dg{padding:14px 16px 20px}
.dg-tabs{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:0 0 10px}
.dg :where(button:not(.btn)){font:inherit;cursor:pointer;color:var(--ink);touch-action:manipulation}
.dg-tabs button{border:1.5px solid var(--line);background:#fff;border-radius:12px;padding:7px 4px;font-size:14px;font-weight:800;min-height:50px;line-height:1.3}
.dg-tabs button span{display:block;font-size:19px;line-height:1.15}
.dg-tabs button.on{background:#12708a;border-color:#12708a;color:#fff}
#view3d{background:linear-gradient(#a9bd84,#dfe3bf 50%,#7a6a4c);border:0;border-radius:16px;aspect-ratio:16/9.4}
#view3d .load{font-weight:800;color:#2c3a1c}
#view3d .hud{max-width:calc(100% - 20px);border-radius:10px}#view3d .hud:empty{display:none}
#view3d .hud .t{display:flex;flex-wrap:wrap;gap:3px;align-items:center}
.dg-ch{display:inline-block;border-radius:5px;padding:1px 6px;font-weight:800;font-size:13px;color:#fff;background:#6d6a5f}.dg-ch.a{background:#157a90}.dg-ch.b{background:#c9611b}.dg-ch.n{background:#fff;color:#888;outline:1.5px dashed #bbb;outline-offset:-1.5px}
#dgFlash{position:absolute;left:12px;bottom:12px;background:rgba(25,32,18,.82);color:#fff;border-radius:999px;padding:7px 15px;font-size:13.5px;font-weight:800;pointer-events:none;transition:opacity .5s;white-space:nowrap}
.dg-seg{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;gap:6px;margin:10px 0 0}
.dg-seg button{border:1.5px solid var(--line);background:#fff;border-radius:10px;padding:8px 4px;font-size:13.5px;font-weight:800;min-height:44px;line-height:1.25}
.dg-seg button.on{background:#e3f3f7;border-color:#12708a;color:#0d5468;box-shadow:inset 0 0 0 1px #12708a}
.dg-go{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:12px 0 0}.dg-go.one{grid-template-columns:1fr}
.dg-go button{border:0;border-radius:12px;min-height:50px;font-size:15.5px;font-weight:800;background:#12708a;color:#fff;padding:8px}.dg-go button.g{background:#fff;color:#0d5468;border:1.5px solid #12708a}
.dg-go button:active{transform:translateY(1px)}
.dg-f{display:grid;grid-template-columns:1fr auto;align-items:baseline;gap:0 10px;margin:14px 0 0;font-size:14px;font-weight:800}.dg-f output{font-size:19px;color:#0d5468;font-variant-numeric:tabular-nums}.dg-f input{grid-column:1/-1;width:100%;height:30px;accent-color:#12708a}.dg-f small{grid-column:1/-1;font-weight:500;color:var(--ink-2);font-size:12px}
.dg-two{display:grid;grid-template-columns:1fr 1fr;gap:0 18px}
.dg-lab{font-size:13px;font-weight:800;margin:12px 0 -4px}
.dg-res{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:14px 0 0}.dg-res>div{background:#f4f1e8;border-radius:12px;padding:9px 10px;min-width:0}
.dg-res span{display:block;font-size:12px;font-weight:700;color:var(--ink-2);line-height:1.4}.dg-res b{font-size:25px;line-height:1.25;font-variant-numeric:tabular-nums;color:var(--ink)}.dg-res b i{font-style:normal;font-size:13px;margin-left:2px}
.dg-res .k{border-left:5px solid #157a90}.dg-res .s{border-left:5px solid #c9611b}
.dg-say{font-size:14.5px;line-height:1.75;margin:12px 0 0;min-height:3.4em}
.dg-legs{margin:12px 0 0;display:grid;grid-template-columns:auto 1fr 4.6em;gap:5px 9px;align-items:center;font-size:13px;font-weight:700}.dg-legs i{display:block;height:12px;border-radius:0 4px 4px 0;background:#8a9a5b;min-width:2px}.dg-legs em{font-style:normal;font-variant-numeric:tabular-nums;text-align:right}
.dg-bar{display:flex;gap:2px;height:20px;margin:10px 0 0}.dg-bar i{display:block;border-radius:4px;min-width:0;transition:flex-basis .4s;flex:0 0 50%}
.dg-ct{margin:22px 0 0;padding:16px 0 0;border-top:1px solid var(--line)}.dg-ct h2{all:unset;display:block;font-size:16px;font-weight:800;line-height:1.5}.dg-ct p{font-size:13px;color:var(--ink-2);margin:4px 0 8px;line-height:1.7}
.dg-lg{display:flex;flex-wrap:wrap;gap:3px 16px;font-size:12.5px;font-weight:700}.dg-lg span{display:inline-flex;align-items:center;gap:6px}
#dgChart{position:relative;width:100%;height:270px;touch-action:pan-y}#dgChart svg{display:block;width:100%;height:100%;overflow:visible}#dgTip{position:absolute;pointer-events:none;background:#fff;border:1px solid var(--line);box-shadow:0 4px 14px rgba(0,0,0,.14);border-radius:8px;padding:6px 9px;font-size:12.5px;line-height:1.5;white-space:nowrap;left:0;top:0}
.dg details{margin:8px 0 0;font-size:13px}.dg summary{cursor:pointer;font-weight:700}.dg details table{border-collapse:collapse;margin:8px 0 0;font-variant-numeric:tabular-nums}.dg details td,.dg details th{border:1px solid var(--line);padding:3px 10px;text-align:right}
.dg-pl{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:10px 0 0}.dg-pl>div{border:1.5px solid var(--line);border-radius:12px;padding:8px 10px 10px;background:#fff}.dg-pl h3{margin:0;font-size:14px}.dg-pl .dg-seg{margin-top:7px}.dg-pl .dg-seg span{display:block;font-size:16px;line-height:1.2}
.dg-tbl{width:100%;border-collapse:collapse;font-size:14px;margin:12px 0}.dg-tbl th,.dg-tbl td{border:1px solid var(--line);padding:8px 10px;text-align:left;line-height:1.6}.dg-tbl th{background:#f4f1e8}
.dg-share{display:flex;gap:8px;flex-wrap:wrap;margin-top:18px}.dg-share .btn{flex:1 1 150px}
[hidden]{display:none!important}
@media (max-width:640px){.panel.dg{padding:10px 10px 18px;margin-left:-6px;margin-right:-6px}#view3d{aspect-ratio:4/3.9}.dg-tabs button{font-size:12.5px;padding:6px 2px}.dg-two{grid-template-columns:1fr}.dg-res{gap:6px}.dg-res>div{padding:8px 7px}.dg-res b{font-size:21px}.dg-res span{font-size:11px}.dg-seg button{font-size:12.5px;padding:7px 2px}#dgChart{height:240px}#view3d .hud{font-size:11.5px;padding:5px 7px}#view3d .hud b{font-size:14px}}
</style>
"""

BODY = r"""
  <section class="panel dg" aria-label="ダンゴムシの実験">
    <div class="dg-tabs" id="dgTabs"><button data-m="maze" class="on"><span>🧭</span>迷路の実験</button><button data-m="roll"><span>👆</span>丸くなるしくみ</button><button data-m="place"><span>💧</span>好きな場所</button></div>
    <div class="view3d" id="view3d"><div class="load">ダンゴムシが来るよ…</div><div class="hud" id="dgHud"></div><div id="dgFlash">ダンゴムシをタップすると、つつけるよ</div></div>

    <div id="mMaze">
      <div class="dg-seg" id="dgView"><button data-v="follow" class="on">追いかける</button><button data-v="top">上から見る</button><button data-v="many">100匹いっぺん</button></div>
      <div class="dg-go"><button id="dgRun">▶ もう1匹 歩かせる</button><button id="dgPoke1" class="g">👆 つつく</button></div>
      <div class="dg-res" id="dgOne"><div class="k"><span>前と逆に曲がった</span><b id="oAlt">0<i>回</i></b></div><div class="s"><span>同じ向きに曲がった</span><b id="oSame">0<i>回</i></b></div><div><span>はじめの角からのきょり</span><b id="oFar">0<i>cm</i></b></div></div>
      <div class="dg-res" id="dgMany" hidden><div class="k"><span>前と逆（交互）</span><b id="mAlt">0<i>匹</i></b></div><div class="s"><span>同じ向き</span><b id="mSame">0<i>匹</i></b></div><div><span id="mAllL">ぜんぶ交互の匹数</span><b id="mAll">0<i>匹</i></b></div></div>
      <p class="dg-say" id="dgSay"></p>
      <div class="dg-legs" id="dgLegs"><span>左のあし</span><i id="lgL"></i><em id="lgLt">0cm</em><span>右のあし</span><i id="lgR"></i><em id="lgRt">0cm</em></div>
      <div class="dg-f"><label for="rD">曲がり角から、次の分かれ道までの長さ</label><output id="rDo"></output><input id="rD" type="range" min="3" max="44" step="1" value="8"><small id="rDn"></small></div>
      <div class="dg-two">
        <div class="dg-f"><label for="rN">分かれ道の数</label><output id="rNo"></output><input id="rN" type="range" min="2" max="10" step="1" value="5"></div>
        <div><p class="dg-lab">ダンゴムシのようす</p><div class="dg-seg" id="dgMood"><button data-k="jibun">自分から歩く</button><button data-k="nige" class="on">つつかれて にげる</button></div></div>
      </div>
      <p class="dg-lab">はじめの角は、どちらへ曲げる？</p><div class="dg-seg" id="dgFirst"><button data-k="-1">⬅ 左</button><button data-k="1" class="on">右 ➡</button></div>
      <div class="dg-ct"><h2>道が長くなるほど、「逆に曲がる」が へっていく</h2><p>たては、前と逆に曲がった割合です。50%は「右も左も同じくらい」という意味です。</p>
        <div class="dg-lg"><span><svg width="14" height="14"><circle cx="7" cy="7" r="4.5" fill="#fff" stroke="#565d68" stroke-width="2"/></svg>実際の実験</span><span><svg width="22" height="10"><path d="M1 5H21" stroke="#0c82a8" stroke-width="2.5"/></svg>このページの計算</span><span><svg width="14" height="14"><circle cx="7" cy="7" r="5.5" fill="#8246c2"/></svg>あなたの100匹</span></div>
        <div id="dgChart"><div id="dgTip" hidden></div></div>
        <details><summary>数字を表で見る</summary><div id="dgTable"></div></details></div>
    </div>

    <div id="mRoll" hidden>
      <div class="dg-go one"><button id="dgPoke2">👆 つつく</button></div>
      <div class="dg-seg" id="dgLook"><button data-k="normal" class="on">外から</button><button data-k="xray">すかして見る</button><button data-k="cut">はんぶんに切る</button></div>
      <div class="dg-f"><label for="rK">丸まりぐあい（自分で動かす）</label><output id="rKo">0%</output><input id="rK" type="range" min="0" max="100" step="1" value="0"></div>
      <div class="dg-res"><div><span>体の節</span><b>14<i>こ</i></b></div><div><span>あし</span><b>14<i>本</i></b></div><div><span>丸いとき 水のへり方</span><b>−35<i>%</i></b></div></div>
      <p class="dg-say" id="dgRollSay"></p>
    </div>

    <div id="mPlace" hidden>
      <div class="dg-pl"><div><h3>⬅ 左がわ</h3><div class="dg-seg" data-side="L" data-q="wet"><button data-k="1" class="on"><span>💧</span>しめった</button><button data-k="0"><span>☀</span>かわいた</button></div><div class="dg-seg" data-side="L" data-q="dark"><button data-k="1"><span>🌙</span>暗い</button><button data-k="0" class="on"><span>💡</span>明るい</button></div></div>
      <div><h3>右がわ ➡</h3><div class="dg-seg" data-side="R" data-q="wet"><button data-k="1"><span>💧</span>しめった</button><button data-k="0" class="on"><span>☀</span>かわいた</button></div><div class="dg-seg" data-side="R" data-q="dark"><button data-k="1"><span>🌙</span>暗い</button><button data-k="0" class="on"><span>💡</span>明るい</button></div></div></div>
      <div class="dg-bar" id="pBar"><i style="background:#0c82a8"></i><i style="background:#c9b27a"></i></div>
      <div class="dg-res" style="grid-template-columns:1fr 1fr"><div><span>左がわにいる</span><b id="pL">20<i>匹</i></b></div><div><span>右がわにいる</span><b id="pR">20<i>匹</i></b></div></div>
      <p class="dg-say" id="dgPlSay"></p>
      <div class="dg-go one"><button id="pReset" class="g">まん中に もどして やりなおす</button></div>
    </div>

    <div class="dg-share"><button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button><button class="btn btn-ghost" id="copyBtn">結果をコピー</button></div>
    <div style="text-align:center;margin-top:12px"><span id="shareCount" class="share-count" style="display:none"></span></div>
  </section>
"""

ARTICLE = r"""
    <h2>ダンゴムシは、右の次は左へ曲がることが多い</h2>
    <p>ダンゴムシは、一度右に曲がると、次の分かれ道では左に曲がることが多い生き物です。左に曲がった次は、右です。この動きを「交替性転向反応（こうたいせいてんこうはんのう）」といいます。</p>
    <p>オカダンゴムシを使った実験では、角を曲がって3cm歩いたあとの分かれ道で、<b>オスの95%、メスの90%</b>が、前と逆の向きに曲がりました（20匹ずつ）。T字の分かれ道が続く迷路では、つつかれたあとが88%、自分から歩いているときが78%でした。</p>
    <p>でも、かならず逆に曲がるわけではありません。高校生が314匹で調べた研究では、角から分かれ道までの道を長くすると、逆に曲がる割合が下がっていき、長さが32〜36cmをこえるあたりで、はっきりした差が出なくなりました。曲がったことの「なごり」が、歩くうちに消えていくようです。</p>
    <p>1匹ごとのちがいもあります。12匹に200回ずつ分かれ道を選ばせた研究では、ずっと交互に曲がりやすいものも、そうでないものもいました。</p>

    <h2>なぜ逆に曲がるの？ しくみは、まだ研究の途中</h2>
    <p>よく知られているのは「<b>左右のあしの仕事をそろえる</b>」という考えです。右に曲がると、外がわになる左のあしは、右のあしより長い道のりを歩きます。そこで次は左に曲がり、右のあしにも同じくらい歩かせる、という考えです。上の迷路で「左のあし・右のあし」の棒を見ると、交互に曲がったときに長さがそろいます。</p>
    <p>道が長いと逆に曲がりにくくなるのはなぜか、1匹ごとにちがうのはなぜかなど、わかっていないことも残っています。</p>
    <h3>じぐざぐに進むと、遠くへ行ける</h3>
    <p>いつも右にばかり曲がると、四角く回って、もとの場所にもどってしまいます。右・左・右・左なら、ななめにどんどん進めます。そのため、敵からにげるのに役立つと考えられています。実験でも、じぐざぐの道では平均72.9cm歩き続けたのに、同じ向きに曲がり続ける道では平均22.9cmで止まりました。</p>

    <h2>つつくと丸くなるのは、おなかがわを守るため</h2>
    <p>ダンゴムシの体は、頭から尾まで<b>14の節</b>に分かれていて、背中のかたい板が、屋根のかわらのように節ごとに重なっています。体を曲げると、板と板がずれて、重なっていたところがのびます。だから、すきまを作らずに球になれるのです。やわらかいおなか・14本のあし・触角は、球の中にしまわれます。</p>
    <p>丸くなると、かわきにくくもなります。29匹で調べた実験では、丸くなると体から出ていく水の量が、平均で約35%少なくなりました。</p>

    <h2>ダンゴムシは、昆虫ではなくエビ・カニのなかま</h2>
    <p>「ムシ」とよばれますが、昆虫ではありません。エビやカニと同じ「甲かく類」です。体は、頭1・胸7・腹5・尾1の<b>14の節</b>でできていて、この数はエビやカニと同じです。胸の7つの節に、あしが1対ずつついているので、あしは全部で14本です。</p>
    <div style="overflow-x:auto"><table class="dg-tbl"><tr><th></th><th>ダンゴムシ</th><th>アリ（昆虫）</th></tr><tr><td>なかま</td><td>甲かく類（エビ・カニ）</td><td>昆虫</td></tr><tr><td>体の分かれ方</td><td>頭・胸7節・腹5節・尾</td><td>頭・胸・腹の3つ</td></tr><tr><td>あし</td><td>14本</td><td>6本</td></tr><tr><td>はね</td><td>ない</td><td>女王アリとオスにはある</td></tr></table></div>

    <h2>しめった所が好きなのは、息をするため</h2>
    <p>ダンゴムシは、おなかの後ろのほうにある<b>白い所</b>で空気をすいます。腹のあしの中にある、空気の通る細い管の集まりで、「偽気管（ぎきかん）」とよばれます。かわきすぎると、うまく息ができなくなります。</p>
    <p>しめった側とかわいた側に分けた箱に10分間入れた実験では、しめった側にいた時間が約7分、かわいた側が約3分でした。上の「好きな場所」は、この割合に近くなるように、1匹ずつの動きを決めています。</p>
    <p>暗い所も好きだといわれます。ただ、同じ論文のためし実験では、明るい側と暗い側にいた時間に、はっきりした差は出ませんでした。そこでこのページでは、明るさのえいきょうを小さめに決めています（設定・めやす）。</p>

    <h2>赤ちゃんは、おなかの袋の中で育つ</h2>
    <p>お母さんのダンゴムシのおなかには「保育のう」という袋があり、その中で卵がかえります。出てきたばかりの赤ちゃんは白っぽく、<b>あしは12本</b>です。最後の1対は、皮をぬいで大きくなるときに出てきて、14本になります。1回に生まれる数は平均100匹ほどです。</p>
    <p>大きくなるときの脱皮も変わっています。体の後ろ半分の皮を先にぬぎ、少したってから前半分をぬぎます。</p>

    <h2>自由研究で、家でもためせる</h2>
    <ol>
      <li><b>迷路を作る</b>：工作用紙などで、道のはば約1cm、かべの高さ約1.5cmにします。研究で使われた大きさに近い形です。</li>
      <li><b>はじめに1回、かならず曲がる角を作る</b>：右に曲げる迷路と、左に曲げる迷路の両方を用意すると、「もともと左が好き」ではないことをたしかめられます。</li>
      <li><b>角からT字の分かれ道までの長さを変える</b>：5cm・15cm・30cmなど。10匹以上で調べて、逆に曲がった数を表に書きます。</li>
      <li><b>前の1匹のにおいや水気が残らないように</b>、1匹ごとに床の紙を取りかえると安心です。</li>
      <li><b>終わったら、つかまえた場所に返す</b>：手もあらいましょう。</li>
    </ol>

    <h2>このシミュレーターの決めごと</h2>
    <ul>
      <li>曲がる割合は「50% ＋ 49.5% × e<sup>−道の長さ÷23</sup>」で計算しています。論文と高校の研究の点に合うように、このページで決めた式です。「自分から歩く」は、50%をこえた分を約0.74倍にしています（78%と88%の比）。</li>
      <li>分かれ道ごとに、この割合でくじを引いています。本物には、1匹ごとのちがいや、つかれ・かわきのえいきょうもあります。</li>
      <li>「ぜんぶ交互の匹数」は、割合を分かれ道の数だけかけ算した、計算上のめやすです。</li>
      <li>歩く速さは、本物（1秒に0.66〜0.89cm）より早送りしています。画面に「本物の◯倍」と出しています。</li>
      <li>左右のあしの長さは、左右のあしが0.5cmはなれているとして計算しためやすです。</li>
      <li>「好きな場所」の1匹ずつの動き方（休む時間・引き返しやすさ）は設定です。</li>
      <li>色・細かい形・丸まる速さと、もどるまでの時間は、見やすいように決めた模式図です。</li>
    </ul>
"""

JS = r"""
const $ = id => document.getElementById(id);
const D = window.__dg = {
  set: { mode: 'maze', view: 'follow', d: 8, n: 5, mood: 'nige', first: 1, L: { wet: 1, dark: 0 }, R: { wet: 0, dark: 0 }, look: 'normal' }, h: {}, fast: 1, ready: false,
  on(k, f) { (this.h[k] = this.h[k] || []).push(f); }, emit(k, x) { (this.h[k] || []).forEach(f => f(x)); },
  p(d, mood) { const q = .495 * Math.exp(-d / 23); return .5 + (mood === 'jibun' ? q * .737 : q); },
  draw(n, d, mood) { const p = this.p(d, mood); return Array.from({ length: n }, () => Math.random() < p); },
  far(turns, d) { let x = 0, y = 0, dx = 1, dy = 0; for (const t of turns) { [dx, dy] = t.dir > 0 ? [-dy, dx] : [dy, -dx]; x += dx * d; y += dy * d; } return Math.hypot(x, y); }
};
const S = D.set, one = { turns: [], N: 5, state: 'start' }, mine = []; let last100 = null, flashT = 0;
const num = (el, v, u) => { el.innerHTML = v + '<i>' + u + '</i>'; }, pc = p => Math.round(p * 100);
const flash = s => { $('dgFlash').textContent = s; $('dgFlash').style.opacity = 1; clearTimeout(flashT); flashT = setTimeout(() => $('dgFlash').style.opacity = 0, 3200); };
setTimeout(() => $('dgFlash').style.opacity = 0, 9000);

/* 実際の実験の点（道の長さcm, 割合%, 出どころ） */
const DATA = [[3, 95, 'オス（論文2006）'], [3, 90, 'メス（論文2006）'], [16, 78], [20, 67], [24, 75], [28, 65], [32, 63], [33, 42], [34, 75], [35, 65], [36, 59], [40, 62], [44, 48]].map(r => ({ d: r[0], p: r[1], s: r[2] || '高校の研究2015（読み取り）' }));
/* グラフ */
const box = $('dgChart'), tip = $('dgTip'); let G = null;
function chart() {
  const w = box.clientWidth, h = box.clientHeight; if (!w) return; const l = 40, r = 12, t = 14, b = 38, X = d => l + d / 46 * (w - l - r), Y = p => t + (100 - p) / 70 * (h - t - b); let s = '';
  for (const y of [30, 40, 50, 60, 70, 80, 90, 100]) { if (y % 20 && y !== 50) continue; s += `<path d="M${l} ${Y(y)}H${w - r}" stroke="${y === 50 ? '#9a978c' : '#e6e2d6'}" stroke-width="1" ${y === 50 ? 'stroke-dasharray="4 4"' : ''}/><text x="${l - 6}" y="${Y(y) + 4}" text-anchor="end" font-size="11.5" fill="#5a5f68">${y}%</text>`; }
  s += `<path d="M${l} ${h - b}H${w - r}" stroke="#b9b5a8"/>`; for (const x of [0, 10, 20, 30, 40]) s += `<text x="${X(x)}" y="${h - b + 17}" text-anchor="middle" font-size="11.5" fill="#5a5f68">${x}</text>`; s += `<text x="${(l + w - r) / 2}" y="${h - 4}" text-anchor="middle" font-size="12" font-weight="700" fill="#5a5f68">曲がり角から分かれ道までの長さ（cm）</text>`;
  let p = ''; for (let d = 1; d <= 45; d++) p += (p ? 'L' : 'M') + X(d).toFixed(1) + ' ' + Y(D.p(d, S.mood) * 100).toFixed(1); s += `<path d="${p}" fill="none" stroke="#0c82a8" stroke-width="2.5" stroke-linejoin="round"/>`;
  for (const q of DATA) s += `<circle cx="${X(q.d)}" cy="${Y(q.p)}" r="4.5" fill="#fff" stroke="#565d68" stroke-width="2"/>`;
  s += `<path d="M${X(S.d)} ${t}V${h - b}" stroke="#0d5468" stroke-width="1" opacity=".45"/>`;
  for (const q of mine) s += `<circle cx="${X(q.d)}" cy="${Y(Math.max(30, q.p))}" r="6" fill="#8246c2" stroke="#fff" stroke-width="2"/>`; const m = mine[mine.length - 1]; if (m) { const e = m.d > 34; s += `<text x="${X(m.d) + (e ? -11 : 11)}" y="${Y(Math.max(30, m.p)) + (m.p > 92 ? 16 : -7)}" text-anchor="${e ? 'end' : 'start'}" font-size="13" font-weight="800" fill="#14181d" stroke="#fff" stroke-width="4" paint-order="stroke">あなた ${m.p}%</text>`; }
  let sv = box.querySelector('svg'); if (sv) sv.remove(); box.insertAdjacentHTML('afterbegin', `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="道の長さと、逆に曲がった割合のグラフ">${s}</svg>`); G = { X, Y, w, l, r };
  $('dgTable').innerHTML = '<table><tr><th>長さ</th><th>割合</th><th>出どころ</th></tr>' + DATA.map(q => `<tr><td>${q.d}cm</td><td>${q.d === 3 ? '' : '約'}${q.p}%</td><td>${q.s}</td></tr>`).join('') + mine.map(q => `<tr><td>${q.d}cm</td><td>${q.p}%</td><td>あなたの100匹</td></tr>`).join('') + '</table>';
}
const hov = e => { if (!G) return; const b = box.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top; let best = null, bd = 30; for (const q of DATA.concat(mine.map(q => ({ ...q, s: 'あなたの100匹' })))) { const d = Math.hypot(G.X(q.d) - x, G.Y(q.p) - y); if (d < bd) { bd = d; best = q; } } const d = Math.max(1, Math.min(45, Math.round((x - G.l) / (G.w - G.l - G.r) * 46))); tip.hidden = false; tip.innerHTML = best ? `<b>${best.p}%</b>　${best.d}cm<br>${best.s}` : `<b>${pc(D.p(d, S.mood))}%</b>　${d}cm<br>このページの計算`; const tw = tip.offsetWidth; tip.style.transform = `translate(${Math.max(0, Math.min(G.w - tw, x - tw / 2))}px,${Math.max(-6, y - 62)}px)`; };
box.addEventListener('pointermove', hov); box.addEventListener('pointerdown', hov); box.addEventListener('pointerleave', () => tip.hidden = true);
new ResizeObserver(chart).observe(box);

/* 文字と数字 */
const RL = t => t.dir > 0 ? '右' : '左';
function chips() { let s = one.turns.map((t, i) => `<span class="dg-ch ${t.alt == null ? '' : t.alt ? 'a' : 'b'}">${RL(t)}</span>`).join(''); const rest = one.N + 1 - one.turns.length; if (rest > 0) s += '<span class="dg-ch n">？</span>'.repeat(Math.min(rest, 3)) + (rest > 3 ? '…' : ''); return s; }
function hud() {
  if (S.mode === 'maze' && S.view !== 'many') $('dgHud').innerHTML = `<div class="t">${chips()}</div><span id="dgF"></span>`;
  else if (S.mode === 'maze') $('dgHud').innerHTML = `道の長さ <b>${S.d}cm</b><br>計算では 交互が ${pc(D.p(S.d, S.mood))}%`;
  else if (S.mode === 'place') $('dgHud').innerHTML = '40匹が 自由に歩く<br>（早送り）'; else $('dgHud').innerHTML = '';
}
function oneText() {
  const T = one.turns.slice(1), al = T.filter(t => t.alt).length, sm = T.length - al; num($('oAlt'), al, '回'); num($('oSame'), sm, '回'); num($('oFar'), Math.round(D.far(one.turns, S.d)), 'cm'); hud();
  const p = pc(D.p(S.d, S.mood)); let s;
  if (one.state === 'end') { const f = Math.round(D.far(one.turns, S.d)), w = S.d * one.turns.length; s = sm === 0 ? `ぜんぶ交互！ ${w}cm歩いて、はじめの角から${f}cmはなれました。じぐざぐに進むと、遠くへ行けます。` : al === 0 ? `今回は、ぜんぶ同じ向き。ぐるぐる回って、はじめの角から${f}cmの所にいます。` : `${T.length}回のうち${al}回、前と逆に曲がりました。同じ向きに曲がると、来たほうへもどりやすくなります。次の1匹が来ます。`; }
  else if (!T.length) s = `はじめの角では、かべにそって${S.first > 0 ? '右' : '左'}へ。次の分かれ道は${S.d}cm先。計算では、${p}%が前と逆の「${S.first > 0 ? '左' : '右'}」へ曲がります。`;
  else { const t = T[T.length - 1]; s = t.alt ? `前と逆の「${RL(t)}」へ曲がりました。交互は${p}%、同じ向きは${100 - p}%の割合です。` : `今度は、前と同じ「${RL(t)}」へ。${100 - p}%の割合で、こういうこともあります。`; } $('dgSay').textContent = s;
}
function manyText(r) {
  num($('mAlt'), r.alt, '匹'); num($('mSame'), r.same, '匹'); const p = D.p(S.d, S.mood), all = 100 * Math.pow(p, S.n); $('mAllL').textContent = `${S.n}回ぜんぶ交互（計算）`; num($('mAll'), all < 10 ? all.toFixed(1) : Math.round(all), '匹');
  $('dgSay').textContent = r.end ? `100匹のうち${r.alt}匹が、前と逆に曲がりました（計算の割合は${pc(p)}%）。` + (S.d >= 30 ? '道が長いと、半分ずつに近づきます。もっと短くするとどうなる？' : S.d <= 6 ? '道が短いと、ほとんどが逆へ曲がります。30cmより長くするとどうなる？' : '道の長さを変えて、もう一度ためしてみよう。') : '青緑の皿が「前と逆（交互）」、オレンジの皿が「同じ向き」。1匹ずつ、分かれ道で決まります。';
}
function legs(L, R) { const m = Math.max(L, R, 8); $('lgL').style.width = L / m * 100 + '%'; $('lgR').style.width = R / m * 100 + '%'; $('lgLt').textContent = L.toFixed(1) + 'cm'; $('lgRt').textContent = R.toFixed(1) + 'cm'; }
let fc = 0; D.frame = f => { if (fc++ % 6) return; if (S.mode === 'maze' && S.view !== 'many') { legs(f.legL, f.legR); const e = $('dgF'); if (e) e.textContent = `本物の約${f.fast < 3 ? f.fast.toFixed(1) : Math.round(f.fast)}倍の速さ`; } if (S.mode === 'roll' && document.activeElement !== $('rK')) { $('rK').value = f.k * 100; $('rKo').textContent = Math.round(f.k * 100) + '%'; } };
D.on('one', o => { Object.assign(one, o); if (S.mode === 'maze' && S.view !== 'many') { oneText(); if (o.state === 'turn' && o.turns.length > 1) flash(o.alt ? '前と逆に曲がった！' : '同じ向きに曲がった'); } });
D.on('manyLive', r => { if (S.mode === 'maze' && fc % 6 === 0) { num($('mAlt'), r.alt, '匹'); num($('mSame'), r.same, '匹'); } });
D.on('many', r => { last100 = r; mine.push({ d: r.d, p: r.alt }); if (mine.length > 12) mine.shift(); manyText({ ...r, end: 1 }); chart(); });
let plT = 0; D.on('place', r => {
  num($('pL'), r.left, '匹'); num($('pR'), r.n - r.left, '匹'); const b = $('pBar').children, k = r.left / r.n * 100; b[0].style.flexBasis = `calc(${k}% - 1px)`; b[1].style.flexBasis = `calc(${100 - k}% - 1px)`; if (plT++ % 20) return;
  const A = S.L, B = S.R, same = A.wet === B.wet && A.dark === B.dark, m = Math.round(r.mean * 100); let s = !r.ready ? 'まん中から、いっせいに歩きはじめます。どちらに集まるかな？' : `少しの間の平均では、左に${m}%、右に${100 - m}%。`;
  if (r.ready) s += same ? '左右が同じなら、だいたい半分ずつです。' : A.wet !== B.wet ? (A.dark === B.dark ? 'しめった側に長くいます。実験でも、しめった側に約7割の時間いました。' : 'しめりけと明るさの両方がちがうと、しめりけのほうが強くきいています。') : '暗い側に少し多くなります。ただし、明るさのききめは、実験によってちがいます（設定・めやす）。'; $('dgPlSay').textContent = s;
});

/* 操作 */
const seg = (id, fn) => { const e = typeof id === 'string' ? $(id) : id; e.addEventListener('click', ev => { const b = ev.target.closest('button'); if (!b) return; e.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); fn(b.dataset); }); };
function calcOnly() { if (D.ready) return; const alt = D.draw(100, S.d, S.mood).filter(Boolean).length; if (S.view === 'many') D.emit('many', { alt, same: 100 - alt, d: S.d, mood: S.mood }); else { const t = [{ dir: S.first, alt: null }], p = D.p(S.d, S.mood); for (let i = 0; i < S.n; i++) { const al = Math.random() < p, l = t[t.length - 1].dir; t.push({ dir: al ? -l : l, alt: al }); } D.emit('one', { turns: t, N: S.n, state: 'end' }); } }
function sync() {
  $('mMaze').hidden = S.mode !== 'maze'; $('mRoll').hidden = S.mode !== 'roll'; $('mPlace').hidden = S.mode !== 'place'; const many = S.view === 'many'; $('dgOne').hidden = many; $('dgMany').hidden = !many; $('dgLegs').hidden = many; $('dgPoke1').hidden = many; $('dgRun').parentNode.classList.toggle('one', many); $('dgRun').textContent = many ? '▶ 100匹を もう一度' : '▶ もう1匹 歩かせる';
  $('rDo').textContent = S.d + 'cm'; $('rNo').textContent = S.n + 'こ'; $('rDn').textContent = `計算では、前と逆に曲がるのは${pc(D.p(S.d, S.mood))}%`; hud(); if (S.mode === 'maze') { chart(); many ? manyText({ alt: 0, same: 0 }) : oneText(); }
}
seg('dgTabs', d => { S.mode = d.m; sync(); D.emit('mode'); if (d.m === 'roll') { rollSay('normal'); $('dgLook').querySelectorAll('button').forEach((b, i) => b.classList.toggle('on', !i)); flash('ダンゴムシをタップしてみよう'); } if (d.m === 'place') { D.emit('place!'); flash('しめった・かわいたを 入れかえてみよう'); } });
seg('dgView', d => { S.view = d.v; sync(); D.emit('view'); calcOnly(); });
seg('dgMood', d => { S.mood = d.k; sync(); D.emit('restart'); calcOnly(); }); seg('dgFirst', d => { S.first = +d.k; sync(); D.emit('restart'); calcOnly(); });
$('rD').addEventListener('input', e => { S.d = +e.target.value; $('rDo').textContent = S.d + 'cm'; $('rDn').textContent = `計算では、前と逆に曲がるのは${pc(D.p(S.d, S.mood))}%`; chart(); }); $('rD').addEventListener('change', () => { sync(); D.emit('restart'); calcOnly(); });
$('rN').addEventListener('input', e => { S.n = +e.target.value; $('rNo').textContent = S.n + 'こ'; if (S.view === 'many') manyText(last100 ? { ...last100, end: 1 } : { alt: 0, same: 0 }); }); $('rN').addEventListener('change', () => { if (S.view !== 'many') { D.emit('restart'); calcOnly(); } });
$('dgRun').onclick = () => { D.emit('restart'); calcOnly(); }; $('dgPoke1').onclick = $('dgPoke2').onclick = () => D.emit('doPoke'); D.on('doPoke', () => { D.emit('k', null); $('rK').blur(); });
const RS = { normal: 'つつくと、節と節がずれながら丸くなり、しばらくすると、そっと開いて歩きだします。指でつまんだときや、強くゆれたときも丸くなります。', xray: '背中の板をすかすと、中のおなかと14本のあしが見えます。後ろのほうの白い2対は、空気をすう所です。', cut: '真ん中で切ると、板が屋根のかわらのように重なっているのがわかります（青緑とオレンジは、となりの板と見分けるための色）。丸まると板がずれて、下にかくれていた所が出てきます。だから、すきまができません。' }, rollSay = k => { $('dgRollSay').textContent = RS[k]; };
seg('dgLook', d => { S.look = d.k; rollSay(d.k); D.emit('k', null); D.emit('look', d.k); });
$('rK').addEventListener('input', e => { $('rKo').textContent = e.target.value + '%'; D.emit('k', e.target.value / 100); }); $('rK').addEventListener('change', e => { const b = e.target; setTimeout(() => b.blur(), 4000); });
document.querySelectorAll('.dg-pl .dg-seg').forEach(e => seg(e, d => { S[e.dataset.side][e.dataset.q] = +d.k; D.emit('place!'); })); $('pReset').onclick = () => D.emit('mode');
addEventListener('error', () => { }); setTimeout(() => { if (!D.ready && window.__err) calcOnly(); }, 4000);
sync();

/* シェア */
const shareText = () => { if (mine.length) { const m = mine[mine.length - 1]; return `ダンゴムシ100匹を、長さ${m.d}cmの道の先の分かれ道へ。${m.p}匹が、前と逆の向きに曲がった！`; } const T = one.turns; return T.length > 1 ? `ダンゴムシは「${T.map(RL).join('→')}」と曲がった！ 右の次は左が多いって本当？` : 'ダンゴムシは、右の次は左へ曲がることが多い。100匹でたしかめられる！'; };
$('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n#シミュラボ\n') + '&url=' + encodeURIComponent('https://shimulabo.com/sims/dangomushi-himitsu/'), '_blank', 'noopener'));
$('copyBtn').onclick = async () => { try { await navigator.clipboard.writeText(shareText() + '\nhttps://shimulabo.com/sims/dangomushi-himitsu/'); $('copyBtn').textContent = 'コピーしました'; setTimeout(() => $('copyBtn').textContent = '結果をコピー', 1600); } catch (e) { } };
window.__t = Object.assign(window.__t || {}, { D, one, mine, p: (d, m) => D.p(d, m || 'nige'), test(n, d, m) { return D.draw(n, d, m || 'nige').filter(Boolean).length / n; } });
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
    js = JS
    ver = hashlib.md5(b"".join(io.open(os.path.join(ROOT, "sims", SLUG, f), "rb").read() for f in ("view3d.js", "mushi.js", "place.js"))).hexdigest()[:8]
    body = BODY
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
    <h1>{H1}</h1>
    <p class="dg-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
    <p class="dg-note">{NOTE}</p>
  </div>
{body}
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
<script type="module">import './view3d.js?v={ver}';</script>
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
