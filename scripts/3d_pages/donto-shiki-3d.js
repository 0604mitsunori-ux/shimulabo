import { THREE, createView, mat } from '../../assets/three/sim3d.js';
import { animator, ease, burst, sprite, popS } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI;
const v = createView($('view'), {
  views: { persp: { tgt: [1.5, 2, 0], dist: 25, th: 0.45, ph: 0.55 }, top: { tgt: [0.5, 0, 0], dist: 30, th: 0, ph: 1.4 }, front: { tgt: [0.5, 2.5, 0], dist: 28, th: 0, ph: 0.2 } },
  camRow: '#camRow', bg: 0xf1f0ec, minDist: 8, maxDist: 70,
});
const { scene } = v, A = animator(v);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(70, 70), mat(0xe9e5dc)); floor.rotation.x = -PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
const PARTY = [['A党', 0xe2574c, 'a'], ['B党', 0x3f8fd8, 'b'], ['C党', 0x3f9d5a, 'c'], ['D党', 0xf0a23c, 'd']], HEX = c => '#' + c.toString(16).padStart(6, '0');
const G = new THREE.Group(); scene.add(G);
const ZP = i => (i - 1.5) * 2.3, XD = d => -5 + (d - 1) * 1.9, HMAX = 6;
let cells = [], order = [], seats = 6, votes = [];
function build(animate) {
  A.stop(); while (G.children.length) G.remove(G.children[0]);
  seats = +$('seats').value; votes = PARTY.map(p => +$(p[2]).value); const mx = Math.max(...votes), ND = seats;
  cells = [];
  PARTY.forEach((p, i) => {
    const plate = new THREE.Mesh(new THREE.BoxGeometry(ND * 1.9 + 6.6, 0.12, 2.0), mat(0xffffff)); plate.position.set(XD(1) + (ND - 1) * 0.95 - 1.2, 0.06, ZP(i)); plate.receiveShadow = true; G.add(plate);
    const nm = sprite(p[0] + ' ' + votes[i] + '万票', { size: 0.62, color: '#fff', bg: HEX(p[1]) }); nm.position.set(XD(1) - 3.6, 0.7, ZP(i)); G.add(nm);
    for (let d = 1; d <= ND; d++) { const q = votes[i] / d, h = q / mx * HMAX, m = new THREE.Mesh(new THREE.BoxGeometry(1.3, 1, 1.3), new THREE.MeshStandardMaterial({ color: p[1], transparent: true, opacity: 0.35, roughness: 0.7 })); m.castShadow = true; m.position.set(XD(d), 0.12 + h / 2, ZP(i)); m.scale.y = h; G.add(m);
      const t = sprite(String(Math.round(q * 10) / 10), { size: 0.42, bg: 'rgba(255,255,255,.9)' }); t.position.set(XD(d), 0.12 + h + 0.4, ZP(i)); G.add(t);
      cells.push({ i, d, q, h, m, t, rank: 0 }); }
  });
  for (let d = 1; d <= ND; d++) { const s = sprite('÷' + d, { size: 0.6 }); s.position.set(XD(d), 0.4, ZP(-1) + 0.4); G.add(s); }
  order = cells.slice().sort((x, y) => y.q - x.q || votes[y.i] - votes[x.i] || x.i - y.i).slice(0, seats); order.forEach((c, k) => c.rank = k + 1);
  if (animate) { cells.forEach(c => { c.m.scale.y = 0.001; c.t.visible = false; A.run(0.6, k => { c.m.scale.y = Math.max(0.001, c.h * k); c.m.position.y = 0.12 + c.m.scale.y / 2; }, { e: ease.back, delay: 0.1 + c.d * 0.18 + c.i * 0.05, done: () => popS(A, c.t, 0.25) }); });
    const t0 = 0.4 + ND * 0.18 + 0.9; order.forEach((c, k) => A.wait(t0 + k * 0.7, () => win(c, true))); A.wait(t0 + seats * 0.7 + 0.2, () => { info(seats); burst(v, [0, 4, 0], { n: 70 }); }); info(0); }
  else { order.forEach(c => win(c, false)); info(seats); }
}
const got = [0, 0, 0, 0];
function win(c, animate) {
  if (c.rank === 1) got.fill(0); const n = got[c.i]++;
  c.m.material.opacity = 1; const r = sprite(String(c.rank), { size: 0.62, color: '#fff', bg: '#22262b' }); r.position.set(XD(c.d), 0.12 + c.h + 1.05, ZP(c.i)); G.add(r);
  const chair = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.5, 0.5), mat(PARTY[c.i][1])); chair.castShadow = true; G.add(chair); const to = new THREE.Vector3(XD(seats) + 1.9 + (n % 4) * 0.62, 0.37 + Math.floor(n / 4) * 0.56, ZP(c.i)), from = new THREE.Vector3(XD(c.d), 0.12 + c.h, ZP(c.i));
  if (!animate) { chair.position.copy(to); return; }
  popS(A, r, 0.3); A.run(0.35, k => c.m.scale.x = c.m.scale.z = 1 + Math.sin(k * PI) * 0.35);
  A.run(0.6, k => { chair.position.lerpVectors(from, to, k); chair.position.y += Math.sin(k * PI) * 2.5; chair.rotation.y = k * PI * 2; }, { e: ease.io, done: () => info(c.rank) });
}
function info(shown) {
  const res = [0, 0, 0, 0]; order.slice(0, shown).forEach(c => res[c.i]++); const fin = [0, 0, 0, 0]; order.forEach(c => fin[c.i]++); const tot = votes.reduce((s, x) => s + x, 0), last = order[order.length - 1], next = cells.filter(c => !c.rank).sort((x, y) => y.q - x.q)[0];
  PARTY.forEach((p, i) => { $(p[2] + 'L').textContent = votes[i] + ' 万票'; }); $('seatsL').textContent = seats + ' 議席';
  $('big').textContent = PARTY.map((p, i) => p[0].replace('党', '') + ' ' + res[i]).join('・'); $('sub').textContent = shown < seats ? '商の大きい順に、議席を配っています（' + shown + ' / ' + seats + '）' : '定数 ' + seats + ' 議席を、ドント式で配った結果';
  $('sL').textContent = PARTY[last.i][0] + ' ÷' + last.d + ' ＝ ' + Math.round(last.q * 10) / 10; $('sX').textContent = next ? PARTY[next.i][0] + ' ÷' + next.d + ' ＝ ' + Math.round(next.q * 10) / 10 + '（あと ' + Math.round((last.q - next.q) * next.d * 10) / 10 + ' 万票）' : '−';
  $('sV').textContent = PARTY.map((p, i) => p[0].replace('党', '') + ' ' + Math.round(votes[i] / tot * 100) + '%→' + Math.round(fin[i] / seats * 100) + '%').join('　');
  $('resNote').innerHTML = '<strong>ドント式：各政党の得票数を 1、2、3…の整数でわり、その答え（商）の大きい順に、定数の数だけ議席を配ります。</strong><br>'
    + '大きい順：' + order.map(c => PARTY[c.i][0] + '÷' + c.d + '＝' + Math.round(c.q * 10) / 10).join(' ＞ ') + '<br>'
    + '結果：' + PARTY.map((p, i) => p[0] + ' ' + fin[i] + '議席').join('、') + '。' + seats + '番目（最後）の議席は ' + PARTY[last.i][0] + ' が得ました。'
    + (next ? '次点は ' + PARTY[next.i][0] + '（÷' + next.d + '）で、あと約 ' + Math.round((last.q - next.q) * next.d * 10) / 10 + ' 万票多ければ、議席が入れかわっていました。' : '') + '<br>'
    + '日本では、衆議院と参議院の<b>比例代表選挙</b>で、ドント式が使われています。得票の割合と議席の割合が近くなり、少数の意見も反映されやすいのが、比例代表制の特色です。<br><span style="font-size:12.5px">※ 政党の名前と得票数は、説明のための例です。商が同じになったときは、ここでは得票数の多い政党を先にしています（実際の選挙では、くじで決めます）。</span>';
  window.SHARE = 'ドント式で' + seats + '議席を配ると、' + PARTY.map((p, i) => p[0] + fin[i]).join('・') + '🗳️\n比例代表の議席の決め方を3Dの動きで確かめる👇';
}
[...PARTY.map(p => p[2]), 'seats'].forEach(id => $(id).addEventListener('input', () => build(false)));
$('playBtn').addEventListener('click', () => build(true));
build(true);
