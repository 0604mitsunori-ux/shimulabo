// 題名の映像：屋根のある商店街を、まっすぐ奥へ。進むほど年が進み、シャッターが1枚ずつ下りていく。さいごは、3時15分で止まった大時計の前。はじめに絵を出し、用意ができたら動かす
// 映像は、ゲームの商店街と同じ形を、光を1本ずつ追いかけて描いたもの
import { fact } from './u2.js';
export const FILM = 1;   // 0の時は、商店街の3Dを題名の絵に使う
const DIR = new URL('./film/', import.meta.url).href, W = 'w1';
// [何秒から, 何秒まで, 実データの札, みじかい言いかた]
export const CAP = [[.5, 3.5, 'kazu', '日本の、商店街'], [3.9, 6.4, 'kojin', '個人の、物を売る店（1982年→2021年）'], [6.8, 9.3, 'akiten', '商店街の、空き店舗の割合（平均）'], [9.7, 12.2, 'tsugi', 'つぐ人がいない、個人の店'], [12.6, 99, 'sumu', '閉まった店のうち、人が住んでいる店']];
const calm = () => matchMedia('(prefers-reduced-motion:reduce)').matches || navigator.connection?.saveData;
export class FilmView {
  constructor(el) {
    this.el = el; this.ok = true; this.k = ''; this.ci = -1; el.classList.add('fm');
    el.innerHTML = `<img alt="年末の大売り出しの夜の、屋根のある商店街。店はぜんぶ開いていて、人でいっぱい。" decoding="async"><video muted playsinline preload="none" tabindex="-1" aria-hidden="true"></video><button class="fcp" type="button" hidden></button><button class="ib fps" type="button">とめる</button>`;
    const q = s => el.querySelector(s); this.im = q('img'); this.v = q('video'); this.c = q('.fcp'); this.b = q('.fps'); this.v.muted = true;
    this.im.addEventListener('error', () => { this.im.hidden = true; }); this.im.addEventListener('load', () => { this.im.hidden = false; });
    this.b.addEventListener('click', e => { e.stopPropagation(); this.hold = !this.v.paused; this.hold ? this.v.pause() : this.go(); this.lab(); });
    this.v.addEventListener('playing', () => { el.classList.add('fpl'); this.lab(); }); this.v.addEventListener('pause', () => this.lab()); this.v.addEventListener('ended', () => this.again());
    this.v.addEventListener('timeupdate', () => this.cap(this.v.currentTime)); this.pick(); this.ready = this.im.decode?.().catch(() => {}) || Promise.resolve();
  }
  pick() { const k = innerWidth >= 900 ? 'pc' : 'sp'; if (k === this.k) return; this.k = k; this.im.src = calm() ? `${DIR}${W}-end.webp` : `${DIR}${W}-${k}.webp`; }
  src() { const a = this.v.canPlayType('video/mp4; codecs="av01.0.05M.08"') === 'probably' && !/iPhone|iPad/.test(navigator.userAgent); return `${DIR}${W}-${this.k}${a ? '-av1' : ''}.mp4`; }
  lab() { this.b.textContent = this.v.paused ? '動かす' : 'とめる'; }
  go() { const u = this.src(); if (this.v.src !== u) this.v.src = u; this.v.play().catch(e => { if (e.name === 'NotSupportedError' && u.includes('-av1')) { this.v.src = u.replace('-av1', ''); this.v.play().catch(() => this.lab()); } else this.lab(); }); }
  start() { clearTimeout(this.un); if (this.on) return; this.on = 1; this.fin = 0; this.b.hidden = false; this.pick(); this.cap(1); if (calm() || this.hold) return this.lab(); this.st = setTimeout(() => this.on && this.go(), 250); }
  stop() { this.on = 0; clearTimeout(this.st); clearTimeout(this.ag); this.v.pause(); this.un = setTimeout(() => { this.el.classList.remove('fpl'); this.v.removeAttribute('src'); this.v.load(); }, 1500); }
  /* つぎの画面を読みこんでいる間は、くり返さずに、さいごの場面で待つ */
  last() { this.fin = 1; this.b.hidden = true; }
  again() { this.ag = setTimeout(() => { if (this.fin) return; this.el.classList.remove('fpl'); this.cap(0); this.ag = setTimeout(() => { if (!this.on || this.hold) return; this.v.currentTime = 0; this.v.play().catch(() => {}); }, 1100); }, 1600); }
  cap(t) {
    const i = CAP.findIndex(c => t >= c[0] && t < c[1]); if (i === this.ci) return; this.ci = i; if (i < 0) { this.c.classList.remove('on'); return; }
    const [, , k, l] = CAP[i], f = fact(k); if (!f) return; const show = () => { this.c.hidden = false; this.c.dataset.a = 'src|' + k; this.c.innerHTML = `<span>${l}</span><b>${f.big}<i>${f.unit}</i></b><small>${f.org}　${f.y}</small>`; void this.c.offsetWidth; this.c.classList.add('on'); };
    if (this.c.classList.contains('on')) { this.c.classList.remove('on'); setTimeout(() => this.ci === i && show(), 380); } else show();
  }
  set() {} focus() {} safe() { this.pick(); }
}
