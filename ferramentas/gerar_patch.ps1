# Gera patch/ a partir dos originais e dos arquivos montados por montar.py.
# uso: powershell -File gerar_patch.ps1 <pasta do jogo original> <pasta saida do montar.py>
param([Parameter(Mandatory=$true)][string]$Jogo, [Parameter(Mandatory=$true)][string]$Saida)
$ErrorActionPreference = 'Stop'
Add-Type -TypeDefinition ([IO.File]::ReadAllText((Join-Path $PSScriptRoot 'Delta.cs')))
$Jogo = (Resolve-Path -LiteralPath $Jogo).ProviderPath
$Saida = (Resolve-Path -LiteralPath $Saida).ProviderPath
$patch = Join-Path (Split-Path $PSScriptRoot -Parent) 'patch'
New-Item -ItemType Directory -Force $patch | Out-Null
$lista = @()
Get-ChildItem -LiteralPath $Saida -Recurse -File | Sort-Object FullName | ForEach-Object {
    $rel = $_.FullName.Substring($Saida.Length + 1).Replace('\', '/')
    $orig = Join-Path $Jogo $rel
    $nome = $_.Name + '.delta'
    [Delta]::Create($orig, $_.FullName, (Join-Path $patch $nome))
    $lista += [pscustomobject]@{
        arquivo = $rel; patch = $nome
        original = (Get-FileHash -LiteralPath $orig).Hash
        traduzido = (Get-FileHash -LiteralPath $_.FullName).Hash
    }
    Write-Host $rel
}
[IO.File]::WriteAllText((Join-Path $patch 'manifesto.json'), (ConvertTo-Json $lista))
