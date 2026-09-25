#!/bin/bash
# Agenda o /apontar para abrir sozinho no fim do expediente (segunda a sexta) no macOS.
# Uso:
#   bash agendar.sh              (17:30)
#   bash agendar.sh 18:00
#   bash agendar.sh --remover
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
LABEL="br.com.tagat.apontamento"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
# o launchd não lê scripts em ~/Documents, ~/Desktop ou ~/Downloads (privacidade do macOS):
# o agendamento chama uma cópia do script fora dessas pastas
RUNNER="$HOME/.claude/apontamento/abrir-apontamento.sh"

if [ "${1:-}" = "--remover" ]; then
  launchctl bootout "gui/$(id -u)" "$PLIST" 2>/dev/null || true
  rm -f "$PLIST" "$RUNNER"
  echo "Agendamento removido."
  exit 0
fi

HORA="${1:-17:30}"
H=$((10#${HORA%%:*})); M=$((10#${HORA##*:}))

INTERVALOS=""
for DIA in 1 2 3 4 5; do  # 1 = segunda ... 5 = sexta
  INTERVALOS+="    <dict><key>Weekday</key><integer>$DIA</integer><key>Hour</key><integer>$H</integer><key>Minute</key><integer>$M</integer></dict>
"
done

mkdir -p "$(dirname "$RUNNER")"
cp "$DIR/abrir-apontamento.sh" "$RUNNER"
chmod +x "$RUNNER"

mkdir -p "$HOME/Library/LaunchAgents"
cat > "$PLIST" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array><string>/bin/bash</string><string>$RUNNER</string></array>
  <key>StartCalendarInterval</key>
  <array>
$INTERVALOS  </array>
  <key>StandardErrorPath</key><string>/tmp/apontamento.err</string>
</dict>
</plist>
PL

launchctl bootout "gui/$(id -u)" "$PLIST" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "Agendado: segunda a sexta às $(printf '%02d:%02d' $H $M)."
echo "Para testar agora: launchctl kickstart gui/$(id -u)/$LABEL"
