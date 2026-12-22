import React, { useEffect, useMemo, useState } from 'react';
import {
  Sparkles,
  GitCompare,
  Workflow,
  Server,
  History as HistoryIcon,
  Zap,
  DollarSign,
  AlertTriangle,
  CheckCircle2,
  AlignLeft,
  Trash2,
} from 'lucide-react';

const DEFAULT_PROD_API = 'https://polygen-backend.onrender.com';
const API_BASE = (
  import.meta.env.VITE_API_URL || (import.meta.env.PROD ? DEFAULT_PROD_API : '')
).replace(/\/$/, '');

const DEFAULT_COMPARE = [
  { provider: 'groq', model: 'llama-3.3-70b-versatile' },
  { provider: 'openai', model: 'gpt-4o-mini' },
  { provider: 'gemini', model: 'gemini-3.5-flash-lite' },
];

export default function App() {
  const [tab, setTab] = useState('studio');
  const [providers, setProviders] = useState([]);
  const [modalities, setModalities] = useState({});
  const [modality, setModality] = useState('text');
  const [task, setTask] = useState('chat');
  const [provider, setProvider] = useState('auto');
  const [autoStrategy, setAutoStrategy] = useState('speed');
  const [models, setModels] = useState([]);
  const [modelSource, setModelSource] = useState('');
  const [model, setModel] = useState('');
  const [prompt, setPrompt] = useState(
    'Explain how PolyGen routes prompts across 12 AI providers with automatic cost/speed optimization and visible fallback handling.'
  );
  const [wordLimit, setWordLimit] = useState(100);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [summaryResult, setSummaryResult] = useState(null);

  // Compare mode
  const [compareResults, setCompareResults] = useState(null);
  const [compareTargets, setCompareTargets] = useState(DEFAULT_COMPARE);

  // Pipeline mode (Bonus)
  const [pipelineTranscript, setPipelineTranscript] = useState(
    'Design a futuristic floating solar city powered by clean AI-orchestrated energy grids with lush sky gardens and autonomous electric ferries gliding beneath golden sunset skies.'
  );
  const [pipelineResult, setPipelineResult] = useState(null);

  // History & connection state
  const [historyItems, setHistoryItems] = useState([]);
  const [apiError, setApiError] = useState('');
  const [loadingProviders, setLoadingProviders] = useState(true);

  const loadProviders = async () => {
    setLoadingProviders(true);
    setApiError('');
    try {
      const res = await fetch(`${API_BASE}/api/providers`);
      if (!res.ok) {
        throw new Error(`HTTP ${res.status} from ${API_BASE || '/api'}/api/providers`);
      }
      const d = await res.json();
      setProviders(Array.isArray(d.providers) ? d.providers : []);
      setModalities(d.modalities || {});
    } catch (err) {
      setApiError(`Failed to load providers from backend (${API_BASE || '/api'}): ${err.message}`);
    } finally {
      setLoadingProviders(false);
    }
  };

  useEffect(() => {
    loadProviders();
    loadHistory();
  }, []);

  const loadHistory = () => {
    fetch(`${API_BASE}/api/history`)
      .then((r) => r.json())
      .then((d) => setHistoryItems(d.items || []))
      .catch(() => {});
  };

  const tasksForModality = useMemo(() => modalities[modality] || [], [modalities, modality]);

  useEffect(() => {
    if (tasksForModality.length && !tasksForModality.some((t) => t.id === task)) {
      setTask(tasksForModality[0].id);
    }
  }, [modality, tasksForModality, task]);

  const providersForTask = useMemo(
    () => providers.filter((p) => p.tasks.includes(task)),
    [providers, task]
  );

  useEffect(() => {
    if (provider === 'auto') {
      setModels([]);
      setModel('');
      return;
    }
    fetch(`${API_BASE}/api/models/${provider}?task=${task}`)
      .then((r) => r.json())
      .then((d) => {
        const list = d.models || [];
        setModels(list);
        setModelSource(d.source || 'catalog');
        if (list.length) setModel(list[0].id);
        else setModel('');
      })
      .catch(() => {});
  }, [provider, task]);

  const handleRun = async () => {
    if (!prompt.trim()) return;
    setLoading(true);
    setSummaryResult(null);
    try {
      const res = await fetch(`${API_BASE}/api/run`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          provider,
          model,
          task,
          prompt,
          auto_strategy: autoStrategy,
        }),
      });
      const data = await res.json();
      setResult(data);
      loadHistory();
    } finally {
      setLoading(false);
    }
  };

  const handleSummarise = async (textToSummarise) => {
    if (!textToSummarise?.trim()) return;
    const res = await fetch(`${API_BASE}/api/summarise`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: textToSummarise, word_limit: Number(wordLimit) }),
    });
    const data = await res.json();
    setSummaryResult(data);
  };

  const handleCompare = async () => {
    if (!prompt.trim()) return;
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/api/compare`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ task, prompt, targets: compareTargets }),
      });
      const data = await res.json();
      setCompareResults(data.results || []);
      loadHistory();
    } finally {
      setLoading(false);
    }
  };

  const handlePipeline = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/api/pipeline`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          audio_transcript: pipelineTranscript,
          word_limit: Math.min(200, Math.max(25, Number(wordLimit))),
        }),
      });
      const data = await res.json();
      setPipelineResult(data);
    } finally {
      setLoading(false);
    }
  };

  const clearHistory = async () => {
    await fetch(`${API_BASE}/api/history`, { method: 'DELETE' });
    setHistoryItems([]);
  };

  const configuredCount = providers.filter((p) => p.configured).length;

  return (
    <div className="app">
      <header className="header">
        <div className="brand">
          <div className="brand-mark">P</div>
          <div>
            <h1>PolyGen</h1>
            <p>One Portal · Every Model · {providers.length || 12} Providers</p>
          </div>
        </div>

        <nav className="nav">
          {[
            { id: 'studio', label: 'Studio', icon: Sparkles },
            { id: 'compare', label: 'Compare', icon: GitCompare },
            { id: 'pipeline', label: 'Pipeline', icon: Workflow },
            { id: 'providers', label: 'Providers', icon: Server },
            { id: 'history', label: 'History', icon: HistoryIcon },
          ].map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              className={`nav-btn ${tab === id ? 'active' : ''}`}
              onClick={() => setTab(id)}
            >
              <Icon size={15} /> {label}
            </button>
          ))}
        </nav>

        <span className={`pill ${configuredCount > 0 ? 'green' : 'amber'}`}>
          <span className={`dot ${configuredCount > 0 ? 'green' : 'amber'}`} />
          {configuredCount}/{providers.length || 12} Live Keys
        </span>
      </header>

      {apiError && (
        <div className="banner" style={{ marginBottom: 16 }}>
          <AlertTriangle size={15} />
          <span>{apiError}</span>
          <button className="btn" style={{ marginLeft: 'auto', padding: '4px 10px' }} onClick={loadProviders}>
            Retry
          </button>
        </div>
      )}

      {/* STUDIO TAB */}
      {tab === 'studio' && (
        <div className="grid-2">
          <div className="card">
            <div className="card-title">Routing Controls</div>

            <div className="modality-tabs">
              {Object.keys(modalities).map((m) => (
                <button
                  key={m}
                  className={`mod-btn ${modality === m ? 'active' : ''}`}
                  onClick={() => setModality(m)}
                >
                  {m}
                </button>
              ))}
            </div>

            <div className="field">
              <label>Task</label>
              <select value={task} onChange={(e) => setTask(e.target.value)}>
                {tasksForModality.map((t) => (
                  <option key={t.id} value={t.id}>
                    {t.label}
                  </option>
                ))}
              </select>
            </div>

            <div className="field">
              <label>Provider</label>
              <select value={provider} onChange={(e) => setProvider(e.target.value)}>
                <option value="auto">Auto-Route (Smart Optimizer)</option>
                {providersForTask.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name} — {p.status}
                  </option>
                ))}
              </select>
            </div>

            {provider === 'auto' ? (
              <div className="field">
                <label>Optimization Goal</label>
                <div className="btn-row">
                  <button
                    className={`btn ${autoStrategy === 'speed' ? 'btn-primary' : ''}`}
                    style={{ flex: 1 }}
                    onClick={() => setAutoStrategy('speed')}
                  >
                    <Zap size={14} /> Fastest
                  </button>
                  <button
                    className={`btn ${autoStrategy === 'cost' ? 'btn-primary' : ''}`}
                    style={{ flex: 1 }}
                    onClick={() => setAutoStrategy('cost')}
                  >
                    <DollarSign size={14} /> Cheapest
                  </button>
                </div>
              </div>
            ) : (
              <div className="field">
                <label>
                  Model{' '}
                  {modelSource && (
                    <span className="pill cyan" style={{ marginLeft: 6 }}>
                      {modelSource === 'live_api' ? 'Live API' : 'Catalog'}
                    </span>
                  )}
                </label>
                <select value={model} onChange={(e) => setModel(e.target.value)}>
                  {models.map((m) => (
                    <option key={m.id} value={m.id}>
                      {m.name} ({m.id})
                    </option>
                  ))}
                </select>
              </div>
            )}

            <div className="field" style={{ marginTop: 18 }}>
              <label>
                Summarise Word Limit: <span className="mono">{wordLimit}</span> words (25–500)
              </label>
              <input
                type="range"
                min="25"
                max="500"
                step="5"
                value={wordLimit}
                onChange={(e) => setWordLimit(e.target.value)}
                style={{ width: '100%' }}
              />
            </div>
          </div>

          <div className="card">
            <div className="card-title">
              <span>Prompt Workspace</span>
              <span className="pill indigo">{modality.toUpperCase()} · {task}</span>
            </div>

            <div className="field">
              <textarea
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                placeholder="Enter your prompt here..."
              />
            </div>

            <div className="btn-row" style={{ marginBottom: 18 }}>
              <button className="btn btn-primary" onClick={handleRun} disabled={loading}>
                <Sparkles size={15} /> {loading ? 'Running...' : 'Run Prompt'}
              </button>
              <button className="btn" onClick={() => handleSummarise(prompt)}>
                <AlignLeft size={15} /> Summarise Input ({wordLimit}w)
              </button>
              <button
                className="btn"
                onClick={() => {
                  setTab('compare');
                  handleCompare();
                }}
              >
                <GitCompare size={15} /> Compare 3 Models
              </button>
            </div>

            {result && (
              <div>
                {result.fallback_used && (
                  <div className="banner">
                    <AlertTriangle size={15} />
                    <span>
                      <strong>Fallback visible:</strong> {result.fallback_from} → {result.fallback_reason}
                    </span>
                  </div>
                )}

                {result.auto_route_reason && (
                  <div style={{ marginBottom: 10 }}>
                    <span className="pill cyan">Smart Route: {result.auto_route_reason}</span>
                  </div>
                )}

                <div className="output-box">{result.output_text}</div>

                <div className="metrics-bar">
                  <div className="metric">
                    <div className="metric-label">Provider / Model</div>
                    <div className="metric-val">{result.provider_name} · {result.model}</div>
                  </div>
                  <div className="metric">
                    <div className="metric-label">Latency</div>
                    <div className="metric-val mono">{result.metrics.latency_ms} ms</div>
                  </div>
                  <div className="metric">
                    <div className="metric-label">Usage</div>
                    <div className="metric-val mono">
                      {result.metrics.units} {result.metrics.unit_label}
                    </div>
                  </div>
                  <div className="metric">
                    <div className="metric-label">Est. Cost</div>
                    <div className="metric-val mono">${result.metrics.estimated_cost_usd.toFixed(6)}</div>
                  </div>
                </div>

                <div className="btn-row" style={{ marginTop: 12 }}>
                  <button className="btn" onClick={() => handleSummarise(result.output_text)}>
                    <AlignLeft size={14} /> Summarise Output ({wordLimit}w)
                  </button>
                </div>
              </div>
            )}

            {summaryResult && (
              <div className="summary-box">
                <div className="card-title" style={{ marginBottom: 8, color: '#67e8f9' }}>
                  <span>One-Click Summary</span>
                  <span className="pill green">
                    <CheckCircle2 size={12} /> {summaryResult.word_count} / {summaryResult.target_words} words (±10% verified)
                  </span>
                </div>
                <p style={{ fontSize: 13.5 }}>{summaryResult.summary}</p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* COMPARE TAB */}
      {tab === 'compare' && (
        <div className="card">
          <div className="card-title">
            <span>Side-by-Side Compare Mode (3+ Models Simultaneously)</span>
            <span className="pill indigo">Latency · Tokens · Cost</span>
          </div>

          <div className="field">
            <textarea
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="Send one prompt to three models at once..."
              style={{ minHeight: 86 }}
            />
          </div>

          <div className="btn-row" style={{ marginBottom: 14 }}>
            {compareTargets.map((t, idx) => (
              <div key={idx} className="pill">
                Slot {idx + 1}: <strong>{t.provider}</strong> / <span className="mono">{t.model}</span>
              </div>
            ))}
            <button className="btn btn-primary" onClick={handleCompare} disabled={loading}>
              <GitCompare size={15} /> {loading ? 'Comparing...' : 'Run Comparison'}
            </button>
          </div>

          {compareResults && (
            <div className="compare-grid">
              {compareResults.map((r, i) => (
                <div key={i} className="card" style={{ background: 'rgba(7,9,15,0.75)' }}>
                  <div className="card-title" style={{ marginBottom: 10 }}>
                    <span>{r.provider_name}</span>
                    <div className="btn-row" style={{ gap: 6 }}>
                      {(r.badges || []).map((b) => (
                        <span key={b} className={`pill ${b === 'Fastest' ? 'cyan' : 'green'}`}>
                          {b}
                        </span>
                      ))}
                    </div>
                  </div>
                  <div className="mono" style={{ fontSize: 11, color: '#94a3b8', marginBottom: 10 }}>
                    {r.model}
                  </div>
                  <div className="output-box" style={{ minHeight: 130, fontSize: 13 }}>
                    {r.output_text}
                  </div>
                  <div className="metrics-bar">
                    <div className="metric" style={{ flex: 1 }}>
                      <div className="metric-label">Latency</div>
                      <div className="metric-val mono">{r.metrics.latency_ms} ms</div>
                    </div>
                    <div className="metric" style={{ flex: 1 }}>
                      <div className="metric-label">Cost</div>
                      <div className="metric-val mono">${r.metrics.estimated_cost_usd.toFixed(6)}</div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* PIPELINE TAB (BONUS) */}
      {tab === 'pipeline' && (
        <div className="card">
          <div className="card-title">
            <span>Bonus Chained Workflow: Speech → Summary → Image → Video</span>
            <span className="pill cyan">One-Click Pipeline</span>
          </div>

          <div className="field">
            <label>Input Speech Transcript</label>
            <textarea
              value={pipelineTranscript}
              onChange={(e) => setPipelineTranscript(e.target.value)}
              style={{ minHeight: 88 }}
            />
          </div>

          <button className="btn btn-primary" onClick={handlePipeline} disabled={loading}>
            <Workflow size={15} /> {loading ? 'Executing Chain...' : 'Run Chained Pipeline'}
          </button>

          {pipelineResult && (
            <div className="pipeline-steps">
              {pipelineResult.steps.map((s, idx) => (
                <div key={idx} className="step-card">
                  <div className="step-num">{idx + 1}</div>
                  <div style={{ flex: 1 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 6 }}>
                      <strong>{s.stage}</strong>
                      <span className="pill cyan">{s.provider} · {s.latency_ms} ms</span>
                    </div>
                    <p style={{ fontSize: 13.5, color: '#cbd5e1' }}>{s.output}</p>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* PROVIDERS TAB */}
      {tab === 'providers' && (
        <div className="card">
          <div className="card-title">
            <span>All 12 Integrated Providers</span>
            <span className="pill indigo">1 Adapter File + 1 Registry Entry</span>
          </div>

          <div className="provider-grid">
            {providers.map((p) => (
              <div key={p.id} className="card" style={{ background: 'rgba(7,9,15,0.72)' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                  <strong>{p.name}</strong>
                  <span className={`pill ${p.configured ? 'green' : 'amber'}`}>
                    <span className={`dot ${p.configured ? 'green' : 'amber'}`} />
                    {p.status}
                  </span>
                </div>
                <div style={{ fontSize: 11, color: '#94a3b8', marginBottom: 8 }}>{p.group}</div>
                <div className="mono" style={{ fontSize: 11, color: '#67e8f9', marginBottom: 10 }}>
                  {p.env_key}
                </div>
                <div className="btn-row" style={{ gap: 6 }}>
                  {p.modalities.map((m) => (
                    <span key={m} className="pill" style={{ textTransform: 'capitalize' }}>
                      {m}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* HISTORY TAB */}
      {tab === 'history' && (
        <div className="card">
          <div className="card-title">
            <span>Prompt & Output History ({historyItems.length})</span>
            <button className="btn" onClick={clearHistory}>
              <Trash2 size={14} /> Clear
            </button>
          </div>

          {historyItems.length === 0 ? (
            <p style={{ color: '#94a3b8', fontSize: 13 }}>No runs yet. Try Studio or Compare mode!</p>
          ) : (
            <div className="pipeline-steps">
              {historyItems.map((h) => (
                <div key={h.id} className="step-card" style={{ flexDirection: 'column', gap: 6 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span className="pill indigo">{h.mode.toUpperCase()} · {h.task} · {h.provider}</span>
                    <span className="mono" style={{ fontSize: 11, color: '#94a3b8' }}>
                      {h.timestamp} · {h.metrics?.latency_ms || 0} ms
                    </span>
                  </div>
                  <div style={{ fontSize: 13, fontWeight: 600 }}>{h.prompt}</div>
                  <div style={{ fontSize: 12.5, color: '#94a3b8' }}>{h.output}</div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
