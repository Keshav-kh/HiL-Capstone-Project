Start-Process -FilePath "C:\AsherahNPPS\I4\Win64\cancer.exe" -ArgumentList "simulation.xml" -WorkingDirectory "C:\AsherahNPPS\I4\Win64"
Start-Sleep -Seconds 10
Start-Process -FilePath "C:\AsherahNPPS\I4_init\Win64\i4BrSrv_init.exe" -WorkingDirectory "C:\AsherahNPPS\I4_init\Win64" -Wait
Start-Process -FilePath "C:\AsherahNPPS\ANS_RT\Win64\ans_runtime_15jul21.exe" -WorkingDirectory "C:\AsherahNPPS\ANS_RT\Win64"
Write-Host "Wait for the model-start message, then run asherah_presentation_publisher.py"
