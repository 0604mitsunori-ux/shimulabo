# -*- coding: utf-8 -*-
"""獣医師 シミュレーター（2026-12-22・リクエスト「獣医師」）
   sims/juui-san/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_juui_san.py
   「動物は話せない。だから、よく見て、聞いて、さわって、つきとめる」推理の体験。
   ①しんさつ：動物5種・こまりごと25種。検査をするたびに「がまん」がへる。こわがると心拍が上がり、正しくはかれない。
     手がかりノートで候補をしぼる → 手当てをえらぶ → やさしくなぞる → 元気に帰る。
   ②実験：体の重さと心拍の関係を、両対数グラフと、ならんで打つ心ぞうの絵・音で。直線は、表の数字から最小二乗で求める（FIT_A・FIT_B）。
   動物は、毛を1本ずつ生やした部品を作って動かす Canvas の絵（画像ファイルは使わない）。
   正常なはんい（心拍・体温・呼吸）と病気の説明は REFS で確かめたもの。点数・がまん・病気のときの体温などは、このページの設定（めやす）。
   薬の名前や量は出さない。血・手術・死の表現は入れない。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "juui-san"
NAME = "獣医師シミュレーター"
CAT = "あそぶ・実験"
REQ = "獣医師"   # 読者のリクエスト（原文のまま）
TITLE = "獣医師シミュレーター｜話せない動物の病気を、手がかりで推理する無料ゲーム＆心拍の実験｜シミュラボ"
DESC = ("犬・ねこ・うさぎ・カナリア・カメをしんさつする、無料の獣医さん体験ゲーム。飼い主の話を聞き、耳や歯を見て、ちょうしん器を当て、手がかりから病気を推理します。"
        "検査をするほど動物の「がまん」がへるので、何をしらべるかがかけひき。心拍は動物ごとの本当の速さで鳴ります。"
        "体の大きさと心拍の関係をたしかめる実験、獣医師になるまでの道のりと仕事の種類も、出典つきで紹介。")
OG_T = "獣医師\nシミュレーター"
OG_D = "動物は話せない。だから、よく見て、聞いて、さわって、つきとめる。手がかりから病気を推理して、元気にしてあげよう。"
H1 = "獣医師シミュレーター"
LEAD = ("動物は「おなかが痛い」と言えません。よく見て、聞いて、さわって、病気をつきとめましょう。検査をするほど、動物の「がまん」はへっていきます。")
NOTE = ("心拍・体温・呼吸の正常なはんいは、MSD獣医マニュアルなどで確かめた数字です。点数・「がまん」のへり方・病気のときの体温は、このページで決めた設定（めやす）です。"
        "これは遊びながら学ぶページで、本物のしんさつの代わりにはなりません。動物の具合が悪いときは、動物病院へ。")

# ---------- 定数（このページで決めた設定。出どころのある数字は VIT / LAB のほう） ----------
K = dict(
    P0=80,                       # 設定：しんさつが始まったときの「がまん」
    CALM=60,                     # 設定：がまんが、これより下がると、こわくて心ぞうが速くなりはじめる
    FEAR=0.45,                   # 設定：いちばんこわいとき、心拍が何割ふえるか
    CALMUP=32, CALMNG=4,         # 設定：落ち着かせ方が合っていたとき・合っていないときに、もどる「がまん」
    WRONG=8,                     # 設定：見立てがちがっていたときに、へる「がまん」
    SORE=6,                      # 設定：痛い所をさわったときに、よけいにへる「がまん」
    COST=dict(talk=2, look=8, weight=6, temp=13, heart=9, lung=9, gut=9, xray=24),   # 設定：検査でへる「がまん」
    LV=[dict(name="やさしい", cand=3, k=0.75, calm=3, n=3, noise=0.0, mark=True),
        dict(name="ふつう", cand=4, k=1.0, calm=2, n=3, noise=0.5, mark=False),
        dict(name="むずかしい", cand=5, k=1.8, calm=2, n=4, noise=1.0, mark=False)],
    PT=dict(dx=50, miss=20, proof=25, care=10, pat=15),   # 設定：点数（見立て・決め手の手がかり・手当て・のこった「がまん」）
    STAR=[60, 88], PASS=70,      # 設定：星2つ・3つになる点、1日の平均が何点なら「りっぱな獣医さん」か
)
# 正常なはんい（REFS で確かめた数字）
VIT = dict(
    dog=dict(hr=[70, 120], rr=[18, 34], temp=[37.5, 39.2]),
    cat=dict(hr=[120, 140], rr=[16, 40], temp=[38.1, 39.2]),
    rabbit=dict(hr=[180, 350], rr=[30, 60], temp=[38.6, 40.1]),
    bird=dict(hr=[500, 500], rr=[30, 60]),
    turtle=dict(cold=41, warm=59),       # アペレマ（カメの一種）の子ガメ：19〜20℃で41回・25〜26℃で59回（記録の終わりの平均）
)


def rg(a, u=""): return f"{a[0]}〜{a[1]}{u}"


ANIMALS = dict(
    dog=dict(nm="いぬ", coats=3, kg=[8.0, 11.0], hr=VIT["dog"]["hr"], rr=VIT["dog"]["rr"], temp=VIT["dog"]["temp"],
             hrLabel="いぬは " + rg(VIT["dog"]["hr"]) + " 回くらい", tempLabel="いぬは " + rg(VIT["dog"]["temp"], " ℃"), tempName="体温",
             exams=["talk", "weight", "temp", "heart", "lung", "gut", "eye", "ear", "mouth", "foot", "belly", "xray"],
             ok=dict(q1="いつもより、ちょっとおとなしいです", q2="さんぽもごはんも、いつもどおりです", lung="すう、はあ、ときれいな音", gut="ときどき、キュルッと鳴る", eye="目はきれい。鼻もしっとり", ear="うすいピンク色。においもない", mouth="歯は白く、歯ぐきはピンク色", foot="肉球も、つめもきれい", belly="やわらかい。いやがらない", xray="ほねも、おなかも、気になる影はない"),
             noise=["部屋におもちゃがちらかっています", "きのう、くつ下が片方見当たらなくて", "このごろ雨がつづいています"]),
    cat=dict(nm="ねこ", coats=3, kg=[3.6, 5.0], hr=VIT["cat"]["hr"], rr=VIT["cat"]["rr"], temp=VIT["cat"]["temp"],
             hrLabel="ねこは " + rg(VIT["cat"]["hr"]) + " 回くらい", tempLabel="ねこは " + rg(VIT["cat"]["temp"], " ℃"), tempName="体温",
             exams=["talk", "weight", "temp", "heart", "lung", "gut", "eye", "ear", "mouth", "foot", "belly", "xray"],
             ok=dict(q1="いつもより、あまり遊びません", q2="ごはんも部屋も、かえていません", lung="しずかで、きれいな音", gut="ときどき、キュルッと鳴る", eye="目はぱっちり。鼻もきれい", ear="うすいピンク色。よごれはない", mouth="歯は白く、歯ぐきはピンク色", foot="つめの長さは、ちょうどいい", belly="やわらかい。いやがらない", xray="ほねも、おなかも、気になる影はない"),
             noise=["ソファーで、つめとぎをよくします", "毛がたくさんぬける時期です", "新しいカーテンにかえました"]),
    rabbit=dict(nm="うさぎ", coats=3, kg=[1.2, 2.5], hr=VIT["rabbit"]["hr"], rr=VIT["rabbit"]["rr"], temp=VIT["rabbit"]["temp"],
             hrLabel="うさぎは " + rg(VIT["rabbit"]["hr"]) + " 回くらい", tempLabel="うさぎは " + rg(VIT["rabbit"]["temp"], " ℃"), tempName="体温",
             exams=["talk", "weight", "temp", "heart", "lung", "gut", "eye", "ear", "mouth", "foot", "belly", "xray"],
             ok=dict(q1="いつもより、じっとしています", q2="ごはんも部屋も、かえていません", lung="はやいけれど、きれいな音", gut="キュルキュル、よく動いている", eye="目はきれい。鼻もひくひく", ear="うすいピンク色。よごれはない", mouth="前歯の長さは、ちょうどいい", foot="足のうらは、毛でふかふか", belly="やわらかい。いやがらない", xray="ほねも、おなかも、気になる影はない"),
             noise=["野菜のおやつが大すきです", "ケージのまわりをかじります", "部屋の中を走りまわるのがすきです"]),
    bird=dict(nm="カナリア", coats=3, kg=[0.017, 0.024], hr=[480, 520], rr=VIT["bird"]["rr"], temp=[23, 27],
             hrLabel="小さな歌う鳥は 500回にもなる", tempLabel="このページのめやす 23〜27 ℃", tempName="かごの温度",
             exams=["talk", "weight", "temp", "heart", "lung", "mouth", "foot", "belly"],
             ok=dict(q1="いつもより、あまり歌いません", q2="かごの場所も、ごはんも、いつもどおり", lung="小さくて、きれいな音", mouth="くちばしの長さは、ちょうどいい", foot="つめの長さは、ちょうどいい", belly="息をしても、尾はほとんどゆれない"),
             noise=["新しい鏡を入れました", "まどの外の鳥を、よく見ています", "水あびがすきです"]),
    turtle=dict(nm="カメ", coats=3, kg=[0.6, 1.3], hr=[VIT["turtle"]["warm"] - 3, VIT["turtle"]["warm"] + 3], rr=[6, 10], temp=[25, 28],
             hrLabel="あたたかいカメは 59回くらい", tempLabel="このページのめやす 25〜28 ℃", tempName="水そうの温度",
             exams=["talk", "weight", "temp", "heart", "lung", "eye", "mouth", "foot", "belly", "xray"],
             ok=dict(q1="いつもより、あまり動きません", q2="ライトもヒーターも、毎日見ています", lung="ゆっくり、しずかな音", eye="目も鼻も、きれい", mouth="口の先の長さは、ちょうどいい", foot="手足の皮ふは、つやつや", belly="こうらは、かたくて、もようもきれい", xray="ほねもこうらも、くっきり白い"),
             noise=["岩の上がすきです", "水かえのあとは、元気に泳ぎます", "えさの時間になると、よってきます"]),
)
# 病気や、こまりごと。sig=[番号, 観察した文, (温度のはんい)]。key=決め手になる検査。grp=はじめの話が似ているもの
G_FACE, G_EAT, G_SLOW = "face", "eat", "slow"
Q0 = dict(face="なんだか、顔のあたりを気にして、前足でこするんです。", eat="ごはんを、あまり食べてくれないんです。", slow="なんだか元気がなくて、あまり動かないんです。")
CONDS = [
    dict(id="d_ear", sp="dog", nm="耳のえんしょう", grp=G_FACE, sore="ear", key=["ear"], feat="耳の中が赤くなって、においがする",
         sig=dict(q1=["shake", "頭を、よくぷるぷるふります"], ear=["red", "赤くはれていて、においがある"]), care=dict(t="耳をきれいにして、耳のくすりをつける", tool="cotton", at="ear"),
         why="耳の通り道が赤くはれる病気です。耳は中が見えにくいので、頭をふる・耳のにおい、といった小さなサインが手がかりになります。"),
    dict(id="d_tooth", sp="dog", nm="歯ぐきの病気", grp=G_FACE, sore="mouth", key=["mouth"], feat="歯に歯石がついて、歯ぐきが赤い",
         sig=dict(q1=["drop", "かたい物を、食べにくそうにします"], mouth=["tartar", "茶色い歯石がついて、歯ぐきが赤い"]), care=dict(t="歯石をとって、歯をきれいにする", tool="brush", at="mouth"),
         why="歯のよごれ（歯こう）から、歯ぐきがはれる病気です。はじめのうちなら、歯をきれいにするともとにもどります。毎日の歯みがきが助けになります。"),
    dict(id="d_thorn", sp="dog", nm="足にとげ", grp=G_SLOW, sore="foot", key=["foot"], feat="足のうらに、とげがささっている",
         sig=dict(q1=["lick", "さんぽのあとから、足をなめています"], foot=["thorn", "肉球のあいだに、小さなとげがある"]), care=dict(t="ピンセットで、とげをそっとぬく", tool="tweezers", at="foot"),
         why="「歩きたがらない」は、おなかでも心ぞうでもなく、足のうらが理由のこともあります。片足をかばう立ち方も、手がかりでした。"),
    dict(id="d_cold", sp="dog", nm="せきの出る感染症", grp=G_SLOW, sore="", key=["lung", "temp"], feat="息の音がザラザラして、熱があることも",
         sig=dict(q1=["cough", "コンコンと、せきが出ます"], lung=["crackle", "ザラザラした音がまじる"], temp=["hot", "熱がある", [39.7, 40.2]]), care=dict(t="あたたかくして休み、息のくすりを出す", tool="blanket", at="lung"),
         why="空気の通り道がはれて、せきが出る病気です。ほかの犬にうつることがあるので、しばらくは、おうちで休みます。"),
    dict(id="d_toy", sp="dog", nm="おもちゃを飲みこんだ", grp=G_EAT, sore="belly", key=["xray"], feat="レントゲンに、丸い影がうつる",
         sig=dict(q1=["vomit", "朝から、何度かはきました"], q2=["toy", "そういえば、小さなボールが見当たりません"], belly=["tense", "おなかがかたくて、さわるのをいやがる"], xray=["ball", "おなかに、丸い影がある"]), care=dict(t="ねむっている間に、カメラのついた管でとり出す", tool="scope", at="belly"),
         why="おなかの中の物は、外からは見えません。はくだけなら食べすぎとも似ているので、レントゲンが決め手になります。なくなった物を伝えるのも、大切な手がかりです。"),
    dict(id="d_tummy", sp="dog", nm="おなかのちょうしが悪い", grp=G_EAT, sore="belly", key=["gut"], feat="おなかが、ゴロゴロよく鳴る",
         sig=dict(q1=["vomit", "朝から、何度かはきました"], q2=["feast", "きのう、おやつをたくさん食べました"], gut=["busy", "ゴロゴロ、ギュルギュルと、さかんに鳴る"]), care=dict(t="おなかを休ませて、少しずつごはんをもどす", tool="bowl", at="belly"),
         why="食べすぎや、いつもとちがう食べ物で、おなかのちょうしがくずれることがあります。飲みこんだ物がないかを、いっしょに考えるのがコツです。"),
    dict(id="c_hair", sp="cat", nm="毛玉", grp=G_EAT, sore="belly", key=["q1", "belly"], feat="はいた物に毛がまじる。おなかに、やわらかいかたまり",
         sig=dict(q1=["hair", "はいた物に、毛がたくさんまじっていました"], q2=["nobrush", "このごろ、ブラッシングをしていません"], belly=["lump", "やわらかい、かたまりがある"]), care=dict(t="ブラッシングをして、毛玉のケアをする", tool="hairbrush", at="belly"),
         why="ねこは毛づくろいで毛を飲みこみます。おなかで固まったのが毛玉です。ブラッシングでぬけ毛をへらすと、毛玉を防ぐ助けになります。"),
    dict(id="c_cold", sp="cat", nm="ねこのかぜ", grp=G_SLOW, sore="eye", key=["eye", "temp"], feat="目やにや鼻水、くしゃみ。熱が出ることもある",
         sig=dict(q1=["sneeze", "くしゃみを、よくします"], eye=["goo", "目やにがついて、鼻水も出ている"], temp=["hot", "熱がある", [39.7, 40.2]]), care=dict(t="目と鼻をふいて、あたたかく休ませる", tool="cotton", at="eye"),
         why="ウイルスなどがうつって、くしゃみ・目やに・熱が出ます。においが分かりにくいと、ごはんを食べないこともあります。"),
    dict(id="c_mite", sp="cat", nm="耳ダニ", grp=G_FACE, sore="ear", key=["ear"], feat="耳の中に、黒っぽい耳あかがたくさん",
         sig=dict(q1=["shake", "耳をかいて、頭をふります"], ear=["mite", "黒っぽい、つぶつぶの耳あかがたくさん"]), care=dict(t="耳をきれいにして、ダニのくすりをつける", tool="cotton", at="ear"),
         why="とても小さなダニが、耳の中でふえて、かゆくなります。黒っぽいつぶつぶの耳あかが目じるしです。いっしょにくらす動物も、みてもらいます。"),
    dict(id="c_tooth", sp="cat", nm="歯ぐきの病気", grp=G_FACE, sore="mouth", key=["mouth"], feat="歯に歯石がついて、歯ぐきが赤い",
         sig=dict(q1=["drop", "ごはんを、口からこぼします"], mouth=["tartar", "茶色い歯石がついて、歯ぐきが赤い"]), care=dict(t="歯石をとって、歯をきれいにする", tool="brush", at="mouth"),
         why="口が痛いと、食べたいのに食べられません。「食べない」のではなく「食べにくい」のかもしれない、と考えるのが推理です。"),
    dict(id="c_claw", sp="cat", nm="つめののびすぎ", grp=G_SLOW, sore="foot", key=["foot"], feat="つめが長くのびて、丸まっている",
         sig=dict(q1=["click", "歩くと、つめが布に引っかかります"], foot=["claw", "つめが長くのびて、丸まっている"]), care=dict(t="つめを、少しずつ切る", tool="clipper", at="foot"),
         why="つめがのびすぎると、引っかかったり、肉球に当たったりします。歩きたがらない理由が、つめのこともあります。"),
    dict(id="r_tooth", sp="rabbit", nm="歯ののびすぎ", grp=G_EAT, sore="mouth", key=["mouth"], feat="前歯が、長くのびている",
         sig=dict(q1=["try", "食べたそうに近づくのに、やめてしまいます"], q2=["nohay", "干し草を、あまり食べません"], mouth=["long", "前歯が長くのびて、かみ合っていない"], weight=["loss", "体重がへっている"]), care=dict(t="歯の長さを、ととのえる", tool="file", at="mouth"),
         why="うさぎの歯は、一生のびつづけます。上と下の歯がすり合って、ちょうどいい長さになります。かみ合わないと、のびすぎて食べにくくなります。"),
    dict(id="r_gut", sp="rabbit", nm="おなかの動きがにぶい", grp=G_EAT, sore="belly", key=["gut"], feat="おなかの音が、とても静か",
         sig=dict(q1=["poop", "うんちが小さくて、数も少ないんです"], q2=["move", "このあいだ、ひっこしをしました"], gut=["quiet", "音が、ほとんどしない"]), care=dict(t="水分と食べ物を助けて、おなかを動かす", tool="bowl", at="gut"),
         why="うさぎは、こわいことや痛いことがあると、おなかの動きがにぶくなることがあります。具合が悪いのをかくす動物なので、「食べない」だけでも早めに病院へ。"),
    dict(id="r_heat", sp="rabbit", nm="暑さで具合が悪い", grp=G_SLOW, sore="", key=["temp"], feat="体温が高い。耳が赤くてあつい",
         sig=dict(q1=["hotear", "耳をさわると、とてもあついんです"], q2=["sun", "日の当たる、暑い部屋にいました"], temp=["hot", "体温が高い", [40.6, 41.1]]), care=dict(t="すずしい所で、ゆっくり体を冷やす", tool="cool", at="ear"),
         why="うさぎは暑さが苦手です。27℃をこえる所に長くいると、具合が悪くなることがあります。すずしく、風の通る所が安心です。"),
    dict(id="r_foot", sp="rabbit", nm="足のうらのはれ", grp=G_SLOW, sore="foot", key=["foot"], feat="足のうらの毛がうすくなって、赤い",
         sig=dict(q1=["still", "歩くのを、いやがります"], q2=["hard", "かたい床で、くらしています"], foot=["sore", "毛がうすくなって、赤い"]), care=dict(t="足のうらを手当てして、やわらかい床にする", tool="blanket", at="foot"),
         why="うさぎの足には、犬やねこのような肉球がなく、毛がクッションになっています。かたい床では、足のうらがいたみやすくなります。"),
    dict(id="r_ear", sp="rabbit", nm="耳ダニ", grp=G_FACE, sore="ear", key=["ear"], feat="耳の中に、茶色いかさぶたのようなもの",
         sig=dict(q1=["shake", "耳をかいて、頭をふります"], ear=["crust", "茶色い、かさぶたのようなものがある"]), care=dict(t="耳のダニのくすりをつけて、やさしく手当て", tool="cotton", at="ear"),
         why="小さなダニが耳の中につくと、茶色いかさぶたのようなものがたまり、かゆくて頭をふります。耳が長いぶん、見えやすい手がかりです。"),
    dict(id="b_cold", sp="bird", nm="寒さで弱っている", grp=G_SLOW, sore="", key=["temp"], puff=True, feat="羽をふくらませる。かごの温度が低い",
         sig=dict(q1=["puff", "羽をふくらませて、じっとしています"], q2=["window", "かごを、まどぎわに置いています"], temp=["cold", "かごの中が寒い", [12, 16]]), care=dict(t="かごをあたためて、しずかに休ませる", tool="lamp", at="belly"),
         why="鳥は、羽をふくらませて、あたたかい空気をためます。長くふくらんだままなら、寒いか、具合が悪いサインです。"),
    dict(id="b_lung", sp="bird", nm="息の通り道の病気", grp=G_SLOW, sore="", key=["lung", "belly"], puff=True, rrK=1.35, feat="息の音がプツプツして、尾が上下にゆれる",
         sig=dict(q1=["puff", "羽をふくらませて、じっとしています"], lung=["crackle", "プツプツという音がまじる"], belly=["bob", "息に合わせて、尾が上下にゆれる"]), care=dict(t="あたたかいケースで休み、息のくすりを出す", tool="lamp", at="lung"),
         why="息が苦しい鳥は、息に合わせて尾が上下にゆれます。寒いときと見た目が似ているので、息の音と尾の動きで見分けます。"),
    dict(id="b_claw", sp="bird", nm="つめののびすぎ", grp=G_SLOW, sore="foot", key=["foot"], feat="つめが長く、とまり木をにぎりにくい",
         sig=dict(q1=["slip", "とまり木から、よく足をすべらせます"], foot=["claw", "つめが長くのびて、丸まっている"]), care=dict(t="つめを、少しずつ切る", tool="clipper", at="foot"),
         why="つめがのびすぎると、とまり木をうまくにぎれません。太さのちがう木を入れると、つめや足の助けになります。"),
    dict(id="b_beak", sp="bird", nm="くちばしののびすぎ", grp=G_EAT, sore="mouth", key=["mouth"], feat="くちばしの先が、長く曲がっている",
         sig=dict(q1=["crumb", "たねのからを、うまくむけません"], mouth=["beak", "先が長くのびて、曲がっている"], weight=["loss", "体重がへっている"]), care=dict(t="くちばしの長さを、ととのえる", tool="file", at="mouth"),
         why="くちばしは、一生のびつづけます。のびすぎると、たねのからをむけず、食べる量がへってしまいます。"),
    dict(id="t_cold", sp="turtle", nm="体が冷えすぎ", grp=G_EAT, sore="", key=["temp", "heart"], hrSet=[VIT["turtle"]["cold"] - 2, VIT["turtle"]["cold"] + 2], feat="水そうの温度が低い。心ぞうが、ゆっくり",
         sig=dict(q1=["sleep", "昼も、ほとんど動きません"], q2=["heater", "ヒーターが、こわれていたみたいです"], temp=["cold", "水そうが冷たい", [16, 19]]), care=dict(t="ちょうどいい温度に、ゆっくりあたためる", tool="lamp", at="belly"),
         why="カメは、まわりの温度で体温が変わる動物です。冷えると、心ぞうもゆっくりになり、食べる元気も出ません。まず温度をたしかめるのが、カメの名推理です。"),
    dict(id="t_lung", sp="turtle", nm="息の通り道の病気", grp=G_EAT, sore="eye", key=["lung", "eye"], feat="鼻水が出る。口をあけて息をする",
         sig=dict(q1=["bubble", "鼻から、あわが出ることがあります"], eye=["snot", "鼻から、水のようなものが出ている"], lung=["crackle", "プツプツという音がまじる"]), care=dict(t="あたたかくして、息のくすりを出す", tool="lamp", at="heart"),
         why="温度が合わなかったり、水がよごれていたりすると、体を守る力が弱まり、息の通り道の病気になることがあります。鼻水・口をあけた息がサインです。"),
    dict(id="t_soft", sp="turtle", nm="光と栄養の不足", grp=G_SLOW, sore="belly", key=["belly", "xray"], feat="こうらがやわらかい。ほねが、うすくうつる",
         sig=dict(q1=["weak", "足に、力が入らないみたいです"], q2=["dark", "日の光も、ライトも当てていません"], belly=["soft", "こうらが、少しやわらかい"], xray=["thin", "ほねもこうらも、うすくうつる"]), care=dict(t="紫外線のライトを当てて、ごはんを見直す", tool="lamp", at="belly"),
         why="カメのほねやこうらには、カルシウムと、紫外線の光が大切です。たりないと、こうらがやわらかくなります。"),
    dict(id="t_fungus", sp="turtle", nm="こうらのカビ", grp=G_SLOW, sore="", key=["belly"], feat="こうらに、白っぽいよごれがつく",
         sig=dict(q1=["white", "こうらの色が、いつもとちがう気がします"], q2=["dirty", "水かえを、しばらくしていません"], belly=["fungus", "白っぽいよごれが、まだらについている"]), care=dict(t="こうらをきれいにして、くすりをぬる", tool="brush", at="belly"),
         why="水がよごれていると、皮ふやこうらに、カビがつくことがあります。水かえと、体をかわかせる場所が助けになります。"),
    dict(id="t_beak", sp="turtle", nm="口の先ののびすぎ", grp=G_EAT, sore="mouth", key=["mouth"], feat="口の先（くちばし）が、長くのびている",
         sig=dict(q1=["try", "食べようとして、うまくかめません"], mouth=["beak", "口の先が長くのびて、曲がっている"], weight=["loss", "体重がへっている"]), care=dict(t="口の先の長さを、ととのえる", tool="file", at="mouth"),
         why="カメには歯がなく、かたい「くちばし」で食べます。食べ物やカルシウムのかたよりで、のびすぎることがあります。"),
]
NAMES = ["モカ", "きなこ", "こむぎ", "ソラ", "まめ", "ハナ", "レオ", "あずき", "ゆず", "ココ", "むぎ", "ポン", "すず", "マロン", "ちくわ", "もなか"]
# 体の重さと心拍（心拍は MSD獣医マニュアル。体重は src=1 なら同マニュアル、0 なら、このページのめやす）
LAB = [
    dict(id="mouse", nm="マウス", kg=0.03, lo=450, hi=750, src=1), dict(id="hamster", nm="ハムスター", kg=0.125, lo=300, hi=600, src=1),
    dict(id="guinea", nm="モルモット", kg=0.9, lo=200, hi=300, src=1), dict(id="rabbit", nm="うさぎ", kg=1.8, lo=180, hi=350, src=1),
    dict(id="cat", nm="ねこ", kg=4, lo=120, hi=140, src=0), dict(id="dog", nm="いぬ", kg=10, lo=70, hi=120, src=0),
    dict(id="sheep", nm="ひつじ", kg=70, lo=70, hi=80, src=0), dict(id="horse", nm="うま", kg=500, lo=28, hi=40, src=0),
    dict(id="elephant", nm="ぞう", kg=4000, lo=25, hi=35, src=0),
]
DATA = dict(K=K, animals=ANIMALS, conds=CONDS, q0=Q0, names=NAMES, lab=LAB, calm=dict(near="pet", hide="towel", still="wait"),
            hard=["temp", "ear", "eye", "mouth", "foot", "belly", "lung", "gut", "xray"])
_lx = [math.log10(a["kg"]) for a in LAB]
_ly = [math.log10(math.sqrt(a["lo"] * a["hi"])) for a in LAB]
_mx, _my = sum(_lx) / len(_lx), sum(_ly) / len(_ly)
FIT_B = sum((x - _mx) * (y - _my) for x, y in zip(_lx, _ly)) / sum((x - _mx) ** 2 for x in _lx)
FIT_A = 10 ** (_my - FIT_B * _mx)


def pred(kg): return FIT_A * kg ** FIT_B

# 仕事の種類（農林水産省「獣医事をめぐる情勢」令和8年12月・令和6年の届出）
JOBS = [("小動物診療", 16717, 42.1, "犬・ねこなど、ペットの診療"), ("公務員（公衆衛生）", 5053, 12.7, "食肉の検査、動物の愛護・管理など"), ("産業動物診療", 4312, 10.9, "牛・ぶた・鳥など、家畜の診療"),
        ("公務員（農林水産）", 3117, 7.9, "家畜の伝染病を防ぐ"), ("公務員（その他）", 463, 1.2, "上の2つ以外の公務員"), ("その他の分野", 5757, 14.5, "大学の先生、薬の開発、海外での協力など"), ("獣医師の仕事をしていない人", 4245, 10.7, "無職の人もふくむ")]
JOB_ALL = 39664
assert sum(j[1] for j in JOBS) == JOB_ALL


def tbl(head, rows, w=460):
    return (f'<div class="tbl-scroll"><table style="min-width:{w}px"><thead><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")


VITAL_T = tbl(["動物", "心拍（1分）", "呼吸（1分）", "体温"], [
    ["いぬ", "70〜120回", "18〜34回", "37.5〜39.2℃"], ["ねこ", "120〜140回", "16〜40回", "38.1〜39.2℃"], ["うさぎ", "180〜350回", "30〜60回", "38.6〜40.1℃"],
    ["小さな鳥", "500回になるものも（小さな歌う鳥）", "30〜60回（300gより軽い鳥）", "およそ39〜41℃（インコのなかま）"], ["カメ", "まわりの温度で変わる", "—", "まわりの温度で変わる"]], 520)
LAB_T = tbl(["動物", "体の重さ", "心拍（1分）", "線で読んだ心拍"], [[a["nm"], (f"{a['kg']*1000:.0f} g" if a["kg"] < 1 else f"{a['kg']:,} kg") + ("" if a["src"] else "（めやす）"), f"{a['lo']}〜{a['hi']}回", f"約{pred(a['kg']):.0f}回"] for a in LAB], 440)
JOB_T = tbl(["仕事の分野", "人数", "割合", "どんな仕事？"], [[a, f"{b:,}人", f"{c}%", d] for a, b, c, d in JOBS], 520)
FOOD_T = tbl(["食べ物", "おもな症状"], [["たまねぎ", "貧血、はく、げり など"], ["チョコレート", "ふらつき、興奮、はく、げり など"], ["ぶどう・レーズン", "はく、げり、食欲がない、おしっこが出にくい など"], ["キシリトール（ガムなど）", "血液の中の糖がへる、肝臓のはたらきの異常"], ["マカデミアナッツ", "弱る、はく、ふるえ、高い熱"]], 380)

FAQ = [
    ("獣医師は、話せない動物の病気を、どうやって見つけるのですか？",
     "飼い主の話を聞き、体を見て、さわって、体温や心拍をはかり、必要ならレントゲンなどの検査をします。1つの手がかりだけで決めず、いくつかの手がかりを組み合わせて、考えられる病気をしぼっていきます。このゲームも、その順番をまねしています。"),
    ("検査を全部やれば、確実なのではないですか？",
     "動物にとって、検査はこわくて、つかれるものです。このゲームでは、それを「がまん」の数字で表しています（設定です）。飼い主の話や、体を見るだけで分かることもあるので、手がかりから「つぎに何をしらべるか」を考えるのが大切です。"),
    ("小さい動物ほど、心ぞうが速いのですか？",
     f"はい、くらべるとその傾向が見えます。このページの9種類の動物で線を引くと、体重が10倍になるごとに、心拍はおよそ{10 ** FIT_B:.2f}倍になります。マウスは1分に450〜750回、ぞうは25〜35回です。"),
    ("病院で心拍が速いのは、病気だからですか？",
     "こわくてドキドキしているだけ、ということもあります。鳥の心拍は、こわいときや運動したときに上がります。ゲームでも、がまんが少ないときにはかると、心拍が速く出ます。まず落ち着かせてから、はかるのがコツです。"),
    ("獣医師になるには、どうすればいいですか？",
     "獣医学科のある大学で6年間学び、農林水産省の獣医師国家試験に合格して、免許を受けます。大学で獣医学を学ぶ期間は、法律（学校教育法）で6年と決まっています。"),
    ("獣医師は、みんな動物病院で働いているのですか？",
     f"いいえ。令和6年の届出では、ペットの診療をしている人は{JOBS[0][1]:,}人で、全体の{JOBS[0][2]}%です。ほかに、牛やぶたの診療、食肉の検査、家畜の伝染病を防ぐ仕事、薬の開発などがあります。"),
    ("うちの動物に、ゲームと同じ症状があります。同じ病気ですか？",
     "このページでは分かりません。同じ症状でも、理由はたくさんあります。本当に具合が悪いときは、ようすをメモして、早めに動物病院へ行ってください。"),
]
REL = [("haisha-san", "🦷", "歯医者さんシミュレーター"), ("inu-to-asobu", "🐕", "犬とあそぶシミュレーター"), ("pet-age", "🐾", "ペットの年齢シミュレーター"),
       ("inu-nadenade", "🐶", "犬をなでなでシミュレーター"), ("shinpaku-kankaku", "💓", "心拍のシミュレーター"), ("pet-hiyou", "💰", "ペットの費用シミュレーター")]
QUIZ = [
    ("問1　犬が片足をなめて、歩きたがりません。まず見る所は？", "<b>足のうら</b>。とげや、つめののびすぎが見つかることがあります。飼い主の話が、しらべる場所を教えてくれます。"),
    ("問2　鳥が羽をふくらませて、じっとしています。これは？", "<b>寒いか、具合が悪いサイン</b>です。羽の間に、あたたかい空気をためています。長くつづくときは、病院でみてもらいます。"),
    ("問3　カメの心ぞうが、とてもゆっくり。まず、たしかめるのは？", "<b>まわりの温度</b>。カメのなかまは、まわりの温度で体温が変わり、冷えると心拍もへります。"),
    ("問4　マウスと、ぞう。心ぞうが速いのは？", "<b>マウス</b>。1分に450〜750回で、ぞうは25〜35回です。"),
    ("問5　獣医師になるために、大学で学ぶのは何年？", "<b>6年</b>。そのあと、国家試験に合格して免許を受けます。"),
]


def fit_svg():
    X = lambda kg: 44 + (math.log10(kg) + 2) / 6 * 300
    Y = lambda b: 14 + (3 - math.log10(b)) / 1.8 * 150
    s = "".join(f'<path d="M{X(k):.1f} 14V164" stroke="#e6dccb"/><text x="{X(k):.1f}" y="180" font-size="10.5" text-anchor="middle" fill="#5d4c3c">{t}</text>' for k, t in [(.01, "10g"), (.1, "100g"), (1, "1kg"), (10, "10kg"), (100, "100kg"), (1000, "1t"), (10000, "10t")])
    s += "".join(f'<path d="M44 {Y(b):.1f}H344" stroke="#e6dccb"/><text x="39" y="{Y(b)+4:.1f}" font-size="10.5" text-anchor="end" fill="#5d4c3c">{b}</text>' for b in (20, 50, 100, 200, 500, 1000))
    s += f'<path d="M{X(.012):.1f} {Y(pred(.012)):.1f}L{X(9000):.1f} {Y(pred(9000)):.1f}" stroke="#2f7d86" stroke-width="2.2" stroke-dasharray="6 4"/>'
    s += "".join(f'<path d="M{X(a["kg"]):.1f} {Y(a["lo"]):.1f}V{Y(a["hi"]):.1f}" stroke="#c8453f" stroke-width="7" stroke-linecap="round"/>' for a in LAB)
    s += "".join(f'<text x="{X(a["kg"]) + dx:.1f}" y="{(Y(a["hi"]) - 8) if up else (Y(a["lo"]) + 17):.1f}" font-size="10.5" font-weight="700" text-anchor="middle" fill="#3c2c22">{a["nm"]}</text>' for a, up, dx in zip(LAB, (1, 1, 0, 1, 1, 0, 1, 0, 1), (0, 8, -4, 6, 6, -2, 0, -4, -6)))
    return ('<figure style="margin:14px 0"><svg viewBox="0 0 360 188" role="img" aria-label="体の重さと心拍の両対数グラフ。体が重い動物ほど、心拍が少なく、点はほぼ一直線にならぶ" style="width:100%;max-width:620px;height:auto;display:block;margin:0 auto;background:#fffaf0;border-radius:12px">'
            + s + '</svg><figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">図1：体の重さと心拍（たて・よことも、1目もりごとに倍になる「両対数グラフ」）。赤い棒は心拍のはんい、点線は9種類から計算した線。</figcaption></figure>')


ARTICLE = f"""
<h2>答え：獣医師の仕事は「話せない相手の、手がかりさがし」</h2>
<p>獣医師は、動物の病気やけがをみて、治す人です。動物は、どこが痛いかを言えません。だから、次の順番で手がかりを集めます。</p>
<ol>
<li><b>聞く</b>：飼い主に、いつから・どんなようすかを聞く。</li>
<li><b>見る・さわる</b>：目・耳・口・足・おなかをしらべる。</li>
<li><b>はかる・聴く</b>：体重・体温をはかり、ちょうしん器で心ぞう・息・おなかの音を聴く。</li>
<li><b>検査する</b>：外から見えないときは、レントゲンなどを使う。</li>
<li><b>しぼる</b>：手がかりに合わない病気を消して、残ったものから手当てを決める。</li>
</ol>

<h2>あそび方</h2>
<ol>
<li>「つぎの方、どうぞ！」をおすと、動物がしんさつ台に上がります。</li>
<li>光っている所をタップすると、虫めがねで大きく見られます。「ちょうしん器」は、指で動かして輪に当てます。</li>
<li>しらべるたびに、左上の<b>「がまん」</b>がへります。レントゲンのように、大がかりな検査ほど多くへります。</li>
<li>がまんが白い線より下がると、こわくなって<b>心拍が上がります</b>。落ち着かせ方は、耳・しっぽ・顔の向きを見てえらびます。</li>
<li>「ノートで考える」で候補をくらべて、見立てを決めます。手当てをえらんで、光る所をゆっくりなぞれば、元気になります。</li>
</ol>
<h3>高い点のコツ</h3>
<ul>
<li>はじめに<b>飼い主の話</b>を聞く。がまんは少ししかへらず、つぎに見る所のヒントになります。</li>
<li>候補どうしで<b>ちがう所</b>をしらべる。「はく」だけなら、食べすぎでも、おもちゃを飲みこんだときでも同じです。おなかの音やレントゲンで差が出ます。</li>
<li>「決め手」の手がかりを見つけてから決めると、+{K['PT']['proof']}点。あてずっぽうでは、星3つは取れません。</li>
</ul>

<h2>心拍・呼吸・体温の「いつもの数」</h2>
<p>「いつもの数」を知らないと、おかしいことに気づけません。落ち着いているときの、正常なはんいです。</p>
{VITAL_T}
<p>うさぎの体温が40℃でも、うさぎにとっては正常なはんいです。人の体温とくらべてはいけません。同じ動物でも、大きさ・年れい・気持ちで変わり、本によって数字に少し差があります。</p>
<h3>カメは、温度で心拍が変わる</h3>
<p>カメのなかまは、まわりの温度で体温が変わります。南アメリカなどにすむカメ「アペレマ」の子ども（1つの温度で6回ずつ記録）をしらべた2025年の研究では、心拍は<b>25〜26℃で1分に約59回、19〜20℃では約41回</b>でした（15分の記録の、終わりの平均）。ゲームの「体が冷えすぎ」のカメは、この数字をもとに、心ぞうの音がゆっくりになるようにしています。</p>

<h2>実験：小さい動物ほど、心ぞうは速い</h2>
<p>「心ぞうの実験」では、体の重さを動かすと、心拍がどう変わるかを、音と絵でたしかめられます。</p>
{fit_svg()}
{LAB_T}
<p>マウスとぞうでは、体重がおよそ13万倍もちがいます。ふつうのグラフでは入りきらないので、1目もりごとに10倍になる<b>対数の目もり</b>を、たて・よこの両方に使います。すると、点がほぼ<b>一直線</b>にならびます。</p>
<p>この線を式にすると、<b>心拍 ＝ {FIT_A:.0f} × 体重（kg）の {FIT_B:.2f} 乗</b>です（表の9種類から、このページで計算）。体重が10倍になるごとに、心拍はおよそ{10 ** FIT_B:.2f}倍になります。線は、おおよその目安です。ねこや犬のように、線から少しずれる動物もいます。</p>

<h2>気持ちを読む：落ち着かせるのも、しんさつのうち</h2>
<p>こわいと、心ぞうは速くなります。すると、はかった数が「病気のせい」か「ドキドキしているだけ」か、分からなくなります。ゲームの動物は、体で気持ちを伝えています。</p>
{tbl(["見えるサイン", "気持ち（このゲームの設定）", "合う落ち着かせ方"], [["身をのりだして、見つめる", "さわってほしい", "なでる"], ["耳をふせて、顔をそむける", "かくれたい", "タオルでつつむ"], ["目を見開いて、かたまる", "そっとしておいてほしい", "しずかに待つ"]], 460)}
<p>本物の動物の気持ちは、もっと複雑です。知らない動物には、急に手を出さず、飼い主に聞いてからにしましょう。</p>

<h2>獣医師になるまで：大学6年＋国家試験</h2>
<ol>
<li><b>獣医学科のある大学で、6年間学ぶ。</b>大学はふつう4年ですが、獣医学は、医学・歯学と同じ6年と、法律（学校教育法）で決まっています。</li>
<li><b>獣医師国家試験に合格する。</b>農林水産省が、毎年1回以上行います。</li>
<li><b>農林水産大臣から、免許を受ける。</b>そのあとも、2年ごとに届出をします。</li>
</ol>
<h3>仕事の種類は、動物病院だけではない</h3>
{JOB_T}
<p>令和6年の届出の数です（合わせて{JOB_ALL:,}人）。ペットをみる獣医師は約4割。食肉の検査や、家畜の伝染病を防ぐ仕事は、わたしたちの食べ物と健康も守っています。</p>

<h2>人の食べ物で、犬・ねこに危ないもの</h2>
<p>人には平気でも、動物には毒になる食べ物があります。さいたま市の資料にのっている、おもな例です。</p>
{FOOD_T}
<p>もし食べてしまったら、<b>おうちだけで決めずに、すぐに動物病院へ電話</b>してください。「何を・いつ・どのくらい」食べたかを伝えると、助けになります。</p>

<h2>本当に具合が悪いときは、動物病院へ</h2>
<p>このゲームの病気は、手がかりがはっきり出るように、かんたんにしてあります。本物では、同じ「食べない」でも理由はたくさんあり、いくつかの病気が重なることもあります。とくに、うさぎや鳥は、具合の悪さをかくします。いつもとちがうと感じたら、早めに相談しましょう。</p>
<p>ふだんから、体重・食べた量・うんちのようすをメモしておくと、話せない動物の、かわりの言葉になります。</p>

<h2>たしかめクイズ</h2>
<div class="js-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（設定）</h2>
<ul>
<li>「がまん」は、はじめが{K['P0']}で、検査ごとにへる数（話{K['COST']['talk']}・見る{K['COST']['look']}・体重{K['COST']['weight']}・体温{K['COST']['temp']}・ちょうしん器{K['COST']['heart']}・レントゲン{K['COST']['xray']}）は、このページの設定です。やさしい・むずかしいで、へり方が変わります。</li>
<li>こわいときの心拍は、がまんが{K['CALM']}より下がると上がりはじめ、いちばんこわいときに{1 + K['FEAR']:.2f}倍になる設定です。</li>
<li>病気のときの体温・体重のへり方、かごや水そうの温度のめやすも設定です。</li>
<li>カナリアの心拍は、「小さな歌う鳥は1分に500回になる」という説明に合わせて、500回前後で鳴らしています。カメの呼吸の速さは設定です。</li>
<li>本物では、血液の検査や、くわしい観察もします。手当ても、もっと時間がかかり、何度も通うことがあります。</li>
<li>動物はその場で元気になりますが、本物では、ゆっくりよくなります。</li>
</ul>

<h2>まとめ</h2>
<p>獣医師の力は、たくさん検査をすることより、<b>小さな手がかりをつなげて考えること</b>にあります。小さい動物の速い心ぞうの音も、カメのゆっくりな音も、その動物の「いつも」。よく見て、よく聞いて、いつもとちがう所に気づけたら、名推理のはじまりです。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


MSD = "https://www.msdvetmanual.com/"
REFS = [
    "MSD獣医マニュアル「Resting Heart Rates」 " + a(MSD + "multimedia/table/resting-heart-rates") + " （犬70〜120・ねこ120〜140・うさぎ180〜350・マウス450〜750・ぞう25〜35 など、1分の心拍）",
    "MSD獣医マニュアル「Resting Respiratory Rates」 " + a(MSD + "multimedia/table/resting-respiratory-rates") + " （犬18〜34・ねこ16〜40、1分の呼吸）",
    "MSD獣医マニュアル「Normal Rectal Temperature Ranges」 " + a(MSD + "multimedia/table/normal-rectal-temperature-ranges") + " （犬37.5〜39.2℃・ねこ38.1〜39.2℃・うさぎ38.6〜40.1℃）",
    "うさぎの呼吸（1分に30〜60回）：獣医学の総説（PubMed Central） " + a("https://pmc.ncbi.nlm.nih.gov/articles/PMC7258697/"),
    "MSD獣医マニュアル「Management of Pet Birds」 " + a(MSD + "exotic-and-laboratory-animals/pet-birds/management-of-pet-birds") + " （300gより軽い鳥の呼吸は1分に30〜60回、インコのなかまの体温は39〜41℃）",
    "MSD獣医マニュアル「Description and Physical Characteristics of Birds」 " + a(MSD + "bird-owners/description-and-physical-characteristics-of-birds/description-and-physical-characteristics-of-birds") + " （小さな歌う鳥の心拍は1分に500回になることも。こわいときや運動で上がる）",
    "MSD獣医マニュアル「Signs of Illness in Pet Birds」 " + a(MSD + "bird-owners/routine-care-and-breeding-of-birds/signs-of-illness-in-pet-birds") + " （羽をふくらませる、息に合わせて尾が上下にゆれる、など）",
    "カメの心拍と温度：Frontiers in Veterinary Science（2025）アペレマ（Rhinoclemmys punctularia）の心電図の研究 " + a("https://www.frontiersin.org/articles/10.3389/fvets.2025.1516112/full") + " （記録の終わりの平均：25〜26℃で59.00回、19〜20℃で41.33回）",
    "MSD獣医マニュアル「Disorders and Diseases of Reptiles」 " + a(MSD + "all-other-pets/reptiles/disorders-and-diseases-of-reptiles") + " （光・温度・栄養の不足と、ほねやこうらの病気、息の病気、カビ、くちばしののびすぎ）",
    "MSD獣医マニュアル「Noninfectious Diseases of Rabbits」 " + a(MSD + "exotic-and-laboratory-animals/rabbits/noninfectious-diseases-of-rabbits") + " （歯は一生のびる、おなかの動きがにぶくなる病気、足のうらのはれ）／「Providing a Home for a Rabbit」 " + a(MSD + "all-other-pets/rabbits/providing-a-home-for-a-rabbit") + " （27℃より暑い所に長くいると具合が悪くなることがある）／「Parasitic Diseases of Rabbits」 " + a(MSD + "exotic-and-laboratory-animals/rabbits/parasitic-diseases-of-rabbits") + " （耳ダニ）",
    "MSD獣医マニュアル（犬） 耳のえんしょう " + a(MSD + "dog-owners/ear-disorders-of-dogs/ear-infections-and-otitis-externa-in-dogs") + " ／歯の病気 " + a(MSD + "dog-owners/digestive-disorders-of-dogs/dental-disorders-of-dogs") + " ／おなかの病気（飲みこんだ物、レントゲン、カメラのついた管） " + a(MSD + "dog-owners/digestive-disorders-of-dogs/disorders-of-the-stomach-and-intestines-in-dogs"),
    "MSD獣医マニュアル（ねこ） はく・毛玉 " + a(MSD + "cat-owners/digestive-disorders-of-cats/vomiting-in-cats") + " ／ねこのかぜ " + a(MSD + "cat-owners/lung-and-airway-disorders-of-cats/feline-respiratory-disease-complex-feline-viral-rhinotracheitis-feline-calicivirus"),
    "農林水産省「獣医師、獣医療」 " + a("https://www.maff.go.jp/j/syouan/tikusui/zyui/index.html") + " （獣医学科のある大学で学び、国家試験に合格し、免許を受ける。2年ごとの届出）",
    "農林水産省「獣医事をめぐる情勢」（令和8年12月） " + a("https://www.maff.go.jp/j/syouan/tikusui/zyui/attach/pdf/index-30.pdf") + " （分野別の獣医師の数。令和6年）",
    "学校教育法 第87条 " + a("https://laws.e-gov.go.jp/law/322AC0000000026") + " （獣医学の課程は6年）／獣医師法 " + a("https://laws.e-gov.go.jp/law/324AC0000000186") + " （国家試験は毎年少なくとも1回、免許は農林水産大臣）",
    "さいたま市「犬猫の主な中毒及び症状」 " + a("https://www.city.saitama.lg.jp/008/004/003/newsfromawmcenter/newstogeneralpublic/p033557.html") + " ／東京都「ペットの食事について」 " + a("https://www.hokeniryo.metro.tokyo.lg.jp/kankyo/aigo/doubutsu_oshirase/petfood.html"),
    "実験の体重は、マウス・ハムスター・モルモット・うさぎは MSD獣医マニュアルの説明のはんいから選び、ねこ・犬・ひつじ・うま・ぞうは、このページのめやすです。グラフの線は、心拍のはんいの（対数での）まん中を使って計算しました。",
]

STAGE = r"""
<style>
.panel h2.js-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.js-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fff4e6;border:1.5px solid #ffc078;border-radius:12px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.js-req b{color:#c2410c;font-size:12.5px;white-space:nowrap}
.js-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
.js-note{font-size:13.5px;color:var(--ink);background:#f3f7f1;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7}
.js-mode{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:0 0 10px}
.js-mode button,.js-sn button{border:1.5px solid var(--line);background:#fff;border-radius:12px;padding:9px 8px;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:44px}
.js-mode button.on{background:#2f7d6c;border-color:#2f7d6c;color:#fff}
#jsWrap{position:relative;border-radius:16px;overflow:hidden;border:1px solid #b9a386;background:#f2d6b2;scroll-margin-top:70px}
#jsMain{display:block;width:100%;aspect-ratio:16/9;cursor:pointer;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;outline-offset:-3px}
#labCv{display:block;width:100%;height:520px;border-radius:14px;border:1px solid #dccbb0;cursor:pointer;touch-action:manipulation}
.js-msg{font-size:14.5px;line-height:1.65;margin:10px 0;padding:10px 13px;border-radius:12px;background:#f6f1e7;border-left:5px solid #cdb893;min-height:70px;display:flow-root}
.js-msg.hot{background:#fff1dc;border-color:#e58a2f}.js-msg.warn{background:#eaf1f6;border-color:#5b87a6}.js-msg i{font-style:normal;color:#35617e;font-weight:700}
.js-big{display:block;width:100%;border:0;border-radius:16px;background:linear-gradient(#e9774f,#cf5230);color:#fff;font:inherit;font-weight:800;font-size:19px;min-height:62px;padding:10px;cursor:pointer;box-shadow:0 5px 0 #93351c,0 10px 18px rgba(120,50,20,.25);touch-action:manipulation}
.js-big:active{transform:translateY(4px);box-shadow:0 1px 0 #93351c}
.js-sub{display:block;margin:14px auto 0;border:0;background:none;color:#2f6d86;font:inherit;font-weight:700;font-size:14px;text-decoration:underline;cursor:pointer;min-height:44px}
.js-lv{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:0 0 12px}
.js-lv button{border:1.5px solid var(--line);background:#fff;border-radius:12px;min-height:46px;font:inherit;font-size:14px;font-weight:800;cursor:pointer;color:var(--ink)}
.js-lv button.on{background:#fff1dc;border-color:#e58a2f;color:#9a4a08}
.js-best{text-align:center;font-size:13px;color:var(--ink-2);font-weight:700;margin:12px 0 0}
.js-tab{display:grid;grid-template-columns:1fr 1.45fr;gap:6px;margin:0 0 10px}
.js-tab button{border:0;border-radius:12px;background:#ece5d6;color:#5a4a38;font:inherit;font-size:14px;font-weight:800;min-height:46px;cursor:pointer;padding:6px}
.js-tab button.on{background:#4d3a2a;color:#fff}
.js-tab button.puls{background:#e5862a;color:#fff;animation:jsP 1s infinite alternate}
@keyframes jsP{to{box-shadow:0 0 0 5px rgba(229,134,42,.28)}}
.js-tg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}
.js-tg button{border:1.5px solid #cbd9d3;border-bottom-width:4px;background:#fff;border-radius:13px;min-height:78px;padding:6px 2px 5px;font:inherit;cursor:pointer;color:#23443c;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;touch-action:manipulation}
.js-tg svg{width:25px;height:25px;fill:none;stroke:#2f7d6c;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.js-tg span{font-size:13px;font-weight:800;line-height:1.25}.js-tg small{font-size:11.5px;color:#67766f;font-weight:700}
.js-tg button.on{background:#dff1ea;border-color:#2f7d6c}.js-tg button.dn{background:#f4f3ee;color:#8a8a80}.js-tg button.dn svg{stroke:#a9aaa0}.js-tg button:active{transform:translateY(2px)}
.js-calm{margin-top:12px;background:#fbf3ea;border-radius:13px;padding:10px 11px}
.js-calm p{margin:0 0 8px;font-size:13px;line-height:1.55}.js-calm p b{color:#a14c22}
.js-calm div{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}
.js-calm button{border:1.5px solid #e3b996;background:#fff;border-radius:11px;min-height:46px;font:inherit;font-size:13px;font-weight:800;color:#7a3c18;cursor:pointer;padding:4px}
.js-calm button:disabled{opacity:.45;cursor:default}
.js-clues{background-position:0 11px!important;list-style:none;margin:0 0 14px!important;padding:12px 13px 12px 26px!important;background:repeating-linear-gradient(#fffdf4 0 27px,#e8dfc8 27px 28px);border-radius:6px 14px 14px 6px;border:1px solid #e0d3b4;border-left:9px solid #a9713f}
.js-clues li{font-size:13.5px;line-height:28px;margin:0;color:#4a3c2c;list-style:none}.js-clues b{display:inline-block;margin-right:8px;color:#7a6a54;font-size:12.5px}.js-clues li.ab{font-weight:700;color:#b03a22}.js-clues li.ab b{color:#b03a22}.js-clues i{display:block;font-style:normal;color:#35617e;font-size:12.5px}
.js-ct{font-size:14px;font-weight:800;margin:0 0 8px}
.js-cands,.js-care{display:grid;gap:8px}
.js-cands button,.js-care button{display:block;width:100%;text-align:left;border:1.5px solid #d8c7a8;border-bottom-width:4px;border-radius:13px;background:#fff;padding:9px 13px;font:inherit;cursor:pointer;color:var(--ink);min-height:54px;touch-action:manipulation}
.js-cands b{display:block;font-size:15px}.js-cands span{display:block;font-size:12.5px;color:var(--ink-2);line-height:1.5}.js-cands em{font-style:normal;font-size:12.5px;font-weight:800}.js-cands em.ok{color:#1f7d55}.js-cands em.ng{color:#8b6f63}.js-cands button.x{opacity:.45;text-decoration:line-through}
.js-care button{font-weight:800;font-size:15px}
.js-prog{height:18px;border-radius:9px;background:#e8dfd0;overflow:hidden;margin-top:12px}.js-prog i{display:block;height:100%;width:0;background:linear-gradient(90deg,#61c59a,#2f9e78);border-radius:9px}
.js-res{background:#fffaf0;border:1.5px solid #ecd9b4;border-radius:14px;padding:12px 14px;margin:0 0 14px}
.js-res p{margin:0 0 8px;line-height:1.7;font-size:14px}.js-star{font-size:25px!important;color:#eda621;letter-spacing:2px}.js-star i{font-style:normal;color:#ddd2bd}.js-star b{font-size:21px;color:#4d3a2a;letter-spacing:0;margin-left:6px}
.js-kar{font-weight:800}.js-res em{display:inline-block;white-space:nowrap;line-height:1.5;vertical-align:3px;font-style:normal;background:#d9502f;color:#fff;font-size:11.5px;border-radius:6px;padding:2px 7px;font-weight:800}.js-rank{font-size:21px!important;font-weight:800}
.js-pt{display:grid;grid-template-columns:1fr 1fr;gap:4px 14px;list-style:none;margin:0!important;padding:0!important;font-size:13px}.js-pt li,.js-day li{list-style:none;margin:0;display:flex;justify-content:space-between;gap:8px;line-height:1.6}.js-tip{color:#35617e;font-weight:700;margin-top:8px!important}
.js-day{list-style:none;margin:0!important;padding:0!important;font-size:13.5px}.js-day li{border-top:1px dashed #e0d0b0;padding:7px 0;display:block}.js-day span{float:right;font-weight:800}
.js-alb{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:8px}.js-alb>div{background:#f8f3e8;border-radius:12px;padding:9px}.js-alb h3{margin:0 0 6px!important;font-size:14px!important}.js-alb span{display:block;font-size:12.5px;border-radius:8px;padding:4px 8px;margin:4px 0;background:#ebe3d2;color:#988a74;line-height:1.4}.js-alb span.got{background:#dff1ea;color:#1d5f4f;font-weight:700}
.js-sn{display:flex;gap:8px;align-items:center;justify-content:space-between;margin:10px 0 0;flex-wrap:wrap}.js-sn button{padding:9px 14px}
.js-sn small{font-size:12.5px;color:var(--ink-2)}
.js-sl label{display:flex;justify-content:space-between;font-weight:800;font-size:14.5px;margin:14px 0 4px}.js-sl b{color:#7b4fa0;font-size:18px}.js-sl input{width:100%;min-height:40px;accent-color:#7b4fa0;margin:0}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}
.article h3{font-size:16px;margin:18px 0 6px}
.js-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.js-quiz summary{cursor:pointer;font-weight:700}.js-quiz p{margin:8px 0 2px}
[hidden]{display:none!important}
@media (min-width:761px){.js-tg{grid-template-columns:repeat(6,minmax(0,1fr))}.js-cands{grid-template-columns:1fr 1fr}.js-care{grid-template-columns:repeat(3,1fr)}}
@media (max-width:640px){#jsMain{aspect-ratio:1/1}#labCv{height:440px}.js-alb{grid-template-columns:1fr 1fr}}
@media (prefers-reduced-motion:reduce){.js-tab button.puls{animation:none}}
</style>
"""

BODY = r"""
  <section class="panel" id="jsPanel">
    <div class="js-mode" role="group" aria-label="モードをえらぶ">
      <button type="button" id="mGame" class="on" aria-pressed="true">しんさつする</button>
      <button type="button" id="mLab" aria-pressed="false">心ぞうの実験</button>
    </div>
    <div id="boxGame">
      <div id="jsWrap"><canvas id="jsMain" tabindex="0" role="img" aria-label="動物病院の絵。まちあい室に、犬・うさぎ・ねこ・カメ・カナリアが待っています。タップすると、しんさつが始まります"></canvas></div>
      <p class="js-msg" id="jsMsg" aria-live="polite">まちあい室に、みんなが待っています。<b>話せない動物</b>の「どうしたの？」を、つきとめよう。</p>
      <div id="jsStart">
        <button type="button" class="js-big" id="jsGo" style="margin-bottom:16px">つぎの方、どうぞ！</button>
        <div class="js-lv" role="group" aria-label="むずかしさ"><button type="button" data-lv="0">やさしい</button><button type="button" data-lv="1">ふつう</button><button type="button" data-lv="2">むずかしい</button></div>
        <p class="js-best" id="jsBest"></p>
      </div>
      <div id="jsExam" hidden>
        <div class="js-tab" role="tablist"><button type="button" id="tabTool" role="tab">しらべる</button><button type="button" id="tabNote" role="tab">ノートで考える</button></div>
        <div id="jsTools">
          <div class="js-tg" id="jsTG"></div>
          <div class="js-calm"><p><b>いまのようす：</b><span id="jsMood"></span></p><div><button type="button" data-calm="pet">なでる</button><button type="button" data-calm="towel">タオルで<br>つつむ</button><button type="button" data-calm="wait">しずかに<br>待つ</button></div><p style="margin:7px 0 0;font-size:12.5px">落ち着かせると、がまんがもどります（<span id="jsCalmN"></span>）</p></div>
        </div>
        <div id="jsNote" hidden>
          <ul class="js-clues" id="jsClues"></ul>
          <p class="js-ct">考えられるのは、どれ？（おすと、見立てが決まります）</p>
          <div class="js-cands" id="jsCands"></div>
        </div>
      </div>
      <div id="jsCare" hidden><div class="js-care" id="jsCareL"></div><div id="jsCareP" hidden><div class="js-prog"><i id="jsCareB"></i></div></div></div>
      <div id="jsHome" hidden></div>
      <div id="jsEnd" hidden></div>
      <div class="js-sn"><button type="button" id="jsSnd" aria-pressed="false">🔇 音なし</button><small>音を入れると、本当の速さの心音が聞けます</small></div>
      <h2 class="js-h">あつめたカルテ（<span id="jsAlbN"></span>）</h2>
      <div class="js-alb" id="jsAlb"></div>
    </div>
    <div id="boxLab" hidden>
      <canvas id="labCv" role="img" aria-label="体の重さと心拍の両対数グラフと、ならんで打つ4つの心ぞう。動物をタップすると、心ぞうが入れかわります"></canvas>
      <p class="js-msg" id="labMsg" aria-live="polite">グラフの<b>動物をタップ</b>すると、下の心ぞうが入れかわります。心ぞうをタップすると、その音になります。</p>
      <div class="js-sl"><label for="labKg"><span>なぞの動物の、体の重さ</span><b id="labKgV"></b></label><input type="range" id="labKg" min="-1.7" max="3.8" step="0.01" value="1.48"></div>
      <p class="js-note" id="labOut" style="margin:4px 0 12px"></p>
      <button type="button" class="js-big" id="labRace">10秒で、何回うつ？</button>
      <div class="js-sn" style="margin-top:18px"><button type="button" id="labSnd">🔇 音なし</button><small>小さい心ぞうほど、高い音にしています（音の高さは演出）</small></div>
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
  'use strict';
  const D = __DATA__, K = D.K;
  const $ = id => document.getElementById(id);
  const TAU = Math.PI * 2, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const RM = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const pick = (a, r) => a[Math.floor(r() * a.length)];
  const shuf = (a, r) => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const mk = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.ceil(w)); c.height = Math.max(1, Math.ceil(h)); return c; };
  const rgb = (c, a) => a === undefined ? `rgb(${c[0] | 0},${c[1] | 0},${c[2] | 0})` : `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`;
  const mix = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
  const vn = (() => { const r = rng(77), g = []; for (let i = 0; i < 1024; i++) g.push(r()); const h = (x, y) => g[((x & 31) + (y & 31) * 32)]; return (x, y) => { const xi = Math.floor(x), yi = Math.floor(y), u = sm(x - xi), v = sm(y - yi); return lerp(lerp(h(xi, yi), h(xi + 1, yi), u), lerp(h(xi, yi + 1), h(xi + 1, yi + 1), u), v); }; })();

  // =====================================================================
  // 1) しんさつの中身（絵とは切りはなしてある。__t の自動プレイも同じ関数を使う）
  // =====================================================================
  const AN = D.animals, CD = {}; D.conds.forEach(c => CD[c.id] = c);
  const LV = K.LV;
  // 患者を1ぴき作る：動物・病気・心拍や体温・気持ち・候補が毎回変わる
  function newCase(level, r, sp, cid) {
    const A = AN[sp], L = LV[level], c = cid ? CD[cid] : pick(D.conds.filter(q => q.sp === sp), r);
    const oth = shuf(D.conds.filter(q => q.sp === sp && q.id !== c.id), r).sort((a, b) => (b.grp === c.grp) - (a.grp === c.grp)).slice(0, L.cand - 1);
    const hr = Math.round(lerp(A.hr[0], A.hr[1], .12 + .76 * r())), rr = Math.round(lerp(A.rr[0], A.rr[1], .15 + .7 * r()));
    const st = { level, sp, c, name: pick(D.names, r), coat: Math.floor(r() * A.coats), owner: Math.floor(r() * 4), mood: pick(['near', 'hide', 'still'], r), seed: Math.floor(r() * 1e6), cands: shuf([c, ...oth], r).map(q => q.id), out: [], clues: [], P: K.P0, calm: L.calm, talk: 0, hr: c.hrSet ? Math.round(lerp(c.hrSet[0], c.hrSet[1], r())) : hr, rr: Math.round(rr * (c.rrK || 1)), temp: 0, kg: 0, kg0: 0, miss: 0, careMiss: 0, ncost: 0, done: false, noise: r() < L.noise };
    const t0 = A.temp; st.temp = +(c.sig.temp && c.sig.temp[2] ? lerp(c.sig.temp[2][0], c.sig.temp[2][1], r()) : lerp(t0[0], t0[1], .15 + .7 * r())).toFixed(1);
    st.kg0 = lerp(A.kg[0], A.kg[1], r()); st.kg = st.kg0 * (c.sig.weight ? lerp(.86, .92, r()) : lerp(.985, 1.015, r()));
    return st;
  }
  const fear = st => clamp((K.CALM - st.P) / K.CALM, 0, 1);              // がまんが CALM より下がると、こわさが 0→1
  const hrNow = st => st.hr * (1 + K.FEAR * fear(st));                    // こわいほど、心ぞうは速くなる
  const fmtKg = (v) => v < 1 ? Math.round(v * 1000) + ' g' : v.toFixed(v < 3 ? 2 : 1) + ' kg';
  const cost = (st, id) => { const L = LV[st.level], b = K.COST[id] || K.COST.look, s = st.c.sore === id ? K.SORE : 0; return Math.round((b + s) * L.k); };
  const has = (st, id) => st.clues.some(q => q.id === id);
  // しらべる：がまんがへって、手がかりが1つふえる
  function exam(st, id) {
    if (has(st, id)) return null;
    if (id === 'talk') { if (st.talk >= 2) return null; id = st.talk ? 'q2' : 'q1'; if (st.P <= 0) return null; st.talk++; }
    if (st.P <= 0) return null;
    const f = fear(st), A = AN[st.sp], c = st.c, sig = c.sig[id], co = id[0] === 'q' && id.length === 2 ? Math.round(K.COST.talk * LV[st.level].k) : cost(st, id);
    st.P = Math.max(0, st.P - co); st.ncost += co;
    let ab = !!sig, tx = sig ? sig[1] : A.ok[id], note = '';
    if (id === 'heart') { const v = Math.round(st.hr * (1 + K.FEAR * f)); st.hrSeen = v; const lo = A.hr[0], hi = A.hr[1], hit = v < lo * .97 ? 'low' : v > hi * 1.03 ? 'high' : 'ok'; tx = `1分に ${v}回（${A.hrLabel}）`; if (hit === 'high' && f > .12) { note = 'こわくて速くなっているのかも。落ち着いてから、はかりたかった！'; } ab = hit === 'low'; }
    if (id === 'temp') tx = `${st.temp.toFixed(1)} ℃（${A.tempLabel}）`;
    if (id === 'weight') tx = `${fmtKg(st.kg)}（前は ${fmtKg(st.kg0)}）${sig ? ' へっている' : ' ほぼ同じ'}`;
    if (id === 'q2' && st.noise && !(c.key.includes('q2'))) { tx = A.noise[(st.seed >> 3) % A.noise.length] + '。' + (sig ? sig[1] : A.ok.q2); }
    const cl = { id, code: sig ? sig[0] : 'ok', ab, tx, note, f }; st.clues.push(cl); return cl;
  }
  function calm(st, how) { if (st.calm <= 0) return null; st.calm--; const ok = D.calm[st.mood] === how; st.P = clamp(st.P + (ok ? K.CALMUP : K.CALMNG), 0, 100); return ok; }
  // 手がかりと候補の相性： 1=合う -1=合わない 0=どちらとも言えない
  function fit(st, cid, cl) { const q = CD[cid], s = q.sig[cl.id]; if (cl.id === 'heart') { if (q.hrSet) return cl.code === 'ok' && !cl.ab ? -1 : 1; return cl.ab ? -1 : 0; } if (s) { if (s[0] === cl.code) return cl.ab ? 1 : 0; return q.key.includes(cl.id) ? -1 : 0; } return cl.ab && D.hard.includes(cl.id) ? -1 : 0; }
  const score = (st, cid) => st.clues.reduce((a, cl) => a + fit(st, cid, cl) * (CD[cid].key.includes(cl.id) ? 3 : 1), 0);
  function judge(st, cid) { if (cid === st.c.id) return true; st.miss++; st.out.push(cid); st.P = Math.max(0, st.P - K.WRONG); return false; }
  const proof = st => st.clues.some(q => (q.ab || q.id === 'heart' && st.c.hrSet) && st.c.key.includes(q.id));
  function points(st) { const a = Math.max(0, K.PT.dx - st.miss * K.PT.miss), b = proof(st) ? K.PT.proof : 0, c = st.careMiss ? 0 : K.PT.care, d = Math.round(st.P / 100 * K.PT.pat); return { a, b, c, d, sum: a + b + c + d }; }
  const stars = p => p >= K.STAR[1] ? 3 : p >= K.STAR[0] ? 2 : 1;
  function careOpts(st, r) { const o = shuf(st.cands.filter(q => q !== st.c.id && CD[q].care.t !== st.c.care.t), r).slice(0, 2); return shuf([st.c.id, ...o], r); }
  // 自動プレイ： random=あてずっぽう / novice=目についた検査を順に / smart=手がかりから次をえらぶ
  function autoCase(st, how, r) {
    const ex = AN[st.sp].exams; const left = () => ex.filter(e => !has(st, e) && !(e === 'talk' && st.talk >= 2));
    if (how === 'novice') { for (let i = 0; i < 7 && st.P > 12; i++) { const e = pick(left(), r); if (!e) break; exam(st, e); if (st.P < 35 && st.calm) calm(st, pick(['pet', 'towel', 'wait'], r)); if (proof(st) && r() < .75) break; } }
    if (how === 'smart') { exam(st, 'talk'); for (let i = 0; i < 9 && st.P > 0 && !proof(st); i++) { if (st.P < 45 && st.calm) calm(st, D.calm[st.mood]); const cs = st.cands.filter(q => !st.clues.some(cl => fit(st, q, cl) < 0)).sort((a, b) => score(st, b) - score(st, a)); let e = null; for (const q of cs) { e = CD[q].key.map(k => k === 'q1' || k === 'q2' ? 'talk' : k).filter(k => left().includes(k)).sort((a, b) => cost(st, a) - cost(st, b))[0]; if (e) break; } if (!e || cs.length < 2) break; exam(st, e); } }
    for (let g = 0; g < 9; g++) { const cs = st.cands.filter(q => !st.out.includes(q)); let q; if (how === 'random') q = pick(cs, r); else { const m = Math.max(...cs.map(z => score(st, z))); q = pick(cs.filter(z => score(st, z) === m), r); } if (judge(st, q)) break; }
    if (how === 'random' && r() < .67 || how === 'novice' && r() < .15) st.careMiss++;
    return points(st).sum;
  }
  function sim(how, level, n, seed) { const r = rng(seed || 5), L = LV[level]; let win = 0, s = 0, first = 0, tot = 0, three = 0; for (let i = 0; i < (n || 300); i++) { let a = 0; for (let j = 0; j < L.n; j++) { const st = newCase(level, r, pick(Object.keys(AN), r)); const p = autoCase(st, how, r); a += p; tot++; if (!st.miss) first++; if (p >= K.STAR[1]) three++; } a /= L.n; s += a; if (a >= K.PASS) win++; } n = n || 300; return { pass: +(win / n).toFixed(3), avg: +(s / n).toFixed(1), firstTry: +(first / tot).toFixed(3), star3: +(three / tot).toFixed(3) }; }

  // 体の重さと心拍：両対数の直線を、MSD獣医マニュアルのはんいのまん中から最小二乗で求める
  const LAB = D.lab, FIT = (() => { const X = LAB.map(a => Math.log10(a.kg)), Y = LAB.map(a => Math.log10(Math.sqrt(a.lo * a.hi))), n = X.length, mx = X.reduce((a, b) => a + b) / n, my = Y.reduce((a, b) => a + b) / n; const b = X.reduce((s, x, i) => s + (x - mx) * (Y[i] - my), 0) / X.reduce((s, x) => s + (x - mx) ** 2, 0); return { b, a: 10 ** (my - b * mx) }; })();
  const predict = kg => FIT.a * kg ** FIT.b;

  // =====================================================================
  // 2) 音（はじめは消音）
  // =====================================================================
  let AC = null, snd = false, master = null;
  function audio() { if (!AC) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return; AC = new C(); master = AC.createGain(); master.gain.value = .8; master.connect(AC.destination); } if (AC.state === 'suspended') AC.resume(); }
  function tone(f0, f1, d, g, type, when, lp) { if (!snd || !AC) return; const t = AC.currentTime + (when || 0), o = AC.createOscillator(), v = AC.createGain(); o.type = type || 'sine'; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + d); v.gain.setValueAtTime(0.0001, t); v.gain.exponentialRampToValueAtTime(g, t + Math.min(.02, d * .2)); v.gain.exponentialRampToValueAtTime(.0001, t + d); let n = o; if (lp) { const q = AC.createBiquadFilter(); q.type = 'lowpass'; q.frequency.value = lp; o.connect(q); n = q; } n.connect(v); v.connect(master); o.start(t); o.stop(t + d + .02); }
  let nbuf = null;
  function hiss(d, g, f, q, when) { if (!snd || !AC) return; if (!nbuf) { nbuf = AC.createBuffer(1, AC.sampleRate, AC.sampleRate); const a = nbuf.getChannelData(0); for (let i = 0; i < a.length; i++) a[i] = Math.random() * 2 - 1; } const t = AC.currentTime + (when || 0), s = AC.createBufferSource(), b = AC.createBiquadFilter(), v = AC.createGain(); s.buffer = nbuf; s.loop = true; b.type = 'bandpass'; b.frequency.value = f; b.Q.value = q || 1; v.gain.setValueAtTime(.0001, t); v.gain.linearRampToValueAtTime(g, t + d * .45); v.gain.linearRampToValueAtTime(.0001, t + d); s.connect(b); b.connect(v); v.connect(master); s.start(t, Math.random() * .5); s.stop(t + d + .02); }
  function thump(T, g, size) { const k = size || 1, d = Math.min(.12, T * .35); tone(92 * k, 48 * k, d, g, 'triangle', 0, 260 * k); tone(120 * k, 70 * k, d * .75, g * .7, 'triangle', Math.min(.3, T * .36), 330 * k); }
  const SE = {
    tap() { tone(520, 760, .07, .12, 'triangle'); }, clue() { tone(660, 660, .09, .13, 'triangle'); tone(990, 990, .16, .13, 'triangle', .08); },
    good() { [523, 659, 784, 1047].forEach((f, i) => tone(f, f, .22, .14, 'triangle', i * .09)); }, oops() { tone(330, 262, .22, .12, 'triangle'); tone(262, 233, .3, .1, 'triangle', .16); },
    shutter() { hiss(.06, .3, 2400, .7); tone(140, 70, .12, .2, 'square', .05, 400); }, rub() { hiss(.16, .06, 2600, .8); },
    cry(sp) { if (sp === 'dog') { tone(420, 210, .13, .3, 'sawtooth', 0, 1100); tone(430, 220, .14, .3, 'sawtooth', .24, 1100); } else if (sp === 'cat') { tone(520, 820, .22, .13, 'sawtooth', 0, 1700); tone(820, 430, .34, .13, 'sawtooth', .2, 1500); } else if (sp === 'bird') { for (let i = 0; i < 7; i++) tone(3000 + 500 * Math.sin(i * 2), 4200, .07, .08, 'sine', i * .085); } else if (sp === 'rabbit') { tone(150, 70, .1, .3, 'triangle'); tone(150, 70, .1, .3, 'triangle', .18); } else tone(300, 240, .25, .1, 'sine'); },
  };
  // =====================================================================
  // 3) 動物の絵：毛を1本ずつ生やした部品（スプライト）を作り、部品ごとに動かす。光は左上から
  // =====================================================================
  const RES = clamp((window.devicePixelRatio || 1) * 1.35, 1.7, 2.8);
  // d=形（SVGパス） b=[左,上,右,下] o={col(x,y),dir(x,y),len,den,wid,shade}
  function fur(d, b, o) {
    const pad = 9, w = b[2] - b[0] + pad * 2, h = b[3] - b[1] + pad * 2, ox = pad - b[0], oy = pad - b[1], c = mk(w * RES, h * RES), x = c.getContext('2d'), p = new Path2D(d), r = rng(o.seed || 1);
    x.setTransform(RES, 0, 0, RES, ox * RES, oy * RES);
    const cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2, rx = (b[2] - b[0]) / 2, ry = (b[3] - b[1]) / 2, sh = o.shade === undefined ? 1 : o.shade;
    const lit = (X, Y) => { const u = (X - cx) / rx, v = (Y - cy) / ry, z = Math.sqrt(Math.max(0, 1.25 - u * u - v * v)); return clamp(.80 + sh * (-.20 * u - .21 * v + .20 * (z - .62)), .42, 1.22); };
    x.save(); x.clip(p); for (let Y = b[1]; Y < b[3]; Y += 4) for (let X = b[0]; X < b[2]; X += 4) { const l = lit(X + 2, Y + 2) * .93, q = o.col(X + 2, Y + 2); x.fillStyle = `rgb(${q[0] * l | 0},${q[1] * l | 0},${q[2] * l | 0})`; x.fillRect(X, Y, 4.6, 4.6); } x.restore();
    const n = Math.round((b[2] - b[0]) * (b[3] - b[1]) * (o.den || .34)), pts = [];
    for (let i = 0; i < n; i++) { const X = lerp(b[0], b[2], r()), Y = lerp(b[1], b[3], r()); if (x.isPointInPath(p, (X + ox) * RES, (Y + oy) * RES)) pts.push([X, Y, r(), r()]); }
    pts.sort((A, B) => B[1] - A[1]); x.lineCap = 'round';
    for (const [X, Y, u, v] of pts) { const a = (o.dir ? o.dir(X, Y) : Math.PI / 2) + (u - .5) * .55, L = Math.min((o.len || 6) * (.6 + v * .7), o.air ? 99 : Math.max(1.4, 4 - Y + (b[3] > 5 ? 99 : 0))), q = o.col(X, Y), l = lit(X, Y) * (.88 + u * .25), bend = (v - .5) * L * .5; x.strokeStyle = `rgba(${Math.min(255, q[0] * l) | 0},${Math.min(255, q[1] * l) | 0},${Math.min(255, q[2] * l) | 0},.8)`; x.lineWidth = (o.wid || .75) * (.6 + u * .6); x.beginPath(); x.moveTo(X, Y); x.quadraticCurveTo(X + Math.cos(a) * L * .5 - Math.sin(a) * bend, Y + Math.sin(a) * L * .5 + Math.cos(a) * bend, X + Math.cos(a) * L, Y + Math.sin(a) * L); x.stroke(); }
    if (o.after) o.after(x, p);
    return { c, x: -ox, y: -oy, w, h };
  }
  const put = (x, p) => x.drawImage(p.c, p.x, p.y, p.w, p.h);
  const at = (x, X, Y, a, sx, sy, f) => { x.save(); x.translate(X, Y); if (a) x.rotate(a); if (sx !== undefined) x.scale(sx, sy === undefined ? sx : sy); f(); x.restore(); };
  const ell = (x, X, Y, a, b, r) => { x.beginPath(); x.ellipse(X, Y, a, b, r || 0, 0, TAU); };
  const soft = (x, X, Y, a, b, c, k) => { x.save(); x.translate(X, Y); x.scale(1, b / a); const g = x.createRadialGradient(0, 0, 0, 0, 0, a); g.addColorStop(0, c); g.addColorStop(k || .55, c.replace(/[\d.]+\)$/, m => (parseFloat(m) * .55) + ')')); g.addColorStop(1, c.replace(/[\d.]+\)$/, '0)')); x.fillStyle = g; x.beginPath(); x.arc(0, 0, a, 0, TAU); x.fill(); x.restore(); };
  // 目：白目を見せず、ふかい色のひとみ＋まぶたの影＋ハイライト
  function eye(x, X, Y, a, b, o) {
    const cl = clamp(o.close || 0, 0, 1); x.save(); x.translate(X, Y); if (o.rot) x.rotate(o.rot);
    if (o.happy) { x.strokeStyle = o.line || '#2a1a12'; x.lineWidth = 2.6; x.lineCap = 'round'; x.beginPath(); x.moveTo(-a, 2); x.quadraticCurveTo(0, -b * 1.25, a, 2); x.stroke(); x.restore(); return; }
    x.save(); x.beginPath(); x.moveTo(-a, 0); x.quadraticCurveTo(-a * .6, -b * 1.35 * (1 - cl), 0, -b * (1 - cl * 1.0)); x.quadraticCurveTo(a * .7, -b * 1.3 * (1 - cl), a, 0); x.quadraticCurveTo(a * .55, b * 1.25 * (1 - cl * .6), 0, b * (1 - cl * .6)); x.quadraticCurveTo(-a * .6, b * 1.25 * (1 - cl * .6), -a, 0); x.closePath();
    x.lineWidth = 2.2; x.strokeStyle = o.line || '#2a1a12'; x.stroke(); x.fillStyle = o.white || '#1d120d'; x.fill(); x.clip();
    const lx = (o.look || 0) * a * .28, ly = (o.lookY || 0) * b * .3, R = Math.max(a, b) * (o.irisR || .98); const g = x.createRadialGradient(lx, ly + R * .35, R * .1, lx, ly, R); g.addColorStop(0, o.i1); g.addColorStop(.75, o.i2); g.addColorStop(1, '#130c08'); x.fillStyle = g; x.beginPath(); x.arc(lx, ly, R, 0, TAU); x.fill();
    x.fillStyle = '#0b0706'; ell(x, lx, ly, R * (o.pw || .55), R * (o.ph || .55)); x.fill();
    x.fillStyle = 'rgba(0,0,0,.32)'; x.fillRect(-a - 2, -b * 1.4, a * 2 + 4, b * .75);
    x.fillStyle = 'rgba(255,255,255,.95)'; x.beginPath(); x.arc(lx - R * .32, ly - R * .34, R * .23, 0, TAU); x.fill(); x.fillStyle = 'rgba(255,255,255,.5)'; x.beginPath(); x.arc(lx + R * .34, ly + R * .36, R * .13, 0, TAU); x.fill(); x.restore();
    if (cl > .85) { x.strokeStyle = o.line || '#2a1a12'; x.lineWidth = 2; x.beginPath(); x.moveTo(-a, 0); x.quadraticCurveTo(0, b * .8, a, 0); x.stroke(); }
    x.restore();
  }
  const CREAM = [250, 240, 222], WHITE = [252, 250, 246];
  const SH = {
    torso: 'M-24,-130 C-46,-112 -52,-72 -51,-36 C-50,-8 -34,0 0,0 C34,0 50,-8 51,-36 C52,-72 46,-112 24,-130 C10,-139 -10,-139 -24,-130Z',
    haunch: 'M-27,1 C-33,-32 -16,-52 3,-50 C25,-46 33,-20 27,1 C20,6 -20,6 -27,1Z', leg: 'M-10.5,-82 C-14,-52 -10,-26 -11.5,-11 C-15,-3 -9,2 0,2 C9,2 15,-3 11.5,-11 C10,-26 14,-52 10.5,-82 C6,-90 -6,-90 -10.5,-82Z',
    paw: 'M-15,0 C-18,-10 -8,-15 0,-15 C8,-15 18,-10 15,0 C10,4 -10,4 -15,0Z',
  };
  const down = (x, y) => Math.PI / 2 - x * .006;
  const SPR = {};
  function build(sp, coat) {
    const key = sp + coat; if (SPR[key]) return SPR[key]; const P = {}; let s = coat * 50 + 3; const F = (d, b, o) => fur(d, b, Object.assign({ seed: ++s }, o));
    if (sp === 'dog') {
      const C = [[214, 134, 62], [72, 56, 50], [236, 214, 178]][coat], C2 = [[184, 98, 38], [40, 32, 32], [214, 184, 140]][coat], L = coat === 2 ? WHITE : CREAM; P.C = C; P.C2 = C2; P.L = L;
      const m = (x, y, f) => mix(C, C2, clamp(vn(x * .05 + 9, y * .05) * .9 + f, 0, 1));
      P.torso = F(SH.torso, [-53, -138, 53, 1], { len: 9, col: (x, y) => { const w = 25 + 10 * vn(y * .09, 3) - Math.max(0, -y - 80) * .12; return mix(L, m(x, y, 0), sm((Math.abs(x) - w) / 9)); }, dir: down });
      P.haunch = F(SH.haunch, [-33, -52, 33, 5], { len: 7, col: (x, y) => m(x, y, .1), dir: x => Math.PI / 2 + x * .01 });
      P.leg = F(SH.leg, [-14, -88, 14, 3], { len: 5, col: (x, y) => mix(L, m(x, y, 0), sm((-y - (coat === 1 ? 26 : 34)) / 24) * (coat === 2 ? .5 : .85)), dir: () => Math.PI / 2 });
      P.paw = F(SH.paw, [-17, -16, 17, 3], { len: 4, col: () => L });
      P.tail = F('M-9,8 C2,-16 30,-28 42,-52 C50,-78 26,-90 17,-73 C16,-56 2,-40 -14,-14Z', [-14, -84, 48, 8], { len: 10, col: (x, y) => mix(L, m(x, y, 0), sm((x * .7 + y * .4 + 30) / 26)), dir: (x, y) => -Math.PI / 2 + (x > 20 ? -1.2 : .8) });
      const hd = 'M-45,-6 C-50,-36 -28,-50 0,-50 C28,-50 50,-36 45,-6 C45,14 26,34 0,36 C-26,34 -45,14 -45,-6Z';
      P.head = F(hd, [-49, -50, 49, 36], { len: 7, col: (x, y) => { const ax = Math.abs(x); const cheek = sm((y - 2 + ax * -.1 + 6 * vn(x * .1, y * .1)) / 12), brow = 1 - sm((Math.hypot((ax - 15) * 1.0, (y + 21) * 1.5) - 5) / 4), blaze = 1 - sm((ax - (4 + (y + 20) * .16)) / 4); return mix(m(x, y, 0), L, clamp(Math.max(cheek, brow * .85, y > -16 ? blaze * .8 : 0), 0, 1)); }, dir: (x, y) => Math.atan2(y + 6 + 18, x * 1.3) });
      P.muz = F('M-22,0 C-23,-12 -10,-17 0,-17 C10,-17 23,-12 22,0 C21,13 10,19 0,19 C-10,19 -21,13 -22,0Z', [-22, -17, 22, 19], { len: 4.5, wid: .6, col: () => L, dir: (x, y) => Math.atan2(y + 14, x * 1.4), shade: 1.1 });
      P.ear = F('M-16,8 C-17,-12 -8,-32 1,-38 C12,-30 18,-8 16,9 C8,13 -8,13 -16,8Z', [-16, -38, 17, 12], { len: 5, col: (x, y) => m(x, y, .25), dir: (x, y) => -Math.PI / 2 + x * .03 });
      P.earIn = 'M-8,6 C-9,-8 -4,-22 1,-28 C8,-20 10,-6 9,7Z';
    } else if (sp === 'cat') {
      const C = [[168, 142, 108], [232, 160, 88], [150, 154, 162]][coat], C2 = [[78, 62, 48], [196, 108, 44], [84, 88, 98]][coat], L = WHITE; P.C = C; P.C2 = C2; P.L = L;
      const st = (x, y, k) => mix(C, C2, sm((Math.sin(y * k + 5 * vn(x * .05, y * .04)) + .15 + .4 * vn(x * .2, y * .2)) * 1.5 - .5));
      P.torso = F('M-22,-126 C-40,-108 -46,-70 -45,-34 C-44,-8 -30,0 0,0 C30,0 44,-8 45,-34 C46,-70 40,-108 22,-126 C10,-134 -10,-134 -22,-126Z', [-47, -133, 47, 1], { len: 7, col: (x, y) => mix(L, st(x, y, .42), sm((Math.abs(x) - 17 - 8 * vn(y * .1, 1)) / 7)), dir: down });
      P.haunch = F(SH.haunch, [-33, -52, 33, 5], { len: 6, col: (x, y) => st(x, y + x * .5, .5), dir: x => Math.PI / 2 + x * .01 });
      P.leg = F(SH.leg, [-14, -88, 14, 3], { len: 4, col: (x, y) => mix(L, st(x, y, .6), sm((-y - 16) / 8)), dir: () => Math.PI / 2 });
      P.paw = F(SH.paw, [-17, -16, 17, 3], { len: 3.5, col: () => L });
      P.tail = F('M-9,6 C6,-14 26,-34 26,-66 C27,-92 10,-94 9,-76 C10,-52 -10,-34 -16,-10Z', [-16, -90, 27, 6], { len: 7, col: (x, y) => st(x * .3, y, .62), dir: () => -Math.PI / 2 });
      P.head = F('M-47,-3 C-50,-30 -28,-43 0,-43 C28,-43 50,-30 47,-3 C46,18 26,33 0,34 C-26,33 -46,18 -47,-3Z', [-49, -43, 49, 34], { len: 6, col: (x, y) => { const ax = Math.abs(x), low = sm((y - 5 - ax * .12) / 7), bl = 1 - sm((ax - 3 - (y + 14) * .3) / 4); const top = y < -14 ? sm((Math.sin(x * .62) + .2) * 1.6) * .9 : 0, ch = ax > 27 ? sm((Math.sin(y * .5 + ax * .12)) * 1.6) * .9 : 0; return mix(mix(C, C2, Math.max(top, ch)), L, clamp(Math.max(low, y > -14 ? bl : 0), 0, 1)); }, dir: (x, y) => Math.atan2(y + 20, x * 1.3) });
      P.muz = F('M-19,0 C-20,-9 -9,-13 0,-13 C9,-13 20,-9 19,0 C18,10 9,14 0,14 C-9,14 -18,10 -19,0Z', [-19, -13, 19, 14], { len: 3.5, wid: .5, col: () => L, dir: (x, y) => Math.atan2(y + 10, x * 1.5), shade: 1 });
      P.ear = F('M-19,10 C-19,-10 -12,-32 -4,-42 C8,-34 19,-8 19,8 C8,14 -10,15 -19,10Z', [-19, -42, 19, 13], { len: 4.5, col: (x, y) => mix(C, C2, .35 + .4 * vn(x * .1, y * .1)), dir: x => -Math.PI / 2 + x * .03 });
      P.earIn = 'M-11,7 C-11,-6 -7,-22 -3,-31 C5,-24 12,-6 11,6Z';
    } else if (sp === 'rabbit') {
      const C = [[196, 156, 118], [246, 242, 236], [128, 122, 124]][coat], C2 = [[154, 110, 76], [226, 216, 206], [88, 82, 86]][coat], L = WHITE; P.C = C; P.C2 = C2; P.L = L; const m = (x, y, f) => mix(C, C2, clamp(vn(x * .08, y * .08) * .8 + f, 0, 1));
      P.torso = F('M-20,-84 C-42,-76 -54,-48 -53,-24 C-52,-4 -34,0 0,0 C34,0 52,-4 53,-24 C54,-48 42,-76 20,-84 C8,-90 -8,-90 -20,-84Z', [-55, -89, 55, 1], { len: 9, col: (x, y) => mix(L, m(x, y, 0), sm((Math.abs(x) - 17 - 10 * vn(y * .1, 2)) / 12)), dir: down });
      P.haunch = F('M-24,1 C-32,-26 -14,-42 4,-41 C22,-38 30,-18 24,1 C18,5 -18,5 -24,1Z', [-30, -43, 30, 4], { len: 8, col: (x, y) => m(x, y, .1), dir: x => Math.PI / 2 + x * .012 });
      P.leg = F('M-8,-46 C-10,-28 -8,-16 -9,-8 C-12,-2 -7,2 0,2 C7,2 12,-2 9,-8 C8,-16 10,-28 8,-46 C5,-52 -5,-52 -8,-46Z', [-11, -51, 11, 3], { len: 5, col: (x, y) => mix(L, m(x, y, 0), sm((-y - 6) / 18)), dir: () => Math.PI / 2 });
      P.paw = F('M-19,0 C-22,-11 -10,-14 0,-14 C10,-14 22,-11 19,0 C12,4 -12,4 -19,0Z', [-21, -14, 21, 3], { len: 5, col: () => L });
      P.tail = F('M-13,0 C-15,-13 -5,-17 0,-17 C8,-17 15,-11 13,1 C8,10 -8,10 -13,0Z', [-14, -17, 14, 9], { len: 9, col: () => L, dir: (x, y) => Math.atan2(y, x) });
      P.head = F('M-33,0 C-37,-26 -18,-40 0,-40 C18,-40 37,-26 33,0 C32,18 18,31 0,32 C-18,31 -32,18 -33,0Z', [-36, -40, 36, 32], { len: 6.5, col: (x, y) => { const ax = Math.abs(x), low = sm((y - 9 + ax * .1) / 9), ring = 1 - sm((Math.hypot(ax - 21, (y + 6)) - 10) / 4); return mix(m(x, y, 0), L, clamp(Math.max(low, ring * .7), 0, 1)); }, dir: (x, y) => Math.atan2(y + 20, x * 1.4) });
      P.muz = F('M-16,0 C-17,-9 -8,-12 0,-12 C8,-12 17,-9 16,0 C15,9 8,12 0,12 C-8,12 -15,9 -16,0Z', [-16, -12, 16, 12], { len: 4, wid: .5, col: () => L, dir: (x, y) => Math.atan2(y + 8, x * 1.5) });
      P.ear = F('M-10,8 C-16,-20 -14,-62 -1,-78 C13,-64 15,-20 10,8 C5,12 -5,12 -10,8Z', [-15, -78, 15, 11], { len: 6, col: (x, y) => m(x, y, .15), dir: x => -Math.PI / 2 + x * .02 });
      P.earIn = 'M-6,2 C-9,-20 -8,-54 -1,-68 C7,-54 9,-20 6,2Z';
    } else if (sp === 'bird') {
      const C = [[255, 206, 52], [244, 142, 74], [240, 238, 226]][coat], C2 = [[236, 160, 24], [206, 92, 44], [206, 200, 180]][coat]; P.C = C; P.C2 = C2; P.L = mix(C, WHITE, .5); const m = (x, y) => mix(P.L, C, sm((vn(x * .1, y * .1) * 1.3 + (x < 10 ? .3 : 0))));
      P.torso = F('M28,-70 C38,-46 28,-14 -2,-5 C-24,1 -44,-3 -52,-12 C-46,-38 -26,-78 6,-88 C18,-90 25,-80 28,-70Z', [-52, -89, 35, 0], { len: 8, wid: 1, col: m, dir: (x, y) => 2.2 });
      P.head = F('M-22,3 C-26,-16 -10,-26 3,-25 C17,-24 26,-12 24,2 C22,18 8,24 -4,22 C-14,20 -20,14 -22,3Z', [-24, -26, 25, 23], { len: 6, wid: .9, col: (x, y) => mix(C, P.L, sm((y - 6) / 14)), dir: (x, y) => 2.5 });
      const feather = (n, W, H, f) => { const c = mk(W * RES, H * RES), x = c.getContext('2d'); x.scale(RES, RES); f(x); return c; };
      P.wing = { c: feather(0, 74, 66, x => { x.translate(62, 8); for (let i = 0; i < 9; i++) { const k = i / 8, L = lerp(56, 26, k), a = 2.5 - k * .55 + .0; x.save(); x.translate(-2 - k * 6, 2 + k * 13); x.rotate(a); const g = x.createLinearGradient(0, -5, 0, 6); g.addColorStop(0, rgb(mix(C2, [60, 44, 30], .42 - k * .2))); g.addColorStop(1, rgb(mix(C2, C, .2 + k * .4))); x.fillStyle = g; x.strokeStyle = rgb(mix(P.L, WHITE, .4), .8); x.lineWidth = .9; x.beginPath(); x.moveTo(0, -4); x.quadraticCurveTo(L * .7, -7, L, 0); x.quadraticCurveTo(L * .7, 6, 0, 5); x.closePath(); x.fill(); x.stroke(); x.strokeStyle = 'rgba(70,40,10,.35)'; x.lineWidth = .7; x.beginPath(); x.moveTo(2, 0); x.lineTo(L * .92, 0); x.stroke(); x.restore(); } for (let r = 0; r < 4; r++) for (let i = 0; i < 6 - r; i++) { x.fillStyle = rgb(mix(C, C2, .15 + .12 * r)); x.strokeStyle = rgb(P.L, .9); x.lineWidth = .8; x.save(); x.translate(-1 - r * 8 - i * 3, r * 2.5 + i * 6.2); x.rotate(2.45); ell(x, 5, 0, 8.5, 4.4); x.fill(); x.stroke(); x.restore(); } }), x: -62, y: -8, w: 74, h: 66 };
      P.tail = { c: feather(0, 64, 40, x => { x.translate(58, 8); for (let i = 0; i < 5; i++) { x.save(); x.rotate(2.72 + i * .055); x.fillStyle = rgb(mix(C2, [70, 48, 28], .5 - i * .1)); x.strokeStyle = rgb(P.L, .7); x.lineWidth = .8; x.beginPath(); x.moveTo(0, -4); x.lineTo(50 - i * 3, -5); x.lineTo(54 - i * 3, 1); x.lineTo(48 - i * 3, 5); x.lineTo(0, 4); x.closePath(); x.fill(); x.stroke(); x.restore(); } }), x: -58, y: -8, w: 64, h: 40 };
    } else {
      const C = [[132, 124, 70], [150, 112, 66], [98, 116, 82]][coat], C2 = [[74, 66, 34], [92, 60, 32], [50, 64, 44]][coat], S = [[142, 150, 84], [168, 146, 96], [120, 140, 96]][coat]; P.C = C; P.C2 = C2; P.S = S;
      const c = mk(176 * RES, 100 * RES), x = c.getContext('2d'); x.setTransform(RES, 0, 0, RES, 88 * RES, 96 * RES); const dome = new Path2D('M-80,-16 C-80,-62 -44,-90 0,-90 C44,-90 80,-62 80,-16 C60,-6 -60,-6 -80,-16Z'); x.fillStyle = rgb(C2); x.fill(dome); x.save(); x.clip(dome);
      const sc = [[[-22, -92], [22, -92], [29, -58], [0, -46], [-29, -58]], [[-24, -92], [-32, -57], [-60, -48], [-72, -70], [-50, -92]], [[24, -92], [32, -57], [60, -48], [72, -70], [50, -92]], [[-29, -54], [-1, -42], [-3, -20], [-32, -19], [-56, -45]], [[29, -54], [1, -42], [3, -20], [32, -19], [56, -45]], [[-60, -45], [-36, -19], [-62, -19], [-82, -30], [-76, -60]], [[60, -45], [36, -19], [62, -19], [82, -30], [76, -60]]];
      for (const q of sc) { const mx = q.reduce((a, b) => a + b[0], 0) / q.length, my = q.reduce((a, b) => a + b[1], 0) / q.length; for (let k = 0; k < 6; k++) { const f = 1 - k * .16, hi = mix(C, [255, 236, 176], clamp(-.12 * (mx / 40) - .1 * ((my + 45) / 30), 0, .4)); x.fillStyle = rgb(mix(mix(C2, hi, .18 + k * .18), [0, 0, 0], clamp((mx + 20) / 260 + (my + 60) / 320, 0, .3))); x.beginPath(); q.forEach((p, i) => { const X = mx + (p[0] - mx) * f * .95, Y = my + (p[1] - my) * f * .95; i ? x.lineTo(X, Y) : x.moveTo(X, Y); }); x.closePath(); x.lineJoin = 'round'; x.lineWidth = 3 * f; x.strokeStyle = x.fillStyle; x.stroke(); x.fill(); x.strokeStyle = 'rgba(40,28,10,.22)'; x.lineWidth = .8; x.stroke(); } }
      const g = x.createRadialGradient(-34, -74, 4, -20, -50, 100); g.addColorStop(0, 'rgba(255,250,214,.55)'); g.addColorStop(.3, 'rgba(255,246,200,.12)'); g.addColorStop(1, 'rgba(20,14,0,.42)'); x.fillStyle = g; x.fillRect(-90, -100, 180, 100); x.restore();
      for (let i = 0; i < 11; i++) { const X = -76 + i * 15.2; x.fillStyle = rgb(mix(C2, C, .5 + .25 * Math.cos(i))); x.strokeStyle = rgb(C2); x.lineWidth = 1; x.beginPath(); x.moveTo(X - 7, -19 + Math.abs(i - 5) * -.5); x.lineTo(X + 7, -19 + Math.abs(i - 5) * -.5); x.lineTo(X + 8, -9); x.lineTo(X - 8, -9); x.closePath(); x.fill(); x.stroke(); }
      P.shell = { c, x: -88, y: -96, w: 176, h: 100 };
      P.skin = (x, p, seed) => { x.save(); x.clip(p); const r = rng(seed); for (let i = 0; i < 70; i++) { const X = -60 + r() * 120, Y = -50 + r() * 100; x.fillStyle = r() < .5 ? 'rgba(40,48,16,.20)' : 'rgba(244,240,170,.22)'; ell(x, X, Y, 1.4 + r() * 2, 1 + r() * 1.3); x.fill(); } x.restore(); };
    }
    return SPR[key] = P;
  }
  // 目のようすや、耳・しっぽの向きを、気持ち（near/hide/still）とこわさ f から決める
  function poseOf(st, t, o) {
    o = o || {}; const f = o.happy ? 0 : clamp((o.f === undefined ? fear(st) : o.f) * .75 + .3, 0, 1), m = o.happy ? 'happy' : st.mood, bp = ((t * st.rr / 60) % 1), br = .5 - .5 * Math.cos(bp * TAU);
    const bl = (t * .37 + st.seed % 7) % 1.7 < .055 ? 1 : 0, p = { t, br, blink: bl, happy: !!o.happy, m, f, tilt: 0, look: 0, ear: 0, tail: 0, crouch: 0, shake: 0, lean: 0, sick: o.sick === undefined ? 1 : o.sick, lid: 0 };
    if (m === 'near') { p.tilt = .10 * Math.sin(t * .9) + .06; p.look = -.2 + .35 * Math.sin(t * .7); p.ear = .06 * Math.sin(t * 2.3); p.tail = .22 * Math.sin(t * 5) * (1 - f * .4); p.lean = -5; p.lid = .1; }
    if (m === 'hide') { p.look = 1.0; p.tilt = .16; p.ear = -.95 * f - .15; p.tail = -.9 * f; p.crouch = 13 * f; p.lid = .28; p.lean = 5 * f; p.shake = f > .7 ? .6 : 0; }
    if (m === 'still') { p.look = 0; p.ear = .1; p.tail = -.5 * f; p.crouch = -2; p.shake = .3 + f * .9; p.lid = -.12; p.blink = 0; }
    if (m === 'happy') { p.tilt = .09 * Math.sin(t * 5); p.tail = .5 * Math.sin(t * 13); p.ear = .10 * Math.sin(t * 9); }
    if (o.hurt) { p.crouch += 6 * o.hurt; p.shake += 2 * o.hurt; p.ear -= .5 * o.hurt; p.lid = .7 * o.hurt; }
    if (RM) { p.shake = 0; } return p;
  }
  const HP = { dog: [0, -166], cat: [0, -160], rabbit: [0, -104], bird: [20, -92], turtle: [96, -55] };   // 頭の位置
  const SCL = { dog: 1, cat: 1.02, rabbit: 1.22, bird: 1.42, turtle: 1.14 };
  function drawAnimal(x, st, p) {
    const P = build(st.sp, st.coat), sp = st.sp, S = SCL[sp], sk = p.sick, has = k => sk > 0 && st.c.sig[k]; x.save(); x.scale(S, S); x.translate(p.shake ? Math.sin(p.t * 46) * p.shake : 0, 0);
    if (sp === 'bird') { drawBird(x, st, P, p); x.restore(); return; } if (sp === 'turtle') { drawTurtle(x, st, P, p); x.restore(); return; }
    const big = sp === 'rabbit' ? 0 : 1, cr = p.crouch * (big ? 1 : .6), H = HP[sp], hx = H[0] + p.lean, hy = H[1] + cr + (big ? -p.br * 1.6 : -p.br * 1.2), sy = 1 - cr * .0045 + p.br * .012, sx = 1 + p.br * .028 + cr * .003;
    const hip = big ? (sp === 'cat' ? 36 : 40) : 40;
    // しっぽ
    if (sp === 'dog') at(x, 36, -34, .22 + p.tail * (p.tail < 0 ? -.9 : .75) + (p.tail < -.3 ? .5 : 0), 1, p.tail < -.2 ? .8 : 1, () => put(x, P.tail)); else if (sp === 'cat') at(x, 34, -16, .28 + Math.sin(p.t * 1.3) * .1 + (p.happy ? -.2 : 0) + (p.tail < 0 ? -p.tail * 1.0 : 0), p.f > .6 && p.m === 'still' ? 1.35 : 1, 1, () => put(x, P.tail)); else at(x, 46, -16, 0, 1 + .06 * Math.sin(p.t * 6) * (p.happy ? 2 : 1), undefined, () => put(x, P.tail));
    at(x, 0, 0, 0, sx, sy, () => put(x, P.torso));
    for (const s of [-1, 1]) { at(x, s * hip, 0, 0, s * (1 + p.br * .012), 1, () => put(x, P.haunch)); at(x, s * (hip + 5), 0, 0, s, 1, () => { put(x, P.paw); toes(x, 0, -3, big ? 1 : 1.1); }); }
    soft(x, 0, -24, 30, 26, 'rgba(60,30,10,.22)');
    const lx = big ? 15 : 11; const hold = has('foot') && !p.happy && st.sp !== 'rabbit';
    for (const s of [1, -1]) { const lift = hold && s < 0 ? 5 + 2 * Math.sin(p.t * 3) : 0; at(x, s * lx, -lift, 0, s, 1, () => { put(x, P.leg); toes(x, 0, -3, big ? .85 : .7); }); }
    if (has('foot') && sk > .02) { const v = has('foot')[0]; x.globalAlpha = sk; if (v === 'thorn') { x.strokeStyle = '#5b3a1c'; x.lineWidth = 2.4; x.lineCap = 'round'; x.beginPath(); x.moveTo(-lx - 6, -8); x.lineTo(-lx - 16, -19); x.stroke(); x.strokeStyle = '#a97c48'; x.lineWidth = 1; x.stroke(); } else if (v === 'claw') { x.strokeStyle = '#d9cdbb'; x.lineWidth = 2; for (let i = -1; i < 2; i++) { x.beginPath(); x.moveTo(-lx + i * 6, -3); x.quadraticCurveTo(-lx + i * 6 + 1, 6, -lx + i * 6 + 5, 5); x.stroke(); } } else soft(x, -46, -5, 11, 6, 'rgba(226,70,70,.65)'); x.globalAlpha = 1; }
    soft(x, hx, hy + (big ? 42 : 34), 30, 12, 'rgba(50,24,8,.30)');
    // 頭（首をかしげる）
    x.save(); x.translate(hx, hy); x.rotate(p.tilt * .9 + (p.m === 'hide' ? .05 : 0)); const fx = p.look * (sp === 'rabbit' ? 3 : 5);
    const E = sp === 'dog' ? [32, -36, .16] : sp === 'cat' ? [28, -30, .2] : [13, -33, .10];
    for (const s of [-1, 1]) { const back = -p.ear, a = s * (E[2] + Math.max(0, back) * (sp === 'rabbit' ? .9 : 1.05) + (p.ear > 0 ? p.ear : 0) + (sp === 'rabbit' ? .06 * Math.sin(p.t * 1.7 + s) : 0) + ((p.t * .8 + s) % 3.1 < .12 && !p.happy ? .14 : 0)); const sq = 1 - Math.max(0, back) * (sp === 'rabbit' ? .1 : .28);
      at(x, s * E[0], E[1], a, s, sq, () => { put(x, P.ear); const ip = new Path2D(P.earIn), g = x.createLinearGradient(0, sp === 'rabbit' ? -68 : -30, 0, 8); g.addColorStop(0, 'rgba(244,186,172,.75)'); g.addColorStop(1, 'rgba(186,108,98,.92)'); x.fillStyle = g; x.fill(ip); const e = has('ear') && s < 0 || has('temp') && sp === 'rabbit'; if (e) { x.save(); x.clip(ip); x.globalAlpha = sk; const v = has('ear') ? has('ear')[0] : 'red'; soft(x, 0, sp === 'rabbit' ? -22 : -6, sp === 'rabbit' ? 26 : 17, sp === 'rabbit' ? 40 : 20, 'rgba(222,38,44,.85)'); if (v === 'mite' || v === 'crust') { const r = rng(4); for (let i = 0; i < 26; i++) { x.fillStyle = v === 'mite' ? '#33211a' : '#a9743c'; ell(x, -7 + r() * 14, 5 - r() * (sp === 'rabbit' ? 34 : 20), 1 + r() * 1.6, 1 + r()); x.fill(); } } x.restore(); }
        x.strokeStyle = rgb(P.L, .75); x.lineWidth = .9; for (let i = 0; i < 7; i++) { x.beginPath(); x.moveTo(-9 + i * 1.2, 8); x.quadraticCurveTo(-5 + i, -4, -3 + i * 1.6, -10 - (i % 3) * 3); x.stroke(); } }); }
    put(x, P.head);
    const eo = { close: p.blink ? 1 : clamp(p.lid, -.15, .9), look: p.look, happy: p.happy };
    if (sp === 'dog') { for (const s of [-1, 1]) eye(x, s * 19 + fx * .5, -6, 7.6, p.m === 'still' ? 8.2 : 7.2, Object.assign({ i1: '#8a5128', i2: '#3a1d0e', rot: s * .10 }, eo)); at(x, fx, 14, 0, 1, 1, () => { put(x, P.muz); mouth(x, 4, p, 'dog', has('mouth') && sk); nose(x, 0, -8, 8.6, 6, '#1c1614'); }); }
    if (sp === 'cat') { for (const s of [-1, 1]) eye(x, s * 20 + fx * .4, -5, 9.6, 9, Object.assign({ i1: st.coat === 1 ? '#ffd27a' : '#d9ec8a', i2: st.coat === 1 ? '#b9741c' : '#5f9440', pw: p.f > .55 ? .68 : .24, ph: .74, rot: s * -.12 }, eo)); at(x, fx, 14, 0, 1, 1, () => { put(x, P.muz); mouth(x, 1, p, 'cat', has('mouth') && sk); nose(x, 0, -8, 5, 3.6, '#d67d7a'); x.strokeStyle = 'rgba(255,255,255,.9)'; x.lineWidth = 1; for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { x.beginPath(); x.moveTo(s * 13, -1 + i * 3); x.quadraticCurveTo(s * 34, -8 + i * 6 + Math.sin(p.t * 2) * 1, s * 52, -6 + i * 9 + (p.f > .6 ? 5 : 0)); x.stroke(); } }); }
    if (sp === 'rabbit') { for (const s of [-1, 1]) eye(x, s * 22 + fx * .4, -7, 7, 8, Object.assign({ i1: '#6e3a24', i2: '#2c140c', rot: s * .2 }, eo)); at(x, fx, 12, 0, 1, 1, () => { put(x, P.muz); const tw = Math.sin(p.t * 17) * .8; mouth(x, 1, p, 'rabbit', has('mouth') && sk); x.fillStyle = '#d98c8a'; x.beginPath(); x.moveTo(-5, -8 + tw); x.quadraticCurveTo(0, -11 + tw, 5, -8 + tw); x.quadraticCurveTo(2, -3, 0, -2); x.quadraticCurveTo(-2, -3, -5, -8 + tw); x.fill(); x.strokeStyle = 'rgba(255,255,255,.8)'; x.lineWidth = .8; for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { x.beginPath(); x.moveTo(s * 9, -1 + i * 2); x.quadraticCurveTo(s * 24, -4 + i * 4 + tw, s * 36, -4 + i * 7 + tw); x.stroke(); } }); }
    if (has('eye') && sk > .02) { x.globalAlpha = sk; for (const s of [-1, 1]) { x.fillStyle = '#d8c25a'; ell(x, s * 14, 3, 3, 4.5, s * .3); x.fill(); x.fillStyle = 'rgba(255,255,255,.6)'; ell(x, s * 14 - 1, 1.5, 1, 1.3); x.fill(); } soft(x, -20, -5, 13, 11, 'rgba(230,80,80,.30)'); soft(x, 20, -5, 13, 11, 'rgba(230,80,80,.30)'); x.globalAlpha = 1; }
    x.restore();
    if (sp === 'dog') { x.strokeStyle = '#2f7d86'; x.lineWidth = 6.5; x.lineCap = 'round'; x.beginPath(); x.moveTo(hx * .5 - 25, -127 + cr); x.quadraticCurveTo(0, -112 + cr, hx * .5 + 25, -127 + cr); x.stroke(); x.strokeStyle = 'rgba(255,255,255,.35)'; x.lineWidth = 1.6; x.stroke(); x.fillStyle = '#e8b93c'; ell(x, 0, -112 + cr, 5.5, 6); x.fill(); x.fillStyle = 'rgba(255,255,255,.7)'; ell(x, -2, -114 + cr, 1.6, 1.8); x.fill(); }
    x.restore();
  }
  const toes = (x, X, Y, k) => { x.strokeStyle = 'rgba(70,40,24,.5)'; x.lineWidth = 1.2; x.lineCap = 'round'; for (const s of [-1, 1]) { x.beginPath(); x.moveTo(X + s * 4 * k, Y + 4); x.quadraticCurveTo(X + s * 5 * k, Y - 1, X + s * 4 * k, Y - 4); x.stroke(); } };
  function nose(x, X, Y, a, b, c) { x.fillStyle = c; x.beginPath(); x.moveTo(X - a, Y - b * .3); x.quadraticCurveTo(X - a * .6, Y - b, X, Y - b * .9); x.quadraticCurveTo(X + a * .6, Y - b, X + a, Y - b * .3); x.quadraticCurveTo(X + a * .7, Y + b * .7, X, Y + b); x.quadraticCurveTo(X - a * .7, Y + b * .7, X - a, Y - b * .3); x.fill(); x.fillStyle = 'rgba(255,255,255,.55)'; ell(x, X - a * .3, Y - b * .45, a * .32, b * .2, -.2); x.fill(); x.fillStyle = 'rgba(0,0,0,.45)'; for (const s of [-1, 1]) { ell(x, X + s * a * .45, Y + b * .15, a * .17, b * .16); x.fill(); } }
  function mouth(x, Y, p, sp, bad) { const w = sp === 'dog' ? 11 : 7; if (p.happy && sp !== 'rabbit') { x.fillStyle = '#7e2a2a'; x.beginPath(); x.moveTo(-w, Y); x.quadraticCurveTo(0, Y + 4, w, Y); x.quadraticCurveTo(w * .6, Y + 15, 0, Y + 15); x.quadraticCurveTo(-w * .6, Y + 15, -w, Y); x.fill(); x.fillStyle = '#ec8f92'; ell(x, 0, Y + 10 + Math.sin(p.t * 12), w * .5, 6); x.fill(); } x.strokeStyle = '#3a2219'; x.lineWidth = 1.6; x.lineCap = 'round'; x.beginPath(); x.moveTo(0, Y - 5); x.lineTo(0, Y); x.moveTo(-w, Y - 1); x.quadraticCurveTo(-w * .5, Y + 5, 0, Y); x.quadraticCurveTo(w * .5, Y + 5, w, Y - 1); x.stroke(); if (bad && sp === 'rabbit') { x.globalAlpha = bad; x.fillStyle = '#f4ecd2'; x.strokeStyle = '#a8935e'; x.lineWidth = .8; for (const s of [-1, 1]) { x.beginPath(); x.moveTo(s * .4, Y + 1); x.lineTo(s * 4, Y + 1); x.quadraticCurveTo(s * 5, Y + 9, s * 2.4, Y + 12); x.quadraticCurveTo(s * .4, Y + 9, s * .4, Y + 1); x.fill(); x.stroke(); } x.globalAlpha = 1; } }
  function drawBird(x, st, P, p) {
    const sk = p.sick, has = k => sk > 0 && st.c.sig[k], puff = (st.c.puff && sk > 0 ? .13 * sk : 0) + (p.m === 'hide' ? .05 : p.m === 'still' ? -.05 : 0), cr = p.crouch * .5, hop = p.happy ? 0 : p.m === 'near' ? Math.max(0, Math.sin(p.t * 3)) * 2 : 0;
    // とまり木
    x.lineCap = 'round'; x.strokeStyle = '#6d4526'; x.lineWidth = 9; x.beginPath(); x.moveTo(-46, -26); x.lineTo(46, -27); x.stroke(); x.strokeStyle = '#b07a48'; x.lineWidth = 3; x.beginPath(); x.moveTo(-45, -28.5); x.lineTo(45, -29.5); x.stroke(); x.strokeStyle = '#7a5030'; x.lineWidth = 7; x.beginPath(); x.moveTo(0, -24); x.lineTo(0, 0); x.stroke(); x.fillStyle = '#7a5030'; ell(x, 0, 1, 26, 5); x.fill(); x.fillStyle = '#a5754a'; ell(x, 0, -1, 24, 3.8); x.fill();
    x.save(); x.translate(p.lean, -30 - hop + cr); const sc = 1 + puff; const bob = has('belly') ? Math.sin(p.br * Math.PI) * .22 * sk : p.br * .03;
    at(x, -40, -16, .02 + bob + (p.tail > 0 ? p.tail * .2 : 0), 1, undefined, () => put(x, P.tail));
    const long = has('foot') && has('foot')[0] === 'claw' ? sk : 0; x.strokeStyle = '#c98c74'; x.lineWidth = 3; for (const X of [-7, 7]) { x.beginPath(); x.moveTo(X, -10); x.lineTo(X + 2, 0); x.stroke(); x.lineWidth = 2.4; for (let i = -1; i < 2; i++) { x.beginPath(); x.moveTo(X + 2, 0); x.quadraticCurveTo(X + 3 + i * 4, -2, X + 4 + i * 5, 4 + long * 1); x.stroke(); if (long) { x.strokeStyle = '#efe2cc'; x.lineWidth = 1.6; x.beginPath(); x.moveTo(X + 4 + i * 5, 5); x.quadraticCurveTo(X + 3 + i * 6, 14, X + 9 + i * 6, 16); x.stroke(); x.strokeStyle = '#c98c74'; x.lineWidth = 2.4; } } x.lineWidth = 3; }
    at(x, -6, -8, 0, sc * (1 + p.br * .035), sc * (1 + p.br * .02), () => { x.translate(6, 8); put(x, P.torso); });
    at(x, 14, -72 + cr * .4, p.happy ? -.5 + .5 * Math.sin(p.t * 22) : .04 * Math.sin(p.t), sc, undefined, () => put(x, P.wing));
    at(x, 20, -92 + cr * 1.2, p.tilt * 1.6 + (p.m === 'hide' ? .35 : 0), 1 + puff * .6, undefined, () => {
      const lb = has('mouth') ? sk : 0; const op = p.happy ? .5 + .5 * Math.sin(p.t * 16) : has('lung') ? .5 * sk * p.br : 0; x.fillStyle = '#e59a63'; x.beginPath(); x.moveTo(19, -3); x.quadraticCurveTo(32, -3 - op * 3, 37 + lb * 2, 3 + lb * 9); x.quadraticCurveTo(28, 4, 20, 4); x.fill(); x.fillStyle = '#c77747'; x.beginPath(); x.moveTo(19, 4); x.quadraticCurveTo(28, 5, 33, 5 + op * 8); x.quadraticCurveTo(25, 11 + op * 5, 18, 9); x.fill();
      put(x, P.head); eye(x, 9, -4, 4.8, 4.8, { i1: '#5a3320', i2: '#23110a', happy: p.happy, close: p.blink ? 1 : st.c.puff && sk > .3 ? .55 : Math.max(0, p.lid), look: -p.look * .5, line: '#4b2f1c' }); });
    x.restore();
  }
  function drawTurtle(x, st, P, p) {
    const sk = p.sick, has = k => sk > 0 && st.c.sig[k], hid = p.happy ? -.25 : p.m === 'hide' ? .35 + p.f * .55 : p.m === 'still' ? .3 : -.05 + .1 * Math.sin(p.t * .8), cold = has('temp') ? .15 : 0, y = -8 - p.br * 1.2, S = P.S, S2 = mix(S, [40, 44, 20], .5);
    const leg = (X, Y, a, w, h, sd) => at(x, X, Y, a, 1, 1, () => { const q = new Path2D(`M${-w},-6 C${-w - 5},${h * .5} ${-w - 3},${h} ${-w},${h} L${w + 2},${h} C${w + 5},${h * .6} ${w},${0} ${w * .7},-8Z`), g = x.createLinearGradient(-w, 0, w, h); g.addColorStop(0, rgb(mix(S, WHITE, .2))); g.addColorStop(1, rgb(S2)); x.fillStyle = g; x.fill(q); P.skin(x, q, sd); x.fillStyle = '#e8dfb8'; for (let i = 0; i < 4; i++) { x.beginPath(); x.moveTo(-w + 2 + i * (w * .55), h - 3); x.lineTo(-w + 5 + i * (w * .55), h + 4); x.lineTo(-w + 7 + i * (w * .55), h - 2); x.fill(); } });
    const wk = p.happy ? Math.sin(p.t * 9) * .3 : 0; leg(-34, -28, .1 - wk, 11, 23, 3); leg(40, -28, -.1 + wk, 11, 23, 5);
    at(x, -76, -20, .3 + .1 * Math.sin(p.t * 3), 1, 1, () => { x.fillStyle = rgb(S2); x.beginPath(); x.moveTo(8, -6); x.quadraticCurveTo(-10, -2, -18, 6); x.quadraticCurveTo(-4, 6, 8, 5); x.fill(); });
    // 首と頭（こわいと、こうらに入る）
    const hx = 100 - hid * 44, hy = -54 + hid * 14 + cold * 60 - (p.happy ? 8 : 0); x.save(); const g = x.createLinearGradient(0, -60, 0, -16); g.addColorStop(0, rgb(mix(S, WHITE, .25))); g.addColorStop(1, rgb(S2)); x.fillStyle = g; const nk = new Path2D(`M52,-42 C70,-46 ${hx - 26},${hy - 14} ${hx - 6},${hy - 13} L${hx - 4},${hy + 12} C${hx - 24},${hy + 16} 74,-14 52,-16Z`); x.fill(nk); x.save(); x.translate(76, -34); P.skin(x, new Path2D('M-40,-30 h70 v50 h-70Z'), 9); x.restore(); x.strokeStyle = 'rgba(240,232,150,.55)'; x.lineWidth = 2; for (let i = 0; i < 3; i++) { x.beginPath(); x.moveTo(60, -34 + i * 7); x.quadraticCurveTo(hx - 24, hy - 4 + i * 7, hx - 8, hy - 5 + i * 6); x.stroke(); }
    at(x, hx, hy, p.tilt * .8, 1.24, 1.24, () => { const q = new Path2D('M-15,-9 C-10,-19 10,-20 20,-11 C27,-5 27,2 23,7 C14,15 -6,16 -14,10 C-18,4 -18,-4 -15,-9Z'), g2 = x.createRadialGradient(-2, -12, 2, 4, 0, 30); g2.addColorStop(0, rgb(mix(S, WHITE, .4))); g2.addColorStop(1, rgb(S2)); x.fillStyle = g2; x.fill(q); P.skin(x, q, 12); x.strokeStyle = '#e8c23e'; x.lineWidth = 3; x.beginPath(); x.moveTo(-12, 0); x.quadraticCurveTo(-2, -2, 2, 5); x.stroke(); const op = has('lung') && !p.happy ? 4 * p.br : p.happy ? 3 : 0, lb = has('mouth') ? sk : 0; x.strokeStyle = '#4b4a24'; x.lineWidth = 1.6; x.beginPath(); x.moveTo(24, 4); x.quadraticCurveTo(14, 8, 5, p.happy ? 3 : 6); x.stroke(); if (op > .5) { x.fillStyle = '#c98080'; x.beginPath(); x.moveTo(23, 5); x.quadraticCurveTo(14, 8, 8, 7); x.quadraticCurveTo(14, 9 + op * 1.4, 22, 6 + op); x.fill(); } if (lb) { x.fillStyle = '#d8c690'; x.strokeStyle = '#8c7640'; x.lineWidth = 1; x.beginPath(); x.moveTo(20, -1); x.quadraticCurveTo(29, 2, 25, 14 * lb); x.quadraticCurveTo(21, 9, 18, 6); x.closePath(); x.fill(); x.stroke(); } if (has('eye')) { x.fillStyle = 'rgba(210,240,250,.9)'; ell(x, 25, -3 + (p.t * 3 % 5), 2, 3); x.fill(); }
      eye(x, 9, -7, 4.4, 4.4, { i1: '#d8b040', i2: '#6a4c10', pw: .5, ph: .5, close: p.blink ? 1 : Math.max(0, p.lid + (cold ? .4 : 0)), happy: p.happy, look: -.3 * p.look, line: '#3c3c18' }); }); x.restore();
    leg(-56, -27, .3 + wk, 13, 25, 21); leg(56, -27, -.25 - wk, 13, 25, 23);
    at(x, 0, y, 0, 1, 1 + p.br * .008, () => { put(x, P.shell); if (has('belly')) { x.globalAlpha = sk; if (has('belly')[0] === 'fungus') { const r = rng(8); for (let i = 0; i < 13; i++) { const X = -30 + r() * 66, Y = -76 + r() * 42; soft(x, X, Y, 6 + r() * 7, 4 + r() * 5, 'rgba(240,242,226,.85)', .7); } } else { soft(x, 8, -66, 28, 14, 'rgba(60,40,20,.55)'); x.strokeStyle = 'rgba(255,240,190,.5)'; x.lineWidth = 2; x.beginPath(); x.arc(8, -78, 20, .5, 2.6); x.stroke(); } x.globalAlpha = 1; } });
  }
  // 動物の体の場所（しらべる点・聴診の場所）。頭の動きに合わせてずらす
  const SPOT = { dog: { ear: [-36, -204], eye: [21, -172], mouth: [0, -146], foot: [-17, -8], belly: [32, -40], heart: [16, -92], lung: [-20, -100], gut: [2, -36] }, cat: { ear: [-32, -196], eye: [21, -166], mouth: [0, -142], foot: [-17, -8], belly: [30, -38], heart: [15, -90], lung: [-17, -96], gut: [2, -36] }, rabbit: { ear: [-18, -170], eye: [23, -112], mouth: [0, -86], foot: [-44, -6], belly: [36, -30], heart: [15, -56], lung: [-18, -58], gut: [2, -22] }, bird: { mouth: [54, -122], foot: [4, -28], belly: [-42, -50], heart: [16, -72], lung: [-14, -84] }, turtle: { eye: [111, -64], mouth: [124, -46], foot: [-56, -10], belly: [2, -76], heart: [52, -42], lung: [18, -60] } };
  function spotAt(st, id, p) { const b = SPOT[st.sp][id]; if (!b) return null; const S = SCL[st.sp]; let X = b[0], Y = b[1]; const hd = id === 'ear' || id === 'eye' || id === 'mouth'; if (p) { if (hd) { X += p.lean; Y += p.crouch * (st.sp === 'rabbit' || st.sp === 'bird' ? .6 : 1); } if (st.sp === 'turtle' && hd) { const hid = p.m === 'hide' ? .35 + p.f * .55 : p.m === 'still' ? .3 : 0; X -= hid * 44 + p.lean; Y += hid * 12 - p.crouch; } } return [X * S, Y * S]; }
  // =====================================================================
  // 4) 部屋・飼い主・拡大レンズ・レントゲン
  // =====================================================================
  const cv0 = $('jsMain'), cx0 = cv0.getContext('2d'); let W = 343, HH = 343, DP = 1, VS = 1, BG = {};
  const OW = [{ hair: '#4a3226', top: '#d98a3d', skin: '#f3cba6', st: 0 }, { hair: '#23222a', top: '#3f7f6c', skin: '#e9b98f', st: 1 }, { hair: '#7a4a2c', top: '#b2566b', skin: '#f6d3b4', st: 2 }, { hair: '#b9b4ac', top: '#5d6f9c', skin: '#efc6a2', st: 3 }];
  function lin(x, a, b, c, d, s) { const g = x.createLinearGradient(a, b, c, d); s.forEach((q, i) => g.addColorStop(s.length > 1 ? i / (s.length - 1) : 0, q)); return g; }
  function wood(x, X, Y, w, h, c1, c2, seed) { x.fillStyle = lin(x, X, Y, X, Y + h, [c1, c2]); x.fillRect(X, Y, w, h); const r = rng(seed); x.save(); x.beginPath(); x.rect(X, Y, w, h); x.clip(); for (let i = 0; i < h / 3; i++) { x.strokeStyle = r() < .5 ? 'rgba(70,38,12,.13)' : 'rgba(255,226,180,.13)'; x.lineWidth = .6 + r(); const y = Y + r() * h; x.beginPath(); x.moveTo(X, y); x.bezierCurveTo(X + w * .3, y + r() * 5 - 2, X + w * .6, y + r() * 5 - 3, X + w, y); x.stroke(); } x.restore(); }
  function tree(x, X, Y, s, c) { const r = rng(X | 0); x.fillStyle = '#7b5737'; x.fillRect(X - 3 * s, Y - 30 * s, 6 * s, 30 * s); for (let i = 0; i < 26; i++) { const a = r() * TAU, d = Math.sqrt(r()) * 26 * s, k = r(); x.fillStyle = `rgba(${lerp(60, 150, k) | 0},${lerp(112, 184, k) | 0},${lerp(56, 92, k) | 0},.85)`; ell(x, X + Math.cos(a) * d, Y - 48 * s + Math.sin(a) * d * .8, 9 * s, 7 * s); x.fill(); } }
  function room(kind) {
    const c = mk(W * DP, HH * DP), x = c.getContext('2d'); x.scale(DP, DP); const u = Math.min(W, HH * 1.5) / 343, fl = HH * (kind === 'lobby' ? .74 : .80);
    x.fillStyle = kind === 'lobby' ? lin(x, 0, 0, W, fl, ['#fbe9cf', '#f2d6b2']) : lin(x, 0, 0, W, fl, ['#e3f0ea', '#bcd6cd']); x.fillRect(0, 0, W, HH);
    // まど
    const wx = W * .05, wy = HH * .16, ww = W * .36, wh = HH * .34; x.fillStyle = 'rgba(60,50,40,.18)'; x.fillRect(wx + 3 * u, wy + 5 * u, ww + 4 * u, wh + 4 * u); x.fillStyle = '#fffdf6'; x.fillRect(wx - 5 * u, wy - 5 * u, ww + 10 * u, wh + 10 * u); x.fillStyle = lin(x, 0, wy, 0, wy + wh, ['#8fcbe8', '#dff2f5']); x.fillRect(wx, wy, ww, wh); x.save(); x.beginPath(); x.rect(wx, wy, ww, wh); x.clip(); x.fillStyle = '#a9cf8c'; ell(x, wx + ww * .4, wy + wh * 1.15, ww * .8, wh * .4); x.fill(); tree(x, wx + ww * .74, wy + wh * .96, u * .95); tree(x, wx + ww * .2, wy + wh * .92, u * .6); x.fillStyle = 'rgba(255,255,255,.8)'; for (const [a, b, r] of [[.3, .22, 13], [.42, .18, 16], [.54, .24, 11]]) { ell(x, wx + ww * a, wy + wh * b, r * u, r * .6 * u); x.fill(); } x.restore(); x.fillStyle = '#fffdf6'; x.fillRect(wx + ww / 2 - 2.5 * u, wy, 5 * u, wh); x.fillRect(wx, wy + wh * .5, ww, 4 * u); x.fillStyle = '#e8dcc6'; x.fillRect(wx - 9 * u, wy + wh + 4 * u, ww + 18 * u, 8 * u); x.fillStyle = 'rgba(80,60,40,.18)'; x.fillRect(wx - 9 * u, wy + wh + 12 * u, ww + 18 * u, 3 * u);
    if (kind === 'lobby') {
      // 受付のポスターと時計
      const px = W * .60, py = HH * .15; x.fillStyle = 'rgba(70,40,20,.2)'; x.fillRect(px + 3, py + 4, 92 * u, 78 * u); x.fillStyle = '#fffaf0'; x.fillRect(px, py, 92 * u, 78 * u); x.fillStyle = '#c86a4c'; x.fillRect(px, py, 92 * u, 19 * u); x.fillStyle = '#fff'; x.font = `800 ${11.5 * u}px ${FONT}`; x.textAlign = 'center'; x.fillText('どうぶつ病院', px + 46 * u, py + 13.5 * u); paw(x, px + 46 * u, py + 50 * u, 15 * u, '#e6a27c');
      wood(x, 0, fl, W, HH - fl, '#d8a874', '#a87546', 5); x.fillStyle = lin(x, 0, fl, 0, fl + 26 * u, ['rgba(70,36,10,.35)', 'rgba(70,36,10,0)']); x.fillRect(0, fl, W, 26 * u);
      // ベンチ
      const by = HH * .665; x.fillStyle = 'rgba(70,36,10,.28)'; ell(x, W * .5, HH * .80, W * .47, 10 * u); x.fill(); x.fillStyle = '#6f4526'; for (const X of [.09, .5, .91]) x.fillRect(W * X - 5 * u, by, 10 * u, HH * .125); wood(x, W * .03, by - HH * .22, W * .94, 15 * u, '#c78c54', '#a96f3c', 7); wood(x, W * .03, by - HH * .15, W * .94, 15 * u, '#c78c54', '#a06834', 9); x.fillStyle = lin(x, 0, by - 6 * u, 0, by + 16 * u, ['#5f9f93', '#33695f']); x.beginPath(); x.moveTo(W * .015, by + 13 * u); x.quadraticCurveTo(W * .01, by - 7 * u, W * .04, by - 7 * u); x.lineTo(W * .96, by - 7 * u); x.quadraticCurveTo(W * .99, by - 7 * u, W * .985, by + 13 * u); x.closePath(); x.fill(); x.strokeStyle = 'rgba(255,255,255,.28)'; x.lineWidth = 1.4; x.beginPath(); x.moveTo(W * .03, by - 4 * u); x.lineTo(W * .97, by - 4 * u); x.stroke();
    } else {
      // たな・びん・ポスター
      const sx = W * .70, sy = HH * .30; for (let k = 0; k < 2; k++) { const Y = sy + k * 62 * u; x.fillStyle = 'rgba(40,60,54,.2)'; x.fillRect(sx + 2, Y + 7 * u, W * .29, 5 * u); wood(x, sx, Y, W * .29, 8 * u, '#cf9c66', '#a87443', 11 + k); const r = rng(20 + k); let X = sx + 6 * u; while (X < W * .97) { const w = (9 + r() * 9) * u, h = (19 + r() * 17) * u, q = ['#d8745a', '#e8c06a', '#6ca79a', '#7a90b8', '#f3efe4'][r() * 5 | 0]; if (r() < .5) { x.fillStyle = q; x.fillRect(X, Y - h, w * .8, h); x.fillStyle = 'rgba(255,255,255,.35)'; x.fillRect(X + 1.4 * u, Y - h, 1.8 * u, h); X += w * .85; } else { x.fillStyle = 'rgba(255,255,255,.55)'; x.beginPath(); x.ellipse(X + w * .5, Y - h * .02, w * .52, 3 * u, 0, 0, Math.PI); x.fill(); x.fillRect(X, Y - h * .72, w, h * .72); x.fillStyle = q; x.globalAlpha = .75; x.fillRect(X + 1, Y - h * .45, w - 2, h * .45); x.globalAlpha = 1; x.fillStyle = '#8d6a48'; x.fillRect(X + 1, Y - h * .85, w - 2, h * .15); X += w + 4 * u; } } }
      x.fillStyle = lin(x, 0, fl - 30 * u, 0, HH, ['#8fb3a8', '#6d958a']); x.fillRect(0, fl - 26 * u, W, HH); x.fillStyle = 'rgba(255,255,255,.35)'; x.fillRect(0, fl - 26 * u, W, 2 * u);
    }
    // 光のすじ・部屋の空気
    x.save(); x.globalCompositeOperation = 'screen'; x.fillStyle = lin(x, wx, wy, wx + W * .55, HH, ['rgba(255,244,204,.42)', 'rgba(255,240,200,0)']); x.beginPath(); x.moveTo(wx + ww * .1, wy); x.lineTo(wx + ww, wy); x.lineTo(W * .92, HH); x.lineTo(W * .34, HH); x.fill(); x.restore();
    const v = x.createRadialGradient(W * .42, HH * .4, HH * .3, W * .5, HH * .5, Math.max(W, HH) * .85); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(50,30,20,.26)'); x.fillStyle = v; x.fillRect(0, 0, W, HH); return c;
  }
  function garden() {
    const c = mk(W * DP, HH * DP), x = c.getContext('2d'); x.scale(DP, DP); const u = Math.min(W, HH * 1.5) / 343, h = HH * .60; x.fillStyle = lin(x, 0, 0, 0, h, ['#6fb9e0', '#c6e6ec', '#fdeccb']); x.fillRect(0, 0, W, HH); soft(x, W * .84, HH * .15, 90 * u, 90 * u, 'rgba(255,248,206,.95)', .25); x.fillStyle = 'rgba(255,255,255,.85)'; for (const [a, b, r] of [[.16, .14, 18], [.23, .11, 23], [.31, .15, 16], [.58, .2, 12], [.63, .18, 15]]) { ell(x, W * a, HH * b, r * u, r * .55 * u); x.fill(); }
    x.fillStyle = '#9cc98a'; ell(x, W * .78, h + 28 * u, W * .55, 62 * u); x.fill(); x.fillStyle = '#86bb78'; ell(x, W * .15, h + 28 * u, W * .5, 48 * u); x.fill(); tree(x, W * .90, h + 8 * u, 1.35 * u); tree(x, W * .74, h, .9 * u);
    const bx = W * .06, bw = 118 * u, by = h - 74 * u; x.fillStyle = 'rgba(40,60,30,.25)'; ell(x, bx + bw * .6, h + 14 * u, bw * .72, 9 * u); x.fill(); x.fillStyle = lin(x, bx, 0, bx + bw, 0, ['#fff6e4', '#e9d3b0']); x.fillRect(bx, by, bw, 86 * u); x.fillStyle = lin(x, 0, by - 30 * u, 0, by + 6 * u, ['#d5694a', '#a84a32']); x.beginPath(); x.moveTo(bx - 9 * u, by + 5 * u); x.lineTo(bx + 14 * u, by - 28 * u); x.lineTo(bx + bw - 14 * u, by - 28 * u); x.lineTo(bx + bw + 9 * u, by + 5 * u); x.fill(); x.strokeStyle = 'rgba(90,30,16,.28)'; x.lineWidth = 1; for (let i = 1; i < 4; i++) { x.beginPath(); x.moveTo(bx + 14 * u - i * 6 * u, by - 28 * u + i * 8 * u); x.lineTo(bx + bw - 14 * u + i * 6 * u, by - 28 * u + i * 8 * u); x.stroke(); } x.fillStyle = '#7d5232'; x.fillRect(bx + bw * .56, by + 32 * u, 28 * u, 54 * u); x.fillStyle = 'rgba(190,228,236,.95)'; x.fillRect(bx + bw * .56 + 4 * u, by + 37 * u, 20 * u, 22 * u); x.fillRect(bx + 12 * u, by + 30 * u, 36 * u, 26 * u); x.strokeStyle = '#fff'; x.lineWidth = 3 * u; x.strokeRect(bx + 12 * u, by + 30 * u, 36 * u, 26 * u); paw(x, bx + bw * .5, by + 17 * u, 8 * u, '#c8553c');
    x.fillStyle = lin(x, 0, h, 0, HH, ['#93c878', '#5b9a4e']); x.beginPath(); x.moveTo(0, h + 12 * u); x.quadraticCurveTo(W * .5, h - 4 * u, W, h + 12 * u); x.lineTo(W, HH); x.lineTo(0, HH); x.fill(); x.fillStyle = lin(x, 0, h, 0, HH, ['#ecd9b4', '#d9b988']); x.beginPath(); x.moveTo(bx + bw * .56, h + 10 * u); x.lineTo(bx + bw * .56 + 28 * u, h + 10 * u); x.quadraticCurveTo(W * .7, HH * .76, W * 1.0, HH * .84); x.lineTo(W, HH); x.lineTo(W * .16, HH); x.quadraticCurveTo(W * .3, HH * .8, bx + bw * .56, h + 10 * u); x.fill();
    const r = rng(9); for (let i = 0; i < 150; i++) { const X = r() * W, Y = h + 18 * u + r() * r() * (HH - h - 18 * u), s = (Y - h) / (HH - h) * 1.3 + .4; if (X > W * .2 && Y > HH * .72) continue; x.strokeStyle = r() < .5 ? '#4c8a42' : '#b4dc8e'; x.lineWidth = s; x.beginPath(); x.moveTo(X, Y); x.quadraticCurveTo(X + 1, Y - 5 * s, X + 3 * s, Y - 8 * s); x.stroke(); if (i % 7 === 0) { const q = ['#fff', '#f6d14e', '#ee8fa6'][i % 3]; x.fillStyle = q; for (let k = 0; k < 5; k++) { ell(x, X + Math.cos(k * TAU / 5) * 2.6 * s, Y - 9 * s + Math.sin(k * TAU / 5) * 2.6 * s, 1.8 * s, 1.8 * s); x.fill(); } x.fillStyle = '#e6a92c'; ell(x, X, Y - 9 * s, 1.5 * s, 1.5 * s); x.fill(); } } return c;
  }
  function paw(x, X, Y, r, c) { x.fillStyle = c; x.beginPath(); x.moveTo(X - r * .75, Y + r * .5); x.quadraticCurveTo(X - r * .5, Y - r * .35, X, Y - r * .3); x.quadraticCurveTo(X + r * .5, Y - r * .35, X + r * .75, Y + r * .5); x.quadraticCurveTo(X + r * .3, Y + r * .95, X, Y + r * .65); x.quadraticCurveTo(X - r * .3, Y + r * .95, X - r * .75, Y + r * .5); x.fill(); for (const [a, b, q] of [[-.85, -.35, -.3], [-.32, -.85, -.1], [.32, -.85, .1], [.85, -.35, .3]]) { ell(x, X + a * r, Y + b * r, r * .22, r * .32, q); x.fill(); } }
  function table(x, X, Y, w) { x.fillStyle = 'rgba(20,40,36,.28)'; x.fillRect(0, Y + 34 * VS, W, HH); x.fillStyle = lin(x, X - w, 0, X + w, 0, ['#7d959a', '#dfe9ea', '#a3b7ba', '#6f878c']); x.beginPath(); x.moveTo(X - w, Y + 13 * VS); x.lineTo(X + w, Y + 13 * VS); x.lineTo(X + w, Y + 27 * VS); x.quadraticCurveTo(X, Y + 31 * VS, X - w, Y + 27 * VS); x.fill(); x.fillStyle = lin(x, X - w, Y - 20 * VS, X + w, Y + 14 * VS, ['#f4f9f9', '#c6d6d8', '#eaf2f2', '#b4c8ca']); x.beginPath(); x.moveTo(X - w * .90, Y - 17 * VS); x.lineTo(X + w * .90, Y - 17 * VS); x.lineTo(X + w, Y + 13 * VS); x.lineTo(X - w, Y + 13 * VS); x.closePath(); x.fill(); x.fillStyle = lin(x, 0, Y + 28 * VS, 0, HH, ['#5c7d78', '#3d5b57']); x.fillRect(X - w * .8, Y + 28 * VS, w * 1.6, HH);
    const tw = Math.min(118 * VS, w * .8); x.fillStyle = lin(x, X - tw, 0, X + tw, 0, ['#fff4e2', '#f3dcc0']); x.beginPath(); x.moveTo(X - tw * .92, Y - 12 * VS); x.lineTo(X + tw * .92, Y - 12 * VS); x.lineTo(X + tw, Y + 12 * VS); x.quadraticCurveTo(X + tw * .5, Y + 15 * VS, X, Y + 12.5 * VS); x.quadraticCurveTo(X - tw * .5, Y + 15 * VS, X - tw, Y + 12 * VS); x.closePath(); x.fill(); x.strokeStyle = '#df8f6e'; x.lineWidth = 2.4 * VS; for (const k of [.80, .88]) { for (const s of [-1, 1]) { x.beginPath(); x.moveTo(X + s * tw * k * .93, Y - 12 * VS); x.lineTo(X + s * tw * k, Y + 13 * VS); x.stroke(); } } }
  // 飼い主さん（むねから上）。h=0 しんぱい … 1 うれしい
  function owner(x, o, h, t, talk, wave) {
    const q = OW[o], br = Math.sin(t * 1.6) * 1.2; x.save(); x.translate(0, br); const hb = (f) => { x.fillStyle = lin(x, -34, -170, 34, -100, [rgbh(q.hair, 34), q.hair, rgbh(q.hair, -26)]); f(); };
    if (q.st === 0 || q.st === 2) hb(() => { x.beginPath(); x.moveTo(-32, -140); x.bezierCurveTo(-40, -100, -40, -70, q.st ? -30 : -24, q.st ? -56 : -84); x.lineTo(q.st ? 30 : 24, q.st ? -56 : -84); x.bezierCurveTo(40, -70, 40, -100, 32, -140); x.fill(); });
    x.fillStyle = lin(x, -50, -80, 50, 0, [rgbh(q.top, 32), q.top, rgbh(q.top, -40)]); x.beginPath(); x.moveTo(-58, 20); x.bezierCurveTo(-60, -40, -52, -68, -20, -74); x.lineTo(20, -74); x.bezierCurveTo(52, -68, 60, -40, 58, 20); x.fill(); x.strokeStyle = rgbh(q.top, -58); x.lineWidth = 1.6; x.lineCap = 'round'; for (const s of [-1, 1]) { x.beginPath(); x.moveTo(s * 37, 12); x.quadraticCurveTo(s * 31, -20, s * 36, -40); x.stroke(); x.beginPath(); x.moveTo(s * 20, 10); x.quadraticCurveTo(s * 12, -6, s * 14, -22); x.stroke(); } if (q.st === 1) { x.fillStyle = 'rgba(255,255,255,.18)'; for (let i = 0; i < 5; i++) x.fillRect(-54 + i * 24, -60, 5, 80); }
    x.fillStyle = lin(x, 0, -92, 0, -62, [rgbh(q.skin, -34), q.skin]); x.beginPath(); x.moveTo(-10, -92); x.lineTo(-13, -72); x.quadraticCurveTo(0, -58, 13, -72); x.lineTo(10, -92); x.fill();
    if (wave) at(x, 46, -40, -.35 + Math.sin(t * 8) * .25, 1, 1, () => { x.strokeStyle = q.top; x.lineWidth = 19; x.beginPath(); x.moveTo(-8, 14); x.quadraticCurveTo(12, -8, 14, -40); x.stroke(); x.strokeStyle = q.skin; x.lineWidth = 12; x.beginPath(); x.moveTo(14, -44); x.lineTo(15, -58); x.stroke(); x.lineWidth = 4; for (let i = -1; i < 3; i++) { x.beginPath(); x.moveTo(13 + i * 2, -58); x.lineTo(11 + i * 5, -71 + Math.abs(i - .5) * 2); x.stroke(); } });
    x.save(); x.translate(0, -118); x.rotate(Math.sin(t * .8) * .03 + (h < .5 ? .05 : -.03)); x.fillStyle = rgbh(q.skin, -22); for (const s of [-1, 1]) { ell(x, s * 28, 3, 5, 8); x.fill(); }
    const g = x.createRadialGradient(-10, -14, 5, 0, 0, 46); g.addColorStop(0, rgbh(q.skin, 16)); g.addColorStop(.7, q.skin); g.addColorStop(1, rgbh(q.skin, -36)); x.fillStyle = g; x.beginPath(); x.moveTo(-28, -8); x.bezierCurveTo(-29, 14, -19, 31, 0, 33); x.bezierCurveTo(19, 31, 29, 14, 28, -8); x.bezierCurveTo(28, -34, -28, -34, -28, -8); x.fill(); soft(x, -16, 13, 9, 6, 'rgba(236,112,96,.42)'); soft(x, 16, 13, 9, 6, 'rgba(236,112,96,.42)');
    hb(() => { x.beginPath(); x.moveTo(-31, 2); x.bezierCurveTo(-38, -40, -12, -46, 2, -44); x.bezierCurveTo(30, -44, 36, -18, 31, 2); if (q.st === 1) { x.bezierCurveTo(28, -12, 25, -19, 14, -20); x.lineTo(6, -13); x.lineTo(1, -21); x.lineTo(-9, -13); x.lineTo(-14, -21); x.bezierCurveTo(-25, -18, -28, -12, -31, 2); } else if (q.st === 3) { x.bezierCurveTo(28, -14, 18, -24, 0, -26); x.bezierCurveTo(-18, -24, -28, -14, -31, 2); } else { x.bezierCurveTo(29, -8, 22, -18, 12, -23); x.bezierCurveTo(2, -10, -16, -7, -25, -8); x.bezierCurveTo(-29, -5, -30, -2, -31, 2); } x.fill(); x.strokeStyle = rgbh(q.hair, 46); x.lineWidth = 1.1; for (let i = 0; i < 5; i++) { x.beginPath(); x.moveTo(-20 + i * 8, -38 + Math.abs(i - 2)); x.quadraticCurveTo(-25 + i * 9, -28, -23 + i * 10, -20); x.stroke(); } });
    const bl = t % 3.4 < .1; x.strokeStyle = '#3b2620'; x.fillStyle = '#3b2620'; x.lineCap = 'round'; for (const s of [-1, 1]) { x.lineWidth = 2.4; if (h > .6 || bl) { x.beginPath(); x.moveTo(s * 11 - 4.5, 1); x.quadraticCurveTo(s * 11, h > .6 ? -5 : 3, s * 11 + 4.5, 1); x.stroke(); } else { ell(x, s * 11 + 1, 0, 2.9, 4); x.fill(); x.fillStyle = '#fff'; ell(x, s * 11, -1.6, 1, 1.2); x.fill(); x.fillStyle = '#3b2620'; } x.lineWidth = 2; x.beginPath(); x.moveTo(s * 6, h > .6 ? -10 : -11.5); x.quadraticCurveTo(s * 11, -12 - h, s * 16.5, h > .6 ? -9 : -7); x.stroke(); }
    x.strokeStyle = rgbh(q.skin, -60); x.lineWidth = 1.5; x.beginPath(); x.moveTo(-1, 5); x.quadraticCurveTo(-3, 10, 1, 11); x.stroke(); const op = talk ? 2 + 2.5 * Math.abs(Math.sin(t * 9)) : 0; x.fillStyle = '#8e3b36'; x.strokeStyle = '#8e3b36'; x.lineWidth = 2; if (h > .6) { x.beginPath(); x.moveTo(-9, 16); x.quadraticCurveTo(0, 19, 9, 16); x.quadraticCurveTo(5, 27, 0, 27); x.quadraticCurveTo(-5, 27, -9, 16); x.fill(); } else if (op) { ell(x, 0, 20, 5, op); x.fill(); } else { x.beginPath(); x.moveTo(-6, 21); x.quadraticCurveTo(0, 17.5, 6, 21); x.stroke(); }
    if (q.st === 3) { x.strokeStyle = '#6f5a3c'; x.lineWidth = 1.6; for (const s of [-1, 1]) { ell(x, s * 11, 0, 8, 7.5); x.stroke(); } x.beginPath(); x.moveTo(-3, -1); x.lineTo(3, -1); x.stroke(); } x.restore(); x.restore();
  }
  function rgbh(h, d) { const n = parseInt(h.slice(1), 16); return rgb([clamp((n >> 16) + d, 0, 255), clamp((n >> 8 & 255) + d, 0, 255), clamp((n & 255) + d, 0, 255)]); }
  // 拡大レンズの中の絵（半径60）
  function lens(x, st, id, code, t) {
    const P = build(st.sp, st.coat), sp = st.sp, F = P.C, sk = 1; x.save(); ell(x, 0, 0, 60, 60); x.clip(); const base = sp === 'turtle' ? P.S : sp === 'bird' ? [150, 200, 214] : F; x.fillStyle = lin(x, -40, -60, 40, 60, [rgb(mix(base, WHITE, .25)), rgb(mix(base, [0, 0, 0], .25))]); x.fillRect(-60, -60, 120, 120); const r = rng(6); if (sp !== 'turtle' && sp !== 'bird') for (let i = 0; i < 260; i++) { const X = -64 + r() * 128, Y = -64 + r() * 120; x.strokeStyle = rgb(mix(F, r() < .5 ? P.C2 : WHITE, r() * .5), .7); x.lineWidth = 1.3; x.beginPath(); x.moveTo(X, Y); x.quadraticCurveTo(X + 3, Y + 7, X + 1 + r() * 5, Y + 14); x.stroke(); }
    if (id === 'ear') { const red = code === 'red' || code === 'crust' || code === 'mite'; const g = x.createRadialGradient(4, 14, 4, 0, 0, 56); g.addColorStop(0, '#4b1f1c'); g.addColorStop(.28, red ? '#a92a2c' : '#c07c70'); g.addColorStop(.7, red ? '#e2605a' : '#efb7a6'); g.addColorStop(1, red ? '#f0968a' : '#f7d3c4'); x.fillStyle = g; x.beginPath(); x.moveTo(-40, 48); x.bezierCurveTo(-56, 0, -30, -50, 4, -56); x.bezierCurveTo(44, -44, 54, 4, 40, 50); x.fill(); x.strokeStyle = red ? 'rgba(150,20,30,.5)' : 'rgba(170,96,84,.4)'; x.lineWidth = red ? 6 : 3; for (let i = 0; i < 3; i++) { x.beginPath(); x.moveTo(-26 + i * 5, 40 - i * 4); x.quadraticCurveTo(-30 + i * 9, -6 + i * 5, 0 + i * 5, -30 + i * 14); x.stroke(); } if (code === 'mite' || code === 'crust') { for (let i = 0; i < 70; i++) { const a = r() * TAU, d = r() * 30; x.fillStyle = code === 'mite' ? (r() < .5 ? '#2a1712' : '#4c2f22') : (r() < .5 ? '#a8713a' : '#d1a062'); ell(x, 4 + Math.cos(a) * d, 10 + Math.sin(a) * d * 1.1, 1.6 + r() * (code === 'mite' ? 2.4 : 5), 1.4 + r() * 2.6, r() * 3); x.fill(); } } if (code === 'red') { x.fillStyle = 'rgba(255,236,170,.75)'; ell(x, 8, 26, 9, 5, .4); x.fill(); x.fillStyle = 'rgba(255,255,255,.7)'; ell(x, 5, 24, 3, 1.4); x.fill(); } }
    if (id === 'eye') { if (sp === 'turtle') { x.fillStyle = lin(x, -40, -40, 50, 50, [rgb(mix(P.S, WHITE, .3)), rgb(mix(P.S, [20, 20, 0], .3))]); ell(x, 6, 6, 62, 50); x.fill(); eye(x, -14, -14, 17, 17, { i1: '#e0b848', i2: '#6e5012', look: .2, line: '#34341a' }); x.fillStyle = '#26260f'; for (const s of [0, 12]) { ell(x, 36 + s * .5, 2 + s * .6, 2.6, 3.4); x.fill(); } if (code !== 'ok') { x.fillStyle = 'rgba(224,246,255,.92)'; x.strokeStyle = 'rgba(90,150,180,.7)'; x.lineWidth = 1; for (const [a, b, c] of [[40, 14, 8], [46, 28 + (t * 8 % 14), 5], [32, 12, 5]]) { ell(x, a, b, c, c); x.fill(); x.stroke(); } } } else { eye(x, -2, -4, 31, 27, Object.assign({ look: Math.sin(t) * .5, close: (t % 2.6 < .12) ? 1 : 0 }, sp === 'cat' ? { i1: '#d9ec8a', i2: '#5f9440', pw: .28, ph: .8 } : { i1: '#8a5128', i2: '#3a1d0e' })); if (code !== 'ok') { soft(x, -2, -2, 50, 44, 'rgba(226,60,70,.30)'); x.fillStyle = '#d3bc58'; for (const [a, b, c, d] of [[-32, 8, 7, 9], [-27, 20, 6, 8], [24, 14, 5, 5], [-20, 24, 7, 4]]) { ell(x, a, b, c, d, .4); x.fill(); } x.fillStyle = 'rgba(255,255,230,.8)'; ell(x, -34, 4, 2, 3); x.fill(); x.fillStyle = 'rgba(210,238,248,.85)'; ell(x, 34, 34 + (t * 9 % 12), 4, 6); x.fill(); } } }
    if (id === 'mouth') {
      if (sp === 'bird' || sp === 'turtle') { const L = code === 'ok' ? 0 : 1, a = sp === 'bird' ? '#e8a066' : '#d5c890', b = sp === 'bird' ? '#a85f30' : '#8c7a44'; x.fillStyle = lin(x, -30, -30, 40, 40, [a, b]); x.beginPath(); x.moveTo(-34, -24); x.quadraticCurveTo(20, -34, 40 + L * 14, 2 + L * 10); x.quadraticCurveTo(44 + L * 12, 20 + L * 30, 36 - L * 8, 16 + L * 34); x.quadraticCurveTo(28, 10, -34, 8); x.fill(); x.fillStyle = b; x.beginPath(); x.moveTo(-34, 10); x.quadraticCurveTo(14, 14, 24, 17); x.quadraticCurveTo(10, 34, -34, 32); x.fill(); x.strokeStyle = 'rgba(255,255,255,.45)'; x.lineWidth = 3; x.beginPath(); x.moveTo(-28, -17); x.quadraticCurveTo(14, -24, 32, 0); x.stroke(); x.fillStyle = '#5c3218'; ell(x, -14, -10, 4, 2.4); x.fill(); if (L) { x.strokeStyle = 'rgba(200,60,40,.9)'; x.setLineDash([4, 4]); x.lineWidth = 2; x.beginPath(); x.moveTo(22, 18); x.lineTo(50, 18); x.stroke(); x.setLineDash([]); } }
      else { const bad = code === 'tartar'; x.fillStyle = '#6d2326'; ell(x, 0, 12, 56, 42); x.fill(); x.fillStyle = lin(x, 0, -44, 0, 0, [bad ? '#d9474c' : '#f0a09c', bad ? '#b52c35' : '#dd7f7e']); x.beginPath(); x.moveTo(-60, -40); x.lineTo(60, -40); x.lineTo(56, -4); x.quadraticCurveTo(0, -16, -56, -4); x.fill(); const tooth = (X, Y, w, h, pt) => { x.fillStyle = lin(x, X - w, 0, X + w, 0, ['#fffdf4', '#fff', '#dcd3bd']); x.beginPath(); x.moveTo(X - w, Y); x.bezierCurveTo(X - w * 1.05, Y + h * .6, X - w * (pt ? .4 : .8), Y + h, X, Y + h); x.bezierCurveTo(X + w * (pt ? .4 : .8), Y + h, X + w * 1.05, Y + h * .6, X + w, Y); x.quadraticCurveTo(X, Y - 8, X - w, Y); x.fill(); if (bad) { x.fillStyle = '#a77a33'; x.beginPath(); x.moveTo(X - w, Y); x.quadraticCurveTo(X, Y - 8, X + w, Y); x.quadraticCurveTo(X + w * .6, Y + h * .5, X, Y + h * .34); x.quadraticCurveTo(X - w * .6, Y + h * .52, X - w, Y); x.fill(); x.fillStyle = 'rgba(230,190,110,.6)'; ell(x, X - w * .3, Y + 4, w * .3, 2.4); x.fill(); } }; if (sp === 'rabbit') { const L = code === 'long' ? 1 : 0; for (const s of [-1, 1]) { x.save(); x.rotate(L * s * -.10); tooth(s * 9, -14, 8.6, 26 + L * 32, false); x.restore(); } x.fillStyle = '#efe6d0'; x.fillRect(-14, 34 - L * 12, 13, 26); x.fillRect(1, 34 - L * 12, 13, 26); } else { [[-46, 9, 20], [-29, 10, 40, 1], [-13, 6, 15], [0, 6, 15], [13, 6, 15], [29, 10, 40, 1], [46, 9, 20]].forEach(q => tooth(q[0], -10 + Math.abs(q[0]) * .08, q[1], q[2], q[3])); x.fillStyle = '#e88f92'; ell(x, 0, 50, 34, 16); x.fill(); } } }
    if (id === 'foot') {
      if (sp === 'bird') { wood(x, -60, 6, 120, 22, '#a87445', '#6f4626', 3); const L = code === 'claw'; for (let i = 0; i < 3; i++) { const X = -26 + i * 24; x.strokeStyle = '#d29a80'; x.lineWidth = 11; x.lineCap = 'round'; x.beginPath(); x.moveTo(0, -46); x.quadraticCurveTo(X * .6, -20, X, 4); x.lineTo(X + 2, 16); x.stroke(); x.strokeStyle = 'rgba(120,60,40,.35)'; x.lineWidth = 1.4; for (let k = 0; k < 4; k++) { x.beginPath(); x.moveTo(X - 5, 0 + k * 5); x.lineTo(X + 6, 0 + k * 5); x.stroke(); } x.strokeStyle = '#efe4cd'; x.lineWidth = 5; x.beginPath(); x.moveTo(X + 2, 20); if (L) x.bezierCurveTo(X + 2, 38, X + 10, 50, X + 22, 40); else x.quadraticCurveTo(X + 2, 27, X + 5, 30); x.stroke(); } }
      else if (sp === 'rabbit' || sp === 'turtle') { if (sp === 'rabbit') { x.fillStyle = '#f7f1e6'; ell(x, 0, 4, 34, 56); x.fill(); for (let i = 0; i < 240; i++) { const a = r() * TAU, d = Math.sqrt(r()), X = Math.cos(a) * 32 * d, Y = 4 + Math.sin(a) * 54 * d; if (code !== 'ok' && Math.hypot(X, (Y - 22) * .8) < 18) continue; x.strokeStyle = r() < .5 ? '#fff' : '#d9ccb6'; x.lineWidth = 1.5; x.beginPath(); x.moveTo(X, Y); x.lineTo(X + 2, Y + 10); x.stroke(); } if (code !== 'ok') soft(x, 0, 22, 24, 26, 'rgba(224,72,74,.85)', .6); } else { x.fillStyle = rgb(mix(P.S, WHITE, .2)); for (let i = 0; i < 40; i++) { ell(x, -50 + (i % 8) * 14, -46 + (i / 8 | 0) * 18, 6, 7); x.fill(); } for (let i = 0; i < 4; i++) { x.fillStyle = '#efe6c0'; x.beginPath(); x.moveTo(-34 + i * 20, 36); x.lineTo(-22 + i * 20, 36); x.lineTo(-27 + i * 20, 54); x.fill(); } } }
      else { const pd = '#b06f6a'; for (const [a, b, c, d] of [[-34, -8, 11, 15], [-13, -28, 11, 15], [13, -28, 11, 15], [34, -8, 11, 15]]) { if (code === 'claw') { x.strokeStyle = '#efe6d4'; x.lineWidth = 6; x.lineCap = 'round'; x.beginPath(); x.moveTo(a, b - 10); x.bezierCurveTo(a + 2, b - 30, a + 18, b - 32, a + 14, b - 14); x.stroke(); } x.fillStyle = lin(x, a - c, b - d, a + c, b + d, ['#d89a92', pd, '#8c5250']); ell(x, a, b, c, d); x.fill(); x.fillStyle = 'rgba(255,255,255,.35)'; ell(x, a - 3, b - 6, 3.4, 4); x.fill(); } x.fillStyle = lin(x, -20, 0, 24, 48, ['#d89a92', pd, '#8c5250']); x.beginPath(); x.moveTo(-28, 38); x.bezierCurveTo(-34, 16, -14, 4, 0, 4); x.bezierCurveTo(14, 4, 34, 16, 28, 38); x.bezierCurveTo(16, 50, 8, 38, 0, 38); x.bezierCurveTo(-8, 38, -16, 50, -28, 38); x.fill(); if (code === 'thorn') { soft(x, 16, -2, 17, 14, 'rgba(230,50,50,.65)'); x.strokeStyle = '#4a2c14'; x.lineWidth = 5; x.lineCap = 'round'; x.beginPath(); x.moveTo(15, -1); x.lineTo(30, 22); x.stroke(); x.strokeStyle = '#a87a44'; x.lineWidth = 2; x.stroke(); } } }
    if (id === 'belly') {
      if (sp === 'turtle') { x.fillStyle = rgb(P.C2); x.fillRect(-60, -60, 120, 120); for (const [a, b] of [[-26, -24], [30, -20], [2, 32]]) for (let k = 0; k < 7; k++) { const q = 38 - k * 5; x.fillStyle = rgb(mix(P.C2, mix(P.C, WHITE, .25), .2 + k * .11)); x.beginPath(); for (let i = 0; i < 6; i++) { const A = i * TAU / 6 + .5; i ? x.lineTo(a + Math.cos(A) * q, b + Math.sin(A) * q) : x.moveTo(a + Math.cos(A) * q, b + Math.sin(A) * q); } x.closePath(); x.fill(); x.strokeStyle = 'rgba(30,24,8,.3)'; x.lineWidth = 1; x.stroke(); } if (code === 'fungus') for (let i = 0; i < 20; i++) soft(x, -40 + r() * 84, -40 + r() * 80, 7 + r() * 11, 6 + r() * 8, 'rgba(244,246,232,.9)', .6); if (code === 'soft') { const d = 4 + 3 * Math.sin(t * 4); soft(x, 6, 8, 34 + d, 24 + d, 'rgba(20,12,0,.75)', .5); } if (code === 'soft' || code === 'ok') finger(x, 10, 10 - (code === 'ok' ? 4 : -3 - 3 * Math.sin(t * 4))); }
      else if (sp === 'bird') { const b = code === 'bob' ? Math.sin(t * 8) * .3 : Math.sin(t * 5) * .03; x.fillStyle = '#cfe6ea'; x.fillRect(-60, -60, 120, 120); at(x, 20, -8, b, 1.25, undefined, () => put(x, P.tail)); x.fillStyle = rgb(F); ell(x, 44, -18, 38, 34); x.fill(); x.strokeStyle = '#c8553c'; x.lineWidth = 3; x.lineCap = 'round'; if (code === 'bob') { x.beginPath(); x.moveTo(-44, -20); x.lineTo(-44, 40); x.moveTo(-50, -13); x.lineTo(-44, -21); x.lineTo(-38, -13); x.moveTo(-50, 33); x.lineTo(-44, 41); x.lineTo(-38, 33); x.stroke(); } }
      else { const w = Math.sin(t * 4) * 4; if (code === 'lump') { soft(x, 4, 26, 26, 18, 'rgba(90,50,24,.55)', .7); soft(x, -2, 20, 14, 9, 'rgba(255,240,210,.7)'); } if (code === 'tense') { x.strokeStyle = 'rgba(200,60,40,.8)'; x.lineWidth = 3; for (const a of [-.6, 0, .6]) { x.beginPath(); x.moveTo(Math.sin(a) * 30, 26 - Math.cos(a) * 14); x.lineTo(Math.sin(a) * 46, 26 - Math.cos(a) * 34); x.stroke(); } } finger(x, 2, 2 + w); } }
    x.fillStyle = 'rgba(255,255,255,.18)'; x.beginPath(); x.moveTo(-50, -40); x.quadraticCurveTo(-20, -64, 20, -56); x.quadraticCurveTo(-24, -40, -44, -6); x.fill(); x.restore(); x.strokeStyle = '#6b4a2e'; x.lineWidth = 7; ell(x, 0, 0, 61, 61); x.stroke(); x.strokeStyle = '#e2b77e'; x.lineWidth = 2.5; ell(x, -.6, -.6, 61, 61); x.stroke();
  }
  function finger(x, X, Y) { x.save(); x.translate(X, Y); x.fillStyle = lin(x, -14, 0, 14, 0, ['#9fd3dc', '#dff3f5', '#7fb9c4']); for (const [a, l] of [[-15, 24], [0, 32], [15, 27]]) { x.beginPath(); x.moveTo(a - 7, -70); x.lineTo(a - 7, l - 30); x.quadraticCurveTo(a, l - 17, a + 7, l - 30); x.lineTo(a + 7, -70); x.fill(); x.strokeStyle = 'rgba(50,110,124,.45)'; x.lineWidth = 1; x.stroke(); } x.restore(); }
  // レントゲン：その動物の形をぬいて、ほねをかく
  let XR = null;
  function makeXray(st) {
    const w = 250, h = 250, R = 2, c = mk(w * R, h * R), x = c.getContext('2d'); x.scale(R, R); const TX = st.sp === 'turtle' ? 108 : 114, TY = st.sp === 'turtle' ? 172 : 236, Q = st.sp === 'turtle' ? .93 : .88; x.translate(TX, TY); x.scale(Q, Q); const p = poseOf(st, 0, { f: 0, sick: 0 }); Object.assign(p, { m: 'near', tilt: 0, look: 0, lean: 0, ear: 0, tail: .1, blink: 0, br: 0, crouch: 0 }); drawAnimal(x, st, p); x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-in'; x.fillStyle = 'rgba(104,150,176,.55)'; x.fillRect(0, 0, w * R, h * R); x.globalCompositeOperation = 'source-over';
    const f = mk(w * R, h * R), y = f.getContext('2d'); y.fillStyle = lin(y, 0, 0, w * R, h * R, ['#0f2432', '#050d15']); y.fillRect(0, 0, w * R, h * R); y.filter = 'blur(2px)'; y.drawImage(c, 0, 0); y.filter = 'none'; y.scale(R, R); y.translate(TX, TY); y.scale(Q, Q); y.lineCap = 'round'; const S = SCL[st.sp], thin = st.c.sig.xray && st.c.sig.xray[0] === 'thin'; y.scale(S, S); y.globalAlpha = thin ? .38 : .95; y.strokeStyle = '#e8f6fb'; y.fillStyle = '#e8f6fb'; const L = (w, ...q) => { y.lineWidth = w; y.beginPath(); y.moveTo(q[0], q[1]); for (let i = 2; i < q.length; i += 2) y.lineTo(q[i], q[i + 1]); y.stroke(); y.beginPath(); for (const j of [0, q.length - 2]) { y.moveTo(q[j] + w * .8, q[j + 1]); y.arc(q[j], q[j + 1], w * .8, 0, TAU); } y.fill(); };
    if (st.sp === 'turtle') { y.lineWidth = 3; y.stroke(new Path2D('M-78,-16 C-78,-62 -44,-88 0,-88 C44,-88 78,-62 78,-16Z')); y.lineWidth = 1.6; for (let i = -3; i <= 3; i++) { y.beginPath(); y.moveTo(i * 20, -18); y.quadraticCurveTo(i * 20, -52, i * 15, -84 + Math.abs(i) * 5); y.stroke(); } for (let i = 0; i < 10; i++) y.fillRect(-50 + i * 11, -74 + Math.abs(i - 4.5) * 2.4, 8, 5); L(3.5, 44, -36, 58, -20, 60, -6); L(3.5, -42, -34, -54, -20, -58, -6); for (let i = 0; i < 5; i++) y.fillRect(66 + i * 6.5, -36 - i * 2.4, 5, 5); y.lineWidth = 2.4; ell(y, 104, -49, 14, 10); y.stroke(); }
    else { const H = HP[st.sp], big = st.sp !== 'rabbit'; const hy = H[1]; y.save(); y.globalAlpha *= .62; y.fill(new Path2D(`M-24,${hy - 12} C-24,${hy - 32} 24,${hy - 32} 24,${hy - 12} C31,${hy - 6} 30,${hy + 4} 20,${hy + 6} C17,${hy + 10} 16,${hy + 22} 10,${hy + 25} C4,${hy + 28} -4,${hy + 28} -10,${hy + 25} C-16,${hy + 22} -17,${hy + 10} -20,${hy + 6} C-30,${hy + 4} -31,${hy - 6} -24,${hy - 12}Z`)); y.fillStyle = 'rgba(38,76,98,.75)'; for (const s of [-1, 1]) { ell(y, s * 16, hy - 2, 6.5, 5, s * .6); y.fill(); } y.beginPath(); y.moveTo(-5, hy + 14); y.quadraticCurveTo(0, hy + 11, 5, hy + 14); y.quadraticCurveTo(3, hy + 20, 0, hy + 20); y.quadraticCurveTo(-3, hy + 20, -5, hy + 14); y.fill(); y.restore(); const t0 = H[1] + 36, n = big ? 14 : 9; for (let i = 0; i < n; i++) { const Y = lerp(t0, -22, i / (n - 1)); y.fillRect(-4, Y, 8, 5); if (i > 0 && i < n * .62) for (const s of [-1, 1]) { const w2 = lerp(18, big ? 36 : 34, i / (n * .62)); y.lineWidth = 2; y.beginPath(); y.moveTo(s * 4, Y + 2); y.bezierCurveTo(s * w2, Y - 4, s * (w2 + 6), Y + 14, s * w2 * .55, Y + 22); y.stroke(); } } y.lineWidth = 4; for (const s of [-1, 1]) { ell(y, s * 13, -20, 11, 8, s * .5); y.stroke(); const lx = big ? 15 : 11; L(4, s * lx * 1.4, big ? -86 : -50, s * lx, big ? -46 : -28, s * lx, -9); L(4, s * 20, -20, s * 48, -36, s * 42, -8); for (let i = -1; i < 2; i++) { y.lineWidth = 2; y.beginPath(); y.moveTo(s * lx + i * 2, -7); y.lineTo(s * lx + i * 5, 0); y.stroke(); y.beginPath(); y.moveTo(s * 42 + i * 2, -6); y.lineTo(s * 45 + i * 5, 0); y.stroke(); } } }
    y.globalAlpha = 1; if (st.c.sig.xray && st.c.sig.xray[0] === 'ball') { const g = y.createRadialGradient(18, -48, 2, 20, -44, 16); g.addColorStop(0, '#fff'); g.addColorStop(.8, '#d3ecf5'); g.addColorStop(1, 'rgba(200,232,244,.5)'); y.fillStyle = g; ell(y, 20, -44, 14, 14); y.fill(); y.strokeStyle = '#fff'; y.lineWidth = 1.5; y.stroke(); } return f;
  }
  // =====================================================================
  // 5) 進行と画面
  // =====================================================================
  const LS = { get(k, d) { try { const v = localStorage.getItem('juui:' + k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem('juui:' + k, JSON.stringify(v)); } catch (e) {} } };
  let mode = 'game', running = true, vis = true;
  const G = { lv: clamp(LS.get('lv', 0), 0, 2), ph: 'lobby', t: 0, idx: 0, q: [], st: null, pts: [], tool: 'look', sub: 'tools', say: null, lens: null, xray: 0, flash: 0, hurt: 0, steth: null, hold: { heart: 0, lung: 0, gut: 0 }, zone: null, zl: 0, care: null, ch: 1, cam: 1, mood: 0 };
  const seen = new Set(LS.get('seen', [])); const FXS = []; let T = 0, hb = 0, beat = 0, brP = 0, gutT = 0, pend = [], strip = [];
  const sp0 = ['dog', 'rabbit', 'cat', 'turtle', 'bird'], LOB = sp0.map((s, i) => { const st = newCase(0, rng(41 + i * 9), s); st.mood = 'near'; st.P = 90; st.coat = [0, 0, 0, 0, 0][i]; return st; });
  const FAC = { X: 0, Y: 0 }, facX = st => W * (W > 600 ? .54 : st && st.sp === 'turtle' ? .535 : .625);
  function size() { DP = clamp(window.devicePixelRatio || 1, 1, 2); W = cv0.clientWidth || 343; HH = cv0.clientHeight || 343; cv0.width = W * DP; cv0.height = HH * DP; VS = Math.min(W / 350, HH / 300); FAC.X = facX(G.st); FAC.Y = HH * .84; BG = {}; }
  const bg = k => BG[k] || (BG[k] = k === 'garden' ? garden() : room(k));
  const say = (tx, sec) => { G.say = { tx, t: 0, d: sec || 5 }; };
  const msg = (h, cls) => { const e = $('jsMsg'); e.innerHTML = h; e.className = 'js-msg ' + (cls || ''); };
  const later = (t, f) => pend.push({ t, f });
  function burst(X, Y, n, kind) { for (let i = 0; i < n; i++) { const a = Math.random() * TAU, v = 40 + Math.random() * 110; FXS.push({ X, Y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 60, t: 0, d: .7 + Math.random() * .7, k: kind, s: 3 + Math.random() * 4, c: ['#f6c945', '#ef8f7a', '#7fc8a9', '#fff'][i % 4], r: Math.random() * 6 }); } }
  // ---- 進行 ----
  function setLv(l) { G.lv = l; LS.set('lv', l); document.querySelectorAll('[data-lv]').forEach(b => { const on = +b.dataset.lv === l; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); uiBest(); }
  function start(seed) { audio(); SE.tap(); const r = rng(seed || (Date.now() ^ Math.random() * 1e9)); const L = LV[G.lv], sps = shuf(Object.keys(AN), r); G.q = []; const un = D.conds.filter(c => !seen.has(c.id)); for (let i = 0; i < L.n; i++) { const c = un.filter(q => q.sp === sps[i % 5]); G.q.push(newCase(G.lv, r, sps[i % 5], c.length && r() < .7 ? pick(c, r).id : null)); } G.pts = []; G.idx = 0; enter(); }
  function enter() { const st = G.st = G.q[G.idx]; Object.assign(G, { ph: 'come', t: 0, tool: 'look', sub: 'tools', lens: null, xray: 0, care: null, hurt: 0, zone: null, mood: 0, hold: { heart: 0, lung: 0, gut: 0 }, r: rng(st.seed + 9), told: 0 }); XR = null; strip = []; FAC.X = facX(st); const h = SPOT[st.sp].heart; G.steth = { x: FAC.X + (h[0] + 62) * VS, y: FAC.Y - 24 * VS }; build(st.sp, st.coat); panels(); msg(`${G.idx + 1}人めは、${AN[st.sp].nm}の<b>${st.name}</b>。飼い主さんといっしょに、入ってきました。`); }
  function arrive() { const st = G.st; G.ph = 'exam'; G.t = 0; const q0 = D.q0[st.c.grp]; say(q0, 6); SE.cry(st.sp); st.clues.push({ id: 'q0', code: 'q0', ab: false, tx: q0, note: '' }); msg('<b>光っている所</b>をタップして、しらべよう。「がまん」が、なくなる前に見つけてね。'); panels(); }
  const show = () => $('jsWrap').scrollIntoView({ block: 'nearest', behavior: RM ? 'auto' : 'smooth' });
  function doTool(id) {
    const st = G.st; if (G.ph !== 'exam' || !st) return; audio(); if (st.P <= 0 && id !== 'look') { tired(); return; }
    G.xray = 0; if (id === 'look' || id === 'steth') { G.tool = id; SE.tap(); show(); msg(id === 'look' ? '光っている所をタップすると、虫めがねで大きく見られます。' : '<b>ちょうしん器</b>を指で動かして、点線の輪に当てよう。当てる所で、音が変わります。'); panels(); return; }
    G.tool = 'look'; const ex = exam(st, id); if (!ex) { msg(id === 'talk' ? '飼い主さんの話は、もう全部聞きました。' : 'それは、もうしらべました。ノートを見てみよう。'); panels(); return; }
    got(ex); show(); if (ex.id[0] === 'q') say(ex.tx + (ex.tx.endsWith('。') ? '' : '。'), 5.5); if (id === 'xray') { XR = makeXray(st); G.xray = 5.5; G.flash = 1; SE.shutter(); } if (id === 'temp' || id === 'weight') G.meter = { id, t: 0, v: id === 'temp' ? st.temp.toFixed(1) + ' ℃' : fmtKg(st.kg) };
  }
  const EN = { q0: 'はじめの話', q1: 'ようす', q2: 'くらし', weight: '体重', temp: '体温', heart: '心拍', lung: '息の音', gut: 'おなかの音', eye: '目・鼻', ear: '耳', mouth: '口・歯', foot: '足', belly: 'おなか', xray: 'レントゲン' };
  const en = (id, sp) => id === 'temp' ? AN[sp].tempName : id === 'belly' && sp === 'turtle' ? 'こうら' : id === 'belly' && sp === 'bird' ? '尾の動き' : id === 'mouth' && (sp === 'bird' || sp === 'turtle') ? 'くちばし' : id === 'foot' && sp !== 'turtle' ? '足・つめ' : id === 'eye' && sp === 'turtle' ? '目・鼻' : EN[id];
  function got(c) { const st = G.st; if (c.ab) SE.clue(); else SE.tap(); msg(`<b>${en(c.id, st.sp)}</b>：${c.tx}${c.note ? `<br><i>${c.note}</i>` : ''}`, c.ab ? 'hot' : c.note ? 'warn' : ''); if (c.ab) burst(FAC.X, FAC.Y - 110 * VS, 7, 'star'); panels(); if (st.P <= 0) tired(); }
  function tired() { msg(`${G.st.name}は、もう つかれちゃった。<b>ノートの手がかり</b>だけで、考えよう。`, 'warn'); G.sub = 'note'; panels(); }
  function lookAt(id) { const st = G.st; if (st.P <= 0) { tired(); return; } const c = exam(st, id) || st.clues.find(q => q.id === id); if (!c) return; G.lens = { id, code: c.code, t: 0 }; if (st.c.sore === id) { G.hurt = 1; } got(c); }
  function doCalm(how) { const st = G.st; if (G.ph !== 'exam') return; const ok = calm(st, how); if (ok === null) return; G.calmFx = { how, t: 0, ok }; show(); const w = { pet: 'なでる', towel: 'タオルでつつむ', wait: 'しずかに待つ' }[how]; if (ok) { SE.good(); burst(FAC.X, FAC.Y - 130 * VS, 9, 'heart'); msg(`「${w}」で、${st.name}の体から力がぬけた。<b>がまんが、もどりました。</b>`, 'hot'); } else { SE.oops(); G.hurt = .7; msg(`「${w}」は、いまの${st.name}には合わなかったみたい。<br><i>${{ near: 'こちらへ身をのりだしているのは「さわってほしい」サイン。', hide: '耳をふせて顔をそむけるのは「かくれたい」サイン。', still: 'じっとかたまるのは「そっとしておいて」のサイン。' }[st.mood]}</i>`, 'warn'); } panels(); }
  function decide(cid) { const st = G.st; if (G.ph !== 'exam') return; if (st.clues.length < 2) { msg('まだ手がかりがありません。まずは、しらべてみよう。', 'warn'); return; } if (judge(st, cid)) { SE.good(); G.ph = 'care'; G.t = 0; G.care = { step: 'pick', opt: careOpts(st, G.r), p: 0, x: 0, y: 0, on: false }; G.lens = null; G.xray = 0; G.tool = 'look'; burst(FAC.X, FAC.Y - 120 * VS, 16, 'star'); msg(`見立ては<b>「${st.c.nm}」</b>。そのとおり！ どの手当てをする？`, 'hot'); } else { SE.oops(); G.hurt = .6; const q = CD[cid]; msg(`もし「${q.nm}」なら、<b>${q.feat}</b>はず。手がかりと、くらべてみよう。`, 'warn'); } panels(); $('jsWrap').scrollIntoView({ block: 'nearest', behavior: RM ? 'auto' : 'smooth' }); }
  function pickCare(cid) { const st = G.st; if (cid !== st.c.id) { st.careMiss++; G.care.opt = G.care.opt.filter(q => q !== cid); SE.oops(); msg(`それは「${CD[cid].nm}」のときの手当て。${st.name}に合うのは、どれかな？`, 'warn'); panels(); return; } G.care.step = 'do'; SE.tap(); show(); const s = spotAt(st, st.c.care.at, poseOf(st, 0, { f: 0 })); G.care.x = FAC.X + (s[0] + 70) * VS; G.care.y = FAC.Y + (s[1] + 30) * VS; msg(`<b>光る所を、ゆっくり、やさしくなぞって</b>、「${st.c.care.t}」。`); panels(); }
  function heal() { const st = G.st; st.done = true; G.ph = 'home'; G.t = 0; st.pt = points(st); G.pts.push(st.pt.sum); const nw = !seen.has(st.c.id); seen.add(st.c.id); LS.set('seen', [...seen]); G.nw = nw; SE.good(); later(.5, () => SE.cry(st.sp)); later(2.4, () => SE.cry(st.sp)); msg(`<b>${st.name}は、元気になりました！</b>「先生、ありがとう！」`, 'hot'); panels(); album(); }
  function next() { SE.tap(); G.idx++; if (G.idx >= G.q.length) finish(); else enter(); $('jsWrap').scrollIntoView({ block: 'nearest' }); }
  function finish() { G.ph = 'end'; G.t = 0; const a = Math.round(G.pts.reduce((x, y) => x + y, 0) / G.pts.length), k = 'best' + G.lv, b = LS.get(k, 0); G.avg = a; G.newBest = a > b; if (G.newBest) LS.set(k, a); if (a >= K.PASS) SE.good(); uiBest(); msg(a >= K.PASS ? 'きょうのしんさつは、おしまい。みんな元気に帰りました！' : 'きょうのしんさつは、おしまい。みんな帰れました。つぎは「決め手」を見つけてから、見立てよう。'); panels(); }

  // ---- 下の操作パネル ----
  const IC = { talk: '<path d="M4 5h16v10H11l-5 4v-4H4z"/>', look: '<circle cx="10" cy="10" r="6"/><path d="M15 15l6 6"/>', steth: '<path d="M6 3v6a4 4 0 0 0 8 0V3M10 13v3a4 4 0 0 0 8 0v-2"/><circle cx="18" cy="11.5" r="2.4"/>', temp: '<path d="M10 4a2 2 0 0 1 4 0v9a4 4 0 1 1-4 0zM12 9v7"/>', weight: '<path d="M4 20h16l-2-11H6zM8 9a4 4 0 0 1 8 0M12 9l2-3"/>', xray: '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M12 6v12M8 9c2-1 6-1 8 0M8 12c2-1 6-1 8 0M9 15c2-1 4-1 6 0"/>' };
  const ic = k => `<svg viewBox="0 0 24 24" aria-hidden="true">${IC[k]}</svg>`;
  function panels() {
    const st = G.st, ph = G.ph; $('jsStart').hidden = ph !== 'lobby'; $('jsExam').hidden = ph !== 'exam' && ph !== 'come'; $('jsCare').hidden = ph !== 'care'; $('jsHome').hidden = ph !== 'home'; $('jsEnd').hidden = ph !== 'end'; cv0.style.touchAction = (G.tool === 'steth' && ph === 'exam') || (ph === 'care' && G.care && G.care.step === 'do') ? 'none' : 'manipulation';
    if (ph === 'exam' || ph === 'come') {
      const L = LV[st.level], A = AN[st.sp]; const nt = $('tabNote'), tt = $('tabTool'); nt.textContent = `📓 ノートで考える（${Math.max(0, st.clues.length - 1)}）`; nt.classList.toggle('on', G.sub === 'note'); tt.classList.toggle('on', G.sub === 'tools'); nt.setAttribute('aria-selected', G.sub === 'note'); tt.setAttribute('aria-selected', G.sub === 'tools'); nt.classList.toggle('puls', proof(st) && st.level === 0 && G.sub !== 'note'); $('jsTools').hidden = G.sub !== 'tools'; $('jsNote').hidden = G.sub !== 'note';
      const tl = [['look', '見る・さわる'], ['steth', 'ちょうしん器'], ['talk', st.talk >= 2 ? '話は聞いた' : '話を聞く'], ['temp', A.tempName], ['weight', '体重'], ['xray', 'レントゲン']].filter(q => q[0] !== 'xray' || A.exams.includes('xray'));
      const stDone = ['heart', 'lung', 'gut'].filter(q => A.exams.includes(q)).every(q => has(st, q));
      $('jsTG').innerHTML = tl.map(([k, n]) => { const dn = k === 'talk' ? st.talk >= 2 : k === 'steth' ? stDone : k === 'look' ? false : has(st, k), c = k === 'talk' ? Math.round(K.COST.talk * L.k) : k === 'steth' ? cost(st, 'heart') : k === 'look' ? Math.round(K.COST.look * L.k) : cost(st, k); return `<button type="button" data-tool="${k}" class="${G.tool === k ? 'on' : ''}${dn ? ' dn' : ''}" ${ph === 'come' ? 'disabled' : ''}>${ic(k)}<span>${n}</span><small>${dn ? '✓ すみ' : 'がまん −' + c}</small></button>`; }).join('');
      $('jsCalmN').textContent = `のこり${st.calm}回`; document.querySelectorAll('[data-calm]').forEach(b => b.disabled = ph !== 'exam' || st.calm <= 0);
      $('jsMood').textContent = st.level === 2 ? '耳・しっぽ・顔の向きを、よく見てえらぼう。' : { near: { t: 'こちらへ身をのりだして、見つめている。', e: '→ さわってほしいみたい' }, hide: { t: st.sp === 'turtle' ? '首をひっこめて、かくれている。' : st.sp === 'bird' ? '体を低くして、顔をそむけている。' : '耳をふせて、顔をそむけている。', e: '→ かくれたいみたい' }, still: { t: '目を見開いて、じっとかたまっている。', e: '→ そっとしておいてほしいみたい' } }[st.mood].t + (st.level === 0 ? { near: '→ さわってほしいみたい', hide: '→ かくれたいみたい', still: '→ そっとしておいてほしいみたい' }[st.mood] : '');
      $('jsClues').innerHTML = st.clues.map(c => `<li class="${c.ab ? 'ab' : ''}"><b>${en(c.id, st.sp)}</b>${c.tx}${c.note ? `<i>${c.note}</i>` : ''}</li>`).join('');
      $('jsCands').innerHTML = st.cands.map(id => { const c = CD[id], x = st.out.includes(id); let m = ''; if (L.mark) { const f = st.clues.map(q => fit(st, id, q)), a = f.filter(v => v > 0).length, b = f.filter(v => v < 0).length; m = b ? '<em class="ng">✕ 合わない手がかり</em>' : a ? `<em class="ok">◯ ${a}つ合う</em>` : ''; } return `<button type="button" data-cand="${id}" ${x ? 'disabled' : ''} class="${x ? 'x' : ''}"><b>${c.nm}</b><span>${st.level === 2 && !x ? '特ちょうは、自分で思い出そう' : c.feat}</span>${m}</button>`; }).join('');
    }
    if (ph === 'care') { const p = G.care.step === 'pick'; $('jsCareL').hidden = !p; $('jsCareP').hidden = p; $('jsCareL').innerHTML = G.care.opt.map(id => `<button type="button" data-care="${id}">${CD[id].care.t}</button>`).join(''); }
    if (ph === 'home') { const p = st.pt, s = stars(p.sum); $('jsHome').innerHTML = `<div class="js-res"><p class="js-star" aria-label="星${s}つ">${'★'.repeat(s)}<i>${'★'.repeat(3 - s)}</i> <b>${p.sum}点</b></p><p class="js-kar">${G.nw ? '<em>NEW</em> ' : ''}カルテ「${AN[st.sp].nm}：${st.c.nm}」</p><p class="js-why"><b>どうして分かる？</b> 決め手は「${st.c.key.map(k => en(k, st.sp)).join('」か「')}」。${st.c.why}</p><ul class="js-pt"><li>見立て <b>${p.a}</b></li><li>決め手を見つけた <b>${p.b}</b></li><li>手当て <b>${p.c}</b></li><li>のこった がまん <b>${p.d}</b></li></ul>${proof(st) ? '' : '<p class="js-tip">決め手を見つけずに、あてた見立てです。つぎは、しらべてから決めると +' + K.PT.proof + '点。</p>'}</div><button type="button" class="js-big" id="jsNext">${G.idx + 1 < G.q.length ? 'つぎの方、どうぞ！' : 'きょうの けっかを見る'}</button>`; }
    if (ph === 'end') { const a = G.avg, s = stars(a), r = a >= 95 ? '名たんていの獣医さん' : a >= 85 ? 'たよれる獣医さん' : a >= K.PASS ? 'りっぱな獣医さん' : 'みならい獣医さん'; $('jsEnd').innerHTML = `<div class="js-res"><p class="js-star">${'★'.repeat(s)}<i>${'★'.repeat(3 - s)}</i> <b>平均 ${a}点</b></p><p class="js-rank">${r}${G.newBest ? ' <em>自己ベスト！</em>' : ''}</p><ul class="js-day">${G.q.map((q, i) => `<li><b>${q.name}</b>（${AN[q.sp].nm}）${q.c.nm}<span>${G.pts[i]}点</span></li>`).join('')}</ul></div><button type="button" class="js-big" id="jsAgain">もう一日、しんさつする</button><button type="button" class="js-sub" id="jsLv">むずかしさをえらびなおす</button>`; }
  }
  function uiBest() { const b = LS.get('best' + G.lv, 0); $('jsBest').textContent = b ? `${LV[G.lv].name}の自己ベスト：平均 ${b}点` : `${LV[G.lv].name}：${LV[G.lv].n}ひきを しんさつします`; }
  function album() { $('jsAlb').innerHTML = Object.keys(AN).map(s => `<div><h3>${AN[s].nm}</h3>${D.conds.filter(c => c.sp === s).map(c => seen.has(c.id) ? `<span class="got">${c.nm}</span>` : '<span>？？？</span>').join('')}</div>`).join(''); $('jsAlbN').textContent = `${seen.size} / ${D.conds.length}`; }

  // =====================================================================
  // 6) 毎フレームの計算と絵
  // =====================================================================
  function step(dt) {
    T += dt; G.t += dt; for (let i = pend.length - 1; i >= 0; i--) { pend[i].t -= dt; if (pend[i].t <= 0) { const f = pend[i].f; pend.splice(i, 1); f(); } } const st = G.st; G.hurt = Math.max(0, G.hurt - dt * 1.3); G.flash = Math.max(0, G.flash - dt * 2.5); if (G.xray > 0) G.xray -= dt; if (G.lens) { G.lens.t += dt; if (G.lens.t > 4.2) G.lens = null; } if (G.meter) { G.meter.t += dt; if (G.meter.t > 2.8) G.meter = null; } if (G.say) { G.say.t += dt; if (G.say.t > G.say.d) G.say = null; } if (G.calmFx) { G.calmFx.t += dt; if (G.calmFx.t > 2.2) G.calmFx = null; }
    for (let i = FXS.length - 1; i >= 0; i--) { const f = FXS[i]; f.t += dt; f.X += f.vx * dt; f.Y += f.vy * dt; f.vy += (f.k === 'heart' ? -20 : 170) * dt; f.vx *= 1 - dt; if (f.t > f.d) FXS.splice(i, 1); }
    if (G.ph === 'come' && G.t > 1.5) arrive(); if (!st) return;
    // 心ぞう：その動物の、いまの心拍の速さで打つ
    if (G.ph === 'exam') { const bpm = hrNow(st); hb += dt * bpm / 60; if (hb >= 1) { hb -= Math.floor(hb); beat = 1; if (G.tool === 'steth' && G.zone === 'heart' && G.zl > .05) thump(60 / bpm, .75 * G.zl, st.sp === 'dog' ? 1 : st.sp === 'turtle' ? .95 : st.sp === 'cat' ? 1.2 : st.sp === 'rabbit' ? 1.35 : 1.8); } beat = Math.max(0, beat - dt * Math.max(5, bpm / 60 * 3.4)); listen(dt, bpm); }
    if (G.ph === 'care' && G.care.step === 'do') { const c = G.care; c.v = (c.v || 0) * (1 - Math.min(1, dt * 7)); const s = spotAt(st, st.c.care.at, poseOf(st, T, { f: 0 })), X = FAC.X + s[0] * VS, Y = FAC.Y + s[1] * VS, d = Math.hypot(c.x - X, c.y - Y); c.near = d < 46 * VS; if (c.on && c.near) { if (c.v > 900) { if (!c.warn) { c.warn = .8; G.hurt = .5; msg('おっと、はやすぎ！ <b>もっとゆっくり</b>、やさしくね。', 'warn'); } } else { c.p = Math.min(1, c.p + dt * (.12 + Math.min(.4, c.v / 380))); c.sn = (c.sn || 0) + dt; if (c.sn > .22) { c.sn = 0; SE.rub(); FXS.push({ X: c.x, Y: c.y, vx: Math.random() * 40 - 20, vy: -40, t: 0, d: .6, k: 'star', s: 3, c: '#fff6c8', r: 0 }); } } } c.warn = Math.max(0, (c.warn || 0) - dt); $('jsCareB').style.width = Math.round(c.p * 100) + '%'; if (c.p >= 1 && !c.end) { c.end = true; burst(X, Y, 18, 'star'); SE.good(); later(.75, heal); } }
    if (G.ph === 'home' && (G.pt = (G.pt || 0) + dt) > .18 && !RM) { G.pt = 0; FXS.push({ X: Math.random() * W, Y: -8, vx: 10 + Math.random() * 20, vy: 24, t: 0, d: 4, k: 'petal', s: 3.5 + Math.random() * 3, c: ['#f8b8c4', '#fde3a1', '#fff'][Math.random() * 3 | 0], r: Math.random() * 6 }); }
  }
  // ちょうしん器：当てた場所でちがう音。3秒つづけて聞くと、記録になる
  function listen(dt, bpm) {
    const st = G.st; if (G.tool !== 'steth') { G.zone = null; return; } const p = poseOf(st, T), A = AN[st.sp]; let bz = null, bl = 0; for (const z of ['heart', 'lung', 'gut']) { if (!A.exams.includes(z)) continue; const s = spotAt(st, z, p), d = Math.hypot(G.steth.x - (FAC.X + s[0] * VS), G.steth.y - (FAC.Y + s[1] * VS)), l = clamp(1.35 - d / (26 * VS), 0, 1); if (l > bl) { bl = l; bz = z; } } G.zone = bz; G.zl = bl; let v = 0;
    if (bz === 'heart') v = beat > .55 ? (beat - .55) * 2.2 : beat > .2 && beat < .32 ? .4 : 0; if (bz === 'lung') { brP += dt * st.rr / 60 * 2; if (brP >= 1) { brP -= Math.floor(brP); hiss(Math.min(1, 28 / st.rr), .16 * bl, 520, .8); if (st.c.sig.lung) for (let i = 0; i < 5; i++) { hiss(.03, .5 * bl, 1300 + 500 * Math.random(), 3, Math.random() * Math.min(.8, 22 / st.rr)); } } v = .28 * Math.sin(brP * Math.PI) + (st.c.sig.lung ? (Math.random() < .3 ? Math.random() * .6 : 0) : .03 * Math.random()); } if (bz === 'gut') { const g = st.c.sig.gut ? st.c.sig.gut[0] : 'ok'; gutT -= dt; if (gutT <= 0) { gutT = g === 'busy' ? .25 + Math.random() * .3 : g === 'quiet' ? 9 : 1 + Math.random(); G.gv = 1; if (g !== 'quiet') { const f = 110 + Math.random() * 130; tone(f, f * (1.4 + Math.random()), .16, .3 * bl, 'triangle', 0, 600); tone(f * 1.5, f * .8, .18, .25 * bl, 'triangle', .13, 600); } } G.gv = Math.max(0, (G.gv || 0) - dt * 3); v = G.gv * Math.sin(T * 60) * .5; }
    strip.push(v * bl); if (strip.length > 150) strip.shift(); if (bz && bl > .35 && !has(st, bz)) { if (st.P <= 0) { tired(); G.tool = 'look'; return; } G.hold[bz] += dt; if (G.hold[bz] > 2.6) { got(exam(st, bz)); if (bz === 'heart') later(3, () => { if (G.ph === 'exam' && G.tool === 'steth' && !G.told) { G.told = 1; msg('胸の反対がわで<b>息の音</b>、おなかで<b>おなかの音</b>も聞けます。', ''); } }); } }
  }
  function drawFX(x) { for (const f of FXS) { const k = 1 - f.t / f.d; x.globalAlpha = clamp(k * 1.6, 0, 1); x.fillStyle = f.c; x.save(); x.translate(f.X, f.Y); if (f.k === 'heart') { x.fillStyle = '#ec6a6f'; const s = f.s * .5; x.scale(s * .28, s * .28); x.beginPath(); x.moveTo(0, 8); x.bezierCurveTo(-18, -5, -9, -17, 0, -7); x.bezierCurveTo(9, -17, 18, -5, 0, 8); x.fill(); } else if (f.k === 'petal') { x.rotate(f.r + f.t * 2); ell(x, 0, 0, f.s, f.s * .55); x.fill(); } else { x.rotate(f.r + f.t * 3); x.beginPath(); for (let i = 0; i < 8; i++) { const a = i * TAU / 8, r = i % 2 ? f.s * .4 : f.s * 1.2; x.lineTo(Math.cos(a) * r, Math.sin(a) * r); } x.fill(); } x.restore(); } x.globalAlpha = 1; }
  function rr(x, X, Y, w, h, r) { x.beginPath(); x.moveTo(X + r, Y); x.arcTo(X + w, Y, X + w, Y + h, r); x.arcTo(X + w, Y + h, X, Y + h, r); x.arcTo(X, Y + h, X, Y, r); x.arcTo(X, Y, X + w, Y, r); x.closePath(); }
  function wrap(x, s, w) { const L = []; let a = ''; for (const ch of s) { if (x.measureText(a + ch).width > w && !'、。」ー！？っゃゅょ'.includes(ch)) { L.push(a); a = ch; } else a += ch; } if (a) L.push(a); return L; }
  function draw() {
    const x = cx0; x.setTransform(DP, 0, 0, DP, 0, 0); x.clearRect(0, 0, W, HH); const st = G.st;
    if (G.ph === 'lobby') {
      x.drawImage(bg('lobby'), 0, 0, W, HH); const u = Math.min(W / 343, HH / 343), by = HH * .665 - 4 * u, wide = W > 600; const pos = wide ? [[.24, by, .72], [.50, by, .72], [.76, by, .72], [.36, HH * .93, .78], [.67, HH * .95, .74]] : [[.19, by, .60], [.50, by, .62], [.81, by, .60], [.27, HH * .93, .62], [.80, HH * .965, .60]];
      LOB.forEach((q, i) => { const [a, Y, s] = pos[i]; const hop = i === Math.floor(T / 1.7) % 5 && !RM ? Math.max(0, Math.sin((T / 1.7 % 1) * Math.PI * 2)) : 0; soft(x, W * a, Y + 1, 66 * s * u, 9 * s * u, 'rgba(40,20,8,.5)'); x.save(); x.translate(W * a, Y - hop * (i === 3 ? 1.5 : 7) * u); x.scale(s * u, s * u * (1 + hop * .03)); const p = poseOf(q, T + i * 1.3, { f: 0, sick: 0, happy: false }); p.look = Math.sin(T * .6 + i * 2) * .8; drawAnimal(x, q, p); x.restore(); }); drawFX(x); return;
    }
    if (G.ph === 'home' || G.ph === 'end') { drawHome(x, st); drawFX(x); return; }
    x.save(); const zoom = G.tool === 'steth' || G.ph === 'care' ? 1.12 : 1; G.cam += ((RM ? 1 : zoom) - G.cam) * .08; x.translate(FAC.X, FAC.Y - 70 * VS); x.scale(G.cam, G.cam); x.translate(-FAC.X, -(FAC.Y - 70 * VS)); x.drawImage(bg('exam'), 0, 0, W, HH);
    const ent = G.ph === 'come' ? sm(G.t / .8) : 1, ox = W > 600 ? W * .26 : W * .20; G.mood += ((G.ph === 'care' ? .5 : 0) - G.mood) * .05; x.save(); x.translate(lerp(-70 * VS, ox, ent), FAC.Y + (W > 600 ? -6 : 12) * VS + Math.abs(Math.sin(ent * 9)) * -4 * (ent < 1 ? 1 : 0)); x.scale(VS * (W > 600 ? 1.12 : .94), VS * (W > 600 ? 1.12 : .94)); owner(x, st.owner, G.mood, T, !!G.say && G.say.t < G.say.d - 2); x.restore();
    table(x, FAC.X, FAC.Y, W > 600 ? 190 * VS : W * .52);
    // 動物
    let ax = FAC.X, ay = FAC.Y, sq = 1; if (G.ph === 'come') { const k = clamp((G.t - .45) / .95, 0, 1), e = sm(k); ax = lerp(W + 90 * VS, FAC.X, e); ay = FAC.Y - Math.sin(e * Math.PI) * 60 * VS + (1 - e) * 60 * VS; if (k > .93) sq = 1 - Math.sin((k - .93) / .07 * Math.PI) * .07; }
    const cf = G.calmFx, p = poseOf(st, T, { hurt: G.hurt, sick: G.ph === 'care' ? 1 - G.care.p : 1, f: cf && cf.ok ? 0 : undefined }); if (G.hurt > .02 && !RM) p.shake += G.hurt; G.pose = p; soft(x, ax + 8 * VS, FAC.Y + 2 * VS, 78 * VS, 13 * VS, `rgba(50,40,30,${.5 * ent})`); x.save(); x.translate(ax, ay); x.scale(VS / sq, VS * sq); drawAnimal(x, st, p);
    if (cf && cf.how === 'towel') { const k = sm(cf.t * 3) * (1 - sm((cf.t - 1.7) * 2)); x.globalAlpha = k; x.fillStyle = lin(x, -70, 0, 70, 0, ['#fbe3d0', '#f0bfa3', '#d99a7c']); x.beginPath(); x.moveTo(-74, 4); x.bezierCurveTo(-80, -60, -46, -84, 0, -70); x.bezierCurveTo(46, -84, 80, -60, 74, 4); x.fill(); x.strokeStyle = 'rgba(150,80,56,.4)'; x.lineWidth = 2; for (const s of [-1, 1]) { x.beginPath(); x.moveTo(s * 50, 2); x.quadraticCurveTo(s * 38, -30, s * 10, -66); x.stroke(); } x.globalAlpha = 1; } if (cf && cf.how === 'pet') { const s = spotAt(st, st.sp === 'turtle' ? 'belly' : 'eye', p); at(x, s[0] - 6 + Math.sin(cf.t * 7) * 14, s[1] - 26, .2, 1, 1, () => finger(x, 0, 0)); } x.restore();
    if (G.ph === 'exam') { const A = AN[st.sp]; if (G.tool === 'look') for (const id of ['ear', 'eye', 'mouth', 'foot', 'belly']) { if (!A.exams.includes(id)) continue; const s = spotAt(st, id, p), X = FAC.X + s[0] * VS, Y = FAC.Y + s[1] * VS, dn = has(st, id), k = .5 + .5 * Math.sin(T * 4 + s[0]); if (dn) { x.fillStyle = 'rgba(255,255,255,.85)'; ell(x, X, Y, 7, 7); x.fill(); x.strokeStyle = '#2e8b6d'; x.lineWidth = 2; x.beginPath(); x.moveTo(X - 3, Y); x.lineTo(X - .5, Y + 3); x.lineTo(X + 3.5, Y - 3); x.stroke(); } else { soft(x, X, Y, 20 + k * 4, 20 + k * 4, 'rgba(255,226,110,.75)'); x.strokeStyle = 'rgba(255,255,255,.98)'; x.lineWidth = 2.6; ell(x, X, Y, 9 + k * 2.5, 9 + k * 2.5); x.stroke(); x.strokeStyle = 'rgba(190,110,20,.95)'; x.lineWidth = 1.2; ell(x, X, Y, 11 + k * 2.5, 11 + k * 2.5); x.stroke(); } } if (G.tool === 'steth') drawSteth(x, st, p); }
    if (G.ph === 'care' && G.care.step === 'do') drawCare(x, st, p); x.restore();
    if (G.ph === 'exam' && G.tool === 'steth') drawStrip(x, st);
    if (cf && cf.how === 'wait') { x.fillStyle = `rgba(30,50,70,${.28 * Math.sin(clamp(cf.t / 2.2, 0, 1) * Math.PI)})`; x.fillRect(0, 0, W, HH); }
    if (G.lens) { const k = sm(G.lens.t * 5) * (1 - sm((G.lens.t - 3.8) * 3)), r = clamp(HH * .20, 56, 92); x.save(); x.translate(r + 12, HH * .33); x.scale(r / 62 * k, r / 62 * k); x.fillStyle = 'rgba(40,24,10,.3)'; ell(x, 4, 7, 64, 64); x.fill(); lens(x, st, G.lens.id, G.lens.code, G.lens.t); x.restore(); }
    if (G.xray > 0 && XR) { const k = sm((5.5 - G.xray) * 3) * sm(G.xray * 3), s = Math.min(W, HH) * .78; x.fillStyle = `rgba(6,14,22,${.72 * k})`; x.fillRect(0, 0, W, HH); x.save(); x.globalAlpha = k; x.translate(W / 2, HH * .555); x.fillStyle = '#d7e6ea'; rr(x, -s / 2 - 8, -s / 2 - 8, s + 16, s + 16, 8); x.fill(); x.drawImage(XR, -s / 2, -s / 2, s, s); const ly = ((5.5 - G.xray) * .9 % 1.6) * s - s / 2; if (ly < s / 2) { x.fillStyle = 'rgba(190,240,255,.16)'; x.fillRect(-s / 2, ly, s, 5); } x.restore(); }
    if (G.meter) { const m = G.meter, k = sm(m.t * 5) * (1 - sm((m.t - 2.4) * 3)); x.save(); x.globalAlpha = k; const w = 118, h = 46, X = FAC.X - w / 2, Y = FAC.Y - 8 - h + 26 * VS; x.fillStyle = 'rgba(20,34,36,.35)'; rr(x, X + 3, Y + 5, w, h, 10); x.fill(); x.fillStyle = lin(x, 0, Y, 0, Y + h, ['#f6faf8', '#c9d8d4']); rr(x, X, Y, w, h, 10); x.fill(); x.fillStyle = '#cfe0b4'; rr(x, X + 8, Y + 8, w - 16, h - 16, 5); x.fill(); x.fillStyle = '#22361c'; x.font = `800 21px ${FONT}`; x.textAlign = 'center'; const roll = m.t < .7 ? m.v.replace(/\d/g, () => Math.random() * 10 | 0) : m.v; x.fillText(roll, X + w / 2, Y + 31); x.restore(); }
    hud(x, st); bubble(x); if (G.flash > 0) { x.fillStyle = `rgba(255,255,255,${G.flash * .8})`; x.fillRect(0, 0, W, HH); } drawFX(x);
  }
  function hud(x, st) {
    const w = Math.min(190, W * .50), X = 10, Y = 10; G.ps = G.ps === undefined ? st.P : G.ps + (st.P - G.ps) * .12; x.fillStyle = 'rgba(40,28,20,.72)'; rr(x, X, Y, w, 30, 15); x.fill(); x.fillStyle = '#fff'; x.font = `800 12.5px ${FONT}`; x.textAlign = 'left'; x.fillText('がまん', X + 11, Y + 19.5); const bx = X + 54, bw = w - 66; x.fillStyle = 'rgba(255,255,255,.25)'; rr(x, bx, Y + 10, bw, 10, 5); x.fill(); const v = clamp(G.ps / 100, 0, 1), c = G.ps >= K.CALM ? '#7ed6a5' : G.ps > 28 ? '#f6c451' : '#f0806a'; if (v > .03) { x.fillStyle = c; rr(x, bx, Y + 10, Math.max(10, bw * v), 10, 5); x.fill(); } x.fillStyle = '#fff'; x.fillRect(bx + bw * K.CALM / 100 - .8, Y + 8, 1.6, 14);
    x.fillStyle = 'rgba(40,28,20,.72)'; const s = `${st.name}  ${G.idx + 1}/${G.q.length}`; x.font = `800 12.5px ${FONT}`; const tw = x.measureText(s).width + 22; rr(x, W - tw - 10, Y, tw, 30, 15); x.fill(); x.fillStyle = '#fff'; x.fillText(s, W - tw + 1, Y + 19.5);
  }
  function bubble(x) { const s = G.say; if (!s || G.lens || G.xray > 0 || G.ph === 'care') return; const k = sm(s.t * 5) * (1 - sm((s.t - s.d + .3) * 4)), fs = W > 600 ? 16 : 12.5; x.save(); x.globalAlpha = k; x.font = `700 ${fs}px ${FONT}`; const mw = W > 600 ? 230 : Math.min(W * .40, 142), L = wrap(x, s.tx, mw), h = L.length * fs * 1.45 + 16, w = Math.max(...L.map(q => x.measureText(q).width)) + 22, X = 10, Y = 46; x.fillStyle = 'rgba(60,40,20,.22)'; rr(x, X + 2, Y + 4, w, h, 13); x.fill(); x.fillStyle = '#fffdf7'; rr(x, X, Y, w, h, 13); x.fill(); x.beginPath(); x.moveTo(X + 34, Y + h - 1); x.lineTo(X + 46, Y + h + 11); x.lineTo(X + 54, Y + h - 1); x.fill(); x.fillStyle = '#3a2a20'; x.textAlign = 'left'; L.forEach((q, i) => x.fillText(q, X + 11, Y + 8 + fs * 1.45 * (i + .74))); x.restore(); }
  function drawSteth(x, st, p) {
    for (const z of ['heart', 'lung', 'gut']) { if (!AN[st.sp].exams.includes(z)) continue; const s = spotAt(st, z, p), X = FAC.X + s[0] * VS, Y = FAC.Y + s[1] * VS, dn = has(st, z), on = G.zone === z && G.zl > .3; x.setLineDash([4, 4]); x.lineDashOffset = -T * 12; x.lineWidth = 2.4; x.strokeStyle = dn ? 'rgba(46,139,109,.9)' : 'rgba(255,255,255,.95)'; ell(x, X, Y, 21 * VS, 21 * VS); x.stroke(); x.setLineDash([]); if (on) { const c = z === 'heart' ? [236, 90, 96] : z === 'lung' ? [90, 170, 220] : [224, 160, 60], q = z === 'heart' ? beat : z === 'lung' ? Math.sin(brP * Math.PI) : (G.gv || 0); for (let i = 1; i < 4; i++) { x.strokeStyle = rgb(c, .5 * q / i); x.lineWidth = 3; ell(x, X, Y, (18 + i * 10 * (1.2 - q * .3)) * VS, (18 + i * 10 * (1.2 - q * .3)) * VS); x.stroke(); } if (!dn) { x.strokeStyle = rgb(c); x.lineWidth = 5; x.beginPath(); x.arc(X, Y, 27 * VS, -Math.PI / 2, -Math.PI / 2 + TAU * clamp(G.hold[z] / 2.6, 0, 1)); x.stroke(); } } }
    const s = G.steth, sw = Math.sin(T * 2) * 3; x.lineCap = 'round'; for (const [w, c] of [[8 * VS, 'rgba(20,20,30,.25)'], [6.5 * VS, '#27424e'], [2 * VS, 'rgba(180,220,230,.6)']]) { x.strokeStyle = c; x.lineWidth = w; x.beginPath(); x.moveTo(W * .86, HH + 20); x.bezierCurveTo(W * .98 + sw, HH * .74, s.x + 70 * VS, s.y + 66 * VS, s.x + 15 * VS, s.y + 11 * VS); x.stroke(); } soft(x, s.x + 3, s.y + 6, 20 * VS, 18 * VS, 'rgba(20,14,10,.45)'); x.fillStyle = lin(x, s.x - 14 * VS, s.y - 14 * VS, s.x + 14 * VS, s.y + 14 * VS, ['#fbfeff', '#9fb4bb', '#e2edf0', '#6f868e']); const k = 1 + (G.zone === 'heart' ? beat * .05 : 0); ell(x, s.x, s.y, 14 * VS * k, 14 * VS * k); x.fill(); x.fillStyle = '#e4ecec'; ell(x, s.x, s.y, 9 * VS, 9 * VS); x.fill(); x.strokeStyle = '#7f979f'; x.lineWidth = 1.4; x.stroke();
  }
  function drawStrip(x, st) { const h = 44, Y = HH - h - 8, w = W - 20; x.fillStyle = 'rgba(14,30,34,.86)'; rr(x, 10, Y, w, h, 11); x.fill(); const z = G.zone, on = z && G.zl > .3; x.strokeStyle = z === 'heart' ? '#ff8d8d' : z === 'lung' ? '#8fd2f2' : '#f2c66e'; x.lineWidth = 2; x.beginPath(); const gw = w - 112; for (let i = 0; i < strip.length; i++) { const X = 20 + i / 150 * gw, V = Y + h / 2 + 4 - strip[i] * 22; i ? x.lineTo(X, V) : x.moveTo(X, V); } x.stroke(); x.fillStyle = '#fff'; x.textAlign = 'right'; if (on && z === 'heart' && G.hold.heart > .8) { x.font = `800 19px ${FONT}`; x.fillText(String(Math.round(hrNow(st))), W - 54, Y + 28); x.font = `700 12px ${FONT}`; x.fillText('回／分', W - 18, Y + 28); } else { x.font = `800 13px ${FONT}`; x.fillText(on ? { heart: '心ぞうの音', lung: '息の音', gut: 'おなかの音' }[z] : '輪に当てよう', W - 20, Y + 27); } }
  function toolArt(x, k, t) { const S = '#8fa3aa'; x.lineCap = 'round'; if (k === 'cotton') { x.strokeStyle = '#d9b98a'; x.lineWidth = 5; x.beginPath(); x.moveTo(0, 0); x.lineTo(46, 44); x.stroke(); for (let i = 0; i < 9; i++) { x.fillStyle = i % 2 ? '#fff' : '#eef1f4'; ell(x, Math.cos(i) * 6, Math.sin(i * 1.7) * 6, 9, 8); x.fill(); } } else if (k === 'brush' || k === 'hairbrush') { x.strokeStyle = k === 'brush' ? '#3f8fa8' : '#a9713f'; x.lineWidth = k === 'brush' ? 7 : 11; x.beginPath(); x.moveTo(12, 8); x.lineTo(56, 40); x.stroke(); x.fillStyle = k === 'brush' ? '#3f8fa8' : '#c78c54'; rr(x, -18, -10, 38, 13, 6); x.fill(); x.strokeStyle = '#f4f4ee'; x.lineWidth = 2; for (let i = 0; i < 9; i++) { x.beginPath(); x.moveTo(-15 + i * 4, 3); x.lineTo(-15 + i * 4, 12); x.stroke(); } } else if (k === 'tweezers' || k === 'clipper') { x.strokeStyle = S; x.lineWidth = 5; const o = 5 + 4 * Math.abs(Math.sin(t * 5)); for (const s of [-1, 1]) { x.beginPath(); x.moveTo(0, s * o * .5); x.quadraticCurveTo(24, s * 14 + 8, 54, 34 + s * 4); x.stroke(); } x.strokeStyle = 'rgba(255,255,255,.7)'; x.lineWidth = 1.5; x.beginPath(); x.moveTo(4, -o * .5); x.quadraticCurveTo(24, -7, 50, 28); x.stroke(); } else if (k === 'file') { x.save(); x.rotate(.7); x.fillStyle = lin(x, 0, -6, 0, 6, ['#eef4f5', S]); rr(x, -8, -6, 50, 12, 4); x.fill(); x.fillStyle = '#c86a4c'; rr(x, 40, -8, 30, 16, 6); x.fill(); x.restore(); } else if (k === 'scope') { x.strokeStyle = '#2b3b44'; x.lineWidth = 8; x.beginPath(); x.moveTo(0, 0); x.bezierCurveTo(26, 14, 20, 44, 66, 48); x.stroke(); soft(x, -6, -4, 24, 24, 'rgba(255,250,200,.95)'); x.fillStyle = '#fff'; ell(x, 0, 0, 3, 3); x.fill(); } else if (k === 'lamp') { soft(x, 0, 6, 74, 62, 'rgba(255,190,90,.60)'); x.fillStyle = lin(x, -20, -44, 20, -14, ['#e98a62', '#a8482c']); x.beginPath(); x.moveTo(-9, -46); x.lineTo(9, -46); x.quadraticCurveTo(26, -32, 27, -16); x.lineTo(-27, -16); x.quadraticCurveTo(-26, -32, -9, -46); x.fill(); x.fillStyle = '#fff3c0'; ell(x, 0, -14, 14, 8); x.fill(); } else if (k === 'bowl') { x.fillStyle = '#7fbf6b'; for (let i = 0; i < 9; i++) { ell(x, -14 + i * 3.6, -8 - (i % 3) * 3, 8, 3, i); x.fill(); } x.fillStyle = lin(x, -24, 0, 24, 18, ['#fff', '#7fa8c4']); x.beginPath(); x.moveTo(-26, -6); x.lineTo(26, -6); x.quadraticCurveTo(22, 18, 0, 18); x.quadraticCurveTo(-22, 18, -26, -6); x.fill(); } else if (k === 'cool') { soft(x, 0, 0, 56, 46, 'rgba(150,220,250,.65)'); x.fillStyle = 'rgba(214,242,252,.95)'; x.beginPath(); x.moveTo(-20, -12); x.quadraticCurveTo(0, -20, 20, -12); x.quadraticCurveTo(26, 4, 18, 16); x.quadraticCurveTo(0, 20, -18, 16); x.quadraticCurveTo(-26, 2, -20, -12); x.fill(); x.strokeStyle = '#6fb4d2'; x.lineWidth = 1.6; x.stroke(); } else { x.fillStyle = lin(x, -30, -16, 30, 20, ['#fbe3d0', '#dfa384']); x.beginPath(); x.moveTo(-32, -12); x.quadraticCurveTo(0, -22, 32, -10); x.quadraticCurveTo(38, 10, 26, 18); x.quadraticCurveTo(0, 12, -28, 20); x.quadraticCurveTo(-38, 4, -32, -12); x.fill(); x.strokeStyle = 'rgba(160,90,60,.5)'; x.lineWidth = 1.5; x.stroke(); } }
  function drawCare(x, st, p) { const c = G.care, s = spotAt(st, st.c.care.at, p), X = FAC.X + s[0] * VS, Y = FAC.Y + s[1] * VS, k = .5 + .5 * Math.sin(T * 5); soft(x, X, Y, (38 + k * 5) * VS, (38 + k * 5) * VS, 'rgba(255,232,130,.55)'); x.strokeStyle = 'rgba(255,255,255,.55)'; x.lineWidth = 7; ell(x, X, Y, 33 * VS, 33 * VS); x.stroke(); x.strokeStyle = '#2f9e78'; x.lineWidth = 7; x.lineCap = 'round'; x.beginPath(); x.arc(X, Y, 33 * VS, -Math.PI / 2, -Math.PI / 2 + TAU * c.p); x.stroke(); let tx = c.x, ty = c.y; if (!c.on && c.p < .03) { const q = T * 1.6; tx = X + Math.cos(q) * 16 * VS; ty = Y + Math.sin(q * 2) * 9 * VS; x.globalAlpha = .75; } at(x, tx, ty, Math.sin(T * 9) * .04 * (c.on ? 1 : 0), VS * .95, undefined, () => toolArt(x, st.c.care.tool, T)); x.globalAlpha = 1; }
  // 元気になって、おうちへ帰る場面。よろこび方は動物ごとにちがう
  function drawHome(x, st) {
    x.drawImage(bg('garden'), 0, 0, W, HH); const u = Math.min(W / 343, HH / 330), t = G.t, all = G.ph === 'end';
    if (all) { const n = G.q.length; G.q.forEach((q, i) => { const X = W * (n < 4 ? [.23, .53, .82][i] : [.14, .38, .63, .86][i]), Y = HH * (i % 2 ? .93 : .86), s = (n < 4 ? .66 : .56) * u; joy(x, q, X, Y, s, T + i * 1.1); }); return; }
    const oX = W * (W > 600 ? .30 : .20); soft(x, oX, HH * .955, 46 * u, 8 * u, 'rgba(40,50,20,.4)'); x.save(); x.translate(oX, HH * .90); x.scale(u * .98, u * .98); x.fillStyle = '#54607a'; x.beginPath(); x.moveTo(-34, 0); x.lineTo(-30, 60); x.lineTo(30, 60); x.lineTo(34, 0); x.fill(); owner(x, st.owner, 1, t, false, true); x.restore();
    const go = 0; joy(x, st, W * (W > 600 ? .60 : .64) + go, HH * .90, (W > 600 ? 1.0 : .92) * u, t);
  }
  function joy(x, st, X, Y, s, t) {
    if (st.sp === 'turtle' && W <= 600) { s *= .84; X = Math.min(X, W - 172 * s); }
    const sp = st.sp, p = poseOf(st, t, { happy: true, sick: 0 }); let dx = 0, dy = 0, rot = 0, sq = 1; const amp = RM ? .3 : 1;
    if (sp === 'dog') { const k = (t * 1.9) % 1; dy = Math.sin(k * Math.PI) * 34 * amp; dx = Math.sin(t * 1.4) * 22 * amp; rot = Math.sin(t * 1.9 * Math.PI) * .07 * amp; sq = k < .12 ? .90 + k * .8 : 1; } if (sp === 'cat') { dx = Math.sin(t * 1.5) * 24 * amp; rot = Math.sin(t * 1.5) * .09 * amp; dy = Math.abs(Math.sin(t * 6)) * 4 * amp; } if (sp === 'rabbit') { const k = (t % 1.5) / 1.5, a = clamp(k / .55, 0, 1); dy = Math.sin(a * Math.PI) * 74 * amp; rot = Math.sin(a * TAU) * .42 * amp; sq = k > .55 && k < .7 ? .88 + (k - .55) * .8 : 1; } if (sp === 'turtle') { dx = Math.sin(t * .8) * 16 * amp; dy = Math.abs(Math.sin(t * 4.5)) * 3; rot = Math.sin(t * 4.5) * .025; } if (sp === 'bird') { dx = Math.sin(t * 2.1) * 10 * amp; dy = Math.abs(Math.sin(t * 5)) * 7 * amp; }
    soft(x, X + dx * s + 5 * s, Y + 1, 74 * s * (1 - dy / 190), 11 * s * (1 - dy / 190), `rgba(36,50,16,${.5 - dy / 300})`); x.save(); x.translate(X + dx * s, Y - (sp === 'bird' ? 0 : dy * s)); x.scale(s / sq, s * sq); if (rot) { const c = sp === 'turtle' ? -40 : -80; x.translate(0, c); x.rotate(rot); x.translate(0, -c); } if (sp === 'bird') p.lean = dx * .3; drawAnimal(x, st, p); if (sp === 'bird' && !RM) { for (let i = 0; i < 3; i++) { const k = (t * .7 + i / 3) % 1; x.globalAlpha = Math.sin(k * Math.PI); x.fillStyle = '#c8553c'; const nx = 62 + k * 40 + i * 8, ny = -128 - k * 46 + Math.sin(k * 8 + i) * 6; ell(x, nx, ny, 5, 3.8, -.3); x.fill(); x.fillRect(nx + 3.4, ny - 19, 2, 19); } x.globalAlpha = 1; } x.restore();
  }

  // ---- さわる操作 ----
  let ptr = null; const xy = e => { const r = cv0.getBoundingClientRect(), X = (e.clientX - r.left) / r.width * W, Y = (e.clientY - r.top) / r.height * HH; const cY = FAC.Y - 70 * VS; return [FAC.X + (X - FAC.X) / G.cam, cY + (Y - cY) / G.cam, X, Y]; };
  cv0.addEventListener('pointerdown', e => {
    audio(); const [X, Y] = xy(e); if (G.ph === 'lobby') { start(); return; } if (G.xray > .3 && G.xray < 5) { G.xray = .3; return; } const st = G.st; if (!st) return;
    if (G.ph === 'exam') { if (G.tool === 'steth') { ptr = e.pointerId; try { cv0.setPointerCapture(ptr); } catch (er) {} G.steth.x = X; G.steth.y = Y; return; } let b = null, bd = 30 * Math.max(1, VS); for (const id of ['ear', 'eye', 'mouth', 'foot', 'belly']) { if (!AN[st.sp].exams.includes(id)) continue; const s = spotAt(st, id, G.pose), d = Math.hypot(X - FAC.X - s[0] * VS, Y - FAC.Y - s[1] * VS); if (d < bd) { bd = d; b = id; } } if (b) lookAt(b); }
    if (G.ph === 'care' && G.care.step === 'do') { ptr = e.pointerId; try { cv0.setPointerCapture(ptr); } catch (er) {} Object.assign(G.care, { on: true, x: X, y: Y, lt: performance.now() }); }
    if (G.ph === 'home') { burst(X, Y, 8, 'heart'); SE.cry(st.sp); }
  });
  cv0.addEventListener('pointermove', e => { if (ptr !== e.pointerId) return; const [X, Y] = xy(e); if (G.ph === 'exam' && G.tool === 'steth') { G.steth.x = X; G.steth.y = Y; } if (G.ph === 'care' && G.care.on) { const c = G.care, n = performance.now(), d = Math.max(8, n - c.lt); c.v = lerp(c.v || 0, Math.hypot(X - c.x, Y - c.y) / d * 1000, .3); c.lt = n; c.x = X; c.y = Y; } });
  const up = e => { if (ptr === e.pointerId) { ptr = null; if (G.care) G.care.on = false; } }; cv0.addEventListener('pointerup', up); cv0.addEventListener('pointercancel', up);
  $('jsPanel').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || b.disabled) return; const d = b.dataset; if (d.lv !== undefined) { setLv(+d.lv); SE.tap(); } else if (d.tool) doTool(d.tool); else if (d.calm) doCalm(d.calm); else if (d.cand) decide(d.cand); else if (d.care) pickCare(d.care); else if (b.id === 'jsGo' || b.id === 'jsAgain') start(); else if (b.id === 'jsNext') next(); else if (b.id === 'jsLv') { G.ph = 'lobby'; G.st = null; msg('まちあい室に、みんなが待っています。'); panels(); } else if (b.id === 'tabNote') { G.sub = 'note'; SE.tap(); panels(); } else if (b.id === 'tabTool') { G.sub = 'tools'; SE.tap(); panels(); } });
  $('jsSnd').addEventListener('click', () => { snd = !snd; audio(); $('jsSnd').textContent = snd ? '🔊 音あり' : '🔇 音なし'; $('jsSnd').setAttribute('aria-pressed', snd); $('labSnd').textContent = $('jsSnd').textContent; if (snd) SE.clue(); }); $('labSnd').addEventListener('click', () => $('jsSnd').click());
  window.addEventListener('keydown', e => { if (mode !== 'game' || /INPUT|TEXTAREA|SELECT/.test((e.target || {}).tagName || '')) return; if (document.activeElement === cv0 && (e.key === 'Enter' || e.key === ' ')) { if (G.ph === 'lobby') { e.preventDefault(); start(); } else if (G.ph === 'care' && G.care.step === 'do') { e.preventDefault(); const s = spotAt(G.st, G.st.c.care.at, G.pose); Object.assign(G.care, { x: FAC.X + s[0] * VS, y: FAC.Y + s[1] * VS }); G.care.p = Math.min(1, G.care.p + .12); } else if (G.ph === 'exam') { e.preventDefault(); if (G.tool === 'steth') { const z = ['heart', 'lung', 'gut'].find(q => AN[G.st.sp].exams.includes(q) && !has(G.st, q)); if (z) { const s = spotAt(G.st, z, G.pose); G.steth.x = FAC.X + s[0] * VS; G.steth.y = FAC.Y + s[1] * VS; } } else { const z = ['ear', 'eye', 'mouth', 'foot', 'belly'].find(q => AN[G.st.sp].exams.includes(q) && !has(G.st, q)); if (z) lookAt(z); } } } });
  // =====================================================================
  // 7) 実験：体の重さと、心ぞうの速さ（両対数グラフ）
  // =====================================================================
  const lc = $('labCv'), lx = lc.getContext('2d'); let LW = 343, LH = 330; const SEL = { slots: ['mouse', 'dog', 'elephant'], kg: 30, cur: 'dog', n: [0, 0, 0, 0], ph: [0, 0, 0, 0], bt: [0, 0, 0, 0], race: 0 };
  const labA = id => LAB.find(a => a.id === id), mid = a => Math.sqrt(a.lo * a.hi);
  function lsize() { LW = lc.clientWidth || 343; LH = lc.clientHeight || 420; lc.width = LW * DP; lc.height = LH * DP; }
  const gx = kg => 46 + (Math.log10(kg) + 2) / 6 * (LW - 60), gB = () => LH - 178, gy = b => 22 + (3 - Math.log10(b)) / 1.8 * (gB() - 22);
  function heartArt(x, X, Y, s, b, c) { x.save(); x.translate(X, Y); x.scale(s * (1 + b * .16), s * (1 + b * .12)); x.rotate(.12); x.strokeStyle = '#5b86b4'; x.lineWidth = 9; x.lineCap = 'round'; x.beginPath(); x.moveTo(-13, -18); x.lineTo(-15, -36); x.stroke(); x.strokeStyle = '#d0504e'; x.lineWidth = 10; x.beginPath(); x.moveTo(0, -18); x.bezierCurveTo(-2, -46, 26, -44, 24, -24); x.stroke(); const g = x.createRadialGradient(-10, -10, 3, 0, 4, 42); g.addColorStop(0, '#f58f86'); g.addColorStop(.5, c || '#d5423f'); g.addColorStop(1, '#841f28'); x.fillStyle = g; x.beginPath(); x.moveTo(4, 38); x.bezierCurveTo(-26, 22, -36, -2, -26, -18); x.bezierCurveTo(-16, -30, -2, -24, 2, -18); x.bezierCurveTo(12, -28, 30, -22, 31, -6); x.bezierCurveTo(32, 14, 20, 30, 4, 38); x.fill(); x.strokeStyle = 'rgba(255,214,150,.55)'; x.lineWidth = 2; x.beginPath(); x.moveTo(3, -16); x.bezierCurveTo(6, 2, 0, 14, 6, 30); x.moveTo(5, 2); x.quadraticCurveTo(14, 6, 18, 16); x.stroke(); x.fillStyle = 'rgba(255,255,255,.5)'; ell(x, -15, -11, 4, 8, .5); x.fill(); x.restore(); }
  function lstep(dt) { const r = SEL.slots.map(id => mid(labA(id))); r.push(predict(SEL.kg)); for (let i = 0; i < 4; i++) { const cnt = SEL.race > 0 || SEL.race === 0; SEL.ph[i] += dt * r[i] / 60; if (SEL.ph[i] >= 1) { const k = Math.floor(SEL.ph[i]); SEL.ph[i] -= k; SEL.bt[i] = 1; if (SEL.race > 0) SEL.n[i] += k; const me = i === 3 ? SEL.cur === 'x' : SEL.cur === SEL.slots[i]; if (me) thump(60 / r[i], .7, clamp(1.9 - .28 * (Math.log10(i === 3 ? SEL.kg : labA(SEL.slots[i]).kg) + 1.5), .6, 2)); } SEL.bt[i] = Math.max(0, SEL.bt[i] - dt * Math.max(4, r[i] / 60 * 3)); } if (SEL.race > 0) { SEL.race = Math.max(0, SEL.race - dt); if (SEL.race === 0) { $('labRace').disabled = false; $('labMsg').innerHTML = `10秒で、${SEL.slots.map((id, i) => `${labA(id).nm} <b>${SEL.n[i]}回</b>`).join('・')}・なぞの動物 <b>${SEL.n[3]}回</b>。`; } } }
  function ldraw() {
    const x = lx; x.setTransform(DP, 0, 0, DP, 0, 0); x.fillStyle = '#fffaf0'; x.fillRect(0, 0, LW, LH); const b = gB(); x.font = `600 11.5px ${FONT}`; x.lineWidth = 1; for (const [k, s] of [[.01, '10g'], [.1, '100g'], [1, '1kg'], [10, '10kg'], [100, '100kg'], [1000, '1t'], [10000, '10t']]) { x.strokeStyle = 'rgba(120,90,60,.18)'; x.beginPath(); x.moveTo(gx(k), 22); x.lineTo(gx(k), b); x.stroke(); x.fillStyle = '#6b5a48'; x.textAlign = 'center'; x.fillText(s, Math.min(gx(k), LW - 14), b + 15); } for (const v of [20, 50, 100, 200, 500, 1000]) { x.strokeStyle = 'rgba(120,90,60,.18)'; x.beginPath(); x.moveTo(46, gy(v)); x.lineTo(LW - 14, gy(v)); x.stroke(); x.textAlign = 'right'; x.fillStyle = '#6b5a48'; x.fillText(v, 41, gy(v) + 4); } x.textAlign = 'left'; x.fillText('心拍（回／分）', 6, 13); x.textAlign = 'right'; x.fillText('体の重さ →', LW - 14, b + 30);
    x.strokeStyle = '#2f7d86'; x.lineWidth = 2.4; x.setLineDash([7, 5]); x.beginPath(); x.moveTo(gx(.012), gy(predict(.012))); x.lineTo(gx(9000), gy(predict(9000))); x.stroke(); x.setLineDash([]);
    LAB.forEach((a, i) => { const X = gx(a.kg), on = SEL.slots.includes(a.id), cur = SEL.cur === a.id; x.strokeStyle = on ? '#c8453f' : '#a08a74'; x.lineWidth = 9; x.lineCap = 'round'; x.beginPath(); x.moveTo(X, gy(a.lo)); x.lineTo(X, gy(a.hi)); x.stroke(); if (cur) { x.strokeStyle = 'rgba(200,69,63,.35)'; x.lineWidth = 17; x.stroke(); } x.fillStyle = on ? '#a52e2b' : '#5d4c3c'; x.font = `800 12px ${FONT}`; const side = a.id === 'guinea' ? -1 : a.id === 'sheep' || a.id === 'hamster' ? 1 : 0; if (side) { x.textAlign = side < 0 ? 'right' : 'left'; x.fillText(a.nm, X + side * 9, gy(Math.sqrt(a.lo * a.hi)) + (side < 0 ? 12 : a.id === 'hamster' ? -14 : -2)); return; } const below = ['cat', 'dog', 'horse', 'hamster'].includes(a.id); x.textAlign = a.id === 'elephant' ? 'right' : a.id === 'horse' ? 'right' : 'center'; x.fillText(a.nm, a.id === 'elephant' ? X + 14 : a.id === 'horse' ? X - 2 : X, below ? gy(a.lo) + 21 : gy(a.hi) - 11); });
    const mX = gx(SEL.kg), mY = gy(predict(SEL.kg)); x.fillStyle = '#fff'; x.strokeStyle = '#7b4fa0'; x.lineWidth = 3.5; ell(x, mX, mY, 9 + SEL.bt[3] * 3, 9 + SEL.bt[3] * 3); x.fill(); x.stroke(); x.fillStyle = '#7b4fa0'; x.font = `800 12px ${FONT}`; x.textAlign = 'center'; x.fillText('？', mX, mY + 4.3);
    const cw = LW / 4, hy = LH - 84; for (let i = 0; i < 4; i++) { const a = i < 3 ? labA(SEL.slots[i]) : { nm: 'なぞの動物', kg: SEL.kg, id: 'x' }, X = cw * (i + .5), r = i < 3 ? mid(a) : predict(SEL.kg), s = lerp(.42, .98, clamp((Math.log10(a.kg) + 1.6) / 5.2, 0, 1)) * Math.min(1.1, cw / 84); if (SEL.cur === a.id) { x.fillStyle = 'rgba(200,69,63,.10)'; rr(x, X - cw / 2 + 3, LH - 140, cw - 6, 136, 12); x.fill(); } soft(x, X, hy + 40 * s, 30 * s, 6, 'rgba(80,30,20,.35)'); heartArt(x, X, hy, s, SEL.bt[i], i === 3 ? '#9a4fb0' : undefined); x.fillStyle = '#3c2c22'; x.textAlign = 'center'; x.font = `800 12px ${FONT}`; x.fillText(a.nm, X, LH - 30); x.font = `700 12px ${FONT}`; x.fillText(SEL.race > 0 ? `${SEL.n[i]}回` : `約${Math.round(r)}回/分`, X, LH - 13); }
    if (SEL.race > 0) { x.fillStyle = '#c8453f'; x.font = `800 15px ${FONT}`; x.textAlign = 'right'; x.fillText(`のこり ${SEL.race.toFixed(1)}秒`, LW - 14, 17); }
  }
  function lsync() { const kg = 10 ** (+$('labKg').value); SEL.kg = kg; $('labKgV').textContent = kg < 1 ? `${Math.round(kg * 1000)} g` : kg < 1000 ? `${kg < 10 ? kg.toFixed(1) : Math.round(kg)} kg` : `${(kg / 1000).toFixed(1)} t`; $('labOut').innerHTML = `このグラフの線で読むと、心拍は <b>1分に 約${Math.round(predict(kg))}回</b>。`; }
  $('labKg').addEventListener('input', () => { lsync(); SEL.cur = 'x'; }); $('labRace').addEventListener('click', () => { audio(); SEL.n = [0, 0, 0, 0]; SEL.ph = [0, 0, 0, 0]; SEL.race = 10; $('labRace').disabled = true; $('labMsg').textContent = '10秒で、何回うつかな？ 心ぞうを見てみよう。'; });
  lc.addEventListener('click', e => { audio(); const r = lc.getBoundingClientRect(), X = e.clientX - r.left, Y = e.clientY - r.top; if (Y > LH - 150) { const i = clamp(Math.floor(X / (LW / 4)), 0, 3); SEL.cur = i === 3 ? 'x' : SEL.slots[i]; return; } let b = null, bd = 34; for (const a of LAB) { const d = Math.hypot(X - gx(a.kg), (Y - gy(mid(a))) * .6); if (d < bd) { bd = d; b = a; } } if (b) { if (!SEL.slots.includes(b.id)) { SEL.rr = ((SEL.rr === undefined ? 0 : SEL.rr) + 1) % 3; SEL.slots[SEL.rr] = b.id; SEL.ph[SEL.rr] = 0; } SEL.cur = b.id; $('labMsg').innerHTML = `<b>${b.nm}</b>：1分に ${b.lo}〜${b.hi}回。グラフの線の位置は、だいたい体の重さで決まっています。`; } });
  function setMode(m) { mode = m; $('boxGame').hidden = m !== 'game'; $('boxLab').hidden = m !== 'lab'; for (const [id, k] of [['mGame', 'game'], ['mLab', 'lab']]) { $(id).classList.toggle('on', m === k); $(id).setAttribute('aria-pressed', m === k); } if (m === 'lab') { lsize(); lsync(); ldraw(); } else { size(); draw(); } }
  $('mGame').addEventListener('click', () => setMode('game')); $('mLab').addEventListener('click', () => setMode('lab'));

  // ---- くり返し ----
  let last = 0, slow = 0; function loop(t) { if (!vis || document.hidden) { running = false; return; } const dt = clamp((t - last) / 1000, 0, .05); last = t; if (mode === 'game') { step(dt); draw(); } else { lstep(dt); ldraw(); } requestAnimationFrame(loop); }
  const wake = () => { if (!running && vis && !document.hidden) { running = true; last = performance.now(); requestAnimationFrame(loop); } };
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => { es.forEach(e => { e.target._v = e.isIntersecting; }); vis = [cv0, lc].some(c => c._v); wake(); }, { rootMargin: '80px' }); io.observe(cv0); io.observe(lc); } document.addEventListener('visibilitychange', wake);
  let rz = 0, lw0 = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { if (cv0.clientWidth === lw0 && mode === 'game') return; lw0 = cv0.clientWidth; mode === 'game' ? size() : lsize(); }, 150); });
  const shareText = () => (G.ph === 'end' ? `獣医師シミュレーター（${LV[G.lv].name}）で、${G.q.length}ひきをしんさつして平均${G.avg}点！` : `獣医師シミュレーターで、カルテを${seen.size}まい集めた！`) + ' 動物は話せないから、手がかりで推理。 #シミュラボ', url = 'https://shimulabo.com/sims/juui-san/';
  $('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText()) + '&url=' + encodeURIComponent(url), '_blank', 'noopener')); $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + ' ' + url); $('copyBtn').textContent = 'コピーしました'; } catch (e) { $('copyBtn').textContent = 'コピーできませんでした'; } setTimeout(() => $('copyBtn').textContent = '結果をコピー', 1800); });
  size(); lw0 = cv0.clientWidth; setLv(G.lv); album(); panels(); lsync(); draw(); requestAnimationFrame(t => { last = t; loop(t); });
  window.__t = { _lens(x, st, id, code) { lens(x, st, id, code, 1); }, _xr: makeXray, K, D, sim, newCase, rng, exam, fit, points, hrNow, predict, FIT, G, SEL, setMode, start, doTool, lookAt, doCalm, decide, pickCare, next, heal, AN, CD,
    // むずかしさ lv・動物 sp・病気 c を決めて、しんさつを始める
    go(lv, cs) { setLv(lv); start(7); G.q = cs.map((c, i) => newCase(lv, rng(i * 13 + 5), CD[c].sp, c)); G.idx = 0; enter(); return G.q.length; },
    pt(id) { const s = spotAt(G.st, id, G.pose), cY = FAC.Y - 70 * VS; const r = cv0.getBoundingClientRect(); return [(FAC.X + (s[0] * VS) * G.cam) / W, (cY + (FAC.Y + s[1] * VS - cY) * G.cam) / HH]; },
    get s() { const st = G.st; return { ph: G.ph, idx: G.idx, lv: G.lv, sp: st && st.sp, cond: st && st.c.id, P: st && st.P, hr: st && Math.round(hrNow(st)), clues: st && st.clues.map(c => c.id + ':' + c.code), mood: st && st.mood, pts: G.pts, tool: G.tool, zone: G.zone, zl: G.zl, care: G.care && +G.care.p.toFixed(2), seen: seen.size, msg: $('jsMsg').textContent }; } };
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
    for s, _, _ in REL:
        assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンクのページがありません: {s}"
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a_}</dd>" for q, a_ in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    js = JS.replace("__DATA__", json.dumps(DATA, ensure_ascii=False, separators=(",", ":")))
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
    <p class="js-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
  </div>
{body}
  <p class="js-note" style="margin:0 0 20px">{esc(NOTE)}</p>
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
