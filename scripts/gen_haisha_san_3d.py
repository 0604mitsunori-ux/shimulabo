# -*- coding: utf-8 -*-
"""歯医者さん体験（リクエスト「歯医者さん」）のページを作る。 python3 scripts/gen_haisha_san_3d.py → そのあと python3 scripts/_patch_fig3d.py haisha-san-3d"""
import hashlib, io, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = "haisha-san-3d"
NAME = "歯医者さん体験 3D"
CAT = "健康・カラダ"
REQ = "歯医者さん"   # 読者のリクエスト（原文のまま）
TITLE = "歯医者さん体験 3D｜むし歯をけずって、つめて、光で固める治療シミュレーター｜シミュラボ"
DESC = ("歯医者さんになって、おく歯のむし歯を治す無料の3Dシミュレーター。診る・レントゲン・けずる・つめる・青い光で固める・みがくの流れと、"
        "むし歯がCOからC4まで進むようすを、歯の断面で見られます。")
OG_T = "歯医者さん体験\nむし歯を治そう"
OG_D = "けずって、つめて、青い光で固める。歯の中まで見える、歯医者さんの3D。"
LEAD = "白い歯の下で、むし歯はどこまで進んでいるのでしょう。歯医者さんになって、けずって、つめて、青い光で固めよう。歯の中も、のぞけます。"
NOTE = ("歯の大きさ・むし歯の広がり方・治療の流れは、しくみを見るための<b>めやす</b>です。本当の治療は、歯の状態や歯科医院によって変わります。"
        "<b>診断や治療の相談ではありません</b>。痛みや気になるところがあるときは、歯科医院で診てもらってください。")


def a(url, t=None): return f'<a href="{url}" target="_blank" rel="noopener">{t or url}</a>'


J = "https://www.jda.or.jp/park/"
U = dict(
    tooth=J + "function/index.html", caries=J + "trouble/index02.html", cure=J + "trouble/index02_02.html", prevent=J + "trouble/index02_03.html", crown=J + "trouble/index18.html",
    tools=J + "trouble/index21.html", numb=J + "trouble/index23.html", work=J + "dentistwork/dentistwork.html",
    kennet="https://kennet.mhlw.go.jp/information/information/teeth/h-02-004.html",
    stage="https://iiha.mhlw.go.jp/column2026_b.html",
    xray="https://www5.dent.niigata-u.ac.jp/~nisiyama/tooth-radiographic-anatomy.pdf",
    xray2="https://www5.dent.niigata-u.ac.jp/~nisiyama/radiology-endo-perio-handout.pdf",
    resin="https://www.pmda.go.jp/PmdaSearch/kikiDetail/ResultDataSetPDF/340177_229AFBZX00047000_A_02_01",
    edu="https://www.mhlw.go.jp/file/05-Shingikai-10803000-Iseikyoku-Ijika/0000118163.pdf",
)

FAQ = [
    ("むし歯は、自然に治りますか？", "穴があいてしまうと、自然にはもどりません。ただし、穴があく前の「CO」なら、フッ化物や毎日の歯みがきで、けずらずにもとにもどせることがあります。どの段階かは、歯科医院で診てもらわないとわかりません。"),
    ("痛くなければ、むし歯ではないのですか？", "いいえ。穴があいていても、痛みをあまり感じないことがあります。痛みが強く出るのは、神経まで進んでからのことが多いので、痛くなくても検診が役に立ちます。"),
    ("けずるとき、痛くないのですか？", "痛みが出そうなときは、先に麻酔をします。歯ぐきの表面にぬる麻酔や、注射の麻酔があります。治療中に痛いときは、手をあげるなどして知らせましょう。"),
    ("青い光は、何のためにあてるのですか？", "やわらかい樹脂を、かたくするためです。つめる樹脂には、青い光があたると固まる成分が入っています。光があたるまでは形を変えやすいので、歯の形に合わせてから固められます。"),
    ("レントゲンで、何がわかるのですか？", "歯と歯のあいだや、つめ物の下、根の先など、目で見えないところのようすです。むし歯で溶けた部分は、まわりより暗くうつります。ただし、ごく初期のむし歯は、レントゲンにうつりません。"),
    ("歯医者さんになるには、どうすればいいですか？", "大学の歯学部などで6年間学び、歯科医師国家試験に合格して免許を受けます。診療を行うには、そのあと1年以上の臨床研修も必要です。"),
]

REL = [("haisha-san", "🪥", "歯医者さん（歯みがきと、むし歯のしくみ）"), ("shika-keiei", "🏥", "歯科医院の経営シミュレーター"), ("hone-kinniku", "🦴", "骨と筋肉のしくみ"),
       ("panya-san", "🥐", "パン屋さん体験 3D"), ("nail-gradation", "💅", "ネイリスト体験 3D"), ("hansha-shinkei", "⚡", "反射神経テスト")]

ARTICLE = f"""
    <h2>歯は、3つの層でできている</h2>
    <p>歯の外がわは<b>エナメル質</b>。人の体の中で、いちばんかたいところです。モース硬度は6〜7で、水晶と同じくらいです（{a(U['tooth'], '日本歯科医師会「歯の構造」')}）。</p>
    <p>その内がわに、<b>象牙質</b>があります。エナメル質よりやわらかく、酸にも弱い層です。まん中には<b>歯髄</b>があり、神経と血管が通っています。ふつう「歯の神経」とよぶのは、ここです。</p>
    <p>根は、あごの骨にうまっています。骨と根のあいだにあるうすい膜が、かむ力を受け止めるクッションになります。</p>

    <h2>入り口は小さいのに、中で広がる</h2>
    <p>むし歯を作るのは、口の中の細菌が出す酸です。細菌は、食べ物の糖から酸を作ります。酸で歯の成分が溶け出すことを「脱灰」といいます（{a(U['caries'], '日本歯科医師会「むし歯」')}）。</p>
    <p>はじめに溶けるのはエナメル質です。おく歯のみぞは歯ブラシが届きにくく、むし歯になりやすい場所です。穴が象牙質まで届くと、そこは酸に弱いので、横にも広がります。</p>
    <p>だから、外から見ると小さな点でも、中は大きく溶けていることがあります。「むし歯の進み方」のつまみを、C2まで動かして見てください。</p>

    <h2>穴があく前なら、もどせることがある</h2>
    <p>むし歯の進み具合は、COからC4までに分けて表します（{a(U['stage'], '厚生労働省のコラム')}）。</p>
    <div class="hs-tw"><table class="hs-tb"><thead><tr><th>段階</th><th>歯のようす</th><th>おもな治し方</th></tr></thead><tbody>
    <tr><td><b>CO</b></td><td>穴があく前。白くにごる</td><td>けずらず、フッ化物と歯みがきでようすを見る</td></tr><tr><td><b>C1</b></td><td>エナメル質に穴</td><td>小さくけずって、つめる</td></tr><tr><td><b>C2</b></td><td>象牙質まで進む</td><td>けずって、つめる。大きいときは型をとる</td></tr><tr><td><b>C3</b></td><td>歯髄まで進む</td><td>神経を取り、根の中をつめて、かぶせる</td></tr><tr><td><b>C4</b></td><td>歯の頭がくずれ、根だけ</td><td>多くの場合、歯を抜く</td></tr></tbody></table></div>
    <p>COのうちは、溶けた成分が、だ液の働きで歯にもどることがあります。これが「再石灰化」です。歯科医院でフッ化物をぬり、家では歯みがきを続けます。長い時間がかかることもあります（{a(U['cure'], '日本歯科医師会「むし歯の治療法」')}）。</p>
    <p>酸で歯が溶けるときと、もどるときの細かい話は、<a href="../haisha-san/">歯医者さん（歯みがきのページ）</a>で見られます。</p>

    <h2>レントゲンで、むし歯が暗く見えるわけ</h2>
    <p>レントゲンの光（X線）は、かたくて密なものほど、通りにくくなります。歯では、エナメル質がいちばん通しにくく、白くうつります。次が象牙質と骨。神経の部屋は通りやすいので、黒っぽく見えます（{a(U['xray'], '新潟大学の資料')}）。</p>
    <p>むし歯で成分が溶け出すと、そこもX線が通りやすくなります。だから、まわりより<b>暗い影</b>になります。ただし、白くにごっただけの初期のむし歯は、レントゲンではわかりません。小さめに見えることも多いそうです（{a(U['xray2'], '新潟大学の講義資料')}）。</p>
    <p>そこで歯医者さんは、目で見ることと、影の写真を組み合わせて調べます。</p>

    <h2>白い樹脂が、青い光で固まる</h2>
    <p>小さなむし歯では、けずった穴に<b>コンポジットレジン</b>をつめることがあります。樹脂（プラスチック）に、セラミックなどの細かい粒をまぜた材料で、色は歯とほぼ同じです。特別な光をあてて固めます（{a(U['kennet'], '厚生労働省「健康日本21アクション支援システム」')}）。</p>
    <p>光は、深いところほど届きにくくなります。ある製品の説明書では、穴が深いときは<b>約2mmごと</b>に分けてつめ、そのつど光をあてるように書かれています。使う光は、440〜490nmの青い光です（{a(U['resin'], '医薬品医療機器総合機構が公開する添付文書')}）。</p>
    <p>上の「治療を見る」で、つめる→光→つめる→光と2回くり返すのは、このためです。</p>

    <h2>歯医者さんの道具</h2>
    <ul>
      <li><b>ミラー：</b>見えにくい歯のうらや、おく歯を映す小さな鏡</li>
      <li><b>探針：</b>先の細い道具。歯の表面のようすを調べる</li>
      <li><b>エアータービン：</b>先がとても速く回り、歯をけずる機械</li>
      <li><b>バキューム：</b>けずった粉を、水やだ液といっしょに吸い取る</li>
      <li><b>無影灯：</b>口の中に影ができにくいように作られた照明</li>
    </ul>
    <p>道具の説明は、{a(U['tools'], '日本歯科医師会「歯科の器材」')}を参考にしました。麻酔には、表面にぬるもの、歯ぐきに注射するものなどがあります（{a(U['numb'], '日本歯科医師会「歯科の麻酔」')}）。</p>

    <h2>歯医者さんになるには</h2>
    <p>大学の歯学部などで6年間学び、歯科医師国家試験に合格して、免許を受けます。そのあと、1年以上の臨床研修があります（{a(U['edu'], '厚生労働省の資料')}）。</p>
    <p>歯医者さんの多くは、自分で開いた歯科医院で働いています。治療のほかに、1歳6か月や3歳の健診、学校での検診なども受け持ちます（{a(U['work'], '日本歯科医師会「歯科医師の仕事」')}）。</p>

    <h2>むし歯をふせぐために、できること</h2>
    <ul>
      <li>歯と歯ぐきのさかい目に毛先をあて、小さく動かしてみがく</li>
      <li>歯と歯のあいだは、フロスや歯間ブラシでそうじする</li>
      <li>寝る前は、とくにていねいに。寝ているあいだは、だ液がへります</li>
      <li>痛みがなくても、定期的に検診を受ける</li>
    </ul>
    <p>くわしいみがき方は、{a(U['prevent'], '日本歯科医師会「むし歯の予防法」')}にあります。</p>

    <h2>このページで決めたこと（めやす）</h2>
    <ul>
      <li>歯の形と大きさ、層の厚さは、下のおく歯をもとに見やすく決めました。人によってちがいます。</li>
      <li>むし歯の広がり方は1つの例です。本当は、場所も形もさまざまです。</li>
      <li>「治療を見る」は、麻酔・ふた（ラバーダム）・接着剤をぬる手順などを、はぶいています。</li>
      <li>「自分で治す」でけずれる深さは、神経の手前で止まるようにしてあります。</li>
      <li>レントゲンの画面は、歯の形からX線の通りにくさを計算したものです。本物の写真ではありません。</li>
    </ul>
"""

REFS = [
    f"日本歯科医師会 テーマパーク8020「歯の構造と働き」{a(U['tooth'])}",
    f"日本歯科医師会 テーマパーク8020「むし歯」{a(U['caries'])}",
    f"日本歯科医師会 テーマパーク8020「むし歯の治療法」{a(U['cure'])}",
    f"日本歯科医師会 テーマパーク8020「さし歯・冠・ブリッジ」{a(U['crown'])}",
    f"厚生労働省「むし歯の治療」{a(U['kennet'])}",
    f"厚生労働省 いい歯の日コラム（むし歯の段階）{a(U['stage'])}",
    f"新潟大学「歯のX線解剖」{a(U['xray'])}",
    f"新潟大学「う蝕・歯周病のX線検査」{a(U['xray2'])}",
    f"医薬品医療機器総合機構「歯科充填用コンポジットレジン 添付文書」{a(U['resin'])}",
    f"厚生労働省「歯科医学教育を巡る近年の動き」{a(U['edu'])}",
]

STYLE = r"""
<style>
.hs-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:linear-gradient(100deg,#e8f8f6,#e6f3fa 60%,#eef1fb);border:1.5px solid #b9dfe0;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}.hs-req b{color:#1c7078;font-size:12.5px;white-space:nowrap}.hs-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px}
.hs-note{font-size:12.5px;line-height:1.7;color:var(--ink-2);margin:8px 0 12px}.panel.hs{padding-top:14px}[hidden]{display:none!important}
#view3d.hs-st{height:min(76vh,660px);background:linear-gradient(160deg,#dff1f0,#a9c9cc);box-shadow:0 18px 40px rgba(20,70,80,.24)}#view3d.hs-st .load{color:#17555c}
#hsCover{position:absolute;inset:0;z-index:6;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;background:linear-gradient(160deg,#dff1f0,#a9c9cc);color:#17555c;font-weight:800;font-size:15px;transition:opacity .5s}#hsCover i{font-style:normal;font-size:44px;animation:hsB 1.1s ease-in-out infinite alternate}#hsCover.off{opacity:0;pointer-events:none}@keyframes hsB{to{transform:translateY(-8px)}}@media (prefers-reduced-motion:reduce){#hsCover i{animation:none}}
#hsName{position:absolute;left:14px;top:12px;z-index:3;font-size:15px;font-weight:900;letter-spacing:.04em;color:#fff;background:rgba(10,42,48,.55);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);border-radius:99px;padding:6px 15px;pointer-events:none}
.hs-ic{position:absolute;right:58px;top:12px;z-index:3;display:flex;gap:6px}.hs-ic button{width:40px;height:40px;border:0;border-radius:50%;font-size:17px;color:#fff;background:rgba(8,34,40,.5);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);cursor:pointer}
#hsPop{position:absolute;left:50%;bottom:80px;transform:translate(-50%,8px);z-index:3;width:max-content;max-width:92%;text-align:center;color:#fff;background:rgba(8,38,44,.66);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-radius:16px;padding:8px 20px 10px;opacity:0;pointer-events:none;transition:opacity .4s,transform .4s}#hsPop.on{opacity:1;transform:translate(-50%,0)}#hsPop b{display:block;font-size:18px;font-weight:900;line-height:1.45}#hsPop span{font-size:13.5px;font-weight:600;line-height:1.6;display:block;color:#d3f2f0}#hsPop span:empty{display:none}
#hsAct{position:absolute;left:0;right:0;bottom:16px;z-index:3;display:flex;justify-content:center;gap:9px;pointer-events:none}#hsAct button{pointer-events:auto;border:0;border-radius:999px;font:inherit;font-weight:900;font-size:15.5px;min-height:50px;padding:10px 22px;cursor:pointer;white-space:nowrap;color:#0f4a52;background:rgba(248,255,254,.94);box-shadow:0 6px 18px rgba(6,40,48,.3)}#hsAct #hsMy{color:#fff;background:linear-gradient(100deg,#19b3a6,#1787b8 62%,#2c5fc0);box-shadow:0 8px 22px rgba(14,90,130,.42)}#hsAct button:active{transform:translateY(2px)}
#hsBar{position:absolute;left:0;bottom:0;height:5px;width:0;z-index:4;background:linear-gradient(90deg,#8ff0dd,#23b5c4,#2c6fd6)}
#hsStep{position:absolute;left:50%;top:14px;transform:translateX(-50%);z-index:3;display:flex;gap:4px;margin:0;padding:4px;list-style:none;background:rgba(8,38,44,.58);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-radius:99px;pointer-events:none}#hsStep li{font-size:12.5px;font-weight:800;color:rgba(255,255,255,.72);padding:5px 12px;border-radius:99px;white-space:nowrap}#hsStep li.ok{color:#8ff0dd}#hsStep li.on{background:#fff;color:#0f5a62}
#hsHud{--k:0;position:absolute;left:50%;top:12px;transform:translateX(-50%);z-index:3;width:min(300px,56%);color:#fff;background:rgba(8,38,44,.68);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-radius:16px;padding:8px 16px 11px;font-size:13px;font-weight:800;pointer-events:none}#hsHud p{display:flex;justify-content:space-between;align-items:baseline;margin:0}#hsHud b{font-size:22px;font-variant-numeric:tabular-nums}#hsHud i{display:block;height:7px;border-radius:9px;background:rgba(255,255,255,.2);overflow:hidden;margin-top:3px}#hsHud i::after{content:"";display:block;height:100%;width:calc(var(--k)*100%);border-radius:9px;background:linear-gradient(90deg,#8ff0dd,#3cc6e8)}#hsHud[data-s=drill] i::after{background:linear-gradient(90deg,#c98a45,#6d3b18)}#hsHud em{font-style:normal;display:block;font-size:12.5px;color:#ffd0c4;margin-top:6px}
#hsPip{position:absolute;right:14px;top:112px;width:216px;height:168px;z-index:2;border-radius:16px;box-shadow:0 0 0 3px rgba(255,255,255,.92),0 10px 26px rgba(6,40,48,.4);opacity:0;visibility:hidden;pointer-events:none}#hsPip.on{opacity:1;visibility:visible}#hsPip span{position:absolute;left:8px;bottom:7px;font-size:11.5px;font-weight:800;color:#fff;background:rgba(8,38,44,.66);border-radius:99px;padding:2px 10px}
#view3d .hs-t span{font-size:14px;font-weight:900}
#view3d.og{position:fixed;inset:0;height:100vh!important;z-index:2147483000;border-radius:0;margin:0}#view3d.og>*:not(canvas){display:none!important}
.hs-h{font-weight:800;font-size:14px;margin:18px 0 8px;display:flex;justify-content:space-between;align-items:baseline;gap:8px}.hs-h small{font-weight:600;font-size:12px;color:var(--ink-2)}
#hsLv{display:grid;grid-template-columns:repeat(5,1fr);gap:8px}#hsLv button{border:2px solid var(--line);background:#fff;border-radius:14px;padding:8px 4px 9px;font:inherit;color:var(--ink);cursor:pointer;min-width:0;line-height:1.35}#hsLv b{display:block;font-size:19px;font-weight:900;color:#1c7078}#hsLv span{display:block;font-size:12.5px;font-weight:700}#hsLv button.on{border-color:#1c97a4;background:#e9f8f7}
#hsS{width:100%;height:38px;margin:6px 0 0;accent-color:#1787a8;touch-action:pan-y}.hs-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:6px}.hs-row button{border:1.5px solid var(--line);background:#fff;border-radius:99px;font:inherit;font-size:14px;font-weight:800;color:var(--ink);min-height:46px;padding:6px 17px;cursor:pointer;white-space:nowrap}.hs-row button.on{background:linear-gradient(100deg,#19a99e,#1b7fb4);border-color:transparent;color:#fff}.hs-row #hsFix{background:linear-gradient(100deg,#ff9f6a,#f0697a);border-color:transparent;color:#fff}.hs-row button:disabled{opacity:.6}
#hsLast{background:linear-gradient(110deg,#ecf9f8,#eaf3fb);border-radius:14px;padding:12px 16px 13px;margin:12px 0 0;line-height:1.7;font-size:14.5px}#hsLast b{display:block;font-size:17px;color:#145a63}#hsLast p{margin:2px 0 0}#hsLast .c{font-weight:700;color:#8a3d2a}#hsLast .c i{font-style:normal;font-size:12px;background:#f4866f;color:#fff;border-radius:99px;padding:2px 10px;margin-right:8px}
.hs-tw{overflow-x:auto}.hs-tb{width:100%;border-collapse:collapse;font-size:14px;margin:8px 0 14px}.hs-tb th,.hs-tb td{border:1px solid var(--line);padding:8px 10px;text-align:left}.hs-tb th{background:#e2f3f3;white-space:nowrap}.hs-tb td:first-child{white-space:nowrap}.article .seo-refs li{overflow-wrap:anywhere}
@media (max-width:900px){#view3d[data-m=auto] #hsName{display:none}#hsStep{left:12px;transform:none;top:12px}#hsStep li{padding:5px 9px;font-size:12px}}
@media (max-width:640px){#view3d.hs-st{height:min(70vh,560px);margin:0 -10px;width:calc(100% + 20px)}#hsName{font-size:13.5px;padding:6px 13px;left:10px}#view3d[data-m=self] #hsName,#view3d[data-m=auto] .cine-zoom{display:none}#hsPop{bottom:70px;padding:7px 15px 8px}#hsPop b{font-size:16px}#hsPop span{font-size:12.5px}#hsAct{bottom:12px;gap:6px}#hsAct button{font-size:13.5px;padding:9px 12px;min-height:48px}#hsStep{top:60px;left:50%;transform:translateX(-50%);padding:3px;gap:0}#hsStep li{padding:4px 7px;font-size:11px}#hsHud{left:10px;transform:none;top:10px;width:170px;padding:6px 13px 9px;font-size:12px}#hsHud b{font-size:19px}#hsPip{width:128px;height:102px;right:10px;top:110px}#hsPip span{font-size:10.5px;left:5px;bottom:5px}#hsLv{gap:5px}#hsLv button{padding:7px 1px 8px}#hsLv b{font-size:17px}#hsLv span{font-size:11px;letter-spacing:-.02em}.hs-row button{padding:6px 14px;font-size:13px}}
@media (max-width:384px){#hsAct{gap:4px}#hsAct button{font-size:13px;padding:9px 9px}}
</style>
"""

BODY = r"""
  <section class="panel hs">
    <div id="view3d" class="hs-st" role="img" aria-label="口の中の3D。下のおく歯のまん中に茶色いむし歯の穴があり、歯医者さんのミラーと細い道具が近づいている。治療を進めると、けずって、つめて、もとの歯にもどる">
      <div class="load">診療室のじゅんび中…</div>
      <div id="hsName"></div>
      <div class="hs-ic"><button type="button" id="hsShot" aria-label="写真を保存">📷</button><button type="button" id="hsSnd" aria-label="音を出す・消す">🔇</button></div>
      <ol id="hsStep" hidden aria-label="治療の流れ"></ol>
      <div id="hsHud" hidden><p><span id="hsHn"></span><span><b id="hsHv">0</b>%</span></p><i></i><em id="hsWarn" hidden></em></div>
      <div id="hsPip" aria-hidden="true"><span>横から見たところ</span></div>
      <div id="hsPop" aria-live="polite"></div>
      <div id="hsAct"><button type="button" id="hsGo">▶ 治療を見る</button><button type="button" id="hsMy">🦷 自分で治す</button><button type="button" id="hsSkip" hidden>おまかせで進む ▶</button><button type="button" id="hsRm">🛋 診療室</button></div>
      <div id="hsBar"></div>
    </div>

    <p class="hs-h">むし歯の進み方<small>歯を半分に切って見る</small></p>
    <div id="hsLv" role="group" aria-label="むし歯の段階"></div>
    <input type="range" id="hsS" min="0" max="4" step="0.05" value="2" aria-label="むし歯の進み具合">
    <div class="hs-row"><button type="button" id="hsFix">🩺 この段階の治し方を見る</button><button type="button" id="hsX" aria-pressed="false">🩻 レントゲン</button><button type="button" id="hsIn" aria-pressed="false">🔍 歯の中を見る</button></div>
    <div id="hsLast"><b id="hsT"></b><p id="hsD"></p><p class="c"><i>治し方</i><span id="hsC"></span></p></div>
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
    for f in ("view3d.js", "ui.js", "teeth.js", "mat.js", "hero.js", "stage.js"): md.update(io.open(os.path.join(ROOT, "sims", SLUG, f), "rb").read())
    ver = md.hexdigest()[:8]
    R.SLUG, R.NAME, R.CAT, R.REQ, R.TITLE, R.DESC, R.OG_T, R.OG_D, R.LEAD, R.NOTE = SLUG, NAME, CAT, REQ, TITLE, DESC, OG_T, OG_D, LEAD, NOTE
    R.FAQ, R.REL, R.ARTICLE, R.REFS, R.STYLE, R.BODY, R.STOPS, R.TIMES = FAQ, REL, ARTICLE, REFS, STYLE, BODY, [], []
    real = io.open
    class IO:   # もとの版番号の計算（ロケットの部品名）をよける
        def __getattr__(s, k): return getattr(io, k)
        def open(s, p, *a, **k): return real(p if os.path.isfile(p) else os.path.join(ROOT, "sims", SLUG, "view3d.js"), *a, **k)
    R.io = IO(); h = R.build()
    h = re.sub(r'<script type="module" src="view3d\.js\?v=\w+"></script>', f'<script type="module" src="ui.js?v={ver}"></script>', h)
    h = h.replace("rm-req", "hs-req").replace('class="rm-note"', 'class="hs-note"')
    assert "rm-" not in h.replace("form-", ""), "ロケットの部品の名前が残っています"
    return h


if __name__ == "__main__":
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    h = build(); io.open(out, "w", encoding="utf-8", newline="\n").write(h)
    print("wrote", out, len(h))
