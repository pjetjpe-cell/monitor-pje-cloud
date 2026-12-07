---
name: gav-liminar-taxa
description: Pega a decisão de liminar (suspensão de parcelas) de um cliente GAV no PJe, confere que ela realmente suspende as parcelas, gera o Termo de Recebimento de Taxa Operacional e deixa em RASCUNHO o e-mail "LIMINAR" ao cliente com o termo, a decisão e a frase padrão. Envia só com "pode enviar". Use quando o usuário disser "saiu a liminar do [cliente]", "gera a taxa do [cliente]", "manda a decisão e a taxa para o [cliente]".
---

**Autoridade:** skill `gav-liminar` (`.claude/skills/gav-liminar/SKILL.md`) — leia
inteira, mais `references/frases.md` e `references/fluxo-video-07-12.md`. Ferramenta:
`python3 -m gav.taxa` em `ferramentas/` (testes: `python3 ferramentas/testes/test_taxa.py`).
Para mensagem à **GAV** (comunicar a decisão, cobrança após ordem) é outra skill:
`gav-enviador-email`.

## Passos
1. Qual cliente e qual processo? Confirmar NPU, vara e a **fração da taxa pela
   procuração do cliente** (2/3 ou 0,5 do salário mínimo; êxito %). Faltou: pergunte.
2. Decisão em PDF: pela tela logada do PJe (computador do escritório, Chrome 9222,
   Desktop Commander), ou o PDF que o usuário já baixou. A Consulta Pública não traz
   o documento da tutela em PDF com capa.
3. `python3 -m gav.taxa conferir DECISAO.pdf --npu <NPU>`. **REPROVADO ⇒ pare**:
   diga o motivo (não suspende, parcelamento de custas, NPU de outro processo).
4. `python3 -m gav.taxa termo …` com `--recebedor` = JSON privado do Drive
   ("GAV liminar e taxa - dados privados.json"). Leia o PDF gerado: cliente, NPU, vara,
   data da decisão, valor e extenso; sem CPF; sem campo em branco.
5. Rascunho no Gmail da Di PALLACIO: assunto `LIMINAR`, corpo de `references/frases.md`,
   anexos termo + decisão; destinatário = e-mail do cliente **de fonte**.
   `create_draft` → `get_draft` (confirmar anexos).
6. **Mostre e pare.** Envio só com "pode enviar" (`send_message` com `draftId` →
   `get_message` com SENT).

## Devolva
O relatório do final de `gav-liminar/SKILL.md` (cliente, NPU, suspensão, custas,
multa, fração, taxa, termo, decisão, valor da causa da capa, estado do e-mail).

## Nunca
- gerar taxa sem decisão que suspenda parcelas neste processo;
- colocar CPF no termo ou no nome do arquivo;
- escrever chave PIX, CNPJ ou nome de cliente no repositório;
- enviar sem ordem expressa; WhatsApp: nunca enviar mensagem;
- usar a frase de tranquilização se a decisão não vedar a negativação (ver `frases.md`).

## Caminhos alternativos
Formato: caminho · quem executa · como conferir.

**1. PJe sem acesso (computador do escritório offline).** O usuário baixa o PDF da
decisão (passos 1–4 do fluxo do vídeo) e coloca na sessão; o agente confere e gera o
termo · usuário + agente. Conferir: `gav.taxa conferir` APROVADO.

**2. Sem Chromium para o PDF.** `termo` gera o HTML; o usuário abre e usa Imprimir →
Salvar como PDF (ou o artefato "Termos de Taxa Operacional" do Claude) · usuário.
Conferir: o PDF mostra o mesmo valor e NPU da conferência.

**3. Conector do Gmail indisponível.** Entregue destinatário, assunto, corpo e a lista
de anexos prontos; o usuário monta no Gmail web da Di PALLACIO · usuário.

**4. Procuração indisponível.** Não presumir fração: peça a procuração (ou a fração) ao
usuário. O artefato do vídeo alerta o mesmo ("fração da taxa … não puderam ser extraídos").
