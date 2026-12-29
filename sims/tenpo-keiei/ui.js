// この店、あと3ヶ月でつぶれます。— 画面の流れ（題名 → 開店のしたく → 毎月 → 閉店／10年）
import * as D from './data.js'; import * as G from './engine.js'; import { EVENTS } from './events.js'; import { whatif, ym } from './whatif.js'; import { sfx } from './sfx.js';
import { $, $$, wj, esc, n0, yen, sgn, man, pct, last, cl, dateOf, PT, FACE, ownerFace, staffFace, cash0, cashChart, CH } from './u.js';
import * as P from './pages.js'; import * as BZ from './rank.js'; import * as NU from './name-ui.js'; import { trDiag } from './tr-ui.js';
const U = { scr: 'title', tab: 'now', open: null, vend: null, redo: 0, ph: 'map', w: 'near', loan: {}, busy: 0, set: null, fast: 0 }, KEY = 'tk1', Q = new URLSearchParams(location.search);
let S = null, C = null, V = null, seen = {};
const SNOW = ['北海道', '青森', '岩手', '秋田', '山形', '新潟', '富山', '石川', '福井', '長野', '福島'];
const NAMES = ['ラーメン まだまだ', '麺屋 あしたも', '中華そば 灯り坂', 'らーめん 三度目', '麺処 ゆげの下', 'ラーメン ひとやすみ', '中華そば 夜明け前', '麺屋 もう一杯'];
const ga = (n, p) => { try { gtag('event', n, p); } catch (e) {} };
const rowOf = code => C.rows.find(r => r[0] === code), prefOf = row => C.pref[+row[0].slice(0, 2) - 1];
const newSet = () => { const seed = Math.floor(Math.random() * 1e9); return { step: 0, seed, pref: null, q: '', more: 0, row: null, loc: 'jutaku', size: 'm', level: 1, menu: 'shoyu', who: 'shugyo', loan: null, name: '', price: null, autoName: NAMES[seed % NAMES.length] }; };

/* ── 3Dのお店 ── */
const setV = o => { try { V?.set(o); } catch (e) { console.warn(e); } }, pulse = k => { try { V?.pulse(k); } catch (e) { console.warn(e); } };
// 見る所：集客＝通りから、人＝厨房、店＝店の中、ほかは店の全体
const LOOK = { promo: 'street', staff: 'kitchen', shop: 'inside' };
function look(k) { k ||= U.scr === 'setup' ? (U.set?.step === 3 ? 'kitchen' : U.set?.step === 4 ? 'sign' : 'all') : U.scr === 'game' && !S?.over ? (U.tab === 'promo' && S.cfg.loc === 'road' ? 'all' : LOOK[U.tab] || 'all') : 'all'; if (k === U.lo) return; U.lo = k; try { V?.focus(k); } catch (e) { console.warn(e); } }
function shopState(o = {}) {
  if (!S) return; const l = last(S), mo = G.month(S.m), load = l ? l.load : .5;
  setV({ loc: S.cfg.loc, urban: S.mk.u, snow: SNOW.includes(S.mk.pref), month: mo, time: 'night', seats: S.shop.seats, level: S.shop.level, sign: S.shop.sign, name: G.nm(S), crowd: cl(l ? .08 + load * .92 : .1, 0, 1.6), staff: S.staff.length, owner: S.pol.od > 0, tired: cl(1 - S.own.hp / 100, 0, 1), dirt: cl(S.shop.dirt / 90, 0, 1), flags: { flyer: !!S.pol.ms.flyer?.mode, nobori: !!S.shop.nobori, aboard: !!S.pol.ms.stamp?.mode || !!S.pol.ms.line?.mode, delivery: false, open: !S.over || S.over.why === 'end' }, ...o });
}
function setupState() { const s = U.set; if (!s?.row) return; const mk = G.market(s.row, prefOf(s.row), s.loc), z = D.SIZES[s.size]; s.mk = mk; setV({ loc: s.loc, urban: mk.u, snow: SNOW.includes(mk.pref), month: 4, time: 'dusk', seats: z.seats, level: s.level, sign: s.level > 1 ? 1 : s.level, name: s.name || s.autoName, crowd: .35, staff: 0, owner: true, tired: 0, dirt: s.level ? 0 : .35, flags: { flyer: false, nobori: false, aboard: false, delivery: false, open: true } }); }

/* ── 貼り紙 ── */
let hgKey = '';
function notice() {
  let c = '', t = '', k = '';
  if (U.scr === 'title') { t = 'この店、<br><span class="nw">あと<b>3</b>ヶ月で</span><br>つぶれます。'; k = 'title'; }
  else if (U.scr === 'setup' || !S) { t = ''; k = 'none'; }
  else if (S.over) { t = S.over.why === 'end' ? `10年、<br>つぶれません<br>でした。` : `閉店の<br>お知らせ`; c = S.over.why === 'end' ? '' : 'dead'; k = 'over'; }
  else { const r = G.runway(S), y = n => n >= 12 ? `<b>${Math.floor(n / 12)}</b>年${n % 12 ? `<b>${n % 12}</b>か月` : ''}` : `<b>${n}</b>か月`;
    if (S.cash < 0) { const n = Math.max(1, 4 - S.red); t = `この店、<br><span class="nw">あと<b>${n}</b>か月で</span><br>つぶれます。<small>通帳が0円より上に<br>もどれば助かる</small>`; c = 'dead'; k = 'd' + n; }
    else if (r == null) { const n = Math.floor(S.cash / G.fixedCost(S)); t = `だれも来なければ<br><span class="nw">あと<b>${n}</b>か月で</span><br>お金がなくなる。`; k = 's' + n; }
    else if (r === Infinity || r > 60) { t = `この店、<br>しばらく<br>つぶれません。`; k = 'ok'; }
    else { t = `この店、<br><span class="nw">あと${y(r)}で</span><br>つぶれます。<small>直近3か月のペースが<br>続いた場合</small>`; k = 'n' + r; if (r > 12 && r % 12) c = 'long'; } }
  if (k === hgKey) return; hgKey = k; $('#hg').innerHTML = t ? `<div class="hg new ${c}">${t}</div>` : '';
}
const say = (t, c = '') => { while ($('#say').children.length > 1) $('#say').firstChild.remove(); const e = document.createElement('span'); e.className = c; e.textContent = t; $('#say').append(e); setTimeout(() => e.remove(), 3700); };

/* ── 画面を出す ── */
function draw(top) {
  const dk = $('#dk'); $('#g').dataset.scr = U.scr; notice(); clearTimeout(U.lt); U.lt = setTimeout(() => U.busy || look(), 40); $('#hud').hidden = U.scr !== 'game' || !S?.hist.length; $('#snd').textContent = sfx.on ? '音あり' : '音なし';
  if (U.scr === 'title') return drawTitle(dk);
  if (U.scr === 'setup') return drawSetup(dk, top);
  if (U.scr === 'over') return drawOver(dk);
  $('#plate').textContent = `${dateOf(S.m)}　${S.m >= 12 ? `${Math.floor(S.m / 12) + 1}年目` : `${S.m + 1}か月目`}　${P.short(S.mk.name)}`;
  if (!$('.hd', dk)) dk.innerHTML = `<header class="hd"></header><nav class="tabs" role="tablist"></nav><div class="pg"></div><div class="nx"><button class="go" data-a="next">今月を終える</button><button class="sub" data-a="skip|3">3か月<br>まとめて</button><button class="sub" data-a="skip|12">1年<br>まとめて</button></div>`;
  hud(); const bad = {}; for (const [k, , to] of G.advise(S)) if (k === 'bad' || (k === 'good' && S.cand.length && to === 'staff')) bad[to] = (bad[to] || 0) + 1;
  $('.hd', dk).innerHTML = wj(P.header(S)); $('.tabs', dk).innerHTML = P.TABS.map(([k, t]) => `<button role="tab" data-a="tab|${k}" aria-selected="${U.tab === k}">${t}${bad[k] ? `<em>!</em>` : ''}</button>`).join('');
  const pg = $('.pg', dk), y = pg.scrollTop; pg.innerHTML = wj(P.page(S, U)); pg.scrollTop = top ? 0 : y;
  if (top === 'tab' && innerWidth < 900) { const t = $('.tabs', dk).offsetTop; if (scrollY > t) scrollTo(0, t); }
}
// 店の下に、先月の数字を大きく並べる（前の月との差つき）
function hud() {
  const h = S.hist, a = h[h.length - 1], b = h[h.length - 2]; if (!a) return; const day = r => r.served / Math.max(1, r.cap.days), df = (x, y, u) => { if (!b) return '<small></small>'; const d = Math.round(x - y); return `<small class="${d < 0 ? 'r' : ''}">${d === 0 ? '前の月と同じ' : (d > 0 ? '＋' : '−') + n0(Math.abs(d)) + u}</small>`; };
  $('#hud').innerHTML = `<dl><dt>先月のお客さん</dt><dd>${n0(a.served)}<i>人</i></dd>${df(a.served, b?.served, '人')}</dl><dl><dt>売上</dt><dd>${n0(a.sales)}<i>円</i></dd>${df(a.sales, b?.sales, '円')}</dl><dl><dt>1日に</dt><dd>${n0(day(a))}<i>人</i></dd>${df(day(a), b && day(b), '人')}</dl><dl><dt>店の込みぐあい</dt><dd>${n0(Math.min(a.load, 9.99) * 100)}<i>%</i></dd><small class="${a.load > 1 ? 'r' : ''}">${a.load > 1 ? `${n0(a.lost)}人が帰った` : a.load < .3 ? 'がらがら' : a.load < .7 ? '余裕がある' : 'にぎやか'}</small></dl>`;
}
function drawTitle(dk) {
  const sv = load(1), en = sv ? null : lastEnd(); $('#plate').textContent = '';
  dk.innerHTML = `<div class="pg ttl"><span class="tag">ラーメン店編</span><h1>この店、あと<b>3</b>ヶ月で<br>つぶれます。</h1>
<p>日本の1,892の街から場所を選んで、ラーメン店を開きます。だれを雇うか。いくらで売るか。だれに集客をたのむか。毎月決めて、10年つづけてください。</p>
<p>通帳が0円を下回ったまま3か月たつと、倒産です。</p>
<div class="bt">${sv ? `<button class="go" data-a="cont">つづきから　<span class="nw">${esc(G.nm(sv.S))}</span><span class="nw">（${sv.S.m + 1 > 12 ? `${Math.floor(sv.S.m / 12) + 1}年目` : `${sv.S.m + 1}か月目`}）</span></button><button class="sub" data-a="setup">新しく店を開く</button>` : `<button class="go" data-a="setup">街をえらんで、店を開く</button>`}<button class="sub" data-a="auto">おまかせで開店する</button><button class="sub" data-a="bz|title">みんなの番付を見る</button>${en ? `<button class="sub" data-a="last">前の店「${esc(G.nm(en.S))}」の結果を見る</button>` : ''}</div>
<ul class="adv"><li><span>人口・家賃・時給は、国の統計がもと。家賃は推計です。</span></li><li><span>集客は16種類。地図・検索・AI・SNS・広告・チラシ。</span></li><li><span>つぶれたら「何をしておけばよかったか」を、同じ運のまま計算し直して見せます。</span></li></ul>
<p class="le">1回 10〜30分。とちゅうで閉じても、この端末に残ります。登場する会社・店・人は、「トリニアス（PR）」のほかは架空です。</p><a class="sl" href="../../ato3kagetsu/">特設ページを見る</a>　<a class="sl" href="../shika-keiei/">歯科クリニック編もあります</a>　<a class="sl" href="../biyou-keiei/">美容室編もあります</a>　<a class="sl" href="../juku-keiei/">学習塾編もあります</a>　<a class="sl" href="../ryokan-keiei/">旅館編もあります</a>　<a class="sl" href="../gym-keiei/">ジム編もあります</a>　<a class="sl" href="../shotengai-keiei/">商店街編もあります</a>${(r => r ? `<h2 style="margin-top:26px">あなたの記録</h2>${r}` : '')(recHtml(3))}</div>`;
}
function drawSetup(dk, top) {
  const s = U.set; if (s.row) s.mk = G.market(s.row, prefOf(s.row), s.loc); $('#plate').textContent = s.row ? `${prefOf(s.row)[0]} ${P.short(s.row[1])}` : '開店のしたく';
  if (!$('.prog', dk)) dk.innerHTML = `<div class="prog"></div><div class="pg"></div><div class="left" hidden></div><div class="nx"></div>`;
  $('.prog', dk).innerHTML = P.STEPS.map((t, i) => `<button data-a="step2|${i}" class="${i < s.step ? 'ok' : ''}"${i === s.step ? ' aria-current="step"' : ''}${i > 0 && !s.row ? ' disabled' : ''}>${t}</button>`).join('');
  const pg = $('.pg', dk), y = pg.scrollTop; pg.innerHTML = wj(P.setupPage(U, C)); pg.scrollTop = top ? 0 : y; if (top && innerWidth < 900) scrollTo(0, Math.min(scrollY, dk.offsetTop));
  const lf = $('.left', dk), q = s.row && s.step > 1; lf.hidden = !q; if (q) lf.innerHTML = P.leftBar(s); const left = s.row ? P.leftMoney(s).left : 0;
  $('.nx', dk).innerHTML = `<button class="sub" data-a="back">もどる</button>${s.step < 5 ? `<button class="go" data-a="fwd"${s.row ? '' : ' disabled'}>${s.row ? 'つぎへ' : '街をえらんでください'}</button>` : `<button class="go" data-a="open0"${left < 0 ? ' disabled' : ''}>${left < 0 ? 'お金がたりません' : 'のれんを出す'}</button>`}`;
}
/* ── 重ねる紙 ── */
const ov = h => { $('#ov').innerHTML = wj(h); const b = $('#ov [data-f]') || $('#ov button'); b?.focus({ preventScroll: true }); }, shut = () => { $('#ov').innerHTML = ''; };
function evCard(e) {
  U.lk = performance.now(); const E = EVENTS[e.id], done = e.sel, t = done ? e.res : E.t(S, e), sg = !done && E.more?.(S, e), im = E.who === 'owner' ? ownerFace(S) : E.who === 'staff' && S.staff.length ? staffFace(S.staff.find(s => s.id === e.s) || S.staff[0]) : FACE[E.who] || 'ow_0';
  ov(`<div class="sh${done || e.asked ? ' still' : ''}"><div class="ev" role="dialog" aria-modal="true">${PT(im).replace('<span', `<span data-n="${WHOIS[E.who] || ''}"`).replace(' data-n=""', '')}<div class="b">${E.x ? '<small class="nz">株式会社トリニアス<i class="prl">PR</i></small>' : ''}<h3>${esc(E.n)}</h3><p>${esc(t)}</p>${sg ? `<ul class="memo">${sg.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}<div class="ch">${done ? `<button data-a="evok" data-f>つぎへ</button>` : (E.ask && !e.asked ? `<button class="ask" data-a="ask|${e.id}">${E.ask.l}${E.ask.s ? `<small>${E.ask.s}</small>` : ''}</button>` : '') + E.c(S, e).map((c, i) => `<button data-a="pick|${e.id}|${i}">${esc(c.l)}${c.s ? `<small>${esc(c.s)}</small>` : ''}</button>`).join('')}</div></div></div></div>`);
}
const WHOIS = { sales: '営業の人', sales2: '営業の人', phone: '電話', news: 'お知らせ', hokenjo: '保健所', kouko: '公庫の担当', customer: 'お客さん', student: 'お客さん', senpai: '修業先の先輩', ooya: '大家さん', influ: 'お客さん', tv: 'テレビ局', family: '家族', owner: 'あなた', staff: 'スタッフ', nz0: 'コンサルタント 長澤', nz1: 'コンサルタント 長澤', nz2: 'コンサルタント 長澤', nz3: 'コンサルタント 長澤', nz4: 'コンサルタント 長澤', nz5: 'コンサルタント 長澤' };
const EVS = { salescall: 'ring', google: 'ring', star1: 'bad', noshow: 'ring', fakeout: 'bad', poison: 'bad', fridge: 'bad', back: 'bad', tv: 'door', influ: 'door', bento: 'door', jouren: 'door', welcome: 'door', senpai: 'door', aikyaku: 'good', subok: 'good', nagasawa: 'door', trwin: 'good', trai: 'good', trhp: 'door', trllmo: 'door', namestop: 'ring' };
function events() { const e = S.ev.find(e => !e.sel); if (!e) { U.scr = 'game'; shut(); save(); draw(); return false; } sfx.play(EVS[e.id] || 'tap'); if (EVS[e.id] === 'ring') pulse('phone'); else if (EVS[e.id] === 'bad') pulse('bad'); evCard(e); return true; }

/* ── 1か月をすすめる ── */
const wait = ms => new Promise(r => setTimeout(r, ms)); let hurry = 0;
async function month(n) {
  if (U.busy || !S || S.over) return; if (S.ev.some(e => !e.sel)) return events(); U.busy = 1; hurry = 0; U.vend = null; $('#say').replaceChildren(); const from = S.cash, m0 = S.m, L = []; let why = '';
  if (innerWidth < 900) scrollTo({ top: 0, behavior: 'smooth' });
  while (L.length < n) {
    const c0 = S.cash, f0 = S.fans, R = G.step(S); if (!R) break; L.push(R); if (S.over) break;
    if (n > 1) { if (S.cash < 0 && c0 >= 0) { why = '通帳が0円を下回ったので、止まりました'; break; } if (S.ev.length) { why = '出来事があったので、止まりました'; break; } if (S.cand.length) { why = 'バイトの応募が来たので、止まりました'; break; } if (R.gone.length) { why = 'スタッフが辞めたので、止まりました'; break; } if (S.own.hp < 25) { why = '体力が少なくなったので、止まりました'; break; } }
  }
  U.from = from; save(); await tally(L, from); receipt(L, why); U.busy = 0;
}
function tally(L, from) {
  return new Promise(res => {
    const el = $('#ty'), sv = L.reduce((a, b) => a + b.served, 0), sl = L.reduce((a, b) => a + b.sales, 0), nw = L.reduce((a, b) => a + b.nw * b.served / Math.max(1, b.want), 0), T = U.fast ? 700 : Math.min(3600, 2100 + L.length * 260), R = L[0], load = L.reduce((a, b) => a + b.load, 0) / L.length, red = matchMedia('(prefers-reduced-motion:reduce)').matches; let t0 = 0, ph = -1, cn = 0;
    el.hidden = false; $('#hud').hidden = true; $('#hg').style.opacity = 0; sfx.play('door'); look('all'); shopState({ month: R.mo, time: 'day', crowd: cl(load, .03, 1.6) }); if (load > .85) pulse('rush');
    const f = t => { t0 ||= t; const k = red || hurry ? 1 : Math.min(1, (t - t0) / T), i = Math.min(L.length - 1, Math.floor(k * L.length)), kk = k * L.length - i, dn = new Date(G.year(L[i].m), L[i].mo, 0).getDate(), d = Math.min(dn, 1 + Math.floor(Math.min(1, kk) * dn)), e = k;
      const p = k < .34 ? 0 : k < .62 ? 1 : 2; if (p !== ph) { ph = p; if (p) setV({ time: p === 1 ? 'dusk' : 'night' }); } if (Math.floor(k * 5) > cn) { cn++; pulse('coin'); sfx.play('coin'); }
      el.innerHTML = `<div class="day">${G.year(L[i].m)}年${L[i].mo}月<b>${d}日</b></div><dl><dt>来たお客さん</dt><dd>${n0(sv * e)}人</dd></dl><dl class="big"><dt>売上</dt><dd>${n0(sl * e)}円</dd></dl>`;
      if (k < 1) requestAnimationFrame(f); else setTimeout(() => { el.hidden = true; $('#hg').style.opacity = 1; res(); }, hurry || red ? 60 : 420); };
    requestAnimationFrame(f);
  });
}
function receipt(L, why) {
  const R = L[L.length - 1], n = L.length, sum = k => L.reduce((a, b) => a + b[k], 0), ln = {}, on = {}; for (const r of L) { for (const [k, l, v] of r.line) (ln[k] ||= [l, 0])[1] += v; for (const [l, v] of r.once) on[l] = (on[l] || 0) + v; }
  let i = 0; const p = h => `<div class="p" style="--i:${i++}">${h}</div>`, row = (a, b, c = '') => p(`<div class="l ${c}"><span>${a}</span><span>${b}</span></div>`), net = sum('net') + sum('oneoff'), sv = sum('served'), days = L.reduce((a, b) => a + b.cap.days, 0), wh = whyOver(R);
  const head = `<div class="n">${esc(G.nm(S))}</div><div class="c">${esc(S.mk.pref)} ${esc(P.short(S.mk.name))}　${D.LOCS[S.cfg.loc].n.replace(/（.+/, '')}</div><div class="c">${n > 1 ? `${dateOf(L[0].m)}〜${G.month(R.m)}月（${n}か月分）` : `${dateOf(R.m)}分`}　営業${Math.round(days)}日</div><hr>`;
  const body = row(`売上<small>${n0(sv)}人 × 平均${n0(sum('sales') / Math.max(1, sv))}円</small>`, sgn(sum('sales')), 'tt') + '<hr>' + Object.values(ln).map(([l, v]) => row(l, '−' + n0(v))).join('') + '<hr>' + row('店のもうけ', sgn(sum('oper')), 'tt') + (sum('prin') ? row('借りたお金の返済', '−' + n0(sum('prin'))) : '') + row('あなたの生活費', '−' + n0(sum('live'))) + (sum('tax') > 0 ? row('税金<small>1年分をまとめて</small>', '−' + n0(sum('tax')), 'r') : '') + Object.entries(on).map(([l, v]) => row(esc(l), sgn(v), v < 0 ? 'r' : '')).join('') + '<hr>' + row(n > 1 ? '合わせて残ったお金' : '今月の残り', sgn(net), 'xl ' + (net < 0 ? 'r' : '')) + row('通帳の残り', yen(S.cash), S.cash < 0 ? 'r tt' : 'tt') + p(`<div class="ft">${S.over ? '長いあいだ、<br>ありがとうございました。' : net >= 0 ? '今月も、<br>おつかれさまでした。' : S.cash < 0 ? '来月こそ。' : 'おつかれさまでした。<br>来月は、黒字に。'}</div>`);
  const notes = []; if (why) notes.push(why); if (R.sick) notes.push(['r', 'あなたが倒れました。店を2週間休みます。']); for (const r of L) for (const g of r.gone) notes.push(['r', `${g.name}さんが辞めました。`]); if (S.cand.length) notes.push(`${S.cand.map(c => c.name).join('さん、')}さんから応募がありました。`); const mw = L.map(r => r.mw).filter(Boolean).pop(); if (mw) notes.push(`最低賃金が上がりました。${mw[1]}人の時給を${n0(mw[0])}円にします。`);
  if (R.lost > R.want * .04) notes.push(['r', `${n0(R.lost)}人が、入れずに帰りました。`]); const ml = mile(L), got = ml.length > 0; ml.forEach(x => notes.push(x)); if (S.cash < 0 && !S.over) notes.push(['r', S.red === 1 ? '通帳が0円を下回りました。3か月のうちにもどさないと、倒産です。' : `倒産まで、あと${Math.max(1, 4 - S.red)}か月です。`]);
  if (R.ch.buzz > 5) notes.push('SNSの投稿が、大きく広まりました。'); const yr = R.mo === 3 && S.hist.length >= 12 ? S.hist.slice(-12) : null; if (yr) notes.push(`${Math.floor(R.m / 12) + 1}年目の売上は、${man(yr.reduce((a, b) => a + b.sales, 0))}でした。`);
  ov(`<div class="sh" data-a="rush"><div class="rcw"><div class="rc pr0">${head}${body}<div class="hanko ${net < 0 ? 'a' : 'k'}" style="--d:${i * 58 + 420}ms">${net < 0 ? '赤字' : '黒字'}</div></div><div class="rs">${notes.length ? `<ul class="memo2">${notes.map(x => Array.isArray(x) ? `<li class="${x[0]}">${esc(x[1])}</li>` : `<li>${esc(x)}</li>`).join('')}</ul>` : ''}<button class="go" data-a="rcok" data-f>${S.over ? 'つぎへ' : `${G.month(S.m)}月へ`}</button></div></div></div>`);
  shopState(); U.scr = 'game'; const tk = setInterval(() => { if (!$('.rc.pr0')) return clearInterval(tk); sfx.play('print'); }, 58); setTimeout(() => clearInterval(tk), i * 58 + 100); U.pr = setTimeout(() => { if ($('.rc.pr0')) { sfx.play('stamp'); if (R.sick) pulse('sick'); else if (net < 0) pulse('money_out'); else if (got) pulse('star'); } }, i * 58 + 480);
  if (S.cash < 0) setTimeout(() => sfx.play('heart'), i * 58 + 900); draw(1);
}
const whyOver = () => '';
function mile(L) {
  const o = [], g = S.got ||= {}, R = L[L.length - 1], one = (k, c, t) => { if (c && !g[k]) { g[k] = S.m; o.push(t); sfx.play('good', 1.6); } };
  one('kuro', L.some(r => r.net > 0), 'はじめて、黒字になりました。'); one('f100', S.fans >= 100, '常連さんが100人をこえました。'); one('f500', S.fans >= 500, '常連さんが500人をこえました。'); one('f1000', S.fans >= 1000, '常連さんが1,000人をこえました。');
  one('map3', R.W.some(w => w.f && w.map <= 3 && w.n > 6), `「${R.W.find(w => w.f && w.map <= 3)?.name}」の地図で、3番目までに入りました。`); one('ai50', R.W.some(w => w.ai >= .5), `「${R.W.find(w => w.ai >= .5)?.name}」と聞かれたAIが、2回に1回は店の名前を出すようになりました。`); one('s1000', R.sales >= 3e6, 'ひと月の売上が300万円をこえました。'); one('c10', S.cash >= 1e7, '通帳の残りが1,000万円をこえました。'); one('loan0', S.loan.b <= 0, '開業のときの借金を、返し終わりました。');
  return o;
}
// 通帳の数字を、前の残りから今の残りへ動かす
function roll(a, b) { const el = $('#cashv'); if (!el || a == null || a === b || matchMedia('(prefers-reduced-motion:reduce)').matches) return; const t0 = performance.now(), f = t => { const e = $('#cashv'); if (!e) return; const k = Math.min(1, (t - t0) / 750), v = a + (b - a) * (1 - (1 - k) ** 3); e.innerHTML = (v < 0 ? '−' : '') + n0(Math.abs(v)) + '<i>円</i>'; e.classList.toggle('r', v < 0); if (k < 1) requestAnimationFrame(f); }; requestAnimationFrame(f); }
/* ── 遊んだ記録（この端末の中だけ） ── */
const debtOf = S => [S.loan, ...S.loans].reduce((a, l) => a + Math.max(0, l.b), 0) - Math.min(0, S.cash);
const recs = () => { try { return JSON.parse(localStorage.getItem(KEY + 'r')) || []; } catch (e) { return []; } };
function addRec() { if (S.rec) return; const end = S.over.why === 'end', r = { n: G.nm(S), c: `${S.mk.pref} ${P.short(S.mk.name)}`, m: S.m, y: end ? Math.round(G.yearSales(S)) : 0, d: end ? 0 : Math.round(debtOf(S)), t: Date.now() }; S.rec = r.t; const L = [...recs(), r].sort((a, b) => b.y - a.y || b.m - a.m || a.d - b.d).slice(0, 30); try { localStorage.setItem(KEY + 'r', JSON.stringify(L)); } catch (e) {} }
function recHtml(k) {
  const L = recs(), me = L.findIndex(r => r.t === S?.rec), row = (r, i) => `<li class="${i === me ? 'me' : ''}"><i>${i + 1}</i><span><b>${esc(r.n)}</b><small>${esc(r.c)}</small></span><span class="tn">${r.y ? `<b>${man(r.y)}</b><small>10年目の売上</small>` : `<b class="r">${ym(r.m)}で閉店</b><small>残った借金 ${man(r.d)}</small>`}</span></li>`;
  return L.length ? `<ol class="rk">${L.slice(0, k).map(row).join('')}${me >= k ? row(L[me], me) : ''}</ol>` : '';
}
/* ── 終わり ── */
const lastEnd = () => { try { const x = JSON.parse(localStorage.getItem(KEY + 'e')); return x?.S?.over && x.S.v === 1 ? x : null; } catch (e) { return null; } }, keepEnd = () => { try { localStorage.setItem(KEY + 'e', JSON.stringify({ S, r: U.bz?.r })); } catch (e) {} };
function over(again) { const s = S; U.scr = 'over'; U.wi = null; if (!again) { U.bz = null; ga('ato3_over', { why: S.over.why, months: S.m, sales: Math.round(G.yearSales(S) / 1e4) }); addRec(); keepEnd(); } shut(); shopState({ time: 'night', crowd: S.over.why === 'end' ? 1.2 : 0 }); sfx.play(S.over.why === 'end' ? 'good' : 'shut'); try { localStorage.removeItem(KEY); } catch (e) {} draw(1); scrollTo(0, 0); setTimeout(() => { if (S !== s) return; const row = rowOf(S.cfg.code), W = whatif(S, row, prefOf(row)); U.wi = W; const e = $('#wi'); if (e) e.innerHTML = wiHtml(W); }, 700); }
function wiHtml(W) {
  const end = S.over.why === 'end'; if (!W.length) return '<li><i>・</i><div><p>判断を1つ変えただけでは、結果はほとんど変わりませんでした。場所や大きさなど、はじめの選び方から変えてみましょう。</p></div></li>';
  return W.map((w, i) => `<li><i>${i + 1}</i><div><p>${esc(w.t)}${/トリニアス|長澤| prime/.test(w.t) ? '<i class="prl">PR</i>' : ''}</p><b>${end ? `通帳の残りが ${man(w.cash)}` : w.end ? '10年、つぶれなかった' : `${ym(w.m - S.m)} 長くもった`}</b><small>${end ? `実際は${man(S.cash)}` : w.end ? `10年目の売上 ${man(w.ys)}` : `${ym(w.m)}で倒産（実際は${ym(S.m)}）`}${/トリニアス|長澤| prime/.test(w.t) ? '<br>ゲームの中の計算です。実際の成果を約束するものではありません。' : ''}</small></div></li>`).join('');
}
// お金はどこへ行ったか・つぶれた理由（遊んだ記録の合計から出す）
function money(S) {
  const o = { open: S.open.sum, sales: 0, live: 0, prin: 0, tax: 0, once: 0, got: 0, served: 0, days: 0 }, ln = {}; for (const h of S.hist) { o.sales += h.sales; o.live += h.live; o.prin += h.prin; o.tax += h.tax; o.served += h.served; o.days += h.cap.days; for (const [k, l, v] of h.line) (ln[k] ||= [l, 0])[1] += v; for (const [, v] of h.once) v < 0 ? o.once -= v : o.got += v; }
  const L = [['店を開くためのお金', o.open], ...Object.values(ln), ['あなたの生活費', o.live], ['借金の返済', o.prin], ['税金', o.tax], ['設備と、急な出費', o.once]].filter(x => x[1] > 0).sort((a, b) => b[1] - a[1]); return { ...o, ln, L, out: L.reduce((a, b) => a + b[1], 0) };
}
function causes(S, w) {
  const p = k => (w.ln[k]?.[1] || 0) / Math.max(1, w.sales) * 100, c0 = cash0(S), day = w.served / Math.max(1, w.days), fx = w.L.filter(x => !['材料', '店を開くためのお金', '設備と、急な出費', '税金'].includes(x[0])).reduce((a, b) => a + b[1], 0), mg = (w.sales - (w.ln.food?.[1] || 0)) / Math.max(1, w.served), need = fx / mg / Math.max(1, w.days), R = [];
  if (need > day * 1.04) R.push([(need / day - 1) * 60, `1日に来たお客さんは、平均${n0(day)}人。残すには、1日${n0(need)}人ほど必要でした。`]);
  if (c0 < 2.6e6) R.push([26 - c0 / 1e5, `店を開くのに${man(w.open)}つかい、手元に${man(c0)}しか残っていませんでした。`]);
  if (p('rent') > 13) R.push([p('rent') - 8, `売上100円のうち、${n0(p('rent'))}円が家賃でした。`]); if (p('labor') > 32) R.push([p('labor') - 24, `売上100円のうち、${n0(p('labor'))}円が人件費でした。`]); if (p('promo') > 12) R.push([p('promo') - 6, `売上100円のうち、${n0(p('promo'))}円が集客のお金でした。`]);
  const lost = S.hist.reduce((a, h) => a + h.lost, 0); if (lost > w.served * .12) R.push([18, `${n0(lost)}人が、入れずに帰っていました。`]); if (S.hist.filter(h => h.hp < 30).length > S.hist.length * .25) R.push([15, 'あなたの体力が、いつも足りていませんでした。']);
  return R.sort((a, b) => b[0] - a[0]).slice(0, 2).map(x => x[1]);
}
const RANK = [[45e6, '街でいちばんの店'], [32e6, '行列の絶えない店'], [22e6, '街の名物'], [14e6, 'なじみの店'], [0, '町のあかり']];
function drawOver(dk) {
  const W0 = money(S), end = S.over.why === 'end', ys = G.yearSales(S), tot = S.hist.reduce((a, b) => a + b.served, 0); $('#plate').textContent = `${dateOf(S.m - 1)}　${P.short(S.mk.name)}`;
  dk.innerHTML = `<div class="pg fin"><h1>${end ? `10年、のれんを<br>守りました。` : `${esc(G.nm(S))}は、<br>${ym(S.m)}で閉店しました。`}</h1><p class="nz">${esc(S.mk.pref)} ${esc(P.short(S.mk.name))}・${D.LOCS[S.cfg.loc].n}・${S.shop.seats}席</p>
${end ? `<div style="margin-top:16px">10年目の売上</div><div class="huge">${n0(ys / 1e4)}<i>万円</i></div><p><b>「${RANK.find(r => ys >= r[0])[1]}」</b></p>` : `<div style="margin-top:16px">残った借金</div><div class="huge r">${n0(debtOf(S) / 1e4)}<i>万円</i></div>`}
<div id="bzx">${BZ.box(S, U.bz || {})}</div>
<div class="kv" style="margin-top:14px"><div>来たお客さん<b>${n0(tot)}人</b></div><div>最後の常連さん<b>${n0(S.fans)}人</b></div><div>いちばんの月<b>${man(Math.max(...S.hist.map(h => h.net)))}</b></div><div>通帳の残り<b class="${S.cash < 0 ? 'r' : ''}">${man(S.cash)}</b></div></div>
${end ? '' : (c => c.length ? `<h2>つぶれた理由</h2><ul class="why">${c.map(x => `<li>${x}</li>`).join('')}</ul>` : '')(causes(S, W0))}
<h2>${end ? 'もし、1つだけ変えていたら' : '何をしておけば、よかったか'}</h2><p class="le">同じ街・同じ運のまま、判断を1つだけ変えて、最初から計算し直しました。</p><ul class="wi" id="wi">${U.wi ? wiHtml(U.wi) : '<li><i>…</i><div><p>計算し直しています</p></div></li>'}</ul>
<h2>${end ? '10年' : ym(S.m)}で出ていったお金 <small class="nz nw" style="font:400 13px var(--go)">合わせて${man(W0.out)}</small></h2><div class="hb">${W0.L.slice(0, 9).map(([l, v]) => `<span>${esc(l)}</span><span><i style="width:${v / W0.L[0][1] * 100}%"></i></span><b>${man(v)}</b>`).join('')}</div>
<h2>通帳の動き</h2>${cashChart(S, { all: 1 })}
<h2>あなたの記録 <small class="nz" style="font:400 13px var(--go)">この端末の中だけに残ります</small></h2>${recHtml(5)}
<div class="ttl" style="padding:0"><div class="bt"><button class="go" data-a="again">同じ街で、もう一度</button><button class="sub" data-a="setup">べつの街で開く</button><button class="sub" data-a="share|x">結果をXで教える</button><button class="sub" data-a="share|copy">結果をコピーする</button></div></div></div>`;
}
/* ── 保存 ── */
function save() { try { localStorage.setItem(KEY, JSON.stringify({ S })); } catch (e) {} }
/* ── 番付にのせる ── */
const bzPut = () => { const e = $('#bzx'); if (e) e.innerHTML = BZ.box(S, U.bz || {}); };
async function bzSend() {
  const q = U.bz ||= {}, s = S; if (q.st || q.r) return; q.shop = $('#bz_shop')?.value.trim() || ''; q.own = $('#bz_own').value.trim(); q.e = BZ.why(S, q.own); q.k = q.e ? 'own' : ''; if (q.e) { sfx.play('shut'); ga('ato3_rank_ng', { k: 'pre' }); bzPut(); $('#bz_own')?.focus({ preventScroll: true }); return; } q.st = 1; bzPut();
  const r = await BZ.submit(S, C, q.shop, q.own); q.st = 0; if (S !== s) return; if (r.ok) { q.r = r; try { localStorage.setItem('tkown', q.own); } catch (e) {} keepEnd(); sfx.play('stamp'); setTimeout(() => sfx.play('good'), 260); ga('ato3_rank_send', { end: +(S.over.why === 'end'), rank: r.mon[0], on: r.mon[2] }); } else { q.e = r.e; q.k = r.k; sfx.play('shut'); ga('ato3_rank_error', { k: r.k || 'net' }); ga('ato3_rank_ng_' + (r.k || 'net')); }
  bzPut(); const b = $(r.ok ? '#bzx .go' : r.k === 'own' ? '#bz_own' : '#bz_shop, #bz_own'); b?.focus({ preventScroll: true }); $('#bzx').scrollIntoView({ block: 'nearest', behavior: 'smooth' });
}
document.addEventListener('submit', e => { if (e.target.id === 'bzf') { e.preventDefault(); bzSend(); } });
function load(peek) { try { const x = JSON.parse(localStorage.getItem(KEY)); if (!x?.S || x.S.v !== 1 || x.S.over) return null; if (!peek) S = x.S; return x; } catch (e) { return null; } }
function start(cfg) { ga('ato3_start', { city: cfg.code, loc: cfg.loc, size: cfg.size, level: cfg.level }); const row = rowOf(cfg.code); S = G.newGame(cfg, row, prefOf(row)); save(); U.tab = 'now'; U.open = U.vend = U.wi = U.bz = null; U.scr = 'game'; hgKey = ''; shopState(); draw(1); scrollTo(0, 0); events(); }
const ABOUT = () => `<div class="sh"><div class="dlg" role="dialog"><h2>数字の出どころ</h2><ul><li>人口・昼の人口・年齢・ひとり暮らしの数・所得・飲食店の数・地価＝${esc(C.src)}</li><li>家賃は、地価からの推計です。市区町村ごとの地価は、街ごとの数字がそろう2008年の平均を使っています。いまの値段とは、ちがうことがあります。${n0(C.rows.filter(r => r[15]).length)}の街は、地価そのものも推計です。</li><li>最低賃金は、令和8年度の県ごとの金額。毎年4%ずつ上がる設定です。</li></ul><h2>ゲームの設定（めやす）</h2><ul><li>店の前を通る人の数、集客の効き目、業者の腕、スタッフの力、出来事が起きる確率、AIで店を探す人の割合は、このゲームのために決めた数字です。実際の効果を約束するものではありません。</li><li>店の名前の効き目は、海外の調査とGoogleのきまりを参考に決めた、ゲームの設定です。</li><li>登場する会社・店・人物は、「株式会社トリニアス」とその商材（PR）のほかは、すべて架空です。トリニアスの効き目もゲームの設定で、実際の成果を約束するものではありません。</li></ul><p class="le" style="margin-top:14px">出典：統計ダッシュボード（https://dashboard.e-stat.go.jp/）のデータを加工して作成。このサービスは、統計ダッシュボードのAPI機能を使用していますが、サービスの内容は国によって保証されたものではありません。</p><p style="margin-top:16px"><button class="go" data-a="close" data-f style="width:100%">とじる</button></p></div></div>`;

/* 打つたびに、見立てを出しなおす（入力の箱はそのまま） */
const nameLive = (nm, mk, menu, k) => { const a = $('#nmv'), b = $('#nmi'); if (a) a.innerHTML = NU.judgeHtml(mk, nm, menu); if (b) b.innerHTML = NU.ideaHtml(mk, menu, k, nm); };
const towns = () => BZ.loadTowns(() => { const e = $('#t1'); if (e && U.set?.row) e.innerHTML = BZ.town(U.set.row[0]); });
/* ── 操作 ── */
const doAct = a => { const ok = G.act(S, a); if (ok) { save(); shopState(); } draw(); return ok; };
const A = {
  snd() { sfx.toggle(); $('#snd').textContent = sfx.on ? '音あり' : '音なし'; }, about() { ov(ABOUT()); }, close() { shut(); if (S && U.scr === 'game' && S.ev.some(e => !e.sel)) events(); },
  setup() { U.set = newSet(); U.scr = 'setup'; S = null; draw(1); towns(); }, cont() { load(); U.scr = 'game'; hgKey = ''; U.tab = 'now'; shopState(); draw(1); events(); },
  auto() { const L = C.rows.filter(r => r[5] > 1.2e5 && r[5] < 9e5), s = U.set = newSet(); s.row = L[Math.floor(Math.random() * L.length)]; const pf = prefOf(s.row); let b = null; for (const loc of ['shotengai', 'jutaku', 'road']) { const size = loc === 'road' ? 'l' : 'm', o = G.outlook({ who: 'shugyo', loc, size, level: 1, loan: 9e6, menu: 'shoyu', name: 'x' }, s.row, pf); if (!b || o.net > b.net) b = { loc, size, net: o.net }; } s.loc = b.loc; s.size = b.size; s.mk = G.market(s.row, pf, s.loc); start(P.setupCfg(s)); },
  pref(i) { U.set.pref = +i; U.set.more = 0; draw(); $('.cl')?.scrollIntoView({ block: 'nearest' }); }, more() { U.set.more = 1; draw(); },
  city(c) { const s = U.set; s.row = rowOf(c); s.loan = s.price = null; draw(); setupState(); $('#cc')?.scrollIntoView({ block: 'end', behavior: 'smooth' }); },
  set(k, v) { const s = U.set; s[k] = k === 'level' ? +v : v; if (k === 'loc') { if (v === 'road' && 'sm'.includes(s.size)) s.size = 'l'; if (v !== 'road' && 'lx'.includes(s.size)) s.size = 'm'; if (v === 'roji' && s.size === 'm') s.size = 's'; s.price = null; } if (k !== 'menu') s.loan = null; draw(); setupState(); },
  back() { const s = U.set; if (s.step) { s.step--; draw(1); } else { U.scr = 'title'; draw(); } }, fwd() { U.set.step++; draw(1); }, step2(i) { if (+i <= U.set.step || U.set.row) { U.set.step = +i; draw(1); } },
  nmset(...x) { const v = x.filter(y => typeof y === 'string').join('|'); if (U.scr === 'setup') { U.set.name = v; draw(); setupState(); } else { U.rn = v; draw(); } sfx.play('stamp'); }, nmroll() { const k = Math.floor(Math.random() * 1e6); if (U.scr === 'setup') U.set.nk = k; else U.nk = k; const s = U.set, g = U.scr === 'setup'; nameLive(g ? s.name || s.autoName : U.rn || G.nm(S), g ? s.mk : S.mk, g ? s.menu : S.shop.menu, k); },
  rno() { U.rno = !U.rno; U.rn = ''; draw(); }, rngo() { const v = U.rn; if (doAct(['name', v])) { U.rno = false; U.rn = ''; sfx.play('stamp'); say(`看板が「${v}」になった。`); draw(); } }, nz(id) { U.tab = 'promo'; U.open = U.vend = id; shut(); draw(); setTimeout(() => $('.nzc')?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }), 60); }, nzdiag() { ov(trDiag(S)); ga('ato3_shindan', { m: S.m }); },
  open0() { sfx.play('door'); start(P.setupCfg(U.set)); }, again() { const c = S.cfg; U.set = newSet(); U.wi = null; Object.assign(U.set, { row: rowOf(c.code), loc: c.loc, size: c.size, level: c.level, menu: c.menu, who: c.who, name: G.nm(S), step: 1 }); U.scr = 'setup'; S = null; hgKey = ''; draw(1); setupState(); scrollTo(0, 0); },
  tab(k) { U.tab = k; U.vend = null; if ($('#ov .dg')) shut(); draw('tab'); }, open(k) { if (U.tab !== 'promo' && k !== 'dev' || $('#ov .dg')) { U.tab = 'promo'; U.open = null; shut(); } U.open = U.open === k ? null : k; U.vend = null; U.redo = 0; draw(); }, redo() { U.redo = 1; draw(); },
  next() { month(1); }, skip(n) { month(+n); }, rush(b, e) { if (e.target.closest('.go')) return; const r = $('.rc.pr0'); if (r) { r.classList.remove('pr0'); clearTimeout(U.pr); } }, rcok() { shut(); hgKey = ''; if (S.over) return over(); draw(); roll(U.from, S.cash); events(); },
  pick(id, i) { if (!S.ev.some(e => e.id === id)) return events(); G.act(S, ['ev', id, +i]); save(); evCard(S.ev.find(e => e.id === id)); shopState(); $('.hd') && ($('.hd').innerHTML = wj(P.header(S))); }, ask(id) { G.act(S, ['ask', id]); evCard(S.ev.find(e => e.id === id)); }, evok() { events(); },
  ms(id, m) { m = +m; if (m === 3) { U.vend = U.vend === id ? null : id; return draw(); } U.vend = null; const p = S.pol.ms[id]; if (doAct(['ms', id, { mode: m, budget: p?.budget, redo: U.redo }]) && m === 1) say(id === 'hp' ? '夜なべして、ページを作った。' : `「${D.MEAS[id].s}」を始めた。`); U.redo = 0; draw(); },
  plan(id, i) { doAct(['ms', id, i === 'off' ? { mode: 0 } : { mode: 1, plan: +i }]); }, vend(id) { U.vend = U.vend === id ? null : id; draw(); }, talk(k) { doAct(['talk', k]); },
  hire3(id, sl) { const v = G.vendor(S, id, +sl), p = S.pol.ms[id]; U.vend = null; if (doAct(['ms', id, { mode: 3, v, budget: p?.budget, redo: U.redo }])) { sfx.play('stamp'); say(v.tr ? '「まかせてください！」長澤さんが、こぶしを上げた。' : `${v.name}と契約した。`); if (v.tr) { pulse('coin'); setTimeout(() => sfx.play('good'), 240); ga('ato3_trinias', { ms: id, m: S.m }); } } U.redo = 0; draw(); },
  word(k) { const w = S.pol.words, i = w.indexOf(k); if (i < 0 && w.length >= 3) return say('ねらえるのは3つまで。どれかを外してから。', 'r'); doAct(['words', i < 0 ? [...w, k] : w.filter(x => x !== k)]); }, pw(k) { U.w = k; draw(); $('.phone')?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }, ph(k) { U.ph = k; draw(); }, nocall() { doAct(['pol', 'nocall', S.pol.nocall ? 0 : 1]); },
  pol(k, v) { doAct(['pol', k, v === 'off' ? null : k === 'acct' ? +v : v]); }, step(k, d) { const o = S.pol, lim = { od: [0, 7], week: [1, 7], offer: [G.minNow(S), 3000] }[k]; doAct(['pol', k, cl(o[k] + +d, ...lim)]); },
  take(id) { if (doAct(['take', id])) { sfx.play('good'); say('今月から来てくれる。'); } }, raise(id, y) { if (doAct(['raise', id, +y])) say('「ありがとうございます！」'); }, fire(id) { const s = S.staff.find(s => s.id === id); if (U.fire !== id) { U.fire = id; return say(`${s.name}さんにやめてもらうなら、もう一度押す`, 'r'); } U.fire = null; doAct(['fire', id]); },
  eq(k) { if (doAct(['eq', k])) { sfx.play('stamp'); say(`${D.EQUIP[k].n}：すませた。`); } }, loan(k) { const m = G.loanMax(S, k), v = U.loan[k] == null ? m : Math.min(m, U.loan[k]); if (doAct(['loan', k, v])) { sfx.play('coin'); say(`${man(v)}が、通帳に入った。`); } U.loan[k] = null; draw(); hgKey = ''; notice(); },
  bz(from) { ov(BZ.VIEW); sfx.play('print'); ga('ato3_rank_open', { from }); const r = from === 'mine' && U.bz?.r; BZ.open(r || null, S?.over?.why === 'end'); }, bzgo(c, l) { shut(); U.set = newSet(); U.wi = null; Object.assign(U.set, { row: rowOf(c), step: 1 }); U.scr = 'setup'; S = null; hgKey = ''; if (D.LOCS[l]) A.set('loc', l); draw(1); setupState(); scrollTo(0, 0); towns(); ga('ato3_rank_go', { city: c }); },
  bznone() { const e = $('#bz_own'); if (e) e.value = ''; bzSend(); },
  last() { const x = lastEnd(); if (!x) return; S = x.S; U.wi = null; U.bz = x.r ? { r: x.r } : null; hgKey = ''; over(1); },
  share(how) { const ys = G.yearSales(S), u = 'https://shimulabo.com/ato3kagetsu/', t = `${P.short(S.mk.name)}（${S.mk.pref}）で「${G.nm(S)}」を開いたら、${S.over.why === 'end' ? `10年つづいて「${RANK.find(r => ys >= r[0])[1]}」になりました。10年目の売上 ${man(ys)}。` : `${ym(S.m)}でつぶれました。残った借金 ${man(debtOf(S))}。`}${BZ.shareLine(S, U.bz?.r)}\n#この店あと3ヶ月でつぶれます`; ga('share', { method: how, content_type: 'sim', item_id: 'tenpo-keiei' }); if (how === 'x') return void window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(t + '\n') + '&url=' + encodeURIComponent(u), '_blank', 'noopener'); navigator.clipboard?.writeText(t + '\n' + u).then(() => say('コピーしました'), () => say('コピーできませんでした', 'r')); },
};
document.addEventListener('click', e => { const b = e.target.closest('[data-a]'); if (U.busy) { hurry = 1; return; } const z = BZ.click(e); if (z) sfx.play(z); if (!b || b.disabled) return; const [k, ...v] = b.dataset.a.split('|'); if (!U.fast && /^(pick|evok|ask)$/.test(k) && performance.now() - U.lk < 280) return; if (!['snd', 'rush', 'next', 'skip', 'pick', 'evok'].includes(k)) sfx.play('tap'); A[k]?.(...(v.length ? v : [b, e])); });
document.addEventListener('input', e => { const t = e.target, s = U.set; if (t.id === 'q') { s.q = t.value.trim(); const L = s.q ? C.rows.filter(r => r[1].includes(s.q) || r[2].includes(s.q)).slice(0, 14) : []; $('#qr').innerHTML = s.q ? (L.length ? P.cityList(L, s.row, 0) : '<p class="le" style="padding:10px 0">見つかりません。ひらがなでも、さがせます。</p>') : ''; $$('.jp,.lg').forEach(x => x.hidden = !!s.q); return; }
  const [k, x] = (t.dataset.i || '').split('|'); if (k === 'loan') { s.loan = +t.value; $('#loanv').textContent = man(s.loan); const q = P.leftMoney(s); $('#opr').innerHTML = P.openReceipt(s, q); $('.left').innerHTML = P.leftBar(s); const g = $('.nx .go'); g.disabled = q.left < 0; g.textContent = q.left < 0 ? 'お金がたりません' : 'のれんを出す'; } else if (k === 'name') { s.name = t.value.trim().slice(0, G.NMAX); nameLive(s.name || s.autoName, s.mk, s.menu, s.nk ?? s.seed); clearTimeout(U.nt); U.nt = setTimeout(setupState, 420); } else if (k === 'rename') { U.rn = t.value.trim().slice(0, G.NMAX); const nm = G.nm(S); nameLive(U.rn || nm, S.mk, S.shop.menu, U.nk ?? S.seed); const g = $('.rnb .go'); if (g && !/変えられない|たりない/.test(g.textContent)) g.disabled = !U.rn || U.rn === nm; } else if (k === 'sprice') { s.price = +t.value; $('#spv').textContent = n0(s.price) + '円'; } else if (k === 'price') $('#pv').textContent = n0(t.value) + '円'; else if (k === 'bud') $('#bv').textContent = '月' + man(+t.value); else if (k === 'brw') { U.loan[x] = +t.value; $('#b_' + x).textContent = man(+t.value) + 'を借りる'; } });
document.addEventListener('change', e => { const [k, x] = (e.target.dataset.i || '').split('|'); if (k === 'price') doAct(['pol', 'price', +e.target.value]); else if (k === 'bud') { const p = S.pol.ms[x]; if (p) doAct(['ms', x, { mode: p.mode, v: p.v, budget: +e.target.value }]); } });
document.addEventListener('keydown', e => { if (e.isComposing || e.keyCode === 229) return; if (e.key === 'Escape' && $('.bzv')) shut(); if (e.key === 'Enter' && e.target.id === 'q') { const b = $('#qr button'); if (b) b.click(); } });
const tip = $('#tip'), showTip = e => { const g = e.target.closest?.('[data-tip]'); if (!g) { tip.hidden = true; return; } const [a, b] = g.dataset.tip.split('|'); tip.replaceChildren(Object.assign(document.createElement('b'), { textContent: b }), a); tip.hidden = false; const w = tip.offsetWidth; tip.style.left = Math.min(innerWidth - w - 8, Math.max(8, e.clientX - w / 2)) + 'px'; tip.style.top = Math.max(6, e.clientY - tip.offsetHeight - 14) + 'px'; };
document.addEventListener('pointermove', showTip); document.addEventListener('pointerdown', showTip);

/* ── はじまり ── */
const cities = async (n = 0) => { try { const r = await fetch('cities.json'); if (!r.ok) throw Error(r.status); return await r.json(); } catch (e) { if (n < 3) { await new Promise(r => setTimeout(r, 500 * 2 ** n)); return cities(n + 1); } const p = document.createElement('p'); p.innerHTML = '街の表を、読みこめませんでした。電波のよい所で、もう一度おためしください。<br><button class="go" onclick="location.reload()">もう一度、読みこむ</button>'; p.style.cssText = 'margin:0 0 16px;font-weight:700'; const h = document.querySelector('.dk h1'), l = document.querySelector('.dk .ld'); h ? h.after(p) : l ? l.replaceChildren(p) : document.body.prepend(p); throw e; } };
(async () => {
  C = await cities(); const q = Q.get('city'), ql = Q.get('loc');
  if (q && rowOf(q)) { U.set = newSet(); U.scr = 'setup'; Object.assign(U.set, { row: rowOf(q), step: 1 }); if (D.LOCS[ql]) A.set('loc', ql); towns(); try { history.replaceState(null, '', location.pathname); } catch (e) {} }
  draw(1);
  if (!Q.has('flat')) try { const { ShopView } = await import('./shop3d.js'); V = new ShopView($('#v3')); if (U.scr === 'title') setV({ loc: 'shotengai', urban: .5, month: 11, time: 'night', seats: 14, level: 1, sign: 1, name: 'ラーメン まだまだ', crowd: .12, staff: 0, owner: true, tired: .7, dirt: .3, flags: { open: true, aboard: true } }); else if (S) shopState(); else setupState(); U.lo = ''; look(); V.start?.(); } catch (e) { console.warn('3Dなし', e); }
  if (Q.has('t')) window.T = { U, G, D, P, A, draw, start, month, get S() { return S; }, set S(x) { S = x; }, C, over, receipt, events, rowOf, prefOf, get V() { return V; } };
})();
