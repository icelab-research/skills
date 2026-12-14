# Viral reels library

Shared, GitHub-backed research for engineering, developer tools, and tech-founder shorts
on Instagram and TikTok. It is shared data for the five viral-reels skills, not an installable
skill itself. This public copy holds idea cards and the pattern index; Ice Lab keeps
per-post studies, run logs and results in a private library with the same layout.

## Ownership and records

Use the checkout owning the installed skills as the canonical library. Resolve symlinks
first. Keep downloaded media, raw API responses, credentials, unpublished transcripts,
and editor projects in the episode workspace outside this checkout.

Create records only when real evidence exists:

- `runs/<UTC-date-time>-<suffix>.md`: scope, search provenance, selected study IDs, pair
  comparison, idea changes, edit IDs, completed/pending stages, and limitations.
- `studies/<platform>-<post-id>.md`: stable platform ID, canonical source URL, dated metrics,
  inspection evidence, timestamped beat analysis, and hypotheses.
- `ideas/<descriptive-slug>.md`: stable idea ID, linked studies/patterns, recording requirements,
  editing recipe, confidence, and dated outcomes. Reuse an existing idea rather than creating
  a new card for a cosmetic hook variation.
- `results/<run-id>-<candidate-id>.md`: idea ID, anonymized episode/candidate ID, edit status,
  verification verdict tied to a render version/hash, checks performed/pending, revision count,
  before/after findings, and later authorized post URLs, metrics, cohort, and observations.
- `patterns.md`: concise index linking patterns to studies, idea cards, and counterevidence.

All records use Markdown and relative links. Avoid personal data and absolute machine paths.
Preserve historical metric snapshots and label corrections; do not replace old observations
with newer counts. Different media posted under different IDs can still be the same reference.
Link cross-posts to one underlying study rather than counting them as independent evidence.

Confidence labels: **candidate** (one example), **repeated observational pattern**
(independent examples, with sample count), **tested on our account** (linked results and
comparison limits), **retired** (reason and retained evidence). None guarantees virality.

## GitHub synchronization

For a requested GitHub-backed loop or authorized synchronization, read [GitHub synchronization](github-sync.md) before writing records. Local-only runs keep records local.

## Starting state

No videos have been crawled or analysed by installing these skills. The first research run
creates the first evidence records and pattern index; do not seed fictional success stories.
