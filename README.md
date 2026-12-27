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

**Match phase:** Match play includes regulation and extra time, but excludes penalty shootouts. If the file contains a shootout, choose **Penalty shootout** to view those kicks separately. The four chart methods have not changed; only the event selection changes.

### Try a real final

The [2022 Indian Super League final](https://www.indiansuperleague.com/matchcentre/44486) between Hyderabad FC and Kerala Blasters finished 1–1 after extra time; Hyderabad won 3–1 on penalties. Download [match 3827767](https://raw.githubusercontent.com/hudl/open-data/4b73468fc5b0f1950f9f66fada70ad3a4f9327cb/data/events/3827767.json) into `data/3827767.json`. Select Match 3827767, choose a team and switch between match play and penalties. The StatsBomb event file uses the shorter team labels Hyderabad and Kerala Blasters.

Expected match-play totals: Hyderabad 14 shots and 1 goal; Kerala Blasters 16 shots and 1 goal. The shootout has four kicks for each side, three scored by Hyderabad and one by Kerala Blasters. These totals provide a quick check that the phases have not been mixed.

Real data is not included in the repository. Attribute StatsBomb and use the required credit/logo if you share analysis based on its data. The supplied StatsBomb logo is from the [official open-data repository](https://github.com/hudl/open-data/tree/4b73468fc5b0f1950f9f66fada70ad3a4f9327cb/img). The pitch uses StatsBomb coordinates, and the passing network uses actual named pass recipients rather than guessing the next player. The event-location view represents recorded on-ball events, not every touch.

## What changed

The old Windows paths and local PostgreSQL requirement are gone. The app now uses SQLite, has a responsive layout, and renders each chart independently instead of overwriting the same image on disk. These are development settings, not a production deployment.

Run `python manage.py test form` for the built-in checks.

The historical project has been retained; this maintenance update was prepared with AI assistance and tested locally.
