"""Render a rolling year of GitHub contributions as a self-contained SVG."""
import datetime as dt
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen


def calendar():
    query = """query {
      user(login:"ChanakyaSreeHarshaG") {
        contributionsCollection {
          contributionCalendar { weeks { contributionDays { date contributionCount } } }
        }
      }
    }"""
    request = Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(),
                      {"Authorization": "Bearer " + os.environ["GH_TOKEN"],
                       "Content-Type": "application/json"})
    with urlopen(request, timeout=30) as response:
        weeks = json.load(response)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {day["date"]: day["contributionCount"] for week in weeks for day in week["contributionDays"]}


def render(days):
    dates = sorted(days)[-365:]
    end = dt.date.fromisoformat(dates[-1])
    if len(dates) != 365 or (end - dt.date.fromisoformat(dates[0])).days != 364:
        raise ValueError("Incomplete calendar")
    counts = [days[d] for d in dates]
    run = longest = 0
    for n in counts:
        run = run + 1 if n else 0
        longest = max(longest, run)
    weeks = [sum(counts[i:i + 7]) for i in range(281, 365, 7)]
    metrics = [(sum(counts), "Contributions"), (sum(n > 0 for n in counts), "Active days"),
               (longest, "Best streak (days)")]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 168" width="1000" height="168">',
             f'<title>365 days through {end} · {metrics[0][0]} contributions · {metrics[1][0]} active days · {longest} day best streak</title>',
             '<rect width="1000" height="168" rx="16" fill="#0b1c31"/>',
             '<g font-family="Segoe UI,Arial,sans-serif" fill="#b8d4f3">',
             f'<text x="32" y="34" fill="#70eee1" font-size="16" letter-spacing="2">365 DAYS THROUGH {end}</text>',
             '<text x="652" y="34" fill="#70eee1" font-size="16" letter-spacing="2">LAST 12 WEEKS</text>']
    for i, (value, label) in enumerate(metrics):
        x = 32 + i * 196
        parts.append(f'<text x="{x}" y="99" font-weight="700" font-size="46" fill="#f3f9ff">{value:,}</text>')
        parts.append(f'<text x="{x}" y="135" font-size="20">{label}</text>')
    for i, value in enumerate(weeks):
        height = max(2, round(78 * value / max(1, max(weeks))))
        color = "#70eee1" if i == 11 else "#529cff"
        parts.append(f'<rect x="{652+i*26}" y="{136-height}" width="18" height="{height}" rx="2" fill="{color}"><title>{value} contributions</title></rect>')
    return "\n".join(parts + ["</g></svg>", ""])


if __name__ == "__main__":
    Path("assets/activity.svg").write_text(render(calendar()), encoding="utf-8")
