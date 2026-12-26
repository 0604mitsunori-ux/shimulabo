// 教室の3D：黒板の字。「入試まで／あと92日」を、チョークの線で1画ずつ書く。書体のファイルは使わず、字の線を自分で持っている
// 絵は1枚だけ作る（赤=新しい字 緑=その画が書かれる時刻 青=前の字 すけ=まわりの粉）。動きはシェーダーが時刻で見せるので、毎コマ絵を作り直さない
import { THREE, rng, clamp, lerp, smooth } from './juku3d-geo.js';
const W = 2048, H = 680, PI = Math.PI;
// 100×100 の箱の中の線。~ がついた画はなめらかに曲げる
const G = {
  入: ['~50,34 46,50 34,70 10,90', '~33,13 45,14 52,24 62,54 92,87'],
  試: ['24,7 31,15', '7,23 45,22', '13,35 38,35', '13,46 38,46', '13,58 14,86', '13,58 38,57 38,85', '14,84 38,83', '50,27 95,24', '54,50 74,49', '64,50 64,76', '51,81 77,74', '~75,7 77,40 85,72 95,88 97,72', '84,9 91,16'],
  閉: ['11,9 11,93', '11,9 43,9 43,40', '11,24 43,24', '11,39 43,39', '57,9 57,40', '~57,9 89,9 89,9 89,50 89,88 84,93 75,87', '57,24 89,24', '57,39 89,39', '26,59 74,58', '~54,47 54,70 54,88 50,93 41,87', '~53,60 44,74 27,86'],
  校: ['5,31 42,30', '24,7 24,94', '~23,33 17,52 4,72', '26,43 39,57', '69,7 69,19', '44,24 96,23', '~58,32 54,40 46,48', '78,31 91,46', '~81,48 72,68 58,82 42,93', '~55,50 66,70 78,82 96,93'],
  模: ['4,31 38,30', '21,7 21,94', '~20,34 15,52 3,72', '23,43 35,55', '44,20 96,19', '59,8 59,29', '80,8 80,29', '49,35 49,62', '49,35 90,35 90,62', '49,48 90,48', '49,61 90,61', '42,73 97,72', '~69,62 64,80 42,94', '~71,74 80,86 97,94'],
  ま: ['21,26 79,24', '25,47 76,45', '~52,7 53,40 53,70 46,86 31,89 20,79 28,68 46,69 66,77 84,90'],
  で: ['~11,24 45,19 84,15 62,30 46,52 49,74 60,86 78,90', '69,42 76,53', '83,35 90,46'],
  あ: ['22,27 78,22', '~46,7 43,34 45,64 53,89', '~69,38 60,60 42,81 24,87 17,74 28,57 50,47 72,50 86,64 82,80 60,93'],
  と: ['~29,9 33,28 40,46', '~82,27 58,40 32,56 22,71 30,86 54,90 87,86'],
  日: ['23,10 24,92', '23,11 77,10 77,92', '24,49 76,48', '24,88 76,87'],
  0: ['~52,9 30,20 20,50 28,80 50,91 71,79 79,49 70,19 50,9'], 1: ['~33,25 44,18 54,8', '54,8 54,92'], 2: ['~21,30 30,13 50,8 70,16 73,34 58,56 38,74 19,89', '19,89 82,88'],
  3: ['~23,17 42,8 64,13 68,30 56,43 42,46', '~42,46 64,49 77,66 68,84 46,92 22,82'], 4: ['58,8 14,65 86,65', '62,38 62,93'], 5: ['33,10 28,46', '~28,46 48,38 70,46 77,66 66,86 44,92 21,82', '33,10 77,10'],
  6: ['~67,9 44,24 26,48 22,70 34,89 56,91 74,78 72,60 56,50 36,54 24,68'], 7: ['19,13 81,12', '~81,12 66,38 52,64 46,92'], 8: ['~70,20 52,8 32,15 32,33 50,46 70,60 74,78 54,92 32,87 25,70 40,54 62,42 72,27 68,17'], 9: ['~76,30 62,47 40,48 25,34 30,15 50,8 70,15 77,32 72,62 54,92'],
};
const parse = s => { const c = s[0] === '~', p = (c ? s.slice(1) : s).split(' ').map(q => q.split(',').map(Number)); if (!c || p.length < 3) return p; const o = []; for (let i = 0; i < p.length - 1; i++) { const a = p[Math.max(0, i - 1)], b = p[i], d = p[i + 1], e = p[Math.min(p.length - 1, i + 2)]; for (let k = 0; k < 9; k++) { const t = k / 9; o.push([0, 1].map(j => .5 * (2 * b[j] + (d[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * d[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * d[j] + e[j]) * t * t * t))); } } o.push(p[p.length - 1]); return o; };
const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c.getContext('2d', { willReadFrequently: true }); };

export class Board {
  constructor(U, lite) {
    this.U = U; this.k = lite ? .5 : 1; this.w = W * this.k; this.h = H * this.k; this.data = new Uint8Array(this.w * this.h * 4); const t = this.tex = new THREE.DataTexture(this.data, this.w, this.h, THREE.RGBAFormat, THREE.UnsignedByteType); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.flipY = false; U.uBd.value = t;
    this.t0 = -9; this.cur = null; this.old = null; this.st = 'done'; this.path = [];
  }
  // 字のならび。上の段＝見出し（中くらい）、下の段＝「あと 92 日」（数字は大きく赤い線を引く）
  _lay(b) {
    const o = [], put = (s, x, y, h, w = h * .98, sp = 1) => { for (const c of s) { o.push([c, x, y, w, h]); x += w * sp; } return x; }, n = String(Math.max(0, Math.min(9999, Math.round(b.n)))), A = [...String(b.t)].slice(0, 8);
    const x0 = 250, h1 = 222; put(A, x0, 36, h1 * Math.min(1, 5 / A.length), h1 * Math.min(1, 5 / A.length) * 1.04, 1.02); const y2 = 296, hb = 306, hs = 206; let x = 330; x = put('あと', x, y2 + 84, hs, hs * .98, 1.0) + 34; const dw = n.length > 3 ? 168 : n.length > 2 ? 196 : 222; x = put(n, x, y2 - 6, hb, dw, 1.02) + 30; put('日', x, y2 + 84, hs, hs * .98); return o;
  }
  // 1つの状態の絵（濃さと、書かれる時刻）
  _draw(b) {
    const k = this.k, g = cv(this.w, this.h), q = cv(this.w, this.h), r = rng(17 + (b.n | 0) * 3), L = this._lay(b), P = []; g.scale(k, k); q.scale(k, k); g.fillStyle = q.fillStyle = '#000'; g.fillRect(0, 0, W, H); q.fillStyle = '#fff'; q.fillRect(0, 0, W, H); let len = 0;
    for (const [c, x, y, w, h] of L) { const S = G[c]; if (!S) { P.push({ c, x, y, w, h, l: w }); len += w * 1.6; continue; } const wob = (r() - .5) * .04; for (const s of S) { const p = parse(s).map(([u, v]) => [x + (u / 100 - .5 + (v / 100 - .5) * wob) * w * .92 + w / 2 + (r() - .5) * 2.4, y + v / 100 * h + (r() - .5) * 2.4]); let l = 0; for (let i = 1; i < p.length; i++) l += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); P.push({ p, l, z: h }); len += l + 46; } }
    let u = 0; this.path = []; for (const s of P) {
      if (s.c) { const t0 = u / len, t1 = (u + s.w * 1.6) / len; g.fillStyle = '#eee'; g.font = `700 ${s.h * .92}px "Klee One","Yu Kyokasho","YuKyokasho","UD Digi Kyokasho N-R","Yu Gothic",sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s.c, s.x + s.w / 2, s.y + s.h / 2); const e = q.createLinearGradient(s.x, 0, s.x + s.w, 0); for (const [a, v] of [[0, t0], [1, t1]]) { const c = Math.round(v * 250); e.addColorStop(a, `rgb(${c},${c},${c})`); } q.fillStyle = e; q.fillRect(s.x - 6, s.y - 6, s.w + 12, s.h + 12); this.path.push([t0, s.x, s.y + s.h / 2], [t1, s.x + s.w, s.y + s.h / 2]); u += s.w * 1.6; continue; }
      const p = s.p, wd = (s.z > 300 ? 17.5 : 13.2) * (.94 + r() * .12); let d = 0; this.path.push([u / len, ...p[0]]); for (let i = 1; i < p.length; i++) {
        const a = p[i - 1], b2 = p[i], l = Math.hypot(b2[0] - a[0], b2[1] - a[1]), n = Math.max(1, Math.ceil(l / 5)), ang = Math.atan2(b2[1] - a[1], b2[0] - a[0]); const c0 = Math.round((u + d) / len * 250), c1 = Math.round((u + d + l) / len * 250); q.lineCap = 'round'; q.lineWidth = wd * 2.6; const e = q.createLinearGradient(a[0], a[1], b2[0], b2[1]); e.addColorStop(0, `rgb(${c0},${c0},${c0})`); e.addColorStop(1, `rgb(${c1},${c1},${c1})`); q.strokeStyle = e; q.beginPath(); q.moveTo(a[0], a[1]); q.lineTo(b2[0], b2[1]); q.stroke();
        for (let j = 0; j < n; j++) { const f = (j + .5) / n, x = lerp(a[0], b2[0], f), y = lerp(a[1], b2[1], f), pr = clamp((d + l * f) / s.l), th = wd * (.80 + .30 * Math.sin(pr * PI) + .10 * Math.sin((u + d) * .05 + j)) * (pr > .93 ? 1 - (pr - .93) * 5 : 1); g.save(); g.translate(x, y); g.rotate(ang); g.fillStyle = `rgba(255,255,255,${.80 + r() * .2})`; g.beginPath(); g.ellipse(0, 0, 4.6, th / 2, 0, 0, 6.3); g.fill(); g.restore(); if (r() < .30) { g.fillStyle = `rgba(255,255,255,${.12 + r() * .25})`; g.fillRect(x + (r() - .5) * wd * 2.2, y + (r() - .5) * wd * 2.2, 2.2, 2.2); } }
        d += l; this.path.push([(u + d) / len, ...b2]);
      } u += s.l + 46;
    }
    // かすれ：細かい粒をぬく
    g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 5200; i++) { g.fillStyle = `rgba(0,0,0,${.18 + r() * .42})`; g.fillRect(r() * W, r() * H, 1.6 + r() * 3.4, 1.2 + r() * 1.8); } g.globalCompositeOperation = 'source-over'; return { a: g.getImageData(0, 0, this.w, this.h).data, t: q.getImageData(0, 0, this.w, this.h).data, path: this.path };
  }
  // いつもある物：日直の欄・罫線・すみの落書き・ふき残しの粉
  _static() {
    if (this.sta) return this.sta; const g = cv(this.w, this.h), r = rng(5); g.scale(this.k, this.k); g.fillStyle = '#000'; g.fillRect(0, 0, W, H); for (let i = 0; i < 26; i++) { const x = r() * W, y = r() * H, a = 160 + r() * 420, q = g.createRadialGradient(x, y, 0, x, y, a); q.addColorStop(0, `rgba(255,255,255,${.05 + r() * .09})`); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.save(); g.translate(0, y); g.scale(1, .34); g.translate(0, -y); g.fillRect(x - a, y - a, a * 2, a * 2); g.restore(); } g.lineCap = 'round'; for (let i = 0; i < 70; i++) { g.strokeStyle = `rgba(255,255,255,${.012 + r() * .04})`; g.lineWidth = 26 + r() * 46; g.beginPath(); const y = r() * H, x = r() * W; g.moveTo(x, y); g.quadraticCurveTo(x + 150, y - 20 + r() * 40, x + 260 + r() * 300, y + (r() - .5) * 60); g.stroke(); }
    const d = g.getImageData(0, 0, this.w, this.h).data, o = new Uint8Array(this.w * this.h); for (let i = 0; i < o.length; i++) o[i] = d[i * 4]; return this.sta = o;
  }
  // 字の部分に重ねる、いつもの字（日直の欄・三角形と円の落書き・矢印）
  _side(who) {
    if (this.sd && this.who === who) return this.sd; this.who = who; const g = cv(this.w, this.h), r = rng(9); g.scale(this.k, this.k); g.fillStyle = '#000'; g.fillRect(0, 0, W, H); g.strokeStyle = 'rgba(255,255,255,.72)'; g.lineWidth = 5; g.lineCap = g.lineJoin = 'round'; const ln = (...p) => { g.beginPath(); p.forEach(([x, y], i) => i ? g.lineTo(x + (r() - .5) * 3, y + (r() - .5) * 3) : g.moveTo(x, y)); g.stroke(); }, tx = (t, x, y, s, a = .82) => { g.fillStyle = `rgba(255,255,255,${a})`; g.font = `600 ${s}px "Klee One","Yu Kyokasho","UD Digi Kyokasho N-R","HGKyokashotai","Yu Gothic",sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t, x, y); };
    ln([1880, 40], [1880, 640]); ['日', '直'].forEach((c, i) => tx(c, 1960, 92 + i * 78, 66)); ln([1905, 246], [2012, 244]); [...who].forEach((c, i) => tx(c, 1960, 312 + i * 70, 58, .7));
    // 左：図形の問題（小さく）
    ln([44, 596], [196, 598], [116, 470], [44, 596]); ln([116, 470], [117, 597]); g.beginPath(); g.arc(120, 184, 62, .2, 6.2); g.stroke(); ln([120, 184], [176, 150]); tx('r', 142, 146, 34, .6); tx('60°', 74, 632, 30, .6); g.globalAlpha = 1;
    const d = g.getImageData(0, 0, this.w, this.h).data, o = new Uint8Array(this.w * this.h); for (let i = 0; i < o.length; i++) o[i] = d[i * 4]; return this.sd = o;
  }
  // 字を変える。now=すぐに。b.who=日直の名前（名前だけが変わった時は、動きなしで入れかえる）
  set(b, t, now) {
    const key = b.t + '|' + Math.round(b.n), who = b.who || 'あかり'; if (key === this.key && who === this.who) return false; if (key === this.key) now = true; const was = this.pic; this.key = key; const s = this._static(), e = this._side(who), d = this._draw(b), n = this.w * this.h, D = this.data, w = this.w, h = this.h;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x, j = ((h - 1 - y) * w + x) * 4; D[j] = Math.max(d.a[i * 4], 0); D[j + 1] = d.t[i * 4]; D[j + 2] = was ? was[i * 4] : 0; D[j + 3] = s[i]; if (e[i] > D[j]) { D[j] = e[i]; D[j + 1] = 0; } } void n; this.pic = d.a; this.pth = d.path; this.tex.needsUpdate = true; this.t0 = now || !was ? -99 : t; return !now && !!was;
  }
  // 進み。0〜.9秒＝黒板消し、つづく1.9秒＝書く
  tick(t) { const k = t - this.t0, u = this.U.uBt.value, e = clamp(k / .95), w = clamp((k - 1.05) / 2.0); u.x = k > 90 ? 1 : e; u.y = k > 90 ? 1.02 : w >= 1 ? 1.02 : w; this.busy = k < 3.2 ? 1 : 0; this.er = k < .98 ? e : -1; this.wr = k >= 1.05 && w < 1 ? w : -1; return this.busy; }
  // いま黒板消し・チョークのある場所（黒板の中の割合。左下が0,0）
  at() { if (this.er >= 0) { const b = Math.min(2, Math.floor(this.er * 3)), f = this.er * 3 - b; return [b & 1 ? 1 - f : f, 1 - (b + .5) / 3, 0]; } if (this.wr >= 0 && this.pth) { const P = this.pth; let i = 0; while (i < P.length - 2 && P[i + 1][0] < this.wr) i++; const a = P[i], b = P[i + 1], k = clamp((this.wr - a[0]) / Math.max(1e-5, b[0] - a[0])); return [lerp(a[1], b[1], k) / W, 1 - lerp(a[2], b[2], k) / H, 1]; } return null; }
  dispose() { this.tex.dispose(); }
}
export const BOARD_ASPECT = W / H; void smooth;
