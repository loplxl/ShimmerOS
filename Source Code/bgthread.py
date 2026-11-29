import asyncio
import utils
import threading


def start_bgthread(self):
    threading.Thread(target = lambda self=self: asyncio.run(thread_func(self))).start()

async def thread_func(self):
    update_available = await utils.check_update_available(self, print)
    if update_available == 3:
        self.sb.updateButton.configure(text="Dev build?")
        return
    if update_available == 2:
        self.sb.updateButton.configure(text="Offline mode")
        self.offline_mode = True
        return
    if not update_available:
        self.sb.updateButton.configure(text="Up to date!")
    else:
        critical_update = await utils.update_is_important(print)
        print(f"critical_update: {critical_update}")
        if critical_update == 3:
            print("Failed to get criticals info, please check console output")
            return
        if critical_update:
            self.sb.updateButton.configure(
                fg_color="#DC2626",
                hover_color="#991B1B",
                text="Critical update!"
            )
        else:
            self.sb.updateButton.configure(
                fg_color="#00AA00",
                hover_color="#006600",
                text="Update available!"
            )
