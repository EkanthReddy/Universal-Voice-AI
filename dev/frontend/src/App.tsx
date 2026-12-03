import { useEffect, useMemo, useState } from "react";
import {
  Activity, ArrowDownRight, ArrowUpRight, Bell, Bot, CalendarDays, Check,
  ChevronDown, CircleHelp, Clock3, Command, Headphones, LayoutDashboard,
  LifeBuoy, Menu, MessageSquareText, MoreHorizontal, PhoneCall, Plus,
  Search, Settings2, ShieldCheck, Sparkles, Users, Wallet, X, Zap
} from "lucide-react";

type Language = "te-IN" | "hi-IN" | "en-IN";
type Agent = {
  id: string; name: string; description?: string; language: Language;
  industry: string; system_prompt: string; created_at: string;
};

const languages: Record<Language, string> = {
  "te-IN": "Telugu", "hi-IN": "Hindi", "en-IN": "English"
};
const templates = ["general", "automotive", "healthcare", "real-estate", "customer-support", "education"];
const starterPrompt = "You are a helpful, concise voice assistant. Speak naturally in the selected language. Ask one question at a time. If you are unsure, say so and offer a human handoff.";

function App() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [loading, setLoading] = useState(true);
  const [apiOnline, setApiOnline] = useState(false);
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState("all");
  const [showCreate, setShowCreate] = useState(false);
  const [notice, setNotice] = useState("");
  const [mobileNav, setMobileNav] = useState(false);
  const [form, setForm] = useState({ name: "", description: "", language: "te-IN" as Language, industry: "general", system_prompt: starterPrompt });
  const [saving, setSaving] = useState(false);

  async function loadAgents() {
    setLoading(true);
    try {
      const response = await fetch("/api/v1/agents");
      if (!response.ok) throw new Error("API unavailable");
      setAgents(await response.json());
      setApiOnline(true);
    } catch {
      setApiOnline(false);
      setNotice("API is offline. Start the FastAPI service to load and save agents.");
    } finally { setLoading(false); }
  }

  useEffect(() => { void loadAgents(); }, []);

  const filtered = useMemo(() => agents.filter(agent => {
    const matchesQuery = agent.name.toLowerCase().includes(query.toLowerCase()) ||
      agent.industry.toLowerCase().includes(query.toLowerCase());
    const matchesFilter = filter === "all" || agent.language === filter;
    return matchesQuery && matchesFilter;
  }), [agents, query, filter]);

  async function createAgent(event: React.FormEvent) {
    event.preventDefault();
    setSaving(true);
    try {
      const response = await fetch("/api/v1/agents", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form)
      });
      if (!response.ok) {
        const body = await response.json().catch(() => ({}));
        throw new Error(body.detail || "Could not create agent");
      }
      const created: Agent = await response.json();
      setAgents(current => [created, ...current]);
      setShowCreate(false);
      setForm({ name: "", description: "", language: "te-IN", industry: "general", system_prompt: starterPrompt });
      setNotice(`“${created.name}” is ready in your agent workspace.`);
      setApiOnline(true);
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "Something went wrong.");
    } finally { setSaving(false); }
  }

  const initials = (name: string) => name.split(" ").map(part => part[0]).join("").slice(0, 2).toUpperCase();

  return <div className="app-shell">
    <aside className={`sidebar ${mobileNav ? "sidebar-open" : ""}`}>
      <div className="brand">
        <div className="brand-mark"><AudioMark /></div>
        <div><strong>voice<span>ai</span></strong><small>UNIVERSAL PLATFORM</small></div>
        <button className="icon-btn mobile-close" onClick={() => setMobileNav(false)} aria-label="Close menu"><X size={18}/></button>
      </div>
      <div className="workspace-switch">
        <div className="workspace-avatar">E</div><div className="workspace-copy"><strong>My workspace</strong><span>Free workspace</span></div><ChevronDown size={15}/>
      </div>
      <div className="nav-label">WORKSPACE</div>
      <nav>
        <a className="nav-item active" href="#overview"><LayoutDashboard size={18}/>Overview</a>
        <a className="nav-item" href="#agents"><Bot size={18}/>AI Agents<span className="nav-count">{agents.length}</span></a>
        <a className="nav-item" href="#calls"><PhoneCall size={18}/>Calls</a>
        <a className="nav-item" href="#contacts"><Users size={18}/>Contacts</a>
        <a className="nav-item" href="#knowledge"><MessageSquareText size={18}/>Knowledge base</a>
      </nav>
      <div className="nav-label nav-label-spaced">MANAGE</div>
      <nav>
        <a className="nav-item" href="#usage"><Activity size={18}/>Usage & analytics</a>
        <a className="nav-item" href="#billing"><Wallet size={18}/>Billing</a>
        <a className="nav-item" href="#settings"><Settings2 size={18}/>Settings</a>
      </nav>
      <div className="sidebar-bottom">
        <div className="help-card"><div className="help-icon"><LifeBuoy size={17}/></div><strong>Need a hand?</strong><p>Explore guides and get your first agent live.</p><a href="#docs">Visit help center <ArrowUpRight size={13}/></a></div>
        <div className="profile-row"><div className="profile-avatar">ER</div><div className="profile-info"><strong>Workspace owner</strong><span>Administrator</span></div><MoreHorizontal size={18}/></div>
      </div>
    </aside>

    <main className="main-area" id="overview">
      <header className="topbar">
        <button className="icon-btn mobile-menu" onClick={() => setMobileNav(true)} aria-label="Open menu"><Menu/></button>
        <div className="breadcrumbs">Workspace <span>/</span> <strong>Overview</strong></div>
        <div className="top-actions"><div className={`connection-pill ${apiOnline ? "online" : "offline"}`}><i/>{apiOnline ? "API connected" : "API disconnected"}</div><button className="icon-btn" aria-label="Notifications"><Bell size={18}/><b className="notification-dot"/></button><div className="top-avatar">ER</div></div>
      </header>

      <div className="page-content">
        <section className="welcome-row">
          <div><div className="eyebrow"><Sparkles size={14}/> YOUR VOICE WORKSPACE</div><h1>Good to see you<span>.</span></h1><p>Build, manage and scale conversations with AI voice agents.</p></div>
          <button className="primary-btn" onClick={() => setShowCreate(true)}><Plus size={17}/> Create an agent</button>
        </section>

        <section className="stats-grid">
          <Stat icon={<Bot/>} label="Total agents" value={String(agents.length)} detail="Across your workspace" tone="violet"/>
          <Stat icon={<PhoneCall/>} label="Calls handled" value="—" detail="Call engine not connected yet" tone="blue"/>
          <Stat icon={<Clock3/>} label="Minutes used" value="—" detail="Usage metering coming next" tone="amber"/>
          <Stat icon={<Users/>} label="Contacts" value="—" detail="Contact hub coming next" tone="green"/>
        </section>

        <section className="content-grid">
          <div className="panel agents-panel" id="agents">
            <div className="panel-heading"><div><h2>Your AI agents</h2><p>Configure the assistants powering your conversations.</p></div><button className="secondary-btn" onClick={() => setShowCreate(true)}><Plus size={15}/> New agent</button></div>
            <div className="toolbar"><div className="search-box"><Search size={16}/><input value={query} onChange={e => setQuery(e.target.value)} placeholder="Search agents..." /></div><select value={filter} onChange={e => setFilter(e.target.value)} aria-label="Filter by language"><option value="all">All languages</option><option value="te-IN">Telugu</option><option value="hi-IN">Hindi</option><option value="en-IN">English</option></select></div>
            {loading ? <div className="empty-state"><div className="loader"/><strong>Loading your workspace</strong><span>Connecting to your agent service…</span></div> :
              filtered.length ? <div className="agent-list">{filtered.map(agent => <div className="agent-row" key={agent.id}><div className="agent-avatar">{initials(agent.name)}</div><div className="agent-main"><strong>{agent.name}</strong><span>{agent.description || `${agent.industry.replaceAll("-", " ")} assistant`}</span></div><span className="language-tag">{languages[agent.language]}</span><span className="status-tag"><i/>Draft</span><button className="icon-btn row-more" aria-label={`More options for ${agent.name}`}><MoreHorizontal size={18}/></button></div>)}</div> :
              <div className="empty-state"><div className="empty-illustration"><Bot size={28}/><Sparkles size={15}/></div><strong>{query || filter !== "all" ? "No matching agents" : "Your first agent starts here"}</strong><span>{query || filter !== "all" ? "Try another search or language filter." : "Create a multilingual assistant for your business in a few steps."}</span>{!query && filter === "all" && <button className="primary-btn small-btn" onClick={() => setShowCreate(true)}><Plus size={15}/> Create your first agent</button>}</div>}
            <div className="panel-footer"><span>Showing {filtered.length} of {agents.length} agents</span><button className="text-btn" onClick={loadAgents}>Refresh list <ArrowUpRight size={13}/></button></div>
          </div>

          <div className="right-column">
            <div className="panel quick-panel"><div className="panel-heading compact"><div><h2>Quick start</h2><p>Get your voice agent ready.</p></div><Zap size={18} className="heading-spark"/></div><div className="steps"><Step number="01" title="Create your agent" desc="Choose a language and use case." done={agents.length > 0}/><Step number="02" title="Configure its personality" desc="Give it instructions and context."/><Step number="03" title="Test a conversation" desc="Try it in your browser."/><Step number="04" title="Connect a phone number" desc="Go live when you're ready."/></div><div className="progress-line"><span style={{width: agents.length ? "25%" : "0%"}}/></div><div className="progress-caption">{agents.length ? "1 of 4 steps started" : "Your setup progress"}<span>{agents.length ? "25%" : "0%"}</span></div></div>
            <div className="language-card"><div className="language-orb"><Headphones size={21}/></div><div><strong>Made for multilingual conversations</strong><p>Start with Telugu, Hindi and English. More languages can be added through voice providers.</p><div className="language-chips"><span>తెలుగు</span><span>हिन्दी</span><span>English</span></div></div></div>
            <div className="security-note"><ShieldCheck size={16}/><span>Your workspace is in development mode. Authentication and production security controls are upcoming.</span></div>
          </div>
        </section>
        <footer className="footer"><span>Universal Voice AI <b>·</b> Development preview</span><span>Built for conversations that move business forward.</span></footer>
      </div>
    </main>

    {notice && <div className="toast" role="status"><span>{notice}</span><button onClick={() => setNotice("")} aria-label="Dismiss"><X size={15}/></button></div>}
    {showCreate && <div className="modal-backdrop" onMouseDown={e => { if (e.target === e.currentTarget) setShowCreate(false); }}><form className="create-modal" onSubmit={createAgent}>
      <div className="modal-header"><div><div className="eyebrow"><Sparkles size={13}/> AGENT STUDIO</div><h2>Create a new agent</h2><p>Set up the foundation for your AI voice assistant.</p></div><button type="button" className="icon-btn" onClick={() => setShowCreate(false)} aria-label="Close"><X/></button></div>
      <label>Agent name<input required minLength={2} maxLength={100} value={form.name} onChange={e => setForm({...form, name:e.target.value})} placeholder="e.g. Telugu Sales Assistant"/></label>
      <label>Description <span className="optional">Optional</span><input maxLength={500} value={form.description} onChange={e => setForm({...form, description:e.target.value})} placeholder="What should this agent help with?"/></label>
      <div className="form-two"><label>Primary language<select value={form.language} onChange={e => setForm({...form, language:e.target.value as Language})}><option value="te-IN">Telugu</option><option value="hi-IN">Hindi</option><option value="en-IN">English</option></select></label><label>Industry template<select value={form.industry} onChange={e => setForm({...form, industry:e.target.value})}>{templates.map(t => <option key={t} value={t}>{t.replaceAll("-", " ").replace(/\b\w/g, c => c.toUpperCase())}</option>)}</select></label></div>
      <label>Agent instructions<textarea rows={5} maxLength={8000} value={form.system_prompt} onChange={e => setForm({...form, system_prompt:e.target.value})}/><span className="field-hint">These instructions define how your agent should behave. Avoid including passwords or private credentials.</span></label>
      <div className="modal-actions"><button type="button" className="secondary-btn" onClick={() => setShowCreate(false)}>Cancel</button><button type="submit" className="primary-btn" disabled={saving || !apiOnline}>{saving ? "Creating…" : <><Plus size={16}/> Create agent</>}</button></div>
      {!apiOnline && <p className="form-warning">Start the API service before creating agents. Your form will remain available.</p>}
    </form></div>}
  </div>;
}

function Stat({icon,label,value,detail,tone}:{icon:React.ReactNode;label:string;value:string;detail:string;tone:string}) {
  return <div className="stat-card"><div className={`stat-icon ${tone}`}>{icon}</div><div className="stat-label">{label}</div><div className="stat-value">{value}</div><div className="stat-detail">{detail}</div></div>;
}
function Step({number,title,desc,done=false}:{number:string;title:string;desc:string;done?:boolean}) {
  return <div className={`step ${done ? "step-done" : ""}`}><div className="step-number">{done ? <Check size={14}/> : number}</div><div><strong>{title}</strong><span>{desc}</span></div></div>;
}
function AudioMark() {
  return <div className="audio-mark"><span/><span/><span/><span/><span/></div>;
}

export default App;
