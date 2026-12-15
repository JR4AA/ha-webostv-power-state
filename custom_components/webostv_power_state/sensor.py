"""Power state sensor for an LG webOS TV."""

from typing import Any, cast, override

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_WEBOSTV_ENTRY_ID,
    LOGGER,
    OPTIONS,
    POWER_STATES,
    STATE_DISCONNECTED,
    WEBOSTV_DOMAIN,
)

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the power state sensor."""
    tv_entry = cast(
        ConfigEntry, hass.config_entries.async_get_entry(entry.data[CONF_WEBOSTV_ENTRY_ID])
    )
    # attach to the TV device owned by the webostv entry; a device info would
    # create a separate device for this entry instead
    device = dr.async_get(hass).async_get_device_by_identifier(
        (WEBOSTV_DOMAIN, cast(str, tv_entry.unique_id)), tv_entry.entry_id
    )
    async_add_entities([WebOsTvPowerStateSensor(tv_entry, device)])


class WebOsTvPowerStateSensor(CoordinatorEntity, SensorEntity):
    """The TV's webOS power state: active, screen saver, screen off, ..."""

    _attr_has_entity_name = True
    _attr_translation_key = "power_state"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = OPTIONS

    def __init__(
        self, tv_entry: ConfigEntry, device: dr.DeviceEntry | None
    ) -> None:
        """Attach to the webostv entry's coordinator and device."""
        coordinator = tv_entry.runtime_data
        super().__init__(coordinator)
        self._client = coordinator.client
        self._attr_unique_id = f"{tv_entry.unique_id}_power_state"
        self.device_entry = device
        self._unknown_logged: set[str] = set()

    @property
    def _power_state(self) -> dict[str, Any]:
        return self._client.tv_state.power_state or {}

    @property
    @override
    def native_value(self) -> str | None:
        """Return the mapped power state."""
        if not self._client.is_connected():
            # LG TVs close the connection when they go to standby
            return STATE_DISCONNECTED
        raw = self._power_state.get("state")
        if raw is None:
            return None
        if (value := POWER_STATES.get(raw)) is None and raw not in self._unknown_logged:
            self._unknown_logged.add(raw)
            LOGGER.warning("Unknown webOS power state %r, please report it", raw)
        return value

    @property
    @override
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the raw webOS power state, for states not mapped yet."""
        return {
            "raw_state": self._power_state.get("state"),
            "processing": self._power_state.get("processing"),
            "reason": self._power_state.get("reason"),
        }
