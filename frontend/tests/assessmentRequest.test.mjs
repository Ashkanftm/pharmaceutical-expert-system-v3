import assert from 'node:assert/strict';
import test from 'node:test';

import {
  getStorageStatus,
  registerLocalSource,
  searchLocalSource,
  searchRegisteredSource,
  SERVICE_UNAVAILABLE_MESSAGE,
  submitAssessment,
} from '../src/assessmentRequest.mjs';

const validResult = {
  claim: { statement: 'Synthetic claim' },
  assessment: { outcome: 'insufficient_evidence' },
  evidence: [],
};

const validSourceSearch = {
  source: {
    source_id: 'local:demo',
    version: '1',
    sha256: 'a'.repeat(64),
    chunk_count: 1,
  },
  retrieval: {
    method_version: 'lexical-token-overlap:1',
    hits: [],
    limitation: 'Lexical relevance is not evidence qualification.',
  },
  storage: 'request_only',
  evidence_status: 'not_qualified',
};

test('submits local source search and validates request-only, unqualified response', async () => {
  const result = await searchLocalSource(
    {
      source_id: 'local:demo',
      version: '1',
      content: 'synthetic text',
      query: 'text',
    },
    async (url, options) => {
      assert.equal(url, '/api/v1/sources/search');
      assert.equal(options.method, 'POST');
      assert.equal(JSON.parse(options.body).query, 'text');
      return new Response(JSON.stringify(validSourceSearch), { status: 200 });
    },
  );
  assert.deepEqual(result, validSourceSearch);
});

test('registers a local source and searches a specific registered version', async () => {
  const registered = {
    source: {
      source_id: 'resource:demo',
      version: 'v1',
      sha256: 'a'.repeat(64),
      byte_size: 12,
      media_type: 'text/plain',
      parser_version: 'plain-text-lines:1',
      chunk_count: 1,
      predecessor_version: null,
    },
    created: true,
    retention: 'process_memory',
    evidence_status: 'not_qualified',
  };
  const registration = await registerLocalSource(
    { source_id: 'resource:demo', version: 'v1', content: 'synthetic' },
    async (url) => {
      assert.equal(url, '/api/v1/sources');
      return new Response(JSON.stringify(registered), { status: 200 });
    },
  );
  assert.equal(registration.retention, 'process_memory');
  assert.equal(registration.evidence_status, 'not_qualified');

  const found = await searchRegisteredSource(
    { source_id: 'resource:demo', version: 'v1', query: 'synthetic' },
    async (url, options) => {
      assert.equal(url, '/api/v1/sources/registered/search');
      assert.equal(JSON.parse(options.body).version, 'v1');
      return new Response(
        JSON.stringify({
          source: registered.source,
          retrieval: {
            method_version: 'lexical-token-overlap:1',
            retrieved_at: '2026-12-20T08:00:00Z',
            hits: [],
          },
          retention: 'process_memory',
          evidence_status: 'not_qualified',
        }),
        { status: 200 },
      );
    },
  );
  assert.equal(found.source.sha256, registered.source.sha256);
  assert.equal(found.evidence_status, 'not_qualified');
});

test('rejects source search response that claims persistent or qualified evidence', async () => {
  for (const invalid of [
    { ...validSourceSearch, storage: 'persistent' },
    { ...validSourceSearch, evidence_status: 'qualified' },
  ]) {
    await assert.rejects(
      searchLocalSource(
        {},
        async () => new Response(JSON.stringify(invalid), { status: 200 }),
      ),
      /invalid response/i,
    );
  }
});

test('reports source search validation details from the API', async () => {
  await assert.rejects(
    searchLocalSource(
      {},
      async () =>
        new Response(JSON.stringify({ detail: 'Invalid source.' }), {
          status: 400,
        }),
    ),
    /Invalid source/,
  );
});

test('preserves normalized source search error metadata', async () => {
  await assert.rejects(
    searchLocalSource(
      {},
      async () =>
        new Response(
          JSON.stringify({
            error: {
              code: 'dependency_unavailable',
              message: 'Local source processing is unavailable.',
              request_id: 'req-source-3',
              retryable: true,
            },
          }),
          { status: 503 },
        ),
    ),
    (error) =>
      error.message === 'Local source processing is unavailable.' &&
      error.code === 'dependency_unavailable' &&
      error.requestId === 'req-source-3' &&
      error.retryable === true,
  );
});

test('returns a successful JSON assessment', async () => {
  const result = await submitAssessment(
    {},
    async () => new Response(JSON.stringify(validResult), { status: 200 }),
  );
  assert.deepEqual(result, validResult);
});

test('uses the backend validation message for a JSON error', async () => {
  await assert.rejects(
    submitAssessment(
      {},
      async () =>
        new Response(
          JSON.stringify({ message: 'Unknown evidence reference' }),
          { status: 400 },
        ),
    ),
    /Unknown evidence reference/,
  );
});

test('preserves the normalized backend error code and correlation id', async () => {
  await assert.rejects(
    submitAssessment(
      {},
      async () =>
        new Response(
          JSON.stringify({
            error: {
              code: 'invalid_request',
              message: 'Invalid relationship.',
              request_id: 'req-7',
              retryable: false,
            },
          }),
          { status: 400 },
        ),
    ),
    (error) =>
      error.message === 'Invalid relationship.' &&
      error.code === 'invalid_request' &&
      error.requestId === 'req-7' &&
      error.retryable === false,
  );
});

test('handles empty and non-JSON server error bodies', async () => {
  for (const body of ['', 'upstream unavailable']) {
    await assert.rejects(
      submitAssessment({}, async () => new Response(body, { status: 502 })),
      (error) => error.message === SERVICE_UNAVAILABLE_MESSAGE,
    );
  }
});

test('handles empty and non-JSON client error bodies without a parse exception', async () => {
  for (const body of ['', 'bad request']) {
    await assert.rejects(
      submitAssessment({}, async () => new Response(body, { status: 400 })),
      /assessment request was rejected/i,
    );
  }
});

test('maps network failures to a clear unavailable-service message', async () => {
  await assert.rejects(
    submitAssessment({}, async () => {
      throw new TypeError('Failed to fetch');
    }),
    (error) => error.message === SERVICE_UNAVAILABLE_MESSAGE,
  );
});

test('rejects a malformed successful body rather than returning a false result', async () => {
  await assert.rejects(
    submitAssessment({}, async () => new Response('not json', { status: 200 })),
    /invalid response/i,
  );
});

test('reads explicit persistent storage mode from the API status endpoint', async () => {
  const status = await getStorageStatus(
    async () =>
      new Response(
        JSON.stringify({
          storage: 'persistent_local_file',
          storage_notice: 'Records persist locally.',
        }),
        { status: 200 },
      ),
  );
  assert.equal(status.storage, 'persistent_local_file');
  assert.match(status.storage_notice, /persist locally/);
});

test('does not claim temporary mode when storage status cannot be fetched', async () => {
  const status = await getStorageStatus(async () => {
    throw new TypeError('Failed to fetch');
  });
  assert.equal(status, null);
});

test('handles empty and non-JSON storage status bodies without throwing', async () => {
  for (const body of ['', 'proxy unavailable']) {
    const status = await getStorageStatus(
      async () => new Response(body, { status: 200 }),
    );
    assert.equal(status, null);
  }
});

test('returns unknown storage modes so the UI can avoid mislabeling them', async () => {
  const status = await getStorageStatus(
    async () =>
      new Response(
        JSON.stringify({
          storage: 'future_storage_mode',
          storage_notice: 'Storage mode changed.',
        }),
        { status: 200 },
      ),
  );
  assert.equal(status.storage, 'future_storage_mode');
});
