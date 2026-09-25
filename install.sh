#!/bin/bash
# Instala (ou atualiza) a skill /apontar no Claude Code (macOS/Linux).
# Uso: bash install.sh
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
DESTINO="$HOME/.claude/skills/apontar"
CONFIG="$HOME/.claude/apontamento"

mkdir -p "$DESTINO"
rsync -a --exclude '__pycache__' "$DIR/skills/apontar/" "$DESTINO/" 2>/dev/null || cp -R "$DIR/skills/apontar/." "$DESTINO/"
echo "Skill instalada em $DESTINO"

mkdir -p "$CONFIG"
if [ ! -f "$CONFIG/.env" ]; then
  cat > "$CONFIG/.env" <<'ENV'
# Credenciais do eProject (este arquivo fica só no seu computador)
EPROJECT_EMAIL=seu.email@tagat.com.br
EPROJECT_SENHA=sua_senha
ENV
  chmod 600 "$CONFIG/.env"
  echo "Criei $CONFIG/.env -> abra e preencha seu e-mail e senha do eProject."
else
  echo "Credenciais já existem em $CONFIG/.env (mantidas)."
fi

# se a rotina das 17:30 estiver agendada, atualiza a cópia usada pelo launchd (ver agendar.sh)
if [ -f "$CONFIG/abrir-apontamento.sh" ]; then
  cp "$DIR/abrir-apontamento.sh" "$CONFIG/abrir-apontamento.sh"
  chmod +x "$CONFIG/abrir-apontamento.sh"
  echo "Rotina agendada atualizada."
fi

if ! command -v python3 >/dev/null 2>&1 && ! command -v python >/dev/null 2>&1; then
  echo "ATENÇÃO: Python não encontrado. Instale com: brew install python  (ou pelo python.org)"
fi
echo "Pronto. No Claude Code, digite /apontar"
