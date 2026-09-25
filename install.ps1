# Instala (ou atualiza) a skill /apontar no Claude Code deste computador.
# Uso: powershell -ExecutionPolicy Bypass -File install.ps1
$ErrorActionPreference = "Stop"
$origem  = Join-Path $PSScriptRoot "skills\apontar"
$destino = Join-Path $env:USERPROFILE ".claude\skills\apontar"
$config  = Join-Path $env:USERPROFILE ".claude\apontamento"

New-Item -ItemType Directory -Force $destino | Out-Null
Copy-Item -Path (Join-Path $origem "*") -Destination $destino -Recurse -Force -Exclude "__pycache__"
Write-Host "Skill instalada em $destino"

New-Item -ItemType Directory -Force $config | Out-Null
$envFile = Join-Path $config ".env"
if (-not (Test-Path $envFile)) {
    @"
# Credenciais do eProject (este arquivo fica só no seu computador)
EPROJECT_EMAIL=seu.email@tagat.com.br
EPROJECT_SENHA=sua_senha
"@ | Out-File -Encoding utf8 $envFile
    Write-Host "Criei $envFile -> abra e preencha seu e-mail e senha do eProject."
} else {
    Write-Host "Credenciais já existem em $envFile (mantidas)."
}
Write-Host "Pronto. No Claude Code, digite /apontar"
