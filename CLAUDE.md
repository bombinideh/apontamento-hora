# Repositório da skill /apontar (manutenção)

Este repositório é a fonte da skill `/apontar`, usada pelo setor de Inovação. Para **apontar horas**, use a skill (`/apontar`). Este arquivo serve para quem vai **alterar** a skill.

- Código: `skills/apontar/`. Depois de editar, rode `install.ps1` para atualizar a cópia em `~/.claude/skills/apontar`.
- Nunca coloque dados pessoais no repositório: credenciais, `perfil.md`, `id_usuario`, lotes de apontamento. Eles ficam em `~/.claude/apontamento/`.
- A regra de negócio fica no `SKILL.md`. Regra de uma pessoa só vai para o `perfil.md` dela.

## Aprendizados da API do eProject
- A API fica atrás do Cloudflare: sem User-Agent de navegador, retorna 403 "error code: 1010".
- Login: `POST /auth/login` `{email, senha}` → `data.accessToken` (Bearer). O `data.user` traz `id_usuario` e `qn_horadiausua`.
- `GET /apontamentos?page=1&limit=10000` devolve só os apontamentos do usuário logado, com `projeto` e `tarefa` aninhados.
- `GET /projetos?page=1&limit=10000` e `GET /clientes` existem. `/tarefas` não existe.
- A edição é feita com `PUT /apontamentos/{id}` e o body completo. PATCH retorna 404.
- `DELETE /apontamentos/{id}` existe (id inexistente → 404 "Apontamento não encontrado"; PATCH → 404 "Cannot PATCH", rota inexistente).
- As datas vão sem fuso (horário local). O GET devolve com "Z", mas também é horário local.
- No Git Bash, passe os caminhos da API sem barra inicial, porque `/x` vira um caminho do Windows.
- No Windows, `python -c` com "—" ou acentos corrompe o texto. Grave o JSON em arquivo.

## Aprendizados do macOS
- O launchd **não pode ler scripts em ~/Documents, ~/Desktop ou ~/Downloads**, por causa da privacidade do macOS (TCC). O erro é `Operation not permitted`, com exit 126. Por isso o `agendar.sh` copia o `abrir-apontamento.sh` para `~/.claude/apontamento/` e o plist chama essa cópia. O `install.sh` atualiza a cópia, se ela existir. Se você mudar o `abrir-apontamento.sh`, lembre que os usuários precisam rodar `install.sh` de novo.
- Na primeira execução, o macOS pede permissão de Automação para controlar o Terminal.
