# Abre um terminal com o Claude Code já rodando "/apontar hoje".
# Chamado pela tarefa agendada (agendar.ps1), mas pode ser rodado à mão.
$pasta = $PSScriptRoot
$comando = "claude '/apontar hoje'"
if (Get-Command wt -ErrorAction SilentlyContinue) {
    # A aba roda sessao-apontamento.ps1: o arquivo-sinal faz ela iniciar o /apontar so desta vez.
    # Se o Windows Terminal restaurar a aba depois, ela so continua a conversa (claude -c).
    New-Item -ItemType File -Force (Join-Path $pasta ".apontar-pendente") | Out-Null
    $sessao = Join-Path $pasta "sessao-apontamento.ps1"
    Start-Process wt -ArgumentList @("-d", "`"$pasta`"", "--title", "Apontamento", "powershell", "-NoExit", "-ExecutionPolicy", "Bypass", "-File", "`"$sessao`"")
} else {
    Start-Process powershell -WorkingDirectory $pasta -ArgumentList @("-NoExit", "-Command", $comando)
}
