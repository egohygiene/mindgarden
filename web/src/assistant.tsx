import {
  ArrowRight, ArrowUpRight, BookOpen, BookOpenCheck, Check, ChevronDown, CircleDot, Download, FileText,
  Fingerprint, ListChecks, LockKeyhole, MessageSquare, ScrollText, ShieldCheck, Sparkles, Square, Wallet,
} from "lucide-react";
import { useEffect, useId, useRef, useState } from "react";

import { GardenApiError, QUERY_MAX_LENGTH, referenceKey, sameCitation, sameReference } from "./api";
import type {
  AssistantCitation, AssistantInput, AssistantLens, AssistantPreview, BookletFormat, BookletSelection,
  BookletPreview, GardenClient, GardenOverview, SourceCitation,
} from "./api";
import { EvidenceExcerpt } from "./features";
import "./assistant.css";

type ReadNote = (ref: string, cited?: AssistantCitation) => void;

const initialChat: AssistantInput = { lens: "garden", question: "", focus: null };
const bookletSelection: BookletSelection = {
  month: "2026-01", timezone: "UTC", accounts: ["account-a", "account-b", "missing-account"],
};

export function useOperation<Kind extends string>() {
  const current = useRef<{ controller: AbortController; kind: Kind } | null>(null);
  const [busy, setBusy] = useState<Kind | null>(null);

  useEffect(() => () => current.current?.controller.abort(), []);

  function start(kind: Kind) {
    if (current.current) return null;
    const controller = new AbortController();
    current.current = { controller, kind };
    setBusy(kind);
    return controller;
  }

  function finish(controller: AbortController) {
    if (controller !== current.current?.controller) return;
    current.current = null;
    setBusy(null);
  }

  function stop() {
    const action = current.current;
    if (!action) return null;
    current.current = null;
    action.controller.abort();
    setBusy(null);
    return action.kind;
  }

  return { busy, start, finish, stop };
}

function errorText(error: unknown) {
  return error instanceof GardenApiError ? error.message : "The local request couldn't be completed. Try again.";
}

function sessionDenied(error: unknown) {
  return error instanceof GardenApiError && (error.status === 403 || [
    "WEB_ACCESS", "SESSION_EXPIRED", "SESSION_REVOKED", "SESSION_STALE", "SESSION_CONFIGURATION",
    "SESSION_REVISION", "QUERY_INTEGRITY", "PROJECTION_DENIED",
  ].includes(error.code));
}

function requestInput(input: AssistantInput): AssistantInput {
  return { ...input, question: input.question.replace(/[\r\n\t]+/g, " ").trim() };
}

interface Answer {
  question: string;
  lens: AssistantLens;
  text: string;
  citations: AssistantCitation[];
  records: AssistantPreview["records"];
}

export function useStudioChat(client: GardenClient) {
  const operation = useOperation<"preview" | "response">();
  const [input, setInput] = useState(initialChat);
  const [preview, setPreview] = useState<AssistantPreview | null>(null);
  const [answer, setAnswer] = useState<Answer | null>(null);
  const [error, setError] = useState<{ message: string; providerUnavailable: boolean } | null>(null);
  const [canceled, setCanceled] = useState(false);

  function prepare(next: AssistantInput) {
    setInput(next);
    setPreview(null);
    setAnswer(null);
    setError(null);
    setCanceled(false);
  }

  function selectNote(reference: string) {
    prepare({ ...input, focus: reference, lens: "garden" });
  }

  function cancel(showStatus = true) {
    if (operation.stop() === "response") {
      setAnswer(null);
      setCanceled(showStatus);
    }
  }

  function clear() {
    cancel(false);
    prepare(initialChat);
  }

  function reportProblem(problem: unknown) {
    setError({
      message: errorText(problem),
      providerUnavailable: problem instanceof GardenApiError && problem.code === "ASSISTANT_UNAVAILABLE",
    });
  }

  async function getPreview() {
    const controller = operation.start("preview");
    if (!controller) return;
    const request = requestInput(input);
    setPreview(null);
    setError(null);
    setCanceled(false);
    try {
      const next = await client.assistantPreview(request, controller.signal);
      controller.signal.throwIfAborted();
      if (next.lens !== request.lens || next.focus !== request.focus) {
        throw new GardenApiError("INVALID_RESPONSE", 200);
      }
      setPreview(next);
    } catch (problem) {
      if (controller.signal.aborted) return;
      if (sessionDenied(problem)) clear();
      reportProblem(problem);
    } finally {
      operation.finish(controller);
    }
  }

  async function run() {
    if (!preview) return;
    const controller = operation.start("response");
    if (!controller) return;
    const request = requestInput(input);
    const reviewed = preview;
    setError(null);
    setCanceled(false);
    setAnswer({ question: request.question, lens: request.lens, text: "", citations: [], records: reviewed.records });
    try {
      await client.assistantRun(request, reviewed.preview_sha256, (delta) => {
        controller.signal.throwIfAborted();
        if (delta.type === "text") {
          setAnswer((current) => current && { ...current, text: current.text + delta.text });
          return;
        }
        const record = reviewed.records.find((entry) => sameReference(entry.reference, delta.reference));
        if (!record || !record.sources.some((citation) => sameCitation(citation, delta.citation))) {
          throw new GardenApiError("INVALID_RESPONSE", 200);
        }
        setAnswer((current) => {
          if (!current || current.citations.some((citation) => referenceKey(citation.reference) === referenceKey(delta.reference)
            && sameCitation(citation.citation, delta.citation))) return current;
          return { ...current, citations: [...current.citations, delta] };
        });
      }, controller.signal);
    } catch (problem) {
      if (controller.signal.aborted) return;
      setAnswer(null);
      if (sessionDenied(problem)) clear();
      if (problem instanceof GardenApiError && problem.code === "ASSISTANT_APPROVAL") setPreview(null);
      reportProblem(problem);
    } finally {
      operation.finish(controller);
    }
  }

  return { input, preview, answer, error, canceled, busy: operation.busy, prepare, selectNote, getPreview, run, cancel, clear };
}

function saveArtifact(blob: Blob, filename: string) {
  const href = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = href;
  link.download = filename;
  link.click();
  window.setTimeout(() => URL.revokeObjectURL(href), 1000);
}

export function useStudioBooklet(client: GardenClient) {
  const operation = useOperation<"preview" | "correction" | "source" | "reload" | BookletFormat>();
  const [confirmed, setConfirmed] = useState<string | null>(null);
  const [preview, setPreview] = useState<BookletPreview | null>(null);
  const [approved, setApproved] = useState(false);
  const [error, setError] = useState("");
  const [requestStale, setRequestStale] = useState(false);
  const [downloaded, setDownloaded] = useState("");
  const [openedSource, setOpenedSource] = useState<{ citation: number; text?: string } | null>(null);

  function cancel() {
    operation.stop();
    setOpenedSource(null);
  }

  function reset() {
    setOpenedSource(null);
    setPreview(null);
    setApproved(false);
    setConfirmed(null);
    setRequestStale(false);
    setError("");
    setDownloaded("");
  }

  function clear() {
    operation.stop();
    reset();
  }

  function reportProblem(problem: unknown) {
    const code = problem instanceof GardenApiError ? problem.code : null;
    if (sessionDenied(problem) || code === "BOOKLET_REVIEW" || code === "BOOKLET_STALE") clear();
    if (code === "BOOKLET_STALE") setRequestStale(true);
    setError(errorText(problem));
  }

  async function getPreview(selection: BookletSelection) {
    if (confirmed !== (selection.selection_sha256 ?? "") || requestStale) return;
    const controller = operation.start("preview");
    if (!controller) return;
    setPreview(null);
    setOpenedSource(null);
    setApproved(false);
    setError("");
    setDownloaded("");
    try {
      const next = await client.bookletPreview(selection, controller.signal);
      controller.signal.throwIfAborted();
      setPreview(next);
    } catch (problem) {
      if (controller.signal.aborted) return;
      reportProblem(problem);
    } finally {
      operation.finish(controller);
    }
  }

  async function reloadRequest() {
    const controller = operation.start("reload");
    if (!controller) return null;
    reset();
    try {
      const next = await client.reloadBooklet(controller.signal);
      controller.signal.throwIfAborted();
      return next;
    } catch (problem) {
      if (controller.signal.aborted) return null;
      setRequestStale(true);
      const unavailable = problem instanceof GardenApiError && problem.code === "WEB_UNAVAILABLE";
      setError(unavailable
        ? "Check that the selected local file holds a reviewed request and that this session grants its sources."
        : errorText(problem));
      return null;
    } finally {
      operation.finish(controller);
    }
  }

  async function openCorrection() {
    if (!preview || !approved || preview.edition !== "original") return;
    const controller = operation.start("correction");
    if (!controller) return;
    setApproved(false);
    setOpenedSource(null);
    setError("");
    setDownloaded("");
    try {
      const next = await client.bookletCorrection(preview, controller.signal);
      controller.signal.throwIfAborted();
      setPreview(next);
    } catch (problem) {
      if (controller.signal.aborted) return;
      reportProblem(problem);
    } finally {
      operation.finish(controller);
    }
  }

  function closeSource() {
    if (operation.busy === "source") operation.stop();
    setOpenedSource(null);
  }

  async function toggleSource(citation: number) {
    if (!preview?.selection_sha256 || requestStale) return;
    if (openedSource?.citation === citation) {
      closeSource();
      return;
    }
    const controller = operation.start("source");
    if (!controller) return;
    setOpenedSource({ citation });
    setError("");
    try {
      const excerpt = await client.bookletSource(preview, citation, controller.signal);
      controller.signal.throwIfAborted();
      setOpenedSource({ citation, text: excerpt.text });
    } catch (problem) {
      if (controller.signal.aborted) return;
      setOpenedSource(null);
      reportProblem(problem);
    } finally {
      operation.finish(controller);
    }
  }

  async function download(format: BookletFormat) {
    if (!preview || !approved) return;
    const controller = operation.start(format);
    if (!controller) return;
    setError("");
    setDownloaded("");
    try {
      const artifact = await client.bookletArtifact(preview, format, controller.signal);
      controller.signal.throwIfAborted();
      const edition = preview.fictional
        ? (preview.edition === "corrected" ? "-corrected" : "")
        : `-${preview.plan_sha256.slice(0, 16)}`;
      saveArtifact(artifact, `mindgarden-booklet-${preview.month}${edition}${format === "pdf" ? ".pdf" : "-evidence.json"}`);
      setDownloaded(format === "pdf" ? "PDF download started." : "Evidence download started.");
    } catch (problem) {
      if (controller.signal.aborted) return;
      reportProblem(problem);
    } finally {
      operation.finish(controller);
    }
  }

  return { preview, approved, setApproved, confirmed, setConfirmed, error, downloaded, requestStale,
    busy: operation.busy, openedSource, toggleSource, closeSource, getPreview, reloadRequest, openCorrection, download, cancel, clear };
}

function countLabel(count: number, item: string) {
  return `${count} ${item}${count === 1 ? "" : "s"}`;
}

function FormatLabel({ value }: { value: string }) {
  return <>{value.charAt(0).toUpperCase() + value.slice(1).replace(/[-_]/g, " ")}</>;
}

function PageHeading({ title, description, fictional = true }: { title: string; description: string; fictional?: boolean }) {
  return <header className="studio-page-heading pilot-heading">
    <div><h1>{title}</h1><p>{description}</p></div>
    <p className="pilot-badge"><CircleDot size={13} aria-hidden="true" /> {fictional ? "Fictional local pilot" : "Private local session"}</p>
  </header>;
}

function SourceDetails({ source }: { source: SourceCitation }) {
  return <div className="pilot-source">
    <code>{referenceKey(source.source)}</code>
    <p>{source.locator}{source.source.revision && <> · <code>{source.source.revision}</code></>}</p>
    <code title="Source content SHA-256">{source.content_sha256}</code>
  </div>;
}

function SourceList({ sources, numbered = false, inspection }: {
  sources: SourceCitation[];
  numbered?: boolean;
  inspection?: Pick<ReturnType<typeof useStudioBooklet>, "busy" | "openedSource" | "toggleSource">;
}) {
  const excerptsId = useId();
  return <ul className="pilot-source-list">
    {sources.map((source, index) => {
      const citation = `E${String(index + 1).padStart(2, "0")}`;
      const opened = inspection?.openedSource?.citation === index ? inspection.openedSource : null;
      const excerptId = `${excerptsId}-${citation}`;
      return <li key={`${referenceKey(source.source)}:${source.locator}:${index}`}>
        {numbered && <code className="pilot-evidence-id">[{citation}]</code>}
        <SourceDetails source={source} />
        {inspection && <>
          <button type="button" className="fv-disclosure-button" aria-controls={excerptId} aria-expanded={!!opened}
            disabled={inspection.busy !== null && !(opened && inspection.busy === "source")}
            onClick={() => void inspection.toggleSource(index)}>
            {opened ? "Hide" : "Open"} source excerpt {citation} <ChevronDown aria-hidden="true" size={16} />
          </button>
          <div id={excerptId} hidden={!opened}>
            {opened && (opened.text === undefined
              ? <p role="status">Verifying the exact excerpt…</p>
              : <EvidenceExcerpt text={opened.text} />)}
          </div>
        </>}
      </li>;
    })}
  </ul>;
}

function ContextPreview({ preview, busy, announce }: {
  preview: AssistantPreview;
  busy: boolean;
  announce: string;
}) {
  return <section className="panel pilot-panel pilot-context" aria-label="Context preview" aria-busy={busy}>
    <div className="pilot-section-heading">
      <div className="pilot-icon"><ShieldCheck size={21} aria-hidden="true" /></div>
      <div><h2>Context preview</h2><p>
        {countLabel(preview.records.length, "reviewed note")} · {preview.context_bytes.toLocaleString()} bytes · <FormatLabel value={preview.scope.visibility} />
      </p></div>
    </div>
    <p className="pilot-sr-only" role="status">{announce}</p>
    {preview.records.length > 0 ? <ul className="pilot-preview-records">
      {preview.records.map((record) => <li key={referenceKey(record.reference)}>
        <details>
          <summary><strong>{record.title}</strong><small>{countLabel(record.sources.length, "citation")}</small><ChevronDown size={15} aria-hidden="true" /></summary>
          <p className="pilot-record-text">{record.content}</p>
          {[...record.uncertainty, ...record.caveats].map((item, index) => <p className="pilot-caveat" key={`${index}:${item}`}>{item}</p>)}
          {!!record.sources.length && <SourceList sources={record.sources} />}
        </details>
      </li>)}
    </ul> : <p className="pilot-muted">No reviewed evidence matched. The response will report that gap.</p>}
  </section>;
}

function ChatAnswer({ answer, running, canReadEvidence, onOpenNote, onOpenBooklet }: {
  answer: Answer;
  running: boolean;
  canReadEvidence: boolean;
  onOpenNote: ReadNote;
  onOpenBooklet?: () => void;
}) {
  return <section className="panel pilot-panel pilot-answer" aria-label="Assistant response" aria-busy={running}>
    <div className="pilot-section-heading">
      <div className="pilot-icon"><Sparkles size={21} aria-hidden="true" /></div>
      <div><h2>Assistant response</h2><p>Fictional local provider</p></div>
    </div>
    <p className="pilot-answer-question">{answer.question}</p>
    <div className="pilot-answer-body">{answer.text || "Preparing a response…"}</div>
    {!!answer.citations.length && <details className="pilot-details" open>
      <summary><Fingerprint size={16} aria-hidden="true" /> {countLabel(answer.citations.length, "source citation")} <ChevronDown size={15} aria-hidden="true" /></summary>
      <ul className="pilot-source-list">
        {answer.citations.map((event) => {
          const key = referenceKey(event.reference);
          const note = answer.records.find((record) => referenceKey(record.reference) === key);
          return <li key={`${key}:${event.citation.locator}:${event.citation.content_sha256}`}>
            <div className="pilot-citation-head">
              <strong>{note?.title || key}</strong>
              <button className="studio-text-button" type="button" disabled={running}
                onClick={() => onOpenNote(key, canReadEvidence ? event : undefined)}>
                {canReadEvidence ? "Open cited source" : "Open cited note"} <ArrowUpRight size={14} aria-hidden="true" />
              </button>
            </div>
            <SourceDetails source={event.citation} />
          </li>;
        })}
      </ul>
    </details>}
    {answer.lens === "finance" && !running && (answer.citations.length > 0 || /\bbooklet\b/i.test(answer.question)) && onOpenBooklet && (
      <button className="button pilot-booklet-link" type="button" onClick={onOpenBooklet}>
        <ScrollText size={17} aria-hidden="true" /> Open consultation booklet <ArrowRight size={16} aria-hidden="true" />
      </button>
    )}
  </section>;
}

export function ChatView({ garden, chat, onOpenNote, onOpenBooklet, onOpenContextPacks }: {
  garden: GardenOverview;
  chat: ReturnType<typeof useStudioChat>;
  onOpenNote: ReadNote;
  onOpenBooklet?: () => void;
  onOpenContextPacks?: () => void;
}) {
  const questionId = useId();
  const lensId = useId();
  const scopeId = useId();
  const selected = chat.input.focus;
  const notes = garden.notes.filter((note) => chat.input.lens === "garden"
    || note.domains.includes("financial-records") || note.topics.includes("spending"));
  const unavailableFocus = selected && !notes.some((note) => referenceKey(note.reference) === selected);
  const working = chat.busy !== null;
  const running = chat.busy === "response";
  return <>
    <PageHeading title="Chat" description="Ask about a note or the permitted garden. Preview the exact context before running the fictional assistant." />
    <div className="pilot-grid">
      <div className="pilot-stack">
        <section className="panel pilot-panel" aria-label="Compose a question">
          <div className="pilot-section-heading">
            <div className="pilot-icon"><MessageSquare size={21} aria-hidden="true" /></div>
            <div><h2>Ask the garden</h2><p>Fictional local provider · Codex disconnected</p></div>
          </div>
          <form className="pilot-form" onSubmit={(event) => {
            event.preventDefault();
            if (!working && chat.input.question.trim() && !unavailableFocus) void chat.getPreview();
          }}>
            <div className="pilot-form-scope">
              <div className="pilot-field">
                <label htmlFor={lensId}>Lens</label>
                <select id={lensId} value={chat.input.lens} disabled={working} onChange={(event) => {
                  const lens = event.currentTarget.value as AssistantLens;
                  chat.prepare({ ...chat.input, lens });
                }}>
                  <option value="garden">Garden</option>
                  <option value="finance">Finance</option>
                </select>
              </div>
              <div className="pilot-field">
                <label htmlFor={scopeId}>Scope</label>
                <select id={scopeId} value={selected || ""} disabled={working} onChange={(event) =>
                  chat.prepare({ ...chat.input, focus: event.currentTarget.value || null })}>
                  <option value="">Entire permitted garden</option>
                  {unavailableFocus && <option value={selected} disabled>Selected note unavailable in this lens</option>}
                  {notes.map((note) => <option value={referenceKey(note.reference)} key={referenceKey(note.reference)}>{note.title}</option>)}
                </select>
              </div>
            </div>
            {unavailableFocus && <p className="pilot-muted">Choose a visible note for this lens or explicitly select the entire permitted garden.</p>}
            <div className="pilot-field">
              <label htmlFor={questionId}>Question</label>
              <textarea id={questionId} value={chat.input.question} disabled={working}
                placeholder="What do my reviewed notes say about spending?" rows={3} maxLength={QUERY_MAX_LENGTH}
                autoComplete="off" spellCheck={false} required onChange={(event) =>
                  chat.prepare({ ...chat.input, question: event.currentTarget.value })} />
            </div>
            <div className="pilot-buttons">
              <button className="button" type="submit" disabled={working || !chat.input.question.trim() || !!unavailableFocus}>
                {chat.busy === "preview" ? "Building preview…" : "Preview context"} <ArrowRight size={16} aria-hidden="true" />
              </button>
              {chat.preview && <button className={running ? "button" : "button primary"} type="button"
                disabled={!running && (working || !!unavailableFocus)} onClick={() => running ? chat.cancel() : void chat.run()}>
                {running ? <><Square size={13} aria-hidden="true" /> Cancel response</>
                  : <><Sparkles size={16} aria-hidden="true" /> Run fictional assistant</>}
              </button>}
              {(chat.answer || chat.preview || chat.input.question || chat.canceled) && !running && <button
                className="studio-text-button" type="button" onClick={chat.clear}>Clear chat</button>}
            </div>
          </form>
          <p className="pilot-muted pilot-tab-note"><LockKeyhole size={14} aria-hidden="true" /> This chat stays in this tab until you close or reload it.</p>
          {chat.error && <p className="pilot-message pilot-error" role="alert">{chat.error.message}</p>}
          {chat.error?.providerUnavailable && onOpenContextPacks && (
            <button className="button" type="button" onClick={onOpenContextPacks}>
              <BookOpen size={17} aria-hidden="true" /> Open context packs
            </button>
          )}
          {chat.canceled && <p className="pilot-message" role="status">Response canceled.</p>}
          {running && <p className="pilot-sr-only" role="status">Generating a fictional response.</p>}
          {chat.answer && !running && <p className="pilot-sr-only" role="status">Response ready.</p>}
        </section>
        {chat.answer && <ChatAnswer answer={chat.answer} running={running} canReadEvidence={garden.capabilities.evidence}
          onOpenNote={onOpenNote} onOpenBooklet={onOpenBooklet} />}
      </div>
      {chat.preview ? <ContextPreview preview={chat.preview} busy={running} announce="Context preview ready." /> : (
        <section className="panel pilot-panel pilot-context" aria-label="Context preview">
          <div className="pilot-section-heading">
            <div className="pilot-icon"><ShieldCheck size={21} aria-hidden="true" /></div>
            <div><h2>Context preview</h2><p>Preview to see the notes, source locations, and scope the assistant will receive.</p></div>
          </div>
        </section>
      )}
    </div>
  </>;
}

function MoneyRows({ total }: { total: BookletPreview["totals"][number] }) {
  return <div className="pilot-money">
    <div className="pilot-net">
      <Wallet size={19} aria-hidden="true" />
      <h3>Net movement</h3>
      <strong>{total.net_movement} <span>{total.currency}</span></strong>
    </div>
    <dl className="pilot-totals">
      {([["Income", total.income], ["Expenses", total.expense], ["Refunds", total.refund], ["Transfers", total.transfer], ["Uncategorized", total.uncategorized]] as const)
        .map(([label, amount]) => <div key={label}><dt>{label}</dt><dd>{amount} <span>{total.currency}</span></dd></div>)}
    </dl>
  </div>;
}

function BookletTransactions({ transactions }: { transactions: BookletPreview["transactions"] }) {
  const citationByRow = new Map(transactions.map((row) => [row.id, row.citation]));
  return <details className="pilot-details">
    <summary><ListChecks size={17} aria-hidden="true" /> {countLabel(transactions.length, "selected transaction")} <ChevronDown size={15} aria-hidden="true" /></summary>
    <ul className="pilot-transaction-list" aria-label="Selected transactions">
      {transactions.map((row) => {
        const paired = row.paired_with && citationByRow.get(row.paired_with);
        return <li key={row.id}>
          <div className="pilot-transaction-heading">
            <p><time dateTime={row.date}>{row.date}</time> · {row.account}</p>
            <strong>{row.amount} {row.currency}</strong>
          </div>
          <p>
            <code className="pilot-evidence-id">[{row.citation}]</code> <FormatLabel value={row.classification} />
            {paired && <> · Paired with <code>[{paired}]</code></>}
          </p>
        </li>;
      })}
    </ul>
  </details>;
}

function monthLabel(month: string) {
  const formatter = new Intl.DateTimeFormat("en", { month: "long", year: "numeric", timeZone: "UTC" });
  return formatter.format(new Date(`${month}-01T00:00:00Z`));
}

function BookletSheet({ preview, booklet }: { preview: BookletPreview; booklet: ReturnType<typeof useStudioBooklet> }) {
  return <article className="panel pilot-panel pilot-sheet" aria-label="Booklet preview">
    <header className="pilot-sheet-header">
      <div className="pilot-icon"><BookOpenCheck size={23} aria-hidden="true" /></div>
      <p>Monthly financial movement</p>
      <h2>{monthLabel(preview.month)}</h2>
      <p>{preview.period.start} to {preview.period.end} · {preview.timezone} · {preview.fictional ? "Fictional data" : "Reviewed local data"}</p>
    </header>
    <div className="pilot-sheet-content">
      {preview.totals.map((total) => <MoneyRows total={total} key={total.currency} />)}
      <section className="pilot-coverage">
        <h3>Account coverage</h3>
        <ul>
          {preview.coverage.map((account) => <li key={account.account}>
            <strong>{account.account}</strong><span><FormatLabel value={account.status} /></span>
            {account.observed_first && account.observed_last && <p>Observed {account.observed_first} to {account.observed_last}</p>}
            {account.missing_declared_intervals.map(({ start, end }) => <p key={`${start}:${end}`}>Declared gap {start} to {end}</p>)}
          </li>)}
        </ul>
      </section>
      {!!preview.unresolved_transactions.length && <section className="pilot-coverage">
        <h3>Unresolved transactions</h3>
        <ul>{preview.unresolved_transactions.map((ref) => <li key={ref}><code>{ref}</code></li>)}</ul>
      </section>}
      {!!preview.questions.length && <section className="pilot-limitations">
        <h3>Open questions</h3>
        <ul>{preview.questions.map((question) => <li key={question}>{question}</li>)}</ul>
      </section>}
      {!!preview.limitations.length && <section className="pilot-limitations">
        <h3>What the figures cover</h3>
        <ul>{preview.limitations.map((item) => <li key={item}>{item}</li>)}</ul>
      </section>}
      {!!preview.transactions.length && <BookletTransactions transactions={preview.transactions} />}
      {!!preview.evidence.length && <details className="pilot-details" onToggle={(event) => {
        if (!event.currentTarget.open) booklet.closeSource();
      }}>
        <summary><Fingerprint size={17} aria-hidden="true" /> {countLabel(preview.evidence.length, "source citation")} <ChevronDown size={15} aria-hidden="true" /></summary>
        <SourceList sources={preview.evidence} numbered inspection={preview.selection_sha256 ? booklet : undefined} />
      </details>}
    </div>
  </article>;
}

export function BookletView({ booklet, canCorrect, demo, client }: {
  booklet: ReturnType<typeof useStudioBooklet>; canCorrect: boolean; demo: boolean; client: GardenClient;
}) {
  const [selected, setSelected] = useState<BookletSelection | null>(null);
  const [selectionError, setSelectionError] = useState("");
  const [selectionReady, setSelectionReady] = useState(false);
  useEffect(() => {
    if (demo) return;
    const controller = new AbortController();
    client.bookletSelection(controller.signal).then((selection) => {
      if (!controller.signal.aborted) setSelected(selection);
    }).catch((problem: unknown) => {
      if (!controller.signal.aborted) setSelectionError(errorText(problem));
    }).finally(() => {
      if (!controller.signal.aborted) setSelectionReady(true);
    });
    return () => controller.abort();
  }, [demo, client]);

  const choice = booklet.requestStale ? null : (demo ? bookletSelection : selected);
  const confirmed = choice && booklet.confirmed === (choice.selection_sha256 ?? "");
  const preview = confirmed && booklet.preview?.selection_sha256 === choice.selection_sha256 ? booklet.preview : null;
  async function reload() {
    setSelectionError("");
    const current = await booklet.reloadRequest();
    if (current) setSelected(current);
  }
  return <>
    <PageHeading title="Consultation booklet" fictional={demo} description="Review a monthly financial record and download its PDF and evidence manifest." />
    <div className="pilot-grid pilot-booklet-grid">
      <section className="panel pilot-panel pilot-booklet-control" aria-label="Booklet controls">
        <div className="pilot-section-heading">
          <div className="pilot-icon"><ScrollText size={21} aria-hidden="true" /></div>
          <div><h2>Review and download</h2><p>{demo ? "Fictional financial records" : "Selected reviewed request"}</p></div>
        </div>
        {choice && <>
        <div className="pilot-details">
          <p><strong>Month:</strong> {monthLabel(choice.month)} · <strong>Timezone:</strong> {choice.timezone}</p>
          <p><strong>Accounts:</strong> {choice.accounts.join(", ")}</p>
          <label>
            <input type="checkbox" checked={!!confirmed} disabled={booklet.busy !== null}
              onChange={(event) => {
                if (event.currentTarget.checked) booklet.setConfirmed(choice.selection_sha256 ?? "");
                else booklet.clear();
              }} /> Confirm month, timezone and accounts
          </label>
        </div>
        <div className="pilot-buttons">
          <button className="button" type="button" disabled={!confirmed || booklet.busy !== null} onClick={() => void booklet.getPreview(choice)}>
            {booklet.busy === "preview" ? "Building preview…" : "Preview booklet"} <ArrowRight size={16} aria-hidden="true" />
          </button>
        </div>
        </>}
        {!demo && <div className="pilot-buttons">
          <button className="button" type="button" disabled={!selectionReady || booklet.busy !== null} onClick={() => void reload()}>
            {booklet.busy === "reload" ? "Checking reviewed request…" : "Reload reviewed request"}
          </button>
        </div>}
        {!choice && !selectionError && !booklet.requestStale && <p role="status">Loading the selected request…</p>}
        {selectionError && <p className="pilot-message pilot-error" role="alert">{selectionError}</p>}
        {preview && <div className="pilot-review">
          {preview.edition === "corrected" && <p className="pilot-message" role="status">
            The original edition is superseded. Review the corrected draft before downloading it.
          </p>}
          <p className="pilot-muted">Review the figures, selected transactions, open questions, and source citations before downloading.</p>
          <button className="pilot-check" type="button" aria-pressed={booklet.approved} disabled={booklet.busy !== null}
            onClick={() => booklet.setApproved(!booklet.approved)}>
            <Check size={17} aria-hidden="true" />
            Approve preview for download
          </button>
          {booklet.approved && <p className="pilot-approved"><Check size={15} aria-hidden="true" /> This preview is approved for download.</p>}
          <div className="pilot-buttons">
            <button className="button primary" type="button" disabled={!booklet.approved || booklet.busy !== null}
              onClick={() => void booklet.download("pdf")}><Download size={15} aria-hidden="true" /> Download PDF</button>
            <button className="button" type="button" disabled={!booklet.approved || booklet.busy !== null}
              onClick={() => void booklet.download("evidence")}><FileText size={15} aria-hidden="true" /> Download evidence</button>
          </div>
          {canCorrect && preview.edition === "original" && <button className="button" type="button"
            disabled={!booklet.approved || booklet.busy !== null} onClick={() => void booklet.openCorrection()}>
            {booklet.busy === "correction" ? "Checking corrected sources…" : "Open fictional correction"}
          </button>}
        </div>}
        {booklet.error && <p className="pilot-message pilot-error" role="alert">{booklet.error}</p>}
        {booklet.downloaded && <p className="pilot-message" role="status">{booklet.downloaded}</p>}
      </section>
      {preview ? <BookletSheet preview={preview} booklet={booklet} /> : (
        <section className="panel pilot-panel pilot-booklet-empty" aria-label="Booklet preview">
          <BookOpen size={30} strokeWidth={1.4} aria-hidden="true" />
          <h2>Booklet preview</h2>
          <p>Confirm the selected request to see its figures and evidence.</p>
        </section>
      )}
    </div>
  </>;
}
