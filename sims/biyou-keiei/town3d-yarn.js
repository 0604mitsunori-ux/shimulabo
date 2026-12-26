// 美容室の街：糸。髪の毛を何本もよった縄を、カメラの方を向く1枚の帯に計算で描く（何本あっても、描く回数は1回）
import { THREE } from './town3d-geo.js';
const MV = 3400;

export class Yarn {
  constructor() {
    const g = this.g = new THREE.BufferGeometry(), a = (n, k) => { const q = new THREE.BufferAttribute(new Float32Array(MV * n), n); q.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, q); return q; }; this.a = [a(3, 'position'), a(4, 'aQ')]; const I = this.i = new THREE.BufferAttribute(new Uint16Array(MV * 3), 1); I.setUsage(THREE.DynamicDrawUsage); g.setIndex(I); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 99); g.setDrawRange(0, 0); this.n = this.m = 0;
  }
  begin() { this.n = this.m = 0; }
  // P(u)→[x,y,z]：曲線、L＝長さ、g＝どこまで出すか（0〜1）、a＝こさ、w＝帯の半分の幅、kind：0 縄 1 細い1本、N＝分け方の数
  strip(P, L, g, a, w, kind, cam, N, tp = 0) {
    const [A, Q] = this.a.map(q => q.array), I = this.i.array, C = cam.position, v0 = this.n; if (g <= .004 || a <= .01 || v0 + (N + 1) * 2 > MV) return;
    for (let i = 0; i <= N; i++) {
      const u = g * i / N, p = P(u), q = P(Math.min(1, u + .006)), r = P(Math.max(0, u - .006)), tx = q[0] - r[0], ty = q[1] - r[1], tz = q[2] - r[2], vx = C.x - p[0], vy = C.y - p[1], vz = C.z - p[2]; let sx = ty * vz - tz * vy, sy = tz * vx - tx * vz, sz = tx * vy - ty * vx; const l = w * Math.min(1, Math.max(.3, Math.hypot(vx, vy, vz) / 17)) * (1 - tp * Math.max(0, (u - .62) / .38) ** 1.4) / (Math.hypot(sx, sy, sz) || 1); sx *= l; sy *= l; sz *= l;
      for (const s of [-1, 1]) { const k = this.n++, o = k * 3, e = k * 4; A[o] = p[0] + sx * s; A[o + 1] = p[1] + sy * s; A[o + 2] = p[2] + sz * s; Q[e] = u * L; Q[e + 1] = s; Q[e + 2] = kind; Q[e + 3] = a; }
      if (i) { const b = this.n - 4, m = this.m; I[m] = b; I[m + 1] = b + 1; I[m + 2] = b + 3; I[m + 3] = b; I[m + 4] = b + 3; I[m + 5] = b + 2; this.m += 6; }
    }
  }
  end() { for (const [q, n] of [[this.a[0], this.n * 3], [this.a[1], this.n * 4], [this.i, this.m]]) { q.needsUpdate = n > 0; q.clearUpdateRanges?.(); q.addUpdateRange?.(0, n); } this.g.setDrawRange(0, this.m); return this.m > 0; }
}
