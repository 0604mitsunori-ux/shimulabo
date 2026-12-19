import { THREE, createView, mat } from '../../assets/three/sim3d.js';
import { animator, ease, lerp, line, burst, sprite } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI, NOW = new Date().getFullYear();
const v = createView($('view'), {
  views: { persp: { tgt: [0, 1.2, 0], dist: 30, th: 0.2, ph: 0.45 }, top: { tgt: [0, 0, 0], dist: 30, th: 0, ph: 1.3 }, walk: { tgt: [0, 1.5, 0], dist: 13, th: 0.5, ph: 0.3 } },
  camRow: '#camRow', bg: 0xeef1f3, minDist: 6, maxDist: 70,
});
const { scene } = v, A = animator(v);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(90, 60), mat(0xdfe6d8)); floor.rotation.x = -PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
// 時代の区切りは、教科書でよく使われるめやす（説によってちがう）
const ERA = [['縄文', -11000, -400, 0x8a6d3b], ['弥生', -400, 250, 0xb38b4d], ['古墳', 250, 592, 0x9a9a6a], ['飛鳥', 592, 710, 0xd45c9c], ['奈良', 710, 794, 0xe2574c], ['平安', 794, 1185, 0x7b61c9], ['鎌倉', 1185, 1333, 0x3f8fd8], ['室町', 1336, 1573, 0x3f9d5a], ['安土桃山', 1573, 1603, 0xf5c84c], ['江戸', 1603, 1868, 0x2c6b86], ['明治', 1868, 1912, 0xf0a23c], ['大正', 1912, 1926, 0x5aa9a3], ['昭和', 1926, 1989, 0xd6352b], ['平成', 1989, 2019, 0x6b7280], ['令和', 2019, NOW, 0xd45c9c]];
const SC = { ad: ['西暦1年から', 1, NOW], all: ['縄文時代から', -11000, NOW], mod: ['江戸時代から', 1600, NOW] }, LEN = 24;
$('scale').innerHTML = Object.entries(SC).map(([k, s], i) => '<button data-k="' + k + '"' + (i ? '' : ' class="on"') + '>' + s[0] + '</button>').join('');
$('era').innerHTML = ERA.map((e, i) => '<button data-i="' + i + '"' + (i === 9 ? ' class="on"' : '') + '>' + e[0] + '</button>').join('');
let r0 = 1, r1 = NOW, cur = 9, yr = NOW;
const X = y => -LEN / 2 + (y - r0) / (r1 - r0) * LEN;
const road = new THREE.Mesh(new THREE.BoxGeometry(LEN + 1.2, 0.12, 2.6), mat(0xffffff)); road.position.y = 0.06; road.receiveShadow = true; scene.add(road);
const blocks = ERA.map(([name, s, e, col], i) => { const m = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1.9), mat(col)); m.castShadow = true; scene.add(m); const t = sprite(name, { size: 0.75, color: '#fff', bg: '#' + col.toString(16).padStart(6, '0') }); scene.add(t); return { m, t, s, e, name, lift: 0 }; });
const ticks = new THREE.Group(); scene.add(ticks);
// 歩く人
const man = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.2, 0.5, 4, 10), mat(0x22262b)); b.position.y = 0.55; const h = new THREE.Mesh(new THREE.SphereGeometry(0.2, 14, 10), mat(0xf2c9a0)); h.position.y = 1.15; man.add(b, h); man.position.z = 1.9; scene.add(man); }
const lblY = v.label('', [0, 0, 0], { accent: true });
const fy = y => y <= 0 ? '紀元前' + Math.max(1, -Math.round(y)).toLocaleString() + '年' : '西暦' + Math.round(y) + '年';
function mkTicks() { while (ticks.children.length) ticks.remove(ticks.children[0]); const span = r1 - r0, st = span > 5000 ? 2000 : span > 1200 ? 200 : 50;
  for (let y = Math.ceil(r0 / st) * st; y <= r1; y += st) { ticks.add(line([[X(y), 0.13, 1.0], [X(y), 0.13, 1.3]], 0x22262b)); const s = sprite(y <= 0 ? '前' + (y === 0 ? 1 : -y) : String(y), { size: 0.42 }); s.position.set(X(y), 0.25, 2.9); ticks.add(s); } }
function layout() {
  blocks.forEach((b, i) => { const cs = Math.max(b.s, r0), ce = Math.min(b.e, r1), w = Math.max(0, X(ce) - X(cs)), on = ce > cs && w > 0.01, h = 0.7 + (i === cur ? 1.3 : 0) * 1 + b.lift;
    b.m.visible = on; b.t.visible = on && w > 0.55; if (!on) return; b.m.scale.set(Math.max(0.01, w - 0.03), h, 1); b.m.position.set((X(cs) + X(ce)) / 2, 0.12 + h / 2, 0); b.t.position.set((X(cs) + X(ce)) / 2, 0.12 + h + 0.6 + (i % 2) * 0.75, 0);
    b.m.material.emissive.setHex(i === cur ? 0x333333 : 0); });
  const xx = Math.max(-LEN / 2, Math.min(LEN / 2, X(yr))); man.position.x = xx; lblY.set(fy(yr)); lblY.at(xx, 2.2, 1.9);
}
function info() {
  const [name, s, e] = ERA[cur], len = e - s, edo = 265, all = NOW + 11000;
  $('big').textContent = name + '時代'; $('sub').textContent = (s === -11000 ? '約1万3000年前' : fy(s) + 'ごろ') + ' 〜 ' + (e === NOW ? 'いま' : fy(e) + 'ごろ');
  $('sL').textContent = (len >= 1000 ? '約' + len.toLocaleString() + '年' : '約' + len + '年'); $('sC').textContent = cur === 9 ? '（江戸時代を 1 とする）' : '江戸時代（約265年）の 約' + (len / edo >= 10 ? Math.round(len / edo) : Math.round(len / edo * 10) / 10) + ' 倍'; $('sP').textContent = '約' + (len / all * 100 >= 1 ? Math.round(len / all * 100) : (len / all * 100).toFixed(1)) + ' %';
  $('resNote').innerHTML = '<strong>年表の上では、時代の長さがまったくちがいます。' + name + '時代は約' + len.toLocaleString() + '年間です。</strong><br>'
    + '「西暦1年から」で見ると、平安時代（約390年）と江戸時代（約265年）が長く、安土桃山時代（約30年）や大正時代（約15年）は短いことが分かります。<br>'
    + '「縄文時代から」に切りかえると、<b>縄文時代が1万年以上</b>もつづき、弥生時代よりあとの約2400年間は、右はしの短いはんいにおさまってしまいます。<br>'
    + '「時代を旅する」をおすと、人が年表の上を歩きます。歩く速さは同じなので、長い時代ほど通りぬけるのに時間がかかります。<br><span style="font-size:12.5px">※ 時代の始まりと終わりの年は、教科書でよく使われるめやすです。区切り方には、いくつかの説があります（例：鎌倉時代の始まり、室町時代の終わり、弥生時代の始まり）。1333〜1336年は建武の新政です。縄文時代の始まりは、約1万3000年前として計算しています。</span>';
  window.SHARE = name + '時代は約' + len.toLocaleString() + '年。縄文時代は1万年以上つづいた📜\n日本の時代の長さを3Dの年表でくらべる👇';
}
function setScale(k) { A.stop(); const [, a, b] = SC[k], f0 = r0, f1 = r1; $('scale').querySelectorAll('button').forEach(x => x.classList.toggle('on', x.dataset.k === k));
  A.run(1.4, kk => { r0 = lerp(f0, a, kk); r1 = lerp(f1, b, kk); layout(); }, { e: ease.io, done: () => { mkTicks(); layout(); } }); while (ticks.children.length) ticks.remove(ticks.children[0]); }
function pick(i, jump) { cur = i; $('era').querySelectorAll('button').forEach(x => x.classList.toggle('on', +x.dataset.i === i)); if (jump) yr = Math.max(r0, (ERA[i][1] + ERA[i][2]) / 2); const b = blocks[i]; A.run(0.5, k => { b.lift = Math.sin(k * PI) * 0.8; layout(); }, { e: ease.out }); layout(); info(); }
function play() { A.stop(); blocks.forEach(b => b.lift = 0); const from = r0, to = r1; v.setView('walk');
  A.run(13, k => { yr = lerp(from, to, k); const i = ERA.findIndex(e => yr >= e[1] && yr < e[2]); if (i >= 0 && i !== cur) pick(i, false); layout(); v.goal.tgt.x = man.position.x; }, { e: ease.lin, delay: 0.3, done: () => { burst(v, [man.position.x, 1.5, 1.9], { n: 50 }); v.setView('persp'); } }); }
$('scale').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setScale(b.dataset.k); });
$('era').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; A.stop(); const i = +b.dataset.i; if (ERA[i][2] <= r0 + 1) { setScale('all'); } pick(i, true); });
$('playBtn').addEventListener('click', play);
mkTicks(); layout(); info();
blocks.forEach((b, i) => { const sy = b.m.scale.y; b.m.scale.y = 0.01; A.run(0.6, k => { b.m.scale.y = Math.max(0.01, sy * k); b.m.position.y = 0.12 + b.m.scale.y / 2; }, { e: ease.back, delay: 0.2 + i * 0.07 }); });
