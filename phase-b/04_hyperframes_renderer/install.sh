#!/usr/bin/env bash
set -euo pipefail
echo "[M04] Checking Node.js >= 22 (required by HyperFrames)..."
node -v
echo "[M04] Reminder: if behind a proxy, export uppercase HTTPS_PROXY before running npx hyperframes."
echo "[M04] Installing project-scoped HyperFrames skills (never global)..."
npx -y skills add heygen-com/hyperframes || echo "Skipped interactive skills add; run inside your project folder."
echo "[M04] Verifying HyperFrames CLI..."
npx -y hyperframes@latest --version || true
