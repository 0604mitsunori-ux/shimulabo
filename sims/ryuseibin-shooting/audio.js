// 流星便：効果音と曲（音のファイルは使わず、その場で鳴らす。曲もこのゲームのために作ったもの）
let ac, out, music, fxBus, rev, noiseBuf, on = true, timer = 0, next = 0, step = 0, song = null, stageNo = 1, boss = false;
const mtof = n => 440 * 2 ** ((n - 69) / 12);
export const Sound = {
  get on() { return on; },
  init() {
    if (ac) { ac.resume(); return; } const A = window.AudioContext || window.webkitAudioContext; if (!A) return;
    ac = new A(); out = ac.createDynamicsCompressor(); out.threshold.value = -16; out.ratio.value = 5; const m = this.master = ac.createGain(); m.gain.value = on ? 0.8 : 0; out.connect(m); m.connect(ac.destination);
    music = ac.createGain(); music.gain.value = 0.5; music.connect(out); fxBus = ac.createGain(); fxBus.gain.value = 0.62; fxBus.connect(out);
    const L = ac.sampleRate * 2; noiseBuf = ac.createBuffer(1, L, ac.sampleRate); const d = noiseBuf.getChannelData(0); for (let i = 0; i < L; i++) d[i] = Math.random() * 2 - 1;
    rev = ac.createConvolver(); const ir = ac.createBuffer(2, ac.sampleRate * 2.4, ac.sampleRate); for (let c = 0; c < 2; c++) { const x = ir.getChannelData(c); for (let i = 0; i < x.length; i++) x[i] = (Math.random() * 2 - 1) * (1 - i / x.length) ** 3; } rev.buffer = ir; const rg = ac.createGain(); rg.gain.value = 0.32; rev.connect(rg); rg.connect(out); music.connect(rev);
  },
  toggle(v) { on = v === undefined ? !on : v; if (this.master) this.master.gain.setTargetAtTime(on ? 0.8 : 0, ac.currentTime, 0.03); return on; },
  suspend(v) { if (ac) v ? ac.suspend() : ac.resume(); },
  tone(type, f0, f1, t, vol, { a = 0.004, delay = 0, bus, lp } = {}) { if (!ac || !on) return; const n = ac.currentTime + delay, o = ac.createOscillator(), g = ac.createGain(); o.type = type; o.frequency.setValueAtTime(f0, n); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), n + t); g.gain.setValueAtTime(0.0001, n); g.gain.linearRampToValueAtTime(vol, n + a); g.gain.exponentialRampToValueAtTime(0.0001, n + t); let e = g; if (lp) { e = ac.createBiquadFilter(); e.type = 'lowpass'; e.frequency.value = lp; g.connect(e); } o.connect(g); e.connect(bus || fxBus); o.start(n); o.stop(n + t + 0.05); },
  noise(f0, f1, t, vol, { q = 0.8, type = 'lowpass', delay = 0, wet = 0, bus } = {}) { if (!ac || !on) return; const n = ac.currentTime + delay, s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = noiseBuf; s.loop = true; f.type = type; f.Q.value = q; f.frequency.setValueAtTime(f0, n); f.frequency.exponentialRampToValueAtTime(Math.max(30, f1), n + t); g.gain.setValueAtTime(vol, n); g.gain.exponentialRampToValueAtTime(0.0001, n + t); s.connect(f); f.connect(g); g.connect(bus || fxBus); if (wet) { const w = ac.createGain(); w.gain.value = wet; g.connect(w); w.connect(rev); } s.start(n, Math.random()); s.stop(n + t + 0.05); },
  shot(w) { if (w === 1) { this.tone('sine', 210, 60, 0.16, 0.2); this.noise(1400, 200, 0.12, 0.1); } else { this.tone('square', 1250 + Math.random() * 90, 330, 0.07, 0.030, { lp: 3200 }); this.tone('sine', 640, 170, 0.08, 0.06); } },
  laser() { this.tone('sawtooth', 190 + Math.random() * 8, 186, 0.11, 0.045, { lp: 1500, a: 0.02 }); },
  hit() { this.noise(5200, 1800, 0.045, 0.07, { type: 'bandpass', q: 1.4 }); },
  boom(s = 1) { this.noise(900 + 1300 / s, 60, 0.35 + s * 0.17, 0.26 + Math.min(0.42, s * 0.07), { wet: 0.4 }); this.tone('sine', 130 / Math.sqrt(s), 28, 0.32 + s * 0.11, 0.32 + Math.min(0.3, s * 0.05)); },
  hurt() { this.tone('sawtooth', 320, 70, 0.4, 0.2, { lp: 1200 }); this.noise(3000, 200, 0.3, 0.26); },
  pick() { [76, 81, 88].forEach((n, i) => this.tone('triangle', mtof(n), mtof(n), 0.2, 0.13, { delay: i * 0.055 })); },
  swing() { this.noise(300, 3600, 0.5, 0.18, { type: 'bandpass', q: 1.2, wet: 0.5 }); [69, 76, 81, 85].forEach((n, i) => this.tone('sine', mtof(n), mtof(n + 0.2), 0.4, 0.09, { delay: 0.05 + i * 0.06 })); },
  well() { this.tone('sine', 420, 34, 1.5, 0.42, { a: 0.05 }); this.noise(200, 1500, 1.4, 0.13, { type: 'bandpass', q: 3, wet: 0.6 }); },
  wellEnd() { this.boom(4); this.tone('sine', 60, 260, 0.25, 0.3); },
  warn() { for (let i = 0; i < 3; i++) { this.tone('square', 520, 520, 0.24, 0.07, { delay: i * 0.56, lp: 1800 }); this.tone('square', 392, 392, 0.24, 0.07, { delay: i * 0.56 + 0.28, lp: 1800 }); } },
  ui() { this.tone('triangle', 880, 1320, 0.09, 0.12); },
  zap() { this.noise(7000, 900, 0.28, 0.22, { type: 'highpass' }); this.tone('sawtooth', 1400, 90, 0.2, 0.09); },
  // ---- 曲：面ごとに調と速さと音色を変え、ボスでは短い音階で追いこむ ----
  play(stage, isBoss = false) { stageNo = stage; boss = isBoss; song = SONG[isBoss ? 'b' : stage]; step = 0; if (!ac) return; next = ac.currentTime + 0.08; clearInterval(timer); timer = setInterval(sched, 60); music.gain.cancelScheduledValues(ac.currentTime); music.gain.setTargetAtTime(0.5, ac.currentTime, 0.2); },
  stop(t = 0.6) { if (!ac) return; music.gain.setTargetAtTime(0.0001, ac.currentTime, t / 3); const id = timer; setTimeout(() => clearInterval(id), t * 1000); }
};
// root=根音、ch=和音の進み（根音からの半音と種類）、mel=旋律（16分音符・null は休み。和音の音から数えた段）
const SONG = {
  1: { bpm: 126, root: 50, ch: [[0, 'm9'], [-4, 'M7'], [3, 'M7'], [-2, 's']], mel: [4, null, null, 2, null, 3, null, null, 5, null, 4, null, null, 2, null, null, 3, null, null, 1, null, 2, null, 4, null, null, 6, null, 5, null, null, null], arp: 1 },
  2: { bpm: 118, root: 45, ch: [[0, 'm9'], [5, 'm9'], [-4, 'M7'], [-5, 's']], mel: [0, null, 2, null, null, 3, null, 2, null, null, 4, null, null, null, 1, null, 0, null, 2, null, null, 5, null, 4, null, null, 3, null, 2, null, null, null], arp: 2 },
  3: { bpm: 134, root: 47, ch: [[0, 'm9'], [1, 'M7'], [-4, 'M7'], [-2, 's']], mel: [5, null, 5, null, 4, null, null, 2, null, null, 3, null, 4, null, null, null, 6, null, 5, null, 4, null, null, 2, null, 3, null, null, 1, null, null, null], arp: 1 },
  4: { bpm: 122, root: 52, ch: [[0, 'M7'], [-3, 'm9'], [5, 'M7'], [2, 'm9']], mel: [6, null, null, null, 4, null, null, 5, null, null, 3, null, null, null, 2, null, 4, null, null, null, 6, null, null, 7, null, null, 5, null, 4, null, null, null], arp: 3 },
  5: { bpm: 138, root: 48, ch: [[0, 'm9'], [-1, 'M7'], [-4, 'M7'], [1, 'M7']], mel: [2, null, 3, null, 5, null, null, 4, null, 3, null, null, 2, null, null, null, 1, null, 3, null, 6, null, null, 5, null, 4, null, null, 3, null, 2, null], arp: 2 },
  b: { bpm: 150, root: 45, ch: [[0, 'm9'], [0, 'm9'], [1, 'M7'], [-2, 's']], mel: [0, null, 0, 1, null, 2, null, 0, null, 3, null, 2, null, 1, null, null, 0, null, 0, 1, null, 4, null, 3, null, 2, null, 5, null, 4, null, null], arp: 1, hard: 1 }
};
const Q = { m9: [0, 3, 7, 10, 14], M7: [0, 4, 7, 11, 14], s: [0, 5, 7, 10, 14] };
function note(type, n, t, len, vol, { lp = 2400, a = 0.01, det = 0, pan = 0 } = {}) { const o = ac.createOscillator(), g = ac.createGain(), f = ac.createBiquadFilter(), p = ac.createStereoPanner ? ac.createStereoPanner() : null; o.type = type; o.frequency.value = mtof(n); o.detune.value = det; f.type = 'lowpass'; f.frequency.value = lp; f.Q.value = 1.2; g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol, t + a); g.gain.setValueAtTime(vol, t + Math.max(a, len * 0.55)); g.gain.exponentialRampToValueAtTime(0.0001, t + len); o.connect(f); f.connect(g); if (p) { p.pan.value = pan; g.connect(p); p.connect(music); } else g.connect(music); o.start(t); o.stop(t + len + 0.04); }
function drum(kind, t, v = 1) { if (kind === 'k') { const o = ac.createOscillator(), g = ac.createGain(); o.frequency.setValueAtTime(150, t); o.frequency.exponentialRampToValueAtTime(42, t + 0.12); g.gain.setValueAtTime(0.62 * v, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.24); o.connect(g); g.connect(music); o.start(t); o.stop(t + 0.26); return; } const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = noiseBuf; f.type = kind === 'h' ? 'highpass' : 'bandpass'; f.frequency.value = kind === 'h' ? 8200 : 1900; const L = kind === 'h' ? 0.05 : 0.17; g.gain.setValueAtTime((kind === 'h' ? 0.07 : 0.26) * v, t); g.gain.exponentialRampToValueAtTime(0.001, t + L); s.connect(f); f.connect(g); g.connect(music); s.start(t, Math.random()); s.stop(t + L + 0.02); }
function sched() {
  if (!song || !on || ac.state !== 'running') { next = Math.max(next, ac.currentTime + 0.05); return; } const S = song, d = 60 / S.bpm / 4;
  if (next < ac.currentTime - 0.3) next = ac.currentTime + 0.05;
  while (next < ac.currentTime + 0.22) {
    const t = next, i = step % 16, bar = step / 16 | 0, [r, q] = S.ch[bar % 4], c = Q[q], base = S.root + r, sec = bar % 16;
    if (i === 0) c.slice(0, 4).forEach((n, k) => { note('sawtooth', base + 12 + n, t, d * 16.5, 0.034, { lp: 620 + (sec % 8) * 90, a: 0.35, det: k % 2 ? 7 : -7, pan: (k - 1.5) * 0.4 }); });
    if (S.hard ? i % 2 === 0 : [0, 3, 6, 8, 11, 14].includes(i)) note('sawtooth', base - 12 + (i === 14 ? 7 : 0), t, d * 1.7, 0.17, { lp: S.hard ? 700 : 460 }); if (i % 4 === 0) note('sine', base - 12, t, d * 3, 0.2, { lp: 300 });
    if (sec >= 2 || S.hard) { if (S.hard ? i % 4 === 0 : i === 0 || i === 8 || (i === 10 && bar % 2)) drum('k', t); if (i === 4 || i === 12) drum('s', t); if (i % 2 === 0) drum('h', t, i % 4 === 2 ? 1.5 : 0.8); if (S.hard && i % 2) drum('h', t, 0.4); if (sec === 15 && i > 11) drum('s', t, 0.7); }
    if (i % (S.arp === 3 ? 2 : 1) === 0 && (sec % 8) > 0) { const p = [0, 2, 4, 1, 3, 2, 4, 3][(step * S.arp) % 8]; note('triangle', base + 24 + c[p], t, d * 1.4, 0.042, { lp: 3800, pan: Math.sin(step) * 0.6 }); }
    if (sec >= 4) { const m = S.mel[step % 32]; if (m != null) { const n = base + 24 + c[m % 5] + (m > 4 ? 12 : 0); note('square', n, t, d * 2.8, 0.038, { lp: 2200, a: 0.02 }); note('sine', n, t, d * 3.4, 0.07, { a: 0.02 }); } }
    step++; next += d;
  }
}
