# Content Studio: one-command install for Windows.
#   irm https://raw.githubusercontent.com/Emad211/content-studio/main/get.ps1 | iex
# Downloads the repo into .\content-studio (or $env:STUDIO_DIR), then runs tools/setup/install.ps1.
$ErrorActionPreference = 'Stop'
$repo = 'https://github.com/Emad211/content-studio.git'
$dir  = if ($env:STUDIO_DIR) { $env:STUDIO_DIR } else { Join-Path (Get-Location) 'content-studio' }
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host 'git is missing. Install it first:  winget install --id Git.Git -e' -ForegroundColor Yellow
    return
}
if (Test-Path (Join-Path $dir '.git')) {
    Write-Host "Updating $dir"
    git -C $dir pull --ff-only
} else {
    Write-Host "Downloading Content Studio into $dir"
    git clone --depth 1 $repo $dir
}
& (Join-Path $dir 'tools/setup/install.ps1')
Write-Host ''
Write-Host "Done. Next:  cd `"$dir`"  then open your agent there (claude / codex / gemini / Cursor)." -ForegroundColor Green
Write-Host ''
Write-Host '* If Content Studio helps you, a star keeps it going:  https://github.com/Emad211/content-studio' -ForegroundColor Yellow
