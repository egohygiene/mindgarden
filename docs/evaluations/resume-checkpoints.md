# Offline return-plan rehearsal

Try leaving one concrete next action when switching away from a fictional task.
This terminal prototype uses the existing scoped Garden view and exact evidence
tool. It explores the pause and return interaction on its own. [Research issue #208](https://github.com/egohygiene/mindgarden/issues/208) · [Reviewed garden brief](../garden-brief.md) · [Scoped research](../scoped-research.md)

## Try the pause and return flow

Run these commands from the checkout with Python 3.12 or 3.13. Use the fictional
inputs and action text below in an owner-only workspace outside Git.

```sh
pilot_workspace="$(cd "$(mktemp -d)" && pwd -P)/resume"
export PYTHONPATH=src
python -B -m experiments.resume_checkpoint.run setup --workspace "$pilot_workspace"
python -B -m experiments.resume_checkpoint.run pause --workspace "$pilot_workspace" --garden copy-proof
python -B -m experiments.resume_checkpoint.run pause --workspace "$pilot_workspace" \
  --garden copy-proof --next-action "Check the first caption on page five against the original."
python -B -m experiments.resume_checkpoint.run pause --workspace "$pilot_workspace" --garden table-proof --skip
python -B -m experiments.resume_checkpoint.run show --workspace "$pilot_workspace" --garden copy-proof
python -B -m experiments.resume_checkpoint.run open --workspace "$pilot_workspace" --garden copy-proof
python -B -m experiments.resume_checkpoint.run discard --workspace "$pilot_workspace" --garden copy-proof
```

`pause` gives an optional starting line. `--next-action` saves an edited line and
`--skip` leaves the checkpoint alone. `show` returns only the saved action and
status. Run `open` to reopen the same reviewed citation and inspect the exact
excerpt. These commands start separate processes, so the saved state survives a
restart. A repeated pause replaces the selected Garden's slot. Discarding it
removes the checkpoint file. [Prototype and fixtures](../../experiments/resume_checkpoint/)

## Authority and privacy

The checkpoint contains one action and fingerprints of the exact session ID
and reviewed note and citation. It expires one hour after the pause or at
session expiry, whichever comes first. The owner-only file lives beside the test sessions,
outside canonical Garden records. The prototype keeps no old checkpoint versions
or copied excerpts. It uses the selected offline, personal, nonexportable view
on every operation. [Reviewed memory boundary](../assistant-memory.md) · [Exact evidence](../v1-retrieval.md)

A fresh authorized view of revised evidence returns `needs-review` without
revealing the previous action or citation. An unavailable checkpoint, revoked
or expired session, stale session, another session ID, and unauthorized Garden
all return the same `unavailable` response. An expired action is suppressed on
read. Discarding under the original authorized session ID removes the checkpoint file.
An unrelated local file at that path is preserved. After the original grant can
no longer be renewed, the workspace owner can remove the private fixture folder.
The holder of the workspace and its filesystem permissions controls any copies.
Use only fictional action text while this research prototype is run through
command-line arguments.

## Reproduce the checks

```sh
PYTHONPATH=src python -B -m unittest -v experiments.resume_checkpoint.test_run
```

The six tests exercise offline reads with networking blocked, exact evidence
reopening, one-step skip, one slot per Garden, dismissal, independently scoped
projects and sessions, revised evidence, revocation, expiry, protected file
replacement and owner-only permissions.
The canonical Garden fingerprint stays unchanged during pauses and reads.

## Small matched-task trial

The [trial kit](resume-matched-task-kit.md) supplies both participant cards,
matched interruption exercises, an answer key, a private observation sheet
and an [offline comparison](resume-matched-task-kit.md#compare-the-rounds-locally).

Run the pilot only with volunteers. Pair the caption and label proofing tasks
from the fictional fixture. Give each the same structure and time limits. Have
participants verify items one through four, switch to an unrelated proofreading
exercise for a fixed interval, then return for item five. Use matched versions
of the second exercise in both conditions. Compare ordinary return through the
Garden with return via the editable checkpoint. Alternate which condition and
Garden come first. Apply the same announced time pressure to the paired returns
in one version of the trial. [Issue protocol](https://github.com/egohygiene/mindgarden/issues/208)

| Observe | Record |
| --- | --- |
| During the interruption | Optional 1–5 rating of how much attention stayed with the first task, plus number correct out of attempted on the second exercise. |
| On return | Seconds to the first correct action and counts of wrong turns or reconstructions. |
| Cost of pausing | Seconds to leave, skipped prompt, and an optional rating of whether it felt disruptive. |

Keep only paired numeric and skip observations, with no names, raw task notes,
account data, or saved action text. Report attempted, skipped, and completed
pairs, including cases with no apparent benefit or extra friction. Examine
attention during the second task separately from the speed of resumption.

Keep the prototype in research until the human comparison is run. If a trial
shows benefit that justifies the friction, try one optional next-action line
under the currently selected Studio Garden or reviewed brief. Verify the same
permission and expiry rules before doing so. The scripted privacy and restart
checks provide no evidence about attention or cognitive effects. [Related research](https://doi.org/10.1287/orsc.2017.1484)
