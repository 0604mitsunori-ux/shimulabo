// シミュラボ cine：質感。surf('wood',{color,scale,bump}) で、形のUVがなくても木目や布目が付く（3方向から貼る）
import { THREE, NOISE, fs, pass, lin } from './core.js';
import { onMat } from './sky.js';
// 高さ h(0〜1) と 色のこさ a を返す模様。1枚＝くり返し
const K = {
  wood: ['vec2 q=vec2(u.x*3.,u.y*.5);float w=P(q*vec2(1.,2.),vec2(3.,1.),2.)*1.2;float r=fract(u.x*8.+w*2.4);float g=P(vec2(u.x*90.,u.y*4.),vec2(90.,4.),5.);h=.55+.3*smoothstep(0.,.8,r)*smoothstep(1.,.86,r)-.25*g*g;a=.62+.38*smoothstep(0.,.75,r)*smoothstep(1.,.9,r)-.16*g;', 1],
  plank: ['float n=4.;float c=floor(u.x*n);vec2 q=vec2(fract(u.x*n),fract(u.y+c*.37));float e=smoothstep(0.,.03,q.x)*smoothstep(1.,.97,q.x)*smoothstep(0.,.006,q.y)*smoothstep(1.,.994,q.y);float w=P(vec2(q.x*2.+c*3.,u.y*2.),vec2(24.,2.),2.+c);float r=fract(q.x*3.+w*2.2);float g=P(vec2(u.x*150.,u.y*5.),vec2(150.,5.),5.);h=e*(.7+.2*r-.18*g);a=mix(.25,.72+.28*r-.14*g+.18*(h12(vec2(c,3.))-.5),e);', 1.2],
  stone: ['float c=F(u*4.,4.,1.),d=F(u*24.,24.,7.);h=.55*c+.45*d;a=.7+.3*c-.2*(1.-d);', 1],
  rock: ['float c=R(u*3.,3.,1.),d=F(u*20.,20.,7.);h=.75*c+.25*d;a=.5+.55*c-.1+.15*d;', 2.2],
  concrete: ['float c=F(u*3.,3.,1.),d=P(u*120.,vec2(120.),3.);float p=smoothstep(.86,.95,P(u*42.,vec2(42.),9.));h=.6+.12*d-.6*p;a=.82+.2*c-.1*d-.25*p;', .5],
  plaster: ['float d=F(u*18.,18.,3.);h=d;a=.9+.1*d;', .55],
  asphalt: ['vec2 q=u*46.;float d=V(q,46.);h=smoothstep(.55,.1,d);a=.62+.38*h12(floor(q))*h+.1*F(u*4.,4.,2.);', .9],
  grass: ['float c=F(u*5.,5.,1.),d=P(vec2(u.x*110.+P(u*9.,vec2(9.),4.)*6.,u.y*70.),vec2(110.,70.),3.),e=P(vec2(u.x*64.,u.y*118.+P(u*8.,vec2(8.),6.)*6.),vec2(64.,118.),8.),f=P(u*170.,vec2(170.),5.);h=.35*d+.35*e+.3*f;a=.6+.26*c+.3*h;', .8],
  soil: ['float c=F(u*5.,5.,1.),d=F(u*36.,36.,4.);h=.4*c+.6*d;a=.6+.35*d+.12*c;', 1.6],
  sand: ['float r=sin((u.y*14.+P(u*3.,vec2(3.),2.)*2.4)*6.2831853)*.5+.5;float d=P(u*160.,vec2(160.),3.);h=.55*r+.3*d;a=.86+.08*r+.1*d;', .7],
  snow: ['float c=F(u*5.,5.,1.),d=P(u*150.,vec2(150.),4.);h=c*.8+.25*d;a=.94+.06*c;', .5],
  brick: ['vec2 q=vec2(u.x*4.,u.y*8.);float o=mod(floor(q.y),2.)*.5;q.x+=o;vec2 f=fract(q),i=vec2(mod(floor(q.x),4.),floor(q.y));float e=smoothstep(0.,.04,f.x)*smoothstep(1.,.96,f.x)*smoothstep(0.,.08,f.y)*smoothstep(1.,.92,f.y);float d=F(u*30.,30.,3.);h=e*(.75+.25*d)+.12*d;a=mix(.62,.62+.38*h12(i+1.)+.12*d,e);', 1.5],
  tile: ['vec2 q=fract(u*4.);float e=smoothstep(0.,.03,q.x)*smoothstep(1.,.97,q.x)*smoothstep(0.,.03,q.y)*smoothstep(1.,.97,q.y);h=e;a=mix(.5,.94+.06*h12(floor(u*4.)),e);', 1],
  roof: ['vec2 q=vec2(u.x*6.+mod(floor(u.y*6.),2.)*.5,u.y*6.);vec2 f=fract(q);h=(1.-f.y)*.7+.3*sin(f.x*3.14159);a=.55+.45*smoothstep(0.,.14,f.y)*smoothstep(0.,.06,f.x)*smoothstep(1.,.94,f.x)*(.8+.2*h12(floor(q)));', 1.8],
  fabric: ['vec2 q=u*64.;vec2 f=fract(q)-.5;float s=mod(floor(q.x)+floor(q.y),2.);float t=s>.5?abs(f.x):abs(f.y);h=(1.-t*t*3.)*(.75+.25*h12(mod(floor(q),64.)));a=.8+.2*h;', .8],
  knit: ['vec2 q=vec2(u.x*20.,u.y*28.);float s=sign(fract(q.x)-.5);q.y+=abs(fract(q.x)-.5)*1.2;vec2 f=fract(q);h=sin(f.y*3.14159)*sin(fract(f.x*2.)*3.14159);a=.7+.3*h;', 1.6],
  leather: ['float d=V(u*26.,26.);h=smoothstep(.02,.4,d);a=.82+.18*h;', .8],
  skin: ['float d=V(u*50.,50.),c=F(u*4.,4.,2.);h=.8*smoothstep(0.,.5,d)+.2*c;a=.95+.05*c;', .16],
  metal: ['float g=P(vec2(u.x*3.,u.y*220.),vec2(3.,220.),3.);h=g;a=.88+.12*g;', .22],
  rust: ['float c=F(u*5.,5.,1.),d=F(u*32.,32.,5.);float k=smoothstep(.45,.6,c);h=.4+k*.5*d;a=mix(.95,.45+.4*d,k);', 1.4],
  paper: ['float d=F(u*30.,30.,3.),c=P(u*110.,vec2(110.),5.);h=.6*d+.4*c;a=.95+.05*d;', .25],
  bark: ['float w=P(u*4.,vec2(4.),2.);float r=R(vec2(u.x*9.+w*.9,u.y*2.),9.,3.);h=r;a=.45+.6*r;', 2.6],
  leaf: ['float c=F(u*8.,8.,1.);float v=abs(fract(u.x*6.+abs(fract(u.y*2.)-.5)*2.)-.5);h=.5+smoothstep(0.,.08,v)*.3;a=.8+.25*c;', .6],
  plastic: ['h=P(u*60.,vec2(60.),3.);a=1.;', .1],
  organ: ['float d=V(u*9.+F(u*4.,4.,3.)*.6,9.),c=F(u*5.,5.,2.);h=.6*smoothstep(0.,.7,d)+.4*c;a=.72+.35*c;', .9],
  ripple: ['float c=F(u*5.,5.,1.),d=F(u*11.,11.,5.);h=.62*c+.38*d;a=c;', 1.5],
  marble: ['float w=F(u*3.,3.,1.);float v=1.-abs(sin((u.x*2.+w*2.)*3.14159));h=.5;a=1.-.35*pow(v,7.)-.08*w;', .05],
};
const HEAD = `uniform float mode;${NOISE}
float P(vec2 x,vec2 p,float s){vec2 i=floor(x),f=fract(x);f=f*f*f*(f*(f*6.-15.)+10.);
#define H(o) h13(vec3(mod(i+o,p),s))
return mix(mix(H(vec2(0)),H(vec2(1,0)),f.x),mix(H(vec2(0,1)),H(vec2(1,1)),f.x),f.y);}
float F(vec2 x,float p,float s){float a=.5,r=0.;vec2 q=vec2(p);if(p<1.)q=vec2(1.);for(int i=0;i<5;i++){r+=a*P(x,q,s+float(i)*7.);x*=2.;q*=2.;a*=.5;}return smoothstep(.18,.82,r);}
float R(vec2 x,float p,float s){float a=.5,r=0.;vec2 q=vec2(p);for(int i=0;i<5;i++){float n=1.-abs(P(x,q,s+float(i)*3.)*2.-1.);r+=a*n*n;x*=2.;q*=2.;a*=.5;}return clamp(r*1.15,0.,1.);}
float V(vec2 x,float p){vec2 i=floor(x),f=fract(x);float a=9.,b=9.;for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){vec2 o=vec2(z,y),c=mod(i+o,p);vec2 q=o+vec2(h12(c),h12(c+37.))-f;float d=dot(q,q);if(d<a){b=a;a=d;}else if(d<b)b=d;}return sqrt(b)-sqrt(a);}
`;
const cache = new Map();
export function patTex(r, kind, size = 512) {
  const id = kind + size; if (cache.has(id)) return cache.get(id); const [code, amp] = K[kind]; const u = { px: 1 / size };
  const m = fs(`${HEAD}uniform float px;vec2 S(vec2 u){float h=.5,a=1.;${code}return vec2(h,a);}void main(){vec2 c=S(vUv);float x=S(fract(vUv+vec2(px,0.))).x-S(fract(vUv-vec2(px,0.))).x,y=S(fract(vUv+vec2(0.,px))).x-S(fract(vUv-vec2(0.,px))).x;gl_FragColor=vec4(clamp(vec2(x,y)*${(amp * size / 512 * 1.6).toFixed(3)}+.5,0.,1.),c);}`, u);
  const rt = new THREE.WebGLRenderTarget(size, size, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, depthBuffer: false, anisotropy: 8 }); const old = r.getRenderTarget(); pass(r, m, rt); r.setRenderTarget(old); m.dispose(); cache.set(id, rt.texture); return rt.texture;
}
let R0 = null; export const useMats = c => { R0 = c.r || c; };       // 最初に1回 useMats(cine)
const N9 = 'varying vec3 vOp,vOn;varying mat3 vOm;\n';
// color=明るい所の色 color2=くぼみの色 scale=1mに何回くり返すか bump=でこぼこ rot=1で模様を90度回す
// 追加の値は MeshPhysicalMaterial と同じ（clearcoat, sheen, transmission …）。vc=頂点の色を使う / world=置いた場所で模様を決める（地面など、くり返し模様の向きをそろえたいとき）
export function surf(kind, o = {}) {
  const { color = 0xffffff, color2, scale = 1, bump = 1, rough = .75, rv = .25, rot = 0, world = false, vc = false, size, macro = 0, ...rest } = o, phys = ['clearcoat', 'sheen', 'transmission', 'iridescence', 'thickness'].some(k => k in rest);
  const m = new (phys ? THREE.MeshPhysicalMaterial : THREE.MeshStandardMaterial)({ color, roughness: rough, metalness: 0, vertexColors: vc, ...rest }), c1 = lin(color), c2 = color2 != null ? lin(color2) : c1.clone().multiplyScalar(.42), ratio = c2.clone().divide(c1.clone().addScalar(.0001));
  const U = m.userData.u = { sT: { value: patTex(R0, kind, size) }, sK: { value: new THREE.Vector4(scale, bump, rv, macro) }, sR: { value: ratio } };
  return onMat(m, `surf${rot}${+world}${+(macro > 0)}`, s => {
    Object.assign(s.uniforms, U); s.vertexShader = N9 + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
mat4 oM=modelMatrix;
#ifdef USE_INSTANCING
oM=oM*instanceMatrix;
#endif
${world ? 'vOp=(oM*vec4(transformed,1.)).xyz;vOn=normalize(mat3(oM)*objectNormal);vOm=mat3(viewMatrix);' : 'vec3 oS=vec3(length(oM[0].xyz),length(oM[1].xyz),length(oM[2].xyz));vOp=position*oS;vOn=normalize(objectNormal);mat3 oQ=mat3(viewMatrix)*mat3(oM);vOm=mat3(oQ[0]/oS.x,oQ[1]/oS.y,oQ[2]/oS.z);'}`);
    s.fragmentShader = N9 + `uniform sampler2D sT;uniform vec4 sK;uniform vec3 sR;vec4 sV;vec3 sG;void sTri(){vec3 p=vOp*sK.x,w=pow(abs(vOn),vec3(5.));w/=w.x+w.y+w.z;vec4 a=texture2D(sT,${rot ? 'p.yz' : 'p.zy'}),b=texture2D(sT,${rot ? 'p.zx' : 'p.xz'}),c=texture2D(sT,${rot ? 'p.yx' : 'p.xy'});sV=a*w.x+b*w.y+c*w.z;vec2 A=a.xy-.5,B=b.xy-.5,D=c.xy-.5;sG=${rot ? 'vec3(0.,A.x,A.y)*w.x+vec3(B.y,0.,B.x)*w.y+vec3(D.y,D.x,0.)*w.z' : 'vec3(0.,A.y,A.x)*w.x+vec3(B.x,0.,B.y)*w.y+vec3(D.x,D.y,0.)*w.z'};
${macro > 0 ? 'vec4 q=texture2D(sT,p.xz*.071+.3);sV.w*=mix(1.,.55+.9*q.w,sK.w);' : ''}}
` + s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\nsTri();diffuseColor.rgb*=mix(sR,vec3(1.),clamp(sV.w,0.,1.15));').replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor+(.5-sV.z)*sK.z,.04,1.);').replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{vec3 g=vOm*sG;g-=normal*dot(g,normal);normal=normalize(normal-g*sK.y*2.2);}`);
  });
}
// ガラス・水のしずく（うしろがすける。重い透過計算は使わない）
export const glass = (o = {}) => new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: .03, metalness: 0, transparent: true, opacity: .16, clearcoat: 1, clearcoatRoughness: .02, envMapIntensity: 1.6, side: THREE.DoubleSide, depthWrite: false, ...o });
export const glow = (color = 0xffc36b, k = 4) => { const m = new THREE.MeshBasicMaterial({ color, toneMapped: false }); m.color.multiplyScalar(k); return m; };
// 角が丸い箱（光がきれいに走る）
export function rbox(w, h, d, r = .06, s = 3) { r = Math.min(r, w / 2.01, h / 2.01, d / 2.01); const g = new THREE.BoxGeometry(1, 1, 1, 2 * s + 1, 2 * s + 1, 2 * s + 1), p = g.attributes.position, n = g.attributes.normal, v = new THREE.Vector3(), c = new THREE.Vector3(), H = new THREE.Vector3(w / 2, h / 2, d / 2), f = x => { const i = Math.round((x + .5) * (2 * s + 1)); return i <= s ? -1 + i / s : (i - s - 1) / s; }; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const a = [v.x, v.y, v.z].map(x => { const i = Math.round((x + .5) * (2 * s + 1)); return i <= s ? [-1, i / s - 1] : [1, (i - s - 1) / s]; }); c.set(a[0][0] * (H.x - r), a[1][0] * (H.y - r), a[2][0] * (H.z - r)); v.set(a[0][1], a[1][1], a[2][1]); const m = Math.max(Math.abs(v.x), Math.abs(v.y), Math.abs(v.z)) || 1; v.set(Math.tan(v.x / m * Math.PI / 4) * m, Math.tan(v.y / m * Math.PI / 4) * m, Math.tan(v.z / m * Math.PI / 4) * m); if (v.lengthSq() < 1e-6) v.fromBufferAttribute(n, i); v.normalize(); n.setXYZ(i, v.x, v.y, v.z); p.setXYZ(i, c.x + v.x * r, c.y + v.y * r, c.z + v.z * r); } return g; }
// なめらかな回転体：[半径,高さ] の点を通る
export const lathe = (pts, seg = 48, n = 60) => { const c = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(p[0], p[1], 0)), false, 'centripetal'); return new THREE.LatheGeometry(c.getPoints(n).map(p => new THREE.Vector2(Math.max(0, p.x), p.y)), seg); };
// なめらかな管：点の並びと、太さ（数か、0〜1の関数）
export function tube(pts, r = .1, { seg = 48, rad = 14, closed = false } = {}) { const c = new THREE.CatmullRomCurve3(pts.map(p => p.isVector3 ? p : new THREE.Vector3(...p)), closed, 'centripetal'), g = new THREE.TubeGeometry(c, seg, 1, rad, closed), P = g.attributes.position, v = new THREE.Vector3(), q = new THREE.Vector3(); for (let i = 0; i <= seg; i++) { const k = i / seg, w = typeof r === 'function' ? r(k) : r; c.getPointAt(closed ? k % 1 : k, q); for (let j = 0; j <= rad; j++) { const n = i * (rad + 1) + j; v.fromBufferAttribute(P, n).sub(q).multiplyScalar(w).add(q); P.setXYZ(n, v.x, v.y, v.z); } } g.computeVertexNormals(); if (!closed || true) { const N = g.attributes.normal; for (let i = 0; i <= seg; i++) { const a = i * (rad + 1), b = a + rad; v.fromBufferAttribute(N, a).add(q.fromBufferAttribute(N, b)).normalize(); N.setXYZ(a, v.x, v.y, v.z); N.setXYZ(b, v.x, v.y, v.z); } } g.userData.curve = c; return g; }
// いくつもの形を1つにまとめる（描く回数をへらす）。parts=[[geo, 行列 or null, 色], …]
export function merge(parts) { let nv = 0, ni = 0; for (const [g] of parts) { nv += g.attributes.position.count; ni += g.index ? g.index.count : g.attributes.position.count; } const P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), Cc = new Float32Array(nv * 3), I = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni); let a = 0, b = 0; const v = new THREE.Vector3(), nm = new THREE.Matrix3(), col = new THREE.Color(); for (const [g, m, c] of parts) { const p = g.attributes.position, n = g.attributes.normal; if (m) nm.getNormalMatrix(m); col.set(c ?? 0xffffff); const gc = g.attributes.color; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); if (m) v.applyMatrix4(m); v.toArray(P, (a + i) * 3); v.fromBufferAttribute(n, i); if (m) v.applyMatrix3(nm).normalize(); v.toArray(N, (a + i) * 3); if (gc && c == null) { Cc[(a + i) * 3] = gc.getX(i); Cc[(a + i) * 3 + 1] = gc.getY(i); Cc[(a + i) * 3 + 2] = gc.getZ(i); } else col.toArray(Cc, (a + i) * 3); } const n0 = g.index ? g.index.count : p.count, flip = m && m.determinant() < 0; for (let i = 0; i < n0; i++) { const j = flip ? i - i % 3 + [0, 2, 1][i % 3] : i; I[b + i] = a + (g.index ? g.index.getX(j) : j); } a += p.count; b += n0; } const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(P, 3)); G.setAttribute('normal', new THREE.BufferAttribute(N, 3)); G.setAttribute('color', new THREE.BufferAttribute(Cc, 3)); G.setIndex(new THREE.BufferAttribute(I, 1)); return G; }
export const mtx = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = sx, sz = sx) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(sx, sy, sz));
export const mesh = (g, m, x = 0, y = 0, z = 0, { cast = true, recv = true, parent } = {}) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = recv; parent?.add(o); return o; };
export const KINDS = Object.keys(K);
