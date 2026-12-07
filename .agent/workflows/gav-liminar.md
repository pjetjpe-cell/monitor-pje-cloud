---
description: Liminar de suspensão de parcelas → confere a decisão, gera o termo da taxa operacional e rascunha o e-mail LIMINAR ao cliente; envia só com 'pode enviar'.
---

# /gav-liminar

Antes: leia `.agent/rules/gav-esteira.md`, `.claude/skills/gav-liminar/SKILL.md` e
`.claude/agents/gav-liminar-taxa.md` (inteiros, incluindo `## Caminhos alternativos`).
Rode as ferramentas a partir de `ferramentas/` (no Windows: `python` ou `py -3`).

1. Baixe a decisão no PJe logado (autos digitais → decisão → download); a 1ª página
   é a capa com o valor da causa.
2. `python -m gav.taxa conferir DECISAO.pdf --npu <NPU>` — só segue se APROVADO.
3. `python -m gav.taxa termo DECISAO.pdf --cliente "…" --npu <NPU> --vara "…"
   --fracao 2/3 --recebedor recebedor.json --saida TERMO.html --pdf` (fração pela
   procuração; `recebedor.json` do arquivo privado no Drive).
4. Rascunho no Gmail da Di PALLACIO: assunto `LIMINAR`, corpo de
   `.claude/skills/gav-liminar/references/frases.md`, anexos termo + decisão.
5. **Pare.** Mostre o rascunho e espere o "pode enviar" do usuário.
