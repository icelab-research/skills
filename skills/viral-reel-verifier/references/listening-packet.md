# Listening packet

Every reel needs a person to listen before it can pass, and past runs stalled at
"blocked: listening review pending". The packet turns that into a one-minute task. Send
it whenever the verdict is blocked only on listening or lip sync, after the splice sheet
and every check the agent can run have passed.

```text
render: ![<clip title> vNN](/absolute/path/to/render.mp4)
version / sha256 / duration:
already checked by the agent: decode, frame count, loudness, splice sheet, captions vs. edited audio, privacy
not checked: listening, lip sync at normal speed, comic timing

listen at:
  00:03.2  splice between two takes. Is the word "<first word after the cut>" complete?
  00:07.8  speaker switch. Do the lips match the voice?
  00:11.0  payoff. Is there enough room before the cut for it to land?
  (3–5 timestamps, each tied to a real splice, switch or payoff from the cut map)

questions (answer yes / no / note):
  1. Any clipped word, click or level jump?
  2. Any shot where the face and voice drift?
  3. Does the ending land, or does it feel cut short?
```

Pick timestamps from the source-to-output map and the splice sheet, never at random. A
"no" becomes a revise finding with the timestamp the person gave. A full "yes" lets the
verifier pass that dimension and record who listened.
