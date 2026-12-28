// 太陽：遠くの小さな丸から、表面すれすれまで、1つの計算でかく。つぶつぶ（粒状斑）・黒点・コロナ・炎の輪。③の「中を見る」太陽も、同じもようを使う
import { THREE, V3, rng, lin } from '../../assets/cine/core.js';
import { NG, n3, VSH } from '../taiyoukei-tsukuru/planet.js';
const NS = 9, SP = (() => { const L = [], r = rng(31), A = [[1.02, .20, .052], [1.12, .16, .034], [-.55, -.27, .046], [2.5, .30, .040], [3.6, -.18, .056], [4.6, .22, .036], [5.35, -.30, .044], [.25, -.16, .030], [-.42, -.31, .026]]; for (const [lo, la, s] of A) L.push(new THREE.Vector4(Math.cos(la) * Math.sin(lo), Math.sin(la), Math.cos(la) * Math.cos(lo), s)); void r; return L; })();
export const SURF = `
#define NS ${NS}
uniform float tm,act;uniform vec4 sp[NS];
vec2 gran(vec3 p){p+=(N(p*1.15+tm*.05).xyz-.5)*.75+(N(p*2.9).yzx-.5)*.26;vec3 i=floor(p),f=p-i;float m=9.,m2=9.,id=0.;for(int k=0;k<8;k++){vec3 g=vec3(k&1,(k>>1)&1,k>>2)-step(f,vec3(.5));vec3 h=hh(i+g);vec3 r=g+.22+.56*(.5+.5*sin(tm*.55+6.283*h))-f;float d=dot(r,r);if(d<m){m2=m;m=d;id=h.y;}else m2=min(m2,d);}float e=sqrt(m2)-sqrt(m);return vec2(smoothstep(0.,.62,e)*.55+(1.-min(m*1.55,1.))*.55,id);}
vec3 surf(vec3 p,float mu,float px,float hot){
vec3 w=vec3(N(p*9.+tm*.02).x,N(p*9.+7.).y,N(p*9.+3.-tm*.02).z)-.5;float big=fb(p*2.6+tm*.008),L=.74+.52*big;
float f1=smoothstep(.55,.15,px*40.),f2=smoothstep(.55,.15,px*130.),f3=smoothstep(.55,.15,px*400.);
if(f1>0.){vec2 a=gran(p*40.+w*2.4);L*=1.+f1*(1.-.45*f2)*(.60*a.x-.31+.16*(a.y-.5));}
if(f2>0.){vec2 a=gran(p*130.+w*4.);L*=1.+f2*(1.-.40*f3)*(.80*a.x-.43+.24*(a.y-.5));}
if(f3>0.){vec2 a=gran(p*400.+w*6.);L*=1.+f3*(1.15*a.x-.64+.34*(a.y-.5));}
float f4=smoothstep(.55,.15,px*1300.);if(f4>0.){vec2 a=gran(p*1300.+w*9.);L*=1.+f4*(.46*a.x-.25+.10*(a.y-.5));}float um=0.,pn=0.,fa=0.;for(int i=0;i<NS;i++){vec3 d=p-sp[i].xyz;float r0=length(d)/sp[i].w;if(r0<4.5){vec3 u=d/(length(d)+1e-6);float n=fb(p*1.9/sp[i].w+float(i)*3.1);float r=r0*(1.+.9*(n-.5));float st=N(u*17.+float(i)*5.).x*.6+N(vec3(u*39.+r0*.7)).y*.4;pn=max(pn,smoothstep(1.06,.94,r+(st-.5)*.22)*(.62+.38*(1.-st)));um=max(um,smoothstep(.50,.42,r+(st-.5)*.10));fa=max(fa,smoothstep(3.6,1.1,r0)*smoothstep(.40,.72,rg(p*13.+w)));}}
L*=1.-act*.58*pn;L*=1.-act*.80*um;L+=act*fa*(.55-.35*mu)*(1.-pn);L*=.36+.64*pow(max(mu,0.),.58);
vec3 c=mix(vec3(.42,.030,.002),vec3(1.,.22,.014),smoothstep(.06,.50,L));c=mix(c,vec3(1.,.50,.085),smoothstep(.42,.95,L));c=mix(c,vec3(1.,.86,.50),smoothstep(.95,1.70,L));return c*(.14+1.05*L)*hot;}
`;
const uni = () => ({ n3: { value: n3() }, tm: { value: 0 }, act: { value: 1 }, sp: { value: SP } });
// ── 空の太陽：C=中心 R=半径（カメラを包む大きな球の内がわに、計算でかく）
export class SkySun {
  constructor(scene) {
    const U = this.U = { ...uni(), C: { value: V3(0, 0, 600) }, R: { value: 8 }, hot: { value: 6 }, cor: { value: 1 }, halo: { value: 1 }, rot: { value: new THREE.Matrix3() }, dim: { value: 1 } };
    const m = this.m = new THREE.Mesh(new THREE.SphereGeometry(880, 24, 16), new THREE.ShaderMaterial({ defines: { OC: 5 }, uniforms: U, side: THREE.BackSide, transparent: true, depthWrite: false, toneMapped: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, vertexShader: 'varying vec3 vW;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}', fragmentShader: NG + SURF + `
uniform vec3 C;uniform float R,hot,cor,halo,dim;uniform mat3 rot;varying vec3 vW;
void main(){vec3 rd=normalize(vW-cameraPosition),oc=C-cameraPosition;float k=dot(oc,rd),D=length(oc),pw=max(length(dFdx(rd)),length(dFdy(rd)));vec3 q=cameraPosition+rd*k-C;float b=length(q)/R;vec3 o=vec3(0.);float cov=0.;
float w=max(pw*D/R,1e-5);bool ah=k>0.;
if(ah&&b<1.+w){float s=sqrt(max(0.,1.-min(b*b,.99999)));vec3 p=normalize(cameraPosition+rd*(k-R*s)-C);float px=(k-R*s)/R*pw/max(s,.02);cov=smoothstep(1.+w*.7,1.-w*.7,b);o=surf(rot*p,s,px,hot)*cov;}
if(cov<1.){vec3 cd=ah?q/(b*R+1e-5):-oc/D;float bb=ah?b:D/R,e=max(bb-1.,0.)+(ah?0.:-k/R*.8);vec3 d=rot*cd;
float n=fb(d*2.3+vec3(0.,tm*.010,0.)+e*.12),n2=fb(d*8.+vec3(3.1,e*.7-tm*.03,1.7)),st=pow(clamp(n*1.25+n2*.45-.36,0.,1.4),2.6);
float sm=smoothstep(.006,.0010,w),sk=N(d*210.+vec3(0.,tm*.6,0.)).x*N(d*90.-tm*.2).y;float fr=smoothstep(.0035+.020*sk,0.,e)*sm;
vec3 g=vec3(1.,.32,.06)*exp(-e*26.)*(.8+.9*n2)*1.5+vec3(1.,.13,.03)*fr*2.2;g+=vec3(1.,.55,.22)*exp(-e*6.)*(.18+.95*n2)*.85;g+=vec3(1.,.70,.42)*st*mix(.55,1.25,smoothstep(.95,.1,abs(d.y)))*exp(-e*1.35)*1.05;g+=vec3(1.,.58,.32)*.034/(.16+e*e*1.2);
float an=acos(clamp(dot(rd,oc/D),-1.,1.));vec3 hc=vec3(1.,.74,.42)*(exp(-an*7.)*.16+exp(-an*30.)*.55)+vec3(1.,.88,.70)*exp(-an*95.)*1.3;
vec3 a1=normalize(cross(oc,vec3(0.,1.,.001))),a2=normalize(cross(a1,oc));float th=atan(dot(rd,a2),dot(rd,a1));float ry=pow(abs(cos(th*3.+.5)),90.)*exp(-an*15.)*.5+pow(abs(cos(th*5.+1.3)),160.)*exp(-an*21.)*.35;hc+=vec3(1.,.82,.58)*ry;
o+=(g*cor+hc*halo)*(1.-cov);}
gl_FragColor=vec4(o*dim,cov);}` })); m.frustumCulled = false; m.renderOrder = -50; scene.add(m); this.dir = V3(0, 0, 1);
    // 炎の輪（プロミネンス）：表面に立つ、うすい幕
    const n = 16, r = rng(12), g = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(2, 1, 1, 1); g.index = q.index; g.setAttribute('position', q.attributes.position); g.setAttribute('uv', q.attributes.uv); const D = new Float32Array(n * 3), Z = new Float32Array(n * 4); for (let i = 0; i < n; i++) { const lo = i / n * 6.283 + (r() - .5) * .5, la = (r() - .5) * 1.7, big = i % 4 === 1; D.set([Math.cos(la) * Math.sin(lo), Math.sin(la), Math.cos(la) * Math.cos(lo)], i * 3); const w = big ? .13 + r() * .05 : .05 + r() * .05; Z.set([w, w * (big ? 1.15 : .8 + r() * .5), r() * 50, r()], i * 4); }
    D.set([Math.cos(.34) * Math.sin(.98), Math.sin(.34), Math.cos(.34) * Math.cos(.98)], 0); Z.set([.045, .060, 7, .4], 0);
    g.setAttribute('iD', new THREE.InstancedBufferAttribute(D, 3)); g.setAttribute('iZ', new THREE.InstancedBufferAttribute(Z, 4)); g.instanceCount = n; const PU = this.PU = { n3: U.n3, tm: U.tm, C: U.C, R: U.R, hot: U.hot, inv: { value: new THREE.Matrix3() }, dim: U.dim };
    const p = this.p = new THREE.Mesh(g, new THREE.ShaderMaterial({ defines: { OC: 4 }, uniforms: PU, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, toneMapped: false, vertexShader: 'attribute vec3 iD;attribute vec4 iZ;uniform vec3 C;uniform float R;uniform mat3 inv;varying vec2 u;varying vec4 z;varying vec3 vW;varying float fc;void main(){vec3 n=normalize(inv*iD),P=C+R*n*.997,v=normalize(cameraPosition-P);fc=1.-pow(abs(dot(v,n)),5.);vec3 r=normalize(cross(v,n));u=vec2(position.x,position.y+.5);z=iZ;vec3 w=P+r*u.x*iZ.x*R+n*u.y*iZ.y*R;vW=w;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}', fragmentShader: NG + `
uniform float tm,R,hot,dim;uniform vec3 C;varying vec2 u;varying vec4 z;varying vec3 vW;varying float fc;
void main(){vec3 d=vW-cameraPosition;float L=length(d);d/=L;vec3 oc=C-cameraPosition;float k=dot(oc,d),b=length(cameraPosition+d*k-C)/R;if(k>0.&&b<.9995&&k-R*sqrt(1.-b*b)<L-R*.004)discard;
float t=tm*.12;vec2 q=u;q+=(vec2(N(vec3(u*2.6,z.z+t)).x,N(vec3(u*2.6,z.z+9.-t)).y)-.5)*.30*(.25+q.y);vec3 o=vec3(0.);float a=atan(q.y,q.x);
for(int i=0;i<6;i++){float f=float(i),r=.30+.115*f,e=length(q*vec2(1.,.92+.05*sin(f*2.+z.z)))-r-.03*sin(a*3.+f*2.+z.z);float th=fb(vec3(a*(3.+f)+t*3.*(mod(f,2.)*2.-1.),e*22.,z.z+f*4.));float s=exp(-e*e*(1500.-160.*f))*(.35+1.5*smoothstep(.35,.75,th))+exp(-e*e*150.)*.10*th;o+=mix(vec3(1.,.17,.035),vec3(1.,.55,.20),clamp(s*.8,0.,1.))*s*(1.05-.12*f);}
float n=fb(vec3(q*vec2(5.,3.)+vec2(0.,-t*2.),z.z+20.));o+=vec3(1.,.20,.04)*smoothstep(.45,.8,n)*exp(-q.y*4.5)*.55*smoothstep(1.,.45,abs(u.x));
float ed=smoothstep(1.,.80,abs(u.x))*smoothstep(1.,.85,u.y);gl_FragColor=vec4(o*ed*fc*dim*(1.5+hot*.62),1.);}` })); p.frustumCulled = false; p.renderOrder = -49; scene.add(p); this.spin = 0;
  }
  // dir=太陽の向き dist=へだたり ang=見かけの半径（ラジアン） M=空のかたむき（Matrix4）
  set(cam, dir, dist, ang, M, dt, t, { still = false } = {}) { const U = this.U; this.dir.copy(dir); U.C.value.copy(dir).multiplyScalar(dist); const R = U.R.value = dist * Math.sin(ang); this.m.position.copy(cam.position); U.tm.value = t % 900; if (!still) this.spin += dt * .004; const m = this._m ||= new THREE.Matrix4(), s = this._s ||= new THREE.Matrix4(); m.copy(M).multiply(s.makeRotationY(this.spin + (this.face ?? 2.2))); this.PU.inv.value.setFromMatrix4(m); U.rot.value.copy(this.PU.inv.value).transpose(); const k = THREE.MathUtils.smoothstep(Math.log(ang), Math.log(.016), Math.log(.24)); U.hot.value = THREE.MathUtils.lerp(6.5, 1.12, k); U.cor.value = THREE.MathUtils.lerp(1.5, .66, k) * (1 - .62 * THREE.MathUtils.smoothstep(ang, .55, 1.25)); U.halo.value = Math.pow(1 - THREE.MathUtils.smoothstep(Math.log(ang), Math.log(.014), Math.log(.36)), 1.3); this.p.visible = ang > .03 && this.m.visible; return R; }
  show(v) { this.m.visible = this.p.visible = v; }
}
// ── ③ 中を見る太陽：右上の4分の1をぬいた球と、切り口（核・放射層・対流層）
export class CutSun {
  constructor(parent, R = 10) {
    const G = this.G = new THREE.Group(); parent.add(G); this.R = R; const U = this.U = { ...uni(), cut: { value: 1 }, hot: { value: 1.35 }, rot: { value: new THREE.Matrix3() }, inv: { value: new THREE.Matrix4() } }; const v = 'varying vec3 vP,vN,vW;uniform mat4 inv;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vP=(inv*w).xyz;vN=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*w;}';
    this.m = new THREE.Mesh(new THREE.SphereGeometry(R, 160, 110), new THREE.ShaderMaterial({ defines: { OC: 5 }, uniforms: U, vertexShader: v, toneMapped: false, fragmentShader: NG + SURF + 'uniform float cut,hot;uniform mat3 rot;varying vec3 vP,vN,vW;void main(){if(cut>.5&&vP.x>0.&&vP.y>0.&&vP.z>0.)discard;vec3 p=normalize(vP),v=normalize(cameraPosition-vW);float px=length(fwidth(p)),mu=max(dot(normalize(vN),v),0.);gl_FragColor=vec4(surf(rot*p,mu,px*.7,hot),1.);}' })); G.add(this.m);
    const FR = NG + `uniform float tm,hot;varying vec3 vP,vN,vW;
void main(){vec3 p=vP/${R.toFixed(1)};float r=length(p);if(r>1.)discard;vec3 o;float n=fb(p*7.+tm*.03),a=r;
if(r<.25){float g=N(p*34.+vec3(0.,tm*.5,0.)).x;float s=pow(N(p*90.+tm*1.2).y,14.)*5.;o=mix(vec3(1.,.95,.80)*2.3,vec3(1.,.74,.30)*1.25,smoothstep(.02,.25,r+(n-.5)*.06))*(.80+.38*g)+vec3(.65,.85,1.)*s;}
else if(r<.70){float k=(r-.25)/.45;vec3 u=p/r;float ry=fb(u*13.+vec3(0.,0.,r*1.4-tm*.03)),ph=pow(N(p*78.+vec3(tm*.5,-tm*.35,tm*.4)).z,22.)*5.;o=mix(vec3(1.,.60,.13)*.95,vec3(1.,.26,.022)*.50,pow(k,.8))*(.55+.90*ry)+vec3(1.,.80,.40)*ph*(1.-.6*k);}
else{float k=(r-.70)/.30;vec3 u=p/r;float an=abs(p.z)<.004?atan(p.x,p.y):abs(p.x)<.004?atan(p.z,p.y):atan(p.x,p.z);float c=an*3.8197;float cell=floor(c),sd=mod(cell,2.)*2.-1.;vec2 q=vec2((fract(c)-.5)*1.02,(k-.5));q+=(vec2(N(p*16.).x,N(p*16.+5.).y)-.5)*.16;float rr=length(q),sw=atan(q.y,q.x)*sd;vec2 e2=vec2(cos(sw*1.),sin(sw*1.));float sp_=rr*7.-sw*.55+tm*.55;float s=.5+.5*sin(sp_*3.1416);s=mix(s,N(vec3(e2*2.6,rr*8.-tm*.5+cell*5.)).x,.55);float up=smoothstep(-.45,.45,q.x*sd);vec3 lo=vec3(.36,.045,.004),hi=vec3(1.,.40,.055);o=mix(lo,hi,clamp(s*.60+up*.55-.10,0.,1.))*(1.12-.25*k)*(.72+.55*n);o*=.62+.38*smoothstep(.50,.36,abs(q.x));}
o*=1.-.5*exp(-pow((r-.25)*70.,2.))*.6;o*=1.-.45*exp(-pow((r-.70)*80.,2.));o+=vec3(1.,.62,.22)*smoothstep(.975,.996,r)*.9;gl_FragColor=vec4(o*hot*.80,1.);}`;
    this.fm = new THREE.ShaderMaterial({ defines: { OC: 4 }, uniforms: U, vertexShader: v, fragmentShader: FR, side: THREE.DoubleSide, toneMapped: false }); const q = new THREE.CircleGeometry(R * .9995, 80, 0, Math.PI / 2); this.F = [0, 1, 2].map(i => { const f = new THREE.Mesh(q, this.fm); if (i === 1) f.rotation.y = -Math.PI / 2; if (i === 2) f.rotation.x = Math.PI / 2; G.add(f); return f; });
    // コロナ
    this.h = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ defines: { OC: 5 }, uniforms: U, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, vertexShader: `varying vec2 u;void main(){u=position.xy*3.2;vec4 c=viewMatrix*modelMatrix*vec4(0.,0.,0.,1.);c.xy+=u*${R.toFixed(1)}*length(modelMatrix[0].xyz);gl_Position=projectionMatrix*c;}`, fragmentShader: NG + 'uniform float tm;varying vec2 u;void main(){float r=length(u),e=max(r-1.,0.);if(r>3.2)discard;vec3 d=vec3(u/max(r,1e-3),0.);float n=fb(d*2.4+vec3(0.,0.,tm*.02+e*.1)),n2=fb(d*8.+vec3(1.,e*.6-tm*.04,3.)),st=pow(clamp(n*1.25+n2*.45-.36,0.,1.4),2.6);vec3 g=vec3(1.,.30,.06)*exp(-e*22.)*1.2+vec3(1.,.55,.22)*exp(-e*6.)*(.2+.9*n2)*.55+vec3(1.,.78,.55)*st*exp(-e*1.7)*.75+vec3(.95,.72,.52)*.02/(.16+e*e*1.4);gl_FragColor=vec4(g*smoothstep(.97,1.01,r)*smoothstep(3.2,2.0,r),1.);}' })); this.h.renderOrder = -48; this.h.frustumCulled = false; G.add(this.h); G.traverse(o => { o.castShadow = o.receiveShadow = false; }); this.sp = 0;
  }
  tick(dt, t) { const U = this.U; U.tm.value = t % 900; this.sp += dt * .02; const m = this._m ||= new THREE.Matrix4(); m.makeRotationY(-this.sp); U.rot.value.setFromMatrix4(m); this.G.updateMatrixWorld(true); U.inv.value.copy(this.G.matrixWorld).invert(); }
  cut(v) { this.U.cut.value = +v; for (const f of this.F) f.visible = !!v; }
}
export { VSH, lin };
