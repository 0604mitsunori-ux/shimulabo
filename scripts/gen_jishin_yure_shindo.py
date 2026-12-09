# -*- coding: utf-8 -*-
"""地震のゆれシミュレーター（2026-12-09・リクエスト「地震の揺れ」）
   sims/jishin-yure-shindo/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_jishin_yure_shindo.py
   ① 震度0〜7で部屋はどうなる？（ふりこ・すべり・転倒の物理／家具を固定する・しない／どこが危なかったか）
   ② ゆれの周期と建物（共振・長周期地震動階級） ③ 地震計の波形と計測震度 ④ 身を守る行動"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "jishin-yure-shindo"
NAME = "地震のゆれシミュレーター"
CAT = "ふしぎ・現象"
TITLE = "地震のゆれシミュレーター｜震度0〜7で部屋はどうなる？家具の固定・長周期地震動・地震計の波形｜シミュラボ"
DESC = ("震度0から7まで（5弱・5強・6弱・6強をふくむ10段階）をえらぶと、つり下げ照明・食器だな・本だな・テレビ・家具が、気象庁の震度階級関連解説表のとおりにゆれたり落ちたりたおれたりするシミュレーター。"
        "家具を固定したときとのちがい、ゆれの周期と高い建物の共振（長周期地震動）、地震計の波形、身を守る行動までたしかめられます。")
OG_T = "地震のゆれシミュレーター｜震度ごとに部屋はどうなる？"
OG_D = "震度0〜7をえらんで部屋をゆらしてみよう。食器や本は落ちる？ 家具はたおれる？ 家具を固定するとどう変わる？ 高いビルがゆっくり大きくゆれるわけも。"
H1 = "地震のゆれシミュレーター<br>震度ごとに部屋はどうなる？"
LEAD = ("震度0から7までをえらんで、部屋をゆらしてみましょう。つり下げ照明、食器だな、本だな、テレビ、家具がどうなるかを、気象庁の解説表に合わせてアニメーションでたしかめられます。"
        "家具を固定したときとのちがいや、高い建物がゆっくり大きくゆれるわけも見てみましょう。")
NOTE = ("💌 このシミュレーターは、リクエスト「地震の揺れ」から作りました。"
        "震度ごとのようすは気象庁の「震度階級関連解説表」、ゆれの強さは気象庁の計測震度の式をもとにしています。"
        "家具の重さやすべりやすさなど、このページで決めた値は「設定（めやす）」です（くわしくは下の解説と参考資料）。")

# ---------- 定数（JS と同じ値。本文の数字はここで計算して入れる） ----------
G0 = 9.80665
T_DEF = 1.0          # ①のはじめの周期（秒）設定
ZETA = 0.05          # 建物のゆれのおさまりやすさ（減衰定数5%。気象庁の長周期地震動階級の計算と同じ値）
T_HOLD = 8.0         # 強いゆれが続く時間（秒）設定


def gain(f):
    """気象庁の計測震度のフィルター（ローカット×ハイカット×周期の効果）。f は周波数Hz"""
    fl = math.sqrt(1 - math.exp(-(f / 0.5) ** 3))
    y = f / 10
    fh = (1 + 0.694 * y ** 2 + 0.241 * y ** 4 + 0.0557 * y ** 6 + 0.009664 * y ** 8 + 0.00134 * y ** 10 + 0.000155 * y ** 12) ** -0.5
    return fl * fh * math.sqrt(1 / f)


def acc_gal(I, T):
    """周期T秒の一定のゆれが数秒つづくとき、計測震度Iになる加速度（ガル）。I = 2 log a + 0.94 の逆算"""
    return 10 ** ((I - 0.94) / 2) / gain(1 / T)


# 震度階級：key, 表示, 計測震度の下限, 上限, このページの代表値（設定）, 色, 文字色, 人の体感・行動, 屋内, 屋外（気象庁の解説表をやさしく要約）
SH = [
    ("0", "0", None, 0.5, 0.25, "#e2e8f0", "#334155",
     "人はゆれを感じないが、地震計には記録される。", "―", "―"),
    ("1", "1", 0.5, 1.5, 1.0, "#dbeafe", "#1e3a8a",
     "屋内で静かにしている人の中には、ゆれをわずかに感じる人がいる。", "―", "―"),
    ("2", "2", 1.5, 2.5, 2.0, "#93c5fd", "#1e3a8a",
     "屋内で静かにしている人の大半が、ゆれを感じる。ねむっている人の中には、目を覚ます人もいる。",
     "電灯などのつり下げた物が、わずかにゆれる。", "―"),
    ("3", "3", 2.5, 3.5, 3.0, "#3b82f6", "#ffffff",
     "屋内にいる人のほとんどが、ゆれを感じる。歩いている人の中には、ゆれを感じる人もいる。ねむっている人の大半が、目を覚ます。",
     "たなにある食器類が、音を立てることがある。", "電線が少しゆれる。"),
    ("4", "4", 3.5, 4.5, 4.0, "#fef08a", "#713f12",
     "ほとんどの人がおどろく。歩いている人のほとんどが、ゆれを感じる。ねむっている人のほとんどが、目を覚ます。",
     "電灯などのつり下げた物は大きくゆれ、たなにある食器類は音を立てる。すわりの悪い置物が、たおれることがある。",
     "電線が大きくゆれる。自動車を運転していて、ゆれに気づく人がいる。"),
    ("5-", "5弱", 4.5, 5.0, 4.75, "#facc15", "#713f12",
     "大半の人が、こわいと感じ、物につかまりたいと感じる。",
     "電灯などのつり下げた物ははげしくゆれ、たなにある食器類や本だなの本が落ちることがある。すわりの悪い置物の大半がたおれる。固定していない家具が動くことがあり、不安定なものはたおれることがある。",
     "まれに窓ガラスがわれて落ちることがある。電柱がゆれるのがわかる。道路に被害が出ることがある。"),
    ("5+", "5強", 5.0, 5.5, 5.25, "#fb923c", "#431407",
     "大半の人が、物につかまらないと歩くことがむずかしいなど、行動にさしつかえを感じる。",
     "たなにある食器類や本だなの本で、落ちるものが多くなる。テレビが台から落ちることがある。固定していない家具がたおれることがある。",
     "窓ガラスがわれて落ちることがある。補強されていないブロックべいがくずれることがある。すえつけが不十分な自動販売機がたおれることがある。自動車の運転がむずかしくなり、止まる車もある。"),
    ("6-", "6弱", 5.5, 6.0, 5.75, "#ea580c", "#ffffff",
     "立っていることがむずかしくなる。",
     "固定していない家具の大半が動き、たおれるものもある。ドアが開かなくなることがある。",
     "かべのタイルや窓ガラスがこわれ、落ちることがある。"),
    ("6+", "6強", 6.0, 6.5, 6.25, "#dc2626", "#ffffff",
     "立っていることができず、はわないと動くことができない。ゆれにほんろうされ、動くこともできず、飛ばされることもある。",
     "固定していない家具のほとんどが動き、たおれるものが多くなる。",
     "かべのタイルや窓ガラスがこわれ、落ちる建物が多くなる。補強されていないブロックべいのほとんどがくずれる。"),
    ("7", "7", 6.5, None, 6.75, "#86198f", "#ffffff",
     "立っていることができず、はわないと動くことができない。ゆれにほんろうされ、動くこともできず、飛ばされることもある。",
     "固定していない家具のほとんどが動いたりたおれたりし、飛ぶこともある。",
     "かべのタイルや窓ガラスがこわれ、落ちる建物がさらに多くなる。補強されているブロックべいも、こわれるものがある。"),
]
SH_JS = [{"k": k, "n": n, "lo": lo, "hi": hi, "I": I, "col": col, "ink": ink, "man": man, "in": ins, "out": out}
         for k, n, lo, hi, I, col, ink, man, ins, out in SH]

# 建物：名前, 短い名前, 階数, 高さm（設定）, α（木造・鉄骨の階の割合）
BLD = [("木造2階建ての家", "2階建て", 2, 7.0, 1.0), ("鉄筋コンクリート5階建て", "5階建て", 5, 15.0, 0.0),
       ("鉄筋コンクリート14階建て", "14階建て", 14, 42.0, 0.0), ("鉄骨30階建てのビル", "30階建て", 30, 120.0, 1.0),
       ("鉄骨50階建てのビル", "50階建て", 50, 200.0, 1.0)]


def bperiod(h, al): return h * (0.02 + 0.01 * al)   # 昭和55年建設省告示第1793号 T = h(0.02+0.01α)


BLD_JS = [{"n": n, "s": s, "f": f, "h": h, "T": round(bperiod(h, al), 3)} for n, s, f, h, al in BLD]

# 長周期地震動階級（気象庁）：階級, Sva下限cm/s, 上限, 人の体感・行動, 室内の状況
LP = [(1, 5, 15, "室内にいたほとんどの人がゆれを感じる。おどろく人もいる。", "ブラインドなどつり下げた物が大きくゆれる。"),
      (2, 15, 50, "室内で大きなゆれを感じ、物につかまりたいと感じる。物につかまらないと歩くことがむずかしいなど、行動にさしつかえを感じる。",
       "キャスターつきの家具などがわずかに動く。たなにある食器類、本だなの本が落ちることがある。"),
      (3, 50, 100, "立っていることがむずかしくなる。", "キャスターつきの家具などが大きく動く。固定していない家具が動くことがあり、不安定なものはたおれることがある。"),
      (4, 100, None, "立っていることができず、はわないと動くことができない。ゆれにほんろうされる。",
       "キャスターつきの家具などが大きく動き、たおれるものがある。固定していない家具の大半が動き、たおれるものもある。")]


def g0(v): return f"{v:,.0f}"
def g1(v): return f"{v:.1f}" if v < 10 else f"{v:,.0f}"


def shindo_table():
    rows = ""
    for k, n, lo, hi, I, col, ink, man, ins, out in SH:
        rows += (f'<tr><td><b style="display:inline-block;min-width:2.6em;text-align:center;border-radius:8px;padding:2px 6px;background:{col};color:{ink}">{n}</b></td>'
                 f"<td>{man}</td><td>{ins}</td><td>{out}</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>震度</th><th>人の体感・行動</th><th>屋内のようす</th><th>屋外のようす</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def keisoku_table():
    rows = ""
    for k, n, lo, hi, I, *_ in SH:
        rng = f"{hi}未満" if lo is None else (f"{lo}以上" if hi is None else f"{lo}以上 {hi}未満")
        rows += (f"<tr><td><b>震度{n}</b></td><td>{rng}</td><td>{I}</td><td>約{g1(acc_gal(I, T_DEF))}ガル</td>"
                 f"<td>約{g1(acc_gal(I, T_DEF) / (2 * math.pi / T_DEF))}cm/秒</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>震度階級</th><th>計測震度（気象庁の表）</th><th>このページで使う代表の値（設定）</th>'
            f'<th>周期{T_DEF:g}秒のゆれの加速度（計算値）</th><th>同じく速さ（計算値）</th></tr></thead><tbody>{rows}</tbody></table></div>')


def period_table():
    rows = ""
    for lab, I in (("震度5弱の下限（4.5）", 4.5), ("震度5強の下限（5.0）", 5.0), ("震度6弱の下限（5.5）", 5.5), ("震度6強の下限（6.0）", 6.0), ("震度7の下限（6.5）", 6.5)):
        rows += f"<tr><td><b>{lab}</b></td>" + "".join(f"<td>約{g0(acc_gal(I, T))}ガル</td>" for T in (0.1, 0.3, 1.0, 2.0)) + "</tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>計測震度</th><th>周期0.1秒</th><th>周期0.3秒</th><th>周期1秒</th><th>周期2秒</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def bld_table():
    rows = "".join(f"<tr><td><b>{n}</b></td><td>{h:g}m</td><td>h×{0.02 + 0.01 * al:.2f}</td><td>約{bperiod(h, al):.2g}秒</td></tr>" for n, s, f, h, al in BLD)
    return ('<div class="tbl-scroll"><table><thead><tr><th>建物</th><th>高さ（設定）</th><th>計算式</th><th>ゆれやすい周期（固有周期）</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def lp_table():
    rows = ""
    for c, lo, hi, man, ins in LP:
        rng = f"{lo}cm/秒以上" if hi is None else f"{lo}cm/秒以上 {hi}cm/秒未満"
        rows += f"<tr><td><b>階級{c}</b></td><td>{rng}</td><td>{man}</td><td>{ins}</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>長周期地震動階級</th><th>ゆれの速さの指標（絶対速度応答スペクトル）</th><th>人の体感・行動</th><th>室内のようす</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


# 家具・小物の設定（JS と同じ値）：名前, はば cm, 高さ cm, すべりやすさ（まさつ係数）, 動き方
FUR = [("本だな", 30, 150, 0.5, "たおれる"), ("食器だな", 40, 160, 0.45, "たおれる"), ("細いラック", 12, 160, 0.4, "たおれる"),
       ("テーブル", 90, 70, 0.20, "すべる"), ("ローチェスト", 72, 60, 0.22, "すべる"), ("テレビ台", 42, 42, 0.18, "すべる"), ("キャスターつきワゴン", 42, 72, 0.03, "すべる")]


def fur_table():
    rows = ""
    for n, w, h, mu, how in FUR:
        ta = w / h
        lim = min(ta, mu) if how == "たおれる" else mu
        rows += (f"<tr><td><b>{n}</b></td><td>{w}cm × {h}cm</td><td>{mu}</td><td>{ta:.3g}</td>"
                 f"<td>重力の{lim:.3g}倍（約{g0(lim * G0 * 100)}ガル）で{'かたむき始める' if how == 'たおれる' else 'すべり始める'}</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>家具</th><th>おくゆき × 高さ（設定）</th><th>まさつ係数（設定）</th><th>おくゆき÷高さ</th><th>動き始める強さ（計算値）</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


A65_1, A65_01 = acc_gal(6.5, 1.0), acc_gal(6.5, 0.1)
A4_1 = acc_gal(4.0, 1.0)
LAMP_L = 0.25
LAMP_T = 2 * math.pi * math.sqrt(LAMP_L / G0)

FAQ = [
    ("震度とマグニチュードは、どうちがうのですか？",
     "震度は「ある場所でのゆれの強さ」、マグニチュードは「地震そのものの大きさ（規模）」です。気象庁は、電球にたとえて説明しています。電球そのものの明るさがマグニチュード、電球からはなれた場所の明るさが震度です。"
     "マグニチュードが大きくても、震源から遠ければ震度は小さくなります。マグニチュードが1大きくなると、地震のエネルギーは約32倍、2大きくなると約1,000倍になります。"),
    ("震度は、なぜ「5弱」「5強」のように分かれているのですか？",
     "日本の震度は、0、1、2、3、4、5弱、5強、6弱、6強、7の10段階です。震度計がはかった「計測震度」という数字から決まり、たとえば計測震度が4.5以上5.0未満なら震度5弱、5.0以上5.5未満なら震度5強です。"
     "震度5と6は起きることのはばが広いので、弱と強の2つに分けられています。"),
    ("震度7より上はないのですか？",
     "ありません。計測震度が6.5以上のゆれは、どれだけ強くても、すべて震度7です。このシミュレーターでは、震度7の代表として計測震度6.75（設定）のゆれを使っています。"),
    ("同じ震度なら、どの地震でも同じ被害になりますか？",
     "なりません。気象庁の解説表にも、「震度が同じでも、ゆれの大きさ、周期（1回ゆれるのにかかる時間）、続く時間、建物や地盤のようすで被害は変わる」と書かれています。"
     "このシミュレーターでも、ゆれの周期を変えると、同じ震度なのに家具の動き方が変わります。"),
    ("家具を固定すると、どのくらいちがいますか？",
     "東京消防庁の調査では、近年の地震でけがをした人の3〜5割が、屋内の家具類の転倒・落下・移動でけがをしていました。"
     "このシミュレーターで「家具を固定する」をオンにすると、本だな・食器だな・ラック・テレビがたおれたり落ちたりしなくなり、たなの中の物も落ちにくくなります。ただし本当の地震では、固定していても絶対に安全とはいえません。"),
    ("長周期地震動とは何ですか？",
     "大きな地震で生まれる、周期の長い、ゆっくりとした大きなゆれのことです。高いビルは、ゆれやすい周期（固有周期）が長いので、長周期地震動と「共振」して、長い時間、大きくゆれることがあります。"
     "気象庁は、高いビルの中でのゆれの大きさを、震度とは別の「長周期地震動階級」（1〜4）であらわしています。"),
    ("地震でゆれたら、まず何をすればよいですか？",
     "まず身の安全を守ります。気象庁は、家の中では「頭を保護し、じょうぶな机の下など安全な場所に避難する」「あわてて外に飛び出さない」「無理に火を消そうとしない」とよびかけています。"
     "シェイクアウト訓練の合い言葉は「まず低く、頭を守り、動かない」です。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "ゆれの強さ（加速度）は、気象庁の計測震度の式から計算しています。照明のゆれ（ふりこ）、家具のすべりや転倒は、かんたんな物理の式で計算しています。"
     "ただし、ゆれは「ひとつの周期の波が横に1方向だけ、数秒つづく」と単純にしていて、家具の重さやすべりやすさは、解説表に合うようにこのページで決めた設定（めやす）です。"
     "窓ガラスとドアは計算ではなく、解説表に合わせた表現です。本当の地震では、同じ震度でも結果は大きく変わります。"),
]
REL = [("jishin-ha", "🌊", "P波・S波と初期微動のシミュレーター"), ("jishin-live", "📡", "今日の地震・最新の地震情報ライブ"),
       ("jishin-chikyu-3d", "🌏", "世界の地震 3D（地球の中の震源）"), ("chikyu-yure", "🌐", "地球まるごと地震カウンター"),
       ("tsunami-kishi", "🌊", "津波はなぜ岸で高くなる？シミュレーター"), ("plate-ugoki", "🗾", "プレートの動きのシミュレーター"),
       ("furiko-jikken", "🎐", "振り子の実験シミュレーター"), ("hinan-crowd", "🚪", "群衆避難シミュレーター")]

QUIZ = [
    ("問1　「固定していない家具の大半が動き、たおれるものもある」のは、震度いくつ？",
     "<b>震度6弱</b>。震度6強では「ほとんどが動き、たおれるものが多くなる」、震度7では「ほとんどが動いたりたおれたりし、飛ぶこともある」と書かれています。"),
    ("問2　計測震度が5.2のとき、震度は？",
     "<b>震度5強</b>。計測震度が5.0以上5.5未満なら震度5強です。4.5以上5.0未満なら震度5弱です。"),
    ("問3　ゆっくり大きいゆれ（周期の長いゆれ）で大きくゆれやすいのは、低い建物と高いビルのどちら？",
     "<b>高いビル</b>。高いビルはゆれやすい周期が長いので、長い周期のゆれと共振します。②で周期を3〜6秒にすると、30階建て・50階建てだけが大きくゆれます。"),
    ("問4　地震でゆれを感じたとき、家の中でまずすることは？",
     "<b>頭を守って、じょうぶな机の下など安全な場所へ</b>。あわてて外に飛び出したり、無理に火を消そうとしたりしません（気象庁）。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ</h2>
<p>①では、震度をえらんで「▶ ゆらす」をおすと、約{3 + T_HOLD + 5:.0f}秒間のゆれを再現します（強いゆれは約{T_HOLD:.0f}秒）。部屋を横から見た絵で、ゆれは左右の1方向だけです。</p>
<ul>
<li><b>ゆれの強さ</b>：気象庁の計測震度の式（I ＝ 2 log a ＋ 0.94）を逆に使い、えらんだ震度になる加速度を計算しています。震度ごとの代表の計測震度は、階級のはばのまん中の値にしました（設定）。</li>
<li><b>つり下げ照明</b>：ひもの長さ{LAMP_L * 100:.0f}cm（設定）のふりことして計算しています。</li>
<li><b>食器・本</b>：ゆれの力が、物ごとに決めた「動き出す強さ」（設定）をこえるとすべり、たなのはしをこえると落ちます。固定していない家具は上の段ほど大きくゆれる（いちばん上で床の2.5倍・設定）として計算しています。</li>
<li><b>家具・テレビ・置物</b>：ゆれの力がまさつより大きいとすべり、「おくゆき÷高さ」より大きいと片方のあしがうき上がってガタガタゆれ、かたむきが大きくなるとたおれます。</li>
<li><b>窓ガラス・ドア</b>：計算ではなく、解説表の文に合わせた表現です。</li>
</ul>
<p>②では、ゆれの周期を変えて、高さのちがう5つの建物のゆれ方をくらべます。③では、①のゆれを地震計の波形として見られます。</p>

<h2>震度0〜7で起きること（気象庁の解説表より）</h2>
<p>気象庁の「震度階級関連解説表」のうち、「人の体感・行動」「屋内の状況」「屋外の状況」を、意味を変えないようにやさしい言葉で要約したものです。</p>
{shindo_table()}
<p>解説表では、「まれに」＝きわめて少ない、「大半」＝半分以上、「ほとんど」＝全部ではないが全部に近い、という意味で言葉を使い分けています。また、次のことに注意するよう書かれています。</p>
<ul>
<li>震度は、ふつう地面や低い建物の1階に置いた震度計の値です。高い建物の上の階では、地面よりゆれが強くなります。</li>
<li>震度が同じでも、ゆれの大きさ、周期、続く時間、建物や地盤のようすで、被害は変わります。</li>
<li>表に書かれているのは、その震度で比較的よく見られることです。もっと大きな被害になることも、小さな被害ですむこともあります。</li>
</ul>

<h2>家具を固定すると、どう変わる？</h2>
<p>東京消防庁の調査では、近年の地震でけがをした人の<b>3〜5割</b>が、屋内の家具類の転倒・落下・移動でけがをしていました。家具は、たおれるだけでなく、すべって動いたり、中の物が落ちたりします。</p>
<p>①の「家具を固定する」をオンにすると、背の高い家具をかべに金具でとめ、テレビをベルトでとめ、食器だなのとびらに開き止めをつけ、本だなに落下防止のバーをつけ、ワゴンのキャスターをロックした状態になります。震度6強でためすと、ちがいがよくわかります。</p>
<p>このシミュレーターでは、固定した家具は動かないことにしています。本当の地震では、金具がはずれたり、かべがこわれたりすることもあるので、「ねる場所や出入口の近くに、背の高い家具を置かない」ことも大切です。</p>

<h2>同じ震度でも、ゆれの周期でちがう</h2>
<p>周期とは、ゆれが1往復するのにかかる時間です。気象庁によると、周期1秒のゆれが同じ強さで数秒つづく場合、震度7（計測震度6.5以上）になるには<b>約600ガル以上</b>の加速度が必要です。周期0.1秒のゆれなら<b>2,700ガル以上</b>が必要です（ガルは加速度の単位で、1ガル＝1cm/秒²）。気象庁が公開している式を使ってこのページで計算すると、次のようになります（周期1秒で約{g0(A65_1)}ガル、0.1秒で約{g0(A65_01)}ガルとなり、気象庁の説明と合います）。</p>
{period_table()}
<p>つまり、ガタガタと速いゆれは、加速度が大きくても地面が動くはばは小さく、ゆっくりしたゆれは、加速度が小さくても地面が大きく動きます。①で周期を変えると、同じ震度でも、速いゆれでは物があまり動かず、ゆっくりしたゆれでは家具が大きくすべることがわかります。</p>
<p>つり下げ照明は、ひもの長さで決まる周期（このページの設定では約{LAMP_T:.1f}秒）に近いゆれのとき、いちばん大きくゆれます。これも共振です。本当の地震には、いろいろな周期のゆれがまざっています。</p>

<h2>高い建物と長周期地震動</h2>
<p>建物には、それぞれゆれやすい周期（固有周期）があります。地面のゆれの周期が建物の固有周期と同じになると、<b>共振</b>して建物が大きくゆれます。高いビルほど固有周期が長いので、周期の長い、ゆっくりしたゆれ（<b>長周期地震動</b>）と共振しやすくなります（気象庁）。</p>
<p>②の5つの建物の固有周期は、建物の設計で使われる式 T ＝ h ×（0.02 ＋ 0.01α）で計算しました（hは高さm、αは木造・鉄骨造の階の割合。昭和55年建設省告示第1793号）。高さはこのページの設定です。</p>
{bld_table()}
<p>長周期地震動は遠くまで伝わりやすく、震源から数百kmはなれた所でも、高いビルを大きく長くゆらすことがあります。2011年の東北地方太平洋沖地震（最大震度7）では、大阪市で地上の震度は3でしたが、内装材などがこわれるほど大きくゆれた高層ビルもありました（気象庁）。そこで気象庁は、高いビルの中のゆれを、震度とは別の<b>長周期地震動階級</b>であらわしています。</p>
{lp_table()}
<p>長周期地震動階級は、周期1.6秒から7.8秒までのゆれについて計算した「絶対速度応答スペクトル（減衰定数5%）」という値の最大値で決まります。②に出る階級は、「ひとつの周期のゆれがずっと続いた」と考えて計算しためやすです。</p>

<h2>地震計と計測震度、震度とマグニチュード</h2>
<p>昔は、人が体で感じたゆれから震度を決めていましたが、今は震度計が自動ではかっています。震度計は、ゆれの加速度を3つの方向（南北・東西・上下）で記録し、周期による影響を調整したうえで、その強さが合計0.3秒以上つづく値 a（ガル）を求め、<b>I ＝ 2 log a ＋ 0.94</b> という式で「計測震度」を計算します。計測震度から、次の表で震度階級が決まります。</p>
{keisoku_table()}
<p><b>震度</b>は「その場所でのゆれの強さ」、<b>マグニチュード</b>は「地震そのものの大きさ」です。気象庁は、電球そのものの明るさがマグニチュード、はなれた場所の明るさが震度、とたとえています。ひとつの地震にマグニチュードはひとつですが、震度は場所ごとにちがいます。マグニチュードが1大きくなると地震のエネルギーは約32倍、2大きくなると約1,000倍になります。</p>
<p>地震の波（P波・S波）の伝わり方は「<a href="../jishin-ha/">P波・S波と初期微動のシミュレーター</a>」で、いま起きている地震は「<a href="../jishin-live/">今日の地震・最新の地震情報ライブ</a>」で見られます。</p>

<h2>身を守る行動</h2>
<ul>
<li><b>まず低く、頭を守り、動かない</b>：シェイクアウト訓練の合い言葉です（日本シェイクアウト提唱会議）。</li>
<li><b>家の中では</b>：頭を保護し、じょうぶな机の下など安全な場所に避難する。あわてて外に飛び出さない。無理に火を消そうとしない（気象庁）。</li>
<li><b>大きな家具からはなれる</b>：家具の移動や落下物から身を守るため、頭を保護しながら大きな家具からはなれ、じょうぶな机の下などにかくれる（首相官邸）。</li>
<li><b>ゆれがおさまったら</b>：たおれた家具やガラスの破片に注意する。窓や戸を開けて出口を確保する（東京消防庁）。</li>
<li><b>高い階では</b>：ゆれが数分つづくことがあり、家具類が大きく動く危険がある（東京消防庁）。</li>
<li><b>ふだんのそなえ</b>：家具類の転倒・落下・移動防止対策をしておく（東京消防庁）。</li>
</ul>

<h2>たしかめクイズ</h2>
<div class="jy-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このページで使った値と設定（めやす）</h2>
<p>気象庁の式や表の値はそのまま使い、家具や小物の大きさ・すべりやすさは、解説表のようすに合うようにこのページで決めました。下の「動き始める強さ」は、設定から計算した値です。</p>
{fur_table()}
<ul>
<li>食器8こ・本5列・たなの上の箱1つには、それぞれ「動き出す強さ」（重力の0.055〜0.30倍）を設定しています。置物3つは「おくゆき÷高さ」が0.03・0.05・0.07、テレビは0.12（あしのおくゆき7.2cm・高さ60cm）の、たおれやすい形にしています。</li>
<li>ゆれは、はじめの1.5秒が小さなゆれ、そのあと約{T_HOLD:.0f}秒が強いゆれ、最後の3秒でおさまっていく形にしています（設定）。</li>
<li>はじめの周期は{T_DEF:g}秒（設定）。この周期では、震度4で約{g0(A4_1)}ガルです。</li>
<li>建物のゆれのおさまりやすさ（減衰定数）は5%にしています（気象庁の長周期地震動階級の計算と同じ値）。</li>
<li>「動いた家具」は、1cm以上すべったか、約3度以上かたむいたか、たおれた家具の数です（設定）。</li>
</ul>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>ゆれは、ひとつの周期の波が、横に1方向だけ動くものとしています。本当の地震は、いろいろな周期のゆれがまざり、前後・左右・上下に動きます。</li>
<li>計測震度は3方向のゆれを合わせて計算しますが、ここでは横1方向のゆれだけで同じ値になるとしています。</li>
<li>家具どうしがぶつかる動きや、ガタガタゆれながらすべる動きは計算していません。家具は「すべる」か「かたむく」のどちらかです。</li>
<li>固定した家具は動かず、とびらやバーでとめた物は落ちないことにしています。</li>
<li>窓ガラスのひびと、ドアのゆがみは、計算ではなく解説表に合わせた表現です。</li>
<li>建物は、いちばんゆれやすい1つのゆれ方だけを考えています。絵の高さやゆれはばは、見やすいように変えています（地面の何倍ゆれたか、の数字は計算値です）。</li>
<li>人がけがをするようすは、えがいていません。画面の人は、ゆれを感じたらすぐにテーブルの下にかくれます。落ちた物は、テーブルの下には入りこまないことにしています。</li>
</ul>

<h2>まとめ：震度を知って、そなえよう</h2>
<p>震度3では、家具はたおれません。震度5弱で物が落ち始め、震度6弱では固定していない家具の大半が動きます。けれども、家具を固定しておくだけで、部屋の中の危険は大きくへらせます。自分の部屋で「たおれてきそうな物」「落ちてきそうな物」がどこにあるか、家の人といっしょにたしかめてみましょう。</p>
"""

REFS = [
    "気象庁「気象庁震度階級関連解説表」https://www.jma.go.jp/jma/kishou/know/shindo/kaisetsu.html （人の体感・行動、屋内の状況、屋外の状況、使用にあたっての留意事項。平成21年3月31日から運用）",
    "気象庁「計測震度の算出方法」https://www.jma.go.jp/jma/kishou/know/jishin/kyoshin/kaisetsu/calc_sindo.html （I ＝ 2 log a ＋ 0.94、0.3秒の条件、フィルターの式、震度階級と計測震度の表）",
    "気象庁「震度と加速度」https://www.jma.go.jp/jma/kishou/know/jishin/kyoshin/kaisetsu/comp.html （周期1秒で震度7の下限は約600ガル以上、周期0.1秒では2,700ガル以上。最大加速度が大きくても震度が大きいとは限らない）",
    "気象庁「震度・マグニチュード・地震情報について（よくある質問）」https://www.jma.go.jp/jma/kishou/know/faq/faq27.html （震度とマグニチュードのちがい＝電球のたとえ、震度は10階級、マグニチュードが1大きいとエネルギー約32倍・2大きいと約1,000倍、2011年東北地方太平洋沖地震で震度7）",
    "気象庁「長周期地震動について」https://www.jma.go.jp/jma/kishou/know/jishin/choshuki/index.html ／「長周期地震動って何？」https://www.jma.go.jp/jma/kishou/know/jishin/choshuki/choshuki_eq1.html ／「長周期地震動の主な特徴」https://www.jma.go.jp/jma/kishou/know/jishin/choshuki/choshuki_eq2.html （共振、高いビルほど固有周期が長い、遠くまで伝わる、大阪市の高層ビルの例）",
    "気象庁「長周期地震動階級および長周期地震動階級関連解説表について」https://www.jma.go.jp/jma/kishou/know/jishin/ltpgm_explain/about_level.html （階級1〜4の絶対速度応答スペクトルの範囲、周期1.6〜7.8秒、減衰定数5%、人の体感・室内の状況）",
    "建設省告示第1793号（昭和55年11月27日）https://www.mlit.go.jp/notice/noticedata/pdf/201703/00006623.pdf （建築物の設計用一次固有周期 T ＝ h（0.02 ＋ 0.01α））",
    "気象庁「緊急地震速報を見聞きしたときは」https://www.jma.go.jp/jma/kishou/know/jishin/eew/koudou/koudou.html （家庭では、頭を保護し丈夫な机の下など安全な場所に避難、あわてて外に飛び出さない、無理に火を消そうとしない）",
    "首相官邸「地震では、どのような災害が起こるのか」https://www.kantei.go.jp/jp/headline/bousai/jishin.html （家具の移動や落下物から身を守るため、頭を保護しながら大きな家具から離れ、丈夫な机の下などに隠れる）",
    "東京消防庁「地震 その時10のポイント」https://www.tfd.metro.tokyo.lg.jp/lfe/bou_topic/jisin/point10.html （地震だ！まず身の安全、転倒・落下した家具類やガラスの破片に注意、窓や戸を開け出口を確保、高層階の注意点）",
    "東京消防庁「地震から命を守る家具転倒対策」https://www.tfd.metro.tokyo.lg.jp/lfe/bou_topic/kaguten/index.html （近年の地震では負傷者の3〜5割が家具類の転倒・落下・移動で負傷）／「家具類の転倒・落下・移動防止対策ハンドブック」https://www.tfd.metro.tokyo.lg.jp/learning/elib/kagutenhandbook.html",
    "日本シェイクアウト提唱会議「シェイクアウト訓練とは？」https://www.shakeout.jp/about/ （安全確保行動1-2-3「まず低く、頭を守り、動かない」）",
    "家具の転倒の計算は、四角い物体が角を中心にゆれる運動（ロッキング）の式を使っています：Housner, G. W. (1963) “The behavior of inverted pendulum structures during earthquakes”, Bulletin of the Seismological Society of America 53(2): 403–417.",
    "家具・小物の大きさ、まさつ係数、動き出す強さ、建物の高さ、ゆれの続く時間、震度ごとの代表の計測震度は、このページで決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.jy-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.jy-h:first-child{margin-top:0}
#jyWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #cbd5e1;background:#1e293b}
#jyRoom{display:block;width:100%;aspect-ratio:3/2;touch-action:pan-y}
#jyWarn{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:rgba(15,23,42,.62);padding:12px}
#jyWarn[hidden]{display:none}
#jyWarn div{background:#fff;border-radius:14px;padding:16px 16px 14px;max-width:340px;text-align:center;font-size:14px;line-height:1.75;color:#0f172a}
#jyWarn b{display:block;font-size:15.5px;margin-bottom:4px}
#jyWarn button{border:0;border-radius:999px;font:inherit;font-weight:800;font-size:14px;padding:11px 16px;margin:8px 3px 0;cursor:pointer;min-height:44px}
#jyWarn .a{background:#0f766e;color:#fff}#jyWarn .b{background:#e2e8f0;color:#0f172a}
.jy-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.jy-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.jy-ctrl .btn{width:auto;padding:11px 18px;min-height:44px}
.jy-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;align-items:center}
.jy-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 12px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;min-width:44px}
.jy-chips button.on{outline:3px solid #0f172a;outline-offset:1px}
.jy-chips.jy-p button.on{background:#ecfeff;border-color:#0e7490;color:#155e75;outline:0}
.jy-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px}
.jy-slider{margin-top:10px}
.jy-slider label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:14px;margin-bottom:4px}
.jy-slider label b{font-size:20px;color:#0e7490;font-variant-numeric:tabular-nums;white-space:nowrap}
.jy-slider input[type=range]{width:100%;height:34px;accent-color:#0e7490}
.jy-sw{display:inline-flex;align-items:center;gap:8px;border:1.5px solid var(--line);border-radius:999px;padding:8px 14px;font-size:13.5px;font-weight:800;cursor:pointer;min-height:44px;background:#fff;user-select:none}
.jy-sw input{width:18px;height:18px;accent-color:#0f766e}
.jy-sw:has(input:checked){background:#f0fdfa;border-color:#0f766e;color:#115e59}
.jy-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.jy-sum div{background:#f1f5f9;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.jy-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.jy-sum b{display:block;font-size:16.5px;color:#0f172a;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.jy-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.jy-sum.jy-sum3{grid-template-columns:repeat(3,minmax(0,1fr))}
.jy-note{font-size:13.5px;color:var(--ink);background:#f1f5f9;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7}
.jy-cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:10px}
.jy-cards div{background:#f8fafc;border:1px solid var(--line);border-radius:12px;padding:10px 12px;font-size:13px;line-height:1.7;min-width:0}
.jy-cards b{display:block;color:#0f172a;font-size:14px;margin-bottom:2px}
.jy-src{font-size:12px;color:var(--ink-2);margin:6px 0 0;line-height:1.6}
#jyRev{margin:10px 0 0;padding:0;list-style:none;display:grid;gap:6px}
#jyRev li{display:grid;grid-template-columns:auto 1fr;gap:8px;align-items:start;background:#fff1f2;border:1px solid #fecdd3;border-radius:12px;padding:9px 12px;font-size:13.5px;line-height:1.65}
#jyRev li.safe{background:#f0fdf4;border-color:#bbf7d0}
#jyRev li i{font-style:normal;font-weight:900;width:24px;height:24px;border-radius:50%;background:#e11d48;color:#fff;display:flex;align-items:center;justify-content:center;font-size:12.5px}
#jyRev li.safe i{background:#16a34a}
#jyRev li b{display:block}
#jyBld{display:block;width:100%;aspect-ratio:16/11;border-radius:14px;background:#dbeafe;touch-action:pan-y}
#jySeis{display:block;width:100%;aspect-ratio:16/9;border-radius:14px;background:#0f172a;touch-action:pan-y}
.jy-meter{display:flex;margin-top:12px;border-radius:10px;overflow:hidden;border:1px solid var(--line)}
.jy-meter span{flex:1;text-align:center;font-size:12px;font-weight:800;padding:6px 0 5px;line-height:1.25;min-width:0}
.jy-meter span small{display:block;font-size:9.5px;font-weight:700;opacity:.85}
.jy-meter span.on{box-shadow:inset 0 0 0 3px #0f172a}
.jy-steps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:6px}
.jy-steps div{border-radius:14px;padding:14px 10px;text-align:center;background:linear-gradient(160deg,#ecfdf5,#f0f9ff);border:1px solid #a7f3d0;min-width:0}
.jy-steps .e{font-size:34px;line-height:1.1;display:block}
.jy-steps b{display:block;font-size:16px;color:#065f46;margin:4px 0 2px}
.jy-steps span{font-size:12.5px;line-height:1.6;color:var(--ink);display:block}
.jy-list{margin:10px 0 0;padding-left:1.2em;font-size:14px;line-height:1.85}
.jy-end{background:linear-gradient(135deg,#ecfdf5,#eff6ff);border:1px solid #a7f3d0;border-radius:14px;padding:14px 16px;margin-top:12px;font-size:14px;line-height:1.8}
.jy-end b{color:#047857}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:600px}
.jy-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.jy-quiz summary{cursor:pointer;font-weight:700}
.jy-quiz p{margin:8px 0 2px}
@media (max-width:760px){.jy-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#jyRoom{aspect-ratio:5/4}#jyBld{aspect-ratio:4/5}#jySeis{aspect-ratio:1/1}.jy-cards{grid-template-columns:1fr}.jy-sum.jy-sum3{grid-template-columns:1fr}.jy-steps{grid-template-columns:1fr}.jy-steps div{display:grid;grid-template-columns:auto 1fr;text-align:left;column-gap:12px;align-items:center;padding:10px 12px}.jy-steps .e{grid-row:1/3}.jy-sum b{font-size:15px}.jy-ctrl .btn{padding:11px 14px}.jy-chips button{padding:8px 10px}.jy-meter span{font-size:11px}.jy-meter span small{font-size:8.5px}#jyWarn div{padding:11px 10px 10px;font-size:13px;line-height:1.6}#jyWarn button{font-size:13px;padding:9px 12px;margin:6px 2px 0;min-height:40px}.jy-slider label b{font-size:17px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="jy-h">① 震度をえらんで、部屋をゆらしてみる</h2>
    <div id="jyWrap">
      <canvas id="jyRoom" aria-label="横から見た部屋。震度に合わせて、つり下げ照明がゆれ、食器や本が落ち、家具が動いたりたおれたりします"></canvas>
      <div id="jyWarn"><div><b>⚠ 画面がゆれます</b>気分が悪くなったら、止めてください。<br><button type="button" class="a" id="jyGo">▶ ゆらしてみる</button><button type="button" class="b" id="jyGoCalm">ゆれをおさえて見る</button></div></div>
    </div>
    <div class="jy-chips" id="jyShindo" role="group" aria-label="震度"><span class="jy-lab">震度</span></div>
    <div class="jy-ctrl">
      <button class="btn btn-primary" id="jyPlay" type="button">▶ ゆらす</button>
      <button class="btn btn-ghost" id="jyReset" type="button">↩ 部屋をもとにもどす</button>
      <label class="jy-sw"><input type="checkbox" id="jyFix"><span>🔩 家具を固定する</span></label>
      <label class="jy-sw"><input type="checkbox" id="jyCalm"><span>🫧 ゆれをおさえる</span></label>
    </div>
    <div class="jy-slider">
      <label for="jyT"><span>⏱ ゆれの速さ（周期）</span><b id="jyTV"></b></label>
      <input type="range" id="jyT" min="0" max="100" step="1" value="70" aria-label="ゆれの周期">
    </div>
    <div class="jy-chips jy-p" id="jyTP"><span class="jy-lab">周期</span>
      <button type="button" data-t="0.3">ガタガタ速い 0.3秒</button><button type="button" data-t="1">ふつう 1秒</button><button type="button" data-t="2">ゆっくり大きい 2秒</button>
    </div>
    <div class="jy-sum">
      <div><span>落ちた食器・本</span><b id="rFall"></b><small id="rFallS"></small></div>
      <div><span>動いた家具</span><b id="rMove"></b><small id="rMoveS"></small></div>
      <div><span>たおれた家具</span><b id="rTop"></b><small id="rTopS"></small></div>
      <div><span>つり下げ照明</span><b id="rLamp"></b><small id="rLampS"></small></div>
    </div>
    <p class="jy-note" id="jyNote"></p>
    <ul id="jyRev" aria-live="polite"></ul>
    <div class="jy-cards">
      <div><b>🧍 人の体感・行動</b><span id="cMan"></span></div>
      <div><b>🏠 屋内のようす</b><span id="cIn"></span></div>
      <div><b>🌳 屋外のようす</b><span id="cOut"></span></div>
    </div>
    <p class="jy-src">「周期」は、1回ゆれるのにかかる時間です。上の3つは、気象庁「震度階級関連解説表」をやさしい言葉で要約したものです。同じ震度でも、ゆれの周期や続く時間、建物や地盤のようすで結果は変わります。</p>

    <h2 class="jy-h">② ゆれの速さと建物：高いビルは「ゆっくり大きいゆれ」に弱い？</h2>
    <canvas id="jyBld" aria-label="高さのちがう5つの建物が、地面のゆれの周期によってちがうゆれ方をするようす"></canvas>
    <div class="jy-slider">
      <label for="jyBT"><span>⏱ 地面のゆれの周期</span><b id="jyBTV"></b></label>
      <input type="range" id="jyBT" min="0" max="100" step="1" value="78" aria-label="地面のゆれの周期">
    </div>
    <div class="jy-chips jy-p" id="jyBP"><span class="jy-lab">周期</span>
      <button type="button" data-t="0.2">ガタガタ 0.2秒</button><button type="button" data-t="0.8">0.8秒</button><button type="button" data-t="3.6">ゆっくり 3.6秒</button><button type="button" data-t="6">とてもゆっくり 6秒</button>
    </div>
    <div class="jy-chips jy-p" id="jyBS"><span class="jy-lab">地面の震度</span>
      <button type="button" data-s="2">2</button><button type="button" data-s="3">3</button><button type="button" data-s="4">4</button><button type="button" data-s="5-">5弱</button>
      <button type="button" id="jyBPlay" style="margin-left:auto">⏸ 止める</button>
    </div>
    <div class="jy-sum jy-sum3">
      <div><span>いちばんゆれている建物</span><b id="bTop"></b><small id="bTopS"></small></div>
      <div><span>地面の動き</span><b id="bG"></b><small id="bGS"></small></div>
      <div><span>長周期地震動階級（めやす）</span><b id="bLP"></b><small id="bLPS"></small></div>
    </div>
    <p class="jy-note" id="jyBNote"></p>
    <p class="jy-src">建物のゆれやすい周期は T＝h×（0.02＋0.01α）で計算（高さは設定）。絵の高さとゆれはばは見やすく変えています。「地面の何倍」は計算値です。階級は、この周期のゆれがずっと続いたと考えためやすです。</p>

    <h2 class="jy-h">③ 地震計の波形と、計測震度</h2>
    <canvas id="jySeis" aria-label="地震計の波形と、震度ごとの加速度の棒グラフ"></canvas>
    <div class="jy-meter" id="jyMeter" aria-label="計測震度と震度階級の対応"></div>
    <div class="jy-sum jy-sum3">
      <div><span>このゆれの加速度（最大）</span><b id="sA"></b><small id="sAs"></small></div>
      <div><span>地面の速さ（最大）</span><b id="sV"></b><small>計算値</small></div>
      <div><span>地面が動くはば（片側）</span><b id="sD"></b><small>計算値</small></div>
    </div>
    <p class="jy-src">①でえらんだ震度と周期のゆれを、地震計の記録として表示しています。加速度は、気象庁の計測震度の式 I＝2 log a＋0.94 と、周期を調整するフィルターの式から計算しています（ひとつの周期のゆれが数秒つづく場合）。</p>

    <h2 class="jy-h">④ 身を守る行動「まず低く、頭を守り、動かない」</h2>
    <div class="jy-steps">
      <div><span class="e">🧎</span><b>① まず低く</b><span>しゃがんで、体を低くします。</span></div>
      <div><span class="e">🙆</span><b>② 頭を守り</b><span>じょうぶな机の下に入るか、うでやカバンで頭を守ります。</span></div>
      <div><span class="e">🪑</span><b>③ 動かない</b><span>机のあしを持ち、ゆれがおさまるまで待ちます。</span></div>
    </div>
    <ul class="jy-list">
      <li>あわてて外に飛び出さない。無理に火を消そうとしない（気象庁）。</li>
      <li>大きな家具、窓ガラス、つり下げた照明の下からはなれる（首相官邸）。</li>
      <li>ゆれがおさまったら、たおれた家具やガラスの破片に注意し、窓や戸を開けて出口を確保する（東京消防庁）。</li>
    </ul>

    <div class="jy-end" id="jyEnd"></div>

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
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

  // ---------- 定数（出どころは記事の「参考にした資料」） ----------
  const G = 9.80665, PI2 = Math.PI * 2, HP = Math.PI / 2;
  const SH = __SH__, BLD = __BLD__, ZETA = __ZETA__;
  // 気象庁の計測震度：フィルター（ローカット×ハイカット×周期の効果）と I = 2 log a + 0.94
  const FL = f => Math.sqrt(1 - Math.exp(-Math.pow(f / 0.5, 3)));
  const FH = f => { const y = f / 10, q = y * y; return 1 / Math.sqrt(1 + 0.694 * q + 0.241 * q * q + 0.0557 * q * q * q + 0.009664 * Math.pow(q, 4) + 0.00134 * Math.pow(q, 5) + 0.000155 * Math.pow(q, 6)); };
  const gain = f => FL(f) * FH(f) * Math.sqrt(1 / f);
  const accGal = (I, T) => Math.pow(10, (I - 0.94) / 2) / gain(1 / T);
  const KEYS = SH.map(s => s.k);
  const shIndex = v => { const i = KEYS.indexOf(String(v).replace('弱', '-').replace('強', '+')); return i < 0 ? 6 : i; };

  const RW = 5.2, RH = 2.4;                     // 部屋のはば・天井の高さ m（設定）
  const T_PRE = 1.5, T_FULL = 3, T_DEC = __TDEC__, T_STOP = T_DEC + 3, T_END = T_STOP + 2, DT = 1 / 240, KIN = .8, SWAY = 1.5;   // SWAY：固定していない家具は上の段ほど大きくゆれる（いちばん上で床の2.5倍・設定）
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const st = { si: 6, fix: false, T: __TDEF__, calm: !!(MQ && MQ.matches), run: false, t: 0, done: false, review: false, bT: 3.6, bSi: 3, bPlay: !(MQ && MQ.matches), bPh: 0 };
  let TT = 0;

  // ---------- 地面のゆれ ----------
  let GA = 0, GW = 1;
  function setGround() { GA = accGal(SH[st.si].I, st.T) / 100; GW = PI2 / st.T; }
  const env = t => t < T_PRE ? 0 : t < T_FULL ? sm((t - T_PRE) / (T_FULL - T_PRE)) : t < T_DEC ? 1 : t < T_STOP ? 1 - sm((t - T_DEC) / (T_STOP - T_DEC)) : 0;
  function ground(t) {
    let a = GA * env(t) * Math.sin(GW * (t - T_PRE)), x = -a / (GW * GW);
    if (t < T_FULL) { const p = .06 * GA * Math.sin(Math.PI * t / T_FULL), wp = GW * 3, s = Math.sin(wp * t); a += p * s; x -= p * s / (wp * wp); }   // はじめの小さなゆれ
    return { a, x };
  }

  // ---------- 部屋の中のもの ----------
  let B = {}, FUR = [], ORN = [], ITEMS = [], DUST = [], SHARDS = [], HIST = [], lamp, pic, wire, cur, person, glass, door, tv, tvb;
  function build() {
    const fx = st.fix;
    const blk = o => Object.assign({ x: 0, vx: 0, th: 0, om: 0, top: false, ax: 0, maxX: 0, maxTh: 0, fixed: false, wall: null, y0: 0, parent: null, lx: 0 }, o);
    B = {
      shelf: blk({ id: 'shelf', n: '本だな', layer: 'f', x0: 0, w: .30, h: 1.5, mu: .5, wall: 'L', open: 1, fixed: fx }),
      cab: blk({ id: 'cab', n: '食器だな', layer: 'f', x0: RW - .40, w: .40, h: 1.6, mu: .45, wall: 'R', open: -1, fixed: fx }),
      table: blk({ id: 'table', n: 'テーブル', layer: 'f', x0: 2.1, w: .9, h: .7, mu: .20, min: -.5, max: .15 }),
      chest: blk({ id: 'chest', n: 'ローチェスト', layer: 'b', x0: .42, w: .72, h: .6, mu: .22, fixed: fx }),
      tvst: blk({ id: 'tvst', n: 'テレビ台', layer: 'b', x0: 1.42, w: .42, h: .42, mu: .18, fixed: fx }),
      rack: blk({ id: 'rack', n: '細いラック', layer: 'b', x0: 2.86, w: .12, h: 1.6, mu: .4, fixed: fx }),
      wagon: blk({ id: 'wagon', n: 'ワゴン', layer: 'b', x0: 4.05, w: .42, h: .72, mu: fx ? .5 : .03 }),
    };
    FUR = Object.values(B);
    for (const b of FUR) { if (b.min == null) b.min = b.wall === 'L' ? 0 : -b.x0; if (b.max == null) b.max = b.wall === 'R' ? 0 : RW - b.w - b.x0; }
    // 置物（すわりの悪い物）：はば＝高さ×「おくゆき÷高さ」
    ORN = [
      blk({ kind: 'photo', n: '写真立て', layer: 'b', parent: B.chest, lx: .10, h: .20, w: .20 * .03, vw: .15, mu: .9, fixed: fx }),
      blk({ kind: 'doll', n: '人形', layer: 'b', parent: B.chest, lx: .36, h: .24, w: .24 * .05, vw: .10, mu: .9, fixed: fx }),
      blk({ kind: 'vase', n: '花びん', layer: 'b', parent: B.chest, lx: .58, h: .26, w: .26 * .07, vw: .10, mu: .9, fixed: fx }),
    ];
    for (const o of ORN) o.y0 = o.parent.h;
    const it = o => Object.assign({ u: 0, v: 0, st: 0, wx: 0, wy: 0, vx: 0, vy: 0, rot: 0, vr: 0, broken: false, lock: fx, bi: false }, o);
    ITEMS = [];
    // 食器だな（おくゆき45cm）：手前と奥に1つずつ × 4段。c＝動き出す強さ（重力の何倍か・設定）
    const D = [[1.28, .32, .07, .12, .07, 'glass'], [1.28, .04, .16, .08, .17, 'cups'], [1.06, .22, .17, .07, .09, 'plates'], [1.06, .02, .16, .09, .21, 'bowl'],
      [.84, .30, .09, .09, .10, 'cup'], [.84, .03, .18, .07, .25, 'plates'], [.62, .23, .16, .09, .12, 'bowl'], [.62, .02, .17, .13, .30, 'pot']];
    D.forEach((d, i) => ITEMS.push(it({ host: B.cab, kind: 'dish', lv: d[0], ix: d[1], w: d[2], h: d[3], c: d[4], shape: d[5], edge: B.cab.w - d[1] - d[2] / 2, i })));
    // 本だな（おくゆき30cm）：5段＋上に箱
    const BK = [[.04, .25, .20], [.33, .23, .16], [.62, .24, .12], [.91, .22, .09], [1.20, .24, .055]];
    BK.forEach((d, i) => ITEMS.push(it({ host: B.shelf, kind: 'book', lv: d[0], ix: .09, w: .20, h: d[1], c: d[2], edge: .30 - .09 - .10, i })));
    ITEMS.push(it({ host: B.shelf, kind: 'box', lv: 1.5, ix: .03, w: .24, h: .18, c: .10, edge: .30 - .03 - .12, i: 0 }));
    // テレビ：あしの小さいうす型（あしのおくゆき7.2cm・高さ60cm＝設定）。台の上でかたむいて、たおれると台から落ちる
    tvb = blk({ kind: 'tvb', n: 'テレビ', layer: 'b', parent: B.tvst, lx: .17, h: .6, w: .6 * .12, mu: .9, fixed: fx, y0: B.tvst.h });
    tv = it({ host: B.tvst, kind: 'tv', lv: .42, ix: .12, w: .22, h: .6, c: 9, edge: 9, i: 0 });
    ITEMS.push(tv);
    lamp = { x: 2.55, L: __LAMP__, th: 0, om: 0, z: .05, max: 0 };
    pic = { th: 0, om: 0, L: .16, z: .08 }; wire = { th: 0, om: 0, L: .30, z: .04, max: 0 }; cur = { th: 0, om: 0, L: .7, z: .3 };
    person = { k: 0, say: '', sayT: 0 }; glass = { lv: 0 }; door = 0; DUST = []; SHARDS = []; HIST = [];
    st.t = 0; st.done = false; st.review = false; st.run = false; setGround();
  }

  function stepBlock(b, abase, dt) {
    if (b.fixed || b.top) { b.ax = 0; return; }
    const f = -abase, bb = b.w / 2, hh = b.h / 2, ta = bb / hh;
    if (b.th === 0 && b.om === 0) {
      if (b.vx === 0 && b.mu >= ta && Math.abs(f) > ta * G) {          // かたむき始める（ロッキング）
        const d = Math.sign(f);
        if (!(b.wall === 'L' && d < 0) && !(b.wall === 'R' && d > 0)) { b.th = d * 1e-6; b.om = d * 1e-4; }
        b.ax = 0; return;
      }
      let a = 0;
      if (b.vx !== 0) a = f - Math.sign(b.vx) * b.mu * KIN * G;
      else if (Math.abs(f) > b.mu * G) a = f - Math.sign(f) * b.mu * G;   // すべり始める
      const v0 = b.vx; b.vx += a * dt;
      if (v0 !== 0 && b.vx * v0 < 0) b.vx = 0;
      b.x += b.vx * dt;
      if (b.x < b.min) { b.x = b.min; b.vx = 0; } else if (b.x > b.max) { b.x = b.max; b.vx = 0; }
      b.ax = (b.vx - v0) / dt; b.maxX = Math.max(b.maxX, Math.abs(b.x));
      return;
    }
    const R = Math.hypot(bb, hh), al = Math.atan2(bb, hh), p2 = 3 * G / (4 * R), s0 = b.th > 0 ? 1 : -1;
    const acc = s0 > 0 ? p2 * (-Math.sin(al - b.th) + f / G * Math.cos(al - b.th)) : p2 * (Math.sin(al + b.th) + f / G * Math.cos(al + b.th));
    b.om += acc * dt; b.th += b.om * dt; b.ax = 0;
    if (Math.abs(b.th) >= HP) { b.th = s0 * HP; b.om = 0; b.top = true; b.maxTh = HP; puff(b); return; }
    if (b.th * s0 <= 0) {                                               // 床にもどった：はね返りでいきおいがへる
      b.om *= Math.max(0, 1 - 1.5 * Math.pow(Math.sin(al), 2));
      if ((b.wall === 'L' && b.om < 0) || (b.wall === 'R' && b.om > 0) || Math.abs(b.om) < .03) { b.th = 0; b.om = 0; }
      else b.th = Math.sign(b.om) * 1e-6;
    }
    b.maxTh = Math.max(b.maxTh, Math.abs(b.th));
  }
  function hostPt(h, lx, ly) {     // 家具の中の点 → 部屋の中の位置
    const px = h.x0 + h.x + (h.th > 0 ? h.w : 0), dx = lx - (h.th > 0 ? h.w : 0), c = Math.cos(h.th), s = Math.sin(h.th);
    return [px + dx * c + ly * s, -dx * s + ly * c];
  }
  const itemLx = it => it.bi || it.host.open > 0 ? it.ix + it.u + it.w / 2 : it.host.w - (it.ix + it.u) - it.w / 2;
  function release(it) {
    const h = it.host, dir = it.bi ? 1 : h.open, p = hostPt(h, itemLx(it), it.lv + it.h / 2);
    it.st = 1; it.wx = p[0]; it.wy = p[1]; it.vx = dir * it.v + h.vx + (h.top ? dir * .6 : 0) + h.om * it.lv * Math.cos(h.th); it.vy = 0; it.rot = h.th;
    it.vr = (it.kind === 'tv' ? Math.sign(it.u || 1) : dir) * (it.kind === 'dish' ? 5 : 3.2);
  }
  function stepItem(it, ag, dt) {
    const h = it.host;
    if (it.st === 0) {
      if (it.lock || it.kind === 'tv') return;
      if (h.top || Math.abs(h.th) > .7) { release(it); return; }
      const dir = it.bi ? 1 : h.open, F = dir * (-(ag * (1 + SWAY * it.lv / h.h) + h.ax) + G * Math.sin(h.th)), N = it.c * G * Math.cos(h.th);
      let a;
      if (it.v === 0) { if (Math.abs(F) <= N) return; a = F - Math.sign(F) * N; if (!it.bi && it.u <= 0 && a < 0) return; }
      else a = F - Math.sign(it.v) * N * KIN;
      const v0 = it.v; it.v += a * dt; if (v0 !== 0 && it.v * v0 < 0) it.v = 0;
      it.u += it.v * dt;
      if (!it.bi && it.u < 0) { it.u = 0; it.v = 0; }
      if (it.u > it.edge || (it.bi && it.u < -it.edge2)) release(it);
    } else if (it.st === 1) {
      it.vx += -ag * dt; it.vy -= G * dt; it.wx += it.vx * dt; it.wy += it.vy * dt; it.rot += it.vr * dt;
      if (it.wx < it.h / 2) { it.wx = it.h / 2; it.vx = 0; } else if (it.wx > RW - it.h / 2) { it.wx = RW - it.h / 2; it.vx = 0; }
      // テーブルの下（人がかくれる所）には入りこまないことにしている（単純化）
      if (h === B.cab) { const lim = B.table.x0 + B.table.x + B.table.w + .2; if (it.wx < lim) { it.wx = lim; it.vx = 0; } } else if (h === B.shelf) { const lim = B.table.x0 + B.table.x - .2; if (it.wx > lim) { it.wx = lim; it.vx = 0; } }
      const lying = it.kind === 'book' || it.kind === 'tv', rest = (lying ? it.w : it.h) / 2;
      if (it.wy <= rest) {
        it.wy = rest; it.st = 2; it.vx = it.vy = it.vr = 0;
        it.rot = lying ? (Math.sin(it.rot) >= 0 ? HP : -HP) : 0;
        if (it.kind === 'dish') it.broken = true;
        dust(it.wx, .03, h.layer, 3);
      }
    }
  }
  function pend(p, a, dt) { const w0 = Math.sqrt(G / p.L); p.om += (-(G / p.L) * Math.sin(p.th) - (a / p.L) * Math.cos(p.th) - 2 * p.z * w0 * p.om) * dt; p.th += p.om * dt; if (Math.abs(p.th) > 1.3) { p.th = Math.sign(p.th) * 1.3; p.om *= -.3; } }
  function dust(x, y, layer, n) { if (st.calm) n = Math.ceil(n / 2); for (let i = 0; i < n && DUST.length < 90; i++) DUST.push({ x: x + (Math.random() - .5) * .3, y: y + Math.random() * .08, vx: (Math.random() - .5) * .7, vy: .15 + Math.random() * .45, r: .05 + Math.random() * .08, life: 1, layer }); }
  function puff(b) { if (b.parent) return; const x0 = b.x0 + b.x, d = b.th > 0 ? 1 : -1; for (let i = 0; i < 5; i++) dust(x0 + (d > 0 ? b.w : 0) + d * b.h * (i + .5) / 5, .05, b.layer, 3); }
  function collide() {             // 奥のかべぎわの家具どうしは、ぶつかったら止まる
    const L = [B.chest, B.tvst, B.rack, B.wagon].filter(b => !b.top);
    for (let i = 0; i < L.length - 1; i++) {
      const a = L[i], b = L[i + 1], ov = (a.x0 + a.x + a.w) - (b.x0 + b.x);
      if (ov > 0) { const ma = a.fixed || a.th !== 0 ? 0 : 1, mb = b.fixed || b.th !== 0 ? 0 : 1, m = ma + mb || 1; a.x -= ov * ma / m; b.x += ov * mb / m; a.vx = b.vx = 0; }
    }
  }
  let histAcc = 0;
  function step(dt) {
    const g = ground(st.t), a = g.a;
    for (const b of FUR) stepBlock(b, a, dt);
    collide();
    for (const o of ORN) stepBlock(o, a + o.parent.ax, dt);
    stepBlock(tvb, a + B.tvst.ax, dt);
    if (tvb.top && tv.st === 0) { const d = Math.sign(tvb.th); tv.st = 1; tv.wx = B.tvst.x0 + B.tvst.x + tvb.lx + d * .3; tv.wy = B.tvst.h + .12; tv.vx = d * 1.1; tv.vy = 0; tv.rot = d * HP; tv.vr = d * 1.5; }
    for (const it of ITEMS) stepItem(it, a, dt);
    pend(lamp, a, dt); pend(pic, a, dt); pend(wire, a, dt); pend(cur, a, dt);
    lamp.max = Math.max(lamp.max, Math.abs(lamp.th)); wire.max = Math.max(wire.max, Math.abs(wire.th));
    // 人：ゆれを感じたら、すぐテーブルの下へ（震度3以上）
    if (st.si >= 3 && st.t > T_PRE * .5) person.k = Math.min(1, person.k + dt / .8);
    // 窓ガラスとドアは、解説表に合わせた表現（計算ではない）
    const gl = st.si >= 8 ? 3 : st.si === 7 ? 2 : st.si === 6 ? 1 : 0;
    const g0 = glass.lv; glass.lv = Math.max(glass.lv, gl * sm((st.t - 5) / 3));
    if (g0 < 2.6 && glass.lv >= 2.6 && !st.fix) for (let i = 0; i < 9; i++) SHARDS.push({ x: .55 + Math.random() * .8, y: 1.0 + Math.random() * .7, vy: 0, r: Math.random() * 6, s: .03 + Math.random() * .04, rest: false });
    for (const s of SHARDS) if (!s.rest) { s.vy -= G * dt; s.y += s.vy * dt; s.r += 5 * dt; if (s.y <= .02) { s.y = .02; s.rest = true; } }
    if (st.si >= 7) door = Math.max(door, sm((st.t - 7) / 2));
    for (const d of DUST) { d.x += d.vx * dt; d.y += d.vy * dt; d.vy *= 1 - dt * 1.2; d.life -= dt * .7; }
    if (DUST.length && DUST[0].life <= 0) DUST = DUST.filter(d => d.life > 0);
    histAcc += dt; if (histAcc >= 1 / 60) { histAcc = 0; HIST.push(st.t, a); }
    st.t += dt;
  }
  function finish() { st.run = false; st.done = true; st.review = true; lastKey = ''; }
  function advance(sec) { const n = Math.max(1, Math.round(sec / DT)); for (let i = 0; i < n && st.t < T_END; i++) step(DT); if (st.t >= T_END - 1e-9 && !st.done) finish(); }

  function lampWord(d) { return d < 1 ? 'ほとんどゆれない' : d < 4 ? 'わずかにゆれる' : d < 12 ? '少しゆれる' : d < 35 ? '大きくゆれる' : 'はげしくゆれる'; }
  function res() {
    const S = SH[st.si], moved = FUR.filter(b => b.top || b.maxX > .01 || b.maxTh > .052), top = FUR.filter(b => b.top);
    const dishes = ITEMS.filter(i => i.kind === 'dish'), books = ITEMS.filter(i => i.kind === 'book' || i.kind === 'box');
    const fd = dishes.filter(i => i.st > 0).length, fb = books.filter(i => i.st > 0).length, lv = Math.round(glass.lv);
    return {
      shindo: S.n, I: S.I, period: st.T, fix: st.fix, time: +st.t.toFixed(2), done: st.done,
      accGal: +(GA * 100).toFixed(1), velCms: +(GA / GW * 100).toFixed(1), dispCm: +(GA / GW / GW * 100).toFixed(2),
      fallen: fd + fb, fallenDishes: fd, dishes: dishes.length, fallenBooks: fb, books: books.length, tvFallen: tv.st > 0,
      ornamentsDown: ORN.filter(o => o.top).length, ornaments: ORN.length,
      moved: moved.length, movedNames: moved.map(b => b.n), toppled: top.length, toppledNames: top.map(b => b.n), furniture: FUR.length,
      lampMaxDeg: +(lamp.max * 180 / Math.PI).toFixed(1), lampWord: lampWord(lamp.max * 180 / Math.PI), wireMaxDeg: +(wire.max * 180 / Math.PI).toFixed(1),
      glass: ['ok', 'smallCrack', 'crack', st.fix ? 'crackHeldByFilm' : 'broken'][lv], doorStuck: door > .5, personHid: person.k > .5, personHurt: false,
    };
  }
  function dangers() {
    const r = res(), L = [], bad = (x, y, l, t, d) => L.push({ x, y, l, kind: 'bad', t, d });
    if (r.lampMaxDeg >= 12) bad(lamp.x, 2.05, 'f', 'つり下げ照明の下', `照明が最大で約${Math.round(r.lampMaxDeg)}度ゆれました。つり下げた物の下からは、はなれます。`);
    const sb = ITEMS.filter(i => i.host === B.shelf && i.st > 0).length;
    if (B.shelf.top) bad(1.0, .25, 'f', '本だなの前', '本だながたおれました。背の高い家具がたおれてくる向きは、とても危険です。');
    else if (sb) bad(.55, .45, 'f', '本だなの前', `本や箱が${sb}つ落ちました。高い所に重い物を置かないことも大切です。`);
    const sd = ITEMS.filter(i => i.host === B.cab && i.st > 0).length;
    if (B.cab.top) bad(RW - 1.1, .25, 'f', '食器だなの前', '食器だながたおれ、食器がわれました。ゆれがおさまったら、破片をふまないように注意します。');
    else if (sd) bad(RW - .75, .4, 'f', '食器だなの前', `食器が${sd}こ落ちてわれました。ゆれがおさまったら、破片をふまないように注意します。`);
    if (r.tvFallen) bad(tv.wx, .2, 'b', 'テレビのまわり', 'テレビが台から落ちました。');
    if (B.rack.top) bad(B.rack.x0 + B.rack.x + (B.rack.th > 0 ? .9 : -.8), .2, 'b', '細いラックのそば', '細くて背の高い家具は、たおれやすい家具です。');
    if (B.wagon.maxX > .01) bad(B.wagon.x0 + B.wagon.x + .21, .4, 'b', 'キャスターつきワゴン', `${st.fix ? 'ロックしたワゴンも、強いゆれですべって' : 'ロックしていないワゴンが'}、最大で約${Math.max(1, Math.round(B.wagon.maxX * 100))}cm動きました。`);
    if (r.ornamentsDown) bad(B.chest.x0 + B.chest.x + .36, .75, 'b', 'たなの上の置物', `置物が${r.ornamentsDown}つたおれました。`);
    if (glass.lv >= .6) bad(.95, 1.5, 'b', '窓の近く', glass.lv >= 2.6 ? (st.fix ? '窓ガラスにひびが入りました。飛散防止フィルムで、破片は飛びちっていません。' : '窓ガラスがわれて落ちました。窓のそばからは、はなれます。') : '窓ガラスにひびが入りました（解説表に合わせた表現）。窓のそばからは、はなれます。');
    if (door > .5) bad(3.65, 1.0, 'b', 'ドア', 'わくがゆがんで、ドアが開かなくなることがあります。ゆれがおさまったら、戸を開けて出口を確保します。');
    if (person.k > .5) L.push({ x: B.table.x0 + B.table.x + .45, y: .32, l: 'f', kind: 'safe', t: 'テーブルの下', d: '落ちてくる物から頭を守れる場所。テーブルのあしを持って、ゆれがおさまるまで動きません。' });
    return L;
  }

  // ---------- キャンバス ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x, d];
  }
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  function rr(c, x, y, w, h, r) { c.beginPath(); c.roundRect ? c.roundRect(x, y, w, h, r) : c.rect(x, y, w, h); }
  function pill(c, W, Hh, text, x, y, align, col, size, bg) {
    size = size || 12; c.font = `700 ${size}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 14, hh = size + 10;
    const x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 3, Math.max(3, W - w - 3)), y0 = clamp(y - hh / 2, 3, Hh - hh - 3);
    c.fillStyle = bg || 'rgba(15,23,42,.78)'; rr(c, x0, y0, w, hh, hh / 2); c.fill();
    c.fillStyle = col || '#f8fafc'; c.textAlign = 'left'; c.fillText(text, x0 + 7, y0 + hh / 2 + .5);
    return { x: x0, y: y0, w, h: hh };
  }
  const R4 = (c, x, y, w, h) => c.fillRect(x, y, w, h);

  // ---------- 部屋の絵（メートル単位・上がプラス） ----------
  function drawItem(c, it) {
    const w = it.w, h = it.h;
    if (it.st === 2 && it.broken) {
      c.fillStyle = '#f8fafc'; c.strokeStyle = '#94a3b8'; c.lineWidth = .006;
      for (let i = 0; i < 4; i++) { const x = (i - 1.5) * w * .5 + ((it.i * 7 + i * 3) % 5 - 2) * .012, r = w * (.16 + ((i + it.i) % 2) * .07); c.beginPath(); c.moveTo(x - r, -h / 2); c.lineTo(x + r * .2, -h / 2 + r * 1.1); c.lineTo(x + r, -h / 2); c.closePath(); c.fill(); c.stroke(); }
      return;
    }
    c.lineWidth = .006; c.strokeStyle = 'rgba(51,65,85,.55)';
    if (it.kind === 'dish') {
      const s = it.shape;
      if (s === 'plates') { for (let i = 0; i < 3; i++) { c.fillStyle = i % 2 ? '#e0f2fe' : '#ffffff'; rr(c, -w / 2 + i * .008, -h / 2 + i * h / 3, w - i * .016, h / 3 * .82, .008); c.fill(); c.stroke(); } }
      else if (s === 'glass') { c.fillStyle = 'rgba(186,230,253,.85)'; rr(c, -w / 2, -h / 2, w, h, .008); c.fill(); c.stroke(); }
      else if (s === 'pot') { c.fillStyle = '#fca5a5'; c.beginPath(); c.ellipse(0, -h * .05, w / 2, h * .45, 0, 0, 6.3); c.fill(); c.stroke(); c.fillStyle = '#b91c1c'; R4(c, -.015, h * .38, .03, h * .12); }
      else if (s === 'bowl') { c.fillStyle = '#bfdbfe'; c.beginPath(); c.moveTo(-w / 2, h / 2); c.quadraticCurveTo(-w / 2, -h / 2, 0, -h / 2); c.quadraticCurveTo(w / 2, -h / 2, w / 2, h / 2); c.closePath(); c.fill(); c.stroke(); }
      else { const n = s === 'cups' ? 2 : 1, cw = w / n * .82; for (let i = 0; i < n; i++) { c.fillStyle = i ? '#fed7aa' : '#fde68a'; rr(c, -w / 2 + i * w / n, -h / 2, cw, h, .01); c.fill(); c.stroke(); } }
    } else if (it.kind === 'book') {
      const cols = ['#ef4444', '#3b82f6', '#22c55e', '#f59e0b', '#a855f7', '#14b8a6'];
      for (let i = 0; i < 4; i++) { c.fillStyle = cols[(i + it.i * 2) % 6]; const hh = h * (.84 + ((i * 5 + it.i) % 3) * .08); R4(c, -w / 2 + i * w / 4, -h / 2, w / 4 * .9, hh); }
    } else if (it.kind === 'box') {
      c.fillStyle = '#d6a56a'; rr(c, -w / 2, -h / 2, w, h, .01); c.fill(); c.stroke(); c.fillStyle = '#f5deb3'; R4(c, -w / 2, -.012, w, .024);
    } else if (it.kind === 'tv') {
      c.fillStyle = '#1f2937'; rr(c, -.06, -h / 2, .12, .03, .01); c.fill(); R4(c, -.02, -h / 2, .04, .1);
      rr(c, -.03, -h / 2 + .08, .06, h - .08, .012); c.fill();
      const on = it.st === 0; c.fillStyle = on ? '#38bdf8' : '#334155';
      c.beginPath(); c.moveTo(.03, -h / 2 + .10); c.lineTo(.13, -h / 2 + .15); c.lineTo(.13, h / 2 - .07); c.lineTo(.03, h / 2 - .02); c.closePath(); c.fill();
      if (on) { c.fillStyle = 'rgba(255,255,255,.35)'; c.beginPath(); c.moveTo(.045, h / 2 - .08); c.lineTo(.115, h / 2 - .12); c.lineTo(.115, h / 2 - .2); c.lineTo(.045, h / 2 - .17); c.closePath(); c.fill(); }
      if (tvb && tvb.fixed) { c.strokeStyle = '#facc15'; c.lineWidth = .014; c.beginPath(); c.moveTo(-.03, 0); c.lineTo(-.1, -h / 2); c.stroke(); }
    }
  }
  function itemsIn(c, h) { for (const it of ITEMS) if (it.host === h && it.st === 0 && it.kind !== 'tv') { c.save(); c.translate(itemLx(it), it.lv + it.h / 2); drawItem(c, it); c.restore(); } }
  const WOOD = '#c08a52', WOOD2 = '#a06a36', WOOD3 = '#8a5a2b';
  function bracket(c, x, h, d) { c.fillStyle = '#64748b'; R4(c, x - (d > 0 ? .012 : .05), h, .062, .014); R4(c, d > 0 ? x - .012 : x + .0, h, .012, .07); }
  const DRAW = {
    shelf(c, b) {
      c.fillStyle = WOOD3; R4(c, 0, 0, b.w, b.h); c.fillStyle = '#6b4423'; R4(c, .02, .03, b.w - .02, b.h - .05);
      c.fillStyle = WOOD; R4(c, 0, 0, .02, b.h); R4(c, 0, b.h - .025, b.w, .025);
      for (const lv of [.04, .33, .62, .91, 1.20]) R4(c, 0, lv - .025, b.w, .025);
      itemsIn(c, b);
      if (b.fixed) { c.fillStyle = '#cbd5e1'; for (const lv of [.04, .33, .62, .91, 1.20]) R4(c, b.w - .012, lv, .012, .09); R4(c, b.w - .012, 1.5, .012, .07); bracket(c, 0, b.h, 1); }
    },
    cab(c, b) {
      c.fillStyle = '#e7d3b5'; R4(c, 0, 0, b.w, b.h); c.fillStyle = '#f8fafc'; R4(c, .0, .58, b.w - .02, b.h - .6);
      c.fillStyle = 'rgba(186,230,253,.28)'; R4(c, 0, .58, b.w - .02, b.h - .6);
      c.fillStyle = '#c9a87a'; R4(c, b.w - .02, 0, .02, b.h); R4(c, 0, b.h - .025, b.w, .025); R4(c, 0, .555, b.w, .025);
      for (const lv of [.84, 1.06, 1.28]) R4(c, 0, lv - .02, b.w, .02);
      c.fillStyle = '#e7d3b5'; R4(c, 0, 1.46, b.w, .115);
      c.fillStyle = '#b08d5e'; R4(c, 0, .28, b.w, .012); c.fillStyle = '#7c5a36'; R4(c, .02, .40, .05, .02); R4(c, .02, .13, .05, .02);
      itemsIn(c, b);
      if (b.fixed) { c.fillStyle = 'rgba(148,163,184,.55)'; R4(c, 0, .58, .012, b.h - .6); c.fillStyle = '#0f766e'; R4(c, -.01, 1.0, .03, .06); bracket(c, b.w, b.h, -1); }
    },
    table(c, b) { c.fillStyle = WOOD2; R4(c, .05, 0, .055, b.h - .04); R4(c, b.w - .105, 0, .055, b.h - .04); c.fillStyle = WOOD; rr(c, -.04, b.h - .055, b.w + .08, .055, .015); c.fill(); },
    chest(c, b) { c.fillStyle = '#d9b382'; rr(c, 0, 0, b.w, b.h, .015); c.fill(); c.fillStyle = '#b98f5c'; R4(c, .03, .31, b.w - .06, .012); R4(c, .03, .04, b.w - .06, .012); c.fillStyle = '#7c5a36'; for (const y of [.16, .44]) { R4(c, b.w * .28, y, .07, .02); R4(c, b.w * .62, y, .07, .02); } if (b.fixed) { c.fillStyle = '#0f766e'; R4(c, .0, -.0, .06, .012); R4(c, b.w - .06, 0, .06, .012); } },
    tvst(c, b) { c.fillStyle = '#475569'; rr(c, 0, 0, b.w, b.h, .012); c.fill(); c.fillStyle = '#1e293b'; R4(c, .03, .06, b.w - .06, .13); R4(c, .03, .24, b.w - .06, .13); itemsIn(c, b); if (b.fixed) { c.fillStyle = '#0f766e'; R4(c, 0, 0, .06, .012); R4(c, b.w - .06, 0, .06, .012); } },
    rack(c, b) {
      c.fillStyle = '#94a3b8'; R4(c, 0, 0, .014, b.h); R4(c, b.w - .014, 0, .014, b.h);
      for (const y of [.02, .42, .82, 1.22, 1.585]) R4(c, 0, y, b.w, .015);
      const cs = ['#f472b6', '#34d399', '#fbbf24', '#60a5fa']; [.435, .835, 1.235].forEach((y, i) => { c.fillStyle = cs[i]; rr(c, .025, y, .07, .12 + i * .03, .01); c.fill(); });
      c.fillStyle = '#16a34a'; c.beginPath(); c.ellipse(b.w / 2, b.h + .09, .07, .09, 0, 0, 6.3); c.fill(); c.fillStyle = '#b45309'; R4(c, b.w / 2 - .035, b.h, .07, .05);
      if (b.fixed) bracket(c, 0, b.h - .2, 1);
    },
    wagon(c, b) {
      c.fillStyle = '#334155'; for (const x of [.05, b.w - .05]) { c.beginPath(); c.arc(x, .035, .035, 0, 6.3); c.fill(); }
      c.fillStyle = '#e2e8f0'; R4(c, .02, .07, .02, b.h - .07); R4(c, b.w - .04, .07, .02, b.h - .07);
      c.fillStyle = '#38bdf8'; for (const y of [.09, .38, .67]) { rr(c, 0, y, b.w, .05, .012); c.fill(); }
      c.fillStyle = '#fca5a5'; rr(c, .06, .14, .12, .13, .01); c.fill(); c.fillStyle = '#86efac'; rr(c, .22, .43, .13, .15, .01); c.fill();
      if (b.mu > .3) { c.fillStyle = '#0f766e'; R4(c, .0, 0, .1, .02); R4(c, b.w - .1, 0, .1, .02); }
    },
    tvb(c, b) { if (tv.st > 0) return; c.save(); c.translate(b.w / 2, b.h / 2); drawItem(c, tv); c.restore(); },
    photo(c, b) { c.save(); c.translate(b.w / 2, 0); c.fillStyle = '#92400e'; rr(c, -b.vw / 2, 0, b.vw, b.h, .008); c.fill(); c.fillStyle = '#fef3c7'; R4(c, -b.vw / 2 + .018, .02, b.vw - .036, b.h - .04); c.fillStyle = '#fb7185'; c.beginPath(); c.arc(0, b.h * .55, .028, 0, 6.3); c.fill(); c.restore(); },
    doll(c, b) { c.save(); c.translate(b.w / 2, 0); c.fillStyle = '#dc2626'; rr(c, -b.vw * .42, 0, b.vw * .84, b.h * .62, .02); c.fill(); c.fillStyle = '#fde0c2'; c.beginPath(); c.arc(0, b.h * .78, b.vw * .5, 0, 6.3); c.fill(); c.fillStyle = '#1f2937'; c.beginPath(); c.arc(0, b.h * .82, b.vw * .5, 0, Math.PI); c.fill(); c.restore(); },
    vase(c, b) { c.save(); c.translate(b.w / 2, 0); c.fillStyle = '#7dd3fc'; c.beginPath(); c.moveTo(-.02, 0); c.quadraticCurveTo(-b.vw * .7, b.h * .35, -.018, b.h * .62); c.lineTo(.018, b.h * .62); c.quadraticCurveTo(b.vw * .7, b.h * .35, .02, 0); c.closePath(); c.fill(); c.strokeStyle = '#16a34a'; c.lineWidth = .01; c.beginPath(); c.moveTo(0, b.h * .6); c.lineTo(.01, b.h); c.stroke(); c.fillStyle = '#f472b6'; c.beginPath(); c.arc(.01, b.h, .035, 0, 6.3); c.fill(); c.restore(); },
  };
  function drawBlock(c, Gm, b) {
    const bx = b.parent ? b.parent.x0 + b.parent.x + b.lx : b.x0 + b.x, yb = (b.layer === 'f' ? Gm.yF : Gm.yB) - b.y0 * Gm.s;
    c.save(); c.translate(Gm.ox + (bx + (b.th > 0 ? b.w : 0)) * Gm.s, yb); c.rotate(b.th); c.translate(b.th > 0 ? -b.w * Gm.s : 0, 0); c.scale(Gm.s, -Gm.s);
    DRAW[b.id || b.kind](c, b); c.restore();
  }
  function drawLoose(c, Gm, layer) {
    const yb = layer === 'f' ? Gm.yF : Gm.yB;
    for (const it of ITEMS) if (it.st > 0 && it.host.layer === layer) { c.save(); c.translate(Gm.ox + it.wx * Gm.s, yb - it.wy * Gm.s); c.rotate(it.rot); c.scale(Gm.s, -Gm.s); drawItem(c, it); c.restore(); }
  }
  function drawPerson(c, Gm, x, k) {
    c.save(); c.translate(Gm.ox + x * Gm.s, Gm.yF); c.scale(Gm.s, -Gm.s);
    const hx = lerp(0, .13, k), hy = lerp(1.13, .40, k), by = lerp(.5, .1, k), bh = lerp(.48, .30, k), bw = lerp(.26, .40, k);
    c.fillStyle = '#334155';
    if (k < .5) { rr(c, -.11, 0, .09, by + .03, .03); c.fill(); rr(c, .02, 0, .09, by + .03, .03); c.fill(); } else { rr(c, -.24, 0, .44, .13, .05); c.fill(); }
    c.fillStyle = '#f97316'; rr(c, -bw / 2 - k * .05, by, bw, bh, .1); c.fill();
    c.fillStyle = '#fcd9b6'; c.beginPath(); c.arc(hx, hy, .115, 0, 6.3); c.fill();
    c.fillStyle = '#3f2a1d'; c.beginPath(); c.arc(hx, hy + .03, .118, 0, Math.PI); c.fill();
    c.fillStyle = '#1f2937'; c.beginPath(); c.arc(hx - .035 + k * .07, hy - .025, .017, 0, 6.3); c.fill(); c.beginPath(); c.arc(hx + .045 + k * .04, hy - .025, .017, 0, 6.3); c.fill();
    c.strokeStyle = '#fcd9b6'; c.lineWidth = .055; c.lineCap = 'round';
    if (k > .5) { c.beginPath(); c.moveTo(-.12, by + bh - .06); c.quadraticCurveTo(-.1, hy + .2, hx + .02, hy + .14); c.stroke(); c.beginPath(); c.moveTo(.1, by + bh - .1); c.lineTo(.36, .3); c.stroke(); }
    else { c.beginPath(); c.moveTo(-.15, by + bh - .06); c.lineTo(-.17, by + .12); c.stroke(); c.beginPath(); c.moveTo(.15, by + bh - .06); c.lineTo(.17, by + .12); c.stroke(); }
    c.restore();
  }
  function geom(W, H) {
    const small = W < 520, top = small ? 30 : 36, band = small ? 16 : 24, minStrip = small ? 54 : 64;
    const s = Math.min((W - 6) / RW, (H - top - band - minStrip - 8) / RH);
    const ox = (W - RW * s) / 2, yB = top + RH * s, yF = yB + band * .62, yEnd = yB + band;
    return { s, ox, yB, yF, yEnd, top, small, strip: H - yEnd - 4 };
  }
  const rc = $('jyRoom');
  function drawRoom() {
    const [W, H, c] = fit(rc), Gm = geom(W, H), s = Gm.s, S = SH[st.si];
    c.fillStyle = '#1e293b'; c.fillRect(0, 0, W, H);
    const g = st.run || st.t > 0 ? ground(st.t) : { a: 0, x: 0 };
    const amp = GA / (GW * GW) * s, kk = Math.min(1, W * .035 / Math.max(amp, 1e-6)), shx = st.calm ? 0 : g.x * s * kk;
    c.save(); c.translate(shx, 0);
    const X = x => Gm.ox + x * s, YB = y => Gm.yB - y * s, YF = y => Gm.yF - y * s;
    // かべ・床
    const wg = c.createLinearGradient(0, Gm.top, 0, Gm.yB); wg.addColorStop(0, '#fdf6e3'); wg.addColorStop(1, '#f5e6c8');
    c.fillStyle = wg; c.fillRect(X(0), YB(RH), RW * s, RH * s);
    c.fillStyle = '#e9d5a7'; c.fillRect(X(0), Gm.yB - .07 * s, RW * s, .07 * s);
    const fg = c.createLinearGradient(0, Gm.yB, 0, Gm.yEnd); fg.addColorStop(0, '#b98552'); fg.addColorStop(1, '#d6a56a');
    c.fillStyle = fg; c.fillRect(X(0), Gm.yB, RW * s, Gm.yEnd - Gm.yB);
    c.strokeStyle = 'rgba(120,72,30,.35)'; c.lineWidth = 1; for (let i = 1; i < 9; i++) { c.beginPath(); c.moveTo(X(RW * i / 9), Gm.yB); c.lineTo(X(RW * i / 9 + (i - 4.5) * .03), Gm.yEnd); c.stroke(); }
    c.fillStyle = '#cbd5e1'; c.fillRect(X(0), YB(RH) - 5, RW * s, 5);
    c.fillStyle = 'rgba(244,114,182,.35)'; c.beginPath(); c.ellipse(X(2.55), (Gm.yB + Gm.yEnd) / 2 + 2, 1.0 * s, (Gm.yEnd - Gm.yB) * .36, 0, 0, 6.3); c.fill();
    // 窓（外に電線）
    const wx0 = .47, wx1 = 1.47, wy0 = 1.02, wy1 = 2.0;
    c.fillStyle = '#7c5a36'; c.fillRect(X(wx0) - 4, YB(wy1) - 4, (wx1 - wx0) * s + 8, (wy1 - wy0) * s + 8);
    const sk = c.createLinearGradient(0, YB(wy1), 0, YB(wy0)); sk.addColorStop(0, '#7dd3fc'); sk.addColorStop(1, '#e0f2fe');
    c.fillStyle = sk; c.fillRect(X(wx0), YB(wy1), (wx1 - wx0) * s, (wy1 - wy0) * s);
    c.save(); c.beginPath(); c.rect(X(wx0), YB(wy1), (wx1 - wx0) * s, (wy1 - wy0) * s); c.clip();
    c.fillStyle = 'rgba(255,255,255,.9)'; c.beginPath(); c.ellipse(X(.8), YB(1.78), .16 * s, .05 * s, 0, 0, 6.3); c.ellipse(X(.92), YB(1.82), .1 * s, .05 * s, 0, 0, 6.3); c.fill();
    c.fillStyle = '#86efac'; c.fillRect(X(wx0), YB(1.16), (wx1 - wx0) * s, .2 * s);
    c.fillStyle = '#57534e'; c.fillRect(X(1.3), YB(1.95), .035 * s, .95 * s); c.fillRect(X(1.24), YB(1.86), .16 * s, .02 * s);
    c.strokeStyle = '#292524'; c.lineWidth = 1.2;
    for (const yy of [1.85, 1.75]) { const sag = .11 * s, sw = Math.sin(wire.th) * .3 * s; c.beginPath(); c.moveTo(X(wx0 - .3), YB(yy)); c.quadraticCurveTo(X((wx0 + 1.3) / 2 - .15) + sw * 2, YB(yy) + sag * 2 * Math.cos(wire.th), X(1.31), YB(yy)); c.stroke(); }
    c.restore();
    c.strokeStyle = '#7c5a36'; c.lineWidth = 3; c.beginPath(); c.moveTo(X((wx0 + wx1) / 2), YB(wy1)); c.lineTo(X((wx0 + wx1) / 2), YB(wy0)); c.stroke();
    if (st.fix) { c.fillStyle = 'rgba(45,212,191,.10)'; c.fillRect(X(wx0), YB(wy1), (wx1 - wx0) * s, (wy1 - wy0) * s); }
    if (glass.lv > .05) {
      const R = rng(77), n = Math.round(clamp(glass.lv, 0, 3) * 4), cx = X(1.15), cy = YB(1.5);
      if (glass.lv >= 2.6 && !st.fix) { c.fillStyle = 'rgba(30,41,59,.55)'; c.beginPath(); for (let i = 0; i < 9; i++) { const a = i / 9 * PI2, r = (.1 + R() * .12) * s; c.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r); } c.closePath(); c.fill(); }
      c.strokeStyle = 'rgba(255,255,255,.95)'; c.lineWidth = 1.3;
      for (let i = 0; i < n; i++) { const a = R() * PI2, len = (.12 + R() * .25) * s * Math.min(1, glass.lv); c.beginPath(); c.moveTo(cx, cy); const mx = cx + Math.cos(a) * len * .5 + (R() - .5) * 6, my = cy + Math.sin(a) * len * .5 + (R() - .5) * 6; c.lineTo(mx, my); c.lineTo(clamp(cx + Math.cos(a) * len, X(wx0), X(wx1)), clamp(cy + Math.sin(a) * len, YB(wy1), YB(wy0))); c.stroke(); }
    }
    // カーテン
    for (const sd of [0, 1]) { const x0 = sd ? X(wx1) - .02 * s : X(wx0) - .12 * s, cw = .14 * s, sw = Math.sin(cur.th) * .5 * s; c.fillStyle = '#fda4af'; c.beginPath(); c.moveTo(x0, YB(wy1) - 6); c.lineTo(x0 + cw, YB(wy1) - 6); c.lineTo(x0 + cw + sw, YB(wy0) + .08 * s); c.lineTo(x0 + sw, YB(wy0) + .08 * s); c.closePath(); c.fill(); }
    c.fillStyle = '#9f1239'; c.fillRect(X(wx0) - .16 * s, YB(wy1) - 9, (wx1 - wx0 + .32) * s, 4);
    // ドア
    c.save(); c.translate(X(3.3), Gm.yB); c.fillStyle = '#a8734a'; c.fillRect(-4, -2.02 * s, .7 * s + 8, 2.02 * s); c.rotate(-door * .022);
    c.fillStyle = '#e5c9a0'; c.fillRect(0, -1.98 * s, .7 * s, 1.98 * s); c.strokeStyle = 'rgba(120,72,30,.4)'; c.lineWidth = 1.5; c.strokeRect(.08 * s, -1.85 * s, .54 * s, .8 * s); c.strokeRect(.08 * s, -.9 * s, .54 * s, .75 * s);
    c.fillStyle = '#facc15'; c.beginPath(); c.arc(.6 * s, -.98 * s, Math.max(2.5, .03 * s), 0, 6.3); c.fill(); c.restore();
    // 時計・絵
    c.fillStyle = '#fff'; c.strokeStyle = '#334155'; c.lineWidth = 2; c.beginPath(); c.arc(X(2.02), YB(2.08), .13 * s, 0, 6.3); c.fill(); c.stroke();
    c.lineWidth = 1.5; c.beginPath(); c.moveTo(X(2.02), YB(2.08)); c.lineTo(X(2.02) + .06 * s, YB(2.08) - .05 * s); c.moveTo(X(2.02), YB(2.08)); const sa = (TT % 60) / 60 * PI2 - HP; c.lineTo(X(2.02) + Math.cos(sa) * .1 * s, YB(2.08) + Math.sin(sa) * .1 * s); c.stroke();
    c.save(); c.translate(X(4.42), YB(1.95)); c.rotate(-pic.th); c.strokeStyle = '#64748b'; c.lineWidth = 1; c.beginPath(); c.moveTo(0, 0); c.lineTo(-.12 * s, .12 * s); c.moveTo(0, 0); c.lineTo(.12 * s, .12 * s); c.stroke();
    c.fillStyle = '#92400e'; c.fillRect(-.17 * s, .12 * s, .34 * s, .28 * s); c.fillStyle = '#bae6fd'; c.fillRect(-.14 * s, .15 * s, .28 * s, .22 * s); c.fillStyle = '#22c55e'; c.beginPath(); c.moveTo(-.14 * s, .37 * s); c.lineTo(-.02 * s, .22 * s); c.lineTo(.14 * s, .37 * s); c.closePath(); c.fill(); c.restore();
    // 奥の家具
    for (const b of [B.chest, B.tvst, B.wagon, B.rack]) drawBlock(c, Gm, b);
    for (const o of ORN) drawBlock(c, Gm, o);
    drawBlock(c, Gm, tvb);
    for (const sh of SHARDS) { c.save(); c.translate(X(sh.x), YB(sh.y)); c.rotate(sh.r); c.fillStyle = 'rgba(224,242,254,.95)'; c.strokeStyle = '#7dd3fc'; c.lineWidth = 1; c.beginPath(); c.moveTo(-sh.s * s, 0); c.lineTo(0, -sh.s * s * 1.3); c.lineTo(sh.s * s, 0); c.closePath(); c.fill(); c.stroke(); c.restore(); }
    drawLoose(c, Gm, 'b');
    // 手前の家具と人
    drawBlock(c, Gm, B.shelf); drawBlock(c, Gm, B.cab);
    const tx = B.table.x0 + B.table.x, px = lerp(3.42, tx + .36, sm(person.k));
    drawPerson(c, Gm, px, sm(person.k)); drawBlock(c, Gm, B.table);
    // つり下げ照明
    c.save(); c.translate(X(lamp.x), YB(RH)); c.fillStyle = '#64748b'; c.fillRect(-.05 * s, -3, .1 * s, 4); c.rotate(-lamp.th);
    const cone = c.createLinearGradient(0, lamp.L * s, 0, (lamp.L + 1.3) * s); cone.addColorStop(0, 'rgba(253,224,71,.22)'); cone.addColorStop(1, 'rgba(253,224,71,0)');
    c.fillStyle = cone; c.beginPath(); c.moveTo(-.16 * s, lamp.L * s); c.lineTo(.16 * s, lamp.L * s); c.lineTo(.6 * s, (lamp.L + 1.3) * s); c.lineTo(-.6 * s, (lamp.L + 1.3) * s); c.closePath(); c.fill();
    c.strokeStyle = '#334155'; c.lineWidth = 1.6; c.beginPath(); c.moveTo(0, 0); c.lineTo(0, (lamp.L - .1) * s); c.stroke();
    c.fillStyle = '#f59e0b'; c.beginPath(); c.moveTo(-.07 * s, (lamp.L - .1) * s); c.lineTo(.07 * s, (lamp.L - .1) * s); c.lineTo(.19 * s, (lamp.L + .03) * s); c.lineTo(-.19 * s, (lamp.L + .03) * s); c.closePath(); c.fill();
    c.fillStyle = '#fef9c3'; c.beginPath(); c.ellipse(0, (lamp.L + .03) * s, .08 * s, .045 * s, 0, 0, Math.PI); c.fill(); c.restore();
    drawLoose(c, Gm, 'f');
    for (const d of DUST) { c.fillStyle = `rgba(214,197,170,${clamp(d.life, 0, 1) * .38})`; c.beginPath(); c.arc(X(d.x), (d.layer === 'f' ? Gm.yF : Gm.yB) - d.y * s, d.r * s * (1.6 - d.life * .6), 0, 6.3); c.fill(); }
    // かべ（左右）
    c.fillStyle = '#94a3b8'; c.fillRect(X(0) - 5, YB(RH) - 5, 5, Gm.yEnd - YB(RH) + 5); c.fillRect(X(RW), YB(RH) - 5, 5, Gm.yEnd - YB(RH) + 5);
    // ふきだし
    if (person.say && !st.review) { const bx = X(px) + .1 * s, by = Gm.yF - lerp(1.42, .95, sm(person.k)) * s; pill(c, W + 999, H, person.say, bx, by, 'c', '#0f172a', Gm.small ? 11 : 12.5, 'rgba(255,255,255,.95)'); }
    // どこが危なかったか
    if (st.review) {
      const L = dangers(), pu = .5 + .5 * Math.sin(TT * 2.4);
      c.fillStyle = 'rgba(15,23,42,.16)'; c.fillRect(X(0), YB(RH), RW * s, Gm.yEnd - YB(RH));
      L.forEach((d, i) => {
        const x = X(d.x), y = (d.l === 'f' ? Gm.yF : Gm.yB) - d.y * s, col = d.kind === 'safe' ? '22,163,74' : '225,29,72', r = (.26 + pu * .05) * s;
        const rg = c.createRadialGradient(x, y, r * .2, x, y, r * 1.5); rg.addColorStop(0, `rgba(${col},${.28 + pu * .12})`); rg.addColorStop(1, `rgba(${col},0)`);
        c.fillStyle = rg; c.beginPath(); c.arc(x, y, r * 1.5, 0, 6.3); c.fill();
        c.strokeStyle = `rgba(${col},${.65 + pu * .25})`; c.lineWidth = 2.5; c.beginPath(); c.arc(x, y, r, 0, 6.3); c.stroke();
        const br = Gm.small ? 9 : 11; c.fillStyle = `rgb(${col})`; c.beginPath(); c.arc(x, y, br, 0, 6.3); c.fill();
        c.fillStyle = '#fff'; c.font = `900 ${br + 2}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(d.kind === 'safe' ? '○' : String(i + 1), x, y + .5);
      });
    }
    c.restore();
    // 上の表示
    c.fillStyle = '#1e293b'; c.fillRect(0, 0, W, Gm.top - 6);
    const fs = Gm.small ? 12 : 13.5, p1 = pill(c, W, H, '震度 ' + S.n, 6, Gm.top / 2 - 2, 'l', S.ink, fs + 1, S.col);
    const msg = st.run ? (st.t < T_PRE ? 'カタカタ…小さなゆれ' : st.t < T_STOP ? `ゆれています（${Math.max(0, T_STOP - st.t).toFixed(0)}秒）` : 'ゆれがおさまってきました') : st.review ? (Gm.small ? '危なかった所' : '光っている所＝危なかった所') : '▶ をおすと、ゆれます';
    pill(c, W, H, msg, p1.x + p1.w + 6, Gm.top / 2 - 2, 'l', '#f8fafc', fs, 'rgba(51,65,85,.9)');
    if (st.fix) pill(c, W, H, Gm.small ? '🔩固定' : '🔩 家具を固定', W - 6, Gm.top / 2 - 2, 'r', '#ccfbf1', fs - 1, 'rgba(15,118,110,.9)');
    if (kk < .999 && st.run && !st.calm) pill(c, W, H, `画面のゆれはばは 約${Math.round(1 / kk)}分の1`, W - 6, Gm.top + 12, 'r', '#f8fafc', 10.5);
    // 下の地震計
    const y0 = Gm.yEnd + 4, hS = H - y0;
    c.fillStyle = '#0f172a'; c.fillRect(0, Gm.yEnd, W, H - Gm.yEnd);
    c.strokeStyle = 'rgba(148,163,184,.25)'; c.lineWidth = 1; c.beginPath(); c.moveTo(0, y0 + hS / 2); c.lineTo(W, y0 + hS / 2); c.stroke();
    const tx0 = 8, tw = W - 16, full = Math.max(GA, 1e-4) * 1.12;
    c.fillStyle = 'rgba(248,113,113,.10)'; c.fillRect(tx0 + tw * T_FULL / T_END, y0, tw * (T_DEC - T_FULL) / T_END, hS);
    c.strokeStyle = '#f87171'; c.lineWidth = 1.5; c.beginPath();
    for (let i = 0; i < HIST.length; i += 2) { const x = tx0 + HIST[i] / T_END * tw, y = y0 + hS / 2 - HIST[i + 1] / full * (hS / 2 - 12); i ? c.lineTo(x, y) : c.moveTo(x, y); }
    c.stroke();
    const pxn = tx0 + clamp(st.t / T_END, 0, 1) * tw; c.fillStyle = '#fde047'; c.beginPath(); c.arc(pxn, y0 + hS / 2 - (st.run ? g.a / full * (hS / 2 - 12) : 0), 3.5, 0, 6.3); c.fill();
    c.font = `700 ${Gm.small ? 10 : 11}px ${FONT}`; c.textBaseline = 'top'; c.textAlign = 'left'; c.fillStyle = '#cbd5e1'; c.fillText('地震計（加速度）', 8, y0 + 1);
    c.textAlign = 'right'; c.fillText(`たてのはば ±${fmtGal(GA * 100)}ガル`, W - 8, y0 + 1);
  }
  const fmtGal = v => v < 10 ? v.toFixed(1) : Math.round(v).toLocaleString('ja-JP');

  // ---------- ② 建物 ----------
  const BS = BLD.map(b => Object.assign({ u: 0, v: 0, pk: 0 }, b));
  let bXg = 0, bA = 0, bW = 1, bK = 0;
  const bcv = $('jyBld');
  function bGround() { bA = accGal(SH[st.bSi].I, st.bT) / 100; bW = PI2 / st.bT; bK = 0; st.bPh = 0; for (const b of BS) b.u = b.v = b.pk = 0; }   // 条件を変えたら、止まった状態からゆれを少しずつ強くする
  const TRf = be => Math.sqrt(1 + Math.pow(2 * ZETA * be, 2)) / Math.sqrt(Math.pow(1 - be * be, 2) + Math.pow(2 * ZETA * be, 2));   // 地面の何倍ゆれるか（ずっと続いたとき）
  function bStep(dt) {
    const n = Math.max(1, Math.ceil(dt / DT)), h = dt / n;
    for (let i = 0; i < n; i++) {
      bK = Math.min(1, bK + h / Math.max(1.5, 2 * st.bT)); st.bPh += bW * h; const a = bA * sm(bK) * Math.sin(st.bPh); bXg = -a / (bW * bW);
      for (const b of BS) { const wn = PI2 / b.T; b.v += (-a - 2 * ZETA * wn * b.v - wn * wn * b.u) * h; b.u += b.v * h; b.pk = Math.max(b.pk * Math.exp(-h / (8 * Math.max(b.T, st.bT, .4))), Math.abs(b.u + bXg)); }
    }
  }
  function lpClass() {
    const V = bA / bW * 100; let m = 0;
    for (let T = 1.6; T < 7.85; T += .2) m = Math.max(m, V * TRf(T / st.bT));
    return { sva: m, cls: m >= 100 ? 4 : m >= 50 ? 3 : m >= 15 ? 2 : m >= 5 ? 1 : 0 };
  }
  function drawBld() {
    const [W, H, c] = fit(bcv), small = W < 520, chH = Math.round(H * (small ? .34 : .36)), gy = H - chH - (small ? 46 : 44), X0 = bA / (bW * bW);
    const sky = c.createLinearGradient(0, 0, 0, gy); sky.addColorStop(0, '#bfdbfe'); sky.addColorStop(1, '#eff6ff'); c.fillStyle = sky; c.fillRect(0, 0, W, gy);
    const gpx = [0, 0, 2, 3.5, 5.5, 8][st.bSi] * (st.calm ? .5 : 1) * (small ? .8 : 1) * Math.min(1.4, W / 640 + .3), K = gpx / Math.max(X0, 1e-6);
    const n = BS.length, sp = W / n, hmax = gy - (small ? 30 : 34), gx = bXg * K;
    // 地面
    c.fillStyle = '#a3b18a'; c.fillRect(0, gy, W, 10); c.fillStyle = '#6b705c';
    for (let x = -20 + (gx % 20); x < W + 20; x += 20) c.fillRect(x, gy + 3, 10, 3);
    BS.forEach((b, i) => {
      const cx = sp * (i + .5), hp = Math.max(small ? 26 : 30, hmax * Math.pow(b.h / 200, .55)), bw = Math.min(sp * .46, small ? 34 : 54) * (i === 0 ? 1.15 : 1), nf = Math.max(2, Math.min(b.f, Math.round(hp / (small ? 7 : 8))));
      const ut = clamp(b.u * K, -sp * .44, sp * .44), fh = hp / nf, cols = ['#fbbf24', '#cbd5e1', '#e2e8f0', '#93c5fd', '#a5b4fc'];
      for (let f = 0; f < nf; f++) {
        const z = (f + 1) / nf, dx = gx + ut * Math.pow(z, 1.5), dx0 = gx + ut * Math.pow(f / nf, 1.5), y = gy - (f + 1) * fh;
        c.fillStyle = cols[i]; c.beginPath(); c.moveTo(cx - bw / 2 + dx0, y + fh); c.lineTo(cx + bw / 2 + dx0, y + fh); c.lineTo(cx + bw / 2 + dx, y); c.lineTo(cx - bw / 2 + dx, y); c.closePath(); c.fill();
        c.strokeStyle = 'rgba(30,41,59,.35)'; c.lineWidth = 1; c.stroke();
        if (i > 0) { c.fillStyle = 'rgba(30,58,138,.55)'; const m = (dx + dx0) / 2, nw = small ? 2 : 3; for (let k = 0; k < nw; k++) c.fillRect(cx - bw / 2 + m + bw * (k + .5) / nw - bw * .09, y + fh * .25, bw * .18, fh * .5); }
      }
      const dt = gx + ut;
      if (i === 0) { c.fillStyle = '#b45309'; c.beginPath(); c.moveTo(cx - bw * .65 + dt, gy - hp); c.lineTo(cx + dt, gy - hp - bw * .4); c.lineTo(cx + bw * .65 + dt, gy - hp); c.closePath(); c.fill(); c.fillStyle = '#7c2d12'; c.fillRect(cx - bw * .12 + gx, gy - fh * .8, bw * .24, fh * .8); }
      const ratio = b.pk / Math.max(X0, 1e-9), hot = ratio >= 3;
      pill(c, W, H, `${small ? '' : '地面の'}${ratio < 9.95 ? ratio.toFixed(1) : Math.round(ratio)}倍`, cx, Math.max(12, gy - hp - (i === 0 ? bw * .4 : 0) - 14), 'c', hot ? '#fff' : '#0f172a', small ? 10 : 11.5, hot ? 'rgba(225,29,72,.92)' : 'rgba(255,255,255,.9)');
      c.fillStyle = '#0f172a'; c.textAlign = 'center'; c.textBaseline = 'top'; c.font = `800 ${small ? 10.5 : 12.5}px ${FONT}`; c.fillText(b.s, cx, gy + 13);
      c.font = `700 ${small ? 9.5 : 11}px ${FONT}`; c.fillStyle = '#475569'; c.fillText(`${b.T < 1 ? b.T.toFixed(2) : b.T.toFixed(1)}秒`, cx, gy + (small ? 26 : 29));
    });
    // 共振のグラフ
    const y0 = H - chH, pl = small ? 30 : 40, pr = 10, pt = 20, pb = small ? 24 : 26, gw = W - pl - pr, gh = chH - pt - pb;
    c.fillStyle = '#0f172a'; c.fillRect(0, y0, W, chH);
    const xT = T => pl + (Math.log10(T) + 1) / 2 * gw, yR = r => y0 + pt + gh - Math.min(r, 11) / 11 * gh;
    c.fillStyle = 'rgba(165,180,252,.13)'; c.fillRect(xT(1.6), y0 + pt, xT(7.8) - xT(1.6), gh);
    c.font = `700 ${small ? 9.5 : 11}px ${FONT}`; c.textBaseline = 'top'; c.fillStyle = '#cbd5e1'; c.textAlign = 'left'; c.fillText(small ? '建物は地面の何倍ゆれる？（上の数字も同じ）' : '建物は地面の何倍ゆれる？（このゆれが続いたとき）', small ? 6 : pl, y0 + 4);
    c.strokeStyle = 'rgba(148,163,184,.25)'; c.lineWidth = 1; c.textAlign = 'right'; c.textBaseline = 'middle';
    for (const r of [1, 5, 10]) { c.beginPath(); c.moveTo(pl, yR(r)); c.lineTo(W - pr, yR(r)); c.stroke(); c.fillStyle = '#94a3b8'; c.fillText(r + '倍', pl - 4, yR(r)); }
    c.textAlign = 'center'; c.textBaseline = 'top'; for (const T of [.1, .3, 1, 3, 10]) { c.fillStyle = '#94a3b8'; c.fillText(T + '秒', clamp(xT(T), pl + 8, W - 16), y0 + pt + gh + 5); }
    c.fillStyle = '#a5b4fc'; c.textBaseline = 'middle'; c.fillText(small ? '高いビルの周期' : '高いビルのゆれやすい周期', (xT(1.6) + xT(7.8)) / 2 + (st.bT > 3.2 ? -1 : 1) * (xT(7.8) - xT(1.6)) * .22, yR(small ? 4.4 : 7.6));
    c.strokeStyle = '#fde047'; c.lineWidth = 2; c.beginPath(); for (let i = 0; i <= 160; i++) { const T = Math.pow(10, -1 + i / 80), x = xT(T), y = yR(TRf(T / st.bT)); i ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke();
    c.setLineDash([4, 4]); c.strokeStyle = '#f87171'; c.beginPath(); c.moveTo(xT(st.bT), y0 + pt); c.lineTo(xT(st.bT), y0 + pt + gh); c.stroke(); c.setLineDash([]);
    pill(c, W, H, '地面のゆれ ' + fmtT(st.bT), xT(st.bT), y0 + pt + 8, 'c', '#fff', small ? 9.5 : 10.5, 'rgba(220,38,38,.92)');
    BS.forEach((b, i) => { const x = xT(b.T), y = yR(TRf(b.T / st.bT)); c.fillStyle = ['#fbbf24', '#cbd5e1', '#e2e8f0', '#93c5fd', '#a5b4fc'][i]; c.strokeStyle = '#0f172a'; c.lineWidth = 1.5; c.beginPath(); c.arc(x, y, small ? 5 : 6, 0, 6.3); c.fill(); c.stroke(); });
  }
  const fmtT = T => (T < 1 ? T.toFixed(2).replace(/0$/, '') : T.toFixed(1)) + '秒';

  // ---------- ③ 地震計 ----------
  const scv = $('jySeis');
  function drawSeis() {
    const [W, H, c] = fit(scv), small = W < 520, h1 = Math.round(H * (small ? .46 : .52));
    c.fillStyle = '#fefce8'; c.fillRect(0, 0, W, h1);
    c.strokeStyle = 'rgba(180,83,9,.16)'; c.lineWidth = 1; for (let x = 10; x < W; x += 20) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h1); c.stroke(); } for (let y = 10; y < h1; y += 20) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
    const x0 = 10, tw = W - 20, mid = h1 / 2 + 6, amp = h1 / 2 - 24, full = Math.max(GA, 1e-4) * 1.1, xt = t => x0 + t / T_END * tw;
    c.fillStyle = 'rgba(248,113,113,.10)'; c.fillRect(xt(T_FULL), 18, xt(T_DEC) - xt(T_FULL), h1 - 18);
    c.strokeStyle = 'rgba(100,116,139,.45)'; c.lineWidth = 1; c.beginPath();
    const N = Math.round(tw * 2); for (let i = 0; i <= N; i++) { const t = i / N * T_END, y = mid - ground(t).a / full * amp; i ? c.lineTo(xt(t), y) : c.moveTo(xt(t), y); } c.stroke();
    c.strokeStyle = '#dc2626'; c.lineWidth = 1.8; c.beginPath(); for (let i = 0; i < HIST.length; i += 2) { const x = xt(HIST[i]), y = mid - HIST[i + 1] / full * amp; i ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke();
    const a = st.t > 0 && st.t < T_END ? ground(st.t).a : 0, px = xt(clamp(st.t, 0, T_END)), py = mid - a / full * amp;
    c.strokeStyle = '#334155'; c.lineWidth = 2; c.beginPath(); c.moveTo(px, 16); c.lineTo(px, py - 5); c.stroke(); c.fillStyle = '#0f172a'; c.beginPath(); c.moveTo(px - 5, py - 6); c.lineTo(px + 5, py - 6); c.lineTo(px, py + 1); c.closePath(); c.fill();
    c.font = `700 ${small ? 10 : 11.5}px ${FONT}`; c.textBaseline = 'top'; c.fillStyle = '#78350f'; c.textAlign = 'left'; c.fillText(small ? '地震計の記録（加速度）' : '地震計の記録（加速度）　うすい線＝これからのゆれ', 8, 3);
    c.textAlign = 'right'; c.fillText(`±${fmtGal(GA * 100)}ガル`, W - 8, 3);
    c.textAlign = 'center'; c.textBaseline = 'bottom'; c.fillStyle = '#92400e'; c.fillText('小さなゆれ', xt(T_PRE * .6), h1 - 3); c.fillText(`強いゆれ（約${T_DEC - T_FULL}秒）`, xt((T_FULL + T_DEC) / 2), h1 - 3);
    // 震度ごとの加速度（対数めもり）
    const y0 = h1, hh = H - h1, pl = 8, pr = 8, pt = small ? 34 : 30, pb = 22, bw = (W - pl - pr) / SH.length, gh = hh - pt - pb;
    c.fillStyle = '#0f172a'; c.fillRect(0, y0, W, hh);
    c.font = `700 ${small ? 9.5 : 11}px ${FONT}`; c.textAlign = 'left'; c.textBaseline = 'top'; c.fillStyle = '#cbd5e1';
    if (small) { c.fillText(`周期${fmtT(st.T)}のゆれが数秒つづくときの加速度（ガル）`, 8, y0 + 4); c.fillStyle = '#94a3b8'; c.fillText('ぼうの長さは、10倍ごとに同じ長さ', 8, y0 + 17); }
    else c.fillText(`周期${fmtT(st.T)}のゆれが数秒つづくときの加速度（ガル）　※ぼうの長さは、10倍ごとに同じ長さ（対数めもり）`, 8, y0 + 5);
    const lo = Math.log10(.2), hiL = Math.log10(4000);
    SH.forEach((S, i) => {
      const v = accGal(S.I, st.T), k = clamp((Math.log10(v) - lo) / (hiL - lo), .03, 1), x = pl + i * bw + bw * .14, w = bw * .72, y = y0 + pt + gh * (1 - k);
      c.fillStyle = S.col; rr(c, x, y, w, gh * k, 4); c.fill();
      if (i === st.si) { c.strokeStyle = '#fff'; c.lineWidth = 2.5; rr(c, x - 2, y - 2, w + 4, gh * k + 4, 5); c.stroke(); }
      c.fillStyle = '#f8fafc'; c.textAlign = 'center'; c.textBaseline = 'bottom'; c.font = `700 ${small ? 9 : 11}px ${FONT}`; c.fillText(fmtGal(v), x + w / 2, y - 3);
      c.textBaseline = 'top'; c.font = `800 ${small ? 10.5 : 12}px ${FONT}`; c.fillStyle = i === st.si ? '#fde047' : '#cbd5e1'; c.fillText(S.n, x + w / 2, y0 + pt + gh + 5);
    });
  }

  // ---------- 文字 ----------
  let lastKey = '', lastB = '';
  function updateText() {
    const r = res(), S = SH[st.si];
    const key = [st.si, st.fix, st.T, st.run, st.review, r.fallen, r.moved, r.toppled, Math.round(r.lampMaxDeg), r.tvFallen, r.glass, r.doorStuck, r.ornamentsDown, st.t > 0].join('|');
    if (key !== lastKey) {
      lastKey = key;
      $('rFall').textContent = `${r.fallen}／${r.dishes + r.books}`; $('rFallS').textContent = `食器${r.fallenDishes}・本や箱${r.fallenBooks}` + (r.tvFallen ? '・テレビも' : '');
      $('rMove').textContent = `${r.moved}／${r.furniture}`; $('rMoveS').textContent = r.moved ? r.movedNames.join('・') : (st.t > 0 ? '動いていない' : '家具は7つ');
      $('rTop').textContent = `${r.toppled}／${r.furniture}`; $('rTopS').textContent = r.toppled ? r.toppledNames.join('・') : (st.t > 0 ? 'たおれていない' : '―');
      $('rLamp').textContent = st.t > 0 ? `最大 約${r.lampMaxDeg < 10 ? r.lampMaxDeg.toFixed(1) : Math.round(r.lampMaxDeg)}度` : '―'; $('rLampS').textContent = st.t > 0 ? r.lampWord : 'ひも25cm（設定）';
      $('cMan').textContent = S.man; $('cIn').textContent = S.in; $('cOut').textContent = S.out;
      $('jyPlay').textContent = st.run ? '■ 止める' : st.t > 0 ? `▶ もう一度（震度${S.n}）` : `▶ 震度${S.n}で ゆらす`;
      const acc = GA * 100, gg = GA / G;
      let note = `震度${S.n}・周期${fmtT(st.T)}のゆれ：加速度は約${fmtGal(acc)}ガル（重力の約${gg < .1 ? gg.toFixed(3) : gg.toFixed(2)}倍）、地面は片側に約${fmtCm(GA / GW / GW * 100)}動きます。`;
      if (st.review) note += st.fix ? ' 家具を固定していたので、たおれたり落ちたりする物がへりました。「家具を固定する」をはずして、くらべてみましょう。' : (r.fallen + r.toppled + r.moved > 0 ? ' 「🔩 家具を固定する」をオンにして、もう一度ゆらしてみましょう。' : ' この震度では、家具はたおれませんでした。震度を上げてみましょう。');
      $('jyNote').textContent = note;
      const L = st.review ? dangers() : [];
      $('jyRev').innerHTML = L.map((d, i) => `<li class="${d.kind}"><i>${d.kind === 'safe' ? '○' : i + 1}</i><span><b>${d.t}</b>${d.d}</span></li>`).join('') + (st.review && !L.some(d => d.kind === 'bad') ? '<li class="safe"><i>○</i><span><b>危ない所は見つかりませんでした</b>このゆれでは、たおれたり落ちたりした物はありません。</span></li>' : '');
      document.querySelectorAll('#jyShindo button').forEach((b, i) => b.classList.toggle('on', i === st.si));
      document.querySelectorAll('#jyTP button').forEach(b => b.classList.toggle('on', Math.abs(+b.dataset.t - st.T) < .011));
      document.querySelectorAll('#jyMeter span').forEach((b, i) => b.classList.toggle('on', i === st.si));
      $('jyTV').textContent = fmtT(st.T) + (st.T <= .4 ? '（ガタガタ速い）' : st.T >= 1.6 ? '（ゆっくり大きい）' : '');
      $('sA').textContent = `約${fmtGal(acc)}ガル`; $('sAs').textContent = `計測震度${S.I}（震度${S.n}の代表・設定）`;
      $('sV').textContent = `約${fmtGal(GA / GW * 100)}cm/秒`; $('sD').textContent = '約' + fmtCm(GA / GW / GW * 100);
      $('jyEnd').innerHTML = `🧯 <b>震度3では家具はたおれませんが、震度6弱では固定していない家具の大半が動きます</b>（気象庁の解説表）。東京消防庁の調査では、近年の地震でけがをした人の3〜5割が、家具類の転倒・落下・移動によるものでした。<b>家具を固定する、ねる場所の近くに背の高い家具を置かない、ゆれたら「まず低く、頭を守り、動かない」</b>。今日、自分の部屋をたしかめてみましょう。`;
    }
    const lp = lpClass(), top = BS.reduce((a, b) => b.pk > a.pk ? b : a, BS[0]), X0 = bA / (bW * bW), ratio = top.pk / Math.max(X0, 1e-9);
    const kb = [st.bT, st.bSi, st.bPlay, top.s, ratio.toFixed(1), lp.cls].join('|');
    if (kb !== lastB) {
      lastB = kb;
      $('jyBTV').textContent = fmtT(st.bT); $('bTop').textContent = ratio < 1.5 ? 'どれも地面と同じくらい' : top.n; $('bTopS').textContent = ratio < 1.5 ? '' : `地面の約${ratio.toFixed(1)}倍（ゆれやすい周期 ${fmtT(top.T)}）`;
      $('bG').textContent = `片側に約${fmtCm(X0 * 100)}`; $('bGS').textContent = `震度${SH[st.bSi].n}・約${fmtGal(bA * 100)}ガル・約${fmtGal(bA / bW * 100)}cm/秒`;
      $('bLP').textContent = lp.cls ? `階級${lp.cls}` : '階級1にとどかない'; $('bLPS').textContent = `高いビルのゆれの速さ 約${fmtGal(lp.sva)}cm/秒`;
      $('jyBNote').textContent = st.bT < .5 ? 'ガタガタ速いゆれ：低い建物の周期に近いので、2階建てや5階建てがよくゆれます。高いビルは、しなやかにゆれを受け流します。' : st.bT < 1.5 ? '中くらいの速さのゆれ：10〜14階建てくらいの建物の周期に近いゆれです。' : `ゆっくり大きいゆれ（長周期地震動）：地面の震度は${SH[st.bSi].n}でも、周期の合う高いビルは共振して、地面の何倍も大きくゆれます。高い階ほど大きくゆれます。`;
      document.querySelectorAll('#jyBP button').forEach(b => b.classList.toggle('on', Math.abs(+b.dataset.t - st.bT) < .011));
      document.querySelectorAll('#jyBS button[data-s]').forEach(b => b.classList.toggle('on', shIndex(b.dataset.s) === st.bSi));
      $('jyBPlay').textContent = st.bPlay ? '⏸ 止める' : '▶ 動かす';
    }
  }
  const fmtCm = v => v < .1 ? (v * 10).toFixed(1) + 'mm' : v < 10 ? v.toFixed(1) + 'cm' : v < 100 ? Math.round(v) + 'cm' : (v / 100).toFixed(1) + 'm';

  // ---------- 動き ----------
  const VIS = { jyRoom: true, jyBld: true, jySeis: true };
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => VIS[e.target.id] = e.isIntersecting), { rootMargin: '80px' }); Object.keys(VIS).forEach(id => io.observe($(id))); }
  function drawAll(force) { if (force || VIS.jyRoom) drawRoom(); if (force || VIS.jyBld) drawBld(); if (force || VIS.jySeis) drawSeis(); updateText(); }
  function say() {
    if (!st.run) { person.say = ''; return; }
    const i = st.si, t = st.t;
    person.say = t < T_PRE * .5 ? '' : i === 0 ? '' : i === 1 ? (t > 3 && t < 7 ? '…ん？' : '') : i === 2 ? (t > 2.5 && t < 8 ? 'あ、ゆれてる' : '') : t < 4.5 ? '地震だ！ テーブルの下へ' : t < T_STOP ? (i >= 5 ? 'あしを持って、動かない' : '頭を守って、待つ') : 'おさまってきた…';
  }
  let tPrev = performance.now();
  function loop(now) {
    const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now; TT += dt;
    if (st.run) advance(dt);
    say();
    if (st.bPlay && VIS.jyBld) bStep(dt);
    drawAll(false); requestAnimationFrame(loop);
  }

  // ---------- 操作 ----------
  function reset() { build(); lastKey = ''; }
  function start() { $('jyWarn').hidden = true; if (st.t > 0) reset(); st.run = true; lastKey = ''; }
  function stop() { if (st.run) { st.run = false; st.done = true; st.review = true; lastKey = ''; } }
  const tFromS = v => Math.round(.2 * Math.pow(10, v / 100) * 20) / 20, sFromT = T => Math.round(Math.log10(T / .2) * 100);
  const bFromS = v => { const T = .2 * Math.pow(40, v / 100); return T < 1 ? Math.round(T * 20) / 20 : Math.round(T * 10) / 10; }, sFromB = T => Math.round(Math.log(T / .2) / Math.log(40) * 100);
  function setT(T) { st.T = clamp(+T, .2, 2); $('jyT').value = sFromT(st.T); reset(); }
  function setBT(T) { st.bT = clamp(+T, .2, 8); $('jyBT').value = sFromB(st.bT); bGround(); lastB = ''; }
  $('jyShindo').insertAdjacentHTML('beforeend', SH.map(s => `<button type="button" data-k="${s.k}" style="background:${s.col};color:${s.ink};border-color:${s.col}" aria-label="震度${s.n}">${s.n}</button>`).join(''));
  $('jyMeter').innerHTML = SH.map(s => `<span style="background:${s.col};color:${s.ink}">${s.n}<small>${s.lo == null ? '〜' + s.hi : s.hi == null ? s.lo + '〜' : s.lo + '〜'}</small></span>`).join('');
  $('jyShindo').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.si = shIndex(b.dataset.k); reset(); } });
  $('jyTP').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setT(+b.dataset.t); });
  $('jyT').addEventListener('input', e => setT(tFromS(+e.target.value)));
  $('jyPlay').addEventListener('click', () => st.run ? stop() : start());
  $('jyReset').addEventListener('click', reset);
  $('jyFix').addEventListener('change', e => { st.fix = e.target.checked; reset(); });
  $('jyCalm').addEventListener('change', e => { st.calm = e.target.checked; });
  $('jyGo').addEventListener('click', start);
  $('jyGoCalm').addEventListener('click', () => { st.calm = true; $('jyCalm').checked = true; start(); });
  $('jyBT').addEventListener('input', e => setBT(bFromS(+e.target.value)));
  $('jyBP').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setBT(+b.dataset.t); });
  $('jyBS').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.id === 'jyBPlay') st.bPlay = !st.bPlay; else { st.bSi = shIndex(b.dataset.s); bGround(); } lastB = ''; });
  if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { if (e.matches) { st.calm = true; $('jyCalm').checked = true; } });

  // ---------- シェア ----------
  function shareText() {
    const r = res(), S = SH[st.si];
    if (!st.review) return '🏠 震度0〜7で、部屋の中はどうなる？ 食器や本は落ちる？ 家具はたおれる？ 地震のゆれシミュレーターでたしかめてみよう！';
    return `🏠 震度${S.n}で部屋をゆらしたら…食器・本が${r.fallen}こ落ち、家具は${r.furniture}つのうち${r.moved}つが動いて${r.toppled}つたおれた${st.fix ? '（家具は固定）' : '（家具は固定なし）'}。家具を固定するとどう変わる？`;
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  build(); bGround(); $('jyT').value = sFromT(st.T); $('jyBT').value = sFromB(st.bT); $('jyCalm').checked = st.calm;
  bStep(st.bT * 12); drawAll(true);
  requestAnimationFrame(loop);
  window.__t = {
    accGal, gain, dangers, res, TR: TRf,
    set(o) {
      o = o || {};
      if (o.shindo != null) st.si = shIndex(o.shindo);
      if (o.fix != null) { st.fix = !!o.fix; $('jyFix').checked = st.fix; }
      if (o.period != null) { st.T = clamp(+o.period, .2, 2); $('jyT').value = sFromT(st.T); }
      if (o.calm != null) { st.calm = !!o.calm; $('jyCalm').checked = st.calm; }
      if (o.bPeriod != null) setBT(+o.bPeriod);
      if (o.bShindo != null) { st.bSi = clamp(shIndex(o.bShindo), 2, 5); bGround(); }
      if (o.bPlay != null) st.bPlay = !!o.bPlay;
      if (o.shindo != null || o.fix != null || o.period != null) reset();
      lastKey = lastB = ''; drawAll(true);
    },
    run(sec) { $('jyWarn').hidden = true; reset(); st.run = true; advance(sec == null ? T_END : +sec); if (!st.done) { st.run = false; } say(); lastKey = ''; drawAll(true); return res(); },
    step(sec) { if (!st.done) { st.run = true; advance(+sec || 1); } lastKey = ''; drawAll(true); return res(); },
    bRun(sec) { bGround(); bStep(+sec || 40); lastB = ''; drawAll(true); const X0 = bA / (bW * bW); return { period: st.bT, shindo: SH[st.bSi].n, groundCm: +(X0 * 100).toFixed(2), ratios: BS.map(b => ({ n: b.s, T: b.T, ratio: +(b.pk / X0).toFixed(2), theory: +TRf(b.T / st.bT).toFixed(2) })), lp: lpClass() }; },
    get s() { return { shindo: SH[st.si].n, si: st.si, fix: st.fix, period: st.T, calm: st.calm, run: st.run, t: st.t, done: st.done, review: st.review, bPeriod: st.bT, bShindo: SH[st.bSi].n, bPlay: st.bPlay, share: shareText(), res: res() }; },
  };
})();
"""
JS = (JS.replace("__SH__", json.dumps(SH_JS, ensure_ascii=False)).replace("__BLD__", json.dumps(BLD_JS, ensure_ascii=False))
      .replace("__ZETA__", str(ZETA)).replace("__TDEC__", f"{3 + T_HOLD:g}").replace("__TDEF__", f"{T_DEF:g}").replace("__LAMP__", f"{LAMP_L:g}"))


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
    <p class="jy-note" style="font-weight:400">{esc(NOTE)}</p>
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

<script>{JS}</script>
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
    print(f"  震度7下限: 周期1秒 {A65_1:.0f}ガル / 0.1秒 {A65_01:.0f}ガル（気象庁の説明: 約600 / 2,700）  照明の周期 {LAMP_T:.2f}秒")
    print("  周期1秒の加速度: " + " ".join(f"{n}={acc_gal(I, T_DEF):.1f}" for _k, n, _lo, _hi, I, *_ in SH))
