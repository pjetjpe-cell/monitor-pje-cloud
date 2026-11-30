import { abrir, BASE } from './lib.mjs'; import fs from 'node:fs';
const R = JSON.parse(fs.readFileSync('varredura.json', 'utf8'));
const todas = [...Object.values(R.busca).flatMap(b => b.linhas), ...Object.values(R.extra)];
const ARQ = 'docs.json'; let out; try { out = JSON.parse(fs.readFileSync(ARQ, 'utf8')); } catch { out = {}; }
const salvar = () => fs.writeFileSync(ARQ, JSON.stringify(out, null, 1));
const dorme = (ms) => new Promise(r => setTimeout(r, ms));
const h = await abrir();
for (const l of todas) {
  if (out[l.numero] || !l.detalhe) continue;
  let ok = false;
  for (let t = 0; t < 3 && !ok; t++) {
    const q = await h.ctx.newPage(); const docs = [];
    try {
      await q.goto(BASE + l.detalhe, { waitUntil: 'networkidle', timeout: 60000 });
      await q.waitForFunction(() => /Movimenta[çc][õo]es do Processo/i.test(document.body.innerText), null, { timeout: 45000 });
      const rotulos = await q.evaluate(() => { const t = document.body.innerText; const i = t.indexOf('Documentos juntados ao processo'); return [...t.slice(i).matchAll(/^(\d{2}\/\d{2}\/\d{4} \d{2}:\d{2}:\d{2}) - (.+?)\s*$/gm)].map(m => m[1] + ' - ' + m[2]); });
      const n = await q.locator('text=VISUALIZAR DOCUMENTOS').count();
      const vistos = new Set();
      for (let i = 0; i < n && docs.length < 6; i++) {
        const bt = q.locator('text=VISUALIZAR DOCUMENTOS').nth(i);
        const [pg] = await Promise.all([h.ctx.waitForEvent('page', { timeout: 15000 }).catch(() => null), bt.click({ timeout: 10000 }).catch(() => {})]);
        if (!pg) continue;
        await pg.waitForLoadState('domcontentloaded').catch(() => {}); await pg.waitForTimeout(2500);
        const id = (pg.url().match(/idProcessoDoc=(\d+)/) || [, pg.url()])[1];
        if (!vistos.has(id)) { vistos.add(id); const texto = await pg.evaluate(() => document.body.innerText).catch(() => ''); docs.push({ id, texto: texto.replace(/\n\s*\n+/g, '\n').trim() }); }
        await pg.close().catch(() => {}); await dorme(1500);
      }
      out[l.numero] = { rotulos, docs, lido_em: new Date().toISOString() }; salvar(); ok = true;
      console.error('OK', l.numero, rotulos.length, 'rótulos', docs.length, 'docs');
    } catch (e) { console.error('ERRO', l.numero, e.message.split('\n')[0]); await dorme(20000 * (t + 1)); }
    finally { await q.close().catch(() => {}); }
  }
  await dorme(6000);
}
console.error('FIM', Object.keys(out).length);
await h.b.close();
