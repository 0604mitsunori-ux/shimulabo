# -*- coding: utf-8 -*-
"""遊園地を作るシミュレーター：お金と待ち時間の設定（ページの表とJSの両方が、ここの同じ値を使う）"""
# 種類: 名前, 建てるお金(万円), 人気, 1回の定員, 1回の時間(分・乗りおりも入れて), 乗っている時間(分), 係の人数, 1時間の電気(kWh)
KIND = {
    "coaster":  dict(n="ジェットコースター", w=11, d=5, yen=120000, a=30, cap=24, cyc=6,  ride=2, staff=6, kw=150),
    "wheel":    dict(n="観覧車",             w=4,  d=2, yen=80000,  a=20, cap=48, cyc=12, ride=12, staff=4, kw=60),
    "flume":    dict(n="急流すべり",         w=6,  d=4, yen=50000,  a=18, cap=6,  cyc=1.5, ride=4, staff=5, kw=120),
    "swing":    dict(n="空中ブランコ",       w=3,  d=3, yen=20000,  a=10, cap=26, cyc=6,  ride=3, staff=3, kw=35),
    "carousel": dict(n="メリーゴーラウンド", w=2,  d=2, yen=15000,  a=10, cap=20, cyc=5,  ride=3, staff=3, kw=25),
    "kart":     dict(n="ゴーカート",         w=5,  d=4, yen=12000,  a=12, cap=10, cyc=5,  ride=3, staff=4, kw=20),
    "haunt":    dict(n="お化け屋敷",         w=3,  d=3, yen=10000,  a=12, cap=4,  cyc=1,  ride=8, staff=4, kw=15),
    "food":     dict(n="食べもの屋",         w=1,  d=1, yen=3000,   a=2,  staff=3, kw=15),
    "gift":     dict(n="おみやげ屋",         w=1,  d=1, yen=3000,   a=2,  staff=3, kw=5),
    "fountain": dict(n="噴水",               w=2,  d=2, yen=3000,   c=5,  staff=0, kw=10),
    "flower":   dict(n="花だん",             w=1,  d=1, yen=200,    c=1,  staff=0, kw=0),
    "tree":     dict(n="木",                 w=1,  d=1, yen=50,     c=1,  staff=0, kw=0),
    "bench":    dict(n="ベンチ",             w=1,  d=1, yen=20,     c=1,  staff=0, kw=0),
}
G = dict(
    dup=.5,      # 同じ種類の2つ目からは、人気が半分だけ増える
    kP=26,       # ちょうどよい入園料 = kP円 × 園の人気
    kN=7.6,      # 1日に来たい人 = kN人 × 園の人気
    cMax=.3, cHalf=20,   # かざりの効き目：最大+30%、20点で半分
    hours=10,    # 開いている時間
    stay=4,      # 1人がいる時間
    free=20,     # 1つ乗るごとに、歩く・食べる・休む時間(分)
    wait0=20, waitK=60,  # 平均の待ち時間がwait0分をこえると、来る人が減る
    foodN=1.2, foodY=900, foodCap=40,  # 1人が買う回数、1回のお金、1軒が1時間に売れる回数
    giftN=.5, giftY=1600, giftCap=30,
    staff0=12, staffK=.02,     # 門・そうじ・事務の人：12人+来る人100人につき2人
    shift=11,    # 係の人が働く時間（開ける前と閉めた後も入れて）
    kwh=25, lampKw=30,       # 電気1kWhの値段、園の明かりなど
    keep=.03,    # 点検と修理：1年に建てたお金の3%
    cogs=.35,    # 仕入れ：お店の売上の35%
    other=.25,   # 広告・保険・水道・手数料など：売上の25%
    gate=10000, road=50, land0=40000,  # 門と橋、道1マス、はじめの土地（万円）
    wage=1300, days=330,
)
LAND0 = [3, 2, 20, 16]   # はじめの土地（列, 行, 幅, 奥行き。1マス8m）
LAND = [dict(id="w", n="西の土地", r=[0, 2, 3, 16], yen=6000), dict(id="e", n="東の土地", r=[23, 2, 3, 16], yen=6000), dict(id="n", n="奥の土地", r=[0, 0, 26, 2], yen=6000)]


def calc(items, road, price=None, wage=None, days=None, lands=()):
    """JSの YP.calc と同じ計算（確かめ用）"""
    g = G; wage = wage or g["wage"]; days = days or g["days"]
    A = 0; C = 0; seen = {}; rides = []; food = gift = 0; staff = 0; kw = g["lampKw"]; yen = g["gate"] + g["land0"] + road * g["road"] + sum(l["yen"] for l in LAND if l["id"] in lands)
    cnt = {k: items.count(k) for k in KIND}
    for k in items:
        q = KIND[k]; yen += q["yen"]; staff += q["staff"]; kw += q["kw"]; m = seen.get(k, 0); seen[k] = m + 1
        if "c" in q: C += q["c"]; continue
        a = q["a"]
        if "cap" in q: a *= (1 + g["dup"] * (cnt[k] - 1)) / cnt[k]; rides.append(dict(k=k, a=a, mu=q["cap"] * 60 / q["cyc"], cyc=q["cyc"], r=q["ride"]))
        elif m < 3: A += a
        food += k == "food"; gift += k == "gift"
    A += sum(r["a"] for r in rides); As = A * (1 + g["cMax"] * C / (C + g["cHalf"])); P0 = g["kP"] * As; P = P0 if price is None else price
    fP = max(0, 2 - P / P0) if P0 else 0; Nw = g["kN"] * As * fP; sa = sum(r["a"] for r in rides)

    def wait(X, r):
        rho = X * r["a"] / sa / r["mu"]
        return r["cyc"] / 2 / max(1e-9, 1 - rho)

    def flow(n):
        if not rides or n <= 0: return 0, 0
        hi = min(r["mu"] * sa / r["a"] for r in rides) * .9999; lo = 0
        for _ in range(50):
            X = (lo + hi) / 2; T = g["free"] + sum(r["a"] / sa * (wait(X, r) + r["r"]) for r in rides)
            if X * T / 60 > n: hi = X
            else: lo = X
        return X, sum(r["a"] / sa * wait(X, r) for r in rides)
    gW = lambda w: g["waitK"] / (g["waitK"] + max(0, w - g["wait0"]))
    lo, hi = 0, Nw
    for _ in range(40):
        N = (lo + hi) / 2; X, w = flow(N * g["stay"] / g["hours"])
        if N > Nw * gW(w): hi = N
        else: lo = N
    n = N * g["stay"] / g["hours"]; X, w = flow(n)
    f = min(N * g["foodN"], food * g["foodCap"] * g["hours"]); s = min(N * g["giftN"], gift * g["giftCap"] * g["hours"])
    inE = N * P; inS = f * g["foodY"] + s * g["giftY"]; st = staff + g["staff0"] + N * g["staffK"]
    cW = st * g["shift"] * wage; cE = kw * g["hours"] * g["kwh"]; cK = yen_build(yen, lands) * 1e4 * g["keep"] / days; cG = inS * g["cogs"]; cO = (inE + inS) * g["other"]
    prof = inE + inS - cW - cE - cK - cG - cO; yr = prof * days
    return dict(A=A, As=As, P0=P0, P=P, N=N, n=n, X=X, w=w, inE=inE, inS=inS, st=st, cW=cW, cE=cE, cK=cK, cG=cG, cO=cO, prof=prof, yr=yr, yen=yen, back=yen * 1e4 / yr if yr > 0 else None,
                rides=[(r["k"], round(X * r["a"] / sa), round(r["mu"]), round(X * r["a"] / sa / r["mu"], 2), round(wait(X, r), 4), round(X * r["a"] / sa * wait(X, r) / 60)) for r in rides], per=X * g["stay"] / n if n else 0)


def yen_build(yen, lands):
    return yen - G["land0"] - sum(l["yen"] for l in LAND if l["id"] in lands)   # 土地は点検がいらない


if __name__ == "__main__":
    S = ["coaster", "wheel", "haunt", "flume", "swing", "carousel", "kart", "fountain"] + ["food"] * 3 + ["gift"] * 2 + ["flower"] * 4 + ["bench"] * 3 + ["tree"] * 14
    def show(t, r): print(t, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
    show("見本", calc(S, 57)); r = calc(S, 57); print("  店の割合", r["inS"] / (r["inS"] + r["inE"]), "1人", (r["inS"] + r["inE"]) / r["N"], "万円/日 もうけ", r["prof"] / 1e4)
    for p in range(500, 6001, 500): q = calc(S, 57, p); print(p, round(q["N"]), round(q["prof"] / 1e4, 1), round(q["w"], 1), q["back"] and round(q["back"], 1))
    show("1つだけ", calc(["coaster"], 5)); show("2つめ", calc(S + ["coaster"], 57)); show("花だん+5", calc(S + ["flower"] * 5, 57)); show("時給+100", calc(S, 57, wage=1400))
    show("小さな園", calc(["carousel", "food", "tree", "tree", "bench"], 8)); show("コースターなし", calc(S[1:], 57)); show("kart+1", calc(S + ["kart"], 57))
