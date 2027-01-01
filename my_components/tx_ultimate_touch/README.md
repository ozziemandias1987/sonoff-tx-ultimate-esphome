# TX Ultimate touch UART component

Local ESPHome external component, derived from [SmartHome-yourself/sonoff-tx-ultimate-for-esphome](https://github.com/SmartHome-yourself/sonoff-tx-ultimate-for-esphome). See the preserved [MIT license](LICENSE) and [repository notices](../../NOTICE.md).

This project retains a modified UART decoder from the tested installation. It accepts a seven-byte frame, maintains parser state across loops, and limits the amount of serial input processed per loop. The shared YAML invokes the positional touch handler for press events; release and long/full-touch events do not switch a relay in the supplied profiles.

The original upstream commit has not been identified; the retained CODEOWNERS declaration is historical attribution, not an endorsement of this project.
