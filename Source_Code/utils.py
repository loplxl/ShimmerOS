from version_parsing.Version import Version
global version
version = Version("1.7.1.4")
global criticals_url
criticals_url = "https://raw.githubusercontent.com/loplxl/ShimmerOS/refs/heads/main/criticals.json"

def debug_enabled():
    global version
    version = Version("1.0.0")

from os import path, listdir, kill, getenv
import sys
import subprocess
from pathlib import Path
import aiohttp
from datetime import datetime as dt
global is_linux
is_linux = None

async def check_update_available(self, log_func):
    log_func(f"Checking if an update is available. Current version is {version}")
    status = [0,0]
    try:
        async with aiohttp.ClientSession(max_field_size = 65536) as session:
            async with session.get("https://api.github.com/repos/loplxl/ShimmerOS/releases/tags/" + version.__str__()) as resp:
                resp.raise_for_status()
                jsonresp = await resp.json()
                status[0] = jsonresp["updated_at"]
            async with session.get("https://api.github.com/repos/loplxl/ShimmerOS/releases/latest") as resp2:
                resp2.raise_for_status()
                jsonresp2 = await resp2.json()
                status[1] = jsonresp2["updated_at"]
    except aiohttp.client_exceptions.ClientResponseError as e:
        log_func("Client response error, assuming development build")
        return 3
    except aiohttp.client_exceptions.ClientConnectorDNSError as e:
        log_func(f"{type(e).__name__} -> Assuming offline")
        return 2 # 2 indicates offline
    except Exception as e:
        log_func(f"Failed to get version info.\n{e}, {type(e).__name__}")
        return 3 # 3 indicates unknown error
    log_func(f"Current version update time: {status[0]}")
    log_func(f"Latest version update time: {status[1]}")
    current = dt.fromisoformat(status[0].replace("Z", "+00:00"))
    latest  = dt.fromisoformat(status[1].replace("Z", "+00:00"))
    return latest > current

async def update_is_important(log_func):
    try:
        async with aiohttp.ClientSession(max_field_size = 65536) as session:
            async with session.get(criticals_url) as resp:
                resp.raise_for_status()
                criticals = await resp.json(content_type=None)
    except Exception as e:
        log_func(f"Failed to get criticals info.\n{e}")
        return 3 # 3 indicates unknown error
    # break when first matching a safe boundary, save time
    for critical in criticals:
        versions_safe = critical["versions_safe"]
        if version.satisfies(versions_safe):
            break
        versions_affected = critical["versions_affected"]
        if version.satisfies(versions_affected):
            return True
    return False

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

    if not is_linux:
        kwargs["creationflags"] = (
            subprocess.DETACHED_PROCESS
            | subprocess.CREATE_NEW_PROCESS_GROUP
            | subprocess.CREATE_NO_WINDOW
        )
    else:
        kwargs["start_new_session"] = True

    try:
        return subprocess.Popen(args, **kwargs)
    except Exception as e:
        print(f"Failed to launch process {args!r}: {e}", file=sys.stderr, flush=True)
        raise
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
