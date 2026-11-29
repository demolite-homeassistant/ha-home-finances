# Architecture

Home Assistant custom integration, domain `home_finances`. UI in English.

## Layers

Repository <-> Service <-> UI

- **core/**: pure Python, no HA imports. Models, validation, calculation, services, repository protocol.
- **Repository**: HA `Store`, implements the repository protocol.
- **Services**: load data from the repository, validate, calculate, save.
- **websocket_api.py**: commands for the panel. Checks permissions before calling services.
- **Panel**: sidebar panel, plain JS web component, ES modules, HA theme CSS variables, no dependencies.

## Money

- Amounts use `Decimal` and are stored as strings in JSON.
- Calculation uses exact values. Only final results are rounded to cents (half up).
- Weighted amounts use the exact share and are rounded up to the rounding step.
- Percentages and offsets use 2 decimals.

## Websocket API

- `home_finances/budget/get` returns the budget, the calculation, the viewer and the currency. Open to all users.
- Setup commands (people, categories, settings) are admin only.
- Item commands are open to all users. The item service checks the viewer permission on the stored and the new item.
- Item messages use `item_type`, since `type` is the websocket command.
- Schemas use `probatio`, like HA core.

## Rules

- No npm and no PyPI packages.
- Single config entry.
- Static path is versioned to bust the browser cache. Bump the version on every frontend change.

## Tests

- Python: stdlib `unittest` against `core/`.
- JS: `node --test` for pure frontend modules.
- HA glue is tested live by the user.
