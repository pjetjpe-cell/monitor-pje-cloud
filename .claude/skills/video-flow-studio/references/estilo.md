# Copiar um estilo sem copiar o vídeo

1. **Referências.** Três vídeos do estilo desejado. Para cada um:
   `python3 scripts/analisar_referencia.py <url|arquivo> --saida estilos/<nome>/refN --gemini`.
   O YouTube costuma bloquear download pela nuvem; com `--gemini` o script passa a assistir pelo link. No PC, a skill `/watch` faz o mesmo.
2. **Biblioteca.** Junte em `estilos/<nome>/ESTILO.md`: paleta, fontes, movimentos, transições, duração média de plano, ritmo, gancho, som e um prefixo de estilo em inglês. É a etapa mais cara; faça uma vez por estilo.
3. **Prova.** Refaça de 5 a 8 s de uma referência e compare lado a lado:
   `ffmpeg -i ref.mp4 -i replica.mp4 -filter_complex hstack lado_a_lado.mp4`. Não ficou parecido? Volte à etapa 2.
4. **Roteiro próprio.** Mesmo estilo, ideia nova. Para testar alcance, 3 versões com ganchos diferentes.
5. **Plano por trecho** (`modelos/plano.json`): tempo, batida, narração, câmera e onde é gerado. Mostre e espere o sim.
6. **Prompts:** `python3 scripts/plano_para_flow.py plano.json > flow_prompts.md`.
7. **Depois do vídeo,** anote no `ESTILO.md` o que funcionou e o que falhou.

Mídia de terceiros só com licença livre (archive.org, Pexels, Pixabay), com a fonte anotada.

## De onde veio o método

Fonte: YouTube `XAy4qR8msG0`, tutorial em português sobre fazer vídeos de motion design com o
**Google Antigravity** (estudado em 08/12/2026 pela transcrição automática).

### O que é o Antigravity, segundo o vídeo

- IDE agêntica gratuita do Google, "praticamente igual ao Claude Code": abre uma pasta de projeto,
  lê os arquivos e executa tarefas. Login com conta Google.
- O autor cita dois modelos novos dentro dele ("Neon", comparado ao Opus, e "Hydrogen", no plano
  gratuito, comparado ao Sonnet). Confirmado em 24/12/2026: a API do AI Studio lista
  `gemini-4-neon` e `gemini-4-hydrogen`, além de `antigravity-preview-latest`.
- O projeto pode ficar no computador ou na nuvem (Drive/GitHub). O agente consulta as pastas
  sozinho, então não é preciso reenviar o material a cada pedido.

### Os passos, como o autor faz

1. **Projeto**: nova conversa → novo projeto → pasta "Motion Design Antigravity".
2. **Referências**: 3 vídeos do estilo desejado (ele usa o Pinterest, busca "motion design").
   Não é para publicar, é para o agente aprender.
3. **Análise quadro a quadro.** O prompt pede para analisar "todos esses vídeos quadro a quadro",
   extrair movimentos, cores e estilo de edição, recortes, rotoscopia, movimento e suavização
   (easing). Um vídeo de 30 s tem cerca de 900 quadros; olhar só um ou dois não captura o estilo.
   Resultado: uma **biblioteca** com os looks (Look A, Look B…) e as "ondas" (ritmo) de cada vídeo.
4. **Transformar em habilidade**: comando `/learn` para virar skill. "Ele replicou, mas ainda
   não aprendeu"; a skill é o que fixa o aprendizado.
5. **Prova de réplica**: pedir que refaça exatamente um dos vídeos e comparar lado a lado com o
   original. Se não ficar igual, ele não entendeu.
6. **Busca de mídia livre**: liberdade para buscar imagens e vídeos no **archive.org** (sem
   geradores, sem plugins). O Google também tem o Nano Banana (imagem) e vozes por IA.
7. **Salvar cada passo do fluxo** para replicar com qualquer ideia: "não quero que copie sempre o
   mesmo estilo; crie o seu baseado nele". A IA propõe um roteiro e o usuário aprova.
8. **Plano de edição**: precisa ter **batida, tempo, duração, narração, ambientação e movimentos**
   por parte. Se não vier assim, o agente não entendeu motion design; mostre um print de um
   planejamento de edição como exemplo. "É o vídeo em partes; se ele entende as partes, conecta tudo."
9. **Voz e efeitos**: pedir para escolher a voz e melhorar os efeitos sonoros, buscando biblioteca
   de efeitos e trilhas. O agente usou a **API do Gemini** (TTS) e gerou **6 vozes de amostra**
   para escolher, inclusive femininas.
10. **Custo**: no exemplo gastou 26% da cota semanal. O caro é ler o estilo e montar a biblioteca;
    depois dá para fazer 10 a 15 vídeos por dia gastando pouco.
11. **Viralizar**: pegue um vídeo viral, peça para refazer **no seu estilo** e faça cerca de
    **3 versões** variando gancho, tipo de história e tipo de edição. Vale para Reels e YouTube.

### Como adaptamos

| No vídeo | Aqui |
|---|---|
| Antigravity (agente) | Claude Code (sessão de nuvem ou desktop) |
| Projeto na pasta | `.claude/skills/video-flow-studio` + `estilos/` |
| Análise quadro a quadro | `analisar_referencia.py`: quadros, cortes, plano médio + Gemini assistindo ao vídeo |
| `/learn` | `estilos/<nome>/ESTILO.md`, atualizado a cada vídeo |
| Nano Banana e vozes | `gemini_imagem.py` e `gemini_tts.py` pela API do AI Studio |
| Cenas geradas | Google Flow (Veo), com prompts gerados do plano |
| Montagem em código | Estúdio de Vídeo + FFmpeg (já usados nos vídeos Porto 2 Life e Black November) |

Ganho principal para nós: o **Gemini TTS aceita direção em linguagem natural**, então dá para pedir
"sotaque pernambucano de Recife", o que as vozes locais (Piper) não fazem.
