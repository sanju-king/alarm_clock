# Alarm Clock GUI (with World-Place Counters)

Beginner Tkinter project. Set alarm(s), see live clocks for multiple places at once.

## Files
- `alarm_clock.py` — main app, run this
- `timezones.json` — dataset: places + timezones shown as counters (edit/add cities here)
- `alarms.json` — auto-created, stores your saved alarms so they persist between runs

## Requirements
- Python 3.9+ (stdlib only: tkinter, zoneinfo, json, threading — no pip installs, no image/audio files)

## Run
```
python alarm_clock.py
```

## How it works
- Left panel: type HH:MM:SS (24h), click "Add Alarm" — saved to `alarms.json`
- Right panel: one row per place in `timezones.json`, updates every second
- When system clock matches a saved alarm, it beeps (`root.bell()`, built into OS — no .wav file needed) and shows a popup
- Add more places by editing `timezones.json`:
```json
{"city": "Paris", "tz": "Europe/Paris"}
```
Use standard IANA timezone names (e.g. `Asia/Kolkata`, `America/Chicago`).
