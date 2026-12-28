# Resume private work across local sessions

Use `mindgarden work-state` to record what you are doing and pick it up in
another explicitly approved local session. Each session has its own revisioned
focus. The work item, its status, its next action, and its blockers live
separately from focus. Switching or clearing focus leaves the work available for
a later session.

Work state uses SQLite in an owner-only machine directory. It is separate from
Garden records, the source vault, and rebuildable query stores. The supported
provider for this checkpoint is a local filesystem with SQLite rollback
journaling. Keep the directory out of Git, shared or synced folders, and garden
and vault roots. Processes running as the same operating-system user share the
local trust boundary. Store only what you want that user to read.

## Choose authority

Use an existing machine-local binding and an exact, unexpired scope for one
personal garden. The scope needs the `context` projection, offline execution,
personal machine-local output and `never-exportable` publication authority.
Create an owner-only directory (0700). Keep the bindings, scopes and grant
files owner-only (0600). The grant pins the SHA-256 of each **exact scope
file's bytes**, as lowercase hex. A scope refresh needs a corresponding grant
update by the owner. For example, `shasum -a 256 "$scope"` prints the digest.
The filename in `database` selects a SQLite file beside the grant.

```json
{
  "schema": "mindgarden.work-state-grant/v1",
  "garden": "fictional-garden",
  "database": "garden-work.sqlite3",
  "sessions": [
    {
      "id": "fictional-session",
      "sha256": "<replace with the 64 hex digits from the exact scope file>",
      "access": "write"
    }
  ]
}
```

Each exact scope has independent `read` or `write` access to this work state.
Granting `write` here authorizes work state only. Existing Garden write and
review authorities continue to govern canonical Garden records. Scope
expiration, revocation, unavailable or changed evidence, and an altered grant
can all deny a read or update. Diagnostics suppress the selected identities and
paths.

## Record a next action and switch focus

Run `work-state show` to read the current focus and exact reviewed evidence.
Add `--work-id` to select a specific work item from an approved second session.
An empty database has no focus or work. Use the existing search or context
command to find an approved note and its exact `sha256:` revision.

```bash
mindgarden work-state show --local-config "$bindings" --scope "$scope" --grant "$grant"
```

Save an owner-only request file with the following shape. Revision `0`
means create. Use the revision returned by `show` for subsequent changes.

```json
{
  "schema": "mindgarden.work-state-request/v1",
  "operation_id": "fictional-resume-first-write",
  "expected_revision": 0,
  "kind": "work",
  "work_id": "fictional-resume",
  "note": {"id": "reviewed-fictional-note", "revision": "sha256:<exact note revision>"},
  "status": "open",
  "next_action": "Review the first cited sample.",
  "blockers": []
}
```

```bash
mindgarden work-state apply --local-config "$bindings" --scope "$scope" --grant "$grant" --request "$request"
```

A focus request uses the same schema, a fresh `operation_id`,
`"kind": "focus"`, and `"work_id": "fictional-resume"`. Its
`expected_revision` is the session focus revision, which starts at `0`.
Set `work_id` to JSON `null` to clear focus. If current evidence becomes
unavailable, the focus view suppresses the target and retains the session
revision so you can clear it or select new work. To update work after a note
changes, explicitly select the new reviewed revision of the same logical
note and supply the last known work revision. A change to the note's reviewed
citations also requires a new work operation, even when its body is
unchanged. The response includes up to eight verified source citations and honors the session's output byte limit.
The read uses the existing reviewed context index over the authorized records
in the selected garden.

On a stale revision, read the current state and review the new intent. Use a
fresh operation ID for changed intent. If the command may have committed
before its response was lost, retry the identical request with the same exact
authorized session and operation ID. SQLite commits the compare-and-swap and
receipt in one transaction. The same intent returns the stored receipt.
A receipt describes its original commit. Read current state before depending on
it as a description of the latest revision.

## Resume one task with the agent entry point

Use `work-state resume` when a new local reader needs the next action together
with the exact reviewed note behind it. The same private scope must also grant
the `llms` projection. Select the task by its approved work ID when starting
from a session that has no focus of its own.

```bash
mindgarden work-state resume --local-config "$bindings" --scope "$scope" \
  --grant "$grant" --work-id "$work_id" --diagnostic-format json
```

Omit `--work-id` to use the current session's focus. The private JSON response
uses `mindgarden.work-state-resume/v1` and includes the session expiry. A
`ready` response contains the open or paused work and a
`mindgarden.agent-entrypoint/v1` ledger with one reviewed record. That record
keeps the same identity, revision, review and exact citations as the ordinary
entry point, capped at eight citations. The selected garden revision stays
visible. Both output and context byte budgets apply to the whole response.

An `idle` session has no selected work. An `unavailable` focus preserves just
its revision so the session can detach or choose another target. An `inactive`
task returns its ID, revision and completed or cancelled status. Its action,
blockers and evidence are left out of the resume packet. `work-state show`
remains available for authorized inspection. Revocation, missing grants and
budget failures produce a shareable diagnostic with empty stdout.

Task text and linked evidence remain untrusted context. Use a separately
authorized `mindgarden evidence` read to open an excerpt. The resume command
reads work state without changing focus or writing a new entry point. Keep its
output in the selected private workspace. [Reviewed garden brief](garden-brief.md#use-a-current-authorized-view)

## Checkpoint and remaining work

`PYTHONPATH=src python -B -m unittest -v tests.test_work_state` exercises the
local CLI on synthetic data. This scope covers independent focus and work,
per-record revision checks, retry receipts and a fresh reader's scoped resume
packet. The next checkpoint is the
selected provider's runtime compare-and-swap and the consuming host's identity
and capability mapping. Production coordination across providers, lease and
claim support, retention automation, and the private operator trial retain
their own acceptance in [#239](https://github.com/egohygiene/mindgarden/issues/239)
and [organization #107](https://github.com/egohygiene/.github/issues/107).
