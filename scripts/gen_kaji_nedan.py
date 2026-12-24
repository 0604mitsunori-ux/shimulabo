# -*- coding: utf-8 -*-
"""「家事のねだん 3D」（リクエスト 61b0c8d7fe「家政婦」）のページを書き出す。
   python -X utf8 scripts/gen_kaji_nedan.py  →  python -X utf8 scripts/_patch_fig3d.py kaji-nedan
   主役の3D = sims/kaji-nedan/view3d.js、解説の図 = sims/kaji-nedan/figs.js。時間とお金の計算はこのページの window.KN だけが持つ"""
import html as H, io, json, os, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "kaji-nedan"
NAME = "家事のねだん 3D"
CAT = "お金・時間"
REQ = "家政婦"   # 読者のリクエスト（原文のまま）

# ---- 計算のもと（JSにもそのまま渡す） ----
# w = 2021年の時給（内閣府「無償労働の貨幣評価」代替費用法スペシャリスト）
CH = [
    dict(k="cook", n="料理・皿洗い", s="料理", w=1285, c="#e07b3a", j="飲食物調理従事者", mx=240),
    dict(k="clean", n="そうじ・片づけ", s="そうじ", w=1144, c="#3f9bd1", j="ビル・建物清掃員", mx=180),
    dict(k="wash", n="洗濯・アイロン", s="洗濯", w=1254, c="#7d6bd0", j="クリーニング職，洗濯職", mx=180),
    dict(k="misc", n="ごみ出し・庭・家計など", s="そのほか", w=1328, c="#8a8f3c", j="ほかに分類されない運搬・清掃・包装等従事者", mx=180),
    dict(k="shop", n="買い物・用事と移動", s="買い物", w=1328, c="#2fa37a", j="ほかに分類されない運搬・清掃・包装等従事者", mx=180),
    dict(k="care", n="小さい子の世話", s="子ども", w=1502, c="#e0608f", j="保育士", mx=480),
]
OC, MW, RCG = 1574, 1177, 1138
KID = [[85, 32, 36, 52, 46, 217], [14, 11, 5, 6, 26, 66]]      # 6歳未満の子がいる夫婦（社会生活基本調査 2021年 調査票B 表2-2）
TWO = [[78, 31, 27, 33, 43, 0], [14, 11, 4, 14, 26, 0]]         # 女性・男性の平均（同 表2-1）。育児は0にした
ONE = [[46, 21, 16, 24, 35, 0]]                                  # 大人2人の半分（設定）


def yen(m): return sum(sum(p[i] for p in m) * CH[i]["w"] / 60 for i in range(6))
def mins(m): return sum(map(sum, m))
def hm(x): x = round(x); return (f"{x // 60}時間" if x >= 60 else "") + (f"{x % 60}分" if x % 60 or x < 60 else "")
def man(x): return f"約{x / 10000:.1f}万円"


kd, km, kn, kh = yen(KID), yen(KID) * 365 / 12, yen(KID) * 365, mins(KID)
nocare = yen([p[:5] + [0] for p in KID])
td, tm, th_ = yen(TWO), yen(TWO) * 365 / 12, mins(TWO)
FEE = lambda v, h, f: v * h * f * 365 / 84

TITLE = "家事のねだん 3D｜家事を時給に直すと1か月いくら？家事代行の料金と頼める範囲も立体の家で計算｜シミュラボ"
DESC = ("家事を仕事として数えると、1か月でいくら分？3Dの家で、料理・そうじ・洗濯・買い物・子どもの世話の1日を見ながら、時間とお金を計算できる無料シミュレーター。"
        "家族の分担の割合や、家事代行・家政婦（夫）さんに来てもらうときの費用と片づく範囲も分かります。")
OG_T = "家事のねだん、\n1か月でいくら分？"
OG_D = f"小さい子のいる家の家事と育児は、合わせて1日 約{hm(kh)}。仕事の時給で数えると1か月 {man(km)}分（内閣府の2021年の時給で計算）。"
LEAD = (f"<b>小さい子のいる家の家事と育児は、大人2人の合計で1日 約{hm(kh)}。仕事の時給で数えると、1か月で{man(km)}分</b>です（全国の平均から計算）。"
        "立体の家で1日を早送りして、コインがどれだけ積もるか見てみましょう。自分の家の数字も入れられます。")
NOTE = "時間は総務省、時給は内閣府などの資料の数字です。1日の順番、部屋の広さ、散らかり方は、このページで決めた設定（めやす）です。人とコインは、見やすいように大きく描いています。"


def a(url, t=None): return f'<a href="{url}" target="_blank" rel="noopener">{t or url}</a>'


U = dict(
    b="https://www.stat.go.jp/data/shakai/2021/pdf/gaiyoub.pdf",
    esri="https://www.esri.cao.go.jp/jp/sna/sonota/satellite/roudou/contents/pdf/2021musyou01.pdf",
    mw="https://www.mhlw.go.jp/stf/newpage_75950.html",
    k1="https://www.cas.go.jp/jp/seisaku/nipponseichosenryaku/kaji/dai2/shiryou1.pdf",
    k2="https://www.cas.go.jp/jp/seisaku/nipponseichosenryaku/kaji/dai2/shiryou2.pdf",
    k3="https://www.cas.go.jp/jp/seisaku/nipponseichosenryaku/kaji/dai2/shiryou3.pdf",
    k4="https://www.cas.go.jp/jp/seisaku/nipponseichosenryaku/kaji/dai4/gijiyoushi.pdf",
    gl="https://www.mhlw.go.jp/content/001206477.pdf",
    glp="https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000121431_00454.html",
    h40="https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/koyou_roudou/roudoukijun/roudouzikan/index.html",
)

FAQ = [
    ("家事を時給に直すと、1か月でいくら分ですか？", f"6歳未満の子がいる家の全国平均では、大人2人の合計で1日 約{hm(kh)}、仕事の時給で数えると1か月 {man(km)}分です。子どもの世話をのぞくと{man(nocare * 365 / 12)}分。小さい子のいない大人2人の場合は、1日 約{hm(th_)}で{man(tm)}分です。時給は内閣府が2021年の評価に使った金額です。"),
    ("家事代行の料金は1時間いくらくらいですか？", f"内閣官房の会議（2026年2月）に出た業界団体の資料では、「1時間あたり3,000円前後（交通費・手数料込み）が多い」「約4,000円〜5,000円」とされています。週1回・3時間なら、1か月で{man(FEE(1, 3, 3000))}〜{man(FEE(1, 3, 5000))}です。地域や内容で変わるので、頼む前に見積もりを確かめてください。"),
    ("家政婦（夫）さんと家事代行は、何がちがいますか？", "おもなちがいは、だれと契約するかです。家政婦（夫）紹介所などを通じて家庭が直接やとう人は「家事使用人」とよばれ、家庭がやとい主になります。家事代行は、会社とサービスの契約を結び、会社のスタッフが来る形です。このほか、個人で仕事を受ける人もいます。"),
    ("たのめないことはありますか？", "契約で決めていないこと、法令で資格がいる仕事（資格のある人をのぞく）、高い所での作業など明らかに危ないことは、たのめません。厚生労働省のガイドラインでも、仕事の範囲を先に話し合って、書面などに残すことがすすめられています。"),
    ("家事の価値は、この金額がすべてですか？", "いいえ。お金に直すのは、見えにくい大変さを見えるようにするための方法の1つです。家族への思いやり、くらしの安心、いっしょにすごす時間などは、この金額に入っていません。"),
]

REL = [("kakeibo-wari", "💴", "家計の黄金比 計算"), ("heya-chirakaru", "🧦", "部屋はなぜ勝手に散らかる？"), ("sentaku-kawaku", "👕", "洗濯物 乾く時間メーター"),
       ("kosodate-hiyou", "👶", "子育て費用 総額"), ("kodomo-jikan", "⏳", "子どもと過ごせる残り時間"), ("obento-lunch", "🍱", "お弁当 vs 外食ランチ"), ("gakkou-jikan-okane", "🏫", "学校の時間とお金")]

W = lambda k: f"{next(c['w'] for c in CH if c['k'] == k):,}円"
job_rows = "".join(f"<tr><td>{c['n']}</td><td>{c['j']}</td><td>{c['w']:,}円</td></tr>" for c in CH)
kid_rows = "".join(f"<tr><td>{c['n']}</td><td>{hm(KID[0][i] + KID[1][i])}</td><td>{(KID[0][i] + KID[1][i]) * c['w'] / 60:,.0f}円</td><td>{man((KID[0][i] + KID[1][i]) * c['w'] / 60 * 365 / 12)}</td></tr>" for i, c in enumerate(CH))

ARTICLE = f"""
    <h2>家事を仕事として数えると、いくら分？（結論）</h2>
    <p>総務省の調査では、6歳未満の子がいる夫婦の「収入を目的としない仕事」は、1日に合わせて約9時間56分です（2021年・家族のためのものだけ）。これを、似た仕事の時給で数えると、<b>1日 約{round(kd, -2):,.0f}円、1か月 {man(km)}分</b>になります。</p>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>家事</th><th>1日（大人2人の合計）</th><th>1日のねだん</th><th>1か月</th></tr></thead><tbody>{kid_rows}<tr><td><b>合計</b></td><td><b>{hm(kh)}</b></td><td><b>{kd:,.0f}円</b></td><td><b>{man(km)}</b></td></tr></tbody></table></div>
    <p>いちばん大きいのは、子どもの世話です。これをのぞいた家事だけでも、1か月 {man(nocare * 365 / 12)}分になります。小さい子のいない大人2人（男女の全国平均をたした場合）は、1日 約{hm(th_)}、1か月 {man(tm)}分です。</p>
    <p class="note">この金額は、大変さを見えるようにするための計算です。家族がじっさいに受け取るお金ではありません。やさしさや安心のように、お金に直せないものは入っていません。<b>金額の大小で、だれかの価値が決まるわけではありません。</b></p>

    <h2>家事1時間のねだんは、2つの出し方がある</h2>
    <p id="knA1">家事には、ねだんの札がついていません。そこで内閣府は、おもに2つの考え方で計算しています（{a(U['esri'], '無償労働の貨幣評価 2023年公表')}）。<b>「その時間、外で働いていたら」と「プロにたのんだら」</b>です。</p>
    <ul>
      <li><b>外で働いていたら（機会費用法）</b>：家事をした時間に、外で働いていたらもらえたはずの賃金で数えます。同じ料理でも、だれがしたかで金額が変わります。2021年の平均は1時間{OC:,}円。</li>
      <li><b>プロにたのんだら（代替費用法・専門職）</b>：料理なら調理の仕事、そうじなら清掃の仕事、というように、似た仕事の賃金で数えます。だれがしても、同じ家事なら同じ金額です。</li>
      <li><b>家事をまとめてたのんだら（代替費用法・家事使用人）</b>：家事全般をする人の賃金で数えます。2021年は1時間{RCG:,}円。</li>
    </ul>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>家事</th><th>くらべる仕事</th><th>1時間（2021年）</th></tr></thead><tbody>{job_rows}</tbody></table></div>
    <p>日本じゅうの家事活動をたすと、2021年は「外で働いていたら」で<b>143.6兆円</b>、「専門職」で118.9兆円、「まとめて」で103.8兆円でした。これは国の経済の大きさ（名目GDP）の、それぞれ26.1％、21.6％、18.9％にあたります。</p>
    <p>いまの最低賃金とくらべることもできます。令和8年度の全国平均は1時間<b>{MW:,}円</b>です（{a(U['mw'], '厚生労働省 2026年')}）。2021年の時給をもとにした金額は、そのあとの賃上げが入っていないので、少しひかえめと考えてください。</p>

    <h2>1週間でくらべると、フルタイムの仕事より長い家もある</h2>
    <p id="knA2">小さい子のいる家の家事と育児は、1週間にすると約{kh * 7 / 60:.1f}時間。法律で決められた、働く時間の上限は、原則として1週間に40時間です（{a(U['h40'], '厚生労働省')}）。2人の合計とはいえ、<b>家の中には、フルタイム1人分をこえる仕事がある</b>ことになります。</p>
    <p>調査では、6歳未満の子がいる夫は1日2時間9分、妻は7時間47分でした（ボランティア活動をふくむ）。夫の時間は、5年前より34分ふえています（{a(U['b'], '社会生活基本調査 2021年 調査票B')}）。働き方や子どもの年れいは、家ごとにちがいます。<b>どの分け方が正しいかは、このページでは決めません。</b>②の「自分の家なら」で、いまの時間を見えるようにして、話し合うきっかけにしてください。</p>

    <h2>「名前のない家事」が、あいだにかくれている</h2>
    <p id="knA3">料理と聞くと、なべの前に立つ時間を思いうかべます。でも本当は、献立を考える、冷蔵庫の中を見る、足りない物をメモする、ふきんを洗う、ごみ袋をかえるなど、<b>名前のつきにくい小さな仕事</b>がまわりについています。</p>
    <p>時間を書き出すときは、こうした仕事も入れてみてください。1つは数分でも、毎日つづくと大きくなります。たとえば1日10分なら、1年で約61時間です（10分×365日の計算）。</p>

    <h2>家事代行・家政婦（夫）さんに来てもらうには</h2>
    <p>「家政婦」とよばれてきた仕事は、いまは性別を決めずに「家政婦（夫）」「家事代行スタッフ」「家事支援サービス」などとよばれます。たのみ方は、大きく3つあります（{a(U['gl'], '厚生労働省 家事使用人の雇用ガイドライン')}）。</p>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>たのみ方</th><th>しくみ</th></tr></thead><tbody>
      <tr><td>家庭が直接やとう</td><td>家政婦（夫）紹介所などに紹介してもらい、家庭がやとい主になる。来てくれる人は「家事使用人」とよばれる</td></tr>
      <tr><td>会社にたのむ</td><td>家事代行の会社と契約し、会社にやとわれたスタッフが来る</td></tr>
      <tr><td>個人にたのむ</td><td>アプリなどで、個人で仕事を受けている人を見つける</td></tr>
    </tbody></table></div>
    <h3>費用のめやす</h3>
    <p>2026年2月の内閣官房の会議で、業界団体が答えた数字は次のとおりです。</p>
    <ul>
      <li>「1時間あたり<b>3,000円前後</b>（交通費・手数料込み）が多い」、1回は約3時間が中心（{a(U['k2'], '個人と家庭をつなぐサービス4社の回答')}）</li>
      <li>「週1回、2〜3時間、1時間 <b>約4,000円〜5,000円</b>」（{a(U['k1'], '家事代行の業界団体の回答')}）</li>
    </ul>
    <p>週1回・3時間なら、1か月で{man(FEE(1, 3, 3000))}〜{man(FEE(1, 3, 5000))}です（1か月＝約4.35週で計算）。清掃の仕事の時給（{W('clean')}）より高いのは、働く人の賃金だけではないからです。たとえば「3,000円前後」には、交通費や手数料も入っています。会社や地域、内容で変わるので、見積もりで総額を確かめてください。</p>
    <h3>たのめること・たのめないこと（一般的な例）</h3>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>たのめることが多い</th><th>たのめない・別にたのむ</th></tr></thead><tbody>
      <tr><td>そうじ、洗濯、料理、作りおき、買い物、整理整とん</td><td>契約で決めていないこと。その場でふやすときは、先に話し合う</td></tr>
      <tr><td>ふだんの台所・お風呂・トイレのそうじ</td><td>高い所での作業など、明らかに危ないこと</td></tr>
      <tr><td>会社によっては、子どもの見守りや、高齢の人の手助け</td><td>法令で資格がいる仕事（資格のある人をのぞく）</td></tr>
    </tbody></table></div>
    <p>左は業界団体の資料、右は厚生労働省のガイドラインをもとにしました。右は、家庭が直接やとう場合の決まりですが、会社にたのむときも同じように考えると安心です。</p>
    <p>実際のしごと内容を聞いた調査では、家政婦（夫）さんの84.6％がそうじ、66.9％が料理、65.2％が洗濯の仕事をしていました（{a(U['k3'], '2021年度の厚生労働省委託事業の調査')}）。</p>

    <h2>来てもらう人が、安心して働くために</h2>
    <p>家庭が直接やとう「家事使用人」には、労働契約法は当てはまりますが、<b>労働基準法は当てはまりません</b>。そこで厚生労働省は、2024年に、家庭が気をつけることをまとめたガイドラインを作りました（{a(U['glp'], '家事使用人について')}）。</p>
    <ul>
      <li>仕事の内容、時間、休けい、報酬、休みを話し合い、<b>書面やメールで残す</b></li>
      <li>報酬は、最低賃金を下回るような低い水準になっていないかを確かめる</li>
      <li>働く時間は、1日8時間、1週間40時間までが望ましい</li>
      <li>住みこみや泊まりこみでは、十分な広さのねる場所を用意し、プライバシーに気をつける</li>
      <li>けがにそなえる保険を確かめる。家事使用人は、労災保険に「特別加入」できる</li>
    </ul>
    <p>国は、家事支援サービスの新しい国家資格の準備も進めています。<b>2027年秋ごろの第1回試験</b>が目標です（{a(U['k4'], '2026年6月の会議')}）。くわしいことは、これから決まります。</p>

    <h2>計算のしかた</h2>
    <p class="kn-eq">1日のねだん ＝（家事ごとの分数 ÷ 60 × 時給）を全部たす<br>1か月 ＝ 1日 × 365 ÷ 12　／　1年 ＝ 1日 × 365</p>
    <ul>
      <li><b>小さい子のいる家</b>：6歳未満の子がいる夫婦の平均。「そのほか」には園芸や家計の管理など、「買い物」には、家事や用事のための移動をふくみます（子どもの送りむかえは「小さい子の世話」に入っています）。ボランティア（1分ずつ）は入れていません。</li>
      <li><b>大人2人</b>：調査に答えた男性と女性（10歳以上）の平均をたして、育児を0にした設定です。</li>
      <li><b>ひとり</b>：大人2人の約半分にした設定（めやす）です。</li>
      <li><b>来てもらうときの費用</b>：1回の時間 × 1週間の回数 × 1時間の料金 × 365 ÷ 84（＝1か月の週の数）。交通費、入会金、キャンセル料は入れていません。</li>
      <li><b>片づく範囲</b>：来る人も、家の人と同じ速さで進むとしました（設定）。そうじの時間は、居間25％、台所20％、洗面・トイレ、お風呂、子ども部屋が15％ずつ、げんかん10％に分けています（設定）。</li>
      <li>同時に2つする「ながら家事」は、調査で「おもにしていたこと」の時間だけが入っています。だから、本当の手間はもっと多いかもしれません。</li>
    </ul>
"""

REFS = [
    f"総務省統計局「令和3年社会生活基本調査 詳細行動分類による生活時間に関する結果」（表2-1 男女別、表2-2 6歳未満の子供を持つ夫・妻の無償労働時間）{a(U['b'])}",
    f"内閣府経済社会総合研究所「無償労働の貨幣評価」（2023年公表・2021年の評価額、賃金率、機会費用法と代替費用法）{a(U['esri'])}",
    f"厚生労働省「全ての都道府県で地域別最低賃金の改定額が答申されました」（令和8年度・全国加重平均1,177円）{a(U['mw'])}",
    f"内閣官房 家事等の負担軽減に資するサービスの利用促進に関する関係府省連絡会議 第2回 資料1（2026年2月・業界団体の回答：利用頻度と料金、サービスの内容）{a(U['k1'])}",
    f"同 第2回 資料2（個人と家庭をつなぐサービス4社の回答：1時間3,000円前後、1回約3時間）{a(U['k2'])}",
    f"同 第2回 資料3（家政婦（夫）の業務内容の割合）{a(U['k3'])}",
    f"同 第4回 議事要旨（2026年6月・国家資格の第1回試験の目標）{a(U['k4'])}",
    f"厚生労働省「家事使用人の雇用ガイドライン」（2024年）{a(U['gl'])}",
    f"厚生労働省「労働時間・休日」（法定労働時間 1日8時間・1週間40時間）{a(U['h40'])}",
]

STYLE = r"""
<style>
.kn-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fdf1ea;border:1.5px solid #efbfa3;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}
.kn-req b{color:#93400f;font-size:12.5px;white-space:nowrap}.kn-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px}
.kn-lead b{color:#7a3410;background:linear-gradient(transparent 62%,#ffe08a 62%)}
.kn-note{font-size:12.5px;line-height:1.7;color:var(--ink-2);margin:6px 0 12px}
.panel.kn{padding-top:14px}
.kn-tabs{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:10px}.kn-tabs button{border:1.5px solid var(--line);background:#fff;border-radius:12px;font:inherit;font-weight:800;font-size:14px;line-height:1.35;min-height:54px;padding:5px 3px;cursor:pointer;color:var(--ink)}.kn-tabs button i{display:block;font-style:normal;font-size:17px}.kn-tabs button.on{background:#a4491a;border-color:#a4491a;color:#fff;box-shadow:inset 0 -4px 0 #ffcf5a}
#view3d.kn-st{aspect-ratio:16/9.4;border:0;border-radius:18px;background:linear-gradient(#cfe8f5 0,#eaf4ee 45%,#a9c98a 46%,#8fb573);box-shadow:0 14px 34px rgba(90,60,30,.26)}
#view3d.kn-st .load{color:#4a2c10;font-weight:800;flex-direction:column;gap:12px;z-index:2}#view3d.kn-st .load::before{content:"";width:120px;height:92px;background:linear-gradient(#b65b45,#b65b45) 0 0/0 0 no-repeat,#f7ecd8;clip-path:polygon(50% 0,100% 42%,88% 42%,88% 100%,12% 100%,12% 42%,0 42%);box-shadow:0 20px 12px -10px rgba(60,30,0,.35)}
#view3d .lbl{z-index:2;background:rgba(43,31,22,.78);color:#fff;border-color:rgba(255,255,255,.22);border-radius:8px}#view3d .lbl.acc{background:#c2521a;border-color:#ffc9a5}#view3d .lbl.sub{background:rgba(255,253,247,.86);color:#4c3a2b;border-color:rgba(90,60,30,.2);font-weight:700}
#view3d .lbl.rm{background:rgba(255,253,247,.84);color:#5a4632;border-color:rgba(90,60,30,.22);font-size:11.5px;padding:1px 6px}#view3d .lbl.rest{background:rgba(74,60,48,.72);border-color:rgba(255,255,255,.2)}
#knHud{position:absolute;left:12px;top:10px;z-index:4;color:#fff;pointer-events:none;background:rgba(48,30,18,.7);border-radius:12px;padding:7px 12px 8px;max-width:72%}
#knBig{font-size:25px;font-weight:900;line-height:1.2;font-variant-numeric:tabular-nums}#knBig small{font-size:14px;margin-left:2px}#knSub{font-size:13px;font-weight:700;margin-top:2px;line-height:1.5;font-variant-numeric:tabular-nums}
.kn-go{position:absolute;left:50%;bottom:12px;transform:translateX(-50%);z-index:4;border:0;border-radius:999px;background:linear-gradient(#ffdc55,#f5b400);color:#3a2300;font:inherit;font-weight:900;font-size:15px;padding:9px 20px;min-height:46px;box-shadow:0 4px 0 #a87400,0 10px 18px rgba(60,30,0,.3);cursor:pointer;white-space:nowrap}.kn-go:active{transform:translate(-50%,3px);box-shadow:0 1px 0 #a87400}#view3d button{-webkit-tap-highlight-color:transparent}
.kn-tl{width:100%;height:34px;margin:4px 0 0;accent-color:#a4491a;touch-action:pan-y}
.kn input[type=range]{-webkit-appearance:none;appearance:none;background:none;cursor:pointer}.kn input[type=range]::-webkit-slider-runnable-track{height:9px;border-radius:9px;background:linear-gradient(90deg,var(--c,#a4491a) var(--p,0%),#e8decc var(--p,0%))}.kn input[type=range]::-moz-range-track{height:9px;border-radius:9px;background:linear-gradient(90deg,var(--c,#a4491a) var(--p,0%),#e8decc var(--p,0%))}.kn input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:26px;height:26px;margin-top:-9px;border-radius:50%;background:#fff;border:6px solid var(--c,#a4491a);box-shadow:0 2px 5px rgba(60,30,0,.3)}.kn input[type=range]::-moz-range-thumb{width:16px;height:16px;border-radius:50%;background:#fff;border:6px solid var(--c,#a4491a)}.kn input[type=range]:focus-visible{outline:3px solid #ffcf5a;border-radius:10px}
.kn-row{display:grid;grid-template-columns:1.2fr 1fr;gap:8px;margin-top:10px}.kn-sg{display:flex;border:1.5px solid var(--line);border-radius:11px;overflow:hidden;background:#fff}.kn-sg button{flex:1 1 0;border:0;border-left:1px solid var(--line);background:#fff;font:inherit;font-size:13px;font-weight:800;line-height:1.3;min-height:44px;padding:3px 2px;cursor:pointer;color:var(--ink)}.kn-sg button:first-child{border-left:0}.kn-sg button.on{background:#3b2a20;color:#fff}.kn-sg small{display:block;font-size:11px;font-weight:700;opacity:.8}
.kn-msg{margin:10px 0 0;background:#fff8e6;border-left:5px solid #f0b400;border-radius:10px;padding:10px 13px;font-size:14.5px;line-height:1.7;font-weight:600}.kn-msg b{color:#93400f}
.kn-lab{font-size:14px;font-weight:800;margin:14px 0 6px}.kn-lab small{font-weight:700;color:var(--ink-2);font-size:12px;margin-left:4px}
.kn-gn{display:grid;gap:6px;margin-top:12px;position:relative}.kn-gn>div{display:grid;grid-template-columns:52px 1fr;gap:8px;align-items:center;font-size:12.5px;font-weight:800}.kn-gn .tr{position:relative;height:26px;border-radius:7px;background:repeating-linear-gradient(90deg,#f3ede2 0,#f3ede2 calc(100%/18 - 1px),#e4dac8 calc(100%/18 - 1px),#e4dac8 calc(100%/18));overflow:hidden}.kn-gn .tr i{position:absolute;top:3px;bottom:3px;border-radius:4px;min-width:3px}.kn-gn .tr u{position:absolute;top:0;bottom:0;width:2px;background:#2b1f16}.kn-gn .ax{height:14px;position:relative;font-size:11.5px;color:var(--ink-2)}.kn-gn .ax span{position:absolute;transform:translateX(-50%);white-space:nowrap}
.kn-tb{margin-top:12px;display:grid;gap:5px}.kn-tb>div{display:grid;grid-template-columns:minmax(96px,1.5fr) 2fr 74px 66px;gap:8px;align-items:center;font-size:13px;font-weight:700}.kn-tb em{font-style:normal;display:flex;align-items:center;gap:6px;line-height:1.3}.kn-tb em::before{content:"";flex:0 0 11px;height:11px;border-radius:3px;background:var(--c)}.kn-tb s{display:block;height:13px;border-radius:5px;background:#f0e9dd;text-decoration:none;overflow:hidden}.kn-tb s b{display:block;height:100%;background:var(--c);border-radius:5px}.kn-tb span{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.kn-pre{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}.kn-pre button{border:1.5px solid var(--line);background:#fff;border-radius:10px;font:inherit;font-weight:800;font-size:13.5px;line-height:1.35;min-height:50px;padding:4px 3px;cursor:pointer;color:var(--ink)}.kn-pre small{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}.kn-pre button.on{background:#fff1d0;border-color:#d99a00;box-shadow:0 0 0 2px #ffe08a}
.kn-add{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}.kn-add button,.kn-try button{flex:1 1 0;min-width:130px;border:1.5px solid #a4491a;background:#fff;color:#8a3a10;border-radius:10px;font:inherit;font-weight:800;font-size:13px;min-height:42px;padding:3px 6px;cursor:pointer}.kn-add button.on{background:#a4491a;color:#fff}
.kn-ppl{display:flex;gap:6px}.kn-ppl button{flex:1 1 0;border:2px solid var(--line);background:#fff;border-radius:12px;font:inherit;font-weight:800;font-size:13.5px;line-height:1.35;min-height:52px;padding:4px 2px;cursor:pointer;color:var(--ink);border-bottom-width:6px;border-bottom-color:var(--c)}.kn-ppl button.on{border-color:var(--c);background:#fffaf0}.kn-ppl small{display:block;font-size:11.5px;font-weight:700;color:var(--ink-2);font-variant-numeric:tabular-nums}
.kn-g2{display:grid;grid-template-columns:1fr 1fr;gap:2px 20px;margin-top:8px}.kn-r .h{display:flex;align-items:baseline;justify-content:space-between;gap:8px;font-weight:800;font-size:14px}.kn-r .h b{font-size:18px;color:#93400f;font-variant-numeric:tabular-nums;white-space:nowrap}.kn-r .h b small{font-size:12px}.kn-r .h label{display:flex;align-items:center;gap:6px}.kn-r .h label::before{content:"";width:11px;height:11px;border-radius:3px;background:var(--c,#a4491a)}.kn-r input[type=range]{display:block;width:100%;height:34px;margin:0;accent-color:var(--c,#a4491a);touch-action:pan-y}
.kn-sh{display:flex;height:34px;border-radius:10px;overflow:hidden;background:#f0e9dd}.kn-sh i{font-style:normal;display:flex;align-items:center;justify-content:center;color:#fff;font-size:13px;font-weight:900;white-space:nowrap;overflow:hidden;transition:width .4s}.kn-try{display:flex;gap:6px;margin-top:8px}
.kn-cards{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:12px}.kn-cards div{background:#fff;border:1.5px solid var(--line);border-radius:12px;padding:9px 11px 10px;min-width:0}.kn-cards span{display:block;font-size:12px;font-weight:700;color:var(--ink-2);line-height:1.4}.kn-cards b{display:block;font-size:22px;line-height:1.3;color:#3b2a20;font-variant-numeric:tabular-nums;white-space:nowrap}.kn-cards b small{display:inline;font-size:13px}.kn-cards small{display:block;font-size:12.5px;line-height:1.5;font-weight:700;color:var(--ink)}.kn-cards .hi{border-color:#e0a04a;background:#fff7e6}.kn-cards .hi b{color:#a4491a}
.kn-tip{margin:10px 0 0;font-size:14px;line-height:1.7;font-weight:600}
.kn-pk{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}.kn-pk button{border:1.5px solid var(--line);background:#fff;border-radius:10px;font:inherit;font-weight:800;font-size:13px;min-height:46px;padding:3px;cursor:pointer;color:var(--ink);line-height:1.3}.kn-pk button.on{background:#e6f5ec;border-color:#2c9a5e;color:#176b3d;box-shadow:0 0 0 2px #b7e3c8}
.kn-ok{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:12px}.kn-ok div{border-radius:12px;padding:10px 12px;font-size:13.5px;line-height:1.65;font-weight:600}.kn-ok b{display:block;font-size:14px;margin-bottom:2px}.kn-ok .y{background:#eaf7ef;border:1.5px solid #a9d9bc}.kn-ok .n{background:#fff4ee;border:1.5px solid #efc3ab}
.kn-eq{background:#fff3d6;border-radius:10px;padding:10px 14px;font-weight:700;text-align:center;line-height:1.9}.article .seo-refs li{overflow-wrap:anywhere}
[hidden]{display:none!important}
@media (max-width:640px){#view3d.kn-st{aspect-ratio:1/1.12}#view3d .lbl.rm{font-size:10.5px;padding:0 5px}#knHud{left:8px;top:8px;padding:6px 10px 7px;max-width:80%}#knBig{font-size:20px}#knSub{font-size:12px}.kn-go{left:calc(50% - 21px);font-size:14px;padding:8px 16px}.kn-tabs button{font-size:12.5px}.kn-row{grid-template-columns:1fr}.kn-g2{grid-template-columns:1fr}.kn-cards{gap:6px}.kn-cards div{padding:8px 7px}.kn-cards b{font-size:16.5px}.kn-cards small{font-size:11.5px}.kn-tb>div{grid-template-columns:104px 1fr 66px 58px;gap:6px;font-size:12.5px}.kn-pk button{font-size:12.5px}.kn-ok{grid-template-columns:1fr}.kn-pre button{font-size:12px;padding:4px 1px}.kn-sg button{font-size:12px}}
</style>
"""

BODY = r"""
  <section class="panel kn">
    <div class="kn-tabs" id="knTabs" role="group" aria-label="見る場面">
      <button type="button" data-x="0"><i>🏠</i>①1日を見る</button><button type="button" data-x="1"><i>🧮</i>②自分の家なら</button><button type="button" data-x="2"><i>🧹</i>③来てもらう</button>
    </div>
    <div id="view3d" class="view3d kn-st" role="img" aria-label="屋根を外した家の3D。朝から夜まで、家族が台所・洗面・お風呂・居間・子ども部屋・庭を回って家事をする。終わった家事の分だけ、家の前にコインが積もり、散らかった部屋が片づく">
      <div class="load">屋根をはずしています…</div>
      <div id="knHud"><div id="knBig">家事のねだん</div><div id="knSub"></div></div>
      <button type="button" class="kn-go" id="knGo">❚❚ とめる</button>
    </div>
    <input type="range" class="kn-tl" id="knT" min="6" max="23" step="0.02" value="6" aria-label="時刻を動かす">
    <p class="kn-msg" id="knMsg" aria-live="polite"></p>

    <div id="knP0">
      <div class="kn-gn" id="knGn" aria-hidden="true"></div>
      <div class="kn-tb" id="knTb"></div>
      <p class="kn-tip" id="knT0"></p>
    </div>

    <div id="knP1" hidden>
      <div class="kn-lab">家族をえらぶ<small>はじめの分数は、全国の平均から</small></div>
      <div class="kn-pre" id="knPre"><button type="button" data-x="0">ひとり<small>設定（めやす）</small></button><button type="button" data-x="1">大人2人<small>男女の平均</small></button><button type="button" data-x="2">小さい子のいる家<small>大人2人・6歳未満</small></button></div>
      <div class="kn-add"><button type="button" id="knAddC">＋ 大人をもう1人</button><button type="button" id="knAddK">＋ お手伝いする子</button></div>
      <div class="kn-lab">だれが、1日に何分？<small>人をえらんで、動かしてください</small></div>
      <div class="kn-ppl" id="knPpl" role="group" aria-label="人をえらぶ"></div>
      <div class="kn-g2" id="knSl"></div>
      <div class="kn-lab">時間の分け方</div>
      <div class="kn-sh" id="knSh"></div>
      <div class="kn-try"><button type="button" id="knEq">大人で同じ時間ずつにしてみる</button><button type="button" id="knRe">はじめの平均にもどす</button></div>
      <div class="kn-lab">1時間のねだんの決め方</div>
      <div class="kn-sg" id="knWm" role="group" aria-label="時給の決め方"><button type="button" data-x="0">プロの時給<small>家事ごと</small></button><button type="button" data-x="1">外で働く<small>1,574円</small></button><button type="button" data-x="2">最低賃金<small>1,177円</small></button><button type="button" data-x="3">自分で<small>決める</small></button></div>
      <div class="kn-r" id="knOwnR" style="margin-top:8px" hidden><div class="h"><label for="knOwn">1時間のねだん</label><b id="knOwnV"></b></div><input type="range" id="knOwn" min="1000" max="5000" step="10" value="1574"></div>
      <div class="kn-cards"><div id="c1"><span>1日</span><b></b><small></small></div><div id="c2" class="hi"><span>1か月</span><b></b><small></small></div><div id="c3"><span>1年</span><b></b><small></small></div></div>
      <p class="kn-tip" id="knT1"></p>
    </div>

    <div id="knP2" hidden>
      <div class="kn-lab">たのむ家事<small>左から順に進みます</small></div>
      <div class="kn-pk" id="knPk" role="group" aria-label="たのむ家事"><button type="button" data-x="clean">🧹 そうじ</button><button type="button" data-x="wash">👕 洗濯</button><button type="button" data-x="cook">🍳 料理</button><button type="button" data-x="shop">🛒 買い物</button></div>
      <div class="kn-g2">
        <div class="kn-r"><div class="h"><label for="knV">1週間に来る回数</label><b id="knVv"></b></div><input type="range" id="knV" min="1" max="7" step="1" value="1"></div>
        <div class="kn-r"><div class="h"><label for="knH">1回の時間</label><b id="knHv"></b></div><input type="range" id="knH" min="1" max="6" step="0.5" value="3"></div>
        <div class="kn-r"><div class="h"><label for="knF">1時間の料金</label><b id="knFv"></b></div><input type="range" id="knF" min="2500" max="6000" step="100" value="4000"></div>
      </div>
      <div class="kn-cards"><div id="h1" class="hi"><span>1か月の費用</span><b></b><small></small></div><div id="h2"><span>へる家事の時間</span><b></b><small></small></div><div id="h3"><span>たのんだ家事のうち</span><b></b><small></small></div></div>
      <div class="kn-tb" id="knHb"></div>
      <p class="kn-tip" id="knT2"></p>
      <div class="kn-ok"><div class="y"><b>たのめることが多い</b>そうじ・洗濯・料理・買い物・整理整とん</div><div class="n"><b>たのめない（一般的な例）</b>契約で決めていないこと・資格がいる仕事・高い所などの危ない作業</div></div>
    </div>

    <div class="kn-row">
      <div class="kn-sg" id="knCam" role="group" aria-label="カメラ"><button type="button" data-x="auto">おまかせ</button><button type="button" data-x="all">家ぜんたい</button><button type="button" data-x="top">真上</button></div>
      <div class="kn-sg" id="knSpd" role="group" aria-label="速さ"><button type="button" data-x="0.45">ゆっくり</button><button type="button" data-x="1">ふつう</button><button type="button" data-x="2">はやい</button></div>
    </div>

    <div style="text-align:center;margin-top:18px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 でシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
// ================= 計算：家事の時間とねだん・1日の予定・来てもらう =================
const CH = __CH__, PRE = [__ONE__, __TWO__, __KID__], OC = __OC__, MW = __MW__;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), $ = id => document.getElementById(id), PC = ['#c2521a', '#2c7a8c', '#7a8f2a', '#d08a00'];
const KN = window.KN = { tab: 0, pre: 2, ppl: [], wm: 0, own: OC, sel: 0, T: 6.1, T0: 6, T1: 23, play: true, spd: 1, cam: 'auto', ver: 0, v: 1, h: 3, fee: 4000, pick: { clean: true, wash: false, cook: false, shop: false }, reduce: matchMedia('(prefers-reduced-motion:reduce)').matches, CH, PC, OC, MW, PRE, u: 0 };
const man = m => ({ id: 'A', m: m.slice() }), NM = { A: '大人A', B: '大人B', C: '大人C', K: 'お手伝いの子' };
const wage = i => [CH[i].w, OC, MW, KN.own][KN.wm], sum = a => a.reduce((x, y) => x + y, 0);
KN.wage = wage; KN.name = p => NM[p.id];
KN.mins = () => CH.map((c, i) => sum(KN.ppl.map(p => p.m[i]))); KN.yenOf = p => sum(p.m.map((x, i) => x * wage(i) / 60)); KN.day = () => sum(KN.ppl.map(KN.yenOf));
// ---- 1日の予定（順番は設定）。[名前, 始めたい時刻, 分数の割合, 場所, 動き] ----
const PLAN = {
  cook: [9, ['夕ごはんを作る', 17.3, .42, 'stove', 'cook'], ['お皿を洗う', 19.7, .17, 'sink', 'dish'], ['朝ごはんを作る', 6.2, .2, 'stove', 'cook'], ['朝のお皿を洗う', 7.9, .09, 'sink', 'dish'], ['昼ごはんの用意', 11.7, .12, 'stove', 'cook']],
  clean: [9, ['居間のそうじ', 9.7, .4, 'vacL', 'vac'], ['お風呂そうじ', 16.6, .22, 'tub', 'scrub'], ['部屋の片づけ', 10.6, .2, 'kids', 'tidy'], ['トイレ・洗面のそうじ', 10.3, .18, 'wc', 'scrub']],
  wash: [10, ['洗たく機を回す', 8.3, .28, 'washer', 'dish'], ['洗たく物をほす', 8.8, .36, 'line', 'hang'], ['たたんで しまう', 16, .36, 'fold', 'fold']],
  misc: [10, ['ごみ出し', 7.5, .16, 'bin', 'carry'], ['家計・手紙・在庫を見る', 21, .46, 'desk', 'write'], ['庭の手入れ', 15.2, .38, 'yard', 'broom']],
  shop: [1, ['買い物・用事', 13, 1, 'shop', 'out']],
  care: [14, ['着がえ・朝の世話', 6.9, .16, 'kidA', 'care'], ['いっしょに遊ぶ', 14, .3, 'play', 'care'], ['ねかしつけ', 20.2, .2, 'kidB', 'care'], ['お風呂・身のまわり', 18.6, .18, 'tub', 'care'], ['見守り', 10.9, .16, 'play', 'care']] };
const ORD = { cook: [1, 2, 0, 3, 4], clean: [1, 0, 3, 2], wash: [2, 1, 0], care: [3, 1, 2, 0, 4] };   // 2人目からは、先にする家事をかえる
function plan() {
  const out = [];
  KN.ppl.forEach((p, pi) => {
    let L = []; CH.forEach((c, i) => { const m = p.m[i]; if (!m) return; const [u, ...a] = PLAN[c.k], o = pi && ORD[c.k] ? ORD[c.k].map(j => a[j]) : a, q = o.slice(0, clamp(Math.floor(m / u), 1, a.length)), w = sum(q.map(x => x[2])); q.forEach(x => L.push({ p: pi, c: i, n: x[0], t0: x[1], d: m * x[2] / w / 60, y: m * x[2] / w * wage(i) / 60, spot: x[3], act: x[4] })); });
    L.sort((a, b) => a.t0 - b.t0); let e = 5; L.forEach(b => { b.t0 = Math.max(b.t0, e + .04); e = b.t0 + b.d; }); let z = 23.4; for (let i = L.length - 1; i >= 0; i--) { const b = L[i]; if (b.t0 + b.d > z) b.t0 = z - b.d; z = b.t0 - .04; }
    out.push(...L);
  });
  return out.sort((a, b) => a.t0 - b.t0);
}
// ---- 部屋のようす（0＝片づいている、1＝たまっている）を2分ごとに計算 ----
const KEYS = ['dish', 'lint', 'line', 'fold', 'dust', 'toy', 'grime', 'wc', 'trash', 'binb', 'leaf', 'food', 'bag'];
function states(B) {
  const st = 1 / 30, s = { dish: .12, lint: 1, line: 0, fold: 0, dust: 1, toy: 1, grime: 1, wc: 1, trash: 1, binb: 0, leaf: 1, food: 0, bag: 0 }, S = []; let ft = 99;
  for (let t = KN.T0; t <= KN.T1 + .1; t += st) {
    for (const b of B) {
      if (t < b.t0 || t >= b.t0 + b.d + st) continue; if (!b.s) b.s = { ...s }; const f = Math.min(1, st / b.d), end = t + st >= b.t0 + b.d, dn = (k, all = 1) => { s[k] = Math.max(0, s[k] - f * Math.max(.12, b.s[k]) * all); if (end && all === 1) s[k] = 0; };
      if (b.act === 'cook' && end) { s.food = 1; s.bag = 0; ft = t; } if (b.spot === 'sink') dn('dish'); if (b.spot === 'washer') dn('lint'); if (b.spot === 'line') { s.line = Math.min(1, s.line + f); dn('lint'); } if (b.spot === 'fold') { dn('line'); s.fold = Math.min(1, s.fold + f); }
      if (b.spot === 'vacL') dn('dust'); if (b.spot === 'kids') dn('toy'); if (b.spot === 'tub' && b.act === 'scrub') dn('grime'); if (b.spot === 'wc') dn('wc'); if (b.spot === 'bin') { dn('trash'); if (end) s.binb = 1; } if (b.spot === 'yard') dn('leaf'); if (b.spot === 'play') s.toy = Math.min(.55, Math.max(s.toy, s.toy + f * .4)); if (b.spot === 'shop' && end) s.bag = 1;
    }
    if (s.food && t > ft + .75) { s.food = 0; s.dish = Math.min(1, s.dish + .5); } if (t > 18.6) s.lint = Math.min(1, s.lint + st * .14);
    S.push({ ...s });
  }
  B.forEach(b => delete b.s); return S;
}
KN.at = T => { const S = KN.st, x = clamp((T - KN.T0) * 30, 0, S.length - 1), i = Math.floor(x), a = S[i], b = S[Math.min(S.length - 1, i + 1)], o = {}; for (const k of KEYS) o[k] = a[k] + (b[k] - a[k]) * (x - i); return o; };
KN.earn = T => { const y = CH.map(() => 0), m = CH.map(() => 0); for (const b of KN.B) { const k = clamp((T - b.t0) / b.d); y[b.c] += b.y * k; m[b.c] += b.d * 60 * k; } return { y, m, Y: sum(y), M: sum(m) }; };
KN.cur = (T, p) => KN.B.find(b => b.p === p && T >= b.t0 && T < b.t0 + b.d);
// ---- 来てもらう：1週間に来る時間を、たのんだ家事へ順番に当てる ----
const ROOM = [['kitchen', '台所', .2, 'sink', 'dish'], ['wc', '洗面・トイレ', .15, 'wc', 'scrub'], ['bath', 'お風呂', .15, 'tub', 'scrub'], ['living', '居間', .25, 'vacL', 'vac'], ['kids', '子ども部屋', .15, 'kids', 'tidy'], ['hall', 'げんかん', .1, 'hall', 'vac']];
KN.help = () => {
  const m = KN.mins(), k = i => m[i] * 7, T = []; if (KN.pick.clean) ROOM.forEach(([id, n, s, sp, act]) => T.push({ id, n: id === 'kids' && !m[5] ? 'ねる部屋' : n, need: k(1) * s, spot: sp, act, c: 1 }));
  if (KN.pick.wash) T.push({ id: 'wash', n: '洗濯', need: k(2), spot: 'line', act: 'hang', c: 2 }); if (KN.pick.cook) T.push({ id: 'cook', n: '料理', need: k(0), spot: 'stove', act: 'cook', c: 0 }); if (KN.pick.shop) T.push({ id: 'shop', n: '買い物', need: k(4), spot: 'shop', act: 'out', c: 4 });
  const cap = KN.v * KN.h * 60; let r = cap; T.forEach(t => { t.got = Math.min(r, t.need); r -= t.got; }); const need = sum(T.map(t => t.need)), used = cap - r, wk = 365 / 84;
  return { T: T.filter(t => t.need > 0), cap, need, used, left: r, rate: need ? used / need : 0, cost: KN.v * KN.h * KN.fee * wk, lo: KN.v * KN.h * 3000 * wk, hi: KN.v * KN.h * 5000 * wk, hrs: used / 60 * wk, all: sum(m) * 7 };
};
// ================= 表示 =================
const n0 = x => Math.round(x).toLocaleString(), yen = x => x >= 1e4 ? '約' + (x / 1e4 >= 100 ? Math.round(x / 1e4) : (x / 1e4).toFixed(1)) + '<small>万円</small>' : n0(x) + '<small>円</small>', tx = s => s.replace(/<[^>]+>/g, '');
const hm = (x, s) => { x = Math.round(x); const h = Math.floor(x / 60), m = x % 60, a = s ? '<small>時間</small>' : '時間', b = s ? '<small>分</small>' : '分'; return (h ? h + a : '') + (m || !h ? m + b : ''); }, clk = t => { const m = Math.round(t * 60 + .001); return Math.floor(m / 60) + ':' + String(m % 60).padStart(2, '0'); };
KN.hm = hm; KN.yt = x => tx(yen(x));
const last = {}, put = (id, t) => { if (last[id] !== t) { last[id] = t; $(id).innerHTML = t; } }, seg = (id, x) => [...$(id).children].forEach(b => { const on = b.dataset.x === String(x); b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }), card = (id, b, s) => { const e = $(id); e.children[1].innerHTML = b; e.children[2].innerHTML = s; };
let hold = 0, dragT = false;
document.querySelector('.panel.kn').addEventListener('input', e => { if (e.target.type === 'range') fill(e.target); });
function calc(re) {
  KN.B = plan(); KN.T1 = Math.max(22.5, ...KN.B.map(b => b.t0 + b.d + .3)); KN.T0 = Math.min(6, ...KN.B.map(b => b.t0 - .1)); KN.st = states(KN.B); KN.H = KN.help(); if (re) KN.T = KN.T0 + .1; KN.T = clamp(KN.T, KN.T0, KN.T1); hold = 0; KN.ver++; panel(); draw(); document.querySelectorAll('.panel.kn input[type=range]').forEach(fill);
}
function setPre(i) { KN.pre = i; KN.ppl = PRE[i].map((m, j) => ({ id: 'AB'[j], m: m.slice() })); KN.sel = 0; }
function panel() {
  const t = KN.tab, m = KN.mins(), D = KN.day(), tm = sum(m); seg('knTabs', t); seg('knCam', KN.cam); seg('knSpd', KN.spd); for (let i = 0; i < 3; i++) $('knP' + i).hidden = i !== t; $('knT').hidden = $('knSpd').hidden = t !== 0; $('knGo').hidden = t === 1; $('knT').min = KN.T0; $('knT').max = KN.T1;
  put('knMsg', ['朝から夜までの家事を早送り。終わった家事の分だけ、家の前に<b>コイン（1まい100円分）</b>が積もります。散らかった部屋が片づくようすも見てください。', '家族の足もとのコインは、<b>1日の家事のねだん（1まい500円分）</b>。高さをくらべられます。人をえらんで、分数を動かしてみましょう。', '来てもらう人が、<b>1週間のうちにどこまで片づけられるか</b>を見ます。必要な時間は、②で入れた家事の時間です。前の札は曜日で、色のついた日が来る日の例です。'][t]);
  if (t === 0) {
    const A = KN.T0, W = KN.T1 - A; put('knGn', KN.ppl.map((p, i) => `<div><span style="color:${PC[i]}">${p.id === 'K' ? '子' : NM[p.id]}</span><div class="tr">${KN.B.filter(b => b.p === i).map(b => `<i style="left:${((b.t0 - A) / W * 100).toFixed(2)}%;width:${(b.d / W * 100).toFixed(2)}%;background:${CH[b.c].c}"></i>`).join('')}<u></u></div></div>`).join('') + `<div><span></span><div class="ax">${[6, 9, 12, 15, 18, 21].map(h => `<span style="left:${(h - A) / W * 100}%">${h}時</span>`).join('')}</div></div>`);
    put('knT0', `1日の合計は <b>${hm(tm)}・${n0(D)}円分</b>。1か月なら <b>${KN.yt(D * 365 / 12)}分</b>です。順番と時刻は設定で、②で入れた数字がここに反映されます。`);
  }
  if (t === 1) {
    seg('knPre', KN.pre); $('knAddC').classList.toggle('on', KN.ppl.some(p => p.id === 'C')); $('knAddK').classList.toggle('on', KN.ppl.some(p => p.id === 'K')); $('knAddC').hidden = KN.ppl.length < 2;
    put('knPpl', KN.ppl.map((p, i) => `<button type="button" data-x="${i}" style="--c:${PC[i]}" class="${i === KN.sel ? 'on' : ''}" aria-pressed="${i === KN.sel}">${NM[p.id]}<small>${hm(sum(p.m))}</small></button>`).join(''));
    const p = KN.ppl[KN.sel]; CH.forEach((c, i) => { const e = $('ks' + i); if (document.activeElement !== e || +e.value !== p.m[i]) e.value = p.m[i]; put('kv' + i, hm(p.m[i], 1)); });
    put('knSh', KN.ppl.map((q, i) => { const s = tm ? sum(q.m) / tm * 100 : 0; return `<i style="width:${s}%;background:${PC[i]}">${s >= 12 ? (s >= 24 ? NM[q.id] + ' ' : '') + Math.round(s) + '%' : ''}</i>`; }).join(''));
    seg('knWm', KN.wm); $('knOwnR').hidden = KN.wm !== 3; $('knOwn').value = KN.own; put('knOwnV', n0(KN.own) + '<small>円</small>');
    card('c1', yen(D), hm(tm)); card('c2', yen(D * 365 / 12), '約' + Math.round(tm / 60 * 365 / 12) + '時間'); card('c3', yen(D * 365), '約' + n0(tm / 60 * 365) + '時間');
    put('knT1', `1週間にすると <b>約${(tm * 7 / 60).toFixed(1)}時間</b>。フルタイムの仕事（1週間40時間まで）の <b>約${(tm * 7 / 60 / 40).toFixed(1)}人分</b>の長さです。お金に直すのは、見えにくい大変さを見えるようにするため。だれがどれだけするのがよいかは、家ごとにちがいます。`);
  }
  if (t === 2) {
    const h = KN.H; [...$('knPk').children].forEach(b => { const on = KN.pick[b.dataset.x]; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); $('knV').value = KN.v; $('knH').value = KN.h; $('knF').value = KN.fee; put('knVv', '週' + KN.v + '<small>回</small>'); put('knHv', KN.h + '<small>時間</small>'); put('knFv', n0(KN.fee) + '<small>円</small>');
    card('h1', yen(h.cost), `1時間3,000〜5,000円なら<br>${KN.yt(h.lo)}〜${KN.yt(h.hi).replace('約', '')}`); card('h2', '約' + h.hrs.toFixed(0) + '<small>時間/月</small>', `家事ぜんたいの約${h.all ? Math.round(h.used / h.all * 100) : 0}%`); card('h3', Math.round(h.rate * 100) + '<small>%</small>', '来てもらう時間でできる分');
    put('knHb', h.T.map(t => { const k = t.got / t.need; return `<div style="--c:${CH[t.c].c}"><em>${t.n}</em><s><b style="width:${k * 100}%"></b></s><span>${Math.round(t.got)}/${Math.round(t.need)}分</span><span>${Math.round(k * 100)}%</span></div>`; }).join(''));
    put('knT2', !h.T.length ? 'たのむ家事を1つ以上えらんでください。' : h.left > 1 ? `たのんだ家事は1週間分が全部おわり、<b>約${hm(h.left)}</b>あまります。ほかの家事をたすか、時間をへらせそうです。` : h.rate < 1 ? `のこりは1週間に<b>約${hm(h.need - h.used)}</b>。全部をたのまなくても、<b>大変な所だけ</b>たのむ使い方もできます。` : 'たのんだ家事の1週間分が、ちょうどおわります。');
  }
}
const fill = e => e.style.setProperty('--p', ((e.value - e.min) / (e.max - e.min) * 100).toFixed(1) + '%');
function draw() {
  const t = KN.tab;
  if (t === 0) {
    const e = KN.earn(KN.T); if (!dragT) $('knT').value = KN.T; fill($('knT')); put('knBig', clk(KN.T) + (KN.T >= KN.T1 - .02 ? '<small>1日おわり</small>' : '')); put('knSub', `ここまで ${hm(e.M)}<br>${n0(e.Y)}円分`);
    const x = ((KN.T - KN.T0) / (KN.T1 - KN.T0) * 100).toFixed(1) + '%'; $('knGn').querySelectorAll('u').forEach(u => u.style.left = x);
    const mx = Math.max(1, ...KN.mins().map((m, i) => m * wage(i) / 60)); put('knTb', CH.map((c, i) => `<div style="--c:${c.c}"><em>${c.n}</em><s><b style="width:${(e.y[i] / mx * 100).toFixed(1)}%"></b></s><span>${hm(e.m[i])}</span><span>${n0(e.y[i])}円</span></div>`).join(''));
  } else if (t === 1) { const D = KN.day(); put('knBig', `1か月 ${yen(D * 365 / 12)}<small>分</small>`); put('knSub', `1日 ${hm(sum(KN.mins()))}・${n0(D)}円分`); }
  else { const h = KN.H; put('knBig', `1か月 ${yen(h.cost)}`); put('knSub', `週${KN.v}回・1回${KN.h}時間<br>たのんだ家事の${Math.round(h.rate * 100)}%`); }
  put('knGo', KN.play ? '❚❚ とめる' : '▶ 動かす');
}
let dT = -1; KN.tick = dt => { if (KN.tab === 0 && KN.T !== dT) { dT = KN.T; draw(); } if (KN.tab === 0 && KN.play && !dragT) { if (KN.T >= KN.T1) { hold += dt; if (hold > 4) { KN.T = KN.T0 + .05; hold = 0; } } else KN.T = Math.min(KN.T1, KN.T + dt * .23 * KN.spd); draw(); } };
// ---- 操作 ----
const pick = (id, f) => $(id).addEventListener('click', e => { const b = e.target.closest('button'); if (b) f(b.dataset.x); });
KN.setTab = i => { KN.tab = i; KN.play = true; calc(i === 0); };
pick('knTabs', x => KN.setTab(+x)); pick('knCam', x => { KN.cam = x; panel(); }); pick('knSpd', x => { KN.spd = +x; panel(); }); pick('knPre', x => { setPre(+x); calc(1); }); pick('knPpl', x => { KN.sel = +x; panel(); CH.forEach((c, i) => fill($('ks' + i))); }); pick('knWm', x => { KN.wm = +x; calc(); }); pick('knPk', x => { KN.pick[x] = !KN.pick[x]; calc(); });
CH.forEach((c, i) => $('ks' + i).addEventListener('input', e => { const p = KN.ppl[KN.sel], o = sum(p.m) - p.m[i]; p.m[i] = Math.min(+e.target.value, 1020 - o); e.target.value = p.m[i]; calc(); }));
$('knAddC').addEventListener('click', () => { const i = KN.ppl.findIndex(p => p.id === 'C'); if (i >= 0) KN.ppl.splice(i, 1); else KN.ppl.splice(2, 0, { id: 'C', m: [20, 10, 10, 10, 0, 0] }); KN.sel = i >= 0 ? 0 : KN.ppl.findIndex(p => p.id === 'C'); calc(); });
$('knAddK').addEventListener('click', () => { const i = KN.ppl.findIndex(p => p.id === 'K'); if (i >= 0) KN.ppl.splice(i, 1); else KN.ppl.push({ id: 'K', m: [10, 10, 0, 0, 0, 0] }); KN.sel = i >= 0 ? 0 : KN.ppl.length - 1; calc(); });
$('knEq').addEventListener('click', () => { const ad = KN.ppl.filter(p => p.id !== 'K'); CH.forEach((c, i) => { let s = sum(ad.map(p => p.m[i])); ad.forEach((p, j) => { const v = Math.round(s / (ad.length - j)); p.m[i] = v; s -= v; }); }); calc(); }); $('knRe').addEventListener('click', () => { setPre(KN.pre); calc(); });
$('knOwn').addEventListener('input', e => { KN.own = +e.target.value; calc(); }); $('knV').addEventListener('input', e => { KN.v = +e.target.value; calc(); }); $('knH').addEventListener('input', e => { KN.h = +e.target.value; calc(); }); $('knF').addEventListener('input', e => { KN.fee = +e.target.value; calc(); });
$('knT').addEventListener('input', e => { dragT = true; KN.play = false; KN.T = +e.target.value; hold = 0; draw(); }); $('knT').addEventListener('change', () => { dragT = false; });
$('knGo').addEventListener('click', () => { if (!KN.play && KN.T >= KN.T1 - .01) KN.T = KN.T0; KN.play = !KN.play; draw(); });
const shareText = () => { const D = KN.day(); return KN.tab === 2 ? `【家事のねだん 3D】家事代行に週${KN.v}回・${KN.h}時間来てもらうと、1か月 ${KN.yt(KN.H.cost)}（1時間${n0(KN.fee)}円の計算）。家事の時間は月に約${KN.H.hrs.toFixed(0)}時間へる。` : `【家事のねだん 3D】うちの家事は1日 ${hm(sum(KN.mins()))}。仕事の時給で数えると、1か月で${KN.yt(D * 365 / 12)}分だった。`; };
$('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n#シミュラボ\n') + '&url=' + encodeURIComponent('https://shimulabo.com/sims/kaji-nedan/'), '_blank', 'noopener'));
$('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + ' https://shimulabo.com/sims/kaji-nedan/'); $('copyBtn').textContent = 'コピーしました'; setTimeout(() => $('copyBtn').textContent = '結果をコピー', 1600); } catch (e) {} });
window.__t = Object.assign(window.__t || {}, { KN });
setPre(2); calc(1);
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
    sl = "".join(f'<div class="kn-r" style="--c:{c["c"]}"><div class="h"><label for="ks{i}">{c["n"]}</label><b id="kv{i}"></b></div><input type="range" id="ks{i}" min="0" max="{c["mx"]}" step="1" value="0"></div>' for i, c in enumerate(CH))
    body = BODY.replace('<div class="kn-g2" id="knSl"></div>', f'<div class="kn-g2" id="knSl">{sl}</div>')
    js = JS
    for k, v in dict(__CH__=CH, __ONE__=ONE, __TWO__=TWO, __KID__=KID, __OC__=OC, __MW__=MW).items():
        js = js.replace(k, json.dumps(v, ensure_ascii=False))
    ver = hashlib.md5(io.open(os.path.join(ROOT, "sims", SLUG, "view3d.js"), "rb").read()).hexdigest()[:8]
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
<link rel="stylesheet" href="../../assets/three/sim3d.css?v=1">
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
    <p class="kn-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead kn-lead">{LEAD}</p>
  </div>
{body}
  <p class="kn-note">{NOTE}</p>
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
    print("wrote", out, f"| 1日 {hm(kh)} {kd:,.0f}円 1か月 {km:,.0f}円 1年 {kn:,.0f}円 | 育児のぞく {nocare * 365 / 12:,.0f}円 | 大人2人 {hm(th_)} {tm:,.0f}円 | 週 {kh * 7 / 60:.1f}h")
