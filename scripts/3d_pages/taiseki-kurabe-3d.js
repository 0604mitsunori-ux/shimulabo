import { THREE, createView, water } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI;
const v = createView($('view'), {
  views: { persp: { tgt: [0, 2.2, 0], dist: 16, th: 0.35, ph: 0.3 }, side: { tgt: [0, 2.2, 0], dist: 15, th: 0, ph: 0.03 }, top: { tgt: [0, 1, 0], dist: 16, th: 0, ph: 1.3 } },
  camRow: '#camRow', bg: 0xf3f1ea, minDist: 6, maxDist: 40,
});
const { scene } = v;
const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ opacity: 0.12 })); ground.rotation.x = -PI / 2; ground.position.y = -0.01; ground.receiveShadow = true; scene.add(ground);
const grid = new THREE.GridHelper(30, 30, 0xd8d3c6, 0xe6e2d8); grid.position.y = -0.005; scene.add(grid);
const glass = () => new THREE.MeshStandardMaterial({ color: 0xbfd9ea, transparent: true, opacity: 0.22, roughness: 0.2, side: THREE.DoubleSide, depthWrite: false });
const line = g => new THREE.LineSegments(new THREE.EdgesGeometry(g, 30), new THREE.LineBasicMaterial({ color: 0x4a4f55 }));
const PAIR = {
  cone: { name: '円すい → 円柱', cup: '円すい', pot: '円柱', frac: 1 / 3, step: 1 },
  pyr: { name: '四角すい → 四角柱', cup: '四角すい', pot: '四角柱', frac: 1 / 3, step: 1 },
  sph: { name: '球 → 円柱', cup: '球', pot: '円柱', frac: 2 / 3, step: 0.5 },
  hemi: { name: '半球 → 円柱', cup: '半球', pot: '円柱（高さ＝半径）', frac: 2 / 3, step: 1 },
};
$('pairs').innerHTML = Object.entries(PAIR).map(([k, p], i) => '<button data-p="' + k + '"' + (i === 0 ? ' class="on"' : '') + '>' + p.name + '</button>').join('');
let cur = 'cone', grp = null, wat = null, cupW = null, cups = 0, level = 0, S = 1, rr = 1, hh = 1, pourT = 0;
const lbCup = v.label('', [-3, 5, 0]), lbPot = v.label('', [3, 5, 0], { accent: true });
function dims() { const r = +$('r').value; let h = +$('h').value; if (cur === 'sph') h = 2 * r; if (cur === 'hemi') h = r; return [r, h]; }
function build() {
  if (grp) scene.remove(grp); grp = new THREE.Group(); scene.add(grp);
  const [r, h] = dims(); S = 3.6 / Math.max(2 * r, h); rr = r * S; hh = h * S;
  $('h').disabled = cur === 'sph' || cur === 'hemi'; $('rL').textContent = r + ' cm'; $('hL').textContent = h + ' cm' + (cur === 'sph' ? '（＝直径）' : cur === 'hemi' ? '（＝半径）' : '');
  const sq = cur === 'pyr';
  // 入れ物（右）
  const potG = sq ? new THREE.BoxGeometry(2 * rr, hh, 2 * rr) : new THREE.CylinderGeometry(rr, rr, hh, 64, 1, true);
  const pot = new THREE.Mesh(potG, glass()); pot.position.set(3, hh / 2, 0); grp.add(pot); const pl = line(sq ? potG : new THREE.CylinderGeometry(rr, rr, hh, 64)); pl.position.copy(pot.position); grp.add(pl);
  wat = new THREE.Mesh(sq ? new THREE.BoxGeometry(2 * rr * 0.985, 1, 2 * rr * 0.985) : new THREE.CylinderGeometry(rr * 0.985, rr * 0.985, 1, 64), water(0.75)); wat.position.set(3, 0, 0); grp.add(wat);
  // そそぐ形（左）。中に水が入っているように見せる
  let cg;
  if (cur === 'cone') cg = new THREE.ConeGeometry(rr, hh, 64);
  if (cur === 'pyr') { cg = new THREE.ConeGeometry(rr * Math.SQRT2, hh, 4); cg.rotateY(PI / 4); }
  if (cur === 'sph') cg = new THREE.SphereGeometry(rr, 48, 32);
  if (cur === 'hemi') cg = new THREE.SphereGeometry(rr, 48, 24, 0, 2 * PI, PI / 2, PI / 2);
  if (cur === 'cone' || cur === 'pyr') cg.rotateX(PI);          // とがった方を下に（コップのように）
  const cup = new THREE.Mesh(cg, glass()); const cy = cur === 'sph' ? rr : cur === 'hemi' ? rr : hh / 2; cup.position.set(-3, cy, 0); grp.add(cup);
  cupW = new THREE.Mesh(cg, water(0.7)); cupW.position.copy(cup.position); cupW.scale.setScalar(0.97); grp.add(cupW);
  const cl = line(cg); cl.position.copy(cup.position); grp.add(cl);
  lbCup.at(-3, Math.max(hh, cur === 'sph' ? 2 * rr : rr) + 0.5, 0); lbPot.at(3, hh + 0.5, 0);
  cups = 0; level = 0; show();
}
function show() {
  const p = PAIR[cur], [r, h] = dims();
  const base = cur === 'pyr' ? (2 * r) ** 2 : PI * r * r, Vpot = base * h, Vcup = Vpot * p.frac;
  const fill = Math.min(1, cups * p.frac);
  lbCup.set(p.cup + ' ' + Vcup.toFixed(1) + 'cm³'); lbPot.set(p.pot + ' ' + Vpot.toFixed(1) + 'cm³');
  $('big').textContent = (p.frac === 1 / 3 ? '3分の1' : '3分の2'); $('sub').textContent = p.cup + 'の体積は、' + (cur === 'sph' ? 'ぴったり入る' : cur === 'hemi' ? '半径と高さが同じ' : '底面と高さが同じ') + p.pot.replace(/（.*/, '') + 'の ' + (p.frac === 1 / 3 ? '1/3' : '2/3') + '（いま ' + cups + ' はい分 そそいだ → ' + Math.round(fill * 100) + '%）';
  $('sC').textContent = Vcup.toFixed(2) + ' cm³'; $('sP').textContent = Vpot.toFixed(2) + ' cm³'; $('sN').textContent = (1 / p.frac).toFixed(1).replace('.0', '') + ' はいで満ぱい';
  $('resNote').innerHTML = {
    cone: '<strong>円すいの体積＝底面積×高さ÷3。</strong><br>同じ底面・同じ高さの円柱に、円すいの入れ物で水をそそぐと、ちょうど3ばいで満ぱいになります。',
    pyr: '<strong>角すいの体積＝底面積×高さ÷3。</strong><br>底面が四角形でも三角形でも、すい体の体積は同じ底面・同じ高さの柱体の3分の1です。',
    sph: '<strong>球の体積＝4/3×π×半径³。</strong><br>球がぴったり入る円柱（高さ＝直径）とくらべると、球はその3分の2です。球1個分の水では、円柱の3分の2までしか入りません。',
    hemi: '<strong>半球は、同じ半径・高さが半径の円柱の3分の2。</strong><br>半球3ばいで、円柱2はい分です。ここから球の体積の公式 4/3×π×半径³ が出てきます。',
  }[cur];
  window.SHARE = p.cup + 'の体積は、同じ底面・高さの' + p.pot.replace(/（.*/, '') + 'の' + (p.frac === 1 / 3 ? '3分の1' : '3分の2') + '💧\n水をそそいで確かめる3D👇';
}
$('pour').onclick = () => { const p = PAIR[cur]; if (cups * p.frac >= 1 - 1e-9) return; cups = Math.min(1 / p.frac, cups + p.step); pourT = 1; show(); };
$('reset').onclick = () => { cups = 0; show(); };
v.onFrame((t, dt) => { if (!wat) return; const tgt = Math.min(1, cups * PAIR[cur].frac); level += (tgt - level) * Math.min(1, dt * 3); const y = Math.max(0.001, level * hh); wat.scale.y = y; wat.position.y = y / 2; wat.visible = level > 0.002;
  pourT = Math.max(0, pourT - dt * 1.2); if (cupW) { cupW.material.opacity = 0.7 * (1 - pourT); } });
$('pairs').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; cur = b.dataset.p; $('pairs').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); build(); });
['r', 'h'].forEach(id => $(id).addEventListener('input', build));
build();
