# The Studio workspace

Studio opens on the garden you’re authorized to see. Start with a branch,
follow a connection, or pick up a next action. The green field, gold accents,
and illustrated canopy carry the garden metaphor into the workspace. Branches
keep the same names in the overview, map, and note reader.

## Try it with Willow Garden

Build the frontend with Node 24 and launch the fictional workspace with
Python 3.12 or 3.13.

```bash
npm --prefix web ci
npm --prefix web run build
demo_workspace="$(mktemp -d)"
PYTHONPATH="$PWD/src" python3.12 -m mindgarden visit --interface studio \
  --demo --assistant fixture --workspace "$demo_workspace"
```

Open the full loopback link printed by the command.

1. Open **Financial records** under **Branches**. Select **View branch map**
   to see the visible notes and connections of that branch. Return to the
   branch, open a note, and inspect a citation for its exact evidence.
2. Return to **Overview** and select **Set next action**. Write a small action
   and choose a related note. **Resume note** reopens that revision
   when it’s still available. The action lives in the current tab and clears
   on reload or loss of session authority.
3. Under **Packets**, open **Context packs**, search for `consultation`, and
   inspect the selection and citations. The fictional assistant launch also
   makes the **Consultation booklet** review flow available.
4. Open **Sources** to see the fictional Drive capture and local source vault.
   **Start with one local file** leads to the reviewed local ingestion guide.

## Data and permissions

The workspace derives branches from the authorized notes in the garden
overview. Its branch map displays only projected nodes for those notes and
edges between them. A note can appear in more than one branch. Opening an
excerpt uses the existing server-side evidence checks and the exact note
revision. The in-memory next action is optional and stays outside garden
records, context packs, and assistant prompts.

Context packs and booklets continue to use their existing server capabilities
and review controls. The booklet appears when the active session offers it.
Run the [Studio guide’s private visit](mindgarden-studio.md#start-studio) with
explicit local bindings and a scope when ready to view an authorized garden.
The original source vault and the garden’s portable records keep their own
storage boundaries.

This workspace is a product checkpoint for the [Studio pilot](https://github.com/egohygiene/mindgarden/issues/161)
and the [knowledge-grounded cognitive support study](https://github.com/egohygiene/mindgarden/issues/208).
Evaluation of cognitive outcomes, owner-approved provider runs, and private
Drive capture remain separate acceptance work.
