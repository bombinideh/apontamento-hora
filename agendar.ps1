# Agenda o /apontar para abrir sozinho no fim do expediente (segunda a sexta).
# Uso:
#   powershell -ExecutionPolicy Bypass -File agendar.ps1                 (17:30)
#   powershell -ExecutionPolicy Bypass -File agendar.ps1 -Hora 18:00
#   powershell -ExecutionPolicy Bypass -File agendar.ps1 -Remover
param([string]$Hora = "17:30", [switch]$Remover)
$ErrorActionPreference = "Stop"
$nome = "Apontamento eProject (Claude)"

if ($Remover) {
    Unregister-ScheduledTask -TaskName $nome -Confirm:$false
    Write-Host "Tarefa '$nome' removida."
    return
}

$script = Join-Path $PSScriptRoot "abrir-apontamento.ps1"
$acao = New-ScheduledTaskAction -Execute "powershell.exe" `
    -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$script`""
$gatilho = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday,Tuesday,Wednesday,Thursday,Friday -At $Hora
# roda só com você logado (precisa abrir janela) e, se o PC estava desligado/dormindo no horário, roda ao voltar
$config = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive
Register-ScheduledTask -TaskName $nome -Action $acao -Trigger $gatilho -Settings $config -Principal $principal -Force | Out-Null
Write-Host "Agendado: '$nome' de segunda a sexta às $Hora."
Write-Host "Para testar agora: Start-ScheduledTask -TaskName '$nome'"
