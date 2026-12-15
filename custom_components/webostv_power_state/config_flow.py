"""Config flow for LG webOS TV power state."""

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
)

from .const import CONF_WEBOSTV_ENTRY_ID, DOMAIN, WEBOSTV_DOMAIN


class WebOsTvPowerStateConfigFlow(ConfigFlow, domain=DOMAIN):
    """Pick the LG webOS TV to add a power state sensor to."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose a webostv config entry."""
        tvs = {
            e.entry_id: e.title
            for e in self.hass.config_entries.async_entries(WEBOSTV_DOMAIN)
            if e.source != "ignore"
        }
        configured = {
            e.data[CONF_WEBOSTV_ENTRY_ID] for e in self._async_current_entries()
        }
        available = {k: v for k, v in tvs.items() if k not in configured}
        if not tvs:
            return self.async_abort(reason="no_tvs")
        if not available:
            return self.async_abort(reason="already_configured")

        if user_input is not None:
            entry_id = user_input[CONF_WEBOSTV_ENTRY_ID]
            await self.async_set_unique_id(entry_id)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=available[entry_id], data={CONF_WEBOSTV_ENTRY_ID: entry_id}
            )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_WEBOSTV_ENTRY_ID): SelectSelector(
                        SelectSelectorConfig(
                            options=[
                                SelectOptionDict(value=k, label=v)
                                for k, v in available.items()
                            ]
                        )
                    )
                }
            ),
        )
