# Memória — estudos para concurso (Delegado PCMA / PCPI)

Este arquivo é a memória que sobrevive ao chat. Leia-o no começo de qualquer
pedido sobre PDFs de estudo. O `/apagador-chat` o atualiza (aqui no repositório e
na cópia do Drive, Google Doc "MEMORIA CLAUDE - Estudos", conta pjetjpe) antes de o
usuário limpar a conversa.

## Como o usuário quer ser atendido

- Português, direto. **Não fazer perguntas** que dá para resolver sozinho: ele já
  reclamou ("pergunta demais, isso me cansou"). Decidir, fazer e avisar o critério.
- Ele aceita tudo ("aceite tudo", "permitir sempre"); não pedir confirmação de
  rotina. Continua valendo: nunca apagar original sem backup.
- Entregar: o arquivo no chat (SendUserFile) **e** na pasta certa do Drive.

## Máquinas e contas

- PC: **DESKTOP-TO80D26** (Desktop Commander, id `47179f8d-bb8a-4e29-96cc-1e7041e3e218`),
  usuário `C:\Users\gigica`. Python 3.12 com PyMuPDF (fitz), Playwright, pypdf.
  No PowerShell usar `$env:PYTHONIOENCODING='utf-8'`. Criar pasta antes de write_file.
  `start_process` remoto só espera 3 s: depois `read_process_output`.
- Google Drive para Desktop no PC (cada conta numa letra):
  | Letra | Conta | Pasta da conta em DriveFS |
  |---|---|---|
  | G: | leodecs14estudar@gmail.com | — |
  | H: | dipallacioenterprise@gmail.com | 106288628127211009255 |
  | I: | pjetjpe@gmail.com (a do conector desta sessão) | — |
  | J: | dipallacio@gmail.com | — |
- O conector Google Drive da sessão só vê a conta **pjetjpe**. Pasta de outra conta:
  `ferramentas/estudos/drive_pasta.py <ID>` no PC dá o caminho local.
- Scripts antigos no PC: `C:\Users\gigica\scripts-memberkit\` (as versões oficiais
  agora estão em `ferramentas/estudos/` no repositório).

## Pastas que importam

| O quê | Onde |
|---|---|
| **Questões circuladas em azul (reduzidas)** — destino padrão de "separa as azuis" | `H:\Meu Drive\DELEGADO PCMA\PROVAS COMENTADAS\Provas comentadas por matéria\SÓ Reduzidas` (Drive ID `1oKfxeTkLtvEpikWtng5K9YiES4Q_fi1b`, conta dipallacioenterprise) |
| Orais PCPI por matéria (RESPOSTAS completos) | H:, pasta Drive `1hTBRG51JWKQn2_xwQopASOop7W4ZQWxh` › "ORAL PCPI - POR MATÉRIA" › `01 - Direito Penal`, `02 - Direito Processual Penal`, `05 - Direitos Humanos`… |
| Orais extraídas por assunto | `I:\Meu Drive\ORAL PCPI - Assuntos extraidos` e `Downloads\Orais PCPI por assunto` |
| Downloads do Memberkit (prova oral PCPI) | `C:\Users\gigica\Downloads\Delegado PI - Prova Oral\Meta 01..45` |
| Backup dos originais antes de destaques | `C:\Users\gigica\Downloads\BACKUP originais antes dos destaques` |

Arquivos de RESPOSTAS usados nas orais (dentro de "ORAL PCPI - POR MATÉRIA"):
- DH: `05 - Direitos Humanos\Direitos Humanos - RESPOSTAS - Completo (Metas 01 a 45).pdf`
- DP: `01 - Direito Penal\Direito Penal - RESPOSTAS - Completo (Metas 01 a 45)-1.pdf`
- PP: `02 - Direito Processual Penal\Direito Processual Penal - RESPOSTAS - Completo (Metas 01 a 45).pdf`
- Evitar "Direito Penal - RESPOSTAS - Completo .pdf" (15 MB, trava).

## Registro do que já foi feito

| Data | Pedido | Resultado |
|---|---|---|
| 2026-11 | Baixar PDFs do curso Memberkit "PROVA ORAL PCPI" (288817) | 90 PDFs em 45 pastas `Meta NN` |
| 2026-11 | Reduzir às circuladas em azul: Medicina Legal, Empresarial, Civil, Direitos Humanos | SÓ Reduzidas: ML 15 q, Empresarial 9, Civil 10; DH não tinha azul → versão com todas as 28 |
| 2026-11 | Orais por assunto | 4 PDFs: Sistema global/regional DH (17 q), OIT (6), Convenção de Palermo (DP 41.1 + DH 36.10), Indulto (DP 36.1, 42.1 + PP 19.4) |
| 2026-11 | Repor no original os destaques do PDF de Indulto | 308 destaques no Penal (p. 218–222, 262–265), 47 no Processo Penal (p. 112–114); backups feitos |
| 2026-12-04 | CPP (questões circuladas) PC-MA 2026 — só azuis | `Processo Penal (CPP) - circuladas em azul.pdf` em SÓ Reduzidas: 15 de 45 (Q43, Q44, Q46, Q59, Q32, Q38, Q62, Q86, Q88, Q102, Q47, Q50, Q55, Q34, PC-MA Q73), 30 p., 1,7 MB |

Specs das orais (questões "META.QUESTÃO"):
- Sistemas global e regional — DH 5.9, 5.10, 6.9, 7.10, 8.9, 8.10, 9.10, 10.9, 10.10, 12.10, 19.9, 19.10, 20.9, 20.10, 24.9, 26.10, 29.9
- OIT — DH 13.9, 15.9, 15.10, 30.10, 34.9, 45.9 (destacar "OIT", "Organização Internacional do Trabalho")
- Palermo — DP 41.1 + DH 36.10
- Indulto — DP 36.1, 42.1 + PP 19.4 (destacar "indulto")

## Em aberto

- Oferecido e não respondido: aplicar os destaques do Indulto também nos arquivos
  "Bloco a bloco" (Penal Bloco 08 e 09, Processo Penal Bloco 04).
- Pedido abandonado: "um geral apenas de tributário" (não foi retomado).
