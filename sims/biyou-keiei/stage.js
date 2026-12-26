// 左の舞台：題名の映像と、店・街・髪の3Dを切りかえる。動くのは、いつも1つだけ。使う時にはじめて読みこむ
const F = { film: ['./film.js', 'FilmView'], salon: ['./salon3d.js', 'SalonView'], town: ['./town3d.js', 'TownView'], hair: ['./hair3d.js', 'HairView'] };
const V = {}, st = { film: {}, salon: {}, town: {}, hair: ['bundle', undefined, {}] }, foc = { film: 'all', salon: 'all', town: 'all' }, box = {}; let el = null, cur = '', want = '', off = false, onpick = null, wantSafe = null, later = null;
const safeCall = (v, k, ...a) => { try { return v?.[k]?.(...a); } catch (e) { console.warn('3D ' + k, e); } }, sfOf = (k, o) => k === 'hair' && o.hair ? { ...o, ...o.hair } : o;
async function make(k, n = 0) {
  if ((V[k] && !n) || off) return V[k]; const [f, c] = F[k]; let got = 0; V[k] = { wait: 1 };
  try {
    const m = await import(n ? `${f}?r=${n}` : f); got = 1; const v = new m[c](box[k]); V[k] = v; if (v.ok === false) throw new Error('WebGLなし'); if (k === 'town' || k === 'hair') v.onpick = id => onpick?.(id, k); push(k); if (wantSafe) safeCall(v, 'safe', sfOf(k, wantSafe)); if (cur === k) safeCall(v, 'start'); else safeCall(v, 'stop');
    if (v.ready?.then) await v.ready; box[k].classList.add('rdy'); if (k === 'town' && later) { const [t, a] = later; later = null; if (performance.now() - t < 9000) safeCall(v, 'event', ...a); }
  } catch (e) { console.warn('3Dなし ' + k, e); if (!got && n < 2) { await new Promise(r => setTimeout(r, 1500 * (n + 1))); return make(k, n + 1); } V[k] = { ok: false }; box[k].classList.add('none'); if (!got) box[k].classList.add('net'); }
  return V[k];
}
const push = k => { const v = V[k]; if (!v || v.wait || v.ok === false) return; if (k === 'hair') safeCall(v, 'show', ...st.hair); else { safeCall(v, 'set', st[k]); safeCall(v, 'focus', foc[k]); } };
let hk = '';
export const stage = {
  get cur() { return cur; }, V, st,
  init(e, o = {}) { el = e; off = !!o.flat; onpick = o.onpick; for (const k in F) { const d = document.createElement('div'); d.className = 'vw v_' + k; el.append(d); box[k] = d; } },
  show(k) { want = k; if (k === cur) return; const old = cur; cur = k; el.dataset.v = k; for (const x in box) box[x].classList.toggle('on', x === k); if (old) safeCall(V[old], 'stop'); const v = V[k]; if (!v) make(k); else if (!v.wait) safeCall(v, 'start'); },
  warm(k) { if (!off && !V[k]) (window.requestIdleCallback || (f => setTimeout(f, 900)))(() => make(k)); },
  salon(o) { Object.assign(st.salon, o); push('salon'); }, town(o) { Object.assign(st.town, o); push('town'); },
  // 髪：同じ中身なら、何もしない（毛束がゆれ直さないように）。cut があるものは、かならず動かす
  hair(scene, p, o = {}) { const key = JSON.stringify([scene, p, o]); if (key === hk && !o.cut) return; hk = o.cut ? '' : key; st.hair = [scene, p, o]; push('hair'); return V.hair?.done; },
  focus(k, f) { if (foc[k] === f) return; foc[k] = f; if (V[k] && !V[k].wait) safeCall(V[k], 'focus', f); },
  pulse(k) { if (cur === 'salon') safeCall(V.salon, 'pulse', k); }, event(id, k) { const v = V.town; if (v && !v.wait && box.town.classList.contains('rdy')) safeCall(v, 'event', id, k); else if (!off) later = [performance.now(), [id, k]]; },
  safe(o) { wantSafe = o; for (const k in V) safeCall(V[k], 'safe', sfOf(k, o)); }, has: k => !!(V[k] && !V[k].wait && V[k].ok !== false), get want() { return want; },
};
