#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
NR_SRC="$ROOT_DIR/pc-agent/cli/nr"
NR_DST="/usr/local/bin/nr"

if [ ! -f "$NR_SRC" ]; then
  echo "❌ nr not found at: $NR_SRC"
  exit 1
fi

chmod +x "$NR_SRC"

echo "Installing symlink: $NR_DST -> $NR_SRC"
sudo ln -sf "$NR_SRC" "$NR_DST"

echo "✅ Installed. Try: nr \"echo hello\""
