"""Minutnik: a timer that switches an entity when it ends."""
from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .timer import TimerManager

PLATFORMS = [Platform.NUMBER, Platform.SELECT, Platform.BUTTON, Platform.SENSOR]

type MinutnikConfigEntry = ConfigEntry[TimerManager]


async def async_setup_entry(hass: HomeAssistant, entry: MinutnikConfigEntry) -> bool:
    manager = TimerManager(hass, entry)
    entry.runtime_data = manager
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await manager.async_load()
    manager.notify()
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: MinutnikConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: MinutnikConfigEntry) -> bool:
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        entry.runtime_data.async_shutdown()
    return ok


async def async_remove_entry(hass: HomeAssistant, entry: MinutnikConfigEntry) -> None:
    await TimerManager(hass, entry).async_remove()
