// さくらさくら（日本古謡・むかしからの歌詞）。楽譜 → 声の動き（1秒に200こま）
import { VOW, mix } from './tract.js';
// [かな, 子音, 母音, [[音の高さ(MIDI・ラ=69), 拍], …]]
const A = 69, B = 71, C = 72, F = 65, E = 64, D = 60, Bl = 59;
export const NOTES = [
  ['さ', 's', 'a', [[A, 1]]], ['く', 'k', 'u', [[A, 1]]], ['ら', 'r', 'a', [[B, 2]], 1], ['さ', 's', 'a', [[A, 1]]], ['く', 'k', 'u', [[A, 1]]], ['ら', 'r', 'a', [[B, 2]], 1],
  ['や', 'y', 'a', [[A, 1]]], ['よ', 'y', 'o', [[B, 1]]], ['い', '', 'i', [[C, 1]]], ['の', 'n', 'o', [[B, 1]]], ['そ', 's', 'o', [[A, 1]]], ['ら', 'r', 'a', [[B, .5], [A, .5]]], ['は', 'w', 'a', [[F, 2]], 1],
  ['み', 'm', 'i', [[E, 1]]], ['わ', 'w', 'a', [[D, 1]]], ['た', 't', 'a', [[E, 1]]], ['す', 's', 'u', [[F, 1]]], ['か', 'k', 'a', [[E, 1]]], ['ぎ', 'g', 'i', [[E, .5], [D, .5]]], ['り', 'r', 'i', [[Bl, 2]], 1],
  ['か', 'k', 'a', [[A, 1]]], ['す', 's', 'u', [[B, 1]]], ['み', 'm', 'i', [[C, 1]]], ['か', 'k', 'a', [[B, 1]]], ['く', 'k', 'u', [[A, 1]]], ['も', 'm', 'o', [[B, .5], [A, .5]]], ['か', 'k', 'a', [[F, 2]], 1],
  ['に', 'n', 'i', [[E, 1]]], ['お', '', 'o', [[D, 1]]], ['い', '', 'i', [[E, 1]]], ['ぞ', 'z', 'o', [[F, 1]]], ['い', '', 'i', [[E, 1]]], ['ず', 'z', 'u', [[E, .5], [D, .5]]], ['る', 'r', 'u', [[Bl, 2]], 1],
  ['い', '', 'i', [[A, 1]]], ['ざ', 'z', 'a', [[A, 1]]], ['や', 'y', 'a', [[B, 2]], 1], ['い', '', 'i', [[A, 1]]], ['ざ', 'z', 'a', [[A, 1]]], ['や', 'y', 'a', [[B, 2]], 1],
  ['み', 'm', 'i', [[E, 1]]], ['に', 'n', 'i', [[F, 1]]], ['ゆ', 'y', 'u', [[B, .5], [A, .5]]], ['か', 'k', 'a', [[F, 1]]], ['ん', 'N', 'n', [[E, 3]], 1],
];
export const LINES = [[0, 6, 'さくら さくら'], [6, 13, 'やよいの そらは'], [13, 20, 'みわたす かぎり'], [20, 27, 'かすみか くもか'], [27, 34, 'においぞ いずる'], [34, 40, 'いざや いざや'], [40, 45, 'みに ゆかん']];
const CON = { s: { d: .115, fr: .9, fx: .9, kx: .895, kk: .86, uv: 1 }, z: { d: .085, fr: .42, fx: .9, kx: .895, kk: .8, v: .45 }, k: { d: .075, kx: .62, kk: 1, uv: 1, bu: .5 }, g: { d: .055, kx: .66, kk: 1, v: .35, bu: .15 }, t: { d: .075, kx: .885, kk: 1, uv: 1, bu: .5 }, r: { d: .038, kx: .85, kk: .97, v: .6 }, n: { d: .085, kx: .885, kk: 1, v: .75, vel: .6 }, m: { d: .09, kx: .985, kk: 1, v: .75, vel: .6 }, y: { d: .13, gl: 'i' }, w: { d: .11, gl: 'u' }, N: { d: .1, kx: .64, kk: 1, v: .8, vel: .8, hold: 1 }, '': { d: .06 } };
const hz = m => 440 * Math.pow(2, (m - 69) / 12), ss = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export function build({ base = -5, bpm = 84, rate = 200 } = {}) {
  const bt = 60 / bpm, ev = []; let t = .55; for (const [k, c, v, ns, br] of NOTES) { const len = ns.reduce((a, n) => a + n[1], 0) * bt; let u = t; ev.push({ k, c, v, t0: t, t1: t + len, br, ns: ns.map(n => { const r = [u, hz(n[0] + base), n[0] + base]; u += n[1] * bt; return r; }) }); t += len; }
  const n = Math.ceil((t + .7) * rate), ch = 14, d = new Float32Array(n * ch), idx = new Int16Array(n).fill(-1); let f = ev[0].ns[0][1]; let e = 0;
  for (let i = 0; i < n; i++) {
    const s = i / rate; while (e < ev.length - 1 && s >= ev[e + 1].t0) e++; const E = ev[e], X = ev[e + 1], q = CON[E.c], xd = X ? CON[X.c].d : .1; let nt = E.ns[0]; for (const m of E.ns) if (s >= m[0] - .03) nt = m; if (X && s > X.t0 - .03) nt = X.ns[0]; f += (nt[1] - f) * .16;
    const a0 = E.t0 - q.d, on = ss(E.t0 - .015, E.t0 + .05, s), end = E.t1 - (E.br ? .2 : 0); let amp = .72 + .12 * Math.sin(Math.PI * Math.min(1, (s - E.t0) / (E.t1 - E.t0))), asp = 0, fr = 0, fx = .9, kx = .6, kk = 0, vel = 0; if (E.br) amp *= 1 - ss(end - .12, end + .03, s); if (!e && s < E.t0) amp *= ss(E.t0 - .02, E.t0, s);
    // 子音：つぎの音のはじまる前に入れる
    const co = (Q, z, ampB) => { if (!Q || s < z - Q.d - .03 || s > z + .07) return; const g = ss(z - Q.d - .03, z - Q.d + .012, s) * (1 - ss(z - .012, z + .022, s)); if (Q.kk) { kk = Math.max(kk, Q.kk * g); kx = Q.kx; } if (Q.fr) { fr = Q.fr * g; fx = Q.fx; } if (Q.uv) ampB(1 - ss(z - Q.d - .02, z - Q.d + .02, s) * (1 - ss(z + .004, z + .03, s))); else if (Q.v) ampB(1 - (1 - Q.v) * g); if (Q.vel) vel = Q.vel * g; if (Q.bu && s > z - .008 && s < z + .03) { asp = Q.bu * (1 - Math.abs(s - z - .01) / .025); fr = Math.max(fr, Q.bu * .5 * (1 - Math.abs(s - z) / .02)); fx = Math.min(.95, Q.kx + .03); } };
    if (s < E.t0 + .1 && e === 0) co(q, E.t0, k => amp *= k); else if (s < E.t0 + .1) co(q, E.t0, k => amp *= k); if (X) co(CON[X.c], X.t0, k => amp *= k); if (q.hold && s > E.t0) { kk = 1 - ss(end, end + .1, s); kx = q.kx; vel = q.vel; amp *= .8; }
    let p = VOW[E.v]; if (X) { const G = CON[X.c].gl, tg = G ? VOW[G] : VOW[X.v], z = X.t0; p = mix(p, tg, ss(z - xd - .09, z - (G ? xd * .45 : 0) + .01, s) * (G ? .92 : .8)); } if (e > 0 || q.gl) { const from = q.gl ? VOW[q.gl] : e > 0 ? mix(VOW[ev[e - 1].v], VOW[E.v], .8) : VOW[E.v], k = ss(E.t0 - (q.gl ? q.d * .45 : 0), E.t0 + (q.gl ? .11 : .06), s); if (s < E.t0 + .12 && (!X || s < X.t0 - xd - .09)) p = mix(q.gl ? mix(VOW[E.v], from, .92) : from, VOW[E.v], k); }
    const o = i * ch; d[o] = f; d[o + 1] = Math.max(0, amp * (s > t ? 0 : 1) * (e === 0 ? on || 0 : 1)); d[o + 2] = asp; d[o + 3] = fr; d[o + 4] = fx; d[o + 5] = kx; d[o + 6] = kk; d[o + 7] = vel; for (let j = 0; j < 6; j++) d[o + 8 + j] = p[j]; idx[i] = s >= E.t0 - .04 && s < E.t1 ? e : -1;
  }
  return { d, n, ch, rate, ev, idx, dur: n / rate };
}
