# -*- coding: utf-8 -*-
"""授業向け3D（理科以外）のページを書き出す（2026-12-12）
   中身は pages_3d_jugyou.py（＋_a・_b）、3DのJSは scripts/3d_pages/<slug>.js。枠は gen_sims_3d10.py の page() をそのまま使う。
   使い方: python -I scripts/gen_sims_3d_jugyou.py [slug ...]   … sims/<slug>/index.html を書き出す
           そのあと python -I scripts/_patch_index_3d.py scripts/3d_lists/03_jugyou.json（トップ・OGP・サイトマップ）
           python -I scripts/build_jugyou.py（入口ページ /jugyou/）
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8")
import gen_sims_3d10 as G  # noqa: E402
import pages_3d_jugyou as P  # noqa: E402

ROOT = G.ROOT
# どのページにも載せる「3Dで触れるシリーズ」は、同じ教科の授業向けページ＋ほかの教科から数本＋既存の2本にする（series_for。30本になったので全部は載せない）
def _nm(p):
    return p["name"].replace(" 3Dシミュレーター", " 3D").replace("シミュレーター", "")


def series_for(page):
    same = [p for p in P.PAGES if p["subj"] == page["subj"]]
    other = [p for p in P.PAGES if p["subj"] != page["subj"]]
    i = P.PAGES.index(page); other = other[i % max(1, len(other)):] + other[:i % max(1, len(other))]
    pick = (same + other)[:max(len(same), 12)]
    return [(p["slug"], p["emoji"], _nm(p)) for p in pick] + [("tenkaizu-3d", "📦", "立体の展開図 3D"), ("chikyu-hiruyoru-3d", "🌍", "昼と夜の地球 3D")]


G.SERIES = [(p["slug"], p["emoji"], p["name"].replace(" 3Dシミュレーター", " 3D").replace("シミュレーター", "")) for p in P.PAGES] + [("tenkaizu-3d", "📦", "立体の展開図 3D"), ("chikyu-hiruyoru-3d", "🌍", "昼と夜の地球 3D")]
HUB = ('  <aside class="jugyou-hub" aria-label="先生向けの案内" style="margin:28px 0;background:var(--teal-l);border-left:2px solid var(--teal);padding:16px 18px;">\n'
       '    <div style="font-weight:900;font-size:15px;">🏫 授業で使える3D教材（算数・数学・社会・美術・体育・英語ほか）</div>\n'
       '    <p style="margin:6px 0 4px;font-size:13.5px;line-height:1.7;color:var(--ink-2);">教科・単元ごとにまとめた一覧があります。ログインもインストールもいらず、学校のタブレットでそのまま開けます。</p>\n'
       '    <div style="font-size:14px;"><a href="../../jugyou/" style="font-weight:800;">教科・単元から3D教材をさがす →</a>　<a href="../../rika/" style="font-weight:800;">理科のシミュレーションはこちら →</a></div>\n'
       '    <p style="margin:8px 0 0;font-size:13.5px;line-height:1.7;color:var(--ink-2);">🐣 先生向け：授業の流れと発問の例は、教員向けブログ「ひよっこ教員向上委員会」の <a href="https://piyopiyo-teacher.com/jugyou-3d-kyozai/" target="_blank" rel="noopener" style="font-weight:800;">授業で使える3D教材と授業の流れ</a> にまとめています。</p>\n'
       '  </aside>\n\n')

if __name__ == "__main__":
    only = sys.argv[1:]
    for p in P.PAGES:
        if only and p["slug"] not in only:
            continue
        G.SERIES = series_for(p)
        for r in p["related"]:
            assert os.path.isdir(os.path.join(ROOT, "sims", r[0])) or r[0] in [q["slug"] for q in P.PAGES], (p["slug"], r[0])
        html = G.page(p)
        mark = '  <section class="series3d" aria-label="3Dシリーズ">'
        assert html.count(mark) == 1
        html = html.replace(mark, HUB + mark).replace('"applicationCategory": "EducationalApplication"', '"applicationCategory": "EducationalApplication", "audience": {"@type": "EducationalAudience", "educationalRole": "teacher"}')
        d = os.path.join(ROOT, "sims", p["slug"]); os.makedirs(d, exist_ok=True)
        io.open(os.path.join(d, "index.html"), "w", encoding="utf-8", newline="\n").write(html)
        print("wrote", p["slug"])
    # トップ・OGP・サイトマップ用のリスト
    lst = [{"slug": p["slug"], "emoji": p["emoji"], "title": p["name"], "desc": p["card"], "cat": "study", "catname": p["catname"], "score": 62,
            "ogp_title": p["name"], "ogp_cat": "3D・" + p["catname"]} for p in P.PAGES]
    io.open(os.path.join(HERE, "3d_lists", "03_jugyou.json"), "w", encoding="utf-8", newline="\n").write(json.dumps(lst, ensure_ascii=False, indent=1))
    print("list: 3d_lists/03_jugyou.json", len(lst))
