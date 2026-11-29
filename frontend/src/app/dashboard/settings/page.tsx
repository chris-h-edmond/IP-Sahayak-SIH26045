"use client";

import { useEffect, useState } from "react";
import { CheckCircle2, CircleAlert, Database, Globe2, Languages } from "lucide-react";
import { api } from "@/services/api";

export default function SettingsPage() {
  const [health, setHealth] = useState<{ status: string; database: string } | null>(null);
  const [error, setError] = useState("");
  useEffect(() => { api.health().then(setHealth).catch(reason => setError(reason.message)); }, []);
  return <div className="dashboard-content"><header className="topbar"><div><span className="breadcrumb">Workspace / Settings</span><h1>Settings & system status</h1></div></header><section className="settings-card"><span className="eyebrow">YOUR PREFERENCES</span><h2>Language and jurisdiction</h2><p>Choose these in the chat before asking. Automatic mode follows the question and retrieved sources.</p><div className="settings-row"><Languages size={18} /><div><b>Answer language</b><span>Automatic · English · हिन्दी</span></div><span className="settings-managed">Set in chat</span></div><div className="settings-row"><Globe2 size={18} /><div><b>Jurisdiction</b><span>Automatic · India · International</span></div><span className="settings-managed">Set in chat</span></div></section><section className="settings-card"><span className="eyebrow">SERVICE AVAILABILITY</span><h2>Connected services</h2><p>Availability is checked from the backend; keys and database credentials are never shown here.</p><div className="settings-row"><Database size={18} /><div><b>PostgreSQL knowledge store</b><span>{health?.database ?? (error ? "Could not reach backend" : "Checking…")}</span></div>{health?.database === "connected" ? <CheckCircle2 className="connected" size={18} /> : health && <CircleAlert className="disconnected" size={18} />}</div>{health && <div className="settings-row"><span className={`status-dot ${health.status === "ok" ? "" : "status-dot-warning"}`} /><div><b>API status</b><span>{health.status}</span></div></div>}{error && <p className="inline-error">{error}</p>}</section></div>;
}
