import assert from "node:assert/strict";
import { test } from "node:test";

import { categoryUsage, offsetSum, renderOffsetSum, renderSetup } from "../../custom_components/home_finances/frontend/setup.js";
import { availableTabs } from "../../custom_components/home_finances/frontend/tabs.js";

const budget = {
  people: [{ id: "a", entity_id: "person.anna", offset: "2.5" }],
  categories: [
    { id: "savings", name: "Savings" },
    { id: "food", name: "Food" },
  ],
  items: [{ id: "i1", person_id: "a", category_id: "food" }],
  settings: { rounding_step: "50" },
};

test("offsetSum adds offsets exactly", () => {
  assert.equal(offsetSum(["2,5", "-2.5"]), "0.00");
  assert.equal(offsetSum(["0.1", "0.2"]), "0.30");
  assert.equal(offsetSum(["x"]), null);
});

test("renderOffsetSum explains an invalid sum", () => {
  assert.equal(renderOffsetSum(["1", "-1"]), "Sum: 0%");
  assert.equal(renderOffsetSum(["5"]), "Sum: 5.00%, must be 0%");
});

test("categoryUsage counts items in a category", () => {
  assert.equal(categoryUsage(budget, "food"), 1);
  assert.equal(categoryUsage(budget, "savings"), 0);
});

test("savings category can be renamed but not deleted", () => {
  const html = renderSetup(budget, {}, "EUR");
  assert.match(html, /data-action="rename-category" data-id="savings"/);
  assert.doesNotMatch(html, /data-action="delete-category" data-id="savings"/);
  assert.match(html, /data-action="delete-category" data-id="food"/);
});

test("add person is disabled without free person entities", () => {
  assert.match(renderSetup(budget, {}, "EUR"), /data-action="add-person" disabled/);
});

test("setup tab is only available to admins", () => {
  assert.deepEqual(availableTabs({ is_admin: true }), ["overview", "items", "setup"]);
  assert.deepEqual(availableTabs({ is_admin: false }), ["overview", "items"]);
});
