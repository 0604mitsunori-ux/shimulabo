// 計算の本体（画面なしでも動く）。お金は百万円、1歩＝1日
import { IND, SEI, REG, HEADN, WHY, ARCH, BROKER, EXEC, ISSUE, DDK, PLAN, SPEECH, MILE } from './data.js';
import { EV } from './events.js';
export const ARCH_R = x => ARCH[x.ar].r;
export const GOAL = 1e6, LIMIT = 10957; // 1兆円／30年
export const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
export const R = S => { let t = S.r = (S.r + 0x6D2B79F5) | 0; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const rr = (S, a, b) => a + (b - a) * R(S), pick = (S, a) => a[Math.floor(R(S) * a.length)];
export const yen = m => { const s = m < 0 ? '−' : ''; m = Math.abs(m); if (m >= 999500) return s + (m / 1e6).toFixed(m >= 1e7 ? 1 : 2) + '兆円'; if (m >= 9995) return s + Math.round(m / 100).toLocaleString() + '億円'; if (m >= 100) return s + (m / 100).toFixed(m >= 1000 ? 1 : 1).replace(/\.0$/, '') + '億円'; if (m >= 1) return s + Math.round(m * 100).toLocaleString() + '万円'; return s + Math.round(m * 100) + '万円'; };
export const date = d => { const t = new Date(Date.UTC(2027, 3, 1) + d * 864e5); return [t.getUTCFullYear(), t.getUTCMonth() + 1, t.getUTCDate()]; };

export function create(seed, name) {
  const S = { v: 1, seed: seed >>> 0, r: seed | 0, d: 0, name: name || 'あなたの会社', cash: 100, debt: 0, T: 50, B: 45, F: 100, listed: 0, ipo: 0, hq: 0, px: 0, cap: 0, comps: [], deals: [], br: {}, ex: [], used: {}, cool: {}, fl: {}, hist: [], log: [], q: [], news: [], over: null, id: 1, lastEv: 0, yr: [], mile: 0, neg: 0, cov: 0,
    st: { won: 0, lost: 0, broke: 0, pass: 0, quit: 0, walk: 0, keyl: 0, iss: 0, issN: 0, ddN: 0, ddS: 0, fee: 0, int: 0, over: 0, imp: 0, prom: 0, visit: 0, ev: 0, raise: 0, plan: {}, paid: 0, sold: 0, brk: {} } };
  S.comps.push({ id: S.id++, n: S.name, own: 1, ind: 'it', reg: '墨田区', eb: 26, emp: 9, emp0: 9, m: 72, bias: 0, dep: .1, key: null, integ: 100, plan: 'taiwa', syn: 0, hid: [], paid: 0, day: 0, fd: 0, sales: 190 });
  update(S); S.px = S.cap = S.raw; S.hist.push([0, Math.round(S.cap)]); addLog(S, 'start', S.name + '、創業。社員9人、手元に1億円。'); return S;
}
export const addLog = (S, k, t, x) => { S.log.push(Object.assign({ d: S.d, k, t }, x)); if (S.log.length > 400) S.log.splice(1, 1); };
export const news = (S, t, k) => { S.news.push({ d: S.d, t, k: k || 'n' }); if (S.news.length > 60) S.news.shift(); };
const has = (S, e) => S.ex.includes(e), fxs = (S, k) => S.ex.reduce((a, e) => a + (EXEC[e].fx[k] || 0), 0);
export const eff = c => c.eb * Math.pow(clamp(c.emp / c.emp0, .02, 1.25), .85) * (.80 + .20 * clamp(c.m / 60, 0, 1.25)) * (1 + c.syn * c.integ / 100);
export const stage = S => !S.listed ? (S.cap < 1500 ? 0 : 1) : S.cap < 60000 ? 2 : 3;
export const active = S => S.deals.filter(x => x.st !== 'teaser');
export const maxDeals = S => 2 + (has(S, 'ayase') ? 2 : 0) + Math.floor(S.hq / 3);
export const levLimit = S => 3.6 + (S.B - 45) / 100 * 1.6 + (has(S, 'himuro') ? .5 : 0) + (S.listed ? .3 : 0);
export const rate = S => clamp(.031 - (S.B - 45) * .00016 - (has(S, 'himuro') ? .005 : 0) + Math.max(0, S.lev - 2.5) * .008, .009, .08);
export const borrowCap = (S, extra = 0) => Math.max(0, (S.gross - S.hqc + extra) * levLimit(S) - S.debt);
export const hqPrice = S => Math.round(Math.max(10, S.gross * .10));
export const fee = (b, ev) => { const k = BROKER[b]; return Math.max(k.min, ev <= 5000 ? ev * k.rate : 5000 * k.rate + (ev - 5000) * .01); };
export const load1 = (S, c) => { if (c.own) return 0; const w = clamp(Math.sqrt(eff(c) / Math.max(1, S.gross) * 6), .45, 1.8); return (c.integ >= 100 ? .07 : PLAN[c.plan].load) * w; };
export const capa = S => 1.9 + S.hq * 1.15 + S.ex.reduce((a, e) => a + EXEC[e].cap, 0);
export const fair = e => 3.0 + 1.2 * Math.log10(Math.max(e, 8) / 10); // 会社の大きさ → 値段の倍率

export const exScale = S => Math.pow(Math.max(.2, S.gross / 200), .32); // 小さいうちは、安い給料で来てくれる
export function update(S) {
  S.gross = S.comps.reduce((a, c) => a + eff(c), 0);
  const sc = exScale(S);
  S.hqc = S.ex.reduce((a, e) => a + EXEC[e].sal * sc, 0) + S.hq * Math.max(3, S.gross * .012) + Object.keys(S.br).reduce((a, b) => a + BROKER[b].cost, 0);
  S.eb = S.gross - S.hqc; S.lev = S.debt / Math.max(1, S.eb); S.emp = S.comps.reduce((a, c) => a + c.emp, 0);
  S.load = S.comps.reduce((a, c) => a + load1(S, c), 0) + active(S).length * (has(S, 'ayase') ? .22 : .45); S.capa = capa(S); S.ov = Math.max(0, S.load / S.capa - 1);
  const w = S.comps.reduce((a, c) => a + c.emp, 0) || 1; S.mor = S.comps.reduce((a, c) => a + c.m * c.emp, 0) / w;
  const e = Math.max(S.eb, 1), g = S.yr.length ? clamp(e / Math.max(1, S.yr[S.yr.length - 1]) - 1, -.5, 1.5) : .2;
  S.mult = S.listed ? 8.6 + 1.25 * Math.log10(Math.max(e, 100) / 100) + (S.T - 50) / 50 * 3.6 + clamp(g * 1.5, -1, 2) : 4.4 + 1.1 * Math.log10(Math.max(e, 10) / 10);
  S.raw = Math.max(1, S.eb * S.mult - S.debt + S.cash);
}

// ── 案件をつくる
export function makeDeal(S, b) {
  const k = BROKER[b], big = k.big && S.listed && R(S) < .6;
  let e = S.gross * Math.exp(rr(S, Math.log(k.sz[0]), Math.log(k.sz[1]))); e = clamp(e, 5, k.cap); if (S.gross < 60) e = Math.max(e, rr(S, 5, 14));
  const keys = Object.keys(IND), fav = S.comps.slice(1).map(c => c.ind), ind = fav.length && R(S) < .35 ? pick(S, fav) : pick(S, keys);
  const I = IND[ind], sei = pick(S, SEI), reg = pick(S, REG), ar = big ? 'gakusha' : pick(S, Object.keys(ARCH)), y = pick(S, WHY);
  const nm = R(S) < .5 ? sei + pick(S, I.tail) : pick(S, HEADN) + pick(S, I.tail);
  const puff = k.puff * rr(S, .2, 1.4), ebs = e * (1 + puff), greed = rr(S, .92, 1.25) * y[2] * (ar === 'hade' ? 1.18 : ar === 'ginka' ? 1.08 : 1), ask = ebs * fair(e) * greed * (big ? 1.35 : 1);
  const hid = []; for (const [id, q] of Object.entries(ISSUE)) { let p = q.rare ? .03 : .055; if (q.ind) p = q.ind.includes(ind) ? .20 : .02; if (k.hon < .3) p *= 1.35; if (k.hon > .69) p *= .7; if (R(S) < p) hid.push({ id, c: rr(S, q.c[0], q.c[1]), f: 0 }); }
  while (hid.length > 4) hid.splice(Math.floor(R(S) * hid.length), 1);
  const emp = Math.max(3, Math.round(e / rr(S, 1.0, 2.4) * (I.sem / 12)));
  return { id: S.id++, b, st: 'teaser', exp: S.d + Math.round(rr(S, 55, 110)), n: nm, sei, ind, reg, ar, why: y[0], whyx: y[1], e, ebs, sales: Math.round(e * rr(S, 7, 16)), emp, age: Math.round(rr(S, 14, 58)), ask, puff, hid, dep: clamp(I.dep * rr(S, .6, 1.4), .05, .7), rap: 0, asked: [], big: big ? 1 : 0, pop: rr(S, -.5, .9), warr: 0, t0: S.d };
}
// ── 画面からの操作
export const A = {
  broker(S, b) { if (S.br[b] !== undefined) { delete S.br[b]; return; } if (Object.keys(S.br).length >= 3) return '契約できる相手は、3つまで'; S.br[b] = S.d + Math.round(BROKER[b].freq * rr(S, .15, .5)); addLog(S, 'br', BROKER[b].n + 'と契約'); update(S); },
  pursue(S, id, auto) { const x = S.deals.find(q => q.id === id); if (!x || x.st !== 'teaser') return; if (active(S).length >= maxDeals(S)) return `同時に進められる案件は、${maxDeals(S)}件まで`; x.st = 'nda'; x.auto = auto ? 1 : 0; x.due = S.d + Math.round(rr(S, 9, 18) * (BROKER[x.b].fast || 1)); update(S); },
  pass(S, id) { S.deals = S.deals.filter(q => q.id !== id); S.st.pass++; update(S); },
  hire(S, e) { if (S.ex.length >= 2 + stage(S)) return `いまの会社の大きさでは、幹部は${2 + stage(S)}人まで`; S.ex.push(e); addLog(S, 'hire', EXEC[e].n + 'が入社（' + EXEC[e].r + '）'); update(S); },
  fire(S, e) { S.ex = S.ex.filter(q => q !== e); S.comps.forEach(c => c.m -= 2); addLog(S, 'fire', EXEC[e].n + 'が退任'); update(S); },
  hq(S) { const p = hqPrice(S); if (S.cash < p) return '現金がたりない'; if (S.hq >= 9) return 'これ以上は、ふやせない'; S.cash -= p; S.hq++; addLog(S, 'hq', `本社の体制を強化（レベル${S.hq}）`); update(S); },
  borrow(S, r) { const m = borrowCap(S) * r; if (m < 1) return '銀行の限度いっぱい'; S.debt += m; S.cash += m; S.B -= r * 2; update(S); },
  repay(S, r) { const m = Math.min(S.debt, S.cash * r); if (m < 1) return '返せるお金がない'; S.debt -= m; S.cash -= m; S.B = clamp(S.B + r * 2, 0, 100); update(S); },
  raise(S) { if (!S.listed) return 'まだ上場していない'; if (S.d < (S.cool.raise || 0)) return `つぎの増資まで、あと${S.cool.raise - S.d}日`; const m = S.cap * .13; S.cash += m; S.F *= .885; S.T -= 7; S.cool.raise = S.d + 365; S.st.raise += m; addLog(S, 'raise', `公募増資で${yen(m)}を調達。株主は、渋い顔`); news(S, `${S.name}、${yen(m)}の公募増資を発表。1株の価値がうすまり、株価は下落`, 'b'); update(S); },
  ipo(S) { if (S.listed || S.ipo) return; if (S.cap < 2000) return '会社の値段が20億円をこえたら、準備できる'; if (S.cash < 30) return '準備のお金（3,000万円）がたりない'; S.cash -= 30; S.ipo = S.d + 420; addLog(S, 'ipo0', '上場の準備を始めた。監査法人の先生が、毎週来る'); update(S); },
  visit(S, id) { const c = S.comps.find(q => q.id === id); if (!c) return; if (S.d < (S.cool.visit || 0)) return `社長の予定がうまっている（あと${S.cool.visit - S.d}日）`; S.cool.visit = S.d + 30; const g = 5 + R(S) * 6; c.m = clamp(c.m + g, 0, 100); c.bias = clamp(c.bias + 1.5, -25, 18); S.st.visit++; update(S); return { ok: `${c.n}で、社員と昼ごはん。士気が ${Math.round(g)} 上がった` }; },
  plan(S, id, p) { const c = S.comps.find(q => q.id === id); if (!c || c.plan === p) return; if (c.integ >= 100) return '統合は、もう終わっている'; c.plan = p; c.m = clamp(c.m - (p === 'kyuso' ? 12 : 3), 0, 100); update(S); },
  bonus(S, id) { const c = S.comps.find(q => q.id === id); if (S.d < (c.bd || 0)) return '一時金は、1年に1回まで'; const m = Math.max(1, eff(c) * .09); if (S.cash < m) return '現金がたりない'; S.cash -= m; c.m = clamp(c.m + 11, 0, 100); c.bd = S.d + 365; update(S); return { ok: `一時金 ${yen(m)}。士気が 11 上がった` }; },
  sell(S, id) { const c = S.comps.find(q => q.id === id); if (!c || c.own) return; const p = sellPrice(S, c); S.cash += p; S.comps = S.comps.filter(q => q.id !== id); S.st.sold++; S.comps.forEach(q => { if (!q.own) q.bias -= 2; }); addLog(S, 'sell', `${c.n}を${yen(p)}で売却（買った値段は${yen(c.paid)}）`, { gain: p - c.paid }); update(S); return { ok: `${c.n}を ${yen(p)} で売却した` }; }
};
export const sellPrice = (S, c) => Math.max(1, eff(c) * fair(eff(c)) * .82);

// ── 交渉
export const offerScore = (S, x, o) => {
  const w = ARCH[x.ar].want; let s = (o.ev / x.ask - 1) * 7 + x.rap / 34 - x.pop * .8;
  if (o.koyo) s += w === 'people' ? 1.1 : .35; if (o.hosho) s += w === 'guarantee' ? 1.4 : x.why.includes('保証') ? 1.2 : .3; if (o.shamei) s += w === 'name' ? 1.2 : .25; if (o.earn) s -= w === 'money' || w === 'speed' ? 1.1 : .5; if (BROKER[x.b].nego) s += .35;
  return s;
};
export const offerP = (S, x, o) => clamp(1 / (1 + Math.exp(-(offerScore(S, x, o) * 1.5 + .7))), .02, .97);
export const ddCost = (x, n) => n * Math.max(.6, x.ev * .0035);
export const need = (S, x) => x.ev * (x.earn ? .7 : 1) + fee(x.b, x.ev);

const q = (S, o) => S.q.push(o);
function advDeal(S, x) {
  if (x.st === 'teaser') { if (S.d >= x.exp) { S.deals = S.deals.filter(z => z !== x); if (R(S) < .5) news(S, `「${IND[x.ind].n}・${x.reg}」の案件は、ほかの買い手に決まりました`); } return; }
  if (S.d < x.due) return;
  if (x.st === 'nda') { x.st = 'meet'; x.due = 1e9; q(S, { t: 'meet', id: x.id }); }
  else if (x.st === 'offer') {
    const p = offerP(S, x, x);
    if (R(S) < p) { x.st = 'ddsel'; x.due = 1e9; q(S, { t: 'ddsel', id: x.id }); }
    else if (!x.cnt && R(S) < .55) { x.cnt = 1; x.st = 'cnt'; x.due = 1e9; x.cev = Math.max(x.ev * 1.05, x.ask * rr(S, .94, 1.06)); q(S, { t: 'counter', id: x.id }); }
    else { S.st.lost++; kill(S, x); q(S, { t: 'lost', n: x.n, b: x.b, r: pick(S, ['ほかの買い手が、上乗せした値段で決めました。', '社長さんが、やっぱり売らないと言いだしました。', '息子さんが「継ぐ」と、急に帰ってきたそうです。', '奥さまが、最後まで反対されまして。', '「あの会社に売ると、社員がかわいそうだ」と、うわさになったそうです。']) }); }
  } else if (x.st === 'dd') { x.st = 'ddrep'; x.due = 1e9; q(S, { t: 'ddrep', id: x.id }); }
  else if (x.st === 'sign') close(S, x);
}
const kill = (S, x) => { S.deals = S.deals.filter(z => z !== x); update(S); };
function close(S, x) {
  const c = { id: S.id++, n: x.n, ind: x.ind, reg: x.reg, eb: x.e, emp: x.emp, emp0: x.emp, m: 56 + (x.rap > 20 ? 5 : 0), bias: x.koyo ? 4 : 0, dep: x.dep, key: { n: pick(S, SEI), s: 1, ret: 0 }, integ: 0, plan: 'hyojun', syn: 0, hid: x.hid.filter(h => !ISSUE[h.id].good || !h.f).map(h => ({ id: h.id, c: h.c, f: h.f, w: x.warr ? 1 : 0 })), paid: x.ev, day: S.d, fd: x.stay || 0, fst: x.stay || 0, ar: x.ar, sei: x.sei, sales: x.sales, b: x.b, big: x.big, koyo: x.koyo, shamei: x.shamei, auto: x.auto, earn: x.earn ? x.ev * .3 : 0, puff: x.puff, ddn: x.scope ? x.scope.length : 0 };
  const same = S.comps.filter(z => z.ind === c.ind && !z.own).length; c.syn = IND[c.ind].syn * rr(S, .9, 1.7) + Math.min(.18, same * .045) - (x.shamei ? .02 : 0);
  S.comps.push(c); kill(S, x); S.st.won++; S.st.paid += x.ev; S.st.brk[x.b] = (S.st.brk[x.b] || 0) + 1; update(S);
  addLog(S, 'buy', `${c.n}（${IND[c.ind].n}・${c.reg}・${c.emp}人）を${yen(c.paid)}で買収`, { c: c.id, v: c.paid }); news(S, `${S.name}、${c.reg}の${IND[c.ind].n}「${c.n}」を買収`, 'g');
  if (S.fl.first === undefined) S.fl.first = S.d; q(S, { t: 'day1', id: c.id });
}
// ── 答える
export function answer(S, a) {
  const o = S.q.shift(), x = o.id && S.deals.find(z => z.id === o.id); let out = null;
  if (o.t === 'meet') {
    for (const k of (a.ask || []).slice(0, 2)) if (!x.asked.includes(k)) { x.asked.push(k); x.rap += ARCH[x.ar].r[k][0]; }
    if (a.no) { S.st.pass++; kill(S, x); return; }
    Object.assign(x, { ev: a.ev, koyo: a.koyo ? 1 : 0, hosho: a.hosho ? 1 : 0, shamei: a.shamei ? 1 : 0, earn: a.earn ? 1 : 0, stay: a.stay || 0, st: 'offer', due: S.d + Math.round(rr(S, 7, 24) * (BROKER[x.b].fast || 1)) });
  } else if (o.t === 'counter') { if (a.no) { S.st.lost++; kill(S, x); return; } x.ev = x.cev; x.st = 'offer'; x.rap += 60; x.due = S.d + 5; }
  else if (o.t === 'ddsel') {
    x.scope = a.scope || []; const c = ddCost(x, x.scope.length); S.cash -= c; S.st.ddN += x.scope.length; x.ddc = c; x.st = 'dd'; x.due = S.d + Math.round((18 + x.scope.length * 6) * (has(S, 'kuroda') ? 1.12 : 1) * (BROKER[x.b].fast ? .85 : 1));
    for (const h of x.hid) { const k = ISSUE[h.id].k; if (x.scope.includes(k) ? R(S) < .70 + fxs(S, 'dd') : R(S) < BROKER[x.b].hon * .45) h.f = 1; } x.pf = x.scope.includes('fin') && x.puff > .06 ? 1 : 0;
  } else if (o.t === 'ddrep') {
    if (a.k === 'walk') { S.st.broke++; S.B -= 1; S.cash -= Math.min(fee(x.b, x.ev) * .05, x.ev * .01); addLog(S, 'walk', `${x.n}の買収を、調査のあとで中止`, { sv: x.hid.reduce((s, h) => s + Math.max(0, h.c), 0) * x.e }); kill(S, x); return { x: '「……承知しました」。仲介の担当者の声から、温度が消えた。調査のお金は、もどらない。でも、これで済んだとも言える。' }; }
    if (a.k === 'cut') { const p = clamp(.62 + x.rap / 120 + (BROKER[x.b].nego || 0) * 2 - (a.r || 0) * .8, .1, .95); if (R(S) < p) { const sv = x.ev * a.r; x.ev -= sv; S.st.ddS += sv; x.rap -= 10; out = { x: `長い沈黙のあと、「……わかった」。${yen(sv)}、下がった。`, g: 1 }; } else if (R(S) < .42) { S.st.broke++; addLog(S, 'break', `${x.n}との交渉が決裂（値下げの話で）`); kill(S, x); return { x: '「そういうことなら、この話はなかったことに」。社長は席を立った。お茶は、手つかずのまま。', b: 1 }; } else { x.rap -= 25; out = { x: '「ここまで来て、それはないでしょう」。値段は動かなかった。空気だけが、悪くなった。', b: 1 }; } }
    if (a.k === 'warr') { if (R(S) < .82) { x.warr = 1; out = { x: '契約書に「あとで問題が出たら、売り手が7割を負担する」と入れた（表明保証と補償）。', g: 1 }; } else out = { x: '「そんな条文、聞いてない」。押し切れず、条文は入らなかった。', b: 1 }; }
    const nd = need(S, x), room = borrowCap(S, x.e * .9); let bor = clamp(Math.max(nd - S.cash * .92, nd * (a.debt || 0)), 0, room);
    if (S.cash + bor < nd) { S.st.broke++; S.B -= 4; addLog(S, 'break', `お金の用意が間にあわず、${x.n}を逃した`); kill(S, x); return { x: 'お金の用意が、間にあわなかった。「では、二番手の方に」。仲介の信用も、少し落ちた。', b: 1 }; }
    S.debt += bor; S.cash += bor - nd; S.st.fee += fee(x.b, x.ev); if (x.b === 'bank') S.B = clamp(S.B + 4, 0, 100); if (x.hosho) S.cash -= Math.min(S.cash * .2, x.ev * .02);
    x.st = 'sign'; x.jftc = S.gross * 10 >= 20000 && x.sales >= 5000 ? 1 : 0; x.due = S.d + 12 + (x.jftc ? 30 : 0); update(S); return out;
  } else if (o.t === 'day1') {
    const c = S.comps.find(z => z.id === o.id), s = SPEECH[a.speech]; c.m = clamp(c.m + s.mor * (.8 + R(S) * .4), 5, 100); c.bias += s.bias; if (s.promise) c.koyo = 1; if (s.integ) c.integ += s.integ; c.plan = a.plan; c.m = clamp(c.m + PLAN[a.plan].mor * .5, 5, 100); S.st.plan[a.plan] = (S.st.plan[a.plan] || 0) + 1; c.sp = a.speech;
    if (a.ret) { const m = retCost(c); S.cash -= m; c.key.ret = S.d + 760; } if (!c.fst) c.eb *= 1 - c.dep * rr(S, .05, .4);
    if (S.ov > .2) out = { x: `本社はもう手いっぱい。${c.n}のことを、だれも見られていない。`, b: 1 };
  } else if (o.t === 'walkout') {
    const c = S.comps.find(z => z.id === o.id); if (!c) return; const b4 = c.emp; let keep = .07, t = '';
    if (a.k === 'dogeza') { const ok = R(S) < .62; keep = ok ? .66 : .22; c.m = ok ? 42 : 22; c.bias = Math.max(c.bias, 0); t = ok ? '3時間、立ったまま全員の話を聞いた。「もう少しだけ、信じてみます」。何人かが、退職届を破ってくれた。' : '「遅いんですよ、社長」。頭を下げている間に、席がひとつずつ空になった。'; }
    if (a.k === 'money') { S.cash -= Math.max(1, eff(c) * .35); keep = .72; c.m = 44; t = 'お金で、時間は買えた。引きとめの一時金を配り、7割が残った。でも、目は合わない。'; }
    if (a.k === 'founder') { keep = .82; c.m = 52; c.bias = 4; t = '前の社長が、作業着で来てくれた。「俺の顔に免じて、頼む」。工場に、機械の音がもどった。'; }
    if (a.k === 'accept') { c.m = 46; t = '月曜の朝。電気のついていないフロアで、電話だけが鳴っている。'; }
    c.bias = Math.max(c.bias, -2); c.mm = Math.max(0, c.mm || 0); S.st.wo = (S.st.wo || 0) + 1; c.emp = Math.max(1, Math.round(c.emp * keep)); if (keep < .5) { c.eb *= .9; S.st.walk++; } S.st.quit += b4 - c.emp; S.T -= keep < .3 ? 4 * clamp(b4 / Math.max(1, S.emp) * 8, .4, 1.8) : 1; S.comps.forEach(z => { if (z !== c && !z.own) { z.m -= z.ind === c.ind ? 5 : 1.5; } });
    addLog(S, 'walkout', keep < .3 ? `${c.n}、社員${b4}人のうち${b4 - c.emp}人が退職` : `${c.n}の集団退職を、ぎりぎりで止めた（残ったのは${c.emp}人）`, { c: c.id, n: b4 - c.emp }); if (keep < .3) news(S, `「${c.n}」で社員の大量退職。買収後の統合に課題か`, 'b'); update(S); return { x: t, b: keep < .5 ? 1 : 0, g: keep > .6 ? 1 : 0, left: b4 - c.emp };
  } else if (o.t === 'event') { const e = EV[o.ev], v = vars(S, o); S.st.ev++; const y = e.o[a.i]; const r = y.f(S, v, H(S)); update(S); addLog(S, 'ev', `${e.t}${v.c ? '（' + v.c.n + '）' : ''}：「${typeof y.l === 'function' ? y.l(v) : y.l}」`, { ev: o.ev, i: a.i }); return typeof r === 'string' ? { x: r } : r; }
  else if (o.t === 'fund') {
    const k = a.k; if (k === 'sell') { const c = S.comps.filter(z => !z.own).sort((p, r) => eff(r) - eff(p))[0]; if (c) out = { x: A.sell(S, c.id).ok + '。資金ぐりは、つながった。' }; } if (k === 'yami') { const m = Math.max(40, S.gross * .6); S.debt += m * 1.25; S.cash += m; S.B -= 8; out = { x: 'ノンバンクが、年12%で貸してくれた。担当者は、笑顔だった。', b: 1 }; } if (k === 'ms') { const m = Math.max(100, S.cap * .16); S.cash += m; S.F *= .74; S.T -= 17; out = { x: '「行使価額の修正条項つき新株予約権」。説明は30分。株価が落ちるのは、3日。', b: 1 }; }
    if (k === 'tekko') { const m = Math.max(20, S.gross * .25); S.cash += m; S.comps.forEach(c => { c.m -= 11; if (c.koyo) S.st.prom++; }); out = { x: 'ボーナスを止め、支払いを待ってもらい、社長の給料はゼロ。士気は下がったが、月末はこえた。', b: 1 }; }
    addLog(S, 'fund', '資金ショート寸前。' + ({ sell: '会社を1つ売って', yami: '高い金利で借りて', ms: '条件の悪い増資で', tekko: 'ボーナスを止めて' })[k] + 'しのいだ');
  } else if (o.t === 'agm') { }
  update(S); return out;
}
export const retCost = c => Math.max(.5, c.eb * c.dep * .45);
export const vars = (S, o) => ({ c: S.comps.find(z => z.id === o.c) || null, amt: o.amt || 0, x: o.x || '', S });
// 出来事のなかで使う道具
export const H = S => ({
  p: x => R(S) < x, cash: m => { S.cash += m; }, T: m => { S.T = clamp(S.T + (m < 0 && has(S, 'todo') ? m * .6 : m), 0, 100); }, B: m => { S.B = clamp(S.B + m, 0, 100); },
  m: (c, k) => { if (c) c.m = clamp(c.m + k, 0, 100); }, all: k => S.comps.forEach(c => { c.m = clamp(c.m + k, 0, 100); }), bias: (c, k) => { if (c) c.bias = clamp(c.bias + k, -30, 20); }, eb: (c, k) => { if (c) c.eb *= 1 + k; }, F: k => { S.F *= k; },
  quit: (c, r) => { if (!c) return 0; const n = Math.min(c.emp - 1, Math.max(1, Math.round(c.emp * r))); c.emp -= n; S.st.quit += n; return n; }, integ: (c, k) => { if (c) c.integ = clamp(c.integ + k, 0, 100); }, keygo: c => keygo(S, c), prom: c => { if (c && c.koyo) { S.st.prom++; c.koyo = 0; c.m = clamp(c.m - 20, 0, 100); return 1; } return 0; }, has: e => has(S, e), yen
});
function keygo(S, c) { if (!c.key || !c.key.s) return; c.key.s = 0; c.eb *= 1 - c.dep * rr(S, .4, .75); c.m = clamp(c.m - 9, 0, 100); S.st.keyl++; const n = Math.max(1, Math.round(c.emp * .05)); c.emp = Math.max(1, c.emp - n); S.st.quit += n; addLog(S, 'key', `${c.n}のキーマン・${c.key.n}さんが退職`, { c: c.id }); }

// ── M&A室長に「まかせる」：ふつうの判断を、代わりに答える
export const canAuto = S => { const o = S.q[0], x = o && o.id && S.deals.find(z => z.id === o.id); if (!o || !has(S, 'ayase')) return false; if (o.t === 'day1') { const c = S.comps.find(z => z.id === o.id); return !!(c && c.auto); } if (!x || !x.auto) return false; return o.t !== 'ddrep' || !x.hid.some(h => h.f && !ISSUE[h.id].good && h.c > .5); };
export function autoAns(S) {
  const o = S.q[0], x = S.deals.find(z => z.id === o.id), f = x && fair(x.ebs);
  if (o.t === 'meet') return x.ask / x.ebs > f * 1.6 ? { no: 1 } : { ask: Object.entries(ARCH[x.ar].r).sort((a, b) => b[1][0] - a[1][0]).slice(1, 3).map(z => z[0]), ev: x.ask * 1.05, koyo: 1, hosho: 1, stay: 365 };
  if (o.t === 'counter') return x.cev / x.ebs > f * 1.6 ? { no: 1 } : {}; if (o.t === 'ddsel') return { scope: ['fin', 'legal', 'labor', 'biz'] }; if (o.t === 'ddrep') return { k: 'warr', debt: .6 };
  const c = S.comps.find(z => z.id === o.id), p = S.fl.dp || 'taiwa'; return { speech: c.fst ? 'zen' : 'mamoru', plan: p, ret: S.cash > retCost(c) * 2 && c.dep > .2 };
}
// ── 操作の記録（同じ種と記録から、同じ結果をもう一度計算できる。順位のたしかめ用）
export const act = (S, k, ...a) => { const r = A[k](S, ...a); if (typeof r !== 'string') (S.act = S.act || []).push([S.d, k, ...a]); return r; };
export const ans = (S, a) => { (S.act = S.act || []).push([S.d, '=', a]); return answer(S, a); };
export function replay(seed, name, acts) { const S = create(seed, name); let i = 0; for (let g = 0; g < 60000 && !S.over; g++) { while (i < acts.length && acts[i][0] === S.d && !S.over) { const z = acts[i]; if (z[1] === 'dp') S.fl.dp = z[2]; else if (z[1] === '=') { if (!S.q.length) return null; answer(S, z[2]); } else { const r = A[z[1]](S, ...z.slice(2)); if (typeof r === 'string') return null; } i++; } if (S.q.length) return null; tick(S); } return S; }

// ── 1日すすめる
export function tick(S) {
  if (S.over || S.q.length) return; S.d++;
  const e = S.eb; S.cash += (e * (e > 0 ? .67 : 1) - S.debt * rate(S)) / 365; S.st.int += S.debt * rate(S) / 365; const am = S.debt * .05 / 365; S.debt -= am; S.cash -= am;
  for (const b in S.br) if (S.d >= S.br[b]) { const k = BROKER[b]; if (S.deals.filter(x => x.st === 'teaser').length < 7) { const x = makeDeal(S, b); S.deals.push(x); S.fresh = x.id; } S.br[b] = S.d + Math.round(k.freq * rr(S, .6, 1.5)); }
  for (const x of S.deals.slice()) { advDeal(S, x); if (S.q.length) break; }
  if (S.d % 7 === 0) week(S);
  if (S.d % 28 === 0) { S.hist.push([S.d, Math.round(S.cap)]); }
  if (S.d % 365 === 0) year(S);
  if (S.ipo && !S.listed && S.d >= S.ipo) { if (S.T < 35 || S.eb < 90) { S.ipo = S.d + 180; q(S, { t: 'msg', k: 'ipong' }); } else { S.listed = 1; S.ipo = 0; const m = S.cap * .22; S.cash += m; S.F *= .74; S.T = Math.max(S.T, 56); update(S); S.px = S.cap = S.raw; addLog(S, 'ipo', `東京の市場に上場。${yen(m)}を調達`); news(S, `${S.name}、本日上場。初値は公開価格を上回る`, 'g'); q(S, { t: 'msg', k: 'ipo', m }); } }
  if (S.mile < MILE.length && S.cap >= MILE[S.mile][0]) { const k = S.mile++; if (k < MILE.length - 1) { addLog(S, 'mile', `会社の値段が${MILE[k][1]}をこえた`); q(S, { t: 'msg', k: 'mile', i: k }); } }
  if (S.cap >= GOAL && S.listed) return end(S, 'goal');
  if (S.d >= LIMIT) return end(S, 'time');
  if (S.cash < 0 && !S.q.length) { if (S.nq >= 3) return end(S, 'cash'); S.neg++; S.nq = (S.nq || 0) + 1; q(S, { t: 'fund' }); }
}
function week(S) {
  update(S); if (S.ov > .05) S.st.over++;
  const me = fxs(S, 'mor');
  for (const c of S.comps) {
    const P = PLAN[c.plan], w = c.integ < 100;
    const tg = 49 + (c.own ? 14 : 0) + me * .8 + (c.mm || 0) + (w ? P.mor : 8) + c.bias + (S.T - 50) * .08 - Math.min(1.6, S.ov) * (c.own ? 10 : 20) + (c.fd > 0 && w ? 4 : 0);
    c.m = clamp(c.m + (tg - c.m) * .06 + (R(S) - .5) * 4, 0, 100); c.bias *= .988; if (R(S) < .013) c.mm = R(S) < .10 && S.d - c.day < 1500 ? -44 : (R(S) - .66) * 42; if (c.fd > 0) c.fd = Math.max(0, c.fd - 7);
    if (w && !c.own) { c.integ = Math.min(100, c.integ + P.rate * (1 + fxs(S, 'pmi')) / (1 + S.ov * 1.4) * (c.fd > 0 ? .85 : 1) * (c.m < 30 ? .5 : 1)); if (c.integ >= 100) { news(S, `${c.n}の統合が完了`, 'g'); addLog(S, 'integ', `${c.n}の統合が完了（${S.d - c.day}日）`, { c: c.id }); S.done = c.id; } }
    if (c.m < 40) { const n = c.emp * (40 - c.m) * .0013, k = Math.floor(n + R(S)); c.emp = Math.max(1, c.emp - k); S.st.quit += k; } else if (c.m > 48 && c.emp < c.emp0) c.emp = Math.min(c.emp0, c.emp + Math.max(R(S) < .5 ? 1 : 0, Math.round((c.emp0 - c.emp) * .025))); if (c.m > 66) { c.eb *= 1.0007; if (c.own) c.eb *= 1.0006; }
    if (c.key && c.key.s && c.key.ret < S.d && c.m < 50 && R(S) < (50 - c.m) * .0011 * (1 - fxs(S, 'key'))) { q(S, { t: 'event', ev: 'keyman', c: c.id }); return; }
    if (!c.own && !S.fl.fw && S.st.won >= 2 && c.day > (S.fl.first || 0) && S.d - c.day > 70 && S.d - c.day < 400 && c.m < 63 && c.emp >= 5) { S.fl.fw = 1; c.m = 24; c.wo = S.d + 1500; S.wq = S.d + 200; q(S, { t: 'walkout', id: c.id, first: 1 }); return; }
    if (!c.own && c.m < 31 && c.emp >= 4 && !(c.wo > S.d) && !(S.wq > S.d) && R(S) < .13) { c.wo = S.d + 1500; S.wq = S.d + 110; q(S, { t: 'walkout', id: c.id }); return; }
    for (const h of c.hid) if (!h.done && R(S) < (h.f ? .010 : .0075)) { h.done = 1; const I = ISSUE[h.id]; let L = h.c * c.eb * (h.f ? .55 : .9); if (I.good) { S.cash -= L; news(S, `${c.n}で、うれしい発見。${I.n}`, 'g'); addLog(S, 'found', `${c.n}で「${I.n}」を発見。${yen(-L)}のプラス`); continue; } const back = h.w ? L * .7 : 0; const big = L > S.gross * .035 || S.st.issN < 4; if (big) q(S, { t: 'issue', c: c.id, h: h.id, L, back, f: h.f }); else news(S, `${c.n}で「${I.n}」が発覚（${yen(L - back)}）`, 'b'); S.cash -= L - back; S.st.iss += L - back; S.st.issN++; if (h.id === 'izon') c.eb *= .72; if (h.id === 'funshoku') { c.eb *= .68; S.T -= S.listed ? 9 : 0; } if (h.id === 'kizuna') keygo(S, c); if (h.id === 'sosho' || h.id === 'dojo') S.T -= 4; c.m -= 5; addLog(S, 'issue', `${c.n}で「${I.n}」が表に出た（損失 ${yen(L - back)}）`, { c: c.id, L: L - back, h: h.id, f: h.f }); return; }
    if (c.earn && S.d - c.day > 720) { const ok = eff(c) > c.eb * .92; if (ok) S.cash -= c.earn; addLog(S, 'earn', ok ? `${c.n}の業績が目標をこえ、残りの代金${yen(c.earn)}を支払った` : `${c.n}の業績が目標にとどかず、残りの代金の支払いはなし`); c.earn = 0; }
  }
  // 株価（会社の値段）は、少しずつ動く
  S.T = clamp(S.T + (52 + (has(S, 'todo') ? 9 : 0) - S.T) * .011, 0, 100); S.B = clamp(S.B + (S.lev < 2.5 ? .05 : -.04), 0, 100); update(S);
  S.cap += (S.raw - S.cap) * .16; if (S.listed) S.cap *= 1 + (R(S) - .5) * .035; S.px = S.cap;
  if (S.lev > levLimit(S) * 1.45 && S.debt > 50) { if (++S.cov === 13) q(S, { t: 'event', ev: 'covenant' }); if (S.cov > 60) { S.cov = 0; S.B -= 15; const m = Math.min(S.debt * .3, Math.max(0, S.cash) + S.debt * .15); S.debt -= m; S.cash -= m; addLog(S, 'cov', '約束（財務制限条項）を守れず、銀行が一部の返済をもとめた'); } } else S.cov = 0;
  if (!S.q.length && S.d - S.lastEv > 65 && R(S) < .11) rollEvent(S);
}
function rollEvent(S) {
  const cand = []; for (const [id, e] of Object.entries(EV)) { if (e.w === 0 || S.d < (S.used[id] || 0)) continue; const r = e.c ? e.c(S) : true; if (!r) continue; const cs = Array.isArray(r) ? r : null; if (cs && !cs.length) continue; cand.push([id, e.w || 1, cs]); }
  let t = cand.reduce((a, b) => a + b[1], 0) * R(S); for (const [id, w, cs] of cand) if ((t -= w) <= 0) { const c = cs ? pick(S, cs) : null, e = EV[id]; S.used[id] = S.d + (e.re || 1500); S.lastEv = S.d; q(S, { t: 'event', ev: id, c: c && c.id, amt: e.amt ? e.amt(S, c) : 0, x: pick(S, SEI) }); return; }
}
function year(S) {
  if (S.nq && S.d % 1095 === 0) S.nq--;
  S.yr.push(S.eb); const y = S.yr.length; let bad = null;
  for (const c of S.comps) if (!c.own && S.d - c.day > 500 && !c.imp && eff(c) < c.paid / fair(c.eb) * .52) { bad = c; break; }
  if (bad) { bad.imp = 1; S.st.imp++; const L = bad.paid * .7; addLog(S, 'imp', `${bad.n}ののれんを減損（${yen(L)}の損失を計上）`, { c: bad.id, L }); if (S.listed) { S.T = clamp(S.T - (has(S, 'todo') ? 7 : 12), 0, 100); S.B -= 4; } q(S, { t: 'msg', k: 'imp', c: bad.id, L }); }
  if (S.listed && y > 1) { const g = S.eb / Math.max(1, S.yr[y - 2]) - 1; const up = g > .08; S.T = clamp(S.T + (up ? 6 : g < 0 ? -10 : -2), 0, 100); news(S, up ? `${S.name}、増益を発表。株主も納得` : g < 0 ? `${S.name}、減益。説明会は荒れ模様` : `${S.name}、利益は横ばい`, up ? 'g' : g < 0 ? 'b' : 'n'); if (S.T < 14 && R(S) < .5 + (60 - S.F) / 150) return end(S, 'fired'); }
}
export function end(S, k) { update(S); S.over = k; S.hist.push([S.d, Math.round(S.cap)]); addLog(S, 'end', { goal: '時価総額1兆円に到達', cash: '資金ショートで倒産', fired: '株主総会で社長を解任された', time: '30年がたち、引退した' }[k]); }

// ── 順位と、うまくいった理由
export const RANKS = [[3900, 'SSS', '伝説の買収王'], [4500, 'SS', '日本経済の台風の目'], [5100, 'S', '統合の達人'], [5800, 'A', '一流のグループ経営者'], [6700, 'B', '堅実な名経営者'], [8200, 'C', '粘りの社長'], [99999, 'D', '30年がかりの大器晩成']];
export const rank = S => S.over === 'goal' ? RANKS.find(r => S.d <= r[0]) : S.cap >= 1e5 ? [0, 'E', 'あと一歩だった大社長'] : S.cap >= 1e4 ? [0, 'F', '地元で知られた社長'] : [0, 'G', '授業料をはらった社長'];
export function review(S) {
  const cs = S.comps.filter(c => !c.own), n = Math.max(1, S.st.won), good = [], bad = [], P = (k, a, w, t, d, l) => a.push({ k, w, t, d, l });
  const quitR = S.st.quit / Math.max(1, S.comps.reduce((a, c) => a + c.emp0, 0)), av = cs.reduce((a, c) => a + c.m, 0) / Math.max(1, cs.length), dd = S.st.ddN / n, ind = {}; cs.forEach(c => ind[c.ind] = (ind[c.ind] || 0) + 1); const top = Object.entries(ind).sort((a, b) => b[1] - a[1])[0], ta = (S.st.plan.taiwa || 0) / n, ky = (S.st.plan.kyuso || 0) / n, wk = Math.max(1, S.d / 7);
  if (n >= 3 && av > 58) P('g1', good, 3 + (av - 58) / 8, '買った会社の士気が、高いままだった', `グループの平均の士気は ${Math.round(av)}。辞める人が少ないと、買った利益がそのまま残る。`, 'baikyakugo-jugyoin');
  if (ta > .5) P('g2', good, 2.6, '「対話してから統合」を選びつづけた', `${n}社のうち ${S.st.plan.taiwa}社。遠回りに見えて、キーマンと取引先が残る、いちばん確かな道。`, 'pmi-urite');
  if (top && top[1] >= 4) P('g3', good, 2 + top[1] / 5, `同じ業種を、まとめて買った（${IND[top[0]].n} ${top[1]}社）`, '仕入れ・車・事務所をまとめられるので、統合の効果が大きい。ロールアップと呼ばれるやり方。', 'shokei-chigai');
  if (dd >= 2.6) P('g4', good, 1.8 + dd / 4, '買う前に、しっかり調べた', `1社につき平均 ${dd.toFixed(1)}分野を調査。値下げで ${yen(S.st.ddS)} を取りもどした。`, 'dd-gengaku');
  if (S.st.over / wk < .12 && n >= 4) P('g5', good, 2.4, '見きれる数だけ、買った', '本社の余力をこえなかった。買う速さより、見きれる速さが、いちばんの制限だと分かっていた。', 'baikyakugo-jugyoin');
  if (S.listed) { const i = S.log.find(l => l.k === 'ipo'); if (i && i.d < 1900) P('g6', good, 2.3, '早い時期に上場した', `${i.d.toLocaleString()}日目に上場。安く買った会社の利益が、市場では高い倍率で評価されるようになった。`, 'kihongoi'); }
  if (S.st.keyl / n < .12 && n >= 4) P('g7', good, 1.9, 'キーマンを、ほとんど失わなかった', `辞めたキーマンは ${S.st.keyl}人。引きとめの一時金は、安い保険。`, 'ma-go-rishoku');
  if (S.st.raise > 0 && S.over === 'goal') P('g8', good, 1.4, '増資を、うまく使った', `増資で集めたお金は ${yen(S.st.raise)}。借金だけにたよらず、次の買収の元手にした。`, 'kihongoi');
  if (S.st.visit >= 12) P('g9', good, 1.5, '社長が、現場に足を運んだ', `${S.st.visit}回。昼ごはんをいっしょに食べた回数は、決算書にはのらない。`, 'baikyakugo-jugyoin');
  if (S.st.walk) P('b1', bad, 3 + S.st.walk, `社員が、ごっそり辞めた（${S.st.walk}社）`, `辞めた人は全部で ${S.st.quit.toLocaleString()}人。買った値段は、人がいて初めて意味がある。`, 'ma-go-rishoku'); else if (quitR > .25) P('b2', bad, 2.4, '辞める人が、止まらなかった', `辞めた人は全部で ${S.st.quit.toLocaleString()}人。`, 'ma-go-rishoku');
  if (S.st.over / wk > .3) P('b3', bad, 3.2, '買いすぎて、見きれなくなった', `期間の ${Math.round(S.st.over / wk * 100)}% で、本社の余力をこえていた。グループ全体の士気が下がる、いちばんの原因。`, 'baikyakugo-jugyoin');
  if (S.st.keyl / n >= .25) P('b4', bad, 2.5, 'キーマンに、辞められた', `${S.st.keyl}人。取引先も、いっしょにいなくなった。`, 'ma-go-rishoku');
  if (S.st.issN && S.st.iss > 0) P('b5', bad, 1.6 + Math.min(2, S.st.iss / Math.max(1, S.st.paid) * 12), `買ったあとに、問題が出てきた（${S.st.issN}件）`, `損失は合計 ${yen(S.st.iss)}。調査した分野は、1社につき平均 ${dd.toFixed(1)}。`, 'dd-gengaku');
  if (ky > .4) P('b6', bad, 2, '急速統合が多かった', `${S.st.plan.kyuso}社で「100日で全部」。早いかわりに、人が離れやすい。`, 'pmi-urite');
  if (S.st.imp) P('b7', bad, 1.9 + S.st.imp * .3, `のれんの減損が、${S.st.imp}回`, '高く買いすぎたか、買ったあとに利益が落ちた。市場の信頼が、一気に下がる。', 'baikyaku-kakaku-koukai');
  if (S.neg) P('b8', bad, 2 + S.neg * .5, `お金が、なくなりかけた（${S.neg}回）`, '利益が出ていても、現金がなくなれば会社は終わる。', 'saimuchoka');
  if ((S.st.brk.tokkyu || 0) / n > .4) P('b9', bad, 1.7, '急がせる仲介に、乗りすぎた', `${S.st.brk.tokkyu}社。早いかわりに、大事なことが後から出てくる。`, 'second-opinion');
  if (!S.listed && S.over !== 'goal') P('b10', bad, 2.2, '上場しないまま、終わった', '非上場のままだと、会社の倍率は低く、使えるお金も限られる。', 'kihongoi');
  if (S.st.won < 4 && S.d > 2500) P('b11', bad, 2.3, '買う数が、少なすぎた', `${S.st.won}社。慎重さは大事。でも、時間も、お金と同じくらい減っていく。`, 'miokuru');
  if (S.st.prom) P('b12', bad, 1.6, '社員との約束を、やぶった', `${S.st.prom}回。「雇用を守ります」は、いちばん重い約束。`, 'tegami');
  const z = (a, b) => b.w - a.w; return { good: good.sort(z).slice(0, 4), bad: bad.sort(z).slice(0, 4) };
}
export const TYPES = { build: ['ていねい統合型', '人が残るから、強い'], roll: ['業界まとめ買い型', '同じ業種を、束ねて勝つ'], blitz: ['電撃爆買い型', '止まったら、負け'], careful: ['石橋たたき型', '調べて、調べて、買う'], gamble: ['丁半ばくち型', '借りて、買って、祈る'], people: ['昼めし社長型', '現場で、いっしょに食べる'], mix: ['何でも屋コングロマリット型', '気づけば、何屋か分からない'] };
export function typeOf(S) { const n = Math.max(1, S.st.won), ind = {}; S.comps.forEach(c => { if (!c.own) ind[c.ind] = (ind[c.ind] || 0) + 1; }); const top = Math.max(0, ...Object.values(ind)); const s = { build: (S.st.plan.taiwa || 0) / n * 1.5, roll: top / n * 2.4, blitz: (S.st.plan.kyuso || 0) / n * 2 + (S.st.brk.tokkyu || 0) / n, careful: S.st.ddN / n / 3.6, gamble: S.neg * .5 + S.st.over / Math.max(1, S.d / 7) * 1.6, people: S.st.visit / Math.max(1, S.d / 365) / 5, mix: Object.keys(ind).length / 9 }; return Object.entries(s).sort((a, b) => b[1] - a[1])[0][0]; }
