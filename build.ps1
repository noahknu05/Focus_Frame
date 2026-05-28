# Run from the FocusFrameFinal directory.
# Requires pyinstaller to be installed in the active Python environment.
Set-Location -Path $PSScriptRoot
pyinstaller --onefile --windowed --uac-admin --icon "logo.ico" --add-data "logo.png;." "FocusFrame.py"
