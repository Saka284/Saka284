"""Build assets/card-{dark,light}.svg from assets/ascii.txt and live GitHub stats."""
import datetime as dt
import json
import os
import pathlib
import urllib.request
from html import escape

USER = "Saka284"
ROOT = pathlib.Path(__file__).resolve().parents[2]
WIDTH = 62  # characters in the info column


def api(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-card"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    request = urllib.request.Request("https://api.github.com/" + path, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def uptime(since):
    today = dt.date.today()
    months = (today.year - since.year) * 12 + today.month - since.month - (today.day < since.day)
    year, month = divmod(since.month - 1 + months, 12)
    days = (today - since.replace(year=since.year + year, month=month + 1, day=min(since.day, 28))).days
    plural = lambda n, word: f"{n} {word}{'' if n == 1 else 's'}"
    return ", ".join([plural(months // 12, "year"), plural(months % 12, "month"), plural(days, "day")])


user = api(f"users/{USER}")
repos = api(f"users/{USER}/repos?per_page=100")
stars = sum(r["stargazers_count"] for r in repos)
commits = api(f"search/commits?q=author:{USER}+is:public&per_page=1")["total_count"]

rows = [
    ("title", "saka@github"),
    ("OS", "Linux (Fedora)"),
    ("Uptime.GitHub", uptime(dt.date.fromisoformat(user["created_at"][:10]))),
    ("Host", "Politeknik Negeri Semarang"),
    ("Kernel", "Software Engineer"),
    ("IDE", "VS Code"),
    None,
    ("Languages.Programming", "PHP, JavaScript, Python, SQL"),
    ("Frameworks.Backend", "Laravel, Django, Flask, Streamlit"),
    ("Frameworks.Frontend", "React, Vue.js, Tailwind, Bootstrap"),
    ("Databases", "MySQL, Firebase"),
    ("Integrations", "Midtrans, REST API, GraphQL, MQTT"),
    ("Tools", "Git, Docker, VPS, WordPress"),
    ("Languages.Real", "Indonesian, English"),
    ("title", "- Contact"),
    ("Portfolio", "sakawijaya.vercel.app"),
    ("Email", "saka31.sw@gmail.com"),
    ("LinkedIn", "saka-wijaya-115007148"),
    ("Instagram", "@sakawijaya284"),
    ("title", "- GitHub Stats"),
    ("Repos", str(user["public_repos"])),
    ("Stars", str(stars)),
    ("Followers", str(user["followers"])),
    ("Commits", str(commits)),
]

THEMES = {
    "dark": dict(bg="#161b22", text="#c9d1d9", key="#ffa657", value="#a5d6ff", dim="#616e7f"),
    "light": dict(bg="#f6f8fa", text="#24292f", key="#953800", value="#0a3069", dim="#8c959f"),
}

art = (ROOT / "assets/ascii.txt").read_text().splitlines()
if THEMES:
    height = max(int(len(art) * 8.4), len(rows) * 20) + 40

for name, c in THEMES.items():
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="985" height="{height}" viewBox="0 0 985 {height}" '
        "font-family=\"Consolas,'DejaVu Sans Mono',Menlo,monospace\">",
        f'<rect width="985" height="{height}" rx="15" fill="{c["bg"]}"/>',
    ]
    ramp = art
    if name == "light":  # dark ink on light paper: invert the density
        chars = " .:-=+*#%@"
        flip = str.maketrans(chars[1:], chars[1:][::-1])
        ramp = [line.translate(flip) for line in art]
    top = (height - int(len(art) * 8.4)) // 2 + 7
    for i, line in enumerate(ramp):
        if line:
            out.append(f'<text x="15" y="{top + i * 8.4:.1f}" font-size="7" fill="{c["text"]}" '
                       f'xml:space="preserve" textLength="{len(line) * 4}">{escape(line)}</text>')
    top = (height - len(rows) * 20) // 2 + 15
    for i, row in enumerate(rows):
        if row is None:
            continue
        key, value = row
        start = f'<text x="438" y="{top + i * 20}" font-size="14" xml:space="preserve" textLength="{WIDTH * 8.4:.0f}" '
        if key == "title":
            rule = "─" * (WIDTH - len(value) - 1)
            out.append(f'{start}fill="{c["text"]}">{escape(value)} <tspan fill="{c["dim"]}">{rule}</tspan></text>')
        else:
            dots = "." * (WIDTH - len(key) - len(value) - 5)
            out.append(f'{start}fill="{c["dim"]}">· <tspan fill="{c["key"]}">{escape(key)}</tspan>:'
                       f'{dots} <tspan fill="{c["value"]}">{escape(value)}</tspan></text>')
    out.append("</svg>")
    (ROOT / f"assets/card-{name}.svg").write_text("\n".join(out) + "\n")
