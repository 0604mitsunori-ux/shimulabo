# -*- coding: utf-8 -*-
"""公開ずみのページを、記事はそのままに、ゲームの部分だけ新しい3Dに入れかえる道具。
renew_*.py が P=dict(...) を渡して renew(P) を呼ぶ。元のページの控えは _analysis/simcheck/renew3d/<slug>.old.html（何度でも作り直せる）"""
import hashlib, io, os, re
from _kit_page import ROOT, body
OLD = os.path.join(ROOT, "_analysis", "simcheck", "renew3d")

def _css(css, used):
    """使っているクラスとidの決まりだけを残す"""
    out, i, n = [], 0, len(css)
    while i < n:
        j = css.find("{", i)
        if j < 0: break
        sel, d, k = css[i:j].strip(), 1, j + 1
        while d: d += {"{": 1, "}": -1}.get(css[k], 0); k += 1
        inner = css[j + 1:k - 1]; i = k
        if sel.startswith("@media") or sel.startswith("@supports"):
            t = _css(inner, used)
            if t: out.append(f"{sel}{{\n{t}\n}}")
        elif sel.startswith("@"): out.append(f"{sel}{{{inner}}}")
        else:
            keep = [s.strip() for s in sel.split(",") if all(x in used for x in re.findall(r"[.#]([A-Za-z][\w-]*)", s))]
            if keep: out.append(",".join(keep) + "{" + inner + "}")
    return "\n".join(out)

def _end(s, i, tag):
    d = 0
    for m in re.compile(rf"<(/?){tag}\b").finditer(s, i):
        d += -1 if m.group(1) else 1
        if d == 0: return s.find(">", m.end()) + 1
    raise SystemExit("とじるタグが見つかりません")

def renew(P):
    slug = P["slug"]; s = io.open(os.path.join(OLD, slug + ".old.html"), encoding="utf-8").read(); D = os.path.join(ROOT, "sims", slug)
    # 1 ゲームの部分
    mark = P.get("panel", '<section class="panel"'); assert s.count(mark) >= 1, "ゲームの部分が見つかりません"
    i = s.find(mark); j = _end(s, i, re.match(r"<(\w+)", mark).group(1)); b = body(P).strip()
    b = b.replace('type="button">𝕏 でシェア</button></div>', 'type="button">𝕏 でシェア</button><button class="btn btn-ghost" id="copyBtn" type="button">結果をコピー</button></div>')
    s = s[:i] + b + s[j:]
    # 2 古いプログラムを外す（いちばん長いもの）
    sc = sorted([m for m in re.finditer(r"<script>(.*?)</script>\s*", s, re.S)], key=lambda m: -len(m.group(1)))[0]
    assert len(sc.group(1)) > 5000, "古いプログラムが見つかりません"; s = s[:sc.start()] + "\n@@MOD@@\n" + s[sc.end():]
    for x in P.get("drop", []): assert s.count(x) == 1, ("消す所が1つではありません", x[:60], s.count(x)); s = s.replace(x, "")
    # 3 文の置きかえ
    for a, c in P.get("text", []): assert s.count(a) == P.get("times", {}).get(a, 1), ("置きかえる文の数がちがいます", a[:60], s.count(a)); s = s.replace(a, c)
    # 4 見た目：使っている決まりだけ残す
    st = [m for m in re.finditer(r"<style>(.*?)</style>\s*", s, re.S)]; css = re.sub(r"/\*.*?\*/", "", "\n".join(m.group(1) for m in st), flags=re.S)
    for m in reversed(st): s = s[:m.start()] + s[m.end():]
    used = set(re.findall(r"[\w-]+", " ".join(re.findall(r'(?:class|id)="([^"]*)"', s)))); css = _css(css, used)
    md = hashlib.md5()
    for f in sorted(os.listdir(D)):
        if f.endswith(".js"): md.update(io.open(os.path.join(D, f), "rb").read())
    for f in ("kit.js", "figure.js", "share.js"): md.update(io.open(os.path.join(ROOT, "assets", "cine", f), "rb").read())
    for f in P.get("deps", []): md.update(io.open(os.path.join(ROOT, f), "rb").read())
    kv = hashlib.md5(io.open(os.path.join(ROOT, "assets/cine/kit.css"), "rb").read()).hexdigest()[:8]
    m = re.search(r'<link rel="stylesheet" href="\.\./\.\./assets/style\.css[^>]*>\n?', s); assert m
    s = s[:m.end()].rstrip("\n") + '\n<link rel="stylesheet" href="../../assets/three/fig3d.css?v=1">\n<link rel="stylesheet" href="../../assets/cine/cine.css?v=1">\n<link rel="modulepreload" href="../../assets/three/three.module.js">\n<link rel="modulepreload" href="../../assets/cine/core.js">\n' + s[m.end():]
    s = s.replace("</head>", f'<link rel="stylesheet" href="../../assets/cine/kit.css?v={kv}">\n<style>\n{css}\n{P.get("css", "")}\n</style>\n</head>', 1)
    s = s.replace("@@MOD@@", f'<script type="module" src="ui.js?v={md.hexdigest()[:8]}"></script>')
    s = re.sub(r"\n{4,}", "\n\n", s)
    out = os.path.join(D, "index.html"); io.open(out, "w", encoding="utf-8", newline="\n").write(s); print("wrote", slug, len(s))
