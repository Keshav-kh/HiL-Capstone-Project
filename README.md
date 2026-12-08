# Hardware-in-the-Loop Telemetry Bridge

**Penn State University capstone project · 2026 · Team 1**

This project connects simulator environments to a physical Raspberry Pi training kit. Simulator-specific publishers send telemetry to a Windows relay, which forwards it over a direct Ethernet connection to the Pi and its attached hardware.

## Project team

- Micah DeVore
- Brayden Kushner
- Logan Impink
- Viraj Mishra
- Keshav Khandelwal

## System overview

```text
ANS 2.0 / ASHERAH / ARCADE
            |
  Simulator-specific publisher
            |
         MQTT/TLS
            |
  Windows universal relay
            |
  Direct Ethernet (TCP)
            |
 Raspberry Pi controller
            |
       GPIO / I2C kit
```

The current Ethernet link uses `192.168.77.1/24` on Windows and `192.168.77.2/24` on the Raspberry Pi. The Pi controller listens on TCP port `5000`.

## Current validation

| Component | Status |
|---|---|
| ANS 2.0 telemetry to the rebuilt board | Validated end to end |
| Pi display, LEDs, fans, buzzer, and stepper | Validated individually |
| ASHERAH integration | Not yet validated end to end; confirm the active VM endpoint and node IDs |
| ARCADE integration | Migration template only; confirm PLC ports and register addresses before use |

The hardware mapping and latest system notes are in [`docs/00_REPOSITORY_STATUS.md`](docs/00_REPOSITORY_STATUS.md) and [`docs/CURRENT_SYSTEM_STATUS_AND_PINOUT.pdf`](docs/CURRENT_SYSTEM_STATUS_AND_PINOUT.pdf).

## Getting started

1. Review the [current system status](docs/00_REPOSITORY_STATUS.md).
2. Configure the direct Ethernet connection using the [Ethernet setup guide](docs/01_ETHERNET_SETUP.md).
3. Install dependencies for the machines and simulator you plan to use:

   | Environment | Setup |
   |---|---|
   | Raspberry Pi | Run `bash raspberry_pi/setup_pi.sh` on the Pi |
   | Windows relay | `python -m pip install -r windows/requirements.txt` |
   | ANS 2.0 publisher | `python -m pip install -r simulators/ans2/requirements.txt` |
   | ASHERAH publisher | `python -m pip install -r simulators/asherah/requirements.txt` |
   | ARCADE publisher | `python -m pip install -r simulators/arcade/requirements.txt` |

4. Start the Pi controller before the Windows relay. Follow the [required startup order](docs/02_START_ORDER.md).
5. Use the README or scripts in the selected simulator's folder for simulator-specific configuration.

Hardware component checks are in [`raspberry_pi/tests/`](raspberry_pi/tests/) and require the corresponding Raspberry Pi hardware.

## Repository guide

| Path | Contents |
|---|---|
| [`docs/`](docs/) | Current Ethernet setup, system status, and operating notes |
| [`raspberry_pi/`](raspberry_pi/) | Pi controller, setup script, and hardware checks |
| [`simulators/`](simulators/) | ANS 2.0, ASHERAH, and ARCADE publishers |
| [`windows/`](windows/) | Windows telemetry relay and packet test scripts |
| [`archive/`](archive/) | Historical project files and superseded guides; not current operating instructions |

## Security and project limits

The public MQTT broker used in the proof of concept is for testing only. Use an authenticated, private broker for any deployment beyond the capstone environment. Never commit credentials, private keys, passwords, or institutional tokens.

This is an academic prototype. Verify the wiring, simulator endpoints, and PLC addresses in the current documentation before operating the hardware. ASHERAH and ARCADE have not been validated end to end on the rebuilt board.
