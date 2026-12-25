export default function Limitations() {
  return (
    <section>
      <div className="page-heading">
        <p className="eyebrow">Responsible use</p>
        <h1>Limitations and Model Card</h1>
        <p>Read the scope and known limitations before interpreting a screening result.</p>
      </div>
      <div className="docs-grid">
        <article className="panel">
          <h2>Intended use</h2>
          <p>Preliminary screening of SMS, WhatsApp text and URLs for potentially suspicious content.</p>
        </article>
        <article className="panel">
          <h2>Out-of-scope use</h2>
          <p>Not for standalone fraud determinations, criminal investigations or guaranteed safety decisions.</p>
        </article>
        <article className="panel">
          <h2>Dataset sources</h2>
          <ul>
            <li>UCI SMS Spam Collection</li>
            <li>UCI PhiUSIIL Phishing URL Dataset</li>
            <li>Tranco top-domain list</li>
          </ul>
        </article>
        <article className="panel">
          <h2>Architecture</h2>
          <p>SMS: combined word and character TF-IDF with logistic regression.</p>
          <p>URL: Random Forest on raw-URL lexical features.</p>
        </article>
        <article className="panel">
          <h2>Known limitations</h2>
          <ul>
            <li>WhatsApp-specific training data is unavailable.</li>
            <li>Hindi and Hinglish support is not established by the current standard SMS dataset.</li>
            <li>Popular domains are noisy benign examples, not guarantees of safety.</li>
            <li>Held-out 95% recall targets were not achieved with frozen thresholds.</li>
          </ul>
        </article>
        <article className="panel">
          <h2>Privacy</h2>
          <p>Submitted text is processed in memory and is not stored by the application. Avoid entering real credentials or personal data.</p>
        </article>
        <article className="panel">
          <h2>AI-use disclosure</h2>
          <p>AI assistance was used to generate and review project code and documentation. Training, final metrics and data files come from executed project scripts. The student author is responsible for reviewing all outputs and manually authoring the synthetic evaluation dataset.</p>
        </article>
        <article className="panel">
          <h2>Failure cases</h2>
          <p>Misspellings, obfuscation, language shifts, unknown domains and ambiguous legitimate messages can cause incorrect triage. Always verify independently.</p>
        </article>
      </div>
    </section>
  );
}
