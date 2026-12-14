#!/usr/bin/env python3
"""estimate speech quality with microsoft's dnsmos, to catch processing that made it worse.

dnsmos predicts the 1–5 scores listeners gave in the deep noise suppression challenge:
sig (speech itself), bak (background) and ovrl (overall). it needs no clean reference.
treat it as a regression alarm between versions of the same clip, never as proof that
speech sounds natural: a voice can score well and still sound wrong to a person.

dnsmos is level-sensitive: turning a clip up 3.5 db, with nothing else changed, dropped
bak from 3.06 to 2.74 on one of our reels. so every clip is level-matched to the same
rms before scoring, and a score change means the sound changed, not the volume.

usage: dnsmos.py file [file ...]          scores each file
       dnsmos.py --compare before after  scores both and flags a drop
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio_env import TOOLS_ROOT, INSTALL_HINT, read_mono, use_tools_venv  # noqa: E402

use_tools_venv()

import numpy as np  # noqa: E402
import onnxruntime  # noqa: E402

RATE = 16000
WINDOW_SECONDS = 9.01
MODEL = TOOLS_ROOT / "models/dnsmos_sig_bak_ovr.onnx"
# calibration from microsoft's dnsmos_local.py (non-personalised model)
CALIBRATION = {
    "SIG": np.poly1d([-0.08397278, 1.22083953, 0.0052439]),
    "BAK": np.poly1d([-0.13166888, 1.60915514, -0.39604546]),
    "OVRL": np.poly1d([-0.06766283, 1.11546468, 0.04602535]),
}
# a drop this large between versions is worth a listen; it is a heuristic, not a standard
DROP_TO_FLAG = 0.2
# every clip is scored at this rms, so loudness differences don't move the scores
MATCHED_RMS_DB = -26.0


def score(path, session):
    """average the model over 9-second windows hopped by one second, as the reference does."""
    audio = read_mono(path, RATE)
    rms = np.sqrt(np.mean(np.square(audio, dtype=np.float64)))
    if rms > 0:
        audio = (audio * (10 ** (MATCHED_RMS_DB / 20) / rms)).astype(np.float32)
    window = int(WINDOW_SECONDS * RATE)
    # short clips are looped up to one window, matching the reference implementation
    while len(audio) < window:
        audio = np.concatenate([audio, audio])
    hops = int(np.floor(len(audio) / RATE) - WINDOW_SECONDS) + 1
    raw = []
    for hop in range(hops):
        segment = audio[hop * RATE: hop * RATE + window]
        if len(segment) == window:
            raw.append(session.run(None, {"input_1": segment[np.newaxis, :].astype(np.float32)})[0][0])
    sig, bak, ovrl = np.mean(raw, axis=0)
    return {name: round(float(CALIBRATION[name](value)), 2) for name, value in
            (("SIG", sig), ("BAK", bak), ("OVRL", ovrl))}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="*", type=Path)
    parser.add_argument("--compare", nargs=2, type=Path, metavar=("BEFORE", "AFTER"))
    parser.add_argument("--json", action="store_true", help="print machine-readable results")
    args = parser.parse_args()
    if not MODEL.exists():
        sys.exit(f"dnsmos model missing at {MODEL}; {INSTALL_HINT}")
    session = onnxruntime.InferenceSession(str(MODEL), providers=["CPUExecutionProvider"])

    if args.compare:
        before, after = (score(path, session) for path in args.compare)
        drops = {name: round(before[name] - after[name], 2) for name in before}
        flagged = [name for name, drop in drops.items() if drop >= DROP_TO_FLAG]
        result = {"before": before, "after": after, "drop": drops, "flagged": flagged}
        if args.json:
            print(json.dumps(result))
        else:
            for name in before:
                mark = "  <- dropped, listen here" if name in flagged else ""
                print(f"{name:5} {before[name]:.2f} -> {after[name]:.2f}{mark}")
        return

    for path in args.files:
        result = score(path, session)
        print(json.dumps({"file": str(path), **result}) if args.json else
              f"SIG {result['SIG']:.2f}  BAK {result['BAK']:.2f}  OVRL {result['OVRL']:.2f}  {path.name}")


if __name__ == "__main__":
    main()
