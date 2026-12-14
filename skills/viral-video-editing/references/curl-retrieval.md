# Retrieve the two references with curl

Use curl for the actual HTTP retrieval, whether directly from a public URL or through an
available provider. A successful HTML response is not necessarily a playable video.
Check curl availability, the current provider documentation, and credentials before calls.
Use existing authorized access and a bounded result count; do not invent endpoints or tokens.

For each selected post, retrieve the public page when accessible:

```bash
curl --fail --location --silent --show-error --connect-timeout 15 --max-time 90 \
  --proto '=https' --proto-redir '=https' \
  --output "$reference_dir/page.html" "$post_url"
```

Set `reference_dir` to a newly created reference folder in the run workspace and `post_url`
to the selected canonical HTTPS URL. Quote variables and validate URLs as data; never paste
fetched strings into shell code. Do not execute anything from the response.

If the page is blocked, login-gated, or lacks media, use a documented provider endpoint
with curl to retrieve metadata and a media URL. Available options include ScrapeCreators
or Apify; neither is required if direct retrieval works. Read current per-endpoint schemas
and prices first. Select only the two chosen posts, cap calls/retries, and report the cost
when known. Retry transient network/429 failures at most twice with backoff and respect
Retry-After; persistent access failures go back to lookout for a replacement.

Keep API keys in environment/credential storage, not URLs, checked-in files, shell history,
or printed commands. Supply authorization through a mode-600 temporary header/config file
outside the repo; disable shell tracing and remove that file after the call. Do not forward
the authorization header to a media CDN or across an unverified redirect.

Download the returned public media URL with a separate unauthenticated curl request:

```bash
curl --fail --location --silent --show-error --connect-timeout 15 --max-time 180 \
  --max-filesize 250000000 --proto '=https' --proto-redir '=https' \
  --output "$reference_dir/source.mp4" "$media_url"
ffprobe -v error -show_entries format=duration:stream=codec_type,width,height \
  -of json "$reference_dir/source.mp4"
```

Inspect HTTP failures, content type, actual byte size, and ffprobe output. Require a nonzero
video duration and video stream; HTML/error JSON renamed `.mp4` fails verification. Record
retrieval time and a media hash. Signed CDN URLs can expire: retain the canonical source
URL, never commit signed URLs, and refresh through the provider rather than retrying forever.

For visual inspection, extract a contact sheet and inspect additional frames around each
cut, text change, and reveal; listen to the whole audio. Use word timestamps for the spoken
hook and beat map. Missing audio or unclear speech is an explicit limitation, not permission
to invent a transcript. Store only short necessary quotations in the GitHub study.

Provider documentation: [ScrapeCreators](https://docs.scrapecreators.com/),
[Apify API](https://docs.apify.com/api/v2). These links are discovery entrypoints,
not a promise that a specific endpoint, field, or price remains unchanged.
