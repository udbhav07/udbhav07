"""Draws the README cards in assets/ from public GitHub data. Needs GITHUB_TOKEN."""
import base64
import json
import os
import random
import textwrap
import urllib.request
import xml.etree.ElementTree as ET
from html import escape
from math import sqrt
from pathlib import Path

USER = "udbhav07"
TAGLINE = "Computer Science at IIT (ISM) Dhanbad, former Amazon SDE Intern"
# file name: (title, note, planet colour, points, stack), shown two to a row
PROJECTS = {
    "foldrive": ("Foldrive", "PyPI package", "#4b9cd3", [
        "Two-way sync between any local folder and any Google Drive folder from the command line, with auto-sync that can be scheduled per folder.",
        "Fault-tolerant, with atomic file writes and checkpointed progress, so an interrupted sync picks up safely on the next run.",
        "Customizable safety checks: choose a deletion policy for each side, set mass-delete limits and decide how conflicts are handled.",
    ], "Python, OAuth 2.0, Google Drive API, pytest"),
    "job-portal": ("Job Portal", "live", "#f5d547", [
        "Full-stack hiring platform with separate job seeker and employer accounts.",
        "Job seekers search and filter jobs, save them, apply with their resume and track each application's status.",
        "Employers post jobs, review applicants and track hiring on a dashboard.",
        "Resumes are private to the applicant and the employers they applied to.",
    ], "React, Node.js, Express, MongoDB, Tailwind CSS"),
    "accessai": ("AccessAI", "live, team project", "#a78bfa", [
        "Fixes missing image descriptions, unlabelled form fields and low-contrast text on any public web page.",
        "Compares the original and fixed pages in a real browser to check that nothing broke.",
    ], "React, TypeScript, Flask, Playwright, Docker"),
    "one-stop-movie": ("One Stop Movie", "live", "#fb923c", [
        "My first web project: movie search, watchlists, ratings and recommendations.",
    ], "JavaScript, Firebase, TMDB API"),
}
# falling stars above, behind and below the sun: name, scale, start, end
COMETS = [("edge-smart-space", 1, (480, 30), (740, 96)),
          ("MyPortfolio", 1.5, (100, 213), (780, 387)),
          ("campus-rickshaw-booking", 1, (60, 420), (420, 512))]
# file name: (label, accent colour, icon drawn in a 20 x 20 box)
LINKS = {
    "resume": ("Resume", "#ffd166", '<path d="M4 1h8l4 4v14H4zM12 1v4h4M7 9h6M7 12h6M7 15h4"/>'),
    "portfolio": ("Portfolio", "#2dd4bf", '<circle cx="10" cy="10" r="8.5"/><ellipse cx="10" cy="10" rx="3.8" ry="8.5"/><path d="M1.5 10h17"/>'),
    "linkedin": ("LinkedIn", "#60a5fa", '<rect x="1.5" y="1.5" width="17" height="17" rx="3"/><path d="M6 9v6M6 5.5v.5M10 15V9M10 12c0-4 5-4 5 0v3"/>'),
    "email": ("me@udbhavsai.com", "#f472b6", '<rect x="1" y="4" width="18" height="13" rx="2"/><path d="M1.5 5.5l8.5 6 8.5-6"/>'),
}
EXPERIENCE = ["Built an event-driven analytics platform on AWS.",
              "Designed it to be fault-tolerant and easy to extend, so new metrics can be added with minimal code changes."]
EXPERIENCE_STACK = ["TypeScript", "Node.js", "React", "Lambda", "EventBridge", "SQS", "DynamoDB", "Bedrock", "CDK"]
SKILLS = {"LANGUAGES": ("#4b9cd3", ["C++", "JavaScript", "TypeScript", "SQL"]),
          "WEB": ("#f5d547", ["React", "Node.js", "Express", "HTML"]),
          "CLOUD AND DATA": ("#a78bfa", ["AWS", "Lambda", "DynamoDB", "EventBridge", "SQS", "CDK", "MongoDB", "Firebase"])}
ASSETS = Path(__file__).parent / "assets"
QUERY = """query($login: String!) { user(login: $login) {
  name avatarUrl(size: 200) followers { totalCount }
  repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
    totalCount nodes { stargazerCount } }
  contributionsCollection { contributionCalendar { totalContributions
    weeks { contributionDays { contributionCount date weekday } } } } } }"""

# (top, left, right) faces, from quiet days to busy ones
SHADES = [("#1f9e8c", "#157566", "#0f574c"), ("#2cc4ad", "#1d8f7e", "#146a5d"),
          ("#5eead4", "#2fb8a3", "#1f8576"), ("#b5f7ea", "#6fd3c3", "#469f91")]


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


def card(height, label, body, css):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="{height}" viewBox="0 0 880 {height}" role="img" aria-label="{escape(label)}" font-family="'Segoe UI',Helvetica,Arial,sans-serif">
<style>{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<defs>
<linearGradient id="bg" x2="1" y2="1"><stop stop-color="#0b3b38"/><stop offset=".5" stop-color="#14504b"/><stop offset="1" stop-color="#0a302f"/></linearGradient>
<radialGradient id="teal"><stop stop-color="#1fa88f" stop-opacity=".6"/><stop offset="1" stop-color="#1fa88f" stop-opacity="0"/></radialGradient>
<radialGradient id="blue"><stop stop-color="#3468c9" stop-opacity=".55"/><stop offset="1" stop-color="#3468c9" stop-opacity="0"/></radialGradient>
<clipPath id="edge"><rect width="880" height="{height}" rx="20"/></clipPath>
</defs>
<g clip-path="url(#edge)"><rect width="880" height="{height}" fill="url(#bg)"/>
<ellipse cx="200" cy="0" rx="260" ry="110" fill="url(#teal)"/><ellipse cx="640" cy="{height}" rx="280" ry="100" fill="url(#blue)"/></g>
<rect x="1" y="1" width="878" height="{height - 2}" rx="19" fill="none" stroke="#2c8f80" stroke-width="1.5"/>
{body}
</svg>
'''


def panel(x, y, width, height, radius=18):
    return (f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" '
            'fill="#07191a" fill-opacity=".72" stroke="#2c8f80"/>')


def sky(width, height, label, body, css=""):
    rng = random.Random(label)  # same stars every run, so an unchanged card makes no commit
    stars = "".join(
        f'<circle cx="{rng.randrange(8, width - 8)}" cy="{rng.randrange(8, height - 8)}" r="{rng.choice([.6, .8, 1.2])}" '
        f'class="star" style="animation-delay:-{rng.randrange(40) / 10}s"/>' for _ in range(width * height // 4500))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}" font-family="'Segoe UI',Helvetica,Arial,sans-serif">
<style>
.star{{fill:#fff;opacity:.6;animation:twinkle 4s ease-in-out infinite}}
.orbit{{offset-rotate:0deg;animation:orbit linear infinite}}
@keyframes twinkle{{50%{{opacity:.15}}}}
@keyframes orbit{{from{{offset-distance:0%}}to{{offset-distance:100%}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation-play-state:paused!important}}.count{{animation:none!important}}}}
</style>
<defs><linearGradient id="night" x2="1" y2="1"><stop stop-color="#0b1026"/><stop offset="1" stop-color="#03050d"/></linearGradient>
<radialGradient id="glow"><stop stop-color="#ffc94d" stop-opacity=".75"/><stop offset="1" stop-color="#ffc94d" stop-opacity="0"/></radialGradient></defs>
<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="16" fill="url(#night)" stroke="#232b4d"/>
{stars}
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
    body = [text(30, 46, 13, "#ffd166", f"SOLAR SYSTEM / @{USER.upper()}", 'font-family="monospace" letter-spacing="2"'),
            text(30, 84, 34, "#fff", user["name"], 'font-weight="700"'),
            text(30, 109, 15, "#b8c1e0", TAGLINE),
            text(850, 508, 11, "#8d97bb", "planets and comets = my projects", 'font-family="monospace" text-anchor="end"')]
    for i, (name, scale, (x1, y1), (x2, y2)) in enumerate(COMETS):
        body.append(f'<g class="comet" style="--from:translate({x1}px,{y1}px);--to:translate({x2}px,{y2}px);animation-delay:{i - 3}s"><g transform="scale({scale})">'
                    '<path d="M0 0l-70-18" stroke="#fff" stroke-opacity=".5" stroke-width="1.5"/>'
                    f'<circle r="3" fill="#fff"/>{text(9, -5, 12, "#dfe5ff", name, 'font-family="monospace"')}</g></g>')
    paths = [(130, 84), (215, 114), (300, 142), (385, 168)]
    for rx, ry in paths:
        body.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="#5a6593" stroke-opacity=".6" stroke-dasharray="2 5"/>')
    body += [f'<circle cx="{cx}" cy="{cy}" r="92" fill="url(#glow)"/>',
             f'<clipPath id="face"><circle cx="{cx}" cy="{cy}" r="38"/></clipPath>',
             f'<image href="{user["photo"]}" x="{cx - 38}" y="{cy - 38}" width="76" height="76" clip-path="url(#face)"/>',
             f'<circle cx="{cx}" cy="{cy}" r="39" fill="none" stroke="#ffc94d" stroke-width="3"/>']
    for i, ((title, _, color, _, _), (rx, ry)) in enumerate(zip(PROJECTS.values(), paths)):
        size = 15 - i
        planet = (f'<circle r="{size}" fill="{color}"/><circle cx="{-size * .3:.1f}" cy="{-size * .3:.1f}" r="{size * .45:.1f}" fill="#fff" fill-opacity=".25"/>'
                  + orbit(0, 0, size + 9, size + 4, 6 + i, 0, '<circle r="2.2" fill="#fff"/>')
                  + text(0, size + 19, 13, "#fff", title, 'font-weight="600" text-anchor="middle"'))
        body.append(orbit(cx, cy, rx, ry, 30 + i * 14, (.12 + i * .29) % 1, planet))
    css = (".comet{opacity:0;animation:comet 10s linear infinite}"
           "@keyframes comet{0%{transform:var(--from);opacity:0}8%{opacity:1}60%{opacity:1}"
           "70%,100%{transform:var(--to);opacity:0}}")
    return sky(880, 526, f"{user['name']}: {TAGLINE}. Projects: {', '.join(p[0] for p in PROJECTS.values())}", "\n".join(body), css)


def city(calendar):
    days = [(w, day["weekday"], day["contributionCount"])
            for w, week in enumerate(calendar["weeks"]) for day in week["contributionDays"]]
    counts = [count for _, _, count in days]
    busiest, active = max(counts), sum(count > 0 for count in counts)
    total = f"{calendar['totalContributions']:,}"
    body = [text(36, 54, 13, "#5eead4", "CONTRIBUTION CITY", 'font-family="monospace" letter-spacing="2"'),
            text(36, 90, 32, "#d5fff6", total, 'font-weight="700"'),
            text(36, 113, 13, "#5eead4", "contributions in the last year", 'font-weight="600"'),
            text(36, 146, 13, "#5eead4", f"{active} active days", 'font-weight="600"'),
            text(36, 167, 13, "#5eead4", f"Busiest day: {busiest}", 'font-weight="600"'),
            text(36, 396, 13, "#5eead4", f"@{USER}", 'font-family="monospace"')]
    # Back to front, so nearer buildings cover the ones behind them.
    for week, weekday, count in sorted(days, key=lambda day: day[0] + day[1]):
        x, y = 320 + (week - weekday) * 10, 62 + (week + weekday) * 5.6
        if not count:
            body.append(f'<path d="M{x} {y:.1f}l9 5-9 5-9-5z" fill="#0a302f" stroke="#2c8f80" stroke-opacity=".6"/>')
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
    return card(430, f"{total} contributions in the last year, {active} active days, busiest day {busiest}",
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
    body, css = [panel(26, 26, 828, 158)], []
    largest = max(max(numbers.values()), 1)
    styles = [("#2dd4bf", 2.5), ("#a78bfa", 4.5), ("#60a5fa", 3.5), ("#22d3ee", 1.7)]
    for i, ((name, value), (color, seconds)) in enumerate(zip(numbers.items(), styles)):
        x = 44 + i * 201
        count_css, count = counter(f"n{i}", x + 22, 118, 34, color, [f"{n:,}" for n in count_up(value)], seconds)
        css.append(count_css + f"#b{i}{{transform-origin:{x + 22}px 0;animation:b{i} 7s linear infinite}}"
                   f"@keyframes b{i}{{0%{{transform:scaleX(0)}}{seconds / .07:.0f}%,100%{{transform:none}}}}")
        body += [panel(x, 44, 189, 122),
                 text(x + 22, 76, 13, "#5eead4", name, 'font-weight="600" letter-spacing="1"'), count,
                 f'<rect x="{x + 22}" y="138" width="145" height="7" rx="3.5" fill="#fff" fill-opacity=".1"/>',
                 f'<rect id="b{i}" x="{x + 22}" y="138" width="{max(7, 145 * value / largest):.0f}" height="7" rx="3.5" fill="{color}"/>']
    return card(210, ", ".join(f"{name}: {value}" for name, value in numbers.items()), "\n".join(body), "".join(css))


def button(label, color, icon, wait):
    body = (f'<clipPath id="edge"><rect width="190" height="46" rx="16"/></clipPath>'
            f'<rect x="1" y="1" width="188" height="44" rx="15" fill="{color}" fill-opacity=".12" stroke="{color}" stroke-width="1.5"/>'
            f'<g transform="translate(14 13)" fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{icon}</g>'
            + text(44, 28, 14, "#fff", label, 'font-weight="600"')
            + f'<g clip-path="url(#edge)"><path class="sheen" style="animation-delay:{wait}s" d="M0 0h26l-16 46h-26z" fill="#fff" fill-opacity=".22"/></g>')
    css = (".sheen{transform:translateX(-40px);animation:sheen 5s ease-in-out infinite both}"
           "@keyframes sheen{0%{transform:translateX(-40px)}30%,100%{transform:translateX(230px)}}")
    return sky(190, 46, label, body, css)


def experience():
    body = [text(30, 42, 12, "#ffd166", "MISSION LOG / MAY TO JULY 2026 / HYDERABAD", 'font-family="monospace" letter-spacing="1"'),
            text(30, 80, 28, "#fff", "Amazon", 'font-weight="700"'),
            text(30, 104, 15, "#b8c1e0", "Software Development Engineer Intern"),
            '<rect x="570" y="26" width="168" height="26" rx="13" fill="#22c55e" fill-opacity=".14" stroke="#22c55e"/>'
            '<circle class="pulse" cx="588" cy="39" r="4.5" fill="#22c55e"/>',
            text(600, 43, 11, "#4ade80", "MISSION COMPLETE", 'font-family="monospace" font-weight="700" letter-spacing="1"'),
            # a satellite circling its planet
            '<circle cx="800" cy="72" r="22" fill="#fb923c"/><circle cx="793" cy="65" r="10" fill="#fff" fill-opacity=".2"/>'
            '<ellipse cx="800" cy="72" rx="46" ry="18" fill="none" stroke="#b8c1e0" stroke-opacity=".5" stroke-dasharray="2 4"/>',
            orbit(800, 72, 46, 18, 9, 0, '<path d="M-10-2.5h6v5h-6zM4-2.5h6v5h-6z" fill="#60a5fa"/><rect x="-3" y="-4" width="6" height="8" fill="#fff"/>')]
    for i, point in enumerate(EXPERIENCE):
        body += [f'<circle cx="35" cy="{135 + i * 26}" r="3" fill="#fb923c"/>', text(48, 140 + i * 26, 15, "#dfe5ff", point)]
    x = 30
    for i, tech in enumerate(EXPERIENCE_STACK):
        width = len(tech) * 7 + 24
        body += [f'<rect class="chip" style="animation-delay:{i * .5}s" x="{x}" y="188" width="{width}" height="28" rx="14" fill="#60a5fa" fill-opacity=".1" stroke="#60a5fa"/>',
                 text(x + width / 2, 206, 12, "#dfe5ff", tech, 'font-family="monospace" text-anchor="middle"')]
        x += width + 8
    css = (".pulse{animation:pulse 1.6s ease-in-out infinite}@keyframes pulse{50%{opacity:.25}}"
           ".chip{animation:chip 5s infinite}@keyframes chip{0%,24%,100%{fill-opacity:.1}10%{fill-opacity:.6}}")
    return sky(880, 238, f"Amazon, Software Development Engineer Intern: {' '.join(EXPERIENCE)}", "\n".join(body), css)


def skills():
    body = []
    for row, (group, (color, names)) in enumerate(SKILLS.items()):
        top = 48 + row * 84
        gap = min(150, 610 / (len(names) - 1))
        points = [(205 + i * gap, top + (i % 2) * 20) for i in range(len(names))]
        line = f'd="M{"L".join(f"{x:.0f} {y}" for x, y in points)}" fill="none" stroke="{color}" pathLength="100"'
        body += [text(30, top + 14, 12, color, group, 'font-family="monospace" font-weight="700" letter-spacing="1"'),
                 f'<path {line} stroke-opacity=".35"/>',
                 f'<path {line} class="flow" style="animation-delay:-{row * 1.5}s" stroke-width="2.5" stroke-dasharray="8 92"/>']
        for i, ((x, y), name) in enumerate(zip(points, names)):
            body += [f'<circle class="halo" style="animation-delay:{i * .4}s" cx="{x:.0f}" cy="{y}" r="11" fill="{color}"/>',
                     f'<circle cx="{x:.0f}" cy="{y}" r="5" fill="#fff"/>',
                     text(f"{x:.0f}", y + 27, 13, "#fff", name, 'font-weight="600" text-anchor="middle"')]
    css = (".flow{animation:flow 5s linear infinite}@keyframes flow{from{stroke-dashoffset:8}to{stroke-dashoffset:-92}}"
           ".halo{fill-opacity:.2;animation:halo 3.2s ease-in-out infinite}@keyframes halo{50%{fill-opacity:.65}}")
    return sky(880, 282, "Skills: " + ", ".join(name for _, names in SKILLS.values() for name in names), "\n".join(body), css)


def achievements():
    medals = [([f"{n / 100:.2f}" for n in count_up(914)], "CGPA", "out of 10"),
              (count_up(2319), "JEE Advanced", "All India Rank"),
              (count_up(1560), "JEE Main", "All India Rank"),
              (["3rd"], "Agglomeration", "institute hackathon"),
              ([f"{n}+" for n in count_up(400)], "Problems solved", "LeetCode, Codeforces")]
    body = [text(30, 40, 12, "#ffd166", "HALL OF FAME", 'font-family="monospace" letter-spacing="2"'),
            text(30, 68, 19, "#fff", "B.Tech in Computer Science and Engineering, IIT (ISM) Dhanbad", 'font-weight="700"')]
    css = [".ring{animation:ring 7s linear infinite}@keyframes ring{from{stroke-dashoffset:0}to{stroke-dashoffset:-100}}"]
    for i, (values, title, note) in enumerate(medals):
        x = 100 + i * 170
        count_css, count = counter(f"m{i}", x, 157, 24, "#ffd166", values, 1.8 + i * .5, 'text-anchor="middle"')
        css.append(count_css)
        body += [f'<circle cx="{x}" cy="149" r="50" fill="#ffd166" fill-opacity=".08"/>'
                 f'<circle cx="{x}" cy="149" r="43" fill="#0b1026" stroke="#ffd166" stroke-opacity=".45" stroke-width="3"/>'
                 f'<circle class="ring" cx="{x}" cy="149" r="43" fill="none" stroke="#fff3c4" stroke-width="3" pathLength="100" stroke-dasharray="14 86" stroke-linecap="round"/>',
                 count, text(x, 222, 14, "#fff", title, 'font-weight="600" text-anchor="middle"'),
                 text(x, 241, 12, "#9aa6d1", note, 'text-anchor="middle"')]
    return sky(880, 264, "Achievements: " + ", ".join(f"{title} {values[-1]}, {note}" for values, title, note in medals), "\n".join(body), "".join(css))


def project(number, title, note, color, points, stack, rows):
    height = 144 + rows * 19
    body = [text(24, 36, 12, "#ffd166", f"PLANET {number:02} / {note}", 'font-family="monospace" letter-spacing="1"'),
            text(24, 66, 21, "#fff", title, 'font-weight="700"'),
            f'<circle cx="380" cy="48" r="13" fill="{color}"/><circle cx="376" cy="44" r="6" fill="#fff" fill-opacity=".25"/>'
            '<ellipse cx="380" cy="48" rx="25" ry="8" fill="none" stroke="#b8c1e0" stroke-opacity=".6"/>',
            orbit(380, 48, 25, 8, 7, number / 5, '<circle r="2.5" fill="#fff"/>')]
    y = 98
    for point in points:
        body.append(f'<circle cx="28" cy="{y - 5}" r="2.5" fill="{color}"/>')
        for line in wrap(point):
            body.append(text(39, y, 13.5, "#dfe5ff", line))
            y += 19
    body.append(text(24, height - 22, 12, "#9aa6d1", stack, 'font-family="monospace"'))
    return sky(430, height, f"{title} ({note}): {' '.join(points)} {stack}", "\n".join(body))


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
    for i, (name, link) in enumerate(LINKS.items()):
        cards[f"link-{name}"] = button(*link, i * .4)
    names = list(PROJECTS)
    for pair in (names[:2], names[2:]):
        rows = max(sum(len(wrap(point)) for point in PROJECTS[name][3]) for name in pair)
        for name in pair:
            cards[name] = project(names.index(name) + 1, *PROJECTS[name], rows)
    for svg in cards.values():
        ET.fromstring(svg)  # fail before overwriting a good card with a broken one
    ASSETS.mkdir(exist_ok=True)
    for name, svg in cards.items():
        (ASSETS / f"{name}.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
