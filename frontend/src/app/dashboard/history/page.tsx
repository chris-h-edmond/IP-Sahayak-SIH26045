"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ArrowUpRight, Clock3, MessageCircle } from "lucide-react";
import { api } from "@/services/api";

export default function HistoryPage() {
  const [items, setItems] = useState<Array<{ id: string; title: string; updated_at: string }> | null>(null);
  const [error, setError] = useState("");
  useEffect(() => { api.history().then(setItems).catch(reason => setError(reason.message)); }, []);
  return <div className="dashboard-content"><header className="topbar"><div><span className="breadcrumb">Workspace / Conversations</span><h1>Conversation history</h1></div></header><section className="history-panel"><div className="history-heading"><span className="topic-icon green"><Clock3 size={19} /></span><div><h2>Your conversations</h2><p>Previous questions stay available in your workspace.</p></div></div>{error && <p className="inline-error">{error}</p>}{items?.length === 0 && <div className="history-empty"><MessageCircle size={24} /><b>No saved conversations yet</b><span>Start a question and it will appear here.</span></div>}{items?.map(item => <Link className="history-row" href={`/dashboard/chat?conversation=${item.id}`} key={item.id}><span className="history-row-icon"><MessageCircle size={17} /></span><span><b>{item.title}</b><small>{new Date(item.updated_at).toLocaleString()}</small></span><ArrowUpRight size={16} /></Link>)}</section></div>;
}
