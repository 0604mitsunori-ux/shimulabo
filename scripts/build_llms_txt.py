"""/llms.txt を作る（2026-10-18）。ChatGPT など AI がサイトの中身を把握しやすいように、
理科の授業向け（学習指導要領の単元別）・ラボ・ライブの入口と、カテゴリごとの全シミュを Markdown で並べる。
元データ: scripts/rika/units.json（理科）と index.html のカード（タイトル・説明・カテゴリ）。何度実行しても同じ結果。
使い方: python scripts/build_llms_txt.py   （シミュを足したあとに実行）
"""
import html as H
import io, json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
rd = lambda p: io.open(os.path.join(ROOT, p), encoding="utf-8").read()
txt = lambda s: H.unescape(re.sub(r"<[^>]+>", "", s)).strip()

idx = rd("index.html")
cats = re.findall(r"\['([a-z0-9]+)','([^']+)','[^']*'\]", idx[idx.index("const CATS"):])
cards = {}
for m in re.finditer(r'<a class="sim-card" data-cat="([a-z0-9]+)" href="sims/([^/"]+)/">(.*?)</a>', idx, re.S):
    cat, slug, body = m.groups()
    t = re.search(r"<h3>(.*?)</h3>", body, re.S); d = re.search(r"<p>(.*?)</p>", body, re.S)
    cards.setdefault(slug, (cat, txt(t.group(1)) if t else slug, txt(d.group(1)) if d else ""))
# noindex のページ（scripts/noindex_thin.txt）は載せない
cards = {s: v for s, v in cards.items() if "noindex" not in rd(f"sims/{s}/index.html")[:3000]}

U = json.load(io.open(os.path.join(ROOT, "scripts", "rika", "units.json"), encoding="utf-8"))
out = [
    "# シミュラボ（shimulabo.com）",
    "",
    "> 身近な疑問や理科の現象を、数字を入れるだけで計算・アニメーションで確かめられる無料のWebシミュレーター集。"
    "ログイン不要・ブラウザだけで動き、入力した内容はサーバーに送らない。理科の授業（小学校〜高校）、日々の計算、"
    "気象庁などの公開データを使ったライブ表示（地震・潮・天気・星空など）を扱う。",
    "",
    f"- 掲載しているシミュ: {len(cards)}本（{len(cats)}カテゴリ）",
    "- 引用: 出典「シミュラボ」とページのURLを書けば、記事・授業資料・SNSへの引用は自由（事前連絡不要）",
    f"- サイトマップ: {BASE}/sitemap.xml",
    "",
    "## 入口",
    f"- [理科の授業で使えるシミュレーター（小学校・中学校・高校の単元別）]({BASE}/rika/): 学習指導要領（平成29・30年告示）の単元名で探せる。GIGAタブレット・電子黒板向け",
    f"- [シミュレーション・ラボ]({BASE}/lab/): 社会・物理・AIの数理モデル（感染・渋滞・取り付け騒ぎ・ニューラルネットなど）",
    f"- [ライブデータラボ]({BASE}/live/): 気象庁・国土地理院・Open-Meteo などの公開データでその日の値を表示する",
    f"- [トップ（カテゴリ別の一覧）]({BASE}/)",
    f"- [この店、あと3ヶ月でつぶれます。特設ページ]({BASE}/ato3kagetsu/): ラーメン店の経営シミュレーションゲーム「この店、あと3ヶ月でつぶれます。」の紹介。同じ条件で30とおり自動で遊ばせた結果、街ごとの始めやすさ、集客の費用と効き目",
    f"- [この歯医者、あと3ヶ月でつぶれます。特設ページ]({BASE}/haisha3kagetsu/): 歯科クリニックの経営シミュレーションゲーム「この歯医者、あと3ヶ月でつぶれます。」の紹介。高崎市の医院が6年7か月で閉院した1回分の記録と診断、全国の歯医者の地図、医院の名前と地図の順位、学会の名簿とAI",
    f"- [この美容室、あと3ヶ月でつぶれます。特設ページ]({BASE}/biyou3kagetsu/): 美容室の経営シミュレーションゲーム「この美容室、あと3ヶ月でつぶれます。」の紹介。前橋市の美容室が9年10か月で閉店した1回分の記録、美容師の「独立します」への5つの返事とその後、全国の美容室の地図、店の名前と地図の順位、売上100円の行き先",
    f"- [この学習塾、あと3ヶ月でつぶれます。特設ページ]({BASE}/juku3kagetsu/): 学習塾の経営シミュレーションゲーム「この学習塾、あと3ヶ月でつぶれます。」の紹介。福山市の塾が6年5か月で閉校した1回分の記録、毎年3月に生徒が卒業していく教室の灯り、全国の学習塾の地図、塾の名前と地図の順位",
    f"- [この旅館、あと3ヶ月でつぶれます。特設ページ]({BASE}/ryokan3kagetsu/): 温泉旅館の経営シミュレーションゲーム「この旅館、あと3ヶ月でつぶれます。」の紹介。上山市の旅館が9年2か月で閉館した1回分の記録、予約の道（予約サイト・旅行会社・電話・宿のホームページ・常連）ごとに宿に残るお金、1年分の予約5,475本の内わけ、国や業界の調査の数字",
    f"- [このジム、あと3ヶ月でつぶれます。特設ページ]({BASE}/gym3kagetsu/): スポーツジムの経営シミュレーションゲーム「このジム、あと3ヶ月でつぶれます。」の紹介。船橋市のジムの1回分の記録、来ていない会員の会費、同じ月に入った100人が1年後に何人のこるか、全国の街の人口とジムの数",
    f"- [2027年 辛口おみくじ]({BASE}/omikuji2027/): 3Dの境内で筒をふって引く、2027年のおみくじ。ぜんぶで9,999枚、大吉は2%、凶と大凶で58%。1月から12月までの運と、恋・仕事・お金など13の事がらを辛口で書き、2027年の祝日・連休・行事の日付と曜日を入れてある。1行ずつ画像にして送れる",
    f"- [この商店街、あと3ヶ月でなくなります。特設ページ]({BASE}/shotengai3kagetsu/): 商店街の経営シミュレーションゲーム「この商店街、あと3ヶ月でなくなります。」の紹介。日本の商店街12,091か所（2024年）と1つの通りの平均51軒、業種の内わけ、空き店舗の割合、アーケードの屋根にかかるお金など、国や自治体・全国の商店街の連合会の調査の数字と、3通りのやり方で10年つづくかどうかの計算",
    f"- [初恋は実らない、らしい。特設サイト]({BASE}/hatsukoi/): 学校の恋愛シミュレーションゲームの紹介。登場人物10人の声とプロフィール、相手診断、主題歌",
    "",
    "## 理科の授業向け（学習指導要領の単元別）",
]
for s in U["sections"]:
    for g in s["groups"]:
        out.append(f"### {s['title']} {g['title']}")
        for it in g["items"]:
            name = cards.get(it["id"], (None, it["id"], ""))[1]
            out.append(f"- [{name}]({BASE}/sims/{it['id']}/): {it['unit']}。{it['use']}")
        out.append("")
out.append("## カテゴリ別の全シミュ")
for slug, label in cats:
    items = [(s, t, d) for s, (c, t, d) in cards.items() if c == slug]
    if not items: continue
    out.append(f"### {label}（{len(items)}本）")
    out += [f"- [{t}]({BASE}/sims/{s}/): {d}" for s, t, d in items]
    out.append("")
io.open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(out).rstrip() + "\n")
print(f"llms.txt: {len(cards)}本 / {len(out)}行")
