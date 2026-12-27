# -*- coding: utf-8 -*-
"""3Dページの共通の組み立て。各 gen_*.py が P=dict(...) を渡して save(P) を呼ぶ。見た目は assets/cine/kit.css、動きは kit.js"""
import hashlib, html, io, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def a(url, t=None): return f'<a href="{url}" target="_blank" rel="noopener">{t or url}</a>'
def group(k, label, items, cls="kx-gp"):
    b = "".join(f'<button type="button" data-v="{v}">{t}</button>' for v, t in items)
    return f'<div class="{cls}" data-g="{k}" role="group" aria-label="{label}">' + (f"<small>{label}</small>" if cls == "kx-gp" else "") + b + "</div>"
def tg(k, label, items): return group(k, label, items, "kx-tg")
def btn(i, t, sub=False): return f'<button type="button" class="kx-bt{" sub" if sub else ""}" id="{i}">{t}</button>'
def slider(k, label, lo, hi, step, v): return f'<div class="kx-sl" data-s="{k}"><p><span>{label}</span><output></output></p><input type="range" min="{lo}" max="{hi}" step="{step}" value="{v}" aria-label="{label}"></div>'
def chart(i, h, p, lg=()): return f'<div class="kx-ch"><h3>{h}</h3><p>{p}</p><div id="{i}" class="kx-pl"></div>' + ('<p class="kx-lg">' + "".join(f'<span><i style="background:{c}"></i>{t}</span>' for c, t in lg) + "</p>" if lg else "") + "</div>"

def body(P):
    hud = "".join(f"<div><small>{x[0]}</small><b>{x[1]}</b>" + (f"<em>{x[2]}</em>" if len(x) > 2 else "") + "</div>" for x in P["hud"])
    st = ";".join(f"--{k}:{v}" for k, v in P["theme"].items())
    return f"""
  <section class="panel kx" style="{st}">
    <div id="view3d" class="kx-st" role="img" aria-label="{P['aria']}">
      <div class="load">{P['wait']}…</div>
      <div id="kHud">{hud}</div>
      <div class="kx-ic"><button type="button" id="kShot" aria-label="写真を保存">📷</button><button type="button" id="kSnd" aria-label="音を出す・消す" aria-pressed="false">🔇</button></div>
      <div id="kPop" aria-live="polite"></div>
      <div id="kAct">{P['act']}</div>
      <div id="kBar"></div>
    </div>
    {P['rows']}
    <div id="kLast"><b id="kT"></b><p id="kD"></p></div>
    {P.get('after', '')}
    <div style="text-align:center;margin-top:18px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="actions"><button class="btn btn-x" id="shareBtn" type="button">𝕏 でシェア</button></div>
  </section>
"""

def build(P):
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import gen_rocket_mado as R
    slug = P["slug"]
    for s, _, _ in P["rel"]: assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンクのページがありません: {s}"
    md = hashlib.md5(); D = os.path.join(ROOT, "sims", slug)
    for f in sorted(os.listdir(D)):
        if f.endswith(".js"): md.update(io.open(os.path.join(D, f), "rb").read())
    for f in ("kit.js", "figure.js"): md.update(io.open(os.path.join(ROOT, "assets", "cine", f), "rb").read())
    ver = md.hexdigest()[:8]; cv = hashlib.md5(io.open(os.path.join(ROOT, "assets/cine/kit.css"), "rb").read()).hexdigest()[:8]
    R.SLUG, R.NAME, R.CAT, R.REQ, R.TITLE, R.DESC, R.OG_T, R.OG_D, R.LEAD, R.NOTE = slug, P["name"], P["cat"], P["req"], P["title"], P["desc"], P["og_t"], P["og_d"], P["lead"], P["note"]
    R.FAQ, R.REL, R.ARTICLE, R.REFS, R.BODY, R.STOPS, R.TIMES = P["faq"], P["rel"], P["article"], P["refs"], body(P), [], []
    R.STYLE = f'\n<link rel="stylesheet" href="../../assets/cine/kit.css?v={cv}">\n' + (f"<style>{P['css']}</style>\n" if P.get("css") else "")
    real = io.open
    class IO:
        def __getattr__(s, k): return getattr(io, k)
        def open(s, p, *b, **k): return real(p if os.path.isfile(p) else os.path.join(D, "view3d.js"), *b, **k)
    R.io = IO(); h = R.build()
    h = re.sub(r'<script type="module" src="view3d\.js\?v=\w+"></script>', f'<script type="module" src="ui.js?v={ver}"></script>', h)
    h = h.replace("rm-req", "kx-req").replace('class="rm-note"', 'class="kx-note"')
    assert "rm-" not in h.replace("form-", ""), "ロケットの部品の名前が残っています"
    return h

def save(P):
    out = os.path.join(ROOT, "sims", P["slug"], "index.html"); h = build(P)
    io.open(out, "w", encoding="utf-8", newline="\n").write(h); print("wrote", P["slug"], len(h))
