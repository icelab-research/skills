#!/usr/bin/env python3
"""run the technical checks every reel needs against the actual render.

reads the targets from the reel spec, so loudness, size and frame count are judged
against one source of truth instead of numbers copied into each verify script.
writes qa.json next to the render and exits 1 when a required check fails. these
checks support the verifier's listening and viewing passes; they never replace them.

usage: reel_qa.py render.mp4 reel.json [--captions captions.json] [--parent previous.mp4] [--sheet] [--dnsmos] [--out-dir dir]
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

SHORT_SIZE_LIMIT_BYTES = 1_000_000_000
SCRIPTS = Path(__file__).resolve().parent
DNSMOS = SCRIPTS.parent.parent / "audio-repair-tools/scripts/dnsmos.py"


def run(arguments):
    """run a command and return its combined output; ffmpeg reports on stderr."""
    result = subprocess.run(arguments, capture_output=True, text=True)
    return result.returncode, result.stdout + result.stderr


def probe_streams(render):
    """read size, frame rate, exact frame count and both stream durations."""
    _, output = run([
        "ffprobe", "-v", "error", "-count_packets",
        "-show_entries", "stream=codec_type,width,height,r_frame_rate,nb_read_packets,duration,sample_rate",
        "-of", "json", str(render),
    ])
    streams = json.loads(output)["streams"]
    video = next(s for s in streams if s["codec_type"] == "video")
    audio = next((s for s in streams if s["codec_type"] == "audio"), None)
    numerator, denominator = video["r_frame_rate"].split("/")
    return {
        "width": video["width"],
        "height": video["height"],
        "fps": int(numerator) / int(denominator),
        "frames": int(video["nb_read_packets"]),
        "video_seconds": float(video.get("duration", 0)),
        "audio_seconds": float(audio["duration"]) if audio else None,
        "audio_sample_rate": int(audio["sample_rate"]) if audio else None,
    }


def full_decode_errors(render):
    """decode every frame and sample; any decoder error is a broken file."""
    _, output = run(["ffmpeg", "-v", "error", "-i", str(render), "-f", "null", "-"])
    return output.strip()


def measure_loudness(render):
    """measure integrated loudness and true peak the way the platforms do (ebu r128)."""
    _, output = run([
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(render),
        "-af", "loudnorm=print_format=json", "-f", "null", "-",
    ])
    report = json.loads(output[output.rindex("{"):output.rindex("}") + 1])
    return {"lufs": float(report["input_i"]), "true_peak": float(report["input_tp"])}


def detect_intervals(render, filter_name, filter_options, stream):
    """list black or silent stretches as (start, end) seconds."""
    _, output = run([
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(render),
        "-map", stream, f"-{'af' if stream.endswith('a') else 'vf'}", f"{filter_name}={filter_options}",
        "-f", "null", "-",
    ])
    if filter_name == "blackdetect":
        return [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", output)]
    starts = [float(s) for s in re.findall(r"silence_start: ([\d.]+)", output)]
    ends = [float(e) for e in re.findall(r"silence_end: ([\d.]+)", output)]
    return list(zip(starts, ends + [None] * (len(starts) - len(ends))))


def audio_stream_hash(render):
    """hash the audio packets, so an unchanged mix can be proven, not assumed."""
    _, output = run(["ffmpeg", "-v", "error", "-i", str(render), "-map", "0:a", "-c", "copy", "-f", "hash", "-"])
    return output.strip()


def file_sha256(path):
    """hash the render so the verdict is tied to this exact file."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def caption_problems(cues, duration_frames):
    """the same overlap and range rules reel_captions.py enforces, rechecked on the shipped file."""
    problems = []
    for index, (previous, current) in enumerate(zip(cues, cues[1:]), start=1):
        if previous["end_frame"] > current["start_frame"]:
            problems.append(f"cues {index} and {index + 1} overlap")
    if cues and cues[-1]["end_frame"] > duration_frames:
        problems.append("last cue ends after the reel")
    return problems


def check(results, name, passed, detail, required=True):
    """record one check; only required failures fail the run."""
    results.append({"check": name, "passed": bool(passed), "required": required, "detail": detail})


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("render", type=Path)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--captions", type=Path, help="defaults to captions.json beside the spec")
    parser.add_argument("--parent", type=Path, help="previous version; overrides parent_render in the spec")
    parser.add_argument("--sheet", action="store_true", help="also build a splice sheet from the cuts")
    parser.add_argument("--dnsmos", action="store_true", help="score speech quality, against the parent when there is one")
    parser.add_argument("--out-dir", type=Path, help="where qa.json and the sheet go; defaults to the render's folder")
    args = parser.parse_args()
    out_dir = args.out_dir or args.render.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    spec = json.loads(args.spec.read_text())
    fps = spec.get("fps") or spec.get("output_fps")
    # older manifests store the length as frames or seconds; read whichever is there
    if "duration_frames" not in spec:
        spec["duration_frames"] = spec.get("frames") or round(spec["duration_seconds"] * fps)
    width, height = spec.get("dimensions", [1080, 1920])
    target = {"lufs": -14.0, "lufs_tolerance": 1.0, "true_peak": -1.0, **spec.get("audio_target", {})}
    results = []

    size_bytes = args.render.stat().st_size
    check(results, "clip size", size_bytes < SHORT_SIZE_LIMIT_BYTES,
          f"{size_bytes:,} bytes, must be below {SHORT_SIZE_LIMIT_BYTES:,} bytes")
    streams = probe_streams(args.render)
    check(results, "dimensions", (streams["width"], streams["height"]) == (width, height),
          f"{streams['width']}x{streams['height']}, spec {width}x{height}")
    check(results, "frame rate", abs(streams["fps"] - fps) < 0.01, f"{streams['fps']:g}, spec {fps:g}")
    check(results, "frame count", streams["frames"] == spec["duration_frames"],
          f"{streams['frames']}, spec {spec['duration_frames']}")
    check(results, "audio present", streams["audio_seconds"] is not None, f"{streams['audio_sample_rate']} Hz")
    if streams["audio_seconds"] is not None:
        gap = abs(streams["audio_seconds"] - streams["video_seconds"])
        check(results, "audio and video length", gap < 0.05, f"{gap * 1000:.0f} ms apart")

    errors = full_decode_errors(args.render)
    check(results, "full decode", not errors, errors[:300] or "clean")

    if streams["audio_seconds"] is not None:
        loudness = measure_loudness(args.render)
        check(results, "loudness", abs(loudness["lufs"] - target["lufs"]) <= target["lufs_tolerance"],
              f"{loudness['lufs']:.1f} LUFS, target {target['lufs']:g} ± {target['lufs_tolerance']:g}")
        check(results, "true peak", loudness["true_peak"] <= target["true_peak"],
              f"{loudness['true_peak']:.1f} dBTP, ceiling {target['true_peak']:g}")
        # half a second of near-silence inside dialogue is usually a hole left by a cut
        silences = detect_intervals(args.render, "silencedetect", "noise=-45dB:d=0.55", "0:a")
        check(results, "silent stretches", not silences, silences or "none", required=False)

    blacks = detect_intervals(args.render, "blackdetect", "d=0.1:pix_th=0.10", "0:v")
    check(results, "black frames", not blacks, blacks or "none")

    captions_path = args.captions or args.spec.resolve().parent / "captions.json"
    if captions_path.exists():
        problems = caption_problems(json.loads(captions_path.read_text()), spec["duration_frames"])
        check(results, "captions", not problems, problems or f"clean ({captions_path.name})")

    parent = args.parent or (spec.get("parent_render") and args.spec.resolve().parent / spec["parent_render"])
    if parent and Path(parent).exists():
        same_audio = audio_stream_hash(args.render) == audio_stream_hash(parent)
        check(results, "audio unchanged from parent", True,
              "identical packets" if same_audio else "audio differs; listen to the new mix", required=False)
    elif parent:
        check(results, "audio unchanged from parent", False, f"parent not found: {parent}", required=False)

    if args.dnsmos:
        # a regression alarm only: a drop means listen there, a rise proves nothing
        has_parent = bool(parent) and Path(parent).exists()
        command = [sys.executable, str(DNSMOS), "--json"]
        command += ["--compare", str(parent), str(args.render)] if has_parent else [str(args.render)]
        code, output = run(command)
        if code != 0:
            check(results, "speech quality (dnsmos)", False, output.strip()[-200:], required=False)
        else:
            scores = json.loads(output.strip().splitlines()[-1])
            if has_parent:
                check(results, "speech quality (dnsmos)", not scores["flagged"],
                      f"vs parent {scores['before']} -> {scores['after']}"
                      + (f"; dropped: {', '.join(scores['flagged'])}, listen there" if scores["flagged"] else ""),
                      required=False)
            else:
                check(results, "speech quality (dnsmos)", True,
                      f"SIG {scores['SIG']} BAK {scores['BAK']} OVRL {scores['OVRL']} (no parent to compare)",
                      required=False)

    report = {"render": str(args.render), "size_bytes": size_bytes, "sha256": file_sha256(args.render), "spec": str(args.spec),
              "streams": streams, "checks": results,
              "passed": all(r["passed"] for r in results if r["required"]),
              "not_checked": ["listening", "lip sync at normal speed", "caption wording", "comic timing"]}

    if args.sheet:
        # every cut start except the first is a splice the verifier should look at
        splices = ",".join(f"{cut['output_start_frame'] / fps:.3f}" for cut in spec["cuts"][1:])
        sheet_dir = out_dir / "splice-sheet"
        run(["bash", str(SCRIPTS / "splice_sheet.sh"), str(args.render), splices, str(sheet_dir)])
        report["splice_sheet"] = str(sheet_dir / "sheet.png")

    report_path = out_dir / "qa.json"
    try:
        report_path.write_text(json.dumps(report, indent=2) + "\n")
    except OSError:
        report_path = None

    for result in results:
        mark = "ok  " if result["passed"] else ("FAIL" if result["required"] else "note")
        print(f"{mark}  {result['check']}: {result['detail']}")
    print(f"sha256 {report['sha256']}")
    if report.get("splice_sheet"):
        print(f"splice sheet -> {report['splice_sheet']}")
    print(f"{'passed' if report['passed'] else 'FAILED'}; report -> {report_path or 'not written'}")
    sys.exit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
