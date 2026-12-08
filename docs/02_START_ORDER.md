# Required Start Order
1. Power Pi and verify Ethernet.
2. Start the Pi TCP controller on `192.168.77.2:5000`.
3. Start/deploy the selected simulator.
4. Start the simulator publisher/bridge.
5. Start the physical Windows universal relay.
6. Confirm the board updates.
7. Stop the publisher to test the six-second stale shutdown.

If the relay starts before the Pi listener, Windows returns `WinError 10061`.
