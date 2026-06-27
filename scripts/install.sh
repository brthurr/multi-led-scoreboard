#!/usr/bin/env bash
# Phase 0 bootstrap for a Raspberry Pi 3B running Raspberry Pi OS.
# Installs build deps, compiles hzeller/rpi-rgb-led-matrix from source
# (including its Python bindings), and installs this project's
# requirements into a venv.
#
# Run this ON THE PI, not in CI/dev containers. It must run with sudo
# for apt + GPIO setup.
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MATRIX_LIB_DIR="${PROJECT_DIR}/third_party/rpi-rgb-led-matrix"

echo "== Installing system packages =="
sudo apt-get update
sudo apt-get install -y \
  git build-essential python3-dev python3-venv python3-pip \
  libgraphicsmagick++-dev libwebp-dev

echo "== Cloning rpi-rgb-led-matrix =="
mkdir -p "${PROJECT_DIR}/third_party"
if [ ! -d "${MATRIX_LIB_DIR}" ]; then
  git clone https://github.com/hzeller/rpi-rgb-led-matrix.git "${MATRIX_LIB_DIR}"
fi

echo "== Creating virtualenv =="
python3 -m venv "${PROJECT_DIR}/.venv"
source "${PROJECT_DIR}/.venv/bin/activate"
pip install --upgrade pip

echo "== Building rpi-rgb-led-matrix Python bindings =="
pushd "${MATRIX_LIB_DIR}/bindings/python" >/dev/null
make build-python PYTHON="$(command -v python3)"
sudo make install-python PYTHON="$(command -v python3)"
popd >/dev/null

echo "== Installing project requirements =="
pip install -r "${PROJECT_DIR}/requirements.txt"

cat <<'EOF'

Done.

Next steps (Phase 0):
  1. Copy config/config.json.sample to config/config.json and set the
     "hardware" block to match your panel chain (rows, cols,
     chain_length, hardware_mapping, gpio_slowdown).
  2. Run the upstream library's own demo first to validate raw wiring:
       sudo ./third_party/rpi-rgb-led-matrix/examples-api-use/demo -D0 \
         --led-rows=32 --led-cols=64 --led-chain=<N> \
         --led-gpio-mapping=adafruit-hat
  3. Then run this repo's bench test:
       sudo .venv/bin/python tools/bench_test.py
EOF
