<div align="center">

# Universal HiL Telemetry Bridge

### ANS 2.0 · ASHERAH · ARCADE → Windows Relay → Direct Ethernet → Raspberry Pi

**A reproducible hardware-in-the-loop platform that turns simulator telemetry into visible and physical board behavior.**

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Raspberry Pi](https://img.shields.io/badge/Raspberry%20Pi-3B%2B-C51A4A?logo=raspberrypi&logoColor=white)
![Transport](https://img.shields.io/badge/Transport-MQTT%2FTLS%20%2B%20Ethernet-00A4EF)
![Current Status](https://img.shields.io/badge/ANS%202.0-End--to--end%20validated-2EA44F)
![Project type](https://img.shields.io/badge/Project-Educational%20prototype-orange)

</div>

<p align="center">
  <img src="docs/assets/universal_hil_architecture.png" alt="Universal HiL telemetry architecture" width="100%">
</p>

> [!IMPORTANT]
> **Current architecture:** simulator-specific publisher → MQTT/TLS → physical Windows universal relay → direct Ethernet → Raspberry Pi. Historical networking methods and old pin maps are retained only under [`archive/`](archive/).

---

## What this project does

This repository connects nuclear-system simulation environments to a physical Raspberry Pi demonstration board. A simulator-specific publisher reads live process values, converts them into normalized JSON, and publishes them over MQTT/TLS. The physical Windows laptop subscribes to those packets and forwards them over a dedicated Ethernet cable to the Raspberry Pi.

The Pi converts telemetry into immediate physical feedback:

| Telemetry concept | Physical output |
|---|---|
| Reactor power | Four-level LED power bar |
| Steam generator / process temperature | RGB status colors |
| Condenser or fuel temperature | 7-segment numerical display |
| Turbine / pump activity | Two variable-speed fans |
| Alarm threshold | Passive buzzer |
| Control-rod movement | TB6612-driven stepper motor |
| Telemetry loss | Six-second watchdog turns outputs off |

## Penn State capstone team

This 2026 project was developed as a Penn State University capstone by Hardware-in-the-Loop Training Kit Team 1:

- Micah DeVore
- Brayden Kushner
- Logan Impink
- Viraj Mishra
- Keshav Khandelwal

---

## System flow

```mermaid
flowchart LR
    A[ANS 2.0] --> AP[ANS Publisher]
    S[ASHERAH] --> SP[ASHERAH Publisher]
    R[ARCADE] --> RP[ARCADE Publisher]

    AP --> M[(MQTT / TLS Broker)]
    SP --> M
    RP --> M

    M --> W[Physical Windows Laptop<br/>Universal Relay<br/>192.168.77.1]
    W -->|Direct Ethernet<br/>TCP + newline JSON| P[Raspberry Pi<br/>192.168.77.2:5000]

    P --> I2C[I²C bus]
    P --> GPIO[GPIO / PWM]

    I2C --> D[HT16K33<br/>7-segment display]
    I2C --> E[MCP23017<br/>Power LEDs + RGB LEDs]
    GPIO --> F[Fan drivers<br/>Fan 1 + Fan 2]
    GPIO --> B[Passive buzzer]
    GPIO --> T[TB6612 driver<br/>Stepper motor]

    P -. 6 s without valid telemetry .-> SAFE[All outputs OFF]
```

### Why the laptop is the bridge

The simulator runs in a VM or isolated host environment, while the USB-C Ethernet adapter belongs to the physical Windows laptop. The relay joins those two worlds without requiring the simulator VM to directly own the Pi cable.

```text
Wi-Fi / Internet: simulator publisher → MQTT broker → Windows relay
Private Ethernet: Windows 192.168.77.1 → Pi 192.168.77.2:5000
```

---

## Current validation status

| Area | Status | Notes |
|---|---:|---|
| **ANS 2.0 → current rebuilt board** | ✅ Validated | Live OPC UA values reached and controlled the Pi over the Ethernet architecture. |
| **ASHERAH → current rebuilt board** | 🟡 Integration ready | Current Ethernet publisher and procedure are included; live endpoint and node IDs still require final validation. |
| **ARCADE → current rebuilt board** | 🟡 Migration ready | Current Ethernet migration template is included; active PLC host ports and registers require validation. |
| Direct Windows-to-Pi Ethernet | ✅ Validated | `192.168.77.1/24` → `192.168.77.2/24`, TCP port `5000`. |
| Display and LED bank | ✅ Validated | HT16K33 `0x70`, MCP23017 `0x20`. |
| RGB LED 1 and RGB LED 2 | ✅ Validated | Final software channel order recorded below. |
| Fan 1 and Fan 2 | ✅ Validated | Individually tested on the rebuilt board. |
| Passive buzzer | ✅ Validated | GPIO25, physical pin 22. |
| TB6612 stepper | ✅ Component tested | Live absolute positioning still requires a homing reference. |
| Six-second stale-data shutdown | ✅ Validated | Outputs clear after telemetry stops. |

> [!NOTE]
> “Integration ready” is intentionally not the same as “validated.” Only ANS 2.0 has completed the full current-board end-to-end test.

---

## The physical prototype

<table>
  <tr>
    <td width="48%" align="center">
      <img src="docs/assets/raspberry_pi_prototype.jpg" alt="Raspberry Pi prototype" width="100%"><br>
      <sub>Raspberry Pi 3 Model B+ used as the hardware controller</sub>
    </td>
    <td width="52%" align="center">
      <img src="docs/assets/breadboard_display_closeup.jpg" alt="Breadboard display close-up" width="100%"><br>
      <sub>Prototype display and I²C breadboard assembly during development</sub>
    </td>
  </tr>
</table>

> The photographs document prototype development. Use the **current pin table below**, not wire placement inferred from an older photo.

---

## Current rebuilt-board pin map

### I²C devices

| Device | Address | Function |
|---|---:|---|
| HT16K33 | `0x70` | 7-segment display |
| MCP23017 | `0x20` | Four power LEDs and two RGB LEDs |

### MCP23017 outputs

| Output | MCP pins used by Python | Confirmed order |
|---|---|---|
| Four power LEDs | `(8, 9, 10, 11)` | Red → orange → yellow → green |
| RGB LED 1 | `(5, 6, 7)` | Red, green, blue |
| RGB LED 2 | `(2, 4, 3)` | Red, green, blue |

### Direct Pi GPIO

| Device | BCM GPIO | Physical pin |
|---|---:|---:|
| Fan 1 | `18` | `12` |
| Fan 2 | `5` | `29` |
| Passive buzzer | `25` | `22` |
| TB6612 AIN1 | `17` | `11` |
| TB6612 AIN2 | `27` | `13` |
| TB6612 BIN1 | `22` | `15` |
| TB6612 BIN2 | `24` | `18` |

---

## Five-minute quick start

### First-time setup

Clone the repository on each machine that needs the code, then run that machine's commands from the repository root:

```bash
git clone https://github.com/Keshav-kh/HiL-Capstone-Project.git
cd HiL-Capstone-Project
```

On the Raspberry Pi, install the hardware dependencies and create the project virtual environment:

```bash
bash raspberry_pi/setup_pi.sh
```

On Windows, install the relay dependency:

```powershell
py -m pip install -r .\windows\requirements.txt
```

On the VM or host running the selected simulator, install its dependencies from the repository root. For example, for ANS 2.0:

```bash
python -m pip install -r simulators/ans2/requirements.txt
```

For ASHERAH or ARCADE, use `simulators/asherah/requirements.txt` or `simulators/arcade/requirements.txt` instead.

### 1. Confirm the direct Ethernet link

On the physical Windows laptop:

```powershell
ping 192.168.77.2
ssh pi@192.168.77.2
```

On the Pi:

```bash
echo $SSH_CONNECTION
sudo i2cdetect -y 1
```

Expected:

```text
SSH path: 192.168.77.1 ... 192.168.77.2 22
I²C devices: 0x20 and 0x70
```

### 2. Start the Pi controller first

From the repository root on the Pi:

```bash
source ~/reactor-env/bin/activate
python raspberry_pi/controllers/universal_safe_controller.py
```

The Pi must print:

```text
Listening 192.168.77.2 5000
```

### 3. Start the selected simulator publisher

- **ANS 2.0:** [`simulators/ans2/`](simulators/ans2/)
- **ASHERAH:** [`simulators/asherah/`](simulators/asherah/)
- **ARCADE:** [`simulators/arcade/`](simulators/arcade/)

### 4. Start the physical Windows relay

From the repository root on Windows:

```powershell
py .\windows\universal_simulator_relay.py
```

### 5. Confirm board response

The relay should print forwarded packets and the Pi should update the physical outputs. Stop the publisher and verify that the board clears after six seconds.

---

## Safe synthetic test before starting a simulator

With the Pi controller listening, run:

```powershell
.\windows\test_packet_ans2.ps1
```

Expected behavior:

- Display shows `33.3`
- Three power LEDs illuminate at 80%
- RGB states update
- Both fans run
- Buzzer stays silent below 100%
- Outputs switch off after six seconds

---

## Repository map

```text
.
├── README.md                         # You are here
├── docs/                             # Current Ethernet docs and master status
│   ├── CURRENT_ETHERNET_SYSTEM_MASTER.pdf
│   ├── 00_REPOSITORY_STATUS.md
│   ├── 01_ETHERNET_SETUP.md
│   └── assets/
├── simulators/
│   ├── ans2/                         # Validated ANS publisher and VM bootstrap
│   ├── asherah/                      # Current Ethernet integration code
│   └── arcade/                       # Current Ethernet migration template
├── windows/
│   ├── universal_simulator_relay.py
│   └── test_packet_*.ps1
├── raspberry_pi/
│   ├── controllers/                  # Current Pi receiver/controller
│   ├── tests/                        # One-component-at-a-time hardware tests
│   └── setup_pi.sh
└── archive/                          # Historical only: old guides, photos, methods
```

---

## Documentation

| Document | Purpose |
|---|---|
| [`CURRENT_ETHERNET_SYSTEM_MASTER.pdf`](docs/CURRENT_ETHERNET_SYSTEM_MASTER.pdf) | Authoritative current architecture, pin map, and validation status |
| [`00_REPOSITORY_STATUS.md`](docs/00_REPOSITORY_STATUS.md) | Exact tested/not-tested status |
| [`01_ETHERNET_SETUP.md`](docs/01_ETHERNET_SETUP.md) | Windows and Pi static Ethernet setup and recovery |
| [`02_START_ORDER.md`](docs/02_START_ORDER.md) | Required service startup sequence |
| [`03_ARCADE_ETHERNET_CURRENT.md`](docs/03_ARCADE_ETHERNET_CURRENT.md) | Current ARCADE Ethernet migration direction |

Older documents are intentionally stored under [`archive/`](archive/) and may contain previous wiring or networking details.

---

## Reliability behavior

The Pi controller uses a **six-second telemetry watchdog**:

```text
Valid packet arrives → update hardware and refresh watchdog
No valid packet for 6 s → display clear + LEDs off + fans off + buzzer silent
```

This prevents stale simulator values from continuing to drive the physical demonstration.

### Known operational issue

If the display raises:

```text
OSError: [Errno 5] Input/output error
```

check stable power, fan-driver noise, and the I²C devices:

```bash
sudo i2cdetect -y 1
vcgencmd get_throttled
```

Do not restart the full hardware load until both `0x20` and `0x70` are visible.

---

## Security and production notes

- The public HiveMQ broker is for proof-of-concept use only.
- Do not commit credentials, private keys, hotspot passwords, Penn State credentials, or MQTT secrets.
- Use an authenticated private broker for any production deployment.
- The stepper has no homing switch, so live movement should use anchored relative positioning until a limit/home sensor is added.

See [`SECURITY.md`](SECURITY.md) for repository hygiene.

---

<div align="center">

### Project status

**Current board hardware validated · ANS 2.0 end-to-end validated · ASHERAH and ARCADE pending current-board validation**

Visual in this README was generated with Microsoft Copilot.

</div>
