"""Match selection and four pitch visualizations.

Coordinates follow the StatsBomb 120-by-80 pitch convention. The demo is
synthetic and local; downloaded match JSON is never bundled with the app.
"""
from collections import Counter, defaultdict
from html import escape
import json
import math
import re

from django.conf import settings
from django.shortcuts import render
from django.utils.safestring import mark_safe

MODELS = [("1", "Shot map"), ("2", "Pass network"), ("3", "Ball event locations"), ("4", "Pass map")]
ON_BALL = {"Pass", "Shot", "Carry", "Dribble", "Ball Receipt*", "Ball Recovery", "Miscontrol"}

def demo_events():
    events = []
    for team, shift in [("Blue FC", 0), ("Coral FC", 5)]:
        names = [f"{team} {n}" for n in (4, 6, 8, 10, 9)]
        starts = [(26, 22), (38, 56), (54, 39), (78, 25), (95, 43)]
        for i, (name, pos) in enumerate(zip(names, starts)):
            for k in range(3):
                j = (i + 1 + k % 2) % len(names)
                a = [pos[0] + k * 3, pos[1] + (k - 1) * 3 + shift]
                b = [starts[j][0] + k, starts[j][1] + shift]
                ev = {"type": {"name": "Pass"}, "team": {"name": team}, "player": {"name": name},
                      "location": a, "pass": {"end_location": b, "recipient": {"name": names[j]}}}
                if k == 2 and i % 2 == 0:
                    ev["pass"]["outcome"] = {"name": "Incomplete"}
                events.append(ev)
                events.append({"type": {"name": "Carry"}, "team": {"name": team}, "player": {"name": name},
                               "location": [a[0]+2, a[1]+2]})
        for i, (x, y) in enumerate([(104, 36), (94, 48), (87, 25), (113, 42)]):
            events.append({"type": {"name": "Shot"}, "team": {"name": team},
                           "player": {"name": names[-1]}, "location": [x, y+shift],
                           "shot": {"outcome": {"name": "Goal" if i == 0 else "Saved"},
                                    "statsbomb_xg": [0.28, 0.12, 0.05, 0.40][i]}})
    return events

def available_matches():
    files = sorted(settings.MATCH_DATA_DIR.glob("*.json")) if settings.MATCH_DATA_DIR.is_dir() else []
    return [("demo", "Demo match • synthetic data")] + [(p.stem, f"Match {p.stem}") for p in files if re.fullmatch(r"\d+", p.stem)]

def load_match(match_id):
    if match_id == "demo":
        return demo_events()
    if not re.fullmatch(r"\d+", match_id):
        raise ValueError("Choose an available match.")
    path = settings.MATCH_DATA_DIR / f"{match_id}.json"
    if path.stat().st_size > 30_000_000:
        raise ValueError("This match file is too large.")
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not rows or not all(isinstance(row, dict) for row in rows):
        raise ValueError("Expected a StatsBomb event JSON list.")
    return rows

def point(value):
    if not isinstance(value, (tuple,list)) or len(value) < 2:
        return None
    try:
        x, y = float(value[0]), float(value[1])
    except (TypeError, ValueError):
        return None
    return (x,y) if math.isfinite(x) and math.isfinite(y) and 0 <= x <= 120 and 0 <= y <= 80 else None

def name(row, key):
    item = row.get(key)
    return item.get("name", "") if isinstance(item, dict) else ""

def safe_num(value, fallback=0.0):
    try:
        n = float(value)
        return n if math.isfinite(n) else fallback
    except (TypeError,ValueError):
        return fallback

def pitch_svg(events, model):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -7 126 94" role="img" aria-label="Football pitch visualization">',
           '<defs><marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10Z" fill="#169e80"/></marker></defs>',
           '<rect width="120" height="80" fill="#e8f2ea" rx="1"/>']
    for x in range(0,120,20):
        if x % 40 == 0:
            svg.append(f'<rect x="{x}" width="20" height="80" fill="#dcebe0"/>')
    svg += ['<g stroke="#638a72" stroke-width=".35" fill="none">',
            '<rect width="120" height="80"/><path d="M60 0V80"/>',
            '<circle cx="60" cy="40" r="9.15"/><circle cx="60" cy="40" r=".35" fill="#638a72"/>',
            '<rect x="0" y="18" width="18" height="44"/><rect x="102" y="18" width="18" height="44"/>',
            '<rect x="0" y="30" width="6" height="20"/><rect x="114" y="30" width="6" height="20"/>',
            '<circle cx="12" cy="40" r=".35" fill="#638a72"/><circle cx="108" cy="40" r=".35" fill="#638a72"/></g>',
            '<text x="60" y="-2" fill="#51685b" text-anchor="middle" font-size="2">Attacking direction →</text>']
    rows = [e for e in events if point(e.get("location"))]
    count = 0
    if model == "1":
        for e in rows:
            if name(e,"type") != "Shot": continue
            x,y = point(e["location"])
            shot = e.get("shot") or {}
            goal = name(shot,"outcome") == "Goal"
            size = 1.3 + 3*math.sqrt(max(0,min(1,safe_num(shot.get("statsbomb_xg")))))
            fill = "#107b62" if goal else "#d18056"
            svg.append(f'<circle cx="{x}" cy="{y}" r="{size:.2f}" fill="{fill}" fill-opacity=".78" stroke="white" stroke-width=".35"/>')
            count += 1
        legend = "Green = goal; orange = other shot. Circle size reflects expected goals when available."
    elif model == "4":
        for e in rows:
            if name(e,"type") != "Pass": continue
            p = e.get("pass") or {}; end=point(p.get("end_location"))
            if not end: continue
            x,y=point(e["location"]); a,b=end
            success = not p.get("outcome")
            color = "#169e80" if success else "#c16b50"
            style = ' marker-end="url(#arrow)"' if success else ' stroke-dasharray="1 1"'
            svg.append(f'<path d="M{x} {y}L{a} {b}" stroke="{color}" stroke-width=".48" opacity=".48" fill="none"{style}/>')
            count += 1
        legend = "Green arrows = completed passes; dashed orange lines = other passes."
    elif model == "3":
        for e in rows:
            if name(e,"type") not in ON_BALL: continue
            x,y=point(e["location"])
            svg.append(f'<circle cx="{x}" cy="{y}" r=".9" fill="#126e60" opacity=".35"/>')
            count += 1
        legend = "Locations of recorded on-ball events, not a complete count of every touch."
    else:
        positions = defaultdict(list); edges = Counter()
        for e in rows:
            if name(e,"type") != "Pass": continue
            p=e.get("pass") or {}; sender=name(e,"player"); receiver=name(p,"recipient")
            end=point(p.get("end_location"))
            if p.get("outcome") or not sender or not receiver or sender==receiver or not end: continue
            positions[sender].append(point(e["location"])); positions[receiver].append(end)
            edges[sender,receiver] += 1; count += 1
        coords = {p: (sum(x for x,y in points)/len(points), sum(y for x,y in points)/len(points)) for p, points in positions.items()}
        for (a,b),n in edges.items():
            x,y=coords[a]; u,v=coords[b]
            svg.append(f'<path d="M{x:.2f} {y:.2f}L{u:.2f} {v:.2f}" fill="none" stroke="#169e80" stroke-width="{min(3,.45+n*.16):.2f}" opacity=".66" marker-end="url(#arrow)"/>')
        for player,(x,y) in coords.items():
            label=escape(player.split()[-1])
            svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.05" fill="#194b42" stroke="#fff" stroke-width=".45"/><text x="{x:.2f}" y="{y-2.8:.2f}" fill="#173b31" font-size="1.8" text-anchor="middle">{label}</text>')
        legend = "Completed passes connect players; thicker links mean more passes. Positions average pass starts and receipts."
    svg.append("</svg>")
    return mark_safe("".join(svg)), count, legend

def index(request):
    match_id=request.GET.get("matchname","demo")
    model=request.GET.get("modelname","1")
    if model not in dict(MODELS): model="1"
    error=None
    try:
        events=load_match(match_id)
        teams=sorted({name(e,"team") for e in events if name(e,"team")})
        if not teams: raise ValueError("No teams found in the match file.")
    except (OSError, ValueError, TypeError) as exc:
        error="Can't open the selected match. Check the local JSON file or choose the demo."
        match_id="demo"; events=demo_events(); teams=sorted({name(e,"team") for e in events})
    team=request.GET.get("team","")
    if team not in teams: team=teams[0]
    # Penalty shootouts are separate from the match score. Keep the original
    # chart functions unchanged; select the relevant events before plotting.
    has_shootout=any(e.get("period")==5 for e in events)
    phase=request.GET.get("phase","play")
    if phase!="shootout" or not has_shootout:
        phase="play"
    selected=[e for e in events if name(e,"team")==team
              and (e.get("period")==5)==(phase=="shootout")]
    chart,count,legend=pitch_svg(selected,model)
    shots=[e for e in selected if name(e,"type")=="Shot"]
    passes=[e for e in selected if name(e,"type")=="Pass"]
    return render(request,"form.html",{
        "matches":available_matches(),"models":MODELS,"selected_model":model,
        "match_id":match_id,"team":team,"teams":teams,"chart":chart,"count":count,"legend":legend,
        "chart_title":dict(MODELS)[model],"error":error,"is_demo":match_id=="demo",
        "phase":phase,"has_shootout":has_shootout,
        "shots":len(shots),"goals":sum(name(e.get("shot") or {},"outcome")=="Goal" for e in shots),
        "passes":len(passes),"completed":sum(not (e.get("pass") or {}).get("outcome") for e in passes),
    })

def submit(request):
    # Older links and forms can still reach the dashboard.
    from django.urls import reverse
    from django.shortcuts import redirect
    from urllib.parse import urlencode
    query=request.POST if request.method=="POST" else request.GET
    return redirect(reverse("home")+"?"+urlencode({k:query.get(k,"") for k in ("matchname","modelname","team","phase")}))
