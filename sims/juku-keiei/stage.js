// 左の舞台：題名の映像と、教室・街・学年の階段の3Dを切りかえる。動くのは、いつも1つだけ。使う時にはじめて読みこむ
const F = { film: ['./film.js', 'FilmView'], juku: ['./juku3d.js', 'JukuView'], town: ['./town3d.js', 'TownView'], kaidan: ['./kaidan3d.js', 'KaidanView'] };
const V = {}, st = { film: {}, juku: {}, town: {}, kaidan: { n: [0, 0, 0, 0, 0, 0, 0, 0, 0], open: [1, 1, 1, 1, 1, 1, 0, 0, 0], names: [], bg: 'night' } }, foc = { film: 'all', juku: 'all', town: 'all', kaidan: 'all' }, box = {}, later = {}; let el = null, cur = '', want = '', off = false, onpick = null, wantSafe = null;
const safeCall = (v, k, ...a) => { try { return v?.[k]?.(...a); } catch (e) { console.warn('3D ' + k, e); } }, sfOf = (k, o) => k === 'kaidan' && o.kaidan ? { ...o, ...o.kaidan } : o, ready = k => V[k] && !V[k].wait && V[k].ok !== false && box[k].classList.contains('rdy');
async function make(k, n = 0) {
  if ((V[k] && !n) || off) return V[k]; const [f, c] = F[k]; let got = 0; V[k] = { wait: 1 };
  try {
    const m = await import(n ? `${f}?r=${n}` : f); got = 1; const v = new m[c](box[k]); V[k] = v; if (v.ok === false) throw new Error('WebGLなし'); if (k === 'town' || k === 'kaidan') v.onpick = id => onpick?.(id, k); push(k); if (wantSafe) safeCall(v, 'safe', sfOf(k, wantSafe)); if (cur === k) safeCall(v, 'start'); else safeCall(v, 'stop');
    if (v.ready?.then) await v.ready; box[k].classList.add('rdy'); if (later[k]) { const [t, a] = later[k]; later[k] = null; if (performance.now() - t < 9000) safeCall(v, 'event', ...a); }
  } catch (e) { console.warn('3Dなし ' + k, e); if (!got && n < 2) { await new Promise(r => setTimeout(r, 1500 * (n + 1))); return make(k, n + 1); } V[k] = { ok: false }; box[k].classList.add('none'); if (!got) box[k].classList.add('net'); }
  return V[k];
}
const push = k => { const v = V[k]; if (!v || v.wait || v.ok === false) return; safeCall(v, 'set', st[k]); safeCall(v, 'focus', foc[k]); };
const put = k => o => { Object.assign(st[k], o); push(k); };
export const stage = {
  get cur() { return cur; }, V, st,
  init(e, o = {}) { el = e; off = !!o.flat; onpick = o.onpick; for (const k in F) { const d = document.createElement('div'); d.className = 'vw v_' + k; el.append(d); box[k] = d; } },
  show(k) { want = k; if (k === cur) return; const old = cur; cur = k; el.dataset.v = k; for (const x in box) box[x].classList.toggle('on', x === k); if (old) safeCall(V[old], 'stop'); const v = V[k]; if (!v) make(k); else if (!v.wait) safeCall(v, 'start'); },
  warm(k) { if (!off && !V[k]) (window.requestIdleCallback || (f => setTimeout(f, 900)))(() => make(k)); },
  juku: put('juku'), town: put('town'), kaidan: put('kaidan'),
  focus(k, f) { if (foc[k] === f) return; foc[k] = f; if (V[k] && !V[k].wait) safeCall(V[k], 'focus', f); },
  pulse(k) { if (cur === 'juku') safeCall(V.juku, 'pulse', k); },
  out(n, o) { return ready('juku') ? safeCall(V.juku, 'out', n, o) : null; },
  /* 出来事の動き。まだ読みこみ中なら、読みこめてから動かす（9秒まで） */
  event(k, ...a) { if (ready(k)) return safeCall(V[k], 'event', ...a); if (!off) later[k] = [performance.now(), a]; return null; },
  safe(o) { wantSafe = o; for (const k in V) safeCall(V[k], 'safe', sfOf(k, o)); }, has: k => !!(V[k] && !V[k].wait && V[k].ok !== false), ready, get want() { return want; },
};
