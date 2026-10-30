export const SERVICE_UNAVAILABLE_MESSAGE =
  'The assessment service is unavailable. Check that the local API is running and try again.';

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
    if (response.status >= 500 || response.status === 0) {
      throw new Error(SERVICE_UNAVAILABLE_MESSAGE);
    }
    if (typeof data?.message === 'string' && data.message.trim()) {
      throw new Error(data.message);
    }
    throw new Error(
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
