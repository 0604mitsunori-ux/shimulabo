// シミュラボ cine：空・大気・雲・霧（地上から宇宙まで同じ計算）
import { THREE, V3, NOISE, fs, pass, noiseTex, clamp, lin, lerp } from './core.js';
const RG = 6360, RA = 6460, BR = [5.802e-3, 13.558e-3, 33.1e-3], OZ = [.65e-3, 1.881e-3, .085e-3];
// ───────── 霧：遠くほど空の色にとける。太陽の方向は明るい。低い所ほどこい ─────────
const FG = { fgS: { value: new THREE.Vector4(0, 1, 0, 0) }, fgC: { value: V3(1, .8, .6) }, fgU: { value: new THREE.Vector4(0, 1, 0, 0) }, fgH: { value: 0 }, fgW: { value: new THREE.Vector4(0, 0, 0, 1) } };
const C = THREE.ShaderChunk;
C.fog_pars_vertex = '#ifdef USE_FOG\nvarying vec3 vFgV;\n#endif'; C.fog_vertex = '#ifdef USE_FOG\nvFgV=mvPosition.xyz;\n#endif';
C.fog_pars_fragment = '#ifdef USE_FOG\nuniform vec3 fogColor;varying vec3 vFgV;uniform vec4 fgS,fgU;uniform vec3 fgC;uniform float fgH;uniform vec4 fgW;float cst(vec2 p,float t){vec2 i=p;float c=1.;for(int n=0;n<4;n++){float q=t*(1.-3.5/float(n+1));i=p+vec2(cos(q-i.x)+sin(q+i.y),sin(q-i.y)+cos(q+i.x));c+=1./length(vec2(p.x/(sin(i.x+q)/.005),p.y/(cos(i.y+q)/.005)));}c=1.17-pow(c*.25,1.4);return pow(abs(c),8.);}\n#ifdef FOG_EXP2\nuniform float fogDensity;\n#else\nuniform float fogNear;uniform float fogFar;\n#endif\n#endif';
C.fog_fragment = `#ifdef USE_FOG
if(fgW.x>0.){vec3 wp=cameraPosition+vFgV*mat3(viewMatrix);if(wp.y<fgW.z){float k=clamp(cst(mod(wp.xz*fgW.w,6.2831853)-250.,fgW.y),0.,1.6);gl_FragColor.rgb*=1.+fgW.x*(k-.12)*exp((wp.y-fgW.z)*.1);}}
float fgD=length(vFgV);vec3 fgR=vFgV/max(fgD,1e-4);
#ifdef FOG_EXP2
float fgA=fogDensity*fgD;if(fgH>0.){float dy=dot(fgR,fgU.xyz)*fgD*fgH;fgA*=exp(-max(fgU.w*fgH,-4.))*(abs(dy)<1e-3?1.:(1.-exp(-clamp(dy,-12.,12.)))/dy);}float fogFactor=1.-exp(-fgA);
#else
float fogFactor=smoothstep(fogNear,fogFar,fgD);
#endif
float fgG=pow(max(dot(fgR,fgS.xyz),0.),7.)*fgS.w;gl_FragColor.rgb=mix(gl_FragColor.rgb,fogColor+fgC*fgG,clamp(fogFactor,0.,1.));
#endif`;
const base = s => { Object.assign(s.uniforms, FG); }; THREE.Material.prototype.onBeforeCompile = function (s) { base(s); };
// 自分の材質に手を入れるときは、必ずこれを使う（霧の値が入る）
export const onMat = (m, key, fn) => { m.onBeforeCompile = (s, r) => { base(s); fn(s, r); }; m.customProgramCacheKey = () => key; return m; };
export const fogUniforms = FG;

const ATM = `const float RG=6360.,RA=6460.;const vec3 BR=vec3(${BR}),OZ=vec3(${OZ});
float hit(vec3 o,vec3 d,float r){float b=dot(o,d),c=dot(o,o)-r*r,h=b*b-c;return h<0.?-1.:-b+sqrt(h);}
float hitN(vec3 o,vec3 d,float r){float b=dot(o,d),c=dot(o,o)-r*r,h=b*b-c;if(h<0.)return -1.;h=sqrt(h);return -b-h;}
vec3 dens(float h){return vec3(exp(-h/8.),exp(-h/1.2),max(0.,1.-abs(h-25.)/15.));}
vec3 ext(vec3 o,float tu){return exp(-(BR*o.x+vec3(4.44e-3*tu)*o.y+OZ*o.z));}
vec3 toSun(vec3 p,vec3 s,float tu){if(hitN(p,s,RG-2.)>0.)return vec3(0.);float L=hit(p,s,RA);vec3 o=vec3(0.);float a=0.;for(int i=0;i<7;i++){float b=float(i+1)/7.;b*=b;float m=(a+b)*.5*L,w=(b-a)*L;o+=dens(length(p+s*m)-RG)*w;a=b;}return ext(o,tu);}
vec4 scat(vec3 o,vec3 d,vec3 s,float tu,float tmax){float t0=0.;if(length(o)>RA){t0=hitN(o,d,RA);if(t0<0.)return vec4(0.,0.,0.,1.);}
float t1=hit(o,d,RA),g=hitN(o,d,RG);if(g>0.)t1=g;t1=min(t1,tmax);if(t1<=t0)return vec4(0.,0.,0.,1.);float L=t1-t0;vec3 od=vec3(0.),R=vec3(0.),M=vec3(0.),S=vec3(0.);float a=0.;
for(int i=0;i<24;i++){float b=float(i+1)/24.;b=length(o)>RG+60.?b:b*b;float m=t0+(a+b)*.5*L,w=(b-a)*L;vec3 p=o+d*m,k=dens(length(p)-RG)*w;vec3 oh=od+k*.5;od+=k;vec3 T=ext(oh,tu),q=toSun(p,s,tu)*T;R+=q*k.x;M+=q*k.y;float sv=smoothstep(-.18,.35,dot(normalize(p),s));S+=T*(BR*k.x+vec3(3.996e-3*tu)*k.y)*sv*sv*vec3(.55,.72,1.);a=b;}
float c=dot(d,s),gg=.8;float pr=.0596831*(1.+c*c),pm=.0795775*(1.-gg*gg)/pow(1.+gg*gg-2.*gg*c,1.5);vec3 T=ext(od,tu);return vec4((R*BR*pr+M*3.996e-3*tu*pm)*20.+S*.62,dot(T,vec3(.333)));}
`;
// 同じ計算をJSで（光の色・霧の色を決めるため）
const dens = h => [Math.exp(-h / 8), Math.exp(-h / 1.2), Math.max(0, 1 - Math.abs(h - 25) / 15)], hitJ = (o, d, r, n) => { const b = o.dot(d), c = o.lengthSq() - r * r, h = b * b - c; return h < 0 ? -1 : -b + (n ? -1 : 1) * Math.sqrt(h); }, extJ = (o, tu) => [0, 1, 2].map(i => Math.exp(-(BR[i] * o[0] + 4.44e-3 * tu * o[1] + OZ[i] * o[2])));
export function sunThrough(sun, alt = 0, tu = 1) { const p = V3(0, RG + Math.max(alt, .02), 0); if (hitJ(p, sun, RG - 2, 1) > 0) return V3(0, 0, 0); const L = hitJ(p, sun, RA), o = [0, 0, 0]; let a = 0; for (let i = 1; i <= 24; i++) { const b = (i / 24) ** 2, m = (a + b) * .5 * L, k = dens(p.clone().addScaledVector(sun, m).length() - RG); for (let j = 0; j < 3; j++) o[j] += k[j] * (b - a) * L; a = b; } return V3(...extJ(o, tu)); }
export function skyColor(d, sun, alt = 0, tu = 1) {
  const o = V3(0, RG + Math.max(alt, .02), 0), g = hitJ(o, d, RG, 1); let L = hitJ(o, d, RA); if (g > 0) L = g; const od = [0, 0, 0], R = [0, 0, 0], M = [0, 0, 0], S = [0, 0, 0]; let a = 0; const c = d.dot(sun), pr = .0596831 * (1 + c * c), pm = .0795775 * .36 / Math.pow(1.64 - 1.6 * c, 1.5);
  for (let i = 1; i <= 24; i++) { const b = (i / 24) ** 2, m = (a + b) * .5 * L, w = (b - a) * L, p = o.clone().addScaledVector(d, m), h = p.length() - RG, k = dens(h).map(v => v * w), T = extJ(od.map((v, j) => v + k[j] * .5), tu), n = p.clone().normalize(), up = n.dot(sun), l = Math.sqrt(1 - up * up), st = sunThrough(V3(l, up, 0), h, tu), sv = clamp((up + .18) / .53), s2 = (sv * sv * (3 - 2 * sv)) ** 2; [st.x, st.y, st.z].forEach((q, j) => { R[j] += q * T[j] * k[0]; M[j] += q * T[j] * k[1]; S[j] += T[j] * (BR[j] * k[0] + 3.996e-3 * tu * k[1]) * s2 * [.55, .72, 1][j]; od[j] += k[j]; }); a = b; }
  return V3(...[0, 1, 2].map(j => (R[j] * BR[j] * pr + M[j] * 3.996e-3 * tu * pm) * 20 + S[j] * .62));
}

const MAPV = `vec2 lut(vec3 d,vec3 s,float hor){float e=asin(clamp(d.y,-1.,1.))-hor;vec2 a=normalize(d.xz+1e-6),b=normalize(s.xz+1e-6);return vec2(acos(clamp(dot(a,b),-1.,1.))/3.14159265,.5+.5*sign(e)*sqrt(min(abs(e)/1.5708,1.)));}`;
const DOME = `varying vec3 vD;uniform sampler2D tL,tC,tN;uniform vec3 sun,sunC,gnd,tint,moon,moonC;uniform float hor,disc,cl,rot,st,time,gain,ngt;${NOISE}${MAPV}
vec3 stars(vec3 d){vec3 c=vec3(0.);for(int k=0;k<2;k++){float S=k==0?170.:330.;vec3 q=d*S,i=floor(q),f=fract(q)-.5;float h=h13(i+float(k)*17.);if(h>.985){float b=pow((h-.985)/.015,5.)*5.+.3;vec3 o=(vec3(h13(i+3.1),h13(i+5.7),h13(i+9.2))-.5)*.6;float r=length(f-o);float tw=.75+.25*sin(time*(1.5+h13(i+1.)*3.)+h*900.);c+=b*tw*smoothstep(.2,0.,r)*mix(vec3(1.,.8,.62),vec3(.68,.82,1.),h13(i+7.7));}}
vec3 a=normalize(vec3(.62,.38,-.68));float g=dot(d,a);float m=exp(-g*g*16.);float n=fbm3(d*4.2),u=fbm3(d*10.5+3.);c+=vec3(.05,.058,.085)*m*smoothstep(.3,.85,n)*(.4+1.1*u)+vec3(.05,.032,.022)*m*m*smoothstep(.45,.8,u);return c;}
void main(){vec3 d=normalize(vD);vec4 a=texture2D(tL,lut(d,sun,hor));float e=asin(clamp(d.y,-1.,1.))-hor;vec3 c=a.rgb;float below=smoothstep(0.,-.004,e);float tr=a.a*(1.-below);
if(st>0.)c+=stars(d)*st*tr*tr;
if(moonC.r>0.){float m=dot(d,moon);float r=acos(clamp(m,-1.,1.))/.0125;if(r<1.){vec3 x=normalize(cross(moon,vec3(.1,1.,.2))),y=cross(moon,x);vec2 q=vec2(dot(d,x),dot(d,y))/.0125;float k=fbm2(q*2.3+4.);c+=moonC*(.45+.75*smoothstep(.32,.62,k))*smoothstep(1.,.93,r)*tr;}c+=moonC*(.02*exp(-r*.35)+.0035*exp(-r*.05))*tr;}
float m=dot(d,sun);if(disc>0.)c+=sunC*disc*(smoothstep(.99996,.99998,m)*300.+pow(max(m,0.),2600.)*5.+pow(max(m,0.),260.)*.35)*(1.-below);
c=mix(c,gnd*a.a+a.rgb,below);
if(cl>0.&&e>-.02){float az=atan(d.x,d.z)/6.2831853+rot;float v=sqrt(clamp(asin(clamp(d.y,0.,1.))/1.5708,0.,1.));vec2 cp=.62/vec2(textureSize(tC,0)),cq=vec2(az,v);vec4 k=.25*(texture2D(tC,cq+cp)+texture2D(tC,cq-cp)+texture2D(tC,cq+vec2(cp.x,-cp.y))+texture2D(tC,cq+vec2(-cp.x,cp.y)));float f=smoothstep(-.004,.045,e);c=mix(c,k.rgb,clamp(k.a,0.,1.)*f*cl);}
c+=ngt*vec3(.011,.021,.052)*(1.15-.75*max(d.y,0.))*(1.-.6*below);
#ifdef ENV
c=mix(vec3(dot(c,vec3(.25,.6,.15))),c,.62);
#endif
gl_FragColor=vec4(c*tint*gain,1.);}`;
// 立体の雲を1回だけ計算して、空の絵にしておく（毎コマは軽い）
const CLOUD = `uniform vec3 sun,sunC,amb,ambL,haze;uniform float cov,seed,kind,sharp;${NOISE}
float den(vec3 p,bool hi){float h=(length(p+vec3(0.,6360.,0.))-6360.-1.3)/2.4;if(h<0.||h>1.)return 0.;vec3 q=p*vec3(1.,.8,1.);q.x+=h*.5;float w=n3(q*.16+seed+9.),b=fbm3(q*.62+seed*1.7);float thr=mix(.78,.30,cov)+(w-.5)*-.34;float d=b*1.12-thr-h*h*(.34-.12*w)-.03;d=smoothstep(0.,.13,d)*smoothstep(0.,.05,h);if(d<=0.)return 0.;if(hi){float e=fbm3(q*2.6+vec3(0.,b*3.,0.)+seed);float k=.62*sharp*(1.-d*.35);d=clamp((d-(1.-e)*k)/(1.-k*.75),0.,1.);}return d*3.2;}
float hg(float c,float g){return .0795775*(1.-g*g)/pow(1.+g*g-2.*g*c,1.5);}
void main(){float el=vUv.y*vUv.y*1.5708,az=vUv.x*6.2831853;vec3 d=vec3(sin(az)*cos(el),sin(el),cos(az)*cos(el));float R=6360.;vec3 o=vec3(0.,R,0.);
float b=dot(o,d),t0=-b+sqrt(b*b+2.*R*1.3+1.69),t1=-b+sqrt(b*b+2.*R*3.7+13.69);t1=min(t1,t0+14.);float N=84.,dt=(t1-t0)/N,t=t0+dt*(.25+.5*h12(gl_FragCoord.xy));vec3 col=vec3(0.);float T=1.,D=0.,W=0.;float c=dot(d,sun);float ph=mix(hg(c,.72),hg(c,-.18),.45)*9.+.35;
if(t0<95.)for(int i=0;i<84;i++){vec3 p=d*t;float k=den(p,true);if(k>.004){float l=0.;float s=.09;vec3 q=p;for(int j=0;j<5;j++){q+=sun*s;l+=den(q,j<2)*s;s*=1.75;}float h=clamp((length(p+vec3(0.,R,0.))-R-1.3)/2.4,0.,1.);float be=max(exp(-l*2.3),.24*exp(-l*.5));float pw=1.-.55*exp(-k*dt*7.);vec3 L=sunC*be*ph*pw+mix(ambL,amb,.3+.7*h);float a=1.-exp(-k*dt*3.1);col+=T*a*L;D+=T*a*t;W+=T*a;T*=1.-a;if(T<.01)break;}t+=dt;}
float al=1.-T;if(W>0.){D/=W;float f=1.-exp(-D*.021);col=mix(col/max(al,1e-3),haze,f);}
// うすい高い雲
vec2 uv=d.xz/(d.y+.12);float ci=fbm2(uv*vec2(.55,1.7)+seed+fbm2(uv*1.3)*.9);ci=smoothstep(.52,.86,ci+cov*.12)*.42*kind*smoothstep(.02,.3,d.y);vec3 cc=sunC*(.32+.5*pow(max(c,0.),6.))+amb*.8;float A=al+(1.-al)*ci;vec3 o2=A>0.?(col*al+cc*ci*(1.-al))/A:vec3(0.);gl_FragColor=vec4(o2,A);}`;

export class Sky {
  // sun=[x,y,z] か {el,az}(度)  clouds 0〜1  turb=空気のにごり  alt=高さkm  cirrus=うすい雲  gain=明るさ
  constructor(c, o = {}) {
    this.c = c; this.o = { sun: { el: 35, az: 40 }, turb: 1.4, alt: 0, clouds: .45, cirrus: 1, stars: null, gain: 1, fog: .00012, fogH: 0, seed: 3, ground: 0x6f7d68, area: 30, power: 1, moon: null, disc: 1, sharp: 1, drift: .0006, envK: 1, ...o };
    this.lut = new THREE.WebGLRenderTarget(128, 256, { type: c.half ? THREE.HalfFloatType : THREE.UnsignedByteType, depthBuffer: false }); this.mL = fs(`uniform vec3 s;uniform float alt,tu,hor;${ATM}void main(){float az=vUv.x*3.14159265,v=(vUv.y-.5)*2.,e=hor+sign(v)*v*v*1.5708;vec3 d=vec3(cos(az)*cos(e),sin(e),sin(az)*cos(e)),sv=vec3(sqrt(max(0.,1.-s.y*s.y)),s.y,0.);gl_FragColor=scat(vec3(0.,RG+max(alt,.02),0.),d,sv,tu,1e6);}`, { s: V3(), alt: 0, tu: 1, hor: 0 });
    const n = [768, 1536, 2560, 4096][c.q]; this.crt = new THREE.WebGLRenderTarget(n, n / 4, { type: c.half ? THREE.HalfFloatType : THREE.UnsignedByteType, depthBuffer: false, wrapS: THREE.RepeatWrapping }); this.mC = fs(CLOUD, { sun: V3(), sunC: V3(), amb: V3(), ambL: V3(), haze: V3(), cov: .5, seed: 3, kind: 1, sharp: 1 });
    const U = this.u = { tL: { value: this.lut.texture }, tC: { value: this.crt.texture }, tN: { value: null }, sun: { value: V3() }, sunC: { value: V3() }, gnd: { value: V3() }, tint: { value: V3(1, 1, 1) }, moon: { value: V3(0, 1, 0) }, moonC: { value: V3() }, hor: { value: 0 }, disc: { value: 1 }, cl: { value: 1 }, rot: { value: 0 }, st: { value: 0 }, time: { value: 0 }, gain: { value: 1 }, ngt: { value: 0 } };
    const mt = () => new THREE.ShaderMaterial({ uniforms: U, vertexShader: 'varying vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);gl_Position=p.xyww;}', fragmentShader: DOME, side: THREE.BackSide, depthWrite: false, depthFunc: THREE.LessEqualDepth, toneMapped: false }); this.dome = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), mt()); this.dome.frustumCulled = false; this.dome.renderOrder = -10; c.scene.add(this.dome);
    this.es = new THREE.Scene(); const e = new THREE.Mesh(new THREE.SphereGeometry(5, 32, 24), new THREE.ShaderMaterial({ defines: { ENV: 1 }, uniforms: { ...U, disc: { value: 0 }, st: { value: 0 } }, vertexShader: 'varying vec3 vD;void main(){vD=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: DOME, side: THREE.BackSide, depthWrite: false })); this.es.add(e);
    c.sky = this; (c.pre ||= []).push((r, cam) => { this._bakeStep(r); U.time.value = c.t; U.rot.value = c.t * this.o.drift; const s = FG.fgS.value, v = V3(this.sun.x, this.sun.y, this.sun.z).transformDirection(cam.matrixWorldInverse), u = V3(0, 1, 0).transformDirection(cam.matrixWorldInverse); s.set(v.x, v.y, v.z, this.fgK || 0); FG.fgU.value.set(u.x, u.y, u.z, cam.position.y); }); this.set({}, true);
  }
  dir(s) { if (Array.isArray(s)) return V3(...s).normalize(); if (s.isVector3) return s.clone().normalize(); const e = s.el * Math.PI / 180, a = s.az * Math.PI / 180; return V3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)); }
  // 値を変えて空を作り直す。clouds の計算は重いので、毎コマ変えるときは set(o,false)（雲と反射はそのまま）
  set(o = {}, full = true) {
    Object.assign(this.o, o); const P = this.o, c = this.c, r = c.r, s = this.sun = this.dir(P.sun), U = this.u; const hor = this.hor = -Math.acos(RG / (RG + Math.max(P.alt, .0001))); const L = this.mL.uniforms; L.s.value.copy(s); L.alt.value = P.alt; L.tu.value = P.turb; L.hor.value = hor; const ae = r.autoClear; pass(r, this.mL, this.lut);
    const T = sunThrough(s, P.alt, P.turb); this.sunCol = T; const night = this.night = clamp((-s.y - .02) / .14); U.sun.value.copy(s); U.sunC.value.copy(T); U.hor.value = hor; U.gain.value = P.gain; U.disc.value = P.disc; U.ngt.value = P.stars === 0 ? 0 : night; U.st.value = P.stars ?? Math.max(night * 1.1, clamp((P.alt - 25) / 60) * .55); if (P.moon) { U.moon.value.copy(this.dir(P.moon)); U.moonC.value.copy(lin(P.moonColor || 0xe9eeff)).multiplyScalar(P.moonK ?? 2.2); } else U.moonC.value.set(0, 0, 0);
    const az = Math.atan2(s.x, s.z), H = a => skyColor(V3(Math.sin(az + a) * .998, .06, Math.cos(az + a) * .998), s, P.alt, P.turb), side = H(1.9), near = H(.12), back = H(3.1), zen = skyColor(V3(0, 1, 0), s, P.alt, P.turb); this.zen = zen; this.horC = side.clone().lerp(back, .4); const g = lin(P.ground), k = Math.max(s.y, 0); const gl = this.gl = V3(g.x * (T.x * k * 1.1 + zen.x), g.y * (T.y * k * 1.1 + zen.y), g.z * (T.z * k * 1.1 + zen.z)); U.gnd.value.copy(gl);
    if (P.fog) { const f = c.scene.fog ||= new THREE.FogExp2(0xffffff, P.fog); f.density = P.fog; const h = this.horC.clone().multiplyScalar(P.gain); h.x += night * .012; h.y += night * .022; h.z += night * .052; f.color.setRGB(h.x, h.y, h.z); FG.fgC.value.copy(near).sub(this.horC).multiplyScalar(P.gain).max(V3()); this.fgK = 1; FG.fgH.value = P.fogH; }
    if (P.area) { const up = s.y > -.03, d = up ? s : P.moon ? this.dir(P.moon) : V3(.3, .8, .3); const m = Math.max(T.x, T.y, T.z, 1e-3), col = new THREE.Color(T.x / m, T.y / m, T.z / m); c.sun([d.x, Math.max(d.y, .02), d.z], up ? col : 0xa9bfff, up ? 5.2 * Math.pow(m, .8) * P.power : (P.moonPower ?? 1.1), P.area, P.center || [0, 0, 0]); c.sunDir = s.clone(); }
    if (full) { if ((P.clouds > 0 || P.cirrus > 0) && P.alt < 11) this.bake(T, zen, side); else { U.cl.value = 0; } c.env(this.es, P.envK); }
    r.autoClear = ae; return this;
  }
  // 雲の絵：まず小さく計算してすぐ見せ、そのあと細い帯ずつ細かくする（GPUを長くふさぐと3Dごと止まるため、1本終わるのを待ってから次）
  bake(T, zen, side) {
    const r = this.c.r, m = this.mC.uniforms, P = this.o, n = this.night; m.sun.value.copy(this.sun.y > -.05 ? this.sun : V3(this.sun.x, .1, this.sun.z).normalize()); m.sunC.value.copy(T).multiplyScalar(1.15); if (n > .5 && P.moon) { m.sun.value.copy(this.dir(P.moon)); m.sunC.value.set(.05, .065, .1); } m.amb.value.copy(zen).multiplyScalar(1.5).add(V3(.02, .032, .066).multiplyScalar(n)); m.ambL.value.copy(this.gl).multiplyScalar(.5).add(zen.clone().multiplyScalar(.55)).add(V3(.008, .013, .028).multiplyScalar(n)); m.haze.value.copy(side).add(V3(.012, .022, .052).multiplyScalar(n)); m.cov.value = P.clouds > 0 ? P.clouds : -1; m.seed.value = P.seed; m.kind.value = P.alt > 11 ? 0 : P.cirrus; m.sharp.value = P.sharp;
    const ac = r.autoClear, rt = this.crt; r.autoClear = false; this.clo ||= new THREE.WebGLRenderTarget(640, 160, { type: this.c.half ? THREE.HalfFloatType : THREE.UnsignedByteType, depthBuffer: false, wrapS: THREE.RepeatWrapping }); this.mCp ||= fs('uniform sampler2D t;void main(){gl_FragColor=texture2D(t,vUv);}', { t: this.clo.texture }); pass(r, this.mC, this.clo); rt.scissorTest = false; pass(r, this.mCp, rt); r.setRenderTarget(null); r.autoClear = ac; this.u.cl.value = 1;
    if (this.soft || rt.width <= this.clo.width) return; this.jobs = (this.jobs || []).filter(j => j.rt !== rt); this.jobs.push({ rt, y: 0, u: Object.fromEntries(Object.entries(m).map(([k, v]) => [k, v.value?.isVector3 ? v.value.clone() : v.value])) });
  }
  // 1コマに1本まで。終わっていない帯が3本たまったら待つ。帯の大きさは、コマの速さで決める
  _bakeStep(r) {
    const J = this.jobs, g = r.getContext(), now = performance.now(), d = now - (this.pt || now - 30), F = this.fences ||= []; this.pt = now; if (!J?.length || g.isContextLost()) return; while (F.length && (g.clientWaitSync(F[0][0], 0, 0) !== g.TIMEOUT_EXPIRED || now - F[0][1] > 3000)) g.deleteSync(F.shift()[0]); if (F.length > 2) return;
    this.bpx = clamp((this.bpx || 6e4) * (d < 36 ? 1.25 : d > 60 ? .7 : 1), 3.2e4, 2.6e5); this.c.calm?.(1.2);
    const j = J[J.length - 1], { rt, u } = j, w = rt.width, h = rt.height, n = Math.min(h - j.y, Math.max(4, Math.round(this.bpx / w))), m = this.mC.uniforms, keep = {}; for (const k in u) { keep[k] = m[k].value; m[k].value = u[k]; }
    const ac = r.autoClear, old = r.getRenderTarget(); r.autoClear = false; rt.scissorTest = true; rt.scissor.set(0, j.y, w, n); pass(r, this.mC, rt); rt.scissorTest = false; r.setRenderTarget(old); r.autoClear = ac; for (const k in u) m[k].value = keep[k]; j.y += n; if (j.y >= h) J.pop(); const f = g.fenceSync(g.SYNC_GPU_COMMANDS_COMPLETE, 0); if (f) F.push([f, now]); g.flush();
  }
  get baking() { return !!this.jobs?.length; }
}
