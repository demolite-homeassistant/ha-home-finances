import assert from "node:assert/strict";
import { test } from "node:test";

import { formatValue, overviewWarnings, renderOverviewTab } from "../../custom_components/home_finances/frontend/overview.js";

const budget = {
  people: [
    { id: "a", entity_id: "person.anna" },
    { id: "b", entity_id: "person.ben" },
  ],
};

function personResult(personId, overrides = {}) {
  return {
    person_id: personId,
    monthly_income: "3461.00",
    percentage: "50.15",
    percentage_adjust: "0.00",
    percentage_result: "50.15",
    weighted_monthly: "1100.00",
    solo_spending: "244.23",
    savings: "638.59",
    remaining: "1478.18",
    income_percentage: "42.71",
    ...overrides,
  };
}

function result(overrides = {}) {
  return {
    total_income: "6901.00",
    shared_spending: "2100.00",
    buffer: "50.00",
    equal_split: false,
    share_out_of_range: false,
    people: [personResult("b", { remaining: "-5.00", income_percentage: null }), personResult("a")],
    ...overrides,
  };
}

test("no warnings for a normal budget", () => {
  assert.deepEqual(overviewWarnings(result()), []);
});

test("equal split warning wins over the range warning", () => {
  const warnings = overviewWarnings(result({ equal_split: true, share_out_of_range: true }));
  assert.equal(warnings.length, 1);
  assert.match(warnings[0], /split equally/);
});

test("range warning points to the offsets", () => {
  assert.match(overviewWarnings(result({ share_out_of_range: true }))[0], /Check the offsets/);
});

test("household rows span all person columns", () => {
  const html = renderOverviewTab({ budget, result: result(), states: {}, currency: "EUR" });
  assert.match(html, /<th>Total monthly<\/th><td class="number" colspan="2">/);
  assert.match(html, /<th>Monthly shared spending<\/th><td class="number" colspan="2">/);
});

test("columns follow the order of the budget people", () => {
  const html = renderOverviewTab({ budget, result: result(), states: {}, currency: "EUR" });
  const remainingRow = html.match(/<th>Remaining<\/th>(.*?)<\/tr>/s)[1];
  assert.match(remainingRow, /^<td class="number ">.*<td class="number negative">/s);
});

test("empty values show a dash", () => {
  assert.equal(formatValue(null, "percent", "EUR"), "–");
});
