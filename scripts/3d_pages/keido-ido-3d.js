import { THREE, createView, mat, earthTexture, lonlat, EARTH_ROT_Y } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const R = 5, DEG = Math.PI / 180;
const v = createView($('view'), {
  views: { here: { tgt: [0, 0, 0], dist: 21, th: 139.7 * DEG, ph: 0.5 }, north: { tgt: [0, 0, 0], dist: 23, th: 139.7 * DEG, ph: 1.45 }, eq: { tgt: [0, 0, 0], dist: 21, th: 139.7 * DEG, ph: 0 } },
  camRow: '#camRow', bg: 0xeef1f3, shadows: false, occlude: R, minDist: 8, maxDist: 60,
});
const { scene } = v;
const globe = new THREE.Mesh(new THREE.SphereGeometry(R, 96, 64), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.92 }));
globe.rotation.y = EARTH_ROT_Y; scene.add(globe);
earthTexture({ grid: false }).then(t => { globe.material.map = t; globe.material.needsUpdate = true; });
const line = (pts, col, op = 1) => new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: col, transparent: op < 1, opacity: op }));
const par = (la, r = R * 1.003) => { const p = []; for (let lo = 0; lo <= 360; lo += 3) p.push(lonlat(lo, la, r)); return p; };
const mer = (lo, r = R * 1.003) => { const p = []; for (let la = -90; la <= 90; la += 3) p.push(lonlat(lo, la, r)); return p; };
for (let la = -60; la <= 60; la += 30) scene.add(line(par(la), la === 0 ? 0x22262b : 0x8b98a5, la === 0 ? 0.9 : 0.5));
for (let lo = -180; lo < 180; lo += 30) scene.add(line(mer(lo), lo === 0 ? 0x22262b : 0x8b98a5, lo === 0 ? 0.9 : 0.5));
v.label('赤道（緯度0°）', lonlat(100, -3, R * 1.02).toArray(), { sub: true }); v.label('本初子午線（経度0°）', lonlat(0, 25, R * 1.02).toArray(), { sub: true });
v.label('北極点', [0, R * 1.04, 0], { sub: true }); v.label('南極点', [0, -R * 1.04, 0], { sub: true });
const C = [['東京', 35.7, 139.7], ['札幌', 43.1, 141.4], ['那覇', 26.2, 127.7], ['ロンドン', 51.5, -0.1], ['ニューヨーク', 40.7, -74.0], ['カイロ', 30.0, 31.2], ['シンガポール', 1.3, 103.8], ['シドニー', -33.9, 151.2], ['リオデジャネイロ', -22.9, -43.2], ['ケープタウン', -33.9, 18.4]];
$('city').innerHTML = '<option value="">（都市をえらぶ）</option>' + C.map((c, i) => '<option value="' + i + '">' + c[0] + '</option>').join('');
const dot = new THREE.Mesh(new THREE.SphereGeometry(0.14, 20, 14), mat(0xd6352b)); scene.add(dot);
const anti = new THREE.Mesh(new THREE.SphereGeometry(0.11, 16, 12), mat(0x2f7fd0)); scene.add(anti);
const dyn = new THREE.Group(); scene.add(dyn);
const lP = v.label('', [0, 0, 0], { accent: true }), lA = v.label('地球の反対側', [0, 0, 0]);
const fmt = (la, lo) => (la === 0 ? '緯度0°' : (la > 0 ? '北緯' : '南緯') + Math.abs(la) + '°') + '・' + (lo === 0 ? '経度0°' : Math.abs(lo) === 180 ? '経度180°' : (lo > 0 ? '東経' : '西経') + Math.abs(lo) + '°');
function draw(move) {
  const la = +$('lat').value, lo = +$('lon').value, p = lonlat(lo, la, R * 1.01);
  dot.position.copy(p); const alo = lo > 0 ? lo - 180 : lo + 180; anti.position.copy(lonlat(alo, -la, R * 1.01));
  lP.set(fmt(la, lo)); lP.at(...lonlat(lo, la, R * 1.06).toArray()); lA.at(...lonlat(alo, -la, R * 1.06).toArray());
  dyn.clear();
  dyn.add(line(par(la, R * 1.006), 0xe9a23b), line(mer(lo, R * 1.006), 0xd6352b));
  // 地球の中心から：赤道上の点（同じ経度）と、その地点。2本の線のあいだの角が緯度
  const O = new THREE.Vector3(), e = lonlat(lo, 0, R), q = lonlat(lo, la, R), z = lonlat(0, 0, R);
  dyn.add(line([e, O, q], 0xe9a23b), line([z, O], 0x22262b, 0.6));
  const arc = []; for (let i = 0; i <= 20; i++) arc.push(lonlat(lo, la * i / 20, R * 0.35)); dyn.add(line(arc, 0xe9a23b));
  const arc2 = []; for (let i = 0; i <= 30; i++) arc2.push(lonlat(lo * i / 30, 0, R * 0.25)); dyn.add(line(arc2, 0xd6352b));
  if (move) { v.goal.th = lo * DEG; if (Math.abs(v.goal.ph) < 1.2) v.goal.ph = Math.max(-1.1, Math.min(1.1, la * DEG * 0.8 + 0.15)); for (const k in v.views) v.views[k].th = lo * DEG; }
  $('latL').textContent = la === 0 ? '0°（赤道）' : (la > 0 ? '北緯 ' : '南緯 ') + Math.abs(la) + '°'; $('lonL').textContent = lo === 0 ? '0°' : (lo > 0 ? '東経 ' : '西経 ') + Math.abs(lo) + '°';
  $('big').textContent = fmt(la, lo); $('sub').textContent = '赤道から' + (la >= 0 ? '北' : '南') + 'へ ' + Math.abs(la) + '°、本初子午線から' + (lo >= 0 ? '東' : '西') + 'へ ' + Math.abs(lo) + '°';
  $('sA').textContent = fmt(-la, alo); $('sE').textContent = '約 ' + Math.round(Math.abs(la) * 111.1).toLocaleString() + ' km'; $('sP').textContent = '約 ' + Math.round(40075 * Math.cos(la * DEG)).toLocaleString() + ' km';
  $('resNote').innerHTML = '<strong>緯度は南北、経度は東西の位置。</strong><br><span style="color:#b77a12;font-weight:800">緯度</span>は、地球の中心から見て、赤道から南北に何度はなれているか（0°〜90°）。同じ緯度をむすんだ線が<b>緯線</b>で、赤道と平行な輪になります。<br><span style="color:#d6352b;font-weight:800">経度</span>は、イギリスのロンドン（旧グリニッジ天文台）を通る<b>本初子午線</b>から、東西に何度はなれているか（0°〜180°）。同じ経度をむすんだ線が<b>経線</b>で、北極点と南極点をむすびます。<br>緯度1°のきょりは、どこでも約111km。経度1°のきょりは、赤道では約111kmですが、高緯度ほど短くなり、この緯度（' + Math.abs(la) + '°）では約' + Math.round(111.3 * Math.cos(la * DEG)) + 'kmです。<br>地球の正反対の地点（<span style="color:#2f7fd0;font-weight:800">青い点</span>）は、緯度の南北を入れかえ、経度を180°ずらした ' + fmt(-la, alo) + ' です。';
  window.SHARE = fmt(la, lo) + ' の、地球の反対側は ' + fmt(-la, alo) + '🌏\n緯度と経度を地球儀で確かめる3D👇';
}
$('lat').addEventListener('input', () => { $('city').value = ''; draw(false); }); $('lon').addEventListener('input', () => { $('city').value = ''; draw(true); });
$('city').addEventListener('input', () => { const c = C[$('city').value]; if (!c) return; $('lat').value = Math.round(c[1]); $('lon').value = Math.round(c[2]); draw(true); });
draw(true);
