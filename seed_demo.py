"""
seed_demo.py
============
Loads a realistic set of sample tickets into helpdesk.db for the
Skill Laboratory demonstration.

The records are inserted through the Flask REST API (POST /tickets),
so they behave exactly like tickets added from the Streamlit form.
All dashboard statistics are then calculated from these real records.

Usage (from the project folder):

    python seed_demo.py            # adds samples only if the database is empty
    python seed_demo.py --force    # adds samples even if tickets already exist

The script works whether or not the Streamlit app is already running.
"""

import sys
import threading
import time

import requests

from api import app as flask_app

API_BASE = "http://127.0.0.1:5000"

# (raised_by, issue_type, raised_date, status)
SAMPLE_TICKETS = [
    ("Ananya", "Wi-Fi issue", "2026-12-01", "Open"),
    ("Rahul", "Software install", "2026-12-02", "Assigned"),
    ("Meera", "Wi-Fi issue", "2026-12-03", "Closed"),
    ("Kabir", "Printer issue", "2026-12-04", "Open"),
    ("Sana", "Wi-Fi issue", "2026-12-05", "Assigned"),
    ("Arjun", "Login problem", "2026-12-06", "Closed"),
    ("Priya", "Wi-Fi issue", "2026-12-07", "Open"),
    ("Vikram", "Software install", "2026-12-08", "Assigned"),
    ("Neha", "Projector issue", "2026-12-09", "Closed"),
    ("Rohan", "Wi-Fi issue", "2026-12-10", "Open"),
    ("Kavya", "Printer issue", "2026-12-11", "Assigned"),
    ("Deepak", "Wi-Fi issue", "2026-12-12", "Closed"),
    ("Ishita", "Email configuration", "2026-12-14", "Open"),
    ("Manav", "Software install", "2026-12-15", "Assigned"),
    ("Riya", "Wi-Fi issue", "2026-12-16", "Open"),
    ("Aarav", "Network issue", "2026-12-01", "Assigned"),
    ("Diya", "Wi-Fi issue", "2026-12-02", "Open"),
    ("Nisha", "Hardware issue", "2026-12-03", "Closed"),
    ("Aditya", "Login problem", "2026-12-04", "Assigned"),
    ("Kritika", "Antivirus update", "2026-12-05", "Open"),
    ("Varun", "Software install", "2026-12-06", "Closed"),
    ("Tanvi", "Wi-Fi issue", "2026-12-07", "Assigned"),
    ("Siddharth", "Browser issue", "2026-12-08", "Open"),
    ("Pooja", "Lab PC issue", "2026-12-09", "Closed"),
    ("Arnav", "Printer issue", "2026-12-10", "Assigned"),
    ("Sneha", "Wi-Fi issue", "2026-12-11", "Open"),
    ("Gaurav", "Account access", "2026-12-12", "Closed"),
    ("Isha", "Network issue", "2026-12-13", "Assigned"),
    ("Ritik", "Software install", "2026-12-14", "Open"),
    ("Tara", "Wi-Fi issue", "2026-12-15", "Closed"),
    ("Yash", "Projector issue", "2026-12-16", "Assigned"),
    ("Zoya", "Email configuration", "2026-12-17", "Open"),
    ("Lakshay", "Printer issue", "2026-12-17", "Closed"),
    ("Maya", "Wi-Fi issue", "2026-12-18", "Assigned"),
    ("Vedant", "Hardware issue", "2026-12-18", "Open"),
    ("Nikita", "Login problem", "2026-12-18", "Closed"),
    ("Kunal", "Software install", "2026-12-19", "Open"),
    ("Simran", "Wi-Fi issue", "2026-12-19", "Assigned"),
    ("Abhishek", "Browser issue", "2026-12-19", "Open"),
    ("Palak", "Network issue", "2026-12-19", "Closed"),
    ("Rajat", "Antivirus update", "2026-12-19", "Assigned"),
    ("Shreya", "Wi-Fi issue", "2026-12-19", "Open"),
    ("Dhruv", "Lab PC issue", "2026-12-19", "Closed"),
    ("Avni", "Account access", "2026-12-19", "Assigned"),
    ("Sahil", "Software install", "2026-12-19", "Open"),
]


def api_running():
    try:
        return requests.get(f"{API_BASE}/health", timeout=1).status_code == 200
    except requests.RequestException:
        return False


def ensure_api():
    if api_running():
        return
    threading.Thread(
        target=lambda: flask_app.run(
            host="127.0.0.1", port=5000, debug=False, use_reloader=False
        ),
        daemon=True,
    ).start()
    for _ in range(50):
        if api_running():
            return
        time.sleep(0.1)
    raise RuntimeError("Could not start the API.")


def main():
    ensure_api()

    existing = requests.get(f"{API_BASE}/tickets", timeout=5).json().get("tickets", [])
    if existing and "--force" not in sys.argv:
        print(f"Database already has {len(existing)} ticket(s). Nothing changed.")
        print("Use 'python seed_demo.py --force' to add the samples anyway.")
        return

    for raised_by, issue_type, raised_date, status in SAMPLE_TICKETS:
        response = requests.post(
            f"{API_BASE}/tickets",
            json={
                "raised_by": raised_by,
                "issue_type": issue_type,
                "raised_date": raised_date,
                "status": status,
            },
            timeout=5,
        )
        if not response.json().get("success"):
            print("Failed to add ticket:", response.text)
            return

    total = requests.get(f"{API_BASE}/stats/total", timeout=5).json()["total_tickets"]
    common = requests.get(f"{API_BASE}/stats/most-common-issue", timeout=5).json()
    summary = requests.get(f"{API_BASE}/stats/status-summary", timeout=5).json()["summary"]
    print(f"Added {len(SAMPLE_TICKETS)} sample tickets through the REST API.")
    print(f"Total tickets now: {total}")
    print(f"Most common issue: {common['issue_type']} ({common['count']} tickets)")
    print(f"Status summary: {summary}")


if __name__ == "__main__":
    main()
