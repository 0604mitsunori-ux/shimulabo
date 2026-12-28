// 会員のページ：名簿（ロッカーの壁の人たち・1人の記録・電話する） ／ つづくしかけ（はじめの4週・声かけ・来た回数） ／ 会費とやめ方
import * as D from './data.js'; import * as G from './engine.js'; import { factCard } from './u2.js'; import { memBar, WHYN, whys } from './month.js'; import { ysB, P1 } from './pages.js';
import { esc, n0, yen, man, cl, last, dateOf, ymN, sec, h3, opt, stM, STN, noOf, pct, jn, INK, NAVY } from './u.js';
const mo1 = z => z <= 0 ? '今月、来た' : z === 1 ? '先月は、来ていない' : `${n0(z)}か月、来ていない`;
/* 名簿のならべ方：声をかければ、もどる見こみの高い人から */
const FIL = { all: ['全員', () => true], new: ['入って3か月まで', (e, S) => S.m - e.m0 < 3], reg: [STN.reg, e => G.isReg(e)], far: [STN.far, e => G.isFar(e)], ghost: [STN.ghost, e => G.isGhost(e)], pz: ['お休み中', e => !!e.pz] };
const rank = (S, e) => e.pz ? 1e6 : G.isGhost(e) ? e.z * 10 : G.isFar(e) ? 5 + e.h / 100 : S.m - e.m0 < 3 ? 3e4 + e.h : 5e4 + e.h * 10 - (S.m - e.m0);
const callable = (S, e) => !e.x && !e.pz && !(e.v >= 4 && !e.z) && e.cl !== S.m;
/* 1人の記録カード */
function card(S, e) {
  const K = D.KIND[e.s], [a, b] = G.wakeP(e.z), up = (.75 + .5 * S.own.mng) * (e.t || e.fr ? 1.3 : 1) * 1.25, back = cl(a * up, 0, .97), t = e.t === -1 ? 'あなた' : e.t ? S.staff.find(s => s.k === e.t)?.name : '', ok = callable(S, e), left = G.callsLeft(S), old = S.m - e.m0;
  return `<div class="mc op"><button class="x" data-a="me|${e.n}" aria-label="記録カードを、しまう">×</button><p class="no">No.<b>${noOf(e.n)}</b></p><dl class="kv"><div><dt>どんな人</dt><dd class="t">${K.n}</dd></div><div><dt>入ってから</dt><dd>${old < 1 ? '今月' : old >= 12 ? `${Math.floor(old / 12)}<i>年${old % 12 ? `${old % 12}か月` : ''}</i>` : `${old}<i>か月</i>`}</dd></div><div><dt>会費</dt><dd>${n0(e.y)}<i>円</i>${e.y0 ? `<small>前は${n0(e.y0)}円</small>` : ''}</dd></div><div><dt>さいごに来た</dt><dd class="t">${e.pz ? `${dateOf(e.pz)}まで、お休み` : mo1(e.z)}</dd></div><div><dt>知ったきっかけ</dt><dd class="t">${D.CHN[e.ch]?.n || '前の会社のころから'}</dd></div><div><dt>店に友だちが</dt><dd class="t">${e.fr ? 'いる' : 'いない'}${t ? `・担当は${esc(t.split(' ')[0])}${t === 'あなた' ? '' : 'さん'}` : ''}</dd></div></dl>${bar2('やる気', e.h)}${bar2('習慣', e.hb)}
${e.x ? `<p class="ld">3年前の春から、1度も来ていません。会費だけが、毎月とどいています。名簿の「緊急の時の電話」は、もう使われていません。</p>` : ok ? `<p class="ld">電話をすると、<b class="g">もどってくる 見こみ ${pct(back)}</b>／「あ、払ってた」とやめる <b class="r">${pct(b)}</b>／のこりは、出ません。</p><button class="go" data-a="call|${e.n}"${left ? '' : ' disabled'}>${left ? `電話する<small>今月は、あと${left}本</small>` : '今月は、もう5本かけた'}</button>${e.z > 6 ? '<p class="nt">長いあいだ来ていない人は、電話で気づいて、やめることが多くなります。会費はへります。でも、だまって取りつづけることも、なくなります。</p>' : ''}` : e.cl === S.m ? '<p class="nt">今月は、もう声をかけました。</p>' : e.pz ? '<p class="nt">お休みが終わったら、「おかえりなさい」のはがきが、とどきます。</p>' : '<p class="nt">よく来ている人です。電話のかわりに、会った時に「こんにちは」を。</p>'}</div>`;
}
const bar2 = (t, v) => `<span class="mt b2">${t}<b>${Math.round(v)}</b><i style="--w:${cl(v, 0, 100)}%"></i></span>`;
function meibo(S, U) {
  const c = S.cnt || G.count(S), f = FIL[U.st] ? U.st : 'all', L = S.mem.filter(e => FIL[f][1](e, S)).sort((a, b) => (U.me === b.n) - (U.me === a.n) || (b.x ? 1 : 0) - (a.x ? 1 : 0) || rank(S, a) - rank(S, b)), N = U.mm || 30, left = G.callsLeft(S), sg = c.n ? c.gyen / Math.max(1, c.yen) : 0;
  return sec('いまの会員', `${memBar(c)}<p class="lg">${['reg', 'far', 'ghost'].map(k => stM(k, `${STN[k]} ${n0(c[k])}人`)).join('')}${c.pz ? `<span>お休み中 ${n0(c.pz)}人</span>` : ''}</p><p class="gyen"><span>会費 ${man(c.yen)}のうち、来ていない人の分</span><b>${man(c.gyen)}</b><i style="--w:${sg * 100}%"></i></p><p class="nt">通っている人＝月に4回から。足が遠のいた人＝月に3回まで（先月だけ来なかった人も、ここ）。来ていない人＝2か月、1回も来ていない人。</p>${factCard('yurei')}`, '', '', `ぜんぶで${n0(c.n)}人`)
    + sec('1人ずつの記録', `<p class="ld">電話は、ひと月に${G.CALLS}本まで。<b>来なくなって、まだ日があさい人ほど</b>、もどってきます。</p><div class="fil">${Object.entries(FIL).map(([k, [t]]) => { const n = k === 'all' ? c.n : S.mem.filter(e => FIL[k][1](e, S)).length; return `<button data-a="stf|${k}" aria-pressed="${k === f}">${t}<b>${n0(n)}</b></button>`; }).join('')}</div><ul class="mb">${L.slice(0, N).map(e => U.me === e.n ? `<li class="op">${card(S, e)}</li>` : `<li class="s_${e.pz ? 'pz' : G.stOf(e)}"><button data-a="me|${e.n}"><i class="stm s_${e.pz ? 'pz' : G.stOf(e)}"><i></i></i><b>${noOf(e.n)}</b><span>${D.KIND[e.s].s}<small>${S.m - e.m0 < 1 ? '今月、入った' : `${ymN(S.m - e.m0)}め`}</small></span><em>${e.pz ? 'お休み中' : e.z ? mo1(e.z) : `先月 ${e.v}回`}</em><u style="--w:${cl(e.h, 2, 100)}%"></u></button>${callable(S, e) ? `<button class="tel" data-a="call|${e.n}"${left ? '' : ' disabled'} aria-label="No.${noOf(e.n)}の人に、電話する">電話</button>` : ''}</li>`).join('')}</ul>${L.length > N ? `<button class="sub" data-a="mm">のこりの${n0(L.length - N)}人も、見る</button>` : ''}<p class="nt">青い線は、やる気。会員は、1人ずつ計算しています。</p>`, '', 'meibo');
}

/* ── つづくしかけ ── */
/* 入った月ごとに、何人のこっているか（この12か月） */
function nokori(S) {
  const h = S.hist.slice(-12); if (h.length < 2) return ''; const by = {}; for (const e of S.mem) by[e.m0] = (by[e.m0] || 0) + 1; const R = h.map(x => ({ mo: x.mo, m: x.m, a: x.join, b: Math.min(x.join, by[x.m] || 0) })), hi = Math.max(1, ...R.map(r => r.a)), A = R.filter(r => S.m - r.m > 3), ja = A.reduce((a, r) => a + r.a, 0), jb = A.reduce((a, r) => a + r.b, 0);
  return `${h3('入った人は、いま何人のこっているか', 'この12か月')}<div class="nok">${R.map(r => `<div data-tip="${r.mo}月に入った${n0(r.a)}人のうち|いまも会員 ${n0(r.b)}人"><span><i style="--h:${r.a / hi * 100}%"></i><u style="--h:${r.b / hi * 100}%"></u></span><b>${n0(r.b)}<small>／${n0(r.a)}</small></b><small>${r.mo}月</small></div>`).join('')}</div><p class="lg"><span><i class="q o"></i>入った人</span><span><i class="q f"></i>いまも会員の人</span></p>${ja > 4 ? `<p class="ld">入って3か月をすぎた${n0(ja)}人のうち、いまも会員なのは<b>${n0(jb)}人（${pct(jb / ja)}）</b>です。</p>` : ''}`;
}
/* この1年に、はじめの4週がおわった人と、そのうち8回来た人 */
const w4s = S => { const h = S.hist.slice(-12), n = h.reduce((a, r) => a + r.w4[0], 0), k = h.reduce((a, r) => a + r.w4[1], 0); return n > 3 ? `この1年で4週がすぎた${n0(n)}人のうち、8回来たのは<b>${n0(k)}人（${pct(k / n)}）</b>。` : ''; };
/* 1か月に来た回数：この店と、調べの数字 */
const VB = [['0回', 0, 0, 27], ['1〜4回', 1, 4, 30], ['5〜8回', 5, 8, 18], ['9〜12回', 9, 12, 11], ['13回から', 13, 99, 14]];
function kaisu(S) {
  const L = S.mem.filter(e => !e.pz), n = Math.max(1, L.length), R = VB.map(([t, a, b, v]) => ({ t, o: L.filter(e => e.v >= a && e.v <= b).length / n * 100, v })), hi = Math.max(...R.map(r => Math.max(r.o, r.v)));
  return `${h3('先月、何回来たか', 'この店の会員と、調べの数字')}<div class="kai">${R.map(r => `<div><span>${r.t}</span><p class="me"><i style="--w:${r.o / hi * 100}%"></i><b>${r.o.toFixed(0)}%</b></p><p class="av"><i style="--w:${r.v / hi * 100}%"></i><b>${r.v}%</b></p></div>`).join('')}</div><p class="lg"><span><i class="q f"></i>この店</span><span><i class="q a"></i>調べ（外国のジムの会員の記録）</span></p>`;
}
const WHYC = { move: 0, busy: 0, rival: 1, notice: 2, fade: 2, crowd: 1 };
function wake(S) {
  const h = S.hist.slice(-12), L = whys(h), t = L.reduce((a, x) => a + x[1], 0); if (t < 3) return '';
  return `${h3('やめた人のわけ', `この${h.length}か月・${n0(t)}人`)}<ul class="why">${L.map(([k, v]) => `<li><span>${WHYN[k] || k}</span><i style="--w:${v / L[0][1] * 100}%"></i><b>${n0(v)}人</b></li>`).join('')}</ul>`;
}
function tsuzuku(S, U) {
  const l = last(S), nw = S.mem.filter(e => S.m - e.m0 < 2 && !e.x).length, sh = S.mem.filter(e => e.sh != null && S.m - e.sh < 2 && !e.pz).length, W = G.work(S);
  return sec('はじめの4週間', `<p class="ld">入って4週間のあいだに8回来た人は、つづきます。だから、はじめの4週は、いっしょに歩きます。${w4s(S)}${nw ? `いま、入って2か月までの人が、<b>${n0(nw)}人</b>います。` : ''}</p>${P1(S, 'ban', D.BAN, { m: x => `1人 ${x.hr}時間` })}${ysB(U, 'ban')}${factCard('hajime8')}`, '', 'ban', '入った人に、すること')
    + sec('声をかける', `<p class="ld">さいごに来てから、やめるまで、平均で2か月と少し。${sh ? `先月、来る回数が急にへった人が<b>${n0(sh)}人</b>います。` : '早く気づくほど、もどってきます。'}</p>${P1(S, 'koe', D.KOE)}${l && l.call ? `<p class="nt">先月は、${n0(l.call)}人に声をかけて、${l.wake ? `${n0(l.wake)}人が、もどってきました。` : 'もどった人は、いませんでした。'}${l.wquit ? `${n0(l.wquit)}人は、「払ってた」と気づいて、やめました。` : ''}</p>` : ''}${ysB(U, 'koe')}${factCard('koe')}`, '', 'koe')
    + sec('やめる前のお休み', opt([{ a: 'pol|pause|0', on: !S.pol.pause, t: '言わない', d: '「やめます」に、「はい」と答える。' }, { a: 'pol|pause|1', on: !!S.pol.pause, t: '「お休みも、できますよ」と伝える', d: '月に1,100円で、3か月まで。けがをした人、いそがしい人が、もどってくる。' }]) + factCard('yasumi'))
    + sec('入れる人数にきまりを作る', `<p class="ld">人をふやしすぎると、混んで、いい人から、いなくなります。${l ? `先月、いちばん混んだ時間は、気持ちよく使える人数の<b>${Math.round(Math.max(...l.cr) * 100)}％</b>でした。` : ''}</p>${opt([{ a: 'pol|teiin|0', on: !S.pol.teiin, t: '何人でも、入れる' }, ...[1, 1.15, 1.35].map(k => { const v = Math.round(Math.max(S.mem.length, 80) * k / 10) * 10; return { a: `pol|teiin|${v}`, on: S.pol.teiin === v, t: `${n0(v)}人まで`, d: k === 1 ? 'いまの人数で、止める。「空きが出たら、お電話します」。' : k < 1.2 ? 'もう少しだけ、ふやす。' : 'ゆっくり、ふやす。' }; }), ...(S.pol.teiin && ![1, 1.15, 1.35].some(k => Math.round(Math.max(S.mem.length, 80) * k / 10) * 10 === S.pol.teiin) ? [{ a: `pol|teiin|${S.pol.teiin}`, on: 1, t: `${n0(S.pol.teiin)}人まで`, d: 'いまの、きまり。' }] : [])])}${S.wait ? `<p class="ok2">空きを待っている人が、<b>${n0(S.wait)}人</b>います。</p>` : ''}`)
    + (l ? sec('つづいて、いますか', nokori(S) + kaisu(S) + wake(S) + factCard('kaisuu')) : '');
}

/* ── 会費とやめ方 ── */
/* まわりの店の会費と、くらべる線 */
function fees(S) {
  const f = S.pol.fee, fp = G.fairP(S), R = S.rv.filter(r => r.st === 'open' && r.fee > 0 && r.k !== 'city' && r.fee < 26000), V = [...R.map(r => r.fee), f, fp], lo = Math.min(...V) * .9, hi = Math.max(...V) * 1.05, X = v => (v - lo) / (hi - lo) * 100;
  return `<div class="fee"><div class="ax">${R.map(r => `<i data-tip="${esc(r.n)}|${n0(r.fee)}円" style="--x:${X(r.fee)}%"></i>`).join('')}<em style="--x:${X(fp)}%"><span>この中身なら<b>${n0(G.R100(fp))}円</b></span></em><u style="--x:${X(f)}%"><span>いま<b>${n0(f)}円</b></span></u></div><p class="lg"><span><i class="q dot"></i>まわりの店（さわると、名前が出ます）</span></p></div>`;
}
const tog = (S, k) => { const p = D.PLAN[k], on = !!S.pol[k], n = S.mem.filter(e => k === 'hiru' ? e.f && e.f < 1 : false).length; return { a: `pol|${k}|${on ? 0 : 1}`, on, t: p.n, d: p.d }; };
function kaihi(S, U) {
  const f = S.pol.fee, fp = G.fairP(S), r = f / fp, o = G.oldFee(S), l = last(S), ny = S.pol.nyu;
  return sec('月の会費', `<div class="feb"><span class="stp"><button data-a="pol|fee|${f - 200}" aria-label="200円、下げる">−</button><b>${n0(f)}<small>円</small></b><button data-a="pol|fee|${f + 200}" aria-label="200円、上げる">＋</button></span><p>${r > 1.12 ? '店の中身より、<b class="r">高い</b>会費です。入る人がへり、やめる人がふえます。' : r > 1.03 ? '中身より、少し高めです。' : r > .95 ? '中身に、<b class="g">合った</b>会費です。' : r > .85 ? '中身より、少し安めです。' : '中身より、<b class="r">安すぎる</b>会費です。混むのに、お金が残りません。'}</p></div>${fees(S)}<p class="nt">ここで決めるのは、これから入る人の会費です。「この中身なら」は、マシン・きれいさ・先生・口コミと、街の会費から計算した数字です。<b>通っている人が多い店ほど、高くても、納得してもらえます</b>（いま、10人のうち${n0(Math.round((S.cnt || G.count(S)).reg / Math.max(1, (S.cnt || G.count(S)).n) * 10))}人）。</p>${o.n ? `<div class="res"><p>いまの会員のうち<b>${n0(o.n)}人</b>は、前の会費のままです。そろえると、ひと月に<b class="${o.d < 0 ? 'r' : 'g'}">${o.d < 0 ? '−' : '＋'}${man(Math.abs(o.d))}</b>。</p><button class="go" data-a="feeall">いまの会員も、新しい会費にする</button><p class="nt">${o.d > 0 ? 'お知らせの手紙を出して、今月の分から変えます。その手紙で、「行っていなかった」と気づく人もいます。' : '安くするお知らせで、怒る人はいません。'}</p></div>` : ''}${ysB(U, 'fee', '会費を変えたら、どうなるか')}${factCard('neage')}${factCard('kaihi_heikin')}`, '', 'fee')
    + sec('入る時のお金', `<div class="feb"><span class="stp"><button data-a="pol|nyu|${ny - 1100}"${ny <= 0 ? ' disabled' : ''} aria-label="1,100円、下げる">−</button><b>${n0(ny)}<small>円</small></b><button data-a="pol|nyu|${ny + 1100}" aria-label="1,100円、上げる">＋</button></span><p>${S.pol.camp ? 'いまは「' + D.CAMP[S.pol.camp].n + '」をしています。' : 'そのまま、いただいています。'}<button class="lk" data-a="go|net|taiken">キャンペーンを、変える</button></p></div>`)
    + sec('やめ方', `<p class="ld">やめにくくすると、やめる人は、少しへります。そのかわり、怒ってやめる人と、星1つがふえて、<b>もどってくる人が、いなくなります</b>。</p>${P1(S, 'quit', D.QUIT)}${ysB(U, 'quit')}${factCard('yamekata')}`, '', 'quit')
    + sec('続ける約束', P1(S, 'lock', D.LOCK) + ysB(U, 'lock') + factCard('shibari'))
    + sec('会費の種類', opt(['hiru', 'u25', 'kazoku'].map(k => tog(S, k))) + `<p class="nt">押すと、作る・やめるが、切りかわります。</p>`);
}
export const pKaiin = (S, U) => { const s = U.sub.kaiin; return s === 'tsuzuku' ? tsuzuku(S, U) : s === 'kaihi' ? kaihi(S, U) : meibo(S, U); };
