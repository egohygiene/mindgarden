# Fictional longitudinal profile and care questions

The #210 prototype follows a person's fictional coverage question and a
companion animal's fictional check-in question. Each concern starts with
authored observations, collects evidence through a scoped research session,
and yields a reviewed digest and follow-up questions. An explicit joint scope
supports a comparison while each profile retains its own owner and consent.
The example concerns administration and record keeping. Professional findings,
user reports, hypotheses, and authored synthesis remain distinct.
[Issue #210](https://github.com/egohygiene/mindgarden/issues/210)

## What the timeline represents

The existing Garden records own observations, claims, provenance, source
references, typed relationships, and review status. A small experiment-only
selection supplies temporal qualifiers for exact reviewed record revisions.
Build a local view as of a chosen date from the records an active session is
allowed to read.

| Input | Meaning in the view |
| --- | --- |
| Effective start and end | The period a statement describes in the fictional world. The day at the start is included and the end day is exclusive. Missing dates remain explicit. |
| Capture, retrieval, publication, and verification dates | When material was collected, obtained, published, or checked. A new capture can document an old effective date. Publication and retrieval are nullable and carry their own meanings. |
| Exact revision and evidence locator | The reviewed statement and source bytes behind the entry. A source revision can be reopened under a separate current evidence grant. |
| Reviewed supersession and freshness | A correction can supersede an accepted earlier record while both references remain available. Incompatible active findings remain unresolved. An old verification or unknown period leaves uncertainty visible. |

Keep earlier digests as represented editions. A refresh yields another reviewed
selection and preserves the earlier digest and its evidence. Resolving an
ambiguity depends on the record and its reviewed relationships. A newer capture
date alone supplies no basis for choosing one effective period over another.

## Research and sharing boundaries

Use a bounded read session for each concern. Model-free search, graph, and exact
evidence use existing application services. A separately authorized joint
session can compare the two concerns. An authored cross-domain hypothesis stays
pending until reviewed. Readers outside the relevant scope only see permitted
records and relationships. The fixture keeps attribution and uncertainty with
each reported fact and keeps the reviewed synthesis distinct from source text.

The consultation preview is a deliberately small set of questions for a
professional and administrative follow-ups for the owner. Choose its recipient
and the exact reviewed content deliberately. Export only the explicitly
reviewed, eligible fields. Keep combinations of protected records at their
effective sensitivity, and resolve original evidence through normal live
authorization. An owner preview can show what they intend to discuss. Changes
in content, revision, scope, or review need a fresh preview and approval.

The private preview shows the exact selected references and citations. Its
redacted Markdown and JSON files contain the selected question wording. The
independent public-safe test requires a public-only session and independently
approved public evidence. A personal or mixed selection retains its private
scope. An already copied artifact inherits the recipient and storage controls
of whoever received it.

This workflow models preparation for a professional conversation. For an urgent
concern, contact an appropriate professional or emergency service directly.
The fictional workflow uses no decision rules for diagnosis, treatment, or
urgency.

## Run the rehearsal

From a source checkout, pick a fresh workspace outside the repository. The
demo builds the fictional Garden and vault, retains the earlier edition, then
creates the reviewed correction and conflicting companion observation. It uses
the existing local research CLI and exercises approval of one specified
fictional question.

```sh
fixture_workspace="$(mktemp -d)"
PYTHONPATH=src python -B -m experiments.longitudinal_profile.demo \
  --workspace "$fixture_workspace/profile" --question-profile personal
```

Open `revised-edition/timeline.md`. At the March 10 viewing date, the former
coverage entry is superseded, the reviewed replacement is current, and the
two check-in instructions remain ambiguous. Compare `earlier-edition` with
`revised-edition` to inspect the pinned timeline and scoped research digest.
`question-review/private-preview.json` keeps the evidence on the owner's side.
`selected-questions/questions.md` and `questions.json` contain only the
selected question. Choose `--question-profile companion` in another fresh
workspace to rehearse the other owner's packet. The source reopen uses the
selected question's exact reviewed citation and a permitted local evidence
read.

```sh
PYTHONPATH=src python -B -m unittest --verbose \
  experiments.longitudinal_profile.test_timeline \
  experiments.longitudinal_profile.test_research \
  experiments.longitudinal_profile.test_packet \
  experiments.longitudinal_profile.test_demo
```

## Acceptance and owner handoff

| Item | Local prototype | Later decision or integration |
| --- | --- | --- |
| Profile, concerns, and contrast | Two fictional concerns with exact source-backed readings and a conflicting finding | Any live capture needs its own explicit, bounded source and consent selection |
| Refresh and history | Exact revision pins, temporal qualifiers, reviewed correction, and retained prior digest | Decide which temporal and refinement fields should become canonical through #42 and #37 after reviewing the fixture |
| Relationships and sessions | Current scopes govern independent and joint reads. A cross-domain hypothesis has an explicit review boundary | #205 owns actual private relationship discovery after approved store setup and population |
| Question selection and export | User-selected questions with explicit review and an appropriately scoped, redacted output | Real recipient authority, lower-sensitivity disclosure, and cross-owner consent require their policy evidence |
| Follow-up | Start with an explicitly selected read-only dated view using the existing Garden services | Select a narrow Studio or provider path after review and use the existing application and scope contracts |

See [#213](https://github.com/egohygiene/mindgarden/issues/213) for owner-dependent
work and [#205](https://github.com/egohygiene/mindgarden/issues/205) for the live
private-store prerequisite.
