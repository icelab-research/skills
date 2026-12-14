---
name: viral-reels-orchestrator
description: Run the Ice Lab viral reels learning loop across niche discovery, two-video research, a GitHub idea library, episode mining, idea-driven editing, and verification with recuts. Use for the complete loop rather than a single stage.
metadata:
  version: "1.0.0"
---

# Viral reels orchestrator

Coordinate discovery, two-video research, episode matching, editing, verification, and learning. Run stages sequentially in the current session; parallel agents are optional. Defaults are engineering, developer tools, and tech founders on Instagram and TikTok. Carry user corrections through every stage. Virality remains a hypothesis.

## State and loading

Resolve this skill's real source and owning checkout. The canonical library is `skills/viral-reels-library/` there. Read its README and relevant existing records once; an empty library is valid. If installed without a repository, ask which checkout holds the library rather than creating a second one.

Resume an existing run or create a UTC-time-plus-suffix ID. Keep private media, raw responses, transcripts, and projects outside the skill checkout in `work/viral-reels/<run-id>/` in the episode workspace. Maintain `run.md` with library root, scope, current stage, decisions, artifact paths including research brief, coverage ledger and episode map, selected study/idea/candidate IDs, exact render version/hash, verification status, shared revision counter, limitations, and next action.

Load each skill when its stage starts. Reuse already-read guidance and artifact paths; avoid copying full instructions, transcripts, or prior reports into handoffs. Use the reel editor's transcript-coverage procedure for full-episode matching, then load only selected source ranges during execution.

## Stages

1. Start with recent discovery and performance evidence, before mining the episode. Load [lookout](../viral-reel-lookout/SKILL.md), which owns dated metrics, creator baselines, and the recent search window. Review available latest own-account results too; missing private analytics remain unknown. Select exactly two distinct accessible references not already studied. One per platform is useful when suitable.
2. Load [research](../viral-video-editing/SKILL.md). Retrieve both with curl, inspect, and update the library. Record a compact research brief with metric dates and limitations, observed hook/pacing/payoff devices, transferable patterns, and recording evidence each recipe requires. Finish this learning step before episode mining. Return inaccessible references to lookout; allow at most two replacements per failed slot, then mark research incomplete.
3. Before cutting, load [Randomly Distributed branding](../randomly-distributed-video-brand/SKILL.md), its guidelines and brand kit, [reel editing](../viral-reel-editing/SKILL.md), [dialogue editing](../dialogue-reels-editing/SKILL.md), [dialogue audio improvement](../dialogue-audio-improvement/SKILL.md), and [audio repair tools](../audio-repair-tools/SKILL.md) for the installed denoise, dereverb, speaker-balance and DNSMOS tools (repair first; generative restoration only as its last resort describes). Keep their requirements active during recuts. Use another brand only on explicit user request.
   Map the full episode using the reel editor's coverage ledger. Propose 5–10 minute source windows matched to the research brief, then cut the chosen window into a 30–90 second reel. Consider purposeful sentence resequencing under its meaning checks. If selection is delegated, choose and explain the strongest candidate; otherwise obtain a choice. The reel editor owns the stricter non-semantic filler and dead-air policy.
   Review the original screen share against each spoken reference before sourcing visuals. Keep relevant footage in motion and follow the [screen-share priority](../dialogue-reels-editing/references/web-overlays.md) for exceptions.
   **Every short must be under 1 GB.** Follow the [clip-size rules](../dialogue-reels-editing/references/dialogue-reels-standard.md#15-source-fidelity-and-clip-size) and deliver studio-quality audio verified by listening.
4. Verify each finished short independently with [studio audio verification](../studio-audio-verifying/SKILL.md), then [reel verification](../viral-reel-verifier/SKILL.md). Pass timecoded audio findings and listening status. Include duration, original-media provenance, exact file size in bytes, studio-audio status, brand, and applicable overlay criteria. Return revisions to editing and audio repair, re-export, and repeat both verifiers. Use the reel verifier's shared revision budget and plateau handling. Missing media or listening access means pending verification.
5. Record exact final version, verdict, revision history, and unresolved issues. Update the library and same research PR when synchronization is in scope, following its README. Attach later native metrics and bounded conclusions when available.

## Boundaries and output

Run only the requested stage for research-only or edit-only work. Without a recording, finish research and mark matching pending. If new references fail, authorized editing can use prior documented ideas with that limitation stated. Resume recuts at editing; do not restart discovery or selection.

Return run scope, two reference IDs, completed/pending stages, library paths and synced GitHub URLs, coverage/map paths, selected source-window and candidate/idea IDs, timeline/render paths, verdict for the exact render, revisions, limitations, and next hypothesis. Export alone is not completion. Do not publish, schedule, auto-merge, invent metrics, or launch background cycles.
