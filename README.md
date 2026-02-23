# hebclock

Hebräische Uhr und Luach-Widgets (GUI) – PyQt6 + tkinter

---

## 1. Repository klonen

```bash
cd ~/Projekte
git clone https://github.com/yehoshua-brach/hebclock.git
cd hebclock
```

---

## 2. Virtuelle Umgebung erstellen

```bash
# venv erstellen
python3 -m venv .venv

# venv aktivieren (Linux/Mac)
source .venv/bin/activate

# venv aktivieren (Windows PowerShell)
# .venv\Scripts\activate
```

---

## 3. Abhängigkeiten installieren

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 4. Scripts starten

```bash
# Haupt-Widget
python widget/hebclock_widget.py

# Widget Hebräisch
python widget_he/hebclock_widget_he.py

# Luach
python luach/hebclock_luach.py

# Timeline
python timeline/hebclock_timeline.py

# Fullscreen Hebräisch
python fullscreen_he/hebclock_fullscreen_he.py
```

---

## 5. Optional: Alle Scripts automatisch starten

Du kannst eine kleine Shell-Datei `run_hebclock.sh` erstellen:

```bash
#!/bin/bash
source .venv/bin/activate
python widget/hebclock_widget.py
python widget_he/hebclock_widget_he.py
python luach/hebclock_luach.py
python timeline/hebclock_timeline.py
python fullscreen_he/hebclock_fullscreen_he.py
```

```bash
chmod +x run_hebclock.sh
./run_hebclock.sh
```

---

## 6. Hinweise

- `.venv` enthält alle benötigten Pakete (PyQt6, astral, convertdate, pyluach, screeninfo).  
- Nutze `git pull`, um Updates vom GitHub-Repo zu holen.  
- Committe und pushe eigene Änderungen, um sie versioniert zu speichern.

