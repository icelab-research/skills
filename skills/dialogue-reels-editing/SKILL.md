---
name: dialogue-reels-editing
description: |
  Edit podcast and interview dialogue into compact short-form videos while
  preserving meaning, lip-sync, speaker visibility, clean audio, and editable
  captions. Use for Reels, TikTok, YouTube Shorts, or any multi-speaker vertical
  clip that needs silence and filler removal, active-speaker switching, and
  frame-accurate quality control. Not for music-video rhythm or beat cutting,
  or general long-form video assembly.
metadata:
  version: "1.0.0"
  short-description: Edit synced multi-speaker dialogue reels
---

# Dialogue reels editing

Edit compact podcast and interview shorts without changing meaning, emotional cadence, lip-sync, or speaker identity. Preserve an untouched source and a versioned editable timeline. Do not generate or warp mouths to repair sync. **Every short must be under 1 GB.** Preserve original-media quality, measure each finished file, and verify studio-quality audio under the editing standard's fidelity requirements.

## Load guidance for the current task

- For cutting and delivery, read [the editing standard](references/dialogue-reels-standard.md). It owns thresholds, sync diagnosis, speaker selection, captions, audio, framing, final QA, and [source fidelity and clip size](references/dialogue-reels-standard.md#15-source-fidelity-and-clip-size).
- Before choosing a clip, read [organic reach](references/organic-reach-playbook.md). Reuse an existing candidate card if it covers the same decisions; do not repeat selection for an approved edit.
- When using web screenshots or other overlays, read [web overlays](references/web-overlays.md). Place editable overlays above the running original video and preserve continuous synchronized dialogue.
- For platform tests, publishing, or analytics, read [publication and learning](references/publication-learning.md).
- Apply the show's brand skill or style guide when available. Load detailed audio repair guidance for observed problems.

## Workflow

1. Duplicate and name the timeline with episode, clip, and version. Save a checkpoint. Audit frame/sample rates, source timecode, channels, cameras, and authoritative dialogue. Establish a known sync anchor.
2. Transcribe with word timestamps, identify speakers, and mark overlaps. Treat diarization as provisional until audio and visible mouth movement agree.
3. Record a candidate card with the cold viewer, promise, first frame, first spoken line, payoff, original source range, and reason to finish, share, save, or watch the episode. Draft several truthful hooks before choosing. Build a complete hook, setup, development, payoff, and exit.
4. Remove only dead air and non-semantic fillers. Preserve natural breaths, intentional hesitation, comedic timing, and room-tone handles. Apply the standard's contextual filler decisions unless the invoking workflow explicitly requires stricter removal.
5. Ripple linked picture, dialogue, captions, overlays, and effects together. Repair joins with a motivated angle, punch-in, reaction, or B-roll. Keep the active speaker visible by default. Use split screen for genuine overlap and reactions only with editorial intent.
6. Add memes, reactions, percussion, and effects only to strengthen a specific beat. Confirm reuse rights before import and record source URL, creator, license, and usage timestamps. Create an original branded reaction when rights are unclear. Keep an effect-free version.
7. Repair source defects before proportionate audio processing. Follow the standard's cleanup order and source-specific stages. Compare level-matched untreated and processed audio for artifacts.
8. Build complete editable captions from the edited dialogue. Check surrounding context, technical names, and speech timing. Keep a subtitle box and speaker tag on continuous separate layers while only words change; inspect gaps, cuts, and endpoints for flicker.
9. Recheck sync at the audit anchor, beginning, middle, end, every dialogue edit, and speaker switch at normal speed. Run the standard's separate story, picture, sync/audio, caption, and delivery QA passes on the actual export. Fix missing media, sound, black frames, gaps, or framing failures before delivery.
10. Plan one core export and vary one hypothesis at a time for any platform test. Never promise virality. Record publication variants only when posting and analytics are in scope.

## Delivery

Provide the editable timeline, caption file, clean master, publish render, cover still, and manifest containing:

- Episode, clip title, source in/out, output duration, frame rate, and aspect ratio.
- Hook, setup, payoff, final line, candidate card, considered hooks, chosen retention hypothesis, and platform test plan.
- Removed silence/fillers, ambiguous removals preserved, and every intentional mute, beep, omission, or unresolved uncertainty.
- Original-media provenance and source/output video specifications, codec/container and exact file size in bytes, and source-to-export visual comparison.
- Authoritative audio, measured sync correction, processing, loudness target, and actual-export studio-audio listening status.
- Speaker switches, intentional reactions, caption corrections, and asset credits with output timestamps and rights.
- Deliverable paths and checks actually performed, including any pending review.

Use [reels_preflight.sh](scripts/reels_preflight.sh) for read-only media inspection, silence proposals, and loudness measurements. Proposals and metrics do not replace contextual playback.
