import { THREE, createView, mat } from '../../assets/three/sim3d.js';
import { animator, ease, line, burst, sprite } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI;
const v = createView($('view'), {
  views: { persp: { tgt: [0, 3, -1], dist: 31, th: 0.2, ph: 0.4 }, market: { tgt: [0, 1, 3], dist: 20, th: 0, ph: 0.55 }, graph: { tgt: [0, 5, -5], dist: 22, th: 0, ph: 0.05 } },
  camRow: '#camRow', bg: 0xf1f0ec, minDist: 8, maxDist: 70,
});
const { scene } = v, A = animator(v);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(70, 70), mat(0xe9e5dc)); floor.rotation.x = -PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
// 店
{ const t = new THREE.Mesh(new THREE.BoxGeometry(3, 1, 1.4), mat(0x8a6d3b)); t.position.set(0, 0.5, 3); t.castShadow = true; scene.add(t); const r = new THREE.Mesh(new THREE.BoxGeometry(3.6, 0.15, 2), mat(0xd6352b)); r.position.set(0, 2.6, 3); scene.add(r); [[-1.6, 2.1], [1.6, 2.1], [-1.6, 3.9], [1.6, 3.9]].forEach(([x, z]) => { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 2.6, 8), mat(0x22262b)); p.position.set(x, 1.3, z); scene.add(p); }); }
const tag = v.label('', [0, 3.3, 3], { accent: true });
v.label('買いたい人（需要）', [-6.5, 2.4, 3], { sub: true }); v.label('売りたい品物（供給）', [6.5, 2.4, 3], { sub: true });
const MAXN = 16, buyers = [], goods = [];
for (let i = 0; i < MAXN; i++) {
  const g = new THREE.Group(), b = new THREE.Mesh(new THREE.CapsuleGeometry(0.2, 0.45, 4, 8), new THREE.MeshStandardMaterial({ color: 0x3f8fd8 })); b.position.y = 0.5; const h = new THREE.Mesh(new THREE.SphereGeometry(0.18, 12, 8), mat(0xf2c9a0)); h.position.y = 1.05; g.add(b, h); b.castShadow = true;
  g.position.set(-2.6 - (i % 8) * 0.95, 0, 3 + (i < 8 ? -0.5 : 0.6)); g.userData = { b, s: 0 }; g.scale.setScalar(0.001); scene.add(g); buyers.push(g);
  const c = new THREE.Group(), box = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.5, 0.62), new THREE.MeshStandardMaterial({ color: 0xc99a5b })); box.position.y = 0.25; box.castShadow = true; const ap = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 8), mat(0xd6352b)); ap.position.y = 0.62; c.add(box, ap);
  c.position.set(2.6 + (i % 8) * 0.95, 0, 3 + (i < 8 ? -0.5 : 0.6)); c.userData = { box, s: 0 }; c.scale.setScalar(0.001); scene.add(c); goods.push(c);
}
// グラフ（横：数量、たて：価格）
const GX = -6, GZ = -5, GW = 12, GH = 9, QM = 160, PM = 700;
const board = new THREE.Mesh(new THREE.BoxGeometry(GW + 2.8, GH + 2.4, 0.15), mat(0xffffff)); board.position.set(GX + GW / 2 - 0.2, GH / 2 + 0.6, GZ - 0.1); scene.add(board);
const GP = (q, p, dz = 0.03) => new THREE.Vector3(GX + q / QM * GW, 0.9 + p / PM * GH, GZ + dz);
scene.add(line([GP(0, 0), GP(QM, 0)], 0x22262b), line([GP(0, 0), GP(0, PM)], 0x22262b));
for (let p = 100; p <= 600; p += 100) { const s = sprite(String(p), { size: 0.42 }); s.position.copy(GP(-9, p, 0.06)); scene.add(s); scene.add(line([GP(0, p), GP(QM, p)], 0xeceff2)); }
for (let q = 0; q <= 160; q += 40) { const s = sprite(String(q), { size: 0.42 }); s.position.copy(GP(q, -32, 0.06)); scene.add(s); }
v.label('価格（円）', [GX, GH + 1.6, GZ], { sub: true }); v.label('数量（こ）', [GX + GW + 0.9, 0.9, GZ], { sub: true });
const dL = line([[0, 0, 0], [0, 0, 0]], 0x3f8fd8), sL = line([[0, 0, 0], [0, 0, 0]], 0xd6352b), d0 = line([[0, 0, 0], [0, 0, 0]], 0x3f8fd8, { dashed: true }), s0 = line([[0, 0, 0], [0, 0, 0]], 0xd6352b, { dashed: true }), pL = line([[0, 0, 0], [0, 0, 0]], 0x22262b), gap = line([[0, 0, 0], [0, 0, 0]], 0xf0a23c);
scene.add(dL, sL, d0, s0, pL, gap);
const eq = new THREE.Mesh(new THREE.SphereGeometry(0.2, 16, 12), mat(0x3f9d5a)); scene.add(eq);
const lD = v.label('需要曲線', [0, 0, 0], { sub: true }), lS = v.label('供給曲線', [0, 0, 0], { sub: true }), lE = v.label('', [0, 0, 0], { accent: true });
const SH = { none: ['変化なし', 0, 0], dup: ['人気が出た（需要がふえる）', 30, 0], ddn: ['人気がなくなった（需要がへる）', -30, 0], sup: ['豊作で多くとれた（供給がふえる）', 0, 30], sdn: ['不作でとれない（供給がへる）', 0, -30] };
$('shift').innerHTML = Object.entries(SH).map(([k, s], i) => '<button data-k="' + k + '"' + (i ? '' : ' class="on"') + '>' + s[0] + '</button>').join('');
let dS = 0, sS = 0, key = 'none';
const D = (p, sh = dS) => Math.max(0, sh + 120 - 0.2 * p), S = (p, sh = sS) => Math.max(0, sh + 0.2 * p - 20), eqP = () => (140 + dS - sS) / 0.4;
const curve = (f, sh) => { const pts = []; for (let p = 0; p <= PM; p += 10) { const q = f(p, sh); if (q <= QM) pts.push(GP(q, p)); } return pts; };
v.onFrame((t, dt) => { [...buyers, ...goods].forEach(g => { const u = g.userData; u.s += (u.to - u.s) * Math.min(1, dt * 7); g.scale.setScalar(Math.max(0.001, u.s)); g.position.y = u.to > 0.5 && u.bad ? Math.abs(Math.sin(t * 5 + g.position.x)) * 0.12 : 0; }); });
function draw() {
  const p = +$('p').value, d = D(p), s = S(p), pe = eqP(), qe = D(pe), nd = Math.round(d / 10), ns = Math.round(s / 10), nm = Math.min(nd, ns);
  buyers.forEach((g, i) => { g.userData.to = i < nd ? 1 : 0; g.userData.bad = i >= nm; g.userData.b.material.color.setHex(i < nm ? 0x3f8fd8 : 0xf0a23c); });
  goods.forEach((g, i) => { g.userData.to = i < ns ? 1 : 0; g.userData.bad = i >= nm; g.userData.box.material.color.setHex(i < nm ? 0xc99a5b : 0xe2574c); });
  dL.set(curve(D, dS)); sL.set(curve(S, sS)); d0.set(curve(D, 0)); s0.set(curve(S, 0)); d0.visible = dS !== 0; s0.visible = sS !== 0;
  pL.set([GP(0, p, 0.05), GP(QM, p, 0.05)]); gap.set([GP(Math.min(d, s), p, 0.07), GP(Math.max(d, s), p, 0.07)]); eq.position.copy(GP(qe, pe, 0.08));
  lD.at(...GP(D(80), 80, 0.3).toArray()); lS.at(...GP(Math.min(QM - 12, S(640)), 640, 0.3).toArray()); lE.set('均衡価格 ' + Math.round(pe) + '円'); lE.at(...GP(qe, pe + 45, 0.3).toArray());
  tag.set('りんご 1こ ' + p + '円'); $('pL').textContent = p + ' 円';
  const st = Math.abs(d - s) < 1 ? 0 : s > d ? 1 : -1;
  $('big').textContent = st === 0 ? 'つり合っている' : st > 0 ? '売れ残り ' + Math.round(s - d) + ' こ' : '品不足 ' + Math.round(d - s) + ' こ';
  $('sub').textContent = '価格 ' + p + '円のとき：買いたい量 ' + Math.round(d) + ' こ、売りたい量 ' + Math.round(s) + ' こ';
  $('sD').textContent = Math.round(d) + ' こ'; $('sS').textContent = Math.round(s) + ' こ'; $('sE').textContent = Math.round(pe) + ' 円（' + Math.round(qe) + ' こ）';
  $('resNote').innerHTML = '<strong>' + (st === 0 ? '需要量と供給量がつり合っています。このときの価格を、均衡価格といいます。' : st > 0 ? '価格が高いので、売りたい量が買いたい量より多く、品物が売れ残ります。売り手は価格を下げるので、価格は下がっていきます。' : '価格が安いので、買いたい量が売りたい量より多く、品物が足りません。高くても買いたい人がいるので、価格は上がっていきます。') + '</strong><br>'
    + '・<b>需要曲線</b>（青）：価格が下がるほど、買いたい量はふえる（右下がり）<br>・<b>供給曲線</b>（赤）：価格が上がるほど、売りたい量はふえる（右上がり）<br>'
    + '2本の線が交わる点（緑）が、需要量と供給量がつり合う所です。' + (key === 'none' ? '' : 'いまは「' + SH[key][0] + '」ので、' + (dS ? '需要曲線が' + (dS > 0 ? '右' : '左') : '供給曲線が' + (sS > 0 ? '右' : '左')) + 'に動き、均衡価格は 350円 から <b>' + Math.round(pe) + '円</b> に' + (pe > 350 ? '上がりました' : '下がりました') + '。') + '<br>'
    + '市場で、需要と供給の関係によって決まる価格を、<b>市場価格</b>といいます。<br><span style="font-size:12.5px">※ 数字は、しくみを説明するための例です。人1人・箱1つが 10こ分を表します。だいだい色の人は買えなかった人、赤い箱は売れ残った品物です。点線は、変化する前の線です。</span>';
  window.SHARE = '価格を動かすと、売れ残りや品不足が起こる🍎\n需要と供給で価格が決まるしくみを3Dで確かめる👇';
}
function auto() { A.stop(); const from = +$('p').value, to = Math.round(eqP() / 10) * 10; A.run(2.6, k => { $('p').value = Math.round((from + (to - from) * k) / 10) * 10; draw(); }, { e: ease.io, done: () => burst(v, GP(D(eqP()), eqP(), 0.4).toArray(), { n: 40, speed: 3.5 }) }); }
$('p').addEventListener('input', () => { A.stop(); draw(); });
$('shift').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; A.stop(); key = b.dataset.k; $('shift').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); const f = [dS, sS], t = SH[key]; A.run(0.9, k => { dS = f[0] + (t[1] - f[0]) * k; sS = f[1] + (t[2] - f[1]) * k; draw(); }, { done: () => A.wait(0.5, auto) }); });
$('autoBtn').addEventListener('click', auto);
$('p').value = 500; draw(); A.wait(1.2, auto);
