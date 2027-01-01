# Skills-first onboarding checkpoint

[Issue #211](https://github.com/egohygiene/mindgarden/issues/211) evaluates a
thin assistant layer for an explicitly selected Garden. The first candidate
is a portable [workspace skill](../profiles/agent/mindgarden-onboarding/SKILL.md)
and one fictional rehearsal over the ordinary CLI. The skill ships as an
inert file in built Python distributions. The operator decides which
workspace, if any, receives a copy and which host may read it.

## Adopt, adapt and reuse

| Operator task | Existing surface and authority | Candidate choice |
| --- | --- | --- |
| Initialize | [Local pilot](private-pilot.md), `init`, `vault init`, `validate` | Adopt the existing owned paths and separate local bindings. Review a preview and authorize that exact digest. |
| Capture | [Source adapters](source-adapters.md), `ingest`, separate `capture drive` | Use one selected plain-text artifact with exact provenance. Keep Drive consent and any networked capture separately authorized. |
| Recall | [CLI and library](cli.md), `scope`, `search`, `context` | Reuse session limits, approved records and exact evidence. The skill carries procedure and does not carry a grant. |
| Research | [Codex profile](../profiles/agent/codex.md), [scoped research](scoped-research.md), `research` | Adapt the existing caller profile into a step-by-step onboarding skill. Bounded tool requests retain zero engine model calls. |
| Synthesize | [Curation plans](curation-plans.md), `gardenize` | Keep assistant prose as a proposal with citations and uncertainty. The operator reviews and authorizes the fresh digest separately. |
| Disconnect, export or recover | [Scoped retrieval](scoped-retrieval.md), [vault workflows](source-vault.md) | Revoke sessions with the existing local control. Use audited private export and restore plans for recovery. Skill removal leaves CLI and Studio available over the same records. |

#39 established the tools, contracts and agent profile split. The CLI and
same engine behind Studio remain the authority for these operations. A
skill provides instructions and relies on the host to invoke supported
commands within its own runtime boundaries. No MCP adapter is needed for
this local checkpoint.

## Run a fictional setup

From a reviewed repo checkout, use Python 3.12 or 3.13 on a supported
private POSIX filesystem. The script creates only a new or empty explicitly
named workspace outside Git. It runs authored synthetic reviews and applies
their exact digests to the fictional Garden.

```sh
umask 077
trial="$(mktemp -d /var/tmp/mindgarden-onboarding.XXXXXX)"
python3.12 -S scripts/agent_onboarding_demo.py \
  --workspace "$trial/workspace" --require-source
```

The output is a public-safe synthetic receipt. Inspect the staged
`workspace/.agents/skills/mindgarden-onboarding/SKILL.md`, the two reviewed
records and the research request in the disposable workspace. Compare the
output with the [committed receipt](evidence/agent-onboarding-proof.json).
The replay demonstrates capture idempotence, an empty approved recall before review,
exact evidence from bounded research, explicit review and digest-bound
application, conflict rejection, a no-op on refreshed replay, revocation,
and a verified vault audit. An unavailable Drive credential leaves its
optional preflight blocked while the manual path works. Python's network
and subprocess entry points are blocked during the rehearsal. This is a
test of the local engine and filesystem path with fictional data.

For installed-wheel verification, install an explicitly reviewed wheel in a
fresh virtual environment and run the same script with that environment's
Python, `-I`, and `--require-installed` in place of `-S` and
`--require-source`. The installed replay takes skill bytes from the wheel.

Use the CLI manually if the assistant host or model is unavailable. To try
Codex in a separately approved synthetic workspace, review the staged
skill, start the host from that workspace and select the skill explicitly.
When done, remove that workspace copy and revoke the test session. The
canonical workspace and originals can be retained or exported independently
through the existing [private recovery procedures](source-vault.md).

## Install the bundled skill in one workspace

From an existing project directory on Linux or macOS, inspect the bundled
skill and whether the workspace already contains it. Review the
[skill text](../profiles/agent/mindgarden-onboarding/SKILL.md) from the same
Mindgarden revision before supplying the reported `sha256`.

```sh
workspace="$(pwd -P)"
mindgarden skill inspect --workspace "$workspace"
mindgarden skill install --workspace "$workspace" --skill-sha256 "$reviewed_sha256"
mindgarden skill remove --workspace "$workspace" --skill-sha256 "$reviewed_sha256"
```

`reviewed_sha256` is the exact digest you approved after inspection. Run
`remove` when you are ready to roll back. Both operations can be repeated
with the same checksum. Installation creates only the workspace's
`.agents/skills/mindgarden-onboarding/SKILL.md` and any parent directories
it needs. Removal deletes the exact bundled file and leaves neighboring
files and directories in place. A `different` status preserves the existing
copy for manual review. To replace an earlier unchanged bundle, remove it
with its corresponding reviewed Mindgarden version before installing the
new version. This lifecycle leaves host permissions and Garden review
authority with their existing controls.

## Host and distribution gates

Codex discovers a workspace skill at `.agents/skills/<name>/SKILL.md`. From a
clean checkout on Linux with Bubblewrap and the trusted standalone Codex
binary, verify the workspace discovery and removal contract offline.

```sh
python3.12 -S scripts/check_codex_skill_host.py \
  --expected-version 0.159.0-alpha.3
```

The probe checks the binary version, starts a local App Server, and queries
`skills/list` with explicit workspace paths and `forceReload`. It copies the
bundled skill into one disposable workspace and verifies that only that
workspace sees the enabled skill at the expected repository path. After
removal, both workspace catalogs omit the skill. The Linux run observed
Codex CLI `0.159.0-alpha.3` and skill SHA-256
`fc7b190b2d56e1a642f7a35fe9c6b631d6b82a2ad89e39b696a82c48741c3ceb`.
The isolated process uses an empty home and a separate network namespace.
The report records zero model calls and lists no host paths or account data.
[Codex skills](https://developers.openai.com/codex/skills) ·
[App Server skill discovery](https://developers.openai.com/codex/app-server)

Qualify the chosen signed-in host separately for explicit skill invocation,
plan and account availability, runtime permissions, session revocation, and
removal from that host. Select a disposable fictional workspace and verify
approval and scope boundaries before authorizing any real content.

## Private plugin rehearsal

**Keep the workspace skill as the default.** On the tested Linux CLI, a
marketplace plugin appears in every tested workspace under that Codex
user. Use the plugin only when that wider instruction visibility is
intended. Neither installation route grants access to a Garden.

The [offline probe](../scripts/check_codex_plugin.py) composes a temporary
local marketplace and a portable two-file package from the current engine
version and the exact reviewed skill bytes. The root `plugin.json` uses
[Agent Plugins 1.0.0](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json).
The only other file is `skills/mindgarden-onboarding/SKILL.md`. There are
no hooks, MCP servers, credentials, Garden contents or bundled executables.
The existing CLI must already be available for the workflow.

Read the [skill](../profiles/agent/mindgarden-onboarding/SKILL.md) and
verify its digest. On Linux with Bubblewrap and the trusted standalone
binary, reproduce the [receipt](evidence/codex-plugin-proof.json) from
the checkout.

```sh
python3.12 -B -S scripts/check_codex_plugin.py \
  --expected-version 0.159.0-alpha.3 \
  --skill-sha256 fc7b190b2d56e1a642f7a35fe9c6b631d6b82a2ad89e39b696a82c48741c3ceb
```

For an installed wheel, use its interpreter with `-I` instead of `-S` and
add `--require-installed`. Run the separate fictional CLI walkthrough
above with that same interpreter. These two tests distinguish discovering
the plugin from executing the five workflows manually.

The probe uses fresh isolated processes, a shared disposable home and
no network access. It verifies absence, adds the local marketplace,
installs an exact version, compares the cached files byte for byte, and
checks the namespaced skill in two independent workspace catalogs. It
sets the disposable plugin configuration to disabled and re-enabled,
checking fresh catalogs after each change. Finally it removes the plugin,
checks cache removal and absence, and unregisters the marketplace.
A blocked check exits with code 3. There is no fallback to the operator's
home. The probe never starts a model turn.

## Host and distribution decision

The [packaging guide](https://developers.openai.com/plugins/build/plugins),
[host guide](https://learn.chatgpt.com/docs/plugins) and
[submission guide](https://developers.openai.com/plugins/deploy/submission)
were checked on 2027-01-01. They distinguish local marketplaces from public
directory review. The local experiment supports private testing only.
Keep the following checks on [#213](https://github.com/egohygiene/mindgarden/issues/213).

1. Select the signed-in host, version, account tier and workspace policy
   before a voluntary fictional trial. Verify that local commands are
   available. A plugin in one host need not exist on another. The manual
   core has no paid service prerequisite. AI use depends on host access,
   plan and limits. Connected apps require their own supported permissions.
2. In a new session, explicitly invoke the skill, decline a proposed write
   and check that the Garden stays unchanged. Review one fresh plan, approve
   only that digest and verify the result. Revoke the Garden session and
   confirm denial. Test an unavailable provider without granting new access.
3. Disable and uninstall, restart, and verify absence in both workspaces.
   Independently revoke any external connection used during the trial.
   Verify ordinary CLI access with a fresh authorized session. Reinstall
   only a previously reviewed bundle to roll back.
4. Before private redistribution, review the exact source commit, matching
   package version, skill and manifest digests, scope disclosure and host
   evidence. Reissue a changed package under a new version. A public upload
   would separately require a verified publishing identity, authorized
   project role, listing, automated checks, review and a publication
   decision. The submission guide currently excludes adding an MCP server
   later to a published skills-only plugin. Revisit that choice before any
   public submission. No upload, listing or publication is part of this test.
