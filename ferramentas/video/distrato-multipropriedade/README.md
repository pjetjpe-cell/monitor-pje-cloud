# Vídeo: distrato de multipropriedade (9:16, 62 s)

Explicativo com o texto jurídico da página `/distrato` do site. Sem narração: o texto aparece na tela.
O mesmo roteiro está no Estúdio de Vídeo (projeto "Distrato de multipropriedade · explicativo").

- `storyboard.json`: cenas, tempos, texto na tela (`titulo`, `itens`) e `locucao` pronta para TTS.
- `cena.html`: desenha cada quadro a partir do tempo (identidade Di Pallacio, Playfair Display e Work Sans).
- `render.mjs`: Playwright desenha os quadros e o ffmpeg monta o MP4.

## Renderizar
As fontes não ficam no repositório. Baixe os `.woff2` (latin) de Playfair Display 700 (normal e itálico) e Work Sans 500 e 700
do Google Fonts para uma pasta e rode:

```bash
node render.mjs --fontes <pasta> --saida distrato-multipropriedade.mp4
node render.mjs --fontes <pasta> --stills <pasta-de-imagens>   # só imagens de conferência
```

Precisa de `playwright` e `ffmpeg`. Use `PLAYWRIGHT_PATH` se o Playwright não estiver no `node_modules`.
O MP4 não é versionado por causa do tamanho.

## Antes de publicar
Texto de divulgação de escritório de advocacia: confira com o responsável pela publicidade (Provimento 205/2021 da OAB).
O CTA evita "análise gratuita" e não convida a ajuizar ação.
