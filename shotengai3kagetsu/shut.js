// シャッターの絵（WebGL 1つを、近くのシャッターへ引っこして使う）。波板・ペンキの字・さび・たたいた波・下からもれる灯り
// const s = new Shut(); s.ok; s.mount(el, { c:'#9fcfc0', ink:'#1f2328', t:'魚富', sub:'鮮魚', seed:1, warm:'#ffcf8a' }); s.lift = 0〜1; s.knock(x,y,p); s.off()
const VS = 'attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}';
const FS = `precision highp float;varying vec2 v;uniform vec2 R;uniform float L,T,H,S,W0,D;uniform vec3 C,G;uniform sampler2D X;uniform vec4 K[6];
float h1(float n){return fract(sin(n*127.1+S*3.7)*43758.5453);}float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7))+S)*43758.5453);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){return ns(p)*.5+ns(p*2.1+7.)*.27+ns(p*4.3+3.)*.15+ns(p*8.7)*.08;}
void main(){
  vec2 q=vec2(v.x,1.-v.y)*R;float bot=R.y-L*(R.y+H*3.);vec2 sway=vec2(0.);float w=0.,wx=0.,wy=0.;
  vec2 b=vec2(q.x,q.y+(R.y-bot));                                       // シャッターの上の場所（いっしょに上がる）
  for(int i=0;i<6;i++){float a=T-K[i].z;if(a<0.||a>1.6||K[i].w<=0.)continue;vec2 d=b-K[i].xy;float l=length(d)+1.,e=exp(-a*4.2)*exp(-l/(R.y*.42))*K[i].w,s=sin(l*.052/D-a*34.)*smoothstep(0.,.02,a)*smoothstep(a*1500.*D+40.*D,a*1500.*D-20.*D,l);w+=s*e;wx+=d.x/l*s*e;wy+=d.y/l*s*e;sway.x+=sin(a*82.)*exp(-a*7.)*1.7*K[i].w*D;}
  b+=sway;float rail=W0;float px=1.;
  if(q.y>bot+px){                                                       // 下：中が見える。床ぎわの灯りだけ足す
    float g=exp(-(q.y-bot)/(R.y*.055))*smoothstep(0.,.05,L)*(1.-smoothstep(.75,1.,L));gl_FragColor=vec4(G*g*.55,g*.10);return;}
  float sl=b.y/H,i=floor(sl),f=sl-i;float dn=fb(vec2(b.x*.0022/D,i*.37))-.5;
  // 1枚の丸み。上はなだらかなふくらみ、下はしは、かみ合わせのみぞ
  float ar=(f-.44)/.44;float ny=ar*.62;float gr=smoothstep(.86,.93,f)*smoothstep(1.,.965,f);ny=mix(ny,-1.05,smoothstep(.875,.90,f)*(1.-smoothstep(.93,.95,f)));ny+=dn*.30+wy*2.6+w*.5;
  float nx=(fb(vec2(b.x*.004/D+3.,b.y*.003/D))-.5)*.32+wx*2.6;vec3 n=normalize(vec3(nx,ny,1.));
  vec2 u=q/R;vec3 lp=vec3(R.x*.24,-R.y*.10,R.y*.42);vec3 ld=lp-vec3(q,0.);float dl=length(ld);ld/=dl;ld.y=-ld.y;vec3 nn=vec3(n.x,-n.y,n.z);
  float dif=max(dot(nn,ld),0.),fall=1./(1.+pow(dl/(R.y*.98),2.));vec3 l2=normalize(vec3(R.x*.92-q.x,q.y+R.y*.25,R.y*.55));float d2=max(dot(nn,l2),0.),s2=pow(max(dot(nn,normalize(l2+vec3(0.,0.,1.))),0.),30.);vec3 hv=normalize(ld+vec3(0.,0.,1.));float sp=pow(max(dot(nn,hv),0.),46.);
  // ペンキ：地の色・日やけ・よごれ・さび
  float gr1=fb(b*vec2(.006,.0016)/D),gr2=fb(b*vec2(.03,.02)/D+9.);vec3 al=C*(.90+.18*gr1);al=mix(al,vec3(dot(al,vec3(.33)))*1.04,.14+.18*gr1);
  float dr=smoothstep(.56,.80,fb(vec2(b.x*.021/D,b.y*.0016/D+4.)));al*=1.-.20*dr;
  vec4 tx=texture2D(X,vec2(b.x/R.x,b.y/R.y));float chip=smoothstep(.70,.80,gr2+.16*smoothstep(.55,.0,abs(f-.42))*gr1);float ta=tx.a*(1.-.55*chip)*(b.y>0.&&b.y<R.y&&b.x>0.&&b.x<R.x?1.:0.);
  al=mix(al,ta>0.001?tx.rgb/max(tx.a,.001):al,ta);
  float edge=smoothstep(R.y*.72,R.y*1.02,b.y),ru=smoothstep(.665,.80,fb(b*vec2(.011,.018)/D+21.)+edge*.15+gr*.06);ru=max(ru,.55*smoothstep(.70,.86,fb(vec2(b.x*.034/D,b.y*.0030/D+13.))+.10*edge));al=mix(al,mix(vec3(.36,.19,.10),vec3(.55,.31,.16),gr2),ru*.72);
  vec3 lamp=vec3(1.,.90,.74),sky=vec3(.42,.52,.66);float up=.5-.5*nn.y;
  vec3 c=al*(lamp*dif*fall*1.62+sky*(.40+.24*up)+vec3(.62,.72,.86)*d2*.42)+(lamp*sp*fall*.36+vec3(.7,.8,.9)*s2*.10)*(1.-ru);
  c*=1.-.62*gr;c*=mix(.74,1.,smoothstep(0.,.07,f));                      // みぞ
  float tp=smoothstep(R.y*.02,R.y*.21,q.y);c*=mix(.34,1.,tp);           // 日よけの影
  float db=bot-q.y;c+=al*G*exp(-db/(R.y*.10))*max(ny*1.0+.12,0.)*1.1*smoothstep(0.,.03,L);
  // いちばん下の、太い板とゴム・取っ手
  float hb=H*1.35;if(db<hb){float t=db/hb;vec3 m=mix(vec3(.30,.32,.34),vec3(.78,.80,.80),smoothstep(.95,.55,t)*smoothstep(.12,.42,t));m*=.42+.75*fall;if(t<.13)m=vec3(.05);float cx=abs(q.x-R.x*.5);float hd=smoothstep(2.*D,0.,abs(cx-R.x*.07-18.*D)-17.*D)*smoothstep(2.*D,0.,abs(t-.55)*hb-7.*D);m=mix(m,vec3(.09,.10,.11)+.5*lamp*smoothstep(.58,.66,t)*fall,hd);m+=G*exp(-db/(H*.5))*.35*smoothstep(0.,.03,L);c=m;}
  // 両わきの、みぞの柱
  float e=min(q.x,R.x-q.x);if(e<rail){float t=e/rail;vec3 m=vec3(.20,.22,.23)*(1.+1.5*smoothstep(.35,.0,abs(t-.30)))*(.55+.8*fall);m*=mix(.25,1.,smoothstep(1.,.86,t));m*=mix(.34,1.,tp);c=m;}else c*=mix(.52,1.,smoothstep(rail,rail+16.*D,e));
  c=c/(1.+c*.22)*1.12;c=pow(max(c,0.),vec3(.92));c+=(h2(q+fract(T)*91.)-.5)*.014;
  gl_FragColor=vec4(c,1.);
}`;
const hex = c => [1, 3, 5].map(i => Math.pow(parseInt(c.slice(i, i + 2), 16) / 255, 1.25));
export class Shut {
  constructor() {
    const cv = this.cv = document.createElement('canvas'); cv.className = 'shc'; cv.setAttribute('aria-hidden', 'true'); this.k = []; this.lift = 0; this.el = null; this.t0 = performance.now(); this.dirty = 1; this.tex = new Map();
    const gl = this.gl = cv.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false, powerPreference: 'high-performance' }); this.ok = !!gl; if (!gl) return;
    const mk = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) { console.warn('shut', gl.getShaderInfoLog(o)); this.ok = false; } return o; };
    const p = gl.createProgram(); gl.attachShader(p, mk(gl.VERTEX_SHADER, VS)); gl.attachShader(p, mk(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) { this.ok = false; return; } gl.useProgram(p);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(p, 0, 'p'); gl.vertexAttribPointer(gl.getAttribLocation(p, 'p'), 2, gl.FLOAT, false, 0, 0);
    this.u = {}; for (const n of ['R', 'L', 'T', 'H', 'S', 'W0', 'D', 'C', 'G', 'X', 'K']) this.u[n] = gl.getUniformLocation(p, n); this.t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, this.t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
    cv.addEventListener('webglcontextlost', e => { e.preventDefault(); this.ok = false; cv.remove(); });
  }
  /* 字のペンキ。横長は横書き、たて長は大きく2段 */
  paint(o, w, h) {
    const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'), tall = h > w * 1.1, n = [...o.t].length, f = s => `800 ${s}px "Kaisei Tokumin","Zen Kaku Gothic New",serif`; x.fillStyle = o.ink; x.textAlign = 'center'; x.textBaseline = 'middle';
    let s = tall ? Math.min(w * .40, h * .19, w * .84 / (n * 1.06)) : Math.min(h * .46, w * .52 / n); const cx = tall ? w * .5 : w * .33, cy = tall ? h * .27 : h * .39; x.font = f(s);
    [...o.t].forEach((ch, i) => x.fillText(ch, cx + (i - (n - 1) / 2) * s * 1.06, cy)); const W = s * 1.06 * n, sx = tall ? cx : cx + w * .045; x.fillRect(cx - W / 2, cy + s * .62, W, Math.max(3, s * .035)); x.fillRect(cx - W / 2, cy + s * .69, W, Math.max(1.5, s * .012));
    if (o.sub) { const q = s * .20; x.font = f(q); x.fillText([...o.sub].join('\u2009'), sx, cy + s * .69 + q * .95); } return c;
  }
  mount(el, o) { if (!this.ok) return; if (this.el !== el) { this.el = el; this.o = o; el.prepend(this.cv); this.k = []; this.key = ''; } this.dirty = 1; }
  size() {
    const r = this.el.getBoundingClientRect(), d = Math.min(window.devicePixelRatio || 1, r.width < 700 ? 2 : 1.5), w = Math.round(r.width * d), h = Math.round(r.height * d); if (!w || !h) return false; const key = [w, h, this.o.t].join(); if (key === this.key) return true; this.key = key; this.d = d; this.cv.width = w; this.cv.height = h;
    const gl = this.gl, T = this.paint(this.o, w, h); gl.viewport(0, 0, w, h); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, T); return true;
  }
  /* 場所は、シャッターの左上からの px（CSS） */
  knock(x, y, p = 1) { this.k.unshift([x, y, (performance.now() - this.t0) / 1000, p]); this.k.length = Math.min(this.k.length, 6); this.dirty = 1; }
  busy() { const t = (performance.now() - this.t0) / 1000; return this.k.some(k => t - k[2] < 1.6); }
  draw() {
    if (!this.ok || !this.el || !this.size()) return; const gl = this.gl, u = this.u, d = this.d, w = this.cv.width, h = this.cv.height, o = this.o, H = Math.max(24, Math.min(38, h / d / 25)) * d, K = new Float32Array(24); this.k.forEach((k, i) => K.set([k[0] * d, k[1] * d, k[2], k[3]], i * 4));
    gl.uniform2f(u.R, w, h); gl.uniform1f(u.L, this.lift); gl.uniform1f(u.T, (performance.now() - this.t0) / 1000); gl.uniform1f(u.H, H); gl.uniform1f(u.S, o.seed || 1); gl.uniform1f(u.W0, Math.max(12, w / d * .014) * d); gl.uniform1f(u.D, d); gl.uniform3fv(u.C, hex(o.c)); gl.uniform3fv(u.G, hex(o.warm || '#ffcf8a')); gl.uniform1i(u.X, 0); gl.uniform4fv(u.K, K);
    gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.drawArrays(gl.TRIANGLES, 0, 3); this.dirty = 0;
  }
}
