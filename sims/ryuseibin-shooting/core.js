// 流星便：描画の土台（HDRで描いて、光のにじみ・空間のゆがみ・映画風の色を足す）
// 画像ファイルは1枚も使わず、模様はすべてその場で計算して作る
import * as THREE from '../../assets/three/three.module.js';
export { THREE };

// ---- GLSL の部品 -------------------------------------------------------
export const NOISE = `
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h13(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
vec3 h33(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*f*(f*(f*6.-15.)+10.);
 return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),
            mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*vn(p);p=p*2.03+vec3(11.3,5.7,8.1);a*=.5;}return s;}
float ridge(vec3 p){float a=.5,s=0.;for(int i=0;i<5;i++){float n=1.-abs(vn(p)*2.-1.);s+=a*n*n;p=p*2.07+vec3(3.1,7.7,1.9);a*=.5;}return s;}
`;
const VS = `varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}`;

// ---- 画面いっぱいの1枚を描く ------------------------------------------
const quadGeo = new THREE.BufferGeometry();
quadGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
quadGeo.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 0, 2, 0, 0, 2]), 2));
const quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const quadMesh = new THREE.Mesh(quadGeo); quadMesh.frustumCulled = false;
const quadScene = new THREE.Scene(); quadScene.add(quadMesh);
export function pass(renderer, mat, target) {
  quadMesh.material = mat; renderer.setRenderTarget(target); renderer.render(quadScene, quadCam);
}
export const fsMat = (frag, uniforms, extra = {}) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: frag, uniforms, depthTest: false, depthWrite: false, ...extra });

// ---- 惑星などの模様を1回だけ計算して、絵にしておく（正距円筒） ----------
// body は vec4 surf(vec3 d) … d=球の表面の向き、rgb=色（光の強さに比例する値）、a=高さ
export function bakeSphere(renderer, body, w = 1024, uniforms = {}, strips = 8) {
  const h = w / 2;
  const rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, depthBuffer: false, anisotropy: 4 });
  const m = fsMat(`varying vec2 vUv;${NOISE}\n${body}\nvoid main(){float a=vUv.x*6.2831853,t=(1.-vUv.y)*3.14159265;vec3 d=vec3(-cos(a)*sin(t),cos(t),sin(a)*sin(t));gl_FragColor=surf(d);}`, uniforms);
  // 弱い端末で一度に計算しすぎて固まらないように、横に切って少しずつ描く
  rt.scissorTest = true;
  for (let i = 0; i < strips; i++) {
    const y0 = Math.floor(h * i / strips), y1 = Math.floor(h * (i + 1) / strips);
    rt.scissor.set(0, y0, w, y1 - y0);
    rt.texture.generateMipmaps = i === strips - 1;
    const ac = renderer.autoClear; renderer.autoClear = false; pass(renderer, m, rt); renderer.autoClear = ac;
  }
  renderer.setRenderTarget(null); m.dispose();
  rt.texture.userData = { w, h, rt };
  return rt.texture;
}

// くり返しても継ぎ目が出ない雲の模様（r,g,b,a それぞれ別の模様）
export function noiseTex(renderer, size = 512) {
  const rt = new THREE.WebGLRenderTarget(size, size, { type: THREE.UnsignedByteType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, depthBuffer: false });
  const m = fsMat(`varying vec2 vUv;${NOISE}
  float pn(vec2 x,float per,float s){vec2 i=floor(x),f=fract(x);f=f*f*f*(f*(f*6.-15.)+10.);
    #define H(o) h13(vec3(mod(i+o,per),s))
    return mix(mix(H(vec2(0)),H(vec2(1,0)),f.x),mix(H(vec2(0,1)),H(vec2(1,1)),f.x),f.y);}
  float pf(vec2 u,float per,float s){float a=.5,r=0.;for(int i=0;i<6;i++){r+=a*pn(u*per,per,s+float(i)*7.);per*=2.;a*=.5;}return r;}
  float pr(vec2 u,float per,float s){float a=.5,r=0.;for(int i=0;i<5;i++){float n=1.-abs(pn(u*per,per,s+float(i)*3.)*2.-1.);r+=a*n*n;per*=2.;a*=.5;}return r;}
  void main(){gl_FragColor=vec4(smoothstep(.2,.8,pf(vUv,4.,1.)),smoothstep(.2,.8,pf(vUv,8.,40.)),pr(vUv,4.,90.),pf(vUv,16.,130.));}`, {});
  pass(renderer, m, rt); renderer.setRenderTarget(null); m.dispose();
  return rt.texture;
}

// ---- 仕上げの画像処理 --------------------------------------------------
export class Pipeline {
  constructor(canvas, quality) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, stencil: false, powerPreference: 'high-performance' });
    const r = this.renderer;
    r.outputColorSpace = THREE.LinearSRGBColorSpace; r.toneMapping = THREE.NoToneMapping;
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.info.autoReset = false;
    this.half = !!(r.extensions.get('EXT_color_buffer_float') || r.extensions.get('EXT_color_buffer_half_float'));
    this.q = quality; this.w = this.h = 0;
    this.shocks = Array.from({ length: 6 }, () => new THREE.Vector4(0, 0, 0, 0));
    this.holes = Array.from({ length: 2 }, () => new THREE.Vector4(0, 0, 0, 0));
    this.down = fsMat(`varying vec2 vUv;uniform sampler2D t;uniform vec2 px;uniform float first;
      vec3 s(float x,float y){vec3 c=texture2D(t,vUv+vec2(x,y)*px).rgb;return (c.r>=0.&&c.g>=0.&&c.b>=0.)?min(c,vec3(24.)):vec3(0.);}
      void main(){vec3 r=s(0.,0.)*.125+(s(-2.,2.)+s(2.,2.)+s(-2.,-2.)+s(2.,-2.))*.03125+(s(0.,2.)+s(-2.,0.)+s(2.,0.)+s(0.,-2.))*.0625+(s(-1.,1.)+s(1.,1.)+s(-1.,-1.)+s(1.,-1.))*.125;
        if(first>.5){float b=max(r.r,max(r.g,r.b));r*=smoothstep(.75,2.4,b);}
        gl_FragColor=vec4(max(r,vec3(0.)),1.);}`, { t: { value: null }, px: { value: new THREE.Vector2() }, first: { value: 0 } });
    this.up = fsMat(`varying vec2 vUv;uniform sampler2D t;uniform vec2 px;uniform float k;
      #define S(x,y) texture2D(t,vUv+vec2(x,y)*px).rgb
      void main(){vec3 r=S(0.,0.)*4.+(S(-1.,0.)+S(1.,0.)+S(0.,1.)+S(0.,-1.))*2.+S(-1.,-1.)+S(1.,-1.)+S(-1.,1.)+S(1.,1.);gl_FragColor=vec4(r/16.*k,1.);}`,
      { t: { value: null }, px: { value: new THREE.Vector2() }, k: { value: 1 } }, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, transparent: true });
    this.u = {
      tS: { value: null }, tB: { value: null }, tL: { value: null }, tG: { value: null }, asp: { value: 1.7 }, time: { value: 0 }, bloom: { value: 0.62 }, expo: { value: 1 }, hit: { value: 0 }, flash: { value: new THREE.Vector3() }, fade: { value: 0 }, sat: { value: 1 },
      tint: { value: new THREE.Vector3(1, 1, 1) }, lift: { value: new THREE.Vector3() }, sun: { value: new THREE.Vector4(0, 0, 0, 0) }, sunC: { value: new THREE.Vector3(1, .9, .75) }, speed: { value: 0 },
      shocks: { value: this.shocks }, holes: { value: this.holes }, px: { value: new THREE.Vector2() }
    };
    this.comp = fsMat(`varying vec2 vUv;uniform sampler2D tS,tB,tG;uniform float asp,time,bloom,expo,hit,fade,sat,speed;uniform vec3 flash,tint,lift,sunC;uniform vec4 sun;uniform vec4 shocks[6];uniform vec4 holes[2];uniform vec2 px;
      float hs(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
      vec3 aces(vec3 v){v=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*v;vec3 a=v*(v+.0245786)-.000090537,b=v*(.983729*v+.432951)+.238081;return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*(a/b),0.,1.);}
      void main(){
        vec2 uv=vUv;vec2 A=vec2(asp,1.);float dark=0.,ring=0.;
        for(int i=0;i<6;i++){vec4 s=shocks[i];if(s.w<=0.)continue;vec2 d=(uv-s.xy)*A;float r=length(d);float x=(r-s.z)/(.018+s.z*.16);float w=exp(-x*x)*s.w;uv-=d/max(r,1e-4)/A*w*.05;ring+=w*.05;}
        for(int i=0;i<2;i++){vec4 s=holes[i];if(s.w<=0.)continue;vec2 d=(vUv-s.xy)*A;float r2=dot(d,d),r=sqrt(r2);float e=s.z*s.z*s.w;float f=e/max(r2,1e-6)*smoothstep(s.z*7.,s.z*1.2,r);uv-=d/A*min(f,2.2);dark=max(dark,smoothstep(s.z*.62,s.z*.5,r)*s.w);ring+=exp(-pow((r-s.z*.66)/(s.z*.07),2.))*s.w*1.6;}
        vec2 c=uv-.5;float ca=(.0011+hit*.009+speed*.004)*dot(c,c)*4.;
        vec3 col=vec3(texture2D(tS,uv+c*ca).r,texture2D(tS,uv).g,texture2D(tS,uv-c*ca).b);
        #ifdef RADIAL
        if(speed>.01){vec3 m=col;for(int i=1;i<7;i++)m+=texture2D(tS,uv-c*float(i)*.012*speed).rgb;col=mix(col,m/7.,smoothstep(.12,.5,length(c)));}
        #endif
        col=(col.r>=0.&&col.g>=0.&&col.b>=0.)?min(col,vec3(60.)):vec3(0.);
        col+=texture2D(tB,uv).rgb*bloom+texture2D(tG,uv).rgb;
        col=mix(col,vec3(0.),dark)+ring*vec3(1.5,.95,.55);
        col=col*tint+lift*(1.-smoothstep(0.,.6,dot(col,vec3(.33))));
        float v=1.-dot(vUv-.5,vUv-.5)*vec2(.95,1.).x*1.05;col*=v*expo;
        col+=flash;col+=vec3(.20,.012,.01)*hit*smoothstep(.22,.62,dot(vUv-.5,vUv-.5)*2.);
        float l=dot(col,vec3(.2126,.7152,.0722));col=max(mix(vec3(l),col,sat),0.);
        col=aces(col*1.45);
        col=mix(col*12.92,1.055*pow(max(col,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,col));
        col+=(hs(gl_FragCoord.xy+fract(time)*91.)-.5)*.028;
        gl_FragColor=vec4(col*(1.-fade),1.);}`, this.u);
    // 横にのびる光のすじと、太陽の光の筋は、1/4の大きさで計算して重ねる（軽くするため）
    this.glow = fsMat(`varying vec2 vUv;uniform sampler2D tB,tL;uniform vec4 sun;uniform vec3 sunC;
      void main(){vec2 uv=vUv;vec3 st=vec3(0.);for(int i=-5;i<=5;i++){float f=float(i);st+=texture2D(tL,uv+vec2(f*.022,0.)).rgb*exp(-f*f*.09);}vec3 o=st*vec3(.026,.035,.056);
      #ifdef RAYS
      if(sun.w>0.){vec2 dl=(uv-sun.xy)/22.;vec2 p=uv;vec3 g=vec3(0.);float w=1.;for(int i=0;i<22;i++){p-=dl;g+=texture2D(tB,p).rgb*w;w*=.93;}o+=g*sunC*.014*sun.w;}
      #endif
      gl_FragColor=vec4(o,1.);}`, { tB: this.u.tB, tL: this.u.tL, sun: this.u.sun, sunC: this.u.sunC });
    this.setQuality(quality);
  }
  setQuality(q) {
    this.q = q; this.comp.defines = {}; if (q >= 1) this.comp.defines.RAYS = 1; if (q >= 1) this.comp.defines.RADIAL = 1; this.comp.needsUpdate = true; this.glow.defines = q >= 1 ? { RAYS: 1 } : {}; this.glow.needsUpdate = true;
    this.renderer.shadowMap.enabled = q >= 1; this.cssW && this.resize(this.cssW, this.cssH);
  }
  get ratio() { const d = window.devicePixelRatio || 1; return [Math.min(d, 1) * 0.66, Math.min(d, 1), Math.min(d, 1.5), Math.min(d, 2)][this.q]; }
  resize(cw, ch) {
    this.cssW = cw; this.cssH = ch;
    let s = this.ratio; const cap = [5.2e5, 1.0e6, 1.7e6, 3.2e6][this.q]; const n = cw * ch * s * s; if (n > cap) s *= Math.sqrt(cap / n);
    const w = Math.max(2, Math.round(cw * s)), h = Math.max(2, Math.round(ch * s));
    if (w === this.w && h === this.h && this.lastQ === this.q) return; this.w = w; this.h = h; this.lastQ = this.q; this.scale = s;
    this.renderer.setPixelRatio(1); this.renderer.setSize(w, h, false);
    this.rt && this.rt.dispose(); (this.mips || []).forEach(m => m.dispose()); this.gl4 && this.gl4.dispose();
    const type = this.half ? THREE.HalfFloatType : THREE.UnsignedByteType;
    this.rt = new THREE.WebGLRenderTarget(w, h, { type, samples: this.q >= 1 ? 4 : 0, depthBuffer: true });
    this.gl4 = new THREE.WebGLRenderTarget(Math.max(2, w >> 2), Math.max(2, h >> 2), { type, depthBuffer: false }); this.mips = []; let a = w, b = h; const n2 = this.q >= 1 ? 6 : 5;
    for (let i = 0; i < n2; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); this.mips.push(new THREE.WebGLRenderTarget(a, b, { type, depthBuffer: false })); }
    this.u.asp.value = w / h; this.u.px.value.set(1 / w, 1 / h);
  }
  render(scene, camera, time) {
    const r = this.renderer; r.info.reset();
    r.setRenderTarget(this.rt); r.render(scene, camera); this.tris = r.info.render.triangles; this.calls = r.info.render.calls;
    let src = this.rt.texture, sw = this.w, sh = this.h; const D = this.down.uniforms;
    this.mips.forEach((m, i) => { D.t.value = src; D.px.value.set(1 / sw, 1 / sh); D.first.value = i ? 0 : 1; pass(r, this.down, m); src = m.texture; sw = m.width; sh = m.height; });
    const U = this.up.uniforms, ac = r.autoClear; r.autoClear = false;
    for (let i = this.mips.length - 1; i > 0; i--) { const m = this.mips[i]; U.t.value = m.texture; U.px.value.set(1 / m.width, 1 / m.height); U.k.value = 0.86; pass(r, this.up, this.mips[i - 1]); }
    r.autoClear = ac;
    this.u.tS.value = this.rt.texture; this.u.tB.value = this.mips[0].texture; this.u.tL.value = this.mips[Math.min(3, this.mips.length - 1)].texture; this.u.time.value = time % 100;
    pass(r, this.glow, this.gl4); this.u.tG.value = this.gl4.texture; pass(r, this.comp, null);
  }
}
