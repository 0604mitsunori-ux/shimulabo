// 効果音（その場で作る。音のファイルは使わない）。木札・鍵・ふすま・獅子おどし・拍子木・鐘・湯・皿・黒電話
let ac = null, on = true; try { on = localStorage.getItem('ry_snd') !== '0'; } catch (e) {}
const ctx = () => { if (!on) return null; try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); return ac; } catch (e) { return null; } };
function tone(c, f, t, d, v = .12, type = 'sine', to) { const o = c.createOscillator(), g = c.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + d); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .006); g.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(g).connect(c.destination); o.start(t); o.stop(t + d + .02); }
let nb; function noise(c, t, d, v, f, q = 1, type = 'bandpass', a = 0, to) { if (!nb) { nb = c.createBuffer(1, c.sampleRate, c.sampleRate); const z = nb.getChannelData(0); for (let i = 0; i < z.length; i++) z[i] = Math.random() * 2 - 1; } const s = c.createBufferSource(), b = c.createBiquadFilter(), g = c.createGain(); s.buffer = nb; s.loop = true; b.type = type; b.frequency.setValueAtTime(f, t); if (to) b.frequency.linearRampToValueAtTime(to, t + d); b.Q.value = q; if (a) { g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(v, t + a); } else g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(.0001, t + d); s.connect(b).connect(g).connect(c.destination); s.start(t, Math.random() * .5); s.stop(t + d + .02); }
/* 木札が、板にあたる音 */
const fuda = (c, t, v = 1, f = 640) => { noise(c, t, .016, .2 * v, 1500, 1.6); tone(c, f, t, .06, .1 * v, 'triangle', f * .72); tone(c, f * 2.7, t, .03, .03 * v); };
/* 鍵が、ゆれて鳴る音 */
const kagi = (c, t, v = 1) => { for (const [a, f] of [[0, 3520], [.045, 4180], [.1, 3130]]) { tone(c, f, t + a, .11, .03 * v); tone(c, f * 1.51, t + a, .06, .014 * v); } noise(c, t, .02, .08 * v, 5200, 2); };
/* 鈴・小さな鐘 */
const suzu = (c, f, t, d = 1.4, v = .05) => { tone(c, f, t, d, v); tone(c, f * 2.76, t, d * .5, v * .34); tone(c, f * 5.4, t, .16, v * .14); };
const K = {
  tap: (c, t) => fuda(c, t, .8), pen: (c, t) => { noise(c, t, .17, .05, 1700, .8, 'bandpass', .06, 2600); }, paper: (c, t) => { noise(c, t, .13, .11, 2200, .7, 'bandpass', .05, 4300); noise(c, t + .07, .05, .07, 900, .8, 'lowpass'); },
  kagi: (c, t) => kagi(c, t), fuda: (c, t) => { fuda(c, t); fuda(c, t + .08, .5, 700); },
  fusuma: (c, t) => { noise(c, t, .42, .12, 420, .7, 'bandpass', .12, 760); noise(c, t + .1, .3, .05, 2400, .8, 'bandpass', .1, 1700); noise(c, t + .42, .05, .34, 190, .9, 'lowpass'); tone(c, 130, t + .42, .09, .16, 'sine', 82); },
  shishi: (c, t) => { tone(c, 410, t, .09, .24, 'triangle', 330); tone(c, 820, t, .05, .08); noise(c, t, .02, .26, 1200, 1.4); noise(c, t + .16, .5, .03, 1500, .7, 'bandpass', .1, 900); },
  ki: (c, t) => { for (const a of [0, .26]) { tone(c, 1560, t + a, .06, .13, 'triangle', 1380); tone(c, 3120, t + a, .03, .05); noise(c, t + a, .008, .3, 3000, 2); } },
  kane: (c, t) => { for (const [f, v, d] of [[108, .2, 4.2], [217, .1, 3], [289, .07, 2.4], [446, .04, 1.4]]) tone(c, f, t, d, v); noise(c, t, .05, .22, 210, .9, 'lowpass'); },
  yu: (c, t) => { noise(c, t, 1.1, .07, 700, .6, 'bandpass', .3, 1200); for (let i = 0; i < 6; i++) tone(c, 420 + i * 73, t + .12 + i * .13, .08, .024, 'sine', 620 + i * 80); },
  sara: (c, t) => { tone(c, 1480, t, .18, .05, 'triangle'); tone(c, 3710, t, .1, .02); noise(c, t, .02, .14, 2600, 1.6); },
  suzu: (c, t) => { suzu(c, 2093, t); suzu(c, 2637, t + .14, 1.1, .035); }, coin: (c, t) => { tone(c, 1319, t, .07, .05, 'triangle'); tone(c, 1976, t + .06, .22, .06, 'triangle'); },
  light: (c, t) => { noise(c, t, .014, .24, 2400, 2); tone(c, 880, t + .02, .5, .02); }, dark: (c, t) => { noise(c, t, .016, .22, 1700, 2); tone(c, 330, t + .03, .9, .035, 'sine', 210); },
  ring: (c, t) => { for (let r = 0; r < 2; r++) for (let i = 0; i < 16; i++) { const a = t + r * 1.1 + i * .042; tone(c, i % 2 ? 1040 : 1310, a, .08, .05, 'triangle'); tone(c, i % 2 ? 2610 : 3270, a, .06, .02); } },
  stamp: (c, t) => { noise(c, t, .09, .5, 180, .8, 'lowpass'); tone(c, 95, t, .12, .28, 'sine', 52); noise(c, t + .01, .03, .12, 1800, 1); },
  bad: (c, t) => { tone(c, 233, t, .4, .1, 'triangle', 196); tone(c, 220, t + .22, .8, .12, 'triangle', 130); }, heart: (c, t) => { for (const a of [0, .2, 1, 1.2]) tone(c, 62, t + a, .16, .4, 'sine', 42); },
  good: (c, t) => { [587, 659, 880, 1175].forEach((f, i) => suzu(c, f, t + i * .1, .8, .05)); },
  quiet: (c, t) => { tone(c, 220, t, 2.4, .06); tone(c, 330, t + .1, 2.2, .04); tone(c, 294, t + .9, 1.9, .03); },
  close: (c, t) => { [392, 330, 262].forEach((f, i) => tone(c, f, t + i * .34, .9, .08, 'triangle')); noise(c, t + 1.15, .02, .3, 1700, 2); },
};
export const sfx = { get on() { return on; }, toggle() { on = !on; try { localStorage.setItem('ry_snd', on ? '1' : '0'); } catch (e) {} if (on) this.play('coin'); return on; }, play(k, d = 0) { const c = ctx(); if (c) try { K[k](c, c.currentTime + .01 + d); } catch (e) {} } };
