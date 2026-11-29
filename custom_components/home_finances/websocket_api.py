"""Websocket API for the Home Finances panel."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Any

import probatio as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant

from .const import DOMAIN
from .core.calculation import calculate_budget
from .core.errors import HomeFinancesError
from .core.item_service import ItemDraft
from .core.models import Divider, ItemType
from .core.permissions import Viewer
from .runtime import HomeFinancesRuntime

_PERSON_DOMAIN = "person"
_USER_ID_ATTRIBUTE = "user_id"


@dataclass(frozen=True)
class _Request:
    hass: HomeAssistant
    connection: websocket_api.ActiveConnection
    msg: dict[str, Any]
    runtime: HomeFinancesRuntime


type _Handler = Callable[[_Request], Awaitable[dict[str, Any] | None]]
type _WsHandler = Callable[[HomeAssistant, websocket_api.ActiveConnection, dict[str, Any]], Awaitable[None]]


def _decimal(value: Any) -> Decimal:
    """
    Parse a number or numeric string into an exact Decimal.
    """
    try:
        return Decimal(str(value))
    except InvalidOperation as err:
        raise vol.Invalid("Invalid number") from err


_PERSON_ID = {vol.Required("person_id"): str}
_CATEGORY_ID = {vol.Required("category_id"): str}
_CATEGORY_NAME = {vol.Required("name"): str}
_ITEM_ID = {vol.Required("item_id"): str}
_ITEM_FIELDS = {
    vol.Required("item_type"): vol.Coerce(ItemType),
    vol.Required("name"): str,
    vol.Required("amount"): _decimal,
    vol.Required("divider"): vol.Coerce(Divider),
    vol.Optional("category_id"): vol.Any(str, None),
    vol.Optional("person_id"): vol.Any(str, None),
    vol.Optional("note", default=""): str,
}
_SETTINGS_FIELDS = {
    vol.Required("rounding_step"): _decimal,
    vol.Optional("offsets", default=dict): {str: _decimal},
}


def async_register_websocket_commands(hass: HomeAssistant) -> None:
    """
    Register all Home Finances websocket commands.
    """
    for command in _COMMANDS:
        websocket_api.async_register_command(hass, command)


def _command(
    command_type: str, schema: dict[Any, Any], admin_only: bool = True
) -> Callable[[_Handler], _WsHandler]:
    """
    Wrap a handler as a websocket command with shared loading and error handling.
    """

    def decorator(handler: _Handler) -> _WsHandler:
        @websocket_api.async_response
        async def wrapper(
            hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
        ) -> None:
            runtime = _get_runtime(hass, connection, msg)
            if runtime is None:
                return
            try:
                result = await handler(_Request(hass, connection, msg, runtime))
            except HomeFinancesError as err:
                connection.send_error(msg["id"], err.code, err.message)
                return
            connection.send_result(msg["id"], result)

        guarded = websocket_api.require_admin(wrapper) if admin_only else wrapper
        return websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/{command_type}", **schema})(
            guarded
        )

    return decorator


def _get_runtime(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> HomeFinancesRuntime | None:
    """
    Return the services of the loaded config entry, or send an error when none is loaded.
    """
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    if not entries:
        connection.send_error(msg["id"], "not_loaded", "Home Finances is not loaded.")
        return None
    return entries[0].runtime_data


def _viewer(request: _Request) -> Viewer:
    """
    Return the viewer of the connection, linked through the user id of a HA person entity.
    """
    user = request.connection.user
    entity_id = next(
        (
            state.entity_id
            for state in request.hass.states.async_all(_PERSON_DOMAIN)
            if state.attributes.get(_USER_ID_ATTRIBUTE) == user.id
        ),
        None,
    )
    return Viewer.for_entity(request.runtime.store.budget, user.is_admin, entity_id)


@_command("budget/get", {}, admin_only=False)
async def _get_budget(request: _Request) -> dict[str, Any]:
    """
    Return the budget, its calculation, the viewer and the HA currency.
    """
    budget = request.runtime.store.budget
    return {
        "budget": budget.to_dict(),
        "result": calculate_budget(budget).to_dict(),
        "viewer": _viewer(request).to_dict(),
        "currency": request.hass.config.currency,
    }


@_command("people/create", {vol.Required("entity_id"): str})
async def _create_person(request: _Request) -> dict[str, Any]:
    """
    Add a budget person linked to a HA person entity.
    """
    person = await request.runtime.setup.async_add_person(request.msg["entity_id"])
    return person.to_dict()


@_command("people/delete", _PERSON_ID)
async def _delete_person(request: _Request) -> None:
    """
    Remove a budget person and their items.
    """
    await request.runtime.setup.async_remove_person(request.msg["person_id"])


@_command("categories/create", _CATEGORY_NAME)
async def _create_category(request: _Request) -> dict[str, Any]:
    """
    Create a category.
    """
    category = await request.runtime.setup.async_create_category(request.msg["name"])
    return category.to_dict()


@_command("categories/update", {**_CATEGORY_ID, **_CATEGORY_NAME})
async def _update_category(request: _Request) -> dict[str, Any]:
    """
    Rename a category.
    """
    msg = request.msg
    category = await request.runtime.setup.async_rename_category(msg["category_id"], msg["name"])
    return category.to_dict()


@_command("categories/delete", _CATEGORY_ID)
async def _delete_category(request: _Request) -> dict[str, Any]:
    """
    Delete a category and return the number of items left without a category.
    """
    affected = await request.runtime.setup.async_delete_category(request.msg["category_id"])
    return {"affected_items": affected}


@_command("settings/update", _SETTINGS_FIELDS)
async def _update_settings(request: _Request) -> None:
    """
    Update the rounding step and offsets together.
    """
    msg = request.msg
    await request.runtime.setup.async_update_settings(msg["rounding_step"], msg["offsets"])


def _item_draft(msg: dict[str, Any]) -> ItemDraft:
    """
    Build an item draft from the validated message.
    """
    return ItemDraft(
        type=msg["item_type"],
        name=msg["name"],
        amount=msg["amount"],
        divider=msg["divider"],
        category_id=msg.get("category_id"),
        person_id=msg.get("person_id"),
        note=msg["note"],
    )


@_command("items/create", _ITEM_FIELDS, admin_only=False)
async def _create_item(request: _Request) -> dict[str, Any]:
    """
    Create an item the viewer is allowed to edit.
    """
    item = await request.runtime.items.async_create_item(_viewer(request), _item_draft(request.msg))
    return item.to_dict()


@_command("items/update", {**_ITEM_ID, **_ITEM_FIELDS}, admin_only=False)
async def _update_item(request: _Request) -> dict[str, Any]:
    """
    Replace an item the viewer is allowed to edit.
    """
    msg = request.msg
    item = await request.runtime.items.async_update_item(_viewer(request), msg["item_id"], _item_draft(msg))
    return item.to_dict()


@_command("items/delete", _ITEM_ID, admin_only=False)
async def _delete_item(request: _Request) -> None:
    """
    Delete an item the viewer is allowed to edit.
    """
    await request.runtime.items.async_delete_item(_viewer(request), request.msg["item_id"])


_COMMANDS = [
    _get_budget,
    _create_person,
    _delete_person,
    _create_category,
    _update_category,
    _delete_category,
    _update_settings,
    _create_item,
    _update_item,
    _delete_item,
]
