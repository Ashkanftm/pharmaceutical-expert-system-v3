type AssessmentForm = {
  statement: string;
  summary: string;
  title: string;
  uri: string;
  retrievedAt: string;
  locator: string;
  rationale: string;
  uncertainty: string;
  outcome: string;
  secondSummary?: string;
  secondTitle?: string;
  secondUri?: string;
  secondRetrievedAt?: string;
  secondRelationship?: string;
};

export function buildAssessmentPayload(
  form: AssessmentForm,
  now?: Date,
): Record<string, unknown>;
