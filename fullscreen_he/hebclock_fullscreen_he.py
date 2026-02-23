#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# B"H

import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFontDatabase

from astral import LocationInfo
from astral.sun import sun
from convertdate import hebrew
from pyluach import dates, parshios

# ===============================
# Testmode
# ===============================
TESTMODE = False
TEST_DATETIME = datetime(2050, 12, 25, 15, 30, 0)

# ===============================
# Standort Jerusalem
# ===============================
tz = ZoneInfo("Asia/Jerusalem")
jerusalem = LocationInfo(
    name="Jerusalem",
    region="Israel",
    timezone="Asia/Jerusalem",
    latitude=31.7683,
    longitude=35.2137,
)

# ===============================
# Gematria Funktionen
# ===============================
def hebrew_year_gematria(year):
    letters = {1:"א",2:"ב",3:"ג",4:"ד",5:"ה",6:"ו",7:"ז",8:"ח",9:"ט",
               10:"י",20:"כ",30:"ל",40:"מ",50:"נ",60:"ס",70:"ע",80:"פ",90:"צ",
               100:"ק",200:"ר",300:"ש",400:"ת"}
    thousands = year // 1000
    remainder = year % 1000
    result = letters[thousands] + "׳"
    parts = []
    for value in [400,300,200,100,90,80,70,60,50,40,30,20,10,9,8,7,6,5,4,3,2,1]:
        while remainder >= value:
            parts.append(letters[value])
            remainder -= value
    if len(parts) >= 2:
        parts.insert(-1, "״")
    else:
        parts.append("״")
    return result + "".join(parts)

def hebrew_day_gematria(num):
    letters = {1:"א",2:"ב",3:"ג",4:"ד",5:"ה",6:"ו",7:"ז",8:"ח",9:"ט",
               10:"י",20:"כ",30:"ל"}
    if num == 15: return "ט״ו"
    if num == 16: return "ט״ז"
    parts=[]
    if num>=10:
        parts.append(letters[(num//10)*10])
        num%=10
    if num>0:
        parts.append(letters[num])
    if len(parts)>=2:
        parts.insert(-1,"״")
    else:
        parts.append("״")
    return "".join(parts)

# ===============================
# Daten + Zmanim
# ===============================
def get_data():
    now = TEST_DATETIME.replace(tzinfo=tz) if TESTMODE else datetime.now(tz)

    today = now.date()
    s = sun(jerusalem.observer, date=today, tzinfo=tz)

    hebrew_day_start = s["sunset"] + timedelta(minutes=25)
    g_date = today + timedelta(days=1) if now >= hebrew_day_start else today

    h_year, h_month, h_day = hebrew.from_gregorian(g_date.year, g_date.month, g_date.day)

    month_names = ["","ניסן","אייר","סיון","תמוז","אב","אלול",
                   "תשרי","חשון","כסלו","טבת","שבט","אדר","אדר ב"]

    weekday_names = ["יום שני","יום שלישי","יום רביעי",
                     "יום חמישי","יום שישי","יום שבת","יום ראשון"]
    weekday = "היום " + weekday_names[g_date.weekday()]
    date_line = f"{hebrew_day_gematria(h_day)} {month_names[h_month]} {hebrew_year_gematria(h_year)}"

    # Parasha
    days_until_shabbat = (5 - g_date.weekday()) % 7
    shabbat_date = g_date + timedelta(days=days_until_shabbat)
    sh_year, sh_month, sh_day = hebrew.from_gregorian(shabbat_date.year, shabbat_date.month, shabbat_date.day)
    sh_hdate = dates.HebrewDate(sh_year, sh_month, sh_day)
    p = parshios.getparsha(sh_hdate, israel=True)
    if isinstance(p, list):
        parasha = "פרשת " + "–".join(parshios.PARSHIOS_HEBREW[i] for i in p)
    elif p is not None:
        parasha = "פרשת " + parshios.PARSHIOS_HEBREW[p]
    else:
        parasha = ""

    time_str = now.strftime("%H:%M:%S")

    # Zmanim ohne führende Null
    def f(dt): return f"{dt.hour}:{dt.strftime('%M')}"
    alot = f(s["dawn"])
    netz = f(s["sunrise"])
    chatzot = f(s["noon"])
    shkia = f(s["sunset"])

    return weekday, date_line, parasha, time_str, alot, netz, chatzot, shkia

# ===============================
# Widget
# ===============================
class HebrewClock(QWidget):
    def __init__(self, symbola_family, liquid_family):
        super().__init__()
        self.setWindowTitle("HebClock")
        self.resize(800, 600)
        self.setStyleSheet("background-color: #001F3F;")
        self.oldPos = self.pos()  # Drag & Drop

        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        layout.setSpacing(10)
        layout.setContentsMargins(50, 10, 50, 20)
        self.setLayout(layout)

        screen_h = 600

        # Labels
        sizes = [int(screen_h*0.10), int(screen_h*0.10), int(screen_h*0.10), int(screen_h*0.18)]
        self.labels = []
        for i, size in enumerate(sizes):
            lbl = QLabel()
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            if i == 3:
                lbl.setStyleSheet(f"color:#ffcc74; font-family:'{liquid_family}'; font-size:{size}px; font-weight:bold;")
            else:
                lbl.setStyleSheet(f"color:white; font-family:'{symbola_family}'; font-size:{size}px; font-weight:bold;")
            layout.addWidget(lbl)
            self.labels.append(lbl)

        # Zmanim
        layout.addSpacing(int(screen_h*0.05))
        zman_layout = QHBoxLayout()
        zman_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        zman_layout.setSpacing(int(screen_h*0.08))
        layout.addLayout(zman_layout)

        zman_font = int(screen_h*0.06)
        self.zman_labels = []
        for _ in range(4):
            lbl = QLabel()
            lbl.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            lbl.setStyleSheet(f"color:white; font-size:{zman_font}px; font-family:'{liquid_family}';")
            zman_layout.addWidget(lbl)
            self.zman_labels.append(lbl)

        # Timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_display)
        self.timer.start(1000)
        self.update_display()

    # Drag & Drop
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.oldPos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            delta = event.globalPosition().toPoint() - self.oldPos
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.oldPos = event.globalPosition().toPoint()

    def update_display(self):
        weekday, date_line, parasha, time_str, alot, netz, chatzot, shkia = get_data()
        self.labels[0].setText(weekday)
        self.labels[1].setText(date_line)
        self.labels[2].setText(parasha)
        self.labels[3].setText(time_str)
        self.zman_labels[0].setText(f"🌙 {shkia}")
        self.zman_labels[1].setText(f"🕛 {chatzot}")
        self.zman_labels[2].setText(f"☀️ {netz}")
        self.zman_labels[3].setText(f"🌅 {alot}")

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()


# ===============================
# Start
# ===============================
if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Fonts laden NACH QApplication
    symbola_id = QFontDatabase.addApplicationFont("/usr/share/fonts/truetype/David/DavidCLM-Medium.otf")
    symbola_family = QFontDatabase.applicationFontFamilies(symbola_id)[0] if symbola_id != -1 else "Arial"

    liquid_id = QFontDatabase.addApplicationFont("/usr/local/share/fonts/l/LiquidCrystal_Normal.otf")
    liquid_family = QFontDatabase.applicationFontFamilies(liquid_id)[0] if liquid_id != -1 else "Arial"

    window = HebrewClock(symbola_family, liquid_family)
    window.show()
    window.raise_()
    window.activateWindow()
    sys.exit(app.exec())
