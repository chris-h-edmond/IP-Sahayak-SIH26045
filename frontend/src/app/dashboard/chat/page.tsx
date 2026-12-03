"use client";

import { FormEvent, Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { ArrowUp, BookOpen, Check, ChevronDown, ExternalLink, Globe2, Languages, Leaf, LoaderCircle, Plus, ShieldAlert, Sparkles } from "lucide-react";
import { api } from "@/services/api";
import type { Citation, ChatResponse, Jurisdiction, Language } from "@/types/api";
import { Button } from "@/components/ui/button";

const suggestions = ["Can traditional knowledge be patented in India?", "What does access and benefit sharing mean?", "How is Ayurveda Aahara defined?"];

function CitationCard({ citation }: { citation: Citation }) {
  const [expanded, setExpanded] = useState(false);
  return <article className="citation-card"><button type="button" className="citation-head" onClick={() => setExpanded(!expanded)}><span className="citation-index">{citation.citation_id}</span><span className="citation-title-wrap"><b>{citation.document_name}</b><small>{citation.provision || "Source passage"}{citation.page_start ? ` · p. ${citation.page_start}${citation.page_end && citation.page_end !== citation.page_start ? `–${citation.page_end}` : ""}` : ""}</small></span><ChevronDown size={16} className={expanded ? "chevron-open" : ""} /></button>{expanded && <div className="citation-detail"><p>{citation.excerpt}</p><div className="citation-meta"><span>{citation.authority || "Authority not verified"}</span><span>{citation.version_date || "Version date not recorded"}</span><span className="review-pill">{citation.citation_status}</span></div>{citation.source_url && <a href={citation.source_url} target="_blank" rel="noreferrer">Open source <ExternalLink size={13} /></a>}<small className="chunk-id">Chunk {citation.chunk_id}</small></div>}</article>;
}

function AnswerTurn({ question, response }: { question: string; response: ChatResponse }) {
  return <div className="answer-stack"><div className="user-question"><span className="user-avatar">Y</span><div><small>YOUR QUESTION</small><p>{question}</p></div></div><article className="answer-card"><div className="answer-top"><span className="assistant-avatar"><Sparkles size={16} /></span><div><b>Sahayak</b><small>{response.topic.replaceAll("_", " ")} · {response.jurisdiction} · {response.language}</small></div><span className={`evidence-status status-${response.evidence_status.toLowerCase()}`}><span />{response.evidence_status.replaceAll("_", " ")}</span></div><div className="answer-body">{response.answer.split("\n").map((line, index) => line ? <p key={index}>{line}</p> : <br key={index} />)}</div>{response.citations.length > 0 && <div className="citation-section"><div className="citation-section-title"><BookOpen size={15} /><b>Sources to inspect</b><span>{response.citations.length}</span></div>{response.citations.map(c => <CitationCard key={c.citation_id} citation={c} />)}</div>}<div className="answer-disclaimer"><ShieldAlert size={14} /><span>{response.disclaimer}</span></div><div className="answer-actions"><span><Check size={14} /> {response.abstained ? "Uncertainty shown" : "Evidence retrieved"}</span><button onClick={() => navigator.clipboard?.writeText(response.answer)}>Copy answer</button></div></article></div>;
}

export default function ChatPage() {
  return <Suspense fallback={<div className="dashboard-content">Loading conversation…</div>}><ChatExperience /></Suspense>;
}

function ChatExperience() {
  const searchParams = useSearchParams();
  const [question, setQuestion] = useState(() => searchParams.get("q") ?? "");
  const [jurisdiction, setJurisdiction] = useState<Jurisdiction>("AUTO");
  const [language, setLanguage] = useState<Language>("AUTO");
  const [conversationId, setConversationId] = useState<string | null>(() => {
    if (typeof window === "undefined") return searchParams.get("conversation");
    return searchParams.get("conversation") || window.sessionStorage.getItem("ipsakti-conversation");
  });
  const [turns, setTurns] = useState<Array<{ question: string; response: ChatResponse }>>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const saved = searchParams.get("conversation") || window.sessionStorage.getItem("ipsakti-conversation");
    if (saved) {
      void api.conversation(saved).then(data => {
        let pending: string | null = null;
        const restored: Array<{ question: string; response: ChatResponse }> = [];
        for (const message of data.messages) {
          if (message.role === "user") pending = message.content;
          if (message.role === "assistant" && pending) {
            restored.push({ question: pending, response: { conversation_id: saved, message_id: message.id, answer: message.content, jurisdiction: "AUTO", language: "AUTO", topic: "GENERAL", evidence_status: message.evidence_status ?? "INSUFFICIENT_EVIDENCE", citations: message.citations ?? [], abstained: (message.evidence_status ?? "").includes("INSUFFICIENT") || (message.evidence_status ?? "").includes("UNVERIFIED"), disclaimer: "Information provided by IP-SAKTI Sahayak is for preliminary educational and informational purposes only. It does not constitute legal advice or a binding regulatory determination." } });
            pending = null;
          }
        }
        setTurns(restored);
      }).catch(() => setError("This saved conversation could not be loaded."));
    }
  }, [searchParams]);

  async function send(event?: FormEvent, override?: string) {
    event?.preventDefault();
    const message = (override ?? question).trim();
    if (!message || loading) return;
    setLoading(true); setError("");
    try {
      const result = await api.chat({ conversation_id: conversationId, message, jurisdiction, language });
      setTurns(previous => [...previous, { question: message, response: result }]); setConversationId(result.conversation_id); window.sessionStorage.setItem("ipsakti-conversation", result.conversation_id); setQuestion("");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "The assistant could not be reached.");
    } finally { setLoading(false); }
  }

  function startNew() { setConversationId(null); setTurns([]); setQuestion(""); setError(""); window.sessionStorage.removeItem("ipsakti-conversation"); }

  return <div className="dashboard-content chat-page"><header className="topbar"><div><span className="breadcrumb">Workspace / Ask Sahayak</span><h1>Ask Sahayak</h1></div><Button variant="secondary" size="small" onClick={startNew}><Plus size={15} /> New conversation</Button></header><div className="chat-controls"><label><Globe2 size={15} /><span>Jurisdiction</span><select value={jurisdiction} onChange={e => setJurisdiction(e.target.value as Jurisdiction)}><option value="AUTO">Automatic</option><option value="INDIA">India</option><option value="INTERNATIONAL">International</option></select></label><label><Languages size={15} /><span>Language</span><select value={language} onChange={e => setLanguage(e.target.value as Language)}><option value="AUTO">Automatic</option><option value="ENGLISH">English</option><option value="HINDI">हिन्दी</option></select></label><span className="control-note"><ShieldAlert size={14} /> Sources and version status are shown with each answer</span></div><section className={`conversation-area ${turns.length > 0 || loading || error ? "has-answer" : ""}`}>
    {turns.length === 0 && !loading && !error && <div className="chat-welcome"><div className="chat-welcome-icon"><Leaf size={26} /></div><span className="eyebrow">A GOOD PLACE TO START</span><h2>What are you trying to understand?</h2><p>Ask a question about intellectual property, Ayurveda, or a regulatory framework.</p><div className="prompt-chips">{suggestions.map(text => <button key={text} onClick={() => send(undefined, text)}>{text}<ArrowUp size={13} /></button>)}</div></div>}
    {turns.map((turn, index) => <AnswerTurn key={`${turn.response.message_id}-${index}`} question={turn.question} response={turn.response} />)}
    {loading && <div className="loading-state"><span className="assistant-avatar"><Sparkles size={16} /></span><div><b>Looking through the available evidence</b><p>Checking sources and jurisdiction...</p></div><LoaderCircle size={18} className="spin" /></div>}
    {error && <div className="error-panel"><ShieldAlert size={19} /><div><b>We couldn’t complete that request.</b><p>{error}</p><small>No legal answer was generated.</small></div></div>}
    </section><form className="composer" onSubmit={send}><textarea aria-label="Your question" value={question} onChange={e => setQuestion(e.target.value)} placeholder="Ask a question about IP, Ayurveda or regulation..." rows={2} onKeyDown={e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); void send(); } }} /><div className="composer-bottom"><span><Leaf size={13} /> Sahayak can make mistakes. Check the cited source.</span><button className="send-button" disabled={!question.trim() || loading} aria-label="Send question"><ArrowUp size={17} /></button></div></form><p className="legal-disclaimer">Information provided by IP-SAKTI Sahayak is for preliminary educational and informational purposes only. It does not constitute legal advice or a binding regulatory determination.</p></div>;
}
