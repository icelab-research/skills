---
name: viral-reel-verifier
description: Watch and listen to an edited Reel or TikTok to assess its setup, punchline or payoff, audience fit, pacing, audio, captions, and sync. Return timestamped fixes to viral-reel-editing and recheck each revised render until it passes or reaches a documented blocker or plateau.
metadata:
  version: "1.0.0"
---

# Viral reel verifier

Verify the actual export against the idea, source, references, and requested audience effect. This skill owns the verdict and revision brief; `viral-reel-editing` owns timeline changes. Use a fresh viewing pass with explicit criteria. A second agent is optional. A transcript, waveform, or fast cuts cannot prove a joke lands, and pass never predicts reach.

## Inspect

1. Identify the exact render version/hash, idea and edit card, audience, source map, selected 5–10 minute source window, any separate callback spans, coverage status, and studies. Check the 30–90 second output duration unless the user requested otherwise. Read previous findings to avoid cycling failed fixes. Missing references permit a labelled standalone review with reduced comparison confidence. Preserve the requested goal: assess humor when funny was requested and insight or surprise for a serious idea.
2. Watch and listen to the entire export at normal speed before reading the transcript or pausing. Note the earliest confusing, slow, rushed, inaudible, or unearned beat. Then inspect the card, replay suspect regions, and check original source context around questionable splices. Silent frames, ASR, transcript text, and loudness statistics alone are insufficient.
   Before viewing, run `scripts/reel_qa.py <render> <reel.json> --sheet`. It checks size, frame count, decode, loudness against the spec's target, black frames, silent stretches, captions, and whether audio changed from the parent, and writes `qa.json` with the render's hash. A failed required check is a revise finding. Its `--sheet` runs `scripts/splice_sheet.sh` on every cut; run that script directly to add speaker switches inside a cut. Read `sheet.png` and the full-size frames for crop drift, wrong speaker, a flickering caption box, and text under platform controls, and fix those before asking for listening.
3. Make a dedicated full-export listening pass for every non-semantic `um`, `uh`, similar filler, and dead silence, including lead-in, phrase gaps, and trailing air. Timestamp every occurrence. Retained meaningful pauses need output timestamps and a comprehension or payoff purpose. Conversational sound alone does not excuse filler. Check complete words and clean joins after removals. Repeat this pass on every revised export.
4. Evaluate these dimensions with output timestamps and evidence:

   | Dimension | Checks |
   |---|---|
   | Setup and payoff | Cold-viewer comprehension, expectation, exact line/action/contrast/reaction that pays it off, and no explanation that kills it. |
   | Audience and references | Engineering/developer/founder relevance, transferred comic or storytelling mechanism, and fit to this speaker's delivery. |
   | Timing and pace | Time to understand setup and register payoff, intentional pauses, preserved meaningful breath/glance/hesitation/reaction, and no captions or cutaways spoiling reveals. |
   | Audio and delivery | Every key word intelligible at ordinary volume; laughter, music, room tone, joins, and effects support the beat. Flag late, loud, masking effects or effects manufacturing a weak joke. |
   | Picture and captions | Correct speaker or truthful reaction, readable crops/text, accurate captions timed to edited audio, clear faces and visual evidence. Nothing private visible: screen content, notifications, file paths, people who didn't agree to appear, or private names in captions. |
   | Meaning and completion | Promise paid off, qualifications and chronology intact, clean exit without clipped words, accidental silence, black frames, or missing context. |

5. Compare each screen-share interval with the spoken context. Flag a relevant recording replaced by a still, an unrelated screen left in, or an unverified substitute. Check scrolling, legibility, privacy and sync in the export. For overlays, inspect entrance, hold, and exit against the dialogue skill's [overlay rules](../dialogue-reels-editing/references/web-overlays.md). Compare web content with its saved capture and provenance. Check context, attribution, mobile readability, timing, safe zones, face/caption clearance, and separate editable tracks. Keep original video visible unless the card specifies a full-screen cutaway. Verify continuous underlying picture and synchronized dialogue. Timestamp any misleading crop, unreadable overlay, accidental replacement, or interrupted dialogue.
6. Explain the proposed humor mechanism or serious payoff, setup, exact payoff beat, timing, and why it lands or fails for this audience. Compare references without treating their success as causal proof. Mark subjective uncertainty and separate reviewer reaction from observed audience evidence. Never invent laughter or use canned laughter as proof.
7. Verify [source fidelity and clip size](../dialogue-reels-editing/references/dialogue-reels-standard.md#15-source-fidelity-and-clip-size) against original-media provenance and actual export streams. Run `reel_qa.py` on every variant. Reject any file at or above 1,000,000,000 bytes and return it for re-encoding and full verification. Check full-resolution source/output frames for unintended detail loss, blur, banding, or color changes. Check audio balance, gaps, clipping, ambience, masking, and sync at beginning/middle/end and suspect cuts. Require [studio audio verification](../studio-audio-verifying/SKILL.md) on the actual export for the studio-quality requirement. When audio changed since the parent, add `--dnsmos` to `reel_qa.py`; a flagged drop is a revise finding to listen for. Measurements cannot replace listening.

Do not impose universal cut intervals or humor scores. Do not tighten every pause, speed up speech, or add effects by default. A fix can restore time or remove an effect. Never fabricate reactions, dialogue, or audience approval.

## Verdict and revisions

Write a [verification record](references/verification-record.md) in the run workspace with exactly one verdict:

- **pass**: requested effect is credible, promise is paid off, duration, source-fidelity, clip-size, and studio-audio requirements passed, and no material meaning, intelligibility, or sync issue remains. The full-export listening pass found no non-semantic filler or dead silence. Meaningful pauses have timestamped reasons. Include humor judgment and uncertainty.
- **revise**: source-supported actionable fixes remain. Give the earliest failing beat, highest-impact fix, and timestamped acceptance criteria. A wrong duration, unauthorized compressed export, avoidable video degradation, failed studio-audio check, or remaining non-semantic filler or dead silence requires revise. Remove filler and dead silence while preserving meaning, complete words, joins, and sync.
- **blocked**: required media, playback/listening, source context, size-compliant export capability, or usable material is missing, or revisions plateaued. State the exact limitation. Without listening, report **blocked: listening review pending** and send the user a [listening packet](references/listening-packet.md) so the review takes a minute.

Send revisions to the editor within existing authorization. Preserve previous timeline/render versions, fix the smallest set of beats, export, and return the actual revised file here. Recheck changed regions and watch/listen to the full short for regressions. Never reuse an earlier render's pass or accept the editor's claim as verification. When a revise finding came from the user's own review, add it to `../viral-reel-editing/references/editor-notes.md` as a rule, so the next cut starts with it.

Use one shared counter in the run record across editor and audio handoffs. After three substantive revision rounds by default, compare versions and report a plateau or remaining issue. The user can request more rounds. Stop earlier when source material cannot support the premise, inspection is unavailable, or a new asset/direction is needed. Report blocked with the best version and unresolved findings; retain earlier versions until user choice. Revisit candidates only if selection was delegated. Never restart discovery or reset the budget on handoff.

## Handoff

Return verdict tied to render, timestamped findings and acceptance criteria, revision history and before/after improvement or regression, and final record. State who or what viewed/listened, tools, and pending dimensions. Add a concise summary to the existing library result with render ID/hash, version, verdict, performed/pending checks, revision count, and next hypothesis. Keep private dialogue/media local. Retain later audience feedback even when it challenges the judgment.
