// たくさんの小さな光・けむり・しずく（いつもカメラを向く丸）と、世界の大きさの道具
import { THREE } from '../../assets/cine/core.js';
export const PI = Math.PI, TAU = PI * 2, H = Math.hypot;
export class Bits {
  constructor(scene, n, { add = true, order = 8, depth = true } = {}) {
    const g = this.g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); this.n = n; this.a = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); this.b = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); g.setAttribute('a', this.a); g.setAttribute('b', this.b); g.instanceCount = 0;
    this.o = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: depth, toneMapped: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, vertexShader: 'attribute vec4 a,b;varying vec2 u;varying vec4 k;void main(){u=position.xy;k=b;vec4 p=viewMatrix*vec4(a.xyz,1.);p.xy+=position.xy*a.w;gl_Position=projectionMatrix*p;}', fragmentShader: add ? 'varying vec2 u;varying vec4 k;void main(){float r=length(u),f=exp(-r*r*7.)*1.3+smoothstep(.34,.18,r);f*=smoothstep(1.,.7,r);gl_FragColor=vec4(k.rgb*f*k.a,1.);}' : 'varying vec2 u;varying vec4 k;void main(){float r=length(u);if(r>1.)discard;vec3 n=vec3(u,sqrt(1.-r*r));float d=.62+.38*dot(n,normalize(vec3(-.5,.7,.5)));gl_FragColor=vec4(k.rgb*d,k.a*smoothstep(1.,.35,r));}' })); this.o.frustumCulled = false; this.o.renderOrder = order; this.o.castShadow = this.o.receiveShadow = false; this.o.userData.noMirror = true; scene.add(this.o); this.i = 0;
  }
  begin() { this.i = 0; } add(x, y, z, s, r, g, b, a = 1) { if (this.i >= this.n) return; this.a.setXYZW(this.i, x, y, z, s); this.b.setXYZW(this.i++, r, g, b, a); } end() { this.g.instanceCount = this.i; this.a.needsUpdate = this.b.needsUpdate = true; }
}
// 画面にちょうど入るカメラのきょり（w,h：入れたい横・たて）
export const fit = (c, w, h, f) => { const t = Math.tan(f * PI / 360), a = c.cw / c.ch; return Math.max(w / 2 / (t * a), h / 2 / t); };
// 名前の札（中の文字に <b> や <br> を使える。中身はすべてこのページで作った文字）
export const lab = (c, t, cls = '') => { const L = c.label(t, new THREE.Vector3(), { cls: 'ck-l ' + cls, html: true }).show(false); let q = t; L.set = s => { if (s !== q) { q = s; L.s.innerHTML = s; L.w = 0; } return L; }; return L; };
// 見る所を自動で合わせながら、指でなぞった向きと、ひろげた大きさは残す
export const follow = (c, me, v, o) => { const g = c.c1_; if (o.snap) me.zk = 1; else if (me.ld && Math.abs(g.dist / me.ld - 1) > 1e-5) me.zk = Math.max(.3, Math.min(1.7, me.zk * g.dist / me.ld)); const { th, ph, ...w } = v; c.view({ ...(o.snap ? v : w), dist: v.dist * (me.zk || 1) }, o); me.ld = g.dist; };
