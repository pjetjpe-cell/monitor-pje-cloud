---
name: gav-liminar
description: Fluxo da liminar (suspensão de parcelas) contra a GAV, do PJe ao cliente — baixa a decisão no PJe, confere que ela SUSPENDE as parcelas, gera o Termo de Recebimento de Taxa Operacional (2/3 ou 0,5 do salário mínimo, 24 horas) e prepara o e-mail "LIMINAR" ao cliente com o termo, a decisão e a frase padrão de tranquilização. Rascunho por padrão; envio só com ordem expressa. Use quando o usuário disser "saiu a liminar", "gera a taxa", "faz o termo da taxa operacional", "manda a decisão e a taxa para o cliente", "comunica a liminar ao cliente", "a decisão suspendeu as parcelas".
---

# Liminar → taxa operacional → e-mail ao cliente

Aprendido do vídeo "liminar, geração de taxa e email" (07/12/2026). Passo a passo
com o que aparece em cada tela: `references/fluxo-video-07-12.md`. A frase do
e-mail e suas variações: `references/frases.md`.

Este fluxo fala com o **CLIENTE**. A comunicação da decisão à **GAV** (Modelo 02) e
a cobrança após ordem são da skill `gav-enviador-email`; não misture.

## Regras que não se negociam

1. **A taxa só nasce da suspensão.** O termo só sai se a decisão do processo
   *daquele cliente* defere a suspensão das parcelas/encargos. Parcelamento de
   custas **não** é suspensão e não gera a taxa; tutela indeferida, nem pensar.
   A ferramenta recusa; se o usuário insistir, a pergunta é: "você confirma que a
   decisão de suspensão já foi proferida neste processo?".
2. **Número do processo = o do cliente.** Decisão de outro NPU reprova.
3. **A fração vem da procuração do cliente** (2/3 ou 0,5 do salário mínimo; êxito
   15% ou 23%). Se a procuração não estiver à mão, pergunte; nunca presuma.
4. **Salário mínimo vigente** (2026: R$ 1.621,00; ao virar o ano, conferir o
   novo). Taxa = fração × salário mínimo, centavo arredondado para cima no meio.
5. **O termo não leva CPF** (ordem do usuário em 07/12/2026) e não sai com campo
   em branco.
6. **Rascunho por padrão.** Mensagem ao cliente só é enviada com ordem expressa
   ("pode enviar"). "Faz", "prepara" ⇒ rascunho. SENT só vale depois de relido.
7. **Só o que a decisão diz.** Sem multa no e-mail se a decisão não fixou multa
   ("multa diária pedida pela autora não foi apreciada" é o aviso comum). Nada de
   prazo de citação inventado: o texto padrão fala em "tempinho", não em data.
8. **Dados de cobrança fora do repositório** (público): quem recebe, CNPJ e chave
   PIX ficam no arquivo privado do Drive "GAV liminar e taxa - dados privados.json"
   (conta pjetjpe). O repositório nunca recebe nome de cliente nem chave PIX.

## Rotina

1. **Achar a decisão.** PJe logado (tela "Consulta processos") → processo →
   autos digitais → movimento da tutela (ex.: "Concedida em parte a Antecipação
   de Tutela") → abrir a *Decisão*. A Consulta Pública não serve aqui: precisa da
   tela logada. Pop-up bloqueado: "Sempre permitir pop-ups de pje.cloud.tjpe.jus.br".
2. **Baixar o PDF** (ícone de download → "Confirma o download do documento?" OK).
   O arquivo vem como `<NPU>-<id>-decisao.pdf`; a **1ª página é a capa com o valor
   da causa**, pedido de liminar, gratuidade e advogados — aproveite o valor da causa.
3. **Conferir e gerar o termo** (cliente, vara e fração são seus; o resto sai da decisão):
   ```bash
   cd ferramentas
   python3 -m gav.taxa conferir DECISAO.pdf --npu <NPU>          # APROVADO/REPROVADO
   python3 -m gav.taxa termo DECISAO.pdf --cliente "NOME" --npu <NPU> \
       --vara "1ª Vara Cível da Comarca de Ipojuca/PE" --fracao 2/3 \
       [--exito 23] --recebedor recebedor.json --saida TERMO_RECEBIMENTO_TAXA_OPERACIONAL_NOME.html --pdf
   ```
   `recebedor.json` (nome, qualificacao, cnpj, pix) vem do arquivo privado do Drive.
   Sem Chromium: Imprimir → Salvar como PDF. O gerador em artefato do Claude (o
   usado no vídeo) faz o mesmo; vale o que passar na conferência.
4. **Ler os AVISOS** da conferência (custas, multa, outros NPUs na decisão) e o
   PDF gerado: cliente, NPU, vara, data da decisão, valor e extenso.
5. **Rascunho do e-mail ao cliente** (Gmail da Di PALLACIO): assunto `LIMINAR`;
   corpo = frase padrão de `references/frases.md`; anexos = **termo PDF + decisão
   PDF** (nessa ordem; nome do arquivo sem CPF). Destinatário = o e-mail do cliente
   (de fonte: cadastro/WhatsApp), nunca presumido. `create_draft` → `get_draft`.
6. **Parar e mostrar**: destinatário, assunto, corpo, anexos, valor da taxa e fração.
   Enviar só com "pode enviar" → `send_message` com o `draftId` → `get_message`
   (rótulo SENT, anexos iguais).
7. **Arquivar** (se o usuário mandar): termo e decisão na pasta do cliente em
   CLIENTES; relistar.

## Devolva

```
CLIENTE / NPU / VARA / DATA DA DECISÃO
SUSPENDE PARCELAS: sim (trecho) · CUSTAS PARCELADAS: sim/não · MULTA: consta/não
FRAÇÃO (fonte: procuração/ordem) · SM · TAXA R$ · ÊXITO %
TERMO: arquivo · DECISÃO: arquivo · VALOR DA CAUSA (capa do PDF)
E-MAIL: MINUTA / DRAFT confirmado / SENT confirmado · destinatário · anexos
```

## Ferramentas e testes

`ferramentas/gav/taxa.py` (valor, conferir, termo) · `python3 ferramentas/testes/test_taxa.py`.
Agente: `.claude/agents/gav-liminar-taxa.md` · Antigravity: `.agent/workflows/gav-liminar.md`.
