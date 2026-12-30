type AssessmentForm = {
  statement: string;
  summary: string;
  title: string;
  uri: string;
  retrievedAt: string;
  locator: string;
  sourceVersion?: string;
  sourceDigest?: string;
  processingContext?: string;
  rationale: string;
  uncertainty: string;
  outcome: string;
  secondSummary?: string;
  secondTitle?: string;
  secondUri?: string;
  secondRetrievedAt?: string;
  secondSourceVersion?: string;
  secondSourceDigest?: string;
  secondProcessingContext?: string;
  secondRelationship?: string;
};

export function buildAssessmentPayload(
  form: AssessmentForm,
  now?: Date,
): Record<string, unknown>;
