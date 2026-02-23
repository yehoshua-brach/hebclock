#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from astral import LocationInfo
from astral.sun import sun
from convertdate import hebrew
from screeninfo import get_monitors
import sys

# ============================================================
# Standort Jerusalem
# ============================================================
jerusalem = LocationInfo("Jerusalem", "Israel", "Asia/Jerusalem", 31.7683, 35.2137)
tz = ZoneInfo("Asia/Jerusalem")

# ============================================================
# Farben
# ============================================================
BG_COLOR = "#001F3F"
FG_COLOR = "white"
INVERT_BG = "white"
INVERT_FG = "#001F3F"

# ============================================================
# Jahres-Timeline Fix: keine Flackern
# ============================================================
last_drawn_year = None

# ============================================================
# Monitor-Auswahl
# ============================================================
SELECTED_MONITOR = "monitor1"
if len(sys.argv) > 1:
    arg = sys.argv[1].lower()
    if arg in ("monitor1", "monitor2", "both"):
        SELECTED_MONITOR = arg

monitors = get_monitors()
if len(monitors) == 1:
    monitor1 = monitor2 = monitors[0]
else:
    monitor1 = monitors[0]
    monitor2 = monitors[1]

# ============================================================
# Fenster
# ============================================================
root = tk.Tk()
root.attributes("-fullscreen", False)
root.attributes("-topmost", False)
root.lower()
root.title("Hebrew Desktop Clock")
root.configure(bg=BG_COLOR)

if SELECTED_MONITOR == "monitor1":
    WIDTH, HEIGHT = monitor1.width, monitor1.height
    x_pos, y_pos = monitor1.x, monitor1.y
elif SELECTED_MONITOR == "monitor2":
    WIDTH, HEIGHT = monitor2.width, monitor2.height
    x_pos, y_pos = monitor2.x, monitor2.y
elif SELECTED_MONITOR == "both":
    WIDTH = monitor1.width + monitor2.width
    HEIGHT = max(monitor1.height, monitor2.height)
    x_pos, y_pos = monitor1.x, monitor1.y
else:
    WIDTH = monitor1.width
    HEIGHT = monitor1.height
    x_pos, y_pos = monitor1.x, monitor1.y

root.geometry(f"{WIDTH}x{HEIGHT}+{x_pos}+{y_pos}")

canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg=BG_COLOR, highlightthickness=0)
canvas.pack(fill="both", expand=False)
root.update_idletasks()

# ============================================================
# Layout Höhen
# ============================================================
title_y = 50
line_spacing = 70
padding_top = title_y + line_spacing
padding_mid = padding_top + line_spacing
padding_bottom = padding_mid + line_spacing

month_line_y = padding_bottom
year_timeline_y = month_line_y + 100
TIMELINE_OFFSET = year_timeline_y + 120
timeline_y = TIMELINE_OFFSET + 40
time_text_y = timeline_y - 50

icon_y_normal = TIMELINE_OFFSET + 100
icon_y_stars  = icon_y_normal + 40
icon_time_gap = 50

# ============================================================
# Hebräisches Datum
# ============================================================
HEBREW_WEEKDAYS = ["Yom Rishon", "Yom Sheni", "Yom Shlishi", "Yom Revi'i",
                   "Yom Chamishi", "Yom Shishi", "Shabbat Kodesh"]

weekday_labels = []
day_labels = []
month_labels = []

canvas.create_text(canvas.winfo_width()/2, title_y, text="Hayom", fill="white",
                   font=("Segoe UI", 26, "bold"))

def create_row(labels, y_pos, storage):
    canvas.update_idletasks()
    w = canvas.winfo_width()
    n = len(labels)
    span = w / n
    for i, text in enumerate(labels):
        x = span * i + span / 2
        rect = canvas.create_rectangle(x - span/2, y_pos - 25, x + span/2, y_pos + 25,
                                       fill=BG_COLOR, outline="white")
        lbl = canvas.create_text(x, y_pos, text=text, fill=FG_COLOR,
                                 font=("Segoe UI", 20, "bold"))
        storage.append((rect, lbl))

create_row(HEBREW_WEEKDAYS, padding_top, weekday_labels)
create_row(list(range(1, 31)), padding_mid, day_labels)

# Monatslinie
def create_month_row(y_pos):
    canvas.update_idletasks()
    w = canvas.winfo_width()
    months = 13
    month_labels.clear()
    for i in range(months):
        x0 = int(i * w / months)
        x1 = int((i + 1) * w / months)
        if i == months - 1:
            x1 = w  # letzter Monat bis ganz rechts
        x = (x0 + x1) // 2
        rect = canvas.create_rectangle(x0, y_pos - 25, x1, y_pos + 25,
                                       fill=BG_COLOR, outline="white")
        lbl = canvas.create_text(x, y_pos, text="", fill=FG_COLOR,
                                 font=("Segoe UI", 20, "bold"))
        month_labels.append((rect, lbl))

create_month_row(month_line_y)

# ============================================================
# Jahres-Timeline
# ============================================================
YEAR_START = 0
YEAR_END = 6000
YEAR_STEP = 500
year_label_y = year_timeline_y + 40
current_year_label_y = year_timeline_y - 40

def draw_year_timeline(current_year):
    canvas.update_idletasks()
    w = canvas.winfo_width()
    y = year_timeline_y
    canvas.delete("year_timeline")
    canvas.create_line(0, y, w, y, fill="white", width=3, tags="year_timeline")
    num_steps = (YEAR_END - YEAR_START) // YEAR_STEP
    span = w / num_steps
    for i in range(num_steps):
        year = YEAR_START + i * YEAR_STEP
        if year >= YEAR_END:
            break
        x = int(i * span)
        canvas.create_line(x, y-10, x, y+10, fill="gray", width=2, tags="year_timeline")
        canvas.create_text(x, year_label_y, text=str(year), fill="white",
                           font=("Segoe UI", 16), tags="year_timeline")
    if YEAR_START <= current_year < YEAR_END:
        pos = (current_year - YEAR_START) / (YEAR_END - YEAR_START)
        x_pos = int(pos * w)
        canvas.create_line(x_pos, y-15, x_pos, y+15, fill="white", width=3, tags="year_timeline")
        canvas.create_text(x_pos, current_year_label_y, text=str(current_year), fill="white",
                           font=("Segoe UI", 24, "bold"), tags="year_timeline")

# ============================================================
# Hebräisches Datum Funktionen
# ============================================================
def get_hebrew_date(test_date=None):
    now = test_date or datetime.now(tz)
    today = now.date()
    s = sun(jerusalem.observer, date=today, tzinfo=tz)
    hebrew_day_start = s['sunset'] + timedelta(minutes=25)
    dt = today + timedelta(days=1) if now >= hebrew_day_start else today
    if test_date:
        dt = test_date.date()
    h_year, h_month, h_day = hebrew.from_gregorian(dt.year, dt.month, dt.day)
    month_index = (h_month - 1 + 6) % 12
    weekday_index = (dt.weekday() + 1) % 7
    return h_year, month_index, h_day, weekday_index, None

def get_hebrew_months_for_year(h_year):
    months = ["Tishrei", "Cheshvan", "Kislev", "Tevet", "Shvat"]
    if hebrew.leap(h_year):
        months += ["Adar I", "Adar II"]
    else:
        months += ["Adar"]
    months += ["Nissan", "Iyar", "Sivan", "Tamuz", "Av", "Elul"]
    return months

# ============================================================
# Zmanim Funktionen
# ============================================================
ALOT_OFFSET = -1
SA_OFFSET = -1
SU_OFFSET = 5
STARS_OFFSET = 5
zmanim = {}
icons = {}
times = {}

def create_zmanim_labels():
    global icons, times
    icons = {
        'alot': canvas.create_text(0, icon_y_normal, text="🌅", font=("Segoe UI", 20)),
        'sa': canvas.create_text(0, icon_y_normal, text="☀️", font=("Segoe UI", 20)),
        'chatzot': canvas.create_text(0, icon_y_normal, text="🕛", font=("Segoe UI", 20)),
        'su': canvas.create_text(0, icon_y_normal, text="🌙", font=("Segoe UI", 20)),
        'stars': canvas.create_text(0, icon_y_stars, text="✨", font=("Segoe UI", 20))
    }
    times = {
        'alot': canvas.create_text(0, icon_y_normal, fill="white", font=("Segoe UI", 18)),
        'sa': canvas.create_text(0, icon_y_normal, fill="white", font=("Segoe UI", 18)),
        'chatzot': canvas.create_text(0, icon_y_normal, fill="white", font=("Segoe UI", 18)),
        'su': canvas.create_text(0, icon_y_normal, fill="white", font=("Segoe UI", 18)),
        'stars': canvas.create_text(0, icon_y_stars, fill="white", font=("Segoe UI", 18))
    }

def calculate_zmanim_for_day(date):
    s = sun(jerusalem.observer, date=date, tzinfo=tz)
    alot_dt   = s['sunrise'] - timedelta(minutes=90) + timedelta(minutes=ALOT_OFFSET)
    sa_dt     = s['sunrise'] + timedelta(minutes=SA_OFFSET)
    chatzot_dt= s['noon']
    su_dt     = s['sunset'] + timedelta(minutes=SU_OFFSET)
    stars_dt  = s['sunset'] + timedelta(minutes=25) + timedelta(minutes=STARS_OFFSET)
    zmanim.update({
        'alot_dt': alot_dt, 'alot_sec': alot_dt.hour*3600 + alot_dt.minute*60,
        'sa_dt': sa_dt, 'sa_sec': sa_dt.hour*3600 + sa_dt.minute*60,
        'chatzot_dt': chatzot_dt, 'chatzot_sec': chatzot_dt.hour*3600 + chatzot_dt.minute*60,
        'su_dt': su_dt, 'su_sec': su_dt.hour*3600 + su_dt.minute*60,
        'stars_dt': stars_dt, 'stars_sec': stars_dt.hour*3600 + stars_dt.minute*60
    })

def update_zmanim_positions():
    if not zmanim:
        return
    canvas.update_idletasks()
    w = canvas.winfo_width()
    def x_coord(sec): return int(sec / 86400 * w)
    for key in icons:
        x_icon = x_coord(zmanim[f'{key}_sec'])
        if key == 'stars':
            canvas.coords(icons[key], x_icon, icon_y_stars)
            canvas.coords(times[key], x_icon + icon_time_gap, icon_y_stars)
            canvas.itemconfig(times[key], text=zmanim[f'{key}_dt'].strftime('%-H:%M'))
        else:
            canvas.coords(icons[key], x_icon, icon_y_normal)
            canvas.coords(times[key], x_icon + icon_time_gap, icon_y_normal)
            canvas.itemconfig(times[key], text=zmanim[f'{key}_dt'].strftime('%-H:%M'))

# ============================================================
# Tageszeitlinie
# ============================================================
time_text = canvas.create_text(0, time_text_y, fill="yellow", font=("Segoe UI", 28, "bold"))

def draw_timeline():
    canvas.update_idletasks()
    w = canvas.winfo_width()
    y = timeline_y
    canvas.delete("timeline")
    canvas.create_line(0, y, w, y, fill="white", width=2, tags="timeline")
    for hour in range(24):
        x = hour / 24 * w
        canvas.create_line(x, y-10, x, y+10, fill="gray", tags="timeline")
        canvas.create_text(x, y+25, text=f"{hour}", fill="white", font=("Segoe UI", 18), tags="timeline")

def update_time_line():
    canvas.update_idletasks()
    now = datetime.now(tz)
    seconds_today = now.hour*3600 + now.minute*60 + now.second
    w = canvas.winfo_width()
    x = seconds_today / 86400 * w
    canvas.delete("time_line")
    canvas.create_line(x, timeline_y-15, x, timeline_y+15, fill="yellow", width=3, tags="time_line")
    canvas.coords(time_text, x, time_text_y)
    canvas.itemconfig(time_text, text=now.strftime("%-H:%M:%S"))
    root.after(1000, update_time_line)

# ============================================================
# Drag & Rechtsklick
# ============================================================
offset_x = offset_y = 0
def start_move(event):
    global offset_x, offset_y
    offset_x, offset_y = event.x, event.y
def do_move(event):
    x = root.winfo_pointerx() - offset_x
    y = root.winfo_pointery() - offset_y
    root.geometry(f"+{x}+{y}")
canvas.bind("<Button-1>", start_move)
canvas.bind("<B1-Motion>", do_move)

menu = tk.Menu(root, tearoff=0)
menu.add_command(label="Schließen", command=root.destroy)
menu.add_separator()
menu.add_command(label="Transparenz erhöhen",
                 command=lambda: root.attributes("-alpha", min(root.attributes("-alpha")+0.05,1.0)))
menu.add_command(label="Transparenz verringern",
                 command=lambda: root.attributes("-alpha", max(root.attributes("-alpha")-0.05,0.1)))
def show_menu(event):
    menu.tk_popup(event.x_root, event.y_root)
canvas.bind("<Button-3>", show_menu)

# ============================================================
# Update Dateline & Zmanim
# ============================================================
def update_dateline(test_date=None):
    h_year, month_idx, day_idx, weekday_idx, _ = get_hebrew_date(test_date)
    global last_drawn_year
    if h_year != last_drawn_year:
        draw_year_timeline(h_year)
        last_drawn_year = h_year

    # Wochentag markieren
    for rect, lbl in weekday_labels:
        canvas.itemconfig(rect, fill=BG_COLOR)
        canvas.itemconfig(lbl, fill=FG_COLOR)
    canvas.itemconfig(weekday_labels[weekday_idx][0], fill=INVERT_BG)
    canvas.itemconfig(weekday_labels[weekday_idx][1], fill=INVERT_FG)

    # Tag markieren
    for i, (rect, lbl) in enumerate(day_labels):
        if i == day_idx - 1:
            canvas.itemconfig(rect, fill=INVERT_BG)
            canvas.itemconfig(lbl, fill=INVERT_FG)
        else:
            canvas.itemconfig(rect, fill=BG_COLOR)
            canvas.itemconfig(lbl, fill=FG_COLOR)

    # Monat dynamisch
    months = get_hebrew_months_for_year(h_year)
    w = canvas.winfo_width()
    num_months = len(months)
    for i, (rect, lbl) in enumerate(month_labels):
        if i < num_months:
            x0 = int(i * w / num_months)
            x1 = int((i + 1) * w / num_months)
            if i == num_months - 1:
                x1 = w
            x = (x0 + x1) // 2
            canvas.coords(rect, x0, month_line_y - 25, x1, month_line_y + 25)
            canvas.coords(lbl, x, month_line_y)
            canvas.itemconfig(lbl, text=months[i])
            canvas.itemconfig(rect, state="normal")
            canvas.itemconfig(lbl, state="normal")
            if i == month_idx:
                canvas.itemconfig(rect, fill=INVERT_BG)
                canvas.itemconfig(lbl, fill=INVERT_FG)
            else:
                canvas.itemconfig(rect, fill=BG_COLOR)
                canvas.itemconfig(lbl, fill=FG_COLOR)
        else:
            canvas.itemconfig(rect, state="hidden")
            canvas.itemconfig(lbl, state="hidden")

    # Zmanim basierend auf hebräischem Tag
    now = test_date or datetime.now(tz)
    s = sun(jerusalem.observer, date=now.date(), tzinfo=tz)
    hebrew_day_start = s['sunset'] + timedelta(minutes=25)
    zman_date = now.date() + timedelta(days=1) if now >= hebrew_day_start else now.date()

    calculate_zmanim_for_day(zman_date)
    update_zmanim_positions()

    root.after(60000, update_dateline)

# ============================================================
# Start
# ============================================================
TEST_MODE = False
TEST_DATE = datetime(2027, 3, 15, 12, 0, tzinfo=tz)

draw_timeline()
create_zmanim_labels()
update_dateline(TEST_DATE if TEST_MODE else None)
update_time_line()
root.mainloop()
