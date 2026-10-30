import assert from 'node:assert/strict';
import test from 'node:test';

import { formatRetrievedAt } from '../src/provenanceDisplay.mjs';

test('shows localized retrieval time and an explicit UTC timestamp', () => {
  const result = formatRetrievedAt('2026-10-27T04:30:00.000Z', 'en-GB');
  assert.match(result, /UTC: 2026-10-27T04:30:00.000Z/);
  assert.ok(result.includes('27/10/2026'));
});

test('preserves an invalid timestamp string for transparent display', () => {
  assert.equal(formatRetrievedAt('unparsed timestamp'), 'unparsed timestamp');
});
