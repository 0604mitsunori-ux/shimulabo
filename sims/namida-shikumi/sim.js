// なみだの量と、目のかわき（めやすの計算）。量はμL/分、時間は秒
export const KIND = { base: { n: 'いつものなみだ', q: 1.2, t: '目をうるおし、守る' }, onion: { n: '玉ねぎのなみだ', q: 300, t: 'しげきを洗い流す' }, emo: { n: '感動のなみだ', q: 200, t: 'なぜ出るのかは研究中' }, zero: { n: 'なみだゼロ', q: 0, t: 'もし、なみだが消えたら' } };
export const DAY = [.75, 1.1], BLINK = { rest: 17, read: 4.5, pc: 6 };      // 1日のなみだの重さg、1分のまばたき
export const POOL = 24, DROP = 18;                                       // あふれはじめる量・1つぶの量（μL、めやす）
export const TB = 9, TD = 26;                                            // まばたきから、かわきはじめるまで・かわききるまで（秒、めやす）
export const dryOf = (t, base = 0) => Math.min(1, Math.max(0, (t - TB * (1 - base)) / TD) + base);
export const drain = q => Math.min(q, 40);
export function run(kind, gap, T = 60) { const p = []; let base = 0, t = 0; const k = KIND[kind]; for (let s = 0; s <= T; s += .25) { t += .25; if (kind === 'zero') base = Math.min(.95, s / 45); if (t >= gap) t = 0; p.push([s, 100 * (1 - dryOf(kind === 'zero' ? t + 4 : k.q > 50 ? 0 : t, base))]); } return p; }
export const yearG = () => DAY.map(d => d * 365.25);
