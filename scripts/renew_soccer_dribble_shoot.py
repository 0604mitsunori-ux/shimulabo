# -*- coding: utf-8 -*-
"""ドリブルから神シュート：上から見た平らな絵を、夕焼けのスタジアムの3Dに作りなおし（動き・シュート・キーパーの計算、実験、記事は元のまま）。 python3 scripts/renew_soccer_dribble_shoot.py"""
from _kit_page import btn, group
from _renew3d import swap
swap(dict(slug="soccer-dribble-shoot", script="renew_soccer_dribble_shoot.py", id="ss3", wait="スタジアムをじゅんびしています",
    theme=dict(ac="#c2410c", a1="#fb923c", a2="#dc2626", bg="linear-gradient(#5a4a8a,#f2a06a 52%,#3f6b2a 54%,#2a4a1c)", pn="rgba(28,16,44,.66)", tn="#fff", sb="#ffe2cc"),
    aria="夕焼けのスタジアムの3D。青い選手がボールをドリブルし、赤いディフェンダーが取りに来る。シュートの画面では、ボールからゴールへ指をすべらせてうつ",
    hud=[("ゴールまで", "30.0", "m"), ("かわした", "0", "人"), ("スコア", "0", "点")],
    act='''<svg class="ss-sw" id="ssSw" aria-hidden="true"><path class="g"/><path class="l"/><g class="a"><circle r="13"/><path d="M-20 0H20M0-20V20"/></g></svg><div class="ss-fg" id="ssFg" aria-hidden="true">👆</div><div class="ss-tp" id="ssTp" aria-hidden="true"></div><div class="ss-lb" id="ssLb" aria-hidden="true"></div><div class="ss-bn" id="ssBn" role="status"><b></b><span></span></div><div id="ssPops" aria-hidden="true"></div><div class="ss-pad"><button type="button" id="ssShoot" aria-label="シュートの画面にする">⚽ シュート</button></div><div class="ss-go"><button type="button" class="kx-bt" id="ssNx" hidden>▶ 次のステージへ</button><button type="button" class="kx-bt sub" id="ssSl" hidden>🎬 スロー</button><button type="button" class="kx-bt sub" id="ssRe" hidden>↺ もう1回</button></div>''',
    rows='''<div class="ss-xs" id="ssXs" hidden></div><div class="ss-rw">''' + btn("kAuto", "▶ 通しで見る", True) + btn("kEx", "🥅 入る場所を3Dで", True) + '</div>' + group("cam", "シュートの時", [("auto", "おすすめ"), ("net", "ゴールうら"), ("ball", "ボール"), ("gk", "キーパー"), ("side", "よこ")]),
    canvas=r'<div id="ssWrap">.*?(?=\s*<p class="ss-hint" id="ssHint">)',
    cut=[("  let AC = null;\n  function beep(", "  function reset(n, keepAuto)", "  function beep(f, d, type, vol) { GM.sfx?.(f, d, type, vol); }\n\n"),
         ("  function man(c, x, y, R, face", "  function ball(c, x, y, r, roll, shadow)", ""),
         ("  // ---------- 上から見た絵（ドリブル） ----------", "  // ---------- 画面の文字 ----------", "  // 大きな画面は 3D（view3d.js）。画面の場所 → ゴールの面\n  const unproject = (x, y) => GM.unproj ? GM.unproj(x, y) : [0, 1], draw = () => { };\n\n"),
         ("  cv.addEventListener('pointerdown'", "  window.addEventListener('keydown'", """  GM.hook = el => {   // 3Dの画面に、指とマウスの操作をつなぐ
    el.addEventListener('pointerdown', e => {
      if (inp.id !== null || GM.busy || e.button) return; const q = pos(e); el.focus({ preventScroll: true }); e.preventDefault(); if (GM.exTap) { GM.exTap(q[0], q[1]); return; }
      if (viewTop()) stopAuto(); inp.id = e.pointerId; try { el.setPointerCapture(e.pointerId); } catch (_) {} inp.x = q[0]; inp.y = q[1]; inp.down = true;
      if (g.mode === 'aim') g.swipe = { pts: [[q[0], q[1], performance.now() / 1000]] };
    });
    el.addEventListener('pointermove', e => {
      if (e.pointerId !== inp.id) return; const q = pos(e); inp.x = q[0]; inp.y = q[1];
      if (g.mode === 'aim' && g.swipe) { const P = g.swipe.pts, l = P[P.length - 1]; if (Math.hypot(q[0] - l[0], q[1] - l[1]) > 3) P.push([q[0], q[1], performance.now() / 1000]); }
    });
    const up = e => {
      if (e.pointerId !== inp.id) return; inp.id = null; inp.down = false;
      if (g.mode === 'aim' && g.swipe) { const P = g.swipe.pts, l = P[P.length - 1]; P.push([l[0], l[1], performance.now() / 1000]); const o = swipeToShot(P); g.swipe = null; if (o && e.type === 'pointerup') fire(o, true); }
    };
    el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); el.addEventListener('lostpointercapture', up); el.addEventListener('contextmenu', e => e.preventDefault());
  };
"""),
         ("  function frame(now) {", "  window.addEventListener('resize'", """  function frame(dtR) {   // 3Dの1コマごとに呼ばれる
    if (document.hidden) return; W = cv.clientWidth || 600; Hh = cv.clientHeight || 400;
    if (!GM.hold) {
      g.shake = Math.max(0, g.shake - dtR); g.crowd = Math.max(0, g.crowd - dtR * .25);
      accT += dtR; let n = 0; while (accT >= DT && n++ < 12) { tick(DT); accT -= DT; }
      if (g.mode === 'aim') { g.aimT += dtR; g.t += dtR; }
      if (g.mode === 'fly' || g.mode === 'done') { g.t += dtR; if (g.banner) g.banner.t += dtR; if (g.fl) { if (g.mode === 'fly') flightStep(dtR); else { g.fl.t += dtR; g.pt = g.fl.t; } } }
    }
    CF.length = 0; if (vis && g.mode === 'play') { const d = goalDist().toFixed(1); if (d !== lastD) { lastD = d; $('rT').textContent = d + 'm'; } }
    if (ex.dirty) { ex.dirty = false; exCalc(); } else if (visM && !calm()) { magT += dtR || .016; drawMag(); }
  }
""")],
    rep=[("(() => {\n  'use strict';", "const GM = g;   // 3Dの画面（view3d.js）とのつなぎ\n(() => {\n  'use strict';"), ("const cv = $('ssMain');", "const cv = $('view3d');"), ("$('ssWrap').contains(a)", "$('view3d').contains(a)"),
         ("if (inp.syn) return inp.syn;\n    if (inp.down && viewTop()) return { x: (inp.x - W / 2) / S, y: (OY - inp.y) / S };", "if (inp.syn) return inp.syn;\n    const kt = GM.keyT?.(); if (kt) return kt;\n    if (inp.down && viewTop()) return GM.pick(inp.x, inp.y);"),
         ("else enterAim(); cv.focus({ preventScroll: true }); });", "else enterAim(); GM.el?.focus({ preventScroll: true }); });"), ("reset(g.stage + 1); cv.focus({ preventScroll: true }); });", "reset(g.stage + 1); GM.el?.focus({ preventScroll: true }); });"),
         (".observe($('ssWrap'));", ".observe($('view3d'));"), ("exCalc(); draw();\n  requestAnimationFrame(frame);", "exCalc();"), ("const saveBest = () => { try", "const saveBest = () => { if (GM.demo) return; try")],
    drop=["$('ssSound').addEventListener"], at="  window.__t = {",
    api="""  const exSet = o => { for (const [k, i] of [['dist', 'xDist'], ['speed', 'xSpeed'], ['react', 'xReact'], ['spin', 'xSpin']]) if (o[k] != null) $(i).value = o[k]; exRead(); if (o.ax != null) ex.ax = +o.ax; if (o.az != null) ex.az = +o.az; ex.dirty = false; exCalc(); }, exAim = (x, z) => { ex.ax = clamp(x, -K.GW / 2 + BR + .02, K.GW / 2 - BR - .02); ex.az = clamp(z, BR + .02, K.GH - BR - .02); ex.dirty = true; };
  Object.defineProperties(GM, Object.getOwnPropertyDescriptors({ g, K, ST, PT, inp, ex, exSet, exAim, shot, score, reset, tick, frame, fire, enterAim, cancelAim, swipeToShot, stopAuto, total, goalDist, shareText, ui, kmh, calm }));""",
    text=[("👆 ピッチに<b>指をおいた場所へ</b>、選手がドリブルで走ります。", "👆 芝に<b>指をおいた場所へ</b>、選手がドリブルで走ります（おいたままにすると、走り続けます）。"), ("面の上ではページは動きません。パソコンは、マウスをおしたまま動かす／<b>スペース</b>でシュートの画面。", "3Dの画面の上ではページは動きません。パソコンは、マウスをおしたまま動かす（または矢印キー）／<b>スペース</b>でシュートの画面。"),
          ("<b>ドリブル</b>：上から見たピッチに指をおくと、", "<b>ドリブル</b>：芝の上に指をおくと、"), ("<li>シュートの画面で時間が止まること、", "<li>3Dの選手の体の動き・客席・空は、見た目のためのものです。ボールの道すじと、キーパーの手の場所は、計算した数字をそのまま使っています。</li> <li>シュートの画面で時間が止まること、")],
    all=[("上から見た画面で、指（またはマウス）をおいた場所へ", "3Dの画面で、指（またはマウス）をおいた場所へ")],
    css="""#ss3{margin:0;position:relative}#view3d.kx-st{height:min(74vh,650px)}#ss3 canvas{outline:none}#ss3 canvas:focus-visible{box-shadow:inset 0 0 0 3px #fde047}
#ss3 .ss-pad{position:absolute;right:16px;bottom:16px;left:auto;top:auto;z-index:5;padding:0;background:none}#ss3 .ss-pad button{min-width:150px;height:68px;font-size:20px;background:linear-gradient(#fb923c,#dc2626);border:2.5px solid rgba(255,255,255,.85);box-shadow:0 10px 26px rgba(60,8,20,.42)}#ss3 .ss-pad button.back{min-width:0;height:50px;font-size:14px;background:var(--pn);padding:0 18px}
.ss-lb{position:absolute;left:16px;top:84px;z-index:3;color:#fff;background:var(--pn);border-radius:99px;padding:6px 16px;font-size:14px;font-weight:800;white-space:nowrap;pointer-events:none}.ss-lb.au{background:rgba(186,230,253,.95);color:#0c2a3f}.ss-lb.sl{background:rgba(253,224,71,.96);color:#3a2400}
.ss-bn{position:absolute;left:0;right:0;top:31%;z-index:4;text-align:center;color:#fff;padding:12px 10px 14px;background:linear-gradient(90deg,transparent,rgba(30,12,40,.76) 20%,rgba(30,12,40,.76) 80%,transparent);opacity:0;transform:scale(1.2);pointer-events:none}.ss-bn.on{opacity:1;transform:none;transition:opacity .18s,transform .22s}.ss-bn.hi{top:13%;padding:7px 10px 10px}.ss-bn.god{background:linear-gradient(90deg,transparent,rgba(190,40,10,.82) 20%,rgba(190,40,10,.82) 80%,transparent)}.ss-bn b{display:block;font-size:clamp(25px,5vw,46px);font-weight:900;line-height:1.35}.ss-bn span{font-size:clamp(13px,2vw,17px);font-weight:700}
#ssPops div{position:absolute;left:0;top:0;z-index:4;font-weight:900;font-size:23px;white-space:nowrap;pointer-events:none;text-shadow:0 2px 6px rgba(40,10,30,.9),0 0 3px rgba(40,10,30,.95);will-change:transform}
.ss-sw{position:absolute;inset:0;width:100%;height:100%;z-index:3;pointer-events:none;opacity:0}.ss-sw.on{opacity:1}.ss-sw path{fill:none;stroke-linecap:round;stroke-linejoin:round}.ss-sw .g{stroke:rgba(255,255,255,.82);stroke-width:3.5;stroke-dasharray:2 11}.ss-sw .l{stroke:#fde047;stroke-width:7;filter:drop-shadow(0 0 7px #ff9a2e)}.ss-sw .a{opacity:0}.ss-sw .a.on{opacity:1}.ss-sw .a *{fill:none;stroke:#fff;stroke-width:2.5}
.ss-fg{position:absolute;left:0;top:0;z-index:4;font-size:38px;line-height:1;pointer-events:none;opacity:0;filter:drop-shadow(0 3px 5px rgba(30,8,30,.6))}.ss-fg.on{opacity:1}.ss-tp{position:absolute;left:50%;top:86px;transform:translateX(-50%);z-index:3;color:#3a2400;background:rgba(253,224,71,.97);border-radius:99px;padding:8px 20px;font-size:15px;font-weight:900;white-space:nowrap;pointer-events:none;opacity:0}.ss-tp.on{opacity:1}
.ss-go{position:absolute;left:50%;bottom:20px;transform:translateX(-50%);z-index:5;display:flex;gap:10px}.ss-go .kx-bt{white-space:nowrap}.ss-rw{display:flex;gap:8px;margin:12px 0 8px}.ss-rw .kx-bt{flex:1;background:#fff;color:#7c2d12;border:1.5px solid #f2d6c4;box-shadow:none;text-shadow:none;min-height:46px}.ss-rw .kx-bt.on{background:#7c2d12;color:#fff}.ss-xs{background:#fff7ed;border:1.5px solid #f2d6c4;border-radius:14px;padding:8px 14px 10px;margin-top:10px}.ss-xs .ss-sl{margin:0}.ss-slot{font-size:13px;font-weight:700;color:var(--ink-2);padding:8px 0}
#ss3 .kx-st[data-auto="1"] :is(.ss-lb,.ss-bn,.ss-go,.ss-pad,.ss-tp,.ss-sw,.ss-fg,#kHud),#ss3 .kx-st.exm :is(.ss-lb,.ss-bn,.ss-go,.ss-pad,.ss-tp,.ss-sw,.ss-fg,#ssPops,#kHud){display:none}
.cine-l.ss-l span{background:rgba(253,224,71,.96);color:#3a2400;border:0;font-weight:900}.cine-l.ss-d span{background:rgba(30,12,40,.84);color:#fff;border:0;font-weight:800}.cine-l.ss-m span{background:none;border:0;box-shadow:none;padding:0;font-size:40px;font-weight:900;color:#fde047;text-shadow:0 0 5px #5a1f06,0 0 5px #5a1f06,0 2px 6px #5a1f06}
#ss3 .kx-st[data-auto="1"] #kPop{top:16px;bottom:auto}#ss3 .cine-zoom{display:none}#ss3 .kx-ic{top:14px}
@media (max-width:640px){#view3d.kx-st{height:min(60vh,480px);margin:0 -14px;width:calc(100% + 28px)}#ss3 .kx-ic{right:8px;top:8px;flex-direction:column}.ss-lb{left:8px;top:74px;font-size:12px;padding:5px 11px}#ssPops div{font-size:18px}.ss-bn{top:33%}.ss-bn.hi{top:104px}.ss-bn b{font-size:25px}#ss3 .ss-pad{right:10px;bottom:12px}#ss3 .ss-pad button{min-width:128px;height:60px;font-size:18px}#ss3 .ss-pad button.back{height:42px;font-size:12.5px;padding:0 13px}.ss-tp{top:108px;font-size:13px;padding:7px 14px}.ss-go{bottom:16px;gap:6px}.ss-go .kx-bt{padding:10px 12px;font-size:13px}.ss-rw .kx-bt{font-size:13px;padding-left:6px;padding-right:6px}#ss3>.kx-gp{gap:5px;flex-wrap:nowrap}#ss3>.kx-gp small{display:none}#ss3>.kx-gp button{flex:1;padding-left:2px;padding-right:2px;font-size:11.5px}#ss3 #kPop{bottom:14px}#ss3 .kx-st[data-auto="1"] #kPop{top:10px;bottom:auto;max-width:calc(100% - 116px)}}"""))
