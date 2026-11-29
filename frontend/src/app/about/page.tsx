import Link from "next/link";
import { ArrowLeft, ShieldCheck } from "lucide-react";

export default function AboutPage() {
  return <main className="simple-page"><Link href="/" className="back-link"><ArrowLeft size={15} /> Home</Link><div className="simple-card"><div className="feature-icon"><ShieldCheck size={20} /></div><span className="eyebrow">About IP-SAKTI Sahayak</span><h1>Useful guidance starts with honest limits.</h1><p>IP-SAKTI Sahayak is being built as a multilingual, source-cited assistant for preliminary questions about intellectual property, Ayurveda and related regulation.</p><p>Answers should distinguish jurisdictions, identify their sources and say when the available evidence is not enough. AI-generated translations are not official legal translations.</p><div className="disclaimer-box">Information provided by IP-SAKTI Sahayak is for preliminary educational and informational purposes only. It does not constitute legal advice or a binding regulatory determination.</div><Link href="/dashboard/chat" className="button button-dark">Go to workspace <ArrowLeft size={15} className="rotate-icon" /></Link></div></main>;
}
