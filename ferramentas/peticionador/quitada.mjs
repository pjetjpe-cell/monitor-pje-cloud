#!/usr/bin/env node
/**
 * Inicial de COTA QUITADA pelo Peticionador GAV v5.1 (aba "Inicial Cota Quitada"),
 * sem alterar o modelo: preenche o painel, aplica os dados com qiaAplicar (a mesma
 * rotina do "Modo IA", mas com os dados já conferidos por nós), corrige o que o
 * mapeamento por contexto erra e imprime como "Imprimir / Salvar PDF".
 *
 * Uso: node quitada.mjs <peticionador.html> <caso.json> <saida.pdf>
 * caso.json (fica na pasta do cliente, nunca aqui):
 *   extrato   texto do 03 EXTRATO (os valores só entram se estiverem nele)
 *   o         campos do QIA_SCHEMA (nome, cpf, nome2, cpf2, endereco, venda, bloco,
 *             apto, cota, valorRecebido, valorExtenso, dataBase, dataQuitacao,
 *             nparcCustas, danosMorais...). Campo sem fonte: deixe vazio.
 *   trocas    [[trecho, novo], ...] — cada trecho tem de existir na peça visível
 *   tabelaContrato  texto para a célula "Contrato/proposta" quando o nº não consta
 *   valorCausa {valor, extenso} — opcional; padrão = valorRecebido (modelo: + danos morais)
 *   cidade, data  — assinatura ("Ipojuca/PE", "16 de dezembro de 2026")
 *
 * Regra do escritório (16/12/2026): qualificação que não consta de documento
 * (nacionalidade, estado civil, profissão, RG) NÃO vai à peça — o marcador e a
 * vírgula somem, e a lista do que foi omitido sai no console para ser dita no chat.
 * Bloco D (notificação), B, C, F e o Modo Rilson ficam desligados: cada um afirma
 * um fato que exige prova na pasta. Custas: sempre parcelamento (bloco A).
 */
import { createRequire } from 'node:module'; import fs from 'node:fs';
const require=createRequire(import.meta.url); const {chromium}=require('playwright');
const [,,html,casoArq,saida]=process.argv; const c=JSON.parse(fs.readFileSync(casoArq,'utf8'));
const b=await chromium.launch(); const p=await b.newPage(); p.on('dialog',d=>d.accept());
p.on('pageerror',e=>console.error('ERRO NA PÁGINA:',e.message));
await p.goto('file://'+html); await p.waitForTimeout(1500);
const log=await p.evaluate((c)=>{
  switchTab('quitada');
  const set=(id,v)=>{const e=document.getElementById(id); e.value=v; e.dispatchEvent(new Event('input',{bubbles:true})); e.dispatchEvent(new Event('change',{bubbles:true}));};
  set('advQuitada','5'); set('q_nparc','6'); set('q_danos','10.000,00');
  ['q_bB','q_bC','q_bD','q_bF','q_rilson','q_bG','q_bH','q_bI','q_bJ','q_bK','q_bRESP'].forEach(id=>{const e=document.getElementById(id); if(e&&e.checked){e.checked=false; e.dispatchEvent(new Event('change',{bubbles:true}));}});
  ['q_bA','q_bE'].forEach(id=>{const e=document.getElementById(id); if(e&&!e.checked){e.checked=true; e.dispatchEvent(new Event('change',{bubbles:true}));}});
  document.getElementById('qia_txt').value=c.extrato;
  qiaAplicar(c.o);
  const a2=document.getElementById('q_autor2'); if(!a2.checked){a2.checked=true; a2.dispatchEvent(new Event('change',{bubbles:true}));}
  renderQuitada();
  return document.getElementById('qia_log').innerText;
},c);
console.log('LOG:',log);
await p.evaluate((c)=>{
  const body=document.getElementById('petBodyQuitada');
  const sp=(id,v)=>{const e=document.getElementById(id); if(e) e.textContent=v;};
  sp('qCidadeAss',c.cidade||'Ipojuca/PE'); sp('q_dataass',c.data);
  // concordância: advogada e dois autores
  const w=document.createTreeWalker(body,NodeFilter.SHOW_TEXT);
  const falhas=[];
  for(const [de,para] of c.trocas){ let k=0; const w2=document.createTreeWalker(body,NodeFilter.SHOW_TEXT);
    for(let n;(n=w2.nextNode());){ if(n.nodeValue.includes(de) && n.parentElement.offsetParent!==null){ n.nodeValue=n.nodeValue.split(de).join(para); k++; } }
    if(!k){ // trecho partido entre marcadores amarelos: desembrulha os span.B do elemento e troca
      for(const el of body.querySelectorAll('p,td,li')){
        if(el.offsetParent===null || !el.textContent.includes(de)) continue;
        el.querySelectorAll('span.B').forEach(sp=>sp.replaceWith(document.createTextNode(sp.textContent)));
        el.normalize();
        const w3=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);
        for(let n;(n=w3.nextNode());){ if(n.nodeValue.includes(de)){ n.nodeValue=n.nodeValue.split(de).join(para); k++; } }
      } }
    if(!k) falhas.push(de); }
  body.querySelectorAll('td span.B').forEach(e=>{ if(e.textContent.trim()==='[Nº]' && e.offsetParent!==null) e.textContent=c.tabelaContrato; });
  return falhas;
},c).then(f=>{ if(f.length) console.error('TROCAS NÃO APLICADAS:\n'+f.join('\n')); });
await p.evaluate((c)=>{
  const body=document.getElementById('petBodyQuitada'); const vis=e=>e.offsetParent!==null;
  // quadro-resumo: sem contagem de parcelas (o demonstrativo só mostra as 3 últimas)
  for(const td of body.querySelectorAll('td')){ if(!vis(td)) continue;
    for(const sp of td.querySelectorAll('span.B')){ const nx=sp.nextSibling;
      if(nx && nx.nodeType===3 && nx.nodeValue.startsWith(' parcelas pagas, saldo zero')){ nx.nodeValue=nx.nodeValue.replace(' parcelas pagas, saldo zero, ','saldo zero, '); sp.remove(); } } }
  for(const b of body.querySelectorAll('p b')){ if(vis(b) && /parcelas pagas$/.test(b.textContent.trim()) && b.closest('p').textContent.includes('3 - Quitada')){
    const pv=b.previousSibling, nx=b.nextSibling; if(pv&&pv.nodeType===3) pv.nodeValue=pv.nodeValue.replace(/, registra $/,', registra '); if(nx&&nx.nodeType===3) nx.nodeValue=nx.nodeValue.replace(/^, percentual/,'percentual'); b.remove(); } }
  if(c.valorCausa) for(const pp of body.querySelectorAll('p')){ if(vis(pp) && pp.textContent.startsWith('Atribui-se à causa')){
    const b=pp.querySelector('b'); if(b) b.textContent='R$ '+c.valorCausa.valor+' ('+c.valorCausa.extenso+')'; } }
},c);
const omitidos = await p.evaluate(()=>{
  const body=document.getElementById('petBodyQuitada'); const fora=[];
  const QUAL=/^\[(nacionalidade|estado civil|profissão|RG \/ ÓRGÃO-UF)( 2)?\]$/;
  body.querySelectorAll('span.B').forEach(sp=>{ const t=sp.textContent.trim(); if(!QUAL.test(t) || sp.offsetParent===null) return;
    fora.push(t); let no=sp; while(no.parentElement && /^(B|STRONG|EM|I)$/.test(no.parentElement.tagName) && no.parentElement.textContent.trim()===t) no=no.parentElement;
    const pv=no.previousSibling, nx=no.nextSibling;
    if(/^\[RG/.test(t) && pv && pv.nodeType===3) pv.nodeValue=pv.nodeValue.replace(/portador\(a\) da cédula de identidade nº\s*$/,'');
    if(nx && nx.nodeType===3) nx.nodeValue=nx.nodeValue.replace(/^,\s*/,'');
    const pai=no.parentElement; no.remove();
    // marcador opcional embrulhado com a própria vírgula (span.q-opc*): some o embrulho inteiro
    if(pai && pai!==body && /^[\s,;]*(portador\(a\) da cédula de identidade nº)?[\s,;]*$/.test(pai.textContent)) pai.remove(); });
  // sobra de pontuação repetida (", , ,") vira uma vírgula só
  const w=document.createTreeWalker(body,NodeFilter.SHOW_TEXT); for(let n;(n=w.nextNode());) n.nodeValue=n.nodeValue.replace(/,(\s*,)+/g,',');
  return fora; });
if(omitidos.length) console.log('OMITIDO DA QUALIFICAÇÃO (sem documento): '+omitidos.join(', '));
fs.writeFileSync(saida.replace(/\.pdf$/,'.txt'), await p.evaluate(()=>document.getElementById('petBodyQuitada').innerText));
await p.emulateMedia({media:'print'});
await p.pdf({path:saida,format:'A4',printBackground:true,preferCSSPageSize:true});
await b.close();
