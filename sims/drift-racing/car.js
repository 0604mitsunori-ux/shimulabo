// ドリフト用の車：横から見た線と輪切りで車体をつくり、窓・ライト・もよう・ドアの線は、場所を見て描き分ける。前=+z 左=+x（m）
import { THREE, V3, clamp, lerp } from '../../assets/cine/core.js';
import { onMat } from '../../assets/cine/sky.js';
import { merge, mtx, rbox, mesh, tube } from '../../assets/cine/mats.js';
export const ZF = 1.25, ZR = -1.35, RW = .325, TX = .775; const PI = Math.PI, L = 4.42, W = 1.74, H = 1.25;
const sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, g2 = (x, w) => Math.exp(-x * x / (w * w));
const curve = P => { const S = new THREE.CatmullRomCurve3(P.map(p => V3(p[0], p[1], 0)), false, 'centripetal').getPoints(200); return x => { let i = 1; while (i < S.length - 1 && S[i].x < x) i++; const a = S[i - 1], b = S[i]; return lerp(a.y, b.y, clamp((x - a.x) / Math.max(1e-6, b.x - a.x))); }; };
const ROOF = curve([[-.5, .60], [-.492, .735], [-.44, .765], [-.33, .775], [-.22, .895], [-.09, .985], [.0, 1], [.075, .97], [.235, .695], [.34, .655], [.44, .585], [.487, .50], [.5, .42]]), BELT = z => lerp(.665, .60, sm(-.25, .42, z));
const w0 = .075 * L, w1 = .232 * L, r0 = -.335 * L, r1 = -.115 * L, PB = -.115 * L, PC = -.235 * L;
function shell() {
  const seg = [1, 2, 5, 4, 5, 3, 6], nz = 84, Q = [], Z = [], P = [], C = [], I = []; seg.forEach((n, i) => { for (let k = 0; k < n; k++) Q.push(i + k / n); }); Q.push(7); const cap = [0, .3, .56, .76, .9, .97]; for (const k of cap) Z.push([-.5, k]); for (let i = 0; i <= nz; i++) { let u = i / nz * 2 - 1; u = Math.sign(u) * Math.pow(Math.abs(u), .86); Z.push([u * .5, 1]); } for (const k of cap.slice().reverse()) Z.push([.5, k]); const M = Q.length * 2 - 1, y0 = .17;
  for (const [z, k] of Z) {
    const e = Math.abs(z) * 2, end = Math.pow(e, 8), zm = z * L, fl = g2(zm - ZF, .50), rl = g2(zm - ZR, .54), w = W / 2 * (1 - end * (z > 0 ? .20 : .12)) * (1 - .02 * Math.cos(z * 6)), yb = BELT(z) * H, yr = Math.max(ROOF(z) * H, yb * .9), t = sm(0, .26 * H, yr - yb), ys = Math.min(yb, yr - .03), wr = lerp(w * .90, W / 2 * .70, t), y1 = y0 + end * .07, ww = w * (1 + .075 * fl + .095 * rl);
    const K = [[0, y1], [w * .9, y1], [ww * .985, y1 + .09], [ww, lerp(y1, ys, .74)], [w * (.955 + .035 * rl), ys + .015 * (fl + rl)], [wr, lerp(ys, yr - .05, t) + (1 - t) * (.018 + .02 * fl)], [wr * .84, yr - .006 - .012 * (1 - t) * fl], [0, yr + .018 * t + .008]], cv = i => K[clamp(i, 0, 7)];
    const pt = q => { const i = Math.min(6, Math.floor(q)), f = q - i, a = cv(i - 1), b = cv(i), c = cv(i + 1), d = cv(i + 2), T = .32, h = (p0, p1, p2, p3) => { const m1 = (p2 - p0) * T, m2 = (p3 - p1) * T, f2 = f * f, f3 = f2 * f; return (2 * f3 - 3 * f2 + 1) * p1 + (f3 - 2 * f2 + f) * m1 + (-2 * f3 + 3 * f2) * p2 + (f3 - f2) * m2; }; return i === 0 ? [lerp(b[0], c[0], f), y1] : [h(a[0], b[0], c[0], d[0]), h(a[1], b[1], c[1], d[1])]; };
    const yc = lerp(y1, ys, .5), ez = zm + Math.sign(z) * (k < 1 ? (1 - Math.pow(k, 4)) * .075 : 0); for (let i = 0; i < M; i++) { const q = i < Q.length ? Q[i] : Q[M - 1 - i], s = i < Q.length ? 1 : -1, [x, y] = pt(q); P.push(s * x * k, lerp(yc, y, k), ez); C.push(q, k < 1 ? 1 : 0); }
  }
  for (let j = 0; j < Z.length - 1; j++) for (let i = 0; i < M; i++) { const a = j * M + i, b = j * M + (i + 1) % M, c = a + M, d = b + M; I.push(a, b, c, b, d, c); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(C, 2)); g.setIndex(I); g.computeVertexNormals(); return g;
}
// ── もよう（横：上半分=左がわ、下半分=右がわ ／ 上：屋根とボンネット）
const FT = '"Hiragino Sans","Noto Sans JP",sans-serif';
function livery() {
  const w = 2048, h = 1280, mk = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
  const side = mk(w, h, x => { x.fillStyle = '#eceff2'; x.fillRect(0, 0, w, h); for (let k = 0; k < 2; k++) {
    const hh = h / 2; x.save(); x.beginPath(); x.rect(0, k * hh, w, hh); x.clip(); x.translate(0, k * hh); const F = f => { x.save(); if (k) { x.translate(w, 0); x.scale(-1, 1); } f(); x.restore(); }, X = u => k ? w - u : u;   // F の中は「前が左」
    const poly = (c, P) => { x.fillStyle = c; x.beginPath(); P.forEach((p, i) => i ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1])); x.fill(); };
    F(() => { poly('#e23b1c', [[0, 0], [820, 0], [560, hh], [0, hh]]); poly('#ff7a1f', [[820, 0], [910, 0], [650, hh], [560, hh]]); poly('#142a55', [[1560, 0], [w, 0], [w, hh], [1180, hh]]); poly('#1fa3b8', [[1500, 0], [1560, 0], [1180, hh], [1120, hh]]); x.globalAlpha = .9; for (let i = 0; i < 26; i++) { const a = 860 + (i * 137 % 420), b = 60 + (i * 211 % 520); poly(i % 3 ? '#ff7a1f' : '#e23b1c', [[a, b], [a + 40 + i * 2, b], [a + 14 + i, b + 34], [a - 26, b + 34]]); } x.globalAlpha = 1; });
    x.textAlign = 'center'; x.textBaseline = 'middle'; const T = (s, u, v, z, c, o = {}) => { x.font = `${o.i ? 'italic ' : ''}900 ${z}px ${FT}`; x.lineJoin = 'round'; if (o.s) { x.strokeStyle = o.s; x.lineWidth = o.w || z * .14; x.strokeText(s, X(u), v); } x.fillStyle = c; x.fillText(s, X(u), v); };
    x.fillStyle = '#fff'; x.beginPath(); x.arc(X(1050), 236, 88, 0, 7); x.fill(); x.lineWidth = 10; x.strokeStyle = '#142a55'; x.stroke(); T('56', 1050, 241, 120, '#142a55', { i: 1 }); T('シミュラボ', 1030, 392, 62, '#142a55', { i: 1 }); x.restore(); } });
  const top = mk(1024, 2048, x => { const w = 1024, h = 2048; x.fillStyle = '#eceff2'; x.fillRect(0, 0, w, h); const poly = (c, P) => { x.fillStyle = c; x.beginPath(); P.forEach((p, i) => i ? x.lineTo(...p) : x.moveTo(...p)); x.fill(); };   // 上=前
    poly('#e23b1c', [[0, 0], [w, 0], [w, 760], [w / 2, 560], [0, 760]]); poly('#ff7a1f', [[0, 760], [w / 2, 560], [w, 760], [w, 850], [w / 2, 650], [0, 850]]); poly('#142a55', [[0, 1500], [w / 2, 1300], [w, 1500], [w, h], [0, h]]); poly('#1fa3b8', [[0, 1440], [w / 2, 1240], [w, 1440], [w, 1500], [w / 2, 1300], [0, 1500]]); x.fillStyle = '#fff'; x.fillRect(w / 2 - 74, 60, 44, 520); x.fillRect(w / 2 + 30, 60, 44, 520); x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = `italic 900 200px ${FT}`; x.fillStyle = '#142a55'; x.save(); x.translate(w / 2, 1060); x.rotate(PI); x.fillText('56', 0, 0); x.restore(); });
  const rear = mk(1024, 256, x => { x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = `italic 900 132px ${FT}`; x.fillStyle = '#fff'; x.fillText('v = √(μgr)', 512, 92); x.font = `900 54px ${FT}`; x.fillStyle = '#ff8a2a'; x.fillText('シミュラボ・サーキット', 512, 206); });
  return { side, top, rear };
}
const HEAD = `varying vec3 vO;varying vec2 vQ;varying vec3 vNo;uniform sampler2D tS,tP,tR;uniform vec2 uB;float gGl,gTr,gMt;vec3 gEm;float bx(vec2 p,vec2 b,float r){vec2 d=abs(p)-b+r;return length(max(d,0.))+min(max(d.x,d.y),0.)-r;}\n#define SS(a,b,x) smoothstep(a,b,x)\n`;
const F1 = x => x.toFixed(4);
const BODY = `
float L2=${F1(L / 2)},W2=${F1(W / 2)},ax=abs(vO.x),z=vO.z,y=vO.y,q=vQ.x;gGl=0.;gTr=0.;gMt=0.;gEm=vec3(0.);
float wf=length(vec2(z-${F1(ZF)},y-${F1(RW)})),wb=length(vec2(z-(${F1(ZR)}),y-${F1(RW)})),wr=min(wf,wb),sd=step(W2*.5,ax);
if(wr<.392&&sd>.5&&y<.80)discard;
float pil=SS(.030,.040,abs(z-(${F1(PB)})));
float sg=step(4.12,q)*step(q,4.93)*step(${F1(PC)}+(q-4.1)*.35,z)*step(z,${F1(w0)}+(4.93-q)*${F1((w1 - w0) * .95)}-.02)*pil;
float fg=step(4.96,q)*step(${F1(w0)},z)*step(z,${F1(w1)})*step(ax,W2*.80-(z-${F1(w0)})*-.05),rg=step(4.94,q)*step(${F1(r0)},z)*step(z,${F1(r1)})*step(ax,W2*.71);
gGl=clamp(sg+fg+rg,0.,1.);
#ifdef GLASS
if(gGl<.5)discard;diffuseColor=vec4(.010,.014,.018,sg>.5?.62:.50);
if(fg>.5&&z<${F1(w0)}+.10)diffuseColor=vec4(.08,.16,.32,1.);
#else
if(gGl>.5)discard;
float tv=clamp(y/${F1(H * .80)},.004,.996)*.5;vec3 S=mix(texture2D(tS,vec2(.5+z/${F1(L)},tv)).rgb,texture2D(tS,vec2(.5-z/${F1(L)},.5+tv)).rgb,step(0.,vO.x)),T=texture2D(tP,vec2(.5-vO.x/${F1(W * 1.12)},.5+z/${F1(L)})).rgb;
float up=SS(.55,.80,vNo.y)*step(3.9,q);diffuseColor.rgb=mix(S,T,up);
diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.020),step(4.1,q)*step(q,4.95)*step(${F1(PC)}-.10,z)*step(z,${F1(w1)}));
float seam=0.,d=9.;d=min(d,abs(z-(${F1(PB)})));d=min(d,abs(z-${F1(w1 - .16)}-(y-.6)*.10));seam=SS(.010,.004,d)*step(1.6,q)*step(q,4.05)*step(.30,y)*sd;
seam=max(seam,SS(.009,.003,abs(y-.305))*step(${F1(PB)},z)*step(z,${F1(w1 - .16)})*sd*step(q,3.4));
float hd=abs(bx(vec2(z-(${F1(PB + .20)}),y-.665),vec2(.085,.018),.016));seam=max(seam,SS(.006,.0,hd)*sd*step(q,4.));
float hood=step(4.6,q)*step(${F1(w1)}+.02,z);seam=max(seam,SS(.008,.003,min(abs(ax-W2*.735),abs(z-${F1(L * .455)}))) *hood*step(z,${F1(L * .457)})*step(ax,W2*.74));
float tr=step(4.6,q)*step(z,${F1(r0)}-.03);seam=max(seam,SS(.008,.003,abs(ax-W2*.70))*tr);
float vent=0.;{vec2 p=vec2(ax-.30,z-${F1(L * .325)});p.x+=p.y*.35;vent=SS(.006,-.004,bx(p,vec2(.10,.085),.02))*hood;gTr=max(gTr,vent*(.35+.65*step(.45,fract((z-.02*ax)*26.))));}
gTr=max(gTr,step(y,.215));gTr=max(gTr,SS(.415,.405,wr)*sd*step(y,.82));
float fz=step(L2-.42,z);vec2 g1=vec2(vO.x,y-.335);float gr=SS(.008,-.006,bx(g1,vec2(.52,.092),.05))*fz*SS(.55,.8,vNo.z+.25);
vec2 g3=vec2(ax-.655,y-.33);float gs=SS(.008,-.006,bx(g3+vec2(g3.y*.25,0.),vec2(.068,.085),.03))*fz;
float gu=SS(.006,-.004,bx(vec2(vO.x,y-.545),vec2(.40,.018),.014))*fz;
float mesh2=max(step(.72,fract((vO.x+y)*34.)),step(.72,fract((vO.x-y)*34.)));vec3 gc=mix(vec3(.004),vec3(.05),mesh2*(1.-gs));if(gr>.5&&abs(y-.33)<.055&&mesh2<.5)gc=vec3(.10,.105,.11)*(.5+.5*step(.4,fract(y*70.)));
diffuseColor.rgb*=1.-seam*.88;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.014),gTr);diffuseColor.rgb=mix(diffuseColor.rgb,gc,max(gr,max(gs,gu)));gTr=max(gTr,max(gr,max(gs,gu)));
vec2 hp=vec2(ax-.595,y-.585-(ax-.6)*.16);float hl=SS(.008,-.006,bx(hp,vec2(.150,.052),.03))*fz;float l1=length(hp-vec2(.045,.0)),l2=length(hp-vec2(-.060,-.002));
vec3 lc=mix(vec3(.012),vec3(.5),SS(.044,.038,l1)*SS(.026,.034,l1)+SS(.036,.030,l2)*SS(.020,.027,l2));diffuseColor.rgb=mix(diffuseColor.rgb,lc,hl);
gEm+=hl*uB.y*vec3(1.,.95,.84)*(7.*SS(.034,.008,l1)+5.*SS(.028,.008,l2)+2.6*SS(.010,.004,abs(hp.y+.040))*step(abs(hp.x),.12));
float bz=step(z,-L2+.40);vec2 tp=vec2(ax-.56,y-.695);float tb=bx(tp,vec2(.205,.052),.045),tl=SS(.008,-.006,tb)*bz;float ring=SS(.012,.006,abs(length(tp-vec2(.105,0.))-.030))+SS(.012,.006,abs(length(tp-vec2(-.0,0.))-.030));
diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.10,.006,.006),tl);gEm+=tl*vec3(1.,.030,.010)*((.35+1.6*ring)*uB.y*.8+uB.x*(1.5+7.*ring));
float gb=SS(.008,-.006,bx(vec2(vO.x,y-.695),vec2(.34,.045),.02))*bz;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.02),gb);
{vec2 u=vec2(.5-vO.x/1.16,(y-.345)/.29);vec4 R=texture2D(tR,u);diffuseColor.rgb=mix(diffuseColor.rgb,R.rgb,R.a*bz*step(abs(u.x-.5),.5)*step(abs(u.y-.5),.5));seam=SS(.007,.003,abs(y-.628))*bz;diffuseColor.rgb*=1.-seam*.85;}
float df=SS(.008,-.006,bx(vec2(vO.x,y-.23),vec2(.50,.09),.03))*bz;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.012),df);gTr=max(gTr,df);
if(!gl_FrontFacing){diffuseColor.rgb=vec3(.045,.045,.05);gEm=vec3(0.);gTr=1.;}
gMt=max(hl,tl);
#endif
`;
function skin(tex, glass) {
  const m = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: glass ? .04 : .30, metalness: glass ? 0 : .22, clearcoat: 1, clearcoatRoughness: .04, envMapIntensity: glass ? 1.7 : 1.15, side: glass ? THREE.FrontSide : THREE.DoubleSide, transparent: !!glass, depthWrite: !glass }); if (glass) m.defines = { ...m.defines, GLASS: 1 }; const U = { tS: { value: tex.side }, tP: { value: tex.top }, tR: { value: tex.rear }, uB: { value: new THREE.Vector2(0, 1) } };
  onMat(m, 'dcar' + +!!glass, s => { Object.assign(s.uniforms, U); s.vertexShader = 'varying vec3 vO;varying vec2 vQ;varying vec3 vNo;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;vQ=uv;vNo=normal;');
    s.fragmentShader = HEAD + s.fragmentShader.replace('#include <map_fragment>', BODY).replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.10,gMt);roughnessFactor=mix(roughnessFactor,.72,gTr);').replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor*=1.-max(gTr,gMt);').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=gEm;').replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.clearcoat*=1.-gTr*.95;'); });
  m.userData.B = U.uB; return m;
}
function wheel() {
  const pts = a => a.map(p => new THREE.Vector2(p[0], p[1])), n = 56, R = RW, w = .122, tire = new THREE.LatheGeometry(pts([[.232, -w], [.246, -w - .004], [.275, -w - .010], [.302, -w - .002], [.318, -w + .018], [R, -w + .042], [R, w - .042], [.318, w - .018], [.302, w + .002], [.275, w + .010], [.246, w + .004], [.232, w]]), n), barrel = new THREE.LatheGeometry(pts([[.232, -w], [.226, -w + .01], [.205, -.05], [.205, .055], [.222, w - .02], [.238, w - .002], [.244, w + .003]]), n), P = [[tire, null, 0x101012], [barrel, null, 0xc9ccd0]];
  const hub = new THREE.CylinderGeometry(.052, .062, .05, 24), sp = rbox(.036, .034, .185, .012, 2), nut = new THREE.CylinderGeometry(.0085, .0085, .02, 6); for (let i = 0; i < 6; i++) for (const o of [-1, 1]) { const a = i * PI / 3 + o * .15, m = mtx(0, 0, 0, 0, a, 0).multiply(mtx(o * .004, .052, .128, .24, -o * .10, 0)); P.push([sp, m, 0xb98a3c]); } P.push([hub, mtx(0, .045, 0), 0xb98a3c], [new THREE.CylinderGeometry(.022, .026, .03, 18), mtx(0, .078, 0), 0xc23a22]); for (let i = 0; i < 5; i++) P.push([nut, mtx(Math.cos(i * 1.2566) * .038, .074, Math.sin(i * 1.2566) * .038), 0x222428]);
  for (let i = 0; i < 48; i++) P.push([new THREE.BoxGeometry(.0045, .10, .004), mtx(Math.cos(i * PI / 24) * R, .044, Math.sin(i * PI / 24) * R, 0, -i * PI / 24, .5), 0x060607], [new THREE.BoxGeometry(.0045, .10, .004), mtx(Math.cos(i * PI / 24) * R, -.044, Math.sin(i * PI / 24) * R, 0, -i * PI / 24, -.5), 0x060607]); return merge(P);   // 軸=y（外がわ=+y）
}
export class Car {
  constructor(parent) {
    const r = this.root = new THREE.Group(), b = this.body = new THREE.Group(); parent.add(r); r.add(b); const tx = livery(), g = shell(), m = this.m = skin(tx), gm = skin(tx, true); const B = mesh(g, m, 0, 0, 0, { parent: b }), Gs = mesh(g, gm, 0, 0, 0, { parent: b, cast: false, recv: false }); Gs.renderOrder = 3; B.customDepthMaterial = undefined;
    const vc = (o = {}) => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .55, ...o }), K = 0x131417, cf = vc({ roughness: .34, metalness: .3, side: THREE.DoubleSide }), pt = vc({ roughness: .3, metalness: .2 }), P = [];
    // 羽・下まわり・部品
    P.push([rbox(1.50, .018, .30, .008, 2), mtx(0, .185, 2.17), K]); for (const s of [-1, 1]) { P.push([rbox(.018, .11, .36, .008, 2), mtx(s * .75, .235, 2.08, 0, s * -.12), K], [rbox(.13, .012, .15, .005, 2), mtx(s * .80, .40, 2.00, -.22, s * -.32, s * .12), K], [rbox(.13, .012, .15, .005, 2), mtx(s * .81, .485, 1.96, -.22, s * -.30, s * .12), K], [rbox(.055, .075, 1.72, .014, 2), mtx(s * .885, .185, -.05), K], [rbox(.02, .12, .30, .006, 2), mtx(s * .885, .235, -.78), K]); }
    P.push([rbox(1.20, .02, .30, .006, 2), mtx(0, .175, -2.14, .20), K]); for (let i = -2; i <= 2; i++) P.push([rbox(.014, .12, .34, .005, 1), mtx(i * .20, .20, -2.14, .10), K]); for (const s of [-1, 1]) P.push([new THREE.CylinderGeometry(.052, .052, .20, 24, 1, true), mtx(s * .06 + .50, .285, -2.24, PI / 2 - .08), 0xb9bcc2], [new THREE.CylinderGeometry(.045, .045, .02, 24), mtx(s * .06 + .50, .285, -2.18, PI / 2 - .08), 0x050505]); P.push([tube([[-.44, .30, -2.20], [-.44, .275, -2.29], [-.44, .325, -2.33], [-.44, .36, -2.28], [-.44, .33, -2.22]], .010, { seg: 20, rad: 6 }), null, 0xd8281a], [tube([[.44, .24, 2.20], [.44, .215, 2.31], [.44, .27, 2.34], [.44, .30, 2.27], [.44, .27, 2.2]], .010, { seg: 20, rad: 6 }), null, 0xd8281a]);
    const wing = new THREE.CylinderGeometry(.5, .5, 1.60, 28, 1).rotateZ(PI / 2); { const a = wing.attributes.position; for (let i = 0; i < a.count; i++) { const zz = a.getZ(i), yy = a.getY(i), x = a.getX(i); a.setXYZ(i, x, yy * .060 * (.5 + zz * .9) + .05 * (zz - .5) * (zz - .5) * .7, zz * .30); } wing.computeVertexNormals(); }
    P.push([wing, mtx(0, 1.225, -1.98, .16), K], [rbox(1.60, .035, .014, .004, 1), mtx(0, 1.268, -2.125, .1), 0xe23b1c]); for (const s of [-1, 1]) P.push([rbox(.012, .20, .36, .005, 2), mtx(s * .81, 1.20, -1.985), 0xe23b1c], [rbox(.014, .34, .13, .005, 2), mtx(s * .38, 1.075, -1.93, -.16), 0x9aa0a8]);
    for (const s of [-1, 1]) P.push([rbox(.19, .115, .085, .04, 3), mtx(s * .985, .895, .60, 0, s * .16), 0x142a55], [rbox(.10, .02, .03, .008, 2), mtx(s * .87, .855, .62, 0, 0, s * .25), K], [rbox(.165, .09, .004, .002, 1), mtx(s * .985, .895, .556, 0, s * .16), 0x39444e]); P.push([new THREE.CylinderGeometry(.0025, .004, .34, 6), mtx(0, 1.40, -.36, -.5), K], [tube([[.05, .868, 1.00], [.02, .93, .86], [-.28, 1.03, .66]], .006, { seg: 12, rad: 5 }), null, K]); for (const s of [-1, 1]) P.push([new THREE.CylinderGeometry(.017, .017, .012, 12), mtx(s * .40, .785, 1.86, .24), 0xc8ccd0]);
    mesh(merge(P), cf, 0, 0, 0, { parent: b });
    // 車の中
    const N = [], D = 0x17181b; N.push([rbox(1.50, .05, 2.3, .02, 1), mtx(0, .24, -.15), 0x0c0c0e], [rbox(1.36, .16, .34, .06, 3), mtx(0, .735, .80), 0x222429], [rbox(.16, .22, .9, .05, 2), mtx(0, .38, .15), D], [rbox(1.40, .50, .03, .01, 1), mtx(0, .52, -1.02), D]); for (const s of [-1, 1]) { const x = s * .36; N.push([rbox(.46, .12, .46, .05, 3), mtx(x, .36, -.05, -.1), 0xb0281a], [rbox(.44, .62, .11, .05, 3), mtx(x, .68, -.34, -.24), 0xb0281a], [rbox(.24, .18, .09, .04, 3), mtx(x, 1.03, -.44, -.24), 0xb0281a], [rbox(.07, .30, .40, .03, 2), mtx(x + .23, .46, -.1, -.1), 0x8c1f14], [rbox(.07, .30, .40, .03, 2), mtx(x - .23, .46, -.1, -.1), 0x8c1f14]); }
    const cg = 0xe8e9ea, CG = [], t = (p, r = .020) => CG.push([tube(p, r, { seg: 18, rad: 8 }), null, cg]); for (const s of [-1, 1]) { t([[s * .66, .28, -.46], [s * .62, .90, -.47], [s * .52, 1.155, -.46]]); t([[s * .52, 1.155, -.46], [s * .54, 1.165, .1], [s * .56, 1.13, .34], [s * .68, .80, .92], [s * .69, .32, 1.0]]); t([[s * .56, 1.10, -.46], [s * .60, .84, -1.0], [s * .56, .60, -1.4]]); t([[s * .69, .40, .85], [s * .69, .56, -.44]]); t([[s * .69, .60, .85], [s * .69, .38, -.44]]); } t([[-.52, 1.155, -.46], [.52, 1.155, -.46]]); t([[-.56, 1.13, .34], [.56, 1.13, .34]]); t([[-.60, .84, -.47], [.60, .84, -.47]]); t([[-.54, 1.13, -.46], [.58, .34, -.46]], .016);
    this.cage = mesh(merge(CG), vc({ roughness: .4 }), 0, 0, 0, { parent: b, cast: false });
    // 運転する人（右がわの席）
    const dx = -.36, sw = 0x1c3f86; N.push([rbox(.40, .50, .24, .11, 4), mtx(dx, .69, -.20, -.16), sw], [new THREE.SphereGeometry(.145, 28, 20), mtx(dx, 1.045, -.17, 0, 0, 0, 1, 1.06, 1.12), 0xf2f3f4], [new THREE.SphereGeometry(.149, 28, 10, .42, PI - .84, 1.16, .56), mtx(dx, 1.045, -.17, 0, 0, 0, 1, 1.06, 1.12), 0x07080a], [rbox(.05, .02, .31, .01, 2), mtx(dx, 1.19, -.17), 0xe23b1c]); for (const s of [-1, 1]) N.push([tube([[dx + s * .20, .84, -.16], [dx + s * .25, .68, .10], [dx + s * .15, .755, .36]], .048, { seg: 14, rad: 8 }), null, sw], [new THREE.SphereGeometry(.05, 12, 10), mtx(dx + s * .15, .765, .38), 0x18181a], [tube([[dx + s * .10, .44, -.05], [dx + s * .12, .58, .32], [dx + s * .11, .34, .74]], .068, { seg: 14, rad: 8 }), null, sw]); mesh(merge(N), vc({ roughness: .7 }), 0, 0, 0, { parent: b, cast: false });
    const hw = this.hw = new THREE.Group(); hw.position.set(dx, .775, .42); hw.rotation.x = -1.18; b.add(hw); mesh(merge([[new THREE.TorusGeometry(.165, .016, 10, 36), mtx(0, 0, 0, PI / 2), 0x111113], [rbox(.30, .012, .035, .005, 1), null, 0x9aa0a8], [rbox(.035, .012, .16, .005, 1), mtx(0, 0, -.08), 0x9aa0a8], [new THREE.CylinderGeometry(.035, .035, .02, 16), mtx(0, .006, 0), 0xe23b1c]]), vc(), 0, 0, 0, { parent: hw, cast: false });
    { const Q = [], a = new THREE.CylinderGeometry(.405, .405, .40, 26, 1, true).rotateZ(PI / 2), d = new THREE.CircleGeometry(.405, 26); for (const s of [-1, 1]) for (const z of [ZF, ZR]) Q.push([a, mtx(s * .63, RW + .02, z), 0x050506], [d, mtx(s * .44, RW + .02, z, 0, s * PI / 2), 0x050506]); mesh(merge(Q), new THREE.MeshStandardMaterial({ color: 0x050506, roughness: .95, side: THREE.DoubleSide }), 0, 0, 0, { parent: b, cast: false }); }
    // 車輪
    const wg = wheel(), wm = vc({ roughness: .42, metalness: .35 }); { onMat(wm, 'dwh', s => { s.vertexShader = 'varying vec3 vO;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;'); s.fragmentShader = 'varying vec3 vO;\n' + s.fragmentShader.replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nfloat tr=step(.246,length(vO.xz));roughnessFactor=mix(.26,.90,tr);').replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor=mix(.75,0.,tr);'); }); }
    const dm = vc({ roughness: .3, metalness: .85 }), dg = merge([[new THREE.CylinderGeometry(.165, .165, .026, 40), null, 0x8b8f95], [new THREE.CylinderGeometry(.085, .085, .034, 24), null, 0x2a2c30]]), cg2 = merge([[rbox(.10, .075, .17, .02, 2), mtx(-.125, .0, .06), 0xd8281a]]), blur = new THREE.MeshStandardMaterial({ color: 0xb98a3c, metalness: .7, roughness: .4, transparent: true, opacity: 0, depthWrite: false }); this.blur = blur;
    this.wh = [[TX, ZF], [-TX, ZF], [TX + .005, ZR], [-TX - .005, ZR]].map(([x, z], i) => { const h = new THREE.Group(), s = new THREE.Group(), q = new THREE.Group(); h.position.set(x, RW, z); r.add(h); h.add(s); s.rotation.z = (x > 0 ? -1 : 1) * (PI / 2 - (i < 2 ? .065 : .03)); s.add(q); mesh(wg, wm, 0, 0, 0, { parent: q }); mesh(dg, dm, 0, -.01, 0, { parent: s, cast: false }); mesh(cg2, vc({ roughness: .4 }), 0, 0, 0, { parent: s, cast: false }); const bl = mesh(new THREE.RingGeometry(.06, .215, 40).rotateX(-PI / 2), blur, 0, .062, 0, { parent: s, cast: false }); bl.renderOrder = 1; return { h, q, x, z, sg: x > 0 ? 1 : -1 }; });
    this.sF = this.sR = 0; this.st = 0; this.ro = this.pi = 0;
  }
  // steer=前輪の角度(左+) vF,vR=タイヤの回る速さ(m/s) ay=横の加速度(左+) ax=前後の加速度 brake 0〜1 lamp 0〜1
  update(dt, { steer = 0, vF = 0, vR = 0, ay = 0, ax = 0, brake = 0, lamp = 1, bump = 0 }) {
    const k = 1 - Math.exp(-dt * 16), k2 = 1 - Math.exp(-dt * 7); this.st += (steer - this.st) * k; this.sF += vF / RW * dt; this.sR += vR / RW * dt; this.ro += (clamp(ay * .0075, -.075, .075) - this.ro) * k2; this.pi += (clamp(-ax * .0055, -.04, .045) - this.pi) * k2;
    this.wh.forEach((w, i) => { w.h.rotation.y = i < 2 ? this.st : 0; w.q.rotation.y = -w.sg * (i < 2 ? this.sF : this.sR) * -1; }); this.body.rotation.set(this.pi, 0, this.ro); this.body.position.y = bump; this.hw.rotation.y = this.st * 4.2; const B = this.m.userData.B.value; B.x += (brake - B.x) * Math.min(1, dt * 22); B.y = lamp; this.blur.opacity = clamp((Math.abs(vR) - 6) / 24) * .5;
  }
}
