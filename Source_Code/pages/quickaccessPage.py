import customtkinter as ctk
import os
try:
    from subprocess import Popen, DETACHED_PROCESS, CREATE_NEW_PROCESS_GROUP, CREATE_NEW_CONSOLE
except ImportError:
    print("linux import error for subprocess specifics")
    from subprocess import Popen # dont ask
COLUMN_COUNT = 4
THREADER_SOFTWARE_NAMES = ["thread", "gov", "prio"]
names = {
    "autoruns.exe": ("Autoruns",22),
    "GoInterruptPolicy.exe": ("GoInterruptPolicy",20),
    "NSudo.exe": ("NSudo",22),
    "AutoGpuAffinity": ("Auto Gpu Affinity",20,"AutoGpuAffinity\\AutoGpuAffinity.exe"),
    "dynamic-timer-resolution.exe": ("Dynamic Timer Resolution",20,"dynamic-timer-resolution")
}

built_ins = {
    "USB Latency Analyzer": [["cmd","/c","powershell","-NoExit","-NoProfile","-ExecutionPolicy","Bypass","-Command","irm https://tools.mariusheier.com/cpudirect.ps1 | iex"],20],
    "Measure Timer Resolution": [[f"{os.getcwd()[:2]}/Shimmer/Software/_internal/TimerResolution/MeasureSleep.exe"], 20],
    "Activate Windows": [["powershell","-w","h","-NoExit","-NoProfile","-ExecutionPolicy","Bypass","-Command","irm https://get.activated.win | iex"],20]
}
class quickaccessPage(ctk.CTkFrame):
    def __init__(self, QA_DIR, SHIMMER_DIR, master):
        super().__init__(master=master.main_area, fg_color="transparent")
        self.titleBar = ctk.CTkLabel(self, text="Quick Access", font=ctk.CTkFont(size=32,weight="bold"), bg_color="#1d1a23", height=50)
        self.titleBar.pack(side="top", fill="x", pady=(0,5))

        # search software directory for threading exe
        search_directories = [
            os.path.join(SHIMMER_DIR, directory)
            for directory in os.listdir(SHIMMER_DIR)
            if directory != "Software"
            and os.path.isdir(os.path.join(SHIMMER_DIR, directory))
        ]
        print(f"Searching directories for thread executable {search_directories}")
        for directory in search_directories:
            for root, dirs, files in os.walk(directory):
                for file in files:
                    filename_parsed = file.lower()
                    is_name_match = False
                    for trigger in THREADER_SOFTWARE_NAMES:
                        if trigger in filename_parsed:
                            is_name_match = True
                            break
                    if not is_name_match:
                        print("Error, could not find the threader software, either it isn't made yet, or the name doesn't match.")
                    elif ".exe" in filename_parsed:
                        full_path = os.path.join(root, file)
                        parsed_name = filename_parsed.replace("_", ' ').rsplit(".exe", 1)[0].title()
                        print(f"Found {parsed_name} location: {full_path}")
                        built_ins[parsed_name] = [[full_path], 20]

                        

        if not os.path.exists(QA_DIR):
            os.mkdir(QA_DIR)
            downloadedApps = []
        else:
            downloadedApps = os.listdir(QA_DIR)

        launchFrame = ctk.CTkFrame(self, fg_color="transparent")
        column = -1
        row = 0
        for app in downloadedApps:
            print(f"Adding {app}")
            column += 1
            if column % COLUMN_COUNT == 0:
                row += 1
                column = 0

            appFrame = ctk.CTkFrame(launchFrame)
            appFrame.grid_propagate(False)

            w = round((master.width/1250*1020-35)/4)
            appFrame.configure(height=40,width=w)

            appFrame.grid_columnconfigure(0, weight=1)
            appFrame.grid_rowconfigure(0, weight=1)

            data = names[app] #data[0] is name to display, data[1] is the size of font
            try:
                loc = f"{QA_DIR}\\{data[2]}"
            except IndexError:
                loc = f"{QA_DIR}\\{app}"
            appLaunchButton = ctk.CTkButton(appFrame, text=data[0], width=90, font=ctk.CTkFont(size=data[1]))
            def launch(loc):
                print(f"Launching {loc}")
                try:
                    Popen([loc],creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP)
                except FileNotFoundError:
                    print(f"{loc} doesnt exist")
            appLaunchButton.configure(command=lambda loc=loc: launch(loc))
            master.shrink(appLaunchButton,w-20,data[1])
            appLaunchButton.grid(row=0,column=0,sticky="nsew")
            appFrame.grid(row=row,column=column,padx=5,pady=5,sticky="ew")
        
        for name, data in built_ins.items():
            cmd, font_size = data
            print(f"Adding {name}")
            column += 1
            if column % 4 == 0:
                row += 1
                column = 0

            appFrame = ctk.CTkFrame(launchFrame)
            appFrame.grid_propagate(False)

            w = round((master.width / 1250 * 1020 - 35) / 4)
            appFrame.configure(height=40, width=w)

            appFrame.grid_columnconfigure(0, weight=1)
            appFrame.grid_rowconfigure(0, weight=1)

            appLaunchButton = ctk.CTkButton(appFrame,text=name,width=90,font=ctk.CTkFont(size=font_size))
            master.shrink(appLaunchButton, w-10, font_size)
            def launch(cmd=cmd):
                print(f"Launching: {cmd}")
                Popen(cmd,creationflags=CREATE_NEW_CONSOLE)
            appLaunchButton.configure(command=launch)

            appLaunchButton.grid(row=0, column=0, sticky="nsew")
            appFrame.grid(row=row, column=column, padx=5, pady=5, sticky="ew")
        launchFrame.pack()
