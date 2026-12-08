$packet='{"source":"ASHERAH","sequence":1,"reactor_power":80.0,"reactor_setpoint":80.0,"reactor_pressure_pa":15000000.0,"fuel_temperature_c":520.0,"mean_coolant_temperature_c":305.0,"rod_position":833.0}'
$c=[System.Net.Sockets.TcpClient]::new("192.168.77.2",5000)
$w=[System.IO.StreamWriter]::new($c.GetStream()); $w.AutoFlush=$true; $w.WriteLine($packet)
$w.Dispose(); $c.Dispose(); Write-Host "ASHERAH test packet sent"
