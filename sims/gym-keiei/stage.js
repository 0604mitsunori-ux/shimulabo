// 舞台：題名の映像と、ジムの中・バーベル・続く道・ロッカーの壁・通える輪の街の3Dを切りかえる。動くのは、いつも1つだけ。使う時にはじめて読みこむ
const F = { film: ['./film.js', 'FilmView'], gym: ['./gym3d.js', 'GymView'], bar: ['./bar3d.js', 'BarView'], michi: ['./michi3d.js', 'MichiView'], rokka: ['./rokka3d.js', 'RokkaView'], town: ['./town3d.js', 'TownView'] }, KS = Object.keys(F);
const V = {}, st = {}, foc = {}, box = {}, later = {}, mk = {}; for (const k of KS) { st[k] = {}; foc[k] = 'all'; } let el = null, cur = '', off = false, onpick = null, sf = null;
const call = (v, k, ...a) => { try { return v?.[k]?.(...a); } catch (e) { console.warn('3D ' + k, e); } }, sfOf = k => sf && (sf[k] ? { ...sf, ...sf[k] } : sf), live = k => V[k] && !V[k].wait && V[k].ok !== false, ready = k => live(k) && box[k].classList.contains('rdy');
async function build(k, n = 0) {
  const [f, c] = F[k]; let got = 0; V[k] = { wait: 1 };
  try {
    const m = await import(n ? `${f}?r=${n}` : f); got = 1; const v = new m[c](box[k]); V[k] = v; if (v.ok === false) throw new Error('WebGLなし'); if (k !== 'film') v.onpick = id => onpick?.(id, k); push(k); if (sf) call(v, 'safe', sfOf(k)); call(v, cur === k ? 'start' : 'stop');
    if (v.ready?.then) await v.ready; if (v.ok === false) throw new Error('3Dを描けません'); box[k].classList.add('rdy'); if (later[k]) { const [t, a] = later[k]; later[k] = null; if (performance.now() - t < 9000) call(v, ...a); }
  } catch (e) { console.warn('3Dなし ' + k, e); if (!got && n < 2) { await new Promise(r => setTimeout(r, 1500 * (n + 1))); return build(k, n + 1); } V[k] = { ok: false }; box[k].classList.add('none'); if (!got) box[k].classList.add('net'); }
  return V[k];
}
const make = k => off ? Promise.resolve(null) : mk[k] ||= build(k), push = k => { if (live(k)) { call(V[k], 'set', st[k]); call(V[k], 'focus', foc[k]); } }, put = k => o => { Object.assign(st[k], o); push(k); };
export const stage = {
  V, st, get cur() { return cur; }, ready, has: k => !!live(k), make,
  init(e, o = {}) { el = e; off = !!o.flat; onpick = o.onpick; for (const k of KS) { const d = document.createElement('div'); d.className = 'vw v_' + k; el.append(d); box[k] = d; } },
  show(k) { if (k === cur) return; const old = cur; cur = k; el.dataset.v = k; for (const x of KS) box[x].classList.toggle('on', x === k); if (old) call(V[old], 'stop'); if (live(k)) call(V[k], 'start'); else make(k); },
  warm(k) { if (!off && !V[k]) (window.requestIdleCallback || (f => setTimeout(f, 900)))(() => make(k)); },
  gym: put('gym'), bar: put('bar'), michi: put('michi'), rokka: put('rokka'), town: put('town'),
  focus(k, f) { if (foc[k] === f) return; foc[k] = f; if (live(k)) call(V[k], 'focus', f); },
  pulse(n, k = 'gym') { if (cur === k) call(V[k], 'pulse', n); },
  /* 動きを1つ見せる。まだ読みこみ中なら、読みこめてから（9秒まで）。返すのは、終わるのを待てる約束 */
  play(k, fn, ...a) { if (ready(k)) return Promise.resolve(call(V[k], fn, ...a)); if (!off) later[k] = [performance.now(), [fn, ...a]]; return Promise.resolve(null); },
  /* 見せ場の前に：この3Dが動けるようになるまで待つ（ms まで）。動けたら true */
  async wait(k, ms = 6000) { if (off) return false; make(k); const t = performance.now(); while (!ready(k) && V[k]?.ok !== false && performance.now() - t < ms) await new Promise(r => setTimeout(r, 80)); return ready(k); },
  safe(o) { sf = o; for (const k of KS) if (live(k)) call(V[k], 'safe', sfOf(k)); },
};
