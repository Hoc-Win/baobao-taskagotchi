@echo off
rem One-time: puts a "Baobao the Taskagotchi" shortcut with the bao icon on your desktop.
rem Run it again if you move this folder.
set "APP=%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$app=$env:APP; $q=[char]34; $ws=New-Object -ComObject WScript.Shell; $lnk=Join-Path ([Environment]::GetFolderPath('Desktop')) 'Baobao the Taskagotchi.lnk'; $s=$ws.CreateShortcut($lnk); $s.TargetPath=$env:ComSpec; $s.Arguments='/c '+$q+$app+'launch_baobao.bat'+$q; $s.WorkingDirectory=$app; $s.IconLocation=$app+'assets\baobao.ico'; $s.Save(); Write-Host ('Shortcut created: '+$lnk)"
if errorlevel 1 (
    echo Couldn't create the shortcut. You can make one by hand: see START HERE.txt.
)
pause
