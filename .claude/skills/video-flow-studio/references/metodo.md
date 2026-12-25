# O método do vídeo de referência

Fonte: YouTube `XAy4qR8msG0`, tutorial em português sobre fazer vídeos de motion design com o
**Google Antigravity** (estudado em 08/12/2026 pela transcrição automática).

## O que é o Antigravity, segundo o vídeo

- IDE agêntica gratuita do Google, "praticamente igual ao Claude Code": abre uma pasta de projeto,
  lê os arquivos e executa tarefas. Login com conta Google.
- O autor cita dois modelos novos dentro dele ("Neon", comparado ao Opus, e "Hydrogen", no plano
  gratuito, comparado ao Sonnet). Confirmado em 24/12/2026: a API do AI Studio lista
  `gemini-4-neon` e `gemini-4-hydrogen`, além de `antigravity-preview-latest`.
- O projeto pode ficar no computador ou na nuvem (Drive/GitHub). O agente consulta as pastas
  sozinho, então não é preciso reenviar o material a cada pedido.

## Os passos, como o autor faz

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

## Como adaptamos

| No vídeo | Aqui |
|---|---|
| Antigravity (agente) | Claude Code (sessão de nuvem ou desktop) |
| Projeto na pasta | `.claude/skills/video-flow-studio` + `estilos/` no repositório; cópia na pasta CLAUDE do Drive |
| Análise quadro a quadro | `analisar_referencia.py`: quadros, cortes, plano médio + Gemini assistindo ao vídeo |
| `/learn` | `estilos/<nome>/ESTILO.md`, atualizado a cada vídeo |
| Nano Banana e vozes | `gemini_imagem.py` e `gemini_tts.py` pela API do AI Studio |
| Cenas geradas | Google Flow (Veo), com prompts gerados do plano |
| Montagem em código | Estúdio de Vídeo + FFmpeg (já usados nos vídeos Porto 2 Life e Black November) |

Ganho principal para nós: o **Gemini TTS aceita direção em linguagem natural**, então dá para pedir
"sotaque pernambucano de Recife", o que as vozes locais (Piper) não fazem.
