# Home Finances

A Home Assistant integration for a shared household budget. Everyone adds their income and expenses, and shared expenses are split fairly by income.

## Features

- Any number of people, linked to Home Assistant persons
- Income, solo expenses and shared expenses, each with name, amount, divider, category and note
- Dividers: weekly, monthly, bi-monthly, quarterly, half-yearly and yearly
- Shared expenses split by income share, with a manual offset per person
- Rounding step for the shared amounts, with the difference shown as buffer
- Categories with a built-in savings category
- Sidebar panel for all users: admins edit everything, users edit their own items and shared expenses
- No external dependencies

## Requirements

- Home Assistant 2026.11 or newer
- A Home Assistant person for each budget member, linked to their user to allow editing

## Installation

### HACS

1. Open **HACS**, open the menu at the top right and choose **Custom repositories**.
2. Add `https://github.com/demolite-homeassistant/ha-home-finances` with type **Integration**.
3. Search for **Home Finances** in HACS and download it.
4. Restart Home Assistant.
5. Go to **Settings → Devices & services → Add integration** and add **Home Finances**.
6. Open **Home Finances** in the sidebar.

HACS shows new versions as updates. After an update, restart Home Assistant and reload the browser.

### Manual

1. Copy `custom_components/home_finances` into `/config/custom_components/` on your Home Assistant. The Samba share add-on is the easiest way.
2. Restart Home Assistant and continue with step 5 above.

To update, replace the folder, restart Home Assistant and reload the browser.

## Usage

### Setup (admins)

- **People:** add Home Assistant persons to the budget. Removing a person also deletes their income and solo expenses. A person with an offset cannot be removed.
- **Settings:** the rounding step rounds each shared amount up to the next multiple. 0 turns rounding off. Offsets move share between people and must add up to 0%.
- **Categories:** add, rename and delete categories. Items of a deleted category stay without one. The savings category cannot be deleted.

### Items

Each person has a card with their income and solo expenses. Shared expenses have their own card. Solo expenses in the savings category count as savings.

### Overview

The overview shows per person: monthly income, income share, offset, weighted share of the shared expenses, solo spending, savings, remaining amount and remaining share of income. The buffer card shows how much is paid on top of the shared expenses because of rounding.

## How values are calculated

1. Every amount is converted to a monthly amount by its divider. Weekly amounts use 52 weeks per year.
2. A person's share is their income divided by the total income, plus their offset.
3. The weighted amount is the shared expenses multiplied by the share, rounded up to the rounding step.
4. Remaining is income minus weighted amount, solo spending and savings.

Values are exact until the end and rounded to cents only for display. Without any income, shared expenses are split equally and offsets are ignored.

## Data storage

The budget is stored in `/config/.storage/home_finances`. Home Assistant backups include this file.

## Removal

Remove the integration under **Settings → Devices & services** and delete the `home_finances` folder. Delete `/config/.storage/home_finances` to remove the budget data too.

## Development

The logic in `custom_components/home_finances/core` has no Home Assistant imports and is tested with the standard library. The panel modules are tested with the Node.js test runner. No packages are installed. The specification lives in `docs/`.

```sh
python3 -m unittest discover -s tests -t .
node --test "tests/frontend/*.test.mjs"
```

## License

MIT, see [LICENSE](LICENSE).
