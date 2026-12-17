"""Status and end-time sensors."""
from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity

from . import MinutnikConfigEntry
from .entity import MinutnikEntity


async def async_setup_entry(hass, entry: MinutnikConfigEntry, async_add_entities) -> None:
    m = entry.runtime_data
    async_add_entities([StateSensor(m, "state"), EndSensor(m, "end")])


class StateSensor(MinutnikEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["idle", "running"]
    _attr_icon = "mdi:timer-outline"

    @property
    def native_value(self) -> str:
        return "running" if self.manager.running else "idle"

    @property
    def extra_state_attributes(self):
        return {"target_entity": self.manager.target, "action": self.manager.action}


class EndSensor(MinutnikEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_icon = "mdi:timer-sand"

    @property
    def native_value(self):
        return self.manager.end
