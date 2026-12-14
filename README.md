<img src="assets/icon.svg" width="64" height="64" alt="">

# skills

Reusable agent skills published by Ice Lab Research.

Tools for working with media, published by [Ice Lab](https://icelab.sh).

## available skills

| Skill | Purpose |
|---|---|
| [`dialogue-audio-improvement`](skills/dialogue-audio-improvement/SKILL.md) | Improve spoken audio with source diagnosis, proportionate noise repair, and listening and sync checks. |
| [`dialogue-reels-editing`](skills/dialogue-reels-editing/SKILL.md) | Edit multi-speaker podcast and interview footage into synced, captioned, studio-polished short-form video. |
| [`randomly-distributed-video-brand`](skills/randomly-distributed-video-brand/SKILL.md) | Apply the show's retro-technical identity to covers, captions, and video graphics. |
| [`studio-audio-verifying`](skills/studio-audio-verifying/SKILL.md) | Diagnose and verify spoken-audio cleanup for publishable video and podcasts. |
| [`viral-reels-orchestrator`](skills/viral-reels-orchestrator/SKILL.md) | Run discovery, two-video research, the idea library, episode mining, editing and verification as one loop. |
| [`viral-reel-lookout`](skills/viral-reel-lookout/SKILL.md) | Find engineering, developer-tool and tech-founder outliers on Instagram and TikTok worth studying. |
| [`viral-video-editing`](skills/viral-video-editing/SKILL.md) | Tear down two reference videos and add sourced patterns and idea cards to the [library](skills/viral-reels-library/README.md). |
| [`viral-reel-editing`](skills/viral-reel-editing/SKILL.md) | Match ideas to an episode and cut timestamped, meaning-preserving shorts. |
| [`viral-reel-verifier`](skills/viral-reel-verifier/SKILL.md) | Check payoff, pace, audio, captions and sync; return timestamped fixes and recheck revised renders. |
| [`audio-repair-tools`](skills/audio-repair-tools/SKILL.md) | Pinned denoise, dereverb, speaker-balance and DNSMOS tools for dialogue repair. |
| [`core-media-tools`](skills/core-media-tools/SKILL.md) | Map the editing skills' phases onto Ice Lab Core's media tools, with fallbacks. |

Routing notes are in [`RESOLVER.md`](RESOLVER.md). The machine-readable package index is in [`manifest.json`](manifest.json).

## install

Install a skill with the [skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add icelab-research/skills --skill dialogue-audio-improvement
npx skills add icelab-research/skills --skill dialogue-reels-editing
npx skills add icelab-research/skills --skill randomly-distributed-video-brand
npx skills add icelab-research/skills --skill studio-audio-verifying
npx skills add icelab-research/skills --skill viral-reels-orchestrator
```

The viral-reels skills link to each other and to the dialogue and audio skills, so install them together (`npx skills add icelab-research/skills --all`) when running the full loop.

The CLI copies the whole skill directory, so each `SKILL.md` keeps its local assets, templates, scripts, and guidance.

## license

[MIT](LICENSE)
