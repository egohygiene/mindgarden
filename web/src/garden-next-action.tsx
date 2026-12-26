import { ArrowUpRight, Flag, Plus } from "lucide-react";
import { type FormEvent, useEffect, useId, useRef, useState } from "react";
import {
  type ArtifactReference,
  type GardenOverview,
  referenceKey,
  sameReference,
} from "./api";
import "./garden-next-action.css";

export type GardenNextAction = { text: string; reference: ArtifactReference };

type ActionDraft = { text: string; reference?: ArtifactReference };

const maxActionLength = 180;

export function GardenNextActionCard({
  garden,
  action,
  onSave,
  onClear,
  onOpenNote,
}: {
  garden: GardenOverview;
  action: GardenNextAction | null;
  onSave: (next: GardenNextAction) => void;
  onClear: () => void;
  onOpenNote: (key: string) => void;
}) {
  const id = useId();
  const [draft, setDraft] = useState<ActionDraft | null>(null);
  const mainAction = useRef<HTMLButtonElement>(null);
  const restoreFocus = useRef(false);
  const savedNote = action && garden.notes.find((note) => sameReference(note.reference, action.reference));
  const draftReference = draft?.reference;
  const draftNote = draftReference && garden.notes.find((note) => sameReference(note.reference, draftReference));
  const text = draft && (!draft.reference || draftNote) ? draft.text : "";
  const trimmedAction = text.trim();
  const canSave = Boolean(draftNote && trimmedAction && trimmedAction.length <= maxActionLength && !/[\r\n\u2028\u2029]/u.test(trimmedAction));

  useEffect(() => {
    if (!draft && restoreFocus.current) {
      restoreFocus.current = false;
      mainAction.current?.focus();
    }
  }, [action, draft]);

  function finishEditing() {
    restoreFocus.current = true;
    setDraft(null);
  }

  function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!canSave || !draftNote) return;
    onSave({ text: trimmedAction, reference: draftNote.reference });
    finishEditing();
  }

  return (
    <section className="panel studio-next" aria-labelledby={`${id}-title`} aria-describedby={`${id}-privacy`}>
      <header className="studio-next__heading">
        <span className="studio-next__icon"><Flag size={19} strokeWidth={1.7} aria-hidden="true" /></span>
        <div>
          <h2 id={`${id}-title`}>Next action</h2>
          <p id={`${id}-privacy`}>This tab only</p>
        </div>
      </header>
      {!garden.notes.length ? (
        <p className="studio-next__help">A reviewed note gives your next action a place to start.</p>
      ) : draft ? (
        <form className="studio-next__form" onSubmit={save}>
          <label htmlFor={`${id}-action`}>Action</label>
          <input
            autoFocus
            id={`${id}-action`}
            type="text"
            value={text}
            maxLength={maxActionLength}
            placeholder="What’s one thing to do next?"
            required
            onChange={(event) => setDraft({ text: event.currentTarget.value, reference: draftNote?.reference })}
          />
          <label htmlFor={`${id}-note`}>Related note</label>
          <select
            id={`${id}-note`}
            required
            value={draftNote ? referenceKey(draftNote.reference) : ""}
            onChange={(event) => {
              const value = event.currentTarget.value;
              const note = garden.notes.find((visible) => referenceKey(visible.reference) === value);
              setDraft({ text, reference: note?.reference });
            }}
          >
            <option value="">Choose a note</option>
            {garden.notes.map((note) => (
              <option key={referenceKey(note.reference)} value={referenceKey(note.reference)}>{note.title}</option>
            ))}
          </select>
          <div className="studio-next__controls">
            <button className="button studio-next__primary" type="submit" disabled={!canSave}>Save next action</button>
            <button className="studio-text-button" type="button" onClick={finishEditing}>Cancel</button>
          </div>
        </form>
      ) : action && savedNote ? (
        <div className="studio-next__saved">
          <p className="studio-next__action">{action.text}</p>
          <p className="studio-next__reference">{savedNote.title}</p>
          <div className="studio-next__controls">
            <button
              ref={mainAction}
              className="button studio-next__primary"
              type="button"
              onClick={() => onOpenNote(referenceKey(savedNote.reference))}
            >
              Resume note <ArrowUpRight size={16} aria-hidden="true" />
            </button>
            <button className="studio-text-button" type="button" onClick={() => setDraft(action)}>Edit next action</button>
            <button className="studio-text-button studio-next__clear" type="button" onClick={() => {
              restoreFocus.current = true;
              onClear();
            }}>Clear next action</button>
          </div>
        </div>
      ) : (
        <>
          <p className="studio-next__help">Leave yourself one thing to pick up later.</p>
          <button className="button studio-next__primary" ref={mainAction} type="button" onClick={() => setDraft({ text: "" })}>
            <Plus size={17} aria-hidden="true" /> Set next action
          </button>
        </>
      )}
    </section>
  );
}
