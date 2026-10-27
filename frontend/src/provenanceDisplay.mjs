export function formatRetrievedAt(value, locale = undefined) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleString(locale) + " (UTC: " + date.toISOString() + ")";
}
