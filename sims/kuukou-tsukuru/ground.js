// 空港 3D：地面。マス目の中身（滑走路・誘導路・駐機場・草）を、線や文字までぜんぶ計算でかく（近づいてもぼやけない）
import { THREE, V3, noiseTex, NOISE, lin } from '../../assets/cine/core.js';
import { onMat } from '../../assets/cine/sky.js';
import { patTex } from '../../assets/cine/mats.js';
export const U = 10, AX = 78, AZ = 72, RC = 20;               // 1マス=10。島の大きさ（中心から）と、角の丸み
export const rrD = (x, z, a = AX, b = AZ, r = RC) => { const p = Math.abs(x) - a + r, q = Math.abs(z) - b + r; return Math.hypot(Math.max(p, 0), Math.max(q, 0)) + Math.min(Math.max(p, q), 0) - r; };
export const T = { rw: 1, tw: 2, term: 3, gate: 4, tower: 5, apron: 6, hangar: 7, fuel: 8, park: 9 };
function numTex() { const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 256; const g = cv.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, 1024, 256); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '900 210px "Helvetica Neue",Arial,sans-serif'; ['09', '27', '18', '36'].forEach((s, i) => { g.save(); g.translate(i * 256 + 128, 138); g.scale(.86, 1.08); g.fillText(s, 0, 0); g.restore(); }); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.NoColorSpace; t.anisotropy = 8; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; return t; }
export function groundMat(c, COLS, ROWS, strip) {
  const dt = () => { const t = new THREE.DataTexture(new Uint8Array(COLS * ROWS * 4), COLS, ROWS, THREE.RGBAFormat); t.magFilter = t.minFilter = THREE.NearestFilter; t.needsUpdate = true; return t; };
  const Q = { tA: { value: dt() }, tB: { value: dt() }, tNu: { value: numTex() }, tG: { value: patTex(c.r, 'grass') }, tP: { value: patTex(c.r, 'asphalt') }, tK: { value: patTex(c.r, 'concrete') }, tNz: { value: noiseTex(c.r) }, gs: { value: new THREE.Vector4(COLS, ROWS, strip ? 1 : 0, 0) }, hv: { value: new THREE.Vector4(-1, -1, 0, 0) }, hc: { value: V3(.3, .8, 1) }, gl: { value: 0 }, nt: { value: 0 }, wet: { value: 0 }, tm: { value: 0 } };
  const m = new THREE.MeshStandardMaterial({ roughness: .95, envMapIntensity: .9 }); m.userData.u = Q;
  onMat(m, 'kkgr' + (strip ? 1 : 0), s => {
    Object.assign(s.uniforms, Q); s.vertexShader = 'varying vec3 vW;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader = `varying vec3 vW;uniform sampler2D tA,tB,tNu,tG,tP,tK,tNz;uniform vec4 gs,hv;uniform vec3 hc;uniform float gl,nt,tm;vec3 gN;float gR;vec3 gE,gC;
float e0;float cv(float d){return clamp(.5-d/e0,0.,1.);}float bx(vec2 p,vec2 b){vec2 q=abs(p)-b;return length(max(q,0.))+min(max(q.x,q.y),0.);}
float sm(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}bool bt(int v,int b){return (v&b)!=0;}
float rr(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
// 滑走路の白い線：s=長い向き t=横 b=はしの印 id=数字の番号
float rwMk(float s,float t,int b,float id,float gg){float w=0.,at=abs(t);w=max(w,cv(abs(at-.283)-.006));
for(int k=0;k<2;k++){bool one=k==0?bt(b,2):bt(b,4),two=k==0?bt(b,8):bt(b,16);float q=k==0?s+.5:.5-s;if(one){float u=mod(at+.0,.058)-.029;w=max(w,cv(max(abs(u)-.018,max(abs(at-.145)-.116,abs(q-.115)-.066))));vec2 n=vec2(k==0?t:-t,q-.29);n=(k==0?vec2(n.x,n.y):vec2(n.x,n.y))/vec2(.24,.165)+.5;if(n.x>0.&&n.x<1.&&n.y>0.&&n.y<1.)w=max(w,textureGrad(tNu,vec2((n.x+id+float(k))*.25,n.y),dFdx(vec2(t,q))*vec2(1.,6.),dFdy(vec2(t,q))*vec2(1.,6.)).r);for(int j=0;j<3;j++)w=max(w,cv(max(abs(at-.085-float(j)*.030)-.009,abs(q-.80)-.045)));}
if(two){w=max(w,cv(max(abs(at-.125)-.030,abs(q-.16)-.10)));for(int j=0;j<2;j++)w=max(w,cv(max(abs(at-.085-float(j)*.030)-.009,abs(q-.72)-.045)));}}
float en=0.;if(bt(b,2))en=max(en,step(s,-.10));if(bt(b,4))en=max(en,step(.10,s));float da=abs(fract(gg*3.)-.5)/3.;w=max(w,(1.-en)*cv(max(at-.0075,da-.10)));return w;}
void ground(){vec2 g=(vW.xz)/10.+vec2(gs.x,gs.y)*.5;g.x+=gs.w;e0=max(length(vec2(dFdx(g.x),dFdy(g.x))),length(vec2(dFdx(g.y),dFdy(g.y))))*1.0+1e-5;vec2 c=floor(g),f=g-c-.5;
vec4 n1=texture2D(tNz,g*.043+.13),n2=texture2D(tNz,g*.21),n3=texture2D(tNz,g*1.7);vec4 G1=texture2D(tG,g*3.1),G2=texture2D(tG,g*.83+.4);
float isl=rr(vW.xz,vec2(${AX}.,${AZ}.),${RC}.);bool in_=g.x>0.&&g.y>0.&&g.x<gs.x&&g.y<gs.y;if(gs.z>.5){c=vec2(mod(c.x,gs.x),c.y);in_=true;isl=-40.;}
// 草：かりこみのしま・こい所とうすい所・かれた所・花
float mow=.5+.5*sin(g.y*6.2831853*2.);mow=smoothstep(.3,.7,mow);vec3 gc=mix(vec3(.052,.105,.022),vec3(.125,.205,.050),n1.r*.7+n2.g*.3);gc*=mix(.94,1.06,mow)*1.14;gc=mix(gc,vec3(.235,.225,.095),smoothstep(.62,.95,n2.r*.55+n1.g*.55)*.55);gc*=.55+.75*G1.a*.6+.42*G2.a*.6;float fl=smoothstep(.80,.93,n3.a)*smoothstep(.45,.75,n2.b);gc=mix(gc,mix(vec3(.62,.60,.50),vec3(.72,.55,.10),step(.5,n1.b)),fl*.30);
vec3 col=gc;gR=.96;vec2 bp=(G1.xy-.5)*1.1+(G2.xy-.5)*.6;float bk=1.;gE=vec3(0.);
if(in_){ivec4 A=ivec4(texelFetch(tA,ivec2(c),0)*255.+.5),B=ivec4(texelFetch(tB,ivec2(c),0)*255.+.5);int ty=A.r,cn=A.g;float rnd=float(B.a)/255.;
vec4 P1=texture2D(tP,g*4.3),K1=texture2D(tK,g*1.55);vec3 as=vec3(.074,.077,.083)*(.72+.55*P1.a)*(.86+.3*n2.g)*(1.-.18*smoothstep(.55,.9,n1.r));vec3 co=vec3(.335,.33,.315)*(.80+.24*K1.a)*(.88+.22*n2.g);
vec2 ap=(P1.xy-.5)*.9,kp=(K1.xy-.5)*.5;
// 誘導路（つながる向きに、なめらかに曲がる）
bool tw=ty==2,rw=ty==1,stand=ty==4;float d=9.,ln=9.;bool N=bt(cn,1),E=bt(cn,2),S=bt(cn,4),W=bt(cn,8);const float HW=.155;
if(tw||stand){float q;if(N&&S){d=min(d,abs(f.x)-HW);ln=min(ln,abs(f.x));}if(E&&W){d=sm(d,abs(f.y)-HW,.12);ln=min(ln,abs(f.y));}
if(N&&E){q=abs(length(f-vec2(.5,-.5))-.5);d=sm(d,q-HW,.10);ln=min(ln,q);}if(E&&S){q=abs(length(f-vec2(.5,.5))-.5);d=sm(d,q-HW,.10);ln=min(ln,q);}if(S&&W){q=abs(length(f-vec2(-.5,.5))-.5);d=sm(d,q-HW,.10);ln=min(ln,q);}if(W&&N){q=abs(length(f-vec2(-.5,-.5))-.5);d=sm(d,q-HW,.10);ln=min(ln,q);}
int k=int(N)+int(E)+int(S)+int(W);if(k<=1){vec2 v=N?vec2(0.,-1.):E?vec2(1.,0.):S?vec2(0.,1.):W?vec2(-1.,0.):vec2(0.);float a=clamp(dot(f,v),0.,.5);q=length(f-v*a);d=min(d,q-HW-.01);ln=min(ln,q);}}
if(rw){d=9.;float a;if(N){a=bx(f-vec2(0.,-.4),vec2(HW,.11));d=min(d,a);}if(S){a=bx(f-vec2(0.,.4),vec2(HW,.11));d=min(d,a);}if(E){a=bx(f-vec2(.4,0.),vec2(.11,HW));d=min(d,a);}if(W){a=bx(f-vec2(-.4,0.),vec2(.11,HW));d=min(d,a);}if(N)ln=min(ln,max(abs(f.x),f.y+.0));if(S)ln=min(ln,max(abs(f.x),-f.y));if(E)ln=min(ln,max(abs(f.y),-f.x));if(W)ln=min(ln,max(abs(f.y),f.x));}
if((tw||rw)&&d<.4){float sh=cv(d-.030);col=mix(col,vec3(.17,.165,.15)*(.7+.4*P1.a),sh*.85);float p=cv(d);vec3 t=as*1.45;t*=1.-.10*smoothstep(.01,.0,abs(abs(ln-.075)-.006));t=mix(t,t*.62,smoothstep(.10,.0,ln)*.30*(.6+.6*n3.g));col=mix(col,t,p);bp=mix(bp,ap,p);gR=mix(gR,.86,p);bk=1.-p;float y=cv(abs(ln)-.0055)*p*(rw?step(.30,max(abs(f.x),abs(f.y))):1.);y=max(y,cv(abs(-d-.016)-.0028)*p);
if(tw){float h=0.;for(int i=0;i<4;i++){if(!bt(B.g,1<<i))continue;float s=i==0?-f.y:i==1?f.x:i==2?f.y:-f.x,q=i==0||i==2?f.x:f.y;if(abs(q)>HW-.012)continue;float z=s-.30;h=max(h,max(cv(abs(z)-.006),cv(abs(z+.022)-.006)));float ds=step(.5,fract(q*26.));h=max(h,ds*max(cv(abs(z-.022)-.006),cv(abs(z-.044)-.006)));}y=max(y,h);}col=mix(col,vec3(.78,.52,.05)*(.75+.35*n3.g),y*.92);}
if(rw){for(int k=0;k<2;k++){int b=k==0?A.b:A.a;if(!bt(b,1))continue;float s=k==0?f.x:f.y,t=k==0?f.y:f.x;float en=0.;float dd=abs(t)-.305;if(bt(b,2))dd=max(dd,-s-.485);if(bt(b,4))dd=max(dd,s-.485);
float sh=cv(dd-.035);col=mix(col,vec3(.125,.122,.115)*(.7+.45*P1.a),sh*.9);float p=cv(dd);vec3 r=as*.92;float jt=smoothstep(.0035,.0,abs(fract(t*8.+.5)-.5)/8.)*.25;r*=1.-jt;float ru=0.;for(int j=0;j<2;j++){bool o=j==0?bt(b,2):bt(b,4),w2=j==0?bt(b,8):bt(b,16);float q=j==0?s+.5:.5-s;if(o)ru+=smoothstep(.35,.95,q);if(w2)ru+=smoothstep(1.,.0,q);}
float st=texture2D(tNz,vec2((k==0?g.x:g.y)*.35,t*7.+3.)).a;ru*=exp(-pow((abs(t)-.055)/.045,2.))*(.35+.75*st);r=mix(r,vec3(.018),clamp(ru*.62,0.,.75));col=mix(col,r,p);bp=mix(bp,ap*.8,p);gR=mix(gR,.80-.12*ru,p);bk=min(bk,1.-p);
float w=rwMk(s,k==0?t:-t,b,k==0?0.:2.,k==0?g.x:g.y);col=mix(col,vec3(.80,.81,.80)*(.80+.25*st),w*p*(.93-.45*clamp(ru,0.,1.)));}}
if(ty==3||ty==4||ty==6||ty==7){int sb=B.r;float a=-9.;a=max(a,bt(sb,1)?-9.:-f.y-.475);a=max(a,bt(sb,2)?-9.:f.x-.475);a=max(a,bt(sb,4)?-9.:f.y-.475);a=max(a,bt(sb,8)?-9.:-f.x-.475);float p=cv(a);vec2 sl=fract(g*5.)-.5,si=floor(g*5.);float jo=min(.5-abs(sl.x),.5-abs(sl.y))/5.;float hs=fract(sin(dot(si,vec2(12.9,78.2)))*43758.5);vec3 k=co*(.90+.17*hs);k*=1.-.45*smoothstep(.0045,.001,jo);float oi=smoothstep(.62,.86,n3.g*.6+n2.a*.5)*smoothstep(.45,.10,length(f));k*=1.-.28*oi;col=mix(col,k,p);bp=mix(bp,kp,p);gR=mix(gR,.80,p);bk=1.-p;
if(ty==4){int td=A.b;vec2 v=td==0?vec2(0.,-1.):td==1?vec2(1.,0.):td==2?vec2(0.,1.):vec2(-1.,0.);vec2 q=vec2(dot(f,v),dot(f,vec2(-v.y,v.x)));float y=cv(abs(ln)-.0065);y=max(y,cv(max(abs(q.y)-.0065,abs(q.x-.17)-.20)));y=max(y,cv(bx(q-vec2(.365,0.),vec2(.0065,.055))));y=max(y,cv(bx(q-vec2(.30,0.),vec2(.005,.03))));col=mix(col,vec3(.80,.54,.05),y*.9);float r=abs(bx(q-vec2(.02,0.),vec2(.43,.40)-.03)-.03);col=mix(col,vec3(.62,.07,.05),cv(r-.0045)*.85);float z=max(bx(q-vec2(.33,-.33),vec2(.09,.065)),0.);vec2 hq=q*30.;float ha=step(.55,fract((hq.x+hq.y)*.5));col=mix(col,vec3(.78,.78,.76),cv(abs(bx(q-vec2(.33,.32),vec2(.10,.055)))-.003)*.8);col=mix(col,vec3(.75),step(z,0.)*ha*.35);}
if(ty==6){float y=cv(abs(f.y)-.006);y=max(y,cv(abs(abs(f.x)-.0)-.006)*step(abs(f.y),.32));y=max(y,cv(abs(length(f)-.13)-.005));col=mix(col,vec3(.78,.52,.05),y*.85);}}
if(ty==9){float p=cv(rr(f,vec2(.475),.05));col=mix(col,as*1.7,p);bp=mix(bp,ap,p);gR=mix(gR,.9,p);bk=1.-p;float w=0.;for(int j=0;j<4;j++){float z=-.375+float(j)*.25;float s=(j==0||j==2)?1.:-1.;float q=(f.y-z)*s;if(abs(f.x)<.415&&abs(q)<.062)w=max(w,cv(abs(fract((f.x+.415)*20.*.6)-.5)/12.-.00-(.0415-.0035)*0.-.0032+.0)*0.);float u=abs(fract((f.x+.41)/.0745+.5)-.5)*.0745;w=max(w,cv(max(u-.0035,max(abs(f.x)-.413,abs(q)-.052))));w=max(w,cv(max(abs(q+.052)-.0035,abs(f.x)-.413)));}col=mix(col,vec3(.80),w*p*.85);}
if(ty==8){float a=rr(f,vec2(.45),.04);float p=cv(a);col=mix(col,co*.86,p);bp=mix(bp,kp,p);bk=1.-p;gR=mix(gR,.85,p);float y=cv(abs(a+.05)-.008);col=mix(col,mix(vec3(.06),vec3(.80,.55,.04),step(.5,fract((g.x+g.y)*9.))),y*.9);}
if(ty==5){float a=length(f)-.30;float p=cv(a);col=mix(col,co*.95,p);bp=mix(bp,kp,p);bk=1.-p;float r=cv(abs(f.x)-.035)*step(.0,f.y);col=mix(col,co*.9,r);col=mix(col,vec3(.10,.16,.05),cv(abs(length(f)-.315)-.016)*(1.-r));}
// 夜：駐機場とターミナルのまわりは、照明の光がおちている
if(ty==3||ty==4||ty==6||ty==9||ty==7||ty==8){float l=mix(1.,.45,smoothstep(.15,.62,length(f)));gE+=col*(ty==9?vec3(1.0,.72,.42)*.32:vec3(1.,.90,.74)*.50)*l*nt;}
if(tw||rw)gE+=col*vec3(.5,.62,1.)*.05*nt;}
// 島のまわりの道
if(gs.z<.5){float q=abs(isl+7.)-.95;float s0=e0*10.;float p=clamp(.5-q/s0,0.,1.);float edge=smoothstep(-1.3,-1.1,isl);vec4 P1=texture2D(tP,g*4.3);col=mix(col,vec3(.105,.105,.11)*(.7+.5*P1.a),p);float along=(abs(vW.x)>${AX - RC}.?vW.z:vW.x);float w=clamp(.5-(abs(abs(isl+7.)-.86)-.035)/s0,0.,1.);w=max(w,clamp(.5-(abs(isl+7.)-.035)/s0,0.,1.)*step(.5,fract(along*.42)));col=mix(col,vec3(.8),w*p*.8);bp=mix(bp,(P1.xy-.5)*.8,p);gR=mix(gR,.9,p);
col=mix(col,vec3(.40,.39,.37)*(.8+.3*n2.g),edge);bk*=1.-max(p,edge);gE+=col*vec3(1.,.72,.42)*.10*p*nt;
// マス目の線と、えらんでいるマス
if(in_){vec2 q=abs(f);float ed=.5-max(q.x,q.y);col=mix(col,vec3(1.),clamp(.5-(ed-.010)/e0*.6,0.,1.)*gl*.30);if(hv.z>0.&&all(lessThan(abs(c-hv.xy),vec2(.5)))){float b=clamp(.5-(ed-.030)/e0,0.,1.);float pu=.75+.25*sin(tm*5.);col=mix(col,hc*.9,.38*hv.z*pu);gE+=hc*(b*1.1+.05)*hv.z*pu;}}}
gN=normalize(vec3(-bp.x*.85,1.,-bp.y*.85));gC=col;}
` + s.fragmentShader.replace('#include <map_fragment>', 'ground();diffuseColor.rgb=gC;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gR;').replace('#include <normal_fragment_maps>', 'normal=normalize((viewMatrix*vec4(gN,0.)).xyz);').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=gE;');
  });
  return m;
}
// マス目の中身を、地面の計算にわたす。A=空港の調べ（滑走路など）
export function groundData(m, M, A, g) {
  const Q = m.userData.u, a = Q.tA.value.image.data, b = Q.tB.value.image.data, { COLS, ROWS, NC } = M, D = [[0, -1], [1, 0], [0, 1], [-1, 0]], at = (x, y) => x < 0 || y < 0 || x >= COLS || y >= ROWS ? '' : g[y * COLS + x]; a.fill(0); b.fill(0);
  const PV = new Set(['tw', 'apron', 'gate', 'rw', 'hangar']), CO = new Set(['term', 'gate', 'apron', 'hangar']);
  for (let c = 0; c < NC; c++) { const t = g[c], x = c % COLS, y = (c / COLS) | 0; if (!t) continue; let cn = 0, sb = 0, hl = 0, td = -1; D.forEach(([dx, dy], i) => { const q = at(x + dx, y + dy); if (t === 'tw' && PV.has(q)) cn |= 1 << i; if (t === 'gate' && (q === 'tw' || q === 'rw' || q === 'apron')) cn |= 1 << i; if (t === 'rw' && (q === 'tw' || q === 'apron' || q === 'gate')) cn |= 1 << i; if (CO.has(t) && CO.has(q)) sb |= 1 << i; if (t === 'tw' && q === 'rw') hl |= 1 << i; if (q === 'term' && td < 0) td = i; });
    a[c * 4] = T[t]; a[c * 4 + 1] = cn; a[c * 4 + 2] = t === 'gate' ? Math.max(0, td) : 0; a[c * 4 + 3] = 0; b[c * 4] = sb; b[c * 4 + 1] = hl; b[c * 4 + 3] = (c * 97) % 255; }
  const inH = new Set(); for (const r of A.R) { const n = r.cells.length; r.cells.forEach((c, i) => { inH.add(c); a[c * 4 + (r.dir === 'h' ? 2 : 3)] = 1 | (i === 0 ? 2 : 0) | (i === n - 1 ? 4 : 0) | (i === 1 && n > 2 ? 8 : 0) | (i === n - 2 && n > 2 ? 16 : 0); }); }
  for (let c = 0; c < NC; c++) if (g[c] === 'rw' && !inH.has(c)) a[c * 4 + 2] = 1;   // 1マスだけ
  Q.tA.value.needsUpdate = Q.tB.value.needsUpdate = true;
}
void NOISE; void lin;
