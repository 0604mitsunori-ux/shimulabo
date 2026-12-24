# -*- coding: utf-8 -*-
"""「犬の目線で過ごす」（リクエスト 60fe4218b1）のページを書き出す。
   python -X utf8 scripts/gen_inu_mesen.py  →  python -X utf8 scripts/_patch_fig3d.py inu-mesen
   主役の3D = sims/inu-mesen/view3d.js、解説の図 = sims/inu-mesen/figs.js。数字と計算はこのページの window.IM だけが持つ
   ヘッダー・フッター・構造化データは scripts/gen_juuoku_nengo.py と同じ作り"""
import html as H, io, json, os, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "inu-mesen"
NAME = "犬の目線で過ごす"
CAT = "ふしぎ・現象"
REQ = "犬の目線で過ごす"   # 読者のリクエスト（原文のまま）
TITLE = "犬の目線で過ごす 3D｜犬の見え方（色・視力・視野）とにおいの世界を、家と公園で体験｜シミュラボ"
DESC = ("犬には世界がどう見える？ボタン1つで目の高さが下がり、犬の目線で家の中と公園を歩ける無料の3Dシミュレーター。赤いボールが芝生にまぎれる色の見え方、ぼやけ、約240°の視野、夜の明るさを人と左右で比べられます。"
        "においの道すじや、犬の1日も。数字は論文と獣医の資料をもとにしています。")
OG_T = "犬の目線で\n1日すごしてみた"
OG_D = "赤いボールが消える？ 机の下はトンネル？ カメラがすーっと下がって、犬の見え方で家と公園を歩ける3D。"
LEAD = "ボタンを押すと、目の高さがすーっと下がって、犬の目線に入れかわります。家から公園まで歩いて、色・におい・1日のすごし方を、犬の側から見てみましょう。"
NOTE = "目の高さ・色の計算・細かさの比・見える広さは、論文と獣医の資料の数字です。ぼかしの強さ、夜の明るさ、においの見た目と消える速さ、1日の場面は、見やすくするための設定（めやす）です。犬が本当にどう感じているかは、まだだれにも分かりません。"


def a(url, t=None): return f'<a href="{url}" target="_blank" rel="noopener">{t or url}</a>'


U = dict(
    byo="https://link.springer.com/article/10.3758/s13423-017-1404-7",
    neitz="https://doi.org/10.1017/s0952523800004430",
    sini="https://pmc.ncbi.nlm.nih.gov/articles/PMC5717654/",
    kasp="https://pmc.ncbi.nlm.nih.gov/articles/PMC3730601/",
    lind="https://pmc.ncbi.nlm.nih.gov/articles/PMC5716585/",
    vin="https://www.vin.com/doc/?id=3844144",
    dvm="https://www.dvm360.com/view/vision-in-dogs-and-cats",
    jen="https://pmc.ncbi.nlm.nih.gov/articles/PMC8375464/",
    hu="https://hu.gatech.edu/wp-content/uploads/2022/06/Hu22-olfaction_scaling.pdf",
    jenk="https://www.frontiersin.org/journals/veterinary-science/articles/10.3389/fvets.2018.00056/full",
    con="https://pmc.ncbi.nlm.nih.gov/articles/PMC6350102/",
    hep="https://doi.org/10.1093/chemse/bji023",
    crav="https://pmc.ncbi.nlm.nih.gov/articles/PMC2871809/",
    lsu="https://www.lsu.edu/vetmed/deafness/hearingrange.php",
    rehn="https://doi.org/10.1016/j.applanim.2010.11.015",
    iso="https://pmc.ncbi.nlm.nih.gov/articles/PMC10705200/",
    bern="https://doi.org/10.1016/j.beproc.2014.02.011",
    vie="https://doi.org/10.1002/(SICI)1520-6378(199908)24:4%3C243::AID-COL5%3E3.0.CO;2-3",
)

FAQ = [
    ("犬には世界がどう見えていますか？", "青と黄色を中心にした、少しぼやけた、横に広い世界だと考えられています。色を感じる細胞は人の3種類に対して2種類、細かい物を見分ける力は人の約3〜4分の1、見える広さは人の約180°に対して約240°という資料があります。ただし、犬が心の中でどう感じているかは分かっていません。"),
    ("犬は白黒の世界を見ているのですか？", "いいえ。犬の目には、青に強い細胞と、黄色から黄緑に強い細胞の2種類があり、色を見分けられることが実験で確かめられています。人の「赤と緑を見分けにくいタイプ」の見え方に近いとされています。"),
    ("犬に見つけやすいボールの色は何色ですか？", "芝生の上なら、青いボールが見つけやすいと考えられます。このページの計算では、芝生との色のちがいは、赤いボールが人の目で93、犬の目では16まで下がります。青いボールは118と115で、ほとんど変わりません。形や動き、においも手がかりになるので、赤いボールで遊べないわけではありません。"),
    ("犬の視力はどれくらいですか？", "人の1.0にあたる「20/20」に対して、「20/75」くらいという見積もりがよく使われます。人が約23m先から見分けられる物を、犬は約6mまで近づくと見分けられる、という意味です。犬種や個体で大きくちがい、2017年の実験では、人との差は約3倍でした。"),
    ("犬は暗い所でも見えますか？", "少ない光で物の明るさをとらえるのは、人より得意だとされています。目の奥に光をはね返す「タペタム」という層があり、光を2回使えるからです。ただし、暗い所での細かさは、実験では人の方が上でした。まっ暗では、犬にも見えません。"),
    ("犬の鼻は人の何倍すごいですか？", "「1万〜10万倍」という数字がよく紹介されますが、においの種類と調べ方で大きく変わります。10頭の犬に同じにおいをかがせた実験では、4000万倍にうすめた所まで分かる犬から、15億倍にうすめた所まで分かる犬までいて、犬どうしでも約40倍の開きがありました。"),
    ("うちの犬の見え方も、このページと同じですか？", "同じとはかぎりません。顔の長さ、目のつき方、年れい、目の病気で変わります。このページは平均的な数字で作った、めやすの再現です。物にぶつかる、目が白いなど気になることがあれば、動物病院で相談してください。"),
]

REL = [("inu-to-asobu", "🎾", "犬とあそぼう"), ("inu-nadenade", "🐕", "犬なでシミュレーター"), ("pet-age", "🎂", "犬・猫の年齢を人間に換算"),
       ("shikikaku-test", "🎨", "色覚テスト"), ("mosquito-on", "👂", "モスキート音テスト"), ("shiryoku-test", "👁️", "視力テスト"), ("pet-jikan", "⏳", "ペットと過ごせる残り時間")]

ARTICLE = f"""
    <h2>犬には世界がどう見えている？（結論）</h2>
    <p>犬の目に映る世界は、<b>青と黄色が中心で、少しぼやけていて、横に広い</b>と考えられています。そのかわり犬は、<b>においと音</b>から、人には分からない情報をたくさん受けとっています。</p>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>くらべること</th><th>人</th><th>犬</th><th>出典</th></tr></thead><tbody>
      <tr><td>目の高さ（立っているとき）</td><td>約168cm</td><td>小型 約20cm／中型 約53cm／大型 約86cm</td><td>{a(U['byo'],'Byosiereほか 2018')}</td></tr>
      <tr><td>色を感じる細胞（錐体）</td><td>3種類</td><td>2種類（429nmと555nmに強い）</td><td>{a(U['neitz'],'Neitzほか 1989')}</td></tr>
      <tr><td>視力</td><td>20/20</td><td>約20/75（実験により20/45〜20/85など）</td><td>{a(U['byo'],'Byosiereほか 2018')}</td></tr>
      <tr><td>見える広さ（左右）</td><td>約180°</td><td>約240°</td><td>{a(U['vin'],'Miller（獣医眼科）')}</td></tr>
      <tr><td>両目で重なって見える広さ</td><td>約140°</td><td>約30〜60°（調べ方で80°以上という値も）</td><td>{a(U['byo'],'Byosiereほか 2018')}</td></tr>
      <tr><td>においを受けとる面</td><td>約10cm²</td><td>95〜126cm²（ジャーマン・シェパード）</td><td>{a(U['hu'],'Huほか 2022')}・{a(U['jen'],'Jendrnyほか 2021')}</td></tr>
      <tr><td>聞こえる音の高さ</td><td>64〜23,000Hz</td><td>67〜45,000Hz</td><td>{a(U['lsu'],'ルイジアナ州立大学 獣医学部')}</td></tr>
    </tbody></table></div>
    <p class="note">どの数字も、犬種や1頭ごとの差が大きいものです。目の高さは、研究者が小型・中型・大型の代表として選んだ値です。</p>

    <h2>目線が下がるだけで、同じ部屋が別の場所になる</h2>
    <p>中型犬の目の高さは約53cm。人のひざのあたりです。この高さでは、机は「台」ではなく「屋根」になり、いすのあしは林のように並びます。小型犬の約20cmなら、公園の草が目の前をふさぎます。</p>
    <p>見え方の研究をまとめた論文は、目の高さのちがいだけでも、犬が受けとる景色は大きく変わると指摘しています（{a(U['byo'],'Byosiereほか 2018')}）。床に落ちた物、かくれた段差、となりを歩く人の足。犬にとって大事な物は、低い所にたくさんあります。</p>

    <h2>赤いボールは、芝生にまぎれる</h2>
    <p>目の奥には、色を感じる細胞（錐体）がならんでいます。</p>
    <p id="imA1">人は「赤・緑・青」に強い3種類を持っています。犬は「青」と「黄色から黄緑」の2種類です。赤と緑は、犬の目ではどちらも同じ細胞が受けとるので、似た黄土色になります。</p>
    <p>上の3Dでは、人の「赤と緑を見分けにくいタイプ」のための計算式（{a(U['vie'],'Viénotほか 1999')}）を使いました。犬の見え方がこのタイプに近いことは、色のテストを犬に合わせて作り直した実験でも示されています（{a(U['sini'],'Siniscalchiほか 2017')}）。</p>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>ボールの色</th><th>人の目：芝生とのちがい</th><th>犬の目：芝生とのちがい</th></tr></thead><tbody id="imTb"></tbody></table></div>
    <p class="note">ちがいの大きさ＝2つの色が、どれだけはなれて見えるかを表す数（CIE Lab色空間の距離・0なら同じ色）。このページのボールと芝生の色で計算した値です。</p>
    <p>色は、犬のくらしでも役に立っています。明るさと色の両方がちがう2枚の紙を選ばせると、犬は明るさより色を手がかりにしました（{a(U['kasp'],'Kasparsonほか 2013')}）。</p>

    <h2>ぼやけるけれど、広く見える</h2>
    <p>犬の視力は約20/75と見積もられています。人が75フィート（約23m）先から見分ける物を、20フィート（約6m）まで近づいて見分ける、という意味です。</p>
    <p class="im-eq">75 ÷ 20 ＝ 3.75<br>犬は、人の約<b>3.75倍の大きさ</b>の模様で、やっと見分けられる</p>
    <p>2017年に犬と人を同じ装置で調べた実験では、明るい所で犬は1度の中に5.5〜19.5本、人は32.1〜44.2本のしまを見分け、差は約3倍でした（{a(U['lind'],'Lindほか 2017')}）。犬どうしの差がとても大きいことも分かります。</p>
    <p>近い物も苦手です。ピントを合わせられるのは33〜50cmくらいまでで、それより近い物は、においや口でさわって調べると考えられています（{a(U['vin'],'Miller')}）。鼻先のおやつを見つけられないのは、見えにくいからかもしれません。</p>
    <p id="imA3">かわりに、目が顔の横よりについているので、広く見えます。片目で135〜150°、両目をあわせると約240°。人より、左右に30°ずつ後ろまで見える計算です（{a(U['vin'],'Miller')}）。</p>
    <p>そのぶん、両目で重なって見える部分はせまくなります。鼻が長い犬と短い犬でも変わります。</p>

    <h2>暗い所に強いわけ：目の奥の「鏡」</h2>
    <p>夜、ライトに照らされた犬の目が光るのは、目の奥に<b>タペタム</b>という、光をはね返す層があるからです。細胞が受けとりそこねた光を、もう一度細胞へ返します。光が受けとられるチャンスは2倍になります（{a(U['dvm'],'dvm360')}）。</p>
    <p>ただし、はね返った光は少し散るので、細かさは落ちます。先ほどの実験でも、暗い所で見分けられたしまは犬が1.8〜3.5本、人は5.9〜9.9本でした。「夜は犬の方が何でもよく見える」わけではなく、<b>明るさは得意、細かさは苦手</b>です。タペタムがはっきりしない犬もいて、539頭の調査で完全にそろっていたのは70.3%でした（{a(U['byo'],'Byosiereほか 2018')}）。</p>

    <h2>においは「時間」まで教えてくれる</h2>
    <p>犬の鼻の奥には、うすい骨がまきもののように折りたたまれています。</p>
    <p id="imA2">その表面に、においを受けとる細胞がならびます。ジャーマン・シェパードで95〜126cm²、細胞は2億〜3億個という資料があります（{a(U['jen'],'Jendrnyほか 2021')}）。人は約10cm²です（{a(U['hu'],'Huほか 2022')}）。</p>
    <p>かぐときの空気の流れも特別です。鼻の模型を使った計算では、かいだ空気の一部が、においを受けとる奥の部屋へまっすぐ運ばれていました。左右の鼻の穴が別々の場所の空気を吸うので、においの方向を知る手がかりにもなります（{a(U['crav'],'Cravenほか 2010')}）。</p>
    <p>道すじの実験もあります。人が歩いた21歩の足あとのうち、いくつかいだら進んだ向きが分かるか。6頭の犬は<b>足あと5つ</b>で分かり、3つでは分かりませんでした。向きの手がかりになる時間の差は、およそ1〜2秒と計算されています（{a(U['hep'],'Hepper &amp; Wells 2005')}）。古い足あとほどにおいがうすい、という差を読んでいると考えられます。</p>
    <p>「犬の鼻は人の1万〜10万倍」という数字は、研究の紹介でよく使われます（{a(U['jenk'],'Jenkinsほか 2018')}）。ただ、10頭の犬に同じにおいをかがせた実験では、4000万倍にうすめた所まで分かる犬から、15億倍まで分かる犬までいて、犬どうしでも約40倍ちがいました（{a(U['con'],'Conchaほか 2019')}）。「何倍」と1つの数字で言い切るのは、むずかしいのです。</p>

    <h2>人には聞こえない、高い音</h2>
    <p>犬は約45,000Hzまで、人は約23,000Hzまで。低い音は、ほとんど差がありません（{a(U['lsu'],'ルイジアナ州立大学')}）。人には静かな部屋でも、機械が出す高い音が、犬には聞こえていることがあります。</p>

    <h2>るすばんの間、犬は何をしている？</h2>
    <p>落ち着いてるすばんできる犬6頭を、最長6時間調べた研究では、ほとんどの時間を横になってすごしていました（{a(U['iso'],'2023年の研究')}）。</p>
    <p>家族が帰ったときのようすも調べられています。30分のるすばんより、2時間、4時間のあとの方が、犬はより強くあいさつし、体を動かし、相手に注目しました。ただし、犬が「長かった」と感じていたのかは、この実験だけでは分かりません（{a(U['rehn'],'Rehn &amp; Keeling 2011')}）。</p>
    <p>12頭の犬の脳を調べた研究では、知っている人のにおいをかいだとき、「よいことが起こりそう」という期待にかかわる場所が、いちばん強く反応しました（{a(U['bern'],'Bernsほか 2015')}）。帰ってきた家族のにおいは、犬にとって特別なのかもしれません。</p>

    <h2>今日からできる、犬の目線のくらし方</h2>
    <ul>
      <li><b>おもちゃは青を選ぶ</b>：芝生でも見つけやすい色です。黄色も、犬に見分けやすい色ですが、明るい芝生とは近く見えることがあります。</li>
      <li><b>一度しゃがんで部屋を見る</b>：ぶら下がったコード、机のかど、落ちた食べ物は、立っていると気づきません。</li>
      <li><b>さんぽで、かぐ時間をとる</b>：電柱や草むらは、犬にとって新しい知らせが集まる場所です。</li>
    </ul>

    <h2>分かっていること、分かっていないこと</h2>
    <p>分かっているのは、<b>目や鼻のつくり</b>と、<b>実験で犬がどう行動したか</b>です。「青を見て、人と同じ青を感じているのか」「帰りを待つ間、さびしいのか」といった心の中は、直接たしかめる方法がありません。このページの犬の画面は、「犬の目に届く情報を、人の目で見られる形に直したもの」と考えてください。</p>

    <h2>このページで決めたこと（設定）</h2>
    <ul>
      <li><b>ぼかし</b>：画面の1点を「人が見分けられる細かさ」とみなし、その3.75倍より小さい物が見えにくくなるようにしました。実際に見えるかどうかは、物までの距離で変わります。</li>
      <li><b>画面の広さ</b>：180°や240°は1つの画面に入りません。犬の画面は少しだけ広くし、本当の広さは下の細長い帯（ぐるり360°）で示しました。</li>
      <li><b>夜の明るさ</b>：犬の画面は、人の2倍の明るさです。タペタムが光を2回使うことをもとにした、めやすです。ひとみの大きさなどは入れていません。</li>
      <li><b>におい</b>：色、雲の形、うすくなる速さ（空気中は45分、足あとは90分で約3分の1）は、しくみを見せるための設定です。においに色はありません。本当の消え方は、におい・気温・地面で大きく変わります。</li>
      <li><b>1日の場面</b>：家、公園、時刻、犬の動きは想像で作りました。</li>
    </ul>
"""

REFS = [
    f"Byosiere, Chouinard, Howell &amp; Bennett (2018) What do dogs (Canis familiaris) see? A review of vision in dogs（目の高さ・視力・両目の重なり・タペタム）{a(U['byo'])}",
    f"Neitz, Geist &amp; Jacobs (1989) Color vision in the dog（2種類の錐体 429nm・555nm）{a(U['neitz'])}",
    f"Siniscalchi ほか (2017) Are dogs red–green colour blind? {a(U['sini'])}",
    f"Kasparson ほか (2013) Colour cues proved to be more informative for dogs than brightness {a(U['kasp'])}",
    f"Lind ほか (2017) High visual acuity revealed in dogs（明るい所・暗い所の細かさ）{a(U['lind'])}",
    f"Miller, P. E.（獣医眼科専門医）Vision in Animals - What do Dogs and Cats See?（見える広さ 240°・180°）{a(U['vin'])}",
    f"dvm360：Vision in dogs and cats（タペタムのはたらき・20/75）{a(U['dvm'])}",
    f"Viénot, Brettel &amp; Mollon (1999)（赤と緑を見分けにくい見え方の計算式）{a(U['vie'])}",
    f"Jendrny ほか (2021) Canine olfactory detection and its relevance to medical detection（においを受けとる面・細胞の数）{a(U['jen'])}",
    f"Hu ほか (2022) Olfaction scaling（人のにおいを受けとる面 約10cm²）{a(U['hu'])}",
    f"Craven, Paterson &amp; Settles (2010) The fluid dynamics of canine olfaction（鼻の中の空気の流れ）{a(U['crav'])}",
    f"Hepper &amp; Wells (2005) How many footsteps do dogs need to determine the direction of an odour trail? {a(U['hep'])}",
    f"Jenkins, DeChant &amp; Perry (2018) When the Nose Doesn't Know {a(U['jenk'])}",
    f"Concha ほか (2019) Canine Olfactory Thresholds to Amyl Acetate（10頭がどこまでうすいにおいに気づけたか）{a(U['con'])}",
    f"ルイジアナ州立大学 獣医学部：How Well Do Dogs and Other Animals Hear? {a(U['lsu'])}",
    f"Rehn &amp; Keeling (2011) The effect of time left alone at home on dog welfare {a(U['rehn'])}",
    f"Factors Influencing Isolation Behavior of Dogs (2023)（るすばん中のようす）{a(U['iso'])}",
    f"Berns, Brooks &amp; Spivak (2015) Scent of the familiar（脳の反応）{a(U['bern'])}",
]

STYLE = r"""
<style>
.im-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#f1f6ea;border:1.5px solid #b5cc96;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}
.im-req b{color:#3d5c1c;font-size:12.5px;white-space:nowrap}.im-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px}
.im-note{font-size:12.5px;line-height:1.7;color:var(--ink-2);margin:6px 0 12px}
.panel.im{padding-top:14px}
#view3d.im-st{--sh:0px;aspect-ratio:16/9.4;border:0;border-radius:18px;background:linear-gradient(#e9dfcd 0,#dccbaa 52%,#b98a58 52%,#8f6539 100%);box-shadow:0 14px 34px rgba(50,35,15,.26)}
#view3d.im-st .zoom{display:none}#view3d.im-st .load{color:#4a3520;font-weight:800;z-index:2}
#view3d .lbl{z-index:2;background:rgba(28,22,16,.74);color:#fff;border-color:rgba(255,255,255,.25);border-radius:8px}#view3d .lbl.acc{background:#e2512f;border-color:#ffb59c}
#imHud{position:absolute;left:12px;top:10px;z-index:4;color:#fff;pointer-events:none;text-shadow:0 1px 8px rgba(0,0,0,.75)}#imWho{font-size:23px;font-weight:900;line-height:1.15}#imSub{font-size:13px;font-weight:700;margin-top:2px}
#imClk{position:absolute;right:10px;top:10px;z-index:4;background:rgba(28,22,16,.72);color:#fff;border-radius:12px;padding:5px 12px 6px;font-size:18px;font-weight:800;pointer-events:none;font-variant-numeric:tabular-nums}
#imGo{display:block;width:100%;margin-top:12px;border:0;border-radius:16px;background:linear-gradient(#ff9a3d,#dd6a12);color:#fff;font:inherit;font-weight:900;font-size:18px;padding:12px 10px;min-height:56px;box-shadow:0 5px 0 #8f420a,0 10px 18px rgba(80,40,0,.22);cursor:pointer}#imGo:active{transform:translateY(4px);box-shadow:0 1px 0 #8f420a}#imGo.h{background:linear-gradient(#4f8fe0,#2a62b0);box-shadow:0 5px 0 #173f78,0 10px 18px rgba(0,20,60,.2)}#imGo.hey{animation:imP 1s infinite alternate ease-in-out}#imGo[disabled]{opacity:.55}@keyframes imP{to{transform:scale(1.025)}}
#view3d button{-webkit-tap-highlight-color:transparent}
.im-fov{position:absolute;left:0;right:0;bottom:var(--sh);z-index:3;height:0;pointer-events:none;color:#fff;font-size:11.5px;font-weight:800;text-shadow:0 1px 5px #000}.im-fov span{position:absolute;bottom:3px;transform:translateX(-50%);white-space:nowrap}
#imSp{position:absolute;top:0;bottom:0;width:44px;margin-left:-22px;left:50%;z-index:5;border:0;background:none;padding:0;cursor:ew-resize;touch-action:none}#imSp::before{content:"";position:absolute;left:20px;top:0;bottom:0;width:4px;background:#fff;box-shadow:0 0 10px rgba(0,0,0,.55)}#imSp::after{content:"◀▶";position:absolute;left:0;top:80%;width:44px;height:44px;margin-top:-22px;border-radius:50%;background:#fff;color:#3b2a18;font-size:13px;line-height:44px;font-weight:900;text-align:center;box-shadow:0 3px 12px rgba(0,0,0,.4)}
.im-lr{position:absolute;top:10px;z-index:4;background:rgba(28,22,16,.74);color:#fff;font-weight:900;font-size:15px;border-radius:10px;padding:4px 11px;pointer-events:none}.im-lr.l{left:10px;background:rgba(38,86,160,.86)}.im-lr.r{right:10px;background:rgba(206,92,18,.9)}
.im-tab{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:12px}.im-tab button{border:2px solid var(--line);background:#fff;border-radius:12px;font:inherit;font-weight:800;font-size:14px;line-height:1.35;min-height:56px;padding:4px 2px;cursor:pointer;color:var(--ink)}.im-tab button i{display:block;font-style:normal;font-size:19px;line-height:1.2}.im-tab button.on{background:#3b2a18;border-color:#3b2a18;color:#fff}
.im-pn{margin-top:10px;background:#fbf7f0;border:1.5px solid #e6d9c3;border-radius:14px;padding:11px 13px 12px}.im-r{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.im-r+.im-r,.im-pn label+.im-r{margin-top:9px}.im-r>b,.im-l{font-size:13.5px;font-weight:800;white-space:nowrap}
.im-seg{display:flex;gap:5px;flex:1 1 auto}.im-seg button,.im-b{border:1.5px solid #cdbb9c;background:#fff;border-radius:10px;font:inherit;font-weight:800;font-size:13.5px;line-height:1.3;min-height:44px;padding:4px 10px;cursor:pointer;color:var(--ink)}.im-seg button{flex:1 1 0;padding:4px 3px}.im-seg button small{display:block;font-size:11px;font-weight:700;opacity:.75}.im-seg button.on,.im-b.on{background:#dd6a12;border-color:#dd6a12;color:#fff}
.im-col button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;font-size:11.5px}.im-col button::before{content:"";width:20px;height:20px;border-radius:50%;background:radial-gradient(circle at 32% 30%,#fff9,transparent 45%),var(--c);box-shadow:inset -2px -3px 5px #0003}.im-col button.on{background:#fff;color:var(--ink);border-width:3px}
.im-pn input[type=range]{width:100%;height:36px;margin:0;accent-color:#dd6a12;touch-action:pan-y}.im-t{display:flex;justify-content:space-between;font-size:12px;font-weight:700;color:var(--ink-2);margin-top:-4px}
.im-msg{margin:10px 0 0;background:#fff6ea;border-left:5px solid #dd6a12;border-radius:10px;padding:10px 13px;font-size:14.5px;line-height:1.7;min-height:72px;font-weight:600}.im-msg.h{background:#eef4fc;border-color:#3f78c4}.im-msg b{margin-right:5px;color:#a34a08}.im-msg.h b{color:#23539a}
.im-bars{display:grid;gap:7px;margin-top:10px}.im-bars div{display:grid;grid-template-columns:104px 1fr 34px;align-items:center;gap:8px;font-size:12.5px;font-weight:800}.im-bars i{height:14px;border-radius:9px;background:#ebe3d5;overflow:hidden;display:block}.im-bars i::after{content:"";display:block;height:100%;width:var(--w,0%);background:var(--c);border-radius:9px;transition:width .5s}.im-bars span{font-variant-numeric:tabular-nums;font-size:16px;text-align:right}
.im-day{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:4px;margin:0 -6px}.im-day button{border:1.5px solid #cdbb9c;background:#fff;border-radius:10px;font:inherit;font-weight:800;font-size:11.5px;letter-spacing:-.05em;white-space:nowrap;line-height:1.35;min-height:58px;min-width:0;padding:3px 0;cursor:pointer;color:var(--ink);position:relative;overflow:hidden}.im-day button i{display:block;font-style:normal;font-size:18px}.im-day button.on{background:#3b2a18;border-color:#3b2a18;color:#fff}.im-day button::after{content:"";position:absolute;left:0;bottom:0;height:4px;width:var(--w,0%);background:#ffb13d}
.im-cards{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:12px}.im-cards div{background:#fff;border:1.5px solid var(--line);border-radius:12px;padding:9px 10px 10px;min-width:0}.im-cards span{display:block;font-size:12px;font-weight:700;color:var(--ink-2)}.im-cards p{margin:3px 0 0;display:flex;align-items:baseline;gap:6px;font-size:12px;font-weight:800;opacity:.5;transition:opacity .3s}.im-cards p b{font-size:18px;font-variant-numeric:tabular-nums;white-space:nowrap}.im-cards p.on{opacity:1}.im-cards p.a.on b{color:#2a62b0}.im-cards p.d.on b{color:#cf5f0c}
.panel h2.im-h{margin:28px 0 6px;padding:0;border:0;font-size:18px;color:var(--ink);display:block}.im-hint{font-size:13px;color:var(--ink-2);line-height:1.75;margin:4px 0 10px}
.im-ear{background:#231a10;color:#fff;border-radius:16px;padding:14px 16px}.im-ear .h{display:flex;justify-content:space-between;align-items:baseline;font-weight:800;font-size:14.5px}.im-ear .h b{font-size:22px;color:#ffcf7d;font-variant-numeric:tabular-nums}.im-ear input{width:100%;height:36px;accent-color:#ffb13d;touch-action:pan-y}.im-rg{position:relative;height:30px;border-radius:8px;background:#3d2f1f;margin-top:7px;overflow:hidden}.im-rg i{position:absolute;top:0;bottom:0;border-radius:8px;font-style:normal;font-size:12px;font-weight:800;display:flex;align-items:center;padding-left:9px;white-space:nowrap}.im-rg u{position:absolute;top:0;bottom:0;width:3px;background:#fff}.im-ear p{margin:10px 0 0;font-size:14.5px;line-height:1.7;font-weight:600}
.im-eq{background:#fbf3e6;border-radius:10px;padding:10px 14px;font-weight:700;text-align:center;line-height:1.9}.article .seo-refs li{overflow-wrap:anywhere}
[hidden]{display:none!important}
@media (max-width:640px){#view3d.im-st{aspect-ratio:1/1.12}#imWho{font-size:20px}#imSub{font-size:12px}.im-cards{grid-template-columns:1fr 1fr;gap:6px}.im-tab button{font-size:12.5px}.im-bars div{grid-template-columns:92px 1fr 32px}}
@media (prefers-reduced-motion:reduce){#imGo.hey{animation:none}}
</style>
"""

BODY = r"""
  <section class="panel im">
    <div id="view3d" class="view3d im-st" role="img" aria-label="家の中と公園がつながった3Dの場面。人の目の高さと犬の目の高さを切りかえて歩き、色・ぼやけ・見える広さ・においを見くらべられる">
      <div class="load">家と公園を準備しています…</div>
      <div id="imHud"><div id="imWho">人の目線</div><div id="imSub"></div></div>
      <div id="imClk" hidden>7:00</div>
      <div class="im-fov" id="imFov" hidden><span style="left:50%">見える広さ <b id="imFv">180°</b>（帯は ぐるり360°）</span></div>
      <span class="im-lr l" id="imL" hidden>人の目</span><span class="im-lr r" id="imR" hidden>犬の目</span>
      <button type="button" id="imSp" aria-label="人の目と犬の目の仕切りを左右に動かす" hidden></button>
    </div>
    <button type="button" id="imGo" disabled>🐶 犬の目線になる</button>

    <div class="im-tab" id="imTab">
      <button type="button" data-m="me"><i>👀</i>目線</button><button type="button" data-m="iro"><i>🎨</i>色くらべ</button><button type="button" data-m="nioi"><i>👃</i>におい</button><button type="button" data-m="hi"><i>🕒</i>犬の1日</button>
    </div>

    <div class="im-pn" data-p="me">
      <label class="im-l" for="imU">🐾 家から公園まで歩く</label>
      <div class="im-r" style="margin-top:2px"><input type="range" id="imU" min="0" max="1" step="0.002" value="0" style="flex:1 1 180px"><button type="button" class="im-b" id="imWalk">▶ 歩く</button></div>
      <div class="im-t"><span>リビング</span><span>げんかん</span><span>道</span><span>公園</span></div>
    </div>
    <div class="im-pn" data-p="iro" hidden>
      <div class="im-r"><b>左のボール</b><div class="im-seg im-col" id="imBall">__BALLS__</div></div>
      <div class="im-bars" aria-live="off"><div><em id="bN" style="font-style:normal">赤と芝生：人</em><i style="--c:#2a62b0" id="b1"></i><span id="b1v"></span></div><div><em id="bN2" style="font-style:normal">赤と芝生：犬</em><i style="--c:#dd6a12" id="b2"></i><span id="b2v"></span></div></div>
      <div class="im-r"><b>犬の目に入れる</b><div class="im-seg" id="imFx"><button type="button" data-f="fCol">色</button><button type="button" data-f="fBlur">ぼやけ</button><button type="button" data-f="night">🌙 夜にする</button></div></div>
    </div>
    <div class="im-pn" data-p="nioi" hidden>
      <div class="im-r"><b>場所</b><div class="im-seg" id="imPl"><button type="button" data-i="0">げんかん</button><button type="button" data-i="1">電柱</button><button type="button" data-i="2">公園</button></div></div>
      <div class="im-r" style="display:block"><label class="im-l" for="imAge">⏳ 通ってからの時間：<span id="imAgeV">すぐ</span></label><input type="range" id="imAge" min="0" max="180" step="1" value="0"></div>
      <div class="im-r" style="display:block"><label class="im-l" for="imWind">🍃 風：<span id="imWindV">なし</span></label><input type="range" id="imWind" min="-1" max="1" step="0.05" value="0.15"></div>
    </div>
    <div class="im-pn" data-p="hi" hidden><div class="im-day" id="imDay">__DAYS__</div></div>

    <div class="im-r" style="margin-top:10px"><b>🐕 犬の大きさ</b><div class="im-seg" id="imSize"><button type="button" data-i="0">小型<small>目 約20cm</small></button><button type="button" data-i="1">中型<small>目 約53cm</small></button><button type="button" data-i="2">大型<small>目 約86cm</small></button></div></div>

    <p class="im-msg h" id="imMsg" aria-live="polite"></p>

    <div class="im-cards">
      <div><span>目の高さ</span><p class="a">人<b>168cm</b></p><p class="d">犬<b id="cH">53cm</b></p></div>
      <div><span>見分けられる細かさ</span><p class="a">人<b>1</b></p><p class="d">犬<b>約¼</b></p></div>
      <div><span>見える広さ（左右）</span><p class="a">人<b>約180°</b></p><p class="d">犬<b>約240°</b></p></div>
      <div><span>色を感じる細胞</span><p class="a">人<b>3種類</b></p><p class="d">犬<b>2種類</b></p></div>
    </div>

    <h2 class="im-h">👂 音の高さをくらべる</h2>
    <p class="im-hint">つまみを動かすと、人と犬のどちらに聞こえる高さかが分かります（音は出ません）。</p>
    <div class="im-ear">
      <div class="h"><label for="imF">音の高さ</label><b id="imFq"></b></div>
      <input type="range" id="imF" min="0" max="1" step="0.002" value="0.86">
      <div class="im-rg"><i id="rH" style="background:#3f78c4">人</i><u class="mk"></u></div>
      <div class="im-rg"><i id="rD" style="background:#dd6a12">犬</i><u class="mk"></u></div>
      <p id="imFt"></p>
    </div>

    <div style="text-align:center;margin-top:18px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 でシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

DAYS = [("🌅", "おはよう"), ("🍚", "ごはん"), ("🐾", "さんぽ"), ("🏠", "るすばん"), ("🎉", "おかえり")]
BALLS = [("red", "赤", "#d6302a"), ("orange", "だいだい", "#f07a1e"), ("yellow", "黄", "#f4cf35"), ("green", "緑", "#3c9a48"), ("pink", "ピンク", "#ee78aa"), ("purple", "むらさき", "#8446be")]

JS = r"""
const $ = id => document.getElementById(id), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
// ---- 数字（出典は本文） ----
const IM = window.IM = {
  HU: 168, H: [20, 53, 86], DET: 75 / 20, FOV: [180, 240], HEAR: [[64, 23000], [67, 45000]],
  BALL: __BALL__, LAWN: '#5c8a3a', BLUE: '#2864dc',
  PLACE: [{ u: .1, p: [.85, 5.5], t: [1.95, .12, 2.9] }, { u: .45, p: [.7, -1.95], t: [-1.3, .32, -3.05] }, { u: .66, p: [1.05, -8.2], t: [-.6, .12, -13.4] }],
  mode: 'me', dog: 0, size: 1, u: 0, walk: false, ball: 'red', split: .5, fCol: true, fBlur: true, night: false, place: 1, age: 0, wind: .15, scene: 0, sk: 0, play: true, ready: false,
  reduce: matchMedia('(prefers-reduced-motion:reduce)').matches,
};
const subs = []; IM.on = f => subs.push(f); IM.emit = e => subs.forEach(f => f(e));
// 色のちがい：犬の目は、赤と緑を見分けにくい見え方の計算式（Viénot ほか 1999 と同じ考え方）。CIE Lab の距離
const DG = [[.29031, .70969, 0], [.29031, .70969, 0], [-.02197, .02197, 1]];
const lin = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255).map(v => v > .04045 ? Math.pow((v + .055) / 1.055, 2.4) : v / 12.92);
const mul = (M, c) => M.map(r => r[0] * c[0] + r[1] * c[1] + r[2] * c[2]);
const lab = c => { const X = mul([[.4124564, .3575761, .1804375], [.2126729, .7151522, .072175], [.0193339, .119192, .9503041]], c), f = [X[0] / .95047, X[1], X[2] / 1.08883].map(v => v > .008856 ? Math.cbrt(v) : 7.787 * v + 16 / 116); return [116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])]; };
IM.diff = (a, b, dog) => { const [p, q] = [a, b].map(h => lab(dog ? mul(DG, lin(h)).map(x => clamp(x)) : lin(h))); return Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]); };
IM.air = m => Math.exp(-m / 45); IM.foot = m => Math.exp(-m / 90);   // においのうすまり方（設定）
const DUR = [11, 10, 15, 14, 13];
// ---- 文 ----
const ZONE = [
  [.17, '机もいすも、上から見おろす高さ。床のおもちゃは小さく見えます。', '机は屋根、いすのあしは林。人からは見えない、机のうらがわまで見えます。'],
  [.27, 'げんかんのくつは、足もとのただの物。', 'くつがすぐ目の前に。家族のにおいが、いちばんこくのこる場所の1つです。'],
  [.5, '道のむこうの公園まで、ひと目で見わたせます。', 'となりを歩く人の足と、道ばたの草が大きく見えます。電柱の下が気になる高さです。'],
  [1.01, '公園ぜんたいが見えて、どこに何があるかすぐ分かります。', '草が目の前をふさいで、遠くは見えにくい。赤い花やすべり台は、黄土色に見えます。'],
];
const SMELL = [['げんかん', 'ピンクは家族のにおい。くつにこくのこり、家の中から外へ、道すじがつづいています。'], ['電柱', 'むらさきは、よその犬のにおい。電柱に立ちより、公園の方へ歩いていったようです。緑はネコの通り道。'], ['公園', 'むらさきの足あとは、奥へ行くほどこい＝新しい。犬がむこうへ歩いていったと分かります。黄色は花のにおい。']];
const DAY = [
  [[0, 'まぶたを開けると、床からの景色。カーテンのすきまから朝の光がさしています。'], [.34, '足音。大きな足が近づいてきます。だれかは、顔より先に、においと足音で分かるのかも（想像）。'], [.64, 'しゃがんでくれると、やっと顔が近い。「おはよう」']],
  [[0, 'お皿は、人の手から下りてきます。先にとどくのは、においです。'], [.42, '顔を近づけると、ぼんやり。33〜50cmより近い物には、犬の目はピントを合わせにくいとされています。ここからは鼻の出番です。']],
  [[0, '外へ！ 毎日同じ道でも、においは毎日ちがいます。'], [.3, '電柱でクンクン。だれが、いつ通ったのか。においが知らせてくれます。'], [.55, '公園の草の中へ。赤い遊具は黄土色、空とすべり台の青は、くっきり。']],
  [[0, 'ドアがしまって、家族は出かけていきました。'], [.36, '落ち着いてるすばんできる犬は、ほとんどの時間を横になってすごします（研究）。'], [.66, '日ざしの向きが変わって、夕方に。家族のにおいは、朝より少しうすくなっています。']],
  [[0, 'あっ、足音！ 人にはまだ聞こえない小さな音かもしれません。'], [.3, 'ドアが開いて、知っているにおいがいっぱいに。'], [.56, 'とびはねて「おかえり！」。2時間より長いるすばんのあとは、30分のときより強くあいさつした、という研究があります。']],
];
const CK = [[7, 7.2], [7.5, 7.7], [8, 8.6], [9, 16.5], [17.5, 17.7]];
// ---- 進める ----
let touched = false, endT = 0;
IM.tick = dt => {
  if (IM.mode === 'me' && IM.walk) { IM.u = Math.min(1, IM.u + dt * 1.05 / (IM.len || 32)); if (IM.u >= 1) IM.walk = false; IM.emit('u'); }
  if (IM.mode === 'hi') { if (IM.sk < 1) { IM.sk = Math.min(1, IM.sk + dt / DUR[IM.scene]); endT = 0; } else if (IM.scene < 4) { endT += dt; if (endT > .5) setScene(IM.scene + 1); } IM.emit('u'); }
};
const setScene = i => { IM.scene = i; IM.sk = 0; endT = 0; IM.emit('scene'); };
let last = {}; const put = (id, t) => { if (last[id] !== t) { last[id] = t; $(id).textContent = t; } };
const msg = (h, human) => { if (last.m !== h) { last.m = h; $('imMsg').innerHTML = h; } $('imMsg').classList.toggle('h', !!human); };
const all = (sel, f) => document.querySelectorAll(sel).forEach(f), on = (b, x) => { b.classList.toggle('on', x); b.setAttribute('aria-pressed', x); };
function soft() {   // 毎コマ変わる所だけ
  const m = IM.mode;
  if (m === 'me') { if (!dragU) $('imU').value = IM.u; const z = ZONE.find(q => IM.u < q[0]); msg('<b>' + (IM.dog ? '犬の目線' : '人の目線') + '</b>' + z[IM.dog ? 2 : 1], !IM.dog); $('imWalk').textContent = IM.walk ? '❚❚ とまる' : IM.u >= 1 ? '↺ はじめから' : '▶ 歩く'; }
  if (m === 'hi') { const D = DAY[IM.scene]; let t = D[0][1]; for (const q of D) if (IM.sk >= q[0]) t = q[1]; msg('<b>' + DN[IM.scene] + '</b>' + t); all('#imDay button', (b, i) => b.style.setProperty('--w', (i < IM.scene ? 100 : i === IM.scene ? IM.sk * 100 : 0) + '%')); const c = CK[IM.scene], kk = IM.scene === 3 ? clamp((IM.sk - .34) / .58) : IM.sk, h = c[0] + (c[1] - c[0]) * kk * kk * (3 - 2 * kk), mi = Math.floor(h * 60 / 5) * 5; put('imClk', Math.floor(mi / 60) + ':' + String(mi % 60).padStart(2, '0')); }
}
const DN = __DN__, NM = Object.fromEntries(Object.entries(IM.BALL).map(([k, b]) => [k, b.n]));
function draw() {
  const m = IM.mode, dog = m === 'me' ? IM.dog : 1, me = m === 'me';
  all('#imTab button', b => on(b, b.dataset.m === m)); all('.im-pn', p => p.hidden = p.dataset.p !== m); all('#imSize button', (b, i) => on(b, i === IM.size));
  $('imSize').parentElement.hidden = m === 'iro';
  put('imWho', m === 'iro' ? '' : dog ? '🐶 犬の目線' : '🧑 人の目線'); put('imSub', m === 'iro' ? '' : '目の高さ 約' + (dog ? IM.H[IM.size] : IM.HU) + 'cm' + (m === 'nioi' ? '・においの色は目印' : m === 'hi' ? '・想像の場面' : ''));
  put('cH', IM.H[IM.size] + 'cm'); all('.im-cards .a', p => p.classList.toggle('on', m === 'iro' || !dog)); all('.im-cards .d', p => p.classList.toggle('on', m === 'iro' || !!dog));
  const g = $('imGo'); g.hidden = !me; g.disabled = !IM.ready; g.textContent = IM.dog ? '🧑 人の目線にもどる' : '🐶 犬の目線になる'; g.classList.toggle('h', !!IM.dog); if (IM.dog) g.classList.remove('hey');
  $('imFov').hidden = !me || !IM.introDone; put('imFv', IM.FOV[dog ? 1 : 0] + '°'); for (const i of ['imSp', 'imL', 'imR']) $(i).hidden = m !== 'iro'; $('imClk').hidden = m !== 'hi';
  if (m === 'iro') { all('#imBall button', b => on(b, b.dataset.b === IM.ball)); all('#imFx button', b => on(b, IM[b.dataset.f])); const h = IM.BALL[IM.ball].css, a = IM.diff(h, IM.LAWN, 0), d = IM.diff(h, IM.LAWN, 1), n = NM[IM.ball]; put('bN', n + 'と芝生：人'); put('bN2', n + 'と芝生：犬'); for (const [i, x] of [['b1', a], ['b2', d]]) { $(i).style.setProperty('--w', clamp(x / 125 * 100, 2, 100) + '%'); put(i + 'v', String(Math.round(x))); }
    msg(IM.night ? '<b>夜の公園</b>犬の目は、少ない光を2回使えるので、明るく見えます。でも細かい所と色は、犬にも見えにくくなります。' : '<b>芝生とのちがい</b>' + n + 'のボールは、人の目で' + Math.round(a) + '、犬の目では' + Math.round(d) + '。' + (d < 25 ? '芝生にまぎれて、とても見つけにくい色です。' : d < 45 ? '犬には、少し見つけにくい色です。' : '犬にも、よく目立つ色です。') + '青は' + Math.round(IM.diff(IM.BLUE, IM.LAWN, 0)) + '→' + Math.round(IM.diff(IM.BLUE, IM.LAWN, 1)) + 'で、犬にもくっきり。'); }
  if (m === 'nioi') { all('#imPl button', (b, i) => on(b, i === IM.place)); const q = IM.age, S = SMELL[IM.place]; put('imAgeV', q < 1 ? 'すぐ' : q < 60 ? q + '分' : Math.floor(q / 60) + '時間' + (q % 60 ? q % 60 + '分' : '')); const w = Math.abs(IM.wind); put('imWindV', w < .1 ? 'なし' : (IM.wind > 0 ? '右へ ' : '左へ ') + (w < .45 ? 'そよ風' : 'つよめ')); msg('<b>' + S[0] + '</b>' + (q > 20 ? '空気のにおいは' + Math.max(1, Math.round(IM.air(q) * 100)) + '%、足あとのにおいは' + Math.round(IM.foot(q) * 100) + '%にうすまりました（設定）。それでも、地面には道すじがのこります。' : S[1])); }
  if (m === 'hi') all('#imDay button', (b, i) => on(b, i === IM.scene));
  soft();
}
IM.on(e => { if (e === 'u') return soft(); if (e === 'intro' || e === 'skip') IM.introDone = 1; if (e === 'intro' && !touched && IM.mode === 'me') { $('imGo').classList.add('hey'); } draw(); });
// ---- 操作 ----
const touch = () => { touched = true; IM.emit('skip'); };
$('imGo').addEventListener('click', () => { touch(); IM.dog = IM.dog ? 0 : 1; if (IM.dog && IM.u < .02 && !IM.reduce) setTimeout(() => { if (IM.dog && IM.mode === 'me' && IM.u < .02) { IM.walk = true; IM.emit('dog'); } }, 2600); IM.emit('dog'); });
$('imTab').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || b.dataset.m === IM.mode) return; touch(); IM.mode = b.dataset.m; IM.walk = false; if (IM.mode === 'hi') { IM.scene = 0; IM.sk = 0; } if (IM.mode !== 'iro') { IM.fCol = IM.fBlur = true; IM.night = false; } IM.emit('mode'); });
$('imSize').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; touch(); IM.size = +b.dataset.i; if (IM.mode === 'me' && !IM.dog) IM.dog = 1; IM.emit('size'); });
let dragU = false; $('imU').addEventListener('input', e => { touch(); dragU = true; IM.walk = false; IM.u = +e.target.value; IM.emit('u'); }); $('imU').addEventListener('change', () => dragU = false);
$('imWalk').addEventListener('click', () => { touch(); if (IM.u >= 1) IM.u = 0; IM.walk = !IM.walk; IM.emit('u'); });
$('imBall').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { IM.ball = b.dataset.b; IM.emit('ball'); } });
$('imFx').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { IM[b.dataset.f] = !IM[b.dataset.f]; IM.emit('fx'); } });
$('imPl').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { IM.place = +b.dataset.i; IM.emit('place'); } });
$('imAge').addEventListener('input', e => { IM.age = +e.target.value; IM.emit('age'); }); $('imWind').addEventListener('input', e => { IM.wind = +e.target.value; IM.emit('age'); });
$('imDay').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setScene(+b.dataset.i); });
// 仕切り
{ const sp = $('imSp'), st = $('view3d'); let d = false; const mv = e => { const r = st.getBoundingClientRect(); IM.split = clamp((e.clientX - r.left) / r.width, .04, .96); sp.style.left = IM.split * 100 + '%'; }; sp.addEventListener('pointerdown', e => { d = true; sp.setPointerCapture(e.pointerId); e.preventDefault(); }); sp.addEventListener('pointermove', e => { if (d) mv(e); }); for (const n of ['pointerup', 'pointercancel']) sp.addEventListener(n, () => d = false); sp.addEventListener('keydown', e => { const k = e.key === 'ArrowLeft' ? -.04 : e.key === 'ArrowRight' ? .04 : 0; if (k) { IM.split = clamp(IM.split + k, .04, .96); sp.style.left = IM.split * 100 + '%'; e.preventDefault(); } }); }
// ---- 音の高さ ----
{ const A = Math.log(20), B = Math.log(80000), pos = f => (Math.log(f) - A) / (B - A) * 100; ['rH', 'rD'].forEach((i, k) => { const [a, b] = IM.HEAR[k]; $(i).style.left = pos(a) + '%'; $(i).style.width = pos(b) - pos(a) + '%'; $(i).textContent = (k ? '犬 ' : '人 ') + a + '〜' + b.toLocaleString() + 'Hz'; });
  const f = () => { const x = +$('imF').value, r = Math.exp(A + x * (B - A)), q = Math.pow(10, Math.floor(Math.log10(r)) - 1), hz = Math.round(r / q) * q, h = hz >= 64 && hz <= 23000, d = hz >= 67 && hz <= 45000; $('imFq').textContent = hz.toLocaleString() + 'Hz'; all('.mk', u => u.style.left = 'calc(' + pos(hz) + '% - 1.5px)'); $('imFt').textContent = h && d ? '人にも犬にも、聞こえる高さです。' : d ? '犬にだけ聞こえる高さです。人には、静かに感じます。' : h ? '人にだけ、ぎりぎり聞こえる低さです。' : hz > 45000 ? '高すぎて、どちらにも聞こえません。コウモリやネズミの仲間には、聞こえるものがいます。' : '低すぎて、どちらにも聞こえにくい高さです。'; }; $('imF').addEventListener('input', f); f(); }
// ---- 表・シェア ----
$('imTb').innerHTML = [...Object.values(IM.BALL).map(b => [b.n, b.css]), ['青', IM.BLUE]].map(([n, c]) => `<tr><td><span style="display:inline-block;width:14px;height:14px;border-radius:50%;background:${c};vertical-align:-2px;margin-right:6px"></span>${n}</td><td>${Math.round(IM.diff(c, IM.LAWN, 0))}</td><td>${Math.round(IM.diff(c, IM.LAWN, 1))}</td></tr>`).join('');
const shareText = () => `【${NAME_}】目の高さ${IM.H[IM.size]}cmから見ると、家も公園も別の世界。赤いボールは、犬の目だと芝生にまぎれて見えにくい（色のちがい ${Math.round(IM.diff(IM.BALL.red.css, IM.LAWN, 0))}→${Math.round(IM.diff(IM.BALL.red.css, IM.LAWN, 1))}）。`;
$('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n#シミュラボ\n') + '&url=' + encodeURIComponent('https://shimulabo.com/sims/inu-mesen/'), '_blank', 'noopener'));
$('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + ' https://shimulabo.com/sims/inu-mesen/'); $('copyBtn').textContent = 'コピーしました'; setTimeout(() => $('copyBtn').textContent = '結果をコピー', 1600); } catch (e) {} });
window.__t = Object.assign(window.__t || {}, { IM, diff: IM.diff, scene: (i, k) => { IM.mode = 'hi'; IM.emit('mode'); IM.scene = i; IM.sk = k; IM.emit('scene'); } });
draw();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    # 共通の枠（ヘッダー・フッター・計測・広告）は、手本のページの作りをそのまま使う
    import importlib.util
    sp = importlib.util.spec_from_file_location("base_page", os.path.join(ROOT, "scripts", "gen_juuoku_nengo.py")); B = importlib.util.module_from_spec(sp); sp.loader.exec_module(B)
    for s, _, _ in REL:
        assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンクのページがありません: {s}"
    balls = "".join(f'<button type="button" data-b="{k}" style="--c:{c}">{n}</button>' for k, n, c in BALLS)
    days = "".join(f'<button type="button"  data-i="{i}"><i>{e}</i>{n}</button>' for i, (e, n) in enumerate(DAYS))
    body = BODY.replace("__BALLS__", balls).replace("__DAYS__", days)
    js = (JS.replace("__BALL__", json.dumps({k: dict(n=n, css=c, hex=int(c[1:], 16)) for k, n, c in BALLS}, ensure_ascii=False))
          .replace("__DN__", json.dumps([n for _, n in DAYS], ensure_ascii=False)).replace("NAME_", json.dumps(NAME, ensure_ascii=False)))
    h1 = "<h1>10億年後の地球ですごす</h1>"
    for k in "SLUG NAME CAT REQ TITLE DESC OG_T OG_D LEAD NOTE FAQ REL ARTICLE REFS STYLE".split(): setattr(B, k, globals()[k])
    B.BODY, B.JS = body, js
    page = B.build()
    assert page.count(h1) == 1
    return page.replace(h1, f"<h1>{NAME}</h1>").replace('class="ju-req"', 'class="im-req"').replace('class="ju-note"', 'class="im-note"')


if __name__ == "__main__":
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out)
