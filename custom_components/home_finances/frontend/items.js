import { escapeHtml, formatMoney, formatPlain, normalizeDecimal } from "./html.js";
import { personInfo, renderPerson } from "./people.js";

export const DIVIDERS = {
  weekly: { label: "weekly", factor: 52 / 12 },
  monthly: { label: "monthly", factor: 1 },
  bi_monthly: { label: "bi-monthly", factor: 1 / 2 },
  quarterly: { label: "quarterly", factor: 1 / 3 },
  half_yearly: { label: "half-yearly", factor: 1 / 6 },
  yearly: { label: "yearly", factor: 1 / 12 },
};

export const ITEM_TYPES = {
  income: { label: "Income", addLabel: "Add income", dialogTitle: "income" },
  solo: { label: "Solo expenses", addLabel: "Add expense", dialogTitle: "expense" },
  shared: { label: "Shared expenses", addLabel: "Add shared expense", dialogTitle: "shared expense" },
};

const PERSON_TYPES = ["income", "solo"];

/**
 * Return whether the viewer may edit an item of the type and person, mirroring the server rules.
 */
export function canEditItem(viewer, itemType, personId) {
  if (viewer.is_admin) {
    return true;
  }
  if (!viewer.person_id) {
    return false;
  }
  return itemType === "shared" || personId === viewer.person_id;
}

/**
 * Return the monthly amount of an item for display.
 */
export function monthlyAmount(item) {
  return Number(item.amount) * DIVIDERS[item.divider].factor;
}

/**
 * Return the items of a type, limited to a person when given, highest monthly amount first.
 */
export function itemsOf(budget, itemType, personId = null) {
  return budget.items
    .filter((item) => item.type === itemType && (personId === null || item.person_id === personId))
    .sort((left, right) => monthlyAmount(right) - monthlyAmount(left));
}

/**
 * Render one section per person with income and solo expenses, then the shared expenses.
 */
export function renderItemsTab(context) {
  const people = context.budget.people.map((person) => renderPersonSection(context, person)).join("");
  return people + renderSharedSection(context);
}

/**
 * Return the dialog fields for creating or editing an item.
 */
export function itemFields({ budget, viewer, states, itemType, item = null, personId = null }) {
  const fields = [
    { name: "name", label: "Name", value: item?.name ?? "" },
    { name: "amount", label: "Amount", value: item ? formatPlain(item.amount) : "", inputMode: "decimal" },
    { name: "divider", label: "Divider", type: "select", options: dividerOptions(), value: item?.divider ?? "monthly" },
    { name: "category_id", label: "Category", type: "select", options: categoryOptions(budget, item), value: item?.category_id ?? "" },
  ];
  if (PERSON_TYPES.includes(itemType) && viewer.is_admin) {
    const options = budget.people.map((person) => ({ value: person.id, label: personInfo(states, person).name }));
    fields.push({ name: "person_id", label: "Person", type: "select", options, value: item?.person_id ?? personId });
  }
  fields.push({ name: "note", label: "Note (optional)", value: item?.note ?? "" });
  return fields;
}

/**
 * Build the websocket payload from the dialog values.
 */
export function itemPayload(values, { itemType, personId = null }) {
  return {
    item_type: itemType,
    name: values.name,
    amount: normalizeDecimal(values.amount, "Amount"),
    divider: values.divider,
    category_id: values.category_id || null,
    person_id: PERSON_TYPES.includes(itemType) ? (values.person_id ?? personId) : null,
    note: values.note,
  };
}

/**
 * Return the label of a dialog for the item type.
 */
export function dialogTitle(itemType, editing) {
  return `${editing ? "Edit" : "Add"} ${ITEM_TYPES[itemType].dialogTitle}`;
}

/**
 * Render the card of one person with their income and solo expenses.
 */
function renderPersonSection(context, person) {
  const groups = PERSON_TYPES.map((itemType) => renderGroup(context, itemType, person.id)).join("");
  return `
    <div class="card narrow">
      <div class="card-header"><h2>${renderPerson(personInfo(context.states, person))}</h2></div>
      ${groups}
    </div>`;
}

/**
 * Render the card of the shared expenses.
 */
function renderSharedSection(context) {
  return `<div class="card narrow">${renderGroup(context, "shared", null, true)}</div>`;
}

/**
 * Render the heading, add button and table of one item group.
 */
function renderGroup(context, itemType, personId, isCardTitle = false) {
  const canAdd = canEditItem(context.viewer, itemType, personId);
  const addButton = canAdd
    ? `<button class="primary" data-action="add-item" data-type="${itemType}" data-person="${escapeHtml(personId ?? "")}">${ITEM_TYPES[itemType].addLabel}</button>`
    : "";
  const heading = isCardTitle ? `<h2>${ITEM_TYPES[itemType].label}</h2>` : `<h3>${ITEM_TYPES[itemType].label}</h3>`;
  return `
    <div class="group">
      <div class="card-header">${heading}${addButton}</div>
      ${renderItemTable(context, itemsOf(context.budget, itemType, personId))}
    </div>`;
}

/**
 * Render a table of items with read only rows for items the viewer may not edit.
 */
function renderItemTable(context, items) {
  if (items.length === 0) {
    return `<div class="empty">No entries</div>`;
  }
  const rows = items.map((item) => renderItemRow(context, item)).join("");
  return `
    <div class="table-wrap">
      <table>
        <tr><th>Name</th><th>Category</th><th class="number">Amount</th><th class="number">Monthly</th><th>Note</th><th></th></tr>
        ${rows}
      </table>
    </div>`;
}

/**
 * Render one item row.
 */
function renderItemRow({ budget, viewer, currency }, item) {
  const id = escapeHtml(item.id);
  const actions = canEditItem(viewer, item.type, item.person_id)
    ? `<button class="small" data-action="edit-item" data-id="${id}">Edit</button>
       <button class="small danger" data-action="delete-item" data-id="${id}">Delete</button>`
    : "";
  return `
    <tr>
      <td>${escapeHtml(item.name)}</td>
      <td>${renderCategory(budget, item.category_id)}</td>
      <td class="number">${formatMoney(item.amount, currency)} <span class="muted">${DIVIDERS[item.divider].label}</span></td>
      <td class="number">${formatMoney(monthlyAmount(item), currency)}</td>
      <td class="muted">${escapeHtml(item.note)}</td>
      <td class="row-actions">${actions}</td>
    </tr>`;
}

/**
 * Render the category name or a muted hint for items without a category.
 */
function renderCategory(budget, categoryId) {
  const category = budget.categories.find((entry) => entry.id === categoryId);
  return category ? escapeHtml(category.name) : `<span class="muted">No category</span>`;
}

/**
 * Return the select options of all dividers.
 */
function dividerOptions() {
  return Object.entries(DIVIDERS).map(([value, divider]) => ({ value, label: divider.label }));
}

/**
 * Return the category options, starting with an empty choice for new or uncategorized items.
 */
function categoryOptions(budget, item) {
  const options = budget.categories.map((category) => ({ value: category.id, label: category.name }));
  if (!item) {
    return [{ value: "", label: "Select category" }, ...options];
  }
  return item.category_id ? options : [{ value: "", label: "No category" }, ...options];
}
