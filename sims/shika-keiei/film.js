// 題名の映像：夕方の通りから、歯医者の中へ歩いて入る。はじめに絵を出し、用意ができたら動かす。
// 映像は、ゲームの医院と同じ形を、光を1本ずつ追いかけて描いたもの（_analysis/shika-game/kv）
import { fact } from './u2.js';
const DIR = new URL('./film/', import.meta.url).href, W = 'w1', num = k => +String(fact(k)?.big || 0).replace(/,/g, '');
// [何秒から, 何秒まで, 実データの札, みじかい言いかた, 数字（なければ札のまま）]
const CAP = [
  [.5, 3.5, 'kyuhaigyo', '1年のあいだに、閉めた歯医者', () => [num('tousan') + num('kyuhaigyo'), '軒']],
  [3.9, 6.1, 'kaigyo_hiyou', '場所を借りて開くのに、かかるお金', f => f.big === '7,500〜10,000' ? ['7,500万〜1億', '円'] : [f.big, f.unit]],
  [6.5, 9, 'kanja_hi', '1軒に、1日に来る患者さん（平均）'],
  [9.4, 11.8, 'kyujin', '新しい衛生士1人に、来る求人'],
  [12.2, 99, 'incho_toshi', '院長の年れい（平均）'],
];
const calm = () => matchMedia('(prefers-reduced-motion:reduce)').matches || navigator.connection?.saveData;
export class FilmView {
  constructor(el) {
    this.el = el; this.ok = true; this.k = ''; this.ci = -1; el.classList.add('fm');
    el.innerHTML = `<img alt="夕方の通りにある歯医者。となりは、もう閉まっている。" decoding="async"><video muted playsinline preload="none" tabindex="-1" aria-hidden="true"></video><button class="fcp" type="button" hidden></button><button class="ib fps" type="button">とめる</button>`;
    const q = s => el.querySelector(s); this.im = q('img'); this.v = q('video'); this.c = q('.fcp'); this.b = q('.fps'); this.v.muted = true;
    this.b.addEventListener('click', e => { e.stopPropagation(); this.hold = !this.v.paused; this.hold ? this.v.pause() : this.go(); this.lab(); });
    this.v.addEventListener('playing', () => { el.classList.add('pl'); this.lab(); }); this.v.addEventListener('pause', () => this.lab()); this.v.addEventListener('ended', () => this.again());
    this.v.addEventListener('timeupdate', () => this.cap(this.v.currentTime)); this.pick(); this.ready = this.im.decode?.().catch(() => {}) || Promise.resolve();
  }
  pick() { const r = this.el.clientWidth / Math.max(1, this.el.clientHeight), k = r > 1.28 ? 'pc' : 'sp'; if (k === this.k) return; this.k = k; this.im.src = `${DIR}${W}-${k}.webp`; }
  src() { const a = this.v.canPlayType('video/mp4; codecs="av01.0.05M.08"') === 'probably' && !/iPhone|iPad/.test(navigator.userAgent); return `${DIR}${W}-${this.k}${a ? '-av1' : ''}.mp4`; }
  lab() { this.b.textContent = this.v.paused ? '動かす' : 'とめる'; }
  go() { const u = this.src(); if (this.v.src !== u) this.v.src = u; this.v.play().catch(e => { if (e.name === 'NotSupportedError' && u.includes('-av1')) { this.v.src = u.replace('-av1', ''); this.v.play().catch(() => this.lab()); } else this.lab(); }); }
  start() { clearTimeout(this.un); if (this.on) return; this.on = 1; this.pick(); this.cap(1); if (calm() || this.hold) return this.lab(); this.st = setTimeout(() => this.on && this.go(), 250); }
  stop() { this.on = 0; clearTimeout(this.st); clearTimeout(this.ag); this.v.pause(); this.un = setTimeout(() => { this.el.classList.remove('pl'); this.v.removeAttribute('src'); this.v.load(); }, 1500); }
  // さいごまで見たら、はじめの絵にもどって、もう一度
  again() { this.ag = setTimeout(() => { this.el.classList.remove('pl'); this.ag = setTimeout(() => { if (!this.on || this.hold) return; this.v.currentTime = 0; this.v.play().catch(() => {}); }, 1100); }, 1600); }
  cap(t) {
    const i = CAP.findIndex(c => t >= c[0] && t < c[1]); if (i === this.ci) return; this.ci = i; if (i < 0) { this.c.classList.remove('on'); return; }
    const [, , k, l, g] = CAP[i], f = fact(k); if (!f) return; const [big, unit] = g ? g(f) : [f.big, f.unit], show = () => { this.c.hidden = false; this.c.dataset.a = 'src|' + k; this.c.innerHTML = `<span>${l}</span><b>${big}<i>${unit}</i></b><small>${f.org}　${f.y}</small>`; void this.c.offsetWidth; this.c.classList.add('on'); };
    if (this.c.classList.contains('on')) { this.c.classList.remove('on'); setTimeout(() => this.ci === i && show(), 380); } else show();
  }
  set() {} focus() {} safe() { this.pick(); }
}
