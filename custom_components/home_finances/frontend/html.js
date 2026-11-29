const ESCAPES = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
const DECIMAL_PATTERN = /^-?\d+([.,]\d+)?$/;

/**
 * Escape a value for safe use inside HTML text and attributes.
 */
export function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ESCAPES[char]);
}

/**
 * Format a decimal string in the user's locale with the given decimals.
 */
export function formatNumber(value, decimals = 2) {
  return Number(value).toLocaleString(undefined, {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  });
}

/**
 * Format an amount in the user's locale with the HA currency.
 */
export function formatMoney(value, currency) {
  return Number(value).toLocaleString(undefined, { style: "currency", currency });
}

/**
 * Format a decimal string for an input field in the user's locale, without grouping.
 */
export function formatPlain(value) {
  return Number(value).toLocaleString(undefined, { useGrouping: false, maximumFractionDigits: 2 });
}

/**
 * Turn a number with comma or dot into a dot decimal string, keeping all digits.
 */
export function normalizeDecimal(text, label, { allowNegative = false } = {}) {
  const trimmed = String(text ?? "").trim();
  if (!DECIMAL_PATTERN.test(trimmed) || (!allowNegative && trimmed.startsWith("-"))) {
    throw new Error(`${label} must be a number.`);
  }
  return trimmed.replace(",", ".");
}
