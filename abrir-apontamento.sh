#!/bin/bash
# Abre o Terminal do macOS com o Claude Code já rodando "/apontar hoje".
# Chamado pelo agendamento (agendar.sh), mas pode ser rodado à mão.
DIR="$(cd "$(dirname "$0")" && pwd)"
osascript <<APPLESCRIPT
tell application "Terminal"
    activate
    do script "cd " & quoted form of "$DIR" & " && claude '/apontar hoje'"
end tell
APPLESCRIPT
