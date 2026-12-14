---
name: viral-reel-editing
description: Match researched viral ideas to an actual long-form recording, propose timestamped shorts including truthful nonlinear sequences, and execute idea-specific edits. Use when both recording material and an idea library or supplied idea are available; not for discovering reference videos.
metadata:
  version: "1.0.0"
---

# Viral reel editing

## Contract

Make a short from the intersection of a strong idea and what the recording actually supports.
Reordering time is allowed; manufacturing a claim, response, chronology, or reaction is not.
Every final dialogue segment must map back to its source file, speaker, and in/out timestamps.
Select 5–10 minute source windows before assembling a 30–90 second reel.
**Every short must be under 1 GB.** Follow the [source fidelity and clip size rules](../dialogue-reels-editing/references/dialogue-reels-standard.md#15-source-fidelity-and-clip-size) for every variant. Deliver studio-quality audio verified on the actual export.
Deliver a fast-paced dialogue edit: remove every non-semantic `um`, `uh`, and similar vocal
filler, plus all dead silence, including empty lead-in, gaps between phrases, and trailing air.
Keep only pauses that serve comprehension, meaning, or a deliberate payoff; they are not dead air.

## Phases

1. Resolve this skill's real source and owning checkout; read relevant ideas and studies from
   `skills/viral-reels-library/`, plus the current run handoff when present.
   A user-supplied idea can also be used; label it untested if no research supports it.
   Read [editor notes](references/editor-notes.md): past corrections that apply to every cut.
2. Inventory the supplied recording, transcript, cameras, audio, timing basis, and editor.
   Follow [episode mining](references/episode-mining.md) for chunked full-transcript coverage, resumable records, source-window selection, and nonlinear narrative editing.
   If it is missing, transcribe the recording with word timestamps. If only an untimed
   transcript is available, propose passages but align them to media before precise cutting.
   Never invent timestamps. Without media/editor access, deliver a plan and mark editing pending.
3. Build an episode map: claims, explanations, demonstrations, stories, disagreements,
   changed minds, surprising facts, funny moments, questions, and complete payoffs.
   Complete the coverage ledger and reconcile cross-chunk setups, payoffs, callbacks, and qualifications before ranking.
4. Match passages against each idea's required evidence. Prefer a surprising technical truth,
   a specific useful demonstration, or a complete founder story over a generic inspirational
   excerpt. Include promising unconventional constructions when the recording supports them:
   payoff-first then explanation, a later qualification introducing an earlier claim, or a
   thematic sequence assembled from distant timestamps. Do not force an idea without a payoff.
5. Propose ranked 5–10 minute source windows using [candidate cards](references/edit-card.md),
   each with a proposed 30–90 second cut, edit order, and rejected alternatives.
   Compare a chronological assembly with a purposeful reordered option where promising. Rank by audience relevance, clarity of promise/payoff,
   evidence fit, originality, and feasibility; do not assign a fabricated probability of virality.
   Obtain a choice only when the user has not already selected an idea or delegated selection.
6. Execute the chosen card on a duplicate, versioned timeline. The card's recipe governs the
   edit; avoid applying the same pacing, memes, or punch-ins to every idea. Verify each selected
   passage against its original context and listen to every new sentence boundary.
   Make a dedicated filler-and-silence pass using word timestamps and audio playback; transcripts
   and silence detection alone can miss fillers and short empty gaps. Ripple-delete each removal
   across linked A/V, preserving complete words, natural breaths, meaning, and lip-sync. Smooth
   joins with short audio crossfades or room-tone handles where needed, without restoring dead air.
7. For detailed execution load the existing `dialogue-reels-editing` skill when available.
   In this repository it is `skills/dialogue-reels-editing/SKILL.md`; resolve from the repo
   root rather than assuming it is globally installed. Use the show's brand guidance when
   applicable. If unavailable, retain these minimum delivery requirements: linked A/V edits,
   correct visible speaker, complete words, clean dialogue, truthful corrected captions,
   readable vertical framing, untouched source, editable timeline, and a full playback review.
   This skill's filler-and-silence requirement takes precedence over optional filler retention in
   the execution guidance: do not restore a non-semantic `um` or `uh` merely to sound less polished.
   Review synchronized screen footage first. Record the source range and why any replacement is necessary in the edit card.
   Follow its [overlay rules](../dialogue-reels-editing/references/web-overlays.md) for capture, provenance, timing, and composition over the original video.
8. Build captions from the edited dialogue, not the original episode order. Review reordered
   pronouns, qualifications, technical names, tense, causal claims, and implied questions.
   Show reaction shots only when they genuinely belong to that moment; a nonsynchronous
   illustrative cutaway must not pretend to be a response. Preserve original A/V sync.
9. Review story/meaning, speaker/framing, audio/lip-sync, and captions in separate passes.
   Inspect every splice and the beginning/middle/end. Export a clean vertical master and
   a caption file, preserving an editable project and source-to-output cut manifest.
   Listen to the entire export at normal speed for remaining fillers, dead silence, clipped words,
   and abrupt joins. Fix and re-export any misses; include this pacing requirement in the verifier
   handoff and identify any intentionally retained meaningful pause by output timestamp and purpose.
   Report checks actually performed and any limitations; do not call an unwatched render QA'd.
10. Load `../viral-reel-verifier/SKILL.md` from this skill's resolved source directory to review
    the actual export. Act on its timestamped revision brief within the user's authorization,
    preserve previous versions, and export a revised render. Return that file to the verifier
    for a fresh verdict; follow its revision bound and report blockers or a plateau honestly.
    Revision handoffs resume at the relevant editing step, not discovery or candidate selection.
11. Add a minimal edit-result record to the library, linking the idea, run, and verification IDs. Keep private
    source dialogue, customer material, and working media out of GitHub unless explicitly
    authorized for that repository. Record later publication outcomes as dated observations;
    do not publish, schedule, or claim performance merely because a render exists.

## Output format

Coverage ledger, episode map with resolved/open connections, ranked source windows and candidate cards, selected idea ID and recipe, source-to-output segment map, editable timeline,
render, captions, verification verdict and revision history, and a result summary for the research library. A plan-only
delivery explicitly lists missing assets or access and does not claim an edit was executed.

## Kit

Describe each reel version in one `reel.json` ([schema](references/reel.schema.json)) and run
the shared scripts against it. Don't copy a build script per reel: 25 copies drifted apart in
November, and [code traps](references/code-traps.md) lists what went wrong. An existing
`manifest.json` or `edit-recipe.json` already works as a spec.

- `scripts/reel_captions.py reel.json [--transcript words.json]` maps transcript words through
  the cuts into phrase cues. `reviewed-captions.json` replaces them when present. It fails on
  overlapping, out-of-range or over-long cues, then writes `captions.json` and `captions.srt`.
- `../viral-reel-verifier/scripts/reel_qa.py render.mp4 reel.json --sheet` runs the technical
  checks against the spec's targets and builds the splice sheet. Run it before every handoff
  to the verifier.

If the kit lacks something a reel needs, add it to the shared script or the spec, not to a
one-off copy.

## Traps

These bit earlier runs. Check for them before they cost a revision.

- **Camera movement vs. a fixed 9:16 crop.** A moving source camera can carry the speaker
  out of a static vertical crop. Check every source passage across its whole range, not
  just its first frame. Reframe it with keyframes or drop the passage, rather than shipping a
  half-framed face. (A London aside took three versions to cut.)
- **The saved timeline's camera can be wrong.** A source timeline showed the listener while
  the other person spoke. Confirm the speaker from visible mouth movement and voice, not
  from the existing edit, and note the correction in the edit card.
- **Resolve control can time out.** Save Project As under a new name before structural work.
  If the controller times out, treat it as a connection failure, never force quit, and ask
  the user to reopen the project.
- **Interchange imports stop at missing media.** FCPXML drafts open with missing-media
  prompts when Resolve's Media Storage points at an old folder. Check Media Storage
  before importing, and don't call a draft imported until its timeline exists.
- **Captions mapped from an old transcript are drafts.** Captions carried through earlier
  cuts drift from the edited audio. Rebuild or recheck them against the new cut.
- **This machine's ffmpeg has no `drawtext`.** Draw titles and captions as images or in
  Resolve; don't plan a burn-in that depends on it.

## Anti-patterns

- Do not create synthetic dialogue or remove a qualification to strengthen a hook.
- Do not stitch unrelated words into a sentence the speaker never intended.
- Do not imply two separately recorded statements were a live exchange.
- Do not bury an absent payoff under captions, effects, or a misleading headline.
