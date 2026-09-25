# /apontar — apontamento de horas no eProject com o Claude Code

Skill do Claude Code para o apontamento no eProject. Ela faz quatro coisas:
- mostra quais dias ainda faltam apontar;
- reconstitui o que você fez a partir do Outlook, Teams, Jira e das suas sessões do Claude Code;
- propõe a grade de horas;
- lança no eProject **só depois do seu ok**.

## Instalação (uma vez, uns 5 minutos)

### 1. Pré-requisitos
- **Claude Code** instalado e logado com a sua conta.
- **Python 3.10 ou superior.** Confira no terminal:
  ```powershell
  python --version
  ```
  Se der erro ou a versão for menor, instale pelo [python.org](https://www.python.org/downloads/) e marque **"Add Python to PATH"** na instalação.
- **Git**: confira com `git --version`. Se não tiver, instale pelo [git-scm.com](https://git-scm.com/download/win).
- **Conectores no claude.ai** (recomendado). Em [claude.ai](https://claude.ai), vá em **Configurações → Conectores** e ative:
  - **Microsoft 365**: agenda, e-mails e Teams, para lembrar reuniões e conversas;
  - **Atlassian**: Jira, para achar os cards e os títulos.

  Sem os conectores a skill funciona, mas encontra menos evidências do seu dia.

### 2. Baixar e instalar
No PowerShell, escolha uma pasta onde guardar o projeto (ex.: `Desktop`) e rode:
```powershell
cd $env:USERPROFILE\Desktop
git clone https://github.com/bombinideh/apontamento-hora.git
cd apontamento-hora
powershell -ExecutionPolicy Bypass -File install.ps1
```
O instalador copia a skill para o Claude Code e cria o seu arquivo de credenciais.

### 3. Colocar suas credenciais do eProject
Abra o arquivo criado:
```powershell
notepad $env:USERPROFILE\.claude\apontamento\.env
```
Troque pelos seus dados, os mesmos do login no eProject, e salve:
```
EPROJECT_EMAIL=seu.email@tagat.com.br
EPROJECT_SENHA=sua_senha
```
Esse arquivo fica **só no seu computador** e nunca vai para o git. Não mande a senha no chat do Claude.

> Se você guarda senhas no Obsidian, pode usar `EPROJECT_CRED_NOTE=<caminho da nota>` no lugar do e-mail e da senha. A nota precisa ter uma seção `## eProject` em forma de tabela, com as linhas **E-mail** e **Senha** e os valores entre crases.

Para testar se o login funciona:
```powershell
python $env:USERPROFILE\.claude\skills\apontar\eproject.py login
```
Deve aparecer `OK: <seu nome> ...`.

### 4. Primeiro uso
Abra o Claude Code (se já estava aberto, **feche e abra de novo**) e digite:
```
/apontar
```
Na primeira vez, ele analisa seu histórico no eProject e monta com você o seu **perfil**: projetos que você usa, horário, local e regras (ex.: "card X vai para o projeto Y"). Ele mostra o perfil e só salva depois do seu ok.

### No Mac
Os passos são os mesmos. Mudam só os comandos, que vão no app **Terminal**:
```bash
python3 --version           # se não tiver: brew install python  (ou python.org)
cd ~/Desktop
git clone https://github.com/bombinideh/apontamento-hora.git
cd apontamento-hora
bash install.sh
open -e ~/.claude/apontamento/.env      # preencha e-mail e senha e salve
python3 ~/.claude/skills/apontar/eproject.py login
```
Depois, abra o Claude Code e digite `/apontar`.

## Uso
- `/apontar`: lista os dias pendentes e sugere por onde começar.
- `/apontar ontem` ou `/apontar 24/09`: vai direto para o dia.

Nada é lançado sem a sua confirmação. Para corrigir um lançamento, é só pedir, e ele edita via API.

## Abrir sozinho no fim do dia (opcional)
Para o Claude abrir sozinho às 17:30, de segunda a sexta, com o `/apontar hoje` já rodando:
```powershell
powershell -ExecutionPolicy Bypass -File agendar.ps1              # 17:30
powershell -ExecutionPolicy Bypass -File agendar.ps1 -Hora 18:00  # outro horário
powershell -ExecutionPolicy Bypass -File agendar.ps1 -Remover     # desliga
```
Ele abre um terminal, mostra a grade do dia e **espera o seu ok** antes de lançar. Se o computador estiver desligado ou dormindo no horário, ele abre assim que você voltar. Para abrir na hora, sem esperar o horário, rode `abrir-apontamento.ps1`.

**No Mac:**
```bash
bash agendar.sh              # 17:30
bash agendar.sh 18:00        # outro horário
bash agendar.sh --remover    # desliga
```
Na primeira vez, o macOS pede permissão para o script controlar o **Terminal**. Autorize, ou vá em Ajustes do Sistema → Privacidade e Segurança → Automação. Se o Mac estiver dormindo no horário, ele abre ao acordar. Se estiver desligado, a rotina não roda nesse dia.

## Atualizar
```powershell
git pull
powershell -ExecutionPolicy Bypass -File install.ps1    # Windows
bash install.sh                                          # Mac
```
Seu `.env` e seu `perfil.md` são mantidos.

## O que fica onde
| Arquivo | Onde | Vai pro git? |
|---|---|---|
| Skill (`SKILL.md`, scripts, `perfil.exemplo.md`) | `skills/apontar/` → copiada para `~/.claude/skills/apontar` | sim |
| Credenciais | `~/.claude/apontamento/.env` | **não** |
| Seu perfil | `~/.claude/apontamento/perfil.md` | **não** |
| Token de sessão | `~/.claude/apontamento/.token` | **não** |

## Problemas comuns
| Sintoma | O que fazer |
|---|---|
| `/apontar` não aparece | Feche e abra o Claude Code. Confira se existe `%USERPROFILE%\.claude\skills\apontar\SKILL.md`; se não existir, rode o `install.ps1` de novo. |
| `Login falhou (401)` | E-mail ou senha errados no `.env`. Teste com os mesmos dados no site do eProject. |
| `Sem credenciais` | O `.env` não existe ou está sem `EPROJECT_EMAIL`/`EPROJECT_SENHA`. Veja o passo 3. |
| `403 error code: 1010` | Bloqueio do Cloudflare. Rode `install.ps1` para pegar a versão mais nova do script. Se continuar, avise a mantenedora. |
| `python` não é reconhecido | Windows: o Python não está no PATH, reinstale marcando "Add Python to PATH". Mac: use `python3`. |
| Mac: `permission denied` ao rodar um `.sh` | Rode com `bash install.sh`, ou dê permissão com `chmod +x *.sh`. |
| Ele não acha reuniões ou conversas | Confira se os conectores Microsoft 365 e Atlassian estão ativos no claude.ai. |
| Lançamento recusado por horário | O eProject não aceita horários sobrepostos. Veja o que já está lançado no dia e ajuste. |

## Manutenção
Responsável: Deborah Bombini (Inovação). Sugestões e ajustes: fale com ela ou abra um PR.
