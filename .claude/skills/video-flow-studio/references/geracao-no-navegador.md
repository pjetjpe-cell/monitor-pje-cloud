# Gerar nos sites de IA pelo navegador (login Google)

Quando a geração não cabe nas APIs (sem crédito, sem chave, ou o recurso só existe na tela), o
Claude gera nos próprios sites, clicando no **Chrome do usuário** (Claude in Chrome: carregue antes
a skill `chrome-browser`). Sem esse navegador conectado, entregue o kit de prompts e pare.

## Contas (ordem definida pelo escritório em 26/12/2026)

1. dipallacioenterprise@gmail.com
2. dipallacio@gmail.com
3. pjetjpe@gmail.com
4. as demais contas Google já logadas no Chrome

Use a primeira. Quando os créditos de um site acabarem nela, saia e entre com a seguinte.

- Sempre **"Entrar com o Google"** e escolha a conta na lista. **Nunca digite senha nem código de
  verificação**, e nunca peça isso ao usuário: se o Google pedir, pare e avise.
- Na primeira vez em cada site, a tela de permissão do Google e os termos de uso são do usuário:
  mostre a tela e espere ele confirmar.
- Não crie contas novas só para ganhar créditos grátis; use as contas que já existem e respeite os
  termos de cada site.
- **Tela de pagamento, assinatura ou cartão: pare e pergunte.** Nada é comprado sem o usuário.

## Roteiro por site

| Site | Para quê | Onde |
|---|---|---|
| Google Vids | vídeo com avatar falando, cenas Veo, montagem; usa os créditos da conta Google | vids.google.com |
| Google Flow | cenas filmadas (Veo), Ingredients to Video com o personagem | labs.google/fx/tools/flow |
| Kling AI | imagem → vídeo, avatar falando com sincronia labial, troca de personagem | klingai.com |
| PixVerse | imagem → vídeo curto, efeitos, fala com sincronia labial | app.pixverse.ai |
| Higgsfield (web) | Kling, Seedance, Intone (avatar falante) e voz Marisol | higgsfield.ai |
| App Gemini / AI Studio | imagens Nano Banana de graça pela interface | gemini.google.com, aistudio.google.com |

Em cada site:

1. Aba nova. Conferir no canto superior que a conta é a da vez.
2. Ler o saldo de créditos na tela e estimar o custo antes de gerar. Se não der, troque de conta.
3. Subir a referência do personagem (pasta `VIDEOS e AVATAR / <NOME> / KIT PARA GERAR`) e colar o
   prompt do kit. Formato 9:16 para Reels, 8 a 10 s.
4. Gerar no modo mais barato para testar; refazer no melhor só o que for aprovado.
5. Baixar o resultado e subir em `VIDEOS e AVATAR / <NOME> / GERADOS` com o nome
   `AAAA-MM-DD - <site> - <o que é>.mp4`.
6. Conferir quadros contra a ficha do personagem (NUNCA MUDA / REPROVA NA HORA) antes de entregar.
7. Anotar aqui o que funcionou: botões, limites, créditos por geração. Esta página deve melhorar a
   cada uso.

## Diário de uso

| Data | Site | Conta | O que gerou | Créditos | Observação |
|---|---|---|---|---|---|
| 2026-12-26 | API do Gemini (Nano Banana, pela nuvem do Claude) | chave do proxy | nada: as 3 imagens da Gil (prompts 1 a 3) | 0 | Plano gratuito com cota 0 em todos os modelos de imagem (`gemini-3-pro-image`, `3.1-flash-image`, `2.5-flash-image`, `3.1-flash-lite-image`): HTTP 429, `limit: 0`. Só funciona com faturamento no projeto da chave. |
| 2026-12-26 | Higgsfield (conector) e Picsart (conector) | contas conectadas | nada | 0 | Saldo de 0,4 crédito no Higgsfield e 1 no Picsart. O usuário não vai comprar créditos no Higgsfield: não usar sem ele pedir. |
| 2026-12-26 | Claude in Chrome | — | nada | 0 | Sessão na nuvem, sem a extensão. O PC não oferece pastas a sessões na nuvem. Gerar pelos sites exige uma sessão local no app Claude do PC, com o Chrome aberto. |
