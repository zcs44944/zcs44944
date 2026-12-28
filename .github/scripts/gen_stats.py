#!/usr/bin/env python3
"""Generate a GitHub stats card SVG from the GitHub REST API (no third-party service).

Run inside GitHub Actions with GITHUB_TOKEN and GITHUB_REPOSITORY_OWNER set.
"""
import html
import json
import os
import urllib.request

OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "zcs44944")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = os.environ.get("STATS_OUT", "dist/github-stats.svg")
API = "https://api.github.com"


def get(path):
    req = urllib.request.Request(
        API + path,
        headers={
            "Authorization": "Bearer " + TOKEN,
            "Accept": "application/vnd.github+json",
            "User-Agent": "profile-stats-generator",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        print("warn: failed", path, exc)
        return {}


user = get(f"/users/{OWNER}")
repos = get(f"/users/{OWNER}/repos?per_page=100&type=owner")
commits = get(f"/search/commits?q=author:{OWNER}&per_page=1")
prs = get(f"/search/issues?q=author:{OWNER}+type:pr&per_page=1")
issues = get(f"/search/issues?q=author:{OWNER}+type:issue&per_page=1")

stars = sum(r.get("stargazers_count", 0) for r in repos) if isinstance(repos, list) else 0
forks = sum(r.get("forks_count", 0) for r in repos) if isinstance(repos, list) else 0
rows = [
    ("★", "Stars", stars),
    ("⎇", "Commits", commits.get("total_count", 0)),
    ("⇄", "Pull Requests", prs.get("total_count", 0)),
    ("!", "Issues", issues.get("total_count", 0)),
    ("▣", "Repositories", user.get("public_repos", 0)),
    ("◎", "Followers", user.get("followers", 0)),
]

W, H = 460, 232
items = []
for idx, (icon, label, value) in enumerate(rows):
    y = 62 + idx * 27
    color = "#FFC53D" if idx == 0 else "#29E0FF"
    items.append(
        f'<text x="26" y="{y}" font-size="15" fill="{color}" '
        f'font-family="Segoe UI Symbol, Segoe UI, sans-serif">{icon}</text>'
        f'<text x="54" y="{y}" font-size="14" fill="#E6F1F5" '
        f'font-family="Segoe UI, PingFang SC, Microsoft YaHei, sans-serif">{html.escape(label)}</text>'
        f'<text x="434" y="{y}" text-anchor="end" font-size="14" font-weight="700" '
        f'fill="{color}" font-family="Segoe UI, sans-serif">{value}</text>'
    )

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(OWNER)} GitHub stats">
  <rect width="{W}" height="{H}" rx="12" fill="#0E1116"/>
  <rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="11.25" fill="none" stroke="#1F2A33" stroke-width="1.5"/>
  <text x="26" y="34" font-size="18" font-weight="700" fill="#FF5E1A" font-family="Segoe UI, PingFang SC, Microsoft YaHei, sans-serif">{html.escape(OWNER)}'s GitHub Stats</text>
  <line x1="26" y1="44" x2="434" y2="44" stroke="#1F2A33" stroke-width="1"/>
  {''.join(items)}
  <rect x="0" y="{H-4}" width="{W}" height="4" rx="2" fill="#FF5E1A" opacity="0.75"/>
</svg>
'''

os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(svg)
print("wrote", OUT, "stars=", stars, "commits=", commits.get("total_count", 0))
