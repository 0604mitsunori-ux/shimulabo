// かべの選手たち（けるひと・キーパーは PK のページと同じ動きを使う）
import { V3, clamp, lerp } from '../../assets/cine/core.js';
import { person, handQ, Q } from '../../assets/cine/figure.js';
import { jumpH } from './sim.js';
const sm = x => { x = clamp(x); return x * x * (3 - 2 * x); }, SK = [0xe6b592, 0xc98f66, 0xf0c5a0, 0x8a5a3c, 0xdba781], HR = [0x17110e, 0x2b1d16, 0x5b3a22, 0x15151a, 0x3f2a1c];
export function defenders(n, like) {
  const L = Array.from({ length: n }, (_, i) => { const F = person({ h: [1.80, 1.84, 1.78, 1.83, 1.79][i], build: .62, like, skin: SK[i], hair: { style: 'short', color: HR[i] }, wear: [{ part: 'shirt', color: 0x2a57d8, drape: .75, hem: .915 }, { part: 'shorts', color: 0x14245c }, { part: 'socks', color: 0x2a57d8 }], shoe: { color: [0xf2f2f0, 0x1c1f28, 0xffc83a, 0x35d0c0, 0xf2f2f0][i], accent: 0x2a57d8, sole: 0xf2f2f0 }, grips: ['relax', 'relax'] }); F.ph = i * 1.7; return F; }), P = { p: [0, 0, 0], hips: [0, 0, 0], spine: [0, 0, 0], chest: [0, 0, 0], neck: [0, 0, 0], head: [0, 0, 0] };
  // t=けってからの秒、jump=ジャンプするか、hit={i,t} 当たった人、look=ボールの方
  L.at = (t, now, jump, hit) => { L.forEach((F, i) => { if (!F.root.visible) return; const S = F.S, j = jump && t > 0 ? jumpH(t) : 0, pre = jump ? sm((t + .22) / .2) * (t < .08 ? 1 : Math.max(0, 1 - (t - .08) * 9)) : 0, fl = t > 0 && !jump ? sm(t / .16) * (1 - sm((t - .9) / .5)) : 0, land = jump && t > .67 ? Math.exp(-(t - .67) * 7) * sm((t - .67) / .05) : 0, hk = hit && hit.i === i ? sm((t - hit.t) / .07) * Math.exp(-Math.max(0, t - hit.t - .1) * 1.6) : 0, b = Math.sin(now * 1.6 + F.ph), y = (.945 - .10 * pre - .11 * land - .02 * fl) * S + j + b * .003, tuck = j > .02 ? .16 : 0;
    P.p = [b * .008, y, -.05 * hk - .02 * pre]; P.hips = [.05 + .32 * pre + .22 * land - .12 * hk, 0, b * .008]; P.spine = [.04 + .10 * pre + .05 * fl, 0, 0]; P.chest = [.02 - .22 * hk, F.look || 0, 0]; P.neck = [-.04 - .1 * hk, 0, 0]; P.head = [.02 + .16 * fl - .20 * pre - (j > .1 ? .10 : 0) - .4 * hk, Math.sin(now * .5 + F.ph) * .10 * (t < 0 ? 1 : 0) + fl * (i % 2 ? .3 : -.24), 0];
    for (const [k, s] of [['l', 1], ['r', -1]]) { P['f' + k] = { t: [s * (.125 + .02 * pre), .085 * S + j + tuck * .55, -.02 - tuck * .9], pole: [s * .12, 0, 1], q: Q(tuck * 4.4, s * .16, 0) }; P['toe' + k.toUpperCase()] = [0, 0, 0]; const up = j > .02 ? sm(j / .25) : 0, hx = lerp(s * .055, s * .20, up * .5), hy = lerp(.80, .92, up) * S + (y - .945 * S) + .06 * fl, hz = .205 + .03 * fl; P['h' + k] = { t: [hx + P.p[0], hy, hz], pole: [s * .9, -.2, -.5], q: handQ(F.R, s, [-s * .75, -.75, .05], [0, .1, -1]) }; } F.pose(P); }); };
  return L;
}
void V3;
