# Google Flow (labs.google/flow)

Ferramenta do Google para filmes com IA, movida pelos modelos **Veo**. Não tem API pública: o
Claude opera pelo navegador do usuário (Claude in Chrome ou o navegador do app Claude),
**logado na conta Google do escritório**. Sem navegador disponível, entregue o `flow_prompts.md`
e peça para o usuário colar.

## Antes de gerar

1. Abra `https://labs.google/fx/tools/flow` numa **aba nova**.
2. Confira a conta no avatar (canto superior direito). Se for outra, pare e avise.
3. Veja o saldo de créditos na tela. Anote antes e depois de cada lote.
4. Crie um projeto com o nome do vídeo (ex.: "DI PALLACIO · Black November").

## Modos

| Modo | Quando usar |
|---|---|
| Text to Video | plano a partir só do prompt |
| Frames to Video | quadro inicial (e opcionalmente final) feito no Nano Banana: controla composição e continuidade |
| Ingredients to Video | junta personagem, objeto e cenário de imagens separadas: mantém o mesmo personagem em vários planos |
| Scene builder (Extend / Jump to) | estende um plano ou corta para o próximo mantendo a cena |

Configurações por geração: formato (9:16 para Reels, 16:9 para YouTube), modelo (Fast para
testar, Quality para a versão final), número de saídas (2 é suficiente). Clipes saem com cerca
de 8 s e, nos modelos atuais, com som; tiramos o som deles na montagem quando há narração e trilha.

## Prompts

- Sempre comece com o **prefixo de estilo** do `ESTILO.md` (paleta, luz, lente, grão,
  "no text, no logos"). É o que faz planos diferentes parecerem do mesmo filme.
- Escreva em inglês: sujeito + ação + ambiente + câmera + luz + som. Uma ação por plano.
- Texto na tela, números e logos **não** vão para o Flow (sai ilegível): ficam no Estúdio.
- Pessoas: genéricas e fictícias. Nunca peça o rosto de alguém real.

## Depois de gerar

1. Assista às saídas e escolha a melhor. Se nenhuma servir, ajuste o prompt antes de gastar de novo.
2. Baixe em 1080p para `clipes/NN-descricao.mp4`.
3. Registre no `plano.json`: prompt final, modelo, créditos gastos.
4. Para levar à nuvem do Claude: suba os clipes na pasta do projeto no Drive.

## Limites

Créditos e modelos mudam com o plano da conta (gratuito, Google AI Pro, Ultra). Não presuma
valores: leia na tela e informe o usuário antes de um lote grande.

## Aprendido na prática

- Clique na caixa do pedido e espere ela esvaziar antes do próximo envio; senão os textos se misturam.
- Janela baixa joga o texto na busca: use uma janela com pelo menos 1100 px de altura.
- "Falha ao gerar áudio" aparece em cena que sugere conversa. Escreva: `no speech. Audio: quiet room tone, nobody talks`.
- Download que ficou `.tmp`: confira com `editar.py ficha` antes de usar.
- Clipe com tarja preta: `montar` já corta para preencher a tela.
- Referência de vídeo: até 10 s. Teste no modelo rápido; o de maior qualidade só na versão final.
- A imagem inicial pesa mais que o texto. Se a primeira saída veio ruim, troque a imagem antes de repetir o pedido.
- Refaça só a cena ruim, nunca o vídeo todo.
- O Veo pode voltar ao quadro inicial, em fusão, no último meio segundo. Olhe os quadros finais e corte antes disso (`ffmpeg -t 7.45`). No pedido: `single continuous take, no dissolve, no loop transition; end on a stable clean frame`.
- No modo Frames não dá para anexar a imagem oficial junto. O primeiro quadro carrega a identidade, então ele precisa já ter sido aprovado contra a oficial. O rosto afina um pouco a cada continuação: depois de 2 seguidas, recomece de uma imagem aprovada.
