#!/usr/bin/env bash
set -euo pipefail
cd /ans20/ANS_RTW_V2.0
sudo ./ans_deploy 1
python3 -m pip install --user -r "$(dirname "$0")/requirements.txt"
python3 "$(dirname "$0")/ans_presentation_publisher.py"
