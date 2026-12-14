#!/usr/bin/env python3
"""build phrase captions for one reel from its spec.

maps source word timings through the cuts, groups them into phrase cues, lets a
hand-reviewed file replace them, then checks the cues before writing captions.json
and captions.srt. one shared copy of what every build_reel.py used to carry.

usage: reel_captions.py reel.json [--transcript words.json] [--reviewed reviewed.json] [--out-dir dir]
"""

import argparse
import json
import sys
from pathlib import Path


def load_spec(spec_path):
    """read the reel spec and resolve the frame rate under either of its names."""
    spec = json.loads(spec_path.read_text())
    spec["fps"] = spec.get("fps") or spec.get("output_fps")
    if not spec["fps"]:
        sys.exit("spec needs fps or output_fps")
    return spec


def load_words(transcript_path):
    """flatten whisper-style segments into one list of timed words."""
    data = json.loads(transcript_path.read_text())
    return [word for segment in data["segments"] for word in segment.get("words", [])]


def group_words(words, max_chars, max_seconds):
    """split words into phrases at a length limit, a time limit or a sentence end."""
    groups, current = [], []
    for word in words:
        proposed = " ".join(w["word"].strip() for w in [*current, word])
        duration = word["end"] - current[0]["start"] if current else 0
        ends_sentence = current and current[-1]["word"].strip().endswith((".", "?", "!"))
        if current and (len(proposed) > max_chars or duration > max_seconds or ends_sentence):
            groups.append(current)
            current = []
        current.append(word)
    if current:
        groups.append(current)
    return groups


def cues_from_words(spec, words, settings):
    """place each phrase on the output timeline of the cut it was spoken in."""
    fps = spec["fps"]
    cues = []
    for cut_index, cut in enumerate(spec["cuts"]):
        start = cut["source_start_frame"] / fps
        end = cut["source_end_frame"] / fps
        cut_length = cut["source_end_frame"] - cut["source_start_frame"]
        # a word belongs to the cut that holds its midpoint, so a word split by a cut appears once
        spoken = [w for w in words if start <= (w["start"] + w["end"]) / 2 < end]
        for group in group_words(spoken, settings["max_chars"], settings["max_seconds"]):
            cue_start = cut["output_start_frame"] + max(0, round((group[0]["start"] - start) * fps))
            cue_end = cut["output_start_frame"] + min(cut_length, round((group[-1]["end"] - start) * fps) + 2)
            if cue_end > cue_start:
                text = " ".join(w["word"].strip() for w in group)
                cues.append({"start_frame": cue_start, "end_frame": cue_end, "text": text, "cut_index": cut_index})
    # the two-frame tail keeps a last word on screen, but it must not run into the next
    # phrase. this only shapes generated drafts; reviewed cues are checked, never trimmed.
    for previous, current in zip(cues, cues[1:]):
        previous["end_frame"] = min(previous["end_frame"], current["start_frame"])
    return cues


def wrap_lines(text, line_chars):
    """wrap a cue the way the caption graphic does, so the check matches what renders."""
    lines, current = [], []
    for word in text.split():
        if current and len(" ".join([*current, word])) > line_chars:
            lines.append(" ".join(current))
            current = []
        current.append(word)
    if current:
        lines.append(" ".join(current))
    return lines


def check_cues(cues, duration_frames, settings):
    """fail loudly on problems earlier scripts sometimes clamped away silently."""
    problems = []
    for index, (previous, current) in enumerate(zip(cues, cues[1:]), start=1):
        if previous["end_frame"] > current["start_frame"]:
            problems.append(f"cues {index} and {index + 1} overlap ({previous['end_frame']} > {current['start_frame']})")
    for index, cue in enumerate(cues, start=1):
        if cue["end_frame"] <= cue["start_frame"]:
            problems.append(f"cue {index} has no duration")
        if cue["end_frame"] > duration_frames:
            problems.append(f"cue {index} ends at frame {cue['end_frame']}, after the reel ends at {duration_frames}")
        if len(wrap_lines(cue["text"], settings["line_chars"])) > settings["max_lines"]:
            problems.append(f"cue {index} needs more than {settings['max_lines']} lines: {cue['text']!r}")
    return problems


def srt_timestamp(frame, fps):
    """format a frame number as an srt timestamp."""
    milliseconds = round(frame * 1000 / fps)
    hours, rest = divmod(milliseconds, 3_600_000)
    minutes, rest = divmod(rest, 60_000)
    seconds, milliseconds = divmod(rest, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{milliseconds:03}"


def write_outputs(cues, fps, out_dir):
    """write the editable cue list and an srt next to it."""
    (out_dir / "captions.json").write_text(json.dumps(cues, indent=2) + "\n")
    blocks = [
        f"{index}\n{srt_timestamp(cue['start_frame'], fps)} --> {srt_timestamp(cue['end_frame'], fps)}\n{cue['text']}"
        for index, cue in enumerate(cues, start=1)
    ]
    (out_dir / "captions.srt").write_text("\n\n".join(blocks) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--transcript", type=Path, help="overrides captions.transcript in the spec")
    parser.add_argument("--reviewed", type=Path, help="overrides captions.reviewed in the spec")
    parser.add_argument("--out-dir", type=Path, help="defaults to the spec's folder")
    args = parser.parse_args()

    spec = load_spec(args.spec)
    spec_dir = args.spec.resolve().parent
    caption_spec = spec.get("captions", {})
    settings = {
        "max_chars": caption_spec.get("max_chars", 60),
        "max_seconds": caption_spec.get("max_seconds", 3.0),
        "line_chars": caption_spec.get("line_chars", 35),
        "max_lines": caption_spec.get("max_lines", 2),
    }
    # relative paths in the spec are relative to the spec, so a reel folder can move
    transcript = args.transcript or (caption_spec.get("transcript") and spec_dir / caption_spec["transcript"])
    reviewed = args.reviewed or (caption_spec.get("reviewed") and spec_dir / caption_spec["reviewed"])
    if not reviewed and (spec_dir / "reviewed-captions.json").exists():
        reviewed = spec_dir / "reviewed-captions.json"

    if reviewed and Path(reviewed).exists():
        cues = json.loads(Path(reviewed).read_text())
        source = f"reviewed cues from {reviewed}"
    elif transcript:
        cues = cues_from_words(spec, load_words(Path(transcript)), settings)
        source = f"generated from {transcript}"
    else:
        sys.exit("no reviewed captions and no transcript: pass --transcript or set captions.transcript")

    problems = check_cues(cues, spec["duration_frames"], settings)
    if problems:
        print("caption check failed:", *problems, sep="\n  ", file=sys.stderr)
        sys.exit(1)

    out_dir = args.out_dir or spec_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    write_outputs(cues, spec["fps"], out_dir)
    print(f"{len(cues)} cues ({source}) -> {out_dir / 'captions.json'}, {out_dir / 'captions.srt'}")


if __name__ == "__main__":
    main()
