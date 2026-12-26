"""Generate dependency-free SVG cards from public GitHub API data.

GitHub CLI authenticates with GH_TOKEN in Actions. A saved API response can be
passed with --snapshot for a local preview without credentials.
"""

import argparse
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from html import escape
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
QUERY = """
query($login:String!,$endCursor:String) {
  user(login:$login) {
    login
    followers { totalCount }
    repositories(first:100,after:$endCursor,privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        name
        stargazerCount
        languages(first:20,orderBy:{field:SIZE,direction:DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount color weekday } }
      }
    }
  }
}
"""


def fetch_snapshot(login):
    result = subprocess.run(
        ["gh", "api", "graphql", "--paginate", "--slurp", "-f", "query=" + QUERY, "-f", "login=" + login],
        check=True, capture_output=True, text=True, encoding="utf-8",
    )
    return json.loads(result.stdout)


def summarize(pages, today):
    users = [page["data"]["user"] for page in pages]
    if not users or users[0] is None:
        raise ValueError("GitHub returned no public profile data")
    first = users[0]
    repos = {repo["name"]: repo for user in users for repo in user["repositories"]["nodes"]}
    languages = defaultdict(int)
    colors = {}
    for repo in repos.values():
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            languages[name] += edge["size"]
            colors[name] = edge["node"]["color"] or "#9ebfd4"
    days = {}
    calendar = first["contributionsCollection"]["contributionCalendar"]
    start = today - timedelta(days=364)
    for week in calendar["weeks"]:
        for day in week["contributionDays"]:
            day_date = date.fromisoformat(day["date"])
            if start <= day_date <= today:
                days[day_date] = day["contributionCount"]
    return {
        "login": first["login"],
        "repos": len(repos),
        "followers": first["followers"]["totalCount"],
        "stars": sum(repo["stargazerCount"] for repo in repos.values()),
        "languages": dict(languages),
        "colors": colors,
        "days": days,
        "start": start,
        "today": today,
    }


def streaks(days, today, start):
    """Use a UTC window and allow today's incomplete day without a reset."""
    current_end = today if days.get(today, 0) else today - timedelta(days=1)
    current = 0
    cursor = current_end
    while cursor >= start and days.get(cursor, 0):
        current += 1
        cursor -= timedelta(days=1)
    longest = run = 0
    cursor = start
    while cursor <= today:
        run = run + 1 if days.get(cursor, 0) else 0
        longest = max(longest, run)
        cursor += timedelta(days=1)
    return current, longest


def text(x, y, value, size=12, color="#9ebfd4", weight=400):
    return (
        f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
        f'font-weight="{weight}">{escape(str(value))}</text>'
    )


def card(title, description, body, footer):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="440" height="220" '
        'viewBox="0 0 440 220" role="img" aria-labelledby="title desc">'
        f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>'
        '<rect x="0.5" y="0.5" width="439" height="219" rx="12" fill="#0a1526" stroke="#29445f"/>'
        '<g font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">'
        + text(22, 32, title, 16, "#eff8ff", 600)
        + '<rect x="22" y="44" width="28" height="2" rx="1" fill="#8bd5f5"/>'
        + body
        + text(22, 203, footer, 10)
        + '</g></svg>\n'
    )


def build_cards(data):
    today = data["today"]
    stamp = f"Updated {today.isoformat()} UTC"
    days = data["days"]
    contributions = sum(days.values())
    overview = ""
    for x, y, value, label in [
        (22, 88, data["repos"], "Public original repositories"),
        (242, 88, data["stars"], "Stars on those repositories"),
        (22, 152, data["followers"], "Followers"),
        (242, 152, contributions, "Contributions in 365 days"),
    ]:
        overview += text(x, y, value, 27, "#eff8ff", 600) + text(x, y + 19, label, 11)

    totals = data["languages"]
    total = sum(totals.values())
    top = sorted(totals, key=lambda language: (-totals[language], language))[:6]
    language_body = ""
    for index, name in enumerate(top):
        y = 70 + index * 20
        share = totals[name] / total * 100 if total else 0
        language_body += text(22, y, name, 11, "#c8deee")
        language_body += '<rect x="152" y="' + str(y - 8) + '" width="204" height="6" rx="3" fill="#18344b"/>'
        language_body += (
            f'<rect x="152" y="{y - 8}" width="{204 * share / 100:.2f}" height="6" '
            f'rx="3" fill="{escape(data["colors"][name], quote=True)}"/>'
        )
        language_body += text(368, y, f"{share:.1f}%", 11, "#c8deee")
    if not top:
        language_body = text(22, 95, "No public language data available.")

    current, longest = streaks(days, today, data["start"])
    streak_body = ""
    for x, value, label in [(22, current, "Current streak"), (242, longest, "Longest in this window")]:
        streak_body += text(x, 100, f"{value} days", 27, "#eff8ff", 600)
        streak_body += text(x, 124, label, 11)
    streak_body += text(22, 156, f"{sum(count > 0 for count in days.values())} active days · {contributions} contributions", 12, "#8bd5f5")
    streak_body += text(22, 178, f"Window: {data['start']} to {today}", 11)

    # The current week plus its preceding 25 weeks, aligned to GitHub's Sunday.
    current_sunday = today - timedelta(days=(today.weekday() + 1) % 7)
    activity_start = current_sunday - timedelta(weeks=25)
    activity_body = ""
    activity_total = 0
    for week in range(26):
        for weekday in range(7):
            day = activity_start + timedelta(weeks=week, days=weekday)
            if day > today:
                continue
            count = days.get(day, 0)
            activity_total += count
            color = "#14283b" if count == 0 else "#204d6d" if count < 3 else "#327ea1" if count < 6 else "#68bdd8" if count < 10 else "#b0ecfa"
            activity_body += (
                f'<rect x="{22 + week * 15}" y="{62 + weekday * 14}" width="11" height="11" '
                f'rx="2" fill="{color}"><title>{day}: {count} contributions</title></rect>'
            )
    activity_body += text(22, 180, f"{activity_total} contributions · {activity_start} to {today}", 11)

    return {
        "overview.svg": card("GitHub overview", "Statistics for public original repositories and GitHub's contribution calendar.", overview, stamp + " · Public non-fork repositories"),
        "languages.svg": card("Languages in public code", "Top six languages by code bytes, not a measure of skill. Other languages remain part of the denominator.", language_body, stamp + " · Code bytes, not proficiency"),
        "activity.svg": card("Contribution activity", "The latest 26 calendar weeks of contributions shared by GitHub.", activity_body, stamp + " · GitHub contribution calendar"),
        "streak.svg": card("Contribution consistency", "Current and longest UTC streak inside the displayed 365-day window. Today may still be incomplete.", streak_body, stamp + " · 365-day window, not all-time"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--login", default="Shohruh5679")
    parser.add_argument("--snapshot", type=Path)
    args = parser.parse_args()
    pages = json.loads(args.snapshot.read_text(encoding="utf-8")) if args.snapshot else fetch_snapshot(args.login)
    today = datetime.now(timezone.utc).date()
    cards = build_cards(summarize(pages, today))
    target = ROOT / "assets"
    target.mkdir(exist_ok=True)
    # Build all cards first. API failures leave the committed snapshot untouched.
    for name, svg in cards.items():
        (target / name).write_text(svg, encoding="utf-8")
    print(f"Generated {len(cards)} cards from GitHub API data for {args.login} ({today} UTC)")


if __name__ == "__main__":
    main()
