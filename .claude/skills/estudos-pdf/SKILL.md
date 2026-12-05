---
name: estudos-pdf
description: PDFs de estudo para concurso de Delegado (PCMA/PCPI) — separa as questões circuladas/marcadas em AZUL e põe na pasta "SÓ Reduzidas", extrai questões da prova oral por assunto, repõe no original os destaques feitos num PDF recortado e baixa cursos do Memberkit. Use quando o usuário mandar um PDF de questões e disser "só as azuis", "separa as marcadas em azul", "reduz", "coloca na pasta devida/que já sabe", "extrai as orais de [assunto]", "reposiciona o destacado no original", ou passar um link do Memberkit.
---

# Estudos em PDF — Delegado PCMA / PCPI

**Primeiro passo, sempre:** leia `references/memoria.md`. Lá estão as pastas de
destino, as contas do Drive, o PC, o que já foi feito e como o usuário quer ser
atendido. Se o repositório não tiver a memória mais nova, procure no Drive
(conta pjetjpe) o Google Doc **"MEMORIA CLAUDE - Estudos"** com
`mcp__Google_Drive__search_files` (`title contains 'MEMORIA CLAUDE' and trashed = false`) e leia
com `read_file_content`. Vale a versão com data mais recente.

**Não pergunte o que dá para decidir.** O usuário se irrita com perguntas.
"A pasta devida/que já sabe" para questões azuis = **SÓ Reduzidas** (ver memória).
Decida, faça, e diga o critério na resposta.

Ferramentas em `ferramentas/estudos/` (PyMuPDF; o hook de início já instala).
Rode Python com `-I` e com os arquivos do usuário numa pasta própria do scratchpad.

## 1. Separar as questões circuladas em azul

```bash
T=ferramentas/estudos
python3 -I $T/azul.py mapa  ENTRADA.pdf --folha SCRATCH/badges.png
python3 -I $T/azul.py monta ENTRADA.pdf "SCRATCH/out/<Matéria> - circuladas em azul.pdf" --titulo "<Matéria>"
```

1. `mapa` lista cada questão (#n, página, selo, AZUL/verm). **Abra a folha
   `badges.png` com Read e confira cada selo a olho** — é obrigatório. Círculo
   torto ou feito como desenho vetorial já escapou da detecção uma vez (Civil:
   azul 0.26,0.52,0.96; Medicina Legal Q53).
2. Corrija com `--incluir 3,7` / `--excluir 12` (números #n do mapa) se a folha
   desmentir a detecção.
3. Critério fixo: entra a questão com o **número** circulado em azul, mesmo que
   também tenha vermelho. Sublinhado/risco azul no texto não conta. Questões do
   bloco "Questões adicionadas" (formato `QUESTÃO 73.`) também valem.
4. Arquivo sem nenhuma azul: diga isso; se o usuário pediu para levar mesmo
   assim, gere a versão com todas (como Direitos Humanos).
5. Confira o resultado: renderize as páginas do PDF de saída em miniatura e olhe.
6. Nome do arquivo: `<Matéria> - circuladas em azul.pdf`.

## 2. Entregar na pasta (contêiner → PC → Drive de outra conta)

A pasta SÓ Reduzidas é da conta dipallacioenterprise (H: no PC), que o conector
não alcança. Caminho que funciona:

1. `sha256sum` do PDF; copie para um nome sem espaços (ex.: `up/cpp_azul.pdf`).
2. `mcp__Google_Drive__create_file` (conta pjetjpe) com `base64Content:
   "sha256:<hex>:<caminho absoluto>"`, `contentMimeType: application/pdf`,
   `disableConversionToGoogleType: true`, sem parentId (vai para a raiz = `I:\Meu Drive`).
3. No PC (Desktop Commander), um `.ps1` que espera `I:\Meu Drive\<nome>` aparecer
   com o hash certo, copia para o destino e confere o hash da cópia.
   Caminho com acento no .ps1: `"...\Provas comentadas por mat$([char]0xE9)ria\S$([char]0xD3) Reduzidas"`.
4. `mcp__Google_Drive__trash_file` no temporário do pjetjpe.
5. Envie o PDF também no chat (`SendUserFile`, display attach).

PC → contêiner (para processar algo que só está no PC): `transporte.py empacota`
no PC, `read_file` no .png, `transporte.py desempacota` aqui, conferindo o hash.
Nunca use `download_file_content` em PDF grande: inunda o contexto.

## 3. Orais por assunto

Monte um spec (formato no topo de `oral_tema.py`) com os arquivos de RESPOSTAS e
as questões "META.QUESTÃO" do assunto — ache-as lendo os títulos `QUESTÃO N:` de
cada META. `python3 oral_tema.py spec.json saida.pdf`. Specs já usados estão na
memória. Recorta cabeçalho/rodapé para não repetir logo.

## 4. Repor destaques no original

O usuário destacou um PDF gerado por `oral_tema.py` e quer as marcas no original:
1. Backup dos originais (pasta "BACKUP originais antes dos destaques").
2. Traga os originais e o destacado para o contêiner (transporte), use o **mesmo spec**.
3. `python3 repoe_destaques.py spec.json destacado.pdf` → confira ok/dif/sem_lugar.
4. `--gravar`, compare visualmente uma página do destacado com a do original,
   devolva ao PC e substitua conferindo hash.

## 5. Baixar curso do Memberkit

Roda no PC, no Chrome do usuário com depuração. Passo a passo no topo de
`memberkit_baixar.py`. O usuário loga uma vez no perfil `chrome-memberkit-profile`.

## Ao terminar

Acrescente uma linha ao "Registro do que já foi feito" em `references/memoria.md`
(data, pedido, resultado, onde ficou). Se o chat for ser limpo, rode `/apagador-chat`.
