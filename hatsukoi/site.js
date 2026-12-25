// 「初恋は実らない、らしい。」特設サイト
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], D = JSON.parse($('#dt').textContent), C = D.c, by = Object.fromEntries(C.map(c => [c.id, c]));
const G = new URL('../sims/hatsukoi-school/', import.meta.url).href, here = p => new URL(p, import.meta.url).href, calm = matchMedia('(prefers-reduced-motion:reduce)').matches, port = matchMedia('(max-aspect-ratio:4/5)'), sleep = t => new Promise(r => setTimeout(r, t));
const URL_ = 'https://shimulabo.com/hatsukoi/', TAG = '#初恋は実らないらしい';

// ── 音：声は1つずつ。声のあいだ、曲は小さくする
const bgm = new Audio(); bgm.preload = 'none'; let au = null, voT = 0;
const duck = () => { bgm.volume = au ? .18 : .6; }; bgm.volume = .6;
function voice(src, end) { hush(); const a = au = new Audio(src); a.volume = .95; duck(); const f = () => { if (au === a) { au = null; duck(); } if (end) { end(); end = null; } }; a.onended = a.onerror = f; a._f = f; a.play().catch(f); return a; }
function hush() { if (au) { const a = au; a.pause(); a._f(); } }

// ── 動く背景：近づいたら読む、見えたら動かす
const lite = calm || (navigator.connection && navigator.connection.saveData);
const vd = v => { const el = $('video', v), src = here(el.dataset[port.matches ? 'p' : 'l']); if (el._s !== src) { el._s = src; el.classList.remove('on'); el.src = src; el.addEventListener('playing', () => el.classList.add('on'), { once: true }); } return el; };
const run = (v, on) => { if (lite) return; if (on) { const p = vd(v).play(); p && p.catch(() => { }); } else { const e = $('video', v); if (e._s) e.pause(); } };
const vio = new IntersectionObserver(es => es.forEach(e => { e.target._v = e.isIntersecting; run(e.target, e.isIntersecting); }), { rootMargin: '15% 0px' }); $$('.vd:not(.nv)').forEach(v => vio.observe(v));
const pio = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('nr'); pio.unobserve(e.target); } }), { rootMargin: '150% 0px' }); $$('.nv,.en .vd').forEach(v => pio.observe(v));
port.addEventListener('change', () => $$('.vd').forEach(v => { if (v._v) run(v, true); }));

// ── 上の帯・下のボタン
const hd = $('#hd'), fx = $('#fx'), hero = $('#top'), end = $('#owari'), nav = $$('.hd nav a');
new IntersectionObserver(e => { const on = !e[0].isIntersecting; hd.classList.toggle('on', on); fx._a = on; fix(); }, { rootMargin: '-70px 0px 0px' }).observe($('.ti'));
new IntersectionObserver(e => { fx._b = e[0].isIntersecting; fix(); }, { threshold: .3 }).observe(end); new IntersectionObserver(e => { fx._c = e[0].isIntersecting; fix(); }, { rootMargin: '-45% 0px -35%' }).observe($('.tb')); const fix = () => fx.classList.toggle('on', !!fx._a && !fx._b && !fx._c);
const nio = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) nav.forEach(a => a.classList.toggle('on', a.hash === '#' + e.target.id)); }), { rootMargin: '-45% 0px -50%' }); $$('main>section').forEach(s => nio.observe(s));

// ── 表紙：おすと、その子がタイトルを読む
const hx = $('.hx');
$$('.hc').forEach(b => { b.onclick = () => { $$('.hc.sp').forEach(x => x.classList.remove('sp')); b.classList.add('sp'); voice(G + `voice/${b.dataset.c}/title.m4a`, () => setTimeout(() => b.classList.remove('sp'), 500)); }; });
if (!calm) hero.addEventListener('pointermove', e => { if (e.pointerType === 'mouse') hx.style.setProperty('--px', ((e.clientX / innerWidth - .5) * -2).toFixed(3)); }, { passive: true });

// ── みのりん
$('#mino').onclick = e => { const b = e.currentTarget; b.innerHTML = D.mino[1]; voice(G + 'voice/mino/in2.m4a', () => { b.innerHTML = D.mino[0]; }); };

// ── 人物の絵：顔だけを重ねて、表情をかえる
const imgs = {}, img = u => imgs[u] ||= new Promise((ok, ng) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => { delete imgs[u]; ng(new Error(u)); }; i.src = u; }), FC = ['smile', 'joy', 'shy', 'surprise', 'jito', 'sad', 'close'];
const patches = {}; async function patch(id) { if (patches[id]) return patches[id]; const [f, m] = await Promise.all([img(G + `img/c/${id}_f.webp`), img(G + `img/c/${id}_m.webp`)]), w = f.width / 4, h = f.height / 2, k = document.createElement('canvas'); k.width = w; k.height = h; const g = k.getContext('2d', { willReadFrequently: true }); g.drawImage(m, 0, 0, w, h); const d = g.getImageData(0, 0, w, h); for (let i = 0; i < d.data.length; i += 4) d.data[i + 3] = d.data[i]; return patches[id] = FC.map((_, n) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const q = c.getContext('2d'); q.putImageData(d, 0, 0); q.globalCompositeOperation = 'source-in'; q.drawImage(f, n % 4 * w, Math.floor(n / 4) * h, w, h, 0, 0, w, h); return c; }); }
class Doll {
  constructor(cv) { this.cv = cv; this.g = cv.getContext('2d'); this.a = this.b = 'smile'; this.k = 1; this.tok = 0; this.vis = false; new IntersectionObserver(e => { this.vis = e[0].isIntersecting; }).observe(cv.parentNode); if (!calm) this.blink(); }
  async set(id, f = 'smile') { const t = ++this.tok; const [b, p] = await Promise.all([img(G + `img/c/${id}.webp`), patch(id)]); if (t !== this.tok) return false; this.id = id; this.base = b; this.p = p; this.r = by[id].rig.patch; this.a = this.b = f; this.k = 1; this.draw(); return true; }
  draw(lid) { const { g, cv, base, p, r } = this; if (!base) return; const W = cv.width, H = cv.height; g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, W, H); g.drawImage(base, 0, 0, W, H); g.globalCompositeOperation = 'source-atop'; const put = (n, a) => { g.globalAlpha = a; g.drawImage(p[FC.indexOf(n)], r[0] * W, r[1] * H, r[2] * W, r[3] * H); }; if (this.k < 1) put(this.a, 1); put(this.b, this.k); if (lid) put('close', 1); }
  face(f) { if (f === this.b) return; this.a = this.b; this.b = f; this.k = calm ? 1 : 0; const t = this.tok, s = performance.now(), go = n => { if (t !== this.tok || this.b !== f) return; this.k = Math.min(1, (n - s) / 180); this.draw(); if (this.k < 1) requestAnimationFrame(go); }; calm ? this.draw() : requestAnimationFrame(go); }
  async blink() { for (; ;) { await sleep(2400 + Math.random() * 3200); if (this.vis && this.base && this.k === 1 && ['smile', 'shy', 'jito', 'sad'].includes(this.b) && !document.hidden) { this.draw(1); await sleep(110); this.draw(); } } }
}

// ── 生徒名簿
const mb = $('#meibo'), dl = $('#doll'), pf = $('#pf'), doll = new Doll($('canvas', dl)), mg = $('.mg'), R = $$('.rs button'), KJ = ['一', '二', '三', '四', '五', '六', '七', '八', '九', '十']; let cur = null;
const bgs = {}; function bg(p) { let i = bgs[p]; if (!i) { i = bgs[p] = document.createElement('i'); mg.append(i); } i.style.backgroundImage = `url(${here(D.bg[p][port.matches ? 1 : 0])})`; $$('i', mg).forEach(x => x.classList.toggle('on', x === i)); }
const TAGF = { word: 'joy', title: 'smile' };
async function pick(id, o = {}) {
  if (cur === id) return; const first = !cur, c = by[id]; cur = id; if (!first) hush(); R.forEach(b => { const on = b.dataset.c === id; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); if (on && !first) { const u = b.closest('.rs'); u.scrollTo({ left: b.getBoundingClientRect().left - u.getBoundingClientRect().left + u.scrollLeft - u.clientWidth / 2 + 35, behavior: calm ? 'auto' : 'smooth' }); } });
  if (!first) { dl.classList.add('out'); pf.classList.add('out'); await sleep(calm ? 0 : 220); if (cur !== id) return; }
  mb.style.setProperty('--pc', c.color); $('#toi').style.setProperty('--pc', c.color); bg(c.pl); $('#pno').textContent = KJ[C.indexOf(c)]; $('#pnm').innerHTML = `<ruby>${c.name}<rt>${c.kana}</rt></ruby>`; $('#pty').textContent = c.type; $('#pct').textContent = c.catch; $('#pgo').href = G + '?c=' + id; doll.cv.setAttribute('aria-label', c.name + 'の絵');
  $('#pvc').innerHTML = c.v.map(([k, t]) => `<button type="button" data-v="${k}">${t}</button>`).join('');
  $('#pdl').innerHTML = [['クラス', c.cls], ['部活・係', c.club], ['誕生日', `${c.birth}（${c.star}）`], ['身長', `${c.tall}cm・${c.blood}`], ['好き', c.like], ['苦手', c.bad], ['特技', c.skill, 1]].map(([a, b, w]) => `<div${w ? ' class="w"' : ''}><dt>${a}</dt><dd>${b}</dd></div>`).join('') + '<div class="w"><dt>ひみつ</dt><dd><span class="sx" aria-hidden="true">両思いになると読める</span><small>両思いになると、教えてくれる。</small></dd></div>';
  $$('.fc button').forEach(b => b.classList.toggle('on', b.dataset.f === 'smile')); pf.classList.remove('out'); quiz(); const ok = await doll.set(id).catch(() => false); if (!ok && cur !== id) return; dl.classList.remove('out'); if (o.say) say('word');
}
function face(f) { doll.face(f); $$('.fc button').forEach(b => b.classList.toggle('on', b.dataset.f === f)); }
function say(k) { const c = by[cur], b = $(`#pvc [data-v="${k}"]`), q = c.q.t.map(x => x.match(/^c\.(\w+)\|/)).find(Boolean); $$('#pvc button').forEach(x => x.classList.toggle('on', x === b)); face(TAGF[k] || (q && q[1]) || 'smile'); dl.classList.remove('hop'); void dl.offsetWidth; dl.classList.add('hop'); voice(G + `voice/${cur}/${k}.m4a`, () => b && b.classList.remove('on')); }
R.forEach(b => b.onclick = () => b.dataset.c === cur ? say('word') : pick(b.dataset.c, { say: 1 })); $('#pvc').onclick = e => { const b = e.target.closest('button'); if (b) b.classList.contains('on') ? hush() : say(b.dataset.v); }; $$('.fc button').forEach(b => b.onclick = () => face(b.dataset.f));
let sx = null, sy = 0; const step = n => pick(ORD[(ORD.indexOf(cur) + n + 10) % 10], { say: 1 }), ORD = R.map(b => b.dataset.c); dl.onpointerdown = e => { sx = e.clientX; sy = e.clientY; }; dl.style.touchAction = 'pan-y'; dl.onpointerup = e => { if (sx === null) return; const d = e.clientX - sx; sx = null; if (Math.abs(d) > 40 && Math.abs(d) > Math.abs(e.clientY - sy)) step(d < 0 ? 1 : -1); else if (Math.abs(d) < 10) say(['word', c1(), 'title'][n1++ % 3]); }; let n1 = 0; const c1 = () => by[cur].v[1][0];

// ── ためしに、1問
const tf = $('#tf'); tf.innerHTML = '<canvas width="1024" height="1536" aria-hidden="true"></canvas>'; const td = new Doll($('canvas', tf)); let qt = 0;
const fill = s => s.replaceAll('{n}', 'きみ'), MK = ['×', '△', '○', '◎'];
async function quiz(again) {
  const t = ++qt, c = by[cur], q = c.q, ts = $('#ts'), tc = $('#tc'); $('#tnm').textContent = c.name; ts.innerHTML = ''; $('.tz')?.remove(); $('#tq').textContent = q.q;
  let f = 'smile'; ts.innerHTML = q.t.map((l, i) => { const [k, ...x] = l.split('|'), [w, e] = k.split('.'); if (e) f = e; return `<p class="${w === 'c' ? 'c' : 'n'}" data-n="${c.name.split(' ')[1]}" style="animation-delay:${i * .12}s">${fill(x.join('|'))}</p>`; }).join('');
  const o = [1, 3, 0, 2].map(i => (i + C.indexOf(c)) % 4); tc.innerHTML = o.map((i, n) => `<li><button type="button" data-i="${i}"><i>${'アイウエ'[n]}</i><span>${fill(q.c[i][2])}</span></button></li>`).join('');
  tc.onclick = e => { const b = e.target.closest('button'); if (!b || b.disabled) return; const a = q.c[+b.dataset.i], pt = a[0]; $$('button', tc).forEach(x => { x.disabled = true; }); b.classList.add('sel'); b.dataset.m = MK[pt]; td.face(a[3]); ts.innerHTML = `<p class="c r" data-n="${c.name.split(' ')[1]}">${fill(a[4])}</p><p class="n">${['黒歴史に、1ページ追加。', 'うーん、ふつう。', 'なかなか、いい返し。', 'ときめき、満点。'][pt]}</p>`; voice(G + `voice/${c.id}/0_r${pt}.m4a`); const z = document.createElement('div'); z.className = 'tz'; z.innerHTML = `<a class="go" href="${G}?c=${c.id}">つづきを、遊ぶ</a><button type="button">ほかの答えも見る</button>`; $('button', z).onclick = () => { hush(); quiz(1); }; $('.tp').append(z); if (innerWidth <= 820) tf.scrollIntoView({ block: 'center', behavior: calm ? 'auto' : 'smooth' }); };
  if (await td.set(c.id, f).catch(() => false) && t !== qt) return;
}
$('#tch').onclick = () => $('#meibo').scrollIntoView({ behavior: calm ? 'auto' : 'smooth' });

// ── 一年間：スクロールで場面がかわる
const nv = $$('.nv'), nc = $$('.nc'), nt = $$('.nt li'), nk = $$('.nk i'), ne = $('#nen'); let ni = -1, nvis = false;
const nset = i => { if (i !== ni) { ni = i; [nv, nc, nt].forEach(L => L.forEach((x, k) => x.classList.toggle('on', k === i))); } nv.forEach((v, k) => { v._v = nvis && k === ni; run(v, v._v); }); if (nvis && !lite && nv[i + 1]) vd(nv[i + 1]).preload = 'auto'; };
nset(0); const kio = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) nset(nk.indexOf(e.target)); }), { rootMargin: '-50% 0px -50%' }); nk.forEach(x => kio.observe(x)); new IntersectionObserver(e => { nvis = e[0].isIntersecting; nset(ni); }, { rootMargin: '40% 0px' }).observe(ne);

// ── 主題歌
const py = $('.py'), eq = $('#eq'), eg = eq.getContext('2d'), sk = $('#sk'), TK = $$('.tk button'), snd = $('#snd'); let ti = -1, ac, an, buf, eqOn = 0;
function track(i, play = true) { if (i !== ti) { ti = i; bgm.src = G + `bgm/${D.tr[i][0]}.m4a`; $('#ptt').textContent = D.tr[i][1]; TK.forEach((b, k) => b.classList.toggle('on', k === i)); } if (play) { if (!ac && window.AudioContext) try { ac = new AudioContext(); const s = ac.createMediaElementSource(bgm); an = ac.createAnalyser(); an.fftSize = 256; an.smoothingTimeConstant = .8; s.connect(an); an.connect(ac.destination); buf = new Uint8Array(an.frequencyBinCount); } catch (e) { an = null; } ac && ac.resume(); duck(); bgm.play().catch(() => state()); } }
const state = () => { const on = !bgm.paused; py.classList.toggle('play', on); $('#pp').setAttribute('aria-label', on ? '止める' : '再生する'); snd.setAttribute('aria-pressed', on); $('span', snd).textContent = on ? '曲を止める' : '主題歌を流す'; if (on && !eqOn) { eqOn = 1; requestAnimationFrame(bars); } };
bgm.onplay = bgm.onpause = state; bgm.onended = () => track((ti + 1) % D.tr.length); bgm.ontimeupdate = () => { const p = bgm.currentTime / (bgm.duration || 1) * 100; sk.style.setProperty('--w', p.toFixed(2) + '%'); sk.setAttribute('aria-valuenow', Math.round(p)); };
const tog = () => bgm.paused ? track(ti < 0 ? 0 : ti) : bgm.pause(); $('#pp').onclick = tog; snd.onclick = () => bgm.paused ? track(ti < 0 ? 0 : ti) : bgm.pause(); TK.forEach((b, i) => b.onclick = () => i === ti && !bgm.paused ? bgm.pause() : track(i));
const seek = x => { const r = sk.getBoundingClientRect(); if (bgm.duration) bgm.currentTime = Math.max(0, Math.min(.995, (x - r.left) / r.width)) * bgm.duration; }; sk.onpointerdown = e => { if (ti < 0) track(0); sk.setPointerCapture(e.pointerId); seek(e.clientX); sk.onpointermove = m => seek(m.clientX); }; sk.onpointerup = () => { sk.onpointermove = null; }; sk.onkeydown = e => { const d = { ArrowRight: 5, ArrowLeft: -5 }[e.key]; if (d && bgm.duration) { bgm.currentTime = Math.max(0, bgm.currentTime + d); e.preventDefault(); } };
const lv = new Float32Array(36); function bars() { const W = eq.width, H = eq.height, n = lv.length, on = !bgm.paused; if (an && on) an.getByteFrequencyData(buf); eg.clearRect(0, 0, W, H); let any = 0; for (let i = 0; i < n; i++) { const j = Math.floor(Math.pow(i / n, 1.7) * 90) + 1, v = an && on ? Math.pow(buf[j] / 255, 1.9) * (.8 + i / n * 1.1) : on ? .3 + .25 * Math.sin(performance.now() / 180 + i) : 0; lv[i] += (Math.min(1, v) - lv[i]) * .35; any += lv[i]; const h = 6 + lv[i] * (H - 14), x = i * W / n; eg.fillStyle = i % 9 === 4 ? '#ffd45e' : '#ff6f96'; eg.beginPath(); eg.roundRect(x + 3, H - h, W / n - 7, h, 5); eg.fill(); } if (on || any > .05) requestAnimationFrame(bars); else eqOn = 0; } bars(); eqOn = 0;
document.addEventListener('visibilitychange', () => { if (document.hidden) { hush(); bgm.pause(); } });

// ── 3問で決める
const Q = [['相手は、どっち？', [['女の子', { s: 'f' }], ['男の子', { s: 'm' }], ['どちらでも', {}]]],
['いっしょにいるなら、どんな時間がいい？', [['ずっと、笑っている', { hinata: 3, hiyori: 3, kirari: 2, minato: 1 }], ['なにも話さなくても、平気', { ritsu: 3, shizuku: 3, kanade: 2, mio: 1 }], ['からかったり、からかわれたり', { minato: 3, mio: 3, rin: 1, ritsu: 1 }], ['世話をやいたり、やかれたり', { taiga: 3, rin: 3, hiyori: 1, kanade: 1 }]]],
['きゅんとくるのは？', [['明るい人が、ふと見せる涙', { hinata: 3, kirari: 3, hiyori: 1 }], ['冷たい人が、はじめて笑う', { kanade: 3, mio: 3, ritsu: 1 }], ['こわそうなのに、やさしい', { taiga: 3, rin: 3, kanade: 1 }], ['照れて、言葉が出てこない', { shizuku: 3, minato: 3, hiyori: 2, ritsu: 2 }]]],
['放課後、どこへ行く？', [['グラウンドか、体育館', { hinata: 4, hiyori: 4 }], ['図書室か、美術室', { kanade: 4, mio: 3, shizuku: 3 }], ['音楽室か、教室のうしろ', { ritsu: 4, kirari: 4 }], ['中庭か、校門の前', { minato: 4, rin: 4, taiga: 2 }]]]];
export function judge(a) { const s = {}; let sex; a.forEach((v, i) => { const w = Q[i][1][v][1]; if (!i) sex = w.s; else for (const k in w) s[k] = (s[k] || 0) + w[k] * (i === 1 ? 1.01 : i === 2 ? 1.1 : 1); }); const L = C.filter(c => !sex || c.sex === sex); return L.reduce((m, c) => (s[c.id] || 0) > (s[m.id] || 0) ? c : m).id; }
const dd = $('#dd'); function ask(i, a) { const [q, o] = Q[i]; dd.innerHTML = `<div><p class="dn">${i ? i + '問目' : 'はじめに'}</p><button type="button" class="dx" aria-label="とじる">×</button><h3>${q}</h3><ol>${o.map((x, k) => `<li><button type="button" data-k="${k}">${x[0]}</button></li>`).join('')}</ol></div>`; $('.dx', dd).onclick = () => dd.close(); $('ol', dd).onclick = e => { const b = e.target.closest('button'); if (!b) return; const n = [...a, +b.dataset.k]; if (i < 3) ask(i + 1, n); else { dd.close(); result(judge(n)); } }; $('ol button', dd).focus({ preventScroll: true }); }
dd.onclick = e => { if (e.target === dd) dd.close(); }; const start = () => { hush(); dd.showModal(); ask(0, []); }; $('#dgo').onclick = start;
const bn = $('#bn'), tweet = (t, u) => 'https://twitter.com/intent/tweet?text=' + encodeURIComponent(t + '\n' + TAG + '\n') + '&url=' + encodeURIComponent(u);
function result(id) { const c = by[id], t = `わたしの初恋の相手は、${c.name}（${c.type}）らしい。\nきみは、だれ？`, u = URL_ + '?r=' + id; bn.hidden = false; bn.innerHTML = `<span>あなたの初恋の相手は、<b>${c.name}</b> らしい。</span><button type="button" class="s">結果を送る</button><button type="button" class="g">もう一度</button>`; $('.s', bn).onclick = () => navigator.share && matchMedia('(pointer:coarse)').matches ? navigator.share({ text: t + '\n' + TAG, url: u }).catch(() => { }) : open(tweet(t, u), '_blank', 'noopener'); $('.g', bn).onclick = start; if (cur === id) say('word'); else pick(id, { say: 1 }); mb.scrollIntoView({ behavior: calm ? 'auto' : 'smooth' }); }

// ── 送る
const toast = t => { $('.toast')?.remove(); const d = document.createElement('div'); d.className = 'toast'; d.setAttribute('role', 'status'); d.textContent = t; document.body.append(d); setTimeout(() => d.remove(), 2200); };
$('#shx').href = tweet('初恋は実らない、らしい。\n10人の声が聞ける、学校の恋愛ゲーム', URL_); $('#shc').onclick = async () => { try { await navigator.clipboard.writeText(URL_); toast('URLをコピーしました'); } catch (e) { prompt('このURLをコピーしてください', URL_); } };

// ── はじまり
const rq = new URLSearchParams(location.search).get('r'); let begun = 0; const begin = () => { if (begun++) return; pick(by[rq] ? rq : 'mio'); };
if (by[rq]) { bn.hidden = false; bn.innerHTML = `<span>友だちの初恋の相手は、<b>${by[rq].name}</b> らしい。きみは？</span><button type="button">3問で決める</button>`; $('button', bn).onclick = start; begin(); setTimeout(() => mb.scrollIntoView({ behavior: 'auto' }), 500); } else new IntersectionObserver((e, o) => { if (e[0].isIntersecting) { o.disconnect(); begin(); } }, { rootMargin: '120% 0px' }).observe(mb);
if (!calm) { const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -12%' }); $$('.u1,.u2,.u3>p,.mn,.kt,.kc,.ly,.py,.ic li,.wl a,.tw>h2,.ha h2,.e1').forEach(x => { x.classList.add('rv1'); io.observe(x); }); }
window.HS = { pick, say, face, judge, track, start, result, ask, bgm, get cur() { return cur; }, C };
