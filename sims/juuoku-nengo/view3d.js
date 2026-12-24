// 10億年後の地球ですごす：主役の3D（宇宙から見る地球 ⇔ 地上の1日）
// 数字（明るさ・1日の長さ・月の距離・気温など）は index.html の window.JU が計算する。ここは絵だけ。
// 大陸の形・景色・色は模式図（自分で描いた形）。外の画像や地図は読まない。
import { THREE, createView } from '../../assets/three/sim3d.js';
import { animator, ease, lerp, clamp } from '../../assets/three/anim3d.js';
import { person, thermo, house } from '../../assets/three/kit3d.js';

const JU = window.JU, $ = id => document.getElementById(id), REDUCE = JU.reduce;
const el = $('view3d'), narrow = matchMedia('(max-width:640px)').matches;
const SPD = narrow ? 32 : 52, MOB = narrow ? 1 : 0;
const v = createView(el, {
  views: { space: { tgt: [0, narrow ? -.5 : 0, 0], dist: SPD, th: 0.1, ph: 0.12 } },
  bg: 0x04060d, near: 0.3, far: 4000, minDist: 4, maxDist: 95, shadows: true,
});
const { scene, renderer, camera } = v, A = animator(v), cam = v.cam, goal = v.goal;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
const srgb = h => new THREE.Color(h), smooth = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };

// ================= 模様（雲・海岸線・山）を1回だけ描いて使い回す =================
const nzRT = new THREE.WebGLRenderTarget(1024, 512, { depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.MirroredRepeatWrapping, wrapT: THREE.MirroredRepeatWrapping });
{
  const m = new THREE.ShaderMaterial({ depthTest: false, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `precision highp float;varying vec2 u;
  float h(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
  float n(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}
  float fb(vec3 p){float s=0.,a=.5;for(int i=0;i<6;i++){s+=a*n(p);p=p*2.03+7.1;a*=.5;}return s;}
  float rg(vec3 p){float s=0.,a=.5;for(int i=0;i<5;i++){float q=1.-abs(2.*n(p)-1.);s+=a*q*q;p=p*2.1+3.7;a*=.5;}return s;}
  void main(){float a=(u.x-.5)*6.2831853,b=(u.y-.5)*3.14159265;vec3 d=vec3(cos(b)*sin(a),sin(b),cos(b)*cos(a));
  vec3 w=vec3(fb(d*2.+11.),fb(d*2.+27.),fb(d*2.+43.))-.5;
  gl_FragColor=vec4(smoothstep(.2,.8,fb(d*5.+60.)),smoothstep(.2,.8,fb(d*17.+80.)),rg(d*4.+90.),smoothstep(.22,.78,fb(d*vec3(3.,5.,3.)+w*3.2+110.)));}` });
  const s = new THREE.Scene(), c = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); q.frustumCulled = false; s.add(q);
  renderer.setRenderTarget(nzRT); renderer.render(s, c); renderer.setRenderTarget(null); m.dispose();
}
const NZ = { value: nzRT.texture }, UT = { value: 0 };
const softTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), q = g.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(.35, 'rgba(255,255,255,.42)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();

// ================= 大陸（自分で描いた模式図・緯度経度の点） =================
const LAND = [
  [[[-9,37],[-9,43],[-2,43.5],[-1,46],[-4.5,48.5],[2,51],[8,54],[8,57],[11,56],[12,54.5],[19,54.5],[24,57],[23,59.5],[29,60],[22,61],[22,65],[25,66],[18,61],[16,57],[12,56.5],[6,58.5],[5,62],[14,68],[25,71],[40,67.5],[33,66.5],[38,64.5],[44,68],[54,68.5],[68,68.5],[70,73],[82,73],[104,77.5],[113,74],[130,71],[140,73],[160,70],[179,69],[179,65],[177,62.5],[170,60],[163,59],[162,56],[157,51],[156,57],[163,61.5],[155,59.5],[142,59],[136,54.5],[141,52.5],[140,48],[135,43.5],[130,42.5],[128,39],[129.5,36],[126.5,34.5],[126,37.5],[122,39],[118,39],[122,37],[119.5,35],[122,31],[121,28],[117,23.5],[110,21],[106,19.5],[109,13],[105,9],[101,13],[99.5,10],[103.5,2],[100.5,5],[98.5,10],[97.5,16.5],[94,16],[91,22.5],[87,21.5],[80,15],[80,11],[77.5,8],[74,14],[72.5,20.5],[69,21.5],[66.5,25],[57.5,25.5],[52,28],[48,30],[51,24.5],[56,25],[59.5,22.5],[55,17.5],[44,12.8],[39,21],[35,28.5],[34,31.5],[36,36.5],[28,36.5],[27,40],[33,42],[41,41.5],[37,45],[39,47],[33,46],[29,45],[28,41.5],[23,40],[23,36.8],[19.5,41],[13.5,45.5],[12.5,44],[18,40],[16,38],[12,42],[8.5,44.2],[3,43],[0,39.5],[-2,37],[-5.5,36]], [[-5,50],[1.3,51.3],[0,53.5],[-2,57.5],[-5.5,58.5],[-4.5,54]], [[-10,52],[-6,52.5],[-6,55],[-9.5,54]]],
  [[[-6,35.8],[10,37],[11,33.5],[20,31],[25,32],[32,31],[34,27.5],[37,21],[43,12],[51,11.8],[47,4],[41,-2],[39,-8],[40.5,-15],[35,-20],[35,-24],[32,-28.5],[26,-34],[18.5,-34.3],[15,-26],[12,-17],[13.5,-9],[9,-1],[9.5,4],[5,5.5],[-4,5],[-8,4.5],[-13,8.5],[-17,14.5],[-16.5,21],[-13,27.5],[-9.5,31]], [[49,-12.5],[50.3,-16],[47,-25],[44,-24],[44.3,-17]]],
  [[[-166,66],[-156,71],[-140,69.5],[-125,70],[-110,68],[-95,68.5],[-94,72],[-86,69.5],[-82,67],[-87,64],[-94,60],[-92,57],[-82,55],[-79,51.5],[-77,55.5],[-78,62],[-70,61],[-65,59],[-60,55],[-56,52],[-60,50],[-66,50],[-64,47],[-61,46],[-66,43.7],[-70.5,42],[-74,40.5],[-76,36],[-81,31.5],[-80.3,25.5],[-82.5,28.5],[-84,30],[-90,29.3],[-97,27],[-97.5,22],[-95,18.3],[-91,18.6],[-87.5,21.3],[-88,16],[-83.5,15],[-83,10],[-78,9],[-80,7.5],[-85.5,10.5],[-92,14.5],[-98,16],[-105.5,20],[-109,25.5],[-113,31],[-110,23.5],[-115.5,30],[-120.5,34.5],[-124.3,40.5],[-124,47.5],[-130,54.5],[-140,59.8],[-150,60.5],[-160,55.5],[-157,58.8],[-165,61.5]], [[-125,72],[-115,73.5],[-95,74],[-80,73],[-68,68],[-65,63],[-75,65],[-88,71],[-105,70],[-118,70]], [[-92,80],[-75,83],[-65,81.5],[-80,76.5],[-92,77]], [[-84,22],[-75,20],[-69,18.5],[-77,20.8]]],
  [[[-77.5,8],[-72,12],[-62,10.5],[-52,4.5],[-50,0],[-40,-3],[-35,-6],[-39,-14],[-41,-22],[-48.5,-27],[-53,-33.5],[-58,-34.5],[-57,-38],[-62,-39],[-65,-43],[-67,-47],[-69,-52],[-66,-55],[-72,-53.5],[-75,-47],[-73.5,-38],[-71,-30],[-70,-18.5],[-76,-14],[-81,-5],[-80,0],[-77.5,4]]],
  [[[114,-22],[122,-18],[129,-15],[136.5,-12],[136,-15],[140,-17.5],[142.3,-11],[146,-19],[153,-26],[150,-37.5],[144,-38.5],[138,-35],[131,-31.5],[124,-33.5],[115.5,-34.3],[113.5,-26]], [[131,-1],[141,-2.7],[150,-10.3],[143,-8.5],[138,-7.5],[133,-3.8]], [[145,-41],[148,-41],[147,-43.5]], [[173,-35],[178,-38],[174,-41.5],[167,-46.5],[171,-42.5],[174.5,-38]]],
  [[[-180,-78],[-150,-77],[-130,-74],[-100,-73],[-75,-72],[-62,-64.5],[-60,-72],[-45,-78],[-25,-76],[0,-70],[30,-69],[55,-66.5],[90,-66.5],[120,-66.5],[145,-67.5],[165,-71],[165,-78],[180,-78],[180,-90],[-180,-90]]],
  [[[-73,78],[-60,82],[-32,83.5],[-18,80],[-22,72],[-32,68],[-42,60],[-50,62],[-54,70],[-60,76]], [[-24,65.5],[-14,65],[-18,63.5],[-23,64]]],
  [[[140,42],[141.5,45.3],[145.3,43.3],[143,42]], [[131,34],[136,35.8],[137,37.5],[139.8,38.5],[140,41],[141.8,40],[141,37],[140.5,35.5],[137,34.6],[133,34.2]], [[130,33.5],[134.5,34],[133.5,32.8],[130.8,31.2]], [[142,46],[143.5,50],[142.5,54]], [[120.5,18],[122,18],[125.5,9],[126,6.5],[122,7],[120.5,14]], [[109,1.5],[113,4],[117,7],[118.8,1],[116,-4],[110.5,-3]], [[95.5,5.5],[104,-2],[105.5,-5.8],[101,-3]], [[105.5,-6.3],[114.5,-7.3],[114,-8.6],[106,-7.4]], [[120,1],[124.5,1.2],[121.5,-1],[122.5,-4.8],[119.6,-5]], [[120.2,23],[121.5,25],[121,22.2]]],
];
const maskTex = [0, 4].map(o => {
  const W = 512, H = 256, out = new Uint8Array(W * H * 4), cv = document.createElement('canvas'); cv.width = W; cv.height = H; const g = cv.getContext('2d', { willReadFrequently: true });
  for (let c = 0; c < 4; c++) {
    g.fillStyle = '#000'; g.fillRect(0, 0, W, H); g.fillStyle = g.strokeStyle = '#fff'; g.lineJoin = 'round'; g.lineWidth = o + c === 7 ? 2.6 : 1.4;
    for (const P of LAND[o + c]) { g.beginPath(); P.forEach(([lo, la], i) => { const x = (lo + 180) / 360 * W, y = (90 - la) / 180 * H; i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.closePath(); g.fill(); g.stroke(); }
    const d = g.getImageData(0, 0, W, H).data; let a = new Float32Array(W * H), b = new Float32Array(W * H); for (let i = 0; i < W * H; i++) a[i] = d[i * 4];
    for (let k = 0; k < 2; k++) { const r = 2; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let s = 0; for (let j = -r; j <= r; j++) s += a[y * W + (x + j + W) % W]; b[y * W + x] = s / (2 * r + 1); } for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let s = 0; for (let j = -r; j <= r; j++) s += b[clamp(y + j, 0, H - 1) * W + x]; a[y * W + x] = s / (2 * r + 1); } }
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) out[((H - 1 - y) * W + x) * 4 + c] = a[y * W + x];
  }
  const t = new THREE.DataTexture(out, W, H, THREE.RGBAFormat); t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = THREE.RepeatWrapping; t.needsUpdate = true; return t;
});
// 大陸の動き：それぞれの大陸を、球の上で「向きを変えながらすべらせる」。段は 0〜6（今・1億・2.5億・5億・10億・15億・50億）
const dir = (lo, la) => { const a = la * Math.PI / 180, b = lo * Math.PI / 180; return new THREE.Vector3(Math.cos(a) * Math.sin(b), Math.sin(a), Math.cos(a) * Math.cos(b)); };
const C0 = [[85, 50], [20, 5], [-100, 48], [-60, -15], [134, -25], [0, -89], [-42, 72], [138, 36]];
const Y = new THREE.Vector3(0, 1, 0), basis = (lo, la, spin = 0) => { const u = dir(lo, la), e = new THREE.Vector3().crossVectors(Y, u).normalize(), n = new THREE.Vector3().crossVectors(u, e), m = new THREE.Matrix4().makeBasis(e, n, u); return new THREE.Quaternion().setFromRotationMatrix(m).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), spin * Math.PI / 180)); };
const KEYS = {
  now: C0.map(c => [...c, 0]),
  y1: [[88, 51, 0], [25, 12, -4], [-114, 50, 6], [-70, -14, 0], [138, -3, 8], [0, -89, 0], [-50, 73, 0], [139, 36, 0]],
  ama: [[95, 56, 0], [42, 25, -12], [-158, 60, 32], [-64, -16, 0], [140, 17, 14], [0, -89, 0], [-80, 78, 10], [136, 38, 10]],
  ult: [[66, 46, -12], [14, 19, -22], [-42, 38, 28], [-22, -22, 38], [112, -14, 6], [78, -52, 0], [-6, 68, 0], [124, 36, -8]],
  y5: [[62, 42, 22], [-14, -8, -30], [-140, 22, 58], [-74, -40, 60], [152, 38, 60], [104, -56, 0], [-104, 62, 0], [104, 26, 40]],
  y10: [[112, 12, 58], [36, -16, 55], [-72, 30, 118], [-22, -8, 96], [172, -34, 92], [-120, -52, 60], [-40, 56, 50], [148, 2, 80]],
  y15: [[122, -2, 72], [48, -6, 70], [-66, 26, 130], [-10, 4, 108], [178, -30, 100], [-108, -48, 70], [-34, 50, 60], [156, -10, 95]],
};
const Q0inv = C0.map(c => basis(...c).invert()), KQ = {}; for (const k in KEYS) KQ[k] = KEYS[k].map((c, i) => basis(...c).multiply(Q0inv[i]));
const qs = C0.map(() => new THREE.Quaternion()), qv = qs.map(() => new THREE.Vector4(0, 0, 0, 1));
function plates(p, ultK) {
  const mid = i => new THREE.Quaternion().copy(KQ.ama[i]).slerp(KQ.ult[i], ultK), seq = [KQ.now, KQ.y1, null, KQ.y5, KQ.y10, KQ.y15, KQ.y15], a = Math.min(5, Math.floor(p)), f = p - a;
  for (let i = 0; i < 8; i++) { qs[i].copy(seq[a] ? seq[a][i] : mid(i)).slerp(seq[a + 1] ? seq[a + 1][i] : mid(i), f); qv[i].set(-qs[i].x, -qs[i].y, -qs[i].z, qs[i].w); }
}
const HOME = dir(139.5, 35.5);     // 「いつも同じ場所」＝日本のあたり

// ================= 時代ごとの見た目（段 0〜6。色や量は設定） =================
const L = {   //        今     1億   2.5億  5億   10億  15億  50億
  ice:    [[1, .7, .22, .05, 0, 0, 0]],
  cloud:  [[.5, .5, .43, .52, .7, .92, .2], [.5, .5, .43, .52, .92, .3, .2]],
  sea:    [[1, 1, 1, 1, 1, .93, 0], [1, 1, 1, 1, .6, 0, 0]],
  steam:  [[0, 0, 0, 0, .35, 1, 0], [0, 0, 0, 0, 1, 0, 0]],
  haze:   [[.04, .06, .2, .16, .42, .85, .6], [.04, .06, .2, .16, .7, .6, .6]],
  tree:   [[1, .95, .22, .2, 0, 0, 0]],
  grass:  [[1, 1, .45, .6, .16, 0, 0]],
  fut:    [[0, .1, .75, 1, .2, 0, 0], [0, .1, .75, 1, .04, 0, 0]],
  mats:   [[0, 0, 0, .1, .9, .55, 0], [0, 0, 0, .1, .5, 0, 0]],
  dry:    [[0, .02, .62, .42, .86, 1, 1]],
};
const COLS = {  // 空の上・空のふち・海・陸のかわいた色・大気のふちの光
  zen: ['#1f5fbe', '#2464bb', '#3f7cb8', '#3b82a8', '#6f9a94', '#bdb8a6', '#a56a38'],
  hor: ['#a6cfee', '#a9d0ea', '#dccfae', '#bcd6c6', '#dfca8e', '#ebdfc4', '#e2aa68'],
  sea: ['#0a4a86', '#0b5088', '#0f5682', '#156478', '#2f7566', '#5e8060', '#5e8060'],
  dry: ['#c9a877', '#c9a877', '#c98e58', '#c39661', '#bd8a58', '#b98a5c', '#a5633a'],
  atm: ['#63b0ff', '#6ab2fb', '#8bbcf0', '#8fc0e0', '#c3d9b8', '#f0dca8', '#e09a58'],
};
for (const k in COLS) COLS[k] = COLS[k].map(srgb);
const S = {}, SC = { zen: srgb(0), hor: srgb(0), sea: srgb(0), dry: srgb(0), atm: srgb(0) };
let earlyK = JU.early ? 1 : 0, ultK = JU.ult ? 1 : 0, sp = JU.p;
function style(p) {
  const a = Math.min(5, Math.floor(p)), f = p - a, at = r => lerp(r[a], r[a + 1], f);
  for (const k in L) { const x = at(L[k][0]); S[k] = L[k][1] ? lerp(x, at(L[k][1]), earlyK) : x; }
  for (const k in COLS) SC[k].copy(COLS[k][a]).lerp(COLS[k][a + 1], f);
  S.town = 1 - smooth(0, .22, p); S.inland = Math.exp(-Math.pow((p - 2) / .62, 2)) * (1 - ultK);   // アメイジアのときだけ、日本は大陸の内側
  S.lum = JU.lum(JU.T(p)); S.rad = JU.rad(JU.T(p));
}

// ================= 宇宙 =================
const space = new THREE.Group(); scene.add(space);
const sunDir = new THREE.Vector3(0.8, 0.3, 0.46).normalize(), SUNP = new THREE.Vector3(...(narrow ? [8.4, 12.6, -10] : [24.5, 9.4, -16]));
const stars = (() => { const n = 1300, pos = new Float32Array(n * 3), col = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const u = rnd() * 2 - 1, a = rnd() * 6.283, c = Math.sqrt(1 - u * u); pos.set([1600 * c * Math.cos(a), 1600 * u, 1600 * c * Math.sin(a)], i * 3); const b = Math.pow(rnd(), 2.2) * .85 + .15, w = rnd(); col.set([b * (w > .8 ? 1 : .85), b * .9, b * (w < .3 ? .75 : 1)], i * 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); const m = new THREE.Points(g, new THREE.PointsMaterial({ map: softTex, size: narrow ? 6 : 4.5, sizeAttenuation: false, vertexColors: true, transparent: true, depthWrite: false, fog: false, toneMapped: false })); m.frustumCulled = false; scene.add(m); return m; })();
const GLSL = `
vec3 C(float r,float g,float b){return pow(vec3(r,g,b),vec3(2.2));}
vec2 ll(vec3 d){return vec2(atan(d.x,d.z)/6.2831853+.5,asin(clamp(d.y,-1.,1.))/3.14159265+.5);}
vec3 qr(vec4 q,vec3 x){vec3 t=2.*cross(q.xyz,x);return x+q.w*t+cross(q.xyz,t);}`;
const EU = { nz: NZ, uT: UT, mA: { value: maskTex[0] }, mB: { value: maskTex[1] }, q: { value: qv }, sd: { value: sunDir }, sea: { value: 1 }, ice: { value: 1 }, dry: { value: 0 }, green: { value: 1 }, mats: { value: 0 }, town: { value: 1 }, lum: { value: 1 }, seaC: { value: SC.sea }, dryC: { value: SC.dry }, atm: { value: SC.atm }, haze: { value: 0 }, cover: { value: .5 }, rot: { value: 0 } };
const VS = 'varying vec3 vL,vN,vW;void main(){vL=normalize(position);vN=normalize(mat3(modelMatrix)*normal);vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}';
const tilt = new THREE.Group(); tilt.rotation.z = -0.2; space.add(tilt); const earth = new THREE.Group(); tilt.add(earth);
const globe = new THREE.Mesh(new THREE.SphereGeometry(10, 96, 64), new THREE.ShaderMaterial({ uniforms: EU, vertexShader: VS, fragmentShader: `precision highp float;varying vec3 vL,vN,vW;uniform sampler2D nz,mA,mB;uniform vec4 q[8];uniform vec3 sd,seaC,dryC,atm;uniform float sea,ice,dry,green,mats,town,lum,haze,uT;${GLSL}
void main(){vec3 d=normalize(vL),bd=d;float best=0.;float id=0.;
for(int i=0;i<8;i++){vec3 e=qr(q[i],d);vec2 u=ll(e);vec4 t=i<4?texture2D(mA,u):texture2D(mB,u);int j=i-(i/4)*4;float c=j==0?t.r:j==1?t.g:j==2?t.b:t.a;if(c>best){best=c;bd=e;id=float(i);}}
vec2 ub=ll(bd);vec4 n=texture2D(nz,ub),n2=texture2D(nz,ub*vec2(3.,3.)),n3=texture2D(nz,ub*vec2(9.,9.));
float land=best+(n.g-.5)*.34+(n2.g-.5)*.22+(n3.g-.5)*.1;float L=smoothstep(.47,.53,land);
float lat=abs(d.y);
// 陸の色
float hot=smoothstep(.62,.34,lat)*smoothstep(.1,.26,lat);float moist=clamp(.78+(n.r-.5)*1.2-hot*.62-dry*1.05,0.,1.)*green;
vec3 forest=mix(C(.13,.3,.12),C(.33,.46,.17),n2.g);vec3 steppe=mix(C(.62,.6,.33),dryC,.35);
vec3 rock=mix(dryC*.72,dryC*1.18,n2.r);vec3 lc=mix(rock,steppe,smoothstep(.08,.3,moist));lc=mix(lc,forest,smoothstep(.28,.55,moist));
float mt=smoothstep(.5,.85,n.b*.75+n2.b*.4)*smoothstep(.5,.85,best);lc=mix(lc,mix(dryC*.55,C(.42,.36,.3),.5),mt*.65);
lc=mix(lc,C(.92,.95,.98),mt*smoothstep(.6,.95,ice)*smoothstep(.35,.7,lat+n2.g*.2)*.9);
// 海（へると、深い所だけに残る）
float dep=1.-smoothstep(.0,.5,land);float bed=clamp(dep*.75+(n.a-.5)*.55+(n2.r-.5)*.3,0.,1.);float wet=smoothstep(-.02,.02,bed-(1.-sea)*1.12);
vec3 sc=mix(seaC*1.9+C(.03,.16,.2),seaC,smoothstep(0.,.55,dep));sc=mix(sc,C(.42,.26,.4),mats*.35*smoothstep(.55,.85,n2.r)*smoothstep(.9,.1,dep));
float crack=smoothstep(.62,.8,n3.b);vec3 salt=mix(C(.9,.86,.78),mix(dryC,C(.55,.4,.3),.5),smoothstep(.25,.85,bed+(n2.g-.5)*.5));salt*=1.-crack*.18;
vec3 oc=mix(salt,sc,wet);vec3 col=mix(oc,lc,L);float water=(1.-L)*wet;
float iceL=smoothstep(0.,.045,lat+(n2.r-.5)*.12-mix(1.12,.905,ice));if(id>4.5&&id<5.5)iceL=max(iceL,L*smoothstep(.3,.6,ice));if(id>5.5&&id<6.5)iceL=max(iceL,L*smoothstep(.5,.9,ice)*step(.7,lat));
col=mix(col,C(.93,.96,1.),iceL);water*=1.-iceL;
// 光
vec3 N=normalize(vN),V=normalize(cameraPosition-vW);float nl=dot(N,sd);float day=smoothstep(-.09,.28,nl);float bump=1.+(n2.b-.45)*.5*L*(1.-iceL);
vec3 c=col*(max(nl,0.)*2.7*lum*bump+.035*day+.006);vec3 H=normalize(sd+V);c+=vec3(1.,.93,.8)*pow(max(dot(N,H),0.),420.)*water*day*.9*lum+vec3(.5,.6,.7)*pow(max(dot(N,H),0.),14.)*water*day*.07;
// 夜の街の光（「今」だけ）
vec2 g=ub*vec2(300.,150.);vec2 gi=floor(g);float h=fract(sin(dot(gi,vec2(12.9898,78.233)))*43758.5453);vec2 gf=fract(g)-.5;float cl=smoothstep(.55,.8,n.g*.6+n2.r*.6);float lit=smoothstep(.55,.0,length(gf))*step(1.-.55*cl,h)*L*(1.-iceL)*smoothstep(.92,.75,lat)*(1.-hot*.6);
c+=C(1.,.72,.36)*lit*(1.-day)*town*2.6+C(1.,.6,.25)*cl*L*(1.-day)*town*.05*(1.-iceL);
float fr=pow(1.-max(dot(N,V),0.),2.6);c=mix(c,atm*(.9*day+.02)*lum,clamp(fr*.75+haze*.28*day,0.,1.));
gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` })); earth.add(globe);
const clouds = new THREE.Mesh(new THREE.SphereGeometry(10.16, 80, 50), new THREE.ShaderMaterial({ uniforms: EU, transparent: true, depthWrite: false, vertexShader: VS, fragmentShader: `precision highp float;varying vec3 vL,vN,vW;uniform sampler2D nz;uniform vec3 sd,atm;uniform float cover,uT,lum,haze;${GLSL}
void main(){vec3 d=normalize(vL);float a=uT*.012,b=-uT*.007;vec3 e=vec3(cos(a)*d.x-sin(a)*d.z,d.y,sin(a)*d.x+cos(a)*d.z),f=vec3(cos(b)*d.x-sin(b)*d.z,-d.y,sin(b)*d.x+cos(b)*d.z);
float n=texture2D(nz,ll(e)).a*.66+texture2D(nz,ll(f)*vec2(2.,2.)).a*.26+texture2D(nz,ll(e)*vec2(6.,6.)).g*.16;float lat=abs(d.y);n+=.07*cos(lat*16.)-.03;
float t=mix(.86,.2,cover);float al=smoothstep(t,t+.24,n)*(.9+.1*cover);vec3 N=normalize(vN),V=normalize(cameraPosition-vW);float nl=dot(N,sd),day=smoothstep(-.12,.3,nl);
vec3 w=mix(vec3(1.),atm*1.15,haze*.55);vec3 c=w*(max(nl,0.)*1.75*lum*(.72+.42*n)+.05*day+.004);c=mix(c,atm*day*lum,pow(1.-max(dot(N,V),0.),2.5)*.6);
gl_FragColor=vec4(c,al*(.2+.8*day));
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` })); earth.add(clouds);
const glow = new THREE.Mesh(new THREE.SphereGeometry(13.4, 48, 32), new THREE.ShaderMaterial({ uniforms: { sd: EU.sd, atm: EU.atm, k: { value: 1 } }, side: THREE.BackSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: VS, fragmentShader: `precision highp float;varying vec3 vL,vN,vW;uniform vec3 sd,atm;uniform float k;
void main(){vec3 r=normalize(vW-cameraPosition);float t=-dot(cameraPosition,r);vec3 p=cameraPosition+r*t;float b=length(p);float g=exp(-max(b-9.95,0.)/.62)*smoothstep(13.3,11.2,b);float s=smoothstep(-.35,.6,dot(p/b,sd));gl_FragColor=vec4(atm*g*s*1.15*k,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` })); space.add(glow);
// 太陽（大きさは強調。ふくらむ割合は計算どおり）
const sunG = new THREE.Group(); sunG.position.copy(SUNP); space.add(sunG); const SR = narrow ? 1.9 : 2.7;
const sunM = new THREE.Mesh(new THREE.SphereGeometry(SR, 40, 28), new THREE.ShaderMaterial({ uniforms: { nz: NZ, uT: UT, k: { value: 1 } }, vertexShader: VS, fragmentShader: `precision highp float;varying vec3 vL,vN,vW;uniform sampler2D nz;uniform float uT,k;${GLSL}
void main(){vec3 d=normalize(vL);float a=uT*.03;vec3 e=vec3(cos(a)*d.x-sin(a)*d.z,d.y,sin(a)*d.x+cos(a)*d.z);float n=texture2D(nz,ll(e)*vec2(4.,4.)).g*.6+texture2D(nz,ll(e)*vec2(2.,2.)).b*.6;float f=max(dot(normalize(vN),normalize(cameraPosition-vW)),0.);
vec3 c=mix(C(1.,.5,.12),C(1.,.88,.52),pow(f,.65)*.7+n*.42)*(1.25+.45*(k-1.))*(.75+.5*n);gl_FragColor=vec4(c,1.);
#include <colorspace_fragment>
}` })); sunG.add(sunM);
const mkGlow = (c, s, o) => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: softTex, color: c, transparent: true, opacity: o, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, fog: false })); m.scale.setScalar(s); return m; };
const g1 = mkGlow(0xffc060, SR * 6, .75), g2 = mkGlow(0xff9a3c, SR * 15, .3); sunG.add(g1, g2);
// 月
const moonM = new THREE.Mesh(new THREE.SphereGeometry(narrow ? 1.05 : 1.35, 32, 22), new THREE.ShaderMaterial({ uniforms: { nz: NZ, sd: EU.sd }, vertexShader: VS, fragmentShader: `precision highp float;varying vec3 vL,vN,vW;uniform sampler2D nz;uniform vec3 sd;${GLSL}
void main(){vec2 u=ll(normalize(vL));float n=texture2D(nz,u).r*.6+texture2D(nz,u*vec2(5.,5.)).g*.4;vec3 c=mix(C(.42,.42,.44),C(.86,.84,.8),n)*(max(dot(normalize(vN),sd),0.)*2.3+.02);gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` })); space.add(moonM);
// おりる場所の目印
const pin = new THREE.Group(); { const m = new THREE.MeshBasicMaterial({ color: 0xff5a3c, toneMapped: false }), a = new THREE.Mesh(new THREE.ConeGeometry(.17, .95, 14), m), b = new THREE.Mesh(new THREE.SphereGeometry(.34, 18, 14), m), r = new THREE.Mesh(new THREE.RingGeometry(.5, .62, 32), new THREE.MeshBasicMaterial({ color: 0xffd9a0, transparent: true, side: THREE.DoubleSide, depthWrite: false, toneMapped: false })); a.rotation.x = -Math.PI / 2; a.position.z = .5; b.position.z = 1.2; r.position.z = .1; pin.add(a, b, r); pin.userData.r = r; earth.add(pin); }
const lSun = v.label('太陽', [0, 0, 0]), lMoon = v.label('月（近くに描いています）', [0, 0, 0], { sub: true }), lPin = v.label('ここにおりる', [0, 0, 0], { accent: true });

// ================= 地上 =================
const ground = new THREE.Group(); ground.visible = false; scene.add(ground);
const nse = (x, z) => Math.sin(x * .11 + 1.3) * Math.cos(z * .13 - .7) * .5 + Math.sin(x * .27 - z * .21) * .25 + Math.sin(x * .053 + z * .071 + 2) * .6;
const gs = (x, z, x0, z0, a, b) => Math.exp(-(((x - x0) / a) ** 2) - ((z - z0) / b) ** 2);
const slope = z => { const d = z + 14; return d >= 0 ? Math.min(d * .055, 2.4 + d * .012) : d > -60 ? d * .05 : Math.max(-3 + (d + 60) * .035, -13); };
function H(x, z) { const vil = gs(x, z, 21, -13, 11, 9) * 2.1; const o = smooth(6, 26, Math.abs(x - 1)) + smooth(-20, -120, z) * .6; return slope(z) + vil + gs(x, z, 78, -62, 34, 30) * 17 + gs(x, z, 46, -30, 16, 20) * 4 + gs(x, z, -62, -22, 30, 32) * 12 + gs(x, z, -120, -120, 60, 60) * 22 + nse(x, z) * .55 * o + nse(x * 5, z * 5) * .05; }
const UN = 112, UB = 86, UF = 24, gridGeo = () => { const nx = UN + 1, nz = UB + UF + 1, pos = new Float32Array(nx * nz * 3), ah = new Float32Array(nx * nz), idx = []; let k = 0;
  for (let j = 0; j < nz; j++) { const w = j - UF, z = w <= 0 ? -10 - w / UF * 54 : -10 - Math.pow(w / UB, 1.75) * 900; for (let i = 0; i < nx; i++) { const u = i / UN * 2 - 1, x = Math.sign(u) * Math.pow(Math.abs(u), 1.8) * 520; pos[k * 3] = x; pos[k * 3 + 2] = z; ah[k] = pos[k * 3 + 1] = H(x, z); k++; } }
  for (let j = 0; j < nz - 1; j++) for (let i = 0; i < nx - 1; i++) { const a = j * nx + i; idx.push(a, a + 1, a + nx, a + 1, a + nx + 1, a + nx); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('aH', new THREE.BufferAttribute(ah, 1)); g.setIndex(idx); return g; };
const GU = { nz: NZ, uT: UT, uVeg: { value: 1 }, uDry: { value: 0 }, uMat: { value: 0 }, uLev: { value: 0 }, uGone: { value: 0 }, uInl: { value: 0 }, uDC: { value: SC.dry } };
const terrGeo = gridGeo(); terrGeo.computeVertexNormals();
const terrM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .95 });
terrM.onBeforeCompile = s => { Object.assign(s.uniforms, GU);
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;varying vec3 vNo;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP=position;vNo=normal;');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vP;varying vec3 vNo;uniform sampler2D nz;uniform float uVeg,uDry,uMat,uLev,uGone,uInl,uT;uniform vec3 uDC;vec3 C(float r,float g,float b){return pow(vec3(r,g,b),vec3(2.2));}`)
  .replace('#include <color_fragment>', `vec2 w=vP.xz;vec4 a=texture2D(nz,w*.0061),b=texture2D(nz,w*.041),c=texture2D(nz,w*.23);float h=vP.y+(b.r-.5)*.5;
  vec3 sand=mix(C(.86,.77,.58),C(.94,.87,.71),b.g);sand=mix(sand,uDC*1.12,uDry*.75);sand*=.93+.14*c.g;
  vec3 grass=mix(C(.24,.4,.15),C(.5,.56,.24),b.g*.6+a.r*.4);vec3 dryg=mix(C(.72,.63,.36),uDC,uDry*.55);
  vec3 lnd=mix(dryg,grass,smoothstep(.15,.75,uVeg*1.15-b.r*.35));lnd=mix(uDC*(.72+.5*b.g),lnd,smoothstep(.0,.3,uVeg));lnd*=.86+.28*c.r;
  vec3 col=mix(sand,lnd,smoothstep(1.,1.9,h+(c.g-.5)*.5));col=mix(col,mix(uDC*.6,C(.45,.41,.36),.45)*(.7+.6*b.b),smoothstep(.86,.7,vNo.y));
  float wet=smoothstep(.55,.0,vP.y-uLev)*(1.-uGone);col*=1.-.42*wet;
  float bed=smoothstep(-.1,-1.4,vP.y);vec3 mud=mix(C(.5,.42,.32),C(.36,.33,.26),b.g);float cr=smoothstep(.55,.74,texture2D(nz,w*.017).b)*.5+smoothstep(.5,.75,texture2D(nz,w*.065).b)*.7;vec3 salt=mix(C(.95,.92,.86),uDC*1.05,smoothstep(.35,.8,a.g)*.7);salt=mix(salt,salt*vec3(.52,.43,.34),clamp(cr,0.,1.)*.75);salt*=.9+.2*c.g;salt=mix(salt,mix(C(.88,.84,.76),uDC,.38)*(.95+.1*a.b),.82*smoothstep(18.,85.,length(w)));salt=mix(salt,mix(sand,lnd,.55+.3*a.g),uInl);
  col=mix(col,mix(mud,salt,uGone),bed);
  float mm=uMat*smoothstep(.5,.72,b.r+(c.g-.5)*.4)*smoothstep(1.9,.5,vP.y)*smoothstep(-.9,-.1,vP.y);col=mix(col,mix(C(.32,.45,.2),C(.5,.27,.42),smoothstep(.4,.6,a.g+b.g*.3)),mm*.85);
  diffuseColor.rgb*=col;`); };
const terr = new THREE.Mesh(terrGeo, terrM); terr.receiveShadow = true; ground.add(terr);
// 空と海で同じ「空の色」を使う
const SK = { nz: NZ, uT: UT, zen: { value: SC.zen }, hor: { value: SC.hor }, sun: { value: new THREE.Vector3(0, 1, 0) }, moon: { value: new THREE.Vector3(0, -1, 0) }, lum: { value: 1 }, sr: { value: .021 }, mr: { value: .021 }, cover: { value: .5 }, haze: { value: 0 }, day: { value: 1 }, dusk: { value: 0 }, uLev: { value: 0 }, seaC: { value: SC.sea }, fogC: { value: new THREE.Color() }, fogF: { value: 1300 }, murk: { value: 0 } };
const SKY = `uniform sampler2D nz;uniform vec3 zen,hor,sun,moon,seaC,fogC;uniform float lum,sr,mr,cover,haze,day,dusk,uT,uLev,fogF,murk;${GLSL}
vec3 sky(vec3 d){float y=max(d.y,0.);vec3 c=mix(hor,zen,pow(y,.31)*(1.-haze*.5))*day*(.8+.3*(lum-1.));c+=vec3(.010,.016,.040)*(1.-day)*(1.2-y)*mix(vec3(1.),vec3(1.6,1.2,.7),haze);
float a=max(dot(normalize(d.xz+1e-4),normalize(sun.xz+1e-4)),0.);vec3 du=mix(vec3(1.75,.42,.07),vec3(1.05,.34,.36),smoothstep(0.,.35,y));c+=du*dusk*exp(-y*4.2)*(.16+.84*pow(a,3.));
float s=max(dot(d,sun),0.);c+=vec3(1.,.8,.5)*(pow(s,60.)*.35+pow(s,7.)*.05*(1.+haze*2.))*lum*smoothstep(-.12,.1,sun.y);return c;}`;
const dome = new THREE.Mesh(new THREE.SphereGeometry(1900, 40, 24), new THREE.ShaderMaterial({ uniforms: SK, side: THREE.BackSide, depthWrite: false, transparent: true, vertexShader: 'varying vec3 vD;void main(){vD=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `precision highp float;varying vec3 vD;${SKY}
void main(){vec3 d=normalize(vD);vec3 c=sky(d);float al=mix(.0,1.,clamp(day*1.4+dusk*.6+murk,0.,1.));
float cs=0.;if(d.y>.005){vec2 p=d.xz/(d.y+.16)*.085;cs=texture2D(nz,p+vec2(uT*.0016,0.)).a*.62+texture2D(nz,p*2.7+vec2(uT*.0028,.3)).g*.3+texture2D(nz,p*.7+.4).r*.18;float t=mix(.84,.3,cover);cs=smoothstep(t,t+.3,cs)*smoothstep(.0,.14,d.y);
vec3 cc=mix(hor*1.02,vec3(1.),.55*(1.-haze))*day*1.02+vec3(1.1,.42,.2)*dusk*.75+vec3(.012,.016,.03);cc*=.82+.3*texture2D(nz,p*1.3+.2).r;c=mix(c,cc,cs*.88);}
float hide=1.-cs*.8;
// 太陽
float sa=acos(clamp(dot(d,sun),-1.,1.));float sD=smoothstep(sr*1.06,sr*.94,sa);c+=vec3(1.,.72,.34)*exp(-max(sa-sr,0.)*17.)*.75*lum*(.35+.65*hide)*step(-.03,d.y);c=mix(c,vec3(4.6,4.1,2.9)*lum,sD*mix(1.,.6,max(cs,haze*.4)));
// 月（満月のころ）
float ma=acos(clamp(dot(d,moon),-1.,1.));if(ma<mr*1.05&&d.y>-.02){vec3 r=normalize(cross(vec3(0.,1.,0.),moon)),u=cross(moon,r);vec2 q=vec2(dot(d,r),dot(d,u))/sin(mr);float f=texture2D(nz,q*.12+.31).r*.7+texture2D(nz,q*.5+.1).g*.3;float mD=smoothstep(1.03,.96,length(q));vec3 mc=mix(vec3(.42,.42,.45),vec3(1.15,1.12,1.02),smoothstep(.2,.72,f));c=mix(c,mc,mD*(1.-day*.75)*hide);al=max(al,mD);}
c+=vec3(.55,.6,.7)*exp(-max(ma-mr,0.)*32.)*.2*(1.-day)*hide;
gl_FragColor=vec4(c,max(al,cs));
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` })); dome.renderOrder = -5; dome.frustumCulled = false; ground.add(dome); stars.renderOrder = -9;
const seaGeo = gridGeo(); { const p = seaGeo.attributes.position; for (let i = 0; i < p.count; i++) p.array[i * 3 + 1] = 0; }
const sea = new THREE.Mesh(seaGeo, new THREE.ShaderMaterial({ uniforms: SK, transparent: true, vertexShader: 'attribute float aH;varying float vH;varying vec3 vW;void main(){vH=aH;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}', fragmentShader: `precision highp float;varying vec3 vW;varying float vH;${SKY}
float hh(vec2 p){return texture2D(nz,p*.021+vec2(uT*.0040,uT*.0031)).r+texture2D(nz,p*.063+vec2(-uT*.006,uT*.007)).g*.42+texture2D(nz,p*.17+vec2(uT*.011,-uT*.009)).g*.17;}
void main(){float dep=uLev-vH;if(dep<-.05)discard;float dist=length(cameraPosition-vW);vec2 p=vW.xz;float e=.6+dist*.012;float h0=hh(p);float k=2.1/(1.+dist*.035);vec3 N=normalize(vec3(-(hh(p+vec2(e,0.))-h0)/e*k,1.,-(hh(p+vec2(0.,e))-h0)/e*k));
vec3 V=normalize(cameraPosition-vW),R=reflect(-V,N);R.y=abs(R.y);float F=.03+.9*pow(1.-max(dot(N,V),0.),4.5);
float li=day*(1.+.4*(lum-1.))+.03+dusk*.12;vec3 body=mix(seaC*2.2+C(.05,.24,.24),seaC,smoothstep(.1,4.5,dep))*li;vec3 c=mix(body,sky(R),min(F,.92));
float sp=pow(max(dot(R,sun),0.),220.);c+=vec3(1.3,1.,.65)*sp*2.2*lum*smoothstep(-.05,.06,sun.y);c+=vec3(.7,.78,.95)*pow(max(dot(R,moon),0.),160.)*.8*(1.-day)*smoothstep(0.,.05,moon.y);
float wob=texture2D(nz,p*.05).r;float ph=dep*3.6+uT*.55+wob*5.;float fo=smoothstep(.72,.98,sin(ph))*smoothstep(1.35,.1,dep);fo=max(fo,smoothstep(.16,.02,dep+(wob-.5)*.14));fo*=.55+.6*texture2D(nz,p*.4+uT*.004).g;c=mix(c,vec3(1.)*(day*.95+.04+dusk*.35),clamp(fo,0.,1.)*.85);
float fg=smoothstep(40.,fogF,dist);c=mix(c,fogC,fg);gl_FragColor=vec4(c,clamp(smoothstep(-.03,.5,dep)*.94+fo*.5,0.,1.));
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` })); sea.renderOrder = 2; ground.add(sea);
// 遠い山
const vn = (x, z) => { const h = (a, b) => { const q = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return q - Math.floor(q); }, i = Math.floor(x), j = Math.floor(z), f = x - i, g = z - j, u = f * f * (3 - 2 * f), w = g * g * (3 - 2 * g); return lerp(lerp(h(i, j), h(i + 1, j), u), lerp(h(i, j + 1), h(i + 1, j + 1), u), w); };
const ridge = (x, z) => { let s = 0, a = .55, f = 1; for (let k = 0; k < 4; k++) { const q = 1 - Math.abs(2 * vn(x * f + k * 17, z * f + k * 9) - 1); s += a * q * q; f *= 2.1; a *= .48; } return s; };
const range = (a0, a1, R, hMax, sd) => { const n = 84, m = 13, pos = [], cl = [], idx = [], lo = srgb('#7f8f86'), hi = srgb('#ffffff'), t = new THREE.Color(); for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) { const u = i / n, v2 = j / m, a = lerp(a0, a1, u), r = R + v2 * hMax * 3.4, x = Math.sin(a) * r, z = -Math.cos(a) * r, env = Math.pow(Math.sin(Math.PI * u), .55) * Math.sin(Math.PI * Math.min(1, v2 * .8 + .03)), h = Math.max(-14, -14 + env * (14 + hMax * (.18 + 1.05 * ridge(x / 150 + sd, z / 150 - sd)))); pos.push(x, h, z); t.copy(lo).lerp(hi, clamp(h / hMax)); cl.push(t.r, t.g, t.b); if (i < n && j < m) { const b = j * (n + 1) + i; idx.push(b, b + 1, b + n + 1, b + 1, b + n + 2, b + n + 1); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(cl, 3)); g.setIndex(idx); g.computeVertexNormals(); return g; };
const mtM = new THREE.MeshStandardMaterial({ color: 0x5d7a55, roughness: 1, side: THREE.DoubleSide, vertexColors: true });
const mtL = new THREE.Mesh(range(-1.9, -.42, 600, 105, 1.7), mtM), mtR = new THREE.Mesh(range(.5, 1.9, 660, 90, 4.2), mtM), mtC = new THREE.Mesh(range(-.9, .9, 470, 120, 2.9), mtM); ground.add(mtL, mtR, mtC);
// 頂点の色つきで1つにまとめる（同じ形をたくさん置いても軽い）
function merge(list) { const P = [], N = [], K = []; for (const [g, c, m, c2] of list) { const q = g.index ? g.toNonIndexed() : g.clone(); if (m) q.applyMatrix4(m); q.computeBoundingBox(); const b = q.boundingBox, a = srgb(c), z = srgb(c2 || c), p = q.attributes.position, t = new THREE.Color(); P.push(...p.array); N.push(...q.attributes.normal.array); for (let i = 0; i < p.count; i++) { t.copy(a).lerp(z, clamp((p.getY(i) - b.min.y) / (b.max.y - b.min.y + 1e-6))); K.push(t.r, t.g, t.b); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); return g; }
const TM = (x, y, z, sx = 1, sy = sx, sz = sx, rx = 0, ry = 0, rz = 0) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(sx, sy, sz));
const lump = (() => { const g = new THREE.IcosahedronGeometry(1, 1).toNonIndexed(), p = g.attributes.position, t = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { t.fromBufferAttribute(p, i); const k = 1 + .13 * Math.sin(t.x * 5.1 + t.y * 3) * Math.cos(t.z * 4.7 + 1) + .07 * Math.sin(t.y * 9 + t.x * 7); t.multiplyScalar(k); p.setXYZ(i, t.x, t.y, t.z); } g.computeVertexNormals(); const n = g.attributes.normal; for (let i = 0; i < p.count; i++) { t.fromBufferAttribute(p, i).normalize(); n.setXYZ(i, t.x, t.y, t.z); } return g; })();
const sway = m => { m.onBeforeCompile = s => { s.uniforms.uT = UT; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uT;').replace('#include <begin_vertex>', '#include <begin_vertex>\n#ifdef USE_INSTANCING\ntransformed.x+=sin(uT*1.3+instanceMatrix[3].x*.7+instanceMatrix[3].z)*.018*transformed.y*transformed.y;\n#endif'); }; return m; };
const vm = () => sway(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9, side: THREE.DoubleSide }));
const treeG = merge([[new THREE.CylinderGeometry(.09, .17, 2.2, 7), '#5f4630', TM(0, 1.1, 0), '#7a5b3e'], [lump, '#2c5220', TM(0, 3, 0, 1.25, 1.05, 1.2), '#6f9a3e'], [lump, '#2b4f20', TM(.85, 2.45, .25, .85, .7, .8, 0, 1), '#648f3a'], [lump, '#2b4f20', TM(-.8, 2.55, -.2, .82, .72, .85, 0, 2), '#6a953c'], [lump, '#30591f', TM(.1, 3.75, -.1, .8, .7, .8, 0, .5), '#86ad4a']]);
const blade = new THREE.ConeGeometry(.035, 1, 4), grassG = merge(Array.from({ length: 9 }, (_, i) => { const a = i * 2.4, r = .05 + (i % 3) * .05; return [blade, '#4c6b27', TM(Math.cos(a) * r, .42, Math.sin(a) * r, 1, .7 + (i % 4) * .12, 1, Math.sin(a) * .38, 0, -Math.cos(a) * .38), '#a9bf5c']; }));
const futG = merge([[new THREE.CylinderGeometry(.16, .32, 1.9, 9), '#6c7a4a', TM(0, .95, 0), '#8f9b5f'], [new THREE.SphereGeometry(1, 13, 6), '#3d6a5c', TM(0, 1.95, 0, 1.25, .16, 1.25), '#79a985'], [new THREE.SphereGeometry(1, 12, 6), '#3d6a5c', TM(.08, 2.4, 0, .85, .13, .85, 0, 0, .06), '#8fbb8c'], [new THREE.SphereGeometry(1, 10, 6), '#4b7a63', TM(0, 2.78, .04, .45, .12, .45), '#b9d39a'], ...Array.from({ length: 6 }, (_, i) => [new THREE.ConeGeometry(.12, .8, 6), '#4f7a5a', TM(Math.cos(i * 1.05) * .38, .28, Math.sin(i * 1.05) * .38, 1, 1, 1, Math.sin(i * 1.05) * 1, 0, -Math.cos(i * 1.05) * 1), '#a8b86a'])]);
const inst = (g, n, place, shadow = true, hMin = .75) => { const m = new THREE.InstancedMesh(g, vm(), n), D = []; m.castShadow = shadow; m.receiveShadow = true; m.frustumCulled = false; const c = new THREE.Color(); let guard = 0; while (D.length < n && guard++ < n * 60) { const q = place(rnd); if (!q) continue; const [x, z, s] = q, h = H(x, z); if (h < hMin || Math.hypot(x - 21, z + 11) < 11 && hMin > .7) continue; D.push({ x, y: h - .06, z, s, r: rnd(), a: rnd() * 6.28 }); m.setColorAt(D.length - 1, c.setRGB(.82 + rnd() * .3, .85 + rnd() * .25, .8 + rnd() * .25)); } D.sort((a, b) => a.r - b.r); ground.add(m); return { m, D, last: -1 }; };
const trees = inst(treeG, 74, r => { const k = r(); return k < .5 ? [-9 - r() * 60, -30 + r() * 44, 1 + r() * .8] : k < .9 ? [42 + r() * 70, -92 + r() * 62, 1 + r() * .9] : [13 + r() * 8, 7 + r() * 9, .9 + r() * .4]; });
const futs = inst(futG, 56, r => { const k = r(); return k < .3 ? [(r() < .5 ? -1 : 1) * (4.6 + r() * 6), -12.5 + r() * 7, .6 + r() * .7] : k < .65 ? [-7 - r() * 45, -14 + r() * 26, .7 + r() * .9] : [9 + r() * 48, -12 + r() * 26, .7 + r() * .9]; }, true, .16);
const grasses = inst(grassG, 460, r => { const s = r() < .5 ? -1 : 1; return [s * (4.2 + Math.pow(r(), 1.6) * 34), -6 + r() * 22, .5 + r() * .75]; }, false);
const tmpM = new THREE.Matrix4(), tq = new THREE.Quaternion(), tv = new THREE.Vector3(), ts = new THREE.Vector3();
function setInst(o, k, scaleBy = 1) { const key = Math.round(k * 200) + scaleBy * 7; if (o.last === key) return; o.last = key; o.D.forEach((d, i) => { const g = smooth(d.r - .12, d.r + .02, k * 1.14) * scaleBy, s = Math.max(.0001, d.s * g); tmpM.compose(tv.set(d.x, d.y, d.z), tq.setFromAxisAngle(Y, d.a), ts.set(s, s, s)); o.m.setMatrixAt(i, tmpM); }); o.m.count = o.D.filter(d => d.r - .12 < k * 1.14).length; o.m.instanceMatrix.needsUpdate = true; o.m.visible = k > .003; }
// 町・灯台・小舟（「今」だけ）
const town = new THREE.Group(); ground.add(town); const lamps = [];
[[13.5, -7, .5], [17, -11, -.2], [21.5, -14, .2], [26, -12, .5], [19, -5.5, -.4], [24, -7.5, .1], [30, -8, .4]].forEach(([x, z, r], i) => { const h = house({ wall: [0xf3ead9, 0xe8dccb, 0xf6f1e6, 0xdfe6e6][i % 4], roof: [0xb65b45, 0x4c6a80, 0x8a5a44, 0x3f5f5a][i % 4], s: 1 }); h.scale.setScalar(1.9 + (i % 3) * .25); h.position.set(x, H(x, z) - .15, z); h.rotation.y = r; town.add(h); const g = mkGlow(0xffb757, 5, 0); g.position.set(x - .3, H(x, z) + 1.6, z + 2.2); town.add(g); lamps.push(g); });
const lh = new THREE.Group(); { const b = (r0, r1, h, y, c) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r0, r1, h, 20), new THREE.MeshStandardMaterial({ color: c, roughness: .6 })); m.position.y = y; m.castShadow = true; lh.add(m); }; b(1.25, 1.5, 3, 1.5, 0xf6f4ee); b(1.1, 1.25, 2.4, 4.2, 0xc4442b); b(.95, 1.1, 2.6, 6.7, 0xf6f4ee); b(1.3, 1.3, .25, 8.1, 0x37424c); b(.75, .75, 1.3, 8.9, 0xffe9ae); b(.1, 1, .9, 10, 0xc4442b); lh.position.set(70, H(70, -66) - .3, -66); town.add(lh); }
const beam = new THREE.Mesh(new THREE.ConeGeometry(7, 95, 24, 1, true).translate(0, -47.5, 0).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xffeebb, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); beam.position.y = 8.9; lh.add(beam);
const boat = new THREE.Group(); { const m = c => new THREE.MeshStandardMaterial({ color: c, roughness: .6 }), s = new THREE.Shape(); s.moveTo(-2.6, .7); s.lineTo(2.9, .9); s.quadraticCurveTo(2.2, -.35, 1.5, -.4); s.lineTo(-2.1, -.4); s.closePath(); const h = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 1.5, bevelEnabled: true, bevelSize: .12, bevelThickness: .2, bevelSegments: 2 }).translate(0, 0, -.75), m(0xf4f1ea)); const c = new THREE.Mesh(new THREE.BoxGeometry(1.5, 1.1, 1.1), m(0x2c6b86)); c.position.set(-.6, 1.3, 0); const mast = new THREE.Mesh(new THREE.CylinderGeometry(.05, .05, 2.2), m(0x6a4d33)); mast.position.set(.7, 1.7, 0); boat.add(h, c, mast); boat.position.set(-13, 0, -52); boat.rotation.y = .5; town.add(boat); }
// 湯気
const steams = Array.from({ length: narrow ? 16 : 24 }, (_, i) => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: softTex, color: 0xffffff, transparent: true, opacity: 0, depthWrite: false })); m.userData = { x: -70 + rnd() * 140, z: -22 - rnd() * 90, o: rnd(), s: 9 + rnd() * 15 }; m.renderOrder = 4; ground.add(m); return m; });
// たんけん隊・温度計・ドーム
const base = new THREE.Group(), PY = H(-.4, -4.4); base.position.set(-.4, PY, -4.4); ground.add(base);
const me = person({ h: 1.7, shirt: 0xe8742c, pants: 0x34506b }), kid = person({ h: 1.2, shirt: 0xf2c230, pants: 0x3c5a50, child: true }); me.position.set(-1.0, 0, 0); kid.position.set(.15, 0, .25); base.add(me, kid);
const th = thermo({ h: 2.3 }); th.position.set(1.65, .16, -.1); base.add(th); th.children[0].visible = false; { const c = document.createElement('canvas'); c.width = 160; c.height = 400; const g = c.getContext('2d'); g.fillStyle = '#fbf8f0'; g.fillRect(0, 0, 160, 400); g.fillStyle = '#d5dcdf'; g.fillRect(66, 22, 28, 330); g.fillStyle = '#26323a'; g.font = '900 27px sans-serif'; for (let q = 0; q <= 10; q++) { const y = 356 - (q + 1) / 11 * 334; g.fillRect(98, y - 1.5, q % 5 ? 12 : 22, 3); if (q % 5 === 0) g.fillText(q * 10, q === 10 ? 4 : 18, y + 10); } const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; const b = new THREE.Mesh(new THREE.BoxGeometry(1.02, 2.5, .1), [0, 1, 2, 3, 4, 5].map(i => new THREE.MeshStandardMaterial(i === 4 ? { map: tx, roughness: .7 } : { color: 0xb9c4c8 }))); b.position.set(1.65, 1.38, -.3); b.castShadow = true; base.add(b); } { const p = new THREE.Mesh(new THREE.CylinderGeometry(.5, .56, .14, 28), new THREE.MeshStandardMaterial({ color: 0x46606c })); p.position.set(1.65, .06, -.2); p.receiveShadow = p.castShadow = true; base.add(p); }
const domeB = new THREE.Group(); { const R = 3, g = new THREE.Mesh(new THREE.SphereGeometry(R, 40, 16, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { o: { value: 1 } }, vertexShader: VS, fragmentShader: 'varying vec3 vL,vN,vW;void main(){float f=pow(1.-abs(dot(normalize(vN),normalize(cameraPosition-vW))),2.2);gl_FragColor=vec4(.8,.95,1.,.05+f*.5);}' })); g.renderOrder = 6; const mm = new THREE.MeshStandardMaterial({ color: 0xe9eef0, roughness: .35, metalness: .3 }), r = new THREE.Mesh(new THREE.TorusGeometry(R, .13, 12, 60).rotateX(Math.PI / 2), mm); r.position.y = .08; r.castShadow = true; domeB.add(g, r); for (let i = 0; i < 3; i++) { const a = new THREE.Mesh(new THREE.TorusGeometry(R, .035, 8, 40, Math.PI), mm); a.rotation.y = i * Math.PI / 3; domeB.add(a); } const fl = new THREE.Mesh(new THREE.CylinderGeometry(R, R, .1, 48), new THREE.MeshStandardMaterial({ color: 0xaeb9bb, roughness: .8 })); fl.receiveShadow = true; fl.position.y = .0; domeB.add(fl); domeB.position.set(.2, .02, 0); base.add(domeB); }
const lamp = new THREE.PointLight(0xffc27a, 0, 16, 1.6); lamp.position.set(.9, 1.1, 1.2); base.add(lamp); const lampB = new THREE.Mesh(new THREE.SphereGeometry(.13, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffdf9a, toneMapped: false })); lampB.position.set(.95, .3, 1.1); base.add(lampB); const lampG = mkGlow(0xffb95e, 1.8, 0); lampG.position.copy(lampB.position); base.add(lampG);
const lT = v.label('気温', [1.25, PY + 2.95, -4.6], { accent: true }), lGS = v.label('太陽', [0, 0, 0]), lGM = v.label('月', [0, 0, 0]), lG1 = v.label('', [0, 0, 0]);
const sC = v.sun.shadow.camera; sC.left = -26; sC.right = 26; sC.top = 26; sC.bottom = -26; sC.near = 1; sC.far = 160; v.sun.shadow.normalBias = .06; v.sun.shadow.bias = -.0006;
scene.fog = new THREE.Fog(0xbfdcf0, 40, 1300);

// ================= 場面の切りかえ =================
let mode = 'space', busy = false, spin = -1.6, spinK = 1, tilt0 = 0; const flash = $('juFlash');
const sd = new THREE.Vector3(), md = new THREE.Vector3(), sunPath = (u, o) => { const a = (u - .5) * Math.PI * 2; return o.set(Math.sin(a) * .77, Math.cos(a) * (narrow ? .235 : .27) + .015, -(.64 + .36 * Math.abs(Math.cos(a)))).normalize(); };
const panTo = u => { sunPath(u, sd); sunPath((u + .53) % 1, md); const w = smooth(-.12, .04, sd.y); return -lerp(Math.atan2(md.x, -md.z), Math.atan2(sd.x, -sd.z), w) * (narrow ? .74 : .5); };
const GV = () => ({ tgt: [.25, PY + (narrow ? 2.1 : 1.95), -5.6], dist: narrow ? 6 : 8, th: panTo(JU.u), ph: .045 }); let dragT = -99; const LBL = () => 900 * 2 * Math.tan(23 * Math.PI / 180) / Math.max(200, el.clientHeight) * 32;
const put = o => { cam.tgt.set(...o.tgt); cam.dist = o.dist; cam.th = o.th; cam.ph = o.ph; goal.tgt.copy(cam.tgt); goal.dist = o.dist; goal.th = o.th; goal.ph = o.ph; };
const now = () => ({ tgt: cam.tgt.toArray(), dist: cam.dist, th: cam.th, ph: cam.ph }), mix = (a, b, k) => ({ tgt: a.tgt.map((x, i) => lerp(x, b.tgt[i], k)), dist: lerp(a.dist, b.dist, k), th: lerp(a.th, b.th, k), ph: lerp(a.ph, b.ph, k) });
const fl = o => { flash.style.opacity = o; };
function show(m) { mode = m; JU.mode = m; const g = m === 'ground'; space.visible = !g; ground.visible = g; camera.fov = g ? 46 : 35; camera.updateProjectionMatrix(); for (const l of [lSun, lMoon, lPin]) l.show = !g; for (const l of [lT, lGS, lGM]) l.show = g; lG1.show = false; JU.emit('mode'); }
const homeW = new THREE.Vector3();
JU.land = () => { if (busy || mode !== 'space') return; busy = true; JU.busy = true; JU.emit('mode'); lPin.show = lMoon.show = false; flash.style.background = '#' + SC.hor.getHexString();
  const a = now(), lon = Math.atan2(HOME2.x, HOME2.z), want = .42 - lon; let d = (want - spin) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; const s0 = spin; spinK = 0;
  const T1 = REDUCE ? .2 : 2.6;
  A.run(T1, (k, r) => { pin.visible = r < .45; spin = s0 + d * Math.min(1, k * 1.35); earth.rotation.y = spin; earth.updateWorldMatrix(true, false); homeW.copy(HOME2).applyMatrix4(earth.matrixWorld).normalize(); const b = { tgt: homeW.clone().multiplyScalar(9.4).toArray(), dist: 2.2, th: Math.atan2(homeW.x, homeW.z), ph: Math.asin(homeW.y) }, q = mix(a, b, k); q.dist = Math.exp(lerp(Math.log(a.dist), Math.log(2.2), k)); put(q); fl(smooth(.62, .97, r)); }, { e: ease.io, done: () => {
    JU.u = .24; show('ground'); const g = GV(), hi = { tgt: [0, 40, -160], dist: 230, th: .5, ph: .62 }; put(REDUCE ? g : hi); A.run(REDUCE ? .3 : 3.4, (k, r) => { if (!REDUCE) { const q = mix(hi, g, k); q.dist = Math.exp(lerp(Math.log(230), Math.log(g.dist), k)); put(q); } fl(1 - smooth(0, .3, r)); }, { e: ease.out, done: () => { busy = JU.busy = false; put(g); JU.emit('mode'); } }); } }); };
JU.lift = () => { if (busy || mode !== 'ground') return; busy = JU.busy = true; JU.emit('mode'); flash.style.background = '#' + SC.hor.getHexString(); const a = now(), hi = { tgt: [0, 90, -160], dist: 240, th: .4, ph: .8 };
  A.run(REDUCE ? .2 : 1.8, (k, r) => { if (!REDUCE) put(mix(a, hi, k)); fl(smooth(.55, 1, r)); }, { e: ease.in, done: () => { show('space'); pin.visible = true; spinK = 1; const b = { ...now(), tgt: [0, narrow ? -.5 : 0, 0], dist: 14, th: .42, ph: .5 }, c = { tgt: b.tgt, dist: SPD, th: .1, ph: .12 }; put(REDUCE ? c : b); A.run(REDUCE ? .3 : 1.9, (k, r) => { if (!REDUCE) put(mix(b, c, k)); fl(1 - smooth(0, .4, r)); }, { e: ease.out, done: () => { busy = JU.busy = false; JU.emit('mode'); } }); } }); };
const HOME2 = new THREE.Vector3().copy(HOME);

// ================= 毎フレーム =================
const col = new THREE.Color(), nightC = new THREE.Color(.012, .018, .04), dayC = new THREE.Color(0xfff3df), duskC = new THREE.Color(0xff9a55), moonC = new THREE.Color(0x9db4e6);
let firstK = 0, seek = 0; const camW = new THREE.Vector3(); let applied = '';
v.onFrame((t, dt) => {
  UT.value += dt; JU.tick(dt);
  const e0 = JU.early ? 1 : 0, u0 = JU.ult ? 1 : 0; earlyK += clamp(e0 - earlyK, -dt * 1.4, dt * 1.4); ultK += clamp(u0 - ultK, -dt * .9, dt * .9); const dp = JU.p - sp; sp += Math.abs(dp) < .002 ? dp : dp * (1 - Math.pow(.0009, dt));
  const key = sp.toFixed(4) + earlyK.toFixed(3) + ultK.toFixed(3); if (key !== applied) { applied = key; apply(); }
  if (mode === 'space') frameSpace(t, dt); else frameGround(t, dt);
});
function apply() { style(sp); plates(sp, ultK); HOME2.copy(HOME).applyQuaternion(qs[7]);
  EU.sea.value = S.sea; EU.ice.value = S.ice; EU.dry.value = S.dry; EU.green.value = smooth(-.05, .5, Math.max(S.tree, S.grass * .8, S.fut * .75)); EU.mats.value = S.mats; EU.town.value = S.town; EU.lum.value = .82 + .18 * S.lum; EU.haze.value = S.haze; EU.cover.value = S.cloud;
  sunG.scale.setScalar(S.rad); sunM.material.uniforms.k.value = S.lum; g1.material.opacity = .62 * Math.pow(S.lum, .8); g2.scale.setScalar(SR * (12 + 5 * S.lum)); g2.material.opacity = .22 + .12 * S.lum;
  pin.position.copy(HOME2).multiplyScalar(10.05); pin.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), HOME2);
  const lev = lerp(0, -14, S.inland) - (1 - S.sea) * 16; SK.uLev.value = GU.uLev.value = lev; sea.position.y = lev; sea.visible = lev > -13.2; GU.uGone.value = Math.max(smooth(1, .55, S.sea), S.inland);
  GU.uVeg.value = Math.max(S.tree, S.grass, S.fut * .7) * (1 - S.inland * .5); GU.uDry.value = S.dry; GU.uMat.value = S.mats; GU.uInl.value = clamp(S.inland * 1.2);
  setInst(trees, S.tree); setInst(grasses, S.grass); setInst(futs, S.fut);
  town.visible = S.town > .01; town.children.forEach(c => { if (!c.isSprite) { const s0 = c.userData.s0 || (c.userData.s0 = c.scale.x); c.scale.setScalar(s0 * Math.max(.001, smooth(0, .6, S.town))); } });
  mtC.scale.y = Math.max(.02, S.inland * 1.15); mtC.visible = S.inland > .03; mtM.color.set(0x5f7d58).lerp(SC.dry, clamp(S.dry * 1.1)).multiplyScalar(.82);
  SK.cover.value = clamp(S.cloud * .98 - .06); SK.haze.value = S.haze; SK.lum.value = S.lum; SK.murk.value = clamp(S.haze * .6 + S.steam * .35);
  const c = JU.calc(sp); SK.sr.value = .021 * c.sunApp; SK.mr.value = .021 * c.moonApp; }
function frameSpace(t, dt) {
  const day = JU.day(JU.T(sp)); if (Math.abs(JU.p - sp) > .003 || JU.auto || Math.abs((JU.ult ? 1 : 0) - ultK) > .02) seek = 1.6; const fl0 = [130, 124, lerp(112, 14, ultK), 44, 96, 104, 104], ia = Math.min(5, Math.floor(sp));
  if (!busy) { if (seek > 0 && firstK > .5) { seek -= dt; let d = (.12 - lerp(fl0[ia], fl0[ia + 1], sp - ia) * Math.PI / 180 - spin) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; spin += d * (1 - Math.exp(-dt * 1.9)); } else spin += dt * .13 * 24 / day * spinK * (REDUCE ? .25 : 1); } earth.rotation.y = spin; renderer.shadowMap.autoUpdate = false;
  if (firstK < 1 && !busy) { firstK = Math.min(1, firstK + dt / 3.2); const k = REDUCE ? 1 : ease.out(firstK); if (!el.classList.contains('drag')) { cam.dist = goal.dist = lerp(SPD * 2.1, SPD, k); cam.th = goal.th = lerp(.95, .1, k); cam.ph = goal.ph = lerp(.42, .12, k); } else firstK = 1; }
  if (mode === 'space' && !busy) goal.dist = Math.max(17, goal.dist);
  stars.quaternion.identity(); stars.position.set(0, 0, 0); const mr = (narrow ? 13.2 : 17.5) * (JU.calc(sp).moon / 384400), ma = t * .11 + .4; moonM.position.set(Math.cos(ma) * mr, Math.sin(ma) * 2.4 - (narrow ? 1 : 0), Math.sin(ma) * mr); moonM.rotation.y = -ma;
  glow.material.uniforms.k.value = lerp(1, .8, S.haze); const pr = pin.userData.r; pr.scale.setScalar(1 + (t * .9 % 1) * 1.4); pr.material.opacity = 1 - (t * .9 % 1);
  stars.material.opacity = 1; const f = 1 + Math.sin(t * 1.7) * .03; g1.scale.setScalar(SR * 6 * f);
  earth.updateWorldMatrix(true, false); homeW.copy(HOME2).multiplyScalar(11.6).applyMatrix4(earth.matrixWorld); lPin.at(homeW.x, homeW.y, homeW.z); const front = homeW.dot(camera.position) > 150; if (!busy) lPin.show = front && firstK > .6 && !JU.auto;
  lSun.at(SUNP.x, SUNP.y + SR * S.rad + (narrow ? .4 : .6), SUNP.z); lSun.set('太陽の明るさ ' + Math.round(S.lum * 100) + '%');
  lMoon.at(moonM.position.x, moonM.position.y + 1.7, moonM.position.z); if (!busy) lMoon.show = moonM.position.length() > 0 && !(moonM.position.z < 0 && Math.hypot(moonM.position.x, moonM.position.y) < 11.5);
}
function frameGround(t, dt) {
  renderer.shadowMap.autoUpdate = true; const u = JU.u; sunPath(u, sd); sunPath((u + .53) % 1, md); SK.sun.value.copy(sd); SK.moon.value.copy(md);
  const day = smooth(-.13, .15, sd.y), dusk = Math.exp(-Math.pow((sd.y - .015) * 7.5, 2)) * smooth(-.19, -.05, sd.y); SK.day.value = day; SK.dusk.value = dusk;
  col.copy(SC.hor).multiplyScalar(day * (.8 + .3 * (S.lum - 1))); col.r += .012 * (1 - day) + dusk * .34; col.g += .018 * (1 - day) + dusk * .1; col.b += .04 * (1 - day) + dusk * .06; SK.fogC.value.copy(col); scene.fog.color.copy(col); scene.fog.near = 40; scene.fog.far = SK.fogF.value = lerp(1500, 330, clamp(S.haze * .8 + S.steam * .35)); renderer.setClearColor(col);
  const up = sd.y > -.01, L0 = up ? sd : md; v.sun.position.set(L0.x, Math.max(.16, L0.y * 2.6 + .06), L0.z * .5).normalize().multiplyScalar(70).add(tv.set(0, 0, -6)); v.sun.target.position.set(0, 0, -6); v.sun.color.copy(dayC).lerp(duskC, clamp(dusk * .9)).lerp(moonC, up ? 0 : 1); v.sun.intensity = up ? 3.3 * smooth(-.02, .16, sd.y) * (.8 + .2 * S.lum) * (1 - S.haze * .4) : .75 * smooth(0, .14, md.y) * (1 - S.cloud * .5);
  v.hemi.color.copy(SC.zen).lerp(dayC, .55 + S.haze * .3); v.hemi.groundColor.copy(SC.dry).multiplyScalar(.6); v.hemi.intensity = .2 + 1.3 * day + dusk * .25;
  stars.material.opacity = (1 - day) * clamp(1 - S.cloud * .55 - S.haze * .5) * .95; stars.quaternion.setFromAxisAngle(AX, -u * Math.PI * 2);
  camW.copy(camera.position); dome.position.copy(camW); stars.position.copy(camW);
  // カメラが地面にもぐらない
  if (!busy) { goal.ph = clamp(goal.ph, -.02, 1.1); cam.ph = clamp(cam.ph, -.02, 1.1); goal.dist = clamp(goal.dist, 4, 18); goal.th = clamp(goal.th, -1.2, 1.2); cam.th = clamp(cam.th, -1.2, 1.2); if (el.classList.contains('drag')) dragT = t; if (t - dragT > 5 && !REDUCE) goal.th += (panTo(u) - goal.th) * (1 - Math.exp(-dt * 1.1)); }
  const nt = 1 - day; for (const g of lamps) g.material.opacity = nt * .75 * S.town; beam.material.opacity = nt * .13 * S.town; beam.rotation.y = t * .55; lamp.intensity = nt * 14; lampG.material.opacity = nt * .9; lampB.visible = nt > .1;
  boat.position.y = Math.sin(t * .9) * .18; boat.rotation.z = Math.sin(t * .7) * .05; boat.rotation.x = Math.sin(t * .8 + 1) * .04;
  const so = S.steam; for (const m of steams) { const d = m.userData, q = (d.o + t * .035) % 1; m.visible = so > .02; m.position.set(d.x + Math.sin(t * .2 + d.o * 9) * 4, SK.uLev.value + q * 26, d.z); m.scale.setScalar(d.s * (.5 + q * 1.5)); m.material.opacity = so * .62 * Math.sin(Math.PI * q) * (day * .95 + .07); }
  // 人：朝は手をふって歩き、昼はまぶしそうに、夕方と夜は海の方を見る
  const safe = JU.calc(sp).safe, walk = u > .2 && u < .4 && !REDUCE; domeB.visible = !safe; const wx = Math.sin(t * .55) * .55; me.position.x = lerp(me.position.x, walk ? -1.5 + wx * .7 : -1.1, .06); me.userData.walk(walk ? t * 5 : 0, walk ? .4 : 0); me.rotation.y = walk ? Math.PI / 2 * Math.sign(Math.cos(t * .55)) : lerp(me.rotation.y, u > .62 ? 2.7 : .35, .06);
  const pa = me.userData.part, pb = kid.userData.part; pa.armR.rotation.z = u > .42 && u < .6 ? 2.5 : .1; pa.armR.rotation.x = u > .42 && u < .6 ? -.75 : pa.armR.rotation.x; kid.position.y = u > .2 && u < .62 && !REDUCE ? Math.abs(Math.sin(t * 3.2)) * .1 : 0; pb.armL.rotation.z = u < .62 && u > .2 ? -2.4 - Math.sin(t * 6) * .25 : -.1; kid.rotation.y = lerp(kid.rotation.y, u > .62 || u < .2 ? 3.3 : -.1, .06);
  const tn = JU.tempAt(sp, u); th.userData.set(clamp((tn.v + 10) / 110, .03, 1.04)); lT.set(tn.txt);
  lGS.p.copy(camW).addScaledVector(sd, 900); lGS.p.y -= 900 * SK.sr.value + LBL(); lGS.show = !busy && sd.y > .07; lGS.set('太陽 ' + (SK.sr.value / .021).toFixed(2) + '倍'); lGM.p.copy(camW).addScaledVector(md, 900); lGM.p.y -= 900 * SK.mr.value + LBL(); lGM.show = !busy && day < .35 && md.y > .04; lGM.set('月 ' + (SK.mr.value / .021).toFixed(2) + '倍'); lT.show = !busy;
  { const w = el.clientWidth / 2, h = el.clientHeight / 2; for (const l of [lGS, lGM]) if (l.show) { tv.copy(l.p).project(camera); const x = tv.x * w, y = tv.y * h; tv.copy(lT.p).project(camera); if (Math.abs(x - tv.x * w) < 96 && Math.abs(y - tv.y * h) < 30) l.show = false; } }
}
const AX = new THREE.Vector3(0, .58, .81).normalize();
show('space'); apply(); JU.ready = true; JU.emit('ready');
window.__t = Object.assign(window.__t || {}, { v, JU, S, st: () => ({ mode, busy, sp, spin }), tri: () => renderer.info.render.triangles, calls: () => renderer.info.render.calls, set(p, u) { JU.auto = false; JU.p = p; sp = p; if (u != null) JU.u = u; JU.emit('p'); }, jump(m) { firstK = 1; if (m === 'ground') { show('ground'); put(GV()); } else { show('space'); put({ tgt: [0, narrow ? -.5 : 0, 0], dist: SPD, th: .1, ph: .12 }); } } });
