# FocusFrame

FocusFrame is a productivity app for Windows. It lets you block apps and websites so you can focus, and it tracks how long you spend in different programs each day.

---

## What it does

- Block specific apps by name (e.g. discord.exe, spotify.exe)
- Block games by detecting common game launcher paths (Steam, Epic, Battle.net, Riot)
- Block websites by editing the Windows hosts file
- Track how much time you spend in each program
- Track total screen time per day
- Show charts of your most used apps and screen time history

The app runs in the background and saves your time data automatically.

---

## Requirements

You need Python 3.10 or newer. Install dependencies with:

```
pip install -r requirements.txt
```

The app only works on Windows because it uses the Windows hosts file for web blocking and needs admin rights to kill processes and edit system files.

---

## How to run it

Just run FocusFrame.py directly:

```
python FocusFrame.py
```

It needs to be run as administrator for the web blocker and app blocker to work properly. Right click the terminal and run as admin, or right click the .py file and run as administrator.

---

## How to build the .exe

Make sure pyinstaller is installed:

```
pip install pyinstaller
```

Then run the build script from inside the FocusFrameFinal folder:

```
.\build.ps1
```

Or run pyinstaller manually:

```
pyinstaller --onefile --windowed --uac-admin --icon "logo.ico" --add-data "logo.png;." "FocusFrame.py"
```

The finished .exe will be in the dist folder. It will automatically ask for admin rights when you open it.

---

## How to use it

When you open the app there are 4 tabs:

**Program Blocker** - Shows active windows on the left. You can select programs and send them to the block list on the right. You can also type a program name manually. Click Save block list to save it so it loads next time.

**Web Blocker** - Add websites to block. Just type the domain (like youtube.com) and add it. Activate the web blocker in the next tab.

**Activate/Deactivate Blockers** - Three big buttons to turn on the App Blocker, Web Blocker, and Game Blocker. Click START to turn on, STOP to turn off.

**Stats** - Shows how long you have spent in each program and your screen time by day. Also shows the current session time and two charts.

---

## Files

**FocusFrame.py** - The main file. This is the GUI built with tkinter. It has all the tabs and connects everything together. Run this to start the app.

**focus_main.py** - The Focus class. Handles the background threads that track which window is active and how long you spend in it. Also handles toggling the blockers on and off.

**app_blocker_f.py** - The AppBlocker class. Runs a loop in a background thread and kills any process that matches the block list or is a game. Checks game launcher paths and known launcher exe names.

**web_blocker_f.py** - The WebBlocker class. Blocks websites by writing entries to the Windows hosts file (C:\Windows\System32\drivers\etc\hosts). Makes a backup of the hosts file before changing anything.

**data_handler_f.py** - The DataHandler class. Manages saving and loading time tracking data to CSV files. Files are stored in %APPDATA%\FocusFrame so they persist between sessions.

**plot.py** - The Stats_plotter class. A helper for embedding matplotlib charts inside a tkinter window. Used by the stats tab.

**requirements.txt** - Python package dependencies. Install with `pip install -r requirements.txt`.

**FocusFrame.spec** - PyInstaller config file for building the exe. Includes the logo and requests admin rights.

**build.ps1** - PowerShell script to build the exe with PyInstaller. Run this from inside the project folder.

**logo.ico / logo.png** - The app icon.

---

## Data storage

Time tracking data is saved to %APPDATA%\FocusFrame (usually C:\Users\YourName\AppData\Roaming\FocusFrame). The files are:

- time_spent_in_programs.csv - how long you used each program
- time_spent_on_screen.csv - total screen time per day
- block_list.csv - your saved app block list
- all_programs.csv - all programs that have been scanned

---

## Notes

- The web blocker requires admin rights to edit the hosts file. If it does not work, make sure you are running as administrator.
- When you close the app it automatically unblocks all websites. If the app crashes you may need to manually restore the hosts file from the backup at C:\Windows\System32\drivers\etc\hosts_backup.
- The game blocker checks common install paths for Steam, Epic Games, Battle.net, and Riot. Games installed in unusual locations might not get blocked.
