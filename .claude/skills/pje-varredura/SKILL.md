---
name: pje-varredura
description: Varredura da Consulta Pública do PJe (Ipojuca, ações contra a GAV) pela nuvem, sem login e sem o PC do escritório, e ativador de atualização processual — lista por advogado e vara, liminar deferida ou não, custas, citação com prazo de revelia, contestação sem réplica e aguardando julgamento. Salva a base e a planilha no Drive privado. Use quando o usuário disser "varre o PJe", "processos protocolados neste mês", "tem liminar?", "quais já foram citados", "prazo de revelia", "falta réplica", "atualiza a base de processos" ou "ativador processual".
---

# Varredura PJe + ativador de atualização processual

Nasceu em 30/11/2026. Responde: quais processos cada advogado protocolou no período, em que vara
(1ª/2ª), se houve liminar, em que fase cada um está e o que fazer agora. Roda sem o Desktop Commander.
A skill `pje-consulta` continua valendo para a checagem semanal pelo PC do escritório.

## O que NUNCA fazer
- Pedir senha ou certificado do PJe; assinar ou protocolar ato é sempre do usuário.
- Pôr nome de cliente, número de processo ou texto de decisão no repositório (é **público**). `varredura.json`,
  `docs.json`, `estados.json` e a planilha ficam no Drive privado (conta pjetjpe@gmail.com, pasta CLAUDE).
- Inventar movimentação, citação, prazo ou liminar: se não leu, diz que não leu.

## Passo a passo
```bash
cd ferramentas/pje/nuvem   # rodar num diretório de trabalho fora do repositório, ou apagar a saída depois
node varrer.mjs 01/11/2026 30/11/2026 \
  --adv "Gilzielle Veloso=55134,Weiden Dutra=63351,Luan Victor=64995" \
  --extra "Gilzielle Veloso=<nº de processo antigo que deve entrar>"     # opcional
node docs.mjs                                                    # inteiro teor de despachos e decisões
node ../ativador.mjs --varredura varredura.json --docs docs.json --saida estados.json
python3 planilha.py estados.json planilha.xlsx --titulo "Ipojuca x GAV (nov-2026)"
```
`varrer.mjs` e `docs.mjs` retomam de onde pararam (se cair, rode de novo). Demora ~1 a 1,5 h por 25 processos
(6–8 s entre consultas). Rode em segundo plano e acompanhe.

Depois: subir `planilha.xlsx` (vira Google Sheets) e um JSON único com
`{estados, varredura, decisoes_inteiro_teor}` na pasta CLAUDE do Drive; **ler a planilha de volta** para
conferir. Mandar ao usuário só o resumo.

## O que o ativador diz (`ferramentas/pje/estagio.mjs`, testes em `ferramentas/testes/test_estagio.mjs`)
Fase: inicial aguardando decisão · emenda da inicial · citação em curso · citada com prazo de contestação
correndo · contestado sem réplica · réplica feita · conclusos para julgamento · desistência aguardando
homologação · sentenciado · arquivado. Mais: liminar (deferida / em parte / indeferida / sem decisão),
custas, citação (expedida, mandado devolvido, citação expressa), **prazo de revelia = 15 dias úteis**
(CPC 335, 219 e 224: não conta o dia do evento; pula fim de semana, feriados nacionais e o recesso de
20/12 a 20/01), contestação, réplica, próxima providência e alertas (conclusos há mais de 30 dias sem
decisão, emenda determinada, vício de procuração apontado pelo juiz).
O prazo é **estimativa**: feriado local e a data real da juntada do mandado mudam o resultado — conferir.

## Limites que o usuário precisa saber
- A Consulta Pública **não mostra guia, boleto nem comprovante de custas**. "Boleto disponível / custas pagas"
  só se confirma na tela logada ("Guias/Custas") — pelo PC do escritório (Desktop Commander) ou por print.
  O ativador só informa o que o juiz escreveu (pediu prova de hipossuficiência, deferiu parcelamento, mandou recolher).
- Só aparecem processos em que o advogado consta como representante.
- Segredo de justiça não aparece.
- Processos do Pitangui correm no TJRN (outro sistema): não entram nesta varredura.

## Armadilhas já pagas
- O proxy rejeita `;jsessionid=` na URL: `lib.mjs` reescreve a URL.
- O desafio AWS WAF exige o host `*.token.awswaf.com` liberado no ambiente; ritmo rápido faz o WAF devolver 202.
- **Campo da letra da OAB: deixar vazio.** Com "D" a busca do Weiden dava timeout em todas as tentativas; sem a letra, funcionou.
- Busca por OAB traz também processos de outros foros (Juizados, Olinda...): filtrar por jurisdição e por GAV no polo passivo.
- Em cada falha, abrir contexto novo do navegador antes de repetir.
- Texto de decisão abre em `documentoSemLoginHTML.seam` clicando em "VISUALIZAR DOCUMENTOS" (abre aba nova).
