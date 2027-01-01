# Validation and known test scope

## Reference deployment — 2027-01-01

ESPHome 2026.12.3, ESP-IDF 6.1.1, EU TX Ultimate. Four panels in a live Home Assistant installation. Source snapshot was exported after all final regression tests reported PASS and verified against its SHA-256 on the hypervisor.

| Hardware | Reference role at final regression | Validation / compile / OTA | Physical results |
|---|---|---|---|
| 1-gang | Local | PASS / PASS / PASS | PASS |
| 2-gang | Owner (2 relays) | PASS / PASS / PASS | PASS |
| 3-gang | Mixed local + two remote fields | PASS / PASS / PASS | PASS |
| 4-gang | Local | PASS / PASS / PASS | PASS |

Final regression covered local and rapid touch, field selection, two-sided ESP-NOW operation, synchronization with Home Assistant, restarts and nightlight as reported by the owner. Peak build utilization across these four firmware images: 28.5% RAM and 50.6% Flash.

Earlier physical tests on the same unified architecture covered:
- One owner plus two remotes with different gang counts.
- Third-node remote-only control and physical mirror following owner state, including restart.
- Restoration to original pair and standalone fourth device, with subsequent regression PASS.

Those three-node tests preceded the final common touch timing and nightlight adjustment. Do not claim that they were repeated afterward.

## Sanitized repository examples

| Profile | Status at packaging |
|---|---|
| 1-/4-gang standalone | Derived from final physically tested configuration |
| 2-gang owner + 3-gang remote | Derived from final physically tested configuration |
| 2-/3-gang standalone | Generic packages and geometry tested; exact new standalone public profiles need compile and hardware validation |
| n+1 owner + extra remote/mirror | Based on physically tested unified pilot; common packages taken from final revision; need compile and final hardware retest |

The sanitized examples remove private network overrides and replace installation-specific peer settings. The copied active shared package code and UART source match the reference, except for removal of a single unreferenced default substitution and addition of generic network/location YAML. Unused legacy pinout files are omitted. No binary from the private installation is included.

## Reproduce checks

Static checks (standard library only):

```sh
python3 -m unittest discover -s tests -v
```

The test suite checks reachable includes, field-role binding, touch range coverage, LED bounds, peer/command maps, example secret keys, timings and absence of common private identifiers. It does not execute ESPHome code or validate firmware behavior.

Run GitHub Actions `Validate ESPHome profiles` in the private repository before public release. The matrix runs `esphome config` and `esphome compile` separately for all nine profiles using dummy credentials and the pinned image. No action uploads firmware. These checks are pending until the workflow has actually executed successfully.

## Release gate

- [x] Final live reference regression reported PASS.
- [x] Verified source export and creation of anonymized examples.
- [x] Seven initial static tests PASS; 37 YAML/YML parsed with ESPHome tags accepted and duplicate-key checking; targeted private-identifier scan PASS.
- [ ] ESPHome validation and successful compile of all nine public profiles.
- [ ] Confirm provenance and license of historic YAML / additional imported material; confirm licensing decision for original contributions.
- [ ] Review private repo commit, visibility, docs and Git history for private data.
- [ ] Tag and publish v1.0.0 after approval.

For a real installation, replace every dummy secret; select compatible hardware and correctly match peer names/station MAC addresses. Retain a functional rollback image outside the repo.
