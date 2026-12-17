"""Start / cancel buttons."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity

from . import MinutnikConfigEntry
from .entity import MinutnikEntity


async def async_setup_entry(hass, entry: MinutnikConfigEntry, async_add_entities) -> None:
    m = entry.runtime_data
    async_add_entities([StartButton(m, "start"), CancelButton(m, "cancel")])


class StartButton(MinutnikEntity, ButtonEntity):
    _attr_icon = "mdi:timer-play-outline"

    async def async_press(self) -> None:
        await self.manager.async_start()


class CancelButton(MinutnikEntity, ButtonEntity):
    _attr_icon = "mdi:timer-off-outline"

    async def async_press(self) -> None:
        await self.manager.async_cancel()
