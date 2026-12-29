// シャッターの向こう・時計屋：模様（外の画像は使わない）。木・畳・ぬり壁・タイル・トタン・瓦・段ボール・布などはGPUでその場で焼く
// uTex＝色（√で入れる。頂点の色にかける）と印、uNrm＝でこぼこの向き・くぼみ・ざらつき
import { THREE, rng, PRE, VF, un } from './uchi3d-core.js';
export const TX = {}; const SC = []; let nT = 0; const L = (k, s) => { TX[k] = nT++; SC.push(s); };   // 名前と、1まいの大きさ（m）
L('flat', 1.1); L('wood', .9); L('plank', .88); L('tatami', .9); L('juraku', .8); L('wallp', .62); L('conc', 1.7); L('mosaic', .5); L('tin', .76); L('kawara', 1.1); L('card', .5); L('cloth', .4); L('kasuri', .42); L('ply', .24); L('atile', 1.2); L('vinyl', .6); L('metal', 1.); L('soil', 1.1); L('washi', .7); L('old', 1.2); L('siding', 1.0);
export const NT = nT, TS = SC;
export { noiseMaps };
// 模様のもと：なめらかなでこぼこと、つぶつぶ（256×256、くり返せる）。N1＝(大きなでこぼこ, 中, すじ, こまかい) N2＝(つぶの中心からの遠さ, 境目, 番号, こまかい境目)
function* noiseMaps(v) {
  const S = 256, A = new Uint8Array(S * S * 4), B = new Uint8Array(S * S * 4); let t = performance.now();
  const lat = (n, sd) => { const R = rng(sd * 977 + n), a = new Float32Array(n * n); for (let i = 0; i < a.length; i++) a[i] = R(); return a; };
  const lay = function* (c, base, oct, g, sd, rid) { const acc = new Float32Array(S * S); let w = 1, tw = 0, n = base; for (let o = 0; o < oct; o++, n *= 2, w *= g) { const L = lat(n, sd + o * 7), k = n / S, xi = new Int32Array(S), xj = new Int32Array(S), xf = new Float32Array(S); for (let x = 0; x < S; x++) { const q = x * k, i = Math.floor(q), f = q - i; xi[x] = i % n; xj[x] = (i + 1) % n; xf[x] = f * f * f * (f * (f * 6 - 15) + 10); } for (let y = 0, p = 0; y < S; y++) { const a = xi[y] * n, b = xj[y] * n, f = xf[y]; for (let x = 0; x < S; x++, p++) { const i = xi[x], j = xj[x], u = xf[x], r = L[a + i] + (L[a + j] - L[a + i]) * u, s = L[b + i] + (L[b + j] - L[b + i]) * u; let q = r + (s - r) * f; if (rid) { q = 1 - Math.abs(q * 2 - 1); q *= q; } acc[p] += q * w; } } tw += w; if (performance.now() - t > 8) { yield 1; t = performance.now(); } } for (let p = 0; p < acc.length; p++) A[p * 4 + c] = Math.min(255, acc[p] / tw * 255); };
  yield* lay(0, 4, 5, .5, 1); yield* lay(1, 8, 4, .55, 2); yield* lay(2, 5, 4, .5, 3, 1); yield* lay(3, 32, 3, .6, 4);
  const wor = function* (n, sd, f) { const R = rng(sd), px = new Float32Array(n * n * 2), id = new Float32Array(n * n); for (let i = 0; i < n * n; i++) { px[i * 2] = R(); px[i * 2 + 1] = R(); id[i] = R(); } for (let y = 0, p = 0; y < S; y++) { const v2 = y / S * n, j = Math.floor(v2), fy = v2 - j; for (let x = 0; x < S; x++, p++) { const u = x / S * n, i = Math.floor(u), fx = u - i; let a = 9, b = 9, k = 0; for (let dy = -1; dy < 2; dy++) for (let dx = -1; dx < 2; dx++) { const c = ((j + dy + n) % n) * n + (i + dx + n) % n, ex = dx + px[c * 2] - fx, ey = dy + px[c * 2 + 1] - fy, d = ex * ex + ey * ey; if (d < a) { b = a; a = d; k = c; } else if (d < b) b = d; } f(p, Math.sqrt(a), Math.sqrt(b) - Math.sqrt(a), id[k]); } if (!(y & 15) && performance.now() - t > 8) { yield 1; t = performance.now(); } } };
  yield* wor(8, 5, (p, a, b, k) => { B[p * 4] = Math.min(255, a * 220); B[p * 4 + 1] = Math.min(255, b * 340); B[p * 4 + 2] = k * 255; }); yield* wor(20, 9, (p, a, b) => { B[p * 4 + 3] = Math.min(255, b * 340); });
  const mk = d => { const t = new THREE.DataTexture(d, S, S, THREE.RGBAFormat, THREE.UnsignedByteType); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t; }; v.nz1 = mk(A); v.nz2 = mk(B); yield 1;
}
const K = Object.fromEntries(Object.entries(TX));
const SK = PRE + `out vec4 oC;in vec2 vU;uniform float uL,uMd;uniform sampler2D uA,uB;
vec4 N(vec2 u){return textureLod(uA,u,0.);}vec4 W(vec2 u){return textureLod(uB,u,0.);}float ss(float a,float b,float x){return smoothstep(a,b,x);}
float h1(float n){return fract(sin(n*91.345+uL*17.131)*47453.5453);}float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7))+uL)*43758.5453);}
float gl(float x,float w){x=abs(fract(x+.5)-.5);return 1.-ss(0.,w,x);}
void main(){int k=int(uL+.5);vec2 u=vU;vec4 a=N(u),b=N(u*3.+.37),d=N(u*8.+.11);float h=.5,ro=.6,mt=0.;vec3 c=vec3(.86);
 if(k==${K.flat}){c=vec3(.90+.10*(a.y-.5)+.05*(d.w-.5));h=.5+.02*(b.w-.5);ro=.55+.1*b.y;}
 // 木：たてに木目
 else if(k==${K.wood}||k==${K.plank}||k==${K.siding}){float nb=k==${K.wood}?1.:k==${K.plank}?8.:5.;vec2 q=k==${K.siding}?u.yx:u;float i=floor(q.x*nb),fx=fract(q.x*nb),r=h1(i+3.);float jx=q.y+r*.77;vec4 f=N(vec2(q.x*(k==${K.wood}?9.:14.)+r,jx*.9)),g=N(vec2(q.x*26.+r*3.,jx*2.));float w=q.x*(k==${K.wood}?5.:nb*2.2)+(N(vec2(q.x*2.+r,jx)).x-.5)*2.3+r*7.,l=pow(abs(fract(w)-.5)*2.,2.2);
  c=mix(vec3(1.),vec3(.70,.58,.46),l*.52+.35*(f.x-.35))*(.84+.26*g.x);if(nb>1.5)c*=.80+.32*r;h=.5+.07*(g.x-.5)-.05*l;ro=.52+.16*g.y;
  float kn=ss(.07,.02,length((fract(vec2(q.x*nb+r,q.y*2.+r*5.))-vec2(.5))*vec2(1.,3.2)/max(nb*.5,1.)))*step(.72,h2(vec2(i,floor(q.y*2.+r*5.))));c=mix(c,vec3(.42,.28,.18),kn*.75);
  if(nb>1.5){float e=min(fx,1.-fx);c*=1.-.72*ss(.045,.0,e);h-=.34*ss(.06,.0,e);if(k==${K.siding}){h+=.30*(1.-fx);c*=.72+.34*(1.-fx);c=mix(c,c*vec3(.72,.76,.80),ss(.45,.8,a.x)*.6);}else{float y0=fract(q.y+r),cu=ss(.006,.0,min(y0,1.-y0));c*=1.-.6*cu;h-=.25*cu;}}}
 // 畳：い草の目（u＝目の向き、v＝たて糸）
 else if(k==${K.tatami}){float x=u.x*82.,y=u.y*30.;float s=abs(sin(x*3.14159)),t=gl(y,.10);vec4 f=N(vec2(u.x*20.,u.y*1.7));c=vec3(.97,.95,.80)*(.72+.26*s)*(.86+.26*f.x)*(1.-.22*t);c=mix(c,c*vec3(1.05,.95,.76),ss(.4,.75,a.x)*.6);h=.45+.22*s-.20*t;ro=.62;}
 // ぬり壁（じゅらく）
 else if(k==${K.juraku}){float g=d.w,s=N(u*vec2(16.,9.)+.4).z;c=vec3(.88)*(.84+.24*a.x)*(.86+.24*g);c=mix(c,vec3(1.05,.96,.72),ss(.66,.86,N(u*14.).z)*.35);c*=1.-.25*ss(.72,.9,s);h=.5+.16*(g-.5)+.05*(s-.5);ro=.95;}
 // 花もようの壁紙（むかしの）
 else if(k==${K.wallp}){vec2 q=u*4.;q.x+=.5*mod(floor(q.y),2.);vec2 i=floor(q),p=fract(q)-.5;float r=length(p),t=atan(p.y,p.x)+h2(i)*2.;float fl=ss(.0,-.05,r-.20-.07*cos(t*6.)),ce=ss(.0,-.03,r-.07),lf=ss(.0,-.05,length((p-vec2(.27,-.25))*mat2(.8,.6,-.6,.8)*vec2(1.,2.2))-.15);c=vec3(.95,.91,.82)*(.95+.08*a.y);c=mix(c,vec3(.55,.66,.44),lf*.8);c=mix(c,vec3(.90,.56,.36),fl*.85);c=mix(c,vec3(.96,.82,.42),ce);c*=.94+.08*gl(u.x*40.,.3);h=.5+.03*(d.w-.5);ro=.8;}
 // コンクリートの土間
 else if(k==${K.conc}){c=vec3(.86,.85,.82)*(.76+.30*a.x+.10*(d.w-.5));c*=1.-.20*ss(.52,.78,b.x);float cr=ss(.965,.995,N(u*1.0+.2).z)*ss(.45,.6,a.y);c*=1.-.55*cr;float w=ss(.60,.72,N(u*.5+.3).x);c=mix(c,c*vec3(.70,.70,.72),w*.6);h=.5+.08*(a.x-.5)+.05*(d.w-.5)-.2*cr;ro=.70-.30*w+.1*b.y;}
 // こまかいタイル
 else if(k==${K.mosaic}){vec2 q=u*10.,i=floor(q),p=abs(fract(q)-.5);float e=max(p.x,p.y),r=h2(i),g=ss(.43,.47,e);c=vec3(.80+.30*r)*(.96+.08*b.y);c=mix(c,vec3(.62,.60,.56)*(.8+.4*a.x),g);h=.5+.22*(1.-ss(.36,.46,e))+.03*(r-.5);ro=mix(.16+.10*r,.9,g);}
 // トタン（なみ板。たてのみぞ）
 else if(k==${K.tin}){float w=.5+.5*cos(u.x*10.*6.28318);c=vec3(.90)*(.78+.24*w)*(.92+.14*a.y);float ru=ss(.56,.80,N(vec2(u.x*2.,u.y*.8)).x*.7+b.x*.35);c=mix(c,vec3(.60,.36,.22)*(.6+.7*d.w),ru*.7);h=.2+.55*w-.05*ru;ro=mix(.45,.9,ru);mt=.35*(1.-ru);}
 // 瓦：横に4枚・たてに4段。まるい山と谷
 else if(k==${K.kawara}){vec2 q=u*4.;float f=fract(q.x),y=fract(q.y),i=floor(q.y)*7.+floor(q.x),r=h1(mod(i,16.));float s=f<.62?sin(f/.62*3.14159)*-.42:sin((f-.62)/.38*3.14159)*.9;h=.42+.26*s+.20*(1.-y)-.22*ss(.07,.0,y);c=vec3(.84,.86,.90)*(.70+.36*r)*(.86+.26*a.x)*(1.-.55*ss(.10,.0,y))*(1.-.4*ss(.05,.0,min(f,1.-f)));c=mix(c,vec3(.66,.70,.52),ss(.62,.80,b.x+.15*(1.-y))*.5);ro=.42+.25*b.y;}
 // 段ボール
 else if(k==${K.card}){float s=gl(u.y*46.,.5);c=vec3(.97,.93,.86)*(.90+.10*s)*(.90+.18*a.x);c*=1.-.14*ss(.55,.8,b.x);h=.5+.05*s+.03*(a.x-.5);ro=.88;}
 // 布の目
 else if(k==${K.cloth}){float x=sin(u.x*3.14159*110.),y=sin(u.y*3.14159*110.);float w=.5+.25*(abs(x)+abs(y));c=vec3(.93)*(.80+.24*w)*(.88+.22*a.x);h=.5+.10*w+.20*(b.x-.5);ro=.95;}
 // こたつぶとん：格子と十字のかすり
 else if(k==${K.kasuri}){vec2 q=u*3.,p=fract(q)-.5,i=floor(q);float w=.5+.5*sin(u.x*340.)*sin(u.y*340.);float cr=max(ss(.035,.02,abs(p.x))*ss(.20,.17,abs(p.y)),ss(.035,.02,abs(p.y))*ss(.20,.17,abs(p.x))),st=max(gl(q.x,.07),gl(q.y,.07));c=vec3(.88+.1*w);c=mix(c,vec3(1.75,1.62,1.30),cr*.55);c=mix(c,c*vec3(.55,.52,.60),st*.75);c*=.86+.26*a.x;h=.5+.12*w+.35*(b.x-.5);ro=.95;}
 // 切り口（合板の、うすい板の重なり）
 else if(k==${K.ply}){float x=u.x*9.,i=floor(x),f=fract(x);vec4 g=N(vec2(u.x*20.,u.y*1.4));c=(mod(i,2.)<.5?vec3(1.,.92,.76):vec3(.80,.62,.43))*(.86+.22*g.x);c*=1.-.35*ss(.12,.0,f);h=.5+.05*(g.x-.5)-.10*ss(.12,.0,f);ro=.75;}
 // 通りの床のタイル：30cm角。生成り・水色・あかね、角に小さなひし形
 else if(k==${K.atile}){vec2 q=u*4.,i=floor(q),p=fract(q)-.5;float r=h2(i+3.),e=max(abs(p.x),abs(p.y)),g=ss(.470,.488,e),m=mod(i.x+i.y,2.);vec3 t=m<.5?vec3(.86,.80,.68):vec3(.74,.72,.66);if(r>.80)t=vec3(.40,.60,.60);else if(r<.12)t=vec3(.70,.40,.30);c=t*(.90+.14*h2(i))*(.88+.22*a.x);float s=abs(p.x)+abs(p.y);c=mix(c,vec3(.93,.90,.82),ss(.30,.285,s)*ss(.24,.255,s)*.5);c=mix(c,vec3(.40,.38,.35)*(.8+.4*b.x),g);c*=1.-.22*ss(.55,.8,b.x);float po=ss(.08,.03,W(u*4.).x)*step(.7,W(u*4.).z);c*=1.-.3*po;h=.5+.14*(1.-g)-.05*po+.02*(h2(i)-.5);ro=mix(.32+.20*a.x,.9,g);}
 // 台所のビニールの床
 else if(k==${K.vinyl}){vec2 q=u*4.,p=fract(q)-.5;float s=abs(p.x)+abs(p.y),r=length(p);c=vec3(.90,.84,.70);c=mix(c,vec3(.72,.44,.24),ss(.36,.34,s));c=mix(c,vec3(.93,.86,.66),ss(.27,.25,s));c=mix(c,vec3(.48,.52,.36),ss(.12,.10,r));c*=.88+.2*a.x;h=.5+.05*ss(.36,.34,s);ro=.42+.15*b.y;}
 else if(k==${K.metal}){vec4 f=N(vec2(u.x*2.,u.y*22.));c=vec3(.88)*(.88+.18*f.x)*(.92+.12*a.y);h=.5+.03*(f.x-.5);ro=.34+.18*f.y+.12*a.x;mt=1.;}
 // 土とこけと小石
 else if(k==${K.soil}){vec4 w=W(u*2.),w2=W(u*5.+.3);float st=ss(.30,.18,w.x)*step(.55,w.z),s2=ss(.26,.14,w2.x)*step(.5,w2.z);c=vec3(.62,.50,.38)*(.62+.7*a.x);c=mix(c,vec3(.42,.52,.26)*(.6+.8*d.w),ss(.50,.66,N(u*1.4+.2).x));c=mix(c,vec3(.80,.78,.74)*(.7+.5*w2.z),max(st*.0,s2)*.85);c=mix(c,vec3(.78,.76,.72)*(.7+.5*w.z),st);h=.4+.16*(d.w-.5)+.30*st+.18*s2;ro=.95;}
 else if(k==${K.washi}){float f=ss(.68,.92,N(u*vec2(3.,5.)).z)+.7*ss(.7,.93,N(u.yx*vec2(4.,3.)+.3).z);c=vec3(.97,.96,.93)*(.93+.08*a.x)-.07*f;h=.5+.04*f;ro=.92;}
 // 古い、ぬった板・鉄（はがれとさび）
 else if(k==${K.old}){c=vec3(.90)*(.84+.20*a.y+.06*(d.w-.5));float pe=ss(.60,.66,b.x*.55+a.x*.42),ru=ss(.52,.78,a.x*.5+b.y*.5);c=mix(c,vec3(.78,.76,.72)*(.8+.3*d.w),pe*.55);c=mix(c,vec3(.62,.40,.26)*(.6+.6*d.w),ru*.38);float dr=ss(.55,.9,N(vec2(u.x*4.,.3)).x)*ss(.2,.7,N(vec2(u.x*9.,u.y*.5)).y);c*=1.-.24*dr;h=.5-.05*pe+.04*ru*(d.w-.5);ro=.58+.28*max(pe,ru);}
 if(uMd<.5)oC=vec4(sqrt(clamp(c*.62,0.,1.)),mt);else{float q=clamp(h,0.,.9999)*255.;oC=vec4(floor(q)/255.,fract(q),clamp(ro,0.,1.),1.);}}`;
const AN = PRE + `out vec4 oC;in vec2 vU;uniform float uL,uSc;uniform sampler2D uT;ivec2 S;float g(ivec2 p){vec2 v=texelFetch(uT,(p+S)%S,0).rg;return v.x+v.y/255.;}
void main(){S=textureSize(uT,0);ivec2 p=ivec2(gl_FragCoord.xy);float a=g(p-ivec2(1,0)),b=g(p+ivec2(1,0)),c=g(p-ivec2(0,1)),d=g(p+ivec2(0,1)),m=0.;for(int i=0;i<8;i++){float t=float(i)*.7854;m+=g(p+ivec2(vec2(cos(t),sin(t))*4.*float(S.x)/416.));}m/=8.;vec2 n=vec2(a-b,c-d)*uSc;oC=vec4(clamp(n*.5+.5,0.,1.),clamp(.80+(g(p)-m)*3.2,0.,1.),texelFetch(uT,p,0).b);}`;
export function bakers(v) { const U = un(0), mk = (f, x) => v._raw(VF, f, { depthTest: false, depthWrite: false }, { uL: U, ...x }), K = { U, nA: un(null), nB: un(null), md: un(0), T: un(null) }; K.s = mk(SK, { uA: K.nA, uB: K.nB, uMd: K.md }); K.n = mk(AN, { uT: K.T, uSc: un(v.lite ? 4 : 7) }); return K; }
export function prebake(v, K) { const S = new THREE.Scene(); for (const m of [K.s, K.n]) { const h = new THREE.Mesh(v.tri, m); h.frustumCulled = false; S.add(h); } return K.go = v._cmp(S, v.pc).catch(() => { }); }
export function* textures(v, K) {
  const go = K.go || prebake(v, K); K.go = null; yield; v.lab = '模様のもと'; if (!v.nz1) yield* noiseMaps(v); yield; v.lab = '模様を待つ'; yield Promise.race([go, new Promise(r => setTimeout(r, 9000))]); v.lab = '模様を焼く'; K.nA.value = v.nz1; K.nB.value = v.nz2;
  const S = v.lite ? 192 : 416, r = v.rd, gl = v.gl, arr = () => { const rt = new THREE.WebGLArrayRenderTarget(S, S, NT, { depthBuffer: false, stencilBuffer: false, type: THREE.UnsignedByteType, format: THREE.RGBAFormat }), t = rt.texture; t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = false; t.anisotropy = v.lite ? 1 : Math.min(4, r.capabilities.getMaxAnisotropy()); return rt; }, A = arr(), B = arr(), tmp = new THREE.WebGLRenderTarget(S, S, { depthBuffer: false, stencilBuffer: false, type: THREE.UnsignedByteType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }), sc = new THREE.Scene(), q = new THREE.Mesh(v.tri, null); q.frustumCulled = false; sc.add(q); K.T.value = tmp.texture;
  for (let i = 0; i < NT; i++) { K.U.value = i; q.material = K.s; K.md.value = 0; r.setRenderTarget(A, i); r.render(sc, v.pc); K.md.value = 1; r.setRenderTarget(tmp); r.render(sc, v.pc); q.material = K.n; r.setRenderTarget(B, i); r.render(sc, v.pc); r.setRenderTarget(null); yield i % 3 === 2 ? 2 : 1; }
  for (const t of [A, B]) { r.state.activeTexture(gl.TEXTURE0); r.state.bindTexture(gl.TEXTURE_2D_ARRAY, r.properties.get(t.texture).__webglTexture); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); r.state.unbindTexture(); (v.rts ||= []).push(t); yield 2; } tmp.dispose(); v.U.uTex.value = A.texture; v.U.uNrm.value = B.texture; v.U.uNz.value = v.nz1;
}
{ const C = globalThis.CanvasRenderingContext2D?.prototype; if (C && !C.roundRect) C.roundRect = function (x, y, w, h, r = 0) { r = Math.max(0, Math.min(+r || 0, Math.abs(w) / 2, Math.abs(h) / 2)); this.moveTo(x + r, y); this.arcTo(x + w, y, x + w, y + h, r); this.arcTo(x + w, y + h, x, y + h, r); this.arcTo(x, y + h, x, y, r); this.arcTo(x, y, x + w, y, r); this.closePath(); }; }
