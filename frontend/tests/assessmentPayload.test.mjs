import assert from 'node:assert/strict';
import test from 'node:test';

import { buildAssessmentPayload } from '../src/assessmentPayload.mjs';

const form = {
  statement: 'Synthetic claim',
  summary: 'Synthetic evidence',
  title: 'Example source',
  uri: 'https://example.test/source',
  retrievedAt: '2026-10-27T08:00',
  locator: 'section 2',
  rationale: 'Synthetic rationale',
  uncertainty: 'high',
  outcome: 'insufficient_evidence',
};

test('builds linked evidence and assessment payload with normalized provenance dates', () => {
  const payload = buildAssessmentPayload(
    form,
    new Date('2026-10-27T09:00:00Z'),
  );
  const evidenceId = payload.evidence[0].id;
  assert.equal(payload.claim.relationships[0].evidence_id, evidenceId);
  assert.equal(payload.claim.relationships[0].relationship, 'supports');
  assert.equal(payload.assessment.assessed_evidence_ids[0], evidenceId);
  assert.equal(
    payload.evidence[0].provenance.retrieved_at,
    new Date(form.retrievedAt).toISOString(),
  );
  assert.match(payload.evidence[0].provenance.retrieved_at, /Z$/);
  assert.equal(payload.evidence[0].provenance.locator, 'section 2');
  assert.equal(payload.evidence[0].recorded_at, '2026-10-27T09:00:00.000Z');
});

test('omits a blank optional locator', () => {
  const payload = buildAssessmentPayload({ ...form, locator: '  ' });
  assert.equal('locator' in payload.evidence[0].provenance, false);
});

test('returns an actionable message for an invalid retrieval date', () => {
  assert.throws(
    () => buildAssessmentPayload({ ...form, retrievedAt: 'invalid' }),
    /valid source retrieval date/i,
  );
});

test('preserves synthetic conflicting evidence as separate typed links', () => {
  const payload = buildAssessmentPayload(
    {
      ...form,
      secondSummary: 'Synthetic conflicting observation',
      secondTitle: 'Synthetic source two',
      secondUri: 'https://example.test/two',
      secondRetrievedAt: '2026-10-27T09:00',
      secondRelationship: 'contradicts',
    },
    new Date('2026-10-27T10:00:00Z'),
  );
  assert.equal(payload.evidence.length, 2);
  assert.deepEqual(
    payload.claim.relationships.map((link) => link.relationship),
    ['supports', 'contradicts'],
  );
  assert.deepEqual(
    payload.assessment.conflicts[0].evidence_ids,
    payload.evidence.map((item) => item.id),
  );
  assert.deepEqual(
    payload.assessment.assessed_evidence_ids,
    payload.evidence.map((item) => item.id),
  );
});
