# -*- coding: utf-8 -*-
"""りんごができるまで：平らな絵を、雪・花・ハチ・実のある3Dのりんご畑と、花→実の断面、接ぎ木の3Dに作りなおし（日付・横径・重さの計算、グラフ、記事は元のまま）。 python3 scripts/renew_ringo_dekiru_made.py"""
import io, os, re
from _kit_page import ROOT, btn, group
from _renew3d import swap
TH = dict(ac="#b91c1c", a1="#fb7185", a2="#b91c1c", bg="linear-gradient(#a9d6f5,#e8f4e0 60%,#8fbf5a)", pn="rgba(46,16,14,.62)", tn="#fff", sb="#ffd9d2")
ST = ";".join(f"--{k}:{v}" for k, v in TH.items())
slot = lambda m, a: f'<div class="kx cx-slot" data-m="{m}" style="{ST}" role="img" aria-label="{a}"></div>'
OLD = io.open(os.path.join(ROOT, "_analysis", "simcheck", "renew3d", "ringo-dekiru-made.old.html"), encoding="utf-8").read()
g1 = lambda p: re.search(p, OLD, re.S).group(0)
CTRL = g1(r'    <div class="rg-ctrl">.*?\n    </div>\n'); CUT = g1(r'<canvas id="rgCut".*?</canvas>'); GR = g1(r'<canvas id="rgGraft".*?</canvas>')
swap(dict(slug="ringo-dekiru-made", script="renew_ringo_dekiru_made.py", id="rgK", wait="りんご畑をじゅんびしています", theme=TH,
    aria="3Dのりんご畑。冬の雪、芽、花、ハチ、実がふくらんで赤くなり、木箱に収穫されるまで",
    hud=[("きょう（平年）", "1月1日"), ("いまの木", "❄ 冬の休眠"), ("実の横径", "—")],
    act='<div id="rgAsk" hidden></div><div class="rg-bt" data-on="main"><button type="button" class="kx-bt sub" id="rgReset">↩ 1月1日にもどる</button><button type="button" class="kx-bt" id="rgPlay">▶ 1年をスタート</button></div>',
    rows=g1(r'<canvas id="rgTime".*?</canvas>') + '<div class="rg-rw">' + btn("kAuto", "▶ 通しで見る", True) + group("cam", "見る所", [("all", "木ぜんたい"), ("near", "花と実のアップ"), ("under", "木の下から"), ("far", "畑ぜんたい")]) + '<button type="button" class="kx-bt sub" id="rgFs">⛶ 全画面</button></div>',
    canvas=r'<div id="rgWrap">.*?<div class="rg-card" id="rgCard"></div>\s*</div>',
    cut=[("  // ---------- キャンバス ----------", "  // ---------- タイムライン ----------", """  // ---------- キャンバス（カレンダーとグラフだけ。木・断面・接ぎ木は3D） ----------
  const VW = g, BEES = []; let PT = [];
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    return [w, h, d];
  }
""" + g1(r"  const snowAt = d => .*?\n") + g1(r"  function leafAmt\(d\).*?\n") + g1(r"  function leafSize\(d\).*?\n") + g1(r"  const yellow = d => .*?\n") + "  const tc = $('rgTime'), tcx = tc.getContext('2d');\n\n"),
         ("  // 日付をまたいだときのできごと", "  // ---------- ② 断面 ----------", "  // 日付をまたいだときのできごと（落ちる実・収穫で飛ぶ実）は3Dの側へ知らせる\n  const events = (a, b) => { if (b > a && b - a <= 25) VW.ev?.(a, b); }, particles = () => { };\n\n"),
         ("  // ---------- ② 断面 ----------", "  function cutNote() {", ""), ("  // ---------- ③ 種・接ぎ木 ----------", "  function gNote() {", "")],
    rep=[("if (force || onScreen(cv)) { drawMain(); drawTime(); }", "if (force || onScreen(tc)) drawTime();"), ("    if (force || onScreen(ct)) drawCut();\n", ""), ("    if (force || onScreen(gc)) drawGraft();\n", ""),
         ("    $('rgPlay2').textContent = st.run ? '⏸' : '▶';\n", ""), ("$('rgPlay').addEventListener('click', play); $('rgPlay2').addEventListener('click', play);", "$('rgPlay').addEventListener('click', play);"), ("const el = $('rgWrap');", "const el = $('rgK');"),
         ("fit(cv); GEO = geo(cv.clientWidth || 600, cv.clientHeight || 375); ", "")],
    at="  window.__t = {",
    api="""  Object.assign(g, { V, D, CL, MD, POL, PK, dateJ, st, stageAt, diamAt, diamNow, redAt, compat, thinModel, snowAt, leafAmt, leafSize, yellow, LEAF_Y, LEAF_F0, LEAF_F1, SNOWFALL_END, SNOWFALL_START, play, setDay, setV, buildFruits, shareText, spdText, touch() { dirty = true; }, prev(d) { prevDay = d; lastStage = stageAt(d).k; card.until = -1; } }); Object.defineProperty(g, 'FR', { get: () => FR });""",
    text=[(CTRL, ""), (CUT, slot("cut", "りんごの花を縦に切った断面が、実を縦に切った断面に変わる3D")), (GR, slot("graft", "ふじの種を育てると親とちがうりんごになり、接ぎ木をするとふじのままになる3D")), ('<div id="kBar"></div>', '<div id="kBar"></div><div class="rg-card" id="rgCard"></div><div id="rgSp" hidden></div>'),
          ("👆 下のカレンダーを指でなぞると", "👆 画面の下のカレンダーを指でなぞると"),
          ("場所や年によって、何日もずれます（下の解説を見てください）。", "場所や年によって、何日もずれます（下の解説を見てください）。3Dの木の形、花と実の大きさ（見やすいように大きめ）、まわりの畑や山は、しくみを伝えるための絵です。")],
    css="""#rgK{margin:0;position:relative}.cx-slot{position:relative;height:min(74vh,640px);padding:0!important;margin:0 0 8px;border-radius:18px;overflow:hidden;background:#cfe3ee}.cx-ph{position:absolute;inset:0;width:100%!important;height:100%!important;object-fit:cover;display:block}
.cx-slot>#view3d.kx-st:not(.og){position:absolute;inset:0;height:100%;width:100%;min-height:0;margin:0;box-shadow:none}#view3d .cine-cv:focus-visible{box-shadow:inset 0 0 0 3px #fb7185}#rgK:fullscreen{background:#fff7ed;display:flex;flex-direction:column;padding:0 0 8px}#rgK:fullscreen .cx-slot{flex:1;height:auto;border-radius:0;margin:0}
#view3d #kHud b{font-size:19px;white-space:nowrap}#view3d .kx-ic{right:14px;top:14px}#view3d .cine-zoom{top:66px;right:14px;bottom:auto}
.rg-bt{display:flex;gap:10px;align-items:center}#kAct [hidden],#rgAsk[hidden],#rgSp[hidden]{display:none!important}#view3d .rg-bt .kx-bt{flex:0 0 auto}#rgPlay{min-width:200px;font-size:16.5px}#rgReset{font-size:13.5px;min-height:46px;white-space:nowrap}#view3d.ask .rg-bt{display:none}#view3d[data-auto="1"] #kAct{display:none}#view3d[data-auto="1"] #kPop{bottom:20px}#view3d[data-auto="1"] .rg-card,#view3d[data-mode="cut"] .rg-card,#view3d[data-mode="graft"] .rg-card{display:none}
#rgAsk{background:rgba(255,255,255,.95);border-radius:18px;padding:10px 16px 13px;box-shadow:0 10px 30px rgba(60,10,0,.30);text-align:center}#rgAsk b{display:block;font-size:16.5px;color:#991b1b;margin-bottom:8px}#rgAsk div{display:flex;flex-wrap:wrap;gap:8px;justify-content:center}#rgAsk button{border:2px solid #dc2626;background:#fff;color:#7f1d1d;font:inherit;font-weight:800;font-size:14.5px;border-radius:99px;padding:9px 17px;min-height:44px;cursor:pointer}#rgAsk button:hover,#rgAsk button:focus-visible{background:#dc2626;color:#fff}
#view3d .rg-card{top:86px;z-index:4;text-align:left}#rgSp{position:absolute;left:14px;top:84px;z-index:3;background:rgba(30,58,138,.82);color:#fff;font-size:12px;font-weight:800;border-radius:99px;padding:4px 12px;pointer-events:none}#rgTime{border-radius:12px;border:1px solid #fed7aa}
.rg-rw{display:flex;gap:10px;align-items:center;margin:10px 0 8px;flex-wrap:wrap}.rg-rw .kx-bt{background:#fff;color:#991b1b;border:1.5px solid #fda4af;box-shadow:none;min-height:46px;font-size:14px;flex:0 0 auto}#rgK .kx-gp button{min-height:46px}
#view3d .cine-l.rg-pl span{background:rgba(20,83,45,.88);color:#eafff0;font-size:13px;font-weight:900;border-radius:99px;padding:4px 12px}#view3d .cine-l.rg-pl.ng span{background:rgba(153,27,27,.9);color:#fff}#view3d .cine-l.rg-bx span{background:rgba(255,247,237,.95);color:#7c2d12;font-size:14px;font-weight:900;border-radius:99px;padding:4px 12px;text-shadow:none}#view3d .cine-l.rg-xl span,#view3d .cine-l.rg-gl span{background:rgba(255,255,255,.94);color:#1f2937;font-size:13px;font-weight:900;border-radius:99px;padding:4px 12px;text-shadow:none;white-space:nowrap}#view3d .cine-l.rg-gl.r span{color:#991b1b}#view3d .cine-l.rg-gl.b span{color:#0369a1}#view3d .cine-l.rg-gl.q span{color:#7c2d12;font-size:20px;padding:2px 13px}
.rg-lb{position:absolute;inset:0;pointer-events:none;z-index:2}.rg-lb svg{position:absolute;inset:0;width:100%;height:100%}.rg-lb line{stroke:rgba(60,30,10,.62);stroke-width:1.6}.rg-lb circle{stroke:#fff;stroke-width:1.6}.rg-lb span{position:absolute;left:0;top:0;background:rgba(255,255,255,.95);border-radius:99px;padding:4px 13px;font-size:13.5px;font-weight:900;line-height:20px;white-space:nowrap;box-shadow:0 2px 8px rgba(60,30,0,.16)}.rg-lb[hidden]{display:none}
.rg-bn{position:absolute;left:50%;top:86px;transform:translateX(-50%);z-index:3;background:rgba(30,58,138,.88);color:#fff;font-weight:900;font-size:15.5px;border-radius:99px;padding:6px 18px;white-space:nowrap;pointer-events:none}.rg-bn.r{background:rgba(185,28,28,.92)}.rg-bn[hidden]{display:none}
@media (max-width:640px){.cx-slot{height:min(60vh,470px);margin-left:calc(50% - 50vw);margin-right:calc(50% - 50vw);border-radius:0}.cx-slot>#view3d.kx-st:not(.og){border-radius:0}#view3d #kHud{left:8px;top:8px;padding:5px 2px 6px;border-radius:13px}#view3d #kHud div{padding:0 9px;min-width:0}#view3d #kHud small{font-size:10px}#view3d #kHud b{font-size:14px}#view3d .kx-ic{right:8px;top:8px;flex-direction:column}#view3d .cine-zoom{top:104px;right:8px}#rgPlay{min-width:150px;min-height:50px;font-size:15px}#rgReset{font-size:12.5px;padding:4px 12px}.rg-rw{gap:7px}.rg-rw .kx-bt{flex:1 1 40%}#rgK .kx-gp{width:100%;order:-1;flex-wrap:nowrap;gap:5px}#rgK .kx-gp small{display:none}#rgK .kx-gp button{flex:1;padding:4px 2px;font-size:11.5px;line-height:1.3}#view3d .rg-card{top:98px;width:calc(100% - 76px);left:10px;transform:none;font-size:12.5px;padding:7px 11px}#view3d .rg-card.show{transform:none}#rgSp{left:10px;top:71px;font-size:11px}.rg-lb span{font-size:11.5px;padding:3px 9px;line-height:19px}.rg-bn{top:74px;font-size:13px;padding:5px 13px}#view3d .cine-l.rg-gl span,#view3d .cine-l.rg-xl span{font-size:11px;padding:3px 9px}#rgAsk{padding:8px 8px 10px}#rgAsk b{font-size:14.5px}#rgAsk button{font-size:13px;padding:7px 11px}#rgAsk div{gap:6px}}"""))
