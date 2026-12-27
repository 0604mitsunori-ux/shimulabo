// 街の明かり：街灯の光を、道・車・人・建物に同じ計算であてる。停電の広がり方もここ
import { THREE, V3, lin } from '../../assets/cine/core.js';
export const LAMPS = []; for (const [x, z] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) LAMPS.push([x * 11.4, z * 21], [x * 21, z * 11.4]); for (const d of [48]) LAMPS.push([-11.4, d], [11.4, -d], [d, 11.4], [-d, -11.4]);
export const CU = { lmp: { value: LAMPS.map(p => V3(p[0], 7.4, p[1])) }, lmC: { value: lin(0xffc98a).multiplyScalar(46) }, pow: { value: 400 }, night: { value: 1 }, wet: { value: 1 }, sigC: { value: V3() }, ctime: { value: 0 } };
export const GL = `uniform vec3 lmp[${LAMPS.length}];uniform vec3 lmC;uniform float pow_,night,wet,ctime;uniform vec3 sigC;
float hh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float onAt(vec2 p){float d=length(p);return step(d+hh(floor(p/9.))*14.,pow_);}
vec3 cityLight(vec3 p,vec3 n){vec3 r=vec3(0.);for(int i=0;i<${LAMPS.length};i++){vec3 d=lmp[i]-p;float q=dot(d,d);vec3 l=d/sqrt(q);r+=lmC*max(dot(n,l)*.8+.2,0.)*pow(max(l.y,0.),1.6)/(q+6.)*onAt(lmp[i].xz);}
vec3 a=abs(p);float e=min(max(a.x,a.z),min(max(a.x,14.5),max(a.z,14.5)));float w=exp(-abs(min(a.x,a.z)-14.5)*.38)*exp(-max(p.y-1.,0.)*.4);r+=vec3(1.,.72,.42)*w*.42*onAt(p.xz+3.);return (r+sigC*exp(-dot(p.xz,p.xz)*.0035)*.35)*night;}
`;
export const uni = s => { for (const k in CU) s.uniforms[k === 'pow' ? 'pow_' : k] = CU[k]; };
export function lit(m, k = 1) {
  const o = m.onBeforeCompile, key = m.customProgramCacheKey?.() || ''; m.onBeforeCompile = (s, r) => { o?.call(m, s, r); uni(s); s.vertexShader = 'varying vec3 vWp;\n' + s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
{vec4 q=vec4(transformed,1.);
#ifdef USE_INSTANCING
q=instanceMatrix*q;
#endif
vWp=(modelMatrix*q).xyz;}`); s.fragmentShader = 'varying vec3 vWp;\n' + GL + s.fragmentShader.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
totalEmissiveRadiance+=diffuseColor.rgb*cityLight(vWp,inverseTransformDirection(normal,viewMatrix))*${k.toFixed(2)};`); }; m.customProgramCacheKey = () => key + 'lit' + k; return m;
}
