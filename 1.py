"""
WinGo live-view logger (public results file only).

- Har POLL_SECONDS par public results file check karta hai.
- Terminal me ek table dikhata hai: last 10 results (issue, number, color).
- Saath me sab results wingo_results.csv me save hote rahte hain (duplicate nahi).
- Koi login / token / bet nahi. Sirf public draw history.

Chalane ke liye:  python wingo_live_view.py
Rokne ke liye:    Ctrl + C
"""
import base64
import csv
import json
import os
import time
import urllib.request

URL = "https://draw.ar-lottery01.com/WinGo/WinGo_30S/GetHistoryIssuePage.json?ts={ts}"
CSV_FILE = "wingo_results.csv"
POLL_SECONDS = 5  # game 30 second ka hai, 5 sec se naya result jaldi dikhega
HEADERS = ["issueNumber", "number", "color", "premium", "sum", "logged_at"]


def fetch():
    req = urllib.request.Request(
        URL.format(ts=int(time.time() * 1000)),
        headers={
            "User-Agent": "Mozilla/5.0",
            "Referer": "https://pune91.com/",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        raw = r.read().decode("utf-8", errors="replace").strip()
    try:
        return json.loads(raw)
    except ValueError:
        # kabhi kabhi response base64 hota hai
        return json.loads(base64.b64decode(raw).decode("utf-8"))


def load_seen():
    if not os.path.exists(CSV_FILE):
        return set()
    with open(CSV_FILE, newline="", encoding="utf-8") as f:
        return {row["issueNumber"] for row in csv.DictReader(f)}


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def render(last10, status):
    clear_screen()
    print("=" * 50)
    print("  WinGo 30S - LIVE RESULTS (public data only)")
    print("=" * 50)
    print(f"{'Issue Number':<20}{'Number':<10}{'Color':<18}")
    print("-" * 50)
    for d in last10:
        print(f"{d['issueNumber']:<20}{d['number']:<10}{d['color']:<18}")
    print("-" * 50)
    print(status)
    print("Ctrl+C se band karein.")


def main():
    seen = load_seen()
    new_file = not os.path.exists(CSV_FILE)
    last10 = []

    # agar purani CSV hai, use karke shuru me table bhar lo
    if not new_file:
        with open(CSV_FILE, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
            last10 = rows[-10:]

    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(HEADERS)

        while True:
            status = f"Last update: {time.strftime('%H:%M:%S')}"
            try:
                data = fetch()["data"]["list"]
                added = 0
                for d in reversed(data):  # purane se naye order
                    if d["issueNumber"] in seen:
                        continue
                    row = {
                        "issueNumber": d["issueNumber"],
                        "number": d["number"],
                        "color": d["color"],
                        "premium": d.get("premium", ""),
                        "sum": d.get("sum", ""),
                        "logged_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                    }
                    w.writerow([row[h] for h in HEADERS])
                    seen.add(d["issueNumber"])
                    last10.append(row)
                    last10 = last10[-10:]
                    added += 1
                f.flush()
                status += f" | {added} naya result mila" if added else " | koi naya result nahi"
            except KeyboardInterrupt:
                break
            except Exception as e:
                status += f" | Error: {e}"

            render(last10, status)
            try:
                time.sleep(POLL_SECONDS)
            except KeyboardInterrupt:
                break

    print("\nBand kar diya.")


if __name__ == "__main__":
    main()
