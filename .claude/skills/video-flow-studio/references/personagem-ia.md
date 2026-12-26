# Personagem de IA: criar uma vez, usar em vários vídeos

Aprendido em 24/12/2026 de dois Shorts (o Gemini assistiu aos vídeos pelo link):

- `bRI7ubgxNQw`, Julio Kapp, "Crie seu próprio personagem de IA e transforme ele em vários vídeos!"
- `Hf99zcaCyy0`, "Como criar qualquer personagem IA 100% gratuito"

## O que os vídeos ensinam

**Ideia central:** um personagem fixo vira o "rosto" do canal. Você grava (ou reaproveita) um vídeo
e troca a pessoa pelo personagem. O personagem pode ser trocado quando quiser.

| Vídeo | Ferramentas | Passo a passo |
|---|---|---|
| Julio Kapp | Real Oficial → "Real Xablau" (web) | envia o vídeo (MP4/MOV, 2 a 60 s), aceita os termos, corta o trecho, envia a foto do personagem, descreve **quem sai do vídeo** ("a mulher de vestido vermelho, no meio"), clica em "Trocar personagens"; fica pronto em minutos |
| Segundo Short | Google Imagens → ChatGPT → app Manus | imagem de referência → ChatGPT gera a versão realista → você grava o vídeo → Manus rastreia rosto, corpo, luz e lábios e depois aplica o personagem |

Dicas dos vídeos: descreva quem sai pela aparência (roupa, cor, posição) e não pelo nome; grave
com luz constante e movimentos claros; gere o personagem já em 9:16; escolha se ele mantém a sua
roupa ou usa a dele.

**O que NÃO copiamos:** os dois vídeos usam personagens com direitos autorais (Vector, de
"Meu Malvado Favorito"; Dora Aventureira) e sugerem pegar vídeos virais de outros criadores e
trocar a pessoa. Para a DI PALLACIO isso é proibido: violação de direitos autorais e de imagem, e
publicidade enganosa para um escritório de advocacia. Aqui o personagem é **original** e o vídeo
base é **gravação nossa** (ou com licença).

## Como fazemos (Flow + AI Studio)

1. **Definir o personagem** (uma vez): nome, idade aparente, estilo, roupa fixa, cenário, tom de
   voz. Original, sem lembrar uma pessoa real ou um personagem existente. Se for baseado em alguém
   do escritório, só com autorização por escrito.
2. **Ficha do personagem** (Nano Banana): use o prompt "ficha" de `modelos/prompts-personagem.md`.
   - Com faturamento: `python3 scripts/gemini_imagem.py --formato 16:9 --prompt "<ficha>" --saida personagem/ficha.png`
   - Sem faturamento (grátis): cole o prompt no app Gemini, no AI Studio ou no gerador de imagem do Flow.
   - Depois gere 2 retratos 9:16 (frente e 3/4) usando a ficha como `--ref`, para servir de
     "ingrediente" no Flow. Salve em `personagem/` e na pasta do Drive.
3. **Vídeo base:** grave de 5 a 10 s por plano, celular na vertical, luz de frente e constante,
   fundo simples, gestos claros, olhando para a câmera.
4. **Troca (escolha uma rota):**
   - **Google Flow, Ingredients to Video** (preferida): suba os retratos do personagem como
     ingrediente e descreva a ação do seu vídeo base no prompt (prompt "cena" do modelo). O Veo
     recria a cena com o personagem; a fala pode vir no prompt, entre aspas.
   - **Flow com vídeo de referência**: se a conta mostrar a opção de usar um vídeo como referência
     de movimento ou de trocar o personagem, use o prompt "troca" do modelo. Confira na tela, porque
     os recursos mudam por plano.
   - **Alternativas pagas já conectadas ao Claude:** Higgsfield (`motion_control` para um personagem,
     "Isekai" para trocar pessoas). Antes de usar, estime e confirme o custo com o usuário.
   - **Ferramentas dos vídeos** (Real Xablau, Manus): servem, mas os arquivos saem da nossa conta
     Google. Só com vídeo próprio e sem dados de clientes.
5. **Voz:** a voz escolhida nas amostras (`gemini_tts.py`) narra por cima. Se o personagem falar em
   quadro, prefira gerar a fala no próprio Veo (o prompt tem a frase entre aspas) para a boca
   acompanhar, ou faça a troca sobre um vídeo em que você já fala o texto.
6. **Reaproveitar:** o mesmo personagem entra em vários roteiros (gancho → conteúdo → CTA). Guarde
   ficha, retratos, voz escolhida e prompt-base em `estilos/<personagem>/PERSONAGEM.md`.

## Regras

- Personagem original; nada de personagens de filmes, desenhos ou marcas, nem de pessoas famosas.
- Rosto ou voz de pessoa real só com autorização por escrito.
- Vídeo base nosso ou licenciado; nunca o vídeo viral de outro criador.
- Avise que é conteúdo gerado por IA quando a plataforma pedir (Instagram, TikTok e YouTube têm o selo).
- Publicidade da advocacia (Provimento OAB 205/2021): o personagem informa, não promete resultado.

## Personagens já criados

| Nome | Tipo | Ficha e kit | Voz |
|---|---|---|---|
| Gil | virtual (confirmado pelo escritório em 25/12/2026) | Drive `VIDEOS e AVATAR / GIL` | Marisol (Seed Audio, Higgsfield) |
