// 3Dへ渡す物：計算の中身 S を、通り・シャッターの向こう・総会・まち・時計屋の形にする
import * as D from './data.js'; import * as G from './engine.js'; import { stage } from './stage.js'; import { lampsOf, cl, sei, esc } from './u.js';
/* いまの通りの流れ（同じ状態なら、計算しなおさない） */
let wc = { s: null, t: -1, W: null }; export const flowNow = S => { if (wc.s !== S || wc.t !== S.tick || wc.m !== S.m) wc = { s: S, t: S.tick, m: S.m, W: G.flow(S) }; return wc.W; };
const hs = s => { let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.codePointAt(0), 16777619); h ^= h >>> 15; h = Math.imul(h, 0x27d4eb2d); return (h ^ h >>> 15) >>> 0; };
/* 看板に入る、6字までの名前 */
/* シャッターの字：名字と、店の種類の間で、2行に */
export const sg2 = (nm, k) => {
  const L = [...String(nm || '')], n = L.length, t = [...(D.TAIL[k] || '')], K = c => /[\u3041-\u3096]/.test(c) ? 0 : /[\u30a1-\u30fc]/.test(c) ? 1 : 2; if (n < 4) return `<s>${esc(nm)}</s>`; let c = Math.ceil(n / 2);
  if (t.length && n > t.length && L.join('').endsWith(t.join(''))) c = n - t.length; else for (const d of [0, -1, 1]) { const i = Math.ceil(n / 2) + d; if (i > 1 && i < n - 1 && K(L[i - 1]) !== K(L[i])) { c = i; break; } }
  const Q = [L.slice(0, c), L.slice(c)].flatMap(x => x.length > 4 ? [x.slice(0, Math.ceil(x.length / 2)), x.slice(Math.ceil(x.length / 2))] : [x]);
  return `<s${Q.length > 2 ? ' class="l3"' : ''} style="--k:${Math.max(...Q.map(x => x.length))}">${Q.map(x => esc(x.join(''))).join('<br>')}</s>`;
};
export const nm6 = l => { const n = String(l.nm || ''); if ([...n].length <= 6) return n; const t = D.TAIL[l.k] || ''; return [...(t && n.endsWith(t) ? t : n)].slice(0, 6).join(''); };
export const nmOf = S => S.cfg.name || 'みなと銀座';
/* 3Dの人の姿（顔の絵と、だいたい合わせる） */
export const who3 = (p, k) => { const h = hs(p?.n || k), a = p?.a ?? 60; return { sex: p?.g || 'm', age: a, hair: h % 8, wear: (hs(k || '') + (h >>> 7) % 3) % 10, face: (h >>> 4) % 4, prop: a > 78 && h % 3 === 0 ? 'tsue' : h % 5 === 0 ? 'neko' : h % 4 === 0 ? 'yunomi' : null }; };
const PLEV = { hyaku: 'hyaku', semi: 'semi', yoichi: 'yoichi', bar: 'bar', asaichi: 'asaichi', obake: 'obake', koko: 'keitora' }, PLDE = { uridashi: 'fuku', shohin: 'uridashi', tanabata: 'tanabata' };
const DECO = { 4: 'sakura', 5: 'koi', 7: 'natsu', 8: 'natsu', 10: 'aki', 11: 'aki', 12: 'xmas', 1: 'shogatsu' };
export const wxOf = (S, m = S.m) => { const mo = G.month(m), r = G.rnd(S.seed, 'wx', m); return S.mk.yuki > .4 && (mo === 12 || mo < 3) && r < .55 ? 'yuki' : r < (mo === 6 ? .5 : .16) ? 'ame' : 'hare'; };
export const lot3 = (S, l) => ({ k: l.k, st: l.st === 'open' ? (l.neo && S.m - l.m0 < 2 ? 'new' : l.yure === 1 && !l.res ? 'last' : 'open') : l.st, nm: nm6(l), lit: !!l.live && l.st !== 'gone', old: l.old, art: l.art ? 1 + l.id % 6 : 0, pow: l.st === 'open' ? cl((G.enOf(l) - .5) / .66) : 0, me: !!l.me, late: !!(l.yr && S.pol.yoru) || D.KIND[l.k].c === 'yoru' });
const roof3 = S => S.roof.st === 'half' ? (S.from ? 'half2' : 'half1') : S.roof.st;
/* あぶなさ：お金がない、総会で「解散」が多い */
export const darkOf = S => S.over && S.over.why !== 'end' ? .85 : S.cash < 0 ? .55 : S.m < 3 && !S.hist.length ? .16 : 0;
export function toriState({ S }, o = {}) {
  if (!S) return; const W = flowNow(S), R = S.last, mo = G.month(S.m), t = S.th, p = o.plan !== undefined ? o.plan : S.plan?.k; delete o.plan;
  stage.tori({ name: nmOf(S), loc: S.cfg.loc, month: mo, time: 'hiru', wx: wxOf(S), lots: S.lots.map(l => lot3(S, l)), roof: roof3(S), roofAge: cl(S.roof.wear / 100), lamps: lampsOf(S.cash), led: !!t.led, walk: { flow: (R && !o.now ? R.sum : W.sum).map(Math.round), mix: W.mix }, deco: PLDE[p] || (S.air > 30 ? DECO[mo] || null : mo === 1 ? 'shogatsu' : null), ev: PLEV[p] || null, dark: darkOf(S),
    things: { bench: t.bench ? 4 : 0, toilet: t.toilet, tile: t.tile, flag: t.flag, cam: t.cam, post: 1, hana: S.clean > 62 ? 3 : S.clean > 50 ? 2 : S.clean > 36 ? 1 : 0, tokei: S.flags.ugoku ? 1 : 0, cat: 1, hato: S.roof.st !== 'none' && S.clean < 55 ? 1 : 0, tsubame: mo >= 4 && mo <= 7 && S.flags.tsub ? 1 : 0, chari: cl(t.chari), gomi: cl((56 - S.clean) / 40), nobori: S.kt > 20 || S.plan ? 1 : 0 }, ...o });
}
/* 題名の画面で見せる、はじまりの通り（だれも、手をあげる前の夜） */
export const TITLE = { loc: 'juta', name: 'みなと銀座', month: 6, time: 'yoru', wx: 'hare', roof: 'old', roofAge: .66, lamps: 3, dark: .3 };
export const lots0 = (loc, who = 'na') => D.START_LOTS[loc].flatMap((r, s) => r.split(' ').map((z, x) => { const [k, o] = z.split('.'), h = hs(k + x + s); return { k, st: o === 'o' ? 'open' : 'shut', nm: (['青柳', '秋本', '井上', '大沢', '笠井', '川端', '菊地', '小松', '島田', '高木', '竹内', '田代', '塚本', '寺田', '永井', '野口', '平野', '堀', '丸山', '水野', '森下', '安田', '横田', '若林'][h % 24] + (D.TAIL[k] || '')).slice(0, 6), lit: G.hasLive(k) && h % 3 !== 0, old: o === 'o' ? .3 + h % 30 / 100 : .5 + h % 45 / 100, art: 0, pow: .3 + h % 40 / 100, me: false, late: D.KIND[k].c === 'yoru' }; }));
export function titleState(o = {}) { stage.tori({ ...TITLE, lots: lots0('juta'), walk: { flow: Array.from({ length: 20 }, (_, x) => Math.round(120 * Math.exp(-x * .1))), mix: { kin: .3, kazo: .1, hatara: .3, gaku: .1, kanko: 0, yoru: .2 } }, deco: null, ev: null, things: { bench: 0, toilet: 0, tile: 0, flag: 0, cam: 0, post: 1, hana: 1, tokei: 0, cat: 1, hato: 0, tsubame: 0, chari: .3, gomi: .1, nobori: 0 }, ...o }); }
export function setupState(U) { const s = U.set; stage.tori({ ...TITLE, name: s.name || s.autoName || 'みなと銀座', loc: s.loc, month: 4, time: s.step === 3 ? 'yu' : s.step === 2 ? 'asa' : 'hiru', lamps: 12, dark: 0, lots: lots0(s.loc), walk: { flow: Array.from({ length: 20 }, (_, x) => Math.round((s.loc === 'eki' ? 720 : 460) * Math.exp(-x * .05))), mix: { kin: .35, kazo: .2, hatara: .2, gaku: .1, kanko: s.loc === 'mon' ? .3 : .05, yoru: .1 } } }); }

/* シャッターの向こう */
export function uchiState({ S }, id, o = {}) {
  const l = S.lots[id]; if (!l || !l.p) return; const nap = S.m % 3; stage.uchi({ k: l.k, nm: nm6(l), st: l.st === 'open' ? 'open' : 'shut', bld: id * 7 % 5, old: l.old, time: ['hiru', 'yu', 'yoru'][(id + nap) % 3], live: !!l.live, side: l.s, why: l.why && l.why !== 'tokei' && l.why !== 'honbu' ? l.why : l.why === 'honbu' ? 'tooi' : 'nimotsu', who: who3(l.p, l.k), me: S.cfg.who, cut: l.know >= 1 && l.st !== 'open' ? 1 : 0, fix: l.st === 'ok' ? 1 : l.pj ? .5 : 0, ...o });
}
/* 総会：席の人。ok は、いまの気持ち（1 解散に賛成／0 まよい／−1 つづけたい） */
export function shukaiState({ S }, o = {}) {
  const mt = o.mt || 'kaisan', lim = o.n ?? 99, ok = o.ok || {}, ids = o.ok ? Object.keys(o.ok).map(Number) : G.voters(S).map(l => l.id), mm = o.m ?? S.m; if (!o.ok) { const t = G.tally(S, mt); for (const i of t.yes) ok[i] = 1; for (const i of t.no) ok[i] = -1; } delete o.mt; delete o.ok; delete o.m; delete o.n;
  stage.shukai({ title: mt === 'kaisan' ? '第1号議案 解散について' : '第2号議案 屋根について', time: 'yoru', month: G.month(mm), me: S.cfg.who, boxed: false, seats: ids.map(i => S.lots[i]).filter(l => l?.p).map(l => ({ id: l.id, k: l.k, who: who3(l.p, l.k), ok: ok[l.id] || 0, here: l.st === 'open' || hs(l.p.n + mm) % 3 > 0, me: false })).filter(s => lim > 90 || s.here).slice(0, lim), ...o });
}
/* まち：お金の行き先。徒歩10分の人たちの、1か月の買い物を分ける */
const RWK = { mall: 'mall', sup: 'sup', drug: 'drug', conbi: 'conbi', road: 'mall', tonari: 'sup' };
export function shareOf(S) {
  const wal = 8200 * Math.pow(10, S.mk.big * .1) * 43000, mine = cl((S.last?.sales ?? 15e6) / wal, .004, .4), A = { mall: 0, sup: 0, drug: 0, conbi: 0, net: 0 }, w = { kin: .3, kazo: .34, hatara: .24, gaku: .06, kanko: 0, yoru: .06 }, B = { mall: .36, sup: .5, drug: .2, conbi: .16, road: .1, tonari: .05 }; for (const r of S.rv) if (r.st !== 'gone') A[RWK[r.kind]] += B[r.kind] * r.pow; A.net = .3 * (1 + .05 * S.m / 12); let t = 0; for (const k in A) t += A[k]; for (const k in A) A[k] = A[k] / t * (1 - mine); return { tori: mine, ...A, wal };
}
export const rv3 = r => ({ id: r.id, name: r.n, kind: r.kind, d: r.d, ang: r.ang, pow: cl(r.pow / 1.4), seo: .4 + r.pow * .2, map: .4 + r.pow * .25, ai: .3 + r.pow * .2, st: r.st });
export function machiState({ S, U }, o = {}) { if (!S) return; const l = S.lv, sh = shareOf(S); delete sh.wal; stage.machi({ seed: S.seed % 997, loc: S.cfg.loc, month: G.month(S.m), time: 'yu', snow: wxOf(S) === 'yuki', view: 'saifu', year: G.year(S.m), share: sh, tori: { name: nmOf(S), open: G.openN(S), lamps: lampsOf(S.cash), roof: roof3(S), pow: cl(S.air / 100), map: l.meo / 100, seo: l.seo / 100, ai: l.llmo / 100 }, rivals: S.rv.slice(-12).map(rv3), order: null, old: S.mk.old, ...o }); }
/* 時計屋と、からくり */
export function tokeiState({ S }, o = {}) { const l = S.lots.find(l => l.k === 'tokei'), ks = S.lots.filter(l => l.p || l.st !== 'shut'); stage.tokei({ ch: S.flags.tk || 0, scene: 'auto', name: l ? nm6(l) : '時計店', me: S.cfg.who, deshi: S.flags.deshi ? 1 : 0, dolls: ks.slice(0, 40).map((l, i) => ({ k: l.k, st: l.st === 'open' ? 'open' : l.st === 'gone' ? 'gone' : 'shut', c: i % 8 })), ...o }); }
export { hs };
