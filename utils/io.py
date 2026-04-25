import json
import copy
import os
import shutil
import subprocess
import customtkinter as ctk
from customtkinter import filedialog
from pathlib import Path
from enum import IntFlag
from . import constants

default_start_dir = None
default_backup_dir = None

json_data = None

isBackupDone = False

PLAYER_DATA_FLAG = IntFlag("USER_DATA_FLAG", ["RW", "R"])


def _user_info_root() -> dict:
    if not isinstance(json_data, dict):
        return {}

    user_info = (
        json_data.get("root", {})
        .get("properties", {})
        .get("user_info_0", {})
    )

    if isinstance(user_info.get("Struct"), dict):
        return user_info.get("Struct", {}).get("Struct", {})

    return user_info


def _my_cars_list() -> list:
    my_cars = _user_info_root().get("MyCars_0", [])

    if isinstance(my_cars, dict):
        return my_cars.get("Map", [])

    if isinstance(my_cars, list):
        return my_cars

    return []


def _car_entry_id(entry: dict):
    key = entry.get("key")
    if isinstance(key, dict):
        return key.get("Int")
    return key


def _car_entry_struct(entry: dict) -> dict:
    value = entry.get("value", {})
    if isinstance(value, dict) and isinstance(value.get("Struct"), dict):
        return value.get("Struct", {}).get("Struct", {})
    return value if isinstance(value, dict) else {}


def _unwrap_number(value, legacy_key: str, default):
    if isinstance(value, dict):
        return value.get(legacy_key, default)
    if value is None:
        return default
    return value


def _legacy_user_info_schema(player_data: dict) -> bool:
    return isinstance(player_data.get("Cp_0"), dict)


def _resolve_uesave_executable() -> str:
    candidates = [Path("./bin/uesave.exe"), Path("./bin/uesave")]
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    raise FileNotFoundError("uesave executable not found in ./bin (expected uesave.exe or uesave)")


def _find_car_entry_by_id(car_id: int):
    for car in _my_cars_list():
        if _car_entry_id(car) == car_id:
            return car
    return None

def check_tmp_exist() -> None:
    # check if tmp dir exist or not in ./bin; if not, we will create one.
    if (os.path.exists('./bin/tmp')):
        pass
    else:
        os.makedirs("./bin/tmp")

# Setter for default starting location based off U/name
def set_default_start_dir() -> None:
    global default_start_dir
    
    default_start_dir = os.path.join(os.environ.get('LOCALAPPDATA'),
                                     'TokyoXtremeRacer').replace("\\","/")
    
def set_default_backup_dir() -> None:
    global default_start_dir, default_backup_dir

    default_backup_dir = default_start_dir + '/saved/SaveGamesBackup'
    if os.path.exists(default_backup_dir):
        pass
    else:
        os.makedirs(default_backup_dir)

# Getter save file location based on loaded save file
def get_save_file() -> str:
    save_path = filedialog.askopenfilename(filetypes=[('UE5 Save File', '*.sav'),
                                                ('All Files', '*.*')],
                                                initialdir=default_start_dir).replace("\\","/")
    return save_path

# Set path for save as operation    
def set_saveas_file() -> str:
    save_path = filedialog.asksaveasfilename(filetypes=[('UE5 Save File', '*.sav'),
                                                ('All Files', '*.*')],
                                                initialdir=default_start_dir).replace("\\","/")
    return save_path

# Backup save file processing, we take save file and then back it up to somewhere safe
def backup_save_file(save_path: str) -> None:
    global isBackupDone

    # Rebuild path from user base backup dir
    default_backup_save = default_backup_dir + "/UserData_00.sav.bak"
    
    if os.path.exists(default_backup_save) and isBackupDone == False:
        # We want to overwrite the file here
        shutil.copy(save_path, default_backup_save)
        isBackupDone = True
    else:
        set_default_backup_dir()
        shutil.copy(save_path, default_backup_save)
        isBackupDone = True

# End of Save File related I/O
# --- JSON I/O --- #

def load_json() -> None:
    # For efficient process, we put the JSON data as global var for read operation
    global json_data

    if not os.path.exists(constants.TMP_PATH):
        print("Error: JSON file not found!")
        return
    
    with open(constants.TMP_PATH,"r", encoding="utf-8") as file:
        json_data = json.load(file)
 
# --- Data Getter Starts here  --- #
# Fetch list of cars owned in save file
def get_car_list() -> list[str | int]:
    my_cars = _my_cars_list()

    car_names = []
    car_ids = []

    for car in my_cars:
        car_struct = _car_entry_struct(car)
        car_name = car_struct.get("CarNameId_0")
        if isinstance(car_name, dict):
            name = car_name.get("Name")
        else:
            name = car_name

        car_id = _car_entry_id(car)

        if name:
            car_names.append(name)
        if car_id is not None:
            car_ids.append(car_id)

    return car_names, car_ids

# Get player current car counter
def get_player_car_count() -> int:
    counter_data = _user_info_root().get("MyCarIdSrc_0", 0)
    return int(_unwrap_number(counter_data, "Int", 0))

# Fetch player stats from JSON
def get_player_data(DATA_FLAG) -> list:
    player_data = _user_info_root()

    Cp = int(_unwrap_number(player_data.get("Cp_0"), "Int64", 0))
    MaxCP = int(_unwrap_number(player_data.get("UpperLimitCP_0"), "Int64", 0))
    Bp = int(_unwrap_number(player_data.get("PP_0"), "Int", 0))
    Win = int(_unwrap_number(player_data.get("WinNum_0"), "Int", 0))
    Lose = int(_unwrap_number(player_data.get("LoseNum_0"), "Int", 0))
    Draw = int(_unwrap_number(player_data.get("DrawNum_0"), "Int", 0))
    WinStreak = int(_unwrap_number(player_data.get("MaxWiningStreak_0"), "Int", 0))
    TotalMileage = float(_unwrap_number(player_data.get("TotalMileages_0"), "Double", 0.0))
    EarnedCP = int(_unwrap_number(player_data.get("CumulativeAcquisitionCP_0"), "Int64", 0))
    GarageSize = int(_unwrap_number(player_data.get("MaxGarageMyCarNum_0"), "Int", 0))
    Day = int(_unwrap_number(player_data.get("Day_0"), "Int", 0))

    # Preprocess the TotalMileage value to Human Readable value
    TotalMileage = round((TotalMileage / 1000), 1)

    # Sending the data based on given flag during method call
    # R for Read Only (displayed on rightern most stats section)
    # RW for Read/Write for player data tab
    if (DATA_FLAG & PLAYER_DATA_FLAG.R):
        return (list(((MaxCP), (Cp), (EarnedCP),
                      (Bp), (Win), (Lose),
                      (Draw), (WinStreak),
                      (TotalMileage), (Day),
                      (GarageSize))))
    elif (DATA_FLAG & PLAYER_DATA_FLAG.RW):
        return (list(((MaxCP), (Cp), (Bp), (TotalMileage),
                     (EarnedCP), (GarageSize))))

# Fetch car' equipped upgrades on selected car from vehicle list    
def get_selected_car_upgrades(id: int) -> list:
    if id != 0:
        # Init a variable for storing our level data later
        data = []

        current_entry = _find_car_entry_by_id(id)
        if not current_entry:
            return data
        current_car = _car_entry_struct(current_entry)

        # We scrape car' chassis code/internal name
        car_name = current_car.get("CarNameId_0", "")
        if isinstance(car_name, dict):
            car_name = car_name.get("Name", "")
        data.append(car_name)

        # Engine Swap & Aura
        engine_name = current_car.get("EngineNameId_0", "")
        if isinstance(engine_name, dict):
            engine_name = engine_name.get("Name", "")
        data.append(engine_name)

        effect = current_car.get("Effect_0", {})
        if isinstance(effect, dict) and isinstance(effect.get("Struct"), dict):
            aura = effect.get("Struct", {}).get("Struct", {}).get("AuraNameId_0", {}).get("Name", "")
        else:
            aura = effect.get("AuraNameId_0", "") if isinstance(effect, dict) else ""
        data.append(aura)

        tune_infos = current_car.get("TuneInfos_0", [])
        if isinstance(tune_infos, dict):
            tune_infos = tune_infos.get("Map", [])

        # we collect each upgrades level, and append them as list
        for tunes in tune_infos:
            for i, value in enumerate(constants.UPGRADES_RAW_STRINGS, start=0):
                tune_key = tunes.get("key")
                if isinstance(tune_key, dict):
                    tune_key = tune_key.get("Enum")
                if tune_key == constants.UPGRADES_RAW_STRINGS[i]:
                    tune_value = tunes.get("value", {})
                    if isinstance(tune_value, dict) and isinstance(tune_value.get("Struct"), dict):
                        tune = tune_value.get("Struct", {}).get("Struct", {}).get("EquipLevel_0", {}).get("Enum")
                    else:
                        tune = tune_value.get("EquipLevel_0") if isinstance(tune_value, dict) else None
                    if tune in constants.LEVEL_RAW_STRINGS:
                        tune = constants.LEVEL_RAW_STRINGS.index(tune)
                    else:
                        tune = 0

                    data.append(tune)

        mileage = current_car.get("Mileages_0", 0.0)
        mileage = float(_unwrap_number(mileage, "Double", 0.0))
        data.append(round(mileage, 1))

        return data

def get_selected_car_settings(id: int) -> dict | None:
    if id == 0:
        return None

    current_entry = _find_car_entry_by_id(id)
    if not current_entry:
        return None

    car_struct = _car_entry_struct(current_entry)

    setting_info_raw = car_struct.get("SettingInfo_0", {})
    if isinstance(setting_info_raw, dict) and isinstance(setting_info_raw.get("Struct"), dict):
        setting_info = setting_info_raw.get("Struct", {}).get("Struct", {})
    else:
        setting_info = setting_info_raw if isinstance(setting_info_raw, dict) else {}

    transmission_raw = setting_info.get("transmission_0", {})
    if isinstance(transmission_raw, dict) and isinstance(transmission_raw.get("Struct"), dict):
        transmission = transmission_raw.get("Struct", {}).get("Struct", {})
    else:
        transmission = transmission_raw if isinstance(transmission_raw, dict) else {}

    number_of_gears = int(_unwrap_number(
        transmission.get("NumberOfGears_0"),
        "Int",
        constants.CAR_TRANSMISSION_DEFAULTS["NumberOfGears_0"]
    ))
    reverse_ratio = float(_unwrap_number(
        transmission.get("ReverseGearRatio_0"),
        "Float",
        constants.CAR_TRANSMISSION_DEFAULTS["ReverseGearRatio_0"]
    ))
    final_ratio = float(_unwrap_number(
        transmission.get("FinalGearRatio_0"),
        "Float",
        constants.CAR_TRANSMISSION_DEFAULTS["FinalGearRatio_0"]
    ))

    gear_ratios_raw = transmission.get("GearRatios_0", [])
    if isinstance(gear_ratios_raw, dict):
        gear_ratios = gear_ratios_raw.get("Array", {}).get("Base", {}).get("Float", [])
    else:
        gear_ratios = gear_ratios_raw if isinstance(gear_ratios_raw, list) else []

    if not gear_ratios:
        gear_ratios = constants.CAR_TRANSMISSION_DEFAULTS["GearRatios_0"]

    settings_raw = setting_info.get("Settings_0", [])
    if isinstance(settings_raw, dict):
        settings_map = settings_raw.get("Map", [])
    else:
        settings_map = settings_raw if isinstance(settings_raw, list) else []

    map_to_dict = {
        (entry.get("key", {}).get("Enum") if isinstance(entry.get("key"), dict) else entry.get("key")): _unwrap_number(entry.get("value"), "Int", 0)
        for entry in settings_map
    }
    available_setting_keys = set(map_to_dict.keys())

    settings_data = {}
    for _, enum_key, _, _, default in constants.CAR_SETTINGS_META:
        value = map_to_dict.get(enum_key, default)
        scale = constants.CAR_SETTING_SCALES.get(enum_key)
        if scale:
            value = int(value / scale)
        settings_data[enum_key] = value

    return {
        "number_of_gears": number_of_gears,
        "reverse_gear_ratio": round(reverse_ratio, 3),
        "final_gear_ratio": round(final_ratio, 3),
        "gear_ratios": gear_ratios,
        "settings": settings_data,
        "available_settings": sorted(available_setting_keys),
        "is_4wd": "ECarSetting::TorqueBalane" in available_setting_keys,
    }


def _clamp_int(value: int, min_value: int, max_value: int) -> int:
    return max(min_value, min(max_value, value))


def _normalize_setting_value(enum_key: str, raw_value, default, min_value: int, max_value: int):
    if enum_key in constants.CAR_SETTING_CHOICES:
        reverse_map = {
            display_value: raw_key
            for raw_key, display_value in constants.CAR_SETTING_CHOICES[enum_key].items()
        }
        if isinstance(raw_value, str):
            raw_value = raw_value.strip()
            if raw_value in reverse_map:
                return reverse_map[raw_value]
        if raw_value in constants.CAR_SETTING_CHOICES[enum_key]:
            return raw_value
        return default

    if enum_key in constants.CAR_SETTING_SCALES:
        scale = constants.CAR_SETTING_SCALES[enum_key]
        try:
            value = int(str(raw_value).strip())
        except (TypeError, ValueError):
            value = default

        value = _clamp_int(value, min_value, max_value)
        return value * scale

    try:
        value = int(raw_value)
    except (TypeError, ValueError):
        value = default

    return _clamp_int(value, min_value, max_value)


def set_selected_car_settings(data: dict, id: int) -> str | None:
    global json_data

    if id == 0:
        return "No vehicle selected."

    try:
        number_of_gears = int(data["number_of_gears"])
        reverse_ratio = float(data["reverse_gear_ratio"])
        final_ratio = float(data["final_gear_ratio"])
        input_ratios = [float(value) for value in data["gear_ratios"]]
    except (TypeError, ValueError):
        return "Invalid transmission value. Use numeric inputs only."

    if number_of_gears < 1:
        return "Number of gears must be at least 1."

    if len(input_ratios) < number_of_gears:
        return "Gear ratio count must match the number of gears."

    gear_ratios = input_ratios[:number_of_gears]

    current_entry = _find_car_entry_by_id(id)
    if not current_entry:
        return "Selected vehicle data is missing."

    car_struct = _car_entry_struct(current_entry)

    setting_info_raw = car_struct.get("SettingInfo_0", {})
    old_setting = isinstance(setting_info_raw, dict) and isinstance(setting_info_raw.get("Struct"), dict)
    if old_setting:
        setting_info = setting_info_raw.setdefault("Struct", {}).setdefault("Struct", {})
    else:
        if not isinstance(setting_info_raw, dict):
            setting_info_raw = {}
            car_struct["SettingInfo_0"] = setting_info_raw
        setting_info = setting_info_raw

    transmission_raw = setting_info.get("transmission_0", {})
    old_tx = isinstance(transmission_raw, dict) and isinstance(transmission_raw.get("Struct"), dict)
    if old_tx:
        transmission = transmission_raw.setdefault("Struct", {}).setdefault("Struct", {})
    else:
        if not isinstance(transmission_raw, dict):
            transmission_raw = {}
            setting_info["transmission_0"] = transmission_raw
        transmission = transmission_raw

    if isinstance(transmission.get("NumberOfGears_0"), dict):
        transmission.setdefault("NumberOfGears_0", {})["Int"] = number_of_gears
    else:
        transmission["NumberOfGears_0"] = number_of_gears

    if isinstance(transmission.get("ReverseGearRatio_0"), dict):
        transmission.setdefault("ReverseGearRatio_0", {})["Float"] = round(reverse_ratio, 3)
    else:
        transmission["ReverseGearRatio_0"] = round(reverse_ratio, 3)

    if isinstance(transmission.get("FinalGearRatio_0"), dict):
        transmission.setdefault("FinalGearRatio_0", {})["Float"] = round(final_ratio, 3)
    else:
        transmission["FinalGearRatio_0"] = round(final_ratio, 3)

    if isinstance(transmission.get("GearRatios_0"), dict):
        transmission.setdefault("GearRatios_0", {}).setdefault("Array", {}).setdefault("Base", {})["Float"] = gear_ratios
    else:
        transmission["GearRatios_0"] = gear_ratios

    settings_raw = setting_info.get("Settings_0", [])
    if isinstance(settings_raw, dict):
        settings_map = settings_raw.setdefault("Map", [])
        legacy_settings = True
    else:
        if not isinstance(settings_raw, list):
            settings_raw = []
            setting_info["Settings_0"] = settings_raw
        settings_map = settings_raw
        legacy_settings = False

    map_index = {
        (entry.get("key", {}).get("Enum") if isinstance(entry.get("key"), dict) else entry.get("key")): entry
        for entry in settings_map
    }

    submitted_settings = data.get("settings", {})

    for _, enum_key, min_value, max_value, default in constants.CAR_SETTINGS_META:
        if enum_key not in submitted_settings:
            continue

        raw_value = submitted_settings.get(enum_key, default)
        value = _normalize_setting_value(enum_key, raw_value, default, min_value, max_value)

        if enum_key in map_index:
            if legacy_settings:
                map_index[enum_key].setdefault("value", {})["Int"] = value
            else:
                map_index[enum_key]["value"] = value
        else:
            # Keep unsupported settings untouched. This prevents FF/FR cars from
            # receiving axle settings that are not available in their save data.
            continue

    with open(constants.TMP_PATH, "w", encoding="utf-8") as file:
        json.dump(json_data, file, indent=2)

    load_json()
    return None

def get_vehicle_preset(car: list) -> str:
    global json_data

    if car[0] != 0:
        save_path = filedialog.asksaveasfilename(filetypes=[('TXR 25 Car Preset File', '*.sb25_preset'),
                                                    ('All Files', '*.*')],
                                                    defaultextension='.sb25_preset',
                                                    confirmoverwrite=True,
                                                    initialfile=f"{car[1]}_Untitled")
    if save_path:
        id = car[0]

        current_entry = _find_car_entry_by_id(id)
        if not current_entry:
            return save_path
        current_car = _car_entry_struct(current_entry)

        if current_car:
            preset = {
                "Paint_0": current_car["Paint_0"],
                "BodyStickers_0": current_car["BodyStickers_0"],
                "RearWingStickers_0": current_car["RearWingStickers_0"],
                "WindowStickers_0": current_car["WindowStickers_0"],
                "FrontBrake_0": current_car["FrontBrake_0"],
                "RearBrake_0": current_car["RearBrake_0"],
                "FrontTire_0": current_car["FrontTire_0"],
                "RearTire_0": current_car["RearTire_0"],
                "FrontWheelInfo_0": current_car["FrontWheelInfo_0"],
                "RearWheelInfo_0": current_car["RearWheelInfo_0"],
                "DressUpInfo_0": current_car["DressUpInfo_0"],
                "TuneInfos_0": current_car["TuneInfos_0"],
                "EngineNameId_0": current_car["EngineNameId_0"],
                "IsReplacedEngine_0": current_car["IsReplacedEngine_0"],
                "SettingInfo_0": current_car["SettingInfo_0"]
            }
        
        
        with open(save_path, "w", encoding="utf-8") as buffer_data:
            json.dump(preset, buffer_data, separators=(',', ':'), ensure_ascii=False)
    
    return save_path

# --- Data Getter ends here  --- #
# --- Data Setter starts here  --- #

def set_player_data(data: list[str]) -> str | None:
    global json_data

    if not data:
        return None

    processed = []

    # Preprocess only fields that user actually changed; keep blank entries untouched.
    for i in range(11):
        raw_value = str(data[i]).strip() if i < len(data) else ""
        if not raw_value:
            processed.append(None)
            continue

        try:
            if i == 8:
                converted = round((float(raw_value) * 1000.001), 3)
            else:
                converted = int(raw_value)
        except ValueError:
            return f"Invalid player data value for '{constants.PLAYER_STRINGS[i]}'."

        processed.append(converted)

    if not any(value is not None for value in processed):
        return None

    player_data = _user_info_root()

    # Buffer CP, BP, MaxCP, TotalMileage, Acc.CP, Garage
    for i, (key, data_type) in enumerate(constants.SET_WRITE_PLAYER_KEY):
        if processed[i] is not None:
            if isinstance(player_data.get(key), dict):
                player_data.setdefault(key, {})[data_type] = processed[i]
            else:
                player_data[key] = processed[i]

    with open(constants.TMP_PATH, "w", encoding="utf-8") as file:
        json.dump(json_data, file, indent=2)

    load_json()
    return None

# Increment player ar counter
def increment_player_car_count(id: int) -> int:
    id = id + 1 
    global json_data

    user_info = _user_info_root()
    counter_data = user_info.get("MyCarIdSrc_0")
    if isinstance(counter_data, dict):
        counter_data["Int"] = id
    else:
        user_info["MyCarIdSrc_0"] = id

    with open(constants.TMP_PATH, "w", encoding="utf-8") as file:
        json.dump(json_data, file, indent=2)

    return id

def set_vehicle_upgrade(data: list[str | int], id: int) -> None:
    global json_data

    if (id != 0):
        org_data = get_selected_car_upgrades(id)

        processed = []
        # Refactoring here, range max = i - 1
        for i in range(3, 15):
            # We will append everything as intended
            converted = constants.LEVEL_RAW_STRINGS[constants.LEVEL_STRINGS.index(data[i])]
            processed.append(converted)

        # We check whether it is empty or not
        if (data[0]):
            processed.append(data[0])   # Add chassis code
        else:
            processed.append('')   # Placeholder, duh

        # Engine Swap
        if (data[1]):
            processed.append(data[1])
        else:
            processed.append('')
            
        # We check whether it is empty or not
        if (data[2]):
            processed.append(data[2])   # Add Aura
        else:
            processed.append('')   # Placeholder, duh

        if (data[15]):
            processed.append(float(data[15]))  # Add mileage
        else:
            processed.append('')   # Placeholder, duh

        current_entry = _find_car_entry_by_id(id)
        if not current_entry:
            return
        current_car = _car_entry_struct(current_entry)

        tune_infos = current_car.get("TuneInfos_0", [])
        if isinstance(tune_infos, dict):
            tune_infos = tune_infos.get("Map", [])

        for tunes in tune_infos:
            # we collect each upgrades level, and append them as list
            for i, value in enumerate(constants.UPGRADES_RAW_STRINGS, start=0):
                tune_key = tunes.get("key")
                if isinstance(tune_key, dict):
                    tune_key = tune_key.get("Enum")
                if tune_key == constants.UPGRADES_RAW_STRINGS[i]:
                    tune_value = tunes.setdefault("value", {})
                    if isinstance(tune_value, dict) and isinstance(tune_value.get("Struct"), dict):
                        tune_value.setdefault("Struct", {}).setdefault("Struct", {}).setdefault("EquipLevel_0", {})["Enum"] = processed[i]
                    else:
                        if isinstance(tune_value, dict):
                            tune_value["EquipLevel_0"] = processed[i]
        
        if (data[0]):
            if isinstance(current_car.get("CarNameId_0"), dict):
                current_car.setdefault("CarNameId_0", {})["Name"] = processed[12]
            else:
                current_car["CarNameId_0"] = processed[12]
        
        # Engine Swap
        if (data[1]):
            if isinstance(current_car.get("EngineNameId_0"), dict):
                current_car.setdefault("EngineNameId_0", {})["Name"] = processed[13]
            else:
                current_car["EngineNameId_0"] = processed[13]
            if (processed[13] != None or data[0]):
                if isinstance(current_car.get("IsReplacedEngine_0"), dict):
                    current_car.setdefault("IsReplacedEngine_0", {})["Bool"] = True
                else:
                    current_car["IsReplacedEngine_0"] = True
            else:
                if isinstance(current_car.get("IsReplacedEngine_0"), dict):
                    current_car.setdefault("IsReplacedEngine_0", {})["Bool"] = False
                else:
                    current_car["IsReplacedEngine_0"] = False

        if processed[14]:
            effect = current_car.setdefault("Effect_0", {})
            if isinstance(effect, dict) and isinstance(effect.get("Struct"), dict):
                effect.setdefault("Struct", {}).setdefault("Struct", {}).setdefault("AuraNameId_0", {})["Name"] = processed[14]
            elif isinstance(effect, dict):
                effect["AuraNameId_0"] = processed[14]

        if (data[15]):
            if isinstance(current_car.get("Mileages_0"), dict):
                current_car.setdefault("Mileages_0", {})["Double"] = processed[15]
            else:
                current_car["Mileages_0"] = processed[15]

    with open(constants.TMP_PATH, "w", encoding="utf-8") as file:
            json.dump(json_data, file, indent=2)
    
    load_json()
    
    # Just freeing memory
    del processed, converted, org_data, i

def rm_vehicle(id) -> None:
    global json_data

    if (id != 0):
        my_cars = _my_cars_list()

        for i, entry in enumerate(my_cars):
            if _car_entry_id(entry) == id:
                rm = my_cars.pop(i)
                break
        
        with open(constants.TMP_PATH, "w", encoding="utf-8") as file:
            json.dump(json_data, file, indent=2)

def add_vehicles(id: str, chassis: str) -> None:
    global json_data

    temp_car = copy.deepcopy(constants.PLC_TEMPLATE)
    numeric_id = int(id)

    temp_car["key"]["Int"] = numeric_id
    temp_car["value"]["Struct"]["Struct"]["CarNameId_0"]["Name"] = chassis
    temp_car["value"]["Struct"]["Struct"]["EngineNameId_0"]["Name"] = chassis

    my_cars = _my_cars_list()

    if my_cars and isinstance(my_cars[0].get("key"), int):
        temp_car = {
            "key": numeric_id,
            "value": temp_car["value"]["Struct"]["Struct"]
        }

    my_cars.append(temp_car)

    with open(constants.TMP_PATH, "w", encoding="utf-8") as file:
        json.dump(json_data, file, indent=2)
    
    load_json()

def set_vehicle_preset(car: list) -> str:
    global json_data

    # ID refer to our selected car to apply the patch
    id = car[0]

    # Load preset file
    car_preset = filedialog.askopenfilename(filetypes=[('TXR 25 Car Preset File', '*.sb25_preset'),
                                                             ('All Files', '*.*')]).replace("\\","/")
    
    if car_preset:
        # Load preset file
        with open(car_preset, "r", encoding="utf-8") as preset_data:
            car_preset = json.load(preset_data)
    
        current_entry = _find_car_entry_by_id(id)
        if not current_entry:
            return car_preset
        current_car = _car_entry_struct(current_entry)

        if current_car:
            current_car["Paint_0"] = car_preset["Paint_0"]
            current_car["BodyStickers_0"] = car_preset["BodyStickers_0"]
            current_car["RearWingStickers_0"] = car_preset["RearWingStickers_0"]
            current_car["WindowStickers_0"] = car_preset["WindowStickers_0"]
            current_car["FrontBrake_0"] = car_preset["FrontBrake_0"]
            current_car["RearBrake_0"] = car_preset["RearBrake_0"]
            current_car["FrontTire_0"] = car_preset["FrontTire_0"]
            current_car["RearTire_0"] = car_preset["RearTire_0"]
            current_car["FrontWheelInfo_0"] = car_preset["FrontWheelInfo_0"]
            current_car["RearWheelInfo_0"] = car_preset["RearWheelInfo_0"]
            current_car["DressUpInfo_0"] = car_preset["DressUpInfo_0"]
            current_car["EngineNameId_0"] = car_preset["EngineNameId_0"]
            current_car["IsReplacedEngine_0"] = car_preset["IsReplacedEngine_0"]
            current_car["SettingInfo_0"] = car_preset["SettingInfo_0"]
        
        with open(constants.TMP_PATH, "w", encoding="utf-8") as file:
            json.dump(json_data, file, indent=2)
        
        load_json()

    return car_preset

# --- Data Setter ends here  --- #
# --- Helper data getter/setter here  --- #

def check_is_player_data_complete() -> None:
    global json_data

    is_write = False
    player_data = _user_info_root()
    legacy_schema = _legacy_user_info_schema(player_data)

    def ensure_legacy_or_raw(key: str, legacy_dict: dict, raw_value) -> None:
        nonlocal is_write
        if key not in player_data:
            if legacy_schema:
                player_data.update(legacy_dict)
            else:
                player_data[key] = raw_value
            is_write = True

    ensure_legacy_or_raw("Cp_0", constants.PLJ_CP, 0)
    ensure_legacy_or_raw("UpperLimitCP_0", {"UpperLimitCP_0": {"Int64": 9999999990}}, 9999999990)
    ensure_legacy_or_raw("PP_0", constants.PLJ_PP, 0)
    ensure_legacy_or_raw("WinNum_0", constants.PLJ_WIN, 0)
    ensure_legacy_or_raw("LoseNum_0", constants.PLJ_LOSS, 0)
    ensure_legacy_or_raw("DrawNum_0", constants.PLJ_DRAW, 0)
    ensure_legacy_or_raw("MaxWiningStreak_0", constants.PLJ_WIN_STRK, 0)
    ensure_legacy_or_raw("TotalMileages_0", constants.PLJ_SUM_MILE, 0.0)
    ensure_legacy_or_raw("CumulativeAcquisitionCP_0", constants.PLJ_SUM_CP, 0)
    ensure_legacy_or_raw("Day_0", constants.PLJ_DAY, 1)
    ensure_legacy_or_raw("MaxGarageMyCarNum_0", {"MaxGarageMyCarNum_0": {"Int": 120}}, 120)
    
    if is_write:
        with open(constants.TMP_PATH, "w", encoding="utf-8") as file:
            json.dump(json_data, file, indent=2)
        load_json()

        del is_write

# --- Helper data getter/setter ends here  --- #
# ----- uesave-cli processes here ----- #

def sav_to_json(path: str) -> None:
    if path:
        exe = _resolve_uesave_executable()
        subprocess.run([exe, 'to-json', '-i', f'{path}', '-o', f'{constants.TMP_PATH}'], check=True)
        
def json_to_sav(path: str) -> None:
    if path:
        exe = _resolve_uesave_executable()
        subprocess.run([exe, 'from-json', '-i', f'{constants.TMP_PATH}', '-o', f'{path}'], check=True)