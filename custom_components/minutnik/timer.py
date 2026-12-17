"""Timer logic: counts down and then calls homeassistant.turn_on/off/toggle."""
from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import datetime, timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_track_point_in_utc_time
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import CONF_ACTION, CONF_TARGET, DEFAULT_ACTION, DOMAIN

_LOGGER = logging.getLogger(__name__)


class TimerManager:
    """State of one timer (one config entry)."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.hours = 0
        self.minutes = 5
        self.seconds = 0
        self.action: str = entry.data.get(CONF_ACTION, DEFAULT_ACTION)
        # chosen at runtime from the "Target entity" select (entries made by 0.1.x have it in data/options)
        self.target: str | None = entry.options.get(CONF_TARGET) or entry.data.get(CONF_TARGET)
        self.end: datetime | None = None
        self._unsub: CALLBACK_TYPE | None = None
        self._listeners: set[Callable[[], None]] = set()
        self._store: Store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")

    # -- properties ------------------------------------------------------
    @property
    def running(self) -> bool:
        return self.end is not None

    @property
    def duration(self) -> timedelta:
        return timedelta(hours=self.hours, minutes=self.minutes, seconds=self.seconds)

    # -- listeners -------------------------------------------------------
    def listen(self, cb: Callable[[], None]) -> Callable[[], None]:
        self._listeners.add(cb)
        return lambda: self._listeners.discard(cb)

    @callback
    def notify(self) -> None:
        for cb in list(self._listeners):
            cb()

    # -- lifecycle -------------------------------------------------------
    async def async_load(self) -> None:
        """Restore a running timer after a restart/reload."""
        data = await self._store.async_load()
        if not data or not data.get("end"):
            return
        end = dt_util.parse_datetime(data["end"])
        if end is None:
            return
        if end > dt_util.utcnow():
            self.end = end
            self._schedule()
        else:
            # it expired while Home Assistant was down: do the action now
            _LOGGER.info("Timer %s expired while offline, running action now", self.entry.title)
            await self._finish()

    @callback
    def async_shutdown(self) -> None:
        """Stop tracking (keeps the stored end time, so a reload resumes)."""
        if self._unsub:
            self._unsub()
            self._unsub = None

    async def async_remove(self) -> None:
        await self._store.async_remove()

    def _schedule(self) -> None:
        if self._unsub:
            self._unsub()
        assert self.end is not None
        self._unsub = async_track_point_in_utc_time(self.hass, self._on_fire, self.end)

    async def _save(self) -> None:
        await self._store.async_save({"end": self.end.isoformat() if self.end else None})

    # -- actions ---------------------------------------------------------
    async def async_start(self) -> None:
        if not self.target:
            raise HomeAssistantError("Wybierz encję docelową / Select a target entity")
        if self.duration.total_seconds() <= 0:
            raise HomeAssistantError("Ustaw czas dłuższy niż 0 / Set a duration above 0")
        self.end = dt_util.utcnow() + self.duration
        self._schedule()
        await self._save()
        self.notify()

    async def async_cancel(self) -> None:
        self.async_shutdown()
        self.end = None
        await self._save()
        self.notify()

    async def _on_fire(self, _now: datetime) -> None:
        self._unsub = None
        await self._finish()

    async def _finish(self) -> None:
        self.end = None
        await self._save()
        self.notify()
        if not self.target:
            _LOGGER.warning("Timer %s finished but no target entity is selected", self.entry.title)
            return
        try:
            await self.hass.services.async_call(
                "homeassistant",
                self.action,
                {"entity_id": self.target},
                blocking=True,
            )
        except Exception:  # noqa: BLE001
            _LOGGER.exception("Timer %s: action %s on %s failed", self.entry.title, self.action, self.target)
