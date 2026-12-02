param([ValidateSet('instalar','iniciar','parar','status','backup','restaurar')][string]$Acao = 'iniciar')
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot

function Invoke-Compose {
    param([string[]]$Arguments)
    & docker compose --project-name zapvoice-cliente --env-file .env -f compose.yaml @Arguments
    if ($LASTEXITCODE -ne 0) { throw "O Docker falhou (codigo $LASTEXITCODE). Consulte a mensagem acima e o guia de instalacao." }
}

function Test-Docker {
    if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
        throw 'Instale o Docker Desktop conforme guias/01-INSTALACAO-WINDOWS.md e abra uma nova janela.'
    }
    & docker compose version
    if ($LASTEXITCODE -ne 0) { throw 'Atualize o Docker Desktop: o comando docker compose e necessario.' }
    $engine = & docker info --format '{{.OSType}}'
    if ($LASTEXITCODE -ne 0) { throw 'Abra o Docker Desktop e aguarde o mecanismo iniciar.' }
    if ($engine.Trim() -ne 'linux') { throw 'No Docker Desktop, selecione Switch to Linux containers.' }
}

function Test-Package {
    $manifest = Get-Content -LiteralPath 'integridade.json' -Raw -Encoding UTF8 | ConvertFrom-Json
    foreach ($item in $manifest) {
        $path = Join-Path $PSScriptRoot $item.arquivo
        if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { throw "Arquivo ausente: $($item.arquivo). Extraia o ZIP novamente." }
        $actual = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($actual -ne $item.sha256) { throw "Arquivo alterado ou corrompido: $($item.arquivo). Extraia uma copia integra do ZIP." }
    }
}

function New-Secret {
    param([int]$Size = 32)
    $bytes = New-Object byte[] $Size
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
    return ([BitConverter]::ToString($bytes)).Replace('-', '').ToLowerInvariant()
}

function Read-Config {
    $values = @{}
    foreach ($line in [System.IO.File]::ReadAllLines((Join-Path $PSScriptRoot '.env'))) {
        if ($line -match '^([A-Z_]+)=(.*)$') {
            $values[$matches[1]] = $matches[2].Trim().Trim([char]39).Trim([char]34)
        }
    }
    return $values
}

function Initialize-Config {
    if (Test-Path -LiteralPath '.env') {
        Write-Host 'Configuracao existente preservada.'
        return
    }
    do {
        $email = (Read-Host 'Digite seu e-mail para acessar como administrador').Trim()
    } until ($email -match '^[A-Za-z0-9._+%-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$')
    $adminPassword = 'Zv!' + (New-Secret 12) + '9a'
    $values = [ordered]@{
        SUPER_ADMIN_EMAIL = $email
        SUPER_ADMIN_PASSWORD = $adminPassword
        SECRET_KEY = New-Secret
        PASSWORD_PEPPER = New-Secret
        REGISTER_API_KEY = New-Secret
        DB_PASSWORD = New-Secret
        QUEUE_PASSWORD = New-Secret
        WHATSAPP_VERIFY_TOKEN = New-Secret 24
        PUBLIC_URL = ''
        META_APP_SECRET = ''
        TUNNEL_TOKEN = ''
        BARBERSHOP_MODE = 'false'
    }
    $lines = @('# Configuracao privada. Guarde uma copia segura. Nao compartilhe este arquivo.')
    foreach ($key in $values.Keys) { $lines += "$key='$($values[$key])'" }
    [System.IO.File]::WriteAllLines((Join-Path $PSScriptRoot '.env'), $lines, (New-Object System.Text.UTF8Encoding($false)))
    Write-Host ''
    Write-Host "Seu acesso: $email"
    Write-Host "Senha inicial: $adminPassword"
    Write-Host 'Guarde a senha em seu gerenciador de senhas. Ela tambem esta no arquivo .env.'
    Write-Host ''
}

function Start-System {
    $config = Read-Config
    if ($config['PUBLIC_URL'] -and $config['PUBLIC_URL'] -notmatch '^https://[A-Za-z0-9.-]+(:[0-9]+)?$') {
        throw 'PUBLIC_URL deve ser https://seu-subdominio.seu-dominio.com, sem barra final nem /api.'
    }
    if ($config['TUNNEL_TOKEN'] -and (-not $config['PUBLIC_URL'] -or -not $config['META_APP_SECRET'])) {
        throw 'Preencha PUBLIC_URL e META_APP_SECRET no .env antes de ativar o tunel. Consulte o guia da Meta.'
    }
    # Interrompe o conector antigo antes de aplicar a configuracao atual.
    Invoke-Compose -Arguments @('--profile','internet','stop','tunnel')
    Invoke-Compose -Arguments @('up','-d','--wait','--wait-timeout','360','api','worker')
    if ($config['TUNNEL_TOKEN']) {
        Invoke-Compose -Arguments @('--profile','internet','up','-d','tunnel')
        Write-Host 'Conector iniciado. Confirme Healthy no painel Cloudflare e teste o endereco HTTPS.'
    }
    Write-Host 'Painel local disponivel em http://localhost:8000'
    Start-Process 'http://localhost:8000'
}

try {
    if ($Acao -in @('instalar','restaurar')) { Test-Package }
    Test-Docker
    if ($Acao -eq 'instalar') {
        Initialize-Config
        New-Item -ItemType Directory -Path 'backups' -Force | Out-Null
        Invoke-Compose -Arguments @('config','--quiet')
        Invoke-Compose -Arguments @('build','api')
        Start-System
    } elseif ($Acao -eq 'restaurar') {
        $existing = @(& docker volume ls --filter 'label=com.docker.compose.project=zapvoice-cliente' --format '{{.Name}}')
        if ($LASTEXITCODE -ne 0) { throw 'Nao foi possivel verificar os dados existentes.' }
        if ($existing.Count -gt 0) { throw 'Restauracao permitida somente em instalacao nova sem volumes anteriores. Consulte o guia de backup.' }
        $name = Read-Host 'Nome da pasta do backup dentro da pasta backups'
        if ($name -notmatch '^\d{8}-\d{6}-[a-f0-9]{6}$') { throw 'Nome de backup invalido.' }
        $source = Join-Path 'backups' $name
        foreach ($file in @('CONCLUIDO.txt','.env','banco.dump','arquivos.tar.gz','conteudo.json','hashes.json')) {
            if (-not (Test-Path -LiteralPath (Join-Path $source $file))) { throw "Backup incompleto: falta $file." }
        }
        $hashes = Get-Content -LiteralPath (Join-Path $source 'hashes.json') -Raw | ConvertFrom-Json
        foreach ($item in $hashes) {
            if ($item.arquivo -notin @('.env','banco.dump','arquivos.tar.gz','conteudo.json')) { throw 'Manifesto de backup invalido.' }
            $actual = (Get-FileHash -LiteralPath (Join-Path $source $item.arquivo) -Algorithm SHA256).Hash.ToLowerInvariant()
            if ($actual -ne $item.sha256) { throw "Backup corrompido: $($item.arquivo)." }
        }
        if ((Read-Host 'Confirme que a instalacao anterior esta parada: digite RESTAURAR') -cne 'RESTAURAR') {
            throw 'Restauracao cancelada.'
        }
        if (Test-Path -LiteralPath '.env') { throw 'Ja existe .env nesta pasta. Use uma nova extracao do ZIP para restaurar.' }
        Copy-Item -LiteralPath (Join-Path $source '.env') -Destination '.env'
        Invoke-Compose -Arguments @('build','api')
        Invoke-Compose -Arguments @('up','-d','--wait','--wait-timeout','300','db','rabbit')
        Invoke-Compose -Arguments @('run','--rm','--no-deps','-T','api','python','runtime/restore.py',$name)
        Write-Host 'Restauracao concluida. API, worker e tunel continuam parados.'
        Write-Host 'Agendamentos vencidos podem executar quando o sistema iniciar.'
        Write-Host 'Quando estiver pronto para retomar a operacao, execute 02-INICIAR.cmd.'
    } else {
        if (-not (Test-Path -LiteralPath '.env')) { throw 'Primeiro execute 01-INSTALAR.cmd.' }
        switch ($Acao) {
            'iniciar' { Start-System }
            'parar' { Invoke-Compose -Arguments @('--profile','internet','stop'); Write-Host 'Sistema parado. Seus dados foram mantidos.' }
            'status' {
                Invoke-Compose -Arguments @('--profile','internet','ps','-a')
                Write-Host 'Se API e worker estiverem em execucao, abra http://localhost:8000'
                Write-Host 'Para investigar erros: docker compose logs --tail 100 api worker'
            }
            'backup' {
                $running = @(& docker compose --project-name zapvoice-cliente --env-file .env -f compose.yaml --profile internet ps --services --status running)
                if ($LASTEXITCODE -ne 0) { throw 'Nao foi possivel consultar os servicos.' }
                if ('db' -notin $running) { throw 'Inicie o sistema antes de fazer o backup.' }
                Write-Host 'A copia pausa temporariamente o atendimento. Aguarde as campanhas terminarem antes de continuar.'
                if ((Read-Host 'Digite BACKUP para continuar') -cne 'BACKUP') { throw 'Backup cancelado.' }
                $name = (Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + (New-Secret 3)
                try {
                    Invoke-Compose -Arguments @('--profile','internet','stop','tunnel','api','worker')
                    Invoke-Compose -Arguments @('run','--rm','--no-deps','-T','api','python','runtime/backup.py',$name)
                    $destination = Join-Path 'backups' $name
                    Copy-Item -LiteralPath '.env' -Destination (Join-Path $destination '.env')
                    $hashes = foreach ($file in @('.env','banco.dump','arquivos.tar.gz','conteudo.json')) {
                        @{ arquivo = $file; sha256 = (Get-FileHash -LiteralPath (Join-Path $destination $file) -Algorithm SHA256).Hash.ToLowerInvariant() }
                    }
                    $hashes | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $destination 'hashes.json') -Encoding UTF8
                    'Copia concluida. A fila temporaria de envios nao faz parte desta copia.' | Set-Content -LiteralPath (Join-Path $destination 'CONCLUIDO.txt') -Encoding UTF8
                    Write-Host "Backup salvo em $destination. Copie esta pasta completa para outro dispositivo protegido."
                } finally {
                    $resume = @($running | Where-Object { $_ -in @('api','worker','tunnel') })
                    if ($resume.Count -gt 0) { Invoke-Compose -Arguments (@('--profile','internet','up','-d','--no-deps') + $resume) }
                }
            }
        }
    }
    exit 0
} catch {
    Write-Host ''
    Write-Host ('ERRO: ' + $_.Exception.Message) -ForegroundColor Red
    Write-Host 'Consulte guias/01-INSTALACAO-WINDOWS.md. Nao apague volumes para tentar corrigir um erro.'
    exit 1
}
