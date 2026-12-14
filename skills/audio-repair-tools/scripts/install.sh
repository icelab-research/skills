#!/usr/bin/env bash

set -euo pipefail

# installs the audio repair tools and models outside any project, so every agent and
# every reel run uses the same pinned copies. safe to rerun: it skips what's already
# there and verified. models stay out of git; this script is the record of them.
#
# usage: install.sh            (installs into $ICELAB_AUDIO_TOOLS or ~/.local/share/icelab/audio-tools)
#        install.sh --check    (reports what's installed, changes nothing)

root="${ICELAB_AUDIO_TOOLS:-$HOME/.local/share/icelab/audio-tools}"
check_only="${1:-}"

# pinned downloads: name, url, sha256. bump all three together.
deepfilter_tag="v0.5.6"
downloads=(
  "bin/deep-filter|https://github.com/Rikorose/DeepFilterNet/releases/download/${deepfilter_tag}/deep-filter-0.5.6-aarch64-apple-darwin|4601e7f4e4c03e59a4c5b5000216ef3add3e808799cfccd95e14e83ea4611081"
  "models/DeepFilterNet3_onnx.tar.gz|https://github.com/Rikorose/DeepFilterNet/raw/978576aa8400552a4ce9730838c635aa30db5e61/models/DeepFilterNet3_onnx.tar.gz|c94d91f70911001c946e0fabb4aa9adc37045f45a03b56008cb0c8244cb63616"
  "models/dnsmos_sig_bak_ovr.onnx|https://raw.githubusercontent.com/microsoft/DNS-Challenge/785ab12275d5cf9341c5e946b0eee9f8825ece3b/DNSMOS/DNSMOS/sig_bak_ovr.onnx|269fbebdb513aa23cddfbb593542ecc540284a91849ac50516870e1ac78f6edd"
)
# nara_wpe imports scipy without declaring it
python_packages=("numpy==2.3.*" "scipy==1.16.*" "onnxruntime==1.23.*" "nara_wpe==0.0.11")

if [[ "$(uname -s)-$(uname -m)" != "Darwin-arm64" ]]; then
  echo "pinned binaries are for apple silicon macs; this machine is $(uname -s)-$(uname -m)" >&2
  exit 2
fi

sha_of() {
  shasum -a 256 "$1" | cut -d' ' -f1
}

# downloads one pinned file, or confirms the existing copy still matches its hash
fetch() {
  local target="$root/$1" url="$2" expected="$3"
  if [[ -f "$target" && "$(sha_of "$target")" == "$expected" ]]; then
    echo "ok        $1"
    return
  fi
  if [[ "$check_only" == "--check" ]]; then
    echo "missing   $1"
    return 1
  fi
  mkdir -p "$(dirname "$target")"
  curl -sfL "$url" -o "$target.partial"
  if [[ "$(sha_of "$target.partial")" != "$expected" ]]; then
    rm -f "$target.partial"
    echo "checksum mismatch for $1; refusing to install it" >&2
    exit 1
  fi
  mv "$target.partial" "$target"
  echo "installed $1"
}

status=0
for entry in "${downloads[@]}"; do
  IFS='|' read -r name url expected <<< "$entry"
  fetch "$name" "$url" "$expected" || status=1
done

if [[ -f "$root/bin/deep-filter" ]]; then
  chmod +x "$root/bin/deep-filter"
  # downloaded binaries carry a quarantine flag that blocks them from running
  xattr -d com.apple.quarantine "$root/bin/deep-filter" 2>/dev/null || true
fi

if [[ -x "$root/venv/bin/python" ]] && "$root/venv/bin/python" -c "import numpy, scipy, onnxruntime, nara_wpe.utils" 2>/dev/null; then
  echo "ok        venv (numpy, onnxruntime, nara_wpe)"
elif [[ "$check_only" == "--check" ]]; then
  echo "missing   venv"
  status=1
else
  # reuse an existing venv and top up its packages, so an upgrade never needs a wipe
  [[ -x "$root/venv/bin/python" ]] || uv venv --quiet --python 3.12 "$root/venv"
  uv pip install --quiet --python "$root/venv/bin/python" "${python_packages[@]}"
  echo "installed venv (numpy, onnxruntime, nara_wpe)"
fi

if ! command -v ffmpeg >/dev/null; then
  echo "missing   ffmpeg (brew install ffmpeg)"
  status=1
fi

echo "audio tools root: $root"
exit "$status"
