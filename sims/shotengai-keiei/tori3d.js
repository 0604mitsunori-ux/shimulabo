// 通りの3D「アーケードの中に立って見わたす絵」の入口
// 使い方：import { ToriView } from './tori3d.js'; const v = new ToriView(el); v.set({ … }); await v.ready;
//   v.focus('all'|'gate'|'tokei'|{lot:12}|{x:5}|'ue'|'roof'|'yoru'|'kage')  v.walk(0〜19)  v.pulse('coin'|'heart'|'bad'|'star'|'stamp'|'zawa'|'cat', lot)
//   await v.day({flow,ms,onHour})  await v.shime({from,plus,minus,to,ms,on})（街灯の本数でも、円でもよい）  await v.open(id,ms)  await v.close(id,ms)  await v.yane('none'|'fix'|'half1'|'half2',ms)  await v.off(ms)
//   見せ場の途中で set か つぎの見せ場 が来たら、いまの動きをすぐ終わらせて、つぎへ進む
export { ToriView } from './tori3d-view.js';
export { DEFAULTS, KINDS, NAMES } from './tori3d-def.js';
