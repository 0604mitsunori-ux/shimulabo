# -*- coding: utf-8 -*-
"""地球が10倍の大きさになったら：平らな絵6まいを、3Dの宇宙・野原・海の星に作りなおし（重力・脱出速度などの計算と記事は元のまま）。 python3 scripts/renew_chikyu_10bai.py"""
from _kit_page import tg
from _renew3d import swap
TH = dict(ac="#1e3a8a", a1="#5b9dff", a2="#2563eb", bg="radial-gradient(circle at 50% 40%,#12224a,#02040b 75%)", pn="rgba(8,16,36,.66)", tn="#eaf1fb", sb="#bcd6ff")
ST = ";".join(f"--{k}:{v}" for k, v in TH.items())
slot = lambda m, a: f'<div class="kx cx-slot" data-m="{m}" style="{ST}" role="img" aria-label="{a}"></div>'
cv = lambda i, a: f'<canvas class="ck-cv" id="{i}" aria-label="{a}"></canvas>'
on = lambda m, h: f'<div class="ck-vw" data-on="{m}" hidden>{h}</div>'
swap(dict(slug="chikyu-10bai", script="renew_chikyu_10bai.py", id="ck3", wait="地球をじゅんびしています", theme=TH,
    aria="3Dの宇宙。大きさが変わる地球と、同じ縮尺でならべた月・火星・土星・木星",
    hud=[("地球の大きさ", "1倍"), ("直径", "12,756km"), ("表面の重力", "1倍")],
    act='<span class="ck-tag" id="ckTag" hidden></span>' + on("main", tg("vm", "見る所", [("both", "地球"), ("line", "惑星とくらべる"), ("cut", "中身を見る")])) + on("jump", tg("vj", "見る所", [("all", "ぜんぶ"), ("near", "人に近づく")])) + on("hor", tg("vh", "見る所", [("side", "横から"), ("eye", "人の目線")])),
    canvas=r'<canvas id="ckMain".*?</canvas>',
    cut=[("  // ---------- キャンバスの道具 ----------", "  // ---------- ② ジャンプ・犬・木 ----------", "  const LINE = ['moon', 'mars', 'earth0', 'saturn', 'jupiter', 'now'];\n"),
         ("  const jc = $('ckJump')", "  function jumpDur(c)", "  const jp = { t: 0, vh: 7.5, landed: false, ev: 0 };\n"),
         ("  function kid(c, x, yFeet", "  // ---------- ③ 体重計 ----------", """  // いまのジャンプの高さと姿勢（0=立つ 1=しゃがむ 2=空中）
  function jumpNow(cm) {
    const apex = cm.jumpM, D = jumpDur(cm), t = jp.t % (.35 + D + .35 + .45), land = jp.ev; jp.ev = 0; let y = 0, pose = 0;
    if (t < .35) pose = 1; else if (t < .35 + D) { y = apex * (1 - Math.pow(2 * (t - .35) / D - 1, 2)); pose = 2; } else pose = t < .35 + D + .2 ? 1 : 0;
    return { y, pose, apex, land };
  }
  const tagJ = cm => { const r = cm.jumpAirSec; return r > 3.2 * 1.15 ? `⏩ 早送り（本当は${fsec(r)}）` : r < .9 / 1.15 ? `🐢 スロー（本当は${fsec(r)}）` : ''; };
  const tagB = cm => { const r = cm.ballAirSec; return r > 3.2 * 1.15 ? `⏩ 早送り（本当は${fsec(r)}）` : r < 1 / 1.15 ? `🐢 スロー（本当は${fsec(r)}）` : ''; };
  function stepJump(dt, cm) {
    const D = jumpDur(cm), t = jp.t % (.35 + D + .35 + .45); jp.vh = lerp(jp.vh, Math.max(7.5, cm.jumpM * 1.22 + 2.5), 1 - Math.exp(-dt * 3));
    if (t >= .35 && t < .35 + D) jp.landed = false; else if (t >= .35 + D && !jp.landed) { jp.landed = true; jp.ev = 1; if (cm.gravityRatio > 2.5 && g.on === 'jump') an.shake = Math.max(an.shake, .25); }
  }

  // ---------- ② ボール ----------
  const bp = { t: 0, vw: 28, landed: false, ev: 0 };
  // s：-1=投げる前 0〜1=とんでいる 1=落ちた
  function ballNow(cm) { const D = clamp(cm.ballAirSec, 1, 3.2), t = bp.t % (.45 + D + 1.2), land = bp.ev; bp.ev = 0; return { R: cm.ballM, s: t < .45 ? -1 : t < .45 + D ? (t - .45) / D : 1, land }; }
  function stepBall(dt, cm) {
    const D = clamp(cm.ballAirSec, 1, 3.2), t = bp.t % (.45 + D + 1.2); bp.vw = lerp(bp.vw, Math.max(8, cm.ballM * 1.2, st.ball * 1.12), 1 - Math.exp(-dt * 3));
    if (t >= .45 && t < .45 + D) bp.landed = false; else if (t >= .45 + D && !bp.landed) { bp.landed = true; bp.ev = 1; }
  }

"""),
         ("  const scv = $('ckScale')", "  // スロット（体重計の数字）", """  const sp = { y: 0, v: 0 };
  function stepScale(dt, cm) { const target = clamp(Math.log10(cm.gravityRatio) * 3, -3, 6); if (!st.paused) { const a = (target - sp.y) * 120 - sp.v * 9; sp.v += a * dt; sp.y += sp.v * dt; } }
"""),
         ("  const rcv = $('ckRocket')", "  const rk = {", ""),
         ("  function drawRocket(dt) {", "  // ---------- 文字の更新 ----------", """  function stepRocket(dt, cm) {
    const sig = cm.escapeKms.toFixed(3); if (sig !== rk.sig) { rk.sig = sig; rk.t = 0; rk.landed = false; }
    const P = rocketPhase(cm); if (rk.t > P.len) { rk.t = 0; rk.landed = false; }
    const topT = P.esc ? 3.2 : P.amax * 1.35; rk.top = lerp(rk.top, topT, 1 - Math.exp(-dt * 4)); if (Math.abs(rk.top / topT - 1) > 3) rk.top = topT;
  }

"""),
         ("      const [w, h] = [cv.clientWidth", "      an.shake = Math.max(an.shake, .45);", "      g.onHit?.(hit);\n"),
         ("  let lastDt = 1 / 60;", "  // ---------- 操作 ----------", """  let lastDt = 1 / 60, tPrev = performance.now(), ext = -1e9;
  function drawAll() {
    const dt = st.paused ? 0 : lastDt, cm = calcMix(an.kd, an.mix); stepJump(dt, cm); stepBall(dt, cm); stepScale(dt, cm); stepRocket(dt, cm);
    if (dirty) { ui(); dirty = false; }
  }
  // 3Dの1コマごとに呼ばれる。3Dが止まっている間（画面の外など）は、下の loop が数字だけを進める
  const frame = dt => { ext = performance.now(); lastDt = dt; sim(dt); drawAll(); };
  function loop(now) { const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now; if (now - ext > 250) { lastDt = dt; sim(dt); drawAll(); } requestAnimationFrame(loop); }

""")],
    rep=[("  const RND = rng(2026);\n", ""), ("    stepParts(dt);\n", ""), ("    an.kd = Math.exp(lerp(Math.log(an.kd)", "    const mOld = an.mix;\n    an.kd = Math.exp(lerp(Math.log(an.kd)"), ("$('ckToast').classList.remove('show'); }\n    dirty = true;\n", "$('ckToast').classList.remove('show'); }\n    if (an.kd !== kOld || an.mix !== mOld) dirty = true;\n"),
         ("for (const id in LX) delete LX[id];", "g.onSnap?.();"), ("particles: PARTS.length", "particles: 0")],
    drop=["  function rng(s) {"],
    at="  window.__t = {",
    api="""  Object.assign(g, { st, an, jp, bp, sp, rk, BODY, LINE, DE, RM, VE, HE, RHO, EYE, calc, calcMix, now: () => calcMix(an.kd, an.mix), rocketPhase, jumpNow, ballNow, tagJ, tagB, nf, fm, fkm, bai, fsec, kTxt, setK, frame, toast, shareText, touch: () => { dirty = true; } });""",
    text=[(cv("ckJump", "地上でジャンプする人、走る犬、木"), slot("jump", "野原でジャンプする子ども、走る犬、高さ5mの木。高さのめもりがついたぼうで、ジャンプの高さがわかる")),
          (cv("ckBall", "ボールを投げたときの放物線"), slot("ball", "野原でボールを投げる子ども。地面のめもりと旗で、とんだ距離がわかる")),
          (cv("ckScale", "体重計にのった人"), slot("scale", "木の台の上の体重計にのった子ども。重いとひざを曲げてがまんし、軽いとふわっとうく")),
          (cv("ckRocket", "秒速11.2kmで打ち上げたロケットが、飛び出せるか、もどってくるか"), slot("rocket", "丸い地球の上から打ち上げたロケット。宇宙へ飛び出すか、パラシュートでもどってくる")),
          (cv("ckHor", "地平線の向こうへ遠ざかる船と、空気の層"), slot("hor", "丸い海の上の小さな島に立つ人と、地平線の向こうへ遠ざかる帆船、青い空気の層") + '\n    <p class="ck-hint">※ 地面の丸みと目の高さは、わかりやすいように大きくかいています。</p>'),
          ('<button class="btn btn-ghost" id="ckPlay" type="button">⏸ 一時停止</button>', '<button class="btn btn-ghost" id="ckPlay" type="button">⏸ 一時停止</button>\n      <button class="btn btn-ghost" id="kAuto" type="button">▶ 全部を通しで見る</button>'),
          ('<li>目の高さ1.5m、地球でとべる高さ30cm', '<li>3Dの絵の形・色・動きはイメージです。ロケットや旗、⑤の人・船・島は、見えるように大きくかいています。「中身を見る」のつぶの間かくは、中身のつまり方（密度）のちがいを伝えるための絵で、本当のつぶではありません。</li>\n<li>目の高さ1.5m、地球でとべる高さ30cm')],
    css="""#ck3{margin:0;padding:0!important}.cx-slot{position:relative;height:min(72vh,620px);padding:0!important;margin:0 0 10px;border-radius:16px;overflow:hidden;background:#0a1530}#ck3 .cx-slot{margin:0;border-radius:0}.cx-slot[data-m=ball]{height:min(54vh,430px)}.cx-slot[data-m=scale]{height:min(62vh,440px);margin:0}.cx-slot[data-m=hor]{height:min(62vh,500px)}.cx-slot[data-m=jump],.cx-slot[data-m=ball],.cx-slot[data-m=scale]{background:#9ccbf0}.cx-ph{position:absolute;inset:0;width:100%!important;height:100%!important;object-fit:cover;display:block}
.cx-slot>#view3d.kx-st:not(.og){position:absolute;inset:0;height:100%;width:100%;min-height:0;margin:0;box-shadow:none;border-radius:0}#view3d .cine-cv:focus-visible{box-shadow:inset 0 0 0 3px #60a5fa}#view3d .cine-zoom{display:none}#view3d .kx-ic{right:14px;top:14px}.cx-slot[data-m=main]>#view3d .kx-ic{right:122px}#view3d #kHud b{font-size:19px}
.ck-ov{right:12px;top:14px}.ck-ov button{min-height:40px;background:rgba(8,16,36,.66)}#ckStage:fullscreen .ck-ov{top:auto;bottom:14px}#ckStage:fullscreen #ck3{flex:1;min-height:0;background:#02040b}#ckStage:fullscreen .cx-slot{height:100%}#ckStage:fullscreen .cx-slot[data-m=main]>#view3d .kx-ic{right:14px}
#view3d[data-mode=scale] #kHud{display:none}#view3d .ck-toast{top:78px;z-index:5;white-space:normal;width:max-content}.ck-vw{display:flex}.ck-tag{position:absolute;left:50%;bottom:calc(100% + 8px);transform:translateX(-50%);background:rgba(8,16,36,.7);color:#fff;font-weight:800;font-size:13.5px;border-radius:99px;padding:5px 14px;white-space:nowrap}#view3d[data-mode=ball] .ck-tag{bottom:0}#view3d[data-auto="1"] .ck-vw{visibility:hidden}#view3d[data-auto="1"] #kPop{bottom:14px}#view3d[data-auto="1"] .ck-tag,#view3d[data-auto="1"] .ck-toast{display:none}
.ck-l span{text-align:center;background:rgba(8,16,36,.70)!important}.ck-l b{font-weight:900}.ck-l.y span{color:#ffe27a}.ck-l.g span{color:#e6eefb;font-size:12px}.ck-l.b span{color:#a9dcff;border-radius:14px}.ck-l.n span{border-radius:12px;padding:.2em .7em .3em;font-size:12.5px;background:none!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important;text-shadow:0 1px 6px #000,0 0 2px #000}.ck-l.n i{display:block;font-style:normal;font-size:12px;color:#b4c6e4}.ck-l.n.y i{color:#ffe9a8}.ck-l.t span{padding:.1em .5em;font-size:12px;background:rgba(8,16,36,.52)!important}.ck-l.say span{background:rgba(255,255,255,.95)!important;color:#1e293b;font-size:15px}.ck-l i.b,.ck-l i.r{font-style:normal}.ck-l i.b{color:#8fd4ff}.ck-l i.r{color:#ff9d8c}.ck-l.g:has(i) span,.ck-l.m span{border-radius:14px}
@media (min-width:641px){#view3d[data-mode=main] #kAct{left:14px;top:88px;bottom:auto;width:auto;transform:none}#view3d[data-mode=main] .kx-tg{flex-direction:column;align-items:stretch}#view3d[data-mode=main] .kx-tg button{min-height:42px;font-size:14px}}
@media (max-width:640px){.cx-slot{height:min(66vh,520px);border-radius:14px}.cx-slot[data-m=ball]{height:min(48vh,360px)}.cx-slot[data-m=hor]{height:min(58vh,440px)}.cx-slot[data-m=scale]{height:min(58vh,440px)}#view3d #kHud{left:8px;top:8px;padding:5px 2px 6px;border-radius:13px;max-width:calc(100% - 16px)}#view3d #kHud div{padding:0 8px;min-width:0}#view3d #kHud small{font-size:10.5px}#view3d #kHud b{font-size:14.5px}#view3d .kx-ic,.cx-slot[data-m=main]>#view3d .kx-ic{right:8px;top:66px;flex-direction:column}#ck3~.ck-ov,.ck-ov{right:8px;top:158px}.ck-ov button{width:40px;padding:0;font-size:0}.ck-ov button::before{content:"⛶";font-size:18px}#view3d .ck-toast{top:66px;font-size:12.5px;max-width:74%}.ck-vw{width:100%}.ck-vw .kx-tg{margin:0 auto;width:auto;flex:1;max-width:360px}.ck-tag{font-size:12.5px}.ck-l.n span{font-size:11px;padding:.1em .2em}.ck-l.n i{font-size:10.5px}.ck-l.g span,.ck-l.t span{font-size:11px}#view3d #kPop{bottom:14px}#view3d #kPop b{font-size:15.5px}#view3d #kPop span{font-size:12.5px}}"""))
