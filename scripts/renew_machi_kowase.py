# -*- coding: utf-8 -*-
"""つみきの街をこわせ：平らな絵を、木の箱の中の3Dジオラマに作りなおし（くずれ方の計算・点数・ステージ・記事は元のまま）。 python3 scripts/renew_machi_kowase.py"""
import io, os, re
from _kit_page import ROOT, btn, tg
from _renew3d import swap
old = io.open(os.path.join(ROOT, "_analysis/simcheck/renew3d/machi-kowase.old.html"), encoding="utf-8").read()
sec2 = old[old.index('<h2 class="mk-h">② '):old.index('<h2 class="mk-h">③ こわす</h2>')]
swap(dict(slug="machi-kowase", script="renew_machi_kowase.py", id="mkK", wait="つみきの街を組み立てています",
    theme=dict(ac="#a8481a", a1="#ff9a3c", a2="#e2571f", bg="linear-gradient(#bfe0f5,#f3e3c4 60%,#d9b27c)", pn="rgba(40,24,14,.64)", tn="#fff6e8", sb="#ffdcae"),
    aria="木の箱の中の、だれもいないつみきの街。黄色いクレーンに鉄球がつってある。鉄球を指で引っぱって、強さを決められる",
    hud=[("のこり", "9／9"), ("回数", "0回")],
    act='<button type="button" class="kx-bt" id="mkGo">▶ はなす</button><button type="button" class="kx-bt sub" id="mkReset">↺ はじめから</button><button type="button" class="kx-bt sub" id="mkSlow" aria-pressed="true">🐢 スロー：オン</button>' + btn("kAuto", "▶ 通しで見る", True),
    rows='<div class="kx-row">' + tg("cam", "カメラ", [("front", "正面"), ("side", "ななめ"), ("town", "街の近く"), ("ball", "鉄球の目線")]) + "</div>" + sec2.replace("② 道具", "③ 道具"),
    canvas=r'<div id="mkWrap">.*?</div>\s*</div>',
    cut=[("  const cv = $('mkMain'), g = cv.getContext('2d');", "  const cur = () =>", "  let cv = null; const VW = g, CW = 0, CH = 0;\n"),
         ("  function beep(f, d, v) {", "  function fxStep(dt) {", "  const beep = (f, d, v) => VW.se?.(f, d, v), puff = (x, y, p, ball) => VW.fx?.('puff', x, y, p, ball), confetti = () => VW.fx?.('conf');\n"),
         ("  // ---------- 絵 ----------", "  // ---------- 画面の部品 ----------", "  // 絵は3Dの画面（view3d.js）がかく\n  let cloudT = 0; const draw = () => { }, resize = () => { };\n\n"),
         ("  const wpos = e => {", "  function nearBall(p)", "  const wpos = e => VW.wp(e);\n")],
    rep=[("22 / S)", "22 / VW.pxm())"), ("FX.push({ k: 3, x: wx, y: wy, vx: 0, vy: 0, r: dir, t: 0, T: 0.35 });", "VW.fx?.('ham', wx, wy, dir);"),
         ("  cv.addEventListener('touchstart', e => { const t = e.touches[0]; if (t && nearBall", "  const bindIn = c => { cv = c;\n  cv.addEventListener('touchstart', e => { const t = e.touches[0]; if (VW.auto?.()) return; if (t && nearBall"),
         ("cv.addEventListener('pointerdown', e => { const p = wpos(e);", "cv.addEventListener('pointerdown', e => { if (VW.auto?.()) return; const p = wpos(e);"),
         ("cv.addEventListener('pointercancel', endDrag);", "cv.addEventListener('pointercancel', endDrag); };")],
    drop=["$('mkSnd')", "new ResizeObserver(() => { resize(); })"],
    at="  buildStages(); reload(); resize(); ui(); draw();", api="""  Object.assign(VW, { K, STAGES, SAMPLE, st, opt, startPos, ballR, speed, energy, remain, hMax, setStage, setMode, setTool, fire, finish, reload, ui, say, hitAt, place, shareText, bindIn, newWorld, blocked });
  const RO = { RM: () => RM, slowing: () => st.phase === 'run' && performance.now() < slowUntil, shake: () => shake, drag: () => drag }; for (const k in RO) Object.defineProperty(VW, k, { get: RO[k] });""",
    text=[(sec2, ""), ('<h2 class="mk-h">③ こわす</h2>', '<h2 class="mk-h">② こわす</h2>'), ('<div id="kBar"></div>', '<div id="kBar"></div><div id="mkEn" hidden><p><span>位置エネルギー</span><b id="mkPe"></b></p><i><u id="mkPb"></u></i><p><span>運動エネルギー</span><b id="mkKe"></b></p><i class="k"><u id="mkKb"></u></i></div><div id="mkTt" aria-hidden="true">🐢 スロー</div><div id="mkCl" hidden></div>'),
          ("👆 絵の中のボールは、指で引っぱって動かせます。", "👆 絵の中のボールは、指で引っぱって動かせます。何もない所を横にすべらせると、見る向きが変わります。"),
          ("くわしくは下の解説と参考資料）。</p>", "くわしくは下の解説と参考資料）。3Dの箱・木・車などのかざりと、たおれたつみきの前後のずれは、見た目のためのもので、計算には入っていません。</p>")],
    css="""#mkEn{position:absolute;left:12px;top:78px;z-index:3;width:168px;background:var(--pn);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);border-radius:14px;padding:7px 11px 10px;color:var(--tn);pointer-events:none}#mkEn p{display:flex;justify-content:space-between;margin:2px 0 3px;font-size:11.5px;font-weight:800;line-height:1.4}#mkEn b{font-variant-numeric:tabular-nums}#mkEn i{display:block;height:8px;border-radius:9px;background:rgba(255,255,255,.2);overflow:hidden}#mkEn u{display:block;height:100%;width:100%;transform-origin:0 0;background:linear-gradient(90deg,#4f9dff,#9cd0ff)}#mkEn .k u{background:linear-gradient(90deg,#ff7a2c,#ffd06a)}
#view3d.au #mkGo,#view3d.au #mkReset,#view3d.au #mkSlow{display:none}#view3d #kPop{bottom:auto;top:14px}#mkTt{position:absolute;left:50%;top:84px;transform:translateX(-50%);z-index:3;background:rgba(20,60,40,.85);color:#dcffec;font-weight:900;font-size:14px;border-radius:99px;padding:5px 15px;opacity:0;transition:opacity .15s;pointer-events:none}#mkTt.on{opacity:1}#resultPanel.mk-au #mkBuild{display:none!important}
#mkCl{position:absolute;left:50%;top:24%;transform:translateX(-50%);z-index:4;text-align:center;pointer-events:none;color:#fff;font-weight:900;white-space:nowrap;text-shadow:0 0 6px rgba(70,20,0,.9),0 4px 22px rgba(60,20,0,.7);animation:mkcl .5s cubic-bezier(.2,1.6,.4,1)}#mkCl b{display:block;font-size:clamp(30px,6.4vw,58px);-webkit-text-stroke:7px #a8380c;paint-order:stroke fill;color:#ffe9a8}#mkCl span{display:inline-block;margin-top:6px;font-size:clamp(17px,3.2vw,26px);-webkit-text-stroke:5px #6b260a;paint-order:stroke fill}@keyframes mkcl{from{transform:translateX(-50%) scale(.3);opacity:0}}
#view3d .cine-l.mk-g span{background:rgba(10,92,48,.9);color:#e4ffee;font-size:14px;font-weight:900;border-radius:99px;padding:4px 12px;font-variant-numeric:tabular-nums}#view3d .cine-l.mk-o span{background:rgba(120,48,8,.9);color:#fff1da;font-size:14px;font-weight:900;border-radius:99px;padding:4px 12px;font-variant-numeric:tabular-nums}#view3d .cine-l.mk-b span{background:rgba(20,60,150,.9);color:#e8f1ff;font-size:14.5px;font-weight:900;border-radius:99px;padding:5px 15px}
#view3d.kx-st{height:min(74vh,640px);border-radius:16px;overflow:hidden}#mkK .kx-tg{background:#efe6da;color:#4a3524}#mkK .kx-row .kx-tg{background:rgba(60,36,20,.88)}#view3d canvas.cine-cv:focus-visible{outline:3px solid #ffb45a;outline-offset:-4px}
@media (max-width:640px){#view3d.kx-st{height:min(60vh,480px);border-radius:0;margin:0 calc(50% - 50vw);width:100vw}#mkEn{left:150px;top:10px;width:134px;padding:5px 9px 8px}#view3d #kPop{top:auto;bottom:122px}#view3d.au #kPop{top:auto;bottom:70px}#mkTt{top:78px}#mkEn p{font-size:10.5px}#mkK #kAct{flex-wrap:wrap}#mkK #mkGo{flex:1 1 58%;min-height:48px}#mkK #mkReset{flex:1 1 30%}#mkK #mkSlow,#mkK #kAuto{flex:1 1 44%;min-height:44px;font-size:13px}.kx-row .kx-tg{width:100%}}
@media (prefers-reduced-motion:reduce){#mkCl{animation:none}}"""))
