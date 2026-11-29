import { escapeHtml, formatPlain, normalizeDecimal } from "./html.js";
import { availablePersonEntities, personInfo, renderPerson } from "./people.js";

const SAVINGS_CATEGORY_ID = "savings";
const CENTS = 100;

/**
 * Render the admin setup cards for people, settings and categories.
 */
export function renderSetup(budget, states, currency) {
  return renderPeopleCard(budget, states) + renderSettingsCard(budget, states, currency) + renderCategoriesCard(budget);
}

/**
 * Return the sum of offset inputs as a percentage string, or null when one input is not a number.
 */
export function offsetSum(values) {
  try {
    const cents = values.reduce((sum, value) => sum + Math.round(Number(normalizeDecimal(value, "Offset", { allowNegative: true })) * CENTS), 0);
    return (cents / CENTS).toFixed(2);
  } catch {
    return null;
  }
}

/**
 * Return the number of items that use the category.
 */
export function categoryUsage(budget, categoryId) {
  return budget.items.filter((item) => item.category_id === categoryId).length;
}

/**
 * Return the number of items that belong to the person.
 */
export function personItemCount(budget, personId) {
  return budget.items.filter((item) => item.person_id === personId).length;
}

/**
 * Render the people card with the add button and one row per person.
 */
function renderPeopleCard(budget, states) {
  const canAdd = availablePersonEntities(states, budget).length > 0;
  const rows = budget.people
    .map(
      (person) => `
        <tr>
          <td>${renderPerson(personInfo(states, person))}</td>
          <td class="row-actions">
            <button class="small danger" data-action="delete-person" data-id="${escapeHtml(person.id)}">Remove</button>
          </td>
        </tr>`,
    )
    .join("");
  const body = rows ? `<div class="table-wrap"><table>${rows}</table></div>` : `<div class="empty">No people yet</div>`;
  return `
    <div class="card narrow">
      <div class="card-header">
        <h2>People</h2>
        <button class="primary" data-action="add-person" ${canAdd ? "" : "disabled"}>Add person</button>
      </div>
      ${body}
    </div>`;
}

/**
 * Render the settings form with the rounding step, one offset per person and the live offset sum.
 */
function renderSettingsCard(budget, states, currency) {
  const offsets = budget.people
    .map(
      (person) => `
        <tr>
          <td>${renderPerson(personInfo(states, person))}</td>
          <td class="number">
            <input class="offset-input" name="offset" data-id="${escapeHtml(person.id)}" inputmode="decimal" value="${escapeHtml(formatPlain(person.offset))}" autocomplete="off"> %
          </td>
        </tr>`,
    )
    .join("");
  const offsetTable = offsets
    ? `<div class="table-wrap"><table>${offsets}</table></div>
       <div class="sum" data-role="offset-sum">${renderOffsetSum(budget.people.map((person) => formatPlain(person.offset)))}</div>`
    : "";
  return `
    <div class="card narrow">
      <div class="card-header"><h2>Settings</h2></div>
      <form class="settings-form" novalidate>
        <div class="field">
          <label for="rounding-step">Rounding step (${escapeHtml(currency)}), 0 means no rounding</label>
          <input id="rounding-step" name="rounding_step" inputmode="decimal" value="${escapeHtml(formatPlain(budget.settings.rounding_step))}" autocomplete="off">
        </div>
        ${offsetTable}
        <div class="error" data-role="settings-error"></div>
        <div class="actions"><button type="submit" class="primary">Save</button></div>
      </form>
    </div>`;
}

/**
 * Render the offset sum text for the given input values.
 */
export function renderOffsetSum(values) {
  const sum = offsetSum(values);
  if (sum === null) {
    return "Offsets must be numbers.";
  }
  return Number(sum) === 0 ? "Sum: 0%" : `Sum: ${sum}%, must be 0%`;
}

/**
 * Render the categories card with item counts, rename and delete buttons.
 */
function renderCategoriesCard(budget) {
  const rows = budget.categories
    .map((category) => {
      const builtIn = category.id === SAVINGS_CATEGORY_ID;
      const id = escapeHtml(category.id);
      return `
        <tr>
          <td>${escapeHtml(category.name)}${builtIn ? ` <span class="badge">Built-in</span>` : ""}</td>
          <td class="number muted">${categoryUsage(budget, category.id)} items</td>
          <td class="row-actions">
            <button class="small" data-action="rename-category" data-id="${id}">Rename</button>
            ${builtIn ? "" : `<button class="small danger" data-action="delete-category" data-id="${id}">Delete</button>`}
          </td>
        </tr>`;
    })
    .join("");
  return `
    <div class="card narrow">
      <div class="card-header">
        <h2>Categories</h2>
        <button class="primary" data-action="add-category">Add category</button>
      </div>
      <div class="table-wrap"><table>${rows}</table></div>
    </div>`;
}
