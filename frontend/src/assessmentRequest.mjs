export const SERVICE_UNAVAILABLE_MESSAGE =
  'The assessment service is unavailable. Check that the local API is running and try again.';

export class AssessmentRequestError extends Error {
  constructor(
    message,
    { code = 'request_failed', requestId = '', retryable = false } = {},
  ) {
    super(message);
    this.name = 'AssessmentRequestError';
    this.code = code;
    this.requestId = requestId;
    this.retryable = retryable;
  }
}

export async function submitAssessment(payload, fetcher = fetch) {
  let response;
  try {
    response = await fetcher('/api/assessments', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
  } catch {
    throw new Error(SERVICE_UNAVAILABLE_MESSAGE);
  }

  let data;
  let body;
  try {
    body = await response.text();
  } catch {
    throw new Error(SERVICE_UNAVAILABLE_MESSAGE);
  }
  try {
    data = body ? JSON.parse(body) : null;
  } catch {
    data = null;
  }

  if (!response.ok) {
    const envelope = data?.error;
    if (
      envelope &&
      typeof envelope.message === 'string' &&
      envelope.message.trim()
    ) {
      throw new AssessmentRequestError(envelope.message, {
        code: envelope.code,
        requestId: envelope.request_id,
        retryable: envelope.retryable === true,
      });
    }
    if (response.status >= 500 || response.status === 0) {
      throw new AssessmentRequestError(SERVICE_UNAVAILABLE_MESSAGE, {
        retryable: true,
      });
    }
    if (typeof data?.message === 'string' && data.message.trim()) {
      throw new AssessmentRequestError(data.message);
    }
    throw new AssessmentRequestError(
      'The assessment request was rejected. Check the submitted information and try again.',
    );
  }

  if (
    !data ||
    typeof data !== 'object' ||
    !data.claim ||
    !data.assessment ||
    !Array.isArray(data.evidence)
  ) {
    throw new Error(
      'The assessment service returned an invalid response. Please try again.',
    );
  }

  return data;
}

export async function searchLocalSource(payload, fetcher = fetch) {
  return requestSource('/api/v1/sources/search', payload, fetcher, true);
}

export async function registerLocalSource(payload, fetcher = fetch) {
  return requestSource('/api/v1/sources', payload, fetcher, 'registration');
}

export async function searchRegisteredSource(payload, fetcher = fetch) {
  return requestSource(
    '/api/v1/sources/registered/search',
    payload,
    fetcher,
    'registered_search',
  );
}

async function requestSource(url, payload, fetcher, requestOnly) {
  let response;
  try {
    response = await fetcher(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
  } catch {
    throw new Error(SERVICE_UNAVAILABLE_MESSAGE);
  }

  let body;
  try {
    body = await response.text();
  } catch {
    throw new Error(SERVICE_UNAVAILABLE_MESSAGE);
  }
  let data;
  try {
    data = body ? JSON.parse(body) : null;
  } catch {
    data = null;
  }
  if (!response.ok) {
    const envelope = data?.error;
    if (
      envelope &&
      typeof envelope.message === 'string' &&
      envelope.message.trim()
    ) {
      throw new AssessmentRequestError(envelope.message, {
        code: envelope.code,
        requestId: envelope.request_id,
        retryable: envelope.retryable === true,
      });
    }
    const detail = data?.detail;
    if (typeof detail === 'string' && detail.trim()) {
      throw new AssessmentRequestError(detail);
    }
    throw new AssessmentRequestError(
      response.status >= 500
        ? SERVICE_UNAVAILABLE_MESSAGE
        : 'The source search request was rejected. Check the submitted information and try again.',
      { retryable: response.status >= 500 },
    );
  }
  const validSource = data && typeof data === 'object' && data.source;
  const validResponse =
    requestOnly === 'registration'
      ? validSource &&
        typeof data.created === 'boolean' &&
        (
          data.retention === 'process_memory' ||
          data.retention === 'persistent_local_file'
        ) &&
        data.evidence_status === 'not_qualified'
      : validSource &&
        data.retrieval &&
        Array.isArray(data.retrieval.hits) &&
        (requestOnly === 'registered_search'
          ? (data.retention === 'process_memory' || data.retention === 'persistent_local_file')
          : data.storage === 'request_only') &&
        data.evidence_status === 'not_qualified';
  if (!validResponse) {
    throw new Error('The source search service returned an invalid response.');
  }
  return data;
}

export async function getStorageStatus(fetcher = fetch) {
  try {
    const response = await fetcher('/api/status', { cache: 'no-store' });
    if (!response.ok) return null;
    const body = await response.text();
    const status = body ? JSON.parse(body) : null;
    return typeof status?.storage === 'string' &&
      typeof status?.storage_notice === 'string'
      ? status
      : null;
  } catch {
    return null;
  }
}
