## GitHub synchronization

When the user requests this GitHub-backed learning loop, accumulate the current run on a
scoped branch of the repository that owns the library and open or update its draft research PR.
For a local-only invocation, keep changes local. Publishing to another repository, merging,
or posting social content requires its own user instruction.

Studies of other creators' posts, run logs and results go to a private library unless the user
explicitly asks to publish them. Idea cards and `patterns.md` may go to a public library only
after removing creator names, handles, post links and commentary about specific people.

Before writing, inspect git status, current branch, relevant PRs, and existing records.
Fetch the remote and use a suitable clean research branch; preserve unrelated edits and staging.
If this checkout has unrelated work, use a separate linked worktree, then install nothing from
that temporary checkout. Record its location for resuming. Do not mix research into a skill
implementation branch. Do not switch branches underneath uncommitted user work.
If the skills are not merged yet, base the research PR on their branch and state that dependency.

Stage only the intended library records. Review for secrets, signed media URLs, large files,
copied transcripts, and private episode content. Run the repository's applicable PR checks.
Commit, push, and open/update a draft PR with the study links, idea changes, limitations,
and verification performed. Never auto-merge or force-push. If access, push, or CI fails,
retain the local records, report the precise unsynced state, and resume the same run later.

When another run changed a record, merge the dated observations rather than overwriting it.
The loop should improve the library even when a hypothesis fails or no clip is editable.
