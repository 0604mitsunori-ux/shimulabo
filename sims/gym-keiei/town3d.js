// 街の3D（ジムの経営ゲーム）。夜明け前の青い街を、空から見る。主役は「通える輪」＝歩いて10分の輪と、自転車や車で15分の輪
// 使い方：const t = new TownView(el); t.ready.then(…); t.ok; t.onpick = id => {}   // さわると 'me' か、相手の id
//   t.set({ seed, snow, month, time:'asa'|'hiru'|'yu'|'yoru', view:'people'|'ring'|'map'|'seo'|'ai'|'kako', me:{ loc:'eki'|'juta'|'road'|'shote'|'soko', name, ang, d, pow, seo, map, ai, st }, rivals:[{ id, name, kind, d, ang, pow, seo, map, ai, ad, st }…12軒まで], others:0〜60, crowd:0〜1, light:{ reg, far, ghost }, kako:[…30年ぶん], year, order:{ seo:[id…], map:[…], ai:[…] } })
//   kind＝h24 conv big pers pila onna（女の人だけの30分ジム） kids kick（キックボクシング） city ex ＋ yoga swim。知らない種類は pers の形で出る。st＝open new closed。d＝メートル、ang＝向き（0＝右 π/2＝手前）
//   light＝輪の中にともす会員の灯り（通っている・足が遠のいた・幽霊。合計120まで）。year＝kako の何番目か（0＝いちばん昔）
//   order＝強い順の id の列。店でない行は null のまま入れると、札の番号が本当の順位になる。ai は、答えに名前の出る先頭の3軒だけ光る
//   t.focus('all'|'me'|id); t.event(id,'seo'|'map'|'ad'|'open'|'close'|'steal'|'ai'); t.safe({ top, bottom, left, right, boxes:[[左,上,右,下]…] }); t.start(); t.stop(); t.shot(w,h); t.stats(); t.dispose()
//   set・safe は、用意をしている間に、何度呼んでもよい（さいごの値になる）。3Dの用意ができるまで、暗い街と輪の絵を、すぐに出しておく
//   WebGLが使えない時・用意に失敗した時は t.ok=false（ready のあとに、もう一度見る。わけは t.stats().err）
export { TownView, LOCS, KINDS, VIEWS, DEFAULTS } from './town3d-view.js';
