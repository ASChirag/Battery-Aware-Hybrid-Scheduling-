import tkinter as tk
import psutil

# ==========================
# Global State
# ==========================
processes = [
    {"pid": "P1", "bt": 4},
    {"pid": "P2", "bt": 6},
    {"pid": "P3", "bt": 2},
    {"pid": "P4", "bt": 5},
]

execution_log = []
time_elapsed = 0
paused = False
manual_mode = False
manual_selection = "Mode 1"
refresh_rate = 1500

# ==========================
# Scheduling Algorithms
# ==========================
def HRRN(proc_list):
    waiting = {p["pid"]: 0 for p in proc_list}
    remaining = proc_list.copy()
    order = []

    while remaining:
        rr = {p["pid"]: (waiting[p["pid"]] + p["bt"]) / p["bt"] for p in remaining}
        chosen = max(rr, key=rr.get)
        proc = next(p for p in remaining if p["pid"] == chosen)
        order.append(proc)
        remaining.remove(proc)
        for p in remaining:
            waiting[p["pid"]] += proc["bt"]

    return order


def AdaptiveRR(proc_list):
    return proc_list.copy()


def SJF(proc_list):
    return sorted(proc_list, key=lambda x: x["bt"])


# ==========================
# Scheduler Core
# ==========================
def scheduler_tick():
    global time_elapsed

    if paused:
        root.after(refresh_rate, scheduler_tick)
        return

    battery = psutil.sensors_battery()
    cpu = psutil.cpu_percent(interval=None)

    if battery:
        b_percent = battery.percent
        charging = "Charging" if battery.power_plugged else "Discharging"
    else:
        b_percent = "N/A"
        charging = "Unknown"

    if manual_mode:
        mode = manual_selection
    else:
        if isinstance(b_percent, (int, float)):
            if b_percent >= 60:
                mode = "Mode 1"
            elif b_percent >= 20:
                mode = "Mode 2"
            else:
                mode = "Mode 3"
        else:
            mode = "Unknown"

    if mode == "Mode 1":
        algorithm = "HRRN"
        schedule = HRRN(processes)
    elif mode == "Mode 2":
        algorithm = "Adaptive Round Robin"
        schedule = AdaptiveRR(processes)
    else:
        algorithm = "SJF"
        schedule = SJF(processes)

    current = schedule[len(execution_log) % len(schedule)]
    execution_log.append(current["pid"])
    time_elapsed += current["bt"]

    # Update UI
    battery_lbl.config(text=f"Battery: {b_percent}% ({charging})")
    cpu_lbl.config(text=f"CPU Usage: {cpu}%")
    mode_lbl.config(text=f"Current Mode: {mode}")
    algo_lbl.config(text=f"Algorithm: {algorithm}")
    running_lbl.config(text=f"Running Process: {current['pid']}")
    time_lbl.config(text=f"Simulated Time: {time_elapsed} ms")

    queue_lbl.config(text=", ".join(p["pid"] for p in schedule if p["pid"] != current["pid"]))
    log_lbl.config(text=" → ".join(execution_log[-10:]))

    root.after(refresh_rate, scheduler_tick)


# ==========================
# UI Helpers
# ==========================
def show_page(page):
    for p in pages.values():
        p.pack_forget()
    page.pack(fill="both", expand=True)


def toggle_pause():
    global paused
    paused = not paused
    pause_btn.config(text="Resume" if paused else "Pause")


def toggle_manual():
    global manual_mode
    manual_mode = not manual_mode
    manual_btn.config(text="Manual ON" if manual_mode else "Manual OFF")


def set_manual(m):
    global manual_selection
    manual_selection = m


def set_refresh(v):
    global refresh_rate
    refresh_rate = int(v)


# ==========================
# Main Window
# ==========================
root = tk.Tk()
root.title("Battery-Aware CPU Scheduler")
root.geometry("900x520")
root.configure(bg="#1e1e1e")

# Navigation Bar
nav = tk.Frame(root, bg="#2b2b2b", width=180)
nav.pack(side="left", fill="y")

# Content Area
content = tk.Frame(root, bg="#1e1e1e")
content.pack(side="right", fill="both", expand=True)

pages = {}

# ==========================
# Page 1: Overview
# ==========================
pages["overview"] = tk.Frame(content, bg="#1e1e1e")
tk.Label(pages["overview"], text="System Overview", font=("Arial", 16, "bold"), fg="white", bg="#1e1e1e").pack(pady=10)

battery_lbl = tk.Label(pages["overview"], fg="#00ff99", bg="#1e1e1e", font=("Arial", 12))
battery_lbl.pack()
cpu_lbl = tk.Label(pages["overview"], fg="#00ccff", bg="#1e1e1e", font=("Arial", 12))
cpu_lbl.pack()
mode_lbl = tk.Label(pages["overview"], fg="white", bg="#1e1e1e", font=("Arial", 12))
mode_lbl.pack()
algo_lbl = tk.Label(pages["overview"], fg="white", bg="#1e1e1e", font=("Arial", 12))
algo_lbl.pack()
time_lbl = tk.Label(pages["overview"], fg="white", bg="#1e1e1e", font=("Arial", 12))
time_lbl.pack()

# ==========================
# Page 2: Scheduler View
# ==========================
pages["scheduler"] = tk.Frame(content, bg="#1e1e1e")
tk.Label(pages["scheduler"], text="Scheduler View", font=("Arial", 16, "bold"), fg="white", bg="#1e1e1e").pack(pady=10)

running_lbl = tk.Label(pages["scheduler"], fg="#ffaa00", bg="#1e1e1e", font=("Arial", 14, "bold"))
running_lbl.pack(pady=10)

tk.Label(pages["scheduler"], text="Ready Queue:", fg="white", bg="#1e1e1e").pack()
queue_lbl = tk.Label(pages["scheduler"], fg="#cccccc", bg="#1e1e1e")
queue_lbl.pack()

tk.Label(pages["scheduler"], text="Execution Log:", fg="white", bg="#1e1e1e").pack(pady=5)
log_lbl = tk.Label(pages["scheduler"], fg="#cccccc", bg="#1e1e1e", wraplength=600)
log_lbl.pack()

# ==========================
# Page 3: Control Panel
# ==========================
pages["control"] = tk.Frame(content, bg="#1e1e1e")
tk.Label(pages["control"], text="Control Panel", font=("Arial", 16, "bold"), fg="white", bg="#1e1e1e").pack(pady=10)

pause_btn = tk.Button(pages["control"], text="Pause", command=toggle_pause)
pause_btn.pack(pady=5)

manual_btn = tk.Button(pages["control"], text="Manual OFF", command=toggle_manual)
manual_btn.pack(pady=5)

tk.Button(pages["control"], text="Mode 1", command=lambda: set_manual("Mode 1")).pack()
tk.Button(pages["control"], text="Mode 2", command=lambda: set_manual("Mode 2")).pack()
tk.Button(pages["control"], text="Mode 3", command=lambda: set_manual("Mode 3")).pack()

tk.Label(pages["control"], text="Refresh Rate (ms)", fg="white", bg="#1e1e1e").pack(pady=5)
tk.Scale(pages["control"], from_=500, to=3000, orient="horizontal", command=set_refresh).pack()

# ==========================
# Page 4: About
# ==========================
pages["about"] = tk.Frame(content, bg="#1e1e1e")
tk.Label(pages["about"], text="About Project", font=("Arial", 16, "bold"), fg="white", bg="#1e1e1e").pack(pady=10)

tk.Label(
    pages["about"],
    text=(
        "Battery-Aware Hybrid CPU Scheduling Simulator\n\n"
        "• Uses real-time battery & CPU data\n"
        "• Demonstrates adaptive scheduling decisions\n"
        "• Algorithms: HRRN, Adaptive RR, SJF\n"
        "• This is a simulation (not kernel modification)"
    ),
    fg="#cccccc",
    bg="#1e1e1e",
    justify="left"
).pack(pady=10)

# ==========================
# Navigation Buttons
# ==========================
tk.Button(nav, text="Overview", width=20, command=lambda: show_page(pages["overview"])).pack(pady=5)
tk.Button(nav, text="Scheduler", width=20, command=lambda: show_page(pages["scheduler"])).pack(pady=5)
tk.Button(nav, text="Control Panel", width=20, command=lambda: show_page(pages["control"])).pack(pady=5)
tk.Button(nav, text="About", width=20, command=lambda: show_page(pages["about"])).pack(pady=5)

show_page(pages["overview"])
scheduler_tick()
root.mainloop()
