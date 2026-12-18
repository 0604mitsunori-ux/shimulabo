import { THREE, createView, mat } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI, U = 0.25;   // 4m → 1
const v = createView($('view'), {
  views: { persp: { tgt: [2, 2.2, 0], dist: 30, th: 0.45, ph: 0.25 }, front: { tgt: [2, 2.2, 0], dist: 30, th: 0, ph: 0.03 }, face: { tgt: [0, 3.6, 0], dist: 9, th: 0.25, ph: 0.05 } },
  camRow: '#camRow', bg: 0xeef0ec, minDist: 3, maxDist: 90,
});
const { scene } = v;
const ground = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), mat(0xd9d5c8)); ground.rotation.x = -PI / 2; ground.receiveShadow = true; scene.add(ground);
const grid = new THREE.GridHelper(100 * U * 4, 40, 0xc3bfb2, 0xc3bfb2); grid.position.y = 0.004; scene.add(grid);   // 10mごとの線
// 東大寺の公表値（m）
const D = { h: 14.98, face: 5.33, eye: 1.02, ear: 2.54, nose: 0.50, base: 3.05, hallW: 57.012, hallD: 50.480, hallH: 48.742 };
const bronze = mat(0x5d6b5a, { roughness: 0.6 }), gold = mat(0xb9973f), skin = mat(0xf0c9a0), cloth = mat(0x3d6fb0), wood = mat(0x8b5a3c);
const ell = (rx, ry, rz, m) => { const s = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 24), m); s.scale.set(rx, ry, rz); s.castShadow = s.receiveShadow = true; return s; };
function buddha(h, baseH) {   // すわった仏像のかんたんな模型（像高 h・台座 baseH）
  const g = new THREE.Group(), k = h / 14.98;
  const b = new THREE.Mesh(new THREE.CylinderGeometry(9.2 * k, 10 * k, baseH, 40), gold); b.position.y = baseH / 2; b.castShadow = b.receiveShadow = true; g.add(b);
  const add = (m, x, y, z) => { m.position.set(x * k, baseH + y * k, z * k); g.add(m); return m; };
  add(ell(7.4 * k, 2.2 * k, 5.2 * k, bronze), 0, 2.0, 0.6);          // ひざ
  add(ell(4.6 * k, 4.4 * k, 3.6 * k, bronze), 0, 6.0, -0.4);         // 胴
  add(ell(2.5 * k, 2.9 * k, 2.6 * k, bronze), 0, 12.0, 0);           // 頭（顔の長さ 5.33m）
  add(ell(0.9 * k, 0.6 * k, 0.9 * k, bronze), 0, 14.5, 0);           // 頭のてっぺん
  add(ell(0.28 * k, 1.27 * k, 0.5 * k, bronze), 2.5, 11.6, 0); add(ell(0.28 * k, 1.27 * k, 0.5 * k, bronze), -2.5, 11.6, 0);   // 耳（長さ 2.54m）
  add(ell(0.51 * k, 0.16 * k, 0.1 * k, gold), 1.0, 12.3, 2.42); add(ell(0.51 * k, 0.16 * k, 0.1 * k, gold), -1.0, 12.3, 2.42);   // 目（長さ 1.02m）
  add(ell(0.3 * k, 0.6 * k, 0.5 * k, bronze), 0, 11.5, 2.45);        // 鼻
  add(ell(1.1 * k, 2.6 * k, 1.1 * k, bronze), 4.6, 6.2, 1.6); add(ell(1.1 * k, 2.6 * k, 1.1 * k, bronze), -4.6, 6.2, 1.2);   // うで
  add(ell(0.9 * k, 1.5 * k, 0.5 * k, bronze), 4.4, 8.6, 3.2); add(ell(1.5 * k, 0.5 * k, 0.9 * k, bronze), -3.4, 3.9, 3.6);   // 手
  return g;
}
const person = (h, col) => { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.CapsuleGeometry(h * 0.13, h * 0.5, 4, 10), mat(col)); b.position.y = h * 0.42; const hd = new THREE.Mesh(new THREE.SphereGeometry(h * 0.085, 14, 10), skin); hd.position.y = h * 0.9; g.add(b, hd); g.traverse(o => { o.castShadow = true; }); return g; };
const CMP = { child: ['小学6年生（約1.5m）', 1], giraffe: ['キリン（約5m・例）', 0], bus: ['路線バス（長さ約11m・例）', 1], school: ['3階建ての校舎（高さ約12m・例）', 0], kamakura: ['鎌倉の大仏（像高 約11.3m）', 0], hall: ['大仏殿（高さ約48.7m）', 0] };
$('cmp').innerHTML = Object.entries(CMP).map(([k, c]) => '<label><input type="checkbox" value="' + k + '"' + (c[1] ? ' checked' : '') + '> ' + c[0] + '</label>').join('');
const world = new THREE.Group(); world.scale.setScalar(U); scene.add(world);
let grp = null; const labels = [];
const lab = (t, x, y, z, acc) => { labels.push(v.label(t, [x * U, y * U, z * U], { accent: !!acc })); };
function build() {
  if (grp) world.remove(grp); grp = new THREE.Group(); world.add(grp);
  labels.forEach(l => { l.show = false; l.el.remove(); }); labels.length = 0;
  grp.add(buddha(D.h, D.base)); lab('奈良の大仏 像高14.98m', 0, D.h + D.base + 1.2, 0, true);
  const on = [...$('cmp').querySelectorAll('input:checked')].map(i => i.value); let x = 12;
  const put = (o, w, h, text) => { o.position.x = x + w / 2; grp.add(o); lab(text, x + w / 2, h + 1, o.position.z); x += w + 2; };
  if (on.includes('child')) put(person(1.5, 0xd9644a), 1.5, 1.5, '小学6年生 1.5m');
  if (on.includes('giraffe')) { const g = new THREE.Group(); const body = ell(1.2, 0.8, 0.6, mat(0xd9a441)); body.position.y = 2.4; const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.32, 2.4, 10), mat(0xd9a441)); neck.position.set(0.9, 3.7, 0); neck.rotation.z = -0.3; const hd = ell(0.4, 0.25, 0.22, mat(0xd9a441)); hd.position.set(1.45, 4.85, 0); g.add(body, neck, hd); for (const [lx, lz] of [[0.8, 0.3], [0.8, -0.3], [-0.8, 0.3], [-0.8, -0.3]]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.1, 1.9, 8), mat(0xc8923a)); l.position.set(lx, 0.95, lz); g.add(l); } g.traverse(o => { o.castShadow = true; }); put(g, 3.2, 5, 'キリン 約5m'); }
  if (on.includes('bus')) { const m = new THREE.Mesh(new THREE.BoxGeometry(2.5, 3, 11), cloth); m.position.y = 1.6; m.castShadow = true; put(m, 2.5, 3, '路線バス 長さ約11m'); }
  if (on.includes('school')) { const m = new THREE.Mesh(new THREE.BoxGeometry(10, 12, 30), mat(0xe6e1d6)); m.position.y = 6; m.castShadow = m.receiveShadow = true; put(m, 10, 12, '3階建ての校舎 約12m'); }
  if (on.includes('kamakura')) { const g = buddha(11.3, 2.1); put(g, 16, 13.4, '鎌倉の大仏 約11.3m'); }
  if (on.includes('hall')) { const bx = new THREE.BoxGeometry(D.hallW, D.hallH * 0.72, D.hallD); const e = new THREE.LineSegments(new THREE.EdgesGeometry(bx), new THREE.LineBasicMaterial({ color: 0x8b5a3c })); e.position.y = D.hallH * 0.36; grp.add(e);
    const roof = new THREE.ConeGeometry(D.hallW / 2 * Math.SQRT2 * 1.08, D.hallH * 0.28, 4, 1, true); roof.rotateY(PI / 4); roof.scale(1, 1, D.hallD / D.hallW); const r = new THREE.Mesh(roof, mat(0x6b6f76, { transparent: true, opacity: 0.35, side: THREE.DoubleSide, depthWrite: false })); r.position.y = D.hallH * 0.86; grp.add(r);
    for (const [px, pz] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.7, D.hallH * 0.72, 10), wood); c.position.set(px * D.hallW / 2, D.hallH * 0.36, pz * D.hallD / 2); grp.add(c); } lab('大仏殿 高さ約48.7m', 0, D.hallH + 1, 0); }
  v.views.persp.tgt = [Math.min(x, 60) / 2 * U - 1, on.includes('hall') ? 5 : 2.4, 0]; v.views.persp.dist = on.includes('hall') ? 52 : 22 + x * U * 1.6; if (document.querySelector('#camRow button.on')?.dataset.v === 'persp') v.setView('persp');
  $('big').textContent = D.h; $('sub').textContent = '奈良・東大寺の大仏（盧舎那仏）の像の高さ。台座（' + D.base + 'm）をふくめると約' + (D.h + D.base).toFixed(1) + 'm';
  $('sK').textContent = D.face + ' m（小学6年生 約' + (D.face / 1.5).toFixed(1) + '人分）'; $('sE').textContent = '耳 ' + D.ear + ' m・目 ' + D.eye + ' m'; $('sH').textContent = '東西 約57m・南北 約50m・高さ 約48.7m';
  $('resNote').innerHTML = '<strong>像の高さは、小学6年生およそ' + Math.round(D.h / 1.5) + '人分。</strong><br>顔の長さだけで' + D.face + 'm、耳の長さは' + D.ear + 'mで大人の身長より長く、目の長さは' + D.eye + 'm、鼻の高さは' + D.nose + 'mあります。<br>大仏は、奈良時代に<b>聖武天皇</b>の願いで造られ、752年に開眼の式が行われました。そのころ、伝染病や災害、争いが続いていたため、仏教の力で国を守ろうとしたとされています。全国から多くの人と材料（銅・すず・金など）が集められ、僧の<b>行基</b>も協力しました。<br>大仏と大仏殿は、戦いによる火災で2度（1180年・1567年）大きな被害を受け、そのたびに直されました。いまの大仏の頭と大仏殿は、江戸時代に造り直されたものです。<br><span style="font-size:12.5px">※ 地面の線は10mごと。大仏の形は、高さや顔・耳・目の大きさを合わせた、かんたんな模型です。</span>';
  window.SHARE = '奈良の大仏は像の高さ' + D.h + 'm。顔だけで' + D.face + 'm、耳は' + D.ear + 'm🙏\n小学6年生やバスと3Dでくらべる👇';
}
$('cmp').addEventListener('change', build);
build();
