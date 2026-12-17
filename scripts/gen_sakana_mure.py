# -*- coding: utf-8 -*-
"""魚の群れシミュレーター（2026-12-17・リクエスト「魚」）
   sims/sakana-mure/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_sakana_mure.py
   小さな魚が、3つのきまり（はなれる・そろえる・よる＝ボイドのモデル、Reynolds 1987）だけで群れになって泳ぐ Canvas アニメ。
   エサをまく／大きな魚を動かす／きまりの強さ・見える範囲・魚の数を変える／きまりを消してくらべる。向きのそろい方（0〜1）を数字とグラフで出す。
   速さ・力の強さ・半径などの数字は、すべてこのページで決めた設定（めやす）＝定数 K。研究の数字は SRC（REFS の出どころで確かめたもの）。
   sims/boids（鳥の群れ・スライダーは数だけ）とは別のページ。こちらは魚・エサ・天敵・きまりのオンオフ・数字とグラフ・魚の体の解説。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "sakana-mure"
NAME = "魚の群れシミュレーター"
CAT = "ふしぎ・現象"
REQ = "魚"   # 読者のリクエスト（原文のまま）
TITLE = "魚の群れシミュレーター｜3つのきまりだけで群れになる・エサをまく、大きな魚でよけさせる（ボイド）｜シミュラボ"
DESC = ("たくさんの小さな魚が「はなれる・そろえる・よる」の3つのきまりだけで群れになって泳ぐ、無料のシミュレーター。"
        "指でエサをまいたり、大きな魚を動かして群れをよけさせたりできます。きまりの強さ・見える範囲・魚の数を変え、きまりを1つ消すとどうなるかを、"
        "向きのそろい方の数字とグラフで確かめられます。魚が群れる理由、側線・えら・うきぶくろのはたらきを、出典つきでやさしく解説します。")
OG_T = "魚の群れ\nシミュレーター"
OG_D = "リーダーはいないのに、群れになる。きまりは3つだけ。エサをまいたり、大きな魚でよけさせたりして、たしかめよう。"
H1 = "魚の群れ<br>シミュレーター"
LEAD = ("魚の群れには、リーダーがいません。それでも、1ぴき1ぴきが「近すぎたらはなれる・となりと向きをそろえる・仲間のほうへよる」の3つを守るだけで、群れになります。"
        "下の海で、エサをまいたり、大きな魚を動かしたり、きまりを消したりして、たしかめてみましょう。")
NOTE = (f"このシミュレーターは、「{REQ}」というリクエストにこたえて作りました。魚のいちばん見て楽しい所として、「群れ」を主役にしています。"
        "3つのきまりは、1987年に発表された「ボイド」というモデルのものです。魚が群れる理由や、体のしくみの説明は、論文と公的機関のページで確かめた内容です。"
        "魚の速さ・力の強さ・見える範囲などの数字は、絵を動かすために決めた設定（めやす）で、本物の魚を測った数字ではありません（くわしくは下の解説と参考資料）。")

# ---------- 定数（すべて、このページで決めた設定。出どころのある数字は SRC のほう） ----------
K = dict(
    # 魚の動き
    V0=58,          # 設定：ふだんの速さ（画面の点／秒。画面が小さいときは U 倍にちぢめる）
    VMIN=0.55, VMAX=1.45,   # 設定：速さの下限・上限（ふだんの速さの何倍か）
    SR=2.2,         # 設定：ふだんの速さにもどろうとする強さ
    FB=0.9,         # 設定：びっくりしたとき、速さが最大で (1+FB) 倍になる
    TFEAR=0.9,      # 設定：びっくりがおさまるまでの秒数
    AN=420,          # 設定：ふらつき（でたらめな力）の大きさ
    DY=0.15,        # 設定：上下の動きをおさえる強さ（横向きに泳ぎやすくする）
    BL=13,          # 設定：魚の体の長さ（画面の点）
    # 3つのきまり
    RS=15,          # 設定：これより近いと「はなれる」がはたらく距離
    AS=150,         # 設定：「はなれる」の力
    AA=2.4,         # 設定：「そろえる」の力
    AC=0.3,         # 設定：「よる」の力
    BLIND=-0.55,    # 設定：真後ろは見えない（向きとの角度の cos がこれより小さい仲間は、そろえる・よるに入れない）
    SEP0=1.5, ALI0=1.0, COH0=1.0, WMAX=3,   # 設定：スライダーのはじめの値と上限
    R0=54, RMIN=20, RMAX=120,               # 設定：見える範囲（画面の点）のはじめの値・下限・上限
    # かべ
    WM=46, AW=330,  # 設定：水面と海の底からこの距離に入ると、内がわへおす力がはたらく（左右のはしは、つながっている）
    # 大きな魚
    RP=92, AP=900,  # 設定：大きな魚からこの距離に入ると、にげる力がはたらく
    PL=74,          # 設定：大きな魚の体の長さ
    PV=0.62,        # 設定：大きな魚がひとりで泳ぐ速さ（小さな魚のふだんの速さの何倍か）
    PVD=3.2, PK=4.0,   # 設定：指で動かすときの速さの上限と、指へ近づく強さ
    # エサ
    RF=125, AF=150, EAT=8,   # 設定：エサに気づく距離・エサへ向かう力・食べられる距離
    FS=13, FL=24, FMAX=48, FDROP=4,   # 設定：エサがしずむ速さ・消えるまでの秒数・同時に出せる数・1回にまく数
    # 魚の数
    NMIN=10, NMAX=300, N_PC=170, N_SP=90,   # 設定：下限・上限・はじめの数（パソコン／スマホ）
    NFLOOR=40, FPSLOW=38, SLOWT=2.0, NCUT=0.8,   # 設定：1秒の絵の数が FPSLOW より少ない時間が SLOWT 秒つづいたら、魚を NCUT 倍にへらす（NFLOOR まで）
    UREF=600, UMIN=0.7, UMAX=1.4,   # 設定：画面の大きさに合わせて、長さをちぢめる・のばす割合
    # くらべる実験
    CN=110, CSEED=20261217, CSTEPS=3000, CAVG=300, CW=640, CH=400,   # 設定：魚の数・乱数のたね・進めるコマ数・平均をとるコマ数・水そうの大きさ
    # グラフ・ことば
    GSEC=40, GDT=0.25,   # 設定：グラフに出す秒数・記録する間かく
    O1=0.3, O2=0.7,      # 設定：「バラバラ／すこしそろっている／よくそろっている」の分かれ目
)
# 出どころのある数字（REFS を見て確かめたもの）
SRC = dict(
    Y_MODEL=1986, Y_PAPER=1987,      # ボイドのモデルを作った年・論文の年（Reynolds）
    SAITHE_SCHOOL=25, SAITHE_TEST=5,  # 1976年の実験：25ひきの群れに、目かくしをした5ひき
    E_SAVE=53, E_RECOVER=43,          # 2024年の実験の解説：群れは使うエネルギーが53%少ない・つかれからの回復が43%速い
    Y_BLIND=1976, Y_PRED=2012, Y_ENERGY=2024, Y_COUZIN=2002,
)
STEPS_SEC = K["CSTEPS"] // 60


def fish_svg(x, y, ang, col="#4d7f9e", s=1.0):
    return (f'<g transform="translate({x} {y}) rotate({ang}) scale({s})"><path d="M-9 0 L-16 -5 L-14 0 L-16 5 Z" fill="{col}"/>'
            f'<ellipse cx="0" cy="0" rx="10" ry="3.6" fill="{col}"/><circle cx="6" cy="-0.8" r="0.9" fill="#fff"/></g>')


def rules_svg():
    p = '<rect x="{x}" y="6" width="112" height="124" rx="10" fill="#eaf6fb" stroke="#b9dcea"/>'
    t = '<text x="{x}" y="{y}" font-size="{fs}" text-anchor="middle" fill="#14425c" font-weight="{w}">{s}</text>'
    arrow = '<path d="M{x1} {y1} L{x2} {y2}" stroke="#e8590c" stroke-width="2.2" fill="none" marker-end="url(#smAr)"/>'
    return (
        '<figure style="margin:14px 0"><svg viewBox="0 0 360 160" role="img" aria-label="3つのきまりの図。1 近すぎたらはなれる。2 となりと向きをそろえる。3 仲間のまん中のほうへよる" '
        'style="width:100%;max-width:560px;height:auto;display:block;margin:0 auto">'
        '<defs><marker id="smAr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L10 5 L0 10 Z" fill="#e8590c"/></marker></defs>'
        + p.format(x=4) + p.format(x=124) + p.format(x=244)
        # ① はなれる
        + fish_svg(50, 62, 0) + fish_svg(74, 74, 0, "#8fb4cc") + arrow.format(x1=46, y1=54, x2=36, y2=36)
        # ② そろえる
        + fish_svg(160, 44, -20, "#8fb4cc") + fish_svg(196, 56, -20, "#8fb4cc") + fish_svg(172, 84, 25)
        + '<path d="M186 90 A16 16 0 0 0 190 72" stroke="#e8590c" stroke-width="2.2" fill="none" marker-end="url(#smAr)"/>'
        # ③ よる
        + fish_svg(316, 40, 0, "#8fb4cc") + fish_svg(332, 62, 0, "#8fb4cc") + fish_svg(312, 80, 0, "#8fb4cc")
        + '<circle cx="320" cy="60" r="3" fill="none" stroke="#e8590c" stroke-width="1.6"/>' + fish_svg(268, 62, 0) + arrow.format(x1=282, y1=62, x2=310, y2=61)
        + t.format(x=60, y=108, fs=13, w=800, s="① はなれる") + t.format(x=60, y=123, fs=10.5, w=600, s="近すぎたら、はなれる")
        + t.format(x=180, y=108, fs=13, w=800, s="② そろえる") + t.format(x=180, y=123, fs=10.5, w=600, s="となりと向きを合わせる")
        + t.format(x=300, y=108, fs=13, w=800, s="③ よる") + t.format(x=300, y=123, fs=10.5, w=600, s="仲間のまん中のほうへ")
        + t.format(x=180, y=150, fs=11, w=600, s="こい色の魚が「自分」。見ているのは、近くの仲間だけです。")
        + '</svg><figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">図1：群れを作る3つのきまり（ボイドのモデル）。オレンジの矢印が、自分が動こうとする向きです。</figcaption></figure>')


def body_svg():
    lab = '<text x="{x}" y="{y}" font-size="12.5" text-anchor="{a}" fill="#14425c" font-weight="800">{s}</text>'
    sub = '<text x="{x}" y="{y}" font-size="10.5" text-anchor="{a}" fill="#3d5a6c" font-weight="600">{s}</text>'
    ln = '<path d="M{x1} {y1} L{x2} {y2}" stroke="#14425c" stroke-width="1.2"/><circle cx="{x2}" cy="{y2}" r="2.2" fill="#14425c"/>'
    return (
        '<figure style="margin:14px 0"><svg viewBox="0 0 360 214" role="img" aria-label="魚の体の図。体の横に側線、頭の後ろにえら、体の中にうきぶくろがある" '
        'style="width:100%;max-width:560px;height:auto;display:block;margin:0 auto;background:#eaf6fb;border-radius:12px">'
        '<path d="M92 110 L44 78 L56 110 L44 142 Z" fill="#8fb4cc"/>'
        '<path d="M170 78 L200 56 L232 76 Z" fill="#8fb4cc"/><path d="M190 140 L204 158 L222 138 Z" fill="#8fb4cc"/>'
        '<ellipse cx="190" cy="110" rx="112" ry="36" fill="#dfeaf2" stroke="#4d7f9e" stroke-width="2"/>'
        '<path d="M80 104 A112 36 0 0 1 300 104 Q190 92 80 104 Z" fill="#4d7f9e" opacity=".55"/>'
        '<ellipse cx="184" cy="103" rx="38" ry="9" fill="#fff" stroke="#e8590c" stroke-width="2"/>'
        '<path d="M96 114 Q190 126 262 114" stroke="#0b7285" stroke-width="2.4" stroke-dasharray="2 5" stroke-linecap="round" fill="none"/>'
        '<path d="M262 84 Q246 110 262 136" stroke="#c2255c" stroke-width="3" fill="none" stroke-linecap="round"/>'
        '<circle cx="280" cy="102" r="5.5" fill="#fff" stroke="#14425c" stroke-width="1.5"/><circle cx="281" cy="102" r="2.4" fill="#14425c"/>'
        + ln.format(x1=184, y1=34, x2=184, y2=100) + lab.format(x=184, y=20, a="middle", s="うきぶくろ") + sub.format(x=184, y=32, a="middle", s="うきしずみの調節")
        + ln.format(x1=300, y1=176, x2=256, y2=124) + lab.format(x=352, y=190, a="end", s="えら") + sub.format(x=352, y=203, a="end", s="水の中の酸素をとり入れる")
        + ln.format(x1=120, y1=176, x2=140, y2=119) + lab.format(x=8, y=190, a="start", s="側線（そくせん）") + sub.format(x=8, y=203, a="start", s="水の動き・ふるえを感じる")
        + '</svg><figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">図2：魚の体のしくみ（場所がわかるようにした、かんたんな絵です。形や大きさは、魚の種類でちがいます）。</figcaption></figure>')


def why_table():
    rows = [
        ("天敵から身を守る",
         f"本物の魚（ブルーギル）に、画面にうつした「にせものの小さなえもの」をおそわせた実験（{SRC['Y_PRED']}年）。仲間に近づき、向きをそろえるえものは、まとまって動く群れになり、ほとんどおそわれなかった。",
         "えものは、コンピューターで作ったもの。本物の群れで、いつも同じになるとはかぎらない。"),
        ("泳ぐ力の節約",
         f"小さな熱帯魚（ジャイアントダニオ）で、使うエネルギーを直接測った実験（{SRC['Y_ENERGY']}年）。群れで泳いだ魚は、1ぴきで泳いだ魚より、使うエネルギーが{SRC['E_SAVE']}%少なく、速く泳いだあとの回復も{SRC['E_RECOVER']}%速かった、と解説されている。",
         "1種類の魚を、流れのある実験用の水そうで調べた結果。どの魚でも同じとはかぎらない。"),
        ("エサ探し・仲間づくり",
         "上の論文の解説には、群れで動くことには、エサを見つける・子孫をのこす・天敵から身を守るなど、いろいろなよい点がありうる、と書かれている。",
         "このページでは、エサ探しがどのくらい楽になるかの数字は、確かめられなかったので書いていない。"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>言われている理由</th><th>研究でわかったこと</th><th>気をつけること</th></tr></thead>'
            f"<tbody>{body}</tbody></table></div>")


def const_table():
    rows = [
        ("ボイドのモデルができた年・論文の年", f"{SRC['Y_MODEL']}年・{SRC['Y_PAPER']}年", "作った人の公式ページ・論文"),
        ("目かくしをした魚の実験", f"{SRC['SAITHE_SCHOOL']}ひきの群れに、目かくしをした{SRC['SAITHE_TEST']}ひき（{SRC['Y_BLIND']}年）", "論文"),
        ("群れで泳ぐと節約できるエネルギー", f"{SRC['E_SAVE']}%少ない・回復は{SRC['E_RECOVER']}%速い（{SRC['Y_ENERGY']}年・1種類の魚）", "論文の解説"),
        ("魚のふだんの速さ", f"1秒に画面の{K['V0']}点（体の長さ{K['BL']}点の約{K['V0'] / K['BL']:.1f}倍）", "設定（めやす）"),
        ("「はなれる」がはたらく距離", f"{K['RS']}点（体の長さの約{K['RS'] / K['BL']:.2f}倍）", "設定（めやす）"),
        ("見える範囲（はじめの値）", f"{K['R0']}点（体の長さの約{K['R0'] / K['BL']:.1f}倍）。{K['RMIN']}〜{K['RMAX']}点で変えられる", "設定（めやす）"),
        ("真後ろの見えない範囲", "真後ろの左右およそ57度ずつ", "設定（めやす）"),
        ("きまりの強さ（はじめの値）", f"はなれる {K['SEP0']}・そろえる {K['ALI0']}・よる {K['COH0']}（0〜{K['WMAX']}）", "設定（めやす）"),
        ("大きな魚からにげる距離", f"{K['RP']}点（小さな魚の体の長さの約{K['RP'] / K['BL']:.1f}倍）", "設定（めやす）"),
        ("エサに気づく距離", f"{K['RF']}点（体の長さの約{K['RF'] / K['BL']:.1f}倍）", "設定（めやす）"),
        ("魚の数", f"はじめはパソコン{K['N_PC']}ひき・スマホ{K['N_SP']}ひき。{K['NMIN']}〜{K['NMAX']}ひきで変えられる", "設定（めやす）"),
        ("重いときの自動調整", f"1秒の絵の数が{K['FPSLOW']}まいより少ない時間が{K['SLOWT']:.0f}秒つづくと、魚を{K['NCUT']}倍にへらす（{K['NFLOOR']}ひきまで）", "設定（めやす）"),
        ("くらべる実験", f"魚{K['CN']}ひき・{K['CSTEPS']}コマ（{STEPS_SEC}秒ぶん）進めて、さいごの{K['CAVG']}コマの平均", "設定（めやす）"),
        ("ことばの分かれ目", f"{K['O1']}より小さい＝バラバラ／{K['O2']}以上＝よくそろっている", "設定（めやす）"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>{body}</tbody></table></div>'


FAQ = [
    ("魚の群れには、リーダーがいるのですか？",
     "このシミュレーターの群れには、リーダーはいません。どの魚も、近くの仲間だけを見て、「はなれる・そろえる・よる」の3つのきまりで動いています。"
     "それでも、全体はひとつの生き物のように動きます。本物の魚の群れを調べた研究でも、1ぴき1ぴきの単純な動きから、群れ全体の形が生まれると考えられています。"),
    ("「ボイド」とは何ですか？",
     f"ボイド（boids）は、クレイグ・レイノルズさんが{SRC['Y_MODEL']}年に作り、{SRC['Y_PAPER']}年に論文で発表した、群れのコンピューターモデルです。"
     "鳥の群れや魚の群れのような動きを、「はなれる（separation）・そろえる（alignment）・よる（cohesion）」の3つのきまりで作ります。"),
    ("魚は、なぜ群れるのですか？",
     "研究では、天敵から身を守る、泳ぐ力を節約する、エサを見つけやすくする、仲間を見つけやすくする、などの理由が言われています。"
     f"たとえば{SRC['Y_ENERGY']}年の実験では、群れで泳いだ小さな熱帯魚は、1ぴきで泳いだ魚より、使うエネルギーが{SRC['E_SAVE']}%少なかったと解説されています。"
     "ただし、魚の種類や場面によってちがい、理由がひとつに決まっているわけではありません。"),
    ("群れの魚は、どうしてぶつからないのですか？",
     "目で仲間を見ているほかに、体の横にある「側線（そくせん）」で、水の動きやふるえを感じていると考えられています。"
     f"{SRC['Y_BLIND']}年の実験では、目かくしをした魚（セイスという、タラのなかま）でも、{SRC['SAITHE_SCHOOL']}ひきの群れに入って泳げました。"
     "目かくしをして、さらに側線もはたらかないようにした魚は、群れに入れませんでした。"),
    ("「向きのそろい方」の数字は、どうやって計算していますか？",
     "魚1ぴきごとに、泳いでいる向きを長さ1の矢印にします。全員の矢印を足して、魚の数でわった矢印の長さが「向きのそろい方」です。"
     "全員が同じ向きなら1、てんでバラバラなら0に近くなります。これは、このページの計算のしかたです。"),
    ("スマホだと魚の数が少ないのは、なぜですか？",
     f"動きが重くならないように、はじめの数をパソコン{K['N_PC']}ひき・スマホ{K['N_SP']}ひきにしています。"
     f"動きがおそい時間がつづくと、魚の数を自動でへらします（{K['NFLOOR']}ひきまで）。スライダーで、自分で変えることもできます。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "3つのきまりと、研究の数字は、参考資料で確かめたものです。いっぽう、魚の速さ・力の強さ・見える範囲・大きな魚やエサへの反応は、絵を動かすための設定（めやす）です。"
     "本物の魚は、奥行きのある海を泳ぎ、種類・大きさ・明るさ・水の流れでも動きが変わります。水族館や川で、本物の群れもぜひ見てみてください。"),
]
REL = [("boids", "🐦", "鳥の群れシミュレーター（ボイド）"), ("hotaru-douki", "✨", "ホタルの光がそろうしくみ"),
       ("ari-pheromone", "🐜", "アリの行列はなぜできる？"), ("medaka-tanjou", "🐟", "メダカのたんじょうシミュレーター"),
       ("shinkai-dive", "🌊", "深海へもぐるシミュレーター"), ("lotka-volterra", "🦊", "キツネとウサギ 増減シミュレーター")]

QUIZ = [
    ("問1　このシミュレーターの魚が守っている、3つのきまりは？",
     "<b>①近すぎたらはなれる　②となりと向きをそろえる　③仲間のほうへよる</b>。ボイドというモデルのきまりです。"),
    ("問2　群れ全体に「右へ曲がれ」と命令している魚は、いる？",
     "<b>いない</b>。どの魚も、近くの仲間だけを見て動いています。リーダーなしで、全体の動きが生まれます。"),
    ("問3　魚の体の横にあって、水の動きやふるえを感じる所は？",
     "<b>側線（そくせん）</b>。目かくしをした魚でも群れで泳げた、という実験があります。"),
    ("問4　魚が、水の中の酸素をとり入れる所は？",
     "<b>えら</b>。えらの上を水が流れるときに、水の中の酸素をとり入れ、二酸化炭素を出します。"),
    ("問5　「向きのそろい方」が1に近いのは、どんなとき？",
     "<b>ほとんどの魚が、同じ向きに泳いでいるとき</b>。バラバラのときは、0に近くなります。"),
]

ARTICLE = f"""
<h2>答え：きまりは3つだけ。リーダーなしで、群れになる</h2>
<p>このシミュレーターの魚は、1ぴき1ぴきが、近くの仲間だけを見て動いています。守っているきまりは、次の3つだけです。</p>
<ol>
<li><b>はなれる</b>：近すぎたら、ぶつからないように、はなれる。</li>
<li><b>そろえる</b>：となりの仲間と、泳ぐ向きを合わせる。</li>
<li><b>よる</b>：近くの仲間の、まん中のほうへよる。</li>
</ol>
{rules_svg()}
<p>これは、クレイグ・レイノルズさんが{SRC['Y_MODEL']}年に作り、{SRC['Y_PAPER']}年に論文で発表した「<b>ボイド</b>（boids）」というモデルです。鳥の群れや魚の群れのような動きを、コンピューターの中で作るために考えられました。どの魚も「群れ全体」は見ていません。見ているのは、決まった距離の中にいる仲間だけです。それでも、全体はひとつの生き物のように動きます。</p>

<h2>あそび方</h2>
<ol>
<li><b>ながめる</b>：はじめはバラバラの魚が、だんだん向きをそろえて、群れになっていきます。</li>
<li><b>エサをまく</b>：「エサをまく」をえらんで、海の中をタップ（クリック）します。近くの魚がエサに気づいて、集まってきます。</li>
<li><b>大きな魚を動かす</b>：「大きな魚を動かす」をえらんで、海の中を指でなぞります。大きな魚（天敵の役）が指についてきて、群れが割れてよけます。指をはなすと、ひとりでゆっくり泳ぎます。</li>
<li><b>きまりを変える</b>：スライダーで、3つのきまりの強さ・見える範囲・魚の数を変えます。「きまりを消してみる」のボタンで、1つだけ消すこともできます。</li>
<li><b>数字で見る</b>：「向きのそろい方」が、0〜1の数字とグラフで出ます。「5つの条件をくらべる」をおすと、同じはじまり方で、きまりを消したときの数字を表にします。</li>
</ol>

<h2>きまりを1つ消すと、どうなる？ 予想してから、ためそう</h2>
<p>ためす前に、予想してみましょう。3つのうち、どれを消すと、群れがいちばんバラバラになると思いますか。</p>
<ul>
<li><b>「① はなれる」を消す</b>：魚どうしが、重なるくらいに近づきます。となりとのきょりの数字が、小さくなります。</li>
<li><b>「② そろえる」を消す</b>：魚は集まりますが、向きはそろいません。同じ所でうろうろする、かたまりになります。「向きのそろい方」が、大きく下がります。</li>
<li><b>「③ よる」を消す</b>：近くの魚どうしの向きはそろいますが、まとまる力がないので、となりとのきょりが広がり、仲間が見えない魚がふえやすくなります。</li>
<li><b>ぜんぶ消す</b>：それぞれが、好きな向きに泳ぎます。群れにはなりません。</li>
</ul>
<p>このページの設定では、「向きのそろい方」をいちばん大きく変えるのは「② そろえる」です。でも、「② そろえる」だけでは、きれいな群れにはなりません。「① はなれる」があるから、ぶつからず、「③ よる」があるから、ばらけません。3つがそろって、はじめて魚の群れらしくなります。数字は、上の「5つの条件をくらべる」で出せます（はじまり方を固定した、1回の結果です）。</p>

<h2>「向きのそろい方」は、どう計算している？</h2>
<p>魚1ぴきごとに、泳いでいる向きを「長さ1の矢印」にします。全員の矢印を足して、魚の数でわります。その矢印の長さが、「向きのそろい方」です。</p>
<ul>
<li>全員が同じ向き → 矢印は長さ1のまま → <b>1</b></li>
<li>右向きと左向きが半分ずつ → 矢印が打ち消し合う → <b>0</b></li>
<li>てんでバラバラ → <b>0に近い</b>数字</li>
</ul>
<p>このページでは、{K['O1']}より小さいと「バラバラ」、{K['O2']}以上だと「よくそろっている」と表示しています（分かれ目は、このページの設定です）。大きな魚を近づけたり、エサをまいたりすると、数字が下がって、しばらくするともどるようすが、グラフでわかります。</p>
<p>群れの研究では、{SRC['Y_COUZIN']}年の論文で、「1ぴき1ぴきのきまりを少し変えるだけで、群れ全体の動き方が大きく変わる」ことが、コンピューターのモデルで示されています。スライダーを少しずつ動かして、群れのようすが急に変わる所をさがしてみましょう。</p>

<h2>魚は、なぜ群れるの？ 研究で言われていること</h2>
<p>イワシのような小さな魚は、大きな群れを作ります。なぜ群れるのかについて、研究でわかってきたことを、表にしました。理由はひとつではなく、魚の種類や場面でもちがいます。</p>
{why_table()}
<p>このシミュレーターで、大きな魚が近づくと群れが割れてよけるのは、「大きな魚が近くに来たら、反対へにげる」という設定を入れているからです。{SRC['Y_PRED']}年の実験のおもしろい所は、えものが天敵に気づいてにげなくても、「仲間によって、向きをそろえる」だけで、おそわれにくくなった、という点です。</p>

<h2>魚の体のひみつ：側線・えら・うきぶくろ</h2>
{body_svg()}
<h3>側線（そくせん）：水の動きを感じる</h3>
<p>魚の体の横には、頭からしっぽのほうへ、点線のようなすじが走っています。これが<b>側線</b>です。皮ふの下にある感覚の器官で、水の動きやふるえを感じます。</p>
<p>{SRC['Y_BLIND']}年の実験では、セイスというタラのなかまの魚に、見えなくなる目かくしをしました。それでも、目かくしをした{SRC['SAITHE_TEST']}ひきは、{SRC['SAITHE_SCHOOL']}ひきの群れに入って、位置をたもって泳げました（反応の速さなどには、ちがいがありました）。いっぽう、目かくしをして、さらに側線を切った魚は、群れに入れませんでした。魚は、目と側線の両方を使って、仲間との位置を合わせていると考えられています。</p>
<h3>えら：水の中の酸素をとり入れる</h3>
<p>魚は、<b>えら</b>で息をしています。えらは、羽のような形のやわらかいつくりです。口から入った水が、えらの上を流れるときに、水の中の酸素をとり入れて、二酸化炭素を外に出します。えらの上を水が流れることが、酸素をたくさんとり入れるために大切です。</p>
<h3>うきぶくろ：うきしずみを調節する</h3>
<p><b>うきぶくろ</b>は、体の中にある、細長いふくろです。気体でふくらんだり、しぼんだりします。骨がかたい魚のなかま（硬骨魚：こうこつぎょ）の多くは、うきぶくろで、うきしずみを調節しています。ただし、大人のヒラメのなかまなど、うきぶくろを持たない魚もいます。</p>

<h2>使った数字</h2>
{const_table()}
<p>「画面の点」は、パソコンの画面での長さの単位（ピクセル）です。画面が小さいときは、魚も距離も同じ割合でちぢめています。</p>

<h2>たしかめクイズ</h2>
<div class="sm-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>海を、奥行きのない「平らな面」にしています。本物の群れは、上下・左右・前後の3つの向きに広がります。</li>
<li>魚はみんな同じ速さ・同じきまりで動きます。本物は、大きさ・元気さ・おなかのすき方で、1ぴきずつちがいます。</li>
<li>見える範囲は「決まった距離の中の仲間」で、真後ろだけ見えない設定です。本物の魚の目や側線の感じ方は、もっと複雑です。</li>
<li>大きな魚は、小さな魚を食べません。近づくと、にげるだけです。</li>
<li>エサは、近くの魚を引きよせるだけです。おなかがいっぱいになる、という計算はしていません。</li>
<li>水の流れ・明るさ・水温・つかれは、計算に入れていません。泳ぐ力の節約も、計算していません。</li>
<li>海の左右のはしは、つながっています。右のはしから出た魚は、左のはしから入ってきます。水面と海の底の近くでは、内がわへおす力をはたらかせています。</li>
<li>絵の魚は、イワシのような小さな魚をイメージしたものです。特定の種類を、正しく写した絵ではありません。</li>
</ul>

<h2>まとめ：かんたんなきまりから、ふくざつな動きが生まれる</h2>
<p>魚の群れは、だれかが命令しているわけではありません。「はなれる・そろえる・よる」というかんたんなきまりを、1ぴき1ぴきが守るだけで、全体として、生き物のような動きが生まれます。群れることには、天敵から身を守る・泳ぐ力を節約するなどのよい点があると、研究で言われています。そして魚は、目だけでなく、体の横の側線で水の動きを感じて、仲間との位置を合わせています。水族館でイワシなどの群れを見るときは、「どの魚も、となりの仲間しか見ていない」ことを思い出して、ながめてみてください。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "Craig Reynolds「Boids（Flocks, Herds, and Schools: a Distributed Behavioral Model）」作者の公式ページ " + a("https://www.red3d.com/cwr/boids/") +
    f" （{SRC['Y_MODEL']}年に、鳥の群れや魚の群れのような動きのコンピューターモデルを作った。きまりは separation（混み合いをさける）・alignment（近くの仲間の平均の向きに合わせる）・cohesion（近くの仲間の平均の位置へ向かう）の3つ。見るのは、決まった距離と角度の中にいる仲間だけ）",
    "Reynolds, C. W. (1987). Flocks, herds and schools: A distributed behavioral model. ACM SIGGRAPH Computer Graphics, 21(4), 25–34. " + a("https://doi.org/10.1145/37402.37406") +
    " （ボイドのモデルを発表した論文）",
    "Pitcher, T. J., Partridge, B. L., &amp; Wardle, C. S. (1976). A blind fish can school. Science, 194(4268), 963–965. " + a("https://doi.org/10.1126/science.982056") +
    f" （目かくしをしたセイス{SRC['SAITHE_TEST']}ひきは、{SRC['SAITHE_SCHOOL']}ひきの群れに入って泳げた。目かくしをして側線も切った魚は、群れに入れなかった。野生で目の見えない魚が群れられるとは考えにくいが、群れで泳ぐことに側線が役立っていることを示した）",
    "Ioannou, C. C., Guttal, V., &amp; Couzin, I. D. (2012). Predatory fish select for coordinated collective motion in virtual prey. Science, 337(6099), 1212–1215. " + a("https://doi.org/10.1126/science.1218919") +
    " （本物のブルーギルに、コンピューターで作ったえものをおそわせた実験。仲間に近づき、向きをそろえるえものは、まとまって動く群れになり、ほとんどおそわれなかった）",
    "Zhang, Y., &amp; Lauder, G. V. (2024). Energy conservation by collective movement in schooling fish. eLife, 12, RP90352. " + a("https://doi.org/10.7554/eLife.90352") +
    f" （ジャイアントダニオで、群れと1ぴきの使うエネルギーを直接測った。論文の一般向けの解説に、群れで泳いだ魚は使うエネルギーが{SRC['E_SAVE']}%少なく、速く泳いだあとの回復が{SRC['E_RECOVER']}%速かった、と書かれている。群れで動くことは、エサを見つける・子孫をのこす・天敵から身を守ることにも役立ちうる、とも書かれている）",
    "Couzin, I. D., Krause, J., James, R., Ruxton, G. D., &amp; Franks, N. R. (2002). Collective memory and spatial sorting in animal groups. Journal of Theoretical Biology, 218(1), 1–11. " + a("https://doi.org/10.1006/jtbi.2002.3065") +
    " （魚の群れなどのモデル。1ぴき1ぴきのきまりを少し変えるだけで、群れ全体の動き方が大きく変わることを示した）",
    "アメリカ・サウスカロライナ州 自然資源局「Fish - Anatomy」 " + a("https://www.dnr.sc.gov/fish/anatomy.html") +
    " （えらは、羽のようなつくりで、魚が水の中で息をできるようにする。うきぶくろは、空気でふくらんだりしぼんだりする細長い器官。側線は、水の中のふるえや動きを感じる）",
    "オーストラリア・西オーストラリア州 第一次産業・地域開発省「Fact Sheet: Fish Anatomy」 " + a("https://marinewaters.fish.wa.gov.au/resource/fish-anatomy/") +
    " （魚は、えらで水の中の酸素をとり入れ、二酸化炭素を出す。えらの上を水が流れることが大切。硬骨魚の多くは、うきしずみの調節のために、うきぶくろを持つ（大人のヒラメのなかまなどは例外）。側線は、体の横の皮ふの下を走る感覚の器官）",
    f"魚の速さ（1秒に{K['V0']}点）、きまりの力の強さと距離、見える範囲（{K['R0']}点）、真後ろの見えない範囲、大きな魚からにげる距離（{K['RP']}点）、エサに気づく距離（{K['RF']}点）、"
    f"魚の数（{K['N_PC']}ひき・{K['N_SP']}ひき）と自動調整のしかた、くらべる実験の条件、「向きのそろい方」のことばの分かれ目（{K['O1']}・{K['O2']}）は、このページで決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.sm-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.sm-h:first-child{margin-top:0}
.sm-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#e6f4fa;border:1.5px solid #9fd0e6;border-radius:12px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.sm-req b{color:#0b5f85;font-size:12.5px;white-space:nowrap}
.sm-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
#smWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #7fb6d1;background:#2f86b5}
#smMain{display:block;width:100%;aspect-ratio:16/10;touch-action:none;cursor:crosshair;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;outline-offset:-3px}
.sm-hud{position:absolute;left:8px;top:8px;font-weight:800;color:#fff;background:rgba(8,48,72,.78);border-radius:12px;padding:6px 12px 7px;line-height:1.25;pointer-events:none;white-space:nowrap}
.sm-hud small{display:block;font-size:11.5px;font-weight:700;opacity:.92}
.sm-hud b{font-size:28px;font-variant-numeric:tabular-nums}
.sm-hud i{display:block;font-style:normal;font-size:12px;color:#c5f0ff;min-height:1.2em}
.sm-ov{position:absolute;right:8px;top:8px;display:flex;gap:6px}
.sm-ov button{border:0;border-radius:999px;background:rgba(8,48,72,.78);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;cursor:pointer;min-height:38px}
.sm-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.sm-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.sm-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;gap:6px}
.sm-chips button.on{background:#e6f4fa;border-color:#2f86b5;color:#0b4f70}
.sm-chips button:disabled{opacity:.45;cursor:default}
.sm-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.sm-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:4px}
.sm-sum div{background:#e6f4fa;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.sm-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.sm-sum b{display:block;font-size:19px;color:#0b4f70;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.sm-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.sm-note{font-size:13.5px;color:var(--ink);background:#e6f4fa;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
#smGraph{display:block;width:100%;aspect-ratio:16/6;border-radius:14px;background:#f7fcfe;border:1px solid var(--line);margin-top:10px}
.sm-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px 18px;margin-top:6px}
.sm-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.sm-sl label b{font-size:13.5px;color:#0b5f85;font-variant-numeric:tabular-nums;text-align:right}
.sm-sl input[type=range]{width:100%;height:32px;accent-color:#2f86b5}
.sm-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.sm-ctrl .btn{width:auto;padding:11px 16px;min-height:46px}
.sm-ctrl .btn:disabled{opacity:.45;cursor:default}
.sm-tbl{overflow-x:auto;margin-top:10px}
.sm-tbl table{width:100%;border-collapse:collapse;font-size:13px;min-width:330px}
.sm-tbl th,.sm-tbl td{border:1px solid var(--line);padding:7px 8px;text-align:left}
.sm-tbl th{background:#e6f4fa;font-size:12px}
.sm-tbl td.n{text-align:right;font-variant-numeric:tabular-nums;font-weight:800;white-space:nowrap}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}
.article h3{font-size:16px;margin:18px 0 6px}
.sm-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.sm-quiz summary{cursor:pointer;font-weight:700}
.sm-quiz p{margin:8px 0 2px}
@media (max-width:760px){.sm-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#smMain{aspect-ratio:1/1}#smGraph{aspect-ratio:16/9}.sm-grid{grid-template-columns:1fr}.sm-ctrl .btn{padding:11px 13px}.sm-sum b{font-size:17px}.sm-hud b{font-size:24px}.sm-ov button{font-size:12px;padding:8px 10px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="sm-h">① 海をのぞく（エサをまく・大きな魚を動かす）</h2>
    <div id="smWrap">
      <canvas id="smMain" tabindex="0" aria-label="横から見た海の絵。たくさんの小さな魚が、群れになって泳いでいます。タップするとエサをまいたり、大きな魚を動かしたりできます"></canvas>
      <div class="sm-hud"><small>向きのそろい方</small><b id="smO">0.00</b><i id="smOW"></i></div>
      <div class="sm-ov"><button type="button" id="smPause" aria-pressed="false">⏸ とめる</button></div>
    </div>
    <div class="sm-chips" role="group" aria-label="タップしたときのはたらき">
      <span class="sm-lab">タップで</span>
      <button type="button" id="mFood" class="on" aria-pressed="true">🍤 エサをまく</button>
      <button type="button" id="mPred" aria-pressed="false">🐟 大きな魚を動かす</button>
      <button type="button" id="smPredOn" aria-pressed="true">大きな魚：いる</button>
    </div>
    <p class="sm-hint">👆 海の中を<b>タップ（クリック）</b>するとエサが落ちます。「大きな魚を動かす」にして<b>なぞる</b>と、大きな魚が指についてきます（絵の上では、ページは動きません）。</p>
    <p class="sm-note" id="smMsg" aria-live="polite">魚が、だんだん向きをそろえていきます。</p>

    <h2 class="sm-h">② いまの群れ</h2>
    <div class="sm-sum">
      <div><span>向きのそろい方（0〜1）</span><b id="rO">0.00</b><small id="rOW">—</small></div>
      <div><span>となりとのきょり</span><b id="rD">—</b><small>体の長さの何倍か（平均）</small></div>
      <div><span>魚の数</span><b id="rN">0ひき</b><small id="rNS">設定</small></div>
      <div><span>食べたエサ</span><b id="rE">0こ</b><small>まいたエサの数ではありません</small></div>
    </div>
    <canvas id="smGraph" aria-label="向きのそろい方が、時間とともにどう変わったかを表すグラフ"></canvas>
    <p class="sm-hint">グラフは、さいきんの約40秒ぶんの「向きのそろい方」です。1に近いほど、みんなが同じ向きに泳いでいます。たての線は、きまりを変えたときの印です。</p>

    <h2 class="sm-h">③ きまりを変える・消してみる</h2>
    <div class="sm-chips" role="group" aria-label="きまりを消してみる">
      <span class="sm-lab">きまりを消してみる</span>
      <button type="button" data-pre="1,1,1" class="on">3つともあり</button>
      <button type="button" data-pre="0,1,1">①はなれる なし</button>
      <button type="button" data-pre="1,0,1">②そろえる なし</button>
      <button type="button" data-pre="1,1,0">③よる なし</button>
      <button type="button" data-pre="0,0,0">ぜんぶなし</button>
    </div>
    <div class="sm-grid">
      <div class="sm-sl"><label for="sSep"><span>① はなれる（近すぎたらはなれる）</span><b id="vSep"></b></label><input type="range" id="sSep" min="0" max="3" step="0.1"></div>
      <div class="sm-sl"><label for="sAli"><span>② そろえる（となりと向きを合わせる）</span><b id="vAli"></b></label><input type="range" id="sAli" min="0" max="3" step="0.1"></div>
      <div class="sm-sl"><label for="sCoh"><span>③ よる（仲間のほうへよる）</span><b id="vCoh"></b></label><input type="range" id="sCoh" min="0" max="3" step="0.1"></div>
      <div class="sm-sl"><label for="sR"><span>👀 見える範囲</span><b id="vR"></b></label><input type="range" id="sR" step="1"></div>
      <div class="sm-sl"><label for="sN"><span>🐟 魚の数</span><b id="vN"></b></label><input type="range" id="sN" step="1"></div>
    </div>
    <div class="sm-ctrl">
      <button class="btn btn-ghost" id="smShuffle" type="button">↺ バラバラにして、やり直す</button>
      <button class="btn btn-primary" id="smCmp" type="button">⏩ 5つの条件をくらべる</button>
    </div>
    <div class="sm-tbl" id="smCmpBox" hidden>
      <table><thead><tr><th>条件</th><th>向きのそろい方</th><th>となりとのきょり</th><th>仲間が見えない魚</th></tr></thead><tbody id="smCmpBody"></tbody></table>
    </div>
    <p class="sm-hint" id="smCmpNote">「5つの条件をくらべる」は、同じはじまり方（魚__CN__ひき・見える範囲ははじめの値）から__CSEC__秒ぶん進めて、さいごの数字の平均を表にします。上の海とは別に、計算だけを行います。このページの<b>設定（めやす）</b>での1回の結果で、本物の魚を測った数字ではありません。</p>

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
  const K = __CONST__;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const TAU = Math.PI * 2;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const RM = !!(MQ && MQ.matches);
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const scaleOf = (w, h) => clamp(Math.sqrt(w * h) / K.UREF, K.UMIN, K.UMAX);

  // ---------- 群れの計算（絵とは切りはなしてある） ----------
  function mkWorld(n, seed, w, h) {
    const N = K.NMAX, F = () => new Float32Array(N);
    const W = { w, h, u: scaleOf(w, h), R: rng(seed), n: 0, x: F(), y: F(), vx: F(), vy: F(), nx: F(), ny: F(), ph: F(), sz: F(), fear: F(), next: new Int32Array(N), head: null,
      food: [], eaten: 0, pred: { on: false, x: w * 0.5, y: h * 0.45, vx: 0, vy: 0, tx: null, ty: null, wa: 0 }, t: 0, ord: 0, nnd: 0, alone: 0, mx: w / 2, my: h / 2 };
    setN(W, n); measure(W); return W;
  }
  function spawn(W, i) {
    const R = W.R, a = R() * TAU, v = K.V0 * W.u;
    W.x[i] = (0.06 + R() * 0.88) * W.w; W.y[i] = (0.07 + R() * 0.76) * W.h; W.vx[i] = Math.cos(a) * v; W.vy[i] = Math.sin(a) * v; W.ph[i] = R() * TAU; W.sz[i] = 0.85 + R() * 0.3; W.fear[i] = 0;
  }
  function setN(W, n) { n = clamp(Math.round(n), K.NMIN, K.NMAX); for (let i = W.n; i < n; i++) spawn(W, i); W.n = n; }
  function shuffle(W) { const n = W.n; W.n = 0; setN(W, n); W.food.length = 0; measure(W); }
  function measure(W) { let sx = 0, sy = 0; for (let i = 0; i < W.n; i++) { const s = Math.hypot(W.vx[i], W.vy[i]) || 1e-6; sx += W.vx[i] / s; sy += W.vy[i] / s; } W.ord = W.n ? Math.hypot(sx, sy) / W.n : 0; }

  function step(W, P, dt) {
    const n = W.n, u = W.u, x = W.x, y = W.y, vx = W.vx, vy = W.vy, nx = W.nx, ny = W.ny, R = W.R;
    const Rv = P.r * u, Rs = K.RS * u, Rm = Math.max(Rv, Rs), Rm2 = Rm * Rm, Rv2 = Rv * Rv, v0 = K.V0 * u;
    const cs0 = Math.max(Rm, 8), gw = Math.max(1, Math.floor(W.w / cs0)), cs = W.w / gw, gh = Math.floor(W.h / cs) + 1, nc = Math.min(3, gw), hw = W.w / 2;
    if (!W.head || W.head.length < gw * gh) W.head = new Int32Array(gw * gh);
    const head = W.head, next = W.next; head.fill(-1, 0, gw * gh);
    for (let i = 0; i < n; i++) { const c = clamp(Math.floor(x[i] / cs), 0, gw - 1) + clamp(Math.floor(y[i] / cs), 0, gh - 1) * gw; next[i] = head[c]; head[c] = i; }
    const pr = W.pred, RP = K.RP * u, RF = K.RF * u, RF2 = RF * RF, eat = K.EAT * u, food = W.food;
    const m = K.WM * u, top = 0, bot = W.h * 0.9;
    let sx = 0, sy = 0, dS = 0, dC = 0, al = 0, mx = 0, my = 0;
    for (let i = 0; i < n; i++) {
      const xi = x[i], yi = y[i], sp = Math.hypot(vx[i], vy[i]) || 1e-6, hx = vx[i] / sp, hy = vy[i] / sp;
      let sepx = 0, sepy = 0, avx = 0, avy = 0, cx = 0, cy = 0, cnt = 0, near = 1e9;
      const gx = clamp(Math.floor(xi / cs), 0, gw - 1), gy = clamp(Math.floor(yi / cs), 0, gh - 1);
      for (let yy = Math.max(0, gy - 1); yy <= Math.min(gh - 1, gy + 1); yy++) for (let k = 0; k < nc; k++) {
        for (let j = head[(gx - 1 + k + gw) % gw + yy * gw]; j >= 0; j = next[j]) {
          if (j === i) continue;
          let dx = x[j] - xi; if (dx > hw) dx -= W.w; else if (dx < -hw) dx += W.w;
          const dy = y[j] - yi, d2 = dx * dx + dy * dy; if (d2 > Rm2) continue;
          const d = Math.sqrt(d2) || 1e-4; if (d < near) near = d;
          if (d < Rs) { const f = (Rs - d) / Rs; sepx -= dx / d * f; sepy -= dy / d * f; }
          if (d2 <= Rv2 && (dx * hx + dy * hy) / d >= K.BLIND) { avx += vx[j]; avy += vy[j]; cx += dx; cy += dy; cnt++; }
        }
      }
      let fx = sepx * P.sep * K.AS * u, fy = sepy * P.sep * K.AS * u;
      if (cnt) { fx += (avx / cnt - vx[i]) * P.ali * K.AA + cx / cnt * P.coh * K.AC; fy += (avy / cnt - vy[i]) * P.ali * K.AA + cy / cnt * P.coh * K.AC; } else al++;
      if (near < 1e8) { dS += near; dC++; }
      if (yi < top + m) fy += (top + m - yi) / m * K.AW * u; else if (yi > bot - m) fy -= (yi - (bot - m)) / m * K.AW * u;
      let fear = W.fear[i];
      if (pr.on) { const dx = xi - pr.x, dy = yi - pr.y, d = Math.hypot(dx, dy) || 1e-4; if (d < RP) { const f = 1 - d / RP; fx += dx / d * f * K.AP * u; fy += dy / d * f * K.AP * u; fear = Math.max(fear, Math.min(1, f * 2)); } }
      if (food.length) {
        let bj = -1, bd = RF2; for (let j = 0; j < food.length; j++) { const dx = food[j].x - xi, dy = food[j].y - yi, d2 = dx * dx + dy * dy; if (d2 < bd) { bd = d2; bj = j; } }
        if (bj >= 0) { const d = Math.sqrt(bd) || 1e-4; if (d < eat) { food.splice(bj, 1); W.eaten++; } else { fx += (food[bj].x - xi) / d * K.AF * u; fy += (food[bj].y - yi) / d * K.AF * u; } }
      }
      fx += (R() - 0.5) * 2 * K.AN * u; fy += (R() - 0.5) * 2 * K.AN * u - vy[i] * K.DY;
      let ax = vx[i] + fx * dt, ay = vy[i] + fy * dt, s = Math.hypot(ax, ay) || 1e-6;
      const boost = 1 + K.FB * fear, s2 = clamp(s + (v0 * boost - s) * Math.min(1, K.SR * dt), K.VMIN * v0, K.VMAX * v0 * boost);
      ax *= s2 / s; ay *= s2 / s; nx[i] = ax; ny[i] = ay; W.fear[i] = Math.max(0, fear - dt / K.TFEAR);
      sx += ax / s2; sy += ay / s2; mx += xi; my += yi;
    }
    for (let i = 0; i < n; i++) { vx[i] = nx[i]; vy[i] = ny[i]; x[i] = (x[i] + vx[i] * dt + W.w) % W.w; y[i] = clamp(y[i] + vy[i] * dt, 2, W.h * 0.93); W.ph[i] += dt * (7 + Math.hypot(vx[i], vy[i]) / (v0 || 1) * 9); }
    W.ord = n ? Math.hypot(sx, sy) / n : 0; W.nnd = dC ? dS / dC : 0; W.alone = n ? al / n : 0; W.mx = n ? mx / n : W.w / 2; W.my = n ? my / n : W.h / 2;
    for (let j = food.length - 1; j >= 0; j--) { const f = food[j]; f.life -= dt; if (f.y < W.h * 0.88) f.y += K.FS * u * dt; f.x += Math.sin(W.t * 2 + f.s) * 4 * u * dt; if (f.life <= 0) food.splice(j, 1); }
    if (pr.on) {
      const pm = K.PL * u * 0.5;
      if (pr.tx !== null) { let dvx = (pr.tx - pr.x) * K.PK, dvy = (pr.ty - pr.y) * K.PK; const s = Math.hypot(dvx, dvy), mxs = K.PVD * v0; if (s > mxs) { dvx *= mxs / s; dvy *= mxs / s; } pr.vx += (dvx - pr.vx) * Math.min(1, 8 * dt); pr.vy += (dvy - pr.vy) * Math.min(1, 8 * dt); }
      else { pr.wa += dt; const tx = W.w * (0.5 + 0.36 * Math.cos(pr.wa * 0.21)), ty = W.h * (0.42 + 0.26 * Math.sin(pr.wa * 0.34)), dx = tx - pr.x, dy = ty - pr.y, d = Math.hypot(dx, dy) || 1e-4, sp = K.PV * v0; pr.vx += (dx / d * sp - pr.vx) * Math.min(1, 1.2 * dt); pr.vy += (dy / d * sp - pr.vy) * Math.min(1, 1.2 * dt); }
      pr.x = clamp(pr.x + pr.vx * dt, pm, W.w - pm); pr.y = clamp(pr.y + pr.vy * dt, pm * 0.5, W.h * 0.86);
    }
    W.t += dt;
  }
  function addFood(W, x, y, k) { for (let i = 0; i < k; i++) { if (W.food.length >= K.FMAX) W.food.shift(); W.food.push({ x: clamp(x + (W.R() - 0.5) * 26 * W.u, 6, W.w - 6), y: clamp(y + (W.R() - 0.5) * 18 * W.u, 6, W.h * 0.86), life: K.FL, s: W.R() * TAU }); } }

  // ---------- 画面 ----------
  const cv = $('smMain'), g = cv.getContext('2d'), gc = $('smGraph');
  const small = Math.min(window.innerWidth, window.innerHeight) < 700 || (navigator.hardwareConcurrency || 4) <= 4;
  const P = { sep: K.SEP0, ali: K.ALI0, coh: K.COH0, r: K.R0 };
  let dpr = 1, W = null, bg = null, mode = 'food', running = !RM, visible = true, raf = 0, last = 0, autoN = true, emaDt = 1 / 60, slowT = 0, autoCut = 0;
  const hist = [], marks = []; let gAcc = 0, uiAcc = 0, wordPrev = '';
  const deco = { weeds: [], bub: [], rays: [] };
  const DR = rng(7);
  for (let i = 0; i < 7; i++) deco.weeds.push({ x: 0.05 + DR() * 0.9, h: 0.1 + DR() * 0.12, p: DR() * TAU, c: DR() < 0.5 ? '#2f9e6b' : '#1f8a70' });
  for (let i = 0; i < 16; i++) deco.bub.push({ x: DR(), y: DR(), r: 1 + DR() * 2.2, v: 0.03 + DR() * 0.05 });
  for (let i = 0; i < 4; i++) deco.rays.push({ x: 0.1 + i * 0.25 + DR() * 0.08, w: 0.05 + DR() * 0.06, p: DR() * TAU });

  function size() {
    const r = cv.getBoundingClientRect(), w = Math.max(200, Math.round(r.width)), h = Math.max(160, Math.round(r.height));
    dpr = Math.min(2, window.devicePixelRatio || 1);
    if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); bg = null; }
    if (!W) { W = mkWorld(small ? K.N_SP : K.N_PC, (Date.now() & 0xffffff) || 1, w, h); W.pred.on = true; }
    else if (W.w !== w || W.h !== h) { const kx = w / W.w, ky = h / W.h, ku = scaleOf(w, h) / W.u; for (let i = 0; i < K.NMAX; i++) { W.x[i] *= kx; W.y[i] *= ky; W.vx[i] *= ku; W.vy[i] *= ku; } for (const f of W.food) { f.x *= kx; f.y *= ky; } W.pred.x *= kx; W.pred.y *= ky; W.w = w; W.h = h; W.u *= ku; bg = null; }
  }
  function mkBg() {
    bg = document.createElement('canvas'); bg.width = cv.width; bg.height = cv.height; const b = bg.getContext('2d'), w = bg.width, h = bg.height;
    const gr = b.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#9fdcf2'); gr.addColorStop(0.35, '#4fa9d3'); gr.addColorStop(1, '#1d6593'); b.fillStyle = gr; b.fillRect(0, 0, w, h);
    b.fillStyle = '#e2cf9c'; b.beginPath(); b.moveTo(0, h); b.lineTo(0, h * 0.93); for (let i = 0; i <= 12; i++) b.lineTo(w * i / 12, h * (0.925 + 0.012 * Math.sin(i * 1.7))); b.lineTo(w, h); b.closePath(); b.fill();
    b.fillStyle = 'rgba(120,96,52,.28)'; const r = rng(11); for (let i = 0; i < 60; i++) b.fillRect(r() * w, h * (0.945 + r() * 0.05), 2 * dpr, 1.2 * dpr);
    b.fillStyle = '#6f7f8c'; for (const [px, pw] of [[0.16, 0.05], [0.71, 0.07], [0.9, 0.04]]) { b.beginPath(); b.ellipse(w * px, h * 0.94, w * pw, h * 0.035, 0, Math.PI, TAU); b.fill(); }
  }
  function fishAt(x, y, vx, vy, L, wag, cB, cBack, cTail) {
    const s = Math.hypot(vx, vy) || 1, c = vx / s, sn = vy / s, f = c < 0 ? -1 : 1;
    g.setTransform(dpr * c, dpr * sn, -dpr * sn * f, dpr * c * f, dpr * x, dpr * y);
    g.fillStyle = cTail; g.beginPath(); g.moveTo(-L * 0.36, 0); g.lineTo(-L * 0.62, -L * 0.2 + wag); g.lineTo(-L * 0.54, wag * 0.6); g.lineTo(-L * 0.62, L * 0.2 + wag); g.closePath(); g.fill();
    g.fillStyle = cB; g.beginPath(); g.ellipse(0, 0, L * 0.44, L * 0.15, 0, 0, TAU); g.fill();
    g.fillStyle = cBack; g.beginPath(); g.ellipse(0, -L * 0.02, L * 0.42, L * 0.12, 0, Math.PI, TAU); g.fill();
    g.fillStyle = '#12303f'; g.fillRect(L * 0.27, -L * 0.07, Math.max(1.2, L * 0.07), Math.max(1.2, L * 0.07));
  }
  function draw() {
    if (!bg) mkBg();
    const w = W.w, h = W.h, u = W.u, t = W.t;
    g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(bg, 0, 0); g.setTransform(dpr, 0, 0, dpr, 0, 0);
    for (const r of deco.rays) { const x0 = (r.x + Math.sin(t * 0.25 + r.p) * 0.02) * w, ww = r.w * w; g.fillStyle = 'rgba(255,255,255,.07)'; g.beginPath(); g.moveTo(x0, 0); g.lineTo(x0 + ww, 0); g.lineTo(x0 + ww * 2.4 - w * 0.12, h * 0.92); g.lineTo(x0 - w * 0.12, h * 0.92); g.closePath(); g.fill(); }
    g.lineCap = 'round';
    for (const s of deco.weeds) { const bx = s.x * w, by = h * 0.94, hh = s.h * h, sw = Math.sin(t * 0.9 + s.p) * 9 * u; g.strokeStyle = s.c; g.lineWidth = 4 * u; g.beginPath(); g.moveTo(bx, by); g.quadraticCurveTo(bx - sw * 0.6, by - hh * 0.5, bx + sw, by - hh); g.stroke(); g.lineWidth = 3 * u; g.beginPath(); g.moveTo(bx + 5 * u, by); g.quadraticCurveTo(bx + 5 * u + sw * 0.5, by - hh * 0.35, bx + 9 * u - sw * 0.7, by - hh * 0.68); g.stroke(); }
    g.fillStyle = 'rgba(255,255,255,.35)'; for (const b of deco.bub) { g.beginPath(); g.arc(b.x * w + Math.sin(t * 1.3 + b.y * 20) * 3, h * 0.93 * (1 - ((b.y + t * b.v) % 1)), b.r * u, 0, TAU); g.fill(); }
    for (const f of W.food) { g.globalAlpha = Math.min(1, f.life / 2); g.fillStyle = '#f08c2e'; g.beginPath(); g.arc(f.x, f.y, 2.6 * u + 0.6, 0, TAU); g.fill(); g.fillStyle = '#ffd08a'; g.beginPath(); g.arc(f.x - 0.7, f.y - 0.7, 1 * u, 0, TAU); g.fill(); } g.globalAlpha = 1;
    const L0 = K.BL * u;
    for (let i = 0; i < W.n; i++) { const L = L0 * W.sz[i], fr = W.fear[i]; fishAt(W.x[i], W.y[i], W.vx[i], W.vy[i], L, Math.sin(W.ph[i]) * L * 0.11, fr > 0.3 ? '#f4f9fc' : '#dbe8f0', '#3f7697', '#86adc6'); }
    const pr = W.pred;
    if (pr.on) {
      const L = K.PL * u, pvx = Math.abs(pr.vx) + Math.abs(pr.vy) < 1 ? 1 : pr.vx, wag = Math.sin(t * 5) * L * 0.07;
      const s = Math.hypot(pvx, pr.vy) || 1, c = pvx / s, sn = clamp(pr.vy / s, -0.5, 0.5), cc = Math.sign(c || 1) * Math.sqrt(1 - sn * sn);
      fishAt(pr.x, pr.y, cc, sn, L, wag, '#e9eef2', '#41586a', '#56707f');
      g.fillStyle = '#41586a'; g.beginPath(); g.moveTo(-L * 0.08, -L * 0.13); g.lineTo(L * 0.02, -L * 0.27); g.lineTo(L * 0.14, -L * 0.13); g.closePath(); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.arc(L * 0.3, -L * 0.045, L * 0.035, 0, TAU); g.fill(); g.fillStyle = '#12303f'; g.beginPath(); g.arc(L * 0.305, -L * 0.045, L * 0.018, 0, TAU); g.fill();
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
      if (mode === 'pred' && pr.tx === null) { g.strokeStyle = 'rgba(255,255,255,.55)'; g.lineWidth = 1.5; g.setLineDash([5, 5]); g.beginPath(); g.arc(pr.x, pr.y, K.RP * u, 0, TAU); g.stroke(); g.setLineDash([]); }
    }
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (!running) { g.fillStyle = 'rgba(8,48,72,.35)'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.font = '800 16px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('とまっています（▶ うごかす）', w / 2, h / 2); }
  }
  function fit(c) { const r = c.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1), w = Math.max(120, Math.round(r.width)), h = Math.max(60, Math.round(r.height)); if (c.width !== Math.round(w * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x]; }
  function drawGraph() {
    const [w, h, x] = fit(gc), L = 34, Rm = 10, T = 12, B = 22, pw = w - L - Rm, ph = h - T - B, NP = Math.round(K.GSEC / K.GDT), X = i => L + i / (NP - 1) * pw, Y = v => T + (1 - v) * ph;
    x.clearRect(0, 0, w, h); x.font = '700 11px ' + FONT; x.textBaseline = 'middle';
    x.fillStyle = 'rgba(47,134,181,.08)'; x.fillRect(L, Y(1), pw, Y(K.O2) - Y(1));
    for (const v of [0, 0.5, 1]) { const y = Y(v); x.strokeStyle = v ? '#d5e6ee' : '#9db7c5'; x.lineWidth = 1; x.beginPath(); x.moveTo(L, y); x.lineTo(w - Rm, y); x.stroke(); x.fillStyle = '#4f6b7a'; x.textAlign = 'right'; x.fillText(v.toFixed(1), L - 5, y); }
    x.textAlign = 'center'; x.textBaseline = 'top'; x.fillStyle = '#4f6b7a'; x.fillText(K.GSEC + '秒前', L + 16, h - B + 5); x.fillText('いま', w - Rm - 10, h - B + 5);
    const off = NP - hist.length;
    x.textAlign = 'left'; for (const m of marks) { const xx = X(m.i + off); if (xx < L) continue; x.strokeStyle = '#e8590c'; x.setLineDash([3, 3]); x.beginPath(); x.moveTo(xx, T); x.lineTo(xx, T + ph); x.stroke(); x.setLineDash([]); x.fillStyle = '#b6460a'; const tw = x.measureText(m.s).width; x.fillText(m.s, Math.min(xx + 3, w - Rm - tw), T + 1); }
    if (hist.length > 1) { x.strokeStyle = '#0b6fa0'; x.lineWidth = 2.4; x.lineJoin = 'round'; x.beginPath(); for (let i = 0; i < hist.length; i++) { const xx = X(i + off), yy = Y(hist[i]); i ? x.lineTo(xx, yy) : x.moveTo(xx, yy); } x.stroke(); x.fillStyle = '#0b6fa0'; x.beginPath(); x.arc(X(NP - 1), Y(hist[hist.length - 1]), 4, 0, TAU); x.fill(); }
  }
  const word = o => o < K.O1 ? 'バラバラ' : o < K.O2 ? 'すこしそろっている' : 'よくそろっている';
  function mark(s) { marks.push({ i: hist.length - 1, s }); if (marks.length > 8) marks.shift(); }
  function sample(dt) {
    gAcc += dt; let ch = false;
    while (gAcc >= K.GDT) { gAcc -= K.GDT; hist.push(W.ord); if (hist.length > Math.round(K.GSEC / K.GDT)) { hist.shift(); for (const m of marks) m.i--; while (marks.length && marks[0].i < 0) marks.shift(); } ch = true; }
    return ch;
  }
  function ui(force) {
    const o = W.ord, wd = word(o);
    $('smO').textContent = o.toFixed(2); $('smOW').textContent = wd; $('rO').textContent = o.toFixed(2); $('rOW').textContent = wd;
    $('rD').textContent = W.nnd > 0 ? (W.nnd / (K.BL * W.u)).toFixed(1) + '倍' : '—';
    $('rN').textContent = W.n + 'ひき'; $('rNS').textContent = autoCut ? '重くならないよう自動でへらしました' : (small ? 'スマホ向けのはじめの数' : 'はじめの数は設定');
    $('rE').textContent = W.eaten + 'こ';
    if (force) { $('vSep').textContent = P.sep.toFixed(1) + (P.sep === 0 ? '（なし）' : ''); $('vAli').textContent = P.ali.toFixed(1) + (P.ali === 0 ? '（なし）' : ''); $('vCoh').textContent = P.coh.toFixed(1) + (P.coh === 0 ? '（なし）' : ''); $('vR').textContent = '体の長さの約' + (P.r / K.BL).toFixed(1) + '倍'; $('vN').textContent = W.n + 'ひき'; $('sSep').value = P.sep; $('sAli').value = P.ali; $('sCoh').value = P.coh; $('sR').value = P.r; $('sN').value = W.n;
      const key = [P.sep > 0 ? 1 : 0, P.ali > 0 ? 1 : 0, P.coh > 0 ? 1 : 0].join(','); document.querySelectorAll('[data-pre]').forEach(b => b.classList.toggle('on', b.dataset.pre === key)); }
  }
  const msg = s => { $('smMsg').textContent = s; };
  function perf(real) {
    if (!autoN) return; emaDt += (real - emaDt) * 0.06;
    if (emaDt > 1 / K.FPSLOW) slowT += real; else slowT = Math.max(0, slowT - real * 2);
    if (slowT > K.SLOWT && W.n > K.NFLOOR) { const n2 = Math.max(K.NFLOOR, Math.floor(W.n * K.NCUT)); W.n = n2; autoCut++; slowT = 0; emaDt = 1 / 60; ui(true); msg('動きが重くならないように、魚の数を' + n2 + 'ひきに自動で調整しました。'); }
  }
  function frame(ts) {
    raf = 0; if (!running || !visible) return;
    const real = Math.min(0.25, Math.max(0.001, (ts - last) / 1000)); last = ts; const dt = Math.min(real, 1 / 30);
    step(W, P, dt); const ch = sample(dt); draw(); uiAcc += dt; if (uiAcc > 0.2) { uiAcc = 0; ui(false); } if (ch) drawGraph(); perf(real);
    raf = requestAnimationFrame(frame);
  }
  function start() { if (!raf && running && visible) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  function setRun(v) { running = v; const b = $('smPause'); b.textContent = v ? '⏸ とめる' : '▶ うごかす'; b.setAttribute('aria-pressed', String(!v)); if (v) start(); else draw(); }
  $('smPause').addEventListener('click', () => setRun(!running));
  document.addEventListener('visibilitychange', () => { visible = !document.hidden; if (visible) start(); });
  if ('IntersectionObserver' in window) { let inView = true; new IntersectionObserver(es => { inView = es[0].isIntersecting; visible = inView && !document.hidden; if (visible) start(); }).observe(cv); }

  // ---------- そうさ ----------
  function setMode(m) { mode = m; $('mFood').classList.toggle('on', m === 'food'); $('mPred').classList.toggle('on', m === 'pred'); $('mFood').setAttribute('aria-pressed', String(m === 'food')); $('mPred').setAttribute('aria-pressed', String(m === 'pred')); if (m === 'pred') setPred(true); if (!running) draw(); }
  function setPred(on) { W.pred.on = on; if (!on) W.pred.tx = null; const b = $('smPredOn'); b.textContent = on ? '大きな魚：いる' : '大きな魚：いない'; b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); if (!on && mode === 'pred') setMode('food'); if (!running) draw(); }
  $('mFood').addEventListener('click', () => { setMode('food'); msg('海の中をタップすると、エサが落ちます。近くの魚が気づいて、集まってきます。'); });
  $('mPred').addEventListener('click', () => { setMode('pred'); msg('海の中をなぞると、大きな魚が指についてきます。群れが割れて、よけるようすを見てみましょう。'); });
  $('smPredOn').addEventListener('click', () => { setPred(!W.pred.on); msg(W.pred.on ? '大きな魚が、ひとりでゆっくり泳ぎます。近づくと、小さな魚はにげます。' : '大きな魚を、海から出しました。'); });
  const pos = e => { const r = cv.getBoundingClientRect(); return [clamp(e.clientX - r.left, 0, r.width) * W.w / r.width, clamp(e.clientY - r.top, 0, r.height) * W.h / r.height]; };
  let down = false, lastDrop = 0, firstFood = true;
  function act(e, first) {
    const [x, y] = pos(e);
    if (mode === 'pred') { W.pred.on = true; W.pred.tx = x; W.pred.ty = Math.min(y, W.h * 0.86); }
    else { const tm = performance.now(); if (first || tm - lastDrop > 110) { addFood(W, x, y, first ? K.FDROP : 1); lastDrop = tm; if (firstFood) { firstFood = false; msg('エサをまきました。エサに気づく魚と、気づかない魚がいます（気づく距離は設定です）。'); } } }
    if (!running) draw();
  }
  cv.addEventListener('pointerdown', e => { down = true; try { cv.setPointerCapture(e.pointerId); } catch (_) {} act(e, true); e.preventDefault(); });
  cv.addEventListener('pointermove', e => { if (down) act(e, false); });
  const up = () => { down = false; W.pred.tx = null; };
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); cv.addEventListener('lostpointercapture', up);
  cv.addEventListener('contextmenu', e => e.preventDefault());
  cv.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); addFood(W, W.w * (0.2 + W.R() * 0.6), W.h * 0.15, K.FDROP); if (!running) draw(); } });

  $('sSep').max = $('sAli').max = $('sCoh').max = K.WMAX; $('sR').min = K.RMIN; $('sR').max = K.RMAX; $('sN').min = K.NMIN; $('sN').max = K.NMAX;
  const bind = (id, fn) => $(id).addEventListener('input', e => { fn(+e.target.value); ui(true); if (!running) draw(); });
  bind('sSep', v => { P.sep = v; }); bind('sAli', v => { P.ali = v; }); bind('sCoh', v => { P.coh = v; }); bind('sR', v => { P.r = v; });
  bind('sN', v => { setN(W, v); autoN = false; autoCut = 0; });
  for (const id of ['sSep', 'sAli', 'sCoh', 'sR', 'sN']) $(id).addEventListener('change', () => mark({ sSep: '①', sAli: '②', sCoh: '③', sR: '範囲', sN: '数' }[id] + 'を変えた'));
  const PRE = { '1,1,1': ['3つともあり', 'きまりを3つとも入れました。だんだん群れにもどります。'], '0,1,1': ['①なし', '「はなれる」を消しました。魚どうしが、重なるくらい近づきます。'], '1,0,1': ['②なし', '「そろえる」を消しました。集まるけれど、向きはそろいません。'], '1,1,0': ['③なし', '「よる」を消しました。向きはそろいますが、となりとのきょりが広がっていきます。'], '0,0,0': ['ぜんぶなし', 'きまりを全部消しました。それぞれが好きな向きに泳ぎます。'] };
  function preset(key) { const a = key.split(',').map(Number); P.sep = a[0] * K.SEP0; P.ali = a[1] * K.ALI0; P.coh = a[2] * K.COH0; mark(PRE[key][0]); msg(PRE[key][1]); ui(true); drawGraph(); }
  document.querySelectorAll('[data-pre]').forEach(b => b.addEventListener('click', () => preset(b.dataset.pre)));
  $('smShuffle').addEventListener('click', () => { shuffle(W); mark('やり直し'); msg('魚をバラバラにしました。向きのそろい方が、0に近い所から上がっていくか、見てみましょう。'); ui(true); draw(); drawGraph(); });

  // ---------- くらべる実験（上の海とは別に、計算だけ行う） ----------
  const CONDS = [['3つともあり', 1, 1, 1], ['① はなれる なし', 0, 1, 1], ['② そろえる なし', 1, 0, 1], ['③ よる なし', 1, 1, 0], ['ぜんぶなし', 0, 0, 0]];
  function runCond(c) {
    const W2 = mkWorld(K.CN, K.CSEED, K.CW, K.CH), P2 = { sep: c[1] * K.SEP0, ali: c[2] * K.ALI0, coh: c[3] * K.COH0, r: K.R0 }; let so = 0, sd = 0, cd = 0, sa = 0;
    for (let k = 0; k < K.CSTEPS; k++) { step(W2, P2, 1 / 60); if (k >= K.CSTEPS - K.CAVG) { so += W2.ord; sa += W2.alone; if (W2.nnd > 0) { sd += W2.nnd; cd++; } } }
    return { name: c[0], o: so / K.CAVG, d: cd ? sd / cd / (K.BL * W2.u) : null, alone: sa / K.CAVG };
  }
  let cmpRes = null;
  function showCmp(res) { $('smCmpBox').hidden = false; $('smCmpBody').innerHTML = res.map(r => '<tr><td>' + r.name + '</td><td class="n">' + r.o.toFixed(2) + '（' + word(r.o) + '）</td><td class="n">' + (r.d === null ? '—' : '体の長さの' + r.d.toFixed(1) + '倍') + '</td><td class="n">' + (r.alone * 100).toFixed(0) + '%</td></tr>').join(''); }
  $('smCmp').addEventListener('click', () => {
    const b = $('smCmp'); b.disabled = true; const res = []; let i = 0;
    const next = () => { if (i < CONDS.length) { b.textContent = '計算中… ' + (i + 1) + '/' + CONDS.length; setTimeout(() => { res.push(runCond(CONDS[i++])); next(); }, 30); } else { cmpRes = res; showCmp(res); b.disabled = false; b.textContent = '⏩ 5つの条件をくらべる'; msg('くらべた結果を、下の表に出しました（このページの設定での1回の結果です）。'); } };
    next();
  });

  // ---------- シェア ----------
  const shareText = () => '魚' + W.n + 'ひきの群れ：向きのそろい方 ' + W.ord.toFixed(2) + '（' + word(W.ord) + '）。きまりは「はなれる・そろえる・よる」の3つだけ｜魚の群れシミュレーター';
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { size(); draw(); drawGraph(); }, 120); });
  size(); hist.push(W.ord); ui(true); draw(); drawGraph();
  if (RM) { setRun(false); msg('動きをへらす設定になっているので、とめた状態ではじめています。「▶ うごかす」で動きます。'); } else start();

  // ---------- テスト用 ----------
  window.__t = {
    K,
    set(o) { o = o || {}; if (o.sep !== undefined) P.sep = clamp(+o.sep, 0, K.WMAX); if (o.ali !== undefined) P.ali = clamp(+o.ali, 0, K.WMAX); if (o.coh !== undefined) P.coh = clamp(+o.coh, 0, K.WMAX); if (o.r !== undefined) P.r = clamp(+o.r, K.RMIN, K.RMAX); if (o.n !== undefined) { setN(W, +o.n); autoN = false; } if (o.pred !== undefined) setPred(!!o.pred); ui(true); draw(); return this.s; },
    order() { return +W.ord.toFixed(4); },
    seed(s, n) { const pon = W.pred.on; W = mkWorld(n || W.n, s || 1, W.w, W.h); W.pred.on = pon; hist.length = 0; marks.length = 0; ui(true); draw(); drawGraph(); return this.order(); },
    run(steps, dt) { for (let i = 0; i < (steps || 1); i++) { step(W, P, dt || 1 / 60); sample(dt || 1 / 60); } ui(true); draw(); drawGraph(); return this.order(); },
    avg(steps, dt) { let s = 0; for (let i = 0; i < steps; i++) { step(W, P, dt || 1 / 60); s += W.ord; } ui(true); draw(); return +(s / steps).toFixed(4); },
    food(x, y, k) { addFood(W, x * W.w, y * W.h, k || K.FDROP); draw(); return W.food.length; },
    pred(x, y) { setPred(true); W.pred.x = x * W.w; W.pred.y = y * W.h; W.pred.tx = null; draw(); return this.s.pred; },
    mode(m) { setMode(m); return mode; }, pause(v) { setRun(!v); return running; }, shuffle() { shuffle(W); ui(true); draw(); return this.order(); },
    compare() { cmpRes = CONDS.map(runCond); showCmp(cmpRes); return cmpRes.map(r => ({ name: r.name, o: +r.o.toFixed(4), d: r.d === null ? null : +r.d.toFixed(3), alone: +r.alone.toFixed(4) })); },
    auto(v) { autoN = !!v; return autoN; },
    get s() { let inb = true, fear = 0; for (let i = 0; i < W.n; i++) { if (!(W.x[i] >= 0 && W.x[i] <= W.w && W.y[i] >= 0 && W.y[i] <= W.h) || !isFinite(W.vx[i])) inb = false; if (W.fear[i] > 0.3) fear++; }
      return { n: W.n, sep: P.sep, ali: P.ali, coh: P.coh, r: P.r, order: +W.ord.toFixed(4), nnd: W.nnd > 0 ? +(W.nnd / (K.BL * W.u)).toFixed(3) : null, alone: +W.alone.toFixed(4), eaten: W.eaten, food: W.food.length, pred: { on: W.pred.on, x: +(W.pred.x / W.w).toFixed(3), y: +(W.pred.y / W.h).toFixed(3) }, fear, inBounds: inb, w: W.w, h: W.h, u: +W.u.toFixed(3), small, autoN, autoCut, mode, running, reducedMotion: RM, hist: hist.length, marks: marks.map(m => m.s), hud: $('smO').textContent + ' ' + $('smOW').textContent, msg: $('smMsg').textContent, share: shareText() }; },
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
    js = JS.replace("__CONST__", json.dumps(K, ensure_ascii=False))
    body = BODY.replace("__CN__", str(K["CN"])).replace("__CSEC__", str(STEPS_SEC))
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
    <p class="sm-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
    <p class="sm-note" style="font-weight:400">{esc(NOTE)}</p>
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
