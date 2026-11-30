import { abrir, buscarOAB, digitar, URL, BASE } from './lib.mjs'; import fs from 'node:fs';
const [,, de, ate] = process.argv;  // saída: varredura.json no diretório atual (dados de cliente: guardar só no Drive privado)
// Advogados: --adv "Nome=numeroOAB[letra],..."  (a letra da OAB NÃO deve ir no campo: com "D" a busca do Weiden dá timeout, sem ela funciona).
// Processos fora do período que devem entrar mesmo assim: --extra "Nome=0000000-00.2026.8.17.2730,..."
const arg = (k) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : ''; };
const ADV = arg('adv').split(',').filter(Boolean).map((x) => { const [n, o] = x.split('='); return [n.trim(), o.replace(/\D/g, ''), '']; });
const EXTRA = arg('extra').split(',').filter(Boolean).map((x) => { const [n, p] = x.split('='); return [n.trim(), p.trim()]; });
// --lista arquivo.json  =  [{adv, numero}, ...]: lê esses processos pelo número (sem busca por OAB); serve para ler a base inteira.
const LISTA = arg('lista') ? JSON.parse(fs.readFileSync(arg('lista'), 'utf8')) : [];
for (const x of LISTA) EXTRA.push([x.adv, x.numero, 'lista']);
if (!ADV.length && !LISTA.length) { console.error('uso: node varrer.mjs <de dd/mm/aaaa> <até dd/mm/aaaa> --adv "Nome=OAB,..." [--extra "Nome=numero,..."] | --lista arquivo.json'); process.exit(1); }
const ARQ = 'varredura.json';
let res; try { res = JSON.parse(fs.readFileSync(ARQ, 'utf8')); } catch { res = { busca: {}, detalhes: {}, extra: {}, erros: [] }; }
const salvar = () => fs.writeFileSync(ARQ, JSON.stringify(res, null, 1));
const dorme = (ms) => new Promise(r => setTimeout(r, ms));
const h = await abrir();
async function tentar(nome, f) { for (let t = 0; t < 3; t++) { try { return await f(); } catch (e) { console.error(nome, 'tentativa', t + 1, e.message.split('\n')[0]); await dorme(30000 * (t + 1)); await h.novo(); } } return null; }
async function buscarNumero(n) {
  const p = h.p; await p.goto(URL, { waitUntil: 'networkidle', timeout: 60000 });
  await p.waitForSelector('#fPP\\:searchProcessos', { timeout: 30000 });
  await digitar(p, '#fPP\\:numProcesso-inputNumeroProcessoDecoration\\:numProcesso-inputNumeroProcesso', n.replace(/\D/g, ''));
  await p.click('#fPP\\:searchProcessos');
  await p.waitForFunction(() => /\d+ resultados? encontrad|nenhum (processo|registro|resultado)|n[ãa]o (foram|foi) encontrad/i.test(document.body.innerText), null, { timeout: 90000 });
  await p.waitForTimeout(800);
  return await p.evaluate((n) => { const tr = [...document.querySelectorAll('tr')].find(tr => !tr.querySelector('table') && tr.innerText.includes(n)); if (!tr) return null; const td = [...tr.querySelectorAll('td')].map(c => c.innerText.replace(/\s+/g, ' ').trim()); return { numero: n, texto: td[1] || '', ultima: td[td.length - 1], detalhe: (tr.innerHTML.match(/\/1g\/ConsultaPublica\/DetalheProcessoConsultaPublica\/listView\.seam\?ca=[0-9a-f]+/) || [''])[0] }; }, n);
}
async function detalhe(l) {
  const q = await h.ctx.newPage();
  try {
    await q.goto(BASE + l.detalhe, { waitUntil: 'networkidle', timeout: 60000 });
    await q.waitForFunction(() => /Movimenta[çc][õo]es do Processo/i.test(document.body.innerText), null, { timeout: 45000 });
    const t = await q.evaluate(() => document.body.innerText);
    const g = (re) => (t.match(re) || [, ''])[1].trim();
    const pol = (nome) => { const m = t.match(new RegExp(nome + '\\n[\\s\\S]*?(?=\\n\\d+ resultados? encontrad)')); return m ? m[0] : ''; };
    const nomes = (bloco) => [...bloco.matchAll(/^\s*(.+?) - (?:CPF|CNPJ): [^\n]*\((AUTOR\(A\)|RÉU|REQUERENTE|REQUERIDO|EXEQUENTE|EXECUTADO|[A-ZÇÃÕ()\/ ]+)\)/gm)].map(m => m[1].trim()).filter(x => !/ - OAB/.test(x));
    const ativo = pol('Polo ativo'), passivo = pol('Polo Passivo');
    const mov = [...t.slice(t.indexOf('Movimentações do Processo')).matchAll(/^(\d{2}\/\d{2}\/\d{4} \d{2}:\d{2}:\d{2}) - (.+)$/gm)].map(m => ({ data: m[1], texto: m[2].trim() }));
    return { numero: l.numero, distribuicao: g(/Data da Distribui[çc][ãa]o\n([^\n]+)/), classe: g(/Classe Judicial\n([^\n]+)/), jurisdicao: g(/Jurisdi[çc][ãa]o\n([^\n]+)/), vara: g(/Órg[ãa]o Julgador\n([^\n]+)/), ativo: nomes(ativo), passivo: nomes(passivo), advogados: [...ativo.matchAll(/^\s*(.+?) - OAB ([A-Z]{2}\d+[A-Z]?)/gm)].map(m => `${m[1].trim()} (${m[2]})`), movimentos: mov, lido_em: new Date().toISOString() };
  } finally { await q.close().catch(() => {}); }
}
for (const [nome, num, letra] of ADV) {
  if (res.busca[nome]) continue;
  const r = await tentar('busca ' + nome, () => buscarOAB(h, num, letra, de, ate));
  if (!r) { res.erros.push('busca ' + nome); salvar(); continue; }
  res.busca[nome] = r; salvar(); console.error('BUSCA', nome, r.total, r.cortada ? 'CORTADA' : '', r.linhas.map(x => x.numero).join(' '));
  await dorme(8000);
}
const alvos = [];
for (const [nome, r] of Object.entries(res.busca)) for (const l of r.linhas) alvos.push({ adv: nome, ...l });
for (const [nome, n, origem] of EXTRA) { if (!res.extra[n]) { const l = await tentar('extra ' + n, () => buscarNumero(n)); if (l) { res.extra[n] = { adv: nome, origem, ...l }; salvar(); } else res.erros.push('extra ' + n); await dorme(8000); } if (res.extra[n]) alvos.push(res.extra[n]); }
for (const l of alvos) {
  if (res.detalhes[l.numero] || !l.detalhe) continue;
  const d = await tentar('detalhe ' + l.numero, () => detalhe(l));
  if (!d) { res.erros.push('detalhe ' + l.numero); salvar(); continue; }
  res.detalhes[l.numero] = d; salvar(); console.error('DET', l.numero, d.vara, '|', d.passivo.join('; '), '|', d.movimentos[0]?.texto);
  await dorme(7000);
}
console.error('FIM', Object.keys(res.detalhes).length, 'detalhes; erros', res.erros.length);
await h.b.close();
