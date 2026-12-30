// 布の絵（WebGL）。題の横断幕（mode 0）と、10年の反物（mode 1）に使う。1つのcanvasに、何まいでも
// const n = new Nuno(el); n.ok; const p = n.add({ mode:0, tex:canvas, rect:[x,y,w,h], amp:14, sag:16 }); p.rect=…; n.draw(); n.dispose()
//   mode 1（反物）：tex＝40×120の小さなcanvas（1マス＝1軒の1か月）・rect の h＝ぜんぶほどいた長さ・un＝ほどいた長さ（px）・cut＝切れた月（0＝切れない）・hi＝光らせる糸（-1＝なし）
const VS = `attribute vec2 a;uniform vec2 R,V;uniform vec4 B,W;uniform float T,M,P,U,Q,E;varying vec2 v;varying vec3 n;varying float r,dz;
vec3 pos(vec2 a){
  float x=B.x+a.x*B.z,s=a.y*B.w;
  if(M<.5){float e=smoothstep(0.,.10,a.x)*smoothstep(1.,.90,a.x),k=.72+.28*a.y;
    float z=W.x*e*k*(sin(a.x*W.y-T*W.z)*.58+sin(a.x*W.y*1.83+a.y*1.7-T*W.z*1.31+1.3)*.30+sin(a.x*W.y*3.1-a.y*2.6-T*W.z*1.77)*.14);
    float c=1.-(2.*a.x-1.)*(2.*a.x-1.);return vec3(x+z*.10,B.y+s+W.w*c+z*.12*(a.y-.4),z+V.x*c);}
  float h=min(s,U),d=h/max(B.w*.6,1.);float sw=V.x*d*d*sin(T*.62+V.y)+V.x*.4*d*sin(T*1.13+V.y*2.);
  float z=W.x*(.25+.75*min(d,1.))*(sin(a.x*W.y+V.y+sin(h*.004+T*.35)*.6)*.7+sin(a.x*W.y*2.3+V.y*3.-T*.4)*.3);
  if(s<=U)return vec3(x+sw,B.y+s,z);
  float q=s-U,an=q/Q,rr=max(Q-an*E,Q*.18);return vec3(x+sw,B.y+U+rr*sin(an),z*max(0.,1.-an)+Q-rr*cos(an));}
void main(){v=a;vec3 p=pos(a);float e=.0016;vec3 du=pos(a+vec2(e*2.,0.))-pos(a-vec2(e*2.,0.)),dv=pos(a+vec2(0.,e))-pos(a-vec2(0.,e));vec3 c=cross(du,dv);n=normalize(c.z<0.?c:c);r=M>.5?max(0.,a.y*B.w-U)/Q:0.;dz=p.z;
  float w=1.-p.z/P;vec2 q=(p.xy-R*.5)/(R*.5);gl_Position=vec4(q.x,-q.y,clamp(-p.z/600.,-.98,.98)*w,w);}`;
const FS = `precision highp float;varying vec2 v;varying vec3 n;varying float r,dz;uniform sampler2D X;uniform vec4 B;uniform vec2 V;uniform float T,M,D,C,I,U,Q,O,G;uniform vec3 L;
float h1(float n){return fract(sin(n*91.73)*43758.545);}float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.545);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
void main(){
  vec2 px=v*B.zw;vec3 nn=normalize(n);if(nn.z<0.&&M<.5)nn=-nn;vec3 al;float a=1.;
  if(M<.5){
    vec4 t=texture2D(X,v);al=t.rgb;vec2 q=px*D;
    // しわ：四すみのひもから、放しゃ状に。と、布目
    float w=0.;vec2 g=vec2(0.);for(int i=0;i<4;i++){vec2 c=vec2(i==1||i==3?1.:0.,i>1?1.:0.)*B.zw,d=px-c;float l=length(d),an=atan(d.y,d.x),f=exp(-l/(B.w*.62));float s=ns(vec2(an*9.+float(i)*7.,l*.004))-.5;w+=s*f;g+=vec2(-d.y,d.x)/(l+20.)*s*f*3.2;}
    nn=normalize(nn+vec3(g.x,-g.y,0.)*.9+vec3(ns(px*.018)-.5,ns(px*.018+9.)-.5,0.)*.22);
    vec2 f=fract(q*.42);float wv=(f.x<.5?1.:0.)==(f.y<.5?1.:0.)?1.:.0;al*=.965+.05*wv*(D>1.2?1.:.5)+.05*(ns(q*vec2(.9,.06))-.5)+.05*(ns(q*vec2(.06,.9))-.5);
    al*=1.-.10*smoothstep(.45,.9,ns(px*.012+3.));
    float hx=min(px.x,B.z-px.x),hy=min(px.y,B.w-px.y),hm=min(hx,hy);al*=mix(.90,1.,smoothstep(9.,10.5,hm));al*=1.-.28*smoothstep(1.2,.2,abs(hm-9.6))*step(.42,fract((hy<hx?px.x:px.y)/7.));
  }else{
    float m=v.y*120.,th=v.x*40.,i=floor(th),f=fract(th);
    if(C>0.&&m>C){float l=h1(i+3.)*3.2+.6+h1(i*1.7)*1.6;float o=.5+.22*sin((m-C)*1.7+i*2.3)*smoothstep(0.,2.,m-C);if(m-C>l||abs(f-o)>.17)discard;f=.5+(f-o)*2.4;m=C-.5;}
    float jt=(h2(vec2(i,floor(m*4.)))-.5)*.9+(h1(i)-.5)*.5;float my=clamp(m+jt*.75,.5,119.5);vec4 t=texture2D(X,vec2((i+.5)/40.,(floor(my)+.5)/120.));
    if(C>0.&&my>C)t=texture2D(X,vec2((i+.5)/40.,(C-.5)/120.));
    al=t.rgb;float pw=B.z/40.*D;                                        // 糸1本の太さ（画の点の数）
    float cr=(f-.5)*2.;float tw=sin((px.y*D*1.05+f*pw*1.3)*1.35+i*1.9);nn=normalize(nn+vec3(cr*.85*smoothstep(1.6,3.2,pw),0.,0.)+vec3(tw*.16,tw*.10,0.)*smoothstep(3.,5.5,pw));
    float wf=.5+.5*sin(px.y*D*1.9+mod(i,2.)*3.14159);al*=.93+.10*wf*smoothstep(2.,4.,pw);al*=.93+.14*h2(vec2(i,floor(m*7.)));al*=mix(1.,.55,smoothstep(.80,1.,abs(cr))*smoothstep(1.6,3.,pw));
    if(t.a<.6){if(abs(cr)>.30)discard;al*=.62;}                           // 店が無くなった所は、糸がほそくなって、うしろがすける
    if(I>=0.){float on=1.-smoothstep(.0,.5,abs(i-I));al=mix(al*.50,al*1.25,on);}
    float yr=fract(m/12.);al=mix(al,vec3(.97,.90,.74),smoothstep(.045,.02,min(yr,1.-yr))*.55*step(1.,m));   // 1年ごとに、生成りの横糸
  }
  vec3 l1=normalize(vec3(-.42,-.62,.72)),l2=normalize(vec3(.75,.10,.45));float d1=max(dot(nn,l1),0.),d2=max(dot(nn,l2),0.);
  float sp=pow(max(dot(nn,normalize(l1+vec3(0.,0.,1.))),0.),M<.5?18.:26.)*(M<.5?.05:.16);
  vec3 c=al*(vec3(.40,.41,.46)+L*d1*.86+vec3(.30,.36,.50)*d2*.42)+L*sp;
  if(M<.5)c+=al*L*G*(.5+.5*nn.x);
  if(M>.5){float sh=smoothstep(26.,0.,U-v.y*B.w)*step(v.y*B.w,U);c*=1.-.42*sh*smoothstep(0.,10.,Q);if(r>0.){c*=.62+.5*smoothstep(0.,1.4,r);if(r>4.7)c*=.6;}}
  gl_FragColor=vec4(pow(c,vec3(.96))*O,O)*a;
}`;
export class Nuno {
  constructor(el, o = {}) {
    this.el = el; this.o = o; this.ps = []; this.t0 = performance.now(); const cv = this.cv = document.createElement('canvas'); cv.className = 'nnc'; cv.setAttribute('aria-hidden', 'true');
    const gl = this.gl = cv.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: true, powerPreference: 'high-performance' }); this.ok = !!gl; if (!gl) return;
    const mk = (t, s) => { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) { console.warn('nuno', gl.getShaderInfoLog(h)); this.ok = false; } return h; };
    const p = this.p = gl.createProgram(); gl.attachShader(p, mk(gl.VERTEX_SHADER, VS)); gl.attachShader(p, mk(gl.FRAGMENT_SHADER, FS)); gl.bindAttribLocation(p, 0, 'a'); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) { this.ok = false; return; } gl.useProgram(p);
    this.u = {}; for (const n of ['R', 'V', 'B', 'W', 'T', 'M', 'P', 'U', 'Q', 'E', 'X', 'D', 'C', 'I', 'O', 'G', 'L']) this.u[n] = gl.getUniformLocation(p, n);
    this.g = [this.grid(72, 10), this.grid(18, 360)]; gl.enableVertexAttribArray(0); gl.enable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.depthFunc(gl.LEQUAL);
    cv.addEventListener('webglcontextlost', e => { e.preventDefault(); this.ok = false; cv.remove(); this.onlost?.(); }); el.append(cv);
  }
  grid(nx, ny) {
    const gl = this.gl, v = new Float32Array((nx + 1) * (ny + 1) * 2), ix = new Uint16Array(nx * ny * 6); let k = 0; for (let y = 0; y <= ny; y++) for (let x = 0; x <= nx; x++) { v[k++] = x / nx; v[k++] = y / ny; } k = 0; for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) { const a = y * (nx + 1) + x, b = a + nx + 1; ix.set([a, b, a + 1, a + 1, b, b + 1], k); k += 6; }
    const g = { b: gl.createBuffer(), i: gl.createBuffer(), n: ix.length }; gl.bindBuffer(gl.ARRAY_BUFFER, g.b); gl.bufferData(gl.ARRAY_BUFFER, v, gl.STATIC_DRAW); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, g.i); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, ix, gl.STATIC_DRAW); return g;
  }
  add(o) { const p = { mode: 0, rect: [0, 0, 100, 100], amp: 12, k: 9, sp: 1.1, sag: 10, bow: 0, un: 0, cut: 0, hi: -1, op: 1, glow: 0, light: [1, .95, .84], sway: 0, ph: 0, ...o }; if (this.ok) this.paint(p); this.ps.push(p); return p; }
  /* 絵を入れかえる */
  paint(p, tex = p.tex) { const gl = this.gl, f = p.mode ? gl.NEAREST : gl.LINEAR; p.tex = tex; p.t ||= gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, p.t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, tex); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, f], [gl.TEXTURE_MAG_FILTER, f], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b); }
  draw(t = (performance.now() - this.t0) / 1000) {
    if (!this.ok) return; const gl = this.gl, u = this.u, cv = this.cv, w0 = this.el.clientWidth, h0 = this.el.clientHeight, d = this.d = Math.min(window.devicePixelRatio || 1, this.o.dpr || (w0 < 700 ? 2 : 1.5)), w = Math.round(w0 * d), h = Math.round(h0 * d); if (!w || !h) return; if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.uniform2f(u.R, w0, h0); gl.uniform1f(u.T, t); gl.uniform1f(u.D, d); gl.uniform1f(u.P, 1500); gl.uniform1i(u.X, 0);
    for (const p of this.ps) {
      if (p.op <= 0) continue; const [x, y, W, H] = p.rect, un = Math.min(p.un, H), rem = Math.max(0, H - un), th = 1.5, Q = p.mode ? Math.sqrt(36 + rem * th / Math.PI) : 1, g = this.g[p.mode]; gl.bindTexture(gl.TEXTURE_2D, p.t);
      gl.uniform4f(u.B, x, y, W, H); gl.uniform4f(u.W, p.amp, p.k, p.sp, p.sag); gl.uniform2f(u.V, p.mode ? p.sway : p.bow, p.ph); gl.uniform1f(u.M, p.mode); gl.uniform1f(u.U, p.mode ? un : 1e6); gl.uniform1f(u.Q, Q); gl.uniform1f(u.E, th / 6.2832); gl.uniform1f(u.C, p.cut); gl.uniform1f(u.I, p.hi); gl.uniform1f(u.O, p.op); gl.uniform1f(u.G, p.glow); gl.uniform3fv(u.L, p.light);
      gl.bindBuffer(gl.ARRAY_BUFFER, g.b); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, g.i); gl.drawElements(gl.TRIANGLES, g.n, gl.UNSIGNED_SHORT, 0);
    }
  }
  dispose() { this.ok = false; this.gl?.getExtension('WEBGL_lose_context')?.loseContext(); this.cv.remove(); }
}
