"""Refresh the profile card from GitHub's public contribution graph and API.

Run with Python 3.11+. GITHUB_TOKEN is optional for local runs.
The contribution total matches the public profile, including any private
contribution counts the account owner has chosen to make public.
"""

import html
import json
import os
from pathlib import Path
import re
from urllib.parse import urlencode
from urllib.request import Request, urlopen


USERNAME = "dounia1230"
ROOT = Path(__file__).resolve().parents[1]


def fetch(url, *, api=False):
    headers = {"User-Agent": f"{USERNAME}-profile-stats"}
    if api:
        headers["Accept"] = "application/vnd.github+json"
        if token := os.environ.get("GITHUB_TOKEN"):
            headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        text = response.read().decode("utf-8")
    return json.loads(text) if api else text


def get_stats():
    graph = fetch(f"https://github.com/users/{USERNAME}/contributions")
    headings = re.findall(r"<h2\b[^>]*>(.*?)</h2>", graph, re.S)
    contribution_total = None
    for heading in headings:
        text = html.unescape(re.sub(r"<[^>]+>", " ", heading))
        text = " ".join(text.split())
        match = re.search(r"\b([\d,]+) contributions? in the last year\b", text)
        if match:
            contribution_total = int(match[1].replace(",", ""))
            break
    if contribution_total is None:
        raise ValueError("GitHub contribution total was not found; keeping the existing card")

    repositories = []
    page = 1
    while True:
        batch = fetch(
            f"https://api.github.com/users/{USERNAME}/repos?per_page=100&page={page}",
            api=True,
        )
        repositories.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    counts = {}
    for kind in ("pr", "issue"):
        query = urlencode({"q": f"author:{USERNAME} type:{kind}", "per_page": 1})
        result = fetch(f"https://api.github.com/search/issues?{query}", api=True)
        if result.get("incomplete_results", True):
            raise ValueError("GitHub returned incomplete search results; keeping the existing card")
        counts[kind] = result["total_count"]

    return [
        ("Contributions (last year)", contribution_total),
        ("Stars earned", sum(repo["stargazers_count"] for repo in repositories if not repo["fork"])),
        ("Public repositories", len(repositories)),
        ("Public pull requests", counts["pr"]),
        ("Public issues", counts["issue"]),
    ]


THEMES = {
    # Same tokens as the portfolio and the banner: ink, paper, muted text.
    "light": {"ink": "#000000", "paper": "#ffffff", "muted": "#595959"},
    "dark": {"ink": "#ffffff", "paper": "#000000", "muted": "#a6a6a6"},
}


def render(stats, theme):
    colors = THEMES[theme]
    rows = []
    for index, (label, value) in enumerate(stats):
        y = 76 + index * 26
        rows.append(
            f'<text x="20" y="{y}">{html.escape(label)}</text>'
            f'<text x="475" y="{y}" text-anchor="end" class="value">{value:,}</text>'
        )
        if index < len(stats) - 1:
            rows.append(f'<line x1="20" x2="475" y1="{y + 9.5}" y2="{y + 9.5}" class="rule" />')
    description = "; ".join(f"{label}: {value:,}" for label, value in stats)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="495" height="205" viewBox="0 0 495 205" role="img" aria-labelledby="title desc">
  <title id="title">Dounia Ouakil's GitHub activity</title>
  <desc id="desc">{html.escape(description)}. Refreshed daily from GitHub.</desc>
  <style>
    text {{ font-family: "IBM Plex Sans", -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 14px; fill: {colors["ink"]}; }}
    .title {{ font-size: 16px; font-weight: 600; }}
    .value {{ font-family: "IBM Plex Mono", ui-monospace, "Cascadia Mono", Consolas, monospace; }}
    .rule {{ stroke: {colors["muted"]}; stroke-width: 1; stroke-opacity: .35; }}
  </style>
  <rect x=".5" y=".5" width="494" height="204" fill="{colors["paper"]}" stroke="{colors["ink"]}" />
  <text x="20" y="34" class="title">GitHub activity</text>
  <line x1="0" x2="495" y1="50.5" y2="50.5" stroke="{colors["ink"]}" />
  {''.join(rows)}
</svg>
'''


if __name__ == "__main__":
    stats = get_stats()
    for theme in THEMES:
        suffix = "" if theme == "light" else f"-{theme}"
        (ROOT / "assets" / f"github-stats{suffix}.svg").write_text(render(stats, theme), encoding="utf-8")
    for label, value in stats:
        print(f"{label}: {value:,}")
