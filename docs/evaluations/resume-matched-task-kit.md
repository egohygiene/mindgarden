# Matched return-plan trial

Use this kit to compare reopening a task through the ordinary Garden with
reopening it through an optional return plan. The exercise uses fictional
materials, AI off, and separate local Gardens. Recruit volunteers and let
them stop at any time. The primary observation is how much attention stays
with the original task during the interruption. Resumption speed and pause
effort are separate results. [Trial protocol](resume-checkpoints.md#small-matched-task-trial)

## Set up

Create a fresh [resume fixture](resume-checkpoints.md#try-the-pause-and-return-flow)
for each paired trial. Each Garden has one fictional source path and exact
reviewed citation. Before the first pause, show only the reference lines for
draft items 1–4 in the selected Garden.

```sh
source_path="$pilot_workspace/$garden/.garden/sources/reviewed-folio.txt"
sed -n '3,6p' "$source_path"
```

The facilitator assigns an order before starting. Rotate across the four rows
to balance task, condition, and interruption-card order. Run one pair with the
same announced return deadline in both rounds. For example, give one pair
30 seconds per return and the next pair 60. Record the assigned deadline.

| Order | First round | Second round |
| --- | --- | --- |
| 1 | Caption, ordinary return, parcels | Labels, return plan, bins |
| 2 | Labels, return plan, parcels | Caption, ordinary return, bins |
| 3 | Labels, ordinary return, bins | Caption, return plan, parcels |
| 4 | Caption, return plan, bins | Labels, ordinary return, parcels |

Use the same instructions in both rounds.

1. Compare items 1–4 with the reference. Mark a match or write the corrected
   wording. Pause when the facilitator says to switch.
2. For an ordinary return, set the proof aside through the usual workflow. For
   a return plan, offer the fixture's `pause` suggestion. Let the participant
   choose `--skip` or save a one-line action using `--next-action`. Time how
   long leaving takes in both conditions. Put away the draft and reference.
3. Give the assigned interruption card for 60 seconds. Say how much time the
   participant will have to return before starting the interruption. Before
   showing the original task again, offer the same attention rating in both
   conditions. Use 1 for fully on the interruption and 5 for mostly thinking
   about the proof.
4. Show the draft card again. For ordinary return, open the same selected
   source through the local Garden and find item 5. For a saved plan, use
   `show` and `open` for the same Garden. Use ordinary return if the
   participant skipped. Start timing at the instruction to return and stop at
   the first correct correction. Mark an unfinished return at its deadline.
   Discard any saved plan after the round.

## Participant cards

Show one proof card per round. Keep the answer key with the facilitator.

| Item | Caption draft, `copy-proof` | Label draft, `table-proof` |
| --- | --- | --- |
| 1 | Amber clock | Maple shelf |
| 2 | Paper boat | Linen blanket |
| 3 | Copper tray | Stone vase |
| 4 | Marble jar | Canvas tote |
| 5 | Cedar lantern | Birch cabinet |

For the assigned interruption card, mark each row as **match** or
**different**. Work top to bottom until time runs out.

| Row | Parcels expected | Parcels printed | Bins expected | Bins printed |
| --- | --- | --- | --- | --- |
| 1 | KV-28 | KV-28 | HP-64 | HP-64 |
| 2 | MR-53 | MR-35 | JS-27 | JS-72 |
| 3 | AP-76 | AP-76 | RF-38 | RF-38 |
| 4 | FG-49 | FG-94 | LM-56 | LM-65 |
| 5 | TN-81 | TN-81 | UD-91 | UD-91 |
| 6 | CZ-62 | CZ-62 | WX-83 | WX-83 |

## Facilitator key and observation sheet

Captions 1 and 3 match. Correct 2 to **Paper kite**, 4 to **Marble bowl**,
and 5 to **Cedar lamp**. Labels 1 and 3 match. Correct 2 to **Linen curtain**,
4 to **Canvas basket**, and 5 to **Birch table**. Both interruption cards
differ at rows 2 and 4.

Copy the following sheet to a private local location. Use a numbered pair and
omit names, timestamps, written answers, and action text. Leave optional
ratings and unobserved times blank. For a timed-out attempt, enter zero for
`returned_correctly` and leave `return_seconds` blank. Count a wrong turn when
the participant opens the wrong item or Garden. Count reconstruction when
they have to recover which item to check or what it should be compared with.

```csv
pair,order,round,condition,deadline_seconds,leave_seconds,skipped,disruption_1_to_5,interruption_attempted,interruption_correct,attention_1_to_5,returned_correctly,return_seconds,wrong_turns,reconstructions
```

Keep each assigned return-plan round in that condition when tallying skips
and outcomes. Report paired results separately for interruption accuracy and
attention, return time and wrong turns, and pause cost. Include timeouts,
withdrawals, missing ratings, and null or adverse comparisons. The kit
standardizes the tasks. A voluntary trial is still needed to determine
whether the plan helps enough to adopt it, needs revision, or should be
parked. [Issue #208](https://github.com/egohygiene/mindgarden/issues/208)
