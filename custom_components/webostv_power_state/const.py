"""Constants for the LG webOS TV power state integration."""

import logging

DOMAIN = "webostv_power_state"
WEBOSTV_DOMAIN = "webostv"
CONF_WEBOSTV_ENTRY_ID = "webostv_entry_id"

LOGGER = logging.getLogger(__package__)

# Raw webOS power states (com.webos.service.tvpower/power/getPowerState)
# mapped to sensor enum options.
POWER_STATES: dict[str, str] = {
    "Active": "active",
    "Screen Saver": "screen_saver",
    "Screen Off": "screen_off",
    "Active Standby": "active_standby",
    "Suspend": "suspend",
    "Power Off": "power_off",
}
STATE_DISCONNECTED = "disconnected"
OPTIONS = [*POWER_STATES.values(), STATE_DISCONNECTED]
