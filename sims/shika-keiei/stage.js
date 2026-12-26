// 左の舞台：題名の映像と、医院・街・歯の3Dを切りかえる。動くのは、いつも1つだけ。使う時にはじめて読みこむ
const F = { film: ['./film.js', 'FilmView'], clinic: ['./clinic3d.js', 'ClinicView'], town: ['./town3d.js', 'TownView'], tooth: ['./tooth3d.js', 'ToothView'] };
const V = {}, st = { film: {}, clinic: {}, town: {}, tooth: ['crack', 0] }, foc = { film: 'all', clinic: 'all', town: 'all' }, box = {}; let el = null, cur = '', want = '', off = false, onpick = null, wantSafe = null, later = null;
const safeCall = (v, k, ...a) => { try { return v?.[k]?.(...a); } catch (e) { console.warn('3D ' + k, e); } };
async function make(k) {
  if (V[k] || off) return V[k]; const [f, c] = F[k]; V[k] = { wait: 1 };
  try { const m = await import(f), v = new m[c](box[k]); V[k] = v; if (v.ok === false) throw new Error('WebGLなし'); if (k === 'town') v.onpick = id => onpick?.(id); push(k); if (wantSafe) safeCall(v, 'safe', k === 'tooth' && wantSafe.tooth ? { ...wantSafe, ...wantSafe.tooth } : wantSafe); if (cur === k) safeCall(v, 'start'); else safeCall(v, 'stop'); if (v.ready?.then) await v.ready; box[k].classList.add('rdy'); if (k === 'town' && later) { const [t, a] = later; later = null; if (performance.now() - t < 9000) safeCall(v, 'event', ...a); } }
  catch (e) { console.warn('3Dなし ' + k, e); V[k] = { ok: false }; box[k].classList.add('none'); }
  return V[k];
}
const push = k => { const v = V[k]; if (!v || v.wait || v.ok === false) return; if (k === 'tooth') safeCall(v, 'show', ...st.tooth); else { safeCall(v, 'set', st[k]); safeCall(v, 'focus', foc[k]); } };
export const stage = {
  get cur() { return cur; }, V, st,
  init(e, o = {}) { el = e; off = !!o.flat; onpick = o.onpick; for (const k in F) { const d = document.createElement('div'); d.className = 'vw v_' + k; el.append(d); box[k] = d; } },
  // 歯の場面は、描く用意ができるまで、いまの場面のまま待つ（黒い画面を見せない）
  show(k) { want = k; const t = V.tooth; if (k === 'tooth' && cur && cur !== k && t?.pd) { t.pd.then(() => { if (want === 'tooth') stage.show('tooth'); }); return; } if (k === cur) return; const old = cur; cur = k; el.dataset.v = k; for (const x in box) box[x].classList.toggle('on', x === k); if (old) safeCall(V[old], 'stop'); const v = V[k]; if (!v) make(k); else if (!v.wait) { safeCall(v, 'start'); } },
  warm(k) { if (!off && !V[k]) (window.requestIdleCallback || (f => setTimeout(f, 900)))(() => make(k)); },
  // 歯の場面を、遊んでいるあいだに1つずつ用意しておく（出来事が来たとき、すぐ映るように）
  async prep(L) { const v = V.tooth; if (off || this.pr || !v || v.wait || v.ok === false || v.lite) return; this.pr = 1; let w = 5000; for (const k of L) { do await new Promise(r => setTimeout(r, w)); while (document.hidden); w = 1500; await safeCall(v, '_need', k); } },
  clinic(o) { Object.assign(st.clinic, o); push('clinic'); }, town(o) { Object.assign(st.town, o); push('town'); }, tooth(k, p = 1) { st.tooth = [k, p]; push('tooth'); },
  focus(k, f) { if (foc[k] === f) return; foc[k] = f; if (V[k] && !V[k].wait) safeCall(V[k], 'focus', f); },
  pulse(k) { if (cur === 'clinic') safeCall(V.clinic, 'pulse', k); }, event(id, k) { const v = V.town; if (v && !v.wait && box.town.classList.contains('rdy')) safeCall(v, 'event', id, k); else if (!off) later = [performance.now(), [id, k]]; }, safe(o) { wantSafe = o; for (const k in V) safeCall(V[k], 'safe', k === 'tooth' && o.tooth ? { ...o, ...o.tooth } : o); },
  has: k => !!(V[k] && !V[k].wait && V[k].ok !== false),
};
