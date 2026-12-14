#!/usr/bin/env python3
"""bring a finished render to its loudness target without touching the picture.

works on the render's own audio (the approved mix, effects included): a plain gain
change, plus a peak limiter only for the few peaks the gain would push over the ceiling.
loudness and true peak are measured on the encoded file and the gain is corrected until
both meet the target, because aac encoding moves peaks. video packets are copied and
the audio is cut to the video's length, so picture, timing and frame count are unchanged.

usage: normalize_render.py render.mp4 output.mp4 [reel.json]
       targets come from the spec's audio_target; defaults are -14 lufs and -1 dbtp.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_TARGET = {"lufs": -14.0, "lufs_tolerance": 1.0, "true_peak": -1.0}
# one extra aac generation at a higher bitrate than the ~190 kbps originals is inaudible
AUDIO_BITRATE = "256k"
# stop once within this of the target. chasing the exact number on audio that is already
# peak-limited just adds limiting, which dnsmos and ears both notice.
AIM_TOLERANCE_DB = 0.5
MAX_ATTEMPTS = 4


def measure(path):
    """integrated loudness and true peak of a file's audio, as platforms measure it."""
    result = subprocess.run([
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0",
        "-af", "ebur128=peak=true", "-f", "null", "-",
    ], capture_output=True, text=True)
    summary = result.stderr[result.stderr.rindex("Summary:"):]
    lufs = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summary).group(1))
    true_peak = float(re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", summary).group(1))
    return lufs, true_peak


def video_seconds(path):
    """length of the picture, which the new audio must match exactly."""
    output = subprocess.run([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ], capture_output=True, text=True).stdout
    return float(output.strip())


def encode(render, output, gain_db, limit_db, seconds):
    """copy the picture and re-encode the audio with gain and a peak limiter."""
    limit = 10 ** (limit_db / 20)
    # a 5 ms attack catches speech transients; the slower release avoids audible pumping.
    # latency=true removes the limiter's 5 ms look-ahead delay, keeping lip sync exact.
    audio_filter = (f"volume={gain_db:.2f}dB,"
                    f"alimiter=limit={limit:.4f}:attack=5:release=80:level=false:latency=true")
    result = subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", str(render), "-map", "0:v:0", "-map", "0:a:0",
        "-c:v", "copy", "-af", audio_filter, "-c:a", "aac", "-b:a", AUDIO_BITRATE, "-ar", "48000",
        "-t", f"{seconds:.6f}", "-map_metadata", "0", "-movflags", "+faststart", str(output),
    ], capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(result.stderr.strip()[-400:])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("render", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("spec", type=Path, nargs="?")
    args = parser.parse_args()
    if args.output.resolve() == args.render.resolve():
        sys.exit("write to a new file; the original render is the rollback")

    target = dict(DEFAULT_TARGET)
    if args.spec:
        target.update(json.loads(args.spec.read_text()).get("audio_target", {}))

    before_lufs, before_peak = measure(args.render)
    seconds = video_seconds(args.render)
    gain = target["lufs"] - before_lufs
    # the limiter's sample ceiling sits under the true-peak ceiling, leaving room for aac overs
    limit = target["true_peak"] - 0.5
    attempts = []
    for _ in range(MAX_ATTEMPTS):
        encode(args.render, args.output, gain, limit, seconds)
        lufs, peak = measure(args.output)
        attempts.append({"gain_db": round(gain, 2), "limit_db": limit, "lufs": lufs, "true_peak": peak})
        loud_enough = abs(lufs - target["lufs"]) <= AIM_TOLERANCE_DB
        peaks_ok = peak <= target["true_peak"]
        if loud_enough and peaks_ok:
            break
        if not peaks_ok:
            limit -= 0.5
        # the limiter shaves a little loudness; correct the gain by what was missed
        gain += target["lufs"] - lufs

    final = attempts[-1]
    # how far the loudest peak was pulled down beyond the plain gain change
    limited_db = max(0.0, before_peak + final["gain_db"] - final["true_peak"])
    report = {
        "render": str(args.render), "output": str(args.output), "target": target,
        "before": {"lufs": before_lufs, "true_peak": before_peak},
        "after": {"lufs": final["lufs"], "true_peak": final["true_peak"]},
        "gain_db": final["gain_db"], "peaks_limited_db": round(limited_db, 1),
        "attempts": len(attempts),
        "met_target": abs(final["lufs"] - target["lufs"]) <= target["lufs_tolerance"]
                      and final["true_peak"] <= target["true_peak"],
    }
    print(json.dumps(report))
    sys.exit(0 if report["met_target"] else 1)


if __name__ == "__main__":
    main()
