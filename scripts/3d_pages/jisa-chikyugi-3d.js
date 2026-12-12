import { THREE, createView, earthTexture, lonlat, EARTH_ROT_Y } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const R = 5, DEG = Math.PI / 180;
const v = createView($('view'), {
  views: { japan: { tgt: [0, 0, 0], dist: 21, th: 135 * DEG, ph: 0.45 }, north: { tgt: [0, 0, 0], dist: 23, th: 135 * DEG, ph: 1.45 }, line: { tgt: [0, 0, 0], dist: 21, th: 180 * DEG, ph: 0.3 } },
  camRow: '#camRow', bg: 0xeef1f3, shadows: false, occlude: R, minDist: 8, maxDist: 60,
});
const { scene } = v;
v.hemi.intensity = 1.5; v.sun.intensity = 0.5;
const globe = new THREE.Mesh(new THREE.SphereGeometry(R, 96, 64), new THREE.MeshBasicMaterial({ color: 0xffffff }));
globe.rotation.y = EARTH_ROT_Y; scene.add(globe);
earthTexture({ grid: false }).then(t => { globe.material.map = t; globe.material.needsUpdate = true; });
// 経線（15°ごと＝1時間ごと）と赤道
const mer = lon => { const p = []; for (let la = -90; la <= 90; la += 3) p.push(lonlat(lon, la, R * 1.003)); return p; };
for (let lo = -180; lo < 180; lo += 15) scene.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(mer(lo)), new THREE.LineBasicMaterial({ color: lo === 0 ? 0x22262b : 0x8b98a5, transparent: true, opacity: lo === 0 ? 0.9 : 0.55 })));
{ const p = []; for (let lo = 0; lo <= 360; lo += 3) p.push(lonlat(lo, 0, R * 1.003)); scene.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(p), new THREE.LineBasicMaterial({ color: 0x8b98a5 }))); }
{ const p = mer(180).map(q => q.multiplyScalar(1.004)); const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(p), new THREE.LineDashedMaterial({ color: 0xd6352b, dashSize: 0.25, gapSize: 0.15 })); l.computeLineDistances(); scene.add(l); }
v.label('経度0°（本初子午線）', [...lonlat(0, -20, R * 1.02).toArray()], { sub: true }); v.label('日付変更線（ほぼ経度180°）', [...lonlat(180, -15, R * 1.02).toArray()], { sub: true });
for (let lo = -165; lo <= 180; lo += 30) { const q = lonlat(lo, 2, R * 1.02); v.label((lo === 180 ? '180°' : lo > 0 ? '東経' + lo + '°' : '西経' + (-lo) + '°'), [q.x, q.y, q.z], { sub: true }); }
// 都市：名前、経度、緯度、標準時（UTCとの差）。標準時子午線＝差×15°
const C = [['東京（日本）', 139.7, 35.7, 9], ['ロンドン（イギリス）', -0.1, 51.5, 0], ['ニューヨーク（アメリカ）', -74.0, 40.7, -5], ['ロサンゼルス（アメリカ）', -118.2, 34.1, -8], ['ホノルル（ハワイ）', -157.9, 21.3, -10],
  ['シドニー（オーストラリア）', 151.2, -33.9, 10], ['ペキン（中国）', 116.4, 39.9, 8], ['バンコク（タイ）', 100.5, 13.8, 7], ['ドバイ（アラブ首長国連邦）', 55.3, 25.2, 4], ['カイロ（エジプト）', 31.2, 30.0, 2],
  ['パリ（フランス）', 2.35, 48.9, 1], ['モスクワ（ロシア）', 37.6, 55.8, 3], ['リオデジャネイロ（ブラジル）', -43.2, -22.9, -3], ['ウェリントン（ニュージーランド）', 174.8, -41.3, 12]];
const opt = C.map((c, i) => '<option value="' + i + '">' + c[0] + '</option>').join('');
$('ca').innerHTML = opt; $('cb').innerHTML = opt; $('ca').value = 0; $('cb').value = 2;
const dot = col => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.13, 16, 12), new THREE.MeshBasicMaterial({ color: col })); scene.add(m); return m; };
const dA = dot(0xd6352b), dB = dot(0x2c6b86), lA = v.label('', [0, 0, 0], { accent: true }), lB = v.label('', [0, 0, 0], { accent: true });
const mk = col => { const l = new THREE.Line(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: col })); scene.add(l); return l; };
const mA = mk(0xd6352b), mB = mk(0x2c6b86);
const arcG = new THREE.Line(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0xf0a020 })); scene.add(arcG);
const mLon = off => off * 15, lonS = lo => lo === 0 ? '経度0°' : Math.abs(lo) === 180 ? '経度180°' : (lo > 0 ? '東経' : '西経') + Math.abs(lo) + '°';
const hm = h => { const m = Math.round(h * 60); return Math.floor(m / 60) + ':' + String(m % 60).padStart(2, '0'); };
function update() {
  const a = C[+$('ca').value], b = C[+$('cb').value], t = +$('tm').value;
  [[a, dA, lA, mA], [b, dB, lB, mB]].forEach(([c, d, l, m]) => { const p = lonlat(c[1], c[2], R * 1.01); d.position.copy(p); l.at(p.x, p.y, p.z);
    m.geometry.dispose(); m.geometry = new THREE.BufferGeometry().setFromPoints(mer(mLon(c[3])).map(q => q.multiplyScalar(1.004))); });
  const diff = b[3] - a[3], la = mLon(a[3]), lb = mLon(b[3]);     // B は A より diff 時間 進んでいる（マイナスなら遅れている）
  { const p = [], n = 48; for (let i = 0; i <= n; i++) p.push(lonlat(la + (lb - la) * i / n, 0, R * 1.012)); arcG.geometry.dispose(); arcG.geometry = new THREE.BufferGeometry().setFromPoints(p); }
  let tb = t + diff, day = 0; if (tb >= 24) { tb -= 24; day = 1; } if (tb < 0) { tb += 24; day = -1; }
  lA.set(a[0].replace(/（.*/, '') + ' ' + hm(t)); lB.set(b[0].replace(/（.*/, '') + ' ' + hm(tb) + (day ? (day > 0 ? '（次の日）' : '（前の日）') : ''));
  $('tmL').textContent = hm(t);
  const same = a[1] > 0 === b[1] > 0 || la === 0 || lb === 0, dl = Math.abs(lb - la);
  $('big').textContent = Math.abs(diff); $('sub').textContent = diff === 0 ? '2つの都市は同じ時刻です' : b[0].replace(/（.*/, '') + 'は、' + a[0].replace(/（.*/, '') + 'より ' + Math.abs(diff) + ' 時間 ' + (diff > 0 ? '進んでいる' : 'おくれている');
  $('sD').textContent = dl + '°（' + lonS(la) + ' と ' + lonS(lb) + '）'; $('sT').textContent = hm(tb) + (day ? (day > 0 ? '（次の日）' : '（前の日）') : '（同じ日）'); $('sF').textContent = dl + '° ÷ 15° ＝ ' + Math.abs(diff) + ' 時間';
  $('resNote').innerHTML = '<strong>時差＝標準時子午線の経度の差 ÷ 15°。</strong><br>地球は24時間で1回転（360°）するので、経度15°で1時間の時差になります。' + (la * lb < 0 ? '東経と西経にまたがるときは、2つの経度を<b>たして</b>から15でわります（' + Math.abs(la) + '°＋' + Math.abs(lb) + '°＝' + dl + '°）。' : '同じ東経どうし・西経どうしなら、経度を<b>ひいて</b>から15でわります。') + '<br>東にある都市ほど時刻が進んでいます。' + a[0].replace(/（.*/, '') + 'が ' + hm(t) + ' のとき、' + b[0].replace(/（.*/, '') + 'は ' + hm(tb) + (day ? (day > 0 ? '（次の日）' : '（前の日）') : '') + ' です。<br><span style="font-size:12.5px">※ 標準時は国や地域が決めているので、実さいの経度とぴったり合わない所もあります。サマータイムは入れていません。</span>';
  window.SHARE = a[0].replace(/（.*/, '') + 'と' + b[0].replace(/（.*/, '') + 'の時差は' + Math.abs(diff) + '時間🌏（経度の差' + dl + '°÷15°）\n地球儀を回して時差を確かめる3D👇';
}
['ca', 'cb', 'tm'].forEach(id => $(id).addEventListener('input', update));
$('ca').addEventListener('change', () => { const c = C[+$('ca').value]; v.goal.th = c[1] * DEG; v.goal.ph = Math.max(-0.2, Math.min(0.9, c[2] * DEG)); });
$('cb').addEventListener('change', () => { const c = C[+$('cb').value]; v.goal.th = c[1] * DEG; v.goal.ph = Math.max(-0.2, Math.min(0.9, c[2] * DEG)); });
update();
