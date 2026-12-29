# -*- coding: utf-8 -*-
"""家の火事シミュレーター：平らな絵3まいを、3Dの家（立体の炎と煙）・ろうそく・煙のろうかに作りなおし（火と煙の計算と記事は元のまま）。 python3 scripts/renew_kaji_moehirogari.py"""
from _kit_page import tg
from _renew3d import swap
TH = dict(ac="#c2410c", a1="#fb923c", a2="#c2410c", bg="radial-gradient(circle at 50% 40%,#1b2744,#05080f 78%)", pn="rgba(10,14,26,.70)", tn="#fff1e4", sb="#ffd7b0")
ST = ";".join(f"--{k}:{v}" for k, v in TH.items())
slot = lambda m, a: f'<div class="kx cx-slot" data-m="{m}" style="{ST}" role="img" aria-label="{a}"></div>'
on = lambda m, h: f'<div class="kj-vw" data-on="{m}" hidden>{h}</div>'
SRC = "消火器を使うのは大人です。</p>"
swap(dict(slug="kaji-moehirogari", script="renew_kaji_moehirogari.py", id="kj3", wait="家をじゅんびしています", theme=TH,
    aria="前のかべをはずした2階建ての家の3D。出火場所から炎が広がり、煙が天井にたまって下がり、階段を上がっていくようす",
    hud=[("出火から", "0秒"), ("火の強さ", "0kW"), ("いまのようす", "―")],
    act=on("house", tg("vh", "見る所", [("all", "家ぜんたい"), ("fire", "火元"), ("stair", "階段"), ("bed", "寝室")]) + tg("sm", "煙の見せ方", [("real", "煙：そのまま"), ("thin", "うすく")])) + on("esc", tg("ve", "見る所", [("side", "横から"), ("eye", "人の目線")])),
    canvas=r'<canvas id="kjHouse".*?</canvas>',
    cut=[("  // ---------- キャンバス ----------", "  let pers = {", "  // ---------- ① 家 ----------\n"),
         ("  const STARS = ", "  const PATH = ", ""),
         ("  function geom(W, H) {", "  // ---------- 文字 ----------", """  // 下の時間の線（0〜10分）
  let tlKey = '';
  function timeline() {
    const S = sim.S, e = S.ev, w = sim.extWindow(), pc = t => clamp(t / T_END * 100, 0, 100), b = w && !S.ext ? (w[1] == null ? Math.max(w[0], S.t) : w[1]) : 0;
    const marks = [[e.noticeAt, '🔔', '気づいた'], [e.flameCeilAt, '🔺', '炎が天井に'], [e.stairBlockedAt, '🚫', '階段が使えない'], [e.flashAt, '💥', 'フラッシュオーバー'], [e.extAt, '🧯', '消火']].filter(m => m[0] != null);
    const key = [Math.round(S.t * 2), S.ext, marks.length, w ? w[0] : 0].join('|'); if (key === tlKey) return; tlKey = key;
    $('tlN').style.width = pc(S.t) + '%'; const g = $('tlG'); g.hidden = !(b > (w ? w[0] : 0)); if (!g.hidden) { g.style.left = pc(w[0]) + '%'; g.style.width = pc(Math.min(b, T_END)) - pc(w[0]) + '%'; }
    let last = -9, up = 0; $('tlM').innerHTML = marks.sort((a, c) => a[0] - c[0]).map(m => { const x = pc(m[0]); up = x - last < 5 ? up + 1 : 0; last = x; return `<i style="left:${x}%" data-u="${up % 2}" title="${m[2]} ${fmtT(m[0])}"><b>${m[1]}</b></i>`; }).join('');
    $('tlS').innerHTML = marks.map(m => `<span>${m[1]} ${m[2]} <b>${fmtT(m[0])}</b></span>`).join('') + (g.hidden ? '' : '<span class="g">緑：大人が消火できる時間</span>') || '<span>時間の線（出火から10分）。大事なできごとが、ここにならびます</span>';
  }

"""),
         ("  function drawTri() {", "  // ---------- ③ にげる ----------", ""),
         ("  function drawEsc() {", "  function escStep(dt) {", ""),
         ("  const VIS = {", "  // ---------- 操作 ----------", """  let tPrev = performance.now(), ext3 = -1e9, tAcc = 0;
  function drawAll() { personStep(); timeline(); updateText(); }
  function simTick(dt) {
    TT += dt;
    // 計算は0.25秒きざみ。1コマで進む分がそれより短い時は、ためておく（元のページは1コマに必ず1きざみ進んで、4倍も10倍も約15倍になっていた）
    if (st.run) { tAcc += dt * st.speed; const n = Math.floor(tAcc / DT + 1e-6); if (n > 0) { tAcc -= n * DT; advance(n * DT); } if (sim.S.ext && sim.S.hrr < 1) { st.run = false; st.done = true; } } else tAcc = 0;
    if (extFx > 0) extFx = Math.max(0, extFx - dt);
    triStep(dt); escStep(dt); drawAll();
  }
  // 3Dの1コマごとに呼ばれる。3Dが止まっている間（画面の外など）は、下の loop が計算だけを進める
  const frame = dt => { ext3 = performance.now(); simTick(dt); };
  function loop(now) { const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now; if (now - ext3 > 250) simTick(dt); requestAnimationFrame(loop); }

""")],
    rep=[("  function reset() { sim = makeFire(st);", "  function reset() { g.onReset?.(); sim = makeFire(st);"),
         ("  const tc = $('kjTri');\n", ""), ("  const ec = $('kjEsc');\n", "")],
    at="  window.__t = {",
    api="""  // 3Dの画面へわたす物。計算は、上のプログラムのまま
  Object.assign(g, { st, tri, es, ZONES, DOORS, HRRPUA, DET, CRAWL, HC, ROUTE_LEN, PNAME, FACE, fmtT, fmtKW, phase, escCalc, frame, shareText, escGo,
    put(o) { Object.assign(st, o); for (const [i, k] of [['kjDoor', 'door'], ['kjWin', 'window'], ['kjAlarm', 'alarm']]) $(i).checked = st[k]; reset(); }, go(sec) { advance(sec); personStep(); lastKey = ''; },
    runOnly(o) { const s = sim, d = DOORS.map(x => ({ ...x })), b = { ...st }; Object.assign(st, o); sim = makeFire(st); for (let i = 0; i < T_END / DT; i++) sim.step(DT); const r = res(); sim = s; Object.assign(st, b); DOORS.forEach((x, i) => { for (const k in x) if (!(k in d[i])) delete x[k]; Object.assign(x, d[i]); }); return r; },
    triSet(k) { tri.k = k; tri.t = 0; tri.drops = []; tri.flame = 1; tri.o2 = 21; }, escSet(o) { Object.assign(es, o); es.run = false; es.x = es.t = 0; },
    save() { return { st: { ...st }, sim, pers: { ...pers }, extFx, msg, tri: { ...tri, drops: [] }, es: { ...es }, d: DOORS.map(x => ({ ...x })), tx: $('kjEscOut').textContent }; },
    back(s) { Object.assign(st, s.st); sim = s.sim; pers = s.pers; extFx = s.extFx; msg = s.msg; Object.assign(tri, s.tri); Object.assign(es, s.es); DOORS.forEach((x, i) => Object.assign(x, s.d[i])); for (const [i, k] of [['kjDoor', 'door'], ['kjWin', 'window'], ['kjAlarm', 'alarm']]) $(i).checked = st[k]; $('kjEscOut').textContent = s.tx; lastKey = tlKey = ''; drawAll(true); } });
  Object.defineProperties(g, { sim: { get: () => sim }, pers: { get: () => pers }, extFx: { get: () => extFx }, uS: { get: () => pers.mode === 'esc' && st.run ? clamp(pers.u + tAcc / ESC_T, 0, 1) : pers.u } });""",
    text=[('<canvas id="kjTri" aria-label="ろうそくの火と、燃える物・酸素・熱の三角形。1つを取りのぞくと火が消えるようす"></canvas>', slot("tri", "ろうそくの火と、燃える物・酸素・熱の3本のぼうでできた三角形。1つを取りのぞくと火が消えるようす")),
          ('<canvas id="kjEsc" aria-label="煙がたまったろうかを、えらんだ姿勢で進むようす"></canvas>', slot("esc", "煙がたまった2階のろうかから、階段とげんかんを通って外へ、えらんだ姿勢で進むようす")),
          ('    </div>\n    <div class="kj-chips" id="kjOrigin"', '      <div class="kj-tl"><div class="kj-tb"><i id="tlN"></i><i id="tlG" hidden></i><div id="tlM"></div></div><div class="kj-tt" aria-hidden="true">' + "".join(f'<span style="left:{m*10}%"' + (' class="o"' if m % 2 else "") + f'>{m}分</span>' for m in range(11)) + '</div><p id="tlS"></p></div>\n    </div>\n    <div class="kj-chips" id="kjOrigin"'),
          ('<button class="btn btn-ghost" id="kjReset" type="button">↩ はじめにもどす</button>', '<button class="btn btn-ghost" id="kjReset" type="button">↩ はじめにもどす</button>\n      <button class="btn btn-ghost" id="kAuto" type="button">▶ 全部を通しで見る</button>'),
          ("画面の人は記号の絵です。" + SRC, "画面の人は、説明のための絵です。" + SRC[:-4] + "3Dの炎・煙の形や色、部屋の奥行きと家具はイメージで、炎の高さ・煙の下の高さ・温度・時間は、このページの計算に合わせて動きます。「煙：うすく」は、中のようすを見るための見せ方です。</p>"),
          ("道のり11mは設定（めやす）です。", "道のり11mは設定（めやす）です。「人の目線」では、えらんだ煙のこさ（減光係数）のとおりに、遠くの物が見えにくくなります。")],
    css="""#kj3{margin:0;padding:0!important}.cx-slot{position:relative;height:min(72vh,620px);padding:0!important;margin:0;border-radius:16px;overflow:hidden;background:#0a1020}#kj3 .cx-slot{border-radius:0}.cx-slot[data-m=tri]{height:min(62vh,480px)}.cx-slot[data-m=esc]{height:min(62vh,500px)}.cx-ph{position:absolute;inset:0;width:100%!important;height:100%!important;object-fit:cover;display:block}
.cx-slot>#view3d.kx-st:not(.og){position:absolute;inset:0;height:100%;width:100%;min-height:0;margin:0;box-shadow:none;border-radius:0}#view3d .cine-cv:focus-visible{box-shadow:inset 0 0 0 3px #fb923c}#view3d .cine-zoom{display:none}#view3d .kx-ic{right:14px;top:14px}#view3d #kHud b{font-size:19px}
.kj-tl{padding:26px 22px 12px;background:#0b1220;color:#cbd5e1}.kj-tb{position:relative;height:10px;border-radius:6px;background:#334155}.kj-tb>i{position:absolute;left:0;top:0;height:100%;border-radius:6px;background:linear-gradient(90deg,#fbbf24,#f97316)}#tlG{background:#4ade80;height:5px;top:auto;bottom:-3px;border-radius:3px}#tlG[hidden]{display:none}#tlM i{position:absolute;top:-4px;width:2px;height:18px;background:#fff;margin-left:-1px}#tlM b{position:absolute;left:50%;bottom:17px;transform:translateX(-50%);font-size:15px;line-height:1;font-style:normal}#tlM i[data-u="1"] b{margin-left:9px}.kj-tt{position:relative;height:18px;margin-top:8px;font-size:11.5px;font-weight:700;color:#94a3b8}.kj-tt span{position:absolute;transform:translateX(-50%);white-space:nowrap}#tlS{margin:6px 0 0;display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12.5px;font-weight:700;line-height:1.6;min-height:1.6em}#tlS b{color:#fff}#tlS .g{color:#86efac}
.kj-vw{display:flex;gap:8px;flex-wrap:wrap;justify-content:center}.kj-vw[hidden]{display:none}#view3d[data-auto="1"] .kj-vw{visibility:hidden}#view3d[data-auto="1"] #kPop{bottom:14px}
.kj-l span{text-align:center;width:max-content;display:block;white-space:pre-line;line-height:1.35;background:rgba(10,14,26,.74)!important;color:#fff;font-weight:800;font-size:12.5px;border-radius:12px;padding:.28em .75em}.kj-l[data-k=o] span{box-shadow:inset 0 -3px 0 #e2e8f0}.kj-l[data-k=w] span{box-shadow:inset 0 -3px 0 #facc15}.kj-l[data-k=d] span{box-shadow:inset 0 -3px 0 #f87171}.kj-l[data-k=f] span{background:rgba(153,27,27,.88)!important}.kj-l.say span{background:rgba(255,255,255,.96)!important;color:#1e293b;font-size:14px}.kj-l.say[data-k=sleep] span{background:none!important;color:#dbe7ff;-webkit-backdrop-filter:none!important;backdrop-filter:none!important;text-shadow:0 1px 5px #000}.kj-l.nb span{background:rgba(15,118,110,.95)!important}.kj-l.al span{background:rgba(200,24,24,.92)!important;font-size:13px}.kj-l.air span{color:#a5e0ff;font-size:12px}.kj-l.big span{font-size:15px;border-radius:99px;padding:.3em .95em}.kj-l.fu span{background:#9a4a12!important}.kj-l.ox span{background:#0e6f8c!important}.kj-l.he span{background:#c42a1a!important}.kj-l.big[data-k=x] span{opacity:.75}.kj-l.pl span{background:rgba(255,255,255,.86)!important;color:#334155;font-size:12px}.kj-l.ex span{background:#15803d!important}.kj-l.yl span{background:rgba(253,214,60,.96)!important;color:#422006}.kj-l.fc span{background:rgba(15,118,110,.94)!important}.kj-l.fc[data-k=x] span{background:rgba(185,28,28,.94)!important}
@media (min-width:641px){#view3d[data-mode=house] #kAct{max-width:calc(100% - 28px)}}
#view3d #kPop{text-wrap:balance;word-break:auto-phrase}@media (max-width:640px){#tlS{min-height:5.6em;align-content:flex-start}#view3d #kHud[data-lg="1"] div{padding:0 6px}#view3d #kHud[data-lg="1"] b{font-size:12.5px;letter-spacing:-.02em}.cx-slot{height:min(51vh,396px)}.cx-slot[data-m=tri]{height:min(54vh,390px)}.cx-slot[data-m=esc]{height:min(56vh,410px)}#view3d[data-mode=house][data-vh=all] .kj-l span{font-size:9.5px;padding:.16em .4em;border-radius:8px;line-height:1.25}#view3d[data-mode=house] .kj-vw .kx-tg{padding:3px}#view3d[data-mode=house] .kj-vw{gap:5px}#view3d[data-mode=house] .kj-vw button{min-height:36px}#view3d #kHud{left:8px;top:8px;padding:5px 2px 6px;border-radius:13px;max-width:calc(100% - 16px)}#view3d #kHud div{padding:0 8px;min-width:0}#view3d #kHud small{font-size:10.5px}#view3d #kHud b{font-size:14px}#view3d .kx-ic{right:8px;top:66px;flex-direction:column}.kj-vw{width:100%}.kj-vw .kx-tg{margin:0 auto;width:auto}.kj-l span{font-size:11px;padding:.22em .55em}.kj-l.say span{font-size:12.5px}.kj-l.big span{font-size:13px}.kj-tl{padding:24px 16px 10px}.kj-tt .o{display:none}#tlS{font-size:12px}#view3d #kPop{bottom:14px}#view3d #kPop b{font-size:15.5px}#view3d #kPop span{font-size:12.5px}}"""))
