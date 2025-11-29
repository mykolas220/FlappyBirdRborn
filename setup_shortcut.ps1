$WshShell = New-Object -comObject WScript.Shell
$DesktopPath = [Environment]::GetFolderPath("Desktop")
$Shortcut = $WshShell.CreateShortcut("$DesktopPath\Flappy Ultimate.lnk")
$Shortcut.TargetPath = "pythonw.exe"
$Shortcut.Arguments = """$PWD\flappy.py"""
$Shortcut.IconLocation = """$PWD\icon.ico"""
$Shortcut.WorkingDirectory = "$PWD"
$Shortcut.Save()
Write-Host "Shortcut updated on Desktop!"