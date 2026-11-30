import { createRequire } from 'node:module'; const require = createRequire(import.meta.url); export const { chromium } = require('playwright');
export const URL = 'https://pje.cloud.tjpe.jus.br/1g/ConsultaPublica/listView.seam';
export const BASE = 'https://pje.cloud.tjpe.jus.br';
export async function abrir() {
  const b = await chromium.launch(); let ctx, p;
  const novo = async () => { if (ctx) await ctx.close().catch(() => {}); ctx = await b.newContext();
    await ctx.route(/;jsessionid=/i, (r) => r.continue({ url: r.request().url().replace(/;jsessionid=[^?#/]*/i, '') }));
    await ctx.route(/google-analytics|googletagmanager|www\.google\.com/, (r) => r.abort());
    p = await ctx.newPage(); return { ctx, p }; };
  await novo();
  return { b, get ctx() { return ctx; }, get p() { return p; }, novo };
}
export const digitar = async (p, sel, v) => { const f = p.locator(sel); await f.click(); await f.fill(''); await f.pressSequentially(v, { delay: 15 }); };
export async function buscarOAB(h, num, letra, de, ate) {
  const p = h.p;
  await p.goto(URL, { waitUntil: 'networkidle', timeout: 60000 });
  await p.waitForSelector('#fPP\\:searchProcessos', { timeout: 30000 });
  await digitar(p, '#fPP\\:Decoration\\:numeroOAB', num);
  if (letra) await digitar(p, '[name="fPP:Decoration:j_id224"]', letra);
  await p.selectOption('#fPP\\:Decoration\\:estadoComboOAB', { label: 'PE' });
  await digitar(p, '#fPP\\:dataAutuacaoDecoration\\:dataAutuacaoInicioInputDate', de.replace(/\D/g, ''));
  await digitar(p, '#fPP\\:dataAutuacaoDecoration\\:dataAutuacaoFimInputDate', ate.replace(/\D/g, ''));
  await p.keyboard.press('Escape').catch(() => {});
  await p.click('#fPP\\:searchProcessos');
  await p.waitForFunction(() => /\d+ resultados? encontrad|nenhum (processo|registro|resultado)|n[ãa]o (foram|foi) encontrad/i.test(document.body.innerText), null, { timeout: 90000 });
  await p.waitForTimeout(800);
  return await p.evaluate(() => {
    const re = /\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4}/; const t = document.body.innerText;
    const linhas = [...document.querySelectorAll('tr')].filter(tr => !tr.querySelector('table') && tr.querySelectorAll('td').length >= 2 && re.test(tr.innerText)).map(tr => {
      const td = [...tr.querySelectorAll('td')].map(c => c.innerText.replace(/\s+/g, ' ').trim());
      const on = (tr.innerHTML.match(/\/1g\/ConsultaPublica\/DetalheProcessoConsultaPublica\/listView\.seam\?ca=[0-9a-f]+/) || [''])[0];
      return { numero: tr.innerText.match(re)[0], texto: td[1] || '', ultima: td[td.length - 1], detalhe: on };
    });
    return { total: Number((t.match(/(\d+) resultados? encontrad/i) || [0, 0])[1]), cortada: /somente os \d+ primeiros/i.test(t), linhas };
  });
}
