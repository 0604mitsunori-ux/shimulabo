# -*- coding: utf-8 -*-
"""ハングルを組み立てるシミュレーター（2026-12-22・リクエスト「韓国」）
   sims/hangul-tsukuru/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_hangul_tsukuru.py
   1枚のキャンバスで4つの場面：① くっつける（部品→文字） ② 名前（ひらがな→ハングル） ③ 口の形（横の断面） ④ 屋台通り（看板を読むゲーム）
   実験：部品の数 → 作れる文字の数（19×21×28＝11,172）と、Unicode の番号の式。
   TAB = 国立国語院「外来語表記法」表4 をそのまま写したもの（語頭／語中・語末）。のばす音・っ・ん は 第3章第6節。
   OFF = 同じ規則の例と、国立国語院の用例にある地名など。ページを開くたびに変換と照合する。
   文字の形は、フォントを使わず、線の座標（C0・V0・H0）から組み立てて描く。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "hangul-tsukuru"
NAME = "ハングルを組み立てるシミュレーター"
CAT = "学生・勉強"
REQ = "韓国"   # 読者のリクエスト（原文のまま）
TITLE = "ハングルを組み立てるシミュレーター｜自分の名前をハングルに！しくみと読み方が指で分かる無料ゲーム｜シミュラボ"
DESC = ("ハングルは「部品を組み立てる文字」。子音・母音・パッチムのブロックを指でくっつけると、文字が組み上がります。"
        "ひらがなの名前を、韓国の外来語表記法のきまりどおりにハングルへ変換して画像で保存。口の形から文字が生まれたひみつ、"
        "夜の屋台通りで看板を読む3段階のゲーム、19×21×28で11,172文字になる実験つき。無料・登録なし。")
OG_T = "ハングルを\n組み立てよう"
OG_D = "部品をくっつけると、文字になる。自分の名前をハングルに変えて、夜の屋台通りの看板を読もう。"
H1 = "ハングルを組み立てる<br>シミュレーター"
LEAD = ("韓国のことを知りたい人へ、まず文字から作りました。ハングルは、形をまる暗記する文字ではなく、部品を組み立てる文字です。"
        "くっつけて、名前を作って、夜の屋台通りの看板を読んでみよう。")

# ---------- データ ----------
TAB = [
    ["あ い う え お", "아 이 우 에 오", "아 이 우 에 오"],
    ["か き く け こ", "가 기 구 게 고", "카 키 쿠 케 코"],
    ["さ し す せ そ", "사 시 스 세 소", "사 시 스 세 소"],
    ["た ち つ て と", "다 지 쓰 데 도", "타 치 쓰 테 토"],
    ["な に ぬ ね の", "나 니 누 네 노", "나 니 누 네 노"],
    ["は ひ ふ へ ほ", "하 히 후 헤 호", "하 히 후 헤 호"],
    ["ま み む め も", "마 미 무 메 모", "마 미 무 메 모"],
    ["や い ゆ え よ", "야 이 유 에 요", "야 이 유 에 요"],
    ["ら り る れ ろ", "라 리 루 레 로", "라 리 루 레 로"],
    ["わ ゐ う ゑ を", "와 이 우 에 오", "와 이 우 에 오"],
    ["が ぎ ぐ げ ご", "가 기 구 게 고", "가 기 구 게 고"],
    ["ざ じ ず ぜ ぞ", "자 지 즈 제 조", "자 지 즈 제 조"],
    ["だ ぢ づ で ど", "다 지 즈 데 도", "다 지 즈 데 도"],
    ["ば び ぶ べ ぼ", "바 비 부 베 보", "바 비 부 베 보"],
    ["ぱ ぴ ぷ ぺ ぽ", "파 피 푸 페 포", "파 피 푸 페 포"],
    ["きゃ きゅ きょ", "갸 규 교", "캬 큐 쿄"],
    ["ぎゃ ぎゅ ぎょ", "갸 규 교", "갸 규 교"],
    ["しゃ しゅ しょ", "샤 슈 쇼", "샤 슈 쇼"],
    ["じゃ じゅ じょ", "자 주 조", "자 주 조"],
    ["ちゃ ちゅ ちょ", "자 주 조", "차 추 초"],
    ["にゃ にゅ にょ", "냐 뉴 뇨", "냐 뉴 뇨"],
    ["ひゃ ひゅ ひょ", "햐 휴 효", "햐 휴 효"],
    ["びゃ びゅ びょ", "뱌 뷰 뵤", "뱌 뷰 뵤"],
    ["ぴゃ ぴゅ ぴょ", "퍄 퓨 표", "퍄 퓨 표"],
    ["みゃ みゅ みょ", "먀 뮤 묘", "먀 뮤 묘"],
    ["りゃ りゅ りょ", "랴 류 료", "랴 류 료"],
]
OFF = [["さっぽろ", "삿포로"], ["とっとり", "돗토리"], ["よっかいち", "욧카이치"], ["きゅうしゅう", "규슈"], ["にいがた", "니가타"], ["とうきょう", "도쿄"], ["おおさか", "오사카"], ["きょうと", "교토"],
       ["あいづわかまつ", "아이즈와카마쓰"], ["はちおうじ", "하치오지"], ["にほんばし", "니혼바시"], ["にっこう", "닛코"], ["いちのせき", "이치노세키"], ["ぎんざ", "긴자"], ["うつのみや", "우쓰노미야"], ["いわみざわ", "이와미자와"],
       ["あんじょう", "안조"], ["こうべ", "고베"], ["しんじゅく", "신주쿠"], ["まつうら", "마쓰우라"], ["せっつ", "셋쓰"], ["せんだい", "센다이"], ["じょうえつ", "조에쓰"], ["きたきゅうしゅう", "기타큐슈"], ["べっぷ", "벳푸"], ["いいづか", "이즈카"],
       ["へいあん", "헤이안"], ["とうほく", "도호쿠"], ["おおいた", "오이타"], ["くっちゃん", "굿찬"], ["こうち", "고치"], ["いといがわ", "이토이가와"]]
_F = """김치|キム,チ|白菜などの つけもの
만두|マン,ドゥ|ぎょうざの なかま
국수|クク,ス|めん料理
호떡|ホッ,トク|中に砂糖が入った 焼き菓子
냉면|ネン,ミョン|つめたい めん
파전|パ,ジョン|ねぎを焼いた チヂミ
잡채|チャプ,チェ|春雨と野菜の いためもの
라면|ラ,ミョン|即席の ラーメン
김밥|キム,パプ|のりまき
순대|スン,デ|春雨などを つめた 腸づめ
어묵|オ,ムク|魚の すり身
떡국|トッ,クク|うすいおもちの スープ
국밥|クッ,パプ|スープに ごはんを入れた料理
튀김|ティ,ギム|天ぷら・あげもの
군밤|クン,バム|焼きぐり
식혜|シッ,ケ|お米の あまい飲み物
떡볶이|トッ,ポッ,キ|おもちの いためもの
불고기|プル,ゴ,ギ|味をつけた うす切りの焼肉
비빔밥|ビ,ビム,パプ|まぜごはん
삼계탕|サム,ゲ,タン|鶏を まるごと煮たスープ
붕어빵|プン,オ,パン|ふなの形の 焼き菓子
계란빵|ケ,ラン,パン|卵の パン
팥빙수|パッ,ピン,ス|あずきの かき氷
군고구마|クン,ゴ,グ,マ|焼きいも"""
FOOD = [dict(w=w, p=p.split(","), k=p.replace(",", ""), jp=j) for w, p, j in (l.split("|") for l in _F.split("\n"))]
assert all(len(f["w"]) == len(f["p"]) for f in FOOD)
MAGIC = [dict(w=w, jp=j, k=k, fx=f) for w, j, k, f in (("비", "雨", "ピ", "rain"), ("달", "月", "タル", "moon"), ("별", "星", "ピョル", "star"), ("산", "山", "サン", "mount"), ("눈", "雪", "ヌン", "snow"),
         ("공", "ボール", "コン", "ball"), ("불", "あかり", "プル", "lamp"), ("새", "鳥", "セ", "bird"), ("꽃", "花", "コッ", "petal"), ("해", "太陽", "ヘ", "sun"))]
# むずかしさ（このページの設定）：k=看板の数, n=注文の数, sec=1つの時間, pool=出てくる品の数, mixr=にた看板のまざり方
LV = [dict(id="e", n1="やさしい", d="3つから・時間なし", k=3, n=8, sec=0, pool=8, hint=99, teach=1, mixr=1),
      dict(id="n", n1="ふつう", d="4つから・10秒", k=4, n=12, sec=10, pool=16, hint=3, teach=0, mixr=3.5),
      dict(id="h", n1="むずかしい", d="6つから・7秒", k=6, n=12, sec=7, pool=24, hint=1, teach=0, mixr=.6),
      dict(id="r", n1="ふくしゅう", d="苦手な文字が多い", k=4, n=8, sec=0, pool=24, hint=99, teach=1, mixr=.6)]
MOUTH = [
    dict(k="g", n="舌の おく", d="舌のおくが、上あごのおくの やわらかい所につきます。横から見たその形が <b lang=\"ko\">ㄱ</b> です。", s=[dict(j="ㄱ", air=.15), dict(j="ㅋ", air=1, d="ㄱ と同じ口で、息を強く出す音。線を1本たして <b lang=\"ko\">ㅋ</b>。")]),
    dict(k="n", n="舌の 先", d="舌の先が、上の歯のすぐ後ろの 歯ぐきにつきます。その形が <b lang=\"ko\">ㄴ</b> です。", s=[dict(j="ㄴ", air=.1), dict(j="ㄷ", air=.2, d="ㄴ と同じ所で、少し強い音。線を1本たして <b lang=\"ko\">ㄷ</b>。"), dict(j="ㅌ", air=1, d="ㄷ よりも、息を強く出す音。もう1本たして <b lang=\"ko\">ㅌ</b>。")]),
    dict(k="m", n="くちびる", d="上と下のくちびるが、ぴったり閉じます。その口の形が <b lang=\"ko\">ㅁ</b> です。", s=[dict(j="ㅁ", air=.1), dict(j="ㅂ", air=.2, d="ㅁ と同じ くちびるの音。線をたして <b lang=\"ko\">ㅂ</b>。"), dict(j="ㅍ", air=1, d="ㅂ よりも、息を強く出す音。さらに線をたして <b lang=\"ko\">ㅍ</b>。")]),
    dict(k="s", n="歯", d="息が、歯のところを すりぬけます。歯の形が <b lang=\"ko\">ㅅ</b> です。", s=[dict(j="ㅅ", air=.3), dict(j="ㅈ", air=.25, d="ㅅ のなかま。上に線を1本のせて <b lang=\"ko\">ㅈ</b>。"), dict(j="ㅊ", air=1, d="ㅈ よりも、息を強く出す音。もう1本たして <b lang=\"ko\">ㅊ</b>。")]),
    dict(k="o", n="のど", d="のどの形が、まるい <b lang=\"ko\">ㅇ</b> です。文字の始まりにつくと音はなく、パッチムになると「ン（グ）」の音になります。", s=[dict(j="ㅇ", air=0), dict(j="ㅎ", air=.8, d="のどから息を出す音。ㅇ の上に線をたして <b lang=\"ko\">ㅎ</b>。")]),
]
SND = {**dict(zip("ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ", "g n d r m b s – j ch k t p h".split())), **dict(zip("ㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ", "a ya eo yeo o yo u yu eu i".split()))}
N_ALL = 19 * 21 * (27 + 1)
assert N_ALL == 11172 == 0xD7A3 - 0xAC00 + 1

NOTE = (f"このシミュレーターは、「{REQ}」というひとことのリクエストから作りました。文字のしくみと名前の変換は、韓国の国立国語院の資料とUnicodeの規格で確かめています。"
        "かなの読みは、似た音で書いた めやすです。韓国語の音を、かなで正確に書くことはできません。")
FAQ = [
    ("ハングルは、どうやって読むのですか？",
     "1つの文字の中の部品を、左上から順に読みます。たとえば「한」は、ㅎ（h）・ㅏ（a）・ㄴ（n）で「ハン」。はじめが子音、次が母音、下に部品があれば、それがパッチム（最後の子音）です。"),
    ("自分の名前は、ハングルでどう書きますか？",
     "ひらがなの音を、韓国の「外来語表記法」の表にあわせて書きかえます。たとえば「さくら」は 사쿠라、「たかはし」は 다카하시、「ゆうた」は 유타 です。このページの「名前」で、部品が組み上がるようすも見られます。"),
    ("同じ「か」なのに、가 と 카 の2つがあるのは、なぜですか？",
     "表では、ことばの始まりと、とちゅう・終わりで、書き方が分かれています。始まりの「か」は 가、とちゅうの「か」は 카 です。だから「かなか」は 가나카 になります。"),
    ("「ん」「っ」や、のばす音は、どう書きますか？",
     "「ん」は前の文字の下に ㄴ、「っ」は前の文字の下に ㅅ をつけます。のばす音は書きません。「とうきょう」は 도쿄、「さっぽろ」は 삿포로 です。"),
    ("ハングルは、全部で何文字ありますか？",
     f"部品のほうは、基本の24個を覚えれば始められます。今の韓国語で組める文字は、最初の子音19×母音21×（パッチム27＋なし1）で {N_ALL:,}文字です。全部を覚える必要はなく、部品と組み立て方が分かれば読めます。"),
    ("韓国語の声が出ません。",
     "声は、使っている端末に入っている韓国語の読み上げ機能を使っています。入っていない端末では、声は出ません。そのときは、かなの読みで遊べます。"),
    ("入れた名前は、どこかに送られますか？",
     "送られません。変換も画像作りも、使っている端末の中だけで行います。入れた名前は保存もしません。ゲームの記録だけが、端末のブラウザの中にのこります。"),
]
REL = [("sekai-jisa", "🕰️", "世界の時差・いま何時？"), ("kaigai-shukujitsu", "🗓️", "海外の祝日カレンダー"), ("sekai-kion", "🌡️", "世界の都市、いま何度？"),
       ("sekai-isshu", "✈️", "世界一周シミュレーター"), ("tango-kioku", "🧠", "単語記憶テスト"), ("oto-gassei", "🎵", "音をつくる 倍音と音色"), ("ryouri-kumiawase", "🍳", "料理の組み合わせ")]


def ko(s): return f'<span lang="ko">{s}</span>'


def tab_html():
    rows = ""
    for k, a, b in TAB:
        rows += f"<tr><th>{k.replace(' ', '・')}</th><td lang=\"ko\">{a}</td><td lang=\"ko\">{b if a != b else '（同じ）'}</td></tr>"
    return f'<div class="tbl-scroll"><table><thead><tr><th>ひらがな</th><th>ことばの始まり</th><th>とちゅう・終わり</th></tr></thead><tbody>{rows}</tbody></table></div>'


def food_html():
    return '<div class="tbl-scroll"><table><thead><tr><th>看板</th><th>読み（めやす）</th><th>どんな食べ物</th></tr></thead><tbody>' + "".join(
        f"<tr><td lang=\"ko\"><b>{f['w']}</b></td><td>{f['k']}</td><td>{f['jp'].replace(' ', '')}</td></tr>" for f in FOOD) + "</tbody></table></div>"


ARTICLE = f"""
<h2>答え：ハングルは「子音＋母音＋（パッチム）」を1文字に組み立てる</h2>
<p>ハングルの1文字は、ローマ字の何文字かを、四角の中にまとめたような作りです。「{ko('한')}」なら、{ko('ㅎ')}（h）と {ko('ㅏ')}（a）と {ko('ㄴ')}（n）。横にならべず、上と下、左と右に組みます。</p>
<ul>
<li><b>子音</b>：文字の左か上。はじめの音です。</li>
<li><b>母音</b>：たて長の母音（{ko('ㅏ ㅓ ㅣ')} など）は子音の<b>右</b>、横長の母音（{ko('ㅗ ㅜ ㅡ')} など）は子音の<b>下</b>に置きます。</li>
<li><b>パッチム</b>：文字のいちばん下につく、最後の子音です。ない文字もあります。</li>
</ul>
<p>はじめに覚えるのは、子音14個と母音10個の、あわせて<b>24個</b>。{ko('ㄲ')} や {ko('ㅐ')} のような部品は、この24個を組み合わせた形です。</p>

<h2>あそび方</h2>
<ol>
<li><b>くっつける</b>：光っている部品を、看板まで指で運びます。「{ko('달')}（月）」ができると、空に月がのぼります。お手本なしで作れると★2つ。</li>
<li><b>名前</b>：ひらがなで名前を入れると、部品が飛んで来て、ハングルに組み上がります。木の名札・はんこ・のれんの絵で保存できます。</li>
<li><b>口の形</b>：文字をえらぶと、その音を出すときの舌やくちびるが動きます。「画をたす」と、息の強い音に変わります。</li>
<li><b>屋台通り</b>：注文の品の看板をさがします。同じ看板を、ヒントなしで2回当てると「読める看板」になり、町が明るくなります。</li>
</ol>

<h2>名前をハングルにする きまり</h2>
<p>韓国には、外国のことばをハングルで書くための「外来語表記法」があります。日本語は、表4のとおりに書きます。気をつけるのは、次の4つです。</p>
<ol>
<li><b>始まりと、とちゅうで形がかわる音がある</b>：か行・た行・きゃ行・ちゃ行です。「かなか」の始まりの「か」は {ko('가')}、終わりの「か」は {ko('카')}。</li>
<li><b>「ん」は {ko('ㄴ')}</b> を、前の文字の下につける。</li>
<li><b>「っ」は {ko('ㅅ')}</b> を、前の文字の下につける。「さっぽろ」は {ko('삿포로')}。</li>
<li><b>のばす音は書かない</b>。「とうきょう」は {ko('도쿄')}、「おおさか」は {ko('오사카')}。</li>
</ol>
<p>名字と名前は、べつのことばとして、それぞれの始まりの形を使います。</p>
<h3>国立国語院の「日本語のかなとハングルの対照表」</h3>
{tab_html()}
<p id="nmChk"></p>
<p>作るときには、国立国語院の用例から、日本の人名や地名など729語を取り出して、同じ変換にかけました。718語が一致しました。のこりは、「日本」を {ko('일본')} と書くような昔からの言い方や、山・寺・川を訳している語、のばすかどうかの判断がちがう語でした。</p>
<h3>のばす音か、1つずつの音か</h3>
<p>「いのうえ」の「のう」は、のばす音ではなく「の・うえ」なので {ko('이노우에')} です。でも、ひらがなだけでは見分けられない名前もあります。このページは、よくある形から めやすで決めています。ちがうときは、名前の下のボタンで切りかえてください。</p>
<p>家族がふだん使っている書き方や、パスポートなどの正式な書類の書き方が決まっているときは、そちらが優先です。</p>

<h2>子音の形は、口の形から生まれた</h2>
<p>国立国語院は、もとになる5つの子音を、次の形をまねて作ったと説明しています。</p>
<div class="tbl-scroll"><table><thead><tr><th>文字</th><th>何の形？</th><th>線をたした なかま</th></tr></thead><tbody>
<tr><td lang="ko"><b>ㄱ</b></td><td>舌の背が、上あごのおくの やわらかい所につく形</td><td lang="ko">ㅋ</td></tr>
<tr><td lang="ko"><b>ㄴ</b></td><td>舌の先が、上の歯のすぐ後ろの 歯ぐきにつく形</td><td lang="ko">ㄷ → ㅌ</td></tr>
<tr><td lang="ko"><b>ㅁ</b></td><td>上下のくちびるが閉じた形</td><td lang="ko">ㅂ → ㅍ</td></tr>
<tr><td lang="ko"><b>ㅅ</b></td><td>歯の形</td><td lang="ko">ㅈ → ㅊ</td></tr>
<tr><td lang="ko"><b>ㅇ</b></td><td>のどの形</td><td lang="ko">ㅎ</td></tr>
</tbody></table></div>
<p>同じ場所で出す音は、にた形になっています。{ko('ㄱ')} に線を1本たすと、息を強く出す {ko('ㅋ')}。{ko('ㄱ')} を2つならべると、つまったようにかたく出す {ko('ㄲ')} です。形を見れば、音のなかまが分かります。</p>
<h3>作り方の説明書がのこっている文字</h3>
<p>この文字は、15世紀の王、世宗（セジョン）が作りました。ユネスコの資料によると、1443年にできあがり、1446年に「訓民正音」という本で広められました。本には、子音が5つの発音の場所をもとに作られていることを説明した章があります。この本は、ユネスコの「世界の記憶」に登録されています。</p>
<h3>母音は「天・地・人」</h3>
<p>母音のもとは、まるい空をあらわす点「・」、平らな地面の「{ko('ㅡ')}」、立っている人の「{ko('ㅣ')}」の3つです。人の右に点を置くと {ko('ㅏ')}、地面の上に置くと {ko('ㅗ')}。今は、点が短い線になっています。</p>

<h2>24個の部品から、なぜ11,172文字もできるの？</h2>
<p>かけ算だからです。最初の子音は、{ko('ㄲ')} などを入れて19個。母音は {ko('ㅐ')} や {ko('ㅘ')} も入れて21個。パッチムは、2つならんだ {ko('ㄳ')} なども入れて27個で、「なし」をたすと28通りです。</p>
<p><b>19 × 21 × 28 ＝ {N_ALL:,}</b></p>
<p>上の実験で、子音を14個から1個ふやしてみてください。文字は1つではなく、母音とパッチムの組み合わせの数だけ、まとめてふえます。</p>
<h3>コンピューターの文字の番号も、同じ順番</h3>
<p>世界の文字に番号をつける規格 Unicode では、{ko('가')} から {ko('힣')} まで、この順番のまま {N_ALL:,}文字がならんでいます。だから、番号は計算で出せます。</p>
<p><b>番号 ＝ 44,032 ＋（子音の番号 × 21 ＋ 母音の番号）× 28 ＋ パッチムの番号</b></p>
<p>番号は、どれも0から数えます。たとえば {ko('한')} は、子音 {ko('ㅎ')} が18番、母音 {ko('ㅏ')} が0番、パッチム {ko('ㄴ')} が4番。44,032 ＋（18×21＋0）×28＋4 ＝ <b>{44032 + 18 * 21 * 28 + 4:,}</b> です。</p>
<p id="lbV2"></p>

<h2>屋台通りに出てくる 24の看板</h2>
<p>どれも、辞書にのっている一般の料理や食べ物の名前です。韓国語では、文字どおりに1つずつ読んだ音と、つづけて読んだ音がちがうことがあります。たとえば {ko('국밥')} は、つづけて読むと {ko('[국빱]')} のように聞こえます。</p>
{food_html()}

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>かなの読みとローマ字は、近い音で書いためやすです。</li>
<li>口の絵は、舌やくちびるの位置を分かりやすくした模式図です。動きの速さと、息の粒の数は、このページの設定です。</li>
<li>文字の見た目は、線の太さや丸みを簡単にしています。手書きや本の文字とは、少しちがいます。</li>
<li>ゲームの時間や、看板の数は、遊びやすさで決めた設定です。</li>
<li>屋台の絵は、想像でかいた町です。実在の場所や店ではありません。</li>
</ul>

<h2>まとめ</h2>
<p>ハングルは、24個の部品と、組み立てる場所が分かれば、知らない文字でも読みはじめられます。まずは自分の名前。次に、好きな食べ物の看板。読める文字が1つふえるたびに、町の見え方が変わります。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "国立国語院（韓国）「외래어 표기법（外来語表記法）」文化体育観光部告示 第2017-14号 " + a("https://korean.go.kr/kornorms/regltn/regltnView.do?regltn_code=0003") + " （表4「日本語のかなとハングルの対照表」、第3章第6節＝「っ」は ㅅ、のばす音は書かない、第4章第2節＝日本の人名・地名）",
    "国立国語院「외래어 표기 용례（用例さがし）」 " + a("https://korean.go.kr/kornorms/example/exampleList.do?regltn_code=0003") + " （日本の人名・地名の公式の表記。変換の照合に使用）",
    "国立国語院「알고 싶은 한글：자음（子音）」 " + a("https://korean.go.kr/hangeul/principle/002.html") + " （もとの5つの子音がまねた形、線をたして作る しくみ）",
    "国立国語院「알고 싶은 한글：모음（母音）」 " + a("https://korean.go.kr/hangeul/principle/003.html") + " （天・地・人をあらわす3つの母音）",
    "国立国語院「알고 싶은 한글：한글의 구성（ハングルの構成）」 " + a("https://korean.go.kr/hangeul/principle/001.html") + " （最初の子音19・母音21・パッチム16＋11、基本の部品24）",
    "UNESCO Memory of the World Register, Nomination Form「Republic of Korea - Hunmin Chongum」 " + a("https://media.unesco.org/sites/default/files/webform/mow001/republic_of_korea_hunmin_chongum.pdf") + " （1443年に完成、1446年に刊行。子音は5つの発音の位置をもとに作られたと説明する章、母音を右か下に置くきまり）",
    "The Unicode Standard, Version 16.0, Chapter 3「Conjoining Jamo Behavior」 " + a("https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-3/") + " （19・21・28 と 11,172、番号の式）",
    "国立国語院「韓国語基礎辞典（日本語版）」 " + a("https://krdict.korean.go.kr/jpn/mainAction") + " （食べ物の名前と、달・별・비 などの意味）",
]

STAGE = r"""
<style>
.panel h2.hg-h{margin:28px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.hg-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fdf0dc;border:1.5px solid #e0a44c;border-radius:12px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.hg-req+.lead{margin-top:14px}
.hg-req b{color:#9c3a14;font-size:12.5px;white-space:nowrap}
.hg-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px}
.hg-note{font-size:13.5px;color:var(--ink);background:#fbf3e4;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7;overflow-wrap:anywhere}
#hgTabs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:5px;margin:0 0 9px}
#hgTabs button{border:0;border-radius:12px 12px 4px 4px;background:#efe2cc;color:#6a4726;font:inherit;font-weight:800;font-size:13px;line-height:1.25;padding:8px 2px;min-height:52px;cursor:pointer;border-bottom:4px solid #dcc7a2;white-space:nowrap}
#hgTabs button span{display:block;font-size:17px;line-height:1.2}
#hgTabs button.on{background:#1d4a50;color:#fff3d8;border-color:#e2542c}
#hgWrap{position:relative;border-radius:16px;overflow:hidden;background:#12222f}
#hgCv{display:block;width:100%;aspect-ratio:2/3;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent;touch-action:manipulation;outline-offset:-3px}
@media (min-width:700px){#hgCv{aspect-ratio:16/10}}
#hgSnd{position:absolute;right:8px;top:8px;border:0;border-radius:999px;background:rgba(14,20,26,.74);color:#fff;font:inherit;font-weight:800;font-size:12px;padding:0 12px;min-height:36px;cursor:pointer}
.k-kuchi #hgSnd{top:auto;bottom:8px}
#hgGo{position:absolute;left:50%;top:76%;transform:translate(-50%,-50%);border:3px solid #fff0d0;border-radius:999px;background:#d2461f;color:#fff;font:inherit;font-weight:800;font-size:19px;padding:0 24px;min-height:62px;white-space:nowrap;cursor:pointer;box-shadow:0 6px 0 #7c2009,0 14px 24px rgba(10,4,0,.5)}
@media (min-width:700px){#hgGo{top:86%}.k-yatai #hgGo{top:68%}}
.k-yatai #hgGo{top:70%}
#hgGo:active{transform:translate(-50%,-44%);box-shadow:0 2px 0 #7c2009}
#hgHint{font-size:14.5px;font-weight:800;margin:10px 0 8px;line-height:1.65;min-height:3.3em;color:var(--ink)}
#hgHint b{color:#a8330f}
.hg-row{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:8px 0}
.hg-row.t3{grid-template-columns:repeat(3,minmax(0,1fr))}
.hg-b,.hg-row button{border:0;border-radius:13px;min-height:50px;font:inherit;font-weight:800;font-size:14.5px;padding:7px 8px;cursor:pointer;background:#f0e2cb;color:#5b3512;line-height:1.3;touch-action:manipulation}
.hg-b.main,.hg-row button.main{background:#d2461f;color:#fff;box-shadow:0 4px 0 #7c2009}
.hg-row button.main:active{transform:translateY(3px);box-shadow:0 1px 0 #7c2009}
.hg-row button.wide{grid-column:1/-1}
.hg-row button:disabled{opacity:.45;cursor:default;box-shadow:none}
.hg-chips{display:grid;grid-template-columns:repeat(auto-fill,minmax(68px,1fr));gap:6px;margin:8px 0}
.hg-chips button{border:1.5px solid #dcc9ab;background:#fffaf0;border-radius:12px;padding:6px 2px;font:inherit;font-size:14px;font-weight:800;cursor:pointer;color:var(--ink);min-height:50px;line-height:1.25}
.hg-chips button small{display:block;font-size:11px;color:#b1741a;font-weight:800}
.hg-chips button.on{background:#ffe9c4;border-color:#d2461f}
.hg-chips.lv{grid-template-columns:repeat(2,minmax(0,1fr))}
@media (min-width:700px){.hg-chips.lv{grid-template-columns:repeat(4,minmax(0,1fr))}}
.hg-chips.ko button{font-size:25px}
.hg-chips.ko{grid-template-columns:repeat(5,minmax(0,1fr))}
.hg-chips button.good{background:#d9f0e4;border-color:#13877f}.hg-chips button.bad{background:#fbdcd2;border-color:#d2461f}
#kuWord{font-size:30px;font-weight:800;text-align:center;background:#fff6e0;border:1.5px solid #ecd2a4;border-radius:12px;padding:6px;margin:8px 0;overflow-wrap:anywhere}
.hg-in{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:8px 0}
.hg-in label{font-size:12.5px;font-weight:800;color:var(--ink-2)}
.hg-in input{display:block;width:100%;box-sizing:border-box;margin-top:3px;font:inherit;font-size:18px;font-weight:800;padding:10px 12px;border:1.5px solid #dcc09a;border-radius:12px;background:#fff;color:var(--ink)}
#nmOut{text-align:center;font-size:34px;line-height:1.35;margin:10px 0 4px;color:#8d2a10;overflow-wrap:anywhere}
.hg-sy{display:flex;flex-wrap:wrap;gap:7px;justify-content:center;margin:6px 0;padding:0;list-style:none}
.hg-sy li{background:#fffaf0;border:1px solid #e8d8bb;border-radius:11px;padding:6px 9px;text-align:center;min-width:52px;line-height:1.35}
.hg-sy span{display:block;font-size:12.5px;font-weight:800;color:var(--ink-2)}.hg-sy b{font-size:25px}
.hg-sy small{display:block;font-size:14px;font-weight:800}.hg-sy i{font-style:normal;margin:0 2px}.hg-sy .l{color:#c23d18}.hg-sy .v{color:#0e6d66}.hg-sy .t{color:#a56a08}
#nmWhy{display:flex;flex-wrap:wrap;gap:6px;padding:0;margin:8px 0;list-style:none}#nmWhy li{background:#eaf3f0;color:#0d4f4a;border-radius:9px;padding:5px 10px;font-size:12.5px;font-weight:800}
#nmLong button{display:block;width:100%;text-align:left;border:1.5px dashed #c99a55;background:#fffaf0;border-radius:11px;padding:9px 12px;font:inherit;font-size:13px;font-weight:700;margin:6px 0;cursor:pointer;color:var(--ink);line-height:1.5}
.hg-res{background:#fff7e8;border:1.5px solid #ecd2a4;border-radius:16px;padding:13px;margin:12px 0}.hg-res p{margin:4px 0;font-size:14px;line-height:1.7}
.hg-res .hg-big{font-size:23px;font-weight:800;color:#c77a0c}.hg-res .hg-b{width:100%;margin-top:8px}
.hg-bad{display:flex;flex-wrap:wrap;gap:7px;list-style:none;padding:0;margin:6px 0}.hg-bad li{background:#fff;border:1px solid #ecc9b8;border-radius:11px;padding:5px 11px;text-align:center;line-height:1.35}.hg-bad b{font-size:25px;color:#c23d18}.hg-bad small{display:block;font-size:12px;font-weight:700}
.hg-book{display:grid;grid-template-columns:repeat(auto-fill,minmax(88px,1fr));gap:7px;list-style:none;padding:0;margin:8px 0}
.hg-book li{background:#2a3a42;color:#9fb0b4;border-radius:9px;padding:7px 4px;text-align:center;line-height:1.35;border-bottom:4px solid #1a262c}.hg-book b{display:block;font-size:17px}.hg-book small{font-size:11.5px;font-weight:700}
.hg-book li.ok{background:linear-gradient(#fff6d8,#ffdf98);color:#5a2408;border-color:#d08a28;box-shadow:0 0 14px rgba(255,190,90,.55)}
.hg-tip{font-size:13px;color:var(--ink-2);line-height:1.7;margin:8px 0}
.hg-det summary{cursor:pointer;font-weight:800;font-size:14px;padding:11px 12px;background:#eaf3f0;border-radius:11px;color:#0d4f4a}
.hg-j{display:grid;grid-template-columns:repeat(auto-fill,minmax(54px,1fr));gap:5px;margin:8px 0;list-style:none;padding:0}.hg-j li{background:#fffaf0;border:1px solid #e8d8bb;border-radius:9px;text-align:center;padding:4px 0;line-height:1.3}.hg-j b{display:block;font-size:20px}.hg-j small{font-size:12px;font-weight:700;color:var(--ink-2)}
#hgLab{display:block;width:100%;aspect-ratio:3/4;border-radius:14px;background:#0d1c2a;cursor:pointer}
@media (min-width:700px){#hgLab{aspect-ratio:16/8}}
.hg-sl{margin:7px 0}.hg-sl label{display:flex;justify-content:space-between;font-weight:800;font-size:13.5px}.hg-sl input{width:100%;height:36px;accent-color:#d2461f}
#lbN{font-size:16px;font-weight:800;text-align:center;margin:10px 0 2px}#lbN b{font-size:29px;color:#c23d18}
#lbS{display:flex;gap:12px;align-items:center;background:#eaf3f0;border-radius:12px;padding:10px 13px;font-size:13.5px;line-height:1.7;min-height:88px;margin:8px 0;box-sizing:border-box}#lbS>b{font-size:50px;line-height:1;color:#0e5b55}
[lang=ko]{font-family:"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR","Noto Sans CJK KR",sans-serif}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:300px}.article td[lang=ko]{white-space:nowrap}
.article .seo-refs li{overflow-wrap:anywhere}.article h3{font-size:16px;margin:18px 0 6px}
[hidden]{display:none!important}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div id="hgTabs" role="tablist" aria-label="あそび">
      <button type="button" role="tab" data-m="kumi"><span aria-hidden="true">🧩</span>くっつける</button><button type="button" role="tab" data-m="name"><span aria-hidden="true">✍️</span>名前</button><button type="button" role="tab" data-m="kuchi"><span aria-hidden="true">👄</span>口の形</button><button type="button" role="tab" data-m="yatai"><span aria-hidden="true">🏮</span>屋台通り</button>
    </div>
    <div id="hgWrap">
      <canvas id="hgCv" tabindex="0"></canvas>
      <button type="button" id="hgGo" hidden></button>
      <button type="button" id="hgSnd" aria-pressed="false">🔇 音を出す</button>
    </div>
    <p id="hgHint" aria-live="polite"></p>

    <div id="p_kumi">
      <div id="kuWord" hidden></div>
      <div class="hg-row"><button type="button" id="kuNext" class="wide">つぎのことば ▶</button></div>
      <div class="hg-row t3"><button type="button" id="kuUndo">1つもどす</button><button type="button" id="kuClr">ぜんぶ消す</button><button type="button" id="kuSay" data-say>🔊 きく</button></div>
      <div class="hg-row"><button type="button" id="kuGh" class="wide" aria-pressed="true"></button></div>
      <div class="hg-chips" id="kuMi"></div>
    </div>

    <div id="p_name" hidden>
      <div class="hg-in"><label>みょうじ（なくてもOK）<input id="nmSei" maxlength="10" placeholder="やまだ" autocomplete="off" lang="ja"></label><label>なまえ<input id="nmMei" maxlength="10" value="さくら" autocomplete="off" lang="ja"></label></div>
      <div class="hg-row"><button type="button" id="nmGo" class="main wide">ハングルに組み立てる ▶</button></div>
      <p id="nmBad" class="hg-note" hidden></p>
      <div id="nmOut" aria-live="polite"></div>
      <ul class="hg-sy" id="nmTab"></ul>
      <ul id="nmWhy"></ul>
      <div id="nmLong"></div>
      <div class="hg-chips lv" id="nmSty" style="grid-template-columns:repeat(3,minmax(0,1fr))"><button type="button" data-s="0" class="on">木の名札</button><button type="button" data-s="1">はんこ</button><button type="button" data-s="2">のれん</button></div>
      <div class="hg-row"><button type="button" id="nmSay" data-say>🔊 きく</button><button type="button" id="nmSave">📷 画像で保存</button></div>
      <p class="hg-tip">ひらがな・カタカナで入れてください。名前は、どこにも送られず、保存もされません。</p>
    </div>

    <div id="p_kuchi" hidden>
      <div class="hg-chips ko" id="moBase"></div>
      <div class="hg-row"><button type="button" id="moPlus" class="main wide"></button><button type="button" id="moQ" class="wide"></button></div>
    </div>

    <div id="p_yatai" hidden>
      <div class="hg-row"><button type="button" id="mkGo" class="main wide"></button><button type="button" id="mkHint" class="wide"></button><button type="button" id="mkSay" data-say>🔊 注文をきく</button><button type="button" id="mkStop">やめる</button></div>
      <div class="hg-res" id="mkRes" hidden></div>
      <div class="hg-chips lv" id="mkLv" role="group" aria-label="むずかしさ"></div>
      <h2 class="hg-h">🏮 読める看板 <span id="mkCnt"></span></h2>
      <ul class="hg-book" id="mkBook"></ul>
    </div>
    <details class="hg-det"><summary>部品の読み方の表（こまったら開く）</summary>__JTAB__</details>
    <p class="hg-tip" id="hgVoice"></p>

    <h2 class="hg-h">🔬 実験：部品をふやすと、文字はいくつ作れる？</h2>
    <p class="hg-tip">点の1つ1つが、1つの文字です。部品の数を動かすと、作れる文字にあかりがともります。</p>
    <canvas id="hgLab" aria-label="11,172個の点。いまの部品の数で作れる文字の分だけ、あかりがともります"></canvas>
    <p id="lbN"></p>
    <div class="hg-chips" id="lbP" style="grid-template-columns:repeat(3,minmax(0,1fr))"><button type="button" data-p="14,10,0">基本の<br>24個だけ</button><button type="button" data-p="19,21,0">二重の<br>部品も</button><button type="button" data-p="19,21,27">パッチムも<br>ぜんぶ</button></div>
    <div class="hg-sl"><label for="lbC"><span>最初の子音</span><b id="lbCv"></b></label><input type="range" id="lbC" min="1" max="19" step="1" value="14"></div>
    <div class="hg-sl"><label for="lbV"><span>母音</span><b id="lbVv"></b></label><input type="range" id="lbV" min="1" max="21" step="1" value="10"></div>
    <div class="hg-sl"><label for="lbT"><span>パッチム（0＝つけない）</span><b id="lbTv"></b></label><input type="range" id="lbT" min="0" max="27" step="1" value="0"></div>
    <p class="hg-note" id="lbM"></p>
    <div id="lbS"></div>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
//BEGIN
(() => {
  'use strict';
  const TAB = __TAB__, OFFICIAL = __OFF__, FOOD = __FOOD__, MAGIC = __MAGIC__, LV = __LV__, MOUTH = __MOUTH__, SND = __SND__;
  const $ = id => document.getElementById(id), TAU = Math.PI * 2, PI = Math.PI;
  const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const back = t => { t = clamp(t, 0, 1); const c = 1.9; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  function mulb(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  let rnd = mulb((Date.now() & 0xffffff) + 11);
  const pick = a => a[rnd() * a.length | 0], shuf = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = rnd() * (i + 1) | 0; [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const mk = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.ceil(w)); c.height = Math.max(1, Math.ceil(h)); return c; };
  const lg = (g, x0, y0, x1, y1, ...c) => { const q = g.createLinearGradient(x0, y0, x1, y1); c.forEach((v, i) => q.addColorStop(i / (c.length - 1), v)); return q; };
  const rg = (g, x, y, r, ...c) => { const q = g.createRadialGradient(x, y, 0, x, y, r); c.forEach((v, i) => q.addColorStop(i / (c.length - 1), v)); return q; };
  const rr = (g, x, y, w, h, r) => { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
  const el = (g, x, y, a, b, r) => { g.beginPath(); g.ellipse(x, y, Math.max(0, a), Math.max(0, b === undefined ? a : b), r || 0, 0, TAU); };
  const FN = '"Hiragino Maru Gothic ProN","Hiragino Sans","BIZ UDPGothic","Yu Gothic UI","Meiryo",sans-serif';
  const txt = (g, s, x, y, sz, col, al, st) => { g.font = `800 ${sz}px ${FN}`; g.textAlign = al || 'center'; g.textBaseline = 'middle'; if (st) { g.lineJoin = 'round'; g.strokeStyle = st; g.lineWidth = sz * .28; g.strokeText(s, x, y); } g.fillStyle = col; g.fillText(s, x, y); };
  const hx = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
  const mix = (a, b, t) => { a = hx(a); b = hx(b); return '#' + [0, 1, 2].map(i => Math.round(lerp(a[i], b[i], t)).toString(16).padStart(2, '0')).join(''); };
  const GLOW = {}; function glow(col) { if (GLOW[col]) return GLOW[col]; const c = mk(128, 128), g = c.getContext('2d'), q = g.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, `rgba(${col},1)`); q.addColorStop(.25, `rgba(${col},.5)`); q.addColorStop(.6, `rgba(${col},.13)`); q.addColorStop(1, `rgba(${col},0)`); g.fillStyle = q; g.fillRect(0, 0, 128, 128); return GLOW[col] = c; }
  function light(g, x, y, r, col, a) { if (a <= .01) return; g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha = Math.min(1, a); g.drawImage(glow(col), x - r, y - r, r * 2, r * 2); g.restore(); }

  // ---------- 保存（端末の中だけ） ----------
  const KEY = 'simulab:hangul:v1'; let SV = { ok: {}, miss: {}, best: {}, mg: {}, qz: 0 };
  try { SV = Object.assign(SV, JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (e) {}
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(SV)); } catch (e) {} };

  // ---------- 部品（子音19・母音21・パッチム27）と、文字の番号の式 ----------
  const CHO = [...'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'], JUNG = [...'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'], JONG = ['', ...'ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ'];
  const compose = (l, v, t) => String.fromCharCode(0xAC00 + (l * 21 + v) * 28 + (t || 0));
  const decomp = ch => { const s = ch.charCodeAt(0) - 0xAC00; return s < 0 || s > 11171 ? null : { l: s / 588 | 0, v: (s % 588) / 28 | 0, t: s % 28 }; };
  // 11,172文字を全部、式で作って、ブラウザに入っている文字の分解（Unicode の NFD）と照らし合わせる
  function verify() { let ok = 0; const seen = new Set(); for (let l = 0; l < 19; l++) for (let v = 0; v < 21; v++) for (let t = 0; t < 28; t++) { const c = compose(l, v, t), n = c.normalize('NFD'); seen.add(c); if (n.length === (t ? 3 : 2) && n.charCodeAt(0) === 0x1100 + l && n.charCodeAt(1) === 0x1161 + v && (!t || n.charCodeAt(2) === 0x11A7 + t)) ok++; } return { ok, n: seen.size, first: compose(0, 0, 0), last: compose(18, 20, 27) }; }

  const DBL = { 'ㄲ': 'ㄱㄱ', 'ㄸ': 'ㄷㄷ', 'ㅃ': 'ㅂㅂ', 'ㅆ': 'ㅅㅅ', 'ㅉ': 'ㅈㅈ', 'ㄳ': 'ㄱㅅ', 'ㄵ': 'ㄴㅈ', 'ㄶ': 'ㄴㅎ', 'ㄺ': 'ㄹㄱ', 'ㄻ': 'ㄹㅁ', 'ㄼ': 'ㄹㅂ', 'ㄽ': 'ㄹㅅ', 'ㄾ': 'ㄹㅌ', 'ㄿ': 'ㄹㅍ', 'ㅀ': 'ㄹㅎ', 'ㅄ': 'ㅂㅅ' };
  const VMIX = { 'ㅘ': 'ㅗㅏ', 'ㅙ': 'ㅗㅐ', 'ㅚ': 'ㅗㅣ', 'ㅝ': 'ㅜㅓ', 'ㅞ': 'ㅜㅔ', 'ㅟ': 'ㅜㅣ', 'ㅢ': 'ㅡㅣ' }, VSUM = { 'ㅏㅣ': 'ㅐ', 'ㅑㅣ': 'ㅒ', 'ㅓㅣ': 'ㅔ', 'ㅕㅣ': 'ㅖ', 'ㅘㅣ': 'ㅙ', 'ㅝㅣ': 'ㅞ' };
  const CC = { r: 1 }, C0 = {   // 子音の線（0〜1の箱の中）。o は丸
    'ㄱ': [[[0, 0], [1, 0], [.93, 1]]], 'ㄴ': [[[0, 0], [0, 1], [1, 1]]], 'ㄷ': [[[1, 0], [0, 0], [0, 1], [1, 1]]], 'ㄹ': [[[0, 0], [1, 0], [1, .5], [0, .5], [0, 1], [1, 1]]], 'ㅁ': [[[0, 0], [1, 0], [1, 1], [0, 1], [0, 0], [.05, 0]]],
    'ㅂ': [[[0, 0], [0, 1], [1, 1], [1, 0]], [[0, .48], [1, .48]]], 'ㅅ': [[[.5, 0], [.46, .34], [.28, .72], [0, 1]], [[.49, .32], [.7, .7], [1, 1]]], 'ㅇ': [{ o: [.5, .5, .5] }], 'ㅈ': [[[.04, 0], [.96, 0]], [[.5, 0], [.45, .42], [.27, .76], [0, 1]], [[.48, .38], [.7, .74], [1, 1]]],
    'ㅊ': [[[.33, -.02], [.67, -.02]], [[.04, .25], [.96, .25]], [[.5, .25], [.45, .56], [.27, .82], [0, 1]], [[.48, .54], [.7, .8], [1, 1]]], 'ㅋ': [[[0, 0], [1, 0], [.93, 1]], [[0, .5], [.97, .47]]], 'ㅌ': [[[1, 0], [0, 0], [0, 1], [1, 1]], [[0, .5], [.94, .5]]], 'ㅍ': [[[0, 0], [1, 0]], [[0, 1], [1, 1]], [[.28, 0], [.28, 1]], [[.72, 0], [.72, 1]]], 'ㅎ': [[[.32, -.02], [.68, -.02]], [[.02, .24], [.98, .24]], { o: [.5, .73, .29] }]
  };
  const V0 = {   // 縦の母音
    'ㅏ': [[[.3, 0], [.3, 1]], [[.3, .47], [1, .47]]], 'ㅑ': [[[.3, 0], [.3, 1]], [[.3, .33], [1, .33]], [[.3, .62], [1, .62]]], 'ㅓ': [[[.8, 0], [.8, 1]], [[.05, .47], [.8, .47]]], 'ㅕ': [[[.8, 0], [.8, 1]], [[.05, .33], [.8, .33]], [[.05, .62], [.8, .62]]], 'ㅣ': [[[.6, 0], [.6, 1]]],
    'ㅐ': [[[.18, 0], [.18, 1]], [[.92, 0], [.92, 1]], [[.18, .47], [.92, .47]]], 'ㅒ': [[[.18, 0], [.18, 1]], [[.92, 0], [.92, 1]], [[.18, .33], [.92, .33]], [[.18, .62], [.92, .62]]], 'ㅔ': [[[.5, 0], [.5, 1]], [[1, 0], [1, 1]], [[0, .47], [.5, .47]]], 'ㅖ': [[[.5, 0], [.5, 1]], [[1, 0], [1, 1]], [[0, .33], [.5, .33]], [[0, .62], [.5, .62]]]
  }, H0 = { 'ㅗ': [[[0, .88], [1, .88]], [[.5, .08], [.5, .88]]], 'ㅛ': [[[0, .88], [1, .88]], [[.32, .08], [.32, .88]], [[.68, .08], [.68, .88]]], 'ㅜ': [[[0, .12], [1, .12]], [[.5, .12], [.5, .95]]], 'ㅠ': [[[0, .12], [1, .12]], [[.32, .12], [.32, .95]], [[.68, .12], [.68, .95]]], 'ㅡ': [[[0, .5], [1, .5]]] };
  const mapP = (P, x, y, w, h) => P.map(p => p.o ? { o: [x + p.o[0] * w, y + p.o[1] * h, Math.min(p.o[2] * w, p.o[2] * h * 1.18), Math.min(p.o[2] * h, p.o[2] * w * 1.18)] } : p.map(q => [x + q[0] * w, y + q[1] * h]));
  const consP = (j, B) => { if (DBL[j]) { const [a, b] = DBL[j], w = B[2] * .45; return consP(a, [B[0], B[1], w, B[3]]).concat(consP(b, [B[0] + B[2] - w, B[1], w, B[3]])); } return mapP(C0[j], ...B); };
  const vk = j => H0[j] ? 'h' : VMIX[j] ? 'm' : 'v';
  // 組み立ての置き場所。母音の形と、パッチムがあるかどうかで、箱が変わる
  function zones(v, t) {
    const k = vk(v), wide = 'ㅐㅔㅒㅖ'.includes(v);
    if (k === 'v') return t ? { l: [.1, .1, wide ? .4 : .46, .38], v: [wide ? .6 : .66, .05, wide ? .3 : .24, .52], t: [.24, .7, .56, .22] } : { l: [.1, .2, wide ? .4 : .46, .56], v: [wide ? .6 : .66, .07, wide ? .3 : .24, .86] };
    if (k === 'h') return t ? { l: [.26, .08, .48, .25], v: [.08, .41, .84, .19], t: [.25, .71, .5, .22] } : { l: [.24, .11, .52, .4], v: [.07, .6, .86, .27] };
    return t ? { l: [.13, .09, .38, .24], v: [.08, .4, .52, .17], w: [.7, .05, .2, .54], t: [.25, .72, .54, .21] } : { l: [.13, .13, .4, .36], v: [.08, .58, .54, .22], w: [.7, .07, .2, .86] };
  }
  const vowP = (j, z) => { const k = vk(j); if (k === 'v') return mapP(V0[j], ...z.v); if (k === 'h') return mapP(H0[j], ...z.v); const [a, b] = VMIX[j]; return mapP(H0[a], ...z.v).concat(mapP(V0[b], ...z.w)); };
  // 1つの部品だけを、正方形のコマの中に置いた形
  const tileP = j => C0[j] || DBL[j] ? consP(j, 'ㅎㅊ'.includes(j) ? [.24, .22, .52, .56] : [.24, .24, .52, .52]) : vk(j) === 'h' ? mapP(H0[j], .14, .3, .72, .4) : vk(j) === 'v' ? mapP(V0[j], .3, .14, .4, .72) : vowP(j, zones(j, 0));
  // 文字1つ分の部品 [{j, role, P}]
  function syl(d) { const z = zones(JUNG[d.v], d.t), o = [{ j: CHO[d.l], r: 'l', P: consP(CHO[d.l], z.l) }, { j: JUNG[d.v], r: 'v', P: vowP(JUNG[d.v], z) }]; if (d.t) o.push({ j: JONG[d.t], r: 't', P: consP(JONG[d.t], z.t) }); return o; }
  const lwOf = (j, r) => DBL[j] ? .066 : r === 't' ? .078 : 'ㅐㅔㅒㅖㅙㅞ'.includes(j) ? .076 : 'ㄹㅌㅍㅎㅊㅂ'.includes(j) ? .076 : .088;
  function trace(g, P, x, y, s, f) { for (const p of P) { g.beginPath(); if (p.o) { const a = f ? f(p.o[0], p.o[1]) : [x + p.o[0] * s, y + p.o[1] * s]; g.ellipse(a[0], a[1], p.o[2] * s, p.o[3] * s, 0, 0, TAU); } else p.forEach((q, i) => i ? g.lineTo(x + q[0] * s, y + q[1] * s) : g.moveTo(x + q[0] * s, y + q[1] * s)); g.stroke(); } }
  const LACQ = { l: ['#e2542c', '#8a2411', '#ffb48a'], v: ['#13877f', '#07433f', '#8fe6d6'], t: ['#eba31c', '#8d5406', '#ffe39a'], k: ['#38322c', '#120e0b', '#8f8375'] };
  // 漆のような厚みのある部品。dz = 厚み
  function solid(g, P, x, y, s, lw, c, dz, sh, gb) {
    g.lineCap = 'round'; g.lineJoin = 'round'; const w = lw * s;
    if (sh) { g.save(); g.strokeStyle = `rgba(40,16,4,${sh.a || .32})`; g.lineWidth = w * 1.12; if (sh.b) { g.shadowColor = 'rgba(40,16,4,.6)'; g.shadowBlur = sh.b; } trace(g, P, x + sh.x, y + dz + sh.y, s); g.restore(); }
    g.lineWidth = w; g.strokeStyle = c[1]; const n = Math.max(1, Math.ceil(dz / 1.6)); for (let i = n; i > 0; i--) trace(g, P, x, y + dz * i / n, s);
    g.strokeStyle = lg(g, ...(gb ? [gb[0], gb[1], gb[0] + gb[2] * .35, gb[1] + gb[2]] : [x, y, x + s * .35, y + s]), mix(c[0], '#ffffff', .16), c[0], mix(c[0], c[1], .3)); trace(g, P, x, y, s);
    g.save(); g.strokeStyle = c[2]; g.globalAlpha *= .75; g.lineWidth = Math.max(.7, w * .2); trace(g, P, x - w * .17, y - w * .22, s); g.restore();
  }
  // 平らな文字（看板・はんこ用）。hi = 色を変える文字の番号
  function word(g, w, cx, cy, s, col, gap, lwk, hi, hcol) {
    const n = w.length, st = s * (1 + (gap || 0)); g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
    [...w].forEach((ch, i) => { const d = decomp(ch), x = cx - st * n / 2 + st * i + (st - s) / 2, y = cy - s / 2; if (!d) return; g.strokeStyle = hi && hi.includes(i) ? hcol : col; for (const q of syl(d)) { g.lineWidth = lwOf(q.j, q.r) * s * (lwk || 1.08); trace(g, q.P, x, y, s); } }); g.restore();
  }
  const drawSyl = (g, ch, x, y, s, dz, sh) => { for (const q of syl(decomp(ch))) solid(g, q.P, x, y, s, lwOf(q.j, q.r), LACQ[q.r], dz, sh); };

  // ---------- 音（はじめは消音）と、端末の韓国語の声 ----------
  let AC = null, snd = false, koV = null, koKnown = false, lastSpeak = '';
  function ac() { if (!AC) { try { AC = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { return null; } } if (AC.state === 'suspended') AC.resume(); return AC; }
  function tone(f, t, d, v, ty, f2) { const a = snd && ac(); if (!a) return; const o = a.createOscillator(), q = a.createGain(), T = a.currentTime + t; o.type = ty || 'sine'; o.frequency.setValueAtTime(f, T); if (f2) o.frequency.exponentialRampToValueAtTime(f2, T + d); q.gain.setValueAtTime(0, T); q.gain.linearRampToValueAtTime(v, T + .006); q.gain.exponentialRampToValueAtTime(.0001, T + d); o.connect(q); q.connect(a.destination); o.start(T); o.stop(T + d + .02); }
  function noise(t, d, v, fr, q0) { const a = snd && ac(); if (!a) return; const n = a.sampleRate * d | 0, b = a.createBuffer(1, n, a.sampleRate), z = b.getChannelData(0); for (let i = 0; i < n; i++) z[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / n, 2); const s = a.createBufferSource(), f = a.createBiquadFilter(), q = a.createGain(); s.buffer = b; f.type = 'bandpass'; f.frequency.value = fr; f.Q.value = q0 || 1; q.gain.value = v; s.connect(f); f.connect(q); q.connect(a.destination); s.start(a.currentTime + t); }
  const SFX = { grab: () => { noise(0, .05, .25, 2400, 2); }, snap: k => { noise(0, .07, .5, 1500 + (k || 0) * 260, 3); tone(330 + (k || 0) * 70, 0, .16, .16, 'triangle'); }, done: () => [523, 659, 784, 1047].forEach((f, i) => tone(f, i * .07, .5, .11, 'triangle')), ng: () => { tone(170, 0, .28, .2, 'sine', 95); noise(0, .12, .2, 300, 1); }, lamp: () => { tone(880, 0, .5, .07, 'sine', 1180); noise(0, .2, .1, 5200, 1); }, stamp: () => { tone(110, 0, .22, .35, 'sine', 50); noise(0, .1, .5, 600, .8); }, win: () => [392, 523, 587, 784, 1047].forEach((f, i) => tone(f, i * .11, .7, .1, 'triangle')) };
  function voices() { if (!('speechSynthesis' in window)) { koKnown = true; return voiceUi(); } const v = speechSynthesis.getVoices(); if (v.length) { koKnown = true; koV = v.find(x => /^ko/i.test(x.lang) && x.localService) || v.find(x => /^ko/i.test(x.lang)) || null; } voiceUi(); }
  function voiceUi() { $('hgVoice').textContent = koV ? '🗣 この端末の韓国語の声で読み上げます（端末の声なので、ふしぎな読み方になることもあります）。' : koKnown ? '🗣 この端末には韓国語の声が入っていないので、読み上げはできません。かなの読みと、部品の音で遊べます。' : '🗣 韓国語の声があるか、調べています。'; document.querySelectorAll('[data-say]').forEach(b => { b.disabled = koKnown && !koV; }); }
  if ('speechSynthesis' in window) { try { speechSynthesis.addEventListener('voiceschanged', voices); } catch (e) {} } setTimeout(() => { if (!koKnown) { koKnown = true; voices(); } }, 2600);
  function speak(s, force) { lastSpeak = s; if (!koV || !(snd || force)) return false; try { speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(s); u.lang = 'ko-KR'; u.voice = koV; u.rate = .82; speechSynthesis.speak(u); return true; } catch (e) { return false; } }

  // ---------- 舞台（1枚のキャンバスを、4つの場面で使う） ----------
  const cv = $('hgCv'), cx = cv.getContext('2d'); let W = 345, H = 520, D = 1, T = 0, mode = 'kumi', vis = true, raf = 0, lt = 0, wide = false, shake = 0;
  const BG = {}; function bg(key, f) { const k = key + W + 'x' + H; if (BG[key] && BG[key].k === k) return BG[key].c; const c = mk(W * D, H * D), g = c.getContext('2d'); g.scale(D, D); f(g); BG[key] = { k, c }; return c; }
  const PT = []; function part(o) { if (PT.length < 260) PT.push(Object.assign({ x: 0, y: 0, vx: 0, vy: 0, g: 0, t: 0, d: 1, r: 3, c: '255,200,120', k: 'dot', a: 1, w: 0 }, o)); }
  function burst(x, y, n, c, sp) { if (RM) n = n / 3 | 0; for (let i = 0; i < n; i++) { const a = rnd() * TAU, v = (sp || 130) * (.35 + rnd()); part({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 40, g: 230, d: .5 + rnd() * .5, r: 1.6 + rnd() * 3, c: c || (rnd() < .5 ? '255,214,130' : '255,150,90'), k: 'spark' }); } }
  function parts(g, dt) { for (let i = PT.length - 1; i >= 0; i--) { const p = PT[i]; p.t += dt; if (p.t > p.d) { PT.splice(i, 1); continue; } p.vy += p.g * dt; p.x += (p.vx + Math.sin(p.t * 3 + p.w) * (p.k === 'steam' ? 9 : p.k === 'petal' || p.k === 'snow' ? 18 : 0)) * dt; p.y += p.vy * dt; const u = p.t / p.d, a = p.a * (p.k === 'steam' ? Math.sin(u * PI) : 1 - u * u);
      if (p.k === 'steam') { g.globalAlpha = a; const r = p.r * (1 + u * 1.7); g.drawImage(glow('255,244,226'), p.x - r, p.y - r, r * 2, r * 2); g.globalAlpha = 1; }
      else if (p.k === 'spark') { g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha = a; g.drawImage(glow(p.c), p.x - p.r * 2.4, p.y - p.r * 2.4, p.r * 4.8, p.r * 4.8); g.restore(); }
      else if (p.k === 'petal') { g.save(); g.globalAlpha = a; g.translate(p.x, p.y); g.rotate(p.w + p.t * 2.2); g.scale(1, .45 + .5 * Math.abs(Math.sin(p.t * 2.6 + p.w))); g.fillStyle = p.c; g.beginPath(); g.moveTo(0, -p.r); g.bezierCurveTo(p.r, -p.r, p.r * .8, p.r * .7, 0, p.r); g.bezierCurveTo(-p.r * .8, p.r * .7, -p.r, -p.r, 0, -p.r); g.fill(); g.restore(); }
      else if (p.k === 'snow') { g.globalAlpha = a; g.fillStyle = '#fff'; el(g, p.x, p.y, p.r); g.fill(); g.globalAlpha = 1; }
      else if (p.k === 'rain') { g.globalAlpha = a * .7; g.strokeStyle = '#bfe0ee'; g.lineWidth = 1.3; g.beginPath(); g.moveTo(p.x, p.y); g.lineTo(p.x - p.vx * .025, p.y - p.vy * .025); g.stroke(); g.globalAlpha = 1; }
      else { g.globalAlpha = a; g.fillStyle = `rgb(${p.c})`; el(g, p.x, p.y, p.r); g.fill(); g.globalAlpha = 1; } } }

  // ---------- 絵の部品：空・家なみ・電球・布・木 ----------
  const hill = (g, y, a, seed, col) => { const r = mulb(seed); g.fillStyle = col; g.beginPath(); g.moveTo(0, H); let Y = y; for (let x = 0; x <= W + 30; x += 30) { Y = y - a * (.5 + .5 * Math.sin(x * .012 + seed)) - r() * a * .12; g.lineTo(x, Y); } g.lineTo(W + 30, H); g.fill(); };
  function sky(g, h) { g.fillStyle = lg(g, 0, 0, 0, h, '#0c1b2e', '#17354a', '#3f5a5c', '#b9794a'); g.fillRect(0, 0, W, h); const r = mulb(3); for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(255,244,214,${.12 + r() * .4})`; el(g, r() * W, r() * h * .55, .4 + r() * .8); g.fill(); } }
  function houses(g, base, hh, seed, lit, col) {   // 遠くの家なみ。lit = 灯っている窓のわりあい
    const r = mulb(seed); let x = -10; while (x < W + 10) { const w = 34 + r() * 36, h = hh * (.55 + r() * .45), y = base - h; g.fillStyle = lg(g, 0, y, 0, base, mix(col, '#0a121c', .1), mix(col, '#6b4a34', .28)); g.fillRect(x, y, w, h + 60); const tile = r() < .6;
      if (tile) { g.fillStyle = mix(col, '#05090f', .45); g.beginPath(); g.moveTo(x - 6, y + 2); g.quadraticCurveTo(x + w * .2, y - 3, x + w * .5, y - 13); g.quadraticCurveTo(x + w * .8, y - 3, x + w + 6, y + 2); g.lineTo(x + w + 4, y + 6); g.lineTo(x - 4, y + 6); g.fill(); g.strokeStyle = 'rgba(255,214,160,.18)'; g.lineWidth = 1; g.stroke(); } else { g.fillStyle = mix(col, '#05090f', .4); g.fillRect(x - 2, y - 4, w + 4, 5); g.fillRect(x + w * .6, y - 13, 10, 10); }
      for (let wy = y + 13; wy < base - 8; wy += 15) for (let wx = x + 6; wx < x + w - 9; wx += 12) { const on = r() < lit; g.fillStyle = on ? (r() < .7 ? '#ffce74' : '#ffe7b0') : 'rgba(8,16,26,.55)'; g.fillRect(wx, wy, 6, 8); if (on) { g.fillStyle = 'rgba(120,60,10,.5)'; g.fillRect(wx + 2.6, wy, .9, 8); } } x += w + 1; } }
  function wood(g, x, y, w, h, c1, c2, seed, vert) { g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.fillStyle = vert ? lg(g, x, 0, x + w, 0, c1, c2) : lg(g, 0, y, 0, y + h, c1, c2); g.fillRect(x, y, w, h); const r = mulb(seed || 5), n = (vert ? w : h) / 3.2 | 0; for (let i = 0; i < n; i++) { g.strokeStyle = r() < .6 ? `rgba(50,22,6,${.08 + r() * .15})` : `rgba(255,220,170,${.05 + r() * .1})`; g.lineWidth = .5 + r() * 1.1; g.beginPath(); if (vert) { const X = x + r() * w; g.moveTo(X, y); g.bezierCurveTo(X + r() * 6 - 3, y + h * .3, X + r() * 6 - 3, y + h * .7, X + r() * 4 - 2, y + h); } else { const Y = y + r() * h; g.moveTo(x, Y); g.bezierCurveTo(x + w * .3, Y + r() * 6 - 3, x + w * .7, Y + r() * 6 - 3, x + w, Y + r() * 4 - 2); } g.stroke(); } g.restore(); }
  const CLOTH = [['#c8452c', '#f6e6c8'], ['#17736b', '#f3e7cb'], ['#d58a1a', '#fff1d2'], ['#28587a', '#f0e6d0'], ['#8c3b2a', '#f2cf9a'], ['#4f7a3a', '#f6ecd0']];
  // しまもようの布の屋根（たるみ・ひだの陰つき）
  function awning(g, x, y, w, h, c, dim) { const n = Math.max(5, Math.round(w / 19)), sw = w / n, sag = h * .1, ex = w * .045; for (let i = 0; i < n; i++) { const X0 = x + i * sw, X1 = X0 + sw, u0 = i / n - .5, u1 = (i + 1) / n - .5, B0 = X0 + u0 * ex * 2, B1 = X1 + u1 * ex * 2, y0 = y + sag * (1 - 4 * u0 * u0) * .5, y1 = y + sag * (1 - 4 * u1 * u1) * .5, yb = y + h; let col = c[i % 2]; if (dim) col = mix(col, '#0d1a26', dim); g.fillStyle = lg(g, 0, y, 0, yb + 8, mix(col, '#ffffff', dim ? .02 : .13), col, mix(col, '#1c0d05', .34)); g.beginPath(); g.moveTo(X0, y0); g.lineTo(X1, y1); g.lineTo(B1, yb); g.quadraticCurveTo((B0 + B1) / 2, yb + sw * .85, B0, yb); g.closePath(); g.fill(); g.fillStyle = 'rgba(30,10,0,.13)'; g.beginPath(); g.moveTo(X1 - sw * .28, y1); g.lineTo(X1, y1); g.lineTo(B1, yb); g.lineTo(B1 - sw * .3, yb); g.fill(); } g.fillStyle = 'rgba(30,10,0,.25)'; g.fillRect(x - ex, y + h - 1.4, w + ex * 2, 1.4); }
  function bulbs(g, x0, y0, x1, y1, sag, n, on, t) { g.strokeStyle = 'rgba(12,16,22,.85)'; g.lineWidth = 1.3; g.beginPath(); g.moveTo(x0, y0); g.quadraticCurveTo((x0 + x1) / 2, (y0 + y1) / 2 + sag * 2, x1, y1); g.stroke(); for (let i = 1; i < n; i++) { const u = i / n, x = lerp(x0, x1, u), y = lerp(lerp(y0, (y0 + y1) / 2 + sag * 2, u), lerp((y0 + y1) / 2 + sag * 2, y1, u), u) + 5, l = on(i, n); g.fillStyle = '#1a1612'; g.fillRect(x - 1.6, y - 5, 3.2, 4); if (l) { light(g, x, y + 2, 17, '255,184,92', .62 + .08 * Math.sin(t * 2.3 + i * 1.7)); g.fillStyle = '#fff0c4'; } else g.fillStyle = '#39434a'; el(g, x, y + 1.6, 3.1, 3.7); g.fill(); } }
  const learned = () => FOOD.filter(f => (SV.ok[f.w] || 0) >= 2).length;

  // ================= ① くっつける =================
  const KU = { st: 'demo', l: '', v: '', t: '', pc: [], fly: null, mi: 0, ghost: true, drag: null, pop: 0, demoT: 0, demoI: 0, free: false, word: '', okT: 0, env: {}, envT: {}, bird: 0, wrong: 0, used: false, qu: [] };
  const TRAY = [...'ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ', ...'ㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ'];
  const REV = {}; for (const m of [DBL, VMIX]) for (const k in m) REV[m[k]] = k; Object.assign(REV, VSUM);
  const absP = (P, x, y, s) => P.map(p => p.o ? { o: [x + p.o[0] * s, y + p.o[1] * s, p.o[2] * s, p.o[3] * s] } : p.map(q => [x + q[0] * s, y + q[1] * s]));
  const mixP = (A, B, t) => A.map((p, i) => p.o ? { o: p.o.map((v, k) => lerp(v, B[i].o[k], t)) } : p.map((q, k) => [lerp(q[0], B[i][k][0], t), lerp(q[1], B[i][k][1], t)]));
  const LAY = {};
  function lay() {
    if (wide) { const S = Math.min(H * .5, 250), cxs = W * .27, tw = W * .46, x0 = W * .5, cw = tw / 5, ch = (H - 84) / 5; Object.assign(LAY, { S, x: cxs - S / 2, y: H * .15, ct: H * .74, cell: Math.min(cw, ch), slot: i => i < 14 ? [x0 + cw * (i % 5 + .5), 34 + ch * ((i / 5 | 0) + .5)] : [x0 + cw * ((i - 14) % 5 + .5), 34 + ch * (((i - 14) / 5 | 0) + 3.5)] }); LAY.slot = i => { const r = i < 14 ? i / 5 | 0 : 3 + ((i - 14) / 5 | 0), c = i < 14 ? i % 5 : (i - 14) % 5, k = (H - 76) / 5; return [x0 + cw * (c + .5), 44 + k * (r + .5)]; }; LAY.cell = Math.min(cw, (H - 76) / 5); }
    else { const S = Math.min(W * .56, H * .375), cw = W / 7, rh = (H * .455) / 4; Object.assign(LAY, { S, x: W / 2 - S / 2, y: H * .1, ct: H * .525, cell: Math.min(cw, rh), slot: i => i < 14 ? [cw * (i % 7 + .5), H * .542 + rh * ((i / 7 | 0) + .5)] : [W / 5 * ((i - 14) % 5 + .5), H * .542 + rh * (2.5 + ((i - 14) / 5 | 0))] }); }
  }
  const inner = () => { const p = LAY.S * .1; return [LAY.x + p, LAY.y + p, LAY.S - p * 2]; };
  const curD = () => KU.l && KU.v ? { l: CHO.indexOf(KU.l), v: JUNG.indexOf(KU.v), t: Math.max(0, JONG.indexOf(KU.t)) } : null;
  const curCh = () => { const d = curD(); return d ? compose(d.l, d.v, d.t) : ''; };
  // いまの部品の、あるべき置き場所
  function target(r, j) { const [x, y, s] = inner(), v = KU.v || (r === 'v' ? j : ''), z = v ? zones(v, !!KU.t) : null, P = r === 'v' ? vowP(j, z) : z ? consP(j, z[r]) : consP(j, [.24, .2, .52, .52]); return absP(P, x, y, s); }
  function relay() { KU.pc.forEach(p => { p.A = p.P; p.B = target(p.r, p.j); p.t = 0; }); }
  function setPiece(r, j) { KU.pc = KU.pc.filter(p => p.r !== r); const B = target(r, j); KU.pc.push({ r, j, P: B, A: B, B, t: 1, pop: 1, lw: lwOf(j, r) * inner()[2] }); KU.pc.sort((a, b) => 'lvt'.indexOf(a.r) - 'lvt'.indexOf(b.r)); }
  // 指の部品 j を、いまの文字のどこへ入れるか（スマホの韓国語キーボードと同じ考え方で、組めるものは組み、組めないときは入れかえる）
  function plan(j) { const v = JUNG.includes(j); let r, nj = j; if (v) { r = 'v'; if (KU.v && REV[KU.v + j]) nj = REV[KU.v + j]; } else if (!KU.v || !KU.l) { r = 'l'; if (KU.l && REV[KU.l + j] && CHO.includes(REV[KU.l + j])) nj = REV[KU.l + j]; } else { r = 't'; if (KU.t && REV[KU.t + j] && JONG.includes(REV[KU.t + j])) nj = REV[KU.t + j]; } return { r, nj }; }
  function drop(j, from, s0, quick) {
    if (KU.fly) { land(); } if (KU.okT > .9 && !KU.free) { return; }
    const { r, nj } = plan(j), old = KU[r]; KU[r] = nj; relay(); const full = target(r, nj), one = tileP(j); let B = full; if (nj !== j) { B = full.slice(-one.length); if (VSUM[old + j]) B = target('v', nj).slice(0, 1); }
    if (B.length !== one.length || B.some((p, i) => !!p.o !== !!one[i].o || (!p.o && p.length !== one[i].length))) B = absP(one, ...inner());
    KU.pc = KU.pc.filter(p => p.r !== r || nj !== j); KU.fly = { r, j: nj, base: j, A: absP(one, from[0] - s0 / 2, from[1] - s0 / 2, s0), B, t: 0, d: quick ? .2 : .42, lA: lwOf(j, 'l') * s0, lB: lwOf(nj, r) * inner()[2], spin: quick ? 0 : 1 };
  }
  function land() { const f = KU.fly; if (!f) return; KU.fly = null; setPiece(f.r, f.j); const [x, y, s] = inner(), q = f.B[0], c = q.o ? q.o : q[0]; burst(clamp(c[0], x, x + s), clamp(c[1], y, y + s), 12, f.r === 'l' ? '255,170,120' : f.r === 'v' ? '130,235,215' : '255,220,120', 90); SFX.snap('lvt'.indexOf(f.r)); KU.squash = 1; const ch = curCh(); if (ch && KU.st !== 'demo') { check(ch); } kumiUi(); }
  function check(ch) {
    if (KU.free) { KU.pop = 1; speak(ch); magic(ch); return; } const m = MAGIC[KU.mi]; if (ch === m.w) { KU.okT = .001; KU.pop = 1; SFX.done(); magic(ch); speak(ch); const st = KU.ghost ? 1 : 2; if ((SV.mg[m.w] || 0) < st) { SV.mg[m.w] = st; save(); } const [x, y, s] = inner(); burst(x + s / 2, y + s / 2, 34, null, 210); return; }
    if (nextJ() === "!") { KU.wrong = 1; SFX.ng(); } speak(ch);
  }
  function magic(ch) { const m = MAGIC.find(q => q.w === ch); if (!m) return; const e = KU.envT; if (['rain', 'snow', 'petal'].includes(m.fx)) ['rain', 'snow', 'petal'].forEach(k => e[k] = 0); if (m.fx === 'sun') { e.moon = 0; e.star = 0; } if (m.fx === 'moon' || m.fx === 'star') e.sun = 0; e[m.fx] = 1; if (m.fx === 'bird') KU.bird = .001; if (m.fx === 'ball') KU.ball = { x: LAY.x + LAY.S / 2, y: 20, vx: 60, vy: 0, t: 0 }; }
  function clearK() { KU.l = KU.v = KU.t = ''; KU.pc = []; KU.fly = null; KU.okT = 0; KU.wrong = 0; kumiUi(); }
  function undoK() { if (KU.fly) land(); if (KU.t) { KU.t = ''; KU.pc = KU.pc.filter(p => p.r !== 't'); } else if (KU.v) { KU.v = ''; KU.pc = KU.pc.filter(p => p.r !== 'v'); } else { KU.l = ''; KU.pc = []; } relay(); KU.okT = 0; KU.wrong = 0; kumiUi(); }
  // つぎに入れると正しい部品（お手本ありのとき光らせる）
  function nextJ() { if (KU.free || KU.okT || KU.fly) return ''; const d = decomp(MAGIC[KU.mi].w), L = CHO[d.l], V = JUNG[d.v], Z = JONG[d.t], sp = (full, now) => { const seq = DBL[full] ? [...DBL[full]] : VMIX[full] && !C0[full] ? [...VMIX[full]] : [full]; for (const k in VSUM) if (VSUM[k] === full && !VMIX[full]) seq.splice(0, 9, ...k); return !now ? seq[0] : now === full ? '' : seq[1] && now === seq[0] ? seq[1] : '!'; }; return sp(L, KU.l) || sp(V, KU.v) || (Z ? sp(Z, KU.t) : ''); }

  function bench(g) {   // 夜の市場の作業台
    const hz = wide ? H * .7 : H * .5; g.fillStyle = lg(g, 0, hz - 30, 0, hz + 40, 'rgba(255,170,90,0)', 'rgba(255,160,80,.28)'); g.fillRect(0, hz - 60, W, 120);
    // 台（手前の木のカウンター）
    const y = LAY.ct; g.fillStyle = 'rgba(8,6,4,.45)'; g.fillRect(0, y - 9, W, 10); wood(g, 0, y - 3, W, H - y + 3, '#8a5528', '#4b2912', 21); g.fillStyle = lg(g, 0, y - 3, 0, y + 7, '#d9a262', 'rgba(217,162,98,0)'); g.fillRect(0, y - 3, W, 10);
    if (wide) { wood(g, W * .485, 26, W * .495, H - 40, '#7a4a22', '#43240f', 9); g.strokeStyle = 'rgba(255,214,150,.3)'; g.lineWidth = 2; g.strokeRect(W * .485 + 1, 27, W * .495 - 2, H - 42); }
    TRAY.forEach((j, i) => { const [x, yy] = LAY.slot(i), c = LAY.cell * .9, r = c / 2; const wr = !wide && i > 13 ? W / 10 - 4 : r; rr(g, x - wr, yy - r, wr * 2, c, 9); g.fillStyle = lg(g, 0, yy - r, 0, yy + r, '#26140a', '#4a2a13'); g.fill(); g.strokeStyle = 'rgba(255,214,160,.22)'; g.lineWidth = 1; g.beginPath(); g.moveTo(x - r + 8, yy + r); g.lineTo(x + r - 8, yy + r); g.stroke(); g.strokeStyle = 'rgba(0,0,0,.5)'; g.beginPath(); g.moveTo(x - r + 8, yy - r + .5); g.lineTo(x + r - 8, yy - r + .5); g.stroke(); txt(g, SND[j], x + wr - 5, yy + r - 7, 10.5, '#ffe2b4', 'right'); });
  }
  function signBox(g) {   // 紙と木の行灯看板
    const { x, y, S } = LAY, f = S * .055; g.save(); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 22; g.shadowOffsetY = 12; g.fillStyle = '#4a2812'; rr(g, x - f, y - f, S + f * 2, S + f * 2, 10); g.fill(); g.restore();
    g.save(); rr(g, x - f, y - f, S + f * 2, S + f * 2, 10); g.clip(); wood(g, x - f, y - f, S + f * 2, S + f * 2, '#a36a35', '#5a3114', 31); g.restore(); g.strokeStyle = 'rgba(255,220,170,.5)'; g.lineWidth = 1.2; rr(g, x - f + 1, y - f + 1, S + f * 2 - 2, S + f * 2 - 2, 9); g.stroke();
    rr(g, x, y, S, S, 5); g.fillStyle = rg(g, x + S * .5, y + S * .46, S * .78, '#fff8e2', '#fdeabb', '#e8bd77'); g.fill(); g.save(); rr(g, x, y, S, S, 5); g.clip(); const r = mulb(8); for (let i = 0; i < 90; i++) { g.strokeStyle = `rgba(150,100,40,${.03 + r() * .07})`; g.lineWidth = .7; const X = x + r() * S, Y = y + r() * S; g.beginPath(); g.moveTo(X, Y); g.quadraticCurveTo(X + r() * 20 - 10, Y + r() * 20 - 10, X + r() * 40 - 20, Y + r() * 30 - 15); g.stroke(); }
    g.strokeStyle = 'rgba(60,25,5,.35)'; g.lineWidth = 9; g.shadowColor = 'rgba(60,25,5,.6)'; g.shadowBlur = 9; rr(g, x - 4, y - 4, S + 8, S + 8, 7); g.stroke(); g.restore();
    g.strokeStyle = 'rgba(160,110,50,.2)'; g.lineWidth = 1; g.setLineDash([4, 5]); g.beginPath(); g.moveTo(x + S / 2, y + 8); g.lineTo(x + S / 2, y + S - 8); g.moveTo(x + 8, y + S / 2); g.lineTo(x + S - 8, y + S / 2); g.stroke(); g.setLineDash([]);
  }
  function envDraw(g, dt) {
    const e = KU.env, t = KU.envT; for (const k of ['moon', 'star', 'rain', 'snow', 'petal', 'lamp', 'mount', 'sun']) e[k] = lerp(e[k] || 0, t[k] || 0, Math.min(1, dt * (k === 'sun' ? 1.1 : 1.8))); const hz = wide ? H * .7 : H * .5, mx = wide ? W * .08 : W * .1;
    if (e.sun > .01) { g.save(); g.globalAlpha = e.sun; g.fillStyle = lg(g, 0, 0, 0, hz, '#5fa7c9', '#a9d3d6', '#ffe0a3', '#ffb469'); g.fillRect(0, 0, W, hz + 40); g.restore(); const sy = lerp(hz + 20, H * (wide ? .2 : .2), sm(0, 1, e.sun)); light(g, W * (wide ? .5 : .88), sy, 90, '255,206,120', e.sun); g.fillStyle = '#ffd98a'; g.globalAlpha = Math.min(1, e.sun * 2); el(g, W * (wide ? .5 : .88), sy, 17); g.fill(); g.globalAlpha = 1; }
    if (e.star > .01) { const r = mulb(77); for (let i = 0; i < 46; i++) { const x = r() * W, y = r() * hz * .8, s = (1.2 + r() * 3) * sm(i / 60, i / 60 + .3, e.star), a = e.star * (.55 + .45 * Math.sin(T * (1.5 + r() * 2) + i)); g.globalAlpha = a; g.strokeStyle = '#fff3c9'; g.lineWidth = 1.1; g.beginPath(); g.moveTo(x - s, y); g.lineTo(x + s, y); g.moveTo(x, y - s * 1.3); g.lineTo(x, y + s * 1.3); g.stroke(); } g.globalAlpha = 1; }
    if (e.moon > .01) { const x = mx + 16, y = lerp(hz * .95, H * .09, sm(0, 1, e.moon)); light(g, x, y, 70, '255,236,180', e.moon * .8); g.globalAlpha = Math.min(1, e.moon * 2); g.fillStyle = rg(g, x - 6, y - 7, 30, '#fffbe6', '#f3d996', '#d9b465'); el(g, x, y, 21); g.fill(); g.fillStyle = 'rgba(170,130,70,.22)'; el(g, x + 6, y - 5, 5, 4); g.fill(); el(g, x - 5, y + 6, 6, 4.5); g.fill(); el(g, x - 9, y - 6, 3, 2.4); g.fill(); g.globalAlpha = 1; }
    if (e.mount > .01) { const u = back(e.mount), b = hz + 6; for (const [px, w, h, c1, c2] of [[W * .02, W * .5, 150, '#35565c', '#1a3038'], [W * .98, W * .56, 180, '#2f4d56', '#152831']]) { const q = b - h * u; g.fillStyle = lg(g, 0, q, 0, b, c1, c2); g.beginPath(); g.moveTo(px - w, b); g.quadraticCurveTo(px - w * .3, b - h * u * .5, px, q); g.quadraticCurveTo(px + w * .34, b - h * u * .55, px + w, b); g.fill(); g.fillStyle = 'rgba(240,246,240,.85)'; g.beginPath(); g.moveTo(px, q); g.quadraticCurveTo(px + w * .06, q + h * .08 * u, px + w * .13, q + h * .22 * u); g.lineTo(px + w * .05, q + h * .17 * u); g.lineTo(px, q + h * .24 * u); g.lineTo(px - w * .06, q + h * .16 * u); g.lineTo(px - w * .12, q + h * .2 * u); g.quadraticCurveTo(px - w * .05, q + h * .08 * u, px, q); g.fill(); } }
  }
  function envFront(g, dt) {
    const e = KU.env, k = RM ? .4 : 1; if (e.rain > .1 && rnd() < dt * 90 * e.rain * k) for (let i = 0; i < 2; i++) part({ k: 'rain', x: rnd() * W * 1.1, y: -10, vx: -60, vy: 520, d: .9 }); if (e.snow > .1 && rnd() < dt * 22 * k) part({ k: 'snow', x: rnd() * W, y: -6, vx: -8 + rnd() * 16, vy: 34 + rnd() * 30, d: 9, r: 1.3 + rnd() * 2.6, w: rnd() * 6 }); if (e.petal > .1 && rnd() < dt * 16 * k) part({ k: 'petal', x: rnd() * W, y: -8, vx: -20 + rnd() * 26, vy: 42 + rnd() * 26, d: 8, r: 4 + rnd() * 4, w: rnd() * 6, c: pick(['#f7b6bd', '#fbd3d2', '#f2919f', '#fff0e8']) });
    if (KU.bird) { KU.bird += dt; const u = KU.bird / 4.2; if (u > 1) KU.bird = 0; else for (let i = 0; i < 5; i++) { const x = lerp(-60, W + 60, u) - i * 24, y = H * .12 + Math.abs(i - 2) * 11 + Math.sin(u * 9 + i) * 10, f = Math.sin(T * 13 + i) * 9; g.fillStyle = '#fbf4e2'; g.beginPath(); g.moveTo(x + 13, y); g.quadraticCurveTo(x + 2, y - 5, x - 13, y + 1); g.quadraticCurveTo(x, y + 6, x + 13, y); g.fill(); g.fillStyle = '#d8cbb0'; g.beginPath(); g.moveTo(x + 5, y); g.quadraticCurveTo(x - 1, y - f - 4, x - 9, y - f * 1.9); g.quadraticCurveTo(x - 7, y - 2, x - 5, y + 1); g.fill(); g.fillStyle = '#e08a2a'; g.beginPath(); g.moveTo(x + 12, y - 2); g.lineTo(x + 18, y); g.lineTo(x + 12, y + 1); g.fill(); } }
    const b = KU.ball; if (b) { b.t += dt; b.vy += 900 * dt; b.x += b.vx * dt; b.y += b.vy * dt; const fl = LAY.ct - 14; let q = 0; if (b.y > fl) { b.y = fl; b.vy *= -.72; q = 1; } b.sq = lerp(b.sq || 0, q, q ? 1 : dt * 9); if (b.x > W - 18 || b.x < 18) b.vx *= -1; const s = b.sq * .26; g.fillStyle = 'rgba(20,8,0,.4)'; el(g, b.x, fl + 13, 14 - (fl - b.y) * .04, 4); g.fill(); g.save(); g.translate(b.x, b.y + s * 10); g.scale(1 + s, 1 - s); g.rotate(b.x * .05); g.fillStyle = rg(g, -5, -5, 20, '#ffe2b0', '#e2542c', '#8a2411'); el(g, 0, 0, 14); g.fill(); g.strokeStyle = '#fff1d6'; g.lineWidth = 2.4; g.beginPath(); g.moveTo(-13, -2); g.quadraticCurveTo(0, 6, 13, -2); g.stroke(); g.restore(); if (b.t > 6) KU.ball = null; }
  }
  function kumiDraw(g, dt) {
    g.drawImage(bg('sky', q => sky(q, wide ? H * .74 : H * .55)), 0, 0, W, H); envDraw(g, dt); const L = KU.env.lamp || 0, hz = wide ? H * .74 : H * .528;
    g.drawImage(bg('hs0', q => { houses(q, hz, wide ? 120 : 92, 12, .22, '#233746'); houses(q, hz + 8, wide ? 70 : 52, 40, .3, '#1a2a38'); }), 0, 0, W, H); if (L > .01) { g.globalAlpha = L; g.drawImage(bg('hs1', q => { houses(q, hz, wide ? 120 : 92, 12, .92, '#3a4a50'); houses(q, hz + 8, wide ? 70 : 52, 40, .95, '#2c3a42'); }), 0, 0, W, H); g.globalAlpha = 1; }
    const on = (i, n) => L > (i / n) * .9 || i % 3 === 1; bulbs(g, -8, H * .045, W * .52, H * .03, 14, 9, on, T); bulbs(g, W * .5, H * .03, W + 8, H * .06, 14, 9, on, T);
    g.drawImage(bg('bench', bench), 0, 0, W, H); const sw = RM ? 0 : Math.sin(T * .9) * .006, { x, y, S } = LAY, gl = .5 + .09 * Math.sin(T * 1.7) + KU.pop * .5; light(g, x + S / 2, y + S / 2, S * 1.05, '255,176,84', gl); light(g, x + S / 2, LAY.ct + 14, S * .9, '255,170,80', .2 + KU.pop * .2);
    g.save(); g.translate(x + S / 2, 0); g.rotate(sw); g.translate(-x - S / 2, 0); g.strokeStyle = '#2a1a0d'; g.lineWidth = 3; g.beginPath(); g.moveTo(x + S * .18, -4); g.lineTo(x + S * .18, y - 6); g.moveTo(x + S * .82, -4); g.lineTo(x + S * .82, y - 6); g.stroke();
    if (KU.wrong > 0) { KU.wrong -= dt * 2; g.translate(Math.sin(KU.wrong * 26) * 5 * KU.wrong, 0); } g.drawImage(bg('sign', signBox), 0, 0, W, H);
    const [ix, iy, is] = inner(); if (KU.st !== 'demo' && !KU.free && KU.ghost && !KU.okT) { const d = decomp(MAGIC[KU.mi].w); g.lineCap = 'round'; g.lineJoin = 'round'; for (const q of syl(d)) { g.strokeStyle = `rgba(176,116,48,${.24 + .07 * Math.sin(T * 3)})`; g.lineWidth = lwOf(q.j, q.r) * is; trace(g, q.P, ix, iy, is); } }
    KU.pop = Math.max(0, KU.pop - dt * 1.6); KU.squash = Math.max(0, (KU.squash || 0) - dt * 5); const sq = 1 + Math.sin(KU.squash * PI) * .05 + Math.sin(KU.pop * PI) * .1; g.save(); g.translate(ix + is / 2, iy + is / 2); g.scale(sq, 2 - sq); g.translate(-ix - is / 2, -iy - is / 2);
    for (const p of KU.pc) { if (p.t < 1) { p.t = Math.min(1, p.t + dt * 4.5); p.P = mixP(p.A, p.B, back(p.t)); } solid(g, p.P, 0, 0, 1, p.lw = lerp(p.lw, lwOf(p.j, p.r) * is, .3), LACQ[p.r], is * .03, { x: 5, y: 7, b: 7, a: .3 }, [ix, iy, is]); } g.restore(); g.restore();
    // 台の上の部品
    const nx = KU.st === 'demo' ? '' : (KU.ghost ? nextJ() : ''), ts = LAY.cell * .84; TRAY.forEach((j, i) => { const [X, Y] = LAY.slot(i), dr = KU.drag && KU.drag.j === j; if (dr) return; const hot = nx === j, up = hot && !RM ? Math.abs(Math.sin(T * 4)) * 4 : 0; if (hot) { light(g, X, Y, ts * .95, '255,206,110', .75 + .25 * Math.sin(T * 5)); g.strokeStyle = '#ffd98a'; g.lineWidth = 2.5; rr(g, X - ts * .52, Y - ts * .52, ts * 1.04, ts * 1.04, 9); g.stroke(); } g.drawImage(tileC(j, ts), X - ts / 2 - 6 - 4, Y - ts / 2 - 6 - up - 4, ts + 12, ts + 12); });
    const f = KU.fly; if (f) { f.t += dt / f.d; const u = sm(0, 1, f.t), P = mixP(f.A, f.B, f.t < 1 ? u : 1), up = Math.sin(clamp(f.t, 0, 1) * PI) * (f.spin ? 46 : 14); g.save(); g.translate(0, -up); solid(g, P, 0, 0, 1, lerp(f.lA, f.lB, u), LACQ[f.r], lerp(3, is * .05, Math.sin(u * PI)), { x: 8 + up * .3, y: 10 + up * .7, b: 12, a: .28 }, [ix, iy, is]); g.restore(); if (f.t >= 1) land(); }
    const d = KU.drag; if (d) { const s = LAY.cell * 1.45, X = d.x, Y = d.y - 34, near = X > x && X < x + S && Y > y && Y < y + S; if (near) { g.strokeStyle = 'rgba(255,190,90,.9)'; g.lineWidth = 4; rr(g, x + 3, y + 3, S - 6, S - 6, 5); g.stroke(); } solid(g, tileP(d.j), X - s / 2, Y - s / 2, s, lwOf(d.j, 'l') * 1.1, LACQ[JUNG.includes(d.j) ? 'v' : 'l'], 7, { x: 9, y: 16, b: 14, a: .35 }); }
    envFront(g, dt); parts(g, dt);
    if (KU.okT) { KU.okT += dt; const u = Math.min(1, KU.okT * 3), m = MAGIC[KU.mi], by = y + S + (wide ? 36 : 18); g.save(); g.translate(x + S / 2, by); g.scale(back(u), back(u)); const tw = S * .98; rr(g, -tw / 2, -17, tw, 34, 17); g.fillStyle = '#fff7e4'; g.shadowColor = 'rgba(20,8,0,.5)'; g.shadowBlur = 12; g.shadowOffsetY = 5; g.fill(); g.shadowColor = 'transparent'; g.strokeStyle = '#d98a1a'; g.lineWidth = 2.5; g.stroke(); txt(g, `${m.k}＝${m.jp}`, 0, 1, 18, '#5a2a08'); g.restore(); }
    // デモ：1文字ずつ勝手に組み上がる
    if (KU.st === 'demo') { KU.demoT -= dt; if (KU.demoT <= 0 && !KU.fly) { const w = '한글', q = KU.qu; if (!q.length) { if (KU.l) { clearK(); KU.demoI = (KU.demoI + 1) % 2; } const d2 = decomp(w[KU.demoI]); KU.qu = [CHO[d2.l], JUNG[d2.v], JONG[d2.t]].filter(Boolean); KU.demoT = .25; } else { const j = q.shift(), i = TRAY.indexOf(j); drop(j, LAY.slot(i), LAY.cell * .9); KU.demoT = q.length ? .55 : 2; if (!q.length) KU.pop = 1; } } }
  }
  const TC = {}; function tileC(j, s) { const k = j + (s | 0) + D; if (TC[k]) return TC[k]; const c = mk((s + 12) * D, (s + 12) * D), g = c.getContext('2d'); g.scale(D, D); solid(g, tileP(j), 6, 6, s, lwOf(j, 'l') * 1.1, LACQ[JUNG.includes(j) ? 'v' : 'l'], 3.2, { x: 2.5, y: 3.5, b: 4, a: .5 }); return TC[k] = c; }
  const hitTile = (x, y) => TRAY.findIndex((j, i) => { const [X, Y] = LAY.slot(i), r = LAY.cell / 2 + 1; return Math.abs(x - X) < (wide || i < 14 ? r : W / 10) && Math.abs(y - Y) < r; });
  function kumiUi() {
    if (mode !== 'kumi') return; const m = MAGIC[KU.mi], ch = curCh(), dm = KU.st === 'demo'; $('hgGo').hidden = !dm; $('hgGo').textContent = '👆 文字を組み立てる';
    $('hgHint').innerHTML = dm ? 'ハングルは、部品を組み立てる文字です。赤は子音、緑は母音、黄色は下につく「パッチム」。' : KU.free ? (ch ? `<b lang="ko">${ch}</b>（${rom(ch)}）ができました。「つぎの文字へ」で、ことばを長くできます。` : '好きな部品を、指で看板にくっつけよう。子音 → 母音 → パッチムの順です。') : KU.okT ? `できた！ <b lang="ko">${m.w}</b>（${m.k}）は「${m.jp}」。空を見てみよう。` : KU.wrong > 0 ? `<b lang="ko">${ch}</b>（${rom(ch)}）になりました。「${m.jp}」は <b>${m.k}</b>。「1つもどす」でやり直せます。` : `「<b>${m.jp}</b>」は、韓国語で <b>${m.k}</b>。${KU.ghost ? '光っている部品を、看板まで指で運ぼう（タップでも入ります）。' : 'お手本なしで組み立てよう。'}`;
    $('kuMi').innerHTML = MAGIC.map((q, i) => `<button type="button" data-i="${i}" class="${!KU.free && i === KU.mi && !dm ? 'on' : ''}">${q.jp}<small>${SV.mg[q.w] === 2 ? '★★' : SV.mg[q.w] ? '★☆' : '☆☆'}</small></button>`).join('') + `<button type="button" data-i="-1" class="${KU.free ? 'on' : ''}">じゆう<small>なんでも</small></button>`;
    $('kuNext').textContent = KU.free ? 'つぎの文字へ' : 'つぎのことば ▶'; $('kuNext').disabled = KU.free ? !ch : !KU.okT; $('kuNext').classList.toggle('main', KU.free ? !!ch : !!KU.okT); $('kuGh').hidden = KU.free; $('kuGh').textContent = KU.ghost ? 'お手本：あり' : 'お手本：なし（★2つ）'; $('kuGh').setAttribute('aria-pressed', KU.ghost);
    $('kuWord').hidden = !(KU.free && KU.word); $('kuWord').innerHTML = `<span lang="ko">${KU.word}</span>`; $('kuUndo').disabled = dm || !(KU.l || KU.v); $('kuClr').disabled = dm || !(KU.l || KU.v || KU.word);
  }
  const RL = 'g,kk,n,d,tt,r,m,b,pp,s,ss,,j,jj,ch,k,t,p,h'.split(','), RV = 'a,ae,ya,yae,eo,e,yeo,ye,o,wa,wae,oe,yo,u,wo,we,wi,yu,eu,ui,i'.split(','), RT = ',k,k,k,n,n,n,t,l,k,m,l,l,l,p,l,m,p,p,t,t,ng,t,t,k,t,p,t'.split(',');
  const rom = ch => { const d = decomp(ch); return d ? RL[d.l] + RV[d.v] + RT[d.t] : ''; };
  function startKumi(i) { KU.st = 'play'; KU.free = i < 0; if (i >= 0) KU.mi = i; KU.word = ''; KU.qu = []; clearK(); }
  $('kuMi').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { SFX.grab(); startKumi(+b.dataset.i); } });
  $('kuNext').addEventListener('click', () => { if (KU.free) { KU.word = (KU.word + curCh()).slice(-10); speak(KU.word); clearK(); } else { const p = KU.mi; startKumi((p + 1) % MAGIC.length); } });
  $('kuUndo').addEventListener('click', undoK); $('kuClr').addEventListener('click', () => { KU.word = ''; clearK(); });
  $('kuGh').addEventListener('click', () => { KU.ghost = !KU.ghost; clearK(); });
  $('kuSay').addEventListener('click', () => speak(KU.free ? KU.word + curCh() || '한글' : MAGIC[KU.mi].w, true));

  // ---------- ひらがな → ハングル（国立国語院「外来語表記法」表4・第3章第6節） ----------
  const KT = {};   // かな → [語頭, 語中・語末, 母音]
  TAB.forEach(([ks, a, b]) => { const k = ks.split(' '), x = a.split(' '), y = b.split(' '); k.forEach((q, i) => { const c = q[q.length - 1]; KT[q] = [x[i], y[i], 'あかさたなはまやらわがざだばぱゃ'.includes(c) ? 'a' : 'いきしちにひみりゐぎじぢびぴ'.includes(c) ? 'i' : 'うくすつぬふむゆるぐずづぶぷゅ'.includes(c) ? 'u' : 'えけせてねへめれゑげぜでべぺ'.includes(c) ? 'e' : 'o']; }); });
  const hira = s => s.normalize('NFKC').replace(/[ァ-ヶ]/g, c => String.fromCharCode(c.charCodeAt(0) - 96)).replace(/[\s・、]/g, '');
  const addT = (ch, t) => { const c = ch.charCodeAt(0) - 0xAC00; return c % 28 ? null : String.fromCharCode(0xAC00 + c + t); };
  // 同じ母音が続いても「のばす音」ではなく、ことばの切れ目と考えるところ（めやす。画面で切りかえられる）
  function sepGuess(m, i) {
    const r = m.slice(i).join(''), p = m[i - 1], v = m[i], pre = m.slice(0, i).join('');
    if (v === 'あ') return /^あ[きつさ]/.test(r);
    if (v === 'い') return (r === 'い' && i > 0) || /^いち(ろう|)$/.test(r);
    if (v === 'う') return /^う(え|ち|ら(?!ら)|み|た$)/.test(r) && (/[のつ]$/.test(pre)) || /^うち/.test(r) && i > 1;
    if (v === 'お') return /^お(か|$)/.test(r) && pre !== 'お' && i > 1;
    return false;
  }
  // over: { 位置: true=のばす音 / false=1つずつ読む }
  function toHangul(src, over) {
    const s = hira(src), m = [], out = [], bad = [];
    for (let i = 0; i < s.length; i++) { const two = s.substr(i, 2); if (two.length === 2 && KT[two]) { m.push(two); i++; } else m.push(s[i]); }
    let long = false;
    m.forEach((k, i) => {
      const last = out[out.length - 1], pv = i ? (KT[m[i - 1]] || [])[2] : '';
      if (k === 'ー') { if (last && pv) { last.kana += k; last.note.push('long'); } else bad.push(k); return; }
      if (k === 'ん' || k === 'っ') { const h = last && addT(last.h, k === 'ん' ? 4 : 19); if (h) { last.h = h; last.kana += k; last.note.push(k === 'ん' ? 'n' : 't'); } else bad.push(k); long = false; return; }
      const e = KT[k]; if (!e) { bad.push(k); long = false; return; }
      const cand = i && !long && ({ 'あ': 'a', 'い': 'i', 'う': 'uo', 'え': 'e', 'お': 'o' }[k] || '').includes(pv || '-');
      if (cand) { const L = over && i in over ? over[i] : !sepGuess(m, i); if (L) { last.kana += k; last.note.push('long'); last.li = i; long = true; return; } }
      long = false; const mid = out.length > 0, o = { h: mid ? e[1] : e[0], kana: k, note: [] }; if (!mid && e[0] !== e[1]) o.note.push('head'); if (mid && e[0] !== e[1]) o.note.push('mid'); if (cand) o.li = i; out.push(o);
    });
    return { out, bad, s: out.map(o => o.h).join('') };
  }

  // ================= ② 自分の名前 =================
  const NM = { sei: '', mei: 'さくら', over: [{}, {}], sty: 0, rows: [], t: 0, all: [], done: false, hit: 0 };
  function nameCalc() { NM.rows = [NM.sei, NM.mei].map((s, i) => ({ src: s, i, r: toHangul(s, NM.over[i]) })).filter(q => q.src.trim() && q.r.out.length); NM.all = []; NM.rows.forEach((q, ri) => q.r.out.forEach((o, ci) => NM.all.push({ ri, ci, h: o.h, kana: o.kana, o }))); }
  const nameEnd = () => NM.all.length * .62 + .6;
  function nameGo() { nameCalc(); NM.t = 0; NM.done = false; NM.snd = -1; NM.hit = 0; nameUi(); }
  function nameLay(w, h, top) { const n = Math.max(1, ...NM.rows.map(q => q.r.out.length)), R = Math.max(1, NM.rows.length), bw = w * .86, bh = h * (R > 1 ? .56 : .42), c = Math.min(bw * .9 / n, bh * .84 / R / 1.22, w * .4), H2 = R * c * 1.24, by = top + (h - top) * .46 - bh / 2; return { c, bx: (w - bw) / 2, by, bw, bh, pos: a => { const len = NM.rows[a.ri].r.out.length; return [w / 2 - len * c / 2 + a.ci * c, by + bh / 2 - H2 / 2 + a.ri * c * 1.24 + c * .22]; } }; }
  function plate(g, L, sty, t) {   // 名札・紙・のれんの地
    const { bx, by, bw, bh } = L;
    if (sty === 0) { g.save(); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 24; g.shadowOffsetY = 14; g.fillStyle = '#5a3114'; rr(g, bx, by, bw, bh, 14); g.fill(); g.restore(); g.save(); rr(g, bx, by, bw, bh, 14); g.clip(); wood(g, bx, by, bw, bh, '#e7bd80', '#c08a48', 61); g.fillStyle = lg(g, bx, by, bx + bw, by + bh, 'rgba(255,244,214,.5)', 'rgba(255,244,214,0)', 'rgba(90,40,8,.25)'); g.fillRect(bx, by, bw, bh); g.restore(); g.strokeStyle = 'rgba(255,240,205,.8)'; g.lineWidth = 2; rr(g, bx + 1.5, by + 1.5, bw - 3, bh - 3, 13); g.stroke(); g.strokeStyle = 'rgba(110,56,16,.55)'; g.lineWidth = 2; rr(g, bx + 10, by + 10, bw - 20, bh - 20, 8); g.stroke(); for (const x of [bx + 22, bx + bw - 22]) { g.fillStyle = '#7a4a1e'; el(g, x, by + 21, 6); g.fill(); g.fillStyle = '#2a1405'; el(g, x, by + 21.5, 4); g.fill(); } }
    else if (sty === 1) { g.save(); g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 20; g.shadowOffsetY = 12; g.fillStyle = '#f7efdc'; rr(g, bx, by, bw, bh, 3); g.fill(); g.restore(); const r = mulb(4); for (let i = 0; i < 140; i++) { g.strokeStyle = `rgba(${r() < .5 ? '150,120,80' : '255,255,255'},${.08 + r() * .16})`; g.lineWidth = .8; const x = bx + r() * bw, y = by + r() * bh; g.beginPath(); g.moveTo(x, y); g.lineTo(Math.min(bx + bw, x + r() * 22), y + r() * 8 - 4); g.stroke(); } }
    else { const n = Math.max(3, Math.min(5, NM.all.length)), pw = bw / n; g.strokeStyle = '#7a4a1e'; g.lineWidth = 9; g.lineCap = 'round'; g.beginPath(); g.moveTo(bx - 14, by - 6); g.lineTo(bx + bw + 14, by - 6); g.stroke(); g.strokeStyle = 'rgba(255,220,160,.6)'; g.lineWidth = 2; g.beginPath(); g.moveTo(bx - 14, by - 8.5); g.lineTo(bx + bw + 14, by - 8.5); g.stroke(); for (let i = 0; i < n; i++) { const x = bx + i * pw, s = RM ? 0 : Math.sin(t * 1.5 + i * .8) * 5; g.fillStyle = lg(g, x, 0, x + pw, 0, '#1c4d6e', '#2b6c92', '#235c80', '#143b57'); g.beginPath(); g.moveTo(x + 1, by - 6); g.lineTo(x + pw - 1, by - 6); g.bezierCurveTo(x + pw - 1, by + bh * .4, x + pw - 1 + s, by + bh * .8, x + pw - 1 + s, by + bh); g.quadraticCurveTo(x + pw / 2 + s, by + bh + 6, x + 1 + s, by + bh); g.bezierCurveTo(x + 1 + s, by + bh * .8, x + 1, by + bh * .4, x + 1, by - 6); g.fill(); g.fillStyle = 'rgba(255,255,255,.06)'; g.fillRect(x + pw * .3, by - 4, pw * .16, bh); g.fillStyle = 'rgba(0,0,0,.14)'; g.fillRect(x + pw * .8, by - 4, pw * .16, bh); g.fillStyle = '#1c4d6e'; g.fillRect(x + pw * .2, by - 13, pw * .14, 12); g.fillRect(x + pw * .66, by - 13, pw * .14, 12); } }
  }
  function sealDraw(g, x, y, R, a) {   // 朱の丸いはんこ
    const rows = NM.rows.map(q => q.r.s), n = Math.max(...rows.map(s => s.length)), k = rows.length, s = Math.min(R * 1.62 / Math.hypot(n, k) , R * 1.05 / Math.max(1, k * .82)); const c = mk(R * 2 + 8, R * 2 + 8), q = c.getContext('2d'), o = R + 4; q.fillStyle = '#c8331f'; el(q, o, o, R); q.fill(); q.strokeStyle = '#f7efdc'; q.lineWidth = R * .035; el(q, o, o, R * .9); q.stroke(); rows.forEach((w, i) => word(q, w, o, o + (i - (k - 1) / 2) * s * 1.06, s, '#f7efdc', 0, 1.15)); q.globalCompositeOperation = 'destination-out'; const r = mulb(17); for (let i = 0; i < 260; i++) { q.globalAlpha = r() * .5; el(q, r() * R * 2, r() * R * 2, r() * R * .018 + .4); q.fill(); } g.save(); g.globalAlpha = a; g.translate(x, y); g.rotate(-.06); g.drawImage(c, -o, -o); g.restore();
  }
  function stampTool(g, x, y, R) { g.save(); g.translate(x, y); g.fillStyle = lg(g, -R, 0, R, 0, '#3b1d0c', '#a8642e', '#d9a05e', '#7c4218', '#371a0a'); rr(g, -R, -R * 1.75, R * 2, R * 1.75, R * .16); g.fill(); rr(g, -R * .62, -R * 3.1, R * 1.24, R * 1.5, R * .5); g.fill(); g.fillStyle = 'rgba(255,230,180,.35)'; rr(g, -R * .2, -R * 2.95, R * .2, R * 2.8, R * .1); g.fill(); g.fillStyle = '#a82313'; g.fillRect(-R, -R * .14, R * 2, R * .14); g.restore(); }
  function nameArt(g, w, h, top, sty, t, live) {
    const L = nameLay(w, h, top), end = nameEnd(), seal = sty === 1 ? t - end - .15 : -1, sR = Math.min(L.bh * .44, L.bw * .3); plate(g, L, sty, T);
    const fade = sty === 1 ? clamp(1 - (seal - .1) * 4, 0, 1) : 1;
    NM.all.forEach((a, i) => {
      const t0 = i * .62, [x, y] = L.pos(a), c = L.c, s = c * .84, X = x + (c - s) / 2, Y = y, D3 = syl(decomp(a.h)), u = t - t0; if (u < 0) return; g.save(); g.globalAlpha = fade;
      txt(g, a.kana, x + c / 2, y - c * .1, Math.min(15, c * .19) * (live ? 1 : w / 520), sty === 2 ? '#cfe6ee' : '#7a4416');
      const landed = u - .62, sq = landed > 0 && landed < .3 ? Math.sin(landed / .3 * PI) * .09 : 0; g.translate(X + s / 2, Y + s); g.scale(1 + sq, 1 - sq); g.translate(-X - s / 2, -Y - s);
      D3.forEach((q, k) => { const v = clamp((u - k * .13) / .4, 0, 1); if (v <= 0) return; const B = absP(q.P, X, Y, s), dir = i % 2 ? 1 : -1, sx = w / 2 + dir * w * (.2 + .22 * k), A = absP(tileP(q.j), sx - s * .5, h * .9, s), e = sm(0, 1, v), P = mixP(A, B, e), up = Math.sin(v * PI) * h * .1; const col = sty === 2 ? ['#fff7e4', '#b9c9c9', '#ffffff'] : LACQ[q.r]; solid(g, mixP(P, P, 0), 0, -up, 1, lwOf(q.j, q.r) * s, col, s * (sty === 2 ? .012 : .035) + up * .03, { x: s * .03 + up * .1, y: s * .04 + up * .3, b: s * .05, a: .3 }, [X, Y - up, s]); }); g.restore();
    });
    if (seal > 0) { const cx0 = w / 2, cy0 = L.by + L.bh / 2, hit = .34; if (seal > hit) sealDraw(g, cx0, cy0, sR, clamp((seal - hit) * 20, 0, .96)); if (live) { const dn = seal < hit ? Math.pow(seal / hit, 2.4) : seal < .62 ? 1 : 1 - sm(.62, 1.15, seal); if (seal < 1.15) stampTool(g, cx0, cy0 + sR * .1 - (1 - dn) * h * .9, sR * .98); } }
    return L;
  }
  function nameBack(g) { sky(g, H * .7); houses(g, H * .72, 130, 55, .5, '#26404c'); houses(g, H * .74, 74, 60, .6, '#1b2f3a'); const y = H * .73; wood(g, 0, y, W, H - y, '#8a5528', '#41230f', 71); g.fillStyle = 'rgba(255,214,150,.6)'; g.fillRect(0, y, W, 2); light(g, W / 2, H * .5, W * .7, '255,176,90', .5); awning(g, -6, -8, W + 12, H * .105, CLOTH[1], 0); g.fillStyle = lg(g, 0, H * .1, 0, H * .2, 'rgba(10,6,2,.5)', 'rgba(10,6,2,0)'); g.fillRect(0, H * .12, W, H * .1); }
  function nameDraw(g, dt) {
    NM.t += dt; const e0 = nameEnd(); g.drawImage(bg('name', nameBack), 0, 0, W, H); NM.all.forEach((a, i) => { if (NM.snd < i && NM.t > i * .62 + .55) { NM.snd = i; SFX.snap(i % 4); const L = nameLay(W, H, H * .1), [x, y] = L.pos(a); burst(x + L.c / 2, y + L.c * .5, 9, null, 110); } });
    if (NM.sty !== 2) { const L = nameLay(W, H, H * .1); if (NM.sty === 0) { g.strokeStyle = '#8a6a3c'; g.lineWidth = 4; g.beginPath(); for (const x of [L.bx + 22, L.bx + L.bw - 22]) { g.moveTo(x, 0); g.lineTo(x, L.by + 20); } g.stroke(); } }
    nameArt(g, W, H, H * .1, NM.sty, NM.t, true); const hit = e0 + .15 + .34; if (NM.sty === 1 && NM.hit === 0 && NM.t > hit) { NM.hit = 1; SFX.stamp(); shake = RM ? 0 : 1; burst(W / 2, H * .5, 22, '255,120,90', 190); }
    const fin = e0 + (NM.sty === 1 ? 1.2 : 0); if (!NM.done && NM.t > fin && NM.all.length) { NM.done = true; if (NM.sty !== 1) SFX.done(); speak(NM.rows.map(q => q.r.s).join(' ')); nameUi(); }
    parts(g, dt); if (!NM.all.length) txt(g, '下に、ひらがなで入れてね', W / 2, H * .45, 16, '#7a4416');
  }
  const NOTE = { head: 'ことばの始まりは、息の弱い形', mid: '2文字目からは、息の強い形', n: '「ん」は、下に ㄴ', t: '「っ」は、下に ㅅ', long: 'のばす音は、書かない' };
  function nameUi() {
    $('nmOut').innerHTML = NM.rows.length ? `<b lang="ko">${NM.rows.map(q => q.r.s).join(' ')}</b>` : '<b>―</b>'; const ns = new Set(); NM.all.forEach(a => a.o.note.forEach(n => ns.add(n)));
    $('nmTab').innerHTML = NM.all.map(a => { const d = decomp(a.h); return `<li><span>${a.kana}</span><b lang="ko">${a.h}</b><small lang="ko"><i class="l">${CHO[d.l]}</i><i class="v">${JUNG[d.v]}</i>${d.t ? `<i class="t">${JONG[d.t]}</i>` : ''}</small></li>`; }).join('');
    $('nmWhy').innerHTML = [...ns].map(n => `<li>${NOTE[n]}</li>`).join('');
    const L = []; NM.rows.forEach(q => q.r.out.forEach((o, k) => { if (o.li !== undefined) { const isL = o.note.includes('long'), prev = isL ? o.kana : q.r.out[k - 1].kana.slice(-2) + o.kana[0]; L.push(`<button type="button" data-r="${q.i}" data-k="${o.li}" data-v="${isL ? 0 : 1}">「${prev}」を <b>${isL ? 'のばす音' : '1つずつ'}</b> と読んだ → 切りかえる</button>`); } })); $('nmLong').innerHTML = L.join('');
    const bad = [NM.sei, NM.mei].flatMap((s, i) => s.trim() ? toHangul(s, NM.over[i]).bad : []); $('nmBad').hidden = !bad.length; $('nmBad').textContent = bad.length ? `「${[...new Set(bad)].join('・')}」は、日本語の表にのっていない音か文字なので、とばしました。ひらがなで入れてください（漢字は読めません）。「てぃ」「ふぁ」「ゔ」なども、表にはありません。` : ''; $('nmSave').disabled = !NM.all.length;
    if (mode === 'name') $('hgHint').innerHTML = NM.all.length ? `${NM.rows.map(q => q.src).join(' ')} は、<b lang="ko">${NM.rows.map(q => q.r.s).join(' ')}</b>。部品 ${NM.all.reduce((a, b) => a + syl(decomp(b.h)).length, 0)}個で できています。` : '下のわくに、名前をひらがなで入れよう。';
  }
  const nmIn = () => { const f = v => v.slice(0, 10); const a = f($('nmSei').value), b = f($('nmMei').value); if (a !== NM.sei) NM.over[0] = {}; if (b !== NM.mei) NM.over[1] = {}; NM.sei = a; NM.mei = b; };
  $('nmGo').addEventListener('click', () => { nmIn(); nameGo(); showStage(); kick(); }); ['nmSei', 'nmMei'].forEach(id => $(id).addEventListener('keydown', e => { if (e.key === 'Enter' && !e.isComposing) { nmIn(); nameGo(); e.target.blur(); showStage(); kick(); } }));
  $('nmSty').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; NM.sty = +b.dataset.s; $('nmSty').querySelectorAll('button').forEach(q => q.classList.toggle('on', q === b)); nmIn(); nameGo(); showStage(); kick(); });
  $('nmLong').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; NM.over[+b.dataset.r][+b.dataset.k] = b.dataset.v === '1'; nameGo(); kick(); });
  $('nmSay').addEventListener('click', () => speak(NM.rows.map(q => q.r.s).join(' '), true));
  function nameCard() { const w = 1080, h = 1080, c = mk(w, h), g = c.getContext('2d'), kW = W, kH = H, kT = T; g.fillStyle = lg(g, 0, 0, 0, h, '#0f2436', '#28505a', '#c98a4c'); g.fillRect(0, 0, w, h); W = w; H = h; try { houses(g, h * .8, 300, 55, .5, '#26404c'); g.fillStyle = 'rgba(8,16,26,.35)'; g.fillRect(0, 0, w, h); wood(g, 0, h * .8, w, h * .2, '#8a5528', '#41230f', 71); light(g, w / 2, h * .5, w * .6, '255,184,100', .7); T = 0; bulbs(g, -10, 70, w * .5, 40, 40, 9, () => 1, 0); bulbs(g, w * .5, 40, w + 10, 80, 40, 9, () => 1, 0); nameArt(g, w, h, h * .06, NM.sty, 999, false); } finally { W = kW; H = kH; T = kT; } txt(g, `${NM.rows.map(q => q.src).join(' ')}　＝　ハングルの名前`, w / 2, h * .885, 38, '#fff2d6'); txt(g, 'シミュラボ shimulabo.com', w / 2, h * .95, 27, '#f0cf9a'); return c; }
  $('nmSave').addEventListener('click', () => { const b = $('nmSave'), o = '📷 画像で保存'; nameCard().toBlob(bl => { if (!bl) { b.textContent = '保存できませんでした'; return; } const a = document.createElement('a'); a.href = URL.createObjectURL(bl); a.download = 'hangul-name.png'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); b.textContent = '保存しました'; setTimeout(() => b.textContent = o, 1800); }, 'image/png'); });

  // ================= ③ 口の形（横から見た断面。400×400 の箱でかく） =================
  const MO = { f: 0, s: 0, t: 0, pop: 1, quiz: null, qn: 0, qok: 0, ans: '' , tg: null };
  // 舌：先 → 背 → 根 → 底。どの形も同じ点の数
  const TG = {
    rest: [[126, 222], [142, 206], [172, 197], [208, 194], [242, 202], [268, 226], [280, 268], [276, 312], [226, 318], [172, 288], [138, 250]],
    g: [[140, 232], [154, 216], [180, 198], [210, 170], [240, 147], [270, 168], [288, 222], [284, 312], [228, 318], [176, 292], [148, 256]],
    n: [[124, 178], [136, 186], [148, 212], [186, 220], [226, 220], [260, 236], [280, 270], [278, 312], [226, 318], [168, 296], [130, 250]],
    s: [[122, 196], [138, 190], [168, 190], [206, 194], [242, 204], [268, 228], [280, 268], [276, 312], [226, 318], [172, 290], [134, 242]],
    j: [[126, 190], [142, 178], [170, 171], [206, 182], [242, 202], [268, 228], [280, 268], [276, 312], [226, 318], [172, 288], [136, 240]]
  };
  const curve = (g, P, close) => { const n = P.length; g.beginPath(); g.moveTo(...P[0]); for (let i = 0; i < (close ? n : n - 1); i++) { const a = P[(i - 1 + n) % n], b = P[i], c = P[(i + 1) % n], d = P[(i + 2) % n], A = close || i ? a : b, E2 = close || i < n - 2 ? d : c; g.bezierCurveTo(b[0] + (c[0] - A[0]) / 6, b[1] + (c[1] - A[1]) / 6, c[0] - (E2[0] - b[0]) / 6, c[1] - (E2[1] - b[1]) / 6, c[0], c[1]); } if (close) g.closePath(); };
  function headBack(g) {   // うごかない所（石こう模型のような色）
    g.save(); g.beginPath(); g.moveTo(420, -112); g.bezierCurveTo(300, -122, 158, -96, 128, -10); g.bezierCurveTo(112, 20, 98, 40, 104, 74); g.bezierCurveTo(98, 100, 66, 128, 56, 144); g.bezierCurveTo(50, 158, 64, 164, 86, 163); g.bezierCurveTo(90, 168, 84, 172, 80, 176); g.lineTo(120, 200); g.lineTo(120, 230); g.bezierCurveTo(120, 262, 130, 300, 190, 322); g.bezierCurveTo(214, 336, 214, 370, 208, 410); g.lineTo(420, 410); g.closePath();
    g.shadowColor = 'rgba(30,10,0,.45)'; g.shadowBlur = 22; g.shadowOffsetX = -6; g.shadowOffsetY = 8; g.fillStyle = lg(g, 50, -60, 420, 380, '#f7e8cd', '#e9cfa6', '#cda679'); g.fill(); g.restore(); g.strokeStyle = 'rgba(255,252,240,.9)'; g.lineWidth = 3; g.beginPath(); g.moveTo(420, -112); g.bezierCurveTo(300, -122, 158, -96, 128, -10); g.bezierCurveTo(112, 20, 98, 40, 104, 74); g.bezierCurveTo(98, 100, 66, 128, 56, 144); g.stroke();
    // 切り口（こい色）：鼻の穴・のど
    const cav = lg(g, 100, 60, 330, 330, '#8d4638', '#6a2a24', '#481713'); g.fillStyle = cav; g.beginPath(); g.moveTo(80, 152); g.bezierCurveTo(100, 100, 150, 66, 226, 66); g.bezierCurveTo(300, 70, 330, 110, 334, 170); g.lineTo(334, 330); g.lineTo(326, 412); g.lineTo(286, 412); g.lineTo(290, 330); g.lineTo(292, 214); g.bezierCurveTo(290, 170, 270, 136, 214, 120); g.bezierCurveTo(170, 118, 130, 138, 112, 152); g.closePath(); g.fill();
    g.strokeStyle = '#d98a76'; g.lineWidth = 7; g.lineCap = 'round'; for (const q of [[130, 128, 170, 98, 234, 100], [152, 106, 180, 84, 244, 84]]) { g.beginPath(); g.moveTo(q[0], q[1]); g.quadraticCurveTo(q[2], q[3], q[4], q[5]); g.stroke(); } g.strokeStyle = 'rgba(255,224,206,.6)'; g.lineWidth = 2; for (const q of [[130, 126, 170, 96, 234, 98], [152, 104, 180, 82, 244, 82]]) { g.beginPath(); g.moveTo(q[0], q[1]); g.quadraticCurveTo(q[2], q[3], q[4], q[5]); g.stroke(); }
    g.fillStyle = cav; g.beginPath(); g.moveTo(100, 184); g.bezierCurveTo(116, 160, 150, 146, 200, 142); g.bezierCurveTo(250, 144, 280, 170, 296, 220); g.lineTo(330, 330); g.lineTo(286, 380); g.lineTo(180, 322); g.bezierCurveTo(130, 290, 118, 250, 104, 214); g.closePath(); g.fill();
    // 上あご（かたい所）
    g.fillStyle = lg(g, 0, 120, 0, 176, '#f6c9ae', '#dd8f77', '#b85f4d'); g.beginPath(); g.moveTo(84, 168); g.bezierCurveTo(108, 146, 150, 124, 214, 118); g.lineTo(222, 143); g.bezierCurveTo(176, 146, 140, 158, 128, 178); g.lineTo(112, 176); g.closePath(); g.fill(); g.strokeStyle = 'rgba(255,236,220,.7)'; g.lineWidth = 2; g.beginPath(); g.moveTo(222, 143); g.bezierCurveTo(176, 146, 140, 158, 128, 178); g.stroke();
    // のどの後ろのかべ・気管と食道
    g.fillStyle = lg(g, 326, 0, 372, 0, '#d98a76', '#efc2a6', '#d9ab86'); g.beginPath(); g.moveTo(330, 120); g.bezierCurveTo(346, 200, 344, 300, 338, 412); g.lineTo(372, 412); g.lineTo(372, 130); g.closePath(); g.fill();
  }
  const LIPU = [[88, 164], [74, 172], [66, 183], [72, 192], [88, 192], [102, 184], [104, 172]], LIPD = [[104, 206], [88, 200], [72, 200], [66, 208], [72, 220], [88, 230], [106, 226]];
  function headFront(g, ts, lip, vel, jaw, hl) {
    // 下あご・歯・くちびる（jaw = 下がる量）
    const J = jaw * 9; g.save(); g.translate(0, J); g.fillStyle = lg(g, 70, 220, 200, 330, '#f7e3c6', '#e0bd90'); g.beginPath(); g.moveTo(88, 224); g.bezierCurveTo(78, 238, 92, 246, 86, 262); g.bezierCurveTo(80, 284, 96, 304, 124, 304); g.bezierCurveTo(170, 312, 200, 322, 216, 344 - J); g.lineTo(236, 326 - J); g.bezierCurveTo(180, 304, 140, 280, 126, 236); g.lineTo(120, 214); g.lineTo(104, 214); g.closePath(); g.fill(); g.strokeStyle = 'rgba(255,250,236,.85)'; g.lineWidth = 2.5; g.beginPath(); g.moveTo(88, 224); g.bezierCurveTo(78, 238, 92, 246, 86, 262); g.bezierCurveTo(80, 284, 96, 304, 124, 304); g.stroke(); tooth(g, 112, 224, -1, hl === 's'); g.restore();
    g.save(); g.shadowColor = 'rgba(40,6,4,.5)'; g.shadowBlur = 9; curve(g, ts, true); g.fillStyle = lg(g, 120, 150, 260, 320, '#f39a8c', '#d95f58', '#a5363a'); g.fill(); g.restore(); g.save(); curve(g, ts, true); g.clip(); g.strokeStyle = 'rgba(255,226,214,.75)'; g.lineWidth = 9; curve(g, ts.slice(0, 7).map(p => [p[0] + 3, p[1] + 8])); g.stroke(); const r = mulb(6); for (let i = 0; i < 60; i++) { g.fillStyle = 'rgba(130,30,34,.18)'; el(g, 130 + r() * 140, 160 + r() * 130, 1.5); g.fill(); } g.restore();
    if (hl === 'g' || hl === 'n') { g.save(); g.globalAlpha = .5 + .3 * Math.sin(T * 5); g.strokeStyle = '#ffe27a'; g.lineWidth = 5; g.lineCap = 'round'; curve(g, hl === 'g' ? ts.slice(2, 8) : ts.slice(0, 6)); g.stroke(); g.restore(); }
    tooth(g, 118, 172, 1, hl === 's');
    // やわらかい上あご（vel=1 で上がって鼻への道をふさぐ）
    const vy = lerp(26, 0, vel), vx = lerp(-4, 22, vel); g.save(); g.shadowColor = 'rgba(40,6,4,.5)'; g.shadowBlur = 7; g.fillStyle = lg(g, 210, 116, 300, 200, '#f2bda4', '#d47865', '#a94a42'); g.beginPath(); g.moveTo(212, 118); g.bezierCurveTo(248, 118, 278 + vx, 128 + vy * .4, 296 + vx, 158 + vy); g.bezierCurveTo(300 + vx, 178 + vy, 290 + vx * .6, 190 + vy, 284 + vx * .6, 176 + vy); g.bezierCurveTo(272, 154 + vy * .3, 250, 145, 220, 143); g.closePath(); g.fill(); g.restore();
    for (const [P, dy] of [[LIPU, lip * 6], [LIPD, J - lip * 5]]) { g.save(); g.translate(0, dy); curve(g, P, true); g.fillStyle = lg(g, 64, 166, 104, 228, '#e8907c', '#c95b4e', '#a03c38'); g.fill(); g.strokeStyle = 'rgba(255,226,212,.75)'; g.lineWidth = 2; g.beginPath(); g.moveTo(...P[1]); g.quadraticCurveTo(P[2][0] - 2, P[2][1], ...P[3]); g.stroke(); g.restore(); }
  }
  function tooth(g, x, y, d, hl) { g.save(); g.translate(x, y); g.scale(1, d); g.fillStyle = lg(g, -9, 0, 9, 0, '#fffdf4', '#f7efdb', '#cdbb99'); g.beginPath(); g.moveTo(-7, -6); g.quadraticCurveTo(-11, 14, -3, 24); g.quadraticCurveTo(1, 26, 3, 20); g.quadraticCurveTo(9, 8, 8, -6); g.closePath(); g.fill(); g.strokeStyle = hl ? '#ffd34e' : 'rgba(120,80,40,.5)'; g.lineWidth = hl ? 3 : 1; g.stroke(); g.restore(); }
  const SHOW = { g: { P: [[166, 158], [270, 150], [288, 264]], }, n: { P: [[124, 172], [132, 226], [252, 226]] }, m: { P: [[58, 164], [112, 164], [112, 230], [58, 230], [58, 164], [62, 164]] }, s: { P: [[116, 162], [112, 184], [92, 218]], Q: [[114, 180], [140, 218]] }, o: { o: [312, 262, 26] } };
  const fam = () => MOUTH[MO.f], cur = () => fam().s[MO.s];
  function mouthDraw(g, dt) {
    MO.t += dt; const F = fam(), q = cur(), k = F.k, cyc = 3.6, t = MO.t % cyc, sc = wide ? Math.min(H / 400, W * .56 / 400) : W / 400, oy = wide ? (H - 400 * sc) / 2 : H * .235, ox = wide ? 0 : 0;
    g.drawImage(bg('mouth', b => { b.fillStyle = lg(b, 0, 0, W, H, '#123c44', '#1d5557', '#d08c4e'); b.fillRect(0, 0, W, H); const r = mulb(12); for (let i = 0; i < 16; i++) light(b, r() * W, r() * H, 16 + r() * 50, r() < .6 ? '255,190,110' : '120,220,200', .1 + r() * .16); b.save(); b.beginPath(); b.rect(0, 0, wide ? W * .575 : W, H); b.clip(); b.translate(ox, oy); b.scale(sc, sc); headBack(b); b.restore(); if (!wide) { b.fillStyle = lg(b, 0, H * .94, 0, H, 'rgba(18,40,44,0)', 'rgba(18,40,44,.55)'); b.fillRect(0, H * .9, W, H * .1); } }), 0, 0, W, H);
    // 動き： 0〜.7 近づく → 〜1.7 そのまま（形を見せる）→ はなす
    const cl = sm(.1, .7, t) * (1 - sm(2.2, 2.42, t)), nasal = k === 'n' || k === 'm' ? (MO.s === 0) : k === 'o' && MO.s === 0, pose = k === 'g' ? 'g' : k === 'n' ? 'n' : k === 's' ? (MO.s ? 'j' : 's') : 'rest', ts = TG.rest.map((p, i) => [lerp(p[0], TG[pose][i][0], cl), lerp(p[1], TG[pose][i][1], cl)]), jaw = k === 'm' ? 1 - cl : .55 - (k === 'g' ? 0 : cl * .4) + (t > 2.3 ? .35 * (1 - sm(2.9, 3.5, t)) : 0), lip = k === 'm' ? cl : 0;
    ts.forEach((p, i) => { p[1] += jaw * 6 * (i < 4 || i > 8 ? 1 : .3) * (pose === 'rest' || cl < .5 ? 1 : 0); });
    g.save(); if (wide) { g.beginPath(); g.rect(0, 0, W * .575, H); g.clip(); } g.translate(ox, oy); g.scale(sc, sc);
    // 息
    const pow = q.air, open = t > 2.25 && t < 2.25 + .35 + pow * .7; if (MO.air === undefined) MO.air = []; const A = MO.air; if (nasal && k !== 'o' ? t > .8 && t < 2.6 : k === 'o' && MO.s === 0 ? false : k === 's' && MO.s === 0 ? t > .7 && t < 2.3 : open) { MO.acc = (MO.acc || 0) + dt * (nasal ? 26 : k === 's' && !MO.s ? 34 : 60 + pow * 150); while (MO.acc > 1 && A.length < 160) { MO.acc--; A.push({ u: 0, v: (nasal ? .55 : k === 's' && !MO.s ? .6 : .8 + pow * .8) * (.8 + rnd() * .4), o: rnd() - .5, n: nasal, s: rnd() * 6 }); } }
    headFront(g, ts, lip, nasal ? 0 : 1, jaw, cl > .85 ? k : '');
    const PM = [[308, 372], [306, 280], [288, 200], [236, 166], [176, 170], [118, 192], [40, 196], [-40, 190]], PN = [[308, 372], [308, 250], [316, 170], [270, 104], [190, 88], [112, 118], [70, 170], [20, 230]], at = (P, u) => { const f = clamp(u, 0, .999) * (P.length - 1), i = f | 0, e = f - i, a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(P.length - 1, i + 2)], h = (n) => .5 * (2 * b[n] + (c[n] - a[n]) * e + (2 * a[n] - 5 * b[n] + 4 * c[n] - d[n]) * e * e + (3 * b[n] - a[n] - 3 * c[n] + d[n]) * e * e * e); return [h(0), h(1)]; };
    for (let i = A.length - 1; i >= 0; i--) { const p = A[i]; p.u += p.v * dt; if (p.u >= 1) { A.splice(i, 1); continue; } const [x, y] = at(p.n ? PN : PM, p.u), sp = p.u > .7 ? (p.u - .7) * 130 : 7, a = Math.min(1, (1 - p.u) * 3) * .85; g.globalAlpha = a; const R = 5 + (p.u > .7 ? (p.u - .7) * 22 : 0); g.drawImage(glow('190,240,255'), x - R * 1.6, y + p.o * sp - R * 1.6, R * 3.2, R * 3.2); g.globalAlpha = 1; }
    // のどのふるえ（声）
    if ((nasal && t > .8 && t < 2.6) || (k === 'o' && MO.s === 0)) { g.strokeStyle = 'rgba(255,226,122,.75)'; g.lineWidth = 2.5; for (let i = 0; i < 3; i++) { const u = (T * 1.4 + i / 3) % 1; g.globalAlpha = 1 - u; g.beginPath(); g.arc(308, 366, 8 + u * 22, -2.3, -.8); g.stroke(); } g.globalAlpha = 1; }
    // 形をなぞる光の線
    const S = SHOW[k], sh = MO.quiz && !MO.ans ? 0 : clamp((t - .8) * 2.2, 0, 1) * (1 - sm(2.15, 2.4, t)); if (sh > 0) { g.save(); g.lineCap = 'round'; g.lineJoin = 'round'; for (const [w, c] of [[17, 'rgba(60,16,0,.45)'], [11, '#ffcf3f'], [4, '#fff6cf']]) { g.strokeStyle = c; g.lineWidth = w; const Ls = S.o ? [] : [S.P].concat(S.Q ? [S.Q] : []); if (S.o) { g.beginPath(); g.arc(...S.o, -PI / 2, -PI / 2 + TAU * sh); g.stroke(); } Ls.forEach(P => { let L = 0; for (let i = 1; i < P.length; i++) L += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); let r = L * sh; g.beginPath(); g.moveTo(...P[0]); for (let i = 1; i < P.length && r > 0; i++) { const d = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]), e = Math.min(1, r / d); g.lineTo(lerp(P[i - 1][0], P[i][0], e), lerp(P[i - 1][1], P[i][1], e)); r -= d; } g.stroke(); }); } g.restore(); }
    if (!MO.quiz) { const lb = { g: ['のどのほう', 330, 34], n: 0 }; }
    g.restore();
    // 右上の、できあがる文字
    const cs = wide ? Math.min(W * .3, 230) : H * .205, X = wide ? W * .79 - cs / 2 : W - cs - 14, Y = wide ? H * .14 : 12; MO.pop = Math.min(1, MO.pop + dt * 2.4); g.save(); g.shadowColor = 'rgba(0,0,0,.45)'; g.shadowBlur = 16; g.shadowOffsetY = 8; rr(g, X, Y, cs, cs, 14); g.fillStyle = '#fff4d8'; g.fill(); g.restore(); g.strokeStyle = '#c98a3c'; g.lineWidth = 3; rr(g, X + 1.5, Y + 1.5, cs - 3, cs - 3, 13); g.stroke();
    if (MO.quiz && !MO.ans) txt(g, '？', X + cs / 2, Y + cs / 2, cs * .55, '#c98a3c'); else { const e = back(MO.pop), z = cs * .8; g.save(); g.translate(X + cs / 2, Y + cs / 2); g.scale(e, e); solid(g, consP(q.j, [.16, .16, .68, .68]), -z / 2, -z / 2, z, .11, LACQ.l, z * .05, { x: 4, y: 5, b: 6 }); g.restore(); }
    if (wide) { const tx = W * .79; txt(g, MO.quiz ? 'どの文字の口？' : F.n, tx, Y + cs + 34, 19, '#fff2d6', 'center', 'rgba(20,30,30,.5)'); F.s.forEach((z, i) => { if (MO.quiz) return; const s = 62, x = tx - F.s.length * (s + 12) / 2 + i * (s + 12) + 6, y = Y + cs + 62; g.globalAlpha = i <= MO.s ? 1 : .35; rr(g, x, y, s, s, 10); g.fillStyle = i === MO.s ? '#ffe7ae' : '#f3e3c2'; g.fill(); solid(g, consP(z.j, [.2, .2, .6, .6]), x, y, s, .1, LACQ.l, 2.5); g.globalAlpha = 1; }); }
    else { const w = MO.quiz ? 'どの文字の口？' : F.n; g.font = `800 15px ${FN}`; const tw = g.measureText(w).width + 24; rr(g, 12, 12, tw, 32, 16); g.fillStyle = 'rgba(12,34,36,.72)'; g.fill(); txt(g, w, 12 + tw / 2, 29, 15, '#ffe7ae'); if (!MO.quiz) { F.s.forEach((z, i) => { const s = 40, x = 12 + i * 47, y = 52; rr(g, x, y, s, s, 8); g.fillStyle = i === MO.s ? '#ffe7ae' : i < MO.s ? '#efe0c0' : '#3d6163'; g.fill(); g.globalAlpha = i <= MO.s ? 1 : .8; solid(g, consP(z.j, [.2, .2, .6, .6]), x, y, s, .1, LACQ.l, 1.6); g.globalAlpha = 1; }); } }
    parts(g, dt);
  }
  function mouthUi() {
    const F = fam(), q = cur(), z = MO.quiz; $('moBase').innerHTML = MOUTH.map((f, i) => `<button type="button" data-i="${i}" lang="ko" class="${(!z && i === MO.f) ? 'on' : ''}${z && MO.ans && i === MO.f ? ' good' : ''}${z && MO.ans === 'n' + i ? ' bad' : ''}">${f.s[0].j}</button>`).join('');
    $('moPlus').disabled = !!z || F.s.length < 2; $('moPlus').textContent = MO.s < F.s.length - 1 ? `画をたす（${F.s[MO.s].j} → ${F.s[MO.s + 1].j}）` : `はじめの ${F.s[0].j} にもどす`; $('moPlus').hidden = !!z; $('moQ').textContent = z ? (MO.ans ? (MO.qn >= 5 ? 'おわる' : 'つぎの口 ▶') : 'クイズをやめる') : '🎯 口だけ見て あてるクイズ';
    if (mode === 'kuchi') $('hgHint').innerHTML = z ? (MO.ans ? (MO.ans === 'ok' ? `正解！ ` : `ざんねん。これは <b lang="ko">${F.s[0].j}</b> の口です。`) + F.d + `（${MO.qok}／${MO.qn}）${MO.qn >= 5 ? ` 5問中 <b>${MO.qok}問</b> 正解。さいこう ${SV.qz}問。` : ''}` : `${MO.qn + 1}問目：この口の形から生まれた文字は、どれ？`) : (MO.s ? q.d : F.d);
  }
  function quizNext() { MO.ans = ''; let i; do { i = rnd() * MOUTH.length | 0; } while (i === MO.last); MO.last = i; MO.f = i; MO.s = 0; MO.t = 0; MO.air = []; mouthUi(); }
  $('moBase').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const i = +b.dataset.i; if (MO.quiz) { if (MO.ans) return; MO.qn++; if (i === MO.f) { MO.ans = 'ok'; MO.qok++; SFX.done(); burst(wide ? W * .79 : W - 70, 80, 24); } else { MO.ans = 'n' + i; SFX.ng(); } MO.pop = 0; if (MO.qn >= 5 && MO.qok > SV.qz) { SV.qz = MO.qok; save(); } mouthUi(); return; } MO.f = i; MO.s = 0; MO.t = 0; MO.pop = 0; MO.air = []; SFX.snap(i % 4); mouthUi(); });
  $('moPlus').addEventListener('click', () => { const F = fam(); MO.s = (MO.s + 1) % F.s.length; MO.t = 0; MO.pop = 0; MO.air = []; SFX.snap(MO.s); burst(wide ? W * .79 : W - 70, wide ? H * .35 : 70, 14, '255,170,120'); mouthUi(); });
  $('moQ').addEventListener('click', () => { if (MO.quiz && !(MO.ans && MO.qn < 5)) { MO.quiz = null; MO.ans = ''; mouthUi(); return; } if (!MO.quiz) { MO.quiz = 1; MO.qn = MO.qok = 0; } quizNext(); showStage(); });

  // ================= ④ 屋台通り =================
  const FD = {}; FOOD.forEach((f, i) => { FD[f.w] = f; f.i = i; });
  const pot = (g, x, y, r, c1, c2, rim) => { g.fillStyle = 'rgba(20,6,0,.35)'; el(g, x + r * .06, y + r * .62, r * .86, r * .2); g.fill(); g.fillStyle = lg(g, x - r, 0, x + r, 0, c2, c1, c1, c2); g.beginPath(); g.moveTo(x - r, y - r * .08); g.bezierCurveTo(x - r * .96, y + r * .5, x - r * .5, y + r * .72, x, y + r * .72); g.bezierCurveTo(x + r * .5, y + r * .72, x + r * .96, y + r * .5, x + r, y - r * .08); g.fill(); g.fillStyle = rim || c1; el(g, x, y - r * .08, r, r * .42); g.fill(); g.strokeStyle = 'rgba(255,255,255,.4)'; g.lineWidth = r * .05; g.beginPath(); g.ellipse(x, y - r * .08, r * .97, r * .4, 0, PI * 1.05, PI * 1.9); g.stroke(); };
  const soup = (g, x, y, r, c1, c2, f) => { g.save(); el(g, x, y - r * .06, r * .87, r * .33); g.clip(); g.fillStyle = rg(g, x - r * .2, y - r * .2, r, c1, c2); g.fillRect(x - r, y - r, r * 2, r * 2); f && f(); g.restore(); };
  const dish = (g, x, y, r, c) => { g.fillStyle = 'rgba(20,6,0,.35)'; el(g, x + r * .05, y + r * .3, r, r * .36); g.fill(); g.fillStyle = c ? mix(c, '#000000', .3) : '#c5b48f'; el(g, x, y + r * .17, r, r * .43); g.fill(); g.fillStyle = c || '#f7eeda'; el(g, x, y + r * .08, r, r * .42); g.fill(); g.fillStyle = 'rgba(80,40,10,.12)'; el(g, x, y + r * .1, r * .76, r * .3); g.fill(); };
  const noodles = (g, x, y, r, c, c2, seed, n) => { const q = mulb(seed || 2); g.lineCap = 'round'; for (let i = 0; i < (n || 26); i++) { const a = q() * TAU, d = q() * r * .5, X = x + Math.cos(a) * d, Y = y - r * .08 + Math.sin(a) * d * .4; for (const [w, cc, o] of [[.085, c2, .03], [.055, c, 0]]) { g.strokeStyle = cc; g.lineWidth = r * w; g.beginPath(); g.ellipse(X, Y + r * o, r * (.16 + (i % 5) * .05), r * (.07 + (i % 3) * .03), a, 0, 4.4); g.stroke(); } } };
  const slab = (g, x, y, w, h, a, c1, c2, r) => { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = 'rgba(40,10,0,.28)'; rr(g, -w / 2 + 1, -h / 2 + h * .28, w, h, r || h / 2); g.fill(); g.fillStyle = lg(g, 0, -h / 2, 0, h / 2, c1, c2); rr(g, -w / 2, -h / 2, w, h, r || h / 2); g.fill(); g.fillStyle = 'rgba(255,255,255,.35)'; rr(g, -w * .36, -h * .34, w * .6, h * .16, h * .08); g.fill(); g.restore(); };
  const egg = (g, x, y, r) => { g.fillStyle = '#fffdf5'; el(g, x, y, r, r * .74); g.fill(); g.fillStyle = rg(g, x - r * .1, y - r * .1, r * .6, '#ffc93c', '#ee9518'); el(g, x + r * .04, y, r * .5, r * .4); g.fill(); g.fillStyle = 'rgba(255,255,255,.75)'; el(g, x - r * .12, y - r * .14, r * .12, r * .07); g.fill(); };
  const bits = (g, x, y, rx, ry, n, cs, s, seed) => { const q = mulb(seed || 9); for (let i = 0; i < n; i++) { const a = q() * TAU, d = Math.sqrt(q()); g.save(); g.translate(x + Math.cos(a) * d * rx, y + Math.sin(a) * d * ry); g.rotate(q() * 3); g.fillStyle = cs[i % cs.length]; rr(g, -s, -s * .4, s * 2, s * .8, s * .3); g.fill(); g.restore(); } };
  const PAINT = {
    '떡볶이': (g, x, y, r) => { dish(g, x, y, r); g.fillStyle = '#b92a12'; el(g, x, y + r * .03, r * .82, r * .33); g.fill(); [[-.4, 0, .3], [.05, .13, -.2], [.45, 0, .4], [-.18, -.13, -.4], [.24, -.14, .1], [-.5, -.16, .1], [.02, -.3, .3]].forEach(q => slab(g, x + q[0] * r, y + q[1] * r, r * .54, r * .2, q[2], '#ff8a55', '#cf3413')); bits(g, x, y - r * .06, r * .6, r * .2, 9, ['#4f8d2c', '#fff0c8'], r * .045); },
    '김밥': (g, x, y, r) => { dish(g, x, y, r, '#8a5a2c'); for (const q of [[.42, -.16], [0, -.2], [-.42, -.16], [.22, .1], [-.22, .1]]) { const X = x + q[0] * r, Y = y + q[1] * r; g.fillStyle = '#101a14'; el(g, X, Y + r * .1, r * .27, r * .25); g.fill(); g.fillStyle = '#1d2f24'; el(g, X, Y, r * .27, r * .25); g.fill(); g.fillStyle = '#fbf6ea'; el(g, X, Y, r * .22, r * .2); g.fill(); [['#f2b52a', -.07, -.05], ['#d9512c', .07, -.04], ['#4c8a34', -.04, .07], ['#b86f5a', .07, .06]].forEach(c => { g.fillStyle = c[0]; rr(g, X + c[1] * r - r * .055, Y + c[2] * r - r * .045, r * .11, r * .09, r * .02); g.fill(); }); } },
    '만두': (g, x, y, r) => { g.fillStyle = 'rgba(20,6,0,.35)'; el(g, x, y + r * .4, r, r * .3); g.fill(); g.fillStyle = lg(g, x - r, 0, x + r, 0, '#8a5a26', '#d9a65c', '#8a5a26'); g.beginPath(); g.ellipse(x, y + r * .3, r * .96, r * .36, 0, 0, PI); g.lineTo(x - r * .96, y); g.lineTo(x + r * .96, y); g.lineTo(x + r * .96, y + r * .3); g.fill(); g.fillStyle = '#e3bd80'; el(g, x, y, r * .96, r * .38); g.fill(); g.fillStyle = '#a87436'; el(g, x, y, r * .84, r * .31); g.fill(); for (const q of [[-.42, -.1], [.42, -.1], [0, -.18], [-.22, .08], [.24, .08]]) { const X = x + q[0] * r, Y = y + q[1] * r; g.fillStyle = rg(g, X - r * .06, Y - r * .1, r * .32, '#fffaf0', '#f0dfc2', '#c9ac84'); el(g, X, Y, r * .25, r * .19); g.fill(); g.strokeStyle = 'rgba(150,110,70,.6)'; g.lineWidth = r * .02; for (let i = -2; i <= 2; i++) { g.beginPath(); g.moveTo(X, Y - r * .14); g.quadraticCurveTo(X + i * r * .05, Y - r * .08, X + i * r * .085, Y); g.stroke(); } } },
    '라면': (g, x, y, r) => { pot(g, x, y, r, '#e6b02e', '#9b6d0f', '#ffd661'); soup(g, x, y, r, '#f0692c', '#bb3512', () => { noodles(g, x, y, r * 1.1, '#ffdf83', '#c8862a', 4, 30); }); egg(g, x + r * .28, y - r * .14, r * .25); bits(g, x - r * .3, y - r * .1, r * .3, r * .12, 9, ['#4f8d2c', '#83b84a'], r * .05); },
    '냉면': (g, x, y, r) => { pot(g, x, y, r, '#d7dde0', '#7f8c93', '#eef3f4'); soup(g, x, y, r, '#e7dcc0', '#c3ab7e', () => { g.fillStyle = 'rgba(255,255,255,.5)'; [[-.6, .1], [.62, 0], [.3, .16]].forEach(q => { rr(g, x + q[0] * r - r * .09, y + q[1] * r - r * .06, r * .19, r * .12, 3); g.fill(); }); noodles(g, x, y - r * .05, r * .8, '#a88f70', '#6d573d', 8, 28); }); for (let i = 0; i < 4; i++) slab(g, x - r * .28 + i * r * .11, y - r * .2 + i * r * .02, r * .32, r * .07, 1.1, '#bfe08a', '#5d9a3a'); egg(g, x + r * .3, y - r * .18, r * .2); },
    '비빔밥': (g, x, y, r) => { pot(g, x, y, r, '#4a4541', '#1a1715', '#5d5752'); soup(g, x, y, r, '#fffaf0', '#e8dcc0', () => { const C = ['#ef7d2a', '#4d8c36', '#f4ead0', '#8a4a2c', '#d8c46a', '#2f6a35', '#c94a2c']; C.forEach((c, i) => { const a = i / 7 * TAU; g.fillStyle = c; g.beginPath(); g.moveTo(x, y - r * .06); g.ellipse(x, y - r * .06, r * .87, r * .33, 0, a, a + TAU / 7); g.fill(); const q = mulb(i + 3); for (let k = 0; k < 12; k++) { const b = a + q() * TAU / 7, d = .35 + q() * .55; g.strokeStyle = mix(c, k % 2 ? '#ffffff' : '#401800', .3); g.lineWidth = r * .03; g.beginPath(); g.moveTo(x + Math.cos(b) * d * r * .8, y - r * .06 + Math.sin(b) * d * r * .3); g.lineTo(x + Math.cos(b + .12) * (d + .15) * r * .8, y - r * .06 + Math.sin(b + .12) * (d + .15) * r * .3); g.stroke(); } }); }); egg(g, x, y - r * .1, r * .28); },
    '호떡': (g, x, y, r) => { g.fillStyle = 'rgba(20,6,0,.35)'; el(g, x, y + r * .42, r * .9, r * .28); g.fill(); g.fillStyle = '#f3ead6'; g.beginPath(); g.moveTo(x - r * .9, y); g.lineTo(x + r * .9, y - r * .06); g.lineTo(x + r * .66, y + r * .58); g.lineTo(x - r * .62, y + r * .6); g.fill(); for (const [dx, dy] of [[.12, -.1], [-.12, .04]]) { g.fillStyle = '#a65f17'; el(g, x + dx * r, y + dy * r + r * .1, r * .68, r * .4); g.fill(); g.fillStyle = rg(g, x + dx * r - r * .2, y + dy * r - r * .12, r * .9, '#ffd884', '#e2992f', '#b0661a'); el(g, x + dx * r, y + dy * r, r * .68, r * .4); g.fill(); g.fillStyle = 'rgba(130,60,8,.45)'; el(g, x + dx * r - r * .12, y + dy * r + r * .03, r * .34, r * .17, .2); g.fill(); } bits(g, x - r * .1, y, r * .4, r * .16, 9, ['#fff0c0', '#8a4b14'], r * .035); },
    '순대': (g, x, y, r) => { dish(g, x, y, r); for (const q of [[-.46, -.14], [-.02, -.2], [.44, -.14], [-.25, .1], [.22, .1]]) { const X = x + q[0] * r, Y = y + q[1] * r; g.fillStyle = '#2a120d'; el(g, X, Y + r * .11, r * .25, r * .21); g.fill(); g.fillStyle = '#6b3428'; el(g, X, Y, r * .25, r * .21); g.fill(); bits(g, X, Y, r * .18, r * .14, 12, ['#d9c4a8', '#3b1812', '#a5715c'], r * .03, 5 + q[0] * 10 | 0); } bits(g, x + r * .6, y + r * .16, r * .12, r * .06, 8, ['#d9512c', '#fff2d8'], r * .03); },
    '어묵': (g, x, y, r) => { pot(g, x, y + r * .1, r * .9, '#f4efe2', '#b9ab8c', '#fffdf4'); soup(g, x, y + r * .1, r * .9, '#f2d79a', '#d6a75a'); for (const [dx, a] of [[-.36, -.16], [.02, .03], [.38, .2]]) { g.save(); g.translate(x + dx * r, y + r * .12); g.rotate(a); g.strokeStyle = '#d8b06a'; g.lineWidth = r * .06; g.lineCap = 'round'; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -r * 1.05); g.stroke(); g.lineJoin = 'round'; for (const [w, c] of [[.25, '#a9681f'], [.19, '#efc071']]) { g.strokeStyle = c; g.lineWidth = r * w; g.beginPath(); for (let i = 0; i < 5; i++) { const Y = -r * .08 - i * r * .16; g.lineTo((i % 2 ? .1 : -.1) * r, Y); } g.stroke(); } g.restore(); } bits(g, x, y + r * .12, r * .5, r * .12, 7, ['#4f8d2c'], r * .035); },
    '튀김': (g, x, y, r) => { dish(g, x, y, r, '#e9dcc0'); const q = mulb(7); for (const p of [[-.38, -.02, .5], [.36, -.04, -.5], [0, -.2, .1], [-.1, .1, -.2], [.3, .12, .3]]) { const X = x + p[0] * r, Y = y + p[1] * r; g.fillStyle = '#a7630f'; el(g, X + 1, Y + r * .07, r * .34, r * .15, p[2]); g.fill(); g.fillStyle = lg(g, 0, Y - r * .16, 0, Y + r * .16, '#ffdb7c', '#dd8f22'); el(g, X, Y, r * .34, r * .15, p[2]); g.fill(); for (let i = 0; i < 16; i++) { g.fillStyle = i % 3 ? '#ffe9a6' : '#bf741a'; el(g, X + (q() - .5) * r * .6, Y + (q() - .5) * r * .24, r * .03); g.fill(); } } },
    '국수': (g, x, y, r) => { pot(g, x, y, r, '#f6f0e0', '#b8a88a', '#fffdf4'); soup(g, x, y, r, '#f6e2ae', '#ddb66c', () => noodles(g, x, y, r, '#fffbea', '#d8c08c', 12, 30)); bits(g, x - r * .15, y - r * .12, r * .24, r * .1, 8, ['#5a9634', '#8abf4e'], r * .05); bits(g, x + r * .25, y - r * .08, r * .2, r * .08, 6, ['#f2b52a', '#1d2f24'], r * .06); },
    '떡국': (g, x, y, r) => { pot(g, x, y, r, '#3e7f86', '#1b474d', '#5aa0a4'); soup(g, x, y, r, '#fbf3df', '#e4d2ac', () => { const q = mulb(21); for (let i = 0; i < 13; i++) { const X = x + (q() - .5) * r * 1.4, Y = y + (q() - .6) * r * .45; g.fillStyle = '#c8b48c'; el(g, X, Y + r * .035, r * .17, r * .085, -.3); g.fill(); g.fillStyle = '#fffefa'; el(g, X, Y, r * .17, r * .085, -.3); g.fill(); } }); bits(g, x, y - r * .1, r * .3, r * .1, 8, ['#f2b52a', '#4f8d2c', '#1d2f24'], r * .055); },
    '김치': (g, x, y, r) => { dish(g, x, y, r); const q = mulb(31); for (let i = 0; i < 15; i++) { const a = q() * TAU, d = q() * .5, X = x + Math.cos(a) * d * r, Y = y - r * .1 + Math.sin(a) * d * r * .4 - (1 - d) * r * .1; slab(g, X, Y, r * (.34 + q() * .2), r * .17, q() * 2 - 1, i % 3 ? '#f1562c' : '#ffc28a', i % 3 ? '#b8230d' : '#e2743a', r * .05); } bits(g, x, y - r * .12, r * .5, r * .18, 12, ['#7a1206', '#5a9634', '#ffe2b0'], r * .035); },
    '잡채': (g, x, y, r) => { dish(g, x, y, r); noodles(g, x, y + r * .02, r * 1.15, '#d6ab6e', '#8d6230', 41, 34); bits(g, x, y - r * .05, r * .6, r * .22, 26, ['#ef7d2a', '#4d8c36', '#5b3524', '#fff0d0', '#c94a2c'], r * .085, 14); },
    '불고기': (g, x, y, r) => { dish(g, x, y, r, '#3a3531'); const q = mulb(51); for (let i = 0; i < 14; i++) { const a = q() * TAU, d = q() * .56; slab(g, x + Math.cos(a) * d * r, y - r * .04 + Math.sin(a) * d * r * .4, r * (.34 + q() * .16), r * .16, q() * 3, '#b5733f', '#5f2f14', r * .06); } bits(g, x, y - r * .05, r * .55, r * .2, 18, ['#fff2d0', '#4f8d2c', '#ef7d2a'], r * .045); },
    '파전': (g, x, y, r) => { dish(g, x, y, r, '#8a5a2c'); g.fillStyle = '#a86418'; el(g, x, y + r * .03, r * .84, r * .34); g.fill(); g.fillStyle = rg(g, x - r * .2, y - r * .1, r, '#ffe39a', '#eab347', '#c07a20'); el(g, x, y - r * .03, r * .84, r * .33); g.fill(); g.lineCap = 'round'; for (let i = -4; i <= 4; i++) { g.strokeStyle = i % 2 ? '#7fb347' : '#4c8430'; g.lineWidth = r * .07; g.beginPath(); g.moveTo(x - r * .5 + i * r * .05, y - r * .03 + i * r * .065); g.quadraticCurveTo(x, y - r * .06 + i * r * .07, x + r * .52 - Math.abs(i) * r * .04, y - r * .04 + i * r * .06); g.stroke(); } bits(g, x, y - r * .03, r * .6, r * .22, 10, ['#f0834e', '#fff0d0'], r * .06); },
    '식혜': (g, x, y, r) => { pot(g, x, y, r * .86, '#c98f45', '#7d4e1a', '#dda863'); soup(g, x, y, r * .86, '#f3deb0', '#d9b878'); bits(g, x, y - r * .06, r * .5, r * .16, 20, ['#fffdf2', '#fff6dc'], r * .04, 3); bits(g, x + r * .1, y - r * .1, r * .14, r * .05, 4, ['#c9803a', '#b8331a'], r * .05); },
    '팥빙수': (g, x, y, r) => { g.fillStyle = 'rgba(20,6,0,.3)'; el(g, x, y + r * .78, r * .5, r * .13); g.fill(); g.fillStyle = rg(g, x - r * .3, y - r * .5, r * 1.1, '#ffffff', '#e9f5f8', '#a8ccd6'); el(g, x, y - r * .2, r * .74, r * .56); g.fill(); bits(g, x, y - r * .25, r * .6, r * .4, 40, ['#ffffff', '#d4eaf0'], r * .05, 6); g.fillStyle = 'rgba(214,238,244,.75)'; g.beginPath(); g.moveTo(x - r * .86, y - r * .05); g.quadraticCurveTo(x - r * .7, y + r * .55, x - r * .16, y + r * .6); g.lineTo(x - r * .2, y + r * .78); g.lineTo(x + r * .2, y + r * .78); g.lineTo(x + r * .16, y + r * .6); g.quadraticCurveTo(x + r * .7, y + r * .55, x + r * .86, y - r * .05); g.fill(); g.strokeStyle = 'rgba(255,255,255,.9)'; g.lineWidth = r * .04; el(g, x, y - r * .05, r * .86, r * .2); g.stroke(); const q = mulb(2); for (let i = 0; i < 26; i++) { const a = q() * TAU, d = q() * .32; g.fillStyle = i % 3 ? '#6b2220' : '#94403a'; el(g, x + Math.cos(a) * d * r, y - r * .55 + Math.sin(a) * d * r * .55, r * .075, r * .055, a); g.fill(); } bits(g, x, y - r * .3, r * .6, r * .12, 6, ['#fff2c0', '#e2542c', '#7fb347'], r * .07, 8); },
    '붕어빵': (g, x, y, r) => { g.fillStyle = 'rgba(20,6,0,.35)'; el(g, x, y + r * .44, r * .9, r * .2); g.fill(); for (const [o, c] of [[.09, '#8d4f12'], [0, 0]]) { g.fillStyle = c || rg(g, x - r * .3, y - r * .25, r * 1.4, '#ffd98a', '#dd9330', '#9c5514'); g.beginPath(); g.moveTo(x - r * .92, y + o * r); g.bezierCurveTo(x - r * .7, y - r * .56 + o * r, x + r * .1, y - r * .6 + o * r, x + r * .45, y - r * .1 + o * r); g.lineTo(x + r * .95, y - r * .46 + o * r); g.quadraticCurveTo(x + r * .76, y + o * r, x + r * .95, y + r * .42 + o * r); g.lineTo(x + r * .45, y + r * .12 + o * r); g.bezierCurveTo(x + r * .1, y + r * .56 + o * r, x - r * .7, y + r * .52 + o * r, x - r * .92, y + o * r); g.fill(); } g.strokeStyle = 'rgba(110,56,8,.65)'; g.lineWidth = r * .035; for (let i = 0; i < 3; i++) for (let k = -1; k <= 1; k++) { g.beginPath(); g.arc(x - r * .2 + i * r * .2, y + k * r * .18, r * .1, -1.2, 1.2); g.stroke(); } g.beginPath(); g.arc(x - r * .62, y, r * .3, -1, 1); g.stroke(); for (let i = -1; i <= 1; i++) { g.beginPath(); g.moveTo(x + r * .56, y + i * r * .06); g.lineTo(x + r * .82, y + i * r * .22); g.stroke(); } g.fillStyle = '#5a2c06'; el(g, x - r * .64, y - r * .12, r * .06); g.fill(); g.fillStyle = 'rgba(255,248,214,.5)'; el(g, x - r * .3, y - r * .33, r * .3, r * .06, -.1); g.fill(); },
    '국밥': (g, x, y, r) => { pot(g, x, y, r, '#5f4535', '#2a1b12', '#7a5b47'); soup(g, x, y, r, '#f0d6a0', '#c4904a', () => bits(g, x, y - r * .02, r * .7, r * .26, 46, ['#fffdf2', '#f6ead0'], r * .045, 19)); for (const q of [[-.3, -.1, .3], [.1, -.02, -.2]]) slab(g, x + q[0] * r, y + q[1] * r, r * .36, r * .14, q[2], '#c58a63', '#7e4a2c', r * .04); bits(g, x + r * .25, y - r * .14, r * .26, r * .1, 13, ['#5a9634', '#a5d068', '#f0f4d8'], r * .05); },
    '계란빵': (g, x, y, r) => { g.fillStyle = 'rgba(20,6,0,.35)'; el(g, x, y + r * .42, r * .9, r * .22); g.fill(); g.fillStyle = '#a8621a'; rr(g, x - r * .88, y - r * .2, r * 1.76, r * .62, r * .3); g.fill(); g.fillStyle = lg(g, 0, y - r * .4, 0, y + r * .3, '#ffdf94', '#e8a544'); rr(g, x - r * .88, y - r * .4, r * 1.76, r * .62, r * .3); g.fill(); egg(g, x, y - r * .12, r * .44); bits(g, x, y - r * .1, r * .5, r * .14, 7, ['#5a9634', '#7a4a1a'], r * .03); },
    '군밤': (g, x, y, r) => { g.fillStyle = 'rgba(20,6,0,.35)'; el(g, x, y + r * .72, r * .7, r * .16); g.fill(); for (const q of [[-.34, -.34], [.3, -.38], [0, -.52], [-.12, -.2], [.26, -.12]]) { const X = x + q[0] * r, Y = y + q[1] * r; g.fillStyle = rg(g, X - r * .08, Y - r * .1, r * .36, '#b5713a', '#6a3313', '#3a1706'); g.beginPath(); g.moveTo(X, Y - r * .27); g.bezierCurveTo(X + r * .36, Y - r * .14, X + r * .3, Y + r * .22, X, Y + r * .22); g.bezierCurveTo(X - r * .3, Y + r * .22, X - r * .36, Y - r * .14, X, Y - r * .27); g.fill(); g.fillStyle = '#ffdf8a'; g.beginPath(); g.moveTo(X - r * .13, Y - r * .05); g.quadraticCurveTo(X, Y - r * .14, X + r * .13, Y - r * .03); g.quadraticCurveTo(X, Y + r * .06, X - r * .13, Y - r * .05); g.fill(); } g.fillStyle = lg(g, x - r, 0, x + r, 0, '#d8c29a', '#f6ead0', '#c9b084'); g.beginPath(); g.moveTo(x - r * .72, y - r * .16); g.lineTo(x - r * .3, y - r * .02); g.lineTo(x, y - r * .14); g.lineTo(x + r * .34, y); g.lineTo(x + r * .74, y - r * .14); g.lineTo(x + r * .5, y + r * .74); g.lineTo(x - r * .5, y + r * .74); g.fill(); },
    '군고구마': (g, x, y, r) => { g.fillStyle = 'rgba(20,6,0,.35)'; el(g, x, y + r * .44, r * .9, r * .22); g.fill(); g.save(); g.translate(x, y); g.rotate(-.18); g.fillStyle = lg(g, 0, -r * .4, 0, r * .4, '#a8506a', '#6d2840', '#3c1322'); g.beginPath(); g.moveTo(-r * .98, 0); g.bezierCurveTo(-r * .6, -r * .56, r * .5, -r * .5, r * .98, -r * .06); g.bezierCurveTo(r * .5, r * .5, -r * .6, r * .5, -r * .98, 0); g.fill(); g.fillStyle = rg(g, 0, -r * .05, r * .8, '#ffe88f', '#f7b63a', '#dd8a1c'); g.beginPath(); g.moveTo(-r * .7, -r * .06); g.bezierCurveTo(-r * .3, -r * .36, r * .3, -r * .34, r * .72, -r * .1); g.bezierCurveTo(r * .3, r * .16, -r * .3, r * .18, -r * .7, -r * .06); g.fill(); g.strokeStyle = 'rgba(255,250,210,.7)'; g.lineWidth = r * .04; for (let i = -2; i <= 2; i++) { g.beginPath(); g.moveTo(i * r * .2, -r * .16); g.lineTo(i * r * .2 + r * .08, r * .02); g.stroke(); } g.restore(); },
    '삼계탕': (g, x, y, r) => { pot(g, x, y, r, '#3b3733', '#12100e', '#55504a'); soup(g, x, y, r, '#fbf2dc', '#e2cd9e'); g.fillStyle = rg(g, x - r * .1, y - r * .4, r * .8, '#fff3d6', '#f0d3a0', '#cda066'); el(g, x, y - r * .2, r * .48, r * .3); g.fill(); el(g, x - r * .4, y - r * .1, r * .22, r * .13, -.5); g.fill(); el(g, x + r * .4, y - r * .1, r * .22, r * .13, .5); g.fill(); g.fillStyle = '#fffaf0'; el(g, x - r * .58, y - r * .02, r * .06); g.fill(); el(g, x + r * .58, y - r * .02, r * .06); g.fill(); g.fillStyle = 'rgba(255,255,255,.55)'; el(g, x - r * .14, y - r * .34, r * .18, r * .06, -.2); g.fill(); bits(g, x, y + r * .04, r * .6, r * .1, 9, ['#a32a18', '#5a9634', '#f0e2b8'], r * .055); }
  };
  const FC = {}; function foodC(w, r) { const k = w + (r | 0) + D; if (FC[k]) return FC[k]; const c = mk(r * 2.4 * D, r * 2.4 * D), g = c.getContext('2d'); g.scale(D, D); PAINT[w](g, r * 1.2, r * 1.2, r); return FC[k] = c; }
  const food = (g, w, x, y, r) => { const R = Math.max(12, Math.round(r / 4) * 4), c = foodC(w, R), s = r * 1.2; g.drawImage(c, x - s, y - s, s * 2, s * 2); };

  const MK = { st: 'home', lv: 0, no: 0, lamps: 3, stalls: [], q: [], tgt: '', t: 0, tm: 0, ok: 0, hint: 0, res: null, fresh: 0, seen: {}, combo: 0, fly: null, bright: 0, people: [] };
  const lvS = () => LV[MK.lv];
  function mkPos(n) { if (wide) { const c = n <= 3 ? 3 : n === 4 ? 2 : 3, w = Math.min(W * (c === 2 ? .3 : .27), 210), o = []; for (let i = 0; i < n; i++) { const r = i / c | 0, k = i % c; o.push({ x: W * (c === 2 ? [.3, .7][k] : [.18, .5, .82][k]), y: n <= 3 ? H * (.24 + (k === 1 ? 0 : .07)) : H * (r ? .4 : .1) + (k % 2) * 9, w: w * (r || n <= 3 ? 1 : .9) }); } return o; }
    const w = W * .455, L = { 3: [[.29, .13, .94], [.73, .26, 1], [.28, .42, 1.06]], 4: [[.27, .1, .92], [.74, .15, .94], [.26, .39, 1.02], [.745, .44, 1.04]], 6: [[.27, .085, .84], [.735, .11, .85], [.265, .27, .92], [.74, .3, .93], [.26, .47, 1], [.745, .5, 1]] }[n]; return L.map(q => ({ x: W * q[0], y: H * q[1], w: w * q[2] })); }
  const SH = .82;   // 屋台の高さ÷幅
  const SC = {}; function stallC(ci, lit, w) {
    const k = ci + '-' + lit + '-' + (w | 0) + D; if (SC[k]) return SC[k]; const h = w * SH, p = 14, c = mk((w + p * 2) * D, (h + p * 2) * D), g = c.getContext('2d'); g.scale(D, D); g.translate(p, p); const dim = lit ? 0 : .52, dk = q => dim ? mix(q, '#0d1a26', dim) : q;
    g.fillStyle = 'rgba(0,0,0,.4)'; el(g, w / 2, h * .985, w * .52, h * .06); g.fill(); g.fillStyle = dk('#5a3417'); for (const x of [w * .05, w * .915]) g.fillRect(x, h * .2, w * .035, h * .76);
    // 中（灯り・なべ・のれん棚）
    g.fillStyle = lit ? lg(g, 0, h * .4, 0, h * .74, '#ffdd96', '#f2a850', '#a85820') : lg(g, 0, h * .4, 0, h * .74, '#4a3a2c', '#33291f', '#1f1812'); g.fillRect(w * .08, h * .4, w * .84, h * .36); const r = mulb(ci * 7 + 3); g.fillStyle = dk('#7a4a22'); g.fillRect(w * .1, h * .53, w * .8, 2.5); for (let i = 0; i < 7; i++) { g.fillStyle = dk(['#c9582f', '#3a7f78', '#e2b04a', '#8c5a34', '#e9dcc0'][r() * 5 | 0]); const bw = w * (.04 + r() * .035), bh = h * (.05 + r() * .06); rr(g, w * (.13 + i * .112), h * .53 - bh, bw, bh, 2); g.fill(); }
    for (let i = 0; i < 3; i++) { const X = w * (.24 + i * .26), R = w * .115, Y = h * .725; g.fillStyle = lg(g, X - R, 0, X + R, 0, dk('#5d666a'), dk('#d5dcdc'), dk('#5d666a')); rr(g, X - R, Y - R * .55, R * 2, R * .8, 3); g.fill(); g.beginPath(); g.ellipse(X, Y - R * .55, R * 1.04, R * .5, 0, PI, TAU); g.fill(); g.fillStyle = dk('#3a2413'); el(g, X, Y - R * 1.08, R * .16, R * .13); g.fill(); }
    // 台
    wood(g, w * .02, h * .75, w * .96, h * .215, dk('#a86c37'), dk('#5d3216'), ci + 80); g.fillStyle = dk('#d9a262'); rr(g, 0, h * .735, w, h * .045, 2); g.fill(); g.fillStyle = 'rgba(30,10,0,.35)'; g.fillRect(w * .02, h * .78, w * .96, h * .02); for (let i = 1; i < 5; i++) { g.fillStyle = 'rgba(30,10,0,.3)'; g.fillRect(w * i / 5, h * .8, 1.4, h * .165); }
    awning(g, w * .03, h * .3, w * .94, h * .125, CLOTH[ci % 6], dim * .95); g.fillStyle = 'rgba(20,6,0,.3)'; g.fillRect(w * .08, h * .47, w * .84, h * .03);
    // 看板（行灯）
    g.fillStyle = dk('#4a2812'); rr(g, w * .02, 0, w * .96, h * .325, 6); g.fill(); g.fillStyle = dk('#a36a35'); rr(g, w * .02 + 1.5, 1.5, w * .96 - 3, h * .325 - 4, 5); g.fill(); g.fillStyle = lit ? rg(g, w / 2, h * .16, w * .55, '#fffbea', '#ffeab8', '#f3c069') : rg(g, w / 2, h * .16, w * .55, '#d9ccab', '#bda983', '#8f7a58'); rr(g, w * .055, h * .035, w * .89, h * .25, 3); g.fill(); g.strokeStyle = 'rgba(60,25,5,.35)'; g.lineWidth = 2; g.stroke();
    return SC[k] = { c, p };
  }
  const WC = {}; function wordC(w, sw, hi) { const k = w + (sw | 0) + (hi || '') + D; if (WC[k]) return WC[k]; const h = sw * SH * .25, W1 = sw * .89, c = mk(W1 * D, h * D), g = c.getContext('2d'); g.scale(D, D); const s = Math.min(h * .88, W1 * .95 / w.length); word(g, w, W1 / 2, h / 2, s, '#2b1206', w.length < 4 ? .06 : 0, 1.12, hi ? [...hi].map(Number) : null, '#d0301a'); return WC[k] = c; }
  const lookAlike = (a, b) => { let s = 0; [...a].forEach((c, i) => { const d = decomp(c); [...b].forEach((e, j) => { const f = decomp(e); if (c === e) s += i === j ? 3 : 2; else if (i === j) s += (d.l === f.l) * .8 + (d.v === f.v) * .6 + (d.t === f.t) * .3; }); }); return s + (a.length === b.length ? 1.2 : 0); };
  const weak = () => Object.entries(SV.miss).filter(q => q[1] > 0).sort((a, b) => b[1] - a[1]);
  const pool = lv => { const n = LV[lv].pool; return FOOD.slice(0, n).map(f => f.w); };
  function makeQueue(lv) {
    const L = LV[lv]; let P = pool(lv); if (L.id === 'r') { const m = Object.fromEntries(weak()), sc = w => [...w].reduce((a, c) => a + (m[c] || 0), 0) * 3 + (SV.ok[w] ? 0 : .4) + rnd(); return P.sort((a, b) => sc(b) - sc(a)).slice(0, 4).flatMap(w => [w, w]).slice(0, L.n).sort(() => rnd() - .5).filter((w, i, a) => 1); }
    const kn = P.filter(w => MK.seen[w] || SV.ok[w]), nw = P.filter(w => !(MK.seen[w] || SV.ok[w])), m = Object.fromEntries(weak()), byW = a => shuf(a).sort((x, y) => [...y].reduce((s, c) => s + (m[c] || 0), 0) - [...x].reduce((s, c) => s + (m[c] || 0), 0));
    const N = lv === 0 ? nw.slice(0, kn.length < 4 ? 4 : 3) : shuf(nw), half = byW(kn), out = []; if (lv === 0) { N.forEach(w => out.push(w)); const rest = half.concat(shuf(N), shuf(N)); let i = 0; while (out.length < L.n && i < 60) { const w = rest[i++ % rest.length]; out.push(w); } const head = out.slice(0, 2), tail = shuf(out.slice(2)); return fixRun(head.concat(tail)); }
    const all = half.concat(N); while (out.length < L.n) out.push(all[out.length % all.length]); return fixRun(shuf(out));
  }
  function fixRun(a) { for (let i = 1; i < a.length; i++) if (a[i] === a[i - 1]) for (let j = i + 1; j < a.length + i; j++) { const k = j % a.length; if (a[k] !== a[i] && a[k] !== a[i - 1] && a[(k + 1) % a.length] !== a[i] && a[(k - 1 + a.length) % a.length] !== a[i]) { [a[i], a[k]] = [a[k], a[i]]; break; } } return a; }
  function marketStart(lv) { MK.lv = lv; const L = lvS(); Object.assign(MK, { no: 0, lamps: 3, ok: 0, combo: 0, q: makeQueue(lv), hint: L.hint, res: null, fresh: 0, learned0: learned(), bad: {}, fly: null, sp: 0 }); $('mkRes').hidden = true; nextOrder(); showStage(); marketUi(); kick(); }
  function nextOrder() {
    const L = lvS(); if (MK.lamps <= 0 || MK.no >= L.n) return marketEnd(); const w = MK.tgt = MK.q[MK.no], other = pool(MK.lv).filter(x => x !== w).map(x => [lookAlike(w, x) * (L.id === 'e' ? -1 : 1) + rnd() * L.mixr, x]).sort((a, b) => b[0] - a[0]).slice(0, L.k - 1).map(x => x[1]), ws = shuf([w, ...other]), ps = mkPos(L.k);
    MK.stalls = ws.map((x, i) => ({ w: x, x: ps[i].x, y: ps[i].y, w0: ps[i].w, ci: FD[x].i % 6, lit: 0, L: 0, a: -i * .05, hi: '', lid: 0 })); MK.t = 0; MK.tm = L.sec; MK.showH = 0; MK.pickI = -1; const first = !SV.ok[w] && !MK.seen[w]; MK.st = first && L.teach ? 'learn' : 'ask'; MK.seen[w] = 1; if (MK.st === 'ask') speak(w); marketUi();
  }
  function choose(i) {
    if (MK.st !== 'ask' || MK.t < .25) return; const s = MK.stalls[i], w = MK.tgt; MK.pickI = i;
    if (s && s.w === w) { MK.st = 'ok'; MK.t = 0; s.lit = 1; MK.ok++; MK.combo++; MK.sp += lvS().sec ? MK.tm / lvS().sec : 0; if (!MK.showH) SV.ok[w] = (SV.ok[w] || 0) + 1; [...w].forEach(c => { if (SV.miss[c]) SV.miss[c] = Math.max(0, SV.miss[c] - .5); }); SFX.lamp(); SFX.done(); speak(w); burst(s.x, s.y + s.w0 * .15, 26, null, 190); MK.fly = { w, x: s.x, y: s.y + s.w0 * SH * .62, t: 0 }; }
    else { MK.st = 'ng'; MK.t = 0; MK.lamps--; MK.combo = 0; SFX.ng(); shake = RM ? 0 : .5; const c = s ? s.w : ''; const diff = [...w].filter((q, k) => c[k] !== q); (diff.length ? diff : [...w]).forEach(q => { SV.miss[q] = (SV.miss[q] || 0) + 1; MK.bad[q] = (MK.bad[q] || 0) + 1; }); if (s) { s.hi = [...c].map((q, k) => w[k] !== q ? k : '').join(''); } const g0 = MK.stalls.find(q => q.w === w); g0.lit = 1; }
    save(); marketUi();
  }
  function marketEnd() { const L = lvS(), win = MK.lamps > 0; MK.st = 'end'; MK.t = 0; const st = win ? MK.lamps : 0; MK.res = { win, st, ok: MK.ok, n: L.n }; const b = SV.best[L.id] || 0; MK.rec = MK.ok > b; if (MK.rec) SV.best[L.id] = MK.ok; const sb = 's' + L.id; if (st > (SV.best[sb] || 0)) SV.best[sb] = st; save(); if (win) { SFX.win(); for (let i = 0; i < 3; i++) burst(W * (.2 + i * .3), H * .25, 24, null, 220); } marketUi(); }
  function street(g) {   // 夜の通り（石だたみ・家なみ）
    const hz = H * (wide ? .36 : .27); sky(g, hz + 30); houses(g, hz, wide ? 110 : 88, 12, .18, '#24384a'); g.fillStyle = lg(g, 0, hz - 2, 0, H, '#4b4038', '#3a2c22', '#1f160f'); g.fillRect(0, hz - 2, W, H); const vx = W / 2, vy = hz - 60, r = mulb(9); g.strokeStyle = 'rgba(10,6,3,.4)'; g.lineWidth = 1.2; for (let i = 0, y = hz; y < H; i++) { const h = 7 + i * 3.3; for (let k = -9; k < 9; k++) { const u = (y - vy) / (H - vy), x = vx + (k + (i % 2) * .5) * 74 * u, w2 = 72 * u; g.fillStyle = `rgba(${r() < .5 ? '255,200,140' : '120,130,140'},${.03 + r() * .07})`; rr(g, x, y + 1, w2, h - 2, 3); g.fill(); g.stroke(); } y += h; } g.fillStyle = rg(g, vx, H * .5, W * .8, 'rgba(255,170,80,.3)', 'rgba(255,170,80,0)'); g.fillRect(0, 0, W, H);
  }
  const PEOPLE = [0, 1, 2].map(i => ({ u: i * .37 + .1, v: (i % 2 ? -1 : 1) * (.028 + i * .006), h: 40 + i * 5, c: ['#2f4a52', '#5a3a30', '#3d4a34'][i] }));
  function person(g, p, y) { const x = p.u * (W + 80) - 40, h = p.h, b = Math.abs(Math.sin(T * 4 + p.h)) * 1.6, d = p.v > 0 ? 1 : -1, k = Math.sin(T * 4 + p.h) * h * .1; g.fillStyle = 'rgba(0,0,0,.35)'; el(g, x, y, h * .22, h * .05); g.fill(); g.save(); g.translate(x, y - b); g.scale(d, 1); g.lineCap = 'round'; g.strokeStyle = '#1c1511'; g.lineWidth = h * .1; g.beginPath(); g.moveTo(-1, -h * .3); g.lineTo(k, -1); g.moveTo(2, -h * .3); g.lineTo(-k, -1); g.stroke(); g.fillStyle = lg(g, -h * .2, 0, h * .2, 0, mix(p.c, '#0a0d10', .35), p.c, mix(p.c, '#ffb866', .45)); g.beginPath(); g.moveTo(-h * .12, -h * .78); g.quadraticCurveTo(-h * .24, -h * .5, -h * .2, -h * .2); g.quadraticCurveTo(0, -h * .15, h * .2, -h * .2); g.quadraticCurveTo(h * .22, -h * .5, h * .11, -h * .78); g.fill(); g.fillStyle = '#d9b48a'; el(g, h * .02, -h * .88, h * .095, h * .11); g.fill(); g.fillStyle = '#231813'; g.beginPath(); g.ellipse(-h * .01, -h * .91, h * .11, h * .115, 0, PI * .75, PI * 1.9); g.fill(); g.fillStyle = '#d9512c'; rr(g, -h * .11, -h * .8, h * .22, h * .08, 3); g.fill(); g.restore(); }
  function lantern(g, x, y, s, on, t) { const w = RM ? 0 : Math.sin(t * 1.3 + x) * .05; g.save(); g.translate(x, y); g.rotate(w); if (on) light(g, 0, s * .8, s * 1.9, '255,150,70', .65); g.strokeStyle = '#1c120a'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(0, -s * .4); g.lineTo(0, 0); g.stroke(); g.fillStyle = on ? rg(g, -s * .15, s * .7, s, '#fff0b8', '#ff9a45', '#c9401c') : lg(g, -s, 0, s, 0, '#3a3f44', '#5a5f62', '#2b2f33'); el(g, 0, s * .8, s * .62, s * .74); g.fill(); g.strokeStyle = on ? 'rgba(120,30,8,.4)' : 'rgba(0,0,0,.35)'; g.lineWidth = 1; for (let i = -2; i <= 2; i++) { g.beginPath(); g.ellipse(0, s * .8 + i * s * .24, s * .62 * Math.sqrt(1 - i * i * .1), s * .06, 0, 0, PI); g.stroke(); } g.fillStyle = '#2a1a0d'; rr(g, -s * .3, 0, s * .6, s * .15, 2); g.fill(); rr(g, -s * .3, s * 1.45, s * .6, s * .15, 2); g.fill(); g.restore(); }
  function slip(g) {   // 注文の紙（手前の台の上）
    const y = H * (wide ? .8 : .795); g.save(); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 16; g.shadowOffsetY = -4; g.fillStyle = '#5a3114'; g.fillRect(0, y, W, H - y); g.restore(); wood(g, 0, y, W, H - y, '#9a6231', '#4a2811', 91); g.fillStyle = 'rgba(255,220,160,.65)'; g.fillRect(0, y, W, 2.5);
  }
  function orderCard(g, w, a) { const y = H * (wide ? .83 : .815), h = H - y - 9, x = wide ? W * .2 : 10, cw = wide ? W * .6 : W - 20, L = lvS(), f = FD[w]; g.save(); g.globalAlpha = a; g.shadowColor = 'rgba(0,0,0,.45)'; g.shadowBlur = 10; g.shadowOffsetY = 4; g.fillStyle = '#fff6e0'; rr(g, x, y, cw, h, 7); g.fill(); g.shadowColor = 'transparent'; g.fillStyle = '#e9ab52'; rr(g, x, y, 6, h, 3); g.fill(); food(g, w, x + h * .56, y + h * .5, h * .4); const tx = x + h * 1.12, room = cw - h * 1.12 - (L.sec && MK.st !== 'home' ? 52 : 12); let s = Math.min(27, room / f.k.length); txt(g, f.k, tx, y + h * .42, s, '#7a2408', 'left'); g.font = `800 12.5px ${FN}`; txt(g, f.jp, tx, y + h * .78, Math.min(12.5, room / f.jp.length * .98), '#6b4a2c', 'left'); txt(g, 'ください', tx, y + h * .13, 10.5, '#a07040', 'left'); g.restore(); return { x, y, cw, h }; }
  function marketDraw(g, dt) {
    MK.t += dt; const L = lvS(); if (MK.st === 'ask' && L.sec) { MK.tm -= dt; if (MK.tm <= 0) choose(-1); } if (MK.st === 'ok' && MK.t > 1.25 || MK.st === 'ng' && MK.t > 3.4) { MK.no++; nextOrder(); } if (MK.st === 'learn' && MK.t > 7) { MK.st = 'ask'; MK.t = 0; marketUi(); }
    const B = learned() / FOOD.length, sess = MK.st === 'home' ? 0 : MK.ok / L.n * .4; MK.bright = lerp(MK.bright, Math.min(1, B + sess), Math.min(1, dt * 1.5)); const hz = H * (wide ? .36 : .27);
    g.drawImage(bg('street', street), 0, 0, W, H); if (MK.bright > .01) { g.globalAlpha = MK.bright; g.drawImage(bg('street1', q => { q.save(); q.beginPath(); q.rect(0, 0, W, hz - 2); q.clip(); houses(q, hz, wide ? 110 : 88, 12, .95, '#47565a'); q.restore(); q.fillStyle = rg(q, W / 2, hz + 50, W, 'rgba(255,186,96,.5)', 'rgba(255,186,96,0)'); q.fillRect(0, 0, W, H); }), 0, 0, W, H); g.globalAlpha = 1; }
    const on = (i, n) => MK.bright > (i * 7 % n) / n || i % 4 === 1; if (!wide) { bulbs(g, -8, H * .055, W * .55, H * .03, 12, 9, on, T); bulbs(g, W * .5, H * .035, W + 8, H * .06, 12, 9, on, T); } else { bulbs(g, -8, H * .05, W * .36, H * .03, 14, 9, on, T); bulbs(g, W * .34, H * .03, W * .68, H * .03, 14, 9, on, T); bulbs(g, W * .66, H * .03, W + 8, H * .05, 14, 9, on, T); }
    PEOPLE.forEach(p => { p.u += p.v * dt; if (p.u > 1) p.u = 0; if (p.u < 0) p.u = 1; person(g, p, hz + 16); });
    MK.stalls.forEach(s => { s.a = Math.min(1, s.a + dt * 3.4); });
    drawStalls(g, dt); parts(g, dt);
    g.drawImage(bg('slip', slip), 0, 0, W, H);
    if (MK.st !== 'home' && MK.tgt && MK.st !== 'end' && MK.st !== 'learn') { const c = orderCard(g, MK.tgt, 1); if (L.sec) { const u = clamp(MK.tm / L.sec, 0, 1), x = c.x + c.cw - 28, y = c.y + c.h * .56, f = (.35 + .65 * u) * c.h * .34; light(g, x, y - f * .3, 40, '255,150,60', .4 * u + .15); g.fillStyle = '#3a2413'; el(g, x, y + c.h * .24, 15, 5); g.fill(); g.fillStyle = lg(g, x - 10, 0, x + 10, 0, '#e2c08a', '#fff6e0', '#c39a5c'); g.fillRect(x - 8, y + c.h * .23 - c.h * .3 * u, 16, c.h * .3 * u); const yy = y + c.h * .23 - c.h * .3 * u, fl = Math.sin(T * 13) * 1.6; g.fillStyle = u < .3 ? '#ff6a2a' : '#ffab3a'; g.beginPath(); g.moveTo(x, yy - f * .75); g.quadraticCurveTo(x + 8 + fl, yy - f * .2, x, yy); g.quadraticCurveTo(x - 8 + fl, yy - f * .2, x, yy - f * .75); g.fill(); g.fillStyle = '#fff3b8'; el(g, x, yy - f * .2, 2.6, f * .17); g.fill(); } }
    if (MK.st === 'home') { const y = H * (wide ? .83 : .815), h = H - y - 9, x = wide ? W * .2 : 10, cw = wide ? W * .6 : W - 20; rr(g, x, y, cw, h, 7); g.fillStyle = '#fff6e0'; g.fill(); txt(g, `読める看板 ${learned()}／${FOOD.length}`, W / 2, y + h * .34, 19, '#7a2408'); txt(g, learned() ? '読める看板がふえると、町が明るくなる' : '看板を読むと、あかりがともる', W / 2, y + h * .72, 12.5, '#6b4a2c'); }
    if (MK.st !== 'home') { for (let i = 0; i < 3; i++) lantern(g, 24 + i * 31, 13, 13, i < MK.lamps, T); const s = `${Math.min(MK.no + 1, L.n)}／${L.n}`; rr(g, W / 2 - 33, 9, 66, 28, 14); g.fillStyle = 'rgba(14,20,26,.74)'; g.fill(); txt(g, s, W / 2, 24, 15, '#ffe7ae'); }
    const f = MK.fly; if (f) { f.t += dt * 1.15; const u = clamp(f.t, 0, 1), tx = wide ? W * .28 : 60, ty = H * .88, x = lerp(f.x, tx, sm(0, 1, u)), y = lerp(f.y, ty, u) - Math.sin(u * PI) * H * .17, r = 22 + Math.sin(u * PI) * 24; light(g, x, y, r * 2, '255,200,110', .5); food(g, f.w, x, y, r); if (rnd() < dt * 40) part({ k: 'steam', x, y: y - r * .4, vy: -20, d: .8, r: 9, a: .5 }); if (f.t >= 1) MK.fly = null; }
    if (MK.st === 'learn') learnDraw(g); if (MK.st === 'ng') { const s = MK.stalls[MK.pickI], y = H * (wide ? .8 : .795) - 50; if (s) balloon(g, s.x, s.y + s.w0 * SH * .55, `これは ${FD[s.w].k}`); const c = MK.stalls.find(q => q.w === MK.tgt); if (c) balloon(g, c.x, c.y + c.w0 * SH * .55, s ? `こっちが ${FD[c.w].k}` : `時間ぎれ！ こっちが ${FD[c.w].k}`, 1); }
    if (MK.showH && MK.st === 'ask') hintDraw(g); if (MK.st === 'end') endDraw(g);
  }
  function balloon(g, x, y, s, ok) { const f = Math.min(14, (W * .5) / s.length * 1.02); g.font = `800 ${f}px ${FN}`; const w = g.measureText(s).width + 18, X = clamp(x, w / 2 + 4, W - w / 2 - 4), e = back(clamp(MK.t * 4, 0, 1)); g.save(); g.translate(X, y); g.scale(e, e); g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 8; g.fillStyle = ok ? '#13877f' : '#fff6e0'; rr(g, -w / 2, -15, w, 30, 10); g.fill(); g.beginPath(); g.moveTo(-7, -14); g.lineTo(0, -23); g.lineTo(7, -14); g.fill(); g.shadowColor = 'transparent'; txt(g, s, 0, 1, f, ok ? '#fff' : '#a52a10'); g.restore(); }
  function drawStalls(g, dt) {
    MK.stalls.forEach((s, i) => { const w = s.w0, h = w * SH; if (s.a <= 0) return; const e = back(s.a), known = (SV.ok[s.w] || 0) >= 2; const want = s.lit || (MK.st === 'home' && known) ? 1 : 0; s.L = lerp(s.L, want, Math.min(1, dt * 7)); const X = s.x - w / 2, Y = s.y + (1 - e) * 40; g.globalAlpha = clamp(s.a * 1.6, 0, 1);
      if (s.L > .02) light(g, s.x, s.y + h * .4, w * .95, '255,180,90', s.L * (.42 + .04 * Math.sin(T * 3 + i))); const a0 = stallC(s.ci, 0, w), a1 = stallC(s.ci, 1, w), P = a0.p; g.drawImage(a0.c, X - P, Y - P, w + P * 2, h + P * 2); if (s.L > .02) { g.globalAlpha *= s.L; g.drawImage(a1.c, X - P, Y - P, w + P * 2, h + P * 2); g.globalAlpha = clamp(s.a * 1.6, 0, 1); }
      const wrong = MK.st === 'ng' && MK.pickI === i, wc = wordC(s.w, w, wrong ? s.hi : ''); const wob = wrong && MK.t < .5 && !RM ? Math.sin(MK.t * 40) * 4 * (1 - MK.t * 2) : 0; g.drawImage(wc, X + w * .055 + wob, Y + h * .035, w * .89, h * .25); g.globalAlpha = 1;
      if (MK.st === 'ng' && s.w === MK.tgt) { g.strokeStyle = `rgba(90,235,205,${.6 + .4 * Math.sin(T * 8)})`; g.lineWidth = 3.5; rr(g, X + w * .01, Y - 2, w * .98, h * .34, 8); g.stroke(); }
      if ((s.L > .5 ? 7 : 1.6) * dt > rnd() && !RM) part({ k: 'steam', x: s.x + (rnd() - .5) * w * .55, y: Y + h * .58, vx: (rnd() - .5) * 8, vy: -20 - rnd() * 16, d: 1.5 + rnd(), r: w * .06, a: s.L > .5 ? .34 : .13, w: rnd() * 6 });
    });
  }
  function learnDraw(g) { const w = MK.tgt, f = FD[w], t = MK.t; g.fillStyle = `rgba(8,14,20,${.62 * clamp(t * 4, 0, 1)})`; g.fillRect(0, 0, W, H); const bw = Math.min(W * .9, 430), bh = H * (wide ? .72 : .58), x = W / 2 - bw / 2, y = H * (wide ? .08 : .14), e = back(clamp(t * 3, 0, 1)); g.save(); g.translate(W / 2, y + bh / 2); g.scale(e, e); g.translate(-W / 2, -y - bh / 2); light(g, W / 2, y + bh / 2, bw * .8, '255,190,100', .6); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 20; g.fillStyle = '#7a4a22'; rr(g, x - 6, y - 6, bw + 12, bh + 12, 12); g.fill(); g.shadowColor = 'transparent'; g.fillStyle = rg(g, W / 2, y + bh * .4, bw * .8, '#fffbea', '#ffeab8', '#f0c375'); rr(g, x, y, bw, bh, 7); g.fill(); txt(g, 'はじめて見る看板', W / 2, y + 21, 14, '#a0581c'); const n = w.length, s = Math.min(bw * .88 / n, bh * .36), y0 = y + 38, ks = f.p;
    [...w].forEach((c, i) => { const u = (t - .25 - i * .45) / .4; if (u <= 0) return; const X = W / 2 - s * n / 2 + i * s, z = s * .86; syl(decomp(c)).forEach((q, k) => { const v = sm(0, 1, clamp(u - k * .28, 0, 1)); if (v <= 0) return; g.globalAlpha = v; const A = absP(tileP(q.j), X + (k - 1) * s * .5, y + bh + 20, z), B = absP(q.P, X + s * .07, y0, z); solid(g, mixP(A, B, v), 0, 0, 1, lwOf(q.j, q.r) * z, LACQ[q.r], z * .035, { x: 3, y: 4, b: 4 }, [X, y0, z]); g.globalAlpha = 1; }); if (u > .8) { txt(g, ks[i], X + s / 2, y0 + s * 1.05, Math.min(24, s * .4, s / ks[i].length * .95), '#7a2408'); } });
    if (t > .5 + n * .45) { food(g, w, W / 2, y + bh * .73, bh * .16); txt(g, f.jp, W / 2, y + bh - 17, Math.min(15, bw * .94 / f.jp.length), '#5a3a1c'); } g.restore(); if (t > 1) { const a = .65 + .35 * Math.sin(T * 4); g.globalAlpha = a; txt(g, 'タップして、看板をさがす ▶', W / 2, y + bh + 34, 17, '#fff2d6', 'center', 'rgba(20,10,0,.6)'); g.globalAlpha = 1; } }
  function hintDraw(g) { const w = MK.tgt, d = decomp(w[0]), q = syl(d), bw = 236, bh = 70, x = W / 2 - bw / 2, y = H * (wide ? .8 : .795) - bh - 10; g.save(); g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 12; g.fillStyle = '#fff6e0'; rr(g, x, y, bw, bh, 10); g.fill(); g.restore(); q.forEach((p, i) => { const X = x + 8 + i * 52; solid(g, tileP(p.j), X, y + 3, 44, lwOf(p.j, 'l') * 1.1, LACQ[p.r], 2); txt(g, p.r === 't' ? RT[d.t] : p.r === 'l' ? (RL[d.l] || '音なし') : RV[d.v], X + 22, y + 58, p.r === 'l' && !RL[d.l] ? 11 : 14, '#6b4a2c'); if (i) txt(g, '＋', X - 3, y + 26, 13, '#a07040'); }); txt(g, '＝', x + bw - 70, y + 28, 15, '#a07040'); drawSyl(g, w[0], x + bw - 57, y + 4, 40, 2.2); txt(g, FD[w].p[0], x + bw - 37, y + 59, 13, '#7a2408'); }
  function endDraw(g) { const r = MK.res, e = back(clamp(MK.t * 2.5, 0, 1)), y = H * .3; g.fillStyle = `rgba(8,14,20,${.4 * clamp(MK.t * 3, 0, 1)})`; g.fillRect(0, 0, W, H * (wide ? .8 : .795)); g.save(); g.translate(W / 2, y + 66); g.scale(e, e); const bw = Math.min(W * .86, 360); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 22; g.fillStyle = '#7a4a22'; rr(g, -bw / 2 - 6, -86, bw + 12, 172, 14); g.fill(); g.shadowColor = 'transparent'; g.fillStyle = rg(g, 0, 0, bw * .7, '#fffbea', '#ffeab8', '#f0c375'); rr(g, -bw / 2, -80, bw, 160, 9); g.fill(); for (let i = 0; i < 3; i++) lantern(g, (i - 1) * 62, -62, 27, i < r.st, T); txt(g, r.win ? `${r.ok}こ、とどけました！` : `とどけた品は ${r.ok}こ`, 0, 24, 20, '#7a2408'); txt(g, r.win ? `正解 ${r.ok}／${r.n}${MK.rec ? '　自己ベスト！' : ''}` : 'あかりが3つ消えました。もう1回！', 0, 54, 14, '#6b4a2c'); g.restore(); }
  function marketHome() { const ps = mkPos(wide ? 6 : 4), kn = FOOD.filter(f => (SV.ok[f.w] || 0) >= 2).map(f => f.w), l = shuf(kn).slice(0, 3), un = shuf(FOOD.map(f => f.w).filter(w => !l.includes(w))); const ws = shuf(l.concat(un).slice(0, ps.length)); MK.stalls = ws.map((x, i) => ({ w: x, x: ps[i].x, y: ps[i].y, w0: ps[i].w, ci: FD[x].i % 6, lit: 0, L: 0, a: -i * .05, hi: '' })); MK.st = 'home'; MK.tgt = ''; MK.res = null; marketUi(); }
  function marketUi() {
    if (mode !== 'yatai') return; const L = lvS(), s = MK.st, home = s === 'home' || s === 'end'; $('hgGo').hidden = s !== 'home'; $('hgGo').textContent = '🏮 注文をとどける';
    $('mkLv').innerHTML = LV.map((l, i) => { const b = SV.best[l.id], st = SV.best['s' + l.id] || 0; return `<button type="button" data-i="${i}" class="${i === MK.lv ? 'on' : ''}">${l.n1}<small>${b === undefined ? l.d : `さいこう ${b}／${l.n}${st ? ' ' + '★'.repeat(st) : ''}`}</small></button>`; }).join('');
    $('mkHint').hidden = home; $('mkHint').disabled = s !== 'ask' || MK.showH || MK.hint <= 0; $('mkHint').textContent = `💡 1文字目の部品を見る${MK.hint < 90 ? `（あと${MK.hint}回）` : ''}`; $('mkSay').hidden = home; $('mkStop').hidden = home; $('mkGo').hidden = !home; $('mkGo').textContent = s === 'end' ? 'もう1回 ▶' : `${L.n1}で はじめる ▶`;
    $('hgHint').innerHTML = s === 'home' ? '注文の品は、どの屋台？ 看板のハングルを読んで、店をタップしよう。' : s === 'learn' ? `<b lang="ko">${MK.tgt}</b> は「${FD[MK.tgt].k}」。形をおぼえてから、さがそう。` : s === 'ask' ? `「<b>${FD[MK.tgt].k}</b>」の看板は、どれ？` : s === 'ok' ? `正解！ <b lang="ko">${MK.tgt}</b>（${FD[MK.tgt].k}）は、${FD[MK.tgt].jp}。` : s === 'ng' ? (MK.pickI < 0 ? `時間ぎれ。<b lang="ko">${MK.tgt}</b> が「${FD[MK.tgt].k}」です。` : `そこは「${FD[MK.stalls[MK.pickI].w].k}」。赤い文字が、ちがうところです。`) : (MK.res.win ? `読める看板は、${learned()}／${FOOD.length}。町が明るくなりました。` : '読みまちがえた文字を、下で見直してみよう。');
    if (s === 'end') { const bad = Object.keys(MK.bad), nw = learned() - MK.learned0; $('mkRes').hidden = false; $('mkRes').innerHTML = `<p class="hg-big">${'★'.repeat(MK.res.st)}${'☆'.repeat(3 - MK.res.st)}　${MK.res.ok}／${MK.res.n}</p><p>${nw > 0 ? `新しく <b>${nw}枚</b> の看板が読めるようになりました。` : '同じ看板を、ヒントなしで2回当てると「読める看板」になります。'}</p>` + (bad.length ? `<p>まちがえた文字</p><ul class="hg-bad">${bad.map(c => { const d = decomp(c); return `<li><b lang="ko">${c}</b><small lang="ko">${[CHO[d.l], JUNG[d.v], JONG[d.t]].filter(Boolean).join('＋')}</small><small>${rom(c)}</small></li>`; }).join('')}</ul><button type="button" class="hg-b main" id="mkRev">この文字が多く出る ふくしゅう ▶</button>` : '<p>まちがえた文字は、ありません。ひとつ上のむずかしさに、行ってみよう。</p>'); const b = $('mkRev'); if (b) b.addEventListener('click', () => marketStart(LV.length - 1)); }
    $('mkBook').innerHTML = FOOD.map(f => { const ok = (SV.ok[f.w] || 0) >= 2, se = SV.ok[f.w] || MK.seen[f.w]; return `<li class="${ok ? 'ok' : ''}"><b lang="ko">${f.w}</b><small>${se ? f.k : '？'}</small></li>`; }).join(''); $('mkCnt').textContent = `${learned()}／${FOOD.length}`;
  }
  $('mkLv').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; MK.lv = +b.dataset.i; $('mkRes').hidden = true; marketHome(); kick(); });
  $('mkGo').addEventListener('click', () => marketStart(MK.lv)); $('mkStop').addEventListener('click', marketHome); $('mkSay').addEventListener('click', () => speak(MK.tgt, true));
  $('mkHint').addEventListener('click', () => { if (MK.st === 'ask' && MK.hint > 0) { MK.hint--; MK.showH = 1; marketUi(); } });

  // ================= 実験：部品の数と、作れる文字の数 =================
  const LB = { c: 14, v: 10, t: 0, sel: null, T: 9, prev: null }, lc = $('hgLab'), lx = lc.getContext('2d'); let lvis = false, lraf = 0, llt = 0, lw = 345, lh = 460, ld = 1;
  const OC = [...'ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎㄲㄸㅃㅆㅉ'].map(j => CHO.indexOf(j)), OV = [...'ㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣㅐㅒㅔㅖㅘㅙㅚㅝㅞㅟㅢ'].map(j => JUNG.indexOf(j)), OT = ['', ...'ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎㄲㅆㄳㄵㄶㄺㄻㄼㄽㄾㄿㅀㅄ'].map(j => JONG.indexOf(j));
  const labN = (c, v, t) => c * v * (t + 1);
  function labGeo() { const cols = lw > 600 ? 7 : 4, rows = Math.ceil(19 / cols), bw = (lw - 10) / cols, bh = (lh - 8) / rows, s = Math.min((bw - 6) / 28, (bh - 20) / 21); return { cols, bw, bh, s, at: i => [5 + (i % cols) * bw + (bw - s * 28) / 2, 4 + (i / cols | 0) * bh + 17] }; }
  let labBase = null; function labDraw() {
    const g = lx, G = labGeo(); if (!labBase || labBase.k !== lw + 'x' + lh) { const c = mk(lw * ld, lh * ld), q = c.getContext('2d'); q.scale(ld, ld); q.fillStyle = lg(q, 0, 0, 0, lh, '#0d1c2a', '#16303a'); q.fillRect(0, 0, lw, lh); for (let i = 0; i < 19; i++) { const [x, y] = G.at(i); q.fillStyle = '#0a151f'; rr(q, x - 3, y - 3, G.s * 28 + 5, G.s * 21 + 5, 3); q.fill(); q.fillStyle = '#22404b'; for (let v = 0; v < 21; v++) for (let t = 0; t < 28; t++) q.fillRect(x + t * G.s, y + v * G.s, G.s * .68, G.s * .68); } labBase = { k: lw + 'x' + lh, c }; }
    g.setTransform(ld, 0, 0, ld, 0, 0); g.drawImage(labBase.c, 0, 0, lw, lh); const u = Math.min(1, LB.T / .9), P = LB.prev || { c: 0, v: 0, t: -1 };
    for (let i = 0; i < 19; i++) { const [x, y] = G.at(i), on = i < LB.c; g.globalAlpha = on ? 1 : .35; g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = on ? '#ff9a5c' : '#7d9298'; g.lineWidth = 1.7; trace(g, consP(CHO[OC[i]], [.1, .1, .8, .8]), x - 2, y - 17, 13); g.globalAlpha = 1; if (!on) continue;
      for (let v = 0; v < LB.v; v++) for (let t = 0; t <= LB.t; t++) { const old = i < P.c && v < P.v && t <= P.t, k = old ? 1 : clamp((u * 1.5 - (i / 19 * .25 + v / 21 * .12 + t / 28 * .13)) * 5, 0, 1); if (k <= 0) continue; g.fillStyle = !old && k < 1 ? '#fffbe0' : t === 0 ? '#ffd06a' : '#f0a23f'; const s = G.s * (.76 + (old ? 0 : (1 - k) * .5)); g.fillRect(x + t * G.s, y + v * G.s, s, s); } }
    if (LB.sel) { const [x, y] = G.at(LB.sel[0]), X = x + (LB.sel[2] + .35) * G.s, Y = y + (LB.sel[1] + .35) * G.s; g.strokeStyle = 'rgba(120,240,220,.8)'; g.lineWidth = 1; g.beginPath(); g.moveTo(x - 3, Y); g.lineTo(x + 28 * G.s, Y); g.moveTo(X, y - 3); g.lineTo(X, y + 21 * G.s); g.stroke(); g.lineWidth = 2.5; el(g, X, Y, G.s * 1.3 + 3); g.stroke(); }
  }
  function labLoop(ts) { lraf = 0; const dt = llt ? Math.min(.05, (ts - llt) / 1000) : 0; llt = ts; LB.T += dt; labDraw(); if (LB.T < 1 && lvis) lraf = requestAnimationFrame(labLoop); }
  const labKick = () => { llt = 0; if (!lraf && lvis) lraf = requestAnimationFrame(labLoop); };
  function labSet(c, v, t) { LB.prev = { c: LB.c, v: LB.v, t: LB.t }; if (LB.prev.c > c || LB.prev.v > v || LB.prev.t > t) LB.prev = { c: Math.min(c, LB.prev.c), v: Math.min(v, LB.prev.v), t: Math.min(t, LB.prev.t) }; LB.c = c; LB.v = v; LB.t = t; LB.T = 0; if (LB.sel && !(LB.sel[0] < c && LB.sel[1] < v && LB.sel[2] <= t)) LB.sel = null; labUi(); labKick(); }
  const nf = n => n.toLocaleString('ja-JP');
  function labUi() {
    $('lbC').value = LB.c; $('lbV').value = LB.v; $('lbT').value = LB.t; $('lbCv').textContent = LB.c + '個'; $('lbVv').textContent = LB.v + '個'; $('lbTv').textContent = LB.t + '個'; const N = labN(LB.c, LB.v, LB.t); $('lbN').innerHTML = `${LB.c} × ${LB.v} × （${LB.t}＋1） ＝ <b>${nf(N)}</b>文字`;
    const dC = LB.c < 19 ? labN(1, LB.v, LB.t) : 0, dT = LB.t < 27 ? LB.c * LB.v : 0; $('lbM').innerHTML = `部品は ${LB.c + LB.v + LB.t}個なのに、文字は ${nf(N)}個。` + (dC ? `子音をもう1個たすと、いっきに <b>${nf(dC)}文字</b> ふえます。` : dT ? `パッチムをもう1個たすと、いっきに <b>${nf(dT)}文字</b> ふえます。` : LB.v < 21 ? `母音をもう1個たすと、いっきに <b>${nf(LB.c * (LB.t + 1))}文字</b> ふえます。` : 'これで全部。いまの韓国語の部品で組める文字は、コンピューターの文字の表に、1つのこらず入っています。');
    const s = LB.sel; if (s) { const l = OC[s[0]], v = OV[s[1]], t = OT[s[2]], ch = compose(l, v, t), n = (l * 21 + v) * 28 + t; $('lbS').innerHTML = `<b lang="ko">${ch}</b><span><span lang="ko">${CHO[l]}（${l}番）・${JUNG[v]}（${v}番）${t ? `・${JONG[t]}（${t}番）` : '・パッチムなし（0番）'}</span><br>（${l}×21＋${v}）×28＋${t} ＝ ${nf(n)}<br>はじめの「<span lang="ko">가</span>」の番号 44,032 をたすと <b>${nf(44032 + n)}</b>。この文字の本当の番号も <b>${nf(ch.charCodeAt(0))}</b>（U+${ch.charCodeAt(0).toString(16).toUpperCase()}）。${44032 + n === ch.charCodeAt(0) ? 'ぴったり同じ！' : ''}</span>`; } else $('lbS').innerHTML = '<span>光っている点を1つタップすると、その文字と、番号の計算が出ます。</span>';
  }
  ['lbC', 'lbV', 'lbT'].forEach(id => $(id).addEventListener('input', () => labSet(+$('lbC').value, +$('lbV').value, +$('lbT').value)));
  $('lbP').addEventListener('click', e => { const b = e.target.closest('button'); if (b) labSet(...b.dataset.p.split(',').map(Number)); });
  lc.addEventListener('click', e => { const r = lc.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * lw, y = (e.clientY - r.top) / r.height * lh, G = labGeo(); for (let i = 0; i < LB.c; i++) { const [X, Y] = G.at(i), t = Math.floor((x - X) / G.s), v = Math.floor((y - Y) / G.s); if (t >= -2 && t < 30 && v >= -2 && v < 23) { LB.sel = [i, clamp(v, 0, LB.v - 1), clamp(t, 0, LB.t)]; SFX.grab(); labUi(); labDraw(); speak(compose(OC[i], OV[LB.sel[1]], OT[LB.sel[2]])); return; } } });
  function labSize() { lw = lc.clientWidth || 345; lh = lc.clientHeight || 460; ld = Math.min(2, window.devicePixelRatio || 1); lc.width = Math.round(lw * ld); lc.height = Math.round(lh * ld); labDraw(); }
  const VR = verify(); $('lbV2').innerHTML = `このページを開いたときに、式で作った ${nf(VR.n)}文字（<span lang="ko">${VR.first}</span> 〜 <span lang="ko">${VR.last}</span>）を、ブラウザが持っている文字の部品表とくらべました。<b>${nf(VR.ok)}文字が一致</b>。`;
  const OK2 = OFFICIAL.filter(([k, h]) => toHangul(k).s === h).length; $('nmChk').textContent = `国立国語院の規則と用例にある ${OFFICIAL.length}語を、このページの変換に入れると、${OK2}語が同じ表記になりました。`;

  // ================= 進行 =================
  function size() { W = cv.clientWidth || 345; H = cv.clientHeight || 520; D = Math.min(2, window.devicePixelRatio || 1); wide = W > 600; cv.width = Math.round(W * D); cv.height = Math.round(H * D); for (const k in BG) delete BG[k]; lay(); if (KU.pc.length) relay(); if (MK.stalls.length) { const ps = mkPos(MK.stalls.length); MK.stalls.forEach((s, i) => { s.x = ps[i].x; s.y = ps[i].y; s.w0 = ps[i].w; }); } }
  let drawMs = 0; function frame(ts) {
    raf = 0; if (!vis || document.hidden) { lt = 0; return; } const dt = lt ? Math.min(.05, (ts - lt) / 1000) : .016; lt = ts; T += dt; const t0 = performance.now(), g = cx; g.setTransform(D, 0, 0, D, 0, 0); g.globalAlpha = 1; if (shake > 0) { shake = Math.max(0, shake - dt * 3); g.translate(Math.sin(T * 70) * 5 * shake, Math.cos(T * 61) * 4 * shake); }
    (mode === 'kumi' ? kumiDraw : mode === 'name' ? nameDraw : mode === 'kuchi' ? mouthDraw : marketDraw)(g, dt); drawMs = drawMs * .95 + (performance.now() - t0) * .05; raf = requestAnimationFrame(frame);
  }
  function kick() { if (!raf) { lt = 0; raf = requestAnimationFrame(frame); } }
  function showStage() { const r = cv.getBoundingClientRect(); if (r.top < 40 || r.bottom > innerHeight + 90) window.scrollTo({ top: scrollY + r.top - 74, behavior: RM ? 'auto' : 'smooth' }); }
  function setMode(m) { mode = m; $('hgWrap').className = 'k-' + m; PT.length = 0; shake = 0; document.querySelectorAll('#hgTabs button').forEach(b => { const on = b.dataset.m === m; b.classList.toggle('on', on); b.setAttribute('aria-selected', on); }); ['kumi', 'name', 'kuchi', 'yatai'].forEach(k => $('p_' + k).hidden = k !== m); $('hgGo').hidden = true; if (m === 'kumi') kumiUi(); if (m === 'name') { nmIn(); nameGo(); } if (m === 'kuchi') { MO.t = 0; MO.quiz = null; MO.ans = ''; mouthUi(); } if (m === 'yatai') { MK.t = 0; marketHome(); } cv.setAttribute('aria-label', { kumi: '夜の市場の作業台。部品を看板へ運ぶと、ハングルの文字が組み上がります', name: '名前の部品が飛んで来て、名札の上でハングルに組み上がる絵', kuchi: '横から見た口の断面。舌やくちびるの動きと、息の流れが見えます', yatai: '夜の屋台通り。看板のハングルを読んで、注文の店をえらびます' }[m]); kick(); }
  $('hgTabs').addEventListener('click', e => { const b = e.target.closest('button'); if (b && b.dataset.m !== mode) { SFX.grab(); setMode(b.dataset.m); } });
  const go = () => { if (mode === 'kumi') startKumi(0); else marketStart(MK.lv); showStage(); kick(); }; $('hgGo').addEventListener('click', go);
  $('hgSnd').addEventListener('click', () => { snd = !snd; $('hgSnd').textContent = snd ? '🔊 音あり' : '🔇 音を出す'; $('hgSnd').setAttribute('aria-pressed', snd); if (snd) { ac(); SFX.done(); } });
  const pos = e => { const r = cv.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * W, (e.clientY - r.top) / r.height * H]; };
  cv.addEventListener('touchstart', e => { if (mode === 'kumi' && KU.st === 'play') { const [x, y] = pos(e.changedTouches[0]); if (hitTile(x, y) >= 0) e.preventDefault(); } }, { passive: false });
  cv.addEventListener('pointerdown', e => {
    const [x, y] = pos(e); if (mode === 'kumi') { if (KU.st === 'demo') { startKumi(0); return; } const i = hitTile(x, y); if (i >= 0 && !(KU.okT > 0 && !KU.free)) { KU.drag = { j: TRAY[i], i, x, y, x0: x, y0: y, id: e.pointerId, t: T }; SFX.grab(); try { cv.setPointerCapture(e.pointerId); } catch (q) {} } else if (KU.okT > .9 && !KU.free) startKumi((KU.mi + 1) % MAGIC.length); }
    else if (mode === 'yatai') { if (MK.st === 'learn' && MK.t > .5) { MK.st = 'ask'; MK.t = 0; speak(MK.tgt); marketUi(); } }
  });
  cv.addEventListener('pointermove', e => { const d = KU.drag; if (d && d.id === e.pointerId) { [d.x, d.y] = pos(e); } });
  const up = e => { const d = KU.drag; if (!d || d.id !== e.pointerId) return; KU.drag = null; const mv = Math.hypot(d.x - d.x0, d.y - d.y0), S = LAY; const inS = d.x > S.x - 20 && d.x < S.x + S.S + 20 && d.y - 34 < S.y + S.S + 34; if (e.type === 'pointercancel') return; if (mv < 12) drop(d.j, LAY.slot(d.i), LAY.cell * .86); else if (inS) drop(d.j, [d.x, d.y - 34], LAY.cell * 1.45, true); };
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
  cv.addEventListener('click', e => { if (mode !== 'yatai') return; const [x, y] = pos(e); if (MK.st === 'ng' && MK.t > .8) { MK.t = 9; return; } if (MK.st === 'home') { return; } if (MK.st !== 'ask') return; let b = -1; MK.stalls.forEach((s, i) => { if (Math.abs(x - s.x) < s.w0 * .53 && y > s.y - 4 && y < s.y + s.w0 * SH) b = i; }); if (b >= 0) choose(b); });
  cv.addEventListener('keydown', e => { if (mode === 'yatai' && MK.st === 'ask' && /^[1-6]$/.test(e.key) && MK.stalls[e.key - 1]) choose(e.key - 1); if ((e.key === 'Enter' || e.key === ' ') && !$('hgGo').hidden) { e.preventDefault(); go(); } else if (mode === 'yatai' && MK.st === 'learn' && e.key === 'Enter') { MK.st = 'ask'; MK.t = 0; marketUi(); } });
  if ('IntersectionObserver' in window) { new IntersectionObserver(l => { vis = l[l.length - 1].isIntersecting; if (vis) kick(); }).observe(cv); new IntersectionObserver(l => { lvis = l[l.length - 1].isIntersecting; if (lvis) { if (!LB.seen) { LB.seen = 1; LB.prev = { c: 0, v: 0, t: -1 }; LB.T = 0; } labKick(); } }, { threshold: .15 }).observe(lc); } else lvis = true;
  document.addEventListener('visibilitychange', () => { if (!document.hidden) kick(); });
  let rz = 0, rw = innerWidth; window.addEventListener('resize', () => { if (innerWidth === rw) return; rw = innerWidth; clearTimeout(rz); rz = setTimeout(() => { size(); labBase = null; labSize(); kick(); }, 120); });

  const shareText = () => mode === 'name' && NM.all.length ? '自分の名前をハングルで組み立てました！｜ハングルを組み立てるシミュレーター' : MK.res ? `夜の屋台通りで、ハングルの看板を ${MK.res.ok}／${MK.res.n} 読めました（読める看板 ${learned()}／${FOOD.length}）｜ハングルを組み立てるシミュレーター` : `ハングルは「組み立てる文字」。部品をくっつけて、ことばを作りました（${Object.keys(SV.mg).length}／${MAGIC.length}）｜ハングルを組み立てるシミュレーター`;
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { const b = $('copyBtn'), o = '結果をコピー'; try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); b.textContent = 'コピーしました'; } catch (e) { b.textContent = 'コピーできませんでした'; } setTimeout(() => b.textContent = o, 1600); });

  // ---------- 自動プレイ（テスト用）：文字を q の確率で読める人が、のこった候補からえらぶ。sp = 看板1つを見る秒数 ----------
  function auto(n, lv, o) {
    const kS = JSON.stringify(SV), kM = Object.assign({}, MK), kr = rnd; let win = 0, okS = 0; for (let g = 0; g < n; g++) {
      rnd = mulb(g * 31 + 7 + lv * 1000); SV = { ok: {}, miss: {}, best: {}, mg: {}, qz: 0 }; if (o.kn) FOOD.slice(0, o.kn).forEach(f => SV.ok[f.w] = 2); MK.seen = {}; MK.lv = lv; const L = LV[lv], q = makeQueue(lv); let lamps = 3, ok = 0; const taught = {};
      for (let k = 0; k < L.n && lamps > 0; k++) { const w = q[k], other = pool(lv).filter(x => x !== w).map(x => [lookAlike(w, x) * (L.id === 'e' ? -1 : 1) + rnd() * L.mixr, x]).sort((a, b) => b[0] - a[0]).slice(0, L.k - 1).map(x => x[1]), ws = shuf([w, ...other]); let c = -1;
        if (!o.idle) { const pr = c2 => Math.min(.97, o.q + (taught[c2] ? o.up || 0 : 0) + (L.teach && k >= 0 && !SV.ok[w] && !MK.seen[w] ? .3 : 0)); let cand = ws.slice(); [...w].forEach((ch, i) => { if (rnd() < pr(ch)) { const m = cand.filter(x => x[i] === ch); if (m.length) cand = m; } }); if (!L.sec || (o.sp * ws.length * (.75 + rnd() * .7)) < L.sec) c = cand[rnd() * cand.length | 0]; else c = rnd() < .5 ? pick(ws) : -1; } else if (!L.sec) { lamps = 0; break; }
        MK.seen[w] = 1; [...w].forEach(ch => taught[ch] = 1); if (c === w) ok++; else lamps--; }
      if (lamps > 0) win++; okS += ok; }
    SV = JSON.parse(kS); Object.assign(MK, kM); rnd = kr; return { win: Math.round(win / n * 100), ok: +(okS / n).toFixed(1) };
  }
  window.__t = {
    LV, compose, decomp, verify, toHangul, OFFICIAL, labN, MK, KU, NM, MO, LB, LAY, TRAY, FOOD, MAGIC, get SV() { return SV; }, setMode, startKumi, drop, curCh, nextJ, choose, marketStart, auto, learned, syl, get ms() { return +drawMs.toFixed(2); }, get koV() { return koV && koV.name; }, card: () => nameCard().toDataURL('image/png').length, nameCard,
    slot: j => { const p = LAY.slot(TRAY.indexOf(j)); return [p[0] / W, p[1] / H]; }, stall: w => { const s = MK.stalls.find(q => q.w === w); return s ? [s.x / W, (s.y + s.w0 * .3) / H] : null; }, off: () => OFFICIAL.filter(([k, h]) => toHangul(k).s !== h), set: o => { Object.assign(SV, o); }, food: (w, r) => foodC(w, r).toDataURL(),
    cost: () => { const o = {}, km = mode; for (const m of ['kumi', 'name', 'kuchi', 'yatai']) { const t = performance.now(), f = m === 'kumi' ? kumiDraw : m === 'name' ? nameDraw : m === 'kuchi' ? mouthDraw : marketDraw; if (m === 'yatai' && !MK.stalls.length) continue; cx.setTransform(D, 0, 0, D, 0, 0); f(cx, .001); const t1 = performance.now(); for (let i = 0; i < 40; i++) f(cx, .001); o[m] = +((performance.now() - t1) / 40).toFixed(2); } mode = km; return o; }
  };
  size(); labSize(); labUi(); nameCalc(); voices(); setMode('kumi'); kick();
})();
//END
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
    body = BODY.replace("__JTAB__", '<ul class="hg-j">' + "".join(f'<li><b lang="ko">{k}</b><small>{"音なし・ng" if k == "ㅇ" else v}</small></li>' for k, v in SND.items()) + "</ul>")
    js = JS
    for k, v in (("__TAB__", TAB), ("__OFF__", OFF), ("__FOOD__", FOOD), ("__MAGIC__", MAGIC), ("__LV__", LV), ("__MOUTH__", MOUTH), ("__SND__", SND)):
        js = js.replace(k, json.dumps(v, ensure_ascii=False))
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
    <p class="hg-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
  </div>
{body}
  <article class="article">
    <p class="hg-note">{esc(NOTE)}</p>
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
    print("wrote", out, os.path.getsize(out))
