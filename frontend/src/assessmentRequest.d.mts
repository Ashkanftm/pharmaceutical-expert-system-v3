export const SERVICE_UNAVAILABLE_MESSAGE: string;
export class AssessmentRequestError extends Error {
  code: string;
  requestId: string;
  retryable: boolean;
}
export function submitAssessment<T = Record<string, unknown>>(
  payload: unknown,
  fetcher?: typeof fetch,
): Promise<T>;
export function searchLocalSource<T = Record<string, unknown>>(
  payload: unknown,
  fetcher?: typeof fetch,
): Promise<T>;
export function registerLocalSource<T = Record<string, unknown>>(
  payload: unknown,
  fetcher?: typeof fetch,
): Promise<T>;
export function searchRegisteredSource<T = Record<string, unknown>>(
  payload: unknown,
  fetcher?: typeof fetch,
): Promise<T>;
export function getStorageStatus(fetcher?: typeof fetch): Promise<{
  storage: string;
  storage_notice: string;
} | null>;
