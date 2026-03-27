"""
Communication Tools Time Tracker
Monitors active window usage for Slack and Outlook, stores daily data,
and serves it via a Flask web API.
"""

import time
import json
import os
import threading
from datetime import datetime, date
from collections import defaultdict

import win32gui
import win32process
import psutil
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS

# ─── Configuration ───────────────────────────────────────────────────────────
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tracking_data.json")
POLL_INTERVAL = 2  # seconds between each active-window check

# Keywords to identify Slack and Outlook windows
APP_KEYWORDS = {
    "slack": ["slack"],
    "outlook": ["outlook", "mail"],
}

# ─── Data Storage ────────────────────────────────────────────────────────────
tracking_data = {}  # { "2026-03-27": { "slack": 120, "outlook": 300 }, ... }  (seconds)
lock = threading.Lock()


def load_data():
    """Load tracking data from JSON file."""
    global tracking_data
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                tracking_data = json.load(f)
        except (json.JSONDecodeError, IOError):
            tracking_data = {}


def save_data():
    """Save tracking data to JSON file."""
    with lock:
        try:
            with open(DATA_FILE, "w") as f:
                json.dump(tracking_data, f, indent=2)
        except IOError as e:
            print(f"Error saving data: {e}")


# ─── Window Tracking ────────────────────────────────────────────────────────

def get_active_window_info():
    """Get the title and process name of the currently active (foreground) window."""
    try:
        hwnd = win32gui.GetForegroundWindow()
        if hwnd == 0:
            return None, None

        window_title = win32gui.GetWindowText(hwnd)

        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        try:
            process = psutil.Process(pid)
            process_name = process.name().lower()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            process_name = ""

        return window_title.lower(), process_name
    except Exception:
        return None, None


def identify_app(window_title, process_name):
    """Identify if the active window belongs to Slack or Outlook."""
    if not window_title and not process_name:
        return None

    combined = f"{window_title} {process_name}"

    for app_name, keywords in APP_KEYWORDS.items():
        for keyword in keywords:
            if keyword in combined:
                return app_name
    return None


def tracking_loop():
    """Main tracking loop — runs in a background thread."""
    print("🟢 Tracking started. Monitoring Slack and Outlook usage...")
    while True:
        try:
            window_title, process_name = get_active_window_info()
            app = identify_app(window_title, process_name)

            if app:
                today = date.today().isoformat()
                with lock:
                    if today not in tracking_data:
                        tracking_data[today] = {"slack": 0, "outlook": 0}
                    tracking_data[today][app] += POLL_INTERVAL

                # Save every 30 seconds worth of data (every 15 polls)
                current_total = sum(tracking_data.get(date.today().isoformat(), {}).values())
                if current_total % 30 < POLL_INTERVAL:
                    save_data()

        except Exception as e:
            print(f"Tracking error: {e}")

        time.sleep(POLL_INTERVAL)


# ─── Flask Web Server ────────────────────────────────────────────────────────

app = Flask(__name__, static_folder="static")
CORS(app)


@app.route("/")
def index():
    """Serve the main dashboard page."""
    return send_from_directory("static", "index.html")


@app.route("/api/today")
def api_today():
    """Get today's tracking data."""
    today = date.today().isoformat()
    with lock:
        data = tracking_data.get(today, {"slack": 0, "outlook": 0})
    return jsonify({
        "date": today,
        "slack_seconds": data.get("slack", 0),
        "outlook_seconds": data.get("outlook", 0),
        "slack_formatted": format_time(data.get("slack", 0)),
        "outlook_formatted": format_time(data.get("outlook", 0)),
        "total_seconds": data.get("slack", 0) + data.get("outlook", 0),
        "total_formatted": format_time(data.get("slack", 0) + data.get("outlook", 0)),
    })


@app.route("/api/history")
def api_history():
    """Get all historical tracking data."""
    with lock:
        history = []
        for dt in sorted(tracking_data.keys()):
            entry = tracking_data[dt]
            slack_s = entry.get("slack", 0)
            outlook_s = entry.get("outlook", 0)
            history.append({
                "date": dt,
                "slack_seconds": slack_s,
                "outlook_seconds": outlook_s,
                "slack_hours": round(slack_s / 3600, 2),
                "outlook_hours": round(outlook_s / 3600, 2),
                "total_hours": round((slack_s + outlook_s) / 3600, 2),
                "slack_formatted": format_time(slack_s),
                "outlook_formatted": format_time(outlook_s),
                "total_formatted": format_time(slack_s + outlook_s),
            })
    return jsonify(history)


@app.route("/api/stats")
def api_stats():
    """Get summary statistics."""
    with lock:
        if not tracking_data:
            return jsonify({
                "total_days": 0,
                "avg_slack": "0h 0m",
                "avg_outlook": "0h 0m",
                "avg_total": "0h 0m",
                "most_used": "N/A",
            })

        total_slack = sum(d.get("slack", 0) for d in tracking_data.values())
        total_outlook = sum(d.get("outlook", 0) for d in tracking_data.values())
        num_days = len(tracking_data)

        return jsonify({
            "total_days": num_days,
            "avg_slack": format_time(total_slack // num_days),
            "avg_outlook": format_time(total_outlook // num_days),
            "avg_total": format_time((total_slack + total_outlook) // num_days),
            "most_used": "Slack" if total_slack > total_outlook else "Outlook",
            "total_slack": format_time(total_slack),
            "total_outlook": format_time(total_outlook),
        })


def format_time(seconds):
    """Format seconds into a human-readable string."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    if hours > 0:
        return f"{hours}h {minutes}m"
    elif minutes > 0:
        return f"{minutes}m {secs}s"
    else:
        return f"{secs}s"


# ─── Main ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    load_data()

    # Start the tracking loop in a background thread
    tracker_thread = threading.Thread(target=tracking_loop, daemon=True)
    tracker_thread.start()

    print("=" * 50)
    print("  📊 Communication Time Tracker")
    print("  Open http://comm-tracker:5000 in your browser")
    print("=" * 50)

    # Save data when shutting down
    import atexit
    atexit.register(save_data)

    app.run(host="0.0.0.0", port=5000, debug=False)
