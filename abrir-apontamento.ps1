# Abre um terminal com o Claude Code já rodando "/apontar hoje".
# Chamado pela tarefa agendada (agendar.ps1), mas pode ser rodado à mão.
$pasta = $PSScriptRoot
$comando = "claude '/apontar hoje'"
if (Get-Command wt -ErrorAction SilentlyContinue) {
    Start-Process wt -ArgumentList @("-d", "`"$pasta`"", "--title", "Apontamento", "powershell", "-NoExit", "-Command", $comando)
} else {
    Start-Process powershell -WorkingDirectory $pasta -ArgumentList @("-NoExit", "-Command", $comando)
}
