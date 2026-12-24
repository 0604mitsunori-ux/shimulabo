// 流星便：宇宙の景色（星雲・惑星・環・ブラックホール）。どれも計算で描く
import { THREE, NOISE, bakeSphere, fsMat, pass } from './core.js';
import { rockGeo, rockMaterial } from './models.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z);

// ---- 惑星の模様（rgb=色、a=高さ） -----------------------------------------
const CRATER = `
vec2 crat(vec3 p,float s,float k){vec3 q=p*s,i=floor(q),f=q-i;float h=0.,ray=0.;
 for(int x=-1;x<2;x++)for(int y=-1;y<2;y++)for(int z=-1;z<2;z++){vec3 g=vec3(x,y,z),o=h33(i+g+s*17.);if(o.z>k)continue;vec3 d=g+.5+(o-.5)*.75-f;float R=.14+.34*o.x*o.x,r=length(d)/R;
  if(r<2.6){float b=r<1.?(r*r-1.)*.75+(R>.3?.18*smoothstep(.28,.0,r):0.):0.;h+=R*(b+.42*exp(-(r-1.)*(r-1.)*20.));ray+=(1.-smoothstep(.9,2.6,r))*step(.86,o.y);}}
 return vec2(h,ray);}`;
const BODY = {
  moon: `${CRATER}
   vec4 surf(vec3 d){float m=fbm(d*1.7+4.);float mare=smoothstep(.5,.62,m+.12*fbm(d*5.));vec2 a=crat(d,2.2,.42),b=crat(d,4.7,.55),c=crat(d,10.,.6),e=crat(d,22.,.6),g=crat(d,46.,.6);
    float h=a.x*.5*(1.-mare*.6)+b.x*.26*(1.-mare*.6)+c.x*.13+e.x*.062+g.x*.03+fbm(d*30.)*.016;float t=.19+.09*fbm(d*8.)+.05*fbm(d*40.);t*=mix(1.,.46,mare);t+=(a.y*.06+b.y*.08+c.y*.05)*(.5+fbm(d*20.));return vec4(vec3(t*1.03,t,t*.95),h);}`,
  ceres: `${CRATER}
   vec4 surf(vec3 d){vec2 a=crat(d,2.8,.5),b=crat(d,6.,.6),c=crat(d,14.,.6),e=crat(d,30.,.6);float h=a.x*.42+b.x*.2+c.x*.09+e.x*.045+fbm(d*24.)*.02;float t=.09+.05*fbm(d*7.);float sp=smoothstep(.965,.99,dot(d,normalize(vec3(-.75,.28,.6))))+smoothstep(.988,.997,dot(d,normalize(vec3(-.86,.16,.48))));t+=sp*.55*smoothstep(.4,.6,fbm(d*34.));return vec4(t*1.02,t,t*.96,h);}`,
  io: `${CRATER}
   vec4 surf(vec3 d){float n=fbm(d*3.+fbm(d*4.)*1.4),n2=fbm(d*9.+7.);vec3 c=mix(vec3(.72,.55,.16),vec3(.86,.78,.44),smoothstep(.35,.65,n));c=mix(c,vec3(.52,.22,.06),smoothstep(.56,.72,n2)*.8);c=mix(c,vec3(.8,.82,.74),smoothstep(.62,.75,fbm(d*5.+20.)));
    vec3 q=d*3.4,i=floor(q),f=q-i;float v=0.,rg=0.;for(int x=-1;x<2;x++)for(int y=-1;y<2;y++)for(int z=-1;z<2;z++){vec3 g=vec3(x,y,z),o=h33(i+g+3.);if(o.z>.34)continue;float r=length(g+.5+(o-.5)*.7-f);r+=(fbm(d*30.)-.5)*.1;v=max(v,smoothstep(.13,.07,r));rg=max(rg,exp(-pow((r-.36)/.09,2.))*step(.6,o.y));}
    c=mix(c,vec3(.62,.14,.04),rg*.75);c=mix(c,vec3(.03,.02,.015),v);return vec4(c,n2*.12-v*.1);}`,
  europa: `vec4 surf(vec3 d){float a=0.;vec3 p=d*2.2;for(int i=0;i<5;i++){float n=abs(fbm(p+float(i)*9.)*2.-1.);a+=smoothstep(.055,.0,n)*.55;p=p*1.6+3.;}float b=fbm(d*4.);vec3 c=mix(vec3(.66,.63,.56),vec3(.52,.4,.28),smoothstep(.48,.68,b));c=mix(c,vec3(.34,.16,.08),clamp(a,0.,1.)*.75);return vec4(c,ridge(d*9.)*.07-a*.03);}`,
  titan: `vec4 surf(vec3 d){float b=fbm(vec3(d.x*1.2,d.y*5.,d.z*1.2));return vec4(mix(vec3(.62,.36,.1),vec3(.78,.5,.18),b),0.);}`,
  encela: `${CRATER}
   vec4 surf(vec3 d){vec2 b=crat(d,5.,.35),c=crat(d,11.,.4);float r=ridge(d*4.);float s=smoothstep(.62,.8,r)*smoothstep(.1,-.5,d.y);return vec4(vec3(.8,.86,.9)*(.85+.2*fbm(d*12.))-vec3(.42,.2,.08)*s,b.x*.16+c.x*.07+r*.08-s*.05);}`,
  neutron: `vec4 surf(vec3 d){float n=ridge(d*5.);return vec4(vec3(.5,.7,1.)*(.7+.9*n),0.);}`,
  jupiter: `vec4 surf(vec3 d){float la=asin(clamp(d.y,-1.,1.));vec3 q=d*vec3(3.2,9.,3.2);vec3 w=vec3(fbm(q),fbm(q+5.2),fbm(q+9.7))-.5;float t=la*1.+w.x*.085*cos(la);vec3 q2=d*vec3(6.,16.,6.)+w*3.2;float n=fbm(q2),fi=ridge(d*vec3(9.,34.,9.)+w*5.);
    float b=sin(t*15.5+.4)*.55+sin(t*27.+1.7)*.28+sin(t*52.)*.14;vec3 zone=vec3(.80,.70,.55),belt=vec3(.42,.21,.10),pale=vec3(.88,.83,.74),blue=vec3(.30,.33,.38);vec3 c=mix(belt,zone,smoothstep(-.42,.42,b+(n-.5)*.9));c=mix(c,pale,smoothstep(.5,.95,b+(n-.5)*.7)*.75);c=mix(c,belt*.62,smoothstep(.5,.85,fi)*.5*smoothstep(.3,-.3,b));c=mix(c,blue,smoothstep(.75,1.25,abs(la))*.62);
    vec3 s=normalize(vec3(-.62,-.38,.69));vec3 e1=normalize(cross(vec3(0.,1.,0.),s)),e2=cross(s,e1);vec2 u=vec2(dot(d,e1),dot(d,e2)*1.75);float r=length(u)/.24;if(dot(d,s)>0.&&r<2.2){float an=atan(u.y,u.x);float sw=fbm(vec3(cos(an+r*4.5)*r*2.,sin(an+r*4.5)*r*2.,r*3.)*2.2);vec3 red=mix(vec3(.62,.19,.08),vec3(.80,.42,.24),sw);c=mix(c,red,smoothstep(1.04,.86,r));c=mix(c,pale,exp(-pow((r-1.18)/.16,2.))*.7);}
    vec3 o=h33(floor(d*7.)+2.);vec3 pf=fract(d*7.)-.5-(o-.5)*.5;pf.y*=1.6;float ov=smoothstep(.2,.1,length(pf))*step(.8,o.z);c=mix(c,vec3(.92,.88,.8),ov*.55);return vec4(c*(.82+.36*n),n*.05);}`,
  saturn: `vec4 surf(vec3 d){float la=asin(clamp(d.y,-1.,1.));float n=fbm(d*vec3(3.,22.,3.)),t=la+(fbm(d*vec3(4.,8.,4.))-.5)*.03;float b=sin(t*21.)*.5+sin(t*39.+1.)*.3+sin(t*83.)*.16;vec3 c=mix(vec3(.66,.50,.28),vec3(.86,.74,.50),smoothstep(-.6,.6,b+(n-.5)*.5));c=mix(c,vec3(.50,.52,.46),smoothstep(.8,1.3,abs(la))*.6);return vec4(c,0.);}`,
  earth: `uniform sampler2D tLand;
   vec4 surf(vec3 d){float la=asin(clamp(d.y,-1.,1.));vec2 u=vec2(atan(d.z,-d.x)/6.2831853,.5+la/3.14159265);u.x=fract(u.x);vec3 w=vec3(fbm(d*22.),fbm(d*22.+4.),0.)-.5;float L=smoothstep(.38,.62,texture2D(tLand,u+w.xy*vec2(.004,.006)).r);
    float al=abs(la),dr=fbm(d*3.4+8.),mt=ridge(d*9.);vec3 forest=vec3(.028,.062,.018),desert=vec3(.36,.245,.125),grass=vec3(.115,.125,.045),snow=vec3(.78,.82,.86);float ds=smoothstep(.13,.3,al)*smoothstep(.72,.42,al)*smoothstep(.36,.56,dr);vec3 l=mix(mix(forest,grass,smoothstep(.35,.65,fbm(d*8.))),desert,ds);l=mix(l,vec3(.20,.155,.11),smoothstep(.55,.85,mt)*.55);l*=.75+.5*fbm(d*50.);l=mix(l,snow,smoothstep(1.14,1.30,al+(fbm(d*12.)-.5)*.3));
    vec3 sea=mix(vec3(.004,.016,.05),vec3(.012,.05,.10),smoothstep(.0,.4,texture2D(tLand,u).r+.12*fbm(d*10.)));sea=mix(sea,snow,smoothstep(1.27,1.36,al+(fbm(d*14.)-.5)*.16));return vec4(mix(sea,l,L),L*(.3+mt*.5));}`,
  cloud: `vec4 surf(vec3 d){float la=asin(clamp(d.y,-1.,1.));vec3 q=d*2.1;q.xz+=vec2(sin(la*6.),cos(la*6.))*.35;vec3 w=vec3(fbm(q+1.),fbm(q+3.1),fbm(q+7.7));float a=fbm(q*1.6+w*2.4),b=fbm(d*11.+w*3.),c=ridge(d*6.+w*4.);float v=smoothstep(.55,.86,a*.72+b*.34+c*.10+.04*cos(la*6.));return vec4(vec3(v),v);}`
};

// 陸の形：公開データ（Natural Earth）を読み、読めないときは計算だけの大陸にする
export async function landMask() {
  const cv = document.createElement('canvas'); cv.width = 2048; cv.height = 1024; const g = cv.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, 2048, 1024); g.fillStyle = '#fff';
  try {
    const ac = new AbortController(); const tm = setTimeout(() => ac.abort(), 5000);
    const topo = await (await fetch('https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/land-110m.json', { signal: ac.signal })).json(); clearTimeout(tm);
    const [sx, sy] = topo.transform.scale, [tx, ty] = topo.transform.translate, arcs = topo.arcs.map(a => { let x = 0, y = 0; return a.map(([p, q]) => { x += p; y += q; return [x * sx + tx, y * sy + ty]; }); });
    const ring = idx => { const o = []; for (const i of idx) { const a = i < 0 ? arcs[~i].slice().reverse() : arcs[i]; o.push(...(o.length ? a.slice(1) : a)); } return o; };
    for (const geo of topo.objects.land.geometries) for (const p of (geo.type === 'Polygon' ? [geo.arcs] : geo.arcs)) { g.beginPath(); for (const r of p) { ring(r).forEach(([lo, la], i, A) => { const px = (lo + 180) / 360 * 2048, py = (90 - la) / 180 * 1024; i && Math.abs(lo - A[i - 1][0]) < 180 ? g.lineTo(px, py) : g.moveTo(px, py); }); g.closePath(); } g.fill('evenodd'); }
  } catch (e) { let s = 5; const R = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 26; i++) { const x = R() * 2048, y = 180 + R() * 640; for (let j = 0; j < 30; j++) { g.beginPath(); g.ellipse(x + (R() - 0.5) * 330, y + (R() - 0.5) * 210, 20 + R() * 70, 16 + R() * 50, R() * 3, 0, 7); g.fill(); } } }
  const t = new THREE.CanvasTexture(cv); t.wrapS = THREE.RepeatWrapping; return t;
}

// ---- 惑星の光り方 --------------------------------------------------------
const PV = `varying vec3 vN,vP,vO;varying vec2 vUv;void main(){vO=normalize(position);vUv=uv;vN=mat3(modelMatrix)*normal;vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`;
export function planetMaterial(tex, o = {}) {
  const { w, h } = tex.userData;
  const m = new THREE.ShaderMaterial({ vertexShader: PV, uniforms: {
    tA: { value: tex }, tC: { value: o.cloud || null }, sun: { value: V(0.5, 0.5, 0.6).normalize() }, sunC: { value: V(2.6, 2.45, 2.25).multiplyScalar(o.lit ?? 1) }, amb: { value: V(...(o.amb || [0.012, 0.016, 0.024])) }, atm: { value: V(...(o.atm || [0, 0, 0])) }, atmP: { value: o.atmP || 3.4 },
    bump: { value: o.bump ?? 1 }, tx: { value: new THREE.Vector2(1 / w, 1 / h) }, time: { value: 0 }, flow: { value: o.flow || 0 }, emis: { value: V(...(o.emis || [0, 0, 0])) }, wrap: { value: o.wrap || 0 }, spec: { value: o.spec || 0 }, hit: { value: 0 } },
    fragmentShader: `varying vec3 vN,vP,vO;varying vec2 vUv;uniform sampler2D tA,tC;uniform vec3 sun,sunC,amb,atm,emis;uniform float atmP,bump,time,flow,wrap,spec,hit;uniform vec2 tx;uniform mat4 modelMatrix;
     void main(){vec3 O=normalize(vO),N=normalize(vN);vec2 uv=vUv;vec4 a;
      if(flow>0.){float la=asin(clamp(O.y,-1.,1.));float v=(sin(la*15.5+.4)*.6+.5*cos(la*3.))*flow;float p=fract(time*.05),q=fract(p+.5);vec4 A=texture2D(tA,uv+vec2(v*p,0.)),B=texture2D(tA,uv+vec2(v*q,0.));a=mix(A,B,abs(p*2.-1.));}
      else a=texture2D(tA,uv);
      if(bump>0.){float st=max(1.,length(fwidth(uv)/tx)*.7);vec2 e=tx*st;float hx=texture2D(tA,uv+vec2(e.x,0.)).a-texture2D(tA,uv-vec2(e.x,0.)).a,hy=texture2D(tA,uv+vec2(0.,e.y)).a-texture2D(tA,uv-vec2(0.,e.y)).a;float cl=max(.12,sqrt(1.-O.y*O.y));vec3 T=normalize(vec3(O.z,0.,-O.x)+1e-5),B=cross(O,T);vec3 n=O-bump*(T*hx/(2.*e.x*6.2832*cl)+B*hy/(2.*e.y*3.1416));N=normalize(mat3(modelMatrix)*n);}
      vec3 G=normalize(vN),W=normalize(cameraPosition-vP);float nl=dot(N,sun),gl=dot(G,sun);float l=wrap>0.?smoothstep(-wrap,1.,nl)*max(nl*.5+.5,0.)*1.15:max(nl,0.)*smoothstep(-.12,.12,gl);
      vec3 al=a.rgb;float sh=1.;
      #ifdef CLOUD
      float c=texture2D(tC,uv+vec2(time*.0012,0.)).a,cs=texture2D(tC,uv+vec2(time*.0012-.004,.003)).a;sh=1.-cs*.5;
      #endif
      vec3 col=al*(l*sh*sunC+amb);
      if(spec>0.){vec3 H=normalize(sun+W);float s=pow(max(dot(G,H),0.),110.)*(1.-smoothstep(.02,.1,a.a));col+=sunC*s*spec*sh*max(gl,0.);}
      #ifdef CLOUD
      col=mix(col,vec3(.60,.63,.67)*(max(gl,0.)*.92*sunC+amb*2.),c*.90);
      #endif
      float f=pow(1.-max(dot(G,W),0.),atmP);col+=atm*f*smoothstep(-.35,.6,gl)*sunC*.55;col=mix(col,atm*max(gl,0.)*sunC*.5,f*.35*step(.001,atm.b));col+=emis*al;col+=vec3(1.,.5,.2)*hit*f;gl_FragColor=vec4(col,1.);}` });
  if (o.cloud) m.defines = { CLOUD: 1 }; return m;
}
// 惑星をつつむ大気のうすい光
export function atmosphere(r, color, k = 1.045, pow = 4) {
  return new THREE.Mesh(new THREE.SphereGeometry(r * k, 72, 48), new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { c: { value: V(...color) }, sun: { value: V(0.5, 0.5, 0.6).normalize() }, p: { value: pow }, lim: { value: Math.sqrt(1 - 1 / (k * k)) } }, vertexShader: PV,
    fragmentShader: `varying vec3 vN,vP;uniform vec3 c,sun;uniform float p,lim;void main(){vec3 N=normalize(vN),W=normalize(cameraPosition-vP);float d=clamp(-dot(N,W)/lim,0.,1.);float s=smoothstep(-.45,.55,dot(N,sun));gl_FragColor=vec4(c*pow(d,p)*s,1.);}` }));
}

// ---- 星と星雲 ------------------------------------------------------------
const NEB = { // 面ごとの色と形
  1: { a: [0.012, 0.022, 0.055], b: [0.05, 0.03, 0.08], c: [0.03, 0.06, 0.11], k: 0.55 },
  2: { a: [0.03, 0.017, 0.012], b: [0.13, 0.055, 0.022], c: [0.02, 0.05, 0.07], k: 0.9 },
  3: { a: [0.02, 0.012, 0.035], b: [0.10, 0.03, 0.09], c: [0.03, 0.04, 0.12], k: 0.7 },
  4: { a: [0.008, 0.026, 0.04], b: [0.02, 0.09, 0.12], c: [0.07, 0.06, 0.03], k: 0.8 },
  5: { a: [0.035, 0.01, 0.01], b: [0.20, 0.05, 0.02], c: [0.09, 0.015, 0.12], k: 1.15 }
};
export function bakeSky(renderer, stage, size, sun) {
  const n = NEB[stage], rt = new THREE.WebGLCubeRenderTarget(size, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
  const mat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { A: { value: V(...n.a) }, B: { value: V(...n.b) }, C: { value: V(...n.c) }, k: { value: n.k }, sd: { value: stage * 13.7 }, sun: { value: sun } },
    vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec3 d;uniform vec3 A,B,C,sun;uniform float k,sd;${NOISE}
     void main(){vec3 p=normalize(d);vec3 q=p*1.6+sd;vec3 w=vec3(fbm(q),fbm(q+5.),fbm(q+9.))-.5;float n=fbm(q*1.3+w*2.6),m=fbm(q*2.7-w*2.),r=ridge(q*1.9+w*1.5);
      float band=exp(-pow(dot(p,normalize(vec3(.25,.9,.35)))*2.6+w.x*.9,2.));float dust=smoothstep(.42,.72,fbm(q*3.6+w*2.));
      float cl=smoothstep(.44,.80,n+(m-.5)*.35);vec3 c=A*(.16+.5*n*n)+B*cl*cl*(.6+1.3*r)*k+C*pow(max(m*1.4-.52,0.),2.)*3.*k*(.35+cl);c+=(vec3(.040,.037,.036)+A*.55)*band*(.10+m*m*1.4)*(1.-.75*dust);c*=1.-dust*(.45+.4*band);
      float s=max(dot(p,sun),0.);c+=vec3(1.,.86,.66)*(pow(s,900.)*30.+pow(s,60.)*.5+pow(s,8.)*.05);gl_FragColor=vec4(max(c,0.),1.);}` });
  const sc = new THREE.Scene(), me = new THREE.Mesh(new THREE.SphereGeometry(10, 32, 24), mat); sc.add(me); const cam = new THREE.CubeCamera(0.1, 100, rt); cam.update(renderer, sc);
  mat.dispose(); me.geometry.dispose(); renderer.setRenderTarget(null); return rt;
}
// 金属にうつりこむ景色（星雲＋明るい面を足して、機体の丸みが分かるようにする）
export function bakeEnv(renderer, skyTex, sunDir, key = [1, 0.95, 0.88], fill = [0.25, 0.4, 0.7]) {
  const sc = new THREE.Scene(); sc.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { t: { value: skyTex }, s: { value: sunDir }, K: { value: V(...key) }, F: { value: V(...fill) } }, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec3 d;uniform samplerCube t;uniform vec3 s,K,F;void main(){vec3 p=normalize(d);vec3 c=textureCube(t,p).rgb*2.2;float a=dot(p,s);c+=K*(smoothstep(.86,.95,a)*7.+smoothstep(.2,1.,a)*.35);c+=F*smoothstep(.45,.95,dot(p,normalize(vec3(-.6,-.35,.7))))*1.1;c+=F*.6*smoothstep(.08,.0,abs(p.y-.12))*smoothstep(-.2,.6,p.z);gl_FragColor=vec4(c,1.);}` })));
  const g = new THREE.PMREMGenerator(renderer), rt = g.fromScene(sc, 0.02, 0.1, 100); g.dispose(); renderer.setRenderTarget(null); return rt.texture;
}
export function makeStars(n) {
  const P = new Float32Array(n * 3), C = new Float32Array(n * 3), S = new Float32Array(n), T = [[1, 0.80, 0.62], [1, 0.91, 0.80], [1, 0.97, 0.93], [0.92, 0.95, 1], [0.76, 0.86, 1]];
  for (let i = 0; i < n; i++) { const u = Math.random() * 2 - 1, a = Math.random() * 6.283, r = Math.sqrt(1 - u * u); let v = V(r * Math.cos(a), u, r * Math.sin(a)); if (i % 3 === 0) { v.addScaledVector(V(0.25, 0.9, 0.35).normalize(), -v.dot(V(0.25, 0.9, 0.35).normalize()) * 0.8).normalize(); } v.multiplyScalar(900); P.set(v.toArray(), i * 3); const b = 0.10 + Math.pow(Math.random(), 12) * 6, c = T[Math.random() * 5 | 0]; C.set(c.map(x => x * b), i * 3); S[i] = 1.25 + Math.min(1.9, b * 0.42); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.setAttribute('sz', new THREE.BufferAttribute(S, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { k: { value: 1 }, t: { value: 0 } }, vertexShader: 'attribute vec3 color;attribute float sz;varying vec3 c;uniform float k,t;void main(){c=color*(.85+.15*sin(t*3.+position.x));gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_PointSize=sz*k;}', fragmentShader: 'varying vec3 c;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(c*exp(-r*r*3.2)*smoothstep(1.,.7,r),1.);}' });
  const p = new THREE.Points(g, m); p.frustumCulled = false; return p;
}

// ---- 環（すき間のある、氷のつぶの帯） ---------------------------------------
export function ringMesh(r0, r1, sun, planetR) {
  const g = new THREE.RingGeometry(r0, r1, 220, 1); const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, depthWrite: false, uniforms: { r0: { value: r0 }, r1: { value: r1 }, sun: { value: sun }, R: { value: planetR }, cen: { value: V(0, 0, 0) } },
    vertexShader: 'varying vec3 o,w;void main(){o=position;vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',
    fragmentShader: `varying vec3 o,w;uniform float r0,r1,R;uniform vec3 sun,cen;${NOISE}
     void main(){float r=length(o.xy),x=(r-r0)/(r1-r0);float fw=fwidth(x)*1.2;float n=0.,a=.5;for(int i=0;i<7;i++){float f=9.*pow(2.1,float(i));n+=a*mix(vn(vec3(x*f,float(i)*3.,1.)),.5,clamp(fw*f,0.,1.));a*=.62;}
      float d=smoothstep(0.,.06,x)*smoothstep(1.,.985,x);d*=mix(.16,1.,smoothstep(.17,.24,x));d*=1.-.94*smoothstep(.615,.625,x)*smoothstep(.69,.68,x);d*=1.-.8*smoothstep(.93,.933,x)*smoothstep(.942,.939,x);d*=.35+.95*n;
      vec3 c=mix(vec3(.42,.33,.23),vec3(.90,.82,.69),smoothstep(.1,.5,x)*(.4+n*.8));c=mix(c,vec3(.72,.7,.68),smoothstep(.69,.75,x)*.7);
      vec3 q=w-cen;float b=dot(q,sun);float pd=length(q-sun*b);float sh=b<0.?smoothstep(R*.97,R*1.03,pd):1.;vec3 vd=normalize(cameraPosition-w);float fs=pow(max(dot(-vd,sun),0.),6.);gl_FragColor=vec4(c*(sh*(.95+fs*1.6)+.012),clamp(d*1.15,0.,.97));}` });
  return new THREE.Mesh(g, m);
}

// ---- ブラックホール：光の通り道を1歩ずつ計算して描く --------------------------
export function blackHole(size, skyTex, steps = 90) {
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, defines: { STEPS: steps }, uniforms: { t: { value: skyTex }, time: { value: 0 }, tilt: { value: 0.2 }, roll: { value: 0.32 }, gain: { value: 0.40 } },
    vertexShader: 'varying vec2 u;varying vec3 w;void main(){u=uv*2.-1.;vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',
    fragmentShader: `varying vec2 u;varying vec3 w;uniform samplerCube t;uniform float time,tilt,roll,gain;${NOISE}
     vec3 bb(float k){return vec3(1.,pow(k,1.05)*.72+.06,pow(k,2.3)*.72+.01)*pow(k,1.6)*5.5;}
     void main(){float cr=cos(roll),sr=sin(roll);vec2 q=mat2(cr,-sr,sr,cr)*u*12.;float ct=cos(tilt),st=sin(tilt);
      // 遠くからまっすぐ来た光（z の奥へ進む）。円盤の面を y=0 にするため、x軸まわりに傾ける
      mat3 M=mat3(1.,0.,0.,0.,ct,st,0.,-st,ct);vec3 p=M*vec3(q,18.),v=M*vec3(0.,0.,-1.);float h2=dot(cross(p,v),cross(p,v));vec3 c=vec3(0.);float tr=1.;bool in_=false;
      for(int i=0;i<STEPS;i++){float r=length(p);if(r<1.){in_=true;break;}if(r>24.&&i>8)break;float dt=clamp(r*.13,.03,1.1);vec3 a=-1.5*h2*p/pow(r,5.);vec3 v1=v+a*dt*.5;vec3 n=p+v1*dt;float r1=length(n);vec3 a1=-1.5*h2*n/pow(max(r1,.6),5.);v=v1+a1*dt*.5;
       if(p.y*n.y<0.){vec3 x=mix(p,n,p.y/(p.y-n.y));float d=length(x.xz);if(d>2.6&&d<10.5){float an=atan(x.z,x.x),om=1.9/pow(d,1.5);float s=an+time*om*2.4;float nz=fbm(vec3(cos(s)*d*.8,d*3.4,sin(s)*d*.8))*.75+vn(vec3(cos(s*1.)*d*2.6,d*9.,sin(s)*d*2.6))*.35;float e=smoothstep(2.6,3.2,d)*smoothstep(10.5,5.,d);float k=pow(2.9/d,.62);
         vec3 dir=normalize(vec3(-x.z,0.,x.x));float be=dot(dir,-normalize(v))*sqrt(.5/d);float dop=pow(1./(1.-be*.92),2.3);float dn=clamp(e*(nz*1.7-.32),0.,1.);c+=tr*bb(clamp(k*(.72+.28*dop),0.,1.25))*dn*dop*.72;tr*=1.-dn*.82;}}
       p=n;}
      float R=length(u);if(!in_){vec3 dv=normalize(transpose(M)*v);dv.xy=mat2(cr,sr,-sr,cr)*dv.xy;c+=tr*textureCube(t,dv).rgb*1.2/gain;}
      float al=1.-smoothstep(.72,1.,R);gl_FragColor=vec4(c*gain,al);}` });
  return new THREE.Mesh(new THREE.PlaneGeometry(size, size), m);
}

// ---- 岩や氷をたくさん並べて流す帯 -------------------------------------------
export class Belt {
  constructor(geos, mat, n, { x = 70, y = [-20, 20], z = [-90, -14], s = [0.3, 2], pow = 3, shadow = false } = {}) {
    this.o = { x, y, z, s, pow }; this.g = new THREE.Group(); this.sets = geos.map(g => { const m = new THREE.InstancedMesh(g, mat, Math.ceil(n / geos.length)); m.frustumCulled = false; m.receiveShadow = shadow; this.g.add(m); return { m, a: Array.from({ length: m.count }, () => this.make({}, true)) }; }); this.d = new THREE.Object3D();
  }
  make(e, first) { const o = this.o, r = (a, b) => a + Math.random() * (b - a); e.z = r(...o.z); const w = o.x + -e.z * 0.75; e.x = first ? r(-w, w) : w; e.y = r(...o.y) * (1 - e.z * 0.012); e.s = o.s[0] + Math.random() ** o.pow * (o.s[1] - o.s[0]); if (e.z > -22) e.s = Math.min(e.s, 1.1); e.r = V(r(0, 6), r(0, 6), r(0, 6)); e.v = V(r(-0.4, 0.4), r(-0.4, 0.4), r(-0.4, 0.4)); e.k = r(0.9, 1.1); return e; }
  update(dt, speed) { const d = this.d, o = this.o; for (const { m, a } of this.sets) { for (let i = 0; i < a.length; i++) { const e = a[i]; e.x -= speed * e.k * dt; if (e.x < -(o.x - e.z * 0.75)) this.make(e); d.position.set(e.x, e.y, e.z); d.rotation.set(e.r.x += e.v.x * dt, e.r.y += e.v.y * dt, e.r.z); d.scale.setScalar(e.s); d.updateMatrix(); m.setMatrixAt(i, d.matrix); } m.instanceMatrix.needsUpdate = true; } }
}

// ---- 面ごとの景色を組み立てる ----------------------------------------------
// 返り値：{ group, sun, bodies（弾を曲げる天体の作り方）, update(t,dt,speed), look（色の仕上げ） }
export class Space {
  constructor(renderer, noise, q) { this.r = renderer; this.noise = noise; this.q = q; this.tex = {}; this.sky = {}; this.env = {}; this.big = q >= 1 ? 2048 : 1024; this.small = q >= 1 ? 1024 : 512; }
  t(name, size) { return this.tex[name] = this.tex[name] || bakeSphere(this.r, BODY[name], size, name === 'earth' ? { tLand: { value: this.land } } : {}, size > 1024 ? 16 : 6); }
  // 少しずつ作る仕事の一覧（題名の画面のうらで進める）
  jobs(stage) {
    const S = this.big, s = this.small, J = [() => { const c = STAGE[stage]; this.sky[stage] = this.sky[stage] || bakeSky(this.r, stage, this.q >= 2 ? 1024 : 512, V(...c.sun).normalize()); }, () => { const c = STAGE[stage]; this.env[stage] = this.env[stage] || bakeEnv(this.r, this.sky[stage].texture, V(...c.sun).normalize(), c.key, c.fill); }];
    const need = { 1: [['earth', S], ['cloud', S], ['moon', s]], 2: [['ceres', s], ['moon', s]], 3: [['jupiter', S], ['io', s], ['europa', s]], 4: [['saturn', S], ['encela', s], ['titan', s]], 5: [['neutron', s]] }[stage];
    for (const [n, z] of need) J.push(() => this.t(n, z)); return J;
  }
  body(kind) { // 弾を曲げる天体
    const B = {
      moon: { name: '月', g: '1.62', R: 2.5, mu: 520, mat: { bump: 0.05 } }, ceres: { name: '準惑星ケレス', g: '0.28', R: 2.0, mu: 400, mat: { bump: 0.05 } },
      io: { name: 'イオ', g: '1.80', R: 2.5, mu: 560, mat: { bump: 0.05, amb: [0.02, 0.016, 0.02] } }, europa: { name: 'エウロパ', g: '1.31', R: 2.2, mu: 480, mat: { bump: 0.05, amb: [0.02, 0.02, 0.026] } },
      encela: { name: 'エンケラドス', g: '0.11', R: 1.8, mu: 380, mat: { bump: 0.05 } }, titan: { name: 'タイタン', g: '1.35', R: 2.9, mu: 600, mat: { bump: 0, wrap: 0.3, atm: [0.9, 0.55, 0.2], atmP: 2.6 }, air: [0.55, 0.3, 0.1] },
      neutron: { name: '中性子星', g: '約1兆', R: 1.15, mu: 1500, mat: { bump: 0, emis: [2.2, 2.8, 4.2], atm: [0.5, 0.7, 1] }, air: [0.8, 1.2, 2.6] }
    }[kind];
    const m = planetMaterial(this.t(kind, this.small), B.mat), g = new THREE.Group(), s = new THREE.Mesh(new THREE.SphereGeometry(B.R, 72, 48), m); g.add(s); if (B.air) { const a = atmosphere(B.R, B.air, 1.22, 2.6); a.material.uniforms.sun.value = m.uniforms.sun.value; g.add(a); } s.rotation.set(0.2, Math.random() * 6, 0.15); s.castShadow = false;
    m.uniforms.sun.value.set(...STAGE[this.stage].sun).normalize(); return { ...B, kind, group: g, mesh: s, mat: m };
  }
  build(stage) {
    if (this.group) { this.group.removeFromParent(); this.group.traverse(o => { if (o.geometry && !o.geometry.userData.keep) o.geometry.dispose(); }); }
    this.stage = stage; const c = STAGE[stage], sun = V(...c.sun).normalize(), G = this.group = new THREE.Group(), low = this.q < 1; this.upd = []; this.belts = [];
    const sky = new THREE.Mesh(new THREE.SphereGeometry(950, 32, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { t: { value: this.sky[stage].texture } }, vertexShader: 'varying vec3 d;void main(){d=(modelMatrix*vec4(position,0.)).xyz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 d;uniform samplerCube t;void main(){gl_FragColor=vec4(textureCube(t,normalize(d)).rgb,1.);}' })); sky.renderOrder = -10; G.add(sky);
    this.stars = this.stars || makeStars(low ? 2200 : 5200); this.stars.geometry.userData.keep = true; this.stars.renderOrder = -9; G.add(this.stars); const st = this.stars; this.upd.push((t, dt, sp) => { st.rotation.y += dt * sp * 0.00012; st.material.uniforms.t.value = t; });
    const rocks = this.rocks = this.rocks || [1, 2, 3, 4].map(i => { const g = rockGeo(i * 5 + 1, low ? 3 : 6); g.userData.keep = true; return g; });
    const sunU = m => { m.uniforms.sun.value.copy(sun); return m; };
    if (stage === 1) {
      const e = new THREE.Mesh(new THREE.SphereGeometry(120, 144, 96), sunU(planetMaterial(this.t('earth'), { cloud: this.t('cloud'), bump: 0.012, atm: [0.25, 0.52, 1.0], atmP: 3, spec: 1.1 }))); const a = atmosphere(120, [0.32, 0.72, 1.7], 1.035, 3.2); a.material.uniforms.sun.value.copy(sun); const g = new THREE.Group(), la = 26 * Math.PI / 180, lo = (128 + 180) * Math.PI / 180, ax = new THREE.Group(); ax.quaternion.setFromUnitVectors(V(-Math.cos(lo) * Math.cos(la), Math.sin(la), Math.sin(lo) * Math.cos(la)), V(0.10, 0.80, 0.60).normalize()); ax.add(e); g.add(ax, a); g.position.set(-10, -148, -150); G.add(g); this.upd.push((t, dt) => { e.rotation.y += dt * 0.008; e.material.uniforms.time.value = t; g.position.y -= dt * 0.18; g.position.x -= dt * 0.12; });
      this.addBelt([...rocks], { n: low ? 40 : 110, y: [-26, 26], z: [-110, -26], s: [0.1, 0.55] }, { color: 0x77726c, haze: [0.010, 0.016, 0.034, 0.016] });
    }
    if (stage === 2) {
      const far = new THREE.Mesh(new THREE.SphereGeometry(16, 72, 48), sunU(planetMaterial(this.t('ceres'), { bump: 0.05 }))); far.position.set(58, 20, -190); G.add(far); this.upd.push((t, dt) => { far.rotation.y += dt * 0.03; far.position.x -= dt * 0.5; });
      this.addBelt(rocks, { n: low ? 150 : 520, y: [-30, 30], z: [-170, -13], s: [0.25, 5], pow: 4 }, { color: 0x7d7268, dark: 0x2a2420, haze: [0.050, 0.030, 0.018, 0.014] }); this.haze(low ? 8 : 16, [0.050, 0.028, 0.015], 34, [-120, -40]);
    }
    if (stage === 3) {
      const j = new THREE.Mesh(new THREE.SphereGeometry(230, 192, 128), sunU(planetMaterial(this.t('jupiter'), { bump: 0, flow: 0.10, wrap: 0.18, atm: [0.75, 0.55, 0.4], atmP: 4, lit: 0.55, amb: [0.004, 0.004, 0.007] }))), ax = new THREE.Group(); ax.add(j); ax.rotation.set(-1.02, 0, 0.10); const g = new THREE.Group(); g.add(ax); const a = atmosphere(230, [0.6, 0.42, 0.3], 1.012, 3); a.material.uniforms.sun.value.copy(sun); g.add(a); g.position.set(30, -212, -250); j.rotation.y = 0.62; G.add(g); this.upd.push((t, dt) => { j.material.uniforms.time.value = t; j.rotation.y += dt * 0.006; });
      this.flash = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, uniforms: { a: { value: 0 } }, vertexShader: 'varying vec2 u;void main(){u=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u;uniform float a;void main(){float r=length(u);gl_FragColor=vec4(vec3(.7,.8,1.6)*a*exp(-r*r*7.),1.);}' })); G.add(this.flash); let ft = 0; const f = this.flash; this.upd.push((t, dt) => { ft -= dt; if (ft < 0) { ft = 0.5 + Math.random() * 2.2; f.position.set(-70 + Math.random() * 100, -44 - Math.random() * 26, -110); f.scale.setScalar(14 + Math.random() * 30); f.material.uniforms.a.value = 1.4; } f.material.uniforms.a.value *= Math.exp(-dt * (9 + 8 * Math.sin(t * 60))); });
      this.addBelt(rocks, { n: low ? 30 : 90, y: [-24, 24], z: [-90, -20], s: [0.1, 0.7] }, { color: 0x8c7a66, haze: [0.05, 0.030, 0.026, 0.014] });
    }
    if (stage === 4) {
      const s = new THREE.Mesh(new THREE.SphereGeometry(62, 144, 96), sunU(planetMaterial(this.t('saturn'), { bump: 0, flow: 0.05, wrap: 0.16, atm: [0.8, 0.68, 0.42], atmP: 4, lit: 0.62 }))); const g = new THREE.Group(); s.scale.y = 0.902; g.add(s); const ri = ringMesh(77, 146, sun, 62); ri.rotation.x = -Math.PI / 2; g.add(ri); g.position.set(38, 14, -235); g.rotation.set(0.30, 0, -0.24); G.add(g); g.updateMatrixWorld(true); ri.material.uniforms.cen.value.copy(g.position); this.upd.push((t, dt) => { s.material.uniforms.time.value = t; g.position.x -= dt * 0.22; ri.material.uniforms.cen.value.copy(g.position); });
      this.addBelt(rocks, { n: low ? 170 : 620, y: [-13, -5.5], z: [-120, -8], s: [0.12, 1.7], pow: 3.4 }, { color: 0xc9d6df, dark: 0x5f7683, spark: 1, roughness: 0.5, haze: [0.020, 0.036, 0.048, 0.010] }); this.addBelt(rocks, { n: low ? 60 : 200, y: [8, 26], z: [-120, -22], s: [0.1, 1.1], pow: 3.4 }, { color: 0xc9d6df, dark: 0x5f7683, spark: 1, roughness: 0.5, haze: [0.020, 0.036, 0.048, 0.010] }); this.haze(low ? 8 : 18, [0.045, 0.085, 0.115], 40, [-90, -34]);
    }
    if (stage === 5) {
      const b = blackHole(150, this.sky[5].texture, low ? 46 : this.q >= 2 ? 110 : 80); b.position.set(16, 6, -120); G.add(b); this.hole = b; this.upd.push((t, dt) => { b.material.uniforms.time.value = t; b.material.uniforms.roll.value = 0.34 + Math.sin(t * 0.05) * 0.1; });
      this.addBelt(rocks, { n: low ? 100 : 320, y: [-22, 22], z: [-100, -13], s: [0.12, 2.4], pow: 4.4 }, { color: 0x6b5a52, dark: 0x1c1512, haze: [0.040, 0.014, 0.010, 0.012] }); this.haze(low ? 8 : 16, [0.15, 0.045, 0.02], 36, [-80, -34]);
    }
    this.streaks(low ? 60 : 150); return { group: G, sun, look: c };
  }
  addBelt(geos, o, m) { const b = new Belt(geos, rockMaterial(this.noise, { ...m, scale: 0.6 }), o.n, o); this.group.add(b.g); this.belts.push(b); this.upd.push((t, dt, sp) => b.update(dt, sp * 1.15)); }
  // 遠くにただよう、ちりの雲
  haze(n, color, size, z) {
    const geo = new THREE.PlaneGeometry(1, 1), g = new THREE.Group();
    for (let i = 0; i < n; i++) { const m = new THREE.Mesh(geo, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: { value: this.noise }, c: { value: V(...color).multiplyScalar(0.5 + Math.random() * 0.8) }, o: { value: new THREE.Vector2(Math.random(), Math.random()) } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u;uniform sampler2D t;uniform vec3 c;uniform vec2 o;void main(){vec2 p=u*2.-1.;float r=dot(p,p);float n=texture2D(t,u*.42+o).r*.7+texture2D(t,u*.9-o).g*.5;gl_FragColor=vec4(c*max(0.,n-.35)*2.*pow(max(0.,1.-r),1.8),1.);}' })); m.position.set((Math.random() - 0.5) * 190, (Math.random() - 0.5) * 62, z[0] + Math.random() * (z[1] - z[0])); m.scale.setScalar(size * (1 + Math.random() * 1.3)); m.rotation.z = Math.random() * 6; m.userData.k = 0.55 + Math.random() * 0.4; g.add(m); }
    this.group.add(g); this.upd.push((t, dt, sp) => { for (const m of g.children) { m.position.x -= sp * dt * m.userData.k; m.rotation.z += dt * 0.012; if (m.position.x < -130) m.position.x += 260; } });
  }
  // 手前を流れる細かいちり（速さが伝わる）
  streaks(n) {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, -1, 0, 1, -1, 0, 1, 1, 0, 0, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const a = new Float32Array(n * 4); for (let i = 0; i < n; i++) a.set([Math.random(), Math.random() * 2 - 1, Math.random(), Math.random()], i * 4); g.setAttribute('a', new THREE.InstancedBufferAttribute(a, 4)); g.instanceCount = n;
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { s: { value: 0 }, L: { value: 1 } }, vertexShader: `attribute vec4 a;uniform float s,L;varying float f,b;void main(){float z=mix(-26.,12.,a.z);float W=46.-z*.7;float x=mod(a.x*W*2.-s*(1.6+a.w*.9),W*2.)-W;f=position.x;b=.10+.5*a.w*a.w;vec3 p=vec3(x+position.x*L*(.5+a.w),a.y*(15.-z*.4),z);p.y+=position.y*(.012+.012*a.w);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`, fragmentShader: 'varying float f,b;void main(){gl_FragColor=vec4(vec3(.75,.85,1.)*b*(1.-f)*smoothstep(0.,.06,f),1.);}' });
    const me = new THREE.Mesh(g, m); me.frustumCulled = false; this.group.add(me); this.upd.push((t, dt, sp) => { m.uniforms.s.value += dt * sp; m.uniforms.L.value = 0.25 + sp * 0.075; });
  }
  update(t, dt, sp) { for (const f of this.upd) f(t, dt, sp); }
}
// 太陽の向き・光の色・色の仕上げ（tint/lift）
export const STAGE = {
  1: { sun: [0.62, 0.52, 0.42], key: [1, 0.96, 0.9], fill: [0.22, 0.42, 0.85], light: 3.1, lc: 0xfff3e2, hemi: [0x4f7fc0, 0x0b1a33, 0.5], tint: [1.0, 1.0, 1.02], lift: [0, 0.002, 0.008], rays: 0.75, name: '月をこえて', en: 'BEYOND THE MOON' },
  2: { sun: [0.55, 0.45, 0.55], key: [1, 0.9, 0.76], fill: [0.45, 0.26, 0.14], light: 3.2, lc: 0xffe6c6, hemi: [0x8a6a4c, 0x1b120c, 0.42], tint: [1.05, 0.99, 0.93], lift: [0.007, 0.003, 0], rays: 0.4, name: '小惑星帯', en: 'ASTEROID BELT' },
  3: { sun: [0.72, 0.42, 0.34], key: [1, 0.93, 0.84], fill: [0.55, 0.32, 0.2], light: 2.8, lc: 0xffeeda, hemi: [0x5a5a9a, 0x5a3018, 0.62], tint: [1.03, 0.98, 1.0], lift: [0.005, 0, 0.008], rays: 0.4, name: '木星の嵐', en: 'JUPITER STORM' },
  4: { sun: [0.5, 0.55, 0.5], key: [1, 0.97, 0.9], fill: [0.2, 0.5, 0.62], light: 3.3, lc: 0xfff6e8, hemi: [0x6fb4cf, 0x18303c, 0.6], tint: [0.97, 1.01, 1.04], lift: [0, 0.004, 0.009], rays: 0.4, name: '土星の環', en: 'RINGS OF SATURN' },
  5: { sun: [0.38, 0.3, -0.25], key: [1, 0.55, 0.25], fill: [0.5, 0.2, 0.62], light: 3.0, lc: 0xffb070, hemi: [0x9a4a30, 0x2a1030, 0.7], tint: [1.06, 0.97, 0.95], lift: [0.008, 0, 0.004], rays: 0, name: 'ブラックホール', en: 'EVENT HORIZON' }
};
