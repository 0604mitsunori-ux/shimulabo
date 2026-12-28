// お膳の3D（2026-12-27 担当K）。入り口だけ。中身は zen3d-view.js（本体）／-food.js（料理と器の形）／-gl.js（材質・湯気・火）／-tex.js（模様・蒔絵・まわりの景色）。描く仕組み・光の焼きこみ・形の道具は choba3d-core.js／-bake.js／-geo.js を帳場と分けあう
//   import { ZenView } from './zen3d.js'; const z = new ZenView(el); await z.ready;
//   z.set({ month:11, dishes:[{ k:'tesuryo', p:.13 }, …], left:.01 }); await z.serve(); await z.take('tesuryo'); await z.last();   // bare:true ＝ お膳だけ
//   k＝tesuryo 舟盛り／jinken ごはん・お椀・煮物／shokuzai 小鍋／konetsu 茶碗蒸しと固形燃料の火／shiki おしぼりと箸置き／shuzen 天ぷら／koukoku 前菜／zei 酢の物／hensai 牛の陶板焼き／sonota 水菓子（いちご・すいか・柿とぶどう・みかん）
//   left（もうけの割合）＝ .15以上 鯛の尾頭つき／.08以上 焼き魚／.03以上 小鉢／0以上 漬物ひときれ／マイナス 何も残らない（畳だけ）
//   z.focus('all'|k|'last'); z.safe({ top, bottom, left, right }); z.start(); z.stop(); z.shot(w, h); z.stats(); z.dispose(); z.onpick = k => {}
export { ZenView } from './zen3d-view.js';
