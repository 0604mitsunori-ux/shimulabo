// 「担任、はじめました。」の紹介で、1問ためせるようにする。答えると、その子の顔が変わる
(() => {
  const el = document.getElementById('gakkyuTop'); if (!el) return;
  const D = JSON.parse(el.querySelector('script[type="application/json"]').textContent), $ = s => el.querySelector(s), base = el.dataset.base, q = $('.gk-q'), ks = $('.gk-ks');
  let n = 0;
  const face = (k, f) => { const im = ks.querySelector('[data-k="' + k + '"]'); if (im) im.src = base + k + '_' + f + '.webp'; };
  const track = (a, i) => { try { gtag('event', 'gakkyu_top', { action: a, item: i }); } catch (e) {} };
  const show = () => {
    const d = D[n]; q.classList.remove('did'); ks.classList.remove('sel'); ks.querySelectorAll('img').forEach(i => i.classList.toggle('on', i.dataset.k === d.k)); face(d.k, d.f || 'n');
    $('.gk-q h3').textContent = d.t; $('.gk-s').textContent = d.s;
    const bs = [...el.querySelectorAll('.gk-c button')]; bs.forEach((b, i) => { b.textContent = d.c[i][0]; });
  };
  el.querySelectorAll('.gk-c button').forEach((b, i) => b.addEventListener('click', () => {
    const d = D[n], c = d.c[i]; face(d.k, c[3]); ks.classList.add('sel'); $('.gk-o').textContent = c[1];
    const e = $('.gk-e'); e.textContent = ''; c[2].split('|').forEach(x => { const t = document.createElement('i'); t.textContent = x; const up = x.includes('↑'), bad = x.startsWith('ギス') ? up : !up; if (bad) t.className = 'dn'; e.append(t); });
    q.classList.add('did'); track('answer', d.t + i);
  }));
  $('.gk-nx').addEventListener('click', () => { n = (n + 1) % D.length; show(); track('next', n); });
  el.querySelectorAll('a').forEach(a => a.addEventListener('click', () => track('go', a.className || 'link')));
})();
