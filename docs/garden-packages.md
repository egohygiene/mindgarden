# Select public garden packages for a local project

A Mindgarden package is a verified, rendered public garden supplied as a local
directory. Its exact reference records the publisher's garden and canonical
URI, the descriptor revision and checksum, and the rendered manifest revision
and checksum. The rendered pages and agent entry point stay data. The live
session controls access and execution authority. The publisher's terms determine
reuse rights.

The publisher's garden remains the canonical home for its reviewed knowledge.
To write a derivative, create and review it in your own garden with a citation
to the upstream revision. If the two accounts disagree, keep both attributions
and review the disagreement. The project lock records which packages it can
select. The publisher's index is rebuildable, and each query produces its own
budgeted context pack.

## Choose a revision

You need a complete rendered public site and both pins from a trusted copy. Look
up the descriptor revision in `garden.json` and use the SHA-256 of the complete
`.mindgarden-site.json` file. These commands use shell variables for absolute
locations and the two exact values.

```sh
mindgarden garden-package inspect --directory "$package" \
  --revision "$revision" --manifest-sha256 "$manifest_sha256"

mindgarden garden-package select --project reading-project --lock "$lock" \
  --directory "$package" --revision "$revision" \
  --manifest-sha256 "$manifest_sha256"
```

The second command previews the result and prints `plan_sha256`. Re-run it with
`--apply --plan-digest "$reviewed_plan_digest"` after reviewing the preview.
Changes to the project lock, destination or supplied package invalidate the
review. Repeat selection of the same package to check that it is unchanged.
Use `garden-package list --project reading-project --lock "$lock"` to see the
current pins.

Give each project a separate absolute lock path in an owner-only directory
outside Git, canonical gardens and the supplied package. The lock uses the
`project-package-lock/v1` contract and stores references without local paths or
credentials. It is machine-local control state. The filesystem adapter writes
it with owner-only permissions on Linux or macOS and preserves prior lock bytes
in an owner-only sibling history directory before replacing them.

Choose a different exact edition with `select` to update or roll back. Keep
the package directories for any editions you want to use again. To detach one
publisher, preview `garden-package remove --project reading-project --lock
"$lock" --garden-id "$publisher_garden"` and apply its reviewed digest the same
way. Removing a package selection preserves the supplied site and its history.

## Read a bounded context pack

Use the existing [federation catalog and query](federation.md) inputs. The
catalog must identify the package as a rendered site with both exact pins.
The query request supplies the selected directories, query and byte/item limits.
It can point to a relocated copy if all bytes still verify.

```sh
mindgarden federation query --local-config "$bindings" --scope "$session" \
  --input "$query_request" --package-lock "$lock" --project reading-project
```

The publisher garden must already be registered in the local bindings and
authorized by the live session. Its current reviewed public metadata still
governs what the query can include. The query checks selection, authority and
the pinned manifest before opening rendered bodies, then verifies their
checksums. Context packs carry the exact package references alongside the
existing record citations and budget.

The local checkpoint supports public rendered sites with exact immutable pins.
Private or organization packages, publisher trust and license metadata,
dependency resolution, download registries and Studio installation need their
own contracts and proofs. The command never contacts a publisher or starts a
model service.
