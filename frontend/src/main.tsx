import { StrictMode, useEffect, useState, type FormEvent } from 'react';
import { createRoot } from 'react-dom/client';
import { buildAssessmentPayload } from './assessmentPayload.mjs';
import { getStorageStatus, submitAssessment } from './assessmentRequest.mjs';
import { formatRetrievedAt } from './provenanceDisplay.mjs';
import './styles.css';

type Result = {
  claim: {
    id: string;
    statement: string;
    relationships: {
      evidence_id: string;
      claim_id: string;
      relationship: string;
    }[];
    status: string;
  };
  evidence: {
    id: string;
    summary: string;
    provenance: {
      source_title: string;
      source_uri: string;
      retrieved_at: string;
      locator?: string;
      source_version?: string;
      source_digest?: string;
      processing_context?: string;
    };
    status: string;
  }[];
  assessment: {
    status: string;
    outcome: string;
    uncertainty: string;
    rationale: string;
    assessed_evidence_ids: string[];
  };
  notice: string;
  storage: string;
  substantiation: string;
  example_status: string;
};

export function App() {
  const [statement, setStatement] = useState('');
  const [summary, setSummary] = useState('');
  const [title, setTitle] = useState('');
  const [uri, setUri] = useState('');
  const [retrievedAt, setRetrievedAt] = useState('');
  const [locator, setLocator] = useState('');
  const [secondSummary, setSecondSummary] = useState('');
  const [secondTitle, setSecondTitle] = useState('');
  const [secondUri, setSecondUri] = useState('');
  const [secondRetrievedAt, setSecondRetrievedAt] = useState('');
  const [secondRelationship, setSecondRelationship] = useState('contradicts');
  const [rationale, setRationale] = useState('');
  const [uncertainty, setUncertainty] = useState('not_estimated');
  const [outcome, setOutcome] = useState('insufficient_evidence');
  const [result, setResult] = useState<Result | null>(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [storageNotice, setStorageNotice] = useState(
    'Checking local storage mode…',
  );

  useEffect(() => {
    let active = true;
    void getStorageStatus().then((status) => {
      if (!active) return;
      if (!status) {
        setStorageNotice(
          'Storage mode is unavailable until the local API responds.',
        );
      } else if (status.storage === 'persistent_local_file') {
        setStorageNotice('Persistent local storage: ' + status.storage_notice);
      } else if (status.storage === 'temporary_request_only') {
        setStorageNotice(
          'Temporary state: ' +
            status.storage_notice +
            ' Refreshing the page or restarting the service loses the current displayed result.',
        );
      } else {
        setStorageNotice(
          'Storage mode is not recognized; do not assume records are temporary or persistent.',
        );
      }
    });
    return () => {
      active = false;
    };
  }, []);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError('');
    setResult(null);
    try {
      const payload = buildAssessmentPayload({
        statement,
        summary,
        title,
        uri,
        retrievedAt,
        locator,
        secondSummary,
        secondTitle,
        secondUri,
        secondRetrievedAt,
        secondRelationship,
        rationale,
        uncertainty,
        outcome,
      });
      const data = await submitAssessment(payload);
      setResult(data as Result);
    } catch (cause) {
      setError(
        cause instanceof Error
          ? cause.message
          : 'The assessment request could not be completed. Please try again.',
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="shell">
      <header>
        <p className="eyebrow">Local assessment workspace</p>
        <h1>Evidence-linked assessment</h1>
        <p className="notice">
          Educational and non-clinical use only. Recorded claims and evidence
          are not validated scientific or clinical conclusions.
        </p>
        <p className="temporary" role="status">
          {storageNotice}
        </p>
      </header>
      <form onSubmit={submit}>
        <h2>Claim and source</h2>
        <label>
          Claim statement
          <textarea
            value={statement}
            onChange={(e) => setStatement(e.target.value)}
            required
          />
        </label>
        <label>
          Evidence summary
          <textarea
            value={summary}
            onChange={(e) => setSummary(e.target.value)}
            required
          />
        </label>
        <label>
          Source title
          <input
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            required
          />
        </label>
        <label>
          Source URI
          <input
            type="url"
            value={uri}
            onChange={(e) => setUri(e.target.value)}
            placeholder="https://example.org/source"
            required
          />
        </label>
        <label>
          Retrieved at
          <input
            type="datetime-local"
            value={retrievedAt}
            onChange={(e) => setRetrievedAt(e.target.value)}
            required
          />
        </label>
        <label>
          Source locator (optional)
          <input value={locator} onChange={(e) => setLocator(e.target.value)} />
        </label>
        <h3>Second synthetic source (optional)</h3>
        <label>
          Second evidence summary
          <input
            value={secondSummary}
            onChange={(e) => setSecondSummary(e.target.value)}
          />
        </label>
        <label>
          Second source title
          <input
            value={secondTitle}
            onChange={(e) => setSecondTitle(e.target.value)}
          />
        </label>
        <label>
          Second source URI
          <input
            type="url"
            value={secondUri}
            onChange={(e) => setSecondUri(e.target.value)}
          />
        </label>
        <label>
          Second retrieved at
          <input
            type="datetime-local"
            value={secondRetrievedAt}
            onChange={(e) => setSecondRetrievedAt(e.target.value)}
          />
        </label>
        <label>
          Relationship
          <select
            value={secondRelationship}
            onChange={(e) => setSecondRelationship(e.target.value)}
          >
            <option value="contradicts">Contradicts</option>
            <option value="qualifies">Qualifies</option>
            <option value="supports">Supports</option>
          </select>
        </label>
        <p>
          Source version, digest, and processing context are absent unless
          supplied by an integrated source processing path; this form does not
          fabricate them.
        </p>
        <h2>Recorded assessment</h2>
        <label>
          Outcome
          <select value={outcome} onChange={(e) => setOutcome(e.target.value)}>
            <option value="insufficient_evidence">Insufficient evidence</option>
            <option value="supported">
              Supported (recorded assessment only)
            </option>
            <option value="not_supported">Not supported</option>
            <option value="mixed">Mixed</option>
          </select>
        </label>
        <label>
          Uncertainty
          <select
            value={uncertainty}
            onChange={(e) => setUncertainty(e.target.value)}
          >
            <option value="not_estimated">Not estimated</option>
            <option value="high">High</option>
            <option value="moderate">Moderate</option>
            <option value="low">Low</option>
          </select>
        </label>
        <label>
          Rationale
          <textarea
            value={rationale}
            onChange={(e) => setRationale(e.target.value)}
            required
          />
        </label>
        <button type="submit" disabled={busy}>
          {busy ? 'Submitting…' : 'Record assessment'}
        </button>
      </form>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      {result && (
        <section className="result" aria-label="Assessment result">
          <h2>Recorded result</h2>
          <p>{result.notice}</p>
          <p>
            <strong>Claim:</strong> {result.claim.statement} (
            {result.claim.status})
          </p>
          <p>
            <strong>Outcome:</strong> {result.assessment.outcome} ·{' '}
            <strong>Uncertainty:</strong> {result.assessment.uncertainty} ·{' '}
            <strong>Status:</strong> {result.assessment.status}
          </p>
          <p>
            <strong>Rationale:</strong> {result.assessment.rationale}
          </p>
          <p>
            <strong>Scientific substantiation:</strong> {result.substantiation}
          </p>
          <p>
            <strong>Example:</strong> {result.example_status}
          </p>
          <h3>Linked evidence</h3>
          <ul>
            {result.evidence
              .filter((item) =>
                result.claim.relationships.some(
                  (link) => link.evidence_id === item.id,
                ),
              )
              .map((item) => (
                <li key={item.id}>
                  <p>{item.summary}</p>
                  <p>
                    <strong>Relationship to claim:</strong>{' '}
                    {result.claim.relationships.find(
                      (link) => link.evidence_id === item.id,
                    )?.relationship ?? 'missing'}
                  </p>
                  <p>
                    <strong>Evidence status:</strong> {item.status}
                  </p>
                  <p>
                    {item.provenance.source_title} · Retrieved{' '}
                    {formatRetrievedAt(item.provenance.retrieved_at)}
                    {item.provenance.locator
                      ? ' · ' + item.provenance.locator
                      : ''}
                  </p>
                  <p>Source: {item.provenance.source_uri}</p>
                  {item.provenance.source_version && (
                    <p>Version: {item.provenance.source_version}</p>
                  )}
                  {item.provenance.source_digest && (
                    <p>Digest: {item.provenance.source_digest}</p>
                  )}
                  {item.provenance.processing_context && (
                    <p>
                      Processing context: {item.provenance.processing_context}
                    </p>
                  )}
                </li>
              ))}
          </ul>
        </section>
      )}
    </main>
  );
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
