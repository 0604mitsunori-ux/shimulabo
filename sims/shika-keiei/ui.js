// この歯医者、あと3ヶ月でつぶれます。— 画面の流れ（題名 → 開院のしたく → 毎月 → 閉院／10年）
import * as D from './data.js'; import * as G from './engine.js'; import * as V from './rivals.js'; import { EVENTS } from './events.js'; import { whatif, ym } from './whatif.js'; import { sfx } from './sfx.js'; import { stage } from './stage.js';
import { $, $$, esc, n0, yen, sgn, man, pct, last, cl, dateOf, short, PT, ownerFace, evFace, WHOIS, cash0, debtOf, cashChart, h2, rivalFace } from './u.js';
import * as P from './pages.js'; import * as SU from './setup.js'; import { advise, standing, visitsOf, outlook } from './advise.js'; import { stageOf, xray, SHINDAN, arch, slots, alive, tooth } from './arch.js'; import { closeCard, yearCard } from './town.js'; import { fact, factCard, factDlg, factOf } from './u2.js'; import { FACTS } from './facts.js';
const U = { scr: 'title', tab: 'now', open: null, vend: null, redo: 0, ph: 'map', w: 'near', loan: {}, busy: 0, set: null, fast: 0, riv: null, hire: null, tooth: null, seenF: {} }, KEY = 'sk1', Q = new URLSearchParams(location.search);
let S = null, C = null;
const SNOW = ['北海道', '青森県', '岩手県', '秋田県', '山形県', '新潟県', '富山県', '石川県', '福井県', '長野県', '福島県'];
const NAMES = ['まだまだ歯科', 'たぶん大丈夫歯科', 'これから歯科', 'かけだし歯科', 'あしたもある歯科', 'ぎりぎり歯科', 'ど根性歯科', 'なんとかなる歯科'];
const ga = (n, p) => { try { gtag('event', n, p); } catch (e) {} };
const rowOf = code => C.rows.find(r => r[0] === code), prefOf = row => C.pref[+row[0].slice(0, 2) - 1], calm = () => matchMedia('(prefers-reduced-motion:reduce)').matches, narrow = () => innerWidth < 900;
const newSet = () => { const seed = Math.floor(Math.random() * 1e9); return { step: 0, seed, pref: null, q: '', more: 0, row: null, loc: 'jutaku', size: 'm', level: 1, who: 'kinmu', naikan: 'self', loan: null, name: '', out: {}, autoName: NAMES[seed % NAMES.length] }; };

/* ── 3D：医院・街・歯 ── */
const KIND = { old: 'old', std: 'old', new: 'new', chain: 'chain', kids: 'kids', spec: 'ortho', mall: 'mall' }, snowy = p => SNOW.some(x => x.startsWith(p.replace(/[都府県]$/, '')));
function clinicState(o = {}) {
  if (!S) return; const l = last(S), g = S.shop.gear, n = k => S.staff.filter(s => s.role === k && s.start <= S.m).length, load = l ? l.load : .35, sick = S.mods.some(m => m.why && m.why.includes('倒れて')), P0 = S.pol;
  stage.clinic({ loc: S.cfg.loc, urban: S.mk.u, snow: snowy(S.mk.pref), month: G.month(S.m), time: 'day', chairs: Math.min(6, S.shop.chairs), level: S.shop.level, sign: S.shop.sign, name: S.cfg.name, crowd: cl(load * .85, .05, 1.4), busy: cl(load, .05, 1), dr: n('dr'), dh: n('dh'), da: n('da'), rc: n('rc'), owner: !sick, tired: cl(1 - S.own.hp / 100, 0, 1), dirt: cl(S.shop.dirt / 90, 0, 1), cert: Object.values(S.cert).reduce((a, b) => a + b, 0) + Object.keys(S.own.u).length,
    gear: { ct: !!g.ct, micro: !!g.micro, scanner: !!g.scanner, vacuum: !!g.vacuum, kids: !!g.kids, checkout: !!g.checkout, monitor: S.shop.level > 1 }, flags: { open: !S.over || S.over.why === 'end', flowers: S.m === 0, recruit: Object.values(P0.hire).some(x => x !== 'off'), van: !!g.visit, tent: false }, ...o });
}
const rv3 = (r, S0) => ({ id: r.id, name: r.n, kind: KIND[r.k], d: r.d, ang: r.ang, pow: cl(visitsOf(r) / 900, .04, 1), seo: r.seo / 100, map: r.map / 100, ai: r.ai / 100, ad: r.ad / 100, st: r.st });
function townState(o = {}) { if (!S) return; const l = S.lv; stage.town({ seed: S.seed % 997, urban: S.mk.u, snow: snowy(S.mk.pref), month: G.month(S.m), time: 'day', me: { loc: S.cfg.loc, name: S.cfg.name, pow: cl((last(S)?.served || 60) / 900, .04, 1), seo: l.seo / 100, map: l.meo / 100, ai: l.llmo / 100 }, rivals: slots(S).map(r => rv3(r)), view: U.tab === 'promo' ? U.ph : 'people', ...o }); }
function setupState() {
  const s = U.set; if (!s?.row) return; const pf = prefOf(s.row), mk = s.mk = G.market(s.row, pf, s.loc), nm = s.name || s.autoName;
  stage.clinic({ loc: s.loc, urban: mk.u, snow: snowy(mk.pref), month: 4, time: 'day', chairs: D.SIZES[s.size].chairs, level: s.level, sign: s.level ? 1 : 0, name: nm, crowd: s.naikan ? .8 : .2, busy: .3, dr: 0, dh: 0, da: 1, rc: 1, owner: true, tired: 0, dirt: s.level ? 0 : .25, cert: s.who === 'daigaku' ? 2 : 0, gear: { ct: false, micro: false, scanner: false, vacuum: false, kids: false, checkout: false, monitor: s.level > 1 }, flags: { open: true, flowers: true, recruit: false, van: false, tent: !!s.naikan } });
  const k = [s.row[0], s.loc, s.seed].join(); if (U.rk !== k) { U.rk = k; U.rv = G.newGame({ seed: s.seed, code: s.row[0], loc: s.loc, size: s.size, level: s.level, who: s.who, loan: D.WHO[s.who].loan, name: nm }, s.row, pf).rv; }
  stage.town({ seed: s.seed % 997, urban: mk.u, snow: snowy(mk.pref), month: 4, time: 'day', me: { loc: s.loc, name: nm, pow: .1, seo: 0, map: .05, ai: 0 }, rivals: U.rv.slice(0, 14).map(r => rv3(r)), view: 'people' });
}
/* どの場面を見せるか */
const CF = { now: 'all', staff: 'chair', shop: 'all', me: 'office', money: 'front' };
function look() {
  if (U.busy || $('#ov .ev,#ov .heiin,#ov .yr')) return; const s = U.set;
  if (U.scr === 'title') return stage.show('tooth');
  if (U.scr === 'setup') { if (s.step <= 1 && s.row) { stage.show('town'); stage.focus('town', s.step ? 'me' : 'all'); } else if (s.row) { stage.show('clinic'); stage.focus('clinic', s.step === 3 ? 'chair' : s.step === 2 && !s.naikan ? 'all' : s.step === 2 ? 'front' : 'all'); } else stage.show('tooth'); return; }
  if (!S) return; if (S.over) { stage.show('clinic'); return stage.focus('clinic', S.over.why === 'end' ? 'all' : 'front'); }
  if (U.tab === 'promo') { stage.show('town'); stage.focus('town', 'all'); } else if (U.tab === 'town') { stage.show('town'); stage.focus('town', U.riv && U.riv !== 'me' ? U.riv : 'all'); } else if ((U.tab === 'shop' || U.tab === 'me') && U.tooth) { stage.tooth(U.tooth, 1); stage.show('tooth'); } else { stage.show('clinic'); stage.focus('clinic', CF[U.tab] || 'all'); }
}

const safe = () => { const w = $('#v3').clientWidth, h = $('#v3').clientHeight; stage.safe(narrow() ? { top: 36, bottom: U.scr === 'game' ? 70 : 12, left: 0, right: 0, tooth: { top: 42, bottom: 10 } } : { tooth: { top: 56, bottom: 26 }, top: U.scr === 'game' ? Math.min(150, h * .18) : 50, bottom: U.scr === 'game' ? 92 : 20, left: 0, right: 0, w, h }); };
/* ── レントゲンの札 ── */
let hgKey = '';
function notice() {
  let t = '', sm = '', st = 0, k = 'none', c = '';
  if (U.scr === 'title') { hgKey = ''; $('#hg').innerHTML = ''; return; }
  if (U.scr === 'setup' || !S) { k = 'none'; }
  else if (S.over) { st = S.over.why === 'end' ? 0 : 5; t = S.over.why === 'end' ? '10年、<br>抜けませんでした。' : '抜けました。'; k = 'over'; }
  else { const r = G.runway(S), y = n => n >= 12 ? `<b>${Math.floor(n / 12)}</b>年${n % 12 ? `<b>${n % 12}</b>か月` : ''}` : `<b>${n}</b>か月`; st = stageOf(S, r); S._st = st;
    if (S.cash < 0) { const n = Math.max(1, 4 - S.red); t = `この歯医者、<br><span class="nw">あと<b>${n}</b>か月で</span><br>つぶれます。`; sm = '通帳が0円より上にもどれば助かる'; k = 'd' + n; }
    else if (r == null) { const n = Math.floor(S.cash / G.fixedCost(S)); t = `だれも来なければ<br><span class="nw">あと<b>${n}</b>か月で</span><br>お金がなくなる。`; k = 's' + n; }
    else if (r === Infinity || r > 60) { t = `この歯医者、<br>しばらく<br>つぶれません。`; k = 'ok'; }
    else { t = `この歯医者、<br><span class="nw">あと${y(r)}で</span><br>つぶれます。`; sm = '直近3か月のペースが続いた場合'; k = 'n' + r; if (r > 12 && r % 12) c = 'long'; } }
  k += st; if (k === hgKey) return; const old = hgKey; hgKey = k; $('#hg').innerHTML = t ? `<div class="film s${st} ${c} ${old ? 'chg' : 'new'}"><div class="xw">${xray(st)}<span class="dx">${S.over && S.over.why !== 'end' ? '閉院' : `診断 <b>${SHINDAN[Math.min(4, st)]}</b>`}</span></div><div class="fmx"><p>${t}</p>${sm ? `<small>${sm}</small>` : ''}</div></div>` : ''; if (t && old && st >= 3) sfx.play('film');
}
const say = (t, c = '') => { while ($('#say').children.length > 1) $('#say').firstChild.remove(); const e = document.createElement('span'); e.className = c; e.textContent = t; $('#say').append(e); setTimeout(() => e.remove(), 3700); };

/* ── 画面を出す ── */
function draw(top) {
  const dk = $('#dk'), sc0 = $('#g').dataset.scr; $('#g').dataset.scr = U.scr; if (sc0 !== U.scr) safe(); $('#g').dataset.tab = U.tab; notice(); clearTimeout(U.lt); U.lt = setTimeout(look, 30); $('#hud').hidden = U.scr !== 'game' || !S?.hist.length; $('#snd').textContent = sfx.on ? '音あり' : '音なし';
  if (U.scr === 'title') return drawTitle(dk); if (U.scr === 'setup') return drawSetup(dk, top); if (U.scr === 'over') return drawOver(dk);
  $('#plate').textContent = `${dateOf(S.m)}　${S.m >= 12 ? `${Math.floor(S.m / 12) + 1}年目` : `${S.m + 1}か月目`}　${short(S.mk.name)}`;
  if (!$('.hd', dk)) dk.innerHTML = `<header class="hd"></header><nav class="tabs" role="tablist" aria-label="カルテのページ"></nav><div class="pg"></div><div class="nx"><button class="go" data-a="next">今月を終える</button><button class="sub" data-a="skip|3">3か月<br>まとめて</button><button class="sub" data-a="skip|12">1年<br>まとめて</button></div>`;
  stage.prep(['silver', 'caries', 'root', 'filling', 'crown', 'denture', 'aligner']); hud(); const bad = {}; for (const [k, , to] of advise(S)) if (k === 'bad' || (k === 'good' && S.cand.length && to === 'staff')) bad[to] = 1;
  $('.hd', dk).innerHTML = P.header(S); $('.tabs', dk).innerHTML = P.TABS.map(([k, t]) => `<button role="tab" data-a="tab|${k}" aria-selected="${U.tab === k}">${t}${bad[k] ? '<em>!</em>' : ''}</button>`).join('');
  const pg = $('.pg', dk), y = pg.scrollTop; pg.innerHTML = P.page(S, U); pg.scrollTop = top ? 0 : y; townState();
  if (narrow()) { const a = $('.tabs [aria-selected=true]', dk), n = $('.tabs', dk); if (a) n.scrollLeft = a.offsetLeft - n.clientWidth / 2 + a.offsetWidth / 2; if (top === 'tab' && scrollY > n.offsetTop) scrollTo(0, n.offsetTop); }
}
function hud() {
  const h = S.hist, a = h[h.length - 1], b = h[h.length - 2]; if (!a) return; const T = standing(S), df = (x, y, u, rev) => { if (!b) return '<small></small>'; const d = Math.round(x - y); return `<small class="${(rev ? d > 0 : d < 0) ? 'r' : ''}">${d === 0 ? '前の月と同じ' : (d > 0 ? '＋' : '−') + n0(Math.abs(d)) + u}</small>`; };
  $('#hud').innerHTML = `<dl><dt>先月みた患者さん</dt><dd>${n0(a.served)}<i>人</i></dd>${df(a.served, b?.served, '人')}</dl><dl><dt>売上</dt><dd>${n0(a.sales / 1e4)}<i>万円</i></dd>${df(a.sales / 1e4, b?.sales / 1e4, '万円')}</dl><dl><dt>新しい患者さん</dt><dd>${n0(a.nw)}<i>人</i></dd>${df(a.nw, b?.nw, '人')}</dl><dl><dt>まわりの歯医者</dt><dd>${n0(alive(S))}<i>軒</i></dd><small>あなたは${T.rank}位</small></dl>`;
}
const CROWD = 65624, KONB = () => fact('konbini_kazu');
function drawTitle(dk) {
  const sv = load(1), a = fact('shika_kazu'), b = KONB(); $('#plate').textContent = ''; U.tooth = null; stage.tooth('crack', sv ? .75 : .5);
  dk.innerHTML = `<div class="pg ttl"><span class="tag">歯科クリニック編</span><h1>この歯医者、<br>あと<b>3</b>ヶ月で<br>つぶれます。</h1>
${a && b ? `<div class="vsn"><p>歯医者は、コンビニより多い。</p><div><span>歯医者<b>${a.big}</b>軒</span><i style="--w:100%"></i></div><div class="k"><span>コンビニ<b>${b.big}</b>店</span><i style="--w:${parseInt(b.big.replace(/,/g, '')) / parseInt(a.big.replace(/,/g, '')) * 100}%"></i></div><button class="src" data-a="src|shika_kazu">実データ</button><button class="src" data-a="src|konbini_kazu">実データ</button></div>` : ''}
<p>日本の1,892の街から場所を選んで、歯医者を開きます。となりも、向かいも、歯医者。衛生士は、なかなか来ません。10年、生き残ってください。</p>
${sv ? `<button class="go" data-a="cont">つづきから<small>${esc(sv.S.cfg.name)}（${sv.S.m + 1 > 12 ? `${Math.floor(sv.S.m / 12) + 1}年目` : `${sv.S.m + 1}か月目`}）</small></button>` : `<button class="go" data-a="setup">街をえらんで、開院する</button>`}<div class="bt">${sv ? '<button class="sub" data-a="setup">新しく開院する</button>' : ''}<button class="sub" data-a="auto">おまかせで開院する</button></div>
<ul class="pts"><li>歯医者の数・人口・家賃・開業のお金・給料は、国の統計や公開された調査がもと。</li><li>集客18種類、学会や研修15種類、ライバルの動き8種類、出来事84種類。</li><li>つぶれたら「何をしておけばよかったか」を、同じ運のまま計算し直して見せます。</li></ul>
<p class="le">1回 15〜40分。とちゅうで閉じても、この端末に残ります。登場する医院・会社・人は、すべて架空です。</p><p class="le"><a class="lk" href="../tenpo-keiei/">ラーメン店編もあります</a></p>${(r => r ? `<h2>あなたの記録</h2>${r}` : '')(recHtml(3))}</div>`;
}
function drawSetup(dk, top) {
  const s = U.set; if (s.row) s.mk = G.market(s.row, prefOf(s.row), s.loc); $('#plate').textContent = s.row ? `${prefOf(s.row)[0]} ${short(s.row[1])}` : '開院のしたく';
  if (!$('.prog', dk)) dk.innerHTML = `<div class="prog"></div><div class="pg"></div><div class="left" hidden></div><div class="nx"></div>`;
  $('.prog', dk).innerHTML = SU.STEPS.map((t, i) => `<button data-a="step2|${i}" class="${i < s.step ? 'ok' : ''}"${i === s.step ? ' aria-current="step"' : ''}${i > 0 && !s.row ? ' disabled' : ''}>${t}</button>`).join('');
  const pg = $('.pg', dk), y = pg.scrollTop; pg.innerHTML = SU.setupPage(U, C); pg.scrollTop = top ? 0 : y; if (top && narrow()) scrollTo(0, Math.min(scrollY, dk.offsetTop));
  const lf = $('.left', dk), q = s.row && s.step > 1; lf.hidden = !q; if (q) lf.innerHTML = SU.leftBar(s); const left = s.row ? SU.leftMoney(s).left : 0; if (s.row && s.step === 1) SU.fillOut(s, C);
  $('.nx', dk).innerHTML = `<button class="sub" data-a="back">もどる</button>${s.step < 4 ? `<button class="go" data-a="fwd"${s.row ? '' : ' disabled'}>${s.row ? 'つぎへ' : '街をえらんでください'}</button>` : `<button class="go" data-a="open0"${left < 0 ? ' disabled' : ''}>${left < 0 ? 'お金がたりません' : '開院する'}</button>`}`;
}
/* ── 重ねる紙 ── */
const ov = h => { $('#ov').innerHTML = h; const b = $('#ov [data-f]') || $('#ov button'); b?.focus({ preventScroll: true }); }, shut = () => { $('#ov').innerHTML = ''; if (evS) { evS = 0; safe(); } };
let evS = 0; const safeEv = () => { const c = $('#ov .ev'), v = $('#v3'); if (!c || narrow() || c.getBoundingClientRect().left > v.clientWidth * .7) return; const h = v.clientHeight, b = h - c.getBoundingClientRect().top + 14; evS = 1; stage.safe({ top: 54, bottom: Math.max(92, Math.min(h * .56, b)), left: 0, right: 0, w: v.clientWidth, h }); };
const EVS = { salescall: 'ring', fakeout: 'bad', star1: 'bad', noshow: 'ring', rvbad: 'bad', kyukan: 'ring', comp: 'bad', chairbrk: 'bad', cyber: 'bad', leak: 'ring', trouble: 'bad', nomikomi: 'bad', shido: 'bad', back: 'bad', yonaka: 'heart', tv: 'door', influ: 'door', welcome: 'door', hokenjo: 'door', taxaudit: 'door', thanks: 'good', comeback: 'good', idea: 'good', visitreq: 'ring', dousou: 'ring', cancel: 'ring' }, RVE = { rvseo: 'seo', rvmap: 'map', rvai: 'ai', rvad: 'ad', rvopen: 'open', rvclose: 'close', rvwage: 'steal', rvprice: 'ad' }, EVT = { trouble: 'root', nomikomi: 'silver', denture: 'denture', influ: 'aligner', kyukan: 'caries', kinpara: 'silver', gikou: 'crown', star1: 'filling' };
const NEF = { hp: 'ne_hp', seo: 'ne_kensaku', meo: 'ne_chizu', sns: 'ne_insta', review: 'hoshi4', llmo: 'ai_sagasu', yt: 'mitsuke_sns', portal: 'mitsuke_shokai', yoyaku: 'mitsuke_kensaku', line: 'shirase', hagaki: 'shirase', search: 'mitsuke_kensaku', meta: 'kokoku_nashi', lineads: 'kokoku_nashi', gptads: 'ai_sagasu', kanban: 'mitsuke_kanban', flyer: 'mitsuke_kanban', kenko: 'kenshin1' }, EVF = { reviewbuy: 'hoshi4', gift: 'koukoku_ihan', leasehp: 'ne_hp', consul: 'w_jihi', semi: 'kenshu100', machine: 'ct', rvseo: 'click1', rvmap: 'hoshi4', rvai: 'ai_sagasu', rvad: 'kokoku_nashi', rvopen: 'shika_kazu', rvwage: 'bairitsu_dh', rvclose: 'kyuhaigyo', rvbad: 'hoshi4', raise: { dh: 'nen_dh', da: 'nen_da', rc: 'nen_rc', dr: 'nen_dr' }, newbie: 'shinjin3', overtime: 'yameta', gakkai: 'gakkai_kaihi', comeback: 'modoritai', indep: 'kaigyo_hiyou', star1: 'hoshi4', cancel: 'konai', kyukan: 'chudan', thanks: 'setsumei', shido: 'shinki_shido', saishido: 'kobetsu_shido', kaitei: 'shoshin', adpatrol: 'koukoku_ihan', corp: 'hojin_akaji', bank: 'kinri', gikou: 'gikoushi_heri', fukushoku: 'nemuru_dh', kinpara: 'kinpara', wageup: 'saitei', exam2: 'senmoni_goukaku', yonaka: 'nokori_mannaka', kake: 'mishu', tooth: 'incho_toshi', owe: 'tousan', undokai: 'nichiyo', jukuh: 'nokori', noshow: 'hito_1ken', preg: { dh: 'kyujin' }, fight: 'rishoku', gakkoi: 'kenshin1', kigyo: 'kenshin1', exam1: 'senmoni_8', influ: 'koukoku_ihan', media: 'koukoku_ihan', rvprice: 'w_jihi', bunin: 'hojin_akaji', taxwarn: 'nokori' };
const evFact = e => { const v = e.id === 'salescall' ? NEF[e.k] : EVF[e.id]; return fact(typeof v === 'object' ? v[e.role] : v); };
function evCard(e) {
  U.lk = performance.now(); const E = EVENTS[e.id], done = e.sel, t = done ? e.res : E.t(S, e), sg = !done && E.more?.(S, e), im = evFace(S, e, E), wh = WHOIS[E.who] || '', ef = done || e.asked ? null : evFact(e);
  ov(`<div class="sh${done || e.asked ? ' still' : ''}"><div class="ev" role="dialog" aria-modal="true"><div class="pf"${wh ? ` data-n="${wh}"` : ''}>${PT(im)}</div><div class="b"><h3>${esc(E.n)}</h3><p>${esc(t)}</p>${sg ? `<ul class="memo">${sg.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}<div class="ch">${done ? `<button class="nxb" data-a="evok" data-f>つぎへ</button>` : (E.ask && !e.asked ? `<button class="ask" data-a="ask|${e.id}">${E.ask.l}${E.ask.s ? `<small>${E.ask.s}</small>` : ''}</button>` : '') + E.c(S, e).map((c, i) => `<button data-a="pick|${e.id}|${i}">${esc(c.l)}${c.s ? `<small>${esc(c.s)}</small>` : ''}</button>`).join('')}</div>${ef ? `<p class="evf"><i>実データ</i>${esc(ef.t)}<b>${esc(ef.big)}${esc(ef.unit)}</b><small>${esc(ef.org)}${ef.y ? '・' + esc(ef.y) : ''}</small></p>` : ''}</div></div></div>`); clearTimeout(U.es); U.es = setTimeout(safeEv, 420);
}
function events() {
  const e = S.ev.find(e => !e.sel); if (!e) { U.scr = 'game'; shut(); save(); draw(); return false; } const s = EVS[e.id], k = RVE[e.id], rid = e.r?.id || e.r || e.rid; sfx.play(s || 'tap'); if (s === 'ring') stage.pulse('phone'); else if (s === 'bad') stage.pulse('bad');
  if (k && rid) { stage.show('town'); stage.focus('town', rid); stage.event(rid, k); } else if (EVT[e.id]) { stage.tooth(EVT[e.id], 1); stage.show('tooth'); } else { stage.show('clinic'); stage.focus('clinic', 'all'); } evCard(e); return true;
}

/* ── 1か月をすすめる ── */
let hurry = 0;
async function month(n) {
  if (U.busy || !S || S.over) return; if (S.ev.some(e => !e.sel)) return events(); U.busy = 1; hurry = 0; U.vend = null; U.tooth = null; S.said = null; $('#say').replaceChildren(); const from = S.cash, L = []; let why = '';
  if (narrow()) scrollTo({ top: 0, behavior: 'smooth' });
  while (L.length < n) {
    const c0 = S.cash, R = G.step(S); if (!R) break; L.push(R); if (S.over) break;
    if (n > 1) { if (S.cash < 0 && c0 >= 0) { why = '通帳が0円を下回ったので、止まりました'; break; } if (S.ev.length) { why = '出来事があったので、止まりました'; break; } if (S.cand.length) { why = '応募が来たので、止まりました'; break; } if (R.gone.length || R.flake.length) { why = 'スタッフが辞めたので、止まりました'; break; } if (S.own.hp < 25) { why = '体力が少なくなったので、止まりました'; break; } }
  }
  U.from = from; save(); await tally(L); receipt(L, why); U.busy = 0;
}
function tally(L) {
  return new Promise(res => {
    const el = $('#ty'), sv = L.reduce((a, b) => a + b.served, 0), sl = L.reduce((a, b) => a + b.sales, 0), nw = L.reduce((a, b) => a + b.nw, 0), T = U.fast ? 600 : Math.min(3900, 2400 + L.length * 260), R = L[0], load = L.reduce((a, b) => a + b.load, 0) / L.length, red = calm(), f0 = factOf(R.m, null, U.seenF); let t0 = 0, ph = -1, cn = 0; if (f0) U.seenF[f0.k] = 1;
    el.hidden = false; $('#hud').hidden = true; $('#hg').classList.add('off'); sfx.play('drill'); stage.show('clinic'); stage.focus('clinic', 'all'); clinicState({ month: R.mo, time: 'day', crowd: cl(load, .03, 1.5), busy: cl(load, .05, 1) }); if (load > .9) stage.pulse('rush');
    el.innerHTML = `<div class="day"></div><dl><dt>みた患者さん</dt><dd class="a"></dd></dl><dl><dt>新しい患者さん</dt><dd class="n"></dd></dl><dl class="big"><dt>売上</dt><dd class="s"></dd></dl>${f0 ? `<p class="fct"><i>実データ</i>${esc(f0.t)}　<b>${esc(f0.big)}${esc(f0.unit)}</b></p>` : ''}`;
    const q = c => $(c, el), f = t => { t0 ||= t; const k = red || hurry ? 1 : Math.min(1, (t - t0) / T), i = Math.min(L.length - 1, Math.floor(k * L.length)), kk = k * L.length - i, d = Math.min(30, 1 + Math.floor(Math.min(1, kk) * 30));
      const p = k < .42 ? 0 : k < .68 ? 1 : 2; if (p !== ph) { ph = p; if (p) clinicState({ month: R.mo, time: p === 1 ? 'dusk' : 'night', crowd: cl(load * (p === 1 ? 1.1 : .5), .03, 1.5), busy: cl(load, .05, 1) }); } if (Math.floor(k * 5) > cn) { cn++; stage.pulse('coin'); sfx.play('coin'); }
      q('.day').innerHTML = `${G.year(L[i].m)}年${L[i].mo}月<b>${d}日</b>`; q('.a').textContent = n0(sv * k) + '人'; q('.n').textContent = n0(nw * k) + '人'; q('.s').textContent = n0(sl * k) + '円';
      if (k < 1) requestAnimationFrame(f); else setTimeout(() => { el.hidden = true; $('#hg').classList.remove('off'); res(); }, hurry || red ? 60 : 420); };
    requestAnimationFrame(f);
  });
}
/* 診療明細書 */
function receipt(L, why) {
  const R = L[L.length - 1], n = L.length, sum = k => L.reduce((a, b) => a + (b[k] || 0), 0), ln = {}, on = {}; for (const r of L) { for (const [k, l, v] of r.line) (ln[k] ||= [l, 0])[1] += v; for (const [l, v] of r.once) on[l] = (on[l] || 0) + v; }
  let i = 0; const p = h => `<div class="p" style="--i:${i++}">${h}</div>`, row = (a, b, c = '') => p(`<div class="l ${c}"><span>${a}</span><span>${b}</span></div>`), net = sum('net') + sum('oneoff'), days = L.reduce((a, b) => a + b.cap.days, 0), rec = L.reduce((a, b) => a + (b.served - b.fin), 0);
  const head = `<div class="ttlb"><b>診療明細書</b><span>${n > 1 ? `${dateOf(L[0].m)}〜${G.month(R.m)}月` : dateOf(R.m)}</span></div><div class="who"><span>${esc(S.cfg.name)}　様</span><span>診療 ${Math.round(days)}日</span></div>`;
  const body = row(`みた患者さん（のべ）<small>はじめての人 ${n0(sum('nw'))}人・検診に通う人 ${n0(S.fans)}人</small>`, n0(sum('served')) + '人', 'tt') + '<hr>' + row(`保険の治療<small>${n0(sum('ins') / 10)}点</small>`, sgn(sum('ins'))) + (sum('jhS') ? row('自費の治療', sgn(sum('jhS'))) : '') + row('売上', sgn(sum('sales')), 'tt') + '<hr>' + Object.values(ln).map(([l, v]) => row(l, v < 0 ? sgn(-v) : '−' + n0(v))).join('') + '<hr>' + row('医院のもうけ', sgn(sum('oper')), 'tt') + (sum('prin') ? row('借りたお金の返済', '−' + n0(sum('prin'))) : '') + row('あなたの生活費', '−' + n0(sum('live'))) + (sum('tax') > 0 ? row('税金<small>1年分をまとめて</small>', '−' + n0(sum('tax')), 'r') : '')
    + (c => row(`保険のお金のおくれ<small>${c < 0 ? 'のこり7割は、2か月後に届く' : '2か月前の分のほうが多かった'}</small>`, sgn(c), 'dl'))(L.reduce((a, b) => a + b.win + b.got - b.ins, 0)) + Object.entries(on).map(([l, v]) => row(esc(l), sgn(v), v < 0 ? 'r' : '')).join('') + '<hr>' + row(n > 1 ? '合わせて残ったお金' : '今月の残り', sgn(net), 'xl ' + (net < 0 ? 'r' : '')) + row('通帳の残り', yen(S.cash), S.cash < 0 ? 'r tt' : 'tt') + p(`<div class="ft">${S.over ? '長いあいだ、<br>ありがとうございました。' : net >= 0 ? 'おだいじに。' : S.cash < 0 ? '早めの治療が、必要です。' : 'おだいじに。<br>来月も、つづけましょう。'}</div>`);
  const notes = [], sc = R.news.filter(x => x[0] === 'study' || x[0] === 'branch'); if (why) notes.push(why); if (L.some(r => r.sick)) notes.push(['r', 'あなたが倒れました。しばらく、医院の半分をお休みにします。']); for (const r of L) { for (const g of r.gone) notes.push(['r', `${g.name}さん（${D.ROLES[g.role].s}）が辞めました。「${g.why.replace(/て$/, 'たので')}」`]); for (const g of r.flake) notes.push(['r', `${g.name}さん（${D.ROLES[g.role].s}）は、最初の日に来ませんでした。`]); } if (S.cand.length) notes.push(['g', `${S.cand.map(c => c.name).join('さん、')}さんから応募がありました。`]); sc.forEach(x => notes.push(['g', x[2]]));
  const f = S.fun?.dh; if (f && S.pol.hire.dh !== 'off' && !f.n) notes.push(`衛生士の求人は、${n0(f.seen)}人が見て、応募は0人でした（${f.mon}か月目）。`); if (R.lostN > R.nw * .06 && R.lostN >= 2) notes.push(['r', `${n0(R.lostN)}人が、予約を待てずによそへ行きました。`]); for (const r of L) for (const x of r.news) if (['build', 'open', 'soc'].includes(x[0]) || D.MOVES[x[0]]) notes.push(x[0] === 'soc' ? ['r', x[2]] : x[2]); const ml = mile(L); ml.forEach(x => notes.push(['g', x])); if (S.cash < 0 && !S.over) notes.push(['r', S.red === 1 ? '通帳が0円を下回りました。3か月のうちにもどさないと、倒産です。' : `倒産まで、あと${Math.max(1, 4 - S.red)}か月です。`]);
  if (R.ch.buzz > 5) notes.push('SNSの投稿が、大きく広まりました。'); const yq = L.find(r => r.mo === 3); U.yr = yq && !S.over ? Math.floor(yq.m / 12) : null;
  U.cq = L.flatMap(r => r.news.filter(x => x[0] === 'close').map(x => S.rv.find(q => q.id === x[1]))).filter(Boolean); if (U.cq.length > 2) U.cq = U.cq.sort((a, b) => a.d - b.d).slice(0, 2);
  ov(`<div class="sh" data-a="rush"><div class="rcw"><div class="rc pr0">${head}${body}<div class="hanko ${net < 0 ? 'a' : 'k'}" style="--d:${i * 46 + 380}ms">${net < 0 ? '赤字' : '黒字'}</div></div><div class="rs">${notes.length ? `<ul class="memo2">${notes.slice(0, 9).map(x => Array.isArray(x) ? `<li class="${x[0]}">${esc(x[1])}</li>` : `<li>${esc(x)}</li>`).join('')}</ul>` : ''}<button class="go" data-a="rcok" data-f>${S.over || U.cq.length || U.yr != null ? 'つぎへ' : `${G.month(S.m)}月へ`}</button></div></div></div>`);
  clinicState(); U.scr = 'game'; const tk = setInterval(() => { if (!$('.rc.pr0')) return clearInterval(tk); sfx.play('print'); }, 60); setTimeout(() => clearInterval(tk), i * 46 + 100); U.pr = setTimeout(() => { if ($('.rc.pr0')) { sfx.play('stamp'); if (R.sick) stage.pulse('sick'); else if (net < 0) stage.pulse('money_out'); else if (ml.length) stage.pulse('star'); } }, i * 46 + 440);
  if (S.cash < 0) setTimeout(() => sfx.play('heart'), i * 46 + 900); draw(1);
}
function mile(L) {
  const o = [], g = S.got ||= {}, R = L[L.length - 1], one = (k, c, t) => { if (c && !g[k]) { g[k] = S.m; o.push(t); sfx.play('good', 1.5); } }, w3 = R.W.find(w => w.f && w.map <= 3 && w.n > 6), wa = R.W.find(w => w.ai >= .5), ws = R.W.find(w => w.f && w.seo && w.seo <= 3);
  one('kuro', L.some(r => r.oper - r.prin - r.live > 0), 'はじめて、ひと月のもうけが、返済と生活費をこえました。'); one('f100', S.fans >= 100, '検診に通う人が、100人をこえました。'); one('f500', S.fans >= 500, '検診に通う人が、500人をこえました。'); one('f1000', S.fans >= 1000, '検診に通う人が、1,000人をこえました。');
  one('map3', w3, `「${w3?.name}」の地図で、3番目までに入りました。`); one('seo3', ws, `「${ws?.name}」の検索で、3位までに入りました。`); one('ai50', wa, `「${wa?.name}」と聞かれたAIが、2回に1回は医院の名前を出すようになりました。`); one('avg', R.sales >= 4349000, 'ひと月の売上が、全国の個人の歯医者の平均（435万円）をこえました。'); one('c10', S.cash >= 3e7, '通帳の残りが3,000万円をこえました。'); one('loan0', S.loan.b <= 0, '開院のときの借金を、返し終わりました。'); one('top', standing(S).rank === 1 && S.m > 6, 'この街で、いちばん多くの患者さんをみる歯医者になりました。');
  return o;
}
function nextCard() { const r = U.cq?.shift(); if (!r) { if (U.yr != null) { const y = U.yr; U.yr = null; sfx.play('good'); stage.show('town'); townState(); stage.focus('town', 'all'); return ov(yearCard(S, y, stageOf(S, G.runway(S)))); } shut(); hgKey = ''; if (S.over) return over(); draw(); roll(U.from, S.cash); return events(); } sfx.play('close'); stage.show('town'); townState(); stage.focus('town', r.id); stage.event(r.id, 'close'); ov(closeCard(S, r, alive(S))); }
function roll(a, b) { const el = $('#cashv'); if (!el || a == null || a === b || calm()) return; const t0 = performance.now(), f = t => { const e = $('#cashv'); if (!e) return; const k = Math.min(1, (t - t0) / 750), v = a + (b - a) * (1 - (1 - k) ** 3); e.innerHTML = (v < 0 ? '−' : '') + n0(Math.abs(v)) + '<i>円</i>'; e.classList.toggle('r', v < 0); if (k < 1) requestAnimationFrame(f); }; requestAnimationFrame(f); }

/* ── 遊んだ記録（この端末の中だけ） ── */
const recs = () => { try { return JSON.parse(localStorage.getItem(KEY + 'r')) || []; } catch (e) { return []; } };
function addRec() { if (S.rec) return; const end = S.over.why === 'end', r = { n: S.cfg.name, c: `${S.mk.pref} ${short(S.mk.name)}`, m: S.m, y: end ? Math.round(G.yearSales(S)) : 0, d: end ? 0 : Math.round(debtOf(S)), t: Date.now() }; S.rec = r.t; const L = [...recs(), r].sort((a, b) => b.y - a.y || b.m - a.m || a.d - b.d).slice(0, 30); try { localStorage.setItem(KEY + 'r', JSON.stringify(L)); } catch (e) {} }
function recHtml(k) { const L = recs(), me = L.findIndex(r => r.t === S?.rec), row = (r, i) => `<li class="${i === me ? 'me' : ''}"><i>${i + 1}</i><span><b>${esc(r.n)}</b><small>${esc(r.c)}</small></span><span class="tn">${r.y ? `<b>${man(r.y)}</b><small>10年目の売上</small>` : `<b class="r">${ym(r.m)}で閉院</b><small>残った借金 ${man(r.d)}</small>`}</span></li>`; return L.length ? `<ol class="rk">${L.slice(0, k).map(row).join('')}${me >= k ? row(L[me], me) : ''}</ol>` : ''; }

/* ── 終わり ── */
function over() { U.scr = 'over'; ga('shika_over', { why: S.over.why, months: S.m, sales: Math.round(G.yearSales(S) / 1e4) }); addRec(); shut(); clinicState({ time: S.over.why === 'end' ? 'night' : 'dusk', crowd: S.over.why === 'end' ? 1.1 : 0, busy: S.over.why === 'end' ? 1 : 0 }); sfx.play(S.over.why === 'end' ? 'good' : 'close'); try { localStorage.removeItem(KEY); } catch (e) {} draw(1); scrollTo(0, 0); if (S.over.why === 'end') ['join', 'star', 'smile', 'join', 'star'].forEach((k, i) => setTimeout(() => U.scr === 'over' && stage.pulse(k), 900 + i * 1700)); const S0 = S; setTimeout(() => { if (S !== S0) return; const row = rowOf(S.cfg.code), W = whatif(S, row, prefOf(row)); U.wi = W; const e = $('#wi'); if (e) e.innerHTML = wiHtml(W); }, 700); }
function wiHtml(W) {
  const end = S.over.why === 'end', ot = w => end ? `通帳の残りが ${man(w.cash)}` : w.end ? '10年、つぶれなかった' : `${ym(w.m - S.m)} 長くもった`, sb = w => end ? `実際は${man(S.cash)}` : w.end ? `10年目の売上 ${man(w.ys)}` : `${ym(w.m)}で閉院（実際は${ym(S.m)}）`;
  if (!W.length) return '<li><i>・</i><div><p>判断を1つ変えただけでは、結果はほとんど変わりませんでした。場所や大きさなど、はじめの選び方から変えてみましょう。</p></div></li>';
  return W.map((w, i) => `<li><i>${i + 1}</i><div><p>${esc(w.t)}</p><b>${ot(w)}</b><small>${sb(w)}</small></div></li>`).join('') + (W.all && W.all.n > 1 && (end ? W.all.cash > W[0].cash : W.all.end || W.all.m > W[0].m) ? `<li class="all"><i>＋</i><div><p>上の${W.all.n}つを、ぜんぶやっていたら</p><b>${ot(W.all)}</b><small>${sb(W.all)}</small></div></li>` : '');
}
function money(S) {
  const o = { open: S.open.sum, sales: 0, live: 0, prin: 0, tax: 0, once: 0, got: 0, served: 0, days: 0 }, ln = {}; for (const h of S.hist) { o.sales += h.sales; o.live += h.live; o.prin += h.prin; o.tax += h.tax; o.served += h.served; o.days += h.cap.days; for (const [k, l, v] of h.line) (ln[k] ||= [l, 0])[1] += v; for (const [, v] of h.once) v < 0 ? o.once -= v : o.got += v; }
  const L = [['開院のお金', o.open], ...Object.values(ln), ['あなたの生活費', o.live], ['借金の返済', o.prin], ['税金', o.tax], ['設備と、急な出費', o.once]].filter(x => x[1] > 0).sort((a, b) => b[1] - a[1]); return { ...o, ln, L, out: L.reduce((a, b) => a + b[1], 0) };
}
function causes(S, w) {
  const p = k => (w.ln[k]?.[1] || 0) / Math.max(1, w.sales) * 100, c0 = cash0(S), day = w.served / Math.max(1, w.days), va = w.sales - (w.ln.mat?.[1] || 0) - (w.ln.lab?.[1] || 0), mg = va / Math.max(1, w.served), fx = w.L.filter(x => !['材料・薬', '技工所へ（かぶせ物・入れ歯）', '開院のお金', '設備と、急な出費', '税金'].includes(x[0])).reduce((a, b) => a + b[1], 0), need = fx / mg / Math.max(1, w.days), R = [], nd = S.hist.filter(h => !h.dhN).length, open = S.rv.filter(r => r.op > 0 && r.st !== 'new').length;
  if (S.over.why === 'body') R.push([90, `2年半のあいだに3回、あなたが倒れました。体力が30より低い月が、${S.hist.filter(h => h.hp < 30).length}か月ありました。`]);
  if (need > day * 1.04) R.push([(need / day - 1) * 60, `1日にみた患者さんは、平均${n0(day)}人。続けるには、1日${n0(need)}人ほど必要でした。`]); if (c0 < 9e6) R.push([32 - c0 / 5e5, `開院に${man(w.open)}つかい、手元に${man(c0)}しか残っていませんでした。`]);
  if (p('rent') > 14) R.push([p('rent') - 6, `売上100円のうち、${n0(p('rent'))}円が家賃でした。`]); if (p('labor') + p('bonus') > 38) R.push([p('labor') + p('bonus') - 28, `売上100円のうち、${n0(p('labor') + p('bonus'))}円が給料でした。`]); if (p('promo') > 10) R.push([p('promo') - 4, `売上100円のうち、${n0(p('promo'))}円が集客のお金でした。`]);
  if (nd > S.hist.length * .45) R.push([20 + nd / S.hist.length * 12, `${S.hist.length}か月のうち${nd}か月、衛生士がいませんでした。`]); if (open > 1) R.push([12 + open * 2, `近くに、新しい歯医者が${open}軒できました。`]); const lost = S.hist.reduce((a, h) => a + h.lostN, 0), nw = S.hist.reduce((a, h) => a + h.nw, 0); if (lost > nw * .15) R.push([18, `新しい患者さん${n0(lost)}人が、予約を待てずによそへ行きました。`]);
  return R.sort((a, b) => b[0] - a[0]).slice(0, 3).map(x => x[1]);
}
const RANK = [[90e6, '街でいちばん頼られる歯医者'], [66e6, '予約のとれない歯医者'], [50e6, '街のかかりつけ'], [34e6, '町の歯医者さん'], [0, '小さな灯り']];
function drawOver(dk) {
  const W0 = money(S), end = S.over.why === 'end', ys = G.yearSales(S), z = 1 + S.mk.nR, dead = S.rv.filter(r => r.st === 'closed').length, n = alive(S), T = standing(S); $('#plate').textContent = `${dateOf(S.m - 1)}　${short(S.mk.name)}`;
  dk.innerHTML = `<div class="pg fin">${end ? `<h1>10年、<br>生き残りました。</h1>` : `<div class="hin"><h2>閉院のお知らせ</h2><p>${esc(S.cfg.name)}は、${dateOf(S.m - 1)}をもちまして、閉院いたしました。長いあいだ、ありがとうございました。</p></div><h1>${esc(S.cfg.name)}は、<br>${ym(S.m)}で閉院しました。</h1>`}<p class="nz">${esc(S.mk.pref)} ${esc(short(S.mk.name))}・${D.LOCS[S.cfg.loc].n}・診療台${S.shop.chairs}台</p>
${end ? `<div class="mt16">10年目の売上</div><div class="huge">${n0(ys / 1e4)}<i>万円</i></div><p class="b7">「${RANK.find(r => ys >= r[0])[1]}」</p>` : `<div class="mt16">残った借金</div><div class="huge r">${n0(debtOf(S) / 1e4)}<i>万円</i></div>`}
<div class="mouth end">${arch(S, end ? 0 : 5)}<div class="mr"><div class="bgn"><small>この${ym(S.m)}で、まわりの歯医者は</small><b>${dead}<i>軒</i></b><small>閉まりました</small></div><div class="bgn"><small>いま開いているのは</small><b>${n}<i>軒</i></b><small>始まりは${z}軒</small></div></div></div>
<div class="kv"><div>みた患者さん<b>のべ${n0(W0.served)}人</b></div><div>検診に通う人<b>${n0(S.fans)}人</b></div><div>街の中の順番<b>${end ? T.rank + '位' : '−'}</b></div><div>通帳の残り<b class="${S.cash < 0 ? 'r' : ''}">${man(S.cash)}</b></div></div>
${end ? '' : (c => c.length ? `${h2('つぶれた理由')}<ul class="why">${c.map(x => `<li>${x}</li>`).join('')}</ul>` : '')(causes(S, W0))}
${h2(end ? 'もし、1つだけ変えていたら' : '何をしておけば、よかったか')}<p class="le">同じ街・同じ運のまま、判断を1つだけ変えて、最初から計算し直しました。</p><ul class="wi" id="wi">${U.wi ? wiHtml(U.wi) : '<li><i>…</i><div><p>計算し直しています</p></div></li>'}</ul>
${h2(`${end ? '10年' : ym(S.m)}で出ていったお金`, `合わせて${man(W0.out)}`)}<div class="hb">${W0.L.slice(0, 10).map(([l, v]) => `<span>${esc(l)}</span><span><i style="width:${v / W0.L[0][1] * 100}%"></i></span><b>${man(v)}</b>`).join('')}</div>
${h2('通帳の動き')}${cashChart(S, { all: 1 })}${factCard('tousan')}${factCard('kyuhaigyo')}
${h2('あなたの記録', 'この端末の中だけに残ります')}${recHtml(5)}
<div class="bt"><button class="go" data-a="again">同じ街で、もう一度</button><button class="sub" data-a="setup">べつの街で開院する</button><button class="sub" data-a="share|x">結果をXで教える</button><button class="sub" data-a="share|copy">結果をコピーする</button></div></div>`;
}
/* ── 保存 ── */
function save() { try { localStorage.setItem(KEY, JSON.stringify({ S })); } catch (e) {} }
function load(peek) { try { const x = JSON.parse(localStorage.getItem(KEY)); if (!x?.S || x.S.v !== 1 || x.S.over) return null; if (!peek) S = x.S; return x; } catch (e) { return null; } }
function start(cfg) { ga('shika_start', { city: cfg.code, loc: cfg.loc, size: cfg.size, level: cfg.level }); const row = rowOf(cfg.code); S = G.newGame(cfg, row, prefOf(row)); U.tab = 'now'; U.open = U.vend = U.wi = U.riv = U.hire = U.tooth = null; U.w = 'near'; U.scr = 'game'; hgKey = ''; clinicState(); draw(1); scrollTo(0, 0); events(); }
const ABOUT = () => `<div class="sh"><div class="dlg" role="dialog"><h2>数字の出どころ</h2><ul><li>人口・昼の人口・年齢・所得・歯科診療所と歯科医師の数・地価＝${esc(C.src)}</li><li>家賃は、地価からの推計です。最低賃金は、令和8年度の県ごとの金額です。</li></ul>${FACTS.length ? `<h2>「実データ」のカード</h2><ul class="sl2">${FACTS.map(f => `<li>${f.u ? `<a href="${esc(f.u)}" target="_blank" rel="noopener">${esc(f.t)}：${esc(f.big)}${esc(f.unit)}</a>` : `<span>${esc(f.t)}：${esc(f.big)}${esc(f.unit)}</span>`}<small>${esc(f.org)}「${esc(f.src)}」${esc(f.y)}</small></li>`).join('')}</ul>` : ''}<h2>ゲームの設定（めやす）</h2><ul><li>集客や学会の効き目、業者の腕、スタッフの力、応募の来やすさ、ライバルの動き、出来事が起きる確率、AIで歯医者をさがす人の割合は、調べた数字を手がかりに、このゲームのために決めた数字です。実際の効果を約束するものではありません。</li><li>登場する医院・会社・人物は、すべて架空です。治療の説明は、ゲームのために短くしています。歯のことは、歯医者さんに相談してください。</li></ul><p class="le mt16">出典：統計ダッシュボード（https://dashboard.e-stat.go.jp/）のデータを加工して作成。このサービスは、統計ダッシュボードのAPI機能を使用していますが、サービスの内容は国によって保証されたものではありません。</p><p class="mt16"><button class="go" data-a="close" data-f>とじる</button></p></div></div>`;

/* ── 操作 ── */
const doAct = a => { const ok = G.act(S, a); if (ok) { save(); clinicState(); } draw(); return ok; };
const A = {
  snd() { sfx.toggle(); $('#snd').textContent = sfx.on ? '音あり' : '音なし'; }, about() { ov(ABOUT()); }, src(k) { const h = factDlg(k); if (h) { U.bk = $('#ov').innerHTML; ov(h); } }, close() { if (U.bk) { const h = U.bk; U.bk = ''; $('#ov').innerHTML = h; return; } shut(); if (S && U.scr === 'game' && S.ev.some(e => !e.sel)) events(); },
  setup() { U.set = newSet(); U.scr = 'setup'; S = null; hgKey = ''; draw(1); }, cont() { load(); U.scr = 'game'; hgKey = ''; U.tab = 'now'; clinicState(); draw(1); events(); },
  auto() { const L = C.rows.filter(r => r[10] > 40 && r[10] < 420 && r[3] / r[10] > 1500), s = U.set = newSet(); s.row = L[Math.floor(Math.random() * L.length)]; const pf = prefOf(s.row); let b = null; for (const loc of ['jutaku', 'road', 'old']) { const o = outlook(SU.outCfg(s, loc), s.row, pf); if (!b || o.net > b.net) b = { loc, net: o.net }; } s.loc = b.loc; s.mk = G.market(s.row, pf, s.loc); start(SU.setupCfg(s)); },
  pref(i) { U.set.pref = +i; U.set.more = 0; draw(); $('.cl')?.scrollIntoView({ block: 'nearest' }); }, more() { U.set.more = 1; draw(); },
  city(c) { const s = U.set; s.row = rowOf(c); s.loan = null; draw(); setupState(); $('#cc')?.scrollIntoView({ block: 'end', behavior: 'smooth' }); },
  set(k, v) { const s = U.set; s[k] = k === 'level' ? +v : v; if (k === 'loc' && v === 'bldg' && s.size === 'x') s.size = 'l'; s.loan = null; draw(); setupState(); },
  back() { const s = U.set; if (s.step) { s.step--; draw(1); } else { U.scr = 'title'; draw(); } }, fwd() { U.set.step++; draw(1); setupState(); }, step2(i) { if (+i <= U.set.step || U.set.row) { U.set.step = +i; draw(1); setupState(); } },
  open0() { sfx.play('door'); start(SU.setupCfg(U.set)); }, again() { const c = S.cfg; U.set = newSet(); U.wi = null; Object.assign(U.set, { row: rowOf(c.code), loc: c.loc, size: c.size, level: c.level, who: c.who, name: c.name, naikan: c.naikan, step: 1 }); U.scr = 'setup'; S = null; hgKey = ''; draw(1); setupState(); scrollTo(0, 0); },
  tab(k) { U.tab = k; U.vend = null; U.tooth = null; draw('tab'); }, open(k) { U.open = U.open === k ? null : k; U.vend = null; U.redo = 0; draw(); }, redo() { U.redo = 1; draw(); },
  next() { month(1); }, skip(n) { month(+n); }, rush(b, e) { if (e.target.closest('.go')) return; const r = $('.rc.pr0'); if (r) { r.classList.remove('pr0'); clearTimeout(U.pr); } }, rcok() { nextCard(); }, nextcard() { nextCard(); },
  pick(id, i) { if (!S.ev.some(e => e.id === id)) return events(); G.act(S, ['ev', id, +i]); save(); evCard(S.ev.find(e => e.id === id)); clinicState(); townState(); $('.hd') && ($('.hd').innerHTML = P.header(S)); }, ask(id) { G.act(S, ['ask', id]); evCard(S.ev.find(e => e.id === id)); }, evok() { events(); },
  ms(id, m) { m = +m; if (m === 3) { U.vend = U.vend === id ? null : id; return draw(); } U.vend = null; const p = S.pol.ms[id]; if (doAct(['ms', id, { mode: m, budget: p?.budget, redo: U.redo }]) && m === 1) say(id === 'hp' ? '夜なべして、ページを作った。' : `「${D.MEAS[id].s}」を始めた。`); U.redo = 0; draw(); },
  plan(id, i) { doAct(['ms', id, i === 'off' ? { mode: 0 } : { mode: 1, plan: +i }]); }, vend(id) { U.vend = U.vend === id ? null : id; draw(); }, talk(k) { doAct(['talk', k]); },
  hire3(id, sl) { const v = G.vendor(S, id, +sl), p = S.pol.ms[id]; if (D.MEAS[id].once && S.cash < v.fee) return say('お金がたりない。', 'r'); U.vend = null; if (doAct(['ms', id, { mode: 3, v, budget: p?.budget, redo: U.redo }])) { sfx.play('stamp'); say(`${v.name}と契約した。`); } U.redo = 0; draw(); },
  word(k) { const w = S.pol.words, i = w.indexOf(k); if (i < 0 && w.length >= 3) return say('ねらえるのは3つまで。どれかを外してから。', 'r'); doAct(['words', i < 0 ? [...w, k] : w.filter(x => x !== k)]); }, pw(k) { U.w = k; draw(); $('.phone')?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }, ph(k) { U.ph = k; draw(); },
  pol(k, v) { doAct(['pol', k, isNaN(+v) || v === '' ? v : +v]); }, step(k, d) { const o = S.pol, lim = { od: [2, 7], week: [3, 7] }[k]; doAct(['pol', k, cl(o[k] + +d, ...lim)]); },
  hire(role, m) { U.hire = role; doAct(['hire', role, m]); if (m !== 'off') say(`${D.ROLES[role].n}の募集を出した。`); }, hbox(k) { U.hire = U.hire === k ? '' : k; draw(); }, offer(role, d) { doAct(['offer', role, Math.max(150000, S.pol.w[role] + +d)]); },
  take(id, a) { const c = S.cand.find(c => c.id === id); if (!c) return; if (c.fee > S.cash) return say('紹介会社に払うお金がたりない。', 'r'); if (doAct(['take', id, +a])) { if (S.said?.ok) { sfx.play('good'); stage.pulse('join'); say(`${c.name}さんが、来てくれることになった。`); } else { sfx.play('bad'); say(`${c.name}さんに、ことわられた。`, 'r'); } } },
  no(id) { doAct(['no', id]); }, raise(id) { if (doAct(['raise', id, 10000])) { say('「ありがとうございます！」'); stage.pulse('smile'); } }, fire(id) { const s = S.staff.find(s => s.id === id); if (U.fire !== id) { U.fire = id; draw(); return say(`${s.name}さんにやめてもらうなら、もう一度押す`, 'r'); } U.fire = null; if (doAct(['fire', id])) stage.pulse('quit'); },
  rest() { if (doAct(['rest'])) { sfx.play('good'); say('ひさしぶりに、朝寝坊をした。'); } }, st(k) { const on = S.pol.st[k]; if (doAct(['st', k, on ? 0 : 1])) { sfx.play('stamp'); say(on ? 'やめた。' : `「${D.STUDY[k].n}」を始めた。`); } else say('いまは始められない。', 'r'); }, crs(k) { if (doAct(['crs', k])) { sfx.play('stamp'); say(`「${D.COURSE[k].n}」に申しこんだ。`); const t = { imp: 'implant', ortho: 'aligner', endo: 'root', prev: 'scaling' }[k]; if (t) { U.tooth = t; look(); } } },
  tdk(k) { if (doAct(['tdk', k])) { sfx.play('stamp'); say('届け出をすませた。来月から上がる。'); } }, menu(k) { doAct(['pol', 'menu', { ...S.pol.menu, [k]: S.pol.menu[k] === 0 ? 1 : 0 }]); }, tooth(k) { U.tooth = U.tooth === k ? null : k; draw(); },
  eq(k, h) { if (doAct(h === 'lease' ? ['eq', k, 'lease'] : ['eq', k])) { sfx.play('stamp'); say(h === 'lease' ? `${D.EQUIP[k].n}を、リースで入れた。` : `${D.EQUIP[k].n}：すませた。`); } }, loan(k) { const m = G.loanMax(S, k), v = U.loan[k] == null ? m : Math.min(m, U.loan[k]); if (doAct(['loan', k, v])) { sfx.play('coin'); say(`${man(v)}が、通帳に入った。`); } U.loan[k] = null; draw(); hgKey = ''; notice(); },
  riv(id) { if (id === 'me') { U.riv = null; if (U.scr === 'game') { U.tab = 'now'; draw(1); } return; } U.riv = U.riv === id ? null : id; if (U.scr !== 'game' || !S) return; U.tab = 'town'; draw(); if (U.riv) $('.rvc')?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); },
  share(how) { const ys = G.yearSales(S), u = 'https://shimulabo.com/sims/shika-keiei/', dead = S.rv.filter(r => r.st === 'closed').length, t = `${short(S.mk.name)}（${S.mk.pref}）で「${S.cfg.name}」を開いたら、${S.over.why === 'end' ? `10年生き残って「${RANK.find(r => ys >= r[0])[1]}」になりました。10年目の売上 ${man(ys)}。まわりは${dead}軒が閉院。` : `${ym(S.m)}でつぶれました。残った借金 ${man(debtOf(S))}。`}\n#この歯医者あと3ヶ月でつぶれます`; ga('share', { method: how, content_type: 'sim', item_id: 'shika-keiei' }); if (how === 'x') return void window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(t + '\n') + '&url=' + encodeURIComponent(u), '_blank', 'noopener'); navigator.clipboard?.writeText(t + '\n' + u).then(() => say('コピーしました'), () => say('コピーできませんでした', 'r')); },
};
document.addEventListener('click', e => { const b = e.target.closest('[data-a]'); if (U.busy) { hurry = 1; return; } if (!b || b.disabled) return; const [k, ...v] = b.dataset.a.split('|'); if (!U.fast && /^(pick|evok|ask|nextcard)$/.test(k) && performance.now() - (U.lk || 0) < 280) return; if (!['snd', 'rush', 'next', 'skip', 'pick', 'evok'].includes(k)) sfx.play('tap'); A[k]?.(...(v.length ? v : [b, e])); });
document.addEventListener('input', e => { const t = e.target, s = U.set; if (t.id === 'q') { s.q = t.value.trim(); const L = s.q ? C.rows.filter(r => r[1].includes(s.q) || r[2].includes(s.q)).slice(0, 14) : []; $('#qr').innerHTML = s.q ? (L.length ? SU.cityList(L, s.row, 0) : '<p class="le">見つかりません。ひらがなでも、さがせます。</p>') : ''; $$('.jp,.lg').forEach(x => x.hidden = !!s.q); return; }
  const [k, x] = (t.dataset.i || '').split('|'); if (k === 'loan') { s.loan = +t.value; $('#loanv').textContent = man(s.loan); const q = SU.leftMoney(s); $('#opr').innerHTML = SU.openReceipt(s, q); $('.left').innerHTML = SU.leftBar(s); const g = $('.nx .go'); g.disabled = q.left < 0; g.textContent = q.left < 0 ? 'お金がたりません' : '開院する'; } else if (k === 'name') { s.name = t.value.trim().slice(0, 12); clearTimeout(U.nt); U.nt = setTimeout(setupState, 500); } else if (k === 'price') $('#pv').textContent = `ふつうの${(t.value / 100).toFixed(2)}倍`; else if (k === 'bud') $('#bv').textContent = '月' + man(+t.value); else if (k === 'brw') { U.loan[x] = +t.value; $('#b_' + x).textContent = man(+t.value) + 'を借りる'; } });
document.addEventListener('change', e => { const [k, x] = (e.target.dataset.i || '').split('|'); if (k === 'price') doAct(['pol', 'price', e.target.value / 100]); else if (k === 'bud') { const p = S.pol.ms[x]; if (p) doAct(['ms', x, { mode: p.mode, v: p.v, budget: +e.target.value }]); } });
document.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.id === 'q') { const b = $('#qr button'); if (b) b.click(); } if (e.key === 'Escape' && $('#ov .dlg')) A.close(); });
const tip = $('#tip'), showTip = e => { const g = e.target.closest?.('[data-tip]'); if (!g) { tip.hidden = true; return; } const [a, b] = g.dataset.tip.split('|'); tip.replaceChildren(Object.assign(document.createElement('b'), { textContent: b }), a); tip.hidden = false; const w = tip.offsetWidth; tip.style.left = Math.min(innerWidth - w - 8, Math.max(8, e.clientX - w / 2)) + 'px'; tip.style.top = Math.max(6, e.clientY - tip.offsetHeight - 14) + 'px'; };
let rz = 0; addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(safe, 160); }); document.addEventListener('pointermove', showTip); document.addEventListener('pointerdown', showTip);

/* ── はじまり ── */
(async () => {
  C = await (await fetch('cities.json')).json(); const q = Q.get('city'), ql = Q.get('loc'); stage.init($('#v3'), { flat: Q.has('flat'), onpick: id => U.scr === 'game' && !U.busy && A.riv(id) });
  if (q && rowOf(q)) { U.set = newSet(); U.scr = 'setup'; Object.assign(U.set, { row: rowOf(q), step: 1 }); if (D.LOCS[ql]) U.set.loc = ql; try { history.replaceState(null, '', location.pathname); } catch (e) {} setupState(); }
  draw(1); if (U.scr === 'title') stage.warm('clinic');
  if (Q.has('t')) window.T = { U, G, D, P, A, draw, start, month, get S() { return S; }, set S(x) { S = x; }, C, over, receipt, events, evCard, rowOf, prefOf, stage, save, clinicState, townState };
})();
