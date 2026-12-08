@echo off
powershell -NoProfile -WindowStyle Hidden -Command "try { Invoke-WebRequest -UseBasicParsing -Method POST -Uri 'http://127.0.0.1:8000/api/shutdown' -TimeoutSec 2 ^| Out-Null } catch {}"
exit /b
