// この商店街、あと3ヶ月でなくなります。特設ページの動き（シャッターを、ノックして回るページ）
// 数字は、出どころつきの調べと、ゲーム本体の計算だけ。
import { Shut } from './shut.js';
import { Nuno } from './nuno.js';
import { maku, ito } from './nuno-e.js';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], RT = document.documentElement, D = JSON.parse($('#dt').textContent), slow = !RT.classList.contains('go'), GAME = '../sims/shotengai-keiei/', WV = 'd941dff1';
const qs = new URLSearchParams(location.search), DEV = qs.has('t'), NO3D = slow || qs.has('flat') || (() => { try { const c = document.createElement('canvas'); return !(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return true; } })();
const cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, u) => a + (b - a) * u, sm = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, wait = ms => new Promise(r => setTimeout(r, ms)), nf = n => Math.round(n).toLocaleString('ja-JP');
const small = () => innerWidth < 900, tall = () => innerWidth <= innerHeight, ev = (n, p) => { try { gtag('event', n, p); } catch (e) { } }, Z = {}; if (DEV) window.Z = Z;
const seen = (el, f, o = {}) => { if (!el) return; const io = new IntersectionObserver(E => E.forEach(e => { if (o.every) f(e.isIntersecting); else if (e.isIntersecting) { io.disconnect(); f(true); } }), { rootMargin: o.m || '0px', threshold: o.t || 0 }); io.observe(el); };
const topOf = el => el.getBoundingClientRect().top + scrollY;

/* ── 音（はじめは出さない。押した時だけ） ── */
let snd = 0, SF = null; const sb = $('#snd'), play = (k, d) => { if (snd && SF) SF.play(k, d); };
sb.onclick = async () => { snd = !snd; sb.setAttribute('aria-pressed', !!snd); $('span', sb).textContent = snd ? '音を止める' : '音を出す'; if (snd) { try { SF ||= (await import(GAME + 'sfx.js')).sfx; if (!SF.on) SF.toggle(); else SF.play('bell'); } catch (e) { } } ev('sg3_sound', { on: snd ? 1 : 0 }); };
document.addEventListener('click', e => { const a = e.target.closest('a[data-p]'); if (a) ev('sg3_play', { from: a.dataset.p }); });

/* ── すっと送る（さわったら、すぐ止める） ── */
let GL = 0; const halt = () => { GL++; }; for (const n of ['wheel', 'touchstart', 'keydown', 'pointerdown']) addEventListener(n, halt, { passive: true });
function glide(y, ms = 1500) { const id = ++GL, a = scrollY, t0 = performance.now(); y = cl(y, 0, RT.scrollHeight - innerHeight); return new Promise(ok => { const f = t => { if (id !== GL) return ok(false); const u = cl((t - t0) / ms), e = u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; scrollTo(0, mix(a, y, e)); u < 1 ? requestAnimationFrame(f) : ok(true); }; requestAnimationFrame(f); }); }

/* ── ノックした店 ── */
const M = D.mise, K = new Set(); try { for (const i of (sessionStorage.sg3_n || '').split(',')) if (i !== '' && +i < 8) K.add(+i); } catch (e) { }
const cho = $('#cho'), CA = $$('#cho a'), kn = $('#kn'), OKU = [...$$('.oku')];
function lamps(now = -1) { CA.forEach((a, i) => { if (a.classList.contains('lit') !== K.has(i)) { a.classList.toggle('lit', K.has(i)); a.setAttribute('aria-label', `${i + 1}軒目 ${M[i].t}${K.has(i) ? '（返事をもらった）' : ''}`); } }); kn.textContent = K.size; for (const s of ['#k1', '#k2']) { const e = $(s); if (e) e.textContent = K.size; } try { sessionStorage.sg3_n = [...K].join(','); } catch (e) { } MS.forEach((m, i) => { if (K.has(i) && !m.kb.classList.contains('done')) { m.kb.classList.add('done'); $('span', m.kb).textContent = '返事を、もらいました'; m.kb.disabled = true; } }); if (now >= 0) Z.board?.(); }

/* ── 3Dの部品：近づいたら読みこむ。いっしょに持つのは2つまで。動くのは、見えている1つだけ ── */
const LIVE = []; let making = Promise.resolve();
const kz = (m, so, n) => { for (const k of [2, 3, 4]) m.v3.classList.toggle('k' + k, k === n && so.st !== 2); };   // 3Dが無い時は、場面ごとの止め絵を見せる
const yoko = () => small() && innerWidth > innerHeight * 1.2 && innerHeight <= 560;   // スマホを横にした時
const box = () => { const w = innerWidth, h = innerHeight; return yoko() ? { left: Math.round(w * .47), right: 10, top: 98, bottom: 8 } : small() ? { left: 0, right: 0, top: Math.round(h * .40), bottom: 8 } : { left: Math.round(w * .42), right: 92, top: 72, bottom: 18 }; };
class Solid {
  constructor(el, d) { this.el = el; this.d = d; this.v = null; this.st = 0; this.on = false; this.q = -1; if (NO3D) return; seen(el, v => { this.near = v; if (v) this.load(); }, { every: 1, m: '110% 0px' }); seen(el, v => { this.vis = v; this.sync(); }, { every: 1 }); document.addEventListener('visibilitychange', () => this.sync()); }
  load() { if (this.st) return; this.st = 1; making = making.then(async () => {
    if (!this.near) { this.st = 0; return; } const h = document.createElement('div'); h.className = 'vw'; this.el.append(h);
    for (let r = 0; r < 2; r++) try { const m = await import(this.d.url), v = new m[this.d.cls](h, await this.d.o?.() || undefined); if (v.ok === false) throw 0; v.safe?.(box()); this.d.init(v); v.start?.(); await v.ready; if (v.ok === false) throw 0; this.v = v; this.st = 2; h.classList.add('rdy'); LIVE.push(this); this.sync(); this.d.on?.(v, this); try { this.re?.(); } catch (e) { } while (LIVE.length > 2) { const o = LIVE.filter(x => x !== this && !x.vis).sort((a, b) => Math.abs(b.el.getBoundingClientRect().top) - Math.abs(a.el.getBoundingClientRect().top))[0]; if (!o) break; o.drop(); } return; } catch (e) { h.replaceChildren(); if (r) { this.st = 9; h.remove(); console.warn('3Dなし ' + this.d.url, e); } else await wait(400); }
  }).catch(() => { }); }
  drop() { const v = this.v; this.v = null; this.st = 0; LIVE.splice(LIVE.indexOf(this), 1); try { v.stop?.(); v.dispose?.(); } catch (e) { } $$('.vw', this.el).forEach(x => x.remove()); this.d.off?.(); }
  sync() { if (this.v) try { this.vis && this.open !== false && !document.hidden ? this.v.start() : this.v.stop(); } catch (e) { } }
  go(f) { try { return this.v ? f(this.v) : undefined; } catch (e) { console.warn(e); } }
}
const G3 = (f, cls, init, o = {}) => ({ url: GAME + f, cls, init, ...o });

/* ── 場面の文（スクロールの進み q で、入れかわる） ── */
class Steps { constructor(r, on) { this.s = $$('.st', r).map(e => ({ e, a: +e.dataset.a, b: +e.dataset.b, k: e.dataset.k || '' })); this.i = -1; this.on = on; }
  at(q) { let i = -1; if (q >= -.02) this.s.forEach((s, j) => { if (q >= s.a - .02 && i < j && (j === 0 || q >= s.a)) i = j; }); if (i === this.i) return; const p = this.i; this.i = i; this.s.forEach((s, j) => { s.e.classList.toggle('on', j === i); s.e.classList.toggle('past', j < i); }); this.on?.(i, this.s[i]?.k || '', i > p); } }

/* ── 会館（はじまり） ── */
const SE = [];
function hall() {
  const el = $('#kaikan'), so = new Solid($('.v3', el), G3('shukai3d.js', 'ShukaiView', v => { v.set(D.shukai); v.focus('all'); })); let up = 0;
  const isu = async () => { if (up) return; up = 1; play('isu'); await so.go(v => v.isu(2600)); }; const st = new Steps(el, (i, k, fw) => { so.go(v => v.focus(i === 1 ? 'isu' : i === 3 ? 'mae' : i === 4 ? 'mado' : 'all')); if (i === 2 && fw) isu(); if (i === 1 && !fw) up = 0; if (i === 3 && fw) play('zawa'); });
  $('#isu').onclick = async () => { const p = isu(); ev('sg3_isu'); await wait(1500); glide(topOf(el) + innerHeight * 4.1 * .47, 1300); await p; }; SE.push({ el, n: 4.1, f: q => st.at(q) }); so.re = () => { const i = st.i; if (i > 0) so.go(v => v.focus(i === 1 ? 'isu' : i === 3 ? 'mae' : i === 4 ? 'mado' : 'all')); }; Z.hall = so;
}

/* ── 8軒の店 ── */
const hen = $('#hen'), MS = $$('.mise').map((el, i) => ({ el, i, id: el.id, mae: $('.mae', el), pin: $('.pin', el), v3: $('.v3', el), ten: $('.ten', el), sh: $('.shut', el), ha: $('.hari', el), kb: $('.kn', el), n: parseFloat(getComputedStyle(el).getPropertyValue('--n')) || 1, lift: -1, peek: 0, pk: 0 }));
let S = null, sm0 = null;
const kon = (m, x, y, n) => { const k = document.createElement('i'); k.className = 'kon'; k.textContent = 'コン'; k.style.left = x + (n - 1) * (small() ? 74 : 104) + 'px'; k.style.top = y - 30 - n * (small() ? 22 : 30) + 'px'; k.style.rotate = [-12, 4, 14][n] + 'deg'; m.pin.append(k); setTimeout(() => k.remove(), 900); };
const HAN = (t, s) => { const c = [...t]; return `<svg class="han" viewBox="0 0 80 80" aria-hidden="true">${s === 'crayon' ? '<path d="M41 6C20 4 7 20 7 40c0 21 14 35 34 34 20-1 33-15 32-36C72 18 58 6 36 8" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round"/>' : '<circle cx="40" cy="40" r="36" fill="none" stroke="currentColor" stroke-width="4.500"/>'}${s === 'crayon' ? `<text x="40" y="48" style="font:400 21px var(--te)">${t}</text>` : c.length === 2 ? `<text x="40" y="36">${c[0]}</text><text x="40" y="65">${c[1]}</text>` : `<text x="40" y="49" style="font-size:20px">${t}</text>`}</svg>`; };
let HT = 0; function reply(i) { const m = M[i]; hen.innerHTML = `<img src="${GAME}img/${m.im}.webp" alt="" width="420" height="420"><div><small>${m.who}（${m.job}）</small><p>「${m.say}」</p>${m.note ? `<em>${m.note}</em>` : ''}${HAN(m.han, m.id === 'fuku' ? 'crayon' : '')}</div>`; hen.style.setProperty('--hc', m.c); hen.dataset.i = i; requestAnimationFrame(() => requestAnimationFrame(() => hen.classList.add('on'))); clearTimeout(HT); HT = setTimeout(() => hen.classList.remove('on'), 7600); }
async function knock(m, x, y) {
  const r = m.sh.getBoundingClientRect(), first = !K.has(m.i); if (x == null) { x = r.width * (small() ? .5 : .52); y = r.height * (small() ? .30 : .46); } if (m.busy) return; m.busy = 1; const id0 = ++GL;
  for (let n = 0; n < 3; n++) { S?.ok && S.el === m.sh && S.knock(x + (n - 1) * 16, y + (n % 2) * 10, .8 + n * .12); kon(m, x + r.left - m.pin.getBoundingClientRect().left, y, n); wake(); m.ha.classList.remove('fu'); void m.ha.offsetWidth; m.ha.classList.add('fu'); if (n === 0) play('kotsu'); await wait(240); }
  if (first) { K.add(m.i); ev('sg3_knock', { shop: m.id, n: K.size }); } await wait(420); m.peek = m.id === 'tokei' ? .10 : .065; wake(); play('up1'); await wait(340); if (GL !== id0 && m.lift > .5) { m.busy = 0; lamps(m.i); return; }
  if (first) { reply(m.i); play('stamp', .72); await wait(950); lamps(m.i); play('lamp'); await wait(m.id === 'tokei' ? 2300 : 2700); } else await wait(200);
  m.busy = 0; if (GL === id0 || GL === id0 + 1 && !K.moved) await glide(topOf(m.mae) + innerHeight * .97, 1700); m.peek = 0; wake();
}
MS.forEach(m => { m.kb.onclick = e => { e.stopPropagation(); knock(m); }; m.sh.onclick = e => { const r = m.sh.getBoundingClientRect(); knock(m, e.clientX - r.left, e.clientY - r.top); }; });

/* 店ごとの、場面 */
const T = {
  wake(m) {
    const u = D.uchi[24], so = new Solid(m.v3, G3('uchi3d.js', 'UchiView', v => { v.set({ ...u, cut: 0, time: 'yu' }); v.focus('all'); }, { off() { cut = 0; } })), wy = $('#wy'), B = $$('.chs .ch', m.el); let cut = 0, w = u.why;
    const TX = { ue: '2階に住んでいる。店を貸すと、台所を通らないと外へ出られない。', nimotsu: '40年ぶんの荷物が、天井まで。どこから手をつけていいか、分からない。', butsudan: '店の奥の部屋に、仏だんがある。知らない人が通るのは、いやだ。', ko: '店だった所が、子どもの部屋になっている。もう、家なのだ。', amamori: '雨の日は、バケツが3つ。貸す前に、直すお金がいる。', mukashi: '前に貸した人と、お金のことで、もめた。もう、こりごり。' };
    B.forEach(b => b.onclick = () => { w = b.dataset.w; B.forEach(x => x.setAttribute('aria-pressed', x === b)); wy.textContent = TX[w]; play('tap'); so.go(v => v.set({ ...u, why: w, cut: 1, time: 'yu' })); ev('sg3_wake', { k: w }); });
    const open = v => { if (cut) return; cut = 1; v.kiru(4200); }; so.d.on = v => { if (m.lift > .3) open(v); };
    return { so, lift: l => { if (l > .3) so.go(open); else if (l < .02 && cut) { cut = 0; so.go(v => v.set({ ...u, cut: 0, time: 'yu' })); } }, key: i => so.go(v => v.focus(i === 2 ? 'cha' : 'all')) };
  },
  ikutsu(m) {
    let C = null, MP = null, sel = null; const row = c => { const r = C.rows.find(x => x[0] === c); return r && { c: r[0], n: r[1], k: r[2], p: r[3], t: r[C.cols.indexOf('toori')] }; }, SM = '37201';
    const data = async () => { if (!C) { const [a, b] = await Promise.all([fetch(GAME + 'cities.json?v=1').then(r => r.json()), fetch('../ato3kagetsu/a/map.json').then(r => r.json())]); C = a; MP = b; const s = row(SM); $('#mcn').textContent = s.n; $('#mcv').textContent = nf(s.t); } return { cities: C, map: MP }; };
    if (!slow) seen(m.el, () => data().catch(() => { }), { m: '150% 0px' });
    const so = new Solid(m.v3, { url: './noboru.js', cls: 'Noboru', o: async () => ({ ...await data(), safe: box(), rm: false, city: SM }), init: v => { const s0 = v.safe.bind(v); v.safe = b => s0(small() && !yoko() ? { ...b, left: 8, right: 26 } : b); /* 沖縄の枠が、画面のふちに当たらないように */ v.safe(box()); v.set?.({ city: SM }); v.p = P(m.q); v.onpick = c => pick(c, 1); } }); const P = q => { const t = [[0, 0], [.13, .16], [.34, .42], [.50, .66], [.66, 1], [9, 1]]; let i = 0; q = Math.max(0, q || 0); while (q > t[i + 1][0]) i++; return mix(t[i][1], t[i + 1][1], (q - t[i][0]) / (t[i + 1][0] - t[i][0])); };
    const inp = $('#sgi'), ul = $('#sgl'), out = $('#sgr'), norm = s => s.trim().replace(/[\u30a1-\u30f6]/g, c => String.fromCharCode(c.charCodeAt(0) - 96)).replace(/\s/g, ''); let hits = [];
    const list = () => { const s = norm(inp.value); hits = !s || !C ? [] : C.rows.map(r => ({ r, z: r[1] === s ? 0 : r[1].startsWith(s) || r[2].startsWith(s) ? 1 : r[1].includes(s) || r[2].includes(s) ? 2 : 9 })).filter(x => x.z < 9).sort((a, b) => a.z - b.z || b.r[3] - a.r[3]).slice(0, 7).map(x => x.r); ul.innerHTML = hits.map(r => `<li><button type="button" data-c="${r[0]}">${r[1]}</button></li>`).join(''); };
    async function pick(c, by) { await data(); const r = row(c); if (!r) return; sel = c; inp.value = r.n; ul.innerHTML = ''; inp.blur(); play('coin'); ev('sg3_town', { by: by ? 'map' : 'search' }); out.innerHTML = r.t ? `<p>${r.n}の商店街は、<b>${nf(r.t)}</b>本。</p><p>人口${nf(r.p / r.t)}人に、1本。</p>` : `<p>${r.n}には、国の調べで「商店街」とされた通りが、ありません。</p><p>1本もない街は、${nf(C.rows.filter(x => !x[C.cols.indexOf('toori')]).length)}あります。</p>`; const b = document.createElement('button'); b.type = 'button'; b.className = 'bt w'; b.textContent = '日本へ、もどる'; b.onclick = () => { sel = null; out.replaceChildren(); inp.value = ''; so.go(v => v.modoru()); }; out.append(b); so.go(v => v.sagasu(c)); }
    if (inp) { inp.oninput = list; inp.onfocus = list; ul.onclick = e => { const b = e.target.closest('button'); if (b) pick(b.dataset.c); }; $('#sg').onsubmit = e => { e.preventDefault(); if (hits[0]) pick(hits[0][0]); }; }
    return { so, q: q => kz(m, so, q < .15 ? 0 : q < .36 ? 2 : q < .54 ? 3 : 4) || so.go(v => { if (sel && q < .8) { sel = null; out.replaceChildren(); inp.value = ''; v.modoru?.(); } if (!sel) { v.p = P(q); v.keshi?.(sm(.72, .84, q)); } }) };
  },
  fuku(m) {
    const so = new Solid(m.v3, { url: './fukubiki.js', cls: 'Fukubiki', o: () => ({ safe: box(), rm: false }), init: v => { v.onball = (t, n) => { dt.textContent = `${n}こめ：${N[t] || t}`; play('coin'); }; v.onkotsu = p => { if (p > .35) play('tick'); }; }, on: () => { s = 0; } }), dt = $('#dt1'), N = { tabe: '食べる店', kai: '服や家電の店', moyo: '食べ物・日用品の店', serv: '髪や洗たくの店', iryo: '病院や歯科', hoka: 'そのほかの店' }; let s = 0;
    const all = () => { if (s < 1) { s = 1; dt.textContent = ''; play('garagara'); so.go(v => v.zenbu()); } }, kara = () => { all(); if (s < 2) { s = 2; so.go(v => v.kara()); } };
    $('#mawasu').onclick = () => { if (s) { s = 0; so.go(v => v.moto()); } play('garagara'); so.go(v => v.mawasu()); ev('sg3_fuku'); }; $('#zenbu').onclick = () => glide(topOf(m.mae) + innerHeight * (.95 + m.n * .42), 900);
    return { so, key: (i, k, fw) => { kz(m, so, i > 0 ? i + 1 : 0); if (i === 1) all(); else if (i === 2) kara(); else if (i <= 0 && s && !fw) { s = 0; dt.textContent = ''; so.go(v => v.moto()); } } };
  },
  saifu(m) {
    const so = new Solid(m.v3, G3('machi3d.js', 'MachiView', v => { const g0 = v.goal.bind(v); v.goal = () => { const g = g0(), f = v.fx.dof; if (f && v.fo === 'all') { const k = Math.max(1, v.cam.position.length() / 92); v.fx.dof = f.map(x => x * k); } return g; }; /* 遠くから見る時も、模型にピントを合わせる（スマホ） */ v.set(D.machi0); v.focus('all'); })), b = $('#nagare'); let go = 0; const run = async () => { if (go) return; go = 1; b.disabled = true; play('coin'); play('coin', .5); play('coin', 1.1); await so.go(v => v.nagare({ ms: 5200 })); go = 0; b.disabled = false; }; b.onclick = run; let did = 0; const first = () => { if (!did && so.v) { did = 1; run(); } }; so.d.on = () => { if (m.lift > .5) first(); };
    return { so, lift: l => { if (l > .5) first(); else if (l < .02) did = 0; }, key: i => so.go(v => { v.focus(i === 1 ? 'tori' : 'all'); if (i === 2) v.pulse?.('open', 'tori'); }) };
  },
  yane(m) {
    const so = new Solid(m.v3, G3('tori3d.js', 'ToriView', v => { v.set(D.tori0); v.focus('roof'); }, { off() { y = ''; } })), B = $$('.chs .ch', m.el), yk = $('#yk'); let y = '', busy = 0; const N = { fix: ['直すと', 'しずくは、もう落ちない。通帳は、空に近い。'], none: ['外すと', '青い空が見えた。雨の日は、かさがいる。'], half: ['短くすると', '入口のほうだけ、屋根を残す。'] };
    B.forEach(b => b.onclick = async () => { if (busy) return; busy = 1; y = b.dataset.y; B.forEach(x => x.setAttribute('aria-pressed', x === b)); const r = D.roof[y]; yk.innerHTML = `${N[y][0]}、<b>${nf(r.y)}万円</b>。組合が出すのは${nf(r.own)}万円。<br>${N[y][1]}`; play(y === 'none' ? 'off' : 'open'); ev('sg3_yane', { k: y }); await so.go(v => v.yane(y === 'half' ? 'half1' : y, 3200)); if (y) so.v?.focus('roof'); busy = 0; });
    return { so, key: (i, k, fw) => kz(m, so, i === 1 ? 2 : 0) || so.go(v => { v.focus(i === 0 ? 'roof' : i === 1 ? 'ue' : 'all'); if (i < 2 && y) { y = ''; B.forEach(x => x.removeAttribute('aria-pressed')); yk.textContent = '押すと、通りの屋根が変わります。'; v.set(D.tori0); } }) };
  },
  tokei(m) {
    const base = { ...D.tokei0, ch: 6 }, so = new Solid(m.v3, G3('tokei3d.js', 'TokeiView', v => { v.set({ ...base, scene: 'mise' }); v.focus('all'); })), b = $('#neji'); let go = 0, bid = 0;
    const hasi = i => { const c = m.v3.classList, w = i > 0 ? 'tokei' : 'mise', id = ++bid, t0 = performance.now(), ok = () => !so.v || so.v.meta?.lt === w; c.toggle('k2', i > 0); if (ok()) { c.remove('tame'); return; } c.add('tame'); const chk = () => { if (id !== bid) return; if (ok() || performance.now() - t0 > 15e3) setTimeout(() => { if (id === bid) c.remove('tame'); }, 420); else setTimeout(chk, 120); }; chk(); };   // 場面の用意ができるまで、止め絵を見せる
    b.onclick = async () => { if (go) return; go = 1; play('nezi'); play('nezi', .8); ev('sg3_neji'); await so.go(v => v.maku(3200)); go = 0; };
    return { so, key: i => { so.go(v => { v.set({ ...base, scene: i <= 0 ? 'mise' : 'tokei' }); v.focus(i <= 0 ? 'all' : 'tokei'); }); hasi(i); } };
  },
  nuno: tan, kairan: () => ({}),
};

/* ── 反物：40本の糸が、10年ぶん ── */
function tan(m) {
  const L = [['nani', 'だれも、動かない', 3], ['kane', 'お金だけ、つづける', 75], ['ken', '1軒ずつ、訪ねる', 120]], w = document.createElement('div'); w.className = 'vw rdy nw'; m.v3.append(w); const lb = L.map(([k, t]) => { const e = document.createElement('p'); e.className = 'nl'; e.innerHTML = t.replace(/^(.+?、)(.+)$/, '<i>$1</i><i>$2</i>') + '<b></b>'; m.v3.append(e); return e; }), tip = document.createElement('p'); tip.className = 'nt'; m.v3.append(tip);
  let N = null, P = [], q = 0, cm = 0, ppm = 5, off = 0, on = 0, raf = 0, hv = null; const lay = () => { const W = innerWidth, H = innerHeight, s = small(), yo = yoko(), x0 = yo ? W * .48 : s ? 12 : W * .415, x1 = W - (s ? 12 : 88), top = yo ? 184 : s ? Math.round(H * .42) + 60 : 152, c = (x1 - x0) / 3, cw = c * (s ? .86 : .84); return { W, H, s, top, x: [0, 1, 2].map(i => x0 + c * i + (c - cw) / 2), cw, h: H - top }; };
  const time = q => q < .2 ? mix(0, 9, sm(0, .16, q)) : q < .46 ? mix(9, 80, cl((q - .2) / .24)) : mix(80, 120, cl((q - .46) / .34));
  function frame(t) {
    raf = 0; if (!on) return; const l = lay(), tm = time(q), z = sm(.84, .95, q); cm += (tm - cm) * .16; if (Math.abs(tm - cm) < .02) cm = tm; const near = l.h * .72 / mix(7, 30, sm(.13, .30, q)), far = l.h * .84 / 120; ppm = mix(near, far, z); const want = Math.max(0, cm * ppm - l.h * .66) * (1 - z); off += (want - off) * .3; w.style.top = l.top + 'px'; w.style.height = l.h + 'px';
    if (N?.ok) { L.forEach(([k, , n], i) => { const p = P[i]; p.rect = [l.x[i], -off, l.cw, 120 * ppm]; p.un = Math.min(cm, n + (n < 120 ? 4.5 : 0)) * ppm; if (n < 120 && cm > n) p.rect[3] = (n + 4.8) * ppm; p.tall = 120 * ppm; }); N.draw(t / 1000); }
    lb.forEach((e, i) => { const n = L[i][2], d = cm >= n; e.style.left = l.x[i] + l.cw / 2 + 'px'; e.style.top = l.top - (l.s ? 78 : 74) + 'px'; e.style.translate = '-50% 0'; e.style.width = l.cw * 1.16 + 'px'; e.classList.toggle('on', m.lift > .6); const x = i === 2 ? (cm >= 119.5 ? '10年' : `${Math.floor(cm / 12) + 1}年め`) : d ? (n === 3 ? '3か月' : '6年3か月') : cm < 12 ? '1年め' : `${Math.floor(cm / 12) + 1}年め`, b = $('b', e); if (b.textContent !== x) b.textContent = x; });
    m.v3.style.setProperty('--rod', l.top - 13 + 'px'); const r = D.lane.ken, i = Math.min(r.open.length - 1, Math.round(cm)); $('#ny').textContent = cm >= 119.5 ? '10年' : `${Math.floor(cm / 12) + 1}年め`; $('#no').textContent = r.open[i]; $('#nw').textContent = nf(r.walk[i]); raf = requestAnimationFrame(frame);
  }
  const kick = () => { if (on && !raf) raf = requestAnimationFrame(frame); };
  if (!NO3D) { seen(m.v3, () => { N = new Nuno(w, { dpr: small() ? 2 : 1.5 }); if (N.ok) P = L.map(([k, , n], i) => N.add({ mode: 1, tex: ito(D.lane[k].rows), rect: [0, 0, 100, 1000], amp: 6, k: 7, cut: n < 120 ? n : 0, sway: 5, ph: i * 2.1, un: 0 })); m.v3.classList.add('nr'); kick(); }, { m: '60% 0px' }); seen(m.v3, v => { on = v; kick(); }, { every: 1 }); }
  const at = e => { const l = lay(), r = w.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; let f = 0; L.forEach(([k, , n], i) => { const u = (x - l.x[i]) / l.cw, mo = (y + off) / ppm; if (u >= 0 && u < 1 && mo >= 0 && mo < Math.min(cm, n)) { const id = Math.floor(u * 40), a = D.lane[k], c = a.rows[Math.min(a.rows.length - 1, Math.floor(mo))][id], o = D.hajime.lots[id], nw = a.neo.filter(z => z[0] === id && z[3] <= mo).pop(), nm = nw && c !== '0' ? nw[2] : o[2]; f = 1; P.forEach((p, j) => p.hi = j === i ? id : -1); tip.innerHTML = `${Math.floor(mo / 12) + 1}年め　<b>${nm}</b>　${c === '0' ? '閉まっている' : c === 'a' ? '「貸してもいい」' : c === 'b' ? '工事中' : c === '.' ? '店は、もう無い' : '開いている'}`; tip.classList.add('on'); const tw = tip.offsetWidth; tip.style.left = cl(e.clientX - tw / 2, 8, innerWidth - tw - 8) + 'px'; tip.style.top = l.top + y - 58 + 'px'; } }); if (!f) { P.forEach(p => p.hi = -1); tip.classList.remove('on'); } };
  w.addEventListener('pointermove', at); w.addEventListener('pointerdown', at); w.addEventListener('pointerleave', () => { P.forEach(p => p.hi = -1); tip.classList.remove('on'); }); Z.tan = { get N() { return N; }, get P() { return P; }, get cm() { return cm; } };
  return { q: v => { q = v; kick(); } };
}

/* ── 総会の夜 ── */
function vote() {
  const el = $('#sokai'), vy = $('#vy'), kt = $('#kt'), kp = $('#kp'), nk = $('#noko'), so = new Solid($('.v3', el), G3('shukai3d.js', 'ShukaiView', v => { v.set({ ...D.shukai, month: 6 }); v.focus('mae'); })); let run = 0, last = -1;
  const V = () => D.vote[K.size], first = () => MS.find(m => !K.has(m.i)), raise = async () => { const v = V(), id = ++run; last = K.size; let n = 0; vy.textContent = 0; const add = () => { if (id !== run) return; n = Math.min(v.yes, n + 1); vy.textContent = n; play('te'); }; so.go(x => { x.set({ ...D.shukai, month: 6 }); x.focus('all'); }); if (so.v) await so.go(x => x.raise({ yes: v.yesId, late: v.late, ms: 5200, on: add })); else for (let i = 0; i < v.yes; i++) { await wait(5000 / v.yes); add(); } if (id === run) vy.textContent = v.yes; };
  const show = () => { const v = V(), ok = !v.pass; el.classList.toggle('ng', !ok); vy.textContent = v.yes; run++; kt.innerHTML = ok ? '<span>この通りは、</span><span>つづきます。</span>' : '<span>解散が、</span><span>決まりました。</span>'; kp.innerHTML = ok ? `賛成は<b>${v.yes}人</b>。解散に、${v.need - v.yes}人たりませんでした。<br>あなたがノックした${K.size}軒が、夜の会館に、来ていました。` : `賛成は<b>${v.yes}人</b>。街灯が、いっせいに消えます。<br>${K.size ? `ノックしたのは、${K.size}軒。` : '1軒も、ノックしていません。'}まだ、間に合います。`; play(ok ? 'good' : 'off'); so.go(x => { if (ok) { play('clap', .8); x.hakushu?.(3200); } x.focus(ok ? 'all' : 'mado'); }); $('#owari').classList.toggle('ng', !ok); Z.end?.(ok); ev('sg3_vote', { n: K.size, ok: ok ? 1 : 0 }); };
  const st = new Steps(el, (i, k, fw) => { if (i <= 0) { const n = 8 - K.size; $('#nokot').textContent = n ? `ノックしていない店が、あと${n}軒。` : '8軒、ぜんぶ回りました。'; $('#mawaru').hidden = !n; run++; vy.textContent = 0; so.go(v => { v.lower?.(); v.focus('mae'); }); el.classList.remove('ng'); } if (i === 1) raise(); if (i === 2) show(); });
  const back = () => { const m = first(); if (m) { halt(); scrollTo(0, topOf(m.mae) + 2); } }; $('#mawaru').onclick = back; $('#mou').onclick = back; SE.push({ el, n: 3.1, f: q => st.at(q) }); so.re = () => { if (st.i === 1) raise(); else if (st.i === 2) so.go(x => x.focus(V().pass ? 'mado' : 'all')); }; Z.sokai = so;
}

/* ── さいごの映像・回覧板 ── */
function last() {
  document.addEventListener('click', e => { const a = e.target.closest('.src a[href^="#d-"]'), t = a && document.getElementById(a.hash.slice(1)), d = t && t.closest('details'); if (d) d.open = true; });
  const v = $('#owv video'), bx = $('#kbn'), owl = $('#owl'), owt = owl.textContent; Z.end = ok => { owl.textContent = ok ? owt : `もし、${D.vote.findIndex(x => !x.pass)}軒、ノックしていたら。`; }; if (v && !slow) { const src = () => { const s = tall() ? 'sp' : 'pc'; if (v.dataset.s === s) return; v.dataset.s = s; v.poster = v.dataset[s + 'p']; v.replaceChildren(...[['av1', 'video/mp4; codecs="av01.0.08M.08"'], ['', 'video/mp4']].map(([c, t]) => { const e = document.createElement('source'); e.src = v.dataset[s + c]; e.type = t; return e; })); v.load(); }; seen(v, src, { m: '120% 0px' }); seen(v, x => { if (x) { src(); v.play().then(() => { v.style.opacity = 1; }).catch(e => { if (e.name === 'NotAllowedError') v.style.opacity = 0; }); play('up'); play('up', .7); } else v.pause(); }, { every: 1, t: .6 }); }
  const draw = async () => {
    const x = bx.getContext('2d'), W = 1200, HH = 1500, KA = '"Kaisei Tokumin","Zen Kaku Gothic New",serif', GO = '"Zen Kaku Gothic New",sans-serif', TE = '"Yusei Magic","Zen Kaku Gothic New",cursive'; const v = D.vote[K.size], ok = !v.pass, fit = (t, w, s, f, y) => { x.font = `${w} ${s}px ${f}`; const l = x.measureText(t).width; if (l > 984) x.font = `${w} ${s * 984 / l}px ${f}`; x.fillText(t, 600, y); }; try { await Promise.all([document.fonts.load('800 60px "Kaisei Tokumin"', '回覧板このハンコは軒、つづきます。解散が決まりました賛成人' + M.map(m => m.t + m.sub + m.han).join('')), document.fonts.load('400 40px "Yusei Magic"', 'まだけんた'), document.fonts.load('700 30px "Zen Kaku Gothic New"', M.map(m => m.who + m.job).join(''))]); } catch (e) { }
    x.fillStyle = '#c9a06a'; x.fillRect(0, 0, W, HH); for (let i = 0; i < 90; i++) { x.fillStyle = `rgba(90,50,20,${.03 + .05 * ((i * 37) % 7) / 7})`; x.fillRect(0, (i * 131) % HH, W, 2 + (i * 7) % 9); } x.fillStyle = '#fbf5e6'; x.fillRect(50, 130, 1100, 1320); x.fillStyle = '#d5d9dc'; x.fillRect(400, 50, 400, 96); x.fillStyle = '#8f979d'; x.fillRect(400, 122, 400, 24); x.beginPath(); x.arc(600, 60, 40, 0, 7); x.fill();
    x.fillStyle = '#d8432b'; x.font = `800 104px ${KA}`; x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.fillText('回　覧　板', 600, 268); x.fillRect(110, 300, 980, 8); x.fillRect(110, 314, 980, 3);
    M.forEach((m, i) => { const cx = 110 + (i % 4) * 245, cy = 350 + (i >> 2) * 330, w = 245, h = 330, d = K.has(i); x.strokeStyle = '#1f2328'; x.lineWidth = 3; x.strokeRect(cx, cy, w, h); x.fillStyle = m.c; x.fillRect(cx + 2, cy + 2, w - 4, 66); x.fillStyle = m.ink; x.font = `800 38px ${KA}`; x.fillText(m.t, cx + w / 2, cy + 49); x.fillStyle = '#1f2328'; x.font = `700 40px ${GO}`; x.fillText(m.who, cx + w / 2, cy + 116);
      if (d) { x.save(); x.translate(cx + w / 2, cy + 224); x.rotate([-.12, .08, -.05, .14, -.09, .05, .11, -.13][i]); x.strokeStyle = x.fillStyle = '#cf2f1c'; x.lineWidth = 9; x.beginPath(); x.arc(0, 0, 78, i === 2 ? .3 : 0, i === 2 ? 6.4 : 7); x.stroke(); if (i === 2) { x.font = `400 46px ${TE}`; x.fillText('けんた', 0, 16); } else { x.font = `800 58px ${KA}`; const c = [...m.han]; x.fillText(c[0], 0, -8); x.fillText(c[1], 0, 54); } x.restore(); } else { x.fillStyle = '#8f8468'; x.font = `400 46px ${TE}`; x.fillText('まだ', cx + w / 2, cy + 240); } });
    x.fillStyle = '#1f2328'; x.font = `800 58px ${KA}`; x.fillText(ok ? 'この通りは、つづきます。' : '総会で、解散が決まりました。', 600, 1100); fit(`ノックした店 ${K.size}軒　解散に賛成 ${v.yes}人（${v.need}人で解散）`, 700, 42, GO, 1172); x.fillStyle = '#d8432b'; x.fillRect(110, 1220, 980, 5); x.fillStyle = '#1f2328'; x.font = `800 50px ${KA}`; x.fillText('この商店街、あと3ヶ月でなくなります。', 600, 1310); fit('shimulabo.com/shotengai3kagetsu　無料・登録なし', 700, 40, GO, 1386); bx.setAttribute('aria-label', `回覧板。ハンコは${K.size}こ。`);
  };
  let dq = 0; Z.board = () => { clearTimeout(dq); dq = setTimeout(draw, 300); }; seen(bx, draw, { m: '80% 0px' });
  const say = (b, t) => { const o = b.dataset.o ||= b.textContent; b.textContent = t; setTimeout(() => b.textContent = o, 2400); };
  $('#kbs').onclick = async e => { await draw(); bx.toBlob(b => { const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'kairanban.png'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); say(e.target, '保存しました'); }, 'image/png'); ev('sg3_save', { n: K.size }); };
  $('#kbo').onclick = async e => { const b = e.currentTarget, v = D.vote[K.size], url = 'https://shimulabo.com/shotengai3kagetsu/', text = `シャッターを${K.size}軒ノックして、解散の賛成は${v.yes}人。${v.pass ? '商店街は、なくなりました。' : '商店街は、のこりました。'}\n「この商店街、あと3ヶ月でなくなります。」`; ev('sg3_share', { n: K.size }); try { if (navigator.share) return await navigator.share({ title: 'この商店街、あと3ヶ月でなくなります。', text, url }); } catch (x) { if (x.name === 'AbortError') return; } try { await navigator.clipboard.writeText(text + '\n' + url); say(b, 'コピーしました'); } catch (x) { say(b, 'コピーできません'); } };
}

/* ── 題名：1978年から歩く ── */
const F = { md: '', fr: [], n: 0, u: 0, cur: -1, key: '' }, cv = $('#cv'), fm = $('#top'), stg = $('#stg'), NF = { pc: 168, sp: 112 };
const loadF = async () => { const k = tall() && NF.sp ? 'sp' : 'pc'; if (k === F.md) return; F.md = k; const fr = F.fr = [], n = F.n = NF[k], L = [], has = {}; F.key = ''; for (const s of [24, 12, 6, 3, 2, 1]) for (let i = 0; i < n; i += s) if (!has[i]) { has[i] = 1; L.push(i); } let p = 0; const go = async () => { while (p < L.length && fr === F.fr) { const i = L[p++], im = new Image(); im.decoding = 'async'; im.src = `w/${k}-${String(i).padStart(3, '0')}.webp?v=${WV}`; try { await im.decode(); fr[i] = im; F.key = ''; live(); } catch (e) { } } }; await Promise.all(Array.from({ length: 4 }, go)); };
const nearF = i => { for (let d = 0; d < F.n; d++) { if (F.fr[i - d]) return i - d; if (F.fr[i + d]) return i + d; } return -1; };
function pic(u) { const i = Math.round(cl((u - .12) / 4.86) * (F.n - 1)), key = i + '|' + cv.width; if (key === F.key || !F.n) return; const a = nearF(i); if (a < 0) return; F.key = key; const g = cv.getContext('2d'), w = cv.width, h = cv.height, dr = (im, al) => { const k = Math.max(w / im.naturalWidth, h / im.naturalHeight), p = im.naturalWidth * k, q = im.naturalHeight * k; g.globalAlpha = al; g.drawImage(im, (w - p) / 2, (h - q) / 2, p, q); }; g.imageSmoothingQuality = 'high'; dr(F.fr[a], 1); }
let nn = null, mp = null; function banner() { if (NO3D || nn) return; nn = new Nuno($('#mk'), { dpr: 1.5 }); if (!nn.ok) return; document.fonts.load('800 90px "Kaisei Tokumin"', 'この商店街、あと3ヶ月でなくなります。').then(() => { const r = mkRect(0); mp = nn.add({ mode: 0, tex: maku(r[2], r[3], small() || tall()), rect: r, amp: 16, k: 9, sp: 1.15, sag: r[3] * .05, bow: 10, glow: .05 }); mp.k0 = [innerWidth, innerHeight].join(); RT.classList.add('nuno-ok'); live(); }).catch(() => { }); }
function mkRect(u) { const W = stg.clientWidth, H = stg.clientHeight, t = small() || tall(), w = t ? Math.min(W * .92, H * .62) : Math.min(W * .80, H * 1.62, 1500), h = t ? w * .60 : w * .218, z = Math.exp(u * 1.9), vy = H * .52, cy = H * (t ? .235 : .255); return [W / 2 - w * z / 2, vy + (cy - vy) * z - h * z / 2, w * z, h * z]; }
const KN = $$('.kan').map(e => ({ e, u: +e.dataset.u, s: +e.dataset.s })), hd = $('#hd'), bar = $('#bar'), isu1 = $('#isu1'), ttl = $('.ttl');
function top(u, t) {
  const W = stg.clientWidth, H = stg.clientHeight; if (cv.width !== Math.round(W * Math.min(1.25, devicePixelRatio || 1)) || cv.height !== Math.round(H * Math.min(1.25, devicePixelRatio || 1))) { cv.width = Math.round(W * Math.min(1.25, devicePixelRatio || 1)); cv.height = Math.round(H * Math.min(1.25, devicePixelRatio || 1)); F.key = ''; }
  pic(u); cv.style.opacity = F.fr.some(Boolean) ? 1 : 0;
  if (mp) { if (u < .85) { mp.rect = mkRect(u); mp.op = 1 - sm(.55, .8, u); mp.amp = 16 + 40 * u; nn.cv.style.visibility = 'visible'; nn.draw(t / 1000); } else nn.cv.style.visibility = 'hidden'; }
  else if (!slow) { ttl.style.opacity = 1 - sm(.5, .8, u); ttl.style.visibility = u > .82 ? 'hidden' : 'visible'; ttl.style.transform = u > .002 ? `scale(${Math.exp(Math.min(u, .85) * 1.9).toFixed(3)})` : ''; }
  const cx = W / 2, cy = H * .50, sx = W * (small() ? .105 : .092), sy = H * .052; for (const k of KN) { const d = k.u - u; if (d > .86 || d < -.16) { if (k.o) { k.o = 0; k.e.style.opacity = 0; } continue; } const z = .075 * Math.pow(22, (d + .16) / 1.02), sc = Math.min(1.7, .30 / z) * (small() ? .92 : 1), x = cx + k.s * sx / z, y = cy - sy / z; k.o = 1; k.e.style.opacity = sm(.86, .70, d) * sm(-.16, -.06, d); k.e.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) scale(${sc.toFixed(3)}) rotateY(${(-k.s * 14).toFixed(1)}deg)`; }
  hd.style.opacity = 1 - sm(.12, .42, u); hd.style.visibility = u > .44 ? 'hidden' : 'visible'; isu1.classList.toggle('on', u > 4.86 && u < 5.6); stg.style.setProperty('--mo', sm(5.15, 5.42, u).toFixed(3));
}

/* ── シャッターの上げ下げ ── */
const slat = h => Math.max(24, Math.min(38, h / 25));
function shop(m, y, H) {
  const s = (y / H), raw = cl((s - .10) / .82), l0 = raw < .5 ? 2 * raw * raw : 1 - Math.pow(-2 * raw + 2, 2) / 2; m.pk += (m.peek - m.pk) * .2; if (Math.abs(m.pk - m.peek) > .002) wake(); else m.pk = m.peek; const l = Math.max(l0, m.pk), q = (s - .95) / m.n; m.q = q; const hh = m.sh.clientHeight || H * .955;
  if (l !== m.lift) { const o = m.lift; m.lift = l; const up = l * (hh + 3 * slat(hh)); m.ten.style.setProperty('--up', -up.toFixed(1) + 'px'); const e = sm(.80, 1, l); m.ten.style.setProperty('--out', e.toFixed(3)); m.ten.classList.toggle('off', l >= .999); if (m.so) { const op = l > .015 || m.so.st === 1; if (m.so.open !== op) { m.so.open = op; m.so.sync(); } } if (o >= 0 && o < .25 && l >= .25 && !m.busy) play('up'); m.t?.lift?.(l); if (l > .42 && +hen.dataset.i === m.i) hen.classList.remove('on'); }
  m.st.at(l > .72 ? Math.max(0, q) : -1); m.t?.q?.(cl(q));
}
let W8 = 0, lq = 0; const wake = () => { W8 = performance.now() + 900; live(); }, live = () => { if (!lq) lq = requestAnimationFrame(frame); };
function mountS(m) { if (!S?.ok || S.el === m.sh) return; if (sm0) sm0.el.classList.remove('gl'); sm0 = m; const d = M[m.i]; S.mount(m.sh, { c: d.c, ink: d.ink, t: d.t, sub: d.sub, seed: m.i + 1, warm: d.warm }); m.el.classList.add('gl'); }
function frame(t) {
  lq = 0; const H = innerHeight, fr = fm.getBoundingClientRect(); let more = performance.now() < W8;
  if (fr.bottom > 0) { const u = cl(-fr.top / stg.clientHeight, 0, 6); F.u += (u - F.u) * .22; if (Math.abs(u - F.u) < .0008) F.u = u; else more = 1; top(F.u, t); if (F.u < .85 && mp) more = 1; }
  bar.classList.toggle('on', scrollY > H * .55);
  for (const s of SE) { const r = s.el.getBoundingClientRect(), h = $('.pin', s.el).offsetHeight; if (r.top < h && r.bottom > 0) s.f((-r.top / h) / s.n); else if (r.top >= h) s.f(-1); }
  let cur = -1; for (const m of MS) { const r = m.mae.getBoundingClientRect(), a = m.el.getBoundingClientRect(), h = m.pin.offsetHeight; if (a.top < H * .5 && a.bottom > H * .5) cur = m.i; if (r.top < h && r.bottom > 0) { shop(m, -r.top, h); if (m.lift < .999 && r.top < h) { mountS(m); if (S?.ok && S.el === m.sh) { if (S.lift !== m.lift || S.dirty || S.busy()) { S.lift = m.lift; S.draw(); } if (S.busy()) more = 1; } } } else if (r.top >= h && m.lift > 0) shop(m, 0, h); }
  const k0 = $('#kaikan').getBoundingClientRect(), k9 = $('#owari').getBoundingClientRect(); cho.classList.toggle('on', k0.top < -k0.height * .72 && k9.top > H * .6); cho.classList.toggle('yo', OKU.some(o => { const r = o.getBoundingClientRect(); return r.top < 100 && r.bottom > 50; })); CA.forEach((a, i) => a.classList.toggle('cur', i === cur)); if (hen.classList.contains('on') && cur >= 0 && cur !== +hen.dataset.i) hen.classList.remove('on');
  if (more) live();
}

/* ── はじまり ── */
if (!slow) {
  S = NO3D ? null : new Shut(); MS.forEach(m => { m.t = T[m.id]?.(m) || {}; m.so = m.t.so; m.st = new Steps(m.el, (i, k, fw) => { if (i >= 0) m.t.key?.(i, k, fw); }); if (m.so) m.so.re = () => { const i = m.st.i; if (i > 0) m.t.key?.(i, m.st.s[i].k, 1); if (m.q > 0) m.t.q?.(cl(m.q)); }; }); hall(); vote(); last(); lamps(); loadF(); banner();
  CA.forEach((a, i) => a.onclick = e => { e.preventDefault(); halt(); scrollTo(0, topOf(MS[i].mae) + 2); MS[i].kb.focus({ preventScroll: true }); });
  addEventListener('scroll', live, { passive: true }); let rw = innerWidth; addEventListener('resize', () => { F.key = ''; if (S) { S.dirty = 1; } loadF(); if (mp && Math.abs(innerWidth - rw) > 2) { rw = innerWidth; const r = mkRect(0); nn.paint(mp, maku(r[2], r[3], small() || tall())); mp.sag = r[3] * .05; } for (const m of MS) m.so?.go(v => v.safe?.(box())); Z.hall?.go(v => v.safe?.(box())); Z.sokai?.go(v => v.safe?.(box())); live(); });
  const gs = M.map(m => m.t + m.sub).join(''); document.fonts.load('800 90px "Kaisei Tokumin"', gs).then(() => { if (S) { S.key = ''; S.dirty = 1; live(); } }).catch(() => { }); live();
} else { last(); }
/* 下から出てくる物・雨 */
$$('.rv').forEach(e => seen(e, () => e.classList.add('in'), { m: '0px 0px -12% 0px' }));
{ const c = $('.ksg canvas'); if (c && !slow) { let on = 0, q = 0; const g = c.getContext('2d'), R = Array.from({ length: 90 }, () => [Math.random(), Math.random(), .5 + Math.random()]); const f = () => { q = 0; if (!on) return; const w = c.clientWidth, h = c.clientHeight; if (c.width !== w) c.width = w; if (c.height !== h) c.height = h; g.clearRect(0, 0, w, h); g.strokeStyle = 'rgba(215,232,245,.42)'; g.lineWidth = 1.4; g.beginPath(); for (const r of R) { r[1] += .012 * r[2]; if (r[1] > 1.05) { r[1] = -.05; r[0] = Math.random(); } const x = r[0] * w, y = r[1] * h; g.moveTo(x, y); g.lineTo(x - 2, y + 13 * r[2]); } g.stroke(); q = requestAnimationFrame(f); }; seen(c, v => { on = v; if (v && !q) q = requestAnimationFrame(f); }, { every: 1 }); } }
Object.assign(Z, { fr: (k, f) => { const s = SE.find(x => x.el.id === k), m = MS.find(x => x.id === k); halt(); scrollTo(0, m ? topOf(m.mae) + innerHeight * (.95 + m.n * f) : topOf(s.el) + innerHeight * s.n * f); return Math.round(scrollY); }, at: (q, k = 0) => { halt(); scrollTo(0, topOf($(q)) + innerHeight * k); return Math.round(scrollY); }, K, MS, SE, F, get S() { return S; }, D, knock, lamps, glide, LIVE, get nn() { return nn; }, get mp() { return mp; } });
