// 宿の3D：裏の作業者が描いた模様・葉・木の絵を受けとって、1枚ずつGPUへ送る。作業者が使えない所では、表で少しずつ描く
import { THREE, LAYERS } from './yado3d-geo.js';
const S = 512, half = (a, w) => { const h = w >> 1, b = new Uint8Array(h * h * 4); for (let y = 0, o = 0; y < h; y++) for (let x = 0; x < h; x++) for (let k = 0; k < 4; k++, o++) { const i = (y * 2 * w + x * 2) * 4 + k; b[o] = (a[i] + a[i + 4] + a[i + w * 4] + a[i + w * 4 + 4] + 2) >> 2; } return b; };
export class Paint {
  // rd＝描く機械、small＝スマホ（模様を半分の細かさに）、br＝画面へ1回返す
  constructor(rd, small, br, idle) {
    this.rd = rd; this.small = small; this.br = br; this.idle = idle || br; this.mb = 0; this.Q = []; this.left = new Set([0, 1, 'l', 'f', 'b', 'p']); this.t = {}; this.W = []; const go = [[0, 'b'], [1], ['l', 'f', 'p']];
    for (const [ky, vx, n, LA, an] of [['a', 'ax', small ? S / 2 : S, LAYERS, small ? 2 : 6], ['p', 'px', small ? 128 : 256, 32, 2]]) { const t = this.t[ky] = new THREE.DataArrayTexture(null, n, n, LA); t.colorSpace = THREE.SRGBColorSpace; const g = rd.getContext(), x = g.createTexture(), e = rd.extensions.get('EXT_texture_filter_anisotropic'), A = g.TEXTURE_2D_ARRAY; rd.state.bindTexture(A, x); g.texStorage3D(A, Math.log2(n) + 1, g.SRGB8_ALPHA8, n, n, LA); g.texParameteri(A, g.TEXTURE_WRAP_S, g.REPEAT); g.texParameteri(A, g.TEXTURE_WRAP_T, g.REPEAT); g.texParameteri(A, g.TEXTURE_MIN_FILTER, g.LINEAR_MIPMAP_LINEAR); g.texParameteri(A, g.TEXTURE_MAG_FILTER, g.LINEAR); if (e) g.texParameterf(A, e.TEXTURE_MAX_ANISOTROPY_EXT, an); this[vx] = x; this['n' + ky] = n; rd.properties.get(t).__webglTexture = x; }
    for (const p of go) { try { const w = new Worker(new URL('./yado3d-work.js', import.meta.url), { type: 'module' }); w.p = new Set(p); w.onmessage = e => { const m = e.data; if (m[0] === 'end') { w.p.delete(m[1]); this.Q.push(m); } else this.Q.push(m); this.wake?.(); if (!w.p.size) w.terminate(); }; w.onerror = e => { e.preventDefault?.(); w.terminate(); (this.self ||= []).push(...w.p); w.p.clear(); this.wake?.(); }; w.postMessage(p); this.W.push(w); } catch { (this.self ||= []).push(...p); } }
  }
  put([k, i, d]) {
    const g = this.rd.getContext(), T = this.t, tx = (t, o) => { Object.assign(t, o); t.needsUpdate = true; this.rd.initTexture(t); return t; }, L = THREE.LinearFilter, R = THREE.RepeatWrapping, MM = THREE.LinearMipmapLinearFilter;
    if (k === 'end') { this.left.delete(i); return; }
    if (k === 'a' || k === 'p') { const n = this['n' + k]; if (this.small) d = half(d, n * 2); const st = this.rd.state; st.bindTexture(g.TEXTURE_2D_ARRAY, k === 'a' ? this.ax : this.px); g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, false); g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); g.pixelStorei(g.UNPACK_ALIGNMENT, 4); g.pixelStorei(g.UNPACK_COLORSPACE_CONVERSION_WEBGL, g.NONE); g.texSubImage3D(g.TEXTURE_2D_ARRAY, 0, 0, 0, i, n, n, 1, g.RGBA, g.UNSIGNED_BYTE, d); return; }
    if (k === 'w') T.w = tx(new THREE.DataTexture(d, 256, 256), { wrapS: R, wrapT: R, minFilter: MM, magFilter: L, generateMipmaps: true, anisotropy: 4 });
    if (k === 'n') T.n = tx(new THREE.Data3DTexture(d, 48, 48, 48), { format: THREE.RedFormat, type: THREE.UnsignedByteType, minFilter: L, magFilter: L, wrapS: R, wrapT: R, wrapR: R, unpackAlignment: 1 });
    if (k === 'x') T.x = tx(new THREE.DataTexture(d, 512, 512), { minFilter: MM, magFilter: L, generateMipmaps: true });
    if (k === 'l' || k === 'f') T[k] = tx(new THREE.DataTexture(d[0].data, d[0].width, d[0].height), { mipmaps: d, generateMipmaps: false, minFilter: MM, magFilter: L, anisotropy: 4 });
  }
  // 形を作っている合間に、届いた模様を1枚だけ送る
  one() { if (this.Q.length) this.eat(); }
  eat() { const q = this.Q.shift(); this.mb += q[2]?.byteLength || 0; this.put(q); }
  // 全部とどくまで、少しずつ受けとる
  async done() {
    const g = this.rd.getContext(); while (this.left.size && !this.dead) {
      if (this.Q.length) { const t = performance.now(); do this.eat(); while (this.Q.length && performance.now() - t < 5 && this.mb < 5e6); if (this.mb >= 5e6) { this.mb = 0; await this.idle(); } else await this.br(); continue; }
      if (this.self?.length) { const { paint } = await import('./yado3d-tex.js'), p = this.self.shift(); if (!this.left.has(p)) continue; const it = paint(p, (k, i, d) => this.Q.push([k, i, d])); let t = performance.now(); for (const _ of it) if (performance.now() - t > 8) { while (this.Q.length) this.put(this.Q.shift()); await this.br(); if (this.dead) return; t = performance.now(); } this.Q.push(['end', p]); continue; }
      await new Promise(r => { this.wake = r; setTimeout(r, 400); }); this.wake = null;
    }
    if (this.dead) return this.t; for (const x of [this.ax, this.px]) { this.rd.state.bindTexture(g.TEXTURE_2D_ARRAY, x); g.generateMipmap(g.TEXTURE_2D_ARRAY); g.flush(); await this.br(); if (this.dead) return this.t; } for (const w of this.W) w.terminate(); return this.t;
  }
}
