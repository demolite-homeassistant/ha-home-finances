import assert from "node:assert/strict";
import { test } from "node:test";

import { canEditItem, itemFields, itemPayload, itemsOf, monthlyAmount, renderItemsTab } from "../../custom_components/home_finances/frontend/items.js";

const budget = {
  people: [
    { id: "a", entity_id: "person.anna", offset: "0" },
    { id: "b", entity_id: "person.ben", offset: "0" },
  ],
  categories: [{ id: "food", name: "Food" }],
  items: [
    { id: "i1", type: "solo", name: "Gym", amount: "30", divider: "monthly", category_id: "food", person_id: "a", note: "" },
    { id: "i2", type: "solo", name: "Insurance", amount: "600", divider: "yearly", category_id: null, person_id: "a", note: "" },
    { id: "i3", type: "solo", name: "Phone", amount: "20", divider: "monthly", category_id: "food", person_id: "b", note: "" },
    { id: "i4", type: "shared", name: "Rent", amount: "1200", divider: "monthly", category_id: "food", person_id: null, note: "<b>" },
  ],
  settings: { rounding_step: "0" },
};
const userA = { is_admin: false, person_id: "a" };
const admin = { is_admin: true, person_id: null };
const unlinked = { is_admin: false, person_id: null };

test("canEditItem mirrors the server permissions", () => {
  assert.equal(canEditItem(admin, "solo", "b"), true);
  assert.equal(canEditItem(userA, "solo", "a"), true);
  assert.equal(canEditItem(userA, "shared", null), true);
  assert.equal(canEditItem(userA, "solo", "b"), false);
  assert.equal(canEditItem(unlinked, "shared", null), false);
});

test("monthlyAmount converts by divider", () => {
  assert.equal(monthlyAmount({ amount: "600", divider: "yearly" }), 50);
  assert.ok(Math.abs(monthlyAmount({ amount: "12", divider: "weekly" }) - 52) < 1e-9);
});

test("itemsOf sorts by monthly amount, highest first", () => {
  assert.deepEqual(itemsOf(budget, "solo", "a").map((item) => item.id), ["i2", "i1"]);
});

test("items of other people are read only for users", () => {
  const html = renderItemsTab({ budget, viewer: userA, states: {}, currency: "EUR" });
  assert.match(html, /data-action="edit-item" data-id="i1"/);
  assert.match(html, /data-action="edit-item" data-id="i4"/);
  assert.doesNotMatch(html, /data-action="edit-item" data-id="i3"/);
  assert.doesNotMatch(html, /data-action="add-item" data-type="income" data-person="b"/);
  assert.match(html, /&lt;b&gt;/);
  assert.match(html, /No category/);
});

test("unlinked users see no buttons", () => {
  const html = renderItemsTab({ budget, viewer: unlinked, states: {}, currency: "EUR" });
  assert.doesNotMatch(html, /data-action="(add|edit|delete)-item"/);
});

test("new items need a category choice and only admins pick the person", () => {
  const userFields = itemFields({ budget, viewer: userA, states: {}, itemType: "solo", personId: "a" });
  assert.equal(userFields.find((field) => field.name === "category_id").options[0].label, "Select category");
  assert.equal(userFields.find((field) => field.name === "divider").value, "monthly");
  assert.equal(userFields.some((field) => field.name === "person_id"), false);
  const adminFields = itemFields({ budget, viewer: admin, states: {}, itemType: "solo", personId: "b" });
  assert.equal(adminFields.find((field) => field.name === "person_id").value, "b");
});

test("uncategorized items offer to stay without category", () => {
  const fields = itemFields({ budget, viewer: admin, states: {}, itemType: "solo", item: budget.items[1] });
  const category = fields.find((field) => field.name === "category_id");
  assert.deepEqual([category.value, category.options[0].label], ["", "No category"]);
});

test("itemPayload normalizes values for the server", () => {
  const values = { name: "Gym", amount: "29,90", divider: "monthly", category_id: "", note: "" };
  assert.deepEqual(itemPayload(values, { itemType: "solo", personId: "a" }), {
    item_type: "solo",
    name: "Gym",
    amount: "29.90",
    divider: "monthly",
    category_id: null,
    person_id: "a",
    note: "",
  });
  assert.equal(itemPayload({ ...values, person_id: "b" }, { itemType: "shared" }).person_id, null);
});
