// 効果音（その場で作る。音のファイルは使わない）
let ac = null, on = true; try { on = localStorage.getItem('sk_snd') !== '0'; } catch (e) {}
const ctx = () => { if (!on) return null; try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); return ac; } catch (e) { return null; } };
function tone(c, f, t, d, v = .12, type = 'sine', to) { const o = c.createOscillator(), g = c.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + d); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .006); g.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(g).connect(c.destination); o.start(t); o.stop(t + d + .02); }
let nb; function noise(c, t, d, v, f, q = 1, type = 'bandpass') { if (!nb) { nb = c.createBuffer(1, c.sampleRate, c.sampleRate); const a = nb.getChannelData(0); for (let i = 0; i < a.length; i++) a[i] = Math.random() * 2 - 1; } const s = c.createBufferSource(), b = c.createBiquadFilter(), g = c.createGain(); s.buffer = nb; b.type = type; b.frequency.value = f; b.Q.value = q; g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(.0001, t + d); s.connect(b).connect(g).connect(c.destination); s.start(t, Math.random() * .5); s.stop(t + d + .02); }
const K = {
  tap: (c, t) => { noise(c, t, .03, .12, 2600, 2); },
  print: (c, t) => { noise(c, t, .022, .07, 3400, 3); noise(c, t + .03, .02, .05, 2900, 3); },
  chin: (c, t) => { noise(c, t, .05, .12, 900, 1); for (const [f, v] of [[2093, .09], [3140, .05], [4190, .03], [5270, .018]]) tone(c, f, t + .05, 1.1, v); },
  coin: (c, t) => { tone(c, 1319, t, .07, .05, 'triangle'); tone(c, 1976, t + .06, .22, .06, 'triangle'); },
  door: (c, t) => { tone(c, 784, t, .5, .07); tone(c, 622, t + .28, .8, .07); },
  ring: (c, t) => { for (let r = 0; r < 2; r++) for (let i = 0; i < 15; i++) { const a = t + r * 1.05 + i * .045; tone(c, i % 2 ? 1180 : 1420, a, .09, .045, 'triangle'); tone(c, i % 2 ? 2950 : 3480, a, .06, .015); } },
  stamp: (c, t) => { noise(c, t, .09, .5, 180, .8, 'lowpass'); tone(c, 95, t, .12, .28, 'sine', 52); noise(c, t + .01, .03, .12, 1800, 1); },
  bad: (c, t) => { tone(c, 233, t, .4, .1, 'triangle', 196); tone(c, 220, t + .22, .8, .12, 'triangle', 130); },
  heart: (c, t) => { for (const a of [0, .2, 1, 1.2]) { tone(c, 62, t + a, .16, .4, 'sine', 42); } },
  good: (c, t) => { [523, 659, 784, 1047].forEach((f, i) => tone(c, f, t + i * .09, .42, .07, 'triangle')); },
  crack: (c, t) => { noise(c, t, .05, .5, 2400, 1.2); noise(c, t + .06, .12, .35, 900, .9); tone(c, 180, t + .02, .5, .16, 'triangle', 60); },
  film: (c, t) => { noise(c, t, .09, .16, 1500, .8); tone(c, 1568, t + .07, .12, .035, 'sine'); },
  drill: (c, t) => { tone(c, 3400, t, .5, .012, 'sawtooth', 4100); tone(c, 5200, t, .5, .008, 'sine', 5600); },
  close: (c, t) => { [392, 330, 262].forEach((f, i) => tone(c, f, t + i * .34, .9, .08, 'triangle')); noise(c, t + 1.15, .3, .35, 160, .8, 'lowpass'); },
  shut: (c, t) => { for (let i = 0; i < 16; i++) noise(c, t + i * .055, .07, .16, 700 + i * 18, 1.4); noise(c, t + .9, .25, .5, 130, .8, 'lowpass'); },
};
export const sfx = { get on() { return on; }, toggle() { on = !on; try { localStorage.setItem('sk_snd', on ? '1' : '0'); } catch (e) {} if (on) this.play('coin'); return on; }, play(k, d = 0) { const c = ctx(); if (c) try { K[k](c, c.currentTime + .01 + d); } catch (e) {} } };
