// このジム、あと3ヶ月でつぶれます。特設ページの動き（数字はすべてゲーム本体の計算と、出どころつきの実データ。_analysis/gym-game/site/ で作る）
import { gait, N } from './gait.js?v=cabe5437';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], D = JSON.parse($('#dt').textContent), R = document.documentElement, slow = !R.classList.contains('go'), GAME = '../sims/gym-keiei/', V = 'e942d8aa';
const cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, u) => a + (b - a) * u, sm = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, n0 = n => Math.round(n).toLocaleString('ja-JP'), neg = n => (n < 0 ? '-' : '') + n0(Math.abs(n)), wait = ms => new Promise(r => setTimeout(r, ms)), frame = () => new Promise(requestAnimationFrame), PI = Math.PI;
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])), rnd = s => () => (s = (s * 16807) % 2147483647) / 2147483647, dpr = m => Math.min(m, devicePixelRatio || 1), tall = () => innerWidth <= innerHeight, small = () => innerWidth < 900;
const NO3D = (() => { try { return !!localStorage.getItem('no3d'); } catch (e) { return false; } })() || slow, ev = (n, p) => { try { gtag('event', n, p); } catch (e) { } };
const seen = (el, f, o = {}) => { if (!el) return; const io = new IntersectionObserver(E => E.forEach(e => { if (o.every) f(e.isIntersecting); else if (e.isIntersecting) { io.disconnect(); f(true); } }), { rootMargin: o.m || '0px', threshold: o.t || 0 }); io.observe(el); };
const led = (e, t) => { t = String(t); if (e && e.textContent !== t) e.textContent = t; };

/* ── みんなで使う時計：動く物がある時だけ回る。f(秒, 前からの秒) が true を返す間、つづける ── */
const RUN = new Set(), ALW = []; let raf = 0, last = 0; const S = { y: scrollY, v: 0, r: 0, dir: 1, dist: 0, m: 0, H: innerHeight, W: innerWidth, halt: false, on: true, t0: 0, sec: 0, fin: 0 };
const one = (f, t, dt) => { try { return f(t / 1000, dt); } catch (e) { if (!f._e) console.error(f._e = e); return 0; } };   // 1つの絵が止まっても、ほかは止めない
const tick = t => { const dt = cl((t - last) / 1000, .001, .05); last = t; let go = 0; for (const f of ALW) go |= one(f, t, dt) ? 1 : 0; for (const f of RUN) if (one(f, t, dt)) go = 1; else RUN.delete(f); raf = go && !document.hidden ? requestAnimationFrame(tick) : 0; };
const kick = f => { if (f) RUN.add(f); if (!raf) { last = performance.now(); raf = requestAnimationFrame(tick); } }, always = f => ALW.push(f);
document.addEventListener('visibilitychange', () => { if (!document.hidden) kick(); });
const FIT = []; // 画面の大きさが変わった時

/* ── スクロールの速さと、走った距離 ── */
let ly = scrollY; addEventListener('scroll', () => kick(), { passive: true });
always((t, dt) => { const y = scrollY, d = y - ly; ly = y; S.y = y; const jump = Math.abs(d) > S.H * 2.2, v = jump || S.halt ? 0 : d / dt / S.H; S.v += (v - S.v) * (1 - Math.exp(-dt * (Math.abs(v) > Math.abs(S.v) ? 16 : 7))); if (d && !jump) { S.dist += Math.abs(d) / S.H * 10; if (!S.t0) S.t0 = t; if (Math.abs(d) > 1) S.dir = d > 0 ? 1 : -1; S.lt = t; } if (S.t0 && !S.fin) S.sec += dt; S.m = 12 * cl((y - S.y0) / S.y1); return Math.abs(S.v) > .004 || y !== scrollY || t - (S.lt || 0) < .2; });

/* ── ずっと下にいる100人 ── */
const pan = $('#pan'), rc = $('#run'), lm = $('#l_m'), lt = $('#l_t'), ln = $('#l_n');
const CO = [['#c6f135', '#7f9e26', 0], ['#f4f5f1', '#9b9f9c', 1], ['#c6f135', '#7f9e26', 1], ['#f4f5f1', '#9b9f9c', 0], ['#8d9196', '#5b5f64', 0], ['#bfeee6', '', 0], ['#bfeee6', '', 1]], LV = [0, .55, 1, 1.5, 2], PH = 16, P = [], o = new Float32Array(N * 2);
/* 1人を描く：太い線のつながりで、影絵の人を作る。幽霊は、ふちの線だけ */
function body(g, o, h, x, y, [c, d, hair], k = 1) {
  const X = i => x + o[i * 2] * h, Y = i => y - o[i * 2 + 1] * h, L = (w, ...I) => { g.lineWidth = w; g.beginPath(); for (const a of I) { g.moveTo(X(a[0]), Y(a[0])); for (let i = 1; i < a.length; i++) g.lineTo(X(a[i]), Y(a[i])); } g.stroke(); }, W = [.15, .078, .06, .05].map(v => v * h * k), hr = .07 * h;
  const head = e => { g.beginPath(); g.arc(X(2), Y(2), hr + e, 0, 7); g.fill(); if (hair) { g.lineWidth = .05 * h + e * 2; g.beginPath(); g.moveTo(X(2) - hr * .7, Y(2) - hr * .4); g.quadraticCurveTo(X(2) - hr * 2, Y(2) - hr * .6, X(2) - hr * 2.2, Y(2) + hr * (.9 + o[8] * 2)); g.stroke(); } };
  const all = e => { L(W[1] + e * 2, [0, 3], [0, 8]); L(W[2] + e * 2, [3, 4, 5], [8, 9, 10]); L(W[3] + e * 2, [1, 6, 7], [1, 11, 12]); L(W[0] + e * 2, [0, 1]); head(e); };
  g.lineCap = g.lineJoin = 'round';
  if (!d) { const e = Math.max(.8, h * .022); g.strokeStyle = g.fillStyle = c; all(e); g.strokeStyle = g.fillStyle = '#152022'; all(0); return; }
  g.strokeStyle = g.fillStyle = '#0b0c0e'; all(h * .028); g.strokeStyle = d; L(W[1], [0, 8]); L(W[2], [8, 9, 10]); L(W[3], [1, 11, 12]); g.strokeStyle = g.fillStyle = c; L(W[1], [0, 3]); L(W[2], [3, 4, 5]); L(W[0], [0, 1]); head(0); g.strokeStyle = '#0b0c0e'; L(W[3] + h * .02, [1, 6, 7]); g.strokeStyle = c; L(W[3], [1, 6, 7]);
}
let at = null, cw = 0, chh = 0, sh = 0, sd = 1, X0 = 0, X1 = 1, rows = 3;
function bake() { // 走る形を、先に1枚の大きな絵にまとめておく（毎こまは、はりつけるだけ）
  sd = dpr(small() ? 2 : 1.5); cw = Math.ceil(sh * 1.12 * sd); chh = Math.ceil(sh * 1.13 * sd); const c = document.createElement('canvas'); c.width = cw * PH; c.height = chh * CO.length * LV.length; const g = c.getContext('2d'); at = null; let k = 0;
  const one = () => { const t0 = performance.now(); while (k < CO.length * LV.length && performance.now() - t0 < 7) { const q = k % CO.length, l = k / CO.length | 0; for (let p = 0; p < (l ? PH : 1); p++) body(g, gait(p / PH * 2 * PI, LV[l], o), sh * sd, (p + .5) * cw, (q * LV.length + l + 1) * chh - 2 * sd, CO[q]); k++; } if (k < CO.length * LV.length) requestAnimationFrame(one); else { at = c; kick(); } }; one();
}
{ const r = rnd(77), I = D.run.map((_, i) => i).sort((a, b) => D.run[a][0].length - D.run[b][0].length || a - b); D.run.forEach(([v, e], i) => { const vv = [...v].map(Number), k = r(); P.push({ v: vv, e: e || 99, c: k < .36 ? 0 : k < .5 ? 2 : k < .72 ? 3 : k < .86 ? 1 : 4, h: r() < .4 ? 1 : 0, row: i % 3, x: 0, u: r(), f: .92 + r() * .17, p: r() * 6.28, a: 1, g: 0, d: 0, w: r() * 6.28, z: .94 + r() * .1 }); }); // 列ごとに、まんべんなく散らす
  for (let q = 0; q < 3; q++) { const L = P.filter(p => p.row === q).sort((a, b) => a.u - b.u); L.forEach((p, i) => { p.u = (i + .5 + (p.f - 1) * 3) / L.length; }); } }
const stateAt = (p, m) => m < .2 ? 0 : m >= p.e ? 2 : p.v[Math.min(12, m | 0)] > 0 ? 0 : 1; const runners = m => P.reduce((a, p) => a + (stateAt(p, m) === 0), 0);
let belt = 0, sig = '';
function fitRun() { const b = rc.getBoundingClientRect(), d = dpr(small() ? 2 : 1.5); rc.width = Math.round(b.width * d); rc.height = Math.round(b.height * d); const s = small(), h = s ? Math.min(40, b.height * .92) : Math.min(66, b.height * .56); X0 = s ? 4 : $('.con dl').getBoundingClientRect().right + 34; X1 = b.width - (s ? 6 : 250); if (Math.abs(h - sh) > .5) { sh = h; bake(); } sig = ''; }
function drawRun(t, dt) {
  if (R.classList.contains('nopan')) return false; const g = rc.getContext('2d'), d = rc.width / (rc.clientWidth || 1), W = rc.clientWidth, H = rc.clientHeight, av = Math.abs(S.v), tr = S.halt ? 0 : S.au ? 2 : av > .03 ? cl(.9 + av * 1.5, .9, 2) : 0; S.r += (tr - S.r) * (1 - Math.exp(-dt * (tr > S.r ? 9 : 1.5))); if (S.r < .012) S.r = 0;
  const r = S.r, dir = S.au ? 1 : S.dir, cad = (r < 1 ? 5.4 : mix(5.4, 9.6, r - 1)) * (1 + cl(av - 1, 0, 1.4) * .35); belt = (belt + dt * dir * r * r * 74 * (1 + cl(av - .6, 0, 2) * .8)) % 48; let busy = r > 0 ? 1 : 0, n = 0;
  g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, W, H); const base = H - (small() ? 7 : 15), sp = small() ? 0 : 7;
  // ベルト
  g.fillStyle = '#0b0c0e'; g.fillRect(0, base - sp * 2 - 3, W, H); g.fillStyle = '#202329'; for (let x = -belt - 48; x < W + 48; x += 48) { g.beginPath(); g.moveTo(x, base - sp * 2 - 2); g.lineTo(x + 3, base - sp * 2 - 2); g.lineTo(x - 11, H); g.lineTo(x - 15, H); g.fill(); } g.fillStyle = '#c6f135'; g.fillRect(0, base - sp * 2 - 3.5, W, 1.5);
  if (!at) return true;
  const lv = r <= .01 ? 0 : r / 2 * (LV.length - 1), RW = X1 - X0;
  for (let q = 0; q < 3; q++) { const sc = small() ? [.8, .9, 1][q] : [.78, .89, 1][q], by = base - (2 - q) * sp - (small() ? (2 - q) * 2.5 : 0); for (const p of P) { if (p.row !== q) continue; const st = stateAt(p, S.m), ta = st === 0 ? 1 : 0, tg = st === 1 ? 1 : 0, k = 1 - Math.exp(-dt * 3.4); if (Math.abs(ta - p.a) > .01 || Math.abs(tg - p.g) > .01) busy = 1; p.a += (ta - p.a) * k; p.g += ((st === 2 ? p.a > .2 ? .8 : 0 : tg) - p.g) * k; if (st === 0) n++;
      const vig = p.v[Math.min(p.v.length - 1, S.m | 0)] || 0, tx = p.u + (st === 0 ? (vig - 4) * .008 : -.06) + Math.sin(t * .23 + p.w) * .012 * (r > 0 ? 1 : 0); p.x = p.x ? p.x + (tx - p.x) * (1 - Math.exp(-dt * .9)) : tx; if (st === 2) { if (p.g > .02 || p.a > .02) { p.d += dt * (.02 + r * .05); busy = 1; } } else p.d += (0 - p.d) * k;
      const al = p.a + p.g; if (al < .02) continue; p.p = (p.p + dt * dir * cad * p.f * (st === 1 ? .8 : 1) + 6.2832) % 6.2832; const l = r <= .01 ? 0 : cl(Math.round(lv * p.f * (st === 1 ? .7 : 1)), 1, 4), ph = l ? (p.p / 6.2832 * PH | 0) % PH : 0, x = X0 + (cl(p.x, .005, 1) - p.d) * RW, w = sh * 1.12 * sc * p.z, h = sh * 1.13 * sc * p.z, put = (c, a) => { if (!at.width || !at.height) return; g.globalAlpha = a; g.drawImage(at, ph * cw, (c * LV.length + l) * chh, cw, chh, x - w / 2, by - h + 2, w, h); };
      if (p.g > .02) put(5 + p.h, cl(p.g) * .95); if (p.a > .02) put(p.c, cl(p.a)); } }
  g.globalAlpha = 1; led(lm, Math.min(9999, Math.round(S.dist))); led(lt, S.m | 0); led(ln, n); S.n = n; return busy;
}
always((t, dt) => drawRun(t, dt)); FIT.push(fitRun);

/* ── 赤いひも：全部の動きを止める ── */
const cord = $('#cord'), HALT = [], onHalt = f => HALT.push(f);
function halt(v, how) { S.halt = v; R.classList.toggle('halt', v); cord.setAttribute('aria-pressed', v); $('#cordt').innerHTML = v ? '動きを<br>もどす' : '動きを<br>止める'; HALT.forEach(f => f(v)); kick(); if (how) ev('gym_cord', { on: v ? 1 : 0 }); }
cord.onclick = () => { if (slow) { try { sessionStorage.gym_go = 1; } catch (e) { } location.reload(); return; } halt(!S.halt, 1); };
const px = $('#px'), fold = v => { R.classList.toggle('nopan', v); px.setAttribute('aria-expanded', !v); px.firstElementChild.textContent = v ? 'パネル' : 'とじる'; px.setAttribute('aria-label', v ? '操作パネルを、ひらく' : '操作パネルを、とじる'); if (!v) { fitRun(); kick(); } }; px.onclick = () => fold(!R.classList.contains('nopan'));

/* ── こまとこまの間 ──
   nagare.py が測った「流れ」（画面の各所が、次のこまでどれだけ動くか）で、2枚の絵を、とちゅうの形に寄せてから重ねる。機械も窓も二重に見えない。WebGLが使えない時は、いままでの重ね方のまま */
const nag = (() => {
  const Q = {sp: {w: 45, h: 80, c: 14, W: 630, H: 880, x: 0.126, y: 0.032}, pc: {w: 80, h: 45, c: 14, W: 1120, H: 585, x: 0.043, y: 0.028}}, VS = 'attribute vec2 p;varying vec2 v;void main(){v=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}';
  const FS = 'precision highp float;uniform sampler2D a,b,m;uniform vec4 k,t;uniform vec2 z,r;uniform float e,f;varying vec2 v;float n(vec2 s){vec2 o=step(vec2(0.),s)*step(s,vec2(1.));return o.x*o.y;}void main(){vec2 p=v*k.xy+k.zw,q=(t.xy+clamp(p*t.zw,vec2(.5),t.zw-.5))/z,M=(texture2D(m,q).rg*255.-128.)/127.*r,s=p-M*e,u=p+M*(1.-e);float A=n(s),B=n(u);gl_FragColor=vec4(mix(texture2D(a,s).rgb,texture2D(b,u).rgb,mix(f*B,1.,(1.-A)*B)),1.);}';
  let gl = null, c = null, bad = 0, U = null, km = '', ok = ''; const T = [], S = [null, null];
  function init() {
    c = document.createElement('canvas'); gl = c.getContext('webgl', { antialias: false, alpha: false, depth: false, powerPreference: 'low-power' }); if (!gl) { bad = 1; return; } c.addEventListener('webglcontextlost', () => { bad = 1; });
    const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; }, P = gl.createProgram(); gl.attachShader(P, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(P); if (!gl.getProgramParameter(P, gl.LINK_STATUS)) { bad = 1; return; } gl.useProgram(P);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); const l = gl.getAttribLocation(P, 'p'); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 2, gl.FLOAT, false, 0, 0);
    U = {}; for (const n of ['a', 'b', 'm', 'k', 't', 'z', 'r', 'e', 'f']) U[n] = gl.getUniformLocation(P, n); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
    for (let i = 0; i < 3; i++) { T[i] = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, T[i]); for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v); } gl.uniform1i(U.m, 2);
  }
  const up = (i, im) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, T[i]); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, im); };
  const slot = (im, keep) => { let i = S.indexOf(im); if (i < 0) { i = keep === 0 ? 1 : 0; S[i] = im; up(i, im); } return i; };
  return {
    // 流れの絵を読む（PC用とスマホ用で、べつの絵）
    async load(md) { if (km === md || bad || !Q[md]) return; km = md; ok = ''; const im = new Image(); im.src = `a/nagare-${md}.webp?v=38c8df80`; try { await im.decode(); if (km !== md) return; if (!gl) init(); if (bad) return; up(2, im); ok = md; } catch (e) { } },
    // こま A と、次のこま B の、e（0〜1）だけ進んだ所をかく。f＝次のこまの濃さ
    draw(g, w, h, A, B, md, i, e, f) {
      if (bad || ok !== md) return 0; const q = Q[md], W = A.naturalWidth, H = A.naturalHeight, k = Math.max(w / W, h / H), kx = w / (W * k), ky = h / (H * k); if (c.width !== w || c.height !== h) { c.width = w; c.height = h; gl.viewport(0, 0, w, h); }
      const a = slot(A, S.indexOf(B)), b = slot(B, a); gl.uniform1i(U.a, a); gl.uniform1i(U.b, b); gl.uniform4f(U.k, kx, ky, (1 - kx) / 2, (1 - ky) / 2); gl.uniform4f(U.t, i % q.c * q.w, Math.floor(i / q.c) * q.h, q.w, q.h); gl.uniform2f(U.z, q.W, q.H); gl.uniform2f(U.r, q.x, q.y); gl.uniform1f(U.e, e); gl.uniform1f(U.f, f);
      gl.drawArrays(gl.TRIANGLES, 0, 3); g.globalAlpha = 1; g.drawImage(c, 0, 0); return 1;
    }
  };
})();

/* ── はじまりの映像 ── */
const fm = $('.fm'), stg = $('#stg'), cv = $('#cv'), ttl = $('#ttl'), cap = $$('#cap li'), cdn = $('#cdn'), cdb = $('#cdb'), n3 = $('.n3 .led'), FT = 13.96, KL = {}, KO = {pc: '0-292:2,293-304:1,306-334:2', sp: '0-188:2,192-260:4,264-294:2,295-304:1,306-334:2'}; // こまの並び（はじめ-おわり:間かく）
for (const k in KO) { KL[k] = []; for (const r of KO[k].split(',')) { const [a, b, s] = r.split(/[-:]/).map(Number); for (let i = a; i <= b; i += s) KL[k].push(i); } }
const NF = { pc: KL.pc.length, sp: KL.sp.length }, XF = t => { const L = KL[md], q = cl(t / FT) * 334; let a = 0, b = L.length - 1; while (b - a > 1) { const m = a + b >> 1; if (L[m] <= q) a = m; else b = m; } return a + cl((q - L[a]) / (L[b] - L[a])); }; // 秒 → こまの番号
// [スクロール（画面いくつぶん）, 映像の秒]。平らな所で、文を読む
const TL = [[0, 1.5], [.55, 2], [1.25, 2.75], [2.3, 5.6], [3.05, 7.7], [3.45, 8.1], [4.45, 11], [5.05, 12.5], [5.75, 13.96]], CP = [[.55, 1.5], [1.85, 3], [3.3, 4.5], [5, 99]];
const pw = (T, x) => { let i = 1; while (i < T.length - 1 && x > T[i][0]) i++; const [a, b] = T[i - 1], [c, d] = T[i]; return b + (d - b) * cl((x - a) / (c - a)); };
let md = '', fr = [], dn = '', cur = -9, sc = 0, ft = 0; const lean = [];
function fitTop() { const m = tall() ? 'sp' : 'pc', d = dpr(m === 'pc' ? 1.25 : 1.7), p = $('#pic'); cv.width = Math.round(p.clientWidth * d); cv.height = Math.round(p.clientHeight * d); dn = ''; if (m !== md) { md = m; fr = []; if (S.ld) load(); } sc = Math.max(1, fm.offsetHeight - stg.offsetHeight) / S.H; }
async function load() { S.ld = 1; nag.load(md).then(() => { dn = ''; if (S.y < fm.offsetHeight) kick(); }); const k = md, n = NF[k], L = [], has = {}, F = fr, add = i => { if (i < n && !has[i]) { has[i] = 1; L.push(i); } }, a = 18; for (let i = 0; i <= a; i++) add(i); for (const st of [16, 8, 4, 2, 1]) for (let i = 0; i < n; i += st) add(i); let p = 0; const go = async () => { while (p < L.length && F === fr) { const i = L[p++], im = new Image(); im.decoding = 'async'; im.src = `w/${k}-${String(i).padStart(3, '0')}.webp?v=${V}`; try { await im.decode(); F[i] = im; dn = ''; if (i <= a) S.rd = (S.rd || 0) + 1; if (S.y < fm.offsetHeight) kick(); } catch (e) { } } }; await Promise.all(Array.from({ length: 6 }, go)); }
const near = i => { for (let d = 0; d < 200; d++) { if (fr[i - d]) return i - d; if (fr[i + d]) return i + d; } return -1; };
function put(t) { // こまを描く。となりのこまと、機械や窓の動きをそろえて重ねる。人が走っている間は、足が二重にならないように、まん中で切りかえる
  const x = XF(t), i = Math.floor(x), e = x - i, no = t > 7.9 && t < 11, f = no ? sm(.3, .7, e) : e > .5 ? 1 : 0; if (e > .004 && e < .996 && fr[i] && fr[i + 1]) { const key = 'n' + i + e.toFixed(3); if (key === dn) return; if (nag.draw(cv.getContext('2d'), cv.width, cv.height, fr[i], fr[i + 1], md, i, e, f)) { dn = key; cv.style.opacity = 1; return; } }
  const a = near(i), b = f > .01 ? near(Math.min(NF[md] - 1, i + 1)) : a, key = a + '_' + b + '_' + f.toFixed(2); if (a < 0 || key === dn) return; const g = cv.getContext('2d'), w = cv.width, h = cv.height, one = (im, al) => { const k = Math.max(w / im.naturalWidth, h / im.naturalHeight), p = im.naturalWidth * k, q = im.naturalHeight * k; g.globalAlpha = al; g.drawImage(im, (w - p) / 2, (h - q) * .5, p, q); }; if (f >= 1) one(fr[b], 1); else { one(fr[a], 1); if (b !== a && f > .01) one(fr[b], f); } g.globalAlpha = 1; dn = key; cv.style.opacity = 1;
}
function top() { if (S.y > fm.offsetHeight + 60) return false; const s = cl(S.y / S.H, 0, sc), t = S.au ? ft : S.y < 2 && !S.did ? ft : pw(TL, s * 5.75 / sc); put(t); const u = s * 5.75 / sc, k = sm(.02, .62, u); ttl.style.transform = `translate3d(${(-k * 118).toFixed(2)}vw,0,0) skewX(${(-cl(S.v * 5, -9, 9) - k * 10).toFixed(2)}deg)`; ttl.style.visibility = k > .99 ? 'hidden' : ''; ttl.style.opacity = 1; const c = CP.findIndex(([a, b]) => u >= a && u < b); if (c !== cur) { cur = c; cap.forEach((l, i) => { l.classList.toggle('on', i === c); l.classList.toggle('gone', i < c || c < 0 && u > CP[i][1]); }); } const nn = t < 2.6 ? 3 : t < 7.6 ? 2 : t < 11.2 ? 1 : 0; led(cdb, nn); cdn.classList.toggle('on', u > .5); stg.style.setProperty('--mo', sm(11.6, 13.4, t).toFixed(3)); return false; }
always(top); FIT.push(fitTop);
/* 開いたら、映像が自分で1.5秒だけ走って、止まる */
async function auto() { const t0 = performance.now(); while ((S.rd || 0) < 17 && performance.now() - t0 < 3200) await wait(60); if (S.y > 4 || S.halt) { S.did = 1; ft = 1.5; return; } S.au = 1; const a = performance.now(), go = () => { const u = (performance.now() - a) / 1000; ft = u < 1.1 ? u : 1.1 + .4 * (1 - Math.exp(-(u - 1.1) * 2.6)); if (S.y > 4 || u > 2.3) { S.au = 0; S.did = 1; ft = 1.5; R.classList.add('rdy'); kick(); return false; } return true; }; kick(go); }

/* ── 上の帯：コースの線と、いまいる所 ── */
const bar = $('#bar'), trk = $$('#trk a'), trm = $('#trm'), SEC = trk.map(a => $(a.hash)); let si = -1, tx = [];
function fitBar() { const H = S.H, g = $('#goal') || $('main').lastElementChild, top = e => e.getBoundingClientRect().top + scrollY; S.y0 = 0; S.y1 = Math.max(1, top(g) - H * .4); tx = SEC.map(e => top(e)); const L = document.body.scrollHeight - H; trk.forEach((a, i) => { a.style.left = (tx[i] / L * 100).toFixed(2) + '%'; }); S.L = L; $$('[data-m]').forEach(e => { led(e, Math.round(top(e.closest('section')) / H * 10)); }); }
always(() => { const on = S.y > fm.offsetHeight - S.H * 1.02 || slow && S.y > S.H * .5; bar.classList.toggle('on', on); trm.style.left = (cl(S.y / (S.L || 1)) * 100).toFixed(2) + '%'; let c = -1; for (let i = 0; i < tx.length; i++) if (S.y + S.H * .45 >= tx[i]) c = i; if (c !== si) { si = c; trk.forEach((a, i) => { a.classList.toggle('dn', i <= c); i === c ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'); }); } return false; }); FIT.push(fitBar);

/* ── 章の題：ベルトの上に書いた字が、足もとへ流れてくる ── */
const BL = $$('.bl').map(e => ({ e, f: $('.fl', e), v: 0 })); if (!slow) { for (const b of BL) seen(b.e, v => { b.v = v; if (v) kick(); }, { every: 1, m: '20% 0px' }); always(() => { for (const b of BL) if (b.v) { const r = b.e.getBoundingClientRect(), u = (S.H - r.top) / (S.H + r.height); b.f.style.transform = `translate3d(-50%,0,0) rotateX(${b.a || 61}deg) translate3d(0,${((u - .5) * r.height * 2.5).toFixed(1)}px,0) skewX(${(-cl(S.v * 3, -6, 6)).toFixed(2)}deg)`; } return false; }); }

/* ── 使う時にだけ読みこむ所 ── */
const X = { $, $$, D, R, S, V, slow, NO3D, cl, mix, sm, n0, neg, wait, frame, PI, esc, rnd, dpr, tall, small, ev, seen, led, kick, always, FIT, onHalt, pw, body, gait, N };
/* ── 止まって見る所：T＝[はじめ, おわり]（0〜1）ごとに、文を1つずつ出す ── */
const stick = (sel, T, f) => {
  const b = $(sel), L = b ? $$('.skt li', b) : [], o = { b, p: 0, k: -1, on: 0 }; if (!b) return o; let vis = 0; if (slow) { o.p = 1; o.k = L.length - 1; o.slow = 1; return o; }
  seen(b, v => { vis = v; o.vis = v; if (v) kick(); }, { every: 1 }); always((t, dt) => { if (!vis) return false; const r = b.getBoundingClientRect(), p = cl(-r.top / Math.max(1, r.height - S.H)); let q = -1; T.forEach(([a, z], i) => { if (p >= a && p < z) q = i; }); if (r.top > S.H * .3) q = -1; o.p = p; if (q !== o.k) { o.k = q; L.forEach((l, i) => l.classList.toggle('on', i === q)); o.step?.(q); } f?.(p, q, t, dt); return false; }); return o;
};
/* ── 色つきの人（2D）：シャツ・はだ・くつの色で、1人ずつ描く。1枚の大きな絵にまとめて、毎こまは、はりつけるだけ ── */
const dk = (h, k = .6) => { const n = parseInt(h.slice(1), 16); return `rgb(${[n >> 16, n >> 8 & 255, n & 255].map(v => v * k | 0)})`; }, hitoOf = (t, b, s, h, k, tail) => ({ t, b, s, h, k, tail, t2: dk(t), b2: dk(b, .7), s2: dk(s, .68), k2: dk(k, .7) });
const MEN = [['#c6f135', '#23272d', '#eebf9c', '#241d1b', '#e5342a', 0], ['#f4f5f1', '#2a3f6b', '#e2aa86', '#4a3328', '#c6f135', 1], ['#ff7a5c', '#23272d', '#f3ceb0', '#15161a', '#f4f5f1', 0], ['#4fc3cf', '#2b2f36', '#eebf9c', '#8e8a86', '#ffb941', 0], ['#ffb941', '#1f2f57', '#d39a73', '#1c1a1a', '#f4f5f1', 1], ['#9585e6', '#23272d', '#f3ceb0', '#33251f', '#e5342a', 1], ['#e9ecef', '#3b4148', '#e2aa86', '#b9b6b2', '#4fc3cf', 0], ['#3f7bd0', '#23272d', '#eebf9c', '#241d1b', '#c6f135', 0]].map(a => hitoOf(...a));
function hito(g, o, h, x, y, p) {
  const X = i => x + o[i * 2] * h, Y = i => y - o[i * 2 + 1] * h, e = Math.max(1.4, h * .05) / h, L = (c, w, ...I) => { g.strokeStyle = c; g.lineWidth = w * h; g.beginPath(); g.moveTo(X(I[0]), Y(I[0])); for (let i = 1; i < I.length; i++) g.lineTo(X(I[i]), Y(I[i])); if (I.length < 2) g.lineTo(X(I[0]) + .01, Y(I[0])); g.stroke(); }, K = '#0b0c0e', r = .073 * h; g.lineCap = g.lineJoin = 'round';
  L(K, .086 + e, 0, 3); L(K, .062 + e, 3, 4, 5); L(K, .086 + e, 0, 8); L(K, .062 + e, 8, 9, 10); L(K, .056 + e, 1, 6, 7); L(K, .056 + e, 1, 11, 12); L(K, .162 + e, 0, 1); g.fillStyle = K; g.beginPath(); g.arc(X(2), Y(2), r + e * h / 2, 0, 7); g.fill();
  L(p.s2, .046, 11, 12); L(p.t2, .064, 1, 11); L(p.s2, .056, 8, 9); L(p.b2, .086, 0, 8); L(p.k2, .056, 9, 10); if (p.tail) { g.strokeStyle = p.h; g.lineWidth = .055 * h; g.beginPath(); g.moveTo(X(2) - r * .6, Y(2) - r * .5); g.quadraticCurveTo(X(2) - r * 2, Y(2) - r * .7, X(2) - r * 2.3, Y(2) + r * (.9 + o[8] * 2)); g.stroke(); }
  L(p.t, .162, 0, 1); L(p.b, .15, 0); g.fillStyle = p.s; g.beginPath(); g.arc(X(2), Y(2), r, 0, 7); g.fill(); g.fillStyle = p.h; g.beginPath(); g.arc(X(2) - r * .06, Y(2) - r * .06, r * 1.06, PI * .78, PI * 1.94); g.fill();
  L(p.s, .056, 3, 4); L(p.b, .09, 0, 3); L(p.k, .062, 4, 5); L(K, .058 + e * .5, 1, 6, 7); L(p.s, .046, 6, 7); L(p.t, .064, 1, 6);
}
/* 絵の1まとめ：人の種類（gh＝2なら、さいごの2つは、すきとおった人）× 速さ × 16こま */
const atlas = (h, lv = [0, 1, 2], q = small() ? 2 : 1.5, men = MEN, gh = 2) => {
  const d = dpr(q), w = Math.ceil(h * 1.16 * d), hh = Math.ceil(h * 1.14 * d), nq = men.length + gh, c = document.createElement('canvas'), g = c.getContext('2d'), n = nq * lv.length, A = { h, n: men.length, ok: 0, w: h * 1.16, hh: h * 1.14, c }; c.width = w * PH; c.height = hh * n; let k = 0; const o = new Float32Array(N * 2);
  const one = () => { const t0 = performance.now(); while (k < n && performance.now() - t0 < 7) { const i = k % nq, l = k / nq | 0; for (let p = 0; p < (lv[l] ? PH : 1); p++) { const G = gait(p / PH * 2 * PI, lv[l], o), x = (p + .5) * w, y = (i * lv.length + l + 1) * hh - 2 * d; if (i < men.length) hito(g, G, h * d, x, y, men[i]); else body(g, G, h * d, x, y, ['#bfeee6', '', i - men.length]); } k++; } if (k < n) requestAnimationFrame(one); else { A.ok = 1; A.done?.(); kick(); } }; one();
  /* i 人の種類・l 速さの番号・ph 0〜1・x,y 足もと・s 大きさ・f 向き */
  A.put = (g, i, l, ph, x, y, s = 1, f = 1) => { const p = lv[l] ? (ph - Math.floor(ph)) * PH | 0 : 0, W = A.w * s, H = A.hh * s, sy = (i * lv.length + l) * hh; if (f > 0) g.drawImage(c, p * w, sy, w, hh, x - W / 2, y - H + 2, W, H); else { g.save(); g.translate(x, 0); g.scale(-1, 1); g.drawImage(c, p * w, sy, w, hh, -W / 2, y - H + 2, W, H); g.restore(); } }; return A;
};
const cvs = (c, m = 1.5) => { const b = c.getBoundingClientRect(), d = dpr(small() ? 2 : m), W = c.clientWidth || b.width, H = c.clientHeight || b.height; if (c.width !== Math.round(W * d) || c.height !== Math.round(H * d)) { c.width = Math.round(W * d); c.height = Math.round(H * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [g, W, H]; };
Object.assign(X, { wall: { k: -1, cur: -1, step() { }, card() { } }, stick, atlas, cvs, MEN, dk, GAME, wait });

/* ── 出来事の名前：3本の帯が、走る速さにあわせて流れる ── */
if (!slow && $('.tks')) { const T = $$('.tk').map((e, i) => { const p = $('p', e); p.innerHTML += p.innerHTML; return { p, x: 0, w: 0, d: i === 1 ? 1 : -1 }; }), b = $('.tks'); let v = 0; const fit = () => T.forEach(t => { t.w = t.p.scrollWidth / 2; }); FIT.push(fit); const run = (t, dt) => { if (!v || S.halt) return false; for (const t of T) { if (!t.w) continue; t.x = (t.x + t.d * dt * (46 + Math.abs(S.v) * 620)) % t.w; if (t.x > 0) t.x -= t.w; t.p.style.transform = `translate3d(${t.x.toFixed(1)}px,0,0)`; } return true; }; seen(b, x => { v = x; if (x) { fit(); kick(run); } }, { every: 1, m: '10% 0px' }); onHalt(h => { if (!h && v) kick(run); }); }
/* ── 0107番のとびら：見える所まで来たら、ゆっくり開く ── */
{ const k = $('#kc'); if (k && !slow) { let v = 0, a = 0; seen(k, x => { v = x; if (x) kick(op); }, { every: 1 }); const op = (t, dt) => { if (!v) return false; const r = k.getBoundingClientRect(), u = sm(.18, .62, (S.H - r.top) / S.H); a += (u - a) * (1 - Math.exp(-dt * 5)); k.style.setProperty('--op', a.toFixed(4)); return Math.abs(u - a) > .001 && !S.halt; }; addEventListener('scroll', () => { if (v) kick(op); }, { passive: true }); } }

const LAZY = [['#locker', './rooms.js?v=7e0aab60'], ['#locker', './heya.js?v=c9b3218d'], ['#saka', './saka.js?v=10b51573'], ['#machi', './machi.js?v=02eb09e4'], ['#dai32', './dai32.js?v=87f4b4d9'], ['#goal', './goal.js?v=e5fa5ef9']].map(([q, f]) => [$(q), f]);
// 近づいたら読みこむ。とちゅうへ飛んだ時は、通りすぎた章のぶんも読みこむ
const lazy = () => { let n = 0; for (const a of LAZY) if (a[0]) { n++; if (a[0].getBoundingClientRect().top < innerHeight * 2.6) { a[0] = null; import(a[1]).then(m => m.start?.(X)).catch(e => console.warn('読みこめない ' + a[1], e)); } } if (!n) removeEventListener('scroll', lazy); }; addEventListener('scroll', lazy, { passive: true }); lazy();

/* ── はじめる ── */
let rz = 0, lw = innerWidth, lh = innerHeight; const fitAll = () => { S.W = innerWidth; S.H = innerHeight; FIT.forEach(f => f()); kick(); }; addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { if (innerWidth === lw && small() && Math.abs(innerHeight - lh) < 130) return; lw = innerWidth; lh = innerHeight; fitAll(); }, 150); });
fitAll(); document.fonts?.ready.then(() => fitAll()); addEventListener('load', () => { fitBar(); if (!slow) setTimeout(load, 60); }); new ResizeObserver(() => { fitBar(); }).observe(document.body);
if (slow) { halt(true); $('#cordt').innerHTML = '動きを<br>つける'; ttl.style.opacity = 1; } else auto();
document.addEventListener('click', e => { const a = e.target.closest('a[href*="sims/gym-keiei"]'); if (a) ev('gym_play', { from: a.dataset.p || a.closest('section')?.id || 'x' }); });
if (new URLSearchParams(location.search).has('t')) window.Z = { S, D, P, put, halt, fit: fitAll, go: y => { R.style.scrollBehavior = 'auto'; scrollTo(0, y); }, to: (q, k = 0) => { R.style.scrollBehavior = 'auto'; scrollTo(0, $(q).getBoundingClientRect().top + scrollY + k * innerHeight); }, fr: () => fr.filter(Boolean).length, rdy: async (q, s = 45) => { const t = performance.now(); while (!$(q).classList.contains('rdy') && performance.now() - t < s * 1000) await wait(200); return $(q).className + ' ' + Math.round(performance.now() - t); } };
