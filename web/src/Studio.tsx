import * as Dialog from "@radix-ui/react-dialog";
import { useQueryClient } from "@tanstack/react-query";
import {
  Activity,
  ArrowLeft,
  ArrowRight,
  ArrowUpRight,
  BookOpen,
  CircleDot,
  Compass,
  Database,
  GitFork,
  Layers3,
  Link2,
  MessageSquare,
  ScrollText,
  Search,
  Server,
  Sprout,
  X,
} from "lucide-react";
import { motion, useReducedMotion } from "motion/react";
import {
  type FormEvent,
  type ReactNode,
  useCallback,
  useEffect,
  useEffectEvent,
  useRef,
  useState,
} from "react";
import {
  QUERY_MAX_LENGTH,
  type AssistantCitation,
  type ConnectorSummary,
  type GardenClient,
  type GardenOverview,
  type NoteSummary,
  referenceKey,
  sameReference,
} from "./api";
import canopy from "./assets/canopy.webp";
import { BookletView, ChatView, useStudioBooklet, useStudioChat } from "./assistant";
import { ConnectorPreview, SourcesView } from "./connectors";
import { DiagnosticsPanel, useBrowserDiagnostics } from "./diagnostics-session";
import { KnowledgeExplorer } from "./explorer";
import { ContextView, NotesView, NoteView } from "./features";
import { DomainView, GardenBranches, domainLabel, notesInBranch } from "./garden-branches";
import { GardenNextActionCard, type GardenNextAction } from "./garden-next-action";
import { ModelsView } from "./models";

type Route =
  | { name: "overview" }
  | { name: "branch"; domain: string }
  | { name: "notes"; query: string }
  | { name: "connections"; domain?: string; focus?: string }
  | { name: "context"; query: string }
  | { name: "sources" }
  | { name: "chat" }
  | { name: "booklet" }
  | { name: "models" }
  | { name: "diagnostics" }
  | { name: "note"; reference: string; cited?: AssistantCitation };

const sessionRefreshInterval = 5_000;
const sessionRequestTimeout = 4_000;

const gardenSections = [
  { label: "Overview", route: { name: "overview" }, icon: Compass },
  { label: "Library", route: { name: "notes", query: "" }, icon: BookOpen },
  { label: "Connections", route: { name: "connections" }, icon: GitFork },
  { label: "Context packs", route: { name: "context", query: "" }, icon: Layers3 },
  { label: "Sources", route: { name: "sources" }, icon: Database },
] satisfies Array<{ label: string; route: Route; icon: typeof Compass }>;

const toolSections = [
  { label: "Chat", route: { name: "chat" }, icon: MessageSquare },
  { label: "Consultation booklet", route: { name: "booklet" }, icon: ScrollText },
  { label: "Models", route: { name: "models" }, icon: Server },
  { label: "Diagnostics", route: { name: "diagnostics" }, icon: Activity },
] satisfies Array<{ label: string; route: Route; icon: typeof Compass }>;

const affiliated = [
  ["Civics", "https://civics.egohygiene.io/"],
  ["Ethics", "https://ethics.egohygiene.io/"],
  ["Akashic", "https://akashic.egohygiene.io/"],
];

function canOpen(route: Route, garden?: GardenOverview) {
  if (route.name === "connections") return garden?.capabilities.graph;
  if (route.name === "context") return garden?.capabilities.context;
  if (route.name === "chat") return garden?.demo && garden.capabilities.assistant;
  if (route.name === "booklet") return garden?.capabilities.booklet;
  if (route.name === "models" || route.name === "diagnostics") return garden?.demo && garden.capabilities.models;
  return true;
}

function accessDescription(garden: GardenOverview) {
  return garden.demo ? "Fictional garden" : "Local session";
}

function Ecosystem() {
  return (
    <nav aria-label="Ego Hygiene projects" className="studio-ecosystem">
      {affiliated.map(([name, href]) => (
        <a href={href} rel="noreferrer" key={name}>
          {name}
          <ArrowUpRight size={12} aria-hidden="true" />
        </a>
      ))}
    </nav>
  );
}

function Sidebar({
  route,
  garden,
  navigate,
}: {
  route: Route;
  garden?: GardenOverview;
  navigate: (route: Route) => void;
}) {
  const current = route.name === "note" ? "notes" : route.name === "branch" ? "overview" : route.name;
  const groups = [
    { label: "Garden views", items: gardenSections.filter((item) => canOpen(item.route, garden)) },
    { label: "Tools", items: toolSections.filter((item) => canOpen(item.route, garden)) },
  ];
  return (
    <aside className="studio-sidebar">
      <button
        type="button"
        className="studio-brand"
        aria-label="Mindgarden overview"
        onClick={() => navigate({ name: "overview" })}
      >
        <span className="studio-brand-mark"><Sprout size={24} strokeWidth={1.55} aria-hidden="true" /></span>
        <span className="studio-brand-name">Mindgarden<span>Studio</span></span>
      </button>
      <nav aria-label="Garden" className={`studio-nav${canOpen({ name: "models" }, garden) ? " studio-nav--models" : ""}`}>
        {groups.filter((group) => group.items.length).map(({ label, items }) => (
          <div className="studio-nav-group" key={label}>
            <p className="studio-nav-label">{label}</p>
            {items.map((item) => (
              <button
                type="button"
                key={item.route.name}
                className="studio-nav-item"
                aria-current={item.route.name === current ? "page" : undefined}
                onClick={() => navigate(item.route)}
              >
                <item.icon size={18} strokeWidth={1.7} aria-hidden="true" />
                <span>{item.label}</span>
              </button>
            ))}
          </div>
        ))}
      </nav>
      <div className="studio-sidebar-end">
        <div className="studio-local">
          <CircleDot size={13} aria-hidden="true" />
          <span>Local workspace</span>
        </div>
        <Ecosystem />
      </div>
    </aside>
  );
}

function SearchDialog({
  open,
  onOpen,
  onSearch,
}: {
  open: boolean;
  onOpen: (open: boolean) => void;
  onSearch: (query: string) => void;
}) {
  const field = useRef<HTMLInputElement>(null);
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const value = new FormData(event.currentTarget).get("query");
    if (typeof value !== "string" || !value.trim()) return;
    onOpen(false);
    onSearch(value.trim());
  }
  return (
    <Dialog.Root open={open} onOpenChange={onOpen}>
      <Dialog.Trigger className="studio-search">
        <Search size={17} strokeWidth={1.8} aria-hidden="true" />
        <span>Search the garden</span>
        <kbd aria-hidden="true">⌘ K</kbd>
      </Dialog.Trigger>
      <Dialog.Portal>
        <Dialog.Overlay className="studio-dialog-overlay" />
        <Dialog.Content className="studio-dialog-content" onOpenAutoFocus={(event) => {
          event.preventDefault();
          field.current?.focus();
        }}>
          <header className="studio-dialog-heading">
            <Dialog.Title>Search the garden</Dialog.Title>
            <Dialog.Close className="studio-icon-button" aria-label="Close search">
              <X size={20} aria-hidden="true" />
            </Dialog.Close>
          </header>
          <Dialog.Description className="subdued">Find reviewed notes using words or phrases.</Dialog.Description>
          <form onSubmit={submit} className="studio-search-form">
            <label htmlFor="studio-search-query" className="sr-only">Search reviewed notes</label>
            <input ref={field} id="studio-search-query" type="search" name="query" placeholder="What are you looking for?" required maxLength={QUERY_MAX_LENGTH} autoComplete="off" spellCheck={false} />
            <button className="button primary" type="submit">Search <ArrowRight size={16} aria-hidden="true" /></button>
          </form>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}

function Metrics({ garden }: { garden: GardenOverview }) {
  const metrics = [
    { title: "Visible notes", value: garden.notes.length, icon: BookOpen, color: "leaf" },
    { title: "Source citations", value: garden.notes.reduce((sum, note) => sum + note.source_count, 0), icon: Link2, color: "sand" },
    ...(garden.capabilities.graph
      ? [{ title: "Connections", value: garden.graph.edges.length, icon: GitFork, color: "moss" }]
      : []),
  ];
  return (
    <ul className="studio-metrics" aria-label="Visible garden totals">
      {metrics.map(({ title, value, icon: Icon, color }) => (
        <li key={title} className="studio-metric">
          <span className={`studio-stat-symbol studio-tone-${color}`}><Icon size={18} strokeWidth={1.7} aria-hidden="true" /></span>
          <div>
            <strong>{value}</strong>
            <span>{title}</span>
          </div>
        </li>
      ))}
    </ul>
  );
}

function FeaturedNotes({
  notes,
  onNote,
  goToLibrary,
}: {
  notes: readonly NoteSummary[];
  onNote: (reference: string) => void;
  goToLibrary: () => void;
}) {
  return (
    <section className="panel studio-featured">
      <header className="studio-panel-header">
        <div>
          <h2>Reviewed notes</h2>
        </div>
        <button type="button" className="studio-text-button" onClick={goToLibrary}>All notes <ArrowRight size={15} aria-hidden="true" /></button>
      </header>
      {notes.length ? (
        <ul className="studio-featured-list">
          {notes.slice(0, 5).map((note) => {
            const domain = note.domains[0];
            const citationLabel = note.source_count === 1 ? "citation" : "citations";
            return (
              <li key={referenceKey(note.reference)}>
                <button type="button" className="studio-note-preview" onClick={() => onNote(referenceKey(note.reference))}>
                  <span className="studio-stat-symbol studio-tone-leaf"><BookOpen size={18} strokeWidth={1.7} aria-hidden="true" /></span>
                  <span className="studio-preview-text">
                    <strong>{note.title}</strong>
                    <small>{domain ? domainLabel(domain) : note.kind}{` · ${note.source_count} ${citationLabel}`}</small>
                  </span>
                  <ArrowUpRight className="studio-preview-arrow" size={16} aria-hidden="true" />
                </button>
              </li>
            );
          })}
        </ul>
      ) : <p className="subdued">There are no visible reviewed notes in this session.</p>}
    </section>
  );
}

function Packets({ garden, navigate }: { garden: GardenOverview; navigate: (route: Route) => void }) {
  if (!garden.capabilities.context && !garden.capabilities.booklet) return null;
  return (
    <section className="panel studio-packets" aria-labelledby="studio-packets-title">
      <header className="studio-panel-header">
        <h2 id="studio-packets-title">Packets</h2>
      </header>
      <ul className="studio-packet-list">
        {garden.capabilities.context && (
          <li>
            <button type="button" className="studio-note-preview" aria-label="Open context packs"
              onClick={() => navigate({ name: "context", query: "" })}>
              <span className="studio-stat-symbol studio-tone-sky"><Layers3 size={18} aria-hidden="true" /></span>
              <span className="studio-preview-text">
                <strong>Context pack</strong>
                <small>Gather reviewed notes for one task</small>
              </span>
              <ArrowRight className="studio-preview-arrow" size={16} aria-hidden="true" />
            </button>
          </li>
        )}
        {garden.capabilities.booklet && (
          <li>
            <button type="button" className="studio-note-preview" aria-label="Open booklet"
              onClick={() => navigate({ name: "booklet" })}>
              <span className="studio-stat-symbol studio-tone-sand"><ScrollText size={18} aria-hidden="true" /></span>
              <span className="studio-preview-text">
                <strong>Consultation booklet</strong>
                <small>{garden.demo ? "Fictional monthly report" : "Review and export a monthly report"}</small>
              </span>
              <ArrowRight className="studio-preview-arrow" size={16} aria-hidden="true" />
            </button>
          </li>
        )}
      </ul>
    </section>
  );
}

function Overview({ garden, navigate, onNote, connectors, connectorError, nextAction, onSaveAction, onClearAction }: {
  garden: GardenOverview;
  navigate: (route: Route) => void;
  onNote: (reference: string) => void;
  connectors?: ConnectorSummary;
  connectorError?: string;
  nextAction: GardenNextAction | null;
  onSaveAction: (action: GardenNextAction) => void;
  onClearAction: () => void;
}) {
  return (
    <>
      <section className="studio-hero">
        <img className="studio-canopy" src={canopy} width={1440} height={960} alt="" fetchPriority="high" />
        <div className="studio-hero-content">
          <p className="studio-workspace-label"><CircleDot size={12} aria-hidden="true" /> {accessDescription(garden)}</p>
          <h1>{garden.title}</h1>
          <p className="studio-hero-summary">Open a branch to see what you know, follow the evidence, and choose what comes next.</p>
          <div className="studio-hero-actions">
            {garden.capabilities.graph && (
              <button className="button primary" type="button" onClick={() => navigate({ name: "connections" })}>
                Explore connections <GitFork size={17} aria-hidden="true" />
              </button>
            )}
            <button className={`button ${garden.capabilities.graph ? "studio-hero-secondary" : "primary"}`} type="button" onClick={() => navigate({ name: "notes", query: "" })}>
              Open the library <ArrowRight size={17} aria-hidden="true" />
            </button>
          </div>
        </div>
      </section>
      <Metrics garden={garden} />
      <div className="studio-overview-grid">
        <GardenBranches garden={garden} onOpenDomain={(domain) => navigate({ name: "branch", domain })}
          onOpenConnections={garden.capabilities.graph ? () => navigate({ name: "connections" }) : undefined} />
        <div className="studio-overview-column">
          <GardenNextActionCard garden={garden} action={nextAction}
            onSave={onSaveAction} onClear={onClearAction} onOpenNote={onNote} />
          <Packets garden={garden} navigate={navigate} />
        </div>
        <FeaturedNotes notes={garden.notes} onNote={onNote} goToLibrary={() => navigate({ name: "notes", query: "" })} />
        <ConnectorPreview connectors={connectors} error={connectorError} onOpen={() => navigate({ name: "sources" })} />
      </div>
      {garden.limited && <p className="subdued studio-budget-note">The active session limits how many records this view can show.</p>}
    </>
  );
}

function Connections({ garden, onNote, focus, domain, navigate }: {
  garden: GardenOverview;
  onNote: (reference: string) => void;
  focus?: string;
  domain?: string;
  navigate: (route: Route) => void;
}) {
  const selected = domain === undefined ? null
    : new Set(notesInBranch(garden.notes, domain).map((note) => referenceKey(note.reference)));
  const graph = selected ? {
    nodes: garden.graph.nodes.filter((node) => selected.has(referenceKey(node.reference))),
    edges: garden.graph.edges.filter((edge) => selected.has(edge.source) && selected.has(edge.target)),
  } : garden.graph;
  const branchVisible = domain !== undefined && graph.nodes.length > 0;
  return (
    <>
      <header className="studio-page-heading">
        {branchVisible && <div className="studio-map-scope">
          <button type="button" className="studio-text-button" onClick={() => navigate({ name: "branch", domain })}>
            <ArrowLeft size={16} aria-hidden="true" /> Back to branch
          </button>
          <button type="button" className="studio-text-button" onClick={() => navigate({ name: "connections" })}>
            View all connections <ArrowRight size={16} aria-hidden="true" />
          </button>
        </div>}
        <h1>Knowledge explorer</h1>
        <p>{branchVisible ? `${domainLabel(domain)} connections`
          : selected ? "There are no visible connections in this branch."
            : "Pick a note or topic to follow its connections."}</p>
      </header>
      <KnowledgeExplorer garden={{ ...garden, graph }} onNote={onNote} initialFocus={focus} />
    </>
  );
}

function currentSection(route: Route, garden?: GardenOverview) {
  if (route.name === "branch") {
    return garden && notesInBranch(garden.notes, route.domain).length ? domainLabel(route.domain) : "Branches";
  }
  const name = route.name === "note" ? "notes" : route.name;
  return [...gardenSections, ...toolSections].find((item) => item.route.name === name)?.label || "Overview";
}

export function Studio({ client }: { client: GardenClient }) {
  const [route, setRoute] = useState<Route>({ name: "overview" });
  const [garden, setGarden] = useState<GardenOverview>();
  const [connectors, setConnectors] = useState<ConnectorSummary>();
  const [connectorError, setConnectorError] = useState("");
  const [error, setError] = useState("");
  const [sessionError, setSessionError] = useState("");
  const [searchOpen, setSearchOpen] = useState(false);
  const [diagnosticsEnabled, setDiagnosticsEnabled] = useState(false);
  const [nextAction, setNextAction] = useState<GardenNextAction | null>(null);
  const main = useRef<HTMLElement>(null);
  const afterNavigation = useRef(false);
  const noteReturn = useRef<Route>({ name: "notes", query: "" });
  const reducedMotion = useReducedMotion();
  const queries = useQueryClient();
  const chat = useStudioChat(client);
  const booklet = useStudioBooklet(client);
  const browserEvents = useBrowserDiagnostics(diagnosticsEnabled);

  const verifySession = useCallback(async (signal?: AbortSignal) => {
    const timeout = AbortSignal.timeout(sessionRequestTimeout);
    try {
      await client.verifySession(signal ? AbortSignal.any([signal, timeout]) : timeout);
    } catch (problem) {
      if (!signal?.aborted) {
        setSessionError(problem instanceof Error ? problem.message : "The local session could not be verified.");
      }
      throw problem;
    }
  }, [client]);

  const discardVisit = useEffectEvent(() => {
    setGarden(undefined);
    setConnectors(undefined);
    setConnectorError("");
    setDiagnosticsEnabled(false);
    setSearchOpen(false);
    setNextAction(null);
    setRoute({ name: "overview" });
    noteReturn.current = { name: "notes", query: "" };
    chat.clear();
    booklet.clear();
    queries.clear();
  });

  useEffect(() => {
    if (sessionError) discardVisit();
  }, [sessionError]);

  const viewing = Boolean(garden && !sessionError);
  useEffect(() => {
    if (!viewing) return;
    const controller = new AbortController();
    let pending = false;
    let timer: ReturnType<typeof setTimeout>;
    async function check() {
      if (pending || controller.signal.aborted) return;
      pending = true;
      clearTimeout(timer);
      try {
        await verifySession(controller.signal);
      } catch {
        return;
      } finally {
        pending = false;
      }
      if (!controller.signal.aborted) timer = setTimeout(() => void check(), sessionRefreshInterval);
    }
    function checkVisible() {
      if (document.visibilityState === "visible") void check();
    }
    timer = setTimeout(() => void check(), sessionRefreshInterval);
    window.addEventListener("focus", checkVisible);
    document.addEventListener("visibilitychange", checkVisible);
    return () => {
      controller.abort();
      clearTimeout(timer);
      window.removeEventListener("focus", checkVisible);
      document.removeEventListener("visibilitychange", checkVisible);
    };
  }, [viewing, verifySession]);

  useEffect(() => {
    if (sessionError) return;
    const controller = new AbortController();
    client.garden(controller.signal).then((next) => {
      if (controller.signal.aborted) return;
      if (!next.demo || !next.capabilities.assistant) chat.clear();
      if (!next.capabilities.booklet) booklet.clear();
      setDiagnosticsEnabled(Boolean(canOpen({ name: "diagnostics" }, next)));
      setNextAction((saved) => saved && next.notes.some((note) => sameReference(note.reference, saved.reference)) ? saved : null);
      setGarden(next);
    }).catch((problem: unknown) => {
      if (controller.signal.aborted) return;
      chat.clear();
      booklet.clear();
      setNextAction(null);
      setDiagnosticsEnabled(false);
      setError(problem instanceof Error ? problem.message : "Couldn't open the garden.");
    });
    return () => controller.abort();
  }, [client, route, sessionError]);

  useEffect(() => {
    if (sessionError || !garden || (route.name !== "overview" && route.name !== "sources")) return;
    const controller = new AbortController();
    client.connectors(controller.signal).then((next) => {
      if (!controller.signal.aborted) setConnectors(next);
    }).catch(() => {
      if (!controller.signal.aborted) setConnectorError("Source details could not be verified in this session.");
    });
    return () => controller.abort();
  }, [client, garden, route.name, sessionError]);

  useEffect(() => {
    if ((garden || error) && afterNavigation.current) {
      afterNavigation.current = false;
      window.scrollTo(0, 0);
      main.current?.focus({ preventScroll: true });
    }
  }, [garden, error]);

  useEffect(() => {
    if (!garden?.capabilities.search) return;
    function shortcut(event: KeyboardEvent) {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        setSearchOpen((open) => !open);
      }
    }
    window.addEventListener("keydown", shortcut);
    return () => window.removeEventListener("keydown", shortcut);
  }, [garden?.capabilities.search]);

  function navigate(next: Route) {
    if (route.name === "chat") chat.cancel();
    if (route.name === "booklet") booklet.cancel();
    afterNavigation.current = true;
    setSearchOpen(false);
    setGarden(undefined);
    setConnectors(undefined);
    setConnectorError("");
    setError("");
    setSessionError("");
    setRoute({ ...next });
  }

  function openNote(reference: string, cited?: AssistantCitation) {
    if (route.name === "notes" || route.name === "branch" || route.name === "overview") noteReturn.current = route;
    else if (route.name === "connections") noteReturn.current = { ...route, focus: reference };
    else if (route.name === "chat") noteReturn.current = { name: "chat" };
    else if (route.name !== "note") noteReturn.current = { name: "notes", query: "" };
    navigate({ name: "note", reference, cited });
  }
  const search = (query: string) => navigate({ name: "notes", query });
  let content: ReactNode;
  if (sessionError || error) {
    content = <section className="panel studio-notice"><h1>Open your garden</h1><p role="alert">{sessionError || error}</p><button className="button" type="button" onClick={() => navigate({ ...route })}>Try again</button></section>;
  } else if (!garden) {
    content = <p className="studio-loading" role="status"><span className="studio-loading-dot" /> Opening your garden…</p>;
  } else if (!canOpen(route, garden)) {
    content = <section className="panel studio-notice"><h1>{currentSection(route, garden)}</h1><p>This view is unavailable in the active session.</p></section>;
  } else {
    switch (route.name) {
      case "overview": content = <Overview garden={garden} navigate={navigate} onNote={openNote} connectors={connectors}
        connectorError={connectorError} nextAction={nextAction} onSaveAction={setNextAction} onClearAction={() => setNextAction(null)} />; break;
      case "branch": content = <DomainView garden={garden} domain={route.domain}
        onBack={() => navigate({ name: "overview" })} onOpenNote={openNote}
        onExplore={garden.capabilities.graph ? (reference) => navigate({ name: "connections", domain: route.domain, focus: reference }) : undefined}
        onViewMap={garden.capabilities.graph ? () => navigate({ name: "connections", domain: route.domain }) : undefined} />; break;
      case "connections": content = <Connections garden={garden} onNote={openNote} focus={route.focus} domain={route.domain} navigate={navigate} />; break;
      case "notes": content = <NotesView client={client} notes={garden.notes} query={route.query} onSearch={search} onOpenNote={openNote} canSearch={garden.capabilities.search} />; break;
      case "note": {
        const inGraph = garden.graph.nodes.some((note) => referenceKey(note.reference) === route.reference);
        const canAsk = garden.demo && garden.capabilities.assistant
          && garden.notes.some((note) => referenceKey(note.reference) === route.reference);
        content = <>{canAsk && <div className="pilot-note-launch">
          <button className="button" type="button" onClick={() => {
            chat.selectNote(route.reference);
            navigate({ name: "chat" });
          }}><MessageSquare size={17} aria-hidden="true" /> Ask about this note</button>
        </div>}
          <NoteView
          client={client}
          reference={route.reference}
          cited={route.cited}
          onOpenNote={openNote}
          onBack={() => navigate(noteReturn.current)}
          backLabel={noteReturn.current.name === "connections" ? "Back to map"
            : noteReturn.current.name === "chat" ? "Back to chat"
              : noteReturn.current.name === "branch" ? "Back to branch"
                : noteReturn.current.name === "overview" ? "Back to overview" : undefined}
          onExplore={inGraph ? (reference) => navigate({ name: "connections", focus: reference }) : undefined}
          canReadEvidence={garden.capabilities.evidence}
          notes={garden.notes}
        /></>;
        break;
      }
      case "context": content = <ContextView client={client} query={route.query} notes={garden.notes} onBuild={(query) => navigate({ name: "context", query })} onOpenNote={openNote} enabled={garden.capabilities.context} verifySession={verifySession} />; break;
      case "sources": content = <SourcesView connectors={connectors} error={connectorError} />; break;
      case "chat": {
        content = <ChatView garden={garden} chat={chat} onOpenNote={openNote}
          onOpenContextPacks={garden.capabilities.context ? () => navigate({ name: "context", query: "" }) : undefined}
          onOpenBooklet={canOpen({ name: "booklet" }, garden) ? () => navigate({ name: "booklet" }) : undefined} />;
        break;
      }
      case "booklet": content = <BookletView booklet={booklet} client={client} demo={garden.demo} canCorrect={garden.capabilities.booklet_correction === true} />; break;
      case "models": content = <ModelsView client={client} onOpenDiagnostics={() => navigate({ name: "diagnostics" })} />; break;
      case "diagnostics": content = <DiagnosticsPanel client={client} browserEvents={browserEvents} verifySession={verifySession} />; break;
    }
  }

  return (
    <div className="studio-app">
      <a className="studio-skip" href="#main">Skip to content</a>
      <Sidebar route={route} garden={sessionError ? undefined : garden} navigate={navigate} />
      <div className="studio-workspace min-w-0">
        <header className="studio-topbar">
          <div className="studio-location">
            <span className="studio-workspace-icon"><Sprout size={19} strokeWidth={1.8} aria-hidden="true" /></span>
            <div className="min-w-0"><strong>{(!sessionError && garden?.title) || "Mindgarden"}</strong><span>{!sessionError && garden ? currentSection(route, garden) : "Workspace"}</span></div>
          </div>
          {!sessionError && garden?.capabilities.search && <SearchDialog open={searchOpen} onOpen={setSearchOpen} onSearch={search} />}
        </header>
        <main id="main" ref={main} tabIndex={-1} aria-busy={!garden && !error && !sessionError}>
          {garden ? (
            <motion.div key={route.name} initial={reducedMotion ? false : { opacity: 0.75, y: 5 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.26 }}>
              {content}
            </motion.div>
          ) : content}
        </main>
        <footer className="studio-footer">
          <span>Mindgarden Studio</span>
          <span>{garden && !sessionError ? accessDescription(garden) : "Local workspace"}</span>
          <Ecosystem />
        </footer>
      </div>
    </div>
  );
}
