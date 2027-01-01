# Sonoff TX Ultimate — ESPHome EU

[![Validate ESPHome profiles](https://github.com/ozziemandias1987/sonoff-tx-ultimate-esphome/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/ozziemandias1987/sonoff-tx-ultimate-esphome/actions/workflows/validate.yml)

[Polski](README.pl.md) · [Architecture](docs/architecture.md) · [ESP-NOW guide](docs/espnow.md) · [Validation](docs/validation.md)

Modular ESPHome configurations for the **European (EU) Sonoff TX Ultimate**, with one to four touch fields and optional direct ESP-NOW control between devices. The same touch dispatcher and LED renderer work for local physical relays, remote virtual switches and physical relay mirrors.

The project grew out of an actual Home Assistant installation, rather than a collection of untested example automations. It builds on the original TX Ultimate touch UART component by [SmartHome yourself](https://github.com/SmartHome-yourself/sonoff-tx-ultimate-for-esphome). This is an independent community project, not official SONOFF firmware.

## Features

- EU 1-, 2-, 3- and 4-gang profiles with shared hardware definitions.
- Local touch control, independent of Home Assistant.
- Positional input, haptic feedback, and configurable short touch guard.
- Shared 28-pixel LED indicator renderer, automatic sunset/sunrise locator and manual nightlight.
- ESP-NOW v2: explicit ON/OFF requests and authoritative owner relay reports instead of reciprocal toggle events.
- One physical owner can share a relay with multiple peers, independently of gang count.
- A remote field can be virtual-only or mirror confirmed owner state onto its own physical GPIO.
- Per-field ESP-NOW connectivity diagnostic and stale-state handling.

## Which profile?

| File | Hardware | Field mapping |
|---|---|---|
| `txu-1gang.yaml` | EU 1-gang | L1 local |
| `txu-2gang.yaml` | EU 2-gang | L1–L2 local |
| `txu-3gang.yaml` | EU 3-gang | L1–L3 local |
| `txu-4gang.yaml` | EU 4-gang | L1–L4 local |
| `txu-espnow-owner.yaml` | EU 2-gang | L1–L2 owner for one remote |
| `txu-espnow-remote.yaml` | EU 3-gang | L1 local, L2/L3 control owner L1/L2 |
| `txu-espnow-owner-nplus1.yaml` | EU 2-gang | Owner with two peers |
| `txu-espnow-extra-remote.yaml` | EU 4-gang | L1 remote-only; L2–L4 local |
| `txu-espnow-extra-mirror.yaml` | EU 4-gang | L1 remote with physical follower; L2–L4 local |

Use **one** profile per physical device. The two owner profiles are alternatives, as are the two extra-node profiles. The examples share names intentionally so that a role can be switched without changing the configured counterpart.

### Pair example

```mermaid
flowchart LR
  R["EU 3-gang remote\nL1 local · L2 and L3 virtual"] <-->|"commands / confirmed state"| O["EU 2-gang owner\nL1 and L2 physical"]
  O -.- H["Home Assistant"]
  R -.- H
```

A third panel may join the same owner without changing the existing remote. See the [ESP-NOW guide](docs/espnow.md) for role selection, MAC/name settings, link behavior and limitations.

## Getting started

**Hardware scope:** these configurations target EU units using the tested ESP32 pin mapping. Not verified on US variants or every possible board revision. This repository is a software project, not a mains wiring or flashing-hardware guide. Only apply it to correctly installed, compatible hardware. Incorrect firmware or a pin mismatch can operate a load unexpectedly; use a qualified electrical professional for mains work.

The deployed reference implementation used ESPHome **2026.12.3**, ESP-IDF 6.1.1 and the local touch component. Do not assume compatibility with an arbitrary ESPHome upgrade.

1. Copy the complete repository into a local ESPHome configuration directory, keeping `packages/` and `my_components/` next to the device YAMLs.
2. Copy `secrets.example.yaml` to `secrets.yaml`. Replace the dummy values with unique deployment credentials and coordinates. Never commit your actual secrets. If integrating into an existing ESPHome installation, merge the keys into its existing secrets file instead of overwriting it.
3. Choose a matching profile. Change `name` and `friendly_name` as required. For ESP-NOW, update the peer name substitutions and station MACs on the corresponding devices. Keep all peers on the same Wi-Fi radio channel.
4. Validate and compile without uploading:

```sh
esphome config txu-1gang.yaml
esphome compile txu-1gang.yaml
```

5. Review the selected physical relay map, keep a known-good rollback image, then use ESPHome's appropriate installation/update workflow for your device. These profiles assume an ESPHome-compatible target; no prebuilt flash images are distributed.

The public examples use normal ESPHome address discovery; if your network requires a static address or custom `wifi.use_address`, override it privately on that device. A matching ESPHome node name is needed for API and peer-provider resolution.

All sample MACs and credentials in `secrets.example.yaml` serve only schema/compile checks. They are intentionally non-production placeholders.

## Adjusting behavior

Override substitutions in the individual device YAML, not in every package:

| Substitution | Default |
|---|---|
| `touch_lock_time` | 150 ms (global per device) |
| `button_on_time` | 120 ms |
| `vibra_time` | 150 ms |
| `led_brightness` | 0.2 |
| `button_color` | red `{100,0,0}` |
| `nightlight_color` | blue `{0,0,100}` |
| `nightlight_default_enabled` | true |
| `espnow_update_interval` | 250 ms |
| `espnow_command_pulse` | 600 ms |
| `espnow_state_timeout_ms` | 3000 ms |

RGB values are percentages; LED brightness is a fraction. The touch pulse should finish before the touch guard expires. Do not shorten the ESP-NOW command pulse independently of the transmission scheme. Manual `Nightlight Active` is separate from the automatic nightlight; it boots OFF.

## Verification and release

- Reference deployment: all four EU gang sizes compiled and installed; 1- and 4-gang standalone and a 2-/3-gang linked pair passed physical regression.
- Three-node remote and mirror examples are based on earlier physical tests of the unified architecture. Those tests preceded the final timing/nightlight change; the three-node setup was restored to the normal pair afterward.
- The standalone public 2-/3-gang examples use the tested geometry and generic local-relay package, but these exact profiles are not yet physically retested.
- All **nine public profiles** passed ESPHome 2026.12.3 configuration validation and firmware compilation in [GitHub Actions](https://github.com/ozziemandias1987/sonoff-tx-ultimate-esphome/actions/runs/53153231459). CI uses example configuration values and a freshly generated temporary API key. A static check or a successful build is not a hardware test.

Read [validation](docs/validation.md) for the full evidence and release gates.

## License and credits

Original contributions are licensed under MIT; see [LICENSE](LICENSE). The original owner-developed YAML was built around the upstream touch component, whose license and attribution are preserved in [NOTICE](NOTICE.md) and its [own license](my_components/tx_ultimate_touch/LICENSE). The exact upstream component revision is not known.

Thanks to **Robert D. Sokolowski (SmartDOM.HELP)** for sharing his working TX Ultimate configuration and touch-component variant for technical reference and review. Those reference files are not distributed in this repository.

ChatGPT contributed substantially to the architecture, implementation, review, refactoring, tests and documentation; hardware verification was performed by the project owner.

See [CONTRIBUTING.md](CONTRIBUTING.md) for reporting issues and suggesting changes.
