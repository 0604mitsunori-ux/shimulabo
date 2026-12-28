// ロッカーの壁の3D（ジムの経営ゲーム）。1つのとびら＝会員1人（per で2人・5人）。中身は rokka3d-view.js（本体）／-gl（光）／-set（形）／-tex（模様と字）／-core・-geo（道具）
// 使い方：const r = new RokkaView(el); r.ready.then(…); r.onpick = i => {}
//   r.set({ cells:[{no:'0107', st:'reg'|'far'|'ghost'|'free', d:0〜1}, …最大400], per:1, month:1, time:'asa'|'hiru'|'yu'|'yoru'|'shinya', name:'まちジム あさひ', pick:-1 })
//   await r.scan({ ms:2600, on:(k,n)=>{} })      k＝'reg'|'far'|'ghost'|'free'、n＝そこまでに数えた人数（とびらの数×per）
//   await r.move({ in:12, out:9, fade:6, back:2, ms:3200, cells:[…新しい名簿。なくてもよい] })   返り値＝動いたロッカーの番号 { in:[…], out:[…], fade:[…], back:[…] }
//   await r.knock([番号…], { back:[…], out:[…] })   番号＝配列の何番目か（'0107' のように、会員番号の文字でもよい）
//   await r.open(番号, { item:'shoes'|'note'|'towel'|'photo'|'medal'|'letter'|'kara' })   開いたまま。focus('all') か close() でしまる
//   r.focus('all'|番号|'ghost'); r.safe({ top, bottom, left, right, boxes:[[左,上,右,下]…] }); r.start(); r.stop(); r.shot(w,h); r.stats(); r.dispose()   数字は画面のpx
//   no が '' の空きロッカーは、札が白いまま。per が2以上の時、knock・open に会員番号の文字をわたすと、その人が入っているとびらが動く
//   knock は、名簿（cells）を新しくした直後に呼んでもよい（消えた人のとびらは、消える前の壁にもどして見せ、終わると新しい名簿になる）
//   set・safe は、用意をしている間に、何度呼んでもよい（さいごの値になる）。set を呼ぶと、3Dの用意ができるまで、電気を消した壁ととびらの列を、すぐに出しておく
//   WebGLが使えない時・用意に失敗した時は r.ok=false（ready のあとに、もう一度見る。わけは r.stats().err）。scan・move・knock・open は、数字だけ動かしてすぐ終わる
export { RokkaView, ITEMS, STS, DEFAULTS } from './rokka3d-view.js';
