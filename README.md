# Football Data Analysis

A web app I originally started in 2023 to explore football match events. This update makes the original project easier to run on another computer, without needing the folders and database on my old machine.

## What you can explore

Choose a match and team, then switch between:

- Shot maps: where shots came from and which became goals.
- Pass networks: connections between players using completed passes.
- Ball event locations: where recorded on-ball actions happened.
- Pass maps: the start and end of each pass.

The demo uses fictional teams and generated events so you can try every view without downloading any data.

## Run it locally

Use Python 3.10 or newer.

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

## Use a real match

Download an event JSON file from [StatsBomb Open Data](https://github.com/statsbomb/open-data) under its usage terms. Save it as `data/<match_id>.json` (for example, `data/7580.json`). You can also set `MATCH_DATA_DIR` to your own local folder. The match appears in the match selector automatically. Select it, then select one of the teams.

Real data is not included in the repository. Attribute StatsBomb and use the required credit/logo if you share analysis based on its data. The pitch uses StatsBomb coordinates, and the passing network uses actual named pass recipients rather than guessing the next player. The event-location view represents recorded on-ball events, not every touch.

## What changed

The old Windows paths and local PostgreSQL requirement are gone. The app now uses SQLite, has a responsive layout, and renders each chart independently instead of overwriting the same image on disk. These are development settings, not a production deployment.

Run `python manage.py test form` for the built-in checks.

The historical project has been retained; this maintenance update was prepared with AI assistance and tested locally.
