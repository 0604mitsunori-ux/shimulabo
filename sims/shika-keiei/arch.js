// しるし2つ：レントゲンの札（医院の歯の虫歯が、残り月数で深くなる）と、街の歯ならび（まわりの医院が1本ずつの歯。閉まると抜ける）
import * as V from './rivals.js'; import { esc, n0 } from './u.js';
export const SHINDAN = ['健全', 'C1', 'C2', 'C3', 'C4'];
/* 残り月数 → 診断 */
export const stageOf = (S, r) => S.over ? (S.over.why === 'end' ? 0 : 5) : S.cash < 0 ? 4 : r == null ? 1 : r > 36 ? 0 : r > 18 ? 1 : r > 9 ? 2 : r > 4 ? 3 : 4;

/* 正面から見た歯の印（一覧に使う） */
const CROWN = 'M9 6c4-4 9-1 13-1s9-3 13 1c5 5 4 13 2 19H7C5 19 4 11 9 6z', ROOT = 'M7 25h30c-1 7-3 19-7 19s-4-10-8-10-4 10-8 10S8 32 7 25z';
export function tooth(st, c = '') {
  const no = st === 5, hole = ['', '<circle cx="29" cy="9" r="2.6"/>', '<path d="M24 5.5c2-1.500 8-2 11 .8 2 2.500 2 6 0 8-4 1-10-3-11-8.800z"/>', '<path d="M18 5c5 1 12-3 17 1.500 3 5 3 9 1 13-6 1-17-6-18-14.500z"/>', '<path d="M7 24C5 17 6 13 9 11c5 6 8 1 13 6 4-5 9-1 14 1 1 2 1 4 1 6z" opacity=".95"/>'][st] || '';
  return `<svg class="th ${c}" viewBox="0 0 44 48" role="img" aria-label="${no ? '閉院' : SHINDAN[st]}">${no ? `<path d="${ROOT}${CROWN}" fill="none" stroke="#8aa39d" stroke-width="1.600" stroke-dasharray="3 3"/>` : `<path d="${ROOT}" fill="${st > 2 ? '#d9cfae' : '#efe6c8'}" stroke="#14262b" stroke-width="1.600"/><path d="${CROWN}" fill="${st === 4 ? '#e9e2cb' : '#fff'}" stroke="#14262b" stroke-width="1.600" stroke-linejoin="round"/><g fill="#33231c">${hole}</g>`}</svg>`;
}

/* レントゲンの札 */
const MOL = 'M46 66c-8-26 4-46 22-44 8 1 11 6 18 6s10-6 19-6c18 0 28 20 21 44-2 8-3 12-4 20H52c-1-8-3-13-6-20z', MR = 'M52 86h70c0 22-4 62-15 74-7 6-11-6-13-22-1-12-3-24-8-24s-7 12-8 24c-2 16-6 28-13 22C54 148 52 108 52 86z', PU = 'M70 62c4-5 9 2 16 2s13-7 17-2c3 5 0 14 0 22 3 20 4 44 1 62-3-14-4-34-9-46-3-6-15-6-18 0-5 12-6 32-9 46-3-18-2-42 1-62 0-8-2-17 1-22z';
export function xray(st, o = {}) {
  const k = [0, .3, .62, .98, 1.5, 1.5][st];
  return `<svg class="xr s${st}" viewBox="0 0 172 178" aria-hidden="true"><defs>
<radialGradient id="xb" cx=".5" cy=".42" r=".75"><stop offset="0" stop-color="#24404b"/><stop offset=".7" stop-color="#10222b"/><stop offset="1" stop-color="#071016"/></radialGradient>
<linearGradient id="xe" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4fdff"/><stop offset=".5" stop-color="#c3dce2"/><stop offset="1" stop-color="#8db0ba"/></linearGradient>
<linearGradient id="xo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9dbdc6"/><stop offset=".75" stop-color="#5f8490"/><stop offset="1" stop-color="#36535f"/></linearGradient>
<filter id="xf" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="1"/></filter><filter id="xg" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2.600"/></filter>
<filter id="xn" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".16 .1" numOctaves="3" seed="4"/><feColorMatrix values="0 0 0 0 .62  0 0 0 0 .78  0 0 0 0 .84  0 0 0 .9 -.32"/></filter>
<mask id="xm" maskUnits="userSpaceOnUse" x="-40" y="0" width="260" height="180"><rect x="-40" width="260" height="180" fill="#fff"/><g filter="url(#xg)"><path class="hole" style="--k:${k}" d="M104 14c14-2 30 8 31 26 1 14-9 22-19 20-13-2-16-12-23-22-5-9 0-22 11-24z" fill="#000"/></g></mask></defs>
<rect width="172" height="178" fill="url(#xb)"/><rect y="92" width="172" height="86" filter="url(#xn)" opacity=".55"/>
<g filter="url(#xf)"><g opacity=".8"><g transform="translate(-86 6)"><path d="${MR}" fill="url(#xo)"/><path d="${MOL}" fill="url(#xe)"/><path d="${PU}" fill="#22404b" opacity=".75"/></g><g transform="translate(86 4)"><path d="${MR}" fill="url(#xo)"/><path d="${MOL}" fill="url(#xe)"/><path d="${PU}" fill="#22404b" opacity=".75"/></g></g>
<g mask="url(#xm)"><path d="${MR}" fill="url(#xo)"/><path d="${MOL}" fill="url(#xe)"/><path d="M60 76c-8-20-2-38 10-38 7 0 9 5 16 5s10-5 17-5c12 0 18 18 11 38z" fill="#8fb2bc" opacity=".7"/></g><path class="pulp" d="${PU}" fill="#1b3742"/></g>
<path d="M0 104c14-8 26-8 40-4 6 2 10 2 14 0M118 100c6 3 12 3 18-1 12-6 24-5 36 2" fill="none" stroke="#a9c8d0" stroke-width="2" opacity=".5" filter="url(#xf)"/>${o.r ? '' : ''}</svg>`;
}

/* 街の歯ならび（かみ合わせの面から見た図）。0＝あなた（まんなかの前歯）、近い順に左右へ */
const TW = [27, 24, 25, 24, 24, 34, 33, 28], TD = [15, 15, 21, 27, 28, 33, 31, 27];
const shape = (t, w, d) => { const a = w / 2, b = d / 2; return t < 2 ? `M${-a} ${b * .5}C${-a} ${-b} ${-a * .5} ${-b} 0 ${-b}S${a} ${-b} ${a} ${b * .5}C${a * .6} ${b * 1.1} ${-a * .6} ${b * 1.1} ${-a} ${b * .5}z` : t === 2 ? `M${-a} 0C${-a * .8} ${-b * .8} ${-a * .3} ${-b} 0 ${-b}S${a * .8} ${-b * .8} ${a} 0C${a * .8} ${b * .7} ${a * .3} ${b} 0 ${b}S${-a * .8} ${b * .7} ${-a} 0z` : t < 5 ? `M${-a} 0C${-a} ${-b * .75} ${-a * .5} ${-b} 0 ${-b}S${a} ${-b * .75} ${a} 0 ${a * .5} ${b} 0 ${b} ${-a} ${b * .75} ${-a} 0z` : `M${-a} ${-b * .3}C${-a} ${-b} ${-a * .6} ${-b} ${-a * .2} ${-b * .94}S${a * .4} ${-b} ${a * .7} ${-b * .92} ${a} ${-b * .4} ${a * .95} ${b * .3} ${a * .6} ${b} ${a * .1} ${b * .94} ${-a * .6} ${b} ${-a * .9} ${b * .7} ${-a} ${b * .1} ${-a} ${-b * .3}z`; };
const groove = (t, w, d) => { const a = w / 2, b = d / 2; return t < 2 ? `M${-a * .7} ${b * .35}Q0 ${b * .62} ${a * .7} ${b * .35}` : t === 2 ? `M0 ${-b * .5}V${b * .4}` : t < 5 ? `M${-a * .5} 0H${a * .5}M${-a * .5} ${-b * .2}V${b * .2}M${a * .5} ${-b * .2}V${b * .2}` : `M${-a * .6} 0C${-a * .2} ${-b * .15} ${a * .2} ${b * .15} ${a * .6} 0M0 ${-b * .6}C${a * .1} ${-b * .2} ${-a * .1} ${b * .2} 0 ${b * .6}`; };
const hole = (st, w, d) => { const a = w / 2, b = d / 2; return st === 1 ? `<circle cx="${a * .25}" cy="${b * .1}" r="${Math.min(a, b) * .2}"/>` : st === 2 ? `<path d="M${-a * .1} ${-b * .35}q${a * .6} ${-b * .1} ${a * .5} ${b * .5}t${-a * .7} ${b * .1}z"/>` : st === 3 ? `<path d="M${-a * .5} ${-b * .45}q${a * .9} ${-b * .4} ${a * 1.15} ${b * .4}t${-a * .9} ${b * .55}t${-a * .4} ${-b * .5}z"/>` : `<path d="M${-a * .78} ${-b * .55}q${a * 1.3} ${-b * .5} ${a * 1.55} ${b * .45}t${-a * 1.1} ${b * .85}t${-a * .5} ${-b * .7}z"/>`; };
function track() { // 半円よりすこし細長いアーチを、弧の長さで引けるようにする
  const P = [[0, 0]]; let L = [0], x0 = 0, y0 = 0; for (let i = 1; i <= 300; i++) { const t = i / 300 * 1.72, x = 116 * Math.sin(Math.min(t, 1.62)) + (t > 1.62 ? 2 : 0), y = 150 * (1 - Math.cos(Math.min(t, 1.62))) + (t > 1.62 ? (t - 1.62) * 320 : 0); L.push(L[i - 1] + Math.hypot(x - x0, y - y0)); P.push([x, y]); x0 = x; y0 = y; }
  return s => { let i = L.findIndex(v => v >= s); if (i < 1) i = s <= 0 ? 1 : 300; const k = (s - L[i - 1]) / Math.max(1e-6, L[i] - L[i - 1]), a = P[i - 1], b = P[i]; return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, Math.atan2(b[1] - a[1], b[0] - a[0])]; };
}
const at = track(), POS = (() => { const o = [[0, 0, 0, 0]]; for (const sd of [1, -1]) { let s = TW[0] / 2; for (let i = 1; i < 8; i++) { const [x, y, r] = at(s + TW[i] / 2 + 1.5); s += TW[i] + 1.5; o[i * 2 - (sd > 0 ? 1 : 0)] = [x * sd, y, r * sd, i]; } } return o; })();
export const alive = S => V.open(S).length + (S.over && S.over.why !== 'end' ? 0 : 1);
/* 表に出す医院（14軒まで。あふれたら、先に閉まった医院から外す） */
export function slots(S) { const L = S.rv.slice(), dead = L.filter(r => r.st === 'closed').sort((a, b) => a.cl - b.cl); while (L.length > 14 && dead.length) L.splice(L.indexOf(dead.shift()), 1); return L.slice(0, 14); }
export function arch(S, st, o = {}) {
  const L = slots(S), sel = o.sel, one = (i, id, s, name, sub, cls) => { const [x, y, r, t] = POS[i], w = TW[t], d = TD[t]; return `<g class="tt ${cls}${sel === id ? ' sel' : ''}" transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${(r * 57.3).toFixed(1)})" data-a="riv|${id}" data-tip="${esc(sub)}|${esc(name)}" role="button" aria-label="${esc(name)} ${esc(sub)}"><g class="in">${s === 5 ? `<path d="${shape(t, w * .8, d * .8)}" fill="#c96f66" opacity=".55"/><path d="${shape(t, w * .8, d * .8)}" fill="none" stroke="#fff" stroke-width="1.400" stroke-dasharray="3 3" opacity=".8"/>` : s === 6 ? `<path d="${shape(t, w * .62, d * .62)}" fill="#dff3ec" stroke="#1f6f63" stroke-width="1.500" stroke-dasharray="3 2"/>` : `<path d="${shape(t, w, d)}" fill="${id === 'me' ? '#8fd8c7' : s > 3 ? '#cbbf9d' : s > 2 ? '#efe7cf' : '#fffef8'}" stroke="${id === 'me' ? '#14262b' : '#6b4d44'}" stroke-width="${id === 'me' ? 2.2 : 1.1}"/><path d="${groove(t, w, d)}" fill="none" stroke="#b39a83" stroke-width="1.300" stroke-linecap="round" opacity=".8"/>${s ? `<g fill="#38241c">${hole(s, w, d)}</g>` : ''}`}</g></g>`; };
  let g = one(0, 'me', Math.min(st, 5), 'あなたの医院', st > 4 ? '閉院' : '診断 ' + SHINDAN[st], 'me' + (st > 4 ? ' fall' : ''));
  L.forEach((r, i) => { const t = r.st === 'new' ? 6 : V.toothOf(r); g += one(i + 1, r.id, t, r.n, r.st === 'closed' ? '閉院した' : r.st === 'new' ? '工事中' : `${r.d}m先・${r.mv ? '動きあり' : V.TEETH[t][0]}`, (r.st === 'closed' && r.cl >= S.m - 1 ? 'fall ' : '') + (r.st === 'open' && r.op === S.m - 1 ? 'grow ' : '') + (r.mv ? 'mv' : '')); });
  const n = alive(S), z = 1 + S.mk.nR, nx = S.rv.filter(r => r.st === 'new').length;
  return `<svg class="arch ${o.c || ''}" viewBox="-150 -30 300 300" role="img" aria-label="街の歯ならび。のこり${n}軒"><path d="M-117 228C-134 90-92-2 0-2S134 90 117 228" fill="none" stroke="#f2a7a0" stroke-width="47" stroke-linecap="round"/><path d="M-117 228C-134 90-92-2 0-2S134 90 117 228" fill="none" stroke="#e98d86" stroke-width="35" stroke-linecap="round" opacity=".5"/>${g}<g class="ct" text-anchor="middle"><text y="118" class="s">この街の歯医者</text><text y="178" class="n">${n0(n)}<tspan class="u" dx="3">軒</tspan></text><text y="203" class="s">${n === z ? '開院の時と同じ' : `開院の時は${z}軒`}</text>${nx ? `<text y="224" class="s w">工事中 ${nx}軒</text>` : ''}</g></svg>`;
}
