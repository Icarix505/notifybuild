#!/usr/bin/env bash
set -euo pipefail

PORT="${PORT:-38123}"
URL="http://127.0.0.1:${PORT}"

# Start cloudflared in foreground and print the URL lines clearly.
echo "Starting Cloudflared quick tunnel for: $URL"
echo "Keep this terminal open."
echo

cloudflared tunnel --url "$URL"
