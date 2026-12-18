import { THREE, createView, mat, water } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI, S = 6, N = 110;
const v = createView($('view'), {
  views: { persp: { tgt: [0, 0.6, 0], dist: 24, th: 0.5, ph: 0.55 }, top: { tgt: [0, 0, 0], dist: 24, th: 0, ph: 1.45 }, low: { tgt: [0, 0.8, 0], dist: 22, th: 0, ph: 0.2 } },
  camRow: '#camRow', bg: 0xe4ecf2, minDist: 6, maxDist: 60,
});
const { scene } = v;
const sm = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const bump = (x, z) => 0.12 * Math.sin(x * 2.3 + 1) * Math.cos(z * 1.9) + 0.07 * Math.sin(x * 4.7 - z * 3.1);
// 手前が +z（下流・海）、奥が -z（上流・山）。h は高さ、戻り値 [h, 種類]（種類：0=陸 1=川 2=海）
const T = {
  fan: { name: '扇状地', h(x, z) { const mt = sm(-1.6, -4.5, z) * (2.6 + bump(x, z) * 2) * (0.35 + 0.65 * sm(0, 1.6, Math.abs(x))) + 0.05; const r = Math.hypot(x, z + 2), a = Math.atan2(Math.abs(x), z + 2); const fan = z > -2.2 && a < 1.05 ? Math.max(0, 1.15 - r * 0.2) * sm(1.1, 0.85, a) : 0; const hh = Math.max(mt, fan, 0.04); const river = (z < -2 && Math.abs(x) < 0.16) || (z >= -2 && z < -0.3 && Math.abs(x) < 0.12) || (r > 5.2 && r < 5.6 && a < 1.0 && Math.abs(x) < 0.5); return [hh - (river ? 0.03 : 0), river ? 1 : 0]; },
    labels: [['扇頂（せんちょう）', 0, 1.4, -2], ['扇央（せんおう）：水が地下にしみこむ', 0, 0.9, 1], ['扇端（せんたん）：わき水', 0, 0.4, 4.2], ['山地', -3.5, 3.2, -5]],
    how: '川が山地から平地に出る所で、流れがおそくなり、運ばれてきた<b>つぶの大きい土砂（れき）</b>が、おうぎの形に積もってできます。', use: '真ん中（扇央）は水が地下にしみこみやすく、水はけがよいので<b>果樹園や畑</b>に。はし（扇端）はわき水が出るので<b>水田や集落</b>ができます。', ex: '甲府盆地（山梨県）、松本盆地（長野県）など', care: '大雨のときは、土石流やこう水に注意が必要です。' },
  delta: { name: '三角州', h(x, z) { const w = z < -1 ? 9 : Math.max(0, (4.2 - z) * 1.1); const landOk = z < -1 || Math.abs(x) < w; const br = z < -1 ? Math.abs(x) < 0.22 : (Math.abs(Math.abs(x) - (z + 1) * 0.42) < 0.16 || Math.abs(x) < 0.13); if (!landOk) return [0.01, 2]; return [br ? 0.0 : 0.09 + 0.02 * Math.sin(x * 3) * Math.sin(z * 3), br ? 1 : 0]; },
    labels: [['川', 0, 0.5, -4], ['三角州', 1.6, 0.5, 1.5], ['海（または湖）', -4, 0.3, 4.5]],
    how: '川が海や湖に出る所で、流れがとてもおそくなり、<b>つぶの細かい砂やどろ</b>が積もってできます。川がいくつにも分かれることが多く、三角形に近い形になります。', use: '低くて平らで水が得やすいので、<b>水田</b>や<b>市街地</b>が広がります。', ex: '広島平野（太田川）など', care: '土地が低いので、こう水・高潮や、地震のときの液状化に注意が必要です。' },
  terrace: { name: '河岸段丘', h(x, z) { const ax = Math.abs(x + 0.25 * Math.sin(z * 0.7)); const st = sm(0.5, 0.75, ax) * 0.5 + sm(2.0, 2.3, ax) * 0.8 + sm(3.6, 3.9, ax) * 0.9 + sm(5, 5.6, ax) * 0.9; return [st + 0.02 - z * 0.03, ax < 0.38 ? 1 : 0]; },
    labels: [['川', 0, 0.4, 3], ['段丘面（平らな所）', 3, 1.7, 0], ['段丘崖（がけ）', -2.2, 1.2, 2], ['古い段丘面', -4.6, 2.6, -2]],
    how: '川ぞいの平らな土地（昔の川原）が、土地の隆起や海面の低下などで川に<b>けずりこまれ</b>、階段のように残ってできます。高い段ほど古い時代の川原です。', use: '平らな<b>段丘面</b>は畑・住宅地・道路に、<b>段丘崖</b>は林になっていることが多く、がけの下にはわき水が出ます。', ex: '沼田（群馬県・片品川と利根川）、相模原（神奈川県）など', care: '段丘面は水が得にくく、昔は用水を引くくふうが必要でした。' },
  rias: { name: 'リアス海岸', h(x, z) { const ridge = 1.35 + 0.95 * Math.cos(x * 1.55) + bump(x, z) * 1.5; const hh = ridge - (z + 2.2) * 0.42; return hh < 0.04 ? [0.01, 2] : [hh, 0]; },
    labels: [['湾（入り江）', 2.05, 0.4, 2.2], ['みさき', 0, 1.2, 3.2], ['山地', -3, 3.2, -5]],
    how: '山地の谷が、海面の上昇や土地のしずみこみで<b>海にしずんで</b>できた、のこぎりの歯のように入りくんだ海岸です。谷だった所が湾に、尾根だった所がみさきになります。', use: '湾の中は波がおだやかで水深があるので、<b>漁港</b>や、かき・わかめ・真じゅなどの<b>養しょく</b>がさかんです。', ex: '三陸海岸（岩手県・宮城県）、志摩半島（三重県）、若狭湾（福井県）など', care: '湾の奥ほどせまくなるため、<b>津波</b>が高くなりやすい地形です。' },
  basin: { name: '盆地', h(x, z) { const r = Math.hypot(x * 0.9, z); const hh = 0.12 + sm(2.6, 5.6, r) * (2.6 + bump(x, z) * 3); const river = Math.abs(x - 0.6 * Math.sin(z * 0.6)) < 0.14 && r < 4.4; return [hh - (river ? 0.03 : 0), river ? 1 : 0]; },
    labels: [['盆地（まわりを山にかこまれた平地）', 0, 0.8, 0], ['山地', -4.5, 3.2, -3], ['山地', 4.5, 3.2, 2]],
    how: 'まわりを山にかこまれた平らな土地です。断層の動きで土地がしずんだり、川が運んだ土砂が積もったりしてできます。山のふもとには扇状地ができることがよくあります。', use: '水はけのよい山ぞいの扇状地では<b>果樹</b>（ぶどう・もも・さくらんぼなど）、中央の低い所では<b>水田</b>がつくられます。', ex: '甲府盆地（山梨県）、山形盆地（山形県）、奈良盆地、京都盆地など', care: '海からはなれ、山にかこまれているので、<b>夏は暑く冬は寒い</b>、昼と夜の気温の差が大きい気候になります。' },
};
$('ters').innerHTML = Object.entries(T).map(([k, t], i) => '<button data-k="' + k + '"' + (i === 0 ? ' class="on"' : '') + '>' + t.name + '</button>').join('');
const geo = new THREE.PlaneGeometry(2 * S, 2 * S, N, N); geo.rotateX(-PI / 2);
geo.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array((N + 1) * (N + 1) * 3), 3));
const mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, flatShading: false })); mesh.receiveShadow = true; scene.add(mesh);
const seaM = new THREE.Mesh(new THREE.PlaneGeometry(2 * S, 2 * S), water(0.8, 0x3f8fd8)); seaM.rotation.x = -PI / 2; seaM.position.y = 0.03; scene.add(seaM);
const skirt = new THREE.Mesh(new THREE.BoxGeometry(2 * S, 0.6, 2 * S), mat(0xb9a98c)); skirt.position.y = -0.3; scene.add(skirt);
const wall = new THREE.Mesh(new THREE.BufferGeometry(), mat(0xb9a98c, { side: THREE.DoubleSide })); scene.add(wall);
let cur = 'fan'; const labels = []; const C = new THREE.Color();
function build() {
  const t = T[cur], pos = geo.attributes.position, col = geo.attributes.color; let hasSea = false;
  for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), z = pos.getZ(i), [h, k] = t.h(x, z); pos.setY(i, h); if (k === 2) hasSea = true;
    if (k === 1) C.setHex(0x3f8fd8); else if (k === 2) C.setHex(0x6fa8d8); else if (h < 0.35) C.setHex(0xb9cf9a); else if (h < 1.2) C.setHex(0x9dbb7f).lerp(new THREE.Color(0xc2b27e), (h - 0.35) / 0.85); else C.setHex(0xc2b27e).lerp(new THREE.Color(0x8f7a5a), Math.min(1, (h - 1.2) / 2));
    col.setXYZ(i, C.r, C.g, C.b); }
  pos.needsUpdate = col.needsUpdate = true; geo.computeVertexNormals(); seaM.visible = hasSea;
  { const W = [], id = (ix, iz) => iz * (N + 1) + ix, q = (a, b) => { const ax = pos.getX(a), az = pos.getZ(a), ay = pos.getY(a), bx = pos.getX(b), bz = pos.getZ(b), by = pos.getY(b); W.push(ax, 0, az, bx, 0, bz, bx, by, bz, ax, 0, az, bx, by, bz, ax, ay, az); };
    for (let i = 0; i < N; i++) { q(id(i, 0), id(i + 1, 0)); q(id(i, N), id(i + 1, N)); q(id(0, i), id(0, i + 1)); q(id(N, i), id(N, i + 1)); }
    wall.geometry.dispose(); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(W, 3)); g.computeVertexNormals(); wall.geometry = g; }
  labels.forEach(l => { l.show = false; l.el.remove(); }); labels.length = 0; t.labels.forEach(([s, x, y, z]) => labels.push(v.label(s, [x, y, z], { sub: s === '山地' })));
  $('big').textContent = t.name; $('sub').textContent = '川や海のはたらきでできる地形（手前が下流・海側、奥が上流・山側）';
  $('sU').innerHTML = t.use.replace(/<[^>]+>/g, '').split('。')[0]; $('sE').textContent = t.ex; $('sC').innerHTML = t.care.replace(/<[^>]+>/g, '');
  $('resNote').innerHTML = '<strong>' + t.name + 'のでき方</strong><br>' + t.how + '<br><b>土地の使われ方</b>：' + t.use + '<br><b>例</b>：' + t.ex + '<br><b>気をつけること</b>：' + t.care + '<br><span style="font-size:12.5px">※ 形のとくちょうを見せるための模型です。高さは実さいより大きくしてあります。</span>';
  window.SHARE = t.name + 'はどうやってできる？土地はどう使われる？🏞️\n扇状地・三角州・河岸段丘・リアス海岸・盆地を3Dで👇';
}
$('ters').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; cur = b.dataset.k; $('ters').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); build(); });
build();
