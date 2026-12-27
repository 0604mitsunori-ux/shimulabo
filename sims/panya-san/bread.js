// パン屋さん：パンの形・焼き色・切り口。形は3つ（丸めた生地 → 形を作った生地 → 焼けたパン）を持ち、間をなめらかにつなぐ
import { THREE, NOISE, fs, pass, clamp, lerp, smooth } from '../../assets/cine/core.js';
const { sin, cos, abs, exp, pow, sqrt, PI, max, min, floor, sign, hypot } = Math;
// ── ざらつきの部品
const hs = (x, y, z) => { let h = (x * 374761393 + y * 668265263 + z * 1274126177) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
export const n3 = (x, y, z) => { const i = floor(x), j = floor(y), k = floor(z); let a = x - i, b = y - j, c = z - k; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); c = c * c * (3 - 2 * c); const L = lerp; return L(L(L(hs(i, j, k), hs(i + 1, j, k), a), L(hs(i, j + 1, k), hs(i + 1, j + 1, k), a), b), L(L(hs(i, j, k + 1), hs(i + 1, j, k + 1), a), L(hs(i, j + 1, k + 1), hs(i + 1, j + 1, k + 1), a), b), c) * 2 - 1; };
const f3 = (x, y, z) => n3(x, y, z) * .56 + n3(x * 2.1 + 5, y * 2.1, z * 2.1) * .28 + n3(x * 4.3, y * 4.3 + 9, z * 4.3) * .16;
// 切った面の形：a=0が真上。W=横の半分 U=上の高さ D=下 yc=中心の高さ n=角ばり
const sec = (a, W, U, D, yc, n = 2) => { const c = cos(a), s = abs(sin(a)); const v = c > 0 ? U : D; const r = pow(pow(s / W, n) + pow(abs(c) / v, n), -1 / n); return c < -.02 ? pow(pow(r, -9) + pow(yc / -c, -9), -1 / 9) : r; };
const sat = x => clamp(x), S = smooth;

// ── パンごとの形： f(X,a,k,o) X=-1〜1（長い向き） a=角度 k=0生地/1焼けた  o={x,y,z, E=焼けやすさ, F=粉, T=さけ目, P=層の番号, C=切れ目の線}
const cutLine = (x, t, xk, tk, th, l) => { const dx = x - xk, dt = t - tk, c = cos(th), s = sin(th); return [dx * c + dt * s, -dx * s + dt * c, l]; };
function cuts(list, x, t, k, wm, o) {        // 切れ目：開いて中が見える・ふちが立つ
  let dr = 0, id = -1; for (const [xk, tk, th, l, two] of list) { id++;
    const [al, ac] = cutLine(x, t, xk, tk, th, l), e = 1 - (al / l) ** 2; if (e <= 0) { continue; } const w = wm * pow(e, .8) * k, q = ac / max(w, .001);
    o.C = max(o.C, exp(-((ac / .022) ** 2)) * S(0, .15, e)); if (exp(-((ac / .022) ** 2)) > .02) o.Ca = (id + (al / l + 1) / 2) / list.length;
    if (k > 0) {
      const m = S(w + .010, w - .034, abs(ac)); if (m > 0) { const b = two ? 1 - q * q : 1 - ((q + .35) / 1.35) ** 2; dr += m * (-.062 + .058 * max(0, b) + .016 * n3(ac * 22, al * 7, 3) * S(0, .05, hypot(x, t - 0) + (two ? 0 : 1)) + .005 * n3(ac * 50, al * 11, 8)); o.T = max(o.T, m); o.E = lerp(o.E, .60 + .22 * n3(ac * 22, al * 5, 5) + .15 * max(0, b), m); o.F *= 1 - m; }
      const lip = (d, amp) => { const g = S(-.034, .006, d) * exp(-max(0, d) / .070); if (g > .01) { dr += g * amp * pow(e, .5); o.E += g * .55; o.F *= 1 - g * .7; } }; lip(ac - w, two ? .050 : .088); if (two) lip(-ac - w, .050); else { const g = exp(-(((ac + w) / .03) ** 2)); dr += g * .006; }
    }
  } return dr;
}
const FR = [-1.34, -.67, 0, .67, 1.34].map(x => [x, 0, .36, .50, 0]), CP = [[0, 0, PI / 4, .78, 1], [0, 0, -PI / 4, .78, 1]];
export const SHAPE = {
  french(X, a, k, o) { const q = pow(max(0, 1 - pow(abs(X), 3.0)), .56), L = 2.0; o.x = X * L * lerp(.985, 1, k); const W = lerp(.325, .45, k) * q * (1 + .03 * k * cos(o.x * 7.3)), H = lerp(.46, .74, k) * q, yc = H * .40; let r = sec(a, W, H * .60, H * .5, yc, 2.05);
    o.E = 1.02 + .16 * pow(abs(X), 6) - .34 * S(1.7, 2.3, abs(a)); o.F = .52 * S(2.0, .9, abs(a)); const t = a * W * 1.02; if (abs(a) < 1.5) r += cuts(FR, o.x, t, k, .150, o); r += .010 * f3(o.x * 2.2, a * 1.4, 1) * q; o.y = yc + r * cos(a); o.z = r * sin(a); },
  kuro(X, a, k, o) { const A = abs(X), q = .13 + .87 * pow(max(0, 1 - pow(A, 1.55)), .95), end = sqrt(max(0, 1 - pow(A, 14))), L = 1.62, W = lerp(.36, .565, k) * q * end, H = lerp(.62, 1.0, k) * q * end, yc = H * .43;
    const ph = A * 4.55 + .34 + .20 * cos(a + .5 * sign(X)) + .05 * f3(X * 3, a, 4), f = ph - floor(ph), g = S(0, .42, f) * .62 + .38 * f, dr = S(1, .955, f), am = lerp(.07, .165, k); let r = sec(a, W, H * .57, H * .5, yc, 2) * lerp(1 + am * (g * dr - .52), 1.03, S(-.30, -.72, cos(a)));
    r += k * .012 * n3(a * 9, X * 16, 2) * q; o.P = ph; o.E = .80 + .50 * g * dr - .22 * S(.18, 0, f) - .18 * S(1.9, 2.6, abs(a)) + .2 * pow(A, 5); o.F = 0; const x = X * L, z = r * sin(a), R = 1.42, th = x / R; o.y = yc + r * cos(a); o.x = (R - z) * sin(th); o.z = R - (R - z) * cos(th) - .30; },
  shoku(X, a, k, o) { const A = abs(X), L = 1.17, q = pow(max(0, 1 - pow(A, 9)), 1 / 9), ed = A > .985 ? sqrt(max(0, 1 - ((A - .985) / .01499) ** 2)) : 1, hump = pow(abs(cos(1.5 * PI * min(A, .995))), .50), up = max(0, cos(a)); o.x = X * L; const W = .615 * q * (1 + k * S(.18, .5, cos(a)) * (.075 * hump - .02)), yc = .46, U = lerp(.34 + .11 * hump, .66 + .27 * hump, k) * pow(q, .5); let r = sec(a, W, U, .46, yc, lerp(4.6, 2.75, up * k)); if (cos(a) < -.02) r = min(r, sec(a, W, .46, .46, yc, 9));
    o.y = yc + r * cos(a); o.z = r * sin(a); const h = o.y; o.E = lerp(.74, 1.12, S(.86, 1.12, h)) - .30 * k * exp(-(((h - .93) / .05) ** 2)) - .20 * (1 - hump) * S(.9, 1.0, h) + .16 * S(1.2, 1.42, h); o.F = 0; r = (r + .010 * f3(o.x * 2.6, o.y * 2.6, o.z * 2.6)) * ed; o.y = yc + r * cos(a); o.z = r * sin(a); },
  melon(X, a, k, o) { const R = lerp(.70, .86, k), q = sqrt(max(0, 1 - X * X)), yc = lerp(.26, .32, k); o.x = X * R; let r = sec(a, R * q, lerp(.44, .60, k) * q, yc * 1.5 * q, yc, 2.12); let y = yc + r * cos(a), z = r * sin(a); const u = (o.x + z) * .7071, v = (o.x - z) * .7071, sp = .335, d = min(abs(u - sp * Math.round(u / sp)), abs(v - sp * Math.round(v / sp))), top = S(.20, .34, y), gw = lerp(.018, .036, k);
    const wob = .012 * n3(u * 9, v * 9, 1); r += top * (.045 - .070 * exp(-(((d + wob * k) / gw) ** 2)) + .022 * S(0, .15, d) + k * .010 * f3(o.x * 9, y * 9, z * 9)); o.P = d; o.T = top; o.E = lerp(.98, .46, top) + top * (.20 * S(.05, .16, d) - .10) + .34 * top * S(.62, .30, y); o.F = 0; o.y = yc + r * cos(a); o.z = r * sin(a); },
  an(X, a, k, o) { const R = lerp(.62, .80, k), q = sqrt(max(0, 1 - X * X)), yc = lerp(.22, .27, k); o.x = X * R; let r = sec(a, R * q, lerp(.40, .52, k) * q, yc * 1.6 * q, yc, 2.05), y = yc + r * cos(a), z = r * sin(a), p = hypot(o.x, z); if (cos(a) > 0) r -= (.05 + .03 * k) * exp(-((p / .15) ** 2)) - .006 * exp(-(((p - .22) / .07) ** 2)); r += .006 * f3(o.x * 3, y * 3, z * 3); y = yc + r * cos(a);
    o.E = lerp(.42, 1.12, S(.10, .44, y)) - .10 * exp(-((p / .13) ** 2)) * S(.4, .6, y); o.F = 0; o.y = y; o.z = r * sin(a); },
  campa(X, a, k, o) { const R = lerp(.98, 1.16, k), q = sqrt(max(0, 1 - X * X)), yc = lerp(.30, .37, k); o.x = X * R; let r = sec(a, R * q, lerp(.52, .74, k) * q, yc * 1.5 * q, yc, 2.1), y = yc + r * cos(a), z = r * sin(a), p = hypot(o.x, z); const top = S(.35, .55, y), ring = .5 + .5 * cos(p * 2 * PI / .150);
    o.E = 1.16 - .25 * S(.3, .05, y); o.F = top * (.16 + .84 * pow(ring, 1.4)) * .98 + (1 - top) * .28; r += top * .010 * ring; if (cos(a) > .1) r += cuts(CP, o.x, z, k, .150, o) * 1.15; r += .016 * f3(o.x * 2, y * 2, z * 2); o.y = yc + r * cos(a); o.z = r * sin(a); },
};
export const CUTS = { french: FR, campa: CP };
export const LEN = { french: 2, kuro: 1.6, shoku: 1.17, melon: .86, an: .8, campa: 1.16 };
const xOf = (id, s) => { const A = abs(s), g = sign(s); if (id === 'shoku') return g * (A < .7 ? A / .7 * .935 : .935 + .065 * (1 - pow(1 - (A - .7) / .3, 3))); if (id === 'french') return g * (1 - pow(1 - A, 1.35)); if (id === 'kuro') return g * (A < .88 ? A / .88 * .95 : .95 + .05 * sin((A - .88) / .12 * PI / 2)); return sin(s * PI / 2); };

// ── 形を作る。nu=まわり nv=長い向き（偶数）
export function build(id, nu = 200, nv = 200) {
  const f = SHAPE[id], N = (nu + 1) * (nv + 1), P0 = new Float32Array(N * 3), P1 = P0.slice(), P2 = P0.slice(), A = new Float32Array(N * 4), B = new Float32Array(N * 2), o = {}; const rb = { french: .60, kuro: .56, shoku: .74, melon: .56, an: .52, campa: .84 }[id];
  for (let j = 0, n = 0; j <= nv; j++) { const s = j / nv * 2 - 1, X = clamp(xOf(id, s), -.99999, .99999); for (let i = 0; i <= nu; i++, n++) {
    const a = (i % nu) / nu * 2 * PI, aa = a > PI ? a - 2 * PI : a; for (let k = 0; k < 2; k++) { o.E = 1; o.F = o.T = o.P = o.C = 0; o.Ca = 0; f(X, aa, k, o); const P = k ? P2 : P1; P[n * 3] = o.x; P[n * 3 + 1] = max(-.02, o.y); P[n * 3 + 2] = o.z; if (!k) { B[n * 2] = o.C; B[n * 2 + 1] = o.Ca; } }
    A[n * 4] = o.E; A[n * 4 + 1] = o.F; A[n * 4 + 2] = o.T; A[n * 4 + 3] = o.P;
    const xs = sin(s * PI / 2), q = sqrt(max(0, 1 - xs * xs)), yc = rb * .60, r = sec(aa, rb * 1.06 * q, rb * .84 * q, yc * 1.45 * q, yc, 2.05); P0[n * 3] = xs * rb * 1.06; P0[n * 3 + 1] = yc + r * cos(aa); P0[n * 3 + 2] = r * sin(aa);
  } }
  const w = nu + 1, nrm = P => { const M = new Int8Array(N * 4), g = (j, i) => (j * w + (i + nu) % nu) * 3; for (let j = 0, n = 0; j <= nv; j++) for (let i = 0; i <= nu; i++, n++) { const a = g(j, i + 1), b = g(j, i - 1), c = g(min(nv, j + 1), i), d = g(max(0, j - 1), i), ux = P[a] - P[b], uy = P[a + 1] - P[b + 1], uz = P[a + 2] - P[b + 2], vx = P[c] - P[d], vy = P[c + 1] - P[d + 1], vz = P[c + 2] - P[d + 2]; let x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, l = hypot(x, y, z); if (j === 0 || j === nv || l < 1e-9) { x = j < nv / 2 ? -1 : 1; y = .1; z = 0; l = 1; } M[n * 4] = x / l * 127; M[n * 4 + 1] = y / l * 127; M[n * 4 + 2] = z / l * 127; } return M; };
  const I = new Uint32Array(nu * nv * 6); for (let j = 0, n = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * w + i, b = a + 1, c = a + w, d = c + 1; I[n++] = a; I[n++] = b; I[n++] = c; I[n++] = b; I[n++] = d; I[n++] = c; }
  const at = { position: [P2, 3], p1: [P1, 3], p0: [P0, 3], normal: [nrm(P2), 4, 1], n1: [nrm(P1), 4, 1], n0: [nrm(P0), 4, 1], aA: [A, 4], aB: [B, 2] }, geo = (idx, C = at) => { const g = new THREE.BufferGeometry(); for (const k in C) { const [d, n, nz] = C[k]; const b = C[k].b ||= new THREE.BufferAttribute(d, n, !!nz); g.setAttribute(k, b); } g.setIndex(new THREE.BufferAttribute(idx, 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, .5, 0), 2.4); return g; };
  const half = nu * nv * 3, G = { all: geo(I), L: geo(I.subarray(0, half)), R: geo(I.subarray(half)) };
  // 切り口：まん中の輪を中心まで張る
  const m = nv / 2 * w, nr = 10, cn = (nr + 1) * w, C = { position: [new Float32Array(cn * 3), 3], p1: [new Float32Array(cn * 3), 3], p0: [new Float32Array(cn * 3), 3], aR: [new Float32Array(cn * 2), 2] }, cen = P => { let y0 = 9, y1 = -9, z = 0; for (let i = 0; i < nu; i++) { y0 = min(y0, P[(m + i) * 3 + 1]); y1 = max(y1, P[(m + i) * 3 + 1]); z += P[(m + i) * 3 + 2] / nu; } return [P[m * 3], (y0 + y1) / 2, z]; }, cs = [cen(P2), cen(P1), cen(P0)], src = [P2, P1, P0], dst = [C.position[0], C.p1[0], C.p0[0]];
  for (let r = 0, n = 0; r <= nr; r++) for (let i = 0; i <= nu; i++, n++) { const k = r / nr, q = (m + i) * 3; for (let t = 0; t < 3; t++) for (let e = 0; e < 3; e++) dst[t][n * 3 + e] = lerp(cs[t][e], src[t][q + e], k); C.aR[0][n * 2] = k; C.aR[0][n * 2 + 1] = hypot(P2[q + 1] - cs[0][1], P2[q + 2] - cs[0][2]); }
  const CI = new Uint32Array(nr * nu * 6); for (let r = 0, n = 0; r < nr; r++) for (let i = 0; i < nu; i++) { const a = r * w + i, b = a + 1, c = a + w, d = c + 1; CI[n++] = a; CI[n++] = c; CI[n++] = b; CI[n++] = b; CI[n++] = c; CI[n++] = d; }
  G.cap = geo(CI, C); G.P = [P0, P1, P2]; G.nu = nu; G.nv = nv; G.cy = cs[0][1]; return G;
}

// ── 皮の模様（1枚の絵に、かたむき・高さ・むらを入れる）
let TX = null;
export function textures(r) {
  if (TX) return TX; const H = `${NOISE}
float P(vec2 x,float p,float s){vec2 i=floor(x),f=fract(x);f=f*f*f*(f*(f*6.-15.)+10.);
#define H(o) h13(vec3(mod(i+o,p),s))
return mix(mix(H(vec2(0)),H(vec2(1,0)),f.x),mix(H(vec2(0,1)),H(vec2(1,1)),f.x),f.y);}
float F(vec2 u,float p,float s){float a=.5,r=0.;for(int i=0;i<6;i++){r+=a*P(u*p,p,s+float(i)*7.);p*=2.;a*=.52;}return r;}
vec3 V(vec2 u,float p,float s){vec2 x=u*p,i=floor(x),f=fract(x);float a=9.,b=9.,id=0.;for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){vec2 o=vec2(z,y),c=mod(i+o,p);vec2 q=o+.15+.7*vec2(h13(vec3(c,s)),h13(vec3(c,s+9.)))-f;float d=dot(q,q);if(d<a){b=a;a=d;id=h13(vec3(c,s+21.));}else if(d<b)b=d;}return vec3(sqrt(a),sqrt(b),id);}
`;
  const mk = (body, size, fl) => { const rt = new THREE.WebGLRenderTarget(size, size, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, depthBuffer: false, anisotropy: 8, type: THREE.HalfFloatType }), m = fs(`${H}${body}void main(){float e=${(1 / size).toFixed(7)};vec2 c=S(vUv);gl_FragColor=vec4((S(vUv+vec2(e,0.)).x-S(vUv-vec2(e,0.)).x)*${(size / 2).toFixed(1)},(S(vUv+vec2(0.,e)).x-S(vUv-vec2(0.,e)).x)*${(size / 2).toFixed(1)},c);}`), o = r.getRenderTarget(); pass(r, m, rt); r.setRenderTarget(o); m.dispose(); return rt.texture; };
  // 皮：小さなふくらみ（火ぶくれ）＋細かいしわ
  const crust = mk(`float bl(vec2 u,float p,float s,float th){vec3 v=V(u,p,s);float r=.16+.30*fract(v.z*7.);return step(th,v.z)*pow(max(0.,1.-v.x*v.x/(r*r)),1.4)*r;}
vec2 S(vec2 u){vec2 w=u+.02*vec2(P(u*6.,6.,3.),P(u*6.,6.,5.));float h=.022*bl(w,13.,2.,.45)+.013*bl(w,29.,4.,.4)+.006*bl(w,57.,6.,.35);h+=.010*F(u,12.,30.)+.0035*F(u,70.,50.);return vec2(h,F(u,5.,80.));}`, 1024);
  // 切り口の気泡：r,g=かたむき b=深さ(0=表面 1=深い) a=むら。大きさのちがう泡を重ねる
  const pore = (big, n, wall) => mk(`float hole(vec2 u,float p,float s,float th,float k){vec2 w=u+.6/p*vec2(P(u*p,p,s+3.)-.5,P(u*p,p,s+5.)-.5);vec3 v=V(w,p,s);float e=v.y-v.x;return step(th,v.z)*smoothstep(${wall},${wall}+.42,e)*k;}
vec2 S(vec2 u){float h=${big};h=max(h,hole(u,${n}.,7.,.12,.62));h=max(h,hole(u,${n * 2}.,11.,.1,.42));h=max(h,hole(u,${n * 4}.,13.,.05,.24));h=clamp(h+.10*(F(u,24.,60.)-.5),0.,1.);return vec2(h*.03,h);}`, 1024);
  TX = { crust, open: pore('max(hole(u,5.,1.,.50,1.),hole(u,9.,3.,.35,.85))', 17, '.05'), fine: pore('hole(u,17.,3.,.55,.55)', 30, '.06'), mid: pore('max(hole(u,8.,1.,.62,.95),hole(u,13.,3.,.4,.75))', 23, '.05') }; return TX;
}

// ── 焼き色（生地 → きつね色 → こげ茶 → 炭）
const RAMP = `vec3 ramp(float b){const vec3 c0=vec3(.80,.690,.500),c1=vec3(.80,.610,.330),c2=vec3(.690,.400,.135),c3=vec3(.400,.180,.050),c4=vec3(.165,.060,.020),c5=vec3(.036,.015,.008),c6=vec3(.010,.007,.006);b=clamp(b,0.,1.6);
if(b<.22)return mix(c0,c1,b/.22);if(b<.44)return mix(c1,c2,(b-.22)/.22);if(b<.68)return mix(c2,c3,(b-.44)/.24);if(b<.95)return mix(c3,c4,(b-.68)/.27);if(b<1.22)return mix(c4,c5,(b-.95)/.27);return mix(c5,c6,min(1.,(b-1.22)/.3));}`;
const VA = `attribute vec3 p0,p1;attribute vec4 n0,n1;attribute vec4 aA;attribute vec2 aB;uniform vec4 uM;uniform vec2 uC;varying vec3 vBp,vBn;varying vec4 vA;varying vec2 vB;varying mat3 vBm;
`;
const MORPH = `transformed=mix(mix(p0*uM.w,p1,uM.x),position,uM.y);float cL=aB.x*step(aB.y,uC.x)*(1.-uM.y);transformed-=normalize(n1.xyz+vec3(0.,.001,0.))*cL*.072;transformed.y*=1.-uM.z*.16*smoothstep(.2,1.,transformed.y);`;
export const KIND = { french: 0, kuro: 1, shoku: 2, melon: 3, an: 4, campa: 5 };
// uM=(形を作った度, ふくらみ, しぼみ, 丸い生地の大きさ) uB=(焼き色, つや, 粉, 熱) uC=(切れ目の進み, 卵液の進み)
export function breadMat(r, id) {
  const T = textures(r), U = { uM: { value: new THREE.Vector4(1, 1, 0, 1) }, uB: { value: new THREE.Vector4(.6, .5, 1, 0) }, uC: { value: new THREE.Vector2(1, 1) }, tC: { value: T.crust }, uN: { value: { french: .62, kuro: .42, shoku: .30, melon: .55, an: .13, campa: .72 }[id] } }, k = KIND[id];
  const m = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: .6, clearcoat: 1, clearcoatRoughness: .28, specularIntensity: .7 }); m.userData.U = U; m.defines = { ...m.defines, KD: k };
  m.onBeforeCompile = s => { Object.assign(s.uniforms, U);
    s.vertexShader = VA + s.vertexShader.replace('#include <beginnormal_vertex>', 'vec3 objectNormal=normalize(mix(mix(n0.xyz,n1.xyz,uM.x),normal,uM.y));').replace('#include <begin_vertex>', `vec3 transformed;${MORPH}
mat4 bM=modelMatrix;
#ifdef USE_INSTANCING
bM=bM*instanceMatrix;
#endif
vBp=mix(p1,position,.75);vBn=objectNormal;vA=vec4(mix(1.,aA.x,.35+.65*uM.y),aA.yzw);vB=vec2(cL,aB.y);vBm=mat3(viewMatrix)*mat3(bM);`);
    s.fragmentShader = `varying vec3 vBp,vBn;varying vec4 vA;varying vec2 vB;varying mat3 vBm;uniform vec4 uB,uM;uniform vec2 uC;uniform float uN;uniform sampler2D tC;${NOISE}${RAMP}
vec3 tG;vec4 tri(vec3 p,vec3 w){vec4 a=texture2D(tC,p.zy),b=texture2D(tC,p.xz),c=texture2D(tC,p.xy);tG=vec3(0.,a.y,a.x)*w.x+vec3(b.x,0.,b.y)*w.y+vec3(c.x,c.y,0.)*w.z;return a*w.x+b*w.y+c*w.z;}float bFl,bCo,bDry;vec3 bG;
` + s.fragmentShader.replace('#include <map_fragment>', `
vec3 bw=pow(abs(normalize(vBn)),vec3(4.));bw/=bw.x+bw.y+bw.z;float E=vA.x,TR=clamp(vA.z,0.,1.)*uM.y;
vec4 q1=tri(vBp*.80+.17,bw);bG=tG*.80;vec4 q2=tri(vBp.zxy*2.3+.4,bw.zxy);bG+=tG.yzx*2.3*.26;
float mo=q1.w*.65+q2.w*.35,hh=q1.z;float B=uB.x*E*(.70+.62*mo);
#if KD==3
TR=0.;float ck=smoothstep(.05,.0,abs(q2.w-.5))*smoothstep(.02,.10,vA.w)*vA.z;B*=mix(1.,.86,ck);
#endif
#if KD==1
float pf=fract(vA.w),ls=smoothstep(.70,.98,pf)*uM.y;float ln=sin((pf-.70)*150.+4.*q2.w)*.5+.5;B*=1.-.30*ls*ln;B*=1.+.35*smoothstep(.95,1.,pf);bG+=normalize(vBn.zxy+.1)*0.;hh+=ls*ln*.01;
#endif
B+=uB.x*smoothstep(.006,.018,hh)*.09;
B*=1.-TR*.12;vec3 col=ramp(B);float raw=1.-smoothstep(.0,.30,B);
#if KD==3
col=mix(col,col*vec3(1.08,1.0,.82)+vec3(.065,.040,.006),vA.z*(1.-smoothstep(.35,.8,B)));col*=1.-.30*ck*(1.-raw);
#endif
#if KD==5
col=mix(col,col*vec3(.90,.86,.84),.7*(1.-smoothstep(.5,1.,B)));
#endif
#if KD==0||KD==5
{float fb=n3(vec3(vBp.x*34.,vBp.y*34.,vBp.z*9.));col=mix(col,mix(col,vec3(.80,.58,.30),.42)*(.72+.5*fb),TR*(1.-smoothstep(.75,1.15,B)));bG*=1.-.4*TR;}
#endif
// 粉
float fn=texture2D(tC,vBp.xz*1.35+vBp.y*.4).w,fs2=n3(vBp*62.);float fv=vA.y*uB.z*clamp(vBn.y*1.5+.5,0.,1.);bFl=smoothstep(.62,.98,fv*.62+fn*.42+fs2*.13)*.93*smoothstep(0.,.12,vA.y);
bFl*=1.-TR;col=mix(col,vec3(.86,.80,.70)*(.9+.1*fs2),bFl);
// 切れ目を入れたばかりの線
col=mix(col,vec3(.50,.37,.22),clamp(vB.x*1.2,0.,1.)*.8);
#if KD==3
{vec3 sp=mat3(.6,.48,-.64,-.8,.36,-.48,0.,.8,.6)*vBp*64.;vec3 g=floor(sp),f=fract(sp)-.5;float s=h13(g);float su=step(.72,s)*smoothstep(.46,.26,length(f))*vA.z*smoothstep(.015,.05,vA.w);col=mix(col,vec3(.96,.93,.87),su*.60);}
#endif
float bot=smoothstep(.10,.0,vBp.y);col*=1.-.25*bot*(1.-raw);bDry=raw;
diffuseColor.rgb=col;`).replace('#include <roughnessmap_fragment>', `float roughnessFactor=mix(.60,.46,smoothstep(.2,.8,B));roughnessFactor=mix(roughnessFactor,.95,bFl);roughnessFactor=mix(roughnessFactor,.82,TR);roughnessFactor+=.12*(mo-.5);
#if KD==3
roughnessFactor=mix(roughnessFactor,.78,vA.z);
#endif`).replace('#include <normal_fragment_maps>', `{float am=mix(1.,.28,bDry);vec3 g=vBm*bG*am*uN;g-=normal*dot(g,normal);normal=normalize(normal-g*1.55*(1.-.6*bFl));
#if KD==1
vec3 e=vBm*vec3(sign(vBp.x),0.,0.);e-=normal*dot(e,normal);normal=normalize(normal+e*cos((pf-.70)*150.+4.*q2.w)*.42*ls);
#endif
}`).replace('#include <clearcoat_normal_fragment_begin>', 'vec3 nonPerturbedNormal2=normal;vec3 clearcoatNormal=normalize(mix(nonPerturbedNormal,normal,.62));').replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>
material.clearcoat=uB.y*(1.-bFl)*(1.-.9*TR)*(.75+.5*mo);
#if KD==3
material.clearcoat*=1.-vA.z*.85;
#endif`).replace('#include <opaque_fragment>', `
// うすい所と、生地の中を通った光（やわらかく明るくする）
float nv=clamp(dot(normal,normalize(vViewPosition)),0.,1.);outgoingLight+=diffuseColor.rgb*vec3(.20,.13,.07)*mix(.35,1.,bDry)*(irradiance.r+.25)*.35*(1.-.5*nv);
outgoingLight+=vec3(1.4,.30,.05)*uB.w*(.05+.4*pow(1.-nv,2.))*smoothstep(.2,1.,B);
#include <opaque_fragment>`); };
  m.customProgramCacheKey = () => 'bread' + k; return m;
}
export function depthMat(mat) { const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); m.onBeforeCompile = s => { Object.assign(s.uniforms, mat.userData.U); s.vertexShader = VA + s.vertexShader.replace('#include <begin_vertex>', `vec3 transformed;${MORPH}`); }; m.customProgramCacheKey = () => 'breadD'; return m; }

// ── 切り口（中の気泡・あん・層）
const CK = { french: 'open', kuro: 'open', shoku: 'fine', melon: 'fine', an: 'fine', campa: 'mid' }, CS = { french: .92, kuro: .62, shoku: 1.0, melon: 1.05, an: 1.1, campa: .80 };
export function crumbMat(r, id, bm) {
  const T = textures(r), k = KIND[id], U = { uM: bm.userData.U.uM, uB: bm.userData.U.uB, tP: { value: T[CK[id]] }, uS: { value: CS[id] }, uK: { value: new THREE.Vector3(.05, 0, 0) } };   // uK=(皮の厚さ, 生焼け, 0)
  const m = new THREE.MeshPhysicalMaterial({ roughness: .8, color: 0xffffff, side: THREE.DoubleSide, sheen: .3, sheenRoughness: .6, sheenColor: new THREE.Color(1, .9, .75) }); m.userData.U = U; m.defines = { ...m.defines, KD: k };
  m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = `attribute vec3 p0,p1;attribute vec2 aR;uniform vec4 uM;varying vec2 vR;varying vec3 vQ,vT;varying mat3 vQm;
` + s.vertexShader.replace('#include <beginnormal_vertex>', 'vec3 objectNormal=vec3(1.,0.,0.);').replace('#include <begin_vertex>', `vec3 transformed=mix(mix(p0*uM.w,p1,uM.x),position,uM.y);transformed.y*=1.-uM.z*.16*smoothstep(.2,1.,transformed.y);vR=aR;vQ=transformed;vQm=mat3(viewMatrix)*mat3(modelMatrix);vT=(inverse(modelMatrix)*vec4(cameraPosition,1.)).xyz-transformed;`);
    s.fragmentShader = `varying vec2 vR;varying vec3 vQ,vT;varying mat3 vQm;uniform vec4 uB,uM;uniform sampler2D tP;uniform float uS;uniform vec3 uK;${NOISE}${RAMP}vec2 cG;float cAO;
` + s.fragmentShader.replace('#include <map_fragment>', `
vec2 p=vQ.zy;float ed=(1.-vR.x)*vR.y;vec3 vd=normalize(vT);float sx=vd.x>=0.?1.:-1.;vec2 st=-vd.zy/max(abs(vd.x),.25)*.055;
float nz=n2(p*5.)-.5;float ske=smoothstep(uK.x*.9,uK.x*2.2+.03,ed);
vec2 uv=p*uS+.31;float str=1.;
#if KD==0
uv.y*=1.12;
#endif
#if KD==1
vec2 c=p-vec2(0.,.42);float an=atan(c.x,c.y),rr=length(c);uv=vec2((rr*5.2+an*.159*1.+.25*nz)*.62,an*.42*(.4+rr*1.3))*vec2(.62,1.)+.2;
#endif
float h=0.,ly=0.;vec2 q=uv;for(int i=0;i<12;i++){vec4 t=texture2D(tP,q);h=t.w*ske;if(h<=ly)break;ly+=1./12.;q=uv+st*uS*ly;}
vec4 tx=texture2D(tP,q);h=tx.w*ske;cG=tx.xy*ske;cAO=1.-h*.42;
vec3 cr=vec3(.97,.90,.75);
#if KD==0
cr=vec3(.97,.90,.75);
#endif
#if KD==1
cr=vec3(.94,.79,.48);
#endif
#if KD==2
cr=vec3(1.,.96,.87);
#endif
#if KD==5
cr=vec3(.78,.64,.46);
#endif
vec3 col=cr*mix(vec3(1.),vec3(.74,.56,.36),h);col*=.95+.1*n2(p*90.);
col=mix(col,vec3(.66,.52,.34),uK.y*smoothstep(.12,.42,ed)*.8);
#if KD==4
{vec2 c=(p-vec2(0.,.31))/vec2(.50,.205);float d=length(c)+.05*nz+.03*(n2(p*22.)-.5);float gap=smoothstep(.98,1.03,length((p-vec2(0.,.37))/vec2(.46,.20)))*1.;float f=smoothstep(1.02,.97,d);float g=(1.-gap)*(1.-f);col=mix(col,vec3(.30,.17,.09),g*.8);cAO*=1.-.5*g;vec3 an=vec3(.050,.014,.016)*(.7+.9*n2(p*40.))+vec3(.03,.008,.01)*step(.62,n2(p*15.+3.));col=mix(col,an,f);cG=mix(cG,vec2(n2(p*26.)-n2(p*26.+vec2(.6,0.)),n2(p*26.)-n2(p*26.+vec2(0.,.6)))*2.4,f);str=1.-f;}
#endif
#if KD==3
{float ck=smoothstep(.115,.085,ed+.02*nz)*smoothstep(.20,.34,vQ.y);col=mix(col,vec3(.86,.66,.30)*(.8+.35*n2(p*70.)),ck);cG*=1.-ck*.7;}
#endif
float cb=uB.x*(1.-smoothstep(0.,uK.x*1.25,ed+.012*nz));col=mix(col,ramp(cb*1.02),smoothstep(.02,.22,cb));col=mix(col,ramp(uB.x*.35)*.96,smoothstep(uK.x*2.6,uK.x*.9,ed)*(1.-smoothstep(.02,.22,cb))*.6);
diffuseColor.rgb=col*mix(1.,cAO,.75);`).replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>
{vec3 fx=vQm*vec3(sx,0.,0.);normal=normalize(fx);vec3 g=vQm*vec3(0.,cG.y,cG.x);normal=normalize(normal+g*.62);}`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(.42,.78,str);').replace('#include <opaque_fragment>', `outgoingLight+=diffuseColor.rgb*vec3(.30,.235,.16)*(1.-.45*h);
#include <opaque_fragment>`); };
  m.customProgramCacheKey = () => 'crumb' + k; return m;
}
