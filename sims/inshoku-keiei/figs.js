// 飲食店経営シミュレーター：記事の中の3Dの図3枚（損益分岐点／1,000円の売上の内わけ／席をふやすか回転をあげるか）
import { THREE, figure, ground, mat } from '../../assets/three/fig3d.js';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); }, lerp = (a, b, k) => a + (b - a) * k, yen = x => Math.round(x).toLocaleString('en-US');
const cyl = (a, b, h, s = 20) => new THREE.CylinderGeometry(a, b, h, s), box = (a, b, c) => new THREE.BoxGeometry(a, b, c), sph = (r, a = 12, b = 8) => new THREE.SphereGeometry(r, a, b);
const add = (p, g, m, x = 0, y = 0, z = 0) => { const a = new THREE.Mesh(g, m); a.position.set(x, y, z); a.castShadow = a.receiveShadow = true; p.add(a); return a; };
const C = { mat: 0xd9682b, lab: 0x2f74b5, rent: 0x8a62b3, oth: 0x3f9c95, left: 0x2f9a56, gold: 0xffcb3d, wood: 0x8a5a34 };
const im = (p, g, m, n, sh = true) => { const a = new THREE.InstancedMesh(g, m, n); a.castShadow = sh; a.receiveShadow = true; a.frustumCulled = false; a.count = 0; p.add(a); return a; };
const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), v1 = new THREE.Vector3(), v2 = new THREE.Vector3(), X = (x, y, z, s = 1, ry = 0, sy = s, rx = 0) => m4.compose(v1.set(x, y, z), q.setFromEuler(e.set(rx, ry, 0)), v2.set(s, sy, s)), col = new THREE.Color();

// ===== 図1 損益分岐点：毎月決まって出るお金の「穴」を、1人ずつのもうけでうめる =====
figure('fig3d-1', { bg: 0xf6eddf, hemi: 2.3, size: [6.2, 4.4], cam: { tgt: [0, 1.3, 0], dist: 8.8, th: .42, ph: .34 }, steps: [
  { b: '①毎月決まって出るお金', note: '人件費・家賃・光熱費など。お客さんが0人の日も、この深さの穴があいている（例：ラーメン店・1日ぶん50,512円）。' },
  { b: '②1人ずつ うめていく', note: '1人のもうけは507円（客単価780円−材料費273円）。1人食べるたびに、1まいずつ積もる。' },
  { b: '③100人目で トントン', note: '50,512 ÷ 507 ≒ 99.6。100人目で穴がうまる。ここが損益分岐点。まだもうけは、ほとんどない。' },
  { b: '④101人目から 残る', note: '穴がうまったあとの人のもうけは、そのまま「残り」になる。120人なら1日に約1万円。' }],
  ctl: [{ id: 'n', label: '1日のお客さん', min: 0, max: 140, step: 1, val: 95, fmt: v => v + '人' }],
  build(s) {
    const g = s.scene; ground(s, { color: 0xfff3dc, r: 7 }); const D = 2.0, W = 2.3, FIX = 50512, M1 = 507, per = D / 99.6, wall = mat(0x7fb0cf, { transparent: true, opacity: .26, depthWrite: false }), rim = mat(0x7a4a2a);
    add(g, box(W + .5, .14, W + .5), rim, 0, .07, 0); for (const [x, z, w, d] of [[-W / 2 - .06, 0, .1, W + .2], [W / 2 + .06, 0, .1, W + .2], [0, -W / 2 - .06, W + .02, .1], [0, W / 2 + .06, W + .02, .1]]) { const a = add(g, box(w, D, d), wall, x, .14 + D / 2, z); a.castShadow = false; }
    const plate = im(g, box(W - .08, per * .86, W - .08), new THREE.MeshStandardMaterial({ roughness: .5 }), 140), line = add(g, box(W + .5, .05, W + .5), new THREE.MeshStandardMaterial({ color: 0xe04a1c, emissive: 0xa02a08, emissiveIntensity: .5, transparent: true, opacity: .55 }), 0, .14 + D, 0); line.castShadow = false;
    // 1人のもうけ（コイン）と、お客さん
    const cus = im(g, new THREE.ConeGeometry(.12, .34, 10), new THREE.MeshStandardMaterial({ roughness: .6 }), 140), hd = im(g, sph(.085), new THREE.MeshStandardMaterial({ color: 0xf0c39d }), 140), drop = add(g, box(W - .08, per * 1.6, W - .08), mat(C.gold), 0, 4, 0);
    const lF = s.label('毎月決まって出るお金 1日50,512円', [0, 2.4, 0], { pri: 3 }), lN = s.label('', [0, 1, 0], { acc: true, pri: 4 }), lB = s.label('トントンの線（100人）', [1.4, 2.2, 0], { pri: 2 }), l1 = s.label('1人のもうけ 507円', [0, 3.6, 0], { pri: 1 });
    let n = 0, used = false; s.onCtl = () => { used = true; }; s.onStep = i => { used = false; const x = document.getElementById('fig3d-1-n'); if (x) { x.value = [0, 95, 100, 120][i]; x.parentElement.querySelector('b').textContent = x.value + '人'; } }; const col1 = new THREE.Color(0xffcb3d), col2 = new THREE.Color(0x35b46a);
    return (t, dt) => {
      const st = s.st, T = [0, Math.min(95, st * 20), 100, 120][s.step], tgt = used ? s.v.n : T; n += (tgt - n) * (1 - Math.exp(-dt * 4)); if (Math.abs(tgt - n) < .3) n = tgt; const k = Math.round(n);
      for (let i = 0; i < k; i++) { plate.setMatrixAt(i, X(0, .14 + (i + .5) * per, 0)); plate.setColorAt(i, col.copy(i < 99.6 ? col1 : col2).multiplyScalar(i % 10 === 9 ? .82 : 1)); } plate.count = k; plate.instanceMatrix.needsUpdate = true; if (plate.instanceColor) plate.instanceColor.needsUpdate = true;
      for (let i = 0; i < k; i++) { const r1 = Math.floor(i / 10), cx = 1.85 + (r1 % 7) * .3, cz = 1.45 - (i % 10) * .3, xx = r1 < 7 ? -cx : cx; cus.setMatrixAt(i, X(xx, .17, cz)); hd.setMatrixAt(i, X(xx, .4, cz)); cus.setColorAt(i, col.set(i < 100 ? 0x5b8fc4 : 0x35b46a)); }
      cus.count = hd.count = k; cus.instanceMatrix.needsUpdate = hd.instanceMatrix.needsUpdate = true; if (cus.instanceColor) cus.instanceColor.needsUpdate = true;
      const u = (t * .8) % 1, top = .14 + k * per; drop.visible = s.step === 1; drop.position.y = lerp(3.6, top + .02, u * u); l1.show = s.step === 1; l1.at(0, 3.75, 0);
      lF.show = s.step === 0; lF.at(0, 1.2, W / 2 + .2); lB.show = s.step > 0; lB.at(W / 2 + .3, .14 + D + .06, W / 2 + .1); lN.show = k > 0 || s.step > 0; const d = k * M1 - FIX; lN.set(k + '人：' + (d < 0 ? '1日 ' + yen(-d) + '円 足りない' : '1日 ' + yen(d) + '円 残る')); lN.at(0, Math.max(top, .5) + .3, 0);
    };
  } });

// ===== 図2 1,000円の売上の内わけ =====
figure('fig3d-2', { bg: 0xeaf0ee, hemi: 2.3, size: [7.2, 3.6], cam: { tgt: [0, .8, .1], dist: 8.4, th: .0, ph: .46 }, steps: [
  { b: '①1,000円の売上', note: 'お客さんが払った1,000円（税ぬき）。1まい＝10円のコインで100まい。' },
  { b: '②材料費と人件費', note: '材料・仕入れに約322円、人件費に約296円。この2つで6割をこえる。' },
  { b: '③家賃とそのほか', note: '家賃に約57円。光熱費・道具・広告・手数料・設備の古くなる分などに約304円。' },
  { b: '④残るのは 約20円', note: 'コイン2まいぶん。ここから税金や、借りたお金の返済をする。' }],
  build(s) {
    const g = s.scene; ground(s, { color: 0xf7fbf6, r: 7 }); const N = [32, 30, 6, 30, 2], V = [322, 296, 57, 304, 20], NM = ['材料・仕入れ', '人件費', '家賃', 'そのほか', '残り'], CL = [C.mat, C.lab, C.rent, C.oth, C.left], PX = [-2.9, -1.45, 0, 1.45, 2.9];
    const coin = im(g, cyl(.2, .2, .075, 18), new THREE.MeshStandardMaterial({ color: C.gold, metalness: .12, roughness: .4 }), 100), L = PX.map((x, i) => { add(g, cyl(.62, .68, .12, 32), mat(CL[i]), x, .06, -.2); return s.label('', [x, 1, -.2], { acc: i === 4, pri: i === 4 ? 5 : 3 }); });
    // それぞれの目じるし（どんぶり・人・家・電球・さいふ）
    const P = PX.map(x => { const k = new THREE.Group(); k.position.set(x, 0, 1.05); g.add(k); return k; });
    add(P[0], new THREE.SphereGeometry(.3, 18, 9, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), mat(0xb8322a, { side: THREE.DoubleSide }), 0, .36, 0); add(P[0], cyl(.28, .28, .03), mat(0xd8913c), 0, .33, 0); add(P[0], sph(.09), mat(0xf6ead0), .1, .36, .05); add(P[0], box(.2, .02, .14), mat(0x2f4a35), -.1, .37, -.05);
    add(P[1], new THREE.CapsuleGeometry(.13, .2, 4, 10), mat(0xffffff), 0, .3, 0); add(P[1], sph(.13), mat(0xf0c39d), 0, .64, 0); add(P[1], cyl(.13, .115, .12), mat(0xffffff), 0, .8, 0);
    add(P[2], box(.5, .38, .4), mat(0xf3ead9), 0, .19, 0); { const r = add(P[2], new THREE.ConeGeometry(.42, .28, 4), mat(C.rent), 0, .52, 0); r.rotation.y = Math.PI / 4; } add(P[2], box(.13, .22, .02), mat(0x5c3a22), 0, .11, .2);
    add(P[3], sph(.18, 16, 12), new THREE.MeshStandardMaterial({ color: 0xffe08a, emissive: 0xffb52e, emissiveIntensity: .6 }), 0, .48, 0); add(P[3], cyl(.08, .07, .18), mat(0x8a9298), 0, .24, 0); add(P[3], cyl(.14, .16, .1), mat(0x5b656b), 0, .1, 0);
    add(P[4], box(.52, .3, .2), mat(0x7a4a2a), 0, .17, 0); add(P[4], box(.54, .12, .22), mat(0x935a34), 0, .3, 0); add(P[4], sph(.035), mat(C.gold), 0, .27, .12);
    const st0 = [], at = []; for (let i = 0; i < 100; i++) st0.push([((Math.floor(i / 10) % 5) - 2) * .46, .16 + (i % 10) * .08, -.05 + (Math.floor(i / 50) - .5) * .46]); N.forEach((n, p) => { for (let i = 0; i < n; i++) { const c = Math.floor(i / 16), m = Math.ceil(n / 16); at.push([PX[p] + (c - (m - 1) / 2) * .43, .16 + (i % 16) * .08, -.2, p]); } });
    const l0 = s.label('売上 1,000円', [0, 1.4, 0], { acc: true, pri: 4 }); const k5 = [0, 0, 0, 0, 0], ON = [0, 1, 1, 2, 2];
    return (t, dt) => {
      const show = [s.step >= 1, s.step >= 1, s.step >= 2, s.step >= 2, s.step >= 3]; const go = [.1, .9, .1, .6, .1]; for (let p = 0; p < 5; p++) k5[p] = clamp(k5[p] + (show[p] && s.st > (s.step === ON[p] || (p === 4 && s.step === 3) ? go[p] : 0) ? dt / 1.5 : -dt / .5));
      const cnt = [0, 0, 0, 0, 0]; at.forEach((a, i) => { const p = a[3], n = cnt[p]++, k = sm(0, 1, clamp(k5[p] * 1.7 - n / N[p] * .7)), b = st0[i]; coin.setMatrixAt(i, X(lerp(b[0], a[0], k), lerp(b[1], a[1], k) + Math.sin(k * Math.PI) * .9, lerp(b[2], a[2], k), 1, 0)); }); coin.count = 100; coin.instanceMatrix.needsUpdate = true;
      L.forEach((l, i) => { l.show = k5[i] > .6; l.set(NM[i] + ' 約' + V[i] + '円'); l.at(PX[i], .42 + Math.min(16, N[i]) * .08, -.2); }); P[4].scale.setScalar(s.step === 3 ? 1.15 + .08 * Math.sin(t * 4) : 1); l0.show = s.step === 0; l0.at(0, 1.3, 0);
    };
  } });

// ===== 図3 席をふやす / 回転をあげる =====
figure('fig3d-3', { bg: 0xe9eef4, hemi: 2.2, size: [9.4, 4.3], cam: { tgt: [-.1, .45, .2], dist: 10, th: .0, ph: .62 }, steps: [
  { b: '①どちらも1日80人', note: '左は20席で4回転、右は40席で2回転。来るお客さんも、売上も同じ。' },
  { b: '②広いと 毎月かかる', note: '席を2倍にすると、店も広くなる。家賃や光熱費は、お客さんがいない時間もかかる。' },
  { b: '③回転は 人手と時間', note: '同じ席を4回使うには、はやく作り、はやく片づける人手がいる。こむ時間に待たせると、帰る人が出る。' }],
  build(s) {
    const g = s.scene; ground(s, { color: 0xf4f8fb, r: 7.5 }); const mk = (x, cols, rows, cl) => { const k = new THREE.Group(); k.position.x = x; g.add(k); const w = cols * .52 + .5, d = rows * .56 + .5; add(k, box(w, .12, d), mat(cl), 0, .06, 0); add(k, box(w, .5, .08), mat(0xf3ead6), 0, .36, -d / 2 + .04); add(k, box(.08, .5, d), mat(0xf3ead6), -w / 2 + .04, .36, 0); const se = []; for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) { const p = [(c - (cols - 1) / 2) * .52, (r - (rows - 1) / 2) * .56 + .06]; se.push(p); add(k, cyl(.15, .15, .05, 12), mat(0xb8322a), p[0], .32, p[1]); add(k, cyl(.03, .03, .2, 6), mat(0x5b5f63), p[0], .22, p[1]); } const b = im(k, new THREE.CapsuleGeometry(.105, .16, 3, 8), new THREE.MeshStandardMaterial({ roughness: .65 }), 40), h = im(k, sph(.1, 10, 7), new THREE.MeshStandardMaterial({ color: 0xf0c39d }), 40); return { k, w, d, se, b, h }; };
    const A = mk(-2.55, 5, 4, 0xc9a06c), B = mk(1.75, 8, 5, 0xc9a06c), CC = [0x4f8fb0, 0xd98c4a, 0x6d9c72, 0xc4606a];
    // 家賃のコイン（席の数に比例）
    const rc = im(g, cyl(.17, .17, .06, 14), new THREE.MeshStandardMaterial({ color: C.rent, roughness: .4, metalness: .2 }), 40), lA = s.label('20席 × 4回転 ＝ 80人', [-2.55, 1.4, -1], { pri: 4, acc: true }), lB = s.label('40席 × 2回転 ＝ 80人', [1.75, 1.4, -1.2], { pri: 4, acc: true }), rA = s.label('家賃 月16万円', [-2.55, .3, 2], { pri: 3 }), rB = s.label('家賃 月32万円', [1.75, .3, 2], { pri: 3 }), cA = s.label('', [-2.55, .2, 1.5], { pri: 2 }), cB = s.label('', [1.75, .2, 1.5], { pri: 2 });
    const hats = [-1, 0, 1].map(i => { const k = new THREE.Group(); g.add(k); add(k, new THREE.CapsuleGeometry(.12, .2, 4, 10), mat(0xffffff), 0, .3, 0); add(k, sph(.115), mat(0xf0c39d), 0, .6, 0); add(k, cyl(.12, .1, .12), mat(0xffffff), 0, .75, 0); return k; }), lH = s.label('はこぶ・片づける人手がいる', [-2.55, 1, 1.5], { pri: 3 }); let f = 0;
    return (t, dt) => {
      const u = (t * .16) % 1; for (const [o, R] of [[A, 4], [B, 2]]) { const x = u * R, r = Math.min(R - 1, Math.floor(x)), k = x - r, vis = sm(0, .16 * R / 4 + .02, k) * (1 - sm(1 - .14 * R / 4, 1, k)); o.se.forEach((p, i) => { o.b.setMatrixAt(i, X(p[0], .55 + (1 - vis) * .9, p[1], Math.max(.001, vis))); o.h.setMatrixAt(i, X(p[0], .83 + (1 - vis) * .9, p[1], Math.max(.001, vis))); o.b.setColorAt(i, col.set(CC[r])); }); o.b.count = o.h.count = o.se.length; o.b.instanceMatrix.needsUpdate = o.h.instanceMatrix.needsUpdate = o.b.instanceColor.needsUpdate = true; (o === A ? cA : cB).set((r + 1) + '回転目・のべ ' + Math.min(80, Math.round((r + Math.min(1, k * 4)) * o.se.length)) + '人'); }
      cA.show = cB.show = s.step === 0; cA.at(-2.55, .1, A.d / 2 + .5); cB.at(1.75, .1, B.d / 2 + .5); f = clamp(f + (s.step === 1 ? dt / .9 : -dt / .4)); let n = 0; for (const [x, z, c] of [[-2.55, A.d / 2 + .42, 16], [1.75, B.d / 2 + .42, 32]]) for (let i = 0; i < c; i++) { const y = .04 + (i % 4) * .064, a = Math.floor(i / 4), m = c / 4, h = sm(0, 1, clamp(f * 1.8 - i / c * .8)); if (h > 0) rc.setMatrixAt(n++, X(x + (a - (m - 1) / 2) * .4, y + (1 - h) * 2, z, Math.max(.01, h))); } rc.count = n; rc.instanceMatrix.needsUpdate = true; rA.show = rB.show = f > .6; rA.at(-2.55, .42, A.d / 2 + .5); rB.at(1.75, .42, B.d / 2 + .5);
      hats.forEach((h, i) => { h.visible = s.step === 2; const a = t * 1.7 + i * 2.1; h.position.set(-2.55 + Math.sin(a) * A.w * .42, .12, [-.98, 0, .98][i] * .57 + .06); h.rotation.y = Math.cos(a) > 0 ? Math.PI / 2 : -Math.PI / 2; }); lH.show = s.step === 2; lH.at(-2.55, .15, A.d / 2 + .5);
    };
  } });
