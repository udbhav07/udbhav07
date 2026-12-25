"""Draws the README cards in assets/ from public GitHub data. Needs GITHUB_TOKEN."""
import base64
import json
import os
import textwrap
import urllib.request
import xml.etree.ElementTree as ET
from html import escape
from math import sqrt
from pathlib import Path

USER = "udbhav07"
TAGLINE = "Computer Science at IIT (ISM) Dhanbad, former Amazon SDE Intern"
# file name: (title, note, points, stack), shown two to a row
PROJECTS = {
    "foldrive": ("Foldrive", "PyPI package", [
        "Two-way sync between any local folder and any Google Drive folder from the command line, with auto-sync that can be scheduled per folder.",
        "Fault-tolerant, with atomic file writes and checkpointed progress, so an interrupted sync picks up safely on the next run.",
        "Customizable safety checks: choose a deletion policy for each side, set mass-delete limits and decide how conflicts are handled.",
    ], "Python, OAuth 2.0, Google Drive API, pytest"),
    "job-portal": ("Job Portal", "live", [
        "Full-stack hiring platform with separate job seeker and employer accounts.",
        "Job seekers search and filter jobs, save them, apply with their resume and track each application's status.",
        "Employers post jobs, review applicants and track hiring on a dashboard.",
        "Resumes are private to the applicant and the employers they applied to.",
    ], "React, Node.js, Express, MongoDB, Tailwind CSS"),
    "accessai": ("AccessAI", "live, team project", [
        "Fixes missing image descriptions, unlabelled form fields and low-contrast text on any public web page.",
        "Compares the original and fixed pages in a real browser to check that nothing broke.",
    ], "React, TypeScript, Flask, Playwright, Docker"),
    "one-stop-movie": ("One Stop Movie", "live", [
        "My first web project: movie search, watchlists, ratings and recommendations.",
    ], "JavaScript, Firebase, TMDB API"),
}
# falling stars above, behind and below the sun: name, scale, start, end
COMETS = [("edge-smart-space", 1, (480, 30), (740, 96)),
          ("MyPortfolio", 1.5, (100, 213), (780, 387)),
          ("campus-rickshaw-booking", 1, (60, 420), (420, 512))]
# file name: (label, fill, ink, icon drawn in a 20 x 20 box)
LINKS = {
    "resume": ("Resume", "#333", "#fff", '<path d="M4 1h8l4 4v14H4zM12 1v4h4M7 9h6M7 12h6M7 15h4"/>'),
    "portfolio": ("Portfolio", "#666", "#fff", '<circle cx="10" cy="10" r="8.5"/><ellipse cx="10" cy="10" rx="3.8" ry="8.5"/><path d="M1.5 10h17"/>'),
    "linkedin": ("LinkedIn", "#ddd", "#111", '<rect x="1.5" y="1.5" width="17" height="17" rx="3"/><path d="M6 9v6M6 5.5v.5M10 15V9M10 12c0-4 5-4 5 0v3"/>'),
    "email": ("me@udbhavsai.com", "#333", "#fff", '<rect x="1" y="4" width="18" height="13" rx="2"/><path d="M1.5 5.5l8.5 6 8.5-6"/>'),
}
EXPERIENCE = ["Built an event-driven analytics platform on AWS.",
              "Designed it to be fault-tolerant and easy to extend, so new metrics can be added with minimal code changes."]
EXPERIENCE_STACK = "TypeScript, Node.js, React, Lambda, EventBridge, SQS, DynamoDB, Bedrock, CDK"
SKILLS = {"Languages": "C++, JavaScript, TypeScript, SQL",
          "Web": "React, Node.js, Express, HTML",
          "Cloud and data": "AWS (Lambda, DynamoDB, EventBridge, SQS, CDK), MongoDB, Firebase"}
PAPER, INK, GREY, LINE = "#f5f5f5", "#111", "#595959", "#bbb"
ASSETS = Path(__file__).parent / "assets"
QUERY = """query($login: String!) { user(login: $login) {
  name avatarUrl(size: 200) followers { totalCount }
  repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
    totalCount nodes { stargazerCount } }
  contributionsCollection { contributionCalendar { totalContributions
    weeks { contributionDays { contributionCount date weekday } } } } } }"""

# (top, left, right) faces, from quiet days to busy ones
SHADES = [("#dcdcdc", "#b8b8b8", "#969696"), ("#adadad", "#878787", "#686868"),
          ("#747474", "#535353", "#3c3c3c"), ("#383838", "#1e1e1e", "#000")]


def fetch():
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"})
    with urllib.request.urlopen(request, timeout=30) as response:
        user = json.load(response)["data"]["user"]
    # GitHub blocks external images inside an SVG, so the photo is embedded.
    with urllib.request.urlopen(user["avatarUrl"], timeout=30) as response:
        photo = base64.b64encode(response.read()).decode()
        user["photo"] = f"data:{response.headers.get_content_type()};base64,{photo}"
    return user


def text(x, y, size, fill, content, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{escape(str(content))}</text>'


def card(width, height, label, body, css=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}" font-family="Helvetica,Arial,sans-serif">
<style>{css}
@media (prefers-reduced-motion:reduce){{.orbit,.comet{{animation-play-state:paused!important}}.wall,.roof,.count{{animation:none!important}}}}</style>
<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" fill="{PAPER}" stroke="{INK}"/>
{body}
</svg>
'''


def orbit(cx, cy, rx, ry, seconds, start, content):
    """Moves content around an ellipse, beginning start (0 to 1) of the way round."""
    path = f"M{cx + rx} {cy}A{rx} {ry} 0 1 1 {cx - rx} {cy}A{rx} {ry} 0 1 1 {cx + rx} {cy}"
    return (f'<g class="orbit" style="offset-path:path(\'{path}\');animation-duration:{seconds}s;'
            f'animation-delay:-{seconds * start:.1f}s">{content}</g>')


def header(user):
    cx, cy = 440, 300
    halo = f'stroke="{PAPER}" stroke-width="5" paint-order="stroke"'  # keeps names readable where they cross an orbit
    body = [text(30, 56, 34, INK, user["name"], 'font-weight="700"'),
            text(30, 84, 15, GREY, TAGLINE),
            text(850, 508, 12, GREY, "Everything moving here is one of my projects.", 'text-anchor="end"')]
    paths = [(130, 84), (215, 114), (300, 142), (385, 168)]
    for rx, ry in paths:
        body.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{LINE}"/>')
    for i, (name, scale, (x1, y1), (x2, y2)) in enumerate(COMETS):
        body.append(f'<g class="comet" style="--from:translate({x1}px,{y1}px);--to:translate({x2}px,{y2}px);animation-delay:{i - 3}s"><g transform="scale({scale})">'
                    f'<path d="M0 0l-70-18" stroke="{INK}"/><circle r="3" fill="{INK}"/>{text(9, -5, 12, INK, name, halo)}</g></g>')
    body += [f'<clipPath id="face"><circle cx="{cx}" cy="{cy}" r="38"/></clipPath>',
             f'<image href="{user["photo"]}" x="{cx - 38}" y="{cy - 38}" width="76" height="76" clip-path="url(#face)"/>',
             f'<circle cx="{cx}" cy="{cy}" r="39" fill="none" stroke="{INK}" stroke-width="2"/>']
    for i, ((title, *_), (rx, ry), fill) in enumerate(zip(PROJECTS.values(), paths, (INK, "#fff", "#888", "#ccc"))):
        size = 15 - i
        planet = (f'<circle r="{size}" fill="{fill}" stroke="{INK}" stroke-width="1.5"/>'
                  + text(0, size + 17, 13, INK, title, f'font-weight="700" text-anchor="middle" {halo}'))
        body.append(orbit(cx, cy, rx, ry, 30 + i * 14, (.12 + i * .29) % 1, planet))
    css = (".orbit{offset-rotate:0deg;animation:orbit linear infinite}"
           "@keyframes orbit{from{offset-distance:0%}to{offset-distance:100%}}"
           ".comet{opacity:0;animation:comet 10s linear infinite}"
           "@keyframes comet{0%{transform:var(--from);opacity:0}8%{opacity:1}60%{opacity:1}"
           "70%,100%{transform:var(--to);opacity:0}}")
    return card(880, 526, f"{user['name']}: {TAGLINE}. Projects: {', '.join(p[0] for p in PROJECTS.values())}", "\n".join(body), css)


def city(calendar):
    days = [(w, day["weekday"], day["contributionCount"])
            for w, week in enumerate(calendar["weeks"]) for day in week["contributionDays"]]
    counts = [count for _, _, count in days]
    busiest, active = max(counts), sum(count > 0 for count in counts)
    total = f"{calendar['totalContributions']:,}"
    body = [text(30, 62, 34, INK, total, 'font-weight="700"'),
            text(30, 86, 14, INK, "contributions in the last year"),
            text(30, 118, 14, GREY, f"{active} active days"),
            text(30, 138, 14, GREY, f"Busiest day: {busiest}")]
    # Back to front, so nearer buildings cover the ones behind them.
    for week, weekday, count in sorted(days, key=lambda day: day[0] + day[1]):
        x, y = 320 + (week - weekday) * 10, 62 + (week + weekday) * 5.6
        if not count:
            body.append(f'<path d="M{x} {y:.1f}l9 5-9 5-9-5z" fill="#fff" stroke="{LINE}"/>')
            continue
        share = sqrt(count / busiest)
        tall = 8 + 72 * share
        top, left, right = SHADES[min(3, int(share * 4))]
        wall = f'<rect class="wall" y="-{tall:.1f}" width="9" height="{tall:.1f}"'
        body.append(f'<g style="--tall:{tall:.1f}px;--wait:{week * .04:.2f}s">'
                    f'<g transform="matrix(1 .5556 0 1 {x - 9} {y + 5:.1f})">{wall} fill="{left}"/></g>'
                    f'<g transform="matrix(1 -.5556 0 1 {x} {y + 10:.1f})">{wall} fill="{right}"/></g>'
                    f'<path class="roof" d="M{x} {y - tall:.1f}l9 5-9 5-9-5z" fill="{top}"/></g>')
    # Walls stretch and roofs lift on the same timing, so each building stays in one piece.
    css = (".wall,.roof{animation:7s ease-out var(--wait) infinite both}.wall{animation-name:wall}.roof{animation-name:roof}"
           "@keyframes wall{0%,100%{transform:scaleY(0)}24%,93%{transform:none}}"
           "@keyframes roof{0%,100%{transform:translateY(var(--tall))}24%,93%{transform:none}}")
    return card(880, 430, f"{total} contributions in the last year, {active} active days, busiest day {busiest}",
                "\n".join(body), css)


def count_up(value):
    """Numbers to show on the way from 0 to value, slowing towards the end."""
    if value <= 40:
        return list(range(value + 1))
    return [round(value * (1 - (1 - i / 40) ** 2)) for i in range(41)]


def counter(name, x, y, size, color, values, seconds, extra=""):
    """CSS and shapes for a number that counts through values, then holds until the 7 second loop restarts."""
    # SVG images cannot run scripts, so a strip of numbers steps past a small window.
    steps = len(values) - 1
    end = f"transform:translateY(-{50 * steps}px)"
    css = (f"#{name}{{{end};animation:{name} 7s infinite}}@keyframes {name}{{0%{{transform:none;"
           f"animation-timing-function:steps({max(1, steps)})}}{seconds / .07:.0f}%,100%{{{end}}}}}")
    shapes = (f'<clipPath id="{name}-window"><rect x="{x - 90}" y="{y - 32}" width="270" height="42"/></clipPath>'
              f'<g clip-path="url(#{name}-window)"><g id="{name}" class="count">'
              + "".join(text(x, y + 50 * row, size, color, value, f'font-weight="700" {extra}') for row, value in enumerate(values))
              + "</g></g>")
    return css, shapes


def stats(numbers):
    body, css = [], []
    for i, ((name, value), seconds) in enumerate(zip(numbers.items(), (2.5, 4.5, 3.5, 1.7))):
        x = 30 + i * 215
        count_css, count = counter(f"n{i}", x, 60, 34, INK, [f"{n:,}" for n in count_up(value)], seconds)
        css.append(count_css)
        body += [count, text(x, 86, 14, GREY, name)]
    return card(880, 112, ", ".join(f"{name}: {value}" for name, value in numbers.items()), "\n".join(body), "".join(css))


def button(label, color, ink, icon):
    """Flat, square badge. textLength keeps the label inside whatever font the viewer has."""
    span = round(len(label) * 10.6)
    width = span + 54
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="36" viewBox="0 0 {width} 36" role="img" aria-label="{label}">'
            f'<rect width="{width}" height="36" fill="{color}"/>'
            f'<g transform="translate(13 10) scale(.8)" fill="none" stroke="{ink}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{icon}</g>'
            f'<text x="39" y="22.5" font-family="Verdana,\'DejaVu Sans\',Arial,sans-serif" font-size="12" font-weight="700" fill="{ink}" textLength="{span}">{label.upper()}</text></svg>\n')


def experience():
    body = [text(30, 48, 26, INK, "Amazon", 'font-weight="700"'),
            text(850, 48, 14, GREY, "May to July 2026, Hyderabad", 'text-anchor="end"'),
            text(30, 73, 15, INK, "Software Development Engineer Intern")]
    for i, point in enumerate(EXPERIENCE):
        y = 110 + i * 25
        body += [f'<circle cx="33" cy="{y - 5}" r="2.5" fill="{INK}"/>', text(46, y, 15, INK, point)]
    body.append(text(30, 172, 13, GREY, EXPERIENCE_STACK))
    return card(880, 196, f"Amazon, Software Development Engineer Intern: {' '.join(EXPERIENCE)}", "\n".join(body))


def skills():
    body = []
    for row, (group, names) in enumerate(SKILLS.items()):
        y = 38 + row * 44
        body += [text(30, y, 15, INK, group, 'font-weight="700"'), text(200, y, 15, INK, names)]
        if row:
            body.append(f'<path d="M30 {y - 27}h820" stroke="{LINE}"/>')
    return card(880, 150, "Skills: " + ". ".join(f"{group}: {names}" for group, names in SKILLS.items()), "\n".join(body))


def achievements():
    results = [("9.14", "CGPA", "out of 10"), ("2319", "JEE Advanced", "All India Rank"),
               ("1560", "JEE Main", "All India Rank"), ("3rd", "Agglomeration", "institute hackathon"),
               ("400+", "Problems solved", "LeetCode, Codeforces")]
    body = [text(30, 44, 18, INK, "B.Tech in Computer Science and Engineering, IIT (ISM) Dhanbad", 'font-weight="700"'),
            f'<path d="M30 64h820" stroke="{LINE}"/>']
    for i, (value, title, note) in enumerate(results):
        x = 30 + i * 168
        body += [text(x, 108, 30, INK, value, 'font-weight="700"'), text(x, 132, 14, INK, title), text(x, 151, 13, GREY, note)]
    return card(880, 176, "Achievements: " + ", ".join(f"{title} {value}, {note}" for value, title, note in results), "\n".join(body))


def project(title, note, points, stack, rows):
    height = 112 + rows * 19
    body = [text(24, 42, 21, INK, title, 'font-weight="700"'),
            text(406, 42, 13, GREY, note, 'text-anchor="end"')]
    y = 74
    for point in points:
        body.append(f'<circle cx="27" cy="{y - 5}" r="2.5" fill="{INK}"/>')
        for line in wrap(point):
            body.append(text(39, y, 13.5, INK, line))
            y += 19
    body.append(text(24, height - 20, 12.5, GREY, stack))
    return card(430, height, f"{title} ({note}): {' '.join(points)} {stack}", "\n".join(body))


def wrap(point):
    return textwrap.wrap(point, 54)


def main():
    user = fetch()
    calendar = user["contributionsCollection"]["contributionCalendar"]
    repos = user["repositories"]
    stars = sum(repo["stargazerCount"] for repo in repos["nodes"])
    cards = {"header": header(user), "city": city(calendar),
             "stats": stats({"Stars": stars, "Contributions": calendar["totalContributions"],
                             "Repos": repos["totalCount"], "Followers": user["followers"]["totalCount"]})}
    cards |= {"experience": experience(), "skills": skills(), "achievements": achievements()}
    for name, link in LINKS.items():
        cards[f"link-{name}"] = button(*link)
    names = list(PROJECTS)
    for pair in (names[:2], names[2:]):
        rows = max(sum(len(wrap(point)) for point in PROJECTS[name][2]) for name in pair)
        for name in pair:
            cards[name] = project(*PROJECTS[name], rows)
    for svg in cards.values():
        ET.fromstring(svg)  # fail before overwriting a good card with a broken one
    ASSETS.mkdir(exist_ok=True)
    for name, svg in cards.items():
        (ASSETS / f"{name}.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
