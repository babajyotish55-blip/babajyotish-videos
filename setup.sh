#!/bin/sh
# One-time setup on a fresh machine: Python packages, the Kokoro voice model (from npm) and the Hindi voices.
set -e
cd "$(dirname "$0")"
pip install -q --break-system-packages kokoro-onnx playwright numpy pillow 2>/dev/null || pip install -q kokoro-onnx playwright numpy
mkdir -p tts && cd tts
if [ ! -f kokoro-q8.onnx ]; then
  npm pack -s kokoro-q8-shards@1.0.0 kokoro-js@1.2.1 >/dev/null
  tar xzf kokoro-q8-shards-1.0.0.tgz && cat package/kokoro-q8.part*.bin > kokoro-q8.onnx && rm -rf package
  echo "fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478  kokoro-q8.onnx" | sha256sum -c -
  tar xzf kokoro-js-1.2.1.tgz package/voices/hf_alpha.bin package/voices/hf_beta.bin package/voices/hm_omega.bin package/voices/hm_psi.bin
  python3 -I -c "
import numpy as np
np.savez('voices-hi.npz', **{n: np.fromfile(f'package/voices/{n}.bin', dtype=np.float32).reshape(-1, 1, 256) for n in ['hf_alpha','hf_beta','hm_omega','hm_psi']})"
  rm -rf package *.tgz
fi
echo "voice model ready"
pip install --break-system-packages -q pedalboard rembg 2>/dev/null || true   # long videos
