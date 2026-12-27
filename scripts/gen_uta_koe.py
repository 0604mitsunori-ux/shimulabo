# -*- coding: utf-8 -*-
"""歌声のしくみ（リクエスト「うた」）のページを作る。 python3 scripts/gen_uta_koe.py → そのあと python3 scripts/_patch_fig3d.py uta-koe"""
import hashlib, io, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = "uta-koe"
NAME = "歌声のしくみ 3D"
CAT = "ふしぎ・現象"
REQ = "うた"   # 読者のリクエスト（原文のまま）
TITLE = "歌声のしくみ 3D｜声帯のふるえと口の中を見ながら歌うシミュレーター｜シミュラボ"
DESC = ("鍵盤を押すと、すきとおった歌い手が歌います。肺・声帯・舌・唇がどう動いて歌声になるのかを、3Dで見られる無料シミュレーター。"
        "声は録音ではなく、のどと口の形から計算しています。")
OG_T = "歌声のしくみ｜のどの中から見る 3D"
OG_D = "鍵盤を押すと歌います。声帯のふるえも、舌の動きも、すきとおって見える。"
LEAD = "歌っているとき、のどの中では何が起きているのでしょう。鍵盤を押すと、すきとおった歌い手が歌います。声帯のふるえも、舌の動きも、そのまま見えます。"
NOTE = ("体の形と動きは、しくみが見えるようにした<b>めやす</b>です。のどや口の大きさは、人によって違います。"
        "声は、のどと口の形から計算した<b>作りものの声</b>で、だれかの歌を録音したものではありません。")


def a(url, t=None): return f'<a href="{url}" target="_blank" rel="noopener">{t or url}</a>'


U = dict(
    zhang="https://pmc.ncbi.nlm.nih.gov/articles/PMC5412481/",
    unsw="https://newt.phys.unsw.edu.au/jw/voice.html",
    waseda="https://assta.org/proceedings/ICPhS2019Microsite/pdf/full-paper_100.pdf",
    vib="https://pmc.ncbi.nlm.nih.gov/articles/PMC8995401/",
    kyorin="https://cir.nii.ac.jp/crid/1390579134192429696?lang=ja",
    lung="https://www.nhlbi.nih.gov/health/lungs/body-controls-breathing",
)

FAQ = [
    ("声帯は、どこにありますか？", "首の前にある「のどぼとけ」のちょうど裏側です。左右に1まいずつ、小さなひだが向かいあっています。長さは大人の女の人で約11〜15mm、男の人で約17〜21mmです。"),
    ("声帯は、自分の力でふるえているのですか？", "ちがいます。筋肉は、声帯をよせたり、のばしたりするだけです。ふるわせているのは、肺から出てくる息です。"),
    ("高い声は、どうやって出しているのですか？", "声帯を前後に引っぱって、長くのばしています。ピンとはるほど、1秒にふるえる回数がふえて、高い声になります。"),
    ("「あ」と「い」は、何がちがうのですか？", "舌・あご・唇の形です。声帯の音は同じでも、のどから口までの形が変わると、よくひびく高さが変わります。その違いを、耳が「あ」や「い」と聞き分けています。"),
    ("子どもの声が高いのは、なぜですか？", "声帯が小さいからです。小さいほど速くふるえるので、声は子ども、女の人、男の人の順に高くなりやすいです。"),
    ("このページの歌声は、本物の人の声ですか？", "いいえ。のどから口までの形をもとに、その場で計算して作った声です。舌や唇の形を変えると、計算の結果も変わって、ちがう母音に聞こえます。"),
    ("マイクの声は、どこかに送られますか？", "送られません。声の高さを調べる計算は、使っている機械の中だけで行います。録音もしていません。"),
]

REL = [("koe-3d", "🏫", "教室での声のとどき方 3D"), ("oto-gassei", "🎛️", "音の合成"), ("hito-karada", "🫀", "人の体のしくみ"),
       ("hone-kinniku", "💪", "骨と筋肉の動き"), ("haisha-san-3d", "🦷", "歯医者さん 3D"), ("mcgurk-test", "👄", "口の動きで聞こえ方が変わる？")]

ARTICLE = f"""
    <h2>声のもとは、のどの奥の小さなひだ</h2>
    <p>歌声のもとは、<b>声帯</b>（せいたい）です。のどぼとけの裏側で、左右のひだが向かいあっています。長さは、大人の女の人で約11〜15mm、男の人で約17〜21mm。指の先ほどの大きさです（{a(U['zhang'], '声のしくみの論文')}）。</p>
    <p>息をしているとき、声帯は開いています。声を出すときは、左右がよりそって、すきまがほとんどなくなります。そこへ肺からの息があたると、ひだがふるえて音になります。</p>
    <p>話す声なら、1秒に約100〜400回。歌うときは約60回から、高い人では1,500回をこえます（{a(U['unsw'], 'ニューサウスウェールズ大学')}）。速すぎて、目では見えません。上の3Dでは、<b>250分の1の速さ</b>にして見せています。</p>

    <h2>ふるわせているのは、筋肉ではなく「息」</h2>
    <p>1秒に何百回も、筋肉をのびちぢみさせることはできません。筋肉の役目は、声帯をよせて、ちょうどよく張ることです。あとは、息の力がふるえを続けさせます。</p>
    <p>声帯は、まっすぐ開いて、まっすぐ閉じるのではありません。<b>下のふちが先</b>に動き、上のふちが少しおくれて追いかけます。まくれるような波です。この時間のずれがあるから、息の力をうまく受けとって、ふるえつづけられます。</p>

    <h2>高い声は、声帯をのばして出す</h2>
    <p>輪ゴムを強く引っぱると、はじいた音が高くなります。声帯も似ています。前後にのばしてピンと張るほど、ふるえが速くなって、高い声になります。</p>
    <p>体の大きさも関係します。声帯が小さい子どもの声がいちばん高く、女の人、男の人と続きます。歌える高さの範囲は、男の人の方がおよそ<b>1オクターブ</b>低いそうです。</p>
    <p>声変わりは、のどが育って、声帯が長くなるために起こります。日本の子どもを調べた研究では、男の子が平均<b>12.8歳</b>、女の子が<b>10.3歳</b>ごろと推定されています（{a(U['kyorin'], '杏林大学などの研究')}）。女の子にも、小さな声変わりがあるのです。</p>

    <h2>「あいうえお」は、口の中の形で決まる</h2>
    <p>声帯の音だけを聞くと、ブーッというブザーのような音です。それが、のどから唇までの<b>約15〜20cmの管</b>を通るあいだに、人の声らしくなります。</p>
    <p>管には、よくひびく高さがいくつかあります。グラフの青い線の「山」がそれです。舌や唇を動かすと、山の場所が変わります。低い方から2つ目までの山の場所で、どの母音かがほとんど決まります。</p>
    <div class="ut-tw"><table class="ut-tb"><thead><tr><th>母音</th><th>人の声を<br>はかった値</th><th>このページの<br>計算</th></tr></thead><tbody>
    <tr><td><b>あ</b></td><td>889 と 1,474</td><td>866 と 1,433</td></tr><tr><td><b>い</b></td><td>355 と 2,794</td><td>357 と 2,685</td></tr><tr><td><b>う</b></td><td>459 と 1,653</td><td>410 と 1,662</td></tr><tr><td><b>え</b></td><td>555 と 2,378</td><td>538 と 2,354</td></tr><tr><td><b>お</b></td><td>535 と 996</td><td>531 と 945</td></tr></tbody></table></div>
    <p>1秒にふるえる回数で表した、山1と山2の場所です。左は、東京の言葉を話す女の人の声を調べた平均（{a(U['waseda'], '早稲田大学の研究')}）。右は、3Dの歌い手の口の形から計算した値です。形を合わせるだけで、本物に近い母音になりました。</p>

    <h2>息をささえる、赤いドーム</h2>
    <p>肺には、自分でふくらむ力がありません。肺の下にあるドームの形の筋肉、<b>横隔膜</b>（おうかくまく）などが動いて、空気を引きこみます。横隔膜は、息をするときのいちばん大事な筋肉です（{a(U['lung'], 'アメリカ国立心肺血液研究所')}）。</p>
    <p>歌うときは、すった息を少しずつ使います。声帯がすきまを空けたままだと、息がどんどんもれて、長くのばせません。「のこりの息」の数字を見ながら歌うと、息つぎの場所の大切さがわかります。</p>
    <p>大きな声を出すには、肺から息をおす力を強くします。すると、声帯が大きくふるえます。</p>

    <h2>ビブラートは、1秒に5〜7回のゆれ</h2>
    <p>歌の終わりで、声がふわふわとゆれることがあります。これが<b>ビブラート</b>です。高さが、1秒に5〜7回くらいのはやさで上がったり下がったりしています（{a(U['vib'], 'ビブラートの研究')}）。</p>
    <p>上の「ゆれ」のつまみを0にすると、まっすぐな声になります。同じ歌でも、感じがずいぶん変わります。</p>

    <h2>歌っている曲「さくらさくら」</h2>
    <p>作った人がわからない、日本に古くから伝わる歌です。箏（こと）のはじめの練習曲としても知られています。このページでは、「やよいのそらは」と続く、古い方の歌詞で歌います。</p>
    <p>「さ」の前では舌の先が上がって、すきまを息が通ります。「く」では舌の奥が上あごについて、ほんの一瞬、音が止まります。口の中を見ながら聞くと、1つの音にも、たくさんの動きがあることがわかります。</p>

    <h2>このページで決めたこと（めやす）</h2>
    <ul>
      <li>声道の長さは、女の人14.5cm、男の人17cm、子ども11.5cmにしました。</li>
      <li>舌の形は、横から見た線だけで計算しています。本当の舌は、左右も丸く動きます。</li>
      <li>息のへり方は、見やすいように決めた速さです。</li>
      <li>空気の中の光るつぶは、息の通り道を見せるためのものです。本当の空気は光りません。</li>
      <li>声がかれて、なかなか治らないときは、耳鼻咽喉科のお医者さんに相談してください。</li>
    </ul>
"""

REFS = [
    f"Zhang（2016）Mechanics of human voice production and control {a(U['zhang'])}",
    f"ニューサウスウェールズ大学 Voice Acoustics {a(U['unsw'])}",
    f"Yazawa・Kondo（2019）早稲田大学 東京方言の母音の研究 {a(U['waseda'])}",
    f"歌声のビブラートの研究（PMC）{a(U['vib'])}",
    f"日本の子どもの声変わりの時期の研究（CiNii）{a(U['kyorin'])}",
    f"アメリカ国立心肺血液研究所 How Your Body Controls Breathing {a(U['lung'])}",
]

STYLE = r"""
<style>
.ut-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:linear-gradient(100deg,#fbe9ee,#fdf0ea 55%,#eef2fb);border:1.5px solid #ecc6cf;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}.ut-req b{color:#a33350;font-size:12.5px;white-space:nowrap}.ut-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px}
.ut-note{font-size:12.5px;line-height:1.7;color:var(--ink-2);margin:8px 0 12px}.panel.ut{padding-top:14px}[hidden]{display:none!important}
#view3d.ut-st{height:min(84vh,740px);background:linear-gradient(170deg,#150c1e,#2a1226 60%,#3a1420);box-shadow:0 20px 44px rgba(48,12,28,.36);-webkit-user-select:none;user-select:none}#view3d.ut-st .load{color:#ffe3ea}
#utCover{position:absolute;inset:0;z-index:6;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;background:linear-gradient(170deg,#150c1e,#2a1226 60%,#3a1420);color:#ffe3ea;font-weight:800;font-size:15px;transition:opacity .5s}#utCover i{font-style:normal;font-size:44px;animation:utB 1.1s ease-in-out infinite alternate}#utCover.off{opacity:0;pointer-events:none}@keyframes utB{to{transform:translateY(-8px)}}@media (prefers-reduced-motion:reduce){#utCover i{animation:none}}
#utHud{position:absolute;left:14px;top:12px;z-index:3;display:flex;align-items:stretch;color:#fff;background:rgba(26,10,22,.6);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-radius:16px;padding:7px 6px 8px;pointer-events:none}#utHud div{padding:0 12px;border-left:1px solid rgba(255,255,255,.16)}#utHud div:first-child{border:0;min-width:74px}#utHud div:nth-child(2){min-width:104px}#utHud small{display:block;font-size:11.5px;font-weight:700;color:#f0c4cf;white-space:nowrap}#utHud b{font-size:22px;line-height:1.2;font-weight:900;font-variant-numeric:tabular-nums}#utHud em{font-style:normal;font-size:12px;font-weight:700;margin-left:2px}
.ut-ic{position:absolute;right:58px;top:12px;z-index:3;display:flex;gap:6px}.ut-ic button{width:40px;height:40px;border:0;border-radius:50%;font-size:17px;color:#fff;background:rgba(26,10,22,.55);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);cursor:pointer}
#utLy{position:absolute;left:50%;bottom:196px;transform:translateX(-50%);width:max-content;max-width:94%;padding:5px 22px 7px;border-radius:16px;background:rgba(26,10,22,.62);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);z-index:3;text-align:center;font-weight:900;font-size:30px;line-height:1.35;letter-spacing:.06em;color:rgba(255,255,255,.5);opacity:0;transition:opacity .4s;pointer-events:none}#utLy.on~#utPop{bottom:262px}#utLy.on{opacity:1}#utLy i{font-style:normal}#utLy span{transition:color .15s}#utLy span.on{color:#ffc4d3;text-shadow:0 0 16px rgba(255,110,150,.8)}
#utPop{position:absolute;left:50%;bottom:196px;transform:translate(-50%,8px);z-index:3;width:max-content;max-width:92%;text-align:center;color:#fff;background:rgba(26,10,22,.7);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-radius:16px;padding:8px 20px 10px;opacity:0;pointer-events:none;transition:opacity .4s,transform .4s}#utPop.on{opacity:1;transform:translate(-50%,0)}#utPop b{display:block;font-size:18px;font-weight:900;line-height:1.45}#utPop span{font-size:13.5px;font-weight:600;line-height:1.6;display:block;color:#ffdbe3}#utPop span:empty{display:none}
#utAct{position:absolute;left:50%;bottom:14px;width:min(820px,calc(100% - 24px));transform:translateX(-50%);z-index:3}.ut-r1{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px}#utV{display:flex;gap:4px;padding:4px;border-radius:18px;background:rgba(26,10,22,.66);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px)}#utV button{border:0;border-radius:14px;width:50px;height:46px;font:inherit;font-weight:900;font-size:19px;color:#ffe6ec;background:none;cursor:pointer}#utV button.on{background:#fff;color:#8d2342;box-shadow:0 4px 14px rgba(0,0,0,.35)}
.ut-bt{display:flex;gap:8px}.ut-bt button{border:0;border-radius:18px;font:inherit;font-weight:900;font-size:15px;min-height:54px;padding:6px 18px;cursor:pointer;white-space:nowrap;color:#fff}#utSong{background:linear-gradient(100deg,#ff8fae,#ea4d7c 60%,#c23a86);box-shadow:0 8px 22px rgba(200,50,110,.42)}#utGo{background:rgba(26,10,22,.7);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.35)}.ut-bt button:active{transform:translateY(2px)}
#utKb{position:relative;display:flex;gap:3px;height:112px;touch-action:none;padding:6px 6px 7px;border-radius:16px;background:linear-gradient(#3b1b28,#1d0c14);box-shadow:0 12px 26px rgba(0,0,0,.45)}#utKb button{font:inherit;cursor:pointer;touch-action:none;-webkit-touch-callout:none}#utKb .w{flex:1;border:0;border-radius:3px 3px 9px 9px;background:linear-gradient(#e9e4de,#fffdfa 22%,#f4efe8);box-shadow:inset 0 -5px 0 #d5cbc0,0 2px 3px rgba(0,0,0,.4);display:flex;align-items:flex-end;justify-content:center;padding:0 0 10px;color:#7c5a63;font-weight:800;font-size:13px}#utKb .w.on{background:linear-gradient(#ffd3de,#ff9fb8);box-shadow:inset 0 -2px 0 #e06a8b;color:#7a1737}#utKb .b{position:absolute;top:6px;height:58%;transform:translateX(-50%);z-index:2;border:0;border-radius:2px 2px 6px 6px;background:linear-gradient(#4a4348,#17131a 80%);box-shadow:inset 0 -4px 0 #0b090c,0 3px 5px rgba(0,0,0,.55);padding:0}#utKb .b.on{background:linear-gradient(#ff7ea0,#d63a68);box-shadow:inset 0 -2px 0 #a22048}
#utBar{position:absolute;left:0;bottom:0;height:5px;width:0;z-index:4;background:linear-gradient(90deg,#ffd0a0,#ff7a9d,#c94bb0);transition:width .8s}
#view3d.og{position:fixed;inset:0;height:100vh!important;z-index:2147483000;border-radius:0;margin:0}#view3d.og>*:not(canvas){display:none!important}
.ut-row{display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center;margin-top:12px}.ut-gp{display:flex;flex-wrap:wrap;gap:6px;align-items:center}.ut-gp>small{font-size:12px;font-weight:800;color:var(--ink-2);margin-right:2px}.ut-gp button{border:1.5px solid var(--line);background:#fff;border-radius:99px;font:inherit;font-size:13.5px;font-weight:800;color:var(--ink);min-height:44px;padding:5px 15px;cursor:pointer;white-space:nowrap}.ut-gp button.on{background:#8d2342;border-color:#8d2342;color:#fff}
.ut-sls{display:grid;grid-template-columns:1fr 1fr;gap:4px 26px;margin-top:14px}.ut-sl p{display:flex;justify-content:space-between;align-items:baseline;gap:8px;margin:0;font-weight:800;font-size:14px}.ut-sl p span:last-child{font-size:15px;color:#8d2342}.ut-sl input{width:100%;height:36px;margin:2px 0 0;accent-color:#d6416c;touch-action:pan-y}
#utLast{background:linear-gradient(110deg,#fdeef2,#eef4fc);border-radius:14px;padding:11px 16px 12px;margin:14px 0 0;line-height:1.7;font-size:14.5px}#utLast b{display:block;font-size:17px;color:#8d2342}#utLast p{margin:0}
.ut-ch{margin-top:16px;border:1.5px solid var(--line);border-radius:16px;padding:13px 14px 12px}.ut-ch h3{margin:0 0 2px;font-size:15.5px}.ut-ch>p{margin:0 0 6px;font-size:12.5px;color:var(--ink-2);line-height:1.6}#utCh{min-height:236px}.ut-lg{display:flex;flex-wrap:wrap;gap:4px 16px;margin:6px 0 0!important;font-size:12.5px!important;font-weight:700}.ut-lg i{display:inline-block;width:12px;height:12px;border-radius:4px;margin-right:5px;vertical-align:-1px}
.ut-tw{overflow-x:auto}.ut-tb{width:100%;border-collapse:collapse;font-size:14px;margin:8px 0 14px}.ut-tb th,.ut-tb td{border:1px solid var(--line);padding:8px 10px;text-align:left}.ut-tb th{background:#fbeaef}.article .seo-refs li{overflow-wrap:anywhere}
@media (max-width:820px){.ut-bt button{padding:6px 13px;font-size:14px}#utV button{width:44px}}
@media (max-width:640px){#view3d.ut-st{height:min(82vh,660px);margin:0 -10px;width:calc(100% + 20px)}#utHud{left:10px;top:10px;padding:5px 2px 6px}#utHud div{padding:0 8px}#utHud div:first-child{min-width:62px}#utHud div:nth-child(2){min-width:84px}#utHud b{font-size:18px}#utHud small{font-size:10.5px}#utHud em{font-size:11px}.ut-ic{right:10px;top:104px;flex-direction:column}#utLy{font-size:23px;bottom:214px;padding:4px 16px 6px}#utLy.on~#utPop{bottom:266px}#utAct{bottom:10px;width:calc(100% - 14px)}.ut-r1{flex-direction:column-reverse;gap:6px;margin-bottom:6px}#utV{width:100%}#utV button{flex:1;height:44px}.ut-bt{width:100%}.ut-bt button{flex:1;min-height:46px;border-radius:15px}#utKb{height:92px;padding:5px;gap:2px}#utKb .w{padding-bottom:8px}#utPop{bottom:212px;padding:7px 14px 8px}#utPop b{font-size:16px}#utPop span{font-size:12.5px}.ut-gp button{padding:5px 12px;font-size:13px}.ut-row{gap:10px}.ut-sls{grid-template-columns:1fr}#utCh{min-height:210px}.ut-tb{font-size:13px}.ut-tb th,.ut-tb td{padding:8px 7px}}
</style>
"""

BODY = r"""
  <section class="panel ut">
    <div id="view3d" class="ut-st" role="img" aria-label="赤い幕の舞台で、すきとおったガラスのような人が、銀色のマイクの前で歌っている3D。肺、気管、声帯、舌、歯が見え、息が光のつぶになって口から出ていく">
      <div class="load">歌い手のじゅんび中…</div>
      <div id="utHud"><div><small>声の高さ</small><b id="utN">–</b></div><div><small>声帯のふるえ</small><b id="utF">0</b><em>回/秒</em></div><div><small>のこりの息</small><b id="utB">50</b><em>%</em></div></div>
      <div class="ut-ic"><button type="button" id="utShot" aria-label="写真を保存">📷</button><button type="button" id="utSnd" aria-label="音を出す・消す" aria-pressed="true">🔊</button></div>
      <div id="utLy" aria-hidden="true"></div>
      <div id="utPop" aria-live="polite"></div>
      <div id="utAct"><div class="ut-r1"><div id="utV" role="group" aria-label="口の形（母音）"></div><div class="ut-bt"><button type="button" id="utSong">🌸 さくらさくら</button><button type="button" id="utGo">▶ 通しで見る</button></div></div><div id="utKb" role="group" aria-label="歌う高さをえらぶ鍵盤"></div></div>
      <div id="utBar"></div>
    </div>

    <div class="ut-row">
      <div class="ut-gp" id="utCam" role="group" aria-label="見る場所"><small>見る場所</small><button type="button" data-v="full">全身</button><button type="button" data-v="mouth">口の中</button><button type="button" data-v="fold">声帯</button><button type="button" data-v="lung">肺</button></div>
      <div class="ut-gp" id="utTy" role="group" aria-label="歌う人"><small>歌う人</small><button type="button" data-v="woman">女の人</button><button type="button" data-v="man">男の人</button><button type="button" data-v="child">子ども</button></div>
      <div class="ut-gp"><button type="button" id="utNm" aria-pressed="false">名前を出す</button><button type="button" id="utMic">🎤 自分の声で動かす</button></div>
    </div>
    <div class="ut-sls"><div class="ut-sl"><p><span>声の大きさ</span><span id="utLoudV"></span></p><input type="range" id="utLoud" min="20" max="100" value="70" aria-label="声の大きさ"></div><div class="ut-sl"><p><span>ゆれ（ビブラート）</span><span id="utVibV"></span></p><input type="range" id="utVib" min="0" max="100" value="50" aria-label="声のゆれの大きさ"></div></div>
    <div id="utLast"><b id="utT"></b><p id="utD"></p></div>

    <div class="ut-ch"><h3>いまの声に、どんな音が入っている？</h3><p>1つの声には、たくさんの高さの音がまざっています。青い線が高いところほど、口の形のおかげでよくひびきます。</p><div id="utCh"></div><p class="ut-lg"><span><i style="background:#e2435b"></i>声の高さ</span><span><i style="background:#f08a3c"></i>いっしょに出ている高い音</span><span><i style="background:#2b7fc4"></i>口の形のひびきやすさ</span></p></div>
    <p class="ut-note">🎤 マイクは、声の高さを調べるためだけに使います。声は録音せず、どこにも送りません。</p>
    <div style="text-align:center;margin-top:18px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="actions"><button class="btn btn-x" id="shareBtn" type="button">𝕏 でシェア</button></div>
  </section>
"""


def build():
    # 共通の枠（頭・上の帯・下の帯）は、公開ずみのロケットのページと同じ作り
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import gen_rocket_mado as R
    for s, _, _ in REL: assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンクのページがありません: {s}"
    md = hashlib.md5()
    for f in ("view3d.js", "ui.js", "body.js", "mouth.js", "larynx.js", "voice.js", "voice-worklet.js", "tract.js", "song.js"): md.update(io.open(os.path.join(ROOT, "sims", SLUG, f), "rb").read())
    ver = md.hexdigest()[:8]
    R.SLUG, R.NAME, R.CAT, R.REQ, R.TITLE, R.DESC, R.OG_T, R.OG_D, R.LEAD, R.NOTE = SLUG, NAME, CAT, REQ, TITLE, DESC, OG_T, OG_D, LEAD, NOTE
    R.FAQ, R.REL, R.ARTICLE, R.REFS, R.STYLE, R.BODY, R.STOPS, R.TIMES = FAQ, REL, ARTICLE, REFS, STYLE, BODY, [], []
    real = io.open
    class IO:   # もとの版番号の計算（ロケットの部品名）をよける
        def __getattr__(s, k): return getattr(io, k)
        def open(s, p, *a, **k): return real(p if os.path.isfile(p) else os.path.join(ROOT, "sims", SLUG, "view3d.js"), *a, **k)
    R.io = IO(); h = R.build()
    h = re.sub(r'<script type="module" src="view3d\.js\?v=\w+"></script>', f'<script type="module" src="ui.js?v={ver}"></script>', h)
    h = h.replace("rm-req", "ut-req").replace('class="rm-note"', 'class="ut-note"')
    assert "rm-" not in h.replace("form-", ""), "ロケットの部品の名前が残っています"
    return h


if __name__ == "__main__":
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    h = build(); io.open(out, "w", encoding="utf-8", newline="\n").write(h)
    print("wrote", out, len(h))
