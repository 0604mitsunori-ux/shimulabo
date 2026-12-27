# -*- coding: utf-8 -*-
"""銀河を作ろう：大きな画面を3Dに作りなおし（つまみ・グラフ・記事は元のまま）。 python3 scripts/renew_ginga_tsukuru.py"""
import hashlib, io, os, re
from _kit_page import ROOT, btn
SLUG = "ginga-tsukuru"; D = os.path.join(ROOT, "sims", SLUG); OLD = os.path.join(ROOT, "_analysis", "simcheck", "renew3d", SLUG + ".old.html")
s = io.open(OLD, encoding="utf-8").read(); rd = lambda p: io.open(os.path.join(ROOT, p), "rb").read()
def rep(t, a, b, n=1): assert t.count(a) == n, (a[:80], t.count(a)); return t.replace(a, b)
# 1 もとのプログラムを model.js に（大きな画面の2Dの絵をかく部分だけ外す）
sc = max(re.finditer(r"<script>(.*?)</script>\s*", s, re.S), key=lambda m: len(m.group(1))); js = sc.group(1); s = s[:sc.start()] + "\n@@MOD@@\n" + s[sc.end():]
a, b = js.index("  // ---------- ① 銀河をかく"), js.index("  // ---------- ② うでのひみつ"); js = js[:a] + "  const perf = { ms: 0 }; function drawMain() {}\n" + js[b:]
a, b = js.index("  // ---------- 時刻 t の点の場所を計算する"), js.index("  // ---------- 絵の部品"); js = js[:a] + js[b:]
js = rep(js, "M.N = Math.round((1200 + 300 * p.si) * (st && st.lite ? .7 : 1));", "M.N = (matchMedia('(pointer: coarse)').matches ? 26000 : 40000) + 1400 * p.si;")
js = rep(js, "buildTex(); dwBuild();", "dwBuild();")
i = js.index("  const mc = $('gtMain'); let drag = null;"); j = js.index("  // ---------- 画像で保存"); k = js[i:j]; rest = [l for l in k.split("\n") if "mc." not in l and "const mc" not in l and "drag" not in l]; js = js[:i] + "\n".join(rest) + "\n" + js[j:]
js = rep(js, "drawGalaxy(c, S, S, { bg: makeBg(S, S, 1), hud: false, shot: true, d: 1 });", "{ const V = window.V.c; V.draw(0); const w = V.canvas.width, h = V.canvas.height, q = Math.min(w, h); c.fillStyle = '#000'; c.fillRect(0, 0, S, S); c.drawImage(V.canvas, (w - q) / 2, (h - q) / 2, q, q, 0, -40, S, S); }")
js = "\n".join(l for l in js.split("\n") if "$('shareBtn')" not in l and "$('copyBtn')" not in l)
i, j = js.index("    // bench("), js.index("    shot() {"); js = js[:i] + js[j:]
i = js.index("  window.__t = {"); js = js[:i] + "  Object.assign(g, { C, LY, MW: C.MW_P, P, st, glob, stageOf, stageNames, classify, kindOf, presetFor, setP, grow, shareText, touch() { domKey = ''; dom(); }, set(o) { setP(o); if (o.tilt != null) st.tilt = o.tilt * RAD; if (o.t != null) st.t = o.t; } }); Object.defineProperties(g, { M: { get: () => M }, A: { get: () => A }, N: { get: () => N } });\n" + js[i:]
for x in ("makeBg(", "drawGalaxy(", "buildTex(", "place(g"): 
    if x == "makeBg(": continue
    assert x not in js.replace("function " + x, ""), x
io.open(os.path.join(D, "model.js"), "w", encoding="utf-8").write("// 銀河のモデル・時間・下のつまみとグラフ（元のページのプログラム。scripts/renew_ginga_tsukuru.py が作る）\nexport const g = {};\n" + js.strip() + "\n")
# 2 画面
th = "--ac:#3f46c8;--a1:#8c8cff;--a2:#4b46d8;--bg:radial-gradient(circle at 50% 50%,#1a1a3a,#05060f 60%);--pn:rgba(10,12,30,.62);--tn:#ecebfc;--sb:#cfd2ee"
st3 = f'''<div class="kx" style="{th}" id="gtMain"><div id="view3d" class="kx-st" role="img" aria-label="自分で決めた条件で育つ銀河の3D。むらさき色のガスの雲がちぢんで回り、青い若い星と赤い星雲の光るうで、黒いちりのすじ、黄色い中心を持つ銀河になる">
      <div class="load">銀河の材料を集めています…</div>
      <div id="kHud"><div><small>はじまりから</small><b>0.0</b><em>億年</em></div><div><small>直径</small><b>—</b><em>万光年</em></div><div><small>星の数</small><b>—</b><em>億個</em></div></div>
      <div class="kx-ic"><button type="button" id="kShot" aria-label="写真を保存">📷</button><button type="button" id="kSnd" aria-label="音を出す・消す" aria-pressed="false">🔇</button></div>
      <div id="kPop" aria-live="polite"></div>
      <div id="kAct">{btn("kGo", "🌱 はじめから育てる")}{btn("kPause", "⏸ 止める", True)}{btn("kTop", "真上", True)}{btn("kSide", "真横", True)}{btn("kAuto", "▶ 通しで見る", True)}</div>
      <div id="kBar"></div>
    </div></div>'''
s = re.sub(r'<canvas class="gt-cv" id="gtMain"[^>]*></canvas>', lambda m: st3, s, count=1); assert 'id="view3d"' in s
s = rep(s, "#gtMain{aspect-ratio:16/10;touch-action:none;cursor:grab}\n#gtMain:active{cursor:grabbing}\n", ""); s = rep(s, "#gtMain{aspect-ratio:1/1}", "")
s = rep(s, "画面の点は、1,200〜5,400個です。天の川ふうの銀河では、点1つが、星およそ4,000万個ぶんにあたります。", "画面の星の点は、約4万〜6万個です（スマホでは約2万6千〜4万6千個）。天の川ふうの銀河では、点1つが、星およそ350万個ぶんにあたります。ガスとちりと、ぼんやりした星の光は、立体の雲として計算してかいています。雲のこまかいもようは、それらしく作ったものです。")
m = re.search(r'<link rel="stylesheet" href="\.\./\.\./assets/style\.css[^>]*>\n?', s)
s = s[:m.end()].rstrip("\n") + '\n<link rel="stylesheet" href="../../assets/three/fig3d.css?v=1">\n<link rel="stylesheet" href="../../assets/cine/cine.css?v=1">\n<link rel="modulepreload" href="../../assets/three/three.module.js">\n<link rel="modulepreload" href="../../assets/cine/core.js">\n' + s[m.end():]
kv = hashlib.md5(rd("assets/cine/kit.css")).hexdigest()[:8]
css = """#ggTag{position:absolute;left:14px;top:84px;z-index:3;background:var(--pn);border-radius:14px;padding:8px 14px;color:#fff;-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px)}#ggTag b{display:block;font-size:16px}#ggTag span{font-size:12.5px;color:var(--sb);font-weight:700}#gtMain{margin:0 0 12px}
@media (max-width:640px){#ggTag{left:10px;top:74px;padding:6px 11px;max-width:74%}#ggTag b{font-size:14px}#ggTag span{font-size:11.5px}}"""
s = s.replace("</head>", f'<link rel="stylesheet" href="../../assets/cine/kit.css?v={kv}">\n<style>\n{css}\n</style>\n</head>', 1)
md = hashlib.md5()
for f in ("model.js", "ui.js", "view3d.js"): md.update(rd(f"sims/{SLUG}/{f}"))
for f in ("kit.js", "share.js"): md.update(rd(f"assets/cine/{f}"))
s = s.replace("@@MOD@@", f'<script type="module" src="ui.js?v={md.hexdigest()[:8]}"></script>'); s = re.sub(r"\n{4,}", "\n\n", s)
io.open(os.path.join(D, "index.html"), "w", encoding="utf-8").write(s); print("wrote", SLUG, len(s))
