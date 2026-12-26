// 効果音（その場で作る。音のファイルは使わない）。はさみ・ほうき・鏡のひび・入口の鈴
let ac = null, on = true; try { on = localStorage.getItem('bk_snd') !== '0'; } catch (e) {}
const ctx = () => { if (!on) return null; try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); return ac; } catch (e) { return null; } };
function tone(c, f, t, d, v = .12, type = 'sine', to) { const o = c.createOscillator(), g = c.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + d); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .006); g.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(g).connect(c.destination); o.start(t); o.stop(t + d + .02); }
let nb; function noise(c, t, d, v, f, q = 1, type = 'bandpass', a = 0, to) { if (!nb) { nb = c.createBuffer(1, c.sampleRate, c.sampleRate); const z = nb.getChannelData(0); for (let i = 0; i < z.length; i++) z[i] = Math.random() * 2 - 1; } const s = c.createBufferSource(), b = c.createBiquadFilter(), g = c.createGain(); s.buffer = nb; s.loop = true; b.type = type; b.frequency.setValueAtTime(f, t); if (to) b.frequency.linearRampToValueAtTime(to, t + d); b.Q.value = q; if (a) { g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(v, t + a); } else g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(.0001, t + d); s.connect(b).connect(g).connect(c.destination); s.start(t, Math.random() * .5); s.stop(t + d + .02); }
/* はさみ1回：刃がすべる音と、合わさる音 */
const snip = (c, t, v = 1) => { noise(c, t, .07, .1 * v, 5200, 1.6, 'bandpass', .03, 8200); noise(c, t + .062, .022, .3 * v, 6800, 2.4); tone(c, 4700, t + .063, .05, .022 * v, 'triangle'); tone(c, 7350, t + .064, .04, .012 * v); };
const K = {
  tap: (c, t) => snip(c, t, .42), snip: (c, t) => snip(c, t), snips: (c, t) => { for (let i = 0; i < 5; i++) snip(c, t + i * .17 + (i % 2) * .03, .6 + i % 3 * .15); },
  sweep: (c, t) => { noise(c, t, .42, .3, 1500, .7, 'bandpass', .14, 3600); noise(c, t + .06, .3, .1, 5200, .8, 'highpass', .1); },
  dryer: (c, t) => { noise(c, t, 1.5, .09, 900, .5, 'bandpass', .25); tone(c, 212, t, 1.4, .012, 'sawtooth', 236); },
  coin: (c, t) => { tone(c, 1319, t, .07, .05, 'triangle'); tone(c, 1976, t + .06, .22, .06, 'triangle'); },
  door: (c, t) => { for (const [f, d, v] of [[2637, 0, .05], [3322, .05, .04], [2794, .13, .035], [3520, .21, .028], [2637, .32, .02]]) { tone(c, f, t + d, .9, v); tone(c, f * 2.76, t + d, .3, v * .3); } },
  ring: (c, t) => { for (let r = 0; r < 2; r++) for (let i = 0; i < 15; i++) { const a = t + r * 1.05 + i * .045; tone(c, i % 2 ? 1180 : 1420, a, .09, .045, 'triangle'); tone(c, i % 2 ? 2950 : 3480, a, .06, .015); } },
  stamp: (c, t) => { noise(c, t, .09, .5, 180, .8, 'lowpass'); tone(c, 95, t, .12, .28, 'sine', 52); noise(c, t + .01, .03, .12, 1800, 1); },
  bad: (c, t) => { tone(c, 233, t, .4, .1, 'triangle', 196); tone(c, 220, t + .22, .8, .12, 'triangle', 130); },
  heart: (c, t) => { for (const a of [0, .2, 1, 1.2]) tone(c, 62, t + a, .16, .4, 'sine', 42); },
  good: (c, t) => { [523, 659, 784, 1047].forEach((f, i) => tone(c, f, t + i * .09, .42, .07, 'triangle')); },
  crack: (c, t) => { noise(c, t, .04, .5, 5200, 1.2); noise(c, t + .05, .1, .3, 3100, .9); for (const f of [3900, 5230, 6110]) tone(c, f, t + .02, .22, .03); },
  quiet: (c, t) => { tone(c, 196, t, 2.4, .06); tone(c, 294, t + .1, 2.2, .04); tone(c, 392, t + .9, 1.9, .03); },
  close: (c, t) => { [392, 330, 262].forEach((f, i) => tone(c, f, t + i * .34, .9, .08, 'triangle')); noise(c, t + 1.15, .3, .35, 160, .8, 'lowpass'); },
};
export const sfx = { get on() { return on; }, toggle() { on = !on; try { localStorage.setItem('bk_snd', on ? '1' : '0'); } catch (e) {} if (on) this.play('coin'); return on; }, play(k, d = 0) { const c = ctx(); if (c) try { K[k](c, c.currentTime + .01 + d); } catch (e) {} } };
