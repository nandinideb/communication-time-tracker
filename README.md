# 📊 Communication Time Tracker

Track how much time you spend on **Slack** and **Outlook** daily — automatically!

![Dashboard Preview](https://img.shields.io/badge/Status-Active-brightgreen) ![Python](https://img.shields.io/badge/Python-3.8+-blue) ![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey)

## ✨ Features

- 🔄 **Automatic tracking** — Detects when Slack or Outlook is your active window
- 📊 **Live dashboard** — Beautiful web UI with real-time stats
- 📈 **Charts** — Bar chart (14-day trend) + Doughnut chart (today's breakdown)
- 📋 **History table** — View all your daily records
- 📊 **Summary stats** — Average daily usage, most-used app, total days tracked
- 💾 **Persistent data** — Your history is saved in a JSON file across restarts
- 🔄 **Auto-refresh** — Dashboard updates every 5 seconds

## 🚀 Quick Start

### Option 1: One-Click Start (Recommended)
1. Make sure **Python 3.8+** is installed on your Windows machine
2. **Right-click `start_tracker.bat` → Run as Administrator** (first time only, to set up the friendly URL)
3. The dashboard will open automatically in your browser at **`http://comm-tracker:5000`**

### Option 2: Manual Start
```bash
# 1. Install dependencies (first time only)
python -m pip install flask flask-cors pywin32 psutil

# 2. Run the tracker
python tracker.py

# 3. Open your browser to http://comm-tracker:5000
```

## 📁 Project Structure

```
time-tracker/
├── tracker.py           # Python backend (window tracking + Flask API)
├── static/
│   └── index.html       # Web dashboard (HTML/CSS/JS + Chart.js)
├── tracking_data.json   # Your tracking data (auto-created)
├── start_tracker.bat    # One-click Windows launcher
├── requirements.txt     # Python dependencies
└── README.md            # This file
```

## 🔧 How It Works

1. A **background thread** checks your active window every 2 seconds
2. If the window title or process name contains "slack" or "outlook", it logs the time
3. Data is stored in `tracking_data.json` (seconds per app per day)
4. A **Flask web server** serves the dashboard and API endpoints
5. The dashboard **auto-refreshes** every 5 seconds to show live data

## 📡 API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /` | Dashboard UI |
| `GET /api/today` | Today's tracking data |
| `GET /api/history` | All historical data |
| `GET /api/stats` | Summary statistics |

## 🛠️ Requirements

- **Windows** (uses Win32 API for window tracking)
- **Python 3.8+**
- Internet connection (for Chart.js CDN on first load)

## 💡 Tips

- Keep the tracker running in the background while you work
- The tracker only counts time when Slack/Outlook is your **active (foreground) window**
- Data persists in `tracking_data.json` — back it up if needed
- To stop tracking, close the terminal or press `Ctrl+C`

## 📝 License

Free to use internally at Amazon. Built with ❤️ for productivity tracking.
