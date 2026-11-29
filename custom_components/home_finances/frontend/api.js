const PREFIX = "home_finances";

export class HomeFinancesApi {
  #hass;

  set hass(hass) {
    this.#hass = hass;
  }

  /**
   * Load the budget with its calculation, the viewer and the currency.
   */
  getBudget() {
    return this.#call("budget/get");
  }

  /**
   * Add a budget person linked to a HA person entity.
   */
  createPerson(entityId) {
    return this.#call("people/create", { entity_id: entityId });
  }

  /**
   * Remove a budget person and their items.
   */
  deletePerson(personId) {
    return this.#call("people/delete", { person_id: personId });
  }

  /**
   * Create a category with the given name.
   */
  createCategory(name) {
    return this.#call("categories/create", { name });
  }

  /**
   * Rename a category.
   */
  updateCategory(categoryId, name) {
    return this.#call("categories/update", { category_id: categoryId, name });
  }

  /**
   * Delete a category, leaving its items without a category.
   */
  deleteCategory(categoryId) {
    return this.#call("categories/delete", { category_id: categoryId });
  }

  /**
   * Save the rounding step and the offsets per person id.
   */
  updateSettings(roundingStep, offsets) {
    return this.#call("settings/update", { rounding_step: roundingStep, offsets });
  }

  /**
   * Create an item from the given payload.
   */
  createItem(payload) {
    return this.#call("items/create", payload);
  }

  /**
   * Replace the fields of an item.
   */
  updateItem(itemId, payload) {
    return this.#call("items/update", { item_id: itemId, ...payload });
  }

  /**
   * Delete an item.
   */
  deleteItem(itemId) {
    return this.#call("items/delete", { item_id: itemId });
  }

  /**
   * Send one websocket command of this integration.
   */
  #call(command, payload = {}) {
    return this.#hass.callWS({ type: `${PREFIX}/${command}`, ...payload });
  }
}
