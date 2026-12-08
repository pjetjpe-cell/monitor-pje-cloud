# Google AI Studio (aistudio.google.com)

Painel do Gemini. Daqui saem a chave de API e os testes manuais de voz, imagem e vídeo.

## Chave de API (uma vez)

1. Entre em `https://aistudio.google.com/apikey` com a **conta Google do escritório**.
2. "Create API key" → escolha ou crie um projeto do Google Cloud.
3. **Não cole a chave no chat.**
   - Na nuvem do Claude: o Claude abre um formulário seguro (host `generativelanguage.googleapis.com`,
     cabeçalho `x-goog-api-key`). A chave fica no ambiente e o proxy a injeta nas chamadas.
   - No computador: `setx GEMINI_API_KEY "..."` (Windows) ou `export GEMINI_API_KEY=...`.
4. Teste: `python3 scripts/gemini_tts.py vozes` (só lista) e depois uma `amostras`.

## O que usamos

| Recurso | Script | Observação |
|---|---|---|
| Voz (TTS) | `gemini_tts.py` | 30 vozes; o estilo aceita direção ("sotaque pernambucano, tom firme"). Saída WAV 24 kHz mono |
| Imagem (Nano Banana) | `gemini_imagem.py` | quadros-chave para o Flow, fundos, fichas de personagem; aceita imagem de referência |
| Análise de vídeo | `analisar_referencia.py --gemini` | o Gemini assiste à referência e devolve o estilo em JSON |
| Vídeo (Veo pela API) | — | pago por segundo; só com confirmação de custo |

Os scripts escolhem o modelo pela lista que a própria API devolve (nomes mudam com frequência):
voz = primeiro modelo com "tts" (preferindo "flash"); imagem = modelo com "image"; análise = Gemini Pro.

## Direção de voz que funciona

Escreva como se falasse com um locutor:

> Leia em português do Brasil, com sotaque pernambucano de Recife, natural e humano, tom confiante
> e próximo, como um advogado explicando algo importante a um cliente. Pausa curta depois das perguntas.

Para um diálogo com duas vozes, use o modo multi-speaker do AI Studio e marque as falas com o
nome de cada personagem.

## Cota gratuita

O AI Studio tem limite diário por modelo no plano gratuito. Se aparecer erro 429, espere ou
ative o faturamento no projeto do Google Cloud (pergunte ao usuário antes).
