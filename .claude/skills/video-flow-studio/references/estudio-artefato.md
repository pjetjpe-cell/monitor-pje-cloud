# Estúdio de vídeo da Di Pallacio (artefato VIDEO)

É o nosso estúdio, um artefato do Claude. Lá ficam o roteiro com a prévia animada, o elenco com as fichas
travadas, o revisor antialucinação, os créditos por plataforma e os aprendizados. O agente
`estudio-de-video` (`.claude/agents/estudio-de-video.md`) lê e grava nele. O usuário vê tudo na tela, na hora.

- **Slug:** `55b9a9a5-0294-42f4-8a2e-e6f48fe9af5a`
- **Link (só o dono abre):** https://claude.ai/artifact/BayMkHnhaoRtq3pU6pyRNh
- **Ferramentas:** `mcp__claude-artifacts__db_list`, `db_query`, `db_get`, `db_write` (banco),
  `get_artifact`, `read_file` (página). A página é do usuário: **não republique `index.html`** só para
  mudar dados. Os dados vão pelo banco.

## Coleções do banco

| Coleção / documento | O que guarda | Quem grava |
|---|---|---|
| `projetos/<id>` | um vídeo: briefing, marca e a lista `cenas` | a aba Roteiro (salva sozinha) e o agente |
| `personagens/<id>` | ficha do elenco (`sara`, `weiden`, `gil`, `luan` e novos): `travas` pt/en, `identidade_en`, `contradiz`, `ambientes`, `voz`, `autorizacao`, `foto` | a aba Personagens |
| `aprendizados/<id>` | dica com `titulo`, `link`, `ensina`, `aplicar`, `origem`, `em` | aba Personagens e agente |
| `config/creditos` | `saldos`: `{<plataforma>: {v: número ou null, em: epoch ms}}` | aba Personagens e agente |
| `config/drive` | `pasta`: id da pasta do Drive do elenco | à mão |

Plataformas (ids de `saldos`): `codigo`, `vids`, `flow`, `aistudio_ui`, `aistudio_api`, `higgsfield`.
Saldo `0` tira a plataforma da rota por 24 h. As fichas padrão estão em `regras-video.js`, que é gerado
por `personagens.py pagina`. Não edite esse arquivo à mão. Quando existe, a coleção `personagens` vale
mais que ele.

## Projeto (`projetos/<id>`)

```json
{
  "nome": "Gil · apresentação", "tipo": "avatar | motion | juridico", "formato": "9:16",
  "objetivo": "", "publico": "", "referencia": "", "bpm": "", "orcamento": "", "alvo": 8,
  "livre": false, "pasta": "ferramentas/video/<pasta>", "notas": "",
  "etapas": {"plano": false, "render": false},
  "marca": {"nome": "DI PALLACIO", "primaria": "#0d2340", "secundaria": "#b8863e", "texto": "#f7f4ec",
            "fonteTitulo": "Playfair Display", "fonteTexto": "Work Sans",
            "cta": "Fale com a equipe jurídica", "aviso": "Conteúdo informativo. Não substitui uma consulta jurídica."},
  "criado": 1798294121432, "atualizado": 1798294171888,
  "cenas": [{
    "id": "20 letras/números", "titulo": "", "papel": "gancho | conteudo | cta", "duracao": 6,
    "personagem": "gil ou vazio", "enquadramento": "camera | titulo",
    "fala": "texto exato da fala", "fonte": "fonte de toda afirmação jurídica ou número",
    "acao": "", "ambiente": "", "camera": "em inglês, para o prompt", "visual": "",
    "continua": false, "gerada": false, "midia": null
  }]
}
```

`alvo` é a duração total em segundos. Com personagem, `enquadramento` é `camera`. Sem personagem, é
`titulo`. Ao gerar um clipe de verdade, marque `gerada: true` e anote em `notas` o arquivo, o site e o
link do Drive. `midia` é da página: deixe como está.

## Como o agente usa

1. **Ler antes de tudo.** `db_list personagens` (ficha do personagem), `db_get config/creditos` (saldos),
   `db_query aprendizados` (as dicas entram no roteiro) e `db_query projetos` (para não duplicar).
2. **Projeto novo:** `db_write` com `op: "set"` em `projetos/<id-em-kebab>`, sem `ifVersion`. `criado` e
   `atualizado` com `Date.now()`. Cenas com `id` único.
3. **Projeto existente:** leia o documento e grave com `op: "merge"` e `ifVersion` da leitura. Mande o
   array `cenas` inteiro, porque o merge troca a lista toda. Se recusar por versão, leia de novo e refaça:
   o usuário pode estar editando na tela.
4. **Créditos:** depois de ler um saldo no site, faça `merge` em `config/creditos` com
   `{"saldos": {"<id>": {"v": <saldo>, "em": <agora>}}}`. Mantenha os outros ids: leia, junte e grave.
5. **Aprendizado novo:** `set` em `aprendizados/<base36 do agora>` com `origem: "agente"`.
6. Um `db_write` por vez e, depois de vários ops, espere 2 s. Nada de apagar projeto ou personagem sem o
   usuário pedir.
7. Mostre ao usuário o link do artefato para ele abrir a aba certa: Roteiro (prévia e storyboard), Prompt
   (prompts por cena para Flow, Vids, Kling e PixVerse), FFmpeg (montagem) ou Personagens (revisor e créditos).

## O que fica na página, e não no agente

- **Revisor antialucinação e "Gerar cenas" com IA:** usam o Claude de dentro da página (`sample`). Peça ao
  usuário para clicar ali, ou revise você mesmo os quadros contra a ficha.
- **Exportar o vídeo da prévia:** só pelo botão da aba Roteiro.
- **Upload de mídia nas cenas:** pelo navegador do usuário.
