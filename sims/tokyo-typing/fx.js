// 東京タイピング 3D：花びら・落ち葉・雪・雨、火花、光のすじ、空にうかぶことば
import { THREE, clamp } from '../../assets/cine/core.js';
import { Bits } from './bits.js';
import { FF } from './parts.js';
const PI = Math.PI;
// 天気：まわりの箱の中を、くり返し落ちる（電車が動くと、ちゃんと後ろへ流れる）
export class Fall {
  constructor(c, n = 900) {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const a = new Float32Array(n * 4); for (let i = 0; i < n * 4; i++) a[i] = Math.random(); g.setAttribute('a', new THREE.InstancedBufferAttribute(a, 4)); g.instanceCount = n; this.n = n;
    this.u = { ct: { value: new THREE.Vector3() }, bx: { value: new THREE.Vector3(60, 24, 44) }, t: { value: 0 }, kd: { value: 0 }, vx: { value: 0 }, li: { value: new THREE.Color(1, 1, 1) }, tx: { value: 0 } };
    this.o = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, uniforms: this.u, vertexShader: `attribute vec4 a;uniform vec3 ct,bx;uniform float t,kd,vx,tx;varying vec2 q;varying float f;varying vec4 A;
mat3 rot(vec3 r){vec3 c=cos(r),s=sin(r);return mat3(c.y*c.z,c.y*s.z,-s.y,s.x*s.y*c.z-c.x*s.z,s.x*s.y*s.z+c.x*c.z,s.x*c.y,c.x*s.y*c.z+s.x*s.z,c.x*s.y*s.z-s.x*c.z,c.x*c.y);}
void main(){q=position.xy;A=a;vec3 v=kd<1.5?vec3(-1.1,-1.05-a.w*.6,.3):kd<2.5?vec3(-1.4,-1.5-a.w*.8,.5):kd<3.5?vec3(-1.,-1.35-a.w*.7,.4):vec3(-2.,-15.-a.w*4.,.6);vec3 p=a.xyz*bx+v*t;if(kd<3.5){p.x+=sin(t*1.3+a.w*40.)*.6;p.z+=cos(t*1.1+a.x*40.)*.5;}
p=mod(p-ct+bx*.5,bx)-bx*.5+ct;vec3 d=abs(p-ct)/(bx*.5);f=1.-smoothstep(.75,1.,max(d.x,max(d.y,d.z)));f*=smoothstep(1.5,5.,distance(p,cameraPosition));if(p.x<tx+.3&&abs(p.z)<1.6&&p.y<3.9)f=0.;vec4 m;
if(kd<2.5){float s=kd<1.5?.085:.14;m=viewMatrix*vec4(p+rot(vec3(t*(1.5+a.x*2.),a.y*6.3+t,t*(1.+a.z*2.)+a.w*6.))*vec3(position.xy*vec2(s,s*(kd<1.5?.72:.55)),0.),1.);}
else if(kd<3.5){m=viewMatrix*vec4(p,1.);m.xy+=position.xy*(.035+.045*a.w);}
else{vec3 w=normalize(v-vec3(vx,0.,0.));vec4 e=viewMatrix*vec4(p,1.);vec3 l=(viewMatrix*vec4(w,0.)).xyz;vec2 n=normalize(vec2(-l.y,l.x)+1e-4);float L=.45+.35*a.w;e.xyz+=l*position.y*L;e.xy+=n*position.x*.016;m=e;}gl_Position=projectionMatrix*m;}`, fragmentShader: `varying vec2 q;varying float f;varying vec4 A;uniform float kd;uniform vec3 li;void main(){float r=length(q),a=1.;vec3 c;
if(kd<1.5){float n=smoothstep(.0,.25,abs(q.x)+(.92-q.y)*1.2);if(r>1.||n<.5)discard;c=mix(vec3(1.,.72,.80),vec3(1.,.90,.94),A.w)*(.85+.3*q.y);a=.95;}else if(kd<2.5){float w=(1.-q.y*q.y)*(.75+.2*sin(q.y*9.));if(abs(q.x)>w)discard;c=mix(vec3(.85,.42,.10),vec3(.95,.76,.22),A.w);if(A.x>.7)c=vec3(.72,.22,.10);c*=.7+.3*smoothstep(0.,.06,abs(q.x));}else if(kd<3.5){if(r>1.)discard;c=vec3(1.);a=(1.-smoothstep(.2,1.,r))*.95;}else{c=vec3(.80,.88,.96);a=(1.-abs(q.x))*(1.-abs(q.y))*.62;}gl_FragColor=vec4(c*li,a*f);}` })); this.o.frustumCulled = false; this.o.renderOrder = 7; this.o.userData.noMirror = true; c.scene.add(this.o);
  }
  // kd: 0なし 1花びら 2落ち葉 3雪 4雨
  set(kd, lite) { this.kd = kd; this.o.visible = kd > 0; this.u.kd.value = kd; this.o.geometry.instanceCount = Math.round(this.n * [0, .17, .13, .9, 1][kd] * (lite ? .6 : 1)); }
  tick(t, ct, vx, X) { if (!this.kd) return; this.u.t.value = t; this.u.ct.value.copy(ct); this.u.vx.value = vx; this.u.tx.value = X; }
}
export class Fx {
  constructor(c) {
    this.c = c; this.b = new Bits(c.scene, 90); this.b.o.material.blending = THREE.AdditiveBlending; this.sp = []; this.W = []; this.wi = 0;
    for (let i = 0; i < 5; i++) { const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 200; const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; const m = new THREE.Mesh(new THREE.PlaneGeometry(10.24, 2), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, toneMapped: false, fog: false })); m.renderOrder = 9; m.visible = false; m.frustumCulled = false; m.userData.noMirror = true; c.scene.add(m); this.W.push({ m, cv, t, a: 9 }); }
    // なめらかに走っているときの、金色の光のすじ
    const g = new THREE.PlaneGeometry(1, 1), n = this.n = 34; this.sm = 0; this.st = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false, uniforms: { k: this.sk = { value: 0 } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*viewMatrix*modelMatrix*instanceMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u;uniform float k;void main(){float q=clamp(u.x,0.,1.),w=clamp(1.-abs(u.y*2.-1.),0.,1.),a=q*q*(1.-smoothstep(.96,1.,q))*(w*w*w*.8+w*.25);gl_FragColor=vec4(vec3(1.5,1.05,.42)*a*k,1.);}' }), n); this.st.frustumCulled = false; this.st.renderOrder = 8; this.st.userData.noMirror = true; c.scene.add(this.st); this.sd = Array.from({ length: n }, () => [Math.random(), Math.random(), Math.random(), Math.random()]);
  }
  word(t, good, X) { const w = this.W[this.wi++ % 5], g = w.cv.getContext('2d'), W = 1024, H = 200; g.clearRect(0, 0, W, H); const z = Math.min(132, W * .92 / t.length); g.font = `900 ${z}px ${FF}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = z * .26; g.strokeStyle = good ? '#b5321f' : '#22365f'; g.strokeText(t, W / 2, H / 2); g.fillStyle = '#fffaf0'; g.fillText(t, W / 2, H / 2); w.t.needsUpdate = true; w.a = 0; w.x = X; w.m.visible = true; }
  spark(X) { for (let i = 0; i < 46; i++) { const k = i % 4, d = [1.9, 6, 16, 22][k]; this.sp.push({ x: X - d - Math.random() * .8, y: .06, z: .66, vx: -4 - Math.random() * 9, vy: 1.2 + Math.random() * 4.6, vz: .4 + Math.random() * 2.6, a: 0, l: .45 + Math.random() * .5, s: .02 + Math.random() * .035 }); } if (this.sp.length > 88) this.sp.splice(0, this.sp.length - 88); }
  tick(dt, t, X, v, combo, view) {
    this.b.begin(); this.sp = this.sp.filter(p => (p.a += dt) < p.l); for (const p of this.sp) { p.x += (p.vx + v * .55) * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.vy -= 9.8 * dt; if (p.y < -.25 && p.vy < 0) { p.y = -.25; p.vy *= -.35; } const k = 1 - p.a / p.l; this.b.add(p.x, p.y, p.z, p.s * (1 + k), 4.5 * k + 1, 2.4 * k * k + .3, .5 * k * k, k); } this.b.end();
    const cam = this.c.cam, big = view === 'sky' ? 3 : view === 'cab' || view === 'in' ? .5 : 1; for (const w of this.W) { if (w.a > 2.4) { w.m.visible = false; continue; } w.a += dt; w.x += v * .52 * dt; const u = Math.min(1, w.a * 5), s = (.6 + u * .4 + Math.max(0, .16 - Math.abs(w.a - .2)) * 1.2) * big * .92; w.m.position.set(view === 'cab' ? X + 16 : w.x, (view === 'sky' ? 12 : view === 'cab' ? 5 : 5.2) + Math.min(1.7, w.a * 2.2) * big + Math.sin(w.a * 3) * .1, 1.6); w.m.quaternion.copy(cam.quaternion); w.m.scale.setScalar(s); w.m.material.opacity = clamp(2.4 - w.a); w.m.visible = view !== 'in'; }
    const g = clamp((combo - 8) / 22) * clamp(v / 10); this.sm += (g - this.sm) * (1 - Math.exp(-3 * dt)); this.sk.value = this.sm; this.st.visible = this.sm > .02 && view !== 'in' && view !== 'cab'; if (this.st.visible) { const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), sc = new THREE.Vector3(); this.sd.forEach(([a, b, d, f], i) => { const L = 6 + d * 12, u = (a + t * (.10 + .12 * f)) % 1, x = X + 5 - u * 66, top = i % 3 === 0; p.set(x - L / 2, top ? 4.0 + b * .5 : .25 + b * 3.2, top ? (d - .5) * 2.4 : 1.62 + d * .5); e.set(top ? -.9 : 0, 0, 0); q.setFromEuler(e); sc.set(L, .16 + .20 * f, 1); this.st.setMatrixAt(i, m.compose(p, q, sc)); }); this.st.instanceMatrix.needsUpdate = true; }
  }
  clear() { this.sp = []; for (const w of this.W) { w.a = 9; w.m.visible = false; } }
}
void PI;
