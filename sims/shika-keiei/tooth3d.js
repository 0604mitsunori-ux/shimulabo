// 歯の3D。題名の「ひびの入った歯」と、治療の説明。 const k = new ToothView(el); k.show('crown', 1); k.start(); k.stop();
// three は使わない（題名の画面を早く出すため）。歯の形を3Dの表に1回だけ焼き、あとは光線をたどって描く。外の素材は使わない
import { VS, BAKE, POST, frag, KS } from './tooth3d-glsl.js';
const { sin, cos, min, max, abs, sqrt, PI } = Math, cl = (x, a = 0, b = 1) => min(b, max(a, x)), ease = x => x * x * (3 - 2 * x), sm = (a, b, x) => ease(cl((x - a) / (b - a)));
/* yaw/pitch=はじめの向き d=遠さ t=見る高さ hx,hy=絵の大きさの半分 sw=ゆれる幅 lim=回せる角度 dur=1回の長さ（秒） still=止め絵の進みぐあい */
const V = {
  crack: { yaw: -.42, pitch: .10, d: 5.4, t: -.15, hx: .56, hy: 1.26, free: 1, spin: .085 },
  healthy: { yaw: .30, pitch: .30, d: 6.2, t: -.25, hx: 1.70, hy: 1.15, sw: .30, lim: 1.1, dur: 0, lab: [['エナメル質', .12, .62, .46, 1], ['歯ぐき', -.95, -.32, .62, -1]] },
  caries: { yaw: .20, pitch: .24, d: 6.2, t: -.50, hx: 1.70, hy: 1.42, sw: .16, lim: .8, dur: 7, lab: [['むし歯', .10, .55, 0, 1], ['神経', -.02, .08, 0, -1], ['骨', .55, -1.12, .17, 1]] },
  filling: { yaw: .20, pitch: .28, d: 6.4, t: -.15, hx: 1.70, hy: 1.75, sw: .14, lim: .8, dur: 6, lab: [['白いつめ物', .05, .62, 0, -1], ['光で固める', .20, 1.16, .20, 1]] },
  crown: { yaw: .30, pitch: .26, d: 6.6, t: -.05, hx: 1.70, hy: 1.85, sw: .20, lim: 1.1, dur: 6, lab: [['かぶせ物', .32, 1.55, .3, 1, 1.02, .25, .78], ['けずった歯', -.18, .30, .36, -1, 0, 0, 0, .66]] },
  silver: { yaw: .30, pitch: .30, d: 6.6, t: -.05, hx: 1.70, hy: 1.85, sw: .20, lim: 1.1, dur: 6, lab: [['銀歯', .32, 1.55, .3, 1, 1.02, .25, .78]] },
  root: { yaw: .16, pitch: .20, d: 6.6, t: -.05, hx: 1.70, hy: 1.85, sw: .12, lim: .7, dur: 9, lab: [['神経の管', -.265, -.62, 0, -1], ['根の先', .38, -1.22, 0, 1]] },
  implant: { yaw: .20, pitch: .22, d: 7.0, t: .10, hx: 1.70, hy: 2.05, sw: .16, lim: .8, dur: 8.5, lab: [['チタンのねじ', .16, .85, .1, 1, 1.55, .03, .42], ['骨', -.62, -1.20, 0, -1]] },
  scaling: { yaw: .10, pitch: .20, d: 6.0, t: -.10, hx: 1.70, hy: 1.20, sw: .12, lim: .9, dur: 7, lab: [['歯石', .70, .12, .55, 1]] },
  perio: { yaw: .26, pitch: .18, d: 6.2, t: -.50, hx: 1.70, hy: 1.42, sw: .16, lim: .8, dur: 7, lab: [['歯石', -.20, .02, .5, -1], ['へっていく骨', .56, -.75, .17, 1]] },
  whitening: { yaw: 0, pitch: -.02, d: 6.0, t: .05, z: .5, hx: 1.80, hy: .80, sw: .26, lim: .9, dur: 6 },
  aligner: { yaw: .10, pitch: -.06, d: 6.0, t: -.12, z: .5, hx: 1.80, hy: .95, sw: .26, lim: .9, dur: 8 },
  denture: { yaw: .22, pitch: .42, d: 6.4, t: .20, z: .4, hx: 1.70, hy: 1.45, sw: .24, lim: 1.1, dur: 6, lab: [['入れ歯', 1.05, .92, .9, 1, .95, .12, .72], ['歯のない歯ぐき', -.8, -.62, 1.0, -1]] },
};
const STILL = { crown: .52, silver: .52, implant: .56, root: .62, aligner: .55, whitening: .5, denture: .5, filling: .6, scaling: .5, perio: .85, caries: .85, healthy: 1 };
/* 歯ならび（中央から 前歯2・糸切り歯・小臼歯2・大臼歯1 を左右に） */
const TW = [.425, .335, .385, .355, .355, .505], TS = [[.525, .57, .56, 1], [.414, .50, .50, 1], [.475, .575, .58, 2], [.326, .565, .42, 1e-9], [.326, .545, .42, 0], [.463, .55, .50, 0]];
const BAD = [[.16, .05, .07, .02], [-.42, -.09, -.12, -.05], [.34, .10, .10, .09], [-.22, -.03, .06, -.03], [.16, .04, -.05, .02], [0, 0, 0, 0], [-.30, .07, -.10, .05], [.36, -.08, .13, -.04], [-.26, .12, -.12, .07], [.26, -.04, .05, -.03], [-.12, .03, .04, 0], [0, 0, 0, 0]];
function archUniform(crook) {
  const A = 1.40, B = 1.95, a = new Float32Array(48), b = new Float32Array(48), c = new Float32Array(48); const N = 400, L = [0]; for (let i = 1; i <= N; i++) { const f = (i - .5) / N * PI / 2; L[i] = L[i - 1] + sqrt((A * cos(f)) ** 2 + (B * sin(f)) ** 2) * PI / 2 / N; }
  const at = s => { let i = 1; while (i < N && L[i] < s) i++; return i / N * PI / 2; }; let s = 0;
  for (let k = 0; k < 6; k++) { const f = at(s + TW[k] / 2); s += TW[k]; for (const sg of [1, -1]) { const i = sg > 0 ? k : 6 + k, j = i * 4, q = BAD[i], x = sg * A * sin(f), z = 1.2 - B * (1 - cos(f)), nx = x / (A * A), nz = B * cos(f) / (B * B), an = Math.atan2(nx, nz); const sn = sin(an), cs = cos(an); a[j] = x + sn * q[1] * crook; a[j + 1] = z + cs * q[1] * crook; a[j + 2] = an + q[0] * crook; b[j] = TS[k][3] < 1e-6 ? 0 : TS[k][3]; b[j + 2] = q[2] * crook; b[j + 3] = q[3] * crook; c.set(TS[k].slice(0, 3), j); } }
  return [a, b, c];
}

export class ToothView {
  constructor(el) {
    this.el = el; this.ok = true; this.k = 'crack'; this.p = 0; this.tp = .5; this.t = 0; this.run = false; this.vis = true; this.yaw = 0; this.pit = 0; this.vy = 0; this.idle = 9; this.fd = 0; this.q = 1; this.sf = { top: 0, bottom: 0, left: 0, right: 0 }; this.P = {}; this.s = { ms: 0, fps: 0 }; this.n = 0;
    if (getComputedStyle(el).position === 'static') el.style.position = 'relative'; const h = this.host = document.createElement('div'); h.style.cssText = 'position:absolute;inset:0;overflow:hidden;background:radial-gradient(90% 80% at 50% 42%,#0f2f35,#040b11 80%);touch-action:pan-y;cursor:grab;user-select:none;-webkit-user-select:none';
    const c = this.cv = document.createElement('canvas'); c.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;display:block'; this.lb = document.createElement('div'); this.lb.style.cssText = 'position:absolute;inset:0;pointer-events:none;font:800 14px/1.3 "M PLUS Rounded 1c","Hiragino Maru Gothic ProN","Yu Gothic UI",sans-serif;color:#eafbf6'; h.append(c, this.lb); el.append(h);
    this.touch = matchMedia('(pointer:coarse)').matches; this.calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
    try { const g = this.g = c.getContext('webgl2', { antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance' }); if (!g) throw 0; const x = g.getExtension('WEBGL_debug_renderer_info'); this.gpu = String(x ? g.getParameter(x.UNMASKED_RENDERER_WEBGL) : ''); } catch { this.ok = false; h.remove(); this.ready = Promise.resolve(this); return; }
    this.lite = globalThis.TOOTH3D_LITE ?? /basic render|swiftshader|llvmpipe|softpipe|software|\bwarp\b/i.test(this.gpu); c.addEventListener('webglcontextlost', e => { e.preventDefault(); this.dead = 1; }); c.addEventListener('webglcontextrestored', () => { this.dead = 0; this.P = {}; this._init(); const k = this.nk || this.k; this.nk = ''; this.n = 1; this.show(k, this.tp); });
    this._input(); this.ro = new ResizeObserver(() => { this._size(); this._wake(); }); this.ro.observe(el); document.addEventListener('visibilitychange', this.vc = () => { this.vis = !document.hidden; this._wake(); });
    this._init(); this.ready = this._need('crack').then(() => { this._wake(); return this; });
  }
  _sh(t, s) { const g = this.g, x = g.createShader(t); g.shaderSource(x, s); g.compileShader(x); return x; }
  _prog(fs) { const g = this.g, p = g.createProgram(), a = this._sh(g.VERTEX_SHADER, VS), b = this._sh(g.FRAGMENT_SHADER, fs); g.attachShader(p, a); g.attachShader(p, b); g.linkProgram(p); return { p, a, b, u: {} }; }
  _fin(P) { const g = this.g; if (P.done) return P; if (!g.getProgramParameter(P.p, g.LINK_STATUS) && !g.isContextLost()) { const m = g.getShaderInfoLog(P.b) || g.getProgramInfoLog(P.p); console.warn('歯の3D ' + m); P.bad = 1; } P.done = 1; const n = g.getProgramParameter(P.p, g.ACTIVE_UNIFORMS) || 0; for (let i = 0; i < n; i++) { const a = g.getActiveUniform(P.p, i), k = a.name.replace('[0]', ''); P.u[k] = g.getUniformLocation(P.p, a.name); } return P; }
  /* 裏で組み立て、できたら知らせる */
  _need(k) { const P = this.P[k] ||= this._prog(frag(k)); return P.pr ||= new Promise(r => { const e = this.g.getExtension('KHR_parallel_shader_compile'), f = () => { if (this.dead) return r(P); if (P.done || !e || this.g.getProgramParameter(P.p, e.COMPLETION_STATUS_KHR)) { this._fin(P); r(P); } else { this.g.flush(); setTimeout(f, 25); } }; this.g.flush(); setTimeout(f, 0); }); } // 止まっている間は、flush しないと組み立てが始まらない
  _init() {
    const g = this.g, fl = g.getExtension('EXT_color_buffer_float') || g.getExtension('EXT_color_buffer_half_float'); g.getExtension('OES_texture_float_linear'); this.va = g.createVertexArray(); g.bindVertexArray(this.va); this.hdr = !!fl && !this.lite; const N = this.N = this.lite ? 56 : this.touch ? 80 : 104, X = N * 2, Y = Math.round(N * 2.6 / 1.7), F = fl ? g.RGBA16F : g.RGBA8;
    const tx = this.vol = g.createTexture(); g.bindTexture(g.TEXTURE_3D, tx); g.texStorage3D(g.TEXTURE_3D, 1, F, X, Y, N); for (const [a, b] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_R, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_3D, a, b); this.dim = [X, Y, N]; this.flt = !!fl;
    if (!fl) { this.ok = false; return; } const P = this._fin(this._prog(BAKE)), fb = g.createFramebuffer(); g.bindFramebuffer(g.FRAMEBUFFER, fb); g.viewport(0, 0, X, Y); g.useProgram(P.p); g.uniform3f(P.u.uN, X, Y, N); for (let z = 0; z < N; z++) { g.framebufferTextureLayer(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, tx, 0, z); g.uniform1f(P.u.uZ, z); g.drawArrays(g.TRIANGLES, 0, 3); } g.bindFramebuffer(g.FRAMEBUFFER, null); g.deleteFramebuffer(fb);
    this.po = this._prog(POST); this.fb = g.createFramebuffer(); this.tw = this.th = 0; this._size();
  }
  _size() {
    const w = this.el.clientWidth, h = this.el.clientHeight; if (!w || !h || !this.ok) return; this.w = w; this.h = h; const d = min(devicePixelRatio || 1, 2), W = Math.round(w * d), H = Math.round(h * d); if (this.cv.width !== W || this.cv.height !== H) { this.cv.width = W; this.cv.height = H; }
    const cap = this.lite ? sqrt(70000 / (w * h)) : min(d, this.touch ? 1.35 : 1.5) * this.q, tw = max(64, Math.round(w * cap)), th = max(64, Math.round(h * cap)); if (tw === this.tw && th === this.th) return; const g = this.g; this.tw = tw; this.th = th; if (this.im) g.deleteTexture(this.im); const t = this.im = g.createTexture(); g.bindTexture(g.TEXTURE_2D, t); const lv = this.hdr ? 6 : 1; g.texStorage2D(g.TEXTURE_2D, lv, this.hdr ? g.RGBA16F : g.RGBA8, tw, th); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, this.hdr ? g.LINEAR_MIPMAP_LINEAR : g.LINEAR); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MAG_FILTER, g.LINEAR); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE); g.bindFramebuffer(g.FRAMEBUFFER, this.fb); g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, t, 0); g.bindFramebuffer(g.FRAMEBUFFER, null);
  }
  _input() {
    const c = this.host; let d = null; c.addEventListener('pointerdown', e => { d = [e.clientX, e.clientY]; c.setPointerCapture?.(e.pointerId); c.style.cursor = 'grabbing'; }); const up = () => { d = null; c.style.cursor = 'grab'; }; c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up);
    c.addEventListener('pointermove', e => { if (!d) return; const x = (e.clientX - d[0]) / 170, y = (e.clientY - d[1]) / 260; d = [e.clientX, e.clientY]; this.yaw -= x; this.vy = -x; this.pit = cl(this.pit + y, -.5, .6); this.idle = 0; this._wake(); });
  }
  /* ── 外から使うもの ── */
  show(k, p = 1) {
    if (!KS.includes(k)) k = 'healthy'; this.tp = cl(+p || 0); if (k === this.nk) { this._wake(); return this; } this.nk = k; if (!this.ok) return this; const go = () => { if (this.nk !== k) return; this.k = k; this.yaw = this.pit = this.vy = 0; this.idle = 9; this.t0 = this.t; this.p = k === 'crack' ? this.p * 0 : 0; this.fd = 0; this.still = this.lite || this.calm; if (this.still) this.p = k === 'crack' ? this.tp : STILL[k] * this.tp; this._labels(); this._wake(); };
    if (this.k === k && !this.n) { go(); this.fd = 0; } else { this.out = 1; const pd = this.pd = this._need(k).then(() => { if (this.pd === pd) this.pd = null; this.out = 0; go(); }); } return this;
  }
  safe(o = {}) { this.sf = { top: 0, bottom: 0, left: 0, right: 0, ...o }; this._wake(); return this; }
  start() { this.run = true; this._size(); this._wake(); return this; }
  stop() { this.run = false; cancelAnimationFrame(this.rq); this.rq = 0; return this; }
  stats() { return { kind: this.k, w: this.tw, h: this.th, ...this.s, q: this.q, gpu: this.gpu, lite: this.lite }; }
  dispose() { this.stop(); this.ro?.disconnect(); document.removeEventListener('visibilitychange', this.vc); this.g?.getExtension('WEBGL_lose_context')?.loseContext(); this.host.remove(); this.ok = false; }
  shot(w, h) { const a = [this.w, this.h, this.q]; this._draw(); return this.cv.toDataURL('image/jpeg', .92); }
  _wake() { if (this.run && this.vis && this.ok && !this.rq && !this.dead) { this.lt = 0; this.rq = requestAnimationFrame(t => this._tick(t)); } }
  _tick(now) {
    this.rq = 0; if (!this.run || !this.vis || !this.ok || this.dead) return; const dt = this.lt ? cl((now - this.lt) / 1000, 0, .1) : .016; if (this.lt && !this.still) { const m = now - this.lt; this.s.ms = this.s.ms ? this.s.ms * .92 + m * .08 : m; this.s.fps = 1000 / this.s.ms; if (++this.n % 24 === 0 && !this.lite) { const q = this.q; if (this.s.ms > 30 && q > .42) this.q = max(.42, q * .86); else if (this.s.ms < 17.6 && q < 1 && !this.held) this.q = min(1, q * 1.08); if (q !== this.q) { if (this.q < q) this.held = 1; this._size(); } } } else this.n++;
    this.lt = now; this._step(this.still ? 0 : dt); this._draw(); if (!this.still || this.out || this.idle < .5) this.rq = requestAnimationFrame(t => this._tick(t)); else if (this.fd < 1) { this.fd = 1; this._draw(); }
  }
  _step(dt) {
    this.t += dt; this.idle += dt; const v = V[this.k]; this.fd = this.out ? max(0, this.fd - dt * 5) : min(1, this.fd + dt * 2.6); if (this.idle > .05) this.vy *= Math.exp(-dt * 3.5); if (this.idle > .05) this.yaw += this.vy * dt * 30; if (!v.free) { const L = v.lim || .8; this.yaw = cl(this.yaw, -L, L); if (this.idle > 2.5) { this.yaw *= Math.exp(-dt * .8); this.pit *= Math.exp(-dt * .8); } } else if (this.idle > 3) this.pit *= Math.exp(-dt * .6);
    if (this.still) return; if (this.k === 'crack') { this.p += (this.tp - this.p) * (1 - Math.exp(-dt * .9)); return; } const D = v.dur; if (!D) { this.p = this.tp; return; } const T = (this.t - this.t0) % (D + 3.2); this.p = cl((T - .5) / D) * this.tp; if (this.t - this.t0 > 1 && T < .35) this.fd = min(this.fd, .15 + T * 2.4); if (T > D + 2.9) this.fd = max(.15, 1 - (T - D - 2.9) * 2.9);
  }
  _cam() {
    const v = V[this.k], sp = v.free ? this.t * v.spin : (v.sw || 0) * sin(this.t * .33), y = v.yaw + sp + this.yaw, p = cl(v.pitch + this.pit + (v.free ? .05 * sin(this.t * .4) : 0), -.75, 1.0), z = v.z || 0; const F = [-sin(y) * cos(p), -sin(p), -cos(y) * cos(p)], X = [cos(y), 0, -sin(y)], Y = [F[2] * X[1] - F[1] * X[2], F[0] * X[2] - F[2] * X[0], F[1] * X[0] - F[0] * X[1]]; const bob = v.free ? .035 * sin(this.t * .8) : 0, C = [-F[0] * v.d, v.t - F[1] * v.d - bob, z - F[2] * v.d]; const uF = .30;
    const { w, h, sf } = this, sx = max(.2, (w - sf.left - sf.right) / h), sy = max(.2, (h - sf.top - sf.bottom) / h), W = v.d * uF, zoom = max(v.hx / W / sx, v.hy / W / sy) * 1.05, ox = ((sf.left + w - sf.right) - w) / h, oy = -((sf.top + h - sf.bottom) - h) / h; return this.C = { F, X, Y, C, uF, zoom, ox, oy };
  }
  _draw() {
    const g = this.g, P = this.P[this.k]; if (!P?.done || P.bad || this.dead || !this.tw) return; if (!this.po.done) this._fin(this.po); const c = this._cam(), u = P.u; g.bindVertexArray(this.va); g.bindFramebuffer(g.FRAMEBUFFER, this.fb); g.viewport(0, 0, this.tw, this.th); g.useProgram(P.p); g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_3D, this.vol); g.uniform1i(u.uV, 0); g.uniform2f(u.uR, this.tw, this.th); g.uniform4f(u.uS, c.ox, c.oy, c.zoom, 0); g.uniform3fv(u.uCam, c.C); g.uniform3fv(u.uX, c.X); g.uniform3fv(u.uY, c.Y); g.uniform3fv(u.uZ, c.F); g.uniform3f(u.uHT, .5 / this.N, .5 / this.dim[1], .5 / this.N); g.uniform1f(u.uT, this.t); g.uniform1f(u.uP, this.p); g.uniform1f(u.uF, c.uF);
    if (u.uA) { const [a, b, d] = archUniform(this.k === 'aligner' ? 1 - sm(.24, .92, this.p) : 0); g.uniform4fv(u.uA, a); g.uniform4fv(u.uB, b); g.uniform4fv(u.uC, d); } g.drawArrays(g.TRIANGLES, 0, 3);
    const Q = this.po.u; g.bindFramebuffer(g.FRAMEBUFFER, null); g.viewport(0, 0, this.cv.width, this.cv.height); g.useProgram(this.po.p); g.bindTexture(g.TEXTURE_2D, this.im); if (this.hdr) g.generateMipmap(g.TEXTURE_2D); g.uniform1i(Q.uI, 0); g.uniform2f(Q.uR, this.tw, this.th); g.uniform2f(Q.uW, this.cv.width, this.cv.height); g.uniform1f(Q.uFd, this.fd); g.uniform1f(Q.uT, this.t); g.uniform1f(Q.uBl, this.hdr ? 1 : 0); g.drawArrays(g.TRIANGLES, 0, 3); this._place();
  }
  /* 名札（線でむすぶ） */
  _labels() { const L = V[this.k].lab || []; this.lb.replaceChildren(...L.flatMap(l => { const a = document.createElement('span'), b = document.createElement('i'); a.textContent = l[0]; a.style.cssText = 'position:absolute;left:0;top:0;white-space:nowrap;background:rgba(4,20,24,.72);border:1.5px solid rgba(143,224,205,.75);border-radius:999px;padding:3px 12px 4px'; b.style.cssText = 'position:absolute;left:0;top:0;height:1.5px;background:rgba(143,224,205,.85);transform-origin:0 50%'; return [b, a]; })); this.ls = L; if (this.k === 'aligner') { const a = document.createElement('span'); a.style.cssText = 'position:absolute;left:50%;transform:translateX(-50%);background:rgba(4,20,24,.72);border-radius:999px;padding:5px 18px 6px;font-size:18px;white-space:nowrap'; this.lb.append(a); this.mo = a; } else this.mo = null; }
  _pos(x, y, z) { const c = this.C, d = [x - c.C[0], y - c.C[1], z - c.C[2]], m = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], k = m(d, c.F) * c.uF, X = m(d, c.X) / k / c.zoom + c.ox, Y = m(d, c.Y) / k / c.zoom + c.oy; return [(X * this.h + this.w) / 2, (this.h - Y * this.h) / 2]; }
  _place() {
    if (!this.ls) return; const E = this.lb.children, p = this.p; this.lb.style.opacity = this.fd; this.ls.forEach((l, i) => { const up = l[5] ? l[5] * (1 - sm(l[6], l[7], p)) : 0, [x, y] = this._pos(l[1], l[2] - (l[5] ? l[5] - up : 0), l[3]), s = l[4], b = E[i * 2], a = E[i * 2 + 1], aw = a.offsetWidth || 90, X = s > 0 ? min(this.w - aw - 10, x + max(46, this.w * .10)) : max(10, x - max(46, this.w * .10) - aw), Y = y - 30, ex = s > 0 ? X : X + aw, dx = ex - x, dy = Y + 14 - y; a.style.opacity = b.style.opacity = l[8] ? 1 - sm(l[8], l[8] + .08, p) : 1; a.style.transform = `translate(${X}px,${Y}px)`; b.style.width = sqrt(dx * dx + dy * dy) + 'px'; b.style.transform = `translate(${x}px,${y}px) rotate(${Math.atan2(dy, dx)}rad)`; });
    if (this.mo) { this.mo.textContent = `${Math.max(1, Math.round(1 + 23 * sm(.24, .92, p)))}か月め`; this.mo.style.top = this.sf.top + 14 + 'px'; }
  }
}
