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

## Cota gratuita (medida em 08/12/2026, na chave do escritório)

| Recurso | Plano gratuito |
|---|---|
| Voz `gemini-3.8-flash-tts` | 3 pedidos/minuto, **10 por dia** |
| Voz `gemini-2.5-flash-preview-tts` e `gemini-2.5-pro-preview-tts` | cota própria (cada modelo tem a sua) |
| Imagem (`gemini-3.1-flash-image`, `gemini-2.5-flash-image`) | **0**: pela API só com faturamento ativo |

- O script espera sozinho o limite por minuto. No limite diário, use `--modelo` com outro modelo de voz.
- Imagem sem faturamento: gere na interface (AI Studio, app Gemini ou o próprio Flow), que é gratuita
  dentro dos limites da conta, e salve o arquivo na pasta do projeto.
- Ativar faturamento tem custo: pergunte ao usuário antes.

## Voz da marca

**Orus** (masculina), escolhida pelo escritório em 25/12/2026 entre 6 amostras com sotaque
pernambucano. Foi aprovada gerada no `gemini-3.8-flash-tts`. No limite diário desse modelo, use
`--modelo models/gemini-2.5-flash-preview-tts` mantendo a voz Orus e confira se soa igual antes de
misturar falas dos dois modelos no mesmo vídeo.

O `gemini_tts.py` faz isso sozinho: tenta 2 vezes em cada modelo de voz e passa para o próximo
quando o áudio sai longo demais. Em 25/12/2026 o `gemini-3.8-flash-tts` passou a devolver 29 a 46 s
para frases de 20 palavras (leitura da direção ou repetição), enquanto o `gemini-2.5-flash-preview-tts`
com a Orus saiu limpo. O script também corta o silêncio das pontas antes de medir e de salvar.

## O que aprendemos no primeiro teste

- Direção e texto na mesma linha fazem a voz **ler a direção em voz alta**. O script usa o roteiro
  estruturado (PERFIL DE ÁUDIO / NOTAS DO DIRETOR / TRANSCRIÇÃO), e a voz lê só a transcrição.
- O modelo às vezes **repete o texto**; o script mede a duração e gera de novo quando passa do esperado.
- Escreva o nome como se fala: "Di Palácio", não "DI PALLACIO" (uma voz disse "Deep Palace").
- `systemInstruction` não é aceito pelos modelos de voz.
