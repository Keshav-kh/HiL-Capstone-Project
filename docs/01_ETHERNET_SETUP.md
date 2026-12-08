# Direct Ethernet Setup

## Windows
Open `ncpa.cpl`, identify the active USB-C Ethernet adapter, and set IPv4:

```text
IP address: 192.168.77.1
Subnet mask: 255.255.255.0
Gateway: blank
DNS: blank
```

Verify:
```powershell
Get-NetAdapter | Format-Table Name,InterfaceDescription,Status,LinkSpeed
Get-NetIPAddress -InterfaceAlias "Ethernet 6" -AddressFamily IPv4
ping 192.168.77.2
ssh pi@192.168.77.2
```

## Raspberry Pi
If the Ethernet profile loses its address, recover over Wi-Fi (`ssh pi@opcua-pi.local`), then:

```bash
nmcli -f NAME,TYPE,DEVICE connection show
sudo nmcli connection modify "Wired connection 1" \
  ipv4.method manual \
  ipv4.addresses 192.168.77.2/24 \
  ipv4.gateway "" \
  ipv4.dns "" \
  connection.autoconnect yes
sudo nmcli connection up "Wired connection 1"
ip -4 address show eth0
ping -c 4 192.168.77.1
```

Expected SSH path:
```bash
echo $SSH_CONNECTION
# 192.168.77.1 ... 192.168.77.2 22
```
