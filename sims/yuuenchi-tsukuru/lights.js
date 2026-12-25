// 遊園地を作る：夜の明かり（電球・ネオン・地面と人を照らす光の地図・花火・水しぶき・土けむり）
import { THREE, V3, lin, rng, clamp, reduced } from '../../assets/cine/core.js';
import { fogUniforms } from '../../assets/cine/sky.js';
import { noiseTex } from '../../assets/cine/core.js';

// ───── みんなで使う値 ───── on=明かりをつけてからの秒数（-1=消えている） nt=夜の深さ0〜1 dy=昼の明るさ0〜1
export const LU = { lt: { value: 0 }, on: { value: -1 }, nt: { value: 0 }, dy: { value: 1 }, lc: { value: V3(0, 0, 45) }, amb: { value: V3() }, ph: { value: 700 }, pw: { value: 1 } };
const AREA = { x0: -136, z0: -146, w: 272, d: 232 };                       // 光の地図の広さ（m）
Object.assign(fogUniforms, { lgT: { value: null }, lgA: { value: new THREE.Vector4(AREA.x0, AREA.z0, 1 / AREA.w, 1 / AREA.d) }, lgN: { value: 0 }, lgF: { value: V3() } });
// 光の地図を、まわりの全部の材質に足す（地面・人・木・建物が、近くの明かりの色で照らされる）
const C = THREE.ShaderChunk;
if (!C.aomap_fragment.includes('lgT')) {
  C.fog_pars_fragment += '\n#ifdef USE_FOG\n#ifdef STANDARD\nuniform sampler2D lgT;uniform vec4 lgA;uniform float lgN;uniform vec3 lgF;\n#endif\n#endif';
  C.aomap_fragment += `
#ifdef USE_FOG
#ifdef STANDARD
if(lgN>0.){vec3 lgW=cameraPosition+vFgV*mat3(viewMatrix);vec2 lgU=(lgW.xz-lgA.xy)*lgA.zw;vec3 lgM=normal*mat3(viewMatrix);
if(lgU.x>0.&&lgU.y>0.&&lgU.x<1.&&lgU.y<1.){vec3 lgC=texture2D(lgT,lgU).rgb;lgC*=lgC*(.35+lgC);reflectedLight.indirectDiffuse+=diffuseColor.rgb*lgC*lgN*(.62+.38*lgM.y)*exp(-max(lgW.y-3.,0.)*.115);}
reflectedLight.indirectDiffuse+=diffuseColor.rgb*lgF*(.55+.45*lgM.y);}
#endif
#endif`;
}

export class LightMap {
  constructor() { const cv = this.cv = document.createElement('canvas'); cv.width = 544; cv.height = 464; this.g = cv.getContext('2d'); const t = this.t = new THREE.CanvasTexture(cv); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; fogUniforms.lgT.value = t; }
  // list = [[x, z, 半径m, 色, 強さ0〜1], …]
  set(list) { const g = this.g, W = this.cv.width, H = this.cv.height, k = W / AREA.w; g.globalCompositeOperation = 'source-over'; g.fillStyle = '#000'; g.fillRect(0, 0, W, H); g.globalCompositeOperation = 'screen'; const c = new THREE.Color(); for (const [x, z, r, col, a] of list) { const X = (x - AREA.x0) * k, Y = (z - AREA.z0) * k, R = r * k; c.set(col); const s = (v, q) => Math.round(clamp(Math.sqrt(v) * q * a) * 255), q = m => `rgb(${s(c.r, m)},${s(c.g, m)},${s(c.b, m)})`; const G = g.createRadialGradient(X, Y, 0, X, Y, R); G.addColorStop(0, q(1)); G.addColorStop(.18, q(.82)); G.addColorStop(.45, q(.42)); G.addColorStop(.75, q(.13)); G.addColorStop(1, '#000'); g.fillStyle = G; g.fillRect(X - R, Y - R, R * 2, R * 2); } this.t.needsUpdate = true; }
}

// ───── 電球 ───── list=[[x,y,z, 色, 半径m, 位相, 動き], …]  動き 0=ついたまま 1=流れる 2=またたく 3=観覧車の模様（位相=中心からの割合+角度） 4=ゆっくり息をする
const QG = (() => { const g = { p: new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3), i: [0, 1, 2, 0, 2, 3] }; return g; })();
const BM = new THREE.ShaderMaterial({
  uniforms: LU, transparent: true, depthWrite: false, toneMapped: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
  vertexShader: `attribute vec3 bp;attribute vec4 bc;attribute vec2 bm;uniform float lt,on,ph,pw;uniform vec3 lc;varying vec2 vU;varying vec4 vC;
void main(){vec4 w=modelMatrix*vec4(bp,1.);float d=distance(w.xz,lc.xz)+w.y*.6;float o=on<0.?0.:smoothstep(0.,.22,on-d/62.);o*=1.+1.6*exp(-pow((on-d/62.-.2)*4.,2.));
float k=1.,m=bm.y,p=bm.x;vec3 c=bc.rgb;if(m>.5&&m<1.5)k=.3+.95*smoothstep(.0,.25,fract(p-lt*.75))*smoothstep(1.,.45,fract(p-lt*.75));else if(m>1.5&&m<2.5)k=.4+.9*pow(.5+.5*sin(lt*(1.6+3.*fract(p*7.3))+p*40.),4.);else if(m>2.5&&m<3.5){float a=fract(p),r=floor(p)/100.;float S=floor(mod(lt/9.,3.)),f=smoothstep(0.,.12,fract(lt/9.));float w1=.5+.5*sin(r*11.-lt*2.6),w2=.5+.5*sin(a*37.699-lt*1.5+r*3.),w3=.5+.5*sin(a*18.85+r*9.-lt*1.8);k=S<.5?w1:S<1.5?w2:w3;k=mix(.25,1.25,k*k)*mix(.4,1.,f);vec3 c2=vec3(1.,.36,.2),c3=vec3(.16,.62,1.);float q=.5+.5*sin(r*4.+lt*.35+S*2.);c=mix(c,mix(c2,c3,q),.62*smoothstep(.15,.9,r));}else if(m>3.5)k=.72+.4*sin(lt*1.3+p*6.283);
vec4 mv=viewMatrix*w;float px=bc.a*projectionMatrix[1][1]*ph*.5/max(-mv.z,.01),R=4.6,mn=.62*pw,q=max(px,mn);float e=min(1.,pow(px/mn,1.15));mv.xy+=position.xy*bc.a*R*(q/px);vU=position.xy*R;vC=vec4(c*k*o*e,o);gl_Position=projectionMatrix*mv;if(bc.a<=0.||(o<=0.&&px<.7))gl_Position=vec4(2.,2.,2.,1.);}`,
  fragmentShader: `varying vec2 vU;varying vec4 vC;uniform float dy;void main(){float r=length(vU);if(r>4.6)discard;float c=smoothstep(1.05,.75,r),h=exp(-r*r*.55)*.32+exp(-r*1.15)*.1*smoothstep(4.6,3.,r);vec3 e=vC.rgb*(c*7.5+h*1.7)+vec3(1.)*c*vC.a*dot(vC.rgb,vec3(.33))*2.2;float a=c*(1.-.4*clamp(vC.a,0.,1.));gl_FragColor=vec4(e+vec3(.95,.93,.88)*a*(.12+.95*dy)*(1.-clamp(vC.a,0.,1.)*.8),a);}`,
});
export function bulbs(list, parent) {
  const n = list.length, g = new THREE.InstancedBufferGeometry(), P = new Float32Array(n * 3), Cc = new Float32Array(n * 4), M = new Float32Array(n * 2), c = new THREE.Color(), b = new THREE.Box3(), v = V3();
  list.forEach(([x, y, z, col, r = .09, p = 0, m = 0], i) => { P.set([x, y, z], i * 3); c.set(col); Cc.set([c.r, c.g, c.b, r], i * 4); M.set([p, m], i * 2); b.expandByPoint(v.set(x, y, z)); });
  g.setAttribute('position', QG.p); g.setIndex(QG.i); g.setAttribute('bp', new THREE.InstancedBufferAttribute(P, 3)); g.setAttribute('bc', new THREE.InstancedBufferAttribute(Cc, 4)); g.setAttribute('bm', new THREE.InstancedBufferAttribute(M, 2)); g.instanceCount = n; g.boundingSphere = b.isEmpty() ? new THREE.Sphere(V3(), 1) : b.getBoundingSphere(new THREE.Sphere()); g.boundingSphere.radius += 1;
  const o = new THREE.Mesh(g, BM); o.renderOrder = 8; o.userData.n = n; parent?.add(o); return o;
}
// 電線にぶら下がる電球（a→b、たるみ s）
export const garland = (a, b, n, s, col, r = .1, m = 2, out = []) => { for (let i = 0; i <= n; i++) { const k = i / n; out.push([a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k - s * 4 * k * (1 - k), a[2] + (b[2] - a[2]) * k, Array.isArray(col) ? col[i % col.length] : col, r, i * .137 + a[0] * .1, m]); } return out; };

// ───── ネオン管・光る板 ───── 頂点の色で光る。昼は白っぽい管
export const neonMat = new THREE.ShaderMaterial({
  uniforms: { ...LU, ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog) }, vertexColors: true, toneMapped: false,
  vertexShader: `uniform float on;uniform vec3 lc;varying vec3 vC;varying float vO;varying vec3 vN;void main(){vec4 p=vec4(position,1.);
#ifdef USE_INSTANCING
p=instanceMatrix*p;
#endif
vec4 w=modelMatrix*p;float d=distance(w.xz,lc.xz)+w.y*.6;vO=on<0.?0.:smoothstep(0.,.25,on-d/62.)*(1.-.75*step(on-d/62.,.9)*step(.5,fract((on-d/62.)*7.)));vC=color;vN=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader: `varying vec3 vC;varying float vO;varying vec3 vN;uniform float dy;void main(){float l=.55+.45*vN.y;gl_FragColor=vec4(vC*vO*3.6+mix(vC,vec3(.9),.35)*(.05+.85*dy)*l*(1.-vO*.7),1.);}`,
});
// 窓の明かり（昼は暗いガラス）
export const winMat = (() => { const m = new THREE.MeshStandardMaterial({ color: 0x26313c, roughness: .12, metalness: 0, emissive: 0xffb45c, emissiveIntensity: 0, vertexColors: false }); return m; })();
export const winMat2 = (() => { const m = new THREE.MeshStandardMaterial({ color: 0x1b2a20, roughness: .2, emissive: 0x6cff8a, emissiveIntensity: 0 }); return m; })();

// ───── 花火 ─────
export class Fireworks {
  constructor(c, max = 16, per = 300) {
    this.c = c; this.max = max; this.per = per; this.i = 0; const n = max * per, g = new THREE.InstancedBufferGeometry(), r = rng(12); g.setAttribute('position', QG.p); g.setIndex(QG.i);
    this.O = new THREE.InstancedBufferAttribute(new Float32Array(n * 4).fill(-99), 4); this.D = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); this.K = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); g.setAttribute('fo', this.O); g.setAttribute('fd', this.D); g.setAttribute('fk', this.K); g.instanceCount = n; this.r = r; this.live = []; this.queue = [];
    const m = new THREE.ShaderMaterial({ uniforms: LU, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, vertexShader: `attribute vec4 fo,fd,fk;uniform float lt,ph;varying vec2 u;varying vec3 vC;
vec3 P(float t){if(fd.w<0.){float k=min(t/-fd.w,1.);return fo.xyz+fd.xyz*(1.-pow(1.-k,2.2));}float e=(1.-exp(-1.35*t))/1.35;return fo.xyz+fd.xyz*e+vec3(0.,-1.,0.)*(fk.w>1.5?3.4:2.1)*t*t*.5;}
void main(){float t=lt-fo.w;u=position.xy;float L=fd.w<0.?-fd.w:fd.w;if(t<0.||t>L||fo.w<-90.){gl_Position=vec4(2.,2.,2.,1.);return;}
float tr=fd.w<0.?.2:(fk.w>1.5?.6:.24);vec3 a=P(t),b=P(max(t-tr,0.));vec4 A=viewMatrix*vec4(a,1.),B=viewMatrix*vec4(b,1.);vec2 d=A.xy-B.xy;float l=length(d);vec2 x=l>1e-3?d/l:vec2(1.,0.),y=vec2(-x.y,x.x);float w=max(.26,1.7/(projectionMatrix[1][1]*ph*.5)*-A.z);float s=position.x*.5+.5;vec4 q=mix(B,A,s);q.xy+=x*position.x*w+y*position.y*w;gl_Position=projectionMatrix*q;
float k=t/L,f=fd.w<0.?.8:pow(1.-k,1.3)*(1.+2.2*exp(-t*7.));if(fk.w>.5&&fk.w<1.5)f*=.35+1.3*step(.45,fract(sin(dot(fd.xyz,vec3(12.9,78.2,37.7)))*437.+t*7.));vec3 c=fk.rgb;if(fk.w>1.5)c=mix(c,vec3(1.,.45,.12),k);else c=mix(vec3(1.,.95,.85),c,smoothstep(0.,.07,k));vC=c*f*(.35+.65*s)*5.2;}`, fragmentShader: `varying vec2 u;varying vec3 vC;void main(){float a=pow(max(0.,1.-u.y*u.y),2.)*smoothstep(1.,.7,abs(u.x));gl_FragColor=vec4(vC*a,1.);}` });
    const o = this.o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 9; o.visible = false; c.scene.add(o);
  }
  // 1発あげる。type 0=菊 1=きらきら 2=しだれ 3=輪 4=二重
  shot(x, y, z, { R = 30, col = 0xffc070, col2, type = 0, up = 1.5, onBoom } = {}) {
    const n = this.per, s = this.i++ % this.max, t = LU.lt.value, a = new THREE.Color(col), b = new THREE.Color(col2 ?? col), r = this.r, O = this.O.array, D = this.D.array, K = this.K.array, v = V3(), ax = V3(r() - .5, 1.2, r() - .5).normalize(), e1 = V3(1, 0, 0).cross(ax).normalize(), e2 = ax.clone().cross(e1);
    for (let i = 0; i < n; i++) { const j = s * n + i, q = j * 4; if (i < 6 && up > 0) { O.set([x + (r() - .5) * .4, 0, z, t + i * .03], q); D.set([(r() - .5) * 2, y, (r() - .5) * 2, -up], q); K.set([1, .72, .4, 0], q); continue; } const u = (i + .5) / n * 2 - 1, th = i * 2.39996, w = Math.sqrt(1 - u * u); v.set(Math.cos(th) * w, u, Math.sin(th) * w); let S = R * 1.35, c = a, T = 2.3 + r() * .5; if (type === 3) { v.copy(e1).multiplyScalar(Math.cos(i)).addScaledVector(e2, Math.sin(i)); if (i % 3 === 0) { v.multiplyScalar(.12 + r() * .2).addScaledVector(ax, (r() - .5) * .3); c = b; } } else if (type === 4) { if (i % 3 === 0) { S *= .5; c = b; } } else if (type === 2) { S *= .86; T = 3.6 + r(); } S *= .93 + r() * .1; O.set([x, y, z, t + Math.max(up, 0)], q); D.set([v.x * S, v.y * S + (type === 2 ? 5 : 1.5), v.z * S, T], q); K.set([c.r, c.g, c.b, type === 1 ? 1 : type === 2 ? 2 : 0], q); }
    for (const A of [this.O, this.D, this.K]) A.needsUpdate = true; this.live.push({ t: t + Math.max(up, 0), c: a.clone().lerp(b, .3), x, y, z, onBoom }); this.o.visible = true; this.last = t + 6;
  }
  show(n = 14, box) { const r = this.r, pal = [[0xffb347, 0xff4d3d], [0xff5e78, 0xffd27a], [0x58c8ff, 0xffffff], [0xffd9a0, 0xffd9a0], [0x9be36a, 0xffe9a8], [0xc58bff, 0xff9ac0]]; let t = 0; for (let i = 0; i < n; i++) { const p = pal[r() * pal.length | 0], fin = i > n - 6; this.queue.push([t, () => this.shot(box.x + (r() - .5) * box.w, box.y + (r() - .3) * box.h, box.z + (r() - .5) * 20, { R: fin ? 34 + r() * 10 : 24 + r() * 14, col: fin ? 0xffc27a : p[0], col2: p[1], type: fin ? 2 : [0, 4, 1, 3, 0, 2][r() * 6 | 0], onBoom: this.onBoom })]); t += fin ? .28 : .75 + r() * .6; } }
  step(dt) { for (let i = 0; i < this.queue.length; i++) { const q = this.queue[i]; q[0] -= dt; if (q[0] <= 0) { q[1](); this.queue.splice(i--, 1); } } const F = fogUniforms.lgF.value.copy(LU.amb.value), t = LU.lt.value; for (let i = 0; i < this.live.length; i++) { const l = this.live[i], a = t - l.t; if (a > 0 && !l.b) { l.b = 1; l.onBoom?.(l); } if (a > 2.5) { this.live.splice(i--, 1); continue; } if (a > 0) { const k = .34 * Math.exp(-a * 2.4); F.x += l.c.r * k; F.y += l.c.g * k; F.z += l.c.b * k; } } if (this.last < t) this.o.visible = false; }
}

// ───── 水しぶき・噴水・土けむり：弾道を描く粒 ─────
export class Spray {
  // jets=[[x,y,z, 速さx,y,z, ばらつき, 粒の大きさ, 明かりの色], …] ずっと出続ける
  constructor(c, jets, per = 60, parent) { const n = jets.length * per, g = new THREE.InstancedBufferGeometry(), r = rng(5), O = new Float32Array(n * 4), D = new Float32Array(n * 4), K = new Float32Array(n * 4), col = new THREE.Color(), bx = new THREE.Box3(); jets.forEach(([x, y, z, a, b, e, s, sz, cl], j) => { col.set(cl ?? 0xffffff); bx.expandByPoint(V3(x, y, z)); bx.expandByPoint(V3(x, y + b * b / 19.6, z)); for (let i = 0; i < per; i++) { const q = (j * per + i) * 4; O.set([x, y, z, (i + r()) / per], q); D.set([a + (r() - .5) * s, b * (.93 + r() * .1), e + (r() - .5) * s, sz * (.6 + r() * .8)], q); K.set([col.r, col.g, col.b, r()], q); } }); g.setAttribute('position', QG.p); g.setIndex(QG.i); g.setAttribute('fo', new THREE.InstancedBufferAttribute(O, 4)); g.setAttribute('fd', new THREE.InstancedBufferAttribute(D, 4)); g.setAttribute('fk', new THREE.InstancedBufferAttribute(K, 4)); g.instanceCount = n; g.boundingSphere = bx.getBoundingSphere(new THREE.Sphere()); g.boundingSphere.radius += 3; const U = this.U = { ...LU, k: { value: 1 }, li: SL }; const m = new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, vertexShader: `attribute vec4 fo,fd,fk;uniform float lt,k,on;varying vec2 u;varying float a;varying vec3 vL;void main(){u=position.xy;float T=max(.25,2.*fd.y/9.8);float t=fract(lt/T+fo.w)*T;vec3 p=fo.xyz+fd.xyz*t-vec3(0.,4.9,0.)*t*t;vec4 mv=modelViewMatrix*vec4(p,1.);float s=fd.w*(.7+t*1.1);mv.xy+=u*s*vec2(.8,1.15);a=smoothstep(0.,.08,t)*smoothstep(T,T*.75,t)*k;vL=fk.rgb*step(0.,on)*exp(-t*.5);gl_Position=projectionMatrix*mv;}`, fragmentShader: `varying vec2 u;varying float a;varying vec3 vL;uniform vec3 li;void main(){float r=length(u);float d=pow(max(1.-r,0.),1.6);gl_FragColor=vec4(li*.95+vL*1.6,d*a*.62);if(gl_FragColor.a<.004)discard;}` }); const o = this.o = new THREE.Mesh(g, m); o.renderOrder = 7; o.userData.noMirror = true; parent.add(o); }
}
export const SL = { value: V3(1, 1, 1) };                                 // まわりの明るさ（水しぶき・けむりの色）
export class Dust {
  constructor(c, n = 260) { const g = new THREE.InstancedBufferGeometry(); this.n = n; this.i = 0; this.A = new THREE.InstancedBufferAttribute(new Float32Array(n * 4).fill(-99), 4); this.B = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); g.setAttribute('position', QG.p); g.setIndex(QG.i); g.setAttribute('fo', this.A); g.setAttribute('fd', this.B); g.instanceCount = n; const m = new THREE.ShaderMaterial({ uniforms: { ...LU, li: SL, tN: { value: noiseTex(c.r) }, dc: { value: V3(.86, .77, .62) } }, transparent: true, depthWrite: false, vertexShader: `attribute vec4 fo,fd;uniform float lt;varying vec2 u,w;varying float a;void main(){float t=lt-fo.w,L=1.9;if(t<0.||t>L||fo.w<-90.){gl_Position=vec4(2.,2.,2.,1.);return;}u=position.xy;w=fo.xz*.13;float e=(1.-exp(-3.2*t))/3.2;vec4 mv=viewMatrix*vec4(fo.xyz+fd.xyz*e+vec3(0.,.35*t,0.),1.);mv.xy+=u*fd.w*(.45+1.5*smoothstep(0.,L,t));a=smoothstep(0.,.1,t)*pow(1.-t/L,1.4);gl_Position=projectionMatrix*mv;}`, fragmentShader: `varying vec2 u,w;varying float a;uniform vec3 li,dc;uniform sampler2D tN;void main(){float n=texture2D(tN,u*.16+w).r;float d=smoothstep(1.,.1,length(u)+(.5-n)*.9);gl_FragColor=vec4(dc*li*(.75+.3*u.y),d*a*.6);if(gl_FragColor.a<.004)discard;}` }); const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 6; o.userData.noMirror = true; c.scene.add(o); this.o = o; }
  burst(x, z, w, d, n = 60, k = 1) { const t = LU.lt.value; for (let j = 0; j < n; j++) { const i = this.i++ % this.n, a = Math.random() * 6.283, X = Math.cos(a), Z = Math.sin(a), m = Math.max(Math.abs(X) / (w / 2), Math.abs(Z) / (d / 2)); this.A.setXYZW(i, x + X / m * (.8 + Math.random() * .2), .3 + Math.random() * .8, z + Z / m * (.8 + Math.random() * .2), t + Math.random() * .12); const v = (2.5 + Math.random() * 7) * k; this.B.setXYZW(i, X * v, .6 + Math.random() * 2.2, Z * v, (.9 + Math.random() * 1.6) * k); } this.A.needsUpdate = this.B.needsUpdate = true; }
}
