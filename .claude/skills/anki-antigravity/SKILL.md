---
name: anki-antigravity
description: Atualiza, corrige, reformata e reorganiza baralhos do Anki do usuário passando o trabalho pesado para o Antigravity (CLI `agy`) no PC dele, para economizar tokens; também exporta um baralho para Word na pasta Downloads. Use quando o usuário pedir "atualiza/corrige/reformata os cards do baralho X", "reorganiza os subbaralhos por assunto", "junta o baralho X no Y", "despolui/tira duplicatas", "padrão BASE LEGAL" ou "exporta o baralho X para Word".
---

# Anki + Antigravity (padrão "BASE LEGAL")

Tudo roda no PC do usuário (DESKTOP-TO80D26) pelo Desktop Commander, na pasta
`C:\Users\gigica\AnkiAgy`. O Anki precisa estar aberto (AnkiConnect na porta 8765).
Aqui só se disparam comandos e se leem resumos curtos — não traga cards para o chat.

## Scripts (já estão no PC)
| Script | O que faz | IA? |
|---|---|---|
| `ac.py` | acesso ao AnkiConnect | não |
| `inventario.py` | exporta os baralhos para `dados/inventario_*.json` (registro para desfazer) | não |
| `preparar.py` | define destino/área, acha duplicatas exatas, gera `lotes/lote_NNN.json` (20 cards) | não |
| `rodar.py [modelo] [paralelo]` | roda os lotes no `agy -p` (lê `REGRAS.md`, grava `saidas/saida_NNN.json`) | sim, no Antigravity |
| `aplicar.py [lotes]` | valida (ids, campos, mídia) e grava no Anki: campos, subbaralho por assunto, tags `padrao_base_legal`/`revisar` | não |
| `baralho_word.py "Nome"` | baralho → `Downloads\Anki - Nome.docx` (pergunta/resposta por subbaralho) | não |

`REGRAS.md` tem o padrão do card (frente com termos-chave em negrito e grifo roxo
#B57BFF; verso "+ ✅ / - ❌ / ⚠️ / 📜 BASE LEGAL") e as travas de fidelidade (não trocar
gabarito, não inventar artigo, manter tokens de mídia `[[IMG:...]]`).

## Modelos no Antigravity
- Preferido: `claude-sonnet-4-6` (sem `--effort`, que esse modelo não aceita).
- Se a cota estourar (erro 429 RESOURCE_EXHAUSTED), use `gemini-3.8-flash-medium`.
- Auditoria por amostra: `claude-opus-4-6-thinking` ou `gemini-4-hydrogen-high`.

## Cuidados aprendidos
- Cards de baralhos filtrados ("FILTRO BANDEIRA ..."): `deck:` acha pelo baralho de
  origem; ao mover de subbaralho eles saem do filtro — avise para "Reconstruir" o filtro.
- Frente só com imagem gera falsa duplicata: a comparação usa os nomes das imagens.
- Duplicata exata: mantém a nota com mais revisões; a lista fica em `dados/duplicatas.json`.
- Nunca use `deleteDecks` em baralho que ainda tenha cards.
