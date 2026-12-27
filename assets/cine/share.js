// 「𝕏 でシェア」「結果をコピー」の共通のしかけ。text() が文を返さない時は、ページの名前と説明を使う
export function share(text) {
  const say = () => { const t = text?.(); if (t) return t; const q = s => document.querySelector(s)?.content || ''; return `${q('meta[property="og:title"]') || document.title}\n${q('meta[property="og:description"]')}`.slice(0, 110); }, url = () => location.origin + location.pathname;
  document.getElementById('shareBtn')?.addEventListener('click', () => open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(say() + '\n') + '&url=' + encodeURIComponent(url()) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'));
  const b = document.getElementById('copyBtn'); b?.addEventListener('click', async () => { const o = b.textContent; try { await navigator.clipboard.writeText(say() + '\n' + url()); b.textContent = 'コピーしました'; } catch { b.textContent = 'コピーできませんでした'; } setTimeout(() => b.textContent = o, 1700); });
}
