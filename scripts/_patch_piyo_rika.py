# -*- coding: utf-8 -*-
"""理科シミュのページに「先生向け：授業での使い方」の案内を入れる（2026-12-10）。
行き先は ひよっこ教員向上委員会 の理科シミュレーション紹介記事（学年・単元・授業の流れの例）。
対応表 scripts/piyo_rika_links.json は、ひよっこ側の new_posts/rika_make_shimulabo_links.py が作る。
  python scripts/_patch_piyo_rika.py          … 全部に入れる（何度でも入れ直せる）
  python scripts/_patch_piyo_rika.py --dry    … 数えるだけ
  python scripts/_patch_piyo_rika.py --remove … 外す
入れる場所：「ほかのシミュレーション」（nav.related）のすぐ上。"""
import html, io, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(io.open(os.path.join(ROOT, "scripts", "piyo_rika_links.json"), encoding="utf-8"))
S, E = "<!-- piyo-rika:start -->", "<!-- piyo-rika:end -->"
BLOCK = re.compile(r"[ \t]*" + re.escape(S) + r".*?" + re.escape(E) + r"\n\n?", re.S)
ANCHOR = '  <nav class="related"'


def block(arts):
    li = ""
    for a in arts:
        li += ('<li style="margin:6px 0;"><a href="%s" target="_blank" rel="noopener" style="font-weight:800;">%sのシミュレーションと授業での使い方 →</a>'
               '<span style="display:block;font-size:12.5px;color:var(--ink-3);">%s</span></li>'
               % (a["url"], html.escape(a["label"]), html.escape("、".join(a["units"]))))
    return (S + '\n  <aside class="piyo-rika" aria-label="先生向けの案内" style="margin:28px 0;background:var(--teal-l);border-left:2px solid var(--teal);padding:16px 18px;">\n'
            '    <div style="font-weight:900;font-size:15px;">🐣 先生向け：授業での使い方</div>\n'
            '    <p style="margin:6px 0 4px;font-size:13.5px;line-height:1.7;color:var(--ink-2);">このシミュレーションを使う学年・単元と、授業の流れの例を、教員向けブログ「ひよっこ教員向上委員会」にまとめています。</p>\n'
            '    <ul style="margin:0;padding-left:18px;font-size:14px;line-height:1.6;">' + li + '</ul>\n'
            '    <div style="margin-top:8px;font-size:13px;"><a href="%s" target="_blank" rel="noopener">学年・単元からさがす（理科シミュレーション一覧） →</a></div>\n'
            '  </aside>\n  ' % D["hub"] + E + "\n\n")


def main():
    dry, remove = "--dry" in sys.argv, "--remove" in sys.argv
    n = skip = 0
    for slug, arts in sorted(D["sims"].items()):
        path = os.path.join(ROOT, "sims", slug, "index.html")
        if not os.path.exists(path):
            print("ページなし:", slug); skip += 1; continue
        src = io.open(path, encoding="utf-8", newline="").read()
        nl = "\r\n" if "\r\n" in src else "\n"
        t = BLOCK.sub("", src.replace("\r\n", "\n"))
        if not remove:
            if t.count(ANCHOR) != 1:
                print("入れる場所が見つからない:", slug); skip += 1; continue
            t = t.replace(ANCHOR, "  " + block(arts) + ANCHOR)
        t = t.replace("\n", nl)
        if t != src:
            n += 1
            if not dry:
                io.open(path, "w", encoding="utf-8", newline="").write(t)
    print(("外した" if remove else "入れた") + ("（数えただけ）" if dry else ""), n, "/ とばした", skip)


if __name__ == "__main__":
    main()
