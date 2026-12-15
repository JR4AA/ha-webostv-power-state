# LG webOS TV Power State

A Home Assistant custom integration that adds a **Power state** sensor to an LG
webOS TV that is already set up with the core
[LG webOS TV](https://www.home-assistant.io/integrations/webostv) integration.

The core integration receives the TV's webOS power state (for example `Active`,
`Screen Saver`, `Screen Off`) but does not expose it: the media player only shows
on/off, and the *Screen* switch counts the screen saver as on. This sensor shows
it, so automations can tell when the screen saver is showing.

This is a test of the approach before proposing the sensor to Home Assistant core.

## How it works

It does not open its own connection or pair with the TV. The sensor listens to the
core integration's coordinator for that TV, so it updates the moment the TV pushes
a new power state. When the core entry reloads (it then gets a new coordinator),
this entry reloads with it.

Because it uses the core integration's internals (`entry.runtime_data` being the
coordinator, with a `.client`), a Home Assistant release that changes those can
break it. Tested with Home Assistant 2026.12.2 (aiowebostv 2.0.1).

## Sensor

`sensor.<tv>_power_state`, an enum sensor:

| State | webOS power state |
|---|---|
| `active` | Active (picture showing) |
| `screen_saver` | Screen Saver |
| `screen_off` | Screen Off |
| `active_standby` | Active Standby |
| `suspend` | Suspend |
| `power_off` | Power Off |
| `disconnected` | No connection to the TV (LG TVs close it in standby) |

Attributes `raw_state`, `processing` and `reason` carry the TV's raw values. An
unmapped raw state leaves the sensor unknown and logs one warning; please open an
issue with the `raw_state`.

## Installation

Add this repository as a custom integration repository (HACS or the Home Assistant
marketplace), install it, restart Home Assistant, then add **LG webOS TV Power
State** under Settings → Devices & services and pick the TV.
