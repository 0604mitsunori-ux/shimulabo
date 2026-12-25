// 夜の日本列島：立体の地図・海・雲・人の数だけの光・赤い光の広がり
import { THREE, V3, NOISE, fs, pass, noiseTex, clamp, lerp, smooth, damp, reduced } from '../../assets/cine/core.js';
import { breathe } from './calc.js';
export const SX = 70, SZ = 100, U0 = .605, V0 = .455, KM = .0398;
export const at = (J, lon, lat) => { const [u, v] = J.uv(lon, lat); return [(u - U0) * SX, (v - V0) * SZ]; };
const RED = 'vec3(1.,.050,.036)', GOLD = 'vec3(1.,.80,.50)', COOL = 'vec3(.74,.86,1.)';
const COM = `uniform sampler2D tM,tA,tL,tB,tN,tC,tK,tH;uniform float T,time,VE,front,gone,fin;uniform vec3 moon,haze;uniform vec2 hz;
const vec2 GS=vec2(336.,480.);const vec2 MP=vec2(1./1344.,1./1920.);
vec2 A1(vec2 i){return texelFetch(tA,ivec2(clamp(i,vec2(0.),GS-1.)),0).rg;}
vec2 ar(vec2 u){vec2 x=u*GS-.5,i=floor(x),f=x-i;return mix(mix(A1(i),A1(i+vec2(1,0)),f.x),mix(A1(i+vec2(0,1)),A1(i+vec2(1,1)),f.x),f.y);}
float cau(vec2 u,float j){vec2 a=ar(u);return 1./(1.+exp(-clamp(a.y*(T-a.x)+j,-30.,30.)));}
float hk(vec2 u){float r=texture2D(tM,u).r;return r*r*3.8;}
float sd(vec2 u){float g=texture2D(tM,u).g*2.-1.;return sign(g)*pow(abs(g),1.6667)*40.;}
vec2 wu(vec3 p){return vec2(p.x/${SX}.+${U0},p.z/${SZ}.+${V0});}
float clo(vec2 p){return texture2D(tK,p*.00675+vec2(time*.00021,time*.0001)).r;}
float edg(vec2 u){vec2 q=min(u,1.-u)*vec2(1.,1.43);return smoothstep(.0,.16,min(min(q.x,q.y),1.));}
vec3 air(vec3 c,vec3 p){float d=distance(p,cameraPosition);float k=1.-exp(-pow(max(d-hz.x,0.)/hz.y,1.6));return mix(c,haze,clamp(k,0.,1.));}
`;
export class JpMap {
  constructor(c, J) { this.c = c; this.J = J; this.G = new THREE.Group(); c.scene.add(this.G); this.t = 0; }
  async build(img, dots) {
    const { c, J, G } = this, r = c.r, tx = new THREE.Texture(img); tx.flipY = false; tx.colorSpace = THREE.NoColorSpace; tx.generateMipmaps = true; tx.minFilter = THREE.LinearMipmapLinearFilter; tx.anisotropy = 4; tx.needsUpdate = true; this.tM = tx; const W = J.D.W, H = J.D.H;
    // 光の粒（1つ＝2,000人）。となりどうしの混みぐあいで明るさをおさえる
    const side = dots.width, px = dots.data, n = J.D.dotN, P = new Float32Array(n * 2), R = new Float32Array(n * 2), dw = W >> 1, dh = H >> 1, cnt = new Float32Array(dw * dh); for (let i = 0; i < n; i++) { const a = px[i * 4], b = px[i * 4 + 1], e = px[i * 4 + 2]; P[i * 2] = ((a << 4 | b >> 4) + .5) / 4096; P[i * 2 + 1] = ((e << 4 | b & 15) + .5) / 4096; cnt[(P[i * 2 + 1] * dh | 0) * dw + (P[i * 2] * dw | 0)]++; } let s = 5; const rnd = () => (s = Math.imul(s ^ s >>> 15, 2246822519) + 0x9E3779B9 | 0, ((s ^ s >>> 13) >>> 0) / 4294967296);
    const bl = (a, w, h, k) => { const b = new Float32Array(a.length); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let q = 0; for (let i = -k; i <= k; i++) q += a[y * w + clamp(x + i, 0, w - 1)] * (k + 1 - Math.abs(i)); b[y * w + x] = q; } const o = (k + 1) ** 4; for (let x = 0; x < w; x++) for (let y = 0; y < h; y++) { let q = 0; for (let i = -k; i <= k; i++) q += b[clamp(y + i, 0, h - 1) * w + x] * (k + 1 - Math.abs(i)); a[y * w + x] = q / o; } return a; };
    const d1 = bl(cnt.slice(), dw, dh, 1); await breathe(); for (let i = 0; i < n; i++) { const k = d1[(P[i * 2 + 1] * dh | 0) * dw + (P[i * 2] * dw | 0)]; R[i * 2] = rnd(); R[i * 2 + 1] = Math.min(k, 60); } const L = new Uint8Array(dw * dh); for (let i = 0; i < L.length; i++) L[i] = Math.min(255, Math.sqrt(d1[i] / 60) * 255); await breathe();
    const tL = new THREE.DataTexture(L, dw, dh, THREE.RedFormat); tL.minFilter = tL.magFilter = THREE.LinearFilter; tL.unpackAlignment = 1; tL.needsUpdate = true;
    this.a = new Float32Array(J.N * 2).fill(1e6); const tA = this.tA = new THREE.DataTexture(this.a, J.W, J.H, THREE.RGFormat, THREE.FloatType); tA.needsUpdate = true;
    const U = this.U = { tM: { value: tx }, tA: { value: tA }, tL: { value: tL }, tB: { value: null }, tN: { value: noiseTex(r) }, tC: { value: null }, tK: { value: null }, tH: { value: null }, T: { value: -1 }, time: { value: 0 }, VE: { value: 7 * KM }, front: { value: 1 }, gone: { value: 1 }, fin: { value: 0 }, moon: { value: V3(-.36, .44, -.82).normalize() }, haze: { value: V3(.020, .036, .072) }, hz: { value: new THREE.Vector2(60, 95) }, px: { value: 2 }, org: { value: new THREE.Vector4(0, 0, 0, 0) } };
    this.sm = (v, f, o = {}) => new THREE.ShaderMaterial({ uniforms: U, vertexShader: COM + v, fragmentShader: COM + f, toneMapped: false, ...o });
    // 街の光のたまり（赤・白・今まさにつかまえている所）を小さな絵にまとめ、ぼかして 海と雲と大地に当てる
    const mk = (w, h) => new THREE.WebGLRenderTarget(w, h, { type: c.half ? THREE.HalfFloatType : THREE.UnsignedByteType, depthBuffer: false }); this.r0 = mk(336, 480); this.r1 = mk(168, 240); this.r2 = mk(168, 240);
    this.mS = new THREE.ShaderMaterial({ uniforms: U, vertexShader: 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'varying vec2 vUv;' + COM + 'void main(){float l=texture2D(tL,vUv).r;l=l*l*2.2;float k=cau(vUv,0.);gl_FragColor=vec4(l*(1.-k),l*k,l*k*(1.-k)*4.,1.);}', depthTest: false, depthWrite: false }); this.mB = fs('uniform sampler2D t;uniform vec2 d;void main(){vec4 s=vec4(0.);float w=0.;for(int i=-7;i<=7;i++){float k=exp(-float(i*i)*.045);s+=texture2D(t,vUv+d*float(i))*k;w+=k;}gl_FragColor=s/w;}', { t: null, d: new THREE.Vector2() });
    (c.pre ||= []).push(r => { if (!G.visible) return; const ac = r.autoClear; r.autoClear = false; pass(r, this.mS, this.r0); const b = this.mB.uniforms; b.t.value = this.r0.texture; b.d.value.set(1.1 / 336, 0); pass(r, this.mB, this.r1); b.t.value = this.r1.texture; b.d.value.set(0, 1.1 / 480); pass(r, this.mB, this.r2); r.autoClear = ac; }); U.tB.value = this.r2.texture; U.tC.value = this.r0.texture;
    // 雲のもようと山の向きは、はじめに1回だけ絵にしておく（毎コマの計算をへらす）
    { const n = c.q >= 2 ? 2048 : 1024, o = { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter }, K = this.rK = new THREE.WebGLRenderTarget(n, n, { ...o, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping }), Hn = this.rH = new THREE.WebGLRenderTarget(W, H, { ...o, anisotropy: 4 }), ac = r.autoClear; r.autoClear = false;
      pass(r, fs('uniform sampler2D tN;void main(){vec2 q=vUv*2.;float a=texture2D(tN,q).r,b=texture2D(tN,q*2.5+.31+a*.12).g,c=texture2D(tN,q*7.5+.7).b;gl_FragColor=vec4(smoothstep(.50,1.02,a*.62+b*.42+c*.12-.05));}', { tN: U.tN }), K);
      pass(r, fs(`uniform sampler2D tM;float hk(vec2 u){float r=texture2D(tM,u).r;return r*r*3.8;}void main(){vec2 e=vec2(1./${W}.,1./${H}.)*1.1,k=vec2(${SX}.,${SZ}.)*e*2.;float x=hk(vUv+vec2(e.x,0.))-hk(vUv-vec2(e.x,0.)),y=hk(vUv+vec2(0.,e.y))-hk(vUv-vec2(0.,e.y));vec3 n=normalize(vec3(-x*${(7 * KM).toFixed(4)}/k.x,1.,-y*${(7 * KM).toFixed(4)}/k.y));gl_FragColor=vec4(n*.5+.5,1.);}`, { tM: U.tM }), Hn); r.setRenderTarget(null); r.autoClear = ac; U.tK.value = K.texture; U.tH.value = Hn.texture; }
    await this.land(img); this.sea(); await breathe(); this.cloud(); this.points(P, R, n); this.lines(); this.marks(); return this;
  }
  async land(img) {
    const { J, c, G } = this, W = J.D.W, H = J.D.H, q = c.q; for (const [st, jp] of [[q >= 3 ? 2 : 3, 1], [q >= 2 ? 8 : 12, 0]]) {
      const w = W / st | 0, h = H / st | 0, id = new Int32Array((w + 1) * (h + 1)).fill(-1), P = [], I = [], need = (x, y) => { const gx = Math.min(J.W - 1, (x + .5) * st / 4 | 0), gy = Math.min(J.H - 1, (y + .5) * st / 4 | 0); for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const k = clamp(gy + b, 0, J.H - 1) * J.W + clamp(gx + a, 0, J.W - 1), z = J.code[k]; if (z && (jp ? z < 48 : z === 50)) return 1; } return 0; }, v = (x, y) => { const k = y * (w + 1) + x; if (id[k] < 0) { id[k] = P.length / 2; P.push(x / w, y / h); } return id[k]; };
      for (let y = 0; y < h; y++) { for (let x = 0; x < w; x++) if (need(x, y)) { const a = v(x, y), b = v(x + 1, y), e = v(x, y + 1), f = v(x + 1, y + 1); I.push(a, e, b, b, e, f); } if (y % 400 === 399) await breathe(); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 2)); g.setIndex(new THREE.BufferAttribute(new Uint32Array(I), 1));
      this.mL ||= this.sm(`varying vec2 vU;varying vec3 vP;void main(){vU=position.xy;float s=sd(vU),h=hk(vU);vec3 p=vec3((vU.x-${U0})*${SX}.,0.,(vU.y-${V0})*${SZ}.);p.y=(h*VE+.035)*smoothstep(-.4,1.6,s)-.03*step(s,-.2);vP=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`, `varying vec2 vU;varying vec3 vP;
void main(){vec4 mm=texture2D(tM,vU);float s=mm.g*2.-1.;s=sign(s)*pow(abs(s),1.6667)*40.;if(s<-.25)discard;float h=mm.r*mm.r*3.8;vec4 nz=texture2D(tN,vU*vec2(35.,50.)),nw=texture2D(tN,vU*vec2(4.2,6.));vec3 n=texture2D(tH,vU).xyz*2.-1.;n=normalize(n+vec3(nz.r-.5,0.,nz.g-.5)*.22*smoothstep(.0,.5,h));
float ao=mm.b,slope=1.-n.y;float north=(1.-smoothstep(.16,.62,vU.y))*smoothstep(.50,.70,vU.x);
vec3 forest=mix(vec3(.030,.066,.062),vec3(.052,.098,.078),nw.r*.7+nz.g*.4),plain=mix(vec3(.10,.125,.098),vec3(.075,.105,.095),nw.g),rock=vec3(.13,.14,.155);
vec3 al=mix(plain,forest,smoothstep(.03,.28,h+slope*1.2+(nz.r-.5)*.12));al=mix(al,rock,smoothstep(1.5,2.4,h+(nz.g-.5)*.5));float sn=smoothstep(1.35-north*1.15,1.95-north*1.0,h+(nz.r-.5)*.5-slope*.25);al=mix(al,vec3(.50,.58,.70),sn*.92);al*=.72+.56*nw.b;
float dif=max(dot(n,moon),0.),wr=max(dot(n,moon)*.5+.5,0.);vec3 V=normalize(cameraPosition-vP);float rim=pow(1.-max(dot(n,V),0.),3.);
vec3 c=al*(vec3(.62,.80,1.12)*dif*2.9+vec3(.16,.26,.46)*wr*1.25+vec3(.13,.16,.22))*mix(.30,1.25,ao);c+=vec3(.10,.17,.30)*rim*.10*ao;
c*=1.-.45*clo(vP.xz+moon.xz/moon.y*2.4);
vec4 B=texture2D(tB,vU),S=texture2D(tC,vU);float hot=texture2D(tL,vU).r;hot*=hot;float k=cau(vU,(nz.a-.5)*3.);
vec3 g1=${GOLD}*.75,g2=${RED};c+=al*(g1*B.r*2.6+g2*B.g*7.5)*(.5+.5*ao);
c+=(g1*(1.-k)*hot*.34+(g2+vec3(.0,.03,.015)*hot)*k*hot*.72)*(.35+.9*nz.a);
float lit=k*gone*smoothstep(0.,1.,1.-hot);c+=vec3(.80,.060,.050)*lit*(.018+.07*nz.r*nz.g+.045*dif)*(.45+.75*ao)*(1.-.55*smoothstep(.6,2.2,h));
float act=k*(1.-k)*4.;c+=vec3(1.,.42,.26)*act*front*(.05+.55*hot+.05*nz.r);
float sh=1.-smoothstep(0.,1.4,s);c+=vec3(.10,.20,.30)*sh*.35;c=mix(haze*.75,c,edg(vU));
gl_FragColor=vec4(air(c,vP),1.);}`); g.boundingSphere = new THREE.Sphere(V3(), 1e4); const m = new THREE.Mesh(g, this.mL); m.frustumCulled = false; G.add(m); if (jp) this.jpM = m; await breathe();
    }
  }
  sea() {
    const g = new THREE.PlaneGeometry(900, 900); g.rotateX(-Math.PI / 2); const m = this.sm(`varying vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`, `varying vec3 vP;
void main(){vec2 u=wu(vP);vec3 V=cameraPosition-vP;float D=length(V);V/=D;vec2 cu=clamp(u,0.,1.);float inb=edg(u)*step(0.,min(min(u.x,u.y),min(1.-u.x,1.-u.y)));vec4 mm=texture2D(tM,cu);float sg=mm.g*2.-1.;float s=mix(-40.,sign(sg)*pow(abs(sg),1.6667)*40.,inb);float dp=mix(.8,mm.b,inb*(1.-smoothstep(-1.5,.5,s)));
vec2 w=vP.xz;float f=1./(1.+D*.012),lo=log2(max(D,2.)/26.),l0=floor(lo),lf=smoothstep(0.,1.,lo-l0),z0=exp2(-l0),z1=z0*.5;vec4 big=texture2D(tN,w*.012+.4);
vec4 a=texture2D(tN,w*.13+time*.0025),b=mix(texture2D(tN,w*.53*z0-time*.0045*z0),texture2D(tN,w*.53*z1-time*.0045*z1),lf);vec3 n=normalize(vec3((a.r-.5)*.060+(b.a-.5)*.075,1.,(a.g-.5)*.060+(b.g-.5)*.075));vec4 e=b;
vec3 deep=vec3(.0045,.011,.030),mid=vec3(.0065,.023,.050),shal=vec3(.010,.056,.084);vec3 c=mix(mix(shal,mid,smoothstep(.05,.30,dp)),deep,smoothstep(.25,.85,dp));c*=.80+.40*big.r;c+=vec3(.012,.055,.075)*smoothstep(-9.,-.2,s)*(.6+.5*b.r);
float fr=pow(1.-max(dot(V,n),0.),4.);c+=vec3(.045,.075,.14)*(fr*.9+.05);
vec3 h=normalize(V+moon);float nh=max(dot(n,h),0.);float cv=1.-smoothstep(.02,.32,clo(vP.xz+V.xz/max(V.y,.12)*2.4));float gl=pow(nh,220.);float sp=gl*gl*gl*gl*gl*gl*gl*smoothstep(.55,.95,b.a)*.42;c+=vec3(.52,.72,1.)*(gl*.30+pow(max(h.y,0.),26.)*.050+sp*cv)*(.30+.70*cv)*exp(-pow(max(D/hz.x-.72,0.)*1.9,2.))*(1.-smoothstep(-3.,-.3,s));
vec4 B=vec4(0.);vec2 dir=-V.xz/max(length(V.xz),1e-4);for(int i=0;i<3;i++){float t=float(i)*.95+.18;vec2 q=clamp(wu(vP+vec3(dir.x,0.,dir.y)*t+vec3(n.x,0.,n.z)*.9),0.,1.);B+=texture2D(tC,q)*exp(-float(i)*.72);}vec4 B2=texture2D(tB,cu);B=(B*.56+B2*1.5)*inb;float rp=.5+.9*b.g*a.r*1.6;
c+=(${GOLD}*B.r*.42+${RED}*B.g*.95)*rp*(1.-.55*(1.-smoothstep(-26.,0.,s)));
c+=vec3(.20,.36,.44)*smoothstep(-1.5,-.1,s)*.16*(.5+.9*e.g);
gl_FragColor=vec4(air(c,vP),1.);}`); const o = this.se = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 1; this.G.add(o);
  }
  cloud() {
    const g = new THREE.PlaneGeometry(420, 420); g.rotateX(-Math.PI / 2); const m = this.sm(`varying vec3 vP;void main(){vP=position+vec3(0.,2.4,0.);gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);}`, `varying vec3 vP;void main(){vec2 u=clamp(wu(vP),0.,1.);float eg=edg(u);float a=clo(vP.xz);a=max(a,(1.-eg)*(.45+.55*a)*smoothstep(-90.,-20.,vP.x)*step(wu(vP).x,.55));if(a<.004)discard;float l=clo(vP.xz+moon.xz*1.6);vec4 B=texture2D(tB,u);float D=distance(cameraPosition,vP);float land=smoothstep(-14.,6.,sd(u))*smoothstep(.10,.40,u.x+ (1.-u.y)*.0);vec3 c=vec3(.085,.115,.185)*(1.+1.5*clamp(a-l*.8,0.,1.)+.35*a)+${GOLD}*B.r*.55+${RED}*B.g*1.5;a*=.52*(1.-.62*land)*smoothstep(4.,26.,D);gl_FragColor=vec4(air(c,vP),a);}`, { transparent: true, depthWrite: false }); const o = this.cl = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 3; this.G.add(o);
  }
  points(P, R, n) {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 2)); g.setAttribute('rd', new THREE.BufferAttribute(R, 2)); const m = this.sm(`attribute vec2 rd;uniform float px;varying vec4 vC;void main(){vec2 u=position.xy;vec3 p=vec3((u.x-${U0})*${SX}.,hk(u)*VE+.055,(u.y-${V0})*${SZ}.);vec4 q=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*q;float D=-q.z;float j=log(max(rd.x,1e-4)/max(1.-rd.x,1e-4));float k=cau(u,0.),on=smoothstep(-.25,.25,k-rd.x);vec2 a=ar(u);float dk=k*(1.-k)*4.;float r2=fract(rd.x*71.3),tw=.8+.2*sin(time*(1.+r2*2.6)+rd.x*90.);float crowd=1./(1.+rd.y*.50);
vec3 w=mix(${GOLD},${COOL},step(.55,r2)*.75)*.95,r=mix(${RED},vec3(1.,.20,.10),r2*.35)*1.25;vec3 c=mix(w,r,on)*tw*(.085+1.05*crowd);c*=1.+on*fin*(.40+1.5*pow(.5+.5*sin(length(p.xz-vec2(2.,9.))*.20-time*1.5),4.));c+=vec3(1.,.45,.26)*dk*on*front*(.5+crowd*1.4);float s=px/D*(1.+.75*r2*r2*r2)*(1.+.30*on+dk*.35);float z=max(s,1.55);c*=min(1.,s*s/(z*z)*1.35);vC=vec4(c*exp(-max(D-70.,0.)*.007),1.);gl_PointSize=z;}`, `varying vec4 vC;void main(){vec2 q=gl_PointCoord*2.-1.;float r=dot(q,q);if(r>1.)discard;float a=exp(-r*3.4)*1.25*(1.-r*r);gl_FragColor=vec4(vC.rgb*a,1.);}`, { transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }); g.boundingSphere = new THREE.Sphere(V3(), 1e4); const o = this.pt = new THREE.Points(g, m); o.frustumCulled = false; o.renderOrder = 2; this.G.add(o); this.nDot = n;
  }
  // 線路と道：うすく光る線。鬼が通ると、赤い光が走る
  lines() {
    const { J } = this, P = [], E = [], I = []; const add = pts => { const c = new THREE.CatmullRomCurve3(pts.map(p => V3(p[0], 0, p[1])), false, 'centripetal'), L = c.getLength(), n = Math.max(2, Math.ceil(L / .32)), q = c.getPoints(n); for (let i = 0; i <= n; i++) { const a = q[Math.max(0, i - 1)], b = q[Math.min(n, i + 1)], b0 = P.length / 3; for (const s of [-1, 1]) { P.push(q[i].x, s, q[i].z); E.push(b.x - a.x, b.z - a.z, i / n * L, 0); } if (i) I.push(b0 - 2, b0, b0 - 1, b0 - 1, b0, b0 + 1); } };
    J.D.rail.forEach(([k, a]) => { const pts = []; for (let i = 0; i < a.length; i += 2) pts.push(at(J, a[i], a[i + 1])); const f = k === 's' ? 1 : k === 'l' ? .55 : .3, n0 = E.length; add(pts); for (let i = n0 + 3; i < E.length; i += 4) E[i] = f; });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('ex', new THREE.BufferAttribute(new Float32Array(E), 4)); g.setIndex(I);
    const m = this.sm(`attribute vec4 ex;uniform vec4 org;varying vec3 vC;varying float vS;void main(){vec3 p=vec3(position.x,0.,position.z);vec2 u=wu(p);p.y=hk(u)*VE*step(0.,sd(u))+.07;vec4 a=projectionMatrix*viewMatrix*vec4(p,1.),b=projectionMatrix*viewMatrix*vec4(p+vec3(ex.x,0.,ex.y)*.2,1.);vec2 d=normalize((b.xy/b.w-a.xy/a.w)*org.xy+1e-6),n=vec2(-d.y,d.x);float w=mix(.8,1.35,ex.w)*org.z;a.xy+=n*position.y*w/org.xy*2.*a.w;gl_Position=a;vS=position.y;vec2 q=ar(u);float k=cau(u,0.),D=distance(cameraPosition,p);float run=pow(fract(ex.z*.10-time*.16),9.)+pow(fract(-ex.z*.10-time*.13+.4),9.);vC=(vec3(.42,.52,.62)*.16*(1.-k)+${RED}*k*(.42+1.7*run+.5*fin)+vec3(1.,.4,.24)*k*(1.-k)*4.*1.3*front)*(.35+.65*ex.w)*exp(-max(D-60.,0.)*.01);}`, `varying vec3 vC;varying float vS;void main(){gl_FragColor=vec4(vC*(1.-vS*vS*.8),1.);}`, { transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }); const o = this.ln = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 2; this.G.add(o);
  }
  // 1人目の鬼と、自分のしるし
  marks() {
    const ring = (col, k) => { const m = new THREE.ShaderMaterial({ uniforms: { t: { value: 0 }, a: { value: 1 }, c: { value: V3(...col) }, k: { value: k } }, vertexShader: 'varying vec2 v;void main(){v=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 v;uniform float t,a,k;uniform vec3 c;void main(){float r=length(v);if(r>1.)discard;float w=0.;for(int i=0;i<3;i++){float f=fract(t*.33+float(i)/3.);w+=smoothstep(.05,0.,abs(r-f))*(1.-f)*(1.-f);}w=w*k+exp(-r*r*160.)*2.4+smoothstep(.022,0.,abs(r-.2))*.9;gl_FragColor=vec4(c*w*a,1.);}', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false, toneMapped: false }); const o = new THREE.Mesh(new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), m); o.renderOrder = 5; this.G.add(o); return o; };
    this.r1st = ring([1, .16, .10], 1); this.rMe = ring([.25, .85, 1.], .8); this.r1st.visible = this.rMe.visible = false;
  }
  put(o, lon, lat, y) { const [x, z] = at(this.J, lon, lat); o.position.set(x, y ?? this.hy(lon, lat) + .16, z); o.visible = true; return o.position; }
  hy(lon, lat) { const g = this.himg, [u, v] = this.J.uv(lon, lat), i = ((v * this.J.D.H | 0) * this.J.D.W + (u * this.J.D.W | 0)) * 4, r = g[i] / 255; return r * r * 3.8 * this.U.VE.value; }
  // 計算の結果を、色の絵にうつす（海の側へ少し広げて、つなぎ目をなくす）
  use(R) { const { J, a } = this, W = J.W, H = J.H; a.fill(0); let q = []; for (let j = 0; j < J.jp.length; j++) { const i = J.jp[j]; a[i * 2] = R.t5[j]; a[i * 2 + 1] = R.G[j]; q.push(i); } for (let s = 0; s < 6; s++) { const n = []; for (const i of q) { const x = i % W; for (const d of [-1, 1, -W, W]) { const k = i + d; if (k < 0 || k >= J.N || (d === -1 && !x) || (d === 1 && x === W - 1) || a[k * 2 + 1]) continue; a[k * 2] = a[i * 2]; a[k * 2 + 1] = a[i * 2 + 1]; n.push(k); } } q = n; } for (let i = 0; i < J.N; i++) if (!a[i * 2 + 1]) { a[i * 2] = 1e6; a[i * 2 + 1] = 1; } this.tA.needsUpdate = true; }
  step(dt, T) { const U = this.U, c = this.c; U.T.value = T; U.time.value = c.t; U.px.value = c.h * .118 * (c.cw < 640 ? .8 : 1); U.org.value.set(c.w, c.h, c.h / 700, 0); U.hz.value.set(c.c0.dist * .98, c.c0.dist * .52); const s = clamp(c.c0.dist / 60, .16, 1.15); for (const o of [this.r1st, this.rMe]) { o.scale.setScalar(3.1 * s); o.material.uniforms.t.value = c.t; } }
}
