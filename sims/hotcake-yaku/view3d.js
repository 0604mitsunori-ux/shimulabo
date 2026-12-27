// ホットケーキを焼く 3D：焼く計算（model.js）の数字を、台所の3Dにうつす
import { THREE, Cine, V3, clamp, lerp, damp, ease, smooth } from '../../assets/cine/core.js';
import { Snd } from '../../assets/cine/sound.js';
import { tour, qs } from '../../assets/cine/kit.js';
import { g as G } from './model.js';
import { Cake, U } from './cake.js';
import { kitchen, POS, PANY } from './kitchen.js';
const PI = Math.PI; export const S = { auto: false, cut: false }, hooks = {}, set = {}; export let c, snd; let K, ck, ph = '', cutK = 0, heatK = 0, syT = 0, tapT = 0, og = qs.get('og'), sh = 0, lastMix = 0, resT = 0;
const CAM = { mix: { tgt: [-7.2, 1.0, .3], dist: 9.2, th: .34, ph: .72 }, pan: { tgt: [.15, 1.0, 0], dist: 8.6, th: .30, ph: .62 }, bub: { tgt: [0, 1.1, 0], dist: 6.2, th: .24, ph: .86 }, heat: { tgt: [.1, .74, 0], dist: 8.6, th: .22, ph: .17 }, cut: { tgt: [0, 1.16, 0], dist: 5.2, th: .0, ph: .38 }, dish: { tgt: [7.4, .5, .4], dist: 7.0, th: .30, ph: .46 } };
export async function boot() {
  const L = p => hooks.load?.(p), nx = () => new Promise(r => setTimeout(r, 0)); c = new Cine(document.getElementById('view3d'), { fov: 34, look: { lift: [.006, .004, .002], gain: [1.03, 1, .95], sat: 1.10, con: .10, vig: .20 }, bloom: .35, threshold: 1.25, near: .2, far: 80, ao: .75, aoR: .5, aoFar: 40, dof: .85, minDist: 3.6, maxDist: 15, minPh: .12, maxPh: 1.35, wide: 1.45, squeeze: .8, shadow: 2048, grain: .010 }); L(.2); await nx(); K = kitchen(c); L(.7); await nx(); ck = new Cake(); c.scene.add(ck.root); L(.9); await nx();
  snd = new Snd(document.getElementById('kSnd')); snd.bed('siz', { f: 5200, q: .5, v: 0, lfo: 5 }); snd.bed('gas', { f: 240, q: .6, v: 0, lfo: 3 });
  const cv = c.canvas; let pd = null; cv.addEventListener('pointerdown', e => pd = [e.clientX, e.clientY, performance.now()]); cv.addEventListener('pointerup', e => { if (!pd) return; const m = Math.hypot(e.clientX - pd[0], e.clientY - pd[1]), dt = performance.now() - pd[2]; pd = null; if (m > 9 || dt > 500 || S.auto) return; const p = G.st.phase; if (p === 'mix') G.stir(1); else if (p === 'side1') G.act(); });
  if (og) { G.st.mix = 30; G.st.phase = 'heat'; G.act(); G.st.an = null; const st = G.st; st.temp = 160; for (let i = 0; i < 720; i++) G.step(st.S, 160); G.flip(st.S); st.phase = 'side2'; for (let i = 0; i < 480; i++) G.step(st.S, 160); G.finish(st.S); st.res = G.result(st.S); st.res.temp = 160; st.phase = 'result'; st.speed = 0; syT = 9; }
  cam(true); if (og) c.view({ tgt: [7.3, .62, .5], dist: 6.4, th: .42, ph: .40, fov: 36 }, { snap: true }); c.on(tick); window.V = { S, c, G, K, ck, U, auto: start, halt, set, get ph() { return ph; } }; c.start(); L(1);
}
const key = () => { const p = G.st.phase; return p === 'mix' ? 'mix' : p === 'result' ? 'dish' : p === 'heat' ? 'heat' : S.cut && G.st.S ? 'cut' : p === 'side1' && G.st.S.bub > .08 && !G.st.an ? 'bub' : 'pan'; }; let ck0 = '';
function cam(snap) { const k = key(); if (k === ck0 && !snap) return; ck0 = k; if (og && !snap) return; c.view(CAM[k], snap ? { snap: true } : { k: k === 'bub' ? 1.4 : 2.2 }); }
const cakeH = s => s.h * .2;
function tick(dt, t) {
  const st = G.st, s = st.S, an = st.an; K.t.value = t % 1000; U.t.value = t % 500; cam();
  if (st.phase !== ph) { const o = ph; ph = st.phase; if (ph === 'result') { resT = 0; syT = 0; snd.good(); const r = st.res; hooks.say?.(`${r.total}点（${r.rank}）`, `厚さ ${r.h.toFixed(1)}cm・おもては${r.name1}・火の通り ${Math.round(r.done * 100)}%`, 6); } if (ph === 'side1') { snd.hit({ f: 3000, dur: .9, v: .35, q: .4 }); } if (ph === 'side2' && o === 'side1') snd.whoosh(.25); if (!S.auto) { if (ph === 'heat') hooks.say?.('火の強さを決めて、生地を流そう', '下の「フライパンの温度」で変えられます', 6); if (ph === 'side1') hooks.say?.('表面の泡を、よく見よう', '泡がプツプツ出て、穴がひらいたら、ひっくり返す合図', 6); if (ph === 'side2') hooks.say?.('うらも焼こう', '「切って見る」で、中まで火が通ったか分かります', 6); if (ph === 'mix') hooks.say?.('ボウルをタップして、まぜよう', '1タップで1回。めやすは30回', 6); } hooks.mode?.(); }
  if (st.mix !== lastMix) { if (st.mix > lastMix) snd.hit({ f: 700, to: 380, dur: .16, v: .14, q: 1.2 }); lastMix = st.mix; hooks.mode?.(); }
  // ボウル
  K.mix.value = damp(K.mix.value, st.mix, 6, dt); K.sw.value = st.swirl; { const a = st.swirl, w = K.whisk, mv = Math.abs(st.swirlT - st.swirl), k = clamp(mv * 3); w.position.set(Math.cos(a) * .82, .55 + .02 * Math.sin(a * 2), -Math.sin(a) * .82); w.rotation.set(.34 * Math.sin(a) + .10, 0, -.42 * Math.cos(a) - .12); }
  // 火・フライパン
  const hot = st.phase === 'heat' || st.phase === 'side1' || st.phase === 'side2', f = hot ? clamp((st.temp - 100) / 140) : 0; K.fire.value = damp(K.fire.value, f, 5, dt); if (!hot && K.fire.value < .02) K.fire.value = 0; K.oil.value = damp(K.oil.value, hot ? 1 : .25, 2, dt); snd.vol('gas', hot ? .05 + .10 * f : 0); snd.vol('siz', s && hot && !an ? .02 + .10 * clamp((s.c[0].T - 60) / 100) : 0);
  // 生地
  ck.root.visible = !!s; cutK = damp(cutK, S.cut || st.phase === 'result' ? 1 : 0, 6, dt); heatK = damp(heatK, st.heat ? 1 : 0, 6, dt); K.ladle.visible = K.stream.visible = K.turner.visible = false; K.butter.visible = false; let grow = 1, lift = 0, rot = 0;
  if (s) {
    const fl = s.phase >= 2, A = s.c.find(x => x.first), B = s.c.find(x => !x.first), T = U.T.value, Tm = U.Tm.value; for (let i = 0; i < 12; i++) { const j = fl ? 11 - i : i; T[i] = s.T[j]; Tm[i] = s.Tm[j]; }
    U.bA.value = A.B; U.bB.value = B.B; U.wet.value = fl ? Math.max(0, 1 - s.t2 / 12) * (1 - clamp(B.d)) : 1 - .75 * smooth(.3, 1, s.c[1].d); U.bub.value = fl ? s.bubFlip : s.bub; U.esc.value = fl ? Math.max(.6, s.esc) : Math.max(s.esc, smooth(.5, 1, s.bub) * .55); U.hole.value = fl ? s.bubFlip : 0; U.lump.value = clamp((26 - s.mix) / 26); U.heat.value = heatK;
    const res = st.phase === 'result', P = res ? POS.dish : POS.pan; rot = fl ? PI : 0;
    if (an) { const p = an.t / an.dur; if (an.type === 'pour') { grow = ease.out(clamp((p - .12) / .88)) * .93 + .07; const L = K.ladle; L.visible = true; L.position.set(.15 + 1.2 * smooth(.75, 1, p), PANY + 1.7 + 2.2 * smooth(.78, 1, p), 0); L.rotation.set(0, -.5, lerp(-.10, .95, smooth(.0, .25, p)) - .8 * smooth(.75, 1, p)); K.lb.visible = p < .55; if (p > .10 && p < .86) { K.stream.visible = true; const w = 1 - .75 * smooth(.6, .86, p); K.stream.position.set(-.42, PANY + 1.72, .02); K.stream.scale.set(w, 1.62, w); } if (p < .1) ck.root.visible = false; }
      if (an.type === 'flip') { const q = clamp((p - .28) / .62), T0 = K.turner; lift = Math.sin(PI * q) * 1.55; rot = PI * ease.io(q); T0.visible = true; const x = lerp(4.6, .35, smooth(0, .28, p)); T0.position.set(x + 2.4 * smooth(.70, 1, p), PANY + .05 + lift * .62 * (1 - smooth(.55, .9, p)) + .2 * smooth(.7, 1, p), .1); T0.rotation.set(0, -.12, .9 * smooth(.3, .6, p) * (1 - smooth(.75, 1, p))); } if (an.type === 'plate') { const q = ease.io(p); lift = Math.sin(PI * q) * 1.4; ck.root.position.x = lerp(0, POS.dish.x, q); } }
    const H = cakeH(s), R = 1.34 * grow * (1 + .10 * (1 - clamp((H - .2) / .2))); if (an?.type === 'pour') { ck.cut(0, 0); ck.size(R, Math.max(.05, H * (.35 + .65 * grow))); } else { if (res) ck.cut(-.95, .42 * smooth(1.2, 2.2, resT), .55 * smooth(1.6, 2.6, resT)); else ck.cut(-PI / 2, cutK > .02 ? PI / 2 * cutK : 0); ck.size(R, H); }
    if (st.early || s.early) U.sz.value.y = H; const by = (res ? .15 : PANY + .005) + lift, hh = H / 2; ck.root.position.set(an?.type === 'plate' ? ck.root.position.x : P.x, by + hh, an?.type === 'plate' ? lerp(0, POS.dish.z, ease.io(an.t / an.dur)) : P.z); ck.sp.position.y = -hh; ck.root.rotation.z = rot; if (res) { resT += dt; }
    // 皿の上：バターとシロップ
    if (res && !an) { syT += dt; const k = smooth(1.0, 3.4, syT); U.syr.value = k * lerp(.5, .92, smooth(.10, .32, A.B)); U.drp.value = smooth(2.4, 4.6, syT); K.pk.value = smooth(3.4, 6, syT); const b = K.butter, d = smooth(0, .5, syT), m = smooth(2, 14, syT); b.visible = true; b.position.set(P.x - .22, .15 + H * 1.09 + .07 * (1 - m * .5) + (1 - d) * 1.2, P.z - .30); b.rotation.y = .5; b.scale.set(1 + .12 * m, 1 - .35 * m, 1 + .12 * m); } else { U.syr.value = U.drp.value = K.pk.value = 0; }
    K.steam.position.set(P.x, by, P.z);
  } else { K.steam.position.set(0, PANY, 0); K.pk.value = 0; }
  K.pool.visible = K.pk.value > .01; K.stm.value = damp(K.stm.value, s && !an ? (st.phase === 'result' ? .75 : clamp((s.c[0].T - 60) / 90, 0, .7)) : 0, 2, dt); hooks.data?.();
}
let stirId = 0; const stirs = (n, gap) => { let i = 0; clearInterval(stirId); stirId = setInterval(() => { if (!S.auto || i++ >= n) { clearInterval(stirId); return; } G.stir(1); }, gap); };
const TR = tour(S, hooks, [
  { s: 4.2, a: '① まぜる', b: '30回まで。ダマが少し残るくらいで、やめる', f: () => { G.reset(); S.cut = false; G.st.heat = false; G.st.temp = G.C.TSTD; G.st.speed = 12; stirs(30, 125); } },
  { s: 2.4, a: '② 160℃にする', b: '弱めの中火。青い火が、フライパンの底をあたためる', f: () => { if (G.st.mix < 30) G.stir(30 - G.st.mix); G.act(); } },
  { s: 3.4, a: '③ 生地を流す', b: '高い所から落とすと、まるく広がる', f: () => G.act() },
  { s: 7.4, a: '④ 半分に切って、中を見ると…', b: '熱は下から。かたまった所が、だんだん上にふえていく', f: () => { S.cut = true; } },
  { s: 9.4, a: '⑤ 泡がプツプツ', b: '穴がひらいてきたら、ひっくり返す合図', f: () => { S.cut = false; G.st.demo = true; } },
  { s: 5.2, a: '⑥ うらを焼く', b: '色で見ると、赤い所ほど熱い。中まで火を通す', f: () => { S.cut = true; G.st.heat = true; } },
  { s: 4.6, a: '⑦ うらを焼く', b: 'おもては、もう、きつね色', f: () => { S.cut = false; G.st.heat = false; } },
  { s: 8.5, a: '', b: '', f: () => { if (G.st.phase === 'side2') G.act(); } },
], () => { G.st.demo = false; hooks.mode?.(); });
export const start = () => TR.start(); export { start as auto }; export const halt = () => { if (TR.stop()) { clearInterval(stirId); G.st.demo = false; hooks.mark?.(); hooks.mode?.(); } };
export const go = { kGo: () => G.act(), kStir: () => G.stir(5), kCut: () => { S.cut = !S.cut; hooks.mode?.(); }, kHeat: () => { G.st.heat = !G.st.heat; const o = document.getElementById('oHeat'); if (o) o.checked = G.st.heat; hooks.mode?.(); } };
