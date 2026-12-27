// PKの計算（めやす）。長さは m、時間は秒（足がボールにふれた時を0とする）、速さは m/s
export const G = 9.81, D = 11, W = 7.32, H = 2.44, RB = .11, KD = .0106; // KD=空気抵抗（1mごとに速さが約1%へる）
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = x => { x = cl(x); return x * x * (3 - 2 * x); }; export { cl, sm };
export const KICK = { in: { n: 'インサイド（足の内側）', v: 82 }, st: { n: 'インステップ（足の甲）', v: 100 } };
// キーパーが動きだす時刻：平均はける0.22秒前（Hunter 2018）。「見てから」はけった瞬間
export const GK = { hit: { n: '早くとぶ・読みがあたる', s: -.22, side: 1 }, miss: { n: '早くとぶ・読みがはずれる', s: -.22, side: -1 }, late: { n: '見てからとぶ', s: 0, side: 1 } };
export const dist = (x, y) => Math.hypot(D, x, y - RB), tBall = (kmh, x = 0, y = RB) => (Math.exp(KD * dist(x, y)) - 1) / (KD * kmh / 3.6);
// ボールの場所（重さで落ちる分は、けり上げる角度で合わせる）
export function ball(kmh, x, y) { const T = tBall(kmh, x, y), v0 = kmh / 3.6, L = dist(x, y), vy = (y - RB + .5 * G * T * T) / T; return { T, ang: Math.atan2(vy, L / T) * 57.3, at(t) { const s = Math.log(1 + KD * v0 * t) / KD / L; return [x * s, Math.max(RB, RB + vy * t - .5 * G * t * t), D * s, s]; } }; }
// キーパーがとどくまでの時間：横のすみ 0.6秒・上のすみ 1.0秒（van der Kamp 2018）。間はなめらかにつないだ
export const reach = (x, y) => { const u = cl((Math.abs(x) - .4) / 2.9), h = sm((y - .5) / 1.7); return .14 + .46 * Math.pow(u, .85) + .40 * u * h + .10 * h * (1 - u); };
export const slack = (o, x = o.x, y = o.y) => { const g = GK[o.gk], t = tBall(o.v, x, y) - g.s; if (Math.abs(x) > .55 && g.side < 0) return -1; return t - reach(x, y); };
export const inGoal = (x, y) => Math.abs(x) < W / 2 - RB && y < H - RB;
export function plan(o) { const b = ball(o.v, o.x, o.y), g = GK[o.gk], sl = slack(o), ok = inGoal(o.x, o.y), post = !ok && Math.abs(o.x) < W / 2 + .23 && o.y < H + .23; return { b, T: b.T, s: g.s, side: g.side, need: reach(o.x, o.y), slack: sl, res: !ok ? (post ? 'post' : 'out') : sl > .02 ? 'save' : sl > -.03 ? 'tip' : 'goal' }; }
// 100本：ねらいのばらつき（強いほど大きい）と、キーパーの動きだし・読みをばらつかせる
export function many(o, n = 100, seed = 7) { let a = seed; const r = () => { a = (a * 16807) % 2147483647; return a / 2147483647; }, g = () => Math.sqrt(-2 * Math.log(r() + 1e-9)) * Math.cos(6.2832 * r()), sg = .22 + .3 * Math.pow(cl((o.v - 60) / 60, 0, 1.2), 1.6), L = [], c = { goal: 0, save: 0, miss: 0 }; for (let i = 0; i < n; i++) { const x = o.x + g() * sg, y = Math.max(RB, o.y + g() * sg * .75), v = o.v * (1 + g() * .05), late = r() < .66, s = late ? -.16 + .12 * r() : -.24 - .14 * r(), q = r(), side = q < .07 ? 0 : q < (late ? .72 : .55) ? 1 : -1; let k = 'goal'; if (!inGoal(x, y)) k = 'miss'; else { const m = tBall(v, x, y) - s - reach(x, y), mid = Math.abs(x) < .55; if (side === 0 ? mid : mid ? r() < .22 : side > 0 && m > 0 && r() < cl(m / .22) * (.42 + .42 * Math.exp(-(((y - 1.1) / .5) ** 2)))) k = 'save'; } c[k]++; L.push([x, y, k]); } return { L, c }; }
