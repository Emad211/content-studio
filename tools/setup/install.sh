#!/usr/bin/env bash
# Content Studio toolbox installer (macOS / Linux)
#
#   bash tools/setup/install.sh            # check + node + light + models (the default; ~3 GB)
#   bash tools/setup/install.sh gpu        # optional: NVIDIA GPU tools on Linux (~6 GB)
#
# Everything goes into the toolbox: $STUDIO_TOOLBOX if set, otherwise .toolbox/ in this repo.
set -euo pipefail
PART="${1:-all}"
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
R="${STUDIO_TOOLBOX:-$REPO/.toolbox}"
mkdir -p "$R/tmp" "$R/models/sr"
export PIP_CACHE_DIR="$R/pip-cache" npm_config_cache="$R/npm-cache"
export PLAYWRIGHT_BROWSERS_PATH="$R/ms-playwright" HF_HOME="$R/hf-cache" TORCH_HOME="$R/torch-cache"
echo "Toolbox: $R"

py312() { command -v python3.12 || { python3 --version 2>&1 | grep -q '3\.12\.' && command -v python3; } || true; }

check() {
  local ok=1
  for t in ffmpeg ffprobe node npm git; do
    if command -v "$t" >/dev/null; then echo "  ok   $t"; else echo "  MISSING $t"; ok=0; fi
  done
  if command -v node >/dev/null && [ "$(node -v | sed -E 's/^v([0-9]+).*/\1/')" -lt 22 ]; then echo "  Node is too old: HyperFrames needs Node 22+"; ok=0; fi
  if [ -n "$(py312)" ]; then echo "  ok   python 3.12"; else echo "  MISSING python 3.12"; ok=0; fi
  if [ $ok = 0 ]; then
    echo; echo "Install what is missing and run this script again."
    echo "  macOS:  brew install ffmpeg node python@3.12 git"
    echo "  Ubuntu: sudo apt install ffmpeg nodejs npm python3.12 python3.12-venv git"
    exit 1
  fi
}

node_part() {
  mkdir -p "$R/node" && cd "$R/node"
  [ -f package.json ] || npm init -y >/dev/null
  npm i hyperframes playwright gsap three lottie-web @lottiefiles/dotlottie-web animejs motion pixi.js p5 mediabunny
  npx playwright install chromium
  echo; echo "Add these two lines to your ~/.zshrc or ~/.bashrc:"
  echo "  export STUDIO_TOOLBOX=\"$R\""
  echo "  export PATH=\"\$STUDIO_TOOLBOX/node/node_modules/.bin:\$PATH\" PLAYWRIGHT_BROWSERS_PATH=\"\$STUDIO_TOOLBOX/ms-playwright\""
}

venv() { "$(py312)" -m venv "$R/$1" && "$R/$1/bin/python" -m pip install -U pip; }

light() { venv venv-light && "$R/venv-light/bin/python" -m pip install -r "$REPO/tools/setup/requirements-light.txt"; }

gpu() {
  venv venv-gpu
  "$R/venv-gpu/bin/python" -m pip install torch torchaudio torchvision --index-url https://download.pytorch.org/whl/cu128
  "$R/venv-gpu/bin/python" -m pip install -r "$REPO/tools/setup/requirements-gpu.txt"
}

get() { if [ -f "$2" ]; then echo "  have $(basename "$2")"; else echo "  get  $(basename "$2")"; curl -fL --retry 3 -o "$2" "$1"; fi; }

models() {
  get https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.torchscript "$R/models/rvm_mobilenetv3_fp32.torchscript"
  get https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx "$R/models/face_detection_yunet_2023mar.onnx"
  get https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth "$R/models/sr/realesr-general-x4v3.pth"
  get https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-wdn-x4v3.pth "$R/models/sr/realesr-general-wdn-x4v3.pth"
  get https://github.com/TencentARC/GFPGAN/releases/download/v1.3.0/GFPGANv1.4.pth "$R/models/sr/GFPGANv1.4.pth"
}

case "$PART" in
  all) check; node_part; light; models ;;
  check) check ;; node) node_part ;; light) light ;; models) models ;; gpu) gpu ;;
  *) echo "usage: install.sh [all|check|node|light|models|gpu]"; exit 2 ;;
esac
echo; echo "Done. Open Claude Code in $REPO and say what you want to make."
