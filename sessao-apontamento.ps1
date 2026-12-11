# Roda dentro da aba "Apontamento" do Windows Terminal.
# - Aberta pela tarefa agendada (existe o arquivo .apontar-pendente): inicia "/apontar hoje".
# - Restaurada pelo Windows Terminal depois de fechar/reiniciar: so continua a conversa (claude -c).
$flag = Join-Path $PSScriptRoot ".apontar-pendente"
Set-Location $PSScriptRoot
if (Test-Path $flag) {
    Remove-Item $flag -Force
    claude '/apontar hoje'
} else {
    claude -c
}
