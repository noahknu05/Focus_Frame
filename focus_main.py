import os
import pywinctl as pwc
import psutil
import time
import threading
import datetime
from app_blocker_f import AppBlocker
from web_blocker_f import WebBlocker
from data_handler_f import DataHandler


class Focus:
    def __init__(self, tsip_programs_path=None, time_spent_on_screen_path=None):
        self.seen_pids = set()
        self.active_titles = {}

        self.start_time = time.time()

        self.whitelist = ["wallpaper32.exe", "python.exe", "ondedrive.exe", "msedgewebview2.exe"]
        self.ignored_paths = [
            r"C:\windows",
            r"\Program Files (x86)\Microsoft\EdgeWebVie",
            self.get_program_files_path("NVIDIA"),
            self.get_program_files_path("MSI"),
            self.get_program_files_path("WindowsApps"),
        ]

        self.blocked_apps = []

        self.time_tracking = {}
        self.current_pid = None
        self.last_check_time = time.time()
        self.time_per_app = {}
        self.last_saved_time = {}

        self.app_blocker = AppBlocker(
            active_titles=self.active_titles,
            whitelist=self.whitelist,
            blocked_apps=self.blocked_apps
        )
        self.app_blocker.triggerd = False

        self.web_blocker = WebBlocker(blocked_sites=[])

        self.data_handler = DataHandler(
            whitelist=self.whitelist,
            tsip_programs_path=tsip_programs_path,
            time_spent_on_screen_path=time_spent_on_screen_path
        )

    def get_program_files_path(self, name):
        normal = os.path.join(r"C:\Program Files", name)
        x86 = os.path.join(r"C:\Program Files (x86)", name)
        if os.path.exists(normal):
            return normal
        elif os.path.exists(x86):
            return x86
        return normal

    def session_time(self):
        return time.time() - self.start_time

    def gather_active_window_info(self):
        while True:
            dead_pids = [pid for pid in list(self.active_titles.keys()) if not psutil.pid_exists(pid)]
            for pid in dead_pids:
                del self.active_titles[pid]

            for win in pwc.getAllWindows():
                try:
                    pid = win.getPID()
                    process = psutil.Process(pid)
                    exe_path = process.exe()
                    stripped_exe = exe_path.strip().lower()
                    if stripped_exe in self.whitelist:
                        continue
                    if win.title and exe_path:
                        if any(stripped_exe.startswith(ignored.strip().lower()) for ignored in self.ignored_paths):
                            continue
                        if pid in self.active_titles:
                            if self.active_titles[pid]["exe"] == "Chrome.exe":
                                self.active_titles[pid] = {
                                    "title": win.title,
                                    "exe": os.path.basename(exe_path),
                                    "exe_path": exe_path,
                                }
                            elif exe_path in self.active_titles[pid].values() and win.title.strip().lower() in exe_path.strip().lower():
                                self.active_titles[pid]["title"] = win.title
                                self.active_titles[pid]["exe"] = os.path.basename(exe_path)
                                self.active_titles[pid]["exe_path"] = exe_path
                            else:
                                continue
                        else:
                            self.active_titles[pid] = {
                                "title": win.title,
                                "exe": os.path.basename(exe_path),
                                "exe_path": exe_path,
                            }
                except Exception:
                    pass
            time.sleep(1)

    def update_time_tracking(self):
        current_time = time.time()
        if self.current_pid and self.current_pid in self.active_titles:
            time_spent = current_time - self.last_check_time
            exe = self.active_titles[self.current_pid]["exe"]

            if exe not in self.time_tracking:
                self.time_tracking[exe] = 0
            self.time_tracking[exe] += time_spent
            self.last_check_time = current_time

    def track_time_used_in_windows(self):
        while True:
            active_window = pwc.getActiveWindow()
            current_time = time.time()
            if active_window:
                pid = active_window.getPID()

                if self.current_pid and self.current_pid != pid:
                    time_spent = current_time - self.last_check_time
                    if self.current_pid in self.active_titles:
                        exe = self.active_titles[self.current_pid]["exe"]

                        if exe not in self.time_tracking:
                            self.time_tracking[exe] = 0
                        self.time_tracking[exe] += time_spent

                    self.last_check_time = current_time
                    self.current_pid = pid

                elif self.current_pid is None:
                    self.current_pid = pid
                    self.last_check_time = current_time

            time.sleep(1)

    def save_time_data_on_demand(self):
        self.update_time_tracking()
        today = datetime.datetime.now().strftime("%Y-%m-%d")

        for exe, total_time in self.time_tracking.items():
            baseline = self.last_saved_time.get(exe, 0)
            time_diff = int(total_time - baseline)

            if time_diff > 0:
                self.data_handler.update_data_frames(program=exe, seconds=time_diff, minutes=0, hours=0, date=today)
                self.last_saved_time[exe] = total_time

    def start_background_tasks(self):
        t1 = threading.Thread(target=self.track_time_used_in_windows, daemon=True)
        t2 = threading.Thread(target=self.gather_active_window_info, daemon=True)
        t1.start()
        t2.start()

    def toggle_game_blocking(self):
        if self.app_blocker.game_state == "Off":
            self.app_blocker.game_state = "On"
        else:
            self.app_blocker.game_state = "Off"

        if self.app_blocker.game_state == "On" or self.app_blocker.app_state == "On":
            if not self.app_blocker.thread.is_alive():
                self.app_blocker.start()
        else:
            self.app_blocker.stop()

    def toggle_app_blocking(self):
        if self.app_blocker.app_state == "Off":
            self.app_blocker.app_state = "On"
        else:
            self.app_blocker.app_state = "Off"

        if self.app_blocker.game_state == "On" or self.app_blocker.app_state == "On":
            if not self.app_blocker.thread.is_alive():
                self.app_blocker.start()
        else:
            self.app_blocker.stop()


if __name__ == "__main__":
    focus = Focus()
    focus.start_background_tasks()
    print("Focus started. Press Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        focus.save_time_data_on_demand()
        focus.web_blocker.unblock_websites()
        print("Exiting...")
