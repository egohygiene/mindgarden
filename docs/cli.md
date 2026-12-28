# CLI and library contract

Mindgarden 0.x exposes one installable `mindgarden` command and a small public
Python library. Consumers pass their repository explicitly; the installed
package never becomes the owner of consumer `.garden/` knowledge.

## Installation

Install a reviewed local checkout:

```bash
python3 -m pip install "/path/to/mindgarden"
mindgarden --version
```

The package requires Python 3.12 or 3.13 and has no runtime Python
dependencies. PyPI trusted publication is reserved for the final release gate.

## Commands

The current inventory lists each terminal command after `mindgarden`. The
classifications describe the supported use of the commands in this checkout.
The released compatibility policy and any deprecation windows belong to the
[remaining product acceptance](40-42-47-closeout.md).

| Classification | Purpose | Command paths |
| --- | --- | --- |
| 0.x compatibility | Validate, migrate, ingest, read and verify from scripts | `validate`, `version`, `init`, `migrate`, `ingest`, `index`, `search`, `context`, `llms`, `verify` |
| 0.x compatibility | Deterministic public projection and optional Quartz preview | `publish project`, `publish verify`, `site build`, `site serve` |
| Local workflow | Read reviewed knowledge through the CLI and loopback browser | `brief`, `graph`, `backlinks`, `outbound`, `evidence`, `research`, `visit` |
| Local workflow | Curation, routing and disposable projections | `gardenize`, `route`, `compaction preview`, `compaction build`, `build-projections` |
| Local workflow | Review derived results and optional analytical handoffs | `asset inventory`, `asset review`, `packet`, `insights`, `learning`, `bookmarks`, `memory` |
| Local workflow | Explicit public or private discovery and bounded reads | `federation build`, `federation catalog`, `federation query`, `federation local-discover`, `federation local-query` |
| Local workflow | Inspect and pin explicitly supplied data-only public garden packages | `garden-package inspect`, `garden-package list`, `garden-package select`, `garden-package remove` |
| Administration | Explicit sessions, policy and local preflight | `scope`, `policy inspect`, `policy evaluate`, `pilot preflight` |
| Administration | Registered roots, views, and recoverable local controls | `registry init`, `registry register`, `registry unregister`, `registry set-view`, `registry remove-view`, `registry restore`, `registry apply` |
| Administration | Inspect registry state and its disposable cache | `registry list`, `registry inspect`, `registry doctor`, `registry capabilities`, `registry cache-inspect`, `registry cache-plan`, `registry cache-apply` |
| Private work | [Resume work with reviewed evidence](work-state.md) | `work-state show`, `work-state resume`, `work-state apply` |
| Administration | Immutable vault and portable recovery | `vault init`, `vault audit`, `vault capabilities`, `vault resolve`, `vault export`, `vault restore`, `vault relocate`, `vault migrate` |
| Optional integration | Documents, captures, ChatGPT plan consent and the SQLite projection | `document`, `capture authorize`, `capture drive`, `chatgpt connect`, `chatgpt status`, `chatgpt refresh`, `chatgpt disconnect`, `query-store` |
| Optional integration | Composed static projection, typed decision data and design tokens | `site compose`, `decisions`, `design` |
| Optional integration | [Manage the bundled onboarding skill in one workspace](agent-onboarding.md#install-the-bundled-skill-in-one-workspace) | `skill inspect`, `skill install`, `skill remove` |
| Experimental | Reviewable candidates from explicitly supplied producer output | `extraction` |

`mindgarden --version` is also available. The [0.x script shims](#0x-script-compatibility)
remain compatibility entry points. Internal Python handlers are implementation
details. Tests compare the command inventory to the parser and exercise
existing command outcomes and exit codes separately.

Content operations accept the long-form
`--repository-root "/path/to/consumer"` argument. Run any command with
`--help` for its complete long-form options.

Examples:

```bash
mindgarden init \
  --repository-root "/path/to/consumer" \
  --visibility "public"

mindgarden migrate \
  --repository-root "/path/to/consumer" \
  --plan

mindgarden index \
  --repository-root "/path/to/consumer" \
  --write

mindgarden search \
  --repository-root "/path/to/consumer" \
  --query "architecture decisions" \
  --limit 5

mindgarden context \
  --repository-root "/path/to/consumer" \
  --pack "example-agent-default" \
  --format "markdown"

mindgarden publish verify \
  --repository-root "/path/to/consumer"

mindgarden site serve \
  --repository-root "/path/to/consumer" \
  --port 8080
```

Ingestion remains a read-only plan unless `--write` is supplied. Public-garden
writes additionally require `--confirm-public`.

Initialization defaults to a complete read-only file plan. Migration requires
one explicit mode: `--plan`, `--apply`, or `--check`. Both apply paths require
the exact `--plan-digest` from the reviewed plan. See
[`initialization-migration.md`](initialization-migration.md) for the atomicity,
idempotency, rollback, and v0 → v1 evidence-preservation contract.

The [machine-local registry](local-registry.md) uses `--registry` at an absolute
private configuration location, outside Git and canonical garden/vault roots.
Lifecycle operations preview by default; save with `--output`, inspect the saved
plan, then `registry apply --plan ... --plan-digest ...`. Apply changes only
control state. `scope --registry-view` selects registered IDs while retaining
explicit session visibility, review, execution, expiration and budget grants.

`visit --demo --workspace <directory>` opens the fictional garden in a local
browser. `visit --local-config <bindings> --scope <session>` serves an explicit
v1 session. Both modes use IPv4 loopback and print the per-process browser
link. See [the visit guide](local-garden-visit.md) for bounds and scope.
Use `--interface studio` after building the optional
[React client](mindgarden-studio.md). For the optional offline walkthrough,
add `--assistant fixture` to `visit --interface studio --demo`. See the
[assistant pilot guide](studio-assistant-pilot.md) for the launch and review flow.
A private Studio visit can open an existing approved monthly request with
`--booklet-request <request.json> --booklet-timezone <IANA-timezone>`.
See [Open a reviewed private booklet](mindgarden-studio.md#open-a-reviewed-private-booklet).
Choose `--assistant providers` with the same demo Studio launch to add the
[Models pilot](studio-model-connections.md), including browser sign-in
from its **ChatGPT plan** card. Add
`--chatgpt-state-directory <private-directory>` to override the local
default at `~/.config/mindgarden/chatgpt`.

`chatgpt connect --state-directory <private-directory>` opens the browser
for optional ChatGPT plan consent. Use `chatgpt status`, `chatgpt refresh`,
or `chatgpt disconnect` with the same directory for the local session.
[ChatGPT consent setup](studio-chatgpt-consent.md)

`brief --local-config <bindings> --scope <session>` prints a bounded,
reviewed v1 garden map. Add `--check <saved-brief.md>` to check exact
freshness. See [the brief guide](garden-brief.md) for the corresponding
versioned assistant entry point and fictional rehearsal.

## Stable exit codes

| Code | Meaning |
| --- | --- |
| `0` | Command completed successfully. |
| `2` | Command usage or argument parsing failed. |
| `3` | A Mindgarden contract, validation, or structured-data error occurred. |
| `4` | A filesystem, encoding, or other I/O operation failed. |
| `5` | A required external adapter command failed. |

Diagnostics are written to standard error and begin with a stable Mindgarden
error category.

The additive [federation checkpoint](federation.md) uses explicit
`--local-config`, `--scope`, `--profile` and `--output-directory` inputs for
`federation build`. Its default is a read-only plan; `--apply` requires the exact
`--plan-digest`, and `--check` verifies the immutable output. `federation catalog`
accepts a machine-local `--input` request containing supplied public directories
and expected revisions. A partial catalog prints its structured result and exits
`3`; it never fetches remote gardens. Existing v0 commands remain unchanged.

[Project garden packages](garden-packages.md) use a private lock and an exact
reviewed digest for changes. `federation query --package-lock PATH --project ID`
requires each selected rendered package to match the project's pin as well as
the existing session authority.

## Python library

The top-level package exposes the supported 0.x library surface without
spawning the command line:

```python
from pathlib import Path

import mindgarden

repository = Path("/path/to/consumer")
note_count = mindgarden.validate_repository(repository)
index = mindgarden.build_index(repository)
```

Lower-level modules make the architectural boundary explicit:

- `mindgarden.domain.validation` owns contract parsing and validation;
- `mindgarden.application.agent` owns deterministic use cases;
- `mindgarden.application.lifecycle` owns review-gated initialization and
  migration;
- `mindgarden.adapters.publishing` and `mindgarden.adapters.quartz` own
  replaceable external projections;
- `mindgarden.interfaces.cli` owns command parsing, diagnostics, and exit codes.

## 0.x script compatibility

The extracted script paths remain thin shims during the 0.x transition:

```bash
python3 scripts/validate_garden.py \
  --repository-root "/path/to/consumer"

python3 scripts/garden_agent.py \
  --repository-root "/path/to/consumer" \
  verify

python3 scripts/publish_garden.py \
  --repository-root "/path/to/consumer" \
  verify
```

New consumers should use `mindgarden`. The compatibility shims contain no
independent implementation and will not become a second public API.

## General v1 validation

V1 `publish project`/`verify` and `site build`/`serve` accept explicit
`--local-config`, `--scope` and `--profile` inputs. Site operations preview by
default; `--apply` requires the exact `--plan-digest`, and `--check` verifies
existing immutable output. See [the v1 preview contract](v1-site.md). Legacy v0
commands retain their established behavior.

`mindgarden validate --repository-root "/path/to/workspace"` detects the selected
v0 or v1 manifest. `--format "json"` emits stable diagnostic codes, severity,
portable locations and remediation. `invalid` and `incomplete` both return the
contract exit code 3; missing cross-garden authorization is incomplete rather
than successful validation. Validation never discovers private overlays or
fetches remote schemas.

V1 checks the shipped schema vocabulary, unique identities, typed references,
immutable revisions, content/evidence/provenance hashes and supersession cycles.
Initialization and migration use the same general validator for their staged
trees. The published runtime remains dependency-free.

V1 source ingestion requires explicit local vault bindings and a reviewed plan
digest. The [archive compatibility checkpoint](conversation-archive-compatibility.md)
documents `--adapter conversation-archive --manifest-version 3.2.3`, the tested
versions/profiles, bounded validation, and compatibility gaps. See also the
[text adapter](source-adapters.md), [curation](curation-plans.md), and
[retrieval/context](v1-retrieval.md) command examples.

The [finite private-garden proof](private-garden-evidence.md) exercises the normal
CLI end to end. `mindgarden evidence` resolves exact reviewed citations; `vault
export`, `vault restore` and `vault relocate` use digest-bound plans. See
[source-vault.md](source-vault.md) for bounds, failure states and recovery.

## Private policy/storage sprint commands

- `policy inspect|evaluate`: proposed local decision contract and capabilities.
- `registry cache-inspect|cache-plan|cache-apply`: private reversible generated-cache recovery.
- `document --plan|--apply`: explicitly classified PDF through selected optional local tools.
- `asset inventory`: explicitly scoped, never-exportable raw-asset manifest.
- `asset review --plan|--apply`: authored human triage that retains originals.

See [the sprint](private-storage-sprint.md), [documents](document-ingestion.md),
[registry recovery](local-registry.md) and [mixed vault](mixed-source-vault.md) for
complete arguments and unavailable integrations. Existing commands/v0 stay supported.
