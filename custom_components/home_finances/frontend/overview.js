import { escapeHtml, formatMoney, formatNumber } from "./html.js";
import { personInfo, renderPerson } from "./people.js";

const EMPTY_VALUE = "–";

const ROWS = [
  { label: "Monthly income", key: "monthly_income", format: "money" },
  { label: "Total monthly", household: "total_income", format: "money" },
  { label: "Percentage", key: "percentage", format: "percent" },
  { label: "Percentage adjust", key: "percentage_adjust", format: "percent" },
  { label: "Percentage result", key: "percentage_result", format: "percent" },
  { label: "Monthly shared spending", household: "shared_spending", format: "money" },
  { label: "Weighted monthly", key: "weighted_monthly", format: "money" },
  { label: "Monthly solo spending", key: "solo_spending", format: "money" },
  { label: "Monthly savings", key: "savings", format: "money" },
  { label: "Remaining", key: "remaining", format: "money", highlightNegative: true },
  { label: "% income", key: "income_percentage", format: "percent", highlightNegative: true },
];

/**
 * Return the warning texts for the calculation result.
 */
export function overviewWarnings(result) {
  if (result.equal_split) {
    return ["There is no income, so shared expenses are split equally."];
  }
  if (result.share_out_of_range) {
    return ["An income change pushed a share outside 0% to 100%. Check the offsets in Setup."];
  }
  return [];
}

/**
 * Render the warnings, the overview table and the buffer card.
 */
export function renderOverviewTab({ budget, result, states, currency }) {
  const warnings = overviewWarnings(result)
    .map((warning) => `<div class="card narrow notice warning">${escapeHtml(warning)}</div>`)
    .join("");
  return warnings + renderTable(budget, result, states, currency) + renderBuffer(result, currency);
}

/**
 * Format a decimal string as money or percentage, or a dash when empty.
 */
export function formatValue(value, format, currency) {
  if (value === null || value === undefined) {
    return EMPTY_VALUE;
  }
  return format === "money" ? formatMoney(value, currency) : `${formatNumber(value)} %`;
}

/**
 * Render the overview table with one column per person.
 */
function renderTable(budget, result, states, currency) {
  const results = budget.people.map((person) => result.people.find((entry) => entry.person_id === person.id));
  const header = budget.people.map((person) => `<th class="number">${renderPerson(personInfo(states, person))}</th>`).join("");
  const rows = ROWS.map((row) => renderRow(row, results, result, currency)).join("");
  return `
    <div class="card narrow">
      <div class="table-wrap">
        <table class="overview">
          <tr><th></th>${header}</tr>
          ${rows}
        </table>
      </div>
    </div>`;
}

/**
 * Render one overview row, spanning all person columns for household values.
 */
function renderRow(row, results, result, currency) {
  const cells = row.household
    ? `<td class="number" colspan="${results.length}">${formatValue(result[row.household], row.format, currency)}</td>`
    : results.map((entry) => renderCell(row, entry[row.key], currency)).join("");
  return `<tr><th>${row.label}</th>${cells}</tr>`;
}

/**
 * Render one person cell, marking negative values when the row asks for it.
 */
function renderCell(row, value, currency) {
  const negative = row.highlightNegative && value !== null && Number(value) < 0;
  return `<td class="number ${negative ? "negative" : ""}">${formatValue(value, row.format, currency)}</td>`;
}

/**
 * Render the buffer card.
 */
function renderBuffer(result, currency) {
  return `
    <div class="card narrow">
      <div class="card-header">
        <h2>Buffer</h2>
        <span class="value">${formatValue(result.buffer, "money", currency)}</span>
      </div>
      <div class="muted">Paid on top of the shared expenses by rounding.</div>
    </div>`;
}
