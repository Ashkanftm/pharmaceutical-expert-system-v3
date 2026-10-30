export function buildAssessmentPayload(
  {
    statement,
    summary,
    title,
    uri,
    retrievedAt,
    locator,
    rationale,
    uncertainty,
    outcome,
  },
  now = new Date(),
) {
  const evidenceId = crypto.randomUUID();
  const claimId = crypto.randomUUID();
  const retrievedDate = new Date(retrievedAt);
  if (Number.isNaN(retrievedDate.getTime())) {
    throw new Error('Choose a valid source retrieval date and time.');
  }

  return {
    evidence: [
      {
        id: evidenceId,
        kind: 'document',
        summary,
        provenance: {
          source_title: title,
          source_uri: uri,
          retrieved_at: retrievedDate.toISOString(),
          ...(locator.trim() ? { locator } : {}),
        },
        recorded_at: now.toISOString(),
      },
    ],
    claim: { id: claimId, statement, evidence_ids: [evidenceId] },
    assessment: {
      outcome,
      uncertainty,
      rationale,
      assessed_evidence_ids: [evidenceId],
    },
  };
}
