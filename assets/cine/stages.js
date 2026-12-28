// 1つの3Dの画面を、ページのいくつかの場所で使いまわす。見ている所へ画面が移り、はなれた所には最後の絵を残す（3Dを何枚も同時に動かさない）
// stages(c, el, [{ slot, mode }…], on)  slot=置き場所（高さは CSS で決めておく） on(mode, first)=その場所用の場面に切りかえる
export function stages(c, el, L, on, { busy = () => false } = {}) {
  for (const s of L) { s.ph = document.createElement('canvas'); s.ph.className = 'cx-ph'; s.ph.setAttribute('aria-hidden', 'true'); s.slot.prepend(s.ph); } let cur = 0, q = 0, down = 0;
  const snap = i => { const b = c.canvas, p = L[i].ph; c.draw(0); const k = Math.min(1, 1500 / b.width); p.width = Math.max(2, Math.round(b.width * k)); p.height = Math.max(2, Math.round(b.height * k)); try { p.getContext('2d').drawImage(b, 0, 0, p.width, p.height); L[i].ok = 1; } catch (e) { } };
  const move = i => { if (i === cur) return; snap(cur); cur = i; L[i].slot.append(el); on(L[i].mode, false); c.calm(2); c.resize(); c.step(0); c.draw(0); api.onMove?.(i); };
  const pick = () => { q = 0; if (busy() || down || c.held || document.fullscreenElement || el.classList.contains('og')) return; const H = innerHeight, f = s => { const r = s.slot.getBoundingClientRect(); return Math.max(0, Math.min(H, r.bottom) - Math.max(0, r.top)) / Math.min(H, r.height || 1); }, v = L.map(f); let b = cur; for (let i = 0; i < L.length; i++) if (v[i] > v[b] + (b === cur ? .06 : 0)) b = i; move(b); }, ask = () => { q ||= requestAnimationFrame(pick); };
  el.addEventListener('pointerdown', () => down = 1); for (const e of ['pointerup', 'pointercancel']) addEventListener(e, () => { down = 0; ask(); }); addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask);
  const shot = i => { on(L[i].mode, true); c.step(.016); c.step(.016); snap(i); }, cp = a => ({ ...a, tgt: a.tgt.clone() });
  // poster(i)=その場所の最初の絵を1まいだけ作る（見ている場面のカメラは元にもどす） posters()=まとめて作る
  const api = { get cur() { return cur; }, L, snap, move, pick, ask, poster(i) { if (i === cur) return; const a = cp(c.c0), b = cp(c.c1_), f = [c.fov, c.fovT]; shot(i); on(L[cur].mode, true); Object.assign(c.c0, a); Object.assign(c.c1_, b); [c.fov, c.fovT] = f; c._fit(); c.step(.001); c.draw(0); }, posters() { for (let i = 0; i < L.length; i++) if (i !== cur) shot(i); on(L[cur].mode, true); c.step(.016); } }; return api;
}
