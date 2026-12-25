# Aberto pelo Painel Facilitador: atualiza a pasta do estudio e entrega o pedido ao Claude Code, numa janela visivel.
param([Parameter(Mandatory = $true)][string]$Pedido)
$repo = Resolve-Path (Join-Path $PSScriptRoot '..\..')
Set-Location $repo
$Host.UI.RawUI.WindowTitle = 'Di Pallacio - estudio de video'
git pull --ff-only --quiet
if ($LASTEXITCODE -ne 0) { Write-Host 'Nao consegui atualizar a pasta. Sigo com a versao que esta no PC.' -ForegroundColor Yellow }
claude --permission-mode acceptEdits "Leia o arquivo $Pedido e execute o pedido de video que esta nele, usando a skill estudio-personagens."
