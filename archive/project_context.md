# ANS 2.0 to Raspberry Pi Integration - Handoff Context

## Purpose

Use this file to continue the project in a new chat without repeating the discovery and troubleshooting work.

The objective is to read live process parameters from the ANS 2.0 nuclear power plant simulator running inside a managed Linux VM, serialize the values as JSON, and continuously send them to a Raspberry Pi over a private Tailscale connection. The Raspberry Pi parses the JSON and will later use selected values to control LEDs or another hardware display.

## User environment

- ANS 2.0 runs inside a managed Linux VM accessed through Omnissa Horizon Client.
- VM hostname: `E5-V-NUC-ANS-09`
- VM user home: `/home/kqk5924`
- The VM and Raspberry Pi are not on the same local network.
- Raspberry Pi hostname: `opcua-pi`
- Raspberry Pi local IPv4 observed earlier: `10.137.65.208`
- VM local IPv4 observed earlier: `172.16.219.66`
- Direct VM-to-Pi ping and SSH over the local addresses timed out.
- Tailscale is therefore used to connect the VM and Pi.
- Raspberry Pi Tailscale IPv4: `100.93.20.9`
- Raspberry Pi receiver port: TCP `5000`

## Important behavioral preference

The user prefers instructions one step at a time while actively troubleshooting. For final documentation or setup instructions, detailed end-to-end procedures are welcome.

## What has already been proven

The following end-to-end path has worked:

```text
ANS 2.0 simulation
    -> OPC UA server
    -> Python OPC UA client on Linux VM
    -> JSON serialization
    -> Tailscale userspace transport
    -> Raspberry Pi TCP receiver
    -> JSON parsing and display
```

Live reactor values were successfully read from ANS and displayed on the Raspberry Pi.

## ANS installation and deployment

ANS is installed here:

```text
/ans20/ANS_RTW_V2.0
```

The deployment script exists here:

```text
/ans20/ANS_RTW_V2.0/ans_deploy
```

The VM account is authorized through sudoers to run the exact deployment script without a sudo password, along with limited Open vSwitch commands.

Correct deployment command for one station:

```bash
cd /ans20/ANS_RTW_V2.0
sudo /ans20/ANS_RTW_V2.0/ans_deploy 1
```

Do not run `./ans_deploy 1` without sudo. That caused Open vSwitch, routing, and iptables permission failures.

A successful deployment ends with:

```text
| Done. |
```

Relevant running containers include:

```text
01_anspro
01_ansRX
01_anshmi
01_ansRPS
machinebeat
```

Useful verification:

```bash
docker ps --format "{{.Names}}" | grep 01_
```

The process simulator is `01_anspro`. The reactor power and temperature controller is `01_ansRX`.

## OPC UA endpoint

The OPC UA endpoint discovered from the Machinebeat configuration is:

```text
opc.tcp://10.10.1.10:53530
```

Connectivity test:

```bash
nc -vz -w 5 10.10.1.10 53530
```

A successful live reactor-power read is:

```bash
python3 -c "from opcua import Client; c=Client('opc.tcp://10.10.1.10:53530'); c.connect(); print(c.get_node('ns=5;s=RX_ReactorPower').get_value()); c.disconnect()"
```

If the Python package is missing:

```bash
python3 -m pip install --user opcua
```

The message below is informational and not a failure:

```text
Requested secure channel timeout to be 3600000ms, got 600000ms instead
```

## Validated OPC UA nodes

```text
ns=5;s=CR_Position
ns=5;s=RX_ReactorPower
ns=5;s=CTRL_RXPowerSetpoint
ns=5;s=RX_ReactorPress
ns=5;s=RX_FuelTemp
ns=5;s=RX_MeanCoolTemp
```

JSON field mapping:

```text
rod_position                       -> ns=5;s=CR_Position
reactor_power                      -> ns=5;s=RX_ReactorPower
reactor_setpoint                   -> ns=5;s=CTRL_RXPowerSetpoint
reactor_pressure_pa                -> ns=5;s=RX_ReactorPress
fuel_temperature_k                 -> ns=5;s=RX_FuelTemp
mean_coolant_temperature_k         -> ns=5;s=RX_MeanCoolTemp
```

Example observed values:

```text
rod_position: 833.020523384451
reactor_power: 100.00584556646233
reactor_setpoint: 100.0
reactor_pressure: 15182853.229687331
fuel_temperature: 948.2322925727765
mean_coolant_temperature: 576.7571695201798
```

The pressure and temperature values appear consistent with pascals and kelvin, but engineering units should be confirmed against ANS model metadata before operational use. The rod-position scale is still treated as raw.

Convenience conversions used by the final bridge:

```text
pressure MPa = pressure Pa / 1,000,000
temperature C = temperature K - 273.15
```

## Tailscale on the Raspberry Pi

Tailscale was installed normally on the Pi:

```bash
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up
```

The Pi was authenticated into the same tailnet used by the VM.

Verify:

```bash
tailscale ip -4
tailscale status
```

Expected Pi Tailscale IP:

```text
100.93.20.9
```

Tailscale SSH was enabled on the Pi previously:

```bash
sudo tailscale set --ssh
```

## Tailscale on the managed VM

The user cannot install Tailscale system-wide and does not have general administrator privileges. A static Linux AMD64 archive is used.

Download or recover it with:

```bash
cd ~
curl -fL https://pkgs.tailscale.com/stable/tailscale_latest_amd64.tgz -o tailscale.tgz
tar -xzf tailscale.tgz
find ~ -maxdepth 2 -type f -name tailscale
```

A directory such as this should appear:

```text
/home/kqk5924/tailscale_1.102.4_amd64
```

Start the daemon in userspace mode:

```bash
cd /home/kqk5924/tailscale_1.102.4_amd64
./tailscaled --tun=userspace-networking --state=/home/kqk5924/ts.state --socket=/home/kqk5924/ts.sock >/home/kqk5924/ts.log 2>&1 &
```

Authenticate or resume:

```bash
./tailscale --socket=/home/kqk5924/ts.sock up
```

Test the Pi:

```bash
./tailscale --socket=/home/kqk5924/ts.sock ping 100.93.20.9
```

A response through a relay is acceptable:

```text
pong from opcua-pi via DERP(iad)
```

### Critical userspace-mode limitation

A normal Python socket such as the following times out from this VM:

```python
socket.create_connection(("100.93.20.9", 5000), timeout=5)
```

This is expected because the VM uses Tailscale userspace networking rather than a kernel tunnel. The bridge must use:

```text
tailscale --socket=/home/kqk5924/ts.sock nc 100.93.20.9 5000
```

Do not replace this with a direct Python TCP connection unless the VM gets a full Tailscale tunnel interface.

## Raspberry Pi receiver

The receiver file should be saved as:

```text
/home/pi/ans_receiver.py
```

Complete receiver code:

```python
#!/usr/bin/env python3
import json
import socket
from datetime import datetime, timezone

HOST = "0.0.0.0"
PORT = 5000


def display(data, peer):
    print("\n--- ANS Live Data ---")
    print("Local receive time:", datetime.now(timezone.utc).isoformat())
    print("Peer:", peer)
    print("Source timestamp:", data.get("timestamp"))
    print("Station:", data.get("station"))
    print("Rod position (raw):", data.get("rod_position"))
    print("Reactor power:", data.get("reactor_power"))
    print("Reactor setpoint:", data.get("reactor_setpoint"))
    print("Reactor pressure (Pa):", data.get("reactor_pressure_pa"))
    print("Reactor pressure (MPa):", data.get("reactor_pressure_mpa"))
    print("Fuel temperature (K):", data.get("fuel_temperature_k"))
    print("Fuel temperature (C):", data.get("fuel_temperature_c"))
    print(
        "Mean coolant temperature (K):",
        data.get("mean_coolant_temperature_k"),
    )
    print(
        "Mean coolant temperature (C):",
        data.get("mean_coolant_temperature_c"),
    )


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(16)
    print(f"Waiting for ANS JSON data on port {PORT}...")

    while True:
        connection, address = server.accept()
        peer = f"{address[0]}:{address[1]}"

        with connection:
            buffer = ""

            while True:
                chunk = connection.recv(4096)

                if not chunk:
                    break

                buffer += chunk.decode("utf-8", errors="replace")

                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    line = line.strip()

                    if not line:
                        continue

                    try:
                        payload = json.loads(line)
                        display(payload, peer)
                    except json.JSONDecodeError as error:
                        print("Invalid JSON:", error)
                        print("Raw line:", line)
```

Start manually:

```bash
python3 ~/ans_receiver.py
```

Verify listening port in another Pi terminal:

```bash
ss -lnt | grep 5000
```

Expected:

```text
LISTEN ... 0.0.0.0:5000
```

## VM bridge

The bridge file should be saved as:

```text
/home/kqk5924/ans_pi_bridge.py
```

Complete bridge code:

```python
#!/usr/bin/env python3
import glob
import json
import subprocess
import time
from datetime import datetime, timezone

from opcua import Client

OPCUA_ENDPOINT = "opc.tcp://10.10.1.10:53530"
PI_IP = "100.93.20.9"
PI_PORT = 5000
INTERVAL_SECONDS = 1.0
TAILSCALE_SOCKET = "/home/kqk5924/ts.sock"

NODES = {
    "rod_position": "ns=5;s=CR_Position",
    "reactor_power": "ns=5;s=RX_ReactorPower",
    "reactor_setpoint": "ns=5;s=CTRL_RXPowerSetpoint",
    "reactor_pressure_pa": "ns=5;s=RX_ReactorPress",
    "fuel_temperature_k": "ns=5;s=RX_FuelTemp",
    "mean_coolant_temperature_k": "ns=5;s=RX_MeanCoolTemp",
}


def find_tailscale():
    matches = sorted(glob.glob("/home/kqk5924/tailscale_*/tailscale"))

    if not matches:
        raise FileNotFoundError(
            "Tailscale binary not found. Re-download the static package."
        )

    return matches[-1]


def connect_opcua():
    print("Connecting to ANS OPC UA...")
    client = Client(OPCUA_ENDPOINT)
    client.connect()
    print("Connected to ANS OPC UA.")
    return client


def open_transport(tailscale_binary):
    print(f"Opening Tailscale transport to {PI_IP}:{PI_PORT}...")

    process = subprocess.Popen(
        [
            tailscale_binary,
            f"--socket={TAILSCALE_SOCKET}",
            "nc",
            PI_IP,
            str(PI_PORT),
        ],
        stdin=subprocess.PIPE,
        text=True,
        bufsize=1,
    )

    time.sleep(0.4)

    if process.poll() is not None:
        raise RuntimeError("tailscale nc exited before transport opened")

    return process


def read_payload(client):
    payload = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "station": "01",
    }

    for field, node_id in NODES.items():
        payload[field] = float(client.get_node(node_id).get_value())

    payload["reactor_pressure_mpa"] = (
        payload["reactor_pressure_pa"] / 1_000_000.0
    )
    payload["fuel_temperature_c"] = (
        payload["fuel_temperature_k"] - 273.15
    )
    payload["mean_coolant_temperature_c"] = (
        payload["mean_coolant_temperature_k"] - 273.15
    )

    return payload


def close_quietly(opcua_client, transport):
    if transport is not None:
        try:
            if transport.stdin:
                transport.stdin.close()
            transport.terminate()
            transport.wait(timeout=2)
        except Exception:
            try:
                transport.kill()
            except Exception:
                pass

    if opcua_client is not None:
        try:
            opcua_client.disconnect()
        except Exception:
            pass


def main():
    tailscale_binary = find_tailscale()
    opcua_client = None
    transport = None

    try:
        while True:
            try:
                if opcua_client is None:
                    opcua_client = connect_opcua()

                if transport is None or transport.poll() is not None:
                    transport = open_transport(tailscale_binary)

                payload = read_payload(opcua_client)
                message = json.dumps(payload, separators=(",", ":"))

                transport.stdin.write(message + "\n")
                transport.stdin.flush()

                print(message)
                time.sleep(INTERVAL_SECONDS)

            except KeyboardInterrupt:
                raise
            except Exception as error:
                print("Bridge error:", error)
                close_quietly(opcua_client, transport)
                opcua_client = None
                transport = None
                print("Retrying in 5 seconds...")
                time.sleep(5)

    except KeyboardInterrupt:
        print("\nStopping bridge...")
    finally:
        close_quietly(opcua_client, transport)


if __name__ == "__main__":
    main()
```

Start it:

```bash
python3 ~/ans_pi_bridge.py
```

The bridge should print one JSON object per second, and the Pi should print the parsed values.

## Recommended helper script for Tailscale recovery

Save this as:

```text
/home/kqk5924/start_tailscale.sh
```

```bash
#!/usr/bin/env bash
set -euo pipefail

HOME_DIR="/home/kqk5924"
TS_BIN="$(find "$HOME_DIR" -maxdepth 2 -type f -name tailscale | head -n 1)"

if [ -z "$TS_BIN" ]; then
    echo "Tailscale binary not found. Downloading..."
    cd "$HOME_DIR"
    curl -fL https://pkgs.tailscale.com/stable/tailscale_latest_amd64.tgz \
        -o tailscale.tgz
    tar -xzf tailscale.tgz
    TS_BIN="$(find "$HOME_DIR" -maxdepth 2 -type f -name tailscale | head -n 1)"
fi

TS_DIR="$(dirname "$TS_BIN")"

if [ ! -S "$HOME_DIR/ts.sock" ]; then
    "$TS_DIR/tailscaled" \
        --tun=userspace-networking \
        --state="$HOME_DIR/ts.state" \
        --socket="$HOME_DIR/ts.sock" \
        >"$HOME_DIR/ts.log" 2>&1 &
    sleep 2
fi

"$TS_BIN" --socket="$HOME_DIR/ts.sock" up
"$TS_BIN" --socket="$HOME_DIR/ts.sock" ping -c 1 100.93.20.9
```

Enable and run:

```bash
chmod +x ~/start_tailscale.sh
~/start_tailscale.sh
```

## Recommended one-command VM launcher

Save as:

```text
/home/kqk5924/start_ans_pi.sh
```

```bash
#!/usr/bin/env bash
set -euo pipefail

cd /ans20/ANS_RTW_V2.0

if ! docker ps --format '{{.Names}}' | grep -q '^01_anspro$'; then
    echo "ANS station 01 is not running. Deploying it now..."
    sudo /ans20/ANS_RTW_V2.0/ans_deploy 1
fi

python3 -c "from opcua import Client; c=Client('opc.tcp://10.10.1.10:53530'); c.connect(); print('Reactor power:', c.get_node('ns=5;s=RX_ReactorPower').get_value()); c.disconnect()"

/home/kqk5924/start_tailscale.sh

exec python3 /home/kqk5924/ans_pi_bridge.py
```

Enable and run:

```bash
chmod +x ~/start_ans_pi.sh
~/start_ans_pi.sh
```

The Raspberry Pi receiver must be running before the bridge starts.

## Optional Pi automatic startup

Create:

```text
/etc/systemd/system/ans-receiver.service
```

Service definition:

```ini
[Unit]
Description=ANS JSON Receiver
After=network-online.target tailscaled.service
Wants=network-online.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi
ExecStart=/usr/bin/python3 /home/pi/ans_receiver.py
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

Enable:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now ans-receiver.service
sudo systemctl status ans-receiver.service
```

Logs:

```bash
journalctl -u ans-receiver.service -f
```

## Manager demonstration procedure

1. Show ANS containers on the VM:

   ```bash
   docker ps --format "{{.Names}}" | grep -E '01_anspro|01_ansRX|01_anshmi'
   ```

2. Show a direct OPC UA reactor-power read.
3. Show Tailscale connectivity to `100.93.20.9`.
4. Show the Pi listening on TCP port `5000`.
5. Start the Pi receiver.
6. Start the VM bridge.
7. Show the JSON updating every second on the VM and the parsed values on the Pi.
8. If authorized, make a small HMI setpoint change such as 100 to 95 and show the corresponding setpoint, rod position, and reactor power changes on the Pi.

## Troubleshooting summary

### ANS deployment reports Open vSwitch permission denied

Cause: deployment script was run without sudo.

Fix:

```bash
sudo /ans20/ANS_RTW_V2.0/ans_deploy 1
```

### `opcua` module is missing

```bash
python3 -m pip install --user opcua
```

### Tailscale CLI says the daemon is not running

Start or recover it with:

```bash
~/start_tailscale.sh
```

Or inspect:

```bash
ps aux | grep '[t]ailscaled'
cat ~/ts.log
ls -l ~/ts.sock
```

### Tailscale ping works but direct Python socket times out

This is expected in VM userspace mode. Use `tailscale nc` through the bridge code. Do not use direct Python sockets to `100.93.20.9`.

### Pi is not receiving data

Verify:

```bash
ss -lnt | grep 5000
```

Then verify the receiver is running and Tailscale ping succeeds from the VM.

### Partial data such as `R` or blank messages appears

The original test receiver called `recv()` once and assumed one TCP packet equaled one message. Use the buffered newline-delimited JSON receiver included in this handoff.

## Security and safety notes

- This is a telemetry demonstration, not a safety system.
- Do not rely on it for operational or safety decisions.
- Confirm engineering units using ANS model metadata before analysis or alarms.
- The Pi receiver currently listens on all interfaces at port 5000.
- For production, restrict the Pi firewall or bind the receiver to the Pi Tailscale interface.
- Do not expose TCP port 5000 directly to the public Internet.
- Tailscale protects the network path, but the app itself does not currently authenticate each JSON record.
- Use only authorized, modest simulation changes during demonstrations.

## Existing documentation created in the previous chat

Final PDF filename:

```text
ANS_RaspberryPi_Final_Guide.pdf
```

LaTeX source filename:

```text
ANS_RaspberryPi_Final_Guide.tex
```

The final PDF is 14 pages and includes the setup, complete code, helper scripts, systemd setup, management demonstration, troubleshooting matrix, health checks, and security notes.

## Recommended next tasks

1. Validate exact engineering units from OPC UA metadata or ANS model documentation.
2. Add stale-data detection on the Pi.
3. Add sequence numbers and source timestamps to detect missed updates.
4. Add LED behavior based on approved thresholds.
5. Add CSV or SQLite logging on the Pi.
6. Restrict the Pi receiver to Tailscale traffic.
7. Add application authentication or message signing if required.
8. Package the setup into version-controlled files rather than relying on a non-persistent VM home directory.
