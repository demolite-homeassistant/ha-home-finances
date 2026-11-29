import { HomeFinancesApi } from "./api.js";
import { openConfirmDialog, openFormDialog } from "./dialogs.js";
import { escapeHtml, normalizeDecimal } from "./html.js";
import { dialogTitle, itemFields, itemPayload, renderItemsTab } from "./items.js";
import { renderOverviewTab } from "./overview.js";
import { availablePersonEntities, personInfo } from "./people.js";
import { categoryUsage, offsetSum, personItemCount, renderOffsetSum, renderSetup } from "./setup.js";
import { STYLES } from "./styles.js";
import { availableTabs, renderTabBar } from "./tabs.js";

class HomeFinancesPanel extends HTMLElement {
  #api = new HomeFinancesApi();
  #hass;
  #narrow = false;
  #data = null;
  #activeTab = "overview";
  #loadError = null;
  #loadStarted = false;
  #elements = {};

  set hass(hass) {
    this.#hass = hass;
    this.#api.hass = hass;
    this.#updateMenuButton();
    this.#loadOnce();
  }

  set narrow(narrow) {
    this.#narrow = narrow;
    this.#updateMenuButton();
  }

  set panel(_panel) {}

  connectedCallback() {
    if (this.shadowRoot) {
      return;
    }
    this.attachShadow({ mode: "open" });
    this.#renderLayout();
    this.#updateMenuButton();
    this.#loadOnce();
  }

  /**
   * Render the static layout and bind the event handlers once.
   */
  #renderLayout() {
    this.shadowRoot.innerHTML = `
      <style>${STYLES}</style>
      <div class="toolbar">
        <ha-menu-button></ha-menu-button>
        <div class="title">Home Finances</div>
      </div>
      <div class="content"></div>
    `;
    this.#elements = {
      menuButton: this.shadowRoot.querySelector("ha-menu-button"),
      content: this.shadowRoot.querySelector(".content"),
    };
    this.shadowRoot.addEventListener("click", (event) => this.#handleClick(event));
    this.shadowRoot.addEventListener("input", (event) => this.#handleInput(event));
    this.shadowRoot.addEventListener("submit", (event) => this.#handleSubmit(event));
    this.#renderContent();
  }

  /**
   * Render the tab bar and the active tab into the content area.
   */
  #renderContent() {
    const { content } = this.#elements;
    if (!content) {
      return;
    }
    if (this.#loadError) {
      content.innerHTML = `<div class="card narrow notice warning">Could not load the budget: ${escapeHtml(this.#loadError)}</div>`;
      return;
    }
    if (!this.#data) {
      content.innerHTML = `<div class="card narrow empty">Loading…</div>`;
      return;
    }
    const tabs = availableTabs(this.#data.viewer);
    if (!tabs.includes(this.#activeTab)) {
      this.#activeTab = tabs[0];
    }
    content.innerHTML = `<div class="card narrow">${renderTabBar(tabs, this.#activeTab)}</div>${this.#renderActiveTab()}`;
  }

  /**
   * Render the content of the active tab.
   */
  #renderActiveTab() {
    const { budget, result, currency, viewer } = this.#data;
    if (this.#activeTab === "setup") {
      return renderSetup(budget, this.#hass.states, currency);
    }
    if (budget.people.length === 0) {
      const hint = viewer.is_admin ? " Add people in Setup." : "";
      return `<div class="card narrow empty">No people yet.${hint}</div>`;
    }
    if (this.#activeTab === "items") {
      return renderItemsTab({ budget, viewer, currency, states: this.#hass.states });
    }
    return renderOverviewTab({ budget, result, currency, states: this.#hass.states });
  }

  /**
   * Dispatch clicks on elements with a data-action attribute.
   */
  #handleClick(event) {
    const target = event.target.closest("[data-action]");
    if (!target || target.closest("dialog")) {
      return;
    }
    const actions = {
      "select-tab": () => this.#selectTab(target.dataset.tab),
      "add-person": () => this.#addPerson(),
      "delete-person": () => this.#deletePerson(target.dataset.id),
      "add-category": () => this.#addCategory(),
      "rename-category": () => this.#renameCategory(target.dataset.id),
      "delete-category": () => this.#deleteCategory(target.dataset.id),
      "add-item": () => this.#addItem(target.dataset.type, target.dataset.person || null),
      "edit-item": () => this.#editItem(target.dataset.id),
      "delete-item": () => this.#deleteItem(target.dataset.id),
    };
    actions[target.dataset.action]?.();
  }

  /**
   * Update the live offset sum while offsets are typed.
   */
  #handleInput(event) {
    if (event.target.name !== "offset") {
      return;
    }
    const values = this.#offsetInputs().map((input) => input.value);
    const sumBox = this.shadowRoot.querySelector('[data-role="offset-sum"]');
    const sum = offsetSum(values);
    sumBox.textContent = renderOffsetSum(values);
    sumBox.classList.toggle("invalid", sum === null || Number(sum) !== 0);
  }

  /**
   * Save the settings form.
   */
  async #handleSubmit(event) {
    if (!event.target.matches(".settings-form")) {
      return;
    }
    event.preventDefault();
    const form = event.target;
    const errorBox = form.querySelector('[data-role="settings-error"]');
    errorBox.textContent = "";
    try {
      const roundingStep = normalizeDecimal(form.elements.namedItem("rounding_step").value, "Rounding step");
      const offsets = Object.fromEntries(
        this.#offsetInputs().map((input) => [input.dataset.id, normalizeDecimal(input.value, "Offset", { allowNegative: true })]),
      );
      await this.#api.updateSettings(roundingStep, offsets);
      await this.#reload();
    } catch (err) {
      errorBox.textContent = err?.message ?? String(err);
    }
  }

  #selectTab(tab) {
    this.#activeTab = tab;
    this.#renderContent();
  }

  #offsetInputs() {
    return [...this.shadowRoot.querySelectorAll('input[name="offset"]')];
  }

  /**
   * Ask for a HA person entity and add it to the budget.
   */
  async #addPerson() {
    const options = availablePersonEntities(this.#hass.states, this.#data.budget).map((entity) => ({
      value: entity.entityId,
      label: entity.name,
    }));
    await this.#openAndReload({
      title: "Add person",
      fields: [{ name: "entity_id", label: "Person", type: "select", options, value: options[0]?.value }],
      submitLabel: "Add",
      onSubmit: (values) => this.#api.createPerson(values.entity_id),
    });
  }

  /**
   * Confirm and remove a budget person together with their items.
   */
  async #deletePerson(personId) {
    const person = this.#data.budget.people.find((entry) => entry.id === personId);
    const name = personInfo(this.#hass.states, person).name;
    const count = personItemCount(this.#data.budget, personId);
    await this.#confirmAndReload({
      title: "Remove person",
      message: `Remove ${name} from the budget? Their ${count} items are deleted too.`,
      confirmLabel: "Remove",
      onConfirm: () => this.#api.deletePerson(personId),
    });
  }

  /**
   * Ask for a name and create a category.
   */
  async #addCategory() {
    await this.#openAndReload({
      title: "Add category",
      fields: [{ name: "name", label: "Name", value: "" }],
      submitLabel: "Add",
      onSubmit: (values) => this.#api.createCategory(values.name),
    });
  }

  /**
   * Ask for a new name and rename the category.
   */
  async #renameCategory(categoryId) {
    const category = this.#data.budget.categories.find((entry) => entry.id === categoryId);
    await this.#openAndReload({
      title: "Rename category",
      fields: [{ name: "name", label: "Name", value: category.name }],
      submitLabel: "Save",
      onSubmit: (values) => this.#api.updateCategory(categoryId, values.name),
    });
  }

  /**
   * Confirm and delete a category, naming the number of items left without a category.
   */
  async #deleteCategory(categoryId) {
    const category = this.#data.budget.categories.find((entry) => entry.id === categoryId);
    const count = categoryUsage(this.#data.budget, categoryId);
    await this.#confirmAndReload({
      title: "Delete category",
      message: `Delete ${category.name}? ${count} items will be left without a category.`,
      confirmLabel: "Delete",
      onConfirm: () => this.#api.deleteCategory(categoryId),
    });
  }

  /**
   * Ask for the fields of a new item of the type and create it.
   */
  async #addItem(itemType, personId) {
    const { budget, viewer } = this.#data;
    await this.#openAndReload({
      title: dialogTitle(itemType, false),
      fields: itemFields({ budget, viewer, states: this.#hass.states, itemType, personId }),
      submitLabel: "Add",
      onSubmit: (values) => this.#api.createItem(itemPayload(values, { itemType, personId })),
    });
  }

  /**
   * Ask for the changed fields of an item and save them.
   */
  async #editItem(itemId) {
    const { budget, viewer } = this.#data;
    const item = budget.items.find((entry) => entry.id === itemId);
    const context = { itemType: item.type, personId: item.person_id };
    await this.#openAndReload({
      title: dialogTitle(item.type, true),
      fields: itemFields({ budget, viewer, states: this.#hass.states, item, ...context }),
      submitLabel: "Save",
      onSubmit: (values) => this.#api.updateItem(itemId, itemPayload(values, context)),
    });
  }

  /**
   * Confirm and delete an item.
   */
  async #deleteItem(itemId) {
    const item = this.#data.budget.items.find((entry) => entry.id === itemId);
    await this.#confirmAndReload({
      title: "Delete item",
      message: `Delete ${item.name}?`,
      confirmLabel: "Delete",
      onConfirm: () => this.#api.deleteItem(itemId),
    });
  }

  /**
   * Open a form dialog and reload the budget once it was submitted.
   */
  async #openAndReload(options) {
    if (await openFormDialog(this.shadowRoot, options)) {
      await this.#reload();
    }
  }

  /**
   * Open a confirm dialog and reload the budget once it was confirmed.
   */
  async #confirmAndReload(options) {
    if (await openConfirmDialog(this.shadowRoot, options)) {
      await this.#reload();
    }
  }

  #loadOnce() {
    if (this.#loadStarted || !this.#hass || !this.shadowRoot) {
      return;
    }
    this.#loadStarted = true;
    this.#reload();
  }

  /**
   * Fetch the budget from the server and render the current tab.
   */
  async #reload() {
    try {
      this.#data = await this.#api.getBudget();
      this.#loadError = null;
    } catch (err) {
      this.#loadError = err?.message ?? String(err);
    }
    this.#renderContent();
  }

  /**
   * Pass hass and narrow to the sidebar menu button.
   */
  #updateMenuButton() {
    const { menuButton } = this.#elements;
    if (!menuButton) {
      return;
    }
    menuButton.hass = this.#hass;
    menuButton.narrow = this.#narrow;
  }
}

customElements.define("home-finances-panel", HomeFinancesPanel);
