// 効果音（その場で作る。音のファイルは使わない）。えんぴつ・赤ペン・紙・チョーク・学校のチャイム・灯りのスイッチ
let ac = null, on = true; try { on = localStorage.getItem('jk_snd') !== '0'; } catch (e) {}
const ctx = () => { if (!on) return null; try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); return ac; } catch (e) { return null; } };
function tone(c, f, t, d, v = .12, type = 'sine', to) { const o = c.createOscillator(), g = c.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + d); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .006); g.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(g).connect(c.destination); o.start(t); o.stop(t + d + .02); }
let nb; function noise(c, t, d, v, f, q = 1, type = 'bandpass', a = 0, to) { if (!nb) { nb = c.createBuffer(1, c.sampleRate, c.sampleRate); const z = nb.getChannelData(0); for (let i = 0; i < z.length; i++) z[i] = Math.random() * 2 - 1; } const s = c.createBufferSource(), b = c.createBiquadFilter(), g = c.createGain(); s.buffer = nb; s.loop = true; b.type = type; b.frequency.setValueAtTime(f, t); if (to) b.frequency.linearRampToValueAtTime(to, t + d); b.Q.value = q; if (a) { g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(v, t + a); } else g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(.0001, t + d); s.connect(b).connect(g).connect(c.destination); s.start(t, Math.random() * .5); s.stop(t + d + .02); }
/* えんぴつで、こつん（木と机の音） */
const tok = (c, t, v = 1) => { noise(c, t, .018, .22 * v, 2900, 1.8); tone(c, 760, t, .035, .05 * v, 'triangle', 540); };
/* 赤ペンの線1本：紙の上をすべる音 */
const line = (c, t, d = .12, v = 1, f = 3400) => { noise(c, t, d, .075 * v, f, 1.1, 'bandpass', d * .3, f * 1.35); noise(c, t, d, .03 * v, 7600, .8, 'highpass', d * .3); };
/* チョークで1画 */
const chk = (c, t, v = 1) => { noise(c, t, .012, .34 * v, 3300, 2.2); noise(c, t + .008, .07, .06 * v, 5200, 1.6, 'bandpass', .01, 6100); };
/* 学校のチャイムの1音 */
const bell = (c, f, t, d = 1.7, v = .05) => { tone(c, f, t, d, v); tone(c, f * 2.01, t, d * .7, v * .38); tone(c, f * 3.02, t, d * .4, v * .16); tone(c, f * 5.4, t, .12, v * .12); };
const K = {
  tap: (c, t) => tok(c, t, .8), pen: (c, t) => line(c, t, .13), paper: (c, t) => { noise(c, t, .13, .11, 2200, .7, 'bandpass', .05, 4300); noise(c, t + .07, .05, .07, 900, .8, 'lowpass'); },
  maru: (c, t) => { for (let i = 0; i < 4; i++) line(c, t + i * .1, .12, .8, 2900 + i * 260); [784, 988, 1319].forEach((f, i) => tone(c, f, t + .42 + i * .07, .4, .05, 'triangle')); },
  chalk: (c, t) => { for (const [a, v] of [[0, 1], [.13, .7], [.23, .85], [.41, .6], [.5, .9]]) chk(c, t + a, v); },
  chime: (c, t) => { [659.3, 523.3, 587.3, 392].forEach((f, i) => bell(c, f, t + i * .52)); },
  light: (c, t) => { noise(c, t, .014, .3, 2400, 2); tone(c, 2050, t + .012, .02, .03, 'square'); }, dark: (c, t) => { noise(c, t, .016, .26, 1700, 2); tone(c, 330, t + .03, .9, .035, 'sine', 210); },
  coin: (c, t) => { tone(c, 1319, t, .07, .05, 'triangle'); tone(c, 1976, t + .06, .22, .06, 'triangle'); },
  door: (c, t) => { noise(c, t, .34, .16, 620, .8, 'bandpass', .1, 1100); noise(c, t + .34, .05, .26, 240, .9, 'lowpass'); for (const [f, d, v] of [[2093, .2, .03], [2637, .27, .024]]) { tone(c, f, t + d, .8, v); tone(c, f * 2.76, t + d, .26, v * .3); } },
  ring: (c, t) => { for (let r = 0; r < 2; r++) for (let i = 0; i < 15; i++) { const a = t + r * 1.05 + i * .045; tone(c, i % 2 ? 1180 : 1420, a, .09, .045, 'triangle'); tone(c, i % 2 ? 2950 : 3480, a, .06, .015); } },
  stamp: (c, t) => { noise(c, t, .09, .5, 180, .8, 'lowpass'); tone(c, 95, t, .12, .28, 'sine', 52); noise(c, t + .01, .03, .12, 1800, 1); },
  bad: (c, t) => { tone(c, 233, t, .4, .1, 'triangle', 196); tone(c, 220, t + .22, .8, .12, 'triangle', 130); },
  heart: (c, t) => { for (const a of [0, .2, 1, 1.2]) tone(c, 62, t + a, .16, .4, 'sine', 42); },
  good: (c, t) => { [523, 659, 784, 1047].forEach((f, i) => tone(c, f, t + i * .09, .42, .07, 'triangle')); },
  snap: (c, t) => { noise(c, t, .02, .5, 4200, 1.4); noise(c, t + .03, .05, .2, 2600, 1); tone(c, 1900, t, .05, .05, 'triangle', 900); },
  quiet: (c, t) => { tone(c, 196, t, 2.4, .06); tone(c, 294, t + .1, 2.2, .04); tone(c, 392, t + .9, 1.9, .03); },
  close: (c, t) => { [392, 330, 262].forEach((f, i) => tone(c, f, t + i * .34, .9, .08, 'triangle')); noise(c, t + 1.15, .02, .3, 1700, 2); },
};
export const sfx = { get on() { return on; }, toggle() { on = !on; try { localStorage.setItem('jk_snd', on ? '1' : '0'); } catch (e) {} if (on) this.play('coin'); return on; }, play(k, d = 0) { const c = ctx(); if (c) try { K[k](c, c.currentTime + .01 + d); } catch (e) {} } };
