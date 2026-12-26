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

## Edição sem crédito (`editar.py`)

`montar` junta os clipes do plano com legenda e tarja de IA; `silencio` corta pausas; `vertical` põe vídeo deitado em 9:16. Só precisa de ffmpeg. Testes: `python3 -m unittest test_editar`.

## Vídeos renderizados a partir do Estúdio de Vídeo

O Estúdio (`ferramentas/artefato/estudio-video.html`) desenha cada cena em canvas.
Estes scripts usam o mesmo desenho para produzir um MP4 final com narração e trilha,
quadro a quadro, sem depender do navegador do usuário.

### Pipeline (exemplo: `porto2life/`)

```bash
pip install piper-tts faster-whisper numpy
# vozes pt-BR do Piper (≈60 MB cada)
for v in cadu faber; do for e in onnx onnx.json; do
  curl -sSLO "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/pt/pt_BR/$v/medium/pt_BR-$v-medium.$e"; done; done

cd porto2life
python3 gerar.py ../pt_BR-cadu-medium.onnx   # narração por cena → voz/*.wav + projeto.json, projeto-16x9.json, projeto-curto.json
python3 ../transcrever.py voz/*.wav           # confere a pronúncia transcrevendo de volta
python3 mix.py projeto.json audio.wav         # trilha + efeitos + tratamento de voz + ducking (−14 LUFS); repita para cada versão
python3 srt.py projeto.json legenda.srt       # legenda separada para YouTube/Instagram
node render.mjs ../../artefato/estudio-video.html projeto.json video-mudo.mp4
ffmpeg -i video-mudo.mp4 -i audio.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart final.mp4
```

`cenas.py` tem dois textos por cena: `fala` (legenda) e `locucao` (o que a voz lê,
com números por extenso). Palavras que o Piper pronuncia mal ficam só na tela:
"GAV" virou "a empresa" e "Habite-se" virou "conclusão da obra" na narração;
"cláusula" é escrita "cláuzula" na locução para o Piper não dizer "quálsula".

Para trocar a voz sintética por uma gravação humana, substitua os arquivos `voz/NN.wav`
(um por cena, na ordem de `cenas.py`) e rode de `gerar.py` em diante sem a etapa do Piper.

Edge-TTS não funciona no ambiente de nuvem (usa WebSocket); no PC funciona e soa melhor.

### Black November (`black-november/`)

Reels de campanha com renderizador próprio (`black-november.html`) no visual do cartaz:
raios dourados, escada 13% → 14% → 15%, gráfico até o teto de 30% e "EU QUERO".

```bash
cd black-november
python3 gerar.py ../pt_BR-cadu-medium.onnx   # narração por cena → projeto.json
python3 alinhar.py                            # move as animações para o instante real de cada palavra
python3 mix.py                                # batida 118 BPM, subida, sinos e impactos → audio.wav
python3 srt.py projeto.json legenda.srt
node render.mjs "$PWD/black-november.html" projeto.json mudo.mp4
ffmpeg -i mudo.mp4 -i audio.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart final.mp4
```

#### Versão de 20 s com apresentador (`black-november/projeto20.json`)

Aproveita só as falas corretas do vídeo do apresentador ("Você ainda paga taxas abusivas?
A Black November chegou para mudar isso." e "Aproveite agora a entrada zero.") e cobre o
meio com a escada 13/14/15%, o teto de 30% e o "EU QUERO". Os quadros do apresentador vão
em `avatar/f_00001.jpg…` (extraídos com `ffmpeg -i apresentador.mp4 -t 2.95 -vsync 0 avatar/f_%05d.jpg`)
e as falas em `voz20/fala1.wav` (0–3,917 s) e `voz20/fala2.wav` (8,40–10,0 s).

```bash
VOZ_GRAVADA=1 python3 mix.py projeto20.json audio20.wav
node render.mjs "$PWD/black-november.html" projeto20.json mudo20.mp4
```

## Personagens

Vídeos com Sara, Weiden, Gil e outros usam a skill `/video-flow-studio`. A ficha, o validador e a medida de emenda ficam em `ferramentas/personagens/`.
Mudou o `elenco.json`? Rode `python3 personagens.py pagina` para atualizar as regras do Estúdio.
