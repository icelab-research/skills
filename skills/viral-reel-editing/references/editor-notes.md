# Editor notes

Real corrections from reviewing our reels, each turned into a rule. Read this before
cutting and again before handing a render to the verifier. These are not general advice:
every entry happened, and each one cost at least one revision.

Add an entry when a revision comes from the user's own review, not from the agent's
self-check. Write the rule so the next editor can apply it without the original context.
Keep dialogue, names and private details out; cite the run or commit instead.

| Date | What happened | Rule | Source |
|---|---|---|---|
| 2026-11-24 | The caption box disappeared between word cues, so the subtitle bed flickered. | Keep a caption box and speaker tag on one continuous layer for the whole reel; time only the words. | commit `8e97ab5` |
| 2026-11-23 | Brand and audio guidance were not applied unless the orchestrator named them. | Load the brand, dialogue-reels-editing and dialogue-audio-improvement skills explicitly before cutting, and keep them active through every recut. | commits `1afa64b`, `8e97ab5` |
| 2026-11-27 | A "distinct" short was requested after earlier shorts already used parts of the same conversation. | When a new short must be distinct, list the source ranges of earlier shorts from the same episode and prove the new cuts are disjoint; record both in the edit card. | run `20261127-dating-app-human` |
| 2026-11-29 | A completion message called a reel "studio quality" after the audio had been copied unchanged and only AI review had run. | Never report studio quality from an export, a resolution bump or an AI review. Say which audio and picture processing actually ran and that listening is still pending. | Episode 0 assets thread, run 21 |
| 2026-11-30 | All 14 Episode 0 reels measure −15.5 to −18.2 LUFS, below the −14 target, because their masters were limited before loudness was set. Most were already published, so the user chose to leave them and fix loudness on the next edit. | When recutting any Episode 0 reel, rebuild the audio from the source with headroom, then run `audio-repair-tools/scripts/normalize_render.py` and `reel_qa.py --dnsmos` against the old render. Don't re-normalise a published render in place. Two 4K manifests point to deleted `alternate_1080p` files; fix those references before reusing them. | loudness pass, commit `sstv` |
