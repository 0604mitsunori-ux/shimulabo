// まちの3D（商店街の経営ゲーム）：会館の机の上の、木のわくの箱庭。街のさいふ（コイン）が、家から出て、モール・スーパー・ドラッグ・ネットの配達・そして通りへ流れる
// 使い方：const m = new MachiView(el); m.ready.then(…); m.ok（false ならWebGLなし）; m.onpick = id => {}   // 'tori'（この商店街）か、相手の id
//   m.set({ seed:12, loc:'eki'|'mon'|'juta'|'mati'|'umi', month:4, time:'asa'|'hiru'|'yu'|'yoru', snow:false, view:'saifu'|'hito'|'map'|'seo'|'ai'|'mukashi', year:2027,
//     share:{ tori, mall, sup, drug, conbi, net }（合計1。1でなくても中でならす）, tori:{ name, open:0〜40, lamps:0〜20, roof:'old'|'fix'|'none'|'half1'|'half2', pow, map, seo, ai },
//     rivals:[{ id, name:'8字まで', kind:'mall'|'sup'|'drug'|'conbi'|'road'|'tonari', d:.3〜1, ang:0〜6.28, pow, map, seo, ai, st:'open'|'new'|'gone' }…12まで], order:null|[id…3つまで（'me'もあり）], old:.33 })
//     ＊同じ値を何度入れてもよい。変わった所だけ、0.5〜1秒でなめらかに変わる。用意が終わる前に入れた値も、あとで入る
//   await m.nagare({ ms:5200 })   // 1か月のさいふ。家からコインが出て、道を流れ、行き先ごとの山になる。数字（％）は多い順に出て、さいごに通り。見えない時・3Dなしでも同じ時間で返る
//   m.focus('all'|'tori'|id)   m.pulse('open'|'gone'|'in', id)（id は 'tori'・相手の id・通りの何番目か 0〜39）   m.safe({top,bottom,left,right,boxes})   m.start() m.stop() m.shot(w,h) m.stats() m.dispose()
//   view: saifu お金の川とコインの山（％）／hito 人の流れ（old＝通りへ来るお年寄りの割合）／map・seo・ai 順番の柱と「1位」／mukashi 昔の街（year で、相手の店が建った年・開いている店の数・％が変わる）
// 上28%には、街と札を置かない（題の札が重なるため）。中身は machi3d-view.js（設計図 -plan 建物 -bld 相手の店 -riv 動くもの -life 灯り -gl 字 -e 部品 -kit）。土台は hito3d-dai.js
export { MachiView, LOCS, KINDS, VIEWS, DEST, DEFAULTS } from './machi3d-view.js';
