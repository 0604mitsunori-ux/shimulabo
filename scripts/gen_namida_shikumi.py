# -*- coding: utf-8 -*-
"""なみだのしくみ 3D（リクエスト「もし『泣く』という概念が消えたら」）。 python3 scripts/gen_namida_shikumi.py → python3 scripts/_patch_fig3d.py namida-shikumi"""
from _kit_page import a, group, tg, btn, slider, chart, save
U = dict(nei="https://www.nei.nih.gov/eye-health-information/healthy-vision/how-eyes-work/how-tears-work", cc="https://my.clevelandclinic.org/health/body/tears", w="https://en.wikipedia.org/wiki/Tears", bl="https://en.wikipedia.org/wiki/Blinking", dry="https://en.wikipedia.org/wiki/Dry_eye_syndrome", ly="https://en.wikipedia.org/wiki/Lysozyme")
SEE = '''<div class="nm-see"><b>この目から見た景色</b><div class="nm-win"><svg id="nmSee" viewBox="0 0 640 300" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs><linearGradient id="ns1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6fb5ea"/><stop offset="1" stop-color="#e6f3fb"/></linearGradient><linearGradient id="ns2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fc06a"/><stop offset="1" stop-color="#5b9145"/></linearGradient></defs><rect width="640" height="300" fill="url(#ns1)"/><circle cx="530" cy="62" r="30" fill="#fff6cf"/><path d="M0 190 Q120 110 230 170 T460 150 T640 175 V300 H0Z" fill="#7fa3b8"/><path d="M0 220 Q160 170 330 215 T640 205 V300 H0Z" fill="url(#ns2)"/><g fill="#fff"><ellipse cx="150" cy="70" rx="52" ry="15"/><ellipse cx="180" cy="58" rx="34" ry="16"/><ellipse cx="380" cy="48" rx="44" ry="12"/></g><g><rect x="250" y="150" width="96" height="76" fill="#f7ead6"/><path d="M238 154 L298 108 L358 154Z" fill="#c9533c"/><rect x="286" y="184" width="24" height="42" fill="#7a5236"/><rect x="260" y="166" width="20" height="18" fill="#6fa6cc"/><rect x="318" y="166" width="20" height="18" fill="#6fa6cc"/></g><g><rect x="446" y="168" width="12" height="60" fill="#7a5a40"/><circle cx="452" cy="142" r="42" fill="#4f8a3f"/><circle cx="428" cy="158" r="26" fill="#5f9c49"/><circle cx="478" cy="160" r="27" fill="#478037"/></g><g font-family="Hiragino Sans,sans-serif" font-weight="800" text-anchor="middle"><rect x="70" y="176" width="120" height="58" rx="8" fill="#fff" stroke="#2a5f8f" stroke-width="4"/><rect x="126" y="234" width="8" height="40" fill="#6a7480"/><text x="130" y="216" font-size="30" fill="#24557f">なみだ</text></g></svg></div><p id="nmSeeT">はっきり見える</p></div>'''
P = dict(slug="namida-shikumi", name="なみだのしくみ 3D", cat="健康・カラダ", req="もし「泣く」という概念が消えたら", wait="目のじゅんび中",
  title="もしなみだが消えたら？ なみだのしくみ 3D シミュレーター｜シミュラボ",
  desc="もし「泣く」ことが世界から消えたら、目はどうなる？ 本物のような大きな目で、まばたきとなみだの膜、鼻へぬける通り道、かわいていく様子を見る無料3Dシミュレーター。",
  og_t="もし、なみだが\n消えたら？", og_d="目は1分もたたずにかわきます。本物のような3Dの目で、なみだの働きをたしかめよう。",
  lead="悲しい時、うれしい時、玉ねぎを切った時。人はなみだを流します。もし「泣く」ことが消えたら、困るのでしょうか。大きな目をのぞいて、なみだの働きをたしかめましょう。",
  note="なみだの量は文献の数字、かわく速さと、あふれるまでの量は<b>めやす</b>です。目の痛みや見えにくさが続く時は、眼科で相談してください。",
  theme=dict(ac="#2f74b5", a1="#5fb8f2", a2="#2f74c9", bg="linear-gradient(180deg,#6b3d30,#c98c72 60%,#f0d3c2)", pn="rgba(66,34,26,.6)", tn="#fdf0ea", sb="#ffe0d2"),
  aria="画面いっぱいの、本物のような茶色い目の3D。まつげとまぶたがまばたきし、目の表面のなみだの膜に窓がうつる。なみだのつぶがほおを流れ、すける表示では、なみだを作る所から鼻までの通り道が見える",
  hud=[("なみだの量", "1.2", "μL/分"), ("ぬれている所", "100", "%"), ("まばたきから", "0", "秒")],
  act=btn("kGo", "👁️ まばたき") + btn("kAuto", "▶ 通しで見る", True),
  rows='<div class="kx-row">' + group("kind", "なみだ", [("base", "いつもの"), ("emo", "感動した"), ("onion", "玉ねぎ"), ("zero", "なみだゼロ")]) + '</div><div class="kx-row">' + group("lay", "見え方", [("real", "そのまま"), ("film", "なみだの膜"), ("path", "通り道")]) + group("cam", "見る場所", [("face", "正面"), ("side", "ななめ"), ("close", "アップ"), ("path", "鼻まで")]) + '</div><div class="kx-sls">' + slider("gap", "まばたきの間", 2, 30, 1, 4) + "</div>" + SEE,
  after=chart("nmA", "目の表面の、ぬれている割合", "まばたきのたびに、もとにもどります。なみだがないと、もどりません。", [("#2f7fd0", "なみだあり"), ("#d0483a", "なみだゼロ")]),
  css=".nm-lb{position:absolute;inset:0;pointer-events:none;overflow:hidden}.nm-lb span{position:absolute;left:0;top:0;font-size:12px;font-weight:700;color:#fff;white-space:nowrap;opacity:0;transition:opacity .3s;text-shadow:0 1px 4px rgba(0,10,30,.9)}.nm-lb span::before{content:'';position:absolute;width:7px;height:7px;border-radius:50%;background:#8fd0ff;top:-4px;left:-4px;box-shadow:0 0 8px #6fc0ff}.nm-lb span.u::before{display:none}.nm-lb span.r{text-indent:12px}.nm-lb span.l{text-indent:12px}.nm-see{margin-top:14px}.nm-see>b{font-size:.9rem}.nm-win{margin-top:6px;border-radius:14px;overflow:hidden;aspect-ratio:32/11;background:#dcecf6}.nm-win svg{width:100%;height:100%;display:block;transform:scale(1.04);transition:filter .3s}.nm-see p{margin:6px 0 0;font-size:.9rem;font-weight:700;color:#2f5f8f}@media(max-width:640px){.nm-win{aspect-ratio:16/9}.nm-lb span{font-size:11px}}",
  faq=[
    ("なみだがなくなると、どうなりますか？", "目の表面がかわき、ひりひりして赤くなり、ものがぼやけて見えます。長くつづくと、目の表面に小さなきずがつき、ひどい時は見えにくさが残ることもあります。"),
    ("悲しいと、なぜなみだが出るのですか？", "くわしい理由は、まだ研究中です。体のストレスに関わる成分を外へ出す、まわりの人に気持ちを伝える、といった考えがあります。"),
    ("泣くと、鼻水が出るのはなぜですか？", "目がしらに、なみだの出口の小さな穴があります。そこから細い道を通って、鼻の中へ流れるからです。"),
    ("玉ねぎを切ると、なみだが出るのはなぜですか？", "目にしみる成分がとんでくるからです。それを洗い流すために、いつもよりずっとたくさんのなみだが出ます。"),
    ("画面を見ると目がかわくのはなぜですか？", "まばたきがへるからです。ふだんは1分に17回ほどですが、コンピューターを使う時は5〜7回というデータがあります。上のつまみで、まばたきの間を長くしてみてください。"),
  ],
  rel=[("shiryoku-test", "👁️", "視力検査"), ("doutai-shiryoku", "🏐", "動体視力"), ("uta-koe", "🎤", "うたの声のしくみ 3D"), ("tatsu-kaisu", "🪑", "1年で何回立つ？ 3D"), ("haisha-san-3d", "🦷", "歯医者さん 3D"), ("hone-kinniku", "🦴", "骨と筋肉の動き")],
  article=f"""
    <h2>泣かなくても、なみだは出ている</h2>
    <p>なみだには、3つの種類があります（{a(U['cc'], 'クリーブランド・クリニック')}）。</p>
    <ul>
      <li><b>いつものなみだ</b>：一日中、少しずつ出て、目をうるおします</li>
      <li><b>しげきのなみだ</b>：煙や玉ねぎ、ごみを洗い流します</li>
      <li><b>感情のなみだ</b>：悲しい時や、うれしい時に出ます</li>
    </ul>
    <p>だから「泣く」が消えた世界は、2つに分かれます。感情のなみだだけが消えた世界と、なみだがぜんぶ消えた世界です。</p>

    <h2>感情のなみだだけが消えたら</h2>
    <p>目の健康は、すぐには変わりません。いつものなみだが、目を守ってくれるからです。</p>
    <p>困るのは、気持ちの方かもしれません。感情のなみだの目的は、まだ研究中です。まわりの人に「助けて」と伝える、つながりを深める、という考えがあります。泣いている人に気づいて、声をかけることがへるかもしれません。これは想像です。</p>

    <h2>なみだがぜんぶ消えたら</h2>
    <p>こちらは大変です。上の「なみだゼロ」を押してみてください。</p>
    <p>なみだが足りないと、目はかわき、赤くなり、ぼやけます。つづくと、表面に小さなきずがつきます（{a(U['dry'], 'ドライアイの説明')}）。ものを見るには、目の表面がなめらかにぬれていないといけません。</p>

    <h2>うすい膜は、3つの層</h2>
    <p>まばたきをするたびに、なみだの膜が広がります（{a(U['nei'], 'アメリカ国立眼研究所')}）。厚さは、髪の毛よりずっとうすく、3つの層を足しても100分の1mmほどです。</p>
    <p>「なみだの膜」を押すと、にじ色が見えます。これは、いちばん外がわの油の層の色です。シャボン玉が色づくのと同じしくみで、ふだんは目立ちません。ここでは、見やすく強くしています。</p>

    <h2>ばい菌からも、守っている</h2>
    <p>なみだには、リゾチームという成分が入っています。ばい菌の外がわのかべをこわす働きがあります（{a(U['ly'], 'リゾチーム')}）。</p>
    <p>目は、体の中で外の空気にふれている、数少ないやわらかい場所です。なみだが、洗って、うるおして、守っています。</p>

    <h2>1日に、どのくらい？</h2>
    <p>いつものなみだは、1分に0.5〜2.2μL。1日では0.75〜1.1gほどです（{a(U['w'], 'なみだの量')}）。1μLは、1mLの1000分の1です。</p>
    <p>強いしげきがあると、1分に300μLまでふえることがあります。いつもの250倍ほどです。目がしらの穴から鼻へ流しきれず、ほおへあふれます。</p>

    <h2>このページで決めたこと（めやす）</h2>
    <ul>
      <li>「感動した」の量（1分に200μL）は、しげきのなみだより少し少ない量として決めました。人や場面で大きく変わります。</li>
      <li>まばたきを止めてから9秒でかわきはじめるとしました。部屋のかわき方や、人によって変わります。</li>
      <li>「なみだゼロ」では、かわく様子を早回しで見せています。</li>
      <li>通り道の太さや位置は、見やすく少し変えています。</li>
    </ul>
""",
  refs=[f"National Eye Institute（アメリカ国立眼研究所）なみだのしくみ {a(U['nei'])}", f"Cleveland Clinic なみだの種類と働き {a(U['cc'])}", f"なみだの量・層の厚さ {a(U['w'])}", f"まばたきの回数 {a(U['bl'])}", f"ドライアイ {a(U['dry'])}", f"リゾチーム {a(U['ly'])}"])
if __name__ == "__main__": save(P)
