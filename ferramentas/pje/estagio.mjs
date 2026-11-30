// Ativador de atualização processual: lê as movimentações (e o texto das decisões)
// de um processo da Consulta Pública do PJe e diz em que fase ele está, o que falta
// e qual é a próxima providência. Funções puras — sem dado de cliente neste arquivo.
//
// Entrada (um processo):
//   { numero, distribuicao:'dd/mm/aaaa', vara, jurisdicao, ativo:[], passivo:[],
//     movimentos:[{data:'dd/mm/aaaa hh:mm:ss', texto}] (mais novo primeiro),
//     decisoes:[{data, tipo, texto}] (inteiro teor dos despachos/decisões públicos) }
//
// Limites da Consulta Pública (declarados, não escondidos): ela NÃO mostra guia/boleto de
// custas nem comprovante de pagamento. Custas só saem do texto de decisões e de movimentos
// que citem custas; fora disso o estado é "NÃO CONSTA" e a conferência é na tela logada.

const sem = (s) => String(s ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

// ---------- datas e prazos ----------
export const paraData = (s) => { const m = String(s).match(/(\d{2})\/(\d{2})\/(\d{4})/); return m ? new Date(Date.UTC(+m[3], +m[2] - 1, +m[1])) : null; };
export const fmt = (d) => d ? `${String(d.getUTCDate()).padStart(2, '0')}/${String(d.getUTCMonth() + 1).padStart(2, '0')}/${d.getUTCFullYear()}` : '';
const iso = (d) => d.toISOString().slice(0, 10);

function pascoa(ano) { // Meeus/Jones/Butcher
  const a = ano % 19, b = Math.floor(ano / 100), c = ano % 100, d = Math.floor(b / 4), e = b % 4, f = Math.floor((b + 8) / 25), g = Math.floor((b - f + 1) / 3);
  const h = (19 * a + b - d - g + 15) % 30, i = Math.floor(c / 4), k = c % 4, l = (32 + 2 * e + 2 * i - h - k) % 7, m = Math.floor((a + 11 * h + 22 * l) / 451);
  const mes = Math.floor((h + l - 7 * m + 114) / 31), dia = ((h + l - 7 * m + 114) % 31) + 1; return new Date(Date.UTC(ano, mes - 1, dia));
}
const soma = (d, n) => new Date(d.getTime() + n * 86400000);
/** Dias sem expediente (nacionais + feriados forenses comuns). Feriado local/portaria do tribunal: passar em `extras` (aaaa-mm-dd). */
export function feriados(ano, extras = []) {
  const p = pascoa(ano), f = new Set([`${ano}-01-01`, `${ano}-04-21`, `${ano}-05-01`, `${ano}-09-07`, `${ano}-10-12`, `${ano}-11-02`, `${ano}-11-15`, `${ano}-11-20`, `${ano}-12-25`,
    iso(soma(p, -48)), iso(soma(p, -47)), iso(soma(p, -2)), iso(soma(p, 60))]); // carnaval (seg/ter), sexta santa, corpus christi
  for (const e of extras) f.add(e); return f;
}
const recesso = (d) => (d.getUTCMonth() === 11 && d.getUTCDate() >= 20) || (d.getUTCMonth() === 0 && d.getUTCDate() <= 20); // CPC art. 220
export const diaUtil = (d, extras = []) => { const w = d.getUTCDay(); return w !== 0 && w !== 6 && !recesso(d) && !feriados(d.getUTCFullYear(), extras).has(iso(d)); };
/** Último dia de um prazo em dias úteis (CPC 219 e 224): não conta o dia do evento; começa no 1º dia útil seguinte. */
export function prazoUteis(evento, dias, extras = []) {
  let d = new Date(evento.getTime()), n = 0;
  while (n < dias) { d = soma(d, 1); if (diaUtil(d, extras)) n++; }
  return d;
}

// ---------- leitura das movimentações ----------
const R = {
  liminarDef: /concedid[ao] (a )?(medida liminar|antecipacao de tutela|tutela)/, liminarParte: /concedid[ao] em parte/, liminarNeg: /(indeferid|nao concedid|negad)[ao]? .{0,40}(liminar|tutela|antecipacao)|(liminar|tutela|antecipacao) .{0,40}(indeferid|negad)/,
  citExpedida: /expedicao de citacao/, mandExpedido: /expedicao de mandado|recebido o mandado para cumprimento/, mandCumprido: /mandado devolvido.{0,30}(entregue|cumprido)|mandado cumprido/,
  mandNegativo: /mandado devolvido.{0,30}(nao entregue|negativ)|mandado (devolvido )?sem cumprimento/, citada: /citacao (realizada|efetivada|confirmada|expressa)|comparecimento espontaneo|ciencia (da )?citacao|confirmacao de citacao|aperfeicoamento da citacao/,
  contest: /juntada de peticao de contestacao/, replica: /juntada de peticao de (replica|impugnacao a contestacao)/, intimReplica: /intimacao.{0,40}(replica|impugnacao|manifestacao sobre a contestacao)/,
  conclJulg: /conclusos? para (julgamento|sentenca)/, sentenca: /^(julgad|sentenca)|procedente|improcedente|homologad[ao] .{0,30}(desistencia|acordo)|extint/, desistencia: /pedido de desistencia/, arquivado: /arquivad/, emenda: /emenda a inicial|emendar/,
  revel: /revel/, decursoReu: /decorrido prazo de .*(ltda|spe|empreendimento|gav|wgr)/,
};
const cron = (movs) => [...movs].sort((a, b) => (paraData(a.data) - paraData(b.data)) || a.data.localeCompare(b.data)); // do mais antigo ao mais novo

export function classificar(p, { extras = [], hoje = new Date() } = {}) {
  const mov = cron(p.movimentos || []), dec = p.decisoes || [];
  const acha = (re) => mov.filter((m) => re.test(sem(m.texto)));
  const ult = (re) => { const l = acha(re); return l[l.length - 1]; };
  const alertas = [], proxima = [];
  // ---- liminar ----
  let liminar = { status: 'SEM DECISÃO', data: '', fonte: '' };
  const lm = ult(R.liminarParte) || ult(R.liminarDef), ln = ult(R.liminarNeg);
  const ultimaLim = [lm && { s: R.liminarParte.test(sem(lm.texto)) ? 'DEFERIDA EM PARTE' : 'DEFERIDA', m: lm }, ln && { s: 'INDEFERIDA', m: ln }].filter(Boolean).sort((a, b) => paraData(a.m.data) - paraData(b.m.data)).pop();
  if (ultimaLim) liminar = { status: ultimaLim.s, data: ultimaLim.m.data.slice(0, 10), fonte: 'movimentação' };
  else for (const d of dec) { const t = sem(d.texto);
    if (/\bindefiro\b[^.]{0,140}(tutela|liminar|antecipacao)/.test(t)) liminar = { status: 'INDEFERIDA', data: d.data || '', fonte: 'decisão' };
    else if (/\bdefiro\b[^.]{0,140}(tutela|liminar|antecipacao)/.test(t)) liminar = { status: /em parte|parcialmente/.test(t) ? 'DEFERIDA EM PARTE' : 'DEFERIDA', data: d.data || '', fonte: 'decisão' }; }
  // ---- custas (só o que a Consulta Pública deixa ver) ----
  let custas = { status: 'NÃO CONSTA', detalhe: 'A consulta pública não mostra guia, boleto nem comprovante: conferir em "Guias/Custas" na tela logada.' };
  for (const d of dec) { const t = sem(d.texto);
    if (/(gratuidade|hipossuficien)/.test(t) && /compro(v|var)/.test(t) && /(prazo|intim)/.test(t)) {
      const dd = paraData(d.data), resp = dd && mov.filter((m) => /juntada de peticao/.test(sem(m.texto)) && paraData(m.data) >= dd)[0];
      custas = resp ? { status: 'ORDEM DE HIPOSSUFICIÊNCIA POSSIVELMENTE CUMPRIDA', detalhe: `Decisão de ${d.data}; petição juntada em ${resp.data.slice(0, 10)}. Aguardar decisão sobre gratuidade/parcelamento; conferir o que foi juntado.` }
        : { status: 'JUIZ PEDIU PROVA DE HIPOSSUFICIÊNCIA / JUSTIFICATIVA', detalhe: `Decisão de ${d.data || 's/d'}: comprovar no prazo indicado (em regra 15 dias) ou pedir parcelamento; sob pena de cancelamento da distribuição.` }; }
    else if (/parcelamento/.test(t) && /(defiro|deferid|autoriz|concedo)/.test(t)) custas = { status: 'PARCELAMENTO DEFERIDO', detalhe: 'Aguardar/gerar a guia da 1ª parcela e juntar o comprovante.' };
    else if (/(recolh|pagamento|complementa).{0,40}custas|guia de (custas|recolhimento)/.test(t)) custas = { status: 'CUSTAS A RECOLHER', detalhe: `Decisão de ${d.data || 's/d'} manda recolher custas: emitir a guia e juntar o comprovante.` }; }
  const mc = ult(/custas|guia de recolhimento/); if (mc && custas.status === 'NÃO CONSTA') custas = { status: 'MOVIMENTO CITA CUSTAS', detalhe: `${mc.data.slice(0, 10)} - ${mc.texto}` };
  // ---- emenda / desistência / procuração ----
  let emenda = ult(R.emenda); let emDt = emenda?.data?.slice(0, 10);
  const dEm = dec.find((d) => /(emendar a inicial|emenda a inicial|art\. ?321)/.test(sem(d.texto)));
  if (!emenda && dEm) { emenda = { data: dEm.data || '', texto: 'emenda por decisão' }; emDt = dEm.data; }
  if (emenda) { const ap = emDt && mov.find((m) => /juntada de peticao/.test(sem(m.texto)) && paraData(m.data) >= paraData(emDt));
    alertas.push(ap ? `Emenda determinada em ${emDt}; petição juntada em ${ap.data.slice(0, 10)} (possível cumprimento): conferir se atendeu.` : `Emenda da inicial determinada em ${emDt || 's/d'} (prazo em regra de 15 dias): conferir se já foi cumprida.`); }
  if (dec.some((d) => /procuracao/.test(sem(d.texto)) && /(vicio|recuso|irregular)/.test(sem(d.texto)))) alertas.push('Juiz apontou vício na procuração (assinatura eletrônica). Regularizar com assinatura gov.br/ICP-Brasil ou nova procuração.');
  const desist = ult(R.desistencia);
  // ---- citação e revelia ----
  const mand = ult(R.mandCumprido), cit = ult(R.citada), expd = ult(R.citExpedida) || ult(R.mandExpedido), neg = ult(R.mandNegativo);
  let citacao = { status: 'NÃO EXPEDIDA', data: '', prazoRevelia: '', detalhe: '' };
  const base = cit || mand;
  if (base) { const ev = paraData(base.data); const fim = prazoUteis(ev, 15, extras);
    citacao = { status: cit ? 'CITADA (ciência/comparecimento)' : 'CITADA (mandado cumprido)', data: base.data.slice(0, 10), prazoRevelia: fmt(fim), detalhe: `Contestação em 15 dias úteis (CPC 335 e 219) a contar do 1º dia útil após ${base.data.slice(0, 10)}. Estimativa: conferir feriado local e a data de juntada do mandado.` }; }
  else if (neg) citacao = { status: 'MANDADO NEGATIVO', data: neg.data.slice(0, 10), prazoRevelia: '', detalhe: 'Pedir nova diligência/endereço ou citação por outro meio.' };
  else if (expd) citacao = { status: 'CITAÇÃO/MANDADO EXPEDIDO', data: expd.data.slice(0, 10), prazoRevelia: '', detalhe: 'Aguardar retorno do mandado/AR; sem retorno em ~30 dias, requerer informação.' };
  const rev = ult(R.revel); if (rev) citacao.detalhe += ` | Movimento menciona revelia em ${rev.data.slice(0, 10)}.`;
  // ---- contestação / réplica / julgamento ----
  const contest = ult(R.contest), replica = ult(R.replica), intimRep = ult(R.intimReplica), concl = ult(R.conclJulg), sent = ult(R.sentenca), arq = ult(R.arquivado);
  const contestacao = contest ? `SIM (${contest.data.slice(0, 10)})` : (citacao.prazoRevelia ? 'NÃO — prazo correndo' : 'NÃO');
  let replicaSt = '—';
  if (contest) replicaSt = replica && paraData(replica.data) >= paraData(contest.data) ? `FEITA (${replica.data.slice(0, 10)})` : (intimRep ? `FALTA — prazo 15 dias úteis desde ${intimRep.data.slice(0, 10)}: ${fmt(prazoUteis(paraData(intimRep.data), 15, extras))}` : 'FALTA APRESENTAR');
  // ---- fase ----
  let fase;
  const ultimo = mov[mov.length - 1];
  if (arq) fase = 'ARQUIVADO';
  else if (sent && paraData(sent.data) >= paraData((concl || sent).data)) fase = 'SENTENCIADO/EXTINTO';
  else if (desist && concl && paraData(concl.data) >= paraData(desist.data)) fase = 'DESISTÊNCIA PROTOCOLADA — AGUARDA HOMOLOGAÇÃO';
  else if (concl && (replica || (!contest && !citacao.data && !expd))) fase = replica ? 'RÉPLICA FEITA — AGUARDA JULGAMENTO' : 'CONCLUSOS PARA JULGAMENTO';
  else if (contest && replicaSt.startsWith('FALTA')) fase = 'CONTESTADO — FALTA RÉPLICA';
  else if (replica) fase = 'RÉPLICA FEITA';
  else if (citacao.prazoRevelia) fase = 'CITADA — PRAZO DE CONTESTAÇÃO CORRENDO';
  else if (citacao.status !== 'NÃO EXPEDIDA') fase = 'CITAÇÃO EM CURSO';
  else if (emenda) fase = 'EMENDA DA INICIAL';
  else fase = 'INICIAL — AGUARDA DECISÃO INICIAL (liminar/custas)';
  if (fase.startsWith('INICIAL') || fase === 'EMENDA DA INICIAL') { const c = [...mov].reverse().find((m) => /conclusos? para (decisao|despacho)/.test(sem(m.texto)));
    if (c) { const dias = Math.floor((hoje - paraData(c.data)) / 86400000); const depois = mov.some((m) => paraData(m.data) > paraData(c.data) && /(proferid|decisao|despacho|concedid|indeferid)/.test(sem(m.texto)));
      if (!depois && dias > 30) alertas.push(`Conclusos há ${dias} dias (desde ${c.data.slice(0, 10)}) sem decisão: considerar petição pedindo apreciação.`); } }
  // ---- próxima providência ----
  if (fase.startsWith('INICIAL')) {
    if (liminar.status === 'SEM DECISÃO') proxima.push('Aguardar decisão sobre a tutela/liminar; se passar de ~10 dias úteis sem apreciação, petição pedindo apreciação do pedido de urgência.');
    if (custas.status === 'NÃO CONSTA') proxima.push('Custas: nenhuma ordem registrada; pedido de parcelamento está na inicial. Conferir na tela logada se a guia da 1ª parcela já foi disponibilizada.');
  }
  if (custas.status.startsWith('JUIZ PEDIU') && !fase.startsWith('DESIST')) proxima.push('Cumprir a ordem do juiz (provar hipossuficiência ou justificar o parcelamento) dentro do prazo, para não cancelar a distribuição.');
  if (custas.status.startsWith('ORDEM DE HIPOSSUF') && !fase.startsWith('DESIST')) proxima.push('Aguardar decisão sobre gratuidade/parcelamento; conferir o que foi juntado em atendimento à ordem.');
  if (custas.status === 'PARCELAMENTO DEFERIDO' || custas.status === 'CUSTAS A RECOLHER') proxima.push('Emitir/pedir a guia e juntar o comprovante.');
  if (liminar.status.startsWith('DEFERIDA')) proxima.push('Liminar deferida: comunicar a GAV da decisão (Modelo 02, só pelo dispositivo) e acompanhar o cumprimento.');
  if (liminar.status === 'INDEFERIDA') proxima.push('Liminar indeferida: avaliar agravo de instrumento (15 dias úteis).');
  if (citacao.status === 'NÃO EXPEDIDA' && liminar.status !== 'SEM DECISÃO') proxima.push('Citação ainda não expedida: conferir se há custas pendentes que travam a citação.');
  if (citacao.prazoRevelia) proxima.push(`Prazo de revelia/contestação da ré até ${citacao.prazoRevelia}: acompanhar; passado o prazo sem contestação, pedir decretação de revelia.`);
  if (replicaSt.startsWith('FALTA')) proxima.push('Apresentar réplica à contestação.');
  if (fase.startsWith('DESISTÊNCIA')) proxima.push('Aguardar homologação da desistência; confirmar com o cliente que a desistência é a vontade dele e se há nova ação a ajuizar.');
  if (fase === 'RÉPLICA FEITA — AGUARDA JULGAMENTO' || fase === 'CONCLUSOS PARA JULGAMENTO') proxima.push('Só falta o julgamento: acompanhar a sentença; considerar memoriais/petição de andamento.');
  if (!proxima.length) proxima.push('Sem providência identificada pela consulta pública; conferir na tela logada.');
  return { numero: p.numero, fase, liminar, custas, citacao, contestacao, replica: replicaSt, ultimaMovimentacao: ultimo ? `${ultimo.data.slice(0, 10)} - ${ultimo.texto}` : '', proxima, alertas };
}
