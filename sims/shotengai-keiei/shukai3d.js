// 総会の3D（商店街の経営ゲーム）：商店街組合の会館の2階。40脚のパイプいすと、名前のある店主たち。手が、1本ずつ上がる
// 使い方：const s = new ShukaiView(el); s.ready.then(…); s.ok（WebGLが使えない時は false）; s.onpick = id => {}   // さわった席の id
//   s.set({ title:'第1号議案 解散について'（20字まで）, time:'yoru'|'yu'|'hiru'|'asa', month:6, seats:[{ id:12, k:'yao', who:{ sex:'f'|'m', age:70, hair:0〜7, wear:0〜9, face:0〜3, prop:'tsue'|'neko'|'yunomi'|null }, ok:1|0|-1, here:true|false（空いたいすの上に委任状）, me:false }…40まで], me:'na'|'ma'|'ka', boxed:false（true＝前の机に投票箱） })
//   await s.raise({ yes:[id…], late:[id…まわりを見て、半分上げて、それから上げる人], ms:5200, on:(id,n)=>{} })   返り値＝上がった手の数。手は、次の set({seats}) で顔ぶれが変わるか、s.lower() まで上がったまま
//   await s.isu(ms)（ギイ、と鳴って全員がふりむく）   await s.hakushu(ms)（まばら→全員。あなたは立って、おじぎ）   s.pulse('zawa'|'negoto'|'bell'|'yakan', id)
//   s.focus('all'|'mae'（前の長机とホワイトボード）|'mado'（窓とアーケードの屋根）|'isu'（いちばんうしろの、あなたの席）|{ id:12 })   s.safe({ top,right,bottom,left })（かくれる所のpx）   s.start() s.stop() s.shot(w,h) s.stats() s.dispose()
export { ShukaiView, DEFAULTS } from './shukai3d-view.js';
