// 釣りシミュレーター 3D：水と空気の境目。水の中を通った長さだけ、光がへって水の色にとける（1つの画面に水の上と中を同時に映せる）
import { THREE, V3, lin, clamp, lerp } from '../../assets/cine/core.js';
import { fogUniforms as FG } from '../../assets/cine/sky.js';
const C = THREE.ShaderChunk, v4 = (...a) => ({ value: new THREE.Vector4(...a) });
// uwK=(水の計算をする, 画面までの近さ, 時間, 水ぎわのゆれ) uwE=水1mでへる光 uwA/uwB=上/下を見たときの水の色 uwS=水の中の太陽の向き uwG=その明るさ uwC=(ゆれる光, こまかさ)
Object.assign(FG, { uwK: v4(1, .1, 0, 0), uwE: { value: V3(.42, .17, .2) }, uwA: { value: V3(.2, .5, .4) }, uwB: { value: V3(.01, .05, .05) }, uwS: v4(0, 1, 0, 0), uwG: { value: V3(1, .9, .6) }, uwC: v4(1.2, 1, .14, 0) });
C.fog_pars_fragment = C.fog_pars_fragment.replace('uniform vec4 fgW;', `uniform vec4 fgW,uwK,uwS,uwC;uniform vec3 uwE,uwA,uwB,uwG;
float uwLine(vec2 p){return uwK.w*(sin(dot(p,vec2(17.,6.))+uwK.z*1.7)+.55*sin(dot(p,vec2(-11.,25.))-uwK.z*1.2)+.3*sin(dot(p,vec2(43.,-13.))+uwK.z*2.6));}
float uwStart(vec3 wd,float cz){vec3 p=cameraPosition+wd*(uwK.y/max(cz,.05));return p.y-uwLine(p.xz);}
`);
C.fog_fragment = `#ifdef USE_FOG
{float fgD=length(vFgV);vec3 fgR=vFgV/max(fgD,1e-4);vec3 wd=fgR*mat3(viewMatrix);vec3 wp=cameraPosition+wd*fgD;float s0=min(uwK.y/max(-fgR.z,.05),fgD),Lt=max(fgD-s0,0.),Lw=0.,y0=1.,y1=wp.y;
if(uwK.x>0.){y0=uwStart(wd,-fgR.z);if(y0<0.&&y1<0.)Lw=Lt;else if(y0<0.)Lw=Lt*clamp(-y0/max(y1-y0,1e-4),0.,1.);else if(y1<0.)Lw=Lt*clamp(-y1/max(y0-y1,1e-4),0.,1.);
if(y1<-.03){vec2 cq=(wp.xz-uwS.xz/max(uwS.y,.3)*wp.y)*uwC.y;float k=clamp(cst(mod(cq,6.2831853)-250.,uwK.z*.55+23.),0.,2.2);k=k*.75+.35*clamp(cst(mod(cq*1.83+2.,6.2831853)-250.,uwK.z*.7+7.),0.,1.6);gl_FragColor.rgb*=exp(uwE*y1*.55)*(1.+uwC.x*(k-uwC.z)*exp(y1*.12)*(1.-smoothstep(6.,22.,fgD)));}}
for(int ps=0;ps<2;ps++){bool air=(y0<0.)==(ps==0);
if(air){float La=Lt-Lw;
#ifdef FOG_EXP2
float fgA=fogDensity*La;if(fgH>0.){float dy=dot(fgR,fgU.xyz)*La*fgH;fgA*=exp(-max(fgU.w*fgH,-4.))*(abs(dy)<1e-3?1.:(1.-exp(-clamp(dy,-12.,12.)))/dy);}float fogFactor=1.-exp(-fgA);
#else
float fogFactor=smoothstep(fogNear,fogFar,La);
#endif
float fgG=pow(max(dot(fgR,fgS.xyz),0.),7.)*fgS.w;gl_FragColor.rgb=mix(gl_FragColor.rgb,fogColor+fgC*fgG,clamp(fogFactor,0.,1.));}
else if(Lw>0.){vec3 T=exp(-uwE*Lw);float ym=clamp((y0<0.?y0:0.)+wd.y*min(Lw,5.)*.5,-14.,0.),mu=max(dot(wd,uwS.xyz),0.);vec3 W=mix(uwB,uwA,smoothstep(-.75,.8,wd.y))*exp(ym*uwC.w)+uwG*(pow(mu,5.)*.35+pow(mu,28.)*.8)*uwS.w*exp(ym*.12);gl_FragColor.rgb=gl_FragColor.rgb*T+W*(1.-T);}}}
#endif`;
export const AQ = FG;
// 水の中のまわりの光（反射用）。top=真上の明るい窓 mid=横 low=底
export function waterEnv(c, { top = 0xd8f0c8, mid = 0x2f6f5c, low = 0x0c211c, sun = V3(.3, .8, -.4), sunC = 0xfff0c0, k = 5 }) {
  const g = new THREE.PMREMGenerator(c.r), sc = new THREE.Scene(); sc.add(new THREE.Mesh(new THREE.SphereGeometry(10, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { a: { value: lin(top) }, b: { value: lin(mid) }, d: { value: lin(low) }, s: { value: sun.clone().normalize() }, e: { value: lin(sunC).multiplyScalar(k) } }, vertexShader: 'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 p;uniform vec3 a,b,d,s,e;void main(){vec3 n=normalize(p);float w=smoothstep(.6,.76,n.y);vec3 k=mix(d,b,smoothstep(-.9,.45,n.y));k=mix(k,a*1.7,w);float m=max(dot(n,s),0.);k+=e*(smoothstep(.93,.985,m)+.12*pow(m,9.));gl_FragColor=vec4(k,1.);}' })));
  const rt = g.fromScene(sc, 0, .1, 100); g.dispose(); return rt.texture;
}
// 太陽の光が水に入って曲がったあとの向き（水から太陽へ向かう線）
export const refr = s => { const h = Math.hypot(s.x, s.z) || 1e-6, a = Math.asin(Math.min(1, h / 1.333)), y = Math.cos(a), k = Math.sin(a) / h; return V3(s.x * k, y, s.z * k).normalize(); };
// 水ぎわの線（カメラが水面をまたぐときの、レンズに付いた水のふち）
export function waterline(c) {
  const m = new THREE.ShaderMaterial({ uniforms: { uwK: FG.uwK, col: { value: V3(1, 1, 1) }, w: { value: 1 } }, transparent: true, depthTest: false, depthWrite: false, vertexShader: 'varying vec3 q;varying vec3 vv;void main(){vec4 p=inverse(projectionMatrix)*vec4(position.xy,-1.,1.);vv=p.xyz/p.w;q=(inverse(viewMatrix)*vec4(vv,1.)).xyz;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `varying vec3 q;varying vec3 vv;uniform vec4 uwK;uniform vec3 col;uniform float w;float uwLine(vec2 p){return uwK.w*(sin(dot(p,vec2(17.,6.))+uwK.z*1.7)+.55*sin(dot(p,vec2(-11.,25.))-uwK.z*1.2)+.3*sin(dot(p,vec2(43.,-13.))+uwK.z*2.6));}
void main(){float y=(q.y-uwLine(q.xz))/(uwK.y*w),a=exp(-pow(y*190.,2.)),b=exp(-pow((y+.012)*105.,2.)),d=exp(-pow((y-.012)*120.,2.));float o=clamp(a*.8+b*.62+d*.3,0.,1.);if(o<.01)discard;vec3 k=mix(col*.1,col*.8,clamp(a*1.2-b*.25,0.,1.));gl_FragColor=vec4(k,o);}` });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 30; o.userData.noMirror = true; c.scene.add(o); c.pre.push((r, cam) => { o.visible = Math.abs(cam.position.y) < .3; m.uniforms.col.value.copy(c.sky.horC).multiplyScalar(1.1).addScaledVector(FG.uwA.value, .5); }); return o;
}
// 水面の部品を、またいだ見え方に合わせる
export function fitWater(c, w) {
  const m = w.material; m.fragmentShader = m.fragmentShader.replace('bool under=V.y<0.;', 'bool under=V.y<0.;{vec3 wd=normalize(vFgV)*mat3(viewMatrix);float y0=uwStart(wd,-normalize(vFgV).z);if(uwK.x>0.&&abs(cameraPosition.y)<.4&&(y0<0.)!=under)discard;}');
  m.vertexShader = m.vertexShader.replace('*smoothstep(0.,1.2,dp);', '*smoothstep(0.,1.2,dp)*mix(1.,smoothstep(.5,3.5,distance(p.xz,cameraPosition.xz)),1.-smoothstep(.15,.5,abs(cameraPosition.y)));');
  // 水の中から見上げた水面：真上は空の窓、ななめは水の中を映すかがみ
  m.fragmentShader = m.fragmentShader.replace('c=mix(deep*lit*1.6,sky(refract(-V,N,1.33))*.9,t)+sunC*pow(max(dot(refract(-V,N,1.33),sun),0.),180.)*4.*t;', 'vec3 rf=refract(-V,N,1.33);t=smoothstep(.57,.70,nv);float rp=clamp((n1.x+n2.y+n1.y)*1.6+.5,0.,1.);vec3 ti=mix(uwB,uwA,.55+.75*rp*rp)*1.15;float mu=max(dot(-V,uwS.xyz),0.);c=mix(ti,(sky(rf)*.55+uwA*.7)*(.75+.7*rp),t)+uwG*(pow(mu,7.)*.5*smoothstep(.25,.85,rp)+pow(mu,60.)*3.2*smoothstep(.3,.75,rp));')
  const f = c.pre[c.pre.length - 1]; c.pre[c.pre.length - 1] = (r, cam) => { FG.uwK.value.y = cam.near; FG.uwK.value.z = c.t; FG.uwK.value.x = 0;
    // 水面に映る絵を描く間だけ、霧の向きも上下さかさまにする
    const U = FG.fgU.value, S = FG.fgS.value, u0 = U.clone(), s0 = S.clone(), sy = c.sky.sun.y; U.set(u0.x, -u0.y, -u0.z, 0); S.set(-(s0.x - 2 * sy * u0.x), s0.y - 2 * sy * u0.y, s0.z - 2 * sy * u0.z, s0.w); f(r, cam); U.copy(u0); S.copy(s0); FG.uwK.value.x = 1; };
}
