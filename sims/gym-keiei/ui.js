// このジム、あと3ヶ月でつぶれます。— 画面の流れ（題名 → 引きつぐしたく → START → 1日の早送り → バーベル → 出来事 → …閉店／10年）
import * as D from './data.js'; import * as G from './engine.js'; import * as V from './rivals.js'; import { EVENTS } from './events.js'; import { sfx } from './sfx.js'; import { stage } from './stage.js'; import { FILM } from './film.js';
import { $, $$, wj, esc, jnS, n0, yen, man, last, cl, dateOf, short, sei, PT, evFace, evName, whoOf, debtOf, prefOf, ledYen, ledN, led, noOf } from './u.js';
import * as P from './pages.js'; import * as SU from './setup.js'; import * as NU from './name-ui.js'; import { advise, standing, outlookG } from './advise.js'; import { yosou, yosouHtml, LIST } from './yosou.js'; import { fact, factDlg, factOf } from './u2.js'; import { FACTS } from './facts.js';
import { play } from './month.js'; import { closeCard, yearCard, order3, slots } from './town.js'; import { overHtml, wiHtml, mhHtml, rankOf } from './end.js'; import { whatifA, ym } from './whatif.js'; import { mihonA } from './mihon.js'; import { trDiag } from './net-ui.js'; import { gymState, rokkaState, barState, michiState, townState, title3d, setup3d } from './scene.js';
import { EVS, EV3, RVE, EVF } from './ev-map.js';
const U = { scr: 'title', tab: 'mise', sub: { mise: 'kon', kaiin: 'meibo', net: 'miru', hito: 'team', machi: 'wa', okane: 'kin' }, open: null, vend: null, redo: 0, ph: 'map', w: 'gym', ys: null, loan: {}, busy: 0, set: null, fast: 0, riv: null, hire: null, fire: null, me: null, st: 'all', seenF: {} }, KEY = 'gy1', Q = new URLSearchParams(location.search);
let S = null, C = null, hurry = 0, evS = 0, hgKey = '', stopQ = 0;
const ga = (n, p) => { try { gtag('event', n, p); } catch (e) {} }, rowOf = code => C.rows.find(r => r[0] === code), calm = () => matchMedia('(prefers-reduced-motion:reduce)').matches, narrow = () => innerWidth < 900, nap = ms => new Promise(r => setTimeout(r, ms));
const newSet = () => { const seed = Math.floor(Math.random() * 1e9); return { step: 0, seed, pref: null, q: '', more: 0, row: null, loc: 'juta', size: 'm', who: 'ten', keep: ['meibo', 'sensei'], name: '', out: {}, autoName: '', mk: null }; };
const mkSet = s => { if (!s.row) return; s.mk = G.market(s.row, prefOf(C, s.row), s.loc); s.autoName = NU.autoName(s.mk, s.seed); };

/* ── 3D：ジムの中・バーベル・続く道・ロッカーの壁・通える輪の街 ── */
const X3 = () => ({ S, U, C });
const show = (k, f = 'all') => { stage.show(k); stage.focus(k, f); };
/* どの場面を見せるか */
function look() {
  if (U.busy || U.rc || $('#ov .ev,#ov .yr,#ov .hei')) return; const s = U.set;
  if (U.scr === 'title') { if (FILM) return stage.show('film'); title3d(); return show('gym', 'ghost'); }
  if (U.scr === 'setup') { setup3d(U, C); return show(s.step === 1 && s.row ? 'town' : s.step === 3 ? 'rokka' : 'gym', s.step === 4 ? 'front' : 'all'); }
  if (!S) return; if (S.over) return show('gym', S.over.why === 'end' ? 'all' : 'front'); const sb = U.sub[U.tab];
  if (U.tab === 'mise') return show('gym', sb === 'dougu' ? 'run' : sb === 'kata' && (S.gym.gear.studio || /[lx]/.test(S.cfg.size)) ? 'studio' : 'all');
  if (U.tab === 'kaiin') { if (sb === 'tsuzuku') { michiState(X3()); return show('michi', 'all'); } rokkaState(X3()); return show('rokka', 'all'); }
  if (U.tab === 'net') { if (sb === 'taiken') return show('gym', 'front'); townState(X3()); return show('town', 'all'); }
  if (U.tab === 'hito') return show('gym', sb === 'me' ? 'mirror' : 'front'); if (U.tab === 'machi') { townState(X3(), { time: 'asa' }); return show('town', U.riv || 'all'); } barState(X3()); show('bar', 'all');
}
/* 看板と灯りの四角。3Dの名札は、ここをよける */
const boxes = () => { const v = $('#v3').getBoundingClientRect(); return [...$('#hg').children].map(e => { const r = e.getBoundingClientRect(); return [r.left - v.left, r.top - v.top, r.right - v.left, r.bottom - v.top]; }); };
const safe = () => { const v = $('#v3'), w = v.clientWidth, h = v.clientHeight, g = U.scr === 'game' && !U.busy && !U.rc, B = g ? { boxes: boxes() } : {}; stage.safe(narrow() ? { top: g ? 58 : 12, bottom: 34, left: 0, right: 0, ...B } : { top: g ? 74 : 24, bottom: g ? 44 : 24, left: 0, right: 0, w, h, ...B }); };
const say = (t, c = '') => { while ($('#say').children.length > 1) $('#say').firstChild.remove(); const e = document.createElement('span'); e.className = c; e.textContent = t; $('#say').append(e); setTimeout(() => e.remove(), 2700); };

/* ── 3Dの上：看板（あと何か月）と、重量あげの3つの灯り（1・2・3か月あとも、お金がもつか） ── */
let jc = { k: '', v: null };
const judgeNow = () => { const k = [S.m, S.log.length, Math.round(S.cash)].join(); if (jc.k !== k) jc = { k, v: P.judge(S) }; return jc.v; };
function notice() {
  if (U.scr !== 'game' && U.scr !== 'over' || !S) { hgKey = ''; $('#hg').innerHTML = ''; return; }
  const r = G.runway(S), N = n => `<i class="n">${n}</i>`, Yr = n => n >= 12 ? `${N(Math.floor(n / 12))}年${n % 12 ? `${N(n % 12)}か月` : ''}` : `${N(n)}か月`; let a = 'このジム、', b = '', sm = '', k = '', why = '';
  if (!S.over) { if (U.r0?.m !== S.m || U.r0.s !== S.seed) U.r0 = { m: S.m, s: S.seed, r }; else if (r != null && U.r0.r != null && r > U.r0.r + 1) { const t = S.log.filter(x => x[0] === S.m).map(([, x]) => x[0] === 'resche' ? '元金を、待ってもらったので' : x[0] === 'due' || (x[0] === 'ev' && x[1] === 'kigen' && !x[2]) ? '引きつぎのお金を、分けて払うので' : x[0] === 'loan' ? 'お金を、借りたので' : x[0] === 'yachin' && S.saidR?.ok ? '家賃を、下げてもらったので' : '').filter(Boolean); why = t.pop() || 'いま決めたことで、のびました'; } }
  if (S.over) { [a, b] = S.over.why === 'end' ? ['10年、', 'つぶれませんでした。'] : S.over.why === 'sold' ? ['店を、', 'ゆずりました。'] : ['シャッターを、', 'おろしました。']; k = 'over' + S.over.why; }
  else if (S.cash < 0) { const n = Math.max(1, 4 - S.red); a = 'お金が、ない。'; b = `あと${N(n)}か月で、閉店です。`; sm = '0円より下が3か月つづくと閉店。上にもどれば、助かる'; k = 'd' + n; }
  else if (r == null) { b = `あと${N(3)}か月で、つぶれます。`; sm = '何もしなければ'; k = 's'; } else if (r === Infinity || r > 60) { b = 'しばらく、つぶれません。'; sm = why; k = 'ok' + why; } else { b = `あと${Yr(r)}で、つぶれます。`; sm = why || (r < 13 ? '通帳が、0円になるまで' : 'この3か月のペースなら'); k = 'n' + r + why; }
  const put = v => { const key = k + (v ? v.g + v.l.join('') : ''); if (key === hgKey) return; const old = hgKey, og = U._g; hgKey = key; U._g = v?.g || ''; U._v = v; $('#hg').innerHTML = `<div id="sig" class="${old ? 'chg' : 'new'}${/^[dns]/.test(k) ? ' dan' : ''}${S.over ? ' ov' : ''}"><b><span>${a}</span><wbr><span>${b}</span></b>${sm ? `<small>${sm}</small>` : ''}</div>${S.over || !v ? '' : `<button id="lamp" data-a="judge" aria-label="1か月・2か月・3か月あとも、お金がもつか。判定${v.g}"><span>3か月先まで</span><span class="l3">${v.l.map(x => `<i class="${x ? '' : 'x'}"></i>`).join('')}</span><b>${v.g}</b></button>`}`; if (old && og && v && v.g > og && v.g >= 'D') sfx.play('buzz'); const nb = $('#hg').children.length; if ((!old || nb !== U._nb) && !evS) safe(); U._nb = nb; };
  if (S.over) return put(null); const kk = [S.m, S.log.length, Math.round(S.cash)].join(); if (jc.k === kk) return put(jc.v); put(U._v || null); clearTimeout(U.jt); U.jt = setTimeout(() => { if (S && !S.over && U.scr === 'game' && !U.busy) put(judgeNow()); }, 90);
}

/* ── 下の操作パネル ── */
const START = (t, s, a = 'next', w = 1, dis = 0) => `<button class="start${w && !dis ? ' wt' : ''}" data-a="${a}"${dis ? ' disabled' : ''}><b>${t}</b><small>${s}</small></button>`;
const lcd = (t, v, ex = '', a = '') => `<${a ? `button data-a="${a}"` : 'div'} class="lcd"><span>${t}</span>${v}${ex ? `<span class="ex">${ex}</span>` : ''}</${a ? 'button' : 'div'}>`;
const diff = (x, y, u) => { if (y == null) return ''; const d = Math.round(x - y); return d === 0 ? '前の月と同じ' : `前の月より${d > 0 ? '＋' : '−'}${n0(Math.abs(d))}${u}`; };
function con() {
  const e = $('#con'), dock = $('#dock'); let L = '', run = '', cord = 0;
  if (U.scr === 'title') { const n = 312, y = 41; L = lcd('会員', ledN(n)) + lcd('今日、来た人', ledN(y, '人', 'r')) + lcd('来ていない人の会費', ledYen(86 * 7480, 'b'), '2か月来ていない86人ぶん') + lcd('お金が、もつのは', ledN(3, 'か月', 'r')); const sv = load(1); run = START('START', sv ? 'つづきから' : 'このジムを引きつぐ', sv ? 'cont' : 'setup'); }
  else if (U.scr === 'setup') { const s = U.set, ng = s.row && s.step === 4 && NU.nameNg(s.mk, s.name || s.autoName).length, wait = s.step === 1 && !s.row, end = s.step === SU.STEPS.length - 1; L = SU.leds(U, C, lcd); run = `<div class="spd"><button data-a="back">もどる</button></div>` + START(end ? 'START' : 'つぎへ', ng ? 'この名前は使えません' : wait ? '街をえらんでください' : end ? 'このジムを、開ける' : `${s.step + 1}／${SU.STEPS.length}`, end ? 'open0' : 'fwd', 1, wait || ng); }
  else if (S) { const h = S.hist, a = h[h.length - 1], b = h[h.length - 2], gh = S.mem.filter(G.isGhost), gy = gh.reduce((t, e) => t + e.y, 0); L = lcd('会員', ledN(S.mem.length), a ? diff(a.n, b?.n, '人') : '引きついだ日', 'go|kaiin|meibo') + lcd(narrow() ? '1日に来た人' : '先月、1日に来た人', ledN(a ? Math.round(a.vday) : Math.round(S.mem.length * .13)), a ? `2か月来ていない人 ${n0(a.ghost)}人` : '', 'go|mise|kon') + lcd(narrow() ? '来ない人の会費' : '来ていない人の会費', ledYen(gy, 'b'), `${n0(gh.length)}人ぶん・1か月`, 'go|kaiin|meibo') + lcd('通帳の残り', `<span id="cashv">${ledYen(S.cash)}</span>`, a ? diff(a.cash / 1e4, (b ? b.cash : S.cash0) / 1e4, '万円') : 'きょうから、あなたのお金', 'go|okane|kin'); const o = U.scr === 'over'; cord = U.busy; run = o ? START('もう一度', '同じ街で', 'again') : `<div class="spd"><button data-a="skip|3"${U.busy ? ' disabled' : ''}>3か月すすめる</button><button data-a="skip|12"${U.busy ? ' disabled' : ''}>3月まで、すすめる</button></div>` + START('START', U.busy ? '走っています' : `${G.month(S.m)}月を、すすめる`, 'next', 1, U.busy || U.rc); }
  e.innerHTML = wj(`<i class="belt" aria-hidden="true"></i><button class="cord" data-a="stop"${cord ? '' : ' disabled'} aria-label="緊急停止。まとめて進めるのを、止める"><i></i><span>緊急停止</span></button><div class="leds">${L}</div>${narrow() ? '' : `<div class="run">${run}</div>`}`);
  dock.hidden = !narrow(); if (narrow()) dock.innerHTML = wj((U.scr === 'game' ? `<nav class="plates" role="tablist" aria-label="ジムの仕事">${plates()}</nav>` : '') + `<div class="run">${run}</div>`);
}
/* 重りのタブ */
let badT = {};
const plates = () => P.TABS.map(([k, t, s]) => `<button role="tab" class="pl p_${k}" data-a="tab|${k}" aria-selected="${U.tab === k}">${t}<small>${s}</small>${badT[k] ? '<em aria-label="気をつけること あり">！</em>' : ''}</button>`).join('');

/* ── 画面を出す ── */
function draw(top) {
  const dk = $('#dk'), g = $('#g'), sc0 = g.dataset.scr; g.dataset.scr = U.scr; if (sc0 !== U.scr) safe(); g.dataset.tab = U.scr === 'game' ? U.tab : ''; notice(); clearTimeout(U.lt); U.lt = setTimeout(look, 30); $('#snd').textContent = sfx.on ? '音あり' : '音なし';
  if (U.scr === 'title') { drawTitle(dk); return con(); } if (U.scr === 'setup') { drawSetup(dk, top); return con(); } if (U.scr === 'over') { drawOver(dk); return con(); }
  $('#plate').innerHTML = `${dateOf(S.m)}<small>${S.m >= 12 ? `${Math.floor(S.m / 12) + 1}年目` : `${S.m + 1}か月目`}<em>・${esc(short(S.mk.name))}</em></small>`;
  if (!$('.hd', dk)) dk.innerHTML = `<nav class="plates pc" role="tablist" aria-label="ジムの仕事"></nav><div class="cb"><i class="clip" aria-hidden="true"></i><header class="hd"></header><div class="sbh"></div><div class="pg"></div></div>`;
  const ad = advise(S); badT = {}; for (const [k, , to] of ad) if (k === 'bad' || (k === 'good' && S.cand.length && to === 'hito')) badT[to] = 1;
  $('.hd', dk).innerHTML = wj(P.header(S, U)); $('.plates', dk).innerHTML = plates(); $('.sbh', dk).innerHTML = P.subNav(S, U);
  const pg = $('.pg', dk), y = pg.scrollTop; pg.innerHTML = wj(P.page(S, U, ad)); pg.scrollTop = top ? 0 : y; if (top) { pg.classList.remove('tn'); void pg.offsetWidth; pg.classList.add('tn'); } gymState(X3()); if (U.ys) runYosou(); con();
  if (narrow() && top === 'tab') { const n = $('.cb', dk); if (scrollY > n.offsetTop - 8) scrollTo(0, Math.max(0, n.offsetTop - 8)); }
}
function drawTitle(dk) {
  const sv = load(1); $('#plate').textContent = '';
  dk.innerHTML = wj(`<div class="cb ttl"><i class="clip" aria-hidden="true"></i><div class="pg"><span class="tag">ジム編</span><h1><span>このジム、</span><span>あと<i class="n">3</i>ヶ月で</span><span>つぶれます。</span></h1><p class="hk"><span>来ない人の会費で、<br>回っている。</span></p>
<p>チェーンの会社が、手を引いた店。残ったあなたが、引きつぎます。日本の1,892の街から、場所を選んでください。</p><p>会員は312人。でも、今日来たのは41人。来ていない人たちの会費が、この店を支えています。その人たちは、いつか気づいて、静かにやめます。</p>
<div class="row">${sv ? `<button class="go" data-a="cont">つづきから<small>${esc(G.nm(sv.S))}（${sv.S.m + 1 > 12 ? `${Math.floor(sv.S.m / 12) + 1}年目` : `${sv.S.m + 1}か月目`}）</small></button><button class="sub" data-a="setup">新しく引きつぐ</button>` : `<button class="go" data-a="setup">このジムを、引きつぐ</button>`}<button class="sub" data-a="auto">おまかせで引きつぐ</button></div>
<ul class="pts"><li>会員は、1人ずつ計算しています。入った月、来た回数、やる気、友だち。足が遠のくと、ロッカーの名札がうすくなります。</li><li>人口・ジムの数・運動する人の割合・家賃・求人は、国の統計や公開された調査がもと。</li><li>電話を1本かけると、もどってくる人と、「あ、払ってた」とやめる人がいます。かけるかどうかは、あなたが決めます。</li><li>集客${Object.keys(D.MEAS).length}種類、まわりの店の動き${Object.keys(D.MOVES).length}種類、出来事${Object.keys(EVENTS).length}種類。店の名前で、地図の順番が変わります。</li><li>つぶれたら「何をしておけばよかったか」を、同じ運のまま計算し直して見せます。</li></ul>
<p class="nt">1回 20〜50分。とちゅうで閉じても、この端末に残ります。登場する店・会社・人は、架空です。ただし「トリニアス」と「マケスク」は、実在する会社とサイトです（PR）。</p><p class="nt"><a class="lk" href="../../gym3kagetsu/">特設ページを見る</a></p><p class="nt">ほかの店も、あと3ヶ月です。　<a class="lk" href="../tenpo-keiei/">ラーメン店編</a>　<a class="lk" href="../shika-keiei/">歯科クリニック編</a>　<a class="lk" href="../biyou-keiei/">美容室編</a>　<a class="lk" href="../juku-keiei/">学習塾編</a>　<a class="lk" href="../ryokan-keiei/">旅館編</a>　<a class="lk" href="../shotengai-keiei/">商店街編</a></p>${(r => r ? `<h3><span>あなたの記録</span></h3>${r}` : '')(recHtml(3))}</div></div>`);
}
function drawSetup(dk, top) {
  const s = U.set; if (s.row && !s.mk) mkSet(s); $('#plate').textContent = s.row ? `${prefOf(C, s.row)[0]} ${short(s.row[1])}` : 'ジムを、引きつぐ';
  if (!$('.prog', dk)) dk.innerHTML = `<div class="prog"></div><div class="cb"><i class="clip" aria-hidden="true"></i><div class="pg"></div></div>`;
  $('.prog', dk).innerHTML = SU.STEPS.map((t, i) => `<button data-a="step2|${i}" class="${i < s.step ? 'ok' : ''}"${i === s.step ? ' aria-current="step"' : ''}${i > 1 && !s.row ? ' disabled' : ''}><i>${i + 1}</i><span>${t}</span></button>`).join('');
  const pg = $('.pg', dk), y = pg.scrollTop; pg.innerHTML = wj(SU.setupPage(U, C)); pg.scrollTop = top ? 0 : y; if (top) { pg.classList.remove('tn'); void pg.offsetWidth; pg.classList.add('tn'); if (narrow()) scrollTo(0, 0); } if (s.row && s.step === 2) SU.fillOut(s, C);
}

/* ── 重ねる紙 ── */
const ov = h => { $('#ov').innerHTML = wj(h); const b = $('#ov [data-f]') || $('#ov button'); b?.focus({ preventScroll: true }); }, shut = () => { $('#ov').innerHTML = ''; if (evS) { evS = 0; safe(); } };
/* 出来事の札にかくれない所へ、3Dを寄せる */
const safeEv = () => { const c = $('#ov .ev,#ov .yr,#ov .hei'), v = $('#v3'); if (!c) return; const r = c.getBoundingClientRect(), h = v.clientHeight, w = v.clientWidth; evS = 1; if (narrow()) return stage.safe({ top: 12, bottom: Math.min(h * .6, Math.max(12, h - r.top + 6)), left: 0, right: 0 }); if (r.left > w * .7) return stage.safe({ top: 24, bottom: 24, left: 0, right: Math.max(0, w - r.left + 10), w, h }); stage.safe({ top: 24, bottom: Math.max(24, Math.min(h * .56, h - r.top + 14)), left: 0, right: 0, w, h }); };
const fit = () => { clearTimeout(U.es); if (narrow()) U.es = setTimeout(safeEv, 420); else safe(); };
/* つぎに使う3Dを、手の空いた時に1つずつ作っておく。スマホは、バーベルとロッカーまで */
const small = () => narrow() || (navigator.deviceMemory || 8) < 4;
function warmNext() { if (document.hidden || U.busy || Q.has('flat') || !stage.cur || !(U.scr === 'game' || (U.scr === 'setup' && U.set.step > 0)) || Object.values(stage.V).some(v => v.wait) || !stage.ready(stage.cur) && stage.V[stage.cur]?.ok !== false) return; const k = (small() ? ['bar', 'rokka'] : ['bar', 'rokka', 'town', 'michi']).find(k => !stage.V[k]); if (k) stage.warm(k); }

/* ── 出来事 ── */
const evFact = e => { const v = EVF[e.id]; return fact(Array.isArray(v) ? v[S.m % v.length] : v); };
function evCard(e) {
  U.lk = performance.now(); const E = EVENTS[e.id], done = e.sel, t = done ? e.res : E.t(S, e), sg = !done && E.more?.(S, e), ef = done || e.asked ? null : evFact(e), w = whoOf(S, e, E), tr = /^nz/.test(w), big = /^b\d+$/.test(e.id), nm = evName(S, e, E), ttl = typeof E.n === 'function' ? E.n(S, e) : E.n;
  ov(`<div class="sh evs${done || e.asked ? ' still' : ''}${big ? ' big' : ''}"><div class="ev" role="dialog" aria-modal="true" aria-label="${esc(ttl)}"><div class="who">${PT(evFace(S, e, E))}${nm ? `<b>${esc(nm)}</b>` : ''}</div><div class="b">${tr ? '<small class="nzo">株式会社トリニアス<i class="prl">PR</i></small>' : big ? `<small class="nzo">会員番号0107・${+e.id.slice(1)}／10</small>` : ''}<h3>${esc(ttl)}</h3><p>${esc(t)}</p>${sg ? `<ul class="memo">${sg.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}<div class="ch">${done ? `<button class="go" data-a="evok" data-f>つぎへ</button>` : (E.ask && !e.asked ? `<button class="ask" data-a="ask|${e.id}">${E.ask.l}${E.ask.s ? `<small>${E.ask.s}</small>` : ''}</button>` : '') + E.c(S, e).map((c, i) => `<button class="cq" data-a="pick|${e.id}|${i}"><i>${i + 1}</i><span>${esc(c.l)}${c.s ? `<small>${esc(c.s)}</small>` : ''}</span></button>`).join('')}</div>${ef ? `<button class="evf" data-a="src|${ef.k}"><i>実データ</i><span>${esc(ef.t)}</span><b>${esc(ef.big)}${esc(ef.unit)}</b></button>` : ''}</div></div></div>`); clearTimeout(U.es); U.es = setTimeout(safeEv, 420);
}
function events() {
  const e = S.ev.find(e => !e.sel); if (!e) { U.scr = 'game'; shut(); save(); gymState(X3()); draw(); return false; } const s = EVS[e.id], k = RVE[e.id], r0 = e.r?.id || e.r || e.rid, rid = S.rv.find(r => r.id === r0 || r.n === r0)?.id; sfx.play(s || 'pin');
  if (k) { townState(X3(), { view: 'people' }); stage.show('town'); if (rid) { stage.focus('town', rid); stage.play('town', 'event', rid, k); } }
  else { const [v, f, o, p] = EV3[e.id] || [/^b\d+$/.test(e.id) ? 'rokka' : 'gym', 'all']; if (v === 'rokka') { rokkaState(X3(), o || {}); stage.show('rokka'); if (f && f !== 'all') stage.play('rokka', 'open', '0107', { item: f }); else stage.focus('rokka', /^b\d+$/.test(e.id) ? '0107' : 'all'); } else { ({ gym: gymState, bar: barState, michi: michiState, town: townState })[v](X3(), o || {}); stage.show(v); stage.focus(v, f || 'all'); if (p) stage.pulse(p, v); else if (s === 'bad') stage.pulse('bad', v); else if (s === 'good') stage.pulse('star', v); } }
  evCard(e); return true;
}

/* ── ひと月を、すすめる ── */
async function month(n) {
  if (U.busy || !S || S.over) return; if (S.ev.some(e => !e.sel)) return events(); U.busy = 1; hurry = stopQ = 0; U.vend = U.fire = U.ys = null; $('#say').replaceChildren(); const from = S.cash, L = [], n0c = S.mem.length; let why = ''; sfx.play('start');
  if (narrow()) scrollTo({ top: 0, behavior: calm() ? 'auto' : 'smooth' }); $('#g').classList.add('sweeping'); con();
  while (L.length < n) {
    const c0 = S.cash, R = G.step(S); if (!R) break; L.push(R); if (S.over || R.mo === 3) break;
    if (n > 1) { if (S.cash < 0 && c0 >= 0) { why = '通帳が0円を下回ったので、止まりました。'; break; } if (S.ev.length) { why = '出来事があったので、止まりました。'; break; } if (S.cand.length) { why = '働きたい人が来たので、止まりました。'; break; } if (R.gone.length) { why = '働く人がやめたので、止まりました。'; break; } if (S.own.hp < 25) { why = 'あなたの体力が少なくなったので、止まりました。'; break; } if (S.gym.brk > 1) { why = 'こわれたマシンがふえたので、止まりました。'; break; } }
  }
  U.from = from; save(); const f0 = factOf(L[0].m, null, U.seenF); if (f0) U.seenF[f0.k] = 1; $('#hg').classList.add('off'); safe();
  await play(S, L, { stage, sfx, fact: f0, fast: () => U.fast, calm: calm(), hurry: () => hurry, stop: () => stopQ, tap: () => { hurry = 0; }, X: X3(), gymState, barState, notes: notes(L, why), n0: n0c, from, first: S.hist.length <= 3, narrow: narrow() });
  U.busy = 0; U.rc = 1; U.lk = performance.now(); $('#g').classList.remove('sweeping'); $('#hg').classList.remove('off'); hgKey = ''; notice(); con(); after(L);
}
/* 今月のこと */
function notes(L, why) {
  const R = L[L.length - 1], N = [], all = k => L.flatMap(r => r[k] || []), sum = k => L.reduce((a, r) => a + (r[k] || 0), 0); if (why) N.push(['', why]); if (L.some(r => r.sick)) N.push(['r', 'あなたが、倒れました。1か月ほど、フロアに立てない日がつづきます。']);
  for (const g of all('gone')) N.push(['r', `${sei(g.name)}さん（${D.ROLES[g.role].s || D.ROLES[g.role].n}）が、やめました。「${String(g.why || '').replace(/^「|」$/g, '').replace(/くて$/, 'かったので').replace(/て$/, 'たので')}」`]); if (S.cand.length) N.push(['g', `${S.cand.map(c => sei(c.name) + 'さん').join('、')}から、「働きたい」と返事が来ました。`]);
  if (sum('call')) N.push(['g', sum('wake') ? `足が遠のいた${n0(sum('call'))}人に声をかけて、${n0(sum('wake'))}人が、もどってきました。` : `足が遠のいた${n0(sum('call'))}人に、声をかけました。もどった人は、まだいません。`]); if (sum('mad') > 0) N.push(['r', `やめた${n0(sum('quit'))}人のうち${n0(sum('mad'))}人が、手つづきのことで、怒っていました。`]); if (R.full > 0) N.push(['', `いっぱいで、${n0(sum('full'))}人をことわりました。`]); if (R.cr?.some(x => x > 1)) N.push(['r', 'こんでいる時間に、マシンの前で、待つ人が出ています。']); if (S.gym.brk > 0) N.push(['r', `こわれたままのマシンが、${n0(S.gym.brk)}台あります。`]);
  mile(L).forEach(x => N.push(['g', x])); for (const r of L) for (const x of r.news || []) if (x[0] !== 'close') N.push([x[0] === 'study' || x[0] === 'hp' ? 'g' : '', jnS(S, x[2])]);
  if (S.cash < 0 && !S.over) N.push(['r', S.red === 1 ? '通帳が、0円を下回りました。3か月のうちにもどさないと、店をしめることになります。' : `店をしめるまで、あと${Math.max(1, 4 - S.red)}か月です。`]);
  const seen = new Set(); return N.filter(x => seen.has(x[1]) ? false : seen.add(x[1])).sort((a, b) => (b[0] === 'r') - (a[0] === 'r')).slice(0, 7);
}
function mile(L) {
  const o = [], g = S.got ||= {}, R = L[L.length - 1], one = (k, c, t) => { if (c && !g[k]) { g[k] = S.m; o.push(t); sfx.play('good', 1.2); } }, W = G.wordTable(S), wm = W.find(w => w.m0 && w.map <= 3), ws = W.find(w => w.seo && w.seo <= 3), wa = W.find(w => w.ai >= .5);
  one('kuro', L.some(r => r.net > 0 && r.prin > 0) || L.some(r => r.net > S.debt0 / 180), 'はじめて、ひと月のもうけが、返すお金と、家に入れるお金をこえました。'); one('reg200', R.reg >= 200, '通っている人が、200人をこえました。'); one('reg300', R.reg >= 300, '通っている人が、300人をこえました。'); one('gh10', R.n > 100 && R.ghost / R.n < .1, '来ていない人が、10人に1人より少なくなりました。'); one('mem600', R.n >= 600, '会員が、600人になりました。');
  one('r45', S.rev.avg >= 4.5 && S.rev.n > 40, '口コミの点が、4.5をこえました。'); one('map3', wm, `「${wm?.name}」の地図で、3番目までに入りました。`); one('seo3', ws, `「${ws?.name}」の検索で、3位までに入りました。`); one('ai50', wa, `「${wa?.name}」と聞かれたAIが、2回に1回は、この店の名前を出すようになりました。`); one('c10', S.cash >= 1e7, '通帳の残りが、1,000万円をこえました。'); one('loan0', debtOf(S) <= 0, '借りたお金を、全部、返し終わりました。'); one('top', standing(S).rank === 1 && S.m > 6, 'この街で、いちばん評判のいいジムになりました。');
  return o;
}
/* 月のしめのあと：閉まった店 → 1年のしめ → 出来事 */
function after(L) { const yq = L.find(r => r.mo === 3); U.yr = yq && !S.over ? Math.floor(yq.m / 12) : null; U.cq = L.flatMap(r => (r.news || []).filter(x => x[0] === 'close').map(x => S.rv.find(q => q.id === x[1]))).filter(Boolean).sort((a, b) => (b.k === 'ex') - (a.k === 'ex') || a.d - b.d).slice(0, 2); }
function nextCard() {
  U.lk = performance.now(); U.rc = 0; if (S.over) { shut(); return over(); }
  const r = U.cq?.shift(); if (r) { sfx.play('close'); townState(X3(), { view: 'people' }); stage.show('town'); stage.focus('town', r.id); stage.play('town', 'event', r.id, 'close'); ov(closeCard(S, r)); fit(); return; }
  if (U.yr != null) { const y = U.yr; U.yr = null; sfx.play('bell'); gymState(X3(), { time: 'asa' }); show('gym'); ov(yearCard(S, y)); return fit(); }
  shut(); hgKey = ''; U.scr = 'game'; $('#dk').innerHTML = ''; draw(1); roll(U.from, S.cash); return events();
}
function roll(a, b) { if (!$('#cashv') || a == null || a === b || calm()) return; const t0 = performance.now(); let p = -1; const f = t => { const e = $('#cashv'); if (!e) return; const k = Math.min(1, (t - t0) / 800), v = a + (b - a) * (1 - (1 - k) ** 3); if (k === 1 || t - p > 45) { p = t; e.innerHTML = ledYen(v); } if (k < 1) requestAnimationFrame(f); }; requestAnimationFrame(f); }

/* ── 見こみの表（選び方ごとに、この先を計算してくらべる） ── */
async function runYosou() { const k = U.ys, S0 = S, m = S.m, n = S.log.length, e0 = $('#ysb'); if (!k || !e0) return; const L = await yosou(S, k, LIST[k](S), { n: 3 }); if (S !== S0 || U.ys !== k || S.m !== m) return; const e = $('#ysb'); if (e && S.log.length === n) e.innerHTML = wj(yosouHtml(L, S.pol[k])); }

/* ── 遊んだ記録（この端末の中だけ） ── */
const recs = () => { try { return JSON.parse(localStorage.getItem(KEY + 'r')) || []; } catch (e) { return []; } };
function addRec() { if (S.rec) return; const end = S.over.why === 'end', l = last(S), r = { n: G.nm(S), c: `${S.mk.pref} ${short(S.mk.name)}`, m: S.m, y: end ? Math.round(G.yearSales(S)) : 0, d: end ? 0 : Math.round(debtOf(S)), k: l?.reg || 0, g: l?.ghost || 0, t: Date.now() }; S.rec = r.t; const L = [...recs(), r].sort((a, b) => b.y - a.y || b.m - a.m || a.d - b.d).slice(0, 30); try { localStorage.setItem(KEY + 'r', JSON.stringify(L)); } catch (e) {} }
function recHtml(k) { const L = recs(), me = L.findIndex(r => r.t === S?.rec), row = (r, i) => `<li class="${i === me ? 'me' : ''}"><i>${i + 1}</i><span><b>${esc(r.n)}</b><small>${esc(r.c)}<span class="nw">・通っている人 ${n0(r.k)}人</span></small></span><span class="tn">${r.y ? `<b>${man(r.y)}</b><small>10年目の売上</small>` : `<b class="r">${ym(r.m)}で閉店</b><small>残った借金 ${man(r.d)}</small>`}</span></li>`; return L.length ? `<ol class="rk">${L.slice(0, k).map(row).join('')}${me >= k ? row(L[me], me) : ''}</ol>` : ''; }

/* ── 終わり ── つぶれた時は、灯りが1つずつ消えて、シャッターがおりる */
function over() {
  U.scr = 'over'; const end = S.over.why === 'end', S0 = S; ga('gym_over', { why: S.over.why, months: S.m, sales: Math.round(G.yearSales(S) / 1e4), reg: last(S)?.reg || 0 }); addRec(); shut(); $('#dk').innerHTML = ''; try { localStorage.removeItem(KEY); } catch (e) {}
  gymState(X3(), end ? { time: 'asa' } : { time: 'yoru' }); sfx.play(end ? 'good' : 'quiet'); draw(1); scrollTo(0, 0);
  if (end) ['star', 'bell', 'star'].forEach((k, i) => setTimeout(() => U.scr === 'over' && stage.pulse(k), 900 + i * 1700)); else setTimeout(async () => { if (S !== S0 || U.scr !== 'over') return; for (let i = 0; i < 6; i++) sfx.play('dark', i * .4); await stage.play('gym', 'off', 3200); if (S === S0 && U.scr === 'over') { gymState(X3(), { time: 'yoru', now: {}, dark: 1, flags: { shimau: true } }); sfx.play('close'); } }, 1500);
  setTimeout(async () => { const row = rowOf(S0.cfg.code), W = await whatifA(S0, row, prefOf(C, row), (i, n) => { if (S !== S0) return false; const e = $('#wip'); if (e) e.textContent = `${i}／${n}`; }); if (!W || S !== S0) return; U.wi = W; const e = $('#wi'); if (e) e.innerHTML = wj(wiHtml(S, W)); if (S0.over.why === 'end' || S0.over.why === 'sold') return; const M = await mihonA(S0.cfg, row, prefOf(C, row), () => S === S0); if (!M || S !== S0) return; U.mh = M; const h = $('#mh'); if (h) h.innerHTML = wj(mhHtml(M)); }, 900);
}
function drawOver(dk) { $('#plate').innerHTML = `${dateOf(S.m - 1)}<small>${esc(short(S.mk.name))}</small>`; dk.innerHTML = wj(`<div class="cb"><i class="clip" aria-hidden="true"></i><div class="pg">${overHtml(S, U, recHtml(5))}</div></div>`); }

/* ── 保存 ── */
function save() { try { localStorage.setItem(KEY, JSON.stringify({ S })); } catch (e) {} }
function load(peek) { try { const x = JSON.parse(localStorage.getItem(KEY)); if (!x?.S || x.S.v !== 1 || x.S.over) return null; if (!peek) S = x.S; return x; } catch (e) { return null; } }
function start(cfg) { ga('gym_start', { city: cfg.code, loc: cfg.loc, size: cfg.size, who: cfg.who, keep: (cfg.keep || []).join('-') }); const row = rowOf(cfg.code); S = G.newGame(cfg, row, prefOf(C, row)); save(); Object.assign(U, { tab: 'mise', open: null, vend: null, wi: null, mh: null, riv: null, hire: null, me: null, st: 'all', ys: null, w: 'gym', ph: 'map', scr: 'game', rc: 0, _g: '', _v: null, r0: null }); hgKey = ''; $('#dk').innerHTML = ''; gymState(X3()); draw(1); scrollTo(0, 0); events(); }
const ABOUT = () => `<div class="sh"><div class="dlg" role="dialog" aria-label="数字の出どころ"><button class="x" data-a="close" data-f aria-label="とじる">×</button><h2>数字の出どころ</h2><ul class="sl2"><li>人口・ジムの数・昼間の人・商業地の土地の値段・雪の多い街＝${esc(C.src)}</li><li>運動する人の割合・日数は、総務省の社会生活基本調査の、県ごとの数字です。街ごとの数字ではありません。</li><li>ジムの数は2021年の経済センサスから。いまの数とは、ちがうことがあります。</li></ul><h2>「実データ」のカード</h2><ul class="sl2">${FACTS.map(f => `<li>${f.u ? `<a href="${esc(f.u)}" target="_blank" rel="noopener">${esc(f.t)}：${esc(f.big)}${esc(f.unit)}</a>` : `<span>${esc(f.t)}：${esc(f.big)}${esc(f.unit)}</span>`}<small>${esc(f.org)}「${esc(f.src)}」${esc(f.y)}</small></li>`).join('')}</ul><h2>ゲームの設定（めやす）</h2><ul class="sl2"><li>会員がやめる割合・電話の効き目・体験から入会する割合・集客や勉強の効き目・業者の腕・出来事が起きる確率・AIの答えに出る割合は、公開された調査の幅から決めた、めやすです。店によって、ちがいます。</li><li>実際の経営の成果を、約束するものではありません。</li></ul></div></div>`;

/* ── 操作 ── */
const nameLive = (nm, mk, k) => { const a = $('#nmv'), b = $('#nmi'); if (a) a.innerHTML = wj(NU.judgeHtml(mk, nm)); if (b) b.innerHTML = NU.ideaHtml(mk, k, nm); };
const doAct = a => { const ok = G.act(S, a); if (ok) save(); draw(); return ok; }, flash = () => { hgKey = ''; notice(); };
const goTo = (sel, b = 'nearest') => setTimeout(() => $(sel)?.scrollIntoView({ block: b, behavior: calm() ? 'auto' : 'smooth' }), 60), closeDlg = () => { if ($('#ov .dlg')) { shut(); U.bk = ''; } }, reset = () => { U.vend = U.fire = U.ys = null; };
const A = {
  snd() { sfx.toggle(); $('#snd').textContent = sfx.on ? '音あり' : '音なし'; }, about() { ov(ABOUT()); }, src(k) { const h = factDlg(k); if (h) { U.bk = $('#ov').innerHTML; ov(h); } }, close() { if (U.bk) { const h = U.bk; U.bk = ''; $('#ov').innerHTML = h; return; } shut(); if (S && U.scr === 'game' && !U.busy && !U.rc && S.ev.some(e => !e.sel)) events(); }, stop() { stopQ = hurry = 1; sfx.play('stop'); },
  setup() { U.set = newSet(); U.scr = 'setup'; S = null; hgKey = ''; $('#dk').innerHTML = ''; draw(1); scrollTo(0, 0); }, cont() { load(); U.scr = 'game'; hgKey = ''; U._g = ''; U.tab = 'mise'; $('#dk').innerHTML = ''; gymState(X3()); draw(1); events(); },
  auto() { const L = C.rows.filter(r => r[C.cols.indexOf('pop25')] > 60000), s = U.set = newSet(); s.row = L[Math.floor(Math.random() * L.length)]; s.who = ['ten', 'sen', 'kai'][Math.floor(Math.random() * 3)]; s.loc = ['juta', 'eki', 'road'][Math.floor(Math.random() * 3)]; mkSet(s); sfx.play('start'); start(SU.setupCfg(s)); },
  pref(i) { U.set.pref = +i; U.set.more = 0; draw(); setTimeout(() => $('.cl')?.scrollIntoView({ block: 'nearest', behavior: calm() ? 'auto' : 'smooth' }), 40); }, more() { U.set.more = 1; draw(); },
  city(c) { const s = U.set; s.row = rowOf(c); s.name = ''; mkSet(s); draw(); setTimeout(() => $('.cc')?.scrollIntoView({ block: narrow() ? 'start' : 'end', behavior: calm() ? 'auto' : 'smooth' }), 60); },
  set(k, v) { const s = U.set; s[k] = v; if (k === 'loc') mkSet(s); draw(); if (k !== 'who') sfx.play('pin'); }, keep(k) { const s = U.set, i = s.keep.indexOf(k); if (i >= 0) s.keep = s.keep.filter(x => x !== k); else s.keep = [...s.keep, k].slice(-2); sfx.play(i >= 0 ? 'tap' : 'plate'); draw(); },
  back() { const s = U.set; if (s.step) { s.step--; draw(1); } else { U.scr = 'title'; $('#dk').innerHTML = ''; draw(1); } }, fwd() { const s = U.set; if (s.step === 4 && NU.nameNg(s.mk, s.name || s.autoName).length) return; if (s.step === 1 && !s.row) return; if (s.step === 3 && s.keep.length < 2) return say('引きつぐ物は、2つ。', 'r'); s.step++; draw(1); sfx.play('paper'); }, step2(i) { const s = U.set; if (+i < 2 || s.row) { s.step = +i; draw(1); } },
  open0() { sfx.play('start'); start(SU.setupCfg(U.set)); }, again() { const c = S.cfg, nm = G.nm(S); U.set = newSet(); U.wi = null; Object.assign(U.set, { row: rowOf(c.code), loc: c.loc, size: c.size, who: c.who, keep: [...(c.keep || ['meibo', 'sensei'])], name: nm, step: 2 }); U.scr = 'setup'; S = null; hgKey = ''; $('#dk').innerHTML = ''; mkSet(U.set); draw(1); scrollTo(0, 0); },
  tab(k) { closeDlg(); U.tab = k; reset(); if (k !== 'machi') U.riv = null; sfx.play('plate'); draw('tab'); }, sub(k) { U.sub[U.tab] = k; reset(); draw('tab'); }, go(t, k, sel) { closeDlg(); U.tab = t; if (typeof k === 'string' && k) U.sub[t] = k; reset(); const at = typeof sel === 'string' && sel[0] === '@'; const ms = typeof sel === 'string' && !at && t === 'net' && !!D.MEAS[sel]; if (ms) U.open = sel; draw('tab'); if (at) { const q = `.pg [data-a="${sel.slice(1)}"]`; goTo(q, 'center'); setTimeout(() => $(q)?.classList.add('look'), 420); } else if (ms) goTo('.ms.op', 'start'); else if (typeof sel === 'string') goTo('#' + sel, 'start'); }, judge() { ov(P.judgeDlg(S, judgeNow())); },
  /* 「もし、今日ぜんいん来たら」 */
  zenin() { gymState(X3(), { flags: { zenin: true } }); show('gym', 'all'); sfx.play('steps'); ov(P.zeninDlg(S, G.zenin(S))); }, ys(k) { U.ys = U.ys === k ? null : k; draw(); if (U.ys) goTo('#ysb'); },
  open(k) { if (U.tab !== 'net' || U.sub.net !== 'shikake') return A.go('net', 'shikake', k); U.open = U.open === k ? null : k; U.vend = null; U.redo = 0; draw(); }, redo() { U.redo = 1; draw(); }, fast() { U.fast = U.fast ? 0 : 1; const b = $('[data-a="fast"]'); if (b) b.setAttribute('aria-pressed', !!U.fast); if (U.fast) hurry = 1; },
  next() { month(1); }, skip(n) { const k = +n === 12 ? (15 - G.month(S.m)) % 12 + 1 : +n; month(k); }, rcok() { nextCard(); }, nextcard() { nextCard(); },
  pick(id, i) { if (!S.ev.some(e => e.id === id)) return events(); const c0 = S.cash; G.act(S, ['ev', id, +i]); save(); evCard(S.ev.find(e => e.id === id)); if (S.cash > c0) { stage.pulse('coin'); sfx.play('coin', .1); } con(); }, ask(id) { G.act(S, ['ask', id]); evCard(S.ev.find(e => e.id === id)); }, evok() { events(); },
  /* 名簿：1人の記録をひらく・電話する */
  me(n) { U.me = U.me === +n ? null : +n; draw(); if (U.me != null) { stage.play('rokka', 'open', noOf(U.me), { item: 'note' }); sfx.play('locker'); goTo('.mc.op'); } }, stf(k) { U.st = k; U.me = null; U.mm = 30; draw(); }, mm() { U.mm = (U.mm || 30) + 60; draw(); }, call(n) { if (!doAct(['call', +n])) return say(G.callsLeft(S) <= 0 ? '今月は、もう5本かけた。' : 'いまは、かけられない。', 'r'); const r = S.said1; sfx.play('phone'); stage.play('rokka', 'knock', [noOf(+n)], { back: r?.r === 'back' ? [noOf(+n)] : [], out: r?.r === 'quit' ? [noOf(+n)] : [] }); setTimeout(() => { sfx.play(r?.r === 'back' ? 'wake' : r?.r === 'quit' ? 'fade' : 'quiet'); say(r?.r === 'back' ? '「…行ってみようかな」' : r?.r === 'quit' ? '「あ、払ってた。やめます」' : '出なかった。', r?.r === 'back' ? 'l' : r?.r === 'quit' ? 'r' : ''); }, 900); },
  feeall() { if (doAct(['feeall'])) { sfx.play('stamp'); say('いまの会員も、新しい会費になる。'); } else say('いまは、できない。', 'r'); }, yachin() { if (doAct(['yachin'])) { const r = S.saidR; sfx.play(r?.ok ? 'good' : 'quiet'); say(r?.ok ? `家賃が、${Math.round(r.d * 100)}%下がった。` : '「うちも、きびしくてね」と、ことわられた。', r?.ok ? 'l' : 'r'); flash(); } else say('家賃の相談は、1年に1回。', 'r'); },
  ms(id, m) { if (m === 'off') m = 0; m = +m; if (m === 3) { U.vend = U.vend === id ? null : id; return draw(); } U.vend = null; const p = S.pol.ms[id]; if (doAct(['ms', id, { mode: m, budget: p?.budget, redo: U.redo }]) && m === 1) { say(id === 'hp' ? '閉店のあと、少しずつページを作りはじめた。' : `「${D.MEAS[id].s}」を始めた。`); sfx.play('pen'); } U.redo = 0; draw(); },
  plan(id, i) { doAct(['ms', id, i === 'off' ? { mode: 0 } : { mode: 1, plan: +i }]); }, vend(id) { U.vend = U.vend === id ? null : id; draw(); }, talk(k) { doAct(['talk', k]); },
  hire3(id, sl) { const v = sl === 't' ? G.trin(id) : G.vendor(S, id, +sl), p = S.pol.ms[id]; if (D.MEAS[id].once && S.cash < v.fee) return say('お金が、たりない。', 'r'); U.vend = null; if (doAct(['ms', id, { mode: 3, v, budget: p?.budget, redo: U.redo }])) { sfx.play('stamp'); say(v.tr ? '「まかせてください！」長澤さんが、ガッツポーズをした。' : `${v.name}と、契約した。`, v.tr ? 'l' : ''); if (v.tr) { stage.pulse('star', stage.cur); setTimeout(() => sfx.play('good'), 240); ga('gym_trinias', { ms: id, m: S.m }); } } U.redo = 0; draw(); },
  pr(id) { U.pr = U.pr === id ? null : id; U.fire = null; draw(); }, hb(k) { U.hire = U.hire === k ? null : k; draw(); if (U.hire) goTo('.hb2.op'); }, ky(n) { U.ky = +n; U.riv = null; draw(); },
  word(k) { const w = S.pol.words, i = w.indexOf(k); if (i < 0 && w.length >= 3) return say('ねらえるのは、3つまで。どれかを外してから。', 'r'); doAct(['words', i < 0 ? [...w, k] : w.filter(x => x !== k)]); }, pw(k) { U.w = k; draw(); goTo('.phone'); }, ph(k) { U.ph = k; draw(); }, tg(k) { U.tg = k; draw(); if (k[0] === 't') goTo('.k-sg', 'start'); },
  pol(k, v) { const n = isNaN(+v) || v === '' ? v : +v, was = S.pol[k]; if (doAct(['pol', k, n])) { sfx.play('pin'); const s = P.polSay(S, k, n, was); if (s) say(s); if (k === 'liv') flash(); } else if (n !== was) say(P.polNg(S, k, n), 'r'); },
  hire(role, m) { U.hire = role; doAct(['hire', role, m]); if (m !== 'off') { say(`${D.ROLES[role].n}を、さがしはじめた。`); sfx.play('paper'); } }, offer(role, d) { doAct(['offer', role, (S.pol.w[role] || G.wageNow(S, role)) + +d]); },
  take(id, a) { const c = S.cand.find(c => c.id === id), n = S.staff.length; if (!c) return; if (c.fee > S.cash) return say('紹介の会社にはらうお金が、たりない。', 'r'); if (doAct(['take', id, +a])) { if (S.staff.length > n) { sfx.play('good'); stage.pulse('in'); say(`${sei(c.name)}さんが、来てくれることになった。`, 'l'); } else { sfx.play('bad'); say(`${sei(c.name)}さんに、ことわられた。`, 'r'); } } },
  no(id) { doAct(['no', id]); }, raise(id, n) { if (doAct(['raise', id, +n])) { say('「ありがとうございます！」'); stage.pulse('star'); } }, up(p) { if (doAct(['up', +p])) { say(`全員の給料を、${p}％上げた。`); stage.pulse('star'); sfx.play('good'); } else say('給料をそろって上げられるのは、3か月に1回。', 'r'); },
  fire(id) { const s = S.staff.find(s => s.id === id); if (U.fire !== id) { U.fire = id; draw(); return say(`${sei(s.name)}さんにやめてもらうなら、もう一度押す`, 'r'); } U.fire = null; doAct(['fire', id]); },
  nmset(...x) { const v = x.filter(y => typeof y === 'string').join('|'); if (U.scr === 'setup') U.set.name = v; else U.rn = v; draw(); sfx.play('stamp'); }, nmroll() { const k = Math.floor(Math.random() * 1e6), g = U.scr === 'setup', s = U.set; if (g) s.nk = k; else U.nk = k; nameLive(g ? s.name || s.autoName : U.rn || G.nm(S), g ? s.mk : S.mk, k); },
  rno() { U.rno = !U.rno; U.rn = ''; draw(); }, rngo() { const v = U.rn; if (doAct(['name', v])) { U.rno = false; U.rn = ''; sfx.play('stamp'); say(`看板が「${v}」になった。`); draw(); } }, nz(id) { closeDlg(); U.tab = 'net'; U.sub.net = 'shikake'; U.open = id; U.vend = G.isTr(S, id) ? null : id; U.redo = id === 'hp' && S.lv.hp ? 1 : 0; shut(); draw(); goTo('.nzc'); }, nzdiag() { ov(trDiag(S)); ga('gym_shindan', { m: S.m }); },
  rest() { if (doAct(['rest'])) { sfx.play('quiet'); say('3日だけ、だれも走っていない海を見に行った。'); } else say('休めるのは、半年に1回。', 'r'); }, st(k) { const on = S.pol.st[k]; if (doAct(['st', k, on ? 0 : 1])) { sfx.play('stamp'); say(on ? 'やめた。' : `「${D.STUDY[k].n}」を、始めた。`); } else say('いまは、始められない。', 'r'); }, crs(k) { if (doAct(['crs', k])) { sfx.play('stamp'); say(`「${D.COURSE[k].n}」を、始めた。`); } else say('いまは、始められない。', 'r'); },
  eq(k, h) { if (doAct(['eq', k, typeof h === 'string' ? h : ''])) { sfx.play('plate'); stage.pulse('star'); say(h === 'lease' ? `${D.EQUIP[k].n}：リースで入れた。` : h === 'loan' ? `${D.EQUIP[k].n}：お金を借りて、入れた。` : `${D.EQUIP[k].n}：お金をはらった。`); } else say('いまは、入れられない。', 'r'); }, kata(k) { const on = S.pol.kata === k; if (doAct(['pol', 'kata', on ? '' : k])) { sfx.play(on ? 'pin' : 'good'); say(on ? 'いったん、「だれでも」の店にもどした。' : `「${D.KATA[k].s || D.KATA[k].n}」に、なると決めた。`, on ? '' : 'l'); } else say('まだ、用意ができていない。', 'r'); },
  loan(k) { const m = G.loanMax(S, k), v = U.loan[k] == null ? m : Math.min(m, U.loan[k]); if (doAct(['loan', k, v])) { sfx.play('coin'); say(`${man(v)}が、通帳に入った。`); } U.loan[k] = null; draw(); flash(); }, resche() { if (doAct(['resche'])) { sfx.play('stamp'); say('元金の返済を、1年待ってもらえることになった。', 'l'); flash(); } else say('いまは、待ってもらえない。', 'r'); }, two(k) { if (k === 'ask') { U.tw = 1; return draw(); } U.tw = 0; if (doAct(['two', 'close'])) { sfx.play('stamp'); say('2つ目の店を、たたんだ。', 'r'); } draw(); flash(); }, due() { if (doAct(['due'])) { sfx.play('stamp'); say('引きつぎのお金を、12回に分けてもらった。', 'l'); flash(); } else say('いまは、分けてもらえない。', 'r'); },
  riv(id) { if (id === 'me') { U.riv = null; if (U.scr === 'game') { U.tab = 'mise'; draw(1); } return; } U.riv = U.riv === id ? null : id; if (U.scr !== 'game' || !S) return; U.tab = 'machi'; draw(); if (U.riv) goTo('.rvc'); },
  share(how) { const ys = G.yearSales(S), u = 'https://shimulabo.com/gym3kagetsu/', t = `${short(S.mk.name)}（${S.mk.pref}）のジム「${G.nm(S)}」を引きついだら、${S.over.why === 'end' ? `10年つぶれずに「${rankOf(S)}」になりました。10年目の売上 ${man(ys)}、通っている人 ${n0(last(S)?.reg || 0)}人。` : `${ym(S.m)}で閉店しました。残った借金 ${man(debtOf(S))}。`}\n#このジムあと3ヶ月でつぶれます`; ga('share', { method: how, content_type: 'sim', item_id: 'gym-keiei' }); if (how === 'x') return void window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(t + '\n') + '&url=' + encodeURIComponent(u), '_blank', 'noopener'); navigator.clipboard?.writeText(t + '\n' + u).then(() => say('コピーしました'), () => say('コピーできませんでした', 'r')); },
};
document.addEventListener('click', e => { const b = e.target.closest('[data-a]'); if (U.busy && !(b && /^(fast|snd|src|close|stop)$/.test(b.dataset.a.split('|')[0]))) { hurry = 1; return; } if (!b || b.disabled) return; const [k, ...v] = b.dataset.a.split('|'); if (!U.fast && /^(pick|evok|ask|nextcard|rcok)$/.test(k) && performance.now() - (U.lk || 0) < 280) return; if (!['snd', 'next', 'skip', 'pick', 'evok', 'pol', 'kata', 'tab', 'stop', 'open0', 'auto', 'zenin', 'me', 'call', 'keep', 'set'].includes(k)) sfx.play('tap'); A[k]?.(...(v.length ? v : [b, e])); });
document.addEventListener('focusin', e => { const t = e.target; if (t.id === 'q' && narrow()) setTimeout(() => document.activeElement === t && t.scrollIntoView({ block: 'start', behavior: calm() ? 'auto' : 'smooth' }), 260); });
document.addEventListener('input', e => { const t = e.target, s = U.set, pi = C.cols.indexOf('pop25'); if (t.id === 'q') { s.q = t.value.trim(); const L = s.q ? C.rows.filter(r => r[1].includes(s.q) || r[2].includes(s.q)).sort((a, b) => b[pi] - a[pi]).slice(0, 14) : []; $('#qr').innerHTML = s.q ? (L.length ? SU.cityList(L, s.row, 0, C) : '<p class="nt">見つかりません。ひらがなでも、さがせます。</p>') : ''; $$('.jp,.lg,.pk').forEach(x => x.hidden = !!s.q); return; }
  const [k, x] = (t.dataset.i || '').split('|'); if (k === 'name') { s.name = t.value.trim().slice(0, G.NMAX); const nm = s.name || s.autoName; nameLive(nm, s.mk, s.nk ?? s.seed); clearTimeout(U.nt); U.nt = setTimeout(() => { setup3d(U, C); con(); }, 420); } else if (k === 'rename') { U.rn = t.value.trim().slice(0, G.NMAX); nameLive(U.rn || G.nm(S), S.mk, U.nk ?? S.seed); const g = $('.rnb .go'); if (g) g.disabled = !NU.renOk(S, U.rn); } else if (k === 'bud') $('#bv').textContent = '月' + man(+t.value); else if (k === 'brw') { U.loan[x] = +t.value; $('#b_' + x).textContent = man(+t.value) + 'を借りる'; } });
document.addEventListener('change', e => { const [k, x] = (e.target.dataset.i || '').split('|'); if (k === 'bud') { const p = S.pol.ms[x]; if (p) doAct(['ms', x, { mode: p.mode, v: p.v, budget: +e.target.value }]); } });
document.addEventListener('keydown', e => { if (e.isComposing || e.keyCode === 229) return; if (e.key === 'Enter' && e.target.id === 'q') { const b = $('#qr button'); if (b) b.click(); } if (e.key === 'Escape' && $('#ov .dlg')) A.close(); });
const tip = $('#tip'), showTip = e => { const g = e.target.closest?.('[data-tip]'); if (!g) { tip.classList.remove('on'); return; } const [a, b] = g.dataset.tip.split('|'); tip.replaceChildren(Object.assign(document.createElement('b'), { textContent: b }), a); tip.classList.add('on'); const w = tip.offsetWidth; tip.style.left = Math.min(innerWidth - w / 2 - 8, Math.max(w / 2 + 8, e.clientX)) + 'px'; tip.style.top = Math.max(48, e.clientY - 8) + 'px'; };
document.addEventListener('pointermove', showTip); document.addEventListener('pointerdown', showTip); addEventListener('resize', () => { clearTimeout(U.rz); U.rz = setTimeout(() => { safe(); con(); }, 160); });

/* ── はじまり ── */
(async () => {
  stage.init($('#v3'), { flat: Q.has('flat'), onpick: (id, v) => { if (U.busy || U.rc || U.scr !== 'game' || !S) return; if (v === 'town') return A.riv(id); if (v === 'rokka') { const n = parseInt(stage.V.rokka?.st?.cells?.[id]?.no, 10); if (S.mem.some(e => e.n === n)) { U.tab = 'kaiin'; U.sub.kaiin = 'meibo'; U.me = n; draw(); goTo('.mc.op'); } } if (v === 'michi') { U.tab = 'kaiin'; U.sub.kaiin = 'tsuzuku'; draw(); } } });
  try { C = await (await fetch('cities.json?v=1')).json(); } catch (e) { $('#dk').innerHTML = '<div class="cb"><div class="pg"><p>街のデータを、読みこめませんでした。ページを、もう一度ひらいてください。</p></div></div>'; return; }
  U.scr = 'title'; const c = Q.get('city'); draw(1); $('#g').classList.add('go1'); if (c && rowOf(c)) { U.set = newSet(); Object.assign(U.set, { row: rowOf(c), step: 1 }); if (D.LOCS[Q.get('loc')]) U.set.loc = Q.get('loc'); if (Q.get('name')) U.set.name = Q.get('name').slice(0, G.NMAX); U.scr = 'setup'; mkSet(U.set); $('#dk').innerHTML = ''; draw(1); }
  setInterval(warmNext, 1600); if (Q.has('t')) window.T = { U, G, D, P, A, SU, V, draw, start, month, S: { get: () => S, set: x => { S = x; } }, get C() { return C; }, over, events, evCard, nextCard, rowOf, stage, save, X3, gymState, rokkaState, barState, michiState, townState, newSet, mkSet, notes, closeCard, yearCard, prefOf, notice, con };
})();
