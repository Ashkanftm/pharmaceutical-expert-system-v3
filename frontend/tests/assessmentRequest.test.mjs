import assert from 'node:assert/strict';
import test from 'node:test';

import {
  getStorageStatus,
  SERVICE_UNAVAILABLE_MESSAGE,
  submitAssessment,
} from '../src/assessmentRequest.mjs';

const validResult = {
  claim: { statement: 'Synthetic claim' },
  assessment: { outcome: 'insufficient_evidence' },
  evidence: [],
};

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
