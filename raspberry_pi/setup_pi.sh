#!/usr/bin/env bash
set -euo pipefail
sudo apt update
sudo apt install -y python3-venv python3-pip python3-gpiozero python3-lgpio i2c-tools
python3 -m venv --system-site-packages "$HOME/reactor-env"
"$HOME/reactor-env/bin/python" -m pip install --upgrade pip
"$HOME/reactor-env/bin/python" -m pip install -r "$(dirname "$0")/requirements.txt"
echo "Activate with: source ~/reactor-env/bin/activate"
