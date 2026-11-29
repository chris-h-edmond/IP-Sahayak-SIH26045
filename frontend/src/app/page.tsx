import Link from "next/link";
import { ArrowRight, BookOpen, Globe2, Leaf, ShieldCheck, Sparkles } from "lucide-react";

const features = [
  { icon: BookOpen, title: "Grounded in source material", copy: "Answers are designed around legal texts, regulations and clearly identified references." },
  { icon: Globe2, title: "India and international", copy: "Keep domestic law, treaty provisions and guidance in their proper context." },
  { icon: Leaf, title: "Built for Ayurveda", copy: "Explore formulation and Ayurveda Aahara questions with careful uncertainty handling." },
];

export default function HomePage() {
  return <main className="landing min-h-screen">
    <nav className="landing-nav"><Link className="brand" href="/"><span className="brand-mark"><Leaf size={19} /></span><span>IP-SAKTI <b>Sahayak</b></span></Link><div className="landing-nav-links"><Link href="/about">About</Link><Link href="/dashboard/chat" className="button button-dark button-small">Open workspace <ArrowRight size={15} /></Link></div></nav>
    <section className="hero-wrap">
      <div className="hero-copy"><div className="eyebrow"><Sparkles size={14} /> A clearer way through complex rules</div><h1>Knowledge for<br /><em>what comes next.</em></h1><p className="hero-lede">Explore intellectual property, Ayurveda and regulatory questions with guidance that stays close to its sources.</p><div className="hero-actions"><Link href="/dashboard/chat" className="button button-dark">Start a conversation <ArrowRight size={16} /></Link><Link href="/about" className="button button-light">How it works</Link></div><div className="hero-note"><ShieldCheck size={16} /><span>Preliminary educational guidance, with room for uncertainty.</span></div></div>
      <div className="hero-visual"><div className="orbit orbit-one" /><div className="orbit orbit-two" /><div className="hero-leaf"><Leaf size={76} strokeWidth={1.2} /></div><div className="floating-card card-top"><span className="card-label">KNOWLEDGE BASE</span><div className="card-stat">Indian law <span>+</span> global frameworks</div><div className="mini-bars"><i /><i /><i /><i /><i /></div></div><div className="floating-card card-bottom"><div className="source-icon"><BookOpen size={17} /></div><div><b>Evidence first</b><small>Sources stay in view</small></div><span className="source-check">✓</span></div><span className="visual-caption">A thoughtful companion for complex questions</span></div>
    </section>
    <section className="feature-section"><div className="section-heading"><span className="eyebrow">A focused starting point</span><h2>Clarity, with context.</h2><p>One workspace for the questions that cross law, knowledge and practice.</p></div><div className="feature-grid">{features.map(({ icon: Icon, title, copy }, index) => <article className="feature-card" key={title}><div className="feature-number">0{index + 1}</div><div className="feature-icon"><Icon size={20} /></div><h3>{title}</h3><p>{copy}</p></article>)}</div></section>
    <footer className="landing-footer"><Link className="brand" href="/"><span className="brand-mark"><Leaf size={17} /></span><span>IP-SAKTI <b>Sahayak</b></span></Link><p>Information is preliminary and educational, not legal advice.</p><Link href="/dashboard/chat">Enter workspace <ArrowRight size={14} /></Link></footer>
  </main>;
}
