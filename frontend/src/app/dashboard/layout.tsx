import Link from "next/link";
import { BookOpen, Clock3, Leaf, MessageCircle, Settings2, ShieldCheck } from "lucide-react";

const nav = [
  { href: "/dashboard", label: "Overview", icon: BookOpen },
  { href: "/dashboard/chat", label: "Ask Sahayak", icon: MessageCircle },
  { href: "/dashboard/formulation", label: "Formulation guide", icon: Leaf },
  { href: "/dashboard/history", label: "Conversations", icon: Clock3 },
  { href: "/dashboard/settings", label: "Settings", icon: Settings2 },
];

export default function DashboardLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <div className="app-shell"><aside className="sidebar"><Link className="brand sidebar-brand" href="/"><span className="brand-mark"><Leaf size={18} /></span><span>IP-SAKTI <b>Sahayak</b></span></Link><div className="side-caption">WORKSPACE</div><nav className="side-nav">{nav.map(({ href, label, icon: Icon }) => <Link href={href} className="side-link" key={href}><Icon size={17} strokeWidth={1.8} />{label}</Link>)}</nav><div className="sidebar-bottom"><div className="side-status"><span className="status-dot" /><span>Evidence-led guidance</span></div><div className="sidebar-disclaimer"><ShieldCheck size={15} /><span>Preliminary educational information only.</span></div></div></aside><main className="dashboard-main">{children}</main></div>;
}
