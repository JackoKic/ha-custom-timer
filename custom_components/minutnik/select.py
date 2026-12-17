"""Action selector: turn on / turn off / toggle."""
from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.helpers.restore_state import RestoreEntity

from . import MinutnikConfigEntry
from .const import ACTIONS
from .entity import MinutnikEntity


async def async_setup_entry(hass, entry: MinutnikConfigEntry, async_add_entities) -> None:
    async_add_entities([ActionSelect(entry.runtime_data, "action")])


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
