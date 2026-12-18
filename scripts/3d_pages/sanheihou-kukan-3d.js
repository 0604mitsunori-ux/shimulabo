import { THREE, createView, mat } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const v = createView($('view'), {
  views: { persp: { tgt: [0, 2, 0], dist: 22, th: 0.6, ph: 0.4 }, top: { tgt: [0, 0, 0], dist: 22, th: 0, ph: 1.45 }, front: { tgt: [0, 2, 0], dist: 22, th: 0, ph: 0.03 } },
  camRow: '#camRow', bg: 0xf3f0ea, minDist: 6, maxDist: 60, shadows: false,
});
const { scene } = v;
const grp = new THREE.Group(); scene.add(grp);
const labels = []; const lab = (t, p, acc) => { const l = v.label(t, p, { accent: !!acc }); labels.push(l); };
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const tri = (a, b, c, col) => new THREE.Mesh(new THREE.BufferGeometry().setFromPoints([a, b, c]), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0.5, side: THREE.DoubleSide, depthWrite: false }));
const seg = (a, b, col, r = 0.07) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, a.distanceTo(b), 10), mat(col)); m.position.copy(a).add(b).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(V3(0, 1, 0), b.clone().sub(a).normalize()); return m; };
const rt = x => { const r = Math.sqrt(x); return Math.abs(r - Math.round(r)) < 1e-9 ? String(Math.round(r)) : '√' + (Math.round(x * 100) / 100) + '（約' + r.toFixed(2) + '）'; };
let mode = 'box';
$('modes').innerHTML = '<button data-m="box" class="on">直方体の対角線</button><button data-m="pyr">正四角すいの高さ</button><button data-m="cone">円すいの高さ</button>';
function build() {
  grp.clear(); labels.forEach(l => { l.show = false; l.el.remove(); }); labels.length = 0;
  const a = +$('a').value, b = +$('b').value, c = +$('c').value, edge = new THREE.LineBasicMaterial({ color: 0x22262b });
  $('cWrap').style.display = mode === 'box' ? '' : 'none';
  if (mode === 'box') {
    $('aN').textContent = '横 a'; $('bN').textContent = 'たて b'; $('aL').textContent = a + ' cm'; $('bL').textContent = b + ' cm'; $('cL').textContent = c + ' cm';
    const box = new THREE.BoxGeometry(a, c, b); const m = new THREE.Mesh(box, mat(0xbcd3e2, { transparent: true, opacity: 0.25, depthWrite: false })); m.position.y = c / 2; grp.add(m);
    const e = new THREE.LineSegments(new THREE.EdgesGeometry(box), edge); e.position.y = c / 2; grp.add(e);
    const A = V3(-a / 2, 0, b / 2), B = V3(a / 2, 0, b / 2), C = V3(a / 2, 0, -b / 2), G = V3(a / 2, c, -b / 2);
    grp.add(tri(A, B, C, 0x2f7fd0), tri(A, C, G, 0xd6352b), seg(A, C, 0x2f7fd0), seg(A, G, 0xd6352b, 0.1));
    const d2 = a * a + b * b, D2 = d2 + c * c;
    lab('底面の対角線 ' + rt(d2), [0, 0, 0]); lab('対角線 ' + rt(D2), [0, c / 2 + 0.3, 0], true);
    $('big').textContent = Math.sqrt(D2).toFixed(2); $('bigUnit').textContent = 'cm'; $('sub').textContent = '直方体の対角線の長さ ＝ √(' + a + '²＋' + b + '²＋' + c + '²) ＝ ' + rt(D2);
    $('s1').textContent = '√(' + a + '²＋' + b + '²) ＝ ' + rt(d2); $('s2').textContent = '√(' + d2 + '＋' + c + '²) ＝ ' + rt(D2); $('s3').textContent = '√(a²＋b²＋c²)';
    $('resNote').innerHTML = '<strong>三平方の定理を2回使う。</strong><br>① まず底面の<span style="color:#2f7fd0;font-weight:800">青い直角三角形</span>で、底面の対角線＝√(a²＋b²)＝' + rt(d2) + '。<br>② 次に、底面の対角線と高さでできる<span style="color:#d6352b;font-weight:800">赤い直角三角形</span>で、対角線＝√(' + d2 + '＋c²)＝' + rt(D2) + '。<br>まとめると、<b>直方体の対角線＝√(a²＋b²＋c²)</b> です。立方体（1辺a）なら √3×a になります。';
    v.goal.tgt.set(0, c / 2, 0); v.goal.dist = 12 + Math.max(a, b, c) * 1.6;
    window.SHARE = '横' + a + '・たて' + b + '・高さ' + c + 'cmの直方体の対角線は' + rt(D2) + 'cm📐\n空間の三平方の定理を3Dで👇';
  } else {
    const cone = mode === 'cone'; $('aN').textContent = cone ? '底面の半径 r' : '底面の1辺 a'; $('bN').textContent = cone ? '母線の長さ l' : '側面の辺の長さ b'; $('aL').textContent = a + ' cm'; $('bL').textContent = b + ' cm';
    const half2 = cone ? a * a : a * a / 2, ok = b * b > half2;   // 底面の中心から頂点（かど）までの長さの2乗
    if (!ok) { $('big').textContent = '—'; $('bigUnit').textContent = ''; $('sub').textContent = (cone ? '母線' : '側面の辺') + 'が短すぎて、立体になりません'; $('s1').textContent = $('s2').textContent = $('s3').textContent = '—'; $('resNote').innerHTML = (cone ? '母線は、底面の半径（' + a + 'cm）' : '側面の辺は、底面の対角線の半分（' + rt(half2) + 'cm）') + 'より長くないと、頂点が底面より上にきません。'; return; }
    const h2 = b * b - half2, h = Math.sqrt(h2), R = Math.sqrt(half2);
    const g = cone ? new THREE.ConeGeometry(a, h, 48) : new THREE.ConeGeometry(R, h, 4); if (!cone) g.rotateY(Math.PI / 4);
    const m = new THREE.Mesh(g, mat(0xbcd3e2, { transparent: true, opacity: 0.3, depthWrite: false })); m.position.y = h / 2; grp.add(m);
    const e = new THREE.LineSegments(new THREE.EdgesGeometry(g, cone ? 30 : 1), edge); e.position.y = h / 2; grp.add(e);
    const O = V3(0, 0, 0), T = V3(0, h, 0), Q = cone ? V3(a, 0, 0) : V3(a / 2, 0, a / 2);
    grp.add(tri(O, Q, T, 0xd6352b), seg(O, T, 0xd6352b, 0.1), seg(O, Q, 0x2f7fd0), seg(Q, T, 0x22262b));
    lab('高さ ' + rt(h2), [0, h / 2, 0], true); lab((cone ? '半径 ' : '対角線の半分 ') + rt(half2), [Q.x / 2, 0, Q.z / 2]); lab((cone ? '母線 ' : '辺 ') + b, [Q.x / 2, h / 2, Q.z / 2]);
    const vol = (cone ? Math.PI * a * a : a * a) * h / 3;
    $('big').textContent = h.toFixed(2); $('bigUnit').textContent = 'cm'; $('sub').textContent = (cone ? '円すい' : '正四角すい') + 'の高さ ＝ √(' + b + '²−' + (cone ? a + '²' : (Math.round(half2 * 100) / 100)) + ') ＝ ' + rt(h2);
    $('s1').textContent = cone ? '半径 ' + a + ' cm' : a + '×√2÷2 ＝ ' + rt(half2) + ' cm'; $('s2').textContent = '√(' + b * b + '−' + (Math.round(half2 * 100) / 100) + ') ＝ ' + rt(h2); $('s3').textContent = '体積 ' + vol.toFixed(1) + ' cm³';
    $('resNote').innerHTML = '<strong>立体の中に、直角三角形を見つける。</strong><br>頂点から底面に垂線を下ろすと、底面の中心に落ちます。' + (cone ? '「高さ・底面の半径・母線」' : '「高さ・底面の対角線の半分・側面の辺」') + 'で<span style="color:#d6352b;font-weight:800">直角三角形</span>ができるので、高さ²＝' + b + '²−' + (Math.round(half2 * 100) / 100) + '＝' + (Math.round(h2 * 100) / 100) + '。高さは ' + rt(h2) + ' cm です。<br>高さが分かれば、体積（底面積×高さ÷3）＝' + vol.toFixed(1) + ' cm³ も求められます。';
    v.goal.tgt.set(0, h / 2, 0); v.goal.dist = 12 + Math.max(a, h) * 1.8;
    window.SHARE = (cone ? '半径' + a + 'cm・母線' + b + 'cmの円すい' : '底面' + a + 'cm・辺' + b + 'cmの正四角すい') + 'の高さは' + rt(h2) + 'cm📐\n空間の三平方の定理を3Dで👇';
  }
}
$('modes').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; mode = b.dataset.m; $('modes').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); if (mode === 'box') { $('a').value = 4; $('b').value = 3; } else if (mode === 'pyr') { $('a').value = 6; $('b').value = 9; } else { $('a').value = 3; $('b').value = 5; } build(); });
['a', 'b', 'c'].forEach(k => $(k).addEventListener('input', build));
build();
