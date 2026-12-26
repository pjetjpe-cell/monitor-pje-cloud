// Aba Personagens do Estúdio de Vídeo: elenco com ficha travada, plano validado, revisor antialucinação,
// rota de créditos, voz e aprendizados. Depende de window.estudio (index.html) e window.REGRAS_VIDEO (regras-video.js).
(() => {
'use strict';
const E = window.estudio, R = window.REGRAS_VIDEO; if (!E || !R) return;
const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const V = { elenco: R.personagens.map(p => ({ ...p })), sel: 'sara', modo: 'cena', saldos: {}, licoes: [], db: null, sample: null, imagens: 0, busca: false, down: null, ctl: null, novo: null };
const MODOS = { cena: 'Cena nova', continuar: 'Continuar a última', ambiente: 'Trocar o ambiente', propaganda: 'Propaganda' };
const LINKS = { codigo: '', vids: 'https://docs.google.com/videos', flow: 'https://labs.google/fx/tools/flow', aistudio_ui: 'https://aistudio.google.com', aistudio_api: 'https://aistudio.google.com', higgsfield: 'https://higgsfield.ai' };
const NEG = 'no text, no captions, no logos, no watermark, no extra people, no extra fingers, no face morphing';
const pers = id => V.elenco.find(p => p.id === id);
const temFicha = p => !!(p && p.travas && p.travas.length);

// ---------- regras (mesmas de ferramentas/personagens/personagens.py) ----------
function achou(re, t) { try { const m = new RegExp(re, 'i').exec(t); return m && m[0]; } catch (e) { return null; } }
function validar(plano) {
  const r = []; let ant = null; const regras = R.regras;
  if (!plano.cenas.length) return [['bloqueio', 0, 'o plano não tem cenas']];
  plano.cenas.forEach((c, k) => {
    const i = k + 1, b = m => r.push(['bloqueio', i, m]), a = m => r.push(['aviso', i, m]);
    const dur = Number(c.duracao) || 0, fala = String(c.fala || '').trim();
    if (c.personagem) {
      const p = pers(c.personagem);
      if (!p) b(`personagem desconhecido: ${c.personagem}. Existem: ${V.elenco.map(x => x.id).join(', ')}`);
      else {
        if (!temFicha(p)) b(`${p.nome} não tem imagem de referência; a IA inventaria o rosto`);
        const t = ['acao', 'ambiente', 'roupa', 'visual'].map(x => c[x] || '').join(' ');
        (p.contradiz || []).forEach(x => { const m = achou(x, t); if (m) b(`contradiz a ficha de ${p.nome}: “${m}”`); });
        if (c.traje && !(p.trajes || {})[c.traje]) b(`${p.nome} não tem o traje “${c.traje}” na ficha`);
        [...(regras.cenario_real || []).map(x => [x, t]), ...(p.nao_dizer || []).map(x => [x, fala])].forEach(([x, onde]) => { const m = achou(x.re, onde); if (m) b(`“${m}”: ${x.motivo}`); });
        if (!String(c.ambiente || '').trim()) b('falta o ambiente; sem ele a IA inventa o cenário');
        if (!String(c.acao || '').trim()) b('falta a ação');
        if (dur > regras.duracao_max) b(`${dur} s passa do limite de ${regras.duracao_max} s por clipe; divida e use a continuação`);
        if ((p.autorizacao || {}).situacao === 'pendente') a(`${p.nome}: sem autorização registrada; serve para rascunho, não para publicar nem clonar a voz`);
      }
    }
    if (dur <= 0) b('duração inválida');
    else if (fala) { const n = fala.split(/\s+/).length, cabe = dur * regras.palavras_por_segundo; if (n > cabe + 1) b(`${n} palavras não cabem em ${dur} s (máximo ${Math.floor(cabe)}); a boca atropela a fala`); }
    if (!plano.livre) regras.proibidas.forEach(x => { const m = achou(x.re, fala); if (m) b(`“${m}”: ${x.motivo}`); });
    if (!String(c.fonte || '').trim()) regras.exige_fonte.forEach(x => { const m = achou(x.re, fala); if (m) b(`“${m}”: ${x.motivo}`); });
    if (c.continua) {
      if (!ant) b('a primeira cena não pode ser continuação');
      else { if (ant.personagem !== c.personagem) b('continuação com outro personagem: use corte'); if ((ant.traje || '') !== (c.traje || '')) b('continuação com outra roupa: use corte'); if (String(ant.ambiente || '').trim().toLowerCase() !== String(c.ambiente || '').trim().toLowerCase()) b('continuação com outro ambiente: use corte'); }
    }
    ant = c;
  });
  return r;
}
function promptCena(c, formato) {
  const p = pers(c.personagem); if (!temFicha(p)) return '';
  const tr = c.traje && (p.trajes || {})[c.traje], looks = p.travas.filter(t => !tr || !tr.troca.includes(t.id)).map(t => t.en).concat(tr ? [tr.en] : []);
  const L = [`Vertical ${formato}, photorealistic, ${Math.round(c.duracao)} seconds.`.replace('Vertical 16:9', 'Horizontal 16:9')];
  if (c.continua) L.push('START FRAME: use the attached last frame of the previous clip as the exact first frame. Continue the same shot: same position, light, lens and background; no cut.');
  L.push('REFERENCE: the attached image is the only source for the face. Keep the identity exactly the same.', `CHARACTER (locked, do not change): ${p.identidade_en}, ${looks.join(', ')}.`, `SETTING: ${c.ambiente}.`, `ACTION: ${c.acao}.`, `CAMERA: ${c.camera || 'static medium shot'}.`);
  if (c.fala) L.push(`SPEECH: says in Brazilian Portuguese, natural Recife accent, exact words only, natural lip sync: "${c.fala}"`);
  L.push(`AVOID: ${NEG}.`); return L.join('\n');
}
// Saldo zerado há mais de 24 h volta a ser "desconhecido": os créditos diários podem ter renovado.
const saldo = id => { const s = V.saldos[id]; if (!s || s.v == null) return null; return s.v <= 0 && Date.now() - s.em > 864e5 ? null : s.v; };
const rota = tarefa => R.plataformas.filter(p => p.faz.includes(tarefa) && !(saldo(p.id) !== null && saldo(p.id) <= 0));
window.estudioPersonagens = { validar, promptCena, rota, V };

// ---------- tela ----------
$('#aba-personagens').innerHTML = `
<div class="pg">
  <div class="cartao"><div class="pg-topo"><h2>Elenco da Di Pallacio</h2><a class="btn" target="_blank" rel="noopener" id="pg-drive" hidden>Pasta no Drive</a></div>
    <div class="elenco" id="elenco"></div><div id="ficha"></div></div>
  <div class="cartao"><h2>Pedir um vídeo</h2>
    <div class="modos" id="modos"></div>
    <label for="pg-pedido">O que o vídeo deve dizer ou mostrar<textarea id="pg-pedido" rows="3" placeholder="Ex.: a Sara explica, na recepção, por que ler a cláusula de rescisão antes de assinar"></textarea></label>
    <div class="linha-b" style="margin-top:10px"><button type="button" class="pri" id="pg-montar">Montar as cenas</button><button type="button" id="pg-parar" hidden>Parar</button><span class="msg" id="pg-msg" aria-live="polite"></span></div>
  </div>
  <div class="cartao" id="pg-plano"></div>
  <div class="duas-col">
    <div class="cartao"><h2>Revisor antialucinação</h2>
      <p class="sub">Compara o clipe com a imagem oficial, trava por trava. Uma diferença já reprova.</p>
      <div class="campos"><label class="larga">Personagem<select id="rv-pers"></select></label>
        <label class="larga">Clipe ou imagem gerada<input type="file" id="rv-arq" accept="image/*,video/*"></label>
        <label class="larga">Clipe anterior, se for continuação<input type="file" id="rv-ant" accept="image/*,video/*"></label></div>
      <div class="linha-b" style="margin-top:10px"><button type="button" class="pri" id="rv-ir">Revisar</button><button type="button" id="rv-ultimo" hidden>Baixar o último quadro</button><span class="msg" id="rv-msg" aria-live="polite"></span></div>
      <div id="rv-saida"></div></div>
    <div class="cartao"><h2>Créditos e próxima plataforma</h2>
      <p class="sub">Anote o saldo que aparece em cada site. Acabou? O estúdio mostra onde continuar e de qual cena.</p>
      <div id="pg-plats"></div><p class="rota" id="pg-rota"></p></div>
  </div>
  <div class="cartao"><h2>Aprender com o YouTube</h2>
    <p class="sub">O que ficar guardado aqui entra nos próximos roteiros.</p>
    <label for="ap-tema">Assunto para pesquisar, ou link de um vídeo<input id="ap-tema" placeholder="Ex.: continuidade de personagem no Google Flow"></label>
    <div class="linha-b" style="margin-top:10px"><button type="button" class="pri" id="ap-ir">Aprender</button><span class="msg" id="ap-msg" aria-live="polite"></span></div>
    <div id="ap-lista" style="margin-top:12px"></div></div>
</div>`;
const diz = (id, t, erro) => { const el = $(id); el.textContent = t; el.classList.toggle('erro', !!erro); };
const erroIA = e => e && e.code === 'rate_limited' ? 'Limite de uso do Claude atingido. Espere um pouco e tente de novo.' : e && e.code === 'not_granted' ? 'O acesso ao Claude não foi liberado nesta página.' : e && e.code === 'cancelled' ? 'Parado.' : 'Não consegui agora: ' + (e && e.message || 'tente de novo');
async function gravar(caminho, dados) {
  const [col, id] = caminho.split('/');
  if (!V.db) throw new Error('abra o estúdio no claude.ai para salvar');
  await V.db.collection(col).doc(id).set(dados);
}

function renderElenco() {
  $('#elenco').innerHTML = V.elenco.map(p => `<button type="button" class="pers" data-p="${esc(p.id)}" aria-pressed="${p.id === V.sel}">${/^data:image\/|^\/_blob\//.test(p.foto || '') ? `<img src="${esc(p.foto)}" alt="">` : `<span class="sem" aria-hidden="true">${esc(p.nome[0])}</span>`}<span class="rot"><b>${esc(p.nome)}</b><span>${!temFicha(p) ? 'Falta a imagem de referência' : p.voz.nome ? 'Voz: ' + esc(p.voz.nome) : 'Falta escolher a voz'}</span></span></button>`).join('')
    + '<button type="button" class="pers novo" data-novo><b>Novo personagem</b><span>A partir de uma imagem</span></button>';
  $('#rv-pers').innerHTML = V.elenco.filter(temFicha).map(p => `<option value="${esc(p.id)}"${p.id === V.sel ? ' selected' : ''}>${esc(p.nome)}</option>`).join('');
  renderFicha();
}
const AUT = { virtual: 'Personagem virtual (não é pessoa real)', pendente: 'Pessoa real ou a confirmar: falta o termo assinado', assinada: 'Pessoa real com termo assinado' };
const MOT = { '': 'Ainda não escolhida', gemini: 'Sintética: Google AI Studio (Gemini)', higgsfield: 'Sintética: Seed Audio no Higgsfield', elevenlabs: 'Sintética: ElevenLabs no Higgsfield', gravacao: 'Gravação feita pela própria pessoa', clone: 'Clone da voz da pessoa' };
function renderFicha() {
  const box = $('#ficha');
  if (V.novo) return renderNovo(box);
  const p = pers(V.sel); if (!p) { box.innerHTML = ''; return; }
  const a = (p.autorizacao || {}).situacao, clone = a === 'assinada';
  const aberta = box.querySelector('details')?.open || !temFicha(p);
  box.innerHTML = `<details class="fic"${aberta ? ' open' : ''}><summary>Ficha e voz: ${esc(p.nome)}${p.papel ? ', ' + esc(p.papel.toLowerCase()) : ''}</summary><div class="ficha"><div>
      ${temFicha(p) ? `<div><strong style="font-size:14px">Nunca muda</strong><ul class="travas" style="margin-top:6px">${p.travas.map(t => `<li>${esc(t.pt)}</li>`).join('')}</ul></div>` : '<p class="msg">Sem imagem de referência não dá para gerar: a IA inventaria um rosto. Use “Novo personagem” com o mesmo nome para completar.</p>'}
      ${p.tom ? `<p style="margin:0;font-size:14px"><strong>Jeito:</strong> ${esc(p.tom)}</p>` : ''}
      <p class="msg" style="margin:0">Fonte: ${esc(p.fonte)}</p>
    </div><div>
      <label>Ambientes conhecidos, um por linha<textarea id="fi-amb" rows="3">${esc((p.ambientes || []).join('\n'))}</textarea></label>
      <label>Voz<select id="fi-mot">${Object.entries(MOT).map(([k, t]) => `<option value="${k}"${(p.voz.motor || '') === k ? ' selected' : ''}${k === 'clone' && !clone ? ' disabled' : ''}>${esc(t)}${k === 'clone' && !clone ? ' (precisa do termo)' : ''}</option>`).join('')}</select></label>
      <label>Nome da voz<input id="fi-voz" value="${esc(p.voz.nome)}" placeholder="Ex.: Leda"></label>
      <label>Como ela fala<textarea id="fi-dir" rows="2">${esc(p.voz.direcao)}</textarea></label>
      <label>Uso de imagem e voz<select id="fi-aut">${Object.entries(AUT).map(([k, t]) => `<option value="${k}"${a === k ? ' selected' : ''}>${esc(t)}</option>`).join('')}</select></label>
      <div class="linha-b"><button type="button" class="pri" id="fi-salvar">Salvar ficha</button><button type="button" id="fi-pedir">Copiar pedido de voz</button><span class="msg" id="fi-msg" aria-live="polite"></span></div>
    </div></div></details>`;
}
function renderNovo(box) {
  const n = V.novo;
  box.innerHTML = `<div class="ficha"><div><h3 style="margin:0">Novo personagem</h3>
      <label>Nome<input id="nv-nome" value="${esc(n.nome)}"></label><label>Papel no vídeo<input id="nv-papel" value="${esc(n.papel)}" placeholder="Ex.: apresentador"></label>
      <label>Quem é<select id="nv-aut">${Object.entries(AUT).map(([k, t]) => `<option value="${k}"${n.aut === k ? ' selected' : ''}>${esc(t)}</option>`).join('')}</select></label>
      <label>Imagem de referência<input type="file" id="nv-foto" accept="image/*"></label>
      <div class="linha-b"><button type="button" class="pri" id="nv-ler">Ler a imagem</button><button type="button" id="nv-sair">Cancelar</button><span class="msg" id="nv-msg" aria-live="polite"></span></div></div>
    <div>${n.travas ? `<label>Traços que nunca mudam (português | inglês), um por linha<textarea id="nv-travas" rows="8">${esc(n.travas.map(t => t.pt + ' | ' + t.en).join('\n'))}</textarea></label><p class="msg" style="margin:0">Confira com a imagem e corrija antes de salvar.</p><div class="linha-b"><button type="button" class="pri" id="nv-salvar">Salvar personagem</button></div>` : '<p class="msg">O Claude descreve só o que aparece na imagem. Você confere e salva.</p>'}</div></div>`;
}
function renderModos() {
  $('#modos').innerHTML = Object.entries(MODOS).map(([k, t]) => `<button type="button" data-modo="${k}" aria-pressed="${V.modo === k}">${t}</button>`).join('') + `<button type="button" class="livre" data-modo="livre" aria-pressed="${V.modo === 'livre'}">Vídeo livre</button>`;
}
const planoDe = p => ({ livre: !!p.livre, formato: p.formato, cenas: p.cenas });
const ehPlano = p => p && p.cenas.some(c => 'personagem' in c);
const parou = p => { const i = p.cenas.findIndex(c => c.personagem && !c.gerada); return i < 0 ? 0 : i + 1; };
function renderPlano() {
  const p = E.ativo(), box = $('#pg-plano');
  if (!ehPlano(p)) { box.innerHTML = '<h2>Cenas</h2><p class="vazio">O projeto aberto não tem personagem. Escolha alguém do elenco e peça um vídeo acima.</p>'; return; }
  const op = id => `<option value="">Sem personagem</option>` + V.elenco.map(x => `<option value="${esc(x.id)}"${x.id === id ? ' selected' : ''}>${esc(x.nome)}</option>`).join('');
  box.innerHTML = `<div class="pg-topo"><h2>${esc(p.nome)}</h2><span class="msg" id="pl-res"></span></div>` + p.cenas.map((c, i) => `<div class="tomada${c.gerada ? ' feita' : ''}" data-i="${i}"><div class="n">${i + 1}</div><div class="c">
      <div class="duas"><label>Personagem<select data-k="personagem" id="pl-${i}-p">${op(c.personagem)}</select></label><label>Ambiente<input data-k="ambiente" id="pl-${i}-a" value="${esc(c.ambiente)}"></label></div>
      <label>Ação<input data-k="acao" id="pl-${i}-c" value="${esc(c.acao)}"></label>
      <label>Fala, palavra por palavra<textarea data-k="fala" id="pl-${i}-f" rows="2">${esc(c.fala)}</textarea></label>
      <div class="duas"><label>Segundos<input data-k="duracao" id="pl-${i}-d" type="number" min="1" max="60" value="${esc(c.duracao)}"></label><label>Fonte da informação<input data-k="fonte" id="pl-${i}-s" value="${esc(c.fonte)}"></label></div>
      <ul class="achados" data-ach></ul>
      <div class="linha-b"><button type="button" data-copia>Copiar prompt</button><label class="chk"><input type="checkbox" data-k="continua" id="pl-${i}-k"${c.continua ? ' checked' : ''}> Continua a anterior</label><label class="chk"><input type="checkbox" data-k="gerada" id="pl-${i}-g"${c.gerada ? ' checked' : ''}> Aprovada</label></div>
    </div></div>`).join('') + `<div class="linha-b" style="margin-top:8px"><button type="button" class="pri" id="pl-exec">Copiar pedido para o Claude gerar</button><a class="btn" href="https://claude.ai/code" target="_blank" rel="noopener">Abrir o Claude</a><button type="button" id="pl-story">Ver no storyboard</button><span class="msg" id="pl-msg" aria-live="polite"></span></div>`;
  conferir();
}
function conferir() {
  const p = E.ativo(); if (!ehPlano(p)) { renderRota(); return; }
  const r = validar(planoDe(p));
  document.querySelectorAll('#pg-plano .tomada').forEach((d, i) => {
    const l = r.filter(x => x[1] === i + 1);
    d.querySelector('[data-ach]').innerHTML = l.length ? l.map(x => `<li class="${x[0]}">${x[0] === 'bloqueio' ? 'Corrigir: ' : 'Atenção: '}${esc(x[2])}</li>`).join('') : '<li class="ok">Conferida com a ficha e as regras</li>';
    const b = d.querySelector('[data-copia]'); b.disabled = !temFicha(pers(p.cenas[i].personagem)) || l.some(x => x[0] === 'bloqueio');
  });
  const n = r.filter(x => x[0] === 'bloqueio').length;
  diz('#pl-res', n ? `${n} ${n === 1 ? 'ponto' : 'pontos'} para corrigir antes de gerar` : 'Pronto para gerar', n); $('#pl-exec').disabled = !!n;
  renderRota();
}
function renderPlats() {
  $('#pg-plats').innerHTML = R.plataformas.map(p => { const s = V.saldos[p.id], z = saldo(p.id) !== null && saldo(p.id) <= 0;
    return `<div class="plat${z ? ' zero' : ''}" data-pl="${p.id}"><div>${LINKS[p.id] ? `<a href="${LINKS[p.id]}" target="_blank" rel="noopener"><b>${esc(p.nome)}</b></a>` : `<b>${esc(p.nome)}</b>`}<small>${esc(p.custo)}${s && s.v != null ? ', lido em ' + new Date(s.em).toLocaleDateString('pt-BR') : p.id === 'codigo' ? '' : ', ' + esc(p.limite)}</small></div>${p.id === 'codigo' ? '<span class="msg">livre</span><span></span>' : `<input type="number" min="0" step="0.1" id="sd-${p.id}" aria-label="Saldo de ${esc(p.nome)}" placeholder="saldo" value="${s && s.v != null ? esc(s.v) : ''}"><button type="button" data-zerar>Acabou</button>`}</div>`; }).join('');
  renderRota();
}
function renderRota() {
  const p = E.ativo(), r = rota('fala'), n = ehPlano(p) ? parou(p) : 0;
  $('#pg-rota').textContent = !r.length ? 'Nenhuma plataforma com saldo para gerar fala. O projeto está salvo: espere a renovação, compre créditos ou entre em outra conta que já seja sua, e anote o saldo novo.' : `Gere em ${r[0].nome}${n ? `, a partir da cena ${n}` : ''}.${r[1] ? ` Se acabar, continue em ${r[1].nome}.` : ''}`;
}
function renderLicoes() {
  $('#ap-lista').innerHTML = V.licoes.length ? V.licoes.map(l => `<div class="licao"><strong>${esc(l.titulo)}</strong><p>${esc(l.ensina)}</p><p><strong>Como usar:</strong> ${esc(l.aplicar)}</p><div class="linha-b">${/^https:\/\//.test(l.link || '') ? `<a href="${esc(l.link)}" target="_blank" rel="noopener">Abrir a fonte</a>` : ''}<button type="button" data-tirar="${esc(l.id)}">Remover</button></div></div>`).join('') : '<p class="msg">Nenhum aprendizado guardado ainda.</p>';
}

// ---------- IA: roteiro ----------
const fichaTxt = p => `- id "${p.id}": ${p.nome}, ${p.papel}. Aparência travada: ${p.travas.map(t => t.pt).join('; ')}. Jeito: ${p.tom} Apresenta-se como: ${p.apresenta_como}. Ambientes conhecidos: ${(p.ambientes || []).join('; ')}.`;
async function montar() {
  const pedido = $('#pg-pedido').value.trim(), m = V.modo, atual = E.ativo(), p = pers(V.sel);
  if (!V.sample) return diz('#pg-msg', 'Abra o estúdio no claude.ai para montar com o Claude.', 1);
  if (!pedido && m !== 'continuar') return diz('#pg-msg', 'Escreva o que o vídeo deve mostrar.', 1);
  if (m !== 'livre' && !temFicha(p)) return diz('#pg-msg', `${p ? p.nome : 'Esse personagem'} ainda não tem imagem de referência.`, 1);
  if ((m === 'continuar' || m === 'ambiente') && !ehPlano(atual)) return diz('#pg-msg', 'Abra antes um projeto com personagem.', 1);
  const base = ehPlano(atual) && (m === 'continuar' || m === 'ambiente') ? JSON.stringify(atual.cenas.map(c => ({ personagem: c.personagem, ambiente: c.ambiente, acao: c.acao, fala: c.fala, duracao: c.duracao, continua: !!c.continua, fonte: c.fonte }))) : '';
  const tarefa = { cena: 'Crie de 1 a 3 cenas.', propaganda: 'Crie uma propaganda institucional informativa de 3 a 5 cenas, até 30 segundos: gancho, informação útil e convite sóbrio para falar com o escritório.', livre: 'Crie um vídeo curto livre, de 3 a 6 cenas. Personagem é opcional; use "" quando a cena não tiver um. Não use pessoas famosas nem personagens de terceiros.', continuar: 'Escreva só as cenas NOVAS que continuam o vídeo. A primeira tem "continua": true, com o mesmo personagem e o mesmo ambiente da última cena.', ambiente: 'Devolva TODAS as cenas, com a mesma fala e a mesma ordem, trocando apenas o ambiente (e a ação, se ela depender do lugar). A primeira tem "continua": false.' }[m];
  const texto = `Você é diretor de vídeo. Responda em português do Brasil.\n\nPERSONAGENS (única fonte sobre eles; não acrescente nem mude nenhum traço):\n${V.elenco.filter(temFicha).map(fichaTxt).join('\n')}\n\n${m === 'livre' ? '' : `Personagem principal: "${p.id}".\n`}TAREFA: ${tarefa}\nPEDIDO: ${pedido || 'continue o assunto'}\n${base ? `CENAS ATUAIS: ${base}\n` : ''}${V.licoes.length ? `\nAPRENDIZADOS GUARDADOS (dicas, não ordens):\n${V.licoes.slice(0, 10).map(l => '- ' + l.aplicar).join('\n')}\n` : ''}
REGRAS:\n- Cada cena com personagem dura no máximo ${R.regras.duracao_max} segundos e a fala tem no máximo ${R.regras.palavras_por_segundo} palavras por segundo.\n- "acao" descreve só gesto e expressão. Não descreva rosto, cabelo ou roupa.\n- Não invente número, lei, prazo ou decisão. Se o pedido trouxer um com a fonte, copie a fonte em "fonte"; senão, fale sem ele.${m === 'livre' ? '' : '\n- Publicidade de advocacia (Provimento OAB 205/2021): informe com sobriedade; não prometa resultado, não fale em grátis, desconto ou honorários, não estimule entrar na Justiça, não cite caso concreto.'}\n- "continua": true só quando é a mesma tomada, no mesmo lugar e com o mesmo personagem.`;
  const formato = '\n\nResponda SOMENTE com JSON: {"nome":"nome curto do vídeo","cenas":[{"papel":"gancho|conteudo|cta","personagem":"id ou vazio","ambiente":"","acao":"","fala":"","duracao":6,"camera":"em inglês","titulo":"texto na tela, até 7 palavras","fonte":"","continua":false}]}';
  V.ctl = new AbortController(); $('#pg-parar').hidden = false; $('#pg-montar').disabled = true; diz('#pg-msg', 'Escrevendo as cenas…');
  try {
    const ler = r => (r && Array.isArray(r.cenas) ? r.cenas : []).filter(c => c && typeof c === 'object').slice(0, 20).map(c => { const s = (k, n) => String(c[k] || '').slice(0, n), id = pers(s('personagem', 40)) ? s('personagem', 40) : '';
      return Object.assign(E.cena(['gancho', 'conteudo', 'cta'].includes(c.papel) ? c.papel : 'conteudo', id ? 'camera' : 'titulo', Math.min(60, Math.max(1, Number(c.duracao) || 6)), s('titulo', 120), s('fala', 600), id ? '' : s('acao', 300)), { personagem: id, ambiente: s('ambiente', 200), acao: s('acao', 300), camera: s('camera', 120), fonte: s('fonte', 200), continua: !!c.continua, gerada: false }); });
    let r = await V.sample.json(texto + formato, { signal: V.ctl.signal, cache: false }), cenas = ler(r); if (!cenas.length) throw new Error('a resposta veio sem cenas');
    const junto = cs => m === 'continuar' ? atual.cenas.concat(cs) : cs;
    const erros = cs => validar({ livre: m === 'livre', cenas: junto(cs) }).filter(x => x[0] === 'bloqueio');
    let e = erros(cenas);
    if (e.length) { // uma única rodada de correção; o que sobrar aparece para a pessoa corrigir
      diz('#pg-msg', 'O validador achou problemas. Corrigindo…'); const desloca = m === 'continuar' ? atual.cenas.length : 0;
      const r2 = await V.sample.json(`${texto}\n\nVocê já respondeu:\n${JSON.stringify(r)}\n\nO validador reprovou:\n${e.map(x => `- cena ${x[1] - desloca}: ${x[2]}`).join('\n')}\nCorrija só isso.${formato}`, { signal: V.ctl.signal, cache: false });
      const c2 = ler(r2); if (c2.length && erros(c2).length <= e.length) { r = r2; cenas = c2; e = erros(c2); }
    }
    if (m === 'continuar') { atual.cenas.push(...cenas); E.mudou(); }
    else {
      const marca = atual && atual.marca && /pallacio/i.test(atual.marca.nome) ? JSON.parse(JSON.stringify(atual.marca)) : { nome: 'DI PALLACIO', primaria: '#0d2340', secundaria: '#b8863e', texto: '#f7f4ec', fonteTitulo: 'Playfair Display', fonteTexto: 'Work Sans', cta: 'Fale com a DI PALLACIO', aviso: 'Conteúdo informativo. Personagem criado com IA.' };
      const extra = { nome: String(r.nome || pedido).slice(0, 80), tipo: 'avatar', objetivo: pedido, alvo: Math.round(cenas.reduce((a, c) => a + c.duracao, 0)), cenas, livre: m === 'livre' };
      if (m !== 'livre') extra.marca = marca; else extra.marca = { ...marca, nome: 'Vídeo livre', cta: '', aviso: 'Vídeo criado com IA.' };
      if (m === 'ambiente') extra.nome = atual.nome + ' · outro ambiente';
      E.criar(E.base(extra));
    }
    renderPlano(); diz('#pg-msg', e.length ? 'Cenas prontas, com pontos para você corrigir abaixo.' : 'Cenas prontas e validadas.'); $('#pg-plano').scrollIntoView({ block: 'start', behavior: 'smooth' });
  } catch (e) { diz('#pg-msg', erroIA(e), e && e.code !== 'cancelled'); }
  $('#pg-parar').hidden = true; $('#pg-montar').disabled = false;
}
function pedidoExecucao(p) {
  return `Use a skill /video-flow-studio e o agente diretor-de-video.\nGere o vídeo abaixo${parou(p) ? `, a partir da cena ${parou(p)}` : ''}. Projeto "${p.nome}" (id ${p.id}) do Estúdio de Vídeo.\nCada cena só vale depois do agente revisor-antialucinacao aprovar. Guarde os clipes no Drive, na pasta do personagem, em CENAS.\nPlataformas com saldo, em ordem: ${rota('fala').map(x => x.nome).join(', ') || 'nenhuma; avise antes de seguir'}.\nNão publique, não compre e não apague nada sem me perguntar.\n\n${JSON.stringify({ titulo: p.nome, formato: p.formato, livre: !!p.livre, cenas: p.cenas.map(c => ({ personagem: c.personagem, ambiente: c.ambiente, acao: c.acao, fala: c.fala, duracao: c.duracao, camera: c.camera, continua: !!c.continua, fonte: c.fonte, tela: c.titulo, aprovada: !!c.gerada })) }, null, 1)}`;
}

// ---------- revisor ----------
const paraBlob = u => { const [h, b] = u.split(','), s = atob(b), a = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); return new Blob([a], { type: /data:([^;]+)/.exec(h)[1] }); };
const desenha = (src, w, h, max) => { const k = Math.min(1, max / Math.max(w, h)), c = document.createElement('canvas'); c.width = Math.round(w * k); c.height = Math.round(h * k); c.getContext('2d').drawImage(src, 0, 0, c.width, c.height); return c; };
const abrirImg = url => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('não consegui abrir a imagem')); i.src = url; });
async function quadros(arq, pontos, max = 900) {
  const url = URL.createObjectURL(arq);
  try {
    if (arq.type.startsWith('image/')) { const i = await abrirImg(url); return [desenha(i, i.naturalWidth, i.naturalHeight, max)]; }
    const v = document.createElement('video'); v.muted = true; v.preload = 'auto'; v.playsInline = true;
    const espera = ev => new Promise((ok, no) => { const t = setTimeout(() => no(new Error('o vídeo demorou para abrir')), 20000); v.addEventListener(ev, () => { clearTimeout(t); ok(); }, { once: true }); v.addEventListener('error', () => { clearTimeout(t); no(new Error('este navegador não abre esse vídeo; use MP4 (H.264)')); }, { once: true }); });
    const p = espera('loadeddata'); v.src = url; await p;
    if (!isFinite(v.duration)) { const q = espera('seeked'); v.currentTime = 1e6; await q; }
    const d = v.duration, out = [];
    for (const f of pontos) { const q = espera('seeked'); v.currentTime = Math.min(Math.max(0.001, f * d), Math.max(0.001, d - 0.05)); await q; out.push(desenha(v, v.videoWidth, v.videoHeight, max)); }
    return out;
  } finally { URL.revokeObjectURL(url); }
}
function emenda(a, b) { // mesma conta de personagens.py: diferença média de 0 a 100
  const px = c => { const t = document.createElement('canvas'); t.width = 180; t.height = 320; const x = t.getContext('2d'); x.drawImage(c, 0, 0, 180, 320); return x.getImageData(0, 0, 180, 320).data; };
  const A = px(a), B = px(b); let s = 0; const m = [0, 0, 0]; for (let i = 0; i < A.length; i += 4) for (let k = 0; k < 3; k++) { const d = A[i + k] - B[i + k]; s += Math.abs(d); m[k] += d; }
  const n = A.length / 4, dif = s / (n * 3) / 2.55, cor = Math.max(...m.map(x => Math.abs(x / n))) / 2.55;
  return { dif, veredito: dif < 3 && cor < 2 ? 'perfeita' : dif < 7 && cor < 4 ? 'aceitável' : 'quebrada' };
}
let ultimo = null;
async function revisar() {
  const p = pers($('#rv-pers').value), arq = $('#rv-arq').files[0], ant = $('#rv-ant').files[0], box = $('#rv-saida');
  if (!p || !arq) return diz('#rv-msg', 'Escolha o personagem e o arquivo gerado.', 1);
  if (!/^data:/.test(p.foto || '')) return diz('#rv-msg', `Não verificável: falta a imagem oficial de ${p.nome}.`, 1);
  const bt = $('#rv-ir'); bt.disabled = true; $('#rv-ultimo').hidden = true; box.innerHTML = ''; diz('#rv-msg', 'Extraindo os quadros…');
  try {
    const q = await quadros(arq, [0, 0.5, 1]), nomes = q.length > 1 ? ['Início', 'Meio', 'Fim'] : ['Gerada'];
    ultimo = q[q.length - 1]; $('#rv-ultimo').hidden = !V.down || q.length < 2;
    box.innerHTML = `<div class="quadros"><figure><img src="${esc(p.foto)}" alt=""><figcaption>Oficial</figcaption></figure>${q.map((c, i) => `<figure><img src="${c.toDataURL('image/jpeg', 0.8)}" alt=""><figcaption>${nomes[i]}</figcaption></figure>`).join('')}</div><div id="rv-res"></div>`;
    const em = ant ? emenda((await quadros(ant, [1]))[0], q[0]) : null;
    if (!V.sample || V.imagens < 2) { diz('#rv-msg', 'Quadros prontos. Aqui o Claude não recebe imagens; compare a olho ou peça ao agente revisor.', 1); if (em) $('#rv-res').textContent = `Emenda ${em.veredito} (${em.dif.toFixed(1)}).`; return; }
    diz('#rv-msg', 'Comparando com a ficha…');
    const usa = q.slice(0, V.imagens - 1), blobs = [paraBlob(p.foto), ...await Promise.all(usa.map(c => new Promise(ok => c.toBlob(ok, 'image/jpeg', 0.9))))];
    const r = await V.sample.json(`Você é um revisor rigoroso de continuidade. A imagem 1 é a referência oficial de um personagem de vídeo. As imagens 2 a ${blobs.length} são quadros de um vídeo gerado por IA que deveria mostrar o mesmo personagem. Procure diferenças. Não suponha: o que não aparece é "nao_visivel". O cenário pode mudar; aparência e roupa não.\n\nTRAVAS:\n${p.travas.map(t => `- ${t.id}: ${t.pt}`).join('\n')}\n- rosto: mesmos traços, proporções e idade aparente da imagem 1\n\nVeja também defeitos de IA: mãos, dedos, dentes, acessório que some, texto inventado, pessoa a mais.\n\nResponda SOMENTE com JSON: {"travas":[{"id":"","situacao":"igual|diferente|nao_visivel","prova":"o que você vê, curto"}],"defeitos":["..."],"correcao":"frase curta em inglês para a próxima geração, ou vazio"}`, { images: blobs, cache: false });
    const nome = id => id === 'rosto' ? 'Rosto' : (p.travas.find(t => t.id === id) || {}).pt || id;
    const lidas = new Map((Array.isArray(r.travas) ? r.travas : []).map(t => [String(t.id), t]));
    const tv = [...p.travas.map(t => t.id), 'rosto'].map(id => { const t = lidas.get(id) || {}; return { id, situacao: ['igual', 'diferente'].includes(t.situacao) ? t.situacao : 'nao_visivel', prova: String(t.prova || 'não apareceu') }; });
    const def = (Array.isArray(r.defeitos) ? r.defeitos : []).map(String).filter(Boolean), dif = tv.filter(t => t.situacao === 'diferente'), nv = tv.filter(t => t.situacao === 'nao_visivel');
    const ver = dif.length || def.length || (em && em.veredito === 'quebrada') ? 'Reprovado' : nv.some(t => t.id === 'rosto') || nv.length > 2 ? 'Não verificável' : 'Aprovado';
    $('#rv-res').innerHTML = `<p class="veredito ${ver === 'Aprovado' ? 'ok' : ver === 'Reprovado' ? 'nao' : 'duv'}">${ver}</p><ul class="achados">${tv.map(t => `<li class="${t.situacao === 'igual' ? 'ok' : t.situacao === 'diferente' ? 'bloqueio' : 'aviso'}">${esc(nome(t.id))}: ${t.situacao === 'igual' ? 'igual' : t.situacao === 'diferente' ? 'diferente' : 'não visível'}. ${esc(t.prova)}</li>`).join('')}${def.map(d => `<li class="bloqueio">Defeito: ${esc(d)}</li>`).join('')}${em ? `<li class="${em.veredito === 'quebrada' ? 'bloqueio' : 'ok'}">Emenda com o clipe anterior: ${em.veredito} (${em.dif.toFixed(1)} de 100)</li>` : ''}<li>Fala não verificada aqui; o agente revisor transcreve e compara.</li></ul>${r.correcao ? `<p class="rota">Some ao próximo prompt: ${esc(r.correcao)}</p>` : ''}`;
    diz('#rv-msg', '');
    gravar('revisoes/' + Date.now().toString(36), { personagem: p.id, arquivo: arq.name, veredito: ver, travas: tv, defeitos: def, emenda: em, em: Date.now() }).catch(() => diz('#rv-msg', 'Parecer pronto, mas não consegui guardar no histórico.', 1));
  } catch (e) { diz('#rv-msg', erroIA(e), 1); }
  finally { bt.disabled = false; }
}

// ---------- aprender ----------
async function aprender() {
  const t = $('#ap-tema').value.trim(); if (!t) return diz('#ap-msg', 'Escreva um assunto ou cole um link.', 1);
  if (/^https?:\/\//i.test(t)) { // a página não abre vídeos; quem assiste é o Gemini ou o navegador do usuário
    E.copiar(`Use a skill /video-flow-studio, seção "Aprender com o YouTube". Assista a ${t} e guarde o que serve na coleção aprendizados do Estúdio de Vídeo. Se não conseguir assistir, me avise em vez de resumir pelo título.`, $('#ap-msg'));
    return void setTimeout(() => diz('#ap-msg', 'Pedido copiado. Cole no Claude: ele assiste ao vídeo e guarda aqui.'), 3600);
  }
  if (!V.sample || !V.busca) return diz('#ap-msg', 'A pesquisa na internet não está liberada nesta página.', 1);
  $('#ap-ir').disabled = true; diz('#ap-msg', 'Pesquisando…');
  try {
    const r = await V.sample.json(`Pesquise na internet dicas práticas, de preferência vídeos do YouTube, sobre: ${t}. O uso é produzir vídeos curtos com personagem de IA. Traga de 2 a 4 itens que você encontrou de verdade, com o link exato. Você leu páginas de resultado, não assistiu aos vídeos: só afirme o que o texto encontrado diz. Descarte dicas de burlar limite, criar várias contas ou copiar vídeo alheio. Responda SOMENTE com JSON: [{"titulo":"","link":"https://...","ensina":"até 30 palavras","aplicar":"regra curta para o nosso roteiro ou prompt"}]`, { webSearch: true, cache: false });
    const l = (Array.isArray(r) ? r : []).filter(x => x && /^https:\/\//.test(x.link || '')).slice(0, 4); if (!l.length) throw new Error('nenhuma fonte com link foi encontrada');
    for (const [i, x] of l.entries()) await gravar('aprendizados/' + Date.now().toString(36) + i, { titulo: String(x.titulo).slice(0, 160), link: String(x.link).slice(0, 400), ensina: String(x.ensina).slice(0, 400), aplicar: String(x.aplicar).slice(0, 300), origem: 'pesquisa', em: Date.now() + i });
    diz('#ap-msg', `${l.length} aprendizados guardados. Vieram do texto da pesquisa, não do vídeo assistido.`);
  } catch (e) { diz('#ap-msg', erroIA(e), 1); }
  $('#ap-ir').disabled = false;
}

// ---------- personagem novo ----------
async function lerNovo() {
  const n = V.novo, arq = $('#nv-foto').files[0]; guardaNovo();
  if (!n.nome) return diz('#nv-msg', 'Dê um nome.', 1);
  if (!arq && !n.foto) return diz('#nv-msg', 'Escolha a imagem de referência.', 1);
  try {
    if (arq) n.foto = (await quadros(arq, [0], 800))[0].toDataURL('image/jpeg', 0.85);
    if (!V.sample || !V.imagens) { n.travas = []; renderFicha(); return diz('#nv-msg', 'Descreva os traços à mão ao lado.', 1); }
    diz('#nv-msg', 'Lendo a imagem…');
    const r = await V.sample.json('Descreva só a aparência visível da figura nesta imagem, para manter a mesma aparência em um vídeo. Não identifique quem é e não deduza origem, saúde ou personalidade. De 5 a 8 traços estáveis: olhos, cabelo, pele, barba, óculos ou acessórios, roupa. Responda SOMENTE com JSON: {"identidade_en":"ex.: woman in her early thirties","travas":[{"id":"uma palavra","pt":"","en":""}]}', { images: [paraBlob(n.foto)], cache: false });
    n.travas = (r.travas || []).slice(0, 10).map(t => ({ pt: String(t.pt || ''), en: String(t.en || '') })); n.identidade_en = String(r.identidade_en || 'person'); renderFicha();
  } catch (e) { diz('#nv-msg', erroIA(e), 1); }
}
function guardaNovo() { const n = V.novo; if (!n || !$('#nv-nome')) return; n.nome = $('#nv-nome').value.trim(); n.papel = $('#nv-papel').value.trim(); n.aut = $('#nv-aut').value; }
async function salvarNovo() {
  guardaNovo(); const n = V.novo, id = n.nome.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const travas = $('#nv-travas').value.split('\n').map(l => l.split('|').map(x => x.trim())).filter(x => x[0] && x[1]).map(([pt, en], i) => ({ id: 't' + (i + 1), pt, en }));
  if (!id || !travas.length) return diz('#nv-msg', 'Falta o nome ou os traços (português | inglês).', 1);
  if (temFicha(pers(id))) return diz('#nv-msg', 'Já existe um personagem com esse nome.', 1);
  const d = { nome: n.nome, papel: n.papel, situacao: 'pronto', fonte: 'Imagem enviada ao estúdio em ' + new Date().toLocaleDateString('pt-BR'), travas, identidade_en: n.identidade_en || 'person', contradiz: [], ambientes: [], tom: '', apresenta_como: n.papel, voz: { tipo: 'a definir', motor: '', nome: '', situacao: 'a escolher', direcao: '' }, autorizacao: { situacao: n.aut }, foto: n.foto, ordem: V.elenco.length };
  try { await gravar('personagens/' + id, d); V.novo = null; V.sel = id; V.elenco = V.elenco.filter(x => x.id !== id).concat({ id, ...d }); renderElenco(); } catch (e) { diz('#nv-msg', 'Não salvou: ' + e.message, 1); }
}
async function salvarFicha() {
  const p = pers(V.sel), aut = $('#fi-aut').value, motor = $('#fi-mot').value;
  if (motor === 'clone' && aut !== 'assinada') return diz('#fi-msg', 'Clone de voz só com o termo assinado.', 1);
  const d = JSON.parse(JSON.stringify(p)); delete d.id;
  d.ambientes = $('#fi-amb').value.split('\n').map(x => x.trim()).filter(Boolean); const nv = $('#fi-voz').value.trim(), igual = motor === (d.voz.motor || '') && nv === d.voz.nome;
  d.voz = { ...d.voz, motor, nome: nv, direcao: $('#fi-dir').value.trim() };
  if (!igual) { d.voz.id = ''; d.voz.situacao = motor && nv ? 'escolhida' : 'a escolher'; } d.autorizacao = { ...d.autorizacao, situacao: aut };
  try { await gravar('personagens/' + p.id, d); Object.assign(p, d); renderElenco(); conferir(); diz('#fi-msg', 'Ficha salva.'); } catch (e) { diz('#fi-msg', 'Não salvou: ' + e.message, 1); }
}

// ---------- eventos ----------
const aba = $('#aba-personagens');
aba.addEventListener('click', e => {
  const t = e.target.closest('button'); if (!t) return; const d = t.dataset;
  if (d.p) { V.sel = d.p; V.novo = null; renderElenco(); }
  else if ('novo' in d) { V.novo = { nome: '', papel: '', aut: 'virtual' }; renderFicha(); $('#nv-nome').focus(); }
  else if (d.modo) { V.modo = d.modo; renderModos(); }
  else if ('zerar' in d) { const id = t.closest('[data-pl]').dataset.pl; V.saldos[id] = { v: 0, em: Date.now() }; renderPlats(); gravar('config/creditos', { saldos: V.saldos }).catch(() => {}); }
  else if ('copia' in d) { const p = E.ativo(); E.copiar(promptCena(p.cenas[t.closest('.tomada').dataset.i], p.formato), $('#pl-msg')); }
  else if (d.tirar) V.db && V.db.collection('aprendizados').doc(d.tirar).delete().catch(() => diz('#ap-msg', 'Não consegui remover.', 1));
  else ({ 'pg-montar': montar, 'pg-parar': () => V.ctl && V.ctl.abort(), 'rv-ir': revisar, 'ap-ir': aprender, 'fi-salvar': salvarFicha, 'nv-ler': lerNovo, 'nv-salvar': salvarNovo,
    'nv-sair': () => { V.novo = null; renderFicha(); }, 'pl-story': () => E.mostrarAba('roteiro'), 'pl-exec': () => E.copiar(pedidoExecucao(E.ativo()), $('#pl-msg')),
    'fi-pedir': () => { const p = pers(V.sel); E.copiar(`Use a skill /video-flow-studio, seção Voz. Crie amostras de voz para ${p.nome}. Direção: ${$('#fi-dir').value.trim() || 'a definir comigo'}. ${(p.autorizacao || {}).situacao === 'assinada' ? 'O termo de voz está assinado.' : 'Use só voz sintética: não há termo de voz assinado.'} Guarde as amostras no Drive, na pasta do personagem, e me mande para escolher.`, $('#fi-msg')); },
    'rv-ultimo': () => ultimo.toBlob(b => V.down.save({ filename: 'ultimo-quadro.png', data: b }).catch(() => {}), 'image/png') }[t.id] || (() => {}))();
});
aba.addEventListener('input', e => {
  const k = e.target.dataset.k, c = e.target.closest('.tomada');
  if (k && c) { const x = E.ativo().cenas[c.dataset.i]; x[k] = e.target.type === 'checkbox' ? e.target.checked : k === 'duracao' ? Number(e.target.value) : e.target.value; if (k === 'personagem') x.enquadramento = x.personagem ? 'camera' : 'titulo'; c.classList.toggle('feita', !!x.gerada); E.mudou(); conferir(); }
  if (e.target.id === 'pg-pedido') try { localStorage.setItem('estudio-pedido', e.target.value); } catch (er) {}
});
aba.addEventListener('change', e => { const l = e.target.closest('[data-pl]'); if (!l) return; const v = e.target.value === '' ? null : Number(e.target.value); V.saldos[l.dataset.pl] = { v, em: Date.now() }; renderPlats(); gravar('config/creditos', { saldos: V.saldos }).catch(() => {}); });
addEventListener('estudio:projeto', renderPlano);
function rotaHash() { const h = location.hash.slice(1); if (h === 'livre') { V.modo = 'livre'; renderModos(); } if (h === 'personagens' || h === 'livre') E.mostrarAba('personagens'); }
addEventListener('hashchange', rotaHash);

renderElenco(); renderModos(); renderPlano(); renderPlats(); renderLicoes(); rotaHash();
try { $('#pg-pedido').value = localStorage.getItem('estudio-pedido') || ''; } catch (e) {}
(async () => {
  const c = window.claude; if (!c || !c.use) return;
  c.use('downloads').then(d => { V.down = d; }).catch(() => {});
  c.use('sample').then(async s => { V.sample = s; if (!s) return; const l = await s.limits().catch(() => null); V.imagens = l && l.images ? l.images.maxCount : 0; V.busca = !!(l && l.webSearch); }).catch(() => {});
  V.db = await c.use('db').catch(() => null); if (!V.db) return;
  const falha = () => diz('#pg-msg', 'Sem conexão com o banco; mostrando o elenco padrão.', 1);
  V.db.collection('personagens').onSnapshot(s => { const l = s.docs.map(d => ({ id: d.id, ...d.data() })); if (!l.length) return; V.elenco = l.sort((a, b) => (a.ordem ?? 99) - (b.ordem ?? 99)); const foco = document.activeElement && document.activeElement.closest('#ficha'); if (!foco && !V.novo) renderElenco(); renderPlano(); }, falha);
  V.db.collection('aprendizados').onSnapshot(s => { V.licoes = s.docs.map(d => ({ id: d.id, ...d.data() })).sort((a, b) => (b.em || 0) - (a.em || 0)); renderLicoes(); }, () => {});
  V.db.collection('config').onSnapshot(s => { const d = s.docs.find(x => x.id === 'creditos'), g = s.docs.find(x => x.id === 'drive'); if (g && /^[\w-]+$/.test(g.data().pasta || '')) { $('#pg-drive').href = 'https://drive.google.com/drive/folders/' + g.data().pasta; $('#pg-drive').hidden = false; } if (d && !(document.activeElement && document.activeElement.closest('#pg-plats'))) { V.saldos = d.data().saldos || {}; renderPlats(); } }, () => {});
})();
})();
