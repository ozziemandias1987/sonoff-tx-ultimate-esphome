# Changelog

## v1.0.0 (release candidate — 2027-01-01)

- Unified physical layout, touch field and LED rendering packages for EU 1–4 gang.
- ESP-NOW v2 owner-authoritative state, explicit ON/OFF requests, freshness diagnostics, and one transport per peer.
- Reusable Remote and Mirror bindings and example three-node configurations.
- Short touch guard (150 ms) and momentary sensor pulse (120 ms); boot/invalid-position touch guard.
- Automatic nightlight routed through the same time/sun logic, with separate manual override.
- Local UART component retained from the tested installation; upstream attribution preserved.
- Nine anonymized profiles, English and Polish documentation, static checks and ESPHome compile CI.
- Private source configuration, real network IDs, credentials, firmware images and migration scripts excluded.

The physical reference deployment passed regression on all four final devices. All nine separate sanitized examples passed ESPHome 2026.12.3 validation and compilation in [CI run 53153231459](https://github.com/ozziemandias1987/sonoff-tx-ultimate-esphome/actions/runs/53153231459). See [validation](docs/validation.md) for precise hardware test coverage and remaining release gates.
