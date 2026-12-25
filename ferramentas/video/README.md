# Vídeos verticais em código

Cada pasta tem `storyboard.json` (cenas, tempos, texto e `locucao`) e `cena.html` (desenha o quadro no tempo `t`).
`render.mjs` gera os quadros com Playwright e monta o MP4 com ffmpeg. Os MP4 não são versionados.

- `distrato-multipropriedade/`: explicativo institucional.
- `letra-miuda-01-jantar-gratis/`: piloto da série dark, com trilha original em `trilha.py` (numpy) e narração sintética em `voz.mp3` (ElevenLabs via Higgsfield).

As fontes (`.woff2` latin de Playfair Display 700 normal e itálico, Work Sans 500 e 700) vêm do Google Fonts.

```bash
python3 letra-miuda-01-jantar-gratis/trilha.py trilha.wav
node render.mjs --projeto letra-miuda-01-jantar-gratis --fontes <pasta> --audio trilha.wav --saida ep1.mp4
python3 letra-miuda-01-jantar-gratis/mixagem.py ep1.mp4 letra-miuda-01-jantar-gratis/voz.mp3 trilha.wav ep1-narrado.mp4
node render.mjs --projeto <pasta> --fontes <pasta> --stills <pasta-de-imagens>   # só conferência
```

Precisa de `playwright` (ou `PLAYWRIGHT_PATH`) e `ffmpeg`.
Publicidade de advocacia: Provimento 205/2021 da OAB. Sem gratuidade como captação, promessa de resultado ou caso concreto.
