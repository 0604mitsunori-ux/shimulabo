// シャッターの向こう（人形の家）の3D。★本番（2026-12-29 担当U）。関数の名前と値の形・返る時間は、このまま変えない
// 使い方：const u = new UchiView(el); u.ready.then(…); u.ok; u.onpick = part => {}   // 'shut'|'ita'|'cha'|'toilet'|'nimotsu'|'yane'|'who'
//   u.set({ k:'uo', nm:'魚富', st:'shut'|'open', bld:0〜4, old:0〜1, time:'hiru'|'yu'|'yoru', live:true, side:0|1, why:'ue'（または2つまでの列 ['ue','nimotsu']。先頭が主）, who:{ sex:'f'|'m', age:78, hair:0〜7, wear:0〜9, face:0〜3, prop:'neko'|'tsue'|'yunomi'|null }, me:'na'|'ma'|'ka', cut:0|1, fix:0〜1 })
//   await u.kotsu(ms=2600)   await u.hiraku(n=.1, ms=2600)   await u.kiru(ms=4200)   await u.naosu(kind, ms=5200)   await u.kaiten({ k, nm }, ms=6000)
//     kind＝'nimotsu' みんなで運び出す｜'iriguchi' 入口とトイレを分ける｜'yane' 屋根を直す｜'soji' そうじ｜'kaki' 契約の紙｜'butsudan' 仏だんを2階へ
//     naosu のあとは fix が1になったまま。kaiten のあとは st:'open'・新しい店のまま。つぎの set で変わる。set だけなら、動かさずにその場面になる
//   u.focus('all'|'shut'|'ita'|'cha'|'who'); u.safe({ top, bottom, left, right, boxes }); u.start(); u.stop(); u.shot(w,h); u.stats(); u.dispose()
//   ・用意の前に、つづけて何回よんでもよい（set はさいごの中身になる。await する関数は、用意ができてから動いて返る）
//   ・同じ店のまま cut だけ 0→1 に変えて set すると、自分でなめらかに家が開く
//   ・hiraku の n は、シャッターを上げる割合（.1＝20センチの場面）。.01〜.125 は、のぞく顔が見えるように28cmで描く
//   ・safe は { top, bottom, left, right, ue:.28 }（ue＝枠の上から、あけておく割合。題の札の分）でもよい
//   わけの一覧（17種）＝ WHYS。店の k の一覧＝ KS（知らない k は「雑貨」になる）
export { UchiView, WHYS, DEFAULTS, KS } from './uchi3d-view.js';
