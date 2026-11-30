// node ferramentas/testes/test_estagio.mjs — dados fictícios.
import assert from 'node:assert/strict';
import { classificar, prazoUteis, paraData, fmt, diaUtil } from '../pje/estagio.mjs';
let ok = 0; const t = (nome, f) => { try { f(); ok++; console.log('ok  -', nome); } catch (e) { console.error('FALHOU -', nome, '\n', e.message); process.exitCode = 1; } };
const P = (movs, dec = []) => ({ numero: '0000000-00.2026.8.17.2730', movimentos: movs.map(([data, texto]) => ({ data: data + ' 10:00:00', texto })).reverse(), decisoes: dec });

t('prazo de 15 dias úteis pula fim de semana e feriado (20/11 = consciência negra)', () => {
  assert.equal(fmt(prazoUteis(paraData('03/11/2026'), 15)), '25/11/2026'); // 3/11 seg: dia 4..., 20/11 feriado
  assert.equal(diaUtil(paraData('20/11/2026')), false); assert.equal(diaUtil(paraData('21/12/2026')), false); assert.equal(diaUtil(paraData('22/01/2027')), true);
});
t('prazo atravessa o recesso forense (20/12 a 20/01)', () => { assert.equal(fmt(prazoUteis(paraData('15/12/2026'), 5)), '22/01/2027'); });
t('inicial recém-distribuída: aguarda decisão, sem liminar, custas não constam', () => {
  const r = classificar(P([['06/11/2026', 'Distribuído por sorteio'], ['06/11/2026', 'Conclusos para decisão']]));
  assert.match(r.fase, /^INICIAL/); assert.equal(r.liminar.status, 'SEM DECISÃO'); assert.equal(r.custas.status, 'NÃO CONSTA'); assert.equal(r.citacao.status, 'NÃO EXPEDIDA');
});
t('liminar deferida e em parte', () => {
  assert.equal(classificar(P([['06/11/2026', 'Distribuído por sorteio'], ['10/11/2026', 'Concedida a Medida Liminar']])).liminar.status, 'DEFERIDA');
  assert.equal(classificar(P([['10/11/2026', 'Concedida em parte a Medida Liminar']])).liminar.status, 'DEFERIDA EM PARTE');
  assert.equal(classificar(P([['10/11/2026', 'Concedida em parte a Antecipação de Tutela']])).liminar.data, '10/11/2026');
});
t('liminar indeferida pelo texto da decisão', () => {
  const r = classificar(P([['10/11/2026', 'Proferida decisão']], [{ data: '10/11/2026', texto: 'Ante o exposto, INDEFIRO o pedido de tutela de urgência.' }]));
  assert.equal(r.liminar.status, 'INDEFERIDA'); assert.match(r.proxima.join(' '), /agravo/);
});
t('custas: juiz exige prova de hipossuficiência', () => {
  const r = classificar(P([['05/11/2026', 'Proferido despacho de mero expediente']], [{ data: '05/11/2026', texto: 'intimação para comprovar a hipossuficiência no prazo de 15 dias, sob pena de cancelamento da distribuição' }]));
  assert.match(r.custas.status, /^JUIZ PEDIU/); assert.match(r.proxima.join(' '), /hipossufici/);
});
t('custas: parcelamento deferido', () => {
  assert.equal(classificar(P([['05/11/2026', 'Decisão']], [{ texto: 'Defiro o parcelamento das custas em 6 parcelas.' }])).custas.status, 'PARCELAMENTO DEFERIDO');
});
t('mandado devolvido cumprido: anota prazo de revelia', () => {
  const r = classificar(P([['02/11/2026', 'Distribuído por sorteio'], ['03/11/2026', 'Expedição de citação (outras).'], ['10/11/2026', 'Mandado devolvido entregue ao destinatário']]));
  assert.match(r.citacao.status, /mandado cumprido/); assert.equal(r.citacao.prazoRevelia, '02/12/2026'); assert.match(r.fase, /CONTESTAÇÃO CORRENDO/);
});
t('citação expressa com ciência: prazo de revelia', () => {
  const r = classificar(P([['02/11/2026', 'Distribuído por sorteio'], ['03/11/2026', 'Citação realizada - comparecimento espontâneo']]));
  assert.match(r.citacao.status, /ciência/); assert.ok(r.citacao.prazoRevelia);
});
t('contestação sem réplica: falta réplica', () => {
  const r = classificar(P([['03/11/2026', 'Expedição de citação (outras).'], ['10/11/2026', 'Mandado devolvido entregue ao destinatário'], ['20/11/2026', 'Juntada de Petição de contestação']]));
  assert.equal(r.fase, 'CONTESTADO — FALTA RÉPLICA'); assert.match(r.replica, /^FALTA/); assert.match(r.proxima.join(' '), /réplica/i);
});
t('réplica feita e conclusos para julgamento: só falta julgamento', () => {
  const r = classificar(P([['10/11/2026', 'Juntada de Petição de contestação'], ['20/11/2026', 'Juntada de Petição de réplica'], ['25/11/2026', 'Conclusos para julgamento']]));
  assert.equal(r.fase, 'RÉPLICA FEITA — AGUARDA JULGAMENTO'); assert.match(r.replica, /^FEITA/);
});
t('desistência protocolada e conclusos: aguarda homologação', () => {
  const r = classificar(P([['03/11/2026', 'Distribuído por sorteio'], ['10/11/2026', 'Juntada de Petição de pedido de desistência da ação'], ['19/11/2026', 'Conclusos para julgamento']]));
  assert.match(r.fase, /^DESISTÊNCIA/);
});
t('procuração recusada pelo juiz vira alerta', () => {
  const r = classificar(P([['13/11/2026', 'Determinada a emenda à inicial']], [{ texto: 'A procuração revela vício formal; recuso a assinatura eletrônica sem certificado.' }]));
  assert.equal(r.alertas.length, 2); assert.equal(r.fase, 'EMENDA DA INICIAL');
});
t('emenda detectada pelo texto do despacho e possível cumprimento', () => {
  const r = classificar(P([['07/11/2026', 'Distribuído por sorteio'], ['09/11/2026', 'Proferido despacho de mero expediente'], ['14/11/2026', 'Juntada de Petição de manifestação (outras)']], [{ data: '09/11/2026', texto: 'Intime-se a parte para, no prazo de 15 dias, emendar a inicial, nos termos do art. 321 do CPC.' }]));
  assert.equal(r.fase, 'EMENDA DA INICIAL'); assert.match(r.alertas[0], /possível cumprimento/);
});
t('ordem de hipossuficiência já respondida por petição: possivelmente cumprida', () => {
  const r = classificar(P([['07/08/2026', 'Proferido despacho de mero expediente'], ['11/08/2026', 'Juntada de Petição de manifestação (outras)']], [{ data: '07/08/2026', texto: 'intimação para comprovar a hipossuficiência no prazo de 15 dias' }]));
  assert.match(r.custas.status, /POSSIVELMENTE CUMPRIDA/);
});
t('conclusos há mais de 30 dias sem decisão gera alerta', () => {
  const r = classificar(P([['06/08/2026', 'Distribuído por sorteio'], ['21/10/2026', 'Conclusos para decisão']]), { hoje: new Date(Date.UTC(2026, 10, 30)) });
  assert.match(r.alertas.join(' '), /Conclusos há 40 dias/);
  assert.equal(classificar(P([['06/11/2026', 'Conclusos para decisão']]), { hoje: new Date(Date.UTC(2026, 10, 30)) }).alertas.length, 0);
});
console.log(`${ok} testes ok`);
