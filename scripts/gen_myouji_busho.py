# -*- coding: utf-8 -*-
"""同じ名字の戦国武将しらべ（2026-12-17・リクエスト「名前でわかる血のつながっている有名武将」「自分のご先祖さまは有名ぶし？」）
   sims/myouji-busho/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_myouji_busho.py
   名字を入れる（または一覧からえらぶ）と、同じ名字の戦国武将・その家のルーツ（源平藤橘など）・名字のもとになった地名が出る。
   あわせて「同じ名字でも血がつながっているとはかぎらない」ことを、家系図のおうぎ（Canvas）と計算でたしかめる。
   武将と家の説明は、コトバンクにのっている辞典・事典で確かめた範囲だけ（LIST の各項目）。人口は国立社会保障・人口問題研究所の表。
   表にない年の人口・1世代の年数・「名字は父から子へ」の線は、このページの設定（めやす）。
   数字はこのファイルの定数から計算して、本文と JS の両方に入れる。"""
import html as H, io, json, math, os, sys
from urllib.parse import quote

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "myouji-busho"
NAME = "同じ名字の戦国武将しらべ"
CAT = "ふしぎ・現象"
REQS = ["名前でわかる血のつながっている有名武将", "自分のご先祖さまは有名ぶし？"]
TITLE = "同じ名字の戦国武将しらべ｜名字のルーツと「血はつながっている？」を家系図と計算でたしかめる｜シミュラボ"
DESC = ("名字を入れる（または一覧からえらぶ）と、同じ名字の有名な戦国武将と、その家のルーツ（源氏・平氏・藤原氏など）、名字のもとになった地名がわかる無料シミュレーター。"
        "同じ名字でも血がつながっているとはかぎらないことを、家系図が広がるアニメと、何代前に何人のご先祖がいたかの計算でたしかめます。出典つき。名字はどこにも送りません。")
OG_T = "同じ名字の\n戦国武将しらべ"
OG_D = "名字を入れると、同じ名字の戦国武将と名字のルーツがわかる。でも血はつながっている？ 家系図と計算でたしかめよう。"
H1 = "同じ名字の<br>戦国武将しらべ"
LEAD = ("名字を入れるか、下の一覧からえらんでください。同じ名字の戦国武将と、その家のルーツ、名字のもとになった地名が出ます。"
        "先に答えを言うと、同じ名字でも、血がつながっているとはかぎりません。そのわけを、家系図のアニメと計算でたしかめましょう。")
NOTE = ("武将と家の説明は、辞典・事典で確かめた内容だけをのせています。「あなたの先祖は◯◯です」とは言いません（名字だけでは、わからないからです）。"
        "入れた名字は、このページの中だけで使い、どこにも送りません。")

# ---------- 人口（千人）：国立社会保障・人口問題研究所『人口統計資料集 2025』表1-6・表1-1 の値 ----------
POP = [[725, 4512.2], [800, 5506.2], [1150, 6836.9], [1600, 12273.0], [1721, 31278.5], [1786, 30103.8], [1792, 29869.7], [1846, 32297.2],
       [1872, 34806], [1900, 43847], [1920, 55963], [1950, 83200], [2000, 126926], [2020, 126146]]
GEN_SRC = 29.62          # 同 表4-16：1950年の母の平均出生年齢（すべての子）
K = dict(
    YEAR=2015,           # 設定：はじめの「生まれた年」
    GEN=29.6,            # 設定：はじめの「1世代の年数」（GEN_SRC を小数1けたにした値）
    GMIN=20, GMAX=35,    # 設定：スライダーのはんい
    YMIN=1930, YMAX=2026,
    DM=9,                # 設定：家系図のおうぎで、1人ずつ区切ってかく代の上限（それより外はまとめてかく）
    SPD=2.6,             # 設定：アニメで1秒にさかのぼる代の数
)
ERAS = [[2019, "令和"], [1989, "平成"], [1926, "昭和"], [1912, "大正"], [1868, "明治時代"], [1603, "江戸時代"], [1573, "安土桃山時代"],
        [1467, "室町時代（戦国のころ）"], [1336, "室町時代"], [1185, "鎌倉時代"], [794, "平安時代"], [710, "奈良時代"], [-9999, "それより前"]]

KIND = {"gen": ("源氏", "#2563eb"), "hei": ("平氏", "#dc2626"), "tou": ("藤原氏", "#7c3aed"), "hoka": ("そのほかの氏", "#0d9488"),
        "kae": ("名字を変えた・ついだ", "#c2410c"), "fumei": ("はっきりしない", "#6b7280")}

# ---------- 18の名字（コトバンクの「◯◯氏」「人物名」のページで確かめた内容だけ） ----------
# k=名字 y=よみ b=武将 by=よみ yrs=生没年の表示 ref=計算に使う年 rk=born/died base=生まれ・本拠 kind/kl=ルーツの分類と表示
# root=家のルーツ place=名字のもと secret=名字のひみつ chg=名字や姓を変えた・もらった・ついだ話があるか w=[氏のページ, 人物のページ]
LIST = [
    dict(k="織田", y="おだ", b="織田信長", by="おだ のぶなが", yrs="1534〜1582年", ref=1534, rk="born", base="尾張（今の愛知県）の生まれ",
         kind="fumei", kl="はっきりしない（信長は平氏を名のった）",
         root="もとの氏は「未詳（わからない）」と書く辞典があります。信長ははじめ藤原氏を、のちに平氏を名のりました。平氏を名のったことについて、辞典には「根拠はない」と書かれています。",
         place="越前国（今の福井県）の織田荘。先祖がここに住んでいて、織田を名のったと考えられています。",
         secret="名のる氏を、藤原から平に変えています。昔の「◯◯氏の子孫」という名のりは、変わることがありました。", chg=True, w=["織田氏", "織田信長"]),
    dict(k="豊臣", y="とよとみ", b="豊臣秀吉", by="とよとみ ひでよし", yrs="1537〜1598年（1536年生まれとする辞典もあります）", ref=1537, rk="born", base="尾張（今の愛知県）の生まれ",
         kind="hoka", kl="朝廷からもらった新しい姓",
         root="「豊臣」は名字ではなく、1586年に朝廷からもらった姓（せい）です。名字は、木下から羽柴に変えました（1573年）。生まれについては「なぞにつつまれている」と書く事典があります。",
         place="地名からついた名ではありません。朝廷からもらった姓です。",
         secret="秀吉は、ほかの大名にも「羽柴」の名字や「豊臣」の姓をあたえました。だから当時は、血がつながっていない「羽柴」「豊臣」がたくさんいました。", chg=True, w=["豊臣氏", "豊臣秀吉"]),
    dict(k="徳川", y="とくがわ", b="徳川家康", by="とくがわ いえやす", yrs="1542〜1616年（1543年生まれとする辞典もあります）", ref=1542, rk="born", base="三河（今の愛知県）の岡崎城の生まれ",
         kind="fumei", kl="源氏を名のった（はっきりしない）",
         root="もとの名字は松平です。1566年に朝廷のゆるしをえて、徳川に変えました。源氏の新田氏の流れと名のりましたが、辞典には、先祖と新田氏の関係は「明確でない」と書かれています。",
         place="上野国 新田郡の徳川郷（今の群馬県太田市）。もとの名字の松平は、三河国の松平郷（今の愛知県豊田市）です。",
         secret="家康は、自分の代で名字を変えました。徳川を名のれたのは本家などにかぎられ、分かれた家は松平を名のりました。", chg=True, w=["徳川氏", "徳川家康"]),
    dict(k="武田", y="たけだ", b="武田信玄", by="たけだ しんげん", yrs="1521〜1573年", ref=1521, rk="born", base="甲斐（今の山梨県）の生まれ",
         kind="gen", kl="源氏（清和源氏）",
         root="清和源氏です。源義光の子の義清を先祖とする、甲斐源氏の家です。",
         place="甲斐国 巨摩郡の武田（荘園の役人になって名のった、とする事典）と、常陸国の武田郷（今の茨城県ひたちなか市。ここから甲斐にうつった、とする辞典）の、2つの説明があります。",
         secret="信玄は、父の信虎のあとをついだ武田家の生まれです。それでも、名字のもとになった場所は、辞典によって説明がちがいます。", chg=False, w=["武田氏", "武田信玄"]),
    dict(k="上杉", y="うえすぎ", b="上杉謙信", by="うえすぎ けんしん", yrs="1530〜1578年", ref=1530, rk="born", base="越後（今の新潟県）の生まれ",
         kind="tou", kl="藤原氏（謙信は平氏の長尾氏の生まれ）",
         root="上杉氏は、藤原氏（勧修寺流）の家です。ただし謙信は、平氏の長尾氏の生まれです。",
         place="丹波国 何鹿郡の上杉荘。ここを領地にして、上杉を名のりました。",
         secret="謙信は長尾氏の生まれで、1561年に上杉憲政から「上杉」の名字をゆずられました。あとつぎの景勝も養子です。名字は、血がつながっていなくても、受けつがれました。", chg=True, w=["上杉氏", "上杉謙信"]),
    dict(k="伊達", y="だて", b="伊達政宗", by="だて まさむね", yrs="1567〜1636年", ref=1567, rk="born", base="出羽国の米沢城（今の山形県米沢市）の生まれ",
         kind="tou", kl="藤原氏と伝える",
         root="藤原氏です。藤原山蔭（やまかげ）の子孫と伝えられています。",
         place="陸奥国の伊達郡（今の福島県）。先祖がこの土地をもらってから、伊達を名のりました。その前は、伊佐や中村を名のっていました。",
         secret="政宗は、1591年に「羽柴」、1608年に「松平」の名字ももらっています。えらい人から名字をもらうことが、ありました。", chg=True, w=["伊達氏", "伊達政宗"]),
    dict(k="毛利", y="もうり", b="毛利元就", by="もうり もとなり", yrs="1497〜1571年", ref=1497, rk="born", base="安芸（今の広島県）の生まれ",
         kind="hoka", kl="大江氏",
         root="大江氏です。鎌倉幕府につかえた大江広元の子、季光にはじまります。源氏・平氏・藤原氏・橘氏の、どれでもありません。",
         place="相模国の毛利荘（今の神奈川県厚木市）。季光がここを名字の地にしました。",
         secret="元就は、子の元春を吉川家、隆景を小早川家の養子にしました。親子なのに名字がちがいます。また、近江（今の滋賀県）から出た別の毛利氏は、元就の毛利氏と血のつながりがない、と事典に書かれています。", chg=False, w=["毛利氏", "毛利元就"]),
    dict(k="島津", y="しまづ", b="島津義弘", by="しまづ よしひろ", yrs="1535〜1619年", ref=1535, rk="born", base="薩摩（今の鹿児島県）の人",
         kind="hoka", kl="惟宗氏（のちに源氏を名のった）",
         root="もとの氏は惟宗（これむね）です。のちに藤原、さらに源を名のりました。初代の忠久の生まれは「諸説あって不明」と書く事典があります。",
         place="島津という荘園（しょうえん）の名を、名字にしました。",
         secret="初代を源頼朝の子とする言い伝えが、広く行われてきました。でも辞典は、もとの氏を惟宗としています。言い伝えと、記録からわかることが、ちがう例です。", chg=True, w=["島津氏", "島津義弘"]),
    dict(k="真田", y="さなだ", b="真田信繁（幸村）", by="さなだ のぶしげ（ゆきむら）", yrs="1567〜1615年", ref=1567, rk="born", base="信濃（今の長野県）の真田昌幸の子",
         kind="gen", kl="源氏といわれる",
         root="清和源氏の海野（うんの）氏の流れ、といわれています。",
         place="信濃国 小県郡の真田（今の長野県上田市）。",
         secret="本当の名は信繁です。「幸村」という名は、たしかな史料には出てこない、と辞典に書かれています。1594年には「豊臣信繁」の名で、位をもらっています。", chg=True, w=["真田氏", "真田幸村"]),
    dict(k="北条", y="ほうじょう", b="北条氏康", by="ほうじょう うじやす", yrs="1515〜1571年", ref=1515, rk="born", base="相模（今の神奈川県）の小田原城が本拠",
         kind="kae", kl="名字を変えた家（もとは伊勢）",
         root="初代は伊勢宗瑞（北条早雲）です。生まれは「明らかではない」と書く辞典があります。2代目の氏綱が、1524年ごろに、伊勢から北条に名字を変えました。氏康は、その子です。",
         place="地名からではなく、鎌倉幕府の北条氏の名からとった、とされています。",
         secret="鎌倉時代の北条氏とのつながりは「まだ明らかでない」と事典に書かれています。区別するために、「後北条氏（ごほうじょうし）」とよばれます。同じ名字でも、別の家です。", chg=True, w=["後北条氏", "北条氏康"]),
    dict(k="今川", y="いまがわ", b="今川義元", by="いまがわ よしもと", yrs="1519〜1560年", ref=1519, rk="born", base="駿河・遠江（今の静岡県）などをおさめた",
         kind="gen", kl="源氏（足利氏の一族）",
         root="清和源氏です。足利氏から分かれた家です。",
         place="三河国 幡豆郡の今川荘（今の愛知県西尾市）。ここを領地にして、今川を名のりました。",
         secret="義元は、お坊さんになっていましたが、家をつぐためにもどって「義元」と名のりました。名字は、生まれた家のままです。", chg=False, w=["今川氏", "今川義元"]),
    dict(k="明智", y="あけち", b="明智光秀", by="あけち みつひで", yrs="？〜1582年（1528年ごろ生まれとする辞典もあります）", ref=1582, rk="died", base="美濃（今の岐阜県）の人とされる",
         kind="fumei", kl="はっきりしない（土岐氏の一族と伝える）",
         root="美濃の土岐（とき）氏の一族と伝えられますが、「明らかでない」と書く辞典があります。",
         place="今回見た辞典では、たしかめられませんでした。",
         secret="光秀は、「惟任（これとう）」という名字をもらい、惟任日向守（これとうひゅうがのかみ）と名のりました。", chg=True, w=["明智光秀", "明智光秀"]),
    dict(k="長宗我部", y="ちょうそかべ", b="長宗我部元親", by="ちょうそかべ もとちか", yrs="1539〜1599年（1538年生まれとする辞典もあります）", ref=1539, rk="born", base="土佐（今の高知県）の生まれ",
         kind="hoka", kl="秦氏の子孫という説など",
         root="秦（はた）氏の子孫とも、蘇我（そが）氏につかえた人びとの子孫ともいいます。「もとより不明」と書く事典もあります。",
         place="土佐国 長岡郡の宗部（そがべ）郷（今の高知県南国市）。",
         secret="元親も、秀吉から「羽柴」の名をもらっています。", chg=True, w=["長宗我部氏", "長宗我部元親"]),
    dict(k="前田", y="まえだ", b="前田利家", by="まえだ としいえ", yrs="1538〜1599年（1537年生まれとする事典もあります）", ref=1538, rk="born", base="尾張（今の愛知県）の荒子の生まれ",
         kind="fumei", kl="はっきりしない（菅原氏を名のった）",
         root="菅原氏を名のりましたが、「詳細は不明」と辞典に書かれています。",
         place="美濃国（今の岐阜県）の前田に住んだことによる、といいます（事典の書き方は「らしい」です）。",
         secret="江戸時代の前田家は、徳川家からもらった「松平」の名を、代々名のりました。", chg=True, w=["前田氏", "前田利家"]),
    dict(k="黒田", y="くろだ", b="黒田孝高（官兵衛）", by="くろだ よしたか（かんべえ）", yrs="1546〜1604年", ref=1546, rk="born", base="播磨（今の兵庫県）の姫路の生まれ",
         kind="gen", kl="源氏（宇多源氏）とされる",
         root="宇多源氏の佐々木氏の一族、とされています（ちがう説をのせる事典もあります）。",
         place="近江国 伊香郡の黒田村（今の滋賀県長浜市）。",
         secret="父の代に、主君から「小寺」の名字をもらいました。孝高も、はじめは小寺を名のり、のちに黒田にもどしました。", chg=True, w=["黒田氏", "黒田孝高"]),
    dict(k="斎藤", y="さいとう", b="斎藤道三", by="さいとう どうさん", yrs="？〜1556年（1494年・1504年生まれなどの説があります）", ref=1556, rk="died", base="美濃（今の岐阜県）をおさめた",
         kind="kae", kl="名字をついだ人",
         root="道三は、斎藤家の生まれではありません。父と2代で身をおこし、長井、そして斎藤の家の名をつぎました（1537〜1538年ごろ。辞典によって年がちがいます）。",
         place="今回見た辞典では、たしかめられませんでした。",
         secret="「斎藤」を名のっていても、もとの斎藤家の生まれではありませんでした。家の名は、つぐことができました。", chg=True, w=["斎藤道三", "斎藤道三"]),
    dict(k="石田", y="いしだ", b="石田三成", by="いしだ みつなり", yrs="1560〜1600年", ref=1560, rk="born", base="近江国 坂田郡の石田村（今の滋賀県長浜市）の生まれ",
         kind="fumei", kl="辞典に書かれていない",
         root="どの氏の流れかは、今回見た辞典には書かれていませんでした。",
         place="生まれた村の名が「石田村」です（これが名字のもとだとは、辞典には書かれていません）。",
         secret="有名な武将でも、ルーツがくわしく書かれていない家があります。わからないことは、わからないままにしておきます。", chg=False, w=["石田三成", "石田三成"]),
    dict(k="直江", y="なおえ", b="直江兼続", by="なおえ かねつぐ", yrs="1560〜1619年（1620年になくなったとする辞典もあります）", ref=1560, rk="born", base="越後（今の新潟県）の人",
         kind="kae", kl="名字をついだ人（もとは樋口）",
         root="樋口（ひぐち）氏の生まれです。1582〜1583年ごろ（辞典によってちがいます）、上杉家の重臣の直江家をつぎました。",
         place="今回見た辞典では、たしかめられませんでした。",
         secret="「直江」は、生まれた家の名字ではありません。あとつぎになって、名のるようになりました。", chg=True, w=["直江兼続", "直江兼続"]),
]
# 入れた字 → 一覧の名字（字のちがい・武将が名のったことのある別の名字）
ALIAS = {"長曽我部": "長宗我部", "長曾我部": "長宗我部", "長宗我部": "長宗我部", "斉藤": "斎藤", "齋藤": "斎藤", "齊藤": "斎藤", "眞田": "真田", "嶋津": "島津", "德川": "徳川", "黑田": "黒田",
         "北條": "北条", "羽柴": "豊臣", "木下": "豊臣", "松平": "徳川", "長尾": "上杉", "樋口": "直江", "小寺": "黒田"}
ALIAS_WHY = {"羽柴": "秀吉が、豊臣の前に名のっていた名字です。", "木下": "秀吉が、はじめに名のっていた名字です。", "松平": "家康の、もとの名字です。",
             "長尾": "謙信が生まれた家の名字です。", "樋口": "兼続が生まれた家の名字です。", "小寺": "孝高が、はじめに名のっていた名字です。"}
BY = {e["k"]: e for e in LIST}


def kb(word): return "https://kotobank.jp/word/" + quote(word)


def pop_at(y):
    """人口のめやす（人）。表の年のあいだは、一定の割合でふえた（へった）として計算する＝設定。"""
    if y < POP[0][0]: return None
    if y >= POP[-1][0]: return POP[-1][1] * 1000
    for (y0, p0), (y1, p1) in zip(POP, POP[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            return math.exp(math.log(p0) + (math.log(p1) - math.log(p0)) * t) * 1000


def gens(year, ref, gen): return max(1, int(math.floor((year - ref) / gen + 0.5)))


def cross(year, gen):
    n = 1
    while True:
        p = pop_at(year - n * gen)
        if p is None: return None
        if 2 ** n > p: return n
        n += 1


def man(v):
    """約◯万人・約◯億◯万人"""
    m = int(round(v / 1e4))
    if m >= 10000: return f"約{m // 10000}億{m % 10000:,}万人" if m % 10000 else f"約{m // 10000}億人"
    return f"約{m:,}万人"


def per_txt(pop, anc):
    r = pop / anc
    return f"{r:,.0f}" if r >= 10 else f"{r:.1f}"


def era_of(y): return next(l for f, l in ERAS if y >= f)


N_CHG = sum(1 for e in LIST if e["chg"])
N_ALL = len(LIST)
KCOUNT = {k: sum(1 for e in LIST if e["kind"] == k) for k in KIND}
EX = BY["織田"]                                   # 本文の計算例
EX_N = gens(K["YEAR"], EX["ref"], K["GEN"])
EX_POP = pop_at(EX["ref"])
EX_CROSS = cross(K["YEAR"], K["GEN"])


def list_table():
    rows = "".join(f'<tr><td><b>{e["k"]}</b>（{e["y"]}）</td><td>{e["b"]}<br><small>{e["yrs"]}</small></td><td>{e["kl"]}</td><td>{e["place"]}</td></tr>' for e in LIST)
    return ('<div class="tbl-scroll"><table><thead><tr><th>名字</th><th>戦国武将</th><th>家のルーツ</th><th>名字のもと</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def share_pct(n):
    """名字の線のわりあい（%）。1%より小さいときは、0でない数字が2けた出るまで書く。"""
    pc = 100 / 2 ** n
    if pc >= 1: return f"{float(f'{pc:.4g}'):g}%"
    return f"{pc:.{1 - math.floor(math.log10(pc))}f}%"


def share_table():
    rows = ""
    for n in (1, 2, 3, 5, 10, EX_N, 20):
        a = 2 ** n
        rows += f"<tr><td>{n}代前</td><td>{a:,}人</td><td>1人</td><td>{a:,}分の1（{share_pct(n)}）</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>何代前</th><th>計算上のご先祖</th><th>名字の線の上の人</th><th>名字の線のわりあい</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def gen_table():
    rows = ""
    for g in (20, 25, K["GEN"], 35):
        n = gens(K["YEAR"], EX["ref"], g); a = 2 ** n; p = EX_POP
        res = "人口より多い → ご先祖が重なっている" if a > p else f"人口の約{per_txt(p, a)}人に1人ぶん"
        rows += f"<tr><td>{g:g}年</td><td>{n}代前</td><td>{a:,}人</td><td>{man(p)}</td><td>{res}</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>1世代の年数（設定）</th><th>何代前</th><th>計算上のご先祖</th><th>そのころの人口（めやす）</th><th>くらべると</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def pop_table():
    rows = "".join(f"<tr><td>{y}年</td><td>{man(p * 1000)}</td><td>{p * 1000:,.0f}人</td></tr>" for y, p in POP)
    return f'<div class="tbl-scroll"><table><thead><tr><th>年</th><th>日本の人口</th><th>表の値</th></tr></thead><tbody>{rows}</tbody></table></div>'


def const_table():
    rows = [
        ("武将の生まれた年・なくなった年、家のルーツ、名字のもと", f"{N_ALL}の名字ぶん", "コトバンクにのっている辞典・事典"),
        ("日本の人口", f"{POP[0][0]}年〜{POP[-1][0]}年の{len(POP)}この年", "国立社会保障・人口問題研究所の表"),
        ("1600年の人口", f"{POP[3][1] * 1000:,.0f}人", "同上（鬼頭宏さんの推計）"),
        ("表にない年の人口", "前後の年のあいだを、一定の割合でふえた（へった）として計算", "設定（めやす）"),
        ("はじめの「1世代の年数」", f"{K['GEN']}年（1950年の母の平均出生年齢 {GEN_SRC}歳から）", "国立社会保障・人口問題研究所の表／昔も同じとするのは設定"),
        ("何代前か", "（生まれた年 − 武将の年）÷ 1世代の年数 を四捨五入", "設定（めやす）"),
        ("計算上のご先祖の数", "2を「何代前」の回数だけかけた数", "計算（全員がちがう人だとした場合）"),
        ("名字の線", "父から父へたどる1本の線", "設定（めやす）"),
        ("はじめの「生まれた年」", f"{K['YEAR']}年", "設定"),
        ("家系図のおうぎで1人ずつかく代", f"{K['DM']}代前まで（それより外はまとめてかく）", "設定（絵のつごう）"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字・決まり</th><th>出どころ</th></tr></thead><tbody>{body}</tbody></table></div>'


def tree_svg():
    # 3代前までの家系図：父から父への線だけ金色
    def node(x, y, t, gold=False):
        f, s, c = ("#ffd24a", "#a8691c", "#5b3a12") if gold else ("#e8edf3", "#8b98a8", "#3b4654")
        return f'<rect x="{x - 19}" y="{y - 12}" width="38" height="24" rx="6" fill="{f}" stroke="{s}" stroke-width="1.6"/><text x="{x}" y="{y + 4}" font-size="11" text-anchor="middle" fill="{c}" font-weight="700">{t}</text>'
    p = ""
    ys = [150, 108, 66, 24]
    xs = {0: [180], 1: [90, 270], 2: [45, 135, 225, 315], 3: [22.5 + 45 * i for i in range(8)]}
    for n in (0, 1, 2):
        for i, x in enumerate(xs[n]):
            for j in (0, 1):
                gold = (i == 0 and j == 0)
                p += f'<path d="M{x} {ys[n] - 12} L{xs[n + 1][2 * i + j]} {ys[n + 1] + 12}" stroke="{"#d99a1a" if gold else "#b6c0cc"}" stroke-width="{3 if gold else 1.4}" fill="none"/>'
    lab = {0: ["あなた"], 1: ["父", "母"], 2: ["祖父", "祖母", "祖父", "祖母"], 3: ["曽祖父", "曽祖母"] * 4}
    for n in (0, 1, 2, 3):
        for i, x in enumerate(xs[n]):
            p += node(x, ys[n], lab[n][i] if n < 3 else ("父" if i % 2 == 0 else "母"), gold=(i == 0))
    return ('<figure style="margin:14px 0"><svg viewBox="0 0 360 172" role="img" aria-label="3代前までの家系図。ご先祖は2人、4人、8人とふえるが、父から父へたどる名字の線は左はしの1本だけ" '
            'style="width:100%;max-width:560px;height:auto;display:block;margin:0 auto;background:#f7f9fc;border-radius:12px">'
            f'{p}</svg><figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">図：3代前のご先祖は8人。そのうち、父から父へたどる「名字の線」（金色）の上にいるのは1人だけです（いちばん上の段は、それぞれの父・母）。</figcaption></figure>')


FAQ = [
    ("同じ名字の戦国武将は、自分のご先祖ですか？",
     "名字だけでは、わかりません。「そうだ」とも「ちがう」とも言えません。昔は、名字を変えたり、主君からもらったり、養子になって家の名をついだりすることがありました。"
     "また、明治時代に、すべての人が名字を名のることになり、そのとき新しく名字を決めた例も記録に残っています。同じ名字でも、ちがう場所で別々に生まれた家もあります。"),
    ("「源平藤橘（げんぺいとうきつ）」とは何ですか？",
     "源氏・平氏・藤原氏・橘氏の、4つの氏をまとめたよび方です。辞典には、奈良時代から名家としてさかえた4つの氏、と説明されています。"
     "のちの時代の系図の多くが、先祖をこの4つの氏のどれかにむすびつけるようになった、とも書かれています。"),
    ("名字と「氏（うじ）」は、どうちがうのですか？",
     "氏は、源・平・藤原のような、古くからの一族の名です。名字は、同じ氏から分かれた家が、住んでいる土地の名などからつけた、家の名です。"
     "たとえば源氏から出た家に、新田や足利があります。武田信玄は、氏は源、名字は武田です。"),
    ("ふつうの人が名字を名のるようになったのは、いつですか？",
     "国立公文書館の説明によると、江戸時代には、武士のほかは、名字を公（おおやけ）に名のることができませんでした（名字を持っている人はいました）。"
     "明治3年（1870年）9月19日に、名字を公に名のることがゆるされ、明治8年（1875年）2月13日には、かならず名字を名のることが決まりました。"),
    (f"{EX_N}代前のご先祖は、本当に{2 ** EX_N:,}人もいたのですか？",
     f"「2を{EX_N}回かけた数」は、全員がちがう人だったら、という計算上の数です。本当は、同じ人が家系図に何回も出てくること（先祖の重なり）があるので、もっと少なくなります。"
     "どのくらい重なっているかは、人によってちがい、計算では出せません。"),
    ("一覧にない名字は、どうなりますか？",
     f"このページにのせているのは、辞典で確かめられた{N_ALL}の名字だけです。一覧にない名字を入れたときは、武将の説明は出ませんが、家系図のアニメと計算は、そのまま使えます。"
     "一覧にないからといって、歴史のない名字ということではありません。"),
    ("本当の家系を調べるには、どうすればよいですか？",
     "家族や親せきに話を聞く、家に伝わる記録やお墓を調べる、戸籍（こせき）をさかのぼる、といった方法があります。"
     "名字や、このページの計算から、本当のご先祖の名前を知ることはできません。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "武将の生まれた年や家のルーツは、辞典・事典に書かれている内容です（辞典によってちがうときは、そのことも書いています）。人口は、研究者の推計と国の統計です。"
     "いっぽう、「1世代の年数」「表にない年の人口」「名字は父から子へ」という線は、このページの設定（めやす）です。"),
]
REL = [("gosenzo-tadoru", "🌳", "ご先祖様をたどるシミュレーター"), ("senzo-ninzu", "👪", "先祖の人数 計算（◯代前は何人？）"),
       ("sengoku-busho", "🏯", "戦国武将タイプ診断"), ("ketsuen", "🧬", "血のつながり 計算"),
       ("rekishi-ichimon-ittou", "📜", "歴史 一問一答"), ("wareki-henkan", "📅", "和暦・西暦 変換")]

QUIZ = [
    ("問1　「源平藤橘」の4つの氏は、源氏・平氏・藤原氏と、あと1つは？",
     "<b>橘（たちばな）氏</b>。4つをまとめて「四姓（しせい）」ともいいます。"),
    ("問2　上杉謙信が生まれた家の名字は？",
     "<b>長尾（ながお）</b>。1561年に、上杉憲政から「上杉」の名字をゆずられました。"),
    ("問3　「豊臣」は、名字？ それとも朝廷からもらった姓？",
     "<b>朝廷からもらった姓</b>。1586年のことです。名字は、木下から羽柴に変えていました。"),
    (f"問4　{EX_N}代前のご先祖は計算上{2 ** EX_N:,}人。そのうち、父から父へたどる「名字の線」の上にいるのは何人？",
     "<b>1人</b>。のこりの人たちは、ちがう名字だったかもしれません。"),
    ("問5　すべての人が、かならず名字を名のることになったのは、何時代？",
     "<b>明治時代</b>。明治8年（1875年）2月13日に決まりました。"),
]

ARTICLE = f"""
<h2>結論：同じ名字でも、血がつながっているとはかぎらない</h2>
<p>同じ名字の戦国武将がいると、「ご先祖かも」と思いますね。でも、<b>名字だけでは、つながっているとも、いないとも言えません</b>。理由は3つあります。</p>
<ol>
<li><b>名字は、変えたり・もらったり・ついだりできた</b>：このページの{N_ALL}の名字のうち{N_CHG}で、武将やその家が、名字や姓を変えたり、もらったり、ついだりしています。</li>
<li><b>名字を公に名のるようになったのは、明治から</b>：江戸時代、武士のほかは、名字を公に名のることができませんでした。明治になって、新しく名字を決めた例もあります。</li>
<li><b>名字が伝わる線は、たくさんのご先祖のうちの1本だけ</b>：{EX_N}代前のご先祖は計算上{2 ** EX_N:,}人。名字の線の上にいるのは、そのうち1人です。</li>
</ol>
<p>このページでは、「あなたの先祖は◯◯です」とは言いません。かわりに、わかっていることと、計算でたしかめられることを、正直にならべました。</p>

<h2>このシミュレーターのしくみ・あそび方</h2>
<ol>
<li><b>名字を入れる</b>：名字を入れて「しらべる」をおすか、一覧からえらびます。同じ名字の戦国武将、家のルーツ、名字のもとになった地名、「名字のひみつ」が出ます。</li>
<li><b>家系図のおうぎを見る</b>：「さかのぼる」をおすと、あなたを中心に、ご先祖が1代ごとに2倍にふえていきます。金色の線が、父から父へたどる「名字の線」です。輪をタップすると、その代のようすが出ます。</li>
<li><b>計算でたしかめる</b>：生まれた年と「1世代の年数」を変えると、武将の時代が何代前か、ご先祖が計算上何人か、そのころの日本の人口とくらべてどうかが変わります。</li>
</ol>

<h2>名字と「氏（うじ）」はちがう：源平藤橘とは</h2>
<p>昔の日本には、<b>氏（うじ）</b>という、一族の名がありました。とくに有名なのが、源氏（げんじ）・平氏（へいし）・藤原氏（ふじわらし）・橘氏（たちばなし）で、まとめて<b>源平藤橘（げんぺいとうきつ）</b>といいます。辞典には、奈良時代から名家としてさかえた4つの氏、と説明されています。</p>
<p>いっぽう<b>名字</b>は、同じ氏から分かれた家が、住んでいる土地の名などからつけた、家の名です。辞典には、源氏から出た新田・足利、平氏から出た千葉・梶原、という例がのっています。武田信玄なら、氏は源、名字は武田です。</p>
<p>気をつけたいのは、辞典に「のちの時代の系図の多くが、先祖をこの4つの氏のどれかにむすびつけるようになった」と書かれていることです。つまり、「うちは源氏の子孫」という名のりは、いつも本当とはかぎりません。織田信長は平氏を名のりましたが、辞典には「根拠はない」と書かれています。</p>

<h2>{N_ALL}の名字と戦国武将（辞典で確かめた内容）</h2>
<p>このページにのせた名字と武将です。分けてみると、源氏（といわれる家もふくむ）が{KCOUNT['gen']}、藤原氏が{KCOUNT['tou']}、そのほかの氏が{KCOUNT['hoka']}、名字を変えた・ついだ家が{KCOUNT['kae']}、はっきりしない家が{KCOUNT['fumei']}でした。有名な武将でも、ルーツがはっきりしない家が多いことがわかります。</p>
{list_table()}
<p>名字のもとは、<b>土地の名</b>が多くなっています。武士は、自分がおさめる土地の名を名字にすることが多かったからです。</p>

<h2>理由①　名字は、変えたり・もらったり・ついだりできた</h2>
<p>辞典を読むと、戦国武将の名字は、思ったより自由に変わっています。</p>
<ul>
<li><b>生まれた家とちがう名字をついだ</b>：上杉謙信は長尾氏の生まれで、1561年に上杉の名字をゆずられました。直江兼続は樋口氏の生まれです。斎藤道三も、斎藤家の生まれではありません。</li>
<li><b>自分で名字を変えた</b>：徳川家康は、1566年に松平から徳川に変えました。北条氏は、2代目の氏綱が伊勢から北条に変えました。</li>
<li><b>えらい人からもらった</b>：豊臣秀吉は、ほかの大名にも「羽柴」の名字や「豊臣」の姓をあたえました。伊達政宗も長宗我部元親も、「羽柴」をもらっています。</li>
<li><b>血がつながっていても、名字がちがう</b>：毛利元就の子の元春は吉川家、隆景は小早川家の養子になりました。</li>
<li><b>同じ名字でも、別の家</b>：戦国時代の北条氏と、鎌倉時代の北条氏のつながりは、明らかではありません。近江から出た別の毛利氏は、元就の毛利氏と血のつながりがない、と事典に書かれています。</li>
</ul>
<p>名字は「家の名」です。家は、養子がついでも続きます。だから、<b>名字が同じことと、血がつながっていることは、別のこと</b>なのです。</p>

<h2>理由②　名字を公に名のるようになったのは、明治から</h2>
<p>国立公文書館の説明によると、江戸時代には、武士のほかは、名字を公に名のることができませんでした（武士でなくても、名字を持っている人はいました）。</p>
<p>明治3年（1870年）9月19日、明治政府は、ふつうの人が名字を公に名のることをゆるしました。そして明治8年（1875年）2月13日には、すべての人がかならず名字を名のるように決めました。先祖からの名字がわからない人は、新しく名字をつけることになりました。お寺にたのんで名字をつけてもらった例や、役場がみんなで全部の家の名字をつくった例も、記録に残っているそうです。</p>
<p>つまり、今の名字の中には、明治になってから決めたものもあります。武将と同じ名字でも、その武将の家とは関係なく、同じ地名などからついた名字かもしれません。</p>

<h2>理由③　名字の線は、たくさんのご先祖のうちの1本だけ</h2>
<p>だれにでも、お父さんとお母さんがいます。だから、1代さかのぼるたびに、ご先祖の数は2倍になります。いっぽう名字は、多くの場合、父から子へ伝わってきました（養子や、むこ入りなど、そうでないこともあります）。このページでは、父から父へたどる線を「名字の線」とよぶことにします（設定）。</p>
{tree_svg()}
{share_table()}
<p>{EX_N}代前では、ご先祖{2 ** EX_N:,}人のうち、名字の線の上にいるのは1人だけです。のこりの{2 ** EX_N - 1:,}人は、ちがう名字だったかもしれません。その中に、有名な武将の家の人がいたかもしれませんし、いなかったかもしれません。<b>名字が同じでなくても、つながっていることはありえます。名字が同じでも、つながっていないことがあります。</b></p>

<h2>実験：戦国時代の人口とくらべる</h2>
<p>{EX['b']}が生まれたのは{EX['ref']}年です。{K['YEAR']}年生まれの人から見ると、1世代を{K['GEN']}年とすれば、約{EX_N}代前のころです。{EX_N}代前のご先祖は、計算上<b>{2 ** EX_N:,}人</b>。そのころの日本の人口は、研究者の推計をもとにしためやすで<b>{man(EX_POP)}</b>です。計算上のご先祖は、人口の約{per_txt(EX_POP, 2 ** EX_N)}人に1人ぶんにあたります。</p>
<p>ところが、「1世代の年数」を変えると、答えが大きく変わります。</p>
{gen_table()}
<p>1世代を20年にすると、ご先祖の数が、そのころの日本の人口より多くなってしまいます。日本にいた人より、自分のご先祖のほうが多いのは、おかしいですね。これは、<b>同じ人が家系図に何回も出てくる</b>（先祖が重なっている）からです。たとえば、お父さんとお母さんが遠い親せきなら、同じご先祖が2回出てきます。</p>
<p>1世代を{K['GEN']}年とした場合は、{EX_CROSS}代前（{round(K['YEAR'] - EX_CROSS * K['GEN'])}年ごろ・{era_of(round(K['YEAR'] - EX_CROSS * K['GEN']))}）で、ご先祖の数が人口のめやすを追いこします。それより昔は、同じ人が何回も出てこないと、計算が合いません。ただし、<b>だれとだれがつながっているかは、計算ではわかりません</b>。くわしくは「<a href="../gosenzo-tadoru/">ご先祖様をたどるシミュレーター</a>」でも、たしかめられます。</p>

<h2>昔の日本の人口（使った数字）</h2>
<p>1846年までは、研究者の鬼頭宏さんの推計です。1872年からは、国の統計です。表にない年は、前後の年のあいだを、一定の割合でふえた（へった）として計算しました（設定）。</p>
{pop_table()}

<h2>使った数字と決まり</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="mb-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>のせている名字は、辞典で確かめられた{N_ALL}だけです。同じ名字の武将は、ほかにもいます。</li>
<li>同じ名字でも、ちがう土地で別々に生まれた家があります。このページでは、有名な1つの家だけを説明しています。</li>
<li>「名字の線」は、父から父へたどる線としています。本当は、養子・むこ入り・名字を変えるなどで、名字はもっといろいろに伝わりました。</li>
<li>「1世代の年数」は、昔も今も同じとして計算しています。はじめの値{K['GEN']}年は、1950年の母の平均出生年齢（{GEN_SRC}歳）からとりました。父の年齢や、昔の値は入っていません。</li>
<li>ご先祖の数は「全員がちがう人」として計算しています。本当は重なりがあるので、もっと少なくなります。</li>
<li>表にない年の人口は、前後の年から計算しためやすです。昔の人口は、もともと推計の数字です。</li>
<li>家系図のおうぎは、{K['DM']}代前より外は細かすぎるので、まとめてかいています。色は、家ごとのちがいを表すかざりです。</li>
<li>生まれた年がはっきりしない武将（明智光秀・斎藤道三）は、なくなった年で計算しています。</li>
</ul>

<h2>まとめ：名字はヒント。でも、答えではない</h2>
<p>名字は、土地の名や、家の歴史を教えてくれる、おもしろいヒントです。でも、名字が同じだからといって、血がつながっているとはかぎりません。名字は変えたり、もらったり、ついだりできましたし、名字の線は、たくさんのご先祖のうちの1本だけだからです。反対に、名字がちがっても、どこかでつながっているかもしれません。本当のご先祖を知りたいときは、家族に話を聞いたり、家に伝わる記録を調べたりしてみましょう。</p>
"""


def a(url, text=None): return f'<a href="{url}" target="_blank" rel="noopener">{text or url}</a>'


def kb_refs():
    out = []
    for e in LIST:
        ws = list(dict.fromkeys(e["w"]))
        out.append("・".join(a(kb(w), f"「{w}」") for w in ws))
    return "、".join(out)


REFS = [
    "コトバンク（辞典・事典をまとめて引けるサイト）の各ページ。『日本大百科全書（ニッポニカ）』『改訂新版 世界大百科事典』『山川 日本史小辞典 改訂新版』『ブリタニカ国際大百科事典 小項目事典』"
    "『百科事典マイペディア』『旺文社日本史事典 三訂版』『デジタル大辞泉』『精選版 日本国語大辞典』『デジタル版 日本人名大辞典+Plus』などの説明を読みくらべました。見たページ： " + kb_refs() +
    " （武将の生まれた年・なくなった年、家のルーツ、名字のもとになった地名、名字を変えた・もらった・ついだ話。辞典によって書き方がちがうときは、そのことを書きました）",
    "コトバンク " + a(kb("源平藤橘"), "「源平藤橘」") + "・" + a(kb("名字"), "「名字」") +
    " （『デジタル大辞泉』：源平藤橘は、奈良時代から名家としてさかえた源氏・平氏・藤原氏・橘氏の4つの氏。名字は、同じ氏から分かれた家が、住む地名などにちなんでつけた名。"
    "『山川 日本史小辞典 改訂新版』：のちの時代の系図の多くが、先祖をこの4つの氏のどれかにむすびつける風潮が生まれた）",
    "国立公文書館「あの日の公文書　9月19日 苗字の日　苗字を名乗らなかった時代の話」（国立公文書館ニュース Vol.11） " + a("https://www.archives.go.jp/naj_news/11/anohi.html") +
    " （江戸時代には、武士のほかは、公に苗字を名のることができなかった。明治3年（1870年）9月19日に、平民が苗字を公に名のることをゆるした。"
    "明治8年（1875年）2月13日に、苗字を名のることを義務にした。お寺にたのんで苗字をつけてもらった例や、役場がみんなで全世帯の苗字をつくった例が記録されている）",
    "国立社会保障・人口問題研究所『人口統計資料集 2025』表1-6「近代以前の日本人口」 " + a("https://www.ipss.go.jp/syoushika/tohkei/Popular/P_Detail2025.asp?fname=T01-06.htm") +
    f" （鬼頭宏『人口から読む日本の歴史』講談社、2000年による。1150年 6,836,900人、1600年 {POP[3][1] * 1000:,.0f}人、1721年 31,278,500人など。このページの{POP[0][0]}〜1846年の人口は、この表の値です。本そのものは開いていません）",
    "国立社会保障・人口問題研究所『人口統計資料集 2025』表1-1「総人口および人口増加：1872〜2023年」 " + a("https://www.ipss.go.jp/syoushika/tohkei/Popular/P_Detail2025.asp?fname=T01-01.htm") +
    " （1872年 34,806,000人、1900年 43,847,000人、1920年 55,963,000人、1950年 83,200,000人、2000年 126,926,000人、2020年 126,146,000人。このページでは、この6つの年の値を使いました）",
    "国立社会保障・人口問題研究所『人口統計資料集 2025』表4-16「出生順位別合計特殊出生率および平均出生年齢：1950〜2023年」 " + a("https://www.ipss.go.jp/syoushika/tohkei/Popular/P_Detail2025.asp?fname=T04-16.htm") +
    f" （1950年の平均出生年齢（総数）{GEN_SRC}歳。はじめの「1世代の年数」{K['GEN']}年のもとにしました）",
    f"表にない年の人口の計算、何代前かの計算（四捨五入）、「名字の線」を父から父へたどる線とすること、はじめの生まれた年（{K['YEAR']}年）、家系図のおうぎのかき方（{K['DM']}代前より外はまとめてかく・色）は、"
    "このページで決めた設定（めやす）です。昔の国の名と今の県の名、時代の区切りの年は、小学校・中学校の教科書や地図帳で広く使われているものです。数字と説明は、すべて2026年12月17日に確認しました。",
]

STAGE = r"""
<style>
.panel h2.mb-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.mb-h:first-child{margin-top:0}
.mb-req{margin:14px 0 0;border:1.5px solid #e6c98a;background:#fff8e6;border-radius:12px;padding:10px 14px 12px}
.mb-req b{display:block;font-size:12.5px;letter-spacing:.06em;color:#8a5a1c}
.mb-req q{display:block;font-size:15px;font-weight:700;color:#3b2a12;margin-top:6px;quotes:"「" "」";overflow-wrap:anywhere}
.mb-note{font-size:13.5px;color:var(--ink);background:#f3f0fa;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.75;overflow-wrap:anywhere}
.mb-in{display:flex;gap:8px;flex-wrap:wrap;align-items:stretch}
.mb-in input[type=text]{flex:1 1 180px;min-width:0;font:inherit;font-size:18px;font-weight:700;padding:11px 14px;border:1.5px solid var(--line);border-radius:10px;background:#fff;color:var(--ink)}
.mb-in .btn{width:auto;flex:0 0 auto;padding:11px 22px;min-height:48px}
.mb-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.mb-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:7px 12px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:38px}
.mb-chips button.on{background:#fff4d6;border-color:#c8922a;color:#5b3a12}
.mb-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.mb-card{margin-top:14px;border:1.5px solid var(--line);border-radius:14px;padding:14px 16px;background:#fffdf7;overflow-wrap:anywhere}
.mb-card .who{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 12px}
.mb-card .who b{font-size:24px;letter-spacing:.04em}
.mb-card .who span{font-size:12.5px;color:var(--ink-2)}
.mb-card .yrs{font-size:13.5px;color:var(--ink-2);margin:2px 0 8px}
.mb-tag{display:inline-block;font-size:12.5px;font-weight:800;color:#fff;border-radius:999px;padding:4px 12px;margin:2px 0 6px}
.mb-card dl{margin:6px 0 0}
.mb-card dt{font-size:12.5px;font-weight:800;color:#8a5a1c;margin-top:10px}
.mb-card dd{margin:2px 0 0;font-size:14.5px;line-height:1.8}
.mb-card .warn{margin-top:12px;background:#fdecec;border-radius:10px;padding:9px 12px;font-size:13.5px;font-weight:700;line-height:1.75;color:#7f1d1d}
.mb-card .src{margin-top:8px;font-size:12px;color:var(--ink-3)}
#mbWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #2b2f55;background:#0b1030;max-width:680px;margin:0 auto}
#mbFan{display:block;width:100%;aspect-ratio:16/11;touch-action:manipulation;cursor:pointer;-webkit-user-select:none;user-select:none}
.mb-hud{display:flex;flex-wrap:wrap;align-items:baseline;gap:0 12px;font-weight:800;color:#fff;background:#0c0e28;padding:8px 12px 7px;line-height:1.45;min-height:58px}
.mb-hud b{font-size:21px;font-variant-numeric:tabular-nums;color:#ffd24a}
.mb-hud small{font-size:12.5px;font-weight:700}
.mb-hud i{flex:1 1 100%;font-style:normal;font-size:12.5px;color:#fde68a;font-variant-numeric:tabular-nums}
.mb-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.mb-ctrl .btn{width:auto;padding:11px 16px;min-height:46px}
.mb-sl{margin-top:10px}
.mb-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.mb-sl label b{font-size:13.5px;color:#8a5a1c;font-variant-numeric:tabular-nums;text-align:right}
.mb-sl input[type=range]{width:100%;height:32px;accent-color:#c8922a}
.mb-leg{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:12.5px;color:var(--ink-2);margin:8px 0 0}
.mb-leg span{display:inline-flex;align-items:center;gap:6px}
.mb-leg i{display:inline-block;width:18px;height:8px;border-radius:4px}
.mb-set{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 14px}
.mb-set label{display:block;font-size:13px;font-weight:800}
.mb-set select,.mb-set input[type=number]{width:100%;font:inherit;font-size:16px;font-weight:700;padding:9px 10px;border:1.5px solid var(--line);border-radius:10px;background:#fff;color:var(--ink);margin-top:4px;min-height:44px}
.mb-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.mb-sum div{background:#fff4d6;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.mb-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.mb-sum b{display:block;font-size:18px;color:#5b3a12;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.mb-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
#mbChart{display:block;width:100%;aspect-ratio:16/9;border-radius:14px;background:#fffdf7;border:1px solid var(--line);margin-top:12px}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:540px}
.article td small{color:var(--ink-2)}
.mb-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.mb-quiz summary{cursor:pointer;font-weight:700}
.mb-quiz p{margin:8px 0 2px}
@media (max-width:760px){.mb-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#mbFan{aspect-ratio:6/5}#mbChart{aspect-ratio:4/3}.mb-set{grid-template-columns:minmax(0,1fr)}.mb-ctrl .btn{padding:11px 13px}.mb-sum b{font-size:16.5px}.mb-hud b{font-size:19px}.mb-card .who b{font-size:21px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="mb-h">① 名字を入れる・えらぶ</h2>
    <div class="mb-in">
      <input type="text" id="mbName" maxlength="8" autocomplete="off" inputmode="text" placeholder="名字（れい：武田）" aria-label="名字を入れる">
      <button class="btn btn-primary" id="mbGo" type="button">🔍 しらべる</button>
    </div>
    <p class="mb-hint">👇 一覧からえらぶこともできます（辞典で確かめられた__NALL__の名字）。入れた名字は、どこにも送りません。</p>
    <div class="mb-chips" id="mbChips" aria-label="名字の一覧"></div>
    <div class="mb-card" id="mbCard" aria-live="polite"></div>

    <h2 class="mb-h">② 家系図のおうぎ：ご先祖は2倍、2倍…名字の線は1本</h2>
    <div id="mbWrap">
      <div class="mb-hud" id="mbHud" aria-live="polite"><b id="mbHudN"></b><small id="mbHudE"></small><i id="mbHudC"></i></div>
      <canvas id="mbFan" tabindex="0" aria-label="あなたを中心に、ご先祖が1代ごとに2倍にふえていく、おうぎ形の家系図。金色の線が、父から父へたどる名字の線"></canvas>
    </div>
    <div class="mb-ctrl">
      <button class="btn btn-primary" id="mbPlay" type="button">▶ さかのぼる</button>
      <button class="btn btn-ghost" id="mbAll" type="button">⏭ さいごまで見る</button>
    </div>
    <div class="mb-sl"><label for="mbG"><span>🌳 何代前まで見る</span><b id="mbGT"></b></label><input type="range" id="mbG" min="0" max="16" step="1" value="0"></div>
    <div class="mb-leg">
      <span><i style="background:#ffd24a"></i>名字の線（父から父へ・設定）</span>
      <span><i style="background:linear-gradient(90deg,#60a5fa,#f472b6,#34d399)"></i>そのほかのご先祖（色は家ごとのちがい）</span>
    </div>
    <p class="mb-note" id="mbRing">輪をタップすると、その代のご先祖の数が出ます。</p>

    <h2 class="mb-h">③ 計算でたしかめる：武将の時代は何代前？ ご先祖は何人？</h2>
    <div class="mb-set">
      <label for="mbCmp">🏯 くらべる武将<select id="mbCmp"></select></label>
      <label for="mbYear">🎂 生まれた年（西暦）<input type="number" id="mbYear" inputmode="numeric" min="1930" max="2026" step="1"></label>
    </div>
    <div class="mb-sl"><label for="mbGen"><span>👪 1世代の年数（親と子の年の差・設定）</span><b id="mbGenT"></b></label><input type="range" id="mbGen" min="20" max="35" step="0.1"></div>
    <div class="mb-sum">
      <div><span>武将の時代は</span><b id="rN"></b><small id="rNS"></small></div>
      <div><span>計算上のご先祖</span><b id="rA"></b><small>全員がちがう人なら</small></div>
      <div><span>そのころの人口</span><b id="rP"></b><small>めやす（推計から）</small></div>
      <div><span>名字の線のわりあい</span><b id="rS"></b><small id="rSS"></small></div>
    </div>
    <p class="mb-note" id="mbNote" aria-live="polite"></p>
    <canvas id="mbChart" aria-label="何代前かごとに、計算上のご先祖の数と、そのころの日本の人口をくらべるグラフ"></canvas>
    <p class="mb-hint">※ 棒は「全員がちがう人だったら」という計算上のご先祖の数、青い線はそのころの日本の人口のめやすです。たて軸は、1目もりで100倍になります。棒が線をこえた所から先は、ご先祖が重なっています。</p>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  'use strict';
  const D = __CONST__, K = D.K, LIST = D.list, BYK = {};
  LIST.forEach(e => { BYK[e.k] = e; });
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
  const TAU = Math.PI * 2, PI = Math.PI;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches); if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

  // ---------- 計算 ----------
  const st = { name: '', key: LIST[0].k, hit: null, via: null, year: K.YEAR, gen: K.GEN, g: 0, tg: 0, playing: false, sel: null, searched: false };
  const POP = D.pop;
  function popAt(y) {
    if (y < POP[0][0]) return null;
    const L = POP[POP.length - 1]; if (y >= L[0]) return L[1] * 1000;
    for (let i = 0; i < POP.length - 1; i++) { const a = POP[i], b = POP[i + 1]; if (y >= a[0] && y <= b[0]) { const t = (y - a[0]) / (b[0] - a[0]); return Math.exp(Math.log(a[1]) + (Math.log(b[1]) - Math.log(a[1])) * t) * 1000; } }
    return null;
  }
  const gens = (year, ref, gen) => Math.max(1, Math.floor((year - ref) / gen + 0.5));
  const anc = n => Math.pow(2, n);
  const eraOf = y => (D.eras.find(e => y >= e[0]) || D.eras[D.eras.length - 1])[1];
  function cross(year, gen) { for (let n = 1; n < 80; n++) { const p = popAt(year - n * gen); if (p === null) return null; if (anc(n) > p) return n; } return null; }
  const cur = () => BYK[st.key];
  const N = () => gens(st.year, cur().ref, st.gen);
  function calc(o) {
    o = o || {}; const e = BYK[o.key || st.key], year = o.year == null ? st.year : +o.year, gen = o.gen == null ? st.gen : +o.gen;
    const n = gens(year, e.ref, gen), a = anc(n), pop = popAt(e.ref), cn = cross(year, gen);
    return { key: e.k, busho: e.b, ref: e.ref, refKind: e.rk, n, anc: a, pop: Math.round(pop), per: pop / a, over: a > pop, share: 1 / a, cross: cn === null ? null : { n: cn, year: Math.round(year - cn * gen) } };
  }
  const fmt = v => Math.round(v).toLocaleString('ja-JP');
  function man(v) { const m = Math.round(v / 1e4); if (m >= 10000) return '約' + Math.floor(m / 10000) + '億' + (m % 10000 ? (m % 10000).toLocaleString('ja-JP') + '万人' : '人'); return '約' + m.toLocaleString('ja-JP') + '万人'; }
  function big(v) { if (v < 1e4) return fmt(v) + '人'; if (v < 1e8) { const m = Math.floor(v / 1e4), r = Math.round(v - m * 1e4); return m.toLocaleString('ja-JP') + '万' + (r ? r.toLocaleString('ja-JP') : '') + '人'; } if (v < 1e12) return '約' + (v / 1e8).toLocaleString('ja-JP', { maximumFractionDigits: 1 }) + '億人'; return '約' + (v / 1e12).toLocaleString('ja-JP', { maximumFractionDigits: 1 }) + '兆人'; }
  const perTxt = r => r >= 10 ? fmt(r) : r.toFixed(1);
  function shareTxt(n) { const p = 100 / anc(n); return (p >= 1 ? String(+p.toPrecision(4)) : p.toFixed(Math.min(20, 1 - Math.floor(Math.log10(p))))) + '%'; }

  // ---------- 名字をさがす ----------
  function norm(s) { return String(s || '').replace(/[\s　]/g, '').replace(/(さん|さま|様|氏|家|くん|ちゃん)$/, '').slice(0, 8); }
  function find(raw) {
    const s = norm(raw); if (!s) return { name: '', e: null, via: null };
    if (BYK[s]) return { name: s, e: BYK[s], via: null };
    if (D.alias[s]) return { name: s, e: BYK[D.alias[s]], via: D.alias[s] === s ? null : s };
    const y = LIST.find(e => e.y === s); if (y) return { name: y.k, e: y, via: null };
    return { name: s, e: null, via: null };
  }
  function search(raw) {
    const r = find(raw); st.name = r.name; st.hit = r.e ? r.e.k : null; st.via = r.via; st.searched = !!r.name;
    if (r.e) st.key = r.e.k;
    $('mbCmp').value = st.key; rebuild(true); renderCard(); refresh(); return r;
  }
  function renderCard() {
    const c = $('mbCard'), e = st.hit ? BYK[st.hit] : null;
    for (const b of $('mbChips').children) b.classList.toggle('on', !!e && b.dataset.k === e.k);
    if (!st.searched) { c.innerHTML = '<p style="margin:0;font-weight:700">名字を入れて「しらべる」をおすか、上の一覧からえらんでください。</p>'; return; }
    if (!e) {
      c.innerHTML = '<div class="who"><b>' + esc(st.name) + '</b><span>さん</span></div>' +
        '<p style="margin:8px 0 0;line-height:1.8">「' + esc(st.name) + '」は、このページの一覧（辞典で確かめられた' + LIST.length + 'の名字）には、のっていません。<b>一覧にないからといって、歴史のない名字ということではありません。</b>名字の多くは、土地の名などからついています。</p>' +
        '<div class="warn">下の ②③ は、そのまま使えます。「くらべる武将」をえらんで、その武将の時代に、あなたのご先祖が計算上何人いたかを、たしかめてみましょう。</div>';
      return;
    }
    const kd = D.kind[e.kind], via = st.via ? '<p style="margin:0 0 8px;font-size:13.5px;font-weight:700;color:#8a5a1c">「' + esc(st.via) + '」は、' + esc(D.aliasWhy[st.via] || 'この名字の、字がちがう書き方です。') + '</p>' : '';
    c.innerHTML = via + '<div style="font-size:12.5px;font-weight:800;color:#8a5a1c">「' + esc(e.k) + '」（' + esc(e.y) + '）と同じ名字の戦国武将</div>' +
      '<div class="who"><b>' + esc(e.b) + '</b><span>' + esc(e.by) + '</span></div>' +
      '<div class="yrs">' + esc(e.yrs) + '・' + esc(e.base) + '</div>' +
      '<span class="mb-tag" style="background:' + kd[1] + '">家のルーツ：' + esc(e.kl) + '</span>' +
      '<dl><dt>🌳 家のルーツ</dt><dd>' + esc(e.root) + '</dd><dt>🗾 名字のもと</dt><dd>' + esc(e.place) + '</dd><dt>🔑 名字のひみつ</dt><dd>' + esc(e.secret) + '</dd></dl>' +
      '<div class="warn">⚠ 同じ「' + esc(e.k) + '」でも、' + esc(e.b) + 'と血がつながっているとはかぎりません（つながっていないとも言えません）。わけは、下の ②③ でたしかめましょう。</div>' +
      '<div class="src">出典：コトバンク ' + e.w.filter((w, i, a) => a.indexOf(w) === i).map(w => '「' + esc(w) + '」').join('・') + '（くわしくは、下の「参考にした資料」）</div>';
  }

  // ---------- ② 家系図のおうぎ ----------
  const cv = $('mbFan');
  function fit(c) { const w = c.clientWidth || 600, h = c.clientHeight || 400, d = Math.min(2, window.devicePixelRatio || 1); if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [w, h, g, d]; }
  const G = { w: 0, h: 0, cx: 0, cy: 0, R: 1, r0: 20, dr: 10, N: 16 };
  let col = [], off = null, offKey = '';
  function buildColors() {
    const R = rng(20261217 + st.key.charCodeAt(0) * 131 + (st.key.charCodeAt(1) || 7));
    const nc = () => { const h = (R() * 360) | 0; return 'hsl(' + h + ',' + (48 + ((R() * 22) | 0)) + '%,' + (52 + ((R() * 16) | 0)) + '%)'; };
    col = [['G']];
    for (let n = 1; n <= K.DM; n++) {
      const prev = col[n - 1], arr = new Array(1 << n), half = prev.length / 2;
      for (let i = 0; i < prev.length; i++) { let f, m; if (n === 1) { f = 0; m = 1; } else if (i < half) { f = 2 * i + 1; m = 2 * i; } else { f = 2 * i; m = 2 * i + 1; } arr[f] = prev[i]; arr[m] = nc(); }
      col.push(arr);
    }
  }
  function layout() {
    const [w, h] = fit(cv); G.w = w; G.h = h; G.cx = w / 2; G.cy = h - 40; G.N = N();
    const top = Math.max(64, h * 0.2); G.R = Math.max(60, Math.min(w / 2 - 8, h - 40 - top)); G.r0 = Math.max(15, G.R * 0.09); G.dr = (G.R - G.r0) / G.N;
  }
  function renderOff() {
    layout(); const d = Math.min(2, window.devicePixelRatio || 1), key = [st.key, G.N, G.w, G.h, d].join('|');
    if (key === offKey && off) return; offKey = key;
    off = off || document.createElement('canvas'); off.width = Math.round(G.w * d); off.height = Math.round(G.h * d);
    const g = off.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, G.w, G.h);
    const { cx, cy, r0, dr } = G, DM = K.DM, R2 = rng(99 + G.N);
    for (let n = 1; n <= G.N; n++) {
      const ra = r0 + (n - 1) * dr, rb = r0 + n * dr + 0.6, m = Math.min(n, DM), cells = 1 << m, da = PI / cells;
      for (let i = 0; i < cells; i++) {
        const a0 = PI + i * da, a1 = a0 + da + 0.002; let c = col[m][i];
        if (c === 'G') c = n <= DM ? '#ffd24a' : 'hsl(' + ((R2() * 360) | 0) + ',52%,60%)';
        g.fillStyle = c; g.beginPath(); g.arc(cx, cy, rb, a0, a1); g.arc(cx, cy, ra, a1, a0, true); g.closePath(); g.fill();
      }
      if (n > DM) {                                    // まとめてかく輪：細かいしまで「もっと分かれている」ことを表す
        const k = Math.min(6, n - DM); g.fillStyle = 'rgba(255,255,255,' + (0.05 + 0.03 * k).toFixed(2) + ')';
        g.beginPath(); g.arc(cx, cy, rb, PI, TAU); g.arc(cx, cy, ra, TAU, PI, true); g.closePath(); g.fill();
        g.strokeStyle = 'rgba(10,14,40,.16)'; g.lineWidth = 0.6; const lines = 256;
        for (let j = 0; j < lines; j++) { if (R2() > 0.5 + 0.06 * k) continue; const a = PI + (j + R2()) * PI / lines; g.beginPath(); g.moveTo(cx + ra * Math.cos(a), cy + ra * Math.sin(a)); g.lineTo(cx + rb * Math.cos(a), cy + rb * Math.sin(a)); g.stroke(); }
      } else if (ra * da > 3.2) {
        g.strokeStyle = 'rgba(10,14,40,.5)'; g.lineWidth = 1;
        for (let i = 1; i < cells; i++) { const a = PI + i * da; g.beginPath(); g.moveTo(cx + ra * Math.cos(a), cy + ra * Math.sin(a)); g.lineTo(cx + rb * Math.cos(a), cy + rb * Math.sin(a)); g.stroke(); }
      }
      g.strokeStyle = 'rgba(10,14,40,.6)'; g.lineWidth = dr > 9 ? 1.2 : 0.8; g.beginPath(); g.arc(cx, cy, ra, PI, TAU); g.stroke();
    }
  }
  // 名字の線の点（代 n の「父から父へ」のます目のまん中）
  function goldPt(n) { if (n <= 0) return [G.cx, G.cy - G.r0 * 0.2]; const a = 1.5 * PI - PI / Math.pow(2, n + 1), r = G.r0 + (n - 0.5) * G.dr; return [G.cx + r * Math.cos(a), G.cy + r * Math.sin(a)]; }
  // 空の色（時代で変わる）
  const SKY = { now: [[142, 197, 245], [226, 242, 255]], meiji: [[196, 164, 110], [240, 226, 196]], edo: [[44, 42, 96], [214, 128, 92]], sen: [[9, 12, 42], [52, 26, 66]] };
  const skyKey = y => y >= 1926 ? 'now' : y >= 1868 ? 'meiji' : y >= 1603 ? 'edo' : 'sen';
  let sky = [SKY.now[0].slice(), SKY.now[1].slice()], night = 0;
  const stars = []; { const R = rng(7); for (let i = 0; i < 70; i++) stars.push({ x: R(), y: R() * 0.8, s: 0.5 + R() * 1.3, p: R() * TAU }); }
  const sparks = [], burst = []; let T = 0, done = 0;
  function castle(g, x, y, s, a) {
    g.save(); g.translate(x, y); g.scale(s, s); g.globalAlpha = a;
    const dk = '#141032', rf = '#2a2350';
    g.fillStyle = '#3a3358'; g.beginPath(); g.moveTo(-27, 0); g.lineTo(27, 0); g.lineTo(21, -11); g.lineTo(-21, -11); g.closePath(); g.fill();
    const tier = (w, y0, hh, rw) => { g.fillStyle = '#efe9dc'; g.fillRect(-w, y0 - hh, w * 2, hh); g.fillStyle = rf; g.beginPath(); g.moveTo(-rw, y0 - hh + 1); g.quadraticCurveTo(-w, y0 - hh - 2, -w + 2, y0 - hh - 6); g.lineTo(w - 2, y0 - hh - 6); g.quadraticCurveTo(w, y0 - hh - 2, rw, y0 - hh + 1); g.closePath(); g.fill(); };
    tier(17, -11, 11, 24); tier(11, -28, 9, 17); g.fillStyle = '#efe9dc'; g.fillRect(-6, -50, 12, 7);
    g.fillStyle = rf; g.beginPath(); g.moveTo(-12, -49); g.quadraticCurveTo(-4, -52, 0, -61); g.quadraticCurveTo(4, -52, 12, -49); g.closePath(); g.fill();
    g.fillStyle = '#ffd24a'; for (const [wx, wy] of [[-10, -19], [-2, -19], [6, -19], [-6, -35], [2, -35], [-2, -48]]) g.fillRect(wx, wy, 3.2, 4);
    g.fillStyle = dk; g.fillRect(-27, 0, 54, 1.5);
    g.restore();
  }
  function label(g, t, x, y, size, color, align) { g.font = '800 ' + size + 'px ' + FONT; g.textAlign = align || 'center'; g.textBaseline = 'middle'; g.lineWidth = 3.5; g.lineJoin = 'round'; g.strokeStyle = 'rgba(8,10,34,.85)'; g.strokeText(t, x, y); g.fillStyle = color || '#fff'; g.fillText(t, x, y); }
  function drawFan() {
    renderOff(); const [w, h, g] = fit(cv), { cx, cy, r0, dr, R } = G, gg = st.g, front = r0 + gg * dr;
    // 空
    let gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgb(' + sky[0].map(Math.round).join(',') + ')'); gr.addColorStop(1, 'rgb(' + sky[1].map(Math.round).join(',') + ')'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    if (night > 0.02) {
      for (const s of stars) { const tw = RM ? 0.8 : 0.55 + 0.45 * Math.sin(T * 1.7 + s.p); g.fillStyle = 'rgba(255,255,240,' + (night * tw * 0.9).toFixed(3) + ')'; g.beginPath(); g.arc(s.x * w, s.y * h, s.s, 0, TAU); g.fill(); }
      g.fillStyle = 'rgba(255,244,200,' + (night * 0.95).toFixed(3) + ')'; g.beginPath(); g.arc(w * 0.12, h * 0.2, 13, 0, TAU); g.fill();
      g.fillStyle = 'rgb(' + sky[0].map(Math.round).join(',') + ')'; g.beginPath(); g.arc(w * 0.12 + 6, h * 0.2 - 3, 12, 0, TAU); g.fill();
    }
    // 地面
    g.fillStyle = 'rgba(8,10,34,.55)'; g.fillRect(0, cy + 1, w, h - cy);
    // おうぎ（前線まで）
    if (gg > 0.001) {
      g.save(); g.beginPath(); g.moveTo(cx, cy); g.arc(cx, cy, front + 0.5, PI, TAU); g.closePath(); g.clip(); g.drawImage(off, 0, 0, w, h); g.restore();
      if (st.playing && !RM) { g.strokeStyle = 'rgba(255,255,255,.85)'; g.lineWidth = 2.5; g.shadowColor = '#fff'; g.shadowBlur = 12; g.beginPath(); g.arc(cx, cy, front, PI, TAU); g.stroke(); g.shadowBlur = 0; }
    }
    // うすい下がき（まだ出ていない輪）
    g.strokeStyle = 'rgba(255,255,255,.16)'; g.lineWidth = 1; g.setLineDash([3, 5]); g.beginPath(); g.arc(cx, cy, R, PI, TAU); g.stroke(); g.setLineDash([]);
    // えらんだ輪
    if (st.sel && st.sel <= Math.floor(gg + 1e-6)) { const ra = r0 + (st.sel - 1) * dr, rb = r0 + st.sel * dr; g.strokeStyle = '#fff'; g.lineWidth = 2; g.beginPath(); g.arc(cx, cy, rb, PI, TAU); g.arc(cx, cy, ra, TAU, PI, true); g.closePath(); g.stroke(); }
    // 名字の線（金）
    if (gg > 0.02) {
      const pts = [goldPt(0)], full = Math.floor(gg + 1e-6); for (let n = 1; n <= full; n++) pts.push(goldPt(n));
      if (gg - full > 0.02 && full < G.N) { const a = goldPt(full), b = goldPt(full + 1), t = gg - full; pts.push([lerp(a[0], b[0], t), lerp(a[1], b[1], t)]); }
      g.lineCap = 'round'; g.lineJoin = 'round';
      g.strokeStyle = 'rgba(60,34,4,.9)'; g.lineWidth = 5.5; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.stroke();
      g.shadowColor = '#ffd24a'; g.shadowBlur = 12; g.strokeStyle = '#ffd24a'; g.lineWidth = 3; g.stroke(); g.shadowBlur = 0;
      g.fillStyle = '#fff7d6'; for (let i = 1; i < pts.length; i++) { g.beginPath(); g.arc(pts[i][0], pts[i][1], dr > 9 ? 2.4 : 1.8, 0, TAU); g.fill(); }
      if (!RM) for (const s of sparks) { const u = s.t * (pts.length - 1), i = Math.min(pts.length - 2, Math.floor(u)), f = u - i; if (i < 0) continue; const x = lerp(pts[i][0], pts[i + 1][0], f), y = lerp(pts[i][1], pts[i + 1][1], f); g.fillStyle = 'rgba(255,255,255,' + (0.5 + 0.5 * Math.sin(s.t * PI)).toFixed(2) + ')'; g.shadowColor = '#ffe9a0'; g.shadowBlur = 8; g.beginPath(); g.arc(x, y, s.s, 0, TAU); g.fill(); }
      g.shadowBlur = 0;
    }
    // あなた
    g.fillStyle = '#0b1030'; g.beginPath(); g.arc(cx, cy, r0 * 0.92 + 2, 0, TAU); g.fill();
    gr = g.createRadialGradient(cx - r0 * 0.3, cy - r0 * 0.3, 1, cx, cy, r0); gr.addColorStop(0, '#fff3c4'); gr.addColorStop(1, '#f5b93a'); g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, r0 * 0.9, 0, TAU); g.fill();
    g.fillStyle = '#5b3a12'; const er = Math.max(1.4, r0 * 0.09); g.beginPath(); g.arc(cx - r0 * 0.3, cy - r0 * 0.1, er, 0, TAU); g.arc(cx + r0 * 0.3, cy - r0 * 0.1, er, 0, TAU); g.fill();
    g.strokeStyle = '#5b3a12'; g.lineWidth = Math.max(1.2, r0 * 0.07); g.beginPath(); g.arc(cx, cy + r0 * 0.08, r0 * 0.36, 0.2 * PI, 0.8 * PI); g.stroke();
    label(g, 'あなた', cx, cy + r0 * 0.9 + 13, 12.5, '#fff');
    // 代のめもり
    const full = Math.floor(gg + 1e-6), step = Math.max(1, Math.ceil(46 / dr));
    for (let n = 1; n <= full; n++) if (n % step === 0 || n === G.N) { if (n !== G.N && G.N - n < step) continue; const r = r0 + (n - 0.5) * dr; label(g, n + '代前', Math.min(w - 20, cx + r), cy + 12, 10.5, '#e6e9ff'); label(g, String(n), Math.max(9, cx - r), cy + 12, 10.5, '#e6e9ff'); }
    // 城と のぼり
    if (done > 0.01) {
      const e = cur(), s = clamp(Math.min(w, h * 1.4) / 520, 0.62, 1.05), top = cy - R, by = top - 5;
      castle(g, cx + 36 * s, by, s, done);
      const px = cx - 1, ph = 58 * s, sway = RM ? 0 : Math.sin(T * 2.2) * 2.2 * s, nm = (st.name || 'あなたの名字').slice(0, 8), chars = st.name ? nm.split('') : ['名', '字'];
      g.globalAlpha = done; g.strokeStyle = '#3a2408'; g.lineWidth = 2; g.beginPath(); g.moveTo(px, by + 1); g.lineTo(px, by - ph); g.stroke();
      const fw = 17 * s, fh = Math.min(ph - 4, (chars.length * 12.5 + 8) * s);
      g.fillStyle = '#ffd24a'; g.beginPath(); g.moveTo(px, by - ph + 1); g.lineTo(px - fw, by - ph + 1 + sway * 0.3); g.quadraticCurveTo(px - fw - sway, by - ph + fh / 2, px - fw + sway * 0.5, by - ph + fh); g.lineTo(px, by - ph + fh); g.closePath(); g.fill();
      g.strokeStyle = '#8a5a1c'; g.lineWidth = 1; g.stroke();
      g.fillStyle = '#3b2408'; g.font = '900 ' + (Math.min(11.5, (fh - 6 * s) / chars.length / s) * s).toFixed(1) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle';
      chars.forEach((ch, i) => g.fillText(ch, px - fw / 2 - sway * 0.25, by - ph + 4 * s + (i + 0.5) * (fh - 6 * s) / chars.length));
      g.globalAlpha = 1;
      const q = e.b.replace(/（.*/, '') + 'につながる？', q2 = '→ わからない', x0 = cx + 68 * s, av = w - 6 - x0; let fs = clamp(w / 34, 10.5, 13);
      g.font = '800 ' + fs + 'px ' + FONT; const mw = g.measureText(q).width; if (mw > av) fs = Math.max(8, fs * av / mw);
      g.globalAlpha = done; label(g, q, x0, by - 38 * s, fs, '#fde68a', 'left'); label(g, q2, x0, by - 38 * s + fs + 6, fs, '#fff', 'left'); g.globalAlpha = 1;
    }
    for (const p of burst) { g.fillStyle = 'rgba(255,214,90,' + clamp(1 - p.life / p.max, 0, 1).toFixed(2) + ')'; g.beginPath(); g.arc(p.x, p.y, p.s, 0, TAU); g.fill(); }
  }
  function tick(dt) {
    T += dt;
    if (st.playing) { st.g = Math.min(st.tg, st.g + K.SPD * dt * (RM ? 99 : 1)); if (st.g >= st.tg - 1e-6) { st.g = st.tg; st.playing = false; if (st.g >= G.N && !RM) for (let i = 0; i < 36; i++) { const a = Math.random() * TAU, v = 30 + Math.random() * 90; burst.push({ x: G.cx, y: G.cy - G.R, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 40, life: 0, max: 0.8 + Math.random() * 0.7, s: 1.2 + Math.random() * 1.8 }); } uiFan(true); } }
    const y = st.year - st.g * st.gen, tgt = SKY[skyKey(y)], k = RM ? 1 : 1 - Math.exp(-dt * 3.2);
    for (let i = 0; i < 2; i++) for (let j = 0; j < 3; j++) sky[i][j] += (tgt[i][j] - sky[i][j]) * k;
    night += ((y < 1868 ? (y < 1603 ? 1 : 0.55) : 0) - night) * k;
    done += ((st.g >= G.N - 1e-6 ? 1 : 0) - done) * (RM ? 1 : 1 - Math.exp(-dt * 4));
    if (!RM && st.g > 0.5) { if (sparks.length < 9 && Math.random() < dt * 5) sparks.push({ t: 0, v: 0.25 + Math.random() * 0.3, s: 1.3 + Math.random() * 1.4 }); for (let i = sparks.length - 1; i >= 0; i--) { sparks[i].t += sparks[i].v * dt; if (sparks[i].t >= 1) sparks.splice(i, 1); } } else sparks.length = 0;
    for (let i = burst.length - 1; i >= 0; i--) { const p = burst[i]; p.life += dt; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 120 * dt; if (p.life > p.max) burst.splice(i, 1); }
  }
  let hudKey = '';
  function uiFan(force) {
    const n = Math.floor(st.g + 1e-6), y = Math.round(st.year - n * st.gen), key = [n, y, st.key, st.playing, G.N, st.sel].join('|');
    if (!force && key === hudKey) return; hudKey = key;
    $('mbHudE').textContent = n === 0 ? st.year + '年生まれの「あなた」' : y + '年ごろ・' + eraOf(y);
    $('mbHudN').textContent = n === 0 ? 'スタート' : n + '代前';
    $('mbHudC').textContent = n === 0 ? '「さかのぼる」をおしてね' : '計算上のご先祖 ' + big(anc(n)) + '／名字の線は1人';
    const sl = $('mbG'); if (+sl.max !== G.N) sl.max = G.N; if (+sl.value !== n) sl.value = n;
    $('mbGT').textContent = n + '代前（さいご：' + G.N + '代前＝' + cur().b + 'のころ）';
    $('mbPlay').textContent = st.playing ? '⏸ とめる' : (st.g >= G.N - 1e-6 ? '↺ もう一度さかのぼる' : '▶ さかのぼる');
    const s = st.sel;
    $('mbRing').textContent = s ? s + '代前（' + Math.round(st.year - s * st.gen) + '年ごろ・' + eraOf(Math.round(st.year - s * st.gen)) + '）：計算上のご先祖は ' + big(anc(s)) + '。名字の線（金色）の上にいるのは、そのうち1人（' + shareTxt(s) + '）です。' + (s > K.DM ? '細かすぎるので、絵はまとめてかいています。' : '')
      : '輪をタップすると、その代のご先祖の数が出ます。';
  }
  let raf = 0, last = 0, vis = true;
  function frame(ts) { raf = 0; const dt = last ? Math.min(0.05, (ts - last) / 1000) : 1 / 60; last = ts; tick(dt); drawFan(); uiFan(); if (vis && !document.hidden && (!RM || st.playing)) raf = requestAnimationFrame(frame); else last = 0; }
  function wake() { if (!raf) raf = requestAnimationFrame(frame); }
  if ('IntersectionObserver' in window) new IntersectionObserver(es => { vis = es[0].isIntersecting; if (vis) wake(); }, { threshold: 0.01 }).observe(cv);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) wake(); });
  function rebuild(resetAnim) { buildColors(); offKey = ''; layout(); if (resetAnim) { st.g = 0; st.tg = 0; st.playing = false; st.sel = null; done = 0; burst.length = 0; } else { st.g = Math.min(st.g, G.N); st.tg = Math.min(st.tg, G.N); if (st.sel && st.sel > G.N) st.sel = null; } }
  function play() { if (st.playing) { st.playing = false; st.tg = st.g; } else { if (st.g >= G.N - 1e-6) { st.g = 0; done = 0; } st.tg = G.N; st.playing = true; } uiFan(true); wake(); }
  function goTo(n) { st.playing = false; st.g = st.tg = clamp(Math.round(n), 0, G.N); tick(0); drawFan(); uiFan(true); wake(); }
  $('mbPlay').addEventListener('click', play);
  $('mbAll').addEventListener('click', () => goTo(G.N));
  $('mbG').addEventListener('input', e => goTo(+e.target.value));
  function ringAt(e) { const r = cv.getBoundingClientRect(), x = e.clientX - r.left - G.cx, y = e.clientY - r.top - G.cy, d = Math.hypot(x, y); if (y > 6 || d < G.r0 || d > G.R + 2) return null; return clamp(Math.ceil((d - G.r0) / G.dr), 1, G.N); }
  cv.addEventListener('click', e => { const n = ringAt(e); if (n === null) { st.sel = null; } else { if (n > Math.floor(st.g + 1e-6)) { st.playing = false; st.g = st.tg = n; } st.sel = n; } tick(0); drawFan(); uiFan(true); wake(); });
  cv.addEventListener('keydown', e => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); play(); } else if (e.key === 'ArrowUp' || e.key === 'ArrowRight') { e.preventDefault(); goTo(Math.floor(st.g) + 1); } else if (e.key === 'ArrowDown' || e.key === 'ArrowLeft') { e.preventDefault(); goTo(Math.ceil(st.g) - 1); } });

  // ---------- ③ 計算とグラフ ----------
  function drawChart() {
    const c = $('mbChart'), [w, h, g] = fit(c), r = calc(), L = 52, Rm = 12, Tp = 30, B = 34, pw = w - L - Rm, ph = h - Tp - B;
    let M = Math.max(r.n + 6, (r.cross ? r.cross.n : 0) + 3); M = Math.min(M, 36); while (M > r.n && popAt(st.year - M * st.gen) === null) M--;
    const YM = Math.max(9, Math.ceil(Math.log10(anc(M)))), X = n => L + (n + 0.5) / (M + 1) * pw, Y = v => Tp + (1 - Math.log10(Math.max(1, v)) / YM) * ph, bw = Math.max(2, pw / (M + 1) * 0.62);
    g.clearRect(0, 0, w, h); g.font = '700 10.5px ' + FONT; g.textBaseline = 'middle';
    const yl = { 0: '1人', 2: '100人', 4: '1万人', 6: '100万人', 8: '1億人', 10: '100億人', 12: '1兆人' };
    for (let k = 0; k <= YM; k += 2) { const y = Y(Math.pow(10, k)); g.strokeStyle = k ? '#ece4d2' : '#b9a77f'; g.lineWidth = 1; g.beginPath(); g.moveTo(L, y); g.lineTo(w - Rm, y); g.stroke(); g.fillStyle = '#7a6a4a'; g.textAlign = 'right'; g.fillText(yl[k] || '', L - 5, y); }
    // 武将の時代
    g.fillStyle = 'rgba(200,146,42,.16)'; g.fillRect(X(r.n) - pw / (M + 1) / 2, Tp, pw / (M + 1), ph);
    for (let n = 0; n <= M; n++) { const p = popAt(st.year - n * st.gen), a = anc(n), ov = p !== null && a > p; g.fillStyle = ov ? '#e11d48' : (n === r.n ? '#b7791f' : '#e0a93a'); const y = Y(a); g.fillRect(X(n) - bw / 2, y, bw, Tp + ph - y); }
    g.strokeStyle = '#2563eb'; g.lineWidth = 2.5; g.lineJoin = 'round'; g.beginPath(); let st0 = false;
    for (let n = 0; n <= M; n++) { const p = popAt(st.year - n * st.gen); if (p === null) break; const x = X(n), y = Y(p); st0 ? g.lineTo(x, y) : g.moveTo(x, y); st0 = true; } g.stroke();
    g.fillStyle = '#2563eb'; for (let n = 0; n <= M; n++) { const p = popAt(st.year - n * st.gen); if (p === null) break; g.beginPath(); g.arc(X(n), Y(p), 2.2, 0, TAU); g.fill(); }
    g.fillStyle = '#7a6a4a'; g.textAlign = 'center'; g.textBaseline = 'top'; const stp = M > 24 ? 5 : M > 12 ? 4 : 2;
    for (let n = 0; n <= M; n += stp) g.fillText(n === 0 ? 'あなた' : n + '代前', X(n), h - B + 6);
    g.fillStyle = '#8a5a1c'; g.font = '800 11px ' + FONT; g.textBaseline = 'bottom'; const tx = clamp(X(r.n), L + 46, w - Rm - 46); g.fillText('▼ ' + cur().b.replace(/（.*/, '') + 'のころ', tx, Tp - 3);
    if (r.cross && r.cross.n <= M) { g.fillStyle = '#be123c'; g.textBaseline = 'top'; const cx2 = clamp(X(r.cross.n), L + 50, w - Rm - 50); g.fillText('ここから人口をこえる', cx2, Tp + 4); }
    g.textAlign = 'left'; g.textBaseline = 'middle'; g.font = '700 11px ' + FONT; const lx = L + 8, ly = Tp + ph - 34;
    g.fillStyle = 'rgba(255,253,247,.88)'; g.fillRect(lx - 4, ly - 10, 178, 40);
    g.fillStyle = '#e0a93a'; g.fillRect(lx, ly - 4, 14, 8); g.fillStyle = '#14181d'; g.fillText('計算上のご先祖の数', lx + 20, ly);
    g.fillStyle = '#2563eb'; g.fillRect(lx, ly + 16, 14, 3); g.fillStyle = '#14181d'; g.fillText('そのころの日本の人口', lx + 20, ly + 18);
  }
  function refresh() {
    const r = calc(), e = cur(), refW = e.rk === 'died' ? 'なくなった' : '生まれた';
    $('mbGenT').textContent = st.gen.toFixed(1) + '年';
    if (document.activeElement !== $('mbYear')) $('mbYear').value = st.year;
    $('rN').textContent = '約' + r.n + '代前'; $('rNS').textContent = e.b.replace(/（.*/, '') + 'が' + refW + e.ref + '年';
    $('rA').textContent = big(r.anc); $('rP').textContent = man(r.pop);
    $('rS').textContent = shareTxt(r.n); $('rSS').textContent = fmt(r.anc) + '人のうち1人';
    const head = e.b + 'が' + refW + e.ref + '年は、' + st.year + '年生まれの人の約' + r.n + '代前のころです（1世代を' + st.gen.toFixed(1) + '年とした場合）。' + r.n + '代前のご先祖は、計算上 ' + fmt(r.anc) + '人。';
    const mid = r.over ? 'そのころの日本の人口のめやす（' + man(r.pop) + '）より、多くなってしまいます。これは、同じ人が家系図に何回も出てくる（ご先祖が重なっている）ということです。'
      : 'そのころの日本の人口のめやす（' + man(r.pop) + '）の、約' + perTxt(r.per) + '人に1人ぶんにあたります（重なりがあるので、本当はもっと少なくなります）。';
    $('mbNote').textContent = head + mid + '名字の線の上にいるのは、そのうち1人だけ。その中に' + e.b.replace(/（.*/, '') + 'の家の人がいたかどうかは、名字だけではわかりません。';
    drawChart(); layout(); tick(0); drawFan(); uiFan(true); wake();
  }
  $('mbCmp').addEventListener('change', e => { st.key = e.target.value; rebuild(true); refresh(); });
  $('mbYear').addEventListener('input', e => { const v = Math.round(+e.target.value); if (!isFinite(v) || v < K.YMIN || v > K.YMAX) return; st.year = v; rebuild(false); refresh(); });
  $('mbYear').addEventListener('blur', e => { e.target.value = st.year; });
  $('mbGen').addEventListener('input', e => { st.gen = clamp(Math.round(+e.target.value * 10) / 10, K.GMIN, K.GMAX); rebuild(false); refresh(); });
  $('mbGo').addEventListener('click', () => search($('mbName').value));
  $('mbName').addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); search(e.target.value); } });

  // ---------- 初期化 ----------
  $('mbChips').innerHTML = LIST.map(e => '<button type="button" data-k="' + esc(e.k) + '">' + esc(e.k) + '</button>').join('');
  $('mbChips').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; $('mbName').value = b.dataset.k; search(b.dataset.k); });
  $('mbCmp').innerHTML = LIST.map(e => '<option value="' + esc(e.k) + '">' + esc(e.b) + '（' + (e.rk === 'died' ? '〜' + e.ref : e.ref + '〜') + '年）</option>').join('');
  $('mbCmp').value = st.key; $('mbYear').value = st.year; $('mbYear').min = K.YMIN; $('mbYear').max = K.YMAX; $('mbGen').min = K.GMIN; $('mbGen').max = K.GMAX; $('mbGen').value = st.gen;

  // ---------- シェア ----------
  function shareText() {
    const r = calc(), e = cur(), b = e.b.replace(/（.*/, '');
    return (st.hit ? '「' + e.k + '」と同じ名字の戦国武将は' + b + '。でも、' : b + 'の時代は約' + r.n + '代前。') + r.n + '代前のご先祖は計算上' + fmt(r.anc) + '人で、名字の線はそのうち1本だけ。同じ名字でも、血がつながっているとはかぎらない｜同じ名字の戦国武将しらべ';
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { offKey = ''; refresh(); }, 120); });
  rebuild(true); renderCard(); refresh();

  // ---------- テスト用 ----------
  window.__t = {
    D, K,
    find(s) { const r = find(s); return { name: r.name, key: r.e ? r.e.k : null, busho: r.e ? r.e.b : null, via: r.via }; },
    search(s) { $('mbName').value = s; const r = search(s); return { name: r.name, key: r.e ? r.e.k : null, busho: r.e ? r.e.b : null, via: r.via }; },
    set(o) { o = o || {}; if (o.key && BYK[o.key]) { st.key = o.key; $('mbCmp').value = o.key; } if (o.year != null) st.year = clamp(Math.round(+o.year), K.YMIN, K.YMAX); if (o.gen != null) { st.gen = clamp(Math.round(+o.gen * 10) / 10, K.GMIN, K.GMAX); $('mbGen').value = st.gen; } rebuild(o.key ? true : false); refresh(); return calc(); },
    calc, gens, anc, popAt, cross, eraOf, shareTxt, big, man,
    go(n) { goTo(n == null ? G.N : n); return this.s; },
    play() { play(); return st.playing; },
    step(sec) { const n = Math.max(1, Math.round(sec * 60)); for (let i = 0; i < n; i++) tick(sec / n); drawFan(); uiFan(true); return this.s; },
    pick(n) { st.sel = clamp(Math.round(n), 1, G.N); if (st.sel > st.g) st.g = st.tg = st.sel; tick(0); drawFan(); uiFan(true); return $('mbRing').textContent; },
    get s() { return { name: st.name, key: st.key, hit: st.hit, via: st.via, year: st.year, gen: st.gen, N: G.N, g: +st.g.toFixed(3), playing: st.playing, sel: st.sel, done: +done.toFixed(2), night: +night.toFixed(2), rings: col.length - 1, cellsAtDM: col[K.DM].length, goldAtDM: col[K.DM].indexOf('G'), hud: $('mbHud').textContent, ring: $('mbRing').textContent, note: $('mbNote').textContent, card: $('mbCard').textContent, share: shareText(), reducedMotion: RM, running: !!raf }; },
  };
})();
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
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a_}</dd>" for q, a_ in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    const = dict(K=K, pop=POP, eras=ERAS, kind=KIND, alias=ALIAS, aliasWhy=ALIAS_WHY,
                 list=[{k: e[k] for k in ("k", "y", "b", "by", "yrs", "ref", "rk", "base", "kind", "kl", "root", "place", "secret", "chg", "w")} for e in LIST])
    js = JS.replace("__CONST__", json.dumps(const, ensure_ascii=False))
    body = BODY.replace("__NALL__", str(N_ALL))
    req = "".join(f"<q>{esc(r)}</q>" for r in REQS)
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
{STAGE}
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
    <p class="lead">{esc(LEAD)}</p>
    <div class="mb-req"><b>💌 リクエストから生まれました</b>{req}</div>
    <p class="mb-note">{esc(NOTE)}</p>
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

<script>{js}</script>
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
    print(f"  名字 {N_ALL}（名字や姓を変えた・もらった・ついだ話あり {N_CHG}）  分類 {KCOUNT}")
    for e in LIST:
        n = gens(K["YEAR"], e["ref"], K["GEN"]); p = pop_at(e["ref"])
        print(f"  {e['k']}: {e['b']} {e['ref']}年 → {n}代前 2^{n}={2 ** n:,} 人口{man(p)} {per_txt(p, 2 ** n)}人に1人")
    print(f"  人口を追いこす: {EX_CROSS}代前（{K['YEAR']}年生まれ・1世代{K['GEN']}年）")
