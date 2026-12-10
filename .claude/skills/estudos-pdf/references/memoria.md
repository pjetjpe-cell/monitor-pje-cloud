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
  | G: | conta de estudos | — |
  | H: | conta do escritório (enterprise) | 106288628127211009255 |
  | I: | conta pjetjpe (a do conector desta sessão) | — |
  | J: | conta pessoal do escritório | — |
- O conector Google Drive da sessão só vê a conta **pjetjpe**. Pasta de outra conta:
  `ferramentas/estudos/drive_pasta.py <ID>` no PC dá o caminho local.
- Scripts antigos no PC: `C:\Users\gigica\scripts-memberkit\` (as versões oficiais
  agora estão em `ferramentas/estudos/` no repositório).

## Pastas que importam

| O quê | Onde |
|---|---|
| **Questões circuladas em azul (reduzidas)** — destino padrão de "separa as azuis" | `H:\Meu Drive\DELEGADO PCMA\PROVAS COMENTADAS\Provas comentadas por matéria\SÓ Reduzidas` (Drive ID `1oKfxeTkLtvEpikWtng5K9YiES4Q_fi1b`, conta do escritório, H:) |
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
| 2026-12-05 | Aulas em vídeo do G7: saída temporária, prisão domiciliar, TCO, ação popular, ação civil | 10 blocos copiados para pasta temporária no Drive pjetjpe (mapa na seção "Curso G7"); pasta mandada para a lixeira em 2026-12-10 |
| 2026-12-10 | G7: penas dos crimes ambientais para PF e PJ | Blocos 2, 3 e 4 + roteiro e slides copiados para pasta temporária (exclusão agendada 2026-12-11) |

Specs das orais (questões "META.QUESTÃO"):
- Sistemas global e regional — DH 5.9, 5.10, 6.9, 7.10, 8.9, 8.10, 9.10, 10.9, 10.10, 12.10, 19.9, 19.10, 20.9, 20.10, 24.9, 26.10, 29.9
- OIT — DH 13.9, 15.9, 15.10, 30.10, 34.9, 45.9 (destacar "OIT", "Organização Internacional do Trabalho")
- Palermo — DP 41.1 + DH 36.10
- Indulto — DP 36.1, 42.1 + PP 19.4 (destacar "indulto")

## Curso G7 (vídeos) — onde está cada tema

Os cursos G7 2026 estão compartilhados com a conta pjetjpe (o conector acha com
`search_files`). Vídeos nomeados "26 - DISCIPLINA - PROFESSOR - AULA N - BLOCO N";
as pastas de aula só dizem "AULA 10" etc., então o tema se acha pelo **sumário do
ROTEIRO DE AULA** (fullText search) e o bloco pelos marcadores "Bloco N" dentro dele.
- Intensivo Anual 2026 `1xsCHQ7oGydwB3J9NJ9ev8nxVd58nIsma` › "- Legislação Penal Especial" `1bPenCkf3GmL72NHqnqgTei2u4j9dn75D`
- Delegado Civil e Federal 2026.1 `13er2vgIyuXtbfOUbb4we2sHIAjznEMl7` › "13. DIREITO PROCESSUAL PENAL" `17m_SSQA4NgbWVNQKo3pKx2dfqB-JOoo_`
- Cópias próprias do Intensivo I (Renato Brasileiro, Cleber Masson) já estão no Meu Drive pjetjpe.

| Tema | Aula / bloco |
|---|---|
| Saída temporária | LPE – Execução Penal IV (Silvio Maciel), Blocos 1–2 |
| Prisão domiciliar (LEP) | LPE – Execução Penal III (Silvio Maciel), Bloco 1 |
| Prisão domiciliar (CPP) | Delegado – DPP Flávio Rolim, AULA 13 (vídeos "Prisão Preventiva Aula 4"), Bloco 4 |
| TCO | LPE – JECRIM I (Renato Brasileiro), Bloco 6 |
| Ação popular (Lei 4.717) | Disc. Complementares – Processo Coletivo (Vitorelli), Aula 7, Blocos 2–4 |
| Ação penal popular | Intensivo I – DPP Renato Brasileiro, Aula 10, Bloco 2 |
| Ação civil ex delicto | Intensivo I – DPP Renato Brasileiro, Aula 10, Bloco 5 |
| Ação civil pública | Processo Coletivo (Vitorelli), Aulas 1–6 (competência/legitimados: Aula 3) |
| Crimes ambientais – penas PF e PJ | LPE – Crimes Ambientais (Silvio Maciel, aula única, pasta `10oNQSBgG5BDI1uPjYlU3gjhnnFE9dZkB`): PF Bloco 3, PJ Bloco 4, responsabilidade da PJ Bloco 2 |

Pedido de "baixar aulas": copiar os blocos (copy_file, servidor a servidor) para
uma pasta temporária no Drive pjetjpe e agendar a lixeira com send_later.

## Em aberto

- Pasta temporária "G7 - CRIMES AMBIENTAIS PENAS PF e PJ (temporária, apagar em 11-12)"
  (`1hFmXleMjnILQHuRQ60O0ogWO5ikcAOBy`): lixeira agendada para 2026-12-11 09:46 UTC.
- Oferecido e não respondido: aplicar os destaques do Indulto também nos arquivos
  "Bloco a bloco" (Penal Bloco 08 e 09, Processo Penal Bloco 04).
- Pedido abandonado: "um geral apenas de tributário" (não foi retomado).
