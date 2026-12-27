# -*- coding: utf-8 -*-
"""作曲オルゴール 3D（リクエスト「音楽を作る　自分で歌詞も入れる」）。 python3 scripts/gen_sakkyoku_3d.py → python3 scripts/_patch_fig3d.py sakkyoku-3d"""
from _kit_page import a, group, tg, btn, slider, chart, save
U = dict(b="https://en.wikipedia.org/wiki/Music_box", m="https://ja.wikipedia.org/wiki/%E3%83%A2%E3%83%BC%E3%83%A9", e="https://en.wikipedia.org/wiki/Euler%E2%80%93Bernoulli_beam_theory", c="https://en.wikipedia.org/wiki/Major_chord")
LY = [("星の夜", "ほしのふるよる きみとあるいた しろいいきが そらにとけた"), ("朝のパン", "おはようのそら ぱんのにおいが まどをあけたら きょうがはじまる"), ("たんじょうび", "おめでとうきみ ろうそくふいて わらうかおみて ぼくもうれしい")]
ED = '<div class="sk-in"><label for="skL">① 歌詞を入れる <small>ひらがな・カタカナで。文のくぎりは、スペースで空ける</small></label><div class="sk-f"><input id="skL" type="text" maxlength="60" autocomplete="off" enterkeyhint="done"><button type="button" class="kx-bt" id="kMake">✨ おまかせで作曲</button></div><p id="skM" aria-live="polite"></p><div class="sk-ex"><small>れい</small>' + "".join(f'<button type="button" data-ly="{t}">{n}</button>' for n, t in LY) + '</div></div><div class="sk-ed"><div class="sk-h"><b>② 音を直す</b><small>マスを押すと、音が置けます。もう1度押すと消えます。黄色い行は、伴奏と合う音です</small></div><div class="sk-br">' + "".join(f'<button type="button" data-bar="{i}">{i+1}小節目</button>' for i in range(4)) + '<button type="button" id="kClear">ぜんぶ消す</button></div><div class="sk-g"><canvas id="skN" aria-hidden="true"></canvas><div id="skW"><canvas id="skG" tabindex="0" role="application" aria-label="音の表。たてが音の高さ、よこが時間。矢印キーで動かし、エンターキーで音を置く・消す"></canvas></div></div></div>'
P = dict(slug="sakkyoku-3d", name="作曲オルゴール 3D", cat="あそぶ・実験", req="音楽を作る　自分で歌詞も入れる", wait="オルゴールの じゅんび中",
  title="作曲オルゴール 3D｜自分の歌詞を歌ってくれる曲づくり｜シミュラボ",
  desc="自分で書いた歌詞を、3Dのオルゴールの人形が歌ってくれる無料の作曲シミュレーター。おまかせ作曲のボタンと、マスを押すだけの音の表で、楽譜が読めなくても曲が作れます。伴奏・声・速さも選べます。",
  og_t="作曲オルゴール 3D｜あなたの歌詞を、人形が歌う", og_d="歌詞を入れて、ボタンを押すだけ。金の円筒にピンが立ち、あなたの曲が鳴りだします。",
  lead="ひらがなで歌詞を書くと、金の円筒にピンが立って、陶器の人形が歌ってくれます。楽譜が読めなくても大丈夫。音の表をさわって、あなただけの1曲を作ってみましょう。",
  note="入れた歌詞は、この画面の中だけで使います。どこにも送りません。歌声は録音ではなく、のどと口の形から計算した音なので、聞き取りにくい言葉もあります。",
  theme=dict(ac="#2c3f9e", a1="#4d6fe0", a2="#2a3f9e", bg="linear-gradient(180deg,#0b1236,#1c2c6e 60%,#5a3a5e)", pn="rgba(14,16,46,.70)", tn="#fff4dc", sb="#ffe0a2"),
  aria="星空の絵のふたが開いた、木のオルゴールの3D。金の円筒に、歌詞の文字とピンがならび、鋼の歯をはじく。うしろの台の上で、青いドレスの陶器の人形が口を開けて歌っている",
  hud=[("いまの音", "—", ""), ("いまの文字", "—", ""), ("曲の音", "26", "音")],
  act=btn("kGo", "▶ 演奏する（音が出ます）") + btn("kAuto", "▶ 通しで見る", "sub"),
  rows=ED + '<div class="kx-row">' + group("acc", "伴奏", [("bright", "あかるい"), ("soft", "やさしい"), ("sad", "せつない"), ("none", "なし")]) + group("who", "歌う声", [("woman", "女の人"), ("man", "男の人"), ("child", "子ども"), ("none", "歌なし")]) + '</div><div class="kx-row">' + group("scale", "おまかせで使う音", [("5", "5つの音"), ("7", "7つの音")]) + group("cam", "見る場所", [("all", "ぜんぶ"), ("cyl", "円筒"), ("comb", "鋼の歯"), ("doll", "人形"), ("gear", "歯車")]) + '</div><div class="kx-sls">' + slider("bpm", "速さ", 60, 132, 2, 92) + "</div>",
  after=chart("skA", "合う音は、波の形がそろう", '<span id="skAn">伴奏の音と、歌の音を重ねた波です。</span>', [("#d9b25a", "伴奏の音"), ("#9db3ee", "歌の音"), ("#2c4bb0", "重ねた波")]) + chart("skB", "歯を短くすると、音が高くなる", "青い点は、あなたの曲で使っている音です。長さが半分になると、高さは4倍になります。", [("#b0762a", "計算"), ("#2c4bb0", "曲の音")]),
  css=".sk-in,.sk-ed{border:1.5px solid #d9dcee;border-radius:14px;padding:12px 14px;margin:14px 0 0;background:#fbfbff}.sk-in label,.sk-h b{display:block;font-weight:800;color:#22306f;font-size:15px}.sk-in small,.sk-h small{font-weight:500;color:var(--ink-2);font-size:12.5px;line-height:1.6}.sk-f{display:flex;gap:8px;margin-top:8px;flex-wrap:wrap}.sk-f input{flex:1 1 260px;min-width:0;font-size:17px;padding:11px 12px;border:1.5px solid #aeb6dc;border-radius:10px;background:#fff;color:#1b2246}.sk-f .kx-bt{flex:0 0 auto}#skM{margin:8px 0 4px;font-size:13px;line-height:1.7;color:#2b3b7c}#skM.ng{color:#a8321c;font-weight:700}.sk-ex{display:flex;gap:6px;flex-wrap:wrap;align-items:center}.sk-ex button,.sk-br button{border:1.5px solid #c3c9e6;background:#fff;color:#2b3b7c;border-radius:999px;padding:8px 13px;font-size:13px;font-weight:700;cursor:pointer;min-height:36px}.sk-br{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}.sk-br #kClear{margin-left:auto;color:#a8321c;border-color:#e6c3ba}.sk-g{display:flex;border:1.5px solid #c9cde6;border-radius:10px;overflow:hidden;background:#fff}#skN{flex:0 0 46px;background:#f4f5fc}#skW{flex:1 1 auto;min-width:0;overflow-x:auto;overflow-y:hidden;-webkit-overflow-scrolling:touch;overscroll-behavior-x:contain}#skG{display:block;cursor:pointer;touch-action:pan-x pan-y}#skG:focus{outline:none}#skW:focus-within{box-shadow:inset 0 0 0 2px #6f86e8}@media(min-width:1000px){.sk-br [data-bar]{display:none}}",
  faq=[
    ("楽譜が読めなくても、曲を作れますか？", "はい。歌詞を入れて「おまかせで作曲」を押すと、曲ができます。気に入らない所だけ、表のマスを押して直せます。"),
    ("漢字の歌詞は、使えますか？", "使えません。読み方が何通りもあるためです。ひらがなかカタカナで入れてください。"),
    ("歌詞は、何文字まで入りますか？", "1曲は32マスです。1つの文に7文字くらい、ぜんぶで4つの文にすると、歌いやすくなります。文が少ない時は、くり返して歌います。"),
    ("どの音を選べば、きれいに聞こえますか？", "黄色い行の音が、伴奏と合う音です。小節のはじめと、文の終わりに使うと、落ちついて聞こえます。"),
    ("作った曲は、保存できますか？", "いまは、曲の保存はできません。カメラのボタンで、オルゴールの写真は保存できます。"),
  ],
  rel=[("uta-koe", "🎤", "歌声のしくみ 3D"), ("waon-kenban-3d", "🎹", "和音と鍵盤 3D"), ("oto-gassei", "🎛️", "音をつくる"), ("rhythm-test", "🥁", "リズム感テスト"), ("mimi-nenrei", "👂", "耳年齢"), ("oekaki-3d", "🎨", "お絵かき 3D")],
  article=f"""
    <h2>歌詞の1文字が、1つの音になる</h2>
    <p>日本語の歌では、<b>ひらがな1文字に、1つの音</b>を付けるのが基本です。小さい「ゃ・ゅ・ょ」は、前の文字といっしょに1つと数えます。</p>
    <p>いっぽう、「ん」「っ」「ー」は、それだけで1つです。この数え方の単位を「拍（はく）」や「モーラ」と言います。俳句の五・七・五も、この数え方です（{a(U['m'], 'ウィキペディア：モーラ')}）。</p>
    <p>だから、歌詞の文字数がわかれば、必要な音の数もわかります。このページの「おまかせで作曲」も、まず歌詞の拍を数えています。</p>

    <h2>オルゴールは「音の並び」をピンでおぼえる</h2>
    <p>オルゴールの円筒には、小さなピンがたくさん立っています。円筒が回ると、ピンが<b>くしの形をした鋼の歯</b>をはじいて、音が鳴ります（{a(U['b'], 'ウィキペディア：オルゴール（英語）')}）。</p>
    <p>円筒の<b>横の場所</b>が音の高さ、<b>回る向きの場所</b>が鳴る時間です。つまり、円筒は丸めた楽譜です。下の「音の表」をくるっと丸めると、上の円筒になります。</p>
    <p>くしの形の歯を使う方法は、1796年に、ジュネーブの時計職人ファーブルが考えました。それまでの鐘を使うしかけより、ずっと小さく作れるようになりました。</p>

    <h2>歯が短いほど、高い音が出る</h2>
    <p>片方だけを止めた棒は、短いほど速くゆれます。太さや材料が同じなら、ゆれの速さは<b>長さの2乗に反比例</b>します（{a(U['e'], 'ウィキペディア：はりの理論（英語）')}）。</p>
    <p>長さを半分にすると、ゆれは4倍の速さになります。2つ上の「ド」の高さです。画面の歯の長さも、この計算で決めています。</p>

    <h2>「合う音」には、わけがある</h2>
    <p>ド・ミ・ソをいっしょに鳴らすと、気持ちよく聞こえます。3つの音のゆれの速さが、ほぼ<b>4：5：6</b>という、かんたんな比になっているからです（{a(U['c'], 'ウィキペディア：長三和音（英語）')}）。</p>
    <p>かんたんな比だと、波の山が何度もそろいます。反対に、ドとシのような組み合わせは、なかなかそろわず、にごって聞こえます。</p>
    <p>にごる音も、悪い音ではありません。通りすぎる音として少し使うと、つぎの合う音が、もっときれいに聞こえます。</p>

    <h2>はじめての作曲、5つのコツ</h2>
    <ol>
      <li><b>歌詞は、7文字くらいで区切る。</b> 1小節にちょうど入り、息つぎの時間もできます。</li>
      <li><b>小節のはじめは、黄色い行の音にする。</b> 伴奏と合うので、安心して聞こえます。</li>
      <li><b>となりの音へ、少しずつ動く。</b> 急に大きくとぶと、歌いにくくなります。</li>
      <li><b>いちばん高い音は、いちばん伝えたい言葉に。</b> 3小節目あたりに置くと、もり上がります。</li>
      <li><b>休みを入れる。</b> 「休み」の行を押すと、そこで音が止まります。</li>
    </ol>
    <p>発表する時は、自分で書いた歌詞を使いましょう。ほかの人が作った歌詞には、作った人の権利があります。</p>

    <h2>このページで決めたこと（めやす）</h2>
    <ul>
      <li>1曲は4小節で、1小節は8マスです。円筒が1回まわると、1曲が終わります。</li>
      <li>音は、つぎの音が来るまでのびます。長くても4マスまでです。</li>
      <li>「5つの音」では、ド・レ・ミ・ソ・ラだけを使います。ぶつかる音が少ないので、失敗しにくい並びです。</li>
      <li>歌声は、声の通り道の形から計算しています。録音は使っていません。しくみは「歌声のしくみ 3D」で見られます。</li>
      <li>本物のオルゴールは、人の声では歌いません。人形と声は、このページのくふうです。</li>
      <li>見やすいように、ピンと歯は、本物より大きくかいています。</li>
    </ul>
""",
  refs=[f"Music box（オルゴールのしくみと歴史） {a(U['b'])}", f"モーラ（文字の数え方） {a(U['m'])}", f"Euler–Bernoulli beam theory（棒のゆれ） {a(U['e'])}", f"Major chord（ド・ミ・ソの比） {a(U['c'])}"])
if __name__ == "__main__": save(P)
