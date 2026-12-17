"""Hours / minutes / seconds inputs (usable on dashboards)."""
from __future__ import annotations

from homeassistant.components.number import NumberMode, RestoreNumber
from homeassistant.const import UnitOfTime

from . import MinutnikConfigEntry
from .entity import MinutnikEntity


async def async_setup_entry(hass, entry: MinutnikConfigEntry, async_add_entities) -> None:
    m = entry.runtime_data
    async_add_entities(
        [
            DurationNumber(m, "hours", 168, UnitOfTime.HOURS),
            DurationNumber(m, "minutes", 59, UnitOfTime.MINUTES),
            DurationNumber(m, "seconds", 59, UnitOfTime.SECONDS),
        ]
    )


class DurationNumber(MinutnikEntity, RestoreNumber):
    _attr_mode = NumberMode.BOX
    _attr_native_step = 1
    _attr_native_min_value = 0
    _attr_icon = "mdi:timer-cog-outline"

    def __init__(self, manager, key: str, max_value: int, unit: UnitOfTime) -> None:
        super().__init__(manager, key)
        self._key = key
        self._attr_native_max_value = max_value
        self._attr_native_unit_of_measurement = unit

    @property
    def native_value(self) -> float:
        return getattr(self.manager, self._key)

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_number_data()
        if last is not None and last.native_value is not None:
            setattr(self.manager, self._key, int(last.native_value))
            self.async_write_ha_state()

    async def async_set_native_value(self, value: float) -> None:
        setattr(self.manager, self._key, int(value))
        self.manager.notify()
