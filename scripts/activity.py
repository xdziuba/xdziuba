"""Render assets/activity.svg from the GitHub GraphQL API. Stdlib only; needs GITHUB_TOKEN."""
import base64, datetime as dt, json, os, sys, urllib.request
from pathlib import Path

LOGIN = "xdziuba"
ROOT = Path(__file__).resolve().parent.parent
# Static poetry site: its HTML bytes would outweigh every other repo combined.
SKIP_REPOS = {"PanTadeusz"}
LANG_COLORS = ["#7cffc4", "#d4d4d8", "#a1a1a8", "#75757d", "#55555c", "#3a3a40"]

QUERY = """query($login: String!) { user(login: $login) {
  contributionsCollection { contributionCalendar { totalContributions
    weeks { contributionDays { date contributionCount } } } }
  repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
    totalCount nodes { name languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
      edges { size node { name } } } } } } }"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-activity"},
    )
    body = json.load(urllib.request.urlopen(req, timeout=30))
    if "errors" in body:
        sys.exit(f"GraphQL error: {body['errors']}")
    return body["data"]["user"]


def stats(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
    weeks = [(w["contributionDays"][0]["date"], sum(d["contributionCount"] for d in w["contributionDays"])) for w in cal["weeks"]]
    langs = {}
    for repo in user["repositories"]["nodes"]:
        if repo["name"] in SKIP_REPOS:
            continue
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    return {
        "total": cal["totalContributions"],
        "active": sum(1 for c in days if c),
        "repos": user["repositories"]["totalCount"],
        "weeks": weeks,
        "langs": sorted(langs.items(), key=lambda kv: -kv[1]),
    }


def render(s, today):
    W, X0, X1, Y0, Y1 = 880, 48, 832, 92, 196
    weeks = s["weeks"]
    peak = max(c for _, c in weeks) or 1
    step = (X1 - X0) / (len(weeks) - 1)
    pts = [(X0 + i * step, Y1 - c / peak * (Y1 - Y0)) for i, (_, c) in enumerate(weeks)]
    line = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    area = f"{line} L{X1} {Y1} L{X0} {Y1} Z"
    pi = max(range(len(weeks)), key=lambda i: weeks[i][1])
    px, py = pts[pi]

    months, seen = [], set()
    for i, (d, _) in enumerate(weeks):
        m = d[:7]
        if m not in seen and int(d[8:]) <= 7 and i > 0:
            seen.add(m)
            months.append(f'<text x="{X0 + i * step:.1f}" y="222">{dt.date.fromisoformat(d).strftime("%b").upper()}</text>')

    figures = [(s["total"], "contributions"), (s["active"], "active days"), (len(s["langs"]), "languages"), (s["repos"], "public repos")]
    fig_svg = "\n".join(
        f'<g class="fig" style="animation-delay:{.5 + i * .12:.2f}s"><text x="{X0 + i * 196}" y="290" class="big">{v}</text>'
        f'<text x="{X0 + i * 196}" y="312" class="lbl">{label.upper()}</text></g>'
        for i, (v, label) in enumerate(figures)
    )

    total = sum(b for _, b in s["langs"]) or 1
    top = s["langs"][:5]
    rest = total - sum(b for _, b in top)
    parts = top + ([("Other", rest)] if rest / total > 0.005 else [])
    bar, legend, x, lx = [], [], X0, X0
    usable = X1 - X0 - 3 * (len(parts) - 1)
    for i, (name, b) in enumerate(parts):
        w = max(2, b / total * usable)
        color = LANG_COLORS[min(i, len(LANG_COLORS) - 1)]
        bar.append(f'<rect class="seg" style="animation-delay:{.9 + i * .08:.2f}s" x="{x:.1f}" y="350" width="{w:.1f}" height="8" rx="2" fill="{color}"/>')
        label = f"{name} {b / total * 100:.0f}%"
        legend.append(f'<rect x="{lx}" y="376" width="8" height="8" rx="2" fill="{color}"/><text x="{lx + 14}" y="384">{label}</text>')
        lx += 14 + len(label) * 7.4 + 22
        x += w + 3

    font = base64.b64encode((ROOT / "assets/fonts/jbm.woff2").read_bytes()).decode()
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 440" width="{W}" height="440" role="img" aria-labelledby="t">
  <title id="t">GitHub activity of {LOGIN}: {s["total"]} contributions in the last year across {s["repos"]} public repositories.</title>
  <defs>
    <linearGradient id="ln" x1="{X0}" x2="{X1}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#7cffc4" stop-opacity=".45"/><stop offset="1" stop-color="#7cffc4"/>
    </linearGradient>
    <linearGradient id="ar" x1="0" x2="0" y1="{Y0}" y2="{Y1}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#7cffc4" stop-opacity=".18"/><stop offset="1" stop-color="#7cffc4" stop-opacity="0"/>
    </linearGradient>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#fff" stroke-opacity=".035"/></pattern>
    <radialGradient id="fade" cx=".5" cy=".4" r=".75"><stop offset=".3" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
    <mask id="gm"><rect width="{W}" height="440" fill="url(#fade)"/></mask>
    <linearGradient id="sheen" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#fff" stop-opacity=".015"/></linearGradient>
  </defs>
  <rect x=".5" y=".5" width="{W - 1}" height="439" rx="14" fill="#0c0c0e"/>
  <rect width="{W}" height="440" fill="url(#grid)" mask="url(#gm)"/>
  <rect x=".5" y=".5" width="{W - 1}" height="439" rx="14" fill="url(#sheen)" stroke="#fff" stroke-opacity=".08"/>
  <path d="M14 1.5H{W - 14}" stroke="#fff" stroke-opacity=".12"/>
  <g class="mono" font-size="12" fill="#75757d">
    <circle cx="22" cy="22" r="6" fill="#ff5f57" fill-opacity=".8"/><circle cx="40" cy="22" r="6" fill="#febc2e" fill-opacity=".8"/><circle cx="58" cy="22" r="6" fill="#28c840" fill-opacity=".8"/>
    <text x="80" y="26">pawel@dziuba: ~/activity</text>
    <text x="{W - 24}" y="26" text-anchor="end">updated {today}</text>
  </g>
  <path d="M0 44.5H{W}" stroke="#fff" stroke-opacity=".08"/>

  <g transform="translate(0 30)">
  <text class="mono" x="{X0}" y="52" font-size="14" fill="#75757d"><tspan fill="#7cffc4">$</tspan> ./activity --last 12mo --per week</text>
  <rect class="blink" x="{X0 + 36 * 8.4:.1f}" y="40" width="8" height="15" fill="#7cffc4"/>

  <g stroke="#fff" stroke-opacity=".05">
    <line x1="{X0}" x2="{X1}" y1="{Y0}" y2="{Y0}"/><line x1="{X0}" x2="{X1}" y1="{(Y0 + Y1) / 2}" y2="{(Y0 + Y1) / 2}"/><line x1="{X0}" x2="{X1}" y1="{Y1}" y2="{Y1}"/>
  </g>
  <path class="area" d="{area}" fill="url(#ar)"/>
  <path class="line" d="{line}" pathLength="1" fill="none" stroke="url(#ln)" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>
  <g class="peak">
    <circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="#0c0c0e" stroke="#7cffc4" stroke-width="2"/>
    <text class="mono" x="{px:.1f}" y="{py - 12:.1f}" text-anchor="{"end" if px > W - 140 else "middle"}" fill="#7cffc4" font-size="11">peak {weeks[pi][1]}/wk</text>
  </g>
  <g class="mono" fill="#55555c" font-size="10" letter-spacing="1">{"".join(months)}</g>

  <line x1="{X0}" x2="{X1}" y1="246" y2="246" stroke="#fff" stroke-opacity=".08"/>
  <g class="mono">
{fig_svg}
  </g>
  <g>{"".join(bar)}</g>
  <g class="mono" fill="#a1a1a8" font-size="11">{"".join(legend)}</g>
  </g>

  <style>
    @font-face {{ font-family: "JBM"; font-weight: 100 800; src: url(data:font/woff2;base64,{font}) format("woff2"); }}
    .mono, .mono text {{ font-family: JBM, ui-monospace, Menlo, Consolas, monospace; }}
    .big {{ font-size: 28px; font-weight: 600; fill: #f2f2f3; letter-spacing: -.5px; }}
    .lbl {{ font-size: 10.5px; fill: #75757d; letter-spacing: 1.6px; }}
    .line {{ stroke-dasharray: 1; stroke-dashoffset: 1; animation: draw 2s .2s cubic-bezier(.6,0,.2,1) forwards; }}
    .area, .peak {{ opacity: 0; animation: show .8s 1.6s forwards; }}
    .peak {{ animation-delay: 2s; }}
    .fig {{ opacity: 0; animation: rise .7s cubic-bezier(.16,1,.3,1) forwards; }}
    .seg {{ transform-box: fill-box; transform-origin: left; transform: scaleX(0); animation: grow .7s cubic-bezier(.16,1,.3,1) forwards; }}
    .blink {{ animation: blink 1.1s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
    @keyframes show {{ to {{ opacity: 1; }} }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
    @keyframes grow {{ to {{ transform: scaleX(1); }} }}
    @media (prefers-reduced-motion: reduce) {{
      * {{ animation: none !important; }}
      .line {{ stroke-dashoffset: 0; }} .area, .peak, .fig {{ opacity: 1; }} .seg {{ transform: none; }}
    }}
  </style>
</svg>
'''


if __name__ == "__main__":
    out = ROOT / "assets/activity.svg"
    out.write_text(render(stats(fetch()), dt.date.today().isoformat()))
    print("wrote", out)
