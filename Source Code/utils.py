from os import path, listdir, kill, getenv
import sys
import subprocess
from pathlib import Path
global is_linux
is_linux = None
def os_is_linux():
    if is_linux == None:
        platform = sys.platform
        if "win" in platform and platform != "darwin":
            return False
        elif platform == "linux":
            return True
    else:
        return is_linux

is_linux = os_is_linux()
if not is_linux:
    import win32com.client
def remove_from_startup(path: Path):
    path = path.resolve()

    if not is_linux:
        startup = Path(getenv("APPDATA")) / r"Microsoft\Windows\Start Menu\Programs\Startup"
        shortcut_path = startup / f"{path.stem}.lnk"
    else:
        startup = Path.home() / ".config" / "autostart"
        shortcut_path = startup / f"{path.stem}.desktop"

    shortcut_path.unlink(missing_ok=True)
def add_to_startup(path: Path):
    path = path.resolve()
    if not is_linux:
        startup = Path(getenv("APPDATA")) / r"Microsoft\Windows\Start Menu\Programs\Startup"
        shortcut_path = startup / f"{path.stem}.lnk"

        shell = win32com.client.Dispatch("WScript.Shell")
        shortcut = shell.CreateShortCut(str(shortcut_path))

        shortcut.TargetPath = str(path)
        shortcut.WorkingDirectory = str(path.parent)
        shortcut.save()
    else:
        startup = Path.home() / ".config" / "autostart"
        startup.mkdir(parents=True, exist_ok=True)

        desktop_file = startup / f"{path.stem}.desktop"
        desktop_file_contents = f"""[Desktop Entry]
Type=Application
Name={path.stem}
Exec="{path}"
Terminal=false
X-GNOME-Autostart-enabled=true
"""
        desktop_file.write_text(desktop_file_contents)
def kill_by_name(name):
    if sys.platform == "linux":
        for pid in listdir("/proc"):
            if not pid.isdigit():
                continue
            try:
                with open(f"/proc/{pid}/cmdline", 'r') as f:
                    proc_name = f.read().strip().rsplit('/',1)[1].strip()[:-1] # cut off \0
                #print(f"{pid}: {proc_name}")
                if proc_name == name:
                    print(f"Killed {pid}")
                    subprocess.Popen(["kill", "-9", pid])
            except Exception as e:
                continue
    elif "win" in sys.platform and sys.platform != "darwin":
        subprocess.Popen(["taskkill", "/f", "/im", name], creationflags = 
            subprocess.DETACHED_PROCESS
            | subprocess.CREATE_NEW_PROCESS_GROUP
            | subprocess.CREATE_NO_WINDOW)
def launch_detached(args, cwd=None):
    kwargs = {
        "cwd": cwd,
        "stdin": subprocess.DEVNULL,
        "stdout": subprocess.DEVNULL,
        "stderr": subprocess.DEVNULL,
        "close_fds": True,
    }
    if sys.platform == "win32":
        kwargs["creationflags"] = (
            subprocess.DETACHED_PROCESS
            | subprocess.CREATE_NEW_PROCESS_GROUP
            | subprocess.CREATE_NO_WINDOW
        )
    else:
        kwargs["start_new_session"] = True

    return subprocess.Popen(args, **kwargs)
def resource_path(relative_path):
    if is_linux:
        relative_path = relative_path.replace("\\", '/')
    if getattr(sys, 'frozen', False):  # running as PyInstaller
        base_path = sys._MEIPASS
    else:
        base_path = path.abspath(".")
    return path.join(base_path, relative_path)
def linux_detected():
    global is_linux
    is_linux = True