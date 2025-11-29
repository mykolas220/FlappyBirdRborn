Write-Host "Building..."
python -m PyInstaller --onefile --noconsole --icon=icon.ico flappy.py
if (Test-Path "dist\flappy.exe") {
    Write-Host "Moving..."
    Move-Item dist\flappy.exe .\FlappyUltimate.exe -Force
    Write-Host "Done! You can now run FlappyUltimate.exe"
} else {
    Write-Host "Build failed!"
}
