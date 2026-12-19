import { THREE, createView, mat } from '../../assets/three/sim3d.js';
import { animator, ease, arrow, burst } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI;
const v = createView($('view'), {
  views: { persp: { tgt: [0, 1, 0], dist: 27, th: 0, ph: 0.7 }, top: { tgt: [0, 0, 0], dist: 27, th: 0, ph: 1.45 }, low: { tgt: [0, 1.5, 0], dist: 24, th: 0.5, ph: 0.3 } },
  camRow: '#camRow', bg: 0xeef1f3, minDist: 8, maxDist: 60,
});
const { scene } = v, A = animator(v);
const floor = new THREE.Mesh(new THREE.CircleGeometry(16, 64), mat(0xdfe6d8)); floor.rotation.x = -PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
const POS = { kokkai: [0, 0, -5.8], naikaku: [-6.4, 0, 4], saiban: [6.4, 0, 4], kokumin: [0, 0, 0.9] }, COL = { kokkai: 0x3f8fd8, naikaku: 0xe2574c, saiban: 0x3f9d5a, kokumin: 0xf0a23c };
const NAME = { kokkai: '国会（立法権）', naikaku: '内閣（行政権）', saiban: '裁判所（司法権）', kokumin: '国民（主権者）' };
const B = {}, box = (w, h, d, c, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(c)); m.position.set(x, y + h / 2, z); m.castShadow = m.receiveShadow = true; return m; };
{ // 国会：左右の建物と、真ん中の段々の塔
  const g = new THREE.Group(); g.add(box(6, 1.3, 2, 0xe8e4da), box(1.8, 2.3, 2.2, 0xe8e4da), box(1.3, 0.5, 1.6, 0xd9d3c4, 0, 2.3), box(0.8, 0.5, 1.0, 0xd9d3c4, 0, 2.8)); const top = new THREE.Mesh(new THREE.ConeGeometry(0.6, 0.7, 4), mat(0x9fb7c9)); top.position.y = 3.65; top.rotation.y = PI / 4; g.add(top); B.kokkai = g; }
{ const g = new THREE.Group(); g.add(box(3.6, 2.6, 2.2, 0xd9dde2), box(3.8, 0.15, 2.4, 0x8a8f98, 0, 2.6)); for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) g.add(box(0.5, 0.4, 0.05, 0x9fc4dc, -1.2 + i * 0.8, 0.5 + j * 0.7, 1.11)); B.naikaku = g; }
{ const g = new THREE.Group(); g.add(box(4, 0.3, 2.4, 0xcfc8b8), box(3.6, 0.3, 2.2, 0xcfc8b8, 0, 2.1)); for (let i = 0; i < 5; i++) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 1.8, 12), mat(0xf4f1ea)); c.position.set(-1.5 + i * 0.75, 1.2, 0.8); c.castShadow = true; g.add(c); } g.add(box(3.2, 1.8, 1.4, 0xe8e4da, 0, 0.3, -0.3)); const roof = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 2.0, 0.8, 3), mat(0xb9b09c)); roof.rotation.set(0, PI / 2 * 0, 0); roof.scale.set(1, 1, 0.62); roof.position.y = 2.8; g.add(roof); B.saiban = g; }
{ const g = new THREE.Group(); for (let i = 0; i < 9; i++) { const a = i / 9 * PI * 2, r = i < 3 ? 0.45 : 1.15, p = new THREE.Group(), b = new THREE.Mesh(new THREE.CapsuleGeometry(0.16, 0.36, 4, 8), mat([0xf0a23c, 0x5aa9a3, 0xd45c9c, 0x7b61c9][i % 4])); b.position.y = 0.42; const h = new THREE.Mesh(new THREE.SphereGeometry(0.15, 12, 8), mat(0xf2c9a0)); h.position.y = 0.88; p.add(b, h); p.position.set(Math.cos(a) * r, 0, Math.sin(a) * r); g.add(p); } B.kokumin = g; }
Object.entries(B).forEach(([k, g]) => { g.position.set(...POS[k]); scene.add(g); const ring = new THREE.Mesh(new THREE.CylinderGeometry(k === 'kokumin' ? 2 : 3.4, k === 'kokumin' ? 2 : 3.4, 0.08, 48), mat(COL[k])); ring.position.set(POS[k][0], 0.02, POS[k][2]); ring.receiveShadow = true; scene.add(ring); v.label(NAME[k], [POS[k][0], k === 'kokumin' ? 1.9 : 4.6, POS[k][2]], { accent: k !== 'kokumin', sub: k === 'kokumin' }); });
const REL = [
  ['kokkai', 'naikaku', '内閣総理大臣の指名・内閣不信任の決議', '国会は、国会議員の中から内閣総理大臣を指名します。衆議院は、内閣を信任できないとき、内閣不信任の決議をすることができます。', '第67条・第69条'],
  ['naikaku', 'kokkai', '衆議院の解散・国会の召集の決定', '内閣は、衆議院の解散を決めることができます。内閣不信任の決議が可決されたときは、10日以内に衆議院を解散するか、総辞職しなければなりません。内閣は、国会に対して連帯して責任を負います（議院内閣制）。', '第7条・第66条・第69条'],
  ['kokkai', 'saiban', '弾劾裁判所の設置', '国会は、裁判官としてふさわしくない行いをした裁判官をやめさせるかどうかを判断する、弾劾裁判所を設けます。', '第64条'],
  ['saiban', 'kokkai', '法律の違憲審査', '裁判所は、国会が作った法律が憲法に違反していないかどうかを審査します（違憲立法審査権）。最高裁判所は、最終的に決定する権限をもつので「憲法の番人」とよばれます。', '第81条'],
  ['naikaku', 'saiban', '最高裁判所長官の指名・その他の裁判官の任命', '内閣は、最高裁判所の長官を指名し（任命するのは天皇）、そのほかの裁判官を任命します。', '第6条・第79条・第80条'],
  ['saiban', 'naikaku', '命令・規則・処分の違憲・違法審査', '裁判所は、内閣が定めた命令や、行政が行った処分が、憲法や法律に違反していないかどうかを審査します。', '第81条'],
  ['kokumin', 'kokkai', '選挙', '国民は、選挙で国会議員をえらびます。国会は、主権者である国民が直接えらんだ議員でつくられるので、「国権の最高機関」とされています。', '第15条・第41条・第43条'],
  ['kokumin', 'naikaku', '世論', '国民の意見（世論）は、内閣の政治に影響をあたえます。内閣を支持する人の割合は、政治の進め方を左右します。', '（憲法の条文ではなく、政治のしくみ）'],
  ['kokumin', 'saiban', '最高裁判所裁判官の国民審査', '国民は、最高裁判所の裁判官が適任かどうかを、衆議院議員総選挙のときの投票で審査します。', '第79条'],
];
$('rel').innerHTML = REL.map((r, i) => '<button data-i="' + i + '"' + (i ? '' : ' class="on"') + '>' + NAME[r[0]].split('（')[0] + ' → ' + NAME[r[1]].split('（')[0] + '</button>').join('');
const AR = REL.map(([f, t], i) => { const a = new THREE.Vector3(...POS[f]), b = new THREE.Vector3(...POS[t]), d = b.clone().sub(a), n = new THREE.Vector3(-d.z, 0, d.x).normalize().multiplyScalar(f === 'kokumin' ? 0 : 0.55), L = d.length(), cut = f === 'kokumin' ? [1.9, 3.3] : [3.3, 3.3];
  const p = a.clone().add(d.clone().multiplyScalar(cut[0] / L)).add(n).setY(0.9), q = b.clone().sub(d.clone().multiplyScalar(cut[1] / L)).add(n).setY(0.9);
  const ar = arrow(COL[f], 0.1).set(p, q); ar.mat.transparent = true; scene.add(ar);
  const beads = [0, 1, 2].map(() => { const s = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 8), new THREE.MeshBasicMaterial({ color: 0xffffff })); scene.add(s); return s; });
  return { ar, p, q, beads }; });
let cur = 0, grow = 1;
v.onFrame(t => { AR.forEach((o, i) => { const on = i === cur; o.ar.mat.opacity = on ? 1 : 0.22; o.ar.grow(on ? grow : 1); o.beads.forEach((b, j) => { b.visible = on && grow > 0.95; if (b.visible) b.position.lerpVectors(o.p, o.q, (t * 0.5 + j / 3) % 1 * 0.9); }); });
  Object.entries(B).forEach(([k, g]) => { const hot = k === REL[cur][0] || k === REL[cur][1]; g.position.y = hot ? Math.abs(Math.sin(t * 3)) * 0.12 : 0; }); });
function show(i, fx = true) {
  cur = i; $('rel').querySelectorAll('button').forEach(x => x.classList.toggle('on', +x.dataset.i === i)); const [f, t, title, text, art] = REL[i];
  grow = 0; A.run(0.8, k => { grow = k; }, { e: ease.out, done: () => { if (fx) burst(v, [POS[t][0], 2.2, POS[t][2]], { n: 26, speed: 3, colors: [COL[f], 0xffffff] }); } });
  $('big').textContent = title; $('sub').textContent = NAME[f] + ' から ' + NAME[t] + ' へのはたらき';
  $('sF').textContent = NAME[f].split('（')[0] + ' → ' + NAME[t].split('（')[0]; $('sJ').textContent = '日本国憲法 ' + art; $('sN').textContent = (i + 1) + ' / ' + REL.length;
  $('resNote').innerHTML = '<strong>' + title + '</strong><br>' + text + '<br><br>国の権力を、立法権（国会）・行政権（内閣）・司法権（裁判所）の3つに分け、たがいにおさえ合って、つり合いを保つしくみを<b>三権分立</b>といいます。権力が1か所に集まって、国民の自由や権利がおびやかされるのを防ぐためのしくみです。<br><span style="font-size:12.5px">※ 矢印の色は、はたらきかける側の色です。建物は、ちがいが分かるようにかいた模型です。条文の番号は、主に関係するものをあげています。</span>';
  window.SHARE = '三権分立：' + NAME[f].split('（')[0] + '→' + NAME[t].split('（')[0] + '「' + title + '」🏛️\n国会・内閣・裁判所のおさえ合いを3Dの矢印で確かめる👇';
}
function play() { A.stop(); REL.forEach((r, i) => A.wait(i * 2.4, () => show(i))); }
$('rel').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; A.stop(); show(+b.dataset.i); });
$('playBtn').addEventListener('click', play);
show(0, false);
