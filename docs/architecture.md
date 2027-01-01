# Architecture

The root device YAML chooses the physical geometry and independently binds each touch field to its logical switch. Common packages do not know the room name, number of peers, or whether a field controls its local relay.

```mermaid
flowchart TD
  U["UART touch component"] --> G["touch_action: boot + position + lock guard"]
  G --> V["Vibration"]
  G --> D["handle_touch: layout range"]
  D --> T["Touchfield pulse"]
  T --> S{"Field role"}
  S --> L["Local GPIO relay"]
  S --> R["Virtual switch → explicit request"]
  R --> O["Remote owner GPIO"]
  O --> C["Confirmed owner state"]
  C --> R
  C --> M["Optional mirror GPIO"]
  L --> LED["Shared LED renderer"]
  R --> LED
  N["Sun / HA time + manual nightlight"] --> LED
```

| Package | Responsibility |
|---|---|
| `common_hardware.yaml`, `common_pins.yaml` | Tested ESP32/ESP-IDF platform, UART component and EU pins |
| `common.yaml`, `globals.yaml`, `defaults.yaml` | Identity, logger, runtime state and tunable defaults |
| `common_outputs.yaml` | Haptic output, touch power, LED strip and nightlight switches |
| `touch_uart.yaml`, `common_scripts.yaml` | UART event dispatch, touch gate, LED renderer and automatic light |
| `fields/touch.yaml` | Momentary sensor and logical switch toggle |
| `fields/local_relay.yaml` | Local GPIO output; initially OFF |
| `layouts/eu_*gang.yaml` | Touch ranges, physical LED segments and startup |
| `layouts/touch_range.yaml`, `led_field.yaml`, `led_finish.yaml` | Reusable geometry/rendering actions |
| `espnow/transport.yaml` | One unicast Packet Transport per peer |
| `espnow/owner_state.yaml` | One authoritative source per shared relay |
| `espnow/owner_commands.yaml` | One command receiver pair per peer and relay |
| `espnow/remote_slot.yaml` | One virtual field with state freshness and command pulse |
| `espnow/remote_mirror.yaml` | Optional physical follower, not another owner |
| `network.yaml`, `location.yaml` | Installation values read from secrets |

## Behavior

After a three-second startup delay, the selected layout enables touch and initializes momentary states. Only positions 1–10 are accepted. A valid press triggers a haptic pulse and the relevant logical field; repeat presses inside the 150 ms lock are ignored. The 120 ms sensor pulse is short enough to clear before the touch gate releases. Arbitrary rates are not guaranteed.

The LED renderer uses a shared 28-pixel LED strip, with zero-indexed inclusive ranges defined per hardware layout. It paints active, available fields in the active color and inactive available fields with their locator color when automatic or manual nightlight is active. Unavailable remote fields do not show stale status. A final step turns the strip off when no field is active and neither nightlight is active.

The automatic nightlight checks the Home Assistant time source and the solar horizon on boot, time sync, scheduled refresh, sunrise and sunset. It is OFF until the time source is valid or when automatic nightlight is disabled. The manual override is independent; it restores OFF.

## Field binding

For each slot, the root substitutions `field_lN_switch` and `field_lN_available` select the logical switch and availability expression; layout geometry does not change.

- Local: `relay_N` and `true`. Include touch + local relay.
- Remote: `virt_N` and `id(remote_lN_online).state`. Include touch + remote slot.
- Mirror: same logical binding as Remote, plus `remote_mirror.yaml` for the physical relay GPIO. Do not include a separate local relay for the same pin.

## Physical scope

The published mappings come from the reference EU devices and are not a guarantee of other PCB revisions. GPIO5 is a strapping pin; the tested configuration uses it for the panel power control. Do not repurpose it or change framework/hardware assumptions without validating the board. See [validation](validation.md).
