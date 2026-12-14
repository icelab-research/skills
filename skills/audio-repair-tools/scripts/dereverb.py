#!/usr/bin/env python3
"""reduce room echo on one dialogue track with weighted prediction error (wpe).

wpe estimates the late reverberation from the signal's own past and subtracts it. it
repairs rather than regenerates: nothing new is synthesised, so words and voice
identity stay the speaker's own. use it when a voice sounds distant or roomy, not noisy.
it works best on one mic per speaker; start gentle and listen against the original.

usage: dereverb.py input output.wav [--taps 10] [--delay 3] [--iterations 3]
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio_env import read_mono, use_tools_venv, write_wav  # noqa: E402

use_tools_venv()

import numpy as np  # noqa: E402
from nara_wpe.utils import istft, stft  # noqa: E402
from nara_wpe.wpe import wpe  # noqa: E402

RATE = 48000
# a 1024-sample window at 48 khz matches the 512-at-16 khz setup wpe is usually tuned for
STFT_SIZE, STFT_SHIFT = 1024, 256


def dereverb(samples, taps, delay, iterations):
    """run single-channel wpe in the stft domain and return samples of the same length."""
    spectrum = stft(samples[np.newaxis, :], size=STFT_SIZE, shift=STFT_SHIFT)  # (1, frames, bins)
    # wpe wants (bins, channels, frames)
    dry = wpe(spectrum.transpose(2, 0, 1), taps=taps, delay=delay, iterations=iterations,
              statistics_mode="full").transpose(1, 2, 0)
    return istft(dry, size=STFT_SIZE, shift=STFT_SHIFT)[0][: len(samples)]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--taps", type=int, default=10, help="how much reverb tail to model; more is stronger")
    parser.add_argument("--delay", type=int, default=3, help="frames of direct sound to leave alone")
    parser.add_argument("--iterations", type=int, default=3)
    args = parser.parse_args()

    samples = read_mono(args.input, RATE)
    dry = dereverb(samples, args.taps, args.delay, args.iterations)
    # wpe can raise the peak slightly; keep the same headroom as the input
    peak_in, peak_out = np.abs(samples).max(), np.abs(dry).max()
    if peak_out > peak_in > 0:
        dry = dry * (peak_in / peak_out)
    write_wav(args.output, dry, RATE)
    print(f"dereverbed (taps {args.taps}, delay {args.delay}, {args.iterations} iterations) -> {args.output}")


if __name__ == "__main__":
    main()
