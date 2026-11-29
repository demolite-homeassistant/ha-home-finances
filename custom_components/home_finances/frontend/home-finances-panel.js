import { STYLES } from "./styles.js";

class HomeFinancesPanel extends HTMLElement {
  #hass;
  #narrow = false;
  #elements = {};

  set hass(hass) {
    this.#hass = hass;
    this.#updateMenuButton();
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
  }

  /**
   * Render the static layout.
   */
  #renderLayout() {
    this.shadowRoot.innerHTML = `
      <style>${STYLES}</style>
      <div class="toolbar">
        <ha-menu-button></ha-menu-button>
        <div class="title">Home Finances</div>
      </div>
      <div class="content">
        <div class="card empty">No people yet</div>
      </div>
    `;
    this.#elements = {
      menuButton: this.shadowRoot.querySelector("ha-menu-button"),
    };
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
