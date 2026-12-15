#!/bin/sh
# Painel do Prospector — funciona em qualquer terminal (Linux, macOS, WSL, Git Bash).
cd "$(dirname "$0")" || exit 1
exec python3 dashboard-server.py
