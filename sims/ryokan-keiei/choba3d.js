// 帳場の3D（2026-12-27 担当K）。入り口だけ。中身は choba3d-view.js（本体）／-room.js（形と置き場所）／-gl.js（材質）／-tex.js（模様と字）／-bake.js（光の焼きこみ）／-core.js（描く仕組み）／-geo.js（形の道具）
//   import { ChobaView } from './choba3d.js'; const c = new ChobaView(el); await c.ready;
//   c.set({ rooms:15, tonight:{ ota:5, kai:1, dai:0, tel:1, hp:1, joren:1 }, shut:2, month:11, day:12, wx:'hare', snow:false, dark:0 }); await c.run({ nights:[…], ms:6500, onDay:i=>{} }); await c.book({ pages:[…] });
//   c.focus('kabe'|'cho'|'tel'|'all'); c.pulse('phone'|'bell'|'cancel'|'coin'|'bad'); // bad＝灯りがひと呼吸くらくなる。star・smile・arrive・good は bell と同じ
//    c.safe({ top, bottom, left, right }); c.start(); c.stop(); c.shot(w, h); c.stats(); c.dispose(); c.onpick = 部屋の番号 => {}
export { ChobaView } from './choba3d-view.js';
