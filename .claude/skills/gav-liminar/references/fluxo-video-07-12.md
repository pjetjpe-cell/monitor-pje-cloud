# Passo a passo do vídeo "liminar, geração de taxa e email" (07/12/2026)

Tela do escritório (Windows, Chrome com várias abas: PJe, Claude, Gmail). Duração
~1 min 55 s. Cada passo abaixo foi visto no vídeo; o que é inferência está marcado.

| # | Onde | O que faz | O que se vê / conferir |
|---|---|---|---|
| 1 | PJe logado → "Consulta processos" (filtro: advogada Gilzielle Veloso, Ipojuca - Varas) | Lista dos processos com a última movimentação; seleciona a linha "Concedida em parte a Antecipação de Tutela" | A coluna de movimentação mostra quem recebeu tutela |
| 2 | VISUALIZAR → autos digitais (`ConsultaProcesso/Detalhe/listAutosDigitais.seam`) | Abre a **Decisão** da tutela | Texto: defere o parcelamento das custas em 6 vezes (1ª parcela em 15 dias, sob pena de cancelamento da distribuição) e a tutela de urgência: **suspensão da exigibilidade das parcelas vencidas e vincendas, taxas condominiais e IPTU, e proibição de negativação**; sem audiência de conciliação; cita a ré; réplica em 10 dias |
| 3 | Barra de endereço do Chrome | Libera o pop-up: "Sempre permitir pop-ups e redirecionamentos de pje.cloud.tjpe.jus.br" → Concluído | Sem isso o PDF não abre ("o documento solicitado está sendo gerado") |
| 4 | Visualizador de PDF (`docs-1g-minio-api.pje...`) | Ícone de download; "Confirma o download do documento?" → OK | Arquivo `<NPU>-<id>-decisao.pdf`, 3 págs., ~41 KB. **Página 1 = capa:** Número, Classe, Órgão julgador, Última distribuição, **Valor da causa**, Assuntos, Sigilo, Justiça gratuita? NÃO, Pedido de liminar? SIM, partes e advogados |
| 5 | Claude (chat "TERMO RECEBIMENTO 2", projeto PROCESSOS MULTIPROPRIEDADE) → artefato "Termos de Taxa Operacional" | Pedido anterior ao Claude: "não precisa de CPF; deixe o texto final alinhado" — artefato atualizado no mesmo link | Gerador "Termo de recebimento · taxa operacional": 1 Decisão do processo (soltar o PDF; "Junte a procuração para trazer a fração e os honorários"; ou colar o texto), 2 Conferência, 3 Dados do termo |
| 6 | Artefato | Anexa o PDF da decisão (Abrir → Downloads) | Conferência: "Decisão de 07/12/2026 suspende as parcelas — lido no dispositivo da decisão" + trecho da decisão. Alertas: "Procuração ou contrato de honorários não foi fornecido: fração da taxa, valor fixo, honorários de êxito e gatilho não puderam ser extraídos" e "Multa diária pedida pela autora não foi apreciada expressamente na decisão" |
| 7 | Artefato → Dados do termo | Campos preenchidos da decisão: Cliente (pagante), Processo, Vara e comarca, Data da decisão, Data do termo (hoje), "O que a decisão determinou" (editável) | Ex.: "suspendeu a exigibilidade das parcelas vencidas e vincendas, taxas condominiais e IPTU, além de vedar a negativação" |
| 8 | Artefato → Taxa operacional | Escolhe a fração: **0,5 SM · 2/3 SM · 1 SM · Valor fixo**; campo Êxito (%) opcional | 2/3 × R$ 1.621,00 = **R$ 1.080,67** (mostra o cálculo). Fração e êxito "variam por cliente: confira na procuração" |
| 9 | Artefato → Prévia do termo | **Baixar PDF** (também Baixar HTML / Copiar HTML) | Arquivo `TERMO_RECEBIMENTO_TAXA_OPERACIONAL_<CLIENTE>.pdf`, ~48 KB, 1 página: cabeçalho PALLACIO ("Amigos, Família, Advogados e Associados"), faixa "PRAZO PARA PAGAMENTO: 24 HORAS — A decisão de 07/12/2026 suspendeu …, tornando exigível a taxa operacional informada para o caso", PAGANTE (nome, processo, vara), RECEBEDOR, caixa **R$ 1.080,67 / mil e oitenta reais e sessenta e sete centavos / TAXA OPERACIONAL 2/3 do salário mínimo / Pagamento único na suspensão**, DADOS PARA PAGAMENTO PIX |
| 10 | Chrome abre o PDF baixado (`file:///…/Downloads/…`) | Confere o termo | Cliente, processo, vara, valor e PIX corretos; **sem CPF** |
| 11 | Gmail da Di PALLACIO → Enviados → e-mail anterior "DECISAO –" | Seleciona o texto de tranquilização (3 parágrafos) e copia | É o texto de `frases.md` |
| 12 | Gmail → Escrever | Para: (no vídeo, o próprio DI PALLACIO como teste; na prática o e-mail do cliente); Assunto: **LIMINAR**; cola o corpo | Rascunho salvo automaticamente |
| 13 | Gmail → anexar | Anexa, da pasta Downloads, **o termo (PDF) e a decisão (`…-decisao.pdf`)** | Os dois anexos aparecem no rascunho |
| 14 | Gmail → Enviar | "Enviando…" | (No vídeo termina no envio; a regra do agente é parar no rascunho e esperar "pode enviar".) |

## Diferenças em relação ao que existia antes

- A skill de usuário `taxa-operacional-gav` (mais antiga) pedia CPF e trazia como
  recebedor outro advogado e a chave PIX por CPF. No vídeo o termo **não tem CPF**
  e o recebedor é uma empresa (nome, subcoordenador, CNPJ, chave PIX por e-mail).
  Vale o vídeo; confirmar com o usuário se o recebedor mudou de vez.
- O gerador agora **lê a decisão**: o PDF tem de ser a decisão do cliente certo e
  ela tem de suspender as parcelas.

## Para saber mais

Valor da causa: aparece na capa do PDF baixado (passo 4). Serve para ordenar os
processos por valor sem depender do nome das pastas do Drive.
