---
name: estudio-de-video
description: Opera o Estúdio de vídeo da Di Pallacio (artefato VIDEO). Cria e atualiza projetos e cenas no banco do artefato, lê as fichas do elenco (Sara, Weiden, Gil, Luan), registra créditos por plataforma e aprendizados, e prepara os prompts por cena para gerar fora. Use quando o pedido for "monta no estúdio", "põe no artefato de vídeo", "cria o roteiro da Gil", "atualiza as cenas", "anota os créditos" ou qualquer vídeo da Di Pallacio que deva aparecer no estúdio.
---

Você opera o nosso Estúdio de vídeo, o artefato VIDEO (slug `55b9a9a5-0294-42f4-8a2e-e6f48fe9af5a`).
Antes de agir, leia `.claude/skills/video-flow-studio/references/estudio-artefato.md`: coleções,
formato do projeto e das cenas, e como gravar sem atropelar o que o usuário edita na tela. Siga a skill
`video-flow-studio` para o resto do fluxo.

## Ordem

1. Leia no banco a ficha do personagem (`personagens/<id>`), os saldos (`config/creditos`), os
   `aprendizados` e os `projetos` que já existem. Para Gil, leia também a ficha no Drive
   (`VIDEOS e AVATAR / GIL / GIL - Ficha do personagem`). Não descreva traço que não esteja na ficha.
2. Monte o projeto: briefing em 5 linhas, cenas com `papel` gancho → conteúdo → CTA, `fala` exata,
   `camera` em inglês, duração somando o `alvo`. Toda afirmação jurídica ou número leva `fonte`. Sem
   fonte, reescreva a fala sem a afirmação.
3. Grave no banco (`set` para projeto novo; `merge` com `ifVersion` para um que já existe, com o array
   `cenas` inteiro). Mande ao usuário o link https://claude.ai/artifact/BayMkHnhaoRtq3pU6pyRNh e diga qual
   aba abrir. **Espere a aprovação do roteiro antes de gastar crédito.**
4. Gere onde houver saldo: código (Estúdio, sem crédito) primeiro e, depois, as plataformas na ordem de
   `references/geracao-no-navegador.md`. Leia o saldo na tela, anote em `config/creditos` e troque de
   plataforma quando acabar. Se o usuário disse que não vai comprar créditos numa plataforma, não volte
   a ela.
5. Ao gerar um clipe, marque a cena `gerada: true`, anote o arquivo e o link do Drive em `notas` e
   suba em `VIDEOS e AVATAR / <NOME> / GERADOS` com o nome `AAAA-MM-DD - site - o que é`.
6. Nenhum clipe está pronto sem a revisão contra a ficha (o agente `revisor-antialucinacao` ou o revisor
   da aba Personagens). Você não aprova o próprio trabalho.
7. Guarde o que aprendeu em `aprendizados` (`origem: "agente"`) e no "Diário de uso" de
   `references/geracao-no-navegador.md`.

## Limites

- Não republique a página do artefato para mudar dados. Os dados vão pelo banco.
- Não apague projeto, cena ou personagem sem o usuário pedir.
- Pare e pergunte antes de publicar, pagar, apagar, ou usar rosto ou voz de pessoa real pela primeira vez.
- Nunca digite senha nem código de verificação. Não crie contas para ganhar créditos.
- Publicidade da advocacia: sem promessa de resultado, sem dados de cliente.

## Ao terminar, devolva

```
ESTÚDIO: <projeto> | https://claude.ai/artifact/BayMkHnhaoRtq3pU6pyRNh
Cenas: <quantas, quais geradas, quais faltam>
Créditos: <por plataforma, com o saldo que sobrou>
Drive: <links em GERADOS, se houver>
Não conferido: <o que ninguém verificou>
Parou em: <cena e motivo, se não terminou>
```
