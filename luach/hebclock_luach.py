#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# B"H

import tkinter as tk
from tkinter import simpledialog
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from convertdate import hebrew
from astral import LocationInfo
from astral.sun import sun
import json
import os
import webbrowser
import subprocess
import re

# ===============================
# JSON-Datei laden (Notizen)
# ===============================
# Absolut relativ zum Skript
script_dir = os.path.dirname(os.path.abspath(__file__))
data_file = os.path.join(script_dir, 'saved_days.json')

# Datei laden
with open(os.path.normpath(data_file), 'r', encoding='utf-8') as f:
    notes = json.load(f)

# Test: Inhalte ausgeben
# print(notes)

# ===============================
# Zeitzone & Jerusalem
# ===============================
tz = ZoneInfo("Asia/Jerusalem")
jerusalem = LocationInfo("Jerusalem", "Israel", tz.key, 31.7683, 35.2137)

# ===============================
# Farben & Darstellung
# ===============================
YOM_TOV_COLOR = "#FFD700"
CHANUKKA_COLOR = "#99FFCC"
CHOL_HAMOED_COLOR = "#FFFF99"
FAST_DAY_COLOR = "#FF9999"
DAY_HIGHLIGHT = "#00FF00"
BG_MAIN = "#001F3F"
BG_SHABBAT = "#0A3A66"
GRID_COLOR = "#888888"
CELL_HEIGHT = 30
MONTH_WIDTH = 120
TOTAL_DAY_COLS = 36

# Textfeld Hintergrund
TEXT_BG = "#0F172A"
TEXT_FG = "white"

# Linkfarben
COLOR_WEB = "cyan"
COLOR_FILE = "#99FF66"
COLOR_MAIL = "yellow"
HOVER_COLOR = "#FFAA00"

# ===============================
# Testmodus
# ===============================
TEST_MODE = False
TEST_DATE = (2027, 2, 3)

# ===============================
# Feiertage / spezielle Tage Eretz Israel
# ===============================
YOM_TOV_DAYS = {"1 Tishrei","2 Tishrei","10 Tishrei","15 Tishrei","22 Tishrei",
                "15 Nissan","21 Nissan","6 Sivan"}

CHANUKKA_DAYS = {"25 Kislev","26 Kislev","27 Kislev","28 Kislev","29 Kislev",
                 "30 Kislev","1 Tevet","2 Tevet","14 Adar","15 Adar",
                 "14 Adar II","15 Adar II"}

CHOL_HAMOED_DAYS = {"16 Tishrei","17 Tishrei","18 Tishrei","19 Tishrei","20 Tishrei","21 Tishrei",
                    "16 Nissan","17 Nissan","18 Nissan","19 Nissan","20 Nissan"}

FAST_DAYS = {"3 Tishrei","10 Tevet","13 Adar","13 Adar II","17 Tammuz","9 Av"}

# ===============================
# Hebräisches Schaltjahr prüfen
# ===============================
def is_hebrew_leap(h_year):
    return hebrew.leap(h_year)

# ===============================
# Monatsliste
# ===============================
def get_months_order(h_year):
    if is_hebrew_leap(h_year):
        return ["Tishrei","Cheshvan","Kislev","Tevet","Shvat","Adar I","Adar II",
                "Nissan","Iyar","Sivan","Tammuz","Av","Elul"]
    else:
        return ["Tishrei","Cheshvan","Kislev","Tevet","Shvat","Adar",
                "Nissan","Iyar","Sivan","Tammuz","Av","Elul"]

DAYS_IN_MONTH = {
    "Tishrei":30,"Cheshvan":29,"Kislev":30,"Tevet":29,"Shvat":30,
    "Adar":29,"Nissan":30,"Iyar":29,"Sivan":30,"Tammuz":29,"Av":30,"Elul":29,
    "Adar I":30,"Adar II":29
}

HEBREW_TO_NAME = {7:"Tishrei",8:"Cheshvan",9:"Kislev",10:"Tevet",
                  11:"Shvat",12:"Adar",1:"Nissan",2:"Iyar",
                  3:"Sivan",4:"Tammuz",5:"Av",6:"Elul"}

HEBREW_TO_NAME_LEAP = {7:"Tishrei",8:"Cheshvan",9:"Kislev",10:"Tevet",
                       11:"Shvat",12:"Adar I",13:"Adar II",1:"Nissan",2:"Iyar",
                       3:"Sivan",4:"Tammuz",5:"Av",6:"Elul"}

# ===============================
# Heutiges hebräisches Datum
# ===============================
def get_hebrew_today():
    if TEST_MODE:
        g_year, g_month, g_day = TEST_DATE
        now = datetime(g_year, g_month, g_day, tzinfo=tz)
    else:
        now = datetime.now(tz)
        today = now.date()
        s = sun(jerusalem.observer, date=today, tzinfo=tz)
        hebrew_day_start = s['sunset'] + timedelta(minutes=25)
        if now >= hebrew_day_start:
            now += timedelta(days=1)
        g_year, g_month, g_day = now.year, now.month, now.day
    return hebrew.from_gregorian(g_year, g_month, g_day)

# ===============================
# Wochentag (hebräisch)
# ===============================
def hebrew_weekday(h_year, h_month, h_day):
    g = hebrew.to_gregorian(h_year, h_month, h_day)
    py_wd = datetime(*g).weekday()
    return (py_wd + 1) % 7

# ===============================
# Gespeicherte Inhalte & offene Popups
# ===============================
saved_days = {}
open_popups = {}
SAVE_FILE = "saved_days.json"

if os.path.exists(SAVE_FILE):
    with open(SAVE_FILE, "r", encoding="utf-8") as f:
        saved_days = json.load(f)

# ===============================
# Popup-Fenster für Tag mit Linkfunktionen
# ===============================
def open_day_popup(canvas, key):
    if key in open_popups:
        open_popups[key].lift()
        return

    popup = tk.Toplevel()
    popup.title(f"Notizen für {key}")
    popup.geometry("600x400")
    open_popups[key] = popup

    main_frame = tk.Frame(popup)
    main_frame.pack(fill=tk.BOTH, expand=True)

    title_label = tk.Label(main_frame, text=f"Notizen für {key}",
                           font=("DejaVu Sans", 18, "bold"),
                           fg="white", bg="#001F3F")
    title_label.pack(fill=tk.X, pady=(5,10))

    text = tk.Text(main_frame, wrap=tk.WORD, font=("DejaVu Sans", 16),
                   bg=TEXT_BG, fg=TEXT_FG, insertbackground=TEXT_FG)
    text.pack(fill=tk.BOTH, expand=True, padx=5, pady=(0,50))

    if key in saved_days:
        text.insert("1.0", saved_days[key])

    # -----------------------------
    # Basis-Link-Funktionalität + Hover Cursor
    # -----------------------------
    def open_link(event):
        index = text.index("@%s,%s" % (event.x, event.y))
        for tag in text.tag_names(index):
            if tag.startswith("link-"):
                link = tag.replace("link-", "")
                if link.startswith("http://") or link.startswith("https://"):
                    webbrowser.open(link)
                elif link.startswith("mailto:"):
                    try:
                        subprocess.Popen(["thunderbird", "-compose", f"to={link[7:]}"])
                    except Exception as e:
                        print("Fehler beim Öffnen von Thunderbird:", e)
                elif link.startswith("/"):
                    try:
                        subprocess.Popen(["xdg-open", link])
                    except Exception as e:
                        print("Fehler beim Öffnen:", e)

    text.tag_bind("link", "<Button-1>", open_link)

    # -----------------------------
    # Erkennen & Taggen von Links
    # -----------------------------
    def detect_links():
        content = text.get("1.0", tk.END)
        for match in re.finditer(r"(https?://[^\s]+)", content):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            tag = f"link-{match.group(0)}"
            text.tag_add("link", start, end)
            text.tag_add(tag, start, end)
            text.tag_config(tag, foreground=COLOR_WEB, underline=1)
            set_hover(tag)

        for match in re.finditer(r"mailto:[^\s]+", content):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            tag = f"link-{match.group(0)}"
            text.tag_add("link", start, end)
            text.tag_add(tag, start, end)
            text.tag_config(tag, foreground=COLOR_MAIL, underline=1)
            set_hover(tag)

        for match in re.finditer(r"(/home/[^\s]+)", content):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            tag = f"link-{match.group(0)}"
            text.tag_add("link", start, end)
            text.tag_add(tag, start, end)
            text.tag_config(tag, foreground=COLOR_FILE, underline=1)
            set_hover(tag)

    # -----------------------------
    # Hover-Funktion
    # -----------------------------
    def set_hover(tag_name):
        def on_enter(event):
            text.config(cursor="hand2")
            text.tag_config(tag_name, foreground=HOVER_COLOR)
        def on_leave(event):
            text.config(cursor="xterm")
            if tag_name.startswith("link-http") or tag_name.startswith("link-https"):
                text.tag_config(tag_name, foreground=COLOR_WEB)
            elif tag_name.startswith("link-mailto"):
                text.tag_config(tag_name, foreground=COLOR_MAIL)
            else:
                text.tag_config(tag_name, foreground=COLOR_FILE)
        text.tag_bind(tag_name, "<Enter>", on_enter)
        text.tag_bind(tag_name, "<Leave>", on_leave)

    detect_links()

    # -----------------------------
    # Buttons
    # -----------------------------
    btn_frame = tk.Frame(main_frame)
    btn_frame.place(relx=0.5, rely=1.0, anchor="s")

    save_btn = tk.Button(btn_frame, text="Speichern", width=12, font=("DejaVu Sans", 14))
    del_btn = tk.Button(btn_frame, text="Löschen", width=12, font=("DejaVu Sans", 14))
    save_btn.pack(side=tk.LEFT, padx=10)
    del_btn.pack(side=tk.LEFT, padx=10)

    def save_content():
        saved_days[key] = text.get("1.0", tk.END).strip()
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(saved_days, f, ensure_ascii=False, indent=2)
        popup.destroy()
        open_popups.pop(key, None)
        draw_table(canvas)

    def delete_content():
        if key in saved_days:
            del saved_days[key]
            with open(SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump(saved_days, f, ensure_ascii=False, indent=2)
        popup.destroy()
        open_popups.pop(key, None)
        draw_table(canvas)

    save_btn.config(command=save_content)
    del_btn.config(command=delete_content)

    # Rechtsklick-Menü
    menu = tk.Menu(text, tearoff=0)
    menu.add_command(label="Kopieren", command=lambda: text.event_generate("<<Copy>>"))
    menu.add_command(label="Einfügen", command=lambda: text.event_generate("<<Paste>>"))
    def show_menu(event):
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()
    text.bind("<Button-3>", show_menu)

    def on_close():
        open_popups.pop(key, None)
        popup.destroy()
    popup.protocol("WM_DELETE_WINDOW", on_close)

# ===============================
# Tabelle zeichnen
# ===============================
def draw_table(canvas):
    canvas.delete("all")
    h_year, h_month, h_day = get_hebrew_today()
    months_order = get_months_order(h_year)
    total_rows = len(months_order)
    month_name_map = HEBREW_TO_NAME_LEAP if is_hebrew_leap(h_year) else HEBREW_TO_NAME
    today_month = month_name_map.get(h_month, "")

    sw = canvas.winfo_width()
    sh = canvas.winfo_height()
    CELL_WIDTH = (sw - MONTH_WIDTH) / TOTAL_DAY_COLS
    HEADER_HEIGHT = CELL_HEIGHT
    table_width = MONTH_WIDTH + CELL_WIDTH * (TOTAL_DAY_COLS + 1)
    table_height = HEADER_HEIGHT + total_rows * CELL_HEIGHT
    x_offset = max((sw - table_width) // 2, 0)
    y_offset = max((sh - table_height) // 2, 0)

    # Kopfzeile Jahr
    y_header = y_offset
    canvas.create_rectangle(x_offset, y_header, x_offset + MONTH_WIDTH, y_header + HEADER_HEIGHT,
                            fill="white", outline=GRID_COLOR)
    canvas.create_text(x_offset + MONTH_WIDTH/2, y_header + HEADER_HEIGHT/2,
                       text=str(h_year), fill=BG_MAIN, font=("Arial", 12, "bold"))

    # Wochentage
    for c in range(1, TOTAL_DAY_COLS):
        x = x_offset + MONTH_WIDTH + (c - 1) * CELL_WIDTH
        bg = BG_MAIN
        fg = "white"
        if (c % 7 == 0) or (c == TOTAL_DAY_COLS - 1):
            bg = BG_SHABBAT
        canvas.create_rectangle(x, y_header, x + CELL_WIDTH, y_header + HEADER_HEIGHT,
                                fill=bg, outline=GRID_COLOR)
        weekday_number = (c - 1) % 7 + 1
        canvas.create_text(x + CELL_WIDTH/2, y_header + HEADER_HEIGHT/2,
                           text=str(weekday_number), fill=fg, font=("Arial", 12, "bold"))

    # Vertikale Shabbat-Spalte
    x35 = x_offset + MONTH_WIDTH + (TOTAL_DAY_COLS - 2) * CELL_WIDTH
    y_top = y_offset + HEADER_HEIGHT
    y_bottom = y_offset + HEADER_HEIGHT + len(months_order) * CELL_HEIGHT
    canvas.create_rectangle(x35, y_top, x35 + CELL_WIDTH, y_bottom, fill=BG_SHABBAT, outline=GRID_COLOR)

    for r, month in enumerate(months_order):
        y = y_offset + HEADER_HEIGHT + r * CELL_HEIGHT
        month_index = [k for k, v in month_name_map.items() if v == month][0]
        days = DAYS_IN_MONTH[month]
        month_bg = BG_MAIN
        month_fg = "white"
        if month == today_month:
            month_bg, month_fg = month_fg, month_bg
        canvas.create_rectangle(x_offset, y, x_offset + MONTH_WIDTH, y + CELL_HEIGHT,
                                fill=month_bg, outline=GRID_COLOR)
        canvas.create_text(x_offset + 5, y + CELL_HEIGHT/2, text=month,
                           fill=month_fg, font=("Arial", 12, "bold"), anchor="w")

        first_wd = hebrew_weekday(h_year, month_index, 1)
        day = 1
        col_index = first_wd
        while day <= days:
            x = x_offset + MONTH_WIDTH + col_index * CELL_WIDTH
            key = f"{day} {month}"

            # Farbe bestimmen
            if key in saved_days:
                bg, fg = DAY_HIGHLIGHT, "black"
            elif key in YOM_TOV_DAYS:
                bg, fg = YOM_TOV_COLOR, "black"
            elif key in CHANUKKA_DAYS:
                bg, fg = CHANUKKA_COLOR, "black"
            elif key in CHOL_HAMOED_DAYS:
                bg, fg = CHOL_HAMOED_COLOR, "black"
            elif key in FAST_DAYS:
                bg, fg = FAST_DAY_COLOR, "black"
            elif col_index + 1 == TOTAL_DAY_COLS - 1 or (col_index + 1) % 7 == 0:
                bg, fg = BG_SHABBAT, "white"
            else:
                bg, fg = BG_MAIN, "white"

            # Aktueller Tag invertieren
            if month == today_month and day == h_day:
                fg, bg = bg, fg
                fg = "red"
                font_style = ("Arial", 15, "bold")
            else:
                font_style = ("Arial", 11)

            rect = canvas.create_rectangle(x, y, x + CELL_WIDTH, y + CELL_HEIGHT,
                                           fill=bg, outline=GRID_COLOR)
            text_id = canvas.create_text(x + CELL_WIDTH/2, y + CELL_HEIGHT/2,
                                         text=str(day), fill=fg, font=font_style)

            canvas.tag_bind(rect, "<Button-1>", lambda e, k=key: open_day_popup(canvas, k))
            canvas.tag_bind(text_id, "<Button-1>", lambda e, k=key: open_day_popup(canvas, k))

            day += 1
            col_index += 1

    # Rasterlinien
    LINE_WIDTH = 0.5
    for c in range(TOTAL_DAY_COLS + 2):
        x = x_offset + MONTH_WIDTH + c * CELL_WIDTH if c > 0 else x_offset
        canvas.create_line(x, y_offset, x, y_offset + table_height, fill=GRID_COLOR, width=LINE_WIDTH)
    for r in range(total_rows + 1):
        y = y_offset + HEADER_HEIGHT + r * CELL_HEIGHT
        canvas.create_line(x_offset, y, x_offset + table_width, y, fill=GRID_COLOR, width=LINE_WIDTH)

# ===============================
# GUI-Fenster
# ===============================
def create_window():
    root = tk.Tk()
    root.attributes("-topmost", True)
    root.title("Luach Shana - Testmodus" if TEST_MODE else "Luach Shana")

    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    luach_height = 420
    root.geometry(f"{sw}x{luach_height}+0+{sh - luach_height}")

    canvas = tk.Canvas(root, bg=BG_MAIN, highlightthickness=0)
    canvas.pack(fill=tk.BOTH, expand=True)

    def redraw(event=None):
        draw_table(canvas)

    root.bind("<Configure>", redraw)

    def auto_update():
        draw_table(canvas)
        root.after(60000, auto_update)

    root.update_idletasks()
    auto_update()
    root.mainloop()

# ===============================
if __name__ == "__main__":
    create_window()
