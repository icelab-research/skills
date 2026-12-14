---
name: audio-repair-tools
description: Installed, pinned tools for repairing spoken audio in reels and podcasts, and for checking that a repair didn't make speech worse. Denoise with DeepFilterNet, reduce room echo with WPE, balance speakers from the reel spec, and score before/after with DNSMOS. Use alongside dialogue-audio-improvement whenever an agent changes dialogue audio; repair first, regenerate only as a last resort.
metadata:
  version: "1.0.0"
---

# Audio repair tools

## Contract

`dialogue-audio-improvement` decides what to fix. This skill supplies the installed tools to
fix it and the checks that catch a fix that made things worse. Every tool here **repairs**:
it removes or rebalances what is in the recording and synthesises nothing. Generative
restoration is a last resort, described below.

Run `scripts/install.sh --check` first. If anything is missing, run `scripts/install.sh`. It
installs pinned, checksum-verified copies into `~/.local/share/icelab/audio-tools` (or
`$ICELAB_AUDIO_TOOLS`), so every run uses the same binaries and models. Never use a tool
copy from an old session folder.

## Match the problem to the tool

Name the audible problem first (see `dialogue-audio-improvement` step 2), then pick the
smallest tool for it. Process one dialogue track at a time, on a copy.

| What you hear | Tool | Command |
|---|---|---|
| Speakers at different levels | measure, then gain per speaker | `scripts/speaker_balance.py reel.json master.wav` |
| Hum or buzz at fixed pitches | narrow notch at the measured frequencies | ffmpeg `equalizer=f=<hz>:t=h:w=<q>:g=-<db>` per peak |
| Steady hiss, fan or room noise | DeepFilterNet3, limited mix | `scripts/denoise.sh in.wav out.wav [18]` |
| A voice sounds distant, roomy or thin | WPE dereverberation | `scripts/dereverb.py in.wav out.wav [--taps 10]` |
| Quiet or loud overall | gain plus a true-peak limiter, measured on the encoded file | `scripts/normalize_render.py render.mp4 out.mp4 reel.json` (video copied) |

Notes from testing these on our reels:

- **`denoise.sh` keeps sync.** It compensates DeepFilterNet's delay (0-sample lag measured at
  four points) and pads the ~30 ms it drops at the end, so the stem matches the input length
  exactly. The 18 dB limit matches earlier reels; lower it if speech sounds processed.
- **`dereverb.py` is gentle by default.** Raise `--taps` for a longer room tail and listen for
  pumping or a hollow sound. It leaves timing unchanged (0-sample lag measured).
- **Normalise loudness last, from an unlimited master.** The November masters were
  peak-limited before loudness was set: 9.7% of one master's 10 ms blocks sit within 1 dB
  of its peak. Raising such audio to −14 LUFS took +7 dB of gain and 6.7 dB of limiting, and
  level-matched BAK fell from 3.74 to 3.39. `normalize_render.py` reports `peaks_limited_db`.
  Above about 3 dB, rebuild the audio from the source with headroom instead.
- **Balance before denoising,** so the denoiser sees each speaker at a similar level.
  `speaker_balance.py` only suggests gains under 1 dB apart as "leave it alone".

## Check that the repair helped

After each repair, compare it with the version before it:

```bash
scripts/dnsmos.py --compare before.wav after.wav
```

DNSMOS predicts listener scores from 1 to 5: SIG (the speech), BAK (background) and OVRL
(overall). It needs no clean reference. Denoising the dogfood reel raised BAK from 3.09
to 3.49 with SIG unchanged, which is what a good repair looks like.

DNSMOS reacts to volume: turning a clip up 3.5 dB, with nothing else changed, dropped BAK
by 0.3. `dnsmos.py` therefore level-matches every clip to the same RMS before scoring, so a
change in score means the sound changed, not the level.

- A drop of **0.2 or more** in any score is flagged. Listen there and reduce or undo the step.
- A higher score is not proof of good sound. It is a regression alarm, not a verdict, and
  never replaces listening (`studio-audio-verifying`).
- Compare versions of the same clip only. Scores across different recordings mean little.

## Generative restoration: last resort

Tools that resynthesise speech (Resemble Enhance, AudioSR, ElevenLabs Voice Isolator, Adobe
Enhance) can invent consonants, alter a voice, or change a word. They are the audio version
of the AI-upscaled "4K" picture in the November reels. Use one only when:

1. every repair above has been tried and the problem is still audible, and
2. the user agrees, knowing the result is generated rather than restored.

When used, name the tool and model in the manifest, keep the repaired-only version beside it,
and listen word by word against the source for changed words and voice identity. Never call
generated audio "restored" or "studio quality".

## Output

For each processed track: the tool, version and settings, before/after DNSMOS, the
speaker-balance measurement, sample counts confirming unchanged length, and which steps were
tried and undone. Put these in the reel manifest so the next version starts from them.
