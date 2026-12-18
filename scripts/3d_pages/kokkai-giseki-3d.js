import { THREE, createView, mat } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI;
const v = createView($('view'), {
  views: { persp: { tgt: [0, 0.5, 2.5], dist: 30, th: 0, ph: 0.75 }, top: { tgt: [0, 0, 3], dist: 30, th: 0, ph: 1.45 }, low: { tgt: [0, 1, 3], dist: 26, th: 0.5, ph: 0.3 } },
  camRow: '#camRow', bg: 0xf1eee8, minDist: 8, maxDist: 70,
});
const { scene } = v;
const ground = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), mat(0xe6e0d4)); ground.rotation.x = -PI / 2; ground.receiveShadow = true; scene.add(ground);
// 定数は公職選挙法第4条
const HOUSE = { shu: ['衆議院', 465, '小選挙区 289＋比例代表 176', '任期4年（解散あり）'], san: ['参議院', 248, '選挙区 148＋比例代表 100', '任期6年（3年ごとに半数を改選）'] };
$('house').innerHTML = '<button data-k="shu" class="on">衆議院（465）</button><button data-k="san">参議院（248）</button>';
const seat = new THREE.InstancedMesh(new THREE.BoxGeometry(0.34, 0.3, 0.34), mat(0xffffff), 465); seat.castShadow = true; scene.add(seat);
const desk = new THREE.Mesh(new THREE.BoxGeometry(3, 0.8, 1), mat(0x7a5a3a)); desk.position.set(0, 0.4, -0.2); scene.add(desk); v.label('議長席', [0, 1.3, -0.2], { sub: true });
let cur = 'shu', order = [];
function layout() {   // 半円形にならべ、左はしから角度の順に番号をつける
  const N = HOUSE[cur][1], pos = []; let r = 3.2;
  const per = rr => Math.floor(PI * rr / 0.46);
  let rows = []; let tot = 0; while (tot < N) { rows.push(r); tot += per(r); r += 0.62; }
  let left = N; rows.forEach((rr, i) => { const n = i === rows.length - 1 ? left : Math.min(left, Math.round(per(rr) * N / tot)); left -= n; for (let k = 0; k < n; k++) { const a = PI * (k + 0.5) / n; pos.push({ x: -rr * Math.cos(a), z: rr * Math.sin(a) + 0.8, a, y: 0.15 + i * 0.09 }); } });
  pos.sort((p, q) => p.a - q.a || p.z - q.z); order = pos;
  const M = new THREE.Matrix4(); pos.forEach((p, i) => { M.makeTranslation(p.x, p.y, p.z); seat.setMatrixAt(i, M); }); seat.count = N; seat.instanceMatrix.needsUpdate = true;
  $('yes').max = N;
}
const C = new THREE.Color();
function draw() {
  const [name, N, how, term] = HOUSE[cur], yes = Math.min(N, +$('yes').value), half = Math.floor(N / 2) + 1, two = Math.ceil(N * 2 / 3), q = Math.ceil(N / 3);
  for (let i = 0; i < N; i++) seat.setColorAt(i, C.setHex(i < yes ? 0x3f9d5a : 0xc9c4b8)); seat.instanceColor.needsUpdate = true;
  $('yesL').textContent = yes + ' 人（' + (yes / N * 100).toFixed(1) + '%）';
  const st = yes >= two ? '3分の2以上' : yes >= half ? '過半数' : yes * 2 === N ? 'ちょうど半分（可否同数）' : '過半数にとどかない';
  $('big').textContent = yes + ' / ' + N; $('sub').textContent = name + 'で全員が出席し、' + yes + '人が賛成 → ' + st;
  $('sH').textContent = half + ' 人以上'; $('sT').textContent = two + ' 人以上'; $('sQ').textContent = q + ' 人以上';
  let t;
  if (yes >= two) t = '総議員の<b>3分の2以上</b>の賛成があります。' + (cur === 'shu' ? '衆議院で可決し参議院で否決された法律案を、もう一度可決して法律にできます（憲法第59条。出席議員の3分の2以上）。' : '') + '両方の議院でそれぞれ総議員の3分の2以上が賛成すれば、<b>憲法改正の発議</b>ができます（憲法第96条。そのあと国民投票で過半数の賛成が必要）。';
  else if (yes >= half) t = '<b>過半数</b>の賛成があるので、法律案や予算は可決されます（憲法第56条。出席議員の過半数）。3分の2（' + two + '人）には、あと' + (two - yes) + '人たりません。';
  else if (yes * 2 === N) t = '賛成と反対が同じ数のときは、<b>議長が決めます</b>（憲法第56条）。';
  else t = '賛成が過半数（' + half + '人）にとどかないので、否決されます。あと' + (half - yes) + '人の賛成が必要です。';
  $('resNote').innerHTML = '<strong>' + name + 'の定数は' + N + '人（' + how + '）。' + term + '。</strong><br>' + t + '<br>会議を開くには、総議員の<b>3分の1以上</b>（' + q + '人以上）の出席が必要です（定足数）。<br><b>衆議院の優越</b>：法律案の議決、予算の議決、条約の承認、内閣総理大臣の指名では、両院の議決がちがったとき、衆議院の議決が優先されます。衆議院は任期が短く解散もあるため、国民の意見をより反映しやすいと考えられているからです。<br><span style="font-size:12.5px">※ 席のならびは模型です。実さいの議場の席の数やならび方、政党ごとの席は表していません。</span>';
  window.SHARE = name + '（定数' + N + '）の過半数は' + half + '人、3分の2は' + two + '人🏛️\n議席を3Dでならべて、多数決のしくみを見る👇';
}
$('house').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; cur = b.dataset.k; $('house').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); layout(); $('yes').value = Math.floor(HOUSE[cur][1] / 2) + 1; draw(); });
$('yes').addEventListener('input', draw);
$('pres').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const N = HOUSE[cur][1]; $('yes').value = { half: Math.floor(N / 2) + 1, two: Math.ceil(N * 2 / 3), q: Math.ceil(N / 3), all: N }[b.dataset.k]; draw(); });
layout(); $('yes').value = 233; draw();
