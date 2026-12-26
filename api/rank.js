/* ゲームの番付（全国らーめん番付）の控え。
   もとは Google Apps Script（scripts/ranking_gas/）。返事に3秒ほどかかるので、Vercel の近くの置き場に1分だけ置き、
   1分をすぎたら「前の控えをすぐ返す＋うしろで取り直す」。のせる（POST）のは、ページから Apps Script へ直接。
   GET /api/rank?p=board … 番付の表　／　GET /api/rank?p=town … 街ごとの1位 */
export const config = { runtime: 'edge' };
const GAS = 'https://script.google.com/macros/s/AKfycbxg5snkJV7L1IQYQvzHdZT2EbcqYvpQh4NqsI4swyCFN_M3-XH-ttjnB_gX1x32azU/exec';

export default async function handler(req) {
  const p = new URL(req.url).searchParams.get('p') === 'town' ? 'town' : 'board';
  try {
    const r = await fetch(`${GAS}?g=tenpo&p=${p}`, { signal: AbortSignal.timeout(20000) }), t = await r.text(), j = JSON.parse(t);
    if (!(p === 'town' ? j.T : j.L && j.R)) throw new Error('shape');   // 形がちがう返事は、置いておかない
    return new Response(t, { headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'public, max-age=0, s-maxage=60, stale-while-revalidate=86400' } });
  } catch (e) {
    return new Response('{"e":"番付を受け取れませんでした"}', { status: 502, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' } });
  }
}
