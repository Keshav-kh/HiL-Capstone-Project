# ARCADE Current Ethernet Architecture

ARCADE has **not** been validated end-to-end on the current rebuilt board. The current target architecture is:

```text
ARCADE PLC / simulator → ARCADE-specific publisher → MQTT/TLS → physical Windows universal relay → direct Ethernet → Raspberry Pi
```

- Windows Ethernet: `192.168.77.1/24`.
- Raspberry Pi Ethernet: `192.168.77.2/24`.
- Pi TCP port: `5000`.
- `simulators/arcade/arcade_modbus_publisher.py` is a migration template based on earlier register work. Verify active PLC host ports and register addresses before using it.
- Do not claim ARCADE current-board validation until live packets control the rebuilt board and stale shutdown is tested.
