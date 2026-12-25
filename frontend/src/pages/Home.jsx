import { Link } from "react-router-dom";
import { MessageSquareText, Link2, ScanText, ArrowRight } from "lucide-react";

const analyzers = [
  {
    to: "/sms",
    icon: MessageSquareText,
    title: "SMS Analyzer",
    text: "Screen suspicious text messages for spam and scam indicators.",
  },
  {
    to: "/whatsapp",
    icon: ScanText,
    title: "WhatsApp Analyzer",
    text: "Apply the trained SMS pipeline to WhatsApp text.",
  },
  {
    to: "/url",
    icon: Link2,
    title: "URL Scanner",
    text: "Check pre-click URL features without opening or fetching links.",
  },
];

export default function Home() {
  return (
    <section className="home-page">
      <div className="hero">
        <div>
          <p className="eyebrow">Cybersecurity triage</p>
          <h1>Think before you click.</h1>
          <p className="hero-copy">
            ScamShield AI combines explainable machine-learning scores with
            transparent scam-category rules for preliminary SMS, WhatsApp and
            URL screening.
          </p>
          <Link className="primary hero-button" to="/sms">
            Start an analysis <ArrowRight size={18} />
          </Link>
        </div>
        <div className="hero-visual" aria-label="ScamShield screening preview">
          <div className="shield-grid">Shield</div>
          <div className="mini-card">
            <span>Screening result</span>
            <strong>Evidence-based triage</strong>
          </div>
        </div>
      </div>

      <div className="section-heading">
        <p className="eyebrow">Choose a channel</p>
        <h2>Analyze where the message appears</h2>
      </div>
      <div className="card-grid">
        {analyzers.map(({ to, icon: Icon, title, text }) => (
          <Link className="analyzer-card" to={to} key={to}>
            <Icon size={28} />
            <h3>{title}</h3>
            <p>{text}</p>
            <span>Open analyzer <ArrowRight size={16} /></span>
          </Link>
        ))}
      </div>

      <div className="how-grid">
        <article><b>1</b><h3>Submit text</h3><p>Paste a message or URL; content is not stored.</p></article>
        <article><b>2</b><h3>Screen it</h3><p>The backend derives model scores and transparent indicators.</p></article>
        <article><b>3</b><h3>Review safely</h3><p>Use context-specific actions and verify independently.</p></article>
      </div>

      <div className="alert warning">
        ScamShield provides preliminary screening only. A low score is not a guarantee of safety.
        Never share OTPs, UPI PINs, passwords or payment details based on a message.
      </div>
    </section>
  );
}
