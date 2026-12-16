"""Render assets/header.svg and assets/divider-*.svg in the portfolio's "terminal glass" style.

Static: run by hand after changing the copy (python3 scripts/static_cards.py).
Typing is done with per-character fill-opacity, not masks, so it works in every browser's <img>.
"""
import base64
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets/fonts"
MINT, TEXT, MUTED, FAINT = "#7cffc4", "#f2f2f3", "#a1a1a8", "#75757d"
CW = 0.6  # JetBrains Mono advance, in em


def font_css(*pairs):
    return "\n".join(
        f'@font-face {{ font-family: "{fam}"; font-weight: 100 900; src: url(data:font/woff2;base64,'
        f'{base64.b64encode((FONTS / file).read_bytes()).decode()}) format("woff2"); }}'
        for fam, file in pairs
    )


def typed(text, cls):
    """One tspan per character; CSS reveals them one by one via --i."""
    return "".join(f'<tspan class="{cls}" style="--i:{i}">{escape(c)}</tspan>' for i, c in enumerate(text))


def header():
    cmd, prompt_y, size = "./portfolio", 124, 14
    cmd_x = 494 + len("~/dziuba $ ") * CW * size
    n = len(cmd)
    step = 2  # % of the 10 s loop per typed character
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 360" width="880" height="360" role="img" aria-labelledby="t d">
  <title id="t">Paweł Dziuba</title>
  <desc id="d">Junior Full-stack AI Developer. Portfolio at portfolio.notmybeer.pl</desc>
  <defs>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M32 0H0V32" fill="none" stroke="#fff" stroke-opacity=".035"/>
    </pattern>
    <radialGradient id="fade" cx=".45" cy=".45" r=".7"><stop offset=".3" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
    <mask id="gm"><rect width="880" height="360" fill="url(#fade)"/></mask>
    <linearGradient id="sheen" x1="0" x2="0" y1="0" y2="1">
      <stop offset="0" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#fff" stop-opacity=".015"/>
    </linearGradient>
    <linearGradient id="display" x1="0" x2="0" y1="0" y2="1">
      <stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#c9c9ce"/><stop offset="1" stop-color="#7d7d85"/>
    </linearGradient>
    <radialGradient id="screen" cx=".3" cy=".2" r=".9"><stop offset="0" stop-color="{MINT}" stop-opacity=".07"/><stop offset="1" stop-color="{MINT}" stop-opacity="0"/></radialGradient>
    <linearGradient id="key" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#1c1c1f"/><stop offset="1" stop-color="#121214"/></linearGradient>
    <filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="5"/></filter>
    <filter id="dotglow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="3"/></filter>
  </defs>

  <rect x=".5" y=".5" width="879" height="359" rx="14" fill="#0c0c0e"/>
  <rect width="880" height="360" fill="url(#grid)" mask="url(#gm)"/>
  <rect x=".5" y=".5" width="879" height="359" rx="14" fill="url(#sheen)" stroke="#fff" stroke-opacity=".08"/>
  <path d="M14 1.5H866" stroke="#fff" stroke-opacity=".12"/>

  <g class="mono" font-size="12" fill="{FAINT}">
    <circle cx="22" cy="22" r="6" fill="#ff5f57" fill-opacity=".8"/>
    <circle cx="40" cy="22" r="6" fill="#febc2e" fill-opacity=".8"/>
    <circle cx="58" cy="22" r="6" fill="#28c840" fill-opacity=".8"/>
    <text x="80" y="26">pawel@dziuba: ~</text>
    <text x="856" y="26" text-anchor="end">zsh</text>
  </g>
  <path d="M0 44.5H880" stroke="#fff" stroke-opacity=".08"/>

  <text class="mono" x="44" y="94" font-size="14" fill="{FAINT}"><tspan fill="{MINT}">$</tspan> {typed("whoami", "w")}</text>
  <text class="sans name" x="40" y="170" font-size="78" font-weight="700" letter-spacing="-3" fill="url(#display)">Paweł</text>
  <text class="sans name n2" x="40" y="242" font-size="78" font-weight="700" letter-spacing="-3" fill="url(#display)">Dziuba</text>
  <text class="mono fade f1" x="44" y="284" font-size="16" fill="{MUTED}">Junior Full-stack AI Developer</text>

  <path class="fade f2" d="M44 306.5H420" stroke="#fff" stroke-opacity=".08"/>
  <g class="mono fade f2" font-size="12">
    <circle cx="48" cy="330" r="4" fill="{MINT}" filter="url(#dotglow)"/>
    <circle cx="48" cy="330" r="3.5" fill="{MINT}"/>
    <text x="62" y="334" fill="{FAINT}">open <tspan fill="{MUTED}">portfolio.notmybeer.pl</tspan></text>
    <rect class="blink" x="263" y="322" width="7" height="14" fill="{MINT}"/>
  </g>

  <!-- the monitor: types ./portfolio, presses enter, prints, clears, repeats -->
  <g class="fade f2">
    <rect x="470" y="78" width="370" height="184" rx="10" fill="none" stroke="{MINT}" stroke-opacity=".3" stroke-width="2" filter="url(#glow)"/>
    <rect x="470" y="78" width="370" height="184" rx="10" fill="#0a0d0c"/>
    <rect x="470" y="78" width="370" height="184" rx="10" fill="url(#screen)" stroke="{MINT}" stroke-opacity=".35"/>
    <g class="mono" font-size="{size}">
      <text x="494" y="{prompt_y}" fill="{MINT}" font-weight="700">~/dziuba $</text>
      <text x="{cmd_x}" y="{prompt_y}" fill="{TEXT}">{typed(cmd, "c")}</text>
      <g class="move"><rect class="cur1" x="{cmd_x}" y="{prompt_y - 12}" width="8" height="15" fill="{MINT}"/></g>
      <text class="out o1" x="494" y="{prompt_y + 30}" fill="{FAINT}">connecting to portfolio.notmybeer.pl</text>
      <text class="out o2" x="494" y="{prompt_y + 54}" fill="{MUTED}"><tspan fill="{MINT}">ok</tspan> opened in a new tab</text>
      <text class="out o3" x="494" y="{prompt_y + 90}" fill="{MINT}" font-weight="700">~/dziuba $</text>
      <g class="out o3"><rect class="blink" x="{cmd_x}" y="{prompt_y + 78}" width="8" height="15" fill="{MINT}"/></g>
    </g>
  </g>
  <g class="fade f2">
    <g class="press">
      <rect x="600" y="286" width="140" height="48" rx="10" fill="#060607"/>
      <rect class="keytop" x="600" y="280" width="140" height="48" rx="10" fill="url(#key)" stroke="#fff" stroke-opacity=".14"/>
      <text class="mono keylabel" x="670" y="309" font-size="13" text-anchor="middle" fill="{MUTED}">enter</text>
    </g>
  </g>

  <style>
    {font_css(("SG", "sg-name.woff2"), ("JBM", "jbm.woff2"))}
    .sans {{ font-family: SG, "Segoe UI", system-ui, sans-serif; }}
    .mono, .mono text {{ font-family: JBM, ui-monospace, Menlo, Consolas, monospace; }}

    .w {{ fill-opacity: 0; animation: on 0s calc(.35s + var(--i) * .08s) forwards; }}
    .name {{ opacity: 0; animation: rise .9s .9s cubic-bezier(.16,1,.3,1) forwards; }}
    .n2 {{ animation-delay: 1s; }}
    .fade {{ opacity: 0; animation: show .8s 1.3s forwards; }}
    .f2 {{ animation-delay: 1.5s; }}
    .blink {{ animation: blink 1.1s steps(1) infinite; }}

    /* 10 s loop, starting 2 s in. Character i appears at {8}% + i*{step}%; the cursor moves with it. */
    .c, .move, .cur1, .out, .press, .keylabel {{ animation-duration: 10s; animation-delay: 2s; animation-iteration-count: infinite; }}
    .c {{ fill-opacity: 0; animation-name: type; animation-timing-function: steps(1, end); animation-delay: calc(2s + var(--i) * {step / 10}s); }}
    .move {{ animation-name: move; }}
    .cur1 {{ animation-name: cur1; animation-timing-function: steps(1, end); }}
    .out {{ opacity: 0; animation-name: out; animation-timing-function: steps(1, end); }}
    .o2 {{ animation-delay: 2.5s; }}
    .o3 {{ animation-delay: 3s; }}
    .press {{ animation-name: press; }}
    .keylabel {{ animation-name: lit; }}

    @keyframes on {{ to {{ fill-opacity: 1; }} }}
    @keyframes show {{ to {{ opacity: 1; }} }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: none; }} }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    @keyframes type {{ 0% {{ fill-opacity: 0; }} 8% {{ fill-opacity: 1; }} 88% {{ fill-opacity: 1; }} 92%, 100% {{ fill-opacity: 0; }} }}
    @keyframes move {{
      0% {{ transform: none; }}
      8% {{ transform: none; animation-timing-function: steps({n}, start); }}
      {8 + n * step}%, 100% {{ transform: translateX({n * CW * size:.1f}px); }}
    }}
    @keyframes cur1 {{ 0% {{ opacity: 1; }} 34% {{ opacity: 0; }} 92%, 100% {{ opacity: 1; }} }}
    @keyframes out {{ 0% {{ opacity: 0; }} 36% {{ opacity: 1; }} 88% {{ opacity: 1; }} 92%, 100% {{ opacity: 0; }} }}
    @keyframes press {{ 0%, 31% {{ transform: none; }} 32.5% {{ transform: translateY(5px); }} 35%, 100% {{ transform: none; }} }}
    @keyframes lit {{ 0%, 31% {{ fill: {MUTED}; }} 32.5% {{ fill: {MINT}; }} 40%, 100% {{ fill: {MUTED}; }} }}

    @media (prefers-reduced-motion: reduce) {{
      * {{ animation: none !important; }}
      .w, .c {{ fill-opacity: 1; }} .name, .fade, .out {{ opacity: 1; }} .cur1 {{ opacity: 0; }}
    }}
  </style>
</svg>
'''


def divider(command, path):
    n = len(command)
    x0 = 20
    line_from = x0 + (n + 1) * CW * 14 + 16
    path_w = len(path) * CW * 12
    line_to = 880 - path_w - 16
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 44" width="880" height="44" role="img" aria-label="$ {escape(command)}">
  <g class="mono">
    <text x="0" y="27" font-size="14" class="mint">$</text>
    <text x="{x0}" y="27" font-size="14" class="cmd">{typed(command, "c")}</text>
    <g class="move"><rect class="cur mint-fill" x="{x0}" y="15" width="8" height="15"/></g>
    <text x="880" y="26" font-size="12" text-anchor="end" class="path">{escape(path)}</text>
  </g>
  <path class="rule" d="M{line_from:.1f} 22.5H{line_to:.1f}" pathLength="1"/>
  <style>
    {font_css(("JBM", "jbm.woff2"))}
    .mono text {{ font-family: JBM, ui-monospace, Menlo, Consolas, monospace; }}
    .mint {{ fill: {MINT}; }} .mint-fill {{ fill: {MINT}; }} .cmd {{ fill: {MUTED}; }} .path {{ fill: {FAINT}; }}
    .rule {{ fill: none; stroke: #fff; stroke-opacity: .1; stroke-dasharray: 1; stroke-dashoffset: 1; animation: draw 1.2s calc(.4s + {n} * .06s) cubic-bezier(.16,1,.3,1) forwards; }}
    .c {{ fill-opacity: 0; animation: on 0s calc(.4s + var(--i) * .06s) forwards; }}
    .move {{ animation: move {n * .06:.2f}s .34s steps({n}, end) forwards; }}
    .cur {{ animation: blink 1.1s steps(1) infinite; }}
    @keyframes on {{ to {{ fill-opacity: 1; }} }}
    @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
    @keyframes move {{ to {{ transform: translateX({n * CW * 14:.1f}px); }} }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    /* GitHub light theme: no card behind the divider, so it follows the page */
    @media (prefers-color-scheme: light) {{
      .mint {{ fill: #0e8a5f; }} .mint-fill {{ fill: #0e8a5f; }} .cmd {{ fill: #57606a; }} .path {{ fill: #8c959f; }} .rule {{ stroke: #000; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      * {{ animation: none !important; }} .c {{ fill-opacity: 1; }} .rule {{ stroke-dashoffset: 0; }}
      .move {{ transform: translateX({n * CW * 14:.1f}px); }}
    }}
  </style>
</svg>
'''


if __name__ == "__main__":
    out = ROOT / "assets"
    (out / "header.svg").write_text(header())
    for slug, cmd, path in [("work", "ls ~/projects --recent", "~/projects"), ("stack", "cat stack.toml", "~/stack")]:
        (out / f"divider-{slug}.svg").write_text(divider(cmd, path))
    print("wrote header.svg, divider-work.svg, divider-stack.svg")
