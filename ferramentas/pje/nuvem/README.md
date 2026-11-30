# Varredura da Consulta Pública do PJe a partir da nuvem

Roda sem o PC do escritório e sem login. Dados de cliente **não** entram aqui: `varredura.json`,
`docs.json` e `estados.json` ficam só no Drive privado (este repositório é público).

```
cd ferramentas/pje/nuvem
node varrer.mjs 01/11/2026 30/11/2026 --adv "Gilzielle Veloso=55134,Weiden Dutra=63351,Luan Victor=64995" --extra "Fulano=0000000-00.2026.8.17.2730"
node docs.mjs                                   # inteiro teor de despachos e decisões (abre sem login)
node ../ativador.mjs --varredura varredura.json --docs docs.json --saida estados.json
```

O que aprendi rodando (30/11/2026):
- O proxy do ambiente rejeita URLs com `;jsessionid=`: `lib.mjs` tira o trecho antes de continuar.
- A página só passa o desafio do AWS WAF se o host `*.token.awswaf.com` estiver liberado no ambiente.
- Campo "letra" da OAB: não preencher (com "D" a busca do Weiden deu timeout em todas as tentativas).
- Ritmo: 6 a 8 s entre consultas e contexto novo a cada falha, ou o WAF passa a devolver 202.
- A tela de detalhes (`/1g/ConsultaPublica/DetalheProcessoConsultaPublica/...ca=`) mostra vara, partes e
  movimentações com data e hora; despachos e decisões abrem em `documentoSemLoginHTML.seam`.
- A consulta pública não mostra guia/boleto/comprovante de custas.
