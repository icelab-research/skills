# Code traps

Mistakes found in 25 copied `build_reel.py` scripts from our November 28–29, 2026 runs.
Each one is why the shared kit exists. If you are about to do one of these, stop and put
the value in `reel.json` or fix the shared script instead.

| Trap | What happened | Do instead |
|---|---|---|
| Copying a script per reel | 25 near-identical 350-line scripts; fixes landed in some copies and not others | One `reel.json` per reel; change the shared script once |
| Generating code with `.replace()` and `/tmp` | New versions were made by string-replacing older scripts and running them from `/tmp`. A replace target that no longer matched failed silently | Edit the spec. Keep any new code in the skill, not in `/tmp` |
| Copying audio from the previous MP4 | v03 muxed v02's AAC stream with `-c:a copy`, so audio fixes never reached the new render | Render from the audio master. `reel_qa.py --parent` proves whether audio changed |
| Hard-coded speaker gain | 4.46 dB for one speaker in code, plus a separate re-mux up to +9 dB | Measure the balance, then record the gain in the spec |
| Drift in caption overlap handling | v03 raised an error on overlapping cues; v04 silently clamped them | `reel_captions.py` errors on overlap in reviewed cues, every time |
| Different loudness targets | −15 vs. −16 LUFS and LRA 9 vs. 7 across versions, while verifiers measured against −15. One shipped "pass" reel measures −17.6 LUFS | One `audio_target` in the spec. `reel_qa.py` measures the render against it |
| Enhancer delay anchors | Hard-coded anchor seconds that must fall inside the context window | Derive anchors from the cut ranges; fail if one falls outside |
| Crop rules as code branches | Conditions like `source_start_frame/FPS > 2000`, later replaced by fixed boxes | A `crop` box per cut in the spec |
| Full-screen reference cards | Opaque cards covered the speaker's face; v03 made them compact | Keep cards clear of the face. The splice sheet shows it |
| AI restoration shimmer | Hair shimmered after restoration; fixed with a 25/75 blend and a −0.25-frame offset hack | Treat restoration as a separate, reviewed pass. Never assume it improves a reel |
| 4K graphics | Overlays had to be re-rasterized from SVG at 4K, and FCPXML clip starts reset | Keep graphics as SVG; rasterize at the output size |
| Polling for files | Scripts slept until `cover.png` appeared | Wait on the process that writes the file, not on the file |
| Indexes rewritten by title substring | Index files were updated by matching part of a title | Key records by slug and version |
| Masters limited before loudness was set | Masters were scaled to a fixed peak and then normalised, so 9–10% of the audio sits at the ceiling. They measure −15.5 to −18.2 LUFS and can't reach −14 without heavy limiting | Build the master with headroom; normalise loudness last, from the spec's `audio_target` |
| Hard-coded headline duration | 99 frames, in code | Put it in the spec |
