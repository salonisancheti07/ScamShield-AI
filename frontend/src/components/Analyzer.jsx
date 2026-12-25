import { useState } from "react";
import { LoaderCircle, ScanSearch, Trash2 } from "lucide-react";
import { analyzeText, analyzeUrl } from "../services/api";

function Gauge({ score, level }) {
  const tone = level === "High" ? "high" : level === "Medium" ? "medium" : "low";
  return (
    <div className={`gauge ${tone}`} aria-label={`Risk score ${score} out of 100`}>
      <div>
        <strong>{score}</strong>
        <span>/100</span>
      </div>
      <b>{level} risk</b>
    </div>
  );
}

export default function Analyzer({ kind, title, description, placeholder, isUrl = false }) {
  const [text, setText] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    if (!text.trim()) {
      setError("Enter text or a URL before analysis.");
      return;
    }
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const data = isUrl ? await analyzeUrl(text) : await analyzeText(kind, text);
      setResult(data);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }

  function clear() {
    setText("");
    setResult(null);
    setError("");
  }

  return (
    <section className="analyzer-page">
      <div className="page-heading">
        <p className="eyebrow">Interactive triage</p>
        <h1>{title}</h1>
        <p>{description}</p>
      </div>
      <div className="analyzer-grid">
        <form className="panel input-panel" onSubmit={submit}>
          <label htmlFor={`${kind}-input`}>Enter {isUrl ? "URL" : "message"}</label>
          <textarea
            id={`${kind}-input`}
            value={text}
            maxLength={isUrl ? 2048 : 5000}
            onChange={(event) => setText(event.target.value)}
            placeholder={placeholder}
          />
          {error && <div className="alert error" role="alert">{error}</div>}
          <div className="button-row">
            <button className="primary" type="submit" disabled={loading}>
              {loading ? <LoaderCircle className="spin" size={18} /> : <ScanSearch size={18} />}
              {loading ? "Analyzing..." : "Analyze"}
            </button>
            <button className="secondary" type="button" onClick={clear}>
              <Trash2 size={18} /> Clear
            </button>
          </div>
        </form>
        <div className="panel result-panel" aria-live="polite">
          {!result ? (
            <div className="empty-result">
              <ScanSearch size={36} />
              <p>Analysis results will appear here.</p>
            </div>
          ) : (
            <>
              <Gauge score={result.risk_score} level={result.risk_level} />
              <div className="result-section">
                <span>Scam category</span>
                <strong>{result.scam_category?.replaceAll("_", " ") || "unknown"}</strong>
              </div>
              {result.uncertainty?.level === "needs_review" && (
                <div className="alert warning">{result.uncertainty.message}</div>
              )}
              {result.suspicious_phrases?.length > 0 && (
                <div className="result-section">
                  <span>Influential evidence</span>
                  <div className="chips">
                    {result.suspicious_phrases.slice(0, 8).map((item, index) => (
                      <span className="chip" key={`${item.feature || item.category}-${index}`}>
                        {item.feature || item.matched_text || item.category}
                      </span>
                    ))}
                  </div>
                </div>
              )}
              {result.lexical_warning_indicators?.length > 0 && (
                <div className="result-section">
                  <span>URL warning indicators</span>
                  <div className="chips">
                    {result.lexical_warning_indicators.map((item, index) => (
                      <span className="chip" key={`${item.feature}-${index}`}>
                        {item.feature.replaceAll("_", " ")}
                      </span>
                    ))}
                  </div>
                </div>
              )}
              {result.url && <div className="url-display">{result.url}</div>}
              {result.url_results?.length > 0 && (
                <div className="result-section">
                  <span>URLs found</span>
                  {result.url_results.map((item) => (
                    <div className="url-display" key={item.url}>{item.url}</div>
                  ))}
                </div>
              )}
              <div className="result-section">
                <span>Safe actions</span>
                <ul>
                  {result.safe_actions?.map((action) => <li key={action}>{action}</li>)}
                </ul>
              </div>
              <p className="disclaimer">{result.disclaimer}</p>
              {result.whatsapp_training_disclosure && (
                <div className="alert warning">{result.whatsapp_training_disclosure}</div>
              )}
              {result.model_explanation?.note && (
                <p className="method-note">{result.model_explanation.note}</p>
              )}
            </>
          )}
        </div>
      </div>
    </section>
  );
}
