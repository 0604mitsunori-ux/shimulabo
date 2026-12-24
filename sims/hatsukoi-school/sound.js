// 音：BGM（切れ目なくループ）・声（口の動きつき）・効果音（その場で合成）
const here = p => new URL(p, import.meta.url).href;
const get = (k, d) => { try { const v = localStorage.getItem(k); return v === null ? d : +v; } catch (e) { return d; } }, put = (k, v) => { try { localStorage.setItem(k, v); } catch (e) { } };
export class Sound {
  constructor() { this.on = get('hatsukoi:snd', 1); this.vo = get('hatsukoi:vo', 1); this.buf = new Map(); this.cur = null; this.name = ''; this.want = ''; this.v = null; this.duckT = 1; }
  // さいしょのタップで呼ぶ（スマホは、さわるまで音を出せない）
  start() { if (this.ac) { if (this.ac.state !== 'running') this.ac.resume(); return true; } const C = window.AudioContext || window.webkitAudioContext; if (!C) return false; const a = this.ac = new C(); this.out = a.createGain(); this.out.gain.value = this.on ? 1 : 0; const c = a.createDynamicsCompressor(); c.threshold.value = -10; c.ratio.value = 5; c.release.value = .2; this.out.connect(c); c.connect(a.destination); this.mus = a.createGain(); this.lp = a.createBiquadFilter(); this.lp.type = 'lowpass'; this.lp.frequency.value = 20000; this.mus.connect(this.lp); this.lp.connect(this.out); this.vog = a.createGain(); this.vog.gain.value = 1.25; this.vog.connect(this.out); this.fx = a.createGain(); this.fx.gain.value = .5; this.fx.connect(this.out);
    const d = a.createDelay(1), f = a.createGain(), w = a.createGain(); d.delayTime.value = .22; f.gain.value = .3; w.gain.value = .22; this.rev = a.createGain(); this.rev.connect(this.fx); this.rev.connect(d); d.connect(f); f.connect(d); d.connect(w); w.connect(this.fx); a.resume?.(); if (this.want) { const n = this.want; this.want = ''; this.bgm(n); } return true; }
  setOn(v) { this.on = v ? 1 : 0; put('hatsukoi:snd', this.on); if (this.ac) this.out.gain.setTargetAtTime(this.on, this.ac.currentTime, .05); }
  setVoice(v) { this.vo = v ? 1 : 0; put('hatsukoi:vo', this.vo); if (!v) this.hush(); }
  pause(v) { if (!this.ac) return; v ? this.ac.suspend() : this.ac.resume(); }
  load(p) { if (!this.ac) return Promise.reject(); if (!this.buf.has(p)) { const q = fetch(here(p)).then(r => { if (!r.ok) throw p; return r.arrayBuffer(); }).then(b => new Promise((ok, ng) => this.ac.decodeAudioData(b, ok, ng))); q.catch(() => this.buf.delete(p)); this.buf.set(p, q); } return this.buf.get(p); }
  drop(re) { for (const k of [...this.buf.keys()]) if (re.test(k)) this.buf.delete(k); }
  async bgm(n, { vol = .62, fade = 1.1 } = {}) {
    if (this.want === n) return; this.want = n; if (!this.ac) return; const a = this.ac, old = this.cur; const stop = () => { if (old) { old.g.gain.cancelScheduledValues(a.currentTime); old.g.gain.setTargetAtTime(0, a.currentTime, fade / 3); old.s.stop(a.currentTime + fade * 1.6); } }; if (!n) { stop(); this.cur = null; return; }
    try { this.loops ||= fetch(here('./bgm/loops.json')).then(r => r.json()); const [L, b] = await Promise.all([this.loops, this.load(`./bgm/${n}.m4a`)]); if (this.want !== n) return; stop(); const s = a.createBufferSource(), g = a.createGain(); s.buffer = b; if (L[n]) { s.loop = true; s.loopStart = L[n][0]; s.loopEnd = Math.min(b.duration, L[n][1]); } g.gain.value = 0; g.gain.setTargetAtTime(vol, a.currentTime + (old ? fade * .35 : 0), fade / 4); s.connect(g); g.connect(this.mus); s.start(a.currentTime + (old ? fade * .3 : 0)); this.cur = { s, g, n }; for (const k of [...this.buf.keys()]) if (/bgm/.test(k) && !k.includes('/' + n + '.')) this.buf.delete(k); } catch (e) { console.warn('bgm', n, e); }
  }
  duck(v) { if (this.ac) this.mus.gain.setTargetAtTime(v, this.ac.currentTime, .12); }
  muffle(v) { if (this.ac) this.lp.frequency.setTargetAtTime(v ? 420 : 20000, this.ac.currentTime, v ? .06 : .5); }
  // 声：{dur, done} を返す。鳴らせないときは null
  async voice(id, k) {
    this.hush(); if (!this.ac || !this.vo || !this.on) return null; const tk = this.vt = {}; let b; try { b = await this.load(`./voice/${id}/${k}.m4a`); } catch (e) { return null; } if (this.vt !== tk) return null; const a = this.ac, s = a.createBufferSource(); s.buffer = b;
    if (!b.env) { const d = b.getChannelData(0), h = Math.floor(b.sampleRate / 50), n = Math.floor(d.length / h), e = b.env = new Float32Array(n); let m = 1e-4; for (let i = 0; i < n; i++) { let q = 0; for (let j = 0; j < h; j += 3) { const z = d[i * h + j]; q += z * z; } e[i] = Math.sqrt(q / h * 3); m = Math.max(m, e[i]); } for (let i = 0; i < n; i++) e[i] = Math.min(1, e[i] / m * 1.5); }
    const g = a.createGain(); s.connect(g); g.connect(this.vog); this.duck(.5); s.start(); const v = this.v = { s, g, t0: a.currentTime, env: b.env, dur: b.duration, id }; v.done = new Promise(r => { s.onended = () => { if (this.v === v) { this.v = null; this.duck(1); } r(); }; }); return v;
  }
  hush() { this.vt = null; const v = this.v; if (v) { this.v = null; v.g.gain.setTargetAtTime(0, this.ac.currentTime, .03); v.s.stop(this.ac.currentTime + .15); this.duck(1); } }
  level(id) { const v = this.v; if (!v || (id && v.id !== id)) return 0; return v.env[Math.floor((this.ac.currentTime - v.t0) * 50)] || 0; }
  // 効果音
  tone(f, t, len, v, type = 'sine', to = 0, rev = 1) { const a = this.ac, o = a.createOscillator(), g = a.createGain(), T = a.currentTime + t; o.type = type; o.frequency.setValueAtTime(f, T); if (to) o.frequency.exponentialRampToValueAtTime(to, T + len); g.gain.setValueAtTime(0, T); g.gain.linearRampToValueAtTime(v, T + .006); g.gain.exponentialRampToValueAtTime(.0001, T + len); o.connect(g); g.connect(rev ? this.rev : this.fx); o.start(T); o.stop(T + len + .03); }
  noise(t, len, v, f, q = 1, to = 0, type = 'bandpass') { const a = this.ac, T = a.currentTime + t; if (!this.nz) { const b = this.nz = a.createBuffer(1, a.sampleRate, a.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; } const s = a.createBufferSource(), g = a.createGain(), l = a.createBiquadFilter(); s.buffer = this.nz; s.loop = true; l.type = type; l.frequency.setValueAtTime(f, T); if (to) l.frequency.exponentialRampToValueAtTime(to, T + len); l.Q.value = q; g.gain.setValueAtTime(0, T); g.gain.linearRampToValueAtTime(v, T + Math.min(.02, len * .2)); g.gain.exponentialRampToValueAtTime(.0001, T + len); s.connect(l); l.connect(g); g.connect(this.fx); s.start(T, Math.random() * .5); s.stop(T + len + .03); }
  se(n, x = 0) {
    if (!this.ac || !this.on || this.ac.state !== 'running') return; const T = (...a) => this.tone(...a), N = (...a) => this.noise(...a), m = k => 440 * 2 ** ((k - 69) / 12);
    if (n === 'tap') { T(1250, 0, .06, .10, 'triangle', 900, 0); } else if (n === 'type') { N(0, .018, .05, 3200, 2); } else if (n === 'sel') { T(m(79), 0, .10, .16, 'triangle'); T(m(84), .05, .16, .14, 'triangle'); }
    else if (n === 'pen') { for (let i = 0; i < (x || 3); i++) N(i * .13, .12, .30, 2600 + Math.random() * 1200, 1.3, 1900 + Math.random() * 1500); }
    else if (n === 'best') { [76, 79, 83, 88, 91].forEach((k, i) => T(m(k), i * .06, .5, .17, 'triangle')); T(m(100), .32, .7, .07); T(m(103), .38, .7, .05); }
    else if (n === 'good') { [76, 81, 84].forEach((k, i) => T(m(k), i * .07, .32, .16, 'triangle')); } else if (n === 'weak') { T(m(67), 0, .16, .13, 'triangle'); T(m(66), .14, .26, .12, 'triangle'); }
    else if (n === 'bad') { T(320, 0, .55, .26, 'sawtooth', 58, 0); T(m(43), .5, .5, .3, 'sine', m(36), 0); N(.5, .25, .22, 240, .8); } else if (n === 'boing') { for (let i = 0; i < 5; i++) T(180 + (i % 2) * 190, i * .055, .09, .15, 'triangle', 0, 0); }
    else if (n === 'beat') { T(68, 0, .16, .95, 'sine', 40, 0); T(56, .19, .20, .62, 'sine', 34, 0); } else if (n === 'pop') { T(520, 0, .09, .22, 'sine', 980, 0); } else if (n === 'send') { T(700, 0, .07, .16, 'sine', 1200, 0); T(1200, .06, .10, .13, 'sine', 1500, 0); }
    else if (n === 'page') { N(0, .26, .22, 900, .7, 3400); } else if (n === 'board') { N(0, .42, .26, 300, .6, 900); T(90, .34, .14, .5, 'sine', 50, 0); } else if (n === 'stamp') { T(130, 0, .16, .8, 'sine', 46, 0); N(0, .09, .36, 700, .7); }
    else if (n === 'shutter') { N(0, .03, .5, 4200, 1); N(.07, .05, .4, 2600, 1); } else if (n === 'up') { [72, 76, 79, 84].forEach((k, i) => T(m(k), i * .05, .34, .13, 'triangle')); }
    else if (n === 'chime') { [[76, 0], [72, .62], [74, 1.24], [67, 1.86], [67, 3.0], [74, 3.62], [76, 4.24], [72, 4.86]].slice(0, x || 8).forEach(([k, t]) => { T(m(k), t, 1.6, .15); T(m(k + 12), t, .9, .035); T(m(k) * 2.76, t, .35, .02); }); }
    else if (n === 'hit') { T(m(88), 0, .22, .2, 'triangle'); T(m(95), .04, .3, .12, 'triangle'); } else if (n === 'miss') { T(m(58), 0, .16, .14, 'square', m(54), 0); } else if (n === 'boom') { N(0, 1.1, .5, 180, .5, 60, 'lowpass'); N(.05, .8, .10, 3800, .6, 1500); }
  }
}
