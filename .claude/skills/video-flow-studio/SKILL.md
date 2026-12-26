---
name: video-flow-studio
description: Produz vídeos (Reels, Shorts, YouTube) e personagens de IA recorrentes da DI PALLACIO com o método "referência → biblioteca de estilo → réplica → plano → geração", usando o Google Flow (Veo) para cenas filmadas, o Google AI Studio (Gemini) para analisar referências, narrar com voz humana (inclusive sotaque pernambucano) e gerar imagens (Nano Banana), o Estúdio de Vídeo do repositório para textos, gráficos e montagem final, e o artefato VIDEO (Estúdio de vídeo da Di Pallacio) para roteiro, elenco, créditos e aprendizados, pelo agente estudio-de-video. Use quando o usuário pedir "faz um vídeo", "Reels", "motion design", "usa o Flow", "usa o AI Studio", "copia o estilo deste vídeo", "voz humana/pernambucana", "personagem de IA", "avatar", "trocar a pessoa do vídeo", ou mandar um vídeo de referência.
---

# Vídeo com Google Flow + AI Studio

Adaptação, para a nossa estrutura, do método do vídeo "Google Antigravity faz motion design"
(resumo completo em `references/metodo.md`). Lá o agente é o Antigravity; aqui é o Claude, que
dirige, e as "mãos" são:

| Papel | Ferramenta | Como o Claude usa |
|---|---|---|
| Olhos | `scripts/analisar_referencia.py` (+ Gemini) | quadros, cortes, ritmo e análise de estilo |
| Voz | Google AI Studio · Gemini TTS | `scripts/gemini_tts.py` (API) |
| Imagem | Google AI Studio · Nano Banana | `scripts/gemini_imagem.py` (API) |
| Cenas filmadas | Google Flow · Veo | navegador logado na conta do escritório (`references/google-flow.md`) |
| Texto, números, gráficos | Estúdio de Vídeo | `ferramentas/video/*` (render em código, sem crédito) |
| Montagem e som | FFmpeg | `ferramentas/video/*/mix.py` |
| Roteiro, elenco, créditos | Artefato VIDEO (nosso Estúdio de vídeo) | agente `estudio-de-video`, pelo banco do artefato (`references/estudio-artefato.md`) |

**Conta:** use sempre a conta Google do escritório. O e-mail está na ficha desta skill na pasta
CLAUDE do Drive. Antes de gerar no Flow ou criar chave no AI Studio, confira no avatar do canto
superior direito que é essa conta.

## Fluxo (siga na ordem; não pule a aprovação)

1. **Briefing** em 5 linhas: objetivo, público, formato (9:16 ou 16:9), duração, CTA.
   Jurídico: sem prometer resultado, sem dados de cliente, aviso "não substitui consulta".
2. **Referências (3 vídeos).** Peça 3 referências do estilo desejado (Pinterest, Instagram, YouTube)
   ou ofereça buscar. Para cada uma: `python3 scripts/analisar_referencia.py <url|arquivo> --saida estilos/<nome>/refN --gemini`.
   O YouTube bloqueia downloads da nuvem com frequência; com `--gemini` o script cai sozinho para o
   Gemini assistindo pelo link (ou use `--so-gemini` direto).
   Leia as folhas de contato (Read nas imagens) e a `ficha.json`.
3. **Biblioteca de estilo.** Junte as 3 fichas em `estilos/<nome>/ESTILO.md`: paleta, fontes,
   movimentos com easing, transições, duração média de plano, BPM, estrutura gancho→CTA, som, e
   um **prefixo de estilo** em inglês para o Flow. Esta etapa é a que mais gasta: faça uma vez por estilo.
4. **Prova de entendimento.** Reproduza 5 a 8 s de UMA referência e mostre lado a lado
   (`ffmpeg -i ref.mp4 -i replica.mp4 -filter_complex hstack lado_a_lado.mp4`). Se não ficou parecido,
   volte ao passo 3 e anote o que faltou no ESTILO.md.
5. **Roteiro próprio.** Nunca copie a referência: mesmo estilo, ideia nova. Para viralizar, faça
   3 versões variando gancho, tipo de história e tipo de edição.
6. **Plano de edição** em `modelos/plano.json`: cada plano com tempo, batida, narração, ambientação,
   movimento de câmera e onde é gerado (`flow` ou `estudio`). Se o plano não tiver batida, tempo e
   narração por trecho, está incompleto. **Mostre ao usuário e espere aprovação.**
7. **Geração.**
   - Voz da marca: **Orus** (escolhida em 25/12/2026), já é o padrão do script:
     `gemini_tts.py roteiro projeto.json` usa Orus e o sotaque pernambucano sem precisar de opções.
     Para testar outra voz: `python3 scripts/gemini_tts.py amostras --texto "<1ª frase>"` → o usuário escolhe a voz
     → `gemini_tts.py roteiro projeto.json --voz <Escolhida> --estilo "<direção>"`.
     Para sotaque, escreva a direção: "sotaque pernambucano de Recife, natural, ritmo de conversa".
   - Imagens/quadros-chave: `scripts/gemini_imagem.py --formato 9:16` (pela API exige faturamento;
     sem ele, gere na interface do AI Studio, do app Gemini ou do Flow).
   - Voz: no plano gratuito são 10 falas por dia por modelo; para um roteiro longo, junte as cenas
     em poucas falas ou use `--modelo` para trocar de modelo.
   - Cenas filmadas: `python3 scripts/plano_para_flow.py plano.json > flow_prompts.md` e gere no
     Flow pelo navegador (ver `references/google-flow.md`). Baixe os clipes para `clipes/`.
   - Texto, números e gráficos: renderize no Estúdio (`ferramentas/video/black-november/` é o modelo).
8. **Montagem.** Concatene clipes do Flow e trechos do Estúdio na ordem do plano, aplique a trilha
   e a voz (`mix.py`, ducking, −14 LUFS), legenda palavra por palavra.
9. **Revisão (loop).** Extraia quadros do resultado, critique (legibilidade, sincronia da fala com
   a animação, cortes no beat) e corrija antes de entregar. Transcreva o áudio com faster-whisper
   para conferir a pronúncia.
10. **Salvar o aprendizado.** Atualize `estilos/<nome>/ESTILO.md` com o que funcionou e o que deu
    errado, para o próximo vídeo sair mais barato e mais rápido.

## Estúdio de vídeo (artefato VIDEO)

Todo vídeo da Di Pallacio passa pelo nosso Estúdio de vídeo, o artefato VIDEO
(https://claude.ai/artifact/BayMkHnhaoRtq3pU6pyRNh). O roteiro e as cenas ficam lá para o usuário ver a
prévia, aprovar e copiar os prompts por cena. As fichas do elenco, os saldos por plataforma e os
aprendizados também ficam lá. Delegue ao agente `estudio-de-video`. Ele lê e grava pelo banco do
artefato, seguindo `references/estudio-artefato.md`:

- Passo 6 (plano): grave o plano como projeto em `projetos/<id>` e peça a aprovação na aba Roteiro.
- Passo 7 (geração): leia e anote os saldos em `config/creditos` e marque cada cena gerada.
- Passo 10 (aprendizado): grave em `aprendizados`, além do `ESTILO.md`.

## Personagem de IA (apresentador fixo)

Para um "rosto" recorrente do canal, siga `references/personagem-ia.md` com os prompts de
`modelos/prompts-personagem.md`: ficha do personagem no Nano Banana → retratos 9:16 → Flow
"Ingredients to Video" (ou vídeo de referência) → voz escolhida no Gemini TTS. Personagem sempre
**original** e vídeo base **nosso**; nunca trocar a pessoa de um vídeo viral de terceiros nem usar
personagens de filmes ou desenhos.

## Gerar nos sites pelo navegador

Sem crédito ou sem API, gere nos próprios sites (Google Vids, Flow, Kling AI, PixVerse, Higgsfield,
app Gemini) clicando no Chrome do usuário com "Entrar com o Google", na ordem de contas e com as
regras de `references/geracao-no-navegador.md`. Atualize o diário dessa página a cada uso.

## Personagens do escritório

Ficam no Drive em `VIDEOS e AVATAR / <NOME>` (ficha, voz, `KIT PARA GERAR`, `GERADOS`). Leia a ficha
antes de gerar qualquer coisa com o personagem. Primeiro personagem: **Gil** (virtual; voz Marisol,
Seed Audio, no Higgsfield).

## Onde roda cada parte

- **API do AI Studio (voz, imagem, análise):** roda na nuvem do Claude. Precisa da chave da conta
  do escritório (aistudio.google.com/apikey). Na sessão de nuvem, peça a chave com o formulário
  seguro (request_credential, host `generativelanguage.googleapis.com`, cabeçalho `x-goog-api-key`);
  nunca peça que colem a chave no chat.
- **Google Flow:** não tem API pública. Precisa do Chrome do usuário logado na conta (Claude in
  Chrome ou o navegador do app). Sem isso, entregue `flow_prompts.md` para o usuário colar.
- **Veo pela API** (`veo-*` em `predictLongRunning`) existe, mas é pago por segundo. Só use se o
  usuário pedir e confirmar o custo.

## Custos e limites (confirme na tela, mudam com frequência)

- Flow cobra créditos por geração; modelos "Fast" custam bem menos que "Quality". Teste no Fast.
- AI Studio tem cota gratuita diária por modelo; a voz e a análise de vídeo costumam caber nela.
- O caro é montar a biblioteca de estilo (passos 2 a 4). Depois dela, cada vídeo novo gasta pouco.

## Regras

- Publicidade da advocacia (Provimento OAB 205/2021): sem promessa de resultado, sem
  mercantilização; percentuais e promoções precisam de aval jurídico antes de publicar.
- Rosto e voz de pessoas reais só com autorização. Não recrie apresentadores de terceiros.
- Mídia de terceiros: só domínio público/licença livre (archive.org, Pexels, Pixabay); anote a fonte.
- Nada de dados de clientes nos vídeos.
