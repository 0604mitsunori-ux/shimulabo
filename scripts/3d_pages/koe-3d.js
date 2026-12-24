import { THREE, createView } from '../../assets/three/sim3d.js';
import { animator, ease, clamp, lerp } from '../../assets/three/anim3d.js';
import { stage, merge, T, M, VC, bx, ball, canvas, tex, textSprite } from '../../assets/three/people3d.js';
import { classroom, seated, teacherFig, rows } from '../../assets/three/class3d.js';
const $ = id => document.getElementById(id), PI = Math.PI, Q = new URLSearchParams(location.search);

/*CORE*/
// 声の大きさ：口から1mでの値（dB）。ISO 9921-1:1996 の表1。3つ目は「とても大きい声・さけぶ声は聞き取りにくくなる」分として引く値（同規格の注4）
const VOICE = { normal: ['ふつうの声', 60, 0], raised: ['少し張った声', 66, 0], loud: ['大きい声', 72, 0], very: ['とても大きい声', 78, 1], shout: ['さけぶ声', 84, 3] };
// 教室のまわりの音（dB）：Shield & Dockrell (2004) ロンドンの小学校の実測。listen は「1人が話しているとき」のいちばん静かなあたりの音（LA90）、ほかは平均（LAeq）
const STATE = { listen: ['みんなが静かに聞いている', 45.8], read: ['静かに読書・テスト', 56.3], solo: ['1人ずつ作業', 64.7], group: ['班で話し合い', 72.9], move: ['班の活動と立ち歩き', 76.8] };
const NK = 35, VOL = 8 * 8 * 3, RT = 0.6, ABS = 0.161 * VOL / RT, KR = 16 * Math.PI / (2 * ABS);     // 残響時間0.6秒の教室。口の前の向きへは、全方向の平均の2倍の音が出るとする
const db = x => 10 * Math.log10(x), pw = d => Math.pow(10, d / 10);
const fall = r => db(1 / (r * r) + KR * Math.exp(-0.04 * r / RT));                                     // 1mの直接の声を0dBとして、直接とどく声＋はね返った声
const noiseOf = m => db(pw(STATE.listen[1]) + m * (pw(STATE.group[1]) - pw(STATE.listen[1])) / NK);    // m人が話しているときのまわりの音
const talkers = d => clampN(Math.round((pw(d) - pw(STATE.listen[1])) * NK / (pw(STATE.group[1]) - pw(STATE.listen[1]))), 0, NK);
const clampN = (x, a, b) => Math.max(a, Math.min(b, x));
const snrAt = (r, vk, n) => VOICE[vk][1] + fall(r) - VOICE[vk][2] - n;
const BAND = [[15, '#2f7fb5', '+15dB以上（聞き取りやすい）', 'よく聞き取れる'], [10, '#8cc8de', '+10〜15dB', 'だいたい聞き取れる'], [0, '#f0a24c', '0〜+10dB（聞き取りにくい）', '聞き取りにくい'], [-99, '#c8432f', 'マイナス（まわりの音にうもれる）', 'まわりの音にうもれる']];
const bandOf = s => BAND.find(b => s >= b[0]);
/*END*/

// ---------------------------------------------------------------- 舞台
const S = { mode: 'koe', voice: 'raised', state: 'listen', pos: 'front', look: 'water', talk: NK, dist: 30, sel: 0 };
const NR = $('view').clientWidth < 480 ? 0.9 : 1, VW = { persp: { tgt: [0, 0.75, 0.2], dist: 13.6 * NR, th: 0.72, ph: 0.46 }, top: { tgt: [0, 0, 0], dist: 15.4 * NR, th: 0, ph: 1.45 }, front: { tgt: [0, 0.7, 0.4], dist: 14.4 * NR, th: PI - 0.35, ph: 0.42 }, mic: { tgt: [0.62, 1.12, -3.1], dist: 5.9, th: 0.1, ph: 0.2 } };
const v = createView($('view'), { views: VW, camRow: '#camRow', bg: 0xe9ebe8, minDist: 2.4, maxDist: 34, near: 0.05, far: 200 });
const { scene, camera } = v, A = animator(v); stage(v, { size: 8, sun: [-0.72, 0.66, -0.2], power: 2.9, hemi: 0.35, exposure: 1.1 });
const R = classroom(v), seats = rows(NK), K = seated(scene, seats, { Havg: 1.34 }), Te = teacherFig(scene);
{ // 黒板
  const g = R.boardCv.getContext('2d'), w = R.boardCv.width, h = R.boardCv.height, F = '"UD Digi Kyokasho N-R","UD デジタル 教科書体 N-R","Klee One","YuKyokasho","Hiragino Maru Gothic ProN","Meiryo",sans-serif';
  g.fillStyle = '#22503f'; g.fillRect(0, 0, w, h); for (let i = 0; i < 40; i++) { g.strokeStyle = `rgba(235,245,235,${0.01 + (i % 5) * 0.003})`; g.lineWidth = 30; g.beginPath(); g.moveTo((i * 137) % w, (i * 91) % h); g.lineTo((i * 137) % w + 260, (i * 91) % h + 30); g.stroke(); }
  g.font = '600 104px ' + F; g.fillStyle = '#f5f5ee'; g.fillText('めあて', 90, 165); g.strokeStyle = '#ffe15a'; g.lineWidth = 7; g.strokeRect(66, 62, 350, 134); g.fillText('とどく声で 話そう', 470, 165); g.font = '600 88px ' + F; g.fillText('・声の大きさ', 110, 350); g.fillText('・きょり', 110, 480); g.fillStyle = '#ffe15a'; g.fillText('・まわりの音', 110, 610); R.boardTex.needsUpdate = true;
}
const head = seats.map((_, i) => K.head(i)), AX = (8 - 7 * 0.65) / 8 / 2 + 0.325;                   // AX: まん中の列のとなりの通路
const POS = { front: ['前（黒板の前）', AX, -2.95], mid: ['教室のまん中', AX, 0.3], back: ['教室の後ろ', AX, 3.3] };
const MP = { x: 2.15, z: -2.95 };                                                                    // マイクの場面で先生が立つ所（窓のほうを向く）
const tp = { x: AX, z: -2.95, ry: PI }, mouth = () => [tp.x - Math.sin(tp.ry) * 0.1, Te.mouth, tp.z - Math.cos(tp.ry) * 0.1];

// ---------------------------------------------------------------- まわりの音の水面と、声の玉
const Y = d => Math.max(0.02, (d - 40) * 0.05);                                                       // 40dB を床、1dB を5cmの高さにする
const wat = new THREE.Group(); scene.add(wat);
const wcol = 0x6d78a8, wbox = new THREE.Mesh(bx(7.96, 1, 7.96), [0, 1, 2, 3, 4, 5].map(i => i === 2 || i === 3 ? new THREE.MeshBasicMaterial({ visible: false }) : new THREE.MeshBasicMaterial({ color: wcol, transparent: true, opacity: 0.26, depthWrite: false }))); wat.add(wbox); wbox.renderOrder = 2;
const U = { time: { value: 0 }, m: { value: new THREE.Vector3() }, lv: { value: 66 }, no: { value: 46 }, k: { value: KR }, base: { value: 1 }, wave: { value: 1 }, col: { value: new THREE.Color(wcol) }, rough: { value: 0 } };
const surf = new THREE.Mesh(new THREE.PlaneGeometry(7.96, 7.96, 1, 1), new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, side: THREE.DoubleSide,
  vertexShader: 'varying vec3 p;void main(){vec4 w=modelMatrix*vec4(position,1.);p=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',
  fragmentShader: `varying vec3 p;uniform float time,lv,no,k,base,wave,rough;uniform vec3 m,col;
  void main(){float r=max(.3,distance(p,m)),l=lv+10./log(10.)*log(1./(r*r)+k*exp(-r/15.)),s=l-no;
   float w=pow(.5+.5*sin(r*7.5-time*7.),5.)*wave*clamp((s+1.)/15.,0.,1.);
   float n=sin(p.x*9.+time*3.1)*sin(p.z*8.-time*2.7)+sin(p.x*4.3-time*2.)*sin(p.z*5.1+time*2.4);
   vec3 c=mix(col*(1.+.16*n*rough),vec3(1.,.93,.55),w);float a=base*(.42+.07*n*rough);gl_FragColor=vec4(c,max(a,w*.85));
   #include <colorspace_fragment>
  }` })); surf.rotation.x = -PI / 2; surf.renderOrder = 3; scene.add(surf);
const lNoise = v.label('', [0, 0, 0]);
const balls = new THREE.InstancedMesh(ball(0.105, 22, 16), new THREE.MeshStandardMaterial({ roughness: 0.35, envMapIntensity: 0.9, emissive: 0xffffff, emissiveIntensity: 0 }), NK), poles = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.011, 0.011, 1, 8), M(0x5b6470), NK);
for (const o of [balls, poles]) { o.frustumCulled = false; o.castShadow = o === balls; scene.add(o); } balls.renderOrder = 4;
const by = seats.map(() => 0.1), bc = seats.map(() => new THREE.Color(BAND[0][1])), bg = seats.map(() => new THREE.Color(BAND[0][1]));
const pick0 = v.label('', [0, 0, 0], { accent: true });
const ring = new THREE.Mesh(new THREE.TorusGeometry(0.14, 0.018, 10, 36), M(0xe0442e, { emissive: 0x7a1a0c, emissiveIntensity: 0.4 })); scene.add(ring);
// 話している子のふきだし
const bub = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.34, 0.27), new THREE.MeshBasicMaterial({ map: tex(canvas(160, 128, g => { g.fillStyle = '#fff'; g.strokeStyle = '#6a7079'; g.lineWidth = 6; g.beginPath(); g.roundRect(6, 6, 148, 90, 34); g.fill(); g.stroke(); g.beginPath(); g.moveTo(58, 93); g.lineTo(66, 122); g.lineTo(88, 93); g.fill(); g.stroke(); g.fillStyle = '#fff'; g.fillRect(58, 84, 32, 10); g.fillStyle = '#e07b39'; for (const x of [46, 80, 114]) { g.beginPath(); g.arc(x, 51, 10, 0, 7); g.fill(); } })), transparent: true, depthWrite: false, toneMapped: false }), NK); bub.frustumCulled = false; bub.renderOrder = 5; scene.add(bub);
const order = seats.map((_, i) => i).sort((a, b) => ((a * 17) % 35) - ((b * 17) % 35)), rank = []; order.forEach((s, r) => rank[s] = r); const bk = seats.map(() => 0);   // 静かになっていく順
// 先生の口
const mo = new THREE.Mesh(ball(0.014, 14, 10), M(0x7a2b2b)); mo.position.set(0, 0.098, -0.091); Te.head.add(mo);
// マイク（床に立てる）と、2本の柱
const mic = new THREE.Group(); scene.add(mic);
mic.add(new THREE.Mesh(merge([[new THREE.CylinderGeometry(0.13, 0.14, 0.025, 28), 0x2d3238, T(0, 0.013, 0)], [new THREE.CylinderGeometry(0.011, 0.011, 1.44, 10), 0x8b9299, T(0, 0.73, 0)], [new THREE.CylinderGeometry(0.02, 0.016, 0.13, 14), 0x2d3238, T(0, 1.45, 0.05, PI / 2 - 0.25)], [ball(0.033, 18, 14), 0x4b525a, T(0, 1.488, -0.02)]]), VC({ metalness: 0.4, roughness: 0.4 }))); mic.children[0].castShadow = true;
const barM = c => new THREE.MeshStandardMaterial({ color: c, roughness: 0.45, envMapIntensity: 0.8 }), barV = new THREE.Mesh(bx(0.2, 1, 0.2), barM(BAND[0][1])), barN = new THREE.Mesh(bx(0.2, 1, 0.2), barM(wcol)); for (const b of [barV, barN]) { b.castShadow = true; scene.add(b); }
const tV = textSprite('声', { h: 0.2, bg: 'rgba(255,255,255,.95)' }), tN = textSprite('音', { h: 0.2, bg: 'rgba(255,255,255,.95)' }); scene.add(tV, tN);
const dl = new THREE.Mesh(bx(0.012, 0.012, 1), new THREE.MeshBasicMaterial({ color: 0xe0442e })), tD = textSprite('30cm', { h: 0.17, color: '#c23a24' }); scene.add(dl, tD);

// ---------------------------------------------------------------- 計算して、ぬる
let info = [], N0 = 45.8, wn = 45.8, talkN = 0, busy = false;
const micL = () => VOICE[S.voice][1] + fall(S.dist / 100);
function compute() {
  N0 = S.mode === 'matsu' ? noiseOf(S.talk) : STATE[S.state][1]; talkN = S.mode === 'matsu' ? S.talk : talkers(N0); const m = mouth();
  info = head.map(h => { const r = Math.max(0.4, Math.hypot(h.x - m[0], h.y - m[1], h.z - m[2])), lv = VOICE[S.voice][1] + fall(r), eff = lv - VOICE[S.voice][2]; return { r, lv, eff, snr: eff - N0 }; });
}
const pm = x => { const q = Math.round(x); return (q < 0 ? '−' : q > 0 ? '+' : '±') + Math.abs(q); }, rd = x => Math.round(x) + 'dB', cm = x => x < 100 ? x + 'cm' : (x / 100).toFixed(1) + 'm';
const stat = (i, k, val) => { const e = $(['s1', 's2', 's3'][i]); e.textContent = val; e.previousElementSibling.textContent = k; };
const place = i => { const s = seats[i], a = ['いちばん前', '前から2番目', 'まん中の段', '後ろから2番目', 'いちばん後ろ'][s.row - 1]; return a + (s.row === 3 ? '' : '') + 'の席'; };
function refresh() {
  compute(); const M0 = S.mode === 'mic', q = info[S.sel], good = info.filter(p => p.snr >= 15).length, ok10 = info.filter(p => p.snr >= 10).length;
  info.forEach((p, i) => { const c = bandOf(p.snr)[1]; bg[i].set(c); K.top(i, M0 ? null : c); });
  let lab, big, unit = 'dB', sub, note, share; const vn = VOICE[S.voice][0], pen = VOICE[S.voice][2];
  if (S.mode === 'koe') {
    lab = place(S.sel) + 'にとどく声は、まわりの音より'; big = pm(q.snr); sub = bandOf(q.snr)[3] + '（' + vn + '・先生から' + q.r.toFixed(1) + 'm）';
    stat(0, 'この席にとどく声', rd(q.lv)); stat(1, 'まわりの音', rd(N0)); stat(2, '+15dB以上の席', good + ' / ' + NK + '席');
    const far = info.reduce((a, p) => p.r > a.r ? p : a), near = info.reduce((a, p) => p.r < a.r ? p : a);
    note = '<strong>' + (good === NK ? 'どの席にも、よく聞き取れるめやす（+15dB）で声がとどいています。' : good ? '+15dB以上でとどくのは、' + NK + '席のうち' + good + '席です。' : ok10 ? '+15dB以上の席は0。+10dB以上なら' + ok10 + '席です。' : 'どの席にも、+10dBのゆとりをもって声がとどいていません。') + '</strong><br>いちばん近い席（' + near.r.toFixed(1) + 'm）は' + rd(near.lv) + '、いちばん遠い席（' + far.r.toFixed(1) + 'm）は' + rd(far.lv) + '。教室では声がかべや天井ではね返るので、きょりの差は' + Math.round(near.lv - far.lv) + 'dBほどです。<b>それより、まわりの音が' + rd(STATE.listen[1]) + 'から' + rd(STATE.group[1]) + 'へ変わる差（' + Math.round(STATE.group[1] - STATE.listen[1]) + 'dB）のほうが、ずっと大きい</b>ことが分かります。' + (pen ? '<br>※ ' + vn + 'は、ふつうの声より言葉が聞き取りにくくなるので、' + pen + 'dB引いて計算しています。' : '');
    share = vn + 'は、いちばん後ろの席で、まわりの音より' + pm(far.snr) + 'dB。まわりの音は「' + STATE[S.state][0] + '」のとき🗣️';
  } else if (S.mode === 'matsu') {
    const r = q.r, now = snrAt(r, 'raised', N0), sh = snrAt(r, 'shout', N0), quiet = snrAt(r, 'raised', noiseOf(0));
    lab = 'いま' + vn + 'で話すと、' + place(S.sel) + 'では、まわりの音より'; big = pm(q.snr); sub = S.talk ? 'まだ' + S.talk + '人が話しています（' + bandOf(q.snr)[3] + '）' : '全員が静かになりました（' + bandOf(q.snr)[3] + '）';
    stat(0, 'この席にとどく声', rd(q.lv)); stat(1, 'まわりの音', rd(N0)); stat(2, '+15dB以上の席', good + ' / ' + NK + '席');
    note = '<table class="cmp"><tr><th>この席にとどく声（まわりの音とくらべて）</th><th></th></tr><tr><td>いまのまま、少し張った声で話す</td><td style="color:' + ink(now) + '">' + pm(now) + 'dB</td></tr><tr><td>いまのまま、さけぶ</td><td style="color:' + ink(sh) + '">' + pm(sh) + 'dB</td></tr><tr><td><b>全員が静かになってから、少し張った声で話す</b></td><td style="color:' + ink(quiet) + '"><b>' + pm(quiet) + 'dB</b></td></tr></table>' + (S.talk > 0 && S.talk < 12 ? '<strong>あと' + S.talk + '人でも、まわりの音は' + rd(N0) + '。</strong>人数が半分になっても、音は約3dBしか下がりません。最後の1人が静かになるまで待つと、ぐっと下がります。' : S.talk ? '<strong>さけんでも、まわりの音との差は少ししか開きません。</strong>「✋ 手をあげて、静かになるのを待つ」をおして、水面がどう下がるかを見てください。' : '<strong>さけぶより、待つほうがとどきます。</strong>声を張り上げなくても、全員が静かになってから話せば、後ろの席まで聞き取りやすくなります。');
    share = 'ざわざわした教室でさけぶと、後ろの席では' + pm(snrAt(r, 'shout', noiseOf(NK))) + 'dB。静かになるのを待って話すと' + pm(quiet) + 'dB✋';
  } else {
    const L = micL(), d = L - N0, half = VOICE[S.voice][1] + fall(S.dist / 200) - L;
    lab = 'マイクに入る声は、まわりの音より'; big = pm(d); sub = 'マイクまで' + cm(S.dist) + '・' + vn + '（' + STATE[S.state][0] + 'の教室）';
    stat(0, '口からマイクまで', cm(S.dist)); stat(1, 'マイクに入る声', rd(L)); stat(2, 'まわりの音', rd(N0));
    const at = c => pm(VOICE[S.voice][1] + fall(c / 100) - N0) + 'dB'; note = '<strong>マイクまでのきょりを半分にすると、声は約' + half.toFixed(0) + 'dB大きく入ります。</strong>まわりの音の大きさは変わらないので、近づけた分だけ、声がはっきり残ります。<br>いまの声と教室のまま、きょりだけを変えると、10cmで' + at(10) + '、30cmで' + at(30) + '、1mで' + at(100) + '、3mで' + at(300) + 'です。';
    share = 'マイクは近いほど強い。口から1mで' + at(100) + '、10cmなら' + at(10) + '（まわりの音との差）🎙️';
  }
  $('resLabel').textContent = lab; if ($('big').textContent !== big) $('big').textContent = big; $('bigUnit').textContent = unit; $('sub').textContent = sub; $('resNote').innerHTML = note; window.SHARE = share + '\n声のとどき方を3Dで見る👇';
  pick0.set(pm(q.snr) + 'dB'); lNoise.set('まわりの音 ' + rd(N0)); $('talkL').textContent = S.talk + ' 人'; $('distL').textContent = cm(S.dist); $('talk').value = S.talk;
  $('legend').innerHTML = M0 ? '<span><i style="background:' + BAND[0][1] + '"></i>マイクに入る声（色は、まわりの音との差）</span><span><i style="background:#6d78a8"></i>まわりの音</span>' : (S.look === 'water' ? '<span><i style="background:#6d78a8"></i>水面＝まわりの音</span>' : '') + '<span><b>玉・机の色＝声とまわりの音の差</b></span>' + BAND.map(b => '<span><i style="background:' + b[1] + '"></i>' + b[2] + '</span>').join('');
}
const ink = s => ({ '#8cc8de': '#22708f', '#f0a24c': '#b0600c' })[bandOf(s)[1]] || bandOf(s)[1];

// ---------------------------------------------------------------- 毎コマ
const m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), p4 = new THREE.Vector3(), s4 = new THREE.Vector3(), I4 = new THREE.Quaternion(); let hand = 0, first = true;
v.onFrame((t, dt) => {
  if (!info.length) return; dt = Math.min(dt, 0.1); const M0 = S.mode === 'mic', water = !M0 && S.look === 'water', f = first ? 1 : 1 - Math.pow(0.004, dt); first = false;
  wn = lerp(wn, N0, f); const yN = Y(wn); wat.visible = water; wbox.scale.y = yN; wbox.position.y = yN / 2;
  surf.visible = !M0; surf.position.y = water ? Math.max(yN + 0.004, 0.02) : 1.3; const m = mouth(); U.time.value = t; U.m.value.set(m[0], surf.position.y, m[2]); U.lv.value = VOICE[S.voice][1]; U.no.value = N0; U.base.value = water ? 1 : 0; U.wave.value = busy ? 0 : 1; U.rough.value = clamp((wn - 44) / 28);
  lNoise.show = water; lNoise.at(2.1, yN + 0.1, -3.9);
  seats.forEach((s, i) => {
    by[i] = lerp(by[i], Y(info[i].eff), f); bc[i].lerp(bg[i], f); const k = water ? 1 : 0.0001; balls.setMatrixAt(i, m4.compose(p4.set(s.x, by[i], s.z - 0.12), I4, s4.set(k, k, k))); balls.setColorAt(i, bc[i]); poles.setMatrixAt(i, m4.compose(p4.set(s.x, by[i] / 2, s.z - 0.12), I4, s4.set(k, by[i] * k, k)));
    const on = rank[i] < talkN; bk[i] = lerp(bk[i], on ? 1 : 0, 1 - Math.pow(0.01, dt)); const kd = K.kids[i], h = head[i], z = Math.max(0.0001, bk[i] * (0.9 + 0.12 * Math.sin(t * 6 + i)) * (M0 ? 0.6 : 1));
    bub.setMatrixAt(i, m4.compose(p4.set(h.x + 0.1, h.y + 0.34 + Math.sin(t * 4 + i * 1.7) * 0.02, h.z), camera.quaternion, s4.set(z, z, z)));
    const aim = M0 ? Math.atan2(-(MP.x - h.x), -(MP.z - h.z)) : Math.atan2(-(tp.x - h.x), -(tp.z - h.z)), look = clamp(Math.atan2(Math.sin(aim), Math.cos(aim)), -1.2, 1.2), tw = (s.col % 2 ? -1 : 1) * (s.col === 7 ? -1 : 1) * -0.95; kd.turn = lerp(kd.turn, on ? tw : S.state === 'read' && S.mode !== 'matsu' ? 0 : look, 1 - Math.pow(0.05, dt)); kd.pit = lerp(kd.pit, !on && (S.state === 'read' || S.state === 'solo') && S.mode !== 'matsu' ? -0.42 : 0.05, 1 - Math.pow(0.05, dt)); kd.nod = on ? Math.sin(t * 7 + i * 2) * 0.05 : 0;
  });
  for (const o of [balls, poles, bub]) o.instanceMatrix.needsUpdate = true; balls.instanceColor.needsUpdate = true; K.place(t);
  ring.visible = pick0.show = !M0; const s = seats[S.sel]; ring.position.set(s.x, water ? by[S.sel] : 1.35, s.z - 0.12); ring.quaternion.copy(camera.quaternion); pick0.at(s.x, (water ? by[S.sel] : 1.35) + 0.24, s.z - 0.12);
  // 先生
  const lvK = (VOICE[S.voice][1] - 54) / 30, talk = busy ? 0 : Math.abs(Math.sin(t * 8.5)) * (0.6 + 0.4 * Math.sin(t * 2.3)); mo.scale.set(1.1 + lvK * 0.9, 0.25 + talk * (0.7 + lvK * 2.2), 0.7);
  hand = lerp(hand, busy ? 1 : 0, 1 - Math.pow(0.01, dt)); const sh = S.voice === 'shout' && !busy ? 1 : 0; Te.aR.rotation.set(hand * 2.95 + sh * 1.0 * (1 - hand), 0, hand * 0.12); Te.aL.rotation.set(sh * 1.0, 0, 0); Te.head.rotation.set(0.02 + sh * 0.1 * Math.abs(Math.sin(t * 5)), Math.sin(t * 0.9) * 0.12 * (M0 ? 0 : 1), 0);
  const st = M0 ? MP : tp, face = M0 ? PI / 2 : tp.ry; let d = face - Te.g.rotation.y; d = Math.atan2(Math.sin(d), Math.cos(d)); Te.g.rotation.y += d * (1 - Math.pow(0.002, dt)); Te.g.position.x = st.x; Te.g.position.z = st.z;
  // マイク
  mic.visible = barV.visible = barN.visible = tV.visible = tN.visible = dl.visible = tD.visible = M0;
  if (M0) { const x0 = MP.x - 0.1, xm = x0 - S.dist / 100 - 0.053, x = mic.position.x = lerp(mic.position.x, xm, f); mic.position.z = MP.z; mic.rotation.y = -PI / 2; const L = micL();
    for (const [b, h, dx, l, txt] of [[barV, Y(L), 0.42, tV, '声 ' + rd(L)], [barN, Y(N0), 0.72, tN, 'まわりの音 ' + rd(N0)]]) { b.scale.y = lerp(b.scale.y, h, f); b.position.set(x - dx, b.scale.y / 2, MP.z - 0.35); l.userData.set(txt); l.position.set(x - dx - (b === barN ? l.userData.w / 2 - 0.1 : 0), b.scale.y + 0.16 + (b === barV && Math.abs(barV.scale.y - barN.scale.y) < 0.26 ? 0.24 : 0), MP.z - 0.35); }
    const l = Math.max(0.02, x0 - x - 0.053); dl.rotation.y = PI / 2; dl.scale.z = l; dl.position.set(x0 - l / 2, 1.7, MP.z); tD.userData.set(cm(S.dist)); tD.position.set(x0 - l / 2, 1.84, MP.z); barV.material.color.set(bandOf(L - N0)[1]); }
  R.ceil.visible = camera.position.y < 2.9;
});

// ---------------------------------------------------------------- 動かす
const pick = (id, obj, key, fn) => { const e = $(id); if (!e) return; e.innerHTML = Object.entries(obj).map(([k, o]) => '<button type="button" data-k="' + k + '"' + (S[key] === k ? ' class="on"' : '') + '>' + (Array.isArray(o) ? o[0] : o) + '</button>').join(''); e.addEventListener('click', ev => { const b = ev.target.closest('button'); if (!b) return; S[key] = b.dataset.k; mark(id, S[key]); fn(S[key]); }); };
const mark = (id, k) => { const e = $(id); if (e) e.querySelectorAll('button').forEach(x => x.classList.toggle('on', x.dataset.k === k)); };
const faceSel = () => { const s = head[S.sel]; tp.ry = tp.z < -2.6 ? PI : Math.atan2(-(s.x - tp.x), -(s.z - tp.z)); };
function walk(x, z) { const a = { ...tp }, l = Math.hypot(x - a.x, z - a.z); A.run(Math.max(0.3, Math.min(1.6, l / 2.6)), k => { tp.x = lerp(a.x, x, k); tp.z = lerp(a.z, z, k); const w = k * l * 5.2, q = Math.sin(w) * 0.5 * (k < 1 ? 1 : 0); Te.lL.rotation.x = q; Te.lR.rotation.x = -q; faceSel(); refresh(); }, { e: ease.io }); }
const BEST = { f: [1, 4], m: [3, 4], b: [5, 1] }, seatAt = (r, c) => seats.findIndex(s => s.row === r && s.col === c);
function stopWait() { if (busy) { A.stop(); busy = false; } }
function setMode(m) {
  stopWait(); S.mode = m; document.querySelectorAll('.mm').forEach(e => { e.style.display = e.dataset.m.split(' ').includes(m) ? '' : 'none'; }); mark('mode', m);
  if (m === 'matsu') { S.talk = NK; tp.x = AX; tp.z = -2.95; S.pos = 'front'; mark('pos', 'front'); } if (m === 'mic' && !qv) { S.voice = 'normal'; mark('voice', 'normal'); }
  faceSel(); refresh(); v.setView(m === 'mic' ? 'mic' : 'persp');
}
const MODES = { koe: '🗣️ どこまでとどく？', matsu: '✋ どなる？ 待つ？', mic: '🎙️ マイクのきょり' };
if ($('mode')) { $('mode').innerHTML = Object.entries(MODES).map(([k, t]) => '<button type="button" data-k="' + k + '">' + t + '</button>').join(''); $('mode').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setMode(b.dataset.k); }); }
const qv = VOICE[Q.get('voice')] ? Q.get('voice') : ''; if (qv) S.voice = qv; if (STATE[Q.get('state')]) S.state = Q.get('state'); if (+Q.get('dist') >= 10 && +Q.get('dist') <= 300) S.dist = +Q.get('dist'); if (Q.get('look') === 'desk') S.look = 'desk';
pick('voice', VOICE, 'voice', refresh); pick('state', STATE, 'state', refresh); pick('pos', POS, 'pos', k => walk(POS[k][1], POS[k][2])); pick('look', { water: '水面と玉で見る', desk: '机の色だけ' }, 'look', refresh);
$('spot').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; S.sel = seatAt(...BEST[b.dataset.k]); mark('spot', b.dataset.k); faceSel(); refresh(); });
$('talk').addEventListener('input', e => { stopWait(); S.talk = +e.target.value; refresh(); }); $('dist').value = S.dist; $('dist').addEventListener('input', e => { S.dist = +e.target.value; refresh(); });
$('waitBtn').onclick = () => { // 手をあげて待つ：はじめは早く、最後の数人に時間がかかる
  stopWait(); if (['very', 'shout', 'loud'].includes(S.voice)) { S.voice = 'raised'; mark('voice', 'raised'); } busy = true; const from = S.talk || NK; S.talk = from; refresh();
  A.run(7.5, k => { const n = Math.round(from * Math.pow(1 - k, 2.1)); if (n !== S.talk) { S.talk = n; refresh(); } if (k >= 1) { S.talk = 0; busy = false; refresh(); } }, { e: x => x });
};
{ // 席をタップしてえらぶ。床をタップすると先生がそこへ歩く（動かしたときは回転）
  const rc = new THREE.Raycaster(), m = new THREE.Vector2(), fl = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), hp = new THREE.Vector3(); let dn = null; const el = $('view');
  el.addEventListener('pointerdown', e => { dn = [e.clientX, e.clientY]; });
  el.addEventListener('pointerup', e => { if (!dn || Math.hypot(e.clientX - dn[0], e.clientY - dn[1]) > 6 || e.target.closest('button') || S.mode === 'mic') return; const r = el.getBoundingClientRect(); m.set((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2); rc.setFromCamera(m, camera); let best = null; for (const o of [balls, K.I.top, K.I.shirt, K.I.head, K.I.chair]) { if (o === balls && S.look !== 'water') continue; o.boundingSphere = null; for (const h of rc.intersectObject(o)) if (!best || h.distance < best.distance) best = h; }
    if (best) { S.sel = best.instanceId; mark('spot', ''); faceSel(); refresh(); return; }
    if (S.mode === 'koe' && rc.ray.intersectPlane(fl, hp) && Math.abs(hp.x) < 3.7 && hp.z > -3.4 && hp.z < 3.45) { S.pos = ''; mark('pos', ''); walk(hp.x, hp.z); } });
}
S.sel = seatAt(5, 1); mark('spot', 'b'); { const m = Q.get('mode'); setMode(MODES[m] ? m : 'koe'); } mic.position.set(MP.x - 0.6, 0, MP.z); barV.scale.y = barN.scale.y = 0.5;
window.__koe = { S, get info() { return info; }, refresh, setMode, tp };
