import { useEffect, useState } from "react";
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { getMetrics } from "../services/api";

function Metric({ label, value }) {
  return (
    <div className="metric">
      <span>{label}</span>
      <strong>{value ?? "Evaluation Pending"}</strong>
    </div>
  );
}

function percent(value) {
  return typeof value === "number" ? `${(value * 100).toFixed(2)}%` : "Evaluation Pending";
}

function ConfusionMatrix({ matrix, label }) {
  if (!matrix) return <p>Evaluation Pending</p>;
  return (
    <div className="confusion-wrap">
      <p className="chart-caption">{label} — rows are actual, columns are predicted</p>
      <table className="confusion-matrix">
        <thead><tr><th></th><th>Legitimate</th><th>Scam</th></tr></thead>
        <tbody>
          <tr><th>Legitimate</th><td>{matrix.tn}</td><td>{matrix.fp}</td></tr>
          <tr><th>Scam</th><td>{matrix.fn}</td><td>{matrix.tp}</td></tr>
        </tbody>
      </table>
    </div>
  );
}

function EvaluationCharts({ title, report }) {
  const prPoints = report?.precision_recall_curve?.points || [];
  const calibrationPoints = report?.calibration?.bins?.map((point) => ({
    predicted: point.mean_predicted_probability,
    observed: point.fraction_positive,
    count: point.count,
  })) || [];
  const matrix = report?.frozen_validation_threshold;

  if (!report) {
    return <div className="panel"><h2>{title} evaluation details</h2><p>Evaluation Pending</p></div>;
  }

  return (
    <div className="panel chart-panel">
      <h2>{title} held-out evaluation</h2>
      <div className="chart-grid">
        <div>
          <h3>Precision-recall curve</h3>
          {prPoints.length ? (
            <ResponsiveContainer width="100%" height={250}>
              <LineChart data={prPoints}>
                <CartesianGrid stroke="#28465b" />
                <XAxis dataKey="recall" type="number" domain={[0, 1]} stroke="#a9bdc9" />
                <YAxis dataKey="precision" type="number" domain={[0, 1]} stroke="#a9bdc9" />
                <Tooltip />
                <Line dataKey="precision" stroke="#25c8b7" dot={false} isAnimationActive={false} />
              </LineChart>
            </ResponsiveContainer>
          ) : <p>Evaluation Pending</p>}
        </div>
        <div>
          <h3>Calibration bins</h3>
          {calibrationPoints.length ? (
            <ResponsiveContainer width="100%" height={250}>
              <LineChart data={calibrationPoints}>
                <CartesianGrid stroke="#28465b" />
                <XAxis dataKey="predicted" type="number" domain={[0, 1]} stroke="#a9bdc9" />
                <YAxis dataKey="observed" type="number" domain={[0, 1]} stroke="#a9bdc9" />
                <Tooltip />
                <Line dataKey="observed" stroke="#f4b85b" dot isAnimationActive={false} />
              </LineChart>
            </ResponsiveContainer>
          ) : <p>Evaluation Pending</p>}
          <p className="chart-caption">Observed positive rate by predicted-probability bin. Bin counts are in the tooltip.</p>
        </div>
      </div>
      <ConfusionMatrix matrix={matrix} label={title} />
    </div>
  );
}

export default function Performance() {
  const [metrics, setMetrics] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getMetrics().then(setMetrics).catch((requestError) => setError(requestError.message));
  }, []);

  const sms = metrics?.sms;
  const url = metrics?.url;
  const adversarial = metrics?.adversarial;
  const smsTest = sms?.held_out_test?.frozen_validation_threshold;

  return (
    <section>
      <div className="page-heading">
        <p className="eyebrow">Offline evaluation</p>
        <h1>Model Performance</h1>
        <p>Metrics come from executed training and evaluation reports. No fabricated scores are shown.</p>
      </div>
      {error && <div className="alert error" role="alert">{error}</div>}
      {!metrics && !error && <div className="panel pending">Loading evaluation results...</div>}
      {metrics && (
        <>
          <div className="metrics-grid">
            <Metric label="SMS PR-AUC" value={sms?.held_out_test ? percent(sms.held_out_test.pr_auc_trapezoidal) : "Evaluation Pending"} />
            <Metric label="SMS held-out recall" value={smsTest ? percent(smsTest.recall) : "Evaluation Pending"} />
            <Metric label="URL PR-AUC" value={url?.held_out_test ? percent(url.held_out_test.pr_auc_trapezoidal) : "Evaluation Pending"} />
            <Metric label="URL held-out recall" value={url?.held_out_test ? percent(url.held_out_test.frozen_validation_threshold.recall) : "Evaluation Pending"} />
          </div>

          <div className="panel table-panel">
            <h2>Baseline and candidate comparison</h2>
            <div className="table-scroll">
              <table>
                <thead>
                  <tr><th>Task</th><th>Model</th><th>Validation AP</th><th>Test AP</th><th>Test recall</th><th>Test FPR</th></tr>
                </thead>
                <tbody>
                  {["sms", "url"].flatMap((task) =>
                    (metrics[task]?.baseline_and_candidate_comparison || []).map((row) => (
                      <tr key={`${task}-${row.name}`}>
                        <td>{task.toUpperCase()}</td>
                        <td>{row.name}</td>
                        <td>{percent(row.validation_average_precision ?? row.average_precision)}</td>
                        <td>{percent(row.held_out_test?.average_precision)}</td>
                        <td>{percent(row.held_out_test?.frozen_validation_threshold?.recall)}</td>
                        <td>{percent(row.held_out_test?.frozen_validation_threshold?.false_positive_rate)}</td>
                      </tr>
                    )),
                  )}
                </tbody>
              </table>
            </div>
          </div>

          {sms?.status === "executed" && (
            <div className="panel split-grid">
              <div>
                <h2>SMS held-out test</h2>
                <p>Frozen validation threshold: {sms.validation.operating_threshold_95_recall.threshold.toFixed(6)}</p>
                <p>
                  Recall at frozen threshold: {percent(smsTest?.recall)}.
                  {smsTest?.recall < 0.95 ? " The 95% held-out target was not achieved." : " The 95% held-out target was achieved."}
                </p>
                <p>FPR: {percent(smsTest?.false_positive_rate)}; FNR: {percent(smsTest?.false_negative_rate)}.</p>
              </div>
              <div>
                <h2>Dataset sizes</h2>
                <p>Train {sms.dataset_sizes.train}; validation {sms.dataset_sizes.validation}; test {sms.dataset_sizes.test}</p>
              </div>
            </div>
          )}

          {url?.status === "executed" && (
            <div className="panel split-grid">
              <div>
                <h2>URL held-out test</h2>
                <p>Frozen validation threshold: {url.validation.operating_threshold_95_recall.threshold.toFixed(6)}</p>
                <p>
                  Recall at frozen threshold: {percent(url.held_out_test.frozen_validation_threshold.recall)}.
                  {url.held_out_test.frozen_validation_threshold.recall < 0.95 ? " The 95% held-out target was not achieved." : " The 95% held-out target was achieved."}
                </p>
                <p>
                  FPR: {percent(url.held_out_test.frozen_validation_threshold.false_positive_rate)};
                  FNR: {percent(url.held_out_test.frozen_validation_threshold.false_negative_rate)}.
                </p>
              </div>
              <div>
                <h2>Dataset sizes</h2>
                <p>Train {url.dataset_sizes.train}; validation {url.dataset_sizes.validation}; test {url.dataset_sizes.test}</p>
              </div>
            </div>
          )}

          <EvaluationCharts title="SMS" report={sms?.held_out_test} />
          <EvaluationCharts title="URL" report={url?.held_out_test} />

          {adversarial?.status === "executed" && (
            <div className="panel table-panel">
              <h2>Adversarial robustness</h2>
              <div className="table-scroll">
                <table>
                  <thead>
                    <tr><th>Transformation</th><th>Recall</th><th>FPR</th><th>PR-AUC</th></tr>
                  </thead>
                  <tbody>
                    {Object.entries(adversarial.sms?.adversarial_held_out_test || {}).map(([name, result]) => (
                      <tr key={name}>
                        <td>{name.replaceAll("_", " ")}</td>
                        <td>{percent(result.recall)}</td>
                        <td>{percent(result.false_positive_rate)}</td>
                        <td>{percent(result.pr_auc_trapezoidal)}</td>
                      </tr>
                    ))}
                    <tr>
                      <td>URL Unicode look-alikes</td>
                      <td>{percent(adversarial.url?.obfuscated_unicode_lookalike?.recall)}</td>
                      <td>{percent(adversarial.url?.obfuscated_unicode_lookalike?.false_positive_rate)}</td>
                      <td>{percent(adversarial.url?.obfuscated_unicode_lookalike?.pr_auc_trapezoidal)}</td>
                    </tr>
                  </tbody>
                </table>
              </div>
              {adversarial.sms?.legitimate_scam_keyword_examples && (
                <p>
                  Legitimate held-out messages containing bank/OTP/refund/KYC keywords:
                  {" "}{adversarial.sms.legitimate_scam_keyword_examples.false_positives} false positives
                  of {adversarial.sms.legitimate_scam_keyword_examples.count}.
                </p>
              )}
            </div>
          )}

          <div className="panel">
            <h2>Data leakage audit summary</h2>
            <p>SMS exact and near-duplicate overlap is empty across train, validation and test partitions.</p>
            <p>URL registrable-domain and exact URL overlap is empty across partitions.</p>
            <p>URL training uses raw-URL lexical features only. No webpage or network-derived feature is used.</p>
          </div>

          <div className="alert warning">
            Synthetic India-style evaluation and adversarial comparison remain pending until the user-authored
            dataset is completed and scripts are executed.
          </div>
        </>
      )}
    </section>
  );
}
