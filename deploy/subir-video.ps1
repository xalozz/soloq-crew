# Sube los vídeos de la portada (video/out/web, fuera del repo) a /srv/soloq/video, de donde los sirve Caddy.
#   powershell -ExecutionPolicy Bypass -File deploy\subir-video.ps1
$ErrorActionPreference = 'Stop'
$ssh = "$env:WINDIR\System32\OpenSSH\ssh.exe"; $scp = "$env:WINDIR\System32\OpenSSH\scp.exe"
$web = Join-Path (Split-Path -Parent $PSScriptRoot) 'video\out\web'
$f = Get-ChildItem $web -File | Where-Object { $_.Extension -in '.mp4', '.jpg' } | ForEach-Object { $_.FullName }
& $ssh xalozz 'rm -rf /tmp/soloq-video && mkdir -m 700 /tmp/soloq-video'
& $scp -q $f xalozz:/tmp/soloq-video/
if ($LASTEXITCODE -ne 0) { throw 'Fallo al subir' }
& $ssh xalozz 'sudo install -d -o root -g caddy -m 750 /srv/soloq/video && sudo install -o root -g caddy -m 640 /tmp/soloq-video/* /srv/soloq/video/ && rm -rf /tmp/soloq-video && sudo ls -la /srv/soloq/video'
if ($LASTEXITCODE -ne 0) { throw 'Fallo al instalar' }
