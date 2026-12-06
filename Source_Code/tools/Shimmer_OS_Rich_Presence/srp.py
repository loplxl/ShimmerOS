import json
import customtkinter as ctk
from tkinter import StringVar
from pathlib import Path
from sys import platform, executable
from os import environ, path
import utils
import subprocess
DEF_DETAILS = "Performance, privacy, stability, all in one"
DEF_STATE = "Open source Custom OS"
DEF_BUTTON = "👑 Join Shimmer OS 👑"

def data_local_dir() -> Path:
    if "win" in platform and platform != "darwin":
        localappdata = Path(environ.get("LOCALAPPDATA", ""))
        if localappdata:
            return localappdata
        return Path.home() / "AppData" / "Local"
    elif platform == "darwin": # idk who would run this on mac or if it would even work but enjoy?
        return Path.home() / "Library" / "Application Support"
    elif platform == "linux":
        return Path(environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")

def config_file_path() -> Path:
    return data_local_dir() / "shimmer_rich_presence" / "config.json"

CONFIG_FILE_PATH = config_file_path()

def get_rp_exe_path():
    base = "executables/shimmer_rich_presence"
    if not utils.os_is_linux():
        base += ".exe"
    return Path(utils.resource_path(base))

def on_close(self):
    print("close srptoplevel")
    self.SRPtoplevel.destroy()

def apply(self):
    createnewtl = False
    try:
        if not self.SRPtoplevel.winfo_exists():
            createnewtl = True
    except Exception:
        createnewtl = True
    if createnewtl:
        print("Creating new SRPtoplevel")
        self.SRPtoplevel = ctk.CTkToplevel(self, fg_color="#201d26")
        def char_limit(limit):
            return (
                self.SRPtoplevel.register(
                    lambda proposed: len(proposed) <= limit
                ),
                "%P"
            )
        self.SRPtoplevel.protocol("WM_DELETE_WINDOW", lambda: on_close(self))
        self.SRPtoplevel.geometry("550x300")
        self.SRPtoplevel.title("Customise Shimmer OS Rich Presence")

        #create a frame to hold entries, then pack the frame and submit button

        if not path.exists(CONFIG_FILE_PATH):
            details = StringVar(value=DEF_DETAILS)
            state = StringVar(value=DEF_STATE)
            button = StringVar(value=DEF_BUTTON)
        else:
            with CONFIG_FILE_PATH.open("r") as f:
                json_formatted = json.load(f)
            details = StringVar(value=json_formatted["details"])
            state = StringVar(value=json_formatted["state"])
            button = StringVar(value=json_formatted["button"])

        self.srpVarFrame = ctk.CTkFrame(self.SRPtoplevel, fg_color="#201d26")

        detailsFrame = ctk.CTkFrame(self.srpVarFrame, fg_color="transparent")
        detailsLabel = ctk.CTkLabel(detailsFrame, text="First line of presence")
        detailsEntry = ctk.CTkEntry(detailsFrame, textvariable=details, justify="center", validate="key", validatecommand=char_limit(128))

        detailsLabel.pack()
        detailsEntry.pack(fill="x")
        detailsFrame.grid(row=0, column=0, sticky="ew", padx=10, pady=(5, 0))

        stateFrame = ctk.CTkFrame(self.srpVarFrame, fg_color="transparent")
        stateLabel = ctk.CTkLabel(stateFrame, text="Second line of presence")
        stateEntry = ctk.CTkEntry(stateFrame, textvariable=state, justify="center", validate="key", validatecommand=char_limit(128))

        stateLabel.pack()
        stateEntry.pack(fill="x")
        stateFrame.grid(row=1, column=0, sticky="ew", padx=10, pady=(5, 0))

        buttonFrame = ctk.CTkFrame(self.srpVarFrame, fg_color="transparent")
        buttonLabel = ctk.CTkLabel(buttonFrame, text="Button text")
        buttonEntry = ctk.CTkEntry(buttonFrame, textvariable=button, justify="center", validate="key", validatecommand=char_limit(32))

        buttonLabel.pack()
        buttonEntry.pack(fill="x")
        buttonFrame.grid(row=2, column=0, sticky="ew", padx=10, pady=5)

        warningLabel = ctk.CTkLabel(self.srpVarFrame, text="Please note that Discord does not let you view your own button on the status.\nIf you use the rich presence, you may need to check on an alt or ask a friend to see it.")
        warningLabel.grid(row = 3, column = 0, sticky = "ew", padx = 10, pady = 8)

        submitButton = ctk.CTkButton(
            self.srpVarFrame,
            text = "Confirm and start",
            font=ctk.CTkFont(size=20),
            fg_color="#00aa00",
            hover_color="#006600"
        )
        submitButton.configure(command=lambda self=self: submit(self, details, state, button, submitButton))
        submitButton.grid(row = 4, column = 0, padx = 10, pady = 8)

        self.srpVarFrame.grid_columnconfigure(0, weight=1)
        self.srpVarFrame.pack(side="top", pady=(10, 0), fill="x")
    self.SRPtoplevel.attributes("-topmost", True)
    self.SRPtoplevel.after(10, lambda: self.SRPtoplevel.attributes("-topmost", False))

def submit(self, details, state, button, btn):
    if platform.startswith("win"):
        subprocess.run(
            ["taskkill", "/f", "/im", "shimmer_rich_presence.exe"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW,
            check=False,
            timeout=15
        )
    details.set(details.get()[:128])
    state.set(state.get()[:128])
    button.set(button.get()[:32])
    json_formatted = {
        "details": details.get(),
        "state": state.get(),
        "button": button.get()
    }
    CONFIG_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE_PATH.touch()
    with CONFIG_FILE_PATH.open("w") as f:
        json.dump(json_formatted, f, indent=4)
    rp_exe_path = get_rp_exe_path()
    print(f"Running: <{rp_exe_path}>")
    utils.launch_detached(rp_exe_path, cwd=str(rp_exe_path.parent))
    utils.add_to_startup(rp_exe_path)
    btn.configure(text = "Success!")
    btn.master.after(3000, lambda: btn.configure(text="Confirm and start"))
def default(self, btn):
    print("Trying to kill shimmer rich presence")
    utils.remove_from_startup(get_rp_exe_path())
    if platform == "linux":
        utils.kill_by_name("shimmer_rich_presence")
    else:
        utils.kill_by_name("shimmer_rich_presence.exe")
    if btn != None:
        btn.configure(text = "Success!")
        btn.master.after(3000, lambda: btn.configure(text="Default"))
