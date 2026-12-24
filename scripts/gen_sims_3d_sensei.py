# -*- coding: utf-8 -*-
"""先生の道具（教員向け3D）を書き出す（2026-12-24）
   python -I scripts/gen_sims_3d_sensei.py  … sims/<slug>/index.html と、記事にはめこむ用の sims/<slug>/embed/index.html
   はめこみ用は広告・検索登録なし。?mode=…（ページごとの場面）＆ show=…（最初から出す操作。ほかは折りたたみ）。部品と場面は pages_3d_sensei*.py の emb"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8")
import gen_sims_3d10 as G  # noqa: E402
import pages_3d_sensei as S  # noqa: E402
import pages_3d_jugyou as P  # noqa: E402

EMB = """<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,follow">
<link rel="canonical" href="https://shimulabo.com/sims/{slug}/">
<title>{name}｜シミュラボ</title>
<link rel="stylesheet" href="../../../assets/style.css?v=4">
<link rel="stylesheet" href="../../../assets/three/sim3d.css?v=1">
<style>{css}
body{{background:#fff;margin:0}}body::before,body::after{{display:none}}.emb{{padding:8px;max-width:none}}.emb .view3d{{aspect-ratio:auto;height:min(56vw,430px);border-radius:10px}}
.emb .field{{margin:0 0 6px}}.emb .field>label,.emb .slider-head{{font-size:12.5px}}.emb .pick-row{{margin:3px 0 8px}}.emb .pick-row button,.emb .cam-row button{{padding:6px 8px;font-size:12.5px}}.emb .hint{{display:none}}
.emb .res{{margin:8px 0 10px;padding:9px 13px;background:var(--teal-l);border-left:3px solid var(--teal)}}.emb .res #resLabel{{font-size:12.5px;font-weight:700}}.emb .res .b{{font-size:clamp(19px,5vw,26px);font-weight:900;line-height:1.35}}.emb .res #sub{{font-size:12px;color:var(--ink-2);line-height:1.5}}
.emb #ctlA,.emb #ctlB{{display:grid;grid-template-columns:repeat(6,1fr);gap:4px 16px}}.emb [data-c]{{grid-column:1/-1;min-width:0}}.emb [data-c=size],.emb [data-c=vis],.emb [data-c=reach],.emb [data-c=sec]{{grid-column:span 3}}.emb .slider-head{{margin:0}}.emb .slider-head .val,.emb .slider-head b,.emb .slider-head span{{font-size:14px}}.emb input[type=range]{{margin:4px 0 8px}}.emb [data-c=sit] button,.emb [data-c=play] button{{width:100%!important;padding:10px;font-size:15px;margin:2px 0 6px}}
.emb details{{border-top:1px solid var(--line);margin-top:8px;padding-top:4px}}.emb summary{{cursor:pointer;font-weight:800;font-size:13px;padding:6px 0}}.emb .st{{display:flex;flex-wrap:wrap;gap:4px 16px;margin-top:8px;font-size:12.5px}}.emb .st .k{{display:inline;color:var(--ink-2)}}.emb .st .v{{display:inline;font-weight:900;margin-left:5px}}.emb #resNote{{font-size:12.5px;line-height:1.75;margin:6px 0 0;padding:0;border:0;background:none}}
.emb .more{{display:flex;justify-content:space-between;gap:10px;font-size:12px;margin:8px 0 0}}
@media (max-width:640px){{.emb .view3d{{height:min(78vw,340px)}}}}{embcss}</style>
</head>
<body><div class="emb" id="emb">
<div class="view3d" id="view"><div class="load">3D模型を読み込み中…</div>{hud}</div>
<div class="legend" id="legend"></div>
<div class="res"><div id="resLabel"></div><div class="b"><span id="big">—</span><span id="bigUnit"></span></div><div id="sub"></div></div>
<div id="ctlA"></div>
<div class="cam-row" id="camRow">{cams}</div>
<details><summary>ほかの設定と、くわしい数字</summary><div id="ctlB"></div><div class="st">{stats}</div><div id="resNote"></div></details>
<div class="more"><span>シミュラボ「{short}」</span><a href="https://shimulabo.com/sims/{slug}/" target="_blank" rel="noopener"><b>大きな画面でためす →</b></a></div>
<div hidden>{hidden}<div id="spare">{blocks}</div></div>
</div>
<script>document.addEventListener('wheel',function(e){{if(!e.ctrlKey)e.stopPropagation()}},{{capture:true,passive:true}});(function(){{var q=new URLSearchParams(location.search),S={show},O={more},m=q.get('mode');if(!S[m])m='{first}';
var a=q.get('show')?q.get('show').split(','):S[m],g=function(k,t){{var e=document.querySelector('[data-c="'+k+'"]');if(e)document.getElementById(t).appendChild(e)}};a.forEach(function(k){{g(k,'ctlA')}});S[m].concat(O[m]||[]).forEach(function(k){{if(a.indexOf(k)<0)g(k,'ctlB')}})}})();</script>
<script type="module">
{js}
</script>
</body>
</html>
"""

if __name__ == "__main__":
    pick = ["enshukaku-3d", "zukei-idou-3d", "rippoutai-setsudan-3d", "saikoro-2ko-3d", "nenpyou-3d", "waon-kenban-3d", "eigo-zenchishi-3d", "satsutaba-3d"]
    G.SERIES = [(p["slug"], p["emoji"], p["name"].replace(" 3Dシミュレーター", " 3D").replace("シミュレーター", "")) for p in P.PAGES if p["slug"] in pick]
    only = sys.argv[1:]
    for p in S.PAGES:
        if only and p["slug"] not in only:
            continue
        for r in p["related"]:
            assert os.path.isdir(os.path.join(G.ROOT, "sims", r[0])), r[0]
        html = G.page(p).replace('"applicationCategory": "EducationalApplication"', '"applicationCategory": "EducationalApplication", "audience": {"@type": "EducationalAudience", "educationalRole": "teacher"}')
        d = os.path.join(G.ROOT, "sims", p["slug"]); os.makedirs(os.path.join(d, "embed"), exist_ok=True)
        io.open(os.path.join(d, "index.html"), "w", encoding="utf-8", newline="\n").write(html)
        js = io.open(os.path.join(G.JSDIR, p["slug"] + ".js"), encoding="utf-8").read().replace("'../../assets/", "'../../../assets/")
        cams = "".join('<button data-v="%s"%s>%s</button>' % (k, ' class="on"' if i == 0 else "", t) for i, (k, t) in enumerate(p["cams"]))
        stats = "".join('<div><span class="k">—</span><span class="v" id="%s">—</span></div>' % s for s, _ in p["stats"])
        emb = EMB.format(slug=p["slug"], name=p["name"], css=p["css"], hud=p["hud"], cams=cams, stats=stats, js=js, blocks="".join('<div data-c="%s">%s</div>' % kv for kv in p["emb"]["blocks"].items()), show=json.dumps(p["emb"]["show"]), more=json.dumps(p["emb"]["more"]), first=next(iter(p["emb"]["show"])), hidden=p["emb"].get("hidden", ""), embcss=p["emb"].get("css", ""), short=p["emb"]["short"])
        io.open(os.path.join(d, "embed", "index.html"), "w", encoding="utf-8", newline="\n").write(emb)
        print("wrote", p["slug"], len(html), len(emb))
    lst = [{"slug": p["slug"], "emoji": p["emoji"], "title": p["name"], "desc": p["card"], "cat": "study", "catname": p["catname"], "score": 70, "ogp_title": p.get("ogp_title", p["name"]), "ogp_cat": "3D・" + p["catname"]} for p in S.PAGES]
    io.open(os.path.join(HERE, "3d_lists", "04_sensei.json"), "w", encoding="utf-8", newline="\n").write(json.dumps(lst, ensure_ascii=False, indent=1))
