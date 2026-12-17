# dist\TurboTune.exe üretir (yönetici izni isteyen tek dosya)
python -m PyInstaller --noconfirm --onefile --windowed --uac-admin --name TurboTune `
  --icon turbotune/web/icon.ico `
  --add-data "turbotune/web;turbotune/web" `
  --add-binary "vendor/PresentMon.exe;vendor" `
  --add-data "vendor/PresentMon-LICENSE.txt;vendor" `
  --hidden-import pystray._win32 `
  run.py
