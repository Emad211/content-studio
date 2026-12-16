#!/usr/bin/env bash
# Content Studio: one-command install for macOS / Linux.
#   curl -fsSL https://raw.githubusercontent.com/Emad211/content-studio/main/get.sh | bash
# Downloads the repo into ./content-studio (or $STUDIO_DIR), then runs tools/setup/install.sh.
set -euo pipefail
REPO="https://github.com/Emad211/content-studio.git"
DIR="${STUDIO_DIR:-$PWD/content-studio}"
command -v git >/dev/null 2>&1 || { echo "git is missing. Install it first (macOS: xcode-select --install, Linux: your package manager)."; exit 1; }
if [ -d "$DIR/.git" ]; then
  echo "Updating $DIR"; git -C "$DIR" pull --ff-only
else
  echo "Downloading Content Studio into $DIR"; git clone --depth 1 "$REPO" "$DIR"
fi
bash "$DIR/tools/setup/install.sh" </dev/null
echo
echo "Done. Next:  cd \"$DIR\"  then open your agent there (claude / codex / gemini / Cursor)."
echo
echo "* If Content Studio helps you, a star keeps it going:  https://github.com/Emad211/content-studio"
