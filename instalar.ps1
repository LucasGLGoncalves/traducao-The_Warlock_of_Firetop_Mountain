# Instala ou remove a traducao. Use instalar.bat / desinstalar.bat.
param([string]$Jogo, [switch]$Remover)
$ErrorActionPreference = 'Stop'
$exe = 'The Warlock of Firetop Mountain.exe'

function Parar($m) { Write-Host ''; Write-Host "ERRO: $m" -ForegroundColor Red; exit 1 }
function Hash($p) { if (Test-Path -LiteralPath $p) { (Get-FileHash -LiteralPath $p).Hash } else { '' } }
function Achar {
    $steam = @()
    foreach ($k in 'HKCU:\Software\Valve\Steam', 'HKLM:\SOFTWARE\WOW6432Node\Valve\Steam') {
        $p = Get-ItemProperty $k -ErrorAction SilentlyContinue
        if ($p.SteamPath) { $steam += $p.SteamPath }
        if ($p.InstallPath) { $steam += $p.InstallPath }
    }
    $pastas = @($steam)
    foreach ($s in $steam) {
        $vdf = Join-Path $s 'steamapps/libraryfolders.vdf'
        if (Test-Path -LiteralPath $vdf) {
            foreach ($m in [regex]::Matches([IO.File]::ReadAllText($vdf), '"path"\s+"([^"]+)"')) {
                $pastas += $m.Groups[1].Value.Replace('\\', '\')
            }
        }
    }
    foreach ($p in $pastas) {
        $g = "$p/steamapps/common/The Warlock of Firetop Mountain"
        if (Test-Path -LiteralPath "$g/$exe") { return $g }
    }
}

try {
    if (-not $Jogo) {
        if (Test-Path -LiteralPath (Join-Path (Split-Path $PSScriptRoot -Parent) $exe)) { $Jogo = Split-Path $PSScriptRoot -Parent }
        else { $Jogo = Achar }
    }
    if (-not $Jogo) { $Jogo = (Read-Host 'Cole o caminho da pasta do jogo').Trim('"', ' ') }
    if (-not $Jogo -or -not (Test-Path -LiteralPath (Join-Path $Jogo $exe))) { Parar "nao encontrei o jogo em: $Jogo" }
    $Jogo = (Resolve-Path -LiteralPath $Jogo).ProviderPath
    Write-Host "Jogo: $Jogo"
    if (Get-Process -Name 'The Warlock of Firetop Mountain' -ErrorAction SilentlyContinue) { Parar 'feche o jogo antes de continuar.' }

    $patch = Join-Path $PSScriptRoot 'patch'
    $bkp = Join-Path $Jogo 'backup_traducao_ptbr'
    $itens = ConvertFrom-Json ([IO.File]::ReadAllText((Join-Path $patch 'manifesto.json')))

    if ($Remover) {
        foreach ($i in $itens) {
            $b = Join-Path $bkp $i.arquivo
            if ((Hash $b) -ne $i.original) { Parar 'nao ha backup completo. Use "Verificar integridade dos arquivos" na Steam.' }
        }
        $n = 0
        foreach ($i in $itens) {
            $alvo = Join-Path $Jogo $i.arquivo
            # so mexe no que ainda e nosso: um jogo atualizado nao volta para a versao antiga
            if ((Hash $alvo) -eq $i.traduzido) { Copy-Item -LiteralPath (Join-Path $bkp $i.arquivo) $alvo -Force; $n++ }
        }
        Write-Host "Pronto! $n arquivo(s) voltaram ao original." -ForegroundColor Green
        exit 0
    }

    # 1. confere tudo antes de mexer
    $fazer = @()
    foreach ($i in $itens) {
        $h = Hash (Join-Path $Jogo $i.arquivo)
        if ($h -eq $i.traduzido) { continue }
        if (-not $h) { Parar "falta $($i.arquivo). Abra o jogo uma vez pela Steam, feche e tente de novo." }
        if ($h -ne $i.original) { Parar "$($i.arquivo) e de outra versao do jogo, ou ja foi modificado. Nada foi alterado." }
        $fazer += $i
    }
    if (-not $fazer) { Write-Host 'A traducao ja esta instalada.' -ForegroundColor Green; exit 0 }

    # 2. backup e montagem em pasta temporaria
    Add-Type -TypeDefinition ([IO.File]::ReadAllText((Join-Path $PSScriptRoot 'ferramentas/Delta.cs')))
    $tmp = Join-Path $bkp 'temp'
    New-Item -ItemType Directory -Force $tmp | Out-Null
    foreach ($i in $fazer) {
        Write-Host "Preparando $($i.arquivo)"
        $orig = Join-Path $Jogo $i.arquivo
        $b = Join-Path $bkp $i.arquivo
        New-Item -ItemType Directory -Force (Split-Path $b -Parent) | Out-Null
        Copy-Item -LiteralPath $orig $b -Force
        if ((Hash $b) -ne $i.original) { Parar 'falha ao gravar o backup. Nada foi alterado.' }
        $novo = Join-Path $tmp $i.patch
        [Delta]::Apply($orig, (Join-Path $patch $i.patch), $novo)
        if ((Hash $novo) -ne $i.traduzido) { Parar "falha ao montar $($i.arquivo). Nada foi alterado." }
    }

    # 3. instala
    foreach ($i in $fazer) { Copy-Item -LiteralPath (Join-Path $tmp $i.patch) (Join-Path $Jogo $i.arquivo) -Force }
    Remove-Item -LiteralPath $tmp -Recurse -Force
    Write-Host 'Pronto! Traducao instalada. Abra o jogo pela Steam.' -ForegroundColor Green
    exit 0
} catch {
    Parar $_.Exception.Message
}
