export const SERVICE_UNAVAILABLE_MESSAGE: string;
export function submitAssessment<T = Record<string, unknown>>(
  payload: unknown,
  fetcher?: typeof fetch,
): Promise<T>;
export function getStorageStatus(fetcher?: typeof fetch): Promise<{
  storage: string;
  storage_notice: string;
} | null>;
