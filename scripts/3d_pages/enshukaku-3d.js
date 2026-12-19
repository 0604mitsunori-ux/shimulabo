import { THREE, createView, mat } from '../../assets/three/sim3d.js';
import { animator, ease, line, burst } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI, DEG = PI / 180, R = 5;
const v = createView($('view'), {
  views: { persp: { tgt: [0, 0, 0], dist: 24, th: 0.3, ph: 0.8 }, top: { tgt: [0, 0, 0], dist: 24, th: 0, ph: 1.45 }, low: { tgt: [0, 0.5, 0], dist: 21, th: 0.8, ph: 0.3 } },
  camRow: '#camRow', bg: 0xf1f0ec, minDist: 7, maxDist: 60,
});
const { scene } = v, A = animator(v);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), mat(0xe9e5dc)); floor.rotation.x = -PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
const disc = new THREE.Mesh(new THREE.CylinderGeometry(R, R, 0.12, 96), mat(0xffffff)); disc.position.y = 0.06; disc.receiveShadow = true; scene.add(disc);
const ring = new THREE.Mesh(new THREE.TorusGeometry(R, 0.05, 8, 128), mat(0x22262b)); ring.rotation.x = PI / 2; ring.position.y = 0.14; scene.add(ring);
const W = (a, r = R, y = 0.16) => new THREE.Vector3(r * Math.cos(a), y, -r * Math.sin(a));   // a：中心から見た角（反時計回り）
const pin = (color, r = 0.2) => { const g = new THREE.Group(), s = new THREE.Mesh(new THREE.SphereGeometry(r, 18, 12), mat(color)); s.position.y = 0.45; const c = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.45, 8), mat(0x22262b)); c.position.y = 0.22; g.add(s, c); s.castShadow = true; scene.add(g); return g; };
const pA = pin(0x22262b), pB = pin(0x22262b), pO = pin(0x3f9d5a, 0.16), pP = pin(0xd6352b, 0.24), ghosts = [pin(0xf0a23c, 0.17), pin(0xf0a23c, 0.17), pin(0xf0a23c, 0.17)];
const arcAB = new THREE.Mesh(new THREE.TorusGeometry(R, 0.11, 8, 96, 1), mat(0x3f8fd8)); arcAB.rotation.x = PI / 2; arcAB.position.y = 0.16; scene.add(arcAB);
const lPA = line([[0, 0, 0], [0, 0, 0]], 0xd6352b), lPB = line([[0, 0, 0], [0, 0, 0]], 0xd6352b), lOA = line([[0, 0, 0], [0, 0, 0]], 0x3f9d5a), lOB = line([[0, 0, 0], [0, 0, 0]], 0x3f9d5a), lG = ghosts.map(() => [line([[0, 0, 0], [0, 0, 0]], 0xf0a23c), line([[0, 0, 0], [0, 0, 0]], 0xf0a23c)]);
scene.add(lPA, lPB, lOA, lOB, ...lG.flat());
const wedge = color => { const m = new THREE.Mesh(new THREE.CircleGeometry(1, 40, 0, 1), new THREE.MeshStandardMaterial({ color, side: THREE.DoubleSide, transparent: true, opacity: 0.8 })); m.rotation.x = -PI / 2; scene.add(m); m.setA = (r, a0, len) => { m.geometry.dispose(); m.geometry = new THREE.CircleGeometry(r, 40, a0, Math.max(0.001, len)); }; return m; };
const wP = wedge(0xd6352b), wO = wedge(0x3f9d5a), wG = ghosts.map(() => wedge(0xf0a23c));
const L = { A: v.label('A', [0, 0, 0], { sub: true }), B: v.label('B', [0, 0, 0], { sub: true }), O: v.label('O', [0.3, 0.8, 0.4], { sub: true }), P: v.label('P', [0, 0, 0], { accent: true }), c: v.label('', [0, 0, 0], { sub: true }) };
let pk = 0.5, gk = 0;   // pk：Pの位置（0〜1）、gk：ほかの点の出ぐあい
const r1 = n => Math.round(n * 10) / 10;
function angleAt(p, a, b) { const u = a.clone().sub(p), w = b.clone().sub(p); return [Math.atan2(-u.z, u.x), Math.atan2(-w.z, w.x)]; }
function setW(m, p, a, b, r) { let [x, y] = angleAt(p, a, b), d = y - x; while (d > PI) d -= 2 * PI; while (d < -PI) d += 2 * PI; m.setA(r, d >= 0 ? x : y, Math.abs(d)); m.position.set(p.x, 0.17, p.z); return Math.abs(d); }
function draw() {
  const arc = +$('arc').value * DEG, show = $('ctr').checked, a = W(-arc / 2), b = W(arc / 2), free = 2 * PI - arc, m = Math.min(0.12, free * 0.08);
  const pa = arc / 2 + m + (free - 2 * m) * pk, p = W(pa), o = new THREE.Vector3(0, 0.16, 0);
  pA.position.copy(a).setY(0); pB.position.copy(b).setY(0); pP.position.copy(p).setY(0); pO.visible = lOA.visible = lOB.visible = wO.visible = L.O.show = show;
  arcAB.geometry.dispose(); arcAB.geometry = new THREE.TorusGeometry(R, 0.11, 8, 96, arc); arcAB.rotation.set(PI / 2, 0, -arc / 2);
  lPA.set([p, a]); lPB.set([p, b]); lOA.set([o, a]); lOB.set([o, b]);
  const ins = setW(wP, p, a, b, 1.3); wO.setA(1.0, -arc / 2, arc); wO.position.set(0, 0.17, 0);
  ghosts.forEach((g, i) => { const ga = arc / 2 + m + (free - 2 * m) * ((pk + (i + 1) * 0.25) % 1), q = W(ga); g.position.copy(q).setY(0); g.visible = lG[i][0].visible = lG[i][1].visible = wG[i].visible = gk > 0.01; g.scale.setScalar(Math.max(0.001, gk)); lG[i][0].set([q, q.clone().lerp(a, gk)]); lG[i][1].set([q, q.clone().lerp(b, gk)]); setW(wG[i], q, a, b, 1.1 * Math.max(0.01, gk)); });
  L.A.at(a.x * 1.1, 0.8, a.z * 1.1); L.B.at(b.x * 1.1, 0.8, b.z * 1.1); L.P.at(p.x * 1.1, 0.9, p.z * 1.1); L.P.set('P　' + r1(ins / DEG) + '°');
  L.c.show = show; L.c.set('中心角 ' + r1(arc / DEG) + '°'); L.c.at(1.6, 0.5, 0);
  $('arcL').textContent = r1(arc / DEG) + '°'; $('pL').textContent = Math.round(pk * 100);
  $('big').textContent = r1(ins / DEG) + '°'; $('sub').textContent = '弧 AB に対する円周角 ∠APB（P を動かしても変わらない）';
  $('sC').textContent = r1(arc / DEG) + '°'; $('sP').textContent = r1(arc / DEG) + '° ÷ 2 ＝ ' + r1(arc / DEG / 2) + '°'; $('sH').textContent = Math.abs(arc / DEG - 180) < 0.5 ? 'いま、AB は直径。円周角は 90°' : '弧を 180° にすると、円周角は 90°';
  $('resNote').innerHTML = '<strong>1つの弧に対する円周角の大きさは一定で、その弧に対する中心角の半分です（円周角の定理）。</strong><br>'
    + '青い弧 AB に対する中心角 ∠AOB は ' + r1(arc / DEG) + '°。点P を円周の上のどこに動かしても、円周角 ∠APB は <b>' + r1(arc / DEG / 2) + '°</b> のままです。<br>'
    + '「ほかの点でもくらべる」をおすと、だいだい色の点が3つ出ます。どの点から弧 AB を見た角も、同じ大きさです。<br>'
    + (Math.abs(arc / DEG - 180) < 0.5 ? '<b>AB が直径のとき、円周角は 90°</b> になります（半円の弧に対する円周角は直角）。' : '弧のスライダーを 180° にすると、AB が直径になり、円周角は 90°（直角）になります。')
    + '<br><span style="font-size:12.5px">※ 点P は、青い弧 AB をのぞいた円周の上を動きます。' + (arc > PI ? '弧 AB が半円より長いとき、円周角は 90° より大きくなります。' : '') + '</span>';
  window.SHARE = '点Pを動かしても、円周角はずっと' + r1(arc / DEG / 2) + '°のまま⭕\n円周角の定理を3Dで動かして確かめる👇';
}
function play() { A.stop(); const from = pk; A.run(4.5, k => { const u = (from + k * 2) % 2; pk = u <= 1 ? u : 2 - u; $('p').value = pk * 100; draw(); }, { e: ease.io }); }
function others() { A.stop(); const to = gk > 0.5 ? 0 : 1, from = gk; A.run(0.9, k => { gk = from + (to - from) * k; draw(); }, { e: ease.back, done: () => { if (to) burst(v, [0, 1, 0], { n: 40, speed: 4 }); $('ghostBtn').textContent = to ? '👀 ほかの点をかくす' : '👀 ほかの点でもくらべる'; } }); }
$('arc').addEventListener('input', () => { A.stop(); draw(); }); $('p').addEventListener('input', () => { A.stop(); pk = +$('p').value / 100; draw(); }); $('ctr').addEventListener('change', draw);
$('playBtn').addEventListener('click', play); $('ghostBtn').addEventListener('click', others); $('halfBtn').addEventListener('click', () => { A.stop(); const from = +$('arc').value; A.run(0.9, k => { $('arc').value = from + (180 - from) * k; draw(); }); });
draw(); A.wait(0.6, play);
