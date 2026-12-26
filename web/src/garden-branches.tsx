import {
  ArrowLeft, ArrowRight, BookOpen, BriefcaseBusiness, FlaskConical,
  GitBranch, HeartPulse, House, Music2, Wallet,
} from "lucide-react";
import { useId } from "react";
import { referenceKey, type GardenOverview, type NoteSummary } from "./api";
import "./garden-branches.css";

export const UNCATEGORIZED_DOMAIN = "";

const domainThemes = new Map([
  ["business", { icon: BriefcaseBusiness, tone: "blue" }],
  ["career", { icon: BriefcaseBusiness, tone: "blue" }],
  ["creative-work", { icon: Music2, tone: "plum" }],
  ["finance", { icon: Wallet, tone: "gold" }],
  ["financial-records", { icon: Wallet, tone: "gold" }],
  ["health", { icon: HeartPulse, tone: "rose" }],
  ["home", { icon: House, tone: "green" }],
  ["household", { icon: House, tone: "green" }],
  ["research", { icon: FlaskConical, tone: "plum" }],
]);

export function domainLabel(domain: string) {
  const words = domain.replace(/[-_]+/g, " ").trim();
  return words ? words[0].toUpperCase() + words.slice(1) : "Uncategorized";
}

function noteDomains(note: NoteSummary) {
  const domains = [...new Set(note.domains.filter((key) => key.trim()))];
  return domains.length ? domains : [UNCATEGORIZED_DOMAIN];
}

export function notesInBranch(notes: readonly NoteSummary[], domain: string) {
  return notes.filter((note) => noteDomains(note).includes(domain));
}

function collectBranches(notes: readonly NoteSummary[]) {
  const branches = new Map<string, Map<string, NoteSummary>>();
  for (const note of notes) {
    for (const domain of noteDomains(note)) {
      const members = branches.get(domain) ?? new Map<string, NoteSummary>();
      members.set(referenceKey(note.reference), note);
      branches.set(domain, members);
    }
  }
  return [...branches].map(([domain, members]) => ({
    domain,
    label: domainLabel(domain),
    notes: [...members.values()],
  })).sort((left, right) => left.label.localeCompare(right.label));
}

function plural(count: number, noun: string) {
  return `${count} ${noun}${count === 1 ? "" : "s"}`;
}

function BranchSymbol({ domain }: { domain: string }) {
  const theme = domainThemes.get(domain.toLowerCase().replace(/[ _]+/g, "-"));
  const Icon = theme?.icon ?? GitBranch;
  return <span className={`garden-branch-symbol garden-branch-symbol--${theme?.tone ?? "green"}`}>
    <Icon size={20} strokeWidth={1.7} aria-hidden="true" />
  </span>;
}

export function GardenBranches({ garden, onOpenDomain, onOpenConnections }: {
  garden: GardenOverview;
  onOpenDomain: (domain: string) => void;
  onOpenConnections?: () => void;
}) {
  const heading = useId();
  const branches = collectBranches(garden.notes);
  return <section className="garden-branches" aria-labelledby={heading}>
    <header className="garden-branches-header">
      <h2 id={heading}>Branches</h2>
      {garden.capabilities.graph && onOpenConnections && <button
        className="studio-text-button garden-branches-map" type="button" onClick={onOpenConnections}>
        Open full map <ArrowRight size={15} aria-hidden="true" />
      </button>}
    </header>
    {branches.length ? <ul className="garden-branches-grid">
      {branches.map(({ domain, label, notes }, index) => <li key={domain}>
        <button type="button" className="garden-branch-button" onClick={() => onOpenDomain(domain)}
          aria-label={label} aria-describedby={`${heading}-${index}`}>
          <BranchSymbol domain={domain} />
          <span className="garden-branch-copy">
            <strong>{label}</strong>
            <small id={`${heading}-${index}`}>{plural(notes.length, "note")}</small>
          </span>
          <ArrowRight className="garden-branch-arrow" size={17} strokeWidth={1.7} aria-hidden="true" />
        </button>
      </li>)}
    </ul> : <p className="garden-branch-empty">There are no visible notes to group into branches.</p>}
  </section>;
}

export function DomainView({ garden, domain, onBack, onOpenNote, onExplore, onViewMap }: {
  garden: GardenOverview;
  domain: string;
  onBack: () => void;
  onOpenNote: (reference: string) => void;
  onExplore?: (reference: string) => void;
  onViewMap?: () => void;
}) {
  const heading = useId();
  const notesHeading = useId();
  const branch = collectBranches(garden.notes).find((branch) => branch.domain === domain);
  const mappedNotes = new Set(garden.graph.nodes.map((note) => referenceKey(note.reference)));
  const hasMap = garden.capabilities.graph && branch?.notes.some((note) => mappedNotes.has(referenceKey(note.reference)));

  return <section className="garden-domain" aria-labelledby={heading}>
    <button type="button" className="studio-text-button garden-domain-back" onClick={onBack}>
      <ArrowLeft size={17} aria-hidden="true" /> Back to garden
    </button>
    {branch ? <>
      <header className="garden-domain-heading">
        <BranchSymbol domain={domain} />
        <div>
          <h1 id={heading}>{branch.label}</h1>
          <p>{plural(branch.notes.length, "visible note")}</p>
        </div>
        {hasMap && onViewMap && <button className="button garden-domain-map" type="button" onClick={onViewMap}>
          <GitBranch size={17} aria-hidden="true" /> View branch map
        </button>}
      </header>
      <section className="garden-branches garden-domain-notes" aria-labelledby={notesHeading}>
        <header className="garden-branches-header"><h2 id={notesHeading}>Notes in this branch</h2></header>
        <ul>
          {branch.notes.map((note, index) => {
            const reference = referenceKey(note.reference);
            const status = note.review.state === "approved" ? "Reviewed" : domainLabel(note.review.state);
            const description = `${notesHeading}-${index}`;
            return <li className="garden-domain-note" key={reference}>
              <button type="button" className="garden-domain-open-note" aria-label={note.title}
                aria-describedby={description} onClick={() => onOpenNote(reference)}>
                <span className="garden-domain-note-icon"><BookOpen size={18} strokeWidth={1.7} aria-hidden="true" /></span>
                <span className="garden-branch-copy">
                  <strong>{note.title}</strong>
                  <small id={description}>{status} · {plural(note.source_count, "citation")}</small>
                </span>
                <ArrowRight className="garden-branch-arrow" size={17} strokeWidth={1.7} aria-hidden="true" />
              </button>
              {garden.capabilities.graph && mappedNotes.has(reference) && onExplore && <button
                type="button" className="garden-domain-map-note" aria-label={`Find ${note.title} on map`}
                onClick={() => onExplore(reference)}>
                <GitBranch size={18} strokeWidth={1.7} aria-hidden="true" />
                <span>Find on map</span>
              </button>}
            </li>;
          })}
        </ul>
      </section>
      {garden.limited && <p className="garden-domain-budget">The active session limits how many notes this branch shows.</p>}
    </> : <header className="garden-domain-heading">
      <div>
        <h1 id={heading}>Branch unavailable</h1>
        <p>There are no visible notes in this branch.</p>
      </div>
    </header>}
  </section>;
}
