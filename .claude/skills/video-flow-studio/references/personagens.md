# Personagens

## Onde está cada coisa

- **Fichas:** `ferramentas/personagens/elenco.json` (pública). A versão com IDs do Drive fica na coleção `personagens` do Estúdio de Vídeo; grave-a como `elenco.local.json` ao começar. A cópia privada só acrescenta IDs, voz e autorização: aparência e regras valem as da pública.
- **Referências:** pasta "VIDEOS e AVATAR" no Drive, uma subpasta por personagem. Baixe a imagem oficial antes de gerar.
- **Ferramenta:** `personagens.py` (`elenco`, `cena`, `validar`, `prompts`, `quadros`, `emenda`, `rota`).
- Ao enviar imagem ou vídeo pelo conector do Drive, use `disableConversionToGoogleType: true`; sem isso o PNG vira documento de texto.

## Continuação perfeita

- `ultimo.png` da cena anterior é o **primeiro quadro** da próxima (`"continua": true`).
- Anexe sempre também a imagem oficial. Só com o último quadro o rosto muda um pouco a cada cena.
- `personagens.py emenda A.mp4 B.mp4`: menos de 3 é perfeita; 7 ou mais está quebrada.
- Mudou ambiente, roupa ou personagem? É corte. Gere primeiro a imagem parada no lugar novo, revise, e só então anime.
- Para esconder um corte: mesma ação dos dois lados, objeto que passa na frente da câmera, ou som que entra antes da imagem.

## Roupa e lugar

- Outra roupa só se estiver em `trajes` da ficha (`"traje": "fim_de_semana"`).
- Nada de lugar ou empresa real, nem desfocado. Cenário genérico, sem nome nem logotipo.

## Voz

- **Já escolhida** (`voz.situacao = "escolhida"`): use a mesma sempre, sem mudar velocidade nem tom. Motor `higgsfield`: `seed_audio`, `voice_type: preset` e o `voz.id` da ficha; o plano grátis aceita uma geração por vez. Sem saldo, avise antes de trocar: voz diferente quebra a continuidade.
- **Nova, sintética:** `scripts/gemini_tts.py amostras` com a `direcao` da ficha. O usuário escolhe; grave motor e nome na ficha.
- **Clone de pessoa real:** só com `autorizacao.situacao = "assinada"`. Sem o termo, use voz sintética ou a gravação que a pessoa fez para aquele vídeo.
- Clipe do Flow ou do Vids traz outra voz. Se não for a da ficha, monte sem som e com legenda, ou com a narração por cima.
- Escreva o nome como se fala: "Di Palácio".

## Personagem novo

1. Referência: imagem criada do zero, ou foto de quem autorizou por escrito. Original, sem lembrar pessoa famosa nem personagem com dono. Prompts em `modelos/prompts-personagem.md`.
2. Descreva só o que se vê: rosto, cabelo, pele, acessórios, roupa. Cada traço em português e inglês.
3. Liste em `contradiz` o que ele nunca pode ter.
4. Crie a subpasta no Drive, grave a ficha no Estúdio e em `elenco.json`, rode `personagens.py pagina` e os testes.

## Pôr o personagem no movimento de um vídeo nosso

Grave de 5 a 10 s por plano, luz de frente, fundo simples. No Flow, junte o vídeo base e a imagem do personagem e use o pedido "troca" do modelo. O vídeo base é gravação nossa ou licenciada. Alternativa paga: `motion_control` do Higgsfield; mostre o custo antes.
