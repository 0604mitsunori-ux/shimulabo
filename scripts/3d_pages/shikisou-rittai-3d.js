import { THREE, createView } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI;
const v = createView($('view'), {
  views: { persp: { tgt: [0, 0, 0], dist: 26, th: 0.4, ph: 0.35 }, top: { tgt: [0, 0, 0], dist: 26, th: 0, ph: 1.45 }, side: { tgt: [0, 0, 0], dist: 26, th: 0, ph: 0.02 } },
  camRow: '#camRow', bg: 0x8d8d8d, minDist: 8, maxDist: 60, shadows: false,
});
const { scene } = v;
// 12色相環（学校でよく使う色の名前）と、その純色
const HUE = [['赤', 0xe60012], ['赤みのだいだい', 0xf15a22], ['黄みのだいだい', 0xf7931e], ['黄', 0xffe100], ['黄緑', 0x8fc31f], ['緑', 0x00a651], ['青緑', 0x00a99d], ['緑みの青', 0x0090c8], ['青', 0x0068b7], ['青紫', 0x4b3b9b], ['紫', 0x8e2d8f], ['赤紫', 0xd4145a]];
const NV = 9, NC = 4, R = 5.2, HGT = 9;   // 明度9段階・彩度4段階
const N = HUE.length * NV * NC + NV, mesh = new THREE.InstancedMesh(new THREE.SphereGeometry(0.42, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffffff }), N); scene.add(mesh);
const W = new THREE.Color(0xffffff), K = new THREE.Color(0x000000), C = new THREE.Color(), G = new THREE.Color(), M = new THREE.Matrix4(), S = new THREE.Vector3(), Q = new THREE.Quaternion();
const colorAt = (h, val, c) => { const p = new THREE.Color(HUE[h][1]), t = val / (NV - 1); const full = t > 0.5 ? p.clone().lerp(W, (t - 0.5) * 2) : K.clone().lerp(p, t * 2); G.setRGB(t, t, t); return C.copy(G).lerp(full, c); };
const items = [];
for (let val = 0; val < NV; val++) { items.push({ h: -1, val, c: 0 }); for (let h = 0; h < 12; h++) for (let c = 1; c <= NC; c++) items.push({ h, val, c }); }
$('hues').innerHTML = HUE.map((x, i) => '<button data-h="' + i + '" title="' + x[0] + '" style="background:#' + x[1].toString(16).padStart(6, '0') + ';color:' + (i === 3 || i === 4 ? '#222' : '#fff') + '"' + (i === 0 ? ' class="on"' : '') + '>' + x[0] + '</button>').join('');
let hue = 0;
const lT = v.label('白（明度が高い）', [0, HGT / 2 + 0.9, 0]), lB = v.label('黒（明度が低い）', [0, -HGT / 2 - 0.9, 0]), lS = v.label('', [0, 0, 0], { accent: true }), lC = v.label('', [0, 0, 0]);
function draw() {
  const val = +$('val').value, chr = +$('chr').value, mode = document.querySelector('input[name=mode]:checked').value, comp = (hue + 6) % 12;
  items.forEach((it, i) => {
    const t = it.val / (NV - 1), rmax = R * (1 - Math.abs(2 * t - 1) * 0.92), r = it.c / NC * rmax, a = it.h < 0 ? 0 : it.h / 12 * 2 * PI;
    let show = true;
    if (mode === 'hue') show = it.h < 0 || it.h === hue || ($('comp').checked && it.h === comp);
    else if (mode === 'val') show = it.val === val;
    const sel = it.h === hue && it.val === val && it.c === chr;
    S.setScalar(show ? (sel ? 1.7 : 1) : 0.0001); M.compose(new THREE.Vector3(r * Math.sin(a), (t - 0.5) * HGT, r * Math.cos(a)), Q, S); mesh.setMatrixAt(i, M);
    mesh.setColorAt(i, it.h < 0 ? C.setRGB(t, t, t) : colorAt(it.h, it.val, it.c / NC));
    if (sel) { lS.at(r * Math.sin(a), (t - 0.5) * HGT + 0.8, r * Math.cos(a)); }
  });
  mesh.instanceMatrix.needsUpdate = true; mesh.instanceColor.needsUpdate = true;
  const col = colorAt(hue, val, chr / NC).clone(), hex = '#' + col.getHexString(), cc = colorAt(comp, 4, 1).clone();
  const a2 = comp / 12 * 2 * PI; lC.set('補色：' + HUE[comp][0]); lC.at(R * 1.15 * Math.sin(a2), 0, R * 1.15 * Math.cos(a2)); lC.show = $('comp').checked;
  const vn = ['とても暗い', '暗い', '暗い', 'やや暗い', '中くらい', 'やや明るい', '明るい', '明るい', 'とても明るい'][val], cn = ['', 'にぶい（低い）', 'やや低い', 'やや高い', 'あざやか（高い）'][chr];
  lS.set(HUE[hue][0] + '・明度' + (val + 1) + '・彩度' + chr);
  $('valL').textContent = (val + 1) + ' / 9（' + vn + '）'; $('chrL').textContent = chr + ' / 4（' + cn + '）';
  $('big').innerHTML = '<span style="display:inline-block;width:1.1em;height:1.1em;border-radius:50%;vertical-align:-0.12em;margin-right:.25em;border:2px solid #fff;box-shadow:0 0 0 1px #999;background:' + hex + '"></span>' + HUE[hue][0];
  $('sub').textContent = '色相：' + HUE[hue][0] + '／明度：' + vn + '／彩度：' + cn;
  $('sH').textContent = HUE[hue][0] + '（12色相環の ' + (hue + 1) + ' 番目）'; $('sC').innerHTML = '<span style="display:inline-block;width:.9em;height:.9em;border-radius:50%;vertical-align:-0.08em;margin-right:.3em;background:#' + cc.getHexString() + '"></span>' + HUE[comp][0]; $('sX').textContent = hex.toUpperCase() + '（画面上の色）';
  $('resNote').innerHTML = '<strong>色は「色相・明度・彩度」の3つで表せる（色の三属性）。</strong><br><b>色相</b>は、赤・黄・青などの色みのちがい。輪にならべたものが色相環で、この立体では<b>まわりをぐるりと回る向き</b>です。<br><b>明度</b>は、明るさの度合い。立体の<b>上下の向き</b>で、上ほど明るく（白に近く）、下ほど暗く（黒に近く）なります。<br><b>彩度</b>は、あざやかさの度合い。<b>中心からのきょり</b>で、外がわほどあざやか、中心の軸は色みのない無彩色（白・灰色・黒）です。<br>色相環で向かい合う色が<b>補色</b>です（' + HUE[hue][0] + 'の補色は' + HUE[comp][0] + '）。補色をならべると、おたがいを目立たせます。<br><span style="font-size:12.5px">※ 色の三属性を見せるためにかんたんにした模型です。実さいの色立体（マンセルなど）は、色相によって形がでこぼこしています。色は画面によって少しちがって見えます。</span>';
  window.SHARE = HUE[hue][0] + '・明度' + (val + 1) + '・彩度' + chr + '。色を「色相・明度・彩度」の立体で見る🎨\n色立体を3Dで回す👇';
}
$('hues').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; hue = +b.dataset.h; $('hues').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); draw(); });
['val', 'chr'].forEach(k => $(k).addEventListener('input', draw)); $('comp').addEventListener('change', draw);
document.querySelectorAll('input[name=mode]').forEach(r => r.addEventListener('change', draw));
draw();
