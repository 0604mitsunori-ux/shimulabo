import { THREE, createView, mat, earthTexture, lonlat, EARTH_ROT_Y } from '../../assets/three/sim3d.js';
import { animator, ease, burst } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), R = 5, DEG = Math.PI / 180;
const v = createView($('view'), {
  views: { follow: { tgt: [0, 0, 0], dist: 19, th: -10 * DEG, ph: 0.45 }, atl: { tgt: [0, 0, 0], dist: 21, th: -30 * DEG, ph: 0.25 }, pac: { tgt: [0, 0, 0], dist: 21, th: -170 * DEG, ph: 0.1 } },
  camRow: '#camRow', bg: 0xe9eef2, shadows: false, occlude: R, minDist: 8, maxDist: 60,
});
const { scene } = v, A = animator(v);
const globe = new THREE.Mesh(new THREE.SphereGeometry(R, 96, 64), new THREE.MeshBasicMaterial({ color: 0xffffff })); globe.rotation.y = EARTH_ROT_Y; scene.add(globe);
earthTexture({ grid: true }).then(t => { globe.material.map = t; globe.material.needsUpdate = true; });
// 航路（[経度, 緯度, 名前]）。途中の点は、陸をさけるためのめやす
const ROUTE = {
  col: { name: 'コロンブス', col: 0xd6352b, years: '1492年', by: 'スペイン', did: '大西洋を西へ進み、カリブ海の島に着いた（アメリカ大陸への航路をひらいた）',
    note: 'コロンブスは、西へ進めばアジア（インド）に着くと考えて出発し、約2か月でカリブ海の島に着きました。本人は、そこをインドの一部だと考えていました。',
    pts: [[-6.9, 37.2, 'パロス（スペイン）1492年8月'], [-16.5, 28.1, 'カナリア諸島'], [-45, 26], [-74.5, 24, 'サンサルバドル島 1492年10月']] },
  gam: { name: 'バスコ・ダ・ガマ', col: 0x3f9d5a, years: '1497〜1498年', by: 'ポルトガル', did: 'アフリカの南のはし（喜望峰）を回って、インドに着いた（インド航路をひらいた）',
    note: 'ポルトガルは、アフリカの西の海岸を南へ進む航路を少しずつ広げていました。バスコ・ダ・ガマは喜望峰を回ってインドのカリカットに着き、アジアの香辛料を海の道で直接手に入れられるようになりました。',
    pts: [[-9.1, 38.7, 'リスボン（ポルトガル）1497年7月'], [-23.5, 15, 'ベルデ岬諸島'], [-28, -8], [-22, -28], [18.5, -34.4, '喜望峰'], [28, -35.5], [36.5, -24], [40.7, -15, 'モザンビーク'], [40.1, -3.2, 'マリンディ'], [58, 6], [75.8, 11.25, 'カリカット（インド）1498年5月']] },
  mag: { name: 'マゼランの船隊', col: 0x2c6b86, years: '1519〜1522年', by: 'スペイン', did: '西回りで世界を一周した（地球が丸いことを、航海で確かめた）',
    note: 'マゼランは、南アメリカの南のはしの海峡（マゼラン海峡）をぬけて太平洋をわたりました。マゼラン自身は1521年にフィリピンで戦死しましたが、残った船員が航海を続け、1522年にスペインへ帰り着きました。',
    pts: [[-6.35, 36.8, 'サンルーカル（スペイン）1519年9月'], [-16.5, 28.1], [-26, 6], [-33, -9], [-41, -23.5, 'リオデジャネイロ付近'], [-53, -36], [-63.5, -46], [-68.5, -52.6, 'マゼラン海峡 1520年'], [-77, -51], [-92, -33], [-130, -14], [-172, 4], [144.8, 13.4, 'グアム島 1521年3月'], [124.5, 10.3, 'フィリピン（マゼラン戦死）1521年4月'], [127.4, 0.8, 'モルッカ諸島'], [125, -9.5], [100, -24], [60, -35], [20, -39], [4, -24], [-16, -4], [-23.5, 15, 'ベルデ岬諸島'], [-29, 34], [-6.35, 36.8, 'スペインに帰る 1522年9月']] },
};
const vec = (lo, la, r = R * 1.012) => lonlat(lo, la, r);
Object.values(ROUTE).forEach(rt => {   // 大円にそって、点を細かく打つ
  const P = [], stops = []; let total = 0;
  rt.pts.forEach((p, i) => { if (i === 0) { P.push(vec(p[0], p[1])); stops.push({ at: 0, p }); return; } const a = vec(rt.pts[i - 1][0], rt.pts[i - 1][1]), b = vec(p[0], p[1]), ang = a.angleTo(b), n = Math.max(2, Math.ceil(ang / (1.2 * DEG)));
    for (let j = 1; j <= n; j++) { const q = a.clone().lerp(b, j / n).setLength(R * 1.012); P.push(q); } stops.push({ at: P.length - 1, p }); });
  rt.P = P; rt.stops = stops;
  rt.geo = new THREE.BufferGeometry().setFromPoints(P); rt.line = new THREE.Line(rt.geo, new THREE.LineBasicMaterial({ color: rt.col })); rt.geo.setDrawRange(0, 0); scene.add(rt.line);
  rt.ship = new THREE.Group(); const hull = new THREE.Mesh(new THREE.ConeGeometry(0.11, 0.42, 10), mat(rt.col)); hull.rotation.x = Math.PI / 2; const sail = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.3, 0.2), mat(0xffffff)); sail.position.y = 0.2; rt.ship.add(hull, sail); scene.add(rt.ship);
  rt.labels = stops.filter(s => s.p[2]).map(s => { const L = v.label(s.p[2], P[s.at].clone().setLength(R * (s.at > 0 && P[s.at].distanceTo(P[0]) < 0.2 ? 1.32 : 1.05)).toArray(), { sub: true }); L.show = false; L.at_ = s.at; return L; });
  rt.dots = stops.filter(s => s.p[2]).map(s => { const d = new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), new THREE.MeshBasicMaterial({ color: rt.col })); d.position.copy(P[s.at]); d.visible = false; d.userData.at = s.at; scene.add(d); return d; });
  rt.k = 0;
});
$('who').innerHTML = '<button data-k="col" class="on">コロンブス（1492）</button><button data-k="gam">バスコ・ダ・ガマ（1498）</button><button data-k="mag">マゼランの船隊（1519〜22）</button>';
let cur = 'col';
const up = new THREE.Vector3();
function place(rt, k) {
  rt.k = k; const f = k * (rt.P.length - 1), i = Math.min(rt.P.length - 2, Math.floor(f)), p = rt.P[i].clone().lerp(rt.P[i + 1], f - i).setLength(R * 1.012);
  rt.geo.setDrawRange(0, Math.max(0, Math.floor(f) + 1)); rt.ship.visible = k > 0 || rt === ROUTE[cur]; rt.ship.position.copy(p); up.copy(p).normalize(); rt.ship.up.copy(up); rt.ship.lookAt(rt.P[i + 1].clone().setLength(R * 1.012).add(rt.P[i + 1].clone().sub(rt.P[i]).multiplyScalar(4)));
  rt.labels.forEach(L => L.show = rt === ROUTE[cur] && L.at_ <= f + 0.5); rt.dots.forEach(d => d.visible = d.userData.at <= f + 0.5);
  return p;
}
function info() {
  const rt = ROUTE[cur], f = rt.k * (rt.P.length - 1); let now = rt.pts[0][2]; rt.stops.forEach(s => { if (s.p[2] && s.at <= f + 0.5) now = s.p[2]; });
  let km = 0; for (let i = 1; i < rt.P.length; i++) km += rt.P[i - 1].angleTo(rt.P[i]) * 6371;
  $('big').textContent = rt.name; $('sub').textContent = rt.years + '　' + rt.did;
  $('sW').textContent = rt.by + '（王室が支援）'; $('sN').textContent = now; $('sD').textContent = '約 ' + (Math.round(km * rt.k / 100) * 100).toLocaleString() + ' km（全体 約 ' + (Math.round(km / 1000) * 1000).toLocaleString() + ' km）';
  $('resNote').innerHTML = '<strong>15世紀の終わりから、ヨーロッパの国々は、アジアの香辛料などをもとめて、海の道をさがしはじめました（大航海時代）。</strong><br>' + rt.note + '<br>'
    + '当時、アジアの香辛料は、イスラム商人やイタリアの商人の手をへてヨーロッパに運ばれ、とても高い値段で売られていました。ポルトガルとスペインは、アジアと直接貿易する道と、キリスト教を広めることをめざして、航海を支援しました。<br>'
    + 'この動きは、やがて日本にもとどきます。1543年に鉄砲が、1549年にキリスト教が伝わりました。<br><span style="font-size:12.5px">※ 航路は、主な寄港地をむすんだ、およその線です。実際の船は、風や海流に合わせて進みました。きょりは、この線の長さをはかった、めやすの数字です。</span>';
  window.SHARE = rt.name + '（' + rt.years + '）の航路を、地球儀の上でたどる⛵\n大航海時代を3Dの動きで確かめる👇';
}
function follow(p) { v.goal.th = Math.atan2(p.x, p.z); v.goal.ph = Math.max(-0.9, Math.min(0.9, Math.asin(p.y / p.length()) * 0.7 + 0.15)); }
function play() { A.stop(); const rt = ROUTE[cur]; place(rt, 0); $('camRow').querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.v === 'follow'));
  A.run(Math.max(7, rt.P.length * 0.045), k => { const p = place(rt, k); follow(p); info(); }, { e: ease.lin, delay: 0.5, done: () => { const p = rt.P[rt.P.length - 1]; burst(v, p.toArray(), { n: 50, speed: 2.2, size: 0.12 }); } }); }
function pick(k) { A.stop(); cur = k; $('who').querySelectorAll('button').forEach(x => x.classList.toggle('on', x.dataset.k === k)); Object.entries(ROUTE).forEach(([key, rt]) => { if (key !== k) { rt.labels.forEach(L => L.show = false); if (!$('keep').checked) place(rt, 0), rt.ship.visible = false, rt.labels.forEach(L => L.show = false); } }); play(); }
$('who').addEventListener('click', e => { const b = e.target.closest('button'); if (b) pick(b.dataset.k); });
$('playBtn').addEventListener('click', play); $('keep').addEventListener('change', () => { if (!$('keep').checked) Object.entries(ROUTE).forEach(([key, rt]) => { if (key !== cur) { place(rt, 0); rt.ship.visible = false; rt.labels.forEach(L => L.show = false); } }); });
Object.values(ROUTE).forEach(rt => { place(rt, 0); rt.ship.visible = false; }); const p0 = place(ROUTE.col, 0); follow(p0); v.cam.th = v.goal.th; info(); A.wait(0.8, play);
