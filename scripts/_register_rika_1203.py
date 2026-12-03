# -*- coding: utf-8 -*-
"""2026-12-03 追加の理科5本を、トップ・llms.txt・サイトマップ・share.js・OGP・build_sims.py の MODULES に登録する（冪等）。
   各ページは `python scripts/rika/build_sims.py --module <モジュール>` で生成済みであること（ここではページを作り直さない）。
   このあと: python scripts/rika/add_batch14_to_units.py → python scripts/rika/build.py"""
import importlib, io, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "rika"))
rd = lambda p: io.open(os.path.join(ROOT, p), encoding="utf-8").read()
wr = lambda p, s: io.open(os.path.join(ROOT, p), "w", encoding="utf-8", newline="\n").write(s)
TODAY = "2026-12-03"
MODS = ["sims_plate_ugoki", "sims_denki_bunkai", "sims_seidenki", "sims_medaka", "sims_taifuu"]
GRAD = "linear-gradient(135deg,#ecfeff,#cffafe)"
# llms.txt 用：slug → (説明1文, [(単元の見出し, 「単元名。使い方」), ...])
LL = {
 "plate-ugoki": ("海洋プレートが海嶺で生まれて海溝で沈みこみ、大陸プレートの先にひずみがたまって海溝型地震と津波が起こるしくみを、プレートの速さ（年に何cm）を変えながら、マグマ・火山・震源の分布・日本付近の4枚のプレートとあわせて確かめられるシミュレーター。",
   [("### 中学校 第2分野（生物・地学）", "中1 火山と地震（地球内部の働き・プレート）。プレートの沈みこみでひずみがたまり、海溝型地震と津波が起こる様子、火山と震源の分布。"),
    ("### 高校 地学基礎・地学", "地学基礎 活動する地球（プレートの運動、火山活動と地震）。海嶺と沈みこみ帯、火山フロント、深い地震の分布。")]),
 "denki-bunkai": ("塩化銅水溶液・うすい塩酸・水（水酸化ナトリウム水溶液）・砂糖水に電圧をかけ、陽イオンが陰極へ・陰イオンが陽極へ動いて電極で電子を受けわたしする様子、銅の付着・気体の発生・水素と酸素の体積比2：1を、全体図と電極表面の拡大図で確かめる中学理科の電気分解シミュレーター。",
   [("### 中学校 第1分野（物理・化学）", "中3 水溶液とイオン（電気分解）／中2 物質の分解（水の電気分解）。イオンの移動と電極での電子の受けわたし、銅の付着、気体の発生と体積比2：1。")]),
 "seidenki-houden": ("ストローとティッシュをこすったときの電子の移動、帯電した物どうしの引き合う力・しりぞけ合う力、火花やネオン管の放電、クルックス管の真空放電と電子線（陰極線）、電流の正体までを5つの場面で確かめる中2理科のシミュレーター。",
   [("### 中学校 第1分野（物理・化学）", "中2 電流とその利用（静電気と電流）。電子の移動による帯電、放電、真空放電と電子線、電流の正体。")]),
 "medaka-tanjou": ("メダカのたまごの中の変化（体・目・心ぞうの拍動・血液の流れ・ふ化・はらのふくろ）を日ごとに観察でき、水温とかえるまでの日数の関係、おすとめすの見分け方も学べる小学5年「動物の誕生」向けシミュレーター。",
   [("### 小学校 5年", "小5 動物の誕生（魚の誕生）。たまごの中の変化を日ごとに観察、水温とかえるまでの日数、おすとめすの見分け方。")]),
 "taifuu-shikumi": ("台風を上から見たうず（反時計回り・台風の目・強風域と暴風域）、断面（水蒸気と上昇気流）、気象庁の月別の主な経路、町の風向・風速・雨の変化を動かして確かめられる、小5・中2理科の台風のしくみと進路シミュレーター。",
   [("### 小学校 5年", "小5 天気の変化（台風と天気の変化）。うずの向きと目、月ごとの進路、町の風と雨の変わり方。"),
    ("### 中学校 第2分野（生物・地学）", "中2 日本の気象／自然の恵みと気象災害（台風）。進路と太平洋高気圧・偏西風、進む向きの右側で風が強いわけ。")]),
}
SIMS = []
for n in MODS: SIMS += importlib.import_module(n).SIMS
SIMS = [s for s in SIMS if os.path.isfile(os.path.join(ROOT, "sims", s["slug"], "index.html"))]
print("対象:", [s["slug"] for s in SIMS])
html = rd("index.html"); llms = rd("llms.txt"); sm = rd("sitemap.xml"); sh = rd("api/share.js"); bs = rd("scripts/rika/build_sims.py")
m0 = re.search(r'<a class="sim-card" data-cat="rika" href="[^"]+">\s*<div class="thumb" style="background:([^"]+)">', html)
if m0: GRAD = m0.group(1)
src = rd("scripts/gen_images.py").split("\nSIMS = [")[0]; ns = {"__file__": os.path.join(ROOT, "scripts", "gen_images.py")}; exec(src, ns)
new = [s for s in SIMS if f'href="sims/{s["slug"]}/"' not in html]
if new:
    cards = "".join(f'''    <a class="sim-card" data-cat="rika" href="sims/{s["slug"]}/">
      <div class="thumb" style="background:{GRAD}"><span class="emoji">{s["emoji"]}</span></div>
      <div class="body"><div class="cat">理科の授業向け</div><h3>{s["title"]}</h3><p>{s["card_desc"]}</p><span class="go">触ってみる →</span></div>
    </a>
''' for s in new)
    marker = '    <a class="req-card" href="request/">'
    assert marker in html
    html = html.replace(marker, cards + marker, 1)
    ranks = [f"    {{ href: 'sims/{s['slug']}/', emoji: '{s['emoji']}', title: '{s['title']}', cat: '理科の授業向け', score: {int(s['score'])} }}" for s in new]
    i = html.index("\n  ];")
    before = html[:i].rstrip()
    if not before.endswith(","): before += ","
    html = before + "\n" + ",\n".join(ranks) + html[i:]
    m = re.search(r"<b>(\d+)</b>本 公開中", html); cnt = int(m.group(1))
    html = html.replace(f"<b>{cnt}</b>本 公開中", f"<b>{cnt + len(new)}</b>本 公開中", 1)
    print(f"トップ: +{len(new)}本（計{cnt + len(new)}本）")
for s in SIMS:
    slug, title = s["slug"], s["title"]; url = f"https://shimulabo.com/sims/{slug}/"
    desc, units = LL[slug]
    if f"/sims/{slug}/)" not in llms:
        m = re.search(r"### 理科の授業向け（(\d+)本）\n", llms); assert m
        llms = llms.replace(m.group(0), f"### 理科の授業向け（{int(m.group(1)) + 1}本）\n- [{title}]({url}): {desc}\n", 1)
        for head, line in units:
            assert head + "\n" in llms, head
            llms = llms.replace(head + "\n", head + f"\n- [{title}]({url}): {line}\n", 1)
    if f"/sims/{slug}/</loc>" not in sm:
        sm = sm.replace("</urlset>", f"  <url><loc>{url}</loc><lastmod>{TODAY}</lastmod><changefreq>weekly</changefreq><priority>0.8</priority></url>\n</urlset>")
    if f"'{slug}'" not in sh:
        a = "  'tensha-honyaku-genkaku',\n"; assert a in sh
        sh = sh.replace(a, a + f"  '{slug}',\n", 1)
    if not os.path.isfile(os.path.join(ROOT, "ogp", slug + ".png")):
        ns["make_ogp"](os.path.join(ROOT, "ogp", slug + ".png"), title, "理科の授業向け")
miss = [n for n in MODS if f'"{n}"' not in bs]
if miss:
    a = '"sims_kou_seibutsu_tensha"]'; assert a in bs
    bs = bs.replace(a, '"sims_kou_seibutsu_tensha",\n           ' + ", ".join(f'"{n}"' for n in miss) + "]", 1)
    print("MODULES +", miss)
wr("index.html", html); wr("llms.txt", llms); wr("sitemap.xml", sm); wr("api/share.js", sh); wr("scripts/rika/build_sims.py", bs)
print("完了:", re.search(r"<b>(\d+)</b>本 公開中", html).group(1), "本")
