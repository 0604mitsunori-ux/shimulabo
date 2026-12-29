// 通りの3D：裏の作業者が描いた模様を受けとって、1枚ずつGPUへ送る。作業者が使えない所では、表で少しずつ描く。絵は手元に残す（GPUが落ちて戻った時に、もう一度送る）
import { THREE, LAYERS } from './tori3d-geo.js';
const S = 512, half = (a, w) => { const h = w >> 1, b = new Uint8Array(h * h * 4); for (let y = 0, o = 0; y < h; y++) for (let x = 0; x < h; x++) for (let k = 0; k < 4; k++, o++) { const i = (y * 2 * w + x * 2) * 4 + k; b[o] = (a[i] + a[i + 4] + a[i + w * 4] + a[i + w * 4 + 4] + 2) >> 2; } return b; };
let KEEP = null;   // [細かさ, [絵…]]：同じページで2つめを作る時は、描きなおさない
export class Paint {
  constructor(rd, small, br, idle) { this.rd = rd; this.small = small; this.br = br; this.idle = idle || br; this.n = small ? S / 2 : S; this.Q = []; this.left = new Set([0, 1]); this.W = []; this.t = null; this.mb = 0; this.D = KEEP?.[0] === this.n ? KEEP[1] : []; this._alloc(); if (this.D.length === LAYERS) { this.left.clear(); this.re = 1; return; } this.D = []; for (const p of [[0], [1]]) { try { const w = new Worker(new URL('./tori3d-work.js', import.meta.url), { type: 'module' }); w.p = new Set(p); w.onmessage = e => { const m = e.data; if (m[0] === 'end') w.p.delete(m[1]); this.Q.push(m); this.wake?.(); if (!w.p.size) w.terminate(); }; w.onerror = e => { e.preventDefault?.(); w.terminate(); (this.self ||= []).push(...w.p); w.p.clear(); this.wake?.(); }; w.postMessage(p); this.W.push(w); } catch { (this.self ||= []).push(...p); } } }
  _alloc() { const rd = this.rd, g = rd.getContext(), n = this.n, t = this.t ||= new THREE.DataArrayTexture(null, n, n, LAYERS), x = g.createTexture(), e = rd.extensions.get('EXT_texture_filter_anisotropic'), A = g.TEXTURE_2D_ARRAY; t.colorSpace = THREE.SRGBColorSpace; rd.state.activeTexture(g.TEXTURE0); rd.state.bindTexture(A, x); g.texStorage3D(A, Math.log2(n) + 1, g.SRGB8_ALPHA8, n, n, LAYERS); g.texParameteri(A, g.TEXTURE_WRAP_S, g.REPEAT); g.texParameteri(A, g.TEXTURE_WRAP_T, g.REPEAT); g.texParameteri(A, g.TEXTURE_MIN_FILTER, g.LINEAR_MIPMAP_LINEAR); g.texParameteri(A, g.TEXTURE_MAG_FILTER, g.LINEAR); if (e) g.texParameterf(A, e.TEXTURE_MAX_ANISOTROPY_EXT, this.small ? 2 : 8); this.x = x; rd.properties.get(t).__webglTexture = x; rd.properties.get(t).__webglInit = true; }
  _up(i, d) { const g = this.rd.getContext(), A = g.TEXTURE_2D_ARRAY, n = this.n; this.rd.state.activeTexture(g.TEXTURE0); this.rd.state.bindTexture(A, this.x); g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, false); g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); g.pixelStorei(g.UNPACK_ALIGNMENT, 4); g.pixelStorei(g.UNPACK_COLORSPACE_CONVERSION_WEBGL, g.NONE); g.texSubImage3D(A, 0, 0, 0, i, n, n, 1, g.RGBA, g.UNSIGNED_BYTE, d); }
  put([k, i, d]) { if (k === 'end') { this.left.delete(i); return; } if (this.small) d = half(d, S); this.D[i] = d; this.mb += d.byteLength; this._up(i, d); }
  one() { if (this.Q.length) this.put(this.Q.shift()); }
  async done() {
    if (this.re) { for (let i = 0; i < LAYERS; i++) { this._up(i, this.D[i]); if (i % 3 === 2) await this.idle(); if (this.dead) return this.t; } }
    while (this.left.size && !this.dead) {
      if (this.Q.length) { const t = performance.now(); do this.one(); while (this.Q.length && performance.now() - t < 5 && this.mb < 4e6); if (this.mb >= 4e6) { this.mb = 0; await this.idle(); } else await this.br(); continue; }
      if (this.self?.length) { const { paint } = await import('./tori3d-tex.js'), p = this.self.shift(); if (!this.left.has(p)) continue; const it = paint(p, (k, i, d) => this.Q.push([k, i, d])); let t = performance.now(); for (const _ of it) if (performance.now() - t > 8) { while (this.Q.length) this.put(this.Q.shift()); await this.br(); if (this.dead) return this.t; t = performance.now(); } this.Q.push(['end', p]); continue; }
      await new Promise(r => { this.wake = r; setTimeout(r, 400); }); this.wake = null;
    }
    if (this.dead) return this.t; this._mip(); await this.br(); KEEP = [this.n, this.D]; for (const w of this.W) w.terminate(); return this.t;
  }
  _mip() { const g = this.rd.getContext(), A = g.TEXTURE_2D_ARRAY; this.rd.state.activeTexture(g.TEXTURE0); this.rd.state.bindTexture(A, this.x); g.generateMipmap(A); g.flush(); }
  // GPUが落ちて戻った時：入れ物を作りなおして、手元の絵を送りなおす
  restore() { this._alloc(); this.D.forEach((d, i) => this._up(i, d)); this._mip(); }
}
