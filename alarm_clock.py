"""
Alarm Clock with GUI + World Clock Counters
--------------------------------------------
Beginner Python project using Tkinter.

Features:
- Set alarms (24-hour format HH:MM:SS)
- Save/load alarms from alarms.json (persists across runs)
- Multiple live "counters" showing current time in different places,
  read from timezones.json (dataset)
- No image/audio files needed: uses widget.bell() for the alarm sound
  (built into every OS, no winsound / mp3 required)

Files needed in same folder:
- alarm_clock.py   (this file)
- timezones.json    (dataset of places + timezones)
- alarms.json       (created automatically if missing)

Run:
    python alarm_clock.py
"""

import json
import os
import threading
import time
from datetime import datetime

try:
    from zoneinfo import ZoneInfo  # Python 3.9+
except ImportError:
    raise SystemExit("Needs Python 3.9+ (for zoneinfo). Upgrade Python and retry.")

import tkinter as tk
from tkinter import ttk, messagebox

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TIMEZONES_FILE = os.path.join(BASE_DIR, "timezones.json")
ALARMS_FILE = os.path.join(BASE_DIR, "alarms.json")


# ---------- Data helpers ----------

def load_timezones():
    with open(TIMEZONES_FILE, "r") as f:
        return json.load(f)


def load_alarms():
    if not os.path.exists(ALARMS_FILE):
        return []
    with open(ALARMS_FILE, "r") as f:
        return json.load(f)


def save_alarms(alarms):
    with open(ALARMS_FILE, "w") as f:
        json.dump(alarms, f, indent=2)


# ---------- Main App ----------

class AlarmClockApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Alarm Clock - World Counters")
        self.root.geometry("650x420")
        self.root.resizable(False, False)

        self.timezones = load_timezones()
        self.alarms = load_alarms()          # list of "HH:MM:SS" strings
        self.triggered_today = set()          # alarms already fired, avoid repeat firing

        self._build_left_panel()
        self._build_right_panel()

        self.running = True
        # background thread ticks every second: updates clocks + checks alarms
        threading.Thread(target=self.tick_loop, daemon=True).start()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    # ---------- UI: left = alarm setter ----------
    def _build_left_panel(self):
        left = ttk.Frame(self.root, padding=15)
        left.place(x=0, y=0, width=280, height=420)

        self._draw_bell_icon(left)

        ttk.Label(left, text="Set Alarm (24h)", font=("Arial", 14, "bold")).pack(pady=(0, 10))

        row = ttk.Frame(left)
        row.pack(pady=5)

        self.hour_var = tk.StringVar(value="07")
        self.min_var = tk.StringVar(value="00")
        self.sec_var = tk.StringVar(value="00")

        ttk.Entry(row, textvariable=self.hour_var, width=4, justify="center").pack(side="left")
        ttk.Label(row, text=":").pack(side="left")
        ttk.Entry(row, textvariable=self.min_var, width=4, justify="center").pack(side="left")
        ttk.Label(row, text=":").pack(side="left")
        ttk.Entry(row, textvariable=self.sec_var, width=4, justify="center").pack(side="left")

        ttk.Button(left, text="Add Alarm", command=self.add_alarm).pack(pady=10, fill="x")

        ttk.Label(left, text="Saved Alarms", font=("Arial", 11, "bold")).pack(pady=(15, 5))
        self.alarm_listbox = tk.Listbox(left, height=10)
        self.alarm_listbox.pack(fill="both", expand=True)
        self._refresh_alarm_list()

        ttk.Button(left, text="Remove Selected", command=self.remove_alarm).pack(pady=8, fill="x")

    def _draw_bell_icon(self, parent):
        # Static alarm-bell graphic, drawn with Canvas shapes.
        # No .png/.jpg file, no PIL, no time value used — pure decoration.
        c = tk.Canvas(parent, width=80, height=80, highlightthickness=0)
        c.pack(pady=(0, 8))
        # bell body
        c.create_arc(15, 15, 65, 65, start=0, extent=180, fill="#f5a623", outline="")
        c.create_rectangle(15, 40, 65, 50, fill="#f5a623", outline="")
        # base
        c.create_rectangle(30, 50, 50, 56, fill="#d98c1f", outline="")
        # clapper
        c.create_oval(35, 56, 45, 66, fill="#d98c1f", outline="")
        # top knob
        c.create_oval(36, 8, 44, 16, fill="#d98c1f", outline="")

    # ---------- UI: right = world clock counters ----------
    def _build_right_panel(self):
        right = ttk.Frame(self.root, padding=15)
        right.place(x=280, y=0, width=370, height=420)

        ttk.Label(right, text="World Clock (by place)", font=("Arial", 14, "bold")).pack(pady=(0, 10))

        self.place_labels = {}
        for entry in self.timezones:
            city = entry["city"]
            frame = ttk.Frame(right)
            frame.pack(fill="x", pady=4)
            ttk.Label(frame, text=city, width=14, font=("Arial", 10)).pack(side="left")
            time_lbl = ttk.Label(frame, text="--:--:--", font=("Consolas", 12, "bold"))
            time_lbl.pack(side="left")
            self.place_labels[city] = time_lbl

    # ---------- Alarm CRUD ----------
    def add_alarm(self):
        h, m, s = self.hour_var.get(), self.min_var.get(), self.sec_var.get()
        try:
            h, m, s = int(h), int(m), int(s)
            assert 0 <= h < 24 and 0 <= m < 60 and 0 <= s < 60
        except (ValueError, AssertionError):
            messagebox.showerror("Invalid time", "Enter valid HH (0-23), MM (0-59), SS (0-59).")
            return

        alarm_str = f"{h:02d}:{m:02d}:{s:02d}"
        if alarm_str in self.alarms:
            messagebox.showinfo("Duplicate", "That alarm already exists.")
            return

        self.alarms.append(alarm_str)
        save_alarms(self.alarms)
        self._refresh_alarm_list()

    def remove_alarm(self):
        sel = self.alarm_listbox.curselection()
        if not sel:
            return
        alarm_str = self.alarm_listbox.get(sel[0])
        self.alarms.remove(alarm_str)
        save_alarms(self.alarms)
        self._refresh_alarm_list()

    def _refresh_alarm_list(self):
        self.alarm_listbox.delete(0, tk.END)
        for a in sorted(self.alarms):
            self.alarm_listbox.insert(tk.END, a)

    # ---------- Background loop: updates clocks, fires alarms ----------
    def tick_loop(self):
        while self.running:
            now_local = datetime.now()
            current_str = now_local.strftime("%H:%M:%S")

            # update world clock counters
            for entry in self.timezones:
                city, tz_name = entry["city"], entry["tz"]
                place_time = datetime.now(ZoneInfo(tz_name)).strftime("%H:%M:%S")
                lbl = self.place_labels.get(city)
                if lbl:
                    self.root.after(0, lbl.config, {"text": place_time})

            # check alarms (local system time)
            if current_str in self.alarms and current_str not in self.triggered_today:
                self.triggered_today.add(current_str)
                self.root.after(0, self.fire_alarm, current_str)

            # reset triggered set at midnight so alarms can repeat next day
            if current_str == "00:00:00":
                self.triggered_today.clear()

            time.sleep(1)

    def fire_alarm(self, alarm_str):
        # beep a few times (built-in, no audio file needed)
        for _ in range(5):
            self.root.bell()
        messagebox.showinfo("Alarm", f"Time to wake up! ({alarm_str})")

    def on_close(self):
        self.running = False
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = AlarmClockApp(root)
    root.mainloop()
