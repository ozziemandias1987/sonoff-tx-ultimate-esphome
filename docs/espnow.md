# ESP-NOW v2 — direct state synchronization

ESP-NOW links use ESPHome's [ESP-NOW component](https://esphome.io/components/espnow/) and [Packet Transport](https://esphome.io/components/packet_transport/), with a peer address, shared-secret encryption and rolling codes. Check documentation for the tested ESPHome version; later versions may change component APIs.

The application uses a single authoritative physical relay per controlled load. Remote panels submit explicit ON/OFF requests and display the state reported by that owner. It does not bounce toggle events in a loop.

## One owner, multiple remotes

```mermaid
flowchart LR
  A["txu-remote · EU 3-gang\nL1 local\nL2 → owner L1\nL3 → owner L2"]
  B["txu-owner · EU 2-gang\nL1, L2 physical owner"]
  C["txu-extra · EU 4-gang\nL1 → owner L1\nL2–L4 local"]
  A <-->|"peer link A"| B
  C <-->|"peer link B"| B
```

For the pair, use `txu-espnow-owner.yaml` and `txu-espnow-remote.yaml`.

For the three-node example, use `txu-espnow-owner-nplus1.yaml`, `txu-espnow-remote.yaml`, and exactly one of `txu-espnow-extra-remote.yaml` or `txu-espnow-extra-mirror.yaml`.

The owner has one state sensor per physical relay, one transport per peer and one command binding per (peer, controlled relay). This pattern scales by configuration; only the two- and three-node topologies have been physically tested. Practical limits depend on radio/channel, peer capacity, timing and resources. No performance guarantee beyond the tested deployments.

## Configure peers

Set these secrets to the actual Wi-Fi station MAC addresses:

| Secret | Device name in the samples |
|---|---|
| `espnow_owner_mac` | `txu-owner` |
| `espnow_remote_mac` | `txu-remote` |
| `espnow_extra_mac` | `txu-extra` |

Use matching `peer_*_name` substitutions if changing node names. Use a unique strong `espnow_password` for the trusted deployment and matching credentials at both ends of each link. The example uses one shared secret, not per-peer secret separation. All peers must be on the same Wi-Fi channel; Wi-Fi determines ESP-NOW channel when Wi-Fi is enabled. Do not reuse example keys or MACs.

## Protocol

For owner relay L1:

- `txu2_l1_state` reports the owner state.
- `txu2_l1_on` and `txu2_l1_off` carry separate request pulses.
- Each remote links to the required owner slot, independent of its own touch field number.
- The owner receives commands from its configured provider; repeating the same ON or OFF request is idempotent while no other request changes the state.

The 600 ms request pulse spans multiple 250 ms update intervals. The remote publishes switch state only from the owner's reported state, not optimistically when a command is sent. The availability diagnostic uses the timestamp of raw state reports. Link timeout is 3000 ms by default.

When receiving no fresh state, the remote blocks further requests and hides stale LED status. Its virtual switch retains the last published value rather than being automatically toggled OFF. Local relays still work. Fresh reports allow synchronization to resume.

## Remote versus Mirror

| Role | Public switch | Own physical relay |
|---|---|---|
| Local/owner | Local physical relay's logical state | Controlled locally or by accepted remote commands |
| Remote | Confirmed owner state | Not used for remote control |
| Mirror | Confirmed owner state | Follows confirmed owner reports, boots OFF, holds last state during link loss |

The extra-remote example explicitly initializes its physically wired L1 output OFF; the other two remote fields in the mixed 3-gang example do not define local relays. Review unused GPIO behavior on your actual hardware. Do not use any of these modes as safety interlocks or redundant protection.

Mirror has no feedback loop: its GPIO is internal and never emits an owner command. Its physical load can remain ON during a communication outage; design the application accordingly.

## Limitations and testing

- This is not a reliable exactly-once command queue or a distributed consensus protocol. A request can be missed; very fast presses may be coalesced or ignored while a send script is still running.
- Concurrent accepted commands have no total order across panels. The owner is the final authority; all remotes converge to the state actually reported by the owner after traffic settles.
- The initial state of a received command is not treated as a fresh press. The boot guard blocks request handling during initialization.
- No Home Assistant round trip is needed for ESP-NOW commands, but successful operation depends on radio/channel conditions. Automatic nightlight depends on valid time.
- For installation-specific changes, validate and compile before flashing. Verify local and remote commands, HA commands, link loss/recovery, rapid input, and restart on your hardware.
