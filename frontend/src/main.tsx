import { StrictMode, useEffect, useState, type FormEvent } from 'react';
import { createRoot } from 'react-dom/client';
import { buildAssessmentPayload } from './assessmentPayload.mjs';
import {
  getStorageStatus,
  registerLocalSource,
  searchLocalSource,
  searchRegisteredSource,
  submitAssessment,
} from './assessmentRequest.mjs';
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
      source_locator?: string;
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
    supersedes_evidence_id?: string | null;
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

type SourceSearchResult = {
  source: {
    source_id: string;
    version: string;
    sha256: string;
    acquired_at?: string;
    byte_size: number;
    parser_version: string;
    chunk_count: number;
  };
  retrieval: {
    method_version: string;
    query: string;
    retrieved_at: string;
    hits: {
      chunk_id: string;
      source_id: string;
      source_version: string;
      source_sha256: string;
      parser_version: string;
      locator: string;
      text: string;
      matched_terms: string[];
    }[];
    limitation: string;
  };
  storage?: 'request_only';
  retention?: 'process_memory' | 'persistent_local_file';
  evidence_status: 'not_qualified';
};

export function App() {
  const [statement, setStatement] = useState('');
  const [summary, setSummary] = useState('');
  const [title, setTitle] = useState('');
  const [uri, setUri] = useState('');
  const [retrievedAt, setRetrievedAt] = useState('');
  const [locator, setLocator] = useState('');
  const [sourceVersion, setSourceVersion] = useState('');
  const [sourceDigest, setSourceDigest] = useState('');
  const [processingContext, setProcessingContext] = useState('');
  const [secondSummary, setSecondSummary] = useState('');
  const [secondTitle, setSecondTitle] = useState('');
  const [secondUri, setSecondUri] = useState('');
  const [secondRetrievedAt, setSecondRetrievedAt] = useState('');
  const [secondSourceVersion, setSecondSourceVersion] = useState('');
  const [secondSourceDigest, setSecondSourceDigest] = useState('');
  const [secondProcessingContext, setSecondProcessingContext] = useState('');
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
  const [sourceText, setSourceText] = useState('');
  const [sourceId, setSourceId] = useState('local:demo');
  const [sourceTextVersion, setSourceTextVersion] = useState('1');
  const [sourceAcquiredAt, setSourceAcquiredAt] = useState('');
  const [sourceQuery, setSourceQuery] = useState('');
  const [sourceSearch, setSourceSearch] = useState<SourceSearchResult | null>(
    null,
  );
  const [sourceSearchError, setSourceSearchError] = useState('');
  const [sourceSearchBusy, setSourceSearchBusy] = useState(false);
  const [registeredSourceNotice, setRegisteredSourceNotice] = useState('');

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
        sourceVersion,
        sourceDigest,
        processingContext,
        secondSummary,
        secondTitle,
        secondUri,
        secondRetrievedAt,
        secondSourceVersion,
        secondSourceDigest,
        secondProcessingContext,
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

  async function searchSource(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSourceSearchBusy(true);
    setSourceSearchError('');
    setSourceSearch(null);
    try {
      setSourceSearch(
        (await searchLocalSource({
          source_id: sourceId,
          version: sourceTextVersion,
          acquired_at: new Date(sourceAcquiredAt).toISOString(),
          content: sourceText,
          query: sourceQuery,
        })) as SourceSearchResult,
      );
    } catch (cause) {
      setSourceSearchError(
        cause instanceof Error
          ? cause.message
          : 'The source search could not be completed.',
      );
    } finally {
      setSourceSearchBusy(false);
    }
  }

  async function registerAndSearchSource() {
    setSourceSearchBusy(true);
    setSourceSearchError('');
    setSourceSearch(null);
    setRegisteredSourceNotice('');
    try {
      const acquiredAt = new Date(sourceAcquiredAt).toISOString();
      const registration = await registerLocalSource<{
        source: {
          source_id: string;
          version: string;
          sha256: string;
          predecessor_version: string | null;
        };
        created: boolean;
        retention: 'process_memory' | 'persistent_local_file';
        evidence_status: 'not_qualified';
      }>({
        source_id: sourceId,
        version: sourceTextVersion,
        acquired_at: acquiredAt,
        content: sourceText,
      });
      setRegisteredSourceNotice(
        (registration.created ? 'Registered' : 'Already registered') +
          ' ' +
          registration.source.source_id +
          ' version ' +
          registration.source.version +
          ' in ' +
          (registration.retention === 'persistent_local_file'
            ? 'persistent local storage'
            : 'process memory') +
          '. SHA-256: ' +
          registration.source.sha256 +
          (registration.source.predecessor_version
            ? '; predecessor: ' + registration.source.predecessor_version
            : ''),
      );
      const result = await searchRegisteredSource<{
        source: SourceSearchResult['source'];
        retrieval: SourceSearchResult['retrieval'];
        retention: 'process_memory' | 'persistent_local_file';
        evidence_status: 'not_qualified';
      }>({
        source_id: sourceId,
        version: sourceTextVersion,
        query: sourceQuery,
      });
      setSourceSearch({
        ...result,
        source: {
          ...result.source,
          acquired_at: acquiredAt,
        },
      } as SourceSearchResult);
    } catch (cause) {
      setSourceSearchError(
        cause instanceof Error
          ? cause.message
          : 'Source registration and search could not be completed.',
      );
    } finally {
      setSourceSearchBusy(false);
    }
  }

  function useRetrievedPassage(
    hit: SourceSearchResult['retrieval']['hits'][number],
  ) {
    setSummary(hit.text);
    setTitle(sourceSearch?.source.source_id ?? sourceId);
    setUri('urn:local-source:' + encodeURIComponent(hit.source_id));
    setRetrievedAt(toLocalDateTimeInput(sourceSearch?.retrieval.retrieved_at));
    setLocator(hit.locator);
    setSourceVersion(hit.source_version);
    setSourceDigest(hit.source_sha256);
    setProcessingContext(
      'Parser ' +
        hit.parser_version +
        '; retrieval ' +
        (sourceSearch?.retrieval.method_version ?? 'unknown'),
    );
  }

  return (
    <main className="shell">
      <header>
        <p className="eyebrow">Local assessment workspace</p>
        <h1>Evidence-linked assessment</h1>
        <p className="notice">
          Current assessment and retrieval workflows are not clinically
          validated. Professional review is required for clinical use; patient
          record processing and clinical recommendations remain unavailable
          until their technical safeguards are implemented and verified.
        </p>
        <p className="temporary" role="status">
          {storageNotice}
        </p>
      </header>
      <section className="result" aria-label="Local source search">
        <h2>Search an explicitly supplied local text source</h2>
        <p>
          UTF-8 plain text only. Search can run without retention or on a
          registered source version retained in process memory (not across
          service restarts). Matching text is not qualified evidence. Use
          synthetic material for demonstrations and testing. This local source
          path does not accept patient records.
        </p>
        <form onSubmit={searchSource}>
          <label>
            Source identifier
            <input
              value={sourceId}
              onChange={(event) => setSourceId(event.target.value)}
              required
            />
          </label>
          <label>
            Source version
            <input
              value={sourceTextVersion}
              onChange={(event) => setSourceTextVersion(event.target.value)}
              required
            />
          </label>
          <label>
            Acquired at
            <input
              type="datetime-local"
              value={sourceAcquiredAt}
              onChange={(event) => setSourceAcquiredAt(event.target.value)}
              required
            />
          </label>
          <label>
            Plain text source content
            <textarea
              value={sourceText}
              onChange={(event) => setSourceText(event.target.value)}
              required
            />
          </label>
          <label>
            Search terms
            <input
              value={sourceQuery}
              onChange={(event) => setSourceQuery(event.target.value)}
              required
            />
          </label>
          <button type="submit" disabled={sourceSearchBusy}>
            {sourceSearchBusy ? 'Searching…' : 'Search local text'}
          </button>
          <button
            type="button"
            disabled={sourceSearchBusy}
            onClick={() => void registerAndSearchSource()}
          >
            {sourceSearchBusy
              ? 'Registering and searching…'
              : 'Register version and search'}
          </button>
        </form>
        {registeredSourceNotice && (
          <p role="status">{registeredSourceNotice}</p>
        )}
        {sourceSearchError && (
          <p className="error" role="alert">
            {sourceSearchError}
          </p>
        )}
        {sourceSearch && (
          <div aria-live="polite">
            <p>
              Source {sourceSearch.source.source_id}, version{' '}
              {sourceSearch.source.version}, SHA-256{' '}
              {sourceSearch.source.sha256}; {sourceSearch.source.byte_size}{' '}
              bytes, parser {sourceSearch.source.parser_version},{' '}
              {sourceSearch.source.chunk_count} chunks. Results are{' '}
              {sourceSearch.retention === 'process_memory'
                ? 'from a registered process-memory version'
                : sourceSearch.retention === 'persistent_local_file'
                  ? 'from a persisted local version'
                  : 'request-only'}
              {' and not qualified.'}
            </p>
            <p>{sourceSearch.retrieval.limitation}</p>
            <ul>
              {sourceSearch.retrieval.hits.map((hit) => (
                <li key={hit.chunk_id}>
                  <p>
                    <strong>{hit.locator}</strong> · matched:{' '}
                    {hit.matched_terms.join(', ')}
                  </p>
                  <p>{hit.text}</p>
                  <button
                    type="button"
                    onClick={() => useRetrievedPassage(hit)}
                  >
                    Copy to assessment as an unqualified candidate
                  </button>
                </li>
              ))}
            </ul>
            {sourceSearch.retrieval.hits.length === 0 && (
              <p>No matching text was found.</p>
            )}
          </div>
        )}
      </section>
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
        <label>
          Source version (optional)
          <input
            value={sourceVersion}
            onChange={(e) => setSourceVersion(e.target.value)}
          />
        </label>
        <label>
          Source content digest (optional)
          <input
            value={sourceDigest}
            onChange={(e) => setSourceDigest(e.target.value)}
          />
        </label>
        <label>
          Processing context (optional)
          <input
            value={processingContext}
            onChange={(e) => setProcessingContext(e.target.value)}
          />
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
          Second source version (optional)
          <input
            value={secondSourceVersion}
            onChange={(e) => setSecondSourceVersion(e.target.value)}
          />
        </label>
        <label>
          Second source content digest (optional)
          <input
            value={secondSourceDigest}
            onChange={(e) => setSecondSourceDigest(e.target.value)}
          />
        </label>
        <label>
          Second processing context (optional)
          <input
            value={secondProcessingContext}
            onChange={(e) => setSecondProcessingContext(e.target.value)}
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
          Enter source version, digest, and processing details only when they
          are known. Blank values remain absent from the provenance record.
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
                  {result.claim.relationships.find(
                    (link) => link.evidence_id === item.id,
                  )?.source_locator && (
                    <p>
                      <strong>Claim locator:</strong>{' '}
                      {
                        result.claim.relationships.find(
                          (link) => link.evidence_id === item.id,
                        )?.source_locator
                      }
                    </p>
                  )}
                  <p>
                    <strong>Evidence status:</strong> {item.status}
                  </p>
                  {item.supersedes_evidence_id && (
                    <p>Supersedes evidence: {item.supersedes_evidence_id}</p>
                  )}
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

function toLocalDateTimeInput(value: string | undefined): string {
  if (!value) return '';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return '';
  const local = new Date(date.getTime() - date.getTimezoneOffset() * 60_000);
  return local.toISOString().slice(0, 16);
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
