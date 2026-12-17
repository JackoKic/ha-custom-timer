"""Selects: action (turn on/off/toggle) and target entity."""
from __future__ import annotations

import re

from homeassistant.components.select import SelectEntity
from homeassistant.const import EVENT_STATE_CHANGED
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.restore_state import RestoreEntity

from . import MinutnikConfigEntry
from .const import ACTIONS
from .entity import MinutnikEntity

# Domains that can be switched with homeassistant.turn_on / turn_off / toggle
TARGET_DOMAINS = (
    "switch", "light", "fan", "input_boolean", "cover", "lock", "siren",
    "humidifier", "climate", "media_player", "vacuum", "valve",
    "water_heater", "remote", "automation", "script",
)
_ID_IN_LABEL = re.compile(r"\(([a-z_]+\.[a-z0-9_]+)\)$")
_ENTITY_ID = re.compile(r"^[a-z_]+\.[a-z0-9_]+$")


async def async_setup_entry(hass, entry: MinutnikConfigEntry, async_add_entities) -> None:
    m = entry.runtime_data
    async_add_entities([ActionSelect(m, "action"), TargetSelect(m, "target")])


class ActionSelect(MinutnikEntity, SelectEntity, RestoreEntity):
    _attr_options = ACTIONS
    _attr_icon = "mdi:toggle-switch-outline"

    @property
    def current_option(self) -> str:
        return self.manager.action

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last is not None and last.state in ACTIONS:
            self.manager.action = last.state
            self.async_write_ha_state()

    async def async_select_option(self, option: str) -> None:
        self.manager.action = option
        self.manager.notify()


class TargetSelect(MinutnikEntity, SelectEntity, RestoreEntity):
    """Pick the entity to switch. Options are 'Friendly name (entity_id)'."""

    _attr_icon = "mdi:target"

    def _label(self, entity_id: str) -> str:
        state = self.hass.states.get(entity_id)
        name = state.name if state else entity_id
        return f"{name} ({entity_id})"

    @property
    def options(self) -> list[str]:
        ids = set(self.hass.states.async_entity_ids(TARGET_DOMAINS))
        if self.manager.target:
            ids.add(self.manager.target)  # keep current choice valid
        return sorted((self._label(i) for i in ids), key=str.casefold)

    @property
    def current_option(self) -> str | None:
        t = self.manager.target
        return self._label(t) if t else None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last is not None and last.state not in ("unknown", "unavailable", ""):
            m = _ID_IN_LABEL.search(last.state)
            eid = m.group(1) if m else (last.state if _ENTITY_ID.match(last.state) else None)
            if eid:
                self.manager.target = eid
        # new entities appearing later should show up in the list
        self.async_on_remove(
            self.hass.bus.async_listen(
                EVENT_STATE_CHANGED, self._refresh, event_filter=self._is_new_entity
            )
        )
        self.async_write_ha_state()

    @staticmethod
    @callback
    def _is_new_entity(event_data) -> bool:
        return event_data.get("old_state") is None

    @callback
    def _refresh(self, _event: Event) -> None:
        self.async_write_ha_state()

    async def async_select_option(self, option: str) -> None:
        m = _ID_IN_LABEL.search(option)
        self.manager.target = m.group(1) if m else option
        self.manager.notify()
