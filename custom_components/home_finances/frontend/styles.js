export const STYLES = `
  :host {
    display: block;
    min-height: 100vh;
    background: var(--primary-background-color);
    color: var(--primary-text-color);
    font-family: var(--ha-font-family-body, var(--paper-font-body1_-_font-family, sans-serif));
  }
  .toolbar {
    display: flex;
    align-items: center;
    height: var(--header-height, 56px);
    padding: 0 12px;
    gap: 12px;
    background: var(--app-header-background-color, var(--primary-color));
    color: var(--app-header-text-color, var(--text-primary-color));
    border-bottom: var(--app-header-border-bottom, none);
    box-sizing: border-box;
  }
  .toolbar .title {
    flex: 1;
    font-size: 20px;
    font-weight: 400;
  }
  .content {
    max-width: 960px;
    margin: 0 auto;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  .card {
    background: var(--ha-card-background, var(--card-background-color));
    border-radius: var(--ha-card-border-radius, 12px);
    border: 1px solid var(--divider-color);
    padding: 16px;
  }
  .empty {
    text-align: center;
    color: var(--secondary-text-color);
    padding: 24px 16px;
  }
  .card.narrow {
    width: 100%;
    max-width: 800px;
    box-sizing: border-box;
  }
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 8px;
    margin-bottom: 4px;
  }
  .card-header h2 {
    margin: 0;
    font-size: 18px;
    font-weight: 400;
  }
  .muted {
    color: var(--secondary-text-color);
    font-size: 14px;
  }
  .value {
    font-size: 24px;
    margin-top: 12px;
  }
  .actions {
    display: flex;
    gap: 8px;
    justify-content: flex-end;
    flex-wrap: wrap;
  }
  .details {
    display: grid;
    grid-template-columns: max-content 1fr;
    gap: 8px 24px;
    margin-bottom: 16px;
  }
  button {
    font: inherit;
    font-size: 14px;
    font-weight: 500;
    border-radius: 18px;
    padding: 8px 16px;
    cursor: pointer;
    border: 1px solid var(--primary-color);
    background: transparent;
    color: var(--primary-color);
  }
  button.primary {
    background: var(--primary-color);
    color: var(--text-primary-color);
  }
  button.danger {
    border-color: var(--error-color);
    color: var(--error-color);
  }
  button.danger.primary {
    background: var(--error-color);
    color: var(--text-primary-color);
  }
  button:disabled {
    opacity: 0.5;
    cursor: default;
  }
  .toolbar button {
    border: none;
    color: inherit;
    font-size: 20px;
    padding: 8px 12px;
  }
  .tabs {
    display: flex;
    gap: 4px;
    border-bottom: 1px solid var(--divider-color);
    margin: -8px -16px 16px;
    padding: 0 8px;
    overflow-x: auto;
  }
  .tabs .tab {
    border: none;
    border-bottom: 2px solid transparent;
    border-radius: 0;
    color: var(--secondary-text-color);
    padding: 12px 12px 10px;
    white-space: nowrap;
  }
  .tabs .tab.active {
    color: var(--primary-color);
    border-bottom-color: var(--primary-color);
  }
  .notice {
    font-size: 14px;
    padding: 8px 12px;
    border-radius: 8px;
    margin-bottom: 12px;
    background: var(--secondary-background-color, var(--primary-background-color));
    color: var(--secondary-text-color);
  }
  .notice.warning {
    border-left: 4px solid var(--warning-color);
    color: var(--primary-text-color);
  }
  .table-wrap {
    overflow-x: auto;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 16px;
    font-size: 14px;
  }
  th {
    text-align: left;
    font-weight: 500;
    color: var(--secondary-text-color);
    padding: 8px 4px;
    border-bottom: 1px solid var(--divider-color);
  }
  td {
    padding: 6px 4px;
    border-bottom: 1px solid var(--divider-color);
    white-space: nowrap;
  }
  tr:last-child td {
    border-bottom: none;
  }
  .number {
    text-align: right;
  }
  .row-actions {
    text-align: right;
    width: 1%;
  }
  .badge {
    font-size: 12px;
    padding: 2px 8px;
    border-radius: 10px;
    background: var(--warning-color);
    color: var(--text-primary-color);
  }
  button.small {
    padding: 4px 10px;
    font-size: 13px;
    border-color: transparent;
  }
  .card .empty {
    padding: 16px 0 0;
  }
  dialog {
    border: none;
    border-radius: var(--ha-dialog-border-radius, 24px);
    background: var(--card-background-color);
    color: var(--primary-text-color);
    padding: 24px;
    width: min(420px, calc(100vw - 32px));
    box-sizing: border-box;
  }
  dialog::backdrop {
    background: rgba(0, 0, 0, 0.5);
  }
  dialog h2 {
    margin: 0 0 16px;
    font-size: 22px;
    font-weight: 400;
  }
  .field {
    display: flex;
    flex-direction: column;
    gap: 4px;
    margin-bottom: 16px;
  }
  .field.checkbox {
    flex-direction: row;
    align-items: center;
    gap: 8px;
  }
  .field label {
    font-size: 14px;
    color: var(--secondary-text-color);
  }
  textarea {
    font-family: var(--code-font-family, monospace);
    font-size: 13px;
    resize: vertical;
  }
  input, select, textarea {
    font: inherit;
    padding: 10px 12px;
    border-radius: 8px;
    border: 1px solid var(--divider-color);
    background: var(--secondary-background-color, var(--primary-background-color));
    color: var(--primary-text-color);
  }
  input[type="checkbox"] {
    width: 18px;
    height: 18px;
    accent-color: var(--primary-color);
  }
  .error {
    color: var(--error-color);
    font-size: 14px;
    margin-bottom: 16px;
    white-space: pre-line;
    max-height: 160px;
    overflow-y: auto;
  }
  .error:empty {
    display: none;
  }
  .group + .group {
    margin-top: 24px;
  }
  .card-header h3 {
    margin: 0;
    font-size: 16px;
    font-weight: 500;
  }
  table.overview th {
    font-weight: 400;
  }
  table.overview th:first-child {
    color: var(--secondary-text-color);
  }
  .negative {
    color: var(--error-color);
  }
  .number .person {
    justify-content: flex-end;
  }
  .card-header .value {
    margin-top: 0;
  }
  .person {
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .avatar {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    object-fit: cover;
    flex: none;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: var(--secondary-background-color);
    color: var(--secondary-text-color);
    font-size: 14px;
  }
  .offset-input {
    width: 96px;
    text-align: right;
  }
  .sum {
    color: var(--secondary-text-color);
  }
  .sum.invalid {
    color: var(--error-color);
  }
`;
