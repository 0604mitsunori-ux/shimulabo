// 通りの名前を読む：街の名前・「何の場所か」の言葉・よび名に分けて、見つかりやすさを出す（計算と画面で同じ物を使う。ゲームの設定）
const TYPE = ['商店街', '商店会', '名店街', 'アーケード', '仲見世', '参道', '銀座', '市場', '横丁', '横町', '仲通り', '大通り', '通り', '小路', 'ストリート', 'ロード', 'モール', '街道'], NG = ['日本一', '世界一', '地域一番', '最安', '激安', '一番安い', 'No.1', 'no1', 'NO1', 'ナンバーワン', '公式', '市立', '国立', '県立', '官公', '公認', '政府'];
const len = s => [...s].length;
export const NMAX = 12;
/* mk＝{ short 街の短い名, name, pref } */
export function readName(name, mk) {
  const n = String(name || '').trim(), seg = [], t = mk?.short || '', ng = NG.filter(w => n.toLowerCase().includes(w.toLowerCase())); let r = n, place = '', type = '';
  const cut = (w, k) => { const i = r.indexOf(w); if (i < 0) return false; seg.push([w, k, i]); r = r.slice(0, i) + '\u0000'.repeat(w.length) + r.slice(i + w.length); return true; };
  for (const w of [t, (mk?.name || '').replace(/[市区町村]$/, '')]) if (!place && len(w) >= 2 && cut(w, 'p')) place = w;
  for (const w of TYPE) if (cut(w, 't') && !type) type = w; for (const w of r.split('\u0000').join(' ').trim().split(/\s+/)) if (w) seg.push([w, 'c', n.indexOf(w)]);
  seg.sort((a, b) => a[2] - b[2]); const core = seg.filter(s => s[1] === 'c').map(s => s[0]).join(''), L = len(n), hard = /[^\u3040-\u30ff\u4e00-\u9fffa-zA-Zａ-ｚＡ-Ｚ0-9０-９・ー々 　&＆!！]/.test(n), eng = /^[a-zA-Z0-9 &.-]+$/.test(n);
  const k = { map: (place ? 1.25 : 1) * (type ? 1.08 : .88), seo: (place ? 1.2 : 1) * (type === '銀座' && !place ? .9 : 1) * (type ? 1.02 : .92), ai: (place ? 1.15 : 1) * (type ? 1.12 : .9), kuti: (L <= 6 ? 1.1 : L <= 8 ? 1.04 : L > 10 ? .88 : 1) * (core ? 1.03 : .9) * (eng ? .86 : 1) };
  return { n, seg: seg.map(s => [s[0], s[1]]), place, type, core, L, ng, hard, eng, k, ok: L >= 2 && L <= NMAX && !ng.length && !hard };
}
let c0 = { n: '', t: '', v: null };
/* 見つけてもらう道ごとの、育つ早さ（1＝ふつう） */
export function nameK(S, id) { if (c0.n !== S.cfg.name || c0.t !== S.mk.short) c0 = { n: S.cfg.name, t: S.mk.short, v: readName(S.cfg.name, S.mk).k }; const v = c0.v; return id === 'meo' ? v.map : id === 'seo' || id === 'hp' ? v.seo : id === 'llmo' ? v.ai : v.kuti; }
/* 案。実在の名前とぶつかりにくい、やさしい言葉から */
const WORD = ['ひだまり', 'こもれび', 'ことり', 'たんぽぽ', 'ゆうやけ', 'やなぎ', 'どんぐり', 'ほたる', 'つばめ', 'てくてく', 'えんがわ', 'まねき', 'よりみち', 'はなうた', 'むぎわら', 'ゆびきり', 'かざぐるま', 'おはよう'];
export function ideas(mk, seed, cur = '', loc = 'juta') {
  const w = i => WORD[(seed + i * 7) % WORD.length], t = mk.short, T = { mon: ['参道', '仲見世'], eki: ['銀座', '横丁'], umi: ['通り', '市場'], mati: ['大通り', '名店街'], juta: ['銀座', '通り'] }[loc] || ['銀座', '通り'];
  return [...new Set([`${t}${w(0)}商店街`, `${w(1)}${T[0]}`, `${t}${w(2)}${T[1]}`, `${w(3)}通り商店街`, `${w(4)}${T[1]}`, `${t}${T[0]}`, `${w(5)}銀座`])].filter(x => len(x) <= NMAX && len(x) >= 3 && x !== cur).slice(0, 4);
}
export const autoName = (mk, seed, loc) => ideas(mk, seed, '', loc)[1] || 'ひだまり銀座';
