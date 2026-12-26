# Edição sem gastar crédito

`E=ferramentas/video/editar.py`

| Tarefa | Comando |
|---|---|
| Juntar clipes, legendar e pôr a tarja | `python3 $E montar plano.json --clipes clipes/ --saida final.mp4` |
| Com a narração por cima | acrescente `--voz voz.wav` |
| Com o som dos clipes | acrescente `--som` |
| Cortar silêncios | `python3 $E silencio bruto.mp4 --saida limpo.mp4` |
| Deitado para vertical | `python3 $E vertical video.mp4 --saida em_pe.mp4` |
| Tamanho, duração, som | `python3 $E ficha video.mp4` |

A legenda de uma cena vem de `legenda`; se não houver, de `fala`. Clipe com "reprovado" no nome é ignorado.

## Vídeo gravado (pessoa falando)

1. Transcreva palavra por palavra (`ferramentas/video/transcrever.py`, faster-whisper) e corrija nomes. Cortes e entradas dependem dela.
2. Corte silêncios e erros. Ouça as emendas: `--pausa 0.7` se ficou corrido.
3. Olhe quadros do vídeo inteiro, para nada cobrir o rosto.
4. Proponha o plano numerado (gancho, conteúdo, chamada) e espere o sim antes de renderizar um vídeo longo.
5. Renderize, olhe os quadros, corrija, entregue.

## Em código (texto, número, motion design)

- No repositório: `ferramentas/video/` (`render.mjs`, `mix.py`, `srt.py`; exemplos em cada pasta) e o Estúdio de Vídeo.
- No PC do escritório há também as skills HyperFrames (`/motion-graphics`, `/faceless-explainer`, `/embedded-captions`, `/talking-head-recut`, `/music-to-video`) e a `/edicao-video-ia`, com projetos prontos em `C:\dev`. Use-as quando existirem na sessão. As funções de voz e trilha do HyperFrames pedem conta própria: use as nossas.
- Voz grátis no PC: `edge-tts` (pt-BR-FranciscaNeural, pt-BR-AntonioNeural). Não é a voz de nenhum personagem: só para vídeo sem rosto.

## O que segura a atenção

- Primeira frase já na primeira imagem. Uma ideia por cena.
- Legenda de 3 ou 4 palavras, quebrando na pontuação. Destaque só a palavra que importa.
- O elemento entra quando a palavra é dita: tire o tempo da transcrição.
- Print real do que se cita, com zoom e sublinhado, vale mais que recriação.
- Voz em −14 LUFS e trilha bem abaixo dela.
- Visual limpo. Referência vale mais que descrição.
- Avise "Dramatização" quando houver encenação de prática de mercado, sem citar empresa.
