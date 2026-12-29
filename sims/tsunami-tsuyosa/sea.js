// 津波の水：上の面と、切り口の面。形（先頭の場所・深さ）は、このページの計算の数字で決まる
import { THREE } from '../../assets/cine/core.js';
import { fogUniforms } from '../../assets/cine/sky.js';
import { patTex } from '../../assets/cine/mats.js';
import { cl } from './bits.js';
const V4 = (...a) => new THREE.Vector4(...a), V3 = (...a) => new THREE.Vector3(...a), NB = 7;
const HEAD = `uniform float xf,hh,lf,T,adv,vv,sea,amp,zc,x0,wob,ts,cr,ca;uniform vec4 bx[${NB}];uniform float bk[${NB}];
float dp(vec2 p){float w=wob*smoothstep(0.,4.,zc-p.y)*min(lf,2.4)*(.34*sin(p.y*.9+1.3)+.55*sin(p.y*.37)+.2*sin(p.y*2.1+T*2.));return hh*clamp((xf+w-p.x)/lf,0.,1.);}
float wv(vec2 p,float d){return amp*(sin(p.x*1.7-T*(3.+vv))+.55*sin(p.x*1.1+p.y*1.4-T*(2.+vv))+.4*sin(p.y*2.3-p.x*.6+T*2.1))*min(1.,d/.3)*smoothstep(-40.,-13.,p.y)*smoothstep(-30.,-11.,p.x);}
float sfY(vec2 p,out float d){d=dp(p);float y=d+wv(p,d),ru=min(vv*vv*.041,.62)*min(1.,d*1.4);for(int i=0;i<${NB};i++){if(bk[i]<=0.)continue;vec4 b=bx[i];vec2 q=p-b.xy;float up=-b.z-q.x,sd=smoothstep(b.w+.9,b.w-.3,abs(q.y));if(up>0.)y+=ru*bk[i]*exp(-up*1.3)*sd;else y-=ru*.45*bk[i]*exp(-max(q.x-b.z,0.)*.55)*smoothstep(b.w+.5,b.w-.6,abs(q.y));}
if(p.x<x0){float far=smoothstep(-12.,-70.,p.x);float s=sea+(.05*sin(p.x*1.3+T*1.5)+.04*sin(p.y*1.1-p.x*.5+T*1.2))*smoothstep(-34.,-14.,p.x)*smoothstep(-44.,-14.,p.y)+far*.10*sin(p.x*.32+p.y*.13+T*.9)*smoothstep(-260.,-60.,p.x)*smoothstep(-260.,-60.,p.y);s+=ca*exp(-pow((p.x-cr-.35*sin(p.y*.5+1.)-.2*sin(p.y*1.3))/(1.5+.5*step(p.x,cr)),2.));y=max(s,y);}return y;}`;
const SKY = `uniform sampler2D tL,tC,tN;uniform vec3 sun,sunC,lit,mud,deep;uniform float hor,cl,rot,gain;
vec3 sky(vec3 d){d.y=max(d.y,.003);d=normalize(d);float e=asin(d.y)-hor;vec2 a=normalize(d.xz+1e-6),b=normalize(sun.xz+1e-6);vec3 c=texture2D(tL,vec2(acos(clamp(dot(a,b),-1.,1.))/3.14159265,.5+.5*sqrt(min(abs(e)/1.5708,1.)))).rgb;if(cl>0.){vec4 k=texture2D(tC,vec2(atan(d.x,d.z)/6.2831853+rot,sqrt(asin(clamp(d.y,0.,1.))/1.5708)));c=mix(c,k.rgb,k.a*smoothstep(0.,.05,d.y)*cl);}return c*gain;}`;
export class Flood {
  // xs:横の点の列 zs:奥行きの点の列 zc:切り口 bot(x):切り口の下のはし
  constructor(c, parent, { xs, zs, zc = 5, x0 = 0, sea = -.9, bot, cut = [-10, 50], far = 1, ts = 1, mud = 0x6a5238, deep = 0x24434a }) {
    const S = c.sky.u, lin = h => { const k = new THREE.Color(h); return V3(k.r, k.g, k.b); }; this.sea = sea; this.zc = zc; this.x0 = x0; this.c = c;
    const U = this.U = { ...fogUniforms, fogColor: { value: new THREE.Color() }, fogDensity: { value: 0 }, fogNear: { value: 0 }, fogFar: { value: 0 }, tL: S.tL, tC: S.tC, sun: S.sun, sunC: { value: V3() }, hor: S.hor, cl: S.cl, rot: S.rot, gain: S.gain, tN: { value: patTex(c.r, 'ripple') }, lit: { value: V3() }, mud: { value: lin(mud) }, deep: { value: lin(deep) }, xf: { value: -9 }, hh: { value: 0 }, lf: { value: 1.2 }, T: { value: 0 }, adv: { value: 0 }, vv: { value: 0 }, sea: { value: sea }, amp: { value: 0 }, zc: { value: zc }, x0: { value: x0 }, wob: { value: 1 }, ts: { value: ts }, cr: { value: -99 }, ca: { value: 0 }, bx: { value: Array.from({ length: NB }, () => V4()) }, bk: { value: new Array(NB).fill(0) }, far: { value: far }, fa: { value: .66 } };
    const P = [], I = [], nx = xs.length, nz = zs.length; for (const z of zs) for (const x of xs) P.push(x, 0, z); for (let j = 0; j < nz - 1; j++) for (let i = 0; i < nx - 1; i++) { const q = j * nx + i; I.push(q, q + nx, q + 1, q + 1, q + nx, q + nx + 1); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I);
    const FOAM = `float obF(vec2 p,float n){float f=0.;for(int i=0;i<${NB};i++){if(bk[i]<=0.)continue;vec4 b=bx[i];vec2 q=p-b.xy;float dx=max(abs(q.x)-b.z,0.),dz=max(abs(q.y)-b.w,0.),e=length(vec2(dx,dz));f+=bk[i]*smoothstep(.75,.0,e+n*.5);float bh=q.x-b.z;if(bh>-b.z*1.6){float w=abs(abs(q.y)-b.w-.12-max(bh+b.z,0.)*.10);f+=bk[i]*.8*smoothstep(.55,.0,w+n*.45)*exp(-max(bh,0.)*.16);f+=bk[i]*.4*smoothstep(b.w,b.w*.2,abs(q.y))*exp(-max(bh,0.)*.35)*step(0.,bh);}}return f;}`;
    const m = new THREE.ShaderMaterial({ uniforms: U, fog: true, transparent: true, side: THREE.DoubleSide, vertexShader: HEAD + `varying vec3 vP;varying float vD,vX;
#include <fog_pars_vertex>
void main(){vec3 p=(modelMatrix*vec4(position,1.)).xyz;float d;float y=sfY(p.xz,d);vD=d;vX=xf-p.x;if(p.x>=x0&&d<=.001)y=-.3;p.y=y;vP=p;vec4 mvPosition=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*mvPosition;
#include <fog_vertex>
}`, fragmentShader: HEAD + SKY + `varying vec3 vP;varying float vD,vX;uniform float far;
#include <fog_pars_fragment>
${FOAM}
void main(){vec2 p=vP.xz;bool land=p.x>=x0;if(land&&vD<.012)discard;vec3 V=cameraPosition-vP;float L=length(V);V/=L;float fl=smoothstep(.02,.5,vD)*smoothstep(x0-26.,x0-3.,p.x+hh*3.);vec2 f=vec2(p.x-adv*step(.001,hh),p.y),g=vec2(p.x+T*.35,p.y+T*.12);vec2 q=mix(g,f,fl);
float L2=1./(1.+L*.009);q*=ts;vec4 a=texture2D(tN,q*.11),b=texture2D(tN,q*vec2(.21,.34)+vec2(.3,T*.03)),e=texture2D(tN,q*.047+.4),h2=texture2D(tN,q.yx*.0113+T*.002);float fd=1./(1.+L*.02);
float eps=.12;float dd;float y0=sfY(p,dd),yx=sfY(p+vec2(eps,0.),dd),yz=sfY(p+vec2(0.,eps),dd);vec2 sl=clamp(vec2(yx-y0,yz-y0)/eps,-1.4,1.4);float tb=mix(.55,.8+min(vv*.10,.7),fl);vec3 N=normalize(vec3(-sl.x-(a.x-.5)*tb*L2-(b.x-.5)*tb*fd*1.1-(e.x-.5)*.4-(h2.x-.5)*.5*(1.-L2),1.,-sl.y-(a.y-.5)*tb*L2-(b.y-.5)*tb*fd*1.1-(e.y-.5)*.4-(h2.y-.5)*.5*(1.-L2)));
float nv=max(dot(N,V),.02),F=.02+.98*pow(1.-nv,5.);vec3 re=sky(reflect(-V,N))*mix(1.,.40,fl);
vec3 bo=mix(deep,mud,clamp(fl*.92+smoothstep(x0-14.,x0+2.,p.x)*.22*step(.001,hh),0.,1.))*(.78+.5*e.w)*lit;bo*=.66+.62*max(dot(N,sun),0.);bo*=mix(1.,.72+.56*h2.w,1.-L2);
vec3 H=normalize(V+sun);float nh=max(dot(N,H),0.),a2=.010+.02*min(L*.004,.6),dn=nh*nh*(a2-1.)+1.;vec3 sp=sunC*min(a2/(3.14159*dn*dn)*F*2.2,18.);
float n=1.-b.w,st=texture2D(tN,vec2(q.x*.045,q.y*.30+.7)).w,st2=texture2D(tN,vec2(q.x*.13+.2,q.y*.62)).w;float fo=0.,sp2=clamp(vv*.16,.15,1.);
float fr=smoothstep(lf*1.35+.4,0.,vX+(a.w-.5)*1.6)*step(.001,hh);fo+=fr*(.55+.9*smoothstep(.25,.7,b.w+a.w*.4));fo+=fl*sp2*smoothstep(.50,.80,st*.72+st2*.42)*.62*(.25+.75*L2);fo+=fl*obF(p,b.w)*sp2*1.15*smoothstep(.05,.3,vD);
fo+=ca*2.2*smoothstep(1.3,-.2,abs(p.x-cr-.5-.35*sin(p.y*.5+1.)-.2*sin(p.y*1.3)))*smoothstep(.35,.7,b.w)*(1.-fl);fo+=(1.-fl)*far*smoothstep(.66,.86,a.w*.6+e.w*.5)*.16*smoothstep(80.,10.,L);fo=clamp(fo*(.45+1.1*smoothstep(.2,.75,b.w*.7+a.w*.5)),0.,1.);
vec3 fc=vec3(.80,.77,.70)*lit*1.25*(.72+.4*max(dot(N,sun),0.));fc=mix(vec3(.92,.95,.96)*lit*1.35,fc,fl);vec3 c=mix(mix(bo,re,F)+sp,fc,fo*.88);
float al=land?clamp(.34+vD*2.4+F*.3+fo*.5,0.,.96):.97;al*=land?smoothstep(.012,.06,vD):1.;gl_FragColor=vec4(c,al);
#include <fog_fragment>
}` });
    this.top = new THREE.Mesh(g, m); this.top.frustumCulled = false; this.top.renderOrder = 3; parent.add(this.top);
    // 切り口
    if (bot) { const n = Math.round((cut[1] - cut[0]) / .1), Q = [], R = [], J = []; for (let i = 0; i <= n; i++) { const x = cut[0] + (cut[1] - cut[0]) * i / n, y = bot(x); Q.push(x, y, zc, x, y, zc); R.push(0, 1); if (i < n) { const k = i * 2; J.push(k, k + 2, k + 1, k + 1, k + 2, k + 3); } } const k = new THREE.BufferGeometry(); k.setAttribute('position', new THREE.Float32BufferAttribute(Q, 3)); k.setAttribute('t', new THREE.Float32BufferAttribute(R, 1)); k.setIndex(J);
      const w = new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, side: THREE.DoubleSide, vertexShader: HEAD + 'attribute float t;varying vec3 vP;varying float vD,vY,vB,vX;void main(){vec3 p=(modelMatrix*vec4(position,1.)).xyz;float d;float y=sfY(p.xz,d);vB=p.y;vY=y;vD=d;vX=xf-p.x;p.y=mix(p.y,max(y,p.y),t);vP=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}', fragmentShader: HEAD + SKY + `uniform float fa;varying vec3 vP;varying float vD,vY,vB,vX;
void main(){float dn=vY-vP.y,th=vY-vB;if(th<.012||(vP.x>=x0&&vD<.006))discard;float fl=smoothstep(-9.,1.,vP.x+hh)*step(.001,hh);float x=vP.x-adv*step(.001,hh);
float s1=texture2D(tN,vec2(x*.05,vP.y*.62+.2)).w,s2=texture2D(tN,vec2(x*.17+.3,vP.y*1.5)).w,s3=texture2D(tN,vec2(vP.x*.09+T*.02,vP.y*.2)).w;float k=clamp(dn/max(th,.4),0.,1.);
vec3 c=mix(mix(deep*1.9,mud*1.55,fl),mix(deep*.75,mud*.62,fl),smoothstep(0.,1.,k))*lit;c*=.84+.34*s3;c+=fl*lit*vec3(.30,.27,.21)*smoothstep(.56,.80,s1*.6+s2*.5)*clamp(vv*.2,.12,.9)*.85;
float e=smoothstep(.09,.0,dn),fr=smoothstep(lf*1.3+.3,0.,vX+(s2-.5)*1.4)*fl;c=mix(c,vec3(.85,.86,.83)*lit*1.25,clamp(e*.55+fr*(.35+.7*s2)*smoothstep(1.2,.0,dn)*.9,0.,.92));float al=mix(.60,fa,fl)+.18*k+e*.25+fr*.25;gl_FragColor=vec4(c,clamp(al,0.,.94));}` });
      this.face = new THREE.Mesh(k, w); this.face.frustumCulled = false; this.face.renderOrder = 5; parent.add(this.face); }
    (c.pre ||= []).push(() => { const s = c.sunL; if (!s) return; const k = s.intensity, z = c.sky.zen, d = Math.max(.12, c.sky.sun.y); U.sunC.value.set(s.color.r * k, s.color.g * k, s.color.b * k); U.lit.value.set(U.sunC.value.x * d * .3 + z.x * 1.3, U.sunC.value.y * d * .3 + z.y * 1.3, U.sunC.value.z * d * .3 + z.z * 1.3); });
  }
  box(i, x, z, hx, hz, k) { this.U.bx.value[i].set(x, z, hx, hz); this.U.bk.value[i] = k; }
  set(o) { for (const k in o) this.U[k].value = o[k]; return this; }
  // その場所の、水の上の面の高さ（物をうかべるため）
  at(x, z) { const U = this.U, h = U.hh.value, d = h * cl((U.xf.value - x) / U.lf.value), T = U.T.value, v = U.vv.value; return d + U.amp.value * (Math.sin(x * 1.7 - T * (3 + v)) + .55 * Math.sin(x * 1.1 + z * 1.4 - T * (2 + v)) + .4 * Math.sin(z * 2.3 - x * .6 + T * 2.1)) * Math.min(1, d / .3); }
}
