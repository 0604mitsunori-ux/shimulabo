// ── 送られた記録を、同じ種・同じ街で計算し直す係 ──
// 画面のボタンやつまみでできない操作が1つでもあれば断る。点はここで出した数字だけを使う（送られた点は信じない）
const own_ = (o, k) => typeof k === 'string' && Object.prototype.hasOwnProperty.call(o, k), int_ = (n, a, b) => Number.isInteger(n) && n >= a && n <= b;
const okName = n => typeof n === 'string' && n.length >= 1 && n.length <= NMAX && n === n.trim();
function okCfg(c) {
  return !!c && int_(c.seed, 0, 1e9) && own_(D.LOCS, c.loc) && own_(D.SIZES, c.size) && (c.size !== 'x' || c.loc === 'road') && int_(c.level, 0, 3) && own_(D.MENUS, c.menu) && own_(D.WHO, c.who)
    && int_(c.loan, 0, D.WHO[c.who].loan) && c.loan % 5e5 === 0 && (c.price == null || (int_(c.price, 500, 1500) && c.price % 10 === 0)) && (c.nv == null || (c.nv === 1 && okName(c.name)));
}
function okAct(S, a) {
  const [t, x, y] = a, s = S.shop;
  if (t === 'pol') return x === 'price' ? int_(y, 400, 2000) && y % 10 === 0 : x === 'hours' ? own_(D.HOURS, y) : x === 'grade' ? own_(D.GRADES, y) : x === 'acct' || x === 'nocall' ? y === 0 || y === 1
    : x === 'hire' ? y === null || y === 'paper' || y === 'site' || y === 'agent' : x === 'od' ? int_(y, 0, 7) : x === 'week' ? int_(y, 1, 7) : x === 'offer' ? int_(y, minNow(S), 3000) : x === 'mk' ? !!S.cfg.nv && (y === '1' || y === null) : false;
  if (t === 'name') return !!S.cfg.nv && okName(x);
  if (t === 'words') return Array.isArray(x) && x.length <= 3 && x.every(k => own_(D.WORDS, k)) && new Set(x).size === x.length;
  if (t === 'ms') {
    if (!own_(D.MEAS, x) || !y || !int_(y.mode, 0, 3)) return false; const M = D.MEAS[x], cur = S.pol.ms[x];
    if (!y.mode) return true; if (M.plans) return y.mode === 1 && int_(y.plan, 0, M.plans.length - 1);
    if (y.mode === 1 && (M.noself || M.self == null)) return false; if (y.mode === 2 && !(M.staff && (S.staff.length || cur && cur.mode === 2))) return false;
    if (y.mode === 3) {   // 業者は「番号と時期」だけを受け取り、腕も値段もここで作り直す
      if (!M.pro && !M.ad || !Array.isArray(y.v)) return false; const [slot, ep] = y.v;
      if (cur && cur.mode === 3 && cur.v.slot === slot && cur.v.epoch === ep) y.v = cur.v; else if (slot === 't' && S.cfg.nv && trin(x)) y.v = trin(x); else if (int_(slot, 0, 2) && ep === Math.floor(S.m / 4)) y.v = vendor(S, x, slot, ep); else return false;
    } else delete y.v;
    return !M.ad || !y.budget || (int_(y.budget, M.min, 300000) && y.budget % 5000 === 0);
  }
  if (t === 'eq') return own_(D.EQUIP, x) && (x === 'sign1' ? s.sign < 1 : x === 'sign2' ? s.sign < 2 : x === 'renew' ? s.level < 3 : x === 'clean' || !s[x]);
  if (t === 'take') return S.cand.some(c => c.id === x);
  if (t === 'fire') return S.staff.some(c => c.id === x);
  if (t === 'raise') { const p = S.staff.find(c => c.id === x); return !!p && y === (p.type === 's' ? 10000 : 30); }
  if (t === 'loan') return (x === 'family' || x === 'kouko' || x === 'biz') && Number.isFinite(y) && y > 0;
  if (t === 'talk') return typeof x === 'string' && /^[a-z]{2,8}_(\d|call)_\d{1,2}$/.test(x);
  if (t === 'ask') { const e = S.ev.find(e => e.id === x); return !!e && !e.sel && !e.asked && !!EVENTS[x].ask; }
  if (t === 'ev') { const e = S.ev.find(e => e.id === x && !e.sel); return !!e && int_(y, 0, EVENTS[x].c(S, e).length - 1); }
  return false;
}
const LOCN = { ekimae: '駅前', shotengai: '商店街', jutaku: '住宅地', road: '大きな道ぞい', roji: '路地裏' }, MSN = { meo: '地図', review: '口コミ', seo: '検索', llmo: 'AI', sns: 'SNS', line: 'お店のLINE', stamp: 'スタンプカード', portal: 'グルメサイト', search: 'リスティング広告', meta: 'Instagram広告', lineads: 'LINE広告', gptads: 'ChatGPT広告', flyer: 'チラシ', press: '取材', dev: '味の研究' };
const yr_ = m => m >= 12 ? Math.floor(m / 12) + '年' + (m % 12 ? m % 12 + 'か月' : '') : m + 'か月';
// どんな店だったか。w は画面に出すための短い形、how はシートで読むための文
function howTo(S, c, use, staff) {
  const top = Object.keys(use).map(k => [k, use[k]]).sort((a, b) => b[1] - a[1]).filter(x => x[1] >= 6).slice(0, 4), man = Math.round(c.loan / 1e4), sick = S.flags.sick || 0;
  return { w: [c.loc, S.shop.seats, man, S.pol.price, S.lv.hp ? 1 : 0, top, staff, sick],
    how: `${LOCN[c.loc]}・${S.shop.seats}席・借りたお金${man.toLocaleString('ja-JP')}万円・1杯${S.pol.price}円／${(S.lv.hp ? ['ホームページ'] : []).concat(top.map(x => MSN[x[0]] + ' ' + yr_(x[1]))).join('、') || '集客なし'}／${staff ? `スタッフ 最大${staff}人` : 'ずっと1人'}・たおれた${sick}回` };
}
function judge(cfg, city, pref, log) {
  if (!okCfg(cfg) || !Array.isArray(log) || log.length > 6000) return { e: 'cfg' };
  const S = newGame({ seed: cfg.seed, code: city[0], loc: cfg.loc, size: cfg.size, level: cfg.level, menu: cfg.menu, who: cfg.who, loan: cfg.loan, price: cfg.price == null ? undefined : cfg.price, ...(cfg.nv ? { nv: 1, name: cfg.name } : { name: '' }) }, city, pref); if (S.cash < 0) return { e: 'cash' };
  let i = 0, staff = 0; const use = {};
  while (!S.over) {
    for (; i < log.length && Array.isArray(log[i]) && log[i][0] === S.m; i++) { const a = log[i][1]; if (!Array.isArray(a) || !okAct(S, a) || !act(S, a, true)) return { e: 'act', i, a: String(a && a[0]) }; }
    for (const k in S.pol.ms) if (S.pol.ms[k].mode) use[k] = (use[k] || 0) + 1; staff = Math.max(staff, S.staff.length); step(S);
  }
  if (i !== log.length) return { e: 'rest', i };
  const end = S.over.why === 'end';
  return { end, m: S.m, ys: Math.round(yearSales(S)), cash: Math.round(S.cash), debt: Math.round([S.loan].concat(S.loans).reduce((a, l) => a + Math.max(0, l.b), 0) - Math.min(0, S.cash)), ...howTo(S, cfg, use, staff) };
}
