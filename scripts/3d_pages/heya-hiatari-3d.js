import { THREE, createView, mat } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI, DEG = PI / 180, RW = 3.6, RD = 4.5, RH = 2.4, WW = 1.8, WH = 2.0;   // 部屋：間口3.6m・奥行4.5m・天井2.4m、はき出し窓 幅1.8m・高さ2.0m
const v = createView($('view'), {
  views: { persp: { tgt: [0, 0.8, 0], dist: 13, th: 2.5, ph: 0.75 }, top: { tgt: [0, 0, 0], dist: 13, th: PI, ph: 1.45 }, out: { tgt: [0, 1, 0], dist: 14, th: 0.5, ph: 0.3 } },
  camRow: '#camRow', bg: 0xdfe9f2, minDist: 4, maxDist: 40,
});
const { scene, sun, hemi } = v;
hemi.intensity = 0.55;
sun.shadow.camera.left = -7; sun.shadow.camera.right = 7; sun.shadow.camera.top = 7; sun.shadow.camera.bottom = -7; sun.shadow.camera.near = 1; sun.shadow.camera.far = 60; sun.shadow.camera.updateProjectionMatrix(); sun.shadow.normalBias = 0.02; sun.shadow.bias = -0.0005;
const ground = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), mat(0xdde6d2)); ground.rotation.x = -PI / 2; ground.position.y = -0.02; ground.receiveShadow = true; scene.add(ground);
// 部屋（窓は +z の壁。部屋ごと回して、窓の向きを変える）
const room = new THREE.Group(); scene.add(room);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(RW, RD), mat(0xf6ead2)); floor.rotation.x = -PI / 2; floor.receiveShadow = true; room.add(floor);
for (let i = 1; i < 5; i++) { const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(-RW / 2, 0.003, RD / 2 - i * 0.9), new THREE.Vector3(RW / 2, 0.003, RD / 2 - i * 0.9)]), new THREE.LineBasicMaterial({ color: 0xbfa878 })); room.add(l); }
const wallM = () => new THREE.MeshStandardMaterial({ color: 0xf4f1ea, roughness: 0.9, side: THREE.FrontSide, shadowSide: THREE.DoubleSide });
const wall = (w, h, pos, ry, hole) => { const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(w / 2, h); s.lineTo(-w / 2, h); s.closePath();
  if (hole) { const p = new THREE.Path(); p.moveTo(-WW / 2, 0.02); p.lineTo(WW / 2, 0.02); p.lineTo(WW / 2, WH); p.lineTo(-WW / 2, WH); p.closePath(); s.holes.push(p); }
  const m = new THREE.Mesh(new THREE.ShapeGeometry(s), wallM()); m.position.set(...pos); m.rotation.y = ry; m.castShadow = true; m.receiveShadow = true; room.add(m); return m; };
wall(RW, RH, [0, 0, RD / 2], PI, true);         // 窓のある壁（内向き）
wall(RW, RH, [0, 0, -RD / 2], 0);               // 奥の壁
wall(RD, RH, [-RW / 2, 0, 0], PI / 2);          // 左
wall(RD, RH, [RW / 2, 0, 0], -PI / 2);          // 右
const ceil = new THREE.Mesh(new THREE.PlaneGeometry(RW + 0.2, RD + 0.2), new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, side: THREE.DoubleSide })); ceil.rotation.x = PI / 2; ceil.position.y = RH; ceil.castShadow = true; room.add(ceil);
const frame = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(WW, WH, 0.02)), new THREE.LineBasicMaterial({ color: 0x4a4f55 })); frame.position.set(0, WH / 2, RD / 2); room.add(frame);
const eave = new THREE.Mesh(new THREE.BoxGeometry(RW, 0.06, 1), mat(0x8a8f96)); eave.castShadow = true; room.add(eave);
const table = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.04, 0.9), mat(0xa9744a)); table.position.set(0, 0.35, 0.3); table.castShadow = table.receiveShadow = true; room.add(table);
const reach = new THREE.Line(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0xd6352b })); room.add(reach);
// 方位と太陽
const lN = v.label('北', [0, 0, -7]), lS = v.label('南', [0, 0, 7]), lE = v.label('東', [-7, 0, 0], { sub: true }), lW = v.label('西', [7, 0, 0], { sub: true });   // 南を +z に取る（東は −x）
const sunBall = new THREE.Mesh(new THREE.SphereGeometry(0.35, 20, 14), new THREE.MeshBasicMaterial({ color: 0xffc233 })); scene.add(sunBall);
const lSun = v.label('太陽', [0, 0, 0], { accent: true, obj: sunBall });
const path = new THREE.Line(new THREE.BufferGeometry(), new THREE.LineDashedMaterial({ color: 0xe0a020, dashSize: 0.3, gapSize: 0.2 })); scene.add(path);
const LAT = { sapporo: ['札幌', 43.1], tokyo: ['東京', 35.7], naha: ['那覇', 26.2] }, SEA = { summer: ['夏至（6月21日ごろ）', 23.44], equinox: ['春分・秋分', 0], winter: ['冬至（12月22日ごろ）', -23.44] }, DIR = { s: ['南', 0], e: ['東', -90], w: ['西', 90], n: ['北', 180] };
const pick = (id, obj, def) => { $(id).innerHTML = Object.entries(obj).map(([k, o]) => '<button data-k="' + k + '"' + (k === def ? ' class="on"' : '') + '>' + o[0] + '</button>').join(''); $(id).dataset.v = def; $(id).addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; $(id).dataset.v = b.dataset.k; $(id).querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); update(); }); };
pick('lat', LAT, 'tokyo'); pick('sea', SEA, 'winter'); pick('dir', DIR, 's');
// 太陽の向き（高さ alt、方位 az：南が0・西がプラス）→ 画面のベクトル（南 +z、西 +x、上 +y）
function sunAt(lat, dec, hour) { const H = (hour - 12) * 15 * DEG, la = lat * DEG, de = dec * DEG;
  const alt = Math.asin(Math.sin(la) * Math.sin(de) + Math.cos(la) * Math.cos(de) * Math.cos(H));
  const az = Math.atan2(Math.sin(H), Math.cos(H) * Math.sin(la) - Math.tan(de) * Math.cos(la));
  return { alt, az, dir: new THREE.Vector3(Math.cos(alt) * Math.sin(az), Math.sin(alt), Math.cos(alt) * Math.cos(az)) }; }
const hm = h => { const m = Math.round(h * 60); return Math.floor(m / 60) + ':' + String(m % 60).padStart(2, '0'); };
const azName = a => { const d = ((a / DEG) + 360) % 360; return ['南', '南西', '西', '北西', '北', '北東', '東', '南東'][Math.round(d / 45) % 8]; };
function update() {
  const lat = LAT[$('lat').dataset.v][1], dec = SEA[$('sea').dataset.v][1], wdir = DIR[$('dir').dataset.v][1] * DEG, hr = +$('hr').value, ev = +$('ev').value;
  $('hrL').textContent = hm(hr); $('evL').textContent = ev ? ev.toFixed(1) + ' m' : 'なし';
  room.rotation.y = wdir;       // 窓（+z）を、南から西へ wdir だけ回した向きに
  eave.visible = ev > 0; eave.scale.z = Math.max(0.01, ev); eave.position.set(0, WH + 0.1, RD / 2 + ev / 2);
  const s = sunAt(lat, dec, hr), up = s.alt > 0;
  sun.intensity = up ? 1.2 + 2.8 * Math.min(1, Math.sin(s.alt) * 2.2) : 0; hemi.intensity = up ? 1.15 : 0.4;
  sun.position.copy(s.dir).multiplyScalar(25); sun.target.position.set(0, 0, 0); sunBall.position.copy(s.dir).multiplyScalar(8.5); sunBall.visible = up; lSun.show = up;
  { const p = []; for (let h = 4; h <= 20; h += 0.25) { const q = sunAt(lat, dec, h); if (q.alt > -0.02) p.push(q.dir.clone().multiplyScalar(8.5)); } path.geometry.dispose(); path.geometry = new THREE.BufferGeometry().setFromPoints(p); path.computeLineDistances(); }
  // 日ざしが床にとどく奥行き：窓に垂直な面で見た太陽の高さ（プロファイル角）で決まる
  const rel = s.az - wdir, front = Math.cos(rel), noon = 90 - lat + dec;
  let depth = 0, txt;
  if (!up) txt = '太陽は地平線の下です';
  else if (front <= 0.02) txt = '太陽は窓の後ろ側にあるので、直せつの日ざしは入りません';
  else { const tanP = Math.tan(s.alt) / front; depth = ev ? Math.max(0, Math.min(WH / tanP, (WH + 0.1) / tanP - ev)) : WH / tanP; txt = depth <= 0.01 ? 'ひさしが日ざしをさえぎっています' : depth > RD ? '日ざしは部屋のいちばん奥の壁までとどきます' : '窓から ' + depth.toFixed(1) + 'm の所まで、床に日が当たります'; }
  const dd = Math.min(depth, RD);
  reach.geometry.dispose(); reach.geometry = new THREE.BufferGeometry().setFromPoints(dd > 0.01 ? [new THREE.Vector3(-RW / 2, 0.01, RD / 2 - dd), new THREE.Vector3(RW / 2, 0.01, RD / 2 - dd)] : []);
  $('big').textContent = up && front > 0.02 ? Math.min(depth, 99).toFixed(1) : '0'; $('sub').textContent = txt;
  $('sAlt').textContent = up ? (s.alt / DEG).toFixed(1) + '°' : '—（夜）'; $('sAz').textContent = up ? azName(s.az) : '—'; $('sNoon').textContent = noon.toFixed(1) + '°';
  $('resNote').innerHTML = '<strong>冬は太陽が低いので、日ざしが部屋の奥までとどく。夏は高いので、窓ぎわだけ。</strong><br>' + LAT[$('lat').dataset.v][0] + 'の正午の太陽の高さ（南中高度）は、夏至 ' + (90 - lat + 23.44).toFixed(1) + '°、春分・秋分 ' + (90 - lat).toFixed(1) + '°、冬至 ' + (90 - lat - 23.44).toFixed(1) + '° です。南向きの窓にひさしを付けると、高い夏の日ざしはさえぎり、低い冬の日ざしは取り入れることができます。<br>東向きの窓は朝、西向きの窓は夕方に、低い日ざしが奥まで入ります。北向きの窓には、直せつの日ざしはほとんど入りません。<br><span style="font-size:12.5px">※ 部屋は間口3.6m・奥行4.5m（約10じょう）、窓は幅1.8m・高さ2.0m。時刻は太陽が真南にくる時を12時とした時刻です。まわりの建物のかげは考えていません。</span>';
  window.SHARE = LAT[$('lat').dataset.v][0] + '・' + SEA[$('sea').dataset.v][0].replace(/（.*/, '') + 'の' + hm(hr) + '、' + DIR[$('dir').dataset.v][0] + '向きの窓から日ざしは' + (up && front > 0.02 ? depth.toFixed(1) + 'm' : '入らない') + '☀️\n部屋の日当たりを3Dで確かめる👇';
}
let playing = false;
$('playBtn').onclick = () => { playing = !playing; $('playBtn').textContent = playing ? '❚❚ 止める' : '▶ 1日を進める'; };
v.onFrame((t, dt) => { if (!playing) return; let h = +$('hr').value + dt * 1.5; if (h > 19) h = 5; $('hr').value = h; update(); });
['hr', 'ev'].forEach(id => $(id).addEventListener('input', update));
update();
