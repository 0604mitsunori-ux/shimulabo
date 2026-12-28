// 宿の3D：人のシェーダー。骨の向きを1枚の絵（uPose）で受けとって、全員を1回で描く。肌・髪・着物の柄・顔の絵は uPp（32枚重ね）
import { THREE } from './yado3d-geo.js';
import { COM, PRE, TINT } from './yado3d-gl.js';
export const TX = 56;   // 1行＝1人の画素数。骨16本×3 ＋ 48:部品の印と出方 49:部屋の番号と灯りの場所 50:足し光など 51〜53:色12個 54:顔・灯り・印のつづき・柄 55:色4個（番号32〜35）
export const LY = { none: 0, cloth: 1, hair: 2, face: 3, pat: 4, mon: 5 };
// 決まった色（12〜）
export const PAL = { white: 12, steel: 13, dark: 14, cloth: 15, paper: 16, navy: 17, rubber: 18, red: 19, brass: 20, wood: 21, led: 22, scr: 23, lamp: 24, pink: 25, yellow: 26, brown: 27, grey: 28, lgrey: 29, green: 30, blue: 31 };
const POSE = `uniform sampler2D uPose;vec4 tx(int i){return texelFetch(uPose,ivec2(i,int(aQ.w+.5)),0);}
bool pose(vec3 q,vec3 m,out vec3 p,out vec3 n,out vec3 up){vec4 X=tx(48);int a=int(aQ.x+.5);up=vec3(0.,1.,0.);if(X.y<.01||(a>0&&((int(a<24?X.x:a<48?X.z:tx(54).z)>>(a%24))&1)==0)){p=vec3(0.,-60.,0.);n=vec3(0.,1.,0.);return false;}
 int i=int(aB.x+.5)*3,j=int(aB.y+.5)*3;mat3x4 M=mat3x4(tx(i),tx(i+1),tx(i+2));if(i!=j){float w=aB.z/255.;M=M*w+mat3x4(tx(j),tx(j+1),tx(j+2))*(1.-w);}p=vec4(q,1.)*M;n=vec4(m,0.)*M;up=vec4(0.,1.,0.,0.)*M;return true;}\n`;
const VP = PRE + `in vec3 position,normal;in vec2 uv;in vec4 aB,aQ;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP,vU;centroid out vec3 vN,vC,vE,vH;flat out vec3 vD;flat out vec4 vL,vQ;out vec2 vS;` + POSE + `
const vec3 PC[20]=vec3[20](vec3(.83,.81,.77),vec3(.62,.64,.66),vec3(.026,.022,.022),vec3(.84,.83,.81),vec3(.86,.78,.60),vec3(.028,.036,.070),vec3(.060,.056,.056),vec3(.52,.040,.028),vec3(.78,.55,.26),vec3(.42,.25,.12),vec3(1.,.62,.28),vec3(.9,.95,1.),vec3(1.,.86,.62),vec3(.86,.46,.46),vec3(.90,.60,.08),vec3(.20,.105,.050),vec3(.32,.31,.32),vec3(.60,.59,.59),vec3(.12,.27,.10),vec3(.07,.15,.32));
vec3 hx(float v){return pow(vec3(floor(v/65536.),mod(floor(v/256.),256.),mod(v,256.))/255.,vec3(2.2));}
void main(){vec3 p,n,h;vP=vU=vN=vC=vE=vH=vD=vec3(0.);vL=vQ=vec4(0.);vS=vec2(0.);if(!pose(position,normal,p,n,h)){gl_Position=vec4(0.,0.,-9.,1.);return;}
 int s=int(aB.w+.5),ly=int(aQ.z+.5);vec4 g=tx(54);vec3 c=s<12?hx(tx(51+(s>>2))[s&3]):s>31?hx(tx(55)[s-32]):PC[s-12];float la=31.;vec2 q=uv;
 if(ly==4){float a=mod(g.w,32.);if(a>.5&&(g.w<31.5||s==3)){la=15.+a;q=uv*2.4;}else{ly=1;}}if(ly==1){la=28.;q=uv*4.;}else if(ly==2)la=29.;else if(ly==3){la=floor(g.x+.5);q=clamp(uv,.008,.992);}else if(ly==5){la=30.;q=clamp(uv,.008,.992);}
 vP=p;vN=n;vH=h;vU=vec3(q,la);vC=c;vD=hx(tx(55).w);vL=tx(49);vec4 e=tx(50);vQ=vec4(float(ly),s==0||s==8?1.:0.,s==13||s==20?1.:0.,e.x);vS=vec2(aQ.y/255.,tx(48).y);vE=s==23?vec3(.35,.5,.8):s==24?c*(1.7+1.5*g.y):vec3(0.);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FP = COM + TINT + `uniform sampler2DArray uPp;uniform sampler2D uRm;in vec3 vP,vU;centroid in vec3 vN,vC,vE,vH;flat in vec3 vD;flat in vec4 vL,vQ;in vec2 vS;
void main(){if(vS.y<.99&&ign(gl_FragCoord.xy)>=vS.y)discard;int ly=int(vQ.x+.5);vec4 t=texture(uPp,vU);float ro=vS.x,me=vQ.z,ht=t.a,sk=vQ.y;bool hr=ly==2,fc=ly==3;vec3 alb=vC;
 if(fc)alb=mix(vC,t.rgb,t.a);else if(hr)alb=vC*t.rgb*mix(.62,1.18,ro);else if(ly==4){alb=mix(vC,vD,t.r);alb=mix(alb,vec3(.80,.77,.69),t.g);alb*=.70+.60*t.b;}else if(ly==5){if(t.a<.5)discard;}else if(ly==1)alb=vC*t.rgb;if(!fc&&!hr&&sk<.5)alb*=.86;
 vec3 V=normalize(uCam-vP),N=normalize(vN);if(!gl_FrontFacing)N=-N;
#ifndef LITE
 if(ly==1||ly==4){vec3 dx=dFdx(vP),dy=dFdy(vP),a=cross(dy,N),b=cross(N,dx);float de=dot(dx,a),h1=dFdx(ht),h2=dFdy(ht);vec3 g=sign(de)*(h1*a+h2*b);N=normalize((abs(de)+1e-9)*N-.0024*g);}
#endif
 float nv=clamp(dot(N,V),0.,1.),ff=max(0.,dot(N,normalize(V+vec3(0.,.35,0.))));vec3 s,c;
 if(vL.x>.5){vec4 rm=texelFetch(uRm,ivec2(int(vL.x+.5),0),0);vec3 l=vL.yzw-vP;float d2=dot(l,l);l/=sqrt(d2);vec3 k=tint(rm.y)*uLK.a*rm.x;s=k*2.1*(max(dot(N,l),0.)*.85+.34)/(.55+d2*.42)+uInn;c=alb*(s+k*.30*ff);vec3 H=normalize(l+V);c+=k*pow(max(dot(N,H),0.),mix(60.,8.,ro))*.10;}
 else{c=lit(vP,N,V,alb,hr?.60:ro,me,1.);LV v=vol(vP+N*.25);vec3 am=mix(uGnd,uSky,.55)*(.25+.75*v.s);s=irr(v,N)+am;
  // 灯りは頭の上や横にあるので、こちらを向いた顔が暗くならないように、前からうすく照らす
  vec3 fr=v.c*.55+am*.45;c+=mix(fr,vec3(dot(fr,vec3(.33)))*vec3(1.08,1.,.88),.5)*alb*ff*ff*(.22+.55*sk+vQ.w);c+=alb*irr(v,-N)*(sk>.5?.0:.16);
  float rim=pow(1.-nv,3.)*(.35+.65*clamp(.5-.8*dot(V,normalize(v.d+vec3(0.,.001,0.))),0.,1.));c+=(v.c*.55+uKeyC*.22*shad1(vP+N*.1)*max(-dot(V,uKey.xyz)+.2,0.))*(alb*.8+.03)*rim*(1.-me);}
 if(sk>.5)c+=alb*vec3(.50,.11,.05)*s*.16*(1.-abs(dot(N,V))*.5);
 // 髪のつや：毛の流れに直角な2本の光の帯
 if(hr){vec3 U=normalize(vH),T=U-N*dot(U,N);T/=max(length(T),.12);vec3 L1=normalize(vec3(.10,.97,.30)),h1=normalize(L1+V);float j=(t.a-.5)*.46,a1=dot(normalize(T+N*(.10+j)),h1),a2=dot(normalize(T+N*(-.16+j*1.3)),h1),g1=pow(max(1.-a1*a1,0.),46.)*smoothstep(-.25,.35,dot(N,L1)),g2=pow(max(1.-a2*a2,0.),16.)*smoothstep(-.2,.5,dot(N,L1));c+=s*(g1*(.12+.42*alb)+g2*alb*.9);}
 {float m=max(c.r,max(c.g,c.b));if(m>.62)c*=(.62+(m-.62)/(1.+(m-.62)*1.25))/m;}   // 灯りのすぐそばでも、顔が白くとばないように
 c+=vE*uLK.a;oC=fin(fog(c,vP),1.);oC.a=1.;}`;
const VPD = PRE + `in vec3 position,normal;in vec4 aB,aQ;uniform mat4 viewMatrix,projectionMatrix;` + POSE + `void main(){vec3 p,n,h;if(!pose(position,normal,p,n,h)||tx(48).y<.35||tx(49).x>.5){gl_Position=vec4(0.,0.,-9.,1.);return;}gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
export const pplMat = raw => ({ ppl: raw(VP, FP, { side: THREE.DoubleSide }), dPpl: raw(VPD, PRE + 'out vec4 oC;void main(){oC=vec4(1.);}', { side: THREE.DoubleSide, colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 3 }) });
