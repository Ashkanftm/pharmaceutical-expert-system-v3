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
    secondSummary = '',
    secondTitle = '',
    secondUri = '',
    secondRetrievedAt = '',
    secondRelationship = 'contradicts',
  },
  now = new Date(),
) {
  const evidenceId = crypto.randomUUID();
  const claimId = crypto.randomUUID();
  const retrievedDate = new Date(retrievedAt);
  if (Number.isNaN(retrievedDate.getTime())) {
    throw new Error('Choose a valid source retrieval date and time.');
  }
  const evidence = [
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
  ];
  const relationships = [{ evidence_id: evidenceId, relationship: 'supports' }];
  const assessedEvidenceIds = [evidenceId];
  const conflicts = [];
  if (
    secondSummary.trim() ||
    secondTitle.trim() ||
    secondUri.trim() ||
    secondRetrievedAt.trim()
  ) {
    const secondDate = new Date(secondRetrievedAt);
    if (
      !secondSummary.trim() ||
      !secondTitle.trim() ||
      !secondUri.trim() ||
      Number.isNaN(secondDate.getTime())
    )
      throw new Error(
        'Complete all second source fields with a valid retrieval date.',
      );
    const secondEvidenceId = crypto.randomUUID();
    evidence.push({
      id: secondEvidenceId,
      kind: 'document',
      summary: secondSummary,
      provenance: {
        source_title: secondTitle,
        source_uri: secondUri,
        retrieved_at: secondDate.toISOString(),
      },
      recorded_at: now.toISOString(),
    });
    relationships.push({
      evidence_id: secondEvidenceId,
      relationship: secondRelationship,
    });
    assessedEvidenceIds.push(secondEvidenceId);
    if (secondRelationship === 'contradicts')
      conflicts.push({
        evidence_ids: [evidenceId, secondEvidenceId],
        description:
          'Synthetic records are linked as conflicting; no resolution is inferred.',
      });
  }

  return {
    evidence,
    claim: {
      id: claimId,
      statement,
      relationships,
    },
    assessment: {
      outcome,
      uncertainty,
      rationale,
      assessed_evidence_ids: assessedEvidenceIds,
      conflicts,
    },
  };
}
