# -*- coding: utf-8 -*-
"""サンタの世界一周 シミュレーター（2026-12-22・リクエスト「くりすます」）
   sims/santa-sekai/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_santa_sekai.py
   ①ゲーム：夜空のそりから、えんとつへプレゼントを落とす。横は そりの速さのまま（等速）・下は 1/2 g t^2（自由落下）を、そのまま計算。
   ②実験：時差を使って夜を追いかけると、何時間つかえるか。家の数・道のり・必要な速さ・そりの数。昼夜は USNO の太陽の略算式から毎フレーム計算。
   ③イブまでのカウントダウン（端末の時刻）と「いま24日の夜はどこ？」の地図（時差は Intl＝IANA の時差データ）。
   約束：小さい子も読むページなので、サンタを うたがう書き方は ぜったいにしない（解説も「もし計算してみると」「サンタのひみつ」）。
   陸の形は scripts/_world_rings.json（Natural Earth）。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "santa-sekai"
NAME = "サンタの世界一周 シミュレーター"
CAT = "あそぶ・実験"
REQ = "くりすます"   # 読者のリクエスト（原文のまま）
TITLE = "サンタの世界一周 シミュレーター｜一晩で世界中にプレゼントを配るには？そりのゲーム＆時差・速さの計算｜シミュラボ"
DESC = ("サンタのそりで夜空を飛び、えんとつへプレゼントを落とす無料ゲーム。少し手前で落とすのがコツです。"
        "昼と夜の境目が動く地球の上で、時差を使うと一晩が何時間にのびるか、1軒に何秒かけられるか、必要な速さは秒速何kmかも計算できます。"
        "クリスマスイブまでのカウントダウンと、いま24日の夜になっている場所が分かる世界地図つき。")
OG_T = "サンタの世界一周\nシミュレーター"
OG_D = "そりから えんとつへ、プレゼントを とどけよう。西へ飛ぶと、夜はなんと33時間にのびる？ 一晩で世界中に配るひみつを計算します。"
H1 = "サンタの世界一周<br>シミュレーター"
LEAD = ("サンタが一晩で世界中にプレゼントを配るひみつは、「西へ飛んで、夜を追いかける」こと。時差を使うと、8時間の夜が33時間にのびます。"
        "まずは、そりで えんとつへ とどけてみましょう。")

# ---------- 出どころのある数字（REFS で確かめたもの） ----------
SRC = dict(
    KIDS=2005453953,      # World Bank SP.POP.0014.TO World 2025（もとは国連 World Population Prospects）
    KIDS_Y=2025,
    LAND=129762630.687,   # World Bank AG.LND.TOTL.K2 World 2022（km2）
    BETA=0.71,            # ランダムな点を全部まわる最短の道のり ≒ 0.71 √(点の数×面積)（arXiv:2602.11250）
    C=299792.458,         # 光の速さ km/s（NIST）
    ISS=8.0,              # NASA：five miles per second ＝ 約 8 km/s
    SOUND=0.340,          # NASA Glenn：761 mph ＝ 約 340 m/s
    TZE=14, TZW=-11,      # IANA tz database：Pacific/Kiritimati +14、Pacific/Pago_Pago・Niue −11
    G=9.8,                # 重力（NASA NSSDCA：平均 9.820・赤道 9.780）
)
# ---------- このページで決めた設定（めやす） ----------
K = dict(
    H0=21,                        # 夜の始まり（子どもがねる時刻）
    NIGHT=8, NMIN=5, NMAX=11,     # 子どもがねている時間（時間）
    RATIO=50, KPH=2, STOP=0, SLED=0,
    PLACES=6, PER=4,              # ゲーム：6つの町 × 4軒
    LV=[
        dict(n="やさしい", v=[7.6, 8.6], h=[19, 20], cw=3.3, awake=0, quiet=0, wave=0, star=[9, 14, 19]),
        dict(n="ふつう", v=[8.6, 11.2], h=[18, 22], cw=2.7, awake=4, quiet=6, wave=0, star=[9, 13, 17]),
        dict(n="むずかしい", v=[10.2, 12.2], h=[17, 21.5], cw=2.3, awake=7, quiet=4, wave=1.6, star=[8, 12, 16]),
    ],
    PERF=0.55,                    # 「ぴったり」になる、まん中からのずれ（m）
)
SPAN = SRC["TZE"] - SRC["TZW"]
T_ALL = K["NIGHT"] + SPAN
N0 = SRC["KIDS"] * K["RATIO"] / 100 / K["KPH"]
L0 = SRC["BETA"] * math.sqrt(N0 * SRC["LAND"])
V0 = L0 / (T_ALL * 3600)
MS0 = T_ALL * 3600 / N0 * 1000
assert SPAN == 25 and T_ALL == 33


def oku(n):
    n = int(round(n / 1e4))
    a, b = divmod(n, 10000)
    return (f"{a}億" if a else "") + (f"{b}万" if b else "")


def lead(v, h): return v * math.sqrt(2 * h / SRC["G"])


def fall_svg():
    x0, y0, s = 46, 40, 11.0
    v, h = 10, 13
    T = math.sqrt(2 * h / SRC["G"])
    pts = [(x0 + v * T * i / 6 * s, y0 + 0.5 * SRC["G"] * (T * i / 6) ** 2 * s) for i in range(7)]
    path = "M" + " L".join(f"{x0 + v * T * i / 30 * s:.1f} {y0 + 0.5 * SRC['G'] * (T * i / 30) ** 2 * s:.1f}" for i in range(31))
    xe, ye = pts[-1]
    boxes = "".join(f'<g transform="translate({x:.1f} {y:.1f})"><rect x="-6" y="-6" width="12" height="12" rx="1.5" fill="#d64545"/><path d="M0 -6V6M-6 0H6" stroke="#ffd97a" stroke-width="2.4"/></g>' for x, y in pts)
    ticks = "".join(f'<path d="M{x:.1f} {y0 - 14} V{y0 - 20}" stroke="#ffd97a" stroke-width="2"/>' for x, _ in pts)
    return (f'<figure style="margin:14px 0"><svg viewBox="0 0 330 250" role="img" aria-label="落ちるプレゼントの図。横には同じ速さで進み、下へはだんだん速く落ちるので、えんとつの手前で落とす" style="width:100%;max-width:560px;display:block;margin:0 auto;background:#16264a;border-radius:12px">'
            f'<path d="M0 226H330V250H0Z" fill="#dfe9f7"/>{ticks}<path d="M{x0} {y0 - 17}H{xe:.1f}" stroke="#ffd97a" stroke-width="2"/>'
            f'<path d="{path}" fill="none" stroke="#9fc3ff" stroke-width="2" stroke-dasharray="4 4"/>'
            f'<path d="M{xe - 15:.1f} {ye + 8:.1f}h30v46h-30Z" fill="#a8553f"/><path d="M{xe - 18:.1f} {ye + 4:.1f}h36v8h-36Z" fill="#f4f8ff"/>{boxes}'
            f'<text x="{(x0 + xe) / 2:.0f}" y="16" fill="#ffe9b0" font-size="12.5" font-weight="700" text-anchor="middle">横：いつも同じ速さで進む</text>'
            f'<text x="24" y="150" fill="#cfe0ff" font-size="12.5" font-weight="700"><tspan x="24">下：だんだん</tspan><tspan x="24" dy="17">速く落ちる</tspan></text>'
            f'</svg><figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">図2：プレゼントは、横には進みながら落ちます。だから、えんとつの手前で落とします（同じ時間ごとの位置）。</figcaption></figure>')


def night_svg():
    """時差の帯：西へ動くと、窓（ねている時間）が うしろへずれて続く"""
    s = ""
    X = lambda u: 70 + (u - 0) * 7.2     # u = 最初の町が21時になってからの時間
    rows = [(14, "日付が最初に変わる島", "+14"), (9, "日本", "+9"), (1, "ヨーロッパの国ぐに", "+1"), (-5, "北アメリカの東がわ", "−5"), (-11, "南太平洋の島", "−11")]
    for i, (o, nm, tz) in enumerate(rows):
        y = 34 + i * 34
        a = 14 - o
        s += (f'<rect x="{X(0):.1f}" y="{y}" width="{33 * 7.2:.1f}" height="16" rx="4" fill="#eadfc4"/>'
              f'<rect x="{X(a):.1f}" y="{y}" width="{8 * 7.2:.1f}" height="16" rx="4" fill="#1d2f5c"/>'
              f'<text x="66" y="{y + 13}" font-size="12" font-weight="800" text-anchor="end" fill="#22304e">{tz}</text>'
              f'<text x="{X(0):.1f}" y="{y - 3}" font-size="10.5" fill="#59616c">{nm}</text>')
    ax = "".join(f'<text x="{X(u):.1f}" y="212" font-size="11" text-anchor="middle" fill="#22304e">{u}時間</text>' for u in (0, 8, 16, 24, 33))
    return (f'<figure style="margin:14px 0"><svg viewBox="0 0 330 222" role="img" aria-label="時差が14時間すすんだ場所からマイナス11時間の場所まで、子どもがねている8時間が順番にずれて、ぜんぶで33時間になる図" style="width:100%;max-width:560px;display:block;margin:0 auto;background:#fffdf6;border:1px solid var(--line);border-radius:12px">'
            f'{s}<path d="M{X(4):.1f} 42 L{X(29):.1f} 178" stroke="#d64545" stroke-width="2.4" stroke-dasharray="5 4"/><path d="M{X(29) - 9:.1f} 172 L{X(29) + 1:.1f} 180 L{X(29) - 1:.1f} 167Z" fill="#d64545"/>{ax}</svg>'
            f'<figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">図1：こい青が、子どものねている8時間（設定）。西へ飛ぶと（赤い線）、ずっと夜のまま、33時間つかえます。左の数字は世界標準時との差。</figcaption></figure>')


def sled_table():
    b = ""
    for k in (1, 100, 10000, 1000000):
        v = V0 / k
        sec = T_ALL * 3600 * k / N0
        vs = f"秒速 {v:,.0f} km" if v >= 10 else (f"秒速 {v:.1f} km" if v >= 1 else f"秒速 {v * 1000:.1f} m")
        ss = f"{sec:.1f} 秒" if sec >= 1 else f"{sec:.2g} 秒"
        b += f"<tr><td>{k:,} 台</td><td>{ss}</td><td>{vs}</td></tr>"
    return f'<div class="tbl-scroll"><table style="min-width:300px"><thead><tr><th>そりの数</th><th>1軒あたりの時間</th><th>1台の速さ</th></tr></thead><tbody>{b}</tbody></table></div>'


def const_table():
    r = [("世界の0〜14さいの子ども", f"{SRC['KIDS']:,} 人（{SRC['KIDS_Y']}年）", "世界銀行（もとは国連の人口推計）"),
         ("世界の陸の面積", f"約 {SRC['LAND'] / 1e4:,.0f} 万 km²（2022年）", "世界銀行"),
         ("時差のはんい", f"+{SRC['TZE']}時間 〜 −{-SRC['TZW']}時間（人がくらす場所）", "IANA の時差データ"),
         ("家をまわる道のり", f"{SRC['BETA']} × √（家の数 × 面積）", "数学の研究（arXiv）"),
         ("光・宇宙ステーション・音の速さ", "秒速 299,792.458 km・約 8 km・約 0.34 km", "NIST・NASA"),
         ("落ちるときの重力", f"{SRC['G']} m/s²", "NASA の値をまるめたもの"),
         ("プレゼントを配る割合・1軒の子どもの数", f"{K['RATIO']} %・{K['KPH']} 人（スライダーで変えられる）", "設定（めやす）"),
         ("子どもがねている時間", f"夜{K['H0'] - 12}時から{K['NIGHT']}時間（変えられる）", "設定（めやす）"),
         ("ゲームのそりの速さ", "／".join(f"{l['n']} 秒速{l['v'][0]}〜{l['v'][1]} m" for l in K["LV"]), "設定（めやす）"),
         ("ゲームのそりの高さ", "／".join(f"{l['n']} {l['h'][0]}〜{l['h'][1]} m" for l in K["LV"]), "設定（めやす）"),
         ("ゲームのえんとつのはば", "／".join(f"{l['n']} {l['cw']} m" for l in K["LV"]) + "（遊びやすいように、とても大きくしています）", "設定（めやす）")]
    return '<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>' + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in r) + "</tbody></table></div>"


FAQ = [
    ("サンタさんは、どうして一晩で世界中をまわれるのですか？",
     f"くわしいことは、サンタのひみつです。でも計算してみると、ヒントが1つ見つかります。地球は回っているので、夜は東から西へ動いていきます。"
     f"そりで西へ飛んで夜を追いかけると、{K['NIGHT']}時間の夜を、{T_ALL}時間につなげて使えます。"),
    ("クリスマスイブは、世界でいちばん長く数えると何時間ありますか？",
     f"人がくらす場所の時差は、いちばん進んだ +{SRC['TZE']}時間（キリバスのライン諸島）から、いちばんおそい −{-SRC['TZW']}時間（アメリカ領サモアやニウエ）まで、{SPAN}時間のひらきがあります。"
     f"だから、世界のどこかが12月24日である時間は、24＋{SPAN}＝{24 + SPAN}時間です。"),
    ("プレゼントを、えんとつの真上で落とすと、なぜ通りすぎるのですか？",
     f"プレゼントは、そりと同じ速さで横に進みながら落ちるからです。秒速10 m・えんとつの上13 m なら、落ちるまでに約{math.sqrt(26 / SRC['G']):.1f}秒かかり、その間に約{lead(10, 13):.0f} m 進みます。だから、その分だけ手前で落とします。"),
    ("世界には、子どもが何人いますか？",
     f"世界銀行の統計（もとは国連の人口推計）では、0〜14さいの子どもは、{SRC['KIDS_Y']}年に約{SRC['KIDS'] / 1e8:.1f}億人です。"
     "クリスマスのすごし方は、国や家によってちがいます。このページでは、プレゼントを配る割合を、自分でえらべます。"),
    ("南半球のクリスマスは、夏なのですか？",
     "はい。オーストラリアやニュージーランドなど、南半球の国では、12月は夏です。ゲームのはじめの町は、夏のクリスマスの町です。地球の絵を見ると、12月は南半球に太陽がよく当たり、昼が長いことが分かります。"),
    ("トナカイのメスにも、つのがありますか？",
     "あります。アメリカ食品医薬品局（FDA）の解説によると、オスのつのは秋の終わりに落ちることが多く、メスのつのは冬の間も残って、春に子どもが生まれるころまであるそうです。冬につのがあるトナカイは、メスかもしれません。"),
    ("この計算は、どこまで正確ですか？",
     "子どもの数・陸の面積・時差・光の速さは、参考資料で確かめた数字です。配る割合や1軒の子どもの数は、自分で変える設定です。家は陸にばらばらに散らばっているとして計算したので、道のりは大まかなめやすです。"),
]
REL = [("christmas-yosan", "🎄", "クリスマス予算シミュレーター"), ("sekai-jisa", "🕐", "世界の時差・いま何時？"),
       ("chikyu-hiruyoru-3d", "🌏", "昼と夜の地球 3D"), ("houbutsu-undou", "🎯", "放物運動のシミュレーター"),
       ("yuki-kesshou-dekikata", "❄️", "雪の結晶のでき方"), ("sekai-isshu", "✈️", "世界一周シミュレーター")]

ARTICLE = f"""
<h2>答え：西へ飛べば、一晩は{T_ALL}時間になる</h2>
<p>サンタが一晩で世界中をまわるひみつを、もし計算してみると、大事なのは<b>飛ぶ向き</b>だと分かります。</p>
<ul>
<li>地球は西から東へ回っています。だから、夜は<b>東から西へ</b>動いていきます。</li>
<li>人がくらす場所の時差は、+{SRC['TZE']}時間から −{-SRC['TZW']}時間まで。ひらきは<b>{SPAN}時間</b>です。</li>
<li>子どもがねている時間を{K['NIGHT']}時間とすると、西へ飛べば、{K['NIGHT']} ＋ {SPAN} ＝ <b>{T_ALL}時間</b>も使えます。</li>
</ul>
{night_svg()}
<p>反対に東へ飛ぶと、朝がどんどん近づいてきます。上の実験で「東へ」をおして、くらべてみましょう。</p>

<h2>① そりのゲームのあそび方</h2>
<ol>
<li>「そりに のる」をおします。絵をタップするか、大きなボタンをおすと、プレゼントが落ちます。</li>
<li>えんとつの<b>少し手前</b>で落とします。手前に落ちたら「はやい」、通りすぎたら「おそい」と、何 m ずれたかが出ます。</li>
<li>屋根に当たると、ゴトンと音がします。「ふつう」と「むずかしい」では、しずかさが0になると、その夜はおしまいです。</li>
<li>窓が明るい家は、まだ子どもがおきています。あかりが消えるまで待ちましょう。消えなければ、そっと通りすぎます（ねむってから、もう一度まわります）。</li>
</ol>
<p>6つの町を、東から西へまわります。はじめは夏の町、そのあと雪の町やオーロラの森へ進みます。町ごとに、そりの速さと高さが変わります。</p>

<h2>手前で落とすのは、横に進みながら落ちるから</h2>
{fall_svg()}
<p>そりから手をはなしたプレゼントは、横には<b>そりと同じ速さ</b>で進みつづけます。同時に、下へはだんだん速く落ちます。ゲームの中でも、この2つをそのまま計算しています。</p>
<ul>
<li>落ちるのにかかる時間 ＝ √（2 × 高さ ÷ 重力）</li>
<li>手前に取るきょり ＝ そりの速さ × 落ちるのにかかる時間</li>
</ul>
<p>たとえば、秒速10 m のそりが、えんとつの13 m 上を飛んでいると、落ちるのに約{math.sqrt(26 / SRC['G']):.2f}秒。手前に取るきょりは、約{lead(10, 13):.1f} m です。</p>
<div class="tbl-scroll"><table style="min-width:300px"><thead><tr><th>そりの速さ</th><th>10 m 上から</th><th>15 m 上から</th></tr></thead><tbody>{"".join(f"<tr><td>秒速 {v} m</td><td>{lead(v, 10):.1f} m 手前</td><td>{lead(v, 15):.1f} m 手前</td></tr>" for v in (8, 10, 12))}</tbody></table></div>
<p>速さが2倍なら、手前に取るきょりも2倍です。でも、高さが2倍になっても、きょりは約1.4倍にしかなりません。</p>

<h2>② 何軒を、どのくらいの速さでまわる？</h2>
<p>世界の0〜14さいの子どもは、約{SRC['KIDS'] / 1e8:.1f}億人です（{SRC['KIDS_Y']}年）。クリスマスを祝うかどうか、いつ、どのようにプレゼントをおくるかは、国や家によってちがいます。だから、配る割合は自分でえらべるようにしました。</p>
<p>はじめの設定（割合{K['RATIO']}％・1軒に{K['KPH']}人）で、もし計算してみると、次のようになります。</p>
<ol>
<li>家の数：{SRC['KIDS'] / 1e8:.2f}億人 × {K['RATIO']}％ ÷ {K['KPH']}人 ＝ <b>約{oku(N0)}軒</b></li>
<li>1軒に使える時間：{T_ALL}時間 ÷ 家の数 ＝ <b>約{MS0:.2f}ミリ秒</b>（1ミリ秒は、1秒の1000分の1）</li>
<li>道のり：{SRC['BETA']} × √（家の数 × 陸の面積）＝ <b>約{oku(L0)} km</b></li>
<li>速さ：道のり ÷ {T_ALL}時間 ＝ <b>秒速 約{V0:,.0f} km</b>。光の速さの約{V0 / SRC['C'] * 100:.1f}％です。</li>
</ol>
<p>そんなに速く飛べるなんて、サンタのひみつは、やっぱりすごいですね。</p>

<h2>もし、そりがたくさんあったら？</h2>
<p>手分けをすると、1台の仕事はぐっと楽になります。家で止まる時間を0秒として計算した表です。</p>
{sled_table()}
<p>音の速さは、およそ秒速0.34 km です。上の実験で、「1軒で止まる時間」をのばしながら、音の速さよりゆっくり配れるそりの数をさがしてみましょう。止まる時間が長いと、飛ぶ時間がへるので、必要なそりがふえます。</p>

<h2>③ 24日の夜は、どこから始まる？</h2>
<p>世界でいちばん早く24日の夜（18時）になるのは、太平洋にあるキリバスのライン諸島です。日本時間では、24日の<b>13時</b>。日本がまだお昼のときに、もうイブの夜が始まっています。</p>
<p>いちばんおそいのは、アメリカ領サモアやニウエなどの島です。そこで24日が終わるのは、日本時間の25日<b>20時</b>。世界のどこかが「24日の夜（18時〜24時）」である時間は、ぜんぶで{6 + SPAN}時間も続きます。</p>
<p>地図の上には、−12時間の時差を使う場所もあります。ただし、そこにあるハウランド島とベーカー島には、くらしている人がいません。だから、このページでは −{-SRC['TZW']}時間までを使っています。</p>

<h2>12月の昼と夜のかたち</h2>
<p>地球の絵の昼と夜は、その日時の太陽の位置から計算しています。12月24日ごろ、太陽は南緯23度あたりの真上にあります。だから、南半球は昼が長い夏、北半球は夜が長い冬です。</p>
<p>北極の近くは、1日中太陽がのぼりません。反対に、南極の近くは1日中しずみません。上の地球を回して、境目がななめになっていることを確かめてみましょう。</p>

<h2>使った数字</h2>
{const_table()}

<h2>かんたんにしていること（めやす）</h2>
<ul>
<li>プレゼントが落ちるとき、空気のていこうと風は、計算に入れていません。</li>
<li>家は、陸の上にばらばらに散らばっているとしました。本当は町に集まっているので、道のりは変わります。海をわたる分も入れていません。</li>
<li>そりは、いつも同じ速さで飛ぶとしました。速くなる時間・おそくなる時間は、考えていません。</li>
<li>{T_ALL}時間は、時差の両はしの場所を、ちょうどよい時刻に通ったときの、いちばん長い時間です。</li>
<li>「東へ」は、「西へ」のときと同じ速さで時差をまたいだとして計算しています。</li>
<li>地球の絵のそりは、向きと時刻を見せるための道すじです。全部の家の道は、かいていません。街のあかりの明るさも、絵のめやすです。</li>
<li>ゲームの町は、雰囲気をまねた絵です。本当にある町や建物ではありません。</li>
</ul>

<h2>まとめ：ひみつは「夜を追いかける」こと</h2>
<p>西へ飛べば、{K['NIGHT']}時間の夜が{T_ALL}時間になります。プレゼントは、そりが進む分だけ手前で落とすと、えんとつに入ります。24日の夜は、早めにおふとんに入って、サンタさんを待ちましょう。よいクリスマスを！</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "世界銀行「Population ages 0-14, total（World）」 " + a("https://data.worldbank.org/indicator/SP.POP.0014.TO?locations=1W") + f"（{SRC['KIDS_Y']}年 {SRC['KIDS']:,}人。国連人口部「World Population Prospects」の年齢別の割合を使った推計）",
    "世界銀行「Land area (sq. km)（World）」 " + a("https://data.worldbank.org/indicator/AG.LND.TOTL.K2?locations=1W") + "（2022年 129,762,631 km²）",
    "IANA「Time Zone Database」（2026f） " + a("https://data.iana.org/time-zones/tzdb/australasia") + "（Pacific/Kiritimati は +14時間、Pacific/Pago_Pago と Pacific/Niue は −11時間。ハウランド島・ベーカー島は、くらす人がいないと書かれている）",
    "アメリカ海軍天文台（USNO）「Computing Approximate Solar Coordinates」 " + a("https://aa.usno.navy.mil/faq/sun_approx") + "（太陽の位置の略算式。昼と夜の境目の計算に使用）",
    "「An Improved Upper Bound for the Euclidean TSP Constant Using Band Crossovers」arXiv:2602.11250 " + a("https://arxiv.org/abs/2602.11250") + "（ばらばらの点を全部まわる、いちばん短い道のりの定数は、およそ0.71と見積もられている）",
    "NIST「speed of light in vacuum」 " + a("https://physics.nist.gov/cgi-bin/cuu/Value?c") + "（299,792,458 m/s）",
    "NASA「Space Station Facts and Figures」 " + a("https://www.nasa.gov/international-space-station/space-station-facts-and-figures/") + "（国際宇宙ステーションの速さは、秒速5マイル＝約8 km）",
    "NASA Glenn Research Center「Speed of Sound」 " + a("https://www.grc.nasa.gov/www/k-12/BGP/sound.html") + "（海面の高さで、時速およそ761マイル＝秒速約340 m）",
    "NASA NSSDCA「Earth Fact Sheet」 " + a("https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html") + "（地球の重力）",
    "アメリカ食品医薬品局（FDA）「Fun Facts about Reindeer and Caribou」 " + a("https://www.fda.gov/animal-veterinary/animal-health-literacy/fun-facts-about-reindeer-and-caribou") + "（トナカイのつの）",
    "アメリカ議会図書館のブログ「Jingle Bells」 " + a("https://blogs.loc.gov/music/2010/12/jingle-bells/") + "（ゲームで少しずつ鳴る曲。ジェームズ・ピアポントが1857年に発表。音はこのページのプログラムで作っています）",
    "地図の陸の形：Natural Earth（だれでも自由に使える地図データ）をかんたんにしたもの",
]

STAGE = r"""
<style>
.panel h2.st-h{margin:30px 0 10px;padding:0;border:0;font-size:18px;letter-spacing:.02em;color:var(--ink);display:block}
.panel h2.st-h:first-child{margin-top:0}
.st-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fdf1ee;border:1.5px solid #e2a595;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}
.st-req b{color:#a5281b;font-size:12.5px;white-space:nowrap}
.st-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
.st-eve{display:flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:2px 10px;background:#17452f;color:#fff;border-radius:12px;padding:9px 12px;margin:0 0 10px;font-size:13.5px;font-weight:700;line-height:1.5;text-align:center}
.st-eve b{font-size:19px;color:#ffe08a;font-variant-numeric:tabular-nums}
#stWrap{position:relative;border-radius:16px;overflow:hidden;background:#0d1a3a;box-shadow:0 8px 24px rgba(13,26,58,.28)}
#stMain{display:block;width:100%;aspect-ratio:16/9;touch-action:manipulation;cursor:pointer;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;outline-offset:-3px}
.st-hud{position:absolute;left:10px;right:10px;top:9px;display:flex;justify-content:space-between;align-items:flex-start;pointer-events:none;color:#fff;text-shadow:0 1px 4px rgba(0,0,0,.6);font-weight:800;line-height:1.25}
.st-hud div:last-child{text-align:right}
.st-hud b{font-size:23px;font-variant-numeric:tabular-nums}
.st-hud small{display:block;font-size:12px;font-weight:700}
.st-prog{position:absolute;left:0;right:0;top:0;height:4px;background:rgba(255,255,255,.18)}
.st-prog i{display:block;height:100%;width:0;background:#ffd36b}
.st-card{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;padding:10px;text-align:center;color:#fff}
.st-card.res{justify-content:center;background:rgba(9,17,42,.62)}
.st-card button,.st-drop{border:0;font:inherit;font-weight:800;cursor:pointer;color:#fff;background:#c9302c;border-radius:14px;box-shadow:0 4px 0 #7f1a18;touch-action:manipulation}
.st-card button{font-size:19px;padding:13px 28px;min-height:54px}
.st-card button.sub{background:#24508a;box-shadow:0 4px 0 #14305a;font-size:15px;padding:10px 16px;min-height:48px}
.st-card button:active,.st-drop:active{transform:translateY(3px);box-shadow:0 1px 0 #7f1a18}
.st-card .t{font-size:21px;font-weight:800;margin:0 0 4px}
.st-card .n{font-size:14px;margin:4px 0;line-height:1.6;font-weight:700}
.st-card .n b{font-size:21px;color:#ffe08a}
.st-card .new{color:#ffe08a}
.st-card .bt{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin-top:10px}
.st-stars{display:flex;gap:8px;justify-content:center;margin:4px 0}
.st-stars svg{width:44px;height:44px}
.st-stars svg.on{animation:stPop .5s cubic-bezier(.2,1.8,.5,1) both}
@keyframes stPop{from{transform:scale(.2) rotate(-30deg);opacity:0}to{transform:none;opacity:1}}
.st-drop{display:block;width:100%;font-size:19px;min-height:62px;margin-top:10px}
.st-chips{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0 0}
.st-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 14px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:42px}
.st-chips button.on{background:#17452f;border-color:#17452f;color:#fff}
.st-msg{font-size:14px;color:var(--ink);background:#eef3ee;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.65;overflow-wrap:anywhere}
.st-hint{font-size:13px;color:var(--ink-2);margin:8px 0;line-height:1.75}
.st-earth{background:#0a1228;border-radius:16px;color:#e9eefb;overflow:hidden;padding:0 0 12px}
#stGlobe{display:block;width:100%;aspect-ratio:16/9;touch-action:pan-y;cursor:grab}
.st-tl{padding:0 14px}
.st-tl input{width:100%;height:34px;accent-color:#ffcf5c;margin:0}
.st-tl .r{display:flex;gap:8px;flex-wrap:wrap}
.st-tl button{flex:1 1 0;white-space:nowrap;border:1.5px solid #41588f;background:#172449;color:#e9eefb;border-radius:12px;font:inherit;font-size:13.5px;font-weight:800;min-height:46px;padding:6px 4px;cursor:pointer}
.st-tl button.on{background:#ffcf5c;border-color:#ffcf5c;color:#1b2340}
.st-tl p{margin:8px 0 0;font-size:13.5px;line-height:1.65}
.st-tl p b{color:#ffcf5c}
.st-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px 20px;margin-top:14px}
.st-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.st-sl label b{font-size:14px;color:#a5281b;font-variant-numeric:tabular-nums;text-align:right;white-space:nowrap}
.st-sl input[type=range]{width:100%;height:34px;accent-color:#c9302c}
.st-out{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));border:1px solid var(--line);border-radius:12px;margin-top:10px;overflow:hidden;background:#fff}
.st-out div{padding:10px 8px;text-align:center;min-width:0;border-left:1px solid var(--line)}
.st-out div:first-child{border-left:0}
.st-out span{display:block;font-size:12px;color:var(--ink-2);font-weight:700}
.st-out b{display:block;font-size:18px;line-height:1.35;margin:2px 0;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.st-out small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45}
#stMeter{display:block;width:100%;height:92px;margin-top:10px}
#stMap{display:block;width:100%;aspect-ratio:2/1;border-radius:12px;background:#0a1228}
.st-leg{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12.5px;margin:8px 0;font-weight:700}
.st-leg i{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:5px;vertical-align:-1px;border:1px solid rgba(0,0,0,.25)}
.st-count{display:flex;justify-content:center;gap:8px;margin:8px 0}
.st-count div{background:#17452f;color:#fff;border-radius:12px;padding:8px 4px;flex:1 1 0;max-width:120px;text-align:center}
.st-count b{display:block;font-size:30px;line-height:1.2;color:#ffe08a;font-variant-numeric:tabular-nums}
.st-count span{font-size:12px;font-weight:700}
.st-ctrl{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 4px}
.st-ctrl .btn{width:auto;padding:11px 16px;min-height:46px}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}
[hidden]{display:none!important}
@media (max-width:640px){#stMain{aspect-ratio:4/5}#stGlobe{aspect-ratio:1/1}.st-grid{grid-template-columns:1fr}.st-out{grid-template-columns:1fr 1fr}.st-out div:nth-child(3){border-left:0}.st-out div:nth-child(n+3){border-top:1px solid var(--line)}}
@media (prefers-reduced-motion:reduce){.st-stars svg.on{animation:none}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div class="st-eve" id="stEve" aria-live="off"></div>
    <h2 class="st-h">① そりに乗って、えんとつへ とどけよう</h2>
    <div id="stWrap">
      <canvas id="stMain" tabindex="0" aria-label="夜空を飛ぶサンタのそりの絵。タップすると、プレゼントを落とします"></canvas>
      <div class="st-prog"><i id="stProg"></i></div>
      <div class="st-hud"><div><b id="hN">0</b><small id="hP"></small></div><div><small id="hV"></small><small id="hQ"></small></div></div>
      <div class="st-card" id="stCard"><button type="button" id="stGo">▶ そりに のる</button></div>
    </div>
    <button type="button" class="st-drop" id="stDrop" hidden>🎁 プレゼントを おとす</button>
    <div class="st-chips" role="group" aria-label="むずかしさ">
      <button type="button" data-lv="0" class="on" aria-pressed="true">やさしい</button><button type="button" data-lv="1" aria-pressed="false">ふつう</button><button type="button" data-lv="2" aria-pressed="false">むずかしい</button>
      <button type="button" id="stSnd" aria-pressed="false">🔇 音を出す</button>
    </div>
    <p class="st-msg" id="stMsg" aria-live="polite">えんとつの 少し手前で おとすのが コツだよ。</p>

    <h2 class="st-h">② 地球を回って、夜を追いかけよう</h2>
    <div class="st-earth">
      <canvas id="stGlobe" aria-label="太陽の位置から計算した、昼と夜の地球の絵。サンタのそりが世界をまわります。横になぞると地球が回ります"></canvas>
      <div class="st-tl">
        <input type="range" id="gT" min="0" max="1000" value="0" aria-label="時間を進める">
        <div class="r"><button type="button" id="gPlay">⏸ とめる</button><button type="button" data-dir="1" class="on" aria-pressed="true">← 西へ飛ぶ</button><button type="button" data-dir="-1" aria-pressed="false">東へ飛ぶ →</button></div>
        <p id="gMsg" aria-live="off"></p>
      </div>
    </div>
    <div class="st-grid">
      <div class="st-sl"><label for="sN"><span>子どもが ねている時間</span><b id="vN"></b></label><input type="range" id="sN" step="0.5"></div>
      <div class="st-sl"><label for="sR"><span>プレゼントを配る 子どもの割合</span><b id="vR"></b></label><input type="range" id="sR" min="1" max="100" step="1"></div>
      <div class="st-sl"><label for="sK"><span>1軒にいる 子どもの数</span><b id="vK"></b></label><input type="range" id="sK" min="1" max="4" step="0.5"></div>
      <div class="st-sl"><label for="sS"><span>1軒で 止まる時間</span><b id="vS"></b></label><input type="range" id="sS" min="0" max="60" step="1"></div>
      <div class="st-sl"><label for="sL"><span>手分けする そりの数</span><b id="vL"></b></label><input type="range" id="sL" min="0" max="7" step="0.05"></div>
    </div>
    <div class="st-out">
      <div><span>使える時間</span><b id="oT"></b><small id="oT2"></small></div>
      <div><span>まわる家</span><b id="oN"></b><small id="oN2"></small></div>
      <div><span>1軒に使える時間</span><b id="oS"></b><small id="oS2"></small></div>
      <div><span>そり1台の速さ</span><b id="oV"></b><small id="oV2"></small></div>
    </div>
    <canvas id="stMeter" role="img" aria-label="そりの速さを、音・宇宙ステーション・光とくらべる目もり"></canvas>
    <p class="st-msg" id="oMsg"></p>

    <h2 class="st-h">③ いま、24日の夜は どこ？</h2>
    <p class="st-hint" id="cHead" style="text-align:center;font-weight:800;color:var(--ink);font-size:15px"></p>
    <div class="st-count" id="cBox"></div>
    <canvas id="stMap" role="img" aria-label="世界地図。昼と夜の境目と、それぞれの町が24日の夜かどうかを色で表します"></canvas>
    <div class="st-leg"><span><i style="background:#8f9bb5"></i>まだ24日の夜の前</span><span><i style="background:#ffcf3f"></i>24日の夜（18時から）</span><span><i style="background:#ef5a4c"></i>25日になった</span></div>
    <div class="st-sl"><label for="mT"><span>時刻を動かす</span><b id="vM"></b></label><input type="range" id="mT" min="0" max="1000" value="0"></div>
    <div class="st-chips" style="margin-top:4px"><button type="button" id="mNow" class="on">いまの時刻</button><button type="button" id="mPlay">▶ イブの夜が動くようす</button></div>
    <p class="st-msg" id="mMsg"></p>

    <div class="st-ctrl"><button class="btn btn-primary" id="shareBtn" type="button">𝕏 でシェア</button><button class="btn btn-ghost" id="copyBtn" type="button">けっかをコピー</button><span id="shareCount"></span></div>
  </section>
"""

CITIES = [  # 名前, 緯度, 経度, IANAの地域名
    ("ライン諸島", 1.9, -157.4, "Pacific/Kiritimati"), ("サモア", -13.8, -171.8, "Pacific/Apia"), ("オークランド", -36.8, 174.8, "Pacific/Auckland"), ("フィジー", -18.1, 178.4, "Pacific/Fiji"),
    ("シドニー", -33.9, 151.2, "Australia/Sydney"), ("東京", 35.7, 139.7, "Asia/Tokyo"), ("札幌", 43.1, 141.4, "Asia/Tokyo"), ("ソウル", 37.6, 127.0, "Asia/Seoul"),
    ("パース", -31.9, 115.9, "Australia/Perth"), ("北京", 39.9, 116.4, "Asia/Shanghai"), ("マニラ", 14.6, 121.0, "Asia/Manila"), ("シンガポール", 1.3, 103.8, "Asia/Singapore"),
    ("ジャカルタ", -6.2, 106.8, "Asia/Jakarta"), ("バンコク", 13.8, 100.5, "Asia/Bangkok"), ("デリー", 28.6, 77.2, "Asia/Kolkata"), ("ムンバイ", 19.1, 72.9, "Asia/Kolkata"),
    ("ドバイ", 25.2, 55.3, "Asia/Dubai"), ("モスクワ", 55.8, 37.6, "Europe/Moscow"), ("イスタンブール", 41.0, 29.0, "Europe/Istanbul"), ("ナイロビ", -1.3, 36.8, "Africa/Nairobi"),
    ("カイロ", 30.0, 31.2, "Africa/Cairo"), ("ヘルシンキ", 60.2, 24.9, "Europe/Helsinki"), ("ケープタウン", -33.9, 18.4, "Africa/Johannesburg"), ("ローマ", 41.9, 12.5, "Europe/Rome"),
    ("ベルリン", 52.5, 13.4, "Europe/Berlin"), ("パリ", 48.9, 2.4, "Europe/Paris"), ("ラゴス", 6.5, 3.4, "Africa/Lagos"), ("ロンドン", 51.5, -0.1, "Europe/London"),
    ("アクラ", 5.6, -0.2, "Africa/Accra"), ("レイキャビク", 64.1, -21.9, "Atlantic/Reykjavik"), ("ヌーク", 64.2, -51.7, "America/Nuuk"), ("リオデジャネイロ", -22.9, -43.2, "America/Sao_Paulo"),
    ("ブエノスアイレス", -34.6, -58.4, "America/Argentina/Buenos_Aires"), ("ニューヨーク", 40.7, -74.0, "America/New_York"), ("リマ", -12.0, -77.0, "America/Lima"),
    ("シカゴ", 41.9, -87.6, "America/Chicago"), ("メキシコシティ", 19.4, -99.1, "America/Mexico_City"), ("デンバー", 39.7, -105.0, "America/Denver"), ("ロサンゼルス", 34.1, -118.2, "America/Los_Angeles"),
    ("アンカレジ", 61.2, -149.9, "America/Anchorage"), ("ホノルル", 21.3, -157.9, "Pacific/Honolulu"), ("アメリカ領サモア", -14.3, -170.7, "Pacific/Pago_Pago"),
]

JS = r"""
(() => {
  'use strict';
  const K = __CONST__, SRC = __SRC__, CITIES = __CITIES__, RINGS = __RINGS__;
  const $ = id => document.getElementById(id);
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const TAU = Math.PI * 2, RAD = Math.PI / 180;
  const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t;
  const rngOf = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const gauss = r => Math.sqrt(-2 * Math.log(r() + 1e-12)) * Math.cos(TAU * r());
  const store = { get(k) { try { return JSON.parse(localStorage.getItem('simulab:santa-sekai:' + k)); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem('simulab:santa-sekai:' + k, JSON.stringify(v)); } catch (e) {} } };

  // ==================== 音（はじめは消音） ====================
  let AC = null, sndOn = false, master = null;
  function sndInit() { if (AC) return; const C = window.AudioContext || window.webkitAudioContext; if (!C) return; AC = new C(); master = AC.createGain(); master.gain.value = 0.5; master.connect(AC.destination); }
  function tone(f, t0, d, g, type) { if (!AC || !sndOn) return; const o = AC.createOscillator(), a = AC.createGain(), t = AC.currentTime + t0; o.type = type || 'sine'; o.frequency.value = f; a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g, t + 0.008); a.gain.exponentialRampToValueAtTime(0.0008, t + d); o.connect(a); a.connect(master); o.start(t); o.stop(t + d + 0.05); }
  function bellNote(f, t0, d) { tone(f, t0, d, 0.2, 'triangle'); tone(f * 2.01, t0, d * 0.8, 0.08); tone(f * 4.1, t0, d * 0.4, 0.035); }
  function jingle(g) { [5210, 6340, 7480].forEach((f, i) => tone(f * (0.985 + Math.random() * 0.03), i * 0.006, 0.09, g)); }
  function noise(d, f, g, q) { if (!AC || !sndOn) return; const n = AC.sampleRate * d | 0, b = AC.createBuffer(1, n, AC.sampleRate), c = b.getChannelData(0); for (let i = 0; i < n; i++) c[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 2; const s = AC.createBufferSource(), fl = AC.createBiquadFilter(), a = AC.createGain(); s.buffer = b; fl.type = 'bandpass'; fl.frequency.value = f; fl.Q.value = q || 0.8; a.gain.value = g; s.connect(fl); fl.connect(a); a.connect(master); s.start(); }
  // ジェームズ・ピアポント（1857年）の曲の、サビの49音。[音の高さ（半音）, 長さ（拍）]
  const E = 16, F = 17, G5 = 19, C5 = 12, D = 14;
  const SONG = [[E, 1], [E, 1], [E, 2], [E, 1], [E, 1], [E, 2], [E, 1], [G5, 1], [C5, 1.5], [D, .5], [E, 4], [F, 1], [F, 1], [F, 1.5], [F, .5], [F, 1], [E, 1], [E, 1], [E, .5], [E, .5], [E, 1], [D, 1], [D, 1], [E, 1], [D, 2], [G5, 2],
    [E, 1], [E, 1], [E, 2], [E, 1], [E, 1], [E, 2], [E, 1], [G5, 1], [C5, 1.5], [D, .5], [E, 4], [F, 1], [F, 1], [F, 1.5], [F, .5], [F, 1], [E, 1], [E, 1], [E, .5], [E, .5], [G5, 1], [G5, 1], [F, 1], [D, 1], [C5, 4]];
  const hz = n => 261.63 * Math.pow(2, n / 12);
  function playPart(i, n, beat) { let t = 0; for (let k = 0; k < n; k++) { const s = SONG[(i + k) % SONG.length]; bellNote(hz(s[0]), t, 0.55 + s[1] * 0.25); t += Math.min(s[1], 2) * beat; } }

  // ==================== ゲームの計算（絵とは別。自動テストも同じ関数を使う） ====================
  const HW = 4.2, EAVE = 4, PEAK = 6.2, CTOP = 7.6, FLAT = { 2: 4.7 };
  const roofY = (p, dx) => { const a = Math.abs(dx); return a > HW ? -1 : FLAT[p] || EAVE + (1 - a / HW) * (PEAK - EAVE); };
  const fallT = dh => Math.sqrt(2 * Math.max(0, dh) / SRC.G);
  const leadOf = (v, y) => v * fallT(y - CTOP);
  function newGame(lv, seed) {
    const L = K.LV[lv], r = rngOf(seed), g = { lv, L, r, t: 0, x: 0, y: 0, v: 0, houses: [], gifts: [], ev: [], score: 0, combo: 0, maxCombo: 0, n: 0, perf: 0, roof: 0, seen: 0, skip: 0, errs: [], cool: 0, over: false, why: '', quiet: L.quiet, ph: r() * TAU, pv: [], phh: [], place: 0, drops: 0 };
    for (let p = 0; p < K.PLACES; p++) { const q = p === 0 ? 0 : r(); g.pv.push(lerp(L.v[0], L.v[1], q)); g.phh.push(lerp(L.h[0], L.h[1], r())); }
    let x = 0;
    for (let p = 0; p < K.PLACES; p++) for (let i = 0; i < K.PER; i++) { x += g.pv[p] * (i === 0 ? (p === 0 ? 3.9 : 4.3) : lerp(2.35, 3.1, r())); if (i > 0) x = Math.max(x, g.houses[g.houses.length - 1].x + 17); g.houses.push({ i: g.houses.length, p, x, co: lerp(-1.7, 1.7, r()), given: 0, awake: false, off: 0, stay: false, passed: false, tree: r() * 3 | 0, stir: 0 }); }
    const idx = g.houses.map((h, i) => i).filter(i => i >= 3); for (let k = 0; k < L.awake; k++) { const h = g.houses[idx.splice(r() * idx.length | 0, 1)[0]]; h.awake = true; h.stay = r() < 0.45; h.off = lerp(0.35, 1.0, r()); }
    g.y = g.phh[0]; g.v = g.pv[0]; g.end = x + 26; return g;
  }
  function drop(g) { if (g.over || g.cool > 0) return false; g.cool = 0.9; g.drops++; g.gifts.push({ x0: g.x, y0: g.y - 0.6, v: g.v, t: 0, x: g.x, y: g.y - 0.6, st: 0, near: null, c: g.drops % 4, rot: 0 }); g.ev.push({ k: 'drop' }); return true; }
  function noiseUp(g, h, n) { if (h) h.stir = 1.6; if (g.L.quiet) { g.quiet = Math.max(0, g.quiet - n); if (g.quiet === 0 && !g.over) { g.over = true; g.why = 'noise'; g.ev.push({ k: 'over' }); } } }
  function step(g, dt) {
    g.t += dt; if (g.cool > 0) g.cool -= dt;
    const nx = g.houses.find(h => !h.passed && h.x + h.co > g.x + leadOf(g.v, g.y) - 1.5), p = nx ? nx.p : g.place;
    if (p !== g.place) { g.place = p; g.ev.push({ k: 'place', p }); }
    const f = 1 - Math.exp(-dt * 2.2); g.v += (g.pv[p] - g.v) * f;
    const ty = g.phh[p] + (g.L.wave ? Math.sin(g.t * 0.9 + g.ph) * g.L.wave : 0); g.y += (ty - g.y) * f; g.x += g.v * dt;
    for (const h of g.houses) {
      if (h.passed) continue; const d = h.x + h.co - g.x, ld = leadOf(g.v, g.y);
      if (h.awake && !h.stay && d < ld + g.v * h.off) { h.awake = false; g.ev.push({ k: 'off', h }); }
      if (d < -6) { h.passed = true; if (!h.given) { if (h.awake) { g.skip++; g.score += 5; g.ev.push({ k: 'skip', h }); } else g.combo = 0; } }
    }
    for (const q of g.gifts) {
      if (q.st) { q.t += dt; continue; }
      const px = q.x, py = q.y; q.t += dt; q.x = q.x0 + q.v * q.t; q.y = q.y0 - 0.5 * SRC.G * q.t * q.t;
      if (py > CTOP && q.y <= CTOP) {
        const k = (py - CTOP) / (py - q.y), xx = lerp(px, q.x, k); let b = null, bd = 13;
        for (const h of g.houses) { const d = Math.abs(xx - h.x - h.co); if (d < bd) { bd = d; b = h; } }
        q.near = b; q.err = b ? xx - b.x - b.co : null;
        if (b) {
          if (!b.given) g.errs.push(q.err);
          if (bd <= g.L.cw / 2 + 0.12 && !b.given) {
            if (b.awake) { g.seen++; g.combo = 0; q.st = 9; q.t = 0; b.given = 0; g.ev.push({ k: 'seen', h: b }); noiseUp(g, b, 2); continue; }
            const pf = bd <= K.PERF; b.given = pf ? 2 : 1; b.gt = g.t; g.n++; if (pf) g.perf++; g.combo++; g.maxCombo = Math.max(g.maxCombo, g.combo);
            const pt = (pf ? 20 : 10) + Math.min(10, g.combo - 1); g.score += pt; q.st = 9; g.ev.push({ k: 'in', h: b, pf, pt, combo: g.combo }); continue;
          }
        }
      }
      for (const h of g.houses) {
        const dx = q.x - h.x; if (Math.abs(dx) > HW) continue; let ry = roofY(h.p, dx); if (Math.abs(q.x - h.x - h.co) < g.L.cw / 2 + 0.3) ry = CTOP - 0.2;
        if (q.y <= ry) { q.y = ry; q.st = 1; q.t = 0; q.h = h; q.vx = (dx >= 0 ? 1 : -1) * 3.2; g.roof++; g.combo = 0; g.ev.push({ k: 'roof', h, q }); noiseUp(g, h, 1); break; }
      }
      if (!q.st && q.y <= 0.45) { q.y = 0.45; q.st = 2; q.t = 0; g.combo = 0; g.ev.push({ k: 'snow', q }); }
    }
    g.gifts = g.gifts.filter(q => q.st !== 9 && q.x > g.x - 60);
    if (!g.over && g.x > g.end) { g.over = true; g.why = 'done'; g.ev.push({ k: 'over' }); }
  }
  function botStep(g, sd) {   // いちばん近い家の「ちょうど」の時刻に、sd（秒）のばらつきで おす
    for (const h of g.houses) { if (h.passed || h.given || h.tried) continue; const d = h.x + h.co - g.x - g.v * fallT(g.y - 0.6 - CTOP); if (h.jit === undefined) h.jit = gauss(g.r) * sd; if (d / g.v <= h.jit) { h.tried = true; if (!h.awake) drop(g); } break; }
  }
  const starsOf = g => { const n = g.L.star.filter(s => g.n >= s).length; return g.why === 'noise' ? 0 : n; };
  function autoPlay(lv, sd, seed) { const g = newGame(lv, seed); let i = 0; while (!g.over && i++ < 60000) { botStep(g, sd); step(g, 1 / 60); g.ev.length = 0; } return g; }

  // ==================== ゲームの絵 ====================
  const cv = $('stMain'), cx = cv.getContext('2d'); let W = 0, Hh = 0, DPR = 1;
  const PL = [
    { n: 'みなみの島の 夏の町', s: '南半球は、夏のクリスマス', sky: ['#0b2048', '#1f5a80', '#e0a77c'], far: '#1c4a6b', far2: '#163c5a', mid: '#123248', g: ['#7f9c70', '#3e5d4c'], snow: 0 },
    { n: '雪の つもる 山ざとの町', s: '山からの風が つめたい', sky: ['#0a1534', '#22386b', '#6d82b4'], far: '#6f86b6', far2: '#4c6295', mid: '#25365f', g: ['#e9f0fb', '#a4b8dc'], snow: 1 },
    { n: 'さばくの 星の町', s: '夜の さばくは 冷えるよ', sky: ['#120f38', '#3b2a63', '#b8707c'], far: '#5a3d6d', far2: '#472f5c', mid: '#33244a', g: ['#caa27c', '#80605c'], snow: 0 },
    { n: '北の国の 森', s: 'オーロラが 出ているよ', sky: ['#050d24', '#0c2a45', '#1f5a66'], far: '#2b4f6d', far2: '#1c3a56', mid: '#0f2438', g: ['#dbe9f7', '#8aa6cb'], snow: 1.5 },
    { n: '石だたみの 古い町', s: '高い塔が ならんでいるね', sky: ['#111737', '#3a3a6c', '#9d7a93'], far: '#4c4a7c', far2: '#3b3a68', mid: '#2a2a50', g: ['#e4e6f4', '#9ba2c6'], snow: 0.7 },
    { n: '大きな ビルの町', s: 'もうすぐ 世界一周！', sky: ['#0a1130', '#20376b', '#5a6da6'], far: '#2c4478', far2: '#213561', mid: '#18274b', g: ['#e6ebf6', '#98a8cb'], snow: 1 }];
  const bgs = [];
  const mk = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, w | 0); c.height = Math.max(1, h | 0); return c; };
  function buildBg(p) {
    if (bgs[p]) return bgs[p];
    const q = PL[p], r = rngOf(91 + p * 17), w = cv.width, h = cv.height, u = h / 42, gy = h * 0.81;
    const sky = mk(w, h), c = sky.getContext('2d'); let g = c.createLinearGradient(0, 0, 0, gy); g.addColorStop(0, q.sky[0]); g.addColorStop(0.55, q.sky[1]); g.addColorStop(1, q.sky[2]); c.fillStyle = g; c.fillRect(0, 0, w, h);
    c.save(); c.translate(w * 0.5, h * 0.3); c.rotate(-0.5); g = c.createLinearGradient(0, -h * 0.13, 0, h * 0.13); g.addColorStop(0, 'rgba(190,205,255,0)'); g.addColorStop(0.5, 'rgba(190,205,255,' + (p === 2 ? 0.2 : 0.08) + ')'); g.addColorStop(1, 'rgba(190,205,255,0)'); c.fillStyle = g; c.fillRect(-w, -h * 0.13, w * 2, h * 0.26); c.restore();
    for (let i = 0; i < (p === 2 ? 260 : 150); i++) { const y = Math.pow(r(), 1.5) * gy * 0.9, s = (0.35 + r() * r() * 1.3) * u * 0.13; c.globalAlpha = (0.3 + r() * 0.7) * (1 - y / gy * 0.8); c.fillStyle = ['#fff', '#cfe0ff', '#ffe9c8'][r() * 3 | 0]; c.beginPath(); c.arc(r() * w, y, s, 0, TAU); c.fill(); } c.globalAlpha = 1;
    const sky2 = mk(w, h); { const c = sky2.getContext('2d'); let g; const mx = w * 0.8, my = h * 0.2, mr = u * 2.6; g = c.createRadialGradient(mx, my, mr * 0.8, mx, my, mr * 6); g.addColorStop(0, 'rgba(255,244,210,.42)'); g.addColorStop(0.3, 'rgba(255,240,205,.13)'); g.addColorStop(1, 'rgba(255,240,205,0)'); c.fillStyle = g; c.fillRect(0, 0, w, h);
    g = c.createRadialGradient(mx - mr * 0.3, my - mr * 0.3, mr * 0.1, mx, my, mr * 1.05); g.addColorStop(0, '#fffbe9'); g.addColorStop(0.75, '#f6e7b8'); g.addColorStop(1, '#dcc78f'); c.fillStyle = g; c.beginPath(); c.arc(mx, my, mr, 0, TAU); c.fill(); c.fillStyle = 'rgba(178,155,105,.26)'; [[-.35, -.2, .24], [.25, .3, .3], [.35, -.35, .15], [-.2, .45, .13]].forEach(a => { c.beginPath(); c.arc(mx + a[0] * mr, my + a[1] * mr, a[2] * mr, 0, TAU); c.fill(); }); }
    const tw = Math.max(w, 700) * 1.6 | 0, tile = f => { const t = mk(tw, h), d = t.getContext('2d'); f(d); return t; };
    const wrap = (d, x, ww, f) => { for (const o of [0, tw, -tw]) { if (x + o + ww < 0 || x + o - ww > tw) continue; d.save(); d.translate(x + o, gy); f(d); d.restore(); } };
    const poly = (d, a) => { d.beginPath(); a.forEach((z, i) => i ? d.lineTo(z[0] * u, -z[1] * u) : d.moveTo(z[0] * u, -z[1] * u)); d.closePath(); d.fill(); };
    const wins = (d, x, y, ww, hh, sx, sy, pr) => { for (let a = x; a < x + ww - .3; a += sx) for (let b = y; b < y + hh - .3; b += sy) if (r() < pr) { d.fillStyle = r() < .7 ? 'rgba(255,211,122,.85)' : 'rgba(255,236,190,.6)'; d.fillRect(a * u, -(b + sy * .55) * u, sx * .5 * u, sy * .5 * u); } };
    const far = tile(d => {
      const n = Math.ceil(tw / u / 13);
      if (p === 0) { d.fillStyle = '#2d6c8c'; d.fillRect(0, gy - 4.2 * u, tw, 4.2 * u); d.fillStyle = 'rgba(255,226,170,.35)'; for (let i = 0; i < 90; i++) { const y = r() * 4; d.fillRect(tw * r(), gy - y * u, (1 + r() * 3) * u * .5, .09 * u); } for (let i = 0; i < n * .5; i++) wrap(d, i * 26 * u + r() * 6 * u, 16 * u, d => { d.fillStyle = q.far2; d.beginPath(); d.moveTo(-12 * u, -4.1 * u); d.quadraticCurveTo(-5 * u, -(7 + r() * 5) * u, 0, -7 * u); d.quadraticCurveTo(6 * u, -9 * u, 13 * u, -4.1 * u); d.fill(); }); return; }
      for (let L = 0; L < 2; L++) for (let i = 0; i <= n; i++) { const hh = p === 5 ? 0 : (L ? 6 : 10) + r() * (p === 2 || p === 4 ? 2.5 : 7), x = (i * 13 + r() * 6 + L * 6) * u; wrap(d, x, 16 * u, d => {
        if (p === 5) { const ww = 3 + r() * 3.4, bh = (L ? 8 : 13) + r() * 9; const g = d.createLinearGradient(-ww / 2 * u, 0, ww / 2 * u, 0); g.addColorStop(0, L ? '#1b2d57' : '#233a6b'); g.addColorStop(1, L ? '#2d4579' : '#365189'); d.fillStyle = g; d.fillRect(-ww / 2 * u, -bh * u, ww * u, bh * u); if (r() < .5) { d.fillRect(-ww / 4 * u, -(bh + 1.6) * u, ww / 2 * u, 1.7 * u); d.fillRect(-.08 * u, -(bh + 4) * u, .16 * u, 2.6 * u); } wins(d, -ww / 2 + .4, 1, ww - .6, bh - 1.5, .9, 1.05, .42); return; }
        const s = 9 + r() * 5; d.fillStyle = L ? q.far2 : q.far;
        if (p === 2) { d.beginPath(); d.moveTo(-s * 1.4 * u, 0); d.quadraticCurveTo(-s * .3 * u, -hh * .75 * u, s * .2 * u, -hh * .8 * u); d.quadraticCurveTo(s * .6 * u, -hh * .3 * u, s * 1.4 * u, 0); d.fill(); return; }
        if (p === 4) { d.beginPath(); d.moveTo(-s * 1.4 * u, 0); d.quadraticCurveTo(0, -hh * 1.1 * u, s * 1.4 * u, 0); d.fill(); return; }
        poly(d, [[-s, 0], [-s * .4, hh * .55], [-s * .2, hh * .6], [0, hh], [s * .25, hh * .7], [s * .5, hh * .5], [s, 0]]);
        d.fillStyle = L ? 'rgba(220,232,255,.35)' : 'rgba(240,246,255,.75)'; poly(d, [[-s * .16, hh * .68], [0, hh], [s * .25, hh * .7], [s * .14, hh * .74], [s * .08, hh * .62], [0, hh * .76], [-s * .07, hh * .64]]); }); }
    });
    const mid = tile(d => {
      const n = Math.ceil(tw / u / 6.4);
      for (let i = 0; i < n; i++) wrap(d, (i * 6.4 + r() * 3) * u, 8 * u, d => {
        d.fillStyle = q.mid; const t = r();
        const spruce = (x, hh) => { d.fillStyle = p === 3 ? '#12304a' : '#1c3358'; for (let k = 0; k < 4; k++) poly(d, [[x - hh * (.3 - k * .06), hh * (.08 + k * .2)], [x, hh * (.42 + k * .195)], [x + hh * (.3 - k * .06), hh * (.08 + k * .2)]]); d.fillStyle = 'rgba(225,238,255,.5)'; for (let k = 0; k < 4; k++) poly(d, [[x, hh * (.42 + k * .195)], [x + hh * (.24 - k * .05), hh * (.14 + k * .2)], [x + hh * .06, hh * (.24 + k * .2)]]); };
        if (p === 0) { if (t < .5) { const hh = 6 + r() * 3; d.strokeStyle = q.mid; d.lineWidth = .4 * u; d.beginPath(); d.moveTo(0, 0); d.quadraticCurveTo(.4 * u, -hh * .5 * u, 1.2 * u, -hh * u); d.stroke(); for (let k = 0; k < 7; k++) { const a = -2.9 + k * .45; d.lineWidth = .32 * u; d.beginPath(); d.moveTo(1.2 * u, -hh * u); d.quadraticCurveTo((1.2 + Math.cos(a) * 1.8) * u, (-hh + Math.sin(a) * 1.8) * u, (1.2 + Math.cos(a) * 2.9) * u, (-hh + Math.sin(a) * 1.5 + 1.1) * u); d.stroke(); } } else { poly(d, [[-3, 0], [-3, 2.4], [0, 3.8], [3, 2.4], [3, 0]]); wins(d, -2, .7, 4, 1.4, 1.5, 1.4, .8); } }
        else if (p === 1) { if (t < .55) spruce(0, 5 + r() * 3); else { d.beginPath(); d.moveTo(-4 * u, -2.6 * u); d.quadraticCurveTo(-1.6 * u, -3.1 * u, -1.2 * u, -4.7 * u); d.lineTo(1.2 * u, -4.7 * u); d.quadraticCurveTo(1.6 * u, -3.1 * u, 4 * u, -2.6 * u); d.fill(); d.fillRect(-3 * u, -2.8 * u, 6 * u, 2.8 * u); wins(d, -2.4, .6, 5, 1.6, 1.2, 1.4, .6); d.fillStyle = 'rgba(232,241,255,.8)'; d.beginPath(); d.moveTo(-3.4 * u, -2.8 * u); d.quadraticCurveTo(-1.6 * u, -3.4 * u, -1.2 * u, -4.9 * u); d.lineTo(1.2 * u, -4.9 * u); d.quadraticCurveTo(1.6 * u, -3.4 * u, 3.6 * u, -2.8 * u); d.fill(); } }
        else if (p === 2) { const hh = 2.4 + r() * 2.6; d.fillRect(-2.6 * u, -hh * u, 5.2 * u, hh * u); if (t < .4) { d.beginPath(); d.arc(0, -hh * u, 1.7 * u, Math.PI, 0); d.fill(); d.fillRect(-.07 * u, -(hh + 2.5) * u, .14 * u, u); } else if (t < .62) { d.fillRect(2.6 * u, -8 * u, 1.3 * u, 8 * u); d.fillRect(2.35 * u, -8.3 * u, 1.8 * u, .5 * u); } wins(d, -2, .7, 4, hh - .8, 1.3, 1.5, .6); }
        else if (p === 3) spruce(0, 5 + r() * 6);
        else if (p === 4) { const hh = 3 + r() * 2.2; poly(d, [[-2, 0], [-2, hh], [0, hh + 3], [2, hh], [2, 0]]); if (t < .25) { d.fillStyle = '#23234a'; d.fillRect(-1.2 * u, -11 * u, 2.4 * u, 11 * u); poly(d, [[-1.5, 11], [0, 16], [1.5, 11]]); d.fillStyle = '#ffdf95'; d.beginPath(); d.arc(0, -9.6 * u, .65 * u, 0, TAU); d.fill(); } wins(d, -1.5, .6, 3.2, hh - .5, 1.1, 1.4, .55); d.fillStyle = 'rgba(232,236,255,.55)'; if (t >= .25) poly(d, [[0, hh + 3], [2.1, hh - .1], [1.6, hh], [0, hh + 2.4]]); }
        else { const hh = 4 + r() * 5; d.fillRect(-2.4 * u, -hh * u, 4.8 * u, hh * u); wins(d, -2, .8, 4.2, hh - 1, 1, 1.4, .5); d.fillStyle = 'rgba(235,241,255,.7)'; d.fillRect(-2.5 * u, -(hh + .25) * u, 5 * u, .35 * u); if (t < .35) { d.fillStyle = q.mid; d.fillRect(-.9 * u, -(hh + 2.6) * u, 1.8 * u, 1.7 * u); poly(d, [[-1.1, hh + 2.6], [0, hh + 3.5], [1.1, hh + 2.6]]); d.fillRect(-.8 * u, -(hh + 1) * u, .2 * u, u); d.fillRect(.6 * u, -(hh + 1) * u, .2 * u, u); } }
      });
      g = d.createLinearGradient(0, gy - 5 * u, 0, gy); g.addColorStop(0, 'rgba(160,185,225,0)'); g.addColorStop(1, p === 2 ? 'rgba(214,150,130,.35)' : p === 0 ? 'rgba(120,170,170,.25)' : 'rgba(190,208,240,.42)'); d.fillStyle = g; d.fillRect(0, gy - 5 * u, tw, 5 * u);
    });
    return bgs[p] = { sky, moon: sky2, far, mid, tw };
  }

  const FX = { sp: [], pops: [], rings: [], smoke: [], zoom: 1, zv: 0, arm: 0, bell: 0, blend: 1, prev: 0, cur: 0, ban: 0, fly: 0, shake: 0 };
  let G = newGame(0, 7), playing = false, demo = true, level = 0, songI = 0, stT = 0;
  const flakes = Array.from({ length: 95 }, () => ({ x: Math.random(), y: Math.random(), z: 0.35 + Math.random() * Math.random() * 1.3, p: Math.random() * TAU }));
  let S = 10, camX = 0, gyP = 0;
  const X = x => (x - camX) * S, Y = y => gyP - y * S;

  function rr(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  const lg = (c, x0, y0, x1, y1, a) => { const g = c.createLinearGradient(x0, y0, x1, y1); a.forEach((k, i) => g.addColorStop(i / (a.length - 1), k)); return g; };

  function chimney(c, h, cw) {
    const co = h.co, x = co - cw / 2, base = 3.6, brick = { 0: ['#d9d2c0', '#f4efe2'], 1: ['#6d6470', '#97909c'], 2: ['#a8784f', '#d9a877'], 3: ['#5a5560', '#87818f'], 4: ['#7e4238', '#b0665a'], 5: ['#7c3a30', '#b25c4a'] }[h.p];
    c.fillStyle = lg(c, x, 0, x + cw, 0, [brick[0], brick[1]]); c.fillRect(x, -CTOP, cw, CTOP - base);
    c.strokeStyle = 'rgba(40,20,30,.22)'; c.lineWidth = .06; c.beginPath(); for (let i = 1; i < 7; i++) { const y = -CTOP + i * .5; c.moveTo(x, y); c.lineTo(x + cw, y); for (let k = (i % 2) * .4; k < cw; k += .8) { c.moveTo(x + k, y); c.lineTo(x + k, y + .5); } } c.stroke();
    c.fillStyle = brick[1]; c.fillRect(x - .22, -CTOP, cw + .44, .42); c.fillStyle = 'rgba(0,0,0,.2)'; c.fillRect(x, -CTOP + .42, cw, .14);
    c.fillStyle = '#1a1420'; c.beginPath(); c.ellipse(co, -CTOP, cw / 2 - .05, .3, 0, 0, TAU); c.fill();
    if (PL[h.p].snow) { c.fillStyle = '#f7faff'; for (const s of [-1, 1]) { c.beginPath(); c.ellipse(co + s * (cw / 2 + .02), -CTOP - .02, .34, .24, 0, 0, TAU); c.fill(); } }
    if (h.given) { const k = .55 + .25 * Math.sin(stT * 5 + h.i); c.fillStyle = 'rgba(255,214,120,' + k + ')'; c.beginPath(); c.ellipse(co, -CTOP, cw / 2 - .15, .22, 0, 0, TAU); c.fill(); }
  }
  function windowAt(c, h, x, y, w, hh, kid) {
    const lit = h.awake, st = h.stir > 0; c.save();
    c.fillStyle = 'rgba(20,16,30,.45)'; c.fillRect(x - .14, y - .14, w + .28, hh + .28);
    c.fillStyle = lit ? lg(c, x, y, x, y + hh, ['#fff0b5', '#ffc65a']) : h.given ? lg(c, x, y, x, y + hh, ['#51406b', '#8a5b52']) : st ? '#8a7650' : lg(c, x, y, x + w, y + hh, ['#1d2a50', '#33457a']); c.fillRect(x, y, w, hh); c.beginPath(); c.rect(x, y, w, hh); c.clip();
    if (h.given && kid) { const bx = x + w / 2, by = y + hh; c.fillStyle = '#1d6b46'; for (let k = 0; k < 3; k++) { c.beginPath(); c.moveTo(bx - w * (.4 - k * .08), by - hh * (.05 + k * .24)); c.lineTo(bx, by - hh * (.45 + k * .22)); c.lineTo(bx + w * (.4 - k * .08), by - hh * (.05 + k * .24)); c.fill(); } for (let k = 0; k < 7; k++) { const a = .4 + .6 * Math.sin(stT * 4 + k * 1.9); c.globalAlpha = clamp(a, .15, 1); c.fillStyle = ['#ffdf6b', '#ff7b6b', '#8fd6ff'][k % 3]; c.beginPath(); c.arc(bx + Math.sin(k * 2.4) * w * .22, by - hh * (.12 + k * .115), .11, 0, TAU); c.fill(); } c.globalAlpha = 1; c.fillStyle = '#ffe27a'; c.beginPath(); c.arc(bx, by - hh * .92, .14, 0, TAU); c.fill(); }
    else if (kid && (lit || st)) { const bx = x + w * .5 + (lit ? Math.sin(stT * 1.6 + h.i) * w * .12 : 0), by = y + hh; c.fillStyle = '#7b4a32'; c.beginPath(); c.arc(bx, by - .62, .43, 0, TAU); c.fill(); c.fillStyle = '#c98f68'; c.beginPath(); c.arc(bx, by - .55, .36, 0, TAU); c.fill(); c.fillStyle = '#4c7bb5'; c.beginPath(); c.moveTo(bx - .44, by - .78); c.quadraticCurveTo(bx, by - 1.5, bx + .62, by - .95); c.lineTo(bx + .4, by - .74); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(bx + .62, by - .93, .12, 0, TAU); c.fill(); c.fillStyle = '#2b1a14'; if (lit) { c.beginPath(); c.arc(bx - .13, by - .55, .05, 0, TAU); c.arc(bx + .15, by - .55, .05, 0, TAU); c.fill(); } c.fillStyle = '#5a78b8'; c.fillRect(bx - .4, by - .22, .8, .3); }
    c.restore(); c.strokeStyle = h.p === 3 ? '#f4efe6' : h.p === 1 ? '#4a372f' : '#efe6d6'; c.lineWidth = .13; c.strokeRect(x, y, w, hh); c.beginPath(); c.moveTo(x + w / 2, y); c.lineTo(x + w / 2, y + hh); c.moveTo(x, y + hh * .5); c.lineTo(x + w, y + hh * .5); c.lineWidth = .07; c.stroke();
    if (PL[h.p].snow) { c.fillStyle = '#f7faff'; rr(c, x - .22, y + hh, w + .44, .2, .1); c.fill(); }
  }
  function snowRoof(c, pts, th) { c.fillStyle = lg(c, -HW, 0, HW, 0, ['#b9c8e6', '#f8fbff']); c.beginPath(); c.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]); for (let i = pts.length - 1; i > 0; i--) { const a = pts[i], b = pts[i - 1]; for (let k = 0; k < 4; k++) { const t0 = k / 4, t1 = (k + 1) / 4; c.quadraticCurveTo(lerp(a[0], b[0], (t0 + t1) / 2), lerp(a[1], b[1], (t0 + t1) / 2) + th * 1.7, lerp(a[0], b[0], t1), lerp(a[1], b[1], t1) + th * .8); } } c.closePath(); c.fill(); }
  function house(c, h) {
    const p = h.p, cw = G.L.cw; c.save(); c.translate(X(h.x), Y(0)); c.scale(S, S);
    // 月は右上：影は左へのびる
    c.fillStyle = 'rgba(18,26,64,.26)'; c.beginPath(); c.moveTo(HW - .4, .1); c.lineTo(-HW - 5.5, 1.5); c.lineTo(-HW - 3.4, 1.9); c.lineTo(HW - .4, 1.1); c.fill();
    c.fillStyle = PL[p].snow ? 'rgba(120,140,185,.38)' : 'rgba(255,236,200,.22)'; c.beginPath(); c.moveTo(-.8, .3); c.bezierCurveTo(-1.2, 2.6, -3.4, 3.4, -4.6, 7.5); c.lineTo(-1.6, 7.5); c.bezierCurveTo(-.6, 4, .9, 2.8, .8, .3); c.fill();
    { const lx = -8.6, k = p === 2 || p === 0; let g = c.createRadialGradient(lx, .9, 0, lx, .9, 5); g.addColorStop(0, 'rgba(255,208,120,.5)'); g.addColorStop(1, 'rgba(255,208,120,0)'); c.fillStyle = g; c.beginPath(); c.ellipse(lx, .9, 5, 1.6, 0, 0, TAU); c.fill(); c.strokeStyle = k ? '#4a3540' : '#27304f'; c.lineCap = 'round'; c.lineWidth = .2; c.beginPath(); c.moveTo(lx, 1); c.lineTo(lx, -3.1); c.stroke(); c.lineWidth = .34; c.beginPath(); c.moveTo(lx, 1); c.lineTo(lx, .3); c.stroke(); g = c.createRadialGradient(lx, -3.6, 0, lx, -3.6, 2.6); g.addColorStop(0, 'rgba(255,220,140,.75)'); g.addColorStop(1, 'rgba(255,210,120,0)'); c.fillStyle = g; c.fillRect(lx - 2.6, -6.2, 5.2, 5.2); c.fillStyle = '#ffe9b0'; c.beginPath(); c.moveTo(lx - .26, -3.1); c.lineTo(lx - .4, -3.9); c.lineTo(lx + .4, -3.9); c.lineTo(lx + .26, -3.1); c.fill(); c.fillStyle = k ? '#4a3540' : '#27304f'; c.beginPath(); c.moveTo(lx - .55, -3.9); c.lineTo(lx, -4.45); c.lineTo(lx + .55, -3.9); c.fill(); if (PL[p].snow) { c.fillStyle = '#f4f8ff'; c.beginPath(); c.ellipse(lx, -4.25, .45, .2, 0, Math.PI, 0); c.fill(); } }
    if (h.awake) { const g = c.createRadialGradient(0, 1, 0, 0, 1, 6); g.addColorStop(0, 'rgba(255,205,100,.38)'); g.addColorStop(1, 'rgba(255,205,100,0)'); c.fillStyle = g; c.fillRect(-6, -4, 12, 7); }
    const wall = { 0: ['#a9b8b5', '#f0f1e4'], 1: ['#a59c98', '#e9e0d2'], 2: ['#a3714e', '#dfae7c'], 3: ['#741f25', '#b53a37'], 4: ['#b3a184', '#efe2c4'], 5: ['#6e2f2a', '#a84f3f'] }[p], vr = { 0: [0, ['#b98f80', '#f3cdb4'], ['#8fa6b4', '#d3e6ee']], 3: [0, ['#8a6224', '#d8a247'], ['#25466b', '#4a7cab']], 4: [0, ['#a98276', '#ecc6b4'], ['#8f9c8a', '#d6dfc6']], 5: [0, ['#5c4a44', '#94796c'], ['#7d5a34', '#c0925a']] }[p]; if (vr && vr[h.i % 3]) wall.splice(0, 2, ...vr[h.i % 3]);
    if (p === 1 || p === 3 || p === 4 || p === 5 || p === 0) chimney(c, h, cw);
    c.fillStyle = lg(c, -3.7, 0, 3.7, 0, wall); c.fillRect(-3.7, -(FLAT[p] || EAVE + .3), 7.4, (FLAT[p] || EAVE + .3) + .35);
    if (p === 3) { c.strokeStyle = 'rgba(30,5,10,.32)'; c.lineWidth = .07; c.beginPath(); for (let y = -4; y < .3; y += .5) { c.moveTo(-3.7, y); c.lineTo(3.7, y); } c.stroke(); c.fillStyle = '#f3efe6'; c.fillRect(-3.7, -4.2, .28, 4.5); c.fillRect(3.42, -4.2, .28, 4.5); }
    if (p === 5) { c.strokeStyle = 'rgba(255,220,200,.16)'; c.lineWidth = .05; c.beginPath(); for (let y = -4, i = 0; y < .3; y += .36, i++) { c.moveTo(-3.7, y); c.lineTo(3.7, y); for (let x = -3.7 + (i % 2) * .45; x < 3.7; x += .9) { c.moveTo(x, y); c.lineTo(x, y + .36); } } c.stroke(); }
    const gable = () => { c.beginPath(); c.moveTo(-3.7, -EAVE - .1); c.lineTo(0, -PEAK); c.lineTo(3.7, -EAVE - .1); c.closePath(); c.fill(); };
    c.fillStyle = lg(c, -3.7, 0, 3.7, 0, wall);
    if (p === 4) { gable(); c.strokeStyle = '#5a3a2b'; c.lineWidth = .2; c.beginPath(); [[-3.6, 0, -3.6, -4], [3.6, 0, 3.6, -4], [-3.7, -2.1, 3.7, -2.1], [-3.7, -4, 3.7, -4], [-1.1, 0, -1.1, -4], [1.1, 0, 1.1, -4], [-3.6, -2.1, -2.4, -4], [3.6, -2.1, 2.4, -4], [0, -4, 0, -6]].forEach(l => { c.moveTo(l[0], l[1]); c.lineTo(l[2], l[3]); }); c.stroke(); }
    if (p === 3 || p === 0) gable();
    const R = [[-HW, -EAVE], [0, -PEAK], [HW, -EAVE]];
    if (p === 2) {   // 平らな屋根
      chimney(c, h, cw); c.fillStyle = lg(c, -3.9, 0, 3.9, 0, ['#8a5d40', '#ecc08d']); c.fillRect(-4, -4.75, 8, .5); for (let i = -4; i < 4; i += 1.6) c.fillRect(i, -5.1, .8, .4); c.fillStyle = 'rgba(70,35,30,.25)'; c.fillRect(-3.7, -4.25, 7.4, .3);
      c.fillStyle = '#3d2430'; c.beginPath(); c.moveTo(-.75, .3); c.lineTo(-.75, -1.6); c.quadraticCurveTo(-.7, -2.5, 0, -2.9); c.quadraticCurveTo(.7, -2.5, .75, -1.6); c.lineTo(.75, .3); c.fill(); c.fillStyle = 'rgba(255,190,90,.9)'; c.beginPath(); c.arc(-1.25, -2.4, .18, 0, TAU); c.arc(1.25, -2.4, .18, 0, TAU); c.fill();
    } else if (p === 1) {   // かわら屋根（そりのある のき）
      c.fillStyle = lg(c, -HW, 0, HW, 0, ['#2a3350', '#4b5a80']); c.beginPath(); c.moveTo(-HW - .3, -EAVE + .15); c.quadraticCurveTo(-1.8, -EAVE - .6, -1.1, -PEAK); c.lineTo(1.1, -PEAK); c.quadraticCurveTo(1.8, -EAVE - .6, HW + .3, -EAVE + .15); c.lineTo(HW + .1, -EAVE + .45); c.lineTo(-HW - .1, -EAVE + .45); c.fill();
      c.fillStyle = lg(c, -HW, 0, HW, 0, ['#b9c8e6', '#f8fbff']); c.beginPath(); c.moveTo(-HW - .1, -EAVE - .05); c.quadraticCurveTo(-2, -EAVE - .8, -1.2, -PEAK - .3); c.quadraticCurveTo(0, -PEAK - .5, 1.2, -PEAK - .3); c.quadraticCurveTo(2, -EAVE - .8, HW + .1, -EAVE - .05); for (let i = 0; i < 6; i++) { const x = HW - i * 1.4; c.quadraticCurveTo(x - .7, -EAVE + (i % 2 ? .1 : -.05), x - 1.4, -EAVE - .28); } c.fill();
      c.fillStyle = '#4a372f'; c.fillRect(-3.7, -.25, 7.4, .25); c.fillStyle = '#f3e6c9'; c.fillRect(-.9, -2.4, 1.8, 2.4); c.strokeStyle = '#6a4c3c'; c.lineWidth = .09; c.strokeRect(-.9, -2.4, 1.8, 2.4); c.beginPath(); for (let i = 1; i < 4; i++) { c.moveTo(-.9 + i * .45, -2.4); c.lineTo(-.9 + i * .45, 0); } for (let i = 1; i < 4; i++) { c.moveTo(-.9, -i * .6); c.lineTo(.9, -i * .6); } c.stroke();
    } else {
      const col = { 0: ['#1f6d70', '#4fb3a8'], 3: ['#3a2a35', '#5d4854'], 4: ['#5b3550', '#8d5a72'], 5: ['#2f3650', '#525c80'] }[p];
      c.strokeStyle = lg(c, -HW, 0, HW, 0, col); c.lineWidth = .5; c.lineJoin = 'round'; if (p === 5) { c.fillStyle = lg(c, -HW, 0, HW, 0, col); c.beginPath(); c.moveTo(-HW, -EAVE); c.lineTo(0, -PEAK); c.lineTo(HW, -EAVE); c.closePath(); c.fill(); }
      c.beginPath(); c.moveTo(-HW, -EAVE + .1); c.lineTo(0, -PEAK + .15); c.lineTo(HW, -EAVE + .1); c.stroke(); if (PL[p].snow) snowRoof(c, [[-HW - .15, -EAVE - .05], [0, -PEAK - .25], [HW + .15, -EAVE - .05]], .34);
      c.fillStyle = { 0: '#e0785a', 3: '#3b5b4a', 4: '#6b3f2e', 5: '#1f4d3c' }[p]; rr(c, -.75, -2.35, 1.5, 2.6, p === 4 ? .7 : .1); c.fill(); c.fillStyle = '#ffd977'; c.beginPath(); c.arc(.45, -1.05, .1, 0, TAU); c.fill();
      c.strokeStyle = '#3f9b5a'; c.lineWidth = .17; c.beginPath(); c.arc(0, -1.75, .34, 0, TAU); c.stroke(); c.fillStyle = '#e24a42'; c.beginPath(); c.arc(0, -1.42, .12, 0, TAU); c.fill();
      if (p === 0) { c.fillStyle = '#e8efe9'; c.fillRect(-3.9, -.1, 7.8, .3); }
    }
    windowAt(c, h, -3.05, -3.05, 1.7, 1.75, false); windowAt(c, h, 1.35, -3.05, 1.7, 1.75, true);
    // いえの前の木
    if (p !== 2) { const tx = h.tree === 0 ? -5.6 : 5.7, hh = 3.4; c.fillStyle = '#4a3227'; c.fillRect(tx - .18, -.6, .36, .8); for (let k = 0; k < 3; k++) { c.fillStyle = lg(c, tx - 1.4, 0, tx + 1.4, 0, ['#123f38', '#2c7a57']); c.beginPath(); c.moveTo(tx - 1.4 + k * .3, -.5 - k * .95); c.quadraticCurveTo(tx, -.2 - k * .95, tx + 1.4 - k * .3, -.5 - k * .95); c.lineTo(tx, -2.1 - k * .75); c.fill(); if (PL[p].snow) { c.fillStyle = 'rgba(244,249,255,.9)'; c.beginPath(); c.moveTo(tx, -2.15 - k * .75); c.lineTo(tx + .75 - k * .1, -1.25 - k * .85); c.quadraticCurveTo(tx + .3, -1.35 - k * .85, tx + .05, -1.15 - k * .85); c.quadraticCurveTo(tx - .2, -1.5 - k * .8, tx - .4, -1.45 - k * .85); c.fill(); } } if (h.tree) { for (let k = 0; k < 6; k++) { c.globalAlpha = .45 + .55 * Math.sin(stT * 3 + k * 2.2 + h.i); if (c.globalAlpha < .2) c.globalAlpha = .2; c.fillStyle = ['#ffd95e', '#ff6f61', '#7fd0ff'][k % 3]; c.beginPath(); c.arc(tx + Math.sin(k * 2.6) * (1 - k * .13), -.8 - k * .48, .14, 0, TAU); c.fill(); } c.globalAlpha = 1; } }
    else { c.fillStyle = '#2f4a3a'; c.strokeStyle = '#3f6048'; c.lineCap = 'round'; c.lineWidth = .55; c.beginPath(); c.moveTo(5.6, .2); c.lineTo(5.6, -3); c.moveTo(5.6, -1.2); c.quadraticCurveTo(6.6, -1.2, 6.6, -2.2); c.moveTo(5.6, -.9); c.quadraticCurveTo(4.7, -.9, 4.7, -1.7); c.stroke(); }
    if (PL[p].snow) { c.fillStyle = lg(c, -4.5, 0, 4.5, 0, ['#b7c6e4', '#eef4fd']); c.beginPath(); c.moveTo(-4.6, .4); c.quadraticCurveTo(-3.6, -.45, -2.6, -.1); c.quadraticCurveTo(-1.8, .2, -1, .35); c.lineTo(1, .35); c.quadraticCurveTo(2, -.35, 3.2, -.2); c.quadraticCurveTo(4.2, -.3, 4.8, .4); c.fill(); }
    // すやすや
    if (!h.awake && !h.given && h.stir <= 0) { c.fillStyle = 'rgba(255,255,255,.9)'; c.font = '800 1px sans-serif'; for (let k = 0; k < 2; k++) { const t = (stT * .35 + k * .5 + h.i * .3) % 1; c.globalAlpha = Math.sin(t * Math.PI) * .85; c.save(); c.translate(3.3 + t * 1.6, -3.4 - t * 2); c.scale(.65 + t * .5, .65 + t * .5); c.fillText('z', 0, 0); c.restore(); } c.globalAlpha = 1; }
    c.restore();
  }
  const GC = [['#c9302c', '#ffd977'], ['#1f7a4d', '#fff1c9'], ['#2b62a8', '#ffffff'], ['#e2a12b', '#b3261e']];
  function giftBox(c, s, k, rot, sq) { c.save(); c.rotate(rot); c.scale(1 / (sq || 1), sq || 1); const a = GC[k]; c.fillStyle = lg(c, -s, 0, s, 0, [a[0], a[0], '#fff8']); c.fillStyle = a[0]; rr(c, -s, -s, 2 * s, 2 * s, s * .16); c.fill(); c.fillStyle = 'rgba(0,0,0,.18)'; c.fillRect(-s, -s, s * .5, 2 * s); c.fillStyle = 'rgba(255,255,255,.2)'; c.fillRect(s * .55, -s, s * .45, 2 * s); c.fillStyle = a[1]; c.fillRect(-s * .22, -s, s * .44, 2 * s); c.fillRect(-s, -s * .22, 2 * s, s * .44); c.beginPath(); c.ellipse(-s * .42, -s * 1.22, s * .42, s * .24, .5, 0, TAU); c.ellipse(s * .42, -s * 1.22, s * .42, s * .24, -.5, 0, TAU); c.fill(); c.restore(); }

  function deer(c, x, y, ph, dark) {   // 横向き（右向き）・はやあしの4本足
    c.save(); c.translate(x, y); const b = Math.sin(ph * 2) * .07; c.translate(0, b); c.rotate(Math.sin(ph) * .035 - .03);
    const col = dark ? ['#4a3630', '#6d4f42'] : ['#6b4a38', '#b07f59'], legC = dark ? '#3c2b28' : '#5c3f33';
    const leg = (lx, a, back) => { const t = Math.sin(a), u2 = Math.max(0, Math.cos(a)); c.strokeStyle = legC; c.lineCap = 'round'; c.lineWidth = .2; const kx = lx + t * .42, ky = .75 - u2 * .12, fx = kx + (back ? -.12 : .02) + t * .4 - u2 * .28, fy = ky + .62 - u2 * .22; c.beginPath(); c.moveTo(lx, .15); c.lineTo(kx, ky); c.stroke(); c.lineWidth = .13; c.beginPath(); c.moveTo(kx, ky); c.lineTo(fx, fy); c.stroke(); c.fillStyle = '#211820'; c.beginPath(); c.ellipse(fx + .03, fy + .05, .11, .08, 0, 0, TAU); c.fill(); };
    leg(-.72, ph + 2.7, 1); leg(.68, ph + .5, 0);
    c.fillStyle = lg(c, -.9, .3, .9, -.6, col); c.beginPath(); c.moveTo(-1.12, -.18); c.bezierCurveTo(-1.1, -.62, -.35, -.5, .2, -.55); c.bezierCurveTo(.62, -.62, .78, -1, 1.02, -1.42); c.lineTo(1.4, -1.2); c.bezierCurveTo(1.3, -.75, 1.2, -.2, .92, .14); c.bezierCurveTo(.4, .42, -.4, .22, -.8, .3); c.bezierCurveTo(-1.1, .3, -1.16, .05, -1.12, -.18); c.fill();
    c.fillStyle = dark ? '#8b7a72' : '#efe2cf'; c.beginPath(); c.moveTo(1.08, -.95); c.quadraticCurveTo(1.36, -.6, 1.02, -.02); c.quadraticCurveTo(.86, -.4, 1.08, -.95); c.fill(); c.beginPath(); c.ellipse(-1.14, -.28, .16, .1, -.7, 0, TAU); c.fill();
    leg(-.66, ph + 3.4, 1); leg(.76, ph - .2, 0);
    c.fillStyle = lg(c, 1, -1.7, 1.9, -1, col); c.beginPath(); c.moveTo(.98, -1.5); c.quadraticCurveTo(1.2, -1.82, 1.52, -1.6); c.quadraticCurveTo(1.98, -1.42, 2.02, -1.22); c.quadraticCurveTo(1.95, -1.04, 1.62, -1.1); c.quadraticCurveTo(1.22, -1.06, 1.02, -1.2); c.fill(); c.fillStyle = '#2a1a18'; c.beginPath(); c.arc(1.97, -1.27, .085, 0, TAU); c.fill(); c.beginPath(); c.arc(1.46, -1.44, .055, 0, TAU); c.fill();
    c.fillStyle = legC; c.beginPath(); c.ellipse(1.02, -1.62, .22, .09, .5 + Math.sin(ph * 2) * .12, 0, TAU); c.fill();
    c.strokeStyle = dark ? '#8d765f' : '#dcc39a'; c.lineWidth = .09; c.beginPath(); c.moveTo(1.18, -1.68); c.quadraticCurveTo(.72, -2.05, .98, -2.62); c.moveTo(.9, -2.1); c.lineTo(.56, -2.4); c.moveTo(.88, -2.3); c.lineTo(1.2, -2.6); c.moveTo(1.28, -1.7); c.quadraticCurveTo(1.22, -2.15, 1.56, -2.55); c.moveTo(1.3, -2.05); c.lineTo(1.62, -2.16); c.stroke();
    c.strokeStyle = dark ? '#8a2420' : '#d23a31'; c.lineWidth = .15; c.beginPath(); c.moveTo(.78, -.82); c.quadraticCurveTo(1.1, -.6, 1.28, -.72); c.moveTo(-.15, -.5); c.lineTo(-.1, .28); c.stroke(); c.fillStyle = '#ffd55c'; c.beginPath(); c.arc(1.08, -.6 + Math.sin(ph * 4) * .03, .12, 0, TAU); c.fill(); c.restore();
  }
  function sled(c, sc, tilt, ph) {   // そりの中心が原点
    c.save(); c.scale(sc, sc); c.rotate(tilt);
    c.strokeStyle = 'rgba(255,220,140,.85)'; c.lineWidth = .05; c.beginPath(); c.moveTo(1.6, -.75); c.quadraticCurveTo(3, -.2, 4.6, -.28); c.lineTo(7.6, -.3); c.stroke();
    deer(c, 4.5, -.12, ph + 1.1, true); deer(c, 7.1, -.16, ph + 2.5, true); deer(c, 4.15, .1, ph, false); deer(c, 6.75, .06, ph + 1.5, false);
    c.strokeStyle = 'rgba(200,60,50,.95)'; c.lineWidth = .07; c.beginPath(); c.moveTo(1.55, -.35); c.quadraticCurveTo(2.6, .05, 4, -.25); c.lineTo(6.6, -.28); c.stroke();
    // ふくろ
    const sw = Math.sin(ph) * .04; c.fillStyle = lg(c, -2.3, 0, -.3, -1.6, ['#6b4a2f', '#c89a62']); c.beginPath(); c.moveTo(-1.95, -.3); c.bezierCurveTo(-2.6, -1.2 + sw, -2, -2 + sw, -1.35, -2.05 + sw); c.bezierCurveTo(-.5, -2.05 + sw, -.1, -1.3, -.35, -.3); c.fill();
    c.save(); c.translate(-1.55, -2.05 + sw); giftBox(c, .3, 1, -.3); c.translate(.6, .02); giftBox(c, .26, 2, .3); c.restore(); c.fillStyle = '#a67c4b'; c.beginPath(); c.ellipse(-1.28, -1.86 + sw, .78, .2, .03, 0, TAU); c.fill(); c.fillStyle = 'rgba(70,40,20,.25)'; c.beginPath(); c.moveTo(-1.95, -.4); c.quadraticCurveTo(-2.3, -1.1, -1.8, -1.7); c.quadraticCurveTo(-1.85, -.9, -1.5, -.4); c.fill();
    // サンタ
    c.save(); c.translate(.55, -.62 + Math.sin(ph * 2) * .03);
    const arm = FX.arm; c.fillStyle = lg(c, -.6, 0, .6, 0, ['#8e1c1c', '#dd3c34']); c.beginPath(); c.moveTo(-.62, .35); c.bezierCurveTo(-.78, -.5, -.45, -1.08, 0, -1.1); c.bezierCurveTo(.5, -1.08, .72, -.4, .66, .35); c.fill(); c.fillStyle = '#f7f3ee'; c.fillRect(.12, -.6, .16, .95); c.fillStyle = '#2b1f22'; c.fillRect(-.68, -.12, 1.36, .17); c.fillStyle = '#ffd55c'; c.fillRect(.08, -.15, .24, .23);
    c.fillStyle = '#f0b996'; c.beginPath(); c.arc(.12, -1.36, .4, 0, TAU); c.fill(); c.fillStyle = '#e88f78'; c.beginPath(); c.arc(.5, -1.32, .1, 0, TAU); c.arc(.28, -1.27, .08, 0, TAU); c.fill(); c.fillStyle = '#2a1a18'; c.beginPath(); c.arc(.32, -1.47, .045, 0, TAU); c.fill();
    c.fillStyle = lg(c, -.3, 0, .6, 0, ['#cfd5e4', '#fff']); c.beginPath(); c.moveTo(-.22, -1.42); c.bezierCurveTo(-.34, -.95, -.05, -.62, .22, -.62); c.bezierCurveTo(.56, -.66, .66, -.98, .5, -1.2); c.quadraticCurveTo(.3, -1.1, .22, -1.24); c.quadraticCurveTo(0, -1.2, -.02, -1.44); c.fill();
    const fl = Math.sin(ph * 2.4) * .1; c.fillStyle = lg(c, -.7, 0, .5, 0, ['#8e1c1c', '#e2453b']); c.beginPath(); c.moveTo(-.3, -1.56); c.quadraticCurveTo(-.1, -2.2, -.55, -2.12 + fl); c.quadraticCurveTo(-.9, -2.05 + fl, -1.08, -1.72 + fl * 1.6); c.quadraticCurveTo(-.7, -2.3, .02, -2.1); c.quadraticCurveTo(.42, -1.98, .5, -1.62); c.fill(); c.fillStyle = '#fbf8f3'; c.beginPath(); c.arc(-1.08, -1.66 + fl * 1.6, .16, 0, TAU); c.fill(); c.save(); c.translate(.1, -1.62); c.rotate(-.06); rr(c, -.48, -.13, .98, .26, .13); c.fill(); c.restore();
    c.strokeStyle = '#b52a26'; c.lineCap = 'round'; c.lineWidth = .34; c.beginPath(); c.moveTo(.25, -.75); c.lineTo(.85, -.4); c.stroke(); c.fillStyle = '#fff'; c.beginPath(); c.arc(.88, -.38, .16, 0, TAU); c.fill(); c.fillStyle = '#245b3d'; c.beginPath(); c.arc(1.02, -.33, .16, 0, TAU); c.fill();
    c.strokeStyle = '#d5372f'; const ax = -.3 - .7 * Math.cos(arm * 2.4 - .5), ay = -.72 + .75 * Math.sin(arm * 2.4 - .5) ; c.beginPath(); c.moveTo(-.25, -.75); c.lineTo(ax, ay); c.stroke(); c.fillStyle = '#fff'; c.beginPath(); c.arc(ax, ay, .17, 0, TAU); c.fill(); c.fillStyle = '#245b3d'; c.beginPath(); c.arc(ax - .1, ay + .04, .16, 0, TAU); c.fill(); c.restore();
    // そり本体（木と赤いぬり・金のふち）
    c.fillStyle = lg(c, -2, .4, 2, -.7, ['#6e1216', '#b32224', '#e0483c']); c.beginPath(); c.moveTo(-2.35, -1.05); c.bezierCurveTo(-2.2, -.3, -2.1, .36, -1.4, .42); c.lineTo(1.1, .42); c.bezierCurveTo(1.7, .4, 1.95, -.1, 1.75, -.72); c.bezierCurveTo(1.7, -1.05, 2.15, -1.2, 2.2, -.88); c.bezierCurveTo(2.5, -1.4, 1.5, -1.6, 1.38, -.86); c.bezierCurveTo(1.3, -.42, .9, -.32, .3, -.34); c.bezierCurveTo(-.7, -.36, -1.6, -.4, -2.05, -1.12); c.closePath(); c.fill();
    c.strokeStyle = '#ffd36b'; c.lineWidth = .09; c.beginPath(); c.moveTo(-2.3, -1.08); c.bezierCurveTo(-1.8, -.4, -.8, -.33, .3, -.33); c.bezierCurveTo(.95, -.32, 1.3, -.45, 1.38, -.9); c.stroke(); c.lineWidth = .06; c.beginPath(); c.moveTo(-1.6, .1); c.quadraticCurveTo(-.9, -.25, -.3, .08); c.quadraticCurveTo(.3, .35, .9, .02); c.stroke(); c.fillStyle = '#ffe08a'; c.beginPath(); c.arc(-.3, .06, .09, 0, TAU); c.arc(-1.62, .1, .08, 0, TAU); c.arc(.95, 0, .08, 0, TAU); c.fill();
    c.strokeStyle = '#d9a441'; c.lineWidth = .13; c.beginPath(); c.moveTo(-2.3, .92); c.lineTo(1.5, .92); c.bezierCurveTo(2.4, .9, 2.55, .2, 2.05, .12); c.stroke(); c.lineWidth = .1; c.beginPath(); for (const a of [-1.4, -.1, 1]) { c.moveTo(a, .4); c.lineTo(a - .12, .92); } c.stroke();
    c.restore();
  }
  function aurora(c, a) {
    c.save(); c.globalCompositeOperation = 'lighter'; const n = W < 520 ? 64 : 110;
    for (let L = 0; L < 3; L++) { for (let i = 0; i < n; i++) { const u = i / n, x0 = Math.round(u * W), w = Math.round((i + 1) / n * W) - x0, y = Hh * (.18 + L * .07) + Math.sin(u * 5 + stT * .32 + L * 2) * Hh * .055 + Math.sin(u * 11 - stT * .5 + L) * Hh * .02, k = (.35 + .65 * Math.pow(Math.sin(u * 9 + stT * .45 + L * 1.7) * .5 + .5, 1.4)) * a * (.34 - L * .07), hh = Hh * (.26 + .07 * Math.sin(u * 7 + stT * .8)); const g = c.createLinearGradient(0, y - hh, 0, y); g.addColorStop(0, 'rgba(120,70,210,0)'); g.addColorStop(.45, 'rgba(70,150,190,' + k * .55 + ')'); g.addColorStop(.88, 'rgba(90,255,170,' + k + ')'); g.addColorStop(1, 'rgba(120,255,190,0)'); c.fillStyle = g; c.fillRect(x0, y - hh, w, hh); } }
    c.restore();
  }
  function bgDraw(c, p, al) {
    const b = buildBg(p); c.globalAlpha = al; c.drawImage(b.sky, 0, 0, W, Hh); if (p === 3) { c.globalAlpha = 1; aurora(c, al); c.globalAlpha = al; } c.drawImage(b.moon, 0, 0, W, Hh);
    for (const [im, k] of [[b.far, .06], [b.mid, .28]]) { const tw = b.tw / DPR; let x = -((camX * S * k) % tw); if (x > 0) x -= tw; for (; x < W; x += tw) c.drawImage(im, x, 0, tw, Hh); }
    const q = PL[p]; c.fillStyle = lg(c, 0, gyP - 6, 0, Hh, q.g); c.beginPath(); c.moveTo(0, Hh); for (let i = 0; i <= 24; i++) { const x = i / 24 * W; c.lineTo(x, gyP - 1 - (Math.sin((x + camX * S) * .012) + 1) * S * .22); } c.lineTo(W, Hh); c.fill(); c.globalAlpha = 1;
  }
  function fore(c, p, al) {   // いちばん手前の暗い雪のかげ・草
    c.globalAlpha = al; const q = PL[p]; c.fillStyle = q.snow ? '#7f95c0' : p === 0 ? '#24433a' : '#5d4348'; c.beginPath(); c.moveTo(0, Hh); for (let i = 0; i <= 30; i++) { const x = i / 30 * W, k = x + camX * S * 1.5; c.lineTo(x, Hh - S * (.9 + Math.sin(k * .013) * .5 + Math.sin(k * .031) * .25)); } c.lineTo(W, Hh); c.fill();
    const st = 9 * S; let x0 = -((camX * S * 1.5) % st); for (let x = x0 - st, i = Math.floor(camX * S * 1.5 / st) - 1; x < W + st; x += st, i++) { const r = Math.abs(Math.sin(i * 12.9)); if (r < .45) continue; c.save(); c.translate(x + r * 20, Hh); c.scale(S, S); if (q.snow) { c.strokeStyle = '#33406b'; c.lineWidth = .28; c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -2.1); c.moveTo(2.6, 0); c.lineTo(2.6, -2); c.moveTo(-.8, -1.35); c.lineTo(3.4, -1.3); c.stroke(); c.fillStyle = '#c3d0ea'; c.beginPath(); c.ellipse(0, -2.15, .36, .2, 0, 0, TAU); c.ellipse(2.6, -2.05, .36, .2, 0, 0, TAU); c.fill(); } else { c.strokeStyle = p === 0 ? '#1b352e' : '#4a343d'; c.lineWidth = .16; c.beginPath(); for (let k = -3; k <= 3; k++) { c.moveTo(k * .12, 0); c.quadraticCurveTo(k * .2, -1.2, k * .6, -1.9 + Math.abs(k) * .25); } c.stroke(); } c.restore(); } c.globalAlpha = 1;
  }
  function txt(c, s, x, y, fs, col, al) { c.font = '800 ' + fs + 'px "Hiragino Kaku Gothic ProN","Yu Gothic",Meiryo,sans-serif'; c.textAlign = al || 'center'; c.lineJoin = 'round'; c.strokeStyle = 'rgba(12,20,48,.85)'; c.lineWidth = fs * .26; c.strokeText(s, x, y); c.fillStyle = col; c.fillText(s, x, y); }
  const sledSc = () => 1.62;
  function drawGame() {
    if (!W) return; const c = cx; c.setTransform(DPR, 0, 0, DPR, 0, 0);
    S = Hh / 42; gyP = Hh * .81; camX = G.x - W * (W < 520 ? .2 : .24) / S;
    if (FX.blend < 1) { bgDraw(c, FX.prev, 1); bgDraw(c, FX.cur, FX.blend); } else bgDraw(c, FX.cur, 1);
    c.save(); if (FX.zoom !== 1) { const zx = X(G.x + 14), zy = Y(8); c.translate(zx, zy); c.scale(FX.zoom, FX.zoom); c.translate(-zx, -zy); }
    for (const h of G.houses) { const x = X(h.x); if (x < -14 * S || x > W + 14 * S) continue; house(c, h); }
    // 煙・きらきら
    for (const s of FX.sp) { const k = 1 - s.t / s.l; c.globalAlpha = k; c.fillStyle = s.c; const z = s.s * S * (s.g ? 1 : k); if (s.star) { c.beginPath(); const X0 = X(s.x), Y0 = Y(s.y); c.moveTo(X0, Y0 - z * 2); c.quadraticCurveTo(X0, Y0, X0 + z * 2, Y0); c.quadraticCurveTo(X0, Y0, X0, Y0 + z * 2); c.quadraticCurveTo(X0, Y0, X0 - z * 2, Y0); c.quadraticCurveTo(X0, Y0, X0, Y0 - z * 2); c.fill(); } else { c.beginPath(); c.arc(X(s.x), Y(s.y), z, 0, TAU); c.fill(); } } c.globalAlpha = 1;
    for (const r of FX.rings) { const k = r.t / .7; c.globalAlpha = 1 - k; c.strokeStyle = r.c; c.lineWidth = S * .3 * (1 - k); c.beginPath(); c.ellipse(X(r.x), Y(r.y), S * (1.2 + k * 4), S * (.5 + k * 1.8), 0, 0, TAU); c.stroke(); } c.globalAlpha = 1;
    // めやすの線
    const guide = playing && !G.over && (G.lv === 0 || (G.lv === 1 && G.place === 0));
    if (guide) { const T = fallT(G.y - .6 - CTOP), tx = G.x + G.v * T; let on = null; for (const h of G.houses) if (!h.given && !h.awake && Math.abs(h.x + h.co - tx) < G.L.cw / 2) on = h; c.fillStyle = on ? '#ffe26b' : 'rgba(255,255,255,.75)'; for (let i = 1; i < 13; i++) { const t = T * i / 13; c.beginPath(); c.arc(X(G.x + G.v * t), Y(G.y - .6 - .5 * SRC.G * t * t), S * .19 + (on ? S * .06 : 0), 0, TAU); c.fill(); } c.strokeStyle = on ? '#ffe26b' : 'rgba(255,255,255,.9)'; c.lineWidth = on ? 4 : 2; c.beginPath(); c.ellipse(X(tx), Y(CTOP), S * 1.1, S * .42, 0, 0, TAU); c.stroke(); if (on) { const ax = X(on.x + on.co), ay = Y(CTOP + 2.2 + Math.sin(stT * 12) * .3); txt(c, 'いま！', ax, ay, 17, '#ffe26b'); } }
    // プレゼント
    for (const q of G.gifts) { let al = 1, sq = 1; if (q.st) { al = clamp(2.2 - q.t, 0, 1); sq = q.st === 2 ? 1 - .35 * Math.exp(-q.t * 9) * Math.cos(q.t * 22) : 1; } c.globalAlpha = al; if (!q.st) { c.fillStyle = 'rgba(15,20,50,.25)'; c.beginPath(); c.ellipse(X(q.x), Y(0) + S * .4, S * (.5 + .5 * (1 - q.y / 24)), S * .25, 0, 0, TAU); c.fill(); } c.save(); c.translate(X(q.x), Y(q.y)); giftBox(c, S * .72, q.c, q.rot, sq); c.restore(); c.globalAlpha = 1; }
    // そり
    const f = FX.fly, sx = X(G.x) + f * W * .52, sy = Y(G.y) - f * f * Hh * .42 + (f ? 0 : Math.sin(stT * 2.1) * S * .28), sc = sledSc() * S * (1 - f * .72), ph = stT * (2.2 + G.v * .55);
    const g0 = c.createRadialGradient(sx + 3 * sc, sy, 0, sx + 3 * sc, sy, 8 * sc); g0.addColorStop(0, 'rgba(255,226,150,.16)'); g0.addColorStop(1, 'rgba(255,226,150,0)'); c.fillStyle = g0; c.fillRect(sx - 6 * sc, sy - 8 * sc, 18 * sc, 16 * sc);
    c.save(); c.translate(sx, sy); sled(c, sc, Math.sin(stT * 1.7) * .025 - f * .35, ph); c.restore();
    c.restore();
    // 雪
    const am = lerp(PL[FX.prev].snow, PL[FX.cur].snow, FX.blend); if (am > .05) { c.fillStyle = '#fff'; const n = Math.min(95, 62 * am) * (RM ? .4 : 1) | 0; for (let i = 0; i < n; i++) { const q = flakes[i]; c.globalAlpha = clamp(q.z * .75, .25, .95); c.beginPath(); c.arc(q.x * W, q.y * Hh, q.z * S * .17 + .4, 0, TAU); c.fill(); } c.globalAlpha = 1; }
    if (FX.blend < 1) fore(c, FX.prev, 1 - FX.blend); fore(c, FX.cur, FX.blend);
    for (const p of FX.pops) { const k = p.t / p.l, e = k < .14 ? .5 + k / .14 * .65 : 1.15 - .15 * Math.min(1, (k - .14) / .1); c.globalAlpha = clamp((1 - k) * 3, 0, 1); const fs = p.fs * e, hw = p.s.length * fs * .52; txt(c, p.s, clamp(X(p.x), hw + 6, W - hw - 6), clamp(Y(p.y) - k * 26, 74, Hh - 30), fs, p.c); } c.globalAlpha = 1;
    if (FX.ban > 0 && !demo) { const k = FX.ban, a = clamp(Math.min(k, 2.6 - k) * 3, 0, 1), q = PL[FX.cur]; c.globalAlpha = a; txt(c, q.n, W / 2, Hh * .895, Math.min(24, W * .058), '#fff'); txt(c, q.s, W / 2, Hh * .895 + 24, Math.min(15, W * .039), '#ffe5a0'); c.globalAlpha = 1; }
  }
  const pop = (s, x, y, c, fs, l) => FX.pops.push({ s, x, y, c, fs: fs || 19, t: 0, l: l || 1.3 });
  const spark = (x, y, n, cs, sp, star, g) => { for (let i = 0; i < n; i++) { const a = Math.random() * TAU, v = sp * (.3 + Math.random()); FX.sp.push({ x, y, vx: Math.cos(a) * v * .7, vy: Math.sin(a) * v + sp * .5, t: 0, l: .6 + Math.random() * .8, s: .12 + Math.random() * .2, c: cs[i % cs.length], star, g }); } };
  function events() {
    for (const e of G.ev) {
      const live = playing;
      if (e.k === 'drop') { FX.arm = 1; if (live) { noise(.16, 900, .12); tone(620, 0, .12, .05); } }
      else if (e.k === 'in') { const x = e.h.x + e.h.co; spark(x, CTOP + .3, e.pf ? 26 : 14, ['#ffe27a', '#fff6cf', '#ffb84d', '#9fe8c0'], e.pf ? 8 : 5.5, true); FX.rings.push({ x, y: CTOP, t: 0, c: e.pf ? '#ffe27a' : '#fff' }); if (e.pf && !RM) FX.zv = .9; pop(e.pf ? 'ぴったり！' : 'とどいた！', x, CTOP + 3.4, e.pf ? '#ffe27a' : '#ffffff', e.pf ? 25 : 20); if (live) { const n = G.n === 24 ? 5 : 2; playPart(songI, n, .24); songI += n; if (navigator.vibrate) { try { navigator.vibrate(e.pf ? 25 : 12); } catch (x) {} } msg(e.pf ? 'ぴったり！ えんとつの まん中だ。' + (e.combo > 2 ? e.combo + '軒つづけて成功！' : '') : 'とどいた！ すやすや ねむっているよ。'); } }
      else if (e.k === 'roof') { spark(e.q.x, e.q.y + .3, 10, [PL[e.h.p].snow ? '#fff' : '#d8c4a4'], 4); if (!RM) FX.shake = .2; const q = e.q; pop('ゴトン！' + errTx(q), e.h.x, PEAK + 3.6, '#ffb3a0', 18); if (live) { tone(120, 0, .16, .3, 'triangle'); noise(.1, 240, .3); msg('屋根に ゴトン！ ' + errMsg(q)); } }
      else if (e.k === 'snow') { spark(e.q.x, .5, 12, [PL[FX.cur].snow ? '#fff' : '#d8cdb0'], 3.6); pop(errTx(e.q) || 'ぽふっ', e.q.x, 4.4, '#cfe1ff', 18); if (live) { noise(.22, 420, .16); msg('ぽふっ。' + errMsg(e.q)); } }
      else if (e.k === 'seen') { pop('みつかりそう！', e.h.x, CTOP + 3.4, '#ffb3a0', 21); if (live) { tone(520, 0, .1, .12, 'square'); tone(390, .11, .16, .1, 'square'); msg('まどが明るい家は、まだ おきているよ。あかりが消えるのを 待とう。'); } }
      else if (e.k === 'skip') { pop('しーっ…', e.h.x, PEAK + 3, '#d6e3ff', 17); if (live) msg('そっと 通りすぎたね。ねむってから、もう一度 まわるよ。'); }
      else if (e.k === 'off') { if (live) tone(880, 0, .25, .05); pop('ねたよ', e.h.x, PEAK + 3, '#ffe9a8', 16, .9); }
      else if (e.k === 'place') { FX.prev = FX.cur; FX.cur = e.p; FX.blend = 0; FX.ban = 2.6; if (live) [0, 4, 7].forEach((n, i) => tone(hz(n + 24), i * .09, .5, .05)); }
      else if (e.k === 'over') { if (live) finish(); }
    } G.ev.length = 0;
  }
  const errTx = q => q.err == null || (q.near && q.near.given) ? '' : (Math.abs(q.err).toFixed(1) + 'm ' + (q.err < 0 ? 'はやい' : 'おそい'));
  const errMsg = q => q.err == null || (q.near && q.near.given) ? 'えんとつの 少し手前で おとそう。' : q.err < 0 ? 'えんとつの ' + Math.abs(q.err).toFixed(1) + ' m 手前。もう少し あとで おとそう。' : 'えんとつを ' + q.err.toFixed(1) + ' m こえたよ。もう少し 手前で おとそう。';
  function msg(s) { $('stMsg').textContent = s; }
  function hud() {
    const L = G.L; document.querySelector('.st-hud').style.visibility = $('stCard').hidden ? '' : 'hidden'; $('hN').textContent = demo ? '' : '🎁 ' + G.n + ' / ' + G.houses.length; $('hP').textContent = demo ? '' : G.score + '点' + (G.combo > 1 ? '　' + G.combo + '連続' : '');
    $('hV').textContent = demo ? '' : 'はやさ 秒速' + G.v.toFixed(1) + 'm　高さ' + G.y.toFixed(0) + 'm'; $('hQ').textContent = demo || !L.quiet ? '' : 'しずかさ ' + '🌙'.repeat(G.quiet) + '・'.repeat(L.quiet - G.quiet);
    $('stProg').style.width = demo ? 0 : clamp(G.x / G.end * 100, 0, 100) + '%';
  }
  let hudT = 0, endT = -1, bellT = 0;
  function tickFx(dt) {
    stT += dt; for (const a of [FX.sp, FX.pops, FX.rings]) for (let i = a.length - 1; i >= 0; i--) { a[i].t += dt; if (a[i].t > (a[i].l || .7)) a.splice(i, 1); }
    for (const s of FX.sp) { s.vy -= 9 * dt * (s.trail ? .15 : 1); s.x += s.vx * dt; s.y += s.vy * dt; if (s.y < .2) { s.y = .2; s.vx *= .8; } }
    FX.arm = Math.max(0, FX.arm - dt * 2.4); FX.zoom += FX.zv * dt; FX.zv += ((1 - FX.zoom) * 90 - FX.zv * 11) * dt; FX.blend = Math.min(1, FX.blend + dt / 1.4); FX.ban = Math.max(0, FX.ban - dt);
    for (const h of G.houses) if (h.stir > 0) h.stir -= dt;
    for (const q of G.gifts) { if (!q.st) q.rot = q.t * 2.6; else if (q.st === 1) { q.vy = (q.vy === undefined ? 3.4 : q.vy) - SRC.G * dt; q.x += q.vx * dt; q.y += q.vy * dt; q.rot += q.vx * dt; const ry = Math.max(.45, roofY(q.h.p, q.x - q.h.x) + .5); if (q.y < ry) { q.y = ry; q.vy = ry < .6 ? 0 : Math.abs(q.vy) * .3; if (ry < .6) q.vx = 0; } } }
    if (!RM && Math.random() < dt * 34 && FX.fly < 1) FX.sp.push({ x: G.x - 2.6 - Math.random(), y: G.y - .8 + Math.random() * 1.4, vx: G.v * .25, vy: 0, t: 0, l: .8 + Math.random() * .7, s: .1 + Math.random() * .13, c: ['#ffe9a0', '#fff', '#ffd05a'][Math.random() * 3 | 0], star: Math.random() < .5, trail: 1 });
    const wv = G.over ? 1 : G.v; for (const q of flakes) { q.y += dt * (.05 + .07 * q.z); q.x -= dt * (wv * .012 * q.z + .01) + Math.sin(stT * 1.3 + q.p) * .0005; if (q.y > 1.02) q.y = -.02; if (q.x < -.02) q.x += 1.04; }
    if (playing && sndOn && (bellT += dt * (1.1 + G.v * .22)) > 1) { bellT = 0; jingle(.012); setTimeout(() => jingle(.007), 110); }
  }
  function frame(dt) {
    if (!G.over) { if (demo) botStep(G, .05); const n = Math.max(1, Math.ceil(dt / .017)); for (let i = 0; i < n; i++) step(G, dt / n); events(); if (demo && G.over) { startDemo(); } }
    else if (!demo) { G.x += G.v * dt * .35; FX.fly = Math.min(1, FX.fly + dt / 2.2); if (endT >= 0 && (endT += dt) > 1.7) { endT = -1; showResult(); } }
    tickFx(dt); drawGame(); if ((hudT += dt) > .1) { hudT = 0; hud(); }
  }
  function resetFx(p) { FX.sp.length = FX.pops.length = FX.rings.length = 0; FX.zoom = 1; FX.zv = 0; FX.fly = 0; FX.blend = 1; FX.prev = FX.cur = p || 0; FX.arm = 0; endT = -1; }
  function startDemo() { demo = true; playing = false; G = newGame(0, 1 + Math.random() * 1e6 | 0); const k = Math.random() * K.PLACES | 0; resetFx(0); G.place = 0; }
  function start() { demo = false; playing = true; songI = 0; G = newGame(level, (Date.now() ^ Math.random() * 1e9) | 0); resetFx(0); FX.ban = 2.6; $('stCard').hidden = true; $('stDrop').hidden = false; hud(); { const a = $('stWrap').getBoundingClientRect(), b = $('stDrop').getBoundingClientRect(); if (a.top < 66 || b.bottom > innerHeight) window.scrollBy({ top: a.top - 72, behavior: RM ? 'auto' : 'smooth' }); } msg(level === 0 ? '白い輪が えんとつに かさなったら「おとす」！' : level === 1 ? 'はじめの町だけ、めやすの線が出るよ。屋根に当てると しずかさが へるよ。' : 'めやすの線は なし。速さと高さを見て、早めに おとそう。'); }
  function finish() { playing = false; endT = 0; $('stDrop').hidden = true; if (starsOf(G) > 0) { let t = .3; for (let i = 26; i < 37; i++) { const s = SONG[i]; bellNote(hz(s[0]), t, .7); bellNote(hz(s[0] - 5), t, .5); t += Math.min(s[1], 2) * .2; } } else [7, 5, 4].forEach((n, i) => bellNote(hz(n), .2 + i * .25, .8)); }
  const star = on => '<svg viewBox="0 0 48 48"' + (on >= 0 ? ' class="on" style="animation-delay:' + on * .22 + 's"' : '') + '><path d="M24 4l6 13 14 1.6-10.4 9.6 2.9 14L24 35l-12.5 7.2 2.9-14L4 18.600 18 17z" fill="' + (on >= 0 ? '#ffd24a' : 'rgba(255,255,255,.14)') + '" stroke="' + (on >= 0 ? '#fff3c4' : 'rgba(255,255,255,.4)') + '" stroke-width="2" stroke-linejoin="round"/></svg>';
  let last = null;
  function avgErr(g) { return g.errs.length ? g.errs.reduce((a, b) => a + Math.abs(b), 0) / g.errs.length : null; }
  function showResult() {
    const st = starsOf(G), k = 'best' + G.lv, b = store.get(k) || {}, ae = avgErr(G), rec = G.score > (b.s || 0); last = { lv: G.lv, n: G.n, s: G.score, st, pf: G.perf, ae };
    const bestE = b.e == null ? null : b.e, newE = ae != null && G.n >= 8 && (bestE == null || ae < bestE); store.set(k, { s: Math.max(b.s || 0, G.score), n: Math.max(b.n || 0, G.n), st: Math.max(b.st || 0, st), e: newE ? ae : bestE });
    const t = G.why === 'noise' ? '町が 目をさましそう！' : st === 3 ? '世界一の そり名人！' : st === 2 ? 'おみごと！ 世界一周 できた' : st === 1 ? '世界一周 できた！' : 'あと少し！ もう一度 まわろう';
    const C = $('stCard'); C.className = 'st-card res'; C.innerHTML = '<p class="t">' + t + '</p><div class="st-stars">' + [0, 1, 2].map(i => star(i < st ? i : -1)).join('') + '</div><p class="n">とどけた家 <b>' + G.n + '</b> / ' + G.houses.length + '　ぴったり <b>' + G.perf + '</b><br><b>' + G.score + '</b> 点' + (rec ? ' <span class="new">自己ベスト！</span>' : '（ベスト ' + b.s + '点）') + (ae != null ? '<br>ねらいのずれ 平均 ' + ae.toFixed(1) + ' m' + (newE && bestE != null ? ' <span class="new">上達！</span>' : bestE != null ? '（ベスト ' + bestE.toFixed(1) + ' m）' : '') : '') + '</p><div class="bt"><button type="button" id="stGo">もう1回</button>' + (st > 0 && G.lv < 2 ? '<button type="button" class="sub" id="stNx">「' + K.LV[G.lv + 1].n + '」へ</button>' : '') + '</div>';
    C.hidden = false; $('stGo').addEventListener('click', start); if ($('stNx')) $('stNx').addEventListener('click', () => { setLv(G.lv + 1); start(); });
    msg(G.why === 'noise' ? 'ねらいは「少し手前」。明るいまどの家は、あかりが消えるまで 待とう。' : st < 3 ? 'つぎの★まで あと ' + (G.L.star[st] - G.n) + '軒。ずれの平均が 小さくなるほど 上手だよ。' : 'まんてん！ つぎは「ぴったり」の数を ふやしてみよう。');
  }
  function setLv(l) { level = l; document.querySelectorAll('[data-lv]').forEach(b => { const on = +b.dataset.lv === l; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); const b = store.get('best' + l); if (!playing) msg(K.LV[l].n + '：★は ' + K.LV[l].star.join('・') + '軒。' + (b ? 'ベストは ' + b.s + '点（' + b.n + '軒）。' : '')); }
  document.querySelectorAll('[data-lv]').forEach(b => b.addEventListener('click', () => { setLv(+b.dataset.lv); if (playing || !demo) start(); }));
  $('stGo').addEventListener('click', start);
  const press = e => { if (playing) { drop(G); events(); } };
  cv.addEventListener('pointerdown', e => { if (demo) start(); else press(e); });
  $('stDrop').addEventListener('pointerdown', e => { e.preventDefault(); press(); }); $('stDrop').addEventListener('click', e => { if (e.detail === 0) press(); });
  document.addEventListener('keydown', e => { if (e.repeat || e.code !== 'Space' || !playing || /INPUT|TEXTAREA|SELECT|A|SUMMARY|BUTTON/.test((e.target.tagName || ''))) return; e.preventDefault(); press(); });
  $('stSnd').addEventListener('click', () => { sndInit(); sndOn = !sndOn && !!AC; if (AC && AC.state === 'suspended') AC.resume(); const b = $('stSnd'); b.textContent = sndOn ? '🔔 音が出ています' : '🔇 音を出す'; b.classList.toggle('on', sndOn); b.setAttribute('aria-pressed', sndOn); if (sndOn) playPart(0, 6, .22); });

  // ==================== 太陽と時差 ====================
  function sun(ms) {   // USNO の略算式。太陽が真上にある場所の緯度・経度
    const D = ms / 864e5 + 2440587.5 - 2451545, g = (357.529 + .98560028 * D) * RAD, q = 280.459 + .98564736 * D, L = (q + 1.915 * Math.sin(g) + .020 * Math.sin(2 * g)) * RAD, e = (23.439 - 3.6e-7 * D) * RAD;
    const ra = Math.atan2(Math.cos(e) * Math.sin(L), Math.cos(L)) / RAD, dec = Math.asin(Math.sin(e) * Math.sin(L)) / RAD, gmst = 15 * (18.697374558 + 24.06570982441908 * D); let lon = (ra - gmst) % 360; if (lon > 180) lon -= 360; if (lon < -180) lon += 360; return { lat: dec, lon };
  }
  const sunAlt = (s, lat, lon) => Math.asin(Math.sin(lat * RAD) * Math.sin(s.lat * RAD) + Math.cos(lat * RAD) * Math.cos(s.lat * RAD) * Math.cos((lon - s.lon) * RAD)) / RAD;
  const dtf = {}; function tzOff(tz, ms) { try { const f = dtf[tz] || (dtf[tz] = new Intl.DateTimeFormat('en-US', { timeZone: tz, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric' })), o = {}; f.formatToParts(ms).forEach(p => o[p.type] = +p.value); return (Date.UTC(o.year, o.month - 1, o.day, o.hour, o.minute) - Math.floor(ms / 6e4) * 6e4) / 36e5; } catch (e) { return 0; } }
  const eveYear = d => d.getMonth() === 11 && d.getDate() > 25 ? d.getFullYear() + 1 : d.getFullYear();
  const now0 = new Date(), YR = eveYear(now0), EVE0 = Date.UTC(YR, 11, 24), CT = CITIES.map(c => ({ n: c[0], lat: c[1], lon: c[2], tz: c[3], off: tzOff(c[3], EVE0) }));

  // ==================== ② 計算 ====================
  const P = { night: K.NIGHT, ratio: K.RATIO, kph: K.KPH, stop: K.STOP, sl: K.SLED, dir: 1 }, SPAN = SRC.TZE - SRC.TZW;
  const sleds = sl => { const v = Math.pow(10, sl), m = Math.pow(10, Math.max(0, Math.floor(Math.log10(v) + 1e-9) - 1)); return Math.max(1, Math.round(v / m) * m); };
  function hours(night, dir) { const T = night + SPAN; if (dir > 0) return { T, cover: SPAN }; const r = SPAN / T, e = night / (1 + r); return { T: e, cover: e * r }; }
  function calc(q) { const h = hours(q.night, q.dir), N = SRC.KIDS * q.ratio / 100 / q.kph, k = sleds(q.sl), Ts = h.T * 3600, L = SRC.BETA * Math.sqrt(N * SRC.LAND), per = Ts * k / N, mv = Ts - N * q.stop / k, v = mv > 0 ? L / k / mv : Infinity; return { T: h.T, cover: h.cover, N, k, L, per, mv, v }; }
  const cm = n => Math.round(n).toLocaleString('ja-JP');
  function jp(n, dg) { if (n < 1e4) return cm(n); let e = Math.floor(Math.log10(n)) - (dg || 3) + 1; n = Math.round(n / 10 ** e) * 10 ** e; if (n < 1e6 && n % 1e4) return cm(n); const o = Math.floor(n / 1e8), m = Math.round((n % 1e8) / 1e4); return (o ? cm(o) + '億' : '') + (m ? cm(m) + '万' : ''); }
  function spd(v) { return !isFinite(v) ? 'まにあわない' : v >= 100 ? '秒速 ' + (v >= 1e4 ? jp(v) : cm(v)) + ' km' : v >= 1 ? '秒速 ' + v.toFixed(1) + ' km' : v >= .01 ? '秒速 ' + cm(v * 1000) + ' m' : '秒速 ' + (v * 1000).toFixed(1) + ' m'; }
  function secs(s) { return s >= 3600 ? (s / 3600).toFixed(1) + ' 時間' : s >= 60 ? (s / 60).toFixed(1) + ' 分' : s >= 1 ? s.toFixed(1) + ' 秒' : s >= .001 ? (s * 1000).toFixed(s < .01 ? 2 : 0) + ' ミリ秒' : (s * 1000).toFixed(s < 1e-4 ? 3 : 2) + ' ミリ秒'; }
  const hh = t => Number.isInteger(+t.toFixed(1)) ? t.toFixed(0) : t.toFixed(1);
  let mk0 = 0, mkV = 0;
  function calcUi() {
    const r = calc(P); $('vN').textContent = P.night + ' 時間'; $('vR').textContent = P.ratio + ' ％'; $('vK').textContent = P.kph + ' 人'; $('vS').textContent = P.stop + ' 秒'; $('vL').textContent = jp(r.k, 2) + ' 台';
    $('oT').textContent = hh(r.T) + ' 時間'; $('oT2').textContent = P.dir > 0 ? 'ねる時間 ' + P.night + ' ＋ 時差 ' + SPAN : '朝が近づいてくる'; $('oN').textContent = jp(r.N) + ' 軒'; $('oN2').textContent = '道のり 約' + jp(r.L) + ' km'; $('oS').textContent = secs(r.per); $('oS2').textContent = '1台が ' + jp(r.N / r.k) + ' 軒';
    $('oV').textContent = spd(r.v); $('oV2').textContent = isFinite(r.v) ? (r.v > SRC.C ? '光より速い！' : r.v > 30 ? '光の速さの ' + (r.v / SRC.C * 100 >= .1 ? (r.v / SRC.C * 100).toFixed(1) : (r.v / SRC.C * 100).toPrecision(1)) + '％' : r.v > SRC.SOUND ? '音の速さの ' + (r.v / SRC.SOUND).toFixed(1) + '倍' : '音より ゆっくり') : '止まる時間が 長すぎる';
    let m; if (P.dir < 0) m = '東へ飛ぶと、' + hh(r.T) + '時間で朝になってしまう。まわれたのは、時差' + SPAN + '時間のうち ' + r.cover.toFixed(1) + '時間ぶんだけ。（下の数字は、この時間で全部の家をまわるとしたら）';
    else if (!isFinite(r.v)) m = '1軒で' + P.stop + '秒ずつ止まると、それだけで時間が なくなるよ。そりは、' + (n => { const m = 10 ** Math.max(0, Math.floor(Math.log10(n)) - 2); return jp(Math.ceil(n / m) * m); })(r.N * P.stop / (r.T * 3600)) + '台より多く必要。';
    else if (r.v > SRC.C) m = '光より速く飛ぶ計算に！ それができるなら、サンタの 大きなひみつだね。';
    else if (r.v < SRC.SOUND) m = '🏅 音より ゆっくりで、しずかに 配れる！' + jp(r.k, 2) + '台で手分けすれば、1軒に ' + secs(r.per) + '。' + (P.stop < 10 ? 'つぎは、1軒で10秒以上 止まっても 間に合う台数を さがしてみよう。' : 'これなら、くつ下に そっと入れられそう。');
    else m = P.sl < .5 ? 'チャレンジ：そりの数をふやして、「音よりゆっくり」配れるようにしてみよう。' : 'いい調子！ 音より ゆっくりになるまで、あと 約' + jp(r.v / SRC.SOUND, 2) + '倍の そりがいるよ。'; $('oMsg').textContent = m; mk0 = isFinite(r.v) ? r.v : 0; meter();
  }
  const mc = $('stMeter'), mx2 = mc.getContext('2d');
  function fit(c) { const r = c.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1), w = Math.round(r.width * d), h = Math.round(r.height * d); if (w && (c.width !== w || c.height !== h)) { c.width = w; c.height = h; } return [r.width, r.height, d]; }
  function meter() {
    const [w, h, d] = fit(mc), c = mx2; if (!w) return; c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, w, h); const a = 22, b = w - 22, lx = v => a + (clamp(Math.log10(v), -4, 6.3) + 4) / 10.3 * (b - a), y = 52;
    c.lineCap = 'round'; c.lineWidth = 9; c.strokeStyle = lg(c, a, 0, b, 0, ['#3f8f6b', '#e0b04a', '#c9302c']); c.beginPath(); c.moveTo(a, y); c.lineTo(b, y); c.stroke();
    c.font = '700 12px sans-serif'; c.textAlign = 'center'; for (const [n, v] of [['音', SRC.SOUND], ['宇宙ステーション', SRC.ISS], ['光', SRC.C]]) { const x = lx(v); c.strokeStyle = '#14181d'; c.lineWidth = 2; c.beginPath(); c.moveTo(x, y - 8); c.lineTo(x, y + 9); c.stroke(); c.fillStyle = '#14181d'; c.fillText(n, n.length > 3 ? x + 32 : x, y + 25); }
    c.fillStyle = '#59616c'; c.textAlign = 'left'; c.fillText('ゆっくり', a - 8, y + 25); if (!mk0) return; const x = lx(mk0); c.save(); c.translate(clamp(x - 24, 24, w - 74), 24); FX.arm = FX.arm || 0; sled(c, 7.5, 0, 1); c.restore(); c.fillStyle = '#c9302c'; c.beginPath(); c.moveTo(x, y - 3); c.lineTo(x - 6, y - 14); c.lineTo(x + 6, y - 14); c.fill();
  }
  [['sN', 'night'], ['sR', 'ratio'], ['sK', 'kph'], ['sS', 'stop'], ['sL', 'sl']].forEach(([i, k]) => { const e = $(i); if (i === 'sN') { e.min = K.NMIN; e.max = K.NMAX; } e.value = P[k]; e.addEventListener('input', () => { P[k] = +e.value; calcUi(); globeUi(); }); });

  // ==================== ② 地球 ====================
  const TW = 1024, TH = 512; let texD, texN;
  function textures() {
    const px = (lon, lat) => [(lon + 180) / 360 * TW, (90 - lat) / 180 * TH];
    const path = c => { c.beginPath(); for (const r of RINGS) { r.forEach((p, i) => { const a = px(p[0], p[1]); i ? c.lineTo(a[0], a[1]) : c.moveTo(a[0], a[1]); }); c.closePath(); } };
    const r = rngOf(5), mkT = day => {
      const t = mk(TW, TH), c = t.getContext('2d'); c.fillStyle = day ? lg(c, 0, 0, 0, TH, ['#5d8fb0', '#2b76a8', '#1c6fa8', '#1f76ac', '#2b76a8', '#6b9ab8']) : lg(c, 0, 0, 0, TH, ['#13224a', '#0b1838', '#0a1634', '#0b1838', '#13224a']); c.fillRect(0, 0, TW, TH);
      c.lineJoin = 'round'; path(c); c.strokeStyle = day ? 'rgba(150,215,225,.5)' : 'rgba(90,125,190,.35)'; c.lineWidth = 7; c.stroke(); c.save(); path(c); c.clip('evenodd');
      const g = c.createLinearGradient(0, 0, 0, TH); (day ? [[0, '#f4f8fb'], [.14, '#eef4f8'], [.2, '#d3dccf'], [.26, '#8ea477'], [.31, '#a7a56f'], [.36, '#d2b47c'], [.42, '#c0a468'], [.47, '#5f9450'], [.54, '#4b8a47'], [.61, '#8d9c55'], [.65, '#bd9661'], [.71, '#8ba364'], [.8, '#9cae8c'], [.84, '#f3f7fa'], [1, '#fff']] : [[0, '#51659a'], [.2, '#3d5088'], [.3, '#22335f'], [.7, '#22335f'], [.84, '#4d6297'], [1, '#5a70a6']]).forEach(k => g.addColorStop(k[0], k[1])); c.fillStyle = g; c.fillRect(0, 0, TW, TH);
      for (let i = 0; i < 1500; i++) { c.fillStyle = r() < .5 ? 'rgba(20,50,30,' + r() * .1 + ')' : 'rgba(255,245,210,' + r() * .1 + ')'; c.beginPath(); c.ellipse(r() * TW, TH * (.16 + r() * .67), 3 + r() * 16, 2 + r() * 6, r() * 3, 0, TAU); c.fill(); } c.restore();
      if (!day) { path(c); c.save(); c.clip('evenodd'); for (const q of CT) { const a = px(q.lon, q.lat); for (let i = 0; i < 46; i++) { const x = a[0] + gauss(r) * 13, y = a[1] + gauss(r) * 8, s = .5 + r() * 1.1; c.fillStyle = 'rgba(255,205,120,' + (.35 + r() * .6) + ')'; c.fillRect(x, y, s, s); } } c.restore(); for (const q of CT) { const a = px(q.lon, q.lat), s = c.createRadialGradient(a[0], a[1], 0, a[0], a[1], 8); s.addColorStop(0, 'rgba(255,226,160,.95)'); s.addColorStop(.35, 'rgba(255,190,90,.4)'); s.addColorStop(1, 'rgba(255,180,80,0)'); c.fillStyle = s; c.fillRect(a[0] - 8, a[1] - 8, 16, 16); } }
      return t; };
    const d = mkT(true), n = mkT(false); texD = new Uint32Array(d.getContext('2d').getImageData(0, 0, TW, TH).data.buffer); texN = new Uint32Array(n.getContext('2d').getImageData(0, 0, TW, TH).data.buffer); mapTex = d; mapTexN = n;
  }
  let mapTex, mapTexN; const gc = $('stGlobe'), gx = gc.getContext('2d'), GB = 300, gb = mk(GB, GB), gbx = gb.getContext('2d', { willReadFrequently: true }), gid = gbx.createImageData(GB, GB), g32 = new Uint32Array(gid.data.buffer), TILT = 14 * RAD; let GN = null;
  function geo() { const n = [], R = GB / 2 - 1; for (let j = 0; j < GB; j++) for (let i = 0; i < GB; i++) { const x = (i + .5 - GB / 2) / R, y = -(j + .5 - GB / 2) / R, q = x * x + y * y; if (q > 1) continue; const z = Math.sqrt(1 - q), Yg = y * Math.cos(TILT) + z * Math.sin(TILT), Zg = -y * Math.sin(TILT) + z * Math.cos(TILT); n.push([j * GB + i, x, Yg, Zg, Math.atan2(x, Zg) / TAU * TW, Math.min(TH - 1, (0.5 - Math.asin(clamp(Yg, -1, 1)) / Math.PI) * TH | 0) * TW, .42 + .58 * Math.pow(z, .55)]); } GN = { i: Int32Array.from(n, a => a[0]), x: Float32Array.from(n, a => a[1]), y: Float32Array.from(n, a => a[2]), z: Float32Array.from(n, a => a[3]), u: Float32Array.from(n, a => a[4]), v: Int32Array.from(n, a => a[5]), s: Float32Array.from(n, a => a[6]) }; }
  const smooth = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
  function globePix(lon0, s) {
    const la = s.lat * RAD, dl = (s.lon - lon0) * RAD, sx = Math.cos(la) * Math.sin(dl), sy = Math.sin(la), sz = Math.cos(la) * Math.cos(dl), o = ((lon0 + 540) % 360) / 360 * TW, { i, x, y, z, u, v, s: sh } = GN, n = i.length;
    for (let k = 0; k < n; k++) { const m = x[k] * sx + y[k] * sy + z[k] * sz, t = v[k] + ((u[k] + o + TW) | 0) % TW; let f = m <= -.1 ? 0 : m >= .07 ? 1 : (m + .1) / .17; f = f * f * (3 - 2 * f); const a = texD[t], b = texN[t], q = sh[k], dq = f * q * (.62 + .45 * (m > 0 ? m : 0)), nq = (1 - f) * q, w = f * (1 - f) * 90; let R = (a & 255) * dq + (b & 255) * nq + w, Gg = (a >> 8 & 255) * dq + (b >> 8 & 255) * nq + w * .55, B = (a >> 16 & 255) * dq + (b >> 16 & 255) * nq + w * .3; g32[i[k]] = 0xff000000 | (B > 255 ? 255 : B) << 16 | (Gg > 255 ? 255 : Gg) << 8 | (R > 255 ? 255 : R); }
    gbx.putImageData(gid, 0, 0);
  }
  const GL = { u: 0, play: true, off: 0, drag: null, hold: 0, stars: Array.from({ length: 120 }, () => [Math.random(), Math.random(), Math.random()]) };
  function trip(u) {   // u=0〜1 → 経過時間・時差・世界標準時
    const h = hours(P.night, P.dir), e = u * h.T, off = P.dir > 0 ? SRC.TZE - SPAN * u : SRC.TZW + h.cover * u, off0 = P.dir > 0 ? SRC.TZE : SRC.TZW, ms = EVE0 + (K.H0 - off0 + e) * 36e5; return { e, T: h.T, off, ms, lon: off * 15, lat: 12 + 38 * Math.sin(u * TAU * 3.5 * (P.dir > 0 ? 1 : h.cover / SPAN) + .6) };
  }
  function stamp(ms) { const d = new Date(ms); return d.getUTCDate() + '日 ' + d.getUTCHours() + ':' + String(d.getUTCMinutes()).padStart(2, '0'); }
  function drawGlobe() {
    const [w, h, d] = fit(gc), c = gx; if (!w) return; if (!texD) { textures(); geo(); } c.setTransform(d, 0, 0, d, 0, 0); const q = trip(GL.u), s = sun(q.ms), R = Math.min(w * .4, h * .41), x0 = w / 2, y0 = h * .54; let lon0 = q.lon + GL.off - P.dir * 12; lon0 = ((lon0 + 540) % 360 + 360) % 360 - 180; GL.lon0 = lon0;
    c.fillStyle = lg(c, 0, 0, 0, h, ['#070d20', '#0f1a3a']); c.fillRect(0, 0, w, h); for (const a of GL.stars) { c.globalAlpha = .25 + a[2] * .6; c.fillStyle = '#fff'; c.fillRect(((a[0] - lon0 / 720 + 2) % 1) * w, a[1] * h, 1 + a[2], 1 + a[2]); } c.globalAlpha = 1;
    // 太陽の方向の光
    const dl = (s.lon - lon0) * RAD, vx = Math.cos(s.lat * RAD) * Math.sin(dl), Yg = Math.sin(s.lat * RAD), Zg = Math.cos(s.lat * RAD) * Math.cos(dl), vy = Yg * Math.cos(TILT) - Zg * Math.sin(TILT), vl = Math.hypot(vx, vy) || 1, hx = x0 + vx / vl * R, hy = y0 - vy / vl * R; let g = c.createRadialGradient(hx, hy, 0, hx, hy, R * .9); g.addColorStop(0, 'rgba(255,214,130,.5)'); g.addColorStop(1, 'rgba(255,200,110,0)'); c.fillStyle = g; c.fillRect(0, 0, w, h);
    g = c.createRadialGradient(x0, y0, R * .97, x0, y0, R * 1.13); g.addColorStop(0, 'rgba(120,180,255,.55)'); g.addColorStop(1, 'rgba(120,180,255,0)'); c.fillStyle = g; c.beginPath(); c.arc(x0, y0, R * 1.13, 0, TAU); c.fill();
    globePix(lon0, s); c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high'; c.save(); c.beginPath(); c.arc(x0, y0, R - .6, 0, TAU); c.clip(); c.drawImage(gb, x0 - R, y0 - R, 2 * R, 2 * R); c.restore();
    const pr = (lat, lon, k) => { const a = lat * RAD, b = (lon - lon0) * RAD, X1 = Math.cos(a) * Math.sin(b), Y1 = Math.sin(a), Z1 = Math.cos(a) * Math.cos(b); return [x0 + X1 * R * k, y0 - (Y1 * Math.cos(TILT) - Z1 * Math.sin(TILT)) * R * k, Y1 * Math.sin(TILT) + Z1 * Math.cos(TILT)]; };
    c.lineCap = 'round'; const n = Math.ceil(GL.u * 260); let pv = null; for (let i = Math.max(0, n - 75); i <= n; i++) { const a = trip(Math.min(GL.u, i / 260)), b = pr(a.lat, a.lon, 1.05); if (pv && b[2] > .02 && pv[2] > .02) { c.strokeStyle = 'rgba(255,217,107,' + clamp((i - n + 75) / 75, .05, .9) + ')'; c.lineWidth = 2.4; c.beginPath(); c.moveTo(pv[0], pv[1]); c.lineTo(b[0], b[1]); c.stroke(); } pv = b; }
    let done = 0; for (const t of CT) { const ok = P.dir > 0 ? t.off >= q.off : t.off <= q.off; if (ok) done++; const b = pr(t.lat, t.lon, 1); if (b[2] < .08) continue; c.fillStyle = ok ? '#ffe27a' : '#fff'; c.globalAlpha = ok ? 1 : .55; if (ok) { const z = 5; c.beginPath(); for (let k = 0; k < 8; k++) { const r = k % 2 ? z * .35 : z, a = k * Math.PI / 4; c.lineTo(b[0] + Math.sin(a) * r, b[1] - Math.cos(a) * r); } c.fill(); } else { c.beginPath(); c.arc(b[0], b[1], 1.8, 0, TAU); c.fill(); } c.globalAlpha = 1; } GL.done = done;
    const b = pr(q.lat, q.lon, 1.09); if (b[2] > -.1) { c.save(); c.translate(b[0], b[1]); c.scale(-P.dir, 1); const g1 = c.createRadialGradient(0, 0, 0, 0, 0, 46); g1.addColorStop(0, 'rgba(255,226,150,.45)'); g1.addColorStop(1, 'rgba(255,226,150,0)'); c.fillStyle = g1; c.fillRect(-46, -46, 92, 92); c.translate(-16, 0); sled(c, 7.6, 0, stT * 7); c.restore(); }
    const fs = clamp(w * .036, 12.5, 16); c.textAlign = 'left'; txt(c, 'サンタのいる所', 12, 22, fs, '#cfdcff', 'left'); txt(c, stamp(q.ms + q.off * 36e5), 12, 22 + fs * 1.35, fs * 1.15, '#ffe08a', 'left'); txt(c, '日本時間', w - 12, 22, fs, '#cfdcff', 'right'); txt(c, stamp(q.ms + 324e5), w - 12, 22 + fs * 1.35, fs * 1.15, '#fff', 'right');
  }
  let gmT = 9;
  function globeUi() { const q = trip(GL.u); $('gT').value = Math.round(GL.u * 1000); $('gMsg').innerHTML = GL.u >= .999 ? (P.dir > 0 ? '🎉 <b>' + hh(q.T) + '時間</b> かけて、世界一周！ ずっと夜のままだったね。' : '🌅 <b>' + hh(q.T) + '時間</b>で 朝に つかまってしまった。西へも 飛んでみよう。') : '出発から <b>' + q.e.toFixed(1) + '時間</b>（使える時間は ' + hh(q.T) + '時間）。' + (P.dir > 0 ? '夜といっしょに 西へ進んでいるよ。' : '朝の光に 向かって進んでいるよ。'); }
  function globeTick(dt) { if (GL.play && !GL.drag) { if (GL.hold > 0) { if ((GL.hold -= dt) <= 0) { GL.u = 0; } } else { GL.u += dt / (P.dir > 0 ? 26 : 9); if (GL.u >= 1) { GL.u = 1; GL.hold = 3.2; } } GL.off *= Math.exp(-dt * .8); if ((gmT += dt) > .2) { gmT = 0; globeUi(); } } drawGlobe(); }
  const gPlay = v => { GL.play = v; $('gPlay').textContent = v ? '⏸ とめる' : '▶ うごかす'; };
  $('gPlay').addEventListener('click', () => { if (!GL.play && GL.u >= 1) { GL.u = 0; GL.hold = 0; } gPlay(!GL.play); }); $('gT').addEventListener('input', e => { gPlay(false); GL.hold = 0; GL.u = +e.target.value / 1000; globeUi(); });
  document.querySelectorAll('[data-dir]').forEach(b => b.addEventListener('click', () => { P.dir = +b.dataset.dir; document.querySelectorAll('[data-dir]').forEach(k => { const on = k === b; k.classList.toggle('on', on); k.setAttribute('aria-pressed', on); }); GL.u = 0; GL.hold = 0; GL.off = 0; gPlay(true); globeUi(); calcUi(); }));
  gc.addEventListener('pointerdown', e => { GL.drag = { x: e.clientX, o: GL.off }; try { gc.setPointerCapture(e.pointerId); } catch (x) {} }); gc.addEventListener('pointermove', e => { if (GL.drag) GL.off = GL.drag.o - (e.clientX - GL.drag.x) * .5; }); ['pointerup', 'pointercancel'].forEach(n => gc.addEventListener(n, () => GL.drag = null));

  // ==================== ③ カウントダウンと地図 ====================
  let testNow = null; const nowMs = () => testNow == null ? Date.now() : testNow;
  function countInfo(ms) { const d = new Date(ms), y = d.getFullYear(), day = d.getMonth() === 11 ? d.getDate() : 0; if (day === 24) return { st: 'eve', to: new Date(y, 11, 25).getTime(), y }; if (day === 25) return { st: 'xmas', to: new Date(y, 11, 26).getTime(), y }; const Y1 = eveYear(d); return { st: 'wait', to: new Date(Y1, 11, 24).getTime(), y: Y1 }; }
  function countUi() {
    const m = nowMs(), q = countInfo(m), r = Math.max(0, Math.ceil((q.to - m) / 1000)), D1 = Math.floor(r / 86400), h = Math.floor(r / 3600) % 24, mi = Math.floor(r / 60) % 60, s = r % 60, z = n => String(n).padStart(2, '0'), a = new Date(m), nights = Math.round((new Date(q.to).setHours(0, 0, 0, 0) - new Date(m).setHours(0, 0, 0, 0)) / 864e5);
    $('stEve').innerHTML = q.st === 'eve' ? '🎄 今夜は クリスマスイブ！ 25日まで <b>' + z(h) + ':' + z(mi) + ':' + z(s) + '</b>' : q.st === 'xmas' ? '🎄 <b>メリークリスマス！</b> きょうは 12月25日' : '🎄 イブまで あと <b>' + (D1 ? D1 + '日 ' : '') + z(h) + ':' + z(mi) + ':' + z(s) + '</b>';
    $('cHead').textContent = q.st === 'eve' ? '今夜は クリスマスイブ！ 12月25日まで' : q.st === 'xmas' ? 'メリークリスマス！ クリスマスの のこり時間' : q.y + '年のイブ（12月24日）まで、あと ' + nights + '回 ねるだけ！';
    $('cBox').innerHTML = (q.st === 'wait' ? [[D1, '日']] : []).concat([[z(h), '時間'], [z(mi), '分'], [z(s), '秒']]).map(k => '<div><b>' + k[0] + '</b><span>' + k[1] + '</span></div>').join('');
  }
  const mp = $('stMap'), mpx = mp.getContext('2d'), M0 = EVE0 - 14 * 36e5, M1 = EVE0 + 35 * 36e5, M = { live: true, ms: Date.now(), play: false }, nb = mk(180, 90), nbx = nb.getContext('2d'), nid = nbx.createImageData(180, 90);
  function cityState(t, ms) { const l = ms + tzOff(t.tz, ms) * 36e5, e = Date.UTC(new Date(l).getUTCFullYear(), 11, 24); return l < e + 18 * 36e5 ? 0 : l < e + 24 * 36e5 ? 1 : l < e + 48 * 36e5 ? 2 : 0; }
  let mapKey = '';
  function drawMap(force) {
    const [w, h, d] = fit(mp), c = mpx; if (!w) return; const ms = M.ms, key = w + '|' + Math.floor(ms / 6e4); if (key === mapKey && !force) return; mapKey = key; if (!mapTex) { textures(); geo(); } c.setTransform(d, 0, 0, d, 0, 0); const s = sun(ms); c.drawImage(mapTexN, 0, 0, w, h);
    const lc = mk(180, 90), l2 = lc.getContext('2d'); for (let j = 0; j < 90; j++) for (let i = 0; i < 180; i++) nid.data[(j * 180 + i) * 4 + 3] = 255 * smooth(-6, 4, sunAlt(s, 89 - j * 2, -179 + i * 2)); nbx.putImageData(nid, 0, 0); l2.drawImage(nb, 0, 0); const dc = mk(w * d, h * d), dx = dc.getContext('2d'); dx.imageSmoothingQuality = 'high'; dx.drawImage(lc, 0, 0, dc.width, dc.height); dx.globalCompositeOperation = 'source-in'; dx.drawImage(mapTex, 0, 0, dc.width, dc.height); c.drawImage(dc, 0, 0, w, h);
    const px = lon => (lon + 180) / 360 * w, py = lat => (90 - lat) / 180 * h, cn = [0, 0, 0]; c.fillStyle = '#fff3b8'; c.beginPath(); c.arc(px(s.lon), py(s.lat), 6, 0, TAU); c.fill(); c.strokeStyle = 'rgba(255,240,170,.6)'; c.lineWidth = 3; c.stroke();
    for (const t of CT) { const k = cityState(t, ms); cn[k]++; c.fillStyle = ['#8f9bb5', '#ffcf3f', '#ef5a4c'][k]; if (k === 1) { const g = c.createRadialGradient(px(t.lon), py(t.lat), 0, px(t.lon), py(t.lat), 12); g.addColorStop(0, 'rgba(255,215,90,.8)'); g.addColorStop(1, 'rgba(255,215,90,0)'); c.save(); c.fillStyle = g; c.fillRect(px(t.lon) - 12, py(t.lat) - 12, 24, 24); c.restore(); } c.beginPath(); c.arc(px(t.lon), py(t.lat), w < 500 ? 3.4 : 5, 0, TAU); c.fill(); c.strokeStyle = 'rgba(8,14,34,.8)'; c.lineWidth = 1; c.stroke(); }
    const fs = w < 500 ? 11.5 : 14; for (const [n, ox, oy, al] of [['東京', 7, 4, 'left'], ['ロンドン', -6, -6, 'right'], ['ニューヨーク', 4, 18, 'left'], ['シドニー', -7, 12, 'right']]) { const t = CT.find(k => k.n === n); txt(c, n, px(t.lon) + ox, py(t.lat) + oy, fs, '#fff', al); }
    const j = stamp(ms + 324e5), on = CT.filter(t => cityState(t, ms) === 1).map(t => t.n), dj = new Date(ms + 324e5); $('vM').textContent = '日本時間 ' + (dj.getUTCMonth() + 1) + '月' + j;
    let m; if (on.length) m = '🌙 いま24日の夜：' + on.slice(0, 7).join('・') + (on.length > 7 ? ' など' : ''); else { const f = EVE0 + 4 * 36e5; m = ms < f ? 'まだ、どこも24日の夜では ありません。いちばん早いのは キリバスのライン諸島。日本時間の 24日13時に、イブの夜（18時）が 始まります。' : '24日の夜は、世界中で 終わりました。メリークリスマス！'; }
    $('mMsg').textContent = (M.live ? '' : '（動かした時刻）') + m;
  }
  const mUi = () => { $('mNow').classList.toggle('on', M.live); $('mPlay').textContent = M.play ? '⏸ とめる' : '▶ イブの夜が動くようす'; $('mPlay').classList.toggle('on', M.play); if (!M.live) $('mT').value = (M.ms - M0) / (M1 - M0) * 1000; };
  $('mT').addEventListener('input', e => { M.live = false; M.play = false; M.ms = M0 + (M1 - M0) * e.target.value / 1000; mUi(); drawMap(true); }); $('mNow').addEventListener('click', () => { M.live = true; M.play = false; M.ms = nowMs(); mUi(); drawMap(true); }); $('mPlay').addEventListener('click', () => { M.play = !M.play; if (M.play && (M.live || M.ms >= M1 - 6e4)) M.ms = EVE0 + 2 * 36e5; if (M.play) M.live = false; mUi(); });
  let mAcc = 0; function mapTick(dt) { if (M.live) M.ms = nowMs(); else if (M.play) { M.ms += dt * 36e5 * 2; if (M.ms >= M1) { M.ms = M1; M.play = false; } mUi(); } if ((mAcc += dt) > .06) { mAcc = 0; drawMap(); } }

  // ==================== くりかえし ====================
  const vis = new Map(); const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(e => vis.set(e.target, e.isIntersecting)), { rootMargin: '40px' }) : null; [cv, gc, mp].forEach(e => { vis.set(e, !io); if (io) io.observe(e); });
  function size() { const r = cv.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1); if (!r.width) return; const w = Math.round(r.width * d), h = Math.round(r.height * d); if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; bgs.length = 0; } W = r.width; Hh = r.height; DPR = d; meter(); mapKey = ''; }
  let lt = 0, cAcc = 9; function loop(ts) { const dt = lt ? Math.min(.05, (ts - lt) / 1000) : 0; lt = ts; if (vis.get(cv)) frame(dt); if (vis.get(gc)) globeTick(dt); if (vis.get(mp)) mapTick(dt); if ((cAcc += dt) > .25) { cAcc = 0; countUi(); } requestAnimationFrame(loop); }
  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(size, 100); });
  const shareText = () => { const r = calc(P); return last ? 'サンタのそりで ' + last.n + '軒に とどけた！（' + K.LV[last.lv].n + '・' + last.s + '点・ぴったり' + last.pf + '軒）｜サンタの世界一周 シミュレーター' : '西へ飛ぶと、夜は' + hh(hours(P.night, 1).T) + '時間に！ ' + jp(r.N) + '軒に配る速さは ' + spd(r.v) + '｜サンタの世界一周 シミュレーター'; };
  function flash(s) { const b = $('copyBtn'), o = 'けっかをコピー'; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(location.origin + location.pathname) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flash('コピーしました'); } catch (e) { flash('コピーできませんでした'); } });
  size(); startDemo(); for (let i = 0; i < 110; i++) { botStep(G, .02); step(G, 1 / 60); } G.ev.length = 0; calcUi(); globeUi(); countUi(); hud(); requestAnimationFrame(loop);

  window.__t = {
    K, SRC, sun, sunAlt, tzOff, fallT, calc: o => calc(Object.assign({}, P, o || {})), hours, trip, countInfo: s => { const q = countInfo(new Date(s).getTime()); return q.st + ' ' + q.y; }, setNow(s) { testNow = s ? new Date(s).getTime() : null; M.live = true; countUi(); return [$('stEve').textContent, $('cHead').textContent]; },
    auto(lv, sdMs, n) { let win = 0, s3 = 0, del = 0, noi = 0; n = n || 100; for (let i = 0; i < n; i++) { const g = autoPlay(lv, sdMs / 1000, 1000 + i * 77), k = starsOf(g); if (k) win++; if (k === 3) s3++; del += g.n; if (g.why === 'noise') noi++; } return { lv, sdMs, n, win, star3: s3, avg: +(del / n).toFixed(1), noise: noi, sec: +autoPlay(lv, .05, 5).t.toFixed(0) }; },
    bot(sd) { this._b = setInterval(() => { if (playing) { botStep(G, sd || .08); } else clearInterval(this._b); }, 8); }, start(l) { setLv(l || 0); start(); }, place(p) { const h = G.houses.find(k => k.p === p); G.x = h.x - 20; G.houses.forEach(k => { if (k.p < p) k.passed = true; }); G.place = p; G.v = G.pv[p]; resetFx(p); }, prof(p) { bgs.length = 0; const a = performance.now(); buildBg(p); const b = performance.now(); drawGame(); cx.getImageData(0, 0, 1, 1); return [Math.round(b - a), Math.round(performance.now() - b)]; }, skipEnd(n) { G.n = n; G.x = G.end; }, mapAt(ms) { M.live = false; M.ms = ms; mUi(); drawMap(true); return $('mMsg').textContent; }, globe(u) { gPlay(false); GL.u = u; GL.off = 0; globeUi(); return trip(u); },
    get s() { return { playing, demo, lv: G.lv, x: +G.x.toFixed(1), end: +G.end.toFixed(0), v: +G.v.toFixed(2), y: +G.y.toFixed(2), n: G.n, perf: G.perf, score: G.score, roof: G.roof, skip: G.skip, seen: G.seen, drops: G.drops, quiet: G.quiet, over: G.over, why: G.why, stars: starsOf(G), msg: $('stMsg').textContent }; } };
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
    rings = io.open(os.path.join(ROOT, "scripts", "_world_rings.json"), encoding="utf-8").read().strip()
    js = (JS.replace("__CONST__", json.dumps(K, ensure_ascii=False)).replace("__SRC__", json.dumps(SRC, ensure_ascii=False))
          .replace("__CITIES__", json.dumps(CITIES, ensure_ascii=False)).replace("__RINGS__", rings))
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
    <p class="st-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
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
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out, f"N0={N0:.4g} L0={L0:.4g} V0={V0:.5g} MS0={MS0:.4g}")

