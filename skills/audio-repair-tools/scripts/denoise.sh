#!/usr/bin/env bash

set -euo pipefail

# reduces steady background noise with deepfilternet3. the attenuation limit mixes some
# of the original back in, so speech keeps its body; 18 db is what earlier reels used.
# delay compensation is on, so the output lines up with the input sample for sample.
#
# usage: denoise.sh input output.wav [attenuation-limit-db]

usage="usage: denoise.sh input output.wav [attenuation-limit-db]"
input="${1:?$usage}"
output="${2:?$usage}"
atten_db="${3:-18}"
root="${ICELAB_AUDIO_TOOLS:-$HOME/.local/share/icelab/audio-tools}"
deep_filter="$root/bin/deep-filter"
model="$root/models/DeepFilterNet3_onnx.tar.gz"

if [[ ! -x "$deep_filter" || ! -f "$model" ]]; then
  echo "deepfilternet missing; run $(cd -P "$(dirname "$0")" && pwd)/install.sh first" >&2
  exit 2
fi

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

# deepfilternet works on 48 khz audio; mono keeps one dialogue track per call
ffmpeg -v error -i "$input" -map 0:a:0 -ac 1 -ar 48000 -c:a pcm_f32le "$work/input.wav"
"$deep_filter" -m "$model" -D -a "$atten_db" -o "$work/out" "$work/input.wav" >/dev/null
# delay compensation keeps the start aligned but drops the last ~30 ms; pad the tail with
# silence so the stem stays exactly as long as the input and the mux length doesn't drift
input_samples="$(ffprobe -v error -show_entries stream=duration_ts -of csv=p=0 "$work/input.wav")"
ffmpeg -v error -y -i "$work/out/input.wav" -af "apad=whole_len=${input_samples}" -c:a pcm_s24le "$output"

echo "denoised (limit ${atten_db} dB) -> $output"
