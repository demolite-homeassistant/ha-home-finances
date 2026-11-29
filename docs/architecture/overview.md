# Architecture

Home Assistant custom integration, domain `home_finances`. UI in English.

## Layers

Repository <-> Service <-> UI

- **core/**: pure Python, no HA imports. Models, validation, calculation, services, repository protocol.
- **Repository**: HA `Store`, implements the repository protocol.
- **Services**: load data from the repository, validate, calculate, save.
- **websocket_api.py**: commands for the panel. Checks permissions before calling services.
- **Panel**: sidebar panel, plain JS web component, ES modules, HA theme CSS variables, no dependencies.

## Rules

- No npm and no PyPI packages.
- Single config entry.
- Static path is versioned to bust the browser cache. Bump the version on every frontend change.

## Tests

- Python: stdlib `unittest` against `core/`.
- JS: `node --test` for pure frontend modules.
- HA glue is tested live by the user.
