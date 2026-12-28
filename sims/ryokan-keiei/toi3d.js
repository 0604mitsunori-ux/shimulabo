// 湯樋の3D（旅館の経営ゲーム）の入口。中身は toi3d-view.js（形＝toi3d-set.js、材質＝toi3d-gl.js、模様＝toi3d-tex.js、共通の下地＝toi3d-core.js・toi3d-geo.js）
// 使い方：const t = new ToiView(el); t.onpick = k => {…}; t.set({ ch:[{k:'ota',n:38,yen:1520000,fee:.13},…], tub:.42, drain:.5, month:11, snow:false, time:'yoru', pick:'ota' }); await t.ready; await t.event('open','hp'); t.focus('loss')
export { ToiView, DEFAULTS } from './toi3d-view.js';
