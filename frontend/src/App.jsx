
import { useEffect, useState } from "react";
import axios from "axios";
import {
  LayoutDashboard, Files, MessageSquare, History,
  Plus, Search, Trash2, Send, ExternalLink,
  BookOpen, Database, Layers, RefreshCw,
  Menu, X, Globe, FileText
} from "lucide-react";
import "./App.css";

// const API = "http://127.0.0.1:8000/api";

const API = "/api";

function App() {
  const [page, setPage] = useState("dashboard");
  const [documents, setDocuments] = useState([]);
  const [selectedDoc, setSelectedDoc] = useState(null);
  const [history, setHistory] = useState([]);
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [url, setUrl] = useState("");
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(false);
  const [asking, setAsking] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [mobileMenu, setMobileMenu] = useState(false);

  const totalChunks = documents.reduce(
    (sum, doc) => sum + (doc.total_chunks || 0), 0
  );

  async function fetchDocuments() {
    try {
      const response = await axios.get(`${API}/documents/`);
      setDocuments(response.data.documents || []);
    } catch {
      setError("Cannot connect to the backend. Make sure FastAPI is running.");
    }
  }

  useEffect(() => {
    fetchDocuments();
  }, []);

  function navigate(destination) {
    setPage(destination);
    setError("");
    setNotice("");
    setMobileMenu(false);
  }

  async function ingestDocument(e) {
    e.preventDefault();
    setLoading(true);
    setError("");
    setNotice("");

    try {
      const response = await axios.post(`${API}/documents/ingest`, {
        url: url.trim()
      });

      setNotice(`${response.data.title} was successfully added.`);
      setUrl("");
      await fetchDocuments();
      setPage("library");
    } catch (err) {
      setError(err.response?.data?.detail || "Document ingestion failed.");
    } finally {
      setLoading(false);
    }
  }

  async function openDocument(doc) {
    setSelectedDoc(doc);
    setMessages([]);
    setQuestion("");
    setError("");
    setPage("chat");

    try {
      const response = await axios.get(
        `${API}/documents/${doc.document_id}`
      );
      setSelectedDoc(response.data);
    } catch {
      setError("Could not load document details.");
    }
  }

  async function askQuestion(e) {
    e.preventDefault();
    if (!question.trim() || !selectedDoc) return;

    const currentQuestion = question.trim();
    setQuestion("");
    setAsking(true);
    setError("");

    setMessages(prev => [
      ...prev,
      { role: "user", content: currentQuestion }
    ]);

    try {
      const response = await axios.post(
        `${API}/documents/${selectedDoc.document_id}/ask`,
        { question: currentQuestion }
      );

      setMessages(prev => [
        ...prev,
        {
          role: "assistant",
          content: response.data.answer,
          sources: response.data.sources || []
        }
      ]);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to get an answer.");
    } finally {
      setAsking(false);
    }
  }

  async function loadHistory(doc) {
    setSelectedDoc(doc);
    setError("");

    try {
      const response = await axios.get(
        `${API}/documents/${doc.document_id}/history`
      );
      setHistory(response.data.history || []);
      setPage("history");
    } catch {
      setError("Could not load query history.");
    }
  }

  async function deleteDocument(doc) {
    if (!window.confirm(`Delete "${doc.title}" and its vector index?`)) return;

    try {
      await axios.delete(`${API}/documents/${doc.document_id}`);
      setNotice(`${doc.title} was deleted.`);
      if (selectedDoc?.document_id === doc.document_id) {
        setSelectedDoc(null);
      }
      await fetchDocuments();
    } catch (err) {
      setError(err.response?.data?.detail || "Deletion failed.");
    }
  }

  const filteredDocuments = documents.filter(doc =>
    `${doc.title} ${doc.source_url}`.toLowerCase().includes(search.toLowerCase())
  );

  const navigation = [
    { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
    { id: "library", label: "Document Library", icon: Files },
    { id: "chat", label: "RAG Chat", icon: MessageSquare },
    { id: "history", label: "Query History", icon: History }
  ];

  return (
    <div className="app-shell">
      {mobileMenu && (
        <div className="mobile-overlay" onClick={() => setMobileMenu(false)} />
      )}

      <aside className={`sidebar ${mobileMenu ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-icon"><BookOpen size={23} /></div>
          <div>
            <h2>WebRAG</h2>
            <span>Knowledge workspace</span>
          </div>
          <button className="mobile-close" onClick={() => setMobileMenu(false)}>
            <X size={20} />
          </button>
        </div>

        <div className="nav-label">WORKSPACE</div>
        <nav>
          {navigation.map(item => {
            const Icon = item.icon;
            return (
              <button
                key={item.id}
                className={`nav-item ${page === item.id ? "active" : ""}`}
                onClick={() => navigate(item.id)}
              >
                <Icon size={18} />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <div className="system-status">
            <span className="status-dot" />
            <div>
              <strong>Local AI Engine</strong>
              <small>Qwen · Ollama</small>
            </div>
          </div>
          <p>WebRAG v1.0 · Built with local AI</p>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <button className="menu-button" onClick={() => setMobileMenu(true)}>
            <Menu size={21} />
          </button>
          <div className="breadcrumb">WebRAG <span>/</span> {page}</div>
          <button className="refresh-button" onClick={fetchDocuments}>
            <RefreshCw size={16} /> Refresh
          </button>
        </header>

        <div className="page-content">
          {error && (
            <div className="alert alert-error">
              {error}
              <button onClick={() => setError("")}><X size={16} /></button>
            </div>
          )}
          {notice && (
            <div className="alert alert-success">
              {notice}
              <button onClick={() => setNotice("")}><X size={16} /></button>
            </div>
          )}

          {page === "dashboard" && (
            <>
              <div className="page-heading">
                <div>
                  <span className="eyebrow">OVERVIEW</span>
                  <h1>Your knowledge workspace</h1>
                  <p>Manage your documents and ask questions using local AI.</p>
                </div>
                <button className="primary-button" onClick={() => navigate("add")}>
                  <Plus size={17} /> Add document
                </button>
              </div>

              <div className="stats-grid">
                <Stat icon={Files} label="Total documents" value={documents.length} />
                <Stat icon={Layers} label="Total chunks" value={totalChunks} />
                <Stat icon={Database} label="Vector database" value="FAISS" />
                <Stat icon={MessageSquare} label="AI model" value="Qwen 2.5" />
              </div>

              <div className="section-heading">
                <div>
                  <h2>Recent documents</h2>
                  <p>Your recently available knowledge sources</p>
                </div>
                <button className="text-button" onClick={() => navigate("library")}>
                  View all <ExternalLink size={14} />
                </button>
              </div>

              <DocumentTable
                documents={documents.slice(0, 5)}
                onOpen={openDocument}
                onHistory={loadHistory}
                onDelete={deleteDocument}
              />

              <div className="quick-card">
                <div className="quick-icon"><Globe size={22} /></div>
                <div>
                  <h3>Turn web pages into knowledge</h3>
                  <p>Add a Wikipedia article and start asking questions about its content.</p>
                </div>
                <button className="secondary-button" onClick={() => navigate("add")}>
                  Add a source <Plus size={16} />
                </button>
              </div>
            </>
          )}

          {page === "add" && (
            <>
              <PageTitle eyebrow="INGESTION" title="Add a document"
                subtitle="Import a Wikipedia article into your local knowledge base." />
              <div className="form-card">
                <div className="form-icon"><Globe size={24} /></div>
                <h2>Import from the web</h2>
                <p>Paste a Wikipedia article URL. WebRAG will scrape, chunk, embed and index its content.</p>
                <form onSubmit={ingestDocument}>
                  <label>Wikipedia article URL</label>
                  <input
                    type="url"
                    placeholder="https://en.wikipedia.org/wiki/Deep_learning"
                    value={url}
                    onChange={e => setUrl(e.target.value)}
                    required
                  />
                  <button className="primary-button full-button" disabled={loading}>
                    {loading ? "Processing document..." : <><Plus size={17} /> Ingest document</>}
                  </button>
                </form>
                <div className="process-steps">
                  <span>01 Scrape</span><span>02 Chunk</span>
                  <span>03 Embed</span><span>04 Index</span>
                </div>
              </div>
            </>
          )}

          {page === "library" && (
            <>
              <PageTitle eyebrow="YOUR SOURCES" title="Document library"
                subtitle="Browse, search, and manage your indexed documents." />
              <div className="search-bar">
                <Search size={18} />
                <input placeholder="Search documents..." value={search}
                  onChange={e => setSearch(e.target.value)} />
              </div>
              <DocumentTable documents={filteredDocuments}
                onOpen={openDocument} onHistory={loadHistory}
                onDelete={deleteDocument} />
            </>
          )}

          {page === "chat" && (
            <>
              <PageTitle eyebrow="ASK YOUR KNOWLEDGE BASE" title="RAG Chat"
                subtitle="Ask questions grounded in your indexed document." />
              {!selectedDoc ? (
                <div className="empty-state">
                  <MessageSquare size={32} />
                  <h3>Select a document to start chatting</h3>
                  <p>Choose a document from your library.</p>
                  <button className="primary-button" onClick={() => navigate("library")}>
                    Open library
                  </button>
                </div>
              ) : (
                <div className="chat-card">
                  <div className="chat-document">
                    <div className="file-icon"><FileText size={20} /></div>
                    <div>
                      <strong>{selectedDoc.title}</strong>
                      <small>{selectedDoc.source_url}</small>
                    </div>
                    <span className="indexed-badge">Indexed</span>
                  </div>

                  <div className="chat-messages">
                    {messages.length === 0 && (
                      <div className="chat-welcome">
                        <div className="welcome-icon"><MessageSquare size={25} /></div>
                        <h3>Ask anything about this document</h3>
                        <p>Your answer will be generated using retrieved document context.</p>
                        <div className="suggestion" onClick={() => setQuestion("Summarize the main ideas of this document.")}>
                          Summarize the main ideas of this document.
                        </div>
                        <div className="suggestion" onClick={() => setQuestion("What are the most important concepts explained?")}>
                          What are the most important concepts explained?
                        </div>
                      </div>
                    )}

                    {messages.map((message, index) => (
                      <div className={`message ${message.role}`} key={index}>
                        <div className="message-role">
                          {message.role === "user" ? "You" : "WebRAG AI"}
                        </div>
                        <div className="message-content">{message.content}</div>
                        {message.sources?.length > 0 && (
                          <div className="sources">
                            <strong>Sources</strong>
                            {message.sources.map((source, i) => (
                              <div className="source-item" key={i}>
                                <span>{source.source_label || `S${i + 1}`}</span>
                                <div>
                                  <b>{source.section || source.document_title}</b>
                                  <small>{source.document_title}</small>
                                  {source.source_url && (
                                    <a href={source.source_url} target="_blank" rel="noreferrer">
                                      Open source <ExternalLink size={12} />
                                    </a>
                                  )}
                                </div>
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    ))}
                    {asking && <div className="thinking">WebRAG is thinking...</div>}
                  </div>

                  <form className="chat-input" onSubmit={askQuestion}>
                    <input value={question} onChange={e => setQuestion(e.target.value)}
                      placeholder="Ask a question about this document..." />
                    <button type="submit" disabled={asking || !question.trim()}>
                      <Send size={18} />
                    </button>
                  </form>
                </div>
              )}
            </>
          )}

          {page === "history" && (
            <>
              <PageTitle eyebrow="PAST CONVERSATIONS" title="Query history"
                subtitle={selectedDoc ? `Previous questions about ${selectedDoc.title}` : "Select a document to view its questions."} />
              {!selectedDoc ? (
                <div className="history-picker">
                  {documents.map(doc => (
                    <button key={doc.document_id} onClick={() => loadHistory(doc)}>
                      <FileText size={18} />
                      <span>{doc.title}</span>
                      <ExternalLink size={15} />
                    </button>
                  ))}
                </div>
              ) : history.length === 0 ? (
                <div className="empty-state">
                  <History size={30} />
                  <h3>No questions yet</h3>
                  <p>Questions asked about this document will appear here.</p>
                </div>
              ) : (
                <div className="history-list">
                  {history.map(item => (
                    <div className="history-card" key={item.id}>
                      <div className="history-question"><MessageSquare size={17} /><strong>{item.question}</strong></div>
                      <p>{item.answer}</p>
                      <small>{new Date(item.created_at + "Z").toLocaleString()}</small>
                    </div>
                  ))}
                </div>
              )}
            </>
          )}
        </div>
      </main>
    </div>
  );
}

function Stat({ icon: Icon, label, value }) {
  return (
    <div className="stat-card">
      <div className="stat-icon"><Icon size={20} /></div>
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function PageTitle({ eyebrow, title, subtitle }) {
  return (
    <div className="page-heading simple-heading">
      <div>
        <span className="eyebrow">{eyebrow}</span>
        <h1>{title}</h1>
        <p>{subtitle}</p>
      </div>
    </div>
  );
}

function DocumentTable({ documents, onOpen, onHistory, onDelete }) {
  if (!documents.length) {
    return (
      <div className="empty-state">
        <Files size={30} />
        <h3>No documents found</h3>
        <p>Add a Wikipedia article to get started.</p>
      </div>
    );
  }

  return (
    <div className="table-card">
      <div className="table-responsive">
        <table>
          <thead>
            <tr><th>DOCUMENT</th><th>CHUNKS</th><th>STATUS</th><th>ACTIONS</th></tr>
          </thead>
          <tbody>
            {documents.map(doc => (
              <tr key={doc.document_id}>
                <td>
                  <div className="document-name">
                    <div className="file-icon"><FileText size={18} /></div>
                    <div>
                      <strong>{doc.title}</strong>
                      <small>{doc.source_url}</small>
                    </div>
                  </div>
                </td>
                <td>{doc.total_chunks ?? 0}</td>
                <td><span className="status-badge">Indexed</span></td>
                <td>
                  <div className="table-actions">
                    <button title="Ask questions" onClick={() => onOpen(doc)}><MessageSquare size={16} /></button>
                    <button title="Query history" onClick={() => onHistory(doc)}><History size={16} /></button>
                    <button title="Delete" className="delete-action" onClick={() => onDelete(doc)}><Trash2 size={16} /></button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default App;
