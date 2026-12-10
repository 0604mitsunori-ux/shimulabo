# -*- coding: utf-8 -*-
"""果物電池シミュレーター（2026-12-10・リクエスト「果実でどれだけ電気が生まれる？」受付番号 cfbc929b2c）
   sims/kajitsu-denchi/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_kajitsu_denchi.py
   ① 実験台（果物・金属板2枚・直列/並列・つなぐ道具・電圧計/電流計・電子の流れ・果汁の中の拡大）
   ② 予想してから試す実験カード ③ 道具ごとの「何個いる？」表
   数値の出典はページ下の「参考にした資料」。このページで決めた値は「設定（めやす）」と書く。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "kajitsu-denchi"
NAME = "果物電池シミュレーター"
CAT = "あそぶ・実験"
TITLE = "果物電池シミュレーター｜レモン何個で何が動く？金属板・直列と並列・LED・豆電球・スマホ充電まで計算｜シミュラボ"
DESC = ("レモン・トマト・じゃがいもなどの果物や野菜に、亜鉛・銅・アルミ・鉄・マグネシウムの金属板を2枚さして電池を作るシミュレーター。"
        "直列・並列に何個もつないで、電子オルゴール・LED・デジタル時計・豆電球・モーター・スマホ充電が動くかを、電圧計と電流計で確かめられます。"
        "「レモン何個でスマホを充電できる？」も、実測値をもとに計算します。")
OG_T = "果物電池シミュレーター｜レモン何個で何が動く？"
OG_D = "果物に金属板を2枚さすと電池になる。直列・並列につないで、オルゴールやLED、豆電球、スマホ充電まで試そう。電気のもとは果物ではなく、とける亜鉛です。"
H1 = "果物電池シミュレーター<br>果実でどれだけ電気が生まれる？"
LEAD = ("果物に2種類の金属板をさすと、電池になります。果物と金属板をえらび、直列や並列に何個もつないで、電子オルゴールやLED、豆電球、スマホの充電が動くかを試してみましょう。"
        "電圧計と電流計の針、導線を流れる電子のつぶ、果汁の中のイオンのようすまで見られます。")
NOTE = ("💌 このシミュレーターは、「果実でどれだけ電気が生まれる？」というリクエストにこたえて作りました。"
        "電圧や電流は、大学の論文や教材、小学生の研究で実際に測られた値をもとに計算しています。"
        "測った値が見つからなかったものは「めやす」と書いています（くわしくは下の解説と参考資料）。")

# ---------- 定数（JS と同じ値。本文の数字もここから計算して入れる） ----------
# 金属：key, 名前, 短い名前, 記号, 標準電極電位 V（Wikipedia「標準電極電位」の表の値）, イオン, 価数, 板の色, イオンの色
MET = [("zn", "亜鉛", "亜鉛", "Zn", -0.763, "Zn²⁺", 2, "#9fb0c0", "#64748b"),
       ("cu", "銅", "銅", "Cu", 0.340, "Cu²⁺", 2, "#c9773a", "#2563eb"),
       ("al", "アルミニウム", "アルミ", "Al", -1.676, "Al³⁺", 3, "#dfe5ea", "#0891b2"),
       ("fe", "鉄", "鉄", "Fe", -0.440, "Fe²⁺", 2, "#6b7280", "#b45309"),
       ("mg", "マグネシウム", "マグネ", "Mg", -2.356, "Mg²⁺", 2, "#f1f4f7", "#9333ea")]
MET_D = {m[0]: m for m in MET}
# 実験で測られた電圧 V（キーは金属keyをアルファベット順に「-」でつないだもの）
REAL = {"cu-zn": 0.914,   # Goodisman (2001) 表1：クエン酸水溶液 0.25 mol/L・21℃
        "cu-fe": 0.398,   # 同上
        "fe-zn": 0.517,   # 同上
        "al-cu": 0.5,     # 安居光國（室蘭工業大学）「フルーツゼリー電池」：約0.5ボルトというのはめずらしくない
        "cu-mg": 1.6}     # Wikipedia「Lemon battery」：レモン電池で最大1.6 V
REAL_SRC = {"cu-zn": "クエン酸水溶液での測定（Goodisman 2001）", "cu-fe": "クエン酸水溶液での測定（Goodisman 2001）",
            "fe-zn": "クエン酸水溶液での測定（Goodisman 2001）", "al-cu": "フルーツゼリーでの測定例（安居 2008）",
            "cu-mg": "レモン電池での最大値（Wikipedia 英語版）"}

# 果物の測定値（あきる野市立前田小学校6年の研究：銅板と亜鉛板・テスター）
LEMON_V, LEMON_MA = 0.90, 1.31      # レモン1切れ
TOMATO_V, TOMATO_MA = 0.90, 0.38    # トマト1切れ
L4_V, L4_MA = 3.59, 0.71            # レモン4切れ直列
D4_V, D4_MA = 2.91, 0.24            # 大根4切れ直列
SH_V, SH_MA, DP_V, DP_MA = 0.89, 0.44, 0.88, 1.21   # 浅くさす／深くさす
R_LEMON = LEMON_V / (LEMON_MA / 1000)
R_TOMATO = TOMATO_V / (TOMATO_MA / 1000)
K_DAIKON = D4_V / L4_V
R_DAIKON = R_LEMON * (D4_V / D4_MA) / (L4_V / L4_MA)
SHALLOW = (SH_V / SH_MA) / (DP_V / DP_MA)
# 栃木県立小山高校の測定グラフ（銅と亜鉛・0分）の読み取り値 V → レモンとの比でめやすを作る
TG = {"lemon": 0.45, "potato": 0.39, "banana": 0.31, "apple": 0.25}


def tg_ratio(k): return ((LEMON_V - TG[k]) / TG[k]) / ((LEMON_V - TG["lemon"]) / TG["lemon"])


# 果物：key, 名前, 絵文字, 内部抵抗Ω, 電圧の倍率, 根拠の区分, 根拠の説明
FR = [("lemon", "レモン", "🍋", round(R_LEMON), 1.0, "実測", f"1切れで{LEMON_V:.2f}V・{LEMON_MA}mA（小学生の研究）"),
      ("mikan", "みかん", "🍊", round(R_LEMON), 1.0, "仮", "測定値が見つからないので、レモンと同じ値"),
      ("grape", "グレープフルーツ", "🟡", round(R_LEMON), 1.0, "仮", "電圧は0.9Vの測定例あり。電流はレモンと同じ値"),
      ("kiwi", "キウイ", "🥝", round(R_LEMON), 1.0, "仮", "測定値が見つからないので、レモンと同じ値"),
      ("apple", "りんご", "🍎", round(R_LEMON * tg_ratio("apple")), 1.0, "めやす", "高校生の測定グラフから換算"),
      ("banana", "バナナ", "🍌", round(R_LEMON * tg_ratio("banana")), 1.0, "めやす", "高校生の測定グラフから換算"),
      ("tomato", "トマト", "🍅", round(R_TOMATO), 1.0, "実測", f"1切れで{TOMATO_V:.2f}V・{TOMATO_MA}mA（小学生の研究）"),
      ("potato", "じゃがいも", "🥔", round(R_LEMON * tg_ratio("potato")), 1.0, "めやす", "高校生の測定グラフから換算"),
      ("daikon", "大根", "🥬", round(R_DAIKON), round(K_DAIKON, 3), "実測", f"4切れ直列で{D4_V}V・{D4_MA}mA（小学生の研究）から換算")]
FR_D = {f[0]: f for f in FR}

# つなぐ道具：key, 名前, 絵文字, 型, パラメータ
ORG_V, ORG_A = 1.5, 30e-6          # 電子オルゴール：標準1.5V・平均約30μA（共立電子産業 WK66T）
ORG_OK, ORG_WEAK = 1.0, 0.7        # 1V以下で音が低くなる・はずれる（安居 2008）／0.7Vは設定
LED_R_VF, LED_B_VF = 1.8, 2.9      # 順方向電圧の最小値（OptoSupply OSR5JA5E34B／OSUB5111A-ST）
LED_R_TYP, LED_B_TYP = 2.1, 3.1    # 同・標準値（20mA）
LED_IOK, LED_RATED = 1e-4, 0.02    # 0.1mAで「光って見える」は設定。20mAはデータシートの測定条件
CLK_V, CLK_A, CLK_OK = 1.5, 10e-6, 1.2   # デジタル時計：設定（めやす）
BULB_V, BULB_A = 1.5, 0.3          # 豆電球 1.5V 0.3A
BULB_WEAK = 0.75                   # 定格の半分の電圧で「うっすら」は設定
SM_V, SM_A = 0.4, 0.07             # 光電池用モーター：始動 約0.4V・約70mA（共立電子産業 SOL-MP2・プロペラつきの計測値）
MT_V, MT_A = 1.5, 0.20             # マブチ FA-130RA-2270：1.5V・無負荷0.20A
PH_V, PH_A = 5.0, 0.5              # USB：5V・500mA
PH_MAH = 4700                      # Google Pixel 9 の電池容量（標準値）
LD = [("none", "テスターだけ", "🔎", "none", {}),
      ("orgel", "電子オルゴール", "🎵", "res", {"R": ORG_V / ORG_A, "vOk": ORG_OK, "vWeak": ORG_WEAK, "needV": ORG_OK, "needA": ORG_A}),
      ("ledR", "赤色LED", "🔴", "led", {"vf": LED_R_VF, "iOk": LED_IOK, "rated": LED_RATED, "needV": LED_R_VF, "needA": LED_IOK}),
      ("ledB", "青色LED", "🔵", "led", {"vf": LED_B_VF, "iOk": LED_IOK, "rated": LED_RATED, "needV": LED_B_VF, "needA": LED_IOK}),
      ("clock", "デジタル時計", "⏰", "res", {"R": CLK_V / CLK_A, "vOk": CLK_OK, "vWeak": 0, "needV": CLK_OK, "needA": CLK_A}),
      ("bulb", "豆電球", "💡", "res", {"R": BULB_V / BULB_A, "vOk": BULB_V, "vWeak": BULB_WEAK, "needV": BULB_V, "needA": BULB_A}),
      ("smotor", "光電池用モーター", "🌀", "res", {"R": SM_V / SM_A, "vOk": SM_V, "vWeak": 0, "needV": SM_V, "needA": SM_A}),
      ("motor", "モーター", "⚙️", "res", {"R": MT_V / MT_A, "vOk": MT_V, "vWeak": 0, "needV": MT_V, "needA": MT_A}),
      ("phone", "スマホの充電", "📱", "phone", {"v": PH_V, "i": PH_A, "R": PH_V / PH_A, "needV": PH_V, "needA": PH_A})]
LD_D = {l[0]: l for l in LD}
FARADAY = 96485.33212   # C/mol（CODATA 2018）
ZN_M = 65.38            # 亜鉛の原子量（IUPAC）
ZN_G_PER_AH = 3600 / FARADAY / 2 * ZN_M


# ---------- 計算（JS と同じ式） ----------
def emf_info(a, b, mode="real"):
    if a == b: return {"e": 0.0, "th": 0.0, "rv": None, "neg": None, "pos": None, "real": False}
    A, B = MET_D[a], MET_D[b]
    th = abs(A[4] - B[4]); neg, pos = (a, b) if A[4] < B[4] else (b, a)
    rv = REAL.get("-".join(sorted([a, b])))
    use = mode == "real" and rv is not None
    return {"e": rv if use else th, "th": th, "rv": rv, "neg": neg, "pos": pos, "real": use}


def eval_load(E, R, key):
    _k, _n, _e, typ, p = LD_D[key]
    if typ == "none": return {"v": E, "i": (E / R if R > 0 else 0), "state": "ok" if E > 0 else "no"}
    if typ == "res":
        i = E / (R + p["R"]); v = i * p["R"]
        st = "ok" if v >= p["vOk"] - 1e-12 else ("weak" if p["vWeak"] and v >= p["vWeak"] else "no")
        return {"v": v, "i": i, "state": st}
    if typ == "led":
        if E > p["vf"]:
            i = (E - p["vf"]) / R; return {"v": p["vf"], "i": i, "state": "ok" if i >= p["iOk"] else "no"}
        return {"v": E, "i": 0.0, "state": "no"}
    v_at = E - p["i"] * R
    if v_at >= p["v"] - 1e-12: return {"v": v_at, "i": p["i"], "state": "ok"}
    i = E / (R + p["R"]); return {"v": i * p["R"], "i": i, "state": "no"}


def calc(fruit="lemon", a="zn", b="cu", ns=1, np_=1, deep=True, load="none", mode="real"):
    f = FR_D[fruit]; em = emf_info(a, b, mode)
    e1 = em["e"] * f[4]; r1 = f[3] * (1 if deep else SHALLOW)
    E = e1 * ns; R = r1 * ns / np_
    o = eval_load(E, R, load); o.update({"emf": e1, "E": E, "rInt": R, "rCell": r1, "p": o["v"] * o["i"] if load != "none" else 0.0})
    return o


def need(load, fruit="lemon", a="zn", b="cu", deep=True, mode="real", ns_max=120, np_max=10 ** 7):
    f = FR_D[fruit]; e1 = emf_info(a, b, mode)["e"] * f[4]; r1 = f[3] * (1 if deep else SHALLOW)
    if e1 <= 0: return None
    best = None
    for ns in range(1, ns_max + 1):
        ok = lambda n: eval_load(e1 * ns, r1 * ns / n, load)["state"] == "ok"
        if not ok(np_max): continue
        lo, hi = 1, np_max
        while lo < hi:
            mid = (lo + hi) // 2
            if ok(mid): hi = mid
            else: lo = mid + 1
        if best is None or ns * lo < best[2]: best = (ns, lo, ns * lo)
    return best


def g0(v): return f"{v:,.0f}"


E_ZC = REAL["cu-zn"]
TH_ZC = emf_info("zn", "cu", "theory")["th"]
P1_MAX = E_ZC ** 2 / (4 * R_LEMON)                # レモン1個から取り出せる最大の電力 W
N_PHONE = need("phone"); N_BULB = need("bulb"); N_MOTOR = need("motor"); N_SM = need("smotor")
N_PHONE_TH = need("phone", mode="theory")
PH_W = PH_V * PH_A
PH_H = PH_MAH / 1000 / PH_A
PH_WH = PH_V * PH_MAH / 1000
PH_ZN = N_PHONE[0] * (PH_MAH / 1000) * ZN_G_PER_AH
ONE_LEMON_YEARS = PH_WH / P1_MAX / 24 / 365.25
BULB_W = BULB_V * BULB_A
ORG_W = ORG_V * ORG_A
C1 = calc(load="none"); C1_ORG = calc(load="orgel"); C2_ORG = calc(ns=2, load="orgel")
C1_BULB = calc(load="bulb")
C3_LED = calc(ns=3, load="ledR"); C4_LED = calc(ns=4, load="ledR"); C2_LED = calc(ns=2, load="ledR")


def metal_table():
    rows = "".join(f"<tr><td>{n}（{s}）</td><td>{ion}</td><td>{e:+.3f} V</td></tr>" for _k, n, _sn, s, e, ion, _z, _c, _ic in sorted(MET, key=lambda m: m[4]))
    return ('<div class="tbl-scroll"><table class="seo-table"><thead><tr><th>金属</th><th>とけてできるイオン</th><th>標準電極電位</th></tr></thead>'
            f"<tbody>{rows}<tr><td>（参考）水素 H₂</td><td>H⁺</td><td>0.000 V</td></tr></tbody></table></div>")


def pair_table():
    order = ["mg", "al", "zn", "fe", "cu"]; rows = []
    for i, a in enumerate(order):
        for b in order[i + 1:]:
            em = emf_info(a, b, "theory"); key = "-".join(sorted([a, b])); rv = REAL.get(key)
            rows.append(f"<tr><td>{MET_D[a][1]}（−極）と{MET_D[b][1]}（＋極）</td><td>{em['th']:.2f} V</td>"
                        f"<td>{('約' + (f'{rv:.2f}' if rv != 0.5 and rv != 1.6 else f'{rv:.1f}') + ' V') if rv else '確認できず'}</td><td>{REAL_SRC.get(key, '—')}</td></tr>")
    return ('<div class="tbl-scroll"><table class="seo-table"><thead><tr><th>金属の組み合わせ</th><th>理論値（標準電極電位の差）</th><th>実験の値</th><th>実験の条件</th></tr></thead>'
            f"<tbody>{''.join(rows)}</tbody></table></div>")


def fruit_table():
    rows = "".join(f"<tr><td>{e} {n}</td><td>{g0(r)} Ω</td><td>{E_ZC * k / r * 1000:.2f} mA</td><td>{kind}</td><td>{note}</td></tr>" for _k, n, e, r, k, kind, note in FR)
    return ('<div class="tbl-scroll"><table class="seo-table"><thead><tr><th>果物・野菜</th><th>内部抵抗（1個）</th><th>亜鉛と銅でショートさせた時の電流</th><th>区分</th><th>もとにした値</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def fa(a):
    if a < 1e-3: return f"{a * 1000:.3f} mA"
    if a < 0.01: return f"{a * 1000:.2f} mA"
    if a < 0.1: return f"{a * 1000:.1f} mA"
    if a < 1: return f"{a * 1000:.0f} mA"
    return f"{a:.2f} A"


LD_SRC = {"orgel": "標準1.5V・平均約30μA（共立電子産業 WK66T）。1V以下では音が低くなる・はずれる（安居 2008）",
          "ledR": "順方向電圧 1.8〜2.6V（標準2.1V・20mAのとき。OptoSupply OSR5JA5E34B）。0.1mAで光って見える、は設定",
          "ledB": "順方向電圧 2.9〜3.6V（標準3.1V・20mAのとき。OptoSupply OSUB5111A-ST）。0.1mAで光って見える、は設定",
          "clock": "1.2V以上・約0.01mA。設定（めやす）",
          "bulb": "1.5V・0.3A（乾電池1個用の豆電球）",
          "smotor": "始動 約0.4V・約70mA（共立電子産業 SOL-MP2・プロペラつきの計測値）",
          "motor": "1.5V・無負荷0.20A（マブチモーター FA-130RA-2270）",
          "phone": "5V・0.5A（USB 2.0 の給電）"}


def load_table():
    rows = []
    for k, n, e, _t, p in LD:
        if k == "none": continue
        nd = need(k)
        rows.append(f"<tr><td>{e} {n}</td><td>{p['needV']:g} V</td><td>{fa(p['needA'])}</td>"
                    f"<td><b>{g0(nd[2])}個</b>（直列{nd[0]}×並列{g0(nd[1])}）</td><td>{LD_SRC[k]}</td></tr>")
    return ('<div class="tbl-scroll"><table class="seo-table"><thead><tr><th>道具</th><th>必要な電圧</th><th>必要な電流</th><th>レモンの数（亜鉛と銅・深くさす）</th><th>必要な値のもと</th></tr></thead>'
            f"<tbody>{''.join(rows)}</tbody></table></div>")


def series_table():
    return ('<div class="tbl-scroll"><table class="seo-table"><thead><tr><th>レモン（直列）</th><th>電圧</th><th>電流</th></tr></thead><tbody>'
            f"<tr><td>1切れ</td><td>{LEMON_V:.2f} V</td><td>{LEMON_MA} mA</td></tr><tr><td>2切れ</td><td>1.59 V</td><td>1.07 mA</td></tr>"
            f"<tr><td>4切れ</td><td>{L4_V} V</td><td>{L4_MA} mA</td></tr></tbody></table></div>")


FAQ = [
    ("果物電池の電気は、果物から生まれるのですか？",
     "いいえ。電気のもとは、金属（亜鉛など）がとけるときのエネルギーです。亜鉛が果汁の中にとけて亜鉛イオンになるとき、電子を残します。その電子が導線を通って銅板へ流れるのが電流です。"
     "果物は、イオンが動ける液（電解質）の役目をしています。実験の前後で重さをはかると、亜鉛板は軽くなり、銅板は変わりません。"),
    ("レモン1個で、どのくらいの電気が生まれますか？",
     f"亜鉛板と銅板をさしたレモン1個の電圧は、約0.9〜1.0Vです。流せる電流はとても小さく、小学生の研究では、ショートさせたときで{LEMON_MA}mAでした。"
     f"この値で計算すると、レモン1個から取り出せる電力は最大で約{P1_MAX * 1000:.2f}mW（ミリワット）です。豆電球（{BULB_W:.2f}W）を光らせるには、まったく足りません。"),
    ("レモン何個でスマホを充電できますか？",
     f"このページの計算では、亜鉛板と銅板をさしたレモンが約{g0(N_PHONE[2])}個必要です（直列{N_PHONE[0]}個のならびを、並列に{g0(N_PHONE[1])}列）。"
     f"スマホの充電にはUSBの5V・0.5A（{PH_W:g}W）が必要で、レモン1個から取り出せる電力は最大でも約{P1_MAX * 1000:.2f}mWしかないからです。"
     "金属板の大きさやレモンの状態で変わるので、めやすの数です。"),
    ("直列と並列で、何がちがいますか？",
     "直列につなぐと、電圧が個数の分だけ足されます。並列につなぐと、電圧は1個のときと同じですが、流せる電流が増えます。"
     "LEDのように「ある電圧より高くないと光らない」道具には直列、豆電球やモーターのように「大きな電流が必要」な道具には並列もたくさん必要です。"),
    ("同じ金属を2枚さすと、どうなりますか？",
     "電圧は0Vで、電流は流れません。電池になるには、とけやすさ（イオンへのなりやすさ）がちがう2種類の金属が必要です。"),
    ("どうして豆電球は光りにくいのですか？",
     f"豆電球は、1.5Vで0.3Aという大きな電流が必要だからです。電子オルゴールが使う電流は約0.03mAなので、豆電球はその約{g0(BULB_A / ORG_A)}倍の電流を使います。"
     f"果物電池は電圧は出ますが、内部抵抗が大きくて電流をほとんど流せません。このページの計算では、豆電球を光らせるのにレモンが約{g0(N_BULB[2])}個必要です。"),
    ("亜鉛と銅の電圧は、理論では1.10Vなのに、なぜ実験では0.9〜1.0Vなのですか？",
     "1.10Vは、亜鉛イオンの液と銅イオンの液を使う「ダニエル電池」の値です。果物の中には銅イオンがほとんどないので、銅板では銅イオンのかわりに、果汁の水素イオンが電子を受け取って水素になります。"
     "反応がちがうので、電圧もちがう値になります。実際の電圧は、果汁の酸の強さや、とけ出した亜鉛イオンの量でも変わります。"),
    ("実験に使った果物は、食べられますか？",
     "食べられません。とけ出した金属のイオンが果物の中に入っているからです。実験が終わったら、すててください。"),
]
REL = [("daniel-denchi", "🔋", "ダニエル電池のしくみシミュレーター"), ("denki-kairo", "🔌", "オームの法則・直列回路・並列回路"),
       ("denki-riyou", "💡", "電気の利用（発電・コンデンサー・LED）"), ("denki-toorimichi", "🔦", "電気の通り道（豆電球がつくつなぎ方）"),
       ("denki-bunkai", "🧪", "電気分解のシミュレーター"), ("chuwa-ion", "⚗️", "中和とイオンのシミュレーター"),
       ("denryu-jikai", "🧲", "電磁誘導・モーターの仕組み"), ("rika-ichimon-ittou", "📝", "中学理科 一問一答")]

QUIZ = [
    ("問1　果物電池で、電気のエネルギーのもとになっているのは？",
     "<b>とける金属（亜鉛など）</b>。果物は、イオンが動ける液（電解質）の役目です。使うと亜鉛板は少しずつとけて軽くなります。"),
    ("問2　銅板を2枚さしたレモンの電圧は？",
     "<b>0V</b>。同じ金属どうしでは、とけやすさに差がないので、電子が流れません。"),
    (f"問3　亜鉛と銅のレモン電池（1個 約{E_ZC:.2f}V）を3個、直列につなぐと、電圧は？",
     f"<b>約{E_ZC * 3:.2f}V</b>。直列では電圧が足されます（{E_ZC:.2f}×3）。"),
    ("問4　レモン電池を並列につなぐと、増えるのは電圧と電流のどちら？",
     "<b>流せる電流</b>。並列では、電圧は1個のときと同じです。"),
    ("問5　実験に使ったレモンを食べてもよい？",
     "<b>食べてはいけません</b>。とけ出した金属のイオンが入っています。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ</h2>
<p>果物電池を、「電圧のもと」と「内部抵抗」が直列につながったものとして計算しています。</p>
<ul>
<li><b>電圧</b>は、2枚の金属の組み合わせで決まります。実験で測られた値がある組み合わせはその値を、ない組み合わせは理論値（標準電極電位の差）を使います。「実験の値に合わせる」をオフにすると、すべて理論値になります。</li>
<li><b>電流</b>は、果物の内部抵抗で決まります。内部抵抗は「電圧÷ショートさせたときの電流」で求めました。たとえばレモンは {LEMON_V:.2f}V ÷ {LEMON_MA}mA ＝ 約{g0(R_LEMON)}Ω です。</li>
<li><b>直列</b>に n 個つなぐと、電圧も内部抵抗も n 倍になります。<b>並列</b>に m 列つなぐと、電圧はそのままで、内部抵抗が m 分の1になります。</li>
<li><b>道具</b>は、必要な電圧と電流から決めた抵抗としてつなぎます（LEDは「順方向電圧より高い分だけ電流が流れる」として計算）。道具にかかる電圧が必要な値より高ければ「動く」と判定します。</li>
</ul>

<h2>電気は果物から生まれるのではない</h2>
<p>いちばん大事な点です。<b>果物電池の電気のもとは、果物ではなく、金属（亜鉛）がとけるときのエネルギー</b>です。</p>
<ul>
<li><b>−極（亜鉛板）</b>：亜鉛が果汁の中にとけて亜鉛イオンになり、電子を板に残します。 Zn → Zn²⁺ ＋ 2e⁻</li>
<li><b>導線</b>：残った電子が、導線を通って銅板へ流れます。これが電流です（電流の向きは、電子の流れと逆）。</li>
<li><b>＋極（銅板）</b>：果汁の中の水素イオンが、銅板で電子を受け取って水素になります。 2H⁺ ＋ 2e⁻ → H₂</li>
</ul>
<p>果物は、イオンが動ける液（<b>電解質</b>）の役目をしています。シラキュース大学のグッディスマン教授の実験では、電池を使ったあと、亜鉛板は軽くなり、銅板の重さは変わりませんでした。銅板は電子の通り道になっているだけで、銅はとけません。だから果物電池は、使っているうちに亜鉛板がとけて無くなっていきます。</p>
<p>「拡大して見る」ボタンをおすと、このようすを見られます。亜鉛と銅の水溶液を使う電池は「<a href="../daniel-denchi/">ダニエル電池のしくみシミュレーター</a>」で見られます。</p>

<h2>電圧は、金属の組み合わせで決まる</h2>
<p>金属には、とけてイオンになりやすいものと、なりにくいものがあります。そのなりやすさを数字にしたものが<b>標準電極電位</b>です。数字が小さい（マイナスが大きい）ほど、イオンになりやすい金属です。</p>
{metal_table()}
<p>2種類の金属をさすと、イオンになりやすい方が−極、なりにくい方が＋極になります。標準電極電位の差が、電圧の理論値です。亜鉛と銅なら 0.340 −（−0.763）＝ {TH_ZC:.2f}V です。</p>
{pair_table()}
<h3>理論値と実験の値がちがうわけ</h3>
<ul>
<li><b>亜鉛と銅</b>：{TH_ZC:.2f}V は、亜鉛イオンの液と銅イオンの液を使うダニエル電池の値です。果物の中には銅イオンがほとんどないので、銅板では水素イオンが電子を受け取ります。反応がちがうので、電圧は約0.9〜1.0Vになります。岩手大学の教材では、レモン1個で約0.97V、グレープフルーツで0.9Vでした。実際の電圧は、果汁の酸の強さや、とけ出した亜鉛イオンの量でも変わります。</li>
<li><b>アルミニウムと銅</b>：理論値は約2.0Vですが、実験では約0.5Vということがめずらしくありません。アルミニウムの表面には、空気にふれるとすぐにうすい膜（酸化皮膜）ができて、電流が流れにくくなるからです。紙やすりでみがいた直後は、電圧が少し高くなります（室蘭工業大学・安居光國さんの解説）。</li>
<li><b>マグネシウムと銅</b>：理論値は約2.7Vですが、レモン電池では最大で1.6Vほどです。</li>
<li>グッディスマン教授は、5種類の金属をクエン酸の水溶液にさして電圧を測り、「標準電極電位の差とは、あまり合わない」と報告しています。</li>
</ul>
<p>実験の値が確認できなかった組み合わせ（マグネシウムと亜鉛、アルミニウムと亜鉛など）は、このシミュレーターでは理論値で計算しています。本当の実験では、もっと小さくなることが多いと考えられます。</p>

<h2>電流は、果物の内部抵抗で決まる</h2>
<p>電池の中にも、電気の流れにくさ（<b>内部抵抗</b>）があります。乾電池の内部抵抗は1Ωより小さいのに、果物電池は数百〜数千Ωもあります。だから、電圧は乾電池に近くても、電流はほんの少ししか流せません。</p>
{fruit_table()}
<ul>
<li><b>実測</b>：東京都あきる野市の小学6年生が、銅板と亜鉛板をさしてテスターで測った値から計算しました。トマトの電流はレモンの約{TOMATO_MA / LEMON_MA * 100:.0f}%でした。大根でも電池ができましたが、電圧も電流も小さめでした。</li>
<li><b>めやす</b>：栃木県立小山高校の生徒が測った電圧のグラフ（銅と亜鉛・レモン0.45V、じゃがいも0.39V、バナナ0.31V、りんご0.25V）を読み取り、「何もつながないときの電圧はどれも{LEMON_V:.2f}V」と考えて、レモンとの比からこのページで換算しました。</li>
<li><b>仮</b>：みかん・グレープフルーツ・キウイは、電流の測定値が見つからなかったので、レモンと同じ値を入れています。</li>
</ul>
<p>同じ小学生の研究では、<b>金属板を深くさすと、電圧は変わらず、電流だけが大きく</b>なりました（浅い：{SH_V}V・{SH_MA}mA、深い：{DP_V}V・{DP_MA}mA）。果汁にふれる面積が広くなるからです。「深くさす」をオフにすると、内部抵抗がこの比（約{SHALLOW:.2f}倍）になります。2枚の板を近づけても、電流は大きくなりました。</p>

<h2>直列で電圧が足され、並列で電流が増える</h2>
<p>乾電池と同じで、<b>直列</b>につなぐと電圧が足されます。上の小学生の研究でも、レモンを増やすと電圧はほぼ個数の分だけ増えました。</p>
{series_table()}
<p>ただし、直列では内部抵抗も足されるので、流せる電流は増えません（実験では、つなぎ目が増えた分だけ少しへりました）。電流を増やしたいときは、<b>並列</b>につなぎます。並列では電圧は1個と同じですが、流せる電流が列の数の分だけ増えます。</p>

<h2>何が動かせる？ 道具ごとに必要な数</h2>
<p>亜鉛板と銅板をさしたレモン（1個 {E_ZC:.2f}V・内部抵抗 約{g0(R_LEMON)}Ω）で、それぞれの道具を動かすのに必要な最少の数です。</p>
{load_table()}
<ul>
<li><b>電子オルゴール</b>：レモン1個（{C1_ORG['v']:.2f}V）では、音が低くなったり、はずれたりします。2個直列（{C2_ORG['v']:.2f}V）にすると、きれいに鳴ります。使う電流がとても小さいので、果物電池に向いています。</li>
<li><b>赤色LED</b>：2個直列（{C2_LED['E']:.2f}V）では足りず、3個直列で約{C3_LED['i'] * 1000:.2f}mA、4個直列で約{C4_LED['i'] * 1000:.2f}mAが流れて、暗く光ります。小学生の研究でも、レモン4切れでLEDが光りました。LEDがふつうの明るさで光るときの電流は20mAなので、その数十分の1の明るさです。</li>
<li><b>豆電球・モーター</b>：電圧は足りても、電流がまったく足りません。数百〜千個以上のレモンが必要です。</li>
</ul>

<h2>レモン何個でスマホを充電できる？</h2>
<p>USBでスマホを充電するには、5Vで0.5A、つまり {PH_V:g}V × {PH_A:g}A ＝ <b>{PH_W:g}W</b> の電力が必要です。</p>
<ol>
<li>レモン1個から取り出せる電力は、最大でも 電圧² ÷（4×内部抵抗）＝ {E_ZC:.3f}² ÷（4×{g0(R_LEMON)}）＝ <b>約{P1_MAX * 1000:.3f}mW</b> です。</li>
<li>{PH_W:g}W ÷ {P1_MAX * 1000:.3f}mW ＝ 約{g0(PH_W / P1_MAX)}。少なくともこれだけの数のレモンが必要です。</li>
<li>レモンは1個、2個と整数でしかつなげないので、いちばん少なくてすむつなぎ方をさがすと、<b>直列{N_PHONE[0]}個 × 並列{g0(N_PHONE[1])}列 ＝ {g0(N_PHONE[2])}個</b>になります（理論値の{TH_ZC:.2f}Vで計算すると{g0(N_PHONE_TH[2])}個）。</li>
</ol>
<p>満充電までには、もっとたいへんです。電池の容量が{g0(PH_MAH)}mAhのスマホ（Google Pixel 9 の標準値）なら、0.5Aで {g0(PH_MAH)} ÷ 500 ＝ 約{PH_H:.1f}時間かかります（充電中のむだは考えていません）。送るエネルギーは 5V × {PH_MAH / 1000:g}Ah ＝ {PH_WH:g}Wh です。</p>
<p>その間に、亜鉛板は合わせて約{PH_ZN:.0f}gとけます（直列の{N_PHONE[0]}段それぞれに{PH_MAH / 1000:g}Ahの電気が流れ、1Ahあたり亜鉛が約{ZN_G_PER_AH:.2f}gとけるため）。もしレモン1個だけで同じエネルギーを作ろうとすると、いちばんよい条件でも約{ONE_LEMON_YEARS:.1f}年かかります。その前に、レモンがくさり、亜鉛板もとけてしまいます。</p>
<p>「道具が動く最少の数にする」ボタンをおすと、{g0(N_PHONE[2])}個つないだときの電圧と電流を見られます。</p>

<h2>豆電球は、なぜ光りにくい？</h2>
<p>豆電球（1.5V・0.3A）が使う電力は {BULB_V}V × {BULB_A}A ＝ {BULB_W:.2f}W。電子オルゴール（1.5V・約0.03mA）は約{ORG_W * 1000:.3f}mW。<b>豆電球は、オルゴールの約{g0(BULB_W / ORG_W)}倍の電力</b>を使います。</p>
<p>レモン1個に豆電球をつなぐと、豆電球の抵抗（約{BULB_V / BULB_A:.0f}Ω）がレモンの内部抵抗（約{g0(R_LEMON)}Ω）よりずっと小さいので、電圧のほとんどがレモンの中で使われてしまいます。計算では、豆電球にかかる電圧は約{C1_BULB['v'] * 1000:.1f}mV、流れる電流は約{C1_BULB['i'] * 1000:.2f}mAで、必要な0.3Aの約{g0(BULB_A / C1_BULB['i'])}分の1です。</p>
<p>岩手大学の教材でも、「むぎ球ランプや発光ダイオードは、レモン1個の電圧だけでは点灯できない」と説明されています。果物電池の実験では、少ない電流で動く電子オルゴールや、電流の少ないLEDがよく使われます。</p>

<h2>学校の理科とのつながり</h2>
<ul>
<li><b>小学4年「電流の働き」</b>：乾電池の数やつなぎ方（直列・並列）を変えると、電流の大きさが変わり、豆電球の明るさやモーターの回り方が変わることを学びます。果物電池でも同じです。</li>
<li><b>小学6年「電気の利用」</b>：電気は、つくったり、ためたりできること、光・音・熱・運動に変えられることを学びます。LED（光）、オルゴール（音）、モーター（運動）が、その例です。</li>
<li><b>中学3年「化学変化と電池」</b>：電解質の水溶液と2種類の金属で電池ができること、金属によってイオンへのなりやすさがちがうこと、ダニエル電池のしくみを学びます。果物電池の果汁が、電解質の水溶液にあたります。</li>
</ul>

<h2>家で実験するときの注意</h2>
<ul>
<li><b>実験に使った果物は、ぜったいに食べない</b>。とけ出した金属のイオンが入っています。実験が終わったら、すてます。</li>
<li><b>金属板で手を切らない</b>。板のふちや角はするどいことがあります。切るときやさすときは、おうちの人といっしょに。</li>
<li>包丁やナイフで果物を切るときも、おうちの人といっしょに。</li>
<li>果汁が目に入らないようにし、実験のあとは手をよく洗います。</li>
<li>電子オルゴールなどの電子部品には、＋と−の向きがあります。鳴らないときは、つなぐ向きを逆にしてみます。</li>
<li>マグネシウムは燃えやすい金属です。火に近づけません。</li>
</ul>

<h2>たしかめクイズ</h2>
<div class="kd-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このページで使った値と設定（めやす）</h2>
<ul>
<li><b>出典のある値</b>：金属の標準電極電位、実験の電圧（亜鉛と銅 {REAL['cu-zn']}V、鉄と銅 {REAL['cu-fe']}V、亜鉛と鉄 {REAL['fe-zn']}V、アルミニウムと銅 約0.5V、マグネシウムと銅 最大1.6V）、レモン・トマト・大根の電圧と電流、深くさす・浅くさすの電流、電子オルゴール・LED・豆電球・モーター・USBの必要な値、スマホの電池容量。</li>
<li><b>設定（めやす）</b>：りんご・バナナ・じゃがいもの内部抵抗（高校生の測定グラフからの換算）、みかん・グレープフルーツ・キウイの内部抵抗（レモンと同じ値）、デジタル時計の必要な値（{CLK_OK}V以上・約0.01mA）、電子オルゴールが「音がはずれながら鳴る」下限（{ORG_WEAK}V）、LEDが「光って見える」電流（0.1mA）、豆電球が「うっすら光る」電圧（{BULB_WEAK}V）。</li>
<li>LEDは、データシートの順方向電圧の最小値（赤{LED_R_VF}V・青{LED_B_VF}V）をこえた分だけ電流が流れる、として計算しています。</li>
<li>大根の電圧は、4切れ直列の測定値の比（{D4_V}÷{L4_V}＝約{K_DAIKON:.2f}倍）を使っています。</li>
</ul>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>内部抵抗は、金属の種類では変わらず、果物の種類とさす深さだけで決まることにしています。</li>
<li>電圧と内部抵抗は、時間がたっても変わらないことにしています。本当の果物電池は、使っているうちに電圧も電流も下がっていきます。</li>
<li>果物の大きさや熟し方、金属板の大きさや間のきょりによるちがいは考えていません。もとにした測定値は、それぞれ1回の実験の値です。</li>
<li>導線やつなぎ目の抵抗は0としています。</li>
<li>亜鉛は、導線をつながなくても果汁の酸に少しずつとけます。このとけ方は計算していません。</li>
<li>電圧計と電流計は、回路にえいきょうしない理想の計器としています。</li>
<li>スマホは、5Vで0.5Aを流せるときだけ充電できることにしています。</li>
<li>道具は、必要な電圧より高ければ「動く」としています。本当は、電圧が高すぎると電子オルゴールやLEDがこわれることがあります。</li>
</ul>

<h2>まとめ：果物電池は「電圧は出るが、電流が小さい」</h2>
<p>亜鉛と銅をさしたレモン1個の電圧は約0.9V。乾電池（1.5V）の6割ほどあります。けれども流せる電流は約1mAで、豆電球に必要な電流の数百分の1です。直列で電圧を、並列で電流を増やせますが、スマホを充電するには約{g0(N_PHONE[2])}個も必要です。そして、その電気のもとは果物ではなく、とけていく亜鉛でした。ふだん使っている乾電池や充電池が、小さいのにどれだけ大きな電気を出せるかが、よくわかります。</p>
"""

REFS = [
    "Goodisman, J. (2001) “Observations on Lemon Cells”, Journal of Chemical Education 78(4): 516–518. https://surface.syr.edu/che/2 （クエン酸水溶液0.25mol/L・21℃での電圧：銅と亜鉛0.914V、銅と鉄0.398V、鉄と亜鉛0.517V。銅板では水素イオンが水素になる。亜鉛板は軽くなり銅板は変わらない。電圧は標準電極電位の差とあまり合わない）",
    "安居光國（室蘭工業大学）「フルーツゼリー電池」RikaTan 2008年11月号 https://muroran-it.repo.nii.ac.jp/record/8649/files/200811_4.pdf （銅と亜鉛は理論約1.1Vで実験では約1V、銅とアルミニウムは理論約2.0Vで実験では約0.5V、アルミニウムの酸化皮膜、電圧が1V以下だとメロディが低音になる・音がはずれる、実験に使ったものは食べない）",
    "高木浩一（岩手大学工学部）「レモンで電気を作ろう（くだもの電池）」https://pplab.eec.iwate-u.ac.jp/wp-content/uploads/2021/09/06_sci_ed_doc.pdf （レモン1個で約0.97V、グレープフルーツは0.9V、レモン電池4個で約3.6V、むぎ球ランプは約1.5V・発光ダイオードは約2.5V必要、実験に使ったレモンは食べられない）",
    "あきる野市立前田小学校6年 綿谷祐旗「レモンと野菜で電池を作る」（東京都教育委員会のサイトに掲載）https://www.gimukyoikushidoka.metro.tokyo.lg.jp/wp/wp-content/uploads/files/pdf/science/48　あきる野市立前田小学校.pdf （レモン1切れ0.90V・1.31mA、2切れ1.59V・1.07mA、4切れ3.59V・0.71mA、浅くさす0.89V・0.44mA／深くさす0.88V・1.21mA、トマト1切れ0.90V・0.38mA、大根4切れ2.91V・0.24mA、レモン4切れでLEDが光った）",
    "栃木県立小山高等学校「野菜や果物を用いた電池のpHと糖度の関係について」令和3年度 探究学習活動記録集 https://www.tochigi-edu.ed.jp/oyama/nc3/wysiwyg/file/download/1/340 （銅と亜鉛で測った電圧のグラフ。レモン・じゃがいも・バナナ・りんごの値は、グラフからこのページで読み取ったもの）",
    "Wikipedia（英語版）“Lemon battery” https://en.wikipedia.org/wiki/Lemon_battery （亜鉛と銅のレモン電池は約0.9V・電流は約1mAまで、マグネシウムと銅では最大1.6V、エネルギーはレモンからではなく亜鉛の化学変化から、道具を動かすにはレモン電池が2個以上必要）",
    "標準電極電位：Mg −2.356V、Al −1.676V、Zn −0.763V、Fe −0.440V、Cu ＋0.340V。Wikipedia「標準電極電位」https://ja.wikipedia.org/wiki/標準電極電位 の表の値",
    "ソニー「電池まめ知識：電池の実験」https://www.sony.jp/battery/knowledge/experiment.html （銅板と亜鉛板を果物にさす実験、電子オルゴールや太陽電池用モーターなど省エネ型の機器が動く、使った果物は食べない）",
    "共立電子産業「WK66Tシリーズ（三端子メロディICオルゴールキット）」説明書 https://kyohritsu.com/eclib/WONDERKIT/MANUAL/wk66t.pdf （電源電圧 標準DC1.5V、動作時電流 平均約30μA）",
    "OptoSupply「OSR5JA5E34B（5mm赤色LED）」データシート https://akizukidenshi.com/goodsaffix/OSR5JA5E34B.pdf （順方向電圧 最小1.8V・標準2.1V・最大2.6V、20mAのとき）／「OSUB5111A-ST（5mm青色LED）」https://akizukidenshi.com/goodsaffix/OSUB5111A-ST.pdf （最小2.9V・標準3.1V・最大3.6V、20mAのとき）",
    "デジタル理科室「豆電球・発光ダイオード」https://www.digirika.tym.ed.jp/wp-content/uploads/denkyu_diode.pdf （豆電球は1.5V（乾電池1個）用・2.5V（乾電池2個）用などがあり、電流は0.3Aのものが多い）",
    "共立電子産業「SOL-MP2（ソーラーパネル・モーター実験セット）」説明書 https://kyohritsu.com/eclib/WONDERKIT/MANUAL/solmp2.pdf （ソーラーパネル用モーター：始動電圧 約0.4V、始動電流 約70mA。プロペラをつけた計測値）",
    "マブチモーター「FA-130RA」https://product.mabuchi-motor.co.jp/detail.html?id=9 （FA-130RA-2270：使用電圧範囲1.5〜3.0V、1.5Vのとき無負荷電流0.20A・最大効率時0.66A）",
    "アナログ・デバイセズ「USBバッテリ充電ガイド」https://www.analog.com/jp/resources/technical-articles/usb-battery-charging-guide.html （USB 2.0のポートは5Vで500mAを供給）",
    "Google「Pixel 9 の技術仕様」https://store.google.com/product/pixel_9_specs?hl=ja （電池容量：標準4,700mAh）",
    "NIST “Faraday constant” https://physics.nist.gov/cgi-bin/cuu/Value?f （96,485.33212 C/mol）／亜鉛の原子量65.38（IUPAC）",
    "文部科学省「小学校学習指導要領（平成29年告示）解説 理科編」https://www.mext.go.jp/a_menu/shotou/new-cs/1387014.htm （第4学年「電流の働き」、第6学年「電気の利用」）／「中学校学習指導要領（平成29年告示）解説 理科編」https://www.mext.go.jp/a_menu/shotou/new-cs/1387016.htm （第3学年「化学変化と電池」）",
    "りんご・バナナ・じゃがいも・みかん・グレープフルーツ・キウイの内部抵抗、デジタル時計の必要な値、「音がはずれる」「光って見える」「うっすら光る」の境目は、このページで決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.kd-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.kd-h:first-child{margin-top:0}
#kdWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #cbd5e1;background:#f8fafc}
#kdStage{display:block;width:100%;aspect-ratio:3/2;touch-action:pan-y;cursor:pointer}
#kdMicroBox[hidden]{display:none}
#kdMicroBox{margin-top:10px;border:1px solid #cbd5e1;border-radius:14px;overflow:hidden;background:#fffbeb}
#kdMicro{display:block;width:100%;aspect-ratio:16/9;touch-action:pan-y}
#kdMicroTxt{margin:0;padding:9px 12px 10px;font-size:13px;line-height:1.75;background:#fff;border-top:1px solid #e2e8f0}
#kdMicroTxt b{font-variant-numeric:tabular-nums}
.kd-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.kd-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.kd-ctrl .btn{width:auto;padding:11px 16px;min-height:44px}
.kd-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;align-items:center}
.kd-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 12px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;min-width:44px}
.kd-chips button.on{background:#ecfeff;border-color:#0e7490;color:#155e75}
.kd-chips button small{font-weight:700;font-size:10.5px;opacity:.75;margin-left:3px}
.kd-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;flex:0 0 100%}
.kd-step{display:flex;flex-wrap:wrap;gap:8px 14px;margin-top:10px}
.kd-step>div{display:flex;align-items:center;gap:6px;background:#f1f5f9;border-radius:999px;padding:4px 6px 4px 12px;font-size:13px;font-weight:800}
.kd-step button{width:40px;height:40px;border-radius:50%;border:1.5px solid var(--line);background:#fff;font:inherit;font-size:19px;font-weight:900;cursor:pointer;color:var(--ink);line-height:1}
.kd-step b{min-width:3.2em;text-align:center;font-size:17px;color:#0e7490;font-variant-numeric:tabular-nums}
.kd-sw{display:inline-flex;align-items:center;gap:8px;border:1.5px solid var(--line);border-radius:999px;padding:8px 14px;font-size:13.5px;font-weight:800;cursor:pointer;min-height:44px;background:#fff;user-select:none}
.kd-sw input{width:18px;height:18px;accent-color:#0f766e}
.kd-sw:has(input:checked){background:#f0fdfa;border-color:#0f766e;color:#115e59}
.kd-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.kd-sum div{background:#f1f5f9;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.kd-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.kd-sum b{display:block;font-size:17px;color:#0f172a;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.kd-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.kd-note{font-size:13.5px;color:var(--ink);background:#f1f5f9;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7}
.kd-note.ok{background:#ecfdf5;color:#065f46}.kd-note.weak{background:#fffbeb;color:#92400e}.kd-note.no{background:#fff1f2;color:#9f1239}
.kd-src{font-size:12px;color:var(--ink-2);margin:6px 0 0;line-height:1.6}
.kd-key{background:linear-gradient(135deg,#fffbeb,#ecfdf5);border:1px solid #fde68a;border-radius:14px;padding:12px 14px;margin-top:12px;font-size:14px;line-height:1.8}
.kd-key b{color:#b45309}
.kd-cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:6px}
.kd-card{background:#f8fafc;border:1px solid var(--line);border-radius:14px;padding:12px 14px;min-width:0}
.kd-card h3{margin:0 0 8px;font-size:14.5px;line-height:1.6;border:0;padding:0}
.kd-card .ch{display:grid;gap:6px}
.kd-card .ch button{text-align:left;border:1.5px solid var(--line);background:#fff;border-radius:10px;padding:9px 12px;font:inherit;font-size:13.5px;font-weight:700;cursor:pointer;color:var(--ink);min-height:42px}
.kd-card .ch button.good{background:#ecfdf5;border-color:#10b981;color:#065f46}
.kd-card .ch button.bad{background:#fff1f2;border-color:#fb7185;color:#9f1239}
.kd-card .ans{margin:8px 0 0;font-size:13px;line-height:1.75}
.kd-card .ans b{color:#0e7490}
.kd-card .ans a{font-weight:800}
#kdNeed{width:100%;border-collapse:collapse;font-size:13.5px;margin-top:6px}
#kdNeed th,#kdNeed td{border-bottom:1px solid var(--line);padding:8px 6px;text-align:left;vertical-align:top}
#kdNeed td:nth-child(2),#kdNeed td:nth-child(3){font-variant-numeric:tabular-nums;white-space:nowrap}
#kdNeed td b{color:#0e7490}
#kdNeed button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:6px 10px;font:inherit;font-size:12px;font-weight:800;cursor:pointer;color:var(--ink);min-height:36px;white-space:nowrap}
.kd-tw{overflow-x:auto}
.kd-end{background:linear-gradient(135deg,#ecfdf5,#eff6ff);border:1px solid #a7f3d0;border-radius:14px;padding:14px 16px;margin-top:12px;font-size:14px;line-height:1.8}
.kd-end b{color:#047857}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:560px}
.kd-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.kd-quiz summary{cursor:pointer;font-weight:700}
.kd-quiz p{margin:8px 0 2px}
@media (max-width:760px){.kd-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#kdStage{aspect-ratio:4/5}#kdMicro{aspect-ratio:4/3}.kd-cards{grid-template-columns:1fr}.kd-sum b{font-size:15.5px}.kd-ctrl .btn{padding:11px 13px}.kd-chips button{padding:8px 10px}#kdNeed{font-size:12.5px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="kd-h">① 実験台：果物に金属板をさして、道具につなぐ</h2>
    <div id="kdWrap">
      <canvas id="kdStage" aria-label="実験台。果物に2種類の金属板をさし、導線で電流計と道具につないだようす。電圧計と電流計の針が動き、導線を電子のつぶが流れます"></canvas>
    </div>
    <p class="kd-hint">絵の中の「＋」をタップすると、果物を直列・並列に追加できます。</p>
    <div class="kd-chips" id="kdFruit" role="group" aria-label="果物"><span class="kd-lab">🍋 果物・野菜</span></div>
    <div class="kd-chips" id="kdMA" role="group" aria-label="左の金属板"><span class="kd-lab">◀ 左の金属板</span></div>
    <div class="kd-chips" id="kdMB" role="group" aria-label="右の金属板"><span class="kd-lab">▶ 右の金属板</span></div>
    <div class="kd-step">
      <div><span>直列</span><button type="button" id="kdNsM" aria-label="直列をへらす">−</button><b id="kdNs">1個</b><button type="button" id="kdNsP" aria-label="直列をふやす">＋</button></div>
      <div><span>並列</span><button type="button" id="kdNpM" aria-label="並列をへらす">−</button><b id="kdNp">1列</b><button type="button" id="kdNpP" aria-label="並列をふやす">＋</button></div>
    </div>
    <div class="kd-chips" id="kdLoad" role="group" aria-label="つなぐ道具"><span class="kd-lab">🔌 つなぐ道具</span></div>
    <div class="kd-ctrl">
      <button class="btn btn-primary" id="kdAuto" type="button">✨ 道具が動く最少の数にする</button>
      <button class="btn btn-ghost" id="kdZoom" type="button">🔍 果汁の中を拡大して見る</button>
      <button class="btn btn-ghost" id="kdReset" type="button">↩ はじめにもどす</button>
    </div>
    <div class="kd-ctrl" style="margin-top:4px">
      <label class="kd-sw"><input type="checkbox" id="kdDeep" checked><span>📏 金属板を深くさす</span></label>
      <label class="kd-sw"><input type="checkbox" id="kdReal" checked><span>🧪 実験の値に合わせる</span></label>
      <label class="kd-sw"><input type="checkbox" id="kdSound"><span>🔊 音を出す</span></label>
    </div>
    <div id="kdMicroBox" hidden>
      <canvas id="kdMicro" aria-label="果汁の中の拡大図。−極の金属がとけてイオンになり、電子が導線を通って＋極へ流れ、＋極で水素イオンが水素のあわになるようす"></canvas>
      <p id="kdMicroTxt"></p>
    </div>
    <div class="kd-sum">
      <div><span>電池ぜんたいの電圧</span><b id="rE"></b><small id="rEs"></small></div>
      <div><span id="rVl">道具にかかる電圧</span><b id="rV"></b><small id="rVs"></small></div>
      <div><span id="rIl">流れる電流</span><b id="rI"></b><small id="rIs"></small></div>
      <div><span>道具が使う電力</span><b id="rP"></b><small id="rPs"></small></div>
    </div>
    <p class="kd-note" id="kdNote" aria-live="polite"></p>
    <p class="kd-src" id="kdBasis"></p>
    <div class="kd-key">💡 <b>電気は、果物から生まれるのではありません。</b>金属（亜鉛など）が果汁にとけるときのエネルギーが、電気になります。果物は、イオンが動ける液（電解質）の役目です。だから使っているうちに、−極の金属板はとけて、少しずつ軽くなっていきます。</div>

    <h2 class="kd-h">② 予想してから、ためしてみよう</h2>
    <p class="kd-hint">答えをえらぶと、上の実験台がその条件に変わります。</p>
    <div class="kd-cards" id="kdCards"></div>

    <h2 class="kd-h">③ いまの果物と金属板で、何個あれば動く？</h2>
    <div class="kd-tw"><table id="kdNeed"><thead><tr><th>道具</th><th>必要な値</th><th>最少の数</th><th></th></tr></thead><tbody></tbody></table></div>
    <p class="kd-src">「最少の数」は、道具が動く条件をみたす、いちばん少ない果物の数です（直列の数×並列の列の数）。必要な値のもとは、下の解説と参考資料にあります。デジタル時計の必要な値は設定（めやす）です。</p>

    <div class="kd-end" id="kdEnd"></div>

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
  const MET = __MET__, REAL = __REAL__, REAL_SRC = __REALSRC__, FR = __FR__, LD = __LD__, SHALLOW = __SHALLOW__;
  const MK = Object.keys(MET), FK = Object.keys(FR), LK = Object.keys(LD);
  const NS_MAX = 60, NP_MAX = 99999;
  const DEF = { fruit: 'lemon', a: 'zn', b: 'cu', ns: 1, np: 1, deep: true, load: 'orgel', mode: 'real' };
  const st = Object.assign({ zoom: false, sound: false }, DEF);
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let calm = !!(MQ && MQ.matches);
  if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { calm = e.matches; kick(); });

  // ---------- 計算 ----------
  function emfInfo(a, b, mode) {
    if (a === b) return { e: 0, th: 0, rv: null, neg: null, pos: null, real: false, key: null };
    const A = MET[a], B = MET[b], th = Math.abs(A.e - B.e), neg = A.e < B.e ? a : b, pos = A.e < B.e ? b : a;
    const key = [a, b].sort().join('-'), rv = REAL[key] == null ? null : REAL[key], real = mode === 'real' && rv != null;
    return { e: real ? rv : th, th, rv, neg, pos, real, key };
  }
  function evalLoad(E, R, key) {
    const L = LD[key];
    if (L.t === 'none') return { v: E, i: R > 0 ? E / R : 0, state: E > 0 ? 'ok' : 'no' };
    if (L.t === 'res') { const i = E / (R + L.R), v = i * L.R; return { v, i, state: v >= L.vOk - 1e-12 ? 'ok' : (L.vWeak && v >= L.vWeak ? 'weak' : 'no') }; }
    if (L.t === 'led') { if (E > L.vf) { const i = (E - L.vf) / R; return { v: L.vf, i, state: i >= L.iOk ? 'ok' : 'no' }; } return { v: E, i: 0, state: 'no' }; }
    const vAt = E - L.i * R; if (vAt >= L.v - 1e-12) return { v: vAt, i: L.i, state: 'ok' };
    const i = E / (R + L.R); return { v: i * L.R, i, state: 'no' };
  }
  function calc(s) {
    const f = FR[s.fruit], em = emfInfo(s.a, s.b, s.mode), e1 = em.e * f.k, r1 = f.r * (s.deep ? 1 : SHALLOW);
    const E = e1 * s.ns, R = r1 * s.ns / s.np, o = evalLoad(E, R, s.load);
    return Object.assign(o, { emf: e1, E, rInt: R, rCell: r1, p: s.load === 'none' ? 0 : o.v * o.i, works: o.state === 'ok', em, isc: R > 0 ? E / R : 0 });
  }
  function need(s, key) {
    const f = FR[s.fruit], e1 = emfInfo(s.a, s.b, s.mode).e * f.k, r1 = f.r * (s.deep ? 1 : SHALLOW);
    if (!(e1 > 0)) return null;
    let best = null; const MAXP = 1e7;
    for (let ns = 1; ns <= 120; ns++) {
      const ok = n => evalLoad(e1 * ns, r1 * ns / n, key).state === 'ok';
      if (!ok(MAXP)) continue;
      let lo = 1, hi = MAXP; while (lo < hi) { const mid = Math.floor((lo + hi) / 2); if (ok(mid)) hi = mid; else lo = mid + 1; }
      if (!best || ns * lo < best.total) best = { ns, np: lo, total: ns * lo };
    }
    return best;
  }
  let res = calc(st);

  // ---------- 表示のことば ----------
  const num = n => n.toLocaleString('ja-JP');
  const fV = v => (Math.abs(v) < 0.1 && v !== 0 ? (v * 1000).toFixed(1) + ' mV' : v.toFixed(2) + ' V');
  const fA = a => a <= 0 ? '0 mA' : a < 1e-3 ? (a * 1000).toFixed(3) + ' mA' : a < 0.01 ? (a * 1000).toFixed(2) + ' mA' : a < 0.1 ? (a * 1000).toFixed(1) + ' mA' : a < 1 ? (a * 1000).toFixed(0) + ' mA' : a.toFixed(2) + ' A';
  const fW = p => p <= 0 ? '0 mW' : p < 1e-6 ? (p * 1e6).toFixed(3) + ' μW' : p < 1e-3 ? (p * 1e6).toFixed(1) + ' μW' : p < 1 ? (p * 1000).toFixed(2) + ' mW' : p.toFixed(2) + ' W';
  const fO = r => r >= 100 ? num(Math.round(r)) + ' Ω' : r.toFixed(2) + ' Ω';
  const cnt = s => (s.ns === 1 && s.np === 1) ? '1個' : s.np === 1 ? `${s.ns}個（直列）` : s.ns === 1 ? `${num(s.np)}個（並列）` : `${num(s.ns * s.np)}個（直列${s.ns}×並列${num(s.np)}）`;
  function verdict(r) {
    const L = LD[st.load], n = L.n;
    if (r.E <= 0) return ['no', `同じ金属どうしでは、電圧は0Vです。電池にするには、ちがう種類の金属を2枚さします。`];
    if (st.load === 'none') return ['ok', `何もつながないときの電圧は ${fV(r.E)}。両はしをテスターでショートさせると ${fA(r.isc)} 流れます（内部抵抗 ${fO(r.rInt)}）。`];
    if (L.t === 'led') {
      if (r.state === 'ok') return ['ok', `${n}が光りました。流れる電流は ${fA(r.i)}（ふつうの明るさで使うときの20mAの約${(r.i / L.rated * 100).toFixed(r.i / L.rated < 0.1 ? 1 : 0)}%）なので、${r.i / L.rated < 0.25 ? '暗めです' : '明るく光ります'}。`];
      if (r.E <= L.vf) return ['no', `${n}は光りません。光りはじめるには約${L.vf}Vより高い電圧が必要ですが、いまは ${fV(r.E)} です。直列に増やしてみましょう。`];
      return ['no', `電圧は足りていますが、流れる電流が ${fA(r.i)} と小さすぎて、光って見えません。並列に増やしてみましょう。`];
    }
    if (L.t === 'phone') {
      if (r.state === 'ok') return ['ok', `スマホを充電できます。0.5A流しても電圧が ${fV(r.v)} あります。果物は${cnt(st)}です。`];
      return ['no', `スマホは充電できません。5Vで0.5A（2.5W）が必要ですが、${r.E < L.v ? '電圧が ' + fV(r.E) + ' しかありません' : '0.5A流そうとすると電圧が5Vより下がってしまいます'}。`];
    }
    const need = `${L.vOk}V`;
    if (r.state === 'ok') {
      const m = { orgel: '電子オルゴールが鳴りました♪', clock: 'デジタル時計が動きました。', bulb: '豆電球が光りました。', smotor: '光電池用モーターが回りました。', motor: 'モーターが回りました。' }[st.load];
      return ['ok', `${m} 道具にかかる電圧は ${fV(r.v)}、流れる電流は ${fA(r.i)} です。`];
    }
    if (r.state === 'weak') return ['weak', st.load === 'orgel' ? `電子オルゴールは鳴りますが、電圧が ${fV(r.v)} と低いので、音が低くなったり、はずれたりします。直列に1個増やしてみましょう。` : `豆電球がうっすら光ります。かかる電圧は ${fV(r.v)} で、必要な${need}に足りません。`];
    const why = r.E < L.vOk ? `電池ぜんたいの電圧が ${fV(r.E)} で、必要な${need}に足りません。直列に増やしてみましょう。` : `つなぐと電圧が ${fV(r.v)} まで下がってしまいます。果物電池の内部抵抗（${fO(r.rInt)}）が大きく、電流を ${fA(r.i)} しか流せないからです。並列に増やすと電流が増えます。`;
    return ['no', `${n}は動きません。${why}`];
  }
  function basis(r) {
    const em = r.em, f = FR[st.fruit];
    if (!em.neg) return 'ちがう種類の金属を2枚えらぶと、電池になります。';
    const pair = `${MET[em.neg].n}（−極）と${MET[em.pos].n}（＋極）`;
    let s = em.real ? `${pair}の電圧は、実験の値 ${em.rv}V を使っています（${REAL_SRC[em.key]}）。理論値（標準電極電位の差）は ${em.th.toFixed(2)}V です。`
      : em.rv != null ? `${pair}の電圧は、理論値（標準電極電位の差）${em.th.toFixed(2)}V を使っています。実験では約${em.rv}Vです。`
        : `${pair}の電圧は、理論値（標準電極電位の差）${em.th.toFixed(2)}V です。この組み合わせは実験の値を確認できていません。本当の実験では、もっと小さくなることが多いと考えられます。`;
    s += ` ${f.n}の内部抵抗は1個 ${fO(r.rCell)}（${f.kind}：${f.note}${st.deep ? '' : '。浅くさすと約' + SHALLOW.toFixed(2) + '倍'}）。`;
    if (f.k !== 1) s += `${f.n}は、電圧も約${f.k.toFixed(2)}倍として計算しています。`;
    return s;
  }

  // ---------- 実験台の絵 ----------
  const cv = $('kdStage'), cx = cv.getContext('2d');
  let W = 600, Hh = 400, hits = [];
  const anim = { t: 0, nV: 0, nA: 0, spin: 0, last: 0 };
  function fit(c) { const d = Math.min(2, window.devicePixelRatio || 1), w = c.clientWidth || 600, h = c.clientHeight || 400; if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } return [w, h, d]; }
  function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function mkPath(pts) { let L = 0; const len = [0]; for (let i = 1; i < pts.length; i++) { L += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); len.push(L); } return { pts, len, L }; }
  function at(p, s) { let i = 1; while (i < p.len.length - 1 && p.len[i] < s) i++; const a = p.pts[i - 1], b = p.pts[i], u = (s - p.len[i - 1]) / Math.max(1e-6, p.len[i] - p.len[i - 1]); return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u]; }
  function arcPts(a, b, lift) { const o = []; for (let k = 0; k <= 8; k++) { const u = k / 8, mx = (a[0] + b[0]) / 2, my = Math.min(a[1], b[1]) - lift; o.push([(1 - u) * (1 - u) * a[0] + 2 * u * (1 - u) * mx + u * u * b[0], (1 - u) * (1 - u) * a[1] + 2 * u * (1 - u) * my + u * u * b[1]]); } return o; }
  const rangeOf = (v, list) => { for (const x of list) if (v <= x * 1.0001) return x; return list[list.length - 1]; };
  const VR = [1, 3, 10, 30, 100, 300], AR = [1e-4, 1e-3, 1e-2, 0.1, 1, 10];
  const aLab = x => x >= 1 ? x + 'A' : x >= 1e-3 ? (x * 1000) + 'mA' : (x * 1e6) + 'μA';
  const flowF = i => i <= 0 ? 0 : clamp((Math.log10(i) + 6) / 6, 0.05, 1);

  function drawFruit(g, k, x, y, r) {
    g.save(); g.translate(x, y);
    g.fillStyle = 'rgba(60,40,20,.18)'; g.beginPath(); g.ellipse(0, r * 0.92, r * 1.1, r * 0.2, 0, 0, 7); g.fill();
    const body = (rx, ry, c1, c2) => { const gr = g.createRadialGradient(-rx * 0.35, -ry * 0.4, ry * 0.1, 0, 0, Math.max(rx, ry) * 1.1); gr.addColorStop(0, c1); gr.addColorStop(1, c2); g.fillStyle = gr; g.beginPath(); g.ellipse(0, 0, rx, ry, 0, 0, 7); g.fill(); };
    const shine = (rx, ry) => { g.fillStyle = 'rgba(255,255,255,.38)'; g.beginPath(); g.ellipse(-rx * 0.42, -ry * 0.45, rx * 0.2, ry * 0.12, -0.6, 0, 7); g.fill(); };
    if (k === 'lemon') {
      g.fillStyle = '#e8c21f'; g.beginPath(); g.ellipse(-r * 1.12, 0, r * 0.2, r * 0.16, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(r * 1.12, 0, r * 0.2, r * 0.16, 0, 0, 7); g.fill();
      body(r * 1.1, r * 0.84, '#fff07a', '#f2cb1d'); shine(r * 1.1, r * 0.84);
      g.fillStyle = 'rgba(180,140,0,.25)'; for (let i = 0; i < 9; i++) { g.beginPath(); g.arc(Math.cos(i * 2.4) * r * 0.6, Math.sin(i * 1.7) * r * 0.5 + r * 0.1, r * 0.03, 0, 7); g.fill(); }
    } else if (k === 'mikan') {
      body(r * 1.05, r * 0.88, '#ffc45c', '#f28a12'); shine(r * 1.05, r * 0.88);
      g.fillStyle = '#3f8f3a'; g.beginPath(); g.ellipse(0, -r * 0.86, r * 0.13, r * 0.06, 0, 0, 7); g.fill();
      g.fillStyle = 'rgba(160,80,0,.25)'; for (let i = 0; i < 10; i++) { g.beginPath(); g.arc(Math.cos(i * 2.1) * r * 0.62, Math.sin(i * 1.3) * r * 0.5 + r * 0.12, r * 0.028, 0, 7); g.fill(); }
    } else if (k === 'grape') {
      body(r * 1.12, r * 1.0, '#fff3a6', '#f1c94a'); shine(r * 1.12, r);
      g.fillStyle = 'rgba(244,114,96,.20)'; g.beginPath(); g.ellipse(r * 0.3, r * 0.3, r * 0.6, r * 0.45, 0, 0, 7); g.fill();
    } else if (k === 'kiwi') {
      body(r * 1.08, r * 0.86, '#a98a57', '#7a5c33');
      g.strokeStyle = 'rgba(60,40,10,.45)'; g.lineWidth = 1; for (let i = 0; i < 26; i++) { const a = i * 2.39, d = (i % 5) / 5 * 0.8 + 0.1, px = Math.cos(a) * r * d, py = Math.sin(a) * r * 0.75 * d; g.beginPath(); g.moveTo(px, py); g.lineTo(px + 2, py - 3); g.stroke(); }
    } else if (k === 'apple') {
      body(r * 1.02, r * 0.98, '#ff7b6b', '#c81e2b'); shine(r, r);
      g.strokeStyle = '#6b4423'; g.lineWidth = Math.max(2, r * 0.08); g.beginPath(); g.moveTo(0, -r * 0.9); g.quadraticCurveTo(r * 0.06, -r * 1.2, r * 0.2, -r * 1.3); g.stroke();
    } else if (k === 'banana') {
      g.strokeStyle = '#f5d23c'; g.lineCap = 'round'; g.lineWidth = r * 0.78; g.beginPath(); g.moveTo(-r * 1.0, -r * 0.05); g.quadraticCurveTo(0, r * 0.75, r * 1.0, -r * 0.05); g.stroke();
      g.strokeStyle = '#fbe98a'; g.lineWidth = r * 0.22; g.beginPath(); g.moveTo(-r * 0.9, -r * 0.2); g.quadraticCurveTo(0, r * 0.5, r * 0.9, -r * 0.2); g.stroke();
      g.fillStyle = '#6b4423'; g.beginPath(); g.arc(-r * 1.12, -r * 0.2, r * 0.1, 0, 7); g.fill(); g.beginPath(); g.arc(r * 1.12, -r * 0.2, r * 0.09, 0, 7); g.fill();
    } else if (k === 'tomato') {
      body(r * 1.06, r * 0.92, '#ff8a70', '#d92c1f'); shine(r * 1.06, r * 0.92);
      g.fillStyle = '#2f8f3a'; for (let i = 0; i < 5; i++) { g.save(); g.translate(0, -r * 0.84); g.rotate(i * 1.2566 + 0.3); g.beginPath(); g.ellipse(r * 0.2, 0, r * 0.22, r * 0.06, 0, 0, 7); g.fill(); g.restore(); }
    } else if (k === 'potato') {
      body(r * 1.14, r * 0.8, '#e3c595', '#b98f57');
      g.fillStyle = 'rgba(90,60,20,.45)'; [[-0.5, -0.1], [0.2, 0.3], [0.62, -0.15], [-0.15, 0.42], [0.05, -0.3]].forEach(p => { g.beginPath(); g.ellipse(p[0] * r, p[1] * r, r * 0.06, r * 0.035, 0.4, 0, 7); g.fill(); });
    } else {
      g.fillStyle = '#3f9b45'; for (let i = -1; i <= 1; i++) { g.beginPath(); g.ellipse(-r * 1.25, i * r * 0.22, r * 0.34, r * 0.1, i * 0.5, 0, 7); g.fill(); }
      const gr = g.createLinearGradient(0, -r * 0.7, 0, r * 0.7); gr.addColorStop(0, '#ffffff'); gr.addColorStop(1, '#dfe7dc'); g.fillStyle = gr; rr(g, -r * 1.05, -r * 0.62, r * 2.2, r * 1.24, r * 0.55); g.fill();
      g.strokeStyle = 'rgba(120,140,120,.35)'; g.lineWidth = 1; for (let i = -1; i <= 2; i++) { g.beginPath(); g.moveTo(i * r * 0.4, -r * 0.5); g.lineTo(i * r * 0.4 + 2, r * 0.5); g.stroke(); }
    }
    g.restore();
  }
  function drawPlate(g, mk, x, top, w, len, inY) {
    const m = MET[mk], gr = g.createLinearGradient(x - w / 2, 0, x + w / 2, 0);
    gr.addColorStop(0, m.c); gr.addColorStop(0.5, '#ffffff'); gr.addColorStop(1, m.c);
    g.save(); g.globalAlpha = 0.45; g.fillStyle = m.c; g.fillRect(x - w / 2, inY, w, top + len - inY); g.restore();
    g.fillStyle = gr; g.fillRect(x - w / 2, top, w, Math.max(2, inY - top)); g.strokeStyle = 'rgba(15,23,42,.55)'; g.lineWidth = 1; g.strokeRect(x - w / 2 + 0.5, top + 0.5, w - 1, Math.max(2, inY - top) - 1);
  }
  function meter(g, x, y, w, h, val, range, title, col, txt) {
    g.fillStyle = '#fff'; rr(g, x, y, w, h, 10); g.fill(); g.strokeStyle = '#334155'; g.lineWidth = 1.5; g.stroke();
    const px = x + w / 2, py = y + h - 24, R = Math.min(w * 0.42, h - 40);
    g.strokeStyle = '#94a3b8'; g.lineWidth = 1.2; g.beginPath(); g.arc(px, py, R, Math.PI * 1.15, Math.PI * 1.85); g.stroke();
    g.fillStyle = '#475569'; g.font = `700 ${w < 110 ? 8.5 : 10}px system-ui,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (let k = 0; k <= 10; k++) { const a = Math.PI * (1.15 + 0.7 * k / 10), c = Math.cos(a), s = Math.sin(a), l = k % 5 === 0 ? 7 : 4; g.beginPath(); g.moveTo(px + c * R, py + s * R); g.lineTo(px + c * (R - l), py + s * (R - l)); g.stroke(); if (k % 5 === 0) g.fillText(k === 0 ? '0' : k === 5 ? String(+(range.v / 2).toPrecision(2)) : String(range.v), px + c * (R - 15), py + s * (R - 15)); }
    const fr = clamp(val / range.raw, 0, 1.04), a = Math.PI * (1.15 + 0.7 * fr);
    g.strokeStyle = '#dc2626'; g.lineWidth = 2; g.beginPath(); g.moveTo(px, py); g.lineTo(px + Math.cos(a) * (R - 4), py + Math.sin(a) * (R - 4)); g.stroke();
    g.fillStyle = '#334155'; g.beginPath(); g.arc(px, py, 3.5, 0, 7); g.fill();
    g.fillStyle = col; g.font = `900 ${w < 110 ? 11 : 13}px system-ui,sans-serif`; g.textAlign = 'left'; g.fillText(title, x + 7, y + 12);
    g.fillStyle = '#64748b'; g.font = `700 ${w < 110 ? 8.5 : 10}px system-ui,sans-serif`; g.textAlign = 'right'; g.fillText(range.u, x + w - 6, y + 12);
    g.fillStyle = '#0f172a'; g.font = `800 ${w < 110 ? 11 : 13}px system-ui,sans-serif`; g.textAlign = 'center'; g.fillText(txt, px, y + h - 9);
  }
  function drawLoad(g, x, y, w, h, t) {
    const k = st.load, L = LD[k], r = res, on = r.state === 'ok', weak = r.state === 'weak', cxm = x + w / 2, cym = y + (h - 16) / 2 + 2, sm = w < 110;
    g.fillStyle = on ? '#f0fdf4' : weak ? '#fffbeb' : '#f8fafc'; rr(g, x, y, w, h, 10); g.fill(); g.strokeStyle = on ? '#16a34a' : weak ? '#d97706' : '#334155'; g.lineWidth = 1.5; g.stroke();
    g.save(); rr(g, x + 1, y + 1, w - 2, h - 2, 9); g.clip();
    const u = Math.min(w, (h - 16) * 1.25) / 100;
    if (k === 'none') {
      g.fillStyle = '#facc15'; rr(g, cxm - 22 * u, cym - 30 * u, 44 * u, 60 * u, 6 * u); g.fill(); g.fillStyle = '#1e293b'; rr(g, cxm - 16 * u, cym - 24 * u, 32 * u, 18 * u, 3 * u); g.fill();
      g.fillStyle = '#a7f3d0'; g.font = `800 ${Math.max(8, 9 * u)}px ui-monospace,monospace`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(r.E.toFixed(2), cxm, cym - 15 * u);
      g.fillStyle = '#334155'; g.beginPath(); g.arc(cxm, cym + 10 * u, 9 * u, 0, 7); g.fill(); g.strokeStyle = '#facc15'; g.lineWidth = 2; g.beginPath(); g.moveTo(cxm, cym + 10 * u); g.lineTo(cxm + 6 * u, cym + 4 * u); g.stroke();
    } else if (k === 'orgel') {
      g.fillStyle = '#f9a8d4'; rr(g, cxm - 30 * u, cym - 14 * u, 60 * u, 34 * u, 6 * u); g.fill(); g.strokeStyle = '#9d174d'; g.lineWidth = 1.2; g.stroke();
      g.fillStyle = '#831843'; g.beginPath(); g.arc(cxm, cym + 3 * u, 11 * u, 0, 7); g.fill(); g.fillStyle = '#fbcfe8'; for (let i = 0; i < 6; i++) { g.beginPath(); g.arc(cxm + Math.cos(i * 1.047) * 6 * u, cym + 3 * u + Math.sin(i * 1.047) * 6 * u, 1.4 * u, 0, 7); g.fill(); }
      if (on || weak) { g.font = `900 ${Math.max(11, 16 * u)}px system-ui,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; for (let i = 0; i < 3; i++) { const ph = ((t * (weak ? 0.35 : 0.6) + i / 3) % 1), nx = cxm + (i - 1) * 22 * u + Math.sin((t * (weak ? 9 : 3)) + i * 2) * (weak ? 5 : 3) * u, ny = cym - 14 * u - ph * 26 * u; g.globalAlpha = 1 - ph; g.fillStyle = weak ? '#94a3b8' : ['#db2777', '#7c3aed', '#0891b2'][i]; g.fillText(i % 2 ? '♫' : '♪', nx, ny); } g.globalAlpha = 1; }
    } else if (L.t === 'led') {
      const col = k === 'ledR' ? [239, 68, 68] : [59, 130, 246], b = on ? clamp(0.35 + 0.65 * (Math.log10(r.i / L.iOk) / Math.log10(L.rated / L.iOk)), 0.35, 1) : 0;
      if (b > 0) { const gr = g.createRadialGradient(cxm, cym - 8 * u, 2, cxm, cym - 8 * u, 46 * u * (0.5 + b * 0.6)); gr.addColorStop(0, `rgba(${col},${0.85 * b})`); gr.addColorStop(1, `rgba(${col},0)`); g.fillStyle = gr; g.fillRect(x, y, w, h); }
      g.strokeStyle = '#64748b'; g.lineWidth = 2; g.beginPath(); g.moveTo(cxm - 5 * u, cym + 6 * u); g.lineTo(cxm - 5 * u, cym + 30 * u); g.moveTo(cxm + 5 * u, cym + 6 * u); g.lineTo(cxm + 5 * u, cym + 24 * u); g.stroke();
      g.fillStyle = b > 0 ? `rgb(${col.map(c => Math.round(lerp(c * 0.55, Math.min(255, c + 90), b)))})` : `rgb(${col.map(c => Math.round(c * 0.45 + 60))})`;
      g.beginPath(); g.moveTo(cxm - 12 * u, cym + 8 * u); g.lineTo(cxm - 12 * u, cym - 10 * u); g.arc(cxm, cym - 10 * u, 12 * u, Math.PI, 0); g.lineTo(cxm + 12 * u, cym + 8 * u); g.closePath(); g.fill(); g.strokeStyle = 'rgba(15,23,42,.5)'; g.lineWidth = 1; g.stroke();
      g.fillStyle = 'rgba(255,255,255,.55)'; g.beginPath(); g.ellipse(cxm - 5 * u, cym - 12 * u, 2.5 * u, 6 * u, 0.2, 0, 7); g.fill();
    } else if (k === 'clock') {
      g.fillStyle = '#1e293b'; rr(g, cxm - 34 * u, cym - 20 * u, 68 * u, 40 * u, 7 * u); g.fill(); g.fillStyle = on ? '#bef264' : '#94a38a'; rr(g, cxm - 28 * u, cym - 14 * u, 56 * u, 28 * u, 3 * u); g.fill();
      const d = new Date(), hh = String(d.getHours()).padStart(2, '0'), mm = String(d.getMinutes()).padStart(2, '0'), col = Math.floor(t * 2) % 2 === 0 ? ':' : ' ';
      g.fillStyle = on ? '#14532d' : 'rgba(20,83,45,.18)'; g.font = `900 ${Math.max(11, 19 * u)}px ui-monospace,Consolas,monospace`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(on ? hh + col + mm : '--:--', cxm, cym + 1);
    } else if (k === 'bulb') {
      const b = on ? 1 : weak ? 0.3 : 0;
      if (b > 0) { const gr = g.createRadialGradient(cxm, cym - 8 * u, 2, cxm, cym - 8 * u, 50 * u * (0.5 + b * 0.5)); gr.addColorStop(0, `rgba(253,224,71,${0.9 * b})`); gr.addColorStop(1, 'rgba(253,224,71,0)'); g.fillStyle = gr; g.fillRect(x, y, w, h); }
      g.fillStyle = '#9ca3af'; rr(g, cxm - 8 * u, cym + 8 * u, 16 * u, 14 * u, 2 * u); g.fill(); g.strokeStyle = '#4b5563'; g.lineWidth = 1; for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(cxm - 8 * u, cym + (11 + i * 4) * u); g.lineTo(cxm + 8 * u, cym + (12.5 + i * 4) * u); g.stroke(); }
      g.fillStyle = b > 0 ? `rgba(254,${Math.round(240 - 20 * (1 - b))},138,${0.5 + 0.5 * b})` : 'rgba(226,232,240,.7)'; g.beginPath(); g.arc(cxm, cym - 8 * u, 17 * u, 0, 7); g.fill(); g.strokeStyle = 'rgba(15,23,42,.45)'; g.stroke();
      g.strokeStyle = b > 0 ? '#ea580c' : '#64748b'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(cxm - 5 * u, cym + 8 * u); g.lineTo(cxm - 6 * u, cym - 6 * u); for (let i = 0; i < 4; i++) g.lineTo(cxm - 6 * u + (i + 0.5) * 3 * u, cym - (i % 2 ? 6 : 11) * u); g.lineTo(cxm + 6 * u, cym - 6 * u); g.lineTo(cxm + 5 * u, cym + 8 * u); g.stroke();
    } else if (k === 'smotor' || k === 'motor') {
      const big = k === 'motor';
      g.fillStyle = big ? '#cbd5e1' : '#fde68a'; rr(g, cxm - 14 * u, cym - 4 * u, 28 * u, 30 * u, 5 * u); g.fill(); g.strokeStyle = '#475569'; g.lineWidth = 1.2; g.stroke();
      g.fillStyle = '#475569'; g.fillRect(cxm - 2 * u, cym - 12 * u, 4 * u, 9 * u);
      g.save(); g.translate(cxm, cym - 13 * u); g.rotate(anim.spin); g.fillStyle = on ? (big ? '#0ea5e9' : '#f97316') : '#94a3b8';
      for (let i = 0; i < 3; i++) { g.rotate(Math.PI * 2 / 3); g.beginPath(); g.ellipse(13 * u, 0, 13 * u, 4.2 * u, 0.25, 0, 7); g.fill(); }
      g.fillStyle = '#1e293b'; g.beginPath(); g.arc(0, 0, 3 * u, 0, 7); g.fill(); g.restore();
    } else if (k === 'phone') {
      g.fillStyle = '#0f172a'; rr(g, cxm - 17 * u, cym - 30 * u, 34 * u, 60 * u, 6 * u); g.fill(); g.fillStyle = on ? '#052e16' : '#1e293b'; rr(g, cxm - 14 * u, cym - 25 * u, 28 * u, 50 * u, 3 * u); g.fill();
      g.strokeStyle = on ? '#4ade80' : '#64748b'; g.lineWidth = 1.5; rr(g, cxm - 8 * u, cym - 12 * u, 16 * u, 26 * u, 2 * u); g.stroke(); g.fillStyle = on ? '#4ade80' : '#64748b'; g.fillRect(cxm - 3 * u, cym - 15 * u, 6 * u, 3 * u);
      if (on) { const f = (t * 0.4) % 1; g.fillRect(cxm - 6 * u, cym + 12 * u - 22 * u * f, 12 * u, 22 * u * f); g.fillStyle = '#fef08a'; g.font = `900 ${Math.max(10, 13 * u)}px system-ui,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('⚡', cxm, cym); }
      else { g.strokeStyle = '#f87171'; g.lineWidth = 2; g.beginPath(); g.moveTo(cxm - 5 * u, cym - 4 * u); g.lineTo(cxm + 5 * u, cym + 6 * u); g.moveTo(cxm + 5 * u, cym - 4 * u); g.lineTo(cxm - 5 * u, cym + 6 * u); g.stroke(); }
    }
    g.restore();
    g.fillStyle = on ? '#166534' : weak ? '#92400e' : '#334155'; g.font = `800 ${sm ? 9.5 : 11.5}px system-ui,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
    const tag = k === 'none' ? '' : on ? ' ◯' : weak ? ' △' : ' ×';
    g.fillText((sm && L.n.length > 7 ? L.s : L.n) + tag, cxm, y + h - 9);
  }

  function drawStage() {
    const [w, h, d] = fit(cv), g = cx; W = w; Hh = h; g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, w, h);
    const nar = w < 520, t = anim.t, r = res, em = r.em; hits = [];
    const xl = nar ? 14 : 24, xr = w - xl, gap = nar ? 6 : 18, bh = nar ? 88 : Math.min(124, h * 0.3);
    let bw = (xr - 10 - (xl - 8) - 2 * gap) / 3; const bwc = Math.min(bw, 168);
    const yTop = nar ? 8 : 12, yLead = yTop + 9, yB0 = yTop + 20, yW = yB0 + bh - 9;
    const x0V = xl - 8, x0A = x0V + bw + gap + (bw - bwc) / 2, x0L = x0V + 2 * (bw + gap) + (bw - bwc) / 2;
    const yBench = yW + (nar ? 16 : 20);
    // 背景
    let gr = g.createLinearGradient(0, 0, 0, yBench); gr.addColorStop(0, '#e6f4fb'); gr.addColorStop(1, '#fdf7e7'); g.fillStyle = gr; g.fillRect(0, 0, w, yBench);
    gr = g.createLinearGradient(0, yBench, 0, h); gr.addColorStop(0, '#e2b987'); gr.addColorStop(1, '#c79562'); g.fillStyle = gr; g.fillRect(0, yBench, w, h - yBench);
    g.fillStyle = '#a97848'; g.fillRect(0, yBench, w, 4); g.strokeStyle = 'rgba(120,80,40,.22)'; g.lineWidth = 1; for (let yy = yBench + 34; yy < h; yy += 34) { g.beginPath(); g.moveTo(0, yy); g.lineTo(w, yy); g.stroke(); }
    // 果物のならび
    const availH = h - yBench - 30, rowsMax = clamp(Math.floor(availH / 78), 1, 3), colsMax = clamp(Math.floor((xr - xl - 30) / (nar ? 58 : 96)), 2, 6);
    const cols = Math.min(st.ns, colsMax), rows = Math.min(st.np, rowsMax), gCol = st.ns < colsMax && st.ns < NS_MAX, gRow = st.np < rowsMax;
    const gStrip = gRow ? 46 : 0, cw = Math.min((xr - xl - 30) / Math.max(2, cols + (gCol ? 1 : 0)), 176), ch = Math.min((availH - gStrip) / rows, 196);
    const fr = Math.max(14, Math.min(cw * 0.36, ch * 0.3)), gx0 = xl + 15 + ((xr - xl - 30) - cw * (cols + (gCol ? 1 : 0))) / 2, gy0 = yBench + 6 + Math.max(0, (availH - gStrip - ch * rows) / 2);
    const pw = Math.max(5, fr * 0.2), pl = fr * 1.75;
    const aNeg = em.neg === st.a, flowing = r.i > 0 && st.load !== 'none' && em.neg, f = flowF(r.i);
    const paths = [], cells = [];
    for (let rI = 0; rI < rows; rI++) {
      const fy = gy0 + ch * rI + ch * 0.66, inY = fy - fr * 0.62, top = (st.deep ? fy + fr * 0.35 : fy - fr * 0.25) - pl, ytop = fy - fr * 2.1 + (st.deep ? fr * 0.2 : -fr * 0.0), yr = ytop - 9;
      const row = [];
      for (let c = 0; c < cols; c++) { const fx = gx0 + cw * (c + 0.5); row.push({ fx, fy, xa: fx - fr * 0.4, xb: fx + fr * 0.4, top, inY }); }
      cells.push(row);
      const A0 = row[0], BN = row[cols - 1], ext = [[A0.xa, top], [A0.xa, yr], [xl, yr], [xl, yW], [xr, yW], [xr, yr], [BN.xb, yr], [BN.xb, top]];
      paths.push({ p: mkPath(ext), main: true, yr });
      for (let c = 0; c < cols - 1; c++) paths.push({ p: mkPath(arcPts([row[c + 1].xa, top], [row[c].xb, top], 13)), link: true });
    }
    // 導線
    g.lineJoin = 'round'; g.lineCap = 'round';
    const wire = (pts, col, lw) => { g.strokeStyle = 'rgba(15,23,42,.35)'; g.lineWidth = lw + 1.6; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.stroke(); g.strokeStyle = col; g.lineWidth = lw; g.stroke(); };
    wire([[xl, yW], [xl, yTop + bh - 2]], '#111827', 2.2); wire([[x0V + bwc - 2, yLead], [xr, yLead], [xr, yW]], '#dc2626', 2.2);
    paths.forEach(o => wire(o.p.pts, o.link ? '#f59e0b' : '#16a34a', 2.6));
    g.fillStyle = '#0f172a'; [[xl, yW], [xr, yW]].forEach(p => { g.beginPath(); g.arc(p[0], p[1], 3.4, 0, 7); g.fill(); });
    // 電子のつぶ
    if (flowing) {
      const sp = lerp(64, 20, f), speed = lerp(14, 70, f), dir = aNeg ? 1 : -1;
      paths.forEach(o => {
        const L = o.p.L, ph = (((calm ? 0.37 * sp : t * speed) * dir) % sp + sp) % sp;
        for (let s = ph; s < L; s += sp) { const q = at(o.p, s); g.fillStyle = '#fde047'; g.beginPath(); g.arc(q[0], q[1], 3.6, 0, 7); g.fill(); g.strokeStyle = '#a16207'; g.lineWidth = 1; g.stroke(); }
      });
    }
    // 果物と金属板
    cells.forEach(row => row.forEach(c => {
      drawPlate(g, st.a, c.xa, c.top, pw, pl, c.inY); drawPlate(g, st.b, c.xb, c.top, pw, pl, c.inY);
      g.save(); g.globalAlpha = 0.999; drawFruit(g, st.fruit, c.fx, c.fy, fr); g.restore();
      g.save(); g.globalAlpha = 0.5; g.fillStyle = MET[st.a].c; g.fillRect(c.xa - pw / 2, c.inY, pw, Math.max(0, c.top + pl - c.inY)); g.fillStyle = MET[st.b].c; g.fillRect(c.xb - pw / 2, c.inY, pw, Math.max(0, c.top + pl - c.inY)); g.restore();
      g.strokeStyle = 'rgba(15,23,42,.35)'; g.lineWidth = 1; g.setLineDash([2, 2]); g.strokeRect(c.xa - pw / 2, c.inY, pw, Math.max(0, c.top + pl - c.inY)); g.strokeRect(c.xb - pw / 2, c.inY, pw, Math.max(0, c.top + pl - c.inY)); g.setLineDash([]);
    }));
    // 金属板のラベル（左上の果物だけ）
    if (cells.length) {
      const c = cells[0][0]; g.font = `800 ${nar ? 9.5 : 11}px system-ui,sans-serif`; g.textBaseline = 'middle';
      const lab = (x, mk, al) => { const neg = em.neg === mk && em.neg !== em.pos, s = MET[mk].s + (em.neg ? (neg ? ' −極' : ' ＋極') : ''), tw = g.measureText(s).width + 8; const bx = al < 0 ? x - pw / 2 - tw - 2 : x + pw / 2 + 2, by = c.top + 2; g.fillStyle = 'rgba(255,255,255,.9)'; rr(g, bx, by, tw, 15, 4); g.fill(); g.fillStyle = em.neg ? (neg ? '#1d4ed8' : '#b91c1c') : '#334155'; g.textAlign = 'left'; g.fillText(s, bx + 4, by + 8); };
      lab(c.xa, st.a, -1); if (cols === 1 || cw > fr * 2.6) lab(c.xb, st.b, 1);
    }
    // 追加の「＋」
    const ghost = (x, y, label, act, side) => { const R = side ? 15 : clamp(fr * 0.62, 15, 26); g.setLineDash([5, 4]); g.strokeStyle = '#0e7490'; g.lineWidth = 2; g.fillStyle = 'rgba(236,254,255,.75)'; g.beginPath(); g.arc(x, y, R, 0, 7); g.fill(); g.stroke(); g.setLineDash([]); g.fillStyle = '#0e7490'; g.font = `900 ${R * 1.1}px system-ui,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('＋', x, y + 1); g.font = `800 ${nar ? 10 : 11.5}px system-ui,sans-serif`; if (side) { g.textAlign = 'left'; g.fillText(label, x + R + 6, y + 1); hits.push({ x: x + 30, y, r: R + 34, act }); } else { g.fillText(label, x, y + R + 10); hits.push({ x, y, r: R + 14, act }); } };
    if (gCol) ghost(gx0 + cw * (cols + 0.5), gy0 + ch * 0.66 - (rows > 1 ? fr * 0.5 : 0), rows > 1 ? '' : '直列に追加', 'ns');
    if (gRow) ghost(gx0 + cw * 0.5 - 20, gy0 + ch * rows + 22, '並列に追加', 'np', true);
    // 計器と道具
    const vr = rangeOf(r.v, VR), ar = rangeOf(st.load === 'none' ? r.isc : r.i, AR), iShow = st.load === 'none' ? 0 : r.i;
    meter(g, x0V, yTop, bwc, bh, anim.nV * vr, { v: vr, raw: vr, u: '〜' + vr + 'V' }, '電圧計 V', '#1d4ed8', fV(r.v));
    const arr = rangeOf(Math.max(iShow, 1e-9), AR);
    meter(g, x0A, yB0, bwc, bh, anim.nA * arr, { v: arr >= 1 ? arr : arr >= 1e-3 ? arr * 1000 : arr * 1e6, raw: arr, u: '〜' + aLab(arr) }, '電流計 A', '#b45309', fA(iShow));
    drawLoad(g, x0L, yB0, bwc, bh, t);
    // 電子の向きの矢印
    if (flowing) {
      const ax = (x0A + bwc + x0L) / 2, dir = aNeg ? 1 : -1; g.fillStyle = '#a16207'; g.beginPath(); g.moveTo(ax + 6 * dir, yW); g.lineTo(ax - 5 * dir, yW - 5); g.lineTo(ax - 5 * dir, yW + 5); g.closePath(); g.fill();
      g.font = `800 ${nar ? 9 : 10.5}px system-ui,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'top'; g.fillStyle = '#713f12';
      if (!nar) g.fillText('電子の向き', ax, yW + 8);
    }
    // 下の説明
    g.font = `800 ${nar ? 10 : 12}px system-ui,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
    const trunc = st.ns > cols || st.np > rows, cap = trunc ? `絵は一部だけ。ほんとうは 直列${st.ns}個 × 並列${num(st.np)}列 ＝ ${num(st.ns * st.np)}個` : `${FR[st.fruit].n} ${cnt(st)}　${flowing ? '黄色のつぶ＝電子（−極から＋極へ）' : ''}`;
    const tw = Math.min(w - 12, g.measureText(cap).width + 18); g.fillStyle = 'rgba(255,255,255,.88)'; rr(g, (w - tw) / 2, h - 22, tw, 18, 9); g.fill(); g.fillStyle = trunc ? '#9a3412' : '#334155'; g.fillText(cap, w / 2, h - 12.5, w - 20);
  }

  // ---------- 果汁の中の拡大図 ----------
  const mc = $('kdMicro'), mx = mc.getContext('2d');
  const mic = { H: [], A: [], M: [], B: [], E: [], acc: 0, eat: 0, seeded: false, key: '' };
  function micSeed() { mic.H = []; mic.A = []; mic.M = []; mic.B = []; mic.E = []; mic.eat = 0; let s = 7; const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; for (let i = 0; i < 18; i++) mic.H.push({ x: rnd(), y: rnd(), vx: 0, vy: 0, go: 0 }); for (let i = 0; i < 10; i++) mic.A.push({ x: rnd(), y: rnd() }); mic.seeded = true; }
  function micStep(dt) {
    const r = res, em = r.em, flowing = r.i > 0 && st.load !== 'none' && em.neg, f = flowF(r.i), negL = em.neg === st.a;
    const jit = (p, k) => { p.x = clamp(p.x + (Math.random() - 0.5) * k * dt, 0.02, 0.98); p.y = clamp(p.y + (Math.random() - 0.5) * k * dt, 0.03, 0.97); };
    mic.A.forEach(p => { jit(p, 0.5); if (flowing) p.x = clamp(p.x + (negL ? -1 : 1) * 0.012 * dt, 0.02, 0.98); });
    mic.H.forEach(p => { if (p.go) { const tx = negL ? 0.985 : 0.015; p.x += (tx - p.x) * Math.min(1, dt * 2.4); p.y += (p.ty - p.y) * Math.min(1, dt * 2.4); } else { jit(p, 0.55); if (flowing) p.x = clamp(p.x + (negL ? 1 : -1) * 0.015 * dt, 0.02, 0.98); } });
    mic.M.forEach(p => { p.age += dt; p.x += p.vx * dt; jit(p, 0.3); });
    mic.M = mic.M.filter(p => p.age < 9 && p.x > 0.01 && p.x < 0.99);
    mic.B.forEach(p => { p.y -= dt * (0.16 + p.r * 0.3); p.x += Math.sin(p.y * 30) * 0.02 * dt; });
    mic.B = mic.B.filter(p => p.y > -0.1);
    mic.E.forEach(p => p.s += dt * 0.55); mic.E = mic.E.filter(p => p.s < 1);
    if (flowing) {
      mic.acc += dt * (0.5 + 2.6 * f);
      while (mic.acc >= 1) {
        mic.acc -= 1; const y = 0.12 + Math.random() * 0.8;
        mic.M.push({ x: negL ? 0.03 : 0.97, y, vx: (negL ? 1 : -1) * (0.05 + Math.random() * 0.04), age: 0 }); mic.eat = Math.min(1, mic.eat + 0.012);
        mic.E.push({ s: 0, y }); mic.E.push({ s: -0.12, y });
        const free = mic.H.filter(p => !p.go).sort((a, b) => negL ? b.x - a.x : a.x - b.x).slice(0, 2), ty = 0.15 + Math.random() * 0.7;
        free.forEach((p, i) => { p.go = 1; p.ty = ty + i * 0.05; p.t0 = 0; });
      }
      mic.H.forEach(p => { if (p.go) { p.t0 += dt; if (p.t0 > 1.1) { if (!p.done) { p.done = 1; } } } });
      const arrived = mic.H.filter(p => p.go && p.t0 > 1.1);
      for (let i = 0; i + 1 < arrived.length; i += 2) { const a = arrived[i], b = arrived[i + 1]; mic.B.push({ x: negL ? 0.955 : 0.045, y: (a.y + b.y) / 2, r: 0.5 + Math.random() * 0.5 }); [a, b].forEach(p => { p.go = 0; p.done = 0; p.x = 0.3 + Math.random() * 0.4; p.y = 0.1 + Math.random() * 0.8; }); }
    }
  }
  function drawMicro() {
    const [w, h, d] = fit(mc), g = mx; g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, w, h);
    const r = res, em = r.em, nar = w < 520, negL = em.neg === st.a, flowing = r.i > 0 && st.load !== 'none' && em.neg;
    const pwd = w * (nar ? 0.13 : 0.1), xL0 = w * 0.07, xR0 = w - w * 0.07 - pwd, yPl = h * 0.12, ySurf = h * 0.3, yBot = h * 0.97, jx0 = xL0 + pwd, jx1 = xR0, jw = jx1 - jx0, jh = yBot - ySurf - 6;
    g.fillStyle = '#eef6fb'; g.fillRect(0, 0, w, h);
    const fcol = { lemon: '#fff3a3', mikan: '#ffd9a0', grape: '#ffe9a8', kiwi: '#d5ecae', apple: '#fff1d6', banana: '#fff4c2', tomato: '#ffc9bd', potato: '#f5e7c4', daikon: '#f4f8ef' }[st.fruit];
    g.fillStyle = fcol; g.fillRect(0, ySurf, w, h - ySurf); g.strokeStyle = 'rgba(120,100,40,.16)'; g.lineWidth = 1;
    for (let i = 0; i < 26; i++) { const px = ((i * 97) % 100) / 100 * w, py = ySurf + ((i * 53) % 100) / 100 * (h - ySurf); g.beginPath(); g.ellipse(px, py, 22, 12, (i % 5) * 0.5, 0, 7); g.stroke(); }
    g.fillStyle = 'rgba(71,85,105,.75)'; g.font = `800 ${nar ? 10 : 12}px system-ui,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('果汁（電解質）', w / 2, ySurf + 12);
    // 板
    const plate = (x0, mk, isNeg) => { const m = MET[mk], gr = g.createLinearGradient(x0, 0, x0 + pwd, 0); gr.addColorStop(0, m.c); gr.addColorStop(0.5, '#fff'); gr.addColorStop(1, m.c); g.fillStyle = gr; g.fillRect(x0, yPl, pwd, yBot - yPl); g.strokeStyle = '#334155'; g.lineWidth = 1.5; g.strokeRect(x0, yPl, pwd, yBot - yPl);
      if (isNeg && mic.eat > 0) { g.fillStyle = fcol; const inner = x0 === xL0 ? x0 + pwd : x0; for (let i = 0; i < 9; i++) { const yy = ySurf + 14 + ((i * 37) % 100) / 100 * (jh - 20), rad = (3 + (i % 4) * 2.2) * mic.eat; g.beginPath(); g.arc(inner, yy, rad, 0, 7); g.fill(); } }
      g.fillStyle = '#0f172a'; g.font = `900 ${nar ? 11 : 13}px system-ui,sans-serif`; g.textAlign = 'center'; g.fillText(m.sn + ' ' + m.s, x0 + pwd / 2, yPl + 14);
      if (em.neg) { g.fillStyle = isNeg ? '#1d4ed8' : '#b91c1c'; g.fillText(isNeg ? '−極' : '＋極', x0 + pwd / 2, yPl + 30); } };
    plate(xL0, st.a, em.neg === st.a); plate(xR0, st.b, em.neg === st.b && st.a !== st.b);
    // 導線
    const wy = h * 0.06, wp = mkPath([[xL0 + pwd / 2, yPl], [xL0 + pwd / 2, wy], [xR0 + pwd / 2, wy], [xR0 + pwd / 2, yPl]]);
    g.strokeStyle = '#16a34a'; g.lineWidth = 3; g.beginPath(); wp.pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.stroke();
    g.fillStyle = '#fff'; rr(g, w / 2 - 44, wy - 10, 88, 20, 10); g.fill(); g.strokeStyle = '#334155'; g.lineWidth = 1.2; g.stroke(); g.fillStyle = '#334155'; g.font = `800 ${nar ? 10 : 11}px system-ui,sans-serif`; g.fillText(st.load === 'none' ? '（つないでいない）' : LD[st.load].s, w / 2, wy + 0.5);
    const P = (p) => [jx0 + p.x * jw, ySurf + 6 + p.y * jh];
    const ball = (x, y, rad, col, txt, tc) => { g.fillStyle = col; g.beginPath(); g.arc(x, y, rad, 0, 7); g.fill(); g.strokeStyle = 'rgba(15,23,42,.4)'; g.lineWidth = 1; g.stroke(); g.fillStyle = tc || '#fff'; g.font = `800 ${Math.max(8, rad * 0.9)}px system-ui,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, x, y + 0.5); };
    const rb = nar ? 8 : 10;
    mic.A.forEach(p => { const q = P(p); ball(q[0], q[1], rb, '#86efac', '−', '#14532d'); });
    mic.H.forEach(p => { const q = P(p); ball(q[0], q[1], rb, '#f87171', 'H⁺'); });
    if (em.neg) { const m = MET[em.neg]; mic.M.forEach(p => { const q = P(p); g.globalAlpha = clamp(1.4 - p.age / 7, 0, 1); ball(q[0], q[1], rb + 2, m.ic, m.s + (m.z === 3 ? '³⁺' : '²⁺')); g.globalAlpha = 1; }); }
    mic.B.forEach(p => { const q = P(p); if (q[1] < ySurf - 4) return; g.strokeStyle = '#0ea5e9'; g.lineWidth = 1.5; g.fillStyle = 'rgba(255,255,255,.7)'; g.beginPath(); g.arc(q[0], q[1], rb * (0.7 + p.r * 0.5), 0, 7); g.fill(); g.stroke(); g.fillStyle = '#0369a1'; g.font = `800 ${Math.max(7.5, rb * 0.75)}px system-ui,sans-serif`; g.fillText('H₂', q[0], q[1] + 0.5); });
    // 電子
    if (em.neg) {
      const draw = s => { const u = negL ? s : 1 - s, q = at(wp, clamp(u, 0, 1) * wp.L); ball(q[0], q[1], nar ? 6 : 7, '#fde047', 'e⁻', '#713f12'); };
      if (calm && flowing) [0.2, 0.5, 0.8].forEach(draw); else mic.E.forEach(p => { if (p.s >= 0) draw(p.s); });
      if (flowing) { const dir = negL ? 1 : -1, ax = w / 2 + (nar ? 70 : 90) * dir; g.fillStyle = '#a16207'; g.beginPath(); g.moveTo(ax + 7 * dir, wy); g.lineTo(ax - 5 * dir, wy - 6); g.lineTo(ax - 5 * dir, wy + 6); g.closePath(); g.fill(); }
    }
    if (!flowing) { g.fillStyle = 'rgba(15,23,42,.78)'; const s = !em.neg ? '同じ金属どうしでは、電子は流れません' : st.load === 'none' ? '道具をつなぐと、電子が流れはじめます' : '電流がほとんど流れていません'; g.font = `800 ${nar ? 11 : 13}px system-ui,sans-serif`; const tw = g.measureText(s).width + 20; rr(g, (w - tw) / 2, h * 0.56, tw, 24, 12); g.fill(); g.fillStyle = '#fff'; g.fillText(s, w / 2, h * 0.56 + 12.5); }
  }
  function microText() {
    const em = res.em; if (!em.neg) return '同じ金属を2枚さしても、とけやすさに差がないので、電子は流れません。';
    const n = MET[em.neg], p = MET[em.pos];
    return `<b>−極（${n.n}）</b>：${n.n}がとけて${n.n}イオンになり、電子を板に残します。 ${n.s} → ${n.ion} ＋ ${n.z}e⁻<br><b>＋極（${p.n}）</b>：果汁の水素イオン（赤）が、流れてきた電子を受け取って水素のあわになります。 2H⁺ ＋ 2e⁻ → H₂<br>黄色＝電子 e⁻、緑＝果汁の中のマイナスのイオン（クエン酸イオンなど）。${p.n}の板はとけません。`;
  }

  // ---------- 音 ----------
  let AC = null, sndT = null, hum = null, noteI = 0, lastOk = false;
  const MEL = [523.25, 659.25, 783.99, 1046.5, 880, 783.99, 659.25, 587.33, 523.25, 587.33, 659.25, 783.99, 659.25, 587.33, 523.25, 0];
  function beep(fq, dur, type, vol) { if (!AC) return; const o = AC.createOscillator(), gn = AC.createGain(); o.type = type; o.frequency.value = fq; gn.gain.setValueAtTime(vol, AC.currentTime); gn.gain.exponentialRampToValueAtTime(0.0001, AC.currentTime + dur); o.connect(gn); gn.connect(AC.destination); o.start(); o.stop(AC.currentTime + dur + 0.03); }
  function humSet(on) { if (!AC) return; if (on && !hum) { const o = AC.createOscillator(), gn = AC.createGain(); o.type = 'sawtooth'; o.frequency.value = st.load === 'motor' ? 120 : 70; gn.gain.value = 0.018; o.connect(gn); gn.connect(AC.destination); o.start(); hum = { o, gn }; } else if (!on && hum) { try { hum.o.stop(); } catch (e) { } hum = null; } }
  function sndTick() {
    if (!st.sound || !AC) return; const r = res, k = st.load;
    if (k === 'orgel' && r.state !== 'no') { const fq = MEL[noteI++ % MEL.length]; if (fq) beep(fq * (r.state === 'weak' ? 0.6 + Math.random() * 0.08 : 1), 0.24, 'triangle', 0.07); }
    humSet((k === 'motor' || k === 'smotor') && r.state === 'ok');
  }
  function sndState() {
    if (st.sound) { if (!AC) { try { AC = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { AC = null; } } if (AC && AC.state === 'suspended') AC.resume(); if (!sndT) sndT = setInterval(sndTick, 250); }
    else { if (sndT) { clearInterval(sndT); sndT = null; } humSet(false); }
  }

  // ---------- 画面の更新 ----------
  function chips(box, keys, labelOf, cur, on) {
    const el = $(box); keys.forEach(k => { const b = document.createElement('button'); b.type = 'button'; b.dataset.k = k; b.innerHTML = labelOf(k); b.addEventListener('click', () => on(k)); el.appendChild(b); });
  }
  function markChips(box, cur) { $(box).querySelectorAll('button').forEach(b => { const on = b.dataset.k === cur; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); }); }
  function needRows() {
    const tb = $('kdNeed').querySelector('tbody'); tb.innerHTML = '';
    LK.filter(k => k !== 'none').forEach(k => {
      const L = LD[k], nd = need(st, k), tr = document.createElement('tr');
      tr.innerHTML = `<td>${L.e} ${L.n}</td><td>${L.needV}V・${fA(L.needA)}</td><td>${nd ? `<b>${num(nd.total)}個</b><br><small>直列${nd.ns}×並列${num(nd.np)}</small>` : '—（電圧が0V）'}</td><td>${nd ? `<button type="button" data-k="${k}">ためす</button>` : ''}</td>`;
      tb.appendChild(tr);
    });
    tb.querySelectorAll('button').forEach(b => b.addEventListener('click', () => { const nd = need(st, b.dataset.k); if (nd) { set({ load: b.dataset.k, ns: nd.ns, np: nd.np }); $('kdWrap').scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'center' }); } }));
  }
  let lastNeedKey = '';
  function update() {
    st.ns = clamp(Math.round(st.ns), 1, NS_MAX); st.np = clamp(Math.round(st.np), 1, NP_MAX);
    res = calc(st); const r = res, L = LD[st.load];
    markChips('kdFruit', st.fruit); markChips('kdMA', st.a); markChips('kdMB', st.b); markChips('kdLoad', st.load);
    $('kdNs').textContent = st.ns + '個'; $('kdNp').textContent = num(st.np) + '列';
    $('kdDeep').checked = st.deep; $('kdReal').checked = st.mode === 'real'; $('kdSound').checked = st.sound;
    $('kdAuto').disabled = st.load === 'none';
    $('rE').textContent = fV(r.E); $('rEs').textContent = `1個 ${r.emf.toFixed(2)}V × 直列${st.ns}個`;
    if (st.load === 'none') { $('rVl').textContent = '内部抵抗（ぜんたい）'; $('rV').textContent = fO(r.rInt); $('rVs').textContent = `1個 ${fO(r.rCell)}`; $('rIl').textContent = 'ショートさせた時の電流'; $('rI').textContent = fA(r.isc); $('rIs').textContent = 'テスターで測る値'; $('rP').textContent = '—'; $('rPs').textContent = '道具をえらぶと出ます'; }
    else { $('rVl').textContent = L.t === 'phone' && r.state === 'ok' ? '0.5A流した時の電圧' : '道具にかかる電圧'; $('rV').textContent = fV(r.v); $('rVs').textContent = `必要：${L.needV}V`; $('rIl').textContent = '流れる電流'; $('rI').textContent = fA(r.i); $('rIs').textContent = `必要：${fA(L.needA)}`; $('rP').textContent = fW(r.p); $('rPs').textContent = `内部抵抗 ${fO(r.rInt)}`; }
    const vd = verdict(r), nt = $('kdNote'); nt.className = 'kd-note ' + vd[0]; nt.textContent = (vd[0] === 'ok' ? '◯ ' : vd[0] === 'weak' ? '△ ' : '× ') + vd[1];
    $('kdBasis').textContent = basis(r);
    const nk = [st.fruit, st.a, st.b, st.deep, st.mode].join('|'); if (nk !== lastNeedKey) { lastNeedKey = nk; needRows(); mic.M = []; mic.B = []; mic.E = []; mic.eat = 0; mic.H.forEach(p => { p.go = 0; }); }
    $('kdMicroBox').hidden = !st.zoom; $('kdZoom').textContent = st.zoom ? '🔍 拡大図をとじる' : '🔍 果汁の中を拡大して見る'; if (st.zoom) $('kdMicroTxt').innerHTML = microText();
    const ph = need(Object.assign({}, st), 'phone'), f = FR[st.fruit];
    $('kdEnd').innerHTML = r.em.neg ? `いまの組み合わせ（${f.n}・${MET[r.em.neg].n}と${MET[r.em.pos].n}）の電池は、1個で <b>${r.emf.toFixed(2)}V</b>、取り出せる電力は最大で <b>${fW(r.emf * r.emf / (4 * r.rCell))}</b> です。スマホの充電（5V・0.5A）には、<b>${ph ? num(ph.total) + '個' : '—'}</b>${ph ? `（直列${ph.ns}×並列${num(ph.np)}）` : ''}が必要です。` : '同じ金属を2枚さしても、電池にはなりません。ちがう金属をえらんでみましょう。';
    if (st.sound && AC && r.state === 'ok' && !lastOk && ['ledR', 'ledB', 'bulb', 'clock', 'phone'].includes(st.load)) beep(1318.5, 0.12, 'sine', 0.06);
    lastOk = r.state === 'ok'; sndState(); kick();
  }
  function set(o) { Object.keys(o || {}).forEach(k => { if (k === 'metalA') st.a = o[k]; else if (k === 'metalB') st.b = o[k]; else if (k === 'n') { if ((o.conn || 'series') === 'parallel') { st.np = o[k]; st.ns = 1; } else { st.ns = o[k]; st.np = 1; } } else if (k === 'conn') { } else if (k in st) st[k] = o[k]; }); update(); }

  // ---------- アニメーション ----------
  const VIS = { kdStage: true, kdMicro: true }; let raf = 0;
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => { es.forEach(e => VIS[e.target.id] = e.isIntersecting); kick(); }, { rootMargin: '80px' }); io.observe(cv); io.observe(mc); }
  function targets() { const r = res, vr = rangeOf(r.v, VR), iS = st.load === 'none' ? 0 : r.i, ar = rangeOf(Math.max(iS, 1e-9), AR); return [r.v / vr, iS / ar]; }
  function frame(now) {
    raf = 0; const dt = Math.min(0.05, anim.last ? (now - anim.last) / 1000 : 0.016); anim.last = now;
    advance(dt, VIS.kdStage, st.zoom && VIS.kdMicro);
    if (!document.hidden && (VIS.kdStage || (st.zoom && VIS.kdMicro))) raf = requestAnimationFrame(frame);
  }
  function advance(dt, a, b) {
    anim.t += dt; const tg = targets(); anim.nV += (tg[0] - anim.nV) * Math.min(1, dt * 7); anim.nA += (tg[1] - anim.nA) * Math.min(1, dt * 7);
    if ((st.load === 'motor' || st.load === 'smotor') && res.state === 'ok') anim.spin += dt * 16;
    if (a) drawStage(); if (b) { micStep(dt); drawMicro(); }
  }
  function drawStatic() { const tg = targets(); anim.nV = tg[0]; anim.nA = tg[1]; drawStage(); if (st.zoom) { if (res.i > 0 && st.load !== 'none' && res.em.neg && !mic.M.length) { for (let i = 0; i < 40; i++) micStep(0.1); } drawMicro(); } }
  function kick() { if (!mic.seeded) micSeed(); if (calm) { if (raf) { cancelAnimationFrame(raf); raf = 0; } drawStatic(); return; } if (!raf) { anim.last = 0; raf = requestAnimationFrame(frame); } }
  document.addEventListener('visibilitychange', () => { if (!document.hidden) kick(); });
  window.addEventListener('resize', kick);
  if ('ResizeObserver' in window) new ResizeObserver(kick).observe(cv);

  // ---------- 操作 ----------
  chips('kdFruit', FK, k => `${FR[k].e} ${FR[k].n}${FR[k].kind === '実測' ? '' : '<small>' + FR[k].kind + '</small>'}`, st.fruit, k => set({ fruit: k }));
  chips('kdMA', MK, k => `${MET[k].sn} <small>${MET[k].s}</small>`, st.a, k => set({ a: k }));
  chips('kdMB', MK, k => `${MET[k].sn} <small>${MET[k].s}</small>`, st.b, k => set({ b: k }));
  chips('kdLoad', LK, k => `${LD[k].e} ${LD[k].n}`, st.load, k => set({ load: k }));
  const hold = (id, fn) => { const b = $(id); let tm = 0, iv = 0, n = 0; const stop = () => { clearTimeout(tm); clearInterval(iv); tm = iv = 0; }; b.addEventListener('click', e => { if (e.detail === 0 || !n) fn(1); n = 0; }); b.addEventListener('pointerdown', () => { n = 0; tm = setTimeout(() => { iv = setInterval(() => { n++; fn(n > 25 ? 10 : 1); }, 70); }, 420); }); ['pointerup', 'pointerleave', 'pointercancel'].forEach(ev => b.addEventListener(ev, stop)); };
  hold('kdNsM', k => set({ ns: st.ns - k })); hold('kdNsP', k => set({ ns: st.ns + k })); hold('kdNpM', k => set({ np: st.np - k })); hold('kdNpP', k => set({ np: st.np + k }));
  $('kdDeep').addEventListener('change', e => set({ deep: e.target.checked }));
  $('kdReal').addEventListener('change', e => set({ mode: e.target.checked ? 'real' : 'theory' }));
  $('kdSound').addEventListener('change', e => { st.sound = e.target.checked; update(); });
  $('kdZoom').addEventListener('click', () => { st.zoom = !st.zoom; update(); if (st.zoom) setTimeout(() => $('kdMicroBox').scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'nearest' }), 30); });
  $('kdAuto').addEventListener('click', () => { const nd = need(st, st.load); if (nd) set({ ns: nd.ns, np: nd.np }); else update(); });
  $('kdReset').addEventListener('click', () => set(Object.assign({}, DEF)));
  cv.addEventListener('click', e => { const b = cv.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top; for (const hsp of hits) if (Math.hypot(x - hsp.x, y - hsp.y) <= hsp.r) { if (hsp.act === 'ns') set({ ns: st.ns + 1 }); else set({ np: st.np + 1 }); return; } });

  // ---------- 実験カード ----------
  const CARDS = [
    { q: '銅の板を2枚さすと、電圧はどうなる？', ch: ['亜鉛と銅のときと同じ', '半分になる', '0Vになる'], ans: 2, set: { a: 'cu', b: 'cu', load: 'none' }, exp: r => `電圧は <b>${fV(r.E)}</b>。同じ金属どうしでは、とけやすさに差がないので、電子が流れません。` },
    { q: 'レモンを2個、直列につなぐと？（亜鉛と銅・電子オルゴール）', ch: ['電圧が約2倍になる', '電圧は同じで、電流が2倍になる', '何も変わらない'], ans: 0, set: { ns: 2, load: 'orgel' }, exp: r => `電池ぜんたいの電圧は <b>${fV(r.E)}</b>（1個 ${r.emf.toFixed(2)}V の2倍）。1個では音がはずれていたオルゴールが、きれいに鳴ります。` },
    { q: 'レモンを2個、並列につなぐと？', ch: ['電圧が約2倍になる', '電圧は同じで、流せる電流が約2倍になる', '電圧も電流も半分になる'], ans: 1, set: { np: 2, load: 'none' }, exp: r => `電圧は <b>${fV(r.E)}</b> のまま。ショートさせた時の電流は <b>${fA(r.isc)}</b> で、1個のとき（${fA(r.isc / 2)}）の2倍です。` },
    { q: '金属板を浅くさすと？', ch: ['電圧が下がる', '電圧はほぼ同じで、電流がへる', '何も変わらない'], ans: 1, set: { deep: false, load: 'none' }, exp: r => `電圧は <b>${fV(r.E)}</b> のまま、ショートさせた時の電流は <b>${fA(r.isc)}</b> にへります。果汁にふれる面積がせまくなり、内部抵抗が大きくなるからです（小学生の研究では、深い1.21mA → 浅い0.44mA）。` },
    { q: 'レモン1個で、豆電球は光る？', ch: ['明るく光る', 'うっすら光る', '光らない'], ans: 2, set: { load: 'bulb' }, exp: r => `光りません。豆電球には0.3Aが必要ですが、流れるのは <b>${fA(r.i)}</b> だけ。つなぐと電圧も <b>${fV(r.v)}</b> まで下がってしまいます。` },
  ];
  CARDS.forEach((c, ci) => {
    const el = document.createElement('div'); el.className = 'kd-card';
    el.innerHTML = `<h3>実験${ci + 1}　${c.q}</h3><div class="ch">${c.ch.map((s, i) => `<button type="button" data-i="${i}">${'ABC'[i]}　${s}</button>`).join('')}</div><p class="ans" hidden></p>`;
    el.querySelectorAll('button').forEach(b => b.addEventListener('click', () => {
      const i = +b.dataset.i; el.querySelectorAll('button').forEach((x, j) => { x.classList.remove('good', 'bad'); if (j === c.ans) x.classList.add('good'); else if (j === i) x.classList.add('bad'); });
      set(Object.assign({}, DEF, c.set)); const a = el.querySelector('.ans'); a.hidden = false;
      a.innerHTML = (i === c.ans ? '⭕ 正解！ ' : `❌ 正解は ${'ABC'[c.ans]}。 `) + c.exp(res) + ' <a href="#kdWrap">↑ 実験台を見る</a>';
    }));
    $('kdCards').appendChild(el);
  });

  // ---------- シェア ----------
  function shareText() {
    const r = res, f = FR[st.fruit], L = LD[st.load];
    if (!r.em.neg) return '【果物電池シミュレーター】同じ金属を2枚さしたら、電圧は0Vでした。';
    const head = `【果物電池シミュレーター】${f.n}${cnt(st)}に${MET[r.em.neg].n}と${MET[r.em.pos].n}の板をさしたら ${fV(r.E)}。`;
    if (st.load === 'none') return head + `ショートさせても ${fA(r.isc)} しか流れません。`;
    return head + (r.state === 'ok' ? `${L.n}が動きました！` : r.state === 'weak' ? `${L.n}は、なんとか動きました。` : `${L.n}は動きませんでした。`);
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  update();

  // ---------- テスト用 ----------
  window.__t = {
    set(o) { set(o); const r = res; return { emf: r.emf, E: r.E, rInt: r.rInt, rCell: r.rCell, v: r.v, i: r.i, isc: r.isc, p: r.p, works: r.works, state: r.state, ns: st.ns, np: st.np }; },
    reset() { return this.set(Object.assign({}, DEF)); },
    need(k, o) { return need(Object.assign({}, st, o || {}), k || st.load); },
    calc(o) { const s = Object.assign({}, st, o || {}); const r = calc(s); return { emf: r.emf, E: r.E, rInt: r.rInt, v: r.v, i: r.i, p: r.p, works: r.works, state: r.state }; },
    tick(sec) { const n = Math.round((+sec || 1) * 30); for (let i = 0; i < n; i++) advance(1 / 30, i === n - 1, st.zoom); return { t: anim.t, micro: { ions: mic.M.length, bubbles: mic.B.length, electrons: mic.E.length } }; },
    draw() { drawStatic(); return { w: W, h: Hh, hits: hits.map(h => h.act) }; },
    get s() { return Object.assign({}, st, { calm, res: { emf: res.emf, E: res.E, rInt: res.rInt, v: res.v, i: res.i, p: res.p, works: res.works, state: res.state }, neg: res.em.neg, pos: res.em.pos, real: res.em.real, note: $('kdNote').textContent, share: shareText(), micro: { ions: mic.M.length, bubbles: mic.B.length, electrons: mic.E.length } }); },
  };
})();
"""
MET_JS = {k: {"n": n, "sn": sn, "s": s, "e": e, "ion": ion, "z": z, "c": c, "ic": ic} for k, n, sn, s, e, ion, z, c, ic in MET}
FR_JS = {k: {"n": n, "e": e, "r": r, "k": kk, "kind": kind, "note": note} for k, n, e, r, kk, kind, note in FR}
LD_SHORT = {"none": "テスター", "orgel": "オルゴール", "ledR": "赤色LED", "ledB": "青色LED", "clock": "時計", "bulb": "豆電球", "smotor": "光電池モーター", "motor": "モーター", "phone": "スマホ充電"}
LD_JS = {k: dict({"n": n, "e": e, "t": t, "s": LD_SHORT[k]}, **p) for k, n, e, t, p in LD}
JS = (JS.replace("__MET__", json.dumps(MET_JS, ensure_ascii=False)).replace("__REALSRC__", json.dumps(REAL_SRC, ensure_ascii=False))
      .replace("__REAL__", json.dumps(REAL)).replace("__FR__", json.dumps(FR_JS, ensure_ascii=False))
      .replace("__LD__", json.dumps(LD_JS, ensure_ascii=False)).replace("__SHALLOW__", repr(SHALLOW)))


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
    <p class="kd-note" style="font-weight:400">{esc(NOTE)}</p>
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
    print(f"  レモン: {R_LEMON:.1f}Ω  トマト: {R_TOMATO:.1f}Ω  大根: {R_DAIKON:.1f}Ω・電圧×{K_DAIKON:.3f}  浅くさす×{SHALLOW:.3f}")
    print("  内部抵抗: " + " ".join(f"{f[1]}={f[3]}" for f in FR))
    print(f"  レモン1個の最大電力 {P1_MAX * 1000:.4f}mW  スマホ {N_PHONE}（理論値 {N_PHONE_TH}） 連続解 4Pr/E²={4 * PH_W * R_LEMON / E_ZC ** 2:.0f}")
    print(f"  豆電球 {N_BULB}  モーター {N_MOTOR}  光電池用モーター {N_SM}  亜鉛 {PH_ZN:.1f}g  1個だけなら {ONE_LEMON_YEARS:.2f}年")
    for k in ["orgel", "ledR", "ledB", "clock"]: print(f"  {LD_D[k][1]}: {need(k)}")
