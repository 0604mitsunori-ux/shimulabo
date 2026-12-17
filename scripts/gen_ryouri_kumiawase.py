# -*- coding: utf-8 -*-
"""料理の組み合わせシミュレーター（2026-12-17・リクエスト「材料を組みわせて色々な料理を作れシミュレーション」）
   sims/ryouri-kumiawase/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_ryouri_kumiawase.py
   ① 材料を2〜4つえらぶ → ② 調理法（焼く・にる・あげる・むす・まぜる・そのまま）をえらぶ → 台所の絵（Canvas）で調理 → 料理ができる
   ③ できた料理のエネルギー・たんぱく質・脂質・炭水化物と、赤・黄・緑（3色食品群） ④ 料理図鑑（localStorage） ⑤ 温度のものさし
   ※ 栄養の数字は、文部科学省「日本食品標準成分表（八訂）増補2023年」の100gあたりの値（食品成分データベースで 2026-12-17 に確認）。
   ※ 1回に使う量（g）、あげ油の量、レシピの組み合わせは、このページで決めた設定（めやす）。
   ※ 書き出す前に、全レシピが「1つの組み合わせだけ」で作れること（重複なし・到達できる）を総当たりで確かめる。"""
import html as H, io, itertools, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "ryouri-kumiawase"
NAME = "料理の組み合わせシミュレーター"
CAT = "あそぶ・実験"
REQ = "材料を組みわせて色々な料理を作れシミュレーション"   # 読者のリクエスト（原文のまま）

# ---------- 材料。k/p/f/c は成分表の100gあたり（エネルギーkcal・たんぱく質g・脂質g・炭水化物g）。g と unit は設定（めやす） ----------
# col: r＝赤（体をつくるもとになる）／y＝黄（エネルギーのもとになる）／g＝緑（体の調子を整えるもとになる）
# raw: 0＝そのまま食べられる／1＝火を通して食べる材料／2＝生で食べてはいけない
# al: 表示が義務の特定原材料／al2: 表示がすすめられている材料（特定原材料に準ずるもの）
ING = [
    dict(id="tamago", n="たまご", col="r", g=50, unit="1個", no="12004", fn="鶏卵 全卵 生", k=142, p=12.2, f=10.2, c=0.4, raw=0, al=["卵"], al2=[]),
    dict(id="gohan", n="ごはん", col="y", g=150, unit="茶わん1ぱい", no="01088", fn="こめ 水稲めし 精白米 うるち米", k=156, p=2.5, f=0.3, c=37.1, raw=0, al=[], al2=[]),
    dict(id="komugiko", n="小麦粉", col="y", g=50, unit="大さじ5〜6", no="01015", fn="小麦粉 薄力粉 1等", k=349, p=8.3, f=1.5, c=75.8, raw=2, al=["小麦"], al2=[]),
    dict(id="gyunyu", n="牛乳", col="r", g=100, unit="コップ半分", no="13003", fn="普通牛乳", k=61, p=3.3, f=3.8, c=4.8, raw=0, al=["乳"], al2=[]),
    dict(id="jagaimo", n="じゃがいも", col="y", g=100, unit="中1個", no="02017", fn="じゃがいも 塊茎 皮なし 生", k=59, p=1.8, f=0.1, c=17.3, raw=1, al=[], al2=[]),
    dict(id="ninjin", n="にんじん", col="g", g=40, unit="4分の1本", no="06214", fn="にんじん 根 皮なし 生", k=32, p=0.7, f=0.2, c=8.8, raw=0, al=[], al2=[]),
    dict(id="tamanegi", n="たまねぎ", col="g", g=50, unit="4分の1個", no="06153", fn="たまねぎ りん茎 生", k=33, p=1.0, f=0.1, c=8.4, raw=0, al=[], al2=[]),
    dict(id="toriniku", n="とり肉", col="r", g=80, unit="もも肉3分の1まい", no="11221", fn="にわとり 若どり もも 皮つき 生", k=190, p=16.6, f=14.2, c=0, raw=2, al=[], al2=["鶏肉"]),
    dict(id="hikiniku", n="ひき肉", col="r", g=80, unit="ぶた・にぎりこぶし1つ", no="11163", fn="ぶた ひき肉 生", k=209, p=17.7, f=17.2, c=0.1, raw=2, al=[], al2=["豚肉"]),
    dict(id="sake", n="魚（さけ）", col="r", g=80, unit="1切れ", no="10134", fn="しろさけ 生", k=124, p=22.3, f=4.1, c=0.1, raw=2, al=[], al2=["さけ"]),
    dict(id="tofu", n="とうふ", col="r", g=100, unit="3分の1丁", no="04032", fn="木綿豆腐", k=73, p=7.0, f=4.9, c=1.5, raw=0, al=[], al2=["大豆"]),
    dict(id="miso", n="みそ", col="r", g=15, unit="大さじ1弱", no="17045", fn="米みそ 淡色辛みそ", k=182, p=12.5, f=6.0, c=21.9, raw=0, al=[], al2=["大豆"]),
    dict(id="butter", n="バター", col="y", g=10, unit="1かけ", no="14017", fn="無発酵バター 有塩バター", k=700, p=0.6, f=81.0, c=0.2, raw=0, al=["乳"], al2=[]),
    dict(id="satou", n="さとう", col="y", g=10, unit="大さじ1", no="03003", fn="車糖 上白糖", k=391, p=0, f=0, c=99.3, raw=0, al=[], al2=[]),
    dict(id="cheese", n="チーズ", col="r", g=20, unit="うす切り1まい", no="13040", fn="プロセスチーズ", k=313, p=22.7, f=26.0, c=1.3, raw=0, al=["乳"], al2=[]),
    dict(id="tomato", n="トマト", col="g", g=100, unit="半分", no="06182", fn="赤色トマト 果実 生", k=20, p=0.7, f=0.1, c=4.7, raw=0, al=[], al2=[]),
    dict(id="pan", n="食パン", col="y", g=60, unit="6まい切り1まい", no="01026", fn="角形食パン 食パン", k=248, p=8.9, f=4.1, c=46.4, raw=0, al=["小麦"], al2=[]),
    dict(id="kyabetsu", n="キャベツ", col="g", g=60, unit="葉1まい", no="06061", fn="キャベツ 結球葉 生", k=23, p=1.2, f=0.1, c=5.2, raw=0, al=[], al2=[]),
    dict(id="hourensou", n="ほうれんそう", col="g", g=60, unit="3株", no="06267", fn="ほうれんそう 葉 通年平均 生", k=18, p=2.2, f=0.4, c=3.1, raw=1, al=[], al2=[]),
    dict(id="satsumaimo", n="さつまいも", col="y", g=100, unit="半分", no="02006", fn="さつまいも 塊根 皮なし 生", k=126, p=1.2, f=0.2, c=31.9, raw=1, al=[], al2=[]),
    dict(id="kabocha", n="かぼちゃ", col="g", g=80, unit="くし形2切れ", no="06048", fn="西洋かぼちゃ 果実 生", k=78, p=1.9, f=0.3, c=20.6, raw=1, al=[], al2=[]),
    dict(id="banana", n="バナナ", col="g", g=100, unit="1本", no="07107", fn="バナナ 生", k=93, p=1.1, f=0.2, c=22.5, raw=0, al=[], al2=["バナナ"]),
    dict(id="ringo", n="りんご", col="g", g=100, unit="半分", no="07148", fn="りんご 皮なし 生", k=53, p=0.1, f=0.2, c=15.5, raw=0, al=[], al2=["りんご"]),
    dict(id="udon", n="うどん", col="y", g=200, unit="ゆで1玉", no="01039", fn="うどん ゆで", k=95, p=2.6, f=0.4, c=21.6, raw=0, al=["小麦"], al2=[]),
]
OIL = dict(n="あげ油（材料がすったぶん）", g=10, no="14006", fn="調合油", k=886, p=0, f=100.0, c=0)   # g は設定（めやす）
II = {i["id"]: i for i in ING}
COL = dict(r=("赤", "体をつくるもとになる", "#ef4444"), y=("黄", "エネルギーのもとになる", "#f59e0b"), g=("緑", "体の調子を整えるもとになる", "#22c55e"))


def food_url(no): return f"https://fooddb.mext.go.jp/details/details.pl?ITEM_NO={int(no[:2])}_{no}_7"


U = dict(
    db="https://fooddb.mext.go.jp/",
    seibun="https://www.mext.go.jp/a_menu/syokuhinseibun/mext_00001.html",
    navi="https://www.maff.go.jp/j/syokuiku/zissen_navi/balance/guide.html",
    katei="https://www.mext.go.jp/component/a_menu/education/micro_detail/__icsFiles/afieldfile/2019/03/18/1387017_009.pdf",
    egg="https://www.maff.go.jp/j/pr/aff/1809/characterinformation.html",
    eggqa="https://www.maff.go.jp/j/pr/aff/2404/spe1_01.html",
    kome="https://www.maff.go.jp/j/syouan/keikaku/soukatu/okome_summary/02/charact_eristic_01.html",
    niku="https://www.mhlw.go.jp/stf/web_magazine/closeup/08.html",
    campy="https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/kenkou_iryou/shokuhin/syokuchu/campylobacterqa.html",
    allergy="https://www.caa.go.jp/policies/policy/food_labeling/food_sanitation/allergy/",
    maillard="https://ja.wikipedia.org/wiki/メイラード反応",
)

# ---------- 調理法 ----------
METHODS = [
    dict(id="yaku", n="焼く", e="🍳", hot=1, tool="フライパン", verb="焼いています",
         sci="フライパンの表面はとても熱くなります。材料の水分がとんで、こげ茶色とこうばしいかおりが生まれます。これは、材料の中の糖とアミノ酸などが熱で反応するためで、「メイラード反応」とよばれます。たまごは熱で固まります。"),
    dict(id="niru", n="にる", e="🍲", hot=1, tool="なべ", verb="にています",
         sci="水の中で、じっくり熱を伝えます。ごはんやいも、めんにふくまれるでんぷんは、水と熱でやわらかくなります（糊化〈こか〉といいます）。でんぷんの糊化は60℃くらいから始まります。"),
    dict(id="ageru", n="あげる", e="🍤", hot=1, tool="あげなべ", verb="あげています",
         sci="たっぷりの熱い油の中で火を通します。油は水のふっとうする温度（100℃）よりずっと熱くなるので、表面の水分がとんで、カリッとします。材料が油をすうので、エネルギーは高くなります。"),
    dict(id="musu", n="むす", e="♨️", hot=1, tool="むし器", verb="むしています",
         sci="ふっとうしたお湯から出る湯気（水蒸気）の熱で火を通します。こげないので、形がくずれにくく、しっとり仕上がります。たまごと牛乳をむすと、たまごが固まってプリンになります。"),
    dict(id="mazeru", n="まぜる", e="🥣", hot=0, tool="ボウル", verb="まぜています",
         sci="火を使わずに、材料をまぜ合わせます。熱を加えないので、生で食べられる材料だけを使います。"),
    dict(id="sonomama", n="そのまま", e="🍽️", hot=0, tool="まな板", verb="切って、もりつけています",
         sci="切って、もりつけるだけです。火を使わないので、生で食べられる材料だけを使います。"),
]
MI = {m["id"]: m for m in METHODS}

# ---------- レシピ（材料の組み合わせ＋調理法 → 料理）。組み合わせは、このページで決めたもの ----------
# (id, 料理名, 調理法, 材料, 絵の型, 絵の設定, ひとこと)
_R = [
    # --- 焼く ---
    ("chahan", "たまごチャーハン", "yaku", "tamago gohan", "rice", dict(c="#f3d98b", bits=["#fde047", "#fbbf24", "#84cc16"]), "ごはんとたまごを、強い火でパラパラにいためます。"),
    ("omurice", "オムライス", "yaku", "tamago gohan tomato", "omurice", {}, "トマト味のごはんを、うすく焼いたたまごでつつみます。"),
    ("hotcake", "ホットケーキ", "yaku", "komugiko tamago gyunyu", "pancake", {}, "小麦粉・たまご・牛乳をまぜた生地を、きつね色に焼きます。"),
    ("cookie", "クッキー", "yaku", "komugiko butter satou", "rounds", dict(k="cookie", n=5), "バターとさとうと小麦粉の生地を、サクサクに焼きます。"),
    ("cupcake", "カップケーキ", "yaku", "komugiko tamago butter satou", "cupcake", dict(c="#e2a857"), "たまごのあわで、ふんわりふくらみます。"),
    ("okonomi", "お好み焼き", "yaku", "komugiko tamago kyabetsu", "disc", dict(k="okonomi"), "キャベツたっぷりの生地を、丸く焼きます。"),
    ("omelet", "オムレツ", "yaku", "tamago butter", "omelet", {}, "バターでたまごを、ふんわり半月の形に焼きます。"),
    ("tamagoyaki", "あまいたまご焼き", "yaku", "tamago satou", "tamagoyaki", {}, "さとう入りのたまごを、くるくるまいて焼きます。"),
    ("cheesetoast", "チーズトースト", "yaku", "pan cheese", "toast", dict(k="cheese"), "チーズがとろけて、パンがカリッとします。"),
    ("frenchtoast", "フレンチトースト", "yaku", "pan tamago gyunyu", "toast", dict(k="french"), "たまごと牛乳をしみこませたパンを焼きます。"),
    ("pizzatoast", "ピザトースト", "yaku", "pan cheese tomato", "toast", dict(k="pizza"), "パンにトマトとチーズをのせて焼きます。"),
    ("hamburg", "ハンバーグ", "yaku", "hikiniku tamanegi tamago", "patty", {}, "ひき肉をこねて、中までしっかり焼きます。"),
    ("gyoza", "ぎょうざ", "yaku", "komugiko hikiniku kyabetsu", "rounds", dict(k="gyoza", n=5), "小麦粉の皮で、肉とキャベツをつつんで焼きます。"),
    ("meuniere", "さけのムニエル", "yaku", "sake komugiko butter", "fish", dict(k="butter"), "魚に小麦粉をまぶして、バターで焼きます。"),
    ("sakemiso", "さけのみそ焼き", "yaku", "sake miso", "fish", dict(k="miso"), "みそをぬった魚を、こうばしく焼きます。"),
    ("gratin", "ポテトグラタン", "yaku", "jagaimo gyunyu cheese komugiko", "gratin", {}, "白いソースとチーズをかけて、こんがり焼きます。"),
    ("sweetpotato", "スイートポテト", "yaku", "satsumaimo butter satou", "rounds", dict(k="sweet", n=4), "つぶしたさつまいもを、形を作って焼きます。"),
    ("yakiringo", "焼きりんご", "yaku", "ringo butter satou", "yakiringo", {}, "りんごが、あまくやわらかくなります。"),
    ("tofuhamburg", "とうふハンバーグ", "yaku", "tofu hikiniku", "patty", dict(pale=1), "とうふ入りの、ふわふわのハンバーグ。"),
    ("yakiudon", "焼きうどん", "yaku", "udon kyabetsu hikiniku", "noodle", dict(dry=1), "うどんを、肉と野菜といっしょにいためます。"),
    ("doria", "ドリア", "yaku", "gohan gyunyu cheese", "gratin", dict(rice=1), "ごはんに白いソースとチーズをかけて焼きます。"),
    ("yakionigiri", "みそ焼きおにぎり", "yaku", "gohan miso", "onigiri", {}, "みそをぬったおにぎりを、こんがり焼きます。"),
    ("pizza", "ピザ", "yaku", "komugiko tomato cheese", "disc", dict(k="pizza"), "小麦粉の生地に、トマトとチーズをのせて焼きます。"),
    ("hourensoutamago", "ほうれんそうとたまごのいためもの", "yaku", "hourensou tamago butter", "itame", {}, "緑と黄色がきれいな、いためもの。"),
    # --- にる ---
    ("zousui", "たまごぞうすい", "niru", "gohan tamago", "soup", dict(liq="#f5e6b8", f=["rice", "egg", "negi"], bowl="#7c2d12"), "ごはんをにて、たまごでとじます。体があたたまります。"),
    ("misoshiru", "とうふのみそしる", "niru", "tofu miso", "soup", dict(liq="#c99a56", f=["tofu", "negi"], bowl="#7f1d1d"), "みそをといて、とうふを入れます。"),
    ("hourensoumiso", "ほうれんそうととうふのみそしる", "niru", "hourensou tofu miso", "soup", dict(liq="#c99a56", f=["tofu", "green"], bowl="#7f1d1d"), "緑の野菜を入れると、3色に近づきます。"),
    ("nikujaga", "肉じゃが", "niru", "jagaimo ninjin tamanegi hikiniku", "stew", dict(liq="#b9773a", items=["potato", "carrot", "onion", "meat"]), "いもがほくほくになるまで、にます。"),
    ("stew", "野菜のクリームシチュー", "niru", "jagaimo ninjin tamanegi gyunyu", "stew", dict(liq="#fff6dc", items=["potato", "carrot", "onion"]), "牛乳で、白くてまろやかなシチューに。"),
    ("potaufeu", "ポトフ", "niru", "jagaimo ninjin tamanegi toriniku", "stew", dict(liq="#f3dfa0", items=["potato", "carrot", "onion", "chicken"]), "大きく切った野菜と肉を、ことことにます。"),
    ("minestrone", "ミネストローネ", "niru", "tomato tamanegi kyabetsu ninjin", "soup", dict(liq="#e2572b", f=["veg", "green"], bowl="#f8fafc"), "野菜がたっぷりの、トマトのスープ。"),
    ("chickentomato", "チキンのトマトに", "niru", "toriniku tomato tamanegi", "stew", dict(liq="#d9482b", items=["chicken", "onion"]), "とり肉を、トマトでじっくりにます。"),
    ("tamagoudon", "たまごうどん", "niru", "udon tamago", "noodle", dict(soup="#e9cf8e", top="egg"), "あたたかいうどんに、ふわふわのたまご。"),
    ("misoudon", "みそにこみうどん", "niru", "udon miso toriniku", "noodle", dict(soup="#b9803f", top="chicken"), "みそ味のしるで、うどんをにこみます。"),
    ("oyakodon", "親子どん", "niru", "toriniku tamago tamanegi gohan", "don", {}, "とり肉とたまねぎをにて、たまごでとじ、ごはんにのせます。"),
    ("kabochani", "かぼちゃのにもの", "niru", "kabocha satou", "chunks", dict(k="kabocha"), "あまくて、ほくほくのにもの。"),
    ("potage", "かぼちゃのポタージュ", "niru", "kabocha gyunyu tamanegi", "soup", dict(liq="#f2a93b", f=["cream"], bowl="#f8fafc"), "にたかぼちゃをつぶして、牛乳でのばします。"),
    ("compote", "りんごのコンポート", "niru", "ringo satou", "chunks", dict(k="ringo"), "りんごをさとうでにた、あまいデザート。"),
    ("rollcabbage", "ロールキャベツ", "niru", "kyabetsu hikiniku tamanegi", "rollcabbage", {}, "肉のたねをキャベツでまいて、スープでにます。"),
    ("mabo", "マーボーどうふ風", "niru", "tofu hikiniku miso", "stew", dict(liq="#a8562a", items=["tofu", "mince"]), "とうふとひき肉を、みそ味でにます。"),
    ("chowder", "さけのミルクスープ", "niru", "sake gyunyu jagaimo", "soup", dict(liq="#fff6dc", f=["salmon", "potato"], bowl="#1e3a8a"), "魚といもを、牛乳でにたスープ。"),
    # --- あげる ---
    ("karaage", "からあげ", "ageru", "toriniku komugiko", "rounds", dict(k="karaage", n=5), "とり肉に粉をまぶして、カラッとあげます。"),
    ("chickenkatsu", "チキンカツ", "ageru", "toriniku komugiko tamago pan", "katsu", dict(c="#fff1e0"), "小麦粉・たまご・パン粉（パン）の順につけて、あげます。"),
    ("sakefry", "さけフライ", "ageru", "sake komugiko tamago pan", "katsu", dict(c="#fb9a6a"), "魚にころもをつけて、サクッとあげます。"),
    ("korokke", "コロッケ", "ageru", "jagaimo hikiniku tamanegi pan", "rounds", dict(k="korokke", n=3), "つぶしたいもと肉をまとめ、パン粉をつけてあげます。"),
    ("imoten", "さつまいもの天ぷら", "ageru", "satsumaimo komugiko", "rounds", dict(k="imoten", n=4), "小麦粉のころもで、いもがあまくなります。"),
    ("kakiage", "かきあげ", "ageru", "ninjin tamanegi komugiko", "rounds", dict(k="kakiage", n=3), "細く切った野菜を、まとめてあげます。"),
    ("donut", "ドーナツ", "ageru", "komugiko tamago gyunyu satou", "rounds", dict(k="donut", n=3), "あまい生地を、わの形にしてあげます。"),
    ("daigakuimo", "大学いも", "ageru", "satsumaimo satou", "rounds", dict(k="daigaku", n=6), "あげたさつまいもに、さとうのみつをからめます。"),
    ("agepan", "あげパン", "ageru", "pan satou", "agepan", {}, "あげたパンに、さとうをまぶします。"),
    # --- むす ---
    ("purin", "プリン", "musu", "tamago gyunyu satou", "pudding", {}, "たまごが熱で固まる力を使った、おやつです。"),
    ("chawanmushi", "茶わんむし", "musu", "tamago toriniku", "chawan", {}, "たまごのしるを、器ごとむして固めます。"),
    ("mushipan", "むしパン", "musu", "komugiko gyunyu satou", "cupcake", dict(c="#fff3c4", mushi=1), "湯気の熱で、ふっくらふくらみます。"),
    ("onimanju", "おにまんじゅう", "musu", "komugiko satsumaimo satou", "rounds", dict(k="manju", n=4), "角切りのさつまいもが入った、むしがし。"),
    ("jagabutter", "じゃがバター", "musu", "jagaimo butter", "jagabutter", {}, "むしたいもに、バターをのせます。"),
    ("shumai", "しゅうまい", "musu", "komugiko hikiniku tamanegi", "rounds", dict(k="shumai", n=6), "肉とたまねぎを皮でつつんで、むします。"),
    ("nikuman", "肉まん", "musu", "komugiko hikiniku kyabetsu", "rounds", dict(k="nikuman", n=3), "ぎょうざと同じ材料でも、むすと肉まんに。"),
    ("mushidori", "むしどりと野菜", "musu", "toriniku kyabetsu ninjin", "sliced", {}, "むすと、とり肉がしっとりします。"),
    # --- まぜる ---
    ("bananamilk", "バナナミルク", "mazeru", "banana gyunyu", "drink", dict(c="#fbe9a6"), "バナナをつぶして、牛乳とよくまぜます。"),
    ("mixjuice", "ミックスジュース", "mazeru", "ringo banana gyunyu", "drink", dict(c="#fde7c2", mix=1), "くだものと牛乳をまぜた、のみもの。"),
    ("salad", "野菜サラダ", "mazeru", "kyabetsu tomato ninjin", "salad", {}, "生の野菜を切って、まぜます。"),
    ("tkg", "たまごかけごはん", "mazeru", "gohan tamago", "tkg", {}, "あたたかいごはんに、生たまごをまぜます。"),
    ("tofusalad", "とうふサラダ", "mazeru", "tofu tomato kyabetsu", "salad", dict(k="tofu"), "とうふをのせると、赤のなかまがふえます。"),
    ("ringosalad", "りんごとキャベツのサラダ", "mazeru", "ringo kyabetsu ninjin", "salad", dict(k="ringo"), "りんごのあまさが合う、シャキシャキのサラダ。"),
    # --- そのまま ---
    ("sandwich", "サンドイッチ", "sonomama", "pan cheese tomato", "sandwich", {}, "パンにチーズとトマトをはさみます。"),
    ("fruit", "フルーツもりあわせ", "sonomama", "ringo banana", "fruit", {}, "切って、お皿にならべます。"),
    ("caprese", "トマトとチーズのもりあわせ", "sonomama", "tomato cheese", "caprese", {}, "赤と黄色を、かわりばんこにならべます。"),
]
NOTE_R = dict(
    tkg="生のたまごを食べるときは、賞味期限の中のものを使います。心配なときや、体の調子がよくないときは、しっかり火を通しましょう。",
    hamburg="ひき肉の料理は、中心までしっかり火を通します。",
    tofuhamburg="ひき肉の料理は、中心までしっかり火を通します。",
    karaage="とり肉は、中心が白っぽくなるまで、しっかり火を通します。",
    chawanmushi="とり肉は、中心が白っぽくなるまで、しっかり火を通します。",
    mushidori="とり肉は、中心が白っぽくなるまで、しっかり火を通します。",
)
RECIPES = [dict(id=a, n=b, m=c, i=d.split(), d=[e, f], t=g, note=NOTE_R.get(a, "")) for a, b, c, d, e, f, g in _R]

K = dict(OIL_G=OIL["g"], OIL=dict(n=OIL["n"], k=OIL["k"], p=OIL["p"], f=OIL["f"], c=OIL["c"]), MIN=2, MAX=4, AMT=[0.5, 1, 1.5, 2])
# 温度のものさし（⑤）。数字は参考資料のもの
TEMPS = [
    dict(id="white", n="たまごの白身が固まる", a=58, b=80, col="#e2e8f0"),
    dict(id="yolk", n="たまごの黄身が固まる", a=65, b=70, col="#fbbf24"),
    dict(id="starch", n="でんぷんがやわらかくなりはじめる（糊化）", s="でんぷんがやわらかくなりはじめる", a=60, b=100, col="#fde68a"),
    dict(id="meat", n="肉の中心を75℃で1分以上（食中毒をふせぐめやす）", s="肉は中心を75℃で1分以上", a=75, b=100, col="#fca5a5"),
    dict(id="rice", n="ごはんのしんまで糊化（98℃以上で約20分）", s="ごはん：98℃以上で約20分", a=98, b=100, col="#fdba74"),
]
CFG = dict(ings=[{k: v for k, v in i.items() if k not in ("fn", "no")} for i in ING], methods=METHODS, recipes=RECIPES, k=K, temps=TEMPS,
           cols={k: dict(n=v[0], role=v[1], c=v[2]) for k, v in COL.items()})

HOT = {m["id"]: m["hot"] for m in METHODS}


def key(ids, m): return "+".join(sorted(ids)) + "@" + m


def nutri(ids, m, amt=None):
    amt = amt or {}
    t = dict(k=0.0, p=0.0, f=0.0, c=0.0, g=0.0)
    for i in ids:
        g = II[i]["g"] * amt.get(i, 1)
        t["g"] += g
        for x in "kpfc": t[x] += II[i][x] * g / 100
    if m == "ageru":
        t["g"] += OIL["g"]
        for x in "kpfc": t[x] += OIL[x] * OIL["g"] / 100
    r1 = lambda v: math.floor(v * 10 + 0.5) / 10   # JS の Math.round と同じ丸め方（四捨五入）
    return dict(kcal=math.floor(t["k"] + 0.5), protein=r1(t["p"]), fat=r1(t["f"]), carb=r1(t["c"]), grams=math.floor(t["g"] + 0.5))


def check():
    """全レシピが作れること（到達できる・重複なし）を総当たりで確かめる。"""
    assert len(RECIPES) >= 40, len(RECIPES)
    assert 18 <= len(ING) <= 26
    ids = [r["id"] for r in RECIPES]; names = [r["n"] for r in RECIPES]
    assert len(set(ids)) == len(ids), "レシピidの重複"
    assert len(set(names)) == len(names), "料理名の重複"
    rmap = {}
    for r in RECIPES:
        assert K["MIN"] <= len(r["i"]) <= K["MAX"], r["id"]
        assert len(set(r["i"])) == len(r["i"]), r["id"]
        assert all(i in II for i in r["i"]), r["id"]
        assert r["m"] in MI, r["id"]
        if not HOT[r["m"]]:
            assert all(II[i]["raw"] == 0 for i in r["i"]), f"火を使わないレシピに、火を通す材料があります: {r['id']}"
        k = key(r["i"], r["m"])
        assert k not in rmap, f"同じ組み合わせのレシピが2つあります: {r['id']} / {rmap[k]['id']}"
        rmap[k] = r
    hit = {r["id"]: 0 for r in RECIPES}; total = nazo = unsafe = 0
    for n in range(K["MIN"], K["MAX"] + 1):
        for comb in itertools.combinations([i["id"] for i in ING], n):
            for m in MI:
                total += 1
                if not HOT[m] and any(II[i]["raw"] for i in comb): unsafe += 1; continue
                r = rmap.get(key(comb, m))
                if r: hit[r["id"]] += 1
                else: nazo += 1
    bad = [k for k, v in hit.items() if v != 1]
    assert not bad, f"作れない・重複するレシピ: {bad}"
    used = {i for r in RECIPES for i in r["i"]}
    assert used == set(II), f"どのレシピにも出てこない材料: {set(II) - used}"
    return dict(total=total, recipes=len(RECIPES), nazo=nazo, unsafe=unsafe)


NREC = len(RECIPES)
TITLE = f"料理の組み合わせシミュレーター｜材料と調理法をえらんで{NREC}種類の料理を作る・栄養と赤黄緑もわかる｜シミュラボ"
DESC = (f"たまご・ごはん・小麦粉・牛乳・肉・魚・野菜など{len(ING)}種類の材料から2〜4つをえらび、焼く・にる・あげる・むす・まぜる・そのままの調理法をえらぶと、料理ができあがるシミュレーター。"
        f"レシピは{NREC}種類で、見つけた料理は図鑑にたまります。エネルギー・たんぱく質・脂質・炭水化物（日本食品標準成分表の値から計算）と、赤・黄・緑の3色食品群もわかります。")
OG_T = "料理の組み合わせシミュレーター"
OG_D = f"たまご＋ごはんを焼くと？ にると？ 材料と調理法の組み合わせで、{NREC}種類の料理を見つけよう。栄養と赤・黄・緑もわかる。"
H1 = "料理の組み合わせ<br>シミュレーター"
LEAD = ("同じ「たまごとごはん」でも、焼けばチャーハン、にればぞうすい。材料と調理法の組み合わせで、できる料理は変わります。"
        f"{len(ING)}種類の材料から2〜4つをえらんで、{NREC}種類の料理を見つけましょう。")
NOTE = (f"💌 このシミュレーターは、「{REQ}」というリクエストにこたえて作りました。"
        "栄養の数字は、文部科学省「日本食品標準成分表（八訂）増補2023年」の100gあたりの値から計算しています。"
        "1回に使う量（g）や、どの組み合わせでどの料理になるかは、このページで決めた設定（めやす）です（くわしくは下の解説と参考資料）。")


def ing_table():
    rows = ""
    for i in ING:
        cn, _, cc = COL[i["col"]]
        rows += (f'<tr><td><b>{i["n"]}</b></td><td><span style="color:{cc}">●</span> {cn}</td><td>{i["g"]}g<br><small>{i["unit"]}</small></td>'
                 f'<td>{i["k"]}</td><td>{i["p"]:g}</td><td>{i["f"]:g}</td><td>{i["c"]:g}</td>'
                 f'<td><a href="{food_url(i["no"])}" target="_blank" rel="noopener">{i["no"]} {i["fn"]}</a></td></tr>')
    rows += (f'<tr><td><b>{OIL["n"]}</b></td><td><span style="color:{COL["y"][2]}">●</span> 黄</td><td>{OIL["g"]}g<br><small>「あげる」のときだけ</small></td>'
             f'<td>{OIL["k"]}</td><td>{OIL["p"]:g}</td><td>{OIL["f"]:g}</td><td>{OIL["c"]:g}</td>'
             f'<td><a href="{food_url(OIL["no"])}" target="_blank" rel="noopener">{OIL["no"]} {OIL["fn"]}</a></td></tr>')
    return ('<div class="tbl-scroll"><table><thead><tr><th>材料</th><th>色</th><th>1回に使う量<br>（設定・めやす）</th><th>エネルギー<br>kcal</th><th>たんぱく質<br>g</th><th>脂質<br>g</th><th>炭水化物<br>g</th>'
            '<th>成分表の食品番号と食品名</th></tr></thead>' f'<tbody>{rows}</tbody></table></div>')


def recipe_table():
    rows = ""
    for r in RECIPES:
        nu = nutri(r["i"], r["m"])
        cols = "".join(f'<span style="color:{COL[c][2]}">●</span>' for c in "ryg" if any(II[i]["col"] == c for i in r["i"]))
        rows += (f'<tr><td><b>{r["n"]}</b></td><td>{"＋".join(II[i]["n"] for i in r["i"])}</td><td>{MI[r["m"]]["n"]}</td>'
                 f'<td>{nu["kcal"]}</td><td>{nu["protein"]:g}</td><td>{nu["fat"]:g}</td><td>{nu["carb"]:g}</td><td>{cols}</td></tr>')
    return ('<div class="tbl-scroll"><table><thead><tr><th>料理</th><th>材料</th><th>調理法</th><th>エネルギー<br>kcal</th><th>たんぱく質<br>g</th><th>脂質<br>g</th><th>炭水化物<br>g</th><th>色</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def col_list(c): return "・".join(i["n"] for i in ING if i["col"] == c)


FAQ = [
    ("同じ材料でも、調理法で料理が変わるのはなぜですか？",
     "熱の伝え方がちがうからです。焼くと、表面が高い温度になって水分がとび、こげ茶色とこうばしいかおりがつきます。にると、水の中でじっくり熱が伝わり、でんぷんがやわらかくなります。"
     "あげると、熱い油で表面がカリッとします。むすと、湯気の熱でしっとり仕上がります。このページでは、たまごとごはんを「焼く」とチャーハン、「にる」とぞうすい、「まぜる」とたまごかけごはんになります。"),
    ("赤・黄・緑とは、何ですか？",
     "食べものを、体の中でのおもなはたらきで3つのグループに分けたもので、「3色食品群」といいます。赤は体をつくるもとになる食品（肉・魚・たまご・牛乳・豆など）、"
     "黄はエネルギーのもとになる食品（米・パン・めん・いも・油・さとうなど）、緑は体の調子を整えるもとになる食品（野菜・くだもの・きのこなど）です。3つの色がそろうように組み合わせると、栄養のバランスがよくなります。"),
    ("栄養の数字は、どうやって計算していますか？",
     "文部科学省の「日本食品標準成分表（八訂）増補2023年」にのっている、食べられる部分100gあたりのエネルギー・たんぱく質・脂質・炭水化物に、えらんだ材料の重さをかけて、たし合わせています。"
     "たとえば、たまご50g（エネルギーは100gあたり142kcal）なら、142×50÷100＝71kcalです。1回に使う量（g）は、このページで決めた設定（めやす）です。"),
    ("あげものは、なぜエネルギーが高くなるのですか？",
     "材料が、あげ油をすうからです。油は100gあたり886kcal（調合油）と、エネルギーがとても高い食品です。このページでは「あげる」をえらぶと、すった油を10gぶん（設定・めやす）足して計算しています。"
     "本当にすう油の量は、材料やころも、あげ方で変わります。"),
    ("「なぞの料理」になったら、どうすればいいですか？",
     "このページのレシピにない組み合わせだと、「なぞの料理」になります。下に、近いレシピのヒント（ぬく材料・足す材料・調理法）が出るので、少しずつ変えてためしてみてください。"
     "図鑑の「？」をタップしても、材料の数・調理法・色のヒントが見られます。"),
    ("生の肉や魚をえらんで「まぜる」「そのまま」にすると、どうなりますか？",
     "料理は作れず、「火を通そう」という注意が出ます。生の肉には、食中毒の原因になる菌がついていることがあるため、中心までしっかり火を通して食べます（めやすは、中心の温度が75℃で1分以上）。"
     "このページでは、魚（さけ）、小麦粉、じゃがいも、さつまいも、かぼちゃ、ほうれんそうも、火を通して食べる材料にしています。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "栄養の数字は成分表の値を使っていますが、材料の重さは設定（めやす）で、調理で水分がぬけたり、にじるに栄養がとけ出したりする変化は入れていません。しお・しょうゆ・だしなどの調味料も入れていません。"
     "どの組み合わせでどの料理になるかも、このページで決めたものです。じっさいの料理は、分量や手順でおいしさが変わります。作るときは、レシピの本を見て、大人といっしょに作りましょう。"),
]
REL = [("gohan-cal", "🍚", "ご飯のカロリー計算（茶わん1ぱいは何kcal？）"), ("shokuzai-omosa", "⚖️", "食材の重さのめやす（たまご1個は何グラム？）"),
       ("tamago-size", "🥚", "たまごのサイズと重さ"), ("joutai-henka", "🧊", "状態変化のシミュレーター（固体・液体・気体）"),
       ("shokumotsu-rensa", "🦊", "食物連鎖のピラミッド シミュレーター"), ("shokubutsu-mizuyari", "🪴", "いろいろな植物の水やりシミュレーター")]

QUIZ = [
    ("問1　たまご・肉・魚・とうふ・牛乳は、赤・黄・緑のどれ？", "<b>赤</b>。体（きん肉・ほね・血など）をつくるもとになる食品です。"),
    ("問2　ごはん・パン・いも・さとう・バターは、赤・黄・緑のどれ？", "<b>黄</b>。体を動かしたり、体温をたもったりするエネルギーのもとになる食品です。"),
    ("問3　たまごの白身と黄身、低い温度で先に固まりきるのはどっち？", "<b>黄身</b>。黄身は65〜70℃で固まり、白身は58℃から固まりはじめて、80℃でしっかり固まります。このちがいを使ったのが、温泉たまごです。"),
    ("問4　焼いたパンや肉が、こげ茶色になるのはなぜ？", "<b>糖とアミノ酸などが、熱で反応するから</b>（メイラード反応）。色といっしょに、こうばしいかおりも生まれます。"),
    ("問5　生のとり肉やひき肉は、どうやって食べる？", "<b>中心までしっかり火を通してから食べる</b>。めやすは、中心の温度が75℃で1分以上です。肉じるがとうめいになり、中心が白っぽくなったかをたしかめます。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ</h2>
<ul>
<li><b>① 材料をえらぶ</b>：{len(ING)}種類の中から、2〜4つをえらびます。えらんだ材料は、−と＋で量を変えられます（半分・ふつう・1.5倍・2倍）。</li>
<li><b>② 調理法をえらぶ</b>：焼く・にる・あげる・むす・まぜる・そのまま、の6つです。</li>
<li><b>「作る！」をおす</b>：台所の絵で、材料がフライパンやなべに入り、調理が進んで、料理ができあがります。絵をタップすると、とちゅうを飛ばせます。</li>
<li><b>③ 栄養と3色</b>：できた料理のエネルギー（kcal）・たんぱく質・脂質・炭水化物と、赤・黄・緑のどれがそろったかが出ます。</li>
<li><b>④ 料理図鑑</b>：見つけた料理がたまります（この端末の中に保存されます）。レシピは全部で{NREC}種類です。</li>
<li><b>なぞの料理</b>：レシピにない組み合わせは「なぞの料理」になり、近いレシピのヒントが出ます。</li>
<li><b>⑤ 温度のものさし</b>：たまごが固まる温度、でんぷんがやわらかくなる温度、肉に火を通すめやすを、温度を動かしてたしかめられます。</li>
</ul>

<h2>赤・黄・緑の「3色食品群」</h2>
<p>食べものは、体の中でのおもなはたらきで、3つのグループに分けることができます。農林水産省の「実践食育ナビ」では、次のように説明されています。</p>
<ul>
<li><b><span style="color:{COL['r'][2]}">●</span> 赤：体をつくるもとになる</b>…肉、魚、卵、牛乳・乳製品、豆など</li>
<li><b><span style="color:{COL['y'][2]}">●</span> 黄：エネルギーのもとになる</b>…米、パン、めん類、いも類、油、砂糖など</li>
<li><b><span style="color:{COL['g'][2]}">●</span> 緑：体の調子を整えるもとになる</b>…野菜、果物、きのこ類など</li>
</ul>
<p>このページの材料は、次のように分けています。</p>
<ul>
<li><b>赤</b>：{col_list('r')}</li>
<li><b>黄</b>：{col_list('y')}</li>
<li><b>緑</b>：{col_list('g')}</li>
</ul>
<p>みそは大豆から作るので「赤」に、バターは脂質がほとんどなので「黄」に入れました（この2つの分け方は、このページで決めたものです）。じゃがいもやさつまいもは野菜売り場にありますが、でんぷんが多いので「黄」のなかまです。</p>
<p>1つの料理で3色がそろわなくても、だいじょうぶです。ごはん（黄）に、みそしる（赤）と野菜のおかず（緑）を合わせるように、<b>1回の食事全体で3色をそろえる</b>と考えます。</p>

<h2>調理法で、何が起きる？</h2>
<h3>焼く：こげ茶色とこうばしいかおり</h3>
<p>パンや肉、たまねぎを焼いたりいためたりすると、こげ茶色になって、いいかおりがします。これは、材料にふくまれる糖と、アミノ酸やたんぱく質が熱で反応して、茶色い物質ができるためです。この反応を<b>メイラード反応</b>といいます。みそやしょうゆの色も、同じ反応でできたものです。さとうだけを熱したときに茶色くなるのは「カラメル化」という、にているけれど別の反応です。</p>
<h3>にる：でんぷんが、水と熱でやわらかくなる</h3>
<p>米やいも、小麦粉には、でんぷんがたくさんふくまれています。でんぷんは、水といっしょに熱すると、やわらかく、消化しやすいすがたに変わります。これを<b>糊化（こか）</b>といいます。農林水産省の資料によると、米のでんぷんの糊化は60℃付近から始まり、米つぶのしんまで完全に糊化させるには、98℃以上で約20分間、熱する必要があります。かたい生の米が、たくとやわらかいごはんになるのは、このためです。</p>
<h3>たまごが固まる温度</h3>
<p>たまごは、熱すると固まります。農林水産省の広報誌によると、<b>白身は58℃から80℃にかけて固まり、黄身は65℃から70℃で固まります</b>。65〜70℃くらいのお湯にしばらく入れておくと、黄身は固まるのに、白身は固まりきらずにとろとろのまま。これが温泉たまごです。プリンや茶わんむしも、たまごが熱で固まる性質を使った料理です。</p>
<h3>あげる・むす</h3>
<p>油は、水がふっとうする100℃よりもずっと高い温度になります。その中に材料を入れると、表面の水分がとんで、カリッとします。材料が油をすうので、エネルギーは高くなります。</p>
<p>むす料理は、ふっとうしたお湯から出る湯気（水蒸気）の熱を使います。こげることがなく、しっとり仕上がります。このページでは、同じ「小麦粉・ひき肉・キャベツ」でも、焼くとぎょうざ、むすと肉まんになります。</p>

<h2>安全のために</h2>
<ul>
<li><b>肉は、中心までしっかり火を通す</b>：生の肉や、火の通りが足りない肉には、食中毒の原因になる菌がついていることがあります。厚生労働省は、<b>中心の温度が75℃で1分間以上</b>熱することが大切で、肉じるがとうめいになって、中心の色が白っぽく変わったことをめやすにするよう、よびかけています。とくに、子ども・お年より・体の弱っている人は、重い症状になりやすいので注意が必要です。</li>
<li><b>生の肉をさわった手・はし・まな板</b>：そのままほかの食べものにさわらないで、よくあらいます。</li>
<li><b>生のたまご</b>：たまごの賞味期限は、生で食べられる期限をしめしています。期限をすぎたものや、心配なとき、体の調子がよくないときは、しっかり火を通して食べます。</li>
<li><b>食物アレルギー</b>：このページの材料のうち、<b>卵・乳（牛乳・バター・チーズ）・小麦（小麦粉・食パン・うどん）</b>は、食品の表示が義務づけられている「特定原材料」です。さけ・大豆（とうふ・みそ）・鶏肉・豚肉・バナナ・りんごも、表示がすすめられています。食パンやうどんなど、売っている食品には、ほかの材料が入っていることもあります。食物アレルギーのある人は、原材料の表示をたしかめ、おうちの人やお医者さんと決めたやくそくを守ってください。</li>
<li><b>火やほうちょうを使うとき</b>：かならず大人といっしょに。あげものは、熱い油がはねるので、とくに気をつけます。</li>
</ul>

<h2>学校の勉強とのつながり</h2>
<ul>
<li><b>小5・小6 家庭科「調理の基礎」</b>：ゆでる・いためる調理や、ごはんとみそしるの作り方を学びます。</li>
<li><b>小5・小6 家庭科「栄養を考えた食事」</b>：五大栄養素（炭水化物・脂質・たんぱく質・無機質・ビタミン）と、食品を「エネルギーのもとになる」「体をつくるもとになる」「体の調子を整えるもとになる」の3つのグループに分けることを学び、1食分のこんだてを考えます。</li>
<li><b>小4 理科「金属、水、空気と温度」</b>：水は熱するとふっとうして、水蒸気になります。むす料理は、この水蒸気の熱を使います。</li>
<li><b>給食</b>：こんだて表に、赤・黄・緑の分け方がのっている学校もあります。今日の給食が何色か、見てみましょう。</li>
</ul>

<h2>たしかめクイズ</h2>
<div class="rk-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>材料の栄養（100gあたり）と、1回に使う量</h2>
<p>エネルギー・たんぱく質・脂質・炭水化物は、文部科学省「日本食品標準成分表（八訂）増補2023年」の、食べられる部分<b>100gあたり</b>の値です（食品成分データベースで確認）。<b>「1回に使う量」は、このページで決めた設定（めやす）</b>で、成分表の数字ではありません。</p>
{ing_table()}
<p>ごはん・うどん・食パン・とうふ・みそは、そのまま食べられるすがた（たいたごはん、ゆでたうどん）の値です。肉・魚・野菜・いもは、生の値を使っています。</p>

<h2>レシピの一覧（答え）</h2>
<p>自分で見つけたい人は、開かないでください。エネルギーなどは、すべての材料を「ふつう」の量にしたときの計算です。</p>
<details class="rk-ans"><summary>全{NREC}種類のレシピを見る（ネタバレ）</summary>
{recipe_table()}
</details>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>どの組み合わせでどの料理になるかは、このページで決めたものです。本当の料理には、ほかの材料や調味料（しお・しょうゆ・だし・油など）も使います。</li>
<li>栄養は、材料の値をそのままたし合わせています。調理で水分がぬけて軽くなること、にじるやゆで水に栄養がとけ出すこと、焼くときに使う油は入れていません。</li>
<li>調味料（しお・しょうゆ・ケチャップ・ソースなど）の栄養や食塩は入れていません。</li>
<li>「あげる」では、すった油を{OIL['g']}gぶん足しています。この量は設定（めやす）で、本当は材料やころもで変わります。</li>
<li>ビタミンや無機質（カルシウム・鉄など）、食物せんいは表示していません。緑のなかまは、エネルギーは少なくても、これらを多くふくみます。</li>
<li>調理にかかる時間や、火かげんは入れていません。料理の絵は、ふんいきを伝えるための表現です。</li>
</ul>

<h2>まとめ：組み合わせを考えるのが、料理のおもしろさ</h2>
<p>材料が同じでも、調理法を変えると別の料理になります。材料を1つ足すだけで、色がそろって栄養のバランスがよくなることもあります。図鑑をうめながら、「この料理に緑を足すなら何がいいかな」と考えてみてください。おうちで料理をするときは、大人といっしょに、安全に楽しみましょう。</p>
"""

REFS = [
    f'文部科学省「日本食品標準成分表（八訂）増補2023年」 <a href="{U["seibun"]}" target="_blank" rel="noopener">{U["seibun"]}</a> ／ 文部科学省「食品成分データベース」 <a href="{U["db"]}" target="_blank" rel="noopener">{U["db"]}</a> （材料{len(ING)}種類と調合油の、可食部100gあたりのエネルギー・たんぱく質・脂質・炭水化物。食品番号ごとのページは、上の表のリンクから。2026年12月17日に確認）',
    f'農林水産省「実践食育ナビ：食事バランスガイドとは（食品の分類）」 <a href="{U["navi"]}" target="_blank" rel="noopener">{U["navi"]}</a> （三色食品群：赤＝体をつくるもとになる〈肉、魚、卵、牛乳・乳製品、豆など〉、黄＝エネルギーのもとになる〈米、パン、めん類、いも類、油、砂糖など〉、緑＝体の調子を整えるもとになる〈野菜、果物、きのこ類など〉）',
    f'文部科学省「小学校学習指導要領（平成29年告示）解説 家庭編」 <a href="{U["katei"]}" target="_blank" rel="noopener">{U["katei"]}</a> （B 衣食住の生活：調理の基礎〈ゆでたり、いためたりする調理、米飯及びみそ汁の調理〉、栄養を考えた食事〈五大栄養素、食品の3つのグループ、1食分の献立〉）',
    f'農林水産省 広報誌「aff（あふ）」2018年9月号 <a href="{U["egg"]}" target="_blank" rel="noopener">{U["egg"]}</a> （卵白は58度から80度にかけて凝固し、卵黄は65度から70度で凝固する。この差を利用したのが温泉卵）',
    f'農林水産省 広報誌「aff」2024年4月号 特集「疑問解消！ たまごのヒミツQ&A」 <a href="{U["eggqa"]}" target="_blank" rel="noopener">{U["eggqa"]}</a> （たまごの賞味期限は生食できる期限。不安な方や体調の悪い方は、十分に加熱調理を）',
    f'農林水産省「米の調理特性」 <a href="{U["kome"]}" target="_blank" rel="noopener">{U["kome"]}</a> （60℃付近になるとでんぷんの糊化が始まる。米粒中心部まで完全に糊化させるには、98℃以上で約20分間の加熱が必要。十分糊化した飯は消化吸収しやすい）',
    f'厚生労働省「食中毒予防：お肉はよく加熱して食べよう」 <a href="{U["niku"]}" target="_blank" rel="noopener">{U["niku"]}</a> （中心温度75℃で1分間以上の加熱。肉汁が透明になり、中心部の色が白っぽく変化したことを目安に。小児・高齢者などは重症化しやすい）',
    f'厚生労働省「カンピロバクター食中毒予防について（Q&A）」 <a href="{U["campy"]}" target="_blank" rel="noopener">{U["campy"]}</a> （生や加熱不十分な鶏肉料理をさける。食肉は中心部を75℃以上で1分間以上加熱）',
    f'消費者庁「食物アレルギー表示に関する情報」 <a href="{U["allergy"]}" target="_blank" rel="noopener">{U["allergy"]}</a> （表示が義務の特定原材料〈卵・乳・小麦など〉と、表示が推奨される特定原材料に準ずるもの〈さけ・大豆・鶏肉・豚肉・バナナ・りんごなど〉）',
    f'ウィキペディア日本語版「メイラード反応」 <a href="{U["maillard"]}" target="_blank" rel="noopener">{U["maillard"]}</a> （還元糖とアミノ化合物を加熱したときなどに見られる、褐色物質を生み出す反応。肉を焼いたとき、たまねぎをいためたとき、みそやしょうゆの色。カラメル化は別の反応）',
    f"1回に使う材料の量（g）、あげ油の量（{OIL['g']}g）、どの組み合わせでどの料理になるか（レシピ{NREC}種類）、みそを赤・バターを黄とした分け方は、このページで決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.rk-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.rk-h:first-child{margin-top:0}
.rk-cv{display:block;width:100%;border-radius:14px;border:1px solid #fed7aa;background:#fff7ed;touch-action:manipulation}
#rkCv{aspect-ratio:16/10;cursor:pointer}
#rkTemp{aspect-ratio:16/7}
.rk-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.rk-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.rk-ctrl .btn{width:auto;padding:11px 18px;min-height:44px}
.rk-ctrl .btn[disabled]{opacity:.45;cursor:not-allowed}
.rk-ings{display:grid;grid-template-columns:repeat(auto-fill,minmax(84px,1fr));gap:6px;margin-top:8px}
.rk-ings button{position:relative;display:flex;flex-direction:column;align-items:center;gap:2px;border:1.5px solid var(--line);background:#fff;border-radius:12px;padding:6px 2px 6px;font:inherit;font-size:12px;font-weight:800;cursor:pointer;color:var(--ink);min-height:74px;min-width:0;line-height:1.25}
.rk-ings button canvas{width:40px;height:40px;display:block}
.rk-ings button i{position:absolute;top:5px;left:6px;width:9px;height:9px;border-radius:50%}
.rk-ings button.on{background:#ffedd5;border-color:#ea580c;color:#7c2d12;box-shadow:inset 0 0 0 1.5px #ea580c}
.rk-ings button span{overflow-wrap:anywhere;text-align:center;letter-spacing:0}
.rk-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.rk-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:42px}
.rk-chips button.on{background:#ffedd5;border-color:#ea580c;color:#7c2d12}
.rk-tray{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px;margin-top:8px}
.rk-tray div{display:flex;align-items:center;gap:6px;border:1px solid var(--line);border-radius:12px;padding:6px 8px;background:#fffbf5;min-width:0}
.rk-tray b{flex:1 1 auto;min-width:0;font-size:13px;overflow-wrap:anywhere;line-height:1.3}
.rk-tray b small{display:block;font-weight:700;color:var(--ink-2);font-size:11.5px}
.rk-tray button{flex:0 0 auto;width:34px;height:34px;border-radius:50%;border:1.5px solid var(--line);background:#fff;font:inherit;font-size:17px;font-weight:800;cursor:pointer;color:var(--ink);padding:0;line-height:1}
.rk-tray button[disabled]{opacity:.35;cursor:default}
.rk-empty{font-size:13px;color:var(--ink-2);background:#f8fafc;border:1px dashed var(--line);border-radius:12px;padding:12px;text-align:center;margin-top:8px}
.rk-res{border:1.5px solid #fed7aa;border-radius:14px;padding:12px 14px 14px;margin-top:12px;background:#fffbf5}
.rk-res h3{margin:0 0 4px;font-size:19px;line-height:1.4;color:#7c2d12}
.rk-res p{margin:4px 0;font-size:13.5px;line-height:1.75}
.rk-res .rk-warn{background:#fee2e2;border-radius:10px;padding:8px 11px;font-weight:700;color:#7f1d1d}
.rk-res .rk-sci{background:#fef3c7;border-radius:10px;padding:8px 11px}
.rk-res .rk-al{background:#f1f5f9;border-radius:10px;padding:8px 11px;font-size:12.5px}
.rk-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:10px}
.rk-sum div{background:#ffedd5;border-radius:12px;padding:9px 6px;text-align:center;min-width:0}
.rk-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.rk-sum b{display:block;font-size:19px;color:#7c2d12;font-variant-numeric:tabular-nums;line-height:1.35;overflow-wrap:anywhere}
.rk-sum small{display:block;font-size:11px;color:var(--ink-2)}
.rk-col{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:10px}
.rk-col div{border-radius:12px;padding:8px 6px;text-align:center;border:2px solid var(--line);background:#f8fafc;color:#94a3b8;min-width:0;font-size:11.5px;line-height:1.45}
.rk-col div b{display:block;font-size:15px}
.rk-col div em{display:block;font-style:normal;font-weight:700;overflow-wrap:anywhere}
.rk-col .on.r{background:#fee2e2;border-color:#ef4444;color:#7f1d1d}
.rk-col .on.y{background:#fef3c7;border-color:#f59e0b;color:#78350f}
.rk-col .on.g{background:#dcfce7;border-color:#22c55e;color:#14532d}
.rk-tbl{overflow-x:auto;margin-top:10px}
.rk-tbl table{width:100%;border-collapse:collapse;font-size:12.5px;min-width:430px}
.rk-tbl th,.rk-tbl td{border:1px solid var(--line);padding:5px 7px;text-align:right;font-variant-numeric:tabular-nums}
.rk-tbl th:first-child,.rk-tbl td:first-child{text-align:left}
.rk-tbl th{background:#fff7ed}
.rk-zk{display:grid;grid-template-columns:repeat(auto-fill,minmax(92px,1fr));gap:6px;margin-top:10px}
.rk-zk button{display:flex;flex-direction:column;align-items:center;gap:2px;border:1px solid var(--line);background:#f8fafc;border-radius:12px;padding:6px 3px;font:inherit;font-size:11.5px;font-weight:700;cursor:pointer;color:#94a3b8;min-width:0;min-height:86px;line-height:1.3}
.rk-zk button canvas{width:64px;height:46px;display:block}
.rk-zk button.got{background:#fff;color:var(--ink);border-color:#fdba74}
.rk-zk button span{overflow-wrap:anywhere;text-align:center}
.rk-prog{height:12px;border-radius:999px;background:#f1f5f9;overflow:hidden;margin-top:6px}
.rk-prog i{display:block;height:100%;background:linear-gradient(90deg,#fb923c,#ea580c);border-radius:999px;width:0}
.rk-note{font-size:13.5px;color:var(--ink);background:#ffedd5;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700}
.rk-slider{margin-top:10px}
.rk-slider label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:14px;margin-bottom:4px}
.rk-slider label b{font-size:20px;color:#c2410c;font-variant-numeric:tabular-nums}
.rk-slider input[type=range]{width:100%;height:34px;accent-color:#ea580c}
.rk-cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:10px}
.rk-cards div{background:#f8fafc;border:1px solid var(--line);border-radius:12px;padding:10px 12px;font-size:13px;line-height:1.65;min-width:0}
.rk-cards b{display:block;color:#7c2d12;font-size:14px}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:640px}
.rk-quiz details,.rk-ans{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.rk-quiz summary,.rk-ans summary{cursor:pointer;font-weight:700}
.rk-quiz p{margin:8px 0 2px}
@media (max-width:760px){.rk-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#rkCv{aspect-ratio:1/1}#rkTemp{aspect-ratio:5/6}.rk-cards{grid-template-columns:1fr}.rk-ings{grid-template-columns:repeat(4,minmax(0,1fr))}.rk-ings button{font-size:10.5px;letter-spacing:0}.rk-zk{grid-template-columns:repeat(3,minmax(0,1fr))}.rk-ctrl .btn{padding:11px 14px}.rk-tray{grid-template-columns:1fr}.rk-chips button{padding:8px 11px}}
@media (prefers-reduced-motion:reduce){.rk-prog i{transition:none}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="rk-h">① 材料を2〜4つえらぶ</h2>
    <p class="rk-hint" style="margin-top:0">左上の丸は、<b style="color:#ef4444">赤</b>（体をつくる）・<b style="color:#d97706">黄</b>（エネルギーになる）・<b style="color:#16a34a">緑</b>（体の調子を整える）の色です。</p>
    <div class="rk-ings" id="rkIngs"></div>
    <div id="rkTray"></div>

    <h2 class="rk-h">② 調理法をえらぶ</h2>
    <div class="rk-chips" id="rkMethods"></div>

    <canvas class="rk-cv" id="rkCv" style="margin-top:12px" aria-label="台所の絵。えらんだ材料がフライパンやなべに入り、調理されて、料理ができあがります"></canvas>
    <div class="rk-ctrl">
      <button class="btn btn-primary" id="rkMake" type="button">🍳 作る！</button>
      <button class="btn btn-ghost" id="rkRand" type="button">🎲 おまかせ</button>
      <button class="btn btn-ghost" id="rkClear" type="button">↩ えらびなおす</button>
      <button class="btn btn-ghost" id="rkSnd" type="button" aria-pressed="false">🔇 音：オフ</button>
    </div>
    <p class="rk-note" id="rkNote" aria-live="polite"></p>

    <h2 class="rk-h">③ できた料理の栄養と、赤・黄・緑</h2>
    <div id="rkRes"></div>

    <h2 class="rk-h">④ 料理図鑑</h2>
    <p class="rk-hint" id="rkZkSum" style="margin:0"></p>
    <div class="rk-prog"><i id="rkProg"></i></div>
    <div class="rk-zk" id="rkZk"></div>
    <p class="rk-note" id="rkZkNote">「？」をタップすると、その料理のヒントが出ます。見つけた料理をタップすると、その材料と調理法がセットされます。</p>
    <div class="rk-ctrl"><button class="btn btn-ghost" id="rkZkReset" type="button">🗑 図鑑を空にする</button></div>

    <h2 class="rk-h">⑤ 温度のものさし：何℃で何が起きる？</h2>
    <canvas class="rk-cv" id="rkTemp" aria-label="温度のものさし。たまごの白身と黄身が固まる温度、でんぷんがやわらかくなる温度、肉に火を通すめやす"></canvas>
    <div class="rk-slider">
      <label for="rkT"><span>🌡 温度を動かす</span><b id="rkTV"></b></label>
      <input type="range" id="rkT" min="20" max="100" step="1" value="40" aria-label="温度">
    </div>
    <p class="rk-note" id="rkTNote"></p>
    <div class="rk-cards">
      <div><b>🔥 肉は中心まで</b>生の肉は食べません。中心が75℃で1分以上になるよう、しっかり火を通します。</div>
      <div><b>🖐 アレルギーに注意</b>卵・乳・小麦などは、食べられない人がいます。表示を見て、やくそくを守りましょう。</div>
      <div><b>👪 大人といっしょに</b>本当に料理をするときは、火とほうちょうに気をつけて、大人といっしょに。</div>
    </div>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const fr = x => x - Math.floor(x);
  const TAU = Math.PI * 2;
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);   // 動きを減らす設定
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const esc = s => String(s).replace(/[&<>"]/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[m]));

  // ---------- データ。Python 側の CFG と同じもの ----------
  const CFG = /*CFG*/;
  const ING = CFG.ings, INI = {}, MET = CFG.methods, METI = {}, REC = CFG.recipes, RECI = {}, K = CFG.k, COLS = CFG.cols, TEMPS = CFG.temps;
  ING.forEach(i => INI[i.id] = i); MET.forEach(m => METI[m.id] = m); REC.forEach(r => RECI[r.id] = r);
  const keyOf = (ids, m) => ids.slice().sort().join('+') + '@' + m;
  const RMAP = {}; REC.forEach(r => RMAP[keyOf(r.i, r.m)] = r);
  const NAZO = { yaku: 'なぞの焼きもの', niru: 'なぞのにこみ', ageru: 'なぞのあげもの', musu: 'なぞのむしもの', mazeru: 'なぞのまぜもの', sonomama: 'なぞのもりあわせ' };
  const LS = 'shimulabo:ryouri-kumiawase:v1';

  // ---------- 計算（画面は変えない） ----------
  const r1 = v => Math.round(v * 10) / 10;
  function nutri(ids, m, amt) {
    const t = { k: 0, p: 0, f: 0, c: 0, g: 0 }, rows = [];
    ids.forEach(id => { const I = INI[id], g = I.g * ((amt && amt[id]) || 1); t.g += g; t.k += I.k * g / 100; t.p += I.p * g / 100; t.f += I.f * g / 100; t.c += I.c * g / 100;
      rows.push({ id, n: I.n, g, kcal: I.k * g / 100, protein: I.p * g / 100, fat: I.f * g / 100, carb: I.c * g / 100 }); });
    if (m === 'ageru') { const O = K.OIL, g = K.OIL_G; t.g += g; t.k += O.k * g / 100; t.p += O.p * g / 100; t.f += O.f * g / 100; t.c += O.c * g / 100; rows.push({ id: 'oil', n: O.n, g, kcal: O.k * g / 100, protein: 0, fat: O.f * g / 100, carb: 0 }); }
    return { kcal: Math.round(t.k), protein: r1(t.p), fat: r1(t.f), carb: r1(t.c), grams: Math.round(t.g), rows };
  }
  function hintFor(ids, m) {
    let best = null, bs = -1;
    REC.forEach(r => { const inter = r.i.filter(x => ids.indexOf(x) >= 0).length; if (!inter) return; const sc = inter / (r.i.length + ids.length - inter) + (r.m === m ? .2 : 0); if (sc > bs) { bs = sc; best = r; } });
    if (!best) return { text: 'ヒント：まずは「たまご」と「ごはん」を焼いてみよう。', id: null };
    const miss = best.i.filter(x => ids.indexOf(x) < 0), extra = ids.filter(x => best.i.indexOf(x) < 0), nm = a => a.map(x => '「' + INI[x].n + '」').join('と');
    let s = 'ヒント：近い料理があるよ。';
    if (extra.length) s += nm(extra) + 'をぬいて、';
    if (miss.length) s += '「' + INI[miss[0]].n + '」' + (miss.length > 1 ? 'など' + miss.length + 'つ' : '') + 'を足して、';
    s += best.m !== m ? '調理法を「' + METI[best.m].n + '」にすると…？' : (extra.length || miss.length ? 'もう一度作ってみよう。' : '');
    return { text: s, id: best.id, miss, extra, method: best.m };
  }
  function cookCalc(ids, m, amt, noHint) {
    ids = (ids || []).filter((x, i, a) => INI[x] && a.indexOf(x) === i); m = METI[m] ? m : 'yaku';
    if (ids.length < K.MIN || ids.length > K.MAX) return { ok: false, error: '材料は' + K.MIN + '〜' + K.MAX + 'つえらびます', ings: ids, method: m };
    const M = METI[m], colors = { red: ids.some(x => INI[x].col === 'r'), yellow: ids.some(x => INI[x].col === 'y') || m === 'ageru', green: ids.some(x => INI[x].col === 'g') };
    const al = [], al2 = []; ids.forEach(x => { INI[x].al.forEach(a => al.indexOf(a) < 0 && al.push(a)); INI[x].al2.forEach(a => al2.indexOf(a) < 0 && al2.push(a)); });
    const base = { ok: true, ings: ids.slice(), method: m, methodName: M.n, colors, colorCount: colors.red + colors.yellow + colors.green, allergy: al, allergy2: al2 };
    if (!M.hot) {
      const raw = ids.filter(x => INI[x].raw > 0);
      if (raw.length) return Object.assign(base, { unsafe: true, known: false, id: null, name: 'まだ食べられないよ', rawIngs: raw, danger: raw.some(x => INI[x].raw > 1), kcal: null, protein: null, fat: null, carb: null,
        text: raw.map(x => '「' + INI[x].n + '」').join('と') + 'は、生では食べません。火を通す調理法（焼く・にる・あげる・むす）をえらぼう。' });
    }
    const r = RMAP[keyOf(ids, m)], nu = nutri(ids, m, amt);
    Object.assign(base, { unsafe: false, known: !!r, id: r ? r.id : null, name: r ? r.n : NAZO[m], text: r ? r.t : 'このページのレシピにはない組み合わせです。どんな味になるかな…？', note: r ? r.note : '',
      kcal: nu.kcal, protein: nu.protein, fat: nu.fat, carb: nu.carb, grams: nu.grams, rows: nu.rows });
    if (!r && !noHint) base.hint = hintFor(ids, m);
    return base;
  }
  // 総当たり：全部の組み合わせ（2〜4つ×調理法）をためして、全レシピが1回ずつ出るかを数える
  function sweep() {
    const ids = ING.map(i => i.id), hit = {}; REC.forEach(r => hit[r.id] = 0); let total = 0, nazo = 0, unsafe = 0;
    const go = (start, cur) => { if (cur.length >= K.MIN) MET.forEach(m => { total++; const q = cookCalc(cur, m.id, null, true); if (q.unsafe) unsafe++; else if (q.known) hit[q.id]++; else nazo++; }); if (cur.length >= K.MAX) return; for (let i = start; i < ids.length; i++) go(i + 1, cur.concat(ids[i])); };
    go(0, []);
    const bad = REC.filter(r => hit[r.id] !== 1).map(r => r.id);
    const direct = REC.filter(r => cookCalc(r.i, r.m, null, true).id !== r.id).map(r => r.id);
    return { total, recipes: REC.length, reached: REC.length - bad.length, unreachableOrDup: bad, directFail: direct, nazo, unsafe };
  }

  // ---------- 状態 ----------
  const st = { sel: [], amt: {}, method: 'yaku', phase: 'idle', t: 0, res: null, isNew: false, found: {}, snd: false, temp: 40, cooked: 0, warn: '' };
  try { const a = JSON.parse(localStorage.getItem(LS) || '[]'); if (Array.isArray(a)) a.forEach(id => { if (RECI[id]) st.found[id] = 1; }); } catch (_) {}
  const save = () => { try { localStorage.setItem(LS, JSON.stringify(Object.keys(st.found))); } catch (_) {} };
  const nFound = () => Object.keys(st.found).length;
  let TT = 0, dirty = true;
  const T_DROP = 1.3, T_COOK = 3.0, T_END = T_DROP + T_COOK;

  // ---------- 音（はじめはオフ） ----------
  let AC = null;
  function ac() { if (!st.snd) return null; try { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); if (AC.state === 'suspended') AC.resume(); return AC; } catch (_) { return null; } }
  function tone(f, dur, vol, type, when) { const a = ac(); if (!a) return; const o = a.createOscillator(), g = a.createGain(), t = a.currentTime + (when || 0); o.type = type || 'sine'; o.frequency.setValueAtTime(f, t); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); o.connect(g).connect(a.destination); o.start(t); o.stop(t + dur + 0.02); }
  function noise(dur, freq, vol) { const a = ac(); if (!a) return; const n = Math.floor(a.sampleRate * dur), b = a.createBuffer(1, n, a.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.sin(Math.PI * i / n); const s = a.createBufferSource(), f = a.createBiquadFilter(), g = a.createGain(); s.buffer = b; f.type = 'bandpass'; f.frequency.value = freq; g.gain.value = vol; s.connect(f).connect(g).connect(a.destination); s.start(); }

  // ---------- 絵の道具 ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1), pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x];
  }
  function el(c, x, y, rx, ry, col, rot) { c.fillStyle = col; c.beginPath(); c.ellipse(x, y, Math.max(.1, rx), Math.max(.1, ry), rot || 0, 0, TAU); c.fill(); }
  function rr(c, x, y, w, h, r, col) { c.fillStyle = col; c.beginPath(); c.roundRect ? c.roundRect(x, y, w, h, r) : c.rect(x, y, w, h); c.fill(); }
  function pill(c, x0b, x1b, text, x, y, col, size, bg) {
    size = size || 13; c.font = `800 ${size}px ${FONT}`; c.textBaseline = 'middle';
    while (size > 10 && c.measureText(text).width + 18 > x1b - x0b - 6) { size -= 1; c.font = `800 ${size}px ${FONT}`; }
    const tw = c.measureText(text).width, w = tw + 18, hh = size + 11, x0 = clamp(x - w / 2, x0b + 3, Math.max(x0b + 3, x1b - w - 3));
    rr(c, x0, y - hh / 2, w, hh, hh / 2, bg || 'rgba(15,23,42,.78)'); c.fillStyle = col || '#fff'; c.textAlign = 'left'; c.fillText(text, x0 + 9, y + .5);
  }

  // ---------- 材料の絵（±20 の箱の中にかく） ----------
  function spr(c, id, x, y, s) {
    c.save(); c.translate(x, y); c.scale(s / 20, s / 20); c.lineCap = 'round'; c.lineJoin = 'round';
    const E = (a, b, rx, ry, col, rot) => el(c, a, b, rx, ry, col, rot);
    const P = (pts, col, st, lw) => { c.beginPath(); pts.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.closePath(); if (col) { c.fillStyle = col; c.fill(); } if (st) { c.strokeStyle = st; c.lineWidth = lw || 1.5; c.stroke(); } };
    const Ln = (pts, col, lw) => { c.strokeStyle = col; c.lineWidth = lw; c.beginPath(); pts.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.stroke(); };
    const Q = (x0, y0, cx, cy, x1, y1, col, lw) => { c.strokeStyle = col; c.lineWidth = lw; c.beginPath(); c.moveTo(x0, y0); c.quadraticCurveTo(cx, cy, x1, y1); c.stroke(); };
    switch (id) {
      case 'tamago': E(0, 1, 13, 16.5, '#e9cfa6'); E(0, 0, 12.5, 16, '#fff4e0'); E(-4, -6, 3.5, 5.5, 'rgba(255,255,255,.9)', -.4); break;
      case 'gohan': E(0, -3, 15, 10, '#ffffff'); E(-4, -7, 7, 4, '#f8fafc'); c.fillStyle = '#3b82f6'; c.beginPath(); c.moveTo(-17, 0); c.quadraticCurveTo(-15, 17, 0, 17); c.quadraticCurveTo(15, 17, 17, 0); c.closePath(); c.fill(); E(0, 0, 17, 4, '#60a5fa'); E(0, -1, 14.5, 5, '#fff'); c.fillStyle = '#e2e8f0'; for (let i = 0; i < 7; i++) { c.beginPath(); c.ellipse(-9 + i * 3, -6 + (i % 3) * 2.2, 1.6, .9, i, 0, TAU); c.fill(); } break;
      case 'komugiko': P([[-11, -13], [11, -13], [13, 17], [-13, 17]], '#f3e3c3', '#c9a66b', 1.2); P([[-11, -13], [11, -13], [9, -17], [-9, -17]], '#e2cb9d'); Ln([[0, 10], [0, -4]], '#b7791f', 1.4); for (let i = 0; i < 3; i++) { E(-3, 5 - i * 4, 2.6, 1.5, '#d69e2e', -.7); E(3, 5 - i * 4, 2.6, 1.5, '#d69e2e', .7); } E(0, -6, 1.6, 2.6, '#d69e2e'); break;
      case 'gyunyu': P([[-9, -9], [9, -9], [9, 17], [-9, 17]], '#ffffff', '#cbd5e1', 1.2); P([[-9, -9], [0, -18], [9, -9]], '#e2e8f0', '#cbd5e1', 1.2); rr(c, -9, 0, 18, 8, 0, '#3b82f6'); E(0, 4, 3.4, 2.6, '#fff'); break;
      case 'jagaimo': E(0, 1, 16.5, 13, '#b98f4e', .15); E(0, 0, 16, 12.5, '#dcb876', .15); E(-5, -4, 6, 3.5, 'rgba(255,255,255,.35)', -.3); c.fillStyle = '#a57a3d'; [[-6, 3], [4, -3], [7, 5], [-1, 7]].forEach(q => { c.beginPath(); c.arc(q[0], q[1], 1.1, 0, TAU); c.fill(); }); break;
      case 'ninjin': P([[-7, -9], [7, -9], [1.5, 18], [-1.5, 18]], '#f97316'); E(0, -9, 7, 3, '#fb923c'); Ln([[-4, -2], [1, -2]], '#ea580c', 1); Ln([[-1, 5], [3, 5]], '#ea580c', 1); Q(0, -9, -6, -15, -7, -19, '#16a34a', 2.4); Q(0, -9, 0, -16, 1, -20, '#22c55e', 2.4); Q(0, -9, 6, -14, 8, -18, '#16a34a', 2.4); break;
      case 'tamanegi': E(0, 3, 15, 13.5, '#d99a4a'); E(0, 3, 13, 13, '#edbf7a'); P([[-3, -9], [0, -18], [3, -9]], '#d99a4a'); Q(-6, -6, -10, 4, -5, 15, '#c98537', 1); Q(6, -6, 10, 4, 5, 15, '#c98537', 1); Q(0, -8, 1, 4, 0, 16, '#c98537', 1); E(-5, -1, 3, 6, 'rgba(255,255,255,.35)', .3); break;
      case 'toriniku': c.fillStyle = '#fbd9a5'; c.beginPath(); c.moveTo(-15, -4); c.bezierCurveTo(-14, -16, 8, -17, 15, -8); c.bezierCurveTo(21, 2, 12, 15, 0, 14); c.bezierCurveTo(-12, 15, -19, 6, -15, -4); c.fill(); c.fillStyle = '#f6a6a0'; c.beginPath(); c.moveTo(-12, -2); c.bezierCurveTo(-11, -12, 7, -13, 12, -6); c.bezierCurveTo(17, 2, 10, 11, 0, 11); c.bezierCurveTo(-9, 12, -15, 5, -12, -2); c.fill(); Q(-6, -4, 0, -1, 7, -5, '#fde2df', 1.4); Q(-7, 3, 0, 6, 8, 2, '#fde2df', 1.4); break;
      case 'hikiniku': rr(c, -16, 6, 32, 9, 3, '#e2e8f0'); E(0, 2, 14, 10, '#d9706b'); for (let i = 0; i < 12; i++) { const a = i * 2.4, r = 3 + (i % 4) * 2.6; Q(Math.cos(a) * r - 3, Math.sin(a) * r * .6 + 1, Math.cos(a) * r, Math.sin(a) * r * .6 - 2, Math.cos(a) * r + 3, Math.sin(a) * r * .6 + 2, i % 3 ? '#f3a6a0' : '#fbd5d0', 1.8); } break;
      case 'sake': P([[-16, -5], [10, -11], [17, 0], [12, 11], [-14, 9]], '#fb8c5a'); P([[-16, -5], [10, -11], [12, -8], [-15, -2]], '#94a3b8'); Q(-10, -2, -8, 3, -11, 8, '#fed7aa', 1.3); Q(-3, -4, -1, 2, -4, 9, '#fed7aa', 1.3); Q(4, -6, 6, 1, 3, 10, '#fed7aa', 1.3); Q(11, -6, 12, 1, 9, 10, '#fed7aa', 1.3); break;
      case 'tofu': P([[-14, -6], [2, -11], [16, -5], [0, 1]], '#ffffff', '#cbd5e1', 1); P([[-14, -6], [0, 1], [0, 14], [-14, 7]], '#f1f5f9', '#cbd5e1', 1); P([[0, 1], [16, -5], [16, 8], [0, 14]], '#e2e8f0', '#cbd5e1', 1); break;
      case 'miso': P([[-14, -2], [14, -2], [11, 16], [-11, 16]], '#f5f0e6', '#d6ccb8', 1.2); E(0, -2, 14, 4.5, '#e7dcc6'); E(0, -4, 12, 6.5, '#a8672e'); E(-3, -6, 6, 2.6, '#c07f3f'); break;
      case 'butter': P([[-15, -2], [3, -9], [16, -4], [-2, 4]], '#fef08a', '#eab308', 1); P([[-15, -2], [-2, 4], [-2, 13], [-15, 7]], '#fde047', '#eab308', 1); P([[-2, 4], [16, -4], [16, 5], [-2, 13]], '#facc15', '#eab308', 1); Ln([[6, -7.5], [6, 9.5]], '#eab308', 1); break;
      case 'satou': rr(c, -15, 8, 30, 8, 3, '#bfdbfe'); [[-9, 0], [1, 1], [-4, -9]].forEach((q, i) => { P([[q[0], q[1]], [q[0] + 9, q[1] - 2], [q[0] + 9, q[1] + 7], [q[0], q[1] + 9]], i === 2 ? '#ffffff' : '#f8fafc', '#cbd5e1', 1); }); Ln([[11, -12], [11, -6]], '#93c5fd', 1.2); Ln([[8, -9], [14, -9]], '#93c5fd', 1.2); break;
      case 'cheese': P([[-16, 4], [14, -12], [16, 6], [16, 13], [-16, 13]], '#fbbf24', '#d97706', 1.2); P([[-16, 4], [14, -12], [16, 6]], '#fcd34d'); E(3, 1, 3, 2.2, '#f59e0b'); E(-5, 8, 2.4, 2, '#d97706'); E(9, 9, 2.8, 2.2, '#d97706'); break;
      case 'tomato': E(0, 2, 16, 14.5, '#dc2626'); E(-5, -3, 5, 3.4, 'rgba(255,255,255,.4)', -.4); c.fillStyle = '#16a34a'; for (let i = 0; i < 5; i++) { const a = i * TAU / 5 - 1.57; c.beginPath(); c.moveTo(0, -11); c.lineTo(Math.cos(a - .25) * 4, -11 + Math.sin(a - .25) * 2.4); c.lineTo(Math.cos(a) * 9, -11 + Math.sin(a) * 4.6); c.lineTo(Math.cos(a + .25) * 4, -11 + Math.sin(a + .25) * 2.4); c.fill(); } Ln([[0, -11], [1, -16]], '#15803d', 2); break;
      case 'pan': c.fillStyle = '#c98a3c'; c.beginPath(); c.moveTo(-14, 16); c.lineTo(-14, -4); c.bezierCurveTo(-21, -8, -15, -18, -7, -15); c.bezierCurveTo(-3, -19, 3, -19, 7, -15); c.bezierCurveTo(15, -18, 21, -8, 14, -4); c.lineTo(14, 16); c.closePath(); c.fill(); c.fillStyle = '#f8e6c1'; c.beginPath(); c.moveTo(-11.5, 13.5); c.lineTo(-11.5, -5); c.bezierCurveTo(-17, -8, -13, -15, -7, -12.5); c.bezierCurveTo(-3, -16, 3, -16, 7, -12.5); c.bezierCurveTo(13, -15, 17, -8, 11.5, -5); c.lineTo(11.5, 13.5); c.closePath(); c.fill(); break;
      case 'kyabetsu': E(0, 1, 17, 15.5, '#86c66a'); E(0, 1, 15, 13.5, '#c5e8a5'); Q(0, 15, -1, 2, 0, -13, '#f0fbe4', 1.6); Q(0, 9, -8, 4, -13, -3, '#f0fbe4', 1.2); Q(0, 9, 8, 4, 13, -3, '#f0fbe4', 1.2); Q(0, 1, -5, -4, -8, -10, '#f0fbe4', 1); Q(0, 1, 5, -4, 8, -10, '#f0fbe4', 1); break;
      case 'hourensou': [[-.5, '#15803d'], [0, '#16a34a'], [.5, '#22c55e']].forEach(q => { c.save(); c.rotate(q[0]); Ln([[0, 16], [0, -2]], '#86efac', 2.2); E(0, -8, 6, 11, q[1]); Ln([[0, 2], [0, -16]], '#bbf7d0', .9); c.restore(); }); E(0, 16, 3.5, 2.4, '#f472b6'); break;
      case 'satsumaimo': c.save(); c.rotate(-.35); c.fillStyle = '#9d2f5f'; c.beginPath(); c.moveTo(-19, 0); c.quadraticCurveTo(-8, -11, 4, -9); c.quadraticCurveTo(14, -7, 19, 0); c.quadraticCurveTo(12, 8, 2, 9); c.quadraticCurveTo(-10, 9, -19, 0); c.fill(); Q(-10, -3, -2, -6, 8, -4, '#c35a8a', 1.6); c.fillStyle = '#7a1f47'; [[-6, 3], [5, 2], [-1, -1]].forEach(q => { c.beginPath(); c.arc(q[0], q[1], .9, 0, TAU); c.fill(); }); c.restore(); break;
      case 'kabocha': c.fillStyle = '#166534'; c.beginPath(); c.moveTo(-17, -8); c.quadraticCurveTo(0, 26, 17, -8); c.quadraticCurveTo(0, 2, -17, -8); c.fill(); c.fillStyle = '#f59e0b'; c.beginPath(); c.moveTo(-14.5, -7); c.quadraticCurveTo(0, 19, 14.5, -7); c.quadraticCurveTo(0, 3, -14.5, -7); c.fill(); E(-3, 4, 1.6, 2.6, '#fef3c7', .4); E(3, 4.5, 1.6, 2.6, '#fef3c7', -.4); break;
      case 'banana': c.fillStyle = '#facc15'; c.beginPath(); c.moveTo(-16, -9); c.quadraticCurveTo(-6, 16, 16, 6); c.quadraticCurveTo(18, 2, 15, 0); c.quadraticCurveTo(-2, 6, -11, -11); c.closePath(); c.fill(); Q(-13, -8, -4, 10, 14, 3, '#fde68a', 1.6); rr(c, -17.5, -13, 4, 5, 1, '#92400e'); E(16, 3, 1.6, 2, '#78350f'); break;
      case 'ringo': E(-5, 2, 11, 14, '#dc2626'); E(5, 2, 11, 14, '#dc2626'); E(0, 3, 12, 13, '#ef4444'); E(-6, -3, 3, 5, 'rgba(255,255,255,.45)', .4); Ln([[0, -9], [1, -16]], '#78350f', 1.8); E(6, -14, 5, 2.4, '#22c55e', -.5); break;
      case 'udon': E(0, 3, 16, 11, '#f1e7cf'); for (let i = 0; i < 6; i++) { const a = i * 1.05; c.strokeStyle = i % 2 ? '#fffdf5' : '#f6edd8'; c.lineWidth = 3; c.beginPath(); c.ellipse(Math.cos(a) * 3, 3 + Math.sin(a) * 2, 12 - i * 1.4, 7 - i * .8, a * .5, 0, TAU * .82); c.stroke(); } break;
      default: E(0, 0, 14, 14, '#cbd5e1');
    }
    c.restore();
  }

  // ---------- 料理の絵（皿の半径 R。±100 の単位でかく） ----------
  function dish(c, r, x, y, R, tt) {
    const u = R / 100, d = r ? r.d : ['nazo', {}], o = d[1] || {}; tt = tt || 0;
    const X = v => x + v * u, Y = v => y + v * u;
    const E = (dx, dy, rx, ry, col, rot) => el(c, X(dx), Y(dy), rx * u, ry * u, col, rot);
    const P = (pts, col, st, lw) => { c.beginPath(); pts.forEach((q, i) => i ? c.lineTo(X(q[0]), Y(q[1])) : c.moveTo(X(q[0]), Y(q[1]))); c.closePath(); if (col) { c.fillStyle = col; c.fill(); } if (st) { c.strokeStyle = st; c.lineWidth = Math.max(.6, (lw || 2) * u); c.lineJoin = 'round'; c.stroke(); } };
    const L = (pts, col, lw) => { c.strokeStyle = col; c.lineWidth = Math.max(.6, lw * u); c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath(); pts.forEach((q, i) => i ? c.lineTo(X(q[0]), Y(q[1])) : c.moveTo(X(q[0]), Y(q[1]))); c.stroke(); };
    const Q = (x0, y0, cx, cy, x1, y1, col, lw) => { c.strokeStyle = col; c.lineWidth = Math.max(.6, lw * u); c.lineCap = 'round'; c.beginPath(); c.moveTo(X(x0), Y(y0)); c.quadraticCurveTo(X(cx), Y(cy), X(x1), Y(y1)); c.stroke(); };
    const B = (dx, dy, w, h, rad, col) => rr(c, X(dx), Y(dy), w * u, h * u, rad * u, col);
    const hh = i => fr(Math.sin(i * 127.1 + 3.7) * 43758.5453);
    const PL = col => { E(0, 9, 103, 62, 'rgba(60,30,0,.16)'); E(0, 0, 100, 62, '#e2e8f0'); E(0, -1.5, 98, 60, col || '#ffffff'); E(0, 0, 74, 44, '#eef2f7'); E(0, -1, 72, 42.5, col || '#ffffff'); };
    const BW = (out, liq) => { E(0, 11, 96, 60, 'rgba(60,30,0,.16)'); E(0, 2, 93, 60, out); E(0, 0, 93, 57, out); E(0, -2, 84, 50, 'rgba(255,255,255,.25)'); E(0, -2, 80, 47, liq); };
    const zig = (x0, x1, y0, amp, n, col, lw) => { const pts = []; for (let i = 0; i <= n; i++) pts.push([lerp(x0, x1, i / n), y0 + (i % 2 ? amp : -amp)]); L(pts, col, lw); };
    const ring = (n, rx, ry) => { const a = []; const m = n >= 5 ? n - 1 : n; for (let i = 0; i < m; i++) { const t = i / m * TAU - 1.57 + (m % 2 ? 0 : TAU / m / 2); a.push([Math.cos(t) * rx, Math.sin(t) * ry]); } if (n >= 5) a.push([0, 2]); return a.sort((p, q) => p[1] - q[1]); };
    const leafy = (dx, dy, s) => { E(dx, dy, 9 * s, 6 * s, '#16a34a', .5); E(dx + 6 * s, dy - 3 * s, 7 * s, 5 * s, '#22c55e', -.4); E(dx - 5 * s, dy - 3 * s, 6 * s, 4 * s, '#4ade80', .2); };
    const cab = (dx, dy, w) => { for (let i = 0; i < 14; i++) Q(dx - w + hh(i) * w * 2, dy + 6 - hh(i + 9) * 4, dx - w + hh(i) * w * 2 + 6, dy - 12 - hh(i + 3) * 8, dx - w + hh(i + 5) * w * 2, dy - 4 - hh(i + 2) * 6, i % 2 ? '#d9f0c0' : '#b7e08f', 2.6); };
    const T = {
      rice() { PL(); E(0, 2, 60, 36, '#d9b45f'); E(0, -3, 58, 34, o.c || '#fffdf5'); E(-10, -12, 36, 16, 'rgba(255,255,255,.35)'); for (let i = 0; i < 34; i++) { const a = hh(i) * TAU, q = Math.sqrt(hh(i + 50)); E(Math.cos(a) * q * 50, -3 + Math.sin(a) * q * 28, i % 3 ? 3.4 : 4.2, i % 3 ? 2 : 2.8, i % 3 ? '#fffbe6' : o.bits[i % o.bits.length], hh(i + 9) * 3); } },
      omurice() { PL(); E(0, 3, 64, 35, '#e3a008'); E(0, 0, 63, 33, '#fbbf24'); E(-8, -8, 46, 18, '#fcd34d'); zig(-34, 34, -2, 7, 8, '#dc2626', 6); leafy(46, 22, .9); },
      pancake() { PL(); for (let i = 0; i < 3; i++) { E(0, 20 - i * 13, 56 - i * 2, 27, '#a8622a'); E(0, 14 - i * 13, 56 - i * 2, 27, '#f0c27a'); } E(0, -14, 50, 23, '#c9833a'); E(0, -15, 47, 21, '#d9954a'); c.fillStyle = 'rgba(146,64,14,.75)'; c.beginPath(); c.ellipse(X(0), Y(-14), 30 * u, 13 * u, 0, 0, TAU); c.fill(); P([[-22, -8], [-26, 10], [-18, 12], [-16, -6]], 'rgba(146,64,14,.75)'); P([[24, -8], [22, 4], [29, 5], [29, -8]], 'rgba(146,64,14,.75)'); P([[-9, -22], [3, -25], [11, -19], [-1, -15]], '#fef08a', '#eab308', 1); },
      disc() { PL(); if (o.k === 'pizza') { E(0, 0, 66, 40, '#d9a55c'); E(0, -1, 58, 34, '#dc2626'); for (let i = 0; i < 9; i++) { const a = i * .7 + .2, q = 14 + hh(i) * 30; E(Math.cos(a) * q, -1 + Math.sin(a) * q * .58, 13, 8, '#fde68a', hh(i) * 3); } for (let i = 0; i < 5; i++) { const a = i * 1.26 + .5; E(Math.cos(a) * 34, -1 + Math.sin(a) * 19, 8, 5, '#b91c1c'); leafy(Math.cos(a + .6) * 22, -1 + Math.sin(a + .6) * 12, .45); } for (let i = 0; i < 3; i++) { const a = i * Math.PI / 3; L([[Math.cos(a) * 64, Math.sin(a) * 38], [-Math.cos(a) * 64, -Math.sin(a) * 38]], 'rgba(120,53,15,.35)', 1.6); } }
        else { E(0, 3, 64, 38, '#8a5a2b'); E(0, 0, 63, 36, '#d39a52'); for (let i = 0; i < 10; i++) E(-45 + hh(i) * 90, -20 + hh(i + 4) * 40, 5, 3, '#bfe3a0'); for (let k = -2; k <= 2; k++) zig(-46, 46, k * 9, 3, 7, '#5b2e0e', 5); for (let k = -3; k <= 3; k++) L([[k * 14 - 4, -28], [k * 14 + 4, 28]], '#fffbe6', 2); for (let i = 0; i < 16; i++) E(-48 + hh(i + 20) * 96, -24 + hh(i + 31) * 48, 2, 1.4, '#15803d'); } },
      omelet() { PL(); c.fillStyle = '#e3a008'; c.beginPath(); c.moveTo(X(-58), Y(6)); c.quadraticCurveTo(X(0), Y(-44), X(58), Y(6)); c.quadraticCurveTo(X(0), Y(40), X(-58), Y(6)); c.fill(); c.fillStyle = '#fcd34d'; c.beginPath(); c.moveTo(X(-55), Y(3)); c.quadraticCurveTo(X(0), Y(-44), X(55), Y(3)); c.quadraticCurveTo(X(0), Y(32), X(-55), Y(3)); c.fill(); Q(-34, -8, 0, -26, 34, -8, '#fef3c7', 5); leafy(52, 26, .8); E(-56, 26, 9, 6.5, '#dc2626'); },
      tamagoyaki() { PL(); [-44, -14, 16].forEach((dx, i) => { B(dx, -14 + i * 4, 30, 30, 7, '#e3a008'); B(dx + 1, -15 + i * 4, 28, 27, 6, '#fde047'); c.strokeStyle = '#eab308'; c.lineWidth = Math.max(.6, 1.6 * u); c.beginPath(); for (let k = 0; k < 40; k++) { const a = k * .32, q = 1 + k * .27; const px = X(dx + 15 + Math.cos(a) * q), py = Y(-1 + i * 4 + Math.sin(a) * q); k ? c.lineTo(px, py) : c.moveTo(px, py); } c.stroke(); }); E(56, 22, 12, 8, '#f8fafc'); E(56, 20, 10, 6, '#e2e8f0'); },
      toast() { PL(); const br = (cr, col) => { c.fillStyle = col; c.beginPath(); c.moveTo(X(-40 * cr), Y(34 * cr)); c.lineTo(X(-40 * cr), Y(-16 * cr)); c.bezierCurveTo(X(-58 * cr), Y(-24 * cr), X(-44 * cr), Y(-46 * cr), X(-22 * cr), Y(-38 * cr)); c.bezierCurveTo(X(-10 * cr), Y(-46 * cr), X(10 * cr), Y(-46 * cr), X(22 * cr), Y(-38 * cr)); c.bezierCurveTo(X(44 * cr), Y(-46 * cr), X(58 * cr), Y(-24 * cr), X(40 * cr), Y(-16 * cr)); c.lineTo(X(40 * cr), Y(34 * cr)); c.closePath(); c.fill(); };
        br(1, '#a8622a'); br(.9, o.k === 'french' ? '#f6c453' : '#f3d9a4'); E(0, 0, 28, 24, o.k === 'french' ? 'rgba(180,83,9,.45)' : 'rgba(217,119,6,.28)');
        if (o.k === 'cheese') { c.fillStyle = '#fbbf24'; c.beginPath(); c.moveTo(X(-31), Y(-22)); c.lineTo(X(31), Y(-24)); c.quadraticCurveTo(X(36), Y(8), X(30), Y(26)); c.quadraticCurveTo(X(14), Y(22), X(8), Y(31)); c.quadraticCurveTo(X(-10), Y(22), X(-30), Y(27)); c.closePath(); c.fill(); for (let i = 0; i < 6; i++) E(-20 + hh(i) * 40, -14 + hh(i + 3) * 30, 6, 4, 'rgba(180,83,9,.5)'); }
        if (o.k === 'pizza') { B(-30, -24, 60, 50, 8, '#dc2626'); for (let i = 0; i < 6; i++) E(-18 + (i % 3) * 18, -10 + Math.floor(i / 3) * 22, 11, 8, '#fde68a', hh(i)); E(-14, 2, 8, 6, '#b91c1c'); E(14, -8, 8, 6, '#b91c1c'); leafy(4, 14, .5); }
        if (o.k === 'french') { for (let i = 0; i < 26; i++) E(-30 + hh(i) * 60, -28 + hh(i + 7) * 54, 1.6, 1.2, '#ffffff'); P([[-8, -8], [6, -12], [14, -4], [0, 0]], '#fef08a', '#eab308', 1); } },
      patty() { PL(); E(-10, 6, 48, 29, o.pale ? '#9a7550' : '#4a2810'); E(-10, 2, 47, 28, o.pale ? '#c9a27a' : '#7a4a25'); E(-18, -6, 26, 11, 'rgba(255,255,255,.14)'); if (o.pale) { E(-10, -2, 22, 11, '#f8fafc'); leafy(-10, -4, .5); } else { c.fillStyle = '#4a1d0a'; c.beginPath(); c.ellipse(X(-10), Y(0), 34 * u, 15 * u, 0, 0, TAU); c.fill(); E(-18, -4, 14, 4, 'rgba(255,255,255,.2)'); } [[44, -14], [54, 0], [46, 14]].forEach(q => { E(q[0], q[1] + 2, 11, 7, '#c2410c'); E(q[0], q[1], 11, 7, '#f97316'); }); leafy(-58, 22, .9); leafy(30, 28, .7); },
      fish() { PL(); P([[-52, -8], [30, -26], [56, -2], [38, 24], [-46, 22]], '#c2410c'); P([[-52, -12], [30, -30], [56, -6], [38, 20], [-46, 18]], o.k === 'miso' ? '#d98a4a' : '#f59e6b'); for (let i = 0; i < 4; i++) Q(-34 + i * 22, -14 - i * 3, -28 + i * 22, 0, -36 + i * 22, 16 - i, 'rgba(255,237,213,.8)', 2.2);
        if (o.k === 'miso') { c.fillStyle = 'rgba(146,84,30,.75)'; c.beginPath(); c.ellipse(X(0), Y(-5), 40 * u, 13 * u, -.2, 0, TAU); c.fill(); for (let i = 0; i < 5; i++) E(-28 + i * 14, -8 + hh(i) * 8, 5, 3, 'rgba(69,26,3,.6)'); B(40, 18, 26, 8, 4, '#fde68a'); }
        else { for (let i = 0; i < 5; i++) E(-30 + i * 15, -6 + hh(i) * 8, 7, 4, 'rgba(180,83,9,.45)'); P([[-6, -14], [6, -18], [12, -10], [0, -6]], '#fef08a', '#eab308', 1); c.fillStyle = '#fde047'; c.beginPath(); c.moveTo(X(40), Y(30)); c.arc(X(40), Y(30), 16 * u, Math.PI, 0); c.fill(); c.fillStyle = '#fef9c3'; c.beginPath(); c.moveTo(X(40), Y(30)); c.arc(X(40), Y(30), 12 * u, Math.PI, 0); c.fill(); }
        leafy(-58, 26, .9); },
      gratin() { E(0, 11, 98, 60, 'rgba(60,30,0,.16)'); E(0, 2, 95, 58, '#7c2d12'); E(0, 0, 95, 56, '#b45309'); E(0, -2, 82, 46, '#fff1cf'); if (o.rice) for (let i = 0; i < 8; i++) E(-52 + hh(i) * 104, -26 + hh(i + 5) * 48, 9, 5, 'rgba(220,38,38,.35)'); for (let i = 0; i < 16; i++) { const a = hh(i) * TAU, q = Math.sqrt(hh(i + 40)) * 62; E(Math.cos(a) * q, -2 + Math.sin(a) * q * .56, 9 + hh(i + 2) * 8, 5 + hh(i + 3) * 4, i % 3 ? 'rgba(217,119,6,.55)' : 'rgba(146,64,14,.55)', hh(i) * 3); } for (let i = 0; i < 6; i++) E(-40 + hh(i + 60) * 80, -18 + hh(i + 70) * 34, 10, 6, 'rgba(253,224,71,.6)'); for (let i = 0; i < 9; i++) E(-50 + hh(i + 80) * 100, -22 + hh(i + 90) * 42, 2.2, 1.5, '#15803d'); P([[-108, -6], [-93, -10], [-93, 8], [-108, 6]], '#b45309'); P([[108, -6], [93, -10], [93, 8], [108, 6]], '#b45309'); },
      yakiringo() { PL(); E(0, 14, 50, 22, 'rgba(180,83,9,.35)'); E(-12, 2, 30, 32, '#9f1d1d'); E(12, 2, 30, 32, '#9f1d1d'); E(0, 0, 38, 32, '#c0392b'); Q(-26, -10, -30, 6, -22, 22, '#7f1d1d', 1.6); Q(24, -12, 30, 4, 22, 22, '#7f1d1d', 1.6); E(-14, -10, 8, 12, 'rgba(255,255,255,.25)', .4); E(0, -22, 16, 8, '#7a2e1d'); P([[-8, -27], [4, -30], [10, -24], [-2, -21]], '#fef08a', '#eab308', 1); Q(6, -22, 12, -12, 8, -2, '#fde68a', 3); L([[0, -26], [3, -40]], '#78350f', 2.4); },
      noodle() {
        if (o.dry) { PL(); for (let i = 0; i < 26; i++) { const a = hh(i) * TAU, q = 10 + hh(i + 3) * 30; Q(Math.cos(a) * q - 24, Math.sin(a) * q * .5 - 6, hh(i + 7) * 60 - 30, hh(i + 8) * 50 - 30, Math.cos(a + 2) * q + 20, Math.sin(a + 2) * q * .5 + 4, i % 3 ? '#e6c98f' : '#d1a55f', 5.4); } for (let i = 0; i < 8; i++) E(-40 + hh(i + 20) * 80, -22 + hh(i + 30) * 40, 9, 6, i % 2 ? '#bfe3a0' : '#86c66a', hh(i) * 3); for (let i = 0; i < 9; i++) E(-40 + hh(i + 40) * 80, -22 + hh(i + 50) * 40, 5, 3.4, '#7a4a25'); return; }
        BW('#1f2937', o.soup); for (let i = 0; i < 22; i++) { const a = hh(i) * TAU, q = 8 + hh(i + 3) * 34; Q(Math.cos(a) * q - 26, -2 + Math.sin(a) * q * .5, hh(i + 7) * 70 - 35, hh(i + 8) * 50 - 28, Math.cos(a + 2.2) * q + 24, -2 + Math.sin(a + 2.2) * q * .5, i % 3 ? '#fffbea' : '#f3e7c4', 5.6); }
        if (o.top === 'egg') { for (let i = 0; i < 7; i++) Q(-50 + hh(i) * 80, -22 + hh(i + 5) * 36, -20 + hh(i + 2) * 50, -28 + hh(i + 6) * 50, -30 + hh(i + 4) * 80, -18 + hh(i + 1) * 36, '#fde047', 7); }
        else { [[-26, -10], [14, -16], [-4, 12], [34, 8]].forEach(q => { E(q[0], q[1] + 2, 13, 8, '#c9a27a'); E(q[0], q[1], 13, 8, '#f3dcc4'); }); }
        for (let i = 0; i < 8; i++) { c.strokeStyle = '#22c55e'; c.lineWidth = Math.max(.6, 2 * u); c.beginPath(); c.ellipse(X(-30 + hh(i + 60) * 60), Y(-22 + hh(i + 70) * 40), 3.4 * u, 2.4 * u, 0, 0, TAU); c.stroke(); } },
      onigiri() { PL(); [[-30, 2], [30, 4]].forEach(q => { const tri = (s, col) => { c.fillStyle = col; c.beginPath(); c.moveTo(X(q[0]), Y(q[1] - 34 * s)); c.quadraticCurveTo(X(q[0] + 38 * s), Y(q[1] + 8 * s), X(q[0] + 30 * s), Y(q[1] + 24 * s)); c.quadraticCurveTo(X(q[0]), Y(q[1] + 32 * s), X(q[0] - 30 * s), Y(q[1] + 24 * s)); c.quadraticCurveTo(X(q[0] - 38 * s), Y(q[1] + 8 * s), X(q[0]), Y(q[1] - 34 * s)); c.fill(); }; tri(1, '#e7dcc0'); tri(.94, '#fffdf5'); tri(.72, '#b9722d'); tri(.6, '#8f4f1c'); for (let i = 0; i < 5; i++) E(q[0] - 12 + hh(i + q[0]) * 24, q[1] - 8 + hh(i + 3) * 22, 3, 2, 'rgba(69,26,3,.6)'); }); },
      katsu() { PL(); cab(-6, -22, 50); for (let i = 0; i < 5; i++) { const dx = -44 + i * 21; B(dx, -6, 19, 40, 6, '#8a5a1f'); B(dx, -9, 19, 38, 6, '#c8842e'); B(dx + 3.5, -3, 12, 26, 4, o.c); for (let k = 0; k < 5; k++) E(dx + 3 + hh(i * 7 + k) * 13, -6 + hh(i * 5 + k) * 34, 1.6, 1.2, '#e9b45f'); } zig(-40, 56, 10, 5, 6, '#4a1d0a', 4.5); c.fillStyle = '#fde047'; c.beginPath(); c.moveTo(X(-64), Y(26)); c.arc(X(-64), Y(26), 14 * u, Math.PI, 0); c.fill(); },
      sliced() { PL(); cab(-34, -10, 30); for (let i = 0; i < 6; i++) { const dx = -26 + i * 15, dy = 14 - i * 5; E(dx, dy + 2, 16, 11, '#e8cfb0', -.5); E(dx, dy, 16, 11, '#fdf0e2', -.5); Q(dx - 8, dy + 4, dx, dy - 2, dx + 8, dy - 6, '#f6dcc0', 1.6); } for (let i = 0; i < 5; i++) B(-56 + i * 7, 16 + (i % 2) * 3, 5, 22, 2, i % 2 ? '#fb923c' : '#f97316'); },
      itame() { PL(); for (let i = 0; i < 18; i++) { const a = hh(i) * TAU, q = Math.sqrt(hh(i + 9)) * 46; E(Math.cos(a) * q, Math.sin(a) * q * .58, 13, 7, ['#15803d', '#16a34a', '#22c55e'][i % 3], hh(i + 2) * 3); } for (let i = 0; i < 10; i++) { const a = hh(i + 30) * TAU, q = Math.sqrt(hh(i + 40)) * 42; E(Math.cos(a) * q, Math.sin(a) * q * .58 - 2, 11, 7.5, i % 2 ? '#fde047' : '#fcd34d', hh(i) * 3); E(Math.cos(a) * q - 2, Math.sin(a) * q * .58 - 4, 5, 3, '#fef9c3'); } },
      chunks() { if (o.k === 'kabocha') { BW('#374151', '#e9c88a'); [[-36, -8, .2], [6, -18, -.3], [36, 0, .5], [-10, 14, -.1], [-46, 16, .8]].forEach(q => { c.save(); c.translate(X(q[0]), Y(q[1])); c.rotate(q[2]); rr(c, -17 * u, -11 * u, 34 * u, 24 * u, 6 * u, '#14532d'); rr(c, -17 * u, -11 * u, 34 * u, 18 * u, 5 * u, '#f59e0b'); el(c, -4 * u, -5 * u, 8 * u, 4 * u, 'rgba(255,255,255,.3)'); c.restore(); }); }
        else { BW('#dbeafe', '#fde68a'); for (let i = 0; i < 6; i++) { const a = i * 1.05 + .3; c.save(); c.translate(X(Math.cos(a) * 34), Y(-2 + Math.sin(a) * 20)); c.rotate(a + 1.5); c.fillStyle = '#f5d67a'; c.beginPath(); c.moveTo(-20 * u, -6 * u); c.quadraticCurveTo(0, 18 * u, 20 * u, -6 * u); c.quadraticCurveTo(0, 2 * u, -20 * u, -6 * u); c.fill(); c.fillStyle = '#fef3c7'; c.beginPath(); c.moveTo(-15 * u, -4 * u); c.quadraticCurveTo(0, 10 * u, 15 * u, -4 * u); c.quadraticCurveTo(0, 2 * u, -15 * u, -4 * u); c.fill(); c.restore(); } E(-20, -14, 26, 8, 'rgba(255,255,255,.4)'); } },
      rollcabbage() { BW('#f8fafc', '#f0c56a'); [[-28, -4], [28, 2]].forEach(q => { E(q[0], q[1] + 3, 30, 19, '#8fbf6a'); E(q[0], q[1], 30, 19, '#cfe8a9'); Q(q[0] - 26, q[1], q[0], q[1] - 10, q[0] + 26, q[1], '#f0fbe4', 2.2); Q(q[0] - 18, q[1] + 10, q[0], q[1] + 2, q[0] + 18, q[1] + 10, '#f0fbe4', 1.6); L([[q[0], q[1] - 18], [q[0], q[1] + 18]], '#eab308', 1.6); }); E(-2, 28, 9, 6, '#f97316'); E(4, -30, 9, 6, '#f97316'); },
      soup() { BW(o.bowl, o.liq); (o.f || []).forEach((k, fi) => {
          if (k === 'tofu') [[-30, -10], [10, -18], [30, 8], [-8, 12], [-44, 14]].forEach(q => { B(q[0] - 9, q[1] - 6, 18, 15, 3, '#d6d3c4'); B(q[0] - 9, q[1] - 8, 18, 14, 3, '#fffdf5'); });
          if (k === 'negi') for (let i = 0; i < 9; i++) { c.strokeStyle = '#22c55e'; c.lineWidth = Math.max(.6, 2.2 * u); c.beginPath(); c.ellipse(X(-46 + hh(i + fi) * 92), Y(-28 + hh(i + 5) * 50), 3.6 * u, 2.6 * u, 0, 0, TAU); c.stroke(); }
          if (k === 'green') for (let i = 0; i < 9; i++) E(-48 + hh(i + 11) * 96, -28 + hh(i + 15) * 50, 12, 5, i % 2 ? '#15803d' : '#22c55e', hh(i) * 3);
          if (k === 'rice') for (let i = 0; i < 60; i++) { const a = hh(i) * TAU, q = Math.sqrt(hh(i + 50)) * 66; E(Math.cos(a) * q, -2 + Math.sin(a) * q * .58, 3.6, 2.1, '#fffdf5', hh(i + 9) * 3); }
          if (k === 'egg') for (let i = 0; i < 8; i++) Q(-50 + hh(i) * 80, -24 + hh(i + 5) * 40, -20 + hh(i + 2) * 50, -30 + hh(i + 6) * 54, -30 + hh(i + 4) * 80, -20 + hh(i + 1) * 40, '#fde047', 7);
          if (k === 'veg') for (let i = 0; i < 16; i++) B(-52 + hh(i + 21) * 100, -30 + hh(i + 25) * 54, 9, 8, 2, ['#f97316', '#fde9c9', '#bfe3a0', '#fca5a5'][i % 4]);
          if (k === 'salmon') [[-30, -12], [16, -16], [-2, 12], [38, 6]].forEach(q => { E(q[0], q[1] + 2, 14, 8, '#c2410c'); E(q[0], q[1], 14, 8, '#fb9a6a'); });
          if (k === 'potato') [[-10, -22], [-44, 6], [22, 16], [44, -10]].forEach(q => { E(q[0], q[1], 11, 8, '#f3d98b'); });
          if (k === 'cream') { c.strokeStyle = 'rgba(255,255,255,.9)'; c.lineWidth = Math.max(.8, 4 * u); c.lineCap = 'round'; c.beginPath(); for (let i = 0; i < 44; i++) { const a = i * .3, q = 3 + i * .75; const px = X(Math.cos(a) * q), py = Y(-2 + Math.sin(a) * q * .58); i ? c.lineTo(px, py) : c.moveTo(px, py); } c.stroke(); leafy(6, -4, .45); }
        }); E(-30, -24, 24, 7, 'rgba(255,255,255,.22)'); },
      stew() { E(0, 11, 99, 60, 'rgba(60,30,0,.16)'); E(0, 2, 97, 60, '#cbd5e1'); E(0, 0, 97, 58, '#ffffff'); E(0, -1, 80, 46, '#e2e8f0'); E(0, -2, 78, 44, o.liq); const it = o.items, pos = [[-40, -8], [-10, -20], [26, -14], [48, 4], [14, 12], [-22, 16], [-52, 10], [2, -2], [36, 20]];
        pos.forEach((q, i) => { const k = it[i % it.length]; if (k === 'potato') { E(q[0], q[1] + 2, 15, 11, '#caa24e'); E(q[0], q[1], 15, 11, '#f3d98b'); E(q[0] - 4, q[1] - 3, 5, 3, 'rgba(255,255,255,.4)'); } if (k === 'carrot') { E(q[0], q[1] + 2, 11, 8, '#c2410c'); E(q[0], q[1], 11, 8, '#f97316'); E(q[0], q[1], 4, 3, '#fdba74'); } if (k === 'onion') { Q(q[0] - 12, q[1] + 4, q[0], q[1] - 10, q[0] + 12, q[1] + 4, '#fef3c7', 5); } if (k === 'meat') { E(q[0], q[1], 13, 7, '#7a4a25', .4); E(q[0] - 2, q[1] - 1, 8, 3, '#a8672e', .4); } if (k === 'chicken') { E(q[0], q[1] + 2, 15, 10, '#d9b48c'); E(q[0], q[1], 15, 10, '#f6e0c8'); } if (k === 'tofu') { B(q[0] - 10, q[1] - 7, 20, 16, 3, '#d6d3c4'); B(q[0] - 10, q[1] - 9, 20, 15, 3, '#fffdf5'); } if (k === 'mince') { for (let j = 0; j < 5; j++) E(q[0] - 10 + hh(i * 9 + j) * 20, q[1] - 6 + hh(i * 7 + j) * 12, 4, 3, '#6b3a1c'); } });
        if (o.liq === '#a8562a') for (let i = 0; i < 8; i++) { c.strokeStyle = '#22c55e'; c.lineWidth = Math.max(.6, 2.2 * u); c.beginPath(); c.ellipse(X(-50 + hh(i + 3) * 100), Y(-26 + hh(i + 5) * 46), 3.4 * u, 2.4 * u, 0, 0, TAU); c.stroke(); }
        E(-34, -26, 22, 6, 'rgba(255,255,255,.25)'); },
      don() { BW('#1e3a8a', '#fffdf5'); E(0, -1, 66, 38, '#e3a008'); E(0, -3, 66, 37, '#fcd34d'); for (let i = 0; i < 6; i++) Q(-48 + hh(i) * 80, -18 + hh(i + 5) * 30, -20 + hh(i + 2) * 50, -24 + hh(i + 6) * 40, -30 + hh(i + 4) * 80, -14 + hh(i + 1) * 30, '#fffbea', 6); [[-28, -8], [12, -16], [30, 8], [-6, 12]].forEach(q => { E(q[0], q[1] + 2, 13, 8, '#c9a27a'); E(q[0], q[1], 13, 8, '#f3dcc4'); }); for (let i = 0; i < 5; i++) Q(-40 + i * 18, 4 + hh(i) * 10, -32 + i * 18, -6, -24 + i * 18, 6 + hh(i + 2) * 8, '#fef3c7', 3.4); leafy(2, -4, .6); },
      tkg() { BW('#1e3a8a', '#fffdf5'); for (let i = 0; i < 50; i++) { const a = hh(i) * TAU, q = Math.sqrt(hh(i + 50)) * 70; E(Math.cos(a) * q, -2 + Math.sin(a) * q * .58, 4, 2.3, '#eef2f7', hh(i + 9) * 3); } E(0, -2, 40, 24, 'rgba(253,230,138,.55)'); E(0, -4, 19, 14, '#ea8a00'); E(0, -5, 18, 13, '#f59e0b'); E(-6, -9, 6, 3.4, 'rgba(255,255,255,.75)', -.4); },
      pudding() { PL(); E(0, 16, 50, 16, 'rgba(146,64,14,.45)'); P([[-36, 16], [-26, -22], [26, -22], [36, 16]], '#f6cf5a'); E(0, 16, 36, 12, '#f6cf5a'); E(0, -22, 26, 9, '#5b2e0e'); E(-6, -24, 12, 3.4, 'rgba(255,255,255,.3)'); Q(-22, -20, -27, -4, -24, 6, '#5b2e0e', 5); Q(18, -20, 22, -8, 20, 0, '#5b2e0e', 4); P([[-30, 0], [-26, -16], [-20, -18], [-24, 4]], 'rgba(255,255,255,.3)'); },
      chawan() { E(0, 26, 62, 20, 'rgba(60,30,0,.16)'); P([[-46, -14], [46, -14], [36, 30], [-36, 30]], '#c7d2fe'); E(0, 30, 36, 10, '#c7d2fe'); for (let i = -2; i <= 2; i++) E(i * 17, 10, 5, 5, '#6366f1'); E(0, -14, 46, 16, '#e0e7ff'); E(0, -14, 41, 13, '#fdf2b3'); E(-12, -17, 18, 5, 'rgba(255,255,255,.5)'); E(12, -12, 9, 5, '#f3dcc4'); leafy(-8, -12, .5); E(-20, -10, 6, 4, '#fb7185'); },
      cupcake() { PL(); [[-32, 6], [32, 8]].forEach((q, j) => { P([[q[0] - 22, q[1] - 6], [q[0] + 22, q[1] - 6], [q[0] + 16, q[1] + 26], [q[0] - 16, q[1] + 26]], o.mushi ? '#fbcfe8' : '#fecaca'); for (let i = -3; i <= 3; i++) L([[q[0] + i * 6, q[1] - 4], [q[0] + i * 4.6, q[1] + 25]], 'rgba(255,255,255,.7)', 1.6); E(q[0], q[1] - 12, 27, 19, o.mushi ? '#eadc9a' : '#b9722d'); E(q[0], q[1] - 14, 26, 18, o.c); E(q[0] - 8, q[1] - 22, 10, 5, 'rgba(255,255,255,.35)'); if (o.mushi) { Q(q[0] - 10, q[1] - 20, q[0], q[1] - 14, q[0] + 2, q[1] - 26, '#e2c66a', 2); Q(q[0], q[1] - 14, q[0] + 8, q[1] - 16, q[0] + 12, q[1] - 22, '#e2c66a', 2); } else for (let i = 0; i < 5; i++) E(q[0] - 14 + hh(i + j * 9) * 28, q[1] - 22 + hh(i + 3) * 12, 2.4, 1.8, '#5b2e0e'); }); },
      jagabutter() { PL(); [[-30, 2], [32, 4]].forEach(q => { E(q[0], q[1] + 4, 32, 25, '#9a733a'); E(q[0], q[1], 32, 25, '#d9b26f'); E(q[0], q[1] - 3, 25, 18, '#fff3c4'); L([[q[0] - 18, q[1] - 3], [q[0] + 18, q[1] - 3]], '#e7cf8a', 2); L([[q[0], q[1] - 16], [q[0], q[1] + 10]], '#e7cf8a', 2); E(q[0], q[1] - 3, 15, 9, 'rgba(253,224,71,.7)'); P([[q[0] - 8, q[1] - 6], [q[0] + 2, q[1] - 10], [q[0] + 9, q[1] - 5], [q[0] - 1, q[1] - 1]], '#fef08a', '#eab308', 1); }); },
      agepan() { PL(); c.save(); c.translate(X(0), Y(0)); c.rotate(-.2); el(c, 0, 4 * u, 62 * u, 24 * u, '#7a4a1c'); el(c, 0, 0, 62 * u, 23 * u, '#b9722d'); el(c, -6 * u, -6 * u, 46 * u, 11 * u, '#d08e45'); c.restore(); for (let i = 0; i < 70; i++) { const a = hh(i) * TAU, q = Math.sqrt(hh(i + 50)); E(Math.cos(a) * q * 56, Math.sin(a) * q * 20 - Math.cos(a) * q * 10, 1.8, 1.4, i % 4 ? '#fffbea' : '#f5deb3'); } for (let i = 0; i < 14; i++) E(-66 + hh(i + 3) * 132, 24 + hh(i + 6) * 12, 1.6, 1.2, '#f5deb3'); },
      drink() { E(0, 44, 40, 12, 'rgba(60,30,0,.16)'); P([[-32, -40], [32, -40], [24, 44], [-24, 44]], 'rgba(226,232,240,.55)', '#cbd5e1', 2); P([[-30, -24], [30, -24], [23.5, 42], [-23.5, 42]], o.c); E(0, -24, 30, 7, '#fffdf5'); for (let i = 0; i < 6; i++) E(-20 + hh(i) * 40, -25 + hh(i + 3) * 4, 4, 2.4, 'rgba(255,255,255,.9)'); if (o.mix) for (let i = 0; i < 9; i++) E(-18 + hh(i + 9) * 36, -8 + hh(i + 4) * 44, 2.2, 2.2, '#f87171'); L([[10, -62], [2, 30]], '#ef4444', 5); L([[9.2, -54], [8.4, -46]], '#fff', 5); L([[7.4, -36], [6.6, -28]], '#fff', 5); P([[-27, -36], [-22, 20], [-18, 20], [-22, -36]], 'rgba(255,255,255,.5)'); E(-30, -44, 13, 9, '#fde047'); E(-30, -44, 9, 6, '#fef9c3'); },
      salad() { BW('#a7f3d0', '#d9f5c5'); for (let i = 0; i < 26; i++) { const a = hh(i) * TAU, q = Math.sqrt(hh(i + 9)) * 62; E(Math.cos(a) * q, -2 + Math.sin(a) * q * .58, 14, 7, ['#86c66a', '#b7e08f', '#d9f0c0'][i % 3], hh(i + 2) * 3); } for (let i = 0; i < 12; i++) Q(-50 + hh(i + 31) * 90, -22 + hh(i + 35) * 40, -40 + hh(i + 32) * 90, -30 + hh(i + 36) * 50, -40 + hh(i + 33) * 90, -20 + hh(i + 37) * 40, '#f97316', 2.6);
        if (o.k === 'ringo') { for (let i = 0; i < 6; i++) { const a = i * 1.05; c.save(); c.translate(X(Math.cos(a) * 36), Y(-2 + Math.sin(a) * 20)); c.rotate(a); c.fillStyle = '#dc2626'; c.beginPath(); c.moveTo(-13 * u, -4 * u); c.quadraticCurveTo(0, 14 * u, 13 * u, -4 * u); c.closePath(); c.fill(); c.fillStyle = '#fef3c7'; c.beginPath(); c.moveTo(-11 * u, -4 * u); c.quadraticCurveTo(0, 9 * u, 11 * u, -4 * u); c.closePath(); c.fill(); c.restore(); } }
        else { [[-34, -12], [30, -14], [0, 16], [44, 10]].forEach(q => { c.fillStyle = '#dc2626'; c.beginPath(); c.moveTo(X(q[0] - 12), Y(q[1] - 4)); c.quadraticCurveTo(X(q[0]), Y(q[1] + 14), X(q[0] + 12), Y(q[1] - 4)); c.closePath(); c.fill(); E(q[0], q[1] - 2, 6, 2.4, '#fca5a5'); }); }
        if (o.k === 'tofu') [[-12, -8], [14, 2], [-30, 12]].forEach(q => { B(q[0] - 9, q[1] - 6, 18, 15, 3, '#d6d3c4'); B(q[0] - 9, q[1] - 8, 18, 14, 3, '#fffdf5'); }); },
      sandwich() { PL(); [[-30, 4, -1], [30, 4, 1]].forEach(q => { const s = q[2]; P([[q[0] - 30, q[1] + 24], [q[0] + 30, q[1] + 24], [q[0] + s * 5, q[1] - 32]], '#c98a3c'); P([[q[0] - 25, q[1] + 22], [q[0] + 25, q[1] + 22], [q[0] + s * 5, q[1] - 26]], '#fffaf0'); L([[q[0] - 29, q[1] + 27], [q[0] + 29, q[1] + 27]], '#dc2626', 5); L([[q[0] - 29, q[1] + 32], [q[0] + 29, q[1] + 32]], '#fbbf24', 5); P([[q[0] - 30, q[1] + 35], [q[0] + 30, q[1] + 35], [q[0] + 30, q[1] + 40], [q[0] - 30, q[1] + 40]], '#f3e3c3', '#c98a3c', 1.2); }); leafy(0, -26, .8); },
      fruit() { PL(); for (let i = 0; i < 5; i++) { const a = -2.6 + i * .5; c.save(); c.translate(X(-22 + Math.cos(a) * 30), Y(-2 + Math.sin(a) * 22)); c.rotate(a + 1.57); c.fillStyle = '#dc2626'; c.beginPath(); c.moveTo(-18 * u, -5 * u); c.quadraticCurveTo(0, 20 * u, 18 * u, -5 * u); c.closePath(); c.fill(); c.fillStyle = '#fef3c7'; c.beginPath(); c.moveTo(-15 * u, -5 * u); c.quadraticCurveTo(0, 13 * u, 15 * u, -5 * u); c.closePath(); c.fill(); c.restore(); } [[20, -14], [42, -4], [26, 8], [50, 16], [8, 20], [32, 26]].forEach(q => { E(q[0], q[1] + 2, 12, 8, '#e3b40a'); E(q[0], q[1], 12, 8, '#fef3c7'); E(q[0], q[1], 9, 6, '#fde68a'); E(q[0], q[1], 2, 1.4, '#a16207'); }); },
      caprese() { PL(); for (let i = 0; i < 9; i++) { const a = Math.PI + i * (Math.PI / 8) * 1.0, dx = Math.cos(a) * 46, dy = 8 + Math.sin(a) * 26; if (i % 2) { E(dx, dy + 2, 17, 12, '#d6a906'); E(dx, dy, 17, 12, '#fde68a'); } else { E(dx, dy + 2, 17, 12, '#991b1b'); E(dx, dy, 17, 12, '#dc2626'); E(dx, dy, 9, 6, '#f87171'); } } leafy(0, 18, 1); },
      rounds() {
        PL(); const n = o.n, big = { nikuman: 1, korokke: 1, kakiage: 1, donut: 1 }[o.k], pos = ring(n, big ? 36 : 42, big ? 18 : 22);
        if (o.k === 'korokke' || o.k === 'karaage') cab(40, -22, 26);
        pos.forEach((q, i) => { const a = q[0] + (o.k === 'korokke' || o.k === 'karaage' ? -10 : 0), b = q[1];
          switch (o.k) {
            case 'cookie': E(a, b + 3, 20, 14, '#a8742f'); E(a, b, 20, 14, '#dcab63'); for (let k = 0; k < 4; k++) E(a - 9 + hh(i * 5 + k) * 18, b - 6 + hh(i * 3 + k) * 12, 2.6, 2, '#5b2e0e'); break;
            case 'gyoza': c.save(); c.translate(X(a), Y(b)); c.rotate(-.5 + i * .1); c.fillStyle = '#e7d3a8'; c.beginPath(); c.moveTo(-24 * u, 5 * u); c.quadraticCurveTo(0, -24 * u, 24 * u, 5 * u); c.quadraticCurveTo(0, 13 * u, -24 * u, 5 * u); c.fill(); c.fillStyle = '#b9722d'; c.beginPath(); c.moveTo(-20 * u, 5 * u); c.quadraticCurveTo(0, -8 * u, 20 * u, 5 * u); c.quadraticCurveTo(0, 12 * u, -20 * u, 5 * u); c.fill(); c.strokeStyle = '#cdb98c'; c.lineWidth = Math.max(.6, 1.4 * u); for (let k = -3; k <= 3; k++) { c.beginPath(); c.moveTo(k * 5.4 * u, (-9 + Math.abs(k) * 2.6) * u); c.lineTo(k * 6 * u, (-3 + Math.abs(k) * 2) * u); c.stroke(); } c.restore(); break;
            case 'sweet': c.save(); c.translate(X(a), Y(b)); c.rotate(.3); el(c, 0, 3 * u, 23 * u, 13 * u, '#c79a2c'); el(c, 0, 0, 23 * u, 13 * u, '#f6cf5a'); el(c, 0, -2 * u, 16 * u, 7 * u, '#b8742a'); el(c, -4 * u, -4 * u, 7 * u, 2.4 * u, 'rgba(255,255,255,.35)'); el(c, 0, -2 * u, 2 * u, 1.4 * u, '#1f2937'); c.restore(); break;
            case 'karaage': E(a, b + 4, 20, 14, '#6b3d12'); [[0, 0, 19, 14], [-8, -4, 11, 9], [8, -3, 11, 9], [2, 5, 12, 8]].forEach((z, k) => E(a + z[0], b + z[1], z[2], z[3], k % 2 ? '#c27a2b' : '#a8621d')); E(a - 5, b - 6, 6, 3, 'rgba(255,220,150,.5)'); break;
            case 'korokke': E(a, b + 4, 27, 18, '#7a4a1c'); E(a, b, 27, 18, '#c8842e'); for (let k = 0; k < 14; k++) E(a - 20 + hh(i * 7 + k) * 40, b - 12 + hh(i * 5 + k) * 24, 2.2, 1.6, k % 2 ? '#e9b45f' : '#a8621d'); break;
            case 'imoten': c.save(); c.translate(X(a), Y(b)); c.rotate(i * .7); el(c, 0, 3 * u, 23 * u, 15 * u, '#c9a24a'); el(c, 0, 0, 23 * u, 15 * u, '#f3dc94'); el(c, 0, 0, 15 * u, 9 * u, '#f6cf5a'); c.strokeStyle = '#9d2f5f'; c.lineWidth = Math.max(.6, 2.6 * u); c.beginPath(); c.ellipse(0, 0, 15 * u, 9 * u, 0, 0, TAU); c.stroke(); for (let k = 0; k < 8; k++) el(c, Math.cos(k * .8) * 21 * u, Math.sin(k * .8) * 13 * u, 3.4 * u, 2.6 * u, '#f8e8b0'); c.restore(); break;
            case 'kakiage': E(a, b + 4, 26, 16, '#b98a3a'); E(a, b, 26, 16, '#f0d68a'); for (let k = 0; k < 12; k++) { const t = hh(i * 9 + k) * TAU; Q(a + Math.cos(t) * 20, b + Math.sin(t) * 12, a + hh(k) * 10 - 5, b + hh(k + 2) * 8 - 4, a - Math.cos(t + 1) * 18, b - Math.sin(t + 1) * 10, k % 3 ? '#f97316' : '#fef3c7', 3); } break;
            case 'donut': E(a, b + 4, 25, 16, '#7a4a1c'); E(a, b, 25, 16, '#c98538'); E(a, b - 2, 22, 12, '#dd9e52'); E(a, b, 8, 4.6, '#7a4a1c'); E(a, b + 1.5, 7, 3.6, '#ffffff'); for (let k = 0; k < 16; k++) { const t = hh(i * 9 + k) * TAU; E(a + Math.cos(t) * 16, b - 1 + Math.sin(t) * 9, 1.6, 1.2, '#fffbea'); } break;
            case 'daigaku': c.save(); c.translate(X(a), Y(b)); c.rotate(i * 1.1); rr(c, -15 * u, -9 * u, 30 * u, 21 * u, 5 * u, '#9d2f5f'); rr(c, -15 * u, -9 * u, 30 * u, 17 * u, 5 * u, '#e9a93a'); el(c, -3 * u, -3 * u, 9 * u, 3 * u, 'rgba(255,255,255,.55)'); for (let k = 0; k < 4; k++) el(c, (-9 + k * 6) * u, (2 - (k % 2) * 5) * u, 1.6 * u, 1 * u, '#1f2937', k); c.restore(); break;
            case 'manju': E(a, b + 3, 22, 16, '#cdb46a'); E(a, b, 22, 16, '#f6e7a8'); [[-8, -4], [6, -6], [0, 5], [10, 4], [-11, 5]].forEach((z, k) => { B(a + z[0] - 5, b + z[1] - 4, 10, 9, 2, k % 2 ? '#9d2f5f' : '#e9a93a'); B(a + z[0] - 4, b + z[1] - 4, 8, 6, 2, '#f6cf5a'); }); break;
            case 'shumai': E(a, b + 3, 17, 13, '#c9b27a'); E(a, b, 17, 13, '#f4e6bd'); for (let k = 0; k < 8; k++) L([[a + Math.cos(k * .785) * 16, b + Math.sin(k * .785) * 12], [a + Math.cos(k * .785) * 8, b + Math.sin(k * .785) * 6]], '#d9c595', 1.4); E(a, b - 1, 8, 6, '#d9a48f'); E(a, b - 2, 4, 3.2, '#22c55e'); break;
            case 'nikuman': E(a, b + 4, 28, 20, '#cfc8b8'); E(a, b, 28, 20, '#fffaf0'); E(a - 8, b - 8, 10, 5, 'rgba(255,255,255,.9)'); for (let k = 0; k < 7; k++) { const t = k * .9; Q(a, b - 4, a + Math.cos(t) * 10, b - 4 + Math.sin(t) * 7, a + Math.cos(t + .5) * 18, b - 4 + Math.sin(t + .5) * 12, '#d9d2c2', 1.6); } E(a, b - 4, 3, 2.2, '#cfc8b8'); break;
          } });
        if (o.k === 'gyoza') { E(58, 22, 14, 9, '#f8fafc'); E(58, 21, 11, 7, '#3f1d0b'); }
        if (o.k === 'shumai') leafy(60, 22, .7);
        if (o.k === 'daigaku') for (let i = 0; i < 6; i++) E(-40 + hh(i) * 80, 20 + hh(i + 4) * 12, 8, 3, 'rgba(217,119,6,.35)');
      },
      nazo() { PL(); const wob = RM ? 0 : Math.sin(tt * 3) * 2; E(0, 8, 52, 26, '#5b4b8a'); for (let i = 0; i < 7; i++) { const a = i * .9; E(Math.cos(a) * 30, 2 + Math.sin(a) * 14 + wob * (i % 2 ? 1 : -1) * .4, 22, 15, i % 2 ? '#8b7fb8' : '#7a6daa'); } E(0, -2 + wob * .3, 34, 20, '#9d91c9'); E(-10, -10, 12, 5, 'rgba(255,255,255,.3)'); [[-30, -18, '#22c55e'], [28, -14, '#f97316'], [-4, -26, '#fde047']].forEach((q, i) => E(q[0], q[1] - (RM ? 0 : fr(tt * .5 + i * .3) * 8), 5, 5, q[2])); c.fillStyle = '#fff'; c.font = `900 ${Math.max(9, 30 * u)}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('？', X(0), Y(-1 + wob * .3)); },
    };
    (T[d[0]] || T.nazo)();
  }

  // ---------- 台所の場面 ----------
  const cv = $('rkCv');
  function steam(c, x, y, wd, ht, n, str) { for (let k = 0; k < n; k++) { const ph = RM ? fr(k * .31 + .2) : fr(TT * .42 * (.7 + .6 * fr(k * .618)) + k * .37), vx = x + (fr(k * .754 + .3) - .5) * wd + Math.sin(ph * 6 + k) * wd * .06, vy = y - ph * ht; c.fillStyle = 'rgba(255,255,255,' + (str * (1 - ph) * (.3 + .7 * Math.min(1, ph * 5))) + ')'; c.beginPath(); c.arc(vx, vy, 4 + ph * wd * .09, 0, TAU); c.fill(); } }
  function flames(c, cx, y, wd, on) { if (!on) return; const n = 9; for (let i = 0; i < n; i++) { const fx = cx - wd / 2 + (i + .5) * wd / n, fl = RM ? .8 : .7 + .3 * Math.sin(TT * 11 + i * 2.1), hgt = wd * .09 * fl; c.fillStyle = '#f97316'; c.beginPath(); c.moveTo(fx - wd * .035, y); c.quadraticCurveTo(fx, y - hgt * 2, fx + wd * .035, y); c.fill(); c.fillStyle = '#60a5fa'; c.beginPath(); c.moveTo(fx - wd * .022, y); c.quadraticCurveTo(fx, y - hgt * 1.1, fx + wd * .022, y); c.fill(); } }
  // 入れ物をかいて、中身を置く場所（だ円）を返す
  function vessel(c, m, cx, vy, R, o) {
    o = o || {}; let inn;
    if (m === 'yaku') { el(c, cx, vy + R * .12, R, R * .34, '#0f172a'); rr(c, cx + R * .9, vy - R * .04, R * .78, R * .13, R * .06, '#7c2d12'); el(c, cx, vy, R, R * .34, '#475569'); el(c, cx, vy + R * .03, R * .9, R * .28, '#1f2937'); el(c, cx - R * .3, vy - R * .05, R * .3, R * .07, 'rgba(255,255,255,.08)'); inn = { x: cx, y: vy + R * .04, rx: R * .78, ry: R * .22 }; }
    else if (m === 'niru' || m === 'ageru') { const col = m === 'niru' ? '#dc2626' : '#1f2937', rim = m === 'niru' ? '#f87171' : '#4b5563', liq = m === 'niru' ? (o.liq || '#e9c98a') : '#eab308';
      rr(c, cx - R * 1.08, vy + R * .08, R * .3, R * .1, R * .04, '#111827'); rr(c, cx + R * .78, vy + R * .08, R * .3, R * .1, R * .04, '#111827');
      c.fillStyle = col; c.beginPath(); c.moveTo(cx - R * .86, vy); c.lineTo(cx - R * .8, vy + R * .56); c.ellipse(cx, vy + R * .56, R * .8, R * .22, 0, Math.PI, 0, true); c.lineTo(cx + R * .86, vy); c.closePath(); c.fill();
      el(c, cx - R * .5, vy + R * .3, R * .08, R * .2, 'rgba(255,255,255,.18)'); el(c, cx, vy, R * .86, R * .28, rim); el(c, cx, vy + R * .02, R * .78, R * .23, '#111827'); el(c, cx, vy + R * .05, R * .75, R * .2, liq); el(c, cx - R * .2, vy, R * .3, R * .05, 'rgba(255,255,255,.3)'); inn = { x: cx, y: vy + R * .05, rx: R * .66, ry: R * .16 }; }
    else if (m === 'musu') { c.fillStyle = '#64748b'; c.beginPath(); c.moveTo(cx - R * .82, vy + R * .1); c.lineTo(cx - R * .76, vy + R * .56); c.ellipse(cx, vy + R * .56, R * .76, R * .2, 0, Math.PI, 0, true); c.lineTo(cx + R * .82, vy + R * .1); c.closePath(); c.fill();
      rr(c, cx - R * .84, vy - R * .26, R * 1.68, R * .42, R * .03, '#c98a45'); c.fillStyle = '#d9a55c'; c.fillRect(cx - R * .84, vy - R * .2, R * 1.68, R * .06); c.fillRect(cx - R * .84, vy + R * .02, R * 1.68, R * .06); el(c, cx, vy + R * .16, R * .84, R * .2, '#c98a45');
      el(c, cx, vy - R * .26, R * .84, R * .26, '#e7bd8c'); el(c, cx, vy - R * .25, R * .75, R * .21, '#fdf6e3'); for (let i = -3; i <= 3; i++) { c.strokeStyle = 'rgba(180,140,80,.35)'; c.lineWidth = 1; c.beginPath(); c.moveTo(cx + i * R * .2, vy - R * .44); c.lineTo(cx + i * R * .2, vy - R * .06); c.stroke(); }
      inn = { x: cx, y: vy - R * .25, rx: R * .62, ry: R * .16 }; }
    else if (m === 'mazeru') { c.fillStyle = '#94a3b8'; c.beginPath(); c.moveTo(cx - R * .92, vy); c.quadraticCurveTo(cx - R * .8, vy + R * .78, cx, vy + R * .78); c.quadraticCurveTo(cx + R * .8, vy + R * .78, cx + R * .92, vy); c.closePath(); c.fill(); el(c, cx - R * .45, vy + R * .36, R * .1, R * .22, 'rgba(255,255,255,.3)', .5);
      el(c, cx, vy, R * .92, R * .3, '#e2e8f0'); el(c, cx, vy + R * .02, R * .84, R * .25, '#cbd5e1'); el(c, cx, vy + R * .05, R * .78, R * .21, '#f8fafc'); inn = { x: cx, y: vy + R * .06, rx: R * .62, ry: R * .16 }; }
    else { rr(c, cx - R * 1.08, vy - R * .2, R * 2.16, R * .56, R * .08, '#b98548'); rr(c, cx - R * 1.08, vy - R * .26, R * 2.16, R * .54, R * .08, '#e0b77a'); for (let i = 0; i < 4; i++) { c.strokeStyle = 'rgba(146,84,30,.25)'; c.lineWidth = 1.2; c.beginPath(); c.moveTo(cx - R * .98, vy - R * .16 + i * R * .11); c.quadraticCurveTo(cx, vy - R * .2 + i * R * .11, cx + R * .98, vy - R * .14 + i * R * .11); c.stroke(); } el(c, cx + R * .92, vy - R * .16, R * .04, R * .04, '#8a5a2b'); inn = { x: cx, y: vy, rx: R * .82, ry: R * .17 }; }
    return inn;
  }
  function lid(c, cx, vy, R, lift) { const y = vy - R * .26 - lift; c.fillStyle = '#b9773a'; c.beginPath(); c.ellipse(cx, y, R * .86, R * .46, 0, Math.PI, 0); c.closePath(); c.fill(); el(c, cx, y, R * .86, R * .12, '#c98a45'); c.strokeStyle = 'rgba(120,70,20,.4)'; c.lineWidth = 1.2; for (let i = 1; i <= 3; i++) { c.beginPath(); c.ellipse(cx, y, R * .86 * i / 4, R * .46 * i / 4 + R * .02, 0, Math.PI, 0); c.stroke(); } el(c, cx, y - R * .46, R * .1, R * .05, '#7c2d12'); }
  function drawScene() {
    const [w, h, c] = fit(cv), m = st.method, M = METI[m], cy = h * .66, cx = w / 2, R = Math.min(w * .27, h * .27), vy = cy - R * (m === 'sonomama' ? .02 : m === 'yaku' ? .2 : m === 'mazeru' ? .7 : .52);
    // かべ・まど・たな
    const g = c.createLinearGradient(0, 0, 0, cy); g.addColorStop(0, '#fff7ed'); g.addColorStop(1, '#fde8cc'); c.fillStyle = g; c.fillRect(0, 0, w, cy);
    c.strokeStyle = 'rgba(234,88,12,.09)'; c.lineWidth = 1; const ts = Math.max(26, w / 16); c.beginPath(); for (let x = 0; x < w; x += ts) { c.moveTo(x, 0); c.lineTo(x, cy); } for (let y = cy; y > 0; y -= ts) { c.moveTo(0, y); c.lineTo(w, y); } c.stroke();
    const wx = w * .06, wy = h * .07, ww = Math.min(w * .22, 150), wh = h * .22; rr(c, wx - 4, wy - 4, ww + 8, wh + 8, 6, '#fff'); const sg = c.createLinearGradient(0, wy, 0, wy + wh); sg.addColorStop(0, '#7dd3fc'); sg.addColorStop(1, '#e0f2fe'); c.fillStyle = sg; c.fillRect(wx, wy, ww, wh); el(c, wx + ww * .3 + (RM ? 0 : Math.sin(TT * .1) * 6), wy + wh * .35, ww * .2, wh * .12, 'rgba(255,255,255,.9)'); el(c, wx + ww * .7, wy + wh * .6, ww * .16, wh * .1, 'rgba(255,255,255,.8)'); c.fillStyle = '#fff'; c.fillRect(wx + ww / 2 - 2, wy, 4, wh); c.fillRect(wx, wy + wh / 2 - 2, ww, 4);
    const sx = w * .7, sy = h * .2, sw2 = w * .25; rr(c, sx, sy, sw2, 6, 3, '#b98548'); [['#fca5a5', .12], ['#86efac', .42], ['#fde68a', .72]].forEach((q, i) => { const jx = sx + sw2 * q[1], jw = sw2 * .17, jh = h * .075 + (i % 2) * 6; rr(c, jx, sy - jh, jw, jh, 4, 'rgba(255,255,255,.85)'); rr(c, jx + 2, sy - jh * .62, jw - 4, jh * .6, 3, q[0]); rr(c, jx - 1, sy - jh - 4, jw + 2, 6, 2, '#94a3b8'); });
    // 台
    c.fillStyle = '#d9a66f'; c.fillRect(0, cy, w, h - cy); c.fillStyle = '#eac290'; c.fillRect(0, cy, w, 7); c.strokeStyle = 'rgba(146,84,30,.16)'; c.lineWidth = 1.4; for (let i = 1; i < 5; i++) { c.beginPath(); c.moveTo(0, cy + (h - cy) * i / 5); c.quadraticCurveTo(w / 2, cy + (h - cy) * i / 5 + 5, w, cy + (h - cy) * i / 5 - 2); c.stroke(); }
    const sel = st.phase === 'idle' ? st.sel : (st.res ? st.res.ings : st.sel), n = sel.length, t = st.t;
    const heatOn = M.hot && st.phase === 'anim' && t > T_DROP * .5;
    if (st.phase !== 'done') {
      // コンロ
      if (M.hot) { rr(c, cx - R * 1.25, cy - R * .12, R * 2.5, R * .3, R * .08, '#334155'); el(c, cx, cy - R * .03, R * .95, R * .16, '#1e293b'); flames(c, cx, cy - R * .02, R * 1.3, heatOn); for (let i = 0; i < 2; i++) { el(c, cx - R * .95 + i * R * 1.9, cy + R * .1, R * .08, R * .05, heatOn ? '#f97316' : '#94a3b8'); } }
      const p = st.phase === 'anim' ? clamp((t - T_DROP) / T_COOK, 0, 1) : 0, cooking = st.phase === 'anim' && t >= T_DROP;
      const liq = m === 'niru' ? (st.res && st.res.known && RECI[st.res.id].d[1].liq) || (st.res && st.res.known && RECI[st.res.id].d[1].soup) || '#e9c98a' : null;
      const inn = vessel(c, m, cx, vy, R, { liq });
      const sR = R * (n <= 2 ? .25 : n === 3 ? .22 : .2);
      // 材料（台の上 → 入れ物の中）
      const home = i => [w * (n === 1 ? .5 : .14 + .72 * (n < 2 ? .5 : i / (n - 1))), cy + (h - cy) * .56];
      const inside = i => { const a = (n ? i / n : 0) * TAU + .6 + (cooking && m === 'mazeru' && !RM ? (t - T_DROP) * 3.2 : 0), q = n === 1 ? 0 : .52; return [inn.x + Math.cos(a) * inn.rx * q, inn.y + Math.sin(a) * inn.ry * q - sR * .25]; };
      c.save();
      if (st.phase === 'anim') { c.beginPath(); c.rect(0, 0, w, h); }
      sel.forEach((id, i) => {
        const hm = home(i), tg = inside(i); let px = hm[0], py = hm[1], sc = Math.min(sR * 1.25, (h - cy) * .3, w * .1);
        if (st.phase === 'anim') { const u = sm((t - i * .16) / .75); px = lerp(hm[0], tg[0], u); py = lerp(hm[1], tg[1], u) - Math.sin(u * Math.PI) * h * .3; sc = lerp(sc, sR, u);
          if (cooking && !RM) { if (m === 'yaku') py -= Math.abs(Math.sin(TT * 9 + i * 1.7)) * 2.2; if (m === 'niru' || m === 'ageru') py += Math.sin(TT * 5 + i * 2) * 1.6; }
          if (m === 'musu' && t > T_DROP + .25) return; }
        else { el(c, px, py + sc * .85, sc * .9, sc * .22, 'rgba(60,30,0,.16)'); }
        spr(c, id, px, py, sc);
      });
      c.restore();
      if (cooking) {
        // 入れ物の中の変化
        c.save(); c.beginPath(); c.ellipse(inn.x, inn.y, inn.rx * 1.18, inn.ry * 1.25, 0, 0, TAU); c.clip();
        if (m === 'yaku') { el(c, inn.x, inn.y, inn.rx * 1.2, inn.ry * 1.3, 'rgba(146,84,30,' + (.34 * p) + ')'); for (let k = 0; k < 14; k++) { const ph = RM ? fr(k * .37) : fr(TT * 2.4 + k * .37), a = fr(k * .618) * TAU; el(c, inn.x + Math.cos(a) * inn.rx * .9, inn.y + Math.sin(a) * inn.ry * .9 - ph * 12, 1.6, 1.6, 'rgba(253,224,71,' + (1 - ph) + ')'); } }
        if (m === 'niru') { c.globalAlpha = .55; el(c, inn.x, inn.y + inn.ry * .35, inn.rx * 1.2, inn.ry * 1.1, liq); c.globalAlpha = 1; }
        if (m === 'ageru') { c.globalAlpha = .5 + .2 * p; el(c, inn.x, inn.y + inn.ry * .35, inn.rx * 1.2, inn.ry * 1.1, '#d99a1c'); c.globalAlpha = 1; }
        if (m === 'niru' || m === 'ageru') { const nb = m === 'ageru' ? 34 : 16; for (let k = 0; k < nb; k++) { const ph = RM ? fr(k * .37) : fr(TT * (m === 'ageru' ? 2.6 : 1.3) * (.7 + .6 * fr(k * .3)) + k * .37), a = fr(k * .618) * TAU, q = Math.sqrt(fr(k * .414 + .1)); c.strokeStyle = 'rgba(255,255,255,' + (.9 * (1 - ph)) + ')'; c.lineWidth = 1.2; c.beginPath(); c.arc(inn.x + Math.cos(a) * inn.rx * q, inn.y + Math.sin(a) * inn.ry * q, 1.5 + ph * (m === 'ageru' ? 3 : 5.5), 0, TAU); c.stroke(); } }
        if (m === 'mazeru') { c.strokeStyle = 'rgba(148,163,184,.5)'; c.lineWidth = 2; for (let k = 0; k < 3; k++) { c.beginPath(); c.ellipse(inn.x, inn.y, inn.rx * (.3 + k * .28), inn.ry * (.3 + k * .28), 0, (RM ? 0 : t * 4) + k, (RM ? 0 : t * 4) + k + 2.2); c.stroke(); } }
        c.restore();
        if (m === 'mazeru') { const a = RM ? 1 : t * 4; c.strokeStyle = '#a16207'; c.lineWidth = Math.max(4, R * .06); c.lineCap = 'round'; c.beginPath(); c.moveTo(inn.x + Math.cos(a) * inn.rx * .5, inn.y + Math.sin(a) * inn.ry * .5); c.lineTo(inn.x + Math.cos(a) * inn.rx * .2 + R * .5, inn.y - R * .9); c.stroke(); el(c, inn.x + Math.cos(a) * inn.rx * .5, inn.y + Math.sin(a) * inn.ry * .5, R * .09, R * .05, '#ca8a04'); }
        if (m === 'sonomama') { const kx = inn.x + inn.rx * .75, ky = inn.y - R * .28 - (RM ? 0 : Math.abs(Math.sin(t * 9)) * R * .22); c.fillStyle = '#e2e8f0'; c.beginPath(); c.moveTo(kx - R * .42, ky + R * .2); c.lineTo(kx + R * .1, ky + R * .2); c.lineTo(kx + R * .1, ky + R * .02); c.quadraticCurveTo(kx - R * .3, ky, kx - R * .42, ky + R * .2); c.fill(); rr(c, kx + R * .1, ky + R * .04, R * .3, R * .1, R * .04, '#1f2937'); }
        if (m === 'musu') { lid(c, cx, vy, R, 0); steam(c, cx - R * .8, vy - R * .2, R * .5, h * .34, 7, .8); steam(c, cx + R * .8, vy - R * .2, R * .5, h * .34, 7, .8); }
        if (m === 'niru') steam(c, cx, vy - R * .1, R * 1.2, h * .34, 10, .7);
        if (m === 'yaku') steam(c, cx, vy - R * .1, R * 1.1, h * .26, 6, .35 + .3 * p);
        if (m === 'ageru') steam(c, cx, vy - R * .1, R * 1.0, h * .2, 5, .3);
        // 進みぐあい
        const bw = Math.min(w * .5, 240), bx = cx - bw / 2, by = h - 16; rr(c, bx, by, bw, 8, 4, 'rgba(15,23,42,.18)'); rr(c, bx, by, Math.max(8, bw * p), 8, 4, '#ea580c');
        pill(c, 0, w, M.e + ' ' + M.verb + '…', cx, 20, '#fff', 14);
      } else if (st.phase === 'anim') pill(c, 0, w, M.tool + 'に入れます', cx, 20, '#fff', 14);
      else {
        if (st.warn) pill(c, 0, w, '✋ ' + st.warn, cx, 20, '#fff', 13, 'rgba(185,28,28,.92)');
        else pill(c, 0, w, n < K.MIN ? '材料を2〜4つえらぼう' : M.e + ' 「' + M.n + '」で作る？', cx, 20, '#fff', 14);
        c.fillStyle = 'rgba(15,23,42,.55)'; c.font = `700 ${Math.max(10, Math.min(12, w / 34))}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('▲ ' + M.tool, cx, h - 10);
      }
    } else {
      // できあがり
      const res = st.res, r = res.known ? RECI[res.id] : null, pop = RM ? 1 : (() => { const u = clamp(st.t / .55, 0, 1); return 1 + 2.7 * Math.pow(u - 1, 3) + 1.7 * Math.pow(u - 1, 2); })();
      const PR = Math.min(w * .34, h * .36) * pop, py = cy - PR * .08;
      rr(c, cx - PR * 1.45, py - PR * .82, PR * 2.9, PR * 1.75, 12, 'rgba(255,255,255,.35)'); rr(c, cx - PR * 1.38, py - PR * .76, PR * 2.76, PR * 1.63, 10, res.known ? '#fecaca' : '#ddd6fe'); c.strokeStyle = 'rgba(255,255,255,.55)'; c.lineWidth = 2; c.setLineDash([6, 6]); c.strokeRect(cx - PR * 1.3, py - PR * .68, PR * 2.6, PR * 1.47); c.setLineDash([]);
      if (res.known && !RM) { for (let k = 0; k < 12; k++) { const a = k * TAU / 12 + TT * .15; c.strokeStyle = 'rgba(253,224,71,' + (.5 + .3 * Math.sin(TT * 3 + k)) + ')'; c.lineWidth = 3; c.beginPath(); c.moveTo(cx + Math.cos(a) * PR * 1.08, py + Math.sin(a) * PR * .7); c.lineTo(cx + Math.cos(a) * PR * 1.3, py + Math.sin(a) * PR * .84); c.stroke(); } }
      dish(c, r, cx, py, PR, TT);
      if (METI[res.method].hot) steam(c, cx, py - PR * .3, PR * .9, h * .26, 6, .55);
      if (st.isNew) { const bx = cx + PR * .78, by = py - PR * .62, s = Math.max(15, PR * .2); c.save(); c.translate(bx, by); c.rotate(.2 + (RM ? 0 : Math.sin(TT * 4) * .05)); c.fillStyle = '#facc15'; c.beginPath(); for (let k = 0; k < 20; k++) { const a = k * TAU / 20, q = k % 2 ? s * 1.25 : s * .95; k ? c.lineTo(Math.cos(a) * q, Math.sin(a) * q) : c.moveTo(Math.cos(a) * q, Math.sin(a) * q); } c.closePath(); c.fill(); c.fillStyle = '#7c2d12'; c.font = `900 ${s * .5}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('NEW', 0, 1); c.restore(); }
      pill(c, 0, w, (res.known ? '🎉 できあがり！ ' : '🤔 ') + res.name, cx, 20, '#fff', 15, res.known ? 'rgba(194,65,12,.95)' : 'rgba(91,75,138,.95)');
      pill(c, 0, w, res.kcal + ' kcal ・ ' + ['red', 'yellow', 'green'].map((k, i) => res.colors[k] ? ['🔴', '🟡', '🟢'][i] : '⚪').join(''), cx, h - 18, '#fff', 13);
    }
  }

  // ---------- 小さな絵（ボタン・図鑑） ----------
  function mini(el2, w, h, fn) { const d = Math.min(2, window.devicePixelRatio || 1); el2.width = Math.round(w * d); el2.height = Math.round(h * d); const c = el2.getContext('2d'); c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, w, h); fn(c); }
  function unknownThumb(c) { el(c, 32, 25, 27, 16.5, '#e2e8f0'); el(c, 32, 24, 26, 15.5, '#f8fafc'); c.fillStyle = '#cbd5e1'; c.font = `900 18px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('？', 32, 24); }

  // ---------- 画面 ----------
  function buildUI() {
    $('rkIngs').innerHTML = ING.map(i => `<button type="button" data-id="${i.id}" aria-pressed="false" title="${esc(i.n)}（${COLS[i.col].n}）"><i style="background:${COLS[i.col].c}"></i><canvas aria-hidden="true"></canvas><span>${esc(i.n)}</span></button>`).join('');
    $('rkIngs').querySelectorAll('button').forEach(b => mini(b.querySelector('canvas'), 40, 40, c => spr(c, b.dataset.id, 20, 20, 17)));
    $('rkMethods').innerHTML = MET.map(m => `<button type="button" data-id="${m.id}">${m.e} ${esc(m.n)}</button>`).join('');
    $('rkZk').innerHTML = REC.map(r => `<button type="button" data-id="${r.id}"><canvas aria-hidden="true"></canvas><span></span></button>`).join('');
  }
  function zukan() {
    const n = nFound(); $('rkZkSum').innerHTML = `見つけた料理：<b>${n}</b> / ${REC.length}種類` + (n === REC.length ? '　🏆 ぜんぶ見つけた！' : ''); $('rkProg').style.width = (100 * n / REC.length) + '%';
    $('rkZk').querySelectorAll('button').forEach(b => { const r = RECI[b.dataset.id], got = !!st.found[r.id]; if (b._got === got) return; b._got = got; b.classList.toggle('got', got); b.querySelector('span').textContent = got ? r.n : '？？？'; b.setAttribute('aria-label', got ? r.n : 'まだ見つけていない料理'); mini(b.querySelector('canvas'), 64, 46, c => got ? dish(c, r, 32, 23, 27, 0) : unknownThumb(c)); });
  }
  function ui() {
    $('rkIngs').querySelectorAll('button').forEach(b => { const on = st.sel.indexOf(b.dataset.id) >= 0; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    $('rkMethods').querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.id === st.method));
    const A = K.AMT;
    $('rkTray').innerHTML = st.sel.length ? '<div class="rk-tray">' + st.sel.map(id => { const I = INI[id], a = st.amt[id] || 1, ai = A.indexOf(a); return `<div><b>${esc(I.n)}<small>${Math.round(I.g * a)}g（${a === 1 ? esc(I.unit) : 'ふつうの' + a + '倍'}）</small></b><button type="button" data-a="-1" data-id="${id}" aria-label="${esc(I.n)}をへらす"${ai <= 0 ? ' disabled' : ''}>−</button><button type="button" data-a="1" data-id="${id}" aria-label="${esc(I.n)}をふやす"${ai >= A.length - 1 ? ' disabled' : ''}>＋</button></div>`; }).join('') + '</div>'
      : '<p class="rk-empty">上から材料を2〜4つえらんでください（タップでえらぶ・もう一度タップでもどす）。</p>';
    const ok = st.sel.length >= K.MIN && st.sel.length <= K.MAX && st.phase !== 'anim'; $('rkMake').disabled = !ok;
    $('rkSnd').textContent = st.snd ? '🔊 音：オン' : '🔇 音：オフ'; $('rkSnd').setAttribute('aria-pressed', st.snd ? 'true' : 'false');
    if (st.phase === 'idle' && !st.warn) $('rkNote').textContent = st.sel.length < K.MIN ? 'えらんだ材料：' + st.sel.length + 'つ。あと' + (K.MIN - st.sel.length) + 'つ以上えらぶと作れます。' : 'えらんだ材料：' + st.sel.map(x => INI[x].n).join('＋') + ' ／ 調理法：' + METI[st.method].n + '。「作る！」をおそう。';
    dirty = true;
  }
  const f1 = v => (Math.round(v * 10) / 10).toFixed(1);
  function renderResult() {
    const res = st.res, box = $('rkRes');
    if (!res) { box.innerHTML = '<p class="rk-empty">料理を作ると、ここにエネルギー・たんぱく質・脂質・炭水化物と、赤・黄・緑が出ます。</p>'; return; }
    const M = METI[res.method], lamps = ['r', 'y', 'g'].map((k, i) => { const on = res.colors[['red', 'yellow', 'green'][i]], names = res.ings.filter(x => INI[x].col === k).map(x => INI[x].n); if (k === 'y' && res.method === 'ageru' && !res.unsafe) names.push('あげ油'); return `<div class="${on ? 'on ' + k : ''}"><b>${on ? '●' : '○'} ${COLS[k].n}</b>${COLS[k].role}<em>${names.length ? esc(names.join('・')) : 'なし'}</em></div>`; }).join('');
    if (res.unsafe) { box.innerHTML = `<div class="rk-res"><h3>✋ ${esc(res.name)}</h3><p class="rk-warn">${esc(res.text)}</p><p>${res.danger ? '生の肉や魚、生の小麦粉には、おなかをこわす原因になる菌がついていることがあります。かならず、中まで火を通してから食べます。' : 'この材料は、生のままだとかたくて食べにくく、火を通してから食べるのがふつうです。'}</p></div>`; return; }
    const al = res.allergy.length || res.allergy2.length ? `<p class="rk-al">🖐 <b>食物アレルギーのある人へ</b>：この料理には${res.allergy.length ? '「' + res.allergy.join('・') + '」' : ''}${res.allergy.length && res.allergy2.length ? 'と' : ''}${res.allergy2.length ? '「' + res.allergy2.join('・') + '」' : ''}を使います。食べる前に、おうちの人とたしかめましょう。</p>` : '';
    const rows = res.rows.map(q => `<tr><td>${esc(q.n)}</td><td>${Math.round(q.g)}g</td><td>${Math.round(q.kcal)}</td><td>${f1(q.protein)}</td><td>${f1(q.fat)}</td><td>${f1(q.carb)}</td></tr>`).join('');
    const tip = res.colorCount === 3 ? '🎉 赤・黄・緑が、ぜんぶそろいました！' : 'そろった色：' + res.colorCount + 'つ。' + (!res.colors.green ? '緑（野菜・くだもの）' : !res.colors.red ? '赤（肉・魚・たまご・とうふ・牛乳など）' : '黄（ごはん・パン・めん・いも）') + 'の料理をもう1品合わせると、バランスがよくなります。';
    box.innerHTML = `<div class="rk-res"><h3>${res.known ? '🍽 ' : '🤔 '}${esc(res.name)}</h3>
      <p>${esc(res.ings.map(x => INI[x].n).join('＋'))} → ${M.e} ${esc(M.n)}</p><p>${esc(res.text)}</p>
      ${res.hint ? `<p class="rk-warn" style="background:#ede9fe;color:#4c1d95">${esc(res.hint.text)}</p>` : ''}${res.note ? `<p class="rk-warn">⚠ ${esc(res.note)}</p>` : ''}
      <div class="rk-sum"><div><span>エネルギー</span><b>${res.kcal}</b><small>kcal</small></div><div><span>たんぱく質</span><b>${f1(res.protein)}</b><small>g</small></div><div><span>脂質</span><b>${f1(res.fat)}</b><small>g</small></div><div><span>炭水化物</span><b>${f1(res.carb)}</b><small>g</small></div></div>
      <div class="rk-col">${lamps}</div><p style="font-weight:700">${tip}</p>
      <p class="rk-sci">🔬 <b>「${esc(M.n)}」と、何が起きる？</b> ${esc(M.sci)}</p>${al}
      <div class="rk-tbl"><table><thead><tr><th>材料</th><th>量</th><th>kcal</th><th>たんぱく質 g</th><th>脂質 g</th><th>炭水化物 g</th></tr></thead><tbody>${rows}<tr><th>合計</th><th>${res.grams}g</th><th>${res.kcal}</th><th>${f1(res.protein)}</th><th>${f1(res.fat)}</th><th>${f1(res.carb)}</th></tr></tbody></table></div>
      <p class="rk-hint" style="margin-bottom:0">栄養は、成分表の100gあたりの値×材料の重さで計算しています。材料の重さは設定（めやす）で、調味料や、調理で変わる分は入れていません${res.method === 'ageru' ? '。あげ油は' + K.OIL_G + 'gぶん（設定）を足しています' : ''}。</p></div>`;
  }
  function finish() {
    const res = st.res; st.phase = 'done'; st.t = 0; st.cooked++;
    st.isNew = !!(res.known && !st.found[res.id]); if (st.isNew) { st.found[res.id] = 1; save(); }
    $('rkNote').textContent = res.known ? (st.isNew ? '🎉 新しい料理「' + res.name + '」を見つけた！ 図鑑に登録しました（' + nFound() + '/' + REC.length + '）。' : '「' + res.name + '」ができました（図鑑に登録ずみ）。') : '「' + res.name + '」になりました。' + (res.hint ? res.hint.text : '');
    if (res.known) { tone(660, .14, .14); tone(880, .14, .14, 'sine', .14); tone(1320, .3, .14, 'sine', .28); } else { tone(300, .25, .12, 'triangle'); tone(240, .3, .12, 'triangle', .2); }
    renderResult(); zukan(); ui();
  }
  function make(skip) {
    if (st.phase === 'anim') return null;
    const res = cookCalc(st.sel, st.method, st.amt); st.warn = '';
    if (!res.ok) { st.warn = res.error; $('rkNote').textContent = res.error; dirty = true; return res; }
    st.res = res;
    if (res.unsafe) { st.phase = 'idle'; st.warn = '火を通そう'; $('rkNote').textContent = '✋ ' + res.text; renderResult(); ui(); return res; }
    st.phase = 'anim'; st.t = 0; ui();
    $('rkNote').textContent = METI[st.method].e + ' ' + METI[st.method].tool + 'で' + METI[st.method].verb + '…（絵をタップすると、とばせます）';
    if (st.method === 'yaku' || st.method === 'ageru') noise(1.6, 3200, .07); else if (st.method === 'niru' || st.method === 'musu') noise(1.6, 700, .05);
    if (skip || RM) finish();
    return res;
  }
  function setSel(ids, m) { st.sel = ids.filter(x => INI[x]).slice(0, K.MAX); if (m && METI[m]) st.method = m; st.phase = 'idle'; st.warn = ''; ui(); }

  // ---------- 温度のものさし ----------
  const tcv = $('rkTemp');
  function tempDraw() {
    const [w, h, c] = fit(tcv), T = st.temp, narrow = w < 480; c.clearRect(0, 0, w, h); c.fillStyle = '#fffaf2'; c.fillRect(0, 0, w, h);
    const eggH = narrow ? h * .36 : h, eggW = narrow ? w : w * .3, x0 = (narrow ? 0 : eggW) + 14, x1 = w - 16, yTop = (narrow ? eggH : 0) + 30, X = v => lerp(x0, x1, (v - 20) / 80);
    // フライパンのたまご
    const ex = eggW / 2, ey = eggH * .56, er = Math.min(eggW * .36, eggH * .4); el(c, ex, ey + er * .1, er * 1.12, er * .7, '#0f172a'); el(c, ex, ey, er * 1.12, er * .7, '#475569'); el(c, ex, ey + er * .04, er, er * .6, '#1f2937');
    const wk = sm((T - 58) / 22), yk = sm((T - 65) / 5); c.fillStyle = 'rgba(' + [lerp(250, 255, wk), lerp(240, 255, wk), lerp(200, 250, wk)].map(Math.round).join(',') + ',' + lerp(.28, 1, wk) + ')'; c.beginPath(); for (let k = 0; k <= 40; k++) { const a = k / 40 * TAU, q = 1 + .09 * Math.sin(a * 5 + 1) + .05 * Math.sin(a * 3); const px = ex + Math.cos(a) * er * .78 * q, py = ey + er * .03 + Math.sin(a) * er * .44 * q; k ? c.lineTo(px, py) : c.moveTo(px, py); } c.closePath(); c.fill();
    el(c, ex, ey, er * .27, er * .19, 'rgb(' + [lerp(245, 250, yk), lerp(140, 204, yk), lerp(10, 60, yk)].map(Math.round).join(',') + ')'); el(c, ex - er * .08, ey - er * .06, er * .08, er * .045, 'rgba(255,255,255,' + lerp(.8, .25, yk) + ')');
    if (T >= 60 && !RM) steam(c, ex, ey - er * .3, er * 1.2, eggH * .34, 5, .5 * sm((T - 60) / 40));
    pill(c, 0, eggW, wk < .02 ? '白身：とうめい・黄身：とろとろ' : '白身：' + (wk < .98 ? '固まりはじめ' : '固まった') + '・黄身：' + (yk < .02 ? 'とろとろ' : yk < .98 ? '固まりはじめ' : '固まった'), ex, narrow ? eggH - 12 : h - 16, '#fff', 11.5);
    // ものさし
    const gr = c.createLinearGradient(x0, 0, x1, 0); gr.addColorStop(0, '#60a5fa'); gr.addColorStop(.5, '#fbbf24'); gr.addColorStop(1, '#ef4444'); c.fillStyle = gr; rr(c, x0, yTop - 8, x1 - x0, 10, 5, gr);
    c.fillStyle = '#475569'; c.font = `700 ${narrow ? 10 : 11}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'bottom'; for (let v = 20; v <= 100; v += 10) { c.fillRect(X(v) - .5, yTop - 12, 1, 4); if (!narrow || v % 20 === 0) c.fillText(v + '℃', clamp(X(v), x0 + 12, x1 - 14), yTop - 13); }
    const rowH = Math.min(34, (h - yTop - 12) / TEMPS.length), fs = clamp(rowH * .36, 9.5, 12.5);
    TEMPS.forEach((q, i) => { const y = yTop + 10 + i * rowH, on = T >= q.a, full = T >= q.b || q.b === 100; rr(c, x0, y, x1 - x0, rowH - 6, 6, '#f1f5f9'); c.globalAlpha = on ? 1 : .35; rr(c, X(q.a), y, Math.max(6, X(q.b) - X(q.a)), rowH - 6, 6, q.col); c.globalAlpha = 1;
      c.font = `${on ? 800 : 600} ${fs}px ${FONT}`; c.textBaseline = 'middle'; c.textAlign = 'left'; c.fillStyle = on ? '#7c2d12' : '#64748b'; let s = (on ? '✔ ' : '') + (narrow && q.s ? q.s : q.n); while (c.measureText(s).width > x1 - x0 - 10 && s.length > 6) s = s.slice(0, -2) + '…'; c.fillText(s, x0 + 6, y + (rowH - 6) / 2 + .5); });
    c.strokeStyle = '#0f172a'; c.lineWidth = 2; c.beginPath(); c.moveTo(X(T), yTop - 16); c.lineTo(X(T), yTop + 10 + TEMPS.length * rowH - 4); c.stroke(); c.fillStyle = '#0f172a'; c.beginPath(); c.moveTo(X(T) - 6, yTop - 22); c.lineTo(X(T) + 6, yTop - 22); c.lineTo(X(T), yTop - 13); c.closePath(); c.fill();
  }
  function tempUI() {
    const T = st.temp; $('rkTV').textContent = T + '℃'; const a = [];
    if (T < 58) a.push('まだ、たまごは固まりません');
    if (T >= 58 && T < 80) a.push('白身が固まりはじめています（58〜80℃）'); if (T >= 80) a.push('白身がしっかり固まります');
    if (T >= 65 && T < 70) a.push('黄身が固まっていきます（65〜70℃）'); if (T >= 70) a.push('黄身も固まります');
    if (T >= 60) a.push('でんぷんがやわらかくなりはじめます（60℃付近から）');
    if (T >= 75) a.push('肉は、中心がこの温度で1分以上になるよう火を通します（75℃・1分以上）');
    if (T >= 98) a.push('ごはんをしんまでやわらかくするには、98℃以上で約20分');
    if (T >= 100) a.push('水がふっとうする温度です');
    $('rkTNote').textContent = T + '℃：' + a.join('。') + '。'; tempDraw();
  }

  // ---------- そうさ ----------
  $('rkIngs').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || st.phase === 'anim') return; const id = b.dataset.id, k = st.sel.indexOf(id); st.warn = '';
    if (k >= 0) st.sel.splice(k, 1); else if (st.sel.length >= K.MAX) { st.warn = '材料は4つまで'; $('rkNote').textContent = '材料は4つまでです。べつの材料にしたいときは、えらんだ材料をもう一度タップして、もどしてください。'; dirty = true; return; } else { st.sel.push(id); tone(520 + st.sel.length * 60, .07, .08); }
    st.phase = 'idle'; ui(); });
  $('rkTray').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || st.phase === 'anim') return; const id = b.dataset.id, A = K.AMT, i = clamp(A.indexOf(st.amt[id] || 1) + (+b.dataset.a), 0, A.length - 1); st.amt[id] = A[i];
    if (st.res && !st.res.unsafe && st.phase === 'done' && keyOf(st.res.ings, st.res.method) === keyOf(st.sel, st.method)) { const q = cookCalc(st.sel, st.method, st.amt); if (st.res.hint) q.hint = st.res.hint; st.res = q; renderResult(); } ui(); });
  $('rkMethods').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || st.phase === 'anim') return; st.method = b.dataset.id; st.phase = 'idle'; st.warn = ''; ui(); });
  $('rkMake').addEventListener('click', () => make(false));
  $('rkClear').addEventListener('click', () => { if (st.phase === 'anim') return; st.sel = []; st.amt = {}; st.phase = 'idle'; st.warn = ''; ui(); });
  $('rkRand').addEventListener('click', () => { if (st.phase === 'anim') return; const left = REC.filter(r => !st.found[r.id]); let ids, m;
    if (left.length && Math.random() < .5) { const r = left[Math.floor(Math.random() * left.length)]; ids = r.i.slice(); m = r.m; }
    else { const pool = ING.map(i => i.id), n = 2 + Math.floor(Math.random() * 3); ids = []; while (ids.length < n) { const x = pool.splice(Math.floor(Math.random() * pool.length), 1)[0]; ids.push(x); } const hot = MET.filter(q => q.hot); m = hot[Math.floor(Math.random() * hot.length)].id; }
    st.amt = {}; setSel(ids, m); make(false); });
  $('rkSnd').addEventListener('click', () => { st.snd = !st.snd; if (st.snd) tone(660, .12, .12); ui(); });
  cv.addEventListener('click', () => { if (st.phase === 'anim') finish(); else if (st.phase === 'done') { st.phase = 'idle'; ui(); } });
  $('rkZk').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const r = RECI[b.dataset.id];
    if (st.found[r.id]) { if (st.phase !== 'anim') { st.amt = {}; setSel(r.i.slice(), r.m); } $('rkZkNote').textContent = '「' + r.n + '」＝' + r.i.map(x => INI[x].n).join('＋') + ' → ' + METI[r.m].n + '。' + r.t + '（材料と調理法をセットしました）'; }
    else { const cs = ['r', 'y', 'g'].filter(k => r.i.some(x => INI[x].col === k)).map(k => COLS[k].n).join('・'); $('rkZkNote').textContent = '？のヒント：材料は' + r.i.length + 'つ（色は' + cs + '）。調理法は「' + METI[r.m].n + '」。材料の1つは「' + INI[r.i[0]].n + '」。'; } });
  $('rkZkReset').addEventListener('click', () => { if (!nFound() || !window.confirm('図鑑を空にしますか？（見つけた料理の記録が消えます）')) return; st.found = {}; save(); zukan(); $('rkZkNote').textContent = '図鑑を空にしました。'; });
  $('rkT').addEventListener('input', e => { st.temp = +e.target.value; tempUI(); });
  function shareText() { const r = st.res; return (r && !r.unsafe ? '材料を組み合わせて「' + r.name + '」を作ったよ！（' + r.kcal + 'kcal・' + ['赤', '黄', '緑'].filter((_, i) => r.colors[['red', 'yellow', 'green'][i]]).join('') + 'がそろった）' : '材料と調理法の組み合わせで、料理を作るシミュレーター。') + ' 料理図鑑 ' + nFound() + '/' + REC.length + '種類｜料理の組み合わせシミュレーター'; }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  let lastT = 0;
  function loop(ts) {
    const dt = Math.min(.05, lastT ? (ts - lastT) / 1000 : 0); lastT = ts; TT += dt;
    if (st.phase === 'anim') { st.t += dt; if (st.t >= T_END) finish(); dirty = true; }
    else if (st.phase === 'done') { st.t += dt; if (!RM) dirty = true; }
    if (dirty) { dirty = false; drawScene(); }
    requestAnimationFrame(loop);
  }
  buildUI(); st.sel = ['tamago', 'gohan']; ui(); renderResult(); zukan(); tempUI(); drawScene();
  window.addEventListener('resize', () => { dirty = true; tempDraw(); });
  requestAnimationFrame(loop);

  window.__t = {
    K, ings: ING, methods: MET, recipes: REC,
    // その場で計算して返す（画面は変えない）。例: __t.cook(['tamago','gohan'],'yaku')。amt は {tamago:2} のように倍率（0.5・1・1.5・2）
    cook(ids, m, amt) { return cookCalc(ids, m || 'yaku', amt || null); },
    hint(ids, m) { return hintFor(ids, m || 'yaku'); },
    sweep() { return sweep(); },
    // 全レシピ＋なぞの料理＋全材料の絵を、見えないキャンバスにかいて、エラーがないかを返す
    drawAll() { const cvs = document.createElement('canvas'); cvs.width = 240; cvs.height = 180; const c = cvs.getContext('2d'), err = []; REC.concat([null]).forEach(r => { try { c.clearRect(0, 0, 240, 180); dish(c, r, 120, 90, 80, 1); const d = c.getImageData(0, 0, 240, 180).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i]) n++; if (n < 4000) err.push((r ? r.id : 'nazo') + ': 絵が小さい ' + n); } catch (e) { err.push((r ? r.id : 'nazo') + ': ' + e.message); } });
      ING.forEach(i => { try { c.clearRect(0, 0, 240, 180); spr(c, i.id, 120, 90, 60); } catch (e) { err.push(i.id + ': ' + e.message); } }); const types = {}; REC.forEach(r => types[r.d[0] + (r.d[1].k ? ':' + r.d[1].k : '')] = 1); return { dishes: REC.length, ings: ING.length, types: Object.keys(types).length, errors: err }; },
    // テスト用：わたした 2D コンテキストに、料理（id がなければ「なぞの料理」）や材料の絵をかく
    drawDish(ctx, id, x, y, R) { dish(ctx, RECI[id] || null, x, y, R, 0); }, drawIng(ctx, id, x, y, s) { spr(ctx, id, x, y, s); },
    select(ids, m) { setSel(ids || [], m); return this.s; },
    make(skip) { const r = make(skip !== false); return r; },
    // テスト用：時間を sec 秒だけ進めて、絵をかき直す（タブが裏にあって動かないときにも使える）
    tick(sec) { sec = +sec || 0; TT += sec; if (st.phase === 'anim') { st.t += sec; if (st.t >= T_END) finish(); } else if (st.phase === 'done') st.t += sec; drawScene(); return st.phase; },
    setTemp(v) { st.temp = clamp(+v, 20, 100); $('rkT').value = st.temp; tempUI(); },
    resetZukan() { st.found = {}; save(); zukan(); },
    get s() { return { sel: st.sel.slice(), amt: Object.assign({}, st.amt), method: st.method, phase: st.phase, found: Object.keys(st.found), nFound: nFound(), total: REC.length, cooked: st.cooked, result: st.res, isNew: st.isNew, snd: st.snd, temp: st.temp, reducedMotion: RM }; },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    ld_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": url, "description": DESC,
              "applicationCategory": "EducationalApplication", "operatingSystem": "Any", "inLanguage": "ja", "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}}
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "ホーム", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": NAME, "item": url}]}
    ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a}</dd>" for q, a in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    js = JS.replace("/*CFG*/", json.dumps(CFG, ensure_ascii=False, separators=(",", ":")))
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
<meta property="og:title" content="{esc(OG_T)}">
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
    <p class="rk-note" style="font-weight:400">{esc(NOTE)}</p>
  </div>
{BODY}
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
    for s, _, _ in REL:
        assert os.path.isdir(os.path.join(ROOT, "sims", s)), f"関連シミュが見つかりません: {s}"
    rep = check()
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out)
    print(f"  材料 {len(ING)}種類 / 調理法 {len(METHODS)} / レシピ {rep['recipes']}種類")
    print(f"  総当たり {rep['total']:,}通り: レシピ {rep['recipes']}（すべて1通りずつ）/ なぞの料理 {rep['nazo']:,} / 火を通そう {rep['unsafe']:,}")
    for a, m in [(["tamago", "gohan"], "yaku"), (["komugiko", "tamago", "gyunyu"], "yaku"), (["toriniku", "komugiko"], "ageru")]:
        print("  ", "+".join(a), m, nutri(a, m))
