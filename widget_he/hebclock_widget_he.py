#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# B"H

import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout, QMenu
from PyQt6.QtCore import Qt, QTimer, QPoint

from astral import LocationInfo
from astral.sun import sun
from convertdate import hebrew
from pyluach import dates, parshios

# ===============================
# Testmode
# ===============================
TESTMODE = False  # True = Testmode an, False = normales Widget
TEST_DATETIME = datetime(2050, 12, 25, 15, 30, 0)  # Testdatum: Jahr, Monat, Tag, Stunde, Minute, Sekunde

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
# Jahr und Tag in Gematria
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
# Hebräisches Datum + Parasha
# ===============================
def get_hebrew_data():
    # Testmode Datum oder aktuelle Zeit
    if TESTMODE and TEST_DATETIME is not None:
        now = TEST_DATETIME.replace(tzinfo=tz)
    else:
        now = datetime.now(tz)

    today = now.date()
    s = sun(jerusalem.observer, date=today, tzinfo=tz)
    hebrew_day_start = s["sunset"] + timedelta(minutes=25)
    g_date = today + timedelta(days=1) if now >= hebrew_day_start else today

    h_year, h_month, h_day = hebrew.from_gregorian(g_date.year, g_date.month, g_date.day)

    month_names = ["","ניסן","אייר","סיון","תמוז","אב","אלול",
                   "תשרי","חשון","כסלו","טבת","שבט","אדר","אדר ב"]
    weekday_names = ["יום שני","יום שלישי","יום רביעי","יום חמישי","יום שישי","יום שבת","יום ראשון"]

    weekday = weekday_names[g_date.weekday()]
    day_str = hebrew_day_gematria(h_day)
    year_str = hebrew_year_gematria(h_year)
    date_line = f"{day_str} {month_names[h_month]} {year_str}"

    # Parasha für kommenden Schabbat (immer anzeigen)
    days_until_shabbat = (5 - g_date.weekday()) % 7
    shabbat_date = g_date + timedelta(days=days_until_shabbat)
    sh_year, sh_month, sh_day = hebrew.from_gregorian(shabbat_date.year, shabbat_date.month, shabbat_date.day)
    sh_hdate = dates.HebrewDate(sh_year, sh_month, sh_day)
    parasha_index = parshios.getparsha(sh_hdate, israel=True)

    if parasha_index is None:
        parasha_name = ""
    elif isinstance(parasha_index, list):
        names = [parshios.PARSHIOS_HEBREW[i] for i in parasha_index]
        parasha_name = "פרשת " + "–".join(names)
    else:
        parasha_name = "פרשת " + parshios.PARSHIOS_HEBREW[parasha_index]

    time_str = now.strftime("%H:%M:%S")
    return weekday, date_line, parasha_name, time_str

# ===============================
# Haupt-Widget
# ===============================
class HebrewClock(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        # Ausgefüllter Hintergrund mit runden Ecken
        self.setStyleSheet("background-color: #001F3F; border-radius: 15px;")

        self.layout = QVBoxLayout()
        self.layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.setSpacing(15)  # Abstand zwischen den Labels
        self.layout.setContentsMargins(25, 25, 25, 25)  # Abstand zu den Rändern
        self.setLayout(self.layout)

        self.labels = []
        font_sizes = [26,30,26,42]  # Wochentag, Datum, Parasha, Uhrzeit
        for size in font_sizes:
            lbl = QLabel()
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            lbl.setStyleSheet(f"color: white; font-size: {size}pt; font-weight: bold;")
            self.layout.addWidget(lbl)
            self.labels.append(lbl)

        # Timer für Live-Update
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_labels)
        self.timer.start(1000)
        self.update_labels()

        # Drag & Drop Variablen
        self.oldPos = self.pos()

    def update_labels(self):
        weekday, date_line, parasha, time_str = get_hebrew_data()
        self.labels[0].setText(weekday)
        self.labels[1].setText(date_line)
        self.labels[2].setText(parasha)
        self.labels[3].setText(time_str)
        self.adjustSize()

    # ===============================
    # Drag & Drop
    # ===============================
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.oldPos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            delta = event.globalPosition().toPoint() - self.oldPos
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.oldPos = event.globalPosition().toPoint()

    # ===============================
    # Rechtsklick-Menü
    # ===============================
    def contextMenuEvent(self, event):
        menu = QMenu(self)
        menu.addAction("Schließen", self.close)
        menu.exec(event.globalPos())

# ===============================
# Start
# ===============================
app = QApplication(sys.argv)
window = HebrewClock()
window.show()
sys.exit(app.exec())
