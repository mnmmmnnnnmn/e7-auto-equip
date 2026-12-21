@echo off
rem Starts the bridge that reads and clicks the Epic Seven window. Windows asks for admin once (the game runs as admin).
rem Leave its window open while auto-equip runs. Close it to stop the bridge.
cd /d "%~dp0"
py -3 -c "import numpy, PIL" >nul 2>nul || python -c "import numpy, PIL" >nul 2>nul || (
  echo Installing numpy and Pillow for the bridge...
  python -m pip install --user numpy pillow
)
call "%~dp0bridge\Start bridge.bat"
