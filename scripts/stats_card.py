#!/usr/bin/env python3
"""Draw a soft, animated GitHub stats card from the public GitHub API.

Runs daily in GitHub Actions (stats.yml) with the workflow's own token,
so the profile never depends on an outside stats service.
"""
import datetime as dt
import json
import os
import sys
import urllib.request

USER = os.environ.get("GH_USER", "thatanmolmishra")
TOKEN = os.environ["GITHUB_TOKEN"]
OUT = sys.argv[1] if len(sys.argv) > 1 else "dist/stats.svg"

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
      totalCount
      nodes { stargazerCount languages(first: 6, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } } }
    }
  }
}"""


def gql() -> dict:
    req = urllib.request.Request("https://api.github.com/graphql", method="POST",
                                 data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
                                 headers={"Authorization": f"Bearer {TOKEN}", "User-Agent": "profile-stats"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.load(resp)
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["user"]


def streaks(days: list[dict]) -> tuple[int, int]:
    days = sorted(days, key=lambda d: d["date"])
    today = dt.date.today().isoformat()
    longest = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] > 0 else 0
        longest = max(longest, run)
    current = 0
    for d in reversed(days):
        if d["date"] == today and d["contributionCount"] == 0:
            continue  # today isn't over yet
        if d["contributionCount"] > 0:
            current += 1
        else:
            break
    return current, longest


def card(user: dict) -> str:
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    current, longest = streaks(days)
    langs: dict[str, int] = {}
    for repo in user["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    palette = ["#B8A4DA", "#E8A0AE", "#C9B8E8", "#F3C6CC", "#9C86C9"]
    stats = [
        (f"{cal['totalContributions']:,}", "contributions in the last year"),
        (str(current), "day current streak"),
        (str(longest), "day longest streak"),
        (str(user["repositories"]["totalCount"]), "public projects"),
    ]
    rows = []
    for i, (num, label) in enumerate(stats):
        y = 92 + i * 34
        rows.append(f'<g class="fade" style="animation-delay:{0.15 * i:.2f}s">'
                    f'<text x="40" y="{y}" class="num">{num}</text>'
                    f'<text x="122" y="{y}" class="lbl">{label}</text></g>')
    bars, x = [], 470
    for i, (name, size) in enumerate(top):
        pct = size / total
        w = max(pct * 330, 4)
        y = 86 + i * 30
        bars.append(f'<text x="{x}" y="{y}" class="lbl">{name}</text>'
                    f'<text x="{x + 330}" y="{y}" class="pct" text-anchor="end">{pct:.0%}</text>'
                    f'<rect x="{x}" y="{y + 7}" width="330" height="7" rx="3.5" fill="#F1EAF5"/>'
                    f'<rect class="grow" style="animation-delay:{0.2 + 0.12 * i:.2f}s" x="{x}" y="{y + 7}" width="{w:.1f}" height="7" rx="3.5" fill="{palette[i]}"/>')
    updated = dt.date.today().strftime("%d %b %Y")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="250" viewBox="0 0 840 250" role="img" aria-label="GitHub stats for {USER}">
<style>
  text {{ font-family: Helvetica, Arial, sans-serif; }}
  .title {{ font-family: Georgia, 'Times New Roman', serif; font-size: 22px; fill: #4B3A5A; }}
  .num {{ font-size: 22px; font-weight: 700; fill: #9C86C9; }}
  .lbl {{ font-size: 15px; fill: #6E5C7E; }}
  .pct {{ font-size: 13px; fill: #A58FC9; }}
  .small {{ font-size: 11px; fill: #A58FC9; }}
  .fade {{ animation: fade 0.9s ease-out both; }}
  .grow {{ transform-box: fill-box; transform-origin: left; animation: grow 1.2s ease-out both; }}
  @keyframes fade {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
  @keyframes grow {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
</style>
<rect x="0.75" y="0.75" width="838.5" height="248.5" rx="22" fill="#FDF8F3" stroke="#EADDE6" stroke-width="1.5"/>
<text x="40" y="50" class="title">My GitHub, in numbers</text>
<text x="470" y="50" class="title">Languages I use most</text>
{"".join(rows)}
{"".join(bars)}
<text x="800" y="232" class="small" text-anchor="end">updated {updated}</text>
</svg>
'''


if __name__ == "__main__":
    svg = card(gql())
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    open(OUT, "w", encoding="utf-8").write(svg)
    print("wrote", OUT)
