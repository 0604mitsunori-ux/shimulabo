// 東京タイピング 3D：町ぜんたいで使う光と天気の値（あかりのつく割合・雪・ぬれ）
import { THREE, clamp, lerp, NOISE } from '../../assets/cine/core.js';
import { onMat } from '../../assets/cine/sky.js';
export const GU = { uLit: { value: 0 }, uSW: { value: new THREE.Vector2() }, uT: { value: 0 } };
// 雪・雨：上を向いた面だけ、白くつもる／ぬれて光る（今ある材質に足す）
export const sky2 = m => {
  const f = m.onBeforeCompile, key = m.customProgramCacheKey(); m.onBeforeCompile = function (s, r) {
    f.call(this, s, r); s.uniforms.uSW = GU.uSW; s.fragmentShader = 'uniform vec2 uSW;\n' + s.fragmentShader.replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n{float up=inverseTransformDirection(normal,viewMatrix).y,sn=smoothstep(.35,.72,up)*uSW.x,wt=smoothstep(.55,.95,up)*uSW.y;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.84,.89,.96),sn);roughnessFactor=mix(mix(roughnessFactor,.92,sn),.16,wt*.85);diffuseColor.rgb*=1.-wt*.34;}');
  }; m.customProgramCacheKey = () => key + 'sw'; return m;
};
// 木の葉：ふちを葉の形にちらして、ふんわり見せる
export const leafMat = () => { const m = new THREE.MeshStandardMaterial({ roughness: .86, envMapIntensity: 1 }); return sky2(onMat(m, 'ttlf', s => { s.vertexShader = 'varying vec3 vLo;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvLo=position*length(instanceMatrix[0].xyz)+instanceMatrix[3].xyz*.37;'); s.fragmentShader = NOISE + 'varying vec3 vLo;\n' + s.fragmentShader.replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{float ds=length(vViewPosition),fr=clamp(1.-ds/150.,0.,1.);float a=n3(vLo*4.6),b=n3(vLo*10.5+7.),nv=abs(dot(normal,normalize(vViewPosition)));if(nv<(.20+.5*(a*.6+b*.4))*.72*fr)discard;vec3 g=vec3(n3(vLo*7.+3.),n3(vLo*7.+19.),n3(vLo*7.+41.))-.5;normal=normalize(normal+mat3(viewMatrix)*g*1.5*(.35+.65*fr));float k=a*.55+b*.45;diffuseColor.rgb*=mix(1.,.50+1.05*k,.35+.65*fr);}`); })); };
// 夜だけ光る：emissive の強さを、あかりの割合に合わせる
const NL = []; export const nightly = (m, k = 1, day = 0) => { NL.push([m, k, day]); return m; };
export const lights = lit => { GU.uLit.value = lit; for (const [m, k, d] of NL) { const v = lerp(d, k, clamp(lit * 1.25)); if (m.isMeshBasicMaterial) { m.userData.c0 ||= m.color.clone(); m.color.copy(m.userData.c0).multiplyScalar(v); m.visible = v > .01; } else m.emissiveIntensity = v; } };
// 1日の光（元のページの時刻の表と同じ）： 時刻, あかりのつく割合
const DAY = [[0, .4], [.13, .06], [.42, 0], [.58, .22], [.70, .72], [.82, .95], [1, 1]];
export const litOf = t => { let i = 0; while (i < DAY.length - 2 && t > DAY[i + 1][0]) i++; const [a, p] = DAY[i], [b, q] = DAY[i + 1]; return lerp(p, q, clamp((t - a) / (b - a))); };
// 太陽の道：朝は手前の右から、昼は高く、夕方は町のむこうへしずむ
const SUN = [[0, 6, 62], [.13, 25, 42], [.30, 50, 30], [.42, 52, 48], [.50, 28, 62], [.57, 12, 72], [.625, 6.2, 172], [.67, 2.6, 184], [.72, -2, 188], [.80, -7, 190], [1, -16, 194]];
export const sunOf = t => { let i = 0; while (i < SUN.length - 2 && t > SUN[i + 1][0]) i++; const p = SUN[i], q = SUN[i + 1], k = clamp((t - p[0]) / (q[0] - p[0])); return { el: lerp(p[1], q[1], k), az: lerp(p[2], q[2], k) }; };
