#!/usr/bin/env node
/**
 * Ativador de atualização processual. Lê a varredura da Consulta Pública (e o texto das
 * decisões) e escreve o estado de cada processo: fase, liminar, custas, citação/prazo de
 * revelia, contestação, réplica e próxima providência.
 *   node ativador.mjs --varredura varredura.json [--docs docs.json] --saida estados.json
 * Os arquivos de entrada e de saída têm dados de cliente: ficam no Drive privado, nunca no repositório.
 */
import fs from 'node:fs/promises';
import { classificar } from './estagio.mjs';

const a = {}; for (let i = 2; i < process.argv.length; i++) { const k = process.argv[i].replace(/^--/, ''); a[k] = process.argv[i + 1] && !process.argv[i + 1].startsWith('--') ? process.argv[++i] : true; }
if (!a.varredura) { console.error('uso: --varredura <json> [--docs <json>] --saida <json>'); process.exit(1); }
const V = JSON.parse(await fs.readFile(a.varredura, 'utf8'));
const D = a.docs ? JSON.parse(await fs.readFile(a.docs, 'utf8')) : {};
const dono = {}; for (const [adv, b] of Object.entries(V.busca || {})) for (const l of b.linhas) dono[l.numero] = adv;
for (const [n, e] of Object.entries(V.extra || {})) dono[n] ||= e.adv;

const decisoesDe = (n) => (D[n]?.docs || []).map((d) => {
  const data = (d.texto.match(/(\d{2}\/\d{2}\/\d{4}) \d{2}:\d{2}:\d{2}/) || [])[1] || '';
  const tipo = /DECIS[ÃA]O/.test(d.texto.slice(0, 600)) ? 'DECISÃO' : /DESPACHO/.test(d.texto.slice(0, 600)) ? 'DESPACHO' : 'DOCUMENTO';
  return { data, tipo, texto: d.texto };
});

const estados = [];
for (const [n, d] of Object.entries(V.detalhes)) {
  const p = { numero: n, distribuicao: d.distribuicao, vara: d.vara, jurisdicao: d.jurisdicao, ativo: d.ativo, passivo: d.passivo, movimentos: d.movimentos, decisoes: decisoesDe(n) };
  const gav = d.passivo.some((x) => /\bGAV\b|WGR/i.test(x));
  const ipojuca = /ipojuca/i.test(d.jurisdicao) || /ipojuca/i.test(d.vara);
  const v = /1ª/.test(d.vara) ? '1ª Vara' : /2ª/.test(d.vara) ? '2ª Vara' : d.vara;
  estados.push({ advogado: dono[n] || '', vara: v, comarca: d.jurisdicao, distribuicao: d.distribuicao, autores: d.ativo.join(' e '), reu: d.passivo.join('; '), gav, ipojuca, extra: Boolean(V.extra?.[n] && V.extra[n].origem !== 'lista'), ...classificar(p) });
}
estados.sort((x, y) => x.advogado.localeCompare(y.advogado) || x.vara.localeCompare(y.vara) || x.numero.localeCompare(y.numero));
if (a.saida) await fs.writeFile(a.saida, JSON.stringify({ gerado_em: new Date().toISOString(), regra: 'ferramentas/pje/estagio.mjs', estados }, null, 1));
const cont = (f) => estados.reduce((m, e) => (m[f(e)] = (m[f(e)] || 0) + 1, m), {});
console.log(`${estados.length} processos`); console.log('por fase:', cont((e) => e.fase)); console.log('liminar:', cont((e) => e.liminar.status));
