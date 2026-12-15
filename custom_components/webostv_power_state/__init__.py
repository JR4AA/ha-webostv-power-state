"""LG webOS TV power state: a sensor for the TV's power/screen state.

Reuses the connection of the core LG webOS TV (webostv) integration: the
sensor listens to that config entry's coordinator, so there is no second
connection or pairing. When the webostv entry reloads it gets a new
coordinator, so this entry reloads with it.
"""

from contextlib import suppress

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import device_registry as dr

from .const import CONF_WEBOSTV_ENTRY_ID, DOMAIN

PLATFORMS = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up the power state sensor for one webostv config entry."""
    tv_entry = hass.config_entries.async_get_entry(entry.data[CONF_WEBOSTV_ENTRY_ID])
    if tv_entry is None:
        raise ConfigEntryNotReady(
            translation_domain=DOMAIN, translation_key="tv_entry_missing"
        )
    if tv_entry.state is not ConfigEntryState.LOADED:
        raise ConfigEntryNotReady(
            translation_domain=DOMAIN,
            translation_key="tv_entry_not_loaded",
            translation_placeholders={"title": tv_entry.title},
        )

    # v0.1.0 created a device of its own; the sensor now joins the TV's device
    dev_reg = dr.async_get(hass)
    for device in dr.async_entries_for_config_entry(dev_reg, entry.entry_id):
        dev_reg.async_update_device(device.id, remove_config_entry_id=entry.entry_id)

    @callback
    def _tv_entry_state_changed() -> None:
        """Reload with the TV entry, as a reload replaces its coordinator."""
        if tv_entry.state is not ConfigEntryState.LOADED:
            hass.config_entries.async_schedule_reload(entry.entry_id)

    remove = tv_entry.async_on_state_change(_tv_entry_state_changed)

    def _remove_listener() -> None:
        # the TV entry drops its listeners when it unloads
        with suppress(ValueError):
            remove()

    entry.async_on_unload(_remove_listener)

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
