import customtkinter as ctk
from tkinter import messagebox
import utils.constants
import utils.io
import utils.utils
import utils.patch

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("green")

class control_section(ctk.CTkFrame):
    first_run = True
    
    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)
        self.save_dir = ''
        
        self.button_open = ctk.CTkButton(self,
                                         text="Open",
                                         command=self.button_open_callback)
        self.button_open.grid(row=0, column=0,
                              padx=20, pady=(60, 20), sticky="ew")
        
        self.button_save = ctk.CTkButton(self,
                                         text="Save",
                                         command=self.button_save_callback)
        self.button_save.grid(row=1, column=0,
                              padx=20, pady=(0, 20), sticky="ew")
        
        self.button_saveas = ctk.CTkButton(self,
                                           text="Save As...",
                                           command=self.button_saveas_callback)
        self.button_saveas.grid(row=2, column=0,
                                padx=20, pady=(0, 20), sticky="ew")
        
        self.button_apply = ctk.CTkButton(self,
                                          text="Apply Changes",
                                          command=self.button_apply_callback)
        self.button_apply.grid(row=3, column=0,
                               padx=20, pady=(0, 20), sticky="ew")
        self.button_patch = ctk.CTkButton(self,
                                          text="Patch...",
                                          command=self.button_patch_callback)
        self.button_patch.grid(row=10, column=0,
                               padx=20, pady=(0, 30), sticky="sew")
        
        # Flexible buttons
        self.button_rm_car = ctk.CTkButton(self, text="Remove Car",
                                           command=self.button_rm_car_callback)
        self.button_add_car = ctk.CTkButton(self, text="Add Car",
                                            command=self.button_add_car_callback)
        self.button_export_prst = ctk.CTkButton(self, text="Export Preset",
                                                command=self.button_export_prst_callback)
        self.button_import_prst = ctk.CTkButton(self, text="Import Preset",
                                                command=self.button_import_prst_callback)
        
        # End of buttons
        
        self.version_label = ctk.CTkLabel(self,
                                          text=f"Ver. {utils.constants.VERSION}",
                                          fg_color="transparent",
                                          text_color=("black", "white"))
        self.version_label.grid(row=8, column=0,
                                padx=20, sticky="sew")
        
        self.author_info = ctk.CTkButton(self, text="Credits",
                                        command=self.button_credits)
        self.author_info.grid(row=9, column=0,
                              padx=20, pady=(0, 20), sticky="ews")
        
        self.append_control_tooltips()
        self.grid_rowconfigure(6, weight=1)

    # Callback for open button and initiator for loading data
    def button_open_callback(self, event=None) -> None:
        IsPathValid = utils.io.get_save_file()
        if (IsPathValid):
            self.save_dir = IsPathValid
            try:
                utils.io.sav_to_json(self.save_dir)
                utils.io.load_json()
                utils.io.check_is_player_data_complete()
                self.open_act_player_data_handler()
                self.open_act_vehicle_list_handler()
                self.open_act_player_stats_handler()
            except Exception as ex:
                messagebox.showerror("Open Failed", f"Failed to load save file:\n{ex}")
        else:
            pass
        # self.open_callback_debug()

    def button_save_callback(self, event=None) -> None:
        if (self.save_dir):
            utils.io.backup_save_file(self.save_dir)
            self.button_apply_callback()
            # utils.io.backup_save_file(self.save_dir) # TO DO HERE
            try:
                utils.io.json_to_sav(self.save_dir)
                messagebox.showinfo("Save Complete", "All change(s) has been saved!")
            except Exception as ex:
                messagebox.showerror("Save Failed", f"Failed to save file:\n{ex}")
        else:
            messagebox.showwarning("Warning!", "Load save file first!")

    def button_saveas_callback(self, event=None) -> None:
        saveas_dir = utils.io.set_saveas_file()
        # proceed to convert the json to sav if path exist
        if (saveas_dir):
            utils.io.backup_save_file(saveas_dir)
            self.button_apply_callback()
            try:
                utils.io.json_to_sav(saveas_dir)
                messagebox.showinfo("Save Complete", "All change(s) has been saved!")
            except Exception as ex:
                messagebox.showerror("Save Failed", f"Failed to save file:\n{ex}")
        else:
            pass
        
    def button_apply_callback(self) -> None:
        # We save the player data first
        data = self.player_data.get_entry_player_data()
        err = utils.io.set_player_data(data)
        if err:
            messagebox.showwarning("Warning!", err)
    
        # Afterward we save the vehicle upgrade
        id = self.vehicle_list.get_last_selected_id()
        if id != 0:
            data = self.vehicle_upgrades.get_optionMenu_edit(id)
            utils.io.set_vehicle_upgrade(data, id)

            data = self.car_settings.get_settings_edit(id)
            if data:
                err = utils.io.set_selected_car_settings(data, id)
                if err:
                    messagebox.showwarning("Warning!", err)
        
        # Now we refresh player stats
        self.open_act_player_stats_handler()

    def button_export_prst_callback(self) -> None:
        last_data = self.vehicle_list.get_last_selected_vehicle()
        ret = utils.io.get_vehicle_preset(last_data)
        if ret:
            messagebox.showinfo("Car Preset Exported!", f"#{last_data[0]}-{last_data[1]} Preset has been exported")

    def button_import_prst_callback(self) -> None:
        last_data = self.vehicle_list.get_last_selected_vehicle()
        ret = utils.io.set_vehicle_preset(last_data)
        self.vehicle_upgrades.get_vehicle_upgrades()
        self.car_settings.get_car_settings()
        if ret:
            messagebox.showinfo("Car Preset Imported!", f"Preset has been applied to #{last_data[0]}-{last_data[1]}")

    def button_credits(self) -> None:
        messagebox.showinfo("Credits", f"{utils.constants.MAIN_AUTHOR}")

    def button_rm_car_callback (self) -> None:
        last_data = self.vehicle_list.get_last_selected_vehicle()
        ret = messagebox.askyesno(f"Delete #{last_data[0]} {last_data[1]}",
                            f"Are you sure to delete #{last_data[0]} {last_data[1]}?")
        if ret:
            utils.io.rm_vehicle(last_data[0])
            self.open_act_vehicle_list_handler()
            messagebox.showinfo("Car removed!", f"Car #{last_data[0]} {last_data[1]} has been removed")

    def button_add_car_callback (self) -> None:
        chassis = ctk.CTkInputDialog(text="Enter desired car chassis:", title="Input Car Chassis")
        chassis = chassis.get_input()
        if chassis:
            count = utils.io.get_player_car_count()
            count = utils.io.increment_player_car_count(count)
            utils.io.add_vehicles(count, chassis)
            self.open_act_vehicle_list_handler()
            messagebox.showinfo("New Car",
                                "New car has been aded to your garage!")
    
    def button_patch_callback(self) -> None:
        if self.save_dir:
            utils.patch.load_json_patches()
            # patch_data = utils.patch.get_save_patch_status()

            checkboxes = utils.utils.CheckboxDialog(
                self,
                title="Select Patches...",
                description="Select appropriate patches for your save game:",
                options=utils.patch_constants.PATCH_DESC,
                width=480,
                height=360,
            )

            user_patch_req = checkboxes.result
            if user_patch_req:
                # utils.patch.set_patch_value_int(user_patch_req)
                utils.patch.patch_handler(user_patch_req, utils.patch.PATCH_FUNCS)
            utils.io.load_json()
        else:
            messagebox.showwarning("Warning!", "Load save file first!")

    # ----- Wrapper and Misc methods here ----- #
    # Wrapper for Player Data (tabbed) main task displayer
    def open_act_player_data_handler(self) -> None:
        self.player_data.update_player_data()

    # Wrapper for Vehicle List main task displayer
    def open_act_vehicle_list_handler(self) -> None:
        self.vehicle_list.get_vehicle_list()

    # Wrapper for Player Stats (Righternmost) main task displayer
    def open_act_player_stats_handler(self) -> None:
        self.player_stats.get_player_data()

    def open_callback_debug(self) -> None:
        utils.io.load_json()
        utils.io.check_is_player_data_complete()
        self.open_act_player_data_handler()
        self.open_act_vehicle_list_handler()
        self.open_act_player_stats_handler()

    def append_control_tooltips(self) -> None:
        utils.utils.ToolTip(self.button_open, "(O)pen a save file... (CTRL+O)")
        utils.utils.ToolTip(self.button_save, "(S)ave current file (CTRL+S)")
        utils.utils.ToolTip(self.button_saveas, "Save current file as... (CTRL+Shift+S)")
        utils.utils.ToolTip(self.button_apply, "Apply current edit")
        utils.utils.ToolTip(self.button_rm_car, "Remove selected car from garage")
        utils.utils.ToolTip(self.button_add_car, "Add car into garage")
        utils.utils.ToolTip(self.button_export_prst, "Export current selected car preset as file")
        utils.utils.ToolTip(self.button_import_prst, "Import car preset file to current selected car")

    # Method handler for showing last selected
    def show_last_selected(self) -> None:
        last_data = self.vehicle_list.get_last_selected_vehicle()

        if (last_data[0] == 0):
            self.label_action.destroy()
            del self.last_selected_text
            self.button_action.destroy()
            self.first_run = True

        if (self.first_run == True and last_data[0] != 0):
            self.init_last_selected(last_data[0], last_data[1])
        elif (self.first_run == False and last_data[0] != 0):
            self.last_selected_text = ctk.StringVar()
            self.last_selected_text.set(f"#{last_data[0]} {last_data[1]}")
            self.button_action.configure(textvariable=self.last_selected_text)
    
    # This method used for displaying the initial, below method used for updating and control
    def init_last_selected(self, last_selected, last_name) -> None:
        self.label_action = ctk.CTkLabel(self, text="Last selected:")
        self.label_action.grid(row=6, column=0, padx=20,
                               pady=(20, 0), sticky="sew")
        self.last_selected_text = ctk.StringVar()
        self.last_selected_text.set(f"#{last_selected} {last_name}")
        self.button_action = ctk.CTkButton(self, textvariable=self.last_selected_text,
                                           width=100, state="disabled",
                                           text_color_disabled="white")
        self.button_action.grid(row=7, column=0, padx=20, pady=(10, 20), sticky="sew")
        self.first_run = False

    # Wrapper caller from main
    def show_car_rm_add(self) -> None:
        self.button_rm_car.grid(row=4, column=0,
                       padx=20, pady=(10, 20), sticky="ew")
        self.button_add_car.grid(row=5, column=0,
                       padx=20, pady=(0, 20), sticky="ew")
        
    def hide_car_rm_add(self) -> None:
        self.button_rm_car.grid_forget()
        self.button_add_car.grid_forget()
        
    def show_preset_io(self) -> None:
        self.button_export_prst.grid(row=4, column=0,
                       padx=20, pady=(10, 20), sticky="ew")
        self.button_import_prst.grid(row=5, column=0,
                       padx=20, pady=(0, 20), sticky="ew")
    
    def hide_preset_io(self) -> None:
        self.button_export_prst.grid_forget()
        self.button_import_prst.grid_forget()

class tabs_section(ctk.CTkFrame):
    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)
        self.grid(row=0, column=0, sticky="nsew")
        self.grid_columnconfigure(0, weight=1)


class player_data_tab(ctk.CTkFrame):
    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)

        self.grid(row=0, column=0, sticky="nsew")
        
    # For deconstruct widgets
    def clean_player_data(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()
        del self.player_data
    
    def update_player_data(self) -> None:
        FLAG = utils.io.PLAYER_DATA_FLAG.R
        self.player_data = utils.io.get_player_data(FLAG)
        
        self.grid_columnconfigure(0, weight=1)
        self.entries = []
        self.labels = []
        
        for i, field in enumerate(utils.constants.PLAYER_STRINGS, start=0):  # Start from row 1
            self.label = ctk.CTkLabel(self, text=field + ":")
            self.label.grid(row=i, column=0, padx=10,
                            pady=(5,0), sticky="w")
            
            if i in {0, 1, 2, 8}:
                self.entry = ctk.CTkEntry(self, width=200,
                                          placeholder_text=f"{self.player_data[i]:,}")
            else:
                self.entry = ctk.CTkEntry(self, width=200,
                                          placeholder_text=self.player_data[i])
            self.entry.grid(row=i, column=1, padx=(20,0),
                            pady=(5,0), sticky="e")
            
            self.entries.append(self.entry)
            self.labels.append(self.label)
            
        self.append_player_data_tooltips()

    def get_entry_player_data(self) -> list:
        value = []
        for i, entry in enumerate(self.entries):
            temp_value = entry.get().strip()
            if ',' in temp_value or '.' in temp_value and i != 8:
                temp_value = temp_value.replace(',', '') \
                                       .replace('.', '')
                value.append(temp_value)
            else:
                temp_value = temp_value.replace(',', '')
                value.append(temp_value)

        return value
    
    def get_org_player_data(self) -> list[int | float]:
        return self.player_data
    
    def append_player_data_tooltips(self) -> None:
        for i, player_tooltips in enumerate(utils.constants.STR_TT_PLYR_CONST):
            utils.utils.ToolTip(self.entries[i], player_tooltips)
            utils.utils.ToolTip(self.labels[i], player_tooltips)

class vehicle_list_tab(ctk.CTkScrollableFrame):
    # variable to store the buttons
    buttons = []
    selected_button = None
    identifiers = None

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        self.grid(row=0, column=0, sticky="nsew")
        master.grid_columnconfigure(0, weight=1)
        master.grid_rowconfigure(0, weight=1)

        # Label and Entry placeholder
        self.equipped_car = ctk.CTkLabel(self, text=f"Load Save File First!")
        self.equipped_car.grid(row=0, column=0, padx=10, pady=(5,0), sticky="ew")
    
    # For deconstruct placeholder label and previous entries
    def clean_widget(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()
        self.buttons = []
    
    # Method to request vehicle data and display the list to the GUI element
    def get_vehicle_list(self) -> None:
        self.clean_widget()
        self.car_names, self.car_ids = utils.io.get_car_list()

        # We make tuple out of car_names, and car_ids
        identifiers = list(zip(self.car_names, self.car_ids))

        # We displaying the GUI element here
        for idx, (self.car_names, self.car_ids) in enumerate(identifiers):
            button = ctk.CTkButton(self, text=f"#{self.car_ids} {self.car_names}",
                                   fg_color="transparent", width=240,
                                   text_color=[("#000000"),("#ffffff")],
                                   font=ctk.CTkFont("Arial", 14), border_width=2,
                                   border_color=ctk.ThemeManager.theme["CTkButton"]["fg_color"],
                                   command=lambda b=idx, id=self.car_ids,
                                   name=self.car_names: self.button_callback(b, id, name))
            button.pack(pady=6)
            self.buttons.append(button)

    # Button callback to check last selected vehicle ids
    def button_callback(self, button, id, name) -> None:
        self.last_car_id = id
        self.last_car_name = name

        # If a button is already selected, reset its color
        if (self.selected_button == button):
            # Deselect
            self.buttons[self.selected_button].configure(fg_color="transparent")
            self.selected_button = None
            self.last_car_id = 0
            self.last_car_name = "None"
        else:
            try:
                self.buttons[self.selected_button].configure(fg_color="transparent")
            except:
                self.selected_button = None
                pass
            
            self.buttons[button].configure(fg_color=ctk.ThemeManager.theme["CTkButton"]["fg_color"])  # Change to your desired highlight color
            self.selected_button = button

        # Update UI element in Control frame, and Vehicle Upgrades attribute
        self.control_frame.show_last_selected()
        self.vehicle_upgrades.get_vehicle_upgrades()
        self.car_settings.get_car_settings()
        
        # Print the button's unique ID to the console
        # print(f"Button clicked: ID {id}")

    # Getter for selected car id and chassic code
    def get_last_selected_vehicle(self) -> list[str | int]:
        return list((self.last_car_id, self.last_car_name))
    
    # Getter for selected car id only!
    def get_last_selected_id(self) -> int:
        try:
            self.last_car_id
        except AttributeError:
            self.last_car_id = 0  # We print 0 to identify that we haven't selected the car
        
        return self.last_car_id    

class vehicle_upgrade_tab(ctk.CTkFrame):
    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)

        self.grid(row=0, column=0, sticky="nsew")
        master.grid_columnconfigure(0, weight=1)
        master.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

    def clean_widget(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()

    # Wrapper method for external class usage
    def get_vehicle_upgrades(self) -> None:
        id = self.vehicle_list.get_last_selected_id()
        if (id != 0):
            data = utils.io.get_selected_car_upgrades(id)
            self.clean_widget()
            self.levels = []
            self.set_vehicle_upgrades(data)
        elif (id == 0):
            self.clean_widget()
    
    # Getter for current OptionMenu values
    def get_optionMenu_edit(self, id) -> list:
        # First we check whether user has selected car or not
        if (id != 0):
            data = []
            # We get the levels var to get each OptionMenu values
            for i, option_menu in enumerate(self.levels):
                value = option_menu.get()
                if i == 15: # Input sanitation for mileages
                    value = value.replace(',', '')
                data.append(value)

            return data

    # This method used for displaying to GUI element
    def set_vehicle_upgrades(self, data) -> None:
        # Loop to create Labels and OptionMenus
        width=200
        for i, field in enumerate(utils.constants.UPGRADES_STRINGS):
            self.label = ctk.CTkLabel(self, text=field)
            self.label.grid(row=i, column=0, padx=10, pady=5, sticky="w")

        # Dynamically set the value based off data from JSON; need several ifs
            if i in range(0,3):
                # Chassis code, Engine Swap, Aura
                self.option_menu = ctk.CTkEntry(self, width=width, placeholder_text=data[i])
                self.option_menu.grid(row=i, column=1, padx=10, pady=(5,0), sticky="e")

            elif i == 3:
                # Engine PU
                self.option_var = ctk.StringVar(value=utils.constants.LEVEL_STRINGS[data[i]])
                self.option_menu = ctk.CTkOptionMenu(self, width=width,
                                                     values=utils.constants.LEVEL_STRINGS,
                                                     variable=self.option_var)
                self.option_menu.grid(row=i, column=1, padx=10, pady=(5,0), sticky="e")
            
            elif i in {4,5}:
                # Intake, Exhaust
                self.option_var = ctk.StringVar(value=utils.constants.LEVEL_STRINGS[data[i]])
                self.option_menu = ctk.CTkOptionMenu(self, width=width,
                                                     values=utils.constants.LEVEL_EXH_INTK,
                                                     variable=self.option_var)
                self.option_menu.grid(row=i, column=1, padx=10, pady=(5,0), sticky="e")
            
            elif i in range(6, 13):
                # Most of Handling
                self.option_var = ctk.StringVar(value=utils.constants.LEVEL_STRINGS[data[i]])
                self.option_menu = ctk.CTkOptionMenu(self, width=width,
                                                     values=utils.constants.LEVEL_HANDLINGS,
                                                     variable=self.option_var)
                self.option_menu.grid(row=i, column=1, padx=10, pady=(5,0), sticky="e")
            
            elif i in {13, 14}:
                # LSD and Nitro
                self.option_var = ctk.StringVar(value=utils.constants.LEVEL_STRINGS[data[i]])
                self.option_menu = ctk.CTkOptionMenu(self, width=width,
                                                     values=utils.constants.LEVEL_MISC,
                                                     variable=self.option_var)
                self.option_menu.grid(row=i, column=1, padx=10, pady=(5,0), sticky="e")
            
            elif i == 15:
                # Car' mileage entry
                self.option_menu = ctk.CTkEntry(self, width=width, placeholder_text=data[i])
                self.option_menu.grid(row=i, column=1, padx=10, pady=(5,0), sticky="e")
            
            # Store OptionMenu selections (for later)
            self.levels.append(self.option_menu)
        self.append_veh_up_tooltip()
    
    def append_veh_up_tooltip(self) -> None:
        utils.utils.ToolTip(self.levels[0], "Vehicle's Chassis Code/ID. Used for body swap.\n"
                                           "Check repository wiki for valid internal IDs/Chassis code.")
        utils.utils.ToolTip(self.levels[1], "Vehicle's Engine.\n"
                                           "To revert into original Engine, rename it as None, or same as Chassis code.\n"
                                           "Check repository wiki for valid Engine code.")
        utils.utils.ToolTip(self.levels[2], "Vehicle's Aura.\n"
                                           "Check repository wiki for valid Aura ID.")
        utils.utils.ToolTip(self.levels[15], "Your vehicle mileages.\n"
                                            "Should write the decimal using period/dot (.)")


class car_settings_tab(ctk.CTkScrollableFrame):
    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)

        self.grid(row=0, column=0, sticky="nsew")
        master.grid_columnconfigure(0, weight=1)
        master.grid_rowconfigure(0, weight=1)

        # Per-car LSD display mode override. Auto keeps both sides visible.
        self.lsd_mode_by_car = {}
        self.lsd_modes = [
            "Auto (detect 4WD)",
            "FR/RR (rear LSD only)",
            "FF/FWD (front LSD only)",
            "4WD/AWD (front + rear LSD)",
        ]

        self.placeholder = ctk.CTkLabel(self, text="Select a vehicle to edit car settings")
        self.placeholder.grid(row=0, column=0, padx=10, pady=10, sticky="w")

    def _get_lsd_mode(self, car_id: int) -> str:
        return self.lsd_mode_by_car.get(car_id, self.lsd_modes[0])

    def _set_lsd_mode(self, selected_mode: str) -> None:
        car_id = self.vehicle_list.get_last_selected_id()
        if car_id != 0:
            self.lsd_mode_by_car[car_id] = selected_mode
            self.get_car_settings()

    def _is_lsd_setting_visible(self, enum_key: str, selected_mode: str, is_4wd: bool) -> bool:
        front_keys = {
            "ECarSetting::LSDFrontInitialTorque",
            "ECarSetting::LSDFrontRatio",
            "ECarSetting::LSDTypeFront",
        }
        rear_keys = {
            "ECarSetting::LSDRearInitialTorque",
            "ECarSetting::LSDRearRatio",
            "ECarSetting::LSDTypeRear",
        }

        if selected_mode == self.lsd_modes[0]:
            # Auto mode only distinguishes 4WD reliably.
            # Non-4WD defaults to rear-only until user picks FF/FWD manually.
            selected_mode = self.lsd_modes[3] if is_4wd else self.lsd_modes[1]

        if enum_key in front_keys:
            return selected_mode != self.lsd_modes[1]
        if enum_key in rear_keys:
            return selected_mode != self.lsd_modes[2]
        return True

    def _should_show_car_setting(self, enum_key: str, selected_mode: str, is_4wd: bool) -> bool:
        """Determine if a car setting should be shown based on car type and mode.
        
        Args:
            enum_key: Setting enum key (e.g., 'ECarSetting::TorqueBalane')
            selected_mode: LSD display mode (Auto, FR/RR, FF/FWD, 4WD/AWD)
            is_4wd: Whether the car is detected as 4WD
            
        Returns:
            True if setting should be shown, False otherwise
        """
        # TorqueBalance: only show for 4WD vehicles
        if enum_key == "ECarSetting::TorqueBalane":
            return is_4wd
        
        # All other settings (LSD-related): use existing logic
        return self._is_lsd_setting_visible(enum_key, selected_mode, is_4wd)

    def clean_widget(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()

    def get_car_settings(self) -> None:
        id = self.vehicle_list.get_last_selected_id()
        if id != 0:
            self.current_car_id = id
            data = utils.io.get_selected_car_settings(id)
            self.clean_widget()
            if data:
                self.set_car_settings(data)
        else:
            self.clean_widget()
            self.placeholder = ctk.CTkLabel(self, text="Select a vehicle to edit car settings")
            self.placeholder.grid(row=0, column=0, padx=10, pady=10, sticky="w")

    def set_car_settings(self, data: dict) -> None:
        self.tx_entries = {}
        self.gear_ratio_entries = []
        self.setting_entries = {}
        selected_mode = self._get_lsd_mode(self.current_car_id)
        is_4wd = bool(data.get("is_4wd", False))

        row = 0
        title = ctk.CTkLabel(self, text="Transmission", font=ctk.CTkFont(size=15, weight="bold"))
        title.grid(row=row, column=0, padx=10, pady=(8, 4), sticky="w")
        row += 1

        # Number of gears is read-only in-game, so we display it without edit control.
        self.number_of_gears = int(data["number_of_gears"])
        gears_label = ctk.CTkLabel(self, text="Number of Gears")
        gears_label.grid(row=row, column=0, padx=10, pady=4, sticky="w")
        gears_value = ctk.CTkLabel(self, text=str(self.number_of_gears))
        gears_value.grid(row=row, column=1, padx=10, pady=4, sticky="e")
        row += 1

        transmission_rows = [
            ("Reverse Gear Ratio", "reverse_gear_ratio"),
            ("Final Gear Ratio", "final_gear_ratio"),
        ]

        for label_text, key in transmission_rows:
            label = ctk.CTkLabel(self, text=label_text)
            label.grid(row=row, column=0, padx=10, pady=4, sticky="w")

            default_value = data[key]
            entry = ctk.CTkEntry(self, width=180, placeholder_text=str(default_value))
            entry.grid(row=row, column=1, padx=10, pady=4, sticky="e")
            self.tx_entries[key] = (entry, default_value)
            row += 1

        ratio_title = ctk.CTkLabel(self, text="Gear Ratios", font=ctk.CTkFont(size=15, weight="bold"))
        ratio_title.grid(row=row, column=0, padx=10, pady=(12, 4), sticky="w")
        row += 1

        gear_count = max(self.number_of_gears, len(data["gear_ratios"]))
        ratios = list(data["gear_ratios"])
        while len(ratios) < gear_count:
            ratios.append(1.0)

        for index in range(gear_count):
            label = ctk.CTkLabel(self, text=f"Gear {index + 1} Ratio")
            label.grid(row=row, column=0, padx=10, pady=4, sticky="w")

            default_ratio = ratios[index]
            entry = ctk.CTkEntry(self, width=180, placeholder_text=str(default_ratio))
            entry.grid(row=row, column=1, padx=10, pady=4, sticky="e")
            self.gear_ratio_entries.append((entry, default_ratio))
            row += 1

        setting_title = ctk.CTkLabel(self, text="Handling Settings", font=ctk.CTkFont(size=15, weight="bold"))
        setting_title.grid(row=row, column=0, padx=10, pady=(12, 4), sticky="w")
        row += 1

        mode_label = ctk.CTkLabel(self, text="LSD display mode")
        mode_label.grid(row=row, column=0, padx=10, pady=(2, 6), sticky="w")
        self.lsd_mode_var = ctk.StringVar(value=selected_mode)
        mode_menu = ctk.CTkOptionMenu(self, width=220,
                                      values=self.lsd_modes,
                                      variable=self.lsd_mode_var,
                                      command=self._set_lsd_mode)
        mode_menu.grid(row=row, column=1, padx=10, pady=(2, 6), sticky="e")
        row += 1

        if selected_mode == self.lsd_modes[0]:
            auto_text = "Auto detect result: 4WD/AWD (front + rear)" if is_4wd else "Auto detect result: non-4WD (rear only by default)"
            auto_note = ctk.CTkLabel(self, text=auto_text)
            auto_note.grid(row=row, column=0, columnspan=2, padx=10, pady=(0, 6), sticky="w")
            row += 1

        for display_name, enum_key, min_value, max_value, default in utils.constants.CAR_SETTINGS_META:
            # Internal counter setting should not be edited from UI.
            if enum_key == "ECarSetting::Num":
                continue

            if not self._should_show_car_setting(enum_key, selected_mode, is_4wd):
                continue

            if enum_key in utils.constants.CAR_SETTING_CHOICES:
                range_text = " / ".join(utils.constants.CAR_SETTING_CHOICES[enum_key].values())
            elif (min_value, max_value) == (0, 1):
                range_text = "0 or 1"
            else:
                range_text = f"{min_value}..{max_value}"
            label = ctk.CTkLabel(self, text=f"{display_name} ({range_text})")
            label.grid(row=row, column=0, padx=10, pady=4, sticky="w")

            current_value = data["settings"].get(enum_key, default)

            if enum_key in utils.constants.CAR_SETTING_CHOICES:
                choice_map = utils.constants.CAR_SETTING_CHOICES[enum_key]
                current_value = choice_map.get(current_value, str(current_value))
                option_var = ctk.StringVar(value=current_value)
                entry = ctk.CTkOptionMenu(self, width=180,
                                          values=list(choice_map.values()),
                                          variable=option_var)
            elif enum_key in utils.constants.CAR_SETTING_SCALES:
                scaled_values = [str(value) for value in range(min_value, max_value + 1)]
                option_var = ctk.StringVar(value=str(current_value))
                entry = ctk.CTkOptionMenu(self, width=180,
                                          values=scaled_values,
                                          variable=option_var)
            else:
                entry = ctk.CTkEntry(self, width=180, placeholder_text=str(current_value))

            entry.grid(row=row, column=1, padx=10, pady=4, sticky="e")
            self.setting_entries[enum_key] = (entry, current_value)
            row += 1

    def get_settings_edit(self, id: int) -> dict | None:
        if id == 0 or not hasattr(self, "tx_entries"):
            return None

        reverse_raw = self.tx_entries["reverse_gear_ratio"][0].get().strip()
        final_raw = self.tx_entries["final_gear_ratio"][0].get().strip()

        number_of_gears = self.number_of_gears
        reverse_gear_ratio = reverse_raw if reverse_raw else self.tx_entries["reverse_gear_ratio"][1]
        final_gear_ratio = final_raw if final_raw else self.tx_entries["final_gear_ratio"][1]

        gear_ratios = []
        for entry, default in self.gear_ratio_entries:
            value = entry.get().strip()
            gear_ratios.append(value if value else default)

        settings = {}
        for enum_key, (entry, default) in self.setting_entries.items():
            if enum_key in utils.constants.CAR_SETTING_CHOICES or enum_key in utils.constants.CAR_SETTING_SCALES:
                settings[enum_key] = entry.get()
            else:
                value = entry.get().strip()
                settings[enum_key] = value if value else default

        return {
            "number_of_gears": number_of_gears,
            "reverse_gear_ratio": reverse_gear_ratio,
            "final_gear_ratio": final_gear_ratio,
            "gear_ratios": gear_ratios,
            "settings": settings,
        }
        
class status_section(ctk.CTkFrame):
    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)

    # For deconstruct placeholder label and previous entries
    def update_player_data(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()

    # We get the data and prepare to display it on the UI element
    def get_player_data(self) -> None:
        FLAG = utils.io.PLAYER_DATA_FLAG.R
        self.update_player_data()
        
        # Get JSON data from Backend
        player_data = utils.io.get_player_data(FLAG)

        self.stats_title = ctk.CTkLabel(self, text="Player Stats", fg_color="transparent",
                                        anchor="center", font=ctk.CTkFont(size=16, weight="bold"))
        self.stats_title.grid(row=0, column=0, columnspan=2, padx=20, pady=(0, 10), sticky="ew")
        self.grid_columnconfigure(1, weight=1)

        for i, value in enumerate(utils.constants.STATUS_STRINGS, start=0):
            stats = ctk.CTkLabel(self, text=value, fg_color="transparent", width=120, anchor="w")
            stats.grid(row=(i+1), column=0, padx=10, sticky="w")
            
            # If conditional for formatting purposes
            if i in {0, 1, 2}:
                stats_value = ctk.CTkLabel(self, text=f"{player_data[i]:,}",
                                           fg_color="transparent")
            elif (i == 8):
                stats_value = ctk.CTkLabel(self, text=f"{player_data[i]:,} km",
                                           fg_color="transparent")
            elif (i == 11):
                stats_value = ctk.CTkLabel(self, text=f"{len(self.vehicle_list.buttons)}",
                                           fg_color="transparent")
            else:
                stats_value = ctk.CTkLabel(self, text=player_data[i],
                                           fg_color="transparent")

            stats_value.grid(row=(i+1), column=1, padx=10, sticky="w")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Set window attributes
        self.title("Tokyo Xtreme Racer - Save Editor")
        self.iconbitmap('./app.ico')
        self.geometry(f"{1000}x{720}")

        # Bootstrap things
        utils.io.check_tmp_exist()
        utils.io.set_default_start_dir()
        utils.io.set_default_backup_dir()

        # Adjust rows and columns
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=0)

        # create TabView
        self.tab_view = ctk.CTkTabview(self, command=self.on_tab_change)
        self.tab_view.grid(row=0, rowspan=4, column=1, padx=10,
                           pady=(5,10), sticky="nsew")
        
        # Add player status section
        self.player_stats = status_section(self, width=200)
        self.player_stats.grid(row=0, rowspan=4, column=2, padx=(0, 10),
                               pady=(10, 10),sticky="nsew")
        self.grid_rowconfigure(3, weight=1)

        # Control frame
        self.control_frame = control_section(self, width=160)
        self.control_frame.grid(row=0, rowspan=4, column=0, sticky="ns")

        # Prepares tab
        # Player data tab
        self.player_data_tab = self.tab_view.add("Player Data")
        self.player_data = player_data_tab(self.player_data_tab)

        # Vehicles list tab
        self.vehicle_list_tab = self.tab_view.add("Vehicles List")
        self.vehicle_list = vehicle_list_tab(self.vehicle_list_tab)

        # Vehicles upgrade
        self.vehicle_upgrades_tab = self.tab_view.add("Vehicle Upgrades")
        self.vehicle_upgrades = vehicle_upgrade_tab(self.vehicle_upgrades_tab)

        # Car settings
        self.car_settings_tab = self.tab_view.add("Car Settings")
        self.car_settings = car_settings_tab(self.car_settings_tab)

        # We set controllers & keybinds here
        self.set_controller()
        self.set_keybind()

    def set_controller(self):
        # Tabs
        self.player_data.control_frame = self.control_frame
        self.vehicle_list.control_frame = self.control_frame
        self.vehicle_upgrades.control_frame = self.control_frame
        self.car_settings.control_frame = self.control_frame

        self.player_stats.control_frame = self.control_frame
        self.player_stats.vehicle_list = self.vehicle_list

        # Tab with Tab
        self.vehicle_list.vehicle_upgrades = self.vehicle_upgrades
        self.vehicle_upgrades.vehicle_list = self.vehicle_list
        self.vehicle_list.car_settings = self.car_settings
        self.car_settings.vehicle_list = self.vehicle_list
        
        # Reference for control_frame
        self.control_frame.player_data = self.player_data
        self.control_frame.vehicle_list = self.vehicle_list
        self.control_frame.vehicle_upgrades = self.vehicle_upgrades
        self.control_frame.car_settings = self.car_settings
        self.control_frame.tab_view = self.tab_view

        self.control_frame.player_stats = self.player_stats

    def set_keybind(self):
        # We set both the lower and upper case in case capslock on or off
        # CTRL + S; for Save
        self.bind('<Control-s>', self.control_frame.button_save_callback)
        self.bind('<Control-S>', self.control_frame.button_save_callback)

        # CTRL + SHIFT + S; for Save As
        self.bind('<Control-Shift-s>', self.control_frame.button_saveas_callback)
        self.bind('<Control-Shift-S>', self.control_frame.button_saveas_callback)

        # CTRL + O; for Open
        self.bind('<Control-o>', self.control_frame.button_open_callback)
        self.bind('<Control-O>', self.control_frame.button_open_callback)

    def on_tab_change(self):
        current_tab = self.tab_view.get()
        if current_tab == "Vehicles List":
            self.control_frame.hide_preset_io()
            self.control_frame.show_car_rm_add()
        if current_tab == "Vehicle Upgrades":
            self.control_frame.hide_car_rm_add()
            self.control_frame.show_preset_io()
        if current_tab == "Car Settings":
            self.control_frame.hide_car_rm_add()
            self.control_frame.hide_preset_io()
        if current_tab == "Player Data":
            self.control_frame.hide_car_rm_add()
            self.control_frame.hide_preset_io()

app = App()
app.mainloop()