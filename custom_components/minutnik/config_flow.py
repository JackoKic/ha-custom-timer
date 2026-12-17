"""Config flow: name, entity to switch, default action."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    EntitySelector,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import ACTIONS, CONF_ACTION, CONF_TARGET, DEFAULT_ACTION, DOMAIN


class MinutnikConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return MinutnikOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            name = user_input.pop("name")
            return self.async_create_entry(title=name, data=user_input)
        schema = vol.Schema(
            {
                vol.Required("name", default="Minutnik"): str,
                vol.Required(CONF_TARGET): EntitySelector(),
                vol.Required(CONF_ACTION, default=DEFAULT_ACTION): SelectSelector(
                    SelectSelectorConfig(
                        options=ACTIONS,
                        translation_key="action",
                        mode=SelectSelectorMode.DROPDOWN,
                    )
                ),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)


class MinutnikOptionsFlow(OptionsFlow):
    """Change the target entity later."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        current = self.config_entry.options.get(
            CONF_TARGET, self.config_entry.data[CONF_TARGET]
        )
        schema = vol.Schema(
            {vol.Required(CONF_TARGET, default=current): EntitySelector()}
        )
        return self.async_show_form(step_id="init", data_schema=schema)
