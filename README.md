# Tokyo Xtreme Racer - Save Editor

<img src="https://raw.githubusercontent.com/rafliard23/txr-use-py/refs/heads/main/img/txr_use-main_banner.png">

Yet, another Save Game editor for Tokyo Xtreme Racer.

Another Educational tool that I made for acquiring player data. At the moment, the current scope is limited to player data and owned vehicle data.

## Dependencies
+ ### Python 3.10
+ ### [TomSchimansky/CustomTkinter](https://github.com/TomSchimansky/CustomTkinter)  
+ ### [trumank/uesave-rs [CLI Tool]](https://github.com/trumank/uesave-rs)

## Installation

### Python
You can run this project simply by clone this project, install dependencies, for ```uesave.exe``` need to be installed in ```{project_dir}/bin```, and make new dir ```{project_dir}/bin/temp```, and run the app ```gui.py```

### Binary
You can download packaged version of the program in [Releases](https://github.com/rafliard23/txr-use-py/releases/). To run the app, extract the files and start the ```txr_use.exe```


## Features
<details>
<summary>Click this section to expand all features</summary>

## Functionality
This save game editor lets you edit several parts of user' data that contained in the game' save file. As of Early Access version of the game, this tool capable to edit player stats and adjust player' car performance upgrades from the simple GUI.

### Automatic Backup
The app automate backup process of your unmodified save file before saving new changes when you save the edit.  
Backup file located in `%LOCALAPPDATA%/TokyoXtremeRacer/Saved/SaveGamesBackup/`.  
Backup save file stored as `UserData_00.sav.bak`. To revert your save file after an edit, simply delete the `.bak` extension and replace your save file from the backup directory.

### Player Stats Edit

<img src="https://raw.githubusercontent.com/rafliard23/txr-use-py/refs/heads/main/img/txr_use-player_data.png"  width="650">

While in theory you can almost edit any value that exposed in UserData_00.sav, I limited (vars that can be edited) to several variables to encourage players play the game as intended. Variables that included in my Save Editor are the following:
- Max Money (Working, the displayed value on player garage shows your current Wallet perk value, just ignore it)
- Money (CP)
- Accumulated money (Acc. CP)
- BP point
- Win count
- Loss count
- Draw count
- Win streak count
- Player' total mileage
- Day counter
- Garage size

### Vehicle Add/Remove from Garage

<img src="https://raw.githubusercontent.com/rafliard23/txr-use-py/refs/heads/main/img/txr_use-vehicle_list.png"  width="650">

Added in v1.2.0, now you can add/remove any cars from garage. Chassis ID manually inputted to make the app more future proof and modded cars with custom ID compatible


### Vehicle Performance Upgrades

<img src="https://raw.githubusercontent.com/rafliard23/txr-use-py/refs/heads/main/img/txr_use-vehicle_upgrades.png"  width="650">

Based on tested and dump data, we know maximum upgrades levels for each type, then I tried to write the current owned upgrade levels into something player desired. Car' mileage also added (in case you want to quickly finish certain wanderers).

All vehicle upgrades type and car' mileage data are editable. Car (chassis) swap is possible!

- Tune part upgrade
- Vehicle chassis swap
- Engine Swap (Added in v1.2.0)
- Aura Swap (Added in v1.2.0)
- Vehicle mileage

### Car Settings (Added in v1.3.0)

<img src="https://raw.githubusercontent.com/rafliard23/txr-use-py/refs/heads/main/img/txr_use-car_settings.png"  width="650">

Advanced tuning setup for precise car performance customization. This comprehensive feature allows you to adjust transmission and handling parameters for each vehicle in your garage.

**Transmission Settings:**
- Number of Gears (read-only, displays current gear count)
- Reverse Gear Ratio
- Final Gear Ratio
- Individual Gear Ratios (1st through 6th gear)

**Handling Settings (23 parameters):**
- **LSD (Limited Slip Differential):**
  - Front/Center/Rear Initial Torque (0-10)
  - Front/Center/Rear Ratio (0-10)
  - Front/Rear LSD Type (1 / 1.5 / 2 ratio options)
  - Torque Balance - Center differential ratio (4WD only, 0-100)
- **Suspension:**
  - Camber Front/Rear (-1.0 to 1.0°)
  - Toe Front/Rear (-10 to 10)
  - Spring Front/Rear (-5 to 5)
  - Damper Front/Rear (-15 to 15)
  - Damper Balance Front/Rear (0-100)
  - Stabilizer Front/Rear (-5 to 5)
  - Ride Height Front/Rear (-0.5 to 0.5 cm)
- **Brakes:**
  - Brake Balance Front/Rear (-10 to 0)
- **Wheels:**
  - Wheel Offset Front/Rear (0-10)
- **Driver Assists:**
  - ABS (On/Off)
  - TCS (Traction Control System) (On/Off)

**Advanced Features:**
- **4WD Auto-Detection:** Automatically detects 4WD vehicles and displays appropriate LSD settings (Front + Rear) and Torque Balance parameter
- **Drivetrain-Aware UI:** Displays relevant LSD settings based on vehicle type (FF/FR/4WD)
- **LSD Display Mode Selector:** Manual override to switch between Auto, FR/RR, FF/FWD, and 4WD/AWD modes for fine-tuning control
- **Display Value Scaling:** Camber and Ride Height show user-friendly decimal values (e.g., -1.0 to 1.0) while internally stored with appropriate scaling
- **Selective Update:** Prevents cross-axis data corruption when saving settings on different drivetrain types

### Vehicle Preset

Added in v1.2.0, it is possible to share your car preset as file and import car preset into other instance of car. This feature was under [Livery Tool](https://github.com/rafliard23/txr-livery-editor-py) and now merged into save editor. All data that shared in the preset file:

- Car body paint
- Body stickers/vinyls
- Rear wing/GT Wing stickers/vinyls
- Window stickers
- Cosmetic brakes in aero section
- Tire dimension data
- Wheel dimension data
- Equipped Aero parts
- Tuning upgrade level and engine swap data
- Tuning setting data

### Patch

Added in v1.2.0, some edit now fall in "Patch" category that mostly one time use. This includes:

- Unlock all vehicle in dealership
- Unlock all emblem/vinyls into Livery editor (useful for fresh new save)
- Force unlock Engine swap and Aura perk
- Wanderer "fix" to prevent soft lock (Kurosaki Bros rematch, and Betelguese; You need to battle them at minimum once)

### Tooltip

<img src="https://raw.githubusercontent.com/rafliard23/txr-use-py/refs/heads/main/img/txr_use-tooltip.gif"  width="650">

In addition for separate wiki, in-app now also feature tooltip for quick help for editing values.

</details>

## Disclaimer
- To ensure minimal damage, always make a backup before processing a file.
- This software released purely for educational purpose. Author is not responsible for any damage outside of intended purpose of this software.
- This software has no affiliation with Tokyo Xtreme Racer (2025), or Genki Co., Ltd.
