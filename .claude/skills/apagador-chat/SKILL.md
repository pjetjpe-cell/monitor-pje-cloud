---
name: apagador-chat
description: Salva na nuvem tudo o que importa da conversa atual (memória das skills — pastas, decisões, o que foi feito, o que ficou em aberto) para o usuário poder limpar o chat e começar outro sem perder nada. Use quando o usuário disser "apagador", "apaga o chat", "limpa a conversa", "vou começar um chat novo", "salva a memória", "guarda isso na nuvem", ou quando a conversa estiver muito longa.
---

# Apagador de chat

O Claude não consegue apagar o chat sozinho: quem limpa é o usuário (`/clear`
ou um chat novo). O trabalho desta skill é garantir que **nada se perca** antes
disso, gravando a memória em dois lugares na nuvem:

1. **GitHub** — `.claude/skills/<skill>/references/memoria.md` no repositório,
   commit e push no branch da sessão.
2. **Google Drive (conta pjetjpe)** — Google Doc **"MEMORIA CLAUDE - Estudos"**
   na raiz do Meu Drive. Qualquer chat novo com o conector do Drive acha esse
   arquivo, mesmo que o branch ainda não tenha ido para a `main`.

## Passos

1. **Junte o que a conversa produziu** e ainda não está na memória:
   - pedidos concluídos → linha nova em "Registro do que já foi feito" (data,
     pedido, resultado, nome do arquivo e onde ficou);
   - pastas, IDs, caminhos ou contas descobertos → "Pastas que importam";
   - preferências que o usuário expressou → "Como o usuário quer ser atendido";
   - o que foi oferecido e não respondido, ou ficou pela metade → "Em aberto".
   Nunca grave senha, token, código de acesso ou conteúdo de documento de cliente.
   Mantenha o arquivo enxuto: só o que um chat novo precisaria para continuar.
   Se a conversa foi de outro assunto (ex.: esteira GAV), grave na memória da
   skill correspondente (`.claude/skills/<skill>/references/memoria.md`, crie se
   não existir) e use no Drive o nome "MEMORIA CLAUDE - <Assunto>".

2. **GitHub:**
   ```bash
   git add .claude/skills ferramentas && git commit -m "Atualiza a memória das skills antes de limpar o chat" && git push -u origin HEAD
   ```

3. **Drive:** procure o arquivo:
   `mcp__Google_Drive__search_files` com `title contains 'MEMORIA CLAUDE' and trashed = false`.
   O conector não regrava conteúdo de arquivo existente (`update_file` só mexe
   em nome/pasta), então a troca é: **criar o novo e mandar o antigo para a lixeira.**
   - `mcp__Google_Drive__create_file` com `title: "MEMORIA CLAUDE - Estudos"`,
     `contentMimeType: text/markdown`, `base64Content: "sha256:<hex>:<caminho absoluto do memoria.md>"`
     e **sem** `disableConversionToGoogleType`: vira Google Doc. Tem que ser Doc,
     porque o `read_file_content` devolve vazio para .md cru (testado).
   - Confira lendo de volta (`read_file_content`) que a última linha do registro está lá.
   - Só então `mcp__Google_Drive__trash_file` no(s) antigo(s) achado(s) na busca.

4. **Diga ao usuário**, em poucas linhas: o que foi salvo e onde (os dois
   lugares), e que agora ele pode digitar `/clear` (ou abrir um chat novo). No
   chat novo basta pedir a tarefa: a skill lê a memória sozinha.

## Como o chat novo recupera

O `CLAUDE.md` do projeto manda ler a memória no início. As skills
(`estudos-pdf`, etc.) começam lendo `references/memoria.md` e, se o repositório
estiver desatualizado, o arquivo do Drive. Assim o usuário não precisa repetir
pasta, conta nem critério.
