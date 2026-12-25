// 担任、はじめました。：ゲームの中身（画面なしで動く。scripts/gakkyu_tannin/play.mjs で何千回も遊ばせて調整する）
import FIX from './data/ev_fixed.js';
import CHA from './data/ev_chara.js';
import POOL from './data/ev_pool.js';
import { KIDS, ADULTS, MOB, TYPES } from './data/cast.js';
import { BOARDS, AFTER } from './data/boards.js';
import { WEEKS, TERM1, MORN, TADO, SRC } from './data/weeks.js';
export { KIDS, ADULTS, TYPES, BOARDS, AFTER, WEEKS, TERM1, MORN, SRC };

export const STAT = { T: '子どもの信頼', G: '学力', D: '道徳', P: '保護者の信頼', H: '先生の体力', A: '教室のギスギス' };
export const LINE = 15;            // 学級崩壊ライン（信頼・学力・道徳）
export const LIMIT_H = 45;         // 時間外在校等時間の上限の目安（月）
// 難しさのつまみ（play.mjs で合わせた値）
export const K = { pos: .6, neg: 1.25, dT: 1.9, dG: 1.55, dD: 1.9, dP: 1.1, dA: 4.1, mon: 1, w: 13, h: 6.4, soft: .8 };
const STYLES = ['kibishi', 'yasashi', 'kakae', 'teinei', 'nigeru', 'team'];

// ---- 台本の読みとり
const parseE = s => { const o = {}; for (const m of (s || '').matchAll(/([A-Za-z])([+-]?\d+)/g)) o[m[1]] = (o[m[1]] || 0) + +m[2]; return o; };
const parseRel = s => { const o = {}; for (const m of (s || '').matchAll(/([A-Za-z]+)([+-]\d+)/g)) o[m[1]] = +m[2]; return o; };
const line = s => { s = s.trim(); if (s[0] === '*') return ['', '', s.slice(1).trim()]; let m = s.match(/^@(tel|pa)\s+(.*)$/); if (m) return ['@' + m[1], '', m[2]]; m = s.match(/^([A-Za-z]+):([a-z])\s+(.*)$/); return m ? [m[1], m[2], m[3]] : ['', '', s]; };
export function parse(src) {
  const out = {}; let e = null, c = null;
  for (const raw of src.split('\n')) {
    if (!raw.trim()) continue; const k = raw[0];
    if (k === '#') { const [id, when, sc, who] = raw.slice(1).split('|').map(x => (x || '').trim()); e = out[id] = { id, when, sc, who: (who || '').split(/\s+/).filter(Boolean), t: '', x: [], c: [], memo: '', src: '' }; c = null; const m = when.match(/^(\w+):?(.*)$/); e.kind = m[1]; if (e.kind === 'fix') e.week = +m[2]; if (e.kind === 'c') { const [a, b] = m[2].split('/'); e.kid = a; e.no = +b; } if (e.kind === 'm') { e.ms = new Set(); for (const p of m[2].split(',')) { let [a, b] = p.split('-').map(Number); if (b === undefined) b = a; for (let q = a; ; q = q % 12 + 1) { e.ms.add(q); if (q === b) break; } } } }
    else if (k === '=') e.t = raw.slice(1).trim();
    else if (k === '>') { const [t, ef, rel, tag] = raw.slice(1).split('|').map(x => (x || '').trim()); c = { t, e: parseE(ef), rel: parseRel(rel), st: '', seed: null, r: [] }; for (const g of (tag || '').split(/\s+/).filter(Boolean)) { if (g.startsWith('seed:')) { const [a, b] = g.slice(5).split('@'); c.seed = [a, +b]; } else c.st = g; } e.c.push(c); }
    else if (k === '!') { const m = raw.slice(1).trim().match(/^(.*?)(?:\s*@(\w+))?$/); e.memo = m[1]; e.src = m[2] || ''; }
    else if (raw.startsWith('  ') && c) c.r.push(line(raw));
    else e.x.push(line(raw));
  }
  return out;
}
export const EV = { ...parse(FIX), ...parse(CHA), ...parse(POOL) };
const BY = { fix: {}, m: [], c: {}, inc: [], quick: [] };
for (const e of Object.values(EV)) { if (e.kind === 'fix') BY.fix[e.week] = e.id; else if (e.kind === 'c') (BY.c[e.kid] ||= [])[e.no - 1] = e.id; else if (e.kind === 'm') BY.m.push(e.id); else if (BY[e.kind]) BY[e.kind].push(e.id); }

// ---- さいころ（やり直しても同じ道になるよう、状態の中に持つ）
export const rnd = s => { s.rs = (s.rs + 0x6D2B79F5) | 0; let t = Math.imul(s.rs ^ s.rs >>> 15, 1 | s.rs); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const pick = (s, a) => a[Math.floor(rnd(s) * a.length)];
const shuffle = (s, a) => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd(s) * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const clamp = (v, a = 0, b = 100) => Math.max(a, Math.min(b, v));

// ---- くじ：3つの封筒
export function drawEnvelopes(seed) {
  const s = { rs: seed | 0 }, lead = Object.keys(KIDS).filter(k => KIDS[k].inf === 3), rest = Object.keys(KIDS).filter(k => KIDS[k].inf < 3), ts = shuffle(s, Object.keys(TYPES));
  const ls = shuffle(s, lead), rs = shuffle(s, rest), out = [];
  for (let i = 0; i < 3; i++) { const L = shuffle(s, i === 0 ? ls.slice(0, 3) : lead).slice(0, 3), R = (i < 2 ? rs.slice(i * 3, i * 3 + 3) : shuffle(s, rest).slice(0, 3)); const mob = shuffle(s, MOB).slice(0, 24); out.push({ type: ts[i], rumor: pick(s, TYPES[ts[i]].rumor), kids: [...L, ...R], mob, label: ['A', 'B', 'C'][i] }); }
  return out;
}
export function newGame({ seed = 1, env, me = 'ひよの', mode = 'year', easy = 0 }) {
  const t = TYPES[env.type], rel = {}; for (const k of env.kids) rel[k] = 45; if (env.type === 'arashi') for (const k of env.kids) rel[k] -= 10;
  return { v: 1, rs: (seed * 7919 + 17) | 0, seed, me, mode, easy, env, kids: env.kids, week: 0, st: { ...t.st }, w: 10, boards: [], seen: [], stage: {}, rel, seeds: [], hist: [], style: Object.fromEntries(STYLES.map(k => [k, 0])), ot: {}, otSum: 0, days: { teiji: 0 }, incN: 0, lastInc: -9, sos: 0, rest: 0, hogo: 0, over: '', log: [{ w: -1, ...t.st }], week_: null };
}
export const lastWeek = s => s.mode === 'term' ? TERM1 : WEEKS.length;
export const weather = s => s.st.A < 25 ? 0 : s.st.A < 50 ? 1 : s.st.A < 74 ? 2 : 3;
export const worst = s => Math.min(s.st.T, s.st.G, s.st.D);
export const danger = s => { const m = worst(s), a = s.st.A; return m <= LINE || a >= 90 ? 3 : m < 25 || a >= 72 ? 2 : m < 34 || a >= 52 ? 1 : 0; };

// ---- ききめを足す
function apply(s, e, k = 1) {
  const d = {}; for (const q of ['T', 'G', 'D', 'P', 'H', 'A']) if (e[q]) { let v = e[q] * k; const bad = q === 'A' ? v > 0 : v < 0; v *= bad ? K.neg * (s.easy ? .7 : 1) : K.pos * (s.easy ? 1.15 : 1); if (!bad) { const x = q === 'A' ? 100 - s.st.A : s.st[q]; if (x > 55) v *= 1 - (x - 55) / 45 * K.soft; } const b = s.st[q]; s.st[q] = clamp(b + v); d[q] = Math.round(s.st[q]) - Math.round(b); }
  if (e.w) { const b = s.w; s.w = clamp(b + e.w, 0, 80); d.w = Math.round(s.w - b); } if (e.t) { s.week_.t += e.t; d.t = e.t; } return d;
}
const who = (s, id) => KIDS[id] ? KIDS[id] : null;
export function castFor(s, ev) { // L・X・S をこの学級のだれかに決める
  const L = s.kids.filter(k => KIDS[k].inf === 3), R = s.kids.filter(k => KIDS[k].inf < 3), used = new Set(ev.who), f = a => { const b = a.filter(k => !used.has(k)); return b.length ? b : a; };
  const l = pick(s, f(L)), x = pick(s, f(R)); return { L: l, X: x, S: x, m: shuffle(s, s.env.mob).slice(0, 3) };
}

// ---- 1週間
export function startWeek(s) {
  const W = WEEKS[s.week]; s.week_ = { t: 0, inc: 0, ev: [], done: [], board: '', d0: { ...s.st }, w0: s.w };
  const w = weather(s), sun = []; if (s.kids) void sun; return { W, weather: w, morn: pick(s, MORN[w]) };
}
export function boardOffers(s) {
  const m = WEEKS[s.week].m, on = new Set(s.boards.map(b => b.id)), past = new Set(s.pastB || []), all = Object.keys(BOARDS).filter(k => !BOARDS[k].none && BOARDS[k].m.includes(m) && !on.has(k));
  const good = shuffle(s, all.filter(k => !BOARDS[k].trap)).sort((a, b) => past.has(a) - past.has(b)), trap = shuffle(s, all.filter(k => BOARDS[k].trap && !past.has(k))); const out = good.slice(0, 2);
  if (trap.length && rnd(s) < .62) out.push(trap[0]); else if (good[2]) out.push(good[2]); if (out.length < 3 && trap.length) out.push(trap[0]); const r = shuffle(s, out.slice(0, 3)); if (s.week > 1) r.push('nanimo'); return r;
}
export function putBoard(s, id, slot) {
  const b = BOARDS[id]; s.week_.board = id; s.week_.t += b.h * .6; const d = apply(s, parseE(b.now)); if (b.none) return { d, slot: -1 };
  (s.pastB ||= []).push(id); if (slot === undefined) { slot = s.boards.length < 4 ? [0, 1, 2, 3].find(i => !s.boards.some(q => q.slot === i)) : s.boards.reduce((a, q) => q.w < a.w ? q : a).slot; } s.boards = s.boards.filter(q => q.slot !== slot); s.boards.push({ id, slot, w: s.week }); return { d, slot };
}
export function planWeek(s) {
  const W = WEEKS[s.week], q = [], due = s.seeds.filter(x => x.at <= s.week).sort((a, b) => a.at - b.at), take = x => { s.seeds = s.seeds.filter(y => y !== x); q.push({ id: x.id, ...castFor(s, EV[x.id]), ...(x.X ? { X: x.X, S: x.X } : {}), ...(x.L ? { L: x.L } : {}), from: x.from }); };
  const chars = () => { const a = []; for (const k of s.kids) { const n = s.stage[k] || 0, id = BY.c[k]?.[n]; if (id && s.week - (s.stageW?.[k] ?? -9) >= 3 && (n === 0 || s.week >= n * 5)) a.push(id); } return a; };
  const pool = () => BY.m.filter(id => EV[id].ms.has(W.m) && !s.seen.includes(id));
  const add = id => { s.seen.push(id); const e = EV[id]; if (e.kid) { s.stage[e.kid] = (s.stage[e.kid] || 0) + 1; (s.stageW ||= {})[e.kid] = s.week; } q.push({ id, ...castFor(s, e) }); };
  const mix = () => { const c = chars(), p = pool(); if (c.length && (rnd(s) < .62 || !p.length)) add(pick(s, c)); else if (p.length) add(pick(s, p)); };
  if (BY.fix[s.week]) add(BY.fix[s.week]); else if (due.length) take(due.shift()); else mix();
  // ふたつめ：芽が出る → 生活指導の案件 → 人の話 → とっさの一言
  const p = clamp((s.st.A - 20) / 72, .02, .92) * (s.week - s.lastInc < 2 && s.st.A < 62 ? .35 : 1);
  if (due.length) take(due.shift());
  if (q.length < 3 && rnd(s) < p) { const a = BY.inc.filter(id => !s.seen.slice(-8).includes(id)), id = pick(s, a.length ? a : BY.inc); s.seen.push(id); s.lastInc = s.week; s.week_.inc = 1; s.incN++; q.push({ id, ...castFor(s, EV[id]) }); }
  if (q.length < 2) { const r = rnd(s); if (r < .5) { const c = chars(); if (c.length) add(pick(s, c)); } else if (r < .92) { const a = BY.quick.filter(id => !s.seen.includes(id) && !(id === 'q_mado' && ![12, 1, 2].includes(W.m)) && !(id === 'q_shuuchuu' && ![5, 6, 9, 10].includes(W.m)) && !(id === 'q_hachi' && ![4, 5, 6, 9, 10].includes(W.m)) && !(id === 'q_zangyo' && ![10, 11, 12, 1].includes(W.m))); if (a.length) { const id = pick(s, a); s.seen.push(id); q.push({ id, ...castFor(s, EV[id]) }); } } }
  s.week_.ev = q; return q;
}
export function choose(s, cur, i) {
  const e = EV[cur.id], c = e.c[i], d = apply(s, c.e), rd = {}; for (const [k, v] of Object.entries(c.rel)) { const id = cur[k] && typeof cur[k] === 'string' ? cur[k] : k; if (s.rel[id] === undefined) continue; s.rel[id] = clamp(s.rel[id] + v); rd[id] = v; }
  if (c.st) s.style[c.st] += 1; if (c.seed) { const [id, n] = c.seed; if (EV[id] && !s.seeds.some(x => x.id === id)) s.seeds.push({ id, at: s.week + Math.max(1, n > 2 && s.week < 23 ? n : n), X: cur.X, L: cur.L, from: { week: s.week, t: e.t, c: c.t } }); }
  s.hist.push({ w: s.week, id: cur.id, i, d, sc: score(d) }); s.week_.done.push(cur.id);
  if (cur.id === 'sos') { s.sos = 1; for (const q of ['T', 'G', 'D']) if (i < 2) s.st[q] = Math.max(s.st[q], 27); if (i < 2) s.st.A = Math.min(s.st.A, 58); }
  if (cur.id === 'dokuta' && i === 1) s.over = 'rest'; return { d, rd, c, e };
}
const score = d => (d.T || 0) * 1.2 + (d.G || 0) + (d.D || 0) + (d.P || 0) * .7 + (d.H || 0) * .6 - (d.A || 0) * 1.1;
// 放課後。案件が入った日は、使える時間が1つへり、定時には帰れない
export const afterSlots = s => s.week_.inc ? 1 : 2;
export function afterOffers(s) { const a = ['kyozai', 'marutsuke', 'hanasu', 'denwa', 'soudan', 'jimu', 'kyoushitsu', 'tsushin']; return [...a, 'kaeru']; }
export function doAfter(s, ids) {
  const out = []; s.week_.go = ids.includes('kaeru'); for (const id of ids) { const a = AFTER[id], d = apply(s, parseE(a.e)); if (a.rel) { const k = [...s.kids].sort((p, q) => s.rel[p] - s.rel[q])[0]; s.rel[k] = clamp(s.rel[k] + a.rel); d.kid = k; } if (a.style) s.style[a.style] += .5; if (id === 'soudan') s.relief = s.week; out.push({ id, d }); } return out;
}
const clock = m => { const t = 16 * 60 + 45 + Math.round(m); return `${Math.floor(t / 60)}時${String(t % 60).padStart(2, '0')}分`; };
export function endWeek(s) {
  const W = WEEKS[s.week], k = s.week_, st = s.st, mon = { 4: 0, 5: .5, 6: 3, 7: 1, 9: 1.5, 10: 1, 11: 3.2, 12: 1, 1: .5, 2: 2.2, 3: 0 }[W.m];
  // 掲示物のききめ（5週で色あせる）
  const bd = []; for (const b of s.boards) { const age = s.week - b.w; if (age > 5) continue; const e = parseE(BOARDS[b.id].wk), d = apply(s, e, age > 3 ? .5 : 1); if (Object.keys(d).length) bd.push({ id: b.id, d }); }
  // 学級の中心にいる子とのきずなが、空気を動かす
  let lead = 0; for (const id of s.kids) { const r = s.rel[id], inf = KIDS[id].inf; if (r < 32) lead += inf * .55; else if (r > 62) lead -= inf * .42; }
  const q = s.st, ro = (v, a) => Math.max(0, v - a), drift = { A: K.dA + mon * K.mon + lead + (s.w > 34 ? 1.4 : 0) + (q.H < 30 ? 2 : 0) + (q.G < 32 ? 1.4 : 0) + (s.relief >= s.week - 1 ? -1.5 : 0) + (q.A < 30 ? 0 : (q.A - 30) * .03) - (ro(q.T, 58) + ro(q.D, 58)) * .05, T: -K.dT - ro(q.A, 55) * .07, G: -K.dG - ro(q.A, 48) * .06, D: -K.dD - ro(q.A, 55) * .06, P: -K.dP - ro(q.A, 58) * .05 };
  for (const z in drift) q[z] = clamp(q[z] + drift[z] * (s.easy ? .8 : 1));
  // 退勤と体力
  const ot = k.go && !k.inc ? Math.max(0, k.t * .45 + rnd(s) * 14 - 4) : 34 + s.w * 1.25 + k.t * .8 + rnd(s) * 16; s.w = clamp(s.w + K.w, 0, 80); if (k.go) s.w = clamp(s.w + 2, 0, 80);
  const wk = ot * .78 * 5 / 60, hrs = wk * W.n; s.ot[W.m] = (s.ot[W.m] || 0) + hrs; s.otSum += hrs; if (ot < 16) s.days.teiji++; const h0 = st.H; { const v = K.h - ot / 17 - (st.A > 58 ? 1.5 : 0) - (s.ot[W.m] > LIMIT_H ? 1.2 : 0); st.H = clamp(st.H + v * (v > 0 && st.H > 70 ? .5 : 1)); } void h0;
  // 長い休み
  let rest = ''; const last = s.week + 1 >= lastWeek(s); if (s.week === 9 && !last) { rest = 'natsu'; apply(s, { H: 26, A: -9, T: 1 }); s.w = Math.min(s.w, 12); } if (s.week === 18) { rest = 'fuyu'; apply(s, { H: 15, A: -6 }); s.w = Math.min(s.w, 14); }
  // 田所先生のひとこと
  const low = [['H', st.H - 8], ['A', 78 - st.A], ['T', st.T], ['G', st.G], ['D', st.D], ['P', st.P + 4], ['w', 82 - s.w * 1.4]].sort((a, b) => a[1] - b[1])[0]; const tip = pick(s, low[1] > 44 ? TADO.ok : TADO[low[0]]);
  const sum = { W, ot, leave: clock(ot), month: s.ot[W.m], hours: hrs, boards: bd, inc: k.inc, go: k.go, rest, tip, d: Object.fromEntries(['T', 'G', 'D', 'P', 'H', 'A'].map(q => [q, Math.round(st[q]) - Math.round(k.d0[q])])), w: Math.round(s.w), danger: danger(s) };
  s.log.push({ w: s.week, ...st, ot }); return sum;
}
// 金曜のあと：立て直しの出来事・終わりの判定
export function check(s) {
  if (s.over) return { over: s.over };
  if (worst(s) <= LINE || s.st.A >= 92) { if (!s.sos) return { ev: { id: 'sos', ...castFor(s, EV.sos) } }; s.over = 'houkai'; return { over: 'houkai' }; }
  if (s.st.H <= 4) { if (!s.rest) { s.rest = 1; return { ev: { id: 'dokuta', ...castFor(s, EV.dokuta) } }; } s.over = 'rest'; return { over: 'rest' }; }
  if (s.st.P <= 8 && !s.hogo) { s.hogo = 1; return { ev: { id: 'hogoshakai', ...castFor(s, EV.hogoshakai) } }; }
  return null;
}
export function nextWeek(s) { s.week++; if (s.week >= lastWeek(s)) { s.over = 'end'; return true; } return false; }
export function result(s) {
  const st = s.st, q = s.mode === 'term' ? [69, 59, 47] : [80, 68, 53], sc = st.T * .28 + st.G * .2 + st.D * .22 + st.P * .1 + st.H * .08 + (100 - st.A) * .12, rank = s.over === 'houkai' ? 'X' : s.over === 'rest' ? 'R' : sc >= q[0] ? 'S' : sc >= q[1] ? 'A' : sc >= q[2] ? 'B' : 'C';
  const y = s.style, tot = STYLES.reduce((a, k) => a + y[k], 0) || 1, w = { kibishi: y.kibishi * 1.1, yasashi: y.yasashi * 1.9, kakae: y.kakae * 1.6, teinei: y.teinei * 1.3, nigeru: y.nigeru * 1.25, team: y.team * .72 }; const type = Object.keys(w).sort((a, b) => w[b] - w[a])[0]; void tot;
  const months = Object.values(s.ot), good = s.kids.filter(k => s.rel[k] >= 62), hist = [...s.hist].sort((a, b) => a.sc - b.sc);
  return { score: Math.round(sc), rank, type, avgOt: s.otSum / Math.max(1, months.length), over45: months.filter(v => v > LIMIT_H).length, months: months.length, letters: good, teiji: s.days.teiji, worst: hist.slice(0, 3), best: hist.slice(-3).reverse(), inc: s.incN };
}
export const nameOf = (s, id) => KIDS[id] ? `${KIDS[id].sei}${KIDS[id].sei === 'グエン' ? '・' : ''}${KIDS[id].mei}` : ADULTS[id]?.name || '';
