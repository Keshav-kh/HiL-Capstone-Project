# HiL Telemetry Bridge: ANS 2.0, ASHERAH, ARCADE → Raspberry Pi

GitHub-ready handoff for the Penn State HiL prototype. The repository contains validated code, hardware tests, VM bootstrap scripts, a physical Windows relay, Raspberry Pi controllers, and detailed PDF guides.

## Architecture

```text
Simulator VM / host
  → simulator-specific reader/publisher
  → MQTT/TLS or approved transport
  → physical Windows universal relay
  → direct Ethernet TCP/JSON
  → Raspberry Pi hardware controller
```

- Windows USB-C Ethernet: `192.168.77.1/24`
- Raspberry Pi `eth0`: `192.168.77.2/24`
- Raspberry Pi TCP receiver: port `5000`
- Temporary broker used in the proof of concept: `broker.hivemq.com:8883`

## Start here

1. Read [`docs/CURRENT_SYSTEM_STATUS_AND_PINOUT.pdf`](docs/CURRENT_SYSTEM_STATUS_AND_PINOUT.pdf) and [`docs/00_REPOSITORY_STATUS.md`](docs/00_REPOSITORY_STATUS.md).
2. Follow [`docs/01_ETHERNET_SETUP.md`](docs/01_ETHERNET_SETUP.md).
3. Run Pi component tests in [`raspberry_pi/tests/`](raspberry_pi/tests/).
4. Choose a simulator:
   - [`simulators/ans2/`](simulators/ans2/)
   - [`simulators/asherah/`](simulators/asherah/)
   - [`simulators/arcade/`](simulators/arcade/)
5. Start the Pi controller **before** the Windows relay.

## Validated current board mapping

| Device | Connection |
|---|---|
| HT16K33 display | I2C `0x70` |
| MCP23017 | I2C `0x20` |
| Power LEDs | MCP B0-B3 = library pins `8,9,10,11` |
| RGB 1 | MCP red/green/blue = `5,6,7` |
| RGB 2 | MCP red/green/blue = `2,4,3` |
| Fan 1 | BCM18, physical pin 12 |
| Fan 2 | BCM5, physical pin 29 |
| Passive buzzer | BCM25, physical pin 22 |
| TB6612 stepper | BCM17,27,22,24 |

## Tested status

- ANS 2.0 → MQTT → Windows relay → Ethernet → Pi: validated.
- Pi display, power LEDs, both RGBs, both fans, passive buzzer, and stepper: individually validated on the current layout.
- ASHERAH: NOT validated end-to-end on the current rebuilt board. Publisher and adapter are templates requiring endpoint, node-ID, and hardware validation.
- ARCADE: current Ethernet migration template included; not yet validated end-to-end on the rebuilt board. Historical networking procedures are archived.

## Security and production note

The public MQTT broker is for proof-of-concept use only. Replace it with an authenticated/private broker for production. Do not commit credentials, private keys, hotspot passwords, or institutional tokens.

Visuals generated with Microsoft Copilot are in `docs/assets/` and identified in the guides.

## Documentation policy

Only `docs/` describes the current Ethernet architecture. All superseded networking methods, old pin maps, and prior PDF revisions are in `archive/` and are not current instructions.
