/**
 * @OnlyCurrentDoc
 * ↑ このスプレッドシートだけを触れる許可で動かす（ほかのファイルは見られない）
 */
/* =========================================================
   シミュラボ「流星便」ランキング（Google Apps Script・ウェブアプリ）
   - 置き場所：新しいスプレッドシート「シミュラボ ランキング」の 拡張機能 → Apps Script
   - 初回だけエディタで setup() を実行（シートと、署名用の秘密の文字を作る）
   - デプロイ：ウェブアプリ／実行ユーザー=自分／アクセス=全員
   - できたURLを sims/ryuseibin-shooting/rank.js の ENDPOINT に入れると、みんなのランキングに切り替わる

   ■ サイトから
     POST {a:'start'}                                  → {t}（出発の印。サーバーの時刻に署名したもの）
     POST {a:'score', t, name, score, mode, stage, from, sec, rec} → {ok, rank, at}
     GET  ?p=day|month|all                             → {rows:[{name,score,mode,stage,at}]}
   ■ 消したい記録は、シートの「隠す」に 1 を入れる（最大1分で消える）
   ■ 集めるのは、名前（あだ名）・点・難しさ・ステージ・記録だけ。メールや端末の情報は集めない
   ========================================================= */
const SHEET = 'ランキング', HEAD = ['日時', '名前', '点', '難しさ', 'ステージ', '遊んだ秒数', '記録', '隠す'], TZ = 'Asia/Tokyo';
const MODES = { easy: 1, normal: 1, hard: 1 }, TOP = 50, MAX_ROWS = 20000;
// 短くて、ふつうの名前にもふくまれる言葉（カスミ・ピエロ・サーカスなど）は、それだけのときに断る
const NG1 = ['カス', 'クズ', 'くず', 'ブス', 'ぶす', 'デブ', 'エロ', 'えろ', 'ナチ'];
const NG = ['死ね', 'しね', '殺す', 'ころす', 'バカ', 'ばか', '馬鹿', 'アホ', 'あほ', 'きもい', 'キモい', 'うんこ', 'ウンコ', 'うんち', 'ちんこ', 'チンコ', 'ちんちん', 'ちんぽ', 'まんこ', 'マンコ', 'おっぱい', 'セックス', 'せっくす', 'レイプ', 'ガイジ', 'がいじ', 'キチガイ', 'きちがい', '障害者', 'チョン', 'ヒトラー', '自殺', '爆破', 'fuck', 'shit', 'sex', 'penis', 'pussy', 'nigg', 'bitch', 'porn'];

function setup() {
  const p = PropertiesService.getScriptProperties(), ss = SpreadsheetApp.getActiveSpreadsheet();
  if (!p.getProperty('SECRET')) p.setProperty('SECRET', Utilities.getUuid() + Utilities.getUuid());
  let s = ss.getSheetByName(SHEET);
  if (!s) { s = ss.insertSheet(SHEET); s.appendRow(HEAD); s.setFrozenRows(1); s.getRange(1, 1, 1, HEAD.length).setFontWeight('bold').setBackground('#e0f2f1'); s.getRange('B:B').setNumberFormat('@'); s.getRange('G:G').setNumberFormat('@'); s.getRange('A:A').setNumberFormat('yyyy/mm/dd hh:mm:ss'); }
}
const prop_ = k => PropertiesService.getScriptProperties().getProperty(k);
const sheet_ = () => SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET);
const out_ = o => ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
const int_ = (v, lo, hi) => { const n = Math.floor(Number(v)); return isFinite(n) && n >= lo && n <= hi ? n : null; };
const sign_ = s => Utilities.base64EncodeWebSafe(Utilities.computeHmacSha256Signature(s, prop_('SECRET'))).slice(0, 32);

function name_(v) {
  const n = String(v == null ? '' : v).slice(0, 60).normalize('NFKC').replace(/[\u0000-\u001f\u200b-\u200f\u202a-\u202e<>"'`\\]/g, '').replace(/\s+/g, ' ').trim(), a = Array.from(n);
  if (!a.length || a.length > 10) return null;
  // 電話番号・番地・サイトの住所は断る（「2026」や笑いの「www」は通す）
  if (/\d{6,}/.test(n) || /\d+[-ー]\d+/.test(n) || /https?:|www\.|\.(com|jp|net|org|io|co)\b|@/i.test(n)) return null;
  const low = n.toLowerCase().replace(/[\s・._\-ー~*]/g, '');
  return NG1.indexOf(low) >= 0 || NG.some(w => low.indexOf(w) >= 0) ? null : n;
}
// 数式・日付（1/2 など）・数に化けないように、いつも文字として書く（読むときは先頭の ' は付いてこない）
const cell_ = s => "'" + s;

function doPost(e) {
  let b; try { b = JSON.parse(e.postData.contents); } catch (x) { return out_({ ok: false, e: '形がちがいます' }); }
  if (b.a === 'start') { const s = Date.now() + '.' + Utilities.getUuid().slice(0, 8); return out_({ t: s + '.' + sign_(s) }); }
  if (b.a === 'score') return out_(score_(b));
  if (b.a === 'shop') return out_(shopPost_(b));   // 店舗経営ゲームの番付（ShopEngine.gs）
  return out_({ ok: false, e: '形がちがいます' });
}

function score_(b) {
  const nm = name_(b.name), score = int_(b.score, 1, 99999999), stage = int_(b.stage, 1, 999), sec = int_(b.sec, 1, 36000);
  if (!nm) return { ok: false, e: 'そのなまえは使えません' };
  if (score === null || stage === null || sec === null || !MODES[b.mode]) return { ok: false, e: '点の形がちがいます' };
  // 出発の印：署名・古さ・1回きり・遊んだ時間を確かめる
  const m = String(b.t || '').split('.'); if (m.length !== 3 || sign_(m[0] + '.' + m[1]) !== m[2]) return { ok: false, e: '出発の印がありません' };
  const real = (Date.now() - Number(m[0])) / 1000; if (!(real > 0) || real > 6 * 3600) return { ok: false, e: '時間がたちすぎました' };
  if (sec > real + 5) return { ok: false, e: '遊んだ時間が合いません' };
  // 点の上限のめやす（1秒あたり）。ボットの全ステージ通しの記録をもとに、大きく余裕をとって決めた
  if (score > 60000 + sec * 4000) return { ok: false, e: '点が高すぎます' };
  // 途中のステージから再開したときは、そこからの数で見る
  const from = Math.min(int_(b.from, 1, 999) || 1, stage);
  if ((stage - from) * 40 > sec) return { ok: false, e: '遊んだ時間が合いません' };
  const lock = LockService.getScriptLock(); if (!lock.tryLock(8000)) return { ok: false, e: '混みあっています' };
  try {
    const c = CacheService.getScriptCache(), k = 'u:' + m[1]; if (c.get(k)) return { ok: false, e: 'この記録は、もうのっています' }; c.put(k, '1', 21600);
    const s = sheet_(), now = new Date(), rec = JSON.stringify(b.rec || {}).slice(0, 200);
    if (s.getLastRow() > MAX_ROWS) return { ok: false, e: 'いっぱいです' };
    s.appendRow([now, cell_(nm), score, b.mode, stage, sec, cell_(rec), '']);
    ['day', 'month', 'all'].forEach(p => c.remove('b:' + p));
    const v = rows_('all'); let r = 1; for (const x of v) if (x.score > score) r++;
    return { ok: true, rank: r, at: now.getTime() };
  } finally { lock.releaseLock(); }
}

function rows_(p) {
  const s = sheet_(), n = s.getLastRow() - 1; if (n < 1) return [];
  const f = p === 'day' ? 'yyyy-MM-dd' : 'yyyy-MM', now = Utilities.formatDate(new Date(), TZ, f);
  return s.getRange(2, 1, n, 8).getValues().filter(r => r[0] instanceof Date && r[1] !== '' && !r[7] && (p === 'all' || Utilities.formatDate(r[0], TZ, f) === now))
    .map(r => ({ name: String(r[1]), score: Number(r[2]), mode: String(r[3]), stage: Number(r[4]), at: r[0].getTime() })).sort((a, b) => b.score - a.score || a.at - b.at);
}

function doGet(e) {
  if (e && e.parameter && e.parameter.g === 'tenpo') return shopGet_(e.parameter.p);   // 店舗経営ゲームの番付（ShopEngine.gs）
  const p = ['day', 'month', 'all'].indexOf(e && e.parameter && e.parameter.p) >= 0 ? e.parameter.p : 'day', c = CacheService.getScriptCache(), k = 'b:' + p;
  let j = c.get(k); if (!j) { j = JSON.stringify({ rows: rows_(p).slice(0, TOP) }); c.put(k, j, 60); }
  return ContentService.createTextOutput(j).setMimeType(ContentService.MimeType.JSON);
}
