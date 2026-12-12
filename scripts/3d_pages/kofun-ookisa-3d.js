import { THREE, createView, mat } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI, U = 1 / 40;   // 40m → 1
const v = createView($('view'), {
  views: { persp: { tgt: [0, 0.3, 0], dist: 30, th: 0.7, ph: 0.5 }, top: { tgt: [0, 0, 0], dist: 32, th: 0, ph: 1.45 }, side: { tgt: [0, 1, 0], dist: 28, th: PI / 2, ph: 0.06 } },
  camRow: '#camRow', bg: 0xe9eef0, minDist: 4, maxDist: 90,
});
const { scene } = v;
const ground = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), mat(0xcfd8c4)); ground.rotation.x = -PI / 2; ground.receiveShadow = true; scene.add(ground);
const grid = new THREE.GridHelper(100 * 40 * U, 40, 0xb7c2ac, 0xb7c2ac); grid.position.y = 0.004; scene.add(grid);   // 100mごとの線
// 墳丘長 L、後円部の直径 D・高さ H1、前方部の幅 W・高さ H2（m）。出典は記事の表
const KOFUN = {
  daisen: ['大仙古墳（仁徳天皇陵古墳）', '大阪府堺市・5世紀', 486, 249, 35.8, 307, 33.9],
  konda: ['誉田御廟山古墳（応神天皇陵古墳）', '大阪府羽曳野市・5世紀', 425, 250, 35, 300, 36],
  hashi: ['箸墓古墳', '奈良県桜井市・3世紀', 278, 150, 30, 130, 16],
};
const CMP = {
  pyramid: ['クフ王のピラミッド', '底辺 約230m・高さ 約146m（完成時）'], soccer: ['サッカーコート', '105m × 68m'], train: ['新幹線16両', '長さ 約400m'], tower: ['東京タワー', '高さ 333m'], pool: ['25mプール', '25m × 13m'], gym: ['学校の体育館（例）', '約40m × 30m・高さ 約12m'],
};
$('kofun').innerHTML = Object.entries(KOFUN).map(([k, c], i) => '<button data-k="' + k + '"' + (i === 0 ? ' class="on"' : '') + '>' + c[0].replace(/（.*/, '') + '</button>').join('');
$('cmp').innerHTML = Object.entries(CMP).map(([k, c], i) => '<label><input type="checkbox" value="' + k + '"' + (i < 2 ? ' checked' : '') + '> ' + c[0] + '</label>').join('');
const green = mat(0x7fa66a), green2 = mat(0x8fb57a), stone = mat(0xe0c98f), lawn = mat(0x5fa85a), gray = mat(0xd6d9dd), red = mat(0xe0623a), blue = mat(0x4f9fd8);
let grp = null, cur = 'daisen'; const labels = [];
function kofunMesh([, , L, D, H1, W, H2]) {
  const g = new THREE.Group(), r = D / 2;
  // 後円部：3だんの円すい台
  for (let i = 0; i < 3; i++) { const r0 = r * (1 - i * 0.26), r1 = r * (1 - i * 0.26 - 0.2), h = H1 / 3; const m = new THREE.Mesh(new THREE.CylinderGeometry(r1 * U, r0 * U, h * U, 64), i % 2 ? green2 : green); m.position.set(0, (i + 0.5) * h * U, -(L / 2 - r) * U); m.castShadow = m.receiveShadow = true; g.add(m); }
  // 前方部：3だんの台形（手前が広い）
  const z0 = -(L / 2 - r) * U + r * 0.55 * U, z1 = L / 2 * U;
  for (let i = 0; i < 3; i++) { const k = 1 - i * 0.24, w0 = r * 0.75 * k, w1 = W / 2 * k, h = H2 / 3, zz1 = z1 - i * 0.06 * L * U;
    const s = new THREE.Shape(); s.moveTo(-w0 * U, -z0); s.lineTo(w0 * U, -z0); s.lineTo(w1 * U, -zz1); s.lineTo(-w1 * U, -zz1); s.closePath();
    const eg = new THREE.ExtrudeGeometry(s, { depth: h * U, bevelEnabled: false }); eg.rotateX(-PI / 2);
    const m = new THREE.Mesh(eg, i % 2 ? green2 : green); m.position.y = i * h * U; m.castShadow = m.receiveShadow = true; g.add(m); }
  return g;
}
function lab(text, x, y, z, acc) { const l = v.label(text, [x, y, z], { accent: !!acc }); labels.push(l); return l; }
function build() {
  if (grp) scene.remove(grp); grp = new THREE.Group(); scene.add(grp);
  labels.forEach(l => { l.show = false; l.el.remove(); }); labels.length = 0;
  const K = KOFUN[cur], [name, where, L, D, H1, W, H2] = K;
  grp.add(kofunMesh(K)); lab(name.replace(/（.*/, '') + ' ' + L + 'm', 0, H1 * U + 0.6, -(L / 2 - D / 2) * U, true);
  let x = Math.max(W, D) / 2 * U + 1.2; const on = [...$('cmp').querySelectorAll('input:checked')].map(i => i.value);
  const put = (mesh, w, h, text) => { mesh.position.x = x + w / 2; mesh.castShadow = mesh.receiveShadow = true; grp.add(mesh); lab(text, x + w / 2, h + 0.5, mesh.position.z); x += w + 1; };
  for (const k of on) {
    if (k === 'pyramid') { const g = new THREE.ConeGeometry(230 / 2 * Math.SQRT2 * U, 146 * U, 4); g.rotateY(PI / 4); const m = new THREE.Mesh(g, stone); m.position.y = 146 / 2 * U; put(m, 230 * U, 146 * U, 'ピラミッド 230m'); }
    if (k === 'soccer') { const m = new THREE.Mesh(new THREE.BoxGeometry(68 * U, 0.02, 105 * U), lawn); m.position.y = 0.012; put(m, 68 * U, 0.1, 'サッカーコート 105m'); }
    if (k === 'train') { const m = new THREE.Mesh(new THREE.BoxGeometry(3.4 * U * 3, 3.6 * U * 3, 400 * U), blue); m.position.y = 3.6 * U * 1.5; put(m, 3.4 * U * 3, 0.4, '新幹線16両 400m'); }
    if (k === 'tower') { const m = new THREE.Mesh(new THREE.ConeGeometry(95 / 2 * Math.SQRT2 * U * 0.6, 333 * U, 4, 1, true), red); m.rotation.y = PI / 4; m.position.y = 333 / 2 * U; put(m, 95 * U * 0.6, 333 * U, '東京タワー 333m'); }
    if (k === 'pool') { const m = new THREE.Mesh(new THREE.BoxGeometry(13 * U, 0.03, 25 * U), blue); m.position.y = 0.016; put(m, 13 * U, 0.1, '25mプール'); }
    if (k === 'gym') { const m = new THREE.Mesh(new THREE.BoxGeometry(30 * U, 12 * U, 40 * U), gray); m.position.y = 6 * U; put(m, 30 * U, 12 * U, '体育館 40m'); }
  }
  v.goal.tgt.set(x / 2 - Math.max(W, D) / 4 * U, 0.3, 0);
  const walk = L / 80;
  $('big').textContent = L; $('sub').textContent = name + '（' + where + '）の墳丘の長さ';
  $('sS').textContent = (L / 105).toFixed(1) + ' 面ぶん（たてに並べて）'; $('sP').textContent = (L / 230).toFixed(1) + ' 倍（高さは約' + (146 / H1).toFixed(1) + '分の1）'; $('sW').textContent = '約 ' + Math.round(walk) + ' 分（1分に80m歩くとして）';
  $('resNote').innerHTML = '<strong>長さはピラミッドの約' + (L / 230).toFixed(1) + '倍。でも高さは' + H1 + 'm。</strong><br>後円部（丸い方）の直径は' + D + 'm・高さ' + H1 + 'm、前方部（四角い方）の幅は' + W + 'm・高さ' + H2 + 'mです。前方後円墳は、高さよりも広さで大きさを見せるお墓でした。' + (cur === 'daisen' ? '<br>大仙古墳は、クフ王のピラミッド・秦の始皇帝陵とならぶ、世界最大級のお墓です。建設会社の大林組は、古代のやり方で造ると1日に最大2,000人が働いて15年8か月かかる、と試算しています（1985年）。' : cur === 'hashi' ? '<br>箸墓古墳は、最も古い時期の大きな前方後円墳の1つです。前方部の先が三味線の「ばち」のように開いています（この模型では台形で表しています）。' : '<br>誉田御廟山古墳は、長さでは大仙古墳に次いで2番目です。') + '<br><span style="font-size:12.5px">※ 地面の線は100mごと。模型は、だんだんになった形をかんたんにしたものです。</span>';
  window.SHARE = name.replace(/（.*/, '') + 'の長さは' + L + 'm。サッカーコート' + (L / 105).toFixed(1) + '面ぶん、ピラミッドの底辺の' + (L / 230).toFixed(1) + '倍🗝️\n古墳の大きさを3Dでくらべる👇';
}
$('kofun').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; cur = b.dataset.k; $('kofun').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); build(); });
$('cmp').addEventListener('change', build);
build();
