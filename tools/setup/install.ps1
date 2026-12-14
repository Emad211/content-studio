# Content Studio toolbox installer (Windows, PowerShell 7+ or Windows PowerShell 5.1)
#
#   pwsh -File tools/setup/install.ps1              # check + node + light + models  (the default; ~3 GB)
#   pwsh -File tools/setup/install.ps1 -Part gpu    # optional: NVIDIA GPU tools (~6 GB)
#   pwsh -File tools/setup/install.ps1 -Part blender
#
# Everything goes into the toolbox: $env:STUDIO_TOOLBOX if set, otherwise .toolbox\ in this repo.
# Nothing is installed system-wide except the user PATH entry for the HyperFrames CLI.
param(
  [ValidateSet('all', 'check', 'node', 'light', 'models', 'gpu', 'blender')]
  [string]$Part = 'all'
)
$ErrorActionPreference = 'Stop'
$Repo = (Resolve-Path "$PSScriptRoot\..\..").Path
$R = if ($env:STUDIO_TOOLBOX) { $env:STUDIO_TOOLBOX } else { Join-Path $Repo '.toolbox' }
New-Item -ItemType Directory -Force $R, "$R\tmp", "$R\models", "$R\models\sr" | Out-Null
$env:PIP_CACHE_DIR = "$R\pip-cache"; $env:npm_config_cache = "$R\npm-cache"
$env:PLAYWRIGHT_BROWSERS_PATH = "$R\ms-playwright"; $env:HF_HOME = "$R\hf-cache"; $env:TORCH_HOME = "$R\torch-cache"
Write-Host "Toolbox: $R" -ForegroundColor Cyan

function Find-Python312 {
  if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3.12 --version 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) { return @('py', '-3.12') }
  }
  foreach ($c in 'python3.12', 'python') {
    if (Get-Command $c -ErrorAction SilentlyContinue) {
      $v = & $c --version 2>&1
      if ($v -match 'Python 3\.12\.') { return @($c) }
    }
  }
  return $null
}

function Invoke-Check {
  $ok = $true
  foreach ($t in 'ffmpeg', 'ffprobe', 'node', 'npm', 'git') {
    if (Get-Command $t -ErrorAction SilentlyContinue) { Write-Host "  ok   $t" -ForegroundColor Green }
    else { Write-Host "  MISSING $t" -ForegroundColor Red; $ok = $false }
  }
  if (Get-Command node -ErrorAction SilentlyContinue) {
    $nv = [int]((node -v) -replace '^v(\d+).*', '$1')
    if ($nv -lt 22) { Write-Host "  Node $nv is too old: HyperFrames needs Node 22+" -ForegroundColor Red; $ok = $false }
  }
  if (Find-Python312) { Write-Host '  ok   python 3.12' -ForegroundColor Green }
  else { Write-Host '  MISSING python 3.12' -ForegroundColor Red; $ok = $false }
  if (-not $ok) {
    Write-Host "`nInstall what is missing, open a new terminal, and run this script again:" -ForegroundColor Yellow
    Write-Host '  winget install Gyan.FFmpeg OpenJS.NodeJS.LTS Python.Python.3.12 Git.Git'
    exit 1
  }
}

function Invoke-Node {
  New-Item -ItemType Directory -Force "$R\node" | Out-Null
  Push-Location "$R\node"
  if (-not (Test-Path package.json)) { npm init -y | Out-Null }
  npm i hyperframes playwright gsap three lottie-web @lottiefiles/dotlottie-web animejs motion pixi.js p5 mediabunny
  npx playwright install chromium
  Pop-Location
  $bin = "$R\node\node_modules\.bin"
  $p = [Environment]::GetEnvironmentVariable('Path', 'User')
  if ($p -notlike "*$bin*") {
    [Environment]::SetEnvironmentVariable('Path', "$p;$bin", 'User')
    Write-Host "Added $bin to your user PATH (open a new terminal)." -ForegroundColor Yellow
  }
  if (-not $env:STUDIO_TOOLBOX) { [Environment]::SetEnvironmentVariable('STUDIO_TOOLBOX', $R, 'User') }
  [Environment]::SetEnvironmentVariable('PLAYWRIGHT_BROWSERS_PATH', "$R\ms-playwright", 'User')
}

function New-Venv([string]$Name) {
  $py = Find-Python312
  $pyArgs = @($py | Select-Object -Skip 1) + @('-m', 'venv', "$R\$Name")
  & $py[0] @pyArgs | Out-Host
  if ($LASTEXITCODE -ne 0) { throw "python -m venv failed for $Name" }
  & "$R\$Name\Scripts\python.exe" -m pip install -U pip | Out-Host
  return "$R\$Name\Scripts\python.exe"
}

function Invoke-Light {
  $py = New-Venv 'venv-light'
  & $py -m pip install -r "$Repo\tools\setup\requirements-light.txt"
  if ($LASTEXITCODE -ne 0) { throw 'pip install (light) failed' }
}

function Invoke-Gpu {
  $py = New-Venv 'venv-gpu'
  & $py -m pip install torch torchaudio torchvision --index-url https://download.pytorch.org/whl/cu128
  & $py -m pip install -r "$Repo\tools\setup\requirements-gpu.txt"
  if ($LASTEXITCODE -ne 0) { throw 'pip install (gpu) failed' }
}

function Get-Model([string]$Url, [string]$Out) {
  if (Test-Path $Out) { Write-Host "  have $(Split-Path $Out -Leaf)"; return }
  Write-Host "  get  $(Split-Path $Out -Leaf)"
  Invoke-WebRequest $Url -OutFile $Out -UseBasicParsing
}

function Invoke-Models {
  Get-Model 'https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.torchscript' "$R\models\rvm_mobilenetv3_fp32.torchscript"
  Get-Model 'https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx' "$R\models\face_detection_yunet_2023mar.onnx"
  Get-Model 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth' "$R\models\sr\realesr-general-x4v3.pth"
  Get-Model 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-wdn-x4v3.pth' "$R\models\sr\realesr-general-wdn-x4v3.pth"
  Get-Model 'https://github.com/TencentARC/GFPGAN/releases/download/v1.3.0/GFPGANv1.4.pth' "$R\models\sr\GFPGANv1.4.pth"
}

function Invoke-Blender {
  $bz = "$R\tmp\blender.zip"
  $bv = (Invoke-WebRequest 'https://download.blender.org/release/' -UseBasicParsing).Links.href |
    Where-Object { $_ -match '^Blender(\d+\.\d+)/$' } | Sort-Object { [version]($_ -replace 'Blender|/', '') } | Select-Object -Last 1
  $zip = (Invoke-WebRequest "https://download.blender.org/release/$bv" -UseBasicParsing).Links.href |
    Where-Object { $_ -match 'windows-x64\.zip$' } | Sort-Object { [version](($_ -replace 'blender-|-windows-x64\.zip', '')) } | Select-Object -Last 1
  Invoke-WebRequest "https://download.blender.org/release/$bv$zip" -OutFile $bz -UseBasicParsing
  Expand-Archive $bz "$R\tmp\blender-x" -Force
  Move-Item (Get-ChildItem "$R\tmp\blender-x" -Directory | Select-Object -First 1).FullName "$R\blender" -Force
}

switch ($Part) {
  'all'     { Invoke-Check; Invoke-Node; Invoke-Light; Invoke-Models }
  'check'   { Invoke-Check }
  'node'    { Invoke-Node }
  'light'   { Invoke-Light }
  'models'  { Invoke-Models }
  'gpu'     { Invoke-Gpu }
  'blender' { Invoke-Blender }
}
Write-Host "`nDone. Open Claude Code in $Repo and say what you want to make." -ForegroundColor Green
