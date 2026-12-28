// 温泉街の3D（旅館の経営ゲーム）。中身は town3d-view.js（場所の形＝plan／建物＝bld・kit／橋や足湯や木＝set／絵＝tex／光と水＝gl／人・湯けむり・札＝fx。土台は湯樋と同じ toi3d-core.js）
// 使い方：
//   import { TownView } from './town3d.js'; const t = new TownView(el); t.ready.then(…); t.ok; t.onpick = id => {}  // 宿をさわると 'me' か、よその宿の id
//   t.set({ seed, snow, month, time:'asa'|'hiru'|'yu'|'yoru', view:'people'|'ota'|'seo'|'map'|'ai'|'kako', me:{ loc:'kawa'|'yama'|'umi'|'mizu'|'machi', name, pow, seo, map, ai, por, st }, rivals:[{ id, name, kind, d, ang, pow, seo, map, ai, ad, por, st }…14軒まで], others:0〜80, crowd:0〜1, kako:[100,…], year, order:{ seo:[id…], map, ai, ota } })
//   t.focus('all'|'me'|id); t.event(id,'seo'|'map'|'ad'|'open'|'close'|'steal'|'ai'); t.safe({ top, bottom, left, right, card:[l,t,r,b] }); t.start(); t.stop(); t.shot(w,h); t.stats(); t.dispose()
export { TownView, LOCS, KINDS, VIEWS, DEFAULTS } from './town3d-view.js';
