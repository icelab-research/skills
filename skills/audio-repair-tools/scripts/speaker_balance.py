#!/usr/bin/env python3
"""measure each speaker's loudness across a reel and suggest the gain that evens them out.

replaces hard-coded per-speaker gains: it reads who speaks when from the reel spec's cuts,
measures each speaker's integrated loudness (ebu r128) over only their own ranges, and
suggests gain towards the louder speaker. the audio must already follow the output
timeline: a dialogue master or the render itself.

usage: speaker_balance.py reel.json audio-or-render
"""

import argparse
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

# a gap under this is noise between speakers measured on different stretches
NEGLIGIBLE_DB = 1.0


def frame_rate(spec, spec_path):
    """read the output frame rate, falling back to the manifest beside an older recipe."""
    fps = spec.get("fps") or spec.get("output_fps")
    manifest = spec_path.resolve().parent / "manifest.json"
    if not fps and manifest.exists():
        neighbour = json.loads(manifest.read_text())
        fps = neighbour.get("fps") or neighbour.get("output_fps")
    if not fps:
        sys.exit("spec has no fps or output_fps, and no manifest.json beside it has one")
    return fps


def speaker_ranges(spec, fps):
    """collect (start, end) output seconds for each speaker from the cuts."""
    ranges = defaultdict(list)
    for cut in spec["cuts"]:
        length = cut["source_end_frame"] - cut["source_start_frame"]
        start = cut["output_start_frame"] / fps
        ranges[cut.get("speaker", "unknown")].append((start, start + length / fps))
    return ranges


def integrated_loudness(audio_path, ranges):
    """measure loudness over just these ranges, joined, with ffmpeg's ebur128 filter."""
    selection = "+".join(f"between(t,{start:.3f},{end:.3f})" for start, end in ranges)
    result = subprocess.run([
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(audio_path), "-map", "0:a:0",
        "-af", f"aselect='{selection}',asetpts=N/SR/TB,ebur128", "-f", "null", "-",
    ], capture_output=True, text=True)
    found = re.findall(r"I:\s+(-?[\d.]+) LUFS", result.stderr)
    return float(found[-1]) if found else None


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("spec", type=Path)
    parser.add_argument("audio", type=Path)
    args = parser.parse_args()

    spec = json.loads(args.spec.read_text())
    levels = {}
    for speaker, ranges in speaker_ranges(spec, frame_rate(spec, args.spec)).items():
        levels[speaker] = integrated_loudness(args.audio, ranges)
        seconds = sum(end - start for start, end in ranges)
        print(f"{speaker:12} {levels[speaker]:6.1f} LUFS over {seconds:5.1f} s")

    measured = {speaker: level for speaker, level in levels.items() if level is not None}
    if len(measured) < 2:
        print("one speaker only; nothing to balance")
        return
    loudest = max(measured.values())
    for speaker, level in measured.items():
        gain = loudest - level
        if gain >= NEGLIGIBLE_DB:
            print(f"suggest +{gain:.1f} dB on {speaker}'s lines, then listen at the switches")
    if all(loudest - level < NEGLIGIBLE_DB for level in measured.values()):
        print(f"speakers are within {NEGLIGIBLE_DB:g} dB; leave the balance alone")


if __name__ == "__main__":
    main()
