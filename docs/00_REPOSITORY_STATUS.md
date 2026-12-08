# Current Repository Status

## Current network architecture

```text
Simulator-specific publisher → MQTT/TLS → physical Windows universal relay → direct Ethernet → Raspberry Pi
```

- Windows USB-C Ethernet: `192.168.77.1/24`
- Raspberry Pi `eth0`: `192.168.77.2/24`
- Pi receiver: TCP `5000`

## Current rebuilt-board pin map

| Device | Current validated connection |
|---|---|
| HT16K33 | I2C `0x70` |
| MCP23017 | I2C `0x20` |
| Power LEDs | MCP B0-B3 = `8,9,10,11` |
| RGB 1 | MCP red/green/blue = `5,6,7` |
| RGB 2 | MCP red/green/blue = `2,4,3` |
| Fan 1 | BCM18, physical 12 |
| Fan 2 | BCM5, physical 29 |
| Passive buzzer | BCM25, physical 22 |
| TB6612 stepper | BCM17,27,22,24 |

## Validation status

- **ANS 2.0:** validated end-to-end with the current rebuilt board and Ethernet architecture.
- **ASHERAH:** current Ethernet publisher/controller documentation included, but not yet validated end-to-end on the current rebuilt board. Verify endpoint and node IDs in the active VM.
- **ARCADE:** current Ethernet migration template included, but not yet validated end-to-end on the current rebuilt board. Verify PLC ports/registers.
- **Component tests:** display, power LEDs, both RGB LEDs, both fans, passive buzzer, and stepper individually validated on the current rebuilt board.

## Archive policy

Everything under `archive/` is historical reference only. It may contain old pin maps, prior PDF revisions, and superseded networking methods. Do not follow archived startup instructions for the current system.
