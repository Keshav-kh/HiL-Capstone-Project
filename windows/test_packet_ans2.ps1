$packet='{"source":"ANS2","sequence":1,"reactor_power":80.0,"sg1_temperature_c":280.0,"sg2_temperature_c":295.0,"cd_temperature_c":33.3,"turbine_speed":100.0,"cc_pump_speed":70.0,"rod_position":833.0}'
$c=[System.Net.Sockets.TcpClient]::new("192.168.77.2",5000)
$w=[System.IO.StreamWriter]::new($c.GetStream()); $w.AutoFlush=$true; $w.WriteLine($packet)
$w.Dispose(); $c.Dispose(); Write-Host "ANS2 test packet sent"
