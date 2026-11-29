export const TABS = {
  overview: { label: "Overview" },
  items: { label: "Items" },
  setup: { label: "Setup", adminOnly: true },
};

/**
 * Return the tab keys the viewer may open. Setup is for admins only.
 */
export function availableTabs(viewer) {
  return Object.keys(TABS).filter((key) => !TABS[key].adminOnly || viewer.is_admin);
}

/**
 * Render the tab bar with the active tab highlighted.
 */
export function renderTabBar(keys, activeTab) {
  const buttons = keys
    .map((key) => {
      const active = key === activeTab ? "active" : "";
      return `<button class="tab ${active}" data-action="select-tab" data-tab="${key}">${TABS[key].label}</button>`;
    })
    .join("");
  return `<div class="tabs">${buttons}</div>`;
}
