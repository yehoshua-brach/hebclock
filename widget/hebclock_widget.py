#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
from datetime import datetime, timedelta
from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QMenu
from PyQt6.QtGui import QColor, QFont, QPainter, QBrush, QAction
from PyQt6.QtCore import Qt, QTimer
from zoneinfo import ZoneInfo
from astral import LocationInfo
from astral.sun import sun
from convertdate import hebrew

# -----------------------------
# Standort Jerusalem
# -----------------------------
jerusalem = LocationInfo("Jerusalem", "Israel", "Asia/Jerusalem", 31.7683, 35.2137)
tz = ZoneInfo("Asia/Jerusalem")

# -----------------------------
# Testmode
# -----------------------------
TEST_MODE = False
TEST_DATETIME = datetime(2026, 3, 15, 18, 30, 0, tzinfo=tz)

HEBREW_MONTHS = [
    "Nisan", "Iyar", "Sivan", "Tamuz", "Av", "Elul",
    "Tishrei", "Cheshvan", "Kislev", "Tevet",
    "Shevat", "Adar", "Adar II"
]

HEBREW_WEEKDAYS = {
    0: "Yom Sheni",
    1: "Yom Shlishi",
    2: "Yom Revi‘i",
    3: "Yom Chamishi",
    4: "Yom Shishi",
    5: "Shabbat Kodesh",
    6: "Yom Rishon"
}

# -----------------------------
# Gadget Klasse
# -----------------------------
class HebrewGadget(QWidget):
    def __init__(self):
        super().__init__()

        # Fenster: abgerundet + oben links + Hintergrund
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.SubWindow)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(320, 220)
        self.bg_color = QColor("#001F3F")
        self.radius = 20
        self.move(0, 0)  # fixiert oben links

        label_width = self.width()

        # Labels zentriert
        self.time_label = QLabel(self)
        self.time_label.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        self.time_label.setStyleSheet("color: white")
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.time_label.setGeometry(0, 30, label_width, 40)

        self.date_label = QLabel(self)
        self.date_label.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        self.date_label.setStyleSheet("color: white")
        self.date_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.date_label.setGeometry(0, 80, label_width, 30)

        self.weekday_label = QLabel(self)
        self.weekday_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self.weekday_label.setStyleSheet("color: white")
        self.weekday_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.weekday_label.setGeometry(0, 110, label_width, 30)

        self.sa_label = QLabel(self)
        self.sa_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self.sa_label.setStyleSheet("color: white")
        self.sa_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sa_label.setGeometry(0, 150, label_width//2, 30)

        self.su_label = QLabel(self)
        self.su_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self.su_label.setStyleSheet("color: white")
        self.su_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.su_label.setGeometry(label_width//2, 150, label_width//2, 30)

        # Drag & Drop
        self.offset = None

        # Rechtsklick Menü
        self.menu = QMenu(self)
        close_action = QAction("Schließen", self)
        close_action.triggered.connect(self.close)
        self.menu.addAction(close_action)

        toggle_action = QAction("Testmode EIN/AUS", self)
        toggle_action.triggered.connect(self.toggle_testmode)
        self.menu.addAction(toggle_action)

        plus_action = QAction("+1 Tag", self)
        plus_action.triggered.connect(self.plus_day)
        self.menu.addAction(plus_action)

        minus_action = QAction("−1 Tag", self)
        minus_action.triggered.connect(self.minus_day)
        self.menu.addAction(minus_action)

        erev_action = QAction("Erev Shabbat", self)
        erev_action.triggered.connect(self.erev_shabbat)
        self.menu.addAction(erev_action)

        motzaei_action = QAction("Motzaei Shabbat", self)
        motzaei_action.triggered.connect(self.motzaei_shabbat)
        self.menu.addAction(motzaei_action)

        # Timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_labels)
        self.timer.start(1000)

        self.update_labels()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QBrush(self.bg_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(0, 0, self.width(), self.height(), self.radius, self.radius)

    # Drag & Drop
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.offset = event.pos()
        elif event.button() == Qt.MouseButton.RightButton:
            self.menu.exec(event.globalPosition().toPoint())

    def mouseMoveEvent(self, event):
        if self.offset is not None and event.buttons() == Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self.offset)

    # -----------------------------
    # Testmode Funktionen
    # -----------------------------
    def toggle_testmode(self):
        global TEST_MODE
        TEST_MODE = not TEST_MODE

    def plus_day(self):
        global TEST_DATETIME
        TEST_DATETIME += timedelta(days=1)

    def minus_day(self):
        global TEST_DATETIME
        TEST_DATETIME -= timedelta(days=1)

    def erev_shabbat(self):
        global TEST_DATETIME
        now = datetime.now(tz)
        days_until_friday = (4 - now.weekday()) % 7
        friday = now + timedelta(days=days_until_friday)
        s = sun(jerusalem.observer, date=friday.date(), tzinfo=tz)
        TEST_DATETIME = s['sunset'] - timedelta(minutes=30)

    def motzaei_shabbat(self):
        global TEST_DATETIME
        now = datetime.now(tz)
        days_until_shabbat = (5 - now.weekday()) % 7
        shabbat = now + timedelta(days=days_until_shabbat)
        s = sun(jerusalem.observer, date=shabbat.date(), tzinfo=tz)
        TEST_DATETIME = s['sunset'] + timedelta(minutes=40)

    # -----------------------------
    # Update Labels
    # -----------------------------
    def update_labels(self):
        global TEST_DATETIME
        now = TEST_DATETIME if TEST_MODE else datetime.now(tz)
        today = now.date()

        s_today = sun(jerusalem.observer, date=today, tzinfo=tz)
        hebrew_day_start = s_today['sunset'] + timedelta(minutes=25)
        calc_date = today + timedelta(days=1) if now >= hebrew_day_start else today

        h_year, h_month, h_day = hebrew.from_gregorian(calc_date.year, calc_date.month, calc_date.day)
        weekday = HEBREW_WEEKDAYS[calc_date.weekday()]
        month = HEBREW_MONTHS[h_month - 1]

        s = sun(jerusalem.observer, date=calc_date, tzinfo=tz)
        sa = (s['sunrise'] - timedelta(minutes=1)).strftime("%-H:%M")
        su = (s['sunset'] + timedelta(minutes=5)).strftime("%-H:%M")

        self.time_label.setText(now.strftime("%-H:%M:%S"))
        self.date_label.setText(f"{h_day} {month} {h_year}")
        self.weekday_label.setText(weekday)
        self.sa_label.setText(f"☀️ {sa}")
        self.su_label.setText(f"🌙 {su}")

        if TEST_MODE:
            TEST_DATETIME += timedelta(seconds=1)

# -----------------------------
# Main
# -----------------------------
app = QApplication(sys.argv)
widget = HebrewGadget()
widget.show()
sys.exit(app.exec())
