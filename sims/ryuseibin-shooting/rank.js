// 流星便：ランキング。ENDPOINT が空のあいだは、この端末の中だけのランキングで動く
export const ENDPOINT = 'https://script.google.com/macros/s/AKfycbxg5snkJV7L1IQYQvzHdZT2EbcqYvpQh4NqsI4swyCFN_M3-XH-ttjnB_gX1x32azU/exec';
const KEY = 'ryuseibin:rank', NAME = 'ryuseibin:name', B = 'ryuseibin:best';
const get = (k, d) => { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } }, set = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { } };
export const online = () => !!ENDPOINT;
export const myName = () => get(NAME, ''), best = () => get(B, 0);
// 名前のチェック（サーバーでも同じことをもう一度する）
// 短くて、ふつうの名前にもふくまれる言葉（カスミ・ピエロ・サーカスなど）は、それだけのときに断る
const NG1 = ['カス', 'クズ', 'くず', 'ブス', 'ぶす', 'デブ', 'エロ', 'えろ', 'ナチ'];
const NG = ['死ね', 'しね', '殺す', 'ころす', 'バカ', 'ばか', '馬鹿', 'アホ', 'あほ', 'きもい', 'キモい', 'うんこ', 'ウンコ', 'うんち', 'ちんこ', 'チンコ', 'ちんちん', 'ちんぽ', 'まんこ', 'マンコ', 'おっぱい', 'セックス', 'せっくす', 'レイプ', 'ガイジ', 'がいじ', 'キチガイ', 'きちがい', '障害者', 'チョン', 'ヒトラー', '自殺', '爆破', 'fuck', 'shit', 'sex', 'penis', 'pussy', 'nigg', 'bitch', 'porn', 'http', 'www', '.com', '.jp', '@'];
export function checkName(v) {
  const n = String(v || '').normalize('NFKC').replace(/[\u0000-\u001f\u200b-\u200f\u202a-\u202e<>"'`\\]/g, '').replace(/\s+/g, ' ').trim(); const a = [...n];
  if (!a.length) return { e: 'なまえを入れてください（あだ名でOK）' }; if (a.length > 10) return { e: 'なまえは10文字までです' };
  if (/\d{4,}/.test(n) || /\d+[-ー]\d+/.test(n)) return { e: '電話番号のような数字は使えません' }; const low = n.toLowerCase().replace(/[\s・._\-ー~*]/g, ''); if (NG1.includes(low) || NG.some(w => low.includes(w.toLowerCase().replace(/[.]/g, '')) && w !== '.jp')) return { e: 'そのなまえは使えません。ほかのなまえにしてください' }; return { n };
}
const day = d => { const x = new Date(d + 9 * 3600e3); return x.toISOString().slice(0, 10); };
const local = p => { const n = Date.now(), t = day(n); return get(KEY, []).filter(x => p === 'all' || (p === 'day' ? day(x.at) === t : day(x.at).slice(0, 7) === t.slice(0, 7))).sort((a, b) => b.score - a.score); };
const post = o => fetch(ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(o) }).then(r => r.json());
const cache = {}; let token = null, from = 1;
// 遊びはじめに「出発の印」をもらう（点が速すぎないかをサーバーで確かめるため）
export function begin(stage = 1) { token = null; from = stage; if (ENDPOINT) post({ a: 'start' }).then(j => { token = j && j.t || null; }).catch(() => { }); }
export async function board(p, fresh) { // → {rows:[{name,score,mode,stage,at,me}], from:'online'|'local'}
  if (ENDPOINT) { try { const c = cache[p]; if (!fresh && c && Date.now() - c.t < 45e3) return c.v; const j = await fetch(ENDPOINT + '?p=' + p).then(r => r.json()); if (j && j.rows) { const v = { rows: j.rows, from: 'online' }; cache[p] = { t: Date.now(), v }; return v; } } catch (e) { } }
  return { rows: local(p).slice(0, 50), from: 'local' };
}
export async function submit(r) { // r={name,score,mode,stage,sec,rec}
  const c = checkName(r.name); if (c.e) return { e: c.e }; set(NAME, c.n); const row = { name: c.n, score: r.score, mode: r.mode, stage: r.stage, at: Date.now() }; const L = get(KEY, []); L.push(row); L.sort((a, b) => b.score - a.score); set(KEY, L.slice(0, 100)); if (r.score > best()) set(B, r.score);
  if (ENDPOINT) { try { const j = await post({ a: 'score', t: token, name: c.n, score: r.score, mode: r.mode, stage: r.stage, from, sec: Math.round(r.sec), rec: r.rec }); for (const k in cache) delete cache[k]; if (j && j.ok) return { rank: j.rank, at: j.at, name: c.n, from: 'online' }; return { local: 1, name: c.n, at: row.at, msg: j && j.e || '' }; } catch (e) { return { local: 1, name: c.n, at: row.at, msg: 'つながりませんでした' }; } }
  return { rank: local('all').findIndex(x => x.at === row.at) + 1, at: row.at, name: c.n, from: 'local' };
}
export function saveBest(s) { if (s > best()) { set(B, s); return true; } return false; }
