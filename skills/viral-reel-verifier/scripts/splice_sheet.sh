#!/usr/bin/env bash

set -euo pipefail

# pulls the frames either side of every splice and speaker switch, plus the first
# and last frame, and tiles them into one contact sheet. read-only on the render.
# this machine's ffmpeg has no drawtext, so the legend is printed instead of burned in.

usage="usage: splice_sheet.sh /path/to/render.mp4 <output-seconds,...> [out-dir]"
render_path="${1:?$usage}"
splice_seconds="${2:?$usage}"
out_dir="${3:-$(dirname "$render_path")/splice-sheet}"
tile_columns=6
tile_width=360

if [[ ! -f "$render_path" ]]; then
  echo "file not found: $render_path" >&2
  exit 2
fi

# reads one stream property so offsets follow the render's real frame rate
probe() {
  ffprobe -v error -select_streams v:0 -show_entries "$1" \
    -of default=noprint_wrappers=1:nokey=1 "$render_path" | head -n 1
}

frame_rate="$(probe stream=r_frame_rate)"
duration="$(ffprobe -v error -show_entries format=duration \
  -of default=noprint_wrappers=1:nokey=1 "$render_path")"
# two frames is enough to see both sides of a cut without landing on the cut itself
frame_offset="$(awk -v r="$frame_rate" 'BEGIN { split(r, p, "/"); print 2 * (p[2] ? p[2] : 1) / p[1] }')"
last_frame="$(awk -v d="$duration" -v r="$frame_rate" 'BEGIN { split(r, p, "/"); print d - (p[2] ? p[2] : 1) / p[1] }')"

frames_dir="$out_dir/frames"
rm -rf "$frames_dir"
mkdir -p "$frames_dir"

frame_index=0
# grabs one full-size frame and records what it is, so the sheet can be read back
grab() {
  local at="$1" label="$2"
  frame_index=$((frame_index + 1))
  local name
  name="$(printf 'f%04d.png' "$frame_index")"
  ffmpeg -v error -ss "$at" -i "$render_path" -frames:v 1 -y "$frames_dir/$name"
  printf '%3d  %8.3fs  %s\n' "$frame_index" "$at" "$label"
}

echo "tile  time      what"
grab 0 "first frame"
IFS=',' read -r -a splice_list <<< "$splice_seconds"
for splice in "${splice_list[@]}"; do
  before="$(awk -v t="$splice" -v o="$frame_offset" 'BEGIN { v = t - o; print (v < 0 ? 0 : v) }')"
  after="$(awk -v t="$splice" -v o="$frame_offset" -v l="$last_frame" 'BEGIN { v = t + o; print (v > l ? l : v) }')"
  grab "$before" "before splice at ${splice}s"
  grab "$after" "after splice at ${splice}s"
done
grab "$last_frame" "last frame"

tile_rows=$(( (frame_index + tile_columns - 1) / tile_columns ))
ffmpeg -v error -framerate 1 -i "$frames_dir/f%04d.png" \
  -vf "scale=${tile_width}:-2,tile=${tile_columns}x${tile_rows}:padding=8:margin=8" \
  -frames:v 1 -y "$out_dir/sheet.png"

echo "sheet -> $out_dir/sheet.png (tiles read left to right, top to bottom)"
echo "full-size frames -> $frames_dir (use these for caption and small-text checks)"
