---
name: apontar
description: Apontamento de horas no eProject (TAGAT). Reconstitui o dia da pessoa a partir de Outlook, Teams, Jira e sessões do Claude Code, propõe a grade de horas, espera a confirmação e lança via API. Use quando pedirem para "apontar", "lançar horas", "apontamento", "eProject", "o que eu fiz ontem" para horas, ou /apontar <dia>.
---

# Apontamento de horas — eProject

Scripts desta skill (rodar com `python`, ou `python3` no macOS/Linux, com caminho relativo a esta pasta):
- `eproject.py` — login, pendentes, histórico, projetos, dia, POST/PUT/DELETE/GET
- `sessoes_claude.py <AAAA-MM-DD> [--reunioes "HH:MM-HH:MM=Nome,..."]` — o que a pessoa digitou no Claude Code nesse dia, por pasta. Também mostra o tempo ativo por pasta em janelas de 30 min e, com `--reunioes`, o que ela fez durante cada reunião

Configuração pessoal (fora do git): `~/.claude/apontamento/`
- `.env` — credenciais (`EPROJECT_EMAIL`/`EPROJECT_SENHA` ou `EPROJECT_CRED_NOTE`)
- `perfil.md` — projetos, horários, locais e regras de mapeamento da pessoa

## 0. Primeiro uso (sem `perfil.md` ou sem `.env`)
1. Sem `.env`: peça à pessoa para criar o arquivo, conforme `README.md` do repositório. **Nunca peça a senha no chat, nem a grave em outro lugar.** Depois, rode `python eproject.py login`.
2. Rode `python eproject.py historico` e monte `~/.claude/apontamento/perfil.md` a partir de `perfil.exemplo.md`. Preencha projetos, atividades, local e horário com base no histórico.
3. Pergunte o que o histórico não responde:
   - horário padrão e almoço;
   - **escala de local por dia da semana** (presencial × home office). Proponha a escala a partir de "Local por dia da semana" do histórico e peça confirmação;
   - quais cards/projetos do Jira caem em qual projeto do eProject;
   - se aponta trabalho fora do expediente;
   - se usa banco de horas.
4. Mostre o perfil e salve só depois do ok.

## Início: `/apontar` sem argumento
1. Rode `python eproject.py pendentes` para ver os dias úteis dos últimos 30 dias com menos horas que a jornada (vazios ou incompletos).
2. Mostre a lista em tabela: dia, dia da semana, horas lançadas e o que falta (manhã, tarde ou o dia todo).
3. **Sugira por onde começar**: o dia incompleto mais antigo. Dias parciais são mais fáceis, porque o contexto ainda está fresco. Deixe **hoje** por último, e só se já for fim de expediente. Se um dia vazio puder ser feriado, férias ou ausência, pergunte antes de reconstituir.
4. Espere ela escolher o dia. Depois siga para o passo 1. Ao terminar cada dia, ofereça o próximo pendente.

Com argumento (`/apontar ontem`, `/apontar 24/09`), vá direto para o dia pedido.

## 1. Reconstituir o dia pedido
Leia o `perfil.md` antes. Colete em paralelo:
- `python eproject.py dia <data>`: o que já está lançado. **Não repita horários**, porque o eProject recusa sobreposição.
- **Outlook** (conector Microsoft 365): `outlook_calendar_search` do dia (reuniões) e e-mails enviados (`folderName: "Sent Items"` + datas).
- **Teams**: `chat_message_search` com `sender` = e-mail da pessoa no dia. Pagine com `offset`.
- **Jira** (conector Atlassian): issues com `assignee = currentUser() OR worklogAuthor = currentUser()` e `updated` no dia. Use `getJiraIssue` para ver título, descrição e épico pai.
- `python sessoes_claude.py <data>`: costuma ser a melhor fonte, porque mostra em que pasta ela trabalhou e quando. Rode **depois** de buscar o calendário e passe as reuniões em horário de Brasília: `--reunioes "14:00-15:00=Marketplace,17:00-17:30=Squad"`.

⚠️ O Outlook e o Teams devolvem horários em **UTC**. Subtraia 3h (Brasília).

## 2. Propor a grade
- Mostre primeiro um resumo das evidências por horário e depois uma tabela: `# | Horário | Projeto | Chamado | Descrição`.
- Blocos contínuos, sem sobreposição, respeitando almoço e horário do perfil.
- **Trabalho em paralelo:** use a seção "Tempo por pasta" do `sessoes_claude.py` para dividir. Num trecho com várias pastas, distribua o tempo pela soma das porcentagens das janelas, em blocos de pelo menos 15 min. Mostre a conta junto da grade (ex.: "10:00–12:00: Marketplace ~45%, Nexo ~35%, SuperMind ~20%"). Janelas com poucos "min ativos" indicam pausa, reunião ou trabalho fora do Claude Code. Não as trate como tempo da pasta.
- **Reunião × atividade:** se a seção "Atividade durante as reuniões" trouxer ⚠, a reunião pode ter mudado de horário, sido mais curta ou não ter acontecido. Proponha o horário mais provável, olhando onde a atividade some (ex.: "14:00–14:30 só 3 min ativos → reunião provavelmente 14:00–14:30"), marque com ❓ e pergunte. Mensagens da pessoa no chat da reunião (Teams) indicam que ela aconteceu.
- Com card no Jira, a descrição é o **título do card**. Sem card, escreva uma descrição curta e objetiva do que foi feito. Reunião sem card: use o assunto da reunião.
- **Local:** use a escala semanal do perfil e mostre-a no cabeçalho da grade ("local previsto: presencial (sexta)"). Só pergunte se o perfil não tiver escala ou se as evidências contradizerem (ex.: "estou em casa"). Se a pessoa corrigir, lance como ela disse.
- Marque com ❓ o que for suposição e pergunte só o que falta: início e fim, lacunas.
- Trabalho fora do expediente: siga o perfil. Se o perfil não disser nada, pergunte.

## 3. Lançar (só depois do "ok" explícito)
- Grave o lote em JSON (UTF-8) no scratchpad e rode `python eproject.py POST apontamentos <arquivo.json>`. Passe o caminho **sem barra inicial**.
- Não use `python -c` com acentos ou "—" no Windows. Sempre use o arquivo JSON.
- Confira com `python eproject.py dia <data>` e mostre a tabela final.
- Corrigir: `PUT apontamentos/<id_aponhora>` com o body completo (PATCH não existe). Só com o ok da pessoa.
- Apagar ou juntar blocos: `DELETE apontamentos/<id_aponhora>`. Para juntar blocos seguidos do mesmo chamado, estenda o primeiro com PUT e apague os outros. Só com o ok da pessoa, porque não dá para desfazer.

## Payload
```json
{
  "id_cliente": 60, "id_projeto": 319, "id_tarefa": 3,
  "gn_codirefe": "INV-30",
  "gn_descaponhora": "Título do card ou descrição",
  "gn_obseaponhora": "",
  "dt_inicaponhora": "2026-09-21T08:30:00",
  "dt_finaaponhora": "2026-09-21T12:00:00",
  "fl_bancaponhora": "N",
  "fl_locaaponhora": "PR",
  "fl_tipaponhora": "N"
}
```
- As datas estão em horário local, **sem "Z"**. O GET devolve as datas com "Z", mas elas também são horário local.
- `fl_locaaponhora`: `RM` = home office, `PR` = presencial. O código de "cliente" ainda não foi confirmado: pergunte e anote no perfil.
- `gn_codirefe`: chave do Jira ou `""`.
- `fl_fatuaponhora` (faturável): o sistema preenche. Não envie.
- Não existe endpoint de atividades. Os `id_tarefa` vêm do histórico (`eproject.py historico`). Os conhecidos são: 3 Análise, 7 Deslocamento, 13 Treinamento, 17 Pausa por Motivo Pessoal, 23 Feriado.
- Projetos: `python eproject.py projetos <filtro>`.
