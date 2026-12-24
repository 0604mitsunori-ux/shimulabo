// 波紋 3D（上の図の水面の格子＝高さの配列をそのまま読み、同じ波を「高さ」で見せる。3D側では波の計算をしない）
// 向き：上の図の左右＝x（右が＋）、上の図の上下＝z（上が奥＝−z、下が手前＝＋z）。真上から見ると上の図と同じ向きになる
// 色は上の図と同じ式（c=128+高さ → 赤c×0.3・緑c×0.6・青c）。高さは見やすいように誇張（HS）。上の図の色の範囲（−128〜127）で頭打ち
import { THREE, createView, water } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const S = window.__ripple;
if (!S) throw new Error('ripple: 2D is not ready');
const GW = S.GW, GH = S.GH;            // 上の図の格子（160×120）
const LX = 16, LZ = 12;                // 水面の大きさ（4:3。上の図と同じ比）
const HS = 0.018;                      // 高さの誇張：格子の値1 → 0.018（値128で約2.3）
const HMAX = 128 * HS, DEPTH = HMAX + 0.3;

const v = createView($('view3d'), {
  views: {
    persp: { tgt: [0, -1.3, 0.6], dist: 27, th: 0.5, ph: 0.55 },   // 模型（16×12×高さ約5）の全体が入る距離を計算して決めた
    top: { tgt: [0, 0, 0], dist: 26, th: 0, ph: 1.5 },             // 画面の右＝x＋、画面の上＝z−（上の図と同じ向き）
    side: { tgt: [0, -0.8, 0], dist: 23.5, th: 0, ph: 0.12 },         // 手前（上の図の下の辺）から、ほぼ水平に見る
  },
  camRow: '#camRow3d', bg: 0x0b1020, shadows: false, minDist: 8, maxDist: 70,
});
const { scene } = v;
v.hemi.intensity = 1.2; v.sun.intensity = 3.0; v.sun.position.set(-10, 9, -7);   // 左奥の低めの光（波の斜面に明るい・暗いがつく）

// ---- 水面（最初に1回だけ作り、毎コマ 高さ・法線・色だけ書きかえる）。スマホは格子を半分に間引く ----
const STEP = v.mobile ? 2 : 1, NX = Math.round(GW / STEP), NZ = Math.round(GH / STEP), NV = NX * NZ;
const geo = new THREE.PlaneGeometry(LX, LZ, NX - 1, NZ - 1); geo.rotateX(-Math.PI / 2);   // 頂点の並び：奥（上の図の上）の行から手前へ、各行は左から右へ
const pos = geo.attributes.position, nor = geo.attributes.normal;
const col = new THREE.BufferAttribute(new Float32Array(NV * 3), 3); geo.setAttribute('color', col);
[pos, nor, col].forEach(a => a.setUsage(THREE.DynamicDrawUsage));
const src = new Int32Array(NV), hh = new Float32Array(NV);   // src＝頂点が読む格子の番号（外周は壁なので −1＝高さ0）
for (let iz = 0; iz < NZ; iz++) for (let ix = 0; ix < NX; ix++) {
  const edge = ix === 0 || iz === 0 || ix === NX - 1 || iz === NZ - 1;
  src[iz * NX + ix] = edge ? -1 : Math.round(iz * (GH - 1) / (NZ - 1)) * GW + Math.round(ix * (GW - 1) / (NX - 1));
}
const lin = x => x <= 0.04045 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4);   // 上の図の色（sRGB）を3Dの色に直す
const LR = new Float32Array(256), LG = new Float32Array(256), LB = new Float32Array(256);
for (let c = 0; c < 256; c++) { LR[c] = lin(c * 0.3 / 255); LG[c] = lin(c * 0.6 / 255); LB[c] = lin(c / 255); }
const surf = new THREE.Mesh(geo, new THREE.MeshPhongMaterial({ color: 0xffffff, vertexColors: true, specular: 0x8a9db3, shininess: 40, side: THREE.DoubleSide }));
surf.frustumCulled = false; scene.add(surf);
const KX = (NX - 1) / (2 * LX), KZ = (NZ - 1) / (2 * LZ);   // となりの頂点との高さの差 → かたむき
function write(h) {
  const P = pos.array, N = nor.array, C = col.array;
  for (let k = 0; k < NV; k++) {
    const s = src[k]; let a = s < 0 ? 0 : h[s];
    a = a < -128 ? -128 : a > 127 ? 127 : a;
    const y = a * HS, c = Math.round(128 + a), j = k * 3;
    hh[k] = y; P[j + 1] = y; C[j] = LR[c]; C[j + 1] = LG[c]; C[j + 2] = LB[c];
  }
  for (let iz = 0; iz < NZ; iz++) for (let ix = 0; ix < NX; ix++) {
    const k = iz * NX + ix, j = k * 3;
    const nx = (hh[ix > 0 ? k - 1 : k] - hh[ix < NX - 1 ? k + 1 : k]) * KX, nz = (hh[iz > 0 ? k - NX : k] - hh[iz < NZ - 1 ? k + NX : k]) * KZ;
    const inv = 1 / Math.sqrt(nx * nx + 1 + nz * nz);
    N[j] = nx * inv; N[j + 1] = inv; N[j + 2] = nz * inv;
  }
  pos.needsUpdate = nor.needsUpdate = col.needsUpdate = true;
}

// ---- 水そう（静かなときの水面より下を半透明の箱で見せる。上の面は描かない）と、静かなときの水面の線 ----
const wall = water(0.42, 0x1c4f9c), none = new THREE.MeshBasicMaterial({ visible: false });
const tank = new THREE.Mesh(new THREE.BoxGeometry(LX, DEPTH, LZ), [wall, wall, none, wall, wall, wall]); tank.position.y = -DEPTH / 2; scene.add(tank);
{ const x = LX / 2 + 0.02, z = LZ / 2 + 0.02, y = 0.01;
  scene.add(new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(-x, y, -z), new THREE.Vector3(x, y, -z), new THREE.Vector3(x, y, z), new THREE.Vector3(-x, y, z)]), new THREE.LineBasicMaterial({ color: 0x9cc4ff, transparent: true, opacity: 0.6 }))); }

const SM = innerWidth < 520;
const lTL = v.label(SM ? '左上' : '上の図の左上', [-LX / 2, 0.3, -LZ / 2], { sub: false });
const hud = $('hud3d');
if (SM) { hud.style.fontSize = '11px'; hud.style.padding = '3px 6px'; hud.style.left = hud.style.top = '6px'; }
// 動きを減らす設定の端末では止めておき、上の図をさわった 0.7 秒後（輪が広がったころ）の形に書きかえる
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
let shot = performance.now() + 700, got = false;
if (!RM) { v.cam.dist *= 1.4; v.cam.th -= 0.6; }   // 出だしだけ、カメラがゆっくり寄る
if (RM) for (const e of ['input', 'click', 'touchstart']) (document.querySelector('.panel') || document).addEventListener(e, () => { shot = performance.now() + 700; got = false; }, { passive: true, capture: true });
let kA = NaN, kB = NaN, lastD = null;
v.onFrame(() => {
  if (RM) { if (got || performance.now() < shot) return; got = true; }
  const h = S.st().h;
  // 水面が変わったときだけ書きかえる（まばらに足した2つの数を前のコマと比べる。静まっているあいだは何もしない）
  let a = 0, b = 0; for (let i = 0; i < h.length; i += 7) { const x = h[i]; a += x < 0 ? -x : x; b += x * (1 + (i & 15)); }
  a = Math.round(a * 20); b = Math.round(b * 20);
  if (a !== kA || b !== kB) { kA = a; kB = b; write(h); }
  lTL.show = v.cam.ph < 1.15;            // 真上からは上の図と同じ向きなので、名前は出さない
  const d = $('damp') ? $('damp').value : '';
  if (d !== lastD) {
    lastD = d;
    hud.innerHTML = '水の粘り <b>' + d + '</b><br>' + (SM ? '上の図をタップ' : '<span style="font-size:11.5px">上の図をタップすると波が立ちます</span>');
  }
});
$('hud3d').style.display = '';

// ---- 保険：速くスクロールしたとき、共通部品の「見えているか」の判定が古いままで絵が止まることがある。見えているのに描かれていなければ、ここから描く ----
{ let vis = true, n = 0, seen = -1; v.onFrame(() => { n++; });
  new IntersectionObserver(es => { vis = es[es.length - 1].isIntersecting; }).observe(v.el);
  (function watch(now) { requestAnimationFrame(watch); if (vis && n === seen) { try { v.step(now); } catch (e) { window.__err = String(e && e.stack || e); } } seen = n; })(performance.now()); }
