import { THREE, createView, mat } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const v = createView($('view'), {
  views: { persp: { tgt: [0, 0, 0], dist: 16, th: 0.55, ph: 0.35 }, top: { tgt: [0, 0, 0], dist: 16, th: 0, ph: 1.45 }, front: { tgt: [0, 0, 0], dist: 16, th: 0, ph: 0.02 } },
  camRow: '#camRow', bg: 0xf3f0ea, minDist: 6, maxDist: 40, shadows: false,
});
const { scene } = v;
const S = 2.6, W = 3.4;   // 直方体（横W・たてS・高さS）
const PT = { A: [-W, S, S], B: [W, S, S], C: [W, S, -S], D: [-W, S, -S], E: [-W, -S, S], F: [W, -S, S], G: [W, -S, -S], H: [-W, -S, -S] };
const EDGES = ['AB', 'BC', 'CD', 'DA', 'EF', 'FG', 'GH', 'HE', 'AE', 'BF', 'CG', 'DH'];
const FACES = { ABCD: '上の面', EFGH: '下の面', ABFE: '手前の面', DCGH: '奥の面', ADHE: '左の面', BCGF: '右の面' };
Object.entries(PT).forEach(([k, p]) => v.label(k, p.map(x => x * 1.1)));
$('edges').innerHTML = EDGES.map((e, i) => '<button data-e="' + e + '"' + (i === 0 ? ' class="on"' : '') + '>辺' + e + '</button>').join('');
const COL = { sel: 0x22262b, para: 0x2f7fd0, cross: 0x3f9d5a, skew: 0xd6352b };
const grp = new THREE.Group(); scene.add(grp);
scene.add(new THREE.Mesh(new THREE.BoxGeometry(2 * W, 2 * S, 2 * S), mat(0xdfe6ea, { transparent: true, opacity: 0.35, depthWrite: false })));
const faceMesh = {};
for (const f of Object.keys(FACES)) { const p = [...f].map(c => new THREE.Vector3(...PT[c])); const g = new THREE.BufferGeometry().setFromPoints([p[0], p[1], p[2], p[0], p[2], p[3]]); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false })); scene.add(m); faceMesh[f] = m; }
const dir = e => new THREE.Vector3(...PT[e[1]]).sub(new THREE.Vector3(...PT[e[0]])).normalize();
function rel(a, b) { if (a === b) return 'sel'; if ([...a].some(c => b.includes(c))) return 'cross'; return Math.abs(dir(a).dot(dir(b))) > 0.99 ? 'para' : 'skew'; }
let cur = 'AB';
function build() {
  grp.clear(); const out = { para: [], cross: [], skew: [] };
  for (const e of EDGES) {
    const r = rel(cur, e); if (out[r]) out[r].push(e);
    const a = new THREE.Vector3(...PT[e[0]]), b = new THREE.Vector3(...PT[e[1]]), len = a.distanceTo(b);
    const show = r === 'sel' || $('show_' + r).checked;
    const m = new THREE.Mesh(new THREE.CylinderGeometry(r === 'sel' ? 0.13 : 0.09, r === 'sel' ? 0.13 : 0.09, len, 12), mat(show ? COL[r] : 0xb9bec4));
    m.position.copy(a).add(b).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize()); grp.add(m);
  }
  // 面との関係：辺をふくむ面／平行な面／垂直な面
  const fo = { in: [], para: [], perp: [] };
  for (const f of Object.keys(FACES)) { const n = [...cur].filter(c => f.includes(c)).length; const k = n === 2 ? 'in' : n === 1 ? 'perp' : 'para'; fo[k].push(f); faceMesh[f].material.opacity = $('faces').checked && k !== 'in' ? 0.35 : 0; faceMesh[f].material.color.setHex(k === 'para' ? 0x2f7fd0 : 0x3f9d5a); }
  const L = a => a.map(e => '辺' + e).join('・');
  $('big').textContent = '辺' + cur; $('sub').textContent = 'この辺と、ほかの11本の辺の位置関係';
  $('sP').textContent = L(out.para); $('sX').textContent = L(out.cross); $('sN').textContent = L(out.skew);
  $('resNote').innerHTML = '<strong>ねじれの位置＝平行でもなく、交わりもしない。</strong><br>空間の中の2つの直線の位置関係は、①<span style="color:#3f9d5a;font-weight:800">交わる</span>、②<span style="color:#2f7fd0;font-weight:800">平行</span>、③<span style="color:#d6352b;font-weight:800">ねじれの位置</span> の3つです。①と②は同じ平面の上にありますが、③は同じ平面の上にありません。<br>辺' + cur + 'とねじれの位置にある辺は、「辺' + cur + 'と平行な辺（' + out.para.length + '本）」と「交わる辺（' + out.cross.length + '本）」をのぞいた <b>' + out.skew.length + '本</b> です。<br><b>面との関係</b>：辺' + cur + 'と平行な面は ' + fo.para.map(f => '面' + f).join('・') + '、垂直な面は ' + fo.perp.map(f => '面' + f).join('・') + ' です（辺' + cur + 'をふくむ面は ' + fo.in.map(f => '面' + f).join('・') + '）。';
  window.SHARE = '直方体の辺' + cur + 'と「ねじれの位置」にある辺は' + out.skew.length + '本（' + L(out.skew) + '）📐\n3Dで回して確かめる👇';
}
$('edges').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; cur = b.dataset.e; $('edges').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); build(); });
['show_para', 'show_cross', 'show_skew', 'faces'].forEach(k => $(k).addEventListener('change', build));
build();
