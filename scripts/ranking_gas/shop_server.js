// ── 店舗経営ゲーム「この店、あと3ヶ月でつぶれます。」の番付の受け口（シート「店舗経営」。最初の1軒がのったときに、自動でできる） ──
//   POST {a:'shop', v, shop, own, dev, ri, row, cfg, log, end, m, y, dry} → {ok, id, all:[順位, 軒数, のったか], mon, town, long, board}
//   GET  ?g=tenpo&p=board → {mon, L:{sm,sa,dm,da}, R}   ?g=tenpo&p=town → {T:{街コード:[店, 店主, 10年目の売上]}}
//   のせたくない店は、シートの「隠す」に 1 を入れる（最大で数分後に消える）
var TK_SHEET = '店舗経営', TK_HEAD = ['日時', '隠す', '店の名前', '店主', '街コード', '街', '結果', 'つづいた月', '10年目の売上', '通帳の残り', '残った借金', 'どんな店だったか', '内訳', '端末', '指紋', '版', '操作の記録'], TK_TOP = 40, TK_MAX = 20000;
// 実在の大きな店の名前は、番付には使えないようにする
var TK_REAL = ['一蘭', '一風堂', '天下一品', '幸楽苑', '日高屋', '来来亭', '丸源', '山岡家', '町田商店', '二郎', 'スガキヤ', 'すがきや', '餃子の王将', '大阪王将', 'リンガーハット', '麺屋武蔵', '中本', '味千', '金久右衛門', '魁力屋', 'ばんから', '8番らーめん', 'くるまやラーメン', 'どさん子', '花月嵐', '一点張', '吉村家', '家系総本山', '資さん', '丸亀製麺', '吉野家', 'すき家', '松屋', 'なか卯', 'ココイチ', 'マクドナルド', 'マック', 'モスバーガー', 'サイゼリヤ', 'ガスト', 'バーミヤン', 'スシロー', 'くら寿司', 'はま寿司', 'かっぱ寿司', '鳥貴族', '山頭火', '六角家', '壱角家', '武蔵家', '蒙古タンメン', '博多風龍', '桂花', '第一旭', '新福菜館', 'すみれ', '純連', '喜多方ラーメン坂内', '坂内', '神座', '河童ラーメン', '横綱ラーメン', 'ラーメン横綱', 'とみ田', '飯田商店', '日清', 'マルちゃん', 'サッポロ一番'];
function tkKeep_(c, k, j) { try { c.put(k, j, 60); } catch (e) {} }   // 控えは10万バイトまで。大きすぎるときは置かない
function tkSha_(s) { return Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, s, Utilities.Charset.UTF_8)); }
// ふつうの名前にもふくまれる短い名前（健二郎・小松屋・マックスなど）は、頭からその名前で始まるときだけ断る
var TK_SOFT = ['二郎', '中本', '松屋', 'マック', 'ガスト', '丸源', '坂内', '日清', '桂花', '神座', '純連', 'すみれ'];
function tkReal_(n, own) {
  const t = n.replace(/[\s・._\-~*]/g, ''), s = t.replace(/^(家系|中華|元祖|本家|麺や|麺屋|麺処|らーめん|ラーメン|拉麺|つけ麺|中華そば|油そば|まぜそば|蒙古タンメン)+/, '');
  return TK_REAL.some(w => TK_SOFT.indexOf(w) < 0 && t.indexOf(w) >= 0) || (s.indexOf('マックス') !== 0 && TK_SOFT.some(w => own ? t === w && w !== 'すみれ' : s.indexOf(w) === 0));
}
// たたんだ店の番付には、店の名前を出さない。店主の名前にも、店の名前のような字は使えない（実在の店が「つぶれた」と読まれないように）
function tkShopish_(n) { return /ラーメン|らーめん|らあめん|らぁめん|ラーメソ|拉麺|麺|食堂|飯店|商店|本舗|軒|蕎麦|うどん|寿司|鮨|カフェ|そば$/.test(n) || /^.{2,}(屋|亭|店|堂|庵|楼|房|家)$/.test(n); }
function tkSheet_(make) {
  const ss = SpreadsheetApp.getActiveSpreadsheet(); let s = ss.getSheetByName(TK_SHEET); if (s || !make) return s;
  s = ss.insertSheet(TK_SHEET, ss.getSheets().length); s.appendRow(TK_HEAD); s.setFrozenRows(1); s.getRange(1, 1, 1, TK_HEAD.length).setFontWeight('bold').setBackground('#f3e8d3');
  ['C:G', 'L:Q'].forEach(a => s.getRange(a).setNumberFormat('@')); s.getRange('A:A').setNumberFormat('yyyy/mm/dd hh:mm:ss'); s.getRange('I:K').setNumberFormat('#,##0'); s.getRange('L:Q').setWrapStrategy(SpreadsheetApp.WrapStrategy.CLIP);
  return s;
}
const tkMon_ = t => new Date(t + 324e5).toISOString().slice(0, 7);   // 日本の時刻の「年-月」
const tkS_ = v => String(v).replace(/^'/, '');   // 書くときに付けた「'」が残っていても、同じに読む
function tkRows_(s) {
  const n = s ? s.getLastRow() - 1 : 0; if (n < 1) return [];
  return s.getRange(2, 1, n, 15).getValues().filter(r => r[0] instanceof Date).map(r => ({ at: r[0].getTime(), hide: !!r[1], shop: tkS_(r[2]), own: tkS_(r[3]), code: ('0' + tkS_(r[4])).slice(-5), place: tkS_(r[5]), end: tkS_(r[6]) === '10年', m: Number(r[7]), ys: Number(r[8]), cash: Number(r[9]), debt: Number(r[10]), w: tkS_(r[12]), dev: tkS_(r[13]), id: tkS_(r[14]).slice(0, 8), fp: tkS_(r[14]) }));
}
// 1台の端末からは、いちばん良い1軒だけ（ひとりで番付をうめないように）
function tkList_(rows, end, mon) {
  const v = end ? 'ys' : 'debt', seen = {}; return rows.filter(r => !r.hide && r.end === end && (!mon || tkMon_(r.at) === mon)).sort((a, b) => b[v] - a[v] || a.at - b.at).filter(r => !r.dev || (!seen[r.dev] && (seen[r.dev] = 1)));
}
function tkView_(rows, now) {
  const mon = tkMon_(now), R = {}, L = {}, w = r => { try { return JSON.parse(r.w); } catch (e) { return null; } };
  [['sm', true, mon], ['sa', true, ''], ['dm', false, mon], ['da', false, '']].forEach(([k, end, m]) => { const a = tkList_(rows, end, m); L[k] = [a.length, a.slice(0, TK_TOP).map(r => { R[r.id] = [r.end ? r.shop : '', r.own, r.code, r.place, r.m, r.ys, r.cash, r.debt, w(r), new Date(r.at + 324e5).toISOString().slice(0, 10)]; return r.id; })]; });
  return { at: now, mon: mon, L: L, R: R, n: rows.filter(r => !r.hide).length };
}
function tkTown_(rows, now) { const T = {}; rows.filter(r => !r.hide && r.end).sort((a, b) => b.ys - a.ys || a.at - b.at).forEach(r => { if (T[r.code]) T[r.code][3]++; else T[r.code] = [r.shop, r.own, r.ys, 1]; }); return { at: now, T: T }; }
function tkPlace_(rows, me) {
  const v = me.end ? 'ys' : 'debt', f = mon => { const a = tkList_(rows, me.end, mon), i = a.findIndex(r => r.fp === me.fp); return i >= 0 ? [i + 1, a.length, 1] : [a.filter(r => r[v] > me[v]).length + 1, a.length, 0]; };
  const c = rows.filter(r => !r.hide && r.end === me.end), t = c.filter(r => r.code === me.code);
  return { all: f(''), mon: f(tkMon_(me.at)), town: [t.filter(r => r[v] > me[v]).length + 1, t.length], long: me.end ? null : [c.filter(r => r.m > me.m).length + 1, c.length] };
}
// 店の名前は14文字まで（Code.gs の name_ は10文字まで）。きまりは同じ：10文字ずつずらして、全部が通るかを見る
const tkUrl_ = n => /\d{6,}/.test(n) || /\d+[-ー]\d+/.test(n) || /https?:|www\.|\.(com|jp|net|org|io|co)\b|@/i.test(n);
function tkName_(v) {
  const n = String(v == null ? '' : v).slice(0, 60).normalize('NFKC').replace(/[\u0000-\u001f\u200b-\u200f\u202a-\u202e<>"'`\\]/g, '').replace(/\s+/g, ' ').trim(), a = Array.from(n);
  if (!a.length || a.length > 14) return null; if (a.length <= 10) return name_(n);
  const low = n.toLowerCase().replace(/[\s・._\-ー~*]/g, ''); if (tkUrl_(n)) return null;
  return NG1.indexOf(low) >= 0 || NG.some(w => low.indexOf(w) >= 0) ? null : n;
}
function shopPost_(b) {
  const c = CacheService.getScriptCache(), now = Date.now(), mk = 'tk:n' + Math.floor(now / 60000), cnt = Number(c.get(mk) || 0); if (cnt >= 40) return { ok: false, e: 'いま混みあっています。少し待ってから、もう一度押してください' }; c.put(mk, String(cnt + 1), 120);
  if (b.v !== TK1.ver) return { ok: false, k: 'ver', e: 'ゲームが新しくなっています。ページを読みこみ直してから、もう一度押してください' };
  const end = !!b.end, shop = tkName_(b.shop), own = b.own ? name_(b.own) : '';
  if (end && (!shop || tkReal_(shop))) return { ok: false, k: 'shop', e: 'その店の名前は、番付には使えません。べつの名前にしてください' };
  if (own === null || (own && (tkReal_(own, 1) || (!end && tkShopish_(own))))) return { ok: false, k: 'own', e: end || own === null || tkReal_(own, 1) ? 'その店主の名前は、番付には使えません。べつの名前にしてください' : '店主の名前に、店の名前のような字は使えません' };
  const r = b.row, i = b.ri, bad = d => ({ ok: false, k: 'log', d: d, e: 'この店の記録は、番付にのせられませんでした' });
  if (!Array.isArray(r) || !Number.isInteger(i) || i < 0 || i * 10 >= TK1_CITY.length || tkSha_(JSON.stringify(r)).slice(0, 10) !== TK1_CITY.substr(i * 10, 10)) return bad('city');
  const pf = TK1_PREF[Number(String(r[0]).slice(0, 2)) - 1], keep = JSON.stringify([b.cfg, b.log]), R = TK1.judge(b.cfg, r, pf, b.log); if (R.e) return bad(R.e + (R.a ? ':' + R.a : ''));
  if (R.end !== end || R.m !== b.m || !(Math.abs((end ? R.ys : R.debt) - Number(b.y)) <= 2 + (end ? R.ys : R.debt) * 1e-4)) return bad('num');
  const fp = tkSha_(r[0] + keep).slice(0, 16), dev = b.dev ? tkSha_(String(b.dev).slice(0, 40) + prop_('SECRET')).slice(0, 10) : '', place = pf[0] + ' ' + String(r[1]).replace(/^(.+?)市(.+区)$/, '$1$2');
  const me = { at: now, hide: false, shop: shop || '', own: own, code: String(r[0]), place: place, end: end, m: R.m, ys: end ? R.ys : 0, cash: R.cash, debt: end ? 0 : R.debt, w: JSON.stringify(R.w), dev: dev, id: fp.slice(0, 8), fp: fp };
  const lock = LockService.getScriptLock(); if (!lock.tryLock(12000)) return { ok: false, e: 'いま混みあっています。少し待ってから、もう一度押してください' };
  try {
    const s = tkSheet_(!b.dry), rows = tkRows_(s), old = rows.find(x => x.fp === fp); let mine = old || me;
    if (old && old.hide) return bad('hide'); if (!old && rows.length >= TK_MAX) return { ok: false, e: '番付がいっぱいです' };
    if (!old) {
      rows.push(me);
      if (!b.dry) { const z = Utilities.base64Encode(Utilities.gzip(Utilities.newBlob(keep)).getBytes()); s.appendRow([new Date(now), '', cell_(me.shop), cell_(me.own), cell_(me.code), cell_(place), cell_(end ? '10年' : '閉店'), me.m, me.ys, me.cash, me.debt, cell_(R.how), cell_(me.w), cell_(dev), cell_(fp), cell_(TK1.ver), cell_(z.length < 49000 ? z : '')]); }
    }
    const V = tkView_(rows, now), o = Object.assign({ ok: true, id: mine.id, dup: !!old, ys: mine.ys, debt: mine.debt }, tkPlace_(rows, mine), { board: V });
    if (!b.dry && !old) { tkKeep_(c, 'tk:b', JSON.stringify(V)); c.remove('tk:t'); }
    return o;
  } finally { lock.releaseLock(); }
}
function shopGet_(p) {
  const c = CacheService.getScriptCache(), t = p === 'town', k = t ? 'tk:t' : 'tk:b'; let j = c.get(k);
  if (!j) { const rows = tkRows_(tkSheet_(false)); j = JSON.stringify(t ? tkTown_(rows, Date.now()) : tkView_(rows, Date.now())); tkKeep_(c, k, j); }
  return ContentService.createTextOutput(j).setMimeType(ContentService.MimeType.JSON);
}
