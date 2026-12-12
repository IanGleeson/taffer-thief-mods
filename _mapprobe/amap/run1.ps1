$ErrorActionPreference = 'Stop'
$O = 'C:\Users\Ian_G\AppData\Local\Temp\claude\s\610599449016\scratchpad\amap'
. 'D:\SteamLibrary\steamapps\common\Thief The Dark Project Remastered\_dromed\tools\tg.ps1'
tg start
tg load
Start-Sleep -Milliseconds 2500
for ($i = 1; $i -le 5; $i++) {
  tg key 32
  Start-Sleep -Milliseconds 1500
  tg wshot "$O\shot$i.png"
  tg key esc
  Start-Sleep -Milliseconds 800
  tg wshot "$O\shot${i}_closed.png"
  if (-not (tgPlaying)) { tg key enter; Start-Sleep -Milliseconds 600 }
  "playing after close: $(tgPlaying)"
  Start-Sleep -Milliseconds 2500
}
tg quit
