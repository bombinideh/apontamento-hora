# /apontar — apontamento de horas no eProject com o Claude Code

Skill do Claude Code para o apontamento no eProject. Ela faz quatro coisas:
- mostra quais dias ainda faltam apontar;
- reconstitui o que você fez a partir do Outlook, Teams, Jira e das suas sessões do Claude Code;
- propõe a grade de horas;
- lança no eProject **só depois do seu ok**.

## Instalação (uma vez)
1. **Pré-requisitos**
   - Claude Code e Python 3.10 ou superior.
   - No claude.ai, em Configurações → Conectores, ative **Microsoft 365** (agenda, e-mail e Teams) e **Atlassian** (Jira). Sem eles, a skill funciona, mas com menos evidências.
2. Clone este repositório e rode:
   ```powershell
   powershell -ExecutionPolicy Bypass -File install.ps1
   ```
3. Abra `%USERPROFILE%\.claude\apontamento\.env` e preencha seu e-mail e senha do eProject.
   Esse arquivo fica **só no seu computador** e nunca vai para o git.
   - Se você guarda senhas no Obsidian, use `EPROJECT_CRED_NOTE=<caminho da nota>` no lugar do e-mail e da senha. A nota precisa ter uma seção `## eProject` com as linhas `| E-mail | \`...\` |` e `| Senha | \`...\` |`.
4. No Claude Code, digite **`/apontar`**. Na primeira vez, ele analisa seu histórico no eProject e monta com você o seu `perfil.md`: projetos, horários, local e regras.

## Uso
- `/apontar`: lista os dias pendentes e sugere por onde começar.
- `/apontar ontem` ou `/apontar 24/09`: vai direto para o dia.

Nada é lançado sem a sua confirmação. Para corrigir um lançamento, é só pedir, e ele edita via API.

## Atualizar
```powershell
git pull
powershell -ExecutionPolicy Bypass -File install.ps1
```
Seu `.env` e seu `perfil.md` são mantidos.

## O que fica onde
| Arquivo | Onde | Vai pro git? |
|---|---|---|
| Skill (`SKILL.md`, scripts, `perfil.exemplo.md`) | `skills/apontar/` → copiada para `~/.claude/skills/apontar` | sim |
| Credenciais | `~/.claude/apontamento/.env` | **não** |
| Seu perfil | `~/.claude/apontamento/perfil.md` | **não** |
| Token de sessão | `~/.claude/apontamento/.token` | **não** |

## Manutenção
Responsável: Deborah Bombini (Inovação). Sugestões e ajustes: fale com ela ou abra um PR.
