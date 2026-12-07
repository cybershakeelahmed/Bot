#!/usr/bin/env bash
# Tahir Terminal Bot V5 - Linux/macOS launcher
# Naya terminal kholne ki koshish, warna isi terminal mein chalega.
# Pehli dafa libraries ke liye: pip install -r requirements.txt
cd "$(dirname "$0")" || exit 1
if ! command -v python3 >/dev/null 2>&1; then
  echo "[ERROR] python3 nahi mila! Pehle Python 3 install karen."
  echo "Phir: pip install -r requirements.txt"
  exit 1
fi
if command -v gnome-terminal >/dev/null 2>&1 && [ -n "$DISPLAY" ]; then
  gnome-terminal -- python3 tahir_terminal_bot.py "$@"
elif command -v xterm >/dev/null 2>&1 && [ -n "$DISPLAY" ]; then
  xterm -e python3 tahir_terminal_bot.py "$@"
else
  python3 tahir_terminal_bot.py "$@"
fi
